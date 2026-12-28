#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-006690 (PC-6690):
Finite-volume BChPT Casimir-Virial enhancement, O_h irrep splitting,
ChPT-threshold-subtracted t -> 0 conformal extrapolation, and order-consistent
chiral + finite-volume extrapolation of the proton D-term D(t) and D(0).

Dependencies: Python 3 standard library, numpy, scipy only.
Zero network access; zero external file reads; CWD-independent.
"""
import math
import time
import numpy as np
from scipy import special, optimize

# Exact vector-extracted unclipped data from Hackett et al. arXiv:2310.08484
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

# Single-irrep D_g, D_q from Nuc_both_irreps_splitbins.pdf (33 bins): Dg_t1, sDg_t1, Dg_t3, sDg_t3, Dq_t1, sDq_t1, Dq_t3, sDq_t3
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
# PHYSICAL CONSTANTS & EFT LOW-ENERGY CONSTANTS
# ==============================================================================
HBARC   = 0.1973269804  # GeV * fm
G_A     = 1.2754        # PDG nucleon axial coupling
F_PI    = 0.0922        # GeV (pion decay constant)
M_N     = 0.9389        # GeV (isospin-averaged physical nucleon mass)
M_PI_ISO = 0.1350       # GeV (isospin-symmetric physical pion mass)
M_PI_A  = 0.1690        # GeV (Hackett et al. 2310.08484 Ensemble A)
A_FM_A  = 0.091         # fm  (Ensemble A lattice spacing, L/a = 48)
L_FM_A  = 48.0 * A_FM_A
L_A     = L_FM_A / HBARC
C3_PREF = 3.0 * G_A**2 / (8.0 * F_PI**2)

# Delta-less LECs (GeV^-1):
#   Yao = Yao et al. (2016) covariant piN BChPT, tabulated in Gegelia & Polyakov 2104.13954 Table 1
#   Sie = Siemens et al. (2017), tabulated in Alharazin 2312.09675 Eq. (20)
C1_YAO, C2_YAO, C3_YAO = -1.22, 3.58, -6.04
C1_SIE, C2_SIE, C3_SIE = -0.82, 3.56, -4.59

# Delta-full couplings & LECs (Alharazin 2312.09675 Eq. (20)):
G_PIND  = 1.35
DELTA_D = 1.232 - M_N   # 0.2931 GeV (m_Delta - m_N)
C1_DF,  C2_DF,  C3_DF  = -1.15, 1.57, -2.54
C_DELTA = 2.0 * G_PIND**2 / (3.0 * F_PI**2)

# Unpack embedded 2310.08484 arrays
_D_arr = np.array(D_DATA, dtype=float)
Q2_D, D_TOT, SD_TOT, D_G, SD_G, D_Q, SD_Q = [_D_arr[:, i] for i in range(7)]

_A_arr = np.array(A_DATA, dtype=float)
Q2_A, A_TOT, SA_TOT, A_G, SA_G, A_Q, SA_Q = [_A_arr[:, i] for i in range(7)]

_I_arr = np.array(IRREP_D_DATA, dtype=float)
DG_T1, SDG_T1, DG_T3, SDG_T3, DQ_T1, SDQ_T1, DQ_T3, SDQ_T3 = [_I_arr[:, i] for i in range(8)]

# ==============================================================================
# INTEGER LATTICE VECTORS FOR POISSON SUMMATION
# ==============================================================================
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

NVECS, NNORMS, UNORMS, UMULTS = build_nvecs(6)

# ==============================================================================
# SECTION 1: INFINITE-VOLUME BChPT IDENTITIES & CROSS-CHECKS
# ==============================================================================
def inf_vol_Op3_trace(qmag, Mval):
    """Exact d=3 dim-reg infinite-volume Tr(T^{ij}(q)) / C3 at O(p^3) HBChPT (cancellation-free)."""
    xs, ws = np.polynomial.legendre.leggauss(32)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    q2 = qmag**2
    if q2 == 0.0:
        return 0.0
    val = 0.0
    for x, w in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(Mval**2 + s * q2)
        dA = s * q2 / (A + Mval)  # A - Mval without float64 cancellation
        # Analytic cancellation of q=0 term: 5 A^3 - 9 M^2 A + 4 M^3 = (A - M)(5 A^2 + 5 A M - 4 M^2)
        t1 = dA * (5.0 * A**2 + 5.0 * A * Mval - 4.0 * Mval**2) / (8.0 * np.pi)
        t2 = ((u**2 / 3.0 - 2.0 * s) * q2) * (-3.0 * A / (8.0 * np.pi))
        t3 = s * q2 * (s * q2 - 3.0 * Mval**2) / (8.0 * np.pi * A)
        val += w * (-(t1 + t2 + t3))
    return val

def inf_vol_Op3_T00_diff(qmag, Mval):
    """Exact d=3 dim-reg infinite-volume [T^{00}(q) - T^{00}(0)] / C3 at O(p^3) HBChPT (cancellation-free)."""
    xs, ws = np.polynomial.legendre.leggauss(32)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    q2 = qmag**2
    if q2 == 0.0:
        return 0.0
    val = 0.0
    for x, w in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(Mval**2 + s * q2)
        dA = s * q2 / (A + Mval)
        # Analytic cancellation of q=0 term: 5 A^3 - 3 M^2 A - 2 M^3 = (A - M)(5 A^2 + 5 A M + 2 M^2)
        t1 = dA * (5.0 * A**2 + 5.0 * A * Mval + 2.0 * Mval**2) / (8.0 * np.pi)
        t2 = ((u**2 / 3.0 - 2.0 * s) * q2) * (-3.0 * A / (8.0 * np.pi))
        t3 = s * q2 * (s * q2 - Mval**2) / (8.0 * np.pi * A)
        val += w * (t1 + t2 + t3)
    return val

def inf_vol_Op3_T00(qmag, Mval):
    """Exact d=3 dim-reg infinite-volume T^{00}(q) / C3 at O(p^3) HBChPT."""
    return -Mval**3 / (4.0 * np.pi) + inf_vol_Op3_T00_diff(qmag, Mval)

def imD_from_c123_kernel(t, M, c1, c2, c3, mN=M_N, n_k4=48, n_x=48):
    """Exact absorptive part Im D(t+i0) of our O(p^4) c1,c2,c3 spatial EMT kernel (t > 4 M^2)."""
    k4max = math.sqrt(t / 4.0 - M**2)
    uk, wk = np.polynomial.legendre.leggauss(n_k4)
    th = 0.25 * math.pi * (uk + 1.0); wth = 0.25 * math.pi * wk
    ux, wx = np.polynomial.legendre.leggauss(n_x)
    phi = 0.5 * math.pi * ux; wphi = 0.5 * math.pi * wx
    tot = 0.0
    for theta, w_t in zip(th, wth):
        k4 = k4max * math.sin(theta)
        dk4 = k4max * math.cos(theta) * w_t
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
    """O(p^4) BChPT two-pion spectral function Im D(t+i0), Gegelia & Polyakov 2104.13954 Eq. (13)."""
    t = np.asarray(t, dtype=float)
    mask = t > 4.0 * Mpi**2
    out = np.zeros_like(t)
    tm = t[mask]
    sq = np.sqrt(tm - 4.0 * Mpi**2)
    term1 = (-(3.0 * G_A**2 * mN * (tm - 2.0 * Mpi**2) * (tm + 4.0 * Mpi**2))
             / (64.0 * np.pi * F_PI**2 * tm**1.5)
             * np.arctan(2.0 * mN * sq / (tm - 2.0 * Mpi**2)))
    br = (20.0 * c1 * Mpi**2 * (tm + 2.0 * Mpi**2)
          + c2 * (tm**2 - 3.0 * Mpi**2 * tm - 4.0 * Mpi**4)
          + 5.0 * c3 * (tm**2 - 4.0 * Mpi**4)
          + (5.0 / 16.0) * (G_A**2 / mN) * (tm**2 + 20.0 * Mpi**2 * tm - 12.0 * Mpi**4))
    term2 = (mN * sq / (40.0 * np.pi * F_PI**2 * tm**1.5)) * br
    out[mask] = term1 + term2
    return out

def D_2pi_disp(Q2_arr, Mpi, Lambda_cut, mN=M_N, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, npts=128):
    """Un-subtracted dispersive integral (1/pi) int_{4 Mpi^2}^{Lambda_cut^2} Im D(t')/(t'+Q^2) dt'."""
    t_th = 4.0 * Mpi**2; t_hi = Lambda_cut**2
    umax = math.sqrt(t_hi - t_th)
    xs, ws = np.polynomial.legendre.leggauss(npts)
    u = 0.5 * umax * (xs + 1.0); wu = 0.5 * umax * ws
    tp = t_th + u**2; dtp = 2.0 * u * wu
    im_vals = imD_chpt_Op4(tp, Mpi, mN, c1, c2, c3)
    Q2_arr = np.atleast_1d(np.asarray(Q2_arr, dtype=float))
    return (1.0 / np.pi) * np.sum((im_vals * dtp)[None, :] / (tp[None, :] + Q2_arr[:, None]), axis=1)

