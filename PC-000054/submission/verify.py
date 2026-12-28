#!/usr/bin/env python3
"""
Independent verification script for Physics Commons PC-000054 (PC-54):
"Launching, collimation, and matter content of astrophysical relativistic jets"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (zero network, self-contained).
Independently recomputes every theorem, identity, limiting case, convergence
check, conservation law, sensitivity matrix, and published-catalog statistic
reported in SOLUTION.md.
"""

from fractions import Fraction
import os
import sys
import time
import numpy as np
from scipy import integrate, optimize, special

T0 = time.perf_counter()

# ==============================================================================
# CODATA 2018 / IAU 2015 FUNDAMENTAL CONSTANTS (CGS)
# ==============================================================================
C_LIGHT = 2.99792458e10         # cm s^-1
M_E = 9.1093837015e-28          # g
M_P = 1.67262192369e-24         # g
SIGMA_T = 6.6524587321e-25      # cm^2
H_PLANCK = 6.62607015e-27       # erg s
EV_ERG = 1.602176634e-12        # erg eV^-1
G_GRAV = 6.67430e-8             # cm^3 g^-1 s^-2
M_SUN = 1.98847e33              # g
MEC2 = M_E * C_LIGHT**2         # erg
MPC2 = M_P * C_LIGHT**2         # erg
NU_LYA = 10.2 * EV_ERG / H_PLANCK
EPS_LYA = 10.2 * EV_ERG / MEC2
U_BLR = 1.0 / (12.0 * np.pi)    # erg cm^-3 (Ghisellini & Tavecchio 2009, 2010; G14)

# Precompute Gauss-Legendre nodes/weights once
_V_GL48, _W_V48 = np.polynomial.legendre.leggauss(48)
_T48, _WT48 = 0.5 * (_V_GL48 + 1.0), 0.5 * _W_V48
_V_GL64, _W_V64 = np.polynomial.legendre.leggauss(64)
_T64, _WT64 = 0.5 * (_V_GL64 + 1.0), 0.5 * _W_V64
_V_GL128, _W_V128 = np.polynomial.legendre.leggauss(128)
_V128, _WV128 = 0.5 * (_V_GL128 + 1.0), 0.5 * _W_V128
_V_GL256, _W_V256 = np.polynomial.legendre.leggauss(256)
_T256, _WT256 = 0.5 * (_V_GL256 + 1.0), 0.5 * _W_V256

# Exact rational Taylor coefficients of psi_KN(x) = eta_p(x)/(1+x) = sum_{m=0}^{27} a_m x^m
# derived directly from the Klein-Nishina cross-section integral (rel_err < 5e-16 for x < 0.12)
def _build_psi_kn_taylor(order=28):
    def _binom(n, k):
        r = Fraction(1)
        for i in range(k):
            r = r * (n - i) / (i + 1)
        return r
    a = []
    for m in range(order):
        t1 = Fraction(2**(m + 2), m + 2)
        t2 = Fraction(2**(m + 3), m + 3)
        t3 = Fraction(2**(m + 4), m + 4)
        a.append(Fraction(3, 8) * ((-1)**m) * (
            (m + 1 + _binom(m + 3, 3)) * t1 + _binom(m + 2, 2) * (-2 * t2 + t3)
        ))
    return np.array([float(v) for v in a], dtype=float)


_PSI_KN_TAYLOR = _build_psi_kn_taylor(28)


