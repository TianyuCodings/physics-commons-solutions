#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-003191:
  "Physical conditions governing why most Type Ic supernovae lack gamma-ray bursts
   and why some long GRBs lack supernovae"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network calls, no file I/O.
All published observational catalogs are embedded directly below:
  - RADIO_CATALOG    : 110 unique stripped-envelope SNe (49 Type Ic-BL, 171 epochs;
                       61 normal Type Ib/c, 63 epochs) merged & deduplicated from
                       Soderberg+06, Corsi+16, Corsi+23, Schroeder+25, O'Dwyer+25.
  - OPT_ICBL_CATALOG : 50 unique Type Ic-BL SNe with Arnett (M_ej, E_K, M_Ni) from
                       Taddia+19, Srinivasaragavan+24, and O'Dwyer+25.
  - HALFB_CATALOG    : Complete sample of 46 nearby (z <= 0.35) Swift GRBs from
                       Yang, Troja+26 (arXiv:2609.20787) cross-matched with
                       Levan+26 (arXiv:2607.26133): 11 SGRBs, 10 Group A (confirmed
                       SN-LGRBs), 5 Group B & 20 Group C (25 SN-less LGRBs).
"""
import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import logsumexp
from scipy.stats import beta as beta_dist, dirichlet, norm, t as student_t

# Physical constants (CGS)
C_LIGHT = 2.99792458e10
M_P = 1.67262192e-24
M_E = 9.10938370e-28
Q_E = 4.80320471e-10
SIGMA_T = 6.65245873e-25
MPC_CM = 3.08567758e24
DAY_S = 86400.0
M_SUN = 1.98847e33
R_SUN = 6.957e10

# =============================================================================
# EMBEDDED PUBLISHED OBSERVATIONAL CATALOGS
# =============================================================================
RADIO_CATALOG = [('PTF09sk', 1, 0.0355, 162.1, [(3833.9, 10.0, 26.0, 0)]), ('PTF10aavz', 1, 0.063, 293.4, [(3253.06, 10.0, 20.0, 0), (48.96, 4.9, 31.0, 0), (241.05, 4.9, 105.0, 0)]), ('PTF10bzf', 1, 0.0498, 229.8, [(3543.53, 10.0, 10.0, 0), (17.15, 5.0, 33.0, 0), (82.87, 6.0, 36.0, 0), (263.86, 5.0, 35.0, 0)]), ('PTF10ciw', 1, 0.115, 554.6, [(3442.15, 10.0, 7.8, 0), (2986.55, 3.0, 347.0, 0), (3547.98, 1.367, 538.0, 0), (3791.93, 3.0, 365.0, 0), (3879.82, 1.655, 640.0, 0), (4673.54, 3.0, 388.0, 0)]), ('PTF10qts', 1, 0.0907, 430.4, [(3360.23, 10.0, 11.0, 0), (11.92, 8.5, 86.0, 0), (490.51, 6.2, 39.0, 0), (492.34, 6.2, 28.0, 0)]), ('PTF10tqv', 1, 0.0795, 374.5, [(3356.18, 10.0, 70.0, 1), (3356.18, 9.0, 82.0, 1), (3356.18, 11.0, 54.0, 1), (4905.97, 3.1, 93.0, 1), (5076.42, 6.0, 41.0, 1), (5076.42, 10.0, 26.3, 1)]), ('PTF10vgv', 1, 0.015, 67.5, [(3487.68, 10.0, 28.0, 0)]), ('PTF10xem', 1, 0.0567, 262.9, [(3377.5, 10.0, 21.0, 0), (281.06, 5.0, 66.0, 0)]), ('PTF11cmh', 1, 0.1055, 505.6, [(2149.25, 3.0, 235.0, 0), (2426.96, 0.15, 132.0, 0), (3106.29, 3.0, 513.0, 1), (3718.68, 1.367, 507.0, 0), (3910.45, 3.0, 585.0, 1), (4262.32, 1.655, 656.0, 0), (17.19, 8.4, 72.0, 0), (249.66, 6.3, 159.0, 1), (988.69, 6.2, 17.4, 1), (1002.26, 1.7, 57.0, 1), (1027.59, 2.9, 18.0, 1)]), ('PTF11gcj', 1, 0.148, 728.7, [(2824.91, 10.0, 5.7, 0), (2503.48, 3.0, 871.0, 0), (3023.52, 1.367, 1211.0, 0), (3309.23, 3.0, 702.0, 0), (3345.82, 1.3655, 1681.0, 0), (4128.92, 3.0, 636.0, 0)]), ('PTF11img', 1, 0.158, 782.7, [(2853.2, 10.0, 7.5, 0), (26.77, 5.0, 48.0, 0), (171.85, 5.0, 66.0, 0)]), ('PTF11lbm', 1, 0.039, 178.6, [(3117.42, 10.0, 14.0, 0), (18.29, 5.0, 78.0, 0), (149.18, 6.2, 28.0, 0)]), ('PTF11qcj', 1, 0.028, 127.2, [(958.17, 0.15, 1890.0, 1), (3245.14, 1.367, 5812.0, 1), (3572.96, 3.0, 3577.0, 1), (3605.06, 1.655, 5406.0, 1), (4497.08, 3.0, 1807.0, 1)]), ('PTF12as', 1, 0.0332, 151.4, [(2125.44, 3.0, 467.0, 0), (3073.95, 3.0, 375.0, 0), (3189.12, 1.367, 440.0, 0), (3540.46, 1.655, 551.0, 0), (3923.73, 3.0, 339.0, 0), (7.74, 6.2, 87.0, 0), (21.3, 6.2, 69.0, 0), (1039.69, 6.2, 75.0, 0)]), ('SN1983N', 0, 0.00162, 7.2, [(7416.0, 8.46, 372.0, 0)]), ('SN1985F', 0, 0.00173, 7.7, [(6730.0, 8.46, 111.0, 0)]), ('SN1987M', 0, 0.00425, 18.9, [(5891.0, 8.46, 102.0, 0)]), ('SN1990B', 0, 0.00719, 32.0, [(5032.0, 8.46, 72.0, 0)]), ('SN1990U', 0, 0.00758, 33.7, [(4845.0, 8.46, 132.0, 0)]), ('SN1991A', 0, 0.01023, 45.5, [(4695.0, 8.46, 105.0, 0)]), ('SN1991D', 0, 0.03889, 173.0, [(633.0, 4.86, 147.0, 0)]), ('SN1991N', 0, 0.00315, 14.0, [(4604.0, 8.46, 177.0, 0)]), ('SN1991ar', 0, 0.01461, 65.0, [(4458.0, 8.46, 90.0, 0)]), ('SN1994I', 0, 0.00146, 6.5, [(3486.0, 8.46, 126.0, 0)]), ('SN1994ai', 0, 0.00479, 21.3, [(3336.0, 8.46, 120.0, 0)]), ('SN1996D', 0, 0.01531, 68.1, [(2818.0, 8.46, 459.0, 0)]), ('SN1996N', 0, 0.00443, 19.7, [(2787.0, 8.46, 108.0, 0)]), ('SN1996aq', 0, 0.00522, 23.2, [(2635.0, 8.46, 96.0, 0)]), ('SN1997B', 0, 0.00996, 44.3, [(2498.0, 8.46, 99.0, 0)]), ('SN1997C', 0, 0.0223, 99.2, [(2481.0, 8.46, 111.0, 0)]), ('SN1997X', 0, 0.00353, 15.7, [(2457.0, 8.46, 66.0, 0)]), ('SN1997dc', 0, 0.01115, 49.6, [(2278.0, 8.46, 108.0, 0)]), ('SN1997dq', 1, 0.00315, 14.0, [(2192.0, 8.46, 90.0, 0)]), ('SN1997ef', 1, 0.0112, 49.8, [(2156.0, 8.46, 99.0, 0)]), ('SN1998T', 0, 0.00996, 44.3, [(2066.0, 8.46, 1446.0, 0)]), ('SN1998ey', 1, 0.01551, 69.0, [(1794.0, 8.46, 96.0, 0)]), ('SN1999bc', 0, 0.02028, 90.2, [(1721.0, 8.46, 75.0, 0)]), ('SN1999di', 0, 0.01578, 70.2, [(1564.0, 8.46, 105.0, 0)]), ('SN1999dn', 0, 0.00893, 39.7, [(1524.0, 8.46, 126.0, 0)]), ('SN1999ec', 0, 0.00875, 38.9, [(1515.0, 8.46, 135.0, 0)]), ('SN1999eh', 0, 0.00621, 27.6, [(1544.0, 8.46, 57.0, 0)]), ('SN2000C', 0, 0.0121, 53.8, [(1385.0, 8.46, 105.0, 0)]), ('SN2000F', 0, 0.019, 84.5, [(1383.0, 8.46, 78.0, 0)]), ('SN2000S', 0, 0.01929, 85.8, [(1469.0, 8.46, 90.0, 0)]), ('SN2000de', 0, 0.008, 35.6, [(1191.0, 8.46, 120.0, 0)]), ('SN2000ds', 0, 0.00436, 19.4, [(1237.0, 8.46, 102.0, 0)]), ('SN2000dv', 0, 0.01297, 57.7, [(1200.0, 8.46, 96.0, 0)]), ('SN2001B', 0, 0.00495, 22.0, [(1021.0, 8.46, 90.0, 0)]), ('SN2001M', 0, 0.01138, 50.6, [(1008.0, 8.46, 162.0, 0)]), ('SN2001bb', 0, 0.01491, 66.3, [(908.0, 8.46, 105.0, 0)]), ('SN2001ch', 0, 0.00935, 41.6, [(938.0, 8.46, 96.0, 0)]), ('SN2001ci', 0, 0.00355, 15.8, [(909.0, 8.46, 564.0, 0)]), ('SN2001ef', 0, 0.00789, 35.1, [(774.0, 8.46, 99.0, 0)]), ('SN2001ej', 0, 0.0129, 57.4, [(778.0, 8.46, 108.0, 0)]), ('SN2001em', 0, 0.0188, 83.6, [(765.0, 8.46, 907.0, 1)]), ('SN2001is', 0, 0.01259, 56.0, [(668.0, 8.46, 93.0, 0)]), ('SN2002J', 0, 0.01192, 53.0, [(637.0, 8.46, 69.0, 0)]), ('SN2002ap', 1, 0.00209, 9.3, [(626.0, 8.46, 87.0, 0)]), ('SN2002bl', 1, 0.01524, 67.8, [(624.0, 8.46, 117.0, 0)]), ('SN2002bm', 0, 0.01754, 78.0, [(630.0, 8.46, 117.0, 0)]), ('SN2002cp', 0, 0.0165, 73.4, [(547.0, 8.46, 87.0, 0)]), ('SN2002hf', 0, 0.01803, 80.2, [(357.0, 8.46, 144.0, 0)]), ('SN2002ho', 0, 0.00872, 38.8, [(389.0, 8.46, 105.0, 0)]), ('SN2002hy', 0, 0.01192, 53.0, [(354.0, 8.46, 69.0, 0)]), ('SN2002hz', 0, 0.01749, 77.8, [(344.0, 8.46, 87.0, 0)]), ('SN2002ji', 0, 0.00468, 20.8, [(362.0, 8.46, 54.0, 0)]), ('SN2002jj', 0, 0.01351, 60.1, [(360.0, 8.46, 90.0, 0)]), ('SN2002jp', 0, 0.01185, 52.7, [(362.0, 8.46, 111.0, 0)]), ('SN2003A', 0, 0.02122, 94.4, [(182.0, 8.46, 207.0, 0)]), ('SN2003I', 0, 0.01709, 76.0, [(183.0, 8.46, 180.0, 0)]), ('SN2003aa', 0, 0.00969, 43.1, [(138.0, 8.46, 210.0, 0)]), ('SN2003bm', 0, 0.02556, 113.7, [(109.0, 8.46, 171.0, 0)]), ('SN2003bu', 0, 0.01936, 86.1, [(110.0, 8.46, 213.0, 0)]), ('SN2003cr', 0, 0.03489, 155.2, [(233.0, 8.46, 177.0, 0)]), ('SN2003dg', 0, 0.01778, 79.1, [(215.0, 8.46, 270.0, 0)]), ('SN2003dr', 0, 0.00713, 31.7, [(206.0, 8.46, 174.0, 0)]), ('SN2003ds', 0, 0.02988, 132.9, [(212.0, 8.46, 201.0, 0)]), ('SN2003el', 0, 0.01803, 80.2, [(180.0, 8.46, 195.0, 0)]), ('SN2003ev', 0, 0.02322, 103.3, [(180.0, 8.46, 183.0, 0)]), ('SN2003jd', 1, 0.01817, 80.8, [(8.0, 8.46, 102.0, 0), (14.0, 8.46, 231.0, 0), (25.0, 8.46, 222.0, 0), (569.0, 8.46, 45.0, 0)]), ('SN2018etk', 1, 0.044, 196.0, [(33.22, 6.3, 90.1, 1), (43.76, 14.0, 41.0, 1), (44.66, 6.3, 89.7, 1), (990.3, 6.2, 78.5, 1)]), ('SN2018hom', 1, 0.03, 132.0, [(10.71, 6.6, 133.0, 1)]), ('SN2018hxo', 1, 0.048, 214.0, [(104.55, 6.4, 234.0, 0)]), ('SN2018jex', 1, 0.094, 434.0, [(37.35, 6.4, 28.0, 0)]), ('SN2019hsx', 1, 0.021, 92.0, [(38.85, 6.2, 19.0, 0)]), ('SN2019xcc', 1, 0.029, 128.0, [(7.62, 6.3, 62.7, 1), (41.49, 6.3, 60.1, 1), (514.49, 6.3, 50.4, 1)]), ('SN2020jqm', 1, 0.037, 164.0, [(17.0, 5.6, 167.0, 1), (24.0, 5.6, 293.0, 1), (49.0, 14.0, 76.0, 1), (49.0, 5.5, 206.0, 1), (49.0, 3.0, 132.0, 1), (63.0, 14.0, 60.0, 1), (63.0, 5.5, 197.0, 1), (63.0, 3.0, 194.0, 1), (86.0, 14.0, 58.0, 1), (86.0, 5.5, 135.0, 1), (86.0, 3.0, 117.0, 1), (108.0, 14.0, 99.0, 1), (108.0, 5.5, 159.0, 1), (108.0, 3.0, 191.0, 1), (134.0, 14.0, 520.0, 1), (134.0, 5.5, 617.0, 1), (134.0, 3.0, 393.0, 1), (260.0, 5.5, 704.0, 1)]), ('SN2020lao', 1, 0.031, 137.0, [(12.89, 5.2, 33.0, 0), (141.52, 5.5, 21.0, 0)]), ('SN2020rph', 1, 0.042, 187.0, [(16.44, 5.5, 42.7, 1), (123.63, 5.5, 43.9, 1)]), ('SN2020tkx', 1, 0.027, 119.0, [(14.01, 10.0, 272.0, 1), (31.75, 10.0, 564.0, 1), (100.7, 5.5, 86.6, 1)]), ('SN2021aug', 1, 0.041, 182.0, [(25.72, 5.2, 22.0, 0), (72.66, 5.4, 45.0, 0), (120.56, 5.4, 30.0, 0)]), ('SN2021epp', 1, 0.038, 168.0, [(19.49, 5.3, 2620.0, 1), (25.2, 5.1, 2820.0, 1), (73.22, 5.3, 2750.0, 1)]), ('SN2021htb', 1, 0.035, 155.0, [(21.99, 5.2, 50.0, 1), (48.98, 5.2, 59.4, 1)]), ('SN2021hyz', 1, 0.046, 205.0, [(19.01, 5.2, 38.0, 1), (44.73, 5.5, 30.0, 0)]), ('SN2021xv', 1, 0.041, 182.0, [(18.89, 5.5, 23.0, 0), (77.31, 5.2, 29.0, 0), (125.22, 5.2, 34.3, 1)]), ('SN2021ywf', 1, 0.028, 123.0, [(19.1, 5.0, 83.0, 1), (173.33, 5.4, 19.8, 1)]), ('SN2022crr', 1, 0.019, 82.2, [(58.0, 6.0, 9.6, 0)]), ('SN2022xxf', 1, 0.003, 13.0, [(4.9, 5.5, 614.0, 1), (33.0, 5.5, 163.0, 1), (60.0, 5.5, 83.0, 1), (19.0, 15.0, 77.0, 1), (19.0, 9.0, 152.0, 1), (19.0, 5.5, 261.0, 1), (87.0, 15.0, 15.0, 1), (87.0, 9.0, 35.0, 1), (87.0, 5.5, 61.0, 1), (198.0, 15.0, 15.0, 0), (198.0, 9.0, 20.0, 0), (198.0, 5.5, 21.0, 0)]), ('SN2022xzc', 1, 0.027, 119.0, [(33.0, 5.5, 46.6, 1), (107.0, 5.5, 17.0, 0)]), ('SN2023eiw', 1, 0.025, 110.0, [(28.0, 5.5, 19.0, 0), (41.0, 5.5, 18.0, 0), (797.0, 5.5, 20.0, 0)]), ('SN2023zeu', 1, 0.03, 132.0, [(26.0, 5.5, 49.0, 1), (553.0, 5.5, 36.0, 1)]), ('SN2024abup', 1, 0.0058, 25.1, [(22.0, 5.5, 22.0, 0), (52.0, 5.5, 19.0, 0), (195.0, 5.5, 231.0, 1)]), ('SN2024adml', 1, 0.037, 164.0, [(9.0, 5.5, 19.0, 0), (34.0, 5.5, 22.0, 1), (181.0, 5.5, 68.0, 1)]), ('SN2024rjw', 0, 0.02, 87.5, [(18.0, 5.5, 430.0, 1), (54.0, 5.5, 2580.0, 1), (134.0, 5.5, 2408.0, 1)]), ('iPTF13alq', 1, 0.054, 242.0, [(6.64, 4.8, 30.0, 0), (27.51, 6.2, 60.0, 0), (893.74, 6.3, 33.0, 0)]), ('iPTF13ebw', 1, 0.069, 313.0, [(43.03, 6.2, 15.0, 0), (355.47, 6.2, 41.0, 0)]), ('iPTF13u', 1, 0.1, 463.0, [(60.91, 6.2, 95.0, 0), (402.73, 6.2, 14.0, 0), (897.27, 6.2, 100.0, 0)]), ('iPTF14dby', 1, 0.074, 337.0, [(5.59, 5.2, 33.0, 0), (20.48, 5.2, 40.1, 1), (43.76, 5.0, 194.0, 1), (53.07, 2.5, 164.0, 1), (65.18, 5.0, 72.0, 1), (66.11, 2.7, 121.0, 1), (75.42, 5.1, 73.0, 1), (77.28, 8.5, 61.0, 1), (107.08, 2.5, 101.0, 1), (155.49, 2.5, 111.0, 0)]), ('iPTF14gaq', 1, 0.0826, 378.0, [(7.39, 6.3, 28.0, 0), (69.28, 6.2, 25.0, 0), (379.64, 6.3, 19.0, 0)]), ('iPTF15dld', 1, 0.047, 210.0, [(17.19, 5.0, 110.0, 0)])]

OPT_ICBL_CATALOG = [('PTF10aavz', 5.0, 4.3, 0.424, 'Taddia+19'), ('PTF10bzf', 2.8, 6.2, 0.274, 'Taddia+19'), ('PTF10ciw', 5.7, 16.5, 0.292, 'Taddia+19'), ('PTF10gvb', 3.3, 2.8, 0.371, 'Taddia+19'), ('PTF10qts', 2.9, 8.3, 0.392, 'Taddia+19'), ('PTF10tqv', 1.6, 3.5, 0.203, 'Taddia+19'), ('PTF10vgv', 0.6, 0.3, 0.149, 'Taddia+19'), ('PTF10xem', 11.1, 8.3, 0.312, 'Taddia+19'), ('PTF10ysd', 10.4, 7.4, 0.802, 'Taddia+19'), ('PTF11cmh', 1.7, 2.3, 0.205, 'Taddia+19'), ('PTF11img', 5.2, 11.3, 0.479, 'Taddia+19'), ('PTF11lbm', 0.6, 0.4, 0.172, 'Taddia+19'), ('PTF12as', 1.2, 0.8, 0.117, 'Taddia+19'), ('PTF12eci', 1.9, 1.0, 0.253, 'Taddia+19'), ('SN2018bvw', 1.66, 4.45, 0.52, 'Srinivasaragavan+24'), ('SN2018ell', 3.0, 11.44, 0.31, 'Srinivasaragavan+24'), ('SN2018gep', 0.2, 0.7, 0.61, 'Srinivasaragavan+24'), ('SN2019hsx', 1.64, 0.99, 0.07, 'Srinivasaragavan+24'), ('SN2019moc', 2.09, 3.48, 0.52, 'Srinivasaragavan+24'), ('SN2019pgo', 1.37, 0.89, 0.55, 'Srinivasaragavan+24'), ('SN2020adow', 1.0, 2.2, 0.14, 'Srinivasaragavan+24'), ('SN2020bvc', 2.39, 5.15, 0.41, 'Srinivasaragavan+24'), ('SN2020dgd', 2.81, 3.07, 0.13, 'Srinivasaragavan+24'), ('SN2020hes', 1.26, 2.0, 0.58, 'Srinivasaragavan+24'), ('SN2020jqm', 5.0, 5.0, 0.29, 'Srinivasaragavan+24'), ('SN2020lao', 1.22, 2.48, 0.23, 'Srinivasaragavan+24'), ('SN2020rph', 3.83, 3.08, 0.07, 'Srinivasaragavan+24'), ('SN2021bmf', 8.05, 23.63, 0.98, 'Srinivasaragavan+24'), ('SN2021epp', 5.0, 6.0, 0.12, 'Srinivasaragavan+24'), ('SN2021ktv', 0.95, 0.63, 0.48, 'Srinivasaragavan+24'), ('SN2021qjv', 1.16, 1.0, 0.17, 'Srinivasaragavan+24'), ('SN2021too', 5.06, 6.42, 0.92, 'Srinivasaragavan+24'), ('SN2021ywf', 1.1, 0.9, 0.06, 'Srinivasaragavan+24'), ('SN2022crr', 0.8, 1.1, 0.0, 'ODwyer+25'), ('SN2023eiw', 6.3, 7.4, 0.0, 'ODwyer+25'), ('SN2023zeu', 1.2, 2.5, 0.0, 'ODwyer+25'), ('SN2024adml', 1.5, 0.6, 0.0, 'ODwyer+25'), ('iPTF13alq', 2.4, 5.1, 0.281, 'Taddia+19'), ('iPTF13bxl', 3.1, 4.1, 0.354, 'Taddia+19'), ('iPTF13dnt', 7.0, 18.2, 0.469, 'Taddia+19'), ('iPTF13ebw', 5.3, 19.1, 0.142, 'Taddia+19'), ('iPTF13u', 1.8, 4.9, 0.199, 'Taddia+19'), ('iPTF14dby', 5.1, 3.5, 0.155, 'Taddia+19'), ('iPTF14gaq', 3.0, 11.0, 0.195, 'Taddia+19'), ('iPTF15dqg', 1.7, 1.7, 0.461, 'Taddia+19'), ('iPTF15eov', 6.1, 11.3, 5.114, 'Taddia+19'), ('iPTF16asu', 0.9, 4.8, 0.763, 'Taddia+19'), ('iPTF16gox', 2.4, 8.2, 0.123, 'Taddia+19'), ('iPTF16ilj', 6.6, 14.8, 0.462, 'Taddia+19'), ('iPTF17cw', 4.5, 10.2, 0.473, 'Taddia+19')]

HALFB_CATALOG = [('060218', 'Group A', 'Group A', 'Collapsar', 0.0334, None, '', 0.55, None, '', 0.55, 0, 0.13, '=', 0.571, '=', 0.004, 0.17, 4.4, 0.04, 0), ('171205A', 'Group A', 'Group A', 'Collapsar', 0.0368, None, '', 0.55, None, '', 0.55, 0, 0.06, '=', 0.289, '=', 0.0003, 7.15, 0.15, 0.08, 0), ('100316D', 'Group A', 'Group A', 'Collapsar', 0.0591, None, '', 0.55, None, '', 0.55, 0, 0.43, '=', 0.875, '=', 0.001, None, 5.6, 0.08, 0), ('190829A', 'Group A', 'Group A', 'Collapsar', 0.0785, None, '', 0.55, None, '', 0.55, 0, 2.8, '=', 0.485, '=', 0.0006, 9.55, 13.8, 2.31, 0), ('180728A', 'Group A', 'Group A', 'Collapsar', 0.1171, None, '', 0.55, None, '', 0.55, 0, 0.04, '=', 1.243, '=', 0.004, 0.1, 0.61, 3.45, 0), ('161219B', 'Group A', 'Group A', 'Collapsar', 0.1475, None, '', 0.55, None, '', 0.55, 0, 0.05, '=', 0.319, '=', 0.01, 1.5, 1.94, 1.46, 0), ('221009A', 'Group A', 'Group A', 'Collapsar', 0.151, None, '', 0.55, None, '', 0.55, 0, 0.1, '=', 1.058, '=', 0.004, 0.3, 14.0, None, 0), ('150818A', 'Group A', 'Group A', 'Collapsar', 0.282, None, '', 0.55, None, '', 0.55, 0, None, '', 0.921, '=', 0.007, None, 0.6, 0.05, 0), ('120422A', 'Group A', 'Group A', 'Collapsar', 0.2826, None, '', 0.55, None, '', 0.55, 0, None, '', 0.385, '=', 0.008, 1.7, 0.0, 0.01, 0), ('130427A', 'Group A', 'Group A', 'Collapsar', 0.3399, None, '', 0.55, None, '', 0.55, 0, 0.16, '=', 0.658, '=', 0.003, 0.83, 1.1, 9.83, 0), ('211211A', 'Group B', 'Gold', 'L-Merger', 0.076, 6.0, '>', 0.58, 0.2, '=', 2.0, 1, 0.02, '<', -0.125, '=', 0.01, 5.44, 0.05, 0.48, 0), ('060505', 'Group B', 'Excl.(non-std)', 'L-Merger', 0.089, 8.0, '>', 0.74, -0.3, '=', 0.44, 0, None, '', 0.301, '=', 0.0009, 4.31, 0.95, 0.08, 0), ('060614', 'Group B', 'Gold', 'L-Merger', 0.125, 7.6, '>', 0.71, -1.8, '=', 0.71, 0, 0.05, '=', -0.16, '=', 0.004, 0.36, 0.14, 0.55, 0), ('191019A', 'Group B', 'Gold', 'L-Merger', 0.248, 4.3, '>', 0.5, -1.4, '=', 0.61, 0, 0.06, '=', -1.301, '=', 8e-05, 0.02, 1.2, 0.01, 0), ('050724A', 'Group B', 'Gold', 'L-Merger', 0.257, 2.9, '>', 0.51, -1.1, '=', 0.64, 0, None, '', -2.021, '<', 0.0001, 0.68, 0.0, 0.01, 0), ('200729A', 'Group C', 'Excl.(offset>10")', 'Omitted', 0.0018, 11.0, '>', 0.76, 6.6, '>', 0.62, 0, None, '', -0.301, '=', 0.0002, 45.0, None, None, 0), ('111005A', 'Group C', 'Excl.(non-std)', 'L-Merger', 0.0133, 5.1, '>', 3.5, 3.0, '>', 2.1, 0, 2.0, '=', 0.262, '=', 0.0005, 0.5, None, None, 0), ('070412', 'Group C', 'Excl.(chance)', 'Omitted', 0.0307, None, '', 0.55, None, '', 0.55, 0, 3.0, '>', None, '', 0.0002, 12.0, None, None, 0), ('070521', 'Group C', 'Excl.(chance)', 'Omitted', 0.031, None, '', 0.55, None, '', 0.55, 0, 2.0, '>', None, '', 0.0007, 15.0, None, None, 1), ('220611A', 'Group C', 'Excl.(offset>10")', 'Omitted', 0.049, 4.3, '=', 0.84, -0.1, '=', 2.1, 0, 1.0, '<', -1.631, '<', 0.0002, 14.0, None, None, 1), ('051109B', 'Group C', 'Excl.(offset>10")', 'L-Merger', 0.08, 2.8, '>', 0.59, -1.7, '>', 0.51, 0, None, '', -1.204, '=', 0.001, 14.99, 0.9, 0.02, 0), ('080517', 'Group C', 'Excl.(hiSFR)', 'L-Weak', 0.089, None, '', 0.55, -4.1, '>', 0.32, 0, None, '', 1.405, '=', 0.0003, 3.6, 2.9, 0.01, 0), ('060912A', 'Group C', 'Excl.(offset>10")', 'Omitted', 0.0939, 1.1, '>', 0.32, -2.4, '>', 0.32, 0, 0.2, '=', -1.906, '<', 0.0008, 11.0, None, None, 1), ('050911', 'Group C', 'Excl.(chance)', 'Omitted', 0.1646, None, '', 0.55, None, '', 0.55, 0, None, '', None, '', 0.003, 20.0, None, None, 0), ('050219A', 'Group C', 'Silver', 'L-Merger', 0.211, None, '', 0.55, -2.3, '>', 0.66, 0, None, '', -0.845, '=', 0.006, 2.0, 1.4, 0.07, 0), ('211227A', 'Group C', 'Silver', 'L-Merger', 0.228, 4.5, '>', 0.62, 1.4, '>', 0.72, 0, 0.7, '<', -0.377, '=', 0.005, 3.76, 3.5, 0.0, 0), ('050826', 'Group C', 'Excl.(hiSFR)', 'L-Weak', 0.296, -1.7, '>', 0.49, -3.3, '>', 0.49, 0, 0.6, '<', 0.569, '=', 0.004, 0.4, 10.0, 0.02, 0), ('111225A', 'Group C', 'Excl.(hiSFR)', 'L-Weak', 0.297, -0.9, '=', 0.49, -2.0, '=', 0.49, 0, 0.4, '<', 0.314, '=', 0.02, None, 0.0, 0.01, 0), ('150424A', 'Group C', 'Excl.(chance)', 'Omitted', 0.3, None, '', 0.55, None, '', 0.55, 0, 0.4, '<', None, '', 0.02, 5.0, None, None, 1), ('150727A', 'Group C', 'Excl.(hi-sSFR)', 'L-Weak', 0.313, -1.1, '>', 0.58, -2.7, '>', 0.58, 0, 2.0, '<', 1.327, '=', 0.01, None, 0.0, 0.03, 0), ('200716C', 'Group C', 'Silver', 'Omitted', 0.341, -4.2, '>', 0.46, -5.6, '>', 0.47, 0, 0.2, '<', -0.952, '=', 0.001, 1.5, None, None, 0), ('090417B', 'Group C', 'Excl.(hiSFR)', 'L-Weak', 0.345, None, '', 0.55, None, '', 0.55, 0, 12.0, '>', 0.623, '=', 0.01, 0.5, 33.0, 0.47, 0), ('061021', 'Group C', 'Silver', 'L-Weak', 0.3453, -1.6, '>', 0.26, -4.4, '=', 0.47, 0, 0.06, '<', 0.398, '=', 0.03, 0.6, 0.58, 0.32, 0), ('130925A', 'Group C', 'Excl.(hiSFR)', 'L-Weak', 0.347, -3.3, '>', 1.2, -6.2, '>', 1.6, 0, 5.0, '=', 1.0, '=', 0.004, 0.16, 30.8, 1.93, 0), ('060428B', 'Group C', 'Silver', 'L-Weak', 0.348, 2.8, '>', 0.47, -2.5, '=', 0.47, 0, 0.7, '<', -0.917, '=', 0.003, 3.5, 0.0, 0.03, 0), ('100628A', 'SGRBs', 'SGRBs', 'Omitted', 0.102, None, '', 0.55, 2.3, '>', 0.56, 0, None, '', None, '', 0.12, None, None, None, 0), ('080905A', 'SGRBs', 'SGRBs', 'S-Merger', 0.1218, 3.6, '>', 0.57, 1.8, '=', 0.57, 0, None, '', 0.222, '=', 0.003, 8.2, 2.3, 0.0, 0), ('150101B', 'SGRBs', 'SGRBs', 'S-Merger', 0.134, 4.6, '>', 0.52, -0.8, '=', 0.55, 0, None, '', -0.881, '<', 0.0003, 3.07, None, None, 0), ('130822A', 'SGRBs', 'SGRBs', 'S-Merger', 0.154, 0.9, '>', 1.4, 1.1, '>', 0.66, 0, None, '', -0.564, '=', 0.03, 22.38, 0.8, None, 0), ('160821B', 'SGRBs', 'SGRBs', 'S-Merger', 0.161, 7.4, '=', 0.51, 0.5, '=', 1.3, 1, None, '', 0.176, '=', 0.008, 5.61, 0.0, 0.0, 0), ('070809', 'SGRBs', 'SGRBs', 'S-Merger', 0.2187, 1.3, '>', 0.39, 0.5, '>', 0.52, 0, None, '', None, '', 0.06, 5.7, 0.0, 0.05, 0), ('050509B', 'SGRBs', 'SGRBs', 'S-Merger', 0.225, 5.2, '>', 0.45, 1.5, '>', 0.52, 0, None, '', -1.903, '<', 0.002, 15.1, 0.0, 0.0, 0), ('120305A', 'SGRBs', 'SGRBs', 'S-Merger', 0.225, None, '', 0.55, None, '', 0.55, 0, None, '', None, '', 0.05, 4.97, 5.1, 0.0, 0), ('210919A', 'SGRBs', 'SGRBs', 'Omitted', 0.2415, 4.3, '>', 0.64, -0.2, '>', 0.51, 0, None, '', None, '', 0.07, None, None, None, 0), ('231117A', 'SGRBs', 'SGRBs', 'S-Merger', 0.257, 1.4, '=', 0.51, -1.7, '>', 1.7, 0, None, '', 0.361, '=', 0.001, 0.43, 0.0, 0.07, 0), ('060502B', 'SGRBs', 'SGRBs', 'S-Merger', 0.287, 4.0, '>', 0.49, -0.2, '>', 0.49, 0, None, '', -0.58, '=', 0.03, 17.05, 2.0, 0.0, 0)]

# =============================================================================
# MODULE A1: SCALE-INVARIANT SPREADING-JET OFF-AXIS SYNCHROTRON MODEL &
#            5-SURVEY RADIO CENSUS LIKELIHOOD (49 Ic-BL + 61 Ib/c)
# =============================================================================

_DYN_CACHE = {}

def solve_dimensionless_jet(k=0, theta0_deg=7.0, spread_fac=0.55):
    """
    Scale-invariant 1D spreading blast-wave ODE (Granot & Piran 2012; Ryan+20
    afterglowpy) in dimensionless radius x = R / L_ST for ISM (k=0) or wind (k=2).
    """
    key = (k, round(theta0_deg, 2))
    if key in _DYN_CACHE:
        return _DYN_CACHE[key]
    theta0 = np.deg2rad(theta0_deg)
    lnx_min, lnx_max = np.log(1e-4), np.log(40.0)
    lnx_eval = np.linspace(lnx_min, lnx_max, 180)

    def rhs(lnx, y):
        theta, t_dim = y
        x = math.exp(lnx)
        th_c = min(max(theta, theta0), 0.5 * math.pi)
        fb = 1.0 - math.cos(th_c)
        u = (fb * (x**(3.0 - k)))**(-0.5)
        Gamma = math.sqrt(1.0 + u * u)
        beta = u / Gamma
        cs_c = math.sqrt(min(max((u * u) / (3.0 * (1.0 + u * u)), 1e-8), 1.0 / 3.0))
        if th_c < 0.5 * math.pi - 1e-4:
            sw = 1.0 / (1.0 + (u * th_c)**2)
            dth_dlnx = spread_fac * sw * cs_c / max(u, 1e-4)
        else:
            dth_dlnx = 0.0
        dt_dlnx = x / max(beta, 1e-5)
        return [dth_dlnx, dt_dlnx]

    x0 = math.exp(lnx_min)
    u0 = ((1.0 - math.cos(theta0)) * (x0**(3.0 - k)))**(-0.5)
    t0 = x0 * math.sqrt(1.0 + u0 * u0) / u0
    sol = solve_ivp(rhs, (lnx_min, lnx_max), [theta0, t0], t_eval=lnx_eval,
                    method='RK45', rtol=1e-6, atol=1e-8)
    x = np.exp(sol.t)
    theta = np.minimum(sol.y[0], 0.5 * np.pi)
    t_dim = sol.y[1]
    u = ((1.0 - np.cos(theta)) * (x**(3.0 - k)))**(-0.5)
    Gamma = np.sqrt(1.0 + u * u)
    beta = u / Gamma
    _DYN_CACHE[key] = (x, t_dim, u, Gamma, beta, theta)
    return _DYN_CACHE[key]


def build_jet_lightcurve_grid(E_jet, dens, theta_obs_arr, nu_rest_Hz_arr, t_rest_s_arr,
                              k=0, theta0_deg=7.0, eps_e=0.1, eps_B=0.1, p=2.133,
                              include_ssa=True):
    """
    Semi-analytic two-sided spreading-jet (forward + counter-jet) synchrotron
    spectral luminosity L_nu [erg s^-1 Hz^-1] over [N_th, N_ep].
    Shell emissivity normalization (0.26) is calibrated against 2D RHD FIREFLY
    (Schroeder+25) off-axis peak curves; quantitative residuals are reported below.
    """
    x, t_dim, u, Gamma, beta, theta_j = solve_dimensionless_jet(k=k, theta0_deg=theta0_deg)
    if k == 0:
        L_ST = (3.0 * E_jet / (4.0 * np.pi * dens * M_P * C_LIGHT**2))**(1.0 / 3.0)
        R = x * L_ST
        rho_arr = np.full_like(R, dens * M_P)
        N_e_2jet = (4.0 * np.pi / 3.0) * (1.0 - np.cos(theta_j)) * (R**3) * dens
    else:
        A = 5.0e11 * dens
        L_ST = E_jet / (4.0 * np.pi * A * C_LIGHT**2)
        R = x * L_ST
        rho_arr = A / (R**2)
        N_e_2jet = (4.0 * np.pi * A * R / M_P) * (1.0 - np.cos(theta_j))

    t_lab = t_dim * (L_ST / C_LIGHT)
    e_prime = 4.0 * Gamma * (Gamma - 1.0) * rho_arr * (C_LIGHT**2)
    B_prime = np.sqrt(8.0 * np.pi * eps_B * np.maximum(e_prime, 1e-60))

    g_p = (p - 2.0) / (p - 1.0)
    gm_raw = g_p * eps_e * (M_P / M_E) * (Gamma - 1.0)
    gamma_m = np.maximum(1.0 + gm_raw, 2.0)
    f_rel = np.minimum(1.0, gm_raw)

    nu_m_pr = (gamma_m**2) * (Q_E * B_prime / (2.0 * np.pi * M_E * C_LIGHT))
    t_pr = t_lab / Gamma
    gamma_c = 6.0 * np.pi * M_E * C_LIGHT / np.maximum(SIGMA_T * (B_prime**2) * t_pr, 1e-60)
    nu_c_pr = (gamma_c**2) * (Q_E * B_prime / (2.0 * np.pi * M_E * C_LIGHT))

    # Angle-averaged pitch-angle & Sedov-Taylor shell-thickness emissivity factor (0.26)
    P_max_pr = 0.26 * (M_E * C_LIGHT**2 * SIGMA_T / (3.0 * Q_E)) * B_prime
    L_max_1jet_pr = 0.5 * N_e_2jet * f_rel * P_max_pr

    # 3 polar rings x 4 azimuthal sectors = 12 patches per jet (24 total forward+counter)
    u_r = np.array([0.30, 0.65, 0.90])
    w_r = np.array([0.22, 0.36, 0.42])
    phi_p = np.linspace(0.0, np.pi, 4)
    w_phi = np.array([0.5, 1.0, 1.0, 0.5]); w_phi /= np.sum(w_phi)
    UR, PH = np.meshgrid(u_r, phi_p, indexing='ij')
    WR, WP = np.meshgrid(w_r, w_phi, indexing='ij')
    ur_f, ph_f, wt_f = UR.ravel(), PH.ravel(), (WR * WP).ravel()
    cos_ph = np.cos(ph_f)

    t_obs_req = np.atleast_1d(np.asarray(t_rest_s_arr, dtype=float))
    nu_req = np.atleast_1d(np.asarray(nu_rest_Hz_arr, dtype=float))
    th_obs = np.atleast_1d(np.asarray(theta_obs_arr, dtype=float))
    ln_treq = np.log(t_obs_req)
    L_out = np.zeros((len(th_obs), len(t_obs_req)))

    ln_Lmax = np.log(np.maximum(L_max_1jet_pr, 1e-300))
    ln_num  = np.log(np.maximum(nu_m_pr, 1e-30))
    ln_nuc  = np.log(np.maximum(nu_c_pr, 1e-30))
    ln_R    = np.log(R)
    ln_gm   = np.log(gamma_m)
    ln_B    = np.log(np.maximum(B_prime, 1e-30))
    ln_tlab = np.log(np.maximum(t_lab, 1.0))

    th_p = theta_j[:, None] * ur_f[None, :]
    sin_thp, cos_thp = np.sin(th_p), np.cos(th_p)

    for i_th, tho in enumerate(th_obs):
        sin_o, cos_o = math.sin(tho), math.cos(tho)
        L_acc = np.zeros(len(t_obs_req))
        for sign_jet in (+1.0, -1.0):
            cos_a = sin_thp * sin_o * cos_ph[None, :] + cos_thp * (sign_jet * cos_o)
            t_arr = t_lab[:, None] - (R[:, None] / C_LIGHT) * cos_a
            delta = 1.0 / (Gamma[:, None] * np.maximum(1.0 - beta[:, None] * cos_a, 1e-12))
            for ip in range(12):
                tp_mono = np.maximum.accumulate(np.maximum(t_arr[:, ip], 1.0))
                ln_tp = np.log(tp_mono)
                del_e  = np.exp(np.interp(ln_treq, ln_tp, np.log(delta[:, ip])))
                Lmax_e = np.exp(np.interp(ln_treq, ln_tp, ln_Lmax))
                num_e  = np.exp(np.interp(ln_treq, ln_tp, ln_num))
                nuc_e  = np.exp(np.interp(ln_treq, ln_tp, ln_nuc))
                nu_pr  = nu_req / del_e
                xm = nu_pr / np.maximum(num_e, 1.0)
                xc = nu_pr / np.maximum(nuc_e, 1.0)
                spec = (xm**(-2.0 / 3.0) + xm**(p - 1.0))**(-0.5) * (1.0 + xc**2)**(-0.25)
                L_acc += wt_f[ip] * (del_e**3) * Lmax_e * spec

        if include_ssa:
            R_e  = np.exp(np.interp(ln_treq, ln_tlab, ln_R))
            B_e  = np.exp(np.interp(ln_treq, ln_tlab, ln_B))
            gm_e = np.exp(np.interp(ln_treq, ln_tlab, ln_gm))
            gamma_nu = np.maximum(gm_e, np.sqrt(nu_req / np.maximum(Q_E * B_e / (2.0 * np.pi * M_E * C_LIGHT), 1.0)))
            L_bb = 4.0 * np.pi * (np.pi * R_e**2) * (2.0 * (nu_req**2) / C_LIGHT**2) * (gamma_nu * M_E * C_LIGHT**2 / 3.0)
            L_acc = 1.0 / (1.0 / np.maximum(L_acc, 1e10) + 1.0 / np.maximum(L_bb, 1e10))
        L_out[i_th, :] = L_acc
    return L_out


def verify_halfA1():
    t0 = time.time()
    print("=" * 78)
    print("PART A1: CALIBRATION VS FIREFLY (SCHROEDER+25) & AFTERGLOWPY (O'DWYER+25)")
    print("=" * 78)
    # 12 benchmark points from Schroeder+25 Fig. 1 (10 GHz, p=2.133, eps_e=eps_B=0.1, th0=7 deg)
    # Starred (*) points are off-axis light-curve peaks
    firefly_pts = [
        ("FF1:  2e51, 1e-2, 30deg,  100d",   2e51, 1e-2, 30.0,  100.0, 4.2e28, False),
        ("FF2:  2e51, 1e-2, 30deg,  480d*",  2e51, 1e-2, 30.0,  480.0, 1.1e29, True),
        ("FF3:  2e51, 1e-2, 30deg, 3500d",   2e51, 1e-2, 30.0, 3500.0, 1.7e27, False),
        ("FF4:  2e51, 1e-2, 60deg, 1000d",   2e51, 1e-2, 60.0, 1000.0, 3.8e27, False),
        ("FF5:  2e51, 1e-2, 60deg, 2200d*",  2e51, 1e-2, 60.0, 2200.0, 7.8e27, True),
        ("FF6:  2e51, 1e-2, 60deg, 5000d",   2e51, 1e-2, 60.0, 5000.0, 2.1e27, False),
        ("FF7:  2e51, 1e-2, 90deg, 1000d",   2e51, 1e-2, 90.0, 1000.0, 4.5e26, False),
        ("FF8:  2e51, 1e-2, 90deg, 3000d",   2e51, 1e-2, 90.0, 3000.0, 1.8e27, False),
        ("FF9:  2e51, 1e-2, 90deg, 5200d*",  2e51, 1e-2, 90.0, 5200.0, 3.3e27, True),
        ("FF10: 2e52, 1e-3, 30deg, 2300d*",  2e52, 1e-3, 30.0, 2300.0, 2.0e29, True),
        ("FF11: 2e52, 1e-3, 60deg, 3500d",   2e52, 1e-3, 60.0, 3500.0, 5.2e27, False),
        ("FF12: 2e52, 1e-3, 90deg, 3500d",   2e52, 1e-3, 90.0, 3500.0, 4.2e26, False),
    ]
    all_dex, pk_dex = [], []
    for lbl, E, n, th, td, Lref, is_pk in firefly_pts:
        Lmod = build_jet_lightcurve_grid(E, n, [np.deg2rad(th)], [10e9], [td * DAY_S],
                                         k=0, theta0_deg=7.0, eps_e=0.1, eps_B=0.1, p=2.133, include_ssa=False)[0, 0]
        d = math.log10(Lmod / Lref)
        all_dex.append(d)
        if is_pk:
            pk_dex.append(d)
        print(f"  {lbl:33s} | L_ref={Lref:8.2e}  L_mod={Lmod:8.2e}  diff={d:+.2f} dex")
    all_dex, pk_dex = np.array(all_dex), np.array(pk_dex)
    med_all = float(np.median(all_dex))
    rms_all = float(np.sqrt(np.mean(all_dex**2)))
    rms_pk  = float(np.sqrt(np.mean(pk_dex**2)))
    print(f"  --> FIREFLY all 12 pts: median={med_all:+.2f} dex, RMS={rms_all:.2f} dex | "
          f"4 peak pts: median={np.median(pk_dex):+.2f} dex, peak RMS={rms_pk:.2f} dex")
    assert abs(np.median(pk_dex)) < 0.20 and rms_pk < 0.25, f"Peak calibration failed: {pk_dex}"

    # PTF10tqv 3-epoch / 3-frequency calibration check (Schroeder+25 Table 1)
    dL_tqv = 365.0 * MPC_CM; z_tqv = 0.0795
    conv_tqv = 4.0 * np.pi * dL_tqv**2 * 1e-29 / (1.0 + z_tqv)
    t_tqv = np.array([3356.2, 4906.0, 5076.4]) * DAY_S
    nu_tqv = np.array([10.0, 3.1, 10.0]) * 1e9 * (1.0 + z_tqv)
    L_tqv = np.array([70.0, 93.0, 26.3]) * conv_tqv
    pr_tqv = build_jet_lightcurve_grid(1.5e51, 0.10, [np.deg2rad(90.0)], nu_tqv, t_tqv,
                                       k=0, theta0_deg=7.0, eps_e=0.1, eps_B=0.1, p=2.133, include_ssa=False)[0]
    tqv_dex = [round(math.log10(a / b), 2) for a, b in zip(pr_tqv, L_tqv)]
    print(f"  PTF10tqv (E=1.5e51, n=0.1, th=90deg): log10(mod/obs) at [3356d/10G, 4906d/3.1G, 5076d/10G] = {tqv_dex}")
    assert max(abs(x) for x in tqv_dex) < 0.45

    # O'Dwyer+25 afterglowpy check (Fig. 6: E_iso=1e51 and 5e51, th_obs=2*th_j, n=10 cm^-3 mid of 1-50, 6 GHz)
    for E_iso, t_pk, L_pk in [(1e51, 60.0, 2.2e28), (5e51, 160.0, 2.6e28)]:
        th_j = 0.1
        E_jet = E_iso * (1.0 - math.cos(th_j))
        L_m = build_jet_lightcurve_grid(E_jet, 10.0, [2.0 * th_j], [6e9], [t_pk * DAY_S],
                                        k=0, theta0_deg=np.rad2deg(th_j), eps_e=0.1, eps_B=0.1, p=2.2, include_ssa=True)[0, 0]
        print(f"  O'Dwyer+25 afterglowpy (E_iso={E_iso:.0e}, n=10, t={t_pk:.0f}d): L_ref={L_pk:.2e}, L_mod={L_m:.2e}, diff={math.log10(L_m/L_pk):+.2f} dex")

    # Pack 49 Ic-BL and 61 Ib/c radio observations
    def pack(flag_icbl):
        names, t_all, nu_all, Llim_all, slices = [], [], [], [], []
        idx = 0
        for sn, is_bl, z, dL_Mpc, eps in RADIO_CATALOG:
            if is_bl != flag_icbl:
                continue
            conv = 4.0 * np.pi * ((dL_Mpc * MPC_CM)**2) * 1e-29 / (1.0 + z)
            s0 = idx
            for dt_d, nu_GHz, F_uJy, is_det in eps:
                # Conservative bound for CSM/host detections: F_jet <= 1.3 * F_det
                L_lim = F_uJy * conv * (1.3 if is_det else 1.0)
                t_all.append(dt_d * DAY_S)
                nu_all.append(nu_GHz * (1.0 + z) * 1e9)
                Llim_all.append(L_lim)
                idx += 1
            names.append(sn)
            slices.append((s0, idx))
        return names, np.array(t_all), np.array(nu_all), np.array(Llim_all), slices

    icbl_nm, icbl_t, icbl_nu, icbl_L, icbl_sl = pack(1)
    ibc_nm,  ibc_t,  ibc_nu,  ibc_L,  ibc_sl  = pack(0)
    assert len(icbl_nm) == 49 and len(ibc_nm) == 61 and len(icbl_t) == 171 and len(ibc_t) == 63
    # Catalog data-integrity assertions (no unsubtracted MJDs, no duplicate epochs, valid host flags)
    for _sn, _ib, _z, _dL, _eps in RADIO_CATALOG:
        _seen = set()
        for _dt, _nu, _F, _det in _eps:
            assert 0.5 < _dt < 10000.0, f"Invalid rest-frame epoch dt={_dt} in {_sn}"
            assert _det in (0, 1)
            _k = (round(_dt, 1), round(_nu, 2))
            assert _k not in _seen, f"Duplicate epoch {_k} in {_sn}"
            _seen.add(_k)
    _cat_d = {x[0]: x[4] for x in RADIO_CATALOG}
    assert all(_F > 2000.0 and _det == 1 for _, _, _F, _det in _cat_d['SN2021epp'])
    for _hsn in ('SN2018etk', 'SN2019xcc', 'SN2021htb', 'SN2021epp', 'SN2023zeu'):
        assert all(_det == 1 for _, _, _, _det in _cat_d[_hsn])
    assert _cat_d['SN2021xv'][2][3] == 1 and len(_cat_d['SN2020jqm']) == 18
    assert _cat_d['SN2022xzc'][0][3] == 1 and _cat_d['SN2024abup'][2][3] == 1
    assert _cat_d['SN2024adml'][1][3] == 1 and _cat_d['SN2024adml'][2][3] == 1
    assert 10.0 < _cat_d['SN2018hom'][0][0] < 12.0
    assert [round(e[0]) for e in _cat_d['SN2020tkx']] == [14, 32, 101]
    assert [round(e[0]) for e in _cat_d['SN2021ywf']] == [19, 173]
    assert abs(_cat_d['SN1991D'][0][1] - 4.86) < 1e-6
    idx_tqv = icbl_nm.index('PTF10tqv')

    th_j_rad = np.deg2rad(7.0)
    mu_grid = np.linspace(0.0, math.cos(th_j_rad), 20)
    th_grid = np.arccos(mu_grid)

    def eval_pdet(t_arr, nu_arr, Llim_arr, slices, E_jet, dens, k=0, eps_B=0.01, flux_scale=1.0):
        L_mat = flux_scale * build_jet_lightcurve_grid(
            E_jet, dens, th_grid, nu_arr, t_arr,
            k=k, theta0_deg=7.0, eps_e=0.1, eps_B=eps_B, p=2.133, include_ssa=True
        )
        hit = (L_mat >= Llim_arr[None, :])
        return np.array([np.mean(np.any(hit[:, a:b], axis=1)) for a, b in slices])

    def exact_bounds(p_dets, k_det=0, det_idx=None, prior='uniform'):
        f = np.linspace(1e-5, 0.9999, 2500)
        if k_det == 0:
            logL = np.sum(np.log(np.maximum(1.0 - f[:, None] * p_dets[None, :], 1e-300)), axis=1)
        else:
            mask = np.ones(len(p_dets), dtype=bool); mask[det_idx] = False
            logL = np.log(f * max(p_dets[det_idx], 1e-6)) + np.sum(
                np.log(np.maximum(1.0 - f[:, None] * p_dets[mask][None, :], 1e-300)), axis=1
            )
        lp = logL + (-0.5 * np.log(f * (1.0 - f)) if prior == 'jeffreys' else 0.0)
        lp -= np.max(lp)
        cdf = np.cumsum(np.exp(lp)); cdf /= cdf[-1]
        return float(np.interp(0.50, cdf, f)), float(np.interp(0.95, cdf, f)), float(np.interp(0.99865, cdf, f))

    print("\n" + "=" * 78)
    print("PART A1: 5-SURVEY OFF-AXIS HIDDEN-JET BOUNDS (49 Ic-BL, 61 Ib/c)")
    print("=" * 78)
    # Fixed benchmark points
    for lbl, k_p, Ej, d0, eB in [
        ("ISM canon (E=1e51, n=1,    eB=0.1)",  0, 1e51, 1.0,  0.1),
        ("ISM canon (E=1e51, n=1,    eB=0.01)", 0, 1e51, 1.0,  0.01),
        ("ISM canon (E=1e51, n=1,    eB=1e-3)", 0, 1e51, 1.0,  1e-3),
        ("ISM canon (E=1e51, n=1,    eB=1e-4)", 0, 1e51, 1.0,  1e-4),
        ("ISM low-n (E=1e51, n=0.01, eB=0.1)",  0, 1e51, 0.01, 0.1),
        ("ISM low-n (E=1e51, n=0.01, eB=0.01)", 0, 1e51, 0.01, 0.01),
        ("Wind      (E=1e51, A*=0.1, eB=0.01)", 2, 1e51, 0.1,  0.01),
        ("Wind      (E=1e51, A*=1.0, eB=0.01)", 2, 1e51, 1.0,  0.01),
    ]:
        pd = eval_pdet(icbl_t, icbl_nu, icbl_L, icbl_sl, Ej, d0, k=k_p, eps_B=eB)
        _, f95_0, f3s_0 = exact_bounds(pd, k_det=0)
        f50_1, f95_1, _ = exact_bounds(pd, k_det=1, det_idx=idx_tqv)
        print(f"  {lbl:37s} | Neff={np.sum(pd):4.1f}/49 | k=0 <{100*f95_0:4.1f}% (95%), <{100*f3s_0:4.1f}% (3s) | k=1(tqv) med={100*f50_1:4.1f}%, <{100*f95_1:4.1f}% (95%)")

    # Population-marginalized over empirical on-axis LGRB (E_jet, n) distribution
    logE_g = np.linspace(50.0, 52.0, 7)
    logn_g = np.linspace(-4.0, 2.0, 10)
    wE = norm.pdf(logE_g, 51.0, 0.5); wE /= np.sum(wE)
    wn = norm.pdf(logn_g, -0.5, 1.5); wn /= np.sum(wn)

    print("\n  --- Population-Marginalized ISM (k=0) Bounds (Empirical On-Axis LGRB Prior) ---")
    res_a1 = {}
    for eB in [0.1, 0.01, 1e-3, 1e-4]:
        pc = np.zeros(len(icbl_sl))
        pb = np.zeros(len(ibc_sl))
        for iE, lE in enumerate(logE_g):
            for jn, ln in enumerate(logn_g):
                w = wE[iE] * wn[jn]
                pc += w * eval_pdet(icbl_t, icbl_nu, icbl_L, icbl_sl, 10**lE, 10**ln, k=0, eps_B=eB)
                if eB in (0.1, 0.01):
                    pb += w * eval_pdet(ibc_t, ibc_nu, ibc_L, ibc_sl, 10**lE, 10**ln, k=0, eps_B=eB)
        neff = float(np.sum(pc)); blind = 1.0 - float(np.mean(pc))
        _, f95_0, f3s_0 = exact_bounds(pc, k_det=0, prior='uniform')
        _, f95_0j, _    = exact_bounds(pc, k_det=0, prior='jeffreys')
        f50_1, f95_1, f3s_1 = exact_bounds(pc, k_det=1, det_idx=idx_tqv, prior='uniform')
        res_a1[eB] = (neff, blind, f95_0, f95_0j, f3s_0, f50_1, f95_1)
        print(f"  ISM emp-marg eB={eB:5.0e}: Neff={neff:4.1f}/49 ({neff:.2f}), blind={100*blind:4.1f}% | "
              f"k=0 <{100*f95_0:4.1f}% [{100*f95_0:.2f}%] (95%U)/<{100*f95_0j:4.1f}% (95%J)/<{100*f3s_0:4.1f}% (3s) | "
              f"k=1(tqv) med={100*f50_1:4.1f}%, <{100*f95_1:4.1f}% (95%)")
        if eB in (0.1, 0.01):
            _, fb95, fb3s = exact_bounds(pb, k_det=0)
            print(f"    -> Ib/c (61 SNe, eB={eB:4.0e}): Neff={np.sum(pb):4.1f}/61, blind={100*(1-np.mean(pb)):4.1f}% | k=0 <{100*fb95:4.1f}% (95%), <{100*fb3s:4.1f}% (3s)")

    # Flux calibration systematic envelope (+/- 0.3 dex at eB=0.01)
    print("  --- Flux Calibration Systematic Envelope (+/- 0.3 dex at eB=0.01) ---")
    for sh in [-0.3, 0.0, +0.3]:
        pc = np.zeros(len(icbl_sl))
        for iE, lE in enumerate(logE_g):
            for jn, ln in enumerate(logn_g):
                pc += wE[iE] * wn[jn] * eval_pdet(icbl_t, icbl_nu, icbl_L, icbl_sl, 10**lE, 10**ln, k=0, eps_B=0.01, flux_scale=10**sh)
        _, f95_0, _ = exact_bounds(pc, k_det=0)
        _, f95_1, _ = exact_bounds(pc, k_det=1, det_idx=idx_tqv)
        print(f"    Flux shift {sh:+.1f} dex: Neff={np.sum(pc):4.1f}/49, blind={100*(1-np.mean(pc)):4.1f}% | k=0 <{100*f95_0:4.1f}% | k=1 <{100*f95_1:4.1f}%")

    # Wind (k=2) empirical marginalization
    print("  --- Population-Marginalized Wind (k=2) Bounds (log10 A* ~ N(-0.5, 1.0^2)) ---")
    logA_g = np.linspace(-2.5, 1.5, 7)
    wA = norm.pdf(logA_g, -0.5, 1.0); wA /= np.sum(wA)
    for eB in [0.1, 0.01, 1e-3]:
        pw = np.zeros(len(icbl_sl))
        for iE, lE in enumerate(logE_g):
            for jA, lA in enumerate(logA_g):
                pw += wE[iE] * wA[jA] * eval_pdet(icbl_t, icbl_nu, icbl_L, icbl_sl, 10**lE, 10**lA, k=2, eps_B=eB)
        _, f95_0, f3s_0 = exact_bounds(pw, k_det=0)
        _, f95_1, _     = exact_bounds(pw, k_det=1, det_idx=idx_tqv)
        print(f"    Wind emp-marg eB={eB:5.0e}: Neff={np.sum(pw):4.1f}/49, blind={100*(1-np.mean(pw)):4.1f}% | k=0 <{100*f95_0:4.1f}% (95%), <{100*f3s_0:4.1f}% (3s) | k=1 <{100*f95_1:4.1f}%")

    # Core assertions on Half A1
    assert 0.07 < res_a1[0.01][2] < 0.16, "Baseline eB=0.01 k=0 95% bound out of expected range"
    assert 0.12 < res_a1[0.01][6] < 0.25, "Baseline eB=0.01 k=1 95% bound out of expected range"
    assert res_a1[1e-4][1] > 0.65, "Low-eB blind spot must exceed 65%"
    print(f"  [Part A1 verified in {time.time() - t0:.2f} s]")


# =============================================================================
# MODULE A2: JET BREAKOUT BOUNDARY, EXTENDED CSM CHOKING & DURATION PLATEAU
# =============================================================================

def hgn18_ode_tB(L_j_tot, theta0_rad, R_star_cm, M_star_g):
    """Numerical integration of Harrison, Gottlieb & Nakar (2018) App. A.2 ODE (N_s=0.35)."""
    L_j = 0.5 * L_j_tot
    A_rho = M_star_g / (np.pi * R_star_cm)
    N_s = 0.35
    def dt_dz(z):
        rho_z2 = A_rho * max(1.0 - z / R_star_cm, 1e-6)**3
        Lt_half = N_s * (1.15 * L_j / (rho_z2 * (theta0_rad**4) * C_LIGHT**3))**(1.0 / 3.0)
        beta_h = Lt_half / (1.0 + Lt_half)
        return 1.0 / (C_LIGHT * beta_h)
    tb, _ = quad(dt_dz, 1e-4 * R_star_cm, 0.9999 * R_star_cm, limit=200)
    return tb

def hgn18_eq19_tB(L_j_tot, theta0_deg, R_star_cm, M_star_Msun):
    return 17.0 * (L_j_tot / 1e50)**(-1.0 / 3.0) * (theta0_deg / 10.0)**(4.0 / 3.0) * (R_star_cm / 1e11)**(2.0 / 3.0) * (M_star_Msun / 10.0)**(1.0 / 3.0)

def verify_halfA2():
    print("\n" + "=" * 78)
    print("PART A2: HGN18 BREAKOUT BOUNDARY, CSM CHOKING & DURATION PLATEAU")
    print("=" * 78)
    t_ode = hgn18_ode_tB(1e50, np.deg2rad(10.0), 1e11, 10.0 * M_SUN)
    t_eq  = hgn18_eq19_tB(1e50, 10.0, 1e11, 10.0)
    print(f"  HGN18 fiducial verification: ODE={t_ode:.2f} s vs Eq.(19)={t_eq:.2f} s (ratio={t_ode/t_eq:.3f})")
    assert abs(t_ode / t_eq - 1.0) < 0.06

    assert len(OPT_ICBL_CATALOG) == 50
    mej  = np.array([x[1] for x in OPT_ICBL_CATALOG])
    ek51 = np.array([x[2] for x in OPT_ICBL_CATALOG])
    print(f"  Empirical Ic-BL sample (N=50): M_ej med={np.median(mej):.2f} Msun (IQR {np.percentile(mej,25):.2f}-{np.percentile(mej,75):.2f}), "
          f"E_K med={np.median(ek51):.2f}e51 erg (IQR {np.percentile(ek51,25):.2f}-{np.percentile(ek51,75):.2f})")

    # Explicit Wolf-Rayet progenitor mapping (Schaerer & Maeder 1992 / Yoon 2017):
    M_star = mej + 2.0
    R_wc_Rsun = 10.0**(-0.663 + 0.58 * np.log10(M_star))
    R_wc_cm = R_wc_Rsun * R_SUN
    print(f"  WC/WO mapping (M_rem=2.0 Msun): M_* med={np.median(M_star):.2f} Msun, R_* med={np.median(R_wc_Rsun):.2f} Rsun ({np.median(R_wc_cm)/1e10:.2f}e10 cm)")

    for r_lbl, R_arr in [("Compact WC (SM92/Yoon17)", R_wc_cm),
                         ("Fiducial WR (R*=1.5 Rsun)", np.full_like(M_star, 1.5 * R_SUN)),
                         ("Inflated WR (R*=5.0 Rsun)", np.full_like(M_star, 5.0 * R_SUN))]:
        for th0, Lt in [(10.0, 1e49), (5.0, 1e50), (10.0, 1e50), (15.0, 1e50), (10.0, 1e51)]:
            if r_lbl != "Fiducial WR (R*=1.5 Rsun)" and th0 != 10.0:
                continue
            tbs = hgn18_eq19_tB(Lt, th0, R_arr, M_star)
            print(f"    {r_lbl:26s} th0={th0:4.0f}deg L={Lt:.0e}: t_B med={np.median(tbs):5.1f} s "
                  f"(16-84%: {np.percentile(tbs,16):4.1f}-{np.percentile(tbs,84):4.1f} s) | E_j,crit={Lt*np.median(tbs)/1e51:.2f}e51 erg")

    for t_eng in [10.0, 20.0, 50.0]:
        Lc_wc = 1e50 * (17.0 / t_eng)**3 * (R_wc_cm / 1e11)**2 * (M_star / 10.0)
        Lc_wr = 1e50 * (17.0 / t_eng)**3 * (1.5 * R_SUN / 1e11)**2 * (M_star / 10.0)
        print(f"  Critical L_j,tot (t_eng={t_eng:2.0f}s, th0=10deg): WC med={np.median(Lc_wc):.2e} | WR(1.5Rsun) med={np.median(Lc_wr):.2e} erg/s")

    # Nakar (2015) extended CSM choking time
    print("  Extended CSM choking time t_b,ext (Nakar 2015):")
    for nm, Liso, Mext, Rext in [
        ("GRB 060218 / SN 2006aj", 1e51, 0.01, 5e12),
        ("EP240414a / SN 2024gsa", 1e51, 0.03, 1e13),
        ("EP250827b",              5e50, 0.02, 1e13),
        ("EP250108a / SN 2025kg",  3e50, 0.05, 2e13),
        ("Bare WR (no ext CSM)",   3e51, 1e-4, 1e11),
    ]:
        tb_e = 200.0 * (Liso / 1e51)**(-0.5) * (Mext / 0.01)**0.5 * (Rext / 1e13)**0.5
        print(f"    {nm:24s}: t_b,ext = {tb_e:6.1f} s")

    # Duration-plateau inversion (Bromberg+13 & Lloyd-Ronning+26)
    print("  Duration-plateau inversion (N_choked / N_succ):")
    for lbl, tB, alpha, tmin in [
        ("Swift rest z>1 (LR+26: 15.8s)", 15.8, 1.7, 2.0),
        ("Swift rest z>1 (LR+26: 15.8s)", 15.8, 1.7, 5.0),
        ("Swift rest z>1 (LR+26: 15.8s)", 15.8, 2.0, 2.0),
        ("Swift obs (B+13: 7.9s)",         7.9, 1.7, 2.0),
        ("BATSE obs (B+13: 19.4s)",       19.4, 1.7, 2.0),
    ]:
        rat = (tB / tmin)**(alpha - 1.0) - 1.0
        print(f"    {lbl:30s} (alpha={alpha:.1f}, tmin={tmin:.0f}s): N_choked/N_succ={rat:4.2f}, f_esc={100/(1+rat):4.1f}%")
    assert 3.0 < (15.8 / 2.0)**0.7 - 1.0 < 3.5

    # Local volumetric consistency partition
    R_icbl = 3800.0
    fb_inv = 1.0 / (1.0 - math.cos(np.deg2rad(7.0)))
    R_lgrb_true = 1.0 * fb_inv
    print(f"  Volumetric partition (z~0): R_Ic-BL~{R_icbl:.0f}, R_LGRB,true~{R_lgrb_true:.0f} ({100*R_lgrb_true/R_icbl:.1f}%), "
          f"R_llGRB/EP~100-300 (2.6-7.9%), jetless Ic-BL~{100*(1-(R_lgrb_true+200)/R_icbl):.1f}% (75-92%)")


# =============================================================================
# MODULE B1 & B2: JOINT 35-BURST HIERARCHICAL BAYESIAN DECONVOLUTION,
#                 ZERO-LEAKAGE OOS VALIDATION, DONG+25 BIAS & INFO THEORY
# =============================================================================

def kpc_per_arcsec(z, H0=67.4, Om=0.315):
    dc_Mpc = (299792.458 / H0) * quad(lambda zp: 1.0 / math.sqrt(Om * (1.0 + zp)**3 + (1.0 - Om)), 0.0, z)[0]
    return (dc_Mpc / (1.0 + z)) * 1000.0 * (math.pi / (180.0 * 3600.0))

def DM_lcdm(z, H0=67.4, Om=0.315):
    dc = (299792.458 / H0) * quad(lambda zp: 1.0 / math.sqrt(Om * (1.0 + zp)**3 + (1.0 - Om)), 0.0, z)[0]
    return 5.0 * math.log10(dc * (1.0 + z) * 1e6) - 5.0

def A_lambda_over_AV(lam_um, law='SMC'):
    lam = np.clip(lam_um, 0.15, 5.0)
    if law == 'SMC':
        return np.where(lam <= 0.70, (0.55 / lam)**1.22, 0.80 * (0.65 / lam)**1.65)
    return np.where(lam <= 0.70, (0.55 / lam)**1.05, 0.82 * (0.65 / lam)**1.61)

def unpack_halfB():
    recs = []
    for row in HALFB_CATALOG:
        (g, yg, ysel, lcls, z, dmsn, dmsn_op, lamsn, dmkn, dmkn_op, lamkn, kndet,
         avz, avz_op, lssfr, ssfr_op, pcc, off, nh, fx, hiz) = row
        recs.append({
            'grb': g, 'y_group': yg, 'y_sel': ysel, 'l_cls': lcls, 'z': z,
            'sn_det': (yg == 'Group A'),
            'dM_SN': dmsn, 'dM_SN_op': dmsn_op, 'lam_SN': lamsn,
            'dM_KN': dmkn, 'dM_KN_op': dmkn_op, 'lam_KN': lamkn, 'kn_det': bool(kndet),
            'AV_z': avz, 'AV_z_op': avz_op, 'log_sSFR': lssfr, 'sSFR_op': ssfr_op,
            'Pcc': pcc, 'off_arcsec': off, 'R_kpc': (off * kpc_per_arcsec(z)) if off is not None else None,
            'NH_21': nh, 'FX11': fx, 'hiz_host': bool(hiz),
        })
    return recs

def fit_empirical_anchors(recs):
    grpA = [r for r in recs if r['y_group'] == 'Group A']
    sgrb = [r for r in recs if r['y_group'] == 'SGRBs']
    ssfr_A = np.array([r['log_sSFR'] for r in grpA if r['log_sSFR'] is not None])
    ssfr_S = np.array([r['log_sSFR'] for r in sgrb if r['log_sSFR'] is not None])
    r_A = np.array([math.log10(max(r['R_kpc'], 0.05)) for r in grpA if r['R_kpc'] is not None])
    r_S = np.array([math.log10(max(r['R_kpc'], 0.05)) for r in sgrb if r['R_kpc'] is not None])
    nh_A = np.array([math.log10(max(r['NH_21'], 0.1)) for r in grpA if r['NH_21'] is not None])
    nh_S = np.array([math.log10(max(r['NH_21'], 0.1)) for r in sgrb if r['NH_21'] is not None])
    fx_A = np.array([math.log10(max(r['FX11'], 0.003)) for r in grpA if r['FX11'] is not None])
    fx_S = np.array([math.log10(max(r['FX11'], 0.003)) for r in sgrb if r['FX11'] is not None])
    return {
        'ssfr_C': (float(np.mean(ssfr_A)), max(float(np.std(ssfr_A, ddof=1)), 0.35)),
        'ssfr_M': (float(np.mean(ssfr_S)), max(float(np.std(ssfr_S, ddof=1)), 0.70)),
        'ssfr_B': (-0.30, 0.85),
        'r_C':    (float(np.mean(r_A)),    max(float(np.std(r_A, ddof=1)), 0.55)),
        'r_M':    (float(np.mean(r_S)),    max(float(np.std(r_S, ddof=1)), 0.50)),
        'nh_C':   (float(np.mean(nh_A)),   max(float(np.std(nh_A, ddof=1)), 0.65)),
        'nh_M':   (float(np.mean(nh_S)),   max(float(np.std(nh_S, ddof=1)), 0.55)),
        'fx_C':   (float(np.mean(fx_A)),   max(float(np.std(fx_A, ddof=1)), 0.80)),
        'fx_M':   (float(np.mean(fx_S)),   max(float(np.std(fx_S, ddof=1)), 0.50)),
    }

def event_channel_logliks(rec, anchors, f_kn_faint=0.20, ext_law='SMC',
                          N_swift_trials=1000.0, use_hiz_flag=True, av_dark_frac=0.25,
                          include_fx11=False, treat_060614_kn=False):
    logL = np.zeros(4)
    if rec['sn_det']:
        return np.array([-30.0, 0.0, -30.0, -30.0])

    # 1. SN limit + dust extinction (Levan+26 LF: dM_intr ~ N(+0.20, 0.63^2); Pei92/CCM89)
    dM_sn = rec['dM_SN']
    R_lam = float(A_lambda_over_AV(rec.get('lam_SN') or 0.55, law=ext_law))
    if dM_sn is not None:
        av, av_op = rec['AV_z'], rec['AV_z_op']
        if av is not None and av_op == '=':
            av_g = np.linspace(max(0.0, av - 0.5), av + 0.5, 25)
            w_av = norm.pdf(av_g, av, max(0.15, 0.2 * av)); w_av /= np.sum(w_av)
        elif av is not None and av_op == '<':
            av_g = np.linspace(0.0, max(av, 0.02) + 0.6, 30)
            w_av = np.where(av_g <= max(av, 0.02), 0.95 / max(av, 0.02), 0.05 * np.exp(-(av_g - av) / 0.25) / 0.25)
            w_av /= np.sum(w_av)
        elif av is not None and av_op == '>':
            av_g = np.linspace(av, av + 8.0, 25)
            w_av = np.exp(-(av_g - av) / 2.5); w_av /= np.sum(w_av)
        else:
            av_g = np.linspace(0.0, 12.0, 60)
            if rec['NH_21'] is not None and rec['NH_21'] > 0.2:
                w_av = norm.pdf(np.log10(av_g + 0.05), np.log10(rec['NH_21'] / 18.0 + 0.05), 0.50)
            else:
                w_av = (1.0 - av_dark_frac) * np.exp(-av_g / 0.4) / 0.4 + av_dark_frac * np.exp(-av_g / 3.0) / 3.0
            w_av /= np.sum(w_av)
        p_hide = float(np.sum(w_av * norm.sf(dM_sn, loc=0.20 + R_lam * av_g, scale=0.63)))
        logL[1] += math.log(max(p_hide, 1e-6))
    else:
        logL[1] += math.log(0.95)

    if rec['AV_z'] is not None and rec['AV_z'] >= 1.2 and rec['AV_z_op'] in ('=', '>'):
        logL += np.array([math.log(0.08), math.log(0.40), math.log(0.35), math.log(0.25)])

    # 2. Kilonova constraint (AT2017gfo + Wollaeger+21 + faint-KN/NSBH mixture)
    is_kn = rec['kn_det'] or (treat_060614_kn and rec['grb'] == '060614')
    if is_kn:
        logL += np.array([math.log(0.80), math.log(0.002), math.log(0.002), math.log(0.002)])
    elif rec['dM_KN'] is not None and rec['dM_KN_op'] == '>' and rec['dM_KN'] > 0.0:
        R_kn = float(A_lambda_over_AV(rec.get('lam_KN') or 0.55, law=ext_law))
        av_kn = rec['AV_z'] if (rec['AV_z'] is not None and rec['AV_z_op'] == '=') else 0.05
        dM_eff = rec['dM_KN'] - R_kn * av_kn
        p_miss_M = (1.0 - f_kn_faint) * norm.sf(dM_eff, 0.0, 1.0) + f_kn_faint * norm.sf(dM_eff, 3.5, 1.0)
        logL[0] += math.log(max(p_miss_M, 1e-4))

    # 3. Host log10(sSFR_L)
    if rec['log_sSFR'] is not None:
        val, op = rec['log_sSFR'], rec['sSFR_op']
        for ch, key in [(0, 'ssfr_M'), (1, 'ssfr_C'), (2, 'ssfr_C'), (3, 'ssfr_B')]:
            mu, sig = anchors[key]
            logL[ch] += math.log(max(float(norm.cdf(val, mu, sig)), 1e-5)) if op == '<' else float(norm.logpdf(val, mu, sig))

    # 4. Physical host offset R_kpc: heavy-tailed Student-t (df=4, accommodates nuclear dynamical mergers
    #    like 191019A without Gaussian cliff); B_bg uses exact mixture marginal of M & C so R_kpc separates
    #    M vs C cleanly while P_cc alone governs physical-vs-background (zero double-counting!).
    if rec['R_kpc'] is not None:
        lr = math.log10(max(rec['R_kpc'], 0.05))
        lp_m = float(student_t.logpdf(lr, df=4, loc=anchors['r_M'][0], scale=anchors['r_M'][1]))
        lp_c = float(student_t.logpdf(lr, df=4, loc=anchors['r_C'][0], scale=anchors['r_C'][1]))
        lp_bg = float(logsumexp([lp_m - math.log(2.0), lp_c - math.log(2.0)]))
        logL += np.array([lp_m, lp_c, lp_c, lp_bg])

    # 5. Rest-frame X-ray absorbing column NH_21 (fluence-independent)
    if rec['NH_21'] is not None:
        lnh = math.log10(max(rec['NH_21'], 0.1))
        logL[0] += float(norm.logpdf(lnh, *anchors['nh_M']))
        logL[1] += float(norm.logpdf(lnh, *anchors['nh_C']))
        logL[2] += float(norm.logpdf(lnh, *anchors['nh_C']))
        logL[3] += float(norm.logpdf(lnh, 0.10, 0.70))

    if include_fx11 and rec['FX11'] is not None:
        lfx = math.log10(max(rec['FX11'], 0.003))
        logL[0] += float(norm.logpdf(lfx, *anchors['fx_M']))
        logL[1] += float(norm.logpdf(lfx, *anchors['fx_C']))
        logL[2] += float(norm.logpdf(lfx, *anchors['fx_C']))
        logL[3] += float(norm.logpdf(lfx, -0.90, 0.85))

    # 6. Strictly monotone likelihood-ratio P_cc model (Yang+26 N_trial=1000 random-sky calibration)
    if rec['Pcc'] is not None and rec['Pcc'] > 0:
        pcc = min(max(rec['Pcc'], 1e-5), 0.49)
        logL[0] += float(beta_dist.logpdf(pcc, 0.45, 12.0))
        logL[1] += float(beta_dist.logpdf(pcc, 0.35, 30.0))
        logL[2] += float(beta_dist.logpdf(pcc, 0.35, 30.0))
        logL[3] += math.log(10.0 * (N_swift_trials / 1000.0))
        if rec['off_arcsec'] is not None and rec['off_arcsec'] > 10.0:
            logL[3] += math.log(4.0)

    if use_hiz_flag and rec.get('hiz_host', False):
        logL[3] += math.log(25.0)

    return logL

def joint_deconvolve(logL_all, snless_mask, alpha_prior=None, n_mc=50000, seed=42):
    N, K = logL_all.shape
    if alpha_prior is None:
        alpha_prior = np.ones(K)
    pi_em = np.ones(K) / K
    for _ in range(200):
        lw = logL_all + np.log(np.maximum(pi_em, 1e-12))[None, :]
        lw -= logsumexp(lw, axis=1, keepdims=True)
        pi_em = np.maximum(np.sum(np.exp(lw), axis=0) + alpha_prior - 1.0, 1e-4)
        pi_em /= np.sum(pi_em)

    rng = np.random.default_rng(seed)
    n1 = int(0.7 * n_mc); n2 = n_mc - n1
    conc = np.maximum(pi_em * (N + 4.0), 0.8)
    pi_s = np.vstack([rng.dirichlet(conc, size=n1), rng.dirichlet(alpha_prior, size=n2)])
    log_q = np.logaddexp(math.log(0.7) + dirichlet.logpdf(pi_s.T, conc),
                         math.log(0.3) + dirichlet.logpdf(pi_s.T, alpha_prior))
    log_p = dirichlet.logpdf(pi_s.T, alpha_prior)

    L_sc = np.exp(logL_all - np.max(logL_all, axis=1, keepdims=True))
    log_lik = np.sum(np.log(np.maximum(pi_s @ L_sc.T, 1e-300)), axis=1)
    log_w = log_lik + log_p - log_q
    log_w -= logsumexp(log_w)
    w = np.exp(log_w)
    ess = float(1.0 / np.sum(w**2))

    pi_post = pi_s[rng.choice(n_mc, size=6000, p=w)]
    L_snl = L_sc[snless_mask]
    num = pi_post[:, None, :] * L_snl[None, :, :]
    resp = num / np.maximum(np.sum(num, axis=2, keepdims=True), 1e-300)
    ev_probs = np.mean(resp, axis=0)
    f_snl = np.mean(resp, axis=1)

    def sm(arr):
        q = np.percentile(arr, [2.5, 16.0, 50.0, 84.0, 97.5])
        return {'mean': float(np.mean(arr)), 'med': float(q[2]), 'ci68': (float(q[1]), float(q[3])), 'ci95': (float(q[0]), float(q[4]))}

    out = {'snless25': {}, 'phys_snless': {}, 'phys_all35': {}}
    for c, nm in enumerate(['M', 'C_obs', 'C_fail', 'B_bg']):
        out['snless25'][nm] = sm(f_snl[:, c])
    phys_s = np.maximum(f_snl[:, 0] + f_snl[:, 1] + f_snl[:, 2], 1e-12)
    for c, nm in enumerate(['M', 'C_obs', 'C_fail']):
        out['phys_snless'][nm] = sm(f_snl[:, c] / phys_s)
    out['phys_snless']['C_tot'] = sm((f_snl[:, 1] + f_snl[:, 2]) / phys_s)
    phys_a = np.maximum(pi_post[:, 0] + pi_post[:, 1] + pi_post[:, 2], 1e-12)
    for c, nm in enumerate(['M', 'C_norm', 'C_fail']):
        out['phys_all35'][nm] = sm(pi_post[:, c] / phys_a)
    return out, ev_probs, np.mean(pi_post, axis=0), ess

def verify_halfB():
    t0 = time.time()
    recs = unpack_halfB()
    assert len(recs) == 46
    anchors = fit_empirical_anchors(recs)

    print("\n" + "=" * 78)
    print("PART B1: JOINT 35-BURST HIERARCHICAL DECONVOLUTION (Yang+26 x Levan+26)")
    print("=" * 78)
    print("  Empirical Anchor Parameters (Group A N=10 vs SGRBs N=11):")
    for k in ['ssfr_C', 'ssfr_M', 'r_C', 'r_M', 'nh_C', 'nh_M', 'fx_C', 'fx_M']:
        print(f"    {k:7s}: mean={anchors[k][0]:+.2f}, std={anchors[k][1]:.2f}")

    lgrbs35 = [r for r in recs if r['y_group'] in ('Group A', 'Group B', 'Group C')]
    lgrbs35.sort(key=lambda r: (r['y_group'], r['z']))
    snless_mask = np.array([not r['sn_det'] for r in lgrbs35])
    snless25 = [r for r in lgrbs35 if not r['sn_det']]
    assert len(lgrbs35) == 35 and len(snless25) == 25

    logL35 = np.array([event_channel_logliks(r, anchors) for r in lgrbs35])
    summ, ev_probs, pi_mean, ess = joint_deconvolve(logL35, snless_mask)
    assert ess > 10000

    print(f"\n  1. All 25 apparent z<=0.35 SN-less Swift LGRBs (ESS={ess:.0f}):")
    for nm in ['M', 'C_obs', 'C_fail', 'B_bg']:
        s = summ['snless25'][nm]
        print(f"    f_{nm:6s} = {100*s['med']:5.1f}% ({25*s['mean']:4.1f} bursts | 68% CI [{100*s['ci68'][0]:4.1f}%, {100*s['ci68'][1]:4.1f}%], 95% CI [{100*s['ci95'][0]:4.1f}%, {100*s['ci95'][1]:4.1f}%])")
    print("  2. Physical z<=0.35 SN-less LGRBs (excluding background chance alignments B_bg):")
    for nm in ['M', 'C_obs', 'C_fail', 'C_tot']:
        s = summ['phys_snless'][nm]
        print(f"    f_{nm:6s}_phys = {100*s['med']:5.1f}% (68% CI [{100*s['ci68'][0]:4.1f}%, {100*s['ci68'][1]:4.1f}%], 95% CI [{100*s['ci95'][0]:4.1f}%, {100*s['ci95'][1]:4.1f}%])")
    print("  3. ALL physical z<=0.35 Swift LGRBs (10 Group A + physical Group B/C):")
    for nm in ['M', 'C_norm', 'C_fail']:
        s = summ['phys_all35'][nm]
        print(f"    pi_{nm:6s}_all = {100*s['med']:5.1f}% (68% CI [{100*s['ci68'][0]:4.1f}%, {100*s['ci68'][1]:4.1f}%], 95% CI [{100*s['ci95'][0]:4.1f}%, {100*s['ci95'][1]:4.1f}%])")

    print("\n  Event-by-Event Posteriors (N=25 SN-less Swift LGRBs, resolving Yang+26 vs Levan+26):")
    print(f"  {'GRB':8s} {'z':6s} {'Yang+26':17s} {'Levan+26':9s} | {'P(M)':6s} {'P(Cobs)':7s} {'P(Cfai)':7s} {'P(Bbg)':6s} | Winner")
    print("  " + "-" * 86)
    ch_names = ['M', 'C_obs', 'C_fail', 'B_bg']
    ev_map = {}
    for r, pr in zip(snless25, ev_probs):
        ev_map[r['grb']] = pr
        print(f"  {r['grb']:8s} {r['z']:6.4f} {r['y_sel']:17s} {r['l_cls']:9s} | "
              f"{pr[0]:6.3f} {pr[1]:7.3f} {pr[2]:7.3f} {pr[3]:6.3f} | {ch_names[int(np.argmax(pr))]}")

    # Assert key physical resolutions
    assert ev_map['211211A'][0] > 0.99
    assert ev_map['050724A'][0] > 0.95
    assert ev_map['191019A'][0] > 0.80, f"191019A P(M)={ev_map['191019A'][0]}"
    assert ev_map['111005A'][2] > 0.95, f"111005A P(C_fail)={ev_map['111005A'][2]}"
    assert ev_map['061021'][1] > 0.50,  f"061021 P(C_obs)={ev_map['061021'][1]}"
    assert ev_map['090417B'][1] > 0.70 and ev_map['130925A'][1] > 0.70
    assert ev_map['060912A'][3] > 0.60 and ev_map['220611A'][3] > 0.60 and ev_map['150424A'][3] > 0.70

    # Sensitivity sweeps
    print("\n  --- Sensitivity Sweeps (N=25 SN-less composition | physical M fraction) ---")
    for lbl, kw, ap in [
        ("Baseline (fKNf=0.2, SMC, N=1000)",       dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("Include 060614 KN cand (Yang+15)",       dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=True),  np.ones(4)),
        ("No faint-KN tail (fKNf=0.0)",            dict(f_kn_faint=0.00, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("High faint-KN tail (fKNf=0.5)",          dict(f_kn_faint=0.50, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("MW CCM89 extinction law",                dict(f_kn_faint=0.20, ext_law='MW',  N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("No underlying high-z host flag",         dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=False, include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("Include raw FX11 (fluence-confounded)",  dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=True,  treat_060614_kn=False), np.ones(4)),
        ("Higher look-elsewhere (N_trial=1500)",   dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1500.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.ones(4)),
        ("Sparse Jeffreys Dirichlet(0.5)",         dict(f_kn_faint=0.20, ext_law='SMC', N_swift_trials=1000.0, use_hiz_flag=True,  include_fx11=False, treat_060614_kn=False), np.full(4, 0.5)),
    ]:
        ll = np.array([event_channel_logliks(r, anchors, **kw) for r in lgrbs35])
        sm, _, _, _ = joint_deconvolve(ll, snless_mask, alpha_prior=ap, n_mc=25000)
        s25 = sm['snless25']
        print(f"    {lbl:39s}: M={100*s25['M']['med']:4.1f}% Cobs={100*s25['C_obs']['med']:4.1f}% "
              f"Cfai={100*s25['C_fail']['med']:4.1f}% Bbg={100*s25['B_bg']['med']:4.1f}% | M_phys={100*sm['phys_snless']['M']['med']:4.1f}%")

    # Zero-leakage out-of-sample tests
    print("\n  --- Zero-Leakage Out-of-Sample Tests (GRB 240825A & GRB 230307A) ---")
    oos_cases = [
        {'grb': '240825A(preJWST)', 'z': 0.659, 'sn_det': False, 'dM_SN': 0.90, 'dM_SN_op': '>', 'lam_SN': 0.374,
         'dM_KN': None, 'dM_KN_op': '', 'lam_KN': 0.55, 'kn_det': False, 'AV_z': 1.37, 'AV_z_op': '=',
         'log_sSFR': 0.60, 'sSFR_op': '=', 'Pcc': 0.002, 'off_arcsec': 0.10, 'R_kpc': 0.70, 'NH_21': 10.0, 'FX11': 0.30, 'hiz_host': False},
        {'grb': '230307A(w/KN)',    'z': 0.065, 'sn_det': False, 'dM_SN': 5.5,  'dM_SN_op': '>', 'lam_SN': 0.60,
         'dM_KN': 0.0,  'dM_KN_op': '=', 'lam_KN': 2.0,  'kn_det': True,  'AV_z': 0.05, 'AV_z_op': '<',
         'log_sSFR': 0.00, 'sSFR_op': '=', 'Pcc': 0.03,  'off_arcsec': 30.2, 'R_kpc': 38.9, 'NH_21': 0.3,  'FX11': 0.01, 'hiz_host': False},
        {'grb': '230307A(preKN)',   'z': 0.065, 'sn_det': False, 'dM_SN': 5.5,  'dM_SN_op': '>', 'lam_SN': 0.60,
         'dM_KN': None, 'dM_KN_op': '',  'lam_KN': 2.0,  'kn_det': False, 'AV_z': 0.05, 'AV_z_op': '<',
         'log_sSFR': 0.00, 'sSFR_op': '=', 'Pcc': 0.03,  'off_arcsec': 30.2, 'R_kpc': 38.9, 'NH_21': 0.3,  'FX11': 0.01, 'hiz_host': False},
    ]
    oos_res = {}
    for tc in oos_cases:
        lp = event_channel_logliks(tc, anchors) + np.log(pi_mean)
        pr = np.exp(lp - logsumexp(lp))
        oos_res[tc['grb']] = pr
        print(f"    OOS {tc['grb']:17s}: P(M)={pr[0]:.4f}, P(C_obs)={pr[1]:.4f}, P(C_fail)={pr[2]:.4f}, P(B_bg)={pr[3]:.4f}")
    assert oos_res['240825A(preJWST)'][1] > 0.75 and oos_res['240825A(preJWST)'][0] < 0.01
    assert oos_res['230307A(w/KN)'][0] > 0.99

    # Dong+25 (2506.22914) optical SN truncation bias & Cosmic R_M(z)/R_C(z)
    print("\n  --- Dong+25 (2506.22914) Optical SN Truncation Bias & Cosmic f_M(z) ---")
    p_det_z = {}
    for zv in [0.05, 0.15, 0.30, 0.50, 0.70, 1.00]:
        dm = DM_lcdm(zv)
        lam_r = 0.65 / (1.0 + zv)
        k_uv = max(0.0, 2.5 * (0.42 - lam_r) / 0.15)
        A_r = float(A_lambda_over_AV(lam_r, 'SMC')) * 0.4
        p_det = float(norm.cdf(24.0, loc=-19.1 + dm + k_uv + A_r, scale=0.80))
        p_det_z[zv] = p_det
        print(f"    z={zv:4.2f}: m_SN,med={-19.1+dm+k_uv+A_r:5.2f} -> P_det(R<24)={100*p_det:5.1f}%")
    assert p_det_z[0.15] > 0.99 and p_det_z[0.70] < 0.10 and p_det_z[1.00] < 0.01

    def psi_md14(z):
        return 0.015 * ((1.0 + z)**2.7) / (1.0 + ((1.0 + z) / 2.9)**5.6)
    def t_lb(z):
        return 14.51 * quad(lambda zp: 1.0 / ((1.0 + zp) * math.sqrt(0.315 * (1.0 + zp)**3 + 0.685)), 0.0, z)[0]
    zg = np.linspace(0.0, 10.0, 350)
    tlbg = np.array([t_lb(zv) for zv in zg])
    psig = np.array([psi_md14(zv) for zv in zg])
    def r_m(z):
        tz = t_lb(z); m = tlbg >= tz + 0.02
        return float(np.trapezoid(psig[m] / (tlbg[m] - tz), tlbg[m])) if np.sum(m) >= 2 else 0.0
    rm0, rc0 = r_m(0.0), psi_md14(0.0)
    fM_loc = summ['phys_all35']['M']['med']
    r0 = (fM_loc / (1.0 - fM_loc)) / ((r_m(0.2) / rm0) / ((psi_md14(0.2) * 1.2**0.5) / rc0))
    fM_z_map = {}
    for zv in [0.1, 0.2, 0.5, 1.0, 2.0, 3.0]:
        rat = r0 * (r_m(zv) / rm0) / ((psi_md14(zv) * ((1.0 + zv)**0.5)) / rc0)
        fM_z_map[zv] = rat / (1.0 + rat)
        print(f"    Cosmic z={zv:3.1f}: f_merger_LGRB(z) = {100*fM_z_map[zv]:4.1f}%")
    assert fM_z_map[0.1] > 2.0 * fM_z_map[2.0]

    # PART B2: Mutual Information, LOO ROC-AUC, and Wavelength/Depth Decision Thresholds
    print("\n" + "=" * 78)
    print("PART B2: MUTUAL INFORMATION I(C; X_k) [BITS], LOO ROC-AUC & DEPTH THRESHOLDS")
    print("=" * 78)
    pi_snl = np.array([summ['snless25'][c]['mean'] for c in ['M', 'C_obs', 'C_fail', 'B_bg']])
    pi_bin = np.array([0.5, 0.5])

    def mi_1d(mus, sigs, pi_v, lo, hi, df=None):
        x = np.linspace(lo, hi, 3000); dx = x[1] - x[0]
        if df is None:
            px_c = np.array([norm.pdf(x, m, s) for m, s in zip(mus, sigs)])
        else:
            px_c = np.array([student_t.pdf(x, df=df, loc=m, scale=s) for m, s in zip(mus, sigs)])
        px = np.sum(pi_v[:, None] * px_c, axis=0)
        return sum(float(np.sum(np.where(px_c[c] > 1e-300, pi_v[c] * px_c[c] * np.log2(np.maximum(px_c[c] / np.maximum(px, 1e-300), 1e-300)), 0.0)) * dx) for c in range(len(pi_v)))

    def mi_disc(mat, pi_v):
        px = np.sum(pi_v[:, None] * mat, axis=0)
        return sum(pi_v[c] * mat[c, m] * math.log2(mat[c, m] / px[m])
                   for c in range(len(pi_v)) for m in range(mat.shape[1]) if mat[c, m] > 1e-15 and px[m] > 1e-15)

    def loo_auc(feat_fn):
        pts = [(feat_fn(r), 1 if r['y_group'] == 'SGRBs' else 0)
               for r in recs if r['y_group'] in ('Group A', 'SGRBs') and feat_fn(r) is not None]
        scores, labels = [], []
        for i in range(len(pts)):
            tr = [pts[j] for j in range(len(pts)) if j != i]
            v0 = [x[0] for x in tr if x[1] == 0]; v1 = [x[0] for x in tr if x[1] == 1]
            llr = norm.logpdf(pts[i][0], np.mean(v1), max(np.std(v1, ddof=1), 0.25)) - norm.logpdf(pts[i][0], np.mean(v0), max(np.std(v0, ddof=1), 0.25))
            scores.append(llr); labels.append(pts[i][1])
        pos = [s for s, y in zip(scores, labels) if y == 1]
        neg = [s for s, y in zip(scores, labels) if y == 0]
        return float(np.mean([1.0 if p > n else (0.5 if p == n else 0.0) for p in pos for n in neg])), len(pts)

    # Multi-feature fluence-independent LOO ROC-AUC (sSFR + R_kpc + NH_21, zero T90/SN/KN)
    anc_recs = [r for r in recs if r['y_group'] in ('Group A', 'SGRBs')]
    sc_fi, lb_fi = [], []
    for i, rt in enumerate(anc_recs):
        anc_i = fit_empirical_anchors([anc_recs[j] for j in range(len(anc_recs)) if j != i])
        llr = 0.0
        if rt['log_sSFR'] is not None: llr += norm.logpdf(rt['log_sSFR'], *anc_i['ssfr_M']) - norm.logpdf(rt['log_sSFR'], *anc_i['ssfr_C'])
        if rt['R_kpc'] is not None:
            lr = math.log10(max(rt['R_kpc'], 0.05))
            llr += student_t.logpdf(lr, df=4, loc=anc_i['r_M'][0], scale=anc_i['r_M'][1]) - student_t.logpdf(lr, df=4, loc=anc_i['r_C'][0], scale=anc_i['r_C'][1])
        if rt['NH_21'] is not None: llr += norm.logpdf(math.log10(max(rt['NH_21'], 0.1)), *anc_i['nh_M']) - norm.logpdf(math.log10(max(rt['NH_21'], 0.1)), *anc_i['nh_C'])
        sc_fi.append(llr); lb_fi.append(1 if rt['y_group'] == 'SGRBs' else 0)
    auc_fi = float(np.mean([1.0 if p > n else (0.5 if p == n else 0.0)
                            for p in [s for s, y in zip(sc_fi, lb_fi) if y == 1]
                            for n in [s for s, y in zip(sc_fi, lb_fi) if y == 0]]))

    mi_nir_sn = mi_disc(np.array([[1., 0.], [0.01, 0.99]]), pi_bin)
    mi_opt_sn = mi_disc(np.array([[1., 0.], [0.20, 0.80]]), pi_bin)
    mi_nir_kn = mi_disc(np.array([[0.80, 0.20], [0.002, 0.998]]), pi_bin)
    auc_ssfr, n_ssfr = loo_auc(lambda r: r['log_sSFR'])
    auc_r,    n_r    = loo_auc(lambda r: math.log10(max(r['R_kpc'], 0.05)) if r['R_kpc'] is not None else None)
    auc_fx,   n_fx   = loo_auc(lambda r: math.log10(max(r['FX11'], 0.003)) if r['FX11'] is not None else None)
    auc_nh,   n_nh   = loo_auc(lambda r: math.log10(max(r['NH_21'], 0.1)) if r['NH_21'] is not None else None)

    rows = [
        ("NIR SN limit (K/F444W, 15-25d, dM>3)", mi_nir_sn, mi_disc(np.array([[1.,0.],[0.01,0.99],[1.,0.],[1.,0.]]), pi_snl), None, 0),
        ("Optical SN limit (r-band, unknown AV)", mi_opt_sn, mi_disc(np.array([[1.,0.],[0.20,0.80],[1.,0.],[1.,0.]]), pi_snl), None, 0),
        ("NIR KN search (J/K/F200W, 2-7d)",       mi_nir_kn, mi_disc(np.array([[0.80,0.20],[0.002,0.998],[0.002,0.998],[0.002,0.998]]), pi_snl), None, 0),
        ("Host log10(sSFR_L)",                    mi_1d([anchors['ssfr_M'][0], anchors['ssfr_C'][0]], [anchors['ssfr_M'][1], anchors['ssfr_C'][1]], pi_bin, -4, 3),
         mi_1d([anchors['ssfr_M'][0], anchors['ssfr_C'][0], anchors['ssfr_C'][0], anchors['ssfr_B'][0]], [anchors['ssfr_M'][1], anchors['ssfr_C'][1], anchors['ssfr_C'][1], anchors['ssfr_B'][1]], pi_snl, -4, 3), auc_ssfr, n_ssfr),
        ("11-hr X-ray flux log10(F_X,11) [caveat]", mi_1d([anchors['fx_M'][0], anchors['fx_C'][0]], [anchors['fx_M'][1], anchors['fx_C'][1]], pi_bin, -4.5, 3),
         mi_1d([anchors['fx_M'][0], anchors['fx_C'][0], anchors['fx_C'][0], -0.90], [anchors['fx_M'][1], anchors['fx_C'][1], anchors['fx_C'][1], 0.85], pi_snl, -4.5, 3), auc_fx, n_fx),
        ("Projected offset log10(R_kpc)",         mi_1d([anchors['r_M'][0], anchors['r_C'][0]], [anchors['r_M'][1], anchors['r_C'][1]], pi_bin, -2.5, 3, df=4),
         mi_1d([anchors['r_M'][0], anchors['r_C'][0], anchors['r_C'][0], 0.80], [anchors['r_M'][1], anchors['r_C'][1], anchors['r_C'][1], 0.80], pi_snl, -2.5, 3, df=4), auc_r, n_r),
        ("X-ray column log10(N_H,z)",             mi_1d([anchors['nh_M'][0], anchors['nh_C'][0]], [anchors['nh_M'][1], anchors['nh_C'][1]], pi_bin, -2.5, 3),
         mi_1d([anchors['nh_M'][0], anchors['nh_C'][0], anchors['nh_C'][0], 0.10], [anchors['nh_M'][1], anchors['nh_C'][1], anchors['nh_C'][1], 0.70], pi_snl, -2.5, 3), auc_nh, n_nh),
    ]
    for nm, m2, m4, auc, na in sorted(rows, key=lambda x: -x[1]):
        as_ = f"{auc:.3f} ({na})" if auc is not None else "photometric"
        print(f"  {nm:41s} | I_2={m2:.3f} bits | I_4={m4:.3f} bits | LOO AUC={as_}")
    print(f"  {'COMBINED Host+NH (fluence-indep, N=21)':41s} | --          | --          | LOO AUC={auc_fi:.3f} (21)")
    assert mi_nir_sn > 0.90 and mi_nir_sn > mi_opt_sn + 0.30
    assert auc_ssfr > 0.90 and auc_fi > 0.85

    print("\n  Observational Depth Thresholds to Exclude 95% of Obscured GRB-SNe (M_95=-17.64):")
    print(f"  {'z':5s} {'A_V':4s} | {'r(0.62um) 15-25d':17s} {'K(2.2um) 15-25d':17s} {'F444W(4.4um)':13s} | {'AT2017gfo K 3-5d'}")
    for zv in [0.10, 0.30, 0.66]:
        dm = DM_lcdm(zv)
        for av in [0.0, 1.5, 5.0]:
            mr = -17.64 + dm + float(A_lambda_over_AV(0.62 / (1 + zv), 'SMC')) * av
            mk = -17.64 + dm + float(A_lambda_over_AV(2.20 / (1 + zv), 'SMC')) * av
            m4 = -17.64 + dm + float(A_lambda_over_AV(4.40 / (1 + zv), 'SMC')) * av
            mkn = -15.5 + dm + float(A_lambda_over_AV(2.20 / (1 + zv), 'SMC')) * av
            print(f"  {zv:5.2f} {av:4.1f} | {mr:17.1f} {mk:17.1f} {m4:13.1f} | {mkn:.1f} (1sig:{mkn+1.0:.1f})")
    print(f"  [Parts B1+B2 verified in {time.time() - t0:.2f} s]")


if __name__ == '__main__':
    t_start = time.time()
    verify_halfA1()
    verify_halfA2()
    verify_halfB()
    print("\n" + "=" * 78)
    print(f"ALL PC-003191 ASSERTIONS PASSED CLEANLY (total wall time: {time.time() - t_start:.2f} s)")
    print("=" * 78)