# ==============================================================================
# SECTION 2: FINITE-VOLUME BChPT KERNELS (O(p^3), O(p^4) c123, O(eps^3) Delta, Relativistic)
# ==============================================================================
def kernel_Op3(qvec, M, L, nvecs=NVECS):
    """Exact Poisson-summed O(p^3) HBChPT FV tensor kernel (stripped of C3 = 3 gA^2 / (8 Fpi^2))."""
    q = np.asarray(qvec, dtype=float)
    q2 = float(np.dot(q, q))
    rvecs = L * nvecs
    rmag = np.linalg.norm(rvecs, axis=1)
    keep = (M * rmag) < 42.0
    if not np.any(keep):
        return np.zeros((3, 3)), 0.0
    rvecs = rvecs[keep]; rmag = rmag[keep]
    r_dot_q = rvecs @ q
    r2 = rmag**2
    xs, ws = np.polynomial.legendre.leggauss(24)
    xs = 0.5 * (xs + 1.0); ws = 0.5 * ws
    dTij = np.zeros((3, 3))
    dT00 = 0.0
    I3 = np.eye(3)

    for x, wx in zip(xs, ws):
        u = 1.0 - 2.0 * x; s = x * (1.0 - x)
        A = math.sqrt(M**2 + s * q2)
        ar = A * rmag
        e = np.exp(-ar) / (8.0 * np.pi)
        g0 = e / A
        g1 = -e / rmag
        g2 = (ar + 1.0) * e / rmag**3
        g3 = -(ar**2 + 3.0 * ar + 3.0) * e / rmag**5
        g4 = (ar**3 + 6.0 * ar**2 + 15.0 * ar + 15.0) * e / rmag**7
        phase = np.exp(1j * (1.0 - x) * r_dot_q)

        m0 = g0
        m_p2 = -(3.0 * g1 + r2 * g2)
        m_p4 = 15.0 * g2 + 10.0 * r2 * g3 + (r2**2) * g4
        m_pq = -1j * r_dot_q * g1
        m_pq2 = -(q2 * g1 + (r_dot_q**2) * g2)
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

    eM = np.exp(-M * rmag) / (4.0 * np.pi)
    mr = M * rmag
    h1 = -(mr + 1.0) * eM / rmag**3
    h2 = (mr**2 + 3.0 * mr + 3.0) * eM / rmag**5
    Icon_ij = -2.0 * (np.sum(h1) * I3 + np.einsum('n,ni,nj->ij', h2, rvecs, rvecs))
    Icon_00 = np.trace(Icon_ij)
    return dTij - Icon_ij, dT00 - Icon_00

def kernel_bub(qvec, M, L, nvecs=NVECS):
    """Exact Poisson-summed two-pion bubble kernel for O(p^4) c1, c2, c3."""
    q = np.asarray(qvec, dtype=float)
    q2 = float(np.dot(q, q))
    rvecs = L * nvecs
    rmag = np.linalg.norm(rvecs, axis=1)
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
        A = math.sqrt(M**2 + s * q2)
        ar = A * rmag; e = np.exp(-ar) / (8.0 * np.pi)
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

def compute_FV_c123(qvec, M, L, c1, c2, c3):
    ts, wt = np.polynomial.legendre.leggauss(24)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    Tij = np.zeros((3, 3))
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        Kb = kernel_bub(qvec, Meff, L)
        K3, _ = kernel_Op3(qvec, Meff, L)
        Tij += (w * dk4 / np.pi) * (-(2.0 * c1 * M**2 + (c2 + c3) * k4**2) * Kb - c3 * K3)
    return (3.0 / F_PI**2) * Tij

def compute_FV_Delta(qvec, M, L, delta=DELTA_D):
    ts, wt = np.polynomial.legendre.leggauss(28)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    Tij = np.zeros((3, 3))
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        wt_D = (2.0 / np.pi) * (delta / (k4**2 + delta**2))
        K3, _ = kernel_Op3(qvec, Meff, L)
        Tij += (w * dk4) * wt_D * K3
    return C_DELTA * Tij

# Scalar FV mass shifts & Virial pressures
def dmN_HB_Op3(M, L):
    z = M * L * UNORMS
    return (3.0 * G_A**2 * M**2 / (32.0 * np.pi * F_PI**2 * L)) * np.sum(UMULTS * np.exp(-z) / UNORMS)

def P_FV_HB_Op3(M, L):
    z = M * L * UNORMS
    return (G_A**2 * M**2 / (32.0 * np.pi * F_PI**2 * L)) * np.sum(UMULTS * (z + 1.0) * np.exp(-z) / UNORMS)

def dmN_rel_Op3(M, L, mN_val=M_N):
    umax = math.asinh(mN_val / M)
    us, wu = np.polynomial.legendre.leggauss(48)
    us = 0.5 * umax * (us + 1.0); wu = 0.5 * umax * wu
    r = L * UNORMS; val = 0.0
    for u, w in zip(us, wu):
        y = math.sinh(u); dy = math.cosh(u)
        x = y * M / mN_val
        B = math.sqrt((1.0 - x) * M**2 + (x * mN_val)**2)
        z = B * r; keep = z < 45.0
        if np.any(keep):
            val += w * dy * np.sum(UMULTS[keep] * special.kn(0, z[keep]))
    return (3.0 * G_A**2 * M**3 / (16.0 * np.pi**2 * F_PI**2)) * val

def dmN_c123(M, L, c1, c2, c3):
    z = M * L * UNORMS; keep = z < 45.0
    zk = z[keep]; mk = UMULTS[keep]
    return (3.0 * M**4 / (4.0 * np.pi**2 * F_PI**2)) * np.sum(
        mk * ((2.0 * c1 - c3) * special.kn(1, zk) / zk + c2 * special.kn(2, zk) / zk**2)
    )

def dmN_Delta(M, L, delta=DELTA_D):
    ts, wt = np.polynomial.legendre.leggauss(28)
    tmax = 3.5; ts = 0.5 * tmax * (ts + 1.0); wt = 0.5 * tmax * wt
    val = 0.0
    for t, w in zip(ts, wt):
        k4 = M * math.sinh(t); dk4 = M * math.cosh(t); Meff = M * math.cosh(t)
        z = Meff * L * UNORMS; keep = z < 45.0
        if np.any(keep):
            wt_D = (2.0 / np.pi) * (delta / (k4**2 + delta**2))
            val += (w * dk4) * wt_D * (Meff**2 / (4.0 * np.pi * L)) * np.sum(UMULTS[keep] * np.exp(-z[keep]) / UNORMS[keep])
    return C_DELTA * val

def P_FV_from_dmN(fn, L):
    eps = 1e-5
    return -(1.0 / 3.0) * L * (fn(L * (1.0 + eps)) - fn(L * (1.0 - eps))) / (2.0 * eps * L)

# ==============================================================================
# SECTION 3: FITTING & SYNTHETIC BENCHMARK ROUTINES
# ==============================================================================
def z_map(Q2, tcut, t0):
    return (np.sqrt(tcut + Q2) - np.sqrt(tcut - t0)) / (np.sqrt(tcut + Q2) + np.sqrt(tcut - t0))

def fit_multipole_gn(Q2, y, w_diag, n=2, p0=None):
    """Fast damped Gauss-Newton multipole fit F(Q^2) = alpha / (1 + Q^2/Lam^2)^n with diagonal weights w = 1/sig^2."""
    alpha, lam = (float(y[0]), 0.7) if p0 is None else (float(p0[0]), float(p0[1]))
    for _ in range(30):
        u = 1.0 + Q2 / (lam**2)
        f = alpha / (u**n)
        r = y - f
        J0 = 1.0 / (u**n)
        J1 = alpha * (2.0 * n * Q2 / (lam**3)) / (u**(n + 1))
        J = np.column_stack([J0, J1])
        H = J.T @ (w_diag[:, None] * J)
        g = J.T @ (w_diag * r)
        step = np.linalg.solve(H + 1e-12 * np.eye(2), g)
        # Backtracking line search ensuring lam > 0.15
        chi2_0 = float(np.sum(w_diag * r**2))
        s_fac = 1.0
        while s_fac > 1e-4:
            a_new = alpha + s_fac * step[0]
            l_new = lam + s_fac * step[1]
            if 0.15 < l_new < 8.0:
                r_new = y - a_new / ((1.0 + Q2 / (l_new**2))**n)
                if float(np.sum(w_diag * r_new**2)) <= chi2_0 + 1e-12:
                    alpha, lam = a_new, l_new
                    break
            s_fac *= 0.5
        if np.linalg.norm(s_fac * step) < 1e-10:
            break
    u = 1.0 + Q2 / (lam**2)
    r = y - alpha / (u**n)
    J = np.column_stack([1.0 / (u**n), alpha * (2.0 * n * Q2 / (lam**3)) / (u**(n + 1))])
    pcov = np.linalg.inv(J.T @ (w_diag[:, None] * J))
    chi2 = float(np.sum(w_diag * r**2))
    return alpha, math.sqrt(pcov[0, 0]), lam, math.sqrt(pcov[1, 1]), chi2 / (len(Q2) - 2)

def build_zexp_projector(Q2, cov_inv, tcut, kmax=2, tmax_opt=4.0):
    """Precompute linear GLS projection vector w_0 for fast exact z-expansion evaluation at Q^2=0."""
    t0 = tcut * (1.0 - math.sqrt(1.0 + tmax_opt / tcut))
    z = z_map(Q2, tcut, t0); z0 = z_map(0.0, tcut, t0)
    X = np.vstack([z**k for k in range(kmax + 1)]).T
    x0 = np.array([z0**k for k in range(kmax + 1)])
    pcov = np.linalg.inv(X.T @ cov_inv @ X)
    M_a = pcov @ X.T @ cov_inv       # (kmax+1, N)
    w0 = x0 @ M_a                    # (N,)
    sD0 = math.sqrt(float(x0 @ pcov @ x0))
    return X, M_a, w0, sD0

def fit_zexp_gls(Q2, y, cov_inv, tcut, kmax=2, tmax_opt=4.0, d_sub_vec=None, d_sub0=0.0):
    X, M_a, w0, sD0 = build_zexp_projector(Q2, cov_inv, tcut, kmax, tmax_opt)
    y_eff = y if d_sub_vec is None else (y - d_sub_vec)
    a = M_a @ y_eff
    resid = y_eff - X @ a
    chi2 = float(resid @ cov_inv @ resid)
    D0 = d_sub0 + float(w0 @ y_eff)
    return D0, sD0, a, chi2 / max(len(Q2) - (kmax + 1), 1)