# ==============================================================================
# EMBEDDED PUBLISHED DATASET: Ghisellini et al. (2014), Nature 515, 376
# arXiv:1411.5368 Extended Data Table 1 (Cols 1-10: Name, z, log Prad, log Pe,
# log PB, log Pp, Gamma, theta_v, log Ld_fit, log Ld_line).
# Rows 1-191: FSRQs; Rows 192-217: broad-line BL Lacs.
# ==============================================================================
G14_RAW_TABLE = """0004 --4736   0.880  44.64  43.98  44.93  45.79  14.00   2.00  45.32  45.11
0011  +0057   1.493  45.50  44.80  44.87  47.27  13.00   3.00  45.56  45.60
0015  +1700   1.709  45.58  44.16  45.66  46.45  12.00   3.00  46.35  46.26
0017 --0512   0.226  43.98  44.04  43.87  46.49  12.00   3.00  44.65  45.30
0023  +4456   2.023  45.85  44.88  45.16  46.75  15.00   3.00  45.43  45.28
0024  +0349   0.545  43.94  43.17  44.38  44.76  13.00   3.00  44.78  44.79
0042  +2320   1.426  45.74  44.96  45.01  47.20  13.00   3.00  45.62  45.62
0043  +3426   0.966  45.05  44.05  44.31  45.72  14.00   3.00  45.00  45.02
0044 --8422   1.032  45.48  44.72  45.27  47.00  14.00   3.00  45.88  45.88
0048  +2235   1.161  45.46  44.53  44.56  46.70  13.00   3.00  45.26  45.26
0050 --0452   0.922  44.89  44.39  44.74  46.57  11.00   3.00  45.32  45.35
0058  +3311   1.369  45.15  44.43  44.48  46.48  13.00   3.00  45.18  45.21
0102  +4214   0.874  45.25  44.45  45.09  46.63  12.00   3.00  45.78  45.83
0102  +5824   0.644  45.03  44.40  45.26  46.66  11.00   3.00  45.65  45.66
0104 --2416   1.747  45.63  44.59  45.39  46.51  11.00   3.00  45.91  45.94
0157 --4614   2.287  45.99  44.71  45.08  46.62  14.00   3.00  45.78  45.73
0203  +3041   0.955  45.08  44.66  43.79  46.49  13.00   3.00  44.48  44.40
0217 --0820   0.607  44.34  43.98  43.78  45.98  13.00   3.00  44.20  44.06
0226  +0937   2.605  45.59  44.03  45.93  46.12  12.00   3.00  46.62  46.53
0237  +2848   1.206  45.70  44.69  45.68  47.00  13.00   3.00  46.26  46.38
0245  +2405   2.243  46.29  44.95  45.63  47.40  14.00   3.00  46.32  46.33
0246 --4651   1.385  46.06  44.94  46.08  47.08  12.00   3.00  46.38  46.42
0252 --2219   1.419  45.92  44.90  45.20  47.16  12.00   3.00  45.50  45.72
0253  +5102   1.732  46.06  44.66  45.33  46.78  14.00   3.00  46.02  45.99
0257 --1212   1.391  45.27  44.15  45.66  46.32  11.00   3.00  46.35  46.13
0303 --6211   1.348  45.77  44.57  46.26  46.87  11.00   3.00  46.48  46.64
0309 --6058   1.479  46.06  44.83  45.48  46.80  13.00   3.00  45.88  45.88
0315 --1031   1.565  45.44  44.62  44.93  46.89  13.00   3.00  45.62  45.67
0325  +2224   2.066  46.32  45.06  46.09  47.24  12.00   3.00  46.78  46.79
0325 --5629   0.862  44.58  43.92  44.94  46.23  10.00   3.00  45.62  45.60
0407  +0742   1.133  45.31  44.56  45.38  46.83  12.00   3.00  45.78  45.51
0413 --5332   1.024  45.25  44.66  44.49  46.66  12.00   3.00  45.18  45.14
0422 --0643   0.242  43.73  43.83  44.10  46.27  12.00   3.00  44.49  44.42
0430 --2507   0.516  43.77  43.15  43.56  44.76  11.00   3.00  43.95  43.81
0433  +3237   2.011  45.35  44.22  45.37  46.88  13.00   3.00  46.56  46.58
0438 --1251   1.285  45.09  44.35  45.11  46.27  11.00   3.00  45.80  45.78
0442 --0017   0.845  45.71  44.59  45.09  46.45  13.00   3.00  45.78  45.81
0448  +1127   1.370  45.87  44.55  45.39  46.96  16.00   3.00  46.38  46.71
0449  +1121   2.153  45.90  45.16  45.24  46.71  13.00   2.50  45.86  45.92
0456 --3136   0.865  44.84  44.20  44.79  46.34  13.00   3.00  45.48  45.26
0507 --6104   1.089  45.22  44.82  45.14  47.11  12.00   3.00  45.83  45.86
0509  +1011   0.621  44.66  43.88  44.64  45.52  12.00   3.00  45.26  45.35
0516 --6207   1.300  45.52  44.34  45.04  46.03  12.00   3.00  45.73  45.74
0526 --4830   1.300  45.45  44.54  45.09  46.69  14.00   3.00  45.78  45.87
0532  +0732   1.254  46.02  44.95  45.26  46.94  14.00   3.00  45.95  45.86
0533  +4822   1.160  45.68  44.32  46.08  46.38  13.00   3.00  46.30  46.26
0533 --8324   0.784  44.66  44.06  44.04  46.02  12.00   3.00  44.73  44.73
0541 --0541   0.838  45.32  44.51  45.33  46.87  13.00   3.00  46.02  46.06
0601 --7036   2.409  46.28  45.27  45.06  46.32  14.00   3.00  45.78  45.69
0607 --0834   0.870  45.32  44.45  45.54  46.79  12.00   3.00  46.23  46.33
0608 --1520   1.094  45.42  44.54  44.86  46.75  14.00   3.00  45.56  45.51
0609 --0615   2.219  46.60  44.87  45.82  47.26  16.00   3.00  46.52  46.53
0625 --5438   2.051  46.58  44.50  45.57  47.30  15.00   3.00  46.56  46.21
0645  +6024   0.832  45.00  44.18  45.63  46.54  12.00   3.00  46.02  46.09
0654  +5042   1.253  45.37  44.22  45.18  45.98  12.00   3.00  44.98  44.97
0654  +4514   0.928  45.43  44.62  44.67  46.35  12.00   3.00  45.26  45.25
0713  +1935   0.540  44.39  43.59  44.38  45.09  12.00   2.40  44.78  44.93
0721  +0406   0.665  45.23  43.96  45.87  46.07  13.00   4.00  46.26  46.33
0723  +2859   0.966  44.74  43.66  45.38  45.53  12.00   3.00  45.77  45.75
0725  +1425   1.038  45.80  44.60  45.26  46.93  14.00   3.00  45.95  45.95
0746  +2549   2.979  47.35  46.00  45.78  48.40  16.00   3.00  46.48  46.31
0805  +6144   3.033  47.18  45.85  45.83  48.16  15.00   3.00  46.52  46.56
0825  +5555   1.418  46.02  44.90  45.66  47.33  14.00   3.00  46.35  46.32
0830  +2410   0.942  45.82  44.80  45.96  47.01  12.00   3.00  46.35  45.97
0840  +1312   0.680  44.83  44.39  45.04  46.86  12.00   3.00  45.73  45.75
0847 --2337   0.059  43.67  43.22  43.24  44.98   5.00  10.00  43.18  43.32
0856  +2111   2.098  45.73  44.12  45.63  46.24  15.00   3.00  46.42  47.11
0909  +0121   1.026  45.96  44.76  46.01  47.25  13.00   3.00  46.53  46.47
0910  +2248   2.661  46.37  45.04  45.48  47.19  16.00   3.00  46.18  46.21
0912  +4126   2.563  45.99  44.66  46.05  46.89  11.00   3.00  46.35  46.36
0920  +4441   2.189  46.64  45.30  46.41  47.81  12.00   3.00  46.71  46.70
0921  +6215   1.453  45.72  44.65  45.71  46.71  12.00   3.00  46.01  46.05
0923  +2815   0.744  44.92  44.14  44.79  45.91  13.00   3.00  45.48  45.63
0923  +4125   1.732  45.47  44.51  44.18  45.98  13.00   3.00  44.88  44.75
0926  +1451   0.632  44.61  43.97  43.09  45.30  14.00   3.00  43.78  43.75
0937  +5008   0.276  43.64  43.96  43.58  46.18  11.00   3.00  43.78  43.99
0941  +2778   1.305  45.02  43.98  45.02  45.83  12.00   3.00  45.71  45.72
0946  +1017   1.006  45.20  44.05  44.98  46.05  12.00   3.00  45.67  45.74
0948  +0022   0.585  45.01  44.66  44.79  47.22  15.00   3.00  45.35  45.03
0949  +1752   0.693  44.92  44.33  44.55  46.53  14.00   3.00  45.25  45.25
0956  +2515   0.708  44.96  44.32  45.23  46.60  10.00   3.00  45.88  45.93
0957  +5522   0.899  45.87  44.76  44.87  46.84  11.00   4.00  45.65  45.59
1001  +2911   0.558  44.57  44.73  43.86  46.46  16.00   3.00  43.95  44.06
1012  +2439   1.800  45.77  44.28  44.81  46.24  11.00   3.00  46.13  45.56
1016  +0513   1.714  45.88  44.61  45.26  46.53  12.00   3.00  45.65  45.55
1018  +3542   1.228  46.46  44.92  45.66  47.29  15.00   3.00  46.35  46.34
1022  +3931   0.604  44.49  43.57  45.19  45.46  11.00   3.00  45.88  45.89
1032  +6051   1.064  45.03  44.14  44.69  46.39  14.00   3.00  45.38  45.35
1033  +4116   1.117  45.45  44.39  45.26  46.13  14.00   3.00  45.78  45.92
1033  +6051   1.401  46.04  45.11  45.09  47.31  15.00   3.00  45.71  45.66
1037  +2823   1.066  45.47  44.34  45.34  46.28  12.00   3.00  46.03  45.95
1043  +2408   0.559  44.17  43.88  43.72  46.06   9.00   3.00  44.68  44.65
1058  +0133   0.888  45.61  44.68  45.20  46.54  14.00   3.00  45.48  45.51
1106  +2812   0.843  44.90  44.87  44.76  46.50  11.00   3.00  45.20  46.26
1112  +3446   1.956  45.89  44.60  45.59  46.52  10.00   3.00  46.28  46.13
1120  +0704   1.336  45.01  44.59  44.26  46.16  12.00   3.00  44.95  45.47
1124  +2336   1.549  45.45  44.48  45.25  46.35  13.00   3.00  45.83  46.05
1133  +0040   1.633  45.75  44.42  45.18  46.46  14.00   3.00  45.88  45.64
1146  +3958   1.088  45.57  44.53  45.63  46.54  12.00   3.00  46.07  46.06
1152 --0841   2.367  45.98  44.88  46.05  47.28  13.00   3.00  46.28  46.25
1154  +6022   1.120  45.59  44.52  45.26  46.53  13.00   3.00  45.95  45.97
1155 --8101   1.395  45.74  44.71  44.78  46.65  14.00   3.00  45.48  45.55
1159  +2914   0.725  45.45  44.52  44.87  46.33  12.00   3.00  45.56  45.65
1208  +5441   1.344  45.88  44.81  44.93  46.74  14.00   3.00  45.62  45.53
1209  +1810   0.845  44.80  43.91  44.99  45.83  12.00   3.00  45.68  45.47
1222  +0413   0.966  45.94  45.11  45.78  47.34  12.00   3.00  46.18  45.97
1224  +2122   0.434  45.49  44.18  45.39  46.26  13.00   3.00  46.08  46.16
1224  +5001   1.065  45.74  44.44  45.86  46.66  14.00   3.00  46.56  45.85
1226  +4340   2.001  46.41  44.65  45.42  47.09  16.00   3.00  46.41  46.14
1228  +4858   1.722  45.61  44.43  45.07  46.19  12.00   3.00  45.65  45.68
1239  +0443   1.761  46.81  45.48  45.14  47.58  15.00   3.00  45.83  45.83
1257  +3229   0.806  45.04  44.38  45.40  46.71  13.00   3.00  45.62  45.28
1303 --4621   1.664  45.32  44.57  44.39  46.69  13.00   3.00  45.18  45.21
1310  +3220   0.997  45.53  44.62  45.27  46.86  11.00   3.00  45.95  45.92
1317  +3425   1.055  44.86  44.14  45.81  46.52  11.00   3.00  46.03  46.09
1321  +2216   0.943  45.03  44.30  45.16  45.58  13.00   3.00  45.38  45.99
1327  +2210   1.403  45.97  45.02  45.41  47.29  13.00   3.00  46.02  45.96
1332 --1256   1.492  46.14  44.57  45.56  46.92  15.00   3.00  46.26  46.26
1333  +5057   1.362  45.53  44.37  44.69  46.09  15.00   3.00  45.38  45.36
1343  +5754   0.933  45.13  44.14  45.09  46.40  12.00   4.00  45.78  45.65
1344 --1723   2.506  46.19  44.84  45.64  45.94  17.00   2.40  46.03  46.02
1345  +4452   2.534  46.60  45.24  45.62  47.28  14.00   3.00  46.02  46.12
1347 --3750   1.300  45.34  44.69  45.04  47.00  12.00   3.00  45.73  45.67
1350  +3034   0.712  44.83  44.33  44.79  46.53  12.00   3.00  45.54  45.28
1357  +7643   1.585  45.57  44.84  44.48  46.84  15.00   3.00  45.18  45.20
1359  +5544   1.014  45.30  44.53  44.44  46.20  13.00   3.00  45.13  44.99
1423 --7829   0.788  44.59  43.96  44.56  46.45  12.00   3.00  45.26  45.29
1436  +2321   1.548  45.39  44.40  45.77  46.36  11.00   3.00  46.17  45.66
1438  +3710   2.399  46.68  45.74  45.48  47.34  17.00   3.00  46.18  46.36
1439  +3712   1.027  45.45  44.07  45.88  46.36  14.00   3.00  46.57  46.16
1441 -1523    2.642  46.55  45.54  45.50  47.90  12.00   3.00  46.19  46.20
1443  +2501   0.939  44.64  44.12  45.03  46.72  10.00   3.00  45.26  45.28
1504  +1029   1.839  47.27  45.31  45.66  47.28  18.00   2.00  46.18  46.17
1505  +0326   0.409  44.49  43.95  44.14  45.94  14.00   3.00  44.83  44.72
1514  +4450   0.570  44.30  44.10  44.07  46.32  11.00   3.00  44.30  44.33
1522  +3144   1.484  45.90  44.72  44.96  47.03  12.00   3.00  45.65  45.90
1539  +2744   2.191  45.66  44.32  45.26  46.04  12.00   3.00  45.65  45.63
1549  +0237   0.414  44.59  43.92  45.09  46.12  11.00   3.00  45.78  45.83
1550  +0527   1.417  45.59  44.78  45.53  47.07  12.00   3.00  46.08  46.08
1553  +1256   1.308  45.58  43.91  46.09  45.97  12.00   3.00  46.78  46.18
1608  +1029   1.232  45.63  44.77  45.86  47.17  12.00   3.00  46.26  46.07
1613  +3412   1.400  45.29  44.41  46.43  46.96  10.00   3.00  46.73  46.46
1616  +4632   0.950  45.21  44.29  44.78  46.49  14.00   3.00  45.48  45.42
1617 --5848   1.422  46.40  44.88  46.39  47.36  15.00   3.00  47.02  47.00
1624 --0649   3.037  45.96  44.53  45.86  47.01  14.00   3.00  46.56  46.35
1628 --6152   2.578  46.11  45.05  45.63  47.33  12.00   3.00  46.02  46.03
1635  +3808   1.813  47.69  45.58  46.56  48.04  14.00   3.00  46.78  46.66
1636  +4715   0.823  45.73  44.70  44.86  47.01  15.00   3.00  45.56  45.49
1637  +4717   0.735  45.26  44.38  44.86  46.09  12.00   3.00  45.26  45.58
1639  +4705   0.860  45.53  44.21  45.26  46.33  14.00   3.00  45.95  45.97
1642  +3940   0.593  45.67  44.83  45.73  46.90  11.00   3.50  45.95  46.01
1703 --6212   1.747  46.37  45.06  46.03  47.22  12.00   3.00  46.72  46.31
1709  +4318   1.027  45.53  44.64  44.63  46.32  15.00   3.00  45.18  45.03
1734  +3857   0.975  45.40  44.27  44.91  46.00  13.00   3.00  45.30  45.01
1736  +0631   2.387  46.45  45.16  45.39  47.32  15.00   3.00  46.08  46.21
1802 --3940   1.319  46.24  44.78  45.66  46.78  12.00   3.00  46.18  46.11
1803  +0341   1.420  45.90  44.92  44.39  46.53  15.00   3.00  45.08  45.01
1818  +0903   0.354  44.11  43.43  44.19  45.01  12.00   3.00  44.88  44.93
1830  +0619   0.745  45.22  44.16  45.96  46.66  13.00   3.00  46.35  46.45
1848  +3219   0.800  45.27  44.61  45.26  46.89  13.00   3.00  45.65  45.58
1903 --6749   0.254  43.84  44.00  44.10  46.36  11.00   3.00  44.35  44.42
1916 --7946   0.204  44.14  43.53  43.95  45.20  13.00   3.00  44.73  44.90
1928 --0456   0.587  45.45  44.36  44.71  46.40  15.00   3.00  45.62  45.62
1954 --1123   0.683  44.80  44.04  43.90  45.46  11.00   3.00  44.48  44.37
1955  +1358   0.743  45.20  44.59  45.26  46.82  11.00   3.00  45.65  45.73
1959 --4246   2.178  46.03  44.61  45.86  46.62  12.00   3.00  46.16  46.13
2017  +0603   1.743  46.06  44.46  46.12  46.84  15.00   3.00  47.20  47.42
2025 --2845   0.884  45.73  44.86  44.36  46.67  13.00   3.00  45.05  45.01
2031  +1219   1.213  45.20  44.86  44.48  45.93  18.00   2.30  44.88  44.76
2035  +1056   0.601  44.94  44.30  44.78  46.37  12.00   3.00  45.18  45.11
2110  +0809   1.580  45.21  44.19  45.65  46.43  13.00   3.00  46.05  46.08
2118  +0013   0.463  44.24  43.23  44.17  45.26  12.00   4.00  44.78  44.93
2121  +1901   2.180  45.98  44.74  45.09  46.97  13.00   3.00  45.78  45.26
2135 --5006   2.181  46.42  45.12  45.43  47.29  16.00   3.00  46.12  46.36
2139 --6732   2.009  46.56  45.46  45.18  47.79  15.00   3.00  45.88  45.77
2145 --3357   1.361  44.99  44.40  44.77  46.15  13.00   2.00  45.35  45.17
2157  +3127   1.448  45.73  44.69  45.38  46.62  13.00   2.40  45.73  45.74
2202 --8338   1.865  45.86  45.10  45.88  47.55  14.00   3.00  46.18  46.18
2212  +2355   1.125  44.93  44.26  45.09  46.94  13.00   3.00  45.78  45.78
2219  +1806   1.071  44.70  43.76  44.48  45.83  14.00   3.00  45.18  45.07
2229 --0832   1.560  46.32  45.05  45.83  47.17  13.00   3.00  46.48  46.45
2236  +2828   0.790  45.22  44.17  45.58  46.12  11.00   3.00  45.38  45.37
2237 --3921   0.297  45.06  44.62  44.26  46.87  13.00   6.00  44.78  44.87
2240  +4057   1.171  45.41  44.67  44.98  46.81  14.00   2.50  45.38  45.31
2315 --5018   0.808  44.66  44.38  44.80  45.76  13.00   3.00  44.65  44.62
2321  +3204   1.489  45.54  44.50  45.21  46.36  12.00   3.00  45.73  45.71
2327  +0940   1.841  46.42  45.32  45.79  47.76  12.00   3.00  46.48  46.20
2331 --2148   0.563  44.83  44.20  44.04  45.89  12.00   3.00  44.88  44.82
2334  +0736   0.401  44.28  43.60  45.12  45.85  12.00   3.00  45.73  45.76
2345 --1555   0.621  45.03  44.15  44.80  45.88  12.00   3.00  45.32  45.30
2357  +0448   1.248  45.69  44.97  44.74  47.16  15.00   3.00  45.43  46.02
0013  +1907   0.477  43.76  43.51  43.92  45.12  11.00   3.00  43.78  43.70
0203  +3042   0.761  44.71  43.85  45.87  46.19  11.00   3.00  45.73  45.75
0334 --4008   1.357  45.74  45.25  44.93  46.83  17.00   2.50  44.86  44.83
0434 --2014   0.928  44.57  43.85  44.32  45.68  11.00   3.00  44.18  44.15
0438 --4521   2.017  45.66  44.72  45.03  46.77  11.00   3.00  45.26  45.24
0516 --6207   1.300  45.65  44.57  45.25  46.70  11.00   3.00  45.48  45.43
0629 --2001   1.724  45.85  44.71  45.33  46.55  11.00   3.00  45.13  45.05
0831  +0429   0.174  43.77  43.68  43.14  44.68  10.00   3.00  43.65  43.62
1117  +2013   0.138  43.30  42.28  44.58  43.10  18.00   2.50  42.95  42.83
1125 --3559   0.284  43.50  43.02  44.29  44.27  15.00   3.00  44.43  44.34
1203  +6030   0.065  42.65  42.02  44.45  43.46  15.00   3.00  43.00  43.00
1221  +2814   0.103  43.36  43.32  43.05  43.78  10.00   3.00  43.08  43.11
1221  +3010   0.184  43.77  43.02  43.28  43.23  10.00   3.00  43.08  43.05
1420  +5422   0.153  44.00  43.89  43.33  44.60  10.00   4.00  43.26  43.20
1534  +3720   0.144  43.38  42.99  43.42  43.12  11.00   5.00  42.78  42.72
1540  +1438   0.606  44.30  44.23  44.46  45.97  10.00   3.00  44.56  44.57
1755 --6423   1.255  45.22  44.64  45.25  46.83  10.00   3.00  45.18  45.16
1824  +5651   0.664  45.18  44.58  44.91  46.67  10.00   3.00  44.91  44.91
2015  +3709   0.859  46.13  45.17  45.13  47.37  12.00   3.00  45.65  45.18
2152  +1735   0.874  44.67  44.10  44.79  44.90  10.00   3.00  45.18  45.15
2206 --0029   1.053  44.72  44.51  44.61  46.24  11.00   3.00  44.83  44.80
2206  +6500   1.121  46.01  44.74  45.64  47.24  15.00   3.00  46.62  46.67
2236  +2828   0.790  45.15  44.58  45.32  46.16  10.50   3.00  45.62  45.64
2247 --0002   0.949  44.69  44.30  44.61  45.45  11.00   3.00  45.13  45.10
2315 --5018   0.811  44.65  44.00  44.68  45.68  12.00   3.00  44.68  44.62
2353 --3034   0.737  44.35  43.56  44.56  45.20  10.00   3.00  44.68  44.63"""


