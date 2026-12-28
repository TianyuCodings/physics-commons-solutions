#!/usr/bin/env python3
"""
Self-Contained Verification Script for Physics Commons Problem PC-001116:
  "Predicting the nonlinear rheology of entangled branched polymers from molecular architecture"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network, no external files).
Reproduces EVERY quantitative result, table, analytical theorem, bug proof, experimental validation,
phase diagram, and numerical convergence check reported in SOLUTION.md.
"""
import os
# Prevent OpenBLAS/OMP thread-pool contention on high-core-count machines before importing numpy/scipy
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

# =============================================================================
# 0. EMBEDDED VERBATIM EXPERIMENTAL DATASETS (EXACT PROVENANCE)
# =============================================================================
# Extracted directly without modification from RepTate open-source repository
# (https://github.com/jorge-ramirez-upm/RepTate):
#   - pi_lin:      data/PI_LINEAR/PI_*_T-35.tts (8 entangled linear PI melts, -35 C; Auhl et al. 2008)
#   - pi_star:     data/PI_STAR/S6Z*T40.tts     (3 6-arm PI stars, 40 C, normalized G/G0; Fetters/Milner)
#   - pi90k_shear: data/PI_LINEAR/shear/PI90k_*.shear (11 startup shear rates at -35 C; Auhl et al. 2008)
#   - dow_shear:   data/DOW/Non-Linear_Rheology/Start-up_Shear/*.shear (7 startup shear rates, 160 C; Hawke 2015)
#   - dow_uext:    data/DOW/Non-Linear_Rheology/Start-up_extension/*.uext (6 startup uext rates, 160 C; Hawke 2015)
EMBEDDED_EXP_DATA = json.loads(r"""{"pi_lin":[["PI_13.5k",13.5,132603.0,[[0.045338,116.240788,5987.991785],[0.066548,265.915289,8835.146074],[0.097678,513.085624,12875.888514],[0.13301,1059.30855,18512.445266],[0.195217,2283.968607,27287.071451],[0.286536,4830.829821,39999.995859],[0.346353,6714.748269,46490.422404],[0.482162,12231.886925,61804.418026],[0.707706,24309.889741,85990.820518],[1.095265,49995.332931,121399.410068],[1.952144,108374.473329,170808.921887],[3.284931,163288.138734,195347.328276],[7.461988,268660.677465,256849.905235],[16.076203,378249.315303,347651.357962],[42.057823,580522.263371,597831.226605],[286.536471,1348266.418472,2017206.938738]]],["PI_23.4k",23.4,710757.0,[[0.002428,21.118219,1725.591814],[0.005947,109.528244,4368.018494],[0.011269,339.941397,8023.726463],[0.018807,957.658599,13671.408219],[0.032654,2068.624741,20546.757533],[0.052305,6352.754009,35928.140031],[0.082609,13212.93296,51474.135944],[0.128131,31994.199128,76060.587077],[0.222472,56814.126379,97338.482006],[0.356352,103691.292753,119649.64488],[0.711319,165604.952276,135482.418607],[1.515673,218744.568301,148429.4506],[3.26541,285933.890877,176317.244893],[8.260897,382788.896643,240558.507267],[26.123066,547383.110973,415853.163327],[326.541033,1463829.202414,2067199.297254]]],["PI_33.6k",33.6,2276380.0,[[0.001925,149.745089,4574.677241],[0.004001,383.614275,8891.09431],[0.007313,1561.313005,16503.469362],[0.013113,5184.396361,29889.258927],[0.025116,15709.477827,50516.733601],[0.041466,37181.628029,74044.839257],[0.073133,71154.483271,92823.3923],[0.116578,104479.71134,101231.0468],[0.185687,137513.94123,104705.148821],[0.344856,182192.110649,110054.460937],[0.587187,215836.45824,113509.185359],[1.265081,266970.61688,125870.209872],[2.725527,321966.367438,153186.305379],[8.618933,424853.718537,243368.724287],[27.255268,591580.160466,445547.134773],[344.856273,1627958.900842,2470599.958029]]],["PI_94.9k",94.9,109337000.0,[[2e-05,43.473876,2226.353732],[9.5e-05,745.172416,10279.076478],[0.000388,10341.58212,38435.88108],[0.000949,43264.276055,71096.945638],[0.00241,105074.755612,86456.730375],[0.005691,155384.954823,82007.881799],[0.013478,199446.800936,77920.636324],[0.029034,235586.584848,71763.706308],[0.064625,268894.681774,66546.366955],[0.197807,311717.918656,61990.832714],[0.549097,348215.613289,68854.037569],[1.226202,376645.607268,85011.471646],[3.877563,433506.735742,144299.599506],[17.364009,572010.326157,329654.295657],[82.229064,909315.031384,905093.763516],[1771.567227,3463410.268043,8906978.917707]]],["PI_225.9k",225.9,1980820000.0,[[1e-06,44.649875,2189.027976],[7e-06,974.814676,11934.226052],[2e-05,9146.678711,36468.980902],[5.1e-05,40766.619415,71047.676702],[0.000109,92295.901816,87458.934142],[0.000236,142838.114881,82367.820709],[0.000508,181615.838774,72590.587408],[0.000957,207608.24332,67007.141195],[0.002391,245713.898692,57674.973881],[0.005152,271426.791458,52345.467997],[0.014052,299693.80206,44120.865761],[0.056364,330041.201894,36205.260213],[0.24422,359134.183092,39464.65808],[1.375127,401900.337564,73825.187184],[12.435763,518489.931152,250475.722377],[577.22284,1910045.922687,3248716.79172]]],["PI_483.1k",483.1,31214600000.0,[[0.0,21.493473,1317.032582],[0.0,1047.545655,12610.616208],[3e-06,41796.319652,74194.165165],[1.3e-05,132809.110808,89071.67973],[4e-05,195597.34406,69985.867117],[0.00011,230551.194782,55037.313702],[0.000284,268785.341447,46520.59983],[0.000584,282073.127841,39583.997561],[0.001257,299885.755961,33984.889096],[0.002969,317587.31241,28863.546541],[0.007762,333113.832634,24472.374147],[0.024547,348611.991178,21065.538584],[0.077623,362049.860397,21608.204076],[0.29858,376785.251191,30571.42732],[3.878242,445400.350975,135987.360558],[122.641654,1099220.982769,1220689.177697]]],["PI_634.5k",634.5,85456500000.0,[[0.0,144.001857,3702.076276],[1e-06,8120.187782,36044.467518],[2e-06,70283.25447,87998.790964],[8e-06,163393.465387,84505.985733],[2.4e-05,214900.73497,64537.446143],[6.3e-05,249099.591993,47292.233662],[0.0002,277962.585642,38237.422516],[0.00064,303557.350818,31038.056799],[0.002457,327907.922999,23883.720054],[0.007771,343194.533978,19182.765258],[0.029714,355021.354879,17148.127246],[0.077705,366133.648167,18560.0796],[0.245728,377520.42578,26159.236033],[0.83729,386509.149008,44210.146622],[4.389733,445822.260915,134045.386657],[122.900221,1021228.830786,1081301.11495]]],["PI_1131k",1131.0,531562000000.0,[[0.0,3461.390811,22800.761172],[1e-06,132724.455437,97426.890876],[3e-06,228403.253205,65648.309058],[1.3e-05,273010.447452,43460.905906],[3.5e-05,293997.453812,34774.518274],[7.5e-05,309352.776613,29661.269566],[0.000168,324550.755124,25037.114168],[0.000361,335312.087763,21200.745071],[0.000778,344473.017086,17790.230419],[0.001612,350745.74235,15622.585761],[0.003612,359115.787652,13315.53954],[0.009408,366527.172078,11832.261315],[0.043667,376650.507366,13163.903569],[0.184623,386790.559692,20968.134813],[2.655564,437030.958164,110339.549743],[83.976443,993391.945209,1009611.461934]]]],"pi_star":[["S6Z8.1",6,40.7,0.054067,[[0.020506,2.1e-05,0.001109],[0.205064,0.000921,0.010387],[0.579431,0.005738,0.025801],[1.45547,0.023374,0.051976],[3.65595,0.062348,0.082022],[7.96775,0.117947,0.109382],[14.5547,0.153534,0.124334],[26.3027,0.219494,0.143925],[63.096,0.300877,0.169792],[126.281,0.381161,0.173655],[317.2,0.488448,0.170839],[660.697,0.572962,0.154382],[2001.41,0.665873,0.143046],[6606.96,0.739492,0.147262],[26302.7,0.873184,0.21745],[416869.0,1.45288,1.01724]]],["S6Z12",6,59.0,0.313338,[[0.026915,0.001248,0.008455],[0.050119,0.003483,0.015015],[0.090938,0.008692,0.02419],[0.144544,0.01478,0.033106],[0.229088,0.025071,0.04297],[0.501191,0.052747,0.059565],[0.909375,0.075737,0.068866],[1.44544,0.09879,0.0814],[2.29088,0.123756,0.091231],[4.2658,0.163782,0.105247],[9.09375,0.208686,0.11422],[14.4544,0.25212,0.12959],[26.9155,0.311353,0.143599],[57.3776,0.368732,0.14436],[144.126,0.458514,0.144721],[977.876,0.656317,0.117678]]],["S6Z16",6,80.1,5.77382,[[0.000637,0.000443,0.003676],[0.010168,0.024426,0.036246],[0.040174,0.066506,0.056257],[0.100913,0.103692,0.069908],[0.25119,0.144723,0.082773],[0.455767,0.181513,0.093141],[1.0,0.226432,0.105275],[1.61151,0.257997,0.112993],[2.87568,0.303375,0.124359],[5.0273,0.352167,0.133394],[10.1679,0.408784,0.142873],[18.3796,0.467708,0.14846],[39.811,0.551808,0.153097],[79.6775,0.623584,0.144102],[200.141,0.703176,0.125453],[796.775,0.793289,0.1046]]]],"pi90k_shear":[[7.62e-05,8198.29592678306,8088.442093238313,[[26.246,450.51],[35.433,596.36],[49.868,798.23],[68.241,959.53],[93.175,1366.1],[128.61,1600.2],[175.85,1991.6],[242.12,2644.5],[328.08,3298.0],[458.0,4035.3],[620.73,4823.0],[866.79,5636.3],[1175.2,6336.7],[1641.1,7021.6],[2225.0,7585.1],[3108.2,7922.2],[4213.2,8039.7],[5709.9,8108.1],[7977.6,8182.1],[10813.0,8146.0],[15108.0,8130.2],[18693.0,8198.3],[20477.0,8086.6],[28612.0,8123.4],[36492.0,8061.5],[37619.0,8028.2],[38780.0,8029.8]]],[0.0002286,24365.2207068511,23582.873775036354,[[13.123,543.84],[18.372,1029.2],[26.246,1458.4],[36.745,1766.0],[52.493,2578.6],[74.802,3456.1],[104.99,4531.1],[149.6,6020.1],[211.28,7666.4],[299.21,9665.9],[417.97,11832.0],[601.7,14532.0],[841.2,17358.0],[1211.9,19894.0],[1692.2,21875.0],[2437.0,23285.0],[3405.5,23961.0],[4757.8,24265.0],[6852.9,24262.0],[7977.6,24365.0],[9574.7,24299.0],[13791.0,24085.0],[19269.0,23782.0],[27756.0,23429.0],[36492.0,23269.0],[37619.0,23211.0],[38780.0,23201.0]]],[0.0004572,44870.8020844272,42328.538284055496,[[13.123,1444.3],[18.372,1818.3],[24.934,2512.7],[35.433,3698.2],[48.556,4685.8],[68.241,6318.5],[94.487,8393.4],[132.54,10707.0],[183.72,13759.0],[256.56,17353.0],[353.67,21464.0],[486.87,26054.0],[691.59,31189.0],[954.05,35739.0],[1314.9,39765.0],[1866.8,42742.0],[2573.5,44203.0],[3548.5,44803.0],[3988.8,44871.0],[5038.6,44627.0],[6948.7,44373.0],[9581.2,43818.0],[13212.0,42971.0],[18760.0,41876.0],[24401.0,41171.0],[25124.0,41051.0],[25869.0,40988.0]]],[0.000762,68346.7872019394,65502.162285795326,[[1.3123,22.52],[2.6246,103.16],[3.937,281.44],[6.5616,897.47],[9.1862,1444.9],[14.435,2529.7],[20.997,3744.8],[32.808,5560.7],[48.556,8006.6],[72.177,11161.0],[106.3,15124.0],[158.79,20539.0],[237.53,27685.0],[349.73,35401.0],[524.93,44593.0],[789.36,54086.0],[1185.7,61875.0],[1734.2,66514.0],[2606.9,68308.0],[2906.1,68347.0],[3918.6,67739.0],[5889.0,66512.0],[8614.7,65431.0],[12263.0,63994.0],[12601.0,63893.0],[12948.0,63776.0]]],[0.002286,123985.268352184,92746.75635467947,[[1.3123,49.668],[2.6246,487.93],[3.937,1239.8],[5.2493,2083.7],[7.8739,3824.4],[11.811,6489.3],[17.06,9489.3],[24.934,13944.0],[36.745,19308.0],[52.493,26719.0],[76.114,36460.0],[111.55,49153.0],[160.1,63919.0],[232.28,81747.0],[334.64,98848.0],[488.18,114360.0],[710.62,123010.0],[868.75,123990.0],[1010.5,122670.0],[1472.4,114830.0],[2145.6,105210.0],[3127.9,98250.0],[4446.1,91703.0],[6163.3,86850.0],[6320.1,86302.0],[6480.9,85760.0]]],[0.004572,167977.964088719,106692.7428048003,[[1.3123,41.454],[2.6246,1032.4],[3.937,2658.5],[5.2493,4347.5],[7.8739,7889.7],[11.811,12866.0],[15.748,17036.0],[23.622,25926.0],[34.12,36654.0],[48.556,50102.0],[69.553,67678.0],[98.424,87859.0],[141.73,112340.0],[203.41,137370.0],[290.02,157500.0],[417.97,167830.0],[449.47,167980.0],[603.01,162760.0],[848.41,147780.0],[1225.0,130750.0],[1767.7,118630.0],[2551.8,111340.0],[3593.1,105990.0],[4938.9,101000.0],[5061.0,100490.0],[5186.3,100030.0]]],[0.00762,202920.103144353,112679.91761534881,[[1.3123,150.59],[2.6246,1750.4],[3.937,4185.0],[5.2493,6925.1],[7.8739,12089.0],[10.499,17769.0],[14.435,25873.0],[20.997,37938.0],[30.183,53714.0],[41.994,72191.0],[60.367,97312.0],[85.301,126100.0],[120.73,156970.0],[170.6,184090.0],[241.47,200510.0],[276.9,202920.0],[341.86,198810.0],[487.53,179080.0],[678.47,154710.0],[966.52,134740.0],[1376.6,123710.0],[1961.9,119510.0],[2730.9,113360.0],[3712.5,102550.0],[3801.1,101200.0],[3891.7,99740.0]]],[0.02286,288973.973374549,147876.61710369273,[[1.3123,710.23],[2.6246,5609.2],[3.937,13633.0],[5.2493,21934.0],[7.8739,38496.0],[10.499,54828.0],[14.435,78194.0],[19.685,107820.0],[26.246,140560.0],[35.433,179590.0],[48.556,224790.0],[64.304,260290.0],[87.925,285290.0],[106.3,288970.0],[118.11,285510.0],[158.79,256800.0],[215.22,211110.0],[290.02,172010.0],[391.07,153800.0],[530.83,147120.0],[720.46,146190.0],[957.99,149400.0],[1248.0,146710.0],[1273.6,146450.0],[1299.9,146010.0]]],[0.0677,367671.414823791,178657.06190582312,[[0.14771,384.08],[0.29541,2691.9],[0.44312,6280.8],[0.73853,14069.0],[1.0339,21607.0],[1.6248,35154.0],[2.3633,51708.0],[3.6926,80169.0],[5.4651,115260.0],[8.1238,162880.0],[11.964,221040.0],[17.872,289280.0],[26.735,348470.0],[36.262,367670.0],[39.363,366580.0],[59.082,319440.0],[88.845,225040.0],[133.45,158650.0],[195.19,141630.0],[293.42,152380.0],[441.05,164860.0],[662.83,172860.0],[969.61,181120.0],[1380.2,184190.0],[1418.3,183600.0],[1457.3,182200.0]]],[0.1354,467624.465281342,182347.74981852595,[[0.14771,911.59],[0.29541,5975.5],[0.44312,12996.0],[0.59082,20746.0],[0.88623,35983.0],[1.3293,58142.0],[1.9202,86984.0],[2.8064,125540.0],[4.1357,179830.0],[5.9082,242580.0],[8.5669,318080.0],[12.555,398610.0],[18.02,454370.0],[22.156,467620.0],[26.144,462040.0],[37.665,397560.0],[54.946,273640.0],[79.982,174330.0],[113.73,144260.0],[165.73,144710.0],[241.5,158020.0],[352.06,174020.0],[500.43,183990.0],[693.7,189430.0],[711.35,189370.0],[729.44,189650.0]]],[0.3385,619098.717596931,177849.16837466107,[[0.14771,2997.9],[0.29541,15115.0],[0.44312,31737.0],[0.59082,50754.0],[0.73853,69704.0],[1.0339,106130.0],[1.4771,167180.0],[2.0679,237300.0],[2.8064,303930.0],[3.988,381930.0],[5.6128,477500.0],[7.6807,564570.0],[10.782,612170.0],[11.816,619100.0],[14.918,614200.0],[20.826,527120.0],[28.95,384820.0],[40.693,247690.0],[55.685,179570.0],[77.915,158780.0],[109.01,158070.0],[152.58,169860.0],[208.78,182140.0],[279.38,185250.0],[285.74,183910.0],[292.23,183200.0]]]],"dow_shear":[[0.003,822.0,816.0,[[2.5,95.1],[7.5,200.4],[12.5,260.7],[22.5,327.0],[27.5,357.0],[42.5,420.0],[57.5,471.0],[82.5,531.0],[118.0,606.0],[163.0,651.0],[233.0,708.0],[335.0,759.0],[453.0,774.0],[658.0,801.0],[958.0,822.0],[1290.0,816.0],[1620.0,816.0],[1750.0,813.0],[1890.0,813.0]]],[0.01,2110.0,2078.75,[[1.25,240.0],[3.75,467.0],[6.25,595.0],[11.3,788.0],[13.8,862.0],[21.3,1040.0],[28.8,1190.0],[41.3,1370.0],[58.8,1530.0],[81.3,1690.0],[116.0,1840.0],[168.0,2000.0],[226.0,2070.0],[305.0,2110.0],[329.0,2110.0],[479.0,2100.0],[646.0,2090.0],[810.0,2070.0],[874.0,2060.0],[943.0,2050.0]]],[0.03,4530.0,4383.75,[[0.625,471.0],[1.88,951.0],[3.13,1254.0],[5.63,1692.0],[6.88,1869.0],[10.6,2301.0],[14.4,2643.0],[20.6,3030.0],[29.4,3450.0],[40.6,3780.0],[58.1,4170.0],[83.8,4410.0],[113.0,4500.0],[131.0,4530.0],[164.0,4500.0],[239.0,4470.0],[323.0,4410.0],[405.0,4350.0],[437.0,4350.0],[471.0,4350.0]]],[0.1,9460.0,8875.0,[[0.25,845.0],[0.75,1830.0],[1.25,2490.0],[2.25,3480.0],[2.75,3880.0],[4.25,4860.0],[5.75,5590.0],[8.25,6520.0],[11.8,7450.0],[16.3,8280.0],[23.3,8950.0],[33.5,9340.0],[45.3,9460.0],[65.8,9370.0],[95.8,9150.0],[129.0,8940.0],[162.0,8790.0],[175.0,8760.0],[189.0,8730.0]]],[0.3,16950.0,15161.25,[[0.125,1461.0],[0.375,3480.0],[0.625,4860.0],[1.13,6930.0],[1.38,7770.0],[2.13,9720.0],[2.88,11220.0],[4.13,13050.0],[5.88,14730.0],[8.13,15870.0],[11.6,16680.0],[14.6,16950.0],[16.8,16920.0],[22.6,16860.0],[32.9,16380.0],[47.9,15870.0],[64.6,15360.0],[81.0,14970.0],[87.4,14820.0],[94.3,14670.0]]],[1.0,34900.0,27512.5,[[0.063,2870.0],[0.188,8270.0],[0.313,11900.0],[0.563,17100.0],[0.688,19100.0],[1.06,23800.0],[1.44,27100.0],[2.06,30500.0],[2.94,33000.0],[4.06,34300.0],[5.69,34900.0],[5.81,34900.0],[8.38,34400.0],[11.3,33500.0],[16.4,31700.0],[23.9,29500.0],[32.3,27900.0],[40.5,27000.0],[43.7,26800.0],[47.1,26500.0]]],[3.0,53700.0,36787.5,[[0.031,3150.0],[0.094,13050.0],[0.156,20160.0],[0.281,29910.0],[0.344,33600.0],[0.531,41400.0],[0.719,45900.0],[1.03,50100.0],[1.47,52500.0],[2.03,53400.0],[2.28,53700.0],[2.91,53100.0],[4.19,51000.0],[5.66,48000.0],[8.22,43800.0],[12.0,39600.0],[16.2,37200.0],[20.3,36300.0],[21.8,36000.0],[23.6,35700.0]]]],"dow_uext":[[0.001,2620.0,2066.6666666666665,[[11.8,386.0],[14.8,527.0],[18.6,406.0],[29.3,521.0],[36.7,517.0],[46.1,505.0],[72.6,588.0],[91.1,640.0],[114.0,684.0],[144.0,740.0],[226.0,862.0],[284.0,915.0],[356.0,978.0],[447.0,991.0],[704.0,1040.0],[883.0,1060.0],[1110.0,1180.0],[1390.0,1340.0],[1750.0,1600.0],[2190.0,1980.0],[2750.0,2620.0]]],[0.003,8760.0,7410.0,[[6.0,825.0],[7.37,837.0],[11.1,1017.0],[13.6,945.0],[16.7,1161.0],[25.2,1347.0],[30.9,1449.0],[46.5,1671.0],[57.1,1785.0],[70.0,1935.0],[105.0,2199.0],[129.0,2334.0],[159.0,2415.0],[239.0,2679.0],[294.0,2850.0],[442.0,3390.0],[543.0,3810.0],[666.0,4440.0],[817.0,5850.0],[1000.0,7620.0],[1230.0,8760.0]]],[0.01,36700.0,30100.0,[[1.04,542.0],[1.49,588.0],[2.14,1080.0],[2.56,937.0],[3.67,1260.0],[5.27,1230.0],[7.55,1860.0],[10.8,2260.0],[13.0,2490.0],[18.6,3030.0],[26.6,3660.0],[38.2,4350.0],[45.8,4690.0],[65.6,5490.0],[94.1,6390.0],[135.0,7710.0],[193.0,10100.0],[232.0,12400.0],[332.0,22300.0],[398.0,31300.0],[476.0,36700.0]]],[0.03,95700.0,67800.0,[[0.117,408.0],[0.188,582.0],[0.258,765.0],[0.353,1029.0],[0.484,1344.0],[0.777,1872.0],[1.07,2289.0],[1.71,3060.0],[2.35,3690.0],[3.22,4350.0],[5.16,5610.0],[7.08,6600.0],[9.7,7680.0],[15.6,9630.0],[21.3,11370.0],[34.3,15030.0],[47.0,18780.0],[64.4,25500.0],[103.0,56700.0],[121.0,78000.0],[142.0,95700.0]]],[0.1,111000.0,92425.0,[[0.131,1560.0],[0.17,1660.0],[0.222,2900.0],[0.29,2740.0],[0.433,4130.0],[0.565,4630.0],[0.737,6030.0],[0.962,7050.0],[1.26,8390.0],[1.64,9830.0],[2.44,12600.0],[3.19,15000.0],[4.16,17700.0],[5.43,21000.0],[7.09,24900.0],[9.26,30000.0],[13.8,40700.0],[18.0,54500.0],[23.5,84100.0],[26.9,111000.0],[30.7,108000.0]]],[0.3,309000.0,217350.0,[[0.1,2457.0],[0.125,3300.0],[0.156,4800.0],[0.194,6180.0],[0.271,6390.0],[0.338,10890.0],[0.422,11970.0],[0.527,13320.0],[0.657,15540.0],[0.82,18360.0],[1.14,23670.0],[1.43,28140.0],[1.78,33600.0],[2.22,40500.0],[2.77,48600.0],[3.46,59400.0],[4.83,85500.0],[6.02,117600.0],[7.52,181200.0],[8.4,235500.0],[9.38,309000.0]]]]}""")


