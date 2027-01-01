#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000550 (PC-550, Revised):
"Can ultrastable glasses establish an equilibrium ideal-glass transition?"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external files.
Reproduces all theorems, propositions, bounds, tables, counterexample checks,
and primary-dataset audits in SOLUTION.md and CHANGES.md:
  1. Theorem 1a (repaired for all T_min > T_K) & Theorem 1b:
     - Reproduces the reviewer's counterexample on the previous fixed weight 1e-4
       (Richert-Angell at T_min/T_K = 100 -> eps2 = -2.8972 < 0, min c_p < 0).
     - Verifies the repaired construction with closed-form weight delta(T_K, T_min) =
       T_K / (64 * T_min) and u_1(T) = (T/T_K)^2 (1 - phi_{0.25 T_K, 0.75 T_K}(T)),
       checking every algebraic inequality in the proof and strict positivity
       (eps1 > 0, eps2 > 0, c_p^(0)(T) > 0) across T_min/T_K from 1.0001 to 10^6,
       three EOS families (Richert-Angell, constant-Delta-c_p, quadratic s_c), and
       six adversarial smooth curves (fast growth/decay, oscillatory, sharp spikes,
       integrable power-law divergence at T_K^+).
     - Computes Theorem 1a & 1b across 6 PVD molecular glass-former benchmarks
       (Royall et al. JPCM 2018 Table 1; Beasley Thesis 2019), verifies sharpness of
       Theorem 1b via smooth ramp mollifications, quantifies vibrational baseline
       uncertainties (Beasley 2019 p. 141; Perez-Castaneda et al. 1407.6371 Table 1),
       and computes the full 6-glass-former vibrational-baseline sensitivity table
       for Delta T_K in {0, -1, -2, -3} K.
  2. Conditional Proposition 2 (revised Theorem 2):
     - Documents explicitly why Profile A evaluated at z = xi_PTS(T) is withdrawn:
       it yields 115.53 K for ethylbenzene at 0.02 nm/s (112.46 K even at r_xi = 0.5),
       contradicting Beasley's (2019, Ch. 4) liquid-like density at 103.3 K,
       and fails all 6 glass formers by 5.7-37.5 K.
     - Evaluates Berthier et al.'s (1706.02738) bare film-surface criterion
       gamma_d * tau_s(T) / sigma_0 <= 0.005 (which imposes no horizon at T_K).
     - Evaluates Conditional Proposition 2 under explicit hypotheses (H1)-(H3) using
       Stevenson & Wolynes's (0808.3387 Eq. 10) additive-rate profile (Profile B)
       upgraded with decoupled Arrhenius surface mobility, checking consistency with
       Beasley's ethylbenzene rate data (2.1, 2.0 [Ramos], 0.7, 0.07, 0.02 nm/s),
       all 6 glass formers down to the UHV contamination floor 1e-5 nm/s (Beasley 2019
       p. 66), rigorous strict lower bound vs asymptotic formula, and sensitivity.
  3. Audit Finding 4:
     - Reproduces and corrects the line-67 mixing-entropy typo in Jung et al.
       (arXiv:2507.03590, 2026, Fig. 2b; Zenodo 21774618 conf_entropy.zip, SHA-256
       8ec3d8dc2d8efe6efb75ecda72dd3effb2406ca9ef360ec5ef747dbd115b7ca2).
  4. Theorem 3a, 3b & Corollary 3c (vs Amey & Machta 2103.13837 Eqs. 29, 32-33):
     - Verifies the Random Energy Model (REM) closed-form identities for both
       d_PA(T_0, T_1) = (1/4)(1/T_1 - 1/T_0)^2 and the exact Renyi-2 / second-moment
       effective-sample-size exponent d_2(T_0 -> T_1) across all 3 phases (liquid-to-
       liquid d_2 = 2 d_PA, second-moment glass-tail crossover, and glass phase d_2 = d_PA)
       vs Amey-Machta state-counting exponent -Delta s_c.
     - Stress-tests Theorem 3a and Corollary 3c (exact d_2^RW, harmonic-basin d_2^fam,
       and Cauchy-Schwarz sandwich) on adversarial non-Gaussian, bimodal, heavy-tailed,
       stiff-deep, adversarial soft-deep (demonstrating necessity of int Delta s_vib >= 0
       for the configurational-only reduction), and NVT hard-sphere ensembles.
     - Runs a deterministic, seeded direct 20-step systematic-resampling Population
       Annealing (PA) simulation on Gaussian REM instances (Tier 1: exact 2^N quenched
       enumeration at N = 16, 20 across all 3 Corollary 3c regimes; Tier 2: exact Renyi
       order-statistic tail + truncated-normal bulk at N = 16..64 near T_K and collapse
       at N = 80), confirming empirical survival tracks exp(-N d_PA), empirical family
       diversity N_eff = R/rho_t tracks R exp(-N d_2), and Amey-Machta's exp(-N Delta s_c)
       overestimates required R by > 10^6x at N = 64.
     - Validates Theorem 3a & Corollary 3c (including single-step RW vibrational collapse
       at T_1 = 0.057 and glass-regime collapse d_2^fam -> d_gs^harm at T_1 = 0.003) vs
       Amey-Machta Eq. (33) on Jung et al.'s (2507.03590) Zenodo 21774618 dataset.
     - Evaluates 3D swap-MC & molecular-MD ceilings (Ozawa et al. 1905.08179 Table I;
       Berthier et al. 1704.08257) vs Amey-Machta Eq. (33) and computes constructive
       targets T_0*(N = 1000).
