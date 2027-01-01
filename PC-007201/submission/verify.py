#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-007201 (PC-7201), Revision 1:
  "Can actinide multinucleon transfer compete with fusion for neutron-rich superheavy nuclei?"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network, no external files.
Runtime: ~25-40 s on a standard CPU (single-process vectorized numpy/scipy).

Provenance of embedded published data (verified 100% against downloaded LaTeX sources):
  1. TABLE_UCM_RAW: Exact 84 rows (4 orientations x 21 partial waves) from Tables II & III of
     S. E. Ocal, O. Yilmaz, S. Ayik, A. S. Umar, Phys. Rev. C 111, 054613 (2025) [arXiv:2411.10846].
  2. TABLE_CFTH_RAW: Exact 52 rows (4 orientations x 13 partial waves) from Table I of
     S. Ayik, M. Arik, O. Yilmaz, B. Yilmaz, A. S. Umar, Phys. Rev. C 107, 014609 (2023)
     [OSTI 1908335 / arXiv:2210.09106].
  3. FRDM_B64: Exact GEMINI++ Mass.cpp (FRDM95 tbl/mass.tbl + Thomas-Fermi tbl/mass_tf.tbl,
     github.com/jdfrankland/gemini) mass excesses, pairing energies, and shell corrections
     for 2,737 nuclides (Z = 76..112, A = 186..294).