# =============================================================================
# 1. UNIVERSAL CHEMISTRY PARAMETERS & WLF SHIFT FUNCTIONS (LINEAR-CALIBRATED)
# =============================================================================
GAMMA1 = 9.0 * (math.pi ** 3) / 16.0  # 17.4393424...


def wlf_aT(T_C, T_ref_C, C1, C2):
    dT = T_C - T_ref_C
    return 10.0 ** (-C1 * dT / (C2 + dT))


def ps_aT_from_160(T_C):
    """PS WLF shift anchored to Huang (2015) / Taghipour-Hawke (2021): C1(130)=8.99, C2(130)=81.53 K."""
    return wlf_aT(T_C, 160.0, 6.5718, 111.53)


def pi_aT_from_m35(T_C):
    """Exact PI WLF shift from RepTate PI_LINEAR/*.tts headers (T_ref = -35 C)."""
    return wlf_aT(T_C, -35.0, 8.77210163229153, 114.03)


# =============================================================================
# 2. EXACT TREE-GRAPH ROUSE SPECTRUM (Sturm-Liouville / Graph Laplacian)
# =============================================================================
def exact_tree_rouse_time(arch, Me, tau_e):
    """Exact slowest Rouse relaxation time tau_R for any linear, star, pom-pom, or comb tree."""
    atype = arch["type"]
    if atype == "linear":
        Z = arch["M"] / Me
        return tau_e * (Z ** 2)
    elif atype == "star":
        arms = sorted(arch["arms"], reverse=True) if "arms" in arch else [arch["Ma"]] * int(arch["f"])
        Za = [m / Me for m in arms]
        if len(Za) >= 2 and abs(Za[0] - Za[1]) < 1e-9:
            return 4.0 * tau_e * (Za[0] ** 2)
        def det_fn(k):
            return sum(math.tan(k * z) for z in Za)
        k_hi = (math.pi / (2.0 * Za[0])) * (1.0 - 1e-9)
        k_lo = (math.pi / (2.0 * (Za[0] + Za[1]))) * 1.001
        lo, hi = k_lo, k_hi
        if det_fn(lo) * det_fn(hi) > 0:
            lo = 1e-6 / Za[0]
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if det_fn(mid) * det_fn(lo) <= 0:
                hi = mid
            else:
                lo = mid
        k1 = 0.5 * (lo + hi)
        return tau_e * ((math.pi / k1) ** 2)
    elif atype == "pompom":
        Zb = arch["Mb"] / Me
        Za = arch["Ma"] / Me
        q = float(arch["q"])
        def eq_odd(k):
            return q * math.tan(k * Za) * math.tan(0.5 * k * Zb) - 1.0
        k_max = min(math.pi / (2.0 * max(Za, 1e-9)), math.pi / max(Zb, 1e-9)) * (1.0 - 1e-9)
        lo, hi = 1e-9 * k_max, k_max
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if eq_odd(mid) < 0:
                lo = mid
            else:
                hi = mid
        k1 = 0.5 * (lo + hi)
        return tau_e * ((math.pi / k1) ** 2)
    elif atype == "comb":
        Zb, Za = arch["Mb"] / Me, arch["Ma"] / Me
        na_i = max(1, int(round(arch["na"])))
        Zs = Zb / (na_i + 1.0)
        def psi_prime_end(k):
            psi, dp = 1.0, 0.0
            c, s = math.cos(k * Zs), math.sin(k * Zs)
            ta = math.tan(k * Za) if Za > 1e-9 else 0.0
            for seg in range(na_i + 1):
                psi_n = c * psi + (s / k) * dp
                dp_n = -k * s * psi + c * dp
                psi, dp = psi_n, dp_n
                if seg < na_i:
                    dp -= k * ta * psi
            return dp
        k_cap = min(math.pi / (2.0 * max(Za, 1e-9)), math.pi / max(Zb, 1e-9)) * (1.0 - 1e-9)
        prev_k, prev_v = 1e-9 * k_cap, psi_prime_end(1e-9 * k_cap)
        lo, hi = prev_k, k_cap
        for i in range(1, 81):
            kk = k_cap * (i / 80.0)
            vv = psi_prime_end(kk)
            if vv * prev_v <= 0:
                lo, hi = prev_k, kk
                break
            prev_k, prev_v = kk, vv
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if psi_prime_end(mid) * psi_prime_end(lo) <= 0:
                hi = mid
            else:
                lo = mid
        k1 = 0.5 * (lo + hi)
        return tau_e * ((math.pi / k1) ** 2)
    raise ValueError(atype)


