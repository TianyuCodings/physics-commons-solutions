#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-000543 (PC-543)
(Revision 3 — Round 2 adversarial audit + Round 3 scientific strengthening for Issue #12619):
"Why measured and simulated hard-sphere crystal nucleation rates disagree"

Requirements satisfied:
  - Python 3 stdlib + numpy + scipy ONLY
  - ZERO network calls, ZERO external file dependencies (verified vector-PDF data
    embedded directly with full source/figure/calibration provenance)
  - Reproduces EVERY quantitative figure, sensitivity check, error-propagated
    statistical test, Monte Carlo EIV calibration, 8-fold LODO / 28-pair LTDO
    jackknife, c-free finite-time JMAK ceiling, and mathematical identity in
    SOLUTION.md and CHANGES.md, and asserts all key claims.

Data Provenance (all verified directly from opened primary XML/LaTeX/PDF sources):
  1. Kürten, Castagnède, Smallenburg & Royall (2026), Sci. Adv. 12(17), eaec8906
     [doi:10.1126/sciadv.aec8906; PMC13108528; arXiv:2503.17270v5]:
       - figBarriers.pdf Panel (a) & (b): 4%-polydisperse US bare barriers (n=1..406)
         for phi_4% in {0.520, 0.530, 0.540} (cal resid <= 3.0e-3 in n, 8.6e-4 in dG).
       - sFigIndividualBarriers.pdf: all 8 state points phi_4% in {0.490, 0.495, 0.500,
         0.505, 0.520, 0.530, 0.535, 0.540} binned (n_obs, dG_obs, err) for exp and
         sim_err, plus all 8 inset phi^counted distributions (cross-validated against
         figBarriers.pdf Panel a to max |dDG| = 0.0005 kBT).
       - figRatesRendered.pdf: 3 'This Work' stars + 8 experimental datasets
         (cal resid 7.7e-7 in phi, 2.5e-4 in log10(J sigma^5 / D_L)).
  2. Wöhler & Schilling (2022), Phys. Rev. Lett. 128, 238001 [arXiv:2205.06040]:
       - nucleation_comparison_0.pdf & nucleation_comparison_3.pdf: all 13 series
         (6 simulation, 7 experimental; cal resid <= 1.5e-9 in u, <= 4.4e-8 in log10 k;
         ThisWorkMono_2021 verified against Table I to max |dlogk| = 6.2e-4).
       - Appendix C Fig. 13 (polydisperse_particle_to_cluster_surface_attachement.pdf;
         vector-extracted mean curve, cal resid 8.9e-16 in u, 3.5e-17 in c) &
         Appendix D (JMAK derivation).
  3. Gispen & Dijkstra (2024), Phys. Rev. Lett. 132, 268201 [arXiv:2401.05855]:
       - 5-rates.pdf: 50-point Tolman-CNT freezing curve (cal resid 3.2e-6 in eta,
         3.4e-3 in log10(J sigma^5 / D_L)); beta*gamma*sigma^2 = 0.57*(1 + 0.92*sigma/r*),
         Tolman length delta_T = -0.46*sigma, kinetic prefactor J_0 = 50 D_L / sigma^5.
  4. de Jager, Castagnède, Smallenburg & Filion (2025) [arXiv:2512.20300]:
       - Table S1 CNT-like fits J*sigma^3*tau_D = a*exp[-b/(eta - eta_F)^2] +
         freezing packing fractions eta_F(0%-6%) extracted from ratescomp.pdf.
  5. Filion et al. (2010) [arXiv:1006.2925] Table I (beta|dmu|), Table II (MD rates),
     Table III (ACNT alpha), Sec. V (D_L/D_0 = (1 - eta/0.58)^2.6); de Jager & Filion
     (2022) [arXiv:2206.13351] Tables I, II, S1 & SI Eq. (S2); Royall et al. (2024)
     [arXiv:2305.02452]; Palberg (2014) [arXiv:1404.0583] Fig. 1 caption (experimental
     particle radii a: He495 495 nm, Franke 2014 410 nm, etc.).
"""
import itertools
import json
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit, minimize_scalar
from scipy.special import gamma, gammainc
from scipy.stats import binom, chi2, linregress

# Embedded verified vector-PDF datasets (exact provenance in module docstring)
DATA = json.loads(r"""{"ws2022_nuc0":{"cal_u":1.415675576765807e-09,"cal_logk":3.6711234940867143e-08,"series":{"Sim_AuerMono_2001":[[0.51481,-18.003099],[0.681685,-12.387027],[0.803504,-7.933826]],"Sim_AuerPoly5_2001":[[0.678191,-21.390781],[0.734929,-17.254701],[0.818262,-13.37208],[0.899823,-10.994652],[1.057624,-7.484002]],"Sim_FilionMono_2010":[[0.737155,-8.256809],[0.7997,-6.420233],[0.86459,-5.268483],[0.928699,-4.365759],[1.053789,-3.525292],[1.238296,-2.607004]],"Sim_SchillingMono_2011":[[0.823355,-6.911909],[0.856544,-6.504266],[0.88886,-6.147578]],"Exp_Schaetzl_1993":[[0.49338,-7.721246],[0.56765,-7.388985],[0.93901,-3.86913],[0.99843,-3.6543],[1.20988,-2.06956],[1.26755,-1.736719]],"Exp_Harland_1995":[[0.77836,-8.443698],[0.92904,-7.361511],[1.15065,-5.089731],[1.25313,-4.435729],[1.33187,-4.117286],[1.41169,-4.106053],[1.4872,-4.088842],[1.58824,-4.141663],[1.68627,-4.235326]],"Exp_He215_1996":[[0.50848,-10.779892],[0.55784,-10.177178],[0.65335,-9.840132],[0.69844,-7.992821],[0.7646,-7.376751],[0.80195,-7.651046],[0.81716,-7.111633],[0.90867,-5.805948],[0.92468,-5.28679],[0.93642,-5.366532],[0.98417,-4.856985]],"Exp_He495_1996":[[0.44907,-7.999277],[0.54867,-7.651046],[0.58558,-7.418316],[0.64388,-6.4728],[0.92012,-4.022276],[0.9793,-3.394336],[1.23709,-1.947434],[1.2573,-1.715081],[1.3156,-2.090979]],"Exp_Sinn_2001":[[0.4819,-9.289601],[0.49198,-8.130768],[0.59351,-7.585027],[0.59351,-7.547702],[0.65861,-5.844664],[0.68186,-6.380211],[0.78338,-5.010254],[0.84461,-3.923845],[0.85546,-3.934296],[0.98024,-3.445713],[1.03449,-3.113509],[1.18639,-2.714443],[1.24994,-2.689661],[1.37859,-2.298288],[1.48632,-2.236572]],"Exp_Schoepe_2006":[[0.31429,-9.427903],[0.62,-8.279841],[0.78286,-7.635136],[0.96,-6.922027],[1.12745,-5.736759],[1.31373,-4.973331],[1.52941,-3.837635],[1.56863,-2.531407]],"Exp_Franke_2014":[[0.40227,-9.503993],[0.47955,-8.590631],[0.58614,-7.967247],[0.72841,-6.835647],[0.82318,-6.181554],[0.93159,-5.51808],[1.0949,-4.540105],[1.15686,-4.312768],[1.22745,-4.343582],[1.33059,-4.299585],[1.42549,-4.527731],[1.48255,-4.318759],[1.5449,-3.864337],[1.6151,-4.241593]],"ThisWorkMono_2021":[[0.72549,-9.114075],[0.745098,-8.608442],[0.764706,-8.065977],[0.784314,-7.555682]],"ThisWorkPoly5_2021":[[1.0,-8.410216],[1.0625,-7.226465],[1.083333,-6.890301],[1.104167,-6.706461]]}},"ws2022_nuc3":{"cal_u":1.4913141832550991e-09,"cal_logk":4.376851592269304e-08,"series":{"Sim_AuerMono_2001":[[0.51481,-6.938933],[0.681685,-5.674104],[0.803504,-4.627811]],"Sim_AuerPoly5_2001":[[0.678191,-7.988098],[0.734929,-6.97608],[0.818262,-6.034194],[0.899823,-5.463413],[1.057624,-4.634065]],"Sim_FilionMono_2010":[[0.737155,-4.674659],[0.7997,-4.244821],[0.86459,-3.963887],[0.928699,-3.682238],[1.053789,-3.266119],[1.238296,-2.547919]],"Sim_SchillingMono_2011":[[0.823355,-4.379102],[0.856544,-4.28902],[0.88886,-4.21063]],"Exp_Schaetzl_1993":[[0.49338,-7.721246],[0.56765,-7.388985],[0.93901,-3.86913],[0.99843,-3.6543],[1.20988,-2.06956],[1.26755,-1.736719]],"Exp_Harland_1995":[[0.77836,-8.443697],[0.92904,-7.361511],[1.15065,-5.089731],[1.25313,-4.435729],[1.33187,-4.117286],[1.41169,-4.106053],[1.4872,-4.088842],[1.58824,-4.141663],[1.68627,-4.235326]],"Exp_He215_1996":[[0.50848,-10.779892],[0.55784,-10.177178],[0.65335,-9.840132],[0.69844,-7.992821],[0.7646,-7.376751],[0.80195,-7.651046],[0.81716,-7.111633],[0.90867,-5.805948],[0.92468,-5.28679],[0.93642,-5.366532],[0.98417,-4.856985]],"Exp_He495_1996":[[0.44907,-7.999277],[0.54867,-7.651046],[0.58558,-7.418316],[0.64388,-6.4728],[0.92012,-4.022276],[0.9793,-3.394336],[1.23709,-1.947434],[1.2573,-1.715081],[1.3156,-2.090979]],"Exp_Sinn_2001":[[0.4819,-9.289601],[0.49198,-8.130768],[0.59351,-7.585027],[0.59351,-7.547702],[0.65861,-5.844664],[0.68186,-6.380211],[0.78338,-5.010254],[0.84461,-3.923845],[0.85546,-3.934296],[0.98024,-3.445713],[1.03449,-3.113509],[1.18639,-2.714443],[1.24994,-2.689661],[1.37859,-2.298288],[1.48632,-2.236572]],"Exp_Schoepe_2006":[[0.31429,-9.427903],[0.62,-8.279841],[0.78286,-7.635136],[0.96,-6.922027],[1.12745,-5.736759],[1.31373,-4.973331],[1.52941,-3.837635],[1.56863,-2.531407]],"Exp_Franke_2014":[[0.40227,-9.503993],[0.47955,-8.590631],[0.58614,-7.967247],[0.72841,-6.835647],[0.82318,-6.181554],[0.93159,-5.51808],[1.0949,-4.540105],[1.15686,-4.312768],[1.22745,-4.343582],[1.33059,-4.299585],[1.42549,-4.527731],[1.48255,-4.318759],[1.5449,-3.864337],[1.6151,-4.241593]],"ThisWorkMono_2021":[[0.72549,-4.882811],[0.745098,-4.766818],[0.764706,-4.641293],[0.784314,-4.523466]],"ThisWorkPoly5_2021":[[1.0,-4.852292],[1.0625,-4.570633],[1.083333,-4.49163],[1.104167,-4.451284]]}},"kurten2026_us_barriers":{"0.540":{"n":[0.996,2.005,3.001,4.997,6.006,7.003,8.002,8.998,9.998,11.004,12.003,13.0,13.999,17.001,17.997,18.997,25.003,26.0,33.005,34.002,35.001,35.998,44.997,46.005,52.999,53.998,55.004,56.003,57.0,58.996,65.002,65.999,69.003,73.004,74.001,78.002,83.002,83.999,84.998,86.004,92.001,96.999,102.996,104.004,105.001,106.0,106.997,109.002,113.003,114.0,114.999,115.996,123.001,124.997,127.002,131.001,132.999,135.002,137.997,140.002,150.0,153.002,154.001,154.998,155.997,158.0,163.0,163.997,164.996,167.001,175.003,176.0,180.001,183.003,184.002,184.999,185.998,193.001,195.996,202.999,221.996,223.004,224.001,242.998,255.001,255.998,259.002,263.004,264.0,264.999,267.005,269.001,272.999,277.999,282.001,282.997,283.996,292.995,294.004,308.001,309.996,316.003,320.004,322.996,323.996,325.002,326.998,330.002,340.0,349.996,353.0,354.996,365.003,366.0,374.002,383.001,384.0,387.002,392.999,397.997,400.002,405.002],"dG":[5.9325,7.1157,7.9726,8.9222,9.5722,9.9612,9.9852,10.4875,10.7823,10.7184,11.1286,11.3732,11.3327,12.0761,12.1084,12.0494,13.4965,13.8318,15.0769,15.461,15.6437,16.0945,17.3183,17.3691,18.2926,18.2095,18.3222,18.2528,18.3036,18.5744,19.1625,19.168,19.5034,19.9411,20.185,20.655,21.0549,21.3201,21.3469,21.6424,22.1282,22.5762,22.9816,22.9658,23.0572,23.0304,23.1376,23.2235,23.4674,23.3925,23.4489,23.3575,23.8756,23.8543,23.8811,24.0714,24.1896,24.3456,24.5036,24.5497,25.1262,25.199,25.357,25.3735,25.478,25.4807,25.5481,25.6017,25.5721,25.6257,25.6285,25.5481,25.5288,25.5075,25.4271,25.4354,25.3089,25.2526,25.0753,25.0059,24.7077,24.6569,24.74,24.1147,23.3657,23.1617,23.0139,22.7858,22.6353,22.614,22.3804,22.2869,22.0932,21.72,21.4411,21.3497,21.4033,20.8185,20.8584,19.8868,19.761,19.2134,18.8856,18.698,18.4672,18.3998,18.1662,17.9628,17.0984,16.3412,16.0382,15.9042,14.9724,14.7553,13.8586,12.8519,12.8334,12.5434,11.9662,11.3973,11.2117,10.6888]},"0.530":{"n":[0.996,2.005,6.006,7.003,8.998,9.998,11.004,13.0,13.999,17.001,17.997,24.004,25.003,26.0,26.999,33.005,34.002,35.998,37.004,44.0,46.005,48.001,52.999,53.998,56.003,57.0,61.998,64.003,65.002,65.999,68.004,70.999,73.004,75.0,77.005,79.001,83.002,83.999,86.004,87.001,90.005,92.001,92.998,93.997,106.0,106.997,108.003,109.002,113.003,114.0,114.999,119.0,123.001,124.997,136.998,143.004,144.003,145.0,145.999,148.004,155.997,157.003,158.0,161.004,163.0,163.997,164.996,166.002,167.998,171.999,174.004,177.996,189.0,192.004,194.0,197.002,198.001,198.998,201.003,203.996,205.004,206.001,207.997,211.998,214.003,217.995,220.999,227.003,228.999,233.0,237.001,243.997,254.002,255.998,256.997,259.002,267.005,269.001,276.004,278.996,286.002,287.998,290.003,296.996,303.999,305.995,314.997,316.003,317.999,320.004,322.996,323.996,326.001,326.998,329.003,332.995,334.003,335.0,336.996,340.0,340.997,344.001,347.003,348.999,353.0,366.0,366.999,369.002,376.995,379.0,384.0,387.002,402.997,405.002,405.999],"dG":[6.1579,7.3789,10.2133,10.4387,11.3787,11.5237,11.7539,12.463,12.4733,13.4855,13.4078,15.182,15.5228,15.7269,16.1749,17.6323,18.1394,18.6122,19.0334,20.5148,20.789,21.1188,22.1419,22.201,22.5762,22.4663,23.4571,23.7766,23.9752,24.2755,24.4555,25.0032,25.333,25.8916,26.3286,26.675,27.2789,27.6012,27.9042,28.2506,28.6477,29.0669,29.0799,29.3699,31.1118,31.0905,31.2918,31.3536,31.9844,31.9975,32.2126,32.5692,33.0337,33.246,34.8024,35.4469,35.6833,35.809,35.8523,36.1904,37.0355,37.2266,37.2692,37.5777,37.7632,37.7392,37.935,37.9377,38.1899,38.5177,38.6867,38.8448,39.5937,39.7573,39.8679,40.0232,40.1441,40.1654,40.364,40.5626,40.7131,40.7076,40.8608,41.113,41.282,41.6441,41.8111,42.3505,42.4041,42.646,42.9167,43.1984,43.6196,43.7007,43.5928,43.698,43.9714,44.001,44.2264,44.3288,44.5892,44.7149,44.7582,45.0612,45.209,45.3863,45.6089,45.6893,45.703,45.7456,45.7917,45.7834,45.947,45.848,45.9442,46.017,46.0892,46.0569,46.0837,46.1352,46.1187,46.2479,46.3256,46.3173,46.3956,46.4864,46.4115,46.4541,46.4568,46.5131,46.5399,46.6636,46.6128,46.5509,46.5214]},"0.520":{"n":[0.996,2.005,3.001,4.997,6.006,7.003,8.002,9.998,13.0,13.999,17.001,17.997,21.998,22.998,25.003,26.0,26.999,29.004,33.005,34.002,35.998,37.004,43.001,44.0,44.997,46.005,49.997,52.002,52.999,53.998,56.003,57.0,61.001,64.003,65.999,68.004,73.004,75.0,75.997,77.005,79.001,79.998,80.997,82.003,83.002,83.999,86.004,87.001,91.002,92.001,92.998,95.003,100.003,101.999,102.996,104.004,105.001,106.997,114.999,117.004,121.005,122.002,123.001,123.998,126.003,127.002,139.003,140.002,140.999,143.004,144.003,152.005,153.002,154.001,159.996,167.998,171.999,175.003,176.0,179.002,181.997,183.003,184.002,185.998,186.995,193.001,194.0,195.996,197.002,202.999,203.996,205.004,206.001,210.002,211.001,214.003,215.002,215.999,217.995,223.004,225.0,225.997,227.003,233.999,234.996,254.002,255.001,255.998,256.997,258.003,261.995,263.004,264.0,265.996,267.005,268.001,269.997,270.996,273.998,276.004,277.0,283.996,285.002,286.998,298.002,300.998,312.002,313.001,314.997,316.003,317.999,326.001,326.998,329.003,331.998,332.995,339.001,342.003,343.002,344.001,347.003,348.0,348.999,352.001,353.0,353.997,356.002,357.001,357.998,360.003,362.998,364.004,365.003,366.0,366.999,373.003,374.002,375.998,379.0,380.996,383.001,384.997,385.996,387.002,388.998,389.997,392.0,395.004,398.996,401.001,401.998,405.999],"dG":[6.3565,7.6235,8.3643,10.4202,10.8524,11.0963,12.0734,12.8437,14.1568,14.2935,15.3668,15.4692,16.9802,17.2887,18.0941,18.4431,18.9124,19.5302,20.7862,21.4253,22.0341,22.5577,24.2432,24.4232,24.7482,24.9063,26.1328,26.6324,26.9787,26.9594,27.628,27.5394,28.6745,29.464,30.0275,30.4219,31.6622,32.3094,32.508,32.8942,33.3236,33.5009,33.8259,34.0108,34.3166,34.744,35.1301,35.5678,36.4618,36.7511,36.8802,37.4354,38.4503,38.9389,39.1615,39.2797,39.6473,39.905,41.392,41.6228,42.479,42.6212,42.8844,42.9353,43.3998,43.4939,45.9792,46.1002,46.3366,46.6238,46.999,48.7147,48.8219,49.2672,50.3089,51.8817,52.542,53.0114,53.0897,53.6181,54.1149,54.2681,54.2977,54.6625,54.6996,55.6286,55.6795,55.9214,55.9963,56.9143,56.9706,57.2042,57.2716,57.8859,57.9505,58.4658,58.6266,58.6884,59.0725,59.7136,60.1458,60.1891,60.42,61.3566,61.6005,64.0007,64.0598,64.1937,64.1992,64.4054,64.8809,65.0259,65.0444,65.4065,65.3502,65.4526,65.8016,65.8765,66.3087,66.5822,66.5582,67.4817,67.5408,67.8465,69.2077,69.5513,70.751,70.9146,71.0218,71.1565,71.2822,72.1817,72.0635,72.3266,72.5788,72.7451,73.2474,73.5422,73.6205,73.8294,74.0926,74.1627,74.3289,74.5681,74.6698,74.8628,74.9652,75.1446,75.1961,75.4187,75.6819,75.8186,75.864,76.0117,76.0035,76.5972,76.6185,76.9112,77.0905,77.2761,77.4561,77.7296,77.7433,77.9446,78.0731,78.2236,78.339,78.5562,78.8867,79.1011,79.1306,79.6357]}},"kurten2026_sfig":{"0.490":{"cal_n":4.440892098500626e-15,"cal_dG":0.0001557549079400644,"sim":{"n":[1.0004,2.0,3.0006,4.0002,5.0,6.0004,8.5004],"dG":[7.6159,9.3556,10.6776,11.7016,12.9041,13.8135,16.1014],"err":[0.0122,0.0293,0.0568,0.0947,0.1732,0.2739,0.4335]},"exp":{"n":[1.0004,2.0,3.5004,5.5006,8.0006],"dG":[7.5374,9.2182,10.6541,13.0662,15.1379],"err":[0.0325,0.0753,0.1095,0.3696,0.8814]},"inset_phi_counted":{"sim":{"mean":0.479233,"std":0.002708,"var":7.331135662357946e-06,"npts":30},"exp":{"mean":0.479345,"std":0.004002,"var":1.6019584302236756e-05,"npts":29}}},"0.495":{"cal_n":2.1316282072803006e-14,"cal_dG":0.00015575490793295899,"sim":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,8.5004],"dG":[7.4632,9.2372,10.4538,11.5201,12.495,13.238,15.2978],"err":[0.0113,0.0274,0.0502,0.0857,0.1396,0.2027,0.2848]},"exp":{"n":[1.0004,2.0002,3.0006,4.0002,6.0004],"dG":[7.4532,9.1063,10.1268,10.7263,13.5525],"err":[0.0442,0.1009,0.1682,0.2275,0.5492]},"inset_phi_counted":{"sim":{"mean":0.48534,"std":0.00262,"var":6.863363957027436e-06,"npts":30},"exp":{"mean":0.485274,"std":0.003531,"var":1.246807249602398e-05,"npts":26}}},"0.500":{"cal_n":3.552713678800501e-15,"cal_dG":0.0001557549079365117,"sim":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,7.0002,10.5006],"dG":[7.4014,9.1245,10.3779,11.3069,12.4301,13.0958,13.8849,16.0631],"err":[0.0111,0.0263,0.0491,0.078,0.137,0.1912,0.2848,0.3467]},"exp":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,8.5004],"dG":[7.3865,9.0496,10.1895,11.0301,12.1815,13.7036,13.0864],"err":[0.0357,0.0821,0.1455,0.2217,0.3976,0.8814,0.3112]},"inset_phi_counted":{"sim":{"mean":0.485713,"std":0.002759,"var":7.611844221657148e-06,"npts":30},"exp":{"mean":0.485778,"std":0.002898,"var":8.397598702128282e-06,"npts":30}}},"0.505":{"cal_n":2.1316282072803006e-14,"cal_dG":0.0001557549079365117,"sim":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,9.5],"dG":[7.301,8.9706,10.0602,11.1757,11.8117,12.6559,14.8254],"err":[0.0103,0.0239,0.041,0.0716,0.0984,0.1501,0.1815]},"exp":{"n":[1.0004,2.0002,3.0006,4.0002,5.5006,8.5004],"dG":[7.2292,8.7919,9.7537,10.6377,11.7149,13.4266],"err":[0.031,0.0676,0.1095,0.1706,0.2068,0.3467]},"inset_phi_counted":{"sim":{"mean":0.493853,"std":0.002718,"var":7.386175380289335e-06,"npts":30},"exp":{"mean":0.493819,"std":0.003966,"var":1.5730601829629352e-05,"npts":29}}},"0.520":{"cal_n":2.1316282072803006e-14,"cal_dG":0.00014773281258584348,"sim":{"n":[1.0004,2.0,3.0006,4.0002,5.0,6.0004,8.0006,11.0004,14.0002],"dG":[6.9794,8.5193,9.4892,10.3101,11.1274,11.7786,13.0005,14.5468,15.8162],"err":[0.0089,0.0193,0.0314,0.0473,0.071,0.0985,0.1047,0.2275,0.4334]},"exp":{"n":[1.0004,2.0,3.0006,4.0002,5.5006,9.0002],"dG":[6.9367,8.3555,9.4002,10.3198,11.0808,12.8219],"err":[0.0334,0.0678,0.1144,0.1815,0.1879,0.2847]},"inset_phi_counted":{"sim":{"mean":0.506591,"std":0.002767,"var":7.653616587517266e-06,"npts":30},"exp":{"mean":0.506597,"std":0.002285,"var":5.219026890861816e-06,"npts":27}}},"0.530":{"cal_n":7.105427357601002e-14,"cal_dG":0.0003046267747848219,"sim":{"n":[1.0004,2.0002,3.0006,4.0004,5.0,6.0004,7.0002,8.0006,9.0004,10.0,11.0004,12.5,18.0006],"dG":[6.7264,8.1228,9.0399,9.8513,10.4993,11.1451,11.7984,12.2247,12.8182,13.3377,13.8208,14.3256,16.553],"err":[0.0077,0.0152,0.024,0.0359,0.05,0.069,0.0958,0.1182,0.1597,0.2073,0.2642,0.2403,0.3465]},"exp":{"n":[1.0004,2.0002,3.0006,4.0004,5.0,6.0004,7.5,10.5006,17.0002],"dG":[6.652,7.9424,8.8074,9.4626,10.2329,10.9157,11.3817,12.4889,14.4008],"err":[0.0246,0.0468,0.072,0.1,0.1469,0.207,0.1849,0.2272,0.3977]},"inset_phi_counted":{"sim":{"mean":0.521459,"std":0.002576,"var":6.634700982731925e-06,"npts":30},"exp":{"mean":0.521473,"std":0.001858,"var":3.450704475396128e-06,"npts":29}}},"0.535":{"cal_n":1.4210854715202004e-14,"cal_dG":0.00015575490792230084,"sim":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,7.0002,8.0006,9.0002,10.0,11.0004,12.0002,14.0002,21.5002],"dG":[6.6182,7.9504,8.8576,9.5211,10.2178,10.6246,11.3224,11.8038,12.2313,13.0935,13.2866,13.8413,14.7392,16.7898],"err":[0.0074,0.0145,0.0226,0.0314,0.0445,0.0544,0.0774,0.0985,0.1219,0.1879,0.2071,0.2739,0.2475,0.3467]},"exp":{"n":[1.0004,2.0002,3.0006,4.0002,5.0,6.0004,8.0006,10.5006,14.0002,21.0004],"dG":[6.5109,7.772,8.6983,9.3454,9.7323,10.2351,11.2946,12.2795,13.1957,14.9145],"err":[0.0139,0.0259,0.0413,0.0571,0.0693,0.0893,0.0875,0.1759,0.1759,0.3112]},"inset_phi_counted":{"sim":{"mean":0.526558,"std":0.002615,"var":6.837217324121337e-06,"npts":30},"exp":{"mean":0.52653,"std":0.001998,"var":3.991957316512745e-06,"npts":29}}},"0.540":{"cal_n":4.263256414560601e-14,"cal_dG":0.00015575490789387914,"sim":{"n":[1.0006,2.0002,3.0006,4.0004,5.0,6.0006,7.0002,8.0006,9.0004,10.0,11.0006,12.0002,14.0004,18.5006,30.5009],"dG":[6.5254,7.7983,8.591,9.2622,9.9361,10.4827,10.9613,11.4528,11.9345,12.1985,12.579,12.9899,13.789,15.033,16.9798],"err":[0.007,0.0132,0.0197,0.0276,0.0387,0.0509,0.0646,0.0827,0.1052,0.1201,0.1455,0.1787,0.1537,0.2027,0.3112]},"exp":{"n":[1.0006,2.0002,3.0006,4.0004,5.0,6.0006,7.0002,9.0004,12.0002,17.0002,27.5],"dG":[6.4469,7.7269,8.4129,8.9608,9.7101,10.1167,10.7149,11.5142,12.3065,13.2704,15.3145],"err":[0.0137,0.0259,0.0366,0.0483,0.0701,0.0859,0.1159,0.0998,0.1484,0.1574,0.3114]},"inset_phi_counted":{"sim":{"mean":0.528424,"std":0.002778,"var":7.719862466599896e-06,"npts":29},"exp":{"mean":0.528374,"std":0.002544,"var":6.471869408343269e-06,"npts":28}}}},"kurten2026_cal":{"figBarriers_a_n":6.217248937900877e-15,"figBarriers_a_dG":1.4210854715202004e-14,"figBarriers_b_n":0.002965452304806604,"figBarriers_b_dG":0.0008638195599104392,"cross_val_max_dG":0.0004838963252167261},"kurten2026_figRates":{"cal_phi":7.68049154720174e-07,"cal_logJ_DL":0.00025195573417491346,"this_work_stars":[[0.5189,-21.2573],[0.5287,-10.8663],[0.5356,-6.7446]],"exp_series":{"Exp_Schaetzel_1993":[[0.51888,-7.0274],[0.52284,-6.6803],[0.54168,-3.1678],[0.54474,-2.9854],[0.55554,-1.339],[0.55872,-1.0285]],"Exp_He_large_1996":[[0.51678,-7.2104],[0.52182,-6.8632],[0.5238,-6.6624],[0.52686,-5.6922],[0.54072,-3.2595],[0.54384,-2.6186],[0.5571,-1.2292],[0.558,-0.9919],[0.561,-1.3585]],"Exp_Sinn_2001":[[0.51846,-8.5657],[0.51888,-7.3935],[0.52428,-6.8638],[0.5274,-5.1432],[0.52872,-5.6557],[0.53382,-4.3016],[0.53694,-3.1118],[0.53742,-3.1849],[0.54402,-2.7468],[0.5466,-2.3996],[0.55446,-2.0347],[0.5577,-1.9437],[0.56424,-1.5787],[0.56964,-1.5251]],"Exp_Harland_1995":[[0.52974,-7.7438],[0.53664,-6.6832],[0.54756,-4.3778],[0.55284,-3.7378],[0.55686,-3.4088],[0.56082,-3.41],[0.56472,-3.4106],[0.5697,-3.4484],[0.57474,-3.5222]],"Exp_He_small_1996":[[0.52236,-10.0502],[0.52506,-9.4278],[0.53046,-9.1362],[0.5331,-7.2866],[0.5388,-6.9034],[0.53976,-6.3908],[0.5448,-5.1278],[0.54558,-4.5237],[0.54636,-4.6158]],"Exp_Iacopini_2009":[[0.53496,-6.2798],[0.53988,-5.6947],[0.54102,-5.6404],[0.54678,-4.9453],[0.54984,-4.5066],[0.55098,-4.4883],[0.55476,-3.8481],[0.55878,-3.2995],[0.55974,-3.0799],[0.56286,-3.2269],[0.56778,-3.0451],[0.56988,-2.9901]],"Exp_Taffs_confocal_2013":[[0.54894,-4.2313],[0.5589,-3.0067],[0.57006,-2.7704],[0.57996,-2.5526],[0.58392,-2.7369]],"Exp_Franke_2014":[[0.52572,-8.7323],[0.52878,-7.8352],[0.53334,-7.1769],[0.53988,-6.098],[0.54408,-5.5311],[0.5487,-4.7257],[0.55668,-3.8298],[0.55974,-3.5925],[0.5634,-3.6303],[0.56874,-3.6309],[0.5733,-3.815],[0.5766,-3.6142],[0.57978,-3.1938],[0.58326,-3.4873]]}},"gd2024_freezing":{"cal_eta":3.1550717191075606e-06,"cal_logJ_DL":0.003386591443771181,"eta":[0.509999,0.510718,0.511429,0.512147,0.512858,0.513569,0.514287,0.514998,0.515717,0.516427,0.517146,0.517857,0.518575,0.519286,0.519997,0.520715,0.521426,0.522145,0.522856,0.523574,0.524285,0.524996,0.525714,0.526425,0.527144,0.527854,0.528573,0.529284,0.530002,0.530713,0.531424,0.532142,0.532853,0.533572,0.534283,0.535001,0.535712,0.536431,0.537141,0.537852,0.538571,0.539281,0.54,0.54071,0.541429,0.54214,0.542851,0.543569,0.54428,0.544999],"logJ_DL":[-45.88166,-42.74453,-39.84748,-37.19052,-34.74764,-32.5019,-30.44485,-28.55078,-26.81062,-25.2165,-23.75089,-22.39656,-21.16227,-20.01385,-18.96794,-17.99943,-17.09957,-16.26804,-15.49668,-14.78519,-14.11664,-13.4995,-12.91682,-12.37678,-11.86244,-11.38258,-10.93688,-10.50811,-10.10535,-9.71952,-9.35969,-9.02527,-8.69961,-8.39119,-8.0997,-7.82545,-7.56813,-7.32834,-7.09672,-6.87387,-6.67673,-6.47958,-6.29967,-6.12822,-5.95677,-5.80256,-5.64835,-5.50261,-5.3484,-5.20265]},"dj2025_table_s1":{"0":{"ln_a":5.9,"ln_a_err":0.17,"b":0.0419,"b_err":0.0003,"eta_F":0.49176},"1":{"ln_a":5.46,"ln_a_err":0.17,"b":0.0415,"b_err":0.0003,"eta_F":0.49206},"2":{"ln_a":6.25,"ln_a_err":0.26,"b":0.044,"b_err":0.0005,"eta_F":0.49374},"3":{"ln_a":6.47,"ln_a_err":0.36,"b":0.0458,"b_err":0.0008,"eta_F":0.49652},"4":{"ln_a":6.36,"ln_a_err":0.66,"b":0.048,"b_err":0.0014,"eta_F":0.50032},"5":{"ln_a":7.46,"ln_a_err":0.54,"b":0.054,"b_err":0.0012,"eta_F":0.50498},"6":{"ln_a":8.05,"ln_a_err":1.78,"b":0.0611,"b_err":0.0044,"eta_F":0.51041}}}""")

LN10 = math.log(10.0)
ETA_CP = math.pi / (3.0 * math.sqrt(2.0))
ETA_F0_HS = DATA["dj2025_table_s1"]["0"]["eta_F"]  # 0.49176


# ==============================================================================
# HELPER FUNCTIONS: THERMODYNAMIC EOS, SIMULATION MODELS & DIFFUSION TIMESCALES
# ==============================================================================
def _P_fluid_cs(eta):
    """Carnahan-Starling fluid pressure beta*P*sigma^3."""
    Z = (1.0 + eta + eta ** 2 - eta ** 3) / ((1.0 - eta) ** 3)
    return (6.0 / math.pi) * eta * Z


def _P_solid_speedy(eta):
    """Speedy (1998) FCC hard-sphere crystal pressure beta*P*sigma^3."""
    y = eta / ETA_CP
    Z = 3.0 / (1.0 - y) - 0.5921 * (y - 0.7072) / (y - 0.601)
    return (6.0 / math.pi) * eta * Z


_P_COEX = _P_fluid_cs(ETA_F0_HS)


def beta_dmu_hs(eta):
    """Thermodynamic driving force beta|dmu(eta)| via exact Gibbs-Duhem integration
    of Carnahan-Starling (fluid) and Speedy (1998, FCC crystal) equations of state
    from coexistence eta_F = 0.49176 (agrees with Filion et al. 2010 Table I to <=0.014 kBT)."""
    if eta <= ETA_F0_HS:
        return 0.0
    Pf = _P_fluid_cs(eta)

    def integrand(P):
        ef = brentq(lambda e: _P_fluid_cs(e) - P, 0.48, 0.60)
        es = brentq(lambda e: _P_solid_speedy(e) - P, 0.52, 0.65)
        return (math.pi / 6.0) * (1.0 / ef - 1.0 / es)

    val, _ = quad(integrand, _P_COEX, Pf, epsrel=1e-9)
    return float(val)


def log10_J_dj25(eta, poly_str="0"):
    """de Jager et al. (2025, arXiv:2512.20300) Eq. (4) & Table S1:
    log10(J * sigma^3 * tau_D) where tau_D = tau_L = sigma^2 / (6 D_L)."""
    p = DATA["dj2025_table_s1"][poly_str]
    return (p["ln_a"] - p["b"] / (eta - p["eta_F"]) ** 2) / LN10


def inv_eta_dj25(log10_J_tauL, poly_str="0"):
    """Exact inverse of de Jager et al. (2025) Eq. (4): eta_sim(log10(J*sigma^3*tau_L))."""
    p = DATA["dj2025_table_s1"][poly_str]
    ln_J = LN10 * log10_J_tauL
    assert ln_J < p["ln_a"], f"log10_J={log10_J_tauL} exceeds prefactor ln(a)/ln10"
    return p["eta_F"] + math.sqrt(p["b"] / (p["ln_a"] - ln_J))


def log10_J_gd24_tauL(eta):
    """Gispen & Dijkstra (2024, arXiv:2401.05855, 5-rates.pdf) freezing curve,
    converted from J*sigma^5/D_L to J*sigma^3*tau_L via tau_L = sigma^2/(6 D_L)."""
    et = np.array(DATA["gd2024_freezing"]["eta"])
    lg = np.array(DATA["gd2024_freezing"]["logJ_DL"]) - math.log10(6.0)
    return float(np.interp(eta, et, lg))


def inv_eta_gd24_tauL(log10_J_tauL):
    """Inverse of GD2024 freezing curve (monotone increasing on eta in [0.510, 0.545])."""
    et = np.array(DATA["gd2024_freezing"]["eta"])
    lg = np.array(DATA["gd2024_freezing"]["logJ_DL"]) - math.log10(6.0)
    return float(np.interp(log10_J_tauL, lg, et))


def log10_J_dj25_eff(eta_eff, poly_str="5"):
    """de Jager et al. (2025) polydisperse rate evaluated at effective monodisperse
    packing fraction eta_eff = (eta_F^0 / eta_F(s)) * eta."""
    p0 = DATA["dj2025_table_s1"]["0"]
    ps = DATA["dj2025_table_s1"][poly_str]
    eta_raw = eta_eff * (ps["eta_F"] / p0["eta_F"])
    return log10_J_dj25(eta_raw, poly_str)


def tau_L_physical(phi, sigma_m, eta_sol=1.5e-3, T=298.15, delta_DL=2.6):
    """Physical long-time self-diffusion time tau_L = sigma^2 / (6 D_L),
    using D_0 = kT/(3 pi eta_sol sigma) and D_L/D_0 = (1 - phi/0.58)^delta_DL
    (Harland & van Megen / Filion et al. 2010 arXiv:1006.2925 Sec. V)."""
    kB = 1.380649e-23
    D0 = kB * T / (3.0 * math.pi * eta_sol * sigma_m)
    DL = D0 * (1.0 - phi / 0.58) ** delta_DL
    return sigma_m ** 2 / (6.0 * DL)


# ==============================================================================
# SECTION 0: MATHEMATICAL IDENTITIES (THEOREMS 1 & 2 NUMERICAL PROOFS)
# ==============================================================================
def verify_exact_identities():
    print("=" * 78)
    print("SECTION 0: VERIFICATION OF MATHEMATICAL IDENTITIES (THEOREMS 1 & 2)")
    print("=" * 78)

    # --- Theorem 1: Parametric CNT-Family Envelope-Theorem & Finite-Amplitude Leverage ---
    rho_s = 1.08
    delta_T = -0.46  # Gispen & Dijkstra (2024) freezing Tolman length (-0.46 sigma)
    tau = -2.0 * delta_T * (4.0 * math.pi * rho_s / 3.0) ** (1.0 / 3.0)
    c0, alpha0, dmu = -6.922, 1.9517, 0.1846

    def dG_tol(n, a0, dm, t_val):
        return c0 + a0 * (n ** (2.0 / 3.0) + t_val * n ** (1.0 / 3.0)) - dm * n

    def peak_tol(a0, dm, t_val):
        if abs(t_val) < 1e-12:
            x = 1.5 * dm / a0
        else:
            A = (1.0 / 3.0) * a0 * t_val
            B = (2.0 / 3.0) * a0
            x = (-B + math.sqrt(B ** 2 + 4.0 * A * dm)) / (2.0 * A)
        n_star = x ** (-3.0)
        return n_star, dG_tol(n_star, a0, dm, t_val)

    n_star, _ = peak_tol(alpha0, dmu, tau)
    eps = 1e-7
    _, dG_dp = peak_tol(alpha0, dmu + eps, tau)
    _, dG_dm = peak_tol(alpha0, dmu - eps, tau)
    ddGstar_ddmu_num = (dG_dp - dG_dm) / (2.0 * eps)
    err_env_mu = abs(ddGstar_ddmu_num - (-n_star)) / n_star

    _, dG_ap = peak_tol(alpha0 + eps, dmu, tau)
    _, dG_am = peak_tol(alpha0 - eps, dmu, tau)
    ddGstar_da0_num = (dG_ap - dG_am) / (2.0 * eps)
    ddGstar_da0_exact = n_star ** (2.0 / 3.0) + tau * n_star ** (1.0 / 3.0)
    err_env_gam = abs(ddGstar_da0_num - ddGstar_da0_exact) / ddGstar_da0_exact

    n_test = 26.94
    L_mu_num = ddGstar_ddmu_num / (-n_test)
    L_mu_exact = n_star / n_test
    L_gam_num = ddGstar_da0_num / (n_test ** (2.0 / 3.0) + tau * n_test ** (1.0 / 3.0))
    L_gam_exact = ((n_star / n_test) ** (2.0 / 3.0)) * (
        (1.0 + tau * n_star ** (-1.0 / 3.0)) / (1.0 + tau * n_test ** (-1.0 / 3.0))
    )
    assert err_env_mu < 1e-8 and err_env_gam < 1e-8
    assert abs(L_mu_num - L_mu_exact) / L_mu_exact < 1e-8
    assert abs(L_gam_num - L_gam_exact) / L_gam_exact < 1e-8

    # Radius-shifted ACNT (Filion et al. 2010 / de Jager & Filion 2022 Eq. S2):
    delta_rs, gam_rs, dmu_rs, alpha_rs = 11.51, 0.725, 0.396, 1.040

    def peak_rshift(g_v, dm_v):
        Re_s = 2.0 * g_v / (dm_v * rho_s)
        return Re_s, delta_rs + (16.0 * math.pi * g_v ** 3) / (3.0 * (dm_v * rho_s) ** 2)

    Re_s0, dG_rs0 = peak_rshift(gam_rs, dmu_rs)
    _, dG_rs_gp = peak_rshift(gam_rs + eps, dmu_rs)
    _, dG_rs_gm = peak_rshift(gam_rs - eps, dmu_rs)
    R_test = (3.0 * n_test / (4.0 * math.pi * rho_s)) ** (1.0 / 3.0)
    L_rs_num = ((dG_rs_gp - dG_rs_gm) / (2.0 * eps)) / (4.0 * math.pi * (R_test - alpha_rs) ** 2)
    L_rs_exact = (Re_s0 / (R_test - alpha_rs)) ** 2
    err_env_rs = abs(L_rs_num - L_rs_exact) / L_rs_exact
    assert err_env_rs < 1e-8

    # Exact finite-amplitude cubic law & finite-amplitude leverage L_fin = L_gamma*(1 + eps + eps^2/3):
    n_s0, dG_s0 = peak_tol(2.5199, 0.2198, 0.0)
    eps_g = -0.19
    _, dG_s0_pert = peak_tol(2.5199 * (1.0 + eps_g), 0.2198, 0.0)
    cubic_exact = (dG_s0 - c0) * ((1.0 + eps_g) ** 3 - 1.0)
    err_cubic = abs((dG_s0_pert - dG_s0) - cubic_exact)
    L_fin_num = (dG_s0_pert - dG_s0) / (eps_g * 2.5199 * n_test ** (2.0 / 3.0))
    L_fin_exact = ((n_s0 / n_test) ** (2.0 / 3.0)) * (1.0 + eps_g + (eps_g ** 2) / 3.0)
    err_lfin = abs(L_fin_num - L_fin_exact) / L_fin_exact
    # Same finite-amplitude leverage identity for radius-shifted ACNT:
    eps_rs = -0.30
    _, dG_rs_pert = peak_rshift(gam_rs * (1.0 + eps_rs), dmu_rs)
    L_rs_fin_num = (dG_rs_pert - dG_rs0) / (eps_rs * 4.0 * math.pi * gam_rs * (R_test - alpha_rs) ** 2)
    L_rs_fin_exact = L_rs_exact * (1.0 + eps_rs + (eps_rs ** 2) / 3.0)
    err_lfin_rs = abs(L_rs_fin_num - L_rs_fin_exact) / L_rs_fin_exact
    assert err_cubic < 1e-12 and err_lfin < 1e-12 and err_lfin_rs < 1e-12

    print(f"  [Thm 1] Tolman tau(delta_T=-0.46, rho_s=1.08) = {tau:.4f}")
    print(f"  [Thm 1] Envelope-theorem bulk leverage check:         rel_err = {err_env_mu:.2e}")
    print(f"  [Thm 1] Envelope-theorem Tolman gamma leverage check: rel_err = {err_env_gam:.2e}")
    print(f"  [Thm 1] Envelope-theorem rshift gamma leverage check: rel_err = {err_env_rs:.2e}")
    print(f"  [Thm 1] Finite-amplitude cubic & leverage identities: abs_err = {err_cubic:.2e}, rel_err = {max(err_lfin, err_lfin_rs):.2e}")

    # --- Theorem 2: Impingement-Corrected Polycrystalline JMAK Identity, Gamma(5/4), & Monotonicity in c ---
    k_hom_t = 1e-12
    c_t = 0.25
    k_dom_t = 5e-4
    L_dom_t = (c_t / k_dom_t) ** (1.0 / 3.0)
    t_star_t = (c_t ** 3 * k_hom_t) ** (-0.25)

    def X_s(t):
        return 1.0 - math.exp(-(math.pi / 3.0) * c_t ** 3 * k_hom_t * t ** 4)

    def k_mono_imp(t):
        return (1.0 - X_s(t)) * k_hom_t * (1.0 + (4.0 * math.pi / 3.0) * k_dom_t * c_t ** 2 * t ** 3)

    def n_prim_integrand(t):
        return (1.0 - X_s(t)) * k_hom_t

    t_eval = 0.85 * t_star_t
    n_dom_num, _ = quad(k_mono_imp, 0.0, t_eval, epsabs=1e-18, epsrel=1e-13)
    n_prim_num, _ = quad(n_prim_integrand, 0.0, t_eval, epsabs=1e-18, epsrel=1e-13)
    n_prim_gamma = (
        k_hom_t * t_star_t * ((3.0 / math.pi) ** 0.25) * gamma(1.25)
        * gammainc(0.25, (math.pi / 3.0) * (t_eval / t_star_t) ** 4)
    )
    err_prim_gamma = abs(n_prim_num - n_prim_gamma) / n_prim_gamma
    n_dom_exact = n_prim_gamma + X_s(t_eval) / (L_dom_t ** 3)
    err_jmak = abs(n_dom_num - n_dom_exact) / n_dom_exact
    assert err_prim_gamma < 1e-12 and err_jmak < 1e-11

    r_imp_tstar = math.exp(-math.pi / 3.0)
    dec_imp_tstar = math.log10(r_imp_tstar)
    t_pk_ratio = (9.0 / (4.0 * math.pi)) ** 0.25
    X_pk = 1.0 - math.exp(-0.75)
    r_peak = math.exp(-0.75) * (t_pk_ratio ** 3)
    dec_peak = math.log10(r_peak)
    r_avg = (1.0 - math.exp(-math.pi / 3.0)) / (4.0 * math.pi / 3.0)
    dec_avg = math.log10(r_avg)

    res = minimize_scalar(lambda u: -(math.exp(-(math.pi / 3.0) * u ** 4) * u ** 3),
                          bounds=(0.1, 3.0), method="bounded")
    assert abs(res.x - t_pk_ratio) < 1e-6 and abs((-res.fun) - r_peak) < 1e-8

    dc = 1e-6
    t_obs_t = 4000.0
    dtstar_dc = (((c_t + dc) ** 3 * k_hom_t) ** (-0.25) - ((c_t - dc) ** 3 * k_hom_t) ** (-0.25)) / (2 * dc)
    dkmin_dc = (3.0 * math.log(1.0 / 0.9) / (math.pi * t_obs_t ** 4)) * ((c_t + dc) ** (-3) - (c_t - dc) ** (-3)) / (2 * dc)
    dBmax_dc = ((4.0 * math.pi / 3.0) * k_dom_t * t_obs_t ** 3) * ((c_t + dc) ** 2 - (c_t - dc) ** 2) / (2 * dc)
    dkmono_fixed_kdom_dc = (
        r_imp_tstar * (4.0 * math.pi / 3.0) * k_dom_t * ((k_hom_t / (c_t + dc)) ** 0.25 - (k_hom_t / (c_t - dc)) ** 0.25) / (2 * dc)
    )
    dkmono_fixed_Ldom_dc = (
        r_imp_tstar * (4.0 * math.pi / 3.0) * (k_hom_t ** 0.25) / (L_dom_t ** 3) * ((c_t + dc) ** 0.75 - (c_t - dc) ** 0.75) / (2 * dc)
    )
    assert dtstar_dc < 0 and dkmin_dc < 0 and dBmax_dc > 0
    assert dkmono_fixed_kdom_dc < 0 and dkmono_fixed_Ldom_dc > 0

    print(f"  [Thm 2] Exact Gamma(5/4) incomplete-gamma n_prim(t) check: rel_err = {err_prim_gamma:.2e} (Gamma(5/4)={gamma(1.25):.6f})")
    print(f"  [Thm 2] Integrated JMAK domain identity n_dom(t)=n_prim+X_s/L_dom^3: rel_err = {err_jmak:.2e}")
    print(f"  [Thm 2] Impingement suppression vs WS Eq.(8): at t* = {r_imp_tstar:.5f} ({dec_imp_tstar:+.4f} dec);")
    print(f"          global peak (t/t*={t_pk_ratio:.4f}, X_s={X_pk:.4f}) = {r_peak:.5f} ({dec_peak:+.4f} dec);")
    print(f"          time-avg [0,t*] = {r_avg:.5f} ({dec_avg:+.4f} dec)")
    print("  [Thm 2] Derivative signs w.r.t. c verified: dt*/dc<0, dk_hom_min/dc<0, dB_max/dc>0,")
    print("          dk_mono(t*)/dc < 0 (fixed k_dom => upper c gives UPPER shortfall bound!),")
    print("          dk_mono(t*)/dc > 0 (fixed L_dom => upper c gives LOWER shortfall bound).")

    # --- Theorem 2 Part 5: Exact c-Elimination Identity & Growth-Speed-Free Finite-Time Ceilings ---
    C0_cfree = 4.0 * ((math.pi / 3.0) ** (1.0 / 3.0))
    C_max_cfree = 4.0 * ((4.0 * math.pi / 27.0) ** (1.0 / 3.0)) * math.exp(-2.0 / 3.0)
    C_tstar_cfree = (4.0 * math.pi / 3.0) * math.exp(-math.pi / 3.0)
    x_avg_cfree = brentq(lambda x: (1.0 + 3.0 * x) * math.exp(-x) - 1.0, 0.1, 5.0)
    C_avg_cfree = ((math.pi / 3.0) ** (1.0 / 3.0)) * (1.0 - math.exp(-x_avg_cfree)) / (x_avg_cfree ** (1.0 / 3.0))

    # Verify exact algebraic c-elimination identity at arbitrary (t_eval, c_t) and at t = t*:
    x_eval = (math.pi / 3.0) * (c_t ** 3) * k_hom_t * (t_eval ** 4)
    k_imp_elim = math.exp(-x_eval) * (k_hom_t + C0_cfree * (x_eval ** (2.0 / 3.0)) * k_dom_t * (k_hom_t ** (1.0 / 3.0)) * (t_eval ** (1.0 / 3.0)))
    err_elim = abs(k_imp_elim - k_mono_imp(t_eval)) / k_mono_imp(t_eval)
    k_tstar_elim = math.exp(-math.pi / 3.0) * (k_hom_t + (4.0 * math.pi / 3.0) * k_dom_t * (k_hom_t ** (1.0 / 3.0)) * (t_star_t ** (1.0 / 3.0)))
    err_tstar_elim = abs(k_tstar_elim - k_mono_imp(t_star_t)) / k_mono_imp(t_star_t)
    assert err_elim < 1e-13 and err_tstar_elim < 1e-13

    # Verify global supremum over ALL c > 0 at fixed (k_hom_t, k_dom_t, t_obs_t) via direct optimization over log10(c):
    def neg_kimp_of_logc(lc):
        cv = 10.0 ** lc
        xv = (math.pi / 3.0) * (cv ** 3) * k_hom_t * (t_obs_t ** 4)
        return -math.exp(-xv) * k_hom_t * (1.0 + (4.0 * math.pi / 3.0) * k_dom_t * (cv ** 2) * (t_obs_t ** 3))

    def neg_navg_of_logc(lc):
        cv = 10.0 ** lc
        xv = (math.pi / 3.0) * (cv ** 3) * k_hom_t * (t_obs_t ** 4)
        ts = (cv ** 3 * k_hom_t) ** (-0.25)
        n_prim = k_hom_t * ts * ((3.0 / math.pi) ** 0.25) * gamma(1.25) * gammainc(0.25, xv)
        return -(n_prim + (1.0 - math.exp(-xv)) * k_dom_t / cv) / t_obs_t

    c_opt_exact = (2.0 / (math.pi * k_hom_t * (t_obs_t ** 4))) ** (1.0 / 3.0)
    res_inst = minimize_scalar(neg_kimp_of_logc, bounds=(-8.0, 8.0), method="bounded", options={"xatol": 1e-9})
    res_avg = minimize_scalar(neg_navg_of_logc, bounds=(-8.0, 8.0), method="bounded", options={"xatol": 1e-9})
    ceil_inst_exact = k_hom_t + C_max_cfree * k_dom_t * (k_hom_t ** (1.0 / 3.0)) * (t_obs_t ** (1.0 / 3.0))
    ceil_avg_exact = k_hom_t + C_avg_cfree * k_dom_t * (k_hom_t ** (1.0 / 3.0)) * (t_obs_t ** (1.0 / 3.0))
    err_sup_inst = abs((-res_inst.fun) - ceil_inst_exact) / ceil_inst_exact
    err_sup_avg = abs((-res_avg.fun) - ceil_avg_exact) / ceil_avg_exact
    assert (-res_inst.fun) <= ceil_inst_exact * (1.0 + 1e-12) and err_sup_inst < 1e-6
    assert (-res_avg.fun) <= ceil_avg_exact * (1.0 + 1e-12) and err_sup_avg < 1e-6
    assert abs((10.0 ** res_inst.x) - c_opt_exact) / c_opt_exact < 1e-5
    print(f"  [Thm 2] Exact c-elimination identity check: rel_err = {max(err_elim, err_tstar_elim):.2e} (C0={C0_cfree:.6f})")
    print(f"  [Thm 2] c-FREE finite-time ceilings (sup over ALL c>0, t<=t_obs):")
    print(f"          inst C_max={C_max_cfree:.6f} (at x=2/3, X_s={1-math.exp(-2/3):.4f}, rel_err={err_sup_inst:.2e});")
    print(f"          t*<=t_obs C_t*={C_tstar_cfree:.6f}; time-avg C_avg={C_avg_cfree:.6f} (at x={x_avg_cfree:.4f}, X_s={1-math.exp(-x_avg_cfree):.4f}, rel_err={err_sup_avg:.2e})")


# ==============================================================================
# PILLAR I: KÜRTEN ET AL. (2026) AUDIT & MODEL-CONDITIONAL IDENTIFIABILITY
# ==============================================================================
def verify_pillar_1():
    print("\n" + "=" * 78)
    print("PILLAR I: KÜRTEN ET AL. (2026) AUDIT & MODEL-CONDITIONAL IDENTIFIABILITY")
    print("=" * 78)

    # 1. Model-free polydispersity-mapping correction
    etaF0 = DATA["dj2025_table_s1"]["0"]["eta_F"]
    etaF4 = DATA["dj2025_table_s1"]["4"]["eta_F"]
    ratio_dj25 = etaF0 / etaF4
    stars = DATA["kurten2026_figRates"]["this_work_stars"]
    phi4_stars = [0.530, 0.540, 0.547]
    ratios_kurten = [s[0] / p4 for s, p4 in zip(stars, phi4_stars)]
    ratio_kurten_mean = float(np.mean(ratios_kurten))
    print("\n1. Polydispersity Mapping (4% Gaussian HS -> Monodisperse Effective phi_eff):")
    print(f"   dJ25 ratescomp.pdf: eta_F(0%)={etaF0:.5f}, eta_F(4%)={etaF4:.5f} => phi_eff/phi_4% = {ratio_dj25:.5f}")
    print(f"   Kürten Fig.1 stars: {[(s[0], round(s[1], 2)) for s in stars]} vs phi_4%={phi4_stars}")
    print(f"   => Kürten Fig.1 implicit ratio phi_eff/phi_4% = {[round(r, 5) for r in ratios_kurten]} (mean {ratio_kurten_mean:.5f})")
    for p4 in [0.490, 0.495, 0.500, 0.505, 0.520, 0.530, 0.535, 0.540]:
        print(f"     phi_4%={p4:.3f} -> phi_eff(dJ25)={p4*ratio_dj25:.4f}, phi_eff(Kürten Fig.1)={p4*ratio_kurten_mean:.4f}")
    assert 0.500 * ratio_dj25 < etaF0
    assert 0.518 < 0.530 * ratio_kurten_mean < 0.520
    assert 0.528 < 0.540 * ratio_kurten_mean < 0.530

    # 2. Bare US barrier fits across THREE CNT-family parameterizations
    print("\n2. 4%-Polydisperse Bare US Barriers (figBarriers.pdf Panel b) — Three CNT-Family Fits:")
    rho_s = 1.08
    tau_tol = -2.0 * (-0.46) * (4.0 * math.pi * rho_s / 3.0) ** (1.0 / 3.0)

    def tol_fn_gen(tv):
        def f(n, c0, a0, dm):
            return c0 + a0 * (n ** (2.0 / 3.0) + tv * n ** (1.0 / 3.0)) - dm * n
        return f

    def rshift_cnt(n, delta, gam, dmu, alpha, rs=rho_s):
        R = (3.0 * n / (4.0 * math.pi * rs)) ** (1.0 / 3.0)
        Re = R - alpha
        return delta + 4.0 * math.pi * gam * (Re ** 2) - (4.0 * math.pi / 3.0) * dmu * rs * (Re ** 3)

    def peak_tol_given_eps(eps_g, c0, a0, dm, t_val):
        a = a0 * (1.0 + eps_g)
        if abs(t_val) < 1e-12:
            x = 1.5 * dm / a
        else:
            A = (1.0 / 3.0) * a * t_val
            B = (2.0 / 3.0) * a
            x = (-B + math.sqrt(B ** 2 + 4.0 * A * dm)) / (2.0 * A)
        ns = x ** (-3.0)
        return ns, c0 + a * (ns ** (2.0 / 3.0) + t_val * ns ** (1.0 / 3.0)) - dm * ns

    us_fits = {}
    for phi_k in ["0.540", "0.530", "0.520"]:
        n_u = np.array(DATA["kurten2026_us_barriers"][phi_k]["n"])
        g_u = np.array(DATA["kurten2026_us_barriers"][phi_k]["dG"])
        imax = int(np.argmax(g_u))
        n_pk, g_pk = float(n_u[imax]), float(g_u[imax])
        m30 = n_u >= 30.0
        m20 = n_u >= 20.0

        p_acnt, _ = curve_fit(tol_fn_gen(0.0), n_u[m30], g_u[m30], p0=[-2.0, 2.5, 0.2])
        rmse_acnt = float(np.sqrt(np.mean((tol_fn_gen(0.0)(n_u[m30], *p_acnt) - g_u[m30]) ** 2)))
        nstar_a, dGstar_a = peak_tol_given_eps(0.0, *p_acnt, 0.0)

        p_tol, _ = curve_fit(tol_fn_gen(tau_tol), n_u[m30], g_u[m30], p0=[-5.0, 2.0, 0.2])
        rmse_tol = float(np.sqrt(np.mean((tol_fn_gen(tau_tol)(n_u[m30], *p_tol) - g_u[m30]) ** 2)))
        nstar_t, dGstar_t = peak_tol_given_eps(0.0, *p_tol, tau_tol)

        p_rs, _ = curve_fit(rshift_cnt, n_u[m20], g_u[m20], p0=[8.0, 0.7, 0.35, 0.8], maxfev=20000)
        rmse_rs = float(np.sqrt(np.mean((rshift_cnt(n_u[m20], *p_rs) - g_u[m20]) ** 2)))
        Re_s = 2.0 * p_rs[1] / (p_rs[2] * rho_s)
        nstar_rs = (4.0 * math.pi * rho_s / 3.0) * (Re_s + p_rs[3]) ** 3
        dGstar_rs = p_rs[0] + (16.0 * math.pi * p_rs[1] ** 3) / (3.0 * (p_rs[2] * rho_s) ** 2)

        us_fits[phi_k] = {
            "n_pk": n_pk, "g_pk": g_pk,
            "acnt": p_acnt, "rmse_acnt": rmse_acnt, "nstar_a": nstar_a, "dGstar_a": dGstar_a,
            "tol": p_tol, "rmse_tol": rmse_tol, "nstar_t": nstar_t, "dGstar_t": dGstar_t,
            "rshift": p_rs, "rmse_rs": rmse_rs, "nstar_rs": nstar_rs, "dGstar_rs": dGstar_rs, "Re_s": Re_s,
            "n_arr": n_u, "g_arr": g_u,
        }
        print(f"   phi_4%={phi_k}: curve max {g_pk:.2f} kBT at n={n_pk:.0f}")
        print(f"     Unshifted ACNT (n>=30):    c0={p_acnt[0]:+.3f}, alpha_s={p_acnt[1]:.4f}, dmu={p_acnt[2]:.4f}, RMSE={rmse_acnt:.3f} => n*={nstar_a:.1f}, dG*={dGstar_a:.2f}")
        print(f"     Unshifted Tolman (n>=30):  c0={p_tol[0]:+.3f}, alpha_0={p_tol[1]:.4f}, dmu={p_tol[2]:.4f}, RMSE={rmse_tol:.3f} => n*={nstar_t:.1f}, dG*={dGstar_t:.2f}")
        print(f"     Radius-shift ACNT (n>=20): delta={p_rs[0]:+.2f}, gam={p_rs[1]:.3f}, dmu={p_rs[2]:.3f}, alpha={p_rs[3]:+.3f}, RMSE={rmse_rs:.3f} => n*={nstar_rs:.1f}, dG*={dGstar_rs:.2f}")

    assert abs(us_fits["0.540"]["g_pk"] - 25.63) < 0.05 and abs(us_fits["0.540"]["n_pk"] - 175.0) < 1.5
    assert abs(us_fits["0.530"]["g_pk"] - 46.66) < 0.05 and abs(us_fits["0.530"]["n_pk"] - 387.0) < 1.5
    assert abs(us_fits["0.520"]["g_pk"] - 79.64) < 0.05
    assert us_fits["0.530"]["rmse_rs"] < 0.6 * us_fits["0.530"]["rmse_acnt"]

    # 3. Model-free 8-state-point statistical audit + exact asymmetric Poisson count check
    print("\n3. Statistical Audit of Kürten et al. sFigIndividualBarriers.pdf (8 state points):")
    sfig = DATA["kurten2026_sfig"]
    tot_bins = neg_bins = n_neg_n12 = n_neg_nmax = 0
    chi2_all = chi2_nmax = 0.0
    audit_rows = {}

    for phi_k in ["0.490", "0.495", "0.500", "0.505", "0.520", "0.530", "0.535", "0.540"]:
        se = sfig[phi_k]["exp"]
        ss = sfig[phi_k]["sim"]
        ne, ge, ee = np.array(se["n"]), np.array(se["dG"]), np.array(se["err"])
        ns, gs, es = np.array(ss["n"]), np.array(ss["dG"]), np.array(ss["err"])
        gs_i = np.interp(ne, ns, gs)
        es_i = np.interp(ne, ns, es)
        diff = ge - gs_i
        sig_comb = np.sqrt(ee ** 2 + es_i ** 2)
        z_arr = diff / sig_comb

        tot_bins += len(ne)
        neg_bins += int(np.sum(diff < 0.0))
        chi2_all += float(np.sum(z_arr ** 2))
        chi2_nmax += float(z_arr[-1] ** 2)
        if diff[0] < 0 and (len(diff) < 2 or diff[1] < 0):
            n_neg_n12 += 1
        if diff[-1] < 0:
            n_neg_nmax += 1

        inc_diff = (ge[-1] - ge[0]) - (gs_i[-1] - gs_i[0])
        inc_sig = math.sqrt(ee[-1] ** 2 + ee[0] ** 2 + es_i[-1] ** 2 + es_i[0] ** 2)
        inc_z = inc_diff / inc_sig
        ih = sfig[phi_k]["inset_phi_counted"]
        dmean = ih["exp"]["mean"] - ih["sim"]["mean"]
        dvar = ih["exp"]["var"] - ih["sim"]["var"]
        N_e_max = round(1.0 / (math.tanh(ee[-1]) ** 2))

        audit_rows[phi_k] = {
            "ne": ne, "ge": ge, "ee": ee, "gs_i": gs_i, "es_i": es_i,
            "diff": diff, "sig": sig_comb, "z": z_arr,
            "inc_diff": inc_diff, "inc_sig": inc_sig, "inc_z": inc_z,
            "dmean": dmean, "dvar": dvar, "N_e_max": N_e_max,
            "std_exp": ih["exp"]["std"], "std_sim": ih["sim"]["std"],
        }
        print(f"   phi={phi_k}: bins={len(ne):2d}, neg={int(np.sum(diff < 0)):2d}/{len(ne):2d} | "
              f"n_max={ne[-1]:5.1f} (N_e={N_e_max:2d}): diff={diff[-1]:+.2f}+/-{sig_comb[-1]:.2f} (z={z_arr[-1]:+.2f}) | "
              f"norm-inv inc={inc_diff:+.2f}+/-{inc_sig:.2f} (z={inc_z:+.2f}) | "
              f"inset dVar={dvar*1e6:+.2f}e-6")

    p_nmax = float(chi2.sf(chi2_nmax, df=8))
    p_all = float(chi2.sf(chi2_all, df=tot_bins))
    print(f"   TOTAL: {neg_bins}/{tot_bins} binned points negative; {n_neg_n12}/8 at n=1,2; {n_neg_nmax}/8 at n_max.")
    print(f"   Strictly independent n_max-only chi2 = {chi2_nmax:.2f}/8 (p = {p_nmax:.2e}); all-bin chi2 = {chi2_all:.1f}/{tot_bins} (p = {p_all:.2e}).")
    r490 = audit_rows["0.490"]
    i_maxz490 = int(np.argmin(r490["z"]))
    print(f"   Equilibrium-fluid control phi_4%=0.490 (< eta_F=0.5003): n={r490['ne'][i_maxz490]:.1f} diff={r490['diff'][i_maxz490]:+.2f}+/-{r490['sig'][i_maxz490]:.2f} kBT (z={r490['z'][i_maxz490]:+.2f})")

    # Exact asymmetric Poisson check at phi_4%=0.530, n_max=17.0 (N_e=7 exact from arctanh(1/sqrt(7))=0.3977)
    r530_chk = audit_rows["0.530"]
    w18 = (17.0 - 12.5) / (18.0 - 12.5)
    e_up_17 = -math.log(1.0 - 1.0 / math.sqrt(7.0))
    e_dn_17 = math.log(1.0 + 1.0 / math.sqrt(7.0))
    s_dn_17 = (1.0 - w18) * math.log(1.0 + 1.0 / math.sqrt(18.0)) + w18 * math.log(1.0 + 1.0 / math.sqrt(9.0))
    sig_asym_0 = math.sqrt(e_up_17 ** 2 + s_dn_17 ** 2)
    z_asym_0 = float(r530_chk["diff"][-1]) / sig_asym_0
    p_cond = (7.0 / 10.0) * math.exp(float(r530_chk["diff"][-1]))
    pval_poisson = float(binom.sf(6, 17, p_cond / (1.0 + p_cond)))
    print(f"   Small-count Poisson check at phi_4%=0.530, n=17.0 (N_e=7, bars +{e_up_17:.3f}/-{e_dn_17:.3f}): "
          f"asymmetric z={z_asym_0:+.2f}, exact conditional-Poisson 1-sided p={pval_poisson:.2e}")
    assert r490["z"][i_maxz490] < -3.5 and neg_bins == 56 and tot_bins == 59
    assert n_neg_n12 == 8 and n_neg_nmax == 7 and chi2_nmax > 50.0 and p_nmax < 1e-8
    assert z_asym_0 < -3.0 and pval_poisson < 2e-3

    # 4. Hypothesis Discrimination (H1: uniform dphi, H2: Jensen variance incl. 2nd deriv, H4: tracking contraction)
    print("\n4. Model-Free Discrimination of Systematics (H1: uniform dphi, H2: Jensen variance, H4: tracking bias):")
    phi_grid = np.array([0.490, 0.495, 0.500, 0.505, 0.520, 0.530, 0.535, 0.540])
    phi_keys = ["0.490", "0.495", "0.500", "0.505", "0.520", "0.530", "0.535", "0.540"]

    def sim_dG_at(phi_idx, n_val):
        ss = sfig[phi_keys[phi_idx]]["sim"]
        return float(np.interp(n_val, ss["n"], ss["dG"]))

    h1_ratios = []
    for idx, phi_k in enumerate(phi_keys):
        r = audit_rows[phi_k]
        dphi_list = []
        for n_v, dg_diff in zip(r["ne"], r["diff"]):
            valid = [j for j in range(len(phi_keys)) if sfig[phi_keys[j]]["sim"]["n"][-1] >= n_v - 1e-6]
            valid_sorted = sorted(valid, key=lambda j: abs(j - idx))
            if len(valid_sorted) >= 2:
                lo = [j for j in valid if j < idx]
                hi = [j for j in valid if j > idx]
                j1, j2 = (lo[-1], hi[0]) if (lo and hi) else sorted(valid_sorted[:2])
                slope = (sim_dG_at(j2, n_v) - sim_dG_at(j1, n_v)) / (phi_grid[j2] - phi_grid[j1])
                dphi_list.append((n_v, dg_diff / slope))
        small = [dp for nv, dp in dphi_list if nv <= 2.1]
        large = [dp for nv, dp in dphi_list if nv >= 6.9]
        if small and large:
            ms, ml = float(np.mean(small)), float(np.mean(large))
            h1_ratios.append((phi_k, ms, ml, ml / ms))
            print(f"   [H1] phi={phi_k}: dphi_app(n<=2)={ms:+.4f}, dphi_app(n>=7)={ml:+.4f}, ratio={ml/ms:.2f}x")
    sup_h1 = [t for t in h1_ratios if float(t[0]) >= 0.500]
    assert len(sup_h1) == 6 and all(t[2] > 0.005 and t[3] > 1.5 for t in sup_h1)

    for idx, phi_k in [(4, "0.520"), (5, "0.530"), (6, "0.535"), (7, "0.540")]:
        r = audit_rows[phi_k]
        n_eval = min(r["ne"][-1], sfig[phi_keys[idx - 1]]["sim"]["n"][-1]) if idx == 7 else r["ne"][-1]
        valid = [j for j in range(len(phi_keys)) if sfig[phi_keys[j]]["sim"]["n"][-1] >= n_eval - 1e-6]
        lo = [j for j in valid if j < idx]
        hi = [j for j in valid if j > idx]
        j1, j2 = (lo[-1], hi[0]) if (lo and hi) else sorted(sorted(valid, key=lambda j: abs(j - idx))[:2])
        slope = (sim_dG_at(j2, n_eval) - sim_dG_at(j1, n_eval)) / (phi_grid[j2] - phi_grid[j1])
        jensen_shift = -0.5 * (slope ** 2) * r["dvar"]
        extra = ""
        if len(valid) >= 3:
            pts_p = np.array([phi_grid[j] for j in valid])
            pts_g = np.array([sim_dG_at(j, n_eval) for j in valid])
            c2 = np.polyfit(pts_p - phi_grid[idx], pts_g, 2)
            j_full = -0.5 * (c2[1] ** 2 - 2.0 * c2[0]) * r["dvar"]
            extra = f" (w/ 2nd-deriv cumulant: {j_full:+.3f} kBT)"
            assert j_full > 0.0
        print(f"   [H2] phi={phi_k} (n={n_eval:4.1f}): std_exp={r['std_exp']:.5f} < std_sim={r['std_sim']:.5f}, "
              f"dVar={r['dvar']*1e6:+.2f}e-6 => Jensen shift = {jensen_shift:+.3f} kBT{extra} (opposite sign)")
        assert r["dvar"] < 0.0 and jensen_shift > 0.0

    contraction = {}
    for phi_k in ["0.520", "0.530", "0.540"]:
        u = us_fits[phi_k]
        r = audit_rows[phi_k]
        imax = int(np.argmax(u["g_arr"]))
        n_rise, g_rise = u["n_arr"][:imax + 1], u["g_arr"][:imax + 1]
        g_bare_at_nobs = np.interp(r["ne"], n_rise, g_rise)
        n_eq = np.interp(r["gs_i"], g_rise, n_rise)
        p_ret = r["ne"] / n_eq
        contraction[phi_k] = {
            "n_obs": r["ne"], "n_eq": n_eq, "p_ret": p_ret,
            "g_bare": g_bare_at_nobs, "g_exp": r["ge"], "g_sim": r["gs_i"],
            "track_shift": r["gs_i"] - g_bare_at_nobs,
        }
        print(f"   [H4] phi_4%={phi_k}: n_max={r['ne'][-1]:.1f} -> n_eq={n_eq[-1]:.2f} (p_sim={p_ret[-1]:.3f}) | "
              f"bare={g_bare_at_nobs[-1]:.2f} < exp={r['ge'][-1]:.2f} < sim_err={r['gs_i'][-1]:.2f} (shift={r['gs_i'][-1]-g_bare_at_nobs[-1]:+.2f} kBT)")
        assert g_bare_at_nobs[-1] < r["ge"][-1] < r["gs_i"][-1]

    # 5. Model-Conditional Leverage & Sensitivity Analysis (Request 1 + Round-2 checks)
    print("\n5. Model-Conditional Leverage & Uniform-gamma Sensitivity Analysis (Request 1):")
    u530 = us_fits["0.530"]
    c530 = contraction["0.530"]
    r530 = audit_rows["0.530"]
    n_eq_530 = c530["n_eq"]
    diff_530 = r530["diff"]
    sig_530 = r530["sig"]
    n_eq_max = float(n_eq_530[-1])  # 26.94 at n_obs=17.0
    n_star_530 = u530["n_pk"]       # 387.0
    obs_diff_17 = float(diff_530[-1])
    obs_sig_17 = float(sig_530[-1])
    obs_vs_bare_17 = float(c530["g_exp"][-1] - c530["g_bare"][-1])
    obs_err_exp_17 = float(r530["ee"][-1])
    R_eq_17 = (3.0 * n_eq_max / (4.0 * math.pi * rho_s)) ** (1.0 / 3.0)
    R_obs_17 = (3.0 * 17.0 / (4.0 * math.pi * rho_s)) ** (1.0 / 3.0)

    L_gam_acnt_emp = (n_star_530 / n_eq_max) ** (2.0 / 3.0)
    L_gam_tol_emp = L_gam_acnt_emp * (1.0 + tau_tol * n_star_530 ** (-1.0 / 3.0)) / (1.0 + tau_tol * n_eq_max ** (-1.0 / 3.0))
    L_mu = n_star_530 / n_eq_max
    L_gam_rs_free = (u530["Re_s"] / (R_eq_17 - u530["rshift"][3])) ** 2
    print(f"   At phi_4%=0.530, n_obs=17.0 (n_eq={n_eq_max:.2f}, R_eq={R_eq_17:.3f} sigma, empirical n*={n_star_530:.0f}):")
    print(f"     Empirical-n* leverages: L_gamma(ACNT)={L_gam_acnt_emp:.2f}, L_gamma(Tolman)={L_gam_tol_emp:.2f}, L_mu={L_mu:.2f}; "
          f"rshift(n>=20) L_gamma={L_gam_rs_free:.2f}")

    # Weighted precritical extrapolations across all 9 bins at phi_4%=0.530
    w = 1.0 / (sig_530 ** 2)
    x_s = n_eq_530 ** (2.0 / 3.0)
    b_1p = float(np.sum(w * x_s * diff_530) / np.sum(w * x_s ** 2))
    sb_1p = float(1.0 / math.sqrt(np.sum(w * x_s ** 2)))
    dGstar_ext_1p = b_1p * (n_star_530 ** (2.0 / 3.0))
    sdG_1p = sb_1p * (n_star_530 ** (2.0 / 3.0))

    X2 = np.column_stack([np.ones_like(x_s), x_s])
    cov2 = np.linalg.inv((X2.T * w) @ X2)
    beta2 = cov2 @ ((X2.T * w) @ diff_530)
    dGstar_ext_2p = float(beta2[0] + beta2[1] * (n_star_530 ** (2.0 / 3.0)))
    sdG_2p = float(math.sqrt(np.array([1.0, n_star_530 ** (2.0 / 3.0)]) @ cov2 @ np.array([1.0, n_star_530 ** (2.0 / 3.0)])))

    x_t = n_eq_530 ** (2.0 / 3.0) + tau_tol * (n_eq_530 ** (1.0 / 3.0))
    x_t_star = n_star_530 ** (2.0 / 3.0) + tau_tol * (n_star_530 ** (1.0 / 3.0))
    bt_1p = float(np.sum(w * x_t * diff_530) / np.sum(w * x_t ** 2))
    dGstar_ext_tol_1p = bt_1p * x_t_star
    Xt2 = np.column_stack([np.ones_like(x_t), x_t])
    covt2 = np.linalg.inv((Xt2.T * w) @ Xt2)
    betat2 = covt2 @ ((Xt2.T * w) @ diff_530)
    dGstar_ext_tol_2p = float(betat2[0] + betat2[1] * x_t_star)

    b_mu = float(np.sum(w * n_eq_530 * diff_530) / np.sum(w * n_eq_530 ** 2))
    sb_mu = float(1.0 / math.sqrt(np.sum(w * n_eq_530 ** 2)))
    dGstar_ext_mu = b_mu * n_star_530
    sdG_mu = sb_mu * n_star_530
    print(f"   Conditional 9-bin linear extrapolations (phi_4%=0.530): ACNT 1p/2p = {dGstar_ext_1p:+.2f}+/-{sdG_1p:.2f} / {dGstar_ext_2p:+.2f}+/-{sdG_2p:.2f} kBT "
          f"({-dGstar_ext_1p/LN10:+.2f} / {-dGstar_ext_2p/LN10:+.2f} dec); Tolman 1p/2p = {dGstar_ext_tol_1p:+.2f} / {dGstar_ext_tol_2p:+.2f} kBT; "
          f"Bulk dmu 1p = {dGstar_ext_mu:+.2f}+/-{sdG_mu:.2f} kBT ({-dGstar_ext_mu/LN10:+.2f} dec)")

    # Sensitivity across fit ranges n_min, Tolman lengths, radius-shift ACNT, pure CNT (delta=0), and coupled-delta:
    nu530, gu530 = u530["n_arr"], u530["g_arr"]
    imax530 = int(np.argmax(gu530))
    g_bare_27 = float(np.interp(n_eq_max, nu530[:imax530 + 1], gu530[:imax530 + 1]))

    print("\n   [A] Unshifted ACNT & Tolman sensitivity at phi_4%=0.530 (+10 dec target, ddG*=-23.03 kBT):")
    for n_min in [10.0, 20.0, 30.0, 50.0, 80.0]:
        m = nu530 >= n_min
        for lbl, tv in [("ACNT (dT=0)", 0.0), ("Tolman (-0.46)", tau_tol)]:
            p, _ = curve_fit(tol_fn_gen(tv), nu530[m], gu530[m], p0=[-3.0, 2.2, 0.2])
            rmse = float(np.sqrt(np.mean((tol_fn_gen(tv)(nu530[m], *p) - gu530[m]) ** 2)))
            ferr27 = float(tol_fn_gen(tv)(n_eq_max, *p) - g_bare_27)
            n_s0, dGs0 = peak_tol_given_eps(0.0, *p, tv)
            L_fit = ((n_s0 / n_eq_max) ** (2.0 / 3.0)) * ((1.0 + tv * n_s0 ** (-1.0 / 3.0)) / (1.0 + tv * n_eq_max ** (-1.0 / 3.0)))
            eps10 = brentq(lambda e: (peak_tol_given_eps(e, *p, tv)[1] - dGs0) + 10.0 * LN10, -0.5, 0.0)
            eps10_kin = brentq(lambda e: (peak_tol_given_eps(e, *p, tv)[1] - dGs0) - 0.5 * math.log(1.0 + e) + 10.0 * LN10, -0.5, 0.0)
            pred_eq = eps10 * p[1] * (n_eq_max ** (2.0 / 3.0) + tv * n_eq_max ** (1.0 / 3.0))
            pred_obs = eps10 * p[1] * (17.0 ** (2.0 / 3.0) + tv * 17.0 ** (1.0 / 3.0))
            L_fin = (-10.0 * LN10) / pred_eq
            z_eq = (pred_eq - obs_diff_17) / obs_sig_17
            z_obs = (pred_obs - obs_diff_17) / obs_sig_17
            z_bare = (pred_eq - obs_vs_bare_17) / obs_err_exp_17
            print(f"     n>={n_min:2.0f} {lbl:14s}: n*={n_s0:5.1f}, L_fit={L_fit:5.2f} (L_fin={L_fin:4.2f}), RMSE={rmse:.3f}, fit_err(27)={ferr27:+.2f}, "
                  f"eps10={eps10*100:+6.2f}% (w/f+Z {eps10_kin*100:+6.2f}%), pred(n_eq)={pred_eq:+.2f} (z_sim={z_eq:+.2f}, z_bare={z_bare:+.2f}), z_obs={z_obs:+.2f}")
            if n_min == 30.0 and tv == 0.0:
                assert abs(eps10 * 100 - (-19.03)) < 0.05 and abs(z_eq - (-4.97)) < 0.05
                assert abs(eps10_kin - eps10) < 0.002 and abs(ferr27) > 1.2
            if n_min == 30.0 and tv == tau_tol:
                assert abs(eps10 * 100 - (-19.48)) < 0.05 and abs(z_eq - (-6.61)) < 0.05

    for dec_t in [3.0, 5.0]:
        for lbl, p, tv in [("ACNT", u530["acnt"], 0.0), ("Tolman", u530["tol"], tau_tol)]:
            _, dGs0 = peak_tol_given_eps(0.0, *p, tv)
            eps_d = brentq(lambda e: (peak_tol_given_eps(e, *p, tv)[1] - dGs0) + dec_t * LN10, -0.5, 0.0)
            pred_eq = eps_d * p[1] * (n_eq_max ** (2.0 / 3.0) + tv * n_eq_max ** (1.0 / 3.0))
            z_eq = (pred_eq - obs_diff_17) / obs_sig_17
            print(f"     n>=30 {lbl:14s} (+{dec_t:.0f} dec): eps={eps_d*100:+6.2f}%, pred(n_eq)={pred_eq:+.2f} kBT (z_sim={z_eq:+.2f})")
            assert abs(z_eq) < 1.3

    print("\n   [B] Radius-Shifted ACNT (Filion 2010 / de Jager & Filion 2022 Eq. S2) at phi_4%=0.530 (+10 dec target):")
    for tag, n_min, dmu_fix in [
        ("n>=10 free dmu", 10.0, None),
        ("n>=20 free dmu", 20.0, None),
        ("n>=30 free dmu", 30.0, None),
        ("n>=20 fix dmu=0.34", 20.0, 0.34),
        ("n>=20 fix dmu=0.32", 20.0, 0.32),
    ]:
        m = nu530 >= n_min
        if dmu_fix is None:
            p, _ = curve_fit(rshift_cnt, nu530[m], gu530[m], p0=[8.0, 0.7, 0.35, 0.8], maxfev=20000)
            delta_v, gam_v, dmu_v, alpha_v = p
        else:
            p, _ = curve_fit(lambda n, d, g, a: rshift_cnt(n, d, g, dmu_fix, a), nu530[m], gu530[m], p0=[8.0, 0.7, 0.8], maxfev=20000)
            delta_v, gam_v, alpha_v = p
            dmu_v = dmu_fix
        rmse = float(np.sqrt(np.mean((rshift_cnt(nu530[m], delta_v, gam_v, dmu_v, alpha_v) - gu530[m]) ** 2)))
        ferr27 = float(rshift_cnt(n_eq_max, delta_v, gam_v, dmu_v, alpha_v) - g_bare_27)
        Re_s = 2.0 * gam_v / (dmu_v * rho_s)
        n_s = (4.0 * math.pi * rho_s / 3.0) * (Re_s + alpha_v) ** 3
        dG_s = delta_v + (16.0 * math.pi * gam_v ** 3) / (3.0 * (dmu_v * rho_s) ** 2)
        L_rs = (Re_s / (R_eq_17 - alpha_v)) ** 2
        eps10 = (1.0 - 10.0 * LN10 / (dG_s - delta_v)) ** (1.0 / 3.0) - 1.0
        pred_eq = eps10 * 4.0 * math.pi * gam_v * ((R_eq_17 - alpha_v) ** 2)
        pred_obs = eps10 * 4.0 * math.pi * gam_v * ((R_obs_17 - alpha_v) ** 2)
        L_fin = (-10.0 * LN10) / pred_eq
        z_eq = (pred_eq - obs_diff_17) / obs_sig_17
        z_obs = (pred_obs - obs_diff_17) / obs_sig_17
        z_bare = (pred_eq - obs_vs_bare_17) / obs_err_exp_17
        print(f"     {tag:18s}: alpha={alpha_v:+.3f}, RMSE={rmse:.3f}, fit_err(27)={ferr27:+.2f}, n*={n_s:.1f}, L_fit={L_rs:5.2f} (L_fin={L_fin:5.2f}), "
              f"eps10={eps10*100:+6.2f}%, pred(n_eq)={pred_eq:+.2f} (z_sim={z_eq:+.2f}, z_bare={z_bare:+.2f}), z_obs={z_obs:+.2f}")
        assert abs(z_eq) < 1.3

    # Additional Round-2 stress tests on radius-shifted ACNT:
    # (1) exact rho_s invariance; (2) coupled excess core offset (delta - dG(1)) scaling with gamma; (3) pure CNT (delta=0)
    m20 = nu530 >= 20.0
    preds_rs = []
    for rs_t in [1.08, 1.10, 1.12]:
        R_eq_r = (3.0 * n_eq_max / (4.0 * math.pi * rs_t)) ** (1.0 / 3.0)
        p_t, _ = curve_fit(lambda n, d, g, dm, a: rshift_cnt(n, d, g, dm, a, rs_t), nu530[m20], gu530[m20], p0=[10.0, 0.7, 0.35, 1.0], maxfev=20000)
        dGs_t = p_t[0] + (16.0 * math.pi * p_t[1] ** 3) / (3.0 * (p_t[2] * rs_t) ** 2)
        e10_t = (1.0 - 10.0 * LN10 / (dGs_t - p_t[0])) ** (1.0 / 3.0) - 1.0
        preds_rs.append(e10_t * 4.0 * math.pi * p_t[1] * ((R_eq_r - p_t[3]) ** 2))
    assert max(abs(x - preds_rs[0]) for x in preds_rs) < 1e-6
    d_rs, g_rs, dm_rs, a_rs = u530["rshift"]
    dG1_530 = float(gu530[0])
    dGs_rs = u530["dGstar_rs"]
    e10_dc = brentq(lambda e: (d_rs - dG1_530) * e + (dGs_rs - d_rs) * ((1.0 + e) ** 3 - 1.0) + 10.0 * LN10, -0.6, 0.0)
    pred_dc = e10_dc * ((d_rs - dG1_530) + 4.0 * math.pi * g_rs * ((R_eq_17 - a_rs) ** 2))
    z_dc = (pred_dc - obs_diff_17) / obs_sig_17
    p_cnt0, _ = curve_fit(lambda n, g, a: rshift_cnt(n, 0.0, g, 0.32, a), nu530[m20], gu530[m20], p0=[0.7, 0.3], maxfev=20000)
    rmse_cnt0 = float(np.sqrt(np.mean((rshift_cnt(nu530[m20], 0.0, p_cnt0[0], 0.32, p_cnt0[1]) - gu530[m20]) ** 2)))
    dGs_cnt0 = (16.0 * math.pi * p_cnt0[0] ** 3) / (3.0 * (0.32 * rho_s) ** 2)
    e10_cnt0 = (1.0 - 10.0 * LN10 / dGs_cnt0) ** (1.0 / 3.0) - 1.0
    pred_cnt0 = e10_cnt0 * 4.0 * math.pi * p_cnt0[0] * ((R_eq_17 - p_cnt0[1]) ** 2)
    z_cnt0 = (pred_cnt0 - obs_diff_17) / obs_sig_17
    print(f"     Stress tests: rho_s in [1.08,1.12] invariance exact (max diff {max(abs(x-preds_rs[0]) for x in preds_rs):.1e});")
    print(f"       coupled excess core (delta-dG(1))~gamma: eps10={e10_dc*100:+.2f}%, pred={pred_dc:+.2f} kBT (z_sim={z_dc:+.2f});")
    print(f"       pure CNT (delta=0, fix dmu=0.32): alpha={p_cnt0[1]:+.3f}, RMSE={rmse_cnt0:.3f} (poor fit), pred={pred_cnt0:+.2f} kBT (z_sim={z_cnt0:+.2f})")

    # [C] Direct check at phi_4% = 0.520 (low-phi edge of discrepancy regime): +10 dec uniform gamma!
    u520 = us_fits["0.520"]
    c520 = contraction["0.520"]
    r520 = audit_rows["0.520"]
    n_eq_520 = float(c520["n_eq"][-1])
    print(f"\n   [C] Low-phi discrepancy edge phi_4%=0.520 (n_max=9.0 -> n_eq={n_eq_520:.2f}, obs={r520['diff'][-1]:+.2f}+/-{r520['sig'][-1]:.2f} kBT), +10 dec:")
    for lbl, p, tv in [("Unshifted ACNT", u520["acnt"], 0.0), ("Unshifted Tolman", u520["tol"], tau_tol)]:
        _, dGs0 = peak_tol_given_eps(0.0, *p, tv)
        eps10 = brentq(lambda e: (peak_tol_given_eps(e, *p, tv)[1] - dGs0) + 10.0 * LN10, -0.5, 0.0)
        pred_eq = eps10 * p[1] * (n_eq_520 ** (2.0 / 3.0) + tv * n_eq_520 ** (1.0 / 3.0))
        z_eq = (pred_eq - float(r520["diff"][-1])) / float(r520["sig"][-1])
        print(f"     {lbl:18s}: dG*={dGs0:.1f}, eps10={eps10*100:+6.2f}%, pred(n_eq)={pred_eq:+.2f} kBT (z_sim={z_eq:+.2f})")
        assert abs(z_eq) < 1.0

    # 6. State-point uncertainty |dphi| = 0.0025 -> rate band
    print("\n6. State-Point Calibration Uncertainty |dphi|=0.0025 -> Rate Uncertainty (4%-polydisperse dJ25 fit):")
    for p4 in [0.540, 0.530, 0.520]:
        c_val = log10_J_dj25(p4, "4")
        hi_val = log10_J_dj25(p4 + 0.0025, "4")
        lo_val = log10_J_dj25(p4 - 0.0025, "4")
        print(f"   phi_4%={p4:.3f} (phi_eff={p4*ratio_dj25:.4f}): log10J={c_val:7.2f}, "
              f"+0.0025 -> {hi_val-c_val:+.2f} dec, -0.0025 -> {lo_val-c_val:+.2f} dec (half-width {(hi_val-lo_val)/2:.2f} dec)")

    # 7. Confocal sample-size requirement at phi_4%=0.520 across all models
    n_u520, g_u520 = u520["n_arr"], u520["g_arr"]
    m80 = n_u520 >= 80.0
    p_a80, _ = curve_fit(tol_fn_gen(0.0), n_u520[m80], g_u520[m80], p0=[-2.0, 2.5, 0.1])
    nstar_520_acnt = (2.0 * p_a80[1] / (3.0 * p_a80[2])) ** 3
    nstar_520_tol = u520["nstar_t"]
    print(f"\n7. Confocal Sample-Size Requirement at phi_4%=0.520 (bound log10 J to +/-1 dec):")
    for label, nst, tau_u in [
        ("GD24 floor (n*=1000)", 1000.0, tau_tol),
        ("ACNT (n*=1514)", nstar_520_acnt, 0.0),
        ("Tolman (n*=2705)", nstar_520_tol, tau_tol),
    ]:
        for sig_p in [0.3, 0.5]:
            L_max = LN10 / sig_p
            n_req = brentq(lambda n: ((nst / n) ** (2.0 / 3.0)) * ((1.0 + tau_u * nst ** (-1.0 / 3.0)) / (1.0 + tau_u * n ** (-1.0 / 3.0))) - L_max,
                           1.0, nst)
            assert n_req <= n_u520[-1]
            dG_req = float(np.interp(n_req, n_u520, g_u520))
            N_tot = (1.0 / sig_p ** 2) * math.exp(dG_req)
            print(f"   {label:24s}, sigma_prec={sig_p:.1f} kBT: n_req={n_req:5.1f}, dG_bare={dG_req:5.2f} kBT => N_tot >= {N_tot:.2e}")
            assert N_tot > 1e9
    p_rs520 = u520["rshift"]
    Re_s520 = u520["Re_s"]
    for sig_p in [0.3, 0.5]:
        R_req = p_rs520[3] + Re_s520 / math.sqrt(LN10 / sig_p)
        n_req = (4.0 * math.pi * rho_s / 3.0) * (R_req ** 3)
        assert n_req <= n_u520[-1]
        dG_req = float(np.interp(n_req, n_u520, g_u520))
        N_tot = (1.0 / sig_p ** 2) * math.exp(dG_req)
        print(f"   Radius-shift (n*={u520['nstar_rs']:4.0f})  , sigma_prec={sig_p:.1f} kBT: n_req={n_req:5.1f}, dG_bare={dG_req:5.2f} kBT => N_tot >= {N_tot:.2e}")
        assert N_tot > 1e17


# ==============================================================================
# PILLAR II: ZERO-GRAVITY JMAK CLOSURE ON WÖHLER & SCHILLING (2022)
# ==============================================================================
def verify_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR II: ZERO-GRAVITY JMAK CLOSURE ON WÖHLER & SCHILLING (2022)")
    print("=" * 78)

    ws0 = DATA["ws2022_nuc0"]["series"]
    ws3 = DATA["ws2022_nuc3"]["series"]
    k_dom = 5e-4  # WS Appendix B: kappa_domain = 5e-4 sigma^-2 tau_L^-1

    # 1. Algebraic inversion of nuc0 -> nuc3 + Table I provenance cross-check
    print("\n1. Algebraic Inversion of WS (2022) nuc0 -> nuc3: c_WS(u) & Implied L_dom(u):")
    c_records = []
    for name in ["Sim_AuerMono_2001", "ThisWorkMono_2021", "Sim_FilionMono_2010", "Sim_SchillingMono_2011"]:
        for (u0, lk0), (u3, lk3) in zip(ws0[name], ws3[name]):
            kh, km = 10.0 ** lk0, 10.0 ** lk3
            if km > 1.05 * kh:
                c_ws = kh * (((4.0 * math.pi / 3.0) * k_dom) / (km - kh)) ** 4
                L_dom = (c_ws / k_dom) ** (1.0 / 3.0)
                phi_ws = 0.494 + 0.051 * u0
                c_records.append((u0, phi_ws, name, lk0, lk3, c_ws, L_dom))
    c_records.sort()
    for u0, phi_ws, name, lk0, lk3, c_ws, L_dom in c_records:
        print(f"   u={u0:.4f} (phi_WS={phi_ws:.4f}) {name:22s}: logk0={lk0:6.2f} -> logk3={lk3:6.2f} | c_WS={c_ws:.4f} sig/tauL | L_dom={L_dom:5.2f} sig")

    u_520, c_520, L_low = c_records[0][0], c_records[0][5], c_records[0][6]
    L_high = c_records[-1][6]
    assert abs(c_520 - 0.1089) < 0.005 and abs(L_low - 6.02) < 0.15 and abs(L_high - 17.81) < 0.3

    # Verify CS+Speedy exact EOS driving force vs Filion et al. (2010) Table I
    fil_tab1 = [(0.5214, 0.34), (0.5284, 0.44), (0.5316, 0.48), (0.5348, 0.53),
                (0.5352, 0.54), (0.5381, 0.58), (0.5414, 0.63), (0.5478, 0.74), (0.5572, 0.90)]
    max_dmu_err = max(abs(beta_dmu_hs(et) - dm) for et, dm in fil_tab1)
    assert max_dmu_err < 0.015

    # Anchored power-law extrapolation below u_520 = 0.5148 (exact continuity at u_520, direct c_WS interp above u_520!)
    u_arr = np.array([r[0] for r in c_records])
    c_arr = np.array([r[5] for r in c_records])
    m_anch = (u_arr > u_520) & (u_arr <= 0.85)
    beta_anch = float(np.sum(np.log(u_arr[m_anch] / u_520) * np.log(c_arr[m_anch] / c_520)) /
                      np.sum(np.log(u_arr[m_anch] / u_520) ** 2))
    print(f"   Anchored low-u power law (u<=0.85, anchored at u0={u_520:.4f}, c0={c_520:.4f}): c_pow(u) = c0*(u/u0)^{beta_anch:.3f}")
    print(f"   Analytic CS+Speedy EOS beta|dmu| cross-check vs Filion (2010) Table I: max |diff| = {max_dmu_err:.4f} kBT")

    def c_wf_of_phi(phi_val):
        return c_520 * (1.0 - math.exp(-beta_dmu_hs(phi_val))) / (1.0 - math.exp(-beta_dmu_hs(0.494 + 0.051 * u_520)))

    def c_pow_of_phi(phi_val):
        u_v = (phi_val - 0.494) / 0.051
        if u_v <= u_520:
            return c_520 * ((u_v / u_520) ** beta_anch)
        return float(np.interp(u_v, u_arr, c_arr))

    # 2. Structural Contradictions in WS nuc3
    print("\n2. Structural Contradictions in WS (2022) nuc3:")
    fm0 = np.array(ws0["Sim_FilionMono_2010"])
    fm3 = np.array(ws3["Sim_FilionMono_2010"])
    har = np.array(ws0["Exp_Harland_1995"])
    he2 = np.array(ws0["Exp_He215_1996"])
    he4 = np.array(ws0["Exp_He495_1996"])
    fra = np.array(ws0["Exp_Franke_2014"])
    for idx in [0, 1]:
        u_f = fm3[idx, 0]
        y0_f, y3_f = fm0[idx, 1], fm3[idx, 1]
        y_he2 = float(np.interp(u_f, he2[:, 0], he2[:, 1]))
        y_fra = float(np.interp(u_f, fra[:, 0], fra[:, 1]))
        y_har = float(np.interp(u_f, har[:, 0], har[:, 1])) if u_f >= har[0, 0] else float(har[0, 1])
        print(f"   FilionMono u={u_f:.4f} (phi_WS={0.494+0.051*u_f:.4f}): nuc0={y0_f:.2f} -> nuc3={y3_f:.2f} (+{y3_f-y0_f:.2f} dec); "
              f"overshoots He215 ({y_he2:.2f}) by {y3_f-y_he2:+.2f}, Franke ({y_fra:.2f}) by {y3_f-y_fra:+.2f}, Harland ({y_har:.2f}) by {y3_f-y_har:+.2f} dec")
        assert y3_f - y_he2 > 1.8 and y3_f - y_fra > 2.0

    y_he2_m = float(np.interp(0.55, he2[:, 0], he2[:, 1]))
    y_he4_m = float(np.interp(0.55, he4[:, 0], he4[:, 1]))
    split_he = y_he4_m - y_he2_m
    print(f"   Size-invariance failure at u=0.55 (phi_WS=0.5221): He495={y_he4_m:.2f} vs He215={y_he2_m:.2f} => split = {split_he:+.2f} dec")
    assert split_he > 2.3

    # 3. Zero-gravity finite-time bounds at phi = 0.520 (upper bound c=0.1089 gives valid conservative bounds!)
    print("\n3. Zero-Gravity, Infinite-Cell-Valid Finite-Time Bounds at phi = 0.520 (upper-bound c = 0.1089 sig/tauL):")
    for sig_nm in [400, 900]:
        tL = tau_L_physical(0.520, sig_nm * 1e-9, eta_sol=1.5e-3)
        print(f"   sigma={sig_nm} nm (eta_sol=1.5 mPa s): tau_L = {tL:.2f} s")
        for days in [1.0, 7.0, 30.0]:
            t_obs = days * 86400.0 / tL
            k_hom_min = (3.0 * math.log(1.0 / 0.90)) / (math.pi * (c_520 ** 3) * (t_obs ** 4))
            B_max_ws = 1.0 + (4.0 * math.pi / 3.0) * k_dom * (c_520 ** 2) * (t_obs ** 3)
            B_max_10 = 1.0 + (4.0 * math.pi / 3.0) * ((c_520 * t_obs / 10.0) ** 3)
            print(f"     t_obs={days:4.0f} d ({t_obs:7.1f} tau_L): k_hom >= {k_hom_min:.2e} (log10={math.log10(k_hom_min):6.2f}) | "
                  f"log10(B_max): L=6.02sig -> {math.log10(B_max_ws):.2f} dec, L=10sig -> {math.log10(B_max_10):.2f} dec")
            if sig_nm == 900 and days == 7.0:
                assert math.log10(k_hom_min) > -13.0 and math.log10(B_max_ws) < 6.5

    # 4. Low-phi growth speed c(phi), corrected inequality direction, and FULL self-consistent dphi propagation!
    print("\n4. Low-phi Growth Speed c(phi), Corrected Inequality Direction & Self-Consistent dphi Propagation:")
    lowest_exp = [
        ("Exp_He495_1996",   ws0["Exp_He495_1996"][0],   900e-9, 0.0000),
        ("Exp_Franke_2014",  ws0["Exp_Franke_2014"][0],  400e-9, 0.0112),
        ("Exp_Schoepe_2006", ws0["Exp_Schoepe_2006"][0], 400e-9, 0.0000),
    ]
    for ename, (u_e, lk_e), sig_m, dphi_comp in lowest_exp:
        phi_ws = 0.494 + 0.051 * u_e
        c_wf0 = c_wf_of_phi(phi_ws)
        c_pow0 = c_pow_of_phi(phi_ws)
        c_floor = 0.01
        assert c_floor < c_pow0 < c_wf0 < c_520
        print(f"\n   === {ename} (u={u_e:.4f}, phi_WS={phi_ws:.4f}, logk_exp={lk_e:.2f}, rep. sigma={sig_m*1e9:.0f} nm) ===")
        print(f"   Nominal growth speeds [sig/tauL]: c_520={c_520:.4f} (upper bound), c_WF={c_wf0:.4f}, c_pow={c_pow0:.4f}, c_floor={c_floor:.4f}")
        print(f"   Fourth-root shortfall change vs c_520 (fixed k_dom): WF={-0.25*math.log10(c_520/c_wf0):+.3f}, "
              f"pow={-0.25*math.log10(c_520/c_pow0):+.3f}, floor={-0.25*math.log10(c_520/c_floor):+.3f} dec")
        print(f"   Filling-time t* multiplier vs c_520: WF={(c_520/c_wf0)**0.75:.2f}x, pow={(c_520/c_pow0)**0.75:.2f}x, floor={(c_520/c_floor)**0.75:.2f}x")

        for mname, fn in [("GD24(Tolman)", log10_J_gd24_tauL), ("dJ25(0%)", lambda x: log10_J_dj25(x, "0"))]:
            lk_h0 = fn(phi_ws)
            kh0 = 10.0 ** lk_h0
            tL0 = tau_L_physical(phi_ws, sig_m, eta_sol=1.5e-3)
            sfs_kdom = []
            tstars_yr = []
            for cv in [c_520, c_wf0, c_pow0, c_floor]:
                km_imp = math.exp(-math.pi / 3.0) * (kh0 + (4.0 * math.pi / 3.0) * ((kh0 / cv) ** 0.25) * k_dom)
                sfs_kdom.append(lk_e - math.log10(km_imp))
                tstars_yr.append(((cv ** 3 * kh0) ** (-0.25)) * tL0 / (365.25 * 86400.0))
            assert sfs_kdom[0] > sfs_kdom[1] > sfs_kdom[2] > sfs_kdom[3]
            assert tstars_yr[0] < tstars_yr[1] < tstars_yr[2] < tstars_yr[3]
            sf_L_wf = lk_e - math.log10(math.exp(-math.pi / 3.0) * (kh0 + (4.0 * math.pi / 3.0) * (kh0 ** 0.25) * (c_wf0 ** 0.75) / (L_low ** 3)))
            sf_L_pow = lk_e - math.log10(math.exp(-math.pi / 3.0) * (kh0 + (4.0 * math.pi / 3.0) * (kh0 ** 0.25) * (c_pow0 ** 0.75) / (L_low ** 3)))
            assert sf_L_pow > sf_L_wf > sfs_kdom[0]

            print(f"   [{mname:12s}] Nominal phi={phi_ws:.4f} (logk_hom={lk_h0:6.2f}):")
            print(f"     fixed k_dom shortfalls (c520 / cWF / cpow / c=0.01): {sfs_kdom[0]:+.2f} / {sfs_kdom[1]:+.2f} / {sfs_kdom[2]:+.2f} / {sfs_kdom[3]:+.2f} dec")
            print(f"     filling times t* [yr]  (c520 / cWF / cpow / c=0.01): {tstars_yr[0]:.2e} / {tstars_yr[1]:.2e} / {tstars_yr[2]:.2e} / {tstars_yr[3]:.2e}")
            print(f"     fixed L_dom=6.02sig shortfalls (cWF / cpow):         {sf_L_wf:+.2f} / {sf_L_pow:+.2f} dec")

            # Propagate dphi self-consistently through kappa_hom(phi_eval), tau_L(phi_eval), AND c_WF(phi_eval), c_pow(phi_eval)!
            dphi_list = [0.0, 0.0025, 0.0050, 0.0100] + ([dphi_comp] if dphi_comp > 0 else [])
            for dphi in dphi_list:
                ph_e = phi_ws + dphi
                c_wf_e = c_wf_of_phi(ph_e)
                c_pow_e = c_pow_of_phi(ph_e)
                lk_h = fn(ph_e)
                kh = 10.0 ** lk_h
                tL = tau_L_physical(ph_e, sig_m, eta_sol=1.5e-3)
                t_wf_yr = ((c_wf_e ** 3 * kh) ** (-0.25)) * tL / (365.25 * 86400.0)
                t_pow_yr = ((c_pow_e ** 3 * kh) ** (-0.25)) * tL / (365.25 * 86400.0)
                sf_wf = lk_e - math.log10(math.exp(-math.pi / 3.0) * (kh + (4.0 * math.pi / 3.0) * ((kh / c_wf_e) ** 0.25) * k_dom))
                sf_pow = lk_e - math.log10(math.exp(-math.pi / 3.0) * (kh + (4.0 * math.pi / 3.0) * ((kh / c_pow_e) ** 0.25) * k_dom))
                print(f"     dphi={dphi:+.4f} (phi={ph_e:.4f}, cWF={c_wf_e:.4f}, cpow={c_pow_e:.4f}): "
                      f"sf(WF/pow)={sf_wf:+.2f}/{sf_pow:+.2f} dec | t*(WF/pow)={t_wf_yr:.2e}/{t_pow_yr:.2e} yr")
                if ename == "Exp_He495_1996" and dphi == 0.0025:
                    assert abs(sf_wf) < 0.30 and t_wf_yr > 3.5
                if ename == "Exp_Franke_2014" and dphi == 0.0025:
                    assert sf_wf < 0.0 and t_wf_yr > 3.2
                if ename == "Exp_Franke_2014" and abs(dphi - 0.0112) < 1e-6:
                    assert sf_wf < -3.0

    # 5. Exact Growth-Speed-Free Finite-Time Ceilings (Zero c(phi) Assumption!), WS Fig.13 & Palberg (2014) Grounding
    print("\n5. Exact Growth-Speed-Free Finite-Time Ceilings (NO c(phi) Assumption!), WS Fig.13 & Palberg (2014) Diameters:")
    # Vector-extracted WS Appendix C Fig. 13 (5% poly seeded EDMD, cal resid 8.9e-16 in u, 3.5e-17 in c):
    ws_fig13 = [(0.40, -0.00061), (0.50, 0.00696), (0.60, 0.01434), (0.80, 0.03274), (1.10, 0.04034), (1.20, 0.03799)]
    print("   WS Appendix C Fig. 13 (5% poly seeded EDMD, vector-extracted mean c [sig/dt]):")
    print("     " + ", ".join(f"u={u:.2f}: {c:+.4f}" for u, c in ws_fig13))
    assert ws_fig13[0][1] <= 0.0 and ws_fig13[1][1] < 0.008 and ws_fig13[4][1] > 0.040

    C_max = 4.0 * ((4.0 * math.pi / 27.0) ** (1.0 / 3.0)) * math.exp(-2.0 / 3.0)
    C_tstar = (4.0 * math.pi / 3.0) * math.exp(-math.pi / 3.0)
    x_avg = brentq(lambda x: (1.0 + 3.0 * x) * math.exp(-x) - 1.0, 0.1, 5.0)
    C_avg = ((math.pi / 3.0) ** (1.0 / 3.0)) * (1.0 - math.exp(-x_avg)) / (x_avg ** (1.0 / 3.0))

    # Actual experimental diameters from Palberg (2014, arXiv:1404.0583, Fig. 1 caption):
    # He495: a = 495 nm -> sigma = 990 nm; Franke 2014: a = 410 nm -> sigma = 820 nm (Schöpe 2006 not in Palberg Fig. 1).
    palberg_diam = {"Exp_He495_1996": 990e-9, "Exp_Franke_2014": 820e-9, "Exp_Schoepe_2006": None}
    for ename, (u_e, lk_e), sig_rep, dphi_comp in lowest_exp:
        phi_ws = 0.494 + 0.051 * u_e
        sig_act = palberg_diam[ename]
        if sig_act is not None:
            d_tight = math.log10(sig_act / sig_rep)
            tstar_mult = (sig_act / sig_rep) ** 3
            diam_note = f"rep. sigma={sig_rep*1e9:.0f} nm; Palberg 2014 actual={sig_act*1e9:.0f} nm => +{d_tight:.3f} dec tighter, t* x{tstar_mult:.2f}"
        else:
            diam_note = f"rep. sigma={sig_rep*1e9:.0f} nm"
        print(f"\n   === {ename} c-FREE finite-time ceiling ({diam_note}) ===")
        for mname, fn in [("GD24(Tolman)", log10_J_gd24_tauL), ("dJ25(0%)", lambda x: log10_J_dj25(x, "0"))]:
            dphi_list = [0.0, 0.0025, 0.0050] + ([dphi_comp] if dphi_comp > 0 else [])
            for dphi in dphi_list:
                ph_e = phi_ws + dphi
                kh = 10.0 ** fn(ph_e)
                tL = tau_L_physical(ph_e, sig_rep, eta_sol=1.5e-3)
                for days in [7.0, 30.0]:
                    t_obs = days * 86400.0 / tL
                    k_inst = kh + C_max * k_dom * (kh ** (1.0 / 3.0)) * (t_obs ** (1.0 / 3.0))
                    k_ts = math.exp(-math.pi / 3.0) * (kh + (4.0 * math.pi / 3.0) * k_dom * (kh ** (1.0 / 3.0)) * (t_obs ** (1.0 / 3.0)))
                    k_avg = kh + C_avg * k_dom * (kh ** (1.0 / 3.0)) * (t_obs ** (1.0 / 3.0))
                    sf_inst = lk_e - math.log10(k_inst)
                    sf_ts = lk_e - math.log10(k_ts)
                    sf_avg = lk_e - math.log10(k_avg)
                    c_opt = (2.0 / (math.pi * kh * (t_obs ** 4))) ** (1.0 / 3.0)
                    print(f"     [{mname:12s}] dphi={dphi:+.4f} ({ph_e:.4f}) t_obs={days:2.0f}d: "
                          f"c-FREE sf(inst/t*<=tobs/avg)={sf_inst:+.2f}/{sf_ts:+.2f}/{sf_avg:+.2f} dec | c_opt={c_opt:.2e} sig/tL")
                    if dphi == 0.0 and ename == "Exp_He495_1996":
                        assert sf_inst > 2.00 and c_opt > 300.0
                    if dphi == 0.0 and ename == "Exp_Franke_2014":
                        assert sf_inst > 1.99 and c_opt > 900.0
                    if dphi == 0.0 and ename == "Exp_Schoepe_2006":
                        assert sf_inst > 7.35 and c_opt > 1e8
                    if dphi == 0.0025 and ename in ("Exp_He495_1996", "Exp_Franke_2014"):
                        assert sf_inst > 0.07
                    if dphi == 0.0050 and ename in ("Exp_He495_1996", "Exp_Franke_2014"):
                        assert sf_inst < 0.0
                    if abs(dphi - 0.0112) < 1e-6 and ename == "Exp_Franke_2014":
                        assert sf_inst < -3.30


# ==============================================================================
# PILLAR III: DEDUPLICATED 8-DATASET PROFILE, EIV & MONTE CARLO CALIBRATION
# ==============================================================================
def verify_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR III: DEDUPLICATED 8-DATASET PROFILE, EIV & MONTE CARLO CALIBRATION")
    print("=" * 78)

    ws0 = DATA["ws2022_nuc0"]["series"]
    fr = DATA["kurten2026_figRates"]["exp_series"]

    datasets_8 = [
        ("Schätzel 1993",      "Exp_Schaetzl_1993", "Exp_Schaetzel_1993"),
        ("He495 (large) 1996", "Exp_He495_1996",    "Exp_He_large_1996"),
        ("Sinn 2001",          "Exp_Sinn_2001",     "Exp_Sinn_2001"),
        ("He215 (small) 1996", "Exp_He215_1996",    "Exp_He_small_1996"),
        ("Harland 1995/97",    "Exp_Harland_1995",  "Exp_Harland_1995"),
        ("Franke 2014",        "Exp_Franke_2014",   "Exp_Franke_2014"),
        ("Schöpe 2006",        "Exp_Schoepe_2006",  None),
        ("Iacopini 2009",      None,                "Exp_Iacopini_2009"),
    ]

    # 1. Deduplication & Point-by-Point Inter-Compilation Audit
    print("\n1. Deduplication (8 Distinct Multi-Point Datasets = 6 Shared + 2 Unique) & Inter-Compilation phi Shifts:")
    taffs_pts = fr["Exp_Taffs_confocal_2013"]
    taffs_rising = sum(1 for p, _ in taffs_pts if p <= 0.555)
    print(f"   Note: Kürten Fig.1 also includes Exp_Taffs_confocal_2013 (5 pts, only {taffs_rising} pt at phi<=0.555 -> excluded from slope fits).")
    assert taffs_rising == 1

    shared_count = 0
    max_franke_dphi = 0.0
    for label, wkey, kkey in datasets_8:
        if wkey and kkey:
            shared_count += 1
            wp = np.array(ws0[wkey])
            w_phi, w_lk = 0.494 + 0.051 * wp[:, 0], wp[:, 1]
            kp = np.array(fr[kkey])
            k_phi, k_lk = kp[:, 0], kp[:, 1] - math.log10(6.0)
            used = set()
            dphis, dlks = [], []
            for i in range(len(w_phi)):
                if w_phi[i] > 0.555:
                    continue
                best_j, best_d = None, 1e9
                for j in range(len(k_phi)):
                    if j in used or abs(k_lk[j] - w_lk[i]) > 0.15:
                        continue
                    d = abs(k_phi[j] - w_phi[i]) / 0.015 + abs(k_lk[j] - w_lk[i]) / 0.15
                    if d < best_d:
                        best_d, best_j = d, j
                if best_j is not None:
                    used.add(best_j)
                    dphis.append(k_phi[best_j] - w_phi[i])
                    dlks.append(k_lk[best_j] - w_lk[i])
            if label == "Franke 2014":
                max_franke_dphi = max(abs(x) for x in dphis)
            print(f"   {label:20s} [SHARED]: {len(dphis):2d} matched rising pts | "
                  f"dphi(Kur-WS) in [{min(dphis):+.4f}, {max(dphis):+.4f}] | max|dlk|={max(abs(x) for x in dlks):.3f}")
        elif wkey:
            wp = np.array(ws0[wkey])
            n_r = int(np.sum(0.494 + 0.051 * wp[:, 0] <= 0.555))
            print(f"   {label:20s} [WS-ONLY]: {n_r:2d} rising pts")
        else:
            kp = np.array(fr[kkey])
            n_r = int(np.sum(kp[:, 0] <= 0.555))
            print(f"   {label:20s} [KUR-ONLY]: {n_r:2d} rising pts")
    assert shared_count == 6 and len(datasets_8) == 8
    assert abs(max_franke_dphi - 0.0112) < 0.0005

    # 2. Naive OLS slopes & minimax residuals on the 8 distinct datasets
    print("\n2. Baseline OLS Slopes & Zero-Error Minimax Residuals on the 8 Distinct Datasets (phi <= 0.555):")
    ws_iac_series = []
    kur_sch_series = []
    for label, wkey, kkey in datasets_8:
        if wkey:
            pts = np.array(ws0[wkey])
            pn_w, lk_w = 0.494 + 0.051 * pts[:, 0], pts[:, 1]
            mw = (pn_w <= 0.555) & (lk_w < 2.0)
            ws_iac_series.append((label, pn_w[mw], lk_w[mw], "WS"))
        if kkey:
            pts = np.array(fr[kkey])
            pn_k, lk_k = pts[:, 0], pts[:, 1] - math.log10(6.0)
            mk = (pn_k <= 0.555) & (lk_k < 2.0)
            kur_sch_series.append((label, pn_k[mk], lk_k[mk], "Kur"))
            if not wkey:
                ws_iac_series.append((label, pn_k[mk], lk_k[mk], "Kur"))
        if not kkey:
            pts = np.array(ws0[wkey])
            pn_w, lk_w = 0.494 + 0.051 * pts[:, 0], pts[:, 1]
            mw = (pn_w <= 0.555) & (lk_w < 2.0)
            kur_sch_series.append((label, pn_w[mw], lk_w[mw], "WS"))

    for label, pn, lk, src_tag in ws_iac_series:
        dphi_0 = np.array([inv_eta_dj25(y, "0") for y in lk]) - pn
        sl_0 = float(linregress(pn, dphi_0).slope)
        r_add = minimize_scalar(lambda dp: 1e6 if np.any(pn + dp <= 0.4925) else float(np.max(np.abs(lk - np.array([log10_J_dj25(x + dp, "0") for x in pn])))),
                                bounds=(-0.03, 0.04), method="bounded")
        r_mul = minimize_scalar(lambda lm: 1e6 if np.any(pn * lm <= 0.4925) else float(np.max(np.abs(lk - np.array([log10_J_dj25(x * lm, "0") for x in pn])))),
                                bounds=(0.94, 1.08), method="bounded")
        print(f"   {label:20s} ({src_tag:3s}, N={len(pn):2d}): dphi={dphi_0.max():+.4f}..{dphi_0.min():+.4f}, OLS s={sl_0:+.3f}, minimax(add/mul)={r_add.fun:.2f}/{r_mul.fun:.2f} dec")
        assert sl_0 < -0.35

    # 3. Vectorized Profile-Likelihood EIV Chi2 & 1-dof LRT + Monte Carlo Calibration
    p0_dj = DATA["dj2025_table_s1"]["0"]
    LN_A0, B0, ETA_F0 = p0_dj["ln_a"], p0_dj["b"], p0_dj["eta_F"]

    def solve_pooled_eiv_fixed_s(all_x, all_y, ds_idx, n_ds, s_val, sp, sy, n_outer=10):
        """Vectorized Newton + Envelope-Theorem profile-likelihood EIV solver for dJ25-0%."""
        phi_ref = 0.530
        one_plus_s = 1.0 + s_val
        inv_sp2 = 1.0 / ((sp * one_plus_s) ** 2)
        inv_sy2 = 1.0 / (sy ** 2)
        denom = np.maximum(0.05, LN_A0 - LN10 * all_y)
        et0 = np.clip(ETA_F0 + np.sqrt(B0 / denom), ETA_F0 + 0.002, 0.585)
        diff0 = et0 - phi_ref - one_plus_s * (all_x - phi_ref)
        counts = np.bincount(ds_idx, minlength=n_ds).astype(float)
        dp = np.bincount(ds_idx, weights=diff0, minlength=n_ds) / counts
        et = et0.copy()

        for _ in range(n_outer):
            et_nom = phi_ref + dp[ds_idx] + one_plus_s * (all_x - phi_ref)
            for _ in range(10):
                u = et - ETA_F0
                f = (LN_A0 - B0 / (u * u)) / LN10
                fp = (2.0 * B0 / LN10) / (u ** 3)
                fpp = (-6.0 * B0 / LN10) / (u ** 4)
                rx = et - et_nom
                ry = f - all_y
                grad = rx * inv_sp2 + ry * fp * inv_sy2
                hess = inv_sp2 + (fp * fp + np.maximum(0.0, ry * fpp)) * inv_sy2
                step = np.clip(grad / hess, -0.005, 0.005)
                et_new = np.clip(et - step, ETA_F0 + 0.0005, 0.595)
                if np.max(np.abs(et_new - et)) < 1e-10:
                    et = et_new
                    break
                et = et_new
            u = et - ETA_F0
            f = (LN_A0 - B0 / (u * u)) / LN10
            fp = (2.0 * B0 / LN10) / (u ** 3)
            fpp = (-6.0 * B0 / LN10) / (u ** 4)
            rx = et - et_nom
            ry = f - all_y
            hess_et = inv_sp2 + (fp * fp + np.maximum(0.0, ry * fpp)) * inv_sy2
            g_dp = -np.bincount(ds_idx, weights=rx, minlength=n_ds)
            h_dp = np.bincount(ds_idx, weights=np.maximum(1e-6, 1.0 - inv_sp2 / hess_et), minlength=n_ds)
            ddp = np.clip(g_dp / h_dp, -0.015, 0.015)
            dp = np.clip(dp - ddp, -0.06, 0.06)
            if np.max(np.abs(ddp)) < 1e-9:
                break

        et_nom = phi_ref + dp[ds_idx] + one_plus_s * (all_x - phi_ref)
        u = et - ETA_F0
        f = (LN_A0 - B0 / (u * u)) / LN10
        chi2_pts = ((et - et_nom) ** 2) * inv_sp2 + ((f - all_y) ** 2) * inv_sy2
        return float(np.sum(chi2_pts)), dp, et, np.bincount(ds_idx, weights=chi2_pts, minlength=n_ds)

    def eiv_chi2_mul(pn, lk, sig_phi, sig_y):
        et0_arr = [inv_eta_dj25(y) for y in lk]

        def obj(lam):
            tot = 0.0
            for x, y, et0 in zip(pn, lk, et0_arr):
                et_nom = lam * x
                lo = max(0.4922, min(et_nom, et0) - 6.0 * sig_phi - 0.005)
                hi = min(0.585, max(et_nom, et0) + 6.0 * sig_phi + 0.005)
                if lo >= hi:
                    lo, hi = 0.4922, 0.585
                res = minimize_scalar(
                    lambda et: ((et / lam - x) / sig_phi) ** 2 + ((log10_J_dj25(et) - y) / sig_y) ** 2,
                    bounds=(lo, hi), method="bounded", options={"xatol": 1e-6}
                )
                tot += res.fun
            return tot

        r = minimize_scalar(obj, bounds=(0.94, 1.08), method="bounded", options={"xatol": 1e-5})
        return float(r.fun), float(r.x)

    def eiv_chi2_generic(pn, lk, s_val, sig_phi, sig_y, sim_fn, inv_fn, eta_lo, eta_hi):
        phi_ref = 0.530
        one_plus_s = 1.0 + s_val
        et0_arr = [inv_fn(y) for y in lk]

        def obj(dp):
            tot = 0.0
            for x, y, et0 in zip(pn, lk, et0_arr):
                et_nom = phi_ref + dp + one_plus_s * (x - phi_ref)
                lo = max(eta_lo, min(et_nom, et0) - 6.0 * sig_phi * one_plus_s - 0.005)
                hi = min(eta_hi, max(et_nom, et0) + 6.0 * sig_phi * one_plus_s + 0.005)
                if lo >= hi:
                    lo, hi = eta_lo, eta_hi
                res = minimize_scalar(
                    lambda et: (((phi_ref + (et - phi_ref - dp) / one_plus_s) - x) / sig_phi) ** 2 + ((sim_fn(et) - y) / sig_y) ** 2,
                    bounds=(lo, hi), method="bounded", options={"xatol": 1e-6}
                )
                tot += res.fun
            return tot

        r = minimize_scalar(obj, bounds=(-0.03, 0.04), method="bounded", options={"xatol": 1e-5})
        return float(r.fun), float(r.x)

    def pack_series(s_list):
        ax = np.concatenate([pn for _, pn, _, _ in s_list])
        ay = np.concatenate([lk for _, _, lk, _ in s_list])
        di = np.concatenate([np.full(len(pn), k, dtype=int) for k, (_, pn, _, _) in enumerate(s_list)])
        return ax, ay, di, len(s_list)

    # Cross-check vectorized solver against generic scalar solver on WS+Iacopini at (0.003, 1.3):
    ax_chk, ay_chk, di_chk, nd_chk = pack_series(ws_iac_series)
    c2_vec_chk = solve_pooled_eiv_fixed_s(ax_chk, ay_chk, di_chk, nd_chk, 0.0, 0.003, 1.3)[0]
    c2_sca_chk = sum(eiv_chi2_generic(pn, lk, 0.0, 0.003, 1.3, log10_J_dj25, inv_eta_dj25, 0.4922, 0.585)[0] for _, pn, lk, _ in ws_iac_series)
    assert abs(c2_vec_chk - c2_sca_chk) < 1e-4

    print("\n3. Profile-Likelihood Errors-In-Variables (EIV) Chi2 & 1-dof Directional LRT (Request 2):")
    kur_only_7 = [t for t in kur_sch_series if t[0] != "Schöpe 2006"]
    no_fs_6 = [t for t in ws_iac_series if t[0] not in ("Franke 2014", "Schöpe 2006")]

    pooled_slopes_8 = []
    pooled_slopes_kur7 = []
    pooled_slopes_nofs6 = []
    for scen_lbl, sp, sy in [
        ("Optimistic (0.001, 0.5)", 0.001, 0.5),
        ("Moderate   (0.002, 1.0)", 0.002, 1.0),
        ("Large      (0.003, 1.3)", 0.003, 1.3),
        ("Extreme    (0.005, 1.5)", 0.005, 1.5),
    ]:
        print(f"\n   --- Error Tier: {scen_lbl} [sig_phi={sp}, sig_logJ={sy} dec] ---")
        for set_lbl, s_list in [
            ("WS+Iacopini (8 distinct)", ws_iac_series),
            ("Kurten+Schoepe (8 distinct)", kur_sch_series),
            ("Kurten-only (7, no Schoepe)", kur_only_7),
            ("No Franke/Schoepe (6 ds)", no_fs_6),
        ]:
            ax, ay, di, nd = pack_series(s_list)
            c2_add, _, _, per_ds_add = solve_pooled_eiv_fixed_s(ax, ay, di, nd, 0.0, sp, sy)
            c2_mul = 0.0
            dof = 0
            indiv = []
            for k, (lbl, pn, lk, _) in enumerate(s_list):
                ca = float(per_ds_add[k])
                cm, _ = eiv_chi2_mul(pn, lk, sp, sy)
                c2_mul += cm
                dof += len(pn) - 1
                indiv.append((lbl, len(pn), ca, cm))
            r_comm = minimize_scalar(
                lambda s: solve_pooled_eiv_fixed_s(ax, ay, di, nd, s, sp, sy)[0],
                bounds=(-0.90, 0.10), method="bounded", options={"xatol": 1e-4}
            )
            s_hat, c2_lin = float(r_comm.x), float(r_comm.fun)
            dlrt_add = c2_add - c2_lin
            z_add = math.sqrt(max(0.0, dlrt_add))
            p_add = float(chi2.sf(dlrt_add, df=1))
            print(f"     {set_lbl:28s} (dof={dof:2d}): omni_add={c2_add:6.2f} (p={chi2.sf(c2_add,dof):.2e}), omni_mul={c2_mul:6.2f} | "
                  f"s_EIV={s_hat:+.3f}, lin={c2_lin:5.2f} | LRT_1(add)={dlrt_add:6.2f} (z={z_add:5.2f}, p={p_add:.2e})")
            if set_lbl == "WS+Iacopini (8 distinct)":
                pooled_slopes_8.append(s_hat)
                if sp in (0.002, 0.003, 0.005):
                    n_pass = sum(1 for _, Np, ca, _ in indiv if chi2.sf(ca, Np - 1) > 0.05)
                    print(f"       Individual WS+Iacopini datasets passing omni_add (p>0.05): {n_pass}/8")
                    for lbl, Np, ca, cm in indiv:
                        print(f"         {lbl:20s} (N={Np:2d}): add={ca:6.2f} (p={chi2.sf(ca,Np-1):.2e}), mul={cm:6.2f} (p={chi2.sf(cm,Np-1):.2e})")
                    if sp == 0.003:
                        assert n_pass == 6
                    if sp == 0.005:
                        assert chi2.sf(c2_add, dof) > 0.40 and dlrt_add > 35.0 and z_add > 5.8
            if set_lbl == "Kurten-only (7, no Schoepe)":
                pooled_slopes_kur7.append(s_hat)
                if sp == 0.003:
                    assert all(chi2.sf(ca, Np - 1) > 0.10 for _, Np, ca, _ in indiv)
                    assert chi2.sf(c2_add, dof) > 0.20 and z_add > 6.0
            if set_lbl == "No Franke/Schoepe (6 ds)":
                pooled_slopes_nofs6.append(s_hat)
                if sp == 0.005:
                    assert z_add > 3.5

    # Cross-check under GD24 Tolman-CNT curve
    gd_series = []
    for lbl, pn, lk, src_tag in ws_iac_series:
        mg = lk <= -6.0
        if int(np.sum(mg)) >= 2:
            gd_series.append((lbl, pn[mg], lk[mg], src_tag))
    print("\n   --- Reference-Model Cross-Check: GD24 Tolman-CNT Curve (8 distinct datasets, logk <= -6.0) ---")
    for sp, sy in [(0.002, 1.0), (0.003, 1.3), (0.005, 1.5)]:
        dof_g = sum(len(pn) - 1 for _, pn, _, _ in gd_series)
        c2_g0 = sum(eiv_chi2_generic(pn, lk, 0.0, sp, sy, log10_J_gd24_tauL, inv_eta_gd24_tauL, 0.510, 0.545)[0] for _, pn, lk, _ in gd_series)
        rg = minimize_scalar(
            lambda s: sum(eiv_chi2_generic(pn, lk, s, sp, sy, log10_J_gd24_tauL, inv_eta_gd24_tauL, 0.510, 0.545)[0] for _, pn, lk, _ in gd_series),
            bounds=(-0.90, 0.10), method="bounded", options={"xatol": 1e-4}
        )
        dl_g = c2_g0 - float(rg.fun)
        print(f"     GD24 [{sp},{sy}] (dof={dof_g}): omni_add={c2_g0:5.2f} (p={chi2.sf(c2_g0,dof_g):.2e}), s_EIV={rg.x:+.3f}, "
              f"LRT_1={dl_g:5.2f} (z={math.sqrt(max(0.0, dl_g)):.2f}, p={chi2.sf(dl_g,1):.2e})")
        assert dl_g > 9.0

    # 3b. Parametric Monte Carlo Null (s=0) & Alternative Calibration of Nonlinear EIV Profile-Chi2
    print("\n   --- Parametric Monte Carlo Calibration of Nonlinear EIV (500 NULL s=0 + 200 ALT draws, seed=20260543) ---")
    rng = np.random.default_rng(20260543)
    N_MC_NULL, N_MC_ALT = 500, 200
    bartlett_map = {}
    for sp, sy in [(0.003, 1.3), (0.005, 1.5)]:
        c0_obs, dp0_hat, et0_hat, _ = solve_pooled_eiv_fixed_s(ax_chk, ay_chk, di_chk, nd_chk, 0.0, sp, sy)
        r_obs = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(ax_chk, ay_chk, di_chk, nd_chk, s, sp, sy)[0],
                                bounds=(-0.90, 0.10), method="bounded", options={"xatol": 1e-4})
        lrt_obs = c0_obs - float(r_obs.fun)
        s_alt = float(r_obs.x)

        phi_true_0 = et0_hat - dp0_hat[di_chk]
        y_true_0 = (LN_A0 - B0 / ((et0_hat - ETA_F0) ** 2)) / LN10
        mc_omni = np.empty(N_MC_NULL)
        mc_s = np.empty(N_MC_NULL)
        mc_lrt = np.empty(N_MC_NULL)
        for m in range(N_MC_NULL):
            xs = phi_true_0 + rng.normal(0.0, sp, size=len(ax_chk))
            ys = y_true_0 + rng.normal(0.0, sy, size=len(ay_chk))
            c0_s = solve_pooled_eiv_fixed_s(xs, ys, di_chk, nd_chk, 0.0, sp, sy)[0]
            r_s = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(xs, ys, di_chk, nd_chk, s, sp, sy)[0],
                                  bounds=(-0.85, 0.85), method="bounded", options={"xatol": 1e-3})
            mc_omni[m] = c0_s
            mc_s[m] = r_s.x
            mc_lrt[m] = max(0.0, c0_s - r_s.fun)

        _, dpA, etA, _ = solve_pooled_eiv_fixed_s(ax_chk, ay_chk, di_chk, nd_chk, s_alt, sp, sy)
        phi_true_A = 0.530 + (etA - 0.530 - dpA[di_chk]) / (1.0 + s_alt)
        y_true_A = (LN_A0 - B0 / ((etA - ETA_F0) ** 2)) / LN10
        mc_s_alt = np.empty(N_MC_ALT)
        for m in range(N_MC_ALT):
            xs = phi_true_A + rng.normal(0.0, sp, size=len(ax_chk))
            ys = y_true_A + rng.normal(0.0, sy, size=len(ay_chk))
            r_s = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(xs, ys, di_chk, nd_chk, s, sp, sy)[0],
                                  bounds=(-0.92, 0.20), method="bounded", options={"xatol": 1e-3})
            mc_s_alt[m] = r_s.x

        bartlett = float(mc_lrt.mean())
        bartlett_map[(sp, sy)] = bartlett
        lrt_bart = lrt_obs / bartlett
        print(f"     MC [{sp},{sy}]: NULL omni(48)={mc_omni.mean():.2f}+/-{mc_omni.std():.2f} | "
              f"NULL s_EIV={mc_s.mean():+.4f} (q05..q95=[{np.quantile(mc_s,0.05):+.3f},{np.quantile(mc_s,0.95):+.3f}]) | "
              f"NULL LRT_1 mean={bartlett:.3f}, q95={np.quantile(mc_lrt,0.95):.2f}, max={mc_lrt.max():.2f} vs obs={lrt_obs:.2f}")
        print(f"       => Bartlett-scaled LRT_1={lrt_bart:.2f} (z={math.sqrt(lrt_bart):.2f}, p={chi2.sf(lrt_bart,1):.2e}); "
              f"ALT s_EIV(true {s_alt:.3f})={mc_s_alt.mean():+.4f}+/-{mc_s_alt.std():.4f} (bias={mc_s_alt.mean()-s_alt:+.4f})")
        # Assert: no negative Neyman-Scott curvature bias under null, and observed LRT_1 >> max of 500 null draws!
        assert mc_s.mean() > -0.02 and lrt_obs > 3.0 * mc_lrt.max() and abs(mc_s_alt.mean() - s_alt) < 0.02

    # 3c. Full 8-Fold Leave-One-Dataset-Out (LODO) EIV Jackknife & 28-Pair Leave-Two-Datasets-Out (LTDO) Matrix
    print("\n   --- Full 8-Fold Leave-One-Dataset-Out (LODO) & 28-Pair Leave-Two-Datasets-Out (LTDO) EIV Jackknife ---")

    def fit_eiv_subset(s_list, sp, sy):
        ax_s, ay_s, di_s, nd_s = pack_series(s_list)
        c0_s = solve_pooled_eiv_fixed_s(ax_s, ay_s, di_s, nd_s, 0.0, sp, sy)[0]
        r_s = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(ax_s, ay_s, di_s, nd_s, s, sp, sy)[0],
                              bounds=(-0.90, 0.10), method="bounded", options={"xatol": 1e-4})
        dl_s = max(0.0, c0_s - float(r_s.fun))
        return float(r_s.x), dl_s, math.sqrt(dl_s), float(chi2.sf(dl_s, 1))

    for cname, series_8 in [("WS+Iacopini", ws_iac_series), ("Kurten+Schoepe", kur_sch_series)]:
        for sp, sy in [(0.003, 1.3), (0.005, 1.5)]:
            b_full = bartlett_map[(sp, sy)]
            print(f"     [{cname:14s}] Tier ({sp}, {sy}) [full-sample b_MC={b_full:.3f}]:")
            lodo_rows = []
            for k in range(len(series_8)):
                sub = [series_8[j] for j in range(len(series_8)) if j != k]
                sh, dl, z_as, p_as = fit_eiv_subset(sub, sp, sy)
                zb = math.sqrt(dl / b_full)
                lodo_rows.append((series_8[k][0], sh, dl, z_as, zb, p_as))
                if cname == "WS+Iacopini":
                    print(f"       LODO omit {series_8[k][0]:20s}: s_EIV={sh:+.3f}, dchi2_1={dl:6.2f}, z={z_as:5.2f}, z_Bart(full)={zb:5.2f} (p={p_as:.2e})")
            if cname == "Kurten+Schoepe":
                w_lodo = min(lodo_rows, key=lambda r: r[2])
                print(f"       LODO (8 folds): s_EIV in [{min(r[1] for r in lodo_rows):+.3f}, {max(r[1] for r in lodo_rows):+.3f}], "
                      f"min dchi2_1={w_lodo[2]:.2f} (omit {w_lodo[0]}: z={w_lodo[3]:.2f}, z_Bart(full)={w_lodo[4]:.2f})")

            ltdo_rows = []
            for i, j in itertools.combinations(range(len(series_8)), 2):
                sub = [series_8[m] for m in range(len(series_8)) if m not in (i, j)]
                sh, dl, z_as, p_as = fit_eiv_subset(sub, sp, sy)
                zb = math.sqrt(dl / b_full)
                ltdo_rows.append((dl, series_8[i][0], series_8[j][0], sh, z_as, zb, p_as))
            ltdo_rows.sort()
            w0, w1, w2 = ltdo_rows[0], ltdo_rows[1], ltdo_rows[2]
            print(f"       LTDO (all 28 pairs): s_EIV in [{min(r[3] for r in ltdo_rows):+.3f}, {max(r[3] for r in ltdo_rows):+.3f}]; worst 3 pairs:")
            for wr in (w0, w1, w2):
                print(f"         omit ({wr[1]} + {wr[2]}): s_EIV={wr[3]:+.3f}, dchi2_1={wr[0]:6.2f}, z={wr[4]:5.2f}, z_Bart(full)={wr[5]:5.2f} (p={wr[6]:.2e})")
            if cname == "WS+Iacopini" and sp == 0.003:
                assert min(r[3] for r in lodo_rows) > 7.0 and w0[4] > 5.3
            if cname == "WS+Iacopini" and sp == 0.005:
                assert min(r[3] for r in lodo_rows) > 5.1 and w0[4] > 3.8
            if cname == "Kurten+Schoepe" and sp == 0.005:
                assert min(r[3] for r in lodo_rows) > 4.5 and w0[4] > 4.0

    # Dedicated subset-specific MC Bartlett calibration on the absolute worst-case 6-dataset LTDO subset (No Franke/Schope):
    print("     --- Subset-Specific MC Null Calibration on Worst-Case 6-Dataset LTDO Subset (No Franke/Schope, 200 draws, seed=20260544) ---")
    rng_sub = np.random.default_rng(20260544)
    ax_nf, ay_nf, di_nf, nd_nf = pack_series(no_fs_6)
    N_MC_SUB = 200
    for sp, sy in [(0.003, 1.3), (0.005, 1.5)]:
        c0_nf, dp0_nf, et0_nf, _ = solve_pooled_eiv_fixed_s(ax_nf, ay_nf, di_nf, nd_nf, 0.0, sp, sy)
        r_nf = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(ax_nf, ay_nf, di_nf, nd_nf, s, sp, sy)[0],
                               bounds=(-0.90, 0.10), method="bounded", options={"xatol": 1e-4})
        lrt_nf = c0_nf - float(r_nf.fun)
        phi_t = et0_nf - dp0_nf[di_nf]
        y_t = (LN_A0 - B0 / ((et0_nf - ETA_F0) ** 2)) / LN10
        sub_lrt = np.empty(N_MC_SUB)
        sub_s = np.empty(N_MC_SUB)
        for m in range(N_MC_SUB):
            xs = phi_t + rng_sub.normal(0.0, sp, size=len(ax_nf))
            ys = y_t + rng_sub.normal(0.0, sy, size=len(ay_nf))
            c0_m = solve_pooled_eiv_fixed_s(xs, ys, di_nf, nd_nf, 0.0, sp, sy)[0]
            r_m = minimize_scalar(lambda s: solve_pooled_eiv_fixed_s(xs, ys, di_nf, nd_nf, s, sp, sy)[0],
                                  bounds=(-0.85, 0.85), method="bounded", options={"xatol": 1e-3})
            sub_lrt[m] = max(0.0, c0_m - r_m.fun)
            sub_s[m] = r_m.x
        b_sub = float(sub_lrt.mean())
        lrt_sub_b = lrt_nf / b_sub
        print(f"       Worst LTDO MC [{sp},{sy}]: obs={lrt_nf:.2f}, NULL s={sub_s.mean():+.4f}, b_sub={b_sub:.3f}, "
              f"q95={np.quantile(sub_lrt,0.95):.2f}, max={sub_lrt.max():.2f} => subset-calibrated z={math.sqrt(lrt_sub_b):.2f} (p={chi2.sf(lrt_sub_b,1):.2e})")
        assert sub_s.mean() > -0.02 and lrt_nf > sub_lrt.max() and math.sqrt(lrt_sub_b) > 3.2

    # 4. Coexistence-Width Tension (Corrected Direction!) & Wrong-Sign Polydispersity Check
    print("\n4. Coexistence-Width & Softness Tension (Corrected Direction) + Wrong-Sign Polydispersity:")
    s_pool_lo, s_pool_hi = min(pooled_slopes_8), max(pooled_slopes_8)
    s_k7_lo, s_k7_hi = min(pooled_slopes_kur7), max(pooled_slopes_kur7)
    s_n6_lo, s_n6_hi = min(pooled_slopes_nofs6), max(pooled_slopes_nofs6)
    eta_f_hs, eta_m_hs = 0.492, 0.543
    w_hs = eta_m_hs - eta_f_hs
    narrow_yuk04 = 1.0 - (0.5305 - eta_f_hs) / w_hs
    narrow_pmma = 1.0 - (0.534 - eta_f_hs) / w_hs
    # (a) Density-dependent sigma_eff(phi) on freezing-scaled phi_nom:
    #     d(eta_eff)/d(phi_nom) = 1 + s => mapping HS coexistence [0.492, 0.543] WIDENS nominal width by 1/(1+s)!
    widen_8_lo, widen_8_hi = 1.0 / (1.0 + s_pool_hi), 1.0 / (1.0 + s_pool_lo)
    widen_k7_lo, widen_k7_hi = 1.0 / (1.0 + s_k7_hi), 1.0 / (1.0 + s_k7_lo)
    widen_n6_lo, widen_n6_hi = 1.0 / (1.0 + s_n6_hi), 1.0 / (1.0 + s_n6_lo)
    print(f"   [a] Density-dependent sigma_eff(phi) on freezing-scaled phi (d ln sigma_eff / d ln phi = s/3 in [{s_pool_lo/3:.3f}, {s_pool_hi/3:.3f}]):")
    print(f"       Mapping HS coexistence [0.492, 0.543] requires coexistence-width WIDENING 1/(1+s) = {widen_8_lo:.2f}x..{widen_8_hi:.2f}x "
          f"(Kurten-only: {widen_k7_lo:.2f}x..{widen_k7_hi:.2f}x; no Franke/Schoepe: {widen_n6_lo:.2f}x..{widen_n6_hi:.2f}x)")
    print(f"       -> OPPOSITE in sign to Yukawa (1/kappa*sigma=0.04: -{narrow_yuk04*100:.1f}% narrowing, bDG* +6.2..+6.8 kBT) and PMMA (-{narrow_pmma*100:.1f}% narrowing)!")
    print(f"   [b] Coexistence-width u-rescaling artifact (WS u-mapping ONLY, NOT Kurten original-phi):")
    print(f"       Narrowing w gives s_u = -w: Yukawa -0.245, PMMA -0.176 << observed WS+Iacopini [{s_pool_lo:.3f}, {s_pool_hi:.3f}] (and Kurten-only [{s_k7_lo:.3f}, {s_k7_hi:.3f}] has no u-rescaling).")
    assert widen_8_lo > 2.4 and -s_pool_hi > narrow_yuk04 and -s_pool_hi > narrow_pmma

    lk0_535 = log10_J_dj25(0.535, "0")
    lk4_535 = log10_J_dj25_eff(0.535, "4")
    lk6_535 = log10_J_dj25_eff(0.535, "6")
    print(f"   Wrong-sign polydispersity at eta_eff=0.535 (dJ25): 0%={lk0_535:.2f}, 4%={lk4_535:.2f} ({lk4_535-lk0_535:+.2f} dec), 6%={lk6_535:.2f} ({lk6_535-lk0_535:+.2f} dec)")
    assert lk4_535 < lk0_535 and lk6_535 < lk4_535


def main():
    verify_exact_identities()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    print("\n" + "=" * 78)
    print("ALL IDENTITIES, SENSITIVITY AUDITS, EIV TESTS, MC CALIBRATIONS & ASSERTIONS PASSED (EXIT 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