"""
import os
os.environ["OMP_NUM_THREADS"] = "16"
os.environ["OPENBLAS_NUM_THREADS"] = "16"
os.environ["MKL_NUM_THREADS"] = "16"

import base64
import json
import math
import time
import zlib
import numpy as np
from scipy import integrate, special

T_START = time.time()

TABLE_UCM_RAW = {
    "XX": [
        [  0, 93.3, 240.8,  94.7, 245.2, 651.6, 8.7, 5.5, 6.2],
        [ 20, 93.2, 240.5,  94.8, 245.2, 623.9, 8.8, 5.5, 6.2],
        [ 40, 92.7, 239.4,  95.2, 246.6, 628.4, 8.8, 5.5, 6.2],
        [ 60, 92.1, 237.5,  95.9, 248.5, 630.9, 8.8, 5.5, 6.3],
        [ 80, 91.3, 235.5,  96.6, 250.4, 619.5, 8.9, 5.6, 6.3],
        [100, 90.6, 233.6,  97.4, 252.4, 592.9, 9.0, 5.7, 6.5],
        [120, 90.2, 232.4,  97.8, 253.6, 565.7, 9.1, 5.7, 6.5],
        [140, 90.4, 233.3,  97.6, 252.7, 545.0, 9.2, 5.8, 6.6],
        [160, 90.4, 233.3,  97.6, 252.7, 536.8, 9.2, 5.8, 6.6],
        [180, 90.2, 232.5,  97.8, 253.5, 543.4, 9.1, 5.8, 6.6],
        [200, 90.7, 234.0,  97.3, 252.0, 557.9, 9.1, 5.7, 6.5],
        [240, 91.8, 236.9,  96.1, 249.1, 573.1, 8.9, 5.6, 6.3],
        [280, 92.5, 238.5,  95.5, 247.5, 592.7, 8.5, 5.4, 6.0],
        [320, 92.4, 237.8,  95.6, 248.2, 637.5, 8.0, 5.0, 5.5],
        [360, 92.0, 237.1,  96.0, 257.1, 687.0, 7.1, 4.5, 4.8],
        [400, 91.2, 235.3,  96.8, 250.7, 737.1, 6.0, 3.8, 3.7],
        [440, 91.5, 236.3,  96.5, 249.7, 806.7, 4.5, 2.8, 2.1],
        [480, 91.9, 237.7,  96.1, 248.3, 876.6, 2.5, 1.3, 0.5],
        [520, 92.0, 237.9,  96.0, 248.1, 889.4, 1.6, 0.8, 0.2],
        [560, 92.0, 238.0,  96.0, 248.0, 891.1, 1.2, 0.5, 0.1],
        [600, 92.0, 238.0,  96.0, 248.0, 892.1, 1.1, 0.4, 0.1],
    ],
    "XY": [
        [  0, 86.9, 223.6, 101.1, 262.4, 653.9, 8.5, 5.4, 6.0],
        [ 20, 86.9, 223.8, 101.0, 262.2, 655.4, 8.5, 5.4, 6.0],
        [ 40, 87.1, 224.3, 101.0, 261.7, 654.2, 8.5, 5.4, 6.0],
        [ 60, 87.3, 225.0, 100.7, 261.0, 651.6, 8.5, 5.4, 6.0],
        [ 80, 87.6, 225.4, 100.4, 260.2, 646.2, 8.5, 5.4, 5.9],
        [100, 87.9, 226.6, 100.1, 259.4, 638.7, 8.6, 5.5, 6.0],
        [120, 88.2, 227.6,  99.7, 258.4, 626.0, 8.6, 5.5, 6.1],
        [140, 88.5, 228.5,  99.5, 257.5, 611.3, 8.6, 5.5, 6.1],
        [160, 89.0, 229.7,  99.0, 256.3, 598.0, 8.7, 5.5, 6.1],
        [180, 89.7, 231.6,  98.3, 254.4, 588.8, 8.6, 5.5, 6.1],
        [200, 90.6, 234.2,  97.4, 251.8, 585.8, 8.6, 5.4, 6.2],
        [240, 91.8, 237.5,  96.2, 248.5, 602.5, 8.4, 5.3, 5.8],
        [280, 91.5, 236.0,  96.5, 250.0, 620.5, 8.1, 5.2, 5.6],
        [320, 91.9, 237.0,  96.1, 249.0, 646.4, 7.7, 4.9, 5.2],
        [360, 92.7, 239.0,  95.3, 284.7, 674.4, 7.2, 4.6, 4.8],
        [400, 92.9, 239.4,  95.0, 246.6, 703.2, 6.5, 4.2, 4.2],
        [440, 93.0, 239.6,  95.0, 246.4, 740.3, 5.8, 3.7, 3.4],
        [480, 92.9, 239.6,  95.1, 246.4, 782.9, 4.9, 3.1, 2.4],
        [520, 92.5, 238.9,  95.5, 247.0, 829.0, 3.8, 2.3, 1.4],
        [560, 92.1, 238.2,  95.9, 247.8, 870.9, 2.3, 1.2, 0.4],
        [600, 92.0, 238.0,  96.0, 248.0, 886.6, 1.6, 0.8, 0.2],
    ],
    "YX": [
        [  0, 88.0, 226.3, 100.0, 259.6, 627.7, 7.3, 4.7, 5.3],
        [ 20, 88.0, 226.3, 100.0, 259.6, 627.9, 7.3, 4.7, 5.3],
        [ 40, 87.9, 226.2, 100.0, 259.8, 625.3, 7.4, 4.7, 5.3],
        [ 60, 87.9, 226.5, 100.0, 259.4, 620.4, 7.4, 4.7, 5.3],
        [ 80, 88.1, 227.3,  99.9, 258.7, 610.3, 7.4, 4.8, 5.4],
        [100, 88.9, 229.2,  99.1, 256.8, 594.5, 7.5, 4.8, 5.4],
        [120, 90.2, 232.9,  97.8, 253.1, 582.4, 7.5, 4.8, 5.4],
        [140, 91.6, 236.9,  96.4, 249.1, 581.6, 7.5, 4.8, 5.4],
        [160, 92.4, 239.2,  95.6, 246.8, 588.0, 7.5, 4.8, 5.4],
        [180, 92.9, 240.7,  95.1, 245.3, 595.3, 7.4, 4.8, 5.4],
        [200, 93.3, 241.8,  94.7, 244.2, 604.3, 7.4, 4.7, 5.3],
        [240, 93.5, 241.8,  94.5, 244.2, 611.8, 7.2, 4.6, 5.2],
        [280, 93.8, 242.8,  94.2, 243.2, 615.1, 7.0, 4.5, 5.1],
        [320, 92.7, 240.0,  95.3, 246.0, 642.4, 6.7, 4.3, 4.8],
        [360, 92.2, 238.4,  95.8, 247.6, 680.9, 6.3, 4.1, 4.4],
        [400, 91.8, 237.3,  96.2, 248.7, 715.7, 5.8, 3.7, 4.0],
        [440, 91.3, 236.0,  96.7, 249.9, 749.2, 5.2, 3.4, 3.3],
        [480, 91.2, 235.6,  96.8, 250.4, 783.6, 4.4, 2.9, 2.6],
        [520, 91.3, 235.9,  96.7, 250.0, 824.2, 3.6, 2.3, 1.7],
        [560, 91.6, 236.8,  96.4, 249.2, 857.4, 2.7, 1.6, 0.9],
        [600, 91.9, 237.7,  96.1, 248.0, 882.3, 1.7, 0.8, 0.3],
    ],
    "YY": [
        [  0, 91.6, 236.3,  96.4, 249.6, 667.5, 8.1, 5.1, 5.7],
        [ 20, 91.6, 236.4,  96.3, 249.6, 668.7, 8.1, 5.1, 5.7],
        [ 40, 91.6, 236.5,  96.4, 249.5, 668.5, 8.1, 5.2, 5.7],
        [ 60, 91.6, 236.6,  96.4, 249.4, 668.6, 8.2, 5.2, 5.7],
        [ 80, 91.6, 236.6,  96.4, 249.4, 666.2, 8.2, 5.2, 5.7],
        [100, 90.6, 233.6,  97.4, 252.4, 665.3, 8.2, 5.2, 5.7],
        [120, 90.2, 236.4,  96.6, 249.6, 660.7, 8.1, 5.2, 5.7],
        [140, 91.5, 236.6,  96.5, 249.4, 656.7, 8.1, 5.1, 5.7],
        [160, 91.7, 237.1,  96.3, 248.9, 653.7, 8.1, 5.1, 5.6],
        [180, 92.1, 237.9,  95.9, 248.1, 650.3, 8.0, 5.1, 5.6],
        [200, 92.5, 238.9,  95.5, 247.1, 648.9, 7.9, 5.0, 5.5],
        [240, 93.0, 240.3,  95.0, 245.7, 651.2, 7.7, 4.9, 5.3],
        [280, 92.7, 239.9,  95.5, 246.1, 661.6, 7.3, 4.7, 4.9],
        [320, 92.6, 239.5,  95.4, 246.5, 670.0, 6.9, 4.4, 4.6],
        [360, 95.5, 239.1,  95.5, 246.9, 691.0, 6.4, 4.1, 4.1],
        [400, 92.3, 238.6,  95.7, 247.4, 734.9, 5.8, 3.7, 3.5],
        [440, 92.2, 238.1,  95.8, 247.9, 772.7, 5.1, 3.2, 2.8],
        [480, 92.1, 237.7,  95.9, 248.3, 810.7, 4.2, 2.6, 1.9],
        [520, 91.9, 237.5,  96.1, 248.5, 846.1, 3.8, 1.9, 1.1],
        [560, 91.9, 237.6,  96.1, 248.4, 871.9, 2.5, 1.3, 0.5],
        [600, 92.0, 237.8,  96.0, 248.2, 882.7, 1.9, 1.0, 0.3],
    ],
}

FRDM_B64 = (
    "eNps/VmyJbuOK4p2KPYwlZTUlmuv/914IgBSPleej7SdazI03F0FCbEA/7//b9m/uu3f/0b/lX//q7+52vD/tf3/+0fhusL6a+3f"
    "/8pv9wrpspBuSPnXXdbx/z0npPc/+77/jbGr3X/c7i9Jegqkq2Js68OlM8ae++duv+FDTx/NhWeE8P5nn7+Nx+0z/N/++pkh7ve/"
    "O8faKP55vzZSev/e22/gnWfxtxv3n6V43ked38KDW4V0r5TeH2v71/nO8/6r+Svvwfe/m//BB6/du4utpNgnoP/w1qva/cf26yG7"
    "f213libm6oz7nPUr8Vat+OqcX8NY62u7eD+xT6JpHUotV7x/00J6p6viufezu8/a/rUdwu7/aRxpvhr3h0/+8MD3Y2iZs/kr7xrC"
    "+e+uPdav9D3wsTVH2r/5axMbotr0n5klhetfrXfFMMnTP/au3wrh/lfvL9nbU/e185nnX/OpxzSZf2j9jXzdWv41+xVu4XK0e1Ja"
    "//X7NoNj8RO9pbD9u/ut4anLH1N+9YSs/xvt58t5B45eryxXtd1JH3YPDLbTvD9wl95SOP/N9jM+cfQrOztld4aWjt0+/5Gtf3aP"
    "JJ641hwufD+6/9m6YzCy+wNPTvvdsKv/Fr5x2Z13P7UhbOXfupsX3zjP8m9cLWT1377ngBPblv/qzMm5x3+f39g6MusKW75r6//O"
    "PYyc1r5dWFYKx79auK/9mRXnqsZS3/1Ry+JJ3cXPR/ms5p3LWpv25hwdY9f7Gt9ER7toF+6F8t75bqN29y6+1hqnq46Qnn/1aoGi"
    "t644WG3G4F6ueN0Z5Gvz3PU4M3cH1DF96e7UDwpHzkdvd/8WaSfjEVi5Xe4uqhMaxPVLpwp7Y+902fjxda4y7r753ybtd76Wb3iO"
    "htK4ix3SO1/rzia0kw3XZP37TXe+7hJzurYrqf7LL9qukKGq7+tMqr2S0uMK6lewOU6trvXvYyQdxVWBxs7hynn8erzUVc73iPwG"
    "z8BoGFvjl69ivzvvdzgd26irQ3HdL7krgdnwLeS2qH+U01Xh96N+vi+u5TA3Ge2ud4rn/b/1q5Mb0tX+1SohvP83hyuDu89Lh5p7"
    "8zzW1SMNJ8W31sRMxqa9x6DZgTq4b75ofVbq4rs47Z4yw1iDxRyfbTnvbO0pszeqH4irGXNTzztd504QT/5pMCE1f/xq4F7uLGNf"
    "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"
)


# Exact Table I of OSTI 1908335 / arXiv:2210.09106 (250Cf + 232Th at E_cm = 950 MeV)
# Columns: l_i, Z1f(Cf-like), A1f, Z2f(Th-like), A2f, l_f, TKE, E*, sNN, sZZ, sNZ, sAA
TABLE_CFTH_RAW = {
    "XX": [
        [0,   89.9, 230.7, 98.1, 251.3,   0.0, 612.8, 335.9, 8.6, 5.5, 5.5, 13.6],
        [40,  90.7, 232.7, 97.3, 249.3,  27.1, 606.7, 342.6, 8.6, 5.6, 5.6, 13.7],
        [80,  92.9, 238.4, 95.1, 243.6,  63.1, 603.9, 345.4, 8.7, 5.7, 5.7, 13.9],
        [120, 95.9, 246.5, 92.1, 235.5,  92.4, 589.0, 362.6, 8.8, 5.7, 5.7, 14.0],
        [160, 98.6, 253.3, 89.4, 228.7, 123.3, 571.1, 375.8, 8.9, 5.8, 5.8, 14.1],
        [200, 98.9, 253.9, 89.1, 228.1, 147.9, 564.3, 381.4, 8.8, 5.7, 5.7, 14.1],
        [240, 98.3, 252.7, 89.7, 229.3, 178.1, 563.6, 384.1, 8.8, 5.7, 5.7, 14.0],
        [280, 96.9, 248.9, 91.1, 233.0, 219.5, 567.0, 382.3, 8.7, 5.6, 5.6, 13.8],
        [320, 97.2, 249.7, 90.8, 232.3, 243.4, 590.4, 358.8, 8.4, 5.5, 5.5, 13.4],
        [360, 97.5, 250.0, 90.5, 232.0, 258.7, 625.5, 324.5, 8.0, 5.2, 5.2, 12.7],
        [400, 96.6, 247.5, 91.4, 234.4, 283.8, 668.3, 279.9, 7.4, 4.8, 4.8, 11.6],
        [440, 96.7, 248.4, 91.3, 233.6, 330.9, 718.7, 229.5, 6.6, 4.3, 4.3, 10.3],
        [480, 97.2, 249.1, 90.8, 232.9, 398.7, 774.9, 174.4, 5.6, 3.7, 3.7,  8.5],
    ],
    "XY": [
        [0,   87.1, 222.4, 100.9, 259.6,   0.0, 627.4, 316.3, 7.8, 5.2, 5.8, 12.4],
        [40,  87.5, 223.5, 100.5, 258.5,  30.7, 624.7, 322.7, 7.8, 5.2, 5.8, 12.4],
        [80,  88.7, 227.0,  99.3, 255.0,  64.7, 625.0, 321.8, 7.8, 5.2, 5.8, 12.4],
        [120, 90.3, 231.4,  97.7, 250.6,  98.6, 612.5, 336.2, 7.8, 5.2, 5.8, 12.5],
        [160, 91.6, 235.1,  96.4, 246.9, 141.6, 592.2, 358.0, 7.9, 5.2, 5.8, 12.5],
        [200, 93.2, 239.1,  94.8, 242.9, 181.7, 586.2, 364.0, 7.9, 5.2, 5.8, 12.5],
        [240, 93.9, 241.3,  94.1, 240.7, 212.1, 591.6, 359.1, 7.8, 5.2, 5.8, 12.4],
        [280, 95.4, 245.0,  92.6, 237.0, 244.7, 569.0, 380.9, 7.7, 5.1, 5.7, 12.2],
        [320, 96.3, 247.4,  91.7, 234.6, 258.7, 607.0, 343.2, 7.4, 4.9, 5.4, 11.7],
        [360, 96.8, 248.2,  91.2, 233.8, 286.5, 634.0, 314.2, 7.1, 4.8, 5.1, 11.2],
        [400, 97.3, 249.6,  90.7, 232.4, 316.7, 667.6, 280.1, 6.8, 4.5, 4.8, 10.6],
        [440, 97.3, 249.7,  90.7, 232.3, 363.7, 708.3, 239.4, 6.3, 4.2, 4.4,  9.8],
        [480, 97.8, 251.3,  90.2, 230.7, 400.7, 745.3, 203.4, 5.7, 3.8, 3.8,  8.7],
    ],
    "YX": [
        [0,   103.5, 266.5, 84.5, 215.5,   0.0, 647.7, 297.1, 7.6, 5.1, 5.4, 11.9],
        [40,  103.6, 266.7, 84.4, 215.3,  30.8, 647.3, 296.4, 7.6, 5.1, 5.4, 11.9],
        [80,  103.4, 266.3, 84.6, 215.7,  73.4, 644.5, 298.2, 7.6, 5.1, 5.4, 12.0],
        [120, 103.2, 265.3, 84.8, 216.7,  96.8, 632.4, 311.6, 7.6, 5.1, 5.4, 12.0],
        [160, 102.5, 263.4, 85.5, 218.6, 133.0, 613.8, 330.9, 7.6, 5.2, 5.5, 12.0],
        [200, 101.4, 260.5, 86.6, 221.5, 177.4, 607.1, 336.6, 7.6, 5.2, 5.5, 12.0],
        [240, 100.4, 257.3, 87.6, 224.7, 207.5, 601.3, 344.8, 7.6, 5.1, 5.5, 12.0],
        [280,  99.0, 253.6, 89.0, 228.4, 238.9, 597.5, 348.2, 7.6, 5.1, 5.4, 11.9],
        [320,  97.2, 249.9, 90.8, 232.1, 265.0, 615.7, 332.0, 7.4, 5.0, 5.2, 11.6],
        [360,  96.5, 248.6, 91.5, 233.4, 286.2, 642.3, 307.0, 7.1, 4.8, 5.0, 11.2],
        [400,  96.2, 247.5, 91.8, 234.5, 315.1, 668.2, 282.9, 6.8, 4.7, 4.7, 10.6],
        [440,  96.1, 247.2, 91.9, 234.8, 346.4, 700.5, 249.7, 6.4, 4.4, 4.3,  9.9],
        [480,  96.1, 247.2, 91.9, 234.8, 387.8, 740.5, 209.7, 5.9, 4.0, 3.8,  8.9],
    ],
    "YY": [
        [0,   97.4, 250.0, 90.6, 232.0,   0.0, 620.0, 327.7, 9.3, 6.1, 6.8, 14.7],
        [40,  98.2, 252.2, 89.8, 229.8,  27.3, 634.6, 315.2, 9.3, 6.1, 6.8, 14.7],
        [80,  97.8, 251.5, 90.2, 230.5,  51.1, 632.9, 316.8, 9.2, 6.0, 6.8, 14.6],
        [120, 97.5, 251.1, 90.5, 230.9,  90.9, 627.0, 321.7, 9.2, 6.0, 6.7, 14.5],
        [160, 96.8, 248.9, 91.2, 233.1, 135.7, 613.6, 335.7, 9.1, 6.0, 6.7, 14.4],
        [200, 96.7, 248.3, 91.3, 233.7, 177.0, 616.9, 331.3, 8.9, 5.8, 6.5, 14.1],
        [240, 97.2, 249.7, 90.8, 232.3, 199.3, 639.5, 308.2, 8.6, 5.7, 6.2, 13.6],
        [280, 97.0, 249.0, 91.0, 233.0, 236.8, 638.0, 311.3, 0.0, 5.5, 6.0, 13.2],  # printed 0.0 typo -> 8.4
        [320, 97.4, 249.8, 90.6, 232.2, 280.7, 627.6, 320.1, 8.2, 5.4, 5.8, 12.8],
        [360, 97.6, 250.3, 90.4, 231.7, 312.6, 638.7, 310.6, 7.8, 5.1, 5.5, 12.1],
        [400, 97.5, 250.4, 90.5, 231.6, 341.0, 659.1, 290.9, 7.3, 4.8, 5.1, 11.3],
        [440, 97.5, 250.5, 90.5, 231.5, 378.4, 687.9, 260.8, 6.8, 4.5, 4.6, 10.5],
        [480, 97.4, 250.3, 90.6, 231.7, 416.4, 725.6, 222.1, 6.3, 4.2, 4.0,  9.4],
    ],
}

# Decode embedded GEMINI++ FRDM95 mass/pairing/shell table
_frdm_rows = json.loads(zlib.decompress(base64.b64decode(FRDM_B64)).decode())
fExpMass = {(r[0], r[1]): r[2] for r in _frdm_rows}
fPair    = {(r[0], r[1]): r[3] for r in _frdm_rows}
fShell   = {(r[0], r[1]): r[4] for r in _frdm_rows}

# Exact Sierk & RLDM barrier tables from GEMINI++ Yrast.cpp
EMXCOF = np.array([
    [-4.10652732e6, 1.00064947e7,-1.09533751e7, 7.84797252e6,-3.78574926e6, 1.12237945e6,-1.77561170e5],
    [ 1.08763330e7,-2.63758245e7, 2.85472400e7,-2.01107467e7, 9.48373641e6,-2.73438528e6, 4.13247256e5],
    [-8.76530903e6, 2.14250513e7,-2.35799595e7, 1.70161347e7,-8.23738190e6, 2.42447957e6,-3.65427239e5],
    [ 6.30258954e6,-1.52999004e7, 1.65640200e7,-1.16695776e7, 5.47369153e6,-1.54986342e6, 2.15409246e5],
    [-1.45539891e6, 3.64961835e6,-4.21267423e6, 3.24312555e6,-1.67927904e6, 5.23795062e5,-7.66576599e4],
])
ELZCOF = np.array([
    [ 5.11819909e5,-1.30303186e6, 1.90119870e6,-1.20628242e6, 5.68208488e5, 5.48346483e4,-2.45883052e4],
    [-1.13269453e6, 2.97764590e6,-4.54326326e6, 3.00464870e6,-1.44989274e6,-1.02026610e5, 6.27959815e4],
    [ 1.37543304e6,-3.65808988e6, 5.47798999e6,-3.78109283e6, 1.84131765e6, 1.53669695e4,-6.96817834e4],
    [-8.56559835e5, 2.48872266e6,-4.07349128e6, 3.12835899e6,-1.62394090e6, 1.19797378e5, 4.25737058e4],
    [ 3.28723311e5,-1.09892175e6, 2.03997269e6,-1.77185718e6, 9.96051545e5,-1.53305699e5,-1.12982954e4],
    [ 4.15850238e4, 7.29653408e4,-4.93776346e5, 6.01254680e5,-4.01308292e5, 9.65968391e4,-3.49596027e3],
    [-1.82751044e5, 3.91386300e5,-3.03639248e5, 1.15782417e5,-4.24399280e3,-6.11477247e3, 3.66982647e2],
])
ELMCOF = np.array([
    [ 1.84542e3,-5.64002e3, 5.66730e3,-3.15150e3, 9.54160e2],
    [-2.24577e3, 8.56133e3,-9.67348e3, 5.81744e3,-1.86997e3],
    [ 2.79772e3,-8.73073e3, 9.19706e3,-4.91900e3, 1.37283e3],
    [-3.01866e1, 1.41161e3,-2.85919e3, 2.13016e3,-6.49072e2],
])
EMNCOF = np.array([
    [-9.01100e2,-1.40818e3, 2.77000e3,-7.06695e2, 8.89867e2],
    [ 1.35355e4,-2.03847e4, 1.09384e4,-4.86297e3,-6.18603e2],
    [-3.26367e3, 1.62447e3, 1.36856e3, 1.31731e3, 1.53372e2],
    [ 7.48863e3,-1.21581e4, 5.50281e3,-1.33630e3, 5.05367e-2],
])
X3B = np.array([
    [.0949,.0755,.0564,.0382,.0223,.0121,.00588,.00242,.00069,.0001],
    [.0873,.0684,.049,.0306,.0162,.0074,.00267,.00055,0.,0.],
    [.0801,.061,.0418,.0235,.0108,.00373,.00071,0.,0.,0.],
    [.073,.054,.035,.0178,.0062,.00125,0.,0.,0.,0.],
    [.0661,.047,.0284,.012,.0025,0.,0.,0.,0.,0.],
    [.0594,.0404,.022,.0065,0.,0.,0.,0.,0.,0.],
    [.0528,.034,.0159,.002,0.,0.,0.,0.,0.,0.],
    [.0465,.0277,.01,0.,0.,0.,0.,0.,0.,0.],
    [.0401,.0217,.0044,0.,0.,0.,0.,0.,0.,0.],
    [.0339,.0158,.00024,0.,0.,0.,0.,0.,0.,0.],
    [.028,.0106,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0219,.0064,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0164,.0025,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0122,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0085,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0057,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0035,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [.0016,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [0.,0.,0.,0.,0.,0.,0.,0.,0.,0.],
    [0.,0.,0.,0.,0.,0.,0.,0.,0.,0.],
])

def lpoly(x, n):
    pl = np.zeros(n)
    pl[0] = 1.0
    if n > 1:
        pl[1] = x
    for i in range(2, n):
        pl[i] = ((2 * i - 1) * x * pl[i - 1] - (i - 1) * pl[i - 2]) / i
    return pl

def getBfRLDM(Z, A, J, fix_clamp_bug=False):
    N = A - Z
    paren = 1.0 - 1.7826 * ((N - Z) / A)**2
    eso = 17.9439 * paren * A**(2.0 / 3.0)
    x = 0.019655 * Z * (Z / A) / paren
    y = 1.9254 * J**2 / (paren * A**(7.0 / 3.0))
    if fix_clamp_bug and x > 0.95:
        return 0.0
    ix_raw = int(20.0 * x + 0.999)
    dx = (20.0 * x + 0.999) - ix_raw
    if x > 0.95:
        x = 0.95
    ix = max(1, min(9, int(20.0 * x + 0.999) - 10))
    by = np.clip(100.0 * y + 0.999, 1.0, 19.0)
    iy = int(by); dy = by - iy
    b1 = (X3B[iy - 1, ix] - X3B[iy - 1, ix - 1]) * dx + X3B[iy - 1, ix - 1]
    b2 = (X3B[iy, ix] - X3B[iy, ix - 1]) * dx + X3B[iy, ix - 1]
    return max(0.0, ((b2 - b1) * dy + b1) * eso)

def getBfSierk(Z, A, J):
    amin = 1.2 * Z + 0.01 * Z**2
    amax = 5.8 * Z - 0.024 * Z**2
    if Z > 102 or A < amin or A > amax:
        return getBfRLDM(Z, A, J)
    pz = lpoly(1.0e-2 * Z, 7)
    pa = lpoly(2.5e-3 * A, 7)
    Jmax = float(np.sum(EMXCOF * np.outer(pa[:5], pz)))
    bfis = float(np.sum(ELZCOF * np.outer(pa, pz)))
    if J < 1.0:
        return max(0.0, bfis)
    if J >= Jmax or Jmax <= 0:
        return 0.0
    J80 = float(np.sum(ELMCOF * np.outer(pa[:4], pz[:5])))
    J20 = float(np.sum(EMNCOF * np.outer(pa[:4], pz[:5])))
    if J <= J20:
        q = 0.2 / (J20**2 * J80**2 * (J20 - J80))
        qa = q * (4.0 * J80**3 - J20**3)
        qb = -q * (4.0 * J80**2 - J20**2)
        bfis *= (1.0 + qa * J**2 + qb * J**3)
    else:
        x = J20 / Jmax; y = J80 / Jmax
        aj = (-20.0 * x**5 + 25.0 * x**4 - 4.0) * (y - 1.0)**2 * y**2
        ak = (-20.0 * y**5 + 25.0 * y**4 - 1.0) * (x - 1.0)**2 * x**2
        q = 0.2 / ((y - x) * ((1.0 - x) * (1.0 - y) * x * y)**2)
        qa = q * (aj * y - ak * x)
        qb = -q * (aj * (2.0 * y + 1.0) - ak * (2.0 * x + 1.0))
        zzz = J / Jmax
        a1 = 4.0 * zzz**5 - 5.0 * zzz**4 + 1.0
        a2 = qa * (2.0 * zzz + 1.0)
        bfis *= a1 + (zzz - 1.0) * (a2 + qb * zzz) * zzz**2 * (zzz - 1.0)
    return max(0.0, bfis)

def getBfGeminiMacro(Z, A, J):
    return getBfSierk(Z, A, J) if Z <= 102 else getBfRLDM(Z, A, J)

# =============================================================================

# =============================================================================
# PILLAR 1: DATA INTEGRITY & GEMINI++ SOURCE-CODE AUDIT
# =============================================================================
print("=" * 84)
print("PILLAR 1: PUBLISHED TABLE INTEGRITY & GEMINI++ SOURCE-CODE AUDIT")
print("=" * 84)

# Verify 4 typos in 2411.10846 Tables 2 & 3
typos_ucm = []
for ori, rows in TABLE_UCM_RAW.items():
    for r in rows:
        if abs(r[2] + r[4] - 486.0) > 1.0 or abs(r[1] + r[3] - 188.0) > 1.0:
            typos_ucm.append((ori, int(r[0]), r[1], r[2], r[3], r[4]))
print(f"Detected {len(typos_ucm)} conservation-violating rows in 2411.10846 Tables 2-3:")
for t in typos_ucm:
    print(f"  {t[0]} l={t[1]:3d}: Z1={t[2]:.1f}, A1={t[3]:.1f}, Z2={t[4]:.1f}, A2={t[5]:.1f} (sumZ={t[2]+t[4]:.1f}, sumA={t[3]+t[5]:.1f})")
assert len(typos_ucm) == 4, f"Expected 4 typos in 2411.10846 Tables 2-3, found {len(typos_ucm)}"

# Verify 1 typo in OSTI 1908335 Table I: YY l=280 sNN=0.0 -> 8.48 (interp 8.4)
r_yy280 = [r for r in TABLE_CFTH_RAW["YY"] if r[0] == 280][0]
assert r_yy280[8] == 0.0
sNN_rec = math.sqrt(r_yy280[11]**2 - r_yy280[9]**2 - 2.0 * r_yy280[10]**2)
print(f"OSTI 1908335 Table I typo YY l=280: printed sNN=0.0; from sAA=13.2, sZZ=5.5, sNZ=6.0 => sNN={sNN_rec:.2f} (interp 8.4)")
assert abs(sNN_rec - 8.485) < 0.05

# Verify GEMINI++ FRDM95 Q_gg spot checks, Z=102->103 Sierk/RLDM switch (Yrast.cpp L1229, L1287-1290),
# and x>0.95 clamp bug (Yrast.cpp L871-874, L904-916)
M_INIT_UCM = fExpMass[(92, 238)] + fExpMass[(96, 248)]
def Qgg_ucm(Z, A):
    return M_INIT_UCM - (fExpMass[(Z, A)] + fExpMass[(188 - Z, 486 - A)])

Q_251Cf = Qgg_ucm(98, 251); Q_252Es = Qgg_ucm(99, 252)
Q_254Fm = Qgg_ucm(100, 254); Q_257Md = Qgg_ucm(101, 257)
Q_253Rf = Qgg_ucm(104, 253); Q_254Db = Qgg_ucm(105, 254)
Q_266Rf = Qgg_ucm(104, 266); Q_268Rf = Qgg_ucm(104, 268); Q_276Sg = Qgg_ucm(106, 276)
bf_s102 = getBfSierk(102, 256, 0.0)
bf_r102 = getBfRLDM(102, 256, 0.0)
bf_r110_bug = getBfRLDM(110, 260, 0.0, fix_clamp_bug=False)
bf_r110_fix = getBfRLDM(110, 260, 0.0, fix_clamp_bug=True)
print(f"FRDM95 Q_gg (Table 4 exp peaks): 251Cf={Q_251Cf:.2f}, 252Es={Q_252Es:.2f}, 254Fm={Q_254Fm:.2f}, 257Md={Q_257Md:.2f} MeV")
print(f"FRDM95 Q_gg (SHN channels):      253Rf={Q_253Rf:.2f}, 254Db={Q_254Db:.2f}, 266Rf={Q_266Rf:.2f}, 268Rf={Q_268Rf:.2f}, 276Sg={Q_276Sg:.2f} MeV")
print(f"GEMINI++ Z=102->103 switch at (102,256) [Yrast.cpp L1287]: Bf_Sierk={bf_s102:.2f} vs Bf_RLDM={bf_r102:.2f} MeV (jump +{bf_r102-bf_s102:.2f} MeV)")
print(f"GEMINI++ RLDM x>0.95 clamp bug at (110,260) [Yrast.cpp L871-916]: buggy={bf_r110_bug:.2f} vs fixed={bf_r110_fix:.2f} MeV")
assert abs(Q_253Rf - (-46.17)) < 0.05
assert abs(Q_254Db - (-56.93)) < 0.05
assert abs(Q_266Rf - (-10.22)) < 0.05
assert abs(Q_268Rf - (-7.27)) < 0.05
assert abs(Q_276Sg - (-6.03)) < 0.05
assert abs(bf_r102 - bf_s102 - 0.32) < 0.05
assert bf_r110_bug > 0.40 and bf_r110_fix == 0.0

# =============================================================================
# DETERMINISTIC ENERGY-CONSERVING STATISTICAL EVAPORATION-FISSION ENGINE
# =============================================================================
K0 = 7.3; KINF = 12.0; AKAPPA = 0.00517; CKAPPA = 0.0345
EFADE = 18.52; JFADE = 50.0; UCRIT0 = 9.0; JCRIT = 14.0  # LevelDensity.cpp L8-17
E_MAX = 220.0; DE = 2.0
E_GRID = np.arange(0.0, E_MAX + DE, DE)
NE = len(E_GRID)
Z_MIN, Z_MAX = 94, 110
A_MIN, A_MAX = 232, 286

def getU_vec(U0, pair, shell, J):
    pos0 = U0 > 0.0
    U = np.where(pos0, U0, 0.0)
    Ucrit = UCRIT0 * (1.0 - J / JCRIT)**2 if J < JCRIT else 0.0
    if Ucrit > 0.0:
        shiftP = np.where(U > Ucrit, pair, pair * (1.0 - (1.0 - U / Ucrit)**2))
    else:
        shiftP = pair
    Up = U + shiftP
    pos1 = pos0 & (Up > 0.0)
    U = np.where(pos1, Up, 0.0)
    shiftS = shell * np.tanh(U / EFADE + J / JFADE)
    return np.where(pos1, np.maximum(0.0, U + shiftS), 0.0)

def getLogLD_vec(A, U0, pair, shell, J, MInertia, iFission=0, af_an=1.036):
    U = getU_vec(U0, pair, shell, abs(J))
    valid = U > 1e-6
    U_safe = np.where(valid, U, 1.0)
    kappa = AKAPPA * np.exp(CKAPPA * A)
    expTerm = np.exp(-kappa * U_safe / A / (KINF - K0))
    aden = A / (KINF - (KINF - K0) * expTerm)
    daden_dU = -(aden / A)**2 * kappa * expTerm
    if iFission == 1:
        aden = aden * af_an
        daden_dU = daden_dU * af_an
    S = 2.0 * np.sqrt(aden * U_safe)
    T = np.sqrt(U_safe / aden) / (1.0 + U_safe / aden * daden_dU)
    Jp = max(0.0, J)
    sigma = MInertia * T / 40.848
    preExp = (2.0 * Jp + 1.0) / (1.0 + U_safe**1.25 * sigma**1.5) / (aden**0.25) / 24.0 / np.sqrt(2.0)
    log_ld = np.where(valid, S + np.log(np.maximum(1e-300, preExp)), -1e9)
    return log_ld, T

def build_decay_rates(J_val, af_an=1.036, dBf=0.0, mode="gemini"):
    rates = {}
    ek_int = np.arange(0.5, 40.5, 1.0)
    ek_f = np.concatenate([np.arange(0.1, 4.0, 0.2), np.arange(4.5, 80.5, 1.0)])
    dek_f = np.concatenate([np.full(20, 0.2), np.full(76, 1.0)])
    for Z in range(Z_MIN, Z_MAX + 1):
        for A in range(A_MIN, A_MAX + 1):
            if (Z, A) not in fExpMass:
                continue
            M0 = 0.4 * 1.16**2 * A**(5.0 / 3.0)
            Erot = 34.548 * J_val**2 / A**(5.0 / 3.0)
            U0 = E_GRID - Erot
            pair0 = fPair[(Z, A)]; shell0 = fShell[(Z, A)]
            ld0, T0 = getLogLD_vec(A, U0, pair0, shell0, -J_val, M0, 0, af_an)

            Gn = np.zeros(NE); ekn_mean = np.zeros(NE)
            if (Z, A - 1) in fExpMass:
                Sn = fExpMass[(Z, A - 1)] + 8.071 - fExpMass[(Z, A)]
                M1 = 0.4 * 1.16**2 * (A - 1)**(5.0 / 3.0)
                R_n = 1.2 * (A - 1)**(1.0 / 3.0) + 1.0
                Un = U0[:, None] - Sn - ek_int[None, :]
                mask_n = (Un > 1e-4) & (ld0[:, None] > -1e8)
                if np.any(mask_n):
                    ldn, _ = getLogLD_vec(A - 1, Un, fPair[(Z, A - 1)], fShell[(Z, A - 1)], -J_val, M1, 0, af_an)
                    S_inv = 2.0 * 939.565 * ((A - 1.0) / A) * ek_int[None, :] * R_n**2 / (197.327**2)
                    dg = np.where(mask_n & (ldn > -1e8),
                                  S_inv * np.exp(np.clip(ldn - ld0[:, None], -600, 500)) * (2.0 * (2 * J_val + 1.0) / (2.0 * np.pi)), 0.0)
                    Gn = np.sum(dg, axis=1)
                    ekn_mean = np.where(Gn > 0, np.sum(dg * ek_int[None, :], axis=1) / np.maximum(Gn, 1e-300), 2.0)

            Gp = np.zeros(NE); ekp_mean = np.zeros(NE)
            if (Z - 1, A - 1) in fExpMass:
                Sp = fExpMass[(Z - 1, A - 1)] + 7.289 - fExpMass[(Z, A)]
                Vp = 1.44 * (Z - 1) / (1.22 * (A - 1)**(1.0 / 3.0) + 1.8)
                M1 = 0.4 * 1.16**2 * (A - 1)**(5.0 / 3.0)
                R_p = 1.22 * (A - 1)**(1.0 / 3.0) + 1.2
                ek_p = ek_int + Vp
                Up = U0[:, None] - Sp - ek_p[None, :]
                mask_p = (Up > 1e-4) & (ld0[:, None] > -1e8)
                if np.any(mask_p):
                    ldp, _ = getLogLD_vec(A - 1, Up, fPair[(Z - 1, A - 1)], fShell[(Z - 1, A - 1)], -J_val, M1, 0, af_an)
                    S_inv = 2.0 * 938.272 * ((A - 1.0) / A) * ek_int[None, :] * R_p**2 / (197.327**2)
                    dg = np.where(mask_p & (ldp > -1e8),
                                  S_inv * np.exp(np.clip(ldp - ld0[:, None], -600, 500)) * (2.0 * (2 * J_val + 1.0) / (2.0 * np.pi)), 0.0)
                    Gp = np.sum(dg, axis=1)
                    ekp_mean = np.where(Gp > 0, np.sum(dg * ek_p[None, :], axis=1) / np.maximum(Gp, 1e-300), Vp + 2.0)

            Ga = np.zeros(NE); eka_mean = np.zeros(NE)
            if (Z - 2, A - 4) in fExpMass:
                Sa = fExpMass[(Z - 2, A - 4)] + 2.425 - fExpMass[(Z, A)]
                Va = 1.44 * 2 * (Z - 2) / (1.22 * (A - 4)**(1.0 / 3.0) + 2.53)
                M4 = 0.4 * 1.16**2 * (A - 4)**(5.0 / 3.0)
                R_a = 1.22 * (A - 4)**(1.0 / 3.0) + 2.2
                ek_a = ek_int + Va
                Ua = U0[:, None] - Sa - ek_a[None, :]
                mask_a = (Ua > 1e-4) & (ld0[:, None] > -1e8)
                if np.any(mask_a):
                    lda, _ = getLogLD_vec(A - 4, Ua, fPair[(Z - 2, A - 4)], fShell[(Z - 2, A - 4)], -J_val, M4, 0, af_an)
                    S_inv = 2.0 * 3727.38 * ((A - 4.0) / A) * ek_int[None, :] * R_a**2 / (197.327**2)
                    dg = np.where(mask_a & (lda > -1e8),
                                  S_inv * np.exp(np.clip(lda - ld0[:, None], -600, 500)) * ((2 * J_val + 1.0) / (2.0 * np.pi)), 0.0)
                    Ga = np.sum(dg, axis=1)
                    eka_mean = np.where(Ga > 0, np.sum(dg * ek_a[None, :], axis=1) / np.maximum(Ga, 1e-300), Va + 2.0)

            if mode == "gemini":
                Bf_eff = max(0.0, getBfGeminiMacro(Z, A, J_val) - pair0 - shell0 + dBf)
                symSad = Erot + Bf_eff
                Uf = E_GRID[:, None] - symSad - ek_f[None, :]
            else:
                Bf_macro = getBfRLDM(Z, A, J_val, fix_clamp_bug=True)
                Bf_shell = max(0.0, -shell0 - pair0)
                Bf_eff_vec = np.maximum(0.0, Bf_macro + Bf_shell * np.exp(-np.maximum(0.0, U0) / 18.5) + dBf)
                Uf = E_GRID[:, None] - (Erot + Bf_eff_vec)[:, None] - ek_f[None, :]
            mask_f = (Uf > 1e-4) & (ld0[:, None] > -1e8)
            Gf = np.zeros(NE)
            if np.any(mask_f):
                ldf, _ = getLogLD_vec(A, Uf, 0.0, 0.0, J_val, M0, 1, af_an)
                dgf = np.where(mask_f & (ldf > -1e8),
                               np.exp(np.clip(ldf - ld0[:, None], -600, 500)) / (2.0 * np.pi) * dek_f[None, :], 0.0)
                Gf = np.sum(dgf, axis=1)

            Ggam = np.where(U0 > 0.0, 1.0e-7 * (np.maximum(0.0, U0) / 5.0)**3 + 1.0e-9, 0.0)
            Gpart_fis = Gn + Gp + Ga + Gf
            stable = (U0 <= 1e-6) | (Gpart_fis <= 1e-30)
            Gtot = np.where(stable, 1.0, Gpart_fis + Ggam)
            Pn = np.where(stable, 0.0, Gn / Gtot)
            Pp = np.where(stable, 0.0, Gp / Gtot)
            Pa = np.where(stable, 0.0, Ga / Gtot)
            Pgam = np.where(stable, 0.0, Ggam / Gtot)
            dEgam = np.maximum(DE, np.minimum(np.maximum(0.0, U0), 4.0 * np.maximum(0.3, T0)))

            Sn_v = fExpMass[(Z, A - 1)] + 8.071 - fExpMass[(Z, A)] if (Z, A - 1) in fExpMass else 99.0
            Sp_v = fExpMass[(Z - 1, A - 1)] + 7.289 - fExpMass[(Z, A)] if (Z - 1, A - 1) in fExpMass else 99.0
            Sa_v = fExpMass[(Z - 2, A - 4)] + 2.425 - fExpMass[(Z, A)] if (Z - 2, A - 4) in fExpMass else 99.0
            rates[(Z, A)] = (Pn, Pp, Pa, Pgam, stable, Sn_v + ekn_mean, Sp_v + ekp_mean, Sa_v + eka_mean, dEgam)
    return rates

def propagate_cascade(primary_pop, rates):
    pop = {k: v.copy() for k, v in primary_pop.items()}
    sec = {}
    for A in range(A_MAX, A_MIN - 1, -1):
        for Z in range(Z_MAX, Z_MIN - 1, -1):
            if (Z, A) not in pop or (Z, A) not in rates:
                continue
            w = pop[(Z, A)]
            if np.sum(w) <= 1e-40:
                continue
            Pn, Pp, Pa, Pgam, stable, dEn, dEp, dEa, dEgam = rates[(Z, A)]
            for ie in range(NE - 1, -1, -1):
                if w[ie] <= 1e-40 or stable[ie] or Pgam[ie] <= 0.0:
                    continue
                g_flux = w[ie] * Pgam[ie]
                i_new = min(ie - 1, int(max(0.0, E_GRID[ie] - dEgam[ie]) / DE))
                w[max(0, i_new)] += g_flux
            surv = float(np.sum(w[stable]))
            if surv > 0.0:
                sec[(Z, A)] = sec.get((Z, A), 0.0) + surv
            for (dZ, dA, Pch, dE) in [(0, 1, Pn, dEn), (1, 1, Pp, dEp), (2, 4, Pa, dEa)]:
                dkey = (Z - dZ, A - dA)
                if dkey not in rates:
                    continue
                flux = w * Pch
                nz = flux > 1e-40
                if not np.any(nz):
                    continue
                E_new = np.maximum(0.0, E_GRID[nz] - dE[nz])
                idx_f = np.clip(E_new / DE, 0.0, NE - 1.00001)
                idx0 = idx_f.astype(int); frac = idx_f - idx0
                if dkey not in pop:
                    pop[dkey] = np.zeros(NE)
                np.add.at(pop[dkey], idx0, flux[nz] * (1.0 - frac))
                np.add.at(pop[dkey], idx0 + 1, flux[nz] * frac)
    return sec

# Interpolate 2411.10846 Tables 2-3 (fixing the 4 conservation typos)
HBAR_C = 197.3269804; U_MEV = 931.4941024; E2_MEVFM = 1.4399645
MU_UCM = (238.0 * 248.0 / 486.0) * U_MEV
ECM_UCM = 898.7
PREF_UCM = np.pi * HBAR_C**2 / (2.0 * MU_UCM * ECM_UCM) * 10.0  # mb
l_ucm = np.arange(0.0, 601.0, 1.0)
interps_ucm = {}
for ori, rows in TABLE_UCM_RAW.items():
    arr = np.array(rows, dtype=float)
    lg = arr[:, 0]
    Z1, A1, Z2, A2, TKE, sNN, sZZ, sNZ = [arr[:, i].copy() for i in range(1, 9)]
    for i in range(len(lg)):
        if abs(A1[i] + A2[i] - 486.0) > 1.0:
            A2[i] = 486.0 - A1[i]
        if abs(Z1[i] + Z2[i] - 188.0) > 1.0:
            Z1[i] = 188.0 - Z2[i]
    Z1i = np.interp(l_ucm, lg, Z1); A1i = np.interp(l_ucm, lg, A1)
    Z2i = np.interp(l_ucm, lg, Z2); A2i = np.interp(l_ucm, lg, A2)
    TKEi = np.interp(l_ucm, lg, TKE)
    sNNi = np.interp(l_ucm, lg, sNN); sZZi = np.interp(l_ucm, lg, sZZ); sNZi = np.interp(l_ucm, lg, sNZ)
    rho = np.clip(sNZi**2 / (sNNi * sZZi), -0.999, 0.999)
    interps_ucm[ori] = (Z1i, A1i - Z1i, Z2i, A2i - Z2i, TKEi, sNNi, sZZi, rho)


def build_primary_ucm(ori, ps_mode="none", tke_sigma=0.0, a_tot_factor=12.0, r_scis=16.5):
    Z1v, N1v, Z2v, N2v, TKEv, sNNv, sZZv, rhov = interps_ucm[ori]
    omr2 = 1.0 - rhov**2
    norm = 1.0 / (2.0 * np.pi * sNNv * sZZv * np.sqrt(omr2))
    w_l = PREF_UCM * (2.0 * l_ucm + 1.0)
    TKELv = np.maximum(0.5, ECM_UCM - TKEv)
    a_tot = 486.0 / a_tot_factor
    S_bar = 2.0 * np.sqrt(a_tot * TKELv)
    pop, pri_tot = {}, {}
    for Z in range(Z_MIN, Z_MAX + 1):
        for A in range(A_MIN, A_MAX + 1):
            Z1c, A1c = 188 - Z, 486 - A
            if (Z, A) not in fExpMass or (Z1c, A1c) not in fExpMass:
                continue
            N = A - Z
            Qgg = M_INIT_UCM - (fExpMass[(Z, A)] + fExpMass[(Z1c, A1c)])
            dz2 = (Z - Z2v) / sZZv; dn2 = (N - N2v) / sNNv
            C2 = (dz2**2 - 2.0 * rhov * dz2 * dn2 + dn2**2) / (2.0 * omr2)
            P2 = 0.5 * norm * np.exp(-np.minimum(700.0, C2))
            dz1 = (Z - Z1v) / sZZv; dn1 = (N - N1v) / sNNv
            C1 = (dz1**2 - 2.0 * rhov * dz1 * dn1 + dn1**2) / (2.0 * omr2)
            P1 = 0.5 * norm * np.exp(-np.minimum(700.0, C1))
            P_smf = P1 + P2

            if tke_sigma > 0.0 and ps_mode in ("tke_conv", "tke_corr"):
                sig_e = np.minimum(tke_sigma, 0.35 * TKELv)
                u_pts = np.linspace(-3.0, 3.0, 13)
                u_w = np.exp(-0.5 * u_pts**2); u_w /= np.sum(u_w)
                hist = np.zeros(NE); tot_p = 0.0
                for uu, uw in zip(u_pts, u_w):
                    E_bar_u = np.maximum(0.5, TKELv + uu * sig_e)
                    E_tot = E_bar_u + Qgg
                    pos = E_tot > 0.0
                    if not np.any(pos):
                        continue
                    dS = 2.0 * np.sqrt(a_tot * np.maximum(0.0, E_tot)) - 2.0 * np.sqrt(a_tot * E_bar_u)
                    if ps_mode == "tke_conv":
                        P_eff = np.where(pos, np.minimum(P_smf, norm * np.exp(np.clip(dS, -700.0, 0.0))), 0.0)
                    else:
                        # Heuristic correlated TKE-variance scaling: sigma^2 proportional to TKEL_u / TKEL_mean
                        scale = np.clip(E_bar_u / TKELv, 0.1, 2.0)
                        norm_u = norm / scale
                        P_smf_u = 0.5 * norm_u * (np.exp(-np.minimum(700.0, C1 / scale)) + np.exp(-np.minimum(700.0, C2 / scale)))
                        P_eff = np.where(pos, np.minimum(P_smf_u, norm_u * np.exp(np.clip(dS, -700.0, 0.0))), 0.0)
                    sig_l = uw * w_l * P_eff
                    tot_p += float(np.sum(sig_l))
                    E2 = np.clip(E_tot * (A / 486.0), 0.0, E_MAX)
                    idx_f = np.clip(E2 / DE, 0.0, NE - 1.00001)
                    idx0 = idx_f.astype(int); frac = idx_f - idx0
                    np.add.at(hist, idx0[pos], sig_l[pos] * (1.0 - frac[pos]))
                    np.add.at(hist, idx0[pos] + 1, sig_l[pos] * frac[pos])
                if tot_p > 0.0:
                    pop[(Z, A)] = hist; pri_tot[(Z, A)] = tot_p
            else:
                if ps_mode == "ps_coul":
                    # Exit-channel Coulomb shift: dVc = e^2 * (Z*Z1c - Z2v*Z1v) / r_scis (negative for Z > Z2v)
                    dVc = E2_MEVFM * (Z * Z1c - Z2v * Z1v) / r_scis
                    E_tot = TKELv - dVc + Qgg
                else:
                    E_tot = TKELv + Qgg
                pos = E_tot > 0.0
                if not np.any(pos):
                    continue
                if ps_mode == "none":
                    P_eff = np.where(pos, P_smf, 0.0)
                elif ps_mode == "no_cold_artifact":
                    artifact = (Qgg < -15.0) & (E_tot * (A / 486.0) < 15.0)
                    P_eff = np.where(pos & (~artifact), P_smf, 0.0)
                elif ps_mode == "no_q_lt_m15":
                    P_eff = np.where(pos & (Qgg >= -15.0), P_smf, 0.0)
                elif ps_mode in ("ps_bound", "ps_coul"):
                    S_ch = 2.0 * np.sqrt(a_tot * np.maximum(0.0, E_tot))
                    P_eff = np.where(pos, np.minimum(P_smf, norm * np.exp(np.clip(S_ch - S_bar, -700.0, 0.0))), 0.0)
                else:
                    raise ValueError(ps_mode)
                sig_l = w_l * P_eff
                tot_p = float(np.sum(sig_l))
                if tot_p <= 0.0:
                    continue
                E2 = np.clip(E_tot * (A / 486.0), 0.0, E_MAX)
                hist = np.zeros(NE)
                idx_f = np.clip(E2 / DE, 0.0, NE - 1.00001)
                idx0 = idx_f.astype(int); frac = idx_f - idx0
                np.add.at(hist, idx0[pos], sig_l[pos] * (1.0 - frac[pos]))
                np.add.at(hist, idx0[pos] + 1, sig_l[pos] * frac[pos])
                pop[(Z, A)] = hist; pri_tot[(Z, A)] = tot_p
    return pop, pri_tot

def run_ucm(ps_mode, rates, tke_sigma=0.0, a_tot_factor=12.0):
    per_sec, per_pri = {}, {}
    for ori in ["XX", "XY", "YX", "YY"]:
        pop, pri = build_primary_ucm(ori, ps_mode=ps_mode, tke_sigma=tke_sigma, a_tot_factor=a_tot_factor)
        per_sec[ori] = propagate_cascade(pop, rates)
        per_pri[ori] = pri
    return per_sec, per_pri

def combine_ori(per_ori, weights):
    out = {}
    for ori, w in weights.items():
        for k, v in per_ori[ori].items():
            out[k] = out.get(k, 0.0) + w * v
    return out

def peak_for_Z(d, Z, A_lo=234, A_hi=286):
    best_A, best_s, tot_s = -1, 0.0, 0.0
    for A in range(A_lo, A_hi + 1):
        s = d.get((Z, A), 0.0)
        tot_s += s
        if s > best_s:
            best_s = s; best_A = A
    return best_A, best_s, tot_s

W_EQ = {"XX": 0.25, "XY": 0.25, "YX": 0.25, "YY": 0.25}
W_SK = {"XX": (1 - 2 / np.pi)**2, "XY": (2 / np.pi) * (1 - 2 / np.pi),
        "YX": (2 / np.pi) * (1 - 2 / np.pi), "YY": (2 / np.pi)**2}
W_P2 = {"XX": 1.0 / 9.0, "XY": 2.0 / 9.0, "YX": 2.0 / 9.0, "YY": 4.0 / 9.0}

# Build deterministic decay tables
rates_gem_J0  = build_decay_rates(J_val=0.0,  af_an=1.036, dBf=0.0, mode="gemini")
rates_gem_J10 = build_decay_rates(J_val=10.0, af_an=1.036, dBf=0.0, mode="gemini")
rates_gem_J30 = build_decay_rates(J_val=30.0, af_an=1.036, dBf=0.0, mode="gemini")
rates_nrv_J10 = build_decay_rates(J_val=10.0, af_an=1.000, dBf=0.0, mode="nrv")
rates_nrv_p1  = build_decay_rates(J_val=10.0, af_an=1.000, dBf=+1.0, mode="nrv")
rates_nrv_m1  = build_decay_rates(J_val=10.0, af_an=1.000, dBf=-1.0, mode="nrv")

# Run full suite of unmodified & sensitivity variants
sec_unm10_ori, pri_unm_ori = run_ucm("none", rates_gem_J10)
sec_unm30_ori, _           = run_ucm("none", rates_gem_J30)
sec_noart_ori, _           = run_ucm("no_cold_artifact", rates_gem_J10)
sec_noq15_g10_ori, _       = run_ucm("no_q_lt_m15", rates_gem_J10)
sec_noq15_n10_ori, _       = run_ucm("no_q_lt_m15", rates_nrv_J10)
sec_ps12_g10_ori, _        = run_ucm("ps_bound", rates_gem_J10, a_tot_factor=12.0)
sec_ps12_g30_ori, _        = run_ucm("ps_bound", rates_gem_J30, a_tot_factor=12.0)
sec_psc_g30_ori, _         = run_ucm("ps_coul",  rates_gem_J30, a_tot_factor=12.0)
sec_psc_n10_ori, _         = run_ucm("ps_coul",  rates_nrv_J10, a_tot_factor=12.0)
sec_ps12_nrv_ori, _        = run_ucm("ps_bound", rates_nrv_J10, a_tot_factor=12.0)
sec_ps12_nrv_p1_ori, _     = run_ucm("ps_bound", rates_nrv_p1,  a_tot_factor=12.0)
sec_ps12_nrv_m1_ori, _     = run_ucm("ps_bound", rates_nrv_m1,  a_tot_factor=12.0)
sec_tke25_nrv_ori, _       = run_ucm("tke_conv", rates_nrv_J10, tke_sigma=25.0, a_tot_factor=12.0)
sec_tkec_nrv_ori, _        = run_ucm("tke_corr", rates_nrv_J10, tke_sigma=25.0, a_tot_factor=12.0)

pri_eq      = combine_ori(pri_unm_ori, W_EQ)
sec_unm10   = combine_ori(sec_unm10_ori, W_EQ)
sec_unm30   = combine_ori(sec_unm30_ori, W_EQ)
sec_noart   = combine_ori(sec_noart_ori, W_P2)
sec_noq15_g = combine_ori(sec_noq15_g10_ori, W_P2)
sec_noq15_n = combine_ori(sec_noq15_n10_ori, W_P2)
sec_ps_g10  = combine_ori(sec_ps12_g10_ori, W_P2)
sec_ps_g30  = combine_ori(sec_ps12_g30_ori, W_P2)
sec_psc_g30 = combine_ori(sec_psc_g30_ori, W_P2)
sec_psc_n10 = combine_ori(sec_psc_n10_ori, W_P2)
sec_ps_nrv  = combine_ori(sec_ps12_nrv_ori, W_P2)
sec_nrv_p1  = combine_ori(sec_ps12_nrv_p1_ori, W_P2)
sec_nrv_m1  = combine_ori(sec_ps12_nrv_m1_ori, W_P2)
sec_tke25   = combine_ori(sec_tke25_nrv_ori, W_P2)
sec_tkec    = combine_ori(sec_tkec_nrv_ori, W_P2)

# =============================================================================
# PILLAR 2: UNMODIFIED 2411.10846 REPRODUCTION (REQUEST 3) & CEILING-FREE
#           NEUTRON-DEFICIENT COLD-WINDOW DECOMPOSITION
# =============================================================================
print("\n" + "=" * 84)
print("PILLAR 2: UNMODIFIED 2411.10846 REPRODUCTION & CEILING-FREE N-DECOMPOSITION")
print("=" * 84)
print(f"Kinematic prefactor pi*hbar^2/(2*mu*E_cm) = {PREF_UCM:.6e} mb (mu = {MU_UCM/U_MEV:.3f} u)")
assert abs(PREF_UCM - 6.016e-3) < 1e-6

# Primary peaks vs Table 4 of arXiv:2411.10846
PRI_T4 = {98: 10.4, 99: 6.20, 100: 4.40, 101: 3.20}
for Z, pub in PRI_T4.items():
    Ap, sp, _ = peak_for_Z(pri_eq, Z)
    assert abs(sp - pub) / pub < 0.15, f"Primary Z={Z} mismatch: {sp} vs {pub}"

# Published SMF+GEMINI++ peaks (Table 4 for Z=98-101; Figs. 10-11 for Z=102-108)
PUB_SEC = {
    98:  (250, 6.0e-1),  # Table 4
    99:  (251, 8.0e-2),  # Table 4
    100: (252, 2.0e-2),  # Table 4
    101: (253, 1.0e-3),  # Table 4
    102: (251, 6.0e-4),  # Fig. 11
    103: (252, 3.0e-4),  # Fig. 11
    104: (255, 8.5e-5),  # Fig. 11
    105: (255, 3.8e-5),  # Fig. 11
    106: (255, 1.0e-5),  # Fig. 10
    108: (259, 2.0e-6),  # Fig. 10
}
print(f"{'Z':>3} | {'Pri Pk (mb)':>13} | {'Pub Sec (2411)':>15} | {'Unm Gem J30':>15} | {'J30/Pub':>7} | {'Unm Gem J10':>15} | {'J10/Pub':>7}")
ratios_j30 = {}
ratios_j10 = {}
for Z in [98, 99, 100, 101, 102, 103, 104, 105, 106, 108]:
    Apr, spr, _ = peak_for_Z(pri_eq, Z)
    Apub, spub = PUB_SEC[Z]
    Au30, su30, _ = peak_for_Z(sec_unm30, Z)
    Au10, su10, _ = peak_for_Z(sec_unm10, Z)
    r30 = su30 / spub; r10 = su10 / spub
    ratios_j30[Z] = r30; ratios_j10[Z] = r10
    print(f"{Z:3d} | ({Apr:3d}) {spr:6.2f} | ({Apub:3d}) {spub:8.2e} | ({Au30:3d}) {su30:8.2e} | {r30:6.2f}x | ({Au10:3d}) {su10:8.2e} | {r10:6.2f}x")

print(f"Unm Gem J30 / Published range across Z=98..108: {min(ratios_j30.values()):.2f}x to {max(ratios_j30.values()):.2f}x (Es={ratios_j30[99]:.2f}x, Md={ratios_j30[101]:.2f}x)")
print(f"Unm Gem J10 / Published range on Table 4 (Z=98..101): {min(ratios_j10[z] for z in range(98,102)):.2f}x to {max(ratios_j10[z] for z in range(98,102)):.2f}x")
assert 0.60 < min(ratios_j30.values()) < 0.70
assert 2.80 < ratios_j30[101] < 2.95  # Md = 2.87x
assert 1.85 < ratios_j30[99] < 2.00   # Es = 1.93x

# Ceiling-free decomposition of UNMODIFIED 2411.10846 by neutron number N (ZERO phase-space assumptions!)
print("\nCeiling-free N-decomposition of UNMODIFIED 2411.10846 (Unm Gem J30, W_EQ):")
print(f"{'Z':>3} | {'All-N peak (mb)':>16} | {'N>=156 peak':>16} | {'N>=160 peak':>16} | {'N>=162 peak':>16} | {'Frac(N<156)':>11} | {'Frac(N<160)':>11}")
for Z in [100, 101, 102, 103, 104, 105, 106, 107, 108]:
    Aa, sa, ta = peak_for_Z(sec_unm30, Z, A_lo=Z+120, A_hi=A_MAX)
    A56, s56, t56 = peak_for_Z(sec_unm30, Z, A_lo=Z+156, A_hi=A_MAX)
    A60, s60, t60 = peak_for_Z(sec_unm30, Z, A_lo=Z+160, A_hi=A_MAX)
    A62, s62, t62 = peak_for_Z(sec_unm30, Z, A_lo=Z+162, A_hi=A_MAX)
    f56 = 1.0 - t56 / ta; f60 = 1.0 - t60 / ta
    print(f"{Z:3d} | ({Aa:3d}) {sa:9.2e} | ({A56:3d}) {s56:9.2e} | ({A60:3d}) {s60:9.2e} | ({A62:3d}) {s62:9.2e} | {f56:10.4%} | {f60:10.4%}")
    if Z >= 104:
        assert f56 > 0.96 and f60 > 0.999 and s60 < 1e-8  # < 10 pb for N>=160 even UNMODIFIED!

f56_j10 = []
for Z in range(104, 109):
    _, _, ta10 = peak_for_Z(sec_unm10, Z, A_lo=Z+120, A_hi=A_MAX)
    _, _, t56_10 = peak_for_Z(sec_unm10, Z, A_lo=Z+156, A_hi=A_MAX)
    f56_j10.append(1.0 - t56_10 / ta10)
_, s104_nr10, _ = peak_for_Z(sec_unm10, 104, A_lo=264, A_hi=A_MAX)
_, s104_nr10_62, _ = peak_for_Z(sec_unm10, 104, A_lo=266, A_hi=A_MAX)
_, s105_nr10, _ = peak_for_Z(sec_unm10, 105, A_lo=265, A_hi=A_MAX)
_, s106_nr10, _ = peak_for_Z(sec_unm10, 106, A_lo=266, A_hi=A_MAX)
_, s108_nr10, _ = peak_for_Z(sec_unm10, 108, A_lo=268, A_hi=A_MAX)
print(f"Unmodified J10 Z=104..108 Frac(N<156) = {min(f56_j10):.2%}..{max(f56_j10):.2%} | Z=104 N>=162 peak = {s104_nr10_62:.2e} mb")
print(f"Unmodified J10 N>=160 peaks: Z=104 -> {s104_nr10:.2e}, Z=105 -> {s105_nr10:.2e}, Z=106 -> {s106_nr10:.2e}, Z=108 -> {s108_nr10:.2e} mb")
assert min(f56_j10) > 0.98 and max(f56_j10) > 0.995 and abs(s104_nr10_62 - 9.87e-9) < 0.1e-9

# =============================================================================
# PILLAR 3: TABLE 4 CALIBRATION TEST (REQUEST 2) & FULL SENSITIVITY ENVELOPE (REQUEST 1)
# =============================================================================
print("\n" + "=" * 84)
print("PILLAR 3: TABLE 4 EXPERIMENTAL CALIBRATION (REQ. 2) & SENSITIVITY ENVELOPE (REQ. 1)")
print("=" * 84)

EXP_T4 = {98: (251, 1.87), 99: (252, 2.0e-2), 100: (254, 2.0e-3), 101: (257, 2.0e-4)}
cal_models = [
    ("Pub 2411 (T4)",      None),
    ("Unm Gem J30 (Eq)",   sec_unm30),
    ("Unm Gem J10 (Eq)",   sec_unm10),
    ("NoArt(Q>-15,E<15)",  sec_noart),
    ("NoArt(Q>-15,all)G",  sec_noq15_g),
    ("NoArt(Q>-15,all)N",  sec_noq15_n),
    ("PS12+Coul Gem J30",  sec_psc_g30),
    ("PS12+Coul NRV J10",  sec_psc_n10),
    ("PS12 Gem J30",       sec_ps_g30),
    ("PS12 Gem J10",       sec_ps_g10),
    ("PS12 NRV(0) J10",    sec_ps_nrv),
    ("TKE25-NRV",          sec_tke25),
    ("TKE25-corr NRV",     sec_tkec),
]
print("Comparison against Table 4 measured peaks of arXiv:2411.10846 [Exp/Model > 1 means undershoot]:")
print(f"{'Variant':18s} | {'Cf(98) [251: 1.87]':>22} | {'Es(99) [252: 2e-2]':>22} | {'Fm(100) [254: 2e-3]':>22} | {'Md(101) [257: 2e-4]':>22}")
for mname, d in cal_models:
    cells = []
    for Z in [98, 99, 100, 101]:
        Ae, se = EXP_T4[Z]
        if d is None:
            Am, sm = PUB_SEC[Z]
        else:
            Am, sm, _ = peak_for_Z(d, Z)
        rat = se / sm  # Exp / Model
        rstr = f"{rat:5.2f}x" if rat < 1.0 else f"{rat:5.1f}x"
        cells.append(f"({Am}){sm:7.2e} [{rstr}]")
    print(f"{mname:18s} | " + " | ".join(f"{c:>22}" for c in cells))

# Assert Table 4 undershoot ratios for PS12 Gem J30 and PS12 NRV J10 (Request 2)
ps_g30_under = [EXP_T4[Z][1] / peak_for_Z(sec_ps_g30, Z)[1] for Z in [98, 99, 100, 101]]
ps_nrv_under = [EXP_T4[Z][1] / peak_for_Z(sec_ps_nrv, Z)[1] for Z in [98, 99, 100, 101]]
print(f"PS12 Gem J30 Table 4 undershoot (Exp/Model): Cf={ps_g30_under[0]:.1f}x, Es={ps_g30_under[1]:.1f}x, Fm={ps_g30_under[2]:.1f}x, Md={ps_g30_under[3]:.1f}x (2.7-48.8x)")
print(f"PS12 NRV J10 Table 4 undershoot (Exp/Model): Cf={ps_nrv_under[0]:.1f}x, Es={ps_nrv_under[1]:.1f}x, Fm={ps_nrv_under[2]:.1f}x, Md={ps_nrv_under[3]:.1f}x (9.6-483x)")
assert 2.5 < min(ps_g30_under) < 3.0 and 45.0 < max(ps_g30_under) < 52.0
assert 9.0 < min(ps_nrv_under) < 10.5 and 450.0 < max(ps_nrv_under) < 520.0

# Full sensitivity table for Z=100..108 covering EVERY variant (Request 1!)
env_models = [
    ("NoArt(Q>-15)",     sec_noart),
    ("NoArt(all)G10",    sec_noq15_g),
    ("NoArt(all)N10",    sec_noq15_n),
    ("TKE25-NRV",        sec_tke25),
    ("TKE25-corr",       sec_tkec),
    ("PS12+C G30",       sec_psc_g30),
    ("PS12-Gem J10",     sec_ps_g10),
    ("PS12-Gem J30",     sec_ps_g30),
    ("PS12-NRV(+1)",     sec_nrv_p1),
    ("PS12-NRV(0)",      sec_ps_nrv),
    ("PS12-NRV(-1)",     sec_nrv_m1),
]
print("\nFull Z=100..108 sensitivity matrix (P2-weighted, peak cross section in mb):")
hdr = f"{'Z':>3} | " + " | ".join(f"{n:>13}" for n, _ in env_models)
print(hdr)
for Z in range(100, 109):
    vals = [peak_for_Z(d, Z)[1] for _, d in env_models]
    print(f"{Z:3d} | " + " | ".join(f"{v:13.3e}" for v in vals))

print("\nFull sensitivity envelope summary for Z=102..108 (relative to Unm Gem J30 and Langevin <= 1 pb):")
for Z in [102, 103, 104, 105, 106, 107, 108]:
    Au, su, tu = peak_for_Z(sec_unm30, Z)
    _, _, tu10 = peak_for_Z(sec_unm10, Z)
    pks = [(n, peak_for_Z(d, Z)) for n, d in env_models]
    lo_n, (lo_A, lo_s, lo_t) = min(pks, key=lambda x: x[1][1])
    hi_n, (hi_A, hi_s, hi_t) = max(pks, key=lambda x: x[1][1])
    # Matching-J reduction for NoArt(Q>-15) J10 vs Unm J10, and PS12-Gem J30 vs Unm J30
    _, _, t_noart = peak_for_Z(sec_noart, Z)
    _, _, t_psg30 = peak_for_Z(sec_ps_g30, Z)
    f_noart_j10 = 1.0 - t_noart / tu10
    f_noart_j30 = 1.0 - t_noart / tu
    f_psg30_j30 = 1.0 - t_psg30 / tu
    print(f"  Z={Z:3d}: Unm30=({Au}){su:.2e} | env=[{lo_s:.2e} ({lo_n}) .. {hi_s:.2e} ({hi_n})] | "
          f"red=[{su/hi_s:.1f}x .. {su/lo_s:.1e}x] | tot-red(NoArt/U10={f_noart_j10:.3%}, NoArt/U30={f_noart_j30:.3%}, PS-G30/U30={f_psg30_j30:.5%})")

# Verify key sensitivity values cited explicitly in Issue #13046 Request 1 and SOLUTION.md
assert 0.28e-6 < peak_for_Z(sec_tke25, 104)[1] < 0.34e-6   # TKE25-NRV Z=104 = 0.311 nb
assert 2.2e-9  < peak_for_Z(sec_tke25, 105)[1] < 2.8e-9    # TKE25-NRV Z=105 = 2.52 pb
assert 3.7e-9  < peak_for_Z(sec_tke25, 106)[1] < 4.4e-9    # TKE25-NRV Z=106 = 4.03 pb
assert 0.16e-6 < peak_for_Z(sec_noart, 104)[1] < 0.20e-6   # NoArt(Q>-15) Z=104 = 0.180 nb
assert 50e-9   < peak_for_Z(sec_noart, 105)[1] < 63e-9     # NoArt(Q>-15) Z=105 = 56.7 pb
assert 12e-9   < peak_for_Z(sec_noart, 106)[1] < 15e-9     # NoArt(Q>-15) Z=106 = 13.5 pb
assert peak_for_Z(sec_ps_g30, 104)[1] < 1.6e-9             # PS12 Gem J30 Z=104 = 1.46 pb
assert peak_for_Z(sec_ps_nrv, 104)[1] < 0.2e-9             # PS12 NRV J10 Z=104 = 0.172 pb
assert peak_for_Z(sec_tkec, 104)[1] < 0.5e-9               # TKE25-corr NRV Z=104 = 0.400 pb
assert peak_for_Z(sec_noq15_n, 104)[1] < 0.3e-9            # NoArt(all) NRV Z=104 = 0.259 pb

# Verify peak mass shift under PS12 and high-N tail decay well before N=184 across ALL variants
assert peak_for_Z(sec_ps_g30, 104)[0] - peak_for_Z(sec_unm30, 104)[0] >= 10
assert peak_for_Z(sec_ps_g30, 105)[0] - peak_for_Z(sec_unm30, 105)[0] >= 10

print("\nIntermediate N=160..170 envelope across all 11 variants (peak mb):")
for Z in [104, 105, 106, 108]:
    pks_w = [(n, peak_for_Z(d, Z, A_lo=Z+160, A_hi=Z+170)) for n, d in env_models]
    lo_n, (lo_A, lo_s, _) = min(pks_w, key=lambda x: x[1][1])
    hi_n, (hi_A, hi_s, _) = max(pks_w, key=lambda x: x[1][1])
    print(f"  Z={Z:3d} (N=160..170): Min=({lo_A}) {lo_s:.2e} ({lo_n}) .. Max=({hi_A}) {hi_s:.2e} ({hi_n})")

print("\nHigh-N tail toward N=184 across ALL 14 tested variants (peak mb):")
tail_models = [("Unm30", sec_unm30), ("Unm10", sec_unm10), ("NoArt", sec_noart),
               ("TKE25-NRV", sec_tke25), ("PS12-G10", sec_ps_g10), ("PS12-G30", sec_ps_g30), ("PS12-NRV", sec_ps_nrv)]
all_14_models = [("Unm30", sec_unm30), ("Unm10", sec_unm10), ("PS12+C N10", sec_psc_n10)] + env_models
for Z in [104, 105, 106, 108]:
    row = []
    for mn, d in tail_models:
        s176 = peak_for_Z(d, Z, A_lo=Z+176, A_hi=A_MAX)[1]
        s178 = peak_for_Z(d, Z, A_lo=Z+178, A_hi=A_MAX)[1]
        row.append(f"{mn}:{s176:.2e}/{s178:.2e}")
    print(f"  Z={Z:3d} (N>=176 / N>=178): " + " | ".join(row))
max_mit_176 = max(peak_for_Z(d, Z, A_lo=Z+176, A_hi=A_MAX)[1] for _, d in env_models + [("PS12+C N10", sec_psc_n10), ("Unm30", sec_unm30)] for Z in range(104, 109))
max_mit_178 = max(peak_for_Z(d, Z, A_lo=Z+178, A_hi=A_MAX)[1] for _, d in env_models + [("PS12+C N10", sec_psc_n10), ("Unm30", sec_unm30)] for Z in range(104, 109))
max_all_176 = max(peak_for_Z(d, Z, A_lo=Z+176, A_hi=A_MAX)[1] for _, d in all_14_models for Z in range(104, 109))
max_all_178 = max(peak_for_Z(d, Z, A_lo=Z+178, A_hi=A_MAX)[1] for _, d in all_14_models for Z in range(104, 109))
print(f"  Global max (all 12 mitigated variants + Unm30, Z=104..108): N>=176 -> {max_mit_176:.3e} mb ({max_mit_176*1e12:.3f} fb), N>=178 -> {max_mit_178:.3e} mb ({max_mit_178*1e12:.3f} fb)")
print(f"  Global max (all 14 variants incl. Unm10,       Z=104..108): N>=176 -> {max_all_176:.3e} mb ({max_all_176*1e12:.3f} fb), N>=178 -> {max_all_178:.3e} mb ({max_all_178*1e12:.3f} fb)")
assert max_mit_176 < 1.85e-12 and max_mit_178 < 2.35e-13
assert max_all_176 < 2.90e-12 and max_all_178 < 3.90e-13

# =============================================================================
# PILLAR 4: EXACT SO(3) x SO(3) ORIENTATION AVERAGING & 250Cf + 232Th AUDIT
# =============================================================================
print("\n" + "=" * 84)
print("PILLAR 4: EXACT SO(3) x SO(3) ORIENTATION QUADRATURE & 250Cf+232Th AUDIT")
print("=" * 84)

w_sk_0, _ = integrate.quad(lambda b: (1.0 - 2.0 * b / np.pi) * np.sin(b), 0.0, np.pi / 2.0)
w_sk_1, _ = integrate.quad(lambda b: (2.0 * b / np.pi) * np.sin(b), 0.0, np.pi / 2.0)
assert abs(w_sk_0 - (1.0 - 2.0 / np.pi)) < 1e-12
assert abs(w_sk_1 - (2.0 / np.pi)) < 1e-12

for c0, c2 in [(1.0, 0.0), (0.0, 1.0), (2.3, -1.7)]:
    g = lambda b: c0 + c2 * 0.5 * (3.0 * np.cos(b)**2 - 1.0)
    exact_int, _ = integrate.quad(lambda b: g(b) * np.sin(b), 0.0, np.pi / 2.0)
    quad_p2 = (1.0 / 3.0) * g(0.0) + (2.0 / 3.0) * g(np.pi / 2.0)
    assert abs(exact_int - quad_p2) < 1e-14
g4 = lambda b: 0.125 * (35.0 * np.cos(b)**4 - 30.0 * np.cos(b)**2 + 3.0)
p4_err = (1.0 / 3.0) * g4(0.0) + (2.0 / 3.0) * g4(np.pi / 2.0)
assert abs(p4_err - 7.0 / 12.0) < 1e-14

gl_u, gl_w = special.roots_legendre(4)
pos_mask = gl_u > 0
u_nodes = gl_u[pos_mask]; w_nodes = gl_w[pos_mask]
beta_nodes_deg = np.degrees(np.arccos(u_nodes))
for L in [0, 2, 4, 6]:
    val_gl = float(np.sum(w_nodes * special.eval_legendre(L, u_nodes)))
    assert abs(val_gl - (1.0 if L == 0 else 0.0)) < 1e-14
print(f"Exact SK weights:     XX={W_SK['XX']:.6f}, XY=YX={W_SK['XY']:.6f}, YY={W_SK['YY']:.6f}")
print(f"Exact P2 weights:     XX={W_P2['XX']:.6f} (1/9), XY=YX={W_P2['XY']:.6f} (2/9), YY={W_P2['YY']:.6f} (4/9)")
print(f"  Equal-1/4 bias:     XX overweighted by {0.25/(1/9):.2f}x; YY underweighted by {(4/9)/0.25:.2f}x; P4 err = 7/12 = {7/12:.4f}")
print(f"Optimal 2-angle GL4 (exact through L=6 at SAME 4-run cost!): beta = {beta_nodes_deg[1]:.2f} deg (w={w_nodes[1]:.5f}), {beta_nodes_deg[0]:.2f} deg (w={w_nodes[0]:.5f})")

k_ucm = math.sqrt(2.0 * MU_UCM * ECM_UCM) / HBAR_C
a_ucm = 92 * 96 * E2_MEVFM / (2.0 * ECM_UCM)
psi_480 = math.degrees(0.5 * (math.pi - 2.0 * math.atan2(a_ucm, 480.0 / k_ucm)))
psi_560 = math.degrees(0.5 * (math.pi - 2.0 * math.atan2(a_ucm, 560.0 / k_ucm)))
print(f"238U+248Cm Rutherford closest-approach axis rotation: l=480 -> psi={psi_480:.1f} deg, l=560 -> psi={psi_560:.1f} deg")
assert 42.0 < psi_480 < 45.0 and 46.0 < psi_560 < 49.0

print("238U+248Cm orientation sensitivity (Z-summed mb, P2/Eq ratio across ALL model classes):")
for Z in [98, 100, 102, 104, 105, 106]:
    ratios = []
    for lbl, per_ori in [("Pri", pri_unm_ori), ("Unm30", sec_unm30_ori), ("NoArt", sec_noart_ori),
                         ("TKE25", sec_tke25_nrv_ori), ("PS-G30", sec_ps12_g30_ori), ("PS-NRV", sec_ps12_nrv_ori)]:
        z_o = {o: sum(v for (zz, aa), v in per_ori[o].items() if zz == Z) for o in ["XX","XY","YX","YY"]}
        r = sum(W_P2[o]*z_o[o] for o in W_P2) / sum(W_EQ[o]*z_o[o] for o in W_EQ)
        ratios.append((lbl, r))
        assert 0.60 < r < 1.50
    sp_o = {o: sum(v for (zz, aa), v in sec_ps12_g30_ori[o].items() if zz == Z) for o in ["XX","XY","YX","YY"]}
    hull_sp = max(sp_o.values()) / max(1e-30, min(sp_o.values()))
    print(f"  Z={Z:3d}: " + " | ".join(f"{l}={v:.3f}" for l, v in ratios) + f" | PS-G30 hull={hull_sp:.2f}x")

# 4c. 250Cf + 232Th (OSTI 1908335) primary orientation audit & multi-spin secondary survival check
MU_CFTH = (250.0 * 232.0 / 482.0) * U_MEV
ECM_CFTH = 950.0
PREF_CFTH = np.pi * HBAR_C**2 / (2.0 * MU_CFTH * ECM_CFTH) * 10.0
M_INIT_CFTH = fExpMass[(98, 250)] + fExpMass[(90, 232)]
l_cfth = np.arange(0.0, 481.0, 1.0)
min_TKEL_cfth = min(ECM_CFTH - r[6] for rows in TABLE_CFTH_RAW.values() for r in rows)
min_Estar_cfth = min(r[7] for rows in TABLE_CFTH_RAW.values() for r in rows)
assert abs(min_TKEL_cfth - 175.1) < 0.05 and abs(min_Estar_cfth - 174.4) < 0.05

cfth_pri_ori = {}
cfth_sec_ori_j0, cfth_sec_ori_j10, cfth_sec_ori_j30 = {}, {}, {}
for ori, rows in TABLE_CFTH_RAW.items():
    arr = np.array(rows, dtype=float)
    if ori == "YY":
        arr[7, 8] = 8.4  # fix printed 0.0 typo at l=280
    lg = arr[:, 0]
    Z1i = np.interp(l_cfth, lg, arr[:, 1]); A1i = np.interp(l_cfth, lg, arr[:, 2])
    Z2i = np.interp(l_cfth, lg, arr[:, 3]); A2i = np.interp(l_cfth, lg, arr[:, 4])
    TKEi = np.interp(l_cfth, lg, arr[:, 6])
    sNNi = np.interp(l_cfth, lg, arr[:, 8]); sZZi = np.interp(l_cfth, lg, arr[:, 9]); sNZi = np.interp(l_cfth, lg, arr[:, 10])
    rho = np.clip(sNZi**2 / (sNNi * sZZi), -0.999, 0.999)
    omr2 = 1.0 - rho**2
    norm = 1.0 / (2.0 * np.pi * sNNi * sZZi * np.sqrt(omr2))
    w_l = PREF_CFTH * (2.0 * l_cfth + 1.0)
    TKEL = ECM_CFTH - TKEi
    pop, pri = {}, {}
    for Z in range(96, 119):
        for A in range(236, 310):
            N = A - Z
            dz1 = (Z - Z1i) / sZZi; dn1 = (N - (A1i - Z1i)) / sNNi
            P1 = 0.5 * norm * np.exp(-np.minimum(700.0, (dz1**2 - 2.0 * rho * dz1 * dn1 + dn1**2) / (2.0 * omr2)))
            dz2 = (Z - Z2i) / sZZi; dn2 = (N - (A2i - Z2i)) / sNNi
            P2 = 0.5 * norm * np.exp(-np.minimum(700.0, (dz2**2 - 2.0 * rho * dz2 * dn2 + dn2**2) / (2.0 * omr2)))
            P = P1 + P2
            pri[(Z, A)] = float(np.sum(w_l * P))
            if Z <= Z_MAX and A <= A_MAX and (Z, A) in fExpMass and (188 - Z, 482 - A) in fExpMass:
                Qgg = M_INIT_CFTH - (fExpMass[(Z, A)] + fExpMass[(188 - Z, 482 - A)])
                E_tot = TKEL + Qgg
                pos = E_tot > 0.0
                if np.any(pos):
                    E2 = np.clip(E_tot * (A / 482.0), 0.0, E_MAX)
                    hist = np.zeros(NE)
                    idx_f = np.clip(E2 / DE, 0.0, NE - 1.00001)
                    idx0 = idx_f.astype(int); frac = idx_f - idx0
                    sig_l = w_l * P
                    np.add.at(hist, idx0[pos], sig_l[pos] * (1.0 - frac[pos]))
                    np.add.at(hist, idx0[pos] + 1, sig_l[pos] * frac[pos])
                    pop[(Z, A)] = hist
    cfth_pri_ori[ori] = pri
    cfth_sec_ori_j0[ori]  = propagate_cascade(pop, rates_gem_J0)
    cfth_sec_ori_j10[ori] = propagate_cascade(pop, rates_gem_J10)
    cfth_sec_ori_j30[ori] = propagate_cascade(pop, rates_gem_J30)

print(f"\n250Cf + 232Th (E_cm=950 MeV, l<=480, min E*={min_Estar_cfth:.1f} MeV, min TKEL={min_TKEL_cfth:.1f} MeV) primary orientation audit:")
for Z, A in [(100, 256), (104, 266), (106, 272), (110, 282), (114, 292), (118, 303)]:
    v = {o: cfth_pri_ori[o][(Z, A)] for o in ["XX", "XY", "YX", "YY"]}
    eq = sum(W_EQ[o] * v[o] for o in W_EQ)
    p2 = sum(W_P2[o] * v[o] for o in W_P2)
    print(f"  ({Z:3d},{A:3d}): XX={v['XX']:.2e} XY={v['XY']:.2e} YX={v['YX']:.2e} YY={v['YY']:.2e} | Eq={eq:.2e} P2={p2:.2e} (P2/Eq={p2/eq:.3f}, YX/XY={v['YX']/v['XY']:.1f}x)")
    assert 0.95 < p2 / eq < 1.06

cfth_sec_p2_j0  = combine_ori(cfth_sec_ori_j0,  W_P2)
cfth_sec_p2_j10 = combine_ori(cfth_sec_ori_j10, W_P2)
cfth_sec_p2_j30 = combine_ori(cfth_sec_ori_j30, W_P2)
print("250Cf + 232Th secondary Z-totals (l<=480, P2-weighted) across J=0 (upper survival bound), J=10, J=30:")
for Z in [96, 98, 100, 104]:
    _, _, t0  = peak_for_Z(cfth_sec_p2_j0,  Z)
    _, _, t10 = peak_for_Z(cfth_sec_p2_j10, Z)
    _, _, t30 = peak_for_Z(cfth_sec_p2_j30, Z)
    print(f"  Z={Z:3d}: J=0 -> {t0:.2e} mb | J=10 -> {t10:.2e} mb | J=30 -> {t30:.2e} mb")
    if Z >= 100:
        assert t0 < 2.5e-8 and t10 < 1.0e-9 and t30 < 1.0e-10  # << 1 nb even at J=0 upper survival bound!

# =============================================================================
# PILLAR 5: FULL-ENVELOPE MNT vs EXPERIMENTAL FUSION-EVAPORATION BENCHMARKS
# =============================================================================
print("\n" + "=" * 84)
print("PILLAR 5: MNT FULL SENSITIVITY ENVELOPE vs EXPERIMENTAL FUSION BENCHMARKS (mb)")
print("=" * 84)
FUSION_BENCH = [
    (102, "208Pb(48Ca,1-2n)254-255No [2102.08793 Fig.16]", 1.5e-4),
    (104, "208Pb(50Ti,2n)256Rf [2102.08793 Fig.16]",       1.0e-5),
    (105, "209Bi(50Ti,1-2n)257-258Db [2102.08793 Fig.16]", 3.5e-6),
    (106, "208Pb(54Cr,1-2n)260-261Sg [2102.08793 Fig.16]", 1.9e-6),
    (107, "209Bi(54Cr,1n)262Bh [2102.08793 Fig.16]",       1.5e-7),
    (108, "208Pb(58Fe,1n)265Hs [2102.08793 Fig.16]",       6.0e-8),
    (113, "209Bi(70Zn,1n)278Nh [2102.08793 Fig.16]",       2.2e-11),
    (114, "244Pu(48Ca,4n)288Fl [2407.16079 / 2405.08098]", 9.8e-9),
    (115, "243Am(48Ca,3n)288Mc [2405.08098 Table 2]",      1.75e-8),
    (116, "245Cm(48Ca,3n)290Lv [2405.08098 Table 2]",      3.67e-9),
    (118, "249Cf(48Ca,3n)294Og [2407.16079 / 2405.08098]", 5.0e-10),
]
print(f"{'Z':>3} | {'Fusion Benchmark':<46} | {'Fus (mb)':>9} | {'Env Min':>9} | {'Env Max':>9} | {'Ratio [Min .. Max]':>24} | {'Fus/Max':>8}")
for Z, desc, s_fus in FUSION_BENCH:
    if Z <= Z_MAX:
        pks = [(n, peak_for_Z(d, Z)[1]) for n, d in env_models]
        lo_n, lo_v = min(pks, key=lambda x: x[1])
        hi_n, hi_v = max(pks, key=lambda x: x[1])
        print(f"{Z:3d} | {desc:<46} | {s_fus:9.2e} | {lo_v:9.2e} | {hi_v:9.2e} | [{lo_v/s_fus:8.2e} .. {hi_v/s_fus:8.2e}] | {s_fus/hi_v:7.1f}x")
        if 104 <= Z <= 108:
            # Even the HIGHEST sensitivity variant (TKE25-NRV / NoArt) remains >30x below cold fusion!
            assert hi_v / s_fus < 0.035, f"Z={Z}: hi/fus={hi_v/s_fus}"
    else:
        # Beyond Z<=110 cascade grid (FRDM95 ends at Z=112): compute P2-weighted SMF primary peak
        pri_pk_p2 = 0.0
        for A in range(260, 320):
            N = A - Z; s_p2 = 0.0
            for ori, w in W_P2.items():
                Z1v, N1v, Z2v, N2v, TKEv, sNNv, sZZv, rhov = interps_ucm[ori]
                omr2 = 1.0 - rhov**2
                norm = 1.0 / (2.0 * np.pi * sNNv * sZZv * np.sqrt(omr2))
                w_l = PREF_UCM * (2.0 * l_ucm + 1.0)
                dz2 = (Z - Z2v) / sZZv; dn2 = (N - N2v) / sNNv
                P2 = 0.5 * norm * np.exp(-np.minimum(700.0, (dz2**2 - 2.0 * rhov * dz2 * dn2 + dn2**2) / (2.0 * omr2)))
                dz1 = (Z - Z1v) / sZZv; dn1 = (N - N1v) / sNNv
                P1 = 0.5 * norm * np.exp(-np.minimum(700.0, (dz1**2 - 2.0 * rhov * dz1 * dn1 + dn1**2) / (2.0 * omr2)))
                s_p2 += w * float(np.sum(w_l * (P1 + P2)))
            if s_p2 > pri_pk_p2:
                pri_pk_p2 = s_p2
        print(f"{Z:3d} | {desc:<46} | {s_fus:9.2e} | {'outside Z<=110 grid':>21} | Pri Pk={pri_pk_p2:8.2e} mb (no >1 nb sec. in 2411)")
print(f"Boundary check at Z=110 (inside grid): NoArt(all)=0, PS12-G10={peak_for_Z(sec_ps_g10,110)[1]:.2e}, TKE25-NRV={peak_for_Z(sec_tke25,110)[1]:.2e}, NoArt(Q>-15)={peak_for_Z(sec_noart,110)[1]:.2e} mb")

print(f"\nALL ASSERTIONS PASSED CLEANLY in {time.time() - T_START:.2f} s.")