# =============================================================================
# 3. UNIFIED HIERARCHICAL LINEAR RELAXATION & HCN-NTT MULTI-SECTOR BUILDER
# =============================================================================
def build_hierarchical_modes(
    arch,
    G0,
    Me,
    tau_e,
    lambda_max_0=4.48,
    alpha=1.0,
    p2=1.0 / 12.0,
    dt_mult=1.025,
    modes_per_decade=2.0,
    unent_bb_crossover=True,
    include_longitudinal_rouse=True,
    include_high_freq_rouse=False,
    N_e=20.0,
):
    """
    Zero-per-architecture-fitting hierarchical tree relaxation engine + HCN-NTT multi-sector mapper:
      - Exact free comb overhang retraction Z_end = Z_b/(n_a+1) without branch-point drag
      - Additive arm drag zeta_arm = zeta_hop(tau_a,tube) + zeta_bare(Z_a)
      - Smooth unentangled-backbone dumbbell crossover for Z_bb * phi_bb^alpha < 1
      - Clean separation of Sector A (arm/linear/star), Sector B (CR-held backbone), Sector C (backbone)
    """
    atype = arch["type"]
    tau_R_mol = exact_tree_rouse_time(arch, Me, tau_e)

    if atype == "linear":
        Z_tot = arch["M"] / Me
        arms = [{"Z": 0.5 * Z_tot, "weight": 0.5}, {"Z": 0.5 * Z_tot, "weight": 0.5}]
        Z_inner, phi_inner, q_arms_total, q_bp, n_seg_half, Z_a_ref = Z_tot, 1.0, 0.0, 1.0, 1, 0.5 * Z_tot
    elif atype == "star":
        arm_Ms = list(arch["arms"]) if "arms" in arch else [arch["Ma"]] * int(arch["f"])
        M_tot = sum(arm_Ms)
        arms = [{"Z": m / Me, "weight": m / M_tot} for m in arm_Ms]
        Z_tot = M_tot / Me
        Z_inner, phi_inner, q_arms_total, q_bp, n_seg_half, Z_a_ref = 0.0, 0.0, float(len(arm_Ms)), 1.0, 1, max(a["Z"] for a in arms)
    elif atype == "pompom":
        Mb, Ma, q = arch["Mb"], arch["Ma"], float(arch["q"])
        M_tot = Mb + 2.0 * q * Ma
        Z_inner, Z_a = Mb / Me, Ma / Me
        Z_tot = M_tot / Me
        phi_inner = Mb / M_tot
        arms = [{"Z": Z_a, "weight": 1.0 - phi_inner}]
        q_arms_total, q_bp, n_seg_half, Z_a_ref = 2.0 * q, q, 1, Z_a
    elif atype == "comb":
        Mb, Ma, na = arch["Mb"], arch["Ma"], float(arch["na"])
        M_tot = Mb + na * Ma
        Z_bb_full, Z_a = Mb / Me, Ma / Me
        Z_end = Z_bb_full / (na + 1.0)
        Z_inner = max(0.0, Z_bb_full - 2.0 * Z_end)
        Z_tot = M_tot / Me
        phi_inner = Z_inner / Z_tot
        arms = [{"Z": Z_a, "weight": (na * Z_a) / Z_tot}, {"Z": Z_end, "weight": (2.0 * Z_end) / Z_tot}]
        q_arms_total, q_bp = na, max(1.0, na / 2.0)
        n_seg_half = max(1, min(16, int(round(na / 2.0))))
        Z_a_ref = Z_a
    else:
        raise ValueError(atype)

    T, phi, phi_ST, st_active, phi_ST_0, T_st_act = 1.0e-3, 1.0, 1.0, False, 1.0, 1.0e-3
    for a in arms:
        Z = a["Z"]
        a.update({"z": 0.0, "U": 0.0, "tau_K": 0.0, "gamma2": Z * math.sqrt(1.5 * (math.pi ** 5) * max(Z, 1e-12)),
                  "collapsed": (Z <= 1e-9), "T_collapse": 0.0, "phi_collapse": 1.0})
    bb_active = (atype in ("pompom", "comb")) and (Z_inner > 1e-9)
    bb_retracting, bb_z, bb_U, bb_alive = False, 0.0, 0.0, bb_active
    lin_alive = (atype == "linear")
    T_rept = 0.0

    Ts, phis, phi_STs = [T], [phi], [phi_ST]
    for step in range(4500):
        T_prev = T
        if step > 0:
            T = T * dt_mult
        dT = T - T_prev

        for a in arms:
            if a["collapsed"]:
                continue
            Z = a["Z"]
            if step == 0:
                z_new = min((T / GAMMA1) ** 0.25, Z)
                a["z"] = z_new
                a["U"] = 1.5 * (phi_ST ** alpha) * (z_new * z_new) / Z
                a["tau_K"] = a["gamma2"] * z_new
            else:
                z0, U0, tK0, g2 = a["z"], a["U"], a["tau_K"], a["gamma2"]
                c_pot = 3.0 * (phi_ST ** alpha) / Z
                Up = c_pot * z0

                def tau_of_dz(dz_v):
                    z1_v = z0 + dz_v
                    U1_v = U0 + Up * dz_v + 0.5 * c_pot * dz_v * dz_v
                    if U1_v > 500.0:
                        return 1e300
                    Um_v = 0.5 * (U0 + U1_v)
                    tK1_v = tK0 + g2 * dz_v * (math.exp(U0) + 4.0 * math.exp(Um_v) + math.exp(U1_v)) / 6.0
                    if U1_v < 30.0:
                        te1_v = GAMMA1 * (z1_v ** 4)
                        return te1_v / (math.exp(-U1_v) + te1_v / max(tK1_v, 1e-300))
                    return tK1_v

                if tau_of_dz(0.0) < T:
                    dz_max = Z - z0
                    if tau_of_dz(dz_max) <= T:
                        dz = dz_max
                    else:
                        lo, hi = 0.0, dz_max
                        for _ in range(28):
                            mid = 0.5 * (lo + hi)
                            if tau_of_dz(mid) < T:
                                lo = mid
                            else:
                                hi = mid
                        dz = 0.5 * (lo + hi)
                    z1 = z0 + dz
                    U1 = U0 + Up * dz + 0.5 * c_pot * dz * dz
                    Um = 0.5 * (U0 + U1)
                    tK1 = tK0 + g2 * dz * (math.exp(U0) + 4.0 * math.exp(Um) + math.exp(U1)) / 6.0 if U1 < 500.0 else 1e300
                    a["z"], a["U"], a["tau_K"] = z1, U1, tK1
            if a["z"] >= Z - 1e-12:
                a["z"], a["collapsed"], a["T_collapse"], a["phi_collapse"] = Z, True, T, phi_ST

        if atype == "linear" and lin_alive:
            Z_rem = max(0.0, Z_tot - (arms[0]["z"] + arms[1]["z"]))
            if T >= 3.0 * Z_tot * (Z_rem ** 2) * (phi_ST ** alpha) or Z_rem <= 1e-6:
                lin_alive, T_rept = False, T
                for a in arms:
                    a["z"], a["collapsed"] = a["Z"], True
        elif bb_active and bb_alive:
            side_arm = arms[0]
            overhang_done = True if atype == "pompom" else arms[1]["collapsed"]
            if side_arm["collapsed"] and overhang_done:
                T_a, phi_a, Z_a = side_arm["T_collapse"], side_arm["phi_collapse"], side_arm["Z"]
                hop_drag_per_arm = (2.0 / p2) * T_a * (phi_a ** (2.0 * alpha))
                total_hop_drag = q_arms_total * hop_drag_per_arm
                bare_arm_Z_tot = q_arms_total * Z_a
                Z_bb_eff = Z_inner * (phi_inner ** alpha)
                if unent_bb_crossover and (Z_bb_eff < 1.0):
                    phi_unent = min(phi_a, (1.0 / max(Z_inner, 1e-6)) ** (1.0 / alpha))
                    if phi_ST <= phi_unent * 1.001:
                        zeta_3D_arm = (2.0 / p2) * T_a * (phi_a ** alpha) + 3.0 * (math.pi ** 2) * Z_a
                        if atype == "pompom":
                            tau_unent = (0.5 * q_arms_total * zeta_3D_arm) * Z_inner / 12.0 + 0.5 * (Z_inner ** 2)
                        else:
                            tau_unent = (q_arms_total * zeta_3D_arm + 3.0 * (math.pi ** 2) * Z_inner) * Z_inner / (6.0 * (math.pi ** 2))
                        if T >= tau_unent:
                            bb_alive, T_rept = False, T
                else:
                    Z_half = 0.5 * Z_inner
                    if not bb_retracting:
                        bb_retracting, bb_z, bb_U = True, 0.0, 0.0
                    if bb_z < Z_half:
                        if atype == "pompom":
                            eff_drag_end = 0.5 * total_hop_drag + 1.5 * (math.pi ** 2) * (Z_half + 0.5 * bare_arm_Z_tot)
                        else:
                            n_bp_ret = 1.0 + (bb_z / max(Z_inner, 1e-9)) * max(q_arms_total - 2.0, 0.0)
                            eff_drag_end = n_bp_ret * hop_drag_per_arm + 1.5 * (math.pi ** 2) * (Z_half + n_bp_ret * Z_a)
                        g2_bb = eff_drag_end * math.sqrt(2.0 * math.pi * Z_half / 3.0)
                        c_bb = 3.0 * (phi_ST ** alpha) / Z_half
                        Up_bb = c_bb * bb_z
                        if bb_U < 500.0 and g2_bb > 0.0:
                            expU = math.exp(bb_U)
                            rhs_v = dT / max(g2_bb * expU, 1e-300)
                            dz_bb = ((-1.0 + math.sqrt(max(1.0 + 2.0 * Up_bb * rhs_v, 1.0))) / Up_bb) if Up_bb > 1e-9 else rhs_v
                            dz_bb = min(dz_bb, Z_half - bb_z)
                            bb_z += dz_bb
                            bb_U += Up_bb * dz_bb + 0.5 * c_bb * dz_bb * dz_bb
                    Z_rem = max(0.0, Z_inner - 2.0 * bb_z)
                    tau_d_now = (total_hop_drag / (math.pi ** 2) + 3.0 * (Z_inner + bare_arm_Z_tot) * (phi_ST ** alpha)) * (Z_rem ** 2)
                    if T >= tau_d_now or Z_rem <= 1e-6:
                        bb_alive, T_rept = False, T

        phi_new = 0.0
        if atype == "linear":
            if lin_alive:
                for a in arms:
                    phi_new += a["weight"] * max(0.0, 1.0 - a["z"] / a["Z"])
        elif atype == "star":
            for a in arms:
                if not a["collapsed"]:
                    phi_new += a["weight"] * max(0.0, 1.0 - a["z"] / a["Z"])
        else:
            for a in arms:
                if not a["collapsed"]:
                    phi_new += a["weight"] * max(0.0, 1.0 - a["z"] / a["Z"])
            if bb_alive:
                phi_new += phi_inner * max(0.0, 1.0 - 2.0 * bb_z / Z_inner)

        phi_old_ST = phi_ST
        if not st_active:
            if phi_new < phi_old_ST * (dt_mult ** (-1.0 / (2.0 * alpha))):
                st_active, phi_ST_0, T_st_act = True, phi_old_ST, T_prev
                phi_ST = phi_ST_0 * ((T_st_act / T) ** (1.0 / (2.0 * alpha)))
            else:
                phi_ST = phi_new
        else:
            cand = phi_ST_0 * ((T_st_act / T) ** (1.0 / (2.0 * alpha)))
            if cand > phi_new:
                phi_ST = cand
            else:
                phi_ST, st_active = phi_new, False

        phi, phi_ST = max(phi_new, 0.0), max(phi_ST, 0.0)
        Ts.append(T); phis.append(phi); phi_STs.append(phi_ST)
        if phi <= 1e-12 and phi_ST <= 1e-4 and step > 10:
            break

    Ts = np.array(Ts) * tau_e
    phis = np.array(phis)
    phi_STs = np.array(phi_STs)

    phi_mid = 0.5 * (phis[:-1] + phis[1:])
    st_mid = 0.5 * (phi_STs[:-1] + phi_STs[1:])
    dphi = phis[:-1] - phis[1:]
    dst = phi_STs[:-1] - phi_STs[1:]
    st_safe = np.maximum(st_mid, 1e-30)
    dg_esc = np.maximum(G0 * (st_safe ** alpha) * dphi, 0.0)
    dg_cr = np.maximum(G0 * alpha * phi_mid * (st_safe ** (alpha - 1.0)) * dst, 0.0)
    tau_fine = Ts[:-1]

    tau_a_real = (arms[0]["T_collapse"] * tau_e) if arms[0]["collapsed"] else Ts[-1]
    phi_a_val = arms[0]["phi_collapse"] if arms[0]["collapsed"] else 0.0
    tau_d_real = (T_rept * tau_e) if T_rept > 0 else float(np.sum((dg_esc + dg_cr) * tau_fine**2) / max(np.sum((dg_esc + dg_cr) * tau_fine), 1e-30))

    if atype == "pompom":
        if Z_inner * (phi_inner ** alpha) >= 1.0:
            tau_s_bb = (q_bp * Z_inner * tau_a_real / (3.0 * p2)) * (phi_a_val ** (2.0 * alpha)) / max(phi_inner ** alpha, 1e-9)
        else:
            tau_s_bb = (q_bp * Z_inner * tau_a_real / (3.0 * p2)) * (phi_a_val ** alpha)
        tau_s_bb += tau_e * (Z_inner ** 2) + 0.5 * (math.pi ** 2) * tau_e * q_bp * Z_a_ref * Z_inner
        tau_seg_0 = tau_s_bb
    elif atype == "comb":
        Z_s = Z_inner / max(q_arms_total - 1.0, 1.0)
        tau_seg_0 = (2.0 / 3.0) * (Z_s * tau_a_real / p2) * (phi_a_val ** (2.0 * alpha)) / max(phi_inner ** alpha, 1e-9)
        tau_seg_0 += tau_e * (Z_s ** 2) + (math.pi ** 2) * tau_e * Z_a_ref * Z_s
        tau_s_bb = ((2.0 * n_seg_half / math.pi) ** 2) * tau_seg_0
    else:
        tau_s_bb = tau_R_mol
        tau_seg_0 = tau_R_mol

    # Exact fine-grid LVE eta0 (including fast Rouse modes for exact SAOS comparison)
    Z_fast = Z_tot if atype == "linear" else (float(np.mean([a["Z"] for a in arms])) if atype == "star" else max(1.0, Z_a_ref * (1.0 - phi_inner) + Z_inner * phi_inner))
    Z_int = max(1, int(round(Z_fast)))
    p_long = np.arange(1, Z_int)
    tau_long = tau_e * (Z_fast / p_long) ** 2 if len(p_long) > 0 else np.array([])
    g_long = np.full_like(tau_long, G0 / (4.0 * Z_fast))
    p_high = np.arange(Z_int, max(Z_int + 1, int(round(N_e * Z_fast)) + 1))
    tau_high = 0.5 * tau_e * (Z_fast / p_high) ** 2
    g_high = np.full_like(tau_high, 5.0 * G0 / (4.0 * Z_fast))
    dg_slow = dg_esc + dg_cr
    ms = dg_slow > 1e-12 * G0
    tau_saos = np.concatenate([tau_high, tau_long, tau_fine[ms]])
    g_saos = np.concatenate([g_high, g_long, dg_slow[ms]])
    eta0_lve = float(np.sum(g_saos * tau_saos))

    def bin_spectrum(taus, gs, phi_arr, sector_name):
        mask = gs > 1e-8 * G0
        if not np.any(mask):
            return []
        t_v = np.maximum(taus[mask], 0.3 * tau_e)
        g_v, p_v = gs[mask], phi_arr[mask]
        t_min, t_max = float(t_v.min()), float(t_v.max())
        if t_max <= t_min * 1.2:
            g_sum = float(np.sum(g_v))
            return [(g_sum, float(np.sum(g_v * t_v) / g_sum), float(np.sum(g_v * p_v) / g_sum), sector_name)]
        n_dec = max(0.5, math.log10(t_max / t_min))
        n_bins = max(2, int(round(n_dec * modes_per_decade)))
        edges = np.geomspace(t_min * 0.999, t_max * 1.001, n_bins + 1)
        out = []
        for b in range(n_bins):
            bm = (t_v >= edges[b]) & (t_v < edges[b + 1])
            if np.any(bm):
                g_sum = float(np.sum(g_v[bm]))
                out.append((g_sum, float(np.sum(g_v[bm] * t_v[bm]) / g_sum), float(np.sum(g_v[bm] * p_v[bm]) / g_sum), sector_name))
        return out

    raw_modes = []
    if atype in ("linear", "star"):
        raw_modes += bin_spectrum(tau_fine, dg_slow, st_safe, "arm")
    else:
        m_arm = tau_fine <= tau_a_real * 1.001
        m_bb = ~m_arm
        raw_modes += bin_spectrum(tau_fine[m_arm], dg_slow[m_arm], st_safe[m_arm], "arm")
        raw_modes += bin_spectrum(tau_fine[m_bb], dg_cr[m_bb], st_safe[m_bb], "cr_held")
        raw_modes += bin_spectrum(tau_fine[m_bb], dg_esc[m_bb], st_safe[m_bb], "backbone")

    if include_longitudinal_rouse and len(tau_long) > 0:
        raw_modes += bin_spectrum(tau_long, g_long, np.ones_like(tau_long), "arm")
    if include_high_freq_rouse and len(tau_high) > 0:
        raw_modes += bin_spectrum(tau_high, g_high, np.ones_like(tau_high), "arm")

    g_arm_tot = sum(m[0] for m in raw_modes if m[3] == "arm")
    g_bb_tot = sum(m[0] for m in raw_modes if m[3] != "arm")

    modes = []
    for g_m, tau_o_m, p_eff_m, sec in raw_modes:
        phi_e = max(p_eff_m, 1e-4)
        if sec == "arm":
            w_mono = ((1.0 - phi_inner) * g_m / max(g_arm_tot, 1e-30)) if atype in ("pompom", "comb") else (g_m / max(g_arm_tot, 1e-30))
            tau_s_m = min(tau_o_m, tau_R_mol) if atype in ("linear", "star") else min(tau_o_m, 4.0 * tau_e * (Z_a_ref ** 2))
            q_m, n_seg_m = 1.0, 1
            lmax_m = lambda_max_0 * (phi_e ** (-0.5 * alpha))
        elif sec == "cr_held":
            w_mono = phi_inner * (g_m / max(g_bb_tot, 1e-30))
            tau_s_m = 1.0 / (1.0 / max(tau_s_bb, 1e-12) + 1.0 / max(tau_o_m, 1e-12))
            q_m, n_seg_m = q_bp, (n_seg_half if atype == "comb" else 1)
            lmax_m = lambda_max_0 * (phi_e ** (-0.5 * alpha))
        else:
            w_mono = phi_inner * (g_m / max(g_bb_tot, 1e-30))
            tau_s_m = tau_s_bb if atype == "pompom" else tau_seg_0
            q_m, n_seg_m = q_bp, (n_seg_half if atype == "comb" else 1)
            phi_bb_dil = max(phi_inner, (1.0 / max(Z_inner, 1e-6)) ** (1.0 / alpha)) if unent_bb_crossover else phi_inner
            lmax_m = lambda_max_0 * (phi_bb_dil ** (-0.5 * alpha))

        modes.append({
            "g": g_m, "tau_o": tau_o_m, "tau_s": max(tau_s_m, 1e-12), "tau_seg_0": tau_seg_0,
            "sector": sec, "arch_type": atype, "q": q_m, "n_seg_half": n_seg_m,
            "phi_eff": phi_e, "w_monomer": w_mono, "lambda_max": min(lmax_m, 100.0),
        })

    eta0 = sum(m["g"] * m["tau_o"] for m in modes)
    Z_bb_eff = Z_inner * (phi_inner ** alpha) if bb_active else (Z_tot if atype == "linear" else 0.0)
    G_Ns = (G0 * (phi_inner ** (1.0 + alpha)) if Z_bb_eff >= 1.0 else 1.25 * G0 * phi_inner / max(Z_inner, 1e-6)) if bb_active else G0
    return {
        "modes": modes, "eta0": eta0, "eta0_lve": eta0_lve, "tau_saos": tau_saos, "g_saos": g_saos,
        "tau_a": tau_a_real, "tau_d": tau_d_real, "tau_R_mol": tau_R_mol, "tau_s_bb": tau_s_bb,
        "tau_seg_0": tau_seg_0, "phi_inner": phi_inner, "Z_bb_eff": Z_bb_eff, "G_Ns": G_Ns,
        "G0": G0, "alpha": alpha, "p2": p2, "times_lve": Ts, "phi_lve": phis, "phi_ST_lve": phi_STs,
    }


def eval_SAOS(mod, omega):
    w = np.asarray(omega, dtype=float)[:, None]
    wt = w * mod["tau_saos"][None, :]
    wt2 = wt * wt
    denom = 1.0 + wt2
    g = mod["g_saos"][None, :]
    return np.sum(g * wt2 / denom, axis=1), np.sum(g * wt / denom, axis=1)


# =============================================================================
# 4. HCN-NTT NONLINEAR TRANSIENT & EXACT HOMOTOPY STEADY-STATE SOLVERS
# =============================================================================
def _sorf_raw(F_so, beta_so=5e-9, gamma_so=0.15, alpha_so=20.0, F_star=0.14):
    arg = max(-50.0, min(50.0, alpha_so * (F_so - F_star)))
    return ((1.0 + beta_so) ** (-gamma_so)) * ((beta_so + 0.5 * (1.0 - math.tanh(arg))) ** gamma_so)


def sorf_friction(F_so, beta_so=5e-9, gamma_so=0.15, alpha_so=20.0, F_star=0.14):
    if gamma_so <= 0.0:
        return 1.0
    return _sorf_raw(F_so, beta_so, gamma_so, alpha_so, F_star) / _sorf_raw(0.0, beta_so, gamma_so, alpha_so, F_star)


def fene_vec(lam, lam_max):
    r2 = np.minimum((lam / lam_max) ** 2, 0.999)
    r02 = 1.0 / (lam_max * lam_max)
    return ((3.0 - r2) / (3.0 - r02)) * ((1.0 - r02) / (1.0 - r2))