def load_g14_dataset():
    """Parse embedded G14 217-blazar dataset (191 FSRQs + 26 BL Lacs)."""
    rows = []
    for line in G14_RAW_TABLE.strip().splitlines():
        parts = line.split()
        # Last 9 tokens are numeric columns 2-10
        vals = [float(x) for x in parts[-9:]]
        name = " ".join(parts[:-9])
        rows.append((name, vals))
    assert len(rows) == 217, f"Expected 217 G14 blazars, got {len(rows)}"
    return rows[:191], rows[191:]


# ==============================================================================
# THEOREM 1: EXACT COVARIANT QED KLEIN-NISHINA COMPTON-ROCKET 4-FORCE
# ==============================================================================
def psi_kn_quad(x):
    """Direct adaptive quadrature of raw QED Klein-Nishina energy-loss/recoil kernel
    psi_KN(x) = eta_p(x) - eta_E(x) = eta_p(x)/(1+x) = int (dsigma/(sigma_T dmu)) (1-mu)/(1+x(1-mu)) dmu."""
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x1 = np.atleast_1d(x)
    out = np.empty_like(x1)
    for i, xi in enumerate(x1):
        def integ(mu):
            x1_x = 1.0 / (1.0 + xi * (1.0 - mu))
            dsig = (3.0 / 8.0) * x1_x**2 * (x1_x + 1.0 / x1_x - 1.0 + mu**2)
            # Raw difference of momentum transfer (1 - (x1/x)*mu) and rest-frame recoil energy (1 - x1/x)
            return dsig * ((1.0 - x1_x * mu) - (1.0 - x1_x))
        pts = [1.0 - 1.0 / xi] if xi > 1.0 else None
        out[i], _ = integrate.quad(integ, -1.0, 1.0, points=pts, epsabs=1e-14, epsrel=1e-13, limit=200)
    return float(out[0]) if scalar else out


def psi_kn_closed(x):
    """Exact closed-form QED energy-loss/recoil kernel psi_KN(x) = eta_p(x)/(1+x)."""
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x1 = np.atleast_1d(x)
    out = np.empty_like(x1)
    small = x1 < 0.12
    if np.any(small):
        xs = x1[small]
        val = np.zeros_like(xs)
        for a_m in _PSI_KN_TAYLOR[::-1]:
            val = val * xs + a_m
        out[small] = val
    large = ~small
    if np.any(large):
        xl = x1[large]
        w = 1.0 + 2.0 * xl
        P = 2.0 * xl * (-10.0 * xl**4 + 51.0 * xl**3 + 93.0 * xl**2 + 51.0 * xl + 9.0)
        out[large] = (3.0 / 8.0) * (1.0 / xl**4) * (
            (xl**2 - 2.0 * xl - 3.0) * np.log(w) + P / (3.0 * w**3)
        )
    return float(out[0]) if scalar else out


def eta_p_closed(x):
    """Exact closed-form QED rest-frame momentum-transfer function eta_p(x) = (1+x)*psi_KN(x)."""
    return (1.0 + np.asarray(x, dtype=float)) * psi_kn_closed(x)


def f_universal(b_arr, n_gl=128):
    """
    Universal QED-KN suppression functions of b = 4 * Gamma * gamma * eps_0:
      f_cool(b)    = 9  * int_0^1 u^2 ln(1/u) psi_KN(b u) du
      f_rock(b)    = 18 * int_0^1 u^2 [2(1-u) - ln(1/u)] psi_KN(b u) du
      f_obs_1G(b)  = 3 * int_0^1 u^2 psi_KN((b/2) u) du   [= f_KN_Moderski(b),  theta_v = 1/Gamma]
      f_obs_0d(b)  = 3 * int_0^1 u^2 psi_KN(b u) du       [= f_KN_Moderski(2b), theta_v = 0 deg]
    Smooth log-stretched substitution u = (exp(t*ln(1+b)) - 1)/b resolves both u ~ 1/b and u ~ 1
    uniformly to < 1e-12 accuracy for all b in [0, 1e6].
    """
    b_arr = np.asarray(b_arr, dtype=float)
    scalar = (b_arr.ndim == 0)
    b1 = np.atleast_1d(b_arr)
    if n_gl == 128:
        t, wt = _V128[None, :], _WV128[None, :]
    elif n_gl == 64:
        t, wt = _T64[None, :], _WT64[None, :]
    elif n_gl == 48:
        t, wt = _T48[None, :], _WT48[None, :]
    elif n_gl == 256:
        t, wt = _T256[None, :], _WT256[None, :]
    else:
        glx, glw = np.polynomial.legendre.leggauss(n_gl)
        t = (0.5 * (glx + 1.0))[None, :]
        wt = (0.5 * glw)[None, :]
    # For b < 1e-3 use u = t^2; for b >= 1e-3 use u = expm1(t * ln(1+b)) / b
    fc = np.empty_like(b1)
    fr = np.empty_like(b1)
    fo_1G = np.empty_like(b1)
    fo_0d = np.empty_like(b1)
    small = b1 < 1e-3
    if np.any(small):
        bs = b1[small]
        u = t**2
        jac = 2.0 * t
        x = bs[:, None] * u
        p = psi_kn_closed(x.ravel()).reshape(x.shape)
        ph = psi_kn_closed((0.5 * x).ravel()).reshape(x.shape)
        ln_inv = -np.log(u)
        fc[small] = np.sum(wt * jac * 9.0 * (u**2) * ln_inv * p, axis=-1)
        fr[small] = np.sum(wt * jac * 18.0 * (u**2) * (2.0 * (1.0 - u) - ln_inv) * p, axis=-1)
        fo_1G[small] = np.sum(wt * jac * 3.0 * (u**2) * ph, axis=-1)
        fo_0d[small] = np.sum(wt * jac * 3.0 * (u**2) * p, axis=-1)
    large = ~small
    if np.any(large):
        bl = b1[large]
        L = np.log1p(bl)[:, None]
        u = np.expm1(t * L) / bl[:, None]
        jac = (L / bl[:, None]) * (1.0 + bl[:, None] * u)
        x = bl[:, None] * u
        p = psi_kn_closed(x.ravel()).reshape(x.shape)
        ph = psi_kn_closed((0.5 * x).ravel()).reshape(x.shape)
        ln_inv = -np.log(u)
        fc[large] = np.sum(wt * jac * 9.0 * (u**2) * ln_inv * p, axis=-1)
        fr[large] = np.sum(wt * jac * 18.0 * (u**2) * (2.0 * (1.0 - u) - ln_inv) * p, axis=-1)
        fo_1G[large] = np.sum(wt * jac * 3.0 * (u**2) * ph, axis=-1)
        fo_0d[large] = np.sum(wt * jac * 3.0 * (u**2) * p, axis=-1)
    if scalar:
        return float(fc[0]), float(fr[0]), float(fo_1G[0]), float(fo_0d[0])
    return fc, fr, fo_1G, fo_0d


