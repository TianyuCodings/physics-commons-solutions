#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-006690 (PC-6690):
Revised analysis addressing all three reviewer requests on Issue #11971:
  1. Exact 4D covariant O(p^3)+O(p^4) boosted-frame finite-volume BChPT for the
     ACTUAL measured operators of arXiv:2310.08484 Eqs. (27)-(28) (tau1 incl. T44,
     tau3 incl. T14, T24, T34), ACTUAL boosted kinematics (connected & gluon/disco)
     and rest-sink kinematics (ETMC 2607.20337), and ACTUAL joint (A, J, D) extraction.
  2. Unbiased t -> 0 extrapolation benchmark separating t_max (4 -> 2 GeV^2) from
     the data-independent ChPT threshold shift (-0.089) across 14 diverse ground
     truths (including non-ChPT dispersive curves and tripole Lambda = 1.0 GeV)
     and 500-trial noisy MC on contrasting truths, revising s_{t->0}.
  3. Full correlated-bin statistical calibration vs published arXiv:2310.08484
     Table I/III, correlated single-irrep tau1-tau3 audit (bin correlations,
     Eq. (42) R-matrix correlations, and cross-irrep sensitivity), order-consistent
     chiral extrapolation, arXiv:2602.19267 audit, and scalar-trace radius check.