def make_dispersive_truth(Mpi, D0_target, Lam_chi=0.65, m1=0.52, g1=0.35, m2=1.00, g2=0.40, m3=1.60, g3=0.50):
    """Analytic ground truth D(Q^2) with exact O(p^4) 2pi threshold + sigma peak + exact pQCD 1/Q^6 falloff."""
    t_th = 4.0 * Mpi**2
    xs, ws = np.polynomial.legendre.leggauss(256)
    u = 2.5 * (xs + 1.0); wu = 2.5 * ws
    tp = t_th + u**2; dtp = 2.0 * u * wu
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
    def eval_D(Q2):
        Q2 = np.atleast_1d(np.asarray(Q2, dtype=float))
        return (1.0 / np.pi) * np.sum((rho * dtp)[None, :] / (tp[None, :] + Q2[:, None]), axis=1)
    return eval_D

# ==============================================================================
# SECTION 4: CHIRAL EXTRAPOLATION FORMULAS (2006.05890 & 2312.09675)
# ==============================================================================
def D0_Op3(Mpi, mN=M_N):
    return (G_A**2 * mN / (16.0 * np.pi * F_PI**2)) * Mpi

def D0_Delta_Oeps3(Mpi, mN=M_N, gD=G_PIND, delta=DELTA_D):
    sq = math.sqrt(delta**2 - Mpi**2)
    return -(gD**2 * mN / (54.0 * F_PI**2 * np.pi**2)) * (
        17.0 * delta - 12.0 * (sq - delta) * math.log(Mpi / mN) + 12.0 * sq * math.log((delta + sq) / mN)
    )

def D0_Op4_dless(Mpi, c8, mN=M_N, c1=C1_YAO, c2=C2_YAO, c3=C3_YAO, y2=0.0):
    """Alharazin et al. 2006.05890 Eq. (16)."""
    Llog = math.log(Mpi / mN)
    t3 = D0_Op3(Mpi, mN)
    t4_log = mN * (-3.0 * G_A**2 / mN + 2.0 * (-4.0 * c1 + c2 + 2.0 * c3)) / (8.0 * np.pi**2 * F_PI**2) * Mpi**2 * Llog
    t4_fin = mN * (-G_A**2 * (3.0 * c8 + 14.0 / mN) + 8.0 * c3 - 16.0 * c1) / (32.0 * np.pi**2 * F_PI**2) * Mpi**2
    return c8 * mN + t3 + t4_log + t4_fin + y2 * Mpi**2

def D0_Oeps4_dfull_clean(Mpi, c8D, mN=M_N, c1D=C1_DF, c2D=C2_DF, c3D=C3_DF, y2D=0.0):
    """Order-consistent O(eps^3) piN+piDelta + O(eps^4) c123^Delta pion loops (Alharazin 2312.09675 Eq. (14), omitting unresummed O(eps^4) piDelta EOMS lines 2-4)."""
    Llog = math.log(Mpi / mN)
    t4_log = mN * (-3.0 * G_A**2 / mN + 2.0 * (-4.0 * c1D + c2D + 2.0 * c3D)) / (8.0 * np.pi**2 * F_PI**2) * Mpi**2 * Llog
    t4_fin = mN * (-G_A**2 * (3.0 * c8D + 14.0 / mN) + 8.0 * c3D - 16.0 * c1D) / (32.0 * np.pi**2 * F_PI**2) * Mpi**2
    return c8D * mN + D0_Op3(Mpi, mN) + D0_Delta_Oeps3(Mpi, mN) + t4_log + t4_fin + y2D * Mpi**2