def _build_hcn_system(model, flow, beta_ccr, use_sorf, sorf_gamma, use_fene, use_es, c_es, psi_w, h_es):
    modes = model["modes"]
    M = len(modes)
    is_shear = (flow == "shear")

    g_arr = np.array([m["g"] for m in modes], dtype=float)
    tau_o = np.array([m["tau_o"] for m in modes], dtype=float)
    tau_s = np.array([m["tau_s"] for m in modes], dtype=float)
    tau_seg0 = np.array([m["tau_seg_0"] for m in modes], dtype=float)
    q_arr = np.array([m["q"] for m in modes], dtype=float)
    w_mono = np.array([m["w_monomer"] for m in modes], dtype=float)
    phi_eff = np.array([m["phi_eff"] for m in modes], dtype=float)
    lmax_arr = np.array([m["lambda_max"] if use_fene else 1e9 for m in modes], dtype=float)
    lmax_sorf = np.array([m["lambda_max"] for m in modes], dtype=float)

    is_arm = np.array([(m["sector"] == "arm") or (m["arch_type"] in ("linear", "star")) for m in modes], dtype=bool)
    is_pp = np.array([(not is_arm[i]) and (modes[i]["arch_type"] == "pompom") for i in range(M)], dtype=bool)
    is_comb = np.array([(not is_arm[i]) and (modes[i]["arch_type"] == "comb") for i in range(M)], dtype=bool)
    is_cr = np.array([m["sector"] == "cr_held" for m in modes], dtype=bool)

    scalar_indices = np.where(~is_comb)[0]
    comb_indices = np.where(is_comb)[0]
    n_scalar, n_comb = len(scalar_indices), len(comb_indices)
    n_seg_comb = modes[comb_indices[0]]["n_seg_half"] if n_comb > 0 else 1
    nu_star_pp = 2.0 / np.maximum(q_arr - 1.0, 1.0)
    tau_seg_comb = np.where(is_cr, np.minimum(tau_seg0, tau_o), tau_seg0)
    active_es = bool(use_es and c_es > 0.0)

    n_S_blocks = 4 if is_shear else 2
    off_psi = n_S_blocks * M
    off_sc = off_psi + (M if active_es else 0)
    off_comb = off_sc + n_scalar
    n_state = off_comb + n_comb * n_seg_comb
    is_arm_sc = is_arm[scalar_indices]
    is_pp_sc = is_pp[scalar_indices]

    def eval_rhs(y, rate):
        dy = np.zeros_like(y)
        Sxx = y[0:M] + (1.0 / 3.0)
        Syy = y[M:2 * M] + (1.0 / 3.0)
        if is_shear:
            Szz = y[2 * M:3 * M] + (1.0 / 3.0)
            Sxy = y[3 * M:4 * M]
            KS = rate * Sxy
            tr2 = 0.5 * (Sxx + Syy)
            disc = np.sqrt(0.25 * (Sxx - Syy) ** 2 + Sxy * Sxy + 1e-24)
            S_nem = 1.5 * (tr2 + disc) - 0.5
        else:
            KS = rate * (Sxx - Syy)
            S_nem = Sxx - Syy

        Psi = (1.0 + y[off_psi:off_psi + M]) if active_es else np.ones(M)
        Psi_safe = np.maximum(Psi, psi_w)
        lam_bar = np.ones(M)
        if n_scalar > 0:
            lam_sc = np.maximum(1.0 + y[off_sc:off_sc + n_scalar], 0.2)
            lam_bar[scalar_indices] = lam_sc
        if n_comb > 0:
            lam_c = np.maximum(1.0 + y[off_comb:].reshape(n_comb, n_seg_comb), 0.2)
            lam_bar[comb_indices] = np.mean(lam_c, axis=1)

        if use_sorf and sorf_gamma > 0.0:
            lam_tilde = np.minimum(np.maximum(lam_bar, 0.2) / lmax_sorf, 1.0)
            F_so_env = float(np.dot(w_mono, (lam_tilde * lam_tilde) * S_nem))
            zeta_red = sorf_friction(F_so_env, gamma_so=sorf_gamma)
        else:
            zeta_red = 1.0

        nu_ret = np.zeros(M)
        if n_scalar > 0:
            fE_sc = fene_vec(lam_sc, lmax_arr[scalar_indices]) if use_fene else np.ones(n_scalar)
            tens_sc = fE_sc * lam_sc
            dlam_sc = np.zeros(n_scalar)
            ret_rate_sc = np.zeros(n_scalar)
            KS_sc = KS[scalar_indices]
            if np.any(is_arm_sc):
                idx_a = is_arm_sc
                relax_a = (tens_sc[idx_a] - 1.0) / (zeta_red * tau_s[scalar_indices[idx_a]])
                dlam_sc[idx_a] = lam_sc[idx_a] * KS_sc[idx_a] - relax_a
                ret_rate_sc[idx_a] = relax_a / lam_sc[idx_a]
            if np.any(is_pp_sc):
                idx_p = is_pp_sc
                g_idx = scalar_indices[idx_p]
                dsc = np.exp(np.clip(nu_star_pp[g_idx] * (lam_sc[idx_p] - 1.0), -10.0, 25.0))
                ratio_q = np.minimum(np.maximum(tens_sc[idx_p], 0.0) / q_arr[g_idx], 2.0)
                bpw_fac = 1.0 + (ratio_q ** 16)
                relax_p = ((tens_sc[idx_p] - 1.0) * dsc * bpw_fac) / (zeta_red * tau_s[g_idx])
                dlam_sc[idx_p] = lam_sc[idx_p] * KS_sc[idx_p] - relax_p
                ret_rate_sc[idx_p] = relax_p / lam_sc[idx_p]
            dy[off_sc:off_sc + n_scalar] = dlam_sc
            nu_ret[scalar_indices] = 0.5 * (ret_rate_sc + np.sqrt(ret_rate_sc * ret_rate_sc + 1e-24))

        if n_comb > 0:
            lmax_c = lmax_arr[comb_indices][:, None]
            fE_c = fene_vec(lam_c, lmax_c) if use_fene else np.ones_like(lam_c)
            tens_c = fE_c * lam_c
            t_right = np.empty_like(tens_c); t_right[:, :-1] = tens_c[:, 1:]; t_right[:, -1] = 1.0
            t_left = np.empty_like(tens_c);  t_left[:, 1:] = tens_c[:, :-1];  t_left[:, 0] = tens_c[:, 0]
            dr, dl = t_right - tens_c, tens_c - t_left
            adr, adl = np.sqrt(dr * dr + 1e-16), np.sqrt(dl * dl + 1e-16)
            ex_r, ex_l = np.exp(np.minimum(20.0, 2.0 * adr)), np.exp(np.minimum(20.0, 2.0 * adl))
            bpw_r, bpw_l = 1.0 + (np.minimum(adr, 2.0) ** 16), 1.0 + (np.minimum(adl, 2.0) ** 16)
            tseg = (zeta_red * tau_seg_comb[comb_indices])[:, None]
            flux = (ex_r * bpw_r * dr - ex_l * bpw_l * dl) / tseg
            cr_mask_c = is_cr[comb_indices][:, None]
            cr_rel = np.where(cr_mask_c, (tens_c - 1.0) / (zeta_red * tau_o[comb_indices])[:, None], 0.0)
            relax_c = cr_rel - flux
            dlam_c = lam_c * KS[comb_indices][:, None] - relax_c
            dy[off_comb:] = dlam_c.ravel()
            ret_c = np.mean(relax_c, axis=1) / np.maximum(lam_bar[comb_indices], 0.5)
            nu_ret[comb_indices] = 0.5 * (ret_c + np.sqrt(ret_c * ret_c + 1e-24))

        nu_ret_env = float(np.dot(w_mono, nu_ret))
        es_fac = np.exp(np.clip(h_es * (Psi_safe - 1.0), -10.0, 10.0)) if active_es else 1.0
        lam_pos = np.maximum(lam_bar, 0.5)
        tau_d_cur = np.maximum(zeta_red * tau_o * (lam_pos ** 2) * es_fac, 1e-12)
        # Exact C = 3*lam^2*S Rolie-Poly projection + Likhtman-Graham (2003) delta = -1/2 => lam^(-3)
        R_or = 1.0 / tau_d_cur + (beta_ccr / (lam_pos ** 3)) * nu_ret_env
        twoKS = 2.0 * KS

        if is_shear:
            dy[0:M]         = 2.0 * rate * Sxy - twoKS * Sxx - R_or * y[0:M]
            dy[M:2 * M]     =                  - twoKS * Syy - R_or * y[M:2 * M]
            dy[2 * M:3 * M] =                  - twoKS * Szz - R_or * y[2 * M:3 * M]
            dy[3 * M:4 * M] = rate * Syy       - twoKS * Sxy - R_or * Sxy
        else:
            dy[0:M]         =  2.0 * rate * Sxx - twoKS * Sxx - R_or * y[0:M]
            dy[M:2 * M]     = -1.0 * rate * Syy - twoKS * Syy - R_or * y[M:2 * M]

        if active_es:
            dy[off_psi:off_psi + M] = -c_es * nu_ret * (Psi_safe - psi_w) - (Psi - 1.0) / tau_d_cur
        return dy

    meta = {
        "M": M, "is_shear": is_shear, "g_arr": g_arr, "tau_o": tau_o, "tau_s": tau_s,
        "tau_seg_comb": tau_seg_comb, "w_mono": w_mono, "phi_eff": phi_eff,
        "lmax_arr": lmax_arr, "lmax_sorf": lmax_sorf, "scalar_indices": scalar_indices,
        "comb_indices": comb_indices, "n_scalar": n_scalar, "n_comb": n_comb,
        "n_seg_comb": n_seg_comb, "active_es": active_es, "n_S_blocks": n_S_blocks,
        "off_psi": off_psi, "off_sc": off_sc, "off_comb": off_comb, "n_state": n_state,
    }
    return eval_rhs, meta


def simulate_hcn_ntt(
    model, flow, rate, t_eval, beta_ccr=0.3, use_sorf=True, sorf_gamma=0.15,
    use_fene=True, use_es=True, c_es=0.5, psi_w=0.25, h_es=1.0,
    U_over_3kT=32.0, rtol=1e-7, atol=1e-9,
):
    eval_rhs, m = _build_hcn_system(model, flow, beta_ccr, use_sorf, sorf_gamma, use_fene, use_es, c_es, psi_w, h_es)
    M, is_shear = m["M"], m["is_shear"]
    y0 = np.zeros(m["n_state"], dtype=float)
    t_eval = np.asarray(t_eval, dtype=float)
    sol = solve_ivp(lambda t, y: eval_rhs(y, rate), (0.0, float(t_eval[-1])), y0, method="BDF", t_eval=t_eval, rtol=rtol, atol=atol)
    if not sol.success:
        sol = solve_ivp(lambda t, y: eval_rhs(y, rate), (0.0, float(t_eval[-1])), y0, method="Radau", t_eval=t_eval, rtol=rtol, atol=atol)

    Y = sol.y
    nt = Y.shape[1]
    Sxx = Y[0:M, :] + (1.0 / 3.0)
    Syy = Y[M:2 * M, :] + (1.0 / 3.0)
    if is_shear:
        Szz = Y[2 * M:3 * M, :] + (1.0 / 3.0)
        Sxy = Y[3 * M:4 * M, :]
        tr2 = 0.5 * (Sxx + Syy)
        disc = np.sqrt(np.maximum(0.0, 0.25 * (Sxx - Syy) ** 2 + Sxy * Sxy))
        S_nem = np.clip(1.5 * np.maximum(tr2 + disc, Szz) - 0.5, 0.0, 1.0)
    else:
        S_nem = np.clip(Sxx - Syy, 0.0, 1.0)

    Psi = np.clip(1.0 + Y[m["off_psi"]:m["off_psi"] + M, :], psi_w, 1.0) if m["active_es"] else np.ones((M, nt))
    seg_fac, lam_bar, lam_max_m = np.ones((M, nt)), np.ones((M, nt)), np.ones((M, nt))
    if m["n_scalar"] > 0:
        lam_sc = np.maximum(1.0 + Y[m["off_sc"]:m["off_sc"] + m["n_scalar"], :], 0.5)
        fE_sc = fene_vec(lam_sc, m["lmax_arr"][m["scalar_indices"]][:, None]) if use_fene else np.ones_like(lam_sc)
        seg_fac[m["scalar_indices"], :] = fE_sc * (lam_sc ** 2)
        lam_bar[m["scalar_indices"], :] = lam_sc
        lam_max_m[m["scalar_indices"], :] = lam_sc
    if m["n_comb"] > 0:
        lam_c = np.maximum(1.0 + Y[m["off_comb"]:, :].reshape(m["n_comb"], m["n_seg_comb"], nt), 0.5)
        fE_c = fene_vec(lam_c, m["lmax_arr"][m["comb_indices"]][:, None, None]) if use_fene else np.ones_like(lam_c)
        seg_fac[m["comb_indices"], :] = np.mean(fE_c * (lam_c ** 2), axis=1)
        lam_bar[m["comb_indices"], :] = np.mean(lam_c, axis=1)
        lam_max_m[m["comb_indices"], :] = np.max(lam_c, axis=1)

    pref = 3.0 * m["g_arr"][:, None] * Psi * seg_fac
    stress = np.sum(pref * Sxy, axis=0) if is_shear else np.sum(pref * (Sxx - Syy), axis=0)

    if use_sorf and sorf_gamma > 0.0:
        lam_tilde = np.minimum(lam_bar / m["lmax_sorf"][:, None], 1.0)
        F_so_t = np.sum(m["w_mono"][:, None] * (lam_tilde ** 2) * S_nem, axis=0)
        zeta_arr = np.array([sorf_friction(float(f), gamma_so=sorf_gamma) for f in F_so_t])
    else:
        zeta_arr = np.ones(nt)

    frac_idx = None
    if (U_over_3kT is not None) and (not is_shear):
        w_dil = (m["phi_eff"] ** (0.5 * model["alpha"]))[:, None]
        if use_fene:
            lm2 = (m["lmax_arr"] ** 2)[:, None]
            r2 = np.minimum((lam_max_m ** 2) / lm2, 0.999)
            r02 = 1.0 / lm2
            W_norm = (-lm2 * np.log((1.0 - r2) / (1.0 - r02))) * w_dil
        else:
            W_norm = (lam_max_m ** 2 - 1.0) * w_dil
        hits = np.where(np.any(W_norm >= U_over_3kT, axis=0))[0]
        if len(hits) > 0:
            frac_idx = int(hits[0])

    if is_shear:
        tr_err = float(np.max(np.abs((Sxx + Syy + Szz) - 1.0)))
        min_eig = float(np.min(np.minimum(tr2 - disc, Szz)))
    else:
        tr_err = float(np.max(np.abs((Sxx + 2.0 * Syy) - 1.0)))
        min_eig = float(np.min(np.minimum(Sxx, Syy)))

    return {
        "t": sol.t, "stress": stress, "viscosity": stress / rate, "zeta_red": zeta_arr,
        "fracture_idx": frac_idx,
        "fracture_stress": float(stress[frac_idx]) if frac_idx is not None else None,
        "tr_err": tr_err, "min_eig": min_eig,
        "final_rhs_norm": float(np.linalg.norm(eval_rhs(sol.y[:, -1], rate))),
    }