Dependencies: Python 3 standard library, numpy, scipy only.
Zero network access; zero external file reads; CWD-independent.
"""
import itertools
import math
import time
import numpy as np
from scipy import linalg, optimize, special

# ==============================================================================
# EMBEDDED UNCLIPPED DATA FROM HACKETT ET AL. (arXiv:2310.08484)
# ==============================================================================
# Columns for D_DATA (33 bins): Q2, D_tot, sD_tot, D_g, sD_g, D_q, sD_q
D_DATA = [
    (0.072430, -4.632584, 1.686204, -2.574321, 1.064983, -2.058263, 1.240551),
    (0.134598, -1.738883, 0.912272, -1.295831, 0.403691, -0.443052, 0.752863),
    (0.159173, -1.269345, 0.630324, -0.733343, 0.358225, -0.536002, 0.485737),
    (0.229489, -1.208128, 0.523467, -0.494981, 0.243006, -0.713147, 0.428652),
    (0.321975, -1.197457, 0.245432, -0.520769, 0.146400, -0.676688, 0.185486),
    (0.369797, -0.925991, 0.374684, -0.575727, 0.226520, -0.350264, 0.281798),
    (0.390459, -1.073694, 0.258515, -0.668515, 0.153092, -0.405178, 0.195989),
    (0.401134, -1.086176, 0.190331, -0.564467, 0.102091, -0.521709, 0.149740),
    (0.435661, -1.114415, 0.385379, -0.603399, 0.197467, -0.511015, 0.307425),
    (0.462658, -0.894720, 0.269189, -0.407373, 0.139615, -0.487347, 0.213873),
    (0.479971, -0.924442, 0.209707, -0.333878, 0.107422, -0.590564, 0.167693),
    (0.559573, -1.084384, 0.536482, -0.642550, 0.273120, -0.441834, 0.428772),
    (0.622400, -0.749764, 0.203048, -0.423052, 0.107335, -0.326712, 0.160454),
    (0.655704, -0.432085, 0.158208, -0.247742, 0.084442, -0.184343, 0.124662),
    (0.693239, -0.371247, 0.328779, -0.279351, 0.117521, -0.091895, 0.281129),
    (0.717994, -0.536340, 0.080147, -0.249240, 0.038830, -0.287099, 0.065041),
    (0.773571, -0.357874, 0.136031, -0.167698, 0.075210, -0.190176, 0.106060),
    (0.807388, -0.448992, 0.116248, -0.175065, 0.054681, -0.273927, 0.095008),
    (0.872194, -0.381978, 0.095961, -0.198154, 0.045961, -0.183824, 0.077963),
    (0.962900, -0.509159, 0.142761, -0.176540, 0.072366, -0.332620, 0.114380),
    (1.036548, -0.317587, 0.066076, -0.103037, 0.035772, -0.214550, 0.051912),
    (1.081811, -0.198482, 0.127778, -0.058010, 0.057071, -0.140473, 0.105448),
    (1.117624, -0.263384, 0.066305, -0.039391, 0.025483, -0.223993, 0.056420),
    (1.206749, -0.827131, 0.362060, -0.232013, 0.191247, -0.595117, 0.286921),
    (1.298183, -0.162680, 0.083110, -0.069874, 0.046811, -0.092806, 0.064298),
    (1.360234, -0.253517, 0.049856, -0.087919, 0.022204, -0.165599, 0.041176),
    (1.435189, -0.171421, 0.065448, -0.062363, 0.027648, -0.109058, 0.054585),
    (1.517467, -0.194263, 0.101072, -0.138928, 0.045276, -0.055334, 0.083323),
    (1.606930, -0.142601, 0.076325, -0.052690, 0.038580, -0.089911, 0.061114),
    (1.679445, -0.233879, 0.072928, -0.108845, 0.029452, -0.125034, 0.061178),
    (1.757617, -0.180784, 0.127198, -0.125245, 0.047972, -0.055539, 0.107948),
    (1.921170, -0.087697, 0.160950, -0.025797, 0.050645, -0.061900, 0.139476),
    (1.997253, -0.087635, 0.094151, -0.059788, 0.044474, -0.027847, 0.076801),
]

# Columns for A_DATA (34 bins): Q2, A_tot, sA_tot, A_g, sA_g, A_q, sA_q
A_DATA = [
    (-0.000000, +1.004091, 0.079227, +0.508183, 0.053918, +0.495909, 0.055540),
    (0.072430, +0.973051, 0.041553, +0.484150, 0.030795, +0.488901, 0.027094),
    (0.134598, +0.870064, 0.036729, +0.409723, 0.022745, +0.460341, 0.026840),
    (0.159173, +0.859661, 0.035191, +0.416535, 0.024962, +0.443126, 0.023854),
    (0.229489, +0.801434, 0.031748, +0.370939, 0.017996, +0.430495, 0.024125),
    (0.321975, +0.733389, 0.030926, +0.347669, 0.022311, +0.385720, 0.020639),
    (0.369797, +0.695410, 0.038641, +0.331838, 0.023262, +0.363572, 0.029277),
    (0.390459, +0.695809, 0.031023, +0.326083, 0.021697, +0.369726, 0.021240),
    (0.401134, +0.673888, 0.025943, +0.315164, 0.017374, +0.358724, 0.018019),
    (0.435661, +0.689461, 0.037745, +0.313386, 0.023067, +0.376075, 0.028131),
    (0.462658, +0.631107, 0.029545, +0.286526, 0.017948, +0.344580, 0.021916),
    (0.479971, +0.628043, 0.025738, +0.290953, 0.016727, +0.337090, 0.018231),
    (0.559573, +0.580437, 0.068134, +0.252132, 0.034972, +0.328304, 0.054323),
    (0.622400, +0.549228, 0.030204, +0.253927, 0.017800, +0.295301, 0.022866),
    (0.655704, +0.532557, 0.026339, +0.239171, 0.017259, +0.293386, 0.018803),
    (0.693239, +0.520256, 0.047549, +0.233345, 0.017935, +0.286911, 0.040467),
    (0.717994, +0.543816, 0.020987, +0.255620, 0.013871, +0.288196, 0.014914),
    (0.773571, +0.483811, 0.026292, +0.210252, 0.015675, +0.273559, 0.019902),
    (0.807388, +0.486535, 0.023403, +0.228063, 0.014952, +0.258472, 0.016850),
    (0.872194, +0.438505, 0.021301, +0.219125, 0.013565, +0.219380, 0.015344),
    (0.962900, +0.453034, 0.031316, +0.190600, 0.017158, +0.262433, 0.024443),
    (1.036548, +0.414155, 0.019603, +0.174180, 0.012532, +0.239975, 0.014131),
    (1.081811, +0.381307, 0.029233, +0.164720, 0.016923, +0.216587, 0.022342),
    (1.117624, +0.398088, 0.017787, +0.169575, 0.010084, +0.228513, 0.013843),
    (1.206749, +0.461658, 0.114026, +0.186155, 0.053901, +0.275502, 0.092954),
    (1.298183, +0.368636, 0.025846, +0.137828, 0.015998, +0.230808, 0.019075),
    (1.360234, +0.348028, 0.016703, +0.144089, 0.008308, +0.203938, 0.013289),
    (1.435189, +0.332383, 0.021185, +0.133850, 0.010578, +0.198534, 0.016940),
    (1.517467, +0.332167, 0.028393, +0.133385, 0.013832, +0.198781, 0.022857),
    (1.606930, +0.289124, 0.024569, +0.109052, 0.011525, +0.180072, 0.020003),
    (1.679445, +0.297381, 0.025417, +0.130010, 0.010396, +0.167371, 0.021286),
    (1.757617, +0.282037, 0.039191, +0.114570, 0.015858, +0.167467, 0.032900),
    (1.921170, +0.236920, 0.053949, +0.090306, 0.017450, +0.146614, 0.046712),
    (1.997253, +0.248439, 0.040822, +0.101851, 0.017142, +0.146587, 0.034105),
]

# Single-irrep D_g, D_q from Nuc_both_irreps_splitbins.pdf (33 bins):
# Dg_t1, sDg_t1, Dg_t3, sDg_t3, Dq_t1, sDq_t1, Dq_t3, sDq_t3
IRREP_D_DATA = [
    (-2.238418, 1.463114, +0.639864, 2.701335, -2.748563, 1.400064, -2.267676, 4.103215),
    (+0.218169, 1.361359, -1.514090, 0.514351, -1.509544, 1.333463, +0.251248, 0.963510),
    (-1.197290, 0.701248, -0.885954, 0.607686, -0.718845, 0.771335, -0.288263, 0.701472),
    (-0.788957, 0.713637, -0.628775, 0.366233, -1.035082, 0.840200, -0.872168, 0.550121),
    (-0.320183, 0.251638, -0.630307, 0.327494, -0.776502, 0.219218, -0.158734, 0.432432),
    (-0.561185, 0.377610, -0.419377, 0.340212, -0.675818, 0.384547, +0.040069, 0.419235),
    (-0.680260, 0.257112, -0.632721, 0.251290, -0.532905, 0.248694, -0.232579, 0.370399),
    (-0.783347, 0.226583, -0.419432, 0.186395, -0.651794, 0.204339, -0.488205, 0.253124),
    (-0.510864, 0.388527, -0.759755, 0.256500, -0.665122, 0.447575, -0.487351, 0.429928),
    (-0.351740, 0.357980, -0.484992, 0.179334, -0.577801, 0.343491, -0.406366, 0.291563),
    (-0.154032, 0.258606, -0.408435, 0.163553, -0.876426, 0.276554, -0.522196, 0.220299),
    (-0.474430, 0.585056, -0.726945, 0.319135, -0.858311, 0.790499, -0.380437, 0.527926),
    (-0.484229, 0.229337, -0.472383, 0.151296, -0.450276, 0.234556, -0.258940, 0.232933),
    (-0.238926, 0.188365, -0.324801, 0.114344, -0.318098, 0.197212, -0.086826, 0.171385),
    (-0.610915, 0.460451, -0.295740, 0.133423, -2.990119, 2.261950, -0.015501, 0.288340),
    (-0.283631, 0.110147, -0.249441, 0.081767, -0.485868, 0.092557, +0.040982, 0.117143),
    (-0.197192, 0.117068, -0.130018, 0.134563, -0.274479, 0.136000, +0.041163, 0.217287),
    (-0.253736, 0.088364, -0.156452, 0.131068, -0.294399, 0.114265, -0.113262, 0.184694),
    (-0.203090, 0.086388, -0.136772, 0.091948, -0.177703, 0.105765, -0.218531, 0.133403),
    (-0.208311, 0.145894, -0.216088, 0.105144, -0.393332, 0.199980, -0.284557, 0.138712),
    (-0.173302, 0.079813, -0.100097, 0.062917, -0.313417, 0.078485, -0.112029, 0.074076),
    (-0.088529, 0.130807, -0.059733, 0.073948, -0.217944, 0.177456, -0.095810, 0.136920),
    (-0.139708, 0.078054, -0.049974, 0.052566, -0.359554, 0.087458, -0.106033, 0.081621),
    (-0.278535, 0.204763, -0.945327, 1.174888, -0.630395, 0.308293, -0.236763, 0.939467),
    (-0.080131, 0.072329, -0.062953, 0.083090, -0.068747, 0.082471, -0.084759, 0.122393),
    (-0.162484, 0.049533, -0.068454, 0.052674, -0.164957, 0.058617, -0.157933, 0.073857),
    (-0.117839, 0.055839, -0.051758, 0.051228, -0.139699, 0.075339, -0.045178, 0.082783),
    (-0.219474, 0.112588, -0.103722, 0.060460, -0.119467, 0.147187, -0.033583, 0.105824),
    (+0.050437, 0.065293, -0.043566, 0.070079, -0.085714, 0.075948, -0.139207, 0.111249),
    (+0.016803, 0.055820, -0.114585, 0.049282, -0.180767, 0.095675, -0.071764, 0.083150),
    (-0.064255, 0.190786, -0.088299, 0.059447, +0.066442, 0.325116, -0.066857, 0.114597),
    (+0.056318, 0.125402, -0.009755, 0.062947, -0.235594, 0.296823, +0.008083, 0.164757),
    (-0.075880, 0.075479, -0.023814, 0.061446, -0.054586, 0.108409, -0.000259, 0.111751),
]

# ==============================================================================
# PHYSICAL CONSTANTS, ENSEMBLE PARAMETERS & EFT LOW-ENERGY CONSTANTS
# ==============================================================================
HBARC    = 0.1973269804  # GeV * fm
G_A      = 1.2754        # PDG nucleon axial coupling
F_PI     = 0.0922        # GeV (pion decay constant)
M_N      = 0.9389        # GeV (isospin-averaged physical nucleon mass)
M_PI_ISO = 0.1350        # GeV (isospin-symmetric physical pion mass)
M_PI_A   = 0.1690        # GeV (Hackett et al. 2310.08484 Ensemble A)
A_FM_A   = 0.091         # fm  (Ensemble A lattice spacing, L/a = 48)
L_LAT_A  = 48
L_FM_A   = L_LAT_A * A_FM_A
L_A      = L_FM_A / HBARC
DK_A     = 2.0 * np.pi / L_A
AM_N_A   = 0.4169        # 2310.08484 Supp. Mat. measured nucleon mass in lattice units
M_N_LAT  = AM_N_A * (HBARC / A_FM_A)  # 0.904018 GeV
C3_PREF  = 3.0 * G_A**2 / (8.0 * F_PI**2)
C_COV3   = 3.0 * G_A**2 / (4.0 * F_PI**2)

# Delta-less LECs (GeV^-1): Yao et al. (2104.13954 Table 1) & Siemens (2312.09675 Eq. 20)
C1_YAO, C2_YAO, C3_YAO = -1.22, 3.58, -6.04
C1_SIE, C2_SIE, C3_SIE = -0.82, 3.56, -4.59

# Delta-full couplings & LECs (Alharazin 2312.09675 Eq. 20)
G_PIND  = 1.35
DELTA_D = 1.232 - M_N
C1_DF, C2_DF, C3_DF = -1.15, 1.57, -2.54
C_DELTA = 2.0 * G_PIND**2 / (3.0 * F_PI**2)

_D_arr = np.array(D_DATA, dtype=float)
Q2_D, D_TOT, SD_TOT, D_G, SD_G, D_Q, SD_Q = [_D_arr[:, i] for i in range(7)]
_A_arr = np.array(A_DATA, dtype=float)
Q2_A, A_TOT, SA_TOT, A_G, SA_G, A_Q, SA_Q = [_A_arr[:, i] for i in range(7)]
_I_arr = np.array(IRREP_D_DATA, dtype=float)
DG_T1, SDG_T1, DG_T3, SDG_T3, DQ_T1, SDQ_T1, DQ_T3, SDQ_T3 = [_I_arr[:, i] for i in range(8)]

# ==============================================================================
# DIRAC ALGEBRA & O_h SPINOR-LORENTZ GROUP (MINKOWSKI (+,-,-,-))
# ==============================================================================
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, s1], [-s1, Z2]])
g2 = np.block([[Z2, s2], [-s2, Z2]])
g3 = np.block([[Z2, s3], [-s3, Z2]])
GAM   = np.array([g0, g1, g2, g3])
ETA   = np.diag([1.0, -1.0, -1.0, -1.0])
GAM_L = np.array([ETA[m, m] * GAM[m] for m in range(4)])
G5    = 1j * g0 @ g1 @ g2 @ g3
I4    = np.eye(4, dtype=complex)
GAML_G5 = np.einsum('aij,jk->aik', GAM_L, G5)
SIG_UP = np.zeros((4, 4, 4, 4), dtype=complex)
for _m in range(4):
    for _n in range(4):
        SIG_UP[_m, _n] = 0.5j * (GAM[_m] @ GAM[_n] - GAM[_n] @ GAM[_m])

# Spin projection matrices from 2310.08484 Eq. (17) / 2107.10368 Eq. (A10)
P_PLUS = 0.5 * (I4 + g0)
GAM_PROJ = [
    [P_PLUS @ (I4 + 1j * g1 @ g2), P_PLUS @ g3 @ (g1 + 1j * g2)],
    [P_PLUS @ g3 @ (g1 - 1j * g2), P_PLUS @ (I4 - 1j * g1 @ g2)],
]

def build_nvecs(nmax=6):
    r = np.arange(-nmax, nmax + 1)
    gx, gy, gz = np.meshgrid(r, r, r, indexing='ij')
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    norms = np.linalg.norm(pts, axis=1)
    mask = (norms > 0) & (norms <= nmax + 0.01)
    nvecs = pts[mask].astype(float)
    nnorms = norms[mask]
    unorms, umults = np.unique(np.round(nnorms, 12), return_counts=True)
    return nvecs, nnorms, unorms, umults

NVECS6, NNORMS6, UNORMS6, UMULTS6 = build_nvecs(6)
NVECS4, _, _, _ = build_nvecs(4)
NVECS3, _, _, _ = build_nvecs(3)

def build_Oh_group():
    """Construct and verify all 48 O_h spinor-Lorentz representations (R, Lam, S, Sinv)."""
    elems = []
    Sig_vec = [1j * g2 @ g3, 1j * g3 @ g1, 1j * g1 @ g2]
    for perm in itertools.permutations([0, 1, 2]):
        for signs in itertools.product([-1, 1], repeat=3):
            R = np.zeros((3, 3), dtype=float)
            for i in range(3):
                R[i, perm[i]] = float(signs[i])
            detR = np.linalg.det(R)
            R_prop = R if detR > 0 else -R
            tr = np.trace(R_prop)
            if abs(tr - 3.0) < 1e-12:
                S_prop = I4.copy()
            elif abs(tr + 1.0) < 1e-12:
                vals, vecs = np.linalg.eigh(R_prop + R_prop.T)
                n = vecs[:, np.argmax(vals)]
                n = n / np.linalg.norm(n)
                S_prop = linalg.expm(-0.5j * np.pi * (n[0]*Sig_vec[0] + n[1]*Sig_vec[1] + n[2]*Sig_vec[2]))
            else:
                th = math.acos(max(-1.0, min(1.0, 0.5 * (tr - 1.0))))
                n = np.array([R_prop[2, 1] - R_prop[1, 2],
                              R_prop[0, 2] - R_prop[2, 0],
                              R_prop[1, 0] - R_prop[0, 1]]) / (2.0 * math.sin(th))
                S_prop = linalg.expm(-0.5j * th * (n[0]*Sig_vec[0] + n[1]*Sig_vec[1] + n[2]*Sig_vec[2]))
            S = S_prop if detR > 0 else (g0 @ S_prop)
            Lam = np.eye(4, dtype=float); Lam[1:, 1:] = R
            Sinv = np.linalg.inv(S)
            ok = all(np.max(np.abs(Sinv @ GAM[mu] @ S - sum(Lam[mu, nu] * GAM[nu] for nu in range(4)))) < 1e-11 for mu in range(4))
            if not ok:
                S_prop = np.linalg.inv(S_prop)
                S = S_prop if detR > 0 else (g0 @ S_prop)
                Sinv = np.linalg.inv(S)
                for mu in range(4):
                    assert np.max(np.abs(Sinv @ GAM[mu] @ S - sum(Lam[mu, nu] * GAM[nu] for nu in range(4)))) < 1e-11
            elems.append((R.astype(int), Lam, S, Sinv))
    return elems

OH_GROUP = build_Oh_group()

def canonical_orbit(np_in, npp_in):
    best = None; best_idx = 0
    for idx, (R, _, _, _) in enumerate(OH_GROUP):
        cand = (tuple((R @ npp_in).tolist()), tuple((R @ np_in).tolist()))
        if best is None or cand < best:
            best = cand; best_idx = idx
    R_inv = OH_GROUP[best_idx][0].T
    for idx, (R, _, _, _) in enumerate(OH_GROUP):
        if np.array_equal(R, R_inv):
            return best, idx
    raise RuntimeError("Inverse O_h element not found")

# ==============================================================================
# PART 1: INFINITE-VOLUME BChPT & BREIT-FRAME HB/DELTA KERNELS
# ==============================================================================
def inf_vol_Op3_trace(qmag, Mval):
    xs, ws = np.polynomial.legendre.leggauss(32)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    q2 = qmag**2
    if q2 == 0.0:
        return 0.0
    val = 0.0
    for x, w in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(Mval**2 + s * q2); dA = s * q2 / (A + Mval)
        t1 = dA * (5.0 * A**2 + 5.0 * A * Mval - 4.0 * Mval**2) / (8.0 * np.pi)
        t2 = ((u**2 / 3.0 - 2.0 * s) * q2) * (-3.0 * A / (8.0 * np.pi))
        t3 = s * q2 * (s * q2 - 3.0 * Mval**2) / (8.0 * np.pi * A)
        val += w * (-(t1 + t2 + t3))
    return val

def inf_vol_Op3_T00_diff(qmag, Mval):
    xs, ws = np.polynomial.legendre.leggauss(32)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    q2 = qmag**2
    if q2 == 0.0:
        return 0.0
    val = 0.0
    for x, w in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(Mval**2 + s * q2); dA = s * q2 / (A + Mval)
        t1 = dA * (5.0 * A**2 + 5.0 * A * Mval + 2.0 * Mval**2) / (8.0 * np.pi)
        t2 = ((u**2 / 3.0 - 2.0 * s) * q2) * (-3.0 * A / (8.0 * np.pi))
        t3 = s * q2 * (s * q2 - Mval**2) / (8.0 * np.pi * A)
        val += w * (t1 + t2 + t3)
    return val

def inf_vol_Op3_T00(qmag, Mval):
    return -Mval**3 / (4.0 * np.pi) + inf_vol_Op3_T00_diff(qmag, Mval)

def imD_from_c123_kernel(t, M, c1, c2, c3, mN=M_N, n_k4=48, n_x=48):
    k4max = math.sqrt(t / 4.0 - M**2)
    uk, wk = np.polynomial.legendre.leggauss(n_k4)
    th = 0.25 * math.pi * (uk + 1.0); wth = 0.25 * math.pi * wk
    ux, wx = np.polynomial.legendre.leggauss(n_x)
    phi = 0.5 * math.pi * ux; wphi = 0.5 * math.pi * wx
    tot = 0.0
    for theta, w_t in zip(th, wth):
        k4 = k4max * math.sin(theta); dk4 = k4max * math.cos(theta) * w_t
        Meff = math.sqrt(M**2 + k4**2)
        rad = math.sqrt(max(1.0 - 4.0 * Meff**2 / t, 0.0))
        if rad == 0.0:
            continue
        im_kb = 0.0; im_k3 = 0.0
        for p, wp in zip(phi, wphi):
            x = 0.5 + 0.5 * rad * math.sin(p)
            u = 1.0 - 2.0 * x; s = x * (1.0 - x)
            B = 0.5 * math.sqrt(t) * rad * math.cos(p)
            dx_over_B = wp / math.sqrt(t)
            im_kb += (1.0 / (2.0 * math.pi)) * (-s * t) * dx_over_B
            q2 = -t
            num = 5.0 * B**4 + 3.0 * B**2 * ((u**2 / 3.0 - 2.0 * s) * q2 + 3.0 * Meff**2) + s * q2 * (s * q2 - 3.0 * Meff**2)
            im_k3 += -(num / (8.0 * math.pi)) * dx_over_B
        tot += (dk4 / math.pi) * (-(2.0 * c1 * M**2 + (c2 + c3) * k4**2) * im_kb - c3 * im_k3)
    return (3.0 / F_PI**2) * (2.0 * mN / t) * tot

def imD_chpt_Op4(t, Mpi, mN=M_N, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO):
    t = np.asarray(t, dtype=float)
    mask = t > 4.0 * Mpi**2
    out = np.zeros_like(t)
    tm = t[mask]; sq = np.sqrt(tm - 4.0 * Mpi**2)
    term1 = (-(3.0 * G_A**2 * mN * (tm - 2.0 * Mpi**2) * (tm + 4.0 * Mpi**2))
             / (64.0 * np.pi * F_PI**2 * tm**1.5) * np.arctan(2.0 * mN * sq / (tm - 2.0 * Mpi**2)))
    br = (20.0 * c1 * Mpi**2 * (tm + 2.0 * Mpi**2)
          + c2 * (tm**2 - 3.0 * Mpi**2 * tm - 4.0 * Mpi**4)
          + 5.0 * c3 * (tm**2 - 4.0 * Mpi**4)
          + (5.0 / 16.0) * (G_A**2 / mN) * (tm**2 + 20.0 * Mpi**2 * tm - 12.0 * Mpi**4))
    term2 = (mN * sq / (40.0 * np.pi * F_PI**2 * tm**1.5)) * br
    out[mask] = term1 + term2
    return out

def D_2pi_disp(Q2_arr, Mpi, Lambda_cut, mN=M_N, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, npts=128):
    t_th = 4.0 * Mpi**2; t_hi = Lambda_cut**2
    umax = math.sqrt(t_hi - t_th)
    xs, ws = np.polynomial.legendre.leggauss(npts)
    u = 0.5 * umax * (xs + 1.0); wu = 0.5 * umax * ws
    tp = t_th + u**2; dtp = 2.0 * u * wu
    im_vals = imD_chpt_Op4(tp, Mpi, mN, c1, c2, c3)
    Q2_arr = np.atleast_1d(np.asarray(Q2_arr, dtype=float))
    return (1.0 / np.pi) * np.sum((im_vals * dtp)[None, :] / (tp[None, :] + Q2_arr[:, None]), axis=1)

def kernel_Op3_HB(qvec, M, L, nvecs=NVECS6):
    q = np.asarray(qvec, dtype=float); q2 = float(np.dot(q, q))
    rvecs = L * nvecs; rmag = np.linalg.norm(rvecs, axis=1)
    keep = (M * rmag) < 42.0
    if not np.any(keep):
        return np.zeros((3, 3)), 0.0
    rvecs = rvecs[keep]; rmag = rmag[keep]
    r_dot_q = rvecs @ q; r2 = rmag**2
    xs, ws = np.polynomial.legendre.leggauss(24)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    dTij = np.zeros((3, 3)); dT00 = 0.0; I3 = np.eye(3)
    for x, wx in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(M**2 + s * q2); ar = A * rmag
        e = np.exp(-ar) / (8.0 * np.pi)
        g0 = e / A; g1 = -e / rmag; g2 = (ar + 1.0) * e / rmag**3
        g3 = -(ar**2 + 3.0 * ar + 3.0) * e / rmag**5
        g4 = (ar**3 + 6.0 * ar**2 + 15.0 * ar + 15.0) * e / rmag**7
        phase = np.exp(1j * (1.0 - x) * r_dot_q)
        m0 = g0; m_p2 = -(3.0 * g1 + r2 * g2); m_p4 = 15.0 * g2 + 10.0 * r2 * g3 + (r2**2) * g4
        m_pq = -1j * r_dot_q * g1; m_pq2 = -(q2 * g1 + (r_dot_q**2) * g2)
        m_p2_pq = 1j * r_dot_q * (5.0 * g2 + r2 * g3)
        def sum_rr(w): return np.einsum('n,ni,nj->ij', w, rvecs, rvecs)
        def sum_rq_sym(w):
            v = np.einsum('n,ni->i', w, rvecs)
            return np.outer(v, q) + np.outer(q, v)
        PA1 = 2.0 * (np.sum(phase * (5.0 * g2 + r2 * g3)) * I3 + sum_rr(phase * (7.0 * g3 + r2 * g4)))
        PA2 = 2.0 * u * 1j * (np.sum(phase * r_dot_q * g2) * I3 + sum_rq_sym(phase * g2) + sum_rr(phase * r_dot_q * g3))
        PA3 = 2.0 * s * q2 * (np.sum(phase * g1) * I3 + sum_rr(phase * g2))
        PB1 = u * 1j * sum_rq_sym(phase * (5.0 * g2 + r2 * g3))
        PB2 = -u**2 * (2.0 * np.sum(phase * g1) * np.outer(q, q) + sum_rq_sym(phase * r_dot_q * g2))
        PB3 = u * s * q2 * 1j * sum_rq_sym(phase * g1)
        PC  = -2.0 * s * np.sum(phase * (m_p2 + u * m_pq - s * q2 * m0)) * np.outer(q, q)
        val_D = (m_p4 + 2.0 * u * m_p2_pq + u**2 * m_pq2 + (M**2 - 2.0 * s * q2) * m_p2
                 + u * (M**2 - 2.0 * s * q2) * m_pq + s * q2 * (s * q2 - M**2) * m0)
        PD = -np.sum(phase * val_D) * I3
        dTij += wx * np.real(PA1 + PA2 + PA3 + PB1 + PB2 + PB3 + PC + PD)
        dT00 += wx * np.real(np.sum(phase * val_D))
    eM = np.exp(-M * rmag) / (4.0 * np.pi); mr = M * rmag
    h1 = -(mr + 1.0) * eM / rmag**3; h2 = (mr**2 + 3.0 * mr + 3.0) * eM / rmag**5
    Icon_ij = -2.0 * (np.sum(h1) * I3 + np.einsum('n,ni,nj->ij', h2, rvecs, rvecs))
    return dTij - Icon_ij, dT00 - np.trace(Icon_ij)

def kernel_bub_HB(qvec, M, L, nvecs=NVECS6):
    q = np.asarray(qvec, dtype=float); q2 = float(np.dot(q, q))
    rvecs = L * nvecs; rmag = np.linalg.norm(rvecs, axis=1)
    keep = (M * rmag) < 42.0
    if not np.any(keep):
        return np.zeros((3, 3))
    rvecs = rvecs[keep]; rmag = rmag[keep]
    r_dot_q = rvecs @ q; r2 = rmag**2
    xs, ws = np.polynomial.legendre.leggauss(24)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    out = np.zeros((3, 3)); I3 = np.eye(3)
    for x, wx in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(M**2 + s * q2); ar = A * rmag; e = np.exp(-ar) / (8.0 * np.pi)
        g0 = e / A; g1 = -e / rmag; g2 = (ar + 1.0) * e / rmag**3
        phase = np.exp(1j * (1.0 - x) * r_dot_q)
        P1 = -2.0 * (np.sum(phase * g1) * I3 + np.einsum('n,ni,nj->ij', phase * g2, rvecs, rvecs))
        v  = np.einsum('n,ni->i', phase * g1, rvecs)
        P2 = -1j * u * (np.outer(v, q) + np.outer(q, v))
        P3 = -2.0 * s * np.sum(phase * g0) * np.outer(q, q)
        val_tr = -(3.0 * g1 + r2 * g2) - 1j * u * r_dot_q * g1 + (M**2 - s * q2) * g0
        P4 = -np.sum(phase * val_tr) * I3
        out += wx * np.real(P1 + P2 + P3 + P4)
    return out

def compute_FV_c123_HB(qvec, M, L, c1, c2, c3):
    ts, wt = np.polynomial.legendre.leggauss(24)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    Tij = np.zeros((3, 3))
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        Tij += (w * dk4 / np.pi) * (-(2.0 * c1 * M**2 + (c2 + c3) * k4**2) * kernel_bub_HB(qvec, Meff, L)
                                    - c3 * kernel_Op3_HB(qvec, Meff, L)[0])
    return (3.0 / F_PI**2) * Tij

def compute_FV_Delta_HB(qvec, M, L, delta=DELTA_D):
    ts, wt = np.polynomial.legendre.leggauss(28)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    Tij = np.zeros((3, 3))
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        Tij += (w * dk4) * (2.0 / np.pi) * (delta / (k4**2 + delta**2)) * kernel_Op3_HB(qvec, Meff, L)[0]
    return C_DELTA * Tij

def dmN_HB_Op3(M, L):
    z = M * L * UNORMS6
    return (3.0 * G_A**2 * M**2 / (32.0 * np.pi * F_PI**2 * L)) * np.sum(UMULTS6 * np.exp(-z) / UNORMS6)

def P_FV_HB_Op3(M, L):
    z = M * L * UNORMS6
    return (G_A**2 * M**2 / (32.0 * np.pi * F_PI**2 * L)) * np.sum(UMULTS6 * (z + 1.0) * np.exp(-z) / UNORMS6)

def dmN_rel_Op3(M, L, mN_val=M_N):
    umax = math.asinh(mN_val / M)
    us, wu = np.polynomial.legendre.leggauss(48)
    us = 0.5 * umax * (us + 1.0); wu = 0.5 * umax * wu
    r = L * UNORMS6; val = 0.0
    for u, w in zip(us, wu):
        y = math.sinh(u); dy = math.cosh(u); x = y * M / mN_val
        B = math.sqrt((1.0 - x) * M**2 + (x * mN_val)**2)
        z = B * r; keep = z < 45.0
        if np.any(keep):
            val += w * dy * np.sum(UMULTS6[keep] * special.kn(0, z[keep]))
    return (3.0 * G_A**2 * M**3 / (16.0 * np.pi**2 * F_PI**2)) * val

def dmN_c123(M, L, c1, c2, c3):
    z = M * L * UNORMS6; keep = z < 45.0
    zk = z[keep]; mk = UMULTS6[keep]
    return (3.0 * M**4 / (4.0 * np.pi**2 * F_PI**2)) * np.sum(
        mk * ((2.0 * c1 - c3) * special.kn(1, zk) / zk + c2 * special.kn(2, zk) / zk**2)
    )

def dmN_Delta(M, L, delta=DELTA_D):
    ts, wt = np.polynomial.legendre.leggauss(28)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    val = 0.0
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        z = Meff * L * UNORMS6; keep = z < 45.0
        if np.any(keep):
            val += (w * dk4) * (2.0 / np.pi) * (delta / (k4**2 + delta**2)) * (Meff**2 / (4.0 * np.pi * L)) * np.sum(UMULTS6[keep] * np.exp(-z[keep]) / UNORMS6[keep])
    return C_DELTA * val

def P_FV_from_dmN(fn, L):
    eps = 1e-5
    return -(1.0 / 3.0) * L * (fn(L * (1.0 + eps)) - fn(L * (1.0 - eps))) / (2.0 * eps * L)

# ==============================================================================
# PART 2: EXACT 4D COVARIANT BOOSTED-FRAME O(p^3) + O(p^4) FV BChPT
# ==============================================================================
_M2E_FAC = np.array([1j, 1.0, 1.0, 1.0], dtype=complex)
_M2E_SCALE = [1.0]
for _d in range(1, 6):
    _arr = np.ones((4,) * _d, dtype=complex)
    for _ax in range(_d):
        _sh = [1] * _d; _sh[_ax] = 4
        _arr *= _M2E_FAC.reshape(_sh)
    _M2E_SCALE.append(_arr)

_D4 = np.eye(4, dtype=float)
_DD4 = (np.einsum('ab,cd->abcd', _D4, _D4) + np.einsum('ac,bd->abcd', _D4, _D4)
        + np.einsum('ad,bc->abcd', _D4, _D4))
_IDX5_DDV = [(0,1,2,3,4),(0,1,2,4,3),(0,1,3,4,2),
             (0,2,1,3,4),(0,2,1,4,3),(0,2,3,4,1),
             (0,3,1,2,4),(0,3,1,4,2),(0,3,2,4,1),
             (0,4,1,2,3),(0,4,1,3,2),(0,4,2,3,1),
             (1,2,3,4,0),(1,3,2,4,0),(1,4,2,3,0)]
_INV5_DDV = [[p.index(i) for i in range(5)] for p in _IDX5_DDV]
_IDX5_DC  = [(0,1,2,3,4),(0,2,1,3,4),(0,3,1,2,4),(0,4,1,2,3),
             (1,2,0,3,4),(1,3,0,2,4),(1,4,0,2,3),
             (2,3,0,1,4),(2,4,0,1,3),(3,4,0,1,2)]
_INV5_DC  = [[p.index(i) for i in range(5)] for p in _IDX5_DC]

_VPI_C2 = np.zeros((4, 4, 4, 4), dtype=complex)
for _a in range(4):
    for _b in range(4):
        for _mu in range(4):
            for _nu in range(4):
                _VPI_C2[_a, _b, _mu, _nu] = (
                    (1.0 if (_a == _mu and _b == _nu) else 0.0)
                    + (1.0 if (_a == _nu and _b == _mu) else 0.0)
                    - ETA[_mu, _nu] * ETA[_a, _b]
                )

_VC1 = np.zeros((4, 4, 4, 4, 4), dtype=complex)
_VN1 = np.zeros((4, 4, 4, 4, 4), dtype=complex)
for _mu in range(4):
    for _nu in range(4):
        for _a in range(4):
            if _a == _nu:
                _VC1[_a, _mu, _nu] += 0.5 * (GAM[_mu] @ G5)
                _VN1[_a, _mu, _nu] -= 0.5 * GAM[_mu]
            if _a == _mu:
                _VC1[_a, _mu, _nu] += 0.5 * (GAM[_nu] @ G5)
                _VN1[_a, _mu, _nu] -= 0.5 * GAM[_nu]
            _VC1[_a, _mu, _nu] -= ETA[_mu, _nu] * GAML_G5[_a]
            _VN1[_a, _mu, _nu] += ETA[_mu, _nu] * GAM_L[_a]

def slash(v):
    return np.einsum('a,aij->ij', v, GAM_L)

def spinor_u(pvec, m, s_idx=0):
    E = math.sqrt(m**2 + float(np.dot(pvec, pvec)))
    chi = np.array([1.0, 0.0], dtype=complex) if s_idx == 0 else np.array([0.0, 1.0], dtype=complex)
    sig_p = pvec[0]*s1 + pvec[1]*s2 + pvec[2]*s3
    return np.concatenate([math.sqrt(E + m) * chi, (sig_p @ chi) / math.sqrt(E + m)])

def V_N_tree(q1, q2, m):
    q12 = q1 + q2; Sq = slash(q12)
    out = np.zeros((4, 4, 4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            out[mu, nu] = 0.25 * (GAM[mu] * q12[nu] + GAM[nu] * q12[mu]) - ETA[mu, nu] * (0.5 * Sq - m * I4)
    return out

def op_tensors_AJD(p, pp, m):
    P = 0.5 * (p + pp); D = pp - p
    D2 = D[0]**2 - float(np.dot(D[1:], D[1:]))
    OA = np.zeros((4, 4, 4, 4), dtype=complex)
    OJ = np.zeros((4, 4, 4, 4), dtype=complex)
    OD = np.zeros((4, 4, 4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            OA[mu, nu] = (P[mu] * P[nu] / m) * I4
            sig_m = sum(ETA[r, r] * D[r] * SIG_UP[mu, r] for r in range(4))
            sig_n = sum(ETA[r, r] * D[r] * SIG_UP[nu, r] for r in range(4))
            OJ[mu, nu] = (0.5j / m) * (P[mu] * sig_n + P[nu] * sig_m)
            OD[mu, nu] = (0.25 / m) * (D[mu] * D[nu] - ETA[mu, nu] * D2) * I4
    return OA, OJ, OD

def proj_irrep_9(T_M):
    """Project Minkowski upper-index tensor T_M[mu,nu,...] onto 2310.08484 Eqs. (27)-(28)."""
    T00 = T_M[0, 0]
    T11, T22, T33 = T_M[1, 1], T_M[2, 2], T_M[3, 3]
    T12, T13, T23 = T_M[1, 2], T_M[1, 3], T_M[2, 3]
    T01, T02, T03 = -T_M[0, 1], -T_M[0, 2], -T_M[0, 3]
    s2 = math.sqrt(2.0)
    tau1 = [0.5 * (T11 + T22 - T33 + T00), (T11 - T22) / s2, (T33 + T00) / s2]
    tau3 = [s2 * T12, s2 * T13, -1j * s2 * T01, s2 * T23, -1j * s2 * T02, -1j * s2 * T03]
    return tau1, tau3

def bessel_moments_4D(N_prop, Mval, L_vec, s_shift, max_deg=5, nvecs=NVECS3, z_cut=19.0):
    """Fast exact Minkowski 4D Poisson-summed loop moments exploiting r_0 = 0 (3D spatial torus)."""
    L_arr = np.asarray(L_vec, dtype=float)
    L_min = float(L_arr) if L_arr.ndim == 0 else float(np.min(L_arr))
    if Mval * L_min >= z_cut:
        return None
    rvecs = nvecs * L_min if L_arr.ndim == 0 else nvecs * L_arr[None, :]
    rmag = np.linalg.norm(rvecs, axis=1)
    z = Mval * rmag
    keep = z < z_cut
    if not np.any(keep):
        return None
    rvecs = rvecs[keep]; rmag = rmag[keep]; z = z[keep]
    phase = np.exp(1j * (rvecs @ s_shift))
    pref_base = 1j * ((-1.0) ** N_prop) / (8.0 * np.pi**2 * math.gamma(N_prop) * (2.0 ** (N_prop - 2)))
    fk = [phase * ((-1.0) ** k) * pref_base * (Mval ** (k + 2 - N_prop)) * (rmag ** (N_prop - 2 - k))
          * special.kn(abs(N_prop - 2 - k), z) for k in range(max_deg + 1)]
    out_M = [np.sum(fk[0])]
    if max_deg >= 1:
        v1 = np.zeros(4, dtype=complex); v1[1:] = fk[1] @ rvecs
        out_M.append((-1j) * v1 * _M2E_SCALE[1])
    if max_deg >= 2:
        s1 = np.sum(fk[1]); m2 = np.zeros((4, 4), dtype=complex); m2[1:, 1:] = (rvecs.T * fk[2]) @ rvecs
        out_M.append((-1.0) * (s1 * _D4 + m2) * _M2E_SCALE[2])
    if max_deg >= 3:
        v2 = np.zeros(4, dtype=complex); v2[1:] = fk[2] @ rvecs
        t3 = np.zeros((4, 4, 4), dtype=complex)
        t3[1:, 1:, 1:] = np.einsum('n,na,nb,nc->abc', fk[3], rvecs, rvecs, rvecs)
        T3 = (np.einsum('ab,c->abc', _D4, v2) + np.einsum('ac,b->abc', _D4, v2)
              + np.einsum('bc,a->abc', _D4, v2) + t3)
        out_M.append((1j) * T3 * _M2E_SCALE[3])
    if max_deg >= 4:
        s2 = np.sum(fk[2]); m3 = np.zeros((4, 4), dtype=complex); m3[1:, 1:] = (rvecs.T * fk[3]) @ rvecs
        t4 = np.zeros((4, 4, 4, 4), dtype=complex)
        t4[1:, 1:, 1:, 1:] = np.einsum('n,na,nb,nc,nd->abcd', fk[4], rvecs, rvecs, rvecs, rvecs)
        dr = (np.einsum('ab,cd->abcd', _D4, m3) + np.einsum('ac,bd->abcd', _D4, m3)
              + np.einsum('ad,bc->abcd', _D4, m3) + np.einsum('bc,ad->abcd', _D4, m3)
              + np.einsum('bd,ac->abcd', _D4, m3) + np.einsum('cd,ab->abcd', _D4, m3))
        out_M.append((s2 * _DD4 + dr + t4) * _M2E_SCALE[4])
    if max_deg >= 5:
        v3 = np.zeros(4, dtype=complex); v3[1:] = fk[3] @ rvecs
        c4 = np.zeros((4, 4, 4), dtype=complex)
        c4[1:, 1:, 1:] = np.einsum('n,na,nb,nc->abc', fk[4], rvecs, rvecs, rvecs)
        t5 = np.zeros((4, 4, 4, 4, 4), dtype=complex)
        rr = rvecs[:, :, None] * rvecs[:, None, :]
        rrr = rr[:, :, :, None] * rvecs[:, None, None, :]
        t5[1:, 1:, 1:, 1:, 1:] = np.einsum('nab,ncde->abcde', fk[5][:, None, None] * rr, rrr)
        base_ddv = np.einsum('ab,cd,e->abcde', _D4, _D4, v3)
        T5 = t5
        for invp in _INV5_DDV: T5 += np.transpose(base_ddv, invp)
        base_dc = np.einsum('ab,cde->abcde', _D4, c4)
        for invp in _INV5_DC: T5 += np.transpose(base_dc, invp)
        out_M.append((-1j) * T5 * _M2E_SCALE[5])
    return out_M

def poly_mul_mat(P, Q, max_deg=5):
    out = {}
    for d1, A in P.items():
        A2 = A.reshape(-1, 4, 4)
        for d2, B in Q.items():
            d = d1 + d2
            if d > max_deg: continue
            B2 = B.reshape(-1, 4, 4)
            C = np.einsum('pij,qjk->pqik', A2, B2).reshape((4,) * d + (4, 4))
            out[d] = C if d not in out else (out[d] + C)
    return out

def poly_contract(P, moments):
    res = None
    for d, coeff in P.items():
        if d == 0:
            term = coeff * moments[0]
        else:
            m = moments[d].reshape(-1); c = coeff.reshape(len(m), -1)
            term = (m @ c).reshape(coeff.shape[d:])
        res = term if res is None else (res + term)
    return res

def poly_slash_g5(shift):
    return {0: np.einsum('a,aij->ij', shift, GAML_G5), 1: GAML_G5}

def poly_Snum(shift, m):
    return {0: np.einsum('a,aij->ij', shift, GAM_L) + m * I4, 1: -GAM_L}

def poly_Vpi(s1, s2, M):
    s12_dot = s1[0]*s2[0] - float(np.dot(s1[1:], s2[1:]))
    c0 = np.outer(s1, s2) + np.outer(s2, s1) - ETA * (s12_dot - M**2)
    c1 = np.zeros((4, 4, 4), dtype=complex)
    s12 = s1 + s2; s12_l = ETA @ s12
    for a in range(4):
        c1[a, a, :] += s12; c1[a, :, a] += s12; c1[a] -= ETA * s12_l[a]
    return {0: c0, 1: c1, 2: _VPI_C2}

def compute_FV_Sigma_Op3(p, M, L_vec, m=M_N, n_u=14, nvecs=NVECS3, z_cut=19.0):
    p = np.asarray(p, dtype=float)
    p2 = p[0]**2 - float(np.dot(p[1:], p[1:]))
    umax = math.asinh(m / M)
    us, wu = np.polynomial.legendre.leggauss(n_u)
    us = 0.5 * umax * (us + 1.0); wu = 0.5 * umax * wu
    Sig = np.zeros((4, 4), dtype=complex)
    for u, w in zip(us, wu):
        y = math.sinh(u); dy = math.cosh(u); x = y * M / m; dx = dy * M / m * w
        B = math.sqrt((1.0 - x) * M**2 + x * m**2 - x * (1.0 - x) * p2)
        s0 = x * p
        moms = bessel_moments_4D(2, B, L_vec, s0[1:], max_deg=3, nvecs=nvecs, z_cut=z_cut)
        if moms is None: continue
        P1 = poly_slash_g5(s0)
        P123 = poly_mul_mat(poly_mul_mat(P1, poly_Snum((1.0 - x) * p, m), 2), P1, 3)
        Sig += dx * poly_contract(P123, moms)
    return (+1j * C_COV3) * Sig

def compute_FV_Gamma_Op3(p, pp, M, L_vec, m=M_N, n_u=10, n_x=6, nvecs=NVECS3, z_cut=19.0):
    p = np.asarray(p, dtype=float); pp = np.asarray(pp, dtype=float)
    Delta = pp - p
    Q2 = -(Delta[0]**2 - float(np.dot(Delta[1:], Delta[1:])))
    p2 = p[0]**2 - float(np.dot(p[1:], p[1:]))
    pp2 = pp[0]**2 - float(np.dot(pp[1:], pp[1:]))
    umax = math.asinh(m / M)
    us, wu = np.polynomial.legendre.leggauss(n_u); us = 0.5 * umax * (us + 1.0); wu = 0.5 * umax * wu
    xs, wx = np.polynomial.legendre.leggauss(n_x); xs = 0.5 * (xs + 1.0); wx = 0.5 * wx
    G_bc = np.zeros((4, 4, 4, 4), dtype=complex)
    G_a  = np.zeros((4, 4, 4, 4), dtype=complex)
    G_d  = np.zeros((4, 4, 4, 4), dtype=complex)
    for u, w_u in zip(us, wu):
        y = math.sinh(u); dy = math.cosh(u); t = y * M / m; dt = dy * M / m * w_u
        for is_b, qv, q2 in [(True, pp, pp2), (False, p, p2)]:
            Bq = math.sqrt((1.0 - t) * M**2 + t * m**2 - t * (1.0 - t) * q2); sq = t * qv
            moms = bessel_moments_4D(2, Bq, L_vec, sq[1:], max_deg=3, nvecs=nvecs, z_cut=z_cut)
            if moms is None: continue
            Pq = (poly_mul_mat(poly_slash_g5(sq), poly_Snum((1.0 - t) * qv, m), 2) if is_b
                  else poly_mul_mat(poly_Snum((1.0 - t) * qv, m), poly_slash_g5(sq), 2))
            E0 = poly_contract(Pq, moms)
            Ea = np.einsum('a,ij->aij', sq, E0)
            for d, coeff in Pq.items():
                Ea += (moms[d + 1].reshape(-1, 4).T @ coeff.reshape(4**d, 16)).reshape(4, 4, 4)
            G_bc += dt * (np.einsum('aij,amnjk->mnik', Ea, _VC1) if is_b else np.einsum('amnij,ajk->mnik', _VC1, Ea))
        for x, w_x in zip(xs, wx):
            a3 = t; a1 = (1.0 - t) * (1.0 - x); a2 = (1.0 - t) * x
            s1 = -a2 * Delta + a3 * p; s2 = s1 + Delta
            s1_sq = s1[0]**2 - float(np.dot(s1[1:], s1[1:]))
            M_a = math.sqrt((a1 + a2) * M**2 + a3 * m**2 + s1_sq + a2 * Q2 - a3 * p2)
            moms_a = bessel_moments_4D(3, M_a, L_vec, s1[1:], max_deg=5, nvecs=nvecs, z_cut=z_cut)
            if moms_a is not None:
                P_dir = poly_mul_mat(poly_mul_mat(poly_slash_g5(s2), poly_Snum(p - s1, m), 2), poly_slash_g5(s1), 3)
                Vpi = poly_Vpi(s1, s2, M)
                val_a = np.zeros((4, 4, 4, 4), dtype=complex)
                for d1, Pd in P_dir.items():
                    c1 = Pd.reshape(4**d1, 16)
                    for d2, Vd in Vpi.items():
                        val_a += np.transpose((c1.T @ moms_a[d1 + d2].reshape(4**d1, 4**d2) @ Vd.reshape(4**d2, 16)).reshape(4, 4, 4, 4), (2, 3, 0, 1))
                G_a += (2.0 * (1.0 - t) * dt * w_x) * val_a
            a1d = t * (1.0 - x); a2d = t * x; a3d = 1.0 - t
            sd = a1d * p + a2d * pp
            sd_sq = sd[0]**2 - float(np.dot(sd[1:], sd[1:]))
            M_d = math.sqrt(a3d * M**2 + t * m**2 + sd_sq - a1d * p2 - a2d * pp2)
            moms_d = bessel_moments_4D(3, M_d, L_vec, sd[1:], max_deg=5, nvecs=nvecs, z_cut=z_cut)
            if moms_d is not None:
                P_sk = poly_slash_g5(sd)
                PL = poly_mul_mat(P_sk, poly_Snum(pp - sd, m), 2)
                PR = poly_mul_mat(poly_Snum(p - sd, m), P_sk, 2)
                q12_0 = p + pp - 2.0 * sd; Sq12 = np.einsum('a,aij->ij', q12_0, GAM_L)
                VN0 = np.zeros((4, 4, 4, 4), dtype=complex)
                for mu in range(4):
                    for nu in range(4):
                        VN0[mu, nu] = 0.25 * (GAM[mu] * q12_0[nu] + GAM[nu] * q12_0[mu]) - ETA[mu, nu] * (0.5 * Sq12 - m * I4)
                ELR0 = np.zeros((4, 4, 4, 4), dtype=complex)
                ELR1 = np.zeros((4, 4, 4, 4, 4), dtype=complex)
                for d1, Lc in PL.items():
                    Lf = Lc.reshape(4**d1, 16)
                    for d2, Rc in PR.items():
                        Rf = Rc.reshape(4**d2, 16)
                        ELR0 += (Lf.T @ moms_d[d1 + d2].reshape(4**d1, 4**d2) @ Rf).reshape(4, 4, 4, 4)
                        tmp1 = (Lf.T @ moms_d[d1 + d2 + 1].reshape(4**d1, (4**d2) * 4)).reshape(16, 4**d2, 4)
                        ELR1 += np.einsum('ipa,pj->aij', tmp1, Rf).reshape(4, 4, 4, 4, 4)
                G_d += (2.0 * t * dt * w_x) * (np.einsum('ijkl,mnjk->mnil', ELR0, VN0) + np.einsum('aijkl,amnjk->mnil', ELR1, _VN1))
    return (-1j * C_COV3) * (-G_a + G_bc - G_d)

def compute_FV_c123_4D(p, pp, M, L_vec, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, m=M_N, n_x=10, nvecs=NVECS3, z_cut=19.0):
    p = np.asarray(p, dtype=float); pp = np.asarray(pp, dtype=float)
    Delta = pp - p; P = 0.5 * (p + pp)
    Q2 = -(Delta[0]**2 - float(np.dot(Delta[1:], Delta[1:])))
    def dot(a, b): return a[0]*b[0] - float(np.dot(a[1:], b[1:]))
    moms1 = bessel_moments_4D(1, M, L_vec, np.zeros(3), max_deg=2, nvecs=nvecs, z_cut=z_cut)
    if moms1 is None:
        moms1 = [0.0j, np.zeros(4, dtype=complex), np.zeros((4, 4), dtype=complex)]
    p_l = ETA @ p; pp_l = ETA @ pp
    Sig_p_sc  = (3.0j / F_PI**2) * (2.0 * c1 * M**2 * moms1[0] - c3 * np.sum(ETA * moms1[2]) - (c2 / m**2) * (p_l @ moms1[2] @ p_l))
    Sig_pp_sc = (3.0j / F_PI**2) * (2.0 * c1 * M**2 * moms1[0] - c3 * np.sum(ETA * moms1[2]) - (c2 / m**2) * (pp_l @ moms1[2] @ pp_l))
    xs, wx = np.polynomial.legendre.leggauss(n_x); xs = 0.5 * (xs + 1.0); wx = 0.5 * wx
    B_c1 = np.zeros((4, 4), dtype=complex); B_c3 = np.zeros((4, 4), dtype=complex); B_c2 = np.zeros((4, 4), dtype=complex)
    for x, w in zip(xs, wx):
        s1 = -x * Delta; s2 = (1.0 - x) * Delta
        Mb = math.sqrt(M**2 + x * (1.0 - x) * Q2)
        moms2 = bessel_moments_4D(2, Mb, L_vec, s1[1:], max_deg=4, nvecs=nvecs, z_cut=z_cut)
        if moms2 is None: continue
        Vpi = poly_Vpi(s1, s2, M)
        B_c1 += w * poly_contract(Vpi, moms2)
        S_k12 = {0: dot(s1, s2), 1: ETA @ (s1 + s2), 2: ETA}
        val3 = np.zeros((4, 4), dtype=complex)
        for d1, Sc in S_k12.items():
            c1f = np.atleast_1d(Sc).reshape(4**d1)
            for d2, Vc in Vpi.items():
                val3 += (c1f @ moms2[d1 + d2].reshape(4**d1, 4**d2) @ Vc.reshape(4**d2, 16)).reshape(4, 4)
        B_c3 += w * val3
        S_c2 = {0: 0.0, 1: np.zeros(4), 2: np.zeros((4, 4))}
        for qv, ql in [(p, p_l), (pp, pp_l)]:
            qs1 = dot(qv, s1); qs2 = dot(qv, s2)
            S_c2[0] += 0.5 * qs1 * qs2 / m**2
            S_c2[1] += 0.5 * (qs1 + qs2) * ql / m**2
            S_c2[2] += 0.5 * np.outer(ql, ql) / m**2
        val2 = np.zeros((4, 4), dtype=complex)
        for d1, Sc in S_c2.items():
            c1f = np.atleast_1d(Sc).reshape(4**d1)
            for d2, Vc in Vpi.items():
                val2 += (c1f @ moms2[d1 + d2].reshape(4**d1, 4**d2) @ Vc.reshape(4**d2, 16)).reshape(4, 4)
        B_c2 += w * val2
    T_c1 = ETA * (2.0 * M**2 * moms1[0])
    T_c3 = 2.0 * moms1[2] - ETA * np.sum(ETA * moms1[2])
    p_m2 = moms1[2] @ p_l; pp_m2 = moms1[2] @ pp_l
    T_c2_L1 = (np.outer(p_m2, p) + np.outer(p, p_m2) + np.outer(pp_m2, pp) + np.outer(pp, pp_m2)) / m**2
    D_l = ETA @ Delta; D_m2 = moms1[2] @ D_l
    T_c2_L2 = (np.outer(D_m2, Delta) + np.outer(Delta, D_m2) - dot(Delta, Delta) * moms1[2]) / (2.0 * m**2)
    T_c2_L3 = ETA * (0.5 * (p_l @ moms1[2] @ p_l + pp_l @ moms1[2] @ pp_l) / m**2)
    P_l = ETA @ P; Pm2_u = moms1[2] @ P_l
    sig_D = np.zeros((4, 4, 4), dtype=complex)
    for mu in range(4):
        sig_D[mu] = sum(ETA[r, r] * Delta[r] * SIG_UP[r, mu] for r in range(4))
    T_c2_spin = np.zeros((4, 4, 4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            T_c2_spin[mu, nu] = (Pm2_u[nu] * sig_D[mu] + Pm2_u[mu] * sig_D[nu]) / (2.0 * m**2)
    return {
        'Sig_p': Sig_p_sc * I4, 'Sig_pp': Sig_pp_sc * I4,
        'B_c1': B_c1, 'T_c1': T_c1, 'B_c3': B_c3, 'T_c3': T_c3,
        'B_c2': B_c2, 'T_c2_L1': T_c2_L1, 'T_c2_L2': T_c2_L2, 'T_c2_L3': T_c2_L3, 'T_c2_spin': T_c2_spin,
    }

_SE_CACHE = {}
def get_dE_dPi_total(pvec, M, L_vec, m, include_c123=True, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, n_u=14, z_cut=19.0, nvecs=NVECS3):
    L_key = tuple(np.round(np.atleast_1d(L_vec), 8))
    key = (tuple(np.round(pvec, 8)), M, L_key, round(m, 8), include_c123, c1, c2, c3, n_u, z_cut, len(nvecs))
    if key in _SE_CACHE:
        return _SE_CACHE[key]
    Ep = math.sqrt(m**2 + float(np.dot(pvec, pvec)))
    p4 = np.array([Ep, *pvec]); eps = 1e-5
    def Sig_tot(q4):
        S = compute_FV_Sigma_Op3(q4, M, L_vec, m=m, n_u=n_u, nvecs=nvecs, z_cut=z_cut)
        if include_c123:
            S = S + compute_FV_c123_4D(q4, q4, M, L_vec, c1, c2, c3, m=m, n_x=8, nvecs=nvecs, z_cut=z_cut)['Sig_p']
        return S
    Sig = Sig_tot(p4)
    dSig = (Sig_tot(p4 + np.array([eps, 0, 0, 0])) - Sig_tot(p4 - np.array([eps, 0, 0, 0]))) / (2.0 * eps)
    u0 = spinor_u(pvec, m, 0)
    dE = float(np.real((u0.conj() @ g0 @ Sig @ u0) / (2.0 * Ep)))
    rho = 0.05; n_c = 12
    zs = rho * np.exp(2j * np.pi * np.arange(n_c) / n_c)
    A0 = Ep * g0 - pvec[0]*g1 - pvec[1]*g2 - pvec[2]*g3 - m * I4
    A1 = dE * g0 - Sig; B0 = g0; B1 = -dSig; lam = 1e-4
    def res_at(lm):
        tot = np.zeros((4, 4), dtype=complex)
        for zc in zs:
            tot += zc * np.linalg.inv((A0 + lm * A1) + zc * (B0 + lm * B1))
        return 2.0 * (Ep + lm * dE) * (tot / n_c)
    dPi = (res_at(+lam) - res_at(-lam)) / (2.0 * lam)
    _SE_CACHE[key] = (dE, dPi, Sig)
    return dE, dPi, Sig

def eval_ratio_shift_pair(pvec, ppvec, M, L, m=M_N_LAT, include_c123=True, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO,
                          spin_channels=[(0, 0)], n_u=10, n_x=6, z_cut=19.0):
    pvec = np.asarray(pvec, dtype=float); ppvec = np.asarray(ppvec, dtype=float)
    Ep = math.sqrt(m**2 + float(np.dot(pvec, pvec))); Epp = math.sqrt(m**2 + float(np.dot(ppvec, ppvec)))
    p4 = np.array([Ep, *pvec]); pp4 = np.array([Epp, *ppvec])
    dEp, dPi_p, _   = get_dE_dPi_total(pvec, M, L, m, include_c123, c1, c2, c3, n_u=n_u+4, z_cut=z_cut)
    dEpp, dPi_pp, _ = get_dE_dPi_total(ppvec, M, L, m, include_c123, c1, c2, c3, n_u=n_u+4, z_cut=z_cut)
    dmN0, _, _      = get_dE_dPi_total(np.zeros(3), M, L, m, include_c123, c1, c2, c3, n_u=n_u+4, z_cut=z_cut)
    dGam = compute_FV_Gamma_Op3(p4, pp4, M, L, m=m, n_u=n_u, n_x=n_x, z_cut=z_cut)
    if include_c123:
        rc = compute_FV_c123_4D(p4, pp4, M, L, c1, c2, c3, m=m, n_x=n_x+4, z_cut=z_cut)
        pref = 3.0j / F_PI**2
        G_sc = (c1 * (2.0 * M**2 * rc['B_c1'] + rc['T_c1'])
                + c2 * (-rc['B_c2'] + rc['T_c2_L1'] - rc['T_c2_L2'] - rc['T_c2_L3'])
                + c3 * (-rc['B_c3'] + rc['T_c3']))
        dGam = dGam + pref * (np.einsum('mn,ij->mnij', G_sc, I4) - 1j * c2 * rc['T_c2_spin'])
    VN0 = V_N_tree(p4, pp4, m)
    dVN_kin = V_N_tree(p4 + np.array([dEp, 0, 0, 0]), pp4 + np.array([dEpp, 0, 0, 0]), m) - VN0
    dGtot = dVN_kin + dGam
    Pi0_p = slash(p4) + m * I4; Pi0_pp = slash(pp4) + m * I4
    def tree_ratio_tensor(m_val, sp, s):
        ep = math.sqrt(m_val**2 + float(np.dot(pvec, pvec))); epp = math.sqrt(m_val**2 + float(np.dot(ppvec, ppvec)))
        q = np.array([ep, *pvec]); qp = np.array([epp, *ppvec])
        P0p = slash(q) + m_val * I4; P0pp = slash(qp) + m_val * I4
        vn = V_N_tree(q, qp, m_val); Gss = GAM_PROJ[sp][s]
        return np.einsum('ab,bc,mncd,da->mn', Gss, P0pp, vn, P0p) / (4.0 * math.sqrt(ep * epp * (ep + m_val) * (epp + m_val)))
    OA, OJ, OD = op_tensors_AJD(p4, pp4, m)
    t1A, t3A = proj_irrep_9(OA); t1J, t3J = proj_irrep_9(OJ); t1D, t3D = proj_irrep_9(OD)
    den0 = 4.0 * math.sqrt(Ep * Epp * (Ep + m) * (Epp + m))
    rows_t1, rows_t3 = [], []
    eps_m = 1e-5; max_ward = 0.0
    Delta4 = pp4 - p4; dDelta4 = np.array([dEpp - dEp, 0.0, 0.0, 0.0])
    for sp, s in spin_channels:
        Gss = GAM_PROJ[sp][s]; Gpp = GAM_PROJ[sp][sp]; Gp0 = GAM_PROJ[s][s]
        M0 = np.einsum('ab,bc,mncd,da->mn', Gss, Pi0_pp, VN0, Pi0_p)
        dM = (np.einsum('ab,bc,mncd,da->mn', Gss, dPi_pp, VN0, Pi0_p)
              + np.einsum('ab,bc,mncd,da->mn', Gss, Pi0_pp, dGtot, Pi0_p)
              + np.einsum('ab,bc,mncd,da->mn', Gss, Pi0_pp, VN0, dPi_p))
        for nu in range(4):
            w = sum(ETA[mu, mu] * (Delta4[mu] * dM[mu, nu] + dDelta4[mu] * M0[mu, nu]) for mu in range(4))
            max_ward = max(max_ward, abs(w))
        dlnD = 0.5 * (dEpp/Epp + dEp/Ep + np.trace(Gpp @ dPi_pp)/np.trace(Gpp @ Pi0_pp) + np.trace(Gp0 @ dPi_p)/np.trace(Gp0 @ Pi0_p))
        dR_dm = (tree_ratio_tensor(m + eps_m, sp, s) - tree_ratio_tensor(m - eps_m, sp, s)) / (2.0 * eps_m)
        dR_lat = (dM - dlnD * M0) / den0 - dR_dm * dmN0
        dR_t1, dR_t3 = proj_irrep_9(dR_lat)
        for ell in range(3):
            kA = np.trace(Gss @ Pi0_pp @ t1A[ell] @ Pi0_p) / den0
            kJ = np.trace(Gss @ Pi0_pp @ t1J[ell] @ Pi0_p) / den0
            kD = np.trace(Gss @ Pi0_pp @ t1D[ell] @ Pi0_p) / den0
            dr = dR_t1[ell]
            for pn, vA, vJ, vD, vR in [('Re', kA.real, kJ.real, kD.real, dr.real), ('Im', kA.imag, kJ.imag, kD.imag, dr.imag)]:
                if max(abs(vA), abs(vJ), abs(vD)) > 1e-10:
                    rows_t1.append((vA, vJ, vD, vR, ell + 1, sp, s, pn))
        for ell in range(6):
            kA = np.trace(Gss @ Pi0_pp @ t3A[ell] @ Pi0_p) / den0
            kJ = np.trace(Gss @ Pi0_pp @ t3J[ell] @ Pi0_p) / den0
            kD = np.trace(Gss @ Pi0_pp @ t3D[ell] @ Pi0_p) / den0
            dr = dR_t3[ell]
            for pn, vA, vJ, vD, vR in [('Re', kA.real, kJ.real, kD.real, dr.real), ('Im', kA.imag, kJ.imag, kD.imag, dr.imag)]:
                if max(abs(vA), abs(vJ), abs(vD)) > 1e-10:
                    rows_t3.append((vA, vJ, vD, vR, ell + 1, sp, s, pn))
    return rows_t1, rows_t3, max_ward

def compute_orbit_tensors(np_int, npp_int, M=M_PI_A, L=L_A, m=M_N_LAT, n_u=10, n_x=6):
    pvec = (2.0 * np.pi / L) * np.array(np_int, dtype=float)
    ppvec = (2.0 * np.pi / L) * np.array(npp_int, dtype=float)
    Ep = math.sqrt(m**2 + float(np.dot(pvec, pvec))); Epp = math.sqrt(m**2 + float(np.dot(ppvec, ppvec)))
    p4 = np.array([Ep, *pvec]); pp4 = np.array([Epp, *ppvec])
    def se_pack(inc, c1, c2, c3):
        dEp, dPi_p, _   = get_dE_dPi_total(pvec, M, L, m, inc, c1, c2, c3, n_u=n_u+4)
        dEpp, dPi_pp, _ = get_dE_dPi_total(ppvec, M, L, m, inc, c1, c2, c3, n_u=n_u+4)
        dm0, _, _       = get_dE_dPi_total(np.zeros(3), M, L, m, inc, c1, c2, c3, n_u=n_u+4)
        return dEp, dEpp, dPi_p, dPi_pp, dm0
    se3 = se_pack(False, 0, 0, 0); se_y = se_pack(True, C1_YAO, C2_YAO, C3_YAO); se_s = se_pack(True, C1_SIE, C2_SIE, C3_SIE)
    dGam3 = compute_FV_Gamma_Op3(p4, pp4, M, L, m=m, n_u=n_u, n_x=n_x)
    rc = compute_FV_c123_4D(p4, pp4, M, L, 1.0, 1.0, 1.0, m=m, n_x=n_x+4)
    pref = 3.0j / F_PI**2
    def g_c123(c1, c2, c3):
        G_sc = (c1 * (2.0 * M**2 * rc['B_c1'] + rc['T_c1'])
                + c2 * (-rc['B_c2'] + rc['T_c2_L1'] - rc['T_c2_L2'] - rc['T_c2_L3'])
                + c3 * (-rc['B_c3'] + rc['T_c3']))
        return pref * (np.einsum('mn,ij->mnij', G_sc, I4) - 1j * c2 * rc['T_c2_spin'])
    VN0 = V_N_tree(p4, pp4, m); Pi0_p = slash(p4) + m * I4; Pi0_pp = slash(pp4) + m * I4
    def build_T(se, dGam):
        dEp, dEpp, dPi_p, dPi_pp, dm0 = se
        dVN_kin = V_N_tree(p4 + np.array([dEp, 0, 0, 0]), pp4 + np.array([dEpp, 0, 0, 0]), m) - VN0
        dGtot = dVN_kin + dGam
        T_d = (np.einsum('ab,mnbc,cd->mnad', dPi_pp, VN0, Pi0_p)
               + np.einsum('ab,mnbc,cd->mnad', Pi0_pp, dGtot, Pi0_p)
               + np.einsum('ab,mnbc,cd->mnad', Pi0_pp, VN0, dPi_p))
        return {'dEp': dEp, 'dEpp': dEpp, 'dPi_p': dPi_p, 'dPi_pp': dPi_pp, 'dm0': dm0, 'T_d': T_d}
    T0 = np.einsum('ab,mnbc,cd->mnad', Pi0_pp, VN0, Pi0_p)
    eps_m = 1e-5
    def T0_norm(mv):
        ep = math.sqrt(mv**2 + float(np.dot(pvec, pvec))); epp = math.sqrt(mv**2 + float(np.dot(ppvec, ppvec)))
        q = np.array([ep, *pvec]); qp = np.array([epp, *ppvec])
        return np.einsum('ab,mnbc,cd->mnad', slash(qp)+mv*I4, V_N_tree(q, qp, mv), slash(q)+mv*I4) / (4.0*math.sqrt(ep*epp*(ep+mv)*(epp+mv)))
    dT0_dm = (T0_norm(m + eps_m) - T0_norm(m - eps_m)) / (2.0 * eps_m)
    return {
        'pvec': pvec, 'ppvec': ppvec, 'Ep': Ep, 'Epp': Epp, 'Pi0_p': Pi0_p, 'Pi0_pp': Pi0_pp,
        'T0': T0, 'dT0_dm': dT0_dm,
        'Op3': build_T(se3, dGam3),
        'Yao': build_T(se_y, dGam3 + g_c123(C1_YAO, C2_YAO, C3_YAO)),
        'Sie': build_T(se_s, dGam3 + g_c123(C1_SIE, C2_SIE, C3_SIE)),
    }

# Constant (9, 4, 4) linear map from Minkowski upper-index T_M^{mu nu} to 2310.08484 Eqs. (27)-(28)
# (0..2 = tau1, 3..8 = tau3):
_P9_MAT = np.zeros((9, 4, 4), dtype=complex)
_s2 = math.sqrt(2.0)
_P9_MAT[0, 1, 1] = 0.5; _P9_MAT[0, 2, 2] = 0.5; _P9_MAT[0, 3, 3] = -0.5; _P9_MAT[0, 0, 0] = 0.5
_P9_MAT[1, 1, 1] = 1.0/_s2; _P9_MAT[1, 2, 2] = -1.0/_s2
_P9_MAT[2, 3, 3] = 1.0/_s2; _P9_MAT[2, 0, 0] = 1.0/_s2
_P9_MAT[3, 1, 2] = _s2
_P9_MAT[4, 1, 3] = _s2
_P9_MAT[5, 0, 1] = +1j * _s2   # -i sqrt2 * T_01 = -i sqrt2 * (-T^{01}) = +i sqrt2 * T^{01}
_P9_MAT[6, 2, 3] = _s2
_P9_MAT[7, 0, 2] = +1j * _s2
_P9_MAT[8, 0, 3] = +1j * _s2

def rows_from_rotated_orbit_batch(orb_data, oh_idx, model_keys, spin_channels, m=M_N_LAT):
    """Bit-exact vectorized O_h orbit rotation producing K (tau1/tau3) & dR for all model_keys in one pass."""
    R, Lam, S, Sinv = OH_GROUP[oh_idx]
    pvec = R @ orb_data['pvec']; ppvec = R @ orb_data['ppvec']
    Ep, Epp = orb_data['Ep'], orb_data['Epp']
    p4 = np.array([Ep, *pvec]); pp4 = np.array([Epp, *ppvec])
    den0 = 4.0 * math.sqrt(Ep * Epp * (Ep + m) * (Epp + m))

    # Rotate shared tensors ONCE:
    Pi0_p_r  = S @ orb_data['Pi0_p'] @ Sinv
    Pi0_pp_r = S @ orb_data['Pi0_pp'] @ Sinv
    # Notice: tr(Gss @ S @ T^{ab} @ Sinv) = tr((Sinv @ Gss @ S) @ T^{ab})!
    # Avoids rotating 4x4x4x4 Dirac indices completely (20x faster & bit-exact)!
    n_sp = len(spin_channels)
    G_rot = np.array([Sinv @ GAM_PROJ[sp][s] @ S for sp, s in spin_channels])  # (n_sp, 4, 4)
    GPi   = np.array([Pi0_p_r @ GAM_PROJ[sp][s] @ Pi0_pp_r for sp, s in spin_channels])  # (n_sp, 4, 4)
    # Transform _P9_MAT by Lam: P9_Lam[o, a, b] = sum_{m,n} _P9_MAT[o, m, n] Lam[m, a] Lam[n, b]
    P9_L = np.einsum('omn,ma,nb->oab', _P9_MAT, Lam, Lam)  # (9, 4, 4)

    # Shared tree M0 and dR_dm in canonical frame, then mapped by P9_L:
    M0_c    = np.einsum('sji,abij->sab', G_rot, orb_data['T0'])       # (n_sp, 4, 4)
    dR_dm_c = np.einsum('sji,abij->sab', G_rot, orb_data['dT0_dm'])   # (n_sp, 4, 4)
    M0_9    = np.einsum('oab,sab->so', P9_L, M0_c)                    # (n_sp, 9)
    dR_dm_9 = np.einsum('oab,sab->so', P9_L, dR_dm_c)                 # (n_sp, 9)

    # Kinematic coefficients (KA, KJ, KD) in rotated frame:
    OA, OJ, OD = op_tensors_AJD(p4, pp4, m)
    O_stack = np.stack([OA, OJ, OD], axis=0)                          # (3, 4, 4, 4, 4)
    K_mn = np.einsum('sji,kmnij->ksmn', GPi, O_stack) / den0          # (3, n_sp, 4, 4)
    K_9  = np.einsum('omn,ksmn->kso', _P9_MAT, K_mn)                  # (3, n_sp, 9)

    # Real & imag stacked: shape (2*n_sp*3, 3) for tau1, (2*n_sp*6, 3) for tau3:
    K_t1_c = K_9[:, :, :3].reshape(3, -1).T                           # (n_sp*3, 3)
    K_t3_c = K_9[:, :, 3:].reshape(3, -1).T                           # (n_sp*6, 3)
    K_t1 = np.vstack([K_t1_c.real, K_t1_c.imag])
    K_t3 = np.vstack([K_t3_c.real, K_t3_c.imag])
    m1 = np.max(np.abs(K_t1), axis=1) > 1e-10
    m3 = np.max(np.abs(K_t3), axis=1) > 1e-10
    K_t1 = K_t1[m1]; K_t3 = K_t3[m3]

    # Precompute tr(Gpp @ Pi0_pp_r) & rotated diagonal spin projectors in canonical frame:
    Gpp_rot = [Sinv @ GAM_PROJ[sp][sp] @ S for sp, _ in spin_channels]
    Gp0_rot = [Sinv @ GAM_PROJ[s][s]   @ S for _, s  in spin_channels]
    tr_pp0  = np.array([np.trace(Gpp_rot[i] @ orb_data['Pi0_pp']) for i in range(n_sp)])
    tr_p0   = np.array([np.trace(Gp0_rot[i] @ orb_data['Pi0_p'])  for i in range(n_sp)])

    dR_t1_out, dR_t3_out = {}, {}
    for mk in model_keys:
        md = orb_data[mk]
        dM_c = np.einsum('sji,abij->sab', G_rot, md['T_d'])
        dM_9 = np.einsum('oab,sab->so', P9_L, dM_c)
        dlnD = np.array([
            0.5 * (md['dEpp']/Epp + md['dEp']/Ep
                   + np.trace(Gpp_rot[i] @ md['dPi_pp']) / tr_pp0[i]
                   + np.trace(Gp0_rot[i] @ md['dPi_p'])  / tr_p0[i])
            for i in range(n_sp)
        ])[:, None]
        dR_9 = (dM_9 - dlnD * M0_9) / den0 - dR_dm_9 * md['dm0']
        r1c = dR_9[:, :3].ravel(); r3c = dR_9[:, 3:].ravel()
        dR_t1_out[mk] = np.concatenate([r1c.real, r1c.imag])[m1]
        dR_t3_out[mk] = np.concatenate([r3c.real, r3c.imag])[m3]
    return K_t1, K_t3, dR_t1_out, dR_t3_out

def solve_joint_AJD_arrays(Kmat, dRvec, collapse_cbins=False):
    if len(dRvec) == 0:
        return (float('nan'), float('nan'), float('nan'))
    if collapse_cbins:
        # Canonical sign normalization per row (vectorized):
        nz = np.abs(Kmat) > 1e-9
        first_idx = np.argmax(nz, axis=1)
        first_val = Kmat[np.arange(len(Kmat)), first_idx]
        sgn = np.where(first_val >= 0.0, 1.0, -1.0)
        Kc = Kmat * sgn[:, None]; rc = dRvec * sgn
        keys = np.round(Kc, 6)
        # Group via numpy unique (10x faster than Python dict on 40k rows!):
        ukeys, inv = np.unique(keys, axis=0, return_inverse=True)
        # Mean K and dR per unique c-bin:
        n_u = len(ukeys)
        cnt = np.bincount(inv).astype(float)
        K_u = np.column_stack([np.bincount(inv, weights=Kc[:, j]) / cnt for j in range(3)])
        r_u = np.bincount(inv, weights=rc) / cnt
        Kmat, dRvec = K_u, r_u
    svals = np.linalg.svd(Kmat, compute_uv=False)
    if len(svals) < 3 or svals[2] < 1e-10 * svals[0]:
        return (float('nan'), float('nan'), float('nan'))
    sol, _, _, _ = np.linalg.lstsq(Kmat, dRvec, rcond=None)
    return float(sol[0]), float(sol[1]), float(sol[2])

def solve_breit_sub(rows):
    """Extract uniquely determined dD from a single-irrep Breit-frame system by projecting out span(K^A, K^J)."""
    if len(rows) == 0: return float('nan')
    K = np.array([[r[0], r[1], r[2]] for r in rows], dtype=float)
    y = np.array([r[3] for r in rows], dtype=float)
    U, s, _ = np.linalg.svd(K[:, :2], full_matrices=False)
    r_aj = int(np.sum(s > 1e-10 * max(s[0], 1e-15)))
    Q = U[:, :r_aj]
    kD_perp = K[:, 2] - Q @ (Q.T @ K[:, 2])
    y_perp  = y - Q @ (Q.T @ y)
    n2 = float(np.dot(kD_perp, kD_perp))
    if n2 < 1e-16: return float('nan')
    return float(np.dot(kD_perp, y_perp) / n2)

def solve_joint_AJD(rows, weights=None, collapse_cbins=False):
    if len(rows) == 0:
        return (float('nan'), float('nan'), float('nan'), 0, float('nan'))
    if collapse_cbins:
        buckets = {}
        for r in rows:
            K = np.array([r[0], r[1], r[2]], dtype=float)
            sgn = 1.0
            for x in K:
                if abs(x) > 1e-9:
                    sgn = 1.0 if x > 0 else -1.0; break
            Kc = sgn * K; dRc = sgn * r[3]; key = tuple(np.round(Kc, 6))
            if key not in buckets:
                buckets[key] = [Kc, [dRc]]
            else:
                buckets[key][1].append(dRc)
        Kmat = np.array([v[0] for v in buckets.values()])
        dRvec = np.array([np.mean(v[1]) for v in buckets.values()])
        w = np.array([len(v[1]) for v in buckets.values()], dtype=float) if weights == 'mult' else np.ones(len(dRvec))
    else:
        Kmat = np.array([[r[0], r[1], r[2]] for r in rows], dtype=float)
        dRvec = np.array([r[3] for r in rows], dtype=float)
        w = np.ones(len(dRvec)) if weights is None else np.asarray(weights, dtype=float)
    W_sq = np.sqrt(w); Kw = Kmat * W_sq[:, None]; rw = dRvec * W_sq
    svals = np.linalg.svd(Kw, compute_uv=False)
    if len(svals) < 3 or svals[2] < 1e-10 * svals[0]:
        return (float('nan'), float('nan'), float('nan'), len(dRvec), float('nan'))
    sol, _, _, _ = np.linalg.lstsq(Kw, rw, rcond=None)
    resid = np.linalg.norm(Kw @ sol - rw) / max(np.linalg.norm(rw), 1e-15)
    return float(sol[0]), float(sol[1]), float(sol[2]), len(dRvec), float(resid)

# ==============================================================================
# PART 3: FITTING, SYNTHETIC BENCHMARKS & CHIRAL FORMULAS
# ==============================================================================
def z_map(Q2, tcut, t0):
    return (np.sqrt(tcut + Q2) - np.sqrt(tcut - t0)) / (np.sqrt(tcut + Q2) + np.sqrt(tcut - t0))

def fit_multipole_gn(Q2, y, w_diag, n=2, p0=None):
    alpha, lam = (float(y[0]), 0.7) if p0 is None else (float(p0[0]), float(p0[1]))
    for _ in range(30):
        u = 1.0 + Q2 / (lam**2); f = alpha / (u**n); r = y - f
        J = np.column_stack([1.0 / (u**n), alpha * (2.0 * n * Q2 / (lam**3)) / (u**(n + 1))])
        H = J.T @ (w_diag[:, None] * J); g = J.T @ (w_diag * r)
        step = np.linalg.solve(H + 1e-12 * np.eye(2), g)
        chi2_0 = float(np.sum(w_diag * r**2)); s_fac = 1.0
        while s_fac > 1e-4:
            a_new = alpha + s_fac * step[0]; l_new = lam + s_fac * step[1]
            if 0.15 < l_new < 8.0:
                if float(np.sum(w_diag * (y - a_new / ((1.0 + Q2 / (l_new**2))**n))**2)) <= chi2_0 + 1e-12:
                    alpha, lam = a_new, l_new; break
            s_fac *= 0.5
        if np.linalg.norm(s_fac * step) < 1e-10:
            break
    u = 1.0 + Q2 / (lam**2); r = y - alpha / (u**n)
    J = np.column_stack([1.0 / (u**n), alpha * (2.0 * n * Q2 / (lam**3)) / (u**(n + 1))])
    pcov = np.linalg.inv(J.T @ (w_diag[:, None] * J))
    return alpha, math.sqrt(pcov[0, 0]), lam, math.sqrt(pcov[1, 1]), float(np.sum(w_diag * r**2)) / (len(Q2) - 2)

def build_zexp_projector(Q2, cov_inv, tcut, kmax=2, tmax_opt=4.0):
    t0 = tcut * (1.0 - math.sqrt(1.0 + tmax_opt / tcut))
    z = z_map(Q2, tcut, t0); z0 = z_map(0.0, tcut, t0)
    X = np.vstack([z**k for k in range(kmax + 1)]).T
    x0 = np.array([z0**k for k in range(kmax + 1)])
    pcov = np.linalg.inv(X.T @ cov_inv @ X)
    M_a = pcov @ X.T @ cov_inv; w0 = x0 @ M_a
    return X, M_a, w0, math.sqrt(float(x0 @ pcov @ x0))

def fit_zexp_gls(Q2, y, cov_inv, tcut, kmax=2, tmax_opt=4.0, d_sub_vec=None, d_sub0=0.0):
    X, M_a, w0, sD0 = build_zexp_projector(Q2, cov_inv, tcut, kmax, tmax_opt)
    y_eff = y if d_sub_vec is None else (y - d_sub_vec)
    a = M_a @ y_eff; resid = y_eff - X @ a
    return d_sub0 + float(w0 @ y_eff), sD0, a, float(resid @ cov_inv @ resid) / max(len(Q2) - (kmax + 1), 1)

def make_dispersive_truth(Mpi, D0_target, Lam_chi=0.65, m1=0.52, g1=0.35, m2=1.00, g2=0.40, m3=1.60, g3=0.50):
    t_th = 4.0 * Mpi**2
    xs, ws = np.polynomial.legendre.leggauss(256)
    u = 2.5 * (xs + 1.0); wu = 2.5 * ws; tp = t_th + u**2; dtp = 2.0 * u * wu
    rho0 = imD_chpt_Op4(tp, Mpi) * np.exp(-((tp - t_th) / Lam_chi**2)**2)
    def peak(t, m, g):
        s = np.maximum(t - t_th, 0.0)
        return (s**1.5 / t**1.5) * (m * g) / ((t - m**2)**2 + (m * g)**2) * np.exp(-t / 12.0)
    p1, p2, p3 = peak(tp, m1, g1), peak(tp, m2, g2), peak(tp, m3, g3)
    Mmat = np.array([
        [np.sum(p1 * dtp / tp) / np.pi, np.sum(p2 * dtp / tp) / np.pi, np.sum(p3 * dtp / tp) / np.pi],
        [np.sum(p1 * dtp),              np.sum(p2 * dtp),              np.sum(p3 * dtp)],
        [np.sum(p1 * tp * dtp),         np.sum(p2 * tp * dtp),         np.sum(p3 * tp * dtp)],
    ])
    rhs = np.array([D0_target - np.sum(rho0 * dtp / tp) / np.pi, -np.sum(rho0 * dtp), -np.sum(rho0 * tp * dtp)])
    A1, A2, A3 = np.linalg.solve(Mmat, rhs)
    rho = rho0 + A1 * p1 + A2 * p2 + A3 * p3
    return lambda Q2: (1.0 / np.pi) * np.sum((rho * dtp)[None, :] / (tp[None, :] + np.atleast_1d(np.asarray(Q2, dtype=float))[:, None]), axis=1)

def make_resonance_disp_truth(Mpi, D0_target, m1=0.50, g1=0.50, m2=0.98, g2=0.15, m3=1.45, g3=0.40):
    """Dispersive 1/Q^6 truth WITHOUT the O(p^4) ChPT spectral function (pure 2pi phase-space resonances)."""
    t_th = 4.0 * Mpi**2
    xs, ws = np.polynomial.legendre.leggauss(256)
    u = 2.5 * (xs + 1.0); wu = 2.5 * ws; tp = t_th + u**2; dtp = 2.0 * u * wu
    def pk(t, m, g, pwr):
        s = np.maximum(t - t_th, 0.0)
        return (s**pwr / t**pwr) * (m * g) / ((t - m**2)**2 + (m * g)**2) * np.exp(-t / 12.0)
    p1 = pk(tp, m1, g1, 0.5); p2 = pk(tp, m2, g2, 1.5); p3 = pk(tp, m3, g3, 1.5)
    Mmat = np.array([
        [np.sum(p1 * dtp / tp) / np.pi, np.sum(p2 * dtp / tp) / np.pi, np.sum(p3 * dtp / tp) / np.pi],
        [np.sum(p1 * dtp),              np.sum(p2 * dtp),              np.sum(p3 * dtp)],
        [np.sum(p1 * tp * dtp),         np.sum(p2 * tp * dtp),         np.sum(p3 * tp * dtp)],
    ])
    A1, A2, A3 = np.linalg.solve(Mmat, np.array([D0_target, 0.0, 0.0]))
    rho = A1 * p1 + A2 * p2 + A3 * p3
    return lambda Q2: (1.0 / np.pi) * np.sum((rho * dtp)[None, :] / (tp[None, :] + np.atleast_1d(np.asarray(Q2, dtype=float))[:, None]), axis=1)

def make_meson_dom_truth(D0_target, m1=0.60, m2=1.00, m3=1.50):
    return lambda Q2: D0_target / ((1.0 + np.asarray(Q2, dtype=float)/m1**2) * (1.0 + np.asarray(Q2, dtype=float)/m2**2) * (1.0 + np.asarray(Q2, dtype=float)/m3**2))

def D0_Op3(Mpi, mN=M_N):
    return (G_A**2 * mN / (16.0 * np.pi * F_PI**2)) * Mpi

def D0_Delta_Oeps3(Mpi, mN=M_N, gD=G_PIND, delta=DELTA_D):
    sq = math.sqrt(delta**2 - Mpi**2)
    return -(gD**2 * mN / (54.0 * F_PI**2 * np.pi**2)) * (
        17.0 * delta - 12.0 * (sq - delta) * math.log(Mpi / mN) + 12.0 * sq * math.log((delta + sq) / mN)
    )

def D0_Op4_dless(Mpi, c8, mN=M_N, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, y2=0.0):
    Llog = math.log(Mpi / mN)
    t4_log = mN * (-3.0 * G_A**2 / mN + 2.0 * (-4.0 * c1 + c2 + 2.0 * c3)) / (8.0 * np.pi**2 * F_PI**2) * Mpi**2 * Llog
    t4_fin = mN * (-G_A**2 * (3.0 * c8 + 14.0 / mN) + 8.0 * c3 - 16.0 * c1) / (32.0 * np.pi**2 * F_PI**2) * Mpi**2
    return c8 * mN + D0_Op3(Mpi, mN) + t4_log + t4_fin + y2 * Mpi**2

def D0_Oeps4_dfull_clean(Mpi, c8D, mN=M_N, c1D=C1_DF, c2D=C2_DF, c3D=C3_DF, y2D=0.0):
    Llog = math.log(Mpi / mN)
    t4_log = mN * (-3.0 * G_A**2 / mN + 2.0 * (-4.0 * c1D + c2D + 2.0 * c3D)) / (8.0 * np.pi**2 * F_PI**2) * Mpi**2 * Llog
    t4_fin = mN * (-G_A**2 * (3.0 * c8D + 14.0 / mN) + 8.0 * c3D - 16.0 * c1D) / (32.0 * np.pi**2 * F_PI**2) * Mpi**2
    return c8D * mN + D0_Op3(Mpi, mN) + D0_Delta_Oeps3(Mpi, mN) + t4_log + t4_fin + y2D * Mpi**2

def D0_2312_full_EOMS(Mpi, c8D, mN=M_N, gD=G_PIND, d=DELTA_D, c1D=C1_DF, c2D=C2_DF, c3D=C3_DF):
    sq = math.sqrt(d**2 - Mpi**2); L1 = math.log(Mpi / mN); L2 = math.log((d + sq) / mN)
    extra = (
        - (gD**2 / (1728.0 * np.pi**2 * F_PI**2)) * (d**2 * (555.0 * c8D * mN + 392.0) + 24.0 * Mpi**2 * (18.0 * c8D * mN + 11.0))
        - (gD**2 / (18.0 * np.pi**2 * F_PI**2)) * (Mpi**2 * (9.0 * c8D * mN + 3.0) + 2.0 * d * (9.0 * c8D * mN + 7.0) * (sq - d)) * L1
        + (gD**2 * d * (9.0 * c8D * mN + 7.0) / (9.0 * np.pi**2 * F_PI**2)) * sq * L2
    )
    return D0_Oeps4_dfull_clean(Mpi, c8D, mN, c1D, c2D, c3D) + extra

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 82)
    print("VERIFICATION SUITE FOR PC-006690 (REVISED PROTON D-TERM LATTICE QCD ANALYSIS)")
    print("=" * 82)

    # --------------------------------------------------------------------------
    # [1] INFINITE-VOLUME BChPT & 10/10 REPRODUCTION OF 2310.08484 KINEMATICS
    # --------------------------------------------------------------------------
    print("\n[1] INFINITE-VOLUME BChPT & 2310.08484 EQ.(27)-(28) KINEMATICS CHECK")
    q1, q2, q3 = 1e-4, 2e-4, 4e-4
    D3_q1 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q1, M_PI_A) / q1**2
    D3_q2 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q2, M_PI_A) / q2**2
    D3_q3 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q3, M_PI_A) / q3**2
    D3_num = (4.0 * D3_q1 - D3_q2) / 3.0; D3_ana = D0_Op3(M_PI_A, M_N)
    sD_12 = -(D3_q2 - D3_q1) / (q2**2 - q1**2); sD_23 = -(D3_q3 - D3_q2) / (q3**2 - q2**2)
    sD3_num = (sD_12 * (q2**2 + q3**2) - sD_23 * (q1**2 + q2**2)) / ((q2**2 + q3**2) - (q1**2 + q2**2))
    sD3_ana = -(G_A**2 * M_N) / (40.0 * np.pi * F_PI**2 * M_PI_A)
    mN3_num = C3_PREF * inf_vol_Op3_T00(0.0, M_PI_A)
    mN3_ana = -(3.0 * G_A**2 * M_PI_A**3) / (32.0 * np.pi * F_PI**2)
    dT00_num = (4.0 * C3_PREF * inf_vol_Op3_T00_diff(q1, M_PI_A) / q1**2 - C3_PREF * inf_vol_Op3_T00_diff(q2, M_PI_A) / q2**2) / 3.0
    dT00_ana = +(9.0 * G_A**2 * M_PI_A) / (128.0 * np.pi * F_PI**2)
    t_chk = 0.25; sq_chk = math.sqrt(t_chk - 4.0 * M_PI_A**2); imD_c_ratios = {}
    for cname, (c1v, c2v, c3v) in [("c1", (1.0, 0.0, 0.0)), ("c2", (0.0, 1.0, 0.0)), ("c3", (0.0, 0.0, 1.0))]:
        ours_im = imD_from_c123_kernel(t_chk, M_PI_A, c1v, c2v, c3v)
        br_ref = (20.0 * c1v * M_PI_A**2 * (t_chk + 2.0 * M_PI_A**2)
                  + c2v * (t_chk**2 - 3.0 * M_PI_A**2 * t_chk - 4.0 * M_PI_A**4)
                  + 5.0 * c3v * (t_chk**2 - 4.0 * M_PI_A**4))
        imD_c_ratios[cname] = ours_im / ((M_N * sq_chk / (40.0 * np.pi * F_PI**2 * t_chk**1.5)) * br_ref)
    sD_Delta_ana = (4.0 * G_PIND**2 * M_N / (45.0 * F_PI**2 * np.pi**2 * math.sqrt(DELTA_D**2 - M_PI_A**2))) * math.log(M_PI_A / (DELTA_D + math.sqrt(DELTA_D**2 - M_PI_A**2)))
    xs_k, ws_k = np.polynomial.legendre.leggauss(64)
    phis = 0.25 * np.pi * (xs_k + 1.0); wphis = 0.25 * np.pi * ws_k
    sD_Delta_k4 = sum(wp * (2.0 / np.pi) * (-C_DELTA * M_N / (15.0 * np.pi * math.sqrt(M_PI_A**2 + (DELTA_D * math.tan(phi))**2))) for phi, wp in zip(phis, wphis))
    dD_Delta_k4 = sum(wp * (2.0 / np.pi) * (C_DELTA * M_N / (12.0 * np.pi * math.sqrt(M_PI_A**2 + (DELTA_D * math.tan(phi))**2))) for phi, wp in zip(phis, wphis))
    eps_M2 = 1e-6
    dD_Delta_ana = (D0_Delta_Oeps3(math.sqrt(M_PI_A**2 + eps_M2)) - D0_Delta_Oeps3(math.sqrt(M_PI_A**2 - eps_M2))) / (2.0 * eps_M2)
    dmN_hb_A = dmN_HB_Op3(M_PI_A, L_A); dmN_rl_heavy = dmN_rel_Op3(M_PI_A, L_A, 1e6)

    print(f"  O(p^3) D^(3)(0), s_D^(3), m_N^(3), dT00/dq2 ratios : {D3_num/D3_ana:.12f}, {sD3_num/sD3_ana:.12f}, {mN3_num/mN3_ana:.12f}, {dT00_num/dT00_ana:.12f}")
    print(f"  O(p^4) Im D_c ratios (2104.13954 Eq.13, t=0.25)    : c1={imD_c_ratios['c1']:.12f}, c2={imD_c_ratios['c2']:.12f}, c3={imD_c_ratios['c3']:.12f}")
    print(f"  O(eps^3) Delta s_D & dD/dM^2 ratios (2312.09675)   : {sD_Delta_k4/sD_Delta_ana:.12f}, {dD_Delta_k4/dD_Delta_ana:.10f}")
    print(f"  Relativistic dmN(mN=1e6) / HB dmN                  : {dmN_rl_heavy/dmN_hb_A:.10f}")
    assert abs(D3_num / D3_ana - 1.0) < 1e-11 and abs(sD3_num / sD3_ana - 1.0) < 1e-10
    assert abs(mN3_num / mN3_ana - 1.0) < 1e-12 and abs(dT00_num / dT00_ana - 1.0) < 1e-11
    for rat in imD_c_ratios.values(): assert abs(rat - 1.0) < 1e-11
    assert abs(sD_Delta_k4 / sD_Delta_ana - 1.0) < 1e-12 and abs(dD_Delta_k4 / dD_Delta_ana - 1.0) < 1e-9
    assert abs(dmN_rl_heavy / dmN_hb_A - 1.0) < 1e-6

    # Exact 10/10 reproduction of 2310.08484 testbumps_irrep1.pdf & testbumps_irrep2.pdf (K^A, K^B, K^D):
    targets_t1 = [(0.000, (0.349, 0.000, 0.000)), (0.483, (0.223, -0.031, -0.010)),
                  (0.873, (0.220, -0.056, -0.034)), (1.529, (0.220, -0.098, 0.085)), (1.985, (0.238, -0.134, 0.125))]
    targets_t3 = [(0.067, (0.185, -0.003, 0.000)), (0.464, (0.066, -0.006, 0.024)),
                  (1.046, (0.024, -0.003, 0.000)), (1.450, (0.187, 0.191, 0.000)), (2.003, (0.017, 0.017, 0.006))]
    dk_lat = 2.0 * np.pi / L_LAT_A; gev_per_lat = HBARC / A_FM_A; G00 = GAM_PROJ[0][0]
    pp_conn = [np.array([1, 0, -1]), np.array([-2, -1, 0]), np.array([-1, -1, -1])]
    hits_t1 = [0] * 5; hits_t3 = [0] * 5
    for np_vec in pp_conn:
        pp_3 = dk_lat * np_vec; Epp = math.sqrt(AM_N_A**2 + float(np.dot(pp_3, pp_3)))
        pp4 = np.array([Epp, *pp_3]); Spp = slash(pp4) + AM_N_A * I4
        for dx in range(-5, 6):
            for dy in range(-5, 6):
                for dz in range(-5, 6):
                    if dx*dx + dy*dy + dz*dz > 25: continue
                    p_int = np_vec - np.array([dx, dy, dz])
                    if int(np.dot(p_int, p_int)) > 10: continue
                    p_3 = dk_lat * p_int
                    Ep = math.sqrt(AM_N_A**2 + float(np.dot(p_3, p_3))); p4 = np.array([Ep, *p_3])
                    D4 = pp4 - p4; Q2_gev = -(D4[0]**2 - float(np.dot(D4[1:], D4[1:]))) * (gev_per_lat**2)
                    n1 = [i for i, (qt, _) in enumerate(targets_t1) if abs(Q2_gev - qt) < 0.005]
                    n3 = [i for i, (qt, _) in enumerate(targets_t3) if abs(Q2_gev - qt) < 0.005]
                    if not n1 and not n3: continue
                    Sp = slash(p4) + AM_N_A * I4; den = 4.0 * math.sqrt(Ep * Epp * (Ep + AM_N_A) * (Epp + AM_N_A))
                    OA, OJ, OD = op_tensors_AJD(p4, pp4, AM_N_A)
                    t1A, t3A = proj_irrep_9(OA + 0.5 * OJ); t1B, t3B = proj_irrep_9(0.5 * OJ); t1D, t3D = proj_irrep_9(OD)
                    for i in n1:
                        Kt = targets_t1[i][1]
                        for ell in range(3):
                            kA = np.trace(G00 @ Spp @ t1A[ell] @ Sp) / den
                            kB = np.trace(G00 @ Spp @ t1B[ell] @ Sp) / den
                            kD = np.trace(G00 @ Spp @ t1D[ell] @ Sp) / den
                            for Kv in [(kA.real, kB.real, kD.real), (kA.imag, kB.imag, kD.imag)]:
                                if any(max(abs(sgn*Kv[k] - Kt[k]) for k in range(3)) < 0.002 for sgn in (+1, -1)):
                                    hits_t1[i] += 1
                    for i in n3:
                        Kt = targets_t3[i][1]
                        for ell in range(6):
                            kA = np.trace(G00 @ Spp @ t3A[ell] @ Sp) / den
                            kB = np.trace(G00 @ Spp @ t3B[ell] @ Sp) / den
                            kD = np.trace(G00 @ Spp @ t3D[ell] @ Sp) / den
                            for Kv in [(kA.real, kB.real, kD.real), (kA.imag, kB.imag, kD.imag)]:
                                if any(max(abs(sgn*Kv[k] - Kt[k]) for k in range(3)) < 0.002 for sgn in (+1, -1)):
                                    hits_t3[i] += 1
    n_match = sum(h > 0 for h in hits_t1) + sum(h > 0 for h in hits_t3)
    print(f"  2310.08484 testbumps K=(K^A,K^B,K^D) matches       : {n_match}/10 (tau1={hits_t1}, tau3={hits_t3})")
    assert n_match == 10

    # --------------------------------------------------------------------------
    # [2] EXACT FINITE-VOLUME IDENTITIES (4D BOOSTED WTI, ANISOTROPIC VIRIAL, O_h, 3D SUM)
    # --------------------------------------------------------------------------
    print("\n[2] EXACT FINITE-VOLUME IDENTITIES (4D BOOSTED WTI, VIRIAL THEOREM, O_h & 3D SUM)")
    # (a) Breit-frame Virial & Ward checks:
    T3_0, T00_3_0 = kernel_Op3_HB([0.0, 0.0, 0.0], M_PI_A, L_A)
    T3_0 *= C3_PREF; T00_3_0 *= C3_PREF
    P_hb_A = P_FV_HB_Op3(M_PI_A, L_A)
    P_yao_A = P_FV_from_dmN(lambda l: dmN_c123(M_PI_A, l, C1_YAO, C2_YAO, C3_YAO), L_A)
    P_D_A   = P_FV_from_dmN(lambda l: dmN_Delta(M_PI_A, l), L_A)
    T4_0 = compute_FV_c123_HB([0.0, 0.0, 0.0], M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
    TD_0 = compute_FV_Delta_HB([0.0, 0.0, 0.0], M_PI_A, L_A)
    q100 = DK_A * np.array([1.0, 0.0, 0.0])
    w3_hb = np.linalg.norm((C3_PREF * kernel_Op3_HB(q100, M_PI_A, L_A)[0]) @ q100)
    w4_hb = np.linalg.norm(compute_FV_c123_HB(q100, M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO) @ q100)
    wD_hb = np.linalg.norm(compute_FV_Delta_HB(q100, M_PI_A, L_A) @ q100)
    print(f"  HB/Delta Virial rel err: O(p^3)={abs(T3_0[0,0]-P_hb_A)/P_hb_A:.2e}, O(p^4)={abs(T4_0[0,0]-P_yao_A)/P_yao_A:.2e}, Delta={abs(TD_0[0,0]-P_D_A)/P_D_A:.2e}")
    print(f"  HB/Delta Ward |q.T|    : O(p^3)={w3_hb:.2e}, O(p^4)={w4_hb:.2e}, Delta={wD_hb:.2e}")
    assert abs(T3_0[0,0] - P_hb_A) < 1e-14 and abs(T4_0[0,0] - P_yao_A)/P_yao_A < 1e-8 and abs(TD_0[0,0] - P_D_A)/P_D_A < 1e-8
    assert w3_hb < 1e-16 and w4_hb < 1e-16 and wD_hb < 1e-16

    # (b) Exact 4D covariant O(p^3) BOOSTED ANISOTROPIC VIRIAL THEOREM at p = (2pi/L)(1,0,-1):
    def cov_fwd_T(n_int, L_vec, m=M_N):
        L_arr = np.asarray(L_vec, dtype=float)
        if L_arr.ndim == 0: L_arr = np.array([float(L_arr)] * 3)
        pvec = 2.0 * np.pi * np.asarray(n_int, dtype=float) / L_arr
        Ep = math.sqrt(m**2 + float(np.dot(pvec, pvec))); p4 = np.array([Ep, *pvec])
        dEp, dPi, _ = get_dE_dPi_total(pvec, M_PI_A, L_arr, m, False, n_u=16, z_cut=26.0, nvecs=NVECS4)
        dGam = compute_FV_Gamma_Op3(p4, p4, M_PI_A, L_arr, m=m, n_u=14, n_x=8, nvecs=NVECS4, z_cut=26.0)
        VN0 = V_N_tree(p4, p4, m)
        dGtot = (V_N_tree(p4 + np.array([dEp, 0, 0, 0]), p4 + np.array([dEp, 0, 0, 0]), m) - VN0) + dGam
        Pi0 = slash(p4) + m * I4; G0 = GAM_PROJ[0][0]
        M0 = np.einsum('ab,bc,mncd,da->mn', G0, Pi0, VN0, Pi0)
        dM = (np.einsum('ab,bc,mncd,da->mn', G0, dPi, VN0, Pi0)
              + np.einsum('ab,bc,mncd,da->mn', G0, Pi0, dGtot, Pi0)
              + np.einsum('ab,bc,mncd,da->mn', G0, Pi0, VN0, dPi))
        dlnN = dEp / Ep + np.trace(G0 @ dPi) / np.trace(G0 @ Pi0)
        # <p|T^{mn}|p>/(2E) = (M / (2E * tr[G0 Pi0])) -> shift is (dM - dlnN M0) / (2E * 2(E+m)):
        dT = (dM - dlnN * M0) / (4.0 * Ep * (Ep + m))
        return dEp, np.real(dT)

    dE_rest, dT_rest = cov_fwd_T([0, 0, 0], L_A, M_N)
    dE_bst,  dT_bst  = cov_fwd_T([1, 0, -1], L_A, M_N)
    # Compute -L_i d(Delta_L E(p; L_vec))/dL_i at fixed integer mode n=(1,0,-1):
    epsL = 1e-4; vir_bst = np.zeros(3)
    for ax in range(3):
        Lp = np.array([L_A, L_A, L_A]); Lm = np.array([L_A, L_A, L_A])
        Lp[ax] *= (1.0 + epsL); Lm[ax] *= (1.0 - epsL)
        ep_p, _, _ = get_dE_dPi_total(2*np.pi*np.array([1.,0.,-1.])/Lp, M_PI_A, Lp, M_N, False, n_u=16, z_cut=26.0, nvecs=NVECS4)
        ep_m, _, _ = get_dE_dPi_total(2*np.pi*np.array([1.,0.,-1.])/Lm, M_PI_A, Lm, M_N, False, n_u=16, z_cut=26.0, nvecs=NVECS4)
        vir_bst[ax] = -L_A * (ep_p - ep_m) / (2.0 * epsL * L_A)
    print(f"  4D O(p^3) Rest-frame   : dmN={dE_rest*1e3:+.4f}, T00/2m={dT_rest[0,0]*1e3:+.4f}, Tii/2m={dT_rest[1,1]*1e3:+.4f} MeV")
    print(f"  4D O(p^3) Boosted(10-1): dE ={dE_bst*1e3:+.4f} (-{(1-dE_bst/dE_rest)*100:.1f}%), T00/2E={dT_bst[0,0]*1e3:+.4f}, max|T0i|={np.max(np.abs(dT_bst[0,1:])):.1e}")
    print(f"    Anisotropic stresses : T11/2E={dT_bst[1,1]*1e3:+.4f} (vir {vir_bst[0]*1e3:+.4f}, -{(1-dT_bst[1,1]/dT_rest[1,1])*100:.1f}%), T22/2E={dT_bst[2,2]*1e3:+.4f} (vir {vir_bst[1]*1e3:+.4f}, -{(1-dT_bst[2,2]/dT_rest[1,1])*100:.1f}%), T13/2E={dT_bst[1,3]*1e3:+.4f} MeV")
    assert abs(dT_rest[0,0] - dE_rest) < 1e-6 and abs(dT_bst[0,0] - dE_bst) < 1e-6
    assert np.max(np.abs(dT_bst[0,1:])) < 1e-9
    assert np.max(np.abs(np.diag(dT_bst)[1:] - vir_bst)) < 2e-6

    # (c) Exact 4D boosted off-forward WTI for O(p^3) & O(p^4) c1, c2, c3 individually + O_h covariance:
    pp_t = DK_A * np.array([1.0, 0.0, -1.0]); p_t = DK_A * np.array([0.0, 0.0, -1.0])
    p4_t = np.array([math.sqrt(M_N_LAT**2 + np.dot(p_t, p_t)), *p_t])
    pp4_t = np.array([math.sqrt(M_N_LAT**2 + np.dot(pp_t, pp_t)), *pp_t])
    D4_t = pp4_t - p4_t
    _, _, w_op3_bst = eval_ratio_shift_pair(p_t, pp_t, M_PI_A, L_A, m=M_N_LAT, include_c123=False, spin_channels=[(0,0),(0,1),(1,0),(1,1)], n_u=14, n_x=8, z_cut=24.0)
    w_c123 = {}
    for cname, (c1v, c2v, c3v) in [("c1", (1.0, 0.0, 0.0)), ("c2", (0.0, 1.0, 0.0)), ("c3", (0.0, 0.0, 1.0))]:
        rc = compute_FV_c123_4D(p4_t, pp4_t, M_PI_A, L_A, c1v, c2v, c3v, m=M_N_LAT, n_x=14, z_cut=24.0)
        pref = 3.0j / F_PI**2
        G_sc = (c1v * (2.0 * M_PI_A**2 * rc['B_c1'] + rc['T_c1'])
                + c2v * (-rc['B_c2'] + rc['T_c2_L1'] - rc['T_c2_L2'] - rc['T_c2_L3'])
                + c3v * (-rc['B_c3'] + rc['T_c3']))
        G_tot = pref * (np.einsum('mn,ij->mnij', G_sc, I4) - 1j * c2v * rc['T_c2_spin'])
        err_c = 0.0
        for nu in range(4):
            lhs = sum(ETA[mu, mu] * D4_t[mu] * G_tot[mu, nu] for mu in range(4))
            sigD = sum(ETA[k, k] * D4_t[k] * SIG_UP[nu, k] for k in range(4))
            rhs = -p4_t[nu] * rc['Sig_pp'] + pp4_t[nu] * rc['Sig_p'] - 0.25j * (rc['Sig_pp'] @ sigD - sigD @ rc['Sig_p'])
            err_c = max(err_c, float(np.max(np.abs(lhs - rhs))))
        w_c123[cname] = err_c
    # O_h spinor-Lorentz orbit rotation exactness check:
    canon_t, oidx_t = canonical_orbit(np.array([0, 0, -1]), np.array([1, 0, -1]))
    orb_t = compute_orbit_tensors(np.array(canon_t[1]), np.array(canon_t[0]), n_u=10, n_x=6)
    Kt1_b, Kt3_b, dR1_b, dR3_b = rows_from_rotated_orbit_batch(orb_t, oidx_t, ['Yao'], [(0,0),(0,1),(1,0),(1,1)])
    r1_dir, r3_dir, w_tot_bst = eval_ratio_shift_pair(p_t, pp_t, M_PI_A, L_A, m=M_N_LAT, include_c123=True, spin_channels=[(0,0),(0,1),(1,0),(1,1)], n_u=10, n_x=6)
    d1_rot = solve_joint_AJD_arrays(Kt1_b, dR1_b['Yao'])[2]; d1_dir = solve_joint_AJD(r1_dir)[2]
    d3_rot = solve_joint_AJD_arrays(Kt3_b, dR3_b['Yao'])[2]; d3_dir = solve_joint_AJD(r3_dir)[2]
    err_oh = max(abs(d1_rot - d1_dir), abs(d3_rot - d3_dir))
    print(f"  4D Boosted WTI residual: O(p^3)={w_op3_bst:.2e}, c1={w_c123['c1']:.2e}, c2={w_c123['c2']:.2e}, c3={w_c123['c3']:.2e}")
    # Verify exact cancellation of a pure Lorentz-invariant scalar mass shift (dSig = dm*I4, dGam = eta*dm*I4) in dR_lat:
    Ep_t, Epp_t = p4_t[0], pp4_t[0]; dm_t = 1.0
    dEp_m, dEpp_m = M_N_LAT / Ep_t, M_N_LAT / Epp_t
    dPi_pm = dEp_m * g0 + I4; dPi_ppm = dEpp_m * g0 + I4
    VN0_t = V_N_tree(p4_t, pp4_t, M_N_LAT); Pi0p_t = slash(p4_t) + M_N_LAT * I4; Pi0pp_t = slash(pp4_t) + M_N_LAT * I4
    dG_m = (V_N_tree(p4_t + np.array([dEp_m,0,0,0]), pp4_t + np.array([dEpp_m,0,0,0]), M_N_LAT) - VN0_t) + np.einsum('mn,ij->mnij', ETA, I4)
    den0_t = 4.0 * math.sqrt(Ep_t * Epp_t * (Ep_t + M_N_LAT) * (Epp_t + M_N_LAT))
    eps_m = 1e-6; G00_t = GAM_PROJ[0][0]
    M0_t = np.einsum('ab,bc,mncd,da->mn', G00_t, Pi0pp_t, VN0_t, Pi0p_t)
    dM_m = (np.einsum('ab,bc,mncd,da->mn', G00_t, dPi_ppm, VN0_t, Pi0p_t)
            + np.einsum('ab,bc,mncd,da->mn', G00_t, Pi0pp_t, dG_m, Pi0p_t)
            + np.einsum('ab,bc,mncd,da->mn', G00_t, Pi0pp_t, VN0_t, dPi_pm))
    dlnD_m = 0.5 * (dEpp_m/Epp_t + dEp_m/Ep_t + np.trace(G00_t @ dPi_ppm)/np.trace(G00_t @ Pi0pp_t) + np.trace(G00_t @ dPi_pm)/np.trace(G00_t @ Pi0p_t))
    def _tree_t(mv):
        ep = math.sqrt(mv**2 + float(np.dot(p_t, p_t))); epp = math.sqrt(mv**2 + float(np.dot(pp_t, pp_t)))
        q, qp = np.array([ep, *p_t]), np.array([epp, *pp_t])
        return np.einsum('ab,bc,mncd,da->mn', G00_t, slash(qp)+mv*I4, V_N_tree(q, qp, mv), slash(q)+mv*I4) / (4*math.sqrt(ep*epp*(ep+mv)*(epp+mv)))
    dR_dm_t = (_tree_t(M_N_LAT + eps_m) - _tree_t(M_N_LAT - eps_m)) / (2.0 * eps_m)
    err_mass_cancel = float(np.max(np.abs((dM_m - dlnD_m * M0_t) / den0_t - dR_dm_t * dm_t)))
    print(f"  O_h 48-element orbit rotation err / mass-shift cancel: {err_oh:.2e} / {err_mass_cancel:.2e}")
    assert w_op3_bst < 1e-6 and all(v < 1e-14 for v in w_c123.values()) and err_oh < 1e-10 and err_mass_cancel < 1e-10

    # (d) Independent Pauli-Villars brute-force 3D discrete momentum sum audit:
    M1, M2, M3 = 2.5 * M_PI_A, 3.2 * M_PI_A, 4.0 * M_PI_A
    w1, w2, w3 = np.linalg.solve([[1, 1, 1], [M1**2, M2**2, M3**2], [M1**4, M2**4, M3**4]], [1.0, M_PI_A**2, M_PI_A**4])
    def T_tr_grid(kx, ky, kz, qv, Mv):
        k1_2 = kx**2 + ky**2 + kz**2
        k2x, k2y, k2z = kx - qv[0], ky - qv[1], kz - qv[2]
        k2_2 = k2x**2 + k2y**2 + k2z**2; k12 = kx*k2x + ky*k2y + kz*k2z
        return -k12 * (k12 + 3.0 * Mv**2) / ((k1_2 + Mv**2) * (k2_2 + Mv**2)) - 2.0 * k1_2 / (k1_2 + Mv**2)
    Ns = [20, 28, 36]; A_rich = np.array([[1.0, N**-3, N**-5] for N in Ns])
    for mvec in [(0, 0, 0), (1, 0, 0), (1, 1, 0)]:
        qv = np.array(mvec, dtype=float) * DK_A; qm = np.linalg.norm(qv); vs = []
        for N in Ns:
            r1d = np.arange(-N, N + 1) * DK_A; kx, ky, kz = np.meshgrid(r1d, r1d, r1d, indexing='ij')
            fg = (T_tr_grid(kx, ky, kz, qv, M_PI_A) - w1*T_tr_grid(kx, ky, kz, qv, M1)
                  - w2*T_tr_grid(kx, ky, kz, qv, M2) - w3*T_tr_grid(kx, ky, kz, qv, M3))
            Sd = float(np.sum(fg)) / L_A**3
            Ii = (inf_vol_Op3_trace(qm, M_PI_A) - w1*inf_vol_Op3_trace(qm, M1)
                  - w2*inf_vol_Op3_trace(qm, M2) - w3*inf_vol_Op3_trace(qm, M3))
            vs.append(C3_PREF * (Sd - Ii))
        bf_ext = float(np.linalg.solve(A_rich, vs)[0])
        K_pv = C3_PREF * (kernel_Op3_HB(qv, M_PI_A, L_A)[0] - w1*kernel_Op3_HB(qv, M1, L_A)[0]
                          - w2*kernel_Op3_HB(qv, M2, L_A)[0] - w3*kernel_Op3_HB(qv, M3, L_A)[0])
        p_pv = float(np.trace(K_pv)); rel = abs(bf_ext - p_pv) / abs(p_pv)
        print(f"  PV 3D-sum vs Poisson m={str(mvec):9s}                  : rel_err={rel:.2e}")
        assert rel < 1e-4

    # --------------------------------------------------------------------------
    # [3] ACTUAL-OPERATOR (EQS. 27-28), JOINT-(A,J,D) FV SHIFTS (2310.08484 & ETMC)
    # --------------------------------------------------------------------------
    print("\n[3] ACTUAL-OPERATOR, BOOSTED & REST-SINK JOINT-(A,J,D) FINITE-VOLUME SHIFTS")
    # (a) Breit-frame Delta-less vs Delta-full saturation & actual Eq.(27)-(28) joint-(A,J,D) check:
    all_spins = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for m_sh in [(1, 0, 0), (1, 1, 0)]:
        q = DK_A * np.array(m_sh, dtype=float); q2 = float(np.dot(q, q))
        T_dl = C3_PREF*kernel_Op3_HB(q, M_PI_A, L_A)[0] + compute_FV_c123_HB(q, M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
        T_ds = C3_PREF*kernel_Op3_HB(q, M_PI_A, L_A)[0] + compute_FV_c123_HB(q, M_PI_A, L_A, C1_SIE, C2_SIE, C3_SIE)
        T_df = C3_PREF*kernel_Op3_HB(q, M_PI_A, L_A)[0] + compute_FV_Delta_HB(q, M_PI_A, L_A) + compute_FV_c123_HB(q, M_PI_A, L_A, C1_DF, C2_DF, C3_DF)
        tr_dl = -2*M_N*np.trace(T_dl)/q2; tr_ds = -2*M_N*np.trace(T_ds)/q2; tr_df = -2*M_N*np.trace(T_df)/q2
        r1b, r3b, _ = eval_ratio_shift_pair(-0.5*q, +0.5*q, M_PI_A, L_A, m=M_N_LAT, include_c123=True, spin_channels=all_spins)
        d1b = solve_breit_sub(r1b); d3b = solve_breit_sub(r3b); dcb = solve_joint_AJD(r1b + r3b)[2]
        print(f"  Breit {str(m_sh):9s}: HB tr DL(Yao)={tr_dl:+.4f}, DL(Sie)={tr_ds:+.4f}, DF(Sie)={tr_df:+.4f} | 4D Eq.(27)-(28) t1={d1b:+.4f}, t3={d3b:+.4f}, cmb={dcb:+.4f}")
        if m_sh == (1, 0, 0): assert abs(tr_ds - tr_df) / abs(tr_df) < 0.015

    # (b) Exact 4D covariant boosted actual-operator shifts for 2310.08484 Connected (ALL 33 bins) & Gluon (Bins 0..10),
    # enforcing the actual 2310.08484 two-point momentum cut |p|^2 <= 10 and |p'|^2 <= 10 (Supp. Mat. line 35):
    t_orb = time.time()
    def collect_bins(pp_list, max_bin, max_d2):
        by_bin = {b: [] for b in range(max_bin + 1)}; need = set()
        q2_hi = 2.05 if max_bin == len(Q2_D) - 1 else 0.5 * (Q2_D[max_bin] + Q2_D[max_bin + 1])
        for pp in pp_list:
            Epp = math.sqrt(M_N_LAT**2 + DK_A**2 * float(np.dot(pp, pp)))
            for dx in range(-5, 6):
                for dy in range(-5, 6):
                    for dz in range(-5, 6):
                        d2 = dx*dx + dy*dy + dz*dz
                        if d2 == 0 or d2 > max_d2: continue
                        p = pp - np.array([dx, dy, dz])
                        if int(np.dot(p, p)) > 10: continue
                        Ep = math.sqrt(M_N_LAT**2 + DK_A**2 * float(np.dot(p, p)))
                        Q2 = DK_A**2 * d2 - (Epp - Ep)**2
                        if Q2 > q2_hi: continue
                        bi = int(np.argmin(np.abs(Q2_D - Q2)))
                        if bi <= max_bin:
                            canon, oidx = canonical_orbit(p, pp)
                            by_bin[bi].append((Q2, canon, oidx)); need.add(canon)
        return by_bin, need

    pp_all = [np.array([x, y, z]) for x in range(-3, 4) for y in range(-3, 4) for z in range(-3, 4) if x*x+y*y+z*z <= 10]
    bins_conn, orbs_conn = collect_bins(pp_conn, max_bin=32, max_d2=25)
    bins_glu,  orbs_glu  = collect_bins(pp_all,  max_bin=10, max_d2=25)
    all_needed = orbs_conn | orbs_glu
    orbit_cache = {canon: compute_orbit_tensors(np.array(canon[1]), np.array(canon[0]), n_u=10, n_x=6) for canon in sorted(all_needed)}
    print(f"  Evaluated {len(all_needed)} unique O_h boosted orbits (Conn ALL 33 bins + Gluon Bins 0-10, |p|^2,|p'|^2<=10) in {time.time()-t_orb:.1f} s")

    P_yao_lat = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_PI_A, l, M_N_LAT), L_A) + P_FV_from_dmN(lambda l: dmN_c123(M_PI_A, l, C1_YAO, C2_YAO, C3_YAO), L_A)
    vir_all = -4.0 * M_N_LAT * P_yao_lat / Q2_D

    def eval_binned_dataset(by_bin, n_bins, spin_ch):
        out = {k: [] for k in ['Yao_t1', 'Yao_t3', 'Yao_cmb', 'Yao_cbU', 'Sie_cmb', 'Op3_cmb', 'q2m', 'npr']}
        mks = ['Yao', 'Sie', 'Op3']
        for bi in range(n_bins):
            items = by_bin[bi]
            out['q2m'].append(float(np.mean([x[0] for x in items])))
            out['npr'].append(len(items))
            K1_l, K3_l = [], []
            r1_d = {mk: [] for mk in mks}; r3_d = {mk: [] for mk in mks}
            for _, canon, oidx in items:
                k1, k3, dr1, dr3 = rows_from_rotated_orbit_batch(orbit_cache[canon], oidx, mks, spin_ch)
                K1_l.append(k1); K3_l.append(k3)
                for mk in mks:
                    r1_d[mk].append(dr1[mk]); r3_d[mk].append(dr3[mk])
            K1 = np.vstack(K1_l); K3 = np.vstack(K3_l); Kc = np.vstack([K1, K3])
            for mk in mks:
                r1 = np.concatenate(r1_d[mk]); r3 = np.concatenate(r3_d[mk]); rc = np.concatenate([r1, r3])
                if mk == 'Yao':
                    out['Yao_t1'].append(solve_joint_AJD_arrays(K1, r1)[2])
                    out['Yao_t3'].append(solve_joint_AJD_arrays(K3, r3)[2])
                    out['Yao_cmb'].append(solve_joint_AJD_arrays(Kc, rc)[2])
                    out['Yao_cbU'].append(solve_joint_AJD_arrays(Kc, rc, collapse_cbins=True)[2])
                else:
                    out[f'{mk}_cmb'].append(solve_joint_AJD_arrays(Kc, rc)[2])
        return out

    conn_res = eval_binned_dataset(bins_conn, 33, [(0, 0)])
    print("\n  Actual 2310.08484 Connected Boosted Kinematics (p' in {(1,0,-1),(-2,-1,0),(-1,-1,-1)}, |p|^2<=10, s=s'=1/2):")
    print(f"  {'Bin':>3s} {'Q2_pub':>7s} {'Q2_mn':>7s} {'Npr':>4s} | {'Yao t1':>8s} {'Yao t3':>8s} {'Yao cmb':>8s} {'Yao cbU':>8s} | {'Sie cmb':>8s} {'Op3 cmb':>8s} | {'Vir':>8s} {'cmb/Vir':>7s}")
    for bi in list(range(11)) + [15, 20, 25, 32]:
        print(f"  {bi:3d} {Q2_D[bi]:7.4f} {conn_res['q2m'][bi]:7.4f} {conn_res['npr'][bi]:4d} | {conn_res['Yao_t1'][bi]:+8.4f} {conn_res['Yao_t3'][bi]:+8.4f} {conn_res['Yao_cmb'][bi]:+8.4f} {conn_res['Yao_cbU'][bi]:+8.4f} | {conn_res['Sie_cmb'][bi]:+8.4f} {conn_res['Op3_cmb'][bi]:+8.4f} | {vir_all[bi]:+8.4f} {conn_res['Yao_cmb'][bi]/vir_all[bi]:7.3f}")
    assert abs(conn_res['Yao_t1'][0] / conn_res['Yao_t3'][0]) > 6.0

    glu_res = eval_binned_dataset(bins_glu, 11, all_spins)
    print("\n  Actual 2310.08484 Gluon/Disconnected Kinematics (all |p|^2,|p'|^2 <= 10, all 4 spin channels, Bins 0-10):")
    for bi in range(11):
        print(f"  G{bi:2d} {Q2_D[bi]:7.4f} {glu_res['q2m'][bi]:7.4f} {glu_res['npr'][bi]:4d} | {glu_res['Yao_t1'][bi]:+8.4f} {glu_res['Yao_t3'][bi]:+8.4f} {glu_res['Yao_cmb'][bi]:+8.4f} {glu_res['Yao_cbU'][bi]:+8.4f} | {glu_res['Sie_cmb'][bi]:+8.4f} {glu_res['Op3_cmb'][bi]:+8.4f} | {vir_all[bi]:+8.4f} {glu_res['Yao_cmb'][bi]/vir_all[bi]:7.3f}")

    # (c) Exact rest-sink (p'=0) actual-operator joint-(A,J,D) forecasts for ETMC (2607.20337) + isoQCD scan:
    print("\n  Actual Rest-Sink (p'=0) Actual-Operator Joint-(A,J,D) Forecasts for ETMC (2607.20337):")
    print(f"  {'Ensemble':10s} {'MpiL':>5s} {'Q2(100)':>7s} | {'Yao cmb':>8s} {'Sie cmb':>8s} {'dA(Yao)':>8s} {'dJ(Yao)':>8s} | {'Q2(110)':>7s} {'Yao t1':>8s} {'Yao t3':>8s} {'Yao cmb':>8s} | {'Vir_rlc':>8s}")
    etmc = [("ETMC B64", 0.1402, 64*0.07948, 0.9418), ("ETMC C80", 0.1367, 80*0.06819, 0.9412),
            ("ETMC D96", 0.1408, 96*0.05685, 0.9464), ("ETMC E112", 0.1365, 112*0.04892, 0.9424)]
    for name, M_e, Lfm_e, mN_e in etmc:
        Le = Lfm_e / HBARC; dke = 2.0 * np.pi / Le
        D100 = dke * np.array([1.0, 0.0, 0.0]); Ep100 = math.sqrt(mN_e**2 + float(np.dot(D100, D100)))
        Q2_100 = float(np.dot(D100, D100)) - (mN_e - Ep100)**2
        r1y, r3y, _ = eval_ratio_shift_pair(-D100, np.zeros(3), M_e, Le, m=mN_e, include_c123=True, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, spin_channels=all_spins)
        r1s, r3s, _ = eval_ratio_shift_pair(-D100, np.zeros(3), M_e, Le, m=mN_e, include_c123=True, c1=C1_SIE, c2=C2_SIE, c3=C3_SIE, spin_channels=all_spins)
        ay, jy, dy, _, _ = solve_joint_AJD(r1y + r3y); _, _, ds, _, _ = solve_joint_AJD(r1s + r3s)
        D110 = dke * np.array([1.0, 1.0, 0.0]); Ep110 = math.sqrt(mN_e**2 + float(np.dot(D110, D110)))
        Q2_110 = float(np.dot(D110, D110)) - (mN_e - Ep110)**2
        r1y2, r3y2, _ = eval_ratio_shift_pair(-D110, np.zeros(3), M_e, Le, m=mN_e, include_c123=True, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, spin_channels=all_spins)
        d1_2 = solve_joint_AJD(r1y2)[2]; d3_2 = solve_joint_AJD(r3y2)[2]; dc_2 = solve_joint_AJD(r1y2 + r3y2)[2]
        P_rl_e = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_e, l, mN_e), Le) + P_FV_from_dmN(lambda l: dmN_c123(M_e, l, C1_YAO, C2_YAO, C3_YAO), Le)
        vir_e = -4.0 * mN_e * P_rl_e / (dke**2)
        print(f"  {name:10s} {M_e*Le:5.2f} {Q2_100:7.4f} | {dy:+8.4f} {ds:+8.4f} {ay:+8.5f} {jy:+8.5f} | {Q2_110:7.4f} {d1_2:+8.4f} {d3_2:+8.4f} {dc_2:+8.4f} | {vir_e:+8.4f}")
        assert dy < -0.17 and ds < -0.15

    print("\n  Physical isoQCD (m_pi = 135.0 MeV) Volume Scan (Rest-Sink/Breit Virial Benchmark):")
    print(f"  {'Mpi*L':>6s} {'L(fm)':>6s} {'Qmin2':>7s} {'e^-ML':>8s} | {'PFV(rl+c)':>9s} {'Vir(rl+c)':>9s} {'Vir(DF)':>8s} {'|dD/D|%':>8s}")
    for ml in [3.5, 3.8, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0]:
        Lv = ml / M_PI_ISO; qm2 = (2.0 * np.pi / Lv)**2
        P_rl = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_PI_ISO, l, M_N), Lv) + P_FV_from_dmN(lambda l: dmN_c123(M_PI_ISO, l, C1_YAO, C2_YAO, C3_YAO), Lv)
        P_df = P_FV_HB_Op3(M_PI_ISO, Lv) + P_FV_from_dmN(lambda l: dmN_Delta(M_PI_ISO, l), Lv) + P_FV_from_dmN(lambda l: dmN_c123(M_PI_ISO, l, C1_DF, C2_DF, C3_DF), Lv)
        v_rl = -4.0 * M_N * P_rl / qm2; v_df = -4.0 * M_N * P_df / qm2
        D_ref = -3.45 / (1.0 + qm2 / 0.68**2)**2
        print(f"  {ml:6.2f} {Lv*HBARC:6.2f} {qm2:7.4f} {math.exp(-ml):8.5f} | {P_rl*1e3:9.3f} {v_rl:+9.4f} {v_df:+8.4f} {abs(v_rl/D_ref)*100:7.2f}%")

    # --------------------------------------------------------------------------
    # [4] UNBIASED t -> 0 EXTRAPOLATION AUDIT (REQUEST 2)
    # --------------------------------------------------------------------------
    print("\n[4] UNBIASED t -> 0 EXTRAPOLATION AUDIT (FIXED SHIFT, t_max SEPARATION, 14 TRUTHS & MC)")
    w_diag = 1.0 / SD_TOT**2; cov_inv = np.diag(w_diag); tcut_A = 4.0 * M_PI_A**2
    d55 = D_2pi_disp(Q2_D, M_PI_A, 0.55); d55_0 = float(D_2pi_disp([0.0], M_PI_A, 0.55)[0])
    d65 = D_2pi_disp(Q2_D, M_PI_A, 0.65); d65_0 = float(D_2pi_disp([0.0], M_PI_A, 0.65)[0])
    d75 = D_2pi_disp(Q2_D, M_PI_A, 0.75); d75_0 = float(D_2pi_disp([0.0], M_PI_A, 0.75)[0])
    _, _, w0_z4, s_z4 = build_zexp_projector(Q2_D, cov_inv, tcut_A, 2, 4.0)
    _, _, w0_z2, s_z2 = build_zexp_projector(Q2_D, cov_inv, tcut_A, 2, 2.0)

    shift_65_2 = d65_0 - float(w0_z2 @ d65)
    shift_55_2 = d55_0 - float(w0_z2 @ d55)
    shift_75_2 = d75_0 - float(w0_z2 @ d75)
    shift_65_4 = d65_0 - float(w0_z4 @ d65)
    print("  Exact data-independent shift Delta_sub = d(0) - w0.d (identical for ANY dataset!):")
    print(f"    Lam=0.65, tmax=2.0: {shift_65_2:+.6f} | Lam=0.55, tmax=2.0: {shift_55_2:+.6f} | Lam=0.75, tmax=2.0: {shift_75_2:+.6f} | Lam=0.65, tmax=4.0: {shift_65_4:+.6f}")
    assert abs(shift_65_2 - (-0.089075)) < 1e-4

    t0_z4 = tcut_A * (1.0 - math.sqrt(1.0 + 4.0 / tcut_A))
    truths = {
        "Disp-ChPT Soft (-3.40)"    : make_dispersive_truth(M_PI_A, -3.40, 0.65, 0.52, 0.35, 1.00, 0.40, 1.60, 0.50),
        "Disp-ChPT Deep (-4.10)"    : make_dispersive_truth(M_PI_A, -4.10, 0.65, 0.50, 0.30, 0.95, 0.40, 1.55, 0.50),
        "Disp-ChPT Mod  (-2.80)"    : make_dispersive_truth(M_PI_A, -2.80, 0.65, 0.60, 0.35, 1.10, 0.40, 1.70, 0.50),
        "Non-ChPT ResDisp (-3.40)"  : make_resonance_disp_truth(M_PI_A, -3.40, 0.50, 0.50, 0.98, 0.15, 1.45, 0.40),
        "Non-ChPT ResHard (-3.00)"  : make_resonance_disp_truth(M_PI_A, -3.00, 0.70, 0.40, 1.15, 0.30, 1.65, 0.50),
        "MesonDom 0.6/1/1.5 (-3.0)" : make_meson_dom_truth(-3.00, 0.60, 1.00, 1.50),
        "MesonDom 0.7/1.1/1.6(-2.8)": make_meson_dom_truth(-2.80, 0.70, 1.10, 1.60),
        "Dipole L=0.68 (-3.45)"     : lambda q: -3.45 / (1.0 + np.asarray(q)/0.68**2)**2,
        "Tripole L=1.00 (-2.70)"    : lambda q: -2.70 / (1.0 + np.asarray(q)/1.00**2)**3,
        "Tripole L=1.00 (-3.40)"    : lambda q: -3.40 / (1.0 + np.asarray(q)/1.00**2)**3,
        "Tripole L=0.85 (-3.40)"    : lambda q: -3.40 / (1.0 + np.asarray(q)/0.85**2)**3,
        "Tripole L=1.15 (-2.50)"    : lambda q: -2.50 / (1.0 + np.asarray(q)/1.15**2)**3,
        "Quadpole L=1.20 (-2.60)"   : lambda q: -2.60 / (1.0 + np.asarray(q)/1.20**2)**4,
        "z(k=2) exact (-3.35)"      : lambda q: -0.681 + 3.69*z_map(np.asarray(q), tcut_A, t0_z4) - 6.3*z_map(np.asarray(q), tcut_A, t0_z4)**2,
    }
    print(f"\n  Noiseless Bias (Fitted D(0) - True D(0)) Across 14 Diverse Ground Truths:")
    print(f"  {'Ground Truth':27s} | {'Dipole':>7s} {'Tripole':>7s} {'z2(4.0)':>7s} {'z2(2.0)':>7s} {'Ch65(4)':>7s} {'Ch65(2)':>7s} {'Ch55(2)':>7s} | {'Ch65 vs z2':>10s}")
    n_worse = 0; bias_map = {}
    for name, fn in truths.items():
        yt = np.asarray(fn(Q2_D), dtype=float); dtr = float(np.atleast_1d(fn(0.0))[0])
        b_dip = fit_multipole_gn(Q2_D, yt, w_diag, 2, [-3.2, 0.70])[0] - dtr
        b_tri = fit_multipole_gn(Q2_D, yt, w_diag, 3, [-2.8, 1.00])[0] - dtr
        b_z4  = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 4.0)[0] - dtr
        b_z2  = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0)[0] - dtr
        b_c64 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 4.0, d65, d65_0)[0] - dtr
        b_c62 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0, d65, d65_0)[0] - dtr
        b_c52 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0, d55, d55_0)[0] - dtr
        worse = abs(b_c62) >= abs(b_z2)
        if worse: n_worse += 1
        bias_map[name] = (b_z4, b_z2, b_c62)
        print(f"  {name:27s} | {b_dip:+7.3f} {b_tri:+7.3f} {b_z4:+7.3f} {b_z2:+7.3f} {b_c64:+7.3f} {b_c62:+7.3f} {b_c52:+7.3f} | {'WORSE' if worse else 'better':>10s}")
    b_disp_z4, b_disp_z2, b_disp_c62 = bias_map["Disp-ChPT Soft (-3.40)"]
    b_trip_z4, b_trip_z2, b_trip_c62 = bias_map["Tripole L=1.00 (-2.70)"]
    frac_tmax = (b_disp_z4 - b_disp_z2) / (b_disp_z4 - b_disp_c62)
    print(f"  Summary: ChPT(0.65) subtraction WORSENS bias on {n_worse}/14 truths (incl. Tripole L=1.00: {b_trip_z2:+.3f} -> {b_trip_c62:+.3f});")
    print(f"           On Disp-ChPT Soft, t_max 4->2 alone accounts for {frac_tmax*100:.1f}% ({b_disp_z4-b_disp_z2:+.3f} of {b_disp_z4-b_disp_c62:+.3f}) of the total shift.")
    assert n_worse >= 8 and abs(b_trip_c62) > abs(b_trip_z2) and frac_tmax > 0.5

    # 500-Trial Noisy MC on 3 contrasting truths:
    rng = np.random.default_rng(20261227); N_MC = 500
    noise = rng.normal(0.0, 1.0, size=(N_MC, len(Q2_D))) * SD_TOT[None, :]
    print("\n  500-Trial Noisy Monte Carlo on 3 Contrasting Truths (2310.08484 grid & diagonal noise):")
    for tname, dtrue in [("Disp-ChPT Soft (-3.40)", -3.40), ("Tripole L=1.00 (-2.70)", -2.70), ("Non-ChPT ResDisp (-3.40)", -3.40)]:
        yt = np.asarray(truths[tname](Q2_D), dtype=float); Y = yt[None, :] + noise
        print(f"  Truth: {tname}")
        print(f"    {'Method':23s} {'Mean':>7s} {'Bias':>7s} {'Std':>6s} {'RMSE':>6s} {'Cov68%':>7s}")
        for mlabel, pwr, p0 in [("Dipole (n=2)", 2, [-3.2, 0.70]), ("Tripole (n=3)", 3, [-2.7, 1.00])]:
            res = [fit_multipole_gn(Q2_D, Y[i], w_diag, pwr, p0)[:2] for i in range(N_MC)]
            est = np.array([r[0] for r in res]); sig = np.array([r[1] for r in res])
            print(f"    {mlabel:23s} {np.mean(est):+7.3f} {np.mean(est)-dtrue:+7.3f} {np.std(est):6.3f} {math.sqrt(np.mean((est-dtrue)**2)):6.3f} {100*np.mean(np.abs(est-dtrue)<=sig):6.1f}%")
        for mlabel, wv, sv, sh in [("z(k=2, tmax=4.0)", w0_z4, s_z4, 0.0), ("z(k=2, tmax=2.0)", w0_z2, s_z2, 0.0),
                                   ("ChPT(0.65)+z(k=2,4.0)", w0_z4, s_z4, shift_65_4), ("ChPT(0.65)+z(k=2,2.0)", w0_z2, s_z2, shift_65_2)]:
            est = Y @ wv + sh
            print(f"    {mlabel:23s} {np.mean(est):+7.3f} {np.mean(est)-dtrue:+7.3f} {np.std(est):6.3f} {math.sqrt(np.mean((est-dtrue)**2)):6.3f} {100*np.mean(np.abs(est-dtrue)<=sv):6.1f}%")

    # --------------------------------------------------------------------------
    # [5] FULL 33-BIN REANALYSIS, CORRELATIONS, FV ENVELOPE, CHIRAL & HEADLINE
    # --------------------------------------------------------------------------
    print("\n[5] 33-BIN 2310.08484 REANALYSIS, CORRELATIONS, FV ENVELOPE & FINAL HEADLINE")
    max_D_diff = float(np.max(np.abs(D_TOT - (D_G + D_Q))))
    max_A_diff = float(np.max(np.abs(A_TOT - (A_G + A_Q))))
    print(f"  Data consistency max|D_tot-(D_g+D_q)| = {max_D_diff:.2e}, max|A_tot-(A_g+A_q)| = {max_A_diff:.2e}")
    assert max_D_diff < 2e-6 and max_A_diff < 2e-6

    # (a) Raw fits (diagonal weights) & bin-to-bin correlation calibration vs 2310.08484 Table I/III:
    r_dip = fit_multipole_gn(Q2_D, D_TOT, w_diag, 2, [-3.4, 0.68])
    r_tri = fit_multipole_gn(Q2_D, D_TOT, w_diag, 3, [-2.7, 1.00])
    r_z4  = fit_zexp_gls(Q2_D, D_TOT, cov_inv, tcut_A, 2, 4.0)
    r_z2  = fit_zexp_gls(Q2_D, D_TOT, cov_inv, tcut_A, 2, 2.0)
    r_c62 = fit_zexp_gls(Q2_D, D_TOT, cov_inv, tcut_A, 2, 2.0, d65, d65_0)
    print("\n  Raw 2310.08484 Fits (m_pi=169 MeV, L=4.37 fm, diagonal/uncorrelated weights):")
    print(f"    Tripole (n=3)          : {r_tri[0]:+.3f} +/- {r_tri[1]:.3f} (Lam={r_tri[2]:.3f}, chi2/dof={r_tri[4]:.2f})")
    print(f"    z(k=2, tmax=4.0) [2310]: {r_z4[0]:+.3f} +/- {r_z4[1]:.3f} (chi2/dof={r_z4[3]:.2f}) [pub full-cov: -3.35 +/- 0.58]")
    print(f"    Dipole (n=2)           : {r_dip[0]:+.3f} +/- {r_dip[1]:.3f} (Lam={r_dip[2]:.3f}, chi2/dof={r_dip[4]:.2f})")
    print(f"    z(k=2, tmax=2.0) [opt] : {r_z2[0]:+.3f} +/- {r_z2[1]:.3f} (chi2/dof={r_z2[3]:.2f})")
    print(f"    ChPT(0.65)+z(k=2, 2.0) : {r_c62[0]:+.3f} +/- {r_c62[1]:.3f} (chi2/dof={r_c62[3]:.2f})")
    raw_5 = [r_tri[0], r_z4[0], r_dip[0], r_z2[0], r_c62[0]]
    half_spread_5 = 0.5 * (max(raw_5) - min(raw_5))
    half_spread_4 = 0.5 * (max(raw_5[:4]) - min(raw_5[:4]))
    print(f"    Model half-spread: {half_spread_4:.3f} (4 unsubtracted) / {half_spread_5:.3f} (all 5 ansatze)")

    print("\n  Bin-Correlation Calibration rho_ij = rho0 * exp(-|Q_i^2 - Q_j^2|/ell) vs 2310.08484 Table I/III:")
    print(f"  {'rho0':>5s} {'ell':>5s} | {'z2(4.0) D_tot':>16s} {'chi2/d':>6s} | {'z2(2.0) D_tot':>16s} | {'z2(4.0) D_g':>15s} {'chi2':>5s} | {'z2(4.0) D_q':>15s} {'chi2':>5s}")
    corr_stats = {}
    for rho0, ell in [(0.0, 0.30), (0.1, 0.15), (0.2, 0.30), (0.3, 0.30), (0.5, 0.30)]:
        R = np.eye(len(Q2_D)) + rho0 * (1.0 - np.eye(len(Q2_D))) * np.exp(-np.abs(Q2_D[:, None] - Q2_D[None, :]) / ell)
        assert float(np.min(np.linalg.eigvalsh(R))) > 1e-6
        rt4 = fit_zexp_gls(Q2_D, D_TOT, np.linalg.inv(np.outer(SD_TOT, SD_TOT) * R), tcut_A, 2, 4.0)
        rt2 = fit_zexp_gls(Q2_D, D_TOT, np.linalg.inv(np.outer(SD_TOT, SD_TOT) * R), tcut_A, 2, 2.0)
        rg4 = fit_zexp_gls(Q2_D, D_G,   np.linalg.inv(np.outer(SD_G, SD_G) * R),     tcut_A, 2, 4.0)
        rq4 = fit_zexp_gls(Q2_D, D_Q,   np.linalg.inv(np.outer(SD_Q, SD_Q) * R),     tcut_A, 2, 4.0)
        corr_stats[(rho0, ell)] = (rt4[1], rt2[1])
        print(f"  {rho0:5.2f} {ell:5.2f} | {rt4[0]:+6.3f} +/- {rt4[1]:.3f} {rt4[3]:6.2f} | {rt2[0]:+6.3f} +/- {rt2[1]:.3f} | {rg4[0]:+6.3f} +/- {rg4[1]:.3f} {rg4[3]:5.2f} | {rq4[0]:+6.3f} +/- {rq4[1]:.3f} {rq4[3]:5.2f}")

    # (b) Single-irrep tau1 - tau3 difference WITH bin correlations, 2310.08484 Eq. (42) R-matrix correlations & cross-irrep correlation:
    print("\n  Single-Irrep <tau1^(3) - tau3^(6)> Correlation & Eq.(42) R-Matrix Audit (Request 3):")
    d_q = DQ_T1 - DQ_T3; d_g = DG_T1 - DG_T3; d_t = d_q + d_g
    # Exact values from arXiv:2310.08484 Supp. Mat. Eq. (42) (eq:renormmatrixnumbers; also arXiv:2307.11707 Eq. (55)):
    R1 = np.array([[1.056, 0.067], [-0.169, 1.68]]);  sR1 = np.array([[0.027, 0.071], [0.022, 0.18]])
    R3 = np.array([[1.039, 0.081], [-0.180, 1.625]]); sR3 = np.array([[0.028, 0.019], [0.023, 0.048]])
    R1inv = np.linalg.inv(R1); R3inv = np.linalg.inv(R3)
    G1 = np.vstack([DQ_T1, DG_T1]); G3 = np.vstack([DQ_T3, DG_T3])
    C_R_q = np.zeros((33, 33)); C_R_t = np.zeros((33, 33))
    for Rinv, sR, G, sgn in [(R1inv, sR1, G1, +1.0), (R3inv, sR3, G3, -1.0)]:
        for a in range(2):
            for b in range(2):
                dR = np.zeros((2, 2)); dR[a, b] = sR[a, b]
                dG = -sgn * (Rinv @ dR @ G)
                C_R_q += np.outer(dG[0], dG[0])
                dt_v = dG[0] + dG[1]; C_R_t += np.outer(dt_v, dt_v)
    mask_all = np.ones(33, dtype=bool); mask_hi = Q2_D >= 1.0
    for label, df_full, s1_f, s3_f, CR_f, mask in [
        ("D_q   ALL Q^2 (33 bins)",    d_q, SDQ_T1, SDQ_T3, C_R_q, mask_all),
        ("D_tot ALL Q^2 (33 bins)",    d_t, np.hypot(SDG_T1, SDQ_T1), np.hypot(SDG_T3, SDQ_T3), C_R_t, mask_all),
        ("D_q   Q^2 >= 1.0 (13 bins)", d_q, SDQ_T1, SDQ_T3, C_R_q, mask_hi),
        ("D_tot Q^2 >= 1.0 (13 bins)", d_t, np.hypot(SDG_T1, SDQ_T1), np.hypot(SDG_T3, SDQ_T3), C_R_t, mask_hi),
    ]:
        q_m = Q2_D[mask]; df = df_full[mask]; s1 = s1_f[mask]; s3 = s3_f[mask]; CR = CR_f[np.ix_(mask, mask)]
        n = len(q_m); ones = np.ones(n)
        print(f"  {label}:")
        print(f"    {'Correlation Model':36s} | {'GLS mean':>9s} {'err':>7s} {'z_GLS':>7s} {'chi2/d':>6s} | {'Diag-wt z':>9s}")
        for cname, rb, ell, rir, add_R in [
            ("Uncorrelated (rho_b=0, no R-corr)",     0.0, 0.3, 0.0, False),
            ("rho_b=0 + Eq.(42) R-matrix corr only",  0.0, 0.3, 0.0, True),
            ("rho_b=0.2, ell=0.3 (rho_ir=0)",         0.2, 0.3, 0.0, False),
            ("rho_b=0.3, ell=0.3 (rho_ir=0)",         0.3, 0.3, 0.0, False),
            ("rho_b=0.5, ell=0.3 (rho_ir=0)",         0.5, 0.3, 0.0, False),
            ("rho_b=0.3, ell=0.5 (rho_ir=0)",         0.3, 0.5, 0.0, False),
            ("rho_b=0.5, ell=0.5 (rho_ir=0)",         0.5, 0.5, 0.0, False),
            ("rho_b=0.3, ell=10  (long-range)",       0.3, 10., 0.0, False),
            ("rho_b=0.3, ell=0.3 + Eq.(42) R-corr",   0.3, 0.3, 0.0, True),
            ("rho_b=0.3, ell=0.3, rho_ir=+0.3",       0.3, 0.3, 0.3, False),
            ("rho_b=0.3, ell=0.3, rho_ir=+0.5",       0.3, 0.3, 0.5, False),
        ]:
            sd = np.sqrt(s1**2 + s3**2 - 2.0 * rir * s1 * s3)
            w0 = (1.0 / sd**2); w0 /= np.sum(w0); mn_dw = float(w0 @ df)
            R = np.eye(n) + rb * (1.0 - np.eye(n)) * np.exp(-np.abs(q_m[:, None] - q_m[None, :]) / ell)
            if add_R:
                assert np.all(sd**2 > np.diag(CR))
                sd_stat = np.sqrt(sd**2 - np.diag(CR))
                C = np.outer(sd_stat, sd_stat) * R + CR
            else:
                C = np.outer(sd, sd) * R
            assert float(np.min(np.linalg.eigvalsh(C))) > 1e-8
            Cinv = np.linalg.inv(C)
            v_gls = 1.0 / float(ones @ Cinv @ ones); mn_gls = v_gls * float(ones @ Cinv @ df)
            e_gls = math.sqrt(v_gls); chi2 = float((df - mn_gls) @ Cinv @ (df - mn_gls)) / (n - 1)
            e_dw = math.sqrt(float(w0 @ C @ w0))
            print(f"    {cname:36s} | {mn_gls:+9.4f} {e_gls:7.4f} {mn_gls/e_gls:+7.2f} {chi2:6.2f} | {mn_dw/e_dw:+9.2f}")
            if label.startswith("D_q   ALL") and cname.startswith("rho_b=0.3, ell=0.3 ("):
                assert abs(mn_gls / e_gls) < 2.6  # drops below 3 sigma under moderate bin correlation!

    # (c) Exact propagation of boosted actual-operator FV shifts onto D(0):
    print("\n  Propagated Actual Boosted FV Shift Delta_FV D(0) = D(0)_corr - D(0)_raw (Request 1):")
    def full_vec_conn(k):
        return np.array(conn_res[k], dtype=float)  # EXACT across ALL 33 bins!
    def tail_vec_glu(k):
        rt = float(np.mean([glu_res[k][b] / vir_all[b] for b in range(7, 11)]))
        return np.concatenate([glu_res[k], vir_all[11:] * rt])
    def zero_tail_vec(arr11):
        return np.concatenate([arr11[:11], np.zeros(33 - 11)])

    prop_specs = [
        ("Conn Yao comb (OLS, 33b)",  full_vec_conn('Yao_cmb'), True),
        ("Conn Yao comb (cbU, 33b)",  full_vec_conn('Yao_cbU'), True),
        ("Conn Sie comb (OLS, 33b)",  full_vec_conn('Sie_cmb'), True),
        ("Gluon Yao comb (OLS)",      tail_vec_glu('Yao_cmb'),  True),
        ("Gluon Yao comb (c-bin U)",  tail_vec_glu('Yao_cbU'),  True),
        ("Gluon Sie comb (OLS)",      tail_vec_glu('Sie_cmb'),  True),
        ("Conn Yao tau1-only (33b)",  full_vec_conn('Yao_t1'),  False),
        ("Conn Yao tau3-only (33b)",  full_vec_conn('Yao_t3'),  False),
        ("Gluon Yao tau1-only",       tail_vec_glu('Yao_t1'),   False),
        ("Gluon Yao tau3-only",       tail_vec_glu('Yao_t3'),   False),
        ("Conn Yao comb (Q2<=0.5)",   zero_tail_vec(conn_res['Yao_cmb']), False),
        ("Gluon Yao comb (Q2<=0.5)",  zero_tail_vec(glu_res['Yao_cmb']),  False),
        ("Conn O(p^3) comb (33b)",    full_vec_conn('Op3_cmb'), False),
    ]
    print(f"  {'Boosted FV Model':26s} | {'z2(4.0)':>8s} {'z2(2.0)':>8s} {'Dipole':>8s} {'Tripole':>8s} | {'Group':>10s}")
    comb_z4, all_z4, comb_z2, all_z2 = [], [], [], []
    for mname, dvec, is_comb in prop_specs:
        s4 = -float(w0_z4 @ dvec); s2 = -float(w0_z2 @ dvec)
        sd = fit_multipole_gn(Q2_D, D_TOT - dvec, w_diag, 2, [-3.4, 0.68])[0] - r_dip[0]
        st = fit_multipole_gn(Q2_D, D_TOT - dvec, w_diag, 3, [-2.7, 1.00])[0] - r_tri[0]
        if is_comb:
            comb_z4.append(s4); comb_z2.append(s2)
        if not mname.startswith("Conn O(p^3)"):
            all_z4.append(s4); all_z2.append(s2)
        print(f"  {mname:26s} | {s4:+8.4f} {s2:+8.4f} {sd:+8.4f} {st:+8.4f} | {'combined' if is_comb else 'env/p3':>10s}")

    fv_z4_mid = 0.5 * (min(comb_z4) + max(comb_z4))
    fv_z4_err = max(max(all_z4) - fv_z4_mid, fv_z4_mid - min(all_z4))
    fv_z2_mid = 0.5 * (min(comb_z2) + max(comb_z2))
    fv_z2_err = max(max(all_z2) - fv_z2_mid, fv_z2_mid - min(all_z2))
    print(f"  Adopted z2(4.0) FV envelope: {fv_z4_mid:+.4f} +/- {fv_z4_err:.4f} (comb [{min(comb_z4):+.4f}, {max(comb_z4):+.4f}], full [{min(all_z4):+.4f}, {max(all_z4):+.4f}])")
    print(f"  Adopted z2(2.0) FV envelope: {fv_z2_mid:+.4f} +/- {fv_z2_err:.4f} (comb [{min(comb_z2):+.4f}, {max(comb_z2):+.4f}], full [{min(all_z2):+.4f}, {max(all_z2):+.4f}])")

    # (d) Order-consistent chiral extrapolation (m_pi: 169 -> 135.0 MeV) & 2602.19267 audit:
    M_N_169_RUN = M_N - 4.0 * C1_SIE * (M_PI_A**2 - M_PI_ISO**2) - (3.0 * G_A**2 / (32.0 * np.pi * F_PI**2)) * (M_PI_A**3 - M_PI_ISO**3)
    def chiral_extrap(D_base):
        c8_y  = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N, C1_YAO, C2_YAO, C3_YAO) - D_base, -20, 5)
        sh_y  = D0_Op4_dless(M_PI_ISO, c8_y, M_N, C1_YAO, C2_YAO, C3_YAO) - D_base
        c8_s  = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N, C1_SIE, C2_SIE, C3_SIE) - D_base, -20, 5)
        sh_s  = D0_Op4_dless(M_PI_ISO, c8_s, M_N, C1_SIE, C2_SIE, C3_SIE) - D_base
        c8_df = optimize.brentq(lambda x: D0_Oeps4_dfull_clean(M_PI_A, x, M_N) - D_base, -20, 5)
        sh_df = D0_Oeps4_dfull_clean(M_PI_ISO, c8_df, M_N) - D_base
        c8_yr = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N_169_RUN, C1_YAO, C2_YAO, C3_YAO) - D_base, -20, 5)
        sh_yr = D0_Op4_dless(M_PI_ISO, c8_yr, M_N, C1_YAO, C2_YAO, C3_YAO) - D_base
        c8_dr = optimize.brentq(lambda x: D0_Oeps4_dfull_clean(M_PI_A, x, M_N_169_RUN) - D_base, -20, 5)
        sh_dr = D0_Oeps4_dfull_clean(M_PI_ISO, c8_dr, M_N) - D_base
        shs = [sh_y, sh_s, sh_df, sh_yr, sh_dr]
        mid = 0.5 * (max(shs) + min(shs)); spr = 0.5 * (max(shs) - min(shs))
        y2 = abs(5.0 * (M_PI_ISO**2 - M_PI_A**2))
        return mid, math.hypot(spr, y2), spr, y2, (c8_y, sh_y, c8_s, sh_s, c8_df, sh_df, sh_yr, sh_dr)

    D_inf_z4 = r_z4[0] + fv_z4_mid
    dchi_z4, schi_z4, spr_z4, y2_err, det_z4 = chiral_extrap(D_inf_z4)
    dchi_raw, schi_raw, _, _, _ = chiral_extrap(r_z4[0])
    D_inf_z2 = r_z2[0] + fv_z2_mid
    dchi_z2, schi_z2, _, _, _ = chiral_extrap(D_inf_z2)
    eoms_slope = (D0_2312_full_EOMS(M_PI_A, 1.0) - D0_2312_full_EOMS(M_PI_A, 0.0)) / M_N
    assert eoms_slope < -0.5

    print(f"\n  Order-Consistent Chiral Extrapolation from D(0; 169 MeV, L->inf) = {D_inf_z4:+.4f}:")
    print(f"    DL-Yao (fixed mN): c8={det_z4[0]:+.3f}, sh={det_z4[1]:+.4f} | DL-Sie: c8={det_z4[2]:+.3f}, sh={det_z4[3]:+.4f} | DF-clean: c8D={det_z4[4]:+.3f}, sh={det_z4[5]:+.4f}")
    print(f"    Running mN(169)={M_N_169_RUN:.4f} GeV: DL-Yao sh={det_z4[6]:+.4f}, DF-clean sh={det_z4[7]:+.4f} | 2312.09675 EOMS dD/d(c8D*mN)={eoms_slope:+.4f}")
    print(f"    Adopted chiral shift: {dchi_z4:+.4f} +/- {schi_z4:.4f} (EFT spread {spr_z4:.4f}, |y2|<=5: {y2_err:.4f})")

    D_2602_tree = -4.6 * 0.938; D_2602_Op4 = D0_Op4_dless(0.139, -4.6, 0.938, C1_YAO, C2_YAO, C3_YAO)
    D_2602_170  = D0_Op4_dless(0.170, -4.6, 0.904, C1_YAO, C2_YAO, C3_YAO)
    print(f"  Audit of 2602.19267: 170 MeV O(p^4)={D_2602_170:+.4f} (nb -3.1315); 139 MeV tree={D_2602_tree:+.4f} vs O(p^4)={D_2602_Op4:+.4f} (omitted +{D_2602_Op4-D_2602_tree:.4f})")
    assert abs((D_2602_Op4 - D_2602_tree) - 0.931) < 0.02

    # (e) Scalar-trace radius sum rule & final itemized headline result:
    ag, sag, lg, slg = 0.501, 0.027, 1.262, 0.018
    aq, saq, lq, slq = 0.510, 0.025, 1.477, 0.044
    def rA_sep(a1, l1, a2, l2): return math.sqrt((12.0*a1/l1**2 + 12.0*a2/l2**2) / (a1 + a2)) * HBARC
    rA_fm = rA_sep(ag, lg, aq, lq); eps_r = 1e-6
    srA_tab3 = math.sqrt(sum(((rA_sep(*([ag,lg,aq,lq][:i] + [[ag,lg,aq,lq][i]+eps_r] + [ag,lg,aq,lq][i+1:])) - rA_fm)/eps_r * [sag,slg,saq,slq][i])**2 for i in range(4)))
    dipA = fit_multipole_gn(Q2_A, A_TOT, 1.0 / SA_TOT**2, 2, [1.0, 1.37])
    srA_fm = max(srA_tab3, (math.sqrt(12.0) / dipA[2] * HBARC) * (dipA[3] / dipA[2]))

    s_t0_z4 = max(half_spread_5, abs(b_disp_z4), abs(b_trip_z4))
    s_t0_z2 = max(half_spread_5, abs(b_disp_z2), abs(b_trip_z2))
    D_phys_z4 = D_inf_z4 + dchi_z4
    D_phys_raw_z4 = r_z4[0] + dchi_raw
    D_phys_z2 = D_inf_z2 + dchi_z2

    s_stat_u4 = r_z4[1]; s_stat_pub = 0.580
    s_stat_c4_lo, s_stat_c4_hi = corr_stats[(0.3, 0.30)][0], corr_stats[(0.5, 0.30)][0]
    s_stat_u2 = r_z2[1]
    s_stat_c2_lo, s_stat_c2_hi = corr_stats[(0.3, 0.30)][1], corr_stats[(0.5, 0.30)][1]

    tot_u4   = math.sqrt(s_stat_u4**2 + s_t0_z4**2 + fv_z4_err**2 + schi_z4**2)
    tot_pub4 = math.sqrt(s_stat_pub**2 + s_t0_z4**2 + fv_z4_err**2 + schi_z4**2)
    tot_c4lo = math.sqrt(s_stat_c4_lo**2 + s_t0_z4**2 + fv_z4_err**2 + schi_z4**2)
    tot_c4hi = math.sqrt(s_stat_c4_hi**2 + s_t0_z4**2 + fv_z4_err**2 + schi_z4**2)
    tot_u2   = math.sqrt(s_stat_u2**2 + s_t0_z2**2 + fv_z2_err**2 + schi_z2**2)
    tot_c2lo = math.sqrt(s_stat_c2_lo**2 + s_t0_z2**2 + fv_z2_err**2 + schi_z2**2)
    tot_c2hi = math.sqrt(s_stat_c2_hi**2 + s_t0_z2**2 + fv_z2_err**2 + schi_z2**2)

    tot_raw_u4   = math.sqrt(s_stat_u4**2 + s_t0_z4**2 + schi_raw**2)
    tot_raw_pub4 = math.sqrt(s_stat_pub**2 + s_t0_z4**2 + schi_raw**2)
    tot_raw_c4lo = math.sqrt(s_stat_c4_lo**2 + s_t0_z4**2 + schi_raw**2)
    tot_raw_c4hi = math.sqrt(s_stat_c4_hi**2 + s_t0_z4**2 + schi_raw**2)

    rT_fm = math.sqrt(rA_fm**2 - 4.5 * D_phys_z4 / (M_N / HBARC)**2)
    srT_u4  = math.hypot(rA_fm * srA_fm, 2.25 * tot_u4   / (M_N / HBARC)**2) / rT_fm
    srT_pub = math.hypot(rA_fm * srA_fm, 2.25 * tot_pub4 / (M_N / HBARC)**2) / rT_fm
    srT_c4h = math.hypot(rA_fm * srA_fm, 2.25 * tot_c4hi / (M_N / HBARC)**2) / rT_fm

    print("\n" + "=" * 82)
    print("FINAL REVISED ITEMIZED RESULT (m_pi = 135.0 MeV, L -> inf, fixed a = 0.091 fm)")
    print("=" * 82)
    print(f"  Primary baseline [plain z(k=2, tmax=4.0), boosted actual-op FV + chiral]:")
    print(f"    D(0) = {D_phys_z4:+.3f} +/- {s_stat_u4:.3f} (stat, uncorr bins) [pub full-cov: {s_stat_pub:.3f}; corr rho0=0.3-0.5: {s_stat_c4_lo:.3f}-{s_stat_c4_hi:.3f}]")
    print(f"                 +/- {s_t0_z4:.3f} (t->0) +/- {fv_z4_err:.3f} (FV) +/- {schi_z4:.3f} (chiral)")
    print(f"         = {D_phys_z4:+.2f} +/- {tot_u4:.2f} (uncorr bins) | +/- {tot_pub4:.2f} (pub full-cov stat) | +/- {tot_c4lo:.2f} to {tot_c4hi:.2f} (corr bins)")
    print(f"  Chiral-only benchmark (NO FV subtraction on 2310.08484): D(0) = {D_phys_raw_z4:+.3f} (+/- {tot_raw_u4:.2f} uncorr; +/- {tot_raw_pub4:.2f} pub; +/- {tot_raw_c4lo:.2f}-{tot_raw_c4hi:.2f} corr)")
    print(f"  Variant [plain z(k=2, tmax=2.0), boosted actual-op FV + chiral]:")
    print(f"    D(0) = {D_phys_z2:+.3f} +/- {s_stat_u2:.3f} (uncorr) [{s_stat_c2_lo:.3f}-{s_stat_c2_hi:.3f} corr] +/- {s_t0_z2:.3f} (t->0) +/- {fv_z2_err:.3f} (FV) +/- {schi_z2:.3f} (chiral)")
    print(f"         = {D_phys_z2:+.2f} +/- {tot_u2:.2f} (uncorr) | +/- {tot_c2lo:.2f} to {tot_c2hi:.2f} (corr)")
    print(f"  Implied scalar-trace radius r_Theta (with r_A = {rA_fm:.4f} +/- {srA_fm:.4f} fm):")
    print(f"    r_Theta = {rT_fm:.3f} +/- {srT_u4:.3f} fm (uncorr) | +/- {srT_pub:.3f} fm (pub full-cov) | +/- {srT_c4h:.3f} fm (corr rho0=0.5)")
    print(f"    (Cao et al. 2411.13398: 0.97 +/- 0.03 fm; chiQCD 2401.05496: 0.89 +/- 0.12 fm)")

    assert abs(D_phys_z4 - (-3.45)) < 0.02
    assert abs(tot_u4 - 0.70) < 0.02
    assert abs(rT_fm - 0.97) < 0.02
    print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")

if __name__ == "__main__":
    main()