def direct_3d_covariant_kn(Gamma, gamma, eps0, n_mu=48):
    """
    Independent 3D covariant integration of the exact QED Klein-Nishina 4-force
    density (G'^0, G'^z) in units of (n_e sigma_T c U_ext, n_e sigma_T U_ext)
    for isotropic lab radiation and isotropic comoving electrons.
    """
    beta = np.sqrt(1.0 - 1.0 / Gamma**2)
    beta_p = np.sqrt(1.0 - 1.0 / gamma**2)
    mu0, w0 = np.polynomial.legendre.leggauss(n_mu)   # lab photon angle
    mup, wp = np.polynomial.legendre.leggauss(n_mu)   # comoving electron angle
    phi, wphi = np.polynomial.legendre.leggauss(32)   # azimuth in [0, pi]
    phi = 0.5 * np.pi * (phi + 1.0)
    wphi = 0.5 * wphi  # normalized so int_0^pi dphi/pi = 1

    # Comoving photon frequency/angle from lab isotropic beam:
    # eps' = Gamma * eps0 * (1 - beta * mu0), mu'_ph = (mu0 - beta) / (1 - beta * mu0)
    D0 = 1.0 - beta * mu0
    muph_p = (mu0 - beta) / D0
    sin_ph = np.sqrt(np.maximum(0.0, 1.0 - muph_p**2))
    sin_e = np.sqrt(np.maximum(0.0, 1.0 - mup**2))

    # 3D grid: (mu0, mup, phi)
    cos_psi = (
        muph_p[:, None, None] * mup[None, :, None]
        + sin_ph[:, None, None] * sin_e[None, :, None] * np.cos(phi[None, None, :])
    )
    # Invariant flux factor & electron-rest-frame photon energy x:
    # k'.u' = eps' * gamma * (1 - beta_p * cos_psi)
    # Exact covariant 4-force on single electron from photon beam of energy density dU':
    #   dG'^mu = -sigma_T dU' * (1 - beta_p cos_psi) * eta_p(x) * [gamma^2 (1 - beta_p cos_psi) v'^mu - k'^mu/eps' ...]
    # Exact formula from covariant momentum transfer in rest frame boosted back to comoving frame:
    #   In rest frame (e_hat along incoming photon):
    #     dp^0_rest/dtau = -(sigma_T/c) * (c dU_rest) * [eta_p(x) - eta_E(x)]?
    #   WAIT: use exact rest-frame energy-loss + momentum-transfer!
    #   In rest frame of electron: dP^mu_rest/dtau = sigma_T * (dU_rest/c) * [eta_0(x), eta_p(x) n_rest]
    #   Wait: dp^0_rest/dtau = (dE_e_rest/dtau)/c = sigma_T (dU_rest/c) * int (dsigma/sigma_T) * (1 - x1/x)
    #   and   dp^i_rest/dtau = sigma_T (dU_rest/c) * int (dsigma/sigma_T) * (1 - (x1/x) mu_sc) * n_rest^i.
    #   Note: in rest frame, 4-force on electron is f_rest^0 = (E_rec / x) * sigma_T dU_rest/c,
    #   where exact rest-frame energy transfer eta_E(x) = int (dsigma/sigma_T) * (1 - 1/y) = eta_p(x) * x / (1+x)!!
    #   CHECK THAT IDENTITY: since 1 - (x1/x)*mu = ((1+x)/x)*(1 - 1/y),
    #     eta_E(x) = [x / (1+x)] * eta_p(x)  IDENTICALLY FOR ALL x!!
    #   WAIT A SECOND! That makes boosting f_rest^mu back to comoving frame EXACT in 2 lines!
    #   For any 4-velocity u'^mu = (gamma, gamma beta_p e_p) and incoming photon unit 4-vector kappa'^mu = (1, n_ph)
    #   with inv = u'.kappa' = gamma*(1 - beta_p cos_psi):
    #     n_rest^mu (spatial unit vector of photon in rest frame, orthogonal to u') = kappa'^mu / inv - u'^mu.
    #   Therefore exact covariant 4-force per unit dU' (with dU_rest = inv^2 dU'):
    #     f'^mu = sigma_T dU' * inv^2 * [ eta_E(x) * u'^mu + eta_p(x) * (kappa'^mu / inv - u'^mu) ]
    #           = sigma_T dU' * eta_p(x) * [ inv * kappa'^mu - (inv^2 / (1 + x)) * u'^mu ] !!
    #   CHECK THOMSON LIMIT (x -> 0, eta_p -> 1):
    #     f'^0 = sigma_T dU' * [ inv - inv^2 * gamma ] -> for gamma >> 1: -sigma_T dU' gamma^3 (1-beta_p cos_psi)^2
    #     Wait: dE_e/dt' = (1/gamma) f'^0 c = sigma_T c dU' * [ (1-beta_p cos_psi) - gamma^2 (1-beta_p cos_psi)^2 ]
    #     Average over isotropic e- -> -(4/3) sigma_T c dU' (gamma^2 - 1)!! EXACT!!
    inv = gamma * (1.0 - beta_p * cos_psi)
    x = Gamma * eps0 * D0[:, None, None] * inv
    ep = eta_p_closed(x.ravel()).reshape(x.shape)

    # Comoving radiation energy density weight per lab angle mu0:
    # dU' = (1/2) w0 * Gamma^2 * (1 - beta * mu0)^2 * U_ext
    # Wait: int_{-1}^1 (1/2) Gamma^2 (1 - beta mu0)^2 dmu0 = Gamma^2 (1 + beta^2/3) = (4/3) Gamma^2 - 1/3! EXACT!
    dU_w = 0.5 * w0[:, None, None] * (Gamma**2) * (D0[:, None, None]**2)
    # Rate per comoving time dt' = gamma dtau -> divide f'^mu by gamma!
    # Note: 4-force density G'^mu = n_e * < f'^mu / gamma > (since dP^mu / dt' = f'^mu / gamma)
    # Wait: check sign! G'^mu is force ON PLASMA = (dP^mu_plasma / dt' dV')!
    f0_over_g = ep * (inv - (inv**2 / (1.0 + x)) * gamma) / gamma
    fz_over_g = ep * (inv * muph_p[:, None, None] - (inv**2 / (1.0 + x)) * (gamma * beta_p * mup[None, :, None])) / gamma

    w_tot = dU_w * (0.5 * wp[None, :, None]) * wphi[None, None, :]
    Gp0 = float(np.sum(w_tot * f0_over_g))
    Gpz = float(np.sum(w_tot * fz_over_g))
    return Gp0, Gpz


def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — EXACT COVARIANT QED-KN COMPTON-ROCKET 4-FORCE")
    print("=" * 78)

    # 1a. Verify closed-form psi_KN(x) = eta_p(x)/(1+x) vs adaptive QED quadrature & Moderski+05 Eq. (5)
    xs_chk = np.array([1e-4, 1e-3, 0.01, 0.05, 0.12, 0.2, 1.0, 5.0, 50.0, 1e3, 1e4])
    ps_c = psi_kn_closed(xs_chk)
    ps_q = psi_kn_quad(xs_chk)
    max_rel = float(np.max(np.abs(ps_c - ps_q) / ps_q))
    print(f"[1a] psi_KN(x) closed-form vs adaptive QED quadrature (x in [1e-4, 1e4]): max rel_err = {max_rel:.2e}")
    assert max_rel < 1e-11

    def f_moderski05(b):
        return (9.0 / b**3) * (
            (0.5 * b + 6.0 + 6.0 / b) * np.log1p(b)
            - ((11.0 / 12.0) * b**3 + 6.0 * b**2 + 9.0 * b + 4.0) / (1.0 + b)**2
            - 2.0 + 2.0 * special.spence(1.0 + b)
        )
    mod_errs = [abs(f_universal(bm)[2] - f_moderski05(bm)) / f_moderski05(bm) for bm in [0.1, 0.5, 1.0, 2.0, 10.0, 100.0]]
    print(f"     Exact match 3*Phi_KN(b/2) == f_KN_Moderski05(b) (b in [0.1, 100]): max rel_err = {max(mod_errs):.2e}")
    assert max(mod_errs) < 1e-9

    # 1b. Verify exact algebraic monotonicity polynomials proving 0 < f_rock(b) < f_cool(b) < 1
    #     (i) CM-frame polynomial P_CM(x, r) for -dF/dx > 0 -> eta_p'(x) < 0 -> psi_KN'(x) < 0
    rs = np.linspace(0.0, 1.0, 2001)
    c0 = 4*rs*(2*rs - 1)**2 + 4*(rs - 1)**2 + 2
    c1 = 8 + 4*rs*(30*(rs - 7.0/15.0)**2 + 37.0/15.0)
    c2 = 4 + 4*rs*(74*(rs - 47.0/148.0)**2 + 2527.0/296.0)
    c3 = 8*rs*(7 - 24*rs + 55*rs**2 - 2*rs**3)
    c4 = 16*rs*((1 - rs)**2 + 12*rs**2 + 2*rs**3)
    c5 = 32*rs**2*(1 + rs**2)
    assert c0.min() > 2.0 and c1.min() >= 8.0 and c2.min() >= 4.0 and c3.min() >= 0.0 and c4.min() >= 0.0 and c5.min() >= 0.0
    #     (ii) Rest-frame polynomial P_RF(x, t) for d/dx[I(x,t)] > 0 -> (x eta_p)' > 0 -> (x^2 psi_KN)' > 0
    ts = np.linspace(0.0, 2.0, 2001)
    q01 = ((ts - 1)**2 + 1)
    q2 = ts*(2 - ts)*(2*(ts - 0.25)**2 + 7.0/8.0)
    q3 = ts**2*(2 - ts)*(ts + 1)
    assert q01.min() >= 1.0 and q2.min() >= 0.0 and q3.min() >= 0.0
    #     (iii) Unique root u0 of K1(u) = u^2 [3 ln(1/u) - 4(1-u)]
    u0 = optimize.brentq(lambda u: -3.0*np.log(u) - 4.0*(1.0 - u), 0.1, 0.75)
    print(f"[1b] Algebraic monotonicity proofs verified: psi_KN' < 0 & (x^2 psi_KN)' > 0 globally, K1 root u0 = {u0:.6f}")

    # 1c. Verify exact Thomson 4-force & exact 3D covariant KN vs 1D universal functions
    G_t, g_t = 40.0, 1000.0
    b_t = np.sqrt(1.0 - 1.0 / G_t**2)
    Gp0_T, Gpz_T = direct_3d_covariant_kn(G_t, g_t, 0.0)
    ex_Gp0_T = -(4.0/3.0) * (4.0/3.0 * G_t**2 - 1.0/3.0) * (g_t**2 - 1.0)
    ex_Gpz_T = -(4.0/3.0) * G_t**2 * b_t * ((2.0/3.0) * g_t**2 + 1.0/3.0)
    err_T0 = abs(Gp0_T - ex_Gp0_T) / abs(ex_Gp0_T)
    err_Tz = abs(Gpz_T - ex_Gpz_T) / abs(ex_Gpz_T)
    print(f"[1c] Exact 3D Thomson check (G=40, g=1000): G'0 rel_err={err_T0:.2e}, G'z rel_err={err_Tz:.2e}, G'z/G'0={Gpz_T/Gp0_T:.6f} (exact 1/2)")
    assert err_T0 < 1e-11 and err_Tz < 1e-11

    max_3d_err = 0.0
    for b_val in [0.1, 0.5, 1.0, 4.0, 20.0]:
        eps_val = b_val / (4.0 * G_t * g_t)
        Gp0_3d, Gpz_3d = direct_3d_covariant_kn(G_t, g_t, eps_val, n_mu=64)
        fc_3d = Gp0_3d / ex_Gp0_T
        fr_3d = Gpz_3d / ex_Gpz_T
        fc_1d, fr_1d, _, _ = f_universal(b_val)
        max_3d_err = max(max_3d_err, abs(fc_3d - fc_1d) / fc_1d, abs(fr_3d - fr_1d) / fr_1d)
    print(f"     3D covariant QED-KN vs 1D universal (G=40, g=1000, b in [0.1,20]): max rel_err = {max_3d_err:.2e} (O(1/G^2) ~ {1/G_t**2:.2e})")
    assert max_3d_err < 1e-3

    # 1d. Quadrature convergence (128 vs 256 nodes vs transformed adaptive quad up to b=1e6)
    max_qconv = 0.0
    for bt in [0.1, 1.0, 10.0, 100.0, 1e4, 1e6]:
        fc128, fr128, _, _ = f_universal(bt, n_gl=128)
        fc256, fr256, _, _ = f_universal(bt, n_gl=256)
        L = np.log1p(bt)
        def _fc_t(tv):
            u = np.expm1(tv * L) / bt
            jac = (L / bt) * (1.0 + bt * u)
            return jac * 9.0 * u**2 * (-np.log(u)) * psi_kn_closed(bt * u)
        def _fr_t(tv):
            u = np.expm1(tv * L) / bt
            jac = (L / bt) * (1.0 + bt * u)
            return jac * 18.0 * u**2 * (2.0 * (1.0 - u) + np.log(u)) * psi_kn_closed(bt * u)
        fc_q, _ = integrate.quad(_fc_t, 0.0, 1.0, epsrel=1e-13, limit=200)
        fr_q, _ = integrate.quad(_fr_t, 0.0, 1.0, epsrel=1e-13, limit=200)
        max_qconv = max(max_qconv, abs(fc128 - fc_q)/fc_q, abs(fr128 - fr_q)/fr_q, abs(fc256 - fc_q)/fc_q)
    print(f"[1d] Quadrature convergence (128/256 GL vs adaptive quad, b <= 1e6): max rel_err = {max_qconv:.2e}")
    assert max_qconv < 1e-9

    # 1e. Exact small-b slopes, large-b asymptotics, & critical reversal b_crit (A_KN = 1/3)
    bt = 1e-5
    fc_s, fr_s, _, _ = f_universal(bt)
    slope_c = (fc_s - 1.0) / bt
    slope_r = (fr_s - 1.0) / bt
    slope_rat = (fr_s / fc_s - 1.0) / bt
    print(f"[1e] Small-b Taylor slopes: f_cool'={slope_c:.6f} (-189/80=-2.362500), f_rock'={slope_r:.6f} (-567/200=-2.835000), (fr/fc)'={slope_rat:.6f} (-189/400=-0.472500)")
    assert abs(slope_c + 189.0/80.0) < 3e-4 and abs(slope_r + 567.0/200.0) < 3e-4 and abs(slope_rat + 189.0/400.0) < 3e-4

    fc_inf, fr_inf, _, _ = f_universal(1e6, n_gl=256)
    fc_as = (27.0 / (8.0 * 1e12)) * (np.log(2e6) - 17.0 / 6.0)
    fr_as = 27.0 / (8.0 * 1e12)
    print(f"     Large-b asymptotics (b=1e6): fc/fc_asym={fc_inf/fc_as:.6f}, fr/fr_asym={fr_inf/fr_as:.6f}, A_KN={0.5*fr_inf/fc_inf:.6f} (asym {0.5/(np.log(2e6)-17/6):.6f})")
    assert abs(fc_inf / fc_as - 1.0) < 2e-4 and abs(fr_inf / fr_as - 1.0) < 1e-3

    b_crit = optimize.brentq(lambda b: 0.5*f_universal(b)[1]/f_universal(b)[0] - 1.0/3.0, 1.0, 10.0, xtol=1e-12)
    print(f"     Critical KN reversal threshold (A_KN = 1/3): b_crit = {b_crit:.6f} (Gamma*gamma_crit = {b_crit/(4*EPS_LYA):.1f} for Ly-alpha)")

    # 1f. Print canonical table & verify global strict inequality 0 < A_KN(b) < 1/2
    print("\n  Table 1 — Exact Universal QED-KN Functions:")
    print(f"  {'b':>10s} | {'f_cool(b)':>12s} | {'f_rock(b)':>12s} | {'A_KN(b)':>9s} | {'3Phi(b/2)':>12s} | {'3Phi(b)':>12s}")
    for bv in [0.01, 0.1, 0.5, 1.0, 2.0, b_crit, 10.0, 100.0, 1e4, 1e6]:
        fc, fr, f1g, f0d = f_universal(bv, n_gl=256)
        akn = 0.5 * fr / fc
        assert 0.0 < akn < 0.5 and 0.0 < fr < fc < 1.0
        print(f"  {bv:10.2f} | {fc:12.6e} | {fr:12.6e} | {akn:9.6f} | {f1g:12.6e} | {f0d:12.6e}")