def solve_hcn_ntt_steady_curve(
    model, flow, rates, beta_ccr=0.3, use_sorf=True, sorf_gamma=0.15,
    use_fene=True, use_es=True, c_es=0.5, psi_w=0.25, h_es=1.0,
):
    eval_rhs, m = _build_hcn_system(model, flow, beta_ccr, use_sorf, sorf_gamma, use_fene, use_es, c_es, psi_w, h_es)
    M, is_shear = m["M"], m["is_shear"]
    scale_vec = np.ones(m["n_state"], dtype=float)
    for b in range(m["n_S_blocks"]):
        scale_vec[b * M:(b + 1) * M] = m["tau_o"]
    if m["active_es"]:
        scale_vec[m["off_psi"]:m["off_psi"] + M] = m["tau_o"]
    if m["n_scalar"] > 0:
        scale_vec[m["off_sc"]:m["off_sc"] + m["n_scalar"]] = m["tau_s"][m["scalar_indices"]]
    if m["n_comb"] > 0:
        scale_vec[m["off_comb"]:] = np.repeat(m["tau_seg_comb"][m["comb_indices"]], m["n_seg_comb"])

    rates = np.asarray(rates, dtype=float)
    stresses = np.zeros(len(rates))
    max_res, max_tr_err, min_eig_all = 0.0, 0.0, 1.0
    y_cur = np.zeros(m["n_state"], dtype=float)

    for idx, rate in enumerate(rates):
        sc_r = np.minimum(scale_vec, 1.0 / max(rate, 1e-12))
        sol = root(lambda yy: sc_r * eval_rhs(yy, rate), y_cur, method="hybr", tol=1e-11, options={"factor": 0.2, "maxfev": 1500})
        res_sc = float(np.max(np.abs(sc_r * eval_rhs(sol.x, rate))))
        if (not sol.success) or res_sc > 1e-7:
            y_mid = y_cur.copy()
            r_prev = rates[idx - 1] if idx > 0 else 0.5 * rate
            for sub in (0.33, 0.67, 1.0):
                r_sub = r_prev * ((rate / r_prev) ** sub)
                sc_s = np.minimum(scale_vec, 1.0 / max(r_sub, 1e-12))
                sol = root(lambda yy: sc_s * eval_rhs(yy, r_sub), y_mid, method="hybr", tol=1e-11, options={"factor": 0.1, "maxfev": 1500})
                y_mid = sol.x.copy()
            res_sc = float(np.max(np.abs(sc_r * eval_rhs(sol.x, rate))))
        if res_sc > 1e-7:
            y_st = y_cur.copy()
            if is_shear:
                y_st[2 * M:3 * M] = -(y_st[0:M] + y_st[M:2 * M])
            t_w = max(12.0 / rate, min(2.0 * float(np.max(m["tau_o"])), 30.0 / rate))
            sol_ode = solve_ivp(lambda t, yy: eval_rhs(yy, rate), (0.0, t_w), y_st, method="BDF", rtol=1e-7, atol=1e-9)
            y_ode = sol_ode.y[:, -1]
            sol_lm = root(lambda yy: sc_r * eval_rhs(yy, rate), y_ode, method="lm", tol=1e-11, options={"maxiter": 800})
            res_lm = float(np.max(np.abs(sc_r * eval_rhs(sol_lm.x, rate))))
            tr_lm = float(np.max(np.abs(sol_lm.x[0:M] + sol_lm.x[M:2*M] + sol_lm.x[2*M:3*M]))) if is_shear else 0.0
            if res_lm < 1e-9 and tr_lm < 1e-11:
                sol.x, res_sc = sol_lm.x, res_lm
            else:
                sol.x = y_ode
                res_sc = float(np.max(np.abs(sc_r * eval_rhs(sol.x, rate))))
        y_cur = sol.x.copy()
        max_res = max(max_res, res_sc)

        Sxx, Syy = y_cur[0:M] + 1.0 / 3.0, y_cur[M:2 * M] + 1.0 / 3.0
        Psi = np.clip(1.0 + y_cur[m["off_psi"]:m["off_psi"] + M], psi_w, 1.0) if m["active_es"] else np.ones(M)
        seg_fac = np.ones(M)
        if m["n_scalar"] > 0:
            lam_sc = np.maximum(1.0 + y_cur[m["off_sc"]:m["off_sc"] + m["n_scalar"]], 0.5)
            fE_sc = fene_vec(lam_sc, m["lmax_arr"][m["scalar_indices"]]) if use_fene else np.ones(m["n_scalar"])
            seg_fac[m["scalar_indices"]] = fE_sc * (lam_sc ** 2)
        if m["n_comb"] > 0:
            lam_c = np.maximum(1.0 + y_cur[m["off_comb"]:].reshape(m["n_comb"], m["n_seg_comb"]), 0.5)
            fE_c = fene_vec(lam_c, m["lmax_arr"][m["comb_indices"]][:, None]) if use_fene else np.ones_like(lam_c)
            seg_fac[m["comb_indices"]] = np.mean(fE_c * (lam_c ** 2), axis=1)
        pref = 3.0 * m["g_arr"] * Psi * seg_fac
        if is_shear:
            Szz, Sxy = y_cur[2 * M:3 * M] + 1.0 / 3.0, y_cur[3 * M:4 * M]
            stresses[idx] = float(np.sum(pref * Sxy))
            tr2 = 0.5 * (Sxx + Syy)
            disc = np.sqrt(np.maximum(0.0, 0.25 * (Sxx - Syy) ** 2 + Sxy * Sxy))
            max_tr_err = max(max_tr_err, float(np.max(np.abs(Sxx + Syy + Szz - 1.0))))
            min_eig_all = min(min_eig_all, float(np.min(np.minimum(tr2 - disc, Szz))))
        else:
            stresses[idx] = float(np.sum(pref * (Sxx - Syy)))
            max_tr_err = max(max_tr_err, float(np.max(np.abs(Sxx + 2.0 * Syy - 1.0))))
            min_eig_all = min(min_eig_all, float(np.min(np.minimum(Sxx, Syy))))

    return {"rates": rates, "stress": stresses, "viscosity": stresses / rates,
            "max_scaled_residual": max_res, "tr_err": max_tr_err, "min_eig": min_eig_all}


def simulate_bob_cea_pompom(model, flow, rate, t_eval):
    """Exact BoB 2.5 CE-A Pom-Pom baseline (`pm_shear.cpp` / `pm_uext.cpp`: q=1 frozen at lam=1)."""
    t_eval = np.asarray(t_eval, dtype=float)
    stress = np.zeros_like(t_eval)
    for m in model["modes"]:
        g, tau_o, tau_s = m["g"], m["tau_o"], m["tau_s"]
        q = 1.0 if (m["sector"] == "arm" or m["arch_type"] in ("linear", "star")) else (
            m["q"] if m["arch_type"] == "pompom" else max(1.0, float(m["n_seg_half"]))
        )
        if flow == "shear":
            ex = np.exp(-t_eval / tau_o)
            axy = rate * tau_o * (1.0 - ex)
            axx = 2.0 * (rate * tau_o) ** 2 * (1.0 - ex) + 1.0 - 2.0 * (rate ** 2) * tau_o * t_eval * ex
            S_comp = axy / (axx + 2.0)
        else:
            Wi = rate * tau_o
            arg = (2.0 * Wi - 1.0) * t_eval / tau_o
            S_comp = np.empty_like(t_eval)
            for k, (tk, a) in enumerate(zip(t_eval, arg)):
                if a > 60.0:
                    S_comp[k] = 1.0
                else:
                    axx = (1.0 + 2.0 * rate * tk) if abs(1.0 - 2.0 * Wi) < 1e-4 else (1.0 - 2.0 * Wi * math.exp(a)) / (1.0 - 2.0 * Wi)
                    ayy = (1.0 + Wi * math.exp(-(1.0 + Wi) * tk / tau_o)) / (1.0 + Wi)
                    S_comp[k] = (axx - ayy) / (axx + 2.0 * ayy)
        if q <= 1.0 + 1e-9:
            lam = np.ones_like(t_eval)
        else:
            nu_star = 2.0 / (q - 1.0)
            def drhs(t, y):
                l = min(max(y[0], 1.0), q)
                if flow == "shear":
                    e1 = math.exp(-t / tau_o)
                    axy1 = rate * tau_o * (1.0 - e1)
                    axx1 = 2.0 * (rate * tau_o) ** 2 * (1.0 - e1) + 1.0 - 2.0 * (rate ** 2) * tau_o * t * e1
                    ks = rate * axy1 / (axx1 + 2.0)
                else:
                    Wi = rate * tau_o
                    a1 = (2.0 * Wi - 1.0) * t / tau_o
                    if a1 > 60.0:
                        ks = rate
                    else:
                        axx1 = (1.0 + 2.0 * rate * t) if abs(1.0 - 2.0 * Wi) < 1e-4 else (1.0 - 2.0 * Wi * math.exp(a1)) / (1.0 - 2.0 * Wi)
                        ayy1 = (1.0 + Wi * math.exp(-(1.0 + Wi) * t / tau_o)) / (1.0 + Wi)
                        ks = rate * (axx1 - ayy1) / (axx1 + 2.0 * ayy1)
                dl = l * ks - (l - 1.0) * math.exp(min(30.0, nu_star * (l - 1.0))) / tau_s
                return [0.0 if (l >= q and dl > 0) else dl]
            sol = solve_ivp(drhs, (0.0, float(t_eval[-1])), [1.0], method="BDF", t_eval=t_eval, rtol=1e-7, atol=1e-9)
            lam = np.clip(sol.y[0], 1.0, q)
        stress += 3.0 * g * (lam ** 2) * S_comp
    return {"t": t_eval, "stress": stress, "viscosity": stress / rate}


# =============================================================================
# VERIFICATION BLOCKS 1 TO 6
# =============================================================================
def block1_analytical_theorems():
    print("\n" + "=" * 88)
    print("BLOCK 1: EXACT ANALYTICAL THEOREMS, LVE MAXWELL/TROUTON LIMIT & TENSOR INVARIANTS")
    print("=" * 88)
    # 1A. Exact non-stretching orientation + binary CCR theorem
    m_1 = {"modes": [{"g": 1.0, "tau_o": 1.0, "tau_s": 1e-7, "tau_seg_0": 1e-7, "sector": "arm",
                      "arch_type": "linear", "q": 1.0, "n_seg_half": 1, "phi_eff": 1.0,
                      "w_monomer": 1.0, "lambda_max": 100.0}], "alpha": 1.0}
    print("  [1A] Exact single-mode orientation-CCR theorem (beta_CCR,c = 2.0, s_max = 1/(2*sqrt(6))):")
    s_ana_max = 1.0 / (2.0 * math.sqrt(6.0))
    for b in [0.3, 1.0, 1.8, 2.0, 2.5]:
        w_grid = np.geomspace(0.3, 500.0, 32)
        st = solve_hcn_ntt_steady_curve(m_1, "shear", w_grid, beta_ccr=b, use_sorf=False, use_fene=False, use_es=False)
        dln = np.gradient(np.log(st["stress"]), np.log(w_grid))
        ms = float(np.min(dln))
        s_ana_inf = math.sqrt(b / 3.0) / (b + 2.0)
        if b < 2.0:
            wi_pk = 2.0 * math.sqrt(6.0) / (2.0 - b)
            r_pk = solve_hcn_ntt_steady_curve(m_1, "shear", np.array([wi_pk]), beta_ccr=b, use_sorf=False, use_fene=False, use_es=False)
            s_pk = float(r_pk["stress"][0] / 3.0)
            pk_err = abs(s_pk - s_ana_max) / s_ana_max
            assert pk_err < 1e-5 and ms < 0.0
            print(f"       beta={b:.1f}: s(Wi_max={wi_pk:6.2f})={s_pk:.7f} (exact {s_ana_max:.7f}, err={pk_err:.1e}) | minSl={ms:+.4f} BANDING | tr_err={r_pk['tr_err']:.1e}")
        else:
            s_500 = float(st["stress"][-1] / 3.0)
            # Exact finite-Wi analytical root of Wi(x) = 500
            lo_x, hi_x = 1.0, 1e4
            for _ in range(80):
                mx = 0.5 * (lo_x + hi_x)
                wi_m = (1.0 + (2.0 + b) * mx) * math.sqrt(3.0 * mx / (1.0 + b * mx))
                if wi_m < 500.0: lo_x = mx
                else: hi_x = mx
            x500 = 0.5 * (lo_x + hi_x)
            s_500_exact = math.sqrt(x500 * (1.0 + b * x500) / 3.0) / (1.0 + (2.0 + b) * x500)
            err_500 = abs(s_500 - s_500_exact) / s_500_exact
            assert err_500 < 5e-5 and ms >= -1e-6, f"b={b}: s={s_500}, exact={s_500_exact}, ms={ms}"
            print(f"       beta={b:.1f}: s(Wi=500)={s_500:.7f} (exact {s_500_exact:.7f}, s_inf={s_ana_inf:.7f}, err={err_500:.1e}) | minSl={ms:+.4f} MONOTONIC | tr_err={st['tr_err']:.1e}")

    # 1B. Exact LVE Maxwell & Trouton ratio consistency at Wi_d = 1e-4 across all 4 architectures
    print("  [1B] Exact LVE Maxwell & Trouton (3.0000) consistency at Wi_d = 1e-3 across 4 architectures:")
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3
    for label, arch, T_c in [
        ("Linear PS185k",  {"type": "linear", "M": 185.0}, 160.0),
        ("Star 3x90k",     {"type": "star", "f": 3, "Ma": 90.0}, 160.0),
        ("280k-2x22-22k",  {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, 160.0),
        ("PS290k-3-44k",   {"type": "comb", "Mb": 290.0, "na": 3, "Ma": 45.0}, 180.0),
    ]:
        mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te160 * ps_aT_from_160(T_c), 4.48, 1.0, 1.0 / 12.0, modes_per_decade=1.5)
        rate_lin = 1e-3 / mod["tau_d"]
        t_l = np.geomspace(1e-2 * mod["tau_d"], 3.0 * mod["tau_d"], 25)
        r_sh = simulate_hcn_ntt(mod, "shear", rate_lin, t_l, use_sorf=True, use_es=True, U_over_3kT=None, rtol=1e-7, atol=1e-9)
        r_ex = simulate_hcn_ntt(mod, "uext",  rate_lin, t_l, use_sorf=True, use_es=True, U_over_3kT=None, rtol=1e-7, atol=1e-9)
        lve_ex = np.array([sum(mm["g"] * mm["tau_o"] * (1.0 - math.exp(-tt / mm["tau_o"])) for mm in mod["modes"]) for tt in t_l])
        sh_err = float(np.max(np.abs(r_sh["viscosity"] - lve_ex) / lve_ex))
        tr_rat_err = float(np.max(np.abs(r_ex["viscosity"] / (3.0 * r_sh["viscosity"]) - 1.0)))
        tre = max(r_sh["tr_err"], r_ex["tr_err"])
        meig = min(r_sh["min_eig"], r_ex["min_eig"])
        assert sh_err < 2e-3 and tr_rat_err < 2e-3 and tre < 1e-12 and meig > 0.3
        print(f"       {label:16s}: max_LVE_err={sh_err:.2e} | Trouton_err={tr_rat_err:.2e} | tr(S)_err={tre:.1e} | min_eig={meig:.5f}")


