#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-6691 (PC-006691):
"Constraining gluon exchange, open charm, and possible pentaquarks in near-threshold
J/psi photoproduction"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network or external file I/O.
Reproduces every mathematical identity, published benchmark, coupled-channel discontinuity
bound, unitary pentaquark pole-residue bound, GFF systematic error budget, deuteron
isospin bound, and 12-helicity phase-sensitive polarization prediction in SOLUTION.md.
"""

import json
import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize

T_START = time.time()

# ==============================================================================
# 0. VERBATIM 2026 PUBLISHED WORLD DATASET (173 free-proton + 22 deuteron pts)
#    Sources:
#      - GlueX 2023 (PRC 108, 025201, arXiv:2304.03845): 18 tot + 27 diff (19.5% scale)
#      - J/psi-007 2023 (Nature 615, 813, arXiv:2207.05212; Zenodo 8302620): 97 diff (4.0% scale)
#      - CLAS12 2026 free-p (PRC 113, 065203, arXiv:2602.22128): 10 tot + 21 diff (11.198% scale)
#      - CLAS12 2026 deuteron bound-p/n (arXiv:2609.03579): 6+5 tot + 6+5 diff (20.23% common omega_c)
# ==============================================================================
DATA = json.loads('{"gluex_tot":[{"E_low":8.2,"E_high":8.38,"E":8.29,"val":0.043,"stat":0.012,"syst":0.027},{"E_low":8.38,"E_high":8.56,"E":8.47,"val":0.136,"stat":0.022,"syst":0.026},{"E_low":8.56,"E_high":8.74,"E":8.65,"val":0.249,"stat":0.029,"syst":0.029},{"E_low":8.74,"E_high":8.92,"E":8.83,"val":0.326,"stat":0.048,"syst":0.016},{"E_low":8.92,"E_high":9.1,"E":9.01,"val":0.206,"stat":0.059,"syst":0.056},{"E_low":9.1,"E_high":9.28,"E":9.19,"val":0.2,"stat":0.06,"syst":0.018},{"E_low":9.28,"E_high":9.46,"E":9.37,"val":0.489,"stat":0.087,"syst":0.019},{"E_low":9.46,"E_high":9.64,"E":9.55,"val":0.71,"stat":0.134,"syst":0.064},{"E_low":9.64,"E_high":9.82,"E":9.73,"val":0.507,"stat":0.08,"syst":0.019},{"E_low":9.82,"E_high":10.0,"E":9.91,"val":0.683,"stat":0.1,"syst":0.116},{"E_low":10.0,"E_high":10.18,"E":10.09,"val":0.829,"stat":0.119,"syst":0.064},{"E_low":10.18,"E_high":10.36,"E":10.27,"val":0.848,"stat":0.123,"syst":0.059},{"E_low":10.36,"E_high":10.54,"E":10.45,"val":1.321,"stat":0.193,"syst":0.067},{"E_low":10.54,"E_high":10.72,"E":10.63,"val":0.981,"stat":0.134,"syst":0.104},{"E_low":10.72,"E_high":10.9,"E":10.81,"val":1.151,"stat":0.14,"syst":0.051},{"E_low":10.9,"E_high":11.08,"E":10.99,"val":1.114,"stat":0.126,"syst":0.034},{"E_low":11.08,"E_high":11.26,"E":11.17,"val":1.594,"stat":0.208,"syst":0.144},{"E_low":11.26,"E_high":11.44,"E":11.35,"val":1.791,"stat":0.344,"syst":0.026}],"gluex_diff":[{"t_low":0.77,"t_high":1.0,"abst":0.92,"E":9.14,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.313,"stat":0.092,"syst":0.12},{"t_low":1.0,"t_high":1.5,"abst":1.25,"E":8.96,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.17,"stat":0.018,"syst":0.008},{"t_low":1.5,"t_high":2.0,"abst":1.72,"E":8.8,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.097,"stat":0.01,"syst":0.04},{"t_low":2.0,"t_high":2.5,"abst":2.24,"E":8.77,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.045,"stat":0.007,"syst":0.003},{"t_low":2.5,"t_high":3.5,"abst":2.94,"E":8.78,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.018,"stat":0.003,"syst":0.009},{"t_low":3.5,"t_high":4.5,"abst":3.92,"E":8.95,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.03,"stat":0.006,"syst":0.004},{"t_low":4.5,"t_high":5.75,"abst":4.95,"E":9.1,"E_bin_avg":8.93,"E_low":8.2,"E_high":9.28,"val":0.033,"stat":0.013,"syst":0.012},{"t_low":0.49,"t_high":0.77,"abst":0.69,"E":10.0,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.813,"stat":0.088,"syst":0.092},{"t_low":0.77,"t_high":1.0,"abst":0.87,"E":9.85,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.499,"stat":0.061,"syst":0.016},{"t_low":1.0,"t_high":1.5,"abst":1.21,"E":9.83,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.401,"stat":0.037,"syst":0.01},{"t_low":1.5,"t_high":2.0,"abst":1.71,"E":9.83,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.231,"stat":0.027,"syst":0.006},{"t_low":2.0,"t_high":2.5,"abst":2.24,"E":9.82,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.12,"stat":0.021,"syst":0.007},{"t_low":2.5,"t_high":3.5,"abst":2.97,"E":9.84,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.075,"stat":0.011,"syst":0.005},{"t_low":3.5,"t_high":4.5,"abst":3.89,"E":9.86,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.026,"stat":0.008,"syst":0.006},{"t_low":4.5,"t_high":5.75,"abst":5.06,"E":9.76,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.019,"stat":0.005,"syst":0.002},{"t_low":5.75,"t_high":8.1,"abst":6.37,"E":9.93,"E_bin_avg":9.86,"E_low":9.28,"E_high":10.36,"val":0.009,"stat":0.004,"syst":0.003},{"t_low":0.35,"t_high":0.49,"abst":0.46,"E":10.96,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":1.611,"stat":0.187,"syst":0.139},{"t_low":0.49,"t_high":0.77,"abst":0.6,"E":10.87,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":1.15,"stat":0.084,"syst":0.109},{"t_low":0.77,"t_high":1.0,"abst":0.88,"E":10.85,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":1.015,"stat":0.089,"syst":0.023},{"t_low":1.0,"t_high":1.5,"abst":1.18,"E":10.86,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.529,"stat":0.042,"syst":0.023},{"t_low":1.5,"t_high":2.0,"abst":1.69,"E":10.86,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.242,"stat":0.029,"syst":0.008},{"t_low":2.0,"t_high":2.5,"abst":2.24,"E":10.83,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.17,"stat":0.025,"syst":0.003},{"t_low":2.5,"t_high":3.5,"abst":2.87,"E":10.82,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.072,"stat":0.012,"syst":0.008},{"t_low":3.5,"t_high":4.5,"abst":3.92,"E":10.81,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.051,"stat":0.009,"syst":0.002},{"t_low":4.5,"t_high":5.75,"abst":4.93,"E":10.78,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.016,"stat":0.005,"syst":0.001},{"t_low":5.75,"t_high":8.1,"abst":6.97,"E":10.7,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.0058,"stat":0.0026,"syst":0.0008},{"t_low":8.1,"t_high":10.3,"abst":8.36,"E":10.7,"E_bin_avg":10.82,"E_low":10.36,"E_high":11.44,"val":0.0047,"stat":0.0024,"syst":0.0002}],"jpsi007_diff":[{"setting":1,"E_low":9.85,"E_high":10.0,"E":9.92,"abst":0.63,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.724,"stat":0.167,"syst":0.051,"tot":0.175},{"setting":1,"E_low":9.85,"E_high":10.0,"E":9.93,"abst":0.73,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.349,"stat":0.162,"syst":0.05,"tot":0.169},{"setting":1,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":0.6,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.918,"stat":0.136,"syst":0.014,"tot":0.137},{"setting":1,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":0.7,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.505,"stat":0.155,"syst":0.024,"tot":0.157},{"setting":1,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":0.8,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.44,"stat":0.17,"syst":0.006,"tot":0.17},{"setting":1,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":0.9,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.4,"val":0.372,"stat":0.192,"syst":0.044,"tot":0.197},{"setting":1,"E_low":10.0,"E_high":10.15,"E":10.07,"abst":1.05,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.6,"val":0.649,"stat":0.189,"syst":0.066,"tot":0.2},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":0.57,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.738,"stat":0.108,"syst":0.002,"tot":0.108},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":0.67,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.885,"stat":0.15,"syst":0.023,"tot":0.152},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":0.77,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":1.071,"stat":0.194,"syst":0.021,"tot":0.195},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":0.87,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.4,"val":0.75,"stat":0.2,"syst":0.044,"tot":0.205},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.22,"abst":0.97,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.5,"val":0.551,"stat":0.204,"syst":0.028,"tot":0.206},{"setting":1,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":1.12,"abs_t_tmin_low":0.5,"abs_t_tmin_high":0.7,"val":0.248,"stat":0.121,"syst":0.012,"tot":0.122},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":0.54,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.975,"stat":0.12,"syst":0.034,"tot":0.125},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":0.64,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.602,"stat":0.128,"syst":0.033,"tot":0.132},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":0.74,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.607,"stat":0.15,"syst":0.01,"tot":0.15},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":0.84,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.4,"val":0.443,"stat":0.158,"syst":0.043,"tot":0.163},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":0.94,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.5,"val":0.491,"stat":0.183,"syst":0.025,"tot":0.185},{"setting":1,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":1.09,"abs_t_tmin_low":0.5,"abs_t_tmin_high":0.7,"val":0.38,"stat":0.124,"syst":0.019,"tot":0.125},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.56,"abst":0.51,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.971,"stat":0.144,"syst":0.035,"tot":0.148},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.56,"abst":0.61,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.77,"stat":0.164,"syst":0.043,"tot":0.169},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.55,"abst":0.71,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.719,"stat":0.188,"syst":0.022,"tot":0.189},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.55,"abst":0.81,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.4,"val":1.064,"stat":0.244,"syst":0.088,"tot":0.259},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.55,"abst":0.91,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.5,"val":0.437,"stat":0.206,"syst":0.043,"tot":0.21},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.55,"abst":1.06,"abs_t_tmin_low":0.5,"abs_t_tmin_high":0.7,"val":0.584,"stat":0.161,"syst":0.027,"tot":0.163},{"setting":1,"E_low":10.45,"E_high":10.6,"E":10.54,"abst":1.26,"abs_t_tmin_low":0.7,"abs_t_tmin_high":0.9,"val":0.22,"stat":0.131,"syst":0.038,"tot":0.136},{"setting":2,"E_low":9.1,"E_high":9.25,"E":9.17,"abst":0.87,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.227,"stat":0.061,"syst":0.02,"tot":0.064},{"setting":2,"E_low":9.1,"E_high":9.25,"E":9.18,"abst":0.96,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.257,"stat":0.111,"syst":0.01,"tot":0.112},{"setting":2,"E_low":9.1,"E_high":9.25,"E":9.18,"abst":1.06,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.387,"stat":0.162,"syst":0.031,"tot":0.165},{"setting":2,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":0.8,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.232,"stat":0.047,"syst":0.017,"tot":0.05},{"setting":2,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":0.92,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.25,"val":0.312,"stat":0.061,"syst":0.012,"tot":0.062},{"setting":2,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":1.07,"abs_t_tmin_low":0.25,"abs_t_tmin_high":0.4,"val":0.131,"stat":0.069,"syst":0.011,"tot":0.07},{"setting":2,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":1.25,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.6,"val":0.326,"stat":0.128,"syst":0.03,"tot":0.131},{"setting":2,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":0.75,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.405,"stat":0.056,"syst":0.009,"tot":0.056},{"setting":2,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":0.85,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.402,"stat":0.075,"syst":0.004,"tot":0.075},{"setting":2,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":0.95,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.46,"stat":0.092,"syst":0.019,"tot":0.094},{"setting":2,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":1.1,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.5,"val":0.395,"stat":0.073,"syst":0.022,"tot":0.076},{"setting":2,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":1.3,"abs_t_tmin_low":0.5,"abs_t_tmin_high":0.7,"val":0.409,"stat":0.119,"syst":0.042,"tot":0.126},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":0.71,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.525,"stat":0.073,"syst":0.009,"tot":0.074},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":0.81,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.575,"stat":0.093,"syst":0.013,"tot":0.094},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":0.91,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.49,"stat":0.1,"syst":0.028,"tot":0.104},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.03,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.45,"val":0.39,"stat":0.084,"syst":0.025,"tot":0.087},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.18,"abs_t_tmin_low":0.45,"abs_t_tmin_high":0.6,"val":0.361,"stat":0.104,"syst":0.013,"tot":0.105},{"setting":2,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.36,"abs_t_tmin_low":0.6,"abs_t_tmin_high":0.8,"val":0.29,"stat":0.11,"syst":0.018,"tot":0.112},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":0.67,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.1,"val":0.691,"stat":0.114,"syst":0.03,"tot":0.118},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":0.77,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.2,"val":0.46,"stat":0.119,"syst":0.01,"tot":0.12},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":0.87,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.3,"val":0.601,"stat":0.141,"syst":0.011,"tot":0.141},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":0.99,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.45,"val":0.358,"stat":0.106,"syst":0.017,"tot":0.107},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":1.17,"abs_t_tmin_low":0.45,"abs_t_tmin_high":0.65,"val":0.344,"stat":0.106,"syst":0.008,"tot":0.107},{"setting":2,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":1.43,"abs_t_tmin_low":0.65,"abs_t_tmin_high":1.0,"val":0.194,"stat":0.091,"syst":0.012,"tot":0.092},{"setting":2,"E_low":9.85,"E_high":10.0,"E":9.93,"abst":0.68,"abs_t_tmin_low":0.0,"abs_t_tmin_high":0.2,"val":0.75,"stat":0.152,"syst":0.06,"tot":0.163},{"setting":2,"E_low":9.85,"E_high":10.0,"E":9.93,"abst":0.88,"abs_t_tmin_low":0.2,"abs_t_tmin_high":0.4,"val":0.573,"stat":0.14,"syst":0.048,"tot":0.148},{"setting":2,"E_low":9.85,"E_high":10.0,"E":9.93,"abst":1.1,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.65,"val":0.437,"stat":0.136,"syst":0.022,"tot":0.138},{"setting":3,"E_low":8.7,"E_high":8.9,"E":8.8,"abst":1.93,"abs_t_tmin_low":0.75,"abs_t_tmin_high":1.1,"val":0.156,"stat":0.056,"syst":0.021,"tot":0.06},{"setting":3,"E_low":8.9,"E_high":9.1,"E":9.0,"abst":2.24,"abs_t_tmin_low":1.15,"abs_t_tmin_high":1.55,"val":0.069,"stat":0.032,"syst":0.011,"tot":0.034},{"setting":3,"E_low":8.9,"E_high":9.1,"E":9.0,"abst":2.64,"abs_t_tmin_low":1.55,"abs_t_tmin_high":1.95,"val":0.031,"stat":0.031,"syst":0.005,"tot":0.031},{"setting":3,"E_low":9.1,"E_high":9.25,"E":9.18,"abst":2.34,"abs_t_tmin_low":1.3,"abs_t_tmin_high":1.8,"val":0.053,"stat":0.039,"syst":0.008,"tot":0.04},{"setting":3,"E_low":9.1,"E_high":9.25,"E":9.17,"abst":2.87,"abs_t_tmin_low":1.8,"abs_t_tmin_high":2.35,"val":0.051,"stat":0.033,"syst":0.005,"tot":0.033},{"setting":3,"E_low":9.25,"E_high":9.4,"E":9.32,"abst":2.61,"abs_t_tmin_low":1.6,"abs_t_tmin_high":2.15,"val":0.086,"stat":0.039,"syst":0.007,"tot":0.04},{"setting":3,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":3.15,"abs_t_tmin_low":2.15,"abs_t_tmin_high":2.7,"val":0.064,"stat":0.036,"syst":0.01,"tot":0.037},{"setting":3,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":2.73,"abs_t_tmin_low":1.8,"abs_t_tmin_high":2.3,"val":0.047,"stat":0.04,"syst":0.006,"tot":0.04},{"setting":3,"E_low":9.4,"E_high":9.55,"E":9.47,"abst":3.29,"abs_t_tmin_low":2.3,"abs_t_tmin_high":2.95,"val":0.036,"stat":0.025,"syst":0.004,"tot":0.025},{"setting":3,"E_low":9.55,"E_high":9.7,"E":9.62,"abst":2.99,"abs_t_tmin_low":2.1,"abs_t_tmin_high":2.6,"val":0.089,"stat":0.043,"syst":0.015,"tot":0.045},{"setting":3,"E_low":9.55,"E_high":9.7,"E":9.62,"abst":3.54,"abs_t_tmin_low":2.6,"abs_t_tmin_high":3.25,"val":0.03,"stat":0.022,"syst":0.003,"tot":0.022},{"setting":3,"E_low":9.7,"E_high":9.85,"E":9.77,"abst":3.18,"abs_t_tmin_low":2.3,"abs_t_tmin_high":2.9,"val":0.021,"stat":0.029,"syst":0.002,"tot":0.029},{"setting":3,"E_low":9.7,"E_high":9.85,"E":9.77,"abst":3.76,"abs_t_tmin_low":2.9,"abs_t_tmin_high":3.45,"val":0.025,"stat":0.021,"syst":0.001,"tot":0.021},{"setting":3,"E_low":9.85,"E_high":10.0,"E":9.92,"abst":3.33,"abs_t_tmin_low":2.5,"abs_t_tmin_high":3.05,"val":0.074,"stat":0.048,"syst":0.008,"tot":0.049},{"setting":3,"E_low":9.85,"E_high":10.0,"E":9.93,"abst":3.92,"abs_t_tmin_low":3.05,"abs_t_tmin_high":3.7,"val":0.01,"stat":0.015,"syst":0.001,"tot":0.015},{"setting":3,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":3.67,"abs_t_tmin_low":2.85,"abs_t_tmin_high":3.45,"val":0.014,"stat":0.023,"syst":0.003,"tot":0.023},{"setting":3,"E_low":10.0,"E_high":10.15,"E":10.08,"abst":4.29,"abs_t_tmin_low":3.45,"abs_t_tmin_high":4.1,"val":0.019,"stat":0.016,"syst":0.001,"tot":0.016},{"setting":3,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":4.49,"abs_t_tmin_low":3.7,"abs_t_tmin_high":4.3,"val":0.002,"stat":0.009,"syst":0.001,"tot":0.009},{"setting":3,"E_low":10.3,"E_high":10.45,"E":10.39,"abst":4.25,"abs_t_tmin_low":3.55,"abs_t_tmin_high":4.0,"val":0.073,"stat":0.058,"syst":0.017,"tot":0.061},{"setting":3,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":4.74,"abs_t_tmin_low":4.0,"abs_t_tmin_high":4.55,"val":0.027,"stat":0.023,"syst":0.004,"tot":0.024},{"setting":3,"E_low":10.45,"E_high":10.6,"E":10.53,"abst":4.54,"abs_t_tmin_low":3.8,"abs_t_tmin_high":4.4,"val":0.014,"stat":0.034,"syst":0.003,"tot":0.034},{"setting":4,"E_low":9.1,"E_high":9.25,"E":9.18,"abst":0.98,"abs_t_tmin_low":0.1,"abs_t_tmin_high":0.25,"val":0.415,"stat":0.285,"syst":0.042,"tot":0.288},{"setting":4,"E_low":9.1,"E_high":9.25,"E":9.18,"abst":1.13,"abs_t_tmin_low":0.25,"abs_t_tmin_high":0.4,"val":0.295,"stat":0.21,"syst":0.032,"tot":0.212},{"setting":4,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":1.02,"abs_t_tmin_low":0.15,"abs_t_tmin_high":0.4,"val":0.403,"stat":0.14,"syst":0.045,"tot":0.147},{"setting":4,"E_low":9.25,"E_high":9.4,"E":9.32,"abst":1.28,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.65,"val":0.221,"stat":0.089,"syst":0.013,"tot":0.09},{"setting":4,"E_low":9.25,"E_high":9.4,"E":9.33,"abst":1.54,"abs_t_tmin_low":0.65,"abs_t_tmin_high":0.95,"val":0.269,"stat":0.1,"syst":0.026,"tot":0.103},{"setting":4,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":1.14,"abs_t_tmin_low":0.3,"abs_t_tmin_high":0.6,"val":0.417,"stat":0.114,"syst":0.027,"tot":0.117},{"setting":4,"E_low":9.4,"E_high":9.55,"E":9.48,"abst":1.44,"abs_t_tmin_low":0.6,"abs_t_tmin_high":0.9,"val":0.173,"stat":0.067,"syst":0.02,"tot":0.07},{"setting":4,"E_low":9.4,"E_high":9.55,"E":9.47,"abst":1.75,"abs_t_tmin_low":0.9,"abs_t_tmin_high":1.2,"val":0.124,"stat":0.071,"syst":0.017,"tot":0.073},{"setting":4,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.2,"abs_t_tmin_low":0.4,"abs_t_tmin_high":0.7,"val":0.389,"stat":0.132,"syst":0.028,"tot":0.135},{"setting":4,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.54,"abs_t_tmin_low":0.7,"abs_t_tmin_high":1.1,"val":0.25,"stat":0.061,"syst":0.01,"tot":0.062},{"setting":4,"E_low":9.55,"E_high":9.7,"E":9.63,"abst":1.97,"abs_t_tmin_low":1.1,"abs_t_tmin_high":1.55,"val":0.095,"stat":0.047,"syst":0.009,"tot":0.048},{"setting":4,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":1.43,"abs_t_tmin_low":0.65,"abs_t_tmin_high":1.0,"val":0.298,"stat":0.087,"syst":0.015,"tot":0.089},{"setting":4,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":1.78,"abs_t_tmin_low":1.0,"abs_t_tmin_high":1.35,"val":0.101,"stat":0.047,"syst":0.005,"tot":0.047},{"setting":4,"E_low":9.7,"E_high":9.85,"E":9.78,"abst":2.15,"abs_t_tmin_low":1.35,"abs_t_tmin_high":1.75,"val":0.043,"stat":0.041,"syst":0.007,"tot":0.042},{"setting":4,"E_low":9.85,"E_high":10.0,"E":9.92,"abst":1.71,"abs_t_tmin_low":0.9,"abs_t_tmin_high":1.4,"val":0.102,"stat":0.049,"syst":0.016,"tot":0.051},{"setting":4,"E_low":9.85,"E_high":10.0,"E":9.92,"abst":2.27,"abs_t_tmin_low":1.4,"abs_t_tmin_high":2.05,"val":0.106,"stat":0.04,"syst":0.01,"tot":0.041},{"setting":4,"E_low":10.0,"E_high":10.15,"E":10.07,"abst":1.75,"abs_t_tmin_low":0.95,"abs_t_tmin_high":1.5,"val":0.325,"stat":0.086,"syst":0.009,"tot":0.086},{"setting":4,"E_low":10.0,"E_high":10.15,"E":10.07,"abst":2.35,"abs_t_tmin_low":1.5,"abs_t_tmin_high":2.2,"val":0.116,"stat":0.041,"syst":0.014,"tot":0.043},{"setting":4,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":1.99,"abs_t_tmin_low":1.2,"abs_t_tmin_high":1.8,"val":0.213,"stat":0.074,"syst":0.017,"tot":0.076},{"setting":4,"E_low":10.15,"E_high":10.3,"E":10.23,"abst":2.61,"abs_t_tmin_low":1.8,"abs_t_tmin_high":2.45,"val":0.097,"stat":0.042,"syst":0.003,"tot":0.042},{"setting":4,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":2.11,"abs_t_tmin_low":1.35,"abs_t_tmin_high":1.95,"val":0.167,"stat":0.085,"syst":0.005,"tot":0.085},{"setting":4,"E_low":10.3,"E_high":10.45,"E":10.38,"abst":2.73,"abs_t_tmin_low":1.95,"abs_t_tmin_high":2.6,"val":0.043,"stat":0.034,"syst":0.002,"tot":0.034},{"setting":4,"E_low":10.45,"E_high":10.6,"E":10.55,"abst":2.52,"abs_t_tmin_low":1.7,"abs_t_tmin_high":2.55,"val":0.06,"stat":0.046,"syst":0.009,"tot":0.046}],"clas12_tot":[{"E_low":8.2,"E_high":8.65,"E":8.45,"E_sd":0.13,"val":0.107,"stat":0.037,"syst":0.031},{"E_low":8.65,"E_high":8.9,"E":8.78,"E_sd":0.07,"val":0.146,"stat":0.051,"syst":0.037},{"E_low":8.9,"E_high":9.05,"E":8.97,"E_sd":0.04,"val":0.28,"stat":0.076,"syst":0.08},{"E_low":9.05,"E_high":9.2,"E":9.13,"E_sd":0.04,"val":0.373,"stat":0.081,"syst":0.07},{"E_low":9.2,"E_high":9.5,"E":9.36,"E_sd":0.09,"val":0.456,"stat":0.06,"syst":0.11},{"E_low":9.5,"E_high":9.7,"E":9.6,"E_sd":0.06,"val":0.526,"stat":0.078,"syst":0.116},{"E_low":9.7,"E_high":10.0,"E":9.82,"E_sd":0.07,"val":0.783,"stat":0.083,"syst":0.153},{"E_low":10.0,"E_high":10.2,"E":10.08,"E_sd":0.07,"val":1.05,"stat":0.106,"syst":0.181},{"E_low":10.2,"E_high":10.4,"E":10.29,"E_sd":0.06,"val":1.233,"stat":0.159,"syst":0.312},{"E_low":10.4,"E_high":10.6,"E":10.52,"E_sd":0.06,"val":1.22,"stat":0.363,"syst":0.405}],"clas12_diff":[{"t_low":0.77,"t_high":1.0,"abst":0.9,"abst_sd":0.06,"E":8.95,"E_sd":0.26,"E_low":8.2,"E_high":9.28,"val":0.473,"stat":0.316,"syst":0.225},{"t_low":1.0,"t_high":1.5,"abst":1.24,"abst_sd":0.14,"E":8.92,"E_sd":0.26,"E_low":8.2,"E_high":9.28,"val":0.221,"stat":0.054,"syst":0.044},{"t_low":1.5,"t_high":2.0,"abst":1.7,"abst_sd":0.14,"E":8.88,"E_sd":0.27,"E_low":8.2,"E_high":9.28,"val":0.097,"stat":0.026,"syst":0.023},{"t_low":2.0,"t_high":2.5,"abst":2.23,"abst_sd":0.15,"E":8.9,"E_sd":0.28,"E_low":8.2,"E_high":9.28,"val":0.089,"stat":0.023,"syst":0.019},{"t_low":2.5,"t_high":4.5,"abst":2.98,"abst_sd":0.43,"E":8.92,"E_sd":0.25,"E_low":8.2,"E_high":9.28,"val":0.03,"stat":0.01,"syst":0.008},{"t_low":0.5,"t_high":0.75,"abst":0.64,"abst_sd":0.07,"E":9.71,"E_sd":0.18,"E_low":9.28,"E_high":10.0,"val":0.506,"stat":0.201,"syst":0.146},{"t_low":0.75,"t_high":1.0,"abst":0.87,"abst_sd":0.07,"E":9.68,"E_sd":0.21,"E_low":9.28,"E_high":10.0,"val":0.451,"stat":0.088,"syst":0.1},{"t_low":1.0,"t_high":1.25,"abst":1.12,"abst_sd":0.07,"E":9.67,"E_sd":0.2,"E_low":9.28,"E_high":10.0,"val":0.457,"stat":0.07,"syst":0.073},{"t_low":1.25,"t_high":1.5,"abst":1.37,"abst_sd":0.07,"E":9.66,"E_sd":0.2,"E_low":9.28,"E_high":10.0,"val":0.305,"stat":0.057,"syst":0.08},{"t_low":1.5,"t_high":1.75,"abst":1.6,"abst_sd":0.07,"E":9.67,"E_sd":0.21,"E_low":9.28,"E_high":10.0,"val":0.175,"stat":0.043,"syst":0.029},{"t_low":1.75,"t_high":2.0,"abst":1.87,"abst_sd":0.08,"E":9.68,"E_sd":0.19,"E_low":9.28,"E_high":10.0,"val":0.189,"stat":0.045,"syst":0.055},{"t_low":2.0,"t_high":2.5,"abst":2.22,"abst_sd":0.15,"E":9.65,"E_sd":0.21,"E_low":9.28,"E_high":10.0,"val":0.105,"stat":0.026,"syst":0.022},{"t_low":2.5,"t_high":3.0,"abst":2.72,"abst_sd":0.14,"E":9.64,"E_sd":0.22,"E_low":9.28,"E_high":10.0,"val":0.098,"stat":0.025,"syst":0.024},{"t_low":3.0,"t_high":6.0,"abst":3.81,"abst_sd":0.68,"E":9.64,"E_sd":0.19,"E_low":9.28,"E_high":10.0,"val":0.023,"stat":0.006,"syst":0.004},{"t_low":0.5,"t_high":0.7,"abst":0.6,"abst_sd":0.06,"E":10.3,"E_sd":0.19,"E_low":10.0,"E_high":10.6,"val":1.176,"stat":0.291,"syst":0.356},{"t_low":0.7,"t_high":0.9,"abst":0.8,"abst_sd":0.06,"E":10.29,"E_sd":0.17,"E_low":10.0,"E_high":10.6,"val":0.991,"stat":0.179,"syst":0.3},{"t_low":0.9,"t_high":1.1,"abst":1.0,"abst_sd":0.06,"E":10.29,"E_sd":0.19,"E_low":10.0,"E_high":10.6,"val":0.609,"stat":0.143,"syst":0.179},{"t_low":1.1,"t_high":1.3,"abst":1.19,"abst_sd":0.06,"E":10.25,"E_sd":0.17,"E_low":10.0,"E_high":10.6,"val":0.575,"stat":0.137,"syst":0.156},{"t_low":1.3,"t_high":1.6,"abst":1.43,"abst_sd":0.08,"E":10.27,"E_sd":0.18,"E_low":10.0,"E_high":10.6,"val":0.354,"stat":0.078,"syst":0.135},{"t_low":1.6,"t_high":2.0,"abst":1.78,"abst_sd":0.1,"E":10.25,"E_sd":0.18,"E_low":10.0,"E_high":10.6,"val":0.213,"stat":0.06,"syst":0.037},{"t_low":2.0,"t_high":3.0,"abst":2.36,"abst_sd":0.26,"E":10.25,"E_sd":0.17,"E_low":10.0,"E_high":10.6,"val":0.136,"stat":0.027,"syst":0.034}],"deut_p_tot":[{"E":8.75,"E_plus":0.15,"E_minus":-0.24,"val":0.11,"stat":0.03,"syst":0.03},{"E":9.16,"E_plus":0.09,"E_minus":-0.11,"val":0.23,"stat":0.08,"syst":0.05},{"E":9.4,"E_plus":0.07,"E_minus":-0.07,"val":0.52,"stat":0.11,"syst":0.11},{"E":9.7,"E_plus":0.14,"E_minus":-0.13,"val":0.66,"stat":0.15,"syst":0.15},{"E":10.03,"E_plus":0.11,"E_minus":-0.09,"val":0.86,"stat":0.17,"syst":0.17},{"E":10.32,"E_plus":0.12,"E_minus":-0.08,"val":0.92,"stat":0.25,"syst":0.18}],"deut_n_tot":[{"E":8.51,"E_plus":0.16,"E_minus":-0.21,"val":0.13,"stat":0.03,"syst":0.03},{"E":8.85,"E_plus":0.07,"E_minus":-0.06,"val":0.36,"stat":0.15,"syst":0.07},{"E":9.08,"E_plus":0.08,"E_minus":-0.09,"val":0.41,"stat":0.13,"syst":0.08},{"E":9.41,"E_plus":0.13,"E_minus":-0.14,"val":0.62,"stat":0.15,"syst":0.12},{"E":9.92,"E_plus":0.28,"E_minus":-0.2,"val":0.84,"stat":0.19,"syst":0.16}],"deut_p_diff":[{"abst":0.5,"E":9.14,"val":0.7,"stat":0.3,"syst":0.16},{"abst":0.84,"E":9.19,"val":0.39,"stat":0.06,"syst":0.09},{"abst":1.23,"E":9.22,"val":0.24,"stat":0.04,"syst":0.05},{"abst":1.77,"E":9.24,"val":0.13,"stat":0.02,"syst":0.04},{"abst":2.33,"E":9.25,"val":0.09,"stat":0.02,"syst":0.02},{"abst":3.15,"E":9.25,"val":0.03,"stat":0.02,"syst":0.01}],"deut_n_diff":[{"abst":0.56,"E":9.06,"val":0.59,"stat":0.26,"syst":0.15},{"abst":0.85,"E":9.17,"val":0.42,"stat":0.15,"syst":0.09},{"abst":1.23,"E":9.18,"val":0.25,"stat":0.1,"syst":0.06},{"abst":1.72,"E":9.21,"val":0.16,"stat":0.05,"syst":0.04},{"abst":2.74,"E":9.2,"val":0.05,"stat":0.01,"syst":0.01}]}')

# Verify exact dataset counts
assert len(DATA["gluex_tot"]) == 18
assert len(DATA["gluex_diff"]) == 27
assert len(DATA["jpsi007_diff"]) == 97
assert len(DATA["clas12_tot"]) == 10
assert len(DATA["clas12_diff"]) == 21
assert len(DATA["deut_p_tot"]) == 6
assert len(DATA["deut_n_tot"]) == 5
assert len(DATA["deut_p_diff"]) == 6
assert len(DATA["deut_n_diff"]) == 5
N_FREE_TOTAL = 18 + 27 + 97 + 10 + 21
N_DEUT_TOTAL = 6 + 5 + 6 + 5
assert N_FREE_TOTAL == 173 and N_DEUT_TOTAL == 22

# Physical constants (PDG 2024/2026)
HC2_NB   = 389379.3721      # (hbar c)^2 in nb * GeV^2
HC_FM    = 0.1973269804     # hbar c in GeV * fm
ALPHA_EM = 1.0 / 137.035999084
E2       = 4.0 * math.pi * ALPHA_EM
MP       = 0.938272088      # proton mass [GeV]
MPSI     = 3.096900         # J/psi mass [GeV]
MLAMC    = 2.28646          # Lambda_c+ mass [GeV]
MD0      = 1.86484          # D0bar mass [GeV]
MD0S     = 2.00685          # D*0bar mass [GeV]
PSI_NR2  = 1.0952 / (4.0 * math.pi)
N_MZ     = 7.768            # Mamo-Zahed normalization (matches J/psi-007 & CLAS12)
G_GPSI   = 0.0273           # VMD coupling g_{gamma psi} (JPAC 2305.01449 Eq. 14)

SCALE_GLUEX  = 0.195
SCALE_007    = 0.040
SCALE_CLAS12 = math.sqrt(0.04**2 + 0.1039**2 + 0.012**2)  # 0.1119786
OMEGA_C_REL  = 0.193 / 0.954                              # 0.2023061 (deuteron common scale)

CHANS = [(MPSI, MP), (MLAMC, MD0), (MLAMC, MD0S)]
K_BASE = np.array([[0.0, 20.0, 20.0], [20.0, 0.0, 0.0], [20.0, 0.0, 0.0]])
C_GPD_AMP = math.sqrt(ALPHA_EM * (2.0/3.0)**2 * 4.0 * math.pi * ((16.0*math.pi*0.30)**2 / (3.0 * MPSI**3)) * PSI_NR2)

# Verify strictly positive uncorrelated syst after scale removal for all 31 CLAS12 free-p points
for r in DATA["clas12_tot"] + DATA["clas12_diff"]:
    assert r["syst"] > SCALE_CLAS12 * r["val"]

# Quadrature nodes
GL_Z, GL_W   = np.polynomial.legendre.leggauss(16)
GL8_X, GL8_W = np.polynomial.legendre.leggauss(8)
GL32_X, GL32_W = np.polynomial.legendre.leggauss(32)

# ==============================================================================
# 1. KINEMATICS, CHEW-MANDELSTAM LOOP FUNCTION, & EXACT AMPLITUDE FUNCTIONS
# ==============================================================================
def s_from_Eg(Eg, mN=MP):
    return mN**2 + 2.0 * mN * Eg

def kallen(a, b, c):
    return a*a + b*b + c*c - 2.0*a*b - 2.0*a*c - 2.0*b*c

def cm_mom(s, m1, m2):
    return np.sqrt(np.maximum(kallen(s, m1**2, m2**2), 0.0)) / (2.0 * np.sqrt(s))

def t_limits(s):
    pi = (s - MP**2) / (2.0 * np.sqrt(s))
    qf = cm_mom(s, MPSI, MP)
    Epsi = np.sqrt(MPSI**2 + qf**2)
    return MPSI**2 - 2.0 * pi * (Epsi - qf), MPSI**2 - 2.0 * pi * (Epsi + qf)

def xi_gpd(s, t):
    x = (MPSI**2 - t) / (s - MP**2)
    return x / (2.0 - x)

def eta_holo(s, t):
    return MPSI**2 / (2.0 * (s - MP**2) - MPSI**2 + t)

def radii_from_tripole(mA, C0, A0=0.414):
    rm2 = (18.0 / mA**2 - 6.0 * (C0 / A0) / MP**2) * HC_FM**2
    rs2 = (18.0 / mA**2 - 18.0 * (C0 / A0) / MP**2) * HC_FM**2
    return math.sqrt(max(rm2, 0.0)), math.sqrt(max(rs2, 0.0))

def chew_mandelstam(s, m1, m2, sheet=+1):
    """
    Once-subtracted analytic Chew-Mandelstam loop function G_i(s) with G_i(s_th)=0
    and Im G_i(s + i0^+) = +rho_i(s) theta(s - s_th) (JPAC Sigma_i = -G_i).
    sheet=+1: physical sheet; sheet=-1: unphysical sheet across [s_th, inf).
    """
    s_th = (m1 + m2)**2
    s_ps = (m1 - m2)**2
    sc = np.asarray(s, dtype=np.complex128)
    if np.all(np.imag(sc) == 0):
        sc = sc + 1e-12j
    q = 1j * np.sqrt(s_th - sc) * np.sqrt(sc - s_ps) / (2.0 * np.sqrt(sc))
    rho = q / (8.0 * math.pi * np.sqrt(sc))
    xi = (1.0 - s_th / sc) / (16.0 * math.pi)
    G_I = -(1.0 / math.pi) * (rho * np.log((xi + rho) / (xi - rho))
                              - xi * ((m2 - m1) / (m2 + m1)) * math.log(m2 / m1))
    return G_I if sheet == +1 else (G_I - 2j * rho)

def mz_F_exact(s, t, M=MPSI, m=MP):
    return (1.0 / (4096.0 * M**2)) * (
        -9*M**10
        + M**8 * (-32 + 68*m**2 + 28*s + 37*t)
        + 2*M**6 * (256*m**4 + 8*m**2*(32*s - 3*t) + t*(56 - 40*s - 29*t))
        + 2*M**4 * (-136*m**6 + 64*s**2 - 56*s**3 + 8*m**4*(8 + 27*s - 64*t)
                    + 3*t**2*(-24 + 7*t) + 4*s*t*(-4 + 9*t)
                    - 4*m**2*(6*s**2 + 32*s*(1 + 4*t) + t*(-4 + 25*t)))
        + M**2 * (144*m**8 + 144*s**4 - 192*s**2*t + 96*s**3*t - 16*s*(-4 + t)*t**2
                  + (80 - 13*t)*t**3 + 96*m**6*(-6*s + 7*t)
                  + 32*m**4*(27*s**2 - 6*t - 39*s*t + 8*t**2)
                  + 16*m**2*(-36*s**3 + 30*s**2*t + 24*s*t*(1 + 2*t) + t**2*(-4 + 17*t)))
        - t*(2*m**2 - 2*s - t)*(64*m**4 + 8*m**6 - 8*s**3 + 76*m**4*t - 16*t**2
                                - 90*m**2*t**2 + t**3 + 4*s**2*(16 + 6*m**2 + 3*t)
                                - 2*s*(12*m**4 + 3*t**2 + m**2*(64 + 44*t)))
    )

def amp_holo_smooth(s, t, mA, C0, mC, A0=0.414):
    eta = eta_holo(s, t)
    A = A0 / (1.0 - t / mA**2)**3
    C = C0 / (1.0 - t / mC**2)**3
    kin = np.sqrt(np.maximum((N_MZ**2 / (4.0 * HC2_NB)) * (mz_F_exact(s, t) / (4.0 * MP**2)) * (-2.0*t + 8.0*MP**2), 0.0))
    return kin * ((A + 4.0 * eta**2 * C) / A0)

def solve_3ch_swave(s_arr, P1_arr, K_mat, P2, P3):
    G1 = chew_mandelstam(s_arr, MPSI, MP)
    G2 = chew_mandelstam(s_arr, MLAMC, MD0)
    G3 = chew_mandelstam(s_arr, MLAMC, MD0S)
    s_flat = np.asarray(s_arr).ravel()
    P1_flat = np.asarray(P1_arr).ravel()
    N = s_flat.size
    A = np.zeros((N, 3, 3), dtype=np.complex128)
    A[:, 0, 0] = 1.0 - K_mat[0, 0] * G1.ravel()
    A[:, 0, 1] = -K_mat[0, 1] * G2.ravel()
    A[:, 0, 2] = -K_mat[0, 2] * G3.ravel()
    A[:, 1, 0] = -K_mat[1, 0] * G1.ravel()
    A[:, 1, 1] = 1.0 - K_mat[1, 1] * G2.ravel()
    A[:, 1, 2] = -K_mat[1, 2] * G3.ravel()
    A[:, 2, 0] = -K_mat[2, 0] * G1.ravel()
    A[:, 2, 1] = -K_mat[2, 1] * G2.ravel()
    A[:, 2, 2] = 1.0 - K_mat[2, 2] * G3.ravel()
    rhs = np.zeros((N, 3), dtype=np.complex128)
    rhs[:, 0] = P1_flat; rhs[:, 1] = P2; rhs[:, 2] = P3
    sol = np.linalg.solve(A, rhs[:, :, None])[:, :, 0]
    return sol[:, 0].reshape(np.shape(s_arr)), sol[:, 1].reshape(np.shape(s_arr)), sol[:, 2].reshape(np.shape(s_arr))

def build_dataset(include_clas12=True, include_tot=True, include_diff=True, xi_cut=0.0):
    pts = []
    if include_tot:
        for r in DATA["gluex_tot"]:
            pts.append(dict(exp="gluex", kind="tot", E=r["E"], abst=0.0, val=r["val"],
                            err_pt=math.hypot(r["stat"], r["syst"]), E_low=r["E_low"], E_high=r["E_high"]))
        if include_clas12:
            for r in DATA["clas12_tot"]:
                sy = math.sqrt(max(r["syst"]**2 - (SCALE_CLAS12 * r["val"])**2, 0.0))
                pts.append(dict(exp="clas12", kind="tot", E=r["E"], abst=0.0, val=r["val"],
                                err_pt=math.hypot(r["stat"], sy), E_low=r["E_low"], E_high=r["E_high"]))
    if include_diff:
        for r in DATA["gluex_diff"]:
            if xi_cut > 0 and xi_gpd(s_from_Eg(r["E"]), -r["abst"]) <= xi_cut: continue
            pts.append(dict(exp="gluex", kind="diff", E=r["E"], abst=r["abst"], val=r["val"],
                            err_pt=math.hypot(r["stat"], r["syst"]), E_low=r["E_low"], E_high=r["E_high"]))
        for r in DATA["jpsi007_diff"]:
            if xi_cut > 0 and xi_gpd(s_from_Eg(r["E"]), -r["abst"]) <= xi_cut: continue
            pts.append(dict(exp="007", kind="diff", E=r["E"], abst=r["abst"], val=r["val"],
                            err_pt=r["tot"], E_low=r["E_low"], E_high=r["E_high"]))
        if include_clas12:
            for r in DATA["clas12_diff"]:
                if xi_cut > 0 and xi_gpd(s_from_Eg(r["E"]), -r["abst"]) <= xi_cut: continue
                sy = math.sqrt(max(r["syst"]**2 - (SCALE_CLAS12 * r["val"])**2, 0.0))
                pts.append(dict(exp="clas12", kind="diff", E=r["E"], abst=r["abst"], val=r["val"],
                                err_pt=math.hypot(r["stat"], sy), E_low=r["E_low"], E_high=r["E_high"]))
    return pts

# ==============================================================================
# SECTION 1: EXACT MATHEMATICAL & S-MATRIX UNITARITY IDENTITIES
# ==============================================================================
print("================================================================================")
print("SECTION 1: EXACT MATHEMATICAL, DISPERSION & S-MATRIX UNITARITY IDENTITIES")
print("================================================================================")

# 1A. Chew-Mandelstam dispersion relation and threshold imaginary part check
for name, m1, m2 in [("J/psi p", MPSI, MP), ("Lam_c D0bar", MLAMC, MD0), ("Lam_c D*0bar", MLAMC, MD0S)]:
    s_th = (m1 + m2)**2
    s_test = s_th - 0.5
    def integrand(sp):
        q = math.sqrt((sp - s_th) * (sp - (m1 - m2)**2)) / (2.0 * math.sqrt(sp))
        return (q / (8.0 * math.pi * math.sqrt(sp))) / ((sp - s_th) * (sp - s_test))
    G_disp = ((s_test - s_th) / math.pi) * quad(integrand, s_th, np.inf, limit=200)[0]
    G_ana = complex(chew_mandelstam(s_test, m1, m2))
    rel_disp = abs(G_ana.real - G_disp) / abs(G_disp)
    s_ab = s_th + 1.0
    G_ab = complex(chew_mandelstam(s_ab, m1, m2))
    rho_ab = float(cm_mom(s_ab, m1, m2) / (8.0 * math.pi * math.sqrt(s_ab)))
    rel_im = abs(G_ab.imag - rho_ab) / rho_ab
    assert rel_disp < 1e-9 and rel_im < 1e-11
    print(f"  CM dispersion {name:12s}: rel_err(Re G_below)={rel_disp:.2e}, rel_err(Im G_above - rho)={rel_im:.2e}")

# 1B. Exact 3-channel T-matrix unitarity (T - T^dag = 2i T^dag rho T), Watson theorem (Im F = T^* rho F),
#     and exact S-matrix Cauchy-Schwarz open-charm discontinuity inequality across 1000 random (K, P, s)
rng = np.random.default_rng(2026)
max_T_err, max_F_err, max_cs_ratio = 0.0, 0.0, 0.0
for _ in range(50):
    A = rng.normal(0.0, 60.0, (3, 3))
    K = 0.5 * (A + A.T)
    P = rng.normal(0.0, 1.0, 3)
    for sv in np.linspace(18.6, 22.0, 20):
        Gs = np.array([complex(chew_mandelstam(sv, m1, m2)) for m1, m2 in CHANS])
        rhos = np.array([float(cm_mom(sv, m1, m2)/(8*math.pi*math.sqrt(sv))) for m1, m2 in CHANS])
        M = np.eye(3) - K @ np.diag(Gs)
        T = np.linalg.solve(M, K)
        F = np.linalg.solve(M, P)
        # T - T^dag = 2i T^dag rho T (relative error)
        t_norm = max(float(np.linalg.norm(T)), 1.0)
        f_norm = max(float(np.linalg.norm(F)), 1.0)
        max_T_err = max(max_T_err, float(np.max(np.abs((T - T.conj().T) - 2j * (T.conj().T @ np.diag(rhos) @ T)))) / t_norm)
        # Im F = T^* rho F (relative error)
        max_F_err = max(max_F_err, float(np.max(np.abs(F.imag - (T.conj() @ (rhos * F)).real))) / f_norm)
        # S_11 inelasticity & Cauchy-Schwarz bound
        eta1_sq = abs(1.0 + 2j * rhos[0] * T[0, 0])**2
        inel = 4.0 * rhos[0] * (rhos[1]*abs(T[0,1])**2 + rhos[2]*abs(T[0,2])**2)
        assert abs((1.0 - eta1_sq) - inel) < 1e-11
        eps_tot = abs(rhos[1]*T[0,1].conjugate()*F[1] + rhos[2]*T[0,2].conjugate()*F[2]) / abs(F[0])
        rhs_tot = 0.5 * math.sqrt(max(1.0 - eta1_sq, 0.0)) * math.sqrt((rhos[1]*abs(F[1])**2 + rhos[2]*abs(F[2])**2) / (rhos[0]*abs(F[0])**2))
        if rhs_tot > 1e-15:
            max_cs_ratio = max(max_cs_ratio, eps_tot / rhs_tot)
assert max_T_err < 1e-11 and max_F_err < 1e-11 and max_cs_ratio <= 1.0 + 1e-11
print(f"  3-ch Unitarity (1000 random K,P,s): max_rel|T-Tdag-2i Tdag rho T|={max_T_err:.2e}, max_rel|Im F-T* rho F|={max_F_err:.2e}, max(CS LHS/RHS)={max_cs_ratio:.12f}")

# 1C. Exact CDD 3-channel pole unitarity + sheet (---) pole position check for P_c(4312)+
def cdd_params(MR, GR, BR=0.02, chan_inel=2):
    sR = MR**2
    Gs = [complex(chew_mandelstam(sR, m1, m2)) for m1, m2 in CHANS]
    g = np.zeros(3)
    g[0] = math.sqrt(BR * MR * GR / Gs[0].imag)
    g[chan_inel - 1] = math.sqrt((1.0 - BR) * MR * GR / Gs[chan_inel - 1].imag)
    M0_sq = sR + sum(g[k]**2 * Gs[k].real for k in range(3))
    return M0_sq, g

M0_4312, g_4312 = cdd_params(4.3119, 0.0098, 0.02, 2)
max_cdd_uerr = 0.0
for sv in [17.5, 18.5925, 19.0, 20.5]:
    Gs = np.array([complex(chew_mandelstam(sv, m1, m2)) for m1, m2 in CHANS])
    rhos = np.array([float(cm_mom(sv, m1, m2)/(8*math.pi*math.sqrt(sv))) if sv > (m1+m2)**2 else 0.0 for m1, m2 in CHANS])
    den = M0_4312 - sv - np.sum((g_4312**2) * Gs)
    Tmat = np.outer(g_4312, g_4312) / den
    Pbg = np.array([0.095, 0.08, 0.0])
    Fvec = Pbg + ((0.005 + np.sum(g_4312 * Gs * Pbg)) / den) * g_4312
    max_cdd_uerr = max(max_cdd_uerr, float(np.max(np.abs(Fvec.imag - (Tmat.conj() @ (rhos * Fvec)).real))))
assert max_cdd_uerr < 1e-12
print(f"  3-ch CDD Pole Unitarity (across P_c(4312)): max|Im F - T* rho F| = {max_cdd_uerr:.2e}")

# ==============================================================================
# SECTION 2: REPRODUCTION OF ALL 4 PUBLISHED BENCHMARKS
# ==============================================================================
print("\n================================================================================")
print("SECTION 2: VERIFICATION OF PUBLISHED BENCHMARKS (J/psi-007, CLAS12, Syamtomov, JPAC)")
print("================================================================================")

# 2A. Mamo-Zahed Holographic QCD on J/psi-007 (97 pts) & Combined World (145 pts vs CLAS12 Table II)
def dsdt_mz(Eg, abst, mA, C0, mC):
    s = s_from_Eg(Eg); t = -abst
    return (HC2_NB / (16.0 * math.pi * (s - MP**2)**2)) * float(amp_holo_smooth(s, t, mA, C0, mC))**2

r_007 = minimize(lambda p: sum(((r["val"] - dsdt_mz(r["E"], r["abst"], p[0], p[1], p[2]))/r["tot"])**2 for r in DATA["jpsi007_diff"]) if (p[0]>0.3 and p[2]>0.3) else 1e9,
                 [1.575, -0.45, 1.12], method="Nelder-Mead", options={"maxiter": 8000})
assert abs(r_007.x[0] - 1.575) < 0.015 and abs(r_007.x[1] - (-0.45)) < 0.05 and abs(r_007.x[2] - 1.12) < 0.04
print(f"  [Benchmark 1a] J/psi-007 97-pt MZ19: mA={r_007.x[0]:.3f}, C0={r_007.x[1]:+.3f}, mC={r_007.x[2]:.3f}, chi2/94={r_007.fun/94:.3f} (Pub: 1.575, -0.45, 1.12, 0.925)")

all_diff_raw = [(r["E"], r["abst"], r["val"], math.hypot(r["stat"], r["syst"])) for r in DATA["gluex_diff"]] + \
               [(r["E"], r["abst"], r["val"], r["tot"]) for r in DATA["jpsi007_diff"]] + \
               [(r["E"], r["abst"], r["val"], math.hypot(r["stat"], r["syst"])) for r in DATA["clas12_diff"]]
r_c12_mz = minimize(lambda p: sum(((v - dsdt_mz(E, ab, p[0], p[1], p[2]))/e)**2 for E, ab, v, e in all_diff_raw) if (p[0]>0.3 and p[2]>0.3) else 1e9,
                    [1.70, -0.38, 1.38], method="Nelder-Mead", options={"maxiter": 8000})
assert abs(r_c12_mz.x[0] - 1.70) < 0.01 and abs(r_c12_mz.x[1] - (-0.38)) < 0.015 and abs(r_c12_mz.x[2] - 1.38) < 0.015
print(f"  [Benchmark 1b] World 145-pt MZ19   : mA={r_c12_mz.x[0]:.3f}, C0={r_c12_mz.x[1]:+.3f}, mC={r_c12_mz.x[2]:.3f}, chi2/142={r_c12_mz.fun/142:.3f} (CLAS12 Table II: 1.70, -0.38, 1.38, 1.05)")

# 2B. LO GPD (Guo-Ji-Liu-Yang 2023) on GlueX+007 xi>0.4 (85 pts) & Combined xi>0.4 (101 pts)
def dsdt_gpd_lo(Eg, abst, mA, C0, mC):
    s = s_from_Eg(Eg); t = -abst; xi = xi_gpd(s, t)
    A = 0.414 / (1.0 - t / mA**2)**3; C = C0 / (1.0 - t / mC**2)**3
    H2 = A + 4.0 * xi**2 * C; E2 = -4.0 * xi**2 * C
    G2 = (4.0 / xi**4) * ((1.0 - t/(4.0*MP**2))*E2**2 - 2.0*E2*(H2+E2) + (1.0 - xi**2)*(H2+E2)**2)
    return (HC2_NB / (16.0 * math.pi * (s - MP**2)**2)) * (C_GPD_AMP**2) * G2

pts_g07_85 = [(E, ab, v, e) for E, ab, v, e in all_diff_raw[:124] if xi_gpd(s_from_Eg(E), -ab) > 0.4]
pts_all_101 = [(E, ab, v, e) for E, ab, v, e in all_diff_raw if xi_gpd(s_from_Eg(E), -ab) > 0.4]
assert len(pts_g07_85) == 85 and len(pts_all_101) == 101
r_g85 = minimize(lambda p: sum(((v - dsdt_gpd_lo(E, ab, p[0], p[1], p[2]))/e)**2 for E, ab, v, e in pts_g07_85) if (p[0]>0.3 and p[2]>0.3) else 1e9,
                 [2.07, -1.21, 0.91], method="Nelder-Mead", options={"maxiter": 8000})
r_g101 = minimize(lambda p: sum(((v - dsdt_gpd_lo(E, ab, p[0], p[1], p[2]))/e)**2 for E, ab, v, e in pts_all_101) if (p[0]>0.3 and p[2]>0.3) else 1e9,
                  [2.08, -1.32, 0.88], method="Nelder-Mead", options={"maxiter": 8000})
assert abs(r_g85.x[0] - 2.07) < 0.03 and abs(r_g101.x[0] - 2.08) < 0.02
print(f"  [Benchmark 2a] LO GPD GlueX+007 85p: mA={r_g85.x[0]:.3f}, C0={r_g85.x[1]:+.3f}, mC={r_g85.x[2]:.3f}, red_chi2={r_g85.fun/82:.3f} (Pub: 2.07, -1.21, 0.91, 1.42)")
print(f"  [Benchmark 2b] LO GPD World 101p   : mA={r_g101.x[0]:.3f}, C0={r_g101.x[1]:+.3f}, mC={r_g101.x[2]:.3f}, red_chi2={r_g101.fun/98:.3f} (CLAS12 Table II: 2.08, -1.32, 0.88, 1.37)")

# 2C. NLO GPD (Guo-Yuan-Zhao 2025 / Syamtomov 2609.14027) on exact 38 pts xi>0.5
pts_nlo38 = build_dataset(True, False, True, xi_cut=0.5)
assert len(pts_nlo38) == 38
def nlo_amps(t, xi, mAg, Cg0, mCg, mAq, Cq0, mCq, alpha_s=0.30):
    Ag = 0.40 / (1.0 - t / mAg**2)**2; Cg = Cg0 / (1.0 - t / mCg**2)**3
    Aq = 0.60 / (1.0 - t / mAq**2)**2; Cq = Cq0 / (1.0 - t / mCq**2)**3
    cbg = 1.25 - 0.369 * alpha_s; cbq = -0.891 * alpha_s
    HA = (1.0 / xi**2) * ((8.0/5.0)*cbg*Ag + 2.0*cbq*Aq)
    Ceff = (32.0/5.0)*cbg*Cg + 8.0*cbq*Cq
    H = HA + Ceff; E = -Ceff
    Gpp = np.sqrt(1.0 - xi**2) * (H - (xi**2 / (1.0 - xi**2)) * E)
    G2_ex = (1.0 - xi**2)*(H + E)**2 - 2.0*E*(H + E) + (1.0 - t/(4.0*MP**2))*E**2
    Gmp = -np.sign(E) * np.sqrt(np.maximum(G2_ex - Gpp**2, 0.0))
    return C_GPD_AMP * Gpp, C_GPD_AMP * Gmp

def eval_nlo38_chi2(mAg, Cg0, mCg, mAq, Cq0, mCq, g2=0.0, g3=0.0):
    s_a = np.array([s_from_Eg(p["E"]) for p in pts_nlo38])
    t_a = -np.array([p["abst"] for p in pts_nlo38])
    xi_a = xi_gpd(s_a, t_a)
    Mpp, Mmp = nlo_amps(t_a, xi_a, mAg, Cg0, mCg, mAq, Cq0, mCq)
    if g2 == 0.0 and g3 == 0.0:
        dF = np.zeros_like(Mpp, dtype=np.complex128)
    else:
        us, inv = np.unique(s_a, return_inverse=True)
        tmin, tmax = t_limits(us)
        tgu = 0.5*(tmin[:,None]+tmax[:,None]) + 0.5*(tmin[:,None]-tmax[:,None])*GL_Z[None,:]
        sgu = np.broadcast_to(us[:,None], tgu.shape)
        Mpp_u, _ = nlo_amps(tgu, xi_gpd(sgu, tgu), mAg, Cg0, mCg, mAq, Cq0, mCq)
        P1_u = 0.5 * np.sum(Mpp_u * GL_W[None,:], axis=1)
        F1_u, _, _ = solve_3ch_swave(us, P1_u, K_BASE, g2/20.0, g3/20.0)
        dF = (F1_u - P1_u)[inv]
    pred = (HC2_NB / (16.0 * math.pi * (s_a - MP**2)**2)) * (np.abs(Mpp + dF)**2 + np.abs(Mmp)**2)
    exps = np.array([p["exp"] for p in pts_nlo38])
    vals = np.array([p["val"] for p in pts_nlo38])
    errs = np.array([p["err_pt"] for p in pts_nlo38])
    tot = 0.0
    for en, dn in [("gluex", SCALE_GLUEX), ("007", SCALE_007), ("clas12", SCALE_CLAS12)]:
        mk = (exps == en)
        d = vals[mk]; mm = pred[mk]; s = errs[mk]
        nh = (np.sum(d*mm/s**2) + dn**(-2)) / (np.sum(mm**2/s**2) + dn**(-2))
        tot += float(np.sum(((d - nh*mm)/s)**2) + ((nh - 1.0)/dn)**2)
    return tot

c2_syam = eval_nlo38_chi2(3.258, -2.477, 2.721, 8.0, -8.0, 2.814)
assert abs(c2_syam - 25.0150) < 0.06
print(f"  [Benchmark 3]  Syamtomov 38-pt NLO : chi2_prof={c2_syam:.4f} (Pub 2609.14027: 25.0150)")

# 2D. JPAC 2023 3C-R sheet (--+) pole verification (2305.01449 Table II)
K_3CR = np.array([[-86.75, -1.34, -88.97], [-1.34, 224.25, 0.081], [-88.97, 0.081, -294.93]])
def det_3CR(w):
    s = (w[0] + 1j*w[1])**2
    Gm = np.diag([complex(chew_mandelstam(s, *CHANS[k], sheet=(-1,-1,+1)[k])) for k in range(3)])
    return abs(np.linalg.det(np.eye(3) - Gm @ K_3CR))**2
r_jpac = minimize(det_3CR, [4.21, -0.025], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-18})
W_jpac = r_jpac.x[0] + 1j * r_jpac.x[1]
assert abs(W_jpac.real*1000 - 4211.0) < 1.0 and abs(-2*W_jpac.imag*1000 - 48.0) < 1.0
print(f"  [Benchmark 4]  JPAC 3C-R (--+) pole: M={W_jpac.real*1000:.2f} MeV, Gamma={-2*W_jpac.imag*1000:.2f} MeV (Pub 2305.01449: 4211, 48 MeV)")

# ==============================================================================
# SECTION 3: COUPLED-CHANNEL EVALUATORS (Holographic QCD & LO Collinear GPD)
# ==============================================================================
class HoloCoupledEvaluator:
    def __init__(self, pts):
        self.pts = pts; self.N = len(pts)
        self.exps = np.array([p["exp"] for p in pts])
        self.kinds = np.array([p["kind"] for p in pts])
        self.E = np.array([p["E"] for p in pts])
        self.s = s_from_Eg(self.E)
        self.abst = np.array([p["abst"] for p in pts])
        self.val = np.array([p["val"] for p in pts])
        self.err = np.array([p["err_pt"] for p in pts])
        self.is_tot = (self.kinds == "tot")
        self.is_diff = (self.kinds == "diff")
        self.norm_priors = {"gluex": SCALE_GLUEX, "007": SCALE_007, "clas12": SCALE_CLAS12}

        self.uniq_s, self.s_inv = np.unique(self.s, return_inverse=True)
        self.Nu = len(self.uniq_s)
        self.tmin_u, self.tmax_u = t_limits(self.uniq_s)
        self.t_grid_u = 0.5*(self.tmin_u[:,None]+self.tmax_u[:,None]) + 0.5*(self.tmin_u[:,None]-self.tmax_u[:,None])*GL_Z[None,:]
        self.s_grid_u = np.broadcast_to(self.uniq_s[:,None], self.t_grid_u.shape)
        F_u = mz_F_exact(self.s_grid_u, self.t_grid_u)
        self.kin_u = np.sqrt(np.maximum((N_MZ**2 / (4.0 * HC2_NB)) * (F_u / (4.0 * MP**2)) * (-2.0*self.t_grid_u + 8.0*MP**2), 0.0))
        self.eta_u = eta_holo(self.s_grid_u, self.t_grid_u)
        self.pref_u = HC2_NB / (16.0 * math.pi * (self.uniq_s - MP**2)**2)

        self.s_d = self.s[self.is_diff]; self.t_d = -self.abst[self.is_diff]
        F_d = mz_F_exact(self.s_d, self.t_d)
        self.kin_d = np.sqrt(np.maximum((N_MZ**2 / (4.0 * HC2_NB)) * (F_d / (4.0 * MP**2)) * (-2.0*self.t_d + 8.0*MP**2), 0.0))
        self.eta_d = eta_holo(self.s_d, self.t_d)
        self.d_to_u = self.s_inv[self.is_diff]; self.t_to_u = self.s_inv[self.is_tot]
        self.pref_d = HC2_NB / (16.0 * math.pi * (self.s_d - MP**2)**2)

        self.G1_u = chew_mandelstam(self.uniq_s, MPSI, MP)
        self.G2_u = chew_mandelstam(self.uniq_s, MLAMC, MD0)
        self.G3_u = chew_mandelstam(self.uniq_s, MLAMC, MD0S)

    def predict(self, mA, C0, mC, K_mat=None, P2=0.0, P3=0.0, K11_u_arr=None):
        A_u = 0.414 / (1.0 - self.t_grid_u / mA**2)**3
        C_u = C0 / (1.0 - self.t_grid_u / mC**2)**3
        M_sm_u = self.kin_u * ((A_u + 4.0 * self.eta_u**2 * C_u) / 0.414)
        P1_u = 0.5 * np.sum(M_sm_u * GL_W[None,:], axis=1)

        if K_mat is None and K11_u_arr is None:
            dF_u = np.zeros(self.Nu, dtype=np.complex128)
        else:
            Km = np.zeros((3, 3)) if K_mat is None else K_mat
            A_sys = np.zeros((self.Nu, 3, 3), dtype=np.complex128)
            K11_v = Km[0, 0] if K11_u_arr is None else K11_u_arr
            A_sys[:, 0, 0] = 1.0 - K11_v * self.G1_u
            A_sys[:, 0, 1] = -Km[0, 1] * self.G2_u
            A_sys[:, 0, 2] = -Km[0, 2] * self.G3_u
            A_sys[:, 1, 0] = -Km[1, 0] * self.G1_u
            A_sys[:, 1, 1] = 1.0 - Km[1, 1] * self.G2_u
            A_sys[:, 1, 2] = -Km[1, 2] * self.G3_u
            A_sys[:, 2, 0] = -Km[2, 0] * self.G1_u
            A_sys[:, 2, 1] = -Km[2, 1] * self.G2_u
            A_sys[:, 2, 2] = 1.0 - Km[2, 2] * self.G3_u
            rhs = np.zeros((self.Nu, 3), dtype=np.complex128)
            rhs[:, 0] = P1_u; rhs[:, 1] = P2; rhs[:, 2] = P3
            sol = np.linalg.solve(A_sys, rhs[:, :, None])[:, :, 0]
            dF_u = sol[:, 0] - P1_u

        pred = np.empty(self.N, dtype=np.float64)
        if np.any(self.is_diff):
            A_d = 0.414 / (1.0 - self.t_d / mA**2)**3
            C_d = C0 / (1.0 - self.t_d / mC**2)**3
            M_sm_d = self.kin_d * ((A_d + 4.0 * self.eta_d**2 * C_d) / 0.414)
            pred[self.is_diff] = self.pref_d * (np.abs(M_sm_d + dF_u[self.d_to_u])**2)
        if np.any(self.is_tot):
            dsdt_u = self.pref_u[:, None] * (np.abs(M_sm_u + dF_u[:, None])**2)
            sig_u = 0.5 * (self.tmin_u - self.tmax_u) * np.sum(dsdt_u * GL_W[None, :], axis=1)
            pred[self.is_tot] = sig_u[self.t_to_u]
        return pred

    def chi2(self, mA, C0, mC, K_mat=None, P2=0.0, P3=0.0, K11_u_arr=None):
        m = self.predict(mA, C0, mC, K_mat, P2, P3, K11_u_arr)
        tot = 0.0; nhats = {}
        for en, dn in self.norm_priors.items():
            mk = (self.exps == en)
            if not np.any(mk): continue
            d = self.val[mk]; mm = m[mk]; s = self.err[mk]
            nh = (np.sum(d*mm/s**2) + dn**(-2)) / (np.sum(mm**2/s**2) + dn**(-2))
            tot += float(np.sum(((d - nh*mm)/s)**2) + ((nh - 1.0)/dn)**2)
            nhats[en] = float(nh)
        return tot, nhats

class GPDCoupledEvaluator:
    def __init__(self, pts):
        self.pts = pts; self.N = len(pts)
        self.exps = np.array([p["exp"] for p in pts])
        self.E = np.array([p["E"] for p in pts]); self.s = s_from_Eg(self.E)
        self.t = -np.array([p["abst"] for p in pts])
        self.xi = xi_gpd(self.s, self.t)
        self.val = np.array([p["val"] for p in pts]); self.err = np.array([p["err_pt"] for p in pts])
        self.norm_priors = {"gluex": SCALE_GLUEX, "007": SCALE_007, "clas12": SCALE_CLAS12}
        self.uniq_s, self.s_inv = np.unique(self.s, return_inverse=True)
        self.Nu = len(self.uniq_s)
        tmin, tmax = t_limits(self.uniq_s)
        self.t_grid_u = 0.5*(tmin[:,None]+tmax[:,None]) + 0.5*(tmin[:,None]-tmax[:,None])*GL_Z[None,:]
        self.s_grid_u = np.broadcast_to(self.uniq_s[:,None], self.t_grid_u.shape)
        self.xi_u = xi_gpd(self.s_grid_u, self.t_grid_u)
        self.pref = HC2_NB / (16.0 * math.pi * (self.s - MP**2)**2)
        self.G1_u = chew_mandelstam(self.uniq_s, MPSI, MP)
        self.G2_u = chew_mandelstam(self.uniq_s, MLAMC, MD0)
        self.G3_u = chew_mandelstam(self.uniq_s, MLAMC, MD0S)

    def helicity_amps(self, t, xi, mA, C0, mC):
        A = 0.414 / (1.0 - t / mA**2)**3; C = C0 / (1.0 - t / mC**2)**3
        H = (2.0 / xi**2) * (A + 4.0 * xi**2 * C); E = -8.0 * C
        Gpp = np.sqrt(1.0 - xi**2) * (H - (xi**2 / (1.0 - xi**2)) * E)
        G2_ex = (1.0 - xi**2)*(H + E)**2 - 2.0*E*(H + E) + (1.0 - t/(4.0*MP**2))*E**2
        Gmp = -np.sign(E) * np.sqrt(np.maximum(G2_ex - Gpp**2, 0.0))
        return C_GPD_AMP * Gpp, C_GPD_AMP * Gmp

    def chi2(self, mA, C0, mC, K_mat=None, P2=0.0, P3=0.0):
        Mpp_d, Mmp_d = self.helicity_amps(self.t, self.xi, mA, C0, mC)
        if K_mat is None:
            dF_u = np.zeros(self.Nu, dtype=np.complex128)
        else:
            Mpp_u, _ = self.helicity_amps(self.t_grid_u, self.xi_u, mA, C0, mC)
            P1_u = 0.5 * np.sum(Mpp_u * GL_W[None,:], axis=1)
            F1_u, _, _ = solve_3ch_swave(self.uniq_s, P1_u, K_mat, P2, P3)
            dF_u = F1_u - P1_u
        m = self.pref * (np.abs(Mpp_d + dF_u[self.s_inv])**2 + np.abs(Mmp_d)**2)
        tot = 0.0
        for en, dn in self.norm_priors.items():
            mk = (self.exps == en)
            d = self.val[mk]; mm = m[mk]; s = self.err[mk]
            nh = (np.sum(d*mm/s**2) + dn**(-2)) / (np.sum(mm**2/s**2) + dn**(-2))
            tot += float(np.sum(((d - nh*mm)/s)**2) + ((nh - 1.0)/dn)**2)
        return tot

def compute_oc_metrics(mA, C0, mC, K, g2, g3, mode="holo"):
    s_th1 = (MPSI + MP)**2 + 1e-4
    s_th2 = (MLAMC + MD0)**2
    s_th3 = (MLAMC + MD0S)**2
    s_10  = s_from_Eg(10.0)
    s_ev = np.array([s_th1, s_th2, s_th3, s_10])
    tmin_e, tmax_e = t_limits(s_ev)
    tg = 0.5*(tmin_e[:,None]+tmax_e[:,None]) + 0.5*(tmin_e[:,None]-tmax_e[:,None])*GL_Z[None,:]
    sg = np.broadcast_to(s_ev[:,None], tg.shape)
    if mode == "holo":
        P1_e = 0.5 * np.sum(amp_holo_smooth(sg, tg, mA, C0, mC) * GL_W[None,:], axis=1)
    else:
        xi_g = xi_gpd(sg, tg)
        A = 0.414 / (1.0 - tg / mA**2)**3; C = C0 / (1.0 - tg / mC**2)**3
        H = (2.0 / xi_g**2) * (A + 4.0 * xi_g**2 * C); E = -8.0 * C
        Gpp = np.sqrt(1.0 - xi_g**2) * (H - (xi_g**2 / (1.0 - xi_g**2)) * E)
        P1_e = 0.5 * np.sum((C_GPD_AMP * Gpp) * GL_W[None,:], axis=1)
    F1_e, F2_e, F3_e = solve_3ch_swave(s_ev, P1_e, K, g2/20.0, g3/20.0)
    # Direct/indirect split at s_th1 for JPAC zeta_th (Eq. 11 of 2305.01449)
    F1_dir, _, _ = solve_3ch_swave(np.array([s_th1]), np.array([P1_e[0]]), K, 0.0, 0.0)
    F1_ind, _, _ = solve_3ch_swave(np.array([s_th1]), np.array([0.0]), K, g2/20.0, g3/20.0)
    zeta_th = float(abs(F1_dir[0]) / (abs(F1_dir[0]) + abs(F1_ind[0])))
    Ts = []
    for sv in s_ev[1:]:
        Gs = np.array([complex(chew_mandelstam(sv, m1, m2)) for m1, m2 in CHANS])
        Ts.append(np.linalg.solve(np.eye(3) - K @ np.diag(Gs), K))
    D2 = abs(Ts[0][0,1] * F2_e[1]) / abs(F1_e[1])
    D3 = abs(Ts[1][0,2] * F3_e[2]) / abs(F1_e[2])
    rho2_10 = float(cm_mom(s_10, MLAMC, MD0) / (8*math.pi*math.sqrt(s_10)))
    rho3_10 = float(cm_mom(s_10, MLAMC, MD0S) / (8*math.pi*math.sqrt(s_10)))
    eps2_10 = rho2_10 * abs(Ts[2][0,1] * F2_e[3]) / abs(F1_e[3])
    eps3_10 = rho3_10 * abs(Ts[2][0,2] * F3_e[3]) / abs(F1_e[3])
    sig2_10 = HC2_NB * rho2_10 / (s_10 - MP**2) * abs(F2_e[3])**2
    sig3_10 = HC2_NB * rho3_10 / (s_10 - MP**2) * abs(F3_e[3])**2
    return dict(zeta_th=zeta_th, D2=D2, D3=D3, eps2_10=eps2_10, eps3_10=eps3_10,
                sig2_10=sig2_10, sig3_10=sig3_10,
                df_th2=abs(F1_e[1]-P1_e[1])/abs(P1_e[1]),
                df_th3=abs(F1_e[2]-P1_e[2])/abs(P1_e[2]),
                df_10=abs(F1_e[3]-P1_e[3])/abs(P1_e[3]))

# ==============================================================================
# SECTION 4: OPEN-CHARM DISCONTINUITY PROFILES & GFF SYSTEMATIC ERROR BUDGETS
# ==============================================================================
print("\n================================================================================")
print("SECTION 3: OPEN-CHARM DISCONTINUITY BOUNDS, zeta_th, & GFF SYSTEMATIC BUDGETS")
print("================================================================================")

pts_142 = build_dataset(False, True, True)
pts_173 = build_dataset(True, True, True)
pts_145 = build_dataset(True, False, True)
pts_125 = build_dataset(True, True, False) + [
    dict(exp="007", kind="diff", E=r["E"], abst=r["abst"], val=r["val"], err_pt=r["tot"], E_low=r["E_low"], E_high=r["E_high"])
    for r in DATA["jpsi007_diff"]
]

# 3A. Prescription I (Holographic QCD): Pre-CLAS12 (142), Post-CLAS12 full (173), diff-only (145), non-overlap (125)
holo_summary = {}
for key, lbl, plist, do_grid in [
    ("142", "Pre-CLAS12 Full (142 pts)", pts_142, True),
    ("173", "Post-CLAS12 Full (173 pts)", pts_173, True),
    ("145", "Post-CLAS12 Diff-Only (145 pts)", pts_145, True),
    ("125", "Post-CLAS12 Non-Overlap (125 pts)", pts_125, True),
]:
    ev = HoloCoupledEvaluator(plist)
    r0 = minimize(lambda p: ev.chi2(p[0], p[1], p[2])[0] if (0.3<p[0]<5 and 0.3<p[2]<5) else 1e9,
                  [1.66, -0.38, 1.32], method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-8})
    mA0, C00, mC0 = r0.x; c2_0 = r0.fun; rm0, rs0 = radii_from_tripole(mA0, C00)
    # Hessian stat errors
    H = np.zeros((3, 3)); eps = 1e-3
    for i in range(3):
        for j in range(i, 3):
            ei = np.zeros(3); ei[i] = eps; ej = np.zeros(3); ej[j] = eps
            H[i,j] = H[j,i] = (ev.chi2(*(r0.x+ei+ej))[0] - ev.chi2(*(r0.x+ei-ej))[0] - ev.chi2(*(r0.x-ei+ej))[0] + ev.chi2(*(r0.x-ei-ej))[0]) / (4*eps*eps)
    cov0 = np.linalg.inv(0.5 * H); st0 = np.sqrt(np.diag(cov0))
    drm_dA = (radii_from_tripole(mA0+1e-4, C00)[0] - radii_from_tripole(mA0-1e-4, C00)[0])/2e-4
    drm_dC = (radii_from_tripole(mA0, C00+1e-4)[0] - radii_from_tripole(mA0, C00-1e-4)[0])/2e-4
    drs_dA = (radii_from_tripole(mA0+1e-4, C00)[1] - radii_from_tripole(mA0-1e-4, C00)[1])/2e-4
    drs_dC = (radii_from_tripole(mA0, C00+1e-4)[1] - radii_from_tripole(mA0, C00-1e-4)[1])/2e-4
    st_rm0 = math.sqrt(drm_dA**2*cov0[0,0] + 2*drm_dA*drm_dC*cov0[0,1] + drm_dC**2*cov0[1,1])
    st_rs0 = math.sqrt(drs_dA**2*cov0[0,0] + 2*drs_dA*drs_dC*cov0[0,1] + drs_dC**2*cov0[1,1])

    r1 = minimize(lambda p: ev.chi2(p[0], p[1], p[2], K_BASE, p[3]/20.0, p[4]/20.0)[0] if (0.3<p[0]<5 and 0.3<p[2]<5) else 1e9,
                  [1.59, -0.46, 1.12, -2.2, 1.4], method="Nelder-Mead", options={"maxiter": 10000, "xatol": 1e-8})
    mA1, C01, mC1, g2_1, g3_1 = r1.x; c2_1 = r1.fun; rm1, rs1 = radii_from_tripole(mA1, C01)
    obs1 = compute_oc_metrics(mA1, C01, mC1, K_BASE, g2_1, g3_1, "holo")

    recs_68, recs_90, recs_95 = [], [], []
    for g2 in np.linspace(-4.5, 2.5, 15):
        xw = [mA1, C01, mC1]
        for g3 in np.linspace(-1.5, 3.5, 11):
            rr = minimize(lambda p: ev.chi2(p[0], p[1], p[2], K_BASE, g2/20.0, g3/20.0)[0] if (0.35<p[0]<4.5 and 0.35<p[2]<4.5) else 1e9,
                          xw, method="Nelder-Mead", options={"maxiter": 350, "xatol": 1e-3, "fatol": 1e-3})
            xw = list(rr.x); dc = rr.fun - c2_1
            if dc <= 5.99:
                ob = compute_oc_metrics(rr.x[0], rr.x[1], rr.x[2], K_BASE, g2, g3, "holo")
                rm, rs = radii_from_tripole(rr.x[0], rr.x[1])
                rec = dict(g2=g2, g3=g3, mA=rr.x[0], C0=rr.x[1], mC=rr.x[2], rm=rm, rs=rs, **ob)
                recs_95.append(rec)
                if dc <= 4.61: recs_90.append(rec)
                if dc <= 2.30: recs_68.append(rec)
    holo_summary[key] = dict(mA0=mA0, C00=C00, mC0=mC0, st0=st0, rm0=rm0, rs0=rs0, st_rm0=st_rm0, st_rs0=st_rs0,
                             mA1=mA1, C01=C01, mC1=mC1, g2_1=g2_1, g3_1=g3_1, c2_0=c2_0, c2_1=c2_1,
                             obs1=obs1, recs_68=recs_68, recs_90=recs_90, recs_95=recs_95)
    print(f"  [Holo {lbl}]:")
    print(f"    Smooth : chi2={c2_0:.2f}/{len(plist)-3}, mA={mA0:.3f}+-{st0[0]:.3f}, C0={C00:+.3f}+-{st0[1]:.3f}, mC={mC0:.3f}+-{st0[2]:.3f}, rm={rm0:.3f}+-{st_rm0:.3f}, rs={rs0:.3f}+-{st_rs0:.3f}")
    print(f"    OC Best: chi2={c2_1:.2f} (dchi2={c2_0-c2_1:.2f}), mA={mA1:.3f}, C0={C01:+.3f}, mC={mC1:.3f}, rm={rm1:.3f}, rs={rs1:.3f}, g=({g2_1:+.2f},{g3_1:+.2f}), D=({obs1['D2']:.1f},{obs1['D3']:.1f}), sigOC(10)=({obs1['sig2_10']:.2f},{obs1['sig3_10']:.2f}) nb")
    print(f"    90% CL zeta_th in [{min(r['zeta_th'] for r in recs_90):.3f}, {max(r['zeta_th'] for r in recs_90):.3f}] (best {obs1['zeta_th']:.3f})")
    if recs_68:
        print(f"    68% CL GFF env: mA=[{min(r['mA'] for r in recs_68):.3f},{max(r['mA'] for r in recs_68):.3f}], C0=[{min(r['C0'] for r in recs_68):+.3f},{max(r['C0'] for r in recs_68):+.3f}], mC=[{min(r['mC'] for r in recs_68):.3f},{max(r['mC'] for r in recs_68):.3f}], rm=[{min(r['rm'] for r in recs_68):.3f},{max(r['rm'] for r in recs_68):.3f}], rs=[{min(r['rs'] for r in recs_68):.3f},{max(r['rs'] for r in recs_68):.3f}]")
    print(f"    95% CL OC env : D2<={max(r['D2'] for r in recs_95):.1f}, D3<={max(r['D3'] for r in recs_95):.1f}, eps(10)<=({max(r['eps2_10'] for r in recs_95):.3f},{max(r['eps3_10'] for r in recs_95):.3f})")
    print(f"    95% CL GFF env: mA=[{min(r['mA'] for r in recs_95):.3f},{max(r['mA'] for r in recs_95):.3f}], C0=[{min(r['C0'] for r in recs_95):+.3f},{max(r['C0'] for r in recs_95):+.3f}], mC=[{min(r['mC'] for r in recs_95):.3f},{max(r['mC'] for r in recs_95):.3f}], rm=[{min(r['rm'] for r in recs_95):.3f},{max(r['rm'] for r in recs_95):.3f}], rs=[{min(r['rs'] for r in recs_95):.3f},{max(r['rs'] for r in recs_95):.3f}]")

assert holo_summary["173"]["c2_0"] - holo_summary["173"]["c2_1"] > 7.5
assert holo_summary["145"]["c2_0"] - holo_summary["145"]["c2_1"] > 9.0
assert holo_summary["125"]["c2_0"] - holo_summary["125"]["c2_1"] < 0.5
assert min(r["zeta_th"] for r in holo_summary["173"]["recs_90"]) > 0.80

# 3B. Effective-Range Elastic J/psi p FSI Check (HAL QCD 2410.22755: a_0=+0.30 fm, r_0=1.5 fm)
ev173 = HoloCoupledEvaluator(pts_173)
q1_u = cm_mom(ev173.uniq_s, MPSI, MP)
K11_hal = (8.0 * math.pi * (MPSI + MP)) / (1.0 / (0.30 / HC_FM) + 0.5 * (1.5 / HC_FM) * q1_u**2)
r_hal_no = minimize(lambda p: ev173.chi2(p[0], p[1], p[2], None, 0.0, 0.0, K11_hal)[0] if (0.3<p[0]<5 and 0.3<p[2]<5) else 1e9,
                    [1.68, -0.39, 1.31], method="Nelder-Mead", options={"maxiter": 4000})
r_hal_oc = minimize(lambda p: ev173.chi2(p[0], p[1], p[2], K_BASE, p[3]/20.0, p[4]/20.0, K11_hal)[0] if (0.3<p[0]<5 and 0.3<p[2]<5) else 1e9,
                    [1.60, -0.46, 1.13, -2.2, 1.4], method="Nelder-Mead", options={"maxiter": 6000})
assert abs(r_hal_no.fun - 164.18) < 0.15 and abs(r_hal_oc.x[1] - (-0.460)) < 0.02
print(f"  [HAL QCD Elastic FSI a=+0.30 fm, r0=1.5 fm]: no-OC chi2={r_hal_no.fun:.2f} (mA={r_hal_no.x[0]:.3f}, C0={r_hal_no.x[1]:+.3f}, mC={r_hal_no.x[2]:.3f}) | +OC chi2={r_hal_oc.fun:.2f} (mA={r_hal_oc.x[0]:.3f}, C0={r_hal_oc.x[1]:+.3f}, mC={r_hal_oc.x[2]:.3f})")

# 3C. Prescription IIa (LO Collinear GPD xi>0.4, 101 diff pts) - Two-Branch Solution & Profile
pts_gpd101 = build_dataset(True, False, True, xi_cut=0.4)
evg = GPDCoupledEvaluator(pts_gpd101)
rg0 = minimize(lambda p: evg.chi2(p[0], p[1], p[2]) if (0.3<p[0]<5 and 0.3<p[2]<5 and -5<p[1]<5) else 1e9,
               [2.08, -1.20, 0.91], method="Nelder-Mead", options={"maxiter": 8000, "xatol": 1e-8})
rg_A = minimize(lambda p: evg.chi2(p[0], p[1], p[2], K_BASE, p[3]/20.0, p[4]/20.0) if (0.3<p[0]<5 and 0.3<p[2]<5 and -5<p[1]<5) else 1e9,
                [2.56, -0.37, 1.88, 6.09, -5.41], method="Nelder-Mead", options={"maxiter": 10000, "xatol": 1e-8})
rg_B = minimize(lambda p: evg.chi2(p[0], p[1], p[2], K_BASE, p[3]/20.0, p[4]/20.0) if (0.3<p[0]<5 and 0.3<p[2]<5 and -5<p[1]<5) else 1e9,
                [2.00, -1.31, 0.86, -1.75, -0.68], method="Nelder-Mead", options={"maxiter": 10000, "xatol": 1e-8})
obs_gA = compute_oc_metrics(*rg_A.x[:3], K_BASE, rg_A.x[3], rg_A.x[4], "gpd")
obs_gB = compute_oc_metrics(*rg_B.x[:3], K_BASE, rg_B.x[3], rg_B.x[4], "gpd")
rm_g0, rs_g0 = radii_from_tripole(rg0.x[0], rg0.x[1])
rm_gA, rs_gA = radii_from_tripole(rg_A.x[0], rg_A.x[1])
rm_gB, rs_gB = radii_from_tripole(rg_B.x[0], rg_B.x[1])
assert rg0.fun - rg_A.fun > 34.0 and rg0.fun - rg_B.fun > 28.0
print(f"  [LO GPD 101 pts]:")
print(f"    Smooth  : chi2={rg0.fun:.2f}/98, mA={rg0.x[0]:.3f}, C0={rg0.x[1]:+.3f}, mC={rg0.x[2]:.3f}, rm={rm_g0:.3f}, rs={rs_g0:.3f}")
print(f"    Branch A: chi2={rg_A.fun:.2f} (dchi2={rg0.fun-rg_A.fun:.2f}), mA={rg_A.x[0]:.3f}, C0={rg_A.x[1]:+.3f}, mC={rg_A.x[2]:.3f}, rm={rm_gA:.3f}, rs={rs_gA:.3f}, g=({rg_A.x[3]:+.2f},{rg_A.x[4]:+.2f}), sigOC(10)=({obs_gA['sig2_10']:.2f},{obs_gA['sig3_10']:.2f}) nb")
print(f"    Branch B: chi2={rg_B.fun:.2f} (dchi2={rg0.fun-rg_B.fun:.2f}), mA={rg_B.x[0]:.3f}, C0={rg_B.x[1]:+.3f}, mC={rg_B.x[2]:.3f}, rm={rm_gB:.3f}, rs={rs_gB:.3f}, g=({rg_B.x[3]:+.2f},{rg_B.x[4]:+.2f}), sigOC(10)=({obs_gB['sig2_10']:.2f},{obs_gB['sig3_10']:.2f}) nb")

# 3D. Prescription IIb (NLO GPD xi>0.5, exact 38 pts of Syamtomov 2609.14027)
r_nlo0 = minimize(lambda p: eval_nlo38_chi2(p[0], p[1], p[2], 1.26, -0.27, 1.10) if (0.3<p[0]<5 and 0.3<p[2]<5 and -6<p[1]<3) else 1e9,
                  [2.02, -2.19, 0.83], method="Nelder-Mead", options={"maxiter": 6000})
r_nloOC = minimize(lambda p: eval_nlo38_chi2(p[0], p[1], p[2], 1.26, -0.27, 1.10, p[3], p[4]) if (0.3<p[0]<5 and 0.3<p[2]<5 and -6<p[1]<3) else 1e9,
                   [2.52, -0.30, 2.18, 5.32, -4.83], method="Nelder-Mead", options={"maxiter": 8000})
assert r_nlo0.fun - r_nloOC.fun > 12.0 and r_nloOC.fun < c2_syam
print(f"  [NLO GPD 38 pts (Lattice quark fixed)]: Smooth chi2={r_nlo0.fun:.2f} (C0={r_nlo0.x[1]:+.3f}) -> +Unitary OC chi2={r_nloOC.fun:.2f} (dchi2={r_nlo0.fun-r_nloOC.fun:.2f}, mAg={r_nloOC.x[0]:.3f}, Cg0={r_nloOC.x[1]:+.3f}, mCg={r_nloOC.x[2]:.3f}) [beats Syamtomov 6p runaway {c2_syam:.2f}!]")

# 3E. Form factor A_g(t), C_g(t) systematic table at -t = 0, 0.5, 1.0, 2.0, 3.0 GeV^2 (Holo 173 vs Lattice Pefkou 2022)
print("  [Form Factor Envelope A_g(t), C_g(t) (Holo 173 vs Pefkou 2022 Lattice)]:")
for abst_v in [0.0, 0.5, 1.0, 2.0, 3.0]:
    tv = -abst_v
    h = holo_summary["173"]
    Ah0 = 0.414 / (1.0 - tv/h["mA0"]**2)**3; Ch0 = h["C00"] / (1.0 - tv/h["mC0"]**2)**3
    Ah95 = [0.414 / (1.0 - tv/r["mA"]**2)**3 for r in h["recs_95"]]
    Ch95 = [r["C0"] / (1.0 - tv/r["mC"]**2)**3 for r in h["recs_95"]]
    Alat = 0.414 / (1.0 - tv/1.641**2)**3; Clat = -0.483 / (1.0 - tv/1.07**2)**3
    assert min(Ch95) <= Clat <= max(Ch95)
    print(f"    -t={abst_v:3.1f}: A_g Lat={Alat:.4f}, Holo sm={Ah0:.4f}, 95%=[{min(Ah95):.4f},{max(Ah95):.4f}] | C_g Lat={Clat:+.4f}, Holo sm={Ch0:+.4f}, 95%=[{min(Ch95):+.4f},{max(Ch95):+.4f}]")

# 3F. CLAS12 2026 Deuteron Bound-n/p Isospin Ratio Constraint (2609.03579)
bp_d = DATA["deut_p_diff"]; bn_d = DATA["deut_n_diff"]
def chi2_deut(p):
    A0, B, R = p
    if A0 <= 0 or B <= 0 or R <= 0: return 1e9
    c2 = 0.0
    for r in bp_d:
        er = math.hypot(r["stat"], math.sqrt(max(r["syst"]**2 - (OMEGA_C_REL*r["val"])**2, 0.0)))
        c2 += ((r["val"] - A0 * math.exp(-B * r["abst"])) / er)**2
    for r in bn_d:
        er = math.hypot(r["stat"], math.sqrt(max(r["syst"]**2 - (OMEGA_C_REL*r["val"])**2, 0.0)))
        c2 += ((r["val"] - R * A0 * math.exp(-B * r["abst"])) / er)**2
    return c2
rd = minimize(chi2_deut, [1.2, 1.1, 1.0], method="Nelder-Mead", options={"xatol": 1e-8})
R_hat = rd.x[2]
def prof_R(Rv): return minimize(lambda p: chi2_deut([p[0], p[1], Rv]), rd.x[:2], method="Nelder-Mead").fun
R_lo = next(R_hat - dR for dR in np.linspace(0.01, 0.6, 120) if prof_R(R_hat - dR) - rd.fun >= 1.0)
R_hi = next(R_hat + dR for dR in np.linspace(0.01, 0.6, 120) if prof_R(R_hat + dR) - rd.fun >= 1.0)
sig_R_uc = 0.5 * (R_hi - R_lo); sig_R_tot = math.hypot(sig_R_uc, 0.10 * R_hat)
R_lo95 = max(R_hat - 1.96*sig_R_tot, 0.01); R_hi95 = R_hat + 1.96*sig_R_tot
dI1_max = max(abs(math.sqrt(R_lo95)-1)/(math.sqrt(R_lo95)+1), abs(math.sqrt(R_hi95)-1)/(math.sqrt(R_hi95)+1))
assert abs(R_hat - 1.044) < 0.01 and dI1_max < 0.15
print(f"  [CLAS12 Deuteron 11-pt Joint Isospin Fit]: R_n/p={R_hat:.3f}+-{sig_R_uc:.3f}(uc)+-{sig_R_tot:.3f}(+10%eff), chi2={rd.fun:.2f}/8 -> 95% CL [{R_lo95:.2f}, {R_hi95:.2f}] => |Re(M_I=1/M_I=0)|<={dI1_max:.3f}")

# ==============================================================================
# SECTION 4: VMD-FREE UNITARY P_c POLE-RESIDUE BOUNDS (FLUX-CONSISTENT BIN-AVERAGED)
# ==============================================================================
print("\n================================================================================")
print("SECTION 4: VMD-FREE UNITARY P_c POLE-RESIDUE UPPER BOUNDS vs INTERFERENCE PHASE")
print("================================================================================")

mA0_173, C00_173, mC0_173 = holo_summary["173"]["mA0"], holo_summary["173"]["C00"], holo_summary["173"]["mC0"]
c2_0_173 = holo_summary["173"]["c2_0"]
pred_base_0 = ev173.predict(mA0_173, C00_173, mC0_173)

def fast_chi2(m):
    tot = 0.0
    for en, dn in [("gluex", SCALE_GLUEX), ("007", SCALE_007), ("clas12", SCALE_CLAS12)]:
        mk = (ev173.exps == en)
        d = ev173.val[mk]; mm = m[mk]; s = ev173.err[mk]
        nh = (np.sum(d*mm/s**2) + dn**(-2)) / (np.sum(mm**2/s**2) + dn**(-2))
        tot += float(np.sum(((d - nh*mm)/s)**2) + ((nh - 1.0)/dn)**2)
    return tot

def scan_cdd_pole(name, MR, GR, chan_inel=2):
    E_R = (MR**2 - MP**2) / (2.0 * MP); dE_R = MR * GR / MP; sR = MR**2
    sheet = (-1, -1, -1) if MR > (MLAMC + MD0S) else (-1, -1, +1)
    point_meta = []; all_E = []
    for p in pts_173:
        elo, ehi = p["E_low"], p["E_high"]
        near = (elo - 12.0*dE_R <= E_R <= ehi + 12.0*dE_R)
        if not near:
            En = np.array([p["E"]]); Wn = np.array([1.0])
        else:
            if elo < E_R < ehi:
                cuts = sorted(set([elo, max(elo, E_R-4*dE_R), max(elo, E_R-dE_R), E_R, min(ehi, E_R+dE_R), min(ehi, E_R+4*dE_R), ehi]))
                Enl, Wnl = [], []
                for a, b in zip(cuts[:-1], cuts[1:]):
                    if b - a < 1e-9: continue
                    Enl.append(0.5*(a+b) + 0.5*(b-a)*GL8_X)
                    Wnl.append(0.5*(b-a)/(ehi-elo)*GL8_W)
                En = np.concatenate(Enl); Wn = np.concatenate(Wnl)
            else:
                En = 0.5*(elo+ehi) + 0.5*(ehi-elo)*GL32_X; Wn = 0.5*GL32_W
            if ehi - elo > 1e-6:
                Em = 0.5*(elo+ehi); u = (En-Em)/(0.5*(ehi-elo)); ub = (p["E"]-Em)/(0.5*(ehi-elo))
                c_lin = max(-0.95, min(0.95, 3.0*ub))
                wf = 1.0 + c_lin*u; Wn = Wn*wf / np.sum(Wn*wf)
        st = len(all_E); all_E.extend(En.tolist()); en = len(all_E)
        point_meta.append((p["kind"], p["abst"], st, en, Wn))
    all_s = s_from_Eg(np.array(all_E))
    uniq_s, s_inv = np.unique(all_s, return_inverse=True)
    tmin_u, tmax_u = t_limits(uniq_s)
    tg_u = 0.5*(tmin_u[:,None]+tmax_u[:,None]) + 0.5*(tmin_u[:,None]-tmax_u[:,None])*GL_Z[None,:]
    sg_u = np.broadcast_to(uniq_s[:,None], tg_u.shape)
    M_sm_u = amp_holo_smooth(sg_u, tg_u, mA0_173, C00_173, mC0_173)
    P1_u = 0.5 * np.sum(M_sm_u * GL_W[None,:], axis=1)
    tot_factor_u = (tmin_u - tmax_u) * HC2_NB / (16.0 * math.pi * (uniq_s - MP**2)**2)

    tminR, tmaxR = t_limits(sR); tgR = 0.5*(tminR+tmaxR) + 0.5*(tminR-tmaxR)*GL_Z
    P1_R = 0.5 * float(np.sum(amp_holo_smooth(np.full_like(tgR, sR), tgR, mA0_173, C00_173, mC0_173) * GL_W))
    r_unit = MR * GR * abs(P1_R)

    M0_sq, g = cdd_params(MR, GR, 0.02, chan_inel)
    G1_u = chew_mandelstam(uniq_s, *CHANS[0]); G2_u = chew_mandelstam(uniq_s, *CHANS[1]); G3_u = chew_mandelstam(uniq_s, *CHANS[2])
    GI_u = [G1_u, G2_u, G3_u][chan_inel - 1]
    denom_u = M0_sq - uniq_s - (g[0]**2*G1_u + g[1]**2*G2_u + g[2]**2*G3_u)
    def D_s(s_c):
        Gs = [complex(chew_mandelstam(s_c, *CHANS[k], sheet=sheet[k])) for k in range(3)]
        return M0_sq - s_c - sum(g[k]**2 * Gs[k] for k in range(3))
    rp = minimize(lambda x: abs(D_s((x[0]+1j*x[1])**2))**2, [MR, -0.5*GR], method="Nelder-Mead", options={"xatol":1e-11,"fatol":1e-22})
    s_P = (rp.x[0] + 1j*rp.x[1])**2
    Dp = (D_s(s_P+1e-6) - D_s(s_P-1e-6)) / 2e-6
    G1_P = complex(chew_mandelstam(s_P, *CHANS[0], sheet=sheet[0]))
    GI_P = complex(chew_mandelstam(s_P, *CHANS[chan_inel-1], sheet=sheet[chan_inel-1]))

    diff_slices = []
    for idx, (kind, abst, st, en, wn) in enumerate(point_meta):
        if kind == "diff":
            s_l = all_s[st:en]; tmin_l, tmax_l = t_limits(s_l)
            t_l = np.clip(np.full_like(s_l, -abst), tmax_l, tmin_l)
            Msm_l = amp_holo_smooth(s_l, t_l, mA0_173, C00_173, mC0_173)
            pr_l = HC2_NB / (16.0 * math.pi * (s_l - MP**2)**2)
            diff_slices.append((idx, st, en, wn, Msm_l, pr_l))
    tot_slices = [(idx, st, en, wn) for idx, (kind, abst, st, en, wn) in enumerate(point_meta) if kind == "tot"]

    def pred_r_phi(r_mag, phi):
        tnum = -(r_mag * np.exp(1j*phi))*Dp/g[0] - g[0]*G1_P*P1_R
        Pinel = tnum.imag / (g[chan_inel-1]*GI_P.imag)
        cR = tnum.real - g[chan_inel-1]*GI_P.real*Pinel
        dF_u = ((cR + g[0]*G1_u*P1_u + g[chan_inel-1]*GI_u*Pinel) / denom_u) * g[0]
        pred = pred_base_0.copy()
        dsig_u = tot_factor_u * (2.0 * P1_u * np.real(dF_u) + np.abs(dF_u)**2)
        for idx, st, en, wn in tot_slices:
            pred[idx] = max(pred_base_0[idx] + float(np.sum(wn * dsig_u[s_inv[st:en]])), 1e-12)
        for idx, st, en, wn, Msm_l, pr_l in diff_slices:
            df_l = dF_u[s_inv[st:en]]
            pred[idx] = max(pred_base_0[idx] + float(np.sum(wn * pr_l * (2.0*Msm_l*np.real(df_l) + np.abs(df_l)**2))), 1e-12)
        return pred

    phis = np.linspace(-math.pi, math.pi, 32, endpoint=False)
    etas, rms = [], []
    for phi in phis:
        elo, ehi = 0.0, 0.3
        while fast_chi2(pred_r_phi(ehi*r_unit, phi)) - c2_0_173 < 3.84 and ehi < 25.0:
            elo = ehi; ehi *= 1.6
        for _ in range(10):
            mid = 0.5*(elo+ehi)
            if fast_chi2(pred_r_phi(mid*r_unit, phi)) - c2_0_173 >= 3.84: ehi = mid
            else: elo = mid
        etas.append(ehi); rms.append(ehi*r_unit)
    imin = int(np.argmin(etas)); imax = int(np.argmax(etas))
    pi_R = (sR - MP**2)/(2*MR); q1_R = float(cm_mom(sR, MPSI, MP))
    def conv(rm):
        sq = rm * math.sqrt(pi_R*q1_R) / (4*math.pi*MR**2*2.0)
        br = sq / (GR * G_GPSI * math.sqrt((pi_R/q1_R)*(2.0/3.0)))
        spk = HC2_NB * (q1_R/(8*math.pi*MR*(sR-MP**2))) * (rm/(MR*GR))**2
        return sq*1e6, br*100.0, spk
    sq_c, br_c, sp_c = conv(rms[imin]); sq_d, br_d, sp_d = conv(rms[imax])
    ratio = etas[imax] / etas[imin]
    assert ratio > 4.0
    # Compute induced GFF envelope at 8 phase points along 95% CL boundary
    mAs_p, C0s_p, mCs_p = [mA0_173], [C00_173], [mC0_173]
    for ip_k in range(0, 32, 4):
        ex_v = pred_r_phi(rms[ip_k], phis[ip_k]) - pred_base_0
        rrp = minimize(lambda p: fast_chi2(np.maximum(ev173.predict(p[0], p[1], p[2]) + ex_v, 1e-12)) if (0.4<p[0]<4 and 0.4<p[2]<4) else 1e9,
                       [mA0_173, C00_173, mC0_173], method="Nelder-Mead", options={"maxiter": 400})
        mAs_p.append(rrp.x[0]); C0s_p.append(rrp.x[1]); mCs_p.append(rrp.x[2])
    print(f"  {name:10s} (M={MR:.4f}, G={GR*1000:5.1f} MeV): Constr |r_P|<{rms[imin]:.3e} ({sq_c:4.2f} keV, BR<{br_c:4.2f}%) | Destr |r_P|<{rms[imax]:.3e} ({sq_d:5.2f} keV, BR<{br_d:4.2f}%, sig_pk<{sp_d:.3f} nb) | Ratio={ratio:.2f}x | GFF mA=[{min(mAs_p):.3f},{max(mAs_p):.3f}], C0=[{min(C0s_p):+.3f},{max(C0s_p):+.3f}], mC=[{min(mCs_p):.3f},{max(mCs_p):.3f}]")
    return ratio, br_d

ratios_pc = {}
for nm, MR, GR in [("Pc(4312)+", 4.3119, 0.0098), ("Pc(4440)+", 4.4403, 0.0206), ("Pc(4457)+", 4.4573, 0.0064), ("Pc(4380)+", 4.3800, 0.2050), ("Pc(4211)", 4.2113, 0.0476)]:
    ratios_pc[nm] = scan_cdd_pole(nm, MR, GR, 2)
assert ratios_pc["Pc(4312)+"][0] > 12.0 and ratios_pc["Pc(4440)+"][1] < 1.1

# ==============================================================================
# SECTION 5: 12-INDEPENDENT-HELICITY AMPLITUDE POLARIZATION & DEGENERACY BREAKING
# ==============================================================================
print("\n================================================================================")
print("SECTION 5: 12-HELICITY PHASE-SENSITIVE OBSERVABLES & DEGENERACY BREAKING")
print("================================================================================")

LPSI = [+1, 0, -1]; LPF = [+0.5, -0.5]; LGAM = [+1, -1]; LPI = [+0.5, -0.5]

def wigner_d_half(lam, mu, theta):
    c, s = math.cos(0.5*theta), math.sin(0.5*theta)
    if lam == 0.5 and mu == 0.5: return c
    if lam == 0.5 and mu == -0.5: return -s
    if lam == -0.5 and mu == 0.5: return s
    if lam == -0.5 and mu == -0.5: return c
    return 0.0

def wigner_d_3half(lam, mu, theta):
    c, s = math.cos(0.5*theta), math.sin(0.5*theta)
    c2, s2, s3 = c*c, s*s, math.sqrt(3.0)
    if lam == 1.5:
        return {1.5: c**3, 0.5: -s3*c2*s, -0.5: s3*c*s2, -1.5: -s**3}[mu]
    if lam == 0.5:
        return {1.5: s3*c2*s, 0.5: c*(3*c2-2), -0.5: -s*(3*c2-1), -1.5: s3*c*s2}[mu]
    if lam == -0.5:
        return {1.5: s3*c*s2, 0.5: s*(3*c2-1), -0.5: c*(3*c2-2), -1.5: -s3*c2*s}[mu]
    if lam == -1.5:
        return {1.5: s**3, 0.5: s3*c*s2, -0.5: s3*c2*s, -1.5: c**3}[mu]
    return 0.0

def cg_swave(J, l1, l2):
    m1, m2 = l1, -l2; m = m1 + m2
    if abs(m) > J + 1e-9: return 0.0
    if abs(J - 0.5) < 1e-9:
        if m == 0.5: return math.sqrt(2.0/3.0) if (m1==1 and m2==-0.5) else (-math.sqrt(1.0/3.0) if (m1==0 and m2==0.5) else 0.0)
        if m == -0.5: return math.sqrt(1.0/3.0) if (m1==0 and m2==-0.5) else (-math.sqrt(2.0/3.0) if (m1==-1 and m2==0.5) else 0.0)
    if abs(J - 1.5) < 1e-9:
        if abs(m) == 1.5: return 1.0 if ((m==1.5 and m1==1 and m2==0.5) or (m==-1.5 and m1==-1 and m2==-0.5)) else 0.0
        if m == 0.5: return math.sqrt(1.0/3.0) if (m1==1 and m2==-0.5) else (math.sqrt(2.0/3.0) if (m1==0 and m2==0.5) else 0.0)
        if m == -0.5: return math.sqrt(2.0/3.0) if (m1==0 and m2==-0.5) else (math.sqrt(1.0/3.0) if (m1==-1 and m2==0.5) else 0.0)
    return 0.0

def build_helicity_tensor(Mpp, Mmp, dF12, dF32, theta):
    M = np.zeros((3, 2, 2, 2), dtype=np.complex128)
    M[0,0,0,0] += Mpp; M[0,1,0,1] += Mpp; M[0,1,0,0] += Mmp; M[0,0,0,1] += -Mmp
    M[2,1,1,1] += Mpp; M[2,0,1,0] += Mpp; M[2,0,1,1] += -Mmp; M[2,1,1,0] += Mmp
    N12, N32 = math.sqrt(3.0), math.sqrt(1.5)
    for ip, lp in enumerate(LPSI):
        for ifp, lpf in enumerate(LPF):
            mu = lp - lpf
            c12f, c32f = cg_swave(0.5, lp, lpf), cg_swave(1.5, lp, lpf)
            for ig, lg in enumerate(LGAM):
                for iip, lpi in enumerate(LPI):
                    lam = lg - lpi
                    if dF12 != 0.0 and abs(lam) <= 0.5 and abs(mu) <= 0.5:
                        M[ip, ifp, ig, iip] += N12 * cg_swave(0.5, lg, lpi) * c12f * wigner_d_half(lam, mu, theta) * dF12
                    if dF32 != 0.0 and abs(lam) <= 1.5 and abs(mu) <= 1.5:
                        M[ip, ifp, ig, iip] += N32 * cg_swave(1.5, lg, lpi) * c32f * wigner_d_3half(lam, mu, theta) * dF32
    return M

def helicity_obs(M):
    # Exact parity check
    for ip, lp in enumerate(LPSI):
        for ifp, lpf in enumerate(LPF):
            for ig, lg in enumerate(LGAM):
                for iip, lpi in enumerate(LPI):
                    sgn = (-1) ** int(round((lg - lpi) - (lp - lpf)))
                    assert abs(M[2-ip, 1-ifp, 1-ig, 1-iip] - sgn * M[ip, ifp, ig, iip]) < 1e-13
    Mp = M[:, :, 0, :]; Mm = M[:, :, 1, :]
    N = float(np.sum(np.abs(Mp)**2))
    rho0_00 = float(np.sum(np.abs(Mp[1])**2)) / N
    Re_rho0_10 = float(np.real(np.sum((Mp[0] - Mp[2]) * np.conj(Mp[1])))) / (2.0 * N)
    rho1_11 = float(np.real(np.sum(Mm[0] * np.conj(Mp[0])))) / N
    rho1_00 = float(np.real(np.sum(Mm[1] * np.conj(Mp[1])))) / N
    Sigma = 2.0 * rho1_11 + rho1_00
    A1 = np.sum(Mm[0] * np.conj(Mp[2])) / N; B1 = np.sum(Mp[0] * np.conj(Mm[2])) / N
    P_sigma = float(np.real(A1 + B1)) - rho1_00
    Im_rho3_10 = float(np.imag(np.sum((Mp[0] + Mp[2]) * np.conj(Mp[1])))) / (2.0 * N)
    T_asym = (2.0 / N) * float(np.imag(np.sum(np.conj(Mp[:, :, 0]) * Mp[:, :, 1])))
    sig_pp = float(np.sum(np.abs(Mp[:, :, 0])**2)); sig_pm = float(np.sum(np.abs(Mp[:, :, 1])**2))
    A_LL = (sig_pp - sig_pm) / (sig_pp + sig_pm)
    return dict(amp2=0.5*N, rho0_00=rho0_00, Re_rho0_10=Re_rho0_10, Im_rho3_10=Im_rho3_10, Sigma=Sigma, P_sigma=P_sigma, T=T_asym, A_LL=A_LL)

# Verify exact SCHC null, pure J=1/2-, 3/2- isotropy, and spin-coherence sum rule kappa_0.5^2 + kappa_1.5^2 = 1
o_schc = helicity_obs(build_helicity_tensor(0.35, -0.12, 0.0, 0.0, 0.85))
assert abs(o_schc["P_sigma"] - 1.0) < 1e-13 and max(abs(o_schc[k]) for k in ["rho0_00","Sigma","T","Im_rho3_10","A_LL"]) < 1e-13
k12 = (helicity_obs(build_helicity_tensor(1.0, 0.0, 0.1, 0.0, 0.0))["amp2"] - 1.01) / 0.2
k32 = (helicity_obs(build_helicity_tensor(1.0, 0.0, 0.0, 0.1, 0.0))["amp2"] - 1.01) / 0.2
assert abs(k12**2 + k32**2 - 1.0) < 1e-13
print(f"  Exact 12-helicity parity, SCHC limits, & spin-coherence sum rule verified: kappa(1/2-)={k12:.6f}, kappa(3/2-)={k32:.6f}, sum^2={k12**2+k32**2:.12f}")

def eval_pol_at(Eg, abst, mode, par, J_split=(0.0, 1.0)):
    s = s_from_Eg(Eg); t = -abst; tmin, tmax = t_limits(s)
    th = math.acos(max(-1.0, min(1.0, float((2*t - (tmin+tmax))/(tmin-tmax)))))
    tg = 0.5*(tmin+tmax) + 0.5*(tmin-tmax)*GL_Z
    mA, C0, mC, g2, g3 = par
    if mode == "holo":
        Mpp, Mmp = float(amp_holo_smooth(s, t, mA, C0, mC)), 0.0
        P1 = 0.5 * float(np.sum(amp_holo_smooth(np.full_like(tg, s), tg, mA, C0, mC) * GL_W))
    else:
        Mpp, Mmp = evg.helicity_amps(t, xi_gpd(s, t), mA, C0, mC)
        Mpp, Mmp = float(Mpp), float(Mmp)
        Mpp_g, _ = evg.helicity_amps(tg, xi_gpd(s, tg), mA, C0, mC)
        P1 = 0.5 * float(np.sum(Mpp_g * GL_W))
    F1, _, _ = solve_3ch_swave(np.array([s]), np.array([P1]), K_BASE, g2/20.0, g3/20.0)
    dF = complex(F1[0] - P1)
    return helicity_obs(build_helicity_tensor(Mpp, Mmp, J_split[0]*dF, J_split[1]*dF, th))

h173 = holo_summary["173"]
par_holo_oc = (h173["mA1"], h173["C01"], h173["mC1"], h173["g2_1"], h173["g3_1"])
par_gpd_A   = tuple(rg_A.x)
par_gpd_B   = tuple(rg_B.x)

o_h_893  = eval_pol_at(8.93, 1.50, "holo", par_holo_oc)
o_h_893l = eval_pol_at(8.93, 2.50, "holo", par_holo_oc)
o_gA_893 = eval_pol_at(8.93, 1.50, "gpd",  par_gpd_A)
o_gA_25  = eval_pol_at(8.93, 2.50, "gpd",  par_gpd_A)
o_gA_935 = eval_pol_at(9.35, 1.50, "gpd",  par_gpd_A)
o_gB_893 = eval_pol_at(8.93, 1.50, "gpd",  par_gpd_B)
o_gB_935 = eval_pol_at(9.35, 1.50, "gpd",  par_gpd_B)
assert o_h_893["rho0_00"] < 0.01 and o_gA_25["rho0_00"] > 0.20
assert o_gA_935["T"] < -0.40 and o_gB_935["T"] > 0.08
print(f"  Holo OC (8.93, 1.5/2.5) : rho0_00={o_h_893['rho0_00']:.4f}/{o_h_893l['rho0_00']:.4f}, T={o_h_893['T']:+.4f}/{o_h_893l['T']:+.4f}, Im_r310={o_h_893['Im_rho3_10']:+.4f}/{o_h_893l['Im_rho3_10']:+.4f}, A_LL={o_h_893['A_LL']:+.4f}")
print(f"  GPD Branch A (8.93/9.35): rho0_00(8.93,2.5)={o_gA_25['rho0_00']:.4f} [tense w/ GlueX SCHC!], T(8.93,1.5)={o_gA_893['T']:+.4f}, T(9.35,1.5)={o_gA_935['T']:+.4f}, A_LL(8.93,1.5)={o_gA_893['A_LL']:+.4f}")
print(f"  GPD Branch B (8.93/9.35): rho0_00(8.93,1.5)={o_gB_893['rho0_00']:.4f}, T(8.93,1.5)={o_gB_893['T']:+.4f}, T(9.35,1.5)={o_gB_935['T']:+.4f} [55% T swing vs Branch A!]")

# Also check P_c(4312) peak phase-degeneracy breaking at phi=+45 vs +135 deg (identical unpol dsig, opposite T & Im_r310!)
s_pc = 4.3119**2; tmin_p, tmax_p = t_limits(s_pc)
th_pc = math.acos(max(-1.0, min(1.0, float((-3.0 - (tmin_p+tmax_p))/(tmin_p-tmax_p)))))
tg_p = 0.5*(tmin_p+tmax_p) + 0.5*(tmin_p-tmax_p)*GL_Z
Msm_pc = float(amp_holo_smooth(s_pc, -1.50, mA0_173, C00_173, mC0_173))
P1_pc = 0.5 * float(np.sum(amp_holo_smooth(np.full_like(tg_p, s_pc), tg_p, mA0_173, C00_173, mC0_173) * GL_W))
o_p45  = helicity_obs(build_helicity_tensor(Msm_pc, 0.0, 0.0, 1j*0.80*P1_pc*np.exp(1j*math.radians(45)), th_pc))
o_p135 = helicity_obs(build_helicity_tensor(Msm_pc, 0.0, 0.0, 1j*0.80*P1_pc*np.exp(1j*math.radians(135)), th_pc))
assert abs(o_p45["amp2"] - o_p135["amp2"]) < 1e-13 and abs(o_p45["T"] + o_p135["T"]) < 1e-13 and abs(o_p45["T"]) > 0.25
print(f"  P_c(4312) peak (eta=0.80, phi=+45 vs +135): dsig/dsig0={o_p45['amp2']/Msm_pc**2:.3f} (identical!), T={o_p45['T']:+.4f} vs {o_p135['T']:+.4f}, Im_r310={o_p45['Im_rho3_10']:+.4f} vs {o_p135['Im_rho3_10']:+.4f}")

# Kinematic interference check: Large-xi Paradox (8.93, 3.00 vs 10.82, 0.60)
for Eg_k, ab_k in [(8.71, 1.40), (8.93, 3.00), (9.86, 0.80), (10.82, 0.60)]:
    sv = s_from_Eg(Eg_k); tv = -ab_k; tmin_v, tmax_v = t_limits(sv)
    tg = 0.5*(tmin_v+tmax_v) + 0.5*(tmin_v-tmax_v)*GL_Z
    Msm_h = float(amp_holo_smooth(sv, tv, h173["mA1"], h173["C01"], h173["mC1"]))
    P1_h = 0.5 * float(np.sum(amp_holo_smooth(np.full_like(tg, sv), tg, h173["mA1"], h173["C01"], h173["mC1"]) * GL_W))
    dF_h = solve_3ch_swave(np.array([sv]), np.array([P1_h]), K_BASE, h173["g2_1"]/20.0, h173["g3_1"]/20.0)[0][0] - P1_h
    ds_h = (abs(Msm_h + dF_h)**2 - Msm_h**2) / Msm_h**2
    Mpp_g, Mmp_g = evg.helicity_amps(tv, xi_gpd(sv, tv), *rg_A.x[:3])
    Mpp_tg, _ = evg.helicity_amps(tg, xi_gpd(sv, tg), *rg_A.x[:3])
    P1_g = 0.5 * float(np.sum(Mpp_tg * GL_W))
    dF_g = solve_3ch_swave(np.array([sv]), np.array([P1_g]), K_BASE, rg_A.x[3]/20.0, rg_A.x[4]/20.0)[0][0] - P1_g
    ds_g = ((abs(float(Mpp_g) + dF_g)**2 + float(Mmp_g)**2) - (float(Mpp_g)**2 + float(Mmp_g)**2)) / (float(Mpp_g)**2 + float(Mmp_g)**2)
    print(f"  Kinematic map (E={Eg_k:5.2f}, |t|={ab_k:4.2f}, xi={xi_gpd(sv,tv):.3f}): Holo |dF/M|={abs(dF_h)/abs(Msm_h):.3f} (dsig/sig={ds_h:+.3f}) | GPD-A |dF/M|={abs(dF_g)/math.hypot(float(Mpp_g),float(Mmp_g)):.3f} (dsig/sig={ds_g:+.3f})")

# Verify statistical spin-mixture survival of T & Im_rho3_10 when A_LL cancels identically to 0!
o_mix = eval_pol_at(8.93, 1.50, "holo", par_holo_oc, (math.sqrt(1.0/3.0), math.sqrt(2.0/3.0)))
assert abs(o_mix["A_LL"]) < 1e-13 and abs(o_mix["T"]) > 0.05 and abs(o_mix["Im_rho3_10"]) > 0.02
print(f"  Stat-mix (1/3,2/3) check: A_LL={o_mix['A_LL']:+.2e} (cancels), while T={o_mix['T']:+.4f} & Im_r310={o_mix['Im_rho3_10']:+.4f} survive!")

# Augmented-chi2 GFF systematic width reduction from 4 JLab phase-sensitive points
obs_kin = [(8.93, 1.50), (8.93, 2.50), (9.35, 1.50), (9.86, 1.50)]
obs_keys = ("rho0_00", "Im_rho3_10", "T", "A_LL")
for truth_lbl, truth_par, sig_o in [
    ("Holo smooth, sig=0.050", (mA0_173, C00_173, mC0_173, 0.0, 0.0), 0.050),
    ("Holo smooth, sig=0.025", (mA0_173, C00_173, mC0_173, 0.0, 0.0), 0.025),
    ("Holo OC,     sig=0.050", par_holo_oc, 0.050),
]:
    t_obs = [eval_pol_at(E, ab, "holo", truth_par) for E, ab in obs_kin]
    # Use the already-computed 95% CL profile grid + add (0,0) grid points to measure exact width reduction!
    recs_u, recs_a = [], []
    for g2 in np.linspace(-3.5, 0.5, 9):
        xw = [h173["mA1"], h173["C01"], h173["mC1"]]
        for g3 in np.linspace(-0.5, 2.5, 7):
            rr = minimize(lambda p: ev173.chi2(p[0], p[1], p[2], K_BASE, g2/20.0, g3/20.0)[0] if (0.35<p[0]<4.5 and 0.35<p[2]<4.5) else 1e9,
                          xw, method="Nelder-Mead", options={"maxiter": 250, "xatol": 1e-3, "fatol": 1e-3})
            xw = list(rr.x); c2_u = rr.fun
            c2_p = sum(((eval_pol_at(E, ab, "holo", (rr.x[0], rr.x[1], rr.x[2], g2, g3))[k] - to[k])/sig_o)**2
                       for (E, ab), to in zip(obs_kin, t_obs) for k in obs_keys)
            rm, rs = radii_from_tripole(rr.x[0], rr.x[1])
            recs_u.append(dict(c2=c2_u, mA=rr.x[0], C0=rr.x[1], mC=rr.x[2], rm=rm, rs=rs))
            recs_a.append(dict(c2=c2_u+c2_p, mA=rr.x[0], C0=rr.x[1], mC=rr.x[2], rm=rm, rs=rs))
    mu = min(r["c2"] for r in recs_u); ma = min(r["c2"] for r in recs_a)
    u95 = [r for r in recs_u if r["c2"] - mu <= 5.99]
    a95 = [r for r in recs_a if r["c2"] - ma <= 5.99]
    wC_u = max(r["C0"] for r in u95) - min(r["C0"] for r in u95)
    wC_a = max(r["C0"] for r in a95) - min(r["C0"] for r in a95)
    wrm_u = max(r["rm"] for r in u95) - min(r["rm"] for r in u95)
    wrm_a = max(r["rm"] for r in a95) - min(r["rm"] for r in a95)
    redC = (1.0 - wC_a/wC_u)*100.0; redrm = (1.0 - wrm_a/wrm_u)*100.0
    assert redC > 35.0 and redrm > 35.0
    print(f"  [Phase Reduction {truth_lbl}]: C0 width {wC_u:.3f}->{wC_a:.3f} (-{redC:.1f}%), rm width {wrm_u:.3f}->{wrm_a:.3f} (-{redrm:.1f}%)")

print(f"\nALL VERIFICATION CHECKS & ASSERTIONS PASSED IN {time.time() - T_START:.2f} s.")