# ==============================================================================
# THEOREM 2: EXACT RELATIVISTIC LIGHT-CONE CONSERVATION LAW & BIFURCATION
# ==============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — LIGHT-CONE CONSERVATION & KAPPA_S* BIFURCATION")
    print("=" * 78)

    # 2a. Exact cold-drag vs hot-rocket crossover gamma_* = sqrt(5/2)
    G_chk = 20.0
    b_chk = np.sqrt(1.0 - 1.0 / G_chk**2)
    def lc_thomson(g):
        # Exact (G^0 - G^z) = Gamma(1-beta) * (G'^0 - G'^z) in Thomson
        Gp0 = -(4.0 / 3.0) * (4.0 / 3.0 * G_chk**2 - 1.0 / 3.0) * (g**2 - 1.0)
        Gpz = -(4.0 / 3.0) * G_chk**2 * b_chk * ((2.0 / 3.0) * g**2 + 1.0 / 3.0)
        return G_chk * (1.0 - b_chk) * (Gp0 - Gpz)

    # Wait: check exact G^0 - G^z in Thomson for arbitrary Gamma:
    # G^0 = Gamma(Gp0 + b Gpz), G^z = Gamma(Gpz + b Gp0) => G^0 - G^z = Gamma(1-b)*(Gp0 - Gpz)
    # Wait: Gp0 - Gpz = -(4/3)*G^2*[ (4/3)(g^2-1) - (2/3)b g^2 - (1/3)b ] + (4/9)(g^2-1)
    # Wait: at beta -> 1, (4/3 - 2/3) g^2 + (-4/3 - 1/3) = (2/3) g^2 - 5/3 = (2/3)*(g^2 - 5/2)!!
    g_star_num = optimize.brentq(lc_thomson, 1.0, 5.0)
    g_star_ex = np.sqrt(2.5)
    # Check asymptotic convergence as Gamma -> inf
    G_big = 1000.0
    b_big = np.sqrt(1.0 - 1.0 / G_big**2)
    g_star_big = optimize.brentq(
        lambda g: -(4.0/3.0)*(4.0/3.0*G_big**2 - 1.0/3.0)*(g**2-1.0) + (4.0/3.0)*G_big**2*b_big*((2.0/3.0)*g**2+1.0/3.0),
        1.0, 5.0
    )
    print(f"[2a] Cold-drag/hot-rocket crossover: gamma_*(G=20)={g_star_num:.6f}, gamma_*(G=1000)={g_star_big:.8f}, exact sqrt(5/2)={g_star_ex:.8f}")
    assert abs(g_star_big - g_star_ex) < 1e-5

    # 2b. Exact cancellation-free analytical Jacobian verification of Theorem 2
    #     Conservation in (E, D = E - Pi) variables where 1 - beta = 1 / [Gamma^2 (1 + beta)]!
    M_p, M_e, g_e, P_s = 1000.0, 1.0, 200.0, 3000.0
    print("[2b] Analytical Jacobian convergence of Theorem 2 (rel_err scales as O(1/Gamma^2)):")
    for ks in [1.0, 4.0 / 3.0, 5.0 / 3.0, 2.0]:
        errs = []
        for G in [10.0, 50.0, 200.0, 1000.0]:
            b = np.sqrt(1.0 - 1.0 / G**2)
            omb = 1.0 / (G**2 * (1.0 + b))  # exact 1 - beta without cancellation
            fc, fr, _, _ = f_universal(4.0 * G * g_e * EPS_LYA)
            A_KN = 0.5 * fr / fc
            Gp0 = -(16.0 / 9.0) * G**2 * g_e**2 * fc
            Gpz = -(8.0 / 9.0) * G**2 * b * g_e**2 * fr
            # RHS in (E, D = E - Pi):
            # G^0_flux = (1/b)*(Gp0 + b Gpz)
            # D_flux   = (G^0 - G^z)_flux = (1/b)*(1-b)*(Gp0 - Gpz)
            RHS_E = (Gp0 + b * Gpz) / b
            RHS_D = omb * (Gp0 - Gpz) / b
            dPrad = -RHS_E

            # Exact E(G, P_s) = G*(M_p + (4/3)M_e g) + P_s
            # Exact D(G, P_s) = E - Pi = G*(1-b)*(M_p + (4/3)M_e g) - (1/(3 G b))*M_e g + [ (1-b) - (ks-1)/(ks G^2 b) ] * P_s
            M_tot = M_p + (4.0 / 3.0) * M_e * g_e
            dE_dG = M_tot
            dE_dPs = 1.0
            # Exact derivatives w.r.t. G:
            # d/dG [ G*(1-b) ] = d/dG [ 1/(G*(1+b)) ] = -1 / (G^2 * b * (1+b))? Check:
            # d(G - G b)/dG = 1 - (b + G / (G^3 b)) = 1 - 1/b * (b^2 + 1/G^2) = 1 - 1/b = -(1-b)/b = -omb / b!
            d_Gomb_dG = -omb / b
            # d/dG [ -1/(3 G b) ] = +(G^2 b^2 + 1)/(3 G^4 b^3)? Wait: d(G b)/dG = 1/b => d(1/(G b))/dG = -1/(G^2 b^3)
            d_m1over3Gb_dG = 1.0 / (3.0 * G**2 * b**3)
            # d/dG [ (1-b) - (ks-1)/(ks G^2 b) ]:
            #   d(1-b)/dG = -1/(G^3 b)
            #   d(1/(G^2 b))/dG = -(2 G b + G^2/(G^3 b))/(G^4 b^2) = -(2 b^2 + 1/G^2)/(G^3 b^3) = -(1 + b^2)/(G^3 b^3)
            d_facPs_dG = -1.0 / (G**3 * b) + ((ks - 1.0) / ks) * (1.0 + b**2) / (G**3 * b**3)
            dD_dG = d_Gomb_dG * M_tot + d_m1over3Gb_dG * M_e * g_e + d_facPs_dG * P_s
            dD_dPs = omb - (ks - 1.0) / (ks * G**2 * b)

            det = dE_dG * dD_dPs - dE_dPs * dD_dG
            dG_exact = (RHS_E * dD_dPs - dE_dPs * RHS_D) / det
            # Theorem 2 analytical leading-order formula:
            M_eff = M_p + ((4.0 - ks) / 3.0) * M_e * g_e + (2.0 - ks) * P_s / G
            dG_thm = ((ks - 1.0 - A_KN) / (1.0 + A_KN)) * dPrad / M_eff
            rel_err = abs(dG_exact - dG_thm) / abs(dG_exact)
            assert np.sign(dG_exact) == np.sign(ks - 1.0 - A_KN), f"Sign mismatch at ks={ks}, G={G}"
            errs.append((G, A_KN, dG_exact, dG_thm, rel_err))
        assert errs[-1][4] < 1e-5, f"Theorem 2 error too large at G=1000: {errs[-1][4]}"
        signs = "/".join("A" if e[2] > 0 else "D" for e in errs)
        print(f"     ks={ks:6.4f}: signs(10/50/200/1000)={signs} | rel_err(G=10)={errs[0][4]:.2e}, (G=50)={errs[1][4]:.2e}, (G=200)={errs[2][4]:.2e}, (G=1000)={errs[3][4]:.2e}")

    # 2c. Verify Drenkhahn-Spruit limit (A_eff=0, ks=2 -> 50% kinetic efficiency) & QED-KN bracket
    #     From Theorem 2 at ks=2, M_eff = M_p + (2/3) M_e g (P_s inertia drops out!),
    #     dP_kin/dz = M_eff dG/dz = ((1 - A_eff)/(1 + A_eff)) dP_rad/dz,
    #     so dP_kin / (-dP_s) = dP_kin / (dP_kin + dP_rad) = (1 - A_eff) / 2!
    for A_eff, expected in [(0.0, 0.5), (1.0 / 3.0, 1.0 / 3.0), (0.5, 0.25)]:
        eta_kin = ((1.0 - A_eff) / (1.0 + A_eff)) / (1.0 + (1.0 - A_eff) / (1.0 + A_eff))
        assert abs(eta_kin - expected) < 1e-15
    print("[2c] Toroidal (ks=2) dissipative acceleration efficiency (1 - A_eff)/2 verified: 25.0% (Thomson EC) -> 33.3% (b=b_crit) -> 50.0% (deep KN / DS02)")

    # 2d. Verify Dermer (1995) steady-jet vs moving-blob EC beaming ratio = 5/8 = 0.625
    G_b = 30.0
    b_b = np.sqrt(1.0 - 1.0 / G_b**2)
    I_steady, _ = integrate.quad(lambda mp: (3.0 / 8.0) * (1.0 + mp)**2 * G_b**2 * (1.0 + b_b * mp), -1.0, 1.0)
    I_blob, _ = integrate.quad(lambda mp: (3.0 / 8.0) * (1.0 + mp)**2 * (G_b * (1.0 + b_b * mp))**2, -1.0, 1.0)
    rat_ec = I_steady / I_blob
    print(f"[2d] EC radiative power ratio P_rad,steady / P_rad,blob (G=30): {rat_ec:.6f} (exact 5/8 = 0.625000)")
    assert abs(rat_ec - 0.625) < 5e-4

    # 2e. Verify ideal frozen-in toroidal MHD non-dissipating fast-magnetosonic factor (1 - sigma_B/(Gamma^2 beta^2))
    #     For frozen-in flux (B' Gamma beta = const), P_B = C / beta, Pi_B c = C (1 + beta^2)/(2 beta^2),
    #     so D_B = P_B - Pi_B c = -C (1-beta)^2/(2 beta^2). Exact dD_B/dG = +C(1-beta)/(G^3 beta^4) = +(sigma_B/(G^2 beta^2)) * ((1-beta)/beta * M).
    G_m, M_m, sig_B = 20.0, 100.0, 10.0
    b_m = np.sqrt(1.0 - 1.0 / G_m**2)
    C_flux = sig_B * M_m * G_m * b_m  # so P_B = C_flux / b_m = sig_B * M_m * G_m
    def D_ideal(GG):
        bb = np.sqrt(1.0 - 1.0 / GG**2)
        omb = 1.0 / (GG**2 * (1.0 + bb))
        return GG * omb * M_m - 0.5 * C_flux * (omb**2) / (bb**2)
    eps_g = 1e-5
    dD_num = (D_ideal(G_m + eps_g) - D_ideal(G_m - eps_g)) / (2.0 * eps_g)
    omb_m = 1.0 / (G_m**2 * (1.0 + b_m))
    dD_ex = -(omb_m / b_m) * M_m * (1.0 - sig_B / (G_m**2 * b_m**2))
    err_mhd = abs(dD_num - dD_ex) / abs(dD_ex)
    print(f"[2e] Ideal frozen-in toroidal MHD fast-magnetosonic factor (1 - sigma_B/(G^2 b^2)): rel_err = {err_mhd:.2e}")
    assert err_mhd < 1e-9