def block2_numerical_convergence():
    print("\n" + "=" * 88)
    print("BLOCK 2: STRICT NUMERICAL CONVERGENCE & CRITICAL Wi_b = 0.5 STEADY-STATE CERTIFICATION")
    print("=" * 88)
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3

    # 2A. Critical Wi_b = 0.5 steady state (homotopy vs t=200*tau_b ODE)
    m_crit = {"modes": [{"g": 1.0, "tau_o": 10.0, "tau_s": 1.0, "tau_seg_0": 1.0, "sector": "backbone",
                         "arch_type": "pompom", "q": 10.0, "n_seg_half": 1, "phi_eff": 1.0,
                         "w_monomer": 1.0, "lambda_max": 100.0}], "alpha": 1.0}
    wib_list = np.array([0.49, 0.50, 0.51, 5.00])
    st = solve_hcn_ntt_steady_curve(m_crit, "uext", wib_list / 10.0, beta_ccr=0.0, use_sorf=False, use_fene=False, use_es=False)
    print(f"  [2A] Critical Wi_b=0.5 steady state (homotopy max_res={st['max_scaled_residual']:.2e}, tr_err={st['tr_err']:.1e}):")
    for i, wib in enumerate(wib_list):
        r_long = simulate_hcn_ntt(m_crit, "uext", wib / 10.0, np.array([1000.0, 2000.0]),
                                  beta_ccr=0.0, use_sorf=False, use_fene=False, use_es=False, U_over_3kT=None, rtol=1e-10, atol=1e-12)
        rel = abs(r_long["stress"][-1] - st["stress"][i]) / st["stress"][i]
        assert rel < 1e-12 and r_long["final_rhs_norm"] < 1e-12
        print(f"       Wi_b={wib:4.2f}: homotopy={st['stress'][i]:9.5f}, ODE(200*tb)={r_long['stress'][-1]:9.5f}, rel_diff={rel:.2e}, ODE|rhs|={r_long['final_rhs_norm']:.2e}")

    # 2B. ODE tolerance convergence (1e-5, 1e-7, 1e-9)
    print("  [2B] ODE tolerance convergence (rtol = 1e-5, 1e-7, 1e-9):")
    tol_tests = [
        ("PI90k shear (Wi_R=2.7)",  build_hierarchical_modes({"type": "linear", "M": 94.0}, 3.8e5, 4.82, 0.105, 6.1, 1.0, 1.0 / 12.0), "shear", 0.0677, np.geomspace(0.5, 250.0, 40), False),
        ("100k-2x12-40k dbl-pk",    build_hierarchical_modes({"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, G0_PS, Me_PS, te160 * ps_aT_from_160(180.0), 4.48, 1.0, 1.0 / 12.0), "shear", 30.0, np.geomspace(1e-3, 1.5, 40), True),
        ("280k-2x22-22k pp uext",   build_hierarchical_modes({"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, G0_PS, Me_PS, te160, 4.48, 1.0, 1.0 / 12.0), "uext", 1.0, np.geomspace(1e-2, 3.5, 40), True),
        ("PS290k-14-44k comb uext", build_hierarchical_modes({"type": "comb",   "Mb": 290.0, "na": 14,"Ma": 45.0}, G0_PS, Me_PS, te160 * ps_aT_from_160(180.0), 4.48, 1.0, 1.0 / 12.0), "uext", 1.0, np.geomspace(1e-2, 3.5, 40), True),
    ]
    for label, mod, flow, rate, tev, use_so in tol_tests:
        r5 = simulate_hcn_ntt(mod, flow, rate, tev, use_sorf=use_so, U_over_3kT=None, rtol=1e-5, atol=1e-7)
        r7 = simulate_hcn_ntt(mod, flow, rate, tev, use_sorf=use_so, U_over_3kT=None, rtol=1e-7, atol=1e-9)
        r9 = simulate_hcn_ntt(mod, flow, rate, tev, use_sorf=use_so, U_over_3kT=None, rtol=1e-9, atol=1e-11)
        e59 = float(np.max(np.abs(r5["stress"] - r9["stress"]) / np.maximum(np.abs(r9["stress"]), 1e-12)))
        e79 = float(np.max(np.abs(r7["stress"] - r9["stress"]) / np.maximum(np.abs(r9["stress"]), 1e-12)))
        assert e79 < 1e-5 and r9["tr_err"] < 1e-12 and r9["min_eig"] > 0.0
        print(f"       {label:24s}: err(1e-5 vs 1e-9)={e59:.2e} | err(1e-7 vs 1e-9)={e79:.2e} | tr_err={r9['tr_err']:.1e} | min_eig={r9['min_eig']:.5f}")

    # 2C. Mode discretization convergence (mpd = 1.5, 2.0, 3.0)
    print("  [2C] Mode-discretization convergence (modes_per_decade = 1.5, 2.0, 3.0):")
    for label, arch, T_C in [
        ("280k-2x22-22k (uext 1/s)", {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, 160.0),
        ("PS290k-14-44k (uext 1/s)", {"type": "comb",   "Mb": 290.0, "na": 14,"Ma": 45.0}, 180.0),
    ]:
        te = te160 * ps_aT_from_160(T_C)
        vals = []
        for mpd in [1.5, 2.0, 3.0]:
            mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=mpd)
            r = simulate_hcn_ntt(mod, "uext", 1.0, np.geomspace(1e-2, 3.5, 30), use_sorf=True, U_over_3kT=None)
            vals.append((len(mod["modes"]), mod["eta0"], float(r["stress"][-1])))
        d_eta = abs(vals[1][1] - vals[2][1]) / vals[2][1]
        d_sig = abs(vals[1][2] - vals[2][2]) / vals[2][2]
        print(f"       {label:26s}: M={[v[0] for v in vals]} | d_eta0={d_eta:.2e} | sig(3.5)={[f'{v[2]:.3e}' for v in vals]} (d={d_sig:.2e})")
        assert d_eta < 1e-12 and d_sig < 5e-3


def block3_42polymer_lve_audit():
    print("\n" + "=" * 88)
    print("BLOCK 3: 42-POLYMER GLOBAL FIXED-(alpha, p^2) LVE AUDIT & DEGENERACY RIDGE (PS 28 + PI 14)")
    print("  PS fixed linear-calibrated: G0=2.0e5 Pa, Me=14.5 kg/mol, tau_e(160 C)=2.8e-3 s")
    print("  PI fixed linear-calibrated: G0=3.8e5 Pa, Me=4.82 kg/mol, tau_e(-35 C)=0.105 s")
    print("=" * 88)
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3
    G0_PI, Me_PI, te_m35 = 3.8e5, 4.82, 0.105

    # Exact Roovers/Lentzakis PS & PI comb eta0 from Lentzakis (2014) Tables A1-A2 (dot product sum g_i*tau_i)
    eta_622 = float(np.dot([5.02e-5,1.30e-4,3.34e-4,8.63e-4,2.23e-3,5.74e-3,1.48e-2,3.82e-2,9.87e-2,2.55e-1,6.57e-1,1.69e0,4.37e0,1.13e1,2.91e1,7.51e1,1.94e2,5.00e2],
                           [9.17e4,1.89e5,2.24e5,1.27e5,6.21e4,4.39e4,3.03e4,1.71e4,1.01e4,7.66e3,6.90e3,7.07e3,7.74e3,7.35e3,4.55e3,1.25e3,6.15e0,1.58e1]))
    eta_712 = float(np.dot([2.00e-5,4.73e-5,1.12e-4,2.65e-4,6.26e-4,1.48e-3,3.50e-3,8.28e-3,1.96e-2,4.63e-2,1.09e-1,2.59e-1,6.12e-1,1.45e0,3.42e0,8.10e0,1.92e1,4.53e1,1.07e2,2.53e2,5.99e2,1.42e3,3.35e3,7.92e3],
                           [4.93e5,7.82e5,5.39e5,9.57e3,3.81e4,8.85e4,3.06e4,1.85e4,7.11e3,5.70e3,8.92e3,6.56e3,6.31e3,8.48e3,1.03e4,1.34e4,1.66e4,1.88e4,1.21e4,2.09e4,3.01e4,1.50e4,3.99e3,2.25e3]))
    eta_722 = float(np.dot([2.00e-5,5.12e-5,1.31e-4,3.36e-4,8.62e-4,2.21e-3,5.66e-3,1.45e-2,3.71e-2,9.52e-2,2.44e-1,6.25e-1,1.60e0,4.10e0,1.05e1,2.69e1,6.90e1,1.77e2,4.53e2,1.16e3,2.97e3,7.62e3,1.95e4,5.00e4],
                           [7.78e4,1.68e5,2.25e5,1.53e5,7.22e4,3.83e4,2.79e4,2.01e4,1.27e4,8.23e3,6.30e3,5.66e3,5.42e3,5.63e3,7.21e3,9.54e3,1.14e4,1.31e4,1.46e4,1.33e4,8.04e3,2.64e3,3.78e2,1.05e1]))
    eta_732 = float(np.dot([2.00e-5,4.83e-5,1.16e-4,2.81e-4,6.78e-4,1.64e-3,3.95e-3,9.52e-3,2.30e-2,5.54e-2,1.34e-1,3.23e-1,7.79e-1,1.88e0,4.53e0,1.09e1,2.64e1,6.37e1,1.54e2,3.71e2,8.94e2,2.16e3,5.21e3,1.26e4],
                           [3.67e5,6.00e5,4.19e5,6.76e3,1.10e4,5.61e4,2.91e4,3.25e4,3.74e4,2.76e4,1.73e4,8.46e3,3.66e3,3.01e3,3.32e3,4.44e3,3.94e3,4.10e3,7.13e3,8.51e3,8.51e3,6.74e3,4.28e3,4.17e3]))
    eta_742 = float(np.dot([2.00e-5,5.12e-5,1.31e-4,3.36e-4,8.62e-4,2.21e-3,5.66e-3,1.45e-2,3.71e-2,9.52e-2,2.44e-1,6.25e-1,1.60e0,4.10e0,1.05e1,2.69e1,6.90e1,1.77e2,4.53e2,1.16e3,2.97e3,7.62e3,1.95e4,5.00e4],
                           [2.69e5,5.00e5,3.74e5,8.92e3,1.12e4,4.69e4,2.18e4,1.96e4,2.75e4,2.74e4,2.55e4,2.09e4,1.20e4,4.69e3,2.56e3,2.56e3,2.12e3,2.48e3,2.90e3,2.94e3,3.66e3,2.93e3,1.40e3,1.19e3]))
    eta_pi211 = float(np.dot([1.15e-5,3.00e-5,7.84e-5,2.05e-4,5.34e-4,1.39e-3,3.64e-3,9.50e-3,2.48e-2,6.47e-2,1.69e-1,4.41e-1,1.15e0,3.00e0,7.83e0,2.04e1,5.33e1,1.39e2,3.63e2,9.48e2,2.48e3],
                             [1.06e5,2.25e5,2.77e5,1.60e5,6.18e4,4.21e4,4.64e4,3.47e4,2.00e4,1.78e4,2.10e4,2.26e4,2.46e4,2.81e4,3.40e4,3.96e4,3.57e4,2.02e4,5.43e3,2.22e2,1.60e1]))
    eta_pi254 = float(np.dot([4.02e-6,9.95e-6,2.46e-5,6.09e-5,1.51e-4,3.72e-4,9.21e-4,2.28e-3,5.63e-3,1.39e-2,3.45e-2,8.52e-2,2.11e-1,5.21e-1,1.29e0,3.19e0,7.89e0,1.95e1,4.82e1,1.19e2,2.95e2,7.30e2,1.81e3,4.46e3],
                             [3.54e5,6.51e5,6.26e5,1.67e5,2.37e4,5.56e4,4.83e4,2.97e4,3.45e4,4.56e4,4.88e4,4.43e4,3.76e4,3.17e4,2.13e4,1.40e4,1.15e4,1.01e4,9.15e3,9.40e3,9.54e3,6.51e3,2.34e3,2.85e1]))
    eta_pi472 = float(np.dot([5.29e-6,1.27e-5,3.07e-5,7.39e-5,1.78e-4,4.29e-4,1.03e-3,2.49e-3,6.00e-3,1.44e-2,3.48e-2,8.39e-2,2.02e-1,4.87e-1,1.17e0,2.82e0,6.80e0,1.64e1,3.95e1,9.51e1,2.29e2,5.52e2,1.33e3,3.20e3,7.72e3,1.86e4,4.48e4],
                             [1.84e5,3.62e5,4.50e5,2.56e5,7.36e4,3.79e4,5.18e4,5.05e4,3.30e4,1.73e4,1.01e4,8.54e3,8.97e3,1.06e4,1.25e4,1.38e4,1.50e4,1.72e4,1.97e4,2.24e4,2.76e4,3.48e4,3.59e4,2.55e4,1.08e4,2.50e3,1.03e2]))

    ps_cases = [
        ("PS43k",           "linear", 160, {"type": "linear", "M": 43.0},  3.0e3),
        ("PS90k",           "linear", 160, {"type": "linear", "M": 90.0},  2.5e4),
        ("PS133k",          "linear", 160, {"type": "linear", "M": 133.0}, 9.75e4),
        ("PS185k",          "linear", 160, {"type": "linear", "M": 185.0}, 2.70e5),
        ("Star 11-25k",     "star",   160, {"type": "star", "f": 11, "Ma": 25.0}, 5.1e3),
        ("100k-2x11-9k",    "pompom", 160, {"type": "pompom", "Mb": 100.0, "q": 11, "Ma": 9.0},  6.3e3),
        ("100k-2x12-24k",   "pompom", 160, {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 24.0}, 2.6e4),
        ("100k-2x12-40k",   "pompom", 160, {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, 5.6e4),
        ("100k-2x14-50k",   "pompom", 160, {"type": "pompom", "Mb": 100.0, "q": 14, "Ma": 50.0}, 2.1e5),
        ("100k-2x22-25k",   "pompom", 160, {"type": "pompom", "Mb": 100.0, "q": 22, "Ma": 25.0}, 1.7e4),
        ("220k-2x9-25k",    "pompom", 160, {"type": "pompom", "Mb": 220.0, "q": 9,  "Ma": 25.0}, 1.5e6),
        ("220k-2x10-40k",   "pompom", 160, {"type": "pompom", "Mb": 220.0, "q": 10, "Ma": 40.0}, 4.8e6),
        ("280k-2x22-22k",   "pompom", 160, {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, 8.3e5),
        ("400k-2x9-23k",    "pompom", 160, {"type": "pompom", "Mb": 400.0, "q": 9,  "Ma": 23.0}, 1.9e7),
        ("400k-2x13-40k",   "pompom", 160, {"type": "pompom", "Mb": 400.0, "q": 13, "Ma": 40.0}, 3.5e7),
        ("PS290k-3-44k",    "comb",   180, {"type": "comb", "Mb": 290.0, "na": 3.0,  "Ma": 45.0}, 3.44e5),
        ("PS290k-10-44k",   "comb",   180, {"type": "comb", "Mb": 290.0, "na": 10.4, "Ma": 44.0}, 1.92e6),
        ("PS290k-14-44k",   "comb",   180, {"type": "comb", "Mb": 290.0, "na": 13.8, "Ma": 45.0}, 7.51e5),
        ("PS290k-30-44k",   "comb",   180, {"type": "comb", "Mb": 290.0, "na": 29.8, "Ma": 43.0}, 2.41e5),
        ("PS290k-60-44k",   "comb",   180, {"type": "comb", "Mb": 290.0, "na": 59.5, "Ma": 44.0}, 8.90e4),
        ("PS290k-120-44k",  "comb",   180, {"type": "comb", "Mb": 290.0, "na": 120.0,"Ma": 44.0}, 1.70e5),
        ("PS310k-100-40k",  "comb",   180, {"type": "comb", "Mb": 310.0, "na": 100.0,"Ma": 40.0}, 1.39e5),
        ("PS310k-100-15k",  "comb",   160, {"type": "comb", "Mb": 310.0, "na": 100.0,"Ma": 15.0}, 5.50e5),
        ("PS622",           "comb",   170, {"type": "comb", "Mb": 275.0, "na": 30.0, "Ma": 11.7}, eta_622),
        ("PS712",           "comb",   170, {"type": "comb", "Mb": 860.0, "na": 30.0, "Ma": 6.5},  eta_712),
        ("PS722",           "comb",   170, {"type": "comb", "Mb": 860.0, "na": 28.0, "Ma": 11.7}, eta_722),
        ("PS732",           "comb",   170, {"type": "comb", "Mb": 860.0, "na": 26.0, "Ma": 25.7}, eta_732),
        ("PS742",           "comb",   170, {"type": "comb", "Mb": 860.0, "na": 29.0, "Ma": 47.0}, eta_742),
    ]
    pi_combs = [
        ("PI211", {"type": "comb", "Mb": 157.0, "na": 8.6,  "Ma": 6.3},  eta_pi211),
        ("PI254", {"type": "comb", "Mb": 120.5, "na": 7.1,  "Ma": 18.8}, eta_pi254),
        ("PI472", {"type": "comb", "Mb": 370.0, "na": 17.6, "Ma": 5.8},  eta_pi472),
    ]
    te40 = te_m35 * pi_aT_from_m35(40.0)
    te0 = te_m35 * pi_aT_from_m35(0.0)
    G0_PI_0C = G0_PI * (273.15 / 238.15)

    def eval_grid_pt(alpha, p2):
        by_ps = {"linear": [], "star": [], "pompom": [], "comb": []}
        for _, cls, T_C, arch, e_exp in ps_cases:
            m = build_hierarchical_modes(arch, G0_PS, Me_PS, te160 * ps_aT_from_160(T_C), 4.48, alpha, p2, modes_per_decade=1.5)
            by_ps[cls].append(math.log10(m["eta0_lve"] / e_exp))
        ps_all = float(np.sqrt(np.mean(np.concatenate([np.array(v) for v in by_ps.values()]) ** 2)))
        ps_cls = {k: float(np.sqrt(np.mean(np.array(v) ** 2))) for k, v in by_ps.items()}

        pi_lin, pi_star, pi_comb, pi_saos = [], [], [], []
        for nm, M, e_exp, pts in EMBEDDED_EXP_DATA["pi_lin"]:
            m = build_hierarchical_modes({"type": "linear", "M": M}, G0_PI, Me_PI, te_m35, 6.1, alpha, p2, modes_per_decade=1.5)
            pi_lin.append(math.log10(m["eta0_lve"] / e_exp))
            arr = np.array(pts)
            gp, gpp = eval_SAOS(m, arr[:, 0])
            mk = (arr[:, 0] * te_m35 < 0.3) & (arr[:, 1] > 1e-3 * G0_PI) & (arr[:, 2] > 0.0) & (gp > 0.0) & (gpp > 0.0)
            if np.any(mk):
                pi_saos.append(float(np.sqrt(0.5 * (np.mean(np.log10(gp[mk] / arr[mk, 1]) ** 2) + np.mean(np.log10(gpp[mk] / arr[mk, 2]) ** 2)))))
        for nm, f_a, Ma, e_exp, pts in EMBEDDED_EXP_DATA["pi_star"]:
            m = build_hierarchical_modes({"type": "star", "f": f_a, "Ma": Ma}, 1.0, Me_PI, te40, 6.1, alpha, p2, modes_per_decade=1.5)
            pi_star.append(math.log10(m["eta0_lve"] / e_exp))
        for nm, arch, e_exp in pi_combs:
            m = build_hierarchical_modes(arch, G0_PI_0C, Me_PI, te0, 6.1, alpha, p2, modes_per_decade=1.5)
            pi_comb.append(math.log10(m["eta0_lve"] / e_exp))
        pi_all = float(np.sqrt(np.mean(np.array(pi_lin + pi_star + pi_comb) ** 2)))
        pi_cls = {"linear": float(np.sqrt(np.mean(np.array(pi_lin) ** 2))),
                  "star": float(np.sqrt(np.mean(np.array(pi_star) ** 2))),
                  "comb": float(np.sqrt(np.mean(np.array(pi_comb) ** 2))),
                  "lin_saos": float(np.mean(pi_saos))}
        return ps_all, ps_cls, pi_all, pi_cls

    print(f"  {'alpha':>6s} {'p^2':>7s} | {'PS_28':>6s} {'lin':>5s} {'star':>5s} {'pp':>5s} {'comb':>5s} | {'PI_14':>6s} {'lin':>5s} {'star':>5s} {'comb':>5s} {'linSAOS':>7s}")
    ridge_res = {}
    for a, p2 in [(1.0, 1/40), (1.0, 1/12), (1.0, 1/4), (4/3, 1/40), (4/3, 1/12), (4/3, 1/4)]:
        pt, pc, it, ic = eval_grid_pt(a, p2)
        ridge_res[(round(a, 2), round(p2, 4))] = (pt, pc, it, ic)
        print(f"  {a:6.3f} {p2:7.4f} | {pt:6.3f} {pc['linear']:5.3f} {pc['star']:5.3f} {pc['pompom']:5.3f} {pc['comb']:5.3f} | {it:6.3f} {ic['linear']:5.3f} {ic['star']:5.3f} {ic['comb']:5.3f} {ic['lin_saos']:7.3f}")

    # Verify the degeneracy ridge & exact linear/comb accuracy
    assert ridge_res[(1.0, round(1/12, 4))][1]["linear"] < 0.08
    assert ridge_res[(1.0, round(1/12, 4))][3]["linear"] < 0.06
    assert ridge_res[(1.0, round(1/12, 4))][3]["comb"] < 0.12
    assert ridge_res[(1.33, round(1/40, 4))][2] < 0.20

    # Highlight unentangled-backbone pom-pom plateau modulus crossover (G_Ns = 5/4 G0 phi_b / Z_b vs G0 phi_b^2)
    print("\n  [3B] Unentangled-Backbone Pom-Pom Plateau Crossover (resolving Schussmann 2024 / Wagner 2023):")
    for nm, Mb, q, Ma, GNs_exp in [
        ("100k-2x22-25k (unent)", 100.0, 22, 25.0, 4.2e3),
        ("100k-2x12-40k (unent)", 100.0, 12, 40.0, 4.4e3),
        ("280k-2x22-22k (ent)  ", 280.0, 22, 22.0, 1.0e4),
    ]:
        m = build_hierarchical_modes({"type": "pompom", "Mb": Mb, "q": q, "Ma": Ma}, G0_PS, Me_PS, te160, 4.48, 1.0, 1.0 / 12.0)
        g_tube_naive = G0_PS * (m["phi_inner"] ** 2)
        print(f"       {nm}: Z_bb_eff={m['Z_bb_eff']:4.2f} | exp G_Ns={GNs_exp:7.1e} Pa | HCN crossover={m['G_Ns']:7.1e} Pa | naive G0*phi^2={g_tube_naive:7.1e} Pa")

    # Comb-to-bottlebrush N_b > 1 diagnostic
    print("\n  [3C] Comb-to-Bottlebrush Crossover Diagnostic at N_b = n_a / Z_bb = 1 (PS290k-X-44k, 180 C):")
    te180 = te160 * ps_aT_from_160(180.0)
    Z_bb = 290.0 / Me_PS
    print(f"       {'Sample':15s} | {'N_b':>5s} {'phi_b':>6s} {'Zeff':>5s} | {'eta0_exp':>9s} {'eta0_HCN':>9s} {'exp/HCN':>7s}")
    for nm, na, Ma, e_exp in [
        ("PS290k-3-44k", 3.0, 45.0, 3.44e5), ("PS290k-10-44k", 10.4, 44.0, 1.92e6),
        ("PS290k-14-44k", 13.8, 45.0, 7.51e5), ("PS290k-30-44k", 29.8, 43.0, 2.41e5),
        ("PS290k-60-44k", 59.5, 44.0, 8.90e4), ("PS290k-120-44k", 120.0, 44.0, 1.70e5),
    ]:
        m = build_hierarchical_modes({"type": "comb", "Mb": 290.0, "na": na, "Ma": Ma}, G0_PS, Me_PS, te180, 4.48, 1.0, 1.0 / 12.0)
        print(f"       {nm:15s} | {na/Z_bb:5.2f} {m['phi_inner']:6.3f} {m['Z_bb_eff']:5.2f} | {e_exp:9.2e} {m['eta0_lve']:9.2e} {e_exp/m['eta0_lve']:6.2f}x")


def block4_bob25_bug_proof():
    print("\n" + "=" * 88)
    print("BLOCK 4: EXACT REPRODUCIBLE PROOF OF BoB 2.5 `output_nlin.cpp` L91/100 WEIGHT-SWAP BUG")
    print("  Source: RepTate modified_bob2.5/code/src/calc/nlin/output_nlin.cpp L36-39, L91, L100")
    print("          + bob_calc/pompom/calc_pompom.cpp L76, L88 (no re-normalization!)")
    print("=" * 88)
    print("  [4A] Exact single-bin analytical proof:")
    print(f"       {'Regime':40s} | {'w_split':>7s} | {'corr(rel,hld,sum)':>18s} | {'bug(rel,hld,sum)':>18s}")
    for desc, a, dphi, dst, h_rel, h_hld in [
        ("Arm retraction (phi_ST=phi, alpha=1.0)",  1.0,  1.0, 1.0, True,  True),
        ("Arm retraction (phi_ST=phi, alpha=4/3)",  4/3,  1.0, 1.0, True,  True),
        ("Pure CR-Rouse  (dphi=0, dphi_ST>0)",      1.0,  0.0, 1.0, False, True),
        ("Mixed CR-Rouse (dphi/dphi_ST=0.05, a=1)", 1.0,  0.05,1.0, True,  True),
        ("Terminal reptation (dphi>0, no held)",    1.0,  1.0, 0.0, True,  False),
    ]:
        w = (dphi * (0.5 ** a)) / (dphi * (0.5 ** a) + a * 0.5 * (0.5 ** (a - 1.0)) * dst)
        cr, ch = (w if h_rel else 0.0), ((1.0 - w) if h_hld else 0.0)
        br, bh = ((1.0 - w) if h_rel else 0.0), (w if h_hld else 0.0)
        assert abs((cr + ch) - 1.0) < 1e-12
        print(f"       {desc:40s} | {w:7.4f} | ({cr:.3f},{ch:.3f},{cr+ch:.3f}) | ({br:.3f},{bh:.3f},{br+bh:.3f})")

    print("\n  [4B] Full architectural impact (LVE eta0 conservation & nonlinear extensional viscosity):")
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3
    print(f"       {'Architecture':27s} | {'pureCR':>6s} | {'eta0_bug/cor':>12s} | {'etaE_corr':>10s} {'etaE_buggy':>10s} | {'etaE_err':>8s}")
    for name, arch, alpha, edot in [
        ("Linear PS185k (alpha=1.0)",  {"type": "linear", "M": 185.0},                      1.0, 1.0),
        ("280k-2x22-22k (alpha=1.0)",  {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, 1.0, 5.0),
        ("280k-2x22-22k (alpha=4/3)",  {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, 4/3, 5.0),
        ("100k-2x12-40k (alpha=1.0)",  {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, 1.0, 3.0),
        ("400k-2x13-40k (alpha=1.0)",  {"type": "pompom", "Mb": 400.0, "q": 13, "Ma": 40.0}, 1.0, 2.0),
        ("PS742 comb   (alpha=1.0)",   {"type": "comb",   "Mb": 860.0, "na": 29,"Ma": 47.0}, 1.0, 3.0),
    ]:
        te = te160 * (ps_aT_from_160(170.0) if "PS742" in name else 1.0)
        mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te, 4.48, alpha, 1.0 / 12.0, modes_per_decade=2.0, include_longitudinal_rouse=False)
        Ts, phis, sts = mod["times_lve"], mod["phi_lve"], mod["phi_ST_lve"]
        phi_mid, st_mid = 0.5 * (phis[:-1] + phis[1:]), np.maximum(0.5 * (sts[:-1] + sts[1:]), 1e-30)
        dphi, dst = np.maximum(phis[:-1] - phis[1:], 0.0), np.maximum(sts[:-1] - sts[1:], 0.0)
        dg_esc = G0_PS * (st_mid ** alpha) * dphi
        dg_cr = G0_PS * alpha * phi_mid * (st_mid ** (alpha - 1.0)) * dst
        dg_tot = dg_esc + dg_cr
        tau_f = np.maximum(Ts[:-1], 0.3 * te)
        mask = dg_tot > 1e-8 * G0_PS
        t_v = tau_f[mask]
        n_bins = max(3, int(round(max(0.5, math.log10(float(t_v.max()) / float(t_v.min()))) * 2.0)))
        edges = np.geomspace(float(t_v.min()) * 0.999, float(t_v.max()) * 1.001, n_bins + 1)
        atype = arch["type"]
        q_bb = float(arch["q"]) if atype == "pompom" else (max(1.0, float(arch["na"]) / 2.0) if atype == "comb" else 1.0)
        corr_m, bug_m, n_cr = [], [], 0
        for b in range(n_bins):
            bm = (tau_f >= edges[b]) & (tau_f < edges[b + 1]) & mask
            if not np.any(bm):
                continue
            ge, gc = float(np.sum(dg_esc[bm])), float(np.sum(dg_cr[bm]))
            gk = ge + gc
            tk = float(np.sum(dg_tot[bm] * tau_f[bm]) / gk)
            w = ge / gk
            has_rel = ge > 1e-12 * gk
            has_hld = (gc > 1e-12 * gk) or (float(np.mean(phi_mid[bm])) > 1e-9)
            if (not has_rel) and has_hld:
                n_cr += 1
            is_term = (b == n_bins - 1) and (float(np.mean(phi_mid[bm])) < 0.05) and has_rel
            if is_term:
                has_hld = False
            if atype == "linear":
                q_r, q_h, ts_r, ts_h = 1.0, 1.0, min(tk, mod["tau_R_mol"]), tk
            elif tk <= mod["tau_a"] * 1.01:
                q_r, q_h, ts_r, ts_h = 1.0, q_bb, min(tk, 4.0 * te * ((arch["Ma"] / Me_PS) ** 2)), tk
            else:
                q_r, q_h = (q_bb if is_term else 1.0), q_bb
                ts_r, ts_h = (min(tk, mod["tau_s_bb"]) if is_term else min(tk, 0.25 * mod["tau_s_bb"])), tk
            mk = lambda gv, qv, tsv: {"g": gv, "tau_o": tk, "tau_s": max(tsv, 1e-12), "sector": ("arm" if qv <= 1 else "backbone"), "arch_type": ("linear" if qv <= 1 else "pompom"), "q": qv, "n_seg_half": 1}
            if has_rel and w > 0: corr_m.append(mk(w * gk, q_r, ts_r))
            if has_hld and (1.0 - w) > 0: corr_m.append(mk((1.0 - w) * gk, q_h, ts_h))
            if has_rel and (1.0 - w) > 0: bug_m.append(mk((1.0 - w) * gk, q_r, ts_r))
            if has_hld and w > 0: bug_m.append(mk(w * gk, q_h, ts_h))
        e0c = sum(m["g"] * m["tau_o"] for m in corr_m)
        e0b = sum(m["g"] * m["tau_o"] for m in bug_m)
        t_ev = np.geomspace(1e-2 / edot, 4.0 / edot, 50)
        ec = float(simulate_bob_cea_pompom({"modes": corr_m}, "uext", edot, t_ev)["viscosity"][-1])
        eb = float(simulate_bob_cea_pompom({"modes": bug_m}, "uext", edot, t_ev)["viscosity"][-1])
        if "Linear" in name:
            assert abs(e0b / e0c - 1.0) < 1e-12 and abs(eb / ec - 1.0) < 1e-12
        if "100k-2x12-40k" in name:
            assert e0b / e0c < 0.50  # Proves catastrophic LVE eta0 violation!
        print(f"       {name:27s} | {n_cr:6d} | {e0b/e0c:12.4f} | {ec:10.2e} {eb:10.2e} | {(eb-ec)/ec*100:+7.1f}%")


def block5_nonlinear_experimental_benchmarks():
    print("\n" + "=" * 88)
    print("BLOCK 5: NONLINEAR EXPERIMENTAL BENCHMARKS ACROSS COMMON CHEMISTRIES (ZERO PER-ARCH FITTING)")
    print("=" * 88)
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3
    G0_PI, Me_PI, te_m35 = 3.8e5, 4.82, 0.105

    # 5A. PI90k 11 raw startup shear curves (-35 C)
    print("  [5A] PI90k Raw Startup Shear (11 rates, -35 C; RepTate Auhl et al. 2008):")
    m_pi = build_hierarchical_modes({"type": "linear", "M": 94.0}, G0_PI, Me_PI, te_m35, 6.1, 1.0, 1.0 / 12.0, modes_per_decade=2.0)
    hcn_rms, bob_rms, hcn_ss, bob_ss = [], [], [], []
    print(f"       {'gdot[s-1]':>10s} {'Wi_d':>5s} {'Wi_R':>5s} | {'pk_exp':>9s} {'HCN_pk':>9s} {'BoB_pk':>9s} | {'ss_exp':>9s} {'HCN_ss':>9s} {'BoB_ss':>9s} | {'HCN':>5s} {'BoB':>5s}")
    for gdot, pk_exp, ss_exp, pts in EMBEDDED_EXP_DATA["pi90k_shear"]:
        arr = np.array(pts)
        te, se = arr[:, 0], arr[:, 1]
        rh = simulate_hcn_ntt(m_pi, "shear", gdot, te, beta_ccr=0.3, use_sorf=False, use_fene=True, use_es=True, U_over_3kT=None)
        rb = simulate_bob_cea_pompom(m_pi, "shear", gdot, te)
        mk = se > 0.05 * se.max()
        eh = float(np.sqrt(np.mean(np.log10(np.maximum(rh["stress"][mk], 1e-6) / se[mk]) ** 2)))
        eb = float(np.sqrt(np.mean(np.log10(np.maximum(rb["stress"][mk], 1e-6) / se[mk]) ** 2)))
        hcn_rms.append(eh); bob_rms.append(eb)
        hcn_ss.append(abs(math.log10(rh["stress"][-1] / ss_exp)))
        bob_ss.append(abs(math.log10(rb["stress"][-1] / ss_exp)))
        print(f"       {gdot:10.4e} {gdot*m_pi['tau_d']:5.1f} {gdot*m_pi['tau_R_mol']:5.2f} | {pk_exp:9.2e} {rh['stress'].max():9.2e} {rb['stress'].max():9.2e} | {ss_exp:9.2e} {rh['stress'][-1]:9.2e} {rb['stress'][-1]:9.2e} | {eh:5.3f} {eb:5.3f}")
    m_hr, m_br, m_hs, m_bs = float(np.mean(hcn_rms)), float(np.mean(bob_rms)), float(np.mean(hcn_ss)), float(np.mean(bob_ss))
    assert m_hr < m_br and m_hs < 0.5 * m_bs
    print(f"       --> PI90k MEAN (11 rates): Transient RMS HCN={m_hr:.3f} vs BoB={m_br:.3f} dec | Steady-State HCN={m_hs:.3f} vs BoB={m_bs:.3f} dec")

    # 5B. PS Linear + Stars at 130 C (Huang 2016 / Masubuchi 2021)
    print("\n  [5B] PS Linear + Stars Extensional Collapse at 130 C (Huang 2016 / Masubuchi 2021):")
    te130 = te160 * ps_aT_from_160(130.0)
    edots_s2 = np.array([0.03, 0.1, 0.3])
    for name, arch in [
        ("Lin180 (linear)", {"type": "linear", "M": 180.0}),
        ("Star90 (3x90k)",  {"type": "star", "f": 3, "Ma": 90.0}),
        ("Star20 (90-90-20)", {"type": "star", "arms": [90.0, 90.0, 20.0]}),
    ]:
        mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te130, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=2.0)
        e_hcn, e_nos, e_bob, zmin = [], [], [], 1.0
        for ed in edots_s2:
            t_ev = np.geomspace(1e-2 / ed, 6.0 / ed, 50)
            rh = simulate_hcn_ntt(mod, "uext", ed, t_ev, beta_ccr=0.3, use_sorf=True, sorf_gamma=0.15, use_fene=True, use_es=True, U_over_3kT=None)
            rn = simulate_hcn_ntt(mod, "uext", ed, t_ev, beta_ccr=0.3, use_sorf=False, use_fene=True, use_es=True, U_over_3kT=None)
            rb = simulate_bob_cea_pompom(mod, "uext", ed, t_ev)
            e_hcn.append(float(rh["viscosity"][-1])); e_nos.append(float(rn["viscosity"][-1])); e_bob.append(float(rb["viscosity"][-1]))
            zmin = min(zmin, float(rh["zeta_red"].min()))
        sl_h = float(np.polyfit(np.log10(edots_s2), np.log10(e_hcn), 1)[0])
        sl_n = float(np.polyfit(np.log10(edots_s2), np.log10(e_nos), 1)[0])
        sl_b = float(np.polyfit(np.log10(edots_s2), np.log10(e_bob), 1)[0])
        print(f"       {name:18s}: HCN=[{e_hcn[0]:.2e},{e_hcn[1]:.2e},{e_hcn[2]:.2e}] (sl={sl_h:+.2f}, z_min={zmin:.3f}) | noSORF sl={sl_n:+.2f} | BoB sl={sl_b:+.2f}")
        assert sl_h < -0.25 and sl_n > 0.0 and sl_b < -0.80

    # 5C. PS Pom-Poms (Unentangled & Self-Entangled Backbones at 160 C, Wagner 2023 / Schussmann 2024)
    print("\n  [5C] PS Pom-Poms Extension at 160 C (Wagner 2023 / Schussmann 2024, ZERO fitting):")
    print(f"       {'Pom-Pom':22s} | {'eta0_pr':>9s} {'eta0_ex':>9s} | {'SHF_max':>7s} {'fc(q)':>6s} | {'sig_frac[Pa]':>12s} | {'zeta_min':>8s}")
    for name, Mb, q, Ma, eta_ex in [
        ("100k-2x12-24k (unent)", 100.0, 12, 24.0, 2.6e4),
        ("100k-2x12-40k (unent)", 100.0, 12, 40.0, 5.6e4),
        ("220k-2x9-25k  (ent)",   220.0,  9, 25.0, 1.5e6),
        ("280k-2x22-22k (ent)",   280.0, 22, 22.0, 8.3e5),
        ("400k-2x9-23k  (ent)",   400.0,  9, 23.0, 1.9e7),
        ("400k-2x13-40k (ent)",   400.0, 13, 40.0, 3.5e7),
    ]:
        mod = build_hierarchical_modes({"type": "pompom", "Mb": Mb, "q": q, "Ma": Ma}, G0_PS, Me_PS, te160, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=2.0)
        shf_max, frac_sig, zmin = 0.0, None, 1.0
        for ed in [0.03, 0.3, 1.0, 3.0]:
            t_ev = np.geomspace(1e-2 / ed, 4.0 / ed, 55)
            rh = simulate_hcn_ntt(mod, "uext", ed, t_ev, beta_ccr=0.3, use_sorf=True, sorf_gamma=0.15, use_fene=True, use_es=True, U_over_3kT=32.0)
            lve_e = np.array([3.0 * sum(mm["g"] * mm["tau_o"] * (1.0 - math.exp(-tt / mm["tau_o"])) for mm in mod["modes"]) for tt in t_ev])
            end_i = rh["fracture_idx"] if rh["fracture_idx"] is not None else len(t_ev) - 1
            shf_max = max(shf_max, float(np.max(rh["viscosity"][:end_i + 1] / np.maximum(lve_e[:end_i + 1], 1e-12))))
            zmin = min(zmin, float(rh["zeta_red"][:end_i + 1].min()))
            if rh["fracture_stress"] is not None and frac_sig is None:
                frac_sig = rh["fracture_stress"]
        fc_q = (q ** 2) / math.log(math.sqrt(3.0) * q)
        fstr = f"{frac_sig:12.2e}" if frac_sig is not None else f"{'no frac':>12s}"
        if "100k-2x12" in name:
            assert shf_max > 15.0 and zmin > 0.95  # Strong hardening + self-solvent SORF suppression!
        print(f"       {name:22s} | {mod['eta0']:9.2e} {eta_ex:9.2e} | {shf_max:7.1f} {fc_q:6.1f} | {fstr} | {zmin:8.3f}")

    # 5D. Double Shear Stress Overshoots at 180 C (Masubuchi 2025 & Snijkers 2013)
    print("\n  [5D] Double Shear Overshoot Phase Map at 180 C (strict valley prominence >= 1% of max):")
    te180 = te160 * ps_aT_from_160(180.0)
    def count_true_peaks(gam, s, min_prom=0.01):
        raw = [i for i in range(2, len(s) - 2) if s[i] > s[i - 1] and s[i] > s[i + 1] and s[i] > 0.15 * s.max()]
        kept = []
        for p in raw:
            if not kept:
                kept.append(p)
            else:
                prev = kept[-1]
                valley = float(np.min(s[prev:p + 1]))
                prom = min(s[prev], s[p]) - valley
                if prom >= min_prom * s.max() and gam[p] / gam[prev] > 1.8:
                    kept.append(p)
                elif s[p] > s[prev]:
                    kept[-1] = p
        return kept

    print(f"       {'Architecture':22s} | {'phi_b':>5s} {'td/ta':>8s} | {'Wi_a=1':>7s} {'Wi_a=6':>7s} {'Wi_a=15':>7s} | {'Double-peak (gam1, gam2, sig2/sig1)'}")
    for name, arch, expect_dp in [
        ("Linear PS185k",         {"type": "linear", "M": 185.0},                      False),
        ("Star 3x90k",            {"type": "star", "f": 3, "Ma": 90.0},                False),
        ("100k-2x12-24k (pp)",    {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 24.0}, True),
        ("100k-2x12-40k (pp)",    {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, True),
        ("280k-2x22-22k (pp)",    {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, False),
        ("PS642 comb (Snijkers)", {"type": "comb", "Mb": 275.0, "na": 26, "Ma": 47.0},  True),
        ("PS742 comb",            {"type": "comb", "Mb": 860.0, "na": 29, "Ma": 47.0},  False),
    ]:
        mpd_5d = 1.5 if arch["type"] == "comb" else 2.0
        mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te180, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=mpd_5d)
        ta = mod["tau_a"]
        cols, dp_txt, saw_dp = [], "", False
        for wia in [1.0, 6.0, 15.0]:
            gd = wia / max(ta, 1e-6)
            gam = np.geomspace(0.05, 50.0, 160)
            r = simulate_hcn_ntt(mod, "shear", gd, gam / gd, beta_ccr=0.3, use_sorf=True, sorf_gamma=0.15, use_fene=True, use_es=True, U_over_3kT=None)
            pks = count_true_peaks(gam, r["stress"])
            cols.append("DOUBLE" if len(pks) == 2 else f"{len(pks)}pk")
            if len(pks) == 2:
                saw_dp = True
                if not dp_txt:
                    dp_txt = f"Wi_a={wia:.0f}: gam1={gam[pks[0]]:.2f}, gam2={gam[pks[1]]:.2f} (sig2/sig1={r['stress'][pks[1]]/r['stress'][pks[0]]:.2f})"
        assert saw_dp == expect_dp, f"Double peak mismatch for {name}: got {saw_dp}, expected {expect_dp}"
        print(f"       {name:22s} | {mod['phi_inner']:5.2f} {mod['tau_d']/max(ta,1e-12):8.1e} | {cols[0]:>7s} {cols[1]:>7s} {cols[2]:>7s} | {dp_txt}")

    # Also check exact Masubuchi 2025 shear rates gdot = 10 & 30 s^-1 on 100k-2x12-40k vs 24k!
    m40 = build_hierarchical_modes({"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, G0_PS, Me_PS, te180, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=2.0)
    m24 = build_hierarchical_modes({"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 24.0}, G0_PS, Me_PS, te180, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=2.0)
    gam = np.geomspace(0.05, 40.0, 160)
    p40 = count_true_peaks(gam, simulate_hcn_ntt(m40, "shear", 30.0, gam / 30.0, use_sorf=True, U_over_3kT=None)["stress"], min_prom=0.0005)
    p24 = count_true_peaks(gam, simulate_hcn_ntt(m24, "shear", 30.0, gam / 30.0, use_sorf=True, U_over_3kT=None)["stress"], min_prom=0.0005)
    assert len(p40) == 2 and len(p24) == 1
    print(f"       --> Exact Masubuchi (2025) 30 s^-1 test: 100k-2x12-40k = DOUBLE (gam1={gam[p40[0]]:.2f}, gam2={gam[p40[1]]:.2f}) vs 100k-2x12-24k = 1pk (gam={gam[p24[0]]:.2f})")

    # 5E. Lentzakis (2014) 9 Model PS & PI Combs — Parameter-free tau_seg,0 (ZERO SAOS input!)
    print("\n  [5E] 9 Model PS & PI Combs — Parameter-Free tau_seg,0 (Lentzakis 2014 Table I):")
    te170 = te160 * ps_aT_from_160(170.0)
    te0_pi = te_m35 * pi_aT_from_m35(0.0)
    G0_pi0 = G0_PI * (273.15 / 238.15)
    comb_data = [
        ("PI211", "PI", 157.0,  8.6,  6.3, 0.003,  0.25,  0.22),
        ("PI254", "PI", 120.5,  7.1, 18.8, 0.90,  20.0,  28.0),
        ("PI472", "PI", 370.0, 17.6,  5.8, 0.003,  0.45,  0.30),
        ("PS622", "PS", 275.0, 30.0, 11.7, 0.013,  0.04,  0.09),
        ("PS642", "PS", 275.0, 26.0, 47.0, 2.20,   1.00,  4.60),
        ("PS712", "PS", 860.0, 30.0,  6.5, 0.0016, 0.025, 0.07),
        ("PS722", "PS", 860.0, 28.0, 11.7, 0.0029, 0.12,  0.12),
        ("PS732", "PS", 860.0, 26.0, 25.7, 0.04,   0.90,  1.40),
        ("PS742", "PS", 860.0, 29.0, 47.0, 0.70,  20.0,  14.3),
    ]
    e_hcn_c, e_l13_c = [], []
    print(f"       {'Comb':6s} | {'tseg_fit':>8s} {'Eq13(SAOS)':>10s} {'HCN(0-in)':>9s} {'ratio':>6s}")
    for nm, ch, Mb, na, Ma, ta_e, ts_fit, ts_e13 in comb_data:
        if ch == "PS":
            m = build_hierarchical_modes({"type": "comb", "Mb": Mb, "na": na, "Ma": Ma}, G0_PS, Me_PS, te170, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=1.5)
        else:
            m = build_hierarchical_modes({"type": "comb", "Mb": Mb, "na": na, "Ma": Ma}, G0_pi0, Me_PI, te0_pi, 6.1, 1.0, 1.0 / 12.0, modes_per_decade=1.5)
        e_hcn_c.append(abs(math.log10(m["tau_seg_0"] / ts_fit)))
        e_l13_c.append(abs(math.log10(ts_e13 / ts_fit)))
        print(f"       {nm:6s} | {ts_fit:8.3f} {ts_e13:10.3f} {m['tau_seg_0']:9.3f} {m['tau_seg_0']/ts_fit:6.2f}")
    print(f"       --> Mean |log10 err|: HCN-NTT (0 SAOS input)={np.mean(e_hcn_c):.3f} dec vs Lentzakis Eq.13 (needs SAOS tau_a)={np.mean(e_l13_c):.3f} dec")

    # 5F. DOW 150R LDPE (7 raw shear + 6 raw uext curves at 160 C; Hawke 2015 Table II spectrum)
    print("\n  [5F] DOW 150R LDPE (7 raw .shear + 6 raw .uext, 160 C; Hawke 2015 Table II):")
    hawke_t2 = [
        (5.48e4, 1.00e-2, 1.00e-2, 1), (3.41e4, 1.00e-1, 1.00e-1, 1),
        (1.94e4, 5.00e-1, 5.00e-1, 1), (1.06e4, 2.50e0,  1.25e0,  2),
        (5.05e3, 1.25e1,  4.17e0,  4), (1.98e3, 6.25e1,  1.56e1,  8),
        (5.70e2, 3.12e2,  5.20e1, 12), (1.02e2, 1.56e3,  1.95e2, 16),
    ]
    gs = sum(x[0] for x in hawke_t2)
    mod_dow = {"modes": [{"g": g, "tau_o": td, "tau_s": ts, "tau_seg_0": ts, "sector": ("arm" if q == 1 else "backbone"),
                          "arch_type": ("linear" if q == 1 else "pompom"), "q": float(q), "n_seg_half": 1,
                          "phi_eff": max(0.05, math.sqrt(g / gs)), "w_monomer": g / gs, "lambda_max": 100.0}
                         for g, td, ts, q in hawke_t2], "alpha": 1.0}
    sh_h, sh_b, ex_h, ex_b, ovs_h, ovs_b = [], [], [], [], [], []
    for gd, _, _, pts in EMBEDDED_EXP_DATA["dow_shear"]:
        arr = np.array(pts); te, se = arr[:, 0], arr[:, 1]; mk = se > 0.05 * se.max()
        rh = simulate_hcn_ntt(mod_dow, "shear", gd, te, beta_ccr=0.3, use_sorf=False, use_fene=False, use_es=True, U_over_3kT=None)
        rb = simulate_bob_cea_pompom(mod_dow, "shear", gd, te)
        sh_h.append(float(np.sqrt(np.mean(np.log10(np.maximum(rh["stress"][mk], 1e-6) / se[mk]) ** 2))))
        sh_b.append(float(np.sqrt(np.mean(np.log10(np.maximum(rb["stress"][mk], 1e-6) / se[mk]) ** 2))))
    for ed, _, _, pts in EMBEDDED_EXP_DATA["dow_uext"]:
        arr = np.array(pts); te, se = arr[:, 0], arr[:, 1]; mk = se > 0.05 * se.max()
        rh = simulate_hcn_ntt(mod_dow, "uext", ed, te, beta_ccr=0.3, use_sorf=False, use_fene=False, use_es=True, U_over_3kT=None)
        rb = simulate_bob_cea_pompom(mod_dow, "uext", ed, te)
        ex_h.append(float(np.sqrt(np.mean(np.log10(np.maximum(rh["stress"][mk], 1e-6) / se[mk]) ** 2))))
        ex_b.append(float(np.sqrt(np.mean(np.log10(np.maximum(rb["stress"][mk], 1e-6) / se[mk]) ** 2))))
        t_hi = np.geomspace(1e-2 / ed, 7.0 / ed, 60)
        rh7 = simulate_hcn_ntt(mod_dow, "uext", ed, t_hi, beta_ccr=0.3, use_sorf=False, use_fene=False, use_es=True, U_over_3kT=None)
        rb7 = simulate_bob_cea_pompom(mod_dow, "uext", ed, t_hi)
        ovs_h.append(float(rh7["stress"].max() / rh7["stress"][-1]))
        ovs_b.append(float(rb7["stress"].max() / rb7["stress"][-1]))
    assert np.mean(sh_h) < np.mean(sh_b) and np.mean(ex_h) < np.mean(ex_b) and max(ovs_h) > 1.7 and max(ovs_b) <= 1.001
    print(f"       DOW 150R Shear (7 rates) RMS: HCN={np.mean(sh_h):.3f} vs BoB={np.mean(sh_b):.3f} dec")
    print(f"       DOW 150R Uext  (6 rates) RMS: HCN={np.mean(ex_h):.3f} vs BoB={np.mean(ex_b):.3f} dec | eps=7 overshoot: HCN up to {max(ovs_h):.2f}x vs BoB {max(ovs_b):.2f}x")


def block6_shear_banding_phase_diagram():
    print("\n" + "=" * 88)
    print("BLOCK 6: ARCHITECTURE-RESOLVED STEADY SHEAR-BANDING STABILITY PHASE DIAGRAM (PS, 160 C)")
    print("  Fixed PS params (alpha=1, p^2=1/12, beta_CCR=0.30). Homotopy steady-state solver.")
    print("=" * 88)
    G0_PS, Me_PS, te160 = 2.0e5, 14.5, 2.8e-3
    arch_list = [
        ("Linear PS90k (Z=6.2)",      {"type": "linear", "M": 90.0},                      False),
        ("Linear PS185k (Z=12.8)",    {"type": "linear", "M": 185.0},                     False),
        ("Linear PS290k (Z=20.0)",    {"type": "linear", "M": 290.0},                     False),
        ("Linear PS500k (Z=34.5)",    {"type": "linear", "M": 500.0},                     True),
        ("Linear PS1000k (Z=69.0)",   {"type": "linear", "M": 1000.0},                    True),
        ("Star 3x90k (Z_a=6.2)",      {"type": "star", "f": 3, "Ma": 90.0},               False),
        ("Star 3x130k (Z_a=9.0)",     {"type": "star", "f": 3, "Ma": 130.0},              False),
        ("H-poly 280k-2x2-25k",       {"type": "pompom", "Mb": 280.0, "q": 2,  "Ma": 25.0}, True),
        ("PomPom 280k-2x5-25k",       {"type": "pompom", "Mb": 280.0, "q": 5,  "Ma": 25.0}, True),
        ("PomPom 280k-2x22-22k",      {"type": "pompom", "Mb": 280.0, "q": 22, "Ma": 22.0}, False),
        ("PomPom 400k-2x9-23k",       {"type": "pompom", "Mb": 400.0, "q": 9,  "Ma": 23.0}, False),
        ("PomPom 100k-2x12-40k (un)", {"type": "pompom", "Mb": 100.0, "q": 12, "Ma": 40.0}, False),
        ("Comb 290k-3-44k",           {"type": "comb", "Mb": 290.0, "na": 3,  "Ma": 44.0},  False),
        ("Comb 290k-14-44k",          {"type": "comb", "Mb": 290.0, "na": 14, "Ma": 44.0},  False),
        ("Comb 290k-30-44k",          {"type": "comb", "Mb": 290.0, "na": 30, "Ma": 44.0},  False),
    ]
    print(f"  {'Architecture':26s} | {'phi_b':>5s} {'td/ts':>6s} | {'noSORF minSl':>12s} | {'w/SORF minSl':>12s} {'regime':>8s} | {'tr_err':>7s}")
    for name, arch, exp_band in arch_list:
        mpd_b6 = 1.1 if (arch["type"] == "comb" and arch["na"] >= 20) else 1.5
        mod = build_hierarchical_modes(arch, G0_PS, Me_PS, te160, 4.48, 1.0, 1.0 / 12.0, modes_per_decade=mpd_b6)
        gd_lo = 0.2 / max(mod["tau_d"], 1e-2)
        gd_hi = min(80.0, max(20.0 / max(mod["tau_a"], 1e-3), 200.0 / max(mod["tau_d"], 1e-2)))
        gdots = np.geomspace(gd_lo, gd_hi, 18 if arch["type"] == "comb" else 28)
        r_no = solve_hcn_ntt_steady_curve(mod, "shear", gdots, beta_ccr=0.30, use_sorf=False, use_fene=True, use_es=True)
        r_so = solve_hcn_ntt_steady_curve(mod, "shear", gdots, beta_ccr=0.30, use_sorf=True, sorf_gamma=0.15, use_fene=True, use_es=True)
        ms_no = float(np.min(np.gradient(np.log(np.maximum(r_no["stress"], 1e-30)), np.log(gdots))))
        ms_so = float(np.min(np.gradient(np.log(np.maximum(r_so["stress"], 1e-30)), np.log(gdots))))
        assert (ms_so < 0.0) == exp_band, f"Banding mismatch for {name}: minSl={ms_so}"
        assert max(r_no["tr_err"], r_so["tr_err"]) < 1e-10 and min(r_no["min_eig"], r_so["min_eig"]) > 0.0
        reg = "BANDING" if ms_so < 0.0 else "STABLE"
        print(f"  {name:26s} | {mod['phi_inner']:5.2f} {mod['tau_d']/max(mod['tau_s_bb'],1e-9):6.2f} | {ms_no:+12.4f} | {ms_so:+12.4f} {reg:>8s} | {max(r_no['tr_err'],r_so['tr_err']):7.1e}")


def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-001116 SELF-CONTAINED VERIFICATION SUITE (HCN-NTT)")
    print("=" * 88)
    for fn, name in [
        (block1_analytical_theorems, "Block 1"),
        (block2_numerical_convergence, "Block 2"),
        (block3_42polymer_lve_audit, "Block 3"),
        (block4_bob25_bug_proof, "Block 4"),
        (block5_nonlinear_experimental_benchmarks, "Block 5"),
        (block6_shear_banding_phase_diagram, "Block 6"),
    ]:
        tb = time.time()
        fn()
        print(f"  [{name} completed in {time.time() - tb:.1f} s]")
    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL 6 VERIFICATION BLOCKS & ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.1f} s!")
    print("=" * 88)


if __name__ == "__main__":
    main()