def D0_2312_full_EOMS(Mpi, c8D, mN=M_N, gD=G_PIND, d=DELTA_D, c1D=C1_DF, c2D=C2_DF, c3D=C3_DF):
    """Full unresummed Alharazin 2312.09675 Eq. (14) including O(eps^4) piDelta EOMS lines 2-4 (used to audit the dD/d(c8D) sign flip)."""
    sq = math.sqrt(d**2 - Mpi**2)
    L1 = math.log(Mpi / mN); L2 = math.log((d + sq) / mN)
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
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-006690 (PROTON D-TERM LATTICE QCD ANALYSIS)")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # 1. INFINITE-VOLUME BChPT BENCHMARKS (12-DIGIT MACHINE-PRECISION CHECKS)
    # --------------------------------------------------------------------------
    print("\n[1] INFINITE-VOLUME BChPT CROSS-CHECKS (2006.05890, 2104.13954, 2312.09675)")
    q1, q2, q3 = 1e-4, 2e-4, 4e-4
    D3_q1 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q1, M_PI_A) / q1**2
    D3_q2 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q2, M_PI_A) / q2**2
    D3_q3 = -2.0 * M_N * C3_PREF * inf_vol_Op3_trace(q3, M_PI_A) / q3**2
    # Richardson extrapolation in q^2 eliminates O(q^2) finite-step truncation to 12 digits:
    D3_num = (4.0 * D3_q1 - D3_q2) / 3.0
    D3_ana = D0_Op3(M_PI_A, M_N)
    sD_12 = -(D3_q2 - D3_q1) / (q2**2 - q1**2)
    sD_23 = -(D3_q3 - D3_q2) / (q3**2 - q2**2)
    # sD(q_a, q_b) = sD(0) + c * (q_a^2 + q_b^2); eliminate c linearly:
    sD3_num = (sD_12 * (q2**2 + q3**2) - sD_23 * (q1**2 + q2**2)) / ((q2**2 + q3**2) - (q1**2 + q2**2))
    sD3_ana = -(G_A**2 * M_N) / (40.0 * np.pi * F_PI**2 * M_PI_A)
    mN3_num = C3_PREF * inf_vol_Op3_T00(0.0, M_PI_A)
    mN3_ana = -(3.0 * G_A**2 * M_PI_A**3) / (32.0 * np.pi * F_PI**2)
    dT00_q1 = C3_PREF * inf_vol_Op3_T00_diff(q1, M_PI_A) / q1**2
    dT00_q2 = C3_PREF * inf_vol_Op3_T00_diff(q2, M_PI_A) / q2**2
    dT00_num = (4.0 * dT00_q1 - dT00_q2) / 3.0
    dT00_ana = +(9.0 * G_A**2 * M_PI_A) / (128.0 * np.pi * F_PI**2)

    # Exact O(p^4) c1, c2, c3 spectral-function check vs Gegelia & Polyakov 2104.13954 Eq. (13):
    t_chk = 0.25
    sq_chk = math.sqrt(t_chk - 4.0 * M_PI_A**2)
    imD_c_ratios = {}
    for cname, (c1v, c2v, c3v) in [("c1", (1.0, 0.0, 0.0)), ("c2", (0.0, 1.0, 0.0)), ("c3", (0.0, 0.0, 1.0))]:
        ours_im = imD_from_c123_kernel(t_chk, M_PI_A, c1v, c2v, c3v)
        br_ref = (20.0 * c1v * M_PI_A**2 * (t_chk + 2.0 * M_PI_A**2)
                  + c2v * (t_chk**2 - 3.0 * M_PI_A**2 * t_chk - 4.0 * M_PI_A**4)
                  + 5.0 * c3v * (t_chk**2 - 4.0 * M_PI_A**4))
        ref_im = (M_N * sq_chk / (40.0 * np.pi * F_PI**2 * t_chk**1.5)) * br_ref
        imD_c_ratios[cname] = ours_im / ref_im

    # Exact Delta(1232) O(eps^3) slope s_D and dD(0)/dM^2 via 1D k4-integral vs Alharazin 2312.09675 Eqs. (16) & (14):
    sD_Delta_ana = (4.0 * G_PIND**2 * M_N / (45.0 * F_PI**2 * np.pi**2 * math.sqrt(DELTA_D**2 - M_PI_A**2))) * (
        math.log(M_PI_A / (DELTA_D + math.sqrt(DELTA_D**2 - M_PI_A**2)))
    )
    xs_k, ws_k = np.polynomial.legendre.leggauss(64)
    phis = 0.25 * np.pi * (xs_k + 1.0); wphis = 0.25 * np.pi * ws_k
    sD_Delta_k4 = 0.0; dD_Delta_k4 = 0.0
    for phi, wp in zip(phis, wphis):
        k4 = DELTA_D * math.tan(phi)
        Meff = math.sqrt(M_PI_A**2 + k4**2)
        # d(k4) * (2/pi) * delta/(k4^2 + delta^2) = (2/pi) dphi
        sD_Delta_k4 += wp * (2.0 / np.pi) * (-C_DELTA * M_N / (15.0 * np.pi * Meff))
        dD_Delta_k4 += wp * (2.0 / np.pi) * (C_DELTA * M_N / (12.0 * np.pi * Meff))
    eps_M2 = 1e-6
    dD_Delta_ana = (D0_Delta_Oeps3(math.sqrt(M_PI_A**2 + eps_M2)) - D0_Delta_Oeps3(math.sqrt(M_PI_A**2 - eps_M2))) / (2.0 * eps_M2)

    # Relativistic O(p^3) FV mass shift HB-limit check (mN = 10^6 GeV):
    dmN_hb_A = dmN_HB_Op3(M_PI_A, L_A)
    dmN_rl_heavy = dmN_rel_Op3(M_PI_A, L_A, 1e6)
    dmN_rl_A = dmN_rel_Op3(M_PI_A, L_A, M_N)

    print(f"  O(p^3) D^(3)(0) ratio (dim-reg / 2006.05890 Eq.16): {D3_num/D3_ana:.12f}")
    print(f"  O(p^3) s_D^(3)  ratio (dim-reg / 2006.05890 Eq.18): {sD3_num/sD3_ana:.12f}")
    print(f"  O(p^3) m_N^(3)  ratio (dim-reg / HBChPT)          : {mN3_num/mN3_ana:.12f}")
    print(f"  O(p^3) dT00/dq2 ratio (dim-reg / 2006.05890 Eq.18): {dT00_num/dT00_ana:.12f}")
    print(f"  O(p^4) Im D_c ratios (2104.13954 Eq.13, t=0.25)   : c1={imD_c_ratios['c1']:.12f}, c2={imD_c_ratios['c2']:.12f}, c3={imD_c_ratios['c3']:.12f}")
    print(f"  O(eps^3) s_D^Delta ratio (k4-int / 2312.09675 E16): {sD_Delta_k4/sD_Delta_ana:.12f}")
    print(f"  O(eps^3) dD^Del/dM^2 rat (k4-int / 2312.09675 E14): {dD_Delta_k4/dD_Delta_ana:.10f}")
    print(f"  Relativistic dmN(mN=1e6) / HB dmN                 : {dmN_rl_heavy/dmN_hb_A:.10f}")
    assert abs(D3_num / D3_ana - 1.0) < 1e-11
    assert abs(sD3_num / sD3_ana - 1.0) < 1e-10
    assert abs(mN3_num / mN3_ana - 1.0) < 1e-12
    assert abs(dT00_num / dT00_ana - 1.0) < 1e-11
    for cname, rat in imD_c_ratios.items():
        assert abs(rat - 1.0) < 1e-11
    assert abs(sD_Delta_k4 / sD_Delta_ana - 1.0) < 1e-12
    assert abs(dD_Delta_k4 / dD_Delta_ana - 1.0) < 1e-9
    assert abs(dmN_rl_heavy / dmN_hb_A - 1.0) < 1e-6

    # --------------------------------------------------------------------------
    # 2. EXACT FINITE-VOLUME IDENTITIES (VIRIAL THEOREM, WARD IDENTITY, 3D SUM)
    # --------------------------------------------------------------------------
    print("\n[2] FINITE-VOLUME VIRIAL THEOREM, WARD IDENTITY & 3D MOMENTUM-SUM AUDIT")
    T3_0, T00_3_0 = kernel_Op3([0.0, 0.0, 0.0], M_PI_A, L_A)
    T3_0 *= C3_PREF; T00_3_0 *= C3_PREF
    P_hb_A = P_FV_HB_Op3(M_PI_A, L_A)
    P_rl_A = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_PI_A, l, M_N), L_A)
    P_yao_A = P_FV_from_dmN(lambda l: dmN_c123(M_PI_A, l, C1_YAO, C2_YAO, C3_YAO), L_A)
    P_D_A  = P_FV_from_dmN(lambda l: dmN_Delta(M_PI_A, l), L_A)
    P_df_A = P_FV_from_dmN(lambda l: dmN_c123(M_PI_A, l, C1_DF, C2_DF, C3_DF), L_A)

    T4_0 = compute_FV_c123([0.0, 0.0, 0.0], M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
    TD_0 = compute_FV_Delta([0.0, 0.0, 0.0], M_PI_A, L_A)
    q100 = (2.0 * np.pi / L_A) * np.array([1.0, 0.0, 0.0])
    T3_100 = C3_PREF * kernel_Op3(q100, M_PI_A, L_A)[0]
    T4_100 = compute_FV_c123(q100, M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
    TD_100 = compute_FV_Delta(q100, M_PI_A, L_A)

    print(f"  O(p^3) HB   : T00(0)={T00_3_0*1e3:.6f} vs dmN={dmN_hb_A*1e3:.6f} MeV (diff={abs(T00_3_0-dmN_hb_A):.2e})")
    print(f"  O(p^3) HB   : T11(0)={T3_0[0,0]*1e3:.6f} vs P_FV={P_hb_A*1e3:.6f} MeV (diff={abs(T3_0[0,0]-P_hb_A):.2e})")
    print(f"  O(p^4) c123 : T11(0)={T4_0[0,0]*1e3:.6f} vs P_FV={P_yao_A*1e3:.6f} MeV (rel={abs(T4_0[0,0]-P_yao_A)/P_yao_A:.2e})")
    print(f"  O(eps^3) Del: T11(0)={TD_0[0,0]*1e3:.6f} vs P_FV={P_D_A*1e3:.6f} MeV (rel={abs(TD_0[0,0]-P_D_A)/P_D_A:.2e})")
    print(f"  Ward |q.T(100)|: O(p^3)={np.linalg.norm(T3_100@q100):.2e}, O(p^4)={np.linalg.norm(T4_100@q100):.2e}, Delta={np.linalg.norm(TD_100@q100):.2e}")
    assert abs(T00_3_0 - dmN_hb_A) < 1e-14
    assert abs(T3_0[0, 0] - P_hb_A) < 1e-14
    assert abs(T4_0[0, 0] - P_yao_A) / P_yao_A < 1e-8
    assert abs(TD_0[0, 0] - P_D_A) / P_D_A < 1e-8
    assert np.linalg.norm(T3_100 @ q100) < 1e-16
    assert np.linalg.norm(T4_100 @ q100) < 1e-16
    assert np.linalg.norm(TD_100 @ q100) < 1e-16

    # Independent Pauli-Villars brute-force 3D momentum sum check (N=20, 28, 36 Richardson):
    dk = 2.0 * np.pi / L_A
    M1, M2, M3 = 2.5 * M_PI_A, 3.2 * M_PI_A, 4.0 * M_PI_A
    w1, w2, w3 = np.linalg.solve([[1, 1, 1], [M1**2, M2**2, M3**2], [M1**4, M2**4, M3**4]], [1.0, M_PI_A**2, M_PI_A**4])
    def T_tr_grid(kx, ky, kz, qv, Mv):
        k1_2 = kx**2 + ky**2 + kz**2
        k2x, k2y, k2z = kx - qv[0], ky - qv[1], kz - qv[2]
        k2_2 = k2x**2 + k2y**2 + k2z**2
        k12 = kx * k2x + ky * k2y + kz * k2z
        return -k12 * (k12 + 3.0 * Mv**2) / ((k1_2 + Mv**2) * (k2_2 + Mv**2)) - 2.0 * k1_2 / (k1_2 + Mv**2)

    def T_ij_grid(kx, ky, kz, qv, Mv, i, j):
        ks1 = (kx, ky, kz)
        ks2 = (kx - qv[0], ky - qv[1], kz - qv[2])
        k1_2 = kx**2 + ky**2 + kz**2
        k2_2 = ks2[0]**2 + ks2[1]**2 + ks2[2]**2
        k12  = kx * ks2[0] + ky * ks2[1] + kz * ks2[2]
        num = k12 * (ks1[i] * ks2[j] + ks2[i] * ks1[j] - (1.0 if i == j else 0.0) * (k12 + Mv**2))
        return num / ((k1_2 + Mv**2) * (k2_2 + Mv**2)) - 2.0 * ks1[i] * ks1[j] / (k1_2 + Mv**2)

    Ns = [20, 28, 36]
    A_rich = np.array([[1.0, N**-3, N**-5] for N in Ns])
    for mvec in [(0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)]:
        qv = np.array(mvec, dtype=float) * dk; qm = np.linalg.norm(qv)
        vs = []; vs_split = []
        c11_m = (qv[0]**2 + qv[1]**2 - 2.0 * qv[2]**2) / (4.0 * M_N)
        c3_m  = qv[0] * qv[1] / (4.0 * M_N)
        for N in Ns:
            r1d = np.arange(-N, N + 1) * dk
            kx, ky, kz = np.meshgrid(r1d, r1d, r1d, indexing='ij')
            fg = (T_tr_grid(kx, ky, kz, qv, M_PI_A) - w1 * T_tr_grid(kx, ky, kz, qv, M1)
                  - w2 * T_tr_grid(kx, ky, kz, qv, M2) - w3 * T_tr_grid(kx, ky, kz, qv, M3))
            Sd = float(np.sum(fg)) / L_A**3
            Ii = (inf_vol_Op3_trace(qm, M_PI_A) - w1 * inf_vol_Op3_trace(qm, M1)
                  - w2 * inf_vol_Op3_trace(qm, M2) - w3 * inf_vol_Op3_trace(qm, M3))
            vs.append(C3_PREF * (Sd - Ii))
            if mvec == (1, 1, 0):
                # Infinite-volume part cancels identically in (T11+T22-2T33)/c11 - T12/c3!
                def pv_ij(i, j):
                    g = (T_ij_grid(kx, ky, kz, qv, M_PI_A, i, j) - w1 * T_ij_grid(kx, ky, kz, qv, M1, i, j)
                         - w2 * T_ij_grid(kx, ky, kz, qv, M2, i, j) - w3 * T_ij_grid(kx, ky, kz, qv, M3, i, j))
                    return C3_PREF * float(np.sum(g)) / L_A**3
                vs_split.append((pv_ij(0, 0) + pv_ij(1, 1) - 2.0 * pv_ij(2, 2)) / c11_m - pv_ij(0, 1) / c3_m)
        bf_ext = float(np.linalg.solve(A_rich, vs)[0])
        K_pv = C3_PREF * (kernel_Op3(qv, M_PI_A, L_A)[0] - w1 * kernel_Op3(qv, M1, L_A)[0]
                          - w2 * kernel_Op3(qv, M2, L_A)[0] - w3 * kernel_Op3(qv, M3, L_A)[0])
        p_pv = float(np.trace(K_pv))
        rel = abs(bf_ext - p_pv) / abs(p_pv)
        if mvec == (0, 0, 0):
            print(f"  3D-sum vs Poisson m=(0,0,0): P_FV_PV={bf_ext/3*1e3:+.6f} vs {p_pv/3*1e3:+.6f} MeV (rel={rel:.2e})")
        else:
            print(f"  3D-sum vs Poisson m={str(mvec):7s}: dD_PV={-2*M_N*bf_ext/qm**2:+.6f} vs {-2*M_N*p_pv/qm**2:+.6f} (rel={rel:.2e})")
        assert rel < 1e-4
        if mvec == (1, 1, 0):
            sp_bf = float(np.linalg.solve(A_rich, vs_split)[0])
            sp_po = (K_pv[0, 0] + K_pv[1, 1] - 2.0 * K_pv[2, 2]) / c11_m - K_pv[0, 1] / c3_m
            rel_sp = abs(sp_bf - sp_po) / abs(sp_po)
            print(f"  3D-sum vs Poisson m=(1,1,0) irrep split (t11-t3)_PV: {sp_bf:+.6f} vs {sp_po:+.6f} (rel={rel_sp:.2e})")
            assert rel_sp < 1e-5

    # --------------------------------------------------------------------------
    # 3. ENSEMBLE A SHELLS, IRREP SPLITTING, ETMC FORECAST & PHYSICAL VOLUME SCAN
    # --------------------------------------------------------------------------
    print("\n[3] ENSEMBLE A SHELLS (Delta-less vs Delta-full) & O_h IRREP SPLITTING")
    print(f"  {'shell':>9s} {'Q^2':>7s} | {'DL(Yao)tr':>9s} {'DL(Sie)tr':>9s} {'DF(Sie)tr':>9s} {'Vir(HB+c)':>9s} | {'DL t11':>8s} {'DL t3':>8s} {'DF t11-t3':>9s} | {'dG_E':>8s} {'dA^(3)':>8s}")
    shells = [(1, 0, 0), (1, 1, 0), (1, 1, 1), (2, 0, 0), (2, 1, 0), (2, 1, 1), (2, 2, 0)]
    shell_Q2_list = []
    shell_rat_list = []
    for m in shells:
        q = dk * np.array(m, dtype=float); q2 = float(np.dot(q, q))
        K3, T00_q = kernel_Op3(q, M_PI_A, L_A)
        T3 = C3_PREF * K3
        T4_yao = compute_FV_c123(q, M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
        T4_s   = compute_FV_c123(q, M_PI_A, L_A, C1_SIE, C2_SIE, C3_SIE)
        TD     = compute_FV_Delta(q, M_PI_A, L_A)
        T4_df  = compute_FV_c123(q, M_PI_A, L_A, C1_DF, C2_DF, C3_DF)
        T_dl = T3 + T4_yao; T_ds = T3 + T4_s; T_df = T3 + TD + T4_df

        def proj(T):
            dtr = -2.0 * M_N * np.trace(T) / q2
            c11 = (q[0]**2 + q[1]**2 - 2.0 * q[2]**2) / (4.0 * M_N)
            dt11 = (T[0, 0] + T[1, 1] - 2.0 * T[2, 2]) / c11 if abs(c11) > 1e-10 else float('nan')
            c3 = q[0] * q[1] / (4.0 * M_N)
            dt3 = T[0, 1] / c3 if abs(c3) > 1e-10 else float('nan')
            return dtr, dt11, dt3

        tr_dl, t11_dl, t3_dl = proj(T_dl)
        tr_ds, _, _          = proj(T_ds)
        tr_df, t11_df, t3_df = proj(T_df)
        vir = -4.0 * M_N * (P_hb_A + P_yao_A) / q2
        dGE = (C3_PREF * T00_q - T00_3_0) / M_N
        dD3 = -2.0 * M_N * np.trace(T3) / q2
        dA3 = dGE - (q2 / (4.0 * M_N**2)) * dD3
        shell_Q2_list.append(q2); shell_rat_list.append(tr_dl / vir)
        print(f"  {str(m):>9s} {q2:7.4f} | {tr_dl:+9.4f} {tr_ds:+9.4f} {tr_df:+9.4f} {vir:+9.4f} | {t11_dl:+8.4f} {t3_dl:+8.4f} {t11_df-t3_df:+9.4f} | {dGE:+8.5f} {dA3:+8.5f}")
        if m == (1, 0, 0):
            assert abs(tr_dl - (-0.2482)) < 0.001
            assert abs(tr_df - (-0.2235)) < 0.001
            assert abs(tr_ds - tr_df) / abs(tr_df) < 0.015  # 1% Delta saturation
            assert abs(dGE) < 0.0015 and abs(dA3) < 0.0035
        if m == (1, 1, 0):
            assert abs((t11_dl - t3_dl) - (-0.1487)) < 0.001
            assert abs((t11_df - t3_df) - (-0.1324)) < 0.001

    # Compute high-Q^2 anchor shell (5,0,0) (Q^2 = 2.014 GeV^2) directly for bin interpolation (zero magic numbers):
    q500 = dk * np.array([5.0, 0.0, 0.0]); q500_2 = float(np.dot(q500, q500))
    T500_dl = C3_PREF * kernel_Op3(q500, M_PI_A, L_A)[0] + compute_FV_c123(q500, M_PI_A, L_A, C1_YAO, C2_YAO, C3_YAO)
    rat_500 = (-2.0 * M_N * np.trace(T500_dl) / q500_2) / (-4.0 * M_N * (P_hb_A + P_yao_A) / q500_2)

    print("\n[4] ENSEMBLE FORECASTS (Hackett 2310.08484 & ETMC 2607.20337) & isoQCD VOLUME SCAN")
    ensembles = [
        ("Hackett A (2310.08484)", 0.1690, 48 * 0.091,    0.9389),
        ("ETMC B64  (2607.20337)", 0.1402, 64 * 0.07948,  0.9418),
        ("ETMC C80  (2607.20337)", 0.1367, 80 * 0.06819,  0.9412),
        ("ETMC D96  (2607.20337)", 0.1408, 96 * 0.05685,  0.9464),
        ("ETMC E112 (2607.20337)", 0.1365, 112 * 0.04892, 0.9424),
    ]
    print(f"  {'Ensemble':23s} {'Mpi':>5s} {'L(fm)':>6s} {'MpiL':>5s} {'Qmin2':>7s} | {'dmN(MeV)':>8s} {'PFV_rlc':>7s} {'PFV_DF':>7s} | {'Vir_rlc':>8s} {'Vir_DF':>8s}")
    for name, M_e, Lfm_e, mN_e in ensembles:
        Le = Lfm_e / HBARC; qm2 = (2.0 * np.pi / Le)**2
        dm_tot = dmN_rel_Op3(M_e, Le, mN_e) + dmN_c123(M_e, Le, C1_YAO, C2_YAO, C3_YAO)
        P_hb_e = P_FV_HB_Op3(M_e, Le)
        P_rl_e = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_e, l, mN_e), Le)
        P_yao_e = P_FV_from_dmN(lambda l: dmN_c123(M_e, l, C1_YAO, C2_YAO, C3_YAO), Le)
        P_D_e  = P_FV_from_dmN(lambda l: dmN_Delta(M_e, l), Le)
        P_df_e = P_FV_from_dmN(lambda l: dmN_c123(M_e, l, C1_DF, C2_DF, C3_DF), Le)
        v_rlc = -4.0 * mN_e * (P_rl_e + P_yao_e) / qm2
        v_df  = -4.0 * mN_e * (P_hb_e + P_D_e + P_df_e) / qm2
        print(f"  {name:23s} {M_e*1e3:5.1f} {Lfm_e:6.3f} {M_e*Le:5.2f} {qm2:7.4f} | {dm_tot*1e3:8.2f} {(P_rl_e+P_yao_e)*1e3:7.2f} {(P_hb_e+P_D_e+P_df_e)*1e3:7.2f} | {v_rlc:+8.4f} {v_df:+8.4f}")

    print("\n  Physical isoQCD (m_pi = 135.0 MeV) Volume Scan:")
    print(f"  {'Mpi*L':>6s} {'L(fm)':>6s} {'Qmin2':>7s} {'e^-ML':>8s} | {'PFV(rl+c)':>9s} {'Vir(rl+c)':>9s} {'Vir(DF)':>8s} {'|dD/D|%':>8s}")
    for ML in [3.5, 3.8, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0]:
        Lv = ML / M_PI_ISO; Lfm_v = Lv * HBARC; qm2 = (2.0 * np.pi / Lv)**2
        P_hb_v = P_FV_HB_Op3(M_PI_ISO, Lv)
        P_rl_v = P_FV_from_dmN(lambda l: dmN_rel_Op3(M_PI_ISO, l, M_N), Lv)
        P_yao_v = P_FV_from_dmN(lambda l: dmN_c123(M_PI_ISO, l, C1_YAO, C2_YAO, C3_YAO), Lv)
        P_D_v  = P_FV_from_dmN(lambda l: dmN_Delta(M_PI_ISO, l), Lv)
        P_df_v = P_FV_from_dmN(lambda l: dmN_c123(M_PI_ISO, l, C1_DF, C2_DF, C3_DF), Lv)
        v_rlc = -4.0 * M_N * (P_rl_v + P_yao_v) / qm2
        v_df  = -4.0 * M_N * (P_hb_v + P_D_v + P_df_v) / qm2
        D_ref = -3.4 / (1.0 + qm2 / 0.65**2)**2
        pct = abs(v_rlc / D_ref) * 100.0
        print(f"  {ML:6.2f} {Lfm_v:6.2f} {qm2:7.4f} {math.exp(-ML):8.5f} | {(P_rl_v+P_yao_v)*1e3:9.3f} {v_rlc:+9.4f} {v_df:+8.4f} {pct:7.2f}%")
        if ML == 4.0:
            assert pct > 5.0  # >5% despite e^{-4} = 1.8%
        if ML == 6.0:
            assert pct < 1.05 # crosses 1% threshold near Mpi*L = 6.0

    # --------------------------------------------------------------------------
    # 5. SYNTHETIC t -> 0 EXTRAPOLATION-BIAS BENCHMARK (NOISELESS + 500-TRIAL MC)
    # --------------------------------------------------------------------------
    print("\n[5] SYNTHETIC t -> 0 EXTRAPOLATION-BIAS BENCHMARK (33-point 2310.08484 grid)")
    w_diag = 1.0 / (SD_TOT**2)
    cov_inv = np.diag(w_diag)
    tcut_A = 4.0 * M_PI_A**2
    d2pi_55 = D_2pi_disp(Q2_D, M_PI_A, 0.55); d2pi_55_0 = float(D_2pi_disp([0.0], M_PI_A, 0.55)[0])
    d2pi_65 = D_2pi_disp(Q2_D, M_PI_A, 0.65); d2pi_65_0 = float(D_2pi_disp([0.0], M_PI_A, 0.65)[0])
    d2pi_75 = D_2pi_disp(Q2_D, M_PI_A, 0.75); d2pi_75_0 = float(D_2pi_disp([0.0], M_PI_A, 0.75)[0])

    truths = {
        "Dispersive-Soft (-3.40)": make_dispersive_truth(M_PI_A, -3.40, 0.65, 0.52, 0.35, 1.00, 0.40, 1.60, 0.50),
        "Dispersive-Deep (-4.10)": make_dispersive_truth(M_PI_A, -4.10, 0.65, 0.50, 0.30, 0.95, 0.40, 1.55, 0.50),
        "Dispersive-Mod  (-2.80)": make_dispersive_truth(M_PI_A, -2.80, 0.65, 0.60, 0.35, 1.10, 0.40, 1.70, 0.50),
        "Pure Dipole     (-3.50)": lambda q: -3.50 / (1.0 + np.asarray(q) / 0.65**2)**2,
    }
    print("  Noiseless Bias (Fitted D(0) - True D(0)):")
    print(f"  {'Ground Truth':24s} | {'Dipole':>7s} {'Tripole':>7s} {'z2(4.0)':>7s} {'z2(2.0)':>7s} {'Ch65(4)':>7s} {'Ch65(2)':>7s} {'Ch55(2)':>7s}")
    b_c62_soft = 0.0
    for tname, fn in truths.items():
        yt = fn(Q2_D); dtr = float(fn([0.0])[0])
        b_dip = fit_multipole_gn(Q2_D, yt, w_diag, 2, [-3.4, 0.65])[0] - dtr
        b_tri = fit_multipole_gn(Q2_D, yt, w_diag, 3, [-3.4, 0.95])[0] - dtr
        b_z4  = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 4.0)[0] - dtr
        b_z2  = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0)[0] - dtr
        b_c64 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 4.0, d2pi_65, d2pi_65_0)[0] - dtr
        b_c62 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0, d2pi_65, d2pi_65_0)[0] - dtr
        b_c52 = fit_zexp_gls(Q2_D, yt, cov_inv, tcut_A, 2, 2.0, d2pi_55, d2pi_55_0)[0] - dtr
        print(f"  {tname:24s} | {b_dip:+7.3f} {b_tri:+7.3f} {b_z4:+7.3f} {b_z2:+7.3f} {b_c64:+7.3f} {b_c62:+7.3f} {b_c52:+7.3f}")
        if "Soft" in tname:
            b_c62_soft = b_c62
            assert b_tri > 0.70 and b_z4 > 0.30 and abs(b_c62) < 0.5 * abs(b_z4)

    # 500-trial Noisy Monte Carlo on Dispersive-Soft (-3.40):
    rng = np.random.default_rng(20261227)
    y_soft = truths["Dispersive-Soft (-3.40)"](Q2_D); D0_soft = -3.40
    _, _, w0_z2_4, s_z2_4 = build_zexp_projector(Q2_D, cov_inv, tcut_A, 2, 4.0)
    _, _, w0_z2_2, s_z2_2 = build_zexp_projector(Q2_D, cov_inv, tcut_A, 2, 2.0)
    _, _, w0_z3_2, s_z3_2 = build_zexp_projector(Q2_D, cov_inv, tcut_A, 3, 2.0)
    n_mc = 500
    Y_sim = y_soft[None, :] + rng.normal(0.0, SD_TOT[None, :], size=(n_mc, len(Q2_D)))
    mc_out = {}
    mc_out["Dipole (n=2)"]           = np.array([fit_multipole_gn(Q2_D, Y_sim[i], w_diag, 2, [-3.4, 0.7])[:2] for i in range(n_mc)])
    mc_out["Tripole (n=3)"]          = np.array([fit_multipole_gn(Q2_D, Y_sim[i], w_diag, 3, [-2.7, 1.0])[:2] for i in range(n_mc)])
    mc_out["z(k=2, tmax=4.0) [2310]"] = np.column_stack([Y_sim @ w0_z2_4, np.full(n_mc, s_z2_4)])
    mc_out["z(k=2, tmax=2.0) [opt]"]  = np.column_stack([Y_sim @ w0_z2_2, np.full(n_mc, s_z2_2)])
    mc_out["z(k=3, tmax=2.0)"]        = np.column_stack([Y_sim @ w0_z3_2, np.full(n_mc, s_z3_2)])
    mc_out["ChPT(0.65)+z(k=2, 4.0)"]  = np.column_stack([d2pi_65_0 + (Y_sim - d2pi_65[None, :]) @ w0_z2_4, np.full(n_mc, s_z2_4)])
    mc_out["ChPT(0.65)+z(k=2, 2.0)"]  = np.column_stack([d2pi_65_0 + (Y_sim - d2pi_65[None, :]) @ w0_z2_2, np.full(n_mc, s_z2_2)])
    mc_out["ChPT(0.55)+z(k=2, 2.0)"]  = np.column_stack([d2pi_55_0 + (Y_sim - d2pi_55[None, :]) @ w0_z2_2, np.full(n_mc, s_z2_2)])

    print("\n  500-Trial Noisy Monte Carlo (Dispersive-Soft D0=-3.40, 2310.08484 grid & noise):")
    print(f"  {'Method':25s} {'Mean':>7s} {'Bias':>7s} {'Std':>7s} {'AvgSig':>7s} {'RMSE':>7s} {'Cov68%':>7s}")
    rmses = {}
    for mname, arr in mc_out.items():
        est, sig = arr[:, 0], arr[:, 1]
        b = float(np.mean(est) - D0_soft); sd = float(np.std(est))
        rmse = math.hypot(b, sd); cov = float(np.mean(np.abs(est - D0_soft) <= sig) * 100.0)
        rmses[mname] = rmse
        print(f"  {mname:25s} {np.mean(est):+7.3f} {b:+7.3f} {sd:7.3f} {np.mean(sig):7.3f} {rmse:7.3f} {cov:6.1f}%")
    assert rmses["ChPT(0.65)+z(k=2, 2.0)"] < rmses["z(k=2, tmax=4.0) [2310]"]
    assert rmses["ChPT(0.65)+z(k=2, 2.0)"] < rmses["Dipole (n=2)"]
    assert rmses["ChPT(0.65)+z(k=2, 2.0)"] < rmses["Tripole (n=3)"]

    # --------------------------------------------------------------------------
    # 6. REANALYSIS OF 2310.08484 DATA, SINGLE-IRREP AUDIT, FV & CHIRAL EXTRAPOLATION
    # --------------------------------------------------------------------------
    print("\n[6] UNCLIPPED 33-BIN 2310.08484 REANALYSIS, FV SUBTRACTION & CHIRAL EXTRAPOLATION")
    assert np.max(np.abs(D_TOT - (D_G + D_Q))) < 1e-5
    assert np.max(np.abs(A_TOT - (A_G + A_Q))) < 1e-5

    # Cross-check against 2310.08484 Tables I & III (diagonal vs published full covariance):
    dip_g = fit_multipole_gn(Q2_D, D_G, 1.0 / SD_G**2, 2, [-2.5, 0.55])
    dip_q = fit_multipole_gn(Q2_D, D_Q, 1.0 / SD_Q**2, 2, [-1.3, 0.80])
    z2_raw_4 = fit_zexp_gls(Q2_D, D_TOT, cov_inv, tcut_A, 2, 4.0)
    print(f"  Data consistency max|D_tot-(D_g+D_q)| = {np.max(np.abs(D_TOT-(D_G+D_Q))):.2e}, max|A_tot-(A_g+A_q)| = {np.max(np.abs(A_TOT-(A_G+A_Q))):.2e}")
    print(f"  Cross-check vs 2310.08484 Tab I & III (diag weights):")
    print(f"    D_g dipole: {dip_g[0]:+.2f}({dip_g[1]:.2f}), Lam={dip_g[2]:.3f}({dip_g[3]:.3f}) [pub: -2.57(84), 0.538(65)]")
    print(f"    D_q dipole: {dip_q[0]:+.2f}({dip_q[1]:.2f}), Lam={dip_q[2]:.3f}({dip_q[3]:.3f}) [pub: -1.30(49), 0.81(14)]")
    print(f"    D_tot z(k=2,4.0): {z2_raw_4[0]:+.3f}({z2_raw_4[1]:.3f}) [pub: -3.35(58)]")
    assert abs(z2_raw_4[0] - (-3.35)) < 0.01

    # Single-irrep tau1 vs tau3 audit (from Nuc_both_irreps_splitbins.pdf, Fig. 13 / S9):
    print("\n  Single-irrep <tau1^(3) - tau3^(6)> audit (33 bins, Fig. 13 / S9):")
    for label, mask in [("Q^2 < 0.5 GeV^2", Q2_D < 0.5),
                        ("0.5 <= Q^2 < 1.0", (Q2_D >= 0.5) & (Q2_D < 1.0)),
                        ("Q^2 >= 1.0 GeV^2", Q2_D >= 1.0),
                        ("ALL Q^2", np.ones_like(Q2_D, bool))]:
        for name, a1, s1, a3, s3 in [("D_g", DG_T1, SDG_T1, DG_T3, SDG_T3),
                                     ("D_q", DQ_T1, SDQ_T1, DQ_T3, SDQ_T3),
                                     ("D_tot", DG_T1 + DQ_T1, np.hypot(SDG_T1, SDQ_T1), DG_T3 + DQ_T3, np.hypot(SDG_T3, SDQ_T3))]:
            d = (a1 - a3)[mask]; sd = np.hypot(s1, s3)[mask]; w = 1.0 / sd**2
            mn = float(np.sum(w * d) / np.sum(w)); er = 1.0 / math.sqrt(float(np.sum(w)))
            print(f"    {label:17s} {name:5s}: {mn:+.4f} +/- {er:.4f} ({mn/er:+.2f} sigma)")

    # Bin-by-bin FV subtraction on Ensemble A (midpoint P_FV of DL(rel+Yao) and DF(rel+Sie)):
    P_dl_rl = P_rl_A + P_yao_A
    P_df_rl = P_rl_A + P_D_A + P_df_A
    P_df_hb = P_hb_A + P_D_A + P_df_A
    P_mid   = 0.5 * (P_dl_rl + P_df_rl)
    sQ2_int = np.array([Q2_D[0]] + shell_Q2_list + [q500_2])
    srat_int = np.array([shell_rat_list[0]] + shell_rat_list + [rat_500])
    rat_bins = np.interp(Q2_D, sQ2_int, srat_int)

    dD_fv_mid  = -4.0 * M_N * P_mid   / Q2_D * rat_bins
    dD_fv_dl   = -4.0 * M_N * P_dl_rl / Q2_D * rat_bins
    dD_fv_dfhb = -4.0 * M_N * P_df_hb / Q2_D * rat_bins
    D_fv_mid   = D_TOT - dD_fv_mid
    D_fv_dl    = D_TOT - dD_fv_dl
    D_fv_dfhb  = D_TOT - dD_fv_dfhb

    print(f"\n  Ensemble A FV pressure: DL(rel+Yao)={P_dl_rl*1e3:.3f}, DF(rel+Sie)={P_df_rl*1e3:.3f}, DF(HB)={P_df_hb*1e3:.3f}, Mid={P_mid*1e3:.3f} MeV")
    print(f"  Bin 0 (Q2={Q2_D[0]:.5f}) FV shift: Mid={dD_fv_mid[0]:+.4f} (range [{dD_fv_dl[0]:+.4f}, {dD_fv_dfhb[0]:+.4f}]); shell (5,0,0) tr/vir={rat_500:.4f}")

    # Compare RAW vs FV-corrected across all fitters:
    def report_fits(y, tag):
        r_dip = fit_multipole_gn(Q2_D, y, w_diag, 2, [-3.4, 0.68])
        r_tri = fit_multipole_gn(Q2_D, y, w_diag, 3, [-2.7, 1.00])
        r_z4  = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 4.0)
        r_z2  = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 2.0)
        r_c55 = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 2.0, d2pi_55, d2pi_55_0)
        r_c65 = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 2.0, d2pi_65, d2pi_65_0)
        r_c75 = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 2.0, d2pi_75, d2pi_75_0)
        r_c64 = fit_zexp_gls(Q2_D, y, cov_inv, tcut_A, 2, 4.0, d2pi_65, d2pi_65_0)
        print(f"  [{tag}]")
        print(f"    Dipole (n=2)           : {r_dip[0]:+.3f} +/- {r_dip[1]:.3f} (Lam={r_dip[2]:.3f}, chi2/dof={r_dip[4]:.2f})")
        print(f"    Tripole (n=3)          : {r_tri[0]:+.3f} +/- {r_tri[1]:.3f} (Lam={r_tri[2]:.3f}, chi2/dof={r_tri[4]:.2f})")
        print(f"    z(k=2, tmax=4.0)       : {r_z4[0]:+.3f} +/- {r_z4[1]:.3f} (chi2/dof={r_z4[3]:.2f})")
        print(f"    z(k=2, tmax=2.0)       : {r_z2[0]:+.3f} +/- {r_z2[1]:.3f} (chi2/dof={r_z2[3]:.2f})")
        print(f"    ChPT(0.55)+z(k=2, 2.0) : {r_c55[0]:+.3f} +/- {r_c55[1]:.3f} (chi2/dof={r_c55[3]:.2f})")
        print(f"    ChPT(0.65)+z(k=2, 2.0) : {r_c65[0]:+.3f} +/- {r_c65[1]:.3f} (chi2/dof={r_c65[3]:.2f})")
        print(f"    ChPT(0.75)+z(k=2, 2.0) : {r_c75[0]:+.3f} +/- {r_c75[1]:.3f} (chi2/dof={r_c75[3]:.2f})")
        print(f"    ChPT(0.65)+z(k=2, 4.0) : {r_c64[0]:+.3f} +/- {r_c64[1]:.3f} (chi2/dof={r_c64[3]:.2f})")
        return {'dip': r_dip[0], 'z4': r_z4[0], 'z2': r_z2[0], 'c55': r_c55[0], 'c65': r_c65[0], 'c65_sig': r_c65[1], 'c75': r_c75[0], 'c64': r_c64[0]}

    raw_f = report_fits(D_TOT,    "RAW 2310.08484 (m_pi=169 MeV, L=4.37 fm)")
    fv_f  = report_fits(D_fv_mid, "FV-CORRECTED Mid (m_pi=169 MeV, L->inf)")
    fv_dl_c65   = fit_zexp_gls(Q2_D, D_fv_dl,   cov_inv, tcut_A, 2, 2.0, d2pi_65, d2pi_65_0)[0]
    fv_dfhb_c65 = fit_zexp_gls(Q2_D, D_fv_dfhb, cov_inv, tcut_A, 2, 2.0, d2pi_65, d2pi_65_0)[0]
    dFV_D0 = fv_f['c65'] - raw_f['c65']
    sFV_eft = 0.5 * abs(fv_dl_c65 - fv_dfhb_c65)
    sFV_D0 = math.hypot(sFV_eft, 0.15 * abs(dFV_D0))  # EFT spread + 15% shell-avg/boosted-frame allowance
    print(f"  Propagated FV shift on D(0) [ChPT(0.65)+z(2,2.0)]: {dFV_D0:+.4f} +/- {sFV_D0:.4f} (EFT {sFV_eft:.4f}; DL_rel={fv_dl_c65-raw_f['c65']:+.4f}, DF_HB={fv_dfhb_c65-raw_f['c65']:+.4f})")
    print(f"  Propagated FV shift on D(0) [Dipole / z(2,4.0)]  : Dipole={fv_f['dip']-raw_f['dip']:+.4f}, z(2,4.0)={fv_f['z4']-raw_f['z4']:+.4f}")

    # Correlated covariance & Q^2_max stability on FV-corrected data:
    print("\n  Correlated-covariance & Q^2_max sensitivity (FV-corrected ChPT(0.65)+z(k=2, 2.0)):")
    for rho0 in [0.0, 0.3, 0.5]:
        Cmat = np.outer(SD_TOT, SD_TOT) * (np.eye(len(Q2_D)) + rho0 * (1.0 - np.eye(len(Q2_D))) * np.exp(-np.abs(Q2_D[:, None] - Q2_D[None, :]) / 0.3))
        rc = fit_zexp_gls(Q2_D, D_fv_mid, np.linalg.inv(Cmat), tcut_A, 2, 2.0, d2pi_65, d2pi_65_0)
        print(f"    rho0={rho0:.1f} (ell=0.3 GeV^2): D(0) = {rc[0]:+.3f} +/- {rc[1]:.3f} (chi2/dof={rc[3]:.2f})")
    for qmax in [1.0, 1.5, 2.05]:
        m = Q2_D <= qmax
        rc = fit_zexp_gls(Q2_D[m], D_fv_mid[m], np.diag(w_diag[m]), tcut_A, 2, 2.0, d2pi_65[m], d2pi_65_0)
        print(f"    Q^2_max={qmax:.2f} ({int(m.sum()):2d} bins): D(0) = {rc[0]:+.3f} +/- {rc[1]:.3f} (chi2/dof={rc[3]:.2f})")

    # Order-consistent chiral extrapolation (m_pi: 169 -> 135.0 MeV) from D_inf_169 = fv_f['c65']:
    # NNLO BChPT running nucleon mass at m_pi = 169 MeV (using C1_SIE from 2312.09675 Eq. (20)):
    M_N_169_RUN = M_N - 4.0 * C1_SIE * (M_PI_A**2 - M_PI_ISO**2) - (3.0 * G_A**2 / (32.0 * np.pi * F_PI**2)) * (M_PI_A**3 - M_PI_ISO**3)
    D_inf_169 = fv_f['c65']
    print(f"\n  Order-consistent chiral extrapolation from D(0; 169 MeV, L->inf) = {D_inf_169:+.4f} (running m_N(169)={M_N_169_RUN:.4f} GeV):")
    sh_3    = D0_Op3(M_PI_ISO) - D0_Op3(M_PI_A)
    sh_3D   = (D0_Op3(M_PI_ISO) + D0_Delta_Oeps3(M_PI_ISO)) - (D0_Op3(M_PI_A) + D0_Delta_Oeps3(M_PI_A))
    c8_yao  = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N, C1_YAO, C2_YAO, C3_YAO) - D_inf_169, -20, 5)
    sh_yao  = D0_Op4_dless(M_PI_ISO, c8_yao, M_N, C1_YAO, C2_YAO, C3_YAO) - D_inf_169
    c8_s    = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N, C1_SIE, C2_SIE, C3_SIE) - D_inf_169, -20, 5)
    sh_s    = D0_Op4_dless(M_PI_ISO, c8_s, M_N, C1_SIE, C2_SIE, C3_SIE) - D_inf_169
    c8_df   = optimize.brentq(lambda x: D0_Oeps4_dfull_clean(M_PI_A, x, M_N) - D_inf_169, -20, 5)
    sh_df   = D0_Oeps4_dfull_clean(M_PI_ISO, c8_df, M_N) - D_inf_169
    c8_yaor = optimize.brentq(lambda x: D0_Op4_dless(M_PI_A, x, M_N_169_RUN, C1_YAO, C2_YAO, C3_YAO) - D_inf_169, -20, 5)
    sh_yaor = D0_Op4_dless(M_PI_ISO, c8_yaor, M_N, C1_YAO, C2_YAO, C3_YAO) - D_inf_169
    c8_dfr  = optimize.brentq(lambda x: D0_Oeps4_dfull_clean(M_PI_A, x, M_N_169_RUN) - D_inf_169, -20, 5)
    sh_dfr  = D0_Oeps4_dfull_clean(M_PI_ISO, c8_dfr, M_N) - D_inf_169
    dM2     = M_PI_ISO**2 - M_PI_A**2
    sig_y2  = abs(5.0 * dM2)  # naturalness counterterm |y2| <= 5 GeV^-2

    # Audit full unresummed 2312.09675 Eq. (14) EOMS dD/d(c8D*mN) sign flip at mu = m_N:
    eoms_slope_169 = (D0_2312_full_EOMS(M_PI_A, 1.0) - D0_2312_full_EOMS(M_PI_A, 0.0)) / M_N
    assert eoms_slope_169 < -0.5  # unphysical sign flip from +1 to -0.724 at mu = m_N

    chiral_shifts = [sh_yao, sh_s, sh_df, sh_yaor, sh_dfr]
    dchi_central = 0.5 * (max(chiral_shifts) + min(chiral_shifts))
    s_chi_spread = 0.5 * (max(chiral_shifts) - min(chiral_shifts))
    s_chi_tot    = math.hypot(s_chi_spread, sig_y2)
    print(f"    O(p^3) piN (fixed mN)            : shift = {sh_3:+.4f}")
    print(f"    O(eps^3) piN+piDelta (fixed mN)  : shift = {sh_3D:+.4f}")
    print(f"    O(p^4) DL-Yao (fixed mN)         : c8={c8_yao:+.3f}, shift = {sh_yao:+.4f}")
    print(f"    O(p^4) DL-Sie (fixed mN)         : c8={c8_s:+.3f}, shift = {sh_s:+.4f}")
    print(f"    O(eps^4) DF-clean (fixed mN)     : c8D={c8_df:+.3f}, shift = {sh_df:+.4f}")
    print(f"    O(p^4) DL-Yao (running mN)       : c8={c8_yaor:+.3f}, shift = {sh_yaor:+.4f}")
    print(f"    O(eps^4) DF-clean (running mN)   : c8D={c8_dfr:+.3f}, shift = {sh_dfr:+.4f}")
    print(f"    2312.09675 Eq.(14) EOMS audit    : dD/d(c8D*mN) = {eoms_slope_169:+.4f} (unresummed sign flip at mu=mN)")
    print(f"    Counterterm |y2|<=5 GeV^-2       : +/- {sig_y2:.4f}")
    print(f"    Adopted chiral shift             : {dchi_central:+.4f} +/- {s_chi_tot:.4f} (EFT spread {s_chi_spread:.4f}, y2 {sig_y2:.4f})")

    # 2602.19267 Chiral-Order Mismatch Audit:
    D_2602_tree = -4.6 * 0.938
    D_2602_Op4  = D0_Op4_dless(0.139, -4.6, 0.938, C1_YAO, C2_YAO, C3_YAO)
    D_2602_170  = D0_Op4_dless(0.170, -4.6, 0.904, C1_YAO, C2_YAO, C3_YAO)
    print("\n  Audit of Alharazin & Panteleeva (2602.19267) chiral-order mismatch:")
    print(f"    At 170 MeV (c8=-4.6, mN=0.904): O(p^4) D={D_2602_170:+.4f} vs notebook 0.904*c8+1.0269={0.904*(-4.6)+1.026895:+.4f}")
    print(f"    At 139 MeV (c8=-4.6, mN=0.938): Eq.(19) tree c8*mN={D_2602_tree:+.4f} vs consistent O(p^4)={D_2602_Op4:+.4f} (omitted loop={D_2602_Op4-D_2602_tree:+.4f})")
    assert abs((D_2602_Op4 - D_2602_tree) - 0.931) < 0.02

    # --------------------------------------------------------------------------
    # 7. TRACE-ANOMALY RADIUS SUM RULE & FINAL ERROR BUDGET
    # --------------------------------------------------------------------------
    print("\n[7] TRACE-ANOMALY RADIUS SUM RULE & FINAL ITEMIZED RESULT")
    # Propagate r_A directly from 2310.08484 Table III separate dipoles and cross-check vs diagonal single-dipole fit:
    ag, sag, lg, slg = 0.501, 0.027, 1.262, 0.018
    aq, saq, lq, slq = 0.510, 0.025, 1.477, 0.044
    def rA_sep(a1, l1, a2, l2):
        return math.sqrt((12.0 * a1 / l1**2 + 12.0 * a2 / l2**2) / (a1 + a2)) * HBARC
    rA_tab3_fm = rA_sep(ag, lg, aq, lq)
    eps_r = 1e-6
    srA_tab3_fm = math.sqrt(
        ((rA_sep(ag + eps_r, lg, aq, lq) - rA_tab3_fm) / eps_r * sag)**2 +
        ((rA_sep(ag, lg + eps_r, aq, lq) - rA_tab3_fm) / eps_r * slg)**2 +
        ((rA_sep(ag, lg, aq + eps_r, lq) - rA_tab3_fm) / eps_r * saq)**2 +
        ((rA_sep(ag, lg, aq, lq + eps_r) - rA_tab3_fm) / eps_r * slq)**2
    )
    dipA = fit_multipole_gn(Q2_A, A_TOT, 1.0 / SA_TOT**2, 2, [1.0, 1.37])
    srA_dip_fm = (math.sqrt(12.0) / dipA[2] * HBARC) * (dipA[3] / dipA[2])
    srA_fm = max(srA_tab3_fm, srA_dip_fm)  # conservative envelope over uncorrelated Table III & single-dipole fit

    D_phys = D_inf_169 + dchi_central
    s_stat = fv_f['c65_sig']
    # t -> 0 extrapolation systematic = max(half-spread over FV-corrected ansatze, noiseless dispersive benchmark bias):
    ansatz_vals = [fv_f['dip'], fv_f['z2'], fv_f['c55'], fv_f['c65'], fv_f['c75']]
    s_ansatz_spread = 0.5 * (max(ansatz_vals) - min(ansatz_vals))
    s_ansatz = max(s_ansatz_spread, abs(b_c62_soft))
    s_quant  = math.sqrt(s_stat**2 + s_ansatz**2 + sFV_D0**2 + s_chi_tot**2)

    rT_imp_fm = math.sqrt((rA_tab3_fm / HBARC)**2 - (9.0 / (2.0 * M_N**2)) * D_phys) * HBARC
    srT_imp_fm = (HBARC**2 / (2.0 * rT_imp_fm)) * math.hypot(
        2.0 * (rA_tab3_fm / HBARC) * (srA_fm / HBARC),
        (9.0 / (2.0 * M_N**2)) * s_quant
    )
    D_from_Cao    = (2.0 * M_N**2 / 9.0) * ((rA_tab3_fm / HBARC)**2 - (0.97 / HBARC)**2)
    sD_from_Cao   = (2.0 * M_N**2 / 9.0) * math.hypot(2.0 * rA_tab3_fm * srA_fm / HBARC**2, 2.0 * 0.97 * 0.03 / HBARC**2)
    D_from_chiQCD = (2.0 * M_N**2 / 9.0) * ((rA_tab3_fm / HBARC)**2 - (0.89 / HBARC)**2)
    sD_from_chiQCD = (2.0 * M_N**2 / 9.0) * math.hypot(2.0 * rA_tab3_fm * srA_fm / HBARC**2, 2.0 * 0.89 * math.hypot(0.10, 0.07) / HBARC**2)

    print(f"  2310.08484 r_A (Tab III dipoles)        : {rA_tab3_fm:.4f} +/- {srA_fm:.4f} fm (Tab III uncorr: {srA_tab3_fm:.4f}, diag dip: {srA_dip_fm:.4f})")
    print(f"  t->0 syst components                    : ansatz half-spread={s_ansatz_spread:.4f}, disp-truth bias={abs(b_c62_soft):.4f} -> adopted={s_ansatz:.4f}")
    print(f"  Sum rule + Cao 2411.13398 (0.97(3) fm)  : implied D(0) = {D_from_Cao:+.2f} +/- {sD_from_Cao:.2f}")
    print(f"  Sum rule + chiQCD 2401.05496 (0.89(12)) : implied D(0) = {D_from_chiQCD:+.2f} +/- {sD_from_chiQCD:.2f}")
    print(f"  FINAL FV + CHIRAL EXTRAPOLATED D(0) [m_pi=135.0 MeV, L->inf, fixed a=0.091 fm]:")
    print(f"    D(0) = {D_phys:+.3f} +/- {s_stat:.3f} (stat) +/- {s_ansatz:.3f} (t->0) +/- {sFV_D0:.3f} (FV) +/- {s_chi_tot:.3f} (chiral)")
    print(f"         = {D_phys:+.2f} +/- {s_quant:.2f} (combined quantified; continuum a->0 & matched Z remain open)")
    print(f"    Implied scalar-trace radius r_Theta   : {rT_imp_fm:.3f} +/- {srT_imp_fm:.3f} fm (Cao 2411.13398: 0.97 +/- 0.03 fm)")

    assert -3.70 < D_phys < -3.50
    assert abs(D_phys - (-3.38)) < 1.0 * math.hypot(s_quant, 0.35)  # compatible with dispersive 2411.13398 within 1 sigma
    assert abs(rT_imp_fm - 0.97) < 1.0 * math.hypot(srT_imp_fm, 0.03)

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")

if __name__ == "__main__":
    main()