# ==============================================================================
# SECTION 3: 3C 454.3 RE-ANALYSIS (Ghisellini & Tavecchio 2010, arXiv:1008.1982)
# ==============================================================================
def analyze_3c454_case(theta_mode="1/G", p_high=3.5, g_max=3000.0):
    """Exact QED-KN + exact angular beaming + exact nonlinear ODE analysis of 3C 454.3."""
    z_454 = 0.859
    t_var = 6.0 * 3600.0
    L_gam = 9e49
    nu_c = 1e22
    L_ratio = 20.0
    L_d = 6.7e46

    Gammas = np.unique(np.concatenate([np.geomspace(5.0, 80.0, 80), [10.0, 15.0, 20.0, 30.0, 40.0, 50.0]]))
    gl_x, gl_w = np.polynomial.legendre.leggauss(8)

    out = {k: np.empty_like(Gammas) for k in [
        "G", "A_KN", "P_GT_ep", "P_GT_nodec", "P_k1", "P_k43", "P_k2", "P_k1_st", "P_k2_st",
        "xi_GT", "xi_CovT", "xi_k1_tan", "xi_k1_ode", "xi_k43", "ode_boost"
    ]}

    for idx, G in enumerate(Gammas):
        beta = np.sqrt(1.0 - 1.0 / G**2)
        delta = G if theta_mode == "1/G" else G * (1.0 + beta)
        R_blob = C_LIGHT * t_var * delta / (1.0 + z_454)
        U_B = delta**2 * U_BLR / L_ratio

        g_c_T = max(1.0, 3.0 * (1.0 + z_454) * MEC2 / (4.0 * SIGMA_T * C_LIGHT * t_var * delta * (G**2 * U_BLR + U_B)))
        rhs_gc = 3.0 * (1.0 + z_454) * MEC2 / (4.0 * SIGMA_T * C_LIGHT * t_var * delta)

        def gc_eq(g):
            fc, _, _, _ = f_universal(4.0 * G * g * EPS_LYA, n_gl=64)
            return g * ((4.0 / 3.0 * G**2 - 1.0 / 3.0) * U_BLR * fc + U_B) - rhs_gc

        g_c_KN = 1.0 if gc_eq(1.0) >= 0.0 else optimize.brentq(gc_eq, 1.0, 1e5)
        g_peak = np.sqrt(nu_c * (1.0 + z_454) / (2.0 * NU_LYA * delta * G))

        def moments(gc):
            if g_peak <= gc:
                gg = np.geomspace(gc, max(g_max, gc * 1.5), 200)
                Ng = (gg / gc)**(-p_high)
            else:
                g1 = np.geomspace(gc, g_peak, 100)
                g2 = np.geomspace(g_peak, max(g_max, g_peak * 2.0), 100)[1:]
                gg = np.concatenate([g1, g2])
                Ng = np.where(gg <= g_peak, (gg / g_peak)**(-2.0), (gg / g_peak)**(-p_high))
            pdf = Ng / np.trapezoid(Ng, gg)
            ag = np.trapezoid(gg * pdf, gg)
            ag2 = np.trapezoid(gg**2 * pdf, gg)
            w_lep = np.trapezoid(((4.0 / 3.0) * gg - (1.0 / 3.0) / gg) * pdf, gg)
            fc, fr, f1g, f0d = f_universal(4.0 * G * gg * EPS_LYA, n_gl=64)
            ag2_C = np.trapezoid((gg**2 - 1.0) * fc * pdf, gg)
            ag2_R = np.trapezoid((gg**2 + 0.5) * fr * pdf, gg)
            f_obs = f1g if theta_mode == "1/G" else f0d
            ag2_obs = np.trapezoid((gg**2 - 1.0) * f_obs * pdf, gg)
            return gg, pdf, ag, ag2, w_lep, ag2_C, ag2_R, ag2_obs

        _, _, ag_T, ag2_T, _, _, _, _ = moments(g_c_T)
        gg, pdf, ag_K, ag2_K, w_lep_K, ag2_C, ag2_R, ag2_obs = moments(g_c_KN)

        ne_T = 9.0 * L_gam / (16.0 * np.pi * R_blob**3 * SIGMA_T * C_LIGHT * ag2_T * U_BLR * delta**6)
        ne_KN = 9.0 * L_gam / (16.0 * np.pi * R_blob**3 * SIGMA_T * C_LIGHT * ag2_obs * U_BLR * delta**6)

        Pr_GT = (16.0 / 5.0) * G**4 * L_gam / delta**6
        Lprime_KN = (4.0 / 3.0) * (G**2 / delta**6) * (ag2_C / ag2_obs) * L_gam
        A_KN = 0.5 * ag2_R / ag2_C
        Pr_GT_KN = (12.0 / 5.0) * G**2 * Lprime_KN
        Pr_st_KN = (1.0 + beta * A_KN) * G**2 * Lprime_KN

        PB_GT = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * U_B
        Pe_T = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * ne_T * ag_T * MEC2
        Pp_T = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * ne_T * MPC2
        Pe_KN = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * ne_KN * ag_K * MEC2
        Pe_en = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * ne_KN * w_lep_K * MEC2
        Pp_KN = np.pi * R_blob**2 * G**2 * beta * C_LIGHT * ne_KN * MPC2

        np_ne_GT = max(0.0, (16.0 / 9.0) * (G**2 * delta * t_var / (1.0 + z_454)) * (SIGMA_T * C_LIGHT * U_BLR * ag2_T / MPC2) - ag_T * M_E / M_P)
        rock_T = (8.0 / 9.0) * (G**2 * beta**2 * delta * t_var / (1.0 + z_454)) * (SIGMA_T * C_LIGHT * U_BLR * (ag2_T + 0.5) / MPC2)
        np_ne_CovT = max(0.0, rock_T - ag_T * M_E / M_P)
        rock_KN = (8.0 / 9.0) * (G**2 * beta**2 * delta * t_var / (1.0 + z_454)) * (SIGMA_T * C_LIGHT * U_BLR * ag2_R / MPC2)
        np_ne_k1_tan = max(0.0, rock_KN - ag_K * M_E / M_P)

        # Exact nonlinear ODE halving time on [G/2, G]
        G_mid = 0.75 * G + 0.25 * G * gl_x
        b_mid = np.sqrt(1.0 - 1.0 / G_mid**2)
        b_mat = 4.0 * G_mid[:, None] * gg[None, :] * EPS_LYA
        _, fr_mat, _, _ = f_universal(b_mat.ravel(), n_gl=48)
        fr_mat = fr_mat.reshape(b_mat.shape)
        rates = (G_mid**2) * (b_mid**2) * np.trapezoid((gg[None, :]**2 + 0.5) * fr_mat * pdf[None, :], gg, axis=1)
        rate0 = G**2 * beta**2 * ag2_R
        ode_boost = (G / rate0) / (0.25 * G * np.sum(gl_w / rates))
        np_ne_k1_ode = max(0.0, rock_KN * ode_boost - ag_K * M_E / M_P)

        fac_k43 = max(0.0, (A_KN - 1.0 / 3.0) / A_KN)
        np_ne_k43 = max(0.0, fac_k43 * rock_KN - (8.0 / 9.0) * ag_K * M_E / M_P)

        out["G"][idx] = G
        out["A_KN"][idx] = A_KN
        out["P_GT_ep"][idx] = (Pr_GT + PB_GT + Pe_T + Pp_T) / L_d
        out["P_GT_nodec"][idx] = (Pr_GT + PB_GT + Pe_T + Pp_T * np_ne_GT) / L_d
        out["P_k1"][idx] = (Pr_GT_KN + PB_GT + Pe_KN + Pp_KN * np_ne_k1_tan) / L_d
        out["P_k43"][idx] = (Pr_GT_KN + PB_GT + Pe_en + Pp_KN * np_ne_k43) / L_d
        out["P_k2"][idx] = (Pr_GT_KN + PB_GT + Pe_en) / L_d
        out["P_k1_st"][idx] = (Pr_st_KN + PB_GT + Pe_KN + Pp_KN * np_ne_k1_tan) / L_d
        out["P_k2_st"][idx] = (Pr_st_KN + PB_GT + Pe_en) / L_d
        out["xi_GT"][idx] = 1.0 / np_ne_GT if np_ne_GT > 0 else np.inf
        out["xi_CovT"][idx] = 1.0 / np_ne_CovT if np_ne_CovT > 0 else np.inf
        out["xi_k1_tan"][idx] = 1.0 / np_ne_k1_tan if np_ne_k1_tan > 0 else np.inf
        out["xi_k1_ode"][idx] = 1.0 / np_ne_k1_ode if np_ne_k1_ode > 0 else np.inf
        out["xi_k43"][idx] = 1.0 / np_ne_k43 if np_ne_k43 > 0 else np.inf
        out["ode_boost"][idx] = ode_boost
    return out


def verify_3c454():
    print("\n" + "=" * 78)
    print("SECTION 3: 3C 454.3 RE-ANALYSIS (GT10, arXiv:1008.1982)")
    print("=" * 78)

    for mode in ["1/G", "0deg"]:
        r = analyze_3c454_case(mode, p_high=3.5, g_max=3000.0)
        print(f"\n[3-{mode}] 3C 454.3 (theta_v = {mode}, p = 3.5, g_max = 3000):")
        for lbl, key in [
            ("GT10 (no decel, 16/9 T)", "P_GT_nodec"),
            ("CovKN blob (k=1)", "P_k1"),
            ("CovKN tangled (k=4/3)", "P_k43"),
            ("CovKN toroidal (k=2)", "P_k2"),
            ("CovKN steady-Pr (k=1)", "P_k1_st"),
            ("CovKN steady-Pr (k=2)", "P_k2_st"),
        ]:
            im = int(np.argmin(r[key]))
            print(f"  {lbl:29s}: P_min = {r[key][im]:5.2f} L_d at Gamma = {r['G'][im]:4.1f}")
        if mode == "1/G":
            assert r["P_k2"].min() > 3.0 and r["P_k2_st"].min() > 2.0
            print(f"  {'Gamma':>6s} {'A_KN':>6s} | {'xi_GT10':>8s} {'xi_CovT':>8s} {'xi_KN_tan':>10s} {'xi_KN_ode':>10s} {'xi_k4/3':>10s} {'ode_rat':>8s}")
            for Gt in [10.0, 15.0, 20.0, 30.0, 40.0, 50.0]:
                i = int(np.argmin(np.abs(r["G"] - Gt)))
                print(f"  {r['G'][i]:6.1f} {r['A_KN'][i]:6.3f} | {r['xi_GT'][i]:8.2f} {r['xi_CovT'][i]:8.2f} {r['xi_k1_tan'][i]:10.2f} {r['xi_k1_ode'][i]:10.2f} {r['xi_k43'][i]:10.2f} {1/r['ode_boost'][i]:8.4f}")
        else:
            assert r["P_GT_nodec"].min() < 0.45 and r["P_k1"].min() < 0.40

    # Sensitivity to p in {3.0, 4.0} and g_max = 10000 at theta_v = 1/Gamma
    print("\n[3-sens] Sensitivity at theta_v = 1/Gamma (Gamma = 20, 40):")
    for p_val, gm in [(3.0, 3000.0), (3.5, 3000.0), (4.0, 3000.0), (3.5, 10000.0)]:
        r = analyze_3c454_case("1/G", p_high=p_val, g_max=gm)
        i20 = int(np.argmin(np.abs(r["G"] - 20.0)))
        i40 = int(np.argmin(np.abs(r["G"] - 40.0)))
        print(f"  p={p_val:.1f}, g_max={gm:5.0f}: P_min(k1)={r['P_k1'].min():.2f} L_d | G=20: GT={r['xi_GT'][i20]:5.2f}, KN_ode={r['xi_k1_ode'][i20]:5.2f} | G=40: GT={r['xi_GT'][i40]:5.2f}, KN_ode={r['xi_k1_ode'][i40]:5.2f}")