"""

import json
import math
import time
import numpy as np
from scipy.integrate import quad, simpson
from scipy.optimize import brentq
from scipy.special import ndtri, log_ndtr

# Exact embedded primary thermodynamic arrays from Jung et al. (arXiv:2507.03590, 2026),
# Zenodo record 21774618 (conf_entropy.zip,
# SHA-256: 8ec3d8dc2d8efe6efb75ecda72dd3effb2406ca9ef360ec5ef747dbd115b7ca2).
ZENODO_21774618_JSON = r"""{"44":{"tlist":["0.256","0.229","0.205","0.183","0.164","0.148","0.134","0.122","0.111","0.105","0.101","0.096","0.092","0.087","0.084","0.079","0.074","0.069","0.065","0.061","0.057","0.052","0.047","0.043","0.035","0.029","0.025","0.021","0.016","0.012","0.009","0.007","0.005","0.003","0.001"],"beta":[0.000729,0.000931323,0.00118,0.00148,0.00184,0.00227,0.00278,0.00339,0.0041,0.00493,0.00589,0.00701,0.0083,0.009,0.01,0.011,0.0125,0.014,0.015,0.016,0.0175,0.019,0.02,0.022,0.025,0.027,0.03,0.033,0.035,0.038,0.04,0.045,0.05,0.055,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.225,0.25,0.275,0.3,0.325,0.35,0.375,0.4,0.45,0.5,0.55,0.6,0.7,0.8,0.9,1.0,1.1,1.20048,1.33156,1.49925,1.66389,1.79856,1.99601,2.25225,2.49377,2.7027,3.003,3.32226,3.90625,4.36681,4.87805,5.46448,6.09756,6.75676,7.46269,8.19672,9.00901,9.52381,9.90099,10.4167,10.8696,11.4943,11.9048,12.6582,13.5135,14.4928,15.3846,16.3934,17.5439,19.2308,21.2766,23.2558,28.5714,34.4828,40.0,47.619,62.5,83.3333,100.0,111.111,125.0,142.857,166.667,200.0,250.0,285.714,333.333,400.0,500.0,555.556,625.0,714.286,769.231,833.333,909.091,1000.0],"energy":[223.3353,185.1409,154.0087,129.5934,109.5855,93.30152,79.8298,68.58829,59.20256,51.38062,44.55434,38.85488,33.99647,31.6774,29.16543,27.0743,24.39702,22.21981,21.00663,19.85237,18.44782,17.23355,16.4824,15.17953,13.54144,12.65379,11.53463,10.5579,9.98983,9.25211,8.7942,7.84522,7.03326,6.39374,5.82776,4.89537,4.17608,3.60653,3.11068,2.71053,2.35483,2.05468,1.77993,1.55625,1.35484,1.15717,0.9991,0.83086,0.69122,0.3719,0.1344,-0.07063,-0.27253,-0.4276,-0.57031,-0.68397,-0.80156,-0.98831,-1.14349,-1.27296,-1.38761,-1.57422,-1.72731,-1.8295,-1.93494,-2.02262,-2.0894,-2.16326,-2.25006,-2.31509,-2.36475,-2.41811,-2.48454,-2.53095,-2.56852,-2.60985,-2.64741,-2.70283,-2.73473,-2.76532,-2.79419,-2.81877,-2.84218,-2.86188,-2.88072,-2.89655,-2.90797,-2.91304,-2.92081,-2.92693,-2.9344,-2.93968,-2.9456,-2.95166,-2.95697,-2.96102,-2.96527,-2.9691,-2.97407,-2.97891,-2.98277,-2.99049,-2.99631,-3.00018,-3.00407,-3.00893,-3.01283,-3.01478,-3.01575,-3.01673,-3.0177,-3.01868,-3.01966,-3.02063,-3.02112,-3.02161,-3.0221,-3.02258,-3.02278,-3.02298,-3.02317,-3.02327,-3.02336,-3.02346,-3.02356],"sanh":[-0.0872739,-0.0796566,-0.0725714,-0.0658168,-0.0597834,-0.0545587,-0.0498794,-0.0457885,-0.0419734,-0.0398664,-0.0384514,-0.0366709,-0.0352375,-0.033434,-0.0323459,-0.0305221,-0.0286852,-0.0268355,-0.0253467,-0.0238496,-0.0223441,-0.0204508,-0.0185448,-0.0170107,-0.0139178,-0.0115765,-0.0100054,-0.00842615,-0.00644045,-0.00484267,-0.00363893,-0.00283388,-0.00202676,-0.0012176,-0.000406379],"einh":[-2.9433190205,-2.950899861,-2.959473682,-2.9677452465,-2.9754134665,-2.982569484,-2.989922782,-2.9966524875,-3.003642386,-3.007632779,-3.0101779525,-3.0135408905,-3.0159498825,-3.0185780725,-3.0202023,-3.02189789,-3.022981758,-3.023696392,-3.024082955,-3.0242431095,-3.0243824725,-3.024475452,-3.0245236455,-3.024537,-3.024529732,-3.024537,-3.024533575,-3.024537,-3.024537,-3.024537,-3.024537,-3.024537,-3.024536999,-3.024537,-3.024537],"ev_sum":[224.33,224.107,224.105,224.019,224.16,224.381,224.646,224.901,225.365,225.614,225.864,226.065,226.299,226.473,226.621,226.719,226.814,226.843,226.865,226.864,226.869,226.873,226.868,226.866,226.864,226.862,226.867,226.866,226.866,226.866,226.866,226.866,226.866,226.866,226.866]},"77":{"tlist":["0.256","0.229","0.205","0.183","0.164","0.148","0.134","0.122","0.111","0.105","0.101","0.096","0.092","0.087","0.084","0.079","0.074","0.069","0.065","0.061","0.057","0.052","0.047","0.043","0.035","0.029","0.025","0.021","0.016","0.012","0.009","0.007","0.005","0.003","0.001"],"beta":[0.000728863,0.000809848,0.000899831,0.000999812,0.0011109,0.00123434,0.00137148,0.00152387,0.00169319,0.00188132,0.00209036,0.00232262,0.00258069,0.00286743,0.00318604,0.00354004,0.00393338,0.00437042,0.00485602,0.00539558,0.00599509,0.00666121,0.00740135,0.00822372,0.00913746,0.0101527,0.0112808,0.0125342,0.0139269,0.0154744,0.0171938,0.0191042,0.0212269,0.0235854,0.026206,0.0291178,0.0323531,0.0359479,0.0399421,0.0443801,0.0493112,0.0547902,0.060878,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.225,0.25,0.275,0.3,0.325,0.35,0.375,0.4,0.45,0.5,0.55,0.6,0.7,0.8,0.9,1.0,1.1,1.20048,1.3315579228,1.6638935108,1.996007984,2.493765586,3.3222591362,3.90625,4.3668122271,4.8780487805,5.4644808743,6.0975609756,6.7567567568,7.4626865672,8.1967213115,9.009009009,9.5238095238,9.900990099,10.416666667,10.869565217,11.494252874,11.904761905,12.658227848,13.513513514,14.492753623,15.384615385,16.393442623,17.543859649,19.230769231,21.276595745,23.255813953,28.571428571,34.482758621,40.0,47.619047619,62.5,83.333333333,100.0,111.11111111,125.0,142.85714286,166.66666667,200.0,250.0,285.71428571,333.33333333,400.0,500.0,555.55555556,625.0,714.28571429,769.23076923,833.33333333,909.09090909,1000.0],"energy":[225.9691,207.9418,192.0295,177.0655,164.1985,149.982,139.1088,128.1382,118.1848,109.0615,100.4512,92.5845,85.57672,78.77259,72.46148,66.85842,61.68967,56.9678,52.42344,48.30027,44.41639,40.83567,37.6091,34.57476,31.78349,29.27366,26.7851,24.61887,22.56963,20.69402,18.95261,17.35615,15.86848,14.45861,13.18903,11.99382,10.90631,9.888176,8.936014,8.076554,7.261656,6.512567,5.833766,4.98076,4.23669,3.6452,3.16776,2.75735,2.40771,2.10993,1.83864,1.59535,1.39117,1.20995,1.03,0.87247,0.73443,0.41681,0.16865,-0.05221,-0.2409,-0.39389,-0.54196,-0.66751,-0.76965,-0.96359,-1.12524,-1.25968,-1.37985,-1.56652,-1.71499,-1.83124,-1.92793,-2.01897,-2.08348,-2.15957,-2.30966,-2.41754,-2.53082,-2.64068,-2.70008,-2.73339,-2.76354,-2.79175,-2.81667,-2.83823,-2.8577,-2.87503,-2.89158,-2.9013177621,-2.907624694,-2.9157572181,-2.9212359486,-2.9298076508,-2.9330836904,-2.9405516982,-2.9465329324,-2.9529284446,-2.9574466903,-2.9615251727,-2.9660613326,-2.9713632355,-2.9765505204,-2.9806686511,-2.9888912063,-2.9948822306,-2.9988550398,-3.0028784956,-3.0081056665,-3.0126227008,-3.0148255409,-3.0158300378,-3.0168532233,-3.0178394622,-3.0188276079,-3.0198145116,-3.0208045482,-3.0213002092,-3.0217979079,-3.0222892002,-3.0227855243,-3.0229826621,-3.0231809708,-3.0233791669,-3.0234771,-3.0235751594,-3.0236745278,-3.0237726658],"sanh":[-0.0602177,-0.0558149,-0.0515155,-0.0472556,-0.0433311,-0.0398498,-0.0366714,-0.0338487,-0.0311815,-0.0296945,-0.0286906,-0.0274214,-0.0263948,-0.0250974,-0.0243114,-0.0229888,-0.0216504,-0.0202962,-0.0192016,-0.0180969,-0.0169819,-0.0155742,-0.0141508,-0.0130007,-0.0106702,-0.0088958,-0.00770032,-0.00649474,-0.00497358,-0.00374531,-0.00281749,-0.00219579,-0.00157157,-0.000944835,-0.000315575],"einh":[-2.94469,-2.95257,-2.96023,-2.96799,-2.97494,-2.98146,-2.9872,-2.99288,-2.99903,-3.00296,-3.00588,-3.0087,-3.01122,-3.01387,-3.01539,-3.01728,-3.01901,-3.02017,-3.02095,-3.02154,-3.02192,-3.02238,-3.02271,-3.02292,-3.02322,-3.02335,-3.02344,-3.02357,-3.02389,-3.02447,-3.02471,-3.02474,-3.02474,-3.02475,-3.02476],"ev_sum":[394.85,394.765,394.581,394.481,394.485,394.609,394.673,394.922,395.12,395.535,395.651,395.813,396.145,396.27,396.454,396.622,396.786,396.893,396.959,397.034,397.078,397.17,397.132,397.205,397.261,397.349,397.491,397.89,399.194,401.636,402.613,402.736,402.744,402.758,402.765]},"176":{"tlist":["0.256","0.229","0.205","0.183","0.164","0.148","0.134","0.128","0.122","0.116"],"beta":[0.000809848,0.000899831,0.000999812,0.0011109,0.00123434,0.00137148,0.00152387,0.00169319,0.00188132,0.00209036,0.00232262,0.00258069,0.00286743,0.00318604,0.00354004,0.00393338,0.00437042,0.00485602,0.00539558,0.00599509,0.00666121,0.00740135,0.00822372,0.00913746,0.0101527,0.0112808,0.0125342,0.0139269,0.0154744,0.0171938,0.0191042,0.0212269,0.0235854,0.026206,0.0291178,0.0323531,0.0359479,0.0399421,0.0443801,0.0493112,0.0547902,0.060878,0.0676423,0.0751581,0.083509,0.0927877,0.103098,0.114553,0.127281,0.141423,0.157137,0.174597,0.193996,0.215551,0.239502,0.266113,0.295681,0.328534,0.365038,0.405598,0.450665,0.500739,0.556377,0.618196,0.686885,0.763206,0.848007,0.94223,1.04692,1.16325,1.2925,1.43611,1.59568,1.77298,1.96998,2.18887,2.43208,2.70232,3.00258,3.3362,3.90625,4.3668122271,4.8780487805,5.4644808743,6.0975609756,6.7567567568,7.4626865672,7.8125,8.1967213115,8.6206896552],"energy":[209.1197,192.6263,178.0078,163.947,151.2208,139.5607,128.3681,118.5409,109.5298,100.8466,93.04709,85.79768,79.05755,72.81949,67.08289,61.80768,56.9351,52.44927,48.35503,44.60255,40.94831,37.66566,34.61427,31.87776,29.25644,26.88029,24.66293,22.64281,20.74222,18.97253,17.37765,15.87559,14.48092,13.21777,12.03488,10.92321,9.903368,8.960167,8.085132,7.266577,6.520334,5.819563,5.175352,4.578203,4.031574,3.518804,3.032832,2.594022,2.187846,1.808548,1.454954,1.124076,0.817969,0.5369831,0.2716144,0.02547761,-0.200527,-0.4137034,-0.611315,-0.7931596,-0.9645229,-1.125155,-1.27209,-1.409752,-1.537531,-1.655666,-1.767511,-1.870622,-1.965296,-2.054013,-2.137276,-2.213698,-2.282861,-2.34994,-2.408985,-2.465392,-2.517154,-2.565008,-2.605707,-2.645693,-2.6999348206,-2.7314355248,-2.7630121884,-2.7906791292,-2.8160327828,-2.8373935566,-2.8568587487,-2.8649712201,-2.8735110193,-2.8827635252],"sanh":[-0.0723763,-0.0709568,-0.0684649,-0.0651636,-0.0615295,-0.0579065,-0.0543142,-0.0526541,-0.0509216,-0.0491167],"einh":[-2.94894396,-2.95246923,-2.96122023,-2.96653893,-2.97372341,-2.98142705,-2.98817521,-2.99007281,-2.9920275,-2.99595946],"ev_sum":[902.717,902.447,902.184,902.385,901.778,903.664,902.875,902.637,902.99,903.512]},"704":{"tlist":["0.256","0.229","0.205","0.183","0.164","0.156","0.148","0.141","0.134","0.129","0.125"],"beta":[0.000809848,0.000899831,0.000999812,0.0011109,0.00123434,0.00137148,0.00152387,0.00169319,0.00188132,0.00209036,0.00232262,0.00258069,0.00286743,0.00318604,0.00354004,0.00393338,0.00437042,0.00485602,0.00539558,0.00599509,0.00666121,0.00740135,0.00822372,0.00913746,0.0101527,0.0112808,0.0125342,0.0139269,0.0154744,0.0171938,0.0191042,0.0212269,0.0235854,0.026206,0.0291178,0.0323531,0.0359479,0.0399421,0.0443801,0.0493112,0.0547902,0.060878,0.0676423,0.0751581,0.083509,0.0927877,0.103098,0.114553,0.127281,0.141423,0.157137,0.174597,0.193996,0.215551,0.239502,0.266113,0.295681,0.328534,0.365038,0.405598,0.450665,0.500739,0.556377,0.618196,0.686885,0.763206,0.848007,0.94223,1.04692,1.16325,1.2925,1.43611,1.59568,1.77298,1.96998,2.18887,2.43208,2.70232,3.00258,3.3362,3.90625,4.3668122271,4.8780487805,5.4644808743,6.0975609756,6.4102564103,6.7567567568,7.0921985816,7.4626865672,7.7519379845,8.0],"energy":[209.4983,193.6071,178.4194,164.4014,151.723,139.8217,128.9913,119.0614,109.8221,101.2561,93.34084,86.01223,79.3212,73.17421,67.34777,62.119,57.20583,52.72591,48.53326,44.66211,41.13148,37.81686,34.78851,31.98046,29.35832,26.97913,24.76537,22.732,20.80008,19.05998,17.42588,15.92189,14.5372,13.2586,12.06051,10.9557,9.933041,8.992762,8.112696,7.302016,6.549988,5.850244,5.204757,4.60386,4.049838,3.530194,3.058806,2.612434,2.197972,1.821573,1.464265,1.134411,0.8281206,0.5447316,0.2792374,0.03261392,-0.1952084,-0.4081735,-0.6053532,-0.789908,-0.9606568,-1.120066,-1.268106,-1.4058,-1.53431,-1.653972,-1.764817,-1.867284,-1.963497,-2.051793,-2.134919,-2.211569,-2.282198,-2.347596,-2.407875,-2.464291,-2.515101,-2.562699,-2.606419,-2.646143,-2.7002362013,-2.7349404202,-2.7646926528,-2.7950450343,-2.8163208538,-2.8283862151,-2.8402659748,-2.8489179137,-2.858384711,-2.865187209,-2.8709825182],"sanh":[-0.0279049,-0.0302191,-0.0312354,-0.0313065,-0.0307055,-0.0302689,-0.0297233,-0.0291567,-0.0285068,-0.0279915,-0.0275487],"einh":[-2.95420708,-2.9615094,-2.96857868,-2.97677472,-2.97855024,-2.98273428,-2.98566248,-2.98824492,-2.98921728,-2.9919294,-2.99396104],"ev_sum":[3611.58,3609.91,3611.08,3610.72,3612.14,3611.53,3613.2,3613.37,3615.45,3616.32,3616.09]}}"""

t_start = time.time()

# ============================================================================
# PART 1: THEOREM 1a (REPAIRED) & THEOREM 1b
# ============================================================================
print("=" * 78)
print("PART 1: THEOREM 1a (REPAIRED FOR ALL T_min > T_K) & THEOREM 1b")
print("=" * 78)

def smooth_step(T, a, b):
    """C^infty monotone switch: 0 for T <= a, 1 for T >= b, flat to all orders at a, b."""
    t = (T - a) / (b - a)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    g1 = math.exp(-1.0 / t)
    g2 = math.exp(-1.0 / (1.0 - t))
    return g1 / (g1 + g2)

def quad_piecewise(func, pts):
    total = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        if b > a:
            total += quad(func, a, b, epsabs=1e-13, epsrel=1e-12, limit=200)[0]
    return total

def Phi(u):
    if u >= 1.0:
        return 1.0
    if u <= 0.0:
        return 0.0
    return 1.0 + ((1.0 - u) / u) * math.log(1.0 - u)

def inv_Phi(r):
    if r >= 1.0:
        return 1.0
    return brentq(lambda u: Phi(u) - r, 1e-12, 1.0 - 1e-12)

def solve_thm1a(TK, Tmin, cp_K_fn, s_K_val, h_K_val, use_repaired=True, extra_pts=()):
    """Construct C^infty T_K=0 completion matching s_c^K, h_c^K, c_p^K on [Tmin, inf) and h_c(0)."""
    Tbar_K = h_K_val / s_K_val
    assert TK < Tbar_K < Tmin
    T_a = 0.5 * (Tbar_K + Tmin)

    def phi(T):
        return float(smooth_step(T, T_a, Tmin))

    delta = TK / (64.0 * Tmin)

    def u1(T):
        return (T / TK) ** 2 * (1.0 - float(smooth_step(T, 0.25 * TK, 0.75 * TK)))

    def ubg(T):
        return (T / Tmin) ** 2 * (1.0 - phi(T))

    if use_repaired:
        def w1(T):
            return u1(T) + delta * ubg(T)
    else:
        # Previous submission's buggy fixed-weight basis (for counterexample reproduction)
        def w1(T):
            return ((T / Tmin) ** 2 * (1.0 - float(smooth_step(T, 0.25 * TK, 0.75 * TK)))
                    + 1e-4 * (T / Tmin) ** 2 * (1.0 - phi(T)))

    def w2(T):
        return float(smooth_step(T, Tbar_K, T_a)) * (1.0 - phi(T))

    pts = sorted(set([0.0, 0.25 * TK, 0.75 * TK, TK, Tbar_K, T_a, Tmin] + [p for p in extra_pts if 0.0 < p < Tmin]))
    pts_a = [p for p in pts if p >= T_a]
    I1_s = quad_piecewise(lambda T: (cp_K_fn(T) / T) * phi(T), pts_a)
    I1_h = quad_piecewise(lambda T: cp_K_fn(T) * phi(T), pts_a)
    ds = s_K_val - I1_s
    dh = h_K_val - I1_h
    S1 = quad_piecewise(lambda T: w1(T) / T, pts)
    H1 = quad_piecewise(lambda T: w1(T), pts)
    S2 = quad_piecewise(lambda T: w2(T) / T, [p for p in pts if p >= Tbar_K])
    H2 = quad_piecewise(lambda T: w2(T), [p for p in pts if p >= Tbar_K])

    if use_repaired:
        # Verify every algebraic inequality in the repaired proof
        Su1 = quad_piecewise(lambda T: u1(T) / T, [0.0, 0.25 * TK, 0.75 * TK])
        Hu1 = quad_piecewise(lambda T: u1(T), [0.0, 0.25 * TK, 0.75 * TK])
        Hubg = quad_piecewise(lambda T: ubg(T), [0.0, T_a, Tmin])
        assert Su1 >= 1.0 / 32.0 - 1e-15
        assert Hu1 <= 0.75 * TK * Su1 + 1e-15
        assert Hubg <= Tmin / 3.0 + 1e-12
        assert TK * S1 - H1 >= TK / 384.0 - 1e-12

    Tbar_w1 = H1 / S1
    Tbar_w2 = H2 / S2
    Tbar_res = dh / ds
    eps1, eps2 = np.linalg.solve(np.array([[S1, S2], [H1, H2]]), np.array([ds, dh]))

    def cp0(T):
        if T >= Tmin:
            return cp_K_fn(T)
        base = cp_K_fn(T) * phi(T) if T > T_a else 0.0
        return base + eps1 * w1(T) + eps2 * w2(T)

    # Dense grid check covering both low-T tail (down to 1e-6 * TK) and transition region
    grid = np.unique(np.concatenate([
        np.geomspace(1e-6 * TK, 0.75 * TK, 200),
        np.linspace(0.75 * TK, Tbar_K, 200),
        np.linspace(Tbar_K, Tmin, 600),
    ]))
    cp_vals = np.array([cp0(float(t)) for t in grid])
    s_chk = quad_piecewise(lambda T: cp0(T) / T, pts)
    h_chk = quad_piecewise(lambda T: cp0(T), pts)
    return {
        "Tbar_w1": Tbar_w1, "Tbar_res": Tbar_res, "Tbar_K": Tbar_K, "Tbar_w2": Tbar_w2,
        "eps1": float(eps1), "eps2": float(eps2), "delta": delta,
        "min_cp": float(np.min(cp_vals)),
        "dS": abs(s_chk - s_K_val), "dH": abs(h_chk - h_K_val),
        "cp_vals": cp_vals, "grid": grid, "cp0": cp0,
    }

print("\n--- 1A. Reviewer Counterexample Check (Previous Fixed 1e-4 Weight) ---")
ce_old = solve_thm1a(1.0, 100.0, lambda T: 1.0 / T, 1.0 - 0.01, math.log(100.0), use_repaired=False)
assert ce_old["eps2"] < -2.8 and ce_old["min_cp"] < 0.0
print(f"  Old fixed 1e-4 at Richert-Angell Tmin/TK=100: Tbar_w1={ce_old['Tbar_w1']:.4f} (> TK=1), "
      f"eps1={ce_old['eps1']:+.4e}, eps2={ce_old['eps2']:+.4f} (< 0), min(c_p)={ce_old['min_cp']:+.4f} (< 0) [CONFIRMED BUG]")

print("\n--- 1B. Repaired Theorem 1a Across Extreme Ratios (Tmin/TK = 1.0001 to 10^6) & Adversarial Curves ---")
EOS_FAMILIES = [
    ("Richert-Angell", lambda TK, T: TK / T,
     lambda TK, Tmin: 1.0 - TK / Tmin, lambda TK, Tmin: TK * math.log(Tmin / TK)),
    ("Constant-dCp",   lambda TK, T: 1.0,
     lambda TK, Tmin: math.log(Tmin / TK), lambda TK, Tmin: Tmin - TK),
    ("Quadratic-sc",   lambda TK, T: 2.0 * (T / TK) * (T / TK - 1.0),
     lambda TK, Tmin: (Tmin / TK - 1.0) ** 2,
     lambda TK, Tmin: 2.0 * TK * ((Tmin / TK) ** 3 / 3.0 - (Tmin / TK) ** 2 / 2.0 + 1.0 / 6.0)),
]
for eos_name, cp_fn, s_fn, h_fn in EOS_FAMILIES:
    for ratio in [1.0001, 1.001, 1.01, 1.1, 2.0, 10.0, 100.0, 1000.0, 10000.0, 1.0e6]:
        TK = 1.0
        Tmin = ratio * TK
        res = solve_thm1a(TK, Tmin, lambda T, fn=cp_fn, tk=TK: fn(tk, T), s_fn(TK, Tmin), h_fn(TK, Tmin), use_repaired=True)
        assert res["Tbar_w1"] < TK < res["Tbar_res"] < res["Tbar_K"] < res["Tbar_w2"] < Tmin
        assert res["eps1"] > 0.0 and res["eps2"] > 0.0 and res["min_cp"] > 0.0
        assert res["dS"] / s_fn(TK, Tmin) < 1e-11
        assert res["dH"] / h_fn(TK, Tmin) < 1e-11
        if eos_name == "Richert-Angell" and ratio in (1.0001, 1.001, 1.1, 10.0, 100.0, 10000.0, 1.0e6):
            print(f"  {eos_name:<14} Tmin/TK={ratio:10.4f}: delta={res['delta']:.2e}, Tbar_w1={res['Tbar_w1']:.4f}<1, "
                  f"eps1={res['eps1']:.3e}>0, eps2={res['eps2']:.3e}>0, min(c_p)={res['min_cp']:.2e}>0, rel|dS|={res['dS']/s_fn(TK,Tmin):.1e}")

# Adversarial smooth non-monotone, rapidly growing/decaying, spiked, and weakly singular curves on [1, 2]
ADV_CURVES = [
    ("Exp-growth exp(10(T-1))",    lambda T: math.exp(10.0 * (T - 1.0)),                        None,           None, ()),
    ("Exp-decay exp(-10(T-1))",    lambda T: math.exp(-10.0 * (T - 1.0)),                       None,           None, ()),
    ("Oscillatory 1+0.9sin(12u)",  lambda T: 1.0 + 0.9 * math.sin(12.0 * (T - 1.0)),            None,           None, ()),
    ("Spike near Tmin",            lambda T: 0.1 + 50.0 * math.exp(-((T - 1.95) / 0.02) ** 2),  None,           None, (1.90, 1.95, 1.99)),
    ("Spike near TK",              lambda T: 0.1 + 50.0 * math.exp(-((T - 1.05) / 0.02) ** 2),  None,           None, (1.02, 1.05, 1.10)),
    ("Integrable (T-1)^(-1/2)",    lambda T: (T - 1.0) ** (-0.5),                               math.pi / 2.0,  2.0,  ()),
]
for cname, cfn, s_exact, h_exact, xpts in ADV_CURVES:
    pts_full = sorted(set([1.0, 2.0] + list(xpts)))
    s_K_adv = s_exact if s_exact is not None else quad_piecewise(lambda T: cfn(T) / T, pts_full)
    h_K_adv = h_exact if h_exact is not None else quad_piecewise(cfn, pts_full)
    res = solve_thm1a(1.0, 2.0, cfn, s_K_adv, h_K_adv, use_repaired=True, extra_pts=xpts)
    assert res["Tbar_w1"] < 1.0 < res["Tbar_res"] < res["Tbar_K"] < res["Tbar_w2"] < 2.0
    assert res["eps1"] > 0.0 and res["eps2"] > 0.0 and res["min_cp"] > 0.0
    assert res["dS"] / s_K_adv < 1e-11 and res["dH"] / h_K_adv < 1e-11
    print(f"  Adversarial [{cname:<25}]: eps1={res['eps1']:.3e}>0, eps2={res['eps2']:.3e}>0, min(c_p)={res['min_cp']:.2e}>0, rel|dS|={res['dS']/s_K_adv:.1e}")
print("  Verified strict positivity (eps1>0, eps2>0, c_p>0) for all 3 EOS families across Tmin/TK in [1.0001, 10^6] and 6 adversarial curves.")

# Published experimental PVD benchmarks:
# Royall et al. JPCM 30, 363001 (2018) Table 1 (p. 6);
# Beasley PhD Thesis UW-Madison (2019) Ch. 4 (EB 103.3 K, Tg=115.7 K) & Ch. 7 p. 226 (TL 1.03*T_K);
# Berthier et al. PRL 119, 188002 (2017, 1706.02738) & Perez-Castaneda et al. PNAS 2014 (1407.6371) (IMC Tg=315 K).
PVD_BENCHMARKS = [
    # (label, Tg, TK, Tmin)
    ("EB (Beasley 2019)",    115.7, 101.0, 103.30),
    ("EB (Ramos 2011)",      116.0, 101.0, 105.00),
    ("TL (Beasley p.226)",   117.0, 108.0, 111.24),
    ("TNB (Royall Table 1)", 345.0, 270.0, 306.00),
    ("IMC (Royall Table 1)", 315.0, 240.0, 286.00),
    ("ECH (Royall Table 1)", 101.0,  76.0,  94.00),
]

print("\n--- 1C. Theorem 1a (Repaired) & Theorem 1b Across 6 PVD Benchmarks (Table 1) ---")
print(f"{'Material':<21} {'Tg':>5} {'TK':>5} {'Tmin':>6} {'thK':>5} {'thK_SW':>6} {'r=sc/cp':>7} {'Tx_RA':>6} {'dTx':>5} {'M_dim':>6} {'dT_rmp':>6} {'|dS|':>9} {'|dH|':>9}")
for label, Tg, TK, Tmin in PVD_BENCHMARKS:
    s_K_min = 1.0 - TK / Tmin
    h_K_min = TK * math.log(Tmin / TK)
    c_K_min = TK / Tmin
    res = solve_thm1a(TK, Tmin, lambda T, tk=TK: tk / T, s_K_min, h_K_min, use_repaired=True)
    assert res["eps1"] > 0.0 and res["eps2"] > 0.0 and res["min_cp"] > 0.0
    assert res["dS"] < 1e-12 and res["dH"] < 1e-12
    assert abs(res["cp0"](Tmin) - c_K_min) < 1e-15

    thK = (Tg - Tmin) / (Tg - TK)
    thK_SW = Tg / (Tg + TK)
    r_RA = (Tmin - TK) / TK
    Tx_RA = Tmin * math.exp(-r_RA)
    dTx = Tmin - Tx_RA
    u_min = inv_Phi(r_RA)
    M_dim = 1.0 / u_min
    dT_rmp = u_min * Tmin
    assert abs(Phi(u_min) - r_RA) < 1e-11
    # Verify variational slope lower bound (Theorem 1b) on explicit repaired C^infty completion
    lin_grid = np.linspace(1e-4 * TK, Tmin, 3000)
    lin_cp = np.array([res["cp0"](float(t)) for t in lin_grid])
    max_slope_num = float(np.max(np.diff(lin_cp) / np.diff(lin_grid)))
    assert max_slope_num >= (c_K_min / (Tmin * u_min)) * 0.999
    print(f"{label:<21} {Tg:5.1f} {TK:5.1f} {Tmin:6.2f} {thK:5.3f} {thK_SW:6.3f} {r_RA:7.4f} {Tx_RA:6.2f} {dTx:5.2f} {M_dim:6.2f} {dT_rmp:6.2f} {res['dS']:9.2e} {res['dH']:9.2e}")

eb_dT_gap = 103.3 - 101.0
beasley_shift_90_116 = 0.7
scale_50 = math.log(116.0 / 50.0) / math.log(116.0 / 90.0)
scale_30 = math.log(116.0 / 30.0) / math.log(116.0 / 90.0)
imc_debye_drop_usg2 = 1.0 - 36.9 / 49.4
imc_debye_drop_usg1 = 1.0 - 46.4 / 49.4
assert abs(eb_dT_gap - 2.3) < 1e-12
assert abs(imc_debye_drop_usg2 - 0.253036) < 1e-4
assert abs(imc_debye_drop_usg1 - 0.060729) < 1e-4
# Verify sharpness of Theorem 1b: C^1 mollified ramp achieves max slope arbitrarily close to M*
r_eb = (103.3 - 101.0) / 101.0
u_eb = inv_Phi(r_eb)
M_star_eb = (101.0 / 103.3) / (103.3 * u_eb)
# Piecewise C^1 quadratic-corner smoothing of max(0, c_p - M*(T_min - T)) over half-width eta
T0_ramp = 103.3 * (1.0 - u_eb)
eta_moll = 1e-3 * (103.3 - T0_ramp)
def ramp_moll(T, M_val):
    T_foot = 103.3 - (101.0 / 103.3) / M_val
    if T <= T_foot - eta_moll:
        return 0.0
    if T >= T_foot + eta_moll:
        return (101.0 / 103.3) - M_val * (103.3 - T)
    return M_val * ((T - (T_foot - eta_moll)) ** 2) / (4.0 * eta_moll)
M_moll = brentq(lambda Mv: quad_piecewise(lambda T: ramp_moll(T, Mv) / T, [0.0, T0_ramp - 2*eta_moll, T0_ramp + 2*eta_moll, 103.3]) - (1.0 - 101.0 / 103.3), M_star_eb, M_star_eb * 1.01)
assert 1.0 <= M_moll / M_star_eb < 1.0002
print(f"\n  Theorem 1b sharpness check (EB): C^1 mollified ramp attains M_moll / M* = {M_moll/M_star_eb:.6f} (within 0.02% of bound).")
print(f"  EB gap Tmin-TK = {eb_dT_gap:.2f} K vs Beasley (2019 p.141) 90-116 K 2.5% Cp shift (-0.7 K);")
print(f"  extending 2.5% shift to 50 K (30 K) scales log-integral by {scale_50:.2f}x ({scale_30:.2f}x) -> -{beasley_shift_90_116*scale_50:.2f} K (-{beasley_shift_90_116*scale_30:.2f} K).")
print(f"  IMC Debye stiffening (1407.6371 Table 1): c_D(USG-2)/c_D(conv) = 36.9/49.4 = {36.9/49.4:.4f} (-{imc_debye_drop_usg2*100:.1f}%); USG-1 = 46.4/49.4 = {46.4/49.4:.4f} (-{imc_debye_drop_usg1*100:.1f}%).")

print("\n--- 1D. Theorem 1b: Full 6-Glass-Former Vibrational-Baseline Sensitivity (Delta T_K in {0, -1, -2, -3} K) ---")
print(f"{'Material':<21} {'dTK':>4} {'TK_eff':>6} {'r=sc/cp':>8} {'dTx(K)':>7} {'M_dim':>7} {'dT_rmp':>7} {'dM/M0':>8} {'|dlnM/dTK|_0':>13}")
for label, Tg, TK, Tmin in PVD_BENCHMARKS:
    r0 = (Tmin - TK) / TK
    M0 = 1.0 / inv_Phi(r0)
    # Exact small-r analytical sensitivity |d ln(M_dim) / d T_K| ~ T_min / (T_K * (T_min - T_K))
    sens_analytic = Tmin / (TK * (Tmin - TK))
    prev_r, prev_dTx, prev_M, prev_rmp = -1.0, -1.0, 1e9, -1.0
    for dTK in [0.0, -1.0, -2.0, -3.0]:
        TKe = TK + dTK
        assert TKe > 0.0 and Tmin > TKe
        r_s = (Tmin - TKe) / TKe
        dTx_s = Tmin * (1.0 - math.exp(-r_s))
        u_s = inv_Phi(r_s)
        M_s = 1.0 / u_s
        rmp_s = u_s * Tmin
        assert r_s > prev_r and dTx_s > prev_dTx and M_s < prev_M and rmp_s > prev_rmp
        prev_r, prev_dTx, prev_M, prev_rmp = r_s, dTx_s, M_s, rmp_s
        rel_M = 100.0 * (M_s / M0 - 1.0)
        s_str = f"{sens_analytic:10.3f}/K" if dTK == 0.0 else ""
        print(f"{label:<21} {dTK:+4.0f} {TKe:6.1f} {r_s:8.4f} {dTx_s:7.2f} {M_s:7.2f} {rmp_s:7.2f} {rel_M:+7.1f}% {s_str:>13}")
    # Verify near-TK glass formers suffer far larger relative slope relaxation than weak-bound glass formers
    if label.startswith("EB (Beasley"):
        assert prev_M / M0 < 0.45  # > 55% drop in M_dim at Delta T_K = -3 K
    if label.startswith("IMC"):
        assert prev_M / M0 > 0.90  # < 10% drop because M_dim is already weak (2.96)
print("  Confirmed: baseline shifts Delta T_K in {-1, -2, -3} K erode M_dim most severely (43-57%) precisely on the tightest near-TK PVD benchmarks (EB, TL).")

# ============================================================================
# PART 2: CONDITIONAL PROPOSITION 2 (REVISED THEOREM 2) -- PVD HORIZON
# ============================================================================
print("\n" + "=" * 78)
print("PART 2: CONDITIONAL PROPOSITION 2 (PROFILE A WITHDRAWN; CONDITIONAL B HORIZON)")
print("=" * 78)

# Published molecular parameters:
# Tg, TK, T0, D from Royall et al. (2018) Table 1 (IMC Tg=315 K per 1706.02738 & 1407.6371,
# with D_IMC = m * ln(10) * (Tg - T0)^2 / (T0 * Tg) = 16.96 inferred from Royall Table 1 m=82.8, T0=234 K);
# EB Tg=115.7 K, Texp=103.3 K from Beasley (2019) Ch. 4;
# Surface mobility: OTP-like proxy (log10_enh=8.0, Es/Tg=33) for EB, TL, ECH per Beasley Fig. 9 (Zhang-Brian-Yu 2015).
D_IMC_FROM_M = 82.8 * math.log(10.0) * ((315.0 - 234.0) ** 2) / (234.0 * 315.0)
PVD_MATERIALS = [
    # (name, Tg, TK, T0, D, Texp, sigma_nm, Es_over_Tg, log10_enh_Tg)
    ("EB",  115.7, 101.0,  95.5,  8.30,        103.3, 0.60, 33.0, 8.0),
    ("TL",  117.0, 108.0,  98.2,  7.51,        111.2, 0.58, 33.0, 8.0),
    ("TNB", 345.0, 270.0, 264.0, 14.10,        306.0, 0.90, 45.0, 8.0),
    ("IMC", 315.0, 240.0, 234.0, D_IMC_FROM_M, 286.0, 1.00, 72.0, 7.9),
    ("ECH", 101.0,  76.0,  67.1, 21.50,         94.0, 0.60, 33.0, 8.0),
    ("OTP", 246.0, 225.0, 202.0, 10.00,        230.0, 0.75, 33.1, 8.0),
]

X_D_STAR = 0.005  # Berthier et al. PRL 119, 188002 (2017), arXiv:1706.02738 (film-surface criterion)

def solve_pvd_horizon(Tg, TK, T0, D, sigma_nm, Es_over_Tg, log10_enh, gamma_d,
                      profile="B_SW_additive", theta=1.5, r_xi=1.0, bulk_law="VFT", alpha_ag=0.6):
    tau_b_Tg = 100.0
    tau_s_Tg = tau_b_Tg * (10.0 ** (-log10_enh))
    ln_tau_target = math.log(X_D_STAR * sigma_nm / gamma_d)

    def ln_tau_b(T):
        if bulk_law == "VFT":
            return math.log(tau_b_Tg) + D * T0 * (1.0 / (T - T0) - 1.0 / (Tg - T0))
        L0 = 16.0 * math.log(10.0)
        sc_rat = (1.0 - TK / T) / (1.0 - TK / Tg)
        return math.log(tau_b_Tg) + L0 * ((Tg / T) * (sc_rat ** (-alpha_ag)) - 1.0)

    def ln_tau_s(T):
        return math.log(tau_s_Tg) + Es_over_Tg * (Tg / T - 1.0)

    def ln_tau_eff(T):
        if profile == "surface_only":
            return ln_tau_s(T)
        sc_rat = (1.0 - TK / T) / (1.0 - TK / Tg)
        z_over_lam = r_xi * (sc_rat ** (-1.0 / (3.0 - theta)))
        lb = ln_tau_b(T)
        ls = ln_tau_s(T)
        if profile == "A_logexp":
            return lb - (lb - ls) * math.exp(-z_over_lam)
        # Profile B: Stevenson & Wolynes (0808.3387 Eq. 10) additive-rate profile
        a1 = -ls - z_over_lam + math.log(max(1e-300, 1.0 - math.exp(min(-1e-12, ls - lb))))
        a2 = -lb
        m_val = max(a1, a2)
        return -(m_val + math.log(math.exp(a1 - m_val) + math.exp(a2 - m_val)))

    T_floor = 1.0 if profile == "surface_only" else (max(TK, T0) if bulk_law == "VFT" else TK) + 1e-6
    if ln_tau_eff(Tg) > ln_tau_target:
        return Tg
    if ln_tau_eff(T_floor) < ln_tau_target:
        return T_floor
    return brentq(lambda T: ln_tau_eff(T) - ln_tau_target, T_floor, Tg, xtol=1e-8)

print("\n--- 2A. Experimental Falsification & Withdrawal of Profile A at z = xi_PTS(T) ---")
eb = PVD_MATERIALS[0]
A_eb_02_1  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.02, "A_logexp", 1.5, 1.0)
A_eb_02_05 = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.02, "A_logexp", 1.5, 0.5)
assert A_eb_02_1 > 115.0 and A_eb_02_05 > 112.0  # Contradicts Beasley's 103.3 K at 0.02 nm/s!
print(f"  Profile A on EB at 0.02 nm/s (theta=3/2): r_xi=1.0 -> {A_eb_02_1:.2f} K (+{A_eb_02_1-103.3:.2f} K vs Beasley 103.3 K), "
      f"r_xi=0.5 -> {A_eb_02_05:.2f} K [FALSIFIED & WITHDRAWN]")
for name, Tg, TK, T0, D, Texp, sig, Es, enh in PVD_MATERIALS:
    A_02 = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 0.02, "A_logexp", 1.5, 1.0)
    assert A_02 > Texp + 5.0  # Profile A fails ALL 6 materials by > 5 K
print("  Confirmed: Profile A at z=xi_PTS(T) (r_xi=1) is falsified by >5 K across all 6 experimental materials.")

print("\n--- 2B. Conditional Proposition 2 (Profile B, Hypotheses H1-H3) vs Bare Surface Criterion (Table 2) ---")
print(f"{'Mat':<4} {'Tg':>5} {'TK':>5} {'Exp':>5} {'SW08':>5} | {'B1.5(.02)':>9} {'B1.5(1e-3)':>10} {'B1.5(1e-5)':>10} | {'B2(.02)':>7} {'B2(1e-5)':>8} | {'Surf(.02)':>9} {'Surf(1e-5)':>10} {'log10_tb(TK)':>12}")
for name, Tg, TK, T0, D, Texp, sig, Es, enh in PVD_MATERIALS:
    T_sw  = Tg - (Tg - TK) * (Tg / (Tg + TK))
    B_02  = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 0.02, "B_SW_additive", 1.5, 1.0)
    B_3   = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 1e-3, "B_SW_additive", 1.5, 1.0)
    B_5   = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 1e-5, "B_SW_additive", 1.5, 1.0)
    B2_02 = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 0.02, "B_SW_additive", 2.0, 1.0)
    B2_5  = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 1e-5, "B_SW_additive", 2.0, 1.0)
    S_02  = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 0.02, "surface_only",  1.5, 1.0)
    S_5   = solve_pvd_horizon(Tg, TK, T0, D, sig, Es, enh, 1e-5, "surface_only",  1.5, 1.0)
    log10_tb_TK = 2.0 + D * T0 * (1.0 / (TK - T0) - 1.0 / (Tg - T0)) / math.log(10.0)
    # Profile B is consistent with ALL experimental Texp (B_02 <= Texp) while staying > TK at UHV floor
    assert TK < B_5 < B_3 < B_02 <= Texp
    assert TK < B2_5 < B2_02 <= Texp
    assert log10_tb_TK > 10.0
    print(f"{name:<4} {Tg:5.1f} {TK:5.1f} {Texp:5.1f} {T_sw:5.1f} | {B_02:9.2f} {B_3:10.2f} {B_5:10.2f} | {B2_02:7.2f} {B2_5:8.2f} | {S_02:9.2f} {S_5:10.2f} {log10_tb_TK:12.1f}")

print("\n--- 2C. EB Rate-Dependence vs Beasley (2019 Ch. 4) & Asymptotic / Rigorous Strict Lower-Bound Check ---")
for theta in [1.5, 2.0]:
    for r_xi in [0.5, 1.0]:
        T_21  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 2.1,  "B_SW_additive", theta, r_xi)
        T_2   = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 2.0,  "B_SW_additive", theta, r_xi)
        T_07  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.7,  "B_SW_additive", theta, r_xi)
        T_007 = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.07, "B_SW_additive", theta, r_xi)
        T_02  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.02, "B_SW_additive", theta, r_xi)
        T_1e5 = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 1e-5, "B_SW_additive", theta, r_xi)
        T_gag = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 1e-5, "B_SW_additive", theta, r_xi, bulk_law="GAG", alpha_ag=0.6)
        assert T_21 > T_2 > T_07 > T_007 > T_02 > T_1e5 > eb[2] and T_gag > eb[2]
        assert T_02 <= 103.3  # Consistent with Beasley 103.3 K at 0.02 nm/s
        tau_s_TK = (100.0 * 10.0 ** (-eb[8])) * math.exp(eb[7] * (eb[1] / eb[2] - 1.0))
        tau_s_Tg = 100.0 * 10.0 ** (-eb[8])
        dT_asymp = eb[2] * (1.0 - eb[2] / eb[1]) * (r_xi / math.log(X_D_STAR * eb[6] / (1e-5 * tau_s_TK))) ** (3.0 - theta)
        # Rigorous strict lower bound valid for EVERY gamma_d > 0 (using tau_s(T) >= tau_s(Tg) and exact RA 1 - TK/T):
        for gd_chk, T_chk in [(2.1, T_21), (2.0, T_2), (0.7, T_07), (0.07, T_007), (0.02, T_02), (1e-5, T_1e5)]:
            L_strict = math.log(2.0 * X_D_STAR * eb[6] / (gd_chk * tau_s_Tg))
            frac_lb = (1.0 - eb[2] / eb[1]) * (r_xi / L_strict) ** (3.0 - theta)
            T_strict_lb = eb[2] / (1.0 - frac_lb)
            assert T_chk > T_strict_lb > eb[2]
        L_strict_1e5 = math.log(2.0 * X_D_STAR * eb[6] / (1e-5 * tau_s_Tg))
        T_strict_lb_1e5 = eb[2] / (1.0 - (1.0 - eb[2] / eb[1]) * (r_xi / L_strict_1e5) ** (3.0 - theta))
        print(f"  EB B-prof th={theta:.1f} r_xi={r_xi:.1f}: gd=2.1->{T_21:.2f}K, 2.0->{T_2:.2f}K, 0.7->{T_07:.2f}K, 0.07->{T_007:.2f}K, "
              f"0.02->{T_02:.2f}K, 1e-5->{T_1e5:.2f}K (GAG0.6:{T_gag:.2f}K) | asymp={eb[2]+dT_asymp:.2f}K, strict_lb={T_strict_lb_1e5:.2f}K")
# Verify exact crossover match at theta=2, r_xi=1.0: 0.7 nm/s fails at 103.3 K (equilibrates at 107.3 K), 0.07 & 0.02 nm/s equilibrate at 103.3 K
T_eb_th2_07  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.7,  "B_SW_additive", 2.0, 1.0)
T_eb_th2_007 = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.07, "B_SW_additive", 2.0, 1.0)
T_eb_th2_02  = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], eb[7], eb[8], 0.02, "B_SW_additive", 2.0, 1.0)
assert 107.3 > T_eb_th2_07 > 103.3 > T_eb_th2_007 > T_eb_th2_02 > 101.0

# Sensitivity check over surface mobility proxy uncertainty (Es/Tg in [20, 50], enhancement 10^6..10^10)
for Es_test in [20.0, 33.0, 50.0]:
    for enh_test in [6.0, 8.0, 10.0]:
        T_sens = solve_pvd_horizon(eb[1], eb[2], eb[3], eb[4], eb[6], Es_test, enh_test, 1e-5, "B_SW_additive", 1.5, 1.0)
        assert T_sens > eb[2] + 0.1
print("  Verified robustness of T_PVD^min(1e-5 nm/s) > T_K across Es/Tg in [20, 50] and enhancement 10^6-10^10.")

# ============================================================================
# PART 3: AUDIT FINDING 4 -- JUNG ET AL. (arXiv:2507.03590) ZENODO 21774618 FIG. 2b
# ============================================================================
print("\n" + "=" * 78)
print("PART 3: AUDIT FINDING 4 (JUNG ET AL. arXiv:2507.03590 ZENODO 21774618 FIG. 2b)")
print("=" * 78)

ZDATA = json.loads(ZENODO_21774618_JSON)

KA2D_META = {
    44:  (20,  12,  12,  1.1902700831, 0.7835,   False, False),
    77:  (35,  21,  21,  1.1923695288, 0.7946,   False, False),
    176: (80,  48,  48,  1.1902700831, 0.798027, False, True),
    704: (320, 192, 192, 1.1902700830, 0.800493, True,  True),
}

def compute_ka2d_entropy(N):
    NA, NB, NC, rho, I_F, buggy_smix, stirl_Z = KA2D_META[N]
    A = N / rho
    d = ZDATA[str(N)]
    beta = np.array(d["beta"], dtype=float)
    energy = np.array(d["energy"], dtype=float)
    sanh = np.array(d["sanh"], dtype=float)
    einh = np.array(d["einh"], dtype=float)
    ev_sum = np.array(d["ev_sum"], dtype=float)
    tlist = d["tlist"]

    s_mix_ex = (math.lgamma(N + 1) - math.lgamma(NA + 1) - math.lgamma(NB + 1) - math.lgamma(NC + 1)) / N
    s_mix_st = -(NA / N) * math.log(NA / N) - (NB / N) * math.log(NB / N) - (NC / N) * math.log(NC / N)
    s_mix_bg = -(NA / N) * math.log(NA / N) - (NB / N) * math.log(NB / N) - (NA / N) * math.log(NC / N)
    z_stirl_err = 1.0 - math.log(N) + math.lgamma(N + 1) / N

    Ts, sc_pub, sc_ex, us = [], [], [], []
    for i, ts in enumerate(tlist):
        T = float(ts)
        bl = 1.0 / T
        idx = int(beta.searchsorted(bl + 0.001, "left")) - 1
        I_N = float(simpson(energy[: idx + 1], x=beta[: idx + 1]))
        logZ = N * math.log(A / (2.0 * math.pi * bl)) - math.lgamma(N + 1)
        s_tot_ex = 1.0 + logZ / N + s_mix_ex + bl * energy[idx] - I_N - I_F
        s_mix_pub = s_mix_bg if buggy_smix else s_mix_ex
        if stirl_Z:
            s_tot_pub = 2.0 - math.log(rho) - math.log(2.0 * math.pi * bl) + s_mix_pub + bl * energy[idx] - I_N - I_F
        else:
            s_tot_pub = s_tot_ex
        s_gl = ((2 * N - 2.0) - (2 * N - 2.0) * math.log(bl) - ev_sum[i]
                + math.log(N) + math.log(A / (2.0 * math.pi)) + 1.0 - math.log(bl)) / N
        Ts.append(T)
        sc_pub.append(s_tot_pub - s_gl - sanh[i])
        sc_ex.append(s_tot_ex - s_gl - sanh[i])
        us.append(energy[idx])
    return {
        "T": np.array(Ts), "sc_pub": np.array(sc_pub), "sc_ex": np.array(sc_ex),
        "u": np.array(us), "beta": beta, "energy": energy, "einh": einh, "ev_sum": ev_sum,
        "s_mix_ex": s_mix_ex, "s_mix_st": s_mix_st, "s_mix_bg": s_mix_bg, "z_stirl_err": z_stirl_err,
    }

ka_res = {N: compute_ka2d_entropy(N) for N in [44, 77, 176, 704]}

typo_exact = (2.0 / 11.0) * math.log(11.0 / 3.0)
r704 = ka_res[704]
r176 = ka_res[176]
assert abs((r704["s_mix_bg"] - r704["s_mix_st"]) - typo_exact) < 1e-12
total_bug_704 = float(r704["sc_pub"][0] - r704["sc_ex"][0])
total_bug_176 = float(r176["sc_pub"][0] - r176["sc_ex"][0])
assert abs(total_bug_704 - ((r704["s_mix_bg"] - r704["s_mix_ex"]) + r704["z_stirl_err"])) < 1e-12
assert abs(total_bug_176 - r176["z_stirl_err"]) < 1e-12

print(f"  conf_entropy_N704.py line-67 typo: +(2/11)*ln(11/3) = +{typo_exact:.6f}")
print(f"  + s_mix Stirling shift (+{r704['s_mix_st']-r704['s_mix_ex']:.6f}) + Z_id Stirling shift (+{r704['z_stirl_err']:.6f}) = +{total_bug_704:.6f} TOTAL")
print(f"  conf_entropy_N176.py Z_id Stirling shift = +{total_bug_176:.6f}")
print(f"  At T=0.256: N=176 pub={r176['sc_pub'][0]:.5f} -> exact={r176['sc_ex'][0]:.5f} | N=704 pub={r704['sc_pub'][0]:.5f} -> exact={r704['sc_ex'][0]:.5f}")
gap_pub_256 = r704["sc_pub"][0] - r176["sc_pub"][0]
gap_ex_256  = r704["sc_ex"][0]  - r176["sc_ex"][0]
print(f"  Apparent N=704 vs N=176 jump at T=0.256 collapses from +{gap_pub_256:.5f} (+{100*gap_pub_256/r176['sc_pub'][0]:.1f}%) to +{gap_ex_256:.5f} (+{100*gap_ex_256/r176['sc_ex'][0]:.2f}%)!")
assert abs(gap_ex_256) < 0.01

c2_pub = np.polyfit(r704["T"], r704["sc_pub"], 2)
c2_ex  = np.polyfit(r704["T"], r704["sc_ex"],  2)
print(f"  N=704 quad fit intercept at T=0: published_buggy={c2_pub[2]:.4f} -> corrected={c2_ex[2]:.4f}")

# ============================================================================
# PART 4: THEOREM 3 vs AMEY & MACHTA (arXiv:2103.13837 Eqs. 32-33)
# ============================================================================
print("\n" + "=" * 78)
print("PART 4: THEOREM 3 (EXACT FREE-ENERGY BOUND vs AMEY & MACHTA 2103.13837 EQS. 32-33)")
print("=" * 78)

print("\n--- 4A. Exact Random Energy Model (REM) Benchmark (Theorem 3a & Corollary 3c) ---")
TK_REM = 1.0 / (2.0 * math.sqrt(math.log(2.0)))
bK_REM = 1.0 / TK_REM

def rem_psi(beta):
    return (math.log(2.0) + 0.25 * (beta ** 2)) if beta <= bK_REM else (0.5 * beta * bK_REM)

def rem_dPA_closed(b0, b1):
    b1_eff = min(b1, bK_REM)
    return 0.25 * ((b1_eff - b0) ** 2)

def rem_d2_closed(b0, b1):
    b2 = 2.0 * b1 - b0
    if b2 <= bK_REM:
        return 0.5 * ((b1 - b0) ** 2)
    if b1 <= bK_REM:
        return 0.25 * ((bK_REM - b0) ** 2) - 0.5 * ((bK_REM - b1) ** 2)
    return 0.25 * ((bK_REM - b0) ** 2)

for eps in [0.06, 0.20, 0.50]:
    T0_rem = TK_REM * (1.0 + eps)
    for T1_rem in [TK_REM, TK_REM * (1.0 + 0.5 * eps)]:
        sc_rem = lambda T: max(0.0, math.log(2.0) - 0.25 / (T ** 2))
        b0_r, b1_r = 1.0 / T0_rem, 1.0 / T1_rem
        d_exact_closed = rem_dPA_closed(b0_r, b1_r)
        d_integral, _ = quad(lambda T: (sc_rem(T) - sc_rem(T1_rem)) / T0_rem, T1_rem, T0_rem, epsabs=1e-14, epsrel=1e-14)
        am_delta_sc = sc_rem(T0_rem) - sc_rem(T1_rem)
        ratio_exact = (T0_rem + T1_rem) / (T0_rem - T1_rem)
        # Corollary 3c exact second-moment exponent d_2 = psi(2*b1 - b0) + psi(b0) - 2*psi(b1)
        d2_psi = rem_psi(2.0 * b1_r - b0_r) + rem_psi(b0_r) - 2.0 * rem_psi(b1_r)
        d2_cl  = rem_d2_closed(b0_r, b1_r)
        T2_eff = 1.0 / (2.0 * b1_r - b0_r)
        d2_T_int = (quad(lambda T: (sc_rem(T) - sc_rem(T1_rem)) / T0_rem, T1_rem, T0_rem, epsabs=1e-14, epsrel=1e-14)[0]
                  + quad(lambda T: (sc_rem(T1_rem) - sc_rem(T)) / T2_eff, T2_eff, T1_rem, epsabs=1e-14, epsrel=1e-14)[0])
        assert abs(d_exact_closed - d_integral) < 1e-14
        assert abs(am_delta_sc / d_exact_closed - ratio_exact) < 1e-12
        assert abs(d2_psi - d2_cl) < 1e-14 and abs(d2_psi - d2_T_int) < 1e-13
        if T1_rem == TK_REM:
            assert abs(d2_cl - d_exact_closed) < 1e-14
            print(f"  REM T0=(1+{eps:.2f})*TK -> TK: d_PA=d_2={d_exact_closed:.6f} vs AM s_c(T0)={am_delta_sc:.6f} | exact ratio (T0+TK)/(T0-TK)={ratio_exact:.2f}x")

# Verify all 3 regimes of Corollary 3c on REM (liquid-to-liquid d_2=2*d_PA, crossover d_PA<d_2<2*d_PA, glass d_2=d_PA)
for reg_lbl, T0_f, T1_f in [
    ("REM Liq->Liq (2b1-b0<bK)", 2.0, 1.40),
    ("REM Liq->Cross (b2>bK)  ", 2.0, 1.15),
    ("REM Liq->TK (T1=TK)     ", 2.0, 1.00),
    ("REM Liq->Glass (T1<TK)  ", 2.0, 0.50),
]:
    b0_r, b1_r = bK_REM / T0_f, bK_REM / T1_f
    dPA_r = rem_dPA_closed(b0_r, b1_r)
    d2_r  = rem_d2_closed(b0_r, b1_r)
    d2_p  = rem_psi(2.0 * b1_r - b0_r) + rem_psi(b0_r) - 2.0 * rem_psi(b1_r)
    am_r  = max(0.0, math.log(2.0) - 0.25 * b0_r ** 2) - max(0.0, math.log(2.0) - 0.25 * b1_r ** 2)
    assert abs(d2_r - d2_p) < 1e-14
    if 2.0 * b1_r - b0_r <= bK_REM:
        assert abs(d2_r - 2.0 * dPA_r) < 1e-14
    elif b1_r < bK_REM:
        assert dPA_r < d2_r < 2.0 * dPA_r
    else:
        assert abs(d2_r - dPA_r) < 1e-14
    print(f"  {reg_lbl}: d_PA={dPA_r:.6f}, d_2={d2_r:.6f} (d_2/d_PA={d2_r/dPA_r:.4f}), AM -Ds_c={am_r:.6f} ({am_r/dPA_r:.2f}x)")

print("\n--- 4A2. Adversarial Finite-Ensemble Tests (Non-Gaussian, Soft-Deep Counterexample, NVT HS) ---")
def _check_thm3a_ensemble(name, N_ens, e_a, c_a, G_idx, T0_e, T1_e, cv_vib=1.0):
    def stats(T):
        b = 1.0 / T
        logZ_a = N_ens * (-b * e_a + c_a + cv_vib * math.log(T))
        m = float(np.max(logZ_a))
        logZ = m + math.log(float(np.sum(np.exp(logZ_a - m))))
        p = np.exp(logZ_a - logZ)
        u_eq = float(np.sum(p * e_a)) + cv_vib * T
        s_vib_eq = float(np.sum(p * (c_a + cv_vib * (1.0 + math.log(T)))))
        s_c = float(-np.sum(p * np.log(np.maximum(p, 1e-300))) / N_ens)
        s_eq = s_c + s_vib_eq

        logZ_G_a = logZ_a[G_idx]
        mG = float(np.max(logZ_G_a))
        logZ_G = mG + math.log(float(np.sum(np.exp(logZ_G_a - mG))))
        pG = np.exp(logZ_G_a - logZ_G)
        u_G = float(np.sum(pG * e_a[G_idx])) + cv_vib * T
        s_vib_G = float(np.sum(pG * (c_a[G_idx] + cv_vib * (1.0 + math.log(T)))))
        s_c_G = float(-np.sum(pG * np.log(np.maximum(pG, 1e-300))) / N_ens)
        s_G = s_c_G + s_vib_G
        return (logZ - logZ_G) / N_ens, s_eq, s_G, s_c, s_c_G, s_vib_eq, s_vib_G, u_eq, u_G

    nP0, _, _, sc_T0, _, _, _, _, _ = stats(T0_e)
    nP1, _, _, sc_T1, _, _, _, _, _ = stats(T1_e)
    int_T, _ = quad(lambda T: (stats(T)[1] - stats(T)[2]) / T0_e, T1_e, T0_e, epsabs=1e-12, epsrel=1e-11)
    int_b, _ = quad(lambda b: stats(1.0 / b)[7] - stats(1.0 / b)[8], 1.0 / T0_e, 1.0 / T1_e, epsabs=1e-12, epsrel=1e-11)
    int_sc_ex, _ = quad(lambda T: (stats(T)[3] - stats(T)[4]) / T0_e, T1_e, T0_e, epsabs=1e-12, epsrel=1e-11)
    sc_G_max = math.log(len(G_idx)) / N_ens
    int_sc_max, _ = quad(lambda T: (stats(T)[3] - sc_G_max) / T0_e, T1_e, T0_e, epsabs=1e-12, epsrel=1e-11)
    int_svib, _ = quad(lambda T: (stats(T)[5] - stats(T)[6]) / T0_e, T1_e, T0_e, epsabs=1e-12, epsrel=1e-11)
    rhs_T = (T1_e / T0_e) * nP1 + int_T
    rhs_b = nP1 + int_b
    assert abs(nP0 - rhs_T) < 1e-10 and abs(nP0 - rhs_b) < 1e-10
    assert int_sc_ex >= int_sc_max - 1e-12  # Gibbs max-entropy strengthening

    # Corollary 3c: exact d_2^RW (Z-identity, beta-integral, T-integral), harmonic d_2^fam, and CS sandwich
    b0_e, b1_e = 1.0 / T0_e, 1.0 / T1_e
    b2_e = 2.0 * b1_e - b0_e
    T2_e = 1.0 / b2_e
    def _logZ_full(b):
        lz = N_ens * (-b * e_a + c_a - cv_vib * math.log(b))
        m = float(np.max(lz))
        return m + math.log(float(np.sum(np.exp(lz - m)))), lz
    lZ0_e, lz0_e = _logZ_full(b0_e)
    lZ1_e, lz1_e = _logZ_full(b1_e)
    lZ2_e, _     = _logZ_full(b2_e)
    d2_RW_Z = (lZ2_e + lZ0_e - 2.0 * lZ1_e) / N_ens
    d2_RW_b, _ = quad(lambda db: stats(1.0 / (b1_e - db))[7] - stats(1.0 / (b1_e + db))[7], 0.0, b1_e - b0_e, epsabs=1e-12, epsrel=1e-11)
    s1_e = stats(T1_e)[1]
    d2_RW_T = (quad(lambda T: (stats(T)[1] - s1_e) / T0_e, T1_e, T0_e, epsabs=1e-12, epsrel=1e-11)[0]
             + quad(lambda T: (s1_e - stats(T)[1]) / T2_e, T2_e, T1_e, epsabs=1e-12, epsrel=1e-11)[0])
    lx_fam = 2.0 * (lz1_e - lZ1_e) - (lz0_e - lZ0_e)
    mx_f = float(np.max(lx_fam))
    d2_fam_dir = (mx_f + math.log(float(np.sum(np.exp(lx_fam - mx_f))))) / N_ens
    d2_fam_frm = d2_RW_Z - cv_vib * math.log((b1_e ** 2) / (b0_e * b2_e))
    lb_CS = nP0 - 2.0 * nP1
    assert abs(d2_RW_Z - d2_RW_b) < 1e-10 and abs(d2_RW_Z - d2_RW_T) < 1e-10
    assert abs(d2_fam_dir - d2_fam_frm) < 1e-12
    assert lb_CS <= d2_fam_dir + 1e-12 <= d2_RW_Z + 1e-12
    print(f"  [{name:<23}] P0={math.exp(-N_ens*nP0):.2e}, P1={math.exp(-N_ens*nP1):.3f} | "
          f"-lnP0/N={nP0:.5f}, d2_fam={d2_fam_dir:.5f}<=d2_RW={d2_RW_Z:.5f} | sc_max={int_sc_max:.5f}<=sc_ex={int_sc_ex:.5f}, svib={int_svib:+.5f}, AM={sc_T0-sc_T1:.5f}")
    return nP0, int_sc_max, int_sc_ex, int_svib

rng_adv = np.random.default_rng(42)
N_adv, M_adv = 20, 5000
e_skew = -rng_adv.exponential(0.06, M_adv)
G_skew = np.argsort(e_skew)[:5]
_check_thm3a_ensemble("Skewed exp (het G)", N_adv, e_skew, np.zeros(M_adv), G_skew, 2.0, 0.25)

e_bi = np.concatenate([rng_adv.normal(-0.45, 0.015, 5), rng_adv.normal(0.0, 0.05, M_adv - 5)])
G_bi = np.arange(5)
_check_thm3a_ensemble("Bimodal 2-cluster", N_adv, e_bi, np.zeros(M_adv), G_bi, 2.0, 0.30)

e_t3 = -np.abs(rng_adv.standard_t(3, M_adv)) * 0.03
G_t3 = np.argsort(e_t3)[:1]
_check_thm3a_ensemble("Heavy-tail Student-t3", N_adv, e_t3, np.zeros(M_adv), G_t3, 3.0, 0.25)

c_stiff = np.zeros(M_adv)
c_stiff[G_bi] = -0.15
nP_st, dsc_st, _, dsv_st = _check_thm3a_ensemble("Stiff deep (dsvib>0)", N_adv, e_bi, c_stiff, G_bi, 2.0, 0.30)
assert dsv_st > 0.0 and nP_st >= dsc_st

e_gs1 = np.concatenate([[-0.45], rng_adv.normal(0.0, 0.05, M_adv - 1)])
c_soft = np.zeros(M_adv)
c_soft[0] = +0.20
nP_sf, dsc_sf, _, dsv_sf = _check_thm3a_ensemble("Soft deep (dsvib<0 ADV)", N_adv, e_gs1, c_soft, np.array([0]), 2.5, 0.25)
assert dsv_sf < 0.0 and nP_sf < dsc_sf
print("  Confirmed: full identity holds to <1e-10 on all adversarial ensembles; dropping Delta s_vib requires int Delta s_vib >= 0.")

# NVT Hard-Sphere free-volume ensemble (direct analog to Amey & Machta 2103.13837 Eq. 13 & Eqs. 32-33)
phi_J_adv = np.concatenate([rng_adv.uniform(0.662, 0.664, 5), rng_adv.uniform(0.635, 0.652, M_adv - 5)])
G_hs_adv = np.arange(5)
phi0_hs, phi1_hs = 0.50, 0.630
def _hs_stats(phi):
    S_a = 3.0 * np.log(phi_J_adv - phi)
    Z_a = 3.0 * phi / (phi_J_adv - phi)
    logOm = N_adv * S_a
    m = float(np.max(logOm))
    logZ = m + math.log(float(np.sum(np.exp(logOm - m))))
    p = np.exp(logOm - logZ)
    Z_eq = float(np.sum(p * Z_a))
    S_c = float(-np.sum(p * np.log(np.maximum(p, 1e-300))) / N_adv)
    logOmG = logOm[G_hs_adv]
    mG = float(np.max(logOmG))
    logZG = mG + math.log(float(np.sum(np.exp(logOmG - mG))))
    pG = np.exp(logOmG - logZG)
    Z_G = float(np.sum(pG * Z_a[G_hs_adv]))
    return (logZ - logZG) / N_adv, Z_eq, Z_G, S_c
nP_hs0, _, _, Sc_hs0 = _hs_stats(phi0_hs)
nP_hs1, _, _, Sc_hs1 = _hs_stats(phi1_hs)
int_Z_hs, _ = quad(lambda ph: (_hs_stats(ph)[1] - _hs_stats(ph)[2]) / ph, phi0_hs, phi1_hs, epsabs=1e-12, epsrel=1e-11)
assert abs(nP_hs0 - (nP_hs1 + int_Z_hs)) < 1e-10
print(f"  [NVT HS free-volume     ] P0={math.exp(-N_adv*nP_hs0):.2e}, P1={math.exp(-N_adv*nP_hs1):.3f} | "
      f"-lnP0/N={nP_hs0:.5f} == -lnP1/N+int(Z_eq-Z_G)/phi={nP_hs1+int_Z_hs:.5f} | AM -Delta Sc={Sc_hs0-Sc_hs1:.5f} ({(Sc_hs0-Sc_hs1)/nP_hs0:.2f}x larger)")

print("\n--- 4A3. Direct Seeded 20-Step Systematic PA Simulation on Gaussian REM (Tier 1: Exact 2^N; Tier 2: N=16..64 & Collapse N=80) ---")
def _systematic_resample(weights, rng_pa):
    R_p = len(weights)
    cdf = np.cumsum(weights)
    cdf /= cdf[-1]
    u0 = rng_pa.random() / R_p
    return np.searchsorted(cdf, u0 + np.arange(R_p) / R_p)

def _exact_rem_bottom_L(N_rem, L_tail, rng_pa):
    """Exact Renyi order-statistic draw of the L lowest energies of 2^N i.i.d. N(0, N/2) states."""
    M_rem = float(2 ** N_rem)
    j = np.arange(L_tail, dtype=np.float64)
    y = np.cumsum(rng_pa.exponential(1.0, size=L_tail) / (1.0 - j / M_rem))
    log_u = np.where(y / M_rem < 1e-7,
                     np.log(y) - N_rem * math.log(2.0) - 0.5 * (y / M_rem),
                     np.log(-np.expm1(-y / M_rem)))
    z = np.empty(L_tail, dtype=np.float64)
    ms = log_u > -30.0
    z[ms] = ndtri(np.exp(log_u[ms]))
    if np.any(~ms):
        lu = log_u[~ms]
        zc = -np.sqrt(np.maximum(1.0, -2.0 * lu - np.log(np.maximum(1.0, -4.0 * math.pi * lu))))
        for _ in range(6):
            f_val = log_ndtr(zc) - lu
            df_val = np.exp(-0.5 * zc ** 2 - 0.5 * math.log(2.0 * math.pi) - log_ndtr(zc))
            zc -= f_val / df_val
        z[~ms] = zc
    return math.sqrt(0.5 * N_rem) * z

def _exact_log_bulk_Z(N_rem, L_tail, E_cut, beta):
    sig = math.sqrt(0.5 * N_rem)
    a = (E_cut + 0.5 * N_rem * beta) / sig
    log_M_rem = N_rem * math.log(2.0) + math.log1p(-L_tail / (2.0 ** N_rem))
    return log_M_rem + 0.25 * N_rem * (beta ** 2) + float(log_ndtr(-a))

def _sample_trunc_normal_right(mu, sig, a, size, rng_pa):
    if size == 0:
        return np.empty(0, dtype=np.float64)
    z_a = (a - mu) / sig
    lu = np.log(rng_pa.random(size)) + float(log_ndtr(-z_a))
    z_neg = np.empty(size, dtype=np.float64)
    ms = lu > -30.0
    z_neg[ms] = ndtri(np.exp(lu[ms]))
    if np.any(~ms):
        lu2 = lu[~ms]
        zc = -np.sqrt(np.maximum(1.0, -2.0 * lu2 - np.log(np.maximum(1.0, -4.0 * math.pi * lu2))))
        for _ in range(6):
            f_val = log_ndtr(zc) - lu2
            df_val = np.exp(-0.5 * zc ** 2 - 0.5 * math.log(2.0 * math.pi) - log_ndtr(zc))
            zc -= f_val / df_val
        z_neg[~ms] = zc
    return mu - sig * z_neg

rng_rem = np.random.default_rng(20260550)

# Tier 1: Quenched disorder-averaged (5 instances) exact 2^N REM enumeration (zero approximation) at N = 16, 20 across all 3 regimes of Corollary 3c
print("  [Tier 1: Quenched disorder-averaged (5 inst) exact 2^N REM + 20-step systematic PA, R=50000]")
for N_r in [16, 20]:
    M_r = 1 << N_r
    n_inst_t1 = 5
    acc_t1 = {k: [] for k in ["Liq->Liq", "Liq->Cross", "Liq->Glass"]}
    for _ in range(n_inst_t1):
        E_r = rng_rem.normal(0.0, math.sqrt(0.5 * N_r), size=M_r)
        ord_r = np.argsort(E_r)
        def _lZp_rem(b):
            x = -b * E_r
            mx = float(np.max(x))
            ex = np.exp(x - mx)
            s = float(np.sum(ex))
            return mx + math.log(s), ex / s
        for reg_name, T0f, T1f, R_pa in [
            ("Liq->Liq",   2.0, 1.40, 50000),
            ("Liq->Cross", 2.0, 1.15, 50000),
            ("Liq->Glass", 2.0, 0.50, 50000),
        ]:
            T0_r, T1_r = T0f * TK_REM, T1f * TK_REM
            b0_r, b1_r = 1.0 / T0_r, 1.0 / T1_r
            lZ0_r, p0_r = _lZp_rem(b0_r)
            lZ1_r, p1_r = _lZp_rem(b1_r)
            lZ2_r, _    = _lZp_rem(2.0 * b1_r - b0_r)
            d2_ex_r = (lZ2_r + lZ0_r - 2.0 * lZ1_r) / N_r
            dKL_ex_r = float(np.sum(p1_r * np.log(np.maximum(p1_r, 1e-300) / np.maximum(p0_r, 1e-300)))) / N_r
            sc0_r = float(-np.sum(p0_r * np.log(np.maximum(p0_r, 1e-300)))) / N_r
            sc1_r = float(-np.sum(p1_r * np.log(np.maximum(p1_r, 1e-300)))) / N_r
            am_dsc_r = sc0_r - sc1_r
            kG_r = int(np.searchsorted(np.cumsum(p1_r[ord_r]), 0.90)) + 1
            G_mask_r = np.zeros(M_r, dtype=bool)
            G_mask_r[ord_r[:kG_r]] = True
            P0_G_r = float(np.sum(p0_r[G_mask_r]))
            P1_G_r = float(np.sum(p1_r[G_mask_r]))
            dPA_ex_r = -math.log(P0_G_r) / N_r + (T1_r / T0_r) * math.log(P1_G_r) / N_r
            assert d2_ex_r >= dPA_ex_r + ((2.0 - T1_r / T0_r) / N_r) * math.log(P1_G_r) - 1e-12
            assert d2_ex_r >= dKL_ex_r - 1e-12

            cdf0_r = np.cumsum(p0_r); cdf0_r[-1] = 1.0
            idx_r = np.searchsorted(cdf0_r, rng_rem.random(R_pa))
            P0_emp_r = float(np.mean(G_mask_r[idx_r]))
            lw_r = -(b1_r - b0_r) * E_r[idx_r]; lw_r -= np.max(lw_r); w_r = np.exp(lw_r)
            d2_W_r = math.log(R_pa / float((np.sum(w_r) ** 2) / np.sum(w_r ** 2))) / N_r
            K_pa = 20
            betas_pa = np.linspace(b0_r, b1_r, K_pa + 1)
            idx_c = idx_r.copy(); anc_c = np.arange(R_pa); logQ_r = 0.0
            for k in range(K_pa):
                lw_k = -(betas_pa[k + 1] - betas_pa[k]) * E_r[idx_c]
                mx_k = float(np.max(lw_k))
                wk = np.exp(lw_k - mx_k)
                logQ_r += mx_k + math.log(float(np.mean(wk)))
                sel = _systematic_resample(wk, rng_rem)
                idx_c = idx_c[sel]; anc_c = anc_c[sel]
            cnt_r = np.bincount(anc_c, minlength=R_pa)
            d2_PA_r = math.log(float(np.sum(cnt_r.astype(float) ** 2)) / R_pa) / N_r
            P1_PA_r = float(np.mean(G_mask_r[idx_c]))
            df_err_r = abs(-(lZ0_r + logQ_r) / (N_r * b1_r) - (-lZ1_r / (N_r * b1_r)))
            acc_t1[reg_name].append((dKL_ex_r, dPA_ex_r, d2_ex_r, d2_W_r, d2_PA_r, am_dsc_r, math.log(P0_emp_r), math.log(P0_G_r), P1_PA_r, df_err_r))
    for reg_name in ["Liq->Liq", "Liq->Cross", "Liq->Glass"]:
        m = np.mean(np.array(acc_t1[reg_name]), axis=0)
        dKL_m, dPA_m, d2_m, d2W_m, d2PA_m, am_m, lP0e_m, lP0_m, P1_m, df_m = m
        P0e_gm, P0_gm, Pam_gm = math.exp(lP0e_m), math.exp(lP0_m), math.exp(-N_r * am_m)
        Neff_PA_gm, Neff_W_gm, Neff_th_gm = 50000.0 * math.exp(-N_r * d2PA_m), 50000.0 * math.exp(-N_r * d2W_m), 50000.0 * math.exp(-N_r * d2_m)
        assert abs(P0e_gm - P0_gm) / P0_gm < 0.03
        assert abs(d2W_m - d2_m) < 0.002
        assert df_m < 0.002 and P0_gm > 10.0 * Pam_gm
        if reg_name == "Liq->Glass" and N_r == 20:
            assert abs(d2PA_m - d2_m) / d2_m < 0.03 and P0_gm / Pam_gm > 200.0
        print(f"    N={N_r:2d} {reg_name:<10}: dKL={dKL_m:.4f}, dPA={dPA_m:.4f}, d2={d2_m:.4f} (d2/dKL={d2_m/dKL_m:.2f}, W={d2W_m:.4f}, PA={d2PA_m:.4f}) | "
              f"AM={am_m:.4f} | P0_gm={P0e_gm:.2e}/{P0_gm:.2e} ({P0_gm/Pam_gm:.1f}x AM, R*AM={50000.0*Pam_gm:.1e}) | Neff_gm: PA={Neff_PA_gm:5.0f}, W={Neff_W_gm:5.0f}, th={Neff_th_gm:5.0f} | P1={P1_m:.3f}, |df|={df_m:.1e}")

# Cross-check Renyi extreme-value tail + bulk against full 2^20 enumeration (5 realizations each at T0=1.5*TK -> 0.5*TK)
d2_full_chk, d2_hyb_chk = [], []
b0_chk, b1_chk = bK_REM / 1.5, bK_REM / 0.5
for _ in range(5):
    E_f = rng_rem.normal(0.0, math.sqrt(10.0), size=1 << 20)
    def _lz_f(b):
        x = -b * E_f; m = float(np.max(x)); return m + math.log(float(np.sum(np.exp(x - m))))
    d2_full_chk.append((_lz_f(2.0 * b1_chk - b0_chk) + _lz_f(b0_chk) - 2.0 * _lz_f(b1_chk)) / 20.0)
    Et_h = _exact_rem_bottom_L(20, 5000, rng_rem)
    def _lz_h(b):
        x = -b * Et_h; m = float(np.max(x))
        lzt = m + math.log(float(np.sum(np.exp(x - m))))
        lzb = _exact_log_bulk_Z(20, 5000, Et_h[-1], b)
        mm = max(lzt, lzb)
        return mm + math.log(math.exp(lzt - mm) + math.exp(lzb - mm))
    d2_hyb_chk.append((_lz_h(2.0 * b1_chk - b0_chk) + _lz_h(b0_chk) - 2.0 * _lz_h(b1_chk)) / 20.0)
assert abs(float(np.mean(d2_full_chk)) - float(np.mean(d2_hyb_chk))) < 0.03
print(f"  [Cross-check N=20 (5 inst, 1.5TK->0.5TK): full 2^20 mean d2={np.mean(d2_full_chk):.4f} vs Renyi-tail+bulk={np.mean(d2_hyb_chk):.4f}]")

# Tier 2: Quenched disorder-averaged (10 instances) large-N scaling (N = 16, 24, 32, 48, 64) near T_K (T0 = 1.3*TK -> T1 = 0.5*TK)
print("  [Tier 2: Quenched disorder-averaged (10 inst) large-N REM (exact Renyi tail L=8000 + bulk), 20-step PA, T0=1.3*TK->0.5*TK, R=50000]")
T0_t2, T1_t2 = 1.3 * TK_REM, 0.5 * TK_REM
b0_t2, b1_t2 = 1.0 / T0_t2, 1.0 / T1_t2
am_inf_t2 = math.log(2.0) - 0.25 * (b0_t2 ** 2)
dPA_inf_t2 = rem_dPA_closed(b0_t2, b1_t2)
print(f"    Asymptotic (N->inf): d_PA = d_2 = {dPA_inf_t2:.5f}, AM s_c(T0) = {am_inf_t2:.5f} (ratio {am_inf_t2/dPA_inf_t2:.2f}x)")
for N_t2 in [16, 24, 32, 48, 64]:
    R_t2, L_t2, n_inst_t2 = 50000, 8000, 10
    rows_t2 = []
    for _ in range(n_inst_t2):
        Et_2 = _exact_rem_bottom_L(N_t2, L_t2, rng_rem)
        def _lZp_t2(b):
            x = -b * Et_2; m = float(np.max(x))
            lzt = m + math.log(float(np.sum(np.exp(x - m))))
            lzb = _exact_log_bulk_Z(N_t2, L_t2, Et_2[-1], b)
            mm = max(lzt, lzb)
            return mm + math.log(math.exp(lzt - mm) + math.exp(lzb - mm)), lzt
        lZ0_2, lZt0_2 = _lZp_t2(b0_t2)
        lZ1_2, lZt1_2 = _lZp_t2(b1_t2)
        lZ2_2, _      = _lZp_t2(2.0 * b1_t2 - b0_t2)
        p_tail0_2 = math.exp(lZt0_2 - lZ0_2)
        p_tail1_2 = math.exp(lZt1_2 - lZ1_2)
        assert p_tail1_2 > 0.999
        p1_t2 = np.exp(-b1_t2 * Et_2 - lZ1_2)
        kG_2 = int(np.searchsorted(np.cumsum(p1_t2), 0.95)) + 1
        p0_t2 = np.exp(-b0_t2 * Et_2 - lZ0_2)
        P0_G_2 = float(np.sum(p0_t2[:kG_2]))
        P1_G_2 = float(np.sum(p1_t2[:kG_2]))
        dPA_2 = -math.log(P0_G_2) / N_t2 + (T1_t2 / T0_t2) * math.log(P1_G_2) / N_t2
        d2_2  = (lZ2_2 + lZ0_2 - 2.0 * lZ1_2) / N_t2
        n_t2 = int(rng_rem.binomial(R_t2, p_tail0_2))
        E_pop2 = np.empty(R_t2); inG_2 = np.zeros(R_t2, dtype=bool)
        if n_t2 > 0:
            cdf_t2 = np.cumsum(p0_t2 / p_tail0_2); cdf_t2[-1] = 1.0
            it2 = np.searchsorted(cdf_t2, rng_rem.random(n_t2))
            E_pop2[:n_t2] = Et_2[it2]; inG_2[:n_t2] = it2 < kG_2
        E_pop2[n_t2:] = _sample_trunc_normal_right(-0.5 * b0_t2 * N_t2, math.sqrt(0.5 * N_t2), Et_2[-1], R_t2 - n_t2, rng_rem)
        P0_emp_2 = float(np.mean(inG_2))
        lw_2 = -(b1_t2 - b0_t2) * E_pop2; lw_2 -= np.max(lw_2); w_2 = np.exp(lw_2)
        d2_W_2 = math.log(R_t2 / float((np.sum(w_2) ** 2) / np.sum(w_2 ** 2))) / N_t2
        K_pa = 20; betas_2 = np.linspace(b0_t2, b1_t2, K_pa + 1)
        Ec_2 = E_pop2.copy(); inGc_2 = inG_2.copy(); ancc_2 = np.arange(R_t2); logQ_2 = 0.0
        for k in range(K_pa):
            lw_k = -(betas_2[k + 1] - betas_2[k]) * Ec_2
            mx_k = float(np.max(lw_k))
            wk = np.exp(lw_k - mx_k)
            logQ_2 += mx_k + math.log(float(np.mean(wk)))
            sel = _systematic_resample(wk, rng_rem)
            Ec_2 = Ec_2[sel]; inGc_2 = inGc_2[sel]; ancc_2 = ancc_2[sel]
        cnt_2 = np.bincount(ancc_2, minlength=R_t2)
        d2_PA_2 = math.log(float(np.sum(cnt_2.astype(float) ** 2)) / R_t2) / N_t2
        P1_PA_2 = float(np.mean(inGc_2))
        df_err_2 = abs(-(lZ0_2 + logQ_2) / (N_t2 * b1_t2) - (-lZ1_2 / (N_t2 * b1_t2)))
        rows_t2.append((dPA_2, -math.log(P0_emp_2) / N_t2 + (T1_t2 / T0_t2) * math.log(P1_G_2) / N_t2,
                        d2_2, d2_W_2, d2_PA_2, math.log(P0_emp_2), math.log(P0_G_2), P1_PA_2, df_err_2))
    arr_2 = np.array(rows_t2)
    m2 = np.mean(arr_2, axis=0); se2 = np.std(arr_2, axis=0, ddof=1) / math.sqrt(n_inst_t2)
    dPA_m2, dPAe_m2, d2_m2, d2W_m2, d2PA_m2, lP0e_m2, lP0_m2, P1_m2, df_m2 = m2
    P0e_gm2, P0_gm2, P_am_2 = math.exp(lP0e_m2), math.exp(lP0_m2), math.exp(-N_t2 * am_inf_t2)
    Neff_PA_gm2, Neff_W_gm2, Neff_th_gm2 = R_t2 * math.exp(-N_t2 * d2PA_m2), R_t2 * math.exp(-N_t2 * d2W_m2), R_t2 * math.exp(-N_t2 * d2_m2)
    assert abs(P0e_gm2 - P0_gm2) / P0_gm2 < 0.03
    assert abs(d2W_m2 - d2_m2) < 0.002
    assert df_m2 < 0.001
    if N_t2 == 64:
        assert P0_gm2 / P_am_2 > 1e6 and Neff_PA_gm2 > 1000.0 and R_t2 * P_am_2 < 0.002 and abs(d2PA_m2 - d2_m2) / d2_m2 < 0.03
    print(f"    N={N_t2:2d}: dPA={dPA_m2:.4f}+/-{se2[0]:.4f} (emp {dPAe_m2:.4f}) | d2={d2_m2:.4f}+/-{se2[2]:.4f} (W {d2W_m2:.4f}, PA {d2PA_m2:.4f}) | "
          f"P0_gm={P0e_gm2:.2e}/{P0_gm2:.2e} ({P0_gm2/P_am_2:.1e}x AM, R*AM={R_t2*P_am_2:.1e}) | Neff_gm: PA={Neff_PA_gm2:5.0f}, W={Neff_W_gm2:5.0f}, th={Neff_th_gm2:5.0f} | P1={P1_m2:.3f}, |df|={df_m2:.1e}")

# Direct collapse check (5 instances) when N > N_max(R, T0): N = 80, T0 = 2.0*TK -> 0.5*TK, R = 50000
N_col, R_col, n_col = 80, 50000, 5
T0_col, T1_col = 2.0 * TK_REM, 0.5 * TK_REM
b0_col, b1_col = 1.0 / T0_col, 1.0 / T1_col
col_hits, col_df, col_dPA, col_d2, col_RP0 = [], [], [], [], []
for _ in range(n_col):
    Et_col = _exact_rem_bottom_L(N_col, 8000, rng_rem)
    def _lZp_col(b):
        x = -b * Et_col; m = float(np.max(x))
        lzt = m + math.log(float(np.sum(np.exp(x - m))))
        lzb = _exact_log_bulk_Z(N_col, 8000, Et_col[-1], b)
        mm = max(lzt, lzb)
        return mm + math.log(math.exp(lzt - mm) + math.exp(lzb - mm)), lzt
    lZ0_col, lZt0_col = _lZp_col(b0_col)
    lZ1_col, lZt1_col = _lZp_col(b1_col)
    lZ2_col, _        = _lZp_col(2.0 * b1_col - b0_col)
    p_tail0_col = math.exp(lZt0_col - lZ0_col)
    p1_col = np.exp(-b1_col * Et_col - lZ1_col)
    kG_col = int(np.searchsorted(np.cumsum(p1_col), 0.95)) + 1
    p0_col = np.exp(-b0_col * Et_col - lZ0_col)
    P0_G_col = float(np.sum(p0_col[:kG_col]))
    P1_G_col = float(np.sum(p1_col[:kG_col]))
    col_dPA.append(-math.log(P0_G_col) / N_col + (T1_col / T0_col) * math.log(P1_G_col) / N_col)
    col_d2.append((lZ2_col + lZ0_col - 2.0 * lZ1_col) / N_col)
    col_RP0.append(R_col * P0_G_col)
    n_tc = int(rng_rem.binomial(R_col, p_tail0_col))
    E_pop_col = np.empty(R_col); inG_col = np.zeros(R_col, dtype=bool)
    if n_tc > 0:
        cdf_tc = np.cumsum(p0_col / p_tail0_col); cdf_tc[-1] = 1.0
        itc = np.searchsorted(cdf_tc, rng_rem.random(n_tc))
        E_pop_col[:n_tc] = Et_col[itc]; inG_col[:n_tc] = itc < kG_col
    E_pop_col[n_tc:] = _sample_trunc_normal_right(-0.5 * b0_col * N_col, math.sqrt(0.5 * N_col), Et_col[-1], R_col - n_tc, rng_rem)
    betas_col = np.linspace(b0_col, b1_col, 21)
    Ec_col = E_pop_col.copy(); logQ_col = 0.0
    for k in range(20):
        lw_k = -(betas_col[k + 1] - betas_col[k]) * Ec_col
        mx_k = float(np.max(lw_k))
        wk = np.exp(lw_k - mx_k)
        logQ_col += mx_k + math.log(float(np.mean(wk)))
        Ec_col = Ec_col[_systematic_resample(wk, rng_rem)]
    f_ex_col = -lZ1_col / (N_col * b1_col)
    f_pa_col = -(lZ0_col + logQ_col) / (N_col * b1_col)
    col_hits.append(int(np.sum(inG_col)))
    col_df.append(f_pa_col - f_ex_col)
assert sum(col_hits) == 0 and float(np.mean(col_df)) > 0.02
Nmax_col_1 = math.log(R_col) / float(np.mean(col_dPA))
print(f"  [Collapse check (5 inst) N={N_col}, T0=2.0*TK->0.5*TK, R={R_col}]: mean dPA={np.mean(col_dPA):.4f} (Nmax(M=1)={Nmax_col_1:.1f}), d2={np.mean(col_d2):.4f}, mean R*P0={np.mean(col_RP0):.3f} -> total hits={sum(col_hits)}/5 runs (TV>=0.95), mean f_PA-f_ex={np.mean(col_df):+.4f} [CONFIRMED COLLAPSE]")

print("\n--- 4B. Direct Validation on Jung et al. (arXiv:2507.03590) Zenodo Dataset (2D KA) ---")
for N, T0_pa, Ns_used in [(44, 0.122, 2.0e4), (77, 0.111, 7.8e5)]:
    r = ka_res[N]
    NA, NB, NC, rho, I_F, _, _ = KA2D_META[N]
    A = N / rho
    T_asc = r["T"][::-1]
    sc_asc = r["sc_ex"][::-1]
    sc_zero = np.maximum(0.0, sc_asc - sc_asc[0])
    m_all = (T_asc >= 0.001 - 1e-9) & (T_asc <= T0_pa + 1e-9)
    d_PA_sc_all = float(np.trapezoid(sc_zero[m_all], T_asc[m_all]) / T0_pa)
    sc_T0_am = float(sc_zero[m_all][-1])  # Amey-Machta -Delta s_c = s_c(T0) - s_c(0.001)

    e_gs = float(r["einh"][-1])
    ev_gs = float(r["ev_sum"][-1])
    ev_T0 = float(r["ev_sum"][ZDATA[str(N)]["tlist"].index(f"{T0_pa:.3f}")])
    b0 = 1.0 / T0_pa
    beta = r["beta"]
    energy = r["energy"]
    mb = (beta >= b0 - 1e-4) & (beta <= 1000.0 + 1e-4)
    du = energy[mb] - (e_gs + ((N - 1.0) / N) / beta[mb])
    d_u_simp = float(simpson(du, x=beta[mb]))

    def df_direct_at(bl):
        idx = int(beta.searchsorted(bl + 0.001, "left")) - 1
        I_N = float(simpson(energy[: idx + 1], x=beta[: idx + 1]))
        logZ = N * math.log(A / (2.0 * math.pi * bl)) - math.lgamma(N + 1)
        s_tot = 1.0 + logZ / N + r["s_mix_ex"] + bl * energy[idx] - I_N - I_F
        s_gl_gs = ((2 * N - 2.0) - (2 * N - 2.0) * math.log(bl) - ev_gs
                   + math.log(N) + math.log(A / (2.0 * math.pi)) + 1.0 - math.log(bl)) / N
        return bl * (e_gs + ((N - 1.0) / N) / bl - energy[idx]) + (s_tot - s_gl_gs)

    df_diff = df_direct_at(b0) - df_direct_at(1000.0)
    assert abs(df_diff - d_u_simp) / df_diff < 0.02
    stiff_ent = (ev_gs - ev_T0) / N
    assert stiff_ent > 0.0
    # Exact additive decomposition of harmonic ground-state proxy df_diff into s_c + d_svib_harm + s_anh_eq:
    sanh_asc = np.array(ZDATA[str(N)]["sanh"], dtype=float)[::-1]
    ev_asc = r["ev_sum"][::-1]
    dsvib_harm_arr = (ev_asc[0] - ev_asc) / N
    term_vib_harm = float(np.trapezoid(dsvib_harm_arr[m_all], T_asc[m_all]) / T0_pa)
    term_sanh_eq  = float(np.trapezoid(sanh_asc[m_all], T_asc[m_all]) / T0_pa)
    sum_decomp = d_PA_sc_all + term_vib_harm + term_sanh_eq
    assert abs(sum_decomp - df_diff) < 0.001
    P_fam = math.exp(-N * d_PA_sc_all)
    P_gs  = math.exp(-N * d_u_simp)
    P_am  = math.exp(-N * sc_T0_am)
    assert sc_T0_am > 3.0 * d_PA_sc_all
    print(f"  N={N:2d} (T0={T0_pa}, Ns={Ns_used:.1e}):")
    print(f"    Thm3 d_PA(s_c)={d_PA_sc_all:.5f} (N*d={N*d_PA_sc_all:5.2f}, Ns*P={Ns_used*P_fam:7.1f}) | "
          f"d_gs^harm(beta-int)={d_u_simp:.5f} vs direct={df_diff:.5f} (N*d={N*d_u_simp:5.2f}, Ns*P_gs={Ns_used*P_gs:6.1f}) | d_svib(T0)=+{stiff_ent:.4f}")
    print(f"    Harmonic-proxy decomposition: int(s_c)/T0={d_PA_sc_all:.5f} + int(d_svib_harm)/T0={term_vib_harm:+.5f} + int(s_anh_eq)/T0={term_sanh_eq:+.5f} = {sum_decomp:.5f} (vs direct {df_diff:.5f})")
    print(f"    Amey-Machta Eq.33 s_c(T0)={sc_T0_am:.5f} ({sc_T0_am/d_PA_sc_all:.2f}x larger -> N*s_c={N*sc_T0_am:5.2f}, "
          f"exp(N*s_c)={math.exp(N*sc_T0_am):.2e}, Ns*P_AM={Ns_used*P_am:.2e}; overestimates R by {math.exp(N*(sc_T0_am-d_PA_sc_all)):.2e}x)")

print("\n--- 4B2. Corollary 3c Single-Step RW vs Stepwise PA Decomposition on Jung et al. Zenodo Dataset ---")
def _trapz_pw(x, y, a, b):
    ya = float(np.interp(a, x, y))
    yb = float(np.interp(b, x, y))
    m = (x > a) & (x < b)
    xs = np.concatenate([[a], x[m], [b]])
    ys = np.concatenate([[ya], y[m], [yb]])
    return float(np.trapezoid(ys, xs))

for N, T0_pa, Ns_used in [(44, 0.122, 2.0e4), (77, 0.111, 7.8e5)]:
    r = ka_res[N]
    beta = r["beta"]
    energy = r["energy"]
    nu_pot = (N - 1.0) / N
    # Subtract exact harmonic potential energy (N-1)/(N*beta) before piecewise-linear quadrature
    u_res = energy - nu_pot / beta
    b0 = 1.0 / T0_pa
    for T1_rw in [0.057, 0.025, 0.003]:
        b1 = 1.0 / T1_rw
        b2 = 2.0 * b1 - b0
        assert b2 <= beta[-1]
        d2_fam_2d = _trapz_pw(beta, u_res, b0, b1) - _trapz_pw(beta, u_res, b1, b2)
        d2_vib_2d = nu_pot * math.log((b1 ** 2) / (b0 * b2))
        d2_RW_2d  = d2_fam_2d + d2_vib_2d
        Neff_RW_2d  = Ns_used * math.exp(-N * d2_RW_2d)
        Neff_fam_2d = Ns_used * math.exp(-N * d2_fam_2d)
        assert d2_vib_2d > 0.0 and d2_fam_2d > 0.0
        if N == 77 and T1_rw == 0.057:
            assert Neff_RW_2d < 1e-4 and Neff_fam_2d > 1e4  # Explains Jung et al. RW failure vs PA success at T1=0.057
        if N == 77 and T1_rw == 0.003:
            assert abs(d2_fam_2d - 0.14154) / 0.14154 < 0.01  # Glass-phase collapse d_2^fam -> d_gs^harm within 1%
        print(f"  N={N:2d} ({T0_pa:.3f}->{T1_rw:.3f}): d2_RW={d2_RW_2d:.5f} (Neff_RW={Neff_RW_2d:.2e}) = "
              f"d2_vib={d2_vib_2d:.5f} ({math.exp(N*d2_vib_2d):.2e}x) + d2_fam={d2_fam_2d:.5f} (N*d2_fam={N*d2_fam_2d:5.2f}, Neff_fam={Neff_fam_2d:7.1f})")

r44 = ka_res[44]
T44 = r44["T"][::-1]
sc44 = np.maximum(0.0, r44["sc_ex"][::-1] - r44["sc_ex"][-1])
m44 = (T44 >= 0.001 - 1e-9) & (T44 <= 0.122 + 1e-9)
shape_44 = float(np.trapezoid(sc44[m44], T44[m44]) / 0.122) / float(sc44[m44][-1])

r77 = ka_res[77]
T77 = r77["T"][::-1]
sc77 = np.maximum(0.0, r77["sc_ex"][::-1] - r77["sc_ex"][-1])
m77 = (T77 >= 0.001 - 1e-9) & (T77 <= 0.111 + 1e-9)
d77_sc = float(np.trapezoid(sc77[m77], T77[m77]) / 0.111)
sc77_at_T0 = float(sc77[T77 <= 0.111 + 1e-9][-1])
shape_77 = d77_sc / sc77_at_T0
for N_big, T0_big, sc_big in [(176, 0.116, float(ka_res[176]["sc_ex"][-1])), (704, 0.125, float(ka_res[704]["sc_ex"][-1]))]:
    d_est = shape_77 * sc_big
    d_lo  = shape_44 * sc_big
    d_hi  = 0.50 * sc_big
    Nd = N_big * d_est
    assert Nd > 20.0
    log10_req    = (math.log(10.0) + Nd) / math.log(10.0)
    log10_req_lo = (math.log(10.0) + N_big * d_lo) / math.log(10.0)
    log10_req_hi = (math.log(10.0) + N_big * d_hi) / math.log(10.0)
    log10_req_am = (math.log(10.0) + N_big * sc_big) / math.log(10.0)
    print(f"  N={N_big:3d} (T0={T0_big}, s_c_corr={sc_big:.4f}): shape_77={shape_77:.4f} -> d_PA~{d_est:.4f}, N*d_PA={Nd:6.1f}, "
          f"req N_ind(M=10)=10^{log10_req:.1f} [bracket eta_44={shape_44:.4f}..0.50: 10^{log10_req_lo:.1f}..10^{log10_req_hi:.1f}; AM Eq.33 10^{log10_req_am:.1f}]")

print("\n--- 4C. 3D Sample-Complexity Ceiling (Theorem 3 vs Amey-Machta Eq. 33) & Target T0* ---")
Z_tab   = np.array([23.7, 24.6, 25.8, 28.3, 30.7, 32.0, 34.0, 37.6])
phi_tab = np.array([0.598, 0.602, 0.609, 0.619, 0.630, 0.635, 0.643, 0.655])
GAMMA_PHI_HS3D = float(np.polyfit(np.log(Z_tab[4:]), np.log(phi_tab[4:]), 1)[0])
assert abs(GAMMA_PHI_HS3D - 0.1926) < 1e-3

def dPA_3D_analytic(A, B, TK, T0, gamma_npt=0.0):
    if gamma_npt == 0.0:
        val = (A * (T0 - TK - TK * math.log(T0 / TK))
               + B * (0.5 * (T0 ** 2 - TK ** 2) - 2.0 * TK * (T0 - TK) + (TK ** 2) * math.log(T0 / TK))) / T0
        qval, _ = quad(lambda T: (A * (T - TK) + B * (T - TK) ** 2) / (T * T0), TK, T0, epsabs=1e-13, epsrel=1e-13)
        assert abs(val - qval) < 1e-12
        return val
    g = gamma_npt
    val, _ = quad(lambda T: (1.0 + g) * (T0 ** (-(1.0 + g))) * ((A * (T - TK) + B * (T - TK) ** 2) / T) * (T ** g),
                  TK, T0, epsabs=1e-13, epsrel=1e-13)
    return val

LN_BUDGET_100 = math.log(1.0e6 / 100.0)

MODELS_3D = [
    ("HS3D",  3.208, -37.33, 0.0251, 0.063, 22.72, 45.5, 0.0426, 1.0 / 37.6, 1.25, 3.4, GAMMA_PHI_HS3D),
    ("SSV3D", 1.495,  -1.92, 0.0386, 0.266,  3.15, 32.0, 0.1040, 0.0555,     1.02, 3.0, 0.0),
    ("SSP3D", 2.082,  -1.74, 0.2902, 0.961, 16.77, 42.4, 0.5560, 0.3700,     1.15, 3.0, 0.0),
]

for name, A, B, TK, To, C, m_tab, Tmct, T0_sw, rho, xi_pts, g_npt in MODELS_3D:
    Tg = To / (1.0 + math.sqrt(12.0 * math.log(10.0) / C))
    sc_fn = lambda T: (A * (T - TK) + B * (T - TK) ** 2) / T
    d_sw = dPA_3D_analytic(A, B, TK, T0_sw, g_npt)
    d_tg = dPA_3D_analytic(A, B, TK, Tg,    g_npt)
    d_md = dPA_3D_analytic(A, B, TK, Tmct,  g_npt)
    sc_sw = sc_fn(T0_sw)
    sc_md = sc_fn(Tmct)
    Nmax_sw = LN_BUDGET_100 / d_sw
    Nmax_am_sw = LN_BUDGET_100 / sc_sw
    Nmax_tg = LN_BUDGET_100 / d_tg
    Nmax_md = LN_BUDGET_100 / d_md
    Nmax_am_md = LN_BUDGET_100 / sc_md
    log10_Nind_sw_1000 = (math.log(100.0) + 1000.0 * d_sw) / math.log(10.0)
    log10_Nind_md_1000 = (math.log(100.0) + 1000.0 * d_md) / math.log(10.0)
    T0_star_1000    = brentq(lambda T: dPA_3D_analytic(A, B, TK, T, g_npt) - LN_BUDGET_100 / 1000.0, TK + 1e-8, Tmct)
    T0_star_FP_1000 = brentq(lambda T: 0.5 * dPA_3D_analytic(A, B, TK, T, g_npt) - LN_BUDGET_100 / 1000.0, TK + 1e-8, Tmct)
    assert Nmax_md < 40.0
    if name in ("SSV3D", "SSP3D"):
        assert Nmax_sw < 200.0
    else:
        assert Nmax_sw > 1000.0 and Nmax_am_sw < 60.0
    print(f"  {name:5s} (Tg={Tg:.4f}, TK={TK:.4f}, g_npt={g_npt:.4f}):")
    print(f"    Swap T0={T0_sw:.5f} (+{100*(T0_sw/TK-1):5.2f}%>TK): d_PA={d_sw:.5f} -> Nmax={Nmax_sw:6.1f} (vs AM s_c={sc_sw:.5f}, Nmax_AM={Nmax_am_sw:4.1f}, ratio={sc_sw/d_sw:5.2f}x), log10_Nind(N=1000)={log10_Nind_sw_1000:5.1f}")
    print(f"    Tg   Tg={Tg:.5f} (+{100*(Tg/TK-1):5.2f}%>TK): d_PA={d_tg:.5f} -> Nmax={Nmax_tg:6.1f}")
    print(f"    MD Tmct={Tmct:.5f} (+{100*(Tmct/TK-1):5.2f}%>TK): d_PA={d_md:.5f} -> Nmax={Nmax_md:6.1f} (vs AM Nmax_AM={Nmax_am_md:4.1f}), log10_Nind(N=1000)={log10_Nind_md_1000:5.1f}")
    print(f"    Target T0*(N=1000, M=100, Nind=1e6): {T0_star_1000:.5f} (+{100*(T0_star_1000/TK-1):.2f}%>TK) | 0.5x FP: {T0_star_FP_1000:.5f} (+{100*(T0_star_FP_1000/TK-1):.2f}%)")

Tg_hs = 0.063 / (1.0 + math.sqrt(12.0 * math.log(10.0) / 22.72))
sc_Tg_hs = (3.208 * (Tg_hs - 0.0251) - 37.33 * (Tg_hs - 0.0251) ** 2) / Tg_hs
TK_45 = 1.0 / 45.0
s_inf_45 = sc_Tg_hs / (1.0 - TK_45 / Tg_hs)
T0_hs = 1.0 / 37.6
d_hs_45, _ = quad(lambda T: (1.0 + GAMMA_PHI_HS3D) * (T0_hs ** (-(1.0 + GAMMA_PHI_HS3D))) * s_inf_45 * (1.0 - TK_45 / T) * (T ** GAMMA_PHI_HS3D), TK_45, T0_hs)
Nmax_hs_45 = LN_BUDGET_100 / d_hs_45
assert Nmax_hs_45 < 350.0
print(f"  HS3D ZK=45 sensitivity (1704.08257): d_PA^NPT={d_hs_45:.5f} -> Nmax(M=100)={Nmax_hs_45:.1f} (< 350)")

print("\n--- 4D. Molecular Ethylbenzene Bead-Scale Ceiling (s_c(Tg) = 0.82 k_B/bead) ---")
for lbl, T0_v in [("Beasley PVD 103.3 K", 103.3), ("Ramos PVD 105.0 K", 105.0), ("T_g 115.7 K", 115.7), ("T_mct ~ 1.2 Tg 138.8 K", 138.8)]:
    d_norm = ((T0_v - 101.0 - 101.0 * math.log(T0_v / 101.0)) / T0_v) / (1.0 - 101.0 / 115.7)
    sc_bead = 0.82 * ((1.0 - 101.0 / T0_v) / (1.0 - 101.0 / 115.7))
    d_bead = 0.82 * d_norm
    print(f"  {lbl:<24}: d_PA={d_bead:.5f} -> N_bead_max={LN_BUDGET_100/d_bead:7.1f} (vs AM s_c={sc_bead:.5f}, N_AM={LN_BUDGET_100/sc_bead:6.1f})")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