# ==============================================================================
# THEOREM 3: EXACT BARYON-CATALYZED PAIR ANNIHILATION IN PARABOLIC JETS
# ==============================================================================
def sigma_ann_dimless(gamma_r):
    """Exact QED Dirac pair annihilation cross section in units of (3/8)*sigma_T."""
    g = np.asarray(gamma_r, dtype=float)
    s = np.sqrt(np.maximum(g**2 - 1.0, 1e-30))
    return (1.0 / (g + 1.0)) * ((g**2 + 4.0 * g + 1.0) / (g**2 - 1.0) * np.log(g + s) - (g + 3.0) / s)


def A_ann_thermal_exact(theta):
    """Exact QED Maxwell-Juttner thermal annihilation factor A_ann(theta) = <sigma_ann v>/((3/8) sigma_T c)."""
    if theta <= 0.0:
        return 1.0
    k2s = special.kve(2, 1.0 / theta)
    def integrand(t):
        g_cm = 1.0 + 0.5 * t * theta
        g_r = 2.0 * g_cm**2 - 1.0
        sig = sigma_ann_dimless(g_r)
        k1s = special.kve(1, 2.0 / theta + t)
        return 4.0 * g_cm**2 * (g_cm**2 - 1.0) * sig * np.exp(-t) * (k1s / (k2s**2))
    val, _ = integrate.quad(integrand, 0.0, 60.0, epsabs=1e-12, epsrel=1e-12, limit=200)
    return float(val)


def verify_theorem_3():
    print("\n" + "=" * 78)
    print("SECTION 4: THEOREM 3 — EXACT BARYON-CATALYZED PAIR ANNIHILATION IN PARABOLIC JETS")
    print("=" * 78)

    # 4a. Verify exact QED Dirac thermal annihilation rate vs Svensson (1982) Eq. 27
    eta_E = np.exp(-np.euler_gamma)
    max_sv_diff = 0.0
    print("[4a] Exact QED Dirac thermal factor A_ann(theta_e) vs Svensson (1982) Eq. 27:")
    for th in [0.001, 0.05, 0.1, 0.5, 1.0, 5.0, 10.0]:
        a_ex = A_ann_thermal_exact(th)
        a_sv = 1.0 / (1.0 + 2.0 * th**2 / np.log(2.0 * eta_E * th + 1.3))
        rel = abs(a_sv - a_ex) / a_ex
        max_sv_diff = max(max_sv_diff, rel)
        print(f"  theta_e={th:6.3f}: A_ann_exact={a_ex:.6f}, Svensson82={a_sv:.6f}, rel_diff={100*(a_sv-a_ex)/a_ex:+.2f}%")
    assert max_sv_diff < 0.012
    assert abs(A_ann_thermal_exact(1e-4) - 1.0) < 1e-4

    # 4b. Verify exact closed-form Riccati solution vs high-accuracy DOP853 ODE solver
    #     In dimensionless coordinate zeta = z / r_g:
    #       dy/dzeta = -K(zeta) * y * (y + 1),  K(zeta) = Ndot_p * r_g * (3 sigma_T)/(8 pi c r^2 u^2)
    #     Exact solution: y(zeta) = y0 * exp(-Ndot_p I) / [1 + y0 * (1 - exp(-Ndot_p I))]
    rg_test = G_GRAV * (4e8 * M_SUN) / C_LIGHT**2
    zeta0, zetad = 20.0, 2000.0
    Ndot_p_t = 1e48
    y0_t = 100.0
    u_diss_t = np.sqrt(12.0**2 - 1.0)
    r_mad_fac = 0.5 * (10.0**0.837)
    zeta_sat = (4.0 * u_diss_t / r_mad_fac)**(1.0 / 0.428)
    pref_dimless = (3.0 * SIGMA_T) / (8.0 * np.pi * C_LIGHT * rg_test)
    def k_dimless(zeta):
        r_rg = r_mad_fac * (zeta**0.428)
        u = min(u_diss_t, max(0.5, r_rg / 4.0))
        return pref_dimless / (r_rg**2 * u**2)
    pts_k = [zeta_sat] if zeta0 < zeta_sat < zetad else None
    I_Np_exact, _ = integrate.quad(lambda z: Ndot_p_t * k_dimless(z), zeta0, zetad,
                                   points=pts_k, epsabs=0.0, epsrel=1e-13, limit=200)
    I_exact = I_Np_exact / Ndot_p_t
    if pts_k:
        sol1 = integrate.solve_ivp(lambda z, y: -k_dimless(z) * Ndot_p_t * y * (y + 1.0),
                                   (zeta0, zeta_sat), [y0_t], method="DOP853", rtol=1e-12, atol=1e-15)
        sol2 = integrate.solve_ivp(lambda z, y: -k_dimless(z) * Ndot_p_t * y * (y + 1.0),
                                   (zeta_sat, zetad), [sol1.y[0, -1]], method="DOP853", rtol=1e-12, atol=1e-15)
        y_ode = sol2.y[0, -1]
    else:
        sol = integrate.solve_ivp(lambda z, y: -k_dimless(z) * Ndot_p_t * y * (y + 1.0),
                                  (zeta0, zetad), [y0_t], method="DOP853", rtol=1e-12, atol=1e-15)
        y_ode = sol.y[0, -1]
    ex_fac = np.exp(-I_Np_exact)
    y_closed = y0_t * ex_fac / (1.0 + y0_t * (1.0 - ex_fac))
    err_ricc = abs(y_ode - y_closed) / y_closed
    # Pure-pair limit check: lim_{Np -> 0} Np * coth(Np * I / 2) = 2 / I
    np_small = 1e-6 / I_exact
    lim_err = abs(np_small / np.tanh(0.5 * np_small * I_exact) - 2.0 / I_exact) / (2.0 / I_exact)
    print(f"[4b] Closed-form Riccati solution vs DOP853 ODE: rel_err = {err_ricc:.2e}; pure-pair limit rel_err = {lim_err:.2e}")
    assert err_ricc < 1e-11 and lim_err < 1e-11

    # 4c. Apply Theorem 3 to G12 Fiducial FSRQ, 3C 454.3 (GT10 Table 1), and 3C 120 (Zdziarski+22)
    sources = [
        ("G12 Fiducial FSRQ (1205.0549)", 4.0e8, 20.0, 2000.0, 12.0, 10**47.42 / (12.0 * MPC2)),
        ("3C 454.3 Dec 2009 (1008.1982)", 5.0e8, 20.0, 2300.0, 19.6, 10**48.09 / (19.6 * MPC2)),
        ("3C 120 (Zdziarski+22, 2202.11174)", 6.92e7, 10.0, 1900.0, 7.5, 1.35e49),
    ]
    for sname, M_msun, z0_rg, zd_rg, G_diss, Ndot_e_req in sources:
        rg = G_GRAV * (M_msun * M_SUN) / C_LIGHT**2
        z0, zd = z0_rg * rg, zd_rg * rg
        zs = np.geomspace(z0, zd, 8000)
        u_diss = np.sqrt(G_diss**2 - 1.0)
        r_mad0 = 0.5 * (10.0**0.837) * rg  # Narayan+22 a*=0.9 Table 1: w = 10^0.837 (z/rg)^0.428
        profiles = [
            ("G12 Conical (r=0.1z, u=sqrt(z/6rg))",
             0.1 * zs, np.minimum(u_diss, np.sqrt(zs / (6.0 * rg)))),
            ("Parabolic MHD k=0.58 (r=1.5rg(z/rg)^.58, u=r/4rg)",
             1.5 * rg * (zs / rg)**0.58, np.minimum(u_diss, np.maximum(0.5, 1.5 * (zs / rg)**0.58 / 4.0))),
            ("Parabolic MAD k=0.428 (Narayan22 a*=.9, u=r/4rg)",
             r_mad0 * (zs / rg)**0.428, np.minimum(u_diss, np.maximum(0.5, (r_mad0 / rg) * (zs / rg)**0.428 / 4.0))),
            ("Parabolic Slow-Acc k=0.58 (u=(z/200rg)^0.5)",
             1.5 * rg * (zs / rg)**0.58, np.minimum(u_diss, np.maximum(0.1, np.sqrt(zs / (200.0 * rg))))),
        ]
        print(f"\n[4c] {sname}: M={M_msun:.2e} Msun, z0={z0_rg:.0f} rg, zdiss={zd_rg:.0f} rg, Ndot_e={Ndot_e_req:.2e} s^-1")
        for pname, r_arr, u_arr in profiles:
            integrand = (3.0 * SIGMA_T) / (8.0 * np.pi * C_LIGHT) / (r_arr**2 * u_arr**2)
            I_ann = float(np.trapezoid(integrand, zs))
            Nmax_pure = 2.0 / I_ann
            S = Ndot_e_req * I_ann
            if S > 2.0:
                x_sol = optimize.brentq(lambda x: x / np.tanh(0.5 * x) - S, 1e-8, S + 20.0)
                xi_max_ann = S / x_sol
            else:
                xi_max_ann = np.inf
            mask_far = zs >= 2.0 * z0
            frac_far = float(np.trapezoid(integrand[mask_far], zs[mask_far])) / I_ann
            r0, u0 = r_arr[0], u_arr[0]
            G0 = np.sqrt(1.0 + u0**2)
            b0 = u0 / G0
            delta_40 = 1.0 / (G0 * (1.0 - b0 * np.cos(np.deg2rad(40.0))))
            L0_40 = 60.0 * r0 * (delta_40**4) * M_E * (C_LIGHT**3) / SIGMA_T
            print(f"  {pname:50s}: 2/I={Nmax_pure:.2e}, S={S:6.3f}, xi_max={xi_max_ann:6.2f}, f(z>2z0)={100*frac_far:4.1f}%, r0/rg={r0/rg:5.2f}, L0(40d)={L0_40:.2e}")

    # 4d. Finite pair-temperature sensitivity on 3C 120 (G12 conical vs MAD parabolic)
    A_05 = A_ann_thermal_exact(0.5)
    A_10 = A_ann_thermal_exact(1.0)
    print(f"\n[4d] Thermal pair-annihilation relief factor 1/A_ann(theta_e): theta=0.5 -> {1/A_05:.2f}x, theta=1.0 -> {1/A_10:.2f}x")


# ==============================================================================
# THEOREM 4: NON-MONOTONIC MAD-BZ6 / NOVIKOV-THORNE CEILING & 217-BLAZAR WINDOW
# ==============================================================================
def eps_novikov_thorne(a):
    """Exact Kerr Novikov-Thorne radiative efficiency 1 - E_ISCO(a_*)."""
    a = np.asarray(a, dtype=float)
    z1 = 1.0 + (1.0 - a**2)**(1.0 / 3.0) * ((1.0 + a)**(1.0 / 3.0) + (1.0 - a)**(1.0 / 3.0))
    z2 = np.sqrt(3.0 * a**2 + z1**2)
    r_isco = np.where(a == 0.0, 6.0, 3.0 + z2 - np.sign(a) * np.sqrt((3.0 - z1) * (3.0 + z1 + 2.0 * z2)))
    E_isco = (r_isco**1.5 - 2.0 * np.sqrt(r_isco) + a) / (
        r_isco**0.75 * np.sqrt(r_isco**1.5 - 3.0 * np.sqrt(r_isco) + 2.0 * a)
    )
    return 1.0 - E_isco


def eta_mad_bz6(a, kappa=0.05):
    """Narayan et al. (2022, arXiv:2108.12380) MAD phi_fit(a_*) + BZ6 jet efficiency."""
    a = np.asarray(a, dtype=float)
    phi = -20.2 * a**3 - 14.9 * a**2 + 34.0 * a + 52.6
    rH = 1.0 + np.sqrt(1.0 - a**2)
    OmH = a / (2.0 * rH)
    return (kappa / (4.0 * np.pi)) * (phi**2) * (OmH**2) * (1.0 + 1.38 * OmH**2 - 9.2 * OmH**4)


def verify_theorem_4():
    print("\n" + "=" * 78)
    print("SECTION 5: THEOREM 4 — PROGRADE MAD-NT CEILING & 217-BLAZAR COMPOSITION WINDOW")
    print("=" * 78)

    # 5a. Exact Kerr NT limiting cases
    e0 = float(eps_novikov_thorne(0.0))
    e1 = float(eps_novikov_thorne(1.0 - 1e-12))
    assert abs(e0 - (1.0 - np.sqrt(8.0 / 9.0))) < 1e-14
    assert abs(e1 - (1.0 - 1.0 / np.sqrt(3.0))) < 1e-4
    print(f"[5a] Kerr Novikov-Thorne limits: eps_NT(0)={e0:.6f} (exact {1-np.sqrt(8/9):.6f}), eps_NT(1-)={e1:.6f} (exact {1-1/np.sqrt(3):.6f})")

    # 5b. Non-monotonic prograde MAD-BZ6 / NT maximum
    opt = optimize.minimize_scalar(lambda a: -(eta_mad_bz6(a, 0.05) / eps_novikov_thorne(a)),
                                   bounds=(0.5, 0.998), method="bounded", options={"xatol": 1e-12})
    a_opt = float(opt.x)
    R_max_05 = float(eta_mad_bz6(a_opt, 0.05) / eps_novikov_thorne(a_opt))
    R_max_044 = float(eta_mad_bz6(a_opt, 0.044) / eps_novikov_thorne(a_opt))
    R_998_05 = float(eta_mad_bz6(0.998, 0.05) / eps_novikov_thorne(0.998))
    R_998_044 = float(eta_mad_bz6(0.998, 0.044) / eps_novikov_thorne(0.998))
    R_m09_bz6 = float(eta_mad_bz6(-0.9, 0.05) / eps_novikov_thorne(-0.9))
    R_m09_sim = 0.20 / float(eps_novikov_thorne(-0.9))
    assert R_max_05 > R_998_05 and R_max_05 > R_m09_bz6
    print(f"[5b] Prograde MAD-NT peak: a*_opt = {a_opt:.6f}, eta_BZ6 = {float(eta_mad_bz6(a_opt,0.05)):.4f}, eps_NT = {float(eps_novikov_thorne(a_opt)):.4f}")
    print(f"     R_MAD_max(k=0.05) = {R_max_05:.4f} | R_MAD(0.998, k=0.05) = {R_998_05:.4f} (ratio {R_max_05/R_998_05:.4f})")
    print(f"     R_MAD_max(k=0.044) = {R_max_044:.4f} | R_MAD(0.998, k=0.044) = {R_998_044:.4f}")
    print(f"     Retrograde a*=-0.9: eps_NT={float(eps_novikov_thorne(-0.9)):.4f}, R_BZ6={R_m09_bz6:.4f}, R_sim(eta=0.20)={R_m09_sim:.4f}")

    # 5c. Load & audit 217-blazar G14 dataset against Extended Data Fig. 3 (and paper.tex if present)
    fsrqs, bllacs = load_g14_dataset()
    all_arr = np.array([r[1] for r in fsrqs + bllacs])
    assert abs(all_arr[:, 7].mean() - 45.5) < 0.06   # <log Ld> = 45.5
    assert abs(all_arr[:, 1].mean() - 45.3) < 0.06   # <log Prad> = 45.3
    assert abs(all_arr[:, 3].mean() - 45.0) < 0.06   # <log PB> = 45.0
    assert abs(all_arr[:, 2].mean() - 44.4) < 0.06   # <log Pe> = 44.4
    assert abs(all_arr[:, 4].mean() - 46.4) < 0.06   # <log Pp> = 46.4
    print(f"[5c] G14 217-blazar audit vs Fig 3: <log Ld>={all_arr[:,7].mean():.2f}, <Prad>={all_arr[:,1].mean():.2f}, <PB>={all_arr[:,3].mean():.2f}, <Pe>={all_arr[:,2].mean():.2f}, <Pp>={all_arr[:,4].mean():.2f}, <G>={all_arr[:,5].mean():.2f}")

    # Optional bit-exact cross-check against local arXiv paper.tex if available
    tex_path = "/workspace/work/PC-000054/papers/1411.5368/paper.tex"
    if os.path.exists(tex_path):
        tex_rows = []
        in_t = False
        with open(tex_path) as f:
            for line in f:
                if "\\begin{table*}" in line: in_t = True
                if "\\end{table*}" in line: in_t = False
                if in_t and "&" in line and "\\\\" in line:
                    p = [x.strip() for x in line.split("\\\\")[0].split("&")]
                    if len(p) >= 10:
                        try:
                            tex_rows.append([float(p[i]) for i in range(1, 10)])
                        except ValueError:
                            pass
        assert len(tex_rows) == 217 and np.allclose(all_arr, np.array(tex_rows), atol=1e-12)
        print("     Cross-checked bit-exact against local 1411.5368/paper.tex (217 rows, 9 cols, tol=1e-12)!")

    # 5d. Population-wide two-sided composition window [xi_min, xi_max]
    def eval_window(sample, R_ceil, mode="CovKN_k1", f_var=1.0, chi_iso=0.0, A_KN=0.44, steady_prad=False):
        arr = np.array([r[1] for r in sample])
        Prad = (10.0**arr[:, 1]) / f_var
        Pe = (10.0**arr[:, 2]) / f_var
        PB = (10.0**arr[:, 3]) / f_var
        Pp = (10.0**arr[:, 4]) / f_var
        Ld = 10.0**arr[:, 7]
        Pr = Prad * ((1.0 + A_KN) / (12.0 / 5.0)) if steady_prad else Prad

        avail = R_ceil * Ld - ((4.0 / 3.0) * Pe + (5.0 / 3.0) * PB + Pr)
        xi_min = np.where(avail > 0.0, np.maximum(1.0, Pp / avail), np.inf)

        A_eff = A_KN / (1.0 + chi_iso)
        if mode == "GT10":
            req = (4.0 / 3.0) * Pr - Pe
        elif mode == "CovT_k1":
            req = (2.0 / 3.0) * Pr - Pe
        elif mode == "CovKN_k1":
            req = (2.0 * A_eff / (1.0 + A_eff)) * Pr - Pe
        elif mode == "CovKN_k43":
            # Exact Theorem 2 for kappa_s=4/3, delta_Gamma=1/2:
            # P_p/xi + (8/9)Pe + (2/3)PB >= [2*(A_eff - 1/3)/(1 + A_eff)] * Pr
            fac = max(0.0, 2.0 * (A_eff - 1.0 / 3.0) / (1.0 + A_eff))
            req = fac * Pr - (8.0 / 9.0) * Pe - (2.0 / 3.0) * PB
        elif mode == "Toroidal_k2":
            req = np.full_like(Pr, -1.0)
        else:
            raise ValueError(mode)

        xi_max = np.where(req > 0.0, Pp / req, np.inf)
        n_tot = len(sample)
        n_viol_ep = int(np.sum(xi_min > 1.0))
        n_infeas = int(np.sum(avail <= 0.0))
        # STRICT viability: avail > 0 AND xi_min <= xi_max (avoids inf <= inf!)
        viable = (avail > 0.0) & (xi_min <= xi_max)
        n_ok = int(np.sum(viable))
        n_unc = int(np.sum(req <= 0.0))
        med_min_allv = float(np.median(xi_min[xi_min > 1.0])) if n_viol_ep > 0 else 1.0
        feas_v = xi_min[(avail > 0.0) & (xi_min > 1.0)]
        med_min_feas = float(np.median(feas_v)) if len(feas_v) > 0 else 1.0
        med_max = float(np.median(xi_max))

        grid = np.geomspace(1.0, 200.0, 1200)
        counts = np.array([np.sum((avail > 0.0) & (x >= xi_min) & (x <= xi_max)) for x in grid])
        ib = int(np.argmax(counts))
        return {
            "n_tot": n_tot, "n_viol_ep": n_viol_ep, "n_infeas": n_infeas,
            "n_ok": n_ok, "n_unc": n_unc,
            "med_min_allv": med_min_allv, "med_min_feas": med_min_feas,
            "med_max": med_max, "univ_xi": float(grid[ib]), "univ_n": int(counts[ib]),
        }

    print("\n[5d] 191 FSRQs — Comparison Across Compton-Rocket Formulations (R_MAD_max = 8.3686):")
    for lbl, m, akn in [
        ("GT10 (2x strong CR, k=1)", "GT10", 0.50),
        ("CovT (k=1, A=0.50)", "CovT_k1", 0.50),
        ("CovKN (k=1, A=0.46)", "CovKN_k1", 0.46),
        ("CovKN (k=1, A=0.38)", "CovKN_k1", 0.38),
        ("CovKN (k=4/3, A=0.46)", "CovKN_k43", 0.46),
        ("Toroidal (k=2)", "Toroidal_k2", 0.46),
    ]:
        s = eval_window(fsrqs, R_max_05, mode=m, A_KN=akn)
        print(f"  {lbl:28s}: ok={s['n_ok']:3d}/191 ({100*s['n_ok']/191:5.1f}%), infeas={s['n_infeas']}, unconst_CR={s['n_unc']:3d}, med_xi_max={s['med_max']:6.2f}, univ_xi={s['univ_xi']:5.2f} ({s['univ_n']:3d}/191={100*s['univ_n']/191:4.1f}%)")
    s0 = eval_window(fsrqs, R_max_05, mode="CovKN_k1", A_KN=0.46)
    print(f"  Pure e-p (xi=1) violators: {s0['n_viol_ep']}/191 ({100*s0['n_viol_ep']/191:.1f}%), median xi_min = {s0['med_min_allv']:.2f} (all violators) / {s0['med_min_feas']:.2f} (98 feasible violators)")

    print("\n[5e] 191 FSRQs + 26 BL Lacs — Sensitivity Propagation Matrix (CovKN, k=1, A_KN=0.46):")
    scenarios = [
        ("FSRQ Baseline (R=8.37, k=0.05, f=1, chi=0)", fsrqs, R_max_05, 1.0, 0.0, 0.46, False),
        ("FSRQ Steady-jet P_rad (0.61x G14, R=8.37)", fsrqs, R_max_05, 1.0, 0.0, 0.46, True),
        ("FSRQ Thorne spin a*=0.998 (R=6.24)", fsrqs, R_998_05, 1.0, 0.0, 0.46, False),
        ("FSRQ Lower BZ6 kappa=0.044 (R=7.36)", fsrqs, R_max_044, 1.0, 0.0, 0.46, False),
        ("FSRQ Thin-disk MAD (0.5x R_max = 4.18)", fsrqs, 0.5 * R_max_05, 1.0, 0.0, 0.46, False),
        ("FSRQ Active-state f_var=2 (0.5x P_jet)", fsrqs, R_max_05, 2.0, 0.0, 0.46, False),
        ("FSRQ Active-state f_var=3 (0.33x P_jet)", fsrqs, R_max_05, 3.0, 0.0, 0.46, False),
        ("FSRQ With syn+SSC chi_iso=0.10", fsrqs, R_max_05, 1.0, 0.10, 0.46, False),
        ("FSRQ With syn+SSC chi_iso=0.20", fsrqs, R_max_05, 1.0, 0.20, 0.46, False),
        ("FSRQ Strong KN (A_KN=0.38, b~1.5)", fsrqs, R_max_05, 1.0, 0.0, 0.38, False),
        ("26 BL Lacs Baseline (R=8.37, f=1)", bllacs, R_max_05, 1.0, 0.0, 0.46, False),
        ("26 BL Lacs Active-state f_var=3", bllacs, R_max_05, 3.0, 0.0, 0.46, False),
    ]
    for lbl, samp, Rc, fv, chi, akn, st in scenarios:
        s = eval_window(samp, Rc, mode="CovKN_k1", f_var=fv, chi_iso=chi, A_KN=akn, steady_prad=st)
        nt = s["n_tot"]
        print(f"  {lbl:44s}: viol={s['n_viol_ep']:3d}/{nt} ({100*s['n_viol_ep']/nt:4.1f}%), ok={s['n_ok']:3d}/{nt} ({100*s['n_ok']/nt:4.1f}%), med_min={s['med_min_allv']:5.2f}, med_max={s['med_max']:6.2f}, univ={s['univ_xi']:5.2f} ({s['univ_n']}/{nt})")


if __name__ == "__main__":
    verify_theorem_1()
    verify_theorem_2()
    verify_3c454()
    verify_theorem_3()
    verify_theorem_4()
    dt = time.perf_counter() - T0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {dt:.2f} s.")
    print("=" * 78)
