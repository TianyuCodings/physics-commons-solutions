#!/usr/bin/env python3
"""
Self-contained verification script for PC-002281:
"Low-mass slope, scatter, and asymptotic plume of the black hole
 mass-velocity dispersion relation"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network or external
file access. All published catalogs (Greene, Strader & Ho 2020; Neumayer &
Walcher 2012; Gebhardt et al. 2001; Nguyen et al. 2018, 2019, 2020, 2022, 2025;
Davis et al. 2020; Zaw et al. 2020; Pascale et al. 2024; Waters et al. 2026;
Le et al. 2026; Ho et al. 2026; Pechetti et al. 2022; Haberle et al. 2024 /
Limberg 2024 / Goold et al. 2026; Xiao et al. 2011; Baldassare et al. 2020;
Sturm et al. 2025; Zou et al. 2025; Cho & Woo 2024; Burke et al. 2025;
van den Bosch 2016; Pacucci et al. 2018) are embedded verbatim from the primary
opened sources.
"""
import math
import os
import time

for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy import optimize, stats

# ==============================================================================
# 1. EMBEDDED PRIMARY PUBLISHED DATASETS
# ==============================================================================

# Greene, Strader & Ho (2020, ARAA 58, 257; arXiv:1911.09678) Supplemental
# Tables tab:scaleappendix, tab:scalekh1, tab:scalekh2 (119 raw rows; 3 dup rows
# flagged True: NGC3031=M81, NGC3998 gas duplicate, NGC4596 S duplicate).
# Columns: (name, dist_Mpc, sigma, dsigma, logMstar_or_None, logMbh, dlo, dhi,
#           hubble_type, source_table, is_duplicate)
G20_RAW_DET = [
    ('ESO558-G009' , 102.0, 170.0, 20.00,  None,  7.23045, 0.02633, 0.02482, 'S' , 'tab:scaleappendix', False),
    ('IC4296'      ,  49.0, 322.1, 16.30, 11.70,  9.11394, 0.08052, 0.06790, 'E' , 'tab:scaleappendix', False),
    ('J0437+2456'  ,  66.0, 110.0, 13.00,  None,  6.44716, 0.03218, 0.02996, 'S' , 'tab:scaleappendix', False),
    ('Mrk1029'     , 124.0, 132.0, 15.00,  None,  6.27875, 0.16481, 0.11919, 'S' , 'tab:scaleappendix', False),
    ('NGC0307'     ,  52.0, 204.2,  3.30, 10.90,  8.60206, 0.06424, 0.05595, 'E' , 'tab:scaleappendix', False),
    ('NGC0584'     ,  19.0, 189.0,  5.00, 10.90,  8.11394, 0.21085, 0.14133, 'E' , 'tab:scaleappendix', False),
    ('NGC1320'     ,  49.0, 141.0, 16.00, 10.90,  6.74036, 0.26324, 0.16273, 'S' , 'tab:scaleappendix', False),
    ('NGC1398'     ,  24.0, 233.9,  3.80, 11.40,  8.04139, 0.09200, 0.07588, 'S' , 'tab:scaleappendix', False),
    ('NGC1600'     ,  64.0, 293.0, 30.00, 11.70, 10.23045, 0.04012, 0.03672, 'E' , 'tab:scaleappendix', False),
    ('NGC2784'     ,   9.0, 188.0,  8.00, 10.70,  8.00000, 0.39794, 0.20412, 'E' , 'tab:scaleappendix', False),
    ('NGC2974'     ,  21.0, 227.0, 11.00, 10.90,  8.23045, 0.10334, 0.08342, 'E' , 'tab:scaleappendix', False),
    ('NGC3031'     ,   3.0, 142.9,  6.90, 10.80,  7.81291, 0.15970, 0.11651, 'S' , 'tab:scaleappendix', True),
    ('NGC3079'     ,  15.0, 145.9,  7.10, 10.80,  6.39794, 0.05159, 0.04610, 'S' , 'tab:scaleappendix', False),
    ('NGC3414'     ,  25.0, 205.1,  9.90, 11.00,  8.39794, 0.07779, 0.06595, 'E' , 'tab:scaleappendix', False),
    ('NGC3627'     ,  10.0, 122.5,  0.60, 10.90,  6.92942, 0.05090, 0.04555, 'S' , 'tab:scaleappendix', False),
    ('NGC3640'     ,  26.0, 176.0,  8.00, 11.10,  7.88649, 0.45513, 0.21731, 'E' , 'tab:scaleappendix', False),
    ('NGC3923'     ,  20.0, 222.3, 10.20, 11.30,  9.44716, 0.13540, 0.10307, 'E' , 'tab:scaleappendix', False),
    ('NGC4151'     ,  20.0, 156.0,  7.90, 10.80,  7.81291, 0.08052, 0.06790, 'S' , 'tab:scaleappendix', False),
    ('NGC4281'     ,  24.0, 227.0, 11.00, 10.90,  8.73239, 0.06964, 0.06000, 'E' , 'tab:scaleappendix', False),
    ('NGC4339'     ,  16.0,  95.0,  4.75, 10.20,  7.63347, 0.51953, 0.22985, 'E' , 'tab:scaleappendix', False),
    ('NGC4371'     ,  16.0, 142.6,  1.60, 10.70,  6.84510, 0.08167, 0.06872, 'S' , 'tab:scaleappendix', False),
    ('NGC4434'     ,  22.0,  98.0,  4.90, 10.30,  7.84510, 0.19189, 0.13263, 'E' , 'tab:scaleappendix', False),
    ('NGC4501'     ,  16.0, 157.4,  2.90, 11.20,  7.30103, 0.08884, 0.07372, 'S' , 'tab:scaleappendix', False),
    ('NGC4552'     ,  15.0, 251.8, 12.20, 10.90,  8.69897, 0.05453, 0.04844, 'E' , 'tab:scaleappendix', False),
    ('NGC4570'     ,  17.0, 170.0,  8.00, 10.60,  7.83251, 0.15127, 0.11197, 'E' , 'tab:scaleappendix', False),
    ('NGC4578'     ,  16.0, 107.0,  5.35, 10.30,  7.27875, 1.00000, 0.28945, 'E' , 'tab:scaleappendix', False),
    ('NGC4621'     ,  18.0, 224.9, 10.90, 11.10,  8.60206, 0.09555, 0.07828, 'E' , 'tab:scaleappendix', False),
    ('NGC4699'     ,  18.0, 181.1,  4.20, 11.20,  8.25527, 0.05388, 0.04792, 'S' , 'tab:scaleappendix', False),
    ('NGC4762'     ,  22.0, 134.0,  6.70, 11.00,  7.36173, 0.17140, 0.12257, 'S' , 'tab:scaleappendix', False),
    ('NGC5018'     ,  40.0, 209.4,  3.40, 11.40,  8.00000, 0.09151, 0.07555, 'E' , 'tab:scaleappendix', False),
    ('NGC5419'     ,  56.0, 367.3,  9.30, 11.80,  9.85733, 0.17609, 0.12494, 'E' , 'tab:scaleappendix', False),
    ('NGC5495'     ,  93.0, 166.0, 20.00,  None,  7.00000, 0.04576, 0.04139, 'S' , 'tab:scaleappendix', False),
    ('NGC5765b'    , 113.0, 162.0, 19.00,  None,  7.64345, 0.05239, 0.04674, 'S' , 'tab:scaleappendix', False),
    ('NGC5813'     ,  32.0, 230.1, 11.10, 11.40,  8.85126, 0.06238, 0.05454, 'E' , 'tab:scaleappendix', False),
    ('NGC5846'     ,  24.0, 237.1, 12.00, 11.30,  9.04139, 0.06367, 0.05552, 'E' , 'tab:scaleappendix', False),
    ('NGC7049'     ,  29.0, 245.0,  8.00, 11.40,  8.50515, 0.12494, 0.09691, 'E' , 'tab:scaleappendix', False),
    ('M32'         ,   0.0,  77.0,  3.00,  9.00,  6.38021, 0.23408, 0.16386, 'E' , 'tab:scalekh1'    , False),
    ('NGC1332'     ,  22.0, 328.0,  9.00, 11.10,  9.17609, 0.06215, 0.05436, 'E' , 'tab:scalekh1'    , False),
    ('NGC1374'     ,  19.0, 167.0,  3.00, 10.60,  8.77085, 0.03846, 0.04206, 'E' , 'tab:scalekh1'    , False),
    ('NGC1399'     ,  20.0, 315.0,  3.00, 11.40,  8.94448, 0.30103, 0.31079, 'E' , 'tab:scalekh1'    , False),
    ('NGC1407'     ,  29.0, 276.0,  2.00, 11.60,  9.66276, 0.03951, 0.06964, 'E' , 'tab:scalekh1'    , False),
    ('NGC1550'     ,  52.0, 270.0, 10.00, 11.20,  9.59106, 0.08591, 0.06215, 'E' , 'tab:scalekh1'    , False),
    ('NGC3091'     ,  53.0, 297.0, 12.00, 11.50,  9.56820, 0.06305, 0.01158, 'E' , 'tab:scalekh1'    , False),
    ('NGC3377'     ,  11.0, 145.0,  7.00, 10.50,  8.25527, 0.32585, 0.17609, 'E' , 'tab:scalekh1'    , False),
    ('NGC3379'     ,  10.0, 206.0, 10.00, 10.80,  8.62325, 0.13189, 0.09275, 'E' , 'tab:scalekh1'    , False),
    ('NGC3608'     ,  22.0, 182.0,  9.00, 10.90,  8.66276, 0.09456, 0.08543, 'E' , 'tab:scalekh1'    , False),
    ('NGC3842'     ,  92.0, 270.0, 27.00, 11.60,  9.95904, 0.15970, 0.08235, 'E' , 'tab:scalekh1'    , False),
    ('NGC4291'     ,  26.0, 242.0, 12.00, 10.70,  8.99123, 0.16515, 0.12272, 'E' , 'tab:scalekh1'    , False),
    ('NGC4374'     ,  18.0, 296.0, 14.00, 11.50,  8.96379, 0.03951, 0.03621, 'E' , 'tab:scalekh1'    , False),
    ('NGC4472'     ,  16.0, 300.0,  7.00, 11.70,  9.39794, 0.01773, 0.09342, 'E' , 'tab:scalekh1'    , False),
    ('NGC4473'     ,  15.0, 190.0,  9.00, 10.80,  7.95424, 0.30103, 0.19189, 'E' , 'tab:scalekh1'    , False),
    ('M87'         ,  16.0, 324.0, 35.00, 11.60,  9.79239, 0.02896, 0.02052, 'E' , 'tab:scalekh1'    , False),
    ('NGC4486B'    ,  16.0, 185.0,  9.00,  9.50,  8.77815, 0.17609, 0.17609, 'E' , 'tab:scalekh1'    , False),
    ('NGC4649'     ,  16.0, 380.0, 19.00, 11.50,  9.67210, 0.10390, 0.09133, 'E' , 'tab:scalekh1'    , False),
    ('NGC4697'     ,  12.0, 177.0,  8.00, 10.90,  8.30103, 0.12494, 0.09691, 'E' , 'tab:scalekh1'    , False),
    ('NGC4751'     ,  32.0, 355.0, 14.00, 11.00,  9.23045, 0.05436, 0.02482, 'E' , 'tab:scalekh1'    , False),
    ('NGC4889'     , 102.0, 347.0,  5.00, 11.90, 10.32222, 0.63202, 0.24598, 'E' , 'tab:scalekh1'    , False),
    ('NGC5077'     ,  38.0, 222.0, 11.00, 11.20,  8.93450, 0.32171, 0.17944, 'E' , 'tab:scalekh1'    , False),
    ('NGC5328'     ,  64.0, 333.0,  2.00, 11.50,  9.68124, 0.23408, 0.06695, 'E' , 'tab:scalekh1'    , False),
    ('NGC5516'     ,  55.0, 328.0, 11.00, 11.40,  9.56820, 0.15323, 0.01158, 'E' , 'tab:scalekh1'    , False),
    ('NGC5576'     ,  25.0, 183.0,  9.00, 10.90,  8.43136, 0.15261, 0.10012, 'E' , 'tab:scalekh1'    , False),
    ('NGC5845'     ,  25.0, 239.0, 11.00, 10.40,  8.69020, 0.17168, 0.11598, 'E' , 'tab:scalekh1'    , False),
    ('NGC6086'     , 138.0, 318.0,  2.00, 11.50,  9.56820, 0.15323, 0.17216, 'E' , 'tab:scalekh1'    , False),
    ('NGC6861'     ,  28.0, 389.0,  3.00, 11.10,  9.32222, 0.02119, 0.10914, 'E' , 'tab:scalekh1'    , False),
    ('NGC7619'     ,  53.0, 292.0,  5.00, 11.50,  9.36173, 0.01931, 0.16975, 'E' , 'tab:scalekh1'    , False),
    ('NGC7768'     , 116.0, 257.0, 26.00, 11.60,  9.11394, 0.14546, 0.14133, 'E' , 'tab:scalekh1'    , False),
    ('IC1459'      ,  28.0, 331.0,  5.00, 11.50,  9.39794, 0.03621, 0.07918, 'E' , 'tab:scalekh1'    , False),
    ('NGC1316'     ,  20.0, 226.0,  9.00, 11.80,  8.23045, 0.08432, 0.07058, 'E' , 'tab:scalekh1'    , False),
    ('NGC2960'     ,  67.0, 166.0, 16.00, 11.00,  7.04139, 0.04139, 0.01000, 'E' , 'tab:scalekh1'    , False),
    ('NGC4382'     ,  17.0, 182.0,  5.00, 11.40,  7.11394, 0.11394, 1.22848, 'E' , 'tab:scalekh1'    , False),
    ('NGC5128'     ,   3.0, 150.0,  7.00, 11.00,  7.75587, 0.09312, 0.07020, 'E' , 'tab:scalekh1'    , False),
    ('NGC2778'     ,  23.0, 175.0,  8.00, 10.20,  7.14613, 0.14613, 0.31627, 'E' , 'tab:scalekh1'    , False),
    ('NGC3607'     ,  22.0, 229.0, 11.00, 11.20,  8.14613, 0.19189, 0.10914, 'E' , 'tab:scalekh1'    , False),
    ('NGC4261'     ,  32.0, 315.0, 15.00, 11.50,  8.72428, 0.10103, 0.08190, 'E' , 'tab:scalekh1'    , False),
    ('NGC4459'     ,  16.0, 167.0,  8.00, 10.80,  7.84510, 0.09691, 0.07398, 'E' , 'tab:scalekh1'    , False),
    ('NGC7052'     ,  70.0, 266.0, 13.00, 11.50,  8.60206, 0.22185, 0.22401, 'E' , 'tab:scalekh1'    , False),
    ('A1836BCG'    , 152.0, 288.0, 14.00, 11.60,  9.56820, 0.06305, 0.05505, 'E' , 'tab:scalekh1'    , False),
    ('A3565BCG'    ,  49.0, 322.0, 16.00, 11.60,  9.11394, 0.07255, 0.06215, 'E' , 'tab:scalekh1'    , False),
    ('NGC524'      ,  24.0, 247.0, 12.00, 11.20,  8.93952, 0.02571, 0.04275, 'S0', 'tab:scalekh2'    , False),
    ('NGC821'      ,  23.0, 209.0, 10.00, 10.90,  8.20412, 0.24033, 0.17609, 'S0', 'tab:scalekh2'    , False),
    ('NGC1023'     ,  10.0, 205.0, 10.00, 10.80,  7.61278, 0.04458, 0.04997, 'S0', 'tab:scalekh2'    , False),
    ('NGC1194'     ,  58.0, 148.0, 24.00, 10.90,  7.85126, 0.01875, 0.01797, 'S0', 'tab:scalekh2'    , False),
    ('NGC1277'     ,  73.0, 333.0, 17.00, 11.10, 10.23045, 0.08432, 0.07058, 'S0', 'tab:scalekh2'    , False),
    ('NGC2549'     ,  12.0, 145.0,  7.00, 10.20,  7.14613, 0.65477, 0.05799, 'S0', 'tab:scalekh2'    , False),
    ('NGC3115'     ,   9.0, 230.0, 11.00, 10.90,  8.95424, 0.16185, 0.02348, 'S0', 'tab:scalekh2'    , False),
    ('NGC3245'     ,  21.0, 205.0, 10.00, 10.80,  8.38021, 0.17609, 0.05115, 'S0', 'tab:scalekh2'    , False),
    ('NGC3585'     ,  20.0, 213.0, 11.00, 11.20,  8.51851, 0.08715, 0.15358, 'S0', 'tab:scalekh2'    , False),
    ('NGC3998'     ,  14.0, 275.0,  7.00, 10.60,  8.92428, 0.03218, 0.03951, 'S0', 'tab:scalekh2'    , False),
    ('NGC4026'     ,  13.0, 180.0,  9.00, 10.50,  8.25527, 0.10914, 0.12494, 'S0', 'tab:scalekh2'    , False),
    ('NGC4342'     ,  22.0, 225.0, 11.00, 10.40,  8.65321, 0.17609, 0.20412, 'S0', 'tab:scalekh2'    , False),
    ('NGC4526'     ,  16.0, 222.0, 11.00, 11.10,  8.65321, 0.10914, 0.11764, 'S0', 'tab:scalekh2'    , False),
    ('NGC4564'     ,  15.0, 162.0,  8.00, 10.50,  7.94448, 0.13830, 0.09691, 'S0', 'tab:scalekh2'    , False),
    ('NGC7457'     ,  12.0,  67.0,  3.00, 10.20,  6.95424, 0.39794, 0.19189, 'S0', 'tab:scalekh2'    , False),
    ('NGC3384'     ,  11.0, 146.0,  7.00, 10.70,  7.04139, 0.27054, 0.16273, 'S0', 'tab:scalekh2'    , False),
    ('NGC3945'     ,  19.0, 192.0, 10.00, 10.80,  6.94448, 0.94448, 0.47049, 'S0', 'tab:scalekh2'    , False),
    ('NGC3998'     ,  14.0, 275.0,  7.00, 10.60,  8.36173, 0.21560, 0.15679, 'S0', 'tab:scalekh2'    , True),
    ('NGC4596'     ,  16.0, 136.0,  6.00, 10.70,  7.88649, 0.24304, 0.15490, 'S0', 'tab:scalekh2'    , False),
    ('M31'         ,   0.0, 169.0,  8.00, 10.80,  8.14613, 0.10474, 0.21560, 'S' , 'tab:scalekh2'    , False),
    ('M81'         ,   3.0, 143.0,  7.00, 10.80,  7.81291, 0.11394, 0.14133, 'S' , 'tab:scalekh2'    , False),
    ('NGC4258'     ,   7.0, 115.0, 10.00, 10.80,  7.57978, 0.01158, 0.01000, 'S' , 'tab:scalekh2'    , False),
    ('NGC4594'     ,   9.0, 240.0, 12.00, 11.40,  8.81954, 0.02715, 0.02555, 'S' , 'tab:scalekh2'    , False),
    ('Circinus'    ,   2.0,  79.0,  3.00, 10.30,  6.04139, 0.06826, 0.07255, 'S' , 'tab:scalekh2'    , False),
    ('NGC1068'     ,  15.0, 151.0,  7.00, 11.30,  6.92428, 0.02119, 0.02020, 'S' , 'tab:scalekh2'    , False),
    ('NGC1300'     ,  21.0,  88.0,  3.00, 10.90,  7.88081, 0.28975, 0.29528, 'S' , 'tab:scalekh2'    , False),
    ('NGC2273'     ,  29.0, 125.0,  9.00, 10.80,  6.93450, 0.02068, 0.02454, 'S' , 'tab:scalekh2'    , False),
    ('NGC2748'     ,  23.0, 115.0,  5.00, 10.50,  7.64345, 0.22848, 0.14894, 'S' , 'tab:scalekh2'    , False),
    ('NGC2787'     ,   7.0, 189.0,  9.00, 10.10,  7.61278, 0.05648, 0.04043, 'S' , 'tab:scalekh2'    , False),
    ('NGC3227'     ,  23.0, 133.0, 12.00, 10.90,  7.32222, 0.33099, 0.12494, 'S' , 'tab:scalekh2'    , False),
    ('NGC3368'     ,  10.0, 125.0,  6.00, 10.80,  6.88649, 0.10116, 0.07730, 'S' , 'tab:scalekh2'    , False),
    ('NGC3393'     ,  49.0, 148.0, 10.00, 11.00,  7.20412, 0.44069, 0.21085, 'S' , 'tab:scalekh2'    , False),
    ('NGC3489'     ,  12.0, 113.0,  4.00, 10.50,  6.77085, 0.06328, 0.06166, 'S' , 'tab:scalekh2'    , False),
    ('NGC4388'     ,  16.0,  99.0, 10.00, 10.50,  6.86332, 0.01206, 0.01174, 'S' , 'tab:scalekh2'    , False),
    ('NGC4736'     ,   5.0, 120.0,  6.00, 10.60,  6.83251, 0.11651, 0.08657, 'S' , 'tab:scalekh2'    , False),
    ('NGC4826'     ,   7.0, 104.0,  3.00, 10.80,  6.20412, 0.12494, 0.09691, 'S' , 'tab:scalekh2'    , False),
    ('NGC4945'     ,   3.0, 134.0, 20.00, 10.60,  6.14613, 0.20661, 0.15490, 'S' , 'tab:scalekh2'    , False),
    ('NGC7582'     ,  22.0, 156.0, 19.00, 11.00,  7.74036, 0.07760, 0.09215, 'S' , 'tab:scalekh2'    , False),
    ('IC2560'      ,  37.0, 141.0, 10.00, 10.90,  6.69897, 0.69897, 0.05690, 'S' , 'tab:scalekh2'    , False),
    ('UGC3789'     ,  49.0, 107.0, 12.00, 10.90,  6.98227, 0.07379, 0.05912, 'S' , 'tab:scalekh2'    , False),
    ('NGC4596'     ,  16.0, 136.0,  6.00, 10.70,  7.88649, 0.24304, 0.15490, 'S' , 'tab:scalekh2'    , True),
]

# Greene+2020 tab:limnuclei (all 14 dynamical upper limits with measured sigma)
G20_ORIG_LIMS = [
    ("Fornax",  0.135, 10.0, 1.0, math.log10(2.0e7),  1.0e5, "E",  "Jardel12"),
    ("IC342",   3.9,   33.0, 3.0, 10.37,              3.3e5, "S",  "Boker99"),
    ("NGC300",  2.2,   13.0, 2.0, math.log10(2.0e9),  1.0e5, "S",  "NW12_max"),
    ("NGC404",  3.1,   40.0, 3.0, math.log10(8.5e8),  1.5e5, "S0", "Nguyen17"),
    ("NGC428",  16.1,  24.4, 4.0, math.log10(6.3e9),  7.0e4, "S",  "NW12_max"),
    ("NGC1042", 18.2,  32.0, 5.0, math.log10(1.0e10), 3.0e6, "S",  "NW12_max"),
    ("NGC1493", 11.4,  25.0, 4.0, math.log10(4.0e9),  8.0e5, "S",  "NW12_max"),
    ("NGC2139", 23.6,  17.0, 3.0, math.log10(1.3e10), 4.0e5, "S",  "NW12_max"),
    ("NGC3423", 14.6,  30.0, 5.0, math.log10(7.9e9),  7.0e5, "S",  "NW12_max"),
    ("NGC3621", 6.6,   43.0, 3.0, math.log10(1.6e10), 3.0e6, "S",  "Barth09"),
    ("NGC4244", 4.4,   28.0, 2.0, math.log10(2.0e9),  5.0e5, "S",  "deLorenzi13"),
    ("NGC7418", 18.4,  34.0, 5.0, math.log10(1.6e10), 9.0e6, "S",  "NW12_max"),
    ("NGC7424", 10.9,  16.0, 2.0, math.log10(4.0e9),  4.0e5, "S",  "NW12_max"),
    ("NGC7793", 3.3,   25.0, 4.0, math.log10(4.0e9),  8.0e5, "S",  "NW12_max"),
]

# Neumayer & Walcher (2012, arXiv:1201.4950, Table 1) M_BH^max and M_BH^best
NW12_LIMS = [
    ("NGC300",  2.2,  13.0, 2.0, math.log10(2.0e9),  1.0e5, 1.0e2),
    ("NGC428",  16.1, 24.4, 4.0, math.log10(6.3e9),  7.0e4, 3.0e4),
    ("NGC1042", 18.2, 32.0, 5.0, math.log10(1.0e10), 3.0e6, 2.5e4),
    ("NGC1493", 11.4, 25.0, 4.0, math.log10(4.0e9),  8.0e5, 2.5e5),
    ("NGC2139", 23.6, 17.0, 3.0, math.log10(1.3e10), 4.0e5, 1.5e5),
    ("NGC3423", 14.6, 30.0, 5.0, math.log10(7.9e9),  7.0e5, 1.5e5),
    ("NGC7418", 18.4, 34.0, 5.0, math.log10(1.6e10), 9.0e6, 1.5e5),
    ("NGC7424", 10.9, 16.0, 2.0, math.log10(4.0e9),  4.0e5, 1.5e5),
    ("NGC7793", 3.3,  25.0, 4.0, math.log10(4.0e9),  8.0e5, 5.0e3),
]

# Xiao et al. (2011, ApJ 739, 28; arXiv:1106.6232, Table 1) 71 unique SDSS AGNs
XIAO11_AGN = [
    ('SDSS J000111.15$-$100155.5', '' , 0.0493,  76.0,  3.0, 1870.0, 1660.0,  40.11,  6.00),
    ('SDSS J002228.36$-$005830.6', '' , 0.1059,  57.0,  4.0,  807.0,  620.0,  41.37,  5.69),
    ('SDSS J004042.10$-$110957.6', '' , 0.0277,  55.0,  3.0, 1530.0, 2380.0,  39.67,  6.13),
    ('SDSS J010712.03+140844.9', 'gh01', 0.0771,  38.0,  4.0,  914.0,  874.0,  41.44,  6.03),
    ('SDSS J012055.92$-$084945.4', 'p', 0.1246,  53.0,  4.0,  700.0, 1580.0,  40.82,  6.28),
    ('SDSS J014429.16$-$011047.3', '' , 0.0609,  70.0,  6.0, 1760.0, 2520.0,  40.38,  6.50),
    ('SDSS J015804.75$-$005221.9', '' , 0.0807,  45.0,  3.0, 1680.0, 1180.0,  40.56,  5.90),
    ('SDSS J022849.51$-$090153.7', '' , 0.0724,  63.0,  5.0,  697.0,  720.0,  40.39,  5.38),
    ('SDSS J023310.79$-$074813.3', 'p', 0.0312, 107.0,  4.0, 1740.0, 1800.0,  39.92,  5.99),
    ('SDSS J024402.24$-$091540.9', '' , 0.1220,  76.0,  6.0,  970.0, 1000.0,  41.47,  6.16),
    ('SDSS J024912.86$-$081525.6', 'gh02', 0.0297,  53.0,  3.0,  843.0,  702.0,  40.31,  5.32),
    ('SDSS J032515.59+003408.4', 'gh03', 0.1023,  50.0,  5.0,  970.0,  886.0,  41.31,  5.98),
    ('SDSS J032707.32$-$075639.3', 'p', 0.1537,  75.0,  6.0,  697.0,  880.0,  40.80,  5.74),
    ('SDSS J034745.41+005737.2', '' , 0.1792, 107.0, 11.0,  865.0, 4717.0,  41.55,  7.58),
    ('SDSS J074836.80+182154.2', '' , 0.0715,  42.0,  4.0, 1660.0, 1760.0,  40.16,  6.08),
    ('SDSS J080629.80+241955.6', '' , 0.0416,  71.0,  5.0,  918.0, 1094.0,  40.83,  5.95),
    ('SDSS J080907.58+441641.4', '' , 0.0541,  65.0,  3.0,  950.0, 1104.0,  40.78,  5.94),
    ('SDSS J081550.23+250640.9', '' , 0.0726,  65.0,  2.0,  903.0,  771.0,  40.63,  5.55),
    ('SDSS J082325.91+065106.4', 'p', 0.0723,  55.0,  7.0, 1320.0, 1300.0,  39.93,  5.70),
    ('SDSS J082347.95+060636.2', 'p', 0.1037,  69.0,  9.0, 1480.0, 1680.0,  40.21,  6.06),
    ('SDSS J082443.28+295923.5', 'p', 0.0254, 107.0,  3.0,  871.0,  691.0,  40.35,  5.33),
    ('SDSS J082912.67+500652.3', 'gh04', 0.0436,  60.0,  2.0,  834.0,  759.0,  41.12,  5.76),
    ('SDSS J083346.04+062026.6', '' , 0.1095,  45.0,  4.0, 1070.0,  640.0,  40.72,  5.42),
    ('SDSS J091032.80+040832.4', 'p', 0.0732,  72.0, 12.0,  864.0,  640.0,  40.09,  5.14),
    ('SDSS J092700.53+084329.4', '' , 0.1124, 100.0, 10.0, 1150.0, 1220.0,  41.29,  6.26),
    ('SDSS J093147.25+063503.2', 'p', 0.0853,  43.5,  5.4,  755.0, 1460.0,  41.00,  6.25),
    ('SDSS J093829.38+034826.6', '' , 0.1193,  56.0,  7.0,  974.0,  800.0,  41.21,  5.84),
    ('SDSS J094057.19+032401.2', '' , 0.0606,  82.0,  3.0,  908.0,  800.0,  41.45,  5.95),
    ('SDSS J094529.36+093610.4', '' , 0.0131,  76.0,  2.0, 1930.0, 1720.0,  40.53,  6.22),
    ('SDSS J095151.82+060143.7', '' , 0.0932,  76.0,  6.0, 1260.0,  660.0,  41.01,  5.58),
    ('SDSS J101108.40+002908.7', 'gh06', 0.1002,  55.0,  5.0, 1010.0, 1083.0,  41.36,  6.18),
    ('SDSS J101627.32$-$000714.5', 'gh07', 0.0950,  55.0,  7.0,   None,  633.0,  41.06,  5.57),
    ('SDSS J102124.87+012720.3', '' , 0.0668,  78.0,  3.0, 1690.0, 1600.0,  40.39,  6.09),
    ('SDSS J102348.44+040553.7', 'p', 0.0988,  91.0, 13.0,  696.0,  520.0,  40.95,  5.34),
    ('SDSS J103518.74+073406.2', '' , 0.0674, 109.0,  4.0,  867.0,  800.0,  41.27,  5.87),
    ('SDSS J105755.66+482502.0', '' , 0.0732,  45.0,  2.0,  957.0,  898.0,  40.62,  5.68),
    ('SDSS J110501.97+594103.6', '' , 0.0337, 123.0,  7.0,  702.0, 3672.0,  40.51,  6.89),
    ('SDSS J111031.61+022043.2', '' , 0.0799,  77.0,  3.0, 1000.0,  920.0,  41.39,  6.05),
    ('SDSS J111749.17+044315.5', '' , 0.1082,  69.0,  5.0,  826.0,  680.0,  41.38,  5.77),
    ('SDSS J112526.51+022039.0', '' , 0.0490,  87.0,  5.0, 1090.0,  940.0,  41.14,  5.96),
    ('SDSS J114339.49$-$024316.3', '' , 0.0937,  97.0,  5.0,  919.0, 1460.0,  41.18,  6.37),
    ('SDSS J114343.76+550019.3', 'p', 0.0272,  31.0,  2.0, 1070.0, 1393.0,  40.39,  5.97),
    ('SDSS J114439.34+025506.5', 'p', 0.1018,  47.0,  4.0,  942.0,  720.0,  40.51,  5.43),
    ('SDSS J114633.98+100244.9', '' , 0.1245,  62.0,  8.0,  790.0,  780.0,  41.54,  5.97),
    ('SDSS J121518.23+014751.1', '' , 0.0713,  81.0,  3.0,  910.0, 1000.0,  41.08,  5.99),
    ('SDSS J122342.81+581446.1', '' , 0.0146,  45.0,  2.0,  979.0, 1577.0,  40.30,  6.04),
    ('SDSS J124035.81$-$002919.4', 'gh10', 0.0812,  56.0,  3.0,  915.0,  713.0,  41.64,  5.93),
    ('SDSS J125055.28$-$015556.6', 'gh11', 0.0815,  66.0,  4.0,   None, 2266.0,  41.27,  6.80),
    ('SDSS J131310.12+051942.1', '' , 0.0492,  69.5,  2.1,  888.0,  580.0,  40.68,  5.37),
    ('SDSS J131651.29+055646.9', '' , 0.0554,  82.0,  3.0, 1260.0,  980.0,  41.04,  5.95),
    ('SDSS J131659.37+035319.8', 'p', 0.0459,  81.0,  7.0,  887.0,  880.0,  40.61,  5.66),
    ('SDSS J131926.52+105610.9', '' , 0.0647,  47.0,  3.0,  840.0,  860.0,  41.10,  5.86),
    ('SDSS J143450.62+033842.5', 'gh14', 0.0284,  57.0,  3.0, 1050.0, 1001.0,  40.34,  5.65),
    ('SDSS J144052.60$-$023506.2', '' , 0.0448,  73.0,  8.0,  950.0,  840.0,  41.21,  5.89),
    ('SDSS J144705.46+003653.2', '' , 0.0953,  64.0,  4.0, 1160.0, 1500.0,  40.96,  6.29),
    ('SDSS J145045.54$-$014752.8', '' , 0.0996, 138.0,  6.0,  955.0, 2420.0,  41.49,  6.96),
    ('SDSS J150754.38+010816.7', '' , 0.0613, 132.0,  3.0,  699.0, 1680.0,  40.40,  6.14),
    ('SDSS J155005.95+091035.7', '' , 0.0916,  78.0,  6.0,  835.0, 1100.0,  41.10,  6.08),
    ('SDSS J161751.98$-$001957.4', '' , 0.0573,  65.0,  6.0, 1120.0, 1020.0,  40.37,  5.68),
    ('SDSS J162403.63$-$005410.3', '' , 0.0468,  94.0,  4.0, 1150.0, 1340.0,  40.64,  6.05),
    ('SDSS J162636.40+350242.0', '' , 0.0342,  52.0,  1.0,  802.0,  714.0,  40.76,  5.54),
    ('SDSS J163159.59+243740.2', '' , 0.0436,  66.0,  2.0,  839.0,  541.0,  40.84,  5.33),
    ('SDSS J170246.09+602818.9', 'gh16', 0.0692,  81.0,  7.0,   None, 1116.0,  41.25,  6.16),
    ('SDSS J172759.15+542147.0', 'gh17', 0.0997,  67.0,  8.0,  806.0,  656.0,  41.27,  5.68),
    ('SDSS J205822.14$-$065004.3', '' , 0.0742,  58.0,  3.0,  917.0,  860.0,  41.54,  6.06),
    ('SDSS J215658.30+110343.1', '' , 0.1081,  88.0,  8.0,   None,  990.0,  42.14,  6.45),
    ('SDSS J221139.16$-$010535.0', '' , 0.0925,  68.0,  7.0, 1070.0, 1540.0,  40.95,  6.31),
    ('SDSS J230649.77+005023.4', '' , 0.0610,  65.0,  3.0, 1800.0, 1479.0,  40.55,  6.10),
    ('SDSS J232159.06+000738.8', 'gh18', 0.1840,  76.0,  9.0,   None, 1531.0,  41.52,  6.56),
    ('SDSS J233837.10$-$002810.3', 'gh19', 0.0357,  56.0,  2.0,   None, 1553.0,  40.06,  5.92),
    ('SDSS J234807.14$-$091202.6', '' , 0.0779,  80.0,  7.0, 1490.0, 1480.0,  40.76,  6.19),
]

# Baldassare et al. (2020, ApJL 898, L3; arXiv:2006.15150, Table 1) active dwarfs
BALDASSARE20_AGN = [
    ("NSA 62996",  0.0459, 66.0, 3.0,  5.80),
    ("NSA 10779",  0.0466, 34.0, 6.0,  5.44),
    ("NSA 125318", 0.0327, 41.0, 6.0,  5.00),
    ("NSA 52675",  0.0144, 53.0, 5.0,  6.10),
    ("NSA 15235",  0.0299, 42.0, 14.0, 5.29),
    ("NSA 47066",  0.0410, 32.0, 5.0,  5.42),
    ("NSA 18913",  0.0395, 33.0, 14.0, 5.18),
    ("NSA 99052",  0.0317, 52.0, 5.0,  5.21),
    ("NSA 166155", 0.0243, 28.0, 11.0, 4.70),
    ("NSA 79874",  0.0384, 28.0, 7.0,  5.46),
    ("Pox 52",     0.0220, 36.0, 5.0,  5.20),
]

# Sturm, Reines, Greene & Salehirad (2025, arXiv:2507.18703, Table 3) GAMA AGNs
STURM25_AGN = [
    ("GAMA 2258819", 0.252, 50.0, 17.5, 6.20),
    ("GAMA 5240292", 0.224, 80.0, 13.0, 7.30),
    ("GAMA 5275222", 0.210, 76.0, 10.0, 7.00),
]

# ==============================================================================
# 2. OCCUPATION FRACTION MODELS & DATASET BUILDERS
# ==============================================================================

# Zou et al. (2025, arXiv:2510.05252) Eq. (2) empirical Chandra BHOF:
#   f_occ(M_*) = [1 + delta * exp(-theta * delta * (log M_* - log M_0))]^(-1/delta)
ZOU_MED  = (9.46, 3.91, 0.80)
ZOU_LOW  = (9.78, 3.91, 1.05)   # 16th-percentile lower 1-sigma envelope
ZOU_HIGH = (8.95, 3.91, 0.60)   # 84th-percentile upper 1-sigma envelope

def f_occ_zou25(logMstar, logM0=9.46, delta=3.91, theta=0.80):
    arg = np.clip(-theta * delta * (np.asarray(logMstar, dtype=float) - logM0), -100.0, 100.0)
    return (1.0 + delta * np.exp(arg)) ** (-1.0 / delta)

def f_occ_burke25_lb(logMstar):
    """Burke, Natarajan, Baldassare & Geha (2025, arXiv:2410.11177, Eq. 2)
    logistic BHOF matching their 95% lower-bound anchors f(10^8)=0.90, f(10^7)=0.39."""
    arg = np.clip(-2.6442 * (np.asarray(logMstar, dtype=float) - 7.1691), -100.0, 100.0)
    return 1.0 / (1.0 + np.exp(arg))

def f_occ_cho24(logMstar):
    """Cho & Woo (2024, ApJ 969, 93; arXiv:2405.09441) broad-Halpha anchor
    (~50% at M* ~ 10^{8.5-9.0} M_sun, rising smoothly toward unity above 10^10)."""
    arg = np.clip(-1.80 * (np.asarray(logMstar, dtype=float) - 8.75), -100.0, 100.0)
    return 1.0 / (1.0 + np.exp(arg))

def resolve_focc(mstar, occ_mode):
    if occ_mode == "unity":
        return np.ones_like(mstar)
    elif occ_mode == "zou25":
        return f_occ_zou25(mstar, *ZOU_MED)
    elif occ_mode == "burke25":
        return f_occ_burke25_lb(mstar)
    elif occ_mode == "cho24":
        return f_occ_cho24(mstar)
    elif isinstance(occ_mode, (int, float)):
        return np.full_like(mstar, float(occ_mode))
    elif isinstance(occ_mode, tuple) and len(occ_mode) == 3:
        return f_occ_zou25(mstar, *occ_mode)
    else:
        raise ValueError(f"Unknown occ_mode: {occ_mode}")

def build_g20_dataset(dedup=False, include_lims=True):
    """Greene, Strader & Ho (2020) Table 9 sample (raw or deduplicated)."""
    recs = []
    for name, dist, sig, dsig, mstar, lm, dlo, dhi, ht, src, is_dup in G20_RAW_DET:
        if dedup and is_dup:
            continue
        recs.append({
            "name": name, "dist": dist, "sigma": sig, "dsigma": dsig,
            "logMstar": 10.6 if mstar is None else mstar,
            "logMbh": lm, "dlogMbh": 0.5*(dlo + dhi),
            "dlogMbh_lo": dlo, "dlogMbh_hi": dhi,
            "ht": ht, "src": src, "is_lim": False, "is_interval": False
        })
    recs.extend([
        {"name": "NGC205",  "dist": 0.82, "sigma": 40.0, "dsigma": 5.0, "logMstar": math.log10(9.7e8),
         "logMbh": math.log10(6.8e3), "dlogMbh": 0.45, "dlogMbh_lo": 0.17, "dlogMbh_hi": 0.76,
         "ht": "E",  "src": "G20_allnuc", "is_lim": False, "is_interval": False},
        {"name": "NGC5102", "dist": 3.2,  "sigma": 42.3, "dsigma": 1.1, "logMstar": math.log10(5.9e9),
         "logMbh": math.log10(9.1e5), "dlogMbh": 0.03, "dlogMbh_lo": 0.025, "dlogMbh_hi": 0.028,
         "ht": "S0", "src": "G20_allnuc", "is_lim": False, "is_interval": False},
        {"name": "NGC5206", "dist": 3.5,  "sigma": 35.4, "dsigma": 1.0, "logMstar": math.log10(2.4e9),
         "logMbh": math.log10(6.3e5), "dlogMbh": 0.05, "dlogMbh_lo": 0.045, "dlogMbh_hi": 0.045,
         "ht": "E",  "src": "G20_allnuc", "is_lim": False, "is_interval": False},
        {"name": "NGC4395", "dist": 4.4,  "sigma": 30.0, "dsigma": 5.0, "logMstar": math.log10(2.0e9),
         "logMbh": math.log10(4.0e5), "dlogMbh": 0.27, "dlogMbh_lo": 0.27, "dlogMbh_hi": 0.27,
         "ht": "S",  "src": "G20_allnuc", "is_lim": False, "is_interval": False},
    ])
    if include_lims:
        for name, dist, sig, dsig, ms, mlim, ht, src in G20_ORIG_LIMS:
            recs.append({
                "name": name, "dist": dist, "sigma": sig, "dsigma": dsig,
                "logMstar": ms, "logMbh": math.log10(mlim), "dlogMbh": 0.0,
                "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                "ht": ht, "src": src, "is_lim": True, "is_interval": False
            })
    return recs

def build_audited_2026(nw_mode="max", ngc205_sig=33.1, ngc205_as_lim=False,
                       ngc4395_mode="gas", ngc4395_sig=26.3, ngc4395_dsig=3.6,
                       include_m33=True, include_ic750=True,
                       stripped_mode="none", updates_2025_26=False):
    """Audited 2026 intact-nuclei dynamical catalog (N=140 fiducial: 126 det + 14 lim)."""
    recs = []
    for name, dist, sig, dsig, mstar, lm, dlo, dhi, ht, src, is_dup in G20_RAW_DET:
        if is_dup:
            continue
        if name == "M32":
            dist = 0.79   # Nguyen et al. (2018)
        elif name == "M31":
            dist = 0.77   # Kormendy & Ho (2013)
        elif name == "Circinus":
            dist = 4.20   # Greenhill et al. (2003) / Kormendy & Ho (2013)
        elif updates_2025_26 and name == "NGC4736":
            # Nguyen et al. (May 2025, arXiv:2505.09941): JWST/NIRSpec JAM 1.60+-0.16e7 M_sun
            dist = 4.66
            lm = math.log10(1.60e7)
            dlo, dhi = 0.046, 0.041
            src = "Nguyen25"
        recs.append({
            "name": name, "dist": dist, "sigma": sig, "dsigma": dsig,
            "logMstar": 10.6 if mstar is None else mstar,
            "logMbh": lm, "dlogMbh": 0.5*(dlo + dhi),
            "dlogMbh_lo": dlo, "dlogMbh_hi": dhi,
            "ht": ht, "src": src, "is_lim": False, "is_interval": False
        })

    # Low-mass & 2019-Nov 2026 primary dynamical detections
    if updates_2025_26:
        # Waters et al. (Jul 2026, arXiv:2607.26186): Schwarzschild 1.30(+0.19/-0.18)e6 at D=3.66 Mpc, sig_e=46.4+-1.7
        ngc5102 = {"name": "NGC5102", "dist": 3.66, "sigma": 46.4, "dsigma": 1.7, "logMstar": math.log10(5.9e9),
                   "logMbh": math.log10(1.30e6), "dlogMbh": 0.062, "dlogMbh_lo": 0.065, "dlogMbh_hi": 0.059,
                   "ht": "S0", "src": "Waters26", "is_lim": False, "is_interval": False}
    else:
        ngc5102 = {"name": "NGC5102", "dist": 3.2,  "sigma": 42.3, "dsigma": 1.1, "logMstar": math.log10(5.9e9),
                   "logMbh": math.log10(9.12e5), "dlogMbh": 0.03, "dlogMbh_lo": 0.025, "dlogMbh_hi": 0.028,
                   "ht": "S0", "src": "Nguyen19", "is_lim": False, "is_interval": False}

    recs.extend([
        ngc5102,
        {"name": "NGC5206", "dist": 3.5,  "sigma": 35.4, "dsigma": 1.0, "logMstar": math.log10(2.4e9),
         "logMbh": math.log10(6.31e5), "dlogMbh": 0.07, "dlogMbh_lo": 0.085, "dlogMbh_hi": 0.045,
         "ht": "E",  "src": "Nguyen19", "is_lim": False, "is_interval": False},
        {"name": "NGC404",  "dist": 3.06, "sigma": 40.0, "dsigma": 3.0, "logMstar": math.log10(1.2e9),
         "logMbh": 5.74, "dlogMbh": 0.09, "dlogMbh_lo": 0.07, "dlogMbh_hi": 0.11,
         "ht": "S0", "src": "Davis20", "is_lim": False, "is_interval": False},
        {"name": "IC342",   "dist": 3.45, "sigma": 33.0, "dsigma": 3.0, "logMstar": 10.37,
         "logMbh": math.log10(1.95e5), "dlogMbh": 0.14, "dlogMbh_lo": 0.16, "dlogMbh_hi": 0.12,
         "ht": "S",  "src": "Le26", "is_lim": False, "is_interval": False},
        {"name": "NGC3593", "dist": 7.0,  "sigma": 60.0, "dsigma": 6.0, "logMstar": 9.95,
         "logMbh": math.log10(2.40e6), "dlogMbh": 0.10, "dlogMbh_lo": 0.09, "dlogMbh_hi": 0.09,
         "ht": "S0", "src": "Nguyen22", "is_lim": False, "is_interval": False},
        {"name": "NGC3504", "dist": 13.6, "sigma": 119.3,"dsigma": 10.3,"logMstar": 10.50,
         "logMbh": math.log10(1.02e7), "dlogMbh": 0.07, "dlogMbh_lo": 0.07, "dlogMbh_hi": 0.07,
         "ht": "S",  "src": "Nguyen20", "is_lim": False, "is_interval": False},
        {"name": "NGC5055", "dist": 8.87, "sigma": 108.0,"dsigma": 3.0, "logMstar": 10.70,
         "logMbh": math.log10(4.56e6), "dlogMbh": 0.18, "dlogMbh_lo": 0.22, "dlogMbh_hi": 0.14,
         "ht": "S",  "src": "Ho26", "is_lim": False, "is_interval": False},
    ])

    if ngc205_as_lim:
        recs.append({
            "name": "NGC205", "dist": 0.82, "sigma": ngc205_sig, "dsigma": 4.0, "logMstar": math.log10(9.74e8),
            "logMbh": math.log10(1.024e5), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
            "ht": "E", "src": "Nguyen19_lim", "is_lim": True, "is_interval": False
        })
    else:
        recs.append({
            "name": "NGC205", "dist": 0.82, "sigma": ngc205_sig, "dsigma": 4.0, "logMstar": math.log10(9.74e8),
            "logMbh": 3.83, "dlogMbh": 0.52, "dlogMbh_lo": 0.60, "dlogMbh_hi": 0.43,
            "ht": "E", "src": "Nguyen19", "is_lim": False, "is_interval": False
        })

    if ngc4395_mode == "gas":
        recs.append({
            "name": "NGC4395", "dist": 4.4, "sigma": ngc4395_sig, "dsigma": ngc4395_dsig, "logMstar": math.log10(2.0e9),
            "logMbh": math.log10(4.0e5), "dlogMbh": 0.27, "dlogMbh_lo": 0.27, "dlogMbh_hi": 0.27,
            "ht": "S", "src": "denBrok15", "is_lim": False, "is_interval": False
        })
    elif ngc4395_mode == "rm_cho21":
        recs.append({
            "name": "NGC4395", "dist": 4.4, "sigma": ngc4395_sig, "dsigma": ngc4395_dsig, "logMstar": math.log10(2.0e9),
            "logMbh": math.log10(1.7e4), "dlogMbh": 0.25, "dlogMbh_lo": 0.25, "dlogMbh_hi": 0.25,
            "ht": "S", "src": "Cho21", "is_lim": False, "is_interval": False
        })
    elif ngc4395_mode == "rm_woo19":
        recs.append({
            "name": "NGC4395", "dist": 4.4, "sigma": ngc4395_sig, "dsigma": ngc4395_dsig, "logMstar": math.log10(2.0e9),
            "logMbh": math.log10(9.1e3), "dlogMbh": 0.20, "dlogMbh_lo": 0.20, "dlogMbh_hi": 0.20,
            "ht": "S", "src": "Woo19", "is_lim": False, "is_interval": False
        })

    if include_ic750:
        recs.append({
            "name": "IC750", "dist": 14.1, "sigma": 110.7, "dsigma": 12.8, "logMstar": math.log10(1.4e10),
            "logMbh": math.log10(7.2e4), "dlogMbh": 0.07, "dlogMbh_lo": 0.058, "dlogMbh_hi": 0.087,
            "ht": "S", "src": "Zaw20", "is_lim": False, "is_interval": False
        })

    # Stripped nuclei kept strictly in separate sensitivity subsets
    if stripped_mode != "none":
        recs.append({
            "name": "B023-G078", "dist": 0.78, "sigma": 37.2, "dsigma": 3.7, "logMstar": 9.2,
            "logMbh": math.log10(9.12e4), "dlogMbh": 0.13, "dlogMbh_lo": 0.16, "dlogMbh_hi": 0.11,
            "ht": "E", "src": "Pechetti22", "is_lim": False, "is_interval": False
        })
        if stripped_mode == "ocen_goold26_b023":
            # Goold et al. (Dec 2026, arXiv:2612.17784): JWST/NIRSpec 3D lower bound 1.66(+0.40/-0.16)e4, sig=22.70(+1.88/-1.67)
            recs.append({
                "name": "omegaCen", "dist": 0.0054, "sigma": 22.7, "dsigma": 1.8, "logMstar": 8.5,
                "logMbh": math.log10(1.66e4), "logMbh_hi": math.log10(5.0e4),
                "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                "ht": "E", "src": "Goold26", "is_lim": False, "is_interval": True
            })
        else:
            recs.append({
                "name": "omegaCen", "dist": 0.0054, "sigma": 22.6, "dsigma": 1.0, "logMstar": 8.5,
                "logMbh": math.log10(8.2e3), "logMbh_hi": math.log10(5.0e4),
                "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                "ht": "E", "src": "Haberle24", "is_lim": False, "is_interval": True
            })
        if stripped_mode == "ocen_b023_m54det":
            recs.append({
                "name": "M54", "dist": 0.024, "sigma": 20.2, "dsigma": 1.0, "logMstar": 8.0,
                "logMbh": math.log10(1.0e4), "dlogMbh": 0.20, "dlogMbh_lo": 0.20, "dlogMbh_hi": 0.20,
                "ht": "E", "src": "G20_M54dyn", "is_lim": False, "is_interval": False
            })
        elif stripped_mode == "ocen_b023_m54lim":
            recs.append({
                "name": "M54", "dist": 0.024, "sigma": 20.2, "dsigma": 1.0, "logMstar": 8.0,
                "logMbh": math.log10(3000.0), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                "ht": "E", "src": "G20_M54FP", "is_lim": True, "is_interval": False
            })

    # Left-censored dynamical upper limits (updated 2026)
    for name, dist, sig, dsig, ms, mmax, mbest in NW12_LIMS:
        mlim = mmax if nw_mode == "max" else mbest
        recs.append({
            "name": name, "dist": dist, "sigma": sig, "dsigma": dsig, "logMstar": ms,
            "logMbh": math.log10(mlim), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
            "ht": "S", "src": f"NW12_{nw_mode}", "is_lim": True, "is_interval": False
        })
    recs.extend([
        {"name": "Fornax",  "dist": 0.135,"sigma": 10.0, "dsigma": 1.0, "logMstar": math.log10(2.0e7),
         "logMbh": math.log10(1.0e5), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
         "ht": "E", "src": "Jardel12", "is_lim": True, "is_interval": False},
        {"name": "NGC3621", "dist": 6.6,  "sigma": 43.0, "dsigma": 3.0, "logMstar": math.log10(1.6e10),
         "logMbh": math.log10(3.0e6), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
         "ht": "S", "src": "Barth09", "is_lim": True, "is_interval": False},
        {"name": "NGC4244", "dist": 4.4,  "sigma": 28.0, "dsigma": 2.0, "logMstar": math.log10(2.0e9),
         "logMbh": math.log10(5.0e5), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
         "ht": "S", "src": "deLorenzi13", "is_lim": True, "is_interval": False},
        {"name": "LeoI",    "dist": 0.254,"sigma": 9.2,  "dsigma": 0.4, "logMstar": 6.70,
         "logMbh": 5.835, "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
         "ht": "E", "src": "Pascale24", "is_lim": True, "is_interval": False},
    ])
    if include_m33:
        recs.append({
            "name": "M33", "dist": 0.84, "sigma": 24.0, "dsigma": 1.2, "logMstar": math.log10(4.8e9),
            "logMbh": math.log10(1500.0), "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
            "ht": "S", "src": "Gebhardt01", "is_lim": True, "is_interval": False
        })
    return recs

# ==============================================================================
# 3. PRE-PACKED CENSORED OCCUPANCY-AWARE LIKELIHOOD & OPTIMIZERS
# ==============================================================================

def pack_sample(sample, occ_mode="zou25"):
    """Pre-pack list of galaxy dicts into contiguous numpy arrays once per fit."""
    sig = np.array([r["sigma"] for r in sample], dtype=float)
    dsig = np.array([r["dsigma"] for r in sample], dtype=float)
    dx = dsig / (sig * np.log(10.0))
    x = np.log10(sig / 160.0)
    y = np.array([r["logMbh"] for r in sample], dtype=float)
    dy = np.array([r["dlogMbh"] for r in sample], dtype=float)
    dy_lo = np.array([r["dlogMbh_lo"] for r in sample], dtype=float)
    dy_hi = np.array([r["dlogMbh_hi"] for r in sample], dtype=float)
    mstar = np.array([r["logMstar"] for r in sample], dtype=float)
    is_lim = np.array([r["is_lim"] for r in sample], dtype=bool)
    is_int = np.array([r.get("is_interval", False) for r in sample], dtype=bool)
    det = (~is_lim) & (~is_int)
    y_hi = np.array([r.get("logMbh_hi", np.nan) for r in sample], dtype=float)
    focc = resolve_focc(mstar, occ_mode)
    return {
        "n": len(sample), "sig": sig, "dsig": dsig, "x": x, "dx": dx,
        "y": y, "dy": dy, "dy_lo": dy_lo, "dy_hi": dy_hi, "mstar": mstar,
        "is_lim": is_lim, "is_int": is_int, "det": det, "y_hi": y_hi,
        "has_lim": bool(np.any(is_lim)), "has_int": bool(np.any(is_int)),
        "focc": focc, "is_unity": (occ_mode == "unity"),
        "log_focc_det": np.log(focc[det]),
    }

def eval_ll_packed(pk, mu, bloc, eps, asym=False, plume_mix=None, focc_override=None):
    det = pk["det"]; is_lim = pk["is_lim"]; is_int = pk["is_int"]
    dx = pk["dx"]; y = pk["y"]; dy = pk["dy"]
    focc = pk["focc"] if focc_override is None else focc_override
    log_focc_det = pk["log_focc_det"] if focc_override is None else np.log(focc[det])
    is_unity = pk["is_unity"] and (focc_override is None)

    var_tot = eps**2 + dy**2 + (bloc * dx)**2
    ll_i = np.zeros(pk["n"])

    if plume_mix is None:
        if not asym:
            vt_d = var_tot[det]
            ll_i[det] = log_focc_det - 0.5*np.log(2.0*np.pi*vt_d) - 0.5*(y[det] - mu[det])**2 / vt_d
        else:
            s_lo = np.sqrt(eps**2 + pk["dy_lo"]**2 + (bloc * dx)**2)
            s_hi = np.sqrt(eps**2 + pk["dy_hi"]**2 + (bloc * dx)**2)
            s_side = np.where(mu[det] <= y[det], s_lo[det], s_hi[det])
            ll_i[det] = (log_focc_det
                         + np.log(2.0 / (np.sqrt(2.0*np.pi) * (s_lo[det] + s_hi[det])))
                         - 0.5 * (y[det] - mu[det])**2 / (s_side**2))
        if pk["has_lim"]:
            z = (y[is_lim] - mu[is_lim]) / np.sqrt(var_tot[is_lim])
            if is_unity:
                ll_i[is_lim] = stats.norm.logcdf(z)
            else:
                p_lim = (1.0 - focc[is_lim]) + focc[is_lim] * stats.norm.cdf(z)
                ll_i[is_lim] = np.log(np.maximum(p_lim, 1e-300))
        if pk["has_int"]:
            st_i = np.sqrt(var_tot[is_int])
            d = (stats.norm.cdf((pk["y_hi"][is_int] - mu[is_int]) / st_i)
                 - stats.norm.cdf((y[is_int] - mu[is_int]) / st_i))
            ll_i[is_int] = np.log(np.maximum(focc[is_int] * d, 1e-300))
    else:
        w, mu_p, sl_p, ep_p = plume_mix
        var_p = ep_p**2 + dy**2 + (sl_p * dx)**2
        ld1 = np.log(1.0 - w + 1e-300) - 0.5*np.log(2.0*np.pi*var_tot[det]) - 0.5*(y[det]-mu[det])**2/var_tot[det]
        ld2 = np.log(w + 1e-300) - 0.5*np.log(2.0*np.pi*var_p[det]) - 0.5*(y[det]-mu_p[det])**2/var_p[det]
        ll_i[det] = log_focc_det + np.logaddexp(ld1, ld2)
        if pk["has_lim"]:
            c1 = stats.norm.cdf((y[is_lim] - mu[is_lim]) / np.sqrt(var_tot[is_lim]))
            c2 = stats.norm.cdf((y[is_lim] - mu_p[is_lim]) / np.sqrt(var_p[is_lim]))
            p_lim = (1.0 - focc[is_lim]) + focc[is_lim] * ((1.0 - w) * c1 + w * c2)
            ll_i[is_lim] = np.log(np.maximum(p_lim, 1e-300))
        if pk["has_int"]:
            st_i = np.sqrt(var_tot[is_int]); sp_i = np.sqrt(var_p[is_int])
            d1 = stats.norm.cdf((pk["y_hi"][is_int] - mu[is_int])/st_i) - stats.norm.cdf((y[is_int] - mu[is_int])/st_i)
            d2 = stats.norm.cdf((pk["y_hi"][is_int] - mu_p[is_int])/sp_i) - stats.norm.cdf((y[is_int] - mu_p[is_int])/sp_i)
            ll_i[is_int] = np.log(np.maximum(focc[is_int] * ((1.0 - w)*d1 + w*d2), 1e-300))
    return ll_i

def num_hess_se(fn, x0, h=1e-4):
    n = len(x0)
    H = np.zeros((n, n))
    f0 = fn(x0)
    for i in range(n):
        ei = np.zeros(n); ei[i] = h
        H[i, i] = (fn(x0 + ei) - 2.0*f0 + fn(x0 - ei)) / h**2
        for j in range(i + 1, n):
            ej = np.zeros(n); ej[j] = h
            val = (fn(x0 + ei + ej) - fn(x0 + ei - ej) - fn(x0 - ei + ej) + fn(x0 - ei - ej)) / (4.0*h**2)
            H[i, j] = H[j, i] = val
    cov = np.linalg.inv(H)
    _, logdetH = np.linalg.slogdet(H)
    return np.sqrt(np.maximum(np.diag(cov), 0.0)), cov, logdetH

def _opt_bfgs_safe(nll, init, maxiter_nm=5000):
    """Fast BFGS with automatic Nelder-Mead fallback if BFGS fails to converge."""
    r = optimize.minimize(nll, init, method="BFGS")
    if (not r.success) or (not np.isfinite(r.fun)):
        r_nm = optimize.minimize(nll, init, method="Nelder-Mead", options={"maxiter": maxiter_nm})
        r2 = optimize.minimize(nll, r_nm.x, method="BFGS")
        return r2 if (np.isfinite(r2.fun) and r2.fun <= r_nm.fun) else r_nm
    return r

def fit_pl(sub, occ_mode="zou25", asym=False, x0=None, need_se=True, pk=None):
    if pk is None:
        pk = pack_sample(sub, occ_mode)
    x = pk["x"]
    def nll(th):
        a, b, le = th; e = np.exp(le)
        return -float(np.sum(eval_ll_packed(pk, a + b*x, b, e, asym=asym)))
    init = [7.8, 4.3, np.log(0.45)] if x0 is None else x0
    r = _opt_bfgs_safe(nll, init, maxiter_nm=6000)
    if need_se:
        se, _, ldet = num_hess_se(nll, r.x)
    else:
        se, ldet = None, np.nan
    return r.x, se, -r.fun, ldet

def fit_plume(sub, occ_mode="zou25", logMs=5.0, seed_eps=None, asym=False, x0=None, need_se=True, pk=None):
    """Multi-start global optimizer for Volonteri (2010) plume model.
    Multi-start prevents narrow-scatter f_occ~1 bimodal trapping."""
    if pk is None:
        pk = pack_sample(sub, occ_mode)
    x = pk["x"]; Ms = 10.0**logMs
    def nll(th):
        a, b, le = th; e = np.exp(le)
        Mpl = 10.0**(a + b*x)
        mu = np.log10(Ms + Mpl)
        f_pl = Mpl / (Ms + Mpl)
        bloc = b * f_pl
        eps = e if seed_eps is None else np.sqrt((f_pl * e)**2 + ((1.0 - f_pl) * seed_eps)**2)
        return -float(np.sum(eval_ll_packed(pk, mu, bloc, eps, asym=asym)))
    inits = [[7.8, 4.5, np.log(0.45)] if x0 is None else list(x0)]
    if seed_eps is not None:
        # Second branch: shallower slope / broader high-sigma scatter (global mode at f_occ -> 1)
        inits.append([7.3, 2.0, np.log(0.85)])
    best_r = None
    for ini in inits:
        r = _opt_bfgs_safe(nll, ini, maxiter_nm=5000)
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    if need_se:
        se, _, ldet = num_hess_se(nll, best_r.x)
    else:
        se, ldet = None, np.nan
    return best_r.x, se, -best_r.fun, ldet

def fit_kelly_eiv(sub, occ_mode="zou25", need_se=True):
    """Closed-form Kelly (2007) Gaussian-prior hierarchical EIV censored likelihood."""
    pk = pack_sample(sub, occ_mode)
    x = pk["x"]; dx2 = pk["dx"]**2; y = pk["y"]; dy2 = pk["dy"]**2
    det = pk["det"]; is_lim = pk["is_lim"]; focc = pk["focc"]
    def nll(th):
        a, b, le, mx, ltx = th
        e2 = np.exp(2.0*le); tx2 = np.exp(2.0*ltx)
        vx = tx2 + dx2
        ll_x = -0.5*np.log(2.0*np.pi*vx) - 0.5*(x - mx)**2 / vx
        w = tx2 / vx
        mu_yx = a + b * (mx + w * (x - mx))
        v_yx = e2 + dy2 + (b**2) * tx2 * dx2 / vx
        ll_y = np.zeros(pk["n"])
        ll_y[det] = pk["log_focc_det"] - 0.5*np.log(2.0*np.pi*v_yx[det]) - 0.5*(y[det] - mu_yx[det])**2 / v_yx[det]
        if pk["has_lim"]:
            z = (y[is_lim] - mu_yx[is_lim]) / np.sqrt(v_yx[is_lim])
            if pk["is_unity"]:
                ll_y[is_lim] = stats.norm.logcdf(z)
            else:
                p_lim = (1.0 - focc[is_lim]) + focc[is_lim] * stats.norm.cdf(z)
                ll_y[is_lim] = np.log(np.maximum(p_lim, 1e-300))
        return -float(np.sum(ll_x + ll_y))
    init = [7.8, 4.0, np.log(0.45), float(np.mean(x)), np.log(max(float(np.std(x)), 0.1))]
    r = _opt_bfgs_safe(nll, init, maxiter_nm=8000)
    se = num_hess_se(nll, r.x)[0] if need_se else None
    return r.x, se, -r.fun

def fit_morph_suite(sample, occ_mode="zou25"):
    early = [r for r in sample if r["ht"] in ("E", "S0")]
    late  = [r for r in sample if r["ht"] == "S"]
    N = len(sample)
    pk_all = pack_sample(sample, occ_mode)
    pk_E   = pack_sample(early, occ_mode)
    pk_S   = pack_sample(late, occ_mode)

    # Pooled M0 (k=3)
    x0_p, se0_p, ll_p, _ = fit_pl(sample, occ_mode)
    bic_p = -2.0*ll_p + 3.0*np.log(N)

    # Pooled M2 (Het @ 100 km/s, k=4)
    sig_all = pk_all["sig"]; x_all = pk_all["x"]
    m_hi100 = sig_all >= 100.0
    def nll_p_m2(th):
        a, b, leh, lel = th; eh, el = np.exp(leh), np.exp(lel)
        return -float(np.sum(eval_ll_packed(pk_all, a + b*x_all, b, np.where(m_hi100, eh, el))))
    rp2 = optimize.minimize(nll_p_m2, [x0_p[0], x0_p[1], np.log(0.42), np.log(1.1)], method="Nelder-Mead", options={"maxiter": 5000})
    rp2 = optimize.minimize(nll_p_m2, rp2.x, method="BFGS")
    ll_p_m2 = -rp2.fun

    # Pooled M3 (Broken PL @ 100 km/s, k=4)
    x100_all = np.log10(sig_all / 100.0)
    def nll_p_m3(th):
        ab, bh, bl, le = th; e = np.exp(le)
        mu = np.where(m_hi100, ab + bh*x100_all, ab + bl*x100_all)
        blc = np.where(m_hi100, bh, bl)
        return -float(np.sum(eval_ll_packed(pk_all, mu, blc, e)))
    rp3 = optimize.minimize(nll_p_m3, [x0_p[0] + x0_p[1]*np.log10(100.0/160.0), 5.5, 2.5, x0_p[2]], method="Nelder-Mead", options={"maxiter": 5000})
    rp3 = optimize.minimize(nll_p_m3, rp3.x, method="BFGS")
    ll_p_m3 = -rp3.fun

    # Pooled M4 (Plume 1e5, k=3)
    _, _, ll_p_m4, _ = fit_plume(sample, occ_mode, 5.0, None)

    # Morph M1 (k=6): separate Early and Late unbroken homoscedastic PL
    xE, seE, llE, ldetE = fit_pl(early, occ_mode)
    xS, seS, llS, ldetS = fit_pl(late,  occ_mode)
    ll_m1 = llE + llS
    bic_m1 = -2.0*ll_m1 + 6.0*np.log(N)

    # Strictly-nested Morph M2 (k=7): common low-sigma scatter multiplier r = eps_lo / eps_hi below sig_s
    m2_res = {}
    for sig_s in [50.0, 65.0, 100.0]:
        mE_hi = pk_E["sig"] >= sig_s; mS_hi = pk_S["sig"] >= sig_s
        xE_v, xS_v = pk_E["x"], pk_S["x"]
        def nll_m2(th):
            aE, bE, leE, aS, bS, leS, lr = th
            eE, eS, rm = np.exp(leE), np.exp(leS), np.exp(lr)
            ll1 = float(np.sum(eval_ll_packed(pk_E, aE + bE*xE_v, bE, np.where(mE_hi, eE, eE*rm))))
            ll2 = float(np.sum(eval_ll_packed(pk_S, aS + bS*xS_v, bS, np.where(mS_hi, eS, eS*rm))))
            return -(ll1 + ll2)
        rm2 = optimize.minimize(nll_m2, [xE[0], xE[1], xE[2], xS[0], xS[1], xS[2], 0.1], method="Nelder-Mead", options={"maxiter": 8000})
        rm2 = optimize.minimize(nll_m2, rm2.x, method="BFGS")
        se2, _, _ = num_hess_se(nll_m2, rm2.x)
        dln = (-rm2.fun) - ll_m1
        m2_res[sig_s] = (np.exp(rm2.x[6]), np.exp(rm2.x[6])*se2[6], dln, stats.chi2.sf(max(2.0*dln, 0.0), 1))

    # Strictly-nested Morph M3 (k=7): common low-sigma slope shift d_beta below sig_b
    # PLUS fixed steep low-sigma branch test (bE_lo = bS_lo = 7.0 below sig_b)
    m3_res = {}
    for sig_b in [50.0, 65.0, 100.0]:
        mE_hi = pk_E["sig"] >= sig_b; mS_hi = pk_S["sig"] >= sig_b
        xbE = np.log10(pk_E["sig"] / sig_b); xbS = np.log10(pk_S["sig"] / sig_b)
        def nll_m3_shift(th):
            abE, bEh, leE, abS, bSh, leS, db = th
            eE, eS = np.exp(leE), np.exp(leS)
            bEl, bSl = bEh + db, bSh + db
            muE = np.where(mE_hi, abE + bEh*xbE, abE + bEl*xbE)
            muS = np.where(mS_hi, abS + bSh*xbS, abS + bSl*xbS)
            ll1 = float(np.sum(eval_ll_packed(pk_E, muE, np.where(mE_hi, bEh, bEl), eE)))
            ll2 = float(np.sum(eval_ll_packed(pk_S, muS, np.where(mS_hi, bSh, bSl), eS)))
            return -(ll1 + ll2)
        init3 = [xE[0]+xE[1]*np.log10(sig_b/160.0), xE[1], xE[2],
                 xS[0]+xS[1]*np.log10(sig_b/160.0), xS[1], xS[2], 0.0]
        rm3 = optimize.minimize(nll_m3_shift, init3, method="Nelder-Mead", options={"maxiter": 10000})
        rm3 = optimize.minimize(nll_m3_shift, rm3.x, method="BFGS")
        se3, _, _ = num_hess_se(nll_m3_shift, rm3.x)
        dln3 = (-rm3.fun) - ll_m1

        def fit_steep_sub(pk, m_hi, xb, xinit):
            def f(th):
                ab, bh, le = th; e = np.exp(le)
                mu = np.where(m_hi, ab + bh*xb, ab + 7.0*xb)
                return -float(np.sum(eval_ll_packed(pk, mu, np.where(m_hi, bh, 7.0), e)))
            r = optimize.minimize(f, xinit, method="Nelder-Mead", options={"maxiter": 5000})
            r = optimize.minimize(f, r.x, method="BFGS")
            ab, bh, le = r.x; e = np.exp(le)
            mu = np.where(m_hi, ab + bh*xb, ab + 7.0*xb)
            ll_vec = eval_ll_packed(pk, mu, np.where(m_hi, bh, 7.0), e)
            return -r.fun, r.x, ll_vec
        ll_stE, th_stE, llv_stE = fit_steep_sub(pk_E, mE_hi, xbE, [xE[0]+xE[1]*np.log10(sig_b/160.0), xE[1], xE[2]])
        ll_stS, th_stS, llv_stS = fit_steep_sub(pk_S, mS_hi, xbS, [xS[0]+xS[1]*np.log10(sig_b/160.0), xS[1], xS[2]])
        ll_steep = ll_stE + ll_stS
        llv_m1E = eval_ll_packed(pk_E, xE[0] + xE[1]*pk_E["x"], xE[1], np.exp(xE[2]))
        llv_m1S = eval_ll_packed(pk_S, xS[0] + xS[1]*pk_S["x"], xS[1], np.exp(xS[2]))
        dln_i = {early[i]["name"]: float(llv_stE[i] - llv_m1E[i]) for i in range(len(early))}
        dln_i.update({late[i]["name"]: float(llv_stS[i] - llv_m1S[i]) for i in range(len(late))})
        m3_res[sig_b] = {
            "bE_hi": rm3.x[1], "bS_hi": rm3.x[4], "db": rm3.x[6], "se_db": se3[6],
            "bE_lo": rm3.x[1] + rm3.x[6], "bS_lo": rm3.x[4] + rm3.x[6],
            "dlnL_vs_M1": dln3, "dlnL_steep_vs_M1": ll_steep - ll_m1,
            "dlnL_steep_vs_M3": ll_steep - (-rm3.fun),
            "sig_steep_vs_M3": np.sqrt(max(2.0*((-rm3.fun) - ll_steep), 0.0)),
            "steep_dlnL_per_gal": dln_i,
            "steep_abE": float(th_stE[0]), "steep_abS": float(th_stS[0]),
        }

    return {
        "pooled": (x0_p, se0_p, ll_p, bic_p, ll_p_m2 - ll_p, ll_p_m3 - ll_p, ll_p_m4 - ll_p, rp2.x, rp3.x),
        "morph_m1": (xE, seE, xS, seS, ll_m1, bic_m1, ll_m1 - ll_p, bic_m1 - bic_p),
        "m2": m2_res, "m3": m3_res,
    }

def fit_m2_separate(sample, occ_mode, sig_s):
    """Separate Early-only and Late-only heteroscedasticity (M2) LRTs below sig_s."""
    early = [r for r in sample if r["ht"] in ("E", "S0")]
    late  = [r for r in sample if r["ht"] == "S"]
    out = {}
    for tag, sub in [("E", early), ("S", late)]:
        pk = pack_sample(sub, occ_mode)
        x0, _, ll0, _ = fit_pl(sub, occ_mode, need_se=False, pk=pk)
        m_hi = pk["sig"] >= sig_s
        xv = pk["x"]
        def nll_one(th):
            a, b, le, lr = th
            lr_c = float(np.clip(lr, -4.0, 2.5))
            e, rm = math.exp(le), math.exp(lr_c)
            return -float(np.sum(eval_ll_packed(pk, a + b*xv, b, np.where(m_hi, e, e*rm))))
        best_r = None
        for lr0 in [-0.3, 0.1, 0.6]:
            r = optimize.minimize(nll_one, [x0[0], x0[1], x0[2], lr0], method="Nelder-Mead", options={"maxiter": 4000})
            r = optimize.minimize(nll_one, r.x, method="L-BFGS-B",
                                  bounds=[(None, None), (None, None), (-4.0, 1.5), (-3.5, 2.5)])
            if best_r is None or r.fun < best_r.fun:
                best_r = r
        dln = max((-best_r.fun) - ll0, 0.0)
        out[tag] = (math.exp(best_r.x[3]), dln, float(stats.chi2.sf(2.0*dln, 1)))
    return out

def profile_m3_db_ci(sample, occ_mode, sig_b, res_m3_entry, ll_m1):
    """Profile-likelihood 95% confidence interval (dlnL = -1.9207) on Morph M3 db_low."""
    early = [r for r in sample if r["ht"] in ("E", "S0")]
    late  = [r for r in sample if r["ht"] == "S"]
    pk_E = pack_sample(early, occ_mode); pk_S = pack_sample(late, occ_mode)
    xE, _, _, _ = fit_pl(early, occ_mode, need_se=False, pk=pk_E)
    xS, _, _, _ = fit_pl(late,  occ_mode, need_se=False, pk=pk_S)
    mE_hi = pk_E["sig"] >= sig_b; mS_hi = pk_S["sig"] >= sig_b
    xbE = np.log10(pk_E["sig"] / sig_b); xbS = np.log10(pk_S["sig"] / sig_b)
    initE = [xE[0] + xE[1]*math.log10(sig_b/160.0), xE[1], xE[2]]
    initS = [xS[0] + xS[1]*math.log10(sig_b/160.0), xS[1], xS[2]]

    def prof_ll(db_val):
        def opt_sub(pk, m_hi, xb, xinit):
            def f(th):
                ab, bh, le = th; e = math.exp(le); bl = bh + db_val
                mu = np.where(m_hi, ab + bh*xb, ab + bl*xb)
                return -float(np.sum(eval_ll_packed(pk, mu, np.where(m_hi, bh, bl), e)))
            r = _opt_bfgs_safe(f, xinit, maxiter_nm=4000)
            return -r.fun, r.x
        lE, tE = opt_sub(pk_E, mE_hi, xbE, initE)
        lS, tS = opt_sub(pk_S, mS_hi, xbS, initS)
        return lE + lS, float(tE[1] + db_val), float(tS[1] + db_val)

    db_hat = float(res_m3_entry["db"])
    ll_hat = float(ll_m1 + res_m3_entry["dlnL_vs_M1"])
    target = ll_hat - 0.5 * float(stats.chi2.ppf(0.95, 1))
    ci_lo = -np.inf
    prev_v = db_hat
    for dv in np.linspace(db_hat, db_hat - 8.0, 25)[1:]:
        if prof_ll(dv)[0] < target:
            ci_lo = float(optimize.brentq(lambda d: prof_ll(d)[0] - target, dv, prev_v, xtol=1e-3))
            break
        prev_v = dv
    ci_hi = np.inf
    prev_v = db_hat
    for dv in np.linspace(db_hat, db_hat + 8.0, 25)[1:]:
        if prof_ll(dv)[0] < target:
            ci_hi = float(optimize.brentq(lambda d: prof_ll(d)[0] - target, prev_v, dv, xtol=1e-3))
            break
        prev_v = dv
    _, bE_lo_min, bS_lo_min = prof_ll(ci_lo)
    _, bE_lo_max, bS_lo_max = prof_ll(ci_hi)
    p_m3 = float(stats.chi2.sf(max(2.0*res_m3_entry["dlnL_vs_M1"], 0.0), 1))
    return {
        "p_m3": p_m3, "ci_lo": ci_lo, "ci_hi": ci_hi, "width": ci_hi - ci_lo,
        "bE_lo_ci": (bE_lo_min, bE_lo_max), "bS_lo_ci": (bS_lo_min, bS_lo_max),
    }

def plume_profile_summary(sample, occ_mode, seed_eps=None, asym=False):
    early = [r for r in sample if r["ht"] in ("E", "S0")]
    late  = [r for r in sample if r["ht"] == "S"]
    pk_E = pack_sample(early, occ_mode)
    pk_S = pack_sample(late, occ_mode)
    xE, _, llE1, _ = fit_pl(early, occ_mode, asym=asym, need_se=False, pk=pk_E)
    xS, _, llS1, _ = fit_pl(late,  occ_mode, asym=asym, need_se=False, pk=pk_S)
    ll_m1 = llE1 + llS1
    grid = np.linspace(2.0, 6.0, 41)
    lls = np.empty_like(grid)
    curE, curS = xE, xS
    for idx, lm in enumerate(grid):
        curE, _, lE, _ = fit_plume(early, occ_mode, lm, seed_eps=seed_eps, asym=asym, x0=curE, need_se=False, pk=pk_E)
        curS, _, lS, _ = fit_plume(late,  occ_mode, lm, seed_eps=seed_eps, asym=asym, x0=curS, need_se=False, pk=pk_S)
        lls[idx] = lE + lS
    ll_max = max(ll_m1, float(np.max(lls)))
    dln = lls - ll_max
    idx_pk = int(np.argmax(lls))
    lim95 = np.nan
    for i in range(idx_pk, len(grid) - 1):
        if dln[i] >= -1.92 and dln[i+1] < -1.92:
            t = (-1.92 - dln[i]) / (dln[i+1] - dln[i])
            lim95 = grid[i] + t * (grid[i+1] - grid[i])
            break
    # Profile-likelihood-averaged Bayes factor over Volonteri (2010) DCBH window [4.5, 5.5]
    mh = (grid >= 4.5) & (grid <= 5.5)
    bf = np.trapezoid(np.exp(lls[mh] - ll_m1), grid[mh]) / (grid[mh][-1] - grid[mh][0])
    ll_50 = lls[int(np.argmin(np.abs(grid - 5.0)))]
    return ll_50 - ll_m1, math.log(max(bf, 1e-300)), lim95

# ==============================================================================
# 4. MAIN VERIFICATION RUNNER
# ==============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-002281 VERIFICATION SUITE (self-contained, stdlib + numpy + scipy)")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: Greene, Strader & Ho (2020) Table 9 Raw vs Deduplicated Audit
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] GREENE, STRADER & HO (2020) TABLE 9 AUDIT (RAW vs DEDUP)")
    g20_summary = {}
    for label, incl_lim, ht_filt in [
        ("All, no limits",  False, None),
        ("All, +limits",    True,  None),
        ("Early, +limits",  True,  ("E", "S0")),
        ("Late, no limits", False, ("S",)),
        ("Late, +limits",   True,  ("S",)),
    ]:
        out = []
        for dedup in [False, True]:
            s = build_g20_dataset(dedup=dedup, include_lims=incl_lim)
            if ht_filt is not None:
                s = [r for r in s if r["ht"] in ht_filt]
            x, se, ll, _ = fit_pl(s, occ_mode="unity")
            out.append((len(s), x[0], se[0], x[1], se[1], np.exp(x[2]), np.exp(x[2])*se[2]))
        (nr, ar, sar, br, sbr, er, ser), (nd, ad, sad, bd, sbd, ed, sed) = out
        g20_summary[label] = (out[0], out[1])
        print(f"  {label:16s} | RAW(N={nr:3d}): a={ar:.2f}+-{sar:.2f}, b={br:.2f}+-{sbr:.2f}, eps={er:.2f}+-{ser:.2f} | "
              f"DEDUP(N={nd:3d}): a={ad:.2f}+-{sad:.2f}, b={bd:.2f}+-{sbd:.2f}, eps={ed:.2f}+-{sed:.2f}")

    # --------------------------------------------------------------------------
    # SECTION 2: Morphological-Mixing Confounder & Audited 2026 Intact Fits
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] AUDITED 2026 INTACT CATALOG (N=140: 126 det + 14 lim): POOLED vs MORPH-STRATIFIED")
    s26_max  = build_audited_2026(nw_mode="max")
    s26_best = build_audited_2026(nw_mode="best")
    assert len(s26_max) == 140
    assert sum(not r["is_lim"] for r in s26_max) == 126
    assert sum(r["is_lim"] for r in s26_max) == 14
    assert sum(r["ht"] in ("E", "S0") for r in s26_max) == 88
    assert sum(r["ht"] == "S" for r in s26_max) == 52

    suites = {}
    for key, samp, occ in [
        ("NWmax_unity",  s26_max,  "unity"),
        ("NWmax_zou25",  s26_max,  "zou25"),
        ("NWbest_unity", s26_best, "unity"),
        ("NWbest_zou25", s26_best, "zou25"),
    ]:
        res = fit_morph_suite(samp, occ)
        suites[key] = res
        xp, sep, llp, bicp, d2p, d3p, d4p, rp2x, rp3x = res["pooled"]
        xE, seE, xS, seS, llm1, bicm1, dln_morph, dbic_morph = res["morph_m1"]
        print(f"\n  --- {key} ---")
        print(f"    Pooled M0 (k=3):  a={xp[0]:.3f}+-{sep[0]:.3f}, b={xp[1]:.3f}+-{sep[1]:.3f}, eps={np.exp(xp[2]):.3f} | lnL={llp:.2f}, BIC={bicp:.2f}")
        print(f"      Spurious Pooled M2(Het@100):  dlnL={d2p:+.2f} (eps_hi={np.exp(rp2x[2]):.2f}, eps_lo={np.exp(rp2x[3]):.2f})")
        print(f"      Spurious Pooled M3(Brk@100):  dlnL={d3p:+.2f} (b_hi={rp3x[1]:.2f}, b_lo={rp3x[2]:.2f})")
        print(f"      Spurious Pooled M4(Plume1e5): dlnL={d4p:+.2f}")
        print(f"    Morph M1  (k=6):  Early(a={xE[0]:.3f}+-{seE[0]:.3f}, b={xE[1]:.3f}+-{seE[1]:.3f}, eps={np.exp(xE[2]):.3f}+-{np.exp(xE[2])*seE[2]:.3f})")
        print(f"                      Late (a={xS[0]:.3f}+-{seS[0]:.3f}, b={xS[1]:.3f}+-{seS[1]:.3f}, eps={np.exp(xS[2]):.3f}+-{np.exp(xS[2])*seS[2]:.3f})")
        print(f"                      lnL={llm1:.2f}, dlnL(vs Pooled)={dln_morph:+.2f}, BIC={bicm1:.2f} (dBIC={dbic_morph:+.2f})")
        for ss in [50.0, 65.0, 100.0]:
            rm, srm, d2, p2 = res["m2"][ss]
            m3 = res["m3"][ss]
            p3 = float(stats.chi2.sf(max(2.0*m3["dlnL_vs_M1"], 0.0), 1))
            print(f"    sig={ss:3.0f}: M2 Het r={rm:.2f}+-{srm:.2f} (dlnL={d2:+.2f}, p={p2:.3f}) | "
                  f"M3 Shift db={m3['db']:+.2f}+-{m3['se_db']:.2f} (bE_lo={m3['bE_lo']:.2f}, bS_lo={m3['bS_lo']:.2f}, dlnL={m3['dlnL_vs_M1']:+.2f}, p={p3:.3f}) | "
                  f"Steep(b_lo=7): dlnL_M1={m3['dlnL_steep_vs_M1']:+.2f}, vs_M3={m3['dlnL_steep_vs_M3']:+.2f} ({m3['sig_steep_vs_M3']:.1f}sig)")

    # Asymmetric split-normal error check
    print("\n  Asymmetric split-normal vs symmetric log(M_BH) error propagation (NWmax, Morph M1 & Plume 1e5):")
    ear26 = [r for r in s26_max if r["ht"] in ("E", "S0")]
    lat26 = [r for r in s26_max if r["ht"] == "S"]
    asym_check = {}
    for occ in ["unity", "zou25"]:
        for asym in [False, True]:
            xE, seE, l1E, _ = fit_pl(ear26, occ, asym=asym)
            xS, seS, l1S, _ = fit_pl(lat26, occ, asym=asym)
            _, _, l4E, _ = fit_plume(ear26, occ, 5.0, None, asym=asym, x0=xE)
            _, _, l4S, _ = fit_plume(lat26, occ, 5.0, None, asym=asym, x0=xS)
            _, _, l4nE, _ = fit_plume(ear26, occ, 5.0, 0.25, asym=asym, x0=xE)
            _, _, l4nS, _ = fit_plume(lat26, occ, 5.0, 0.25, asym=asym, x0=xS)
            d_brd = (l4E + l4S) - (l1E + l1S)
            d_nrw = (l4nE + l4nS) - (l1E + l1S)
            asym_check[(occ, asym)] = (xE[1], xS[1], d_brd, d_nrw)
            tag = "ASYM" if asym else "SYMM"
            print(f"    {occ:5s} {tag}: bE={xE[1]:.3f}+-{seE[1]:.3f}, bS={xS[1]:.3f}+-{seS[1]:.3f} | dlnL(1e5 brd)={d_brd:+.2f}, (nrw)={d_nrw:+.2f}")

    # --------------------------------------------------------------------------
    # SECTION 2B: Low-sigma Lever-Arm, Break-Slope Identifiability (95% Profile CI)
    #             & Complete Early/Late Heteroscedasticity Audit
    # --------------------------------------------------------------------------
    print("\n[SECTION 2B] LOW-SIGMA LEVER-ARM, BREAK-SLOPE IDENTIFIABILITY & EARLY/LATE HETEROSCEDASTICITY AUDIT")
    low_sig_counts = {}
    for cut in [50.0, 65.0, 100.0]:
        sub = [r for r in s26_max if r["sigma"] < cut]
        e_det = [r for r in sub if r["ht"] in ("E", "S0") and not r["is_lim"]]
        e_lim = [r for r in sub if r["ht"] in ("E", "S0") and r["is_lim"]]
        s_det = [r for r in sub if r["ht"] == "S" and not r["is_lim"]]
        s_lim = [r for r in sub if r["ht"] == "S" and r["is_lim"]]
        low_sig_counts[cut] = (len(e_det) + len(s_det), len(e_det), len(s_det), len(e_lim) + len(s_lim), len(e_lim), len(s_lim))
        print(f"  sigma < {cut:5.1f} km/s: N={len(sub):2d} | det={len(e_det)+len(s_det):2d} (E:{len(e_det)}, S:{len(s_det)}) | lim={len(e_lim)+len(s_lim):2d} (E:{len(e_lim)}, S:{len(s_lim)})")
    e_det_50 = [r["sigma"] for r in s26_max if r["ht"] in ("E", "S0") and (not r["is_lim"]) and r["sigma"] < 50.0]
    s_det_50 = [r["sigma"] for r in s26_max if r["ht"] == "S" and (not r["is_lim"]) and r["sigma"] < 50.0]
    print(f"  sigma < 50 km/s detection span: Early N=4 in [{min(e_det_50):.1f}, {max(e_det_50):.1f}] km/s (dlog10 sig={math.log10(max(e_det_50)/min(e_det_50)):.3f} dex); "
          f"Late N=2 at {sorted(s_det_50)} km/s")

    print("\n  Lever-arm check: Full-range vs sigma>=50, sigma>=100, and sigma<100 single-PL fits:")
    lever_res = {}
    for key, samp, occ in [("NWmax_zou25", s26_max, "zou25"), ("NWmax_unity", s26_max, "unity"),
                           ("NWbest_zou25", s26_best, "zou25"), ("NWbest_unity", s26_best, "unity")]:
        for grp, flt in [("Early", lambda r: r["ht"] in ("E", "S0")), ("Late", lambda r: r["ht"] == "S")]:
            if grp == "Early" and key != "NWmax_zou25":
                continue  # Early is invariant across NW12 & occ treatments
            g_all = [r for r in samp if flt(r)]
            for tag, sub in [("Full", g_all), ("sig>=50", [r for r in g_all if r["sigma"] >= 50.0]),
                             ("sig>=100", [r for r in g_all if r["sigma"] >= 100.0]),
                             ("sig<100", [r for r in g_all if r["sigma"] < 100.0])]:
                nd = sum(not r["is_lim"] for r in sub); nl = sum(r["is_lim"] for r in sub)
                x, se, _, _ = fit_pl(sub, occ)
                lever_res[(key, grp, tag)] = (x[1], se[1], math.exp(x[2]))
                print(f"    {key:12s} {grp:5s} {tag:8s} (N={len(sub):2d}: {nd:2d}d+{nl:2d}l): a={x[0]:.3f}+-{se[0]:.3f}, b={x[1]:.3f}+-{se[1]:.3f}, eps={math.exp(x[2]):.3f}")

    print("\n  Morph M3 profile-likelihood 95% CIs on low-sigma slope shift db_low (all 4 treatments x 3 breaks):")
    prof_m3_res = {}
    for key, samp, occ in [("NWmax_zou25", s26_max, "zou25"), ("NWmax_unity", s26_max, "unity"),
                           ("NWbest_zou25", s26_best, "zou25"), ("NWbest_unity", s26_best, "unity")]:
        ll_m1 = suites[key]["morph_m1"][4]
        for sb in [50.0, 65.0, 100.0]:
            m3 = suites[key]["m3"][sb]
            ci = profile_m3_db_ci(samp, occ, sb, m3, ll_m1)
            prof_m3_res[(key, sb)] = ci
            print(f"    {key:12s} sig_b={sb:3.0f}: db={m3['db']:+.2f}+-{m3['se_db']:.2f} (dlnL={m3['dlnL_vs_M1']:+.2f}, p={ci['p_m3']:.3f}) | "
                  f"95% prof CI [{ci['ci_lo']:+.2f}, {ci['ci_hi']:+.2f}] (w={ci['width']:.2f}) | "
                  f"bE_lo[{ci['bE_lo_ci'][0]:.2f},{ci['bE_lo_ci'][1]:.2f}] bS_lo[{ci['bS_lo_ci'][0]:.2f},{ci['bS_lo_ci'][1]:.2f}]")

    print("\n  Complete 4x3 Heteroscedasticity (M2) Audit: Joint vs Early-only vs Late-only:")
    m2_sep_res = {}
    for key, samp, occ in [("NWmax_zou25", s26_max, "zou25"), ("NWmax_unity", s26_max, "unity"),
                           ("NWbest_zou25", s26_best, "zou25"), ("NWbest_unity", s26_best, "unity")]:
        for ss in [50.0, 65.0, 100.0]:
            rm, srm, d2, p2 = suites[key]["m2"][ss]
            sep = fit_m2_separate(samp, occ, ss)
            m2_sep_res[(key, ss)] = sep
            rE, dE, pE = sep["E"]; rS, dS, pS = sep["S"]
            flag = "SIGNIF (p<0.05)" if p2 < 0.05 else "ns (p>=0.05)   "
            print(f"    {key:12s} sig_s={ss:3.0f}: Joint r={rm:.2f}+-{srm:.2f} (dlnL={d2:+.2f}, p={p2:.3f}) [{flag}] | "
                  f"E-only rE={rE:.2f} (p={pE:.3f}) | S-only rS={rS:.2f} (p={pS:.3f})")

    # --------------------------------------------------------------------------
    # SECTION 3: Volonteri Plume Sensitivity Matrix (incl. 2025-Dec 2026 updates)
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] VOLONTERI (2010) HEAVY-SEED PLUME SENSITIVITY MATRIX (MORPH-STRATIFIED, MULTI-START)")
    print(f"  {'Scenario':48s} {'Occ':6s} {'dlnL(1e5)':9s} {'lnB_prof':9s} {'95%UL(logMs)':12s}")
    scenarios = [
        ("Fiducial 2026 Intact (NW max, broad)",           s26_max,  "unity",  None, "f=1"),
        ("Fiducial 2026 Intact (NW max, broad)",           s26_max,  ZOU_HIGH, None, "Zou84%"),
        ("Fiducial 2026 Intact (NW max, broad)",           s26_max,  ZOU_MED,  None, "Zou50%"),
        ("Fiducial 2026 Intact (NW max, broad)",           s26_max,  ZOU_LOW,  None, "Zou16%"),
        ("Fiducial 2026 Intact (NW max, narrow 0.25)",     s26_max,  "unity",  0.25, "f=1"),
        ("Fiducial 2026 Intact (NW max, narrow 0.25)",     s26_max,  ZOU_MED,  0.25, "Zou50%"),
        ("2026 Intact (NW best, broad)",                   s26_best, "unity",  None, "f=1"),
        ("2026 Intact (NW best, broad)",                   s26_best, ZOU_MED,  None, "Zou50%"),
        ("2026 Intact (NW best, narrow 0.25)",             s26_best, "unity",  0.25, "f=1"),
        ("2026 Intact (NW best, narrow 0.25)",             s26_best, ZOU_MED,  0.25, "Zou50%"),
        ("With Waters+26 NGC5102 + Nguyen+25 NGC4736",     build_audited_2026(updates_2025_26=True), ZOU_MED, None, "Zou50%"),
        ("NGC 205 sig=23.3 (Ho+09, broad)",                build_audited_2026(ngc205_sig=23.3), ZOU_MED, None, "Zou50%"),
        ("NGC 205 sig=40.0 (G20, broad)",                  build_audited_2026(ngc205_sig=40.0), ZOU_MED, None, "Zou50%"),
        ("NGC 205 as 3sig UL (<1.02e5, broad)",            build_audited_2026(ngc205_as_lim=True), ZOU_MED, None, "Zou50%"),
        ("NGC 4395 RM 1.7e4 (Cho+21, broad)",              build_audited_2026(ngc4395_mode="rm_cho21"), "unity", None, "f=1"),
        ("NGC 4395 RM 1.7e4 (Cho+21, broad)",              build_audited_2026(ngc4395_mode="rm_cho21"), ZOU_MED, None, "Zou50%"),
        ("NGC 4395 RM 9.1e3 sig=18 (Woo+19, broad)",       build_audited_2026(ngc4395_mode="rm_woo19", ngc4395_sig=18.0, ngc4395_dsig=1.0), ZOU_MED, None, "Zou50%"),
        ("NGC 4395 excluded (broad)",                      build_audited_2026(ngc4395_mode="exclude"), ZOU_MED, None, "Zou50%"),
        ("Without M33 (broad)",                            build_audited_2026(include_m33=False), "unity", None, "f=1"),
        ("Without M33 (broad)",                            build_audited_2026(include_m33=False), ZOU_MED, None, "Zou50%"),
        ("Without IC 750 (broad)",                         build_audited_2026(include_ic750=False), ZOU_MED, None, "Zou50%"),
        ("Intact + Stripped (Haberle24 oCen+B023, brd)",   build_audited_2026(stripped_mode="ocen_b023"), "unity", None, "f=1"),
        ("Intact + Stripped (Haberle24 oCen+B023, brd)",   build_audited_2026(stripped_mode="ocen_b023"), ZOU_MED, None, "Zou50%"),
        ("Intact + Stripped (Haberle24 oCen+B023, nrw)",   build_audited_2026(stripped_mode="ocen_b023"), ZOU_MED, 0.25, "Zou50%"),
        ("Intact + Stripped (Goold26 oCen+B023, brd)",     build_audited_2026(stripped_mode="ocen_goold26_b023"), ZOU_MED, None, "Zou50%"),
        ("Intact + Stripped (Goold26 oCen+B023, nrw)",     build_audited_2026(stripped_mode="ocen_goold26_b023"), ZOU_MED, 0.25, "Zou50%"),
        ("Intact + oCen+B023+M54(FP<3000, broad)",         build_audited_2026(stripped_mode="ocen_b023_m54lim"), ZOU_MED, None, "Zou50%"),
        ("Intact + oCen+B023+M54(det 1e4, broad)",         build_audited_2026(stripped_mode="ocen_b023_m54det"), ZOU_MED, None, "Zou50%"),
        ("Intact + oCen+B023+M54(det 1e4, narrow)",        build_audited_2026(stripped_mode="ocen_b023_m54det"), ZOU_MED, 0.25, "Zou50%"),
    ]
    plume_results = {}
    for desc, samp, occ, seps, olbl in scenarios:
        d50, lnB, u95 = plume_profile_summary(samp, occ, seed_eps=seps)
        plume_results[(desc, olbl)] = (d50, lnB, u95)
        print(f"  {desc:48s} {olbl:6s} {d50:+9.2f} {lnB:+9.2f} {u95:12.2f}")

    # Check 2025-Dec 2026 catalog update slopes
    s26_upd = build_audited_2026(updates_2025_26=True)
    xE_upd, seE_upd, _, _ = fit_pl([r for r in s26_upd if r["ht"] in ("E", "S0")], "zou25")
    xS_upd, seS_upd, _, _ = fit_pl([r for r in s26_upd if r["ht"] == "S"], "zou25")
    print(f"\n  2025-2026 Update Check (Waters+26 NGC5102 + Nguyen+25 NGC4736, zou25):")
    print(f"    Early: a={xE_upd[0]:.3f}, b={xE_upd[1]:.3f}+-{seE_upd[1]:.3f}, eps={np.exp(xE_upd[2]):.3f} | "
          f"Late: a={xS_upd[0]:.3f}, b={xS_upd[1]:.3f}+-{seS_upd[1]:.3f}, eps={np.exp(xS_upd[2]):.3f}")

    # 2D Gauss-Hermite posterior marginalization over Zou+2025 (logM0, theta) + Laplace Hessian
    gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
    gh_w = gh_w / np.sqrt(np.pi)
    lm0_nodes = 9.46 + np.sqrt(2.0) * 0.41 * gh_x
    th_nodes  = np.clip(0.80 + np.sqrt(2.0) * 0.35 * gh_x, 0.20, 2.50)
    z1, z4b, z4n, wts = [], [], [], []
    for i, lm0 in enumerate(lm0_nodes):
        for j, thv in enumerate(th_nodes):
            occ = (lm0, 3.91, thv)
            _, _, l1E, d1E = fit_pl(ear26, occ)
            _, _, l1S, d1S = fit_pl(lat26, occ)
            _, _, l4E, d4E = fit_plume(ear26, occ, 5.0, None)
            _, _, l4S, d4S = fit_plume(lat26, occ, 5.0, None)
            _, _, lnE, dnE = fit_plume(ear26, occ, 5.0, 0.25)
            _, _, lnS, dnS = fit_plume(lat26, occ, 5.0, 0.25)
            z1.append((l1E + l1S) - 0.5*(d1E + d1S))
            z4b.append((l4E + l4S) - 0.5*(d4E + d4S))
            z4n.append((lnE + lnS) - 0.5*(dnE + dnS))
            wts.append(gh_w[i] * gh_w[j])
    wts = np.array(wts)
    def lse_w(v):
        v = np.asarray(v); m = np.max(v)
        return m + np.log(np.sum(wts * np.exp(v - m)))
    lnB_marg_brd = lse_w(z4b) - lse_w(z1)
    lnB_marg_nrw = lse_w(z4n) - lse_w(z1)
    print(f"\n  Zou+2025 Posterior-Marginalized Laplace Bayes Factors (7x7 Gauss-Hermite):")
    print(f"    ln B(Plume 1e5 broad  / PL) = {lnB_marg_brd:+.3f} (B = {np.exp(lnB_marg_brd):.2f})")
    print(f"    ln B(Plume 1e5 narrow / PL) = {lnB_marg_nrw:+.3f} (B = {np.exp(lnB_marg_nrw):.2f})")

    # Joint dynamical + Zou+2025 Gaussian prior free-f_occ MAP
    pk_E26 = pack_sample(ear26, "zou25"); pk_S26 = pack_sample(lat26, "zou25")
    def fit_joint_free_occ(mode="M1", seed_eps=None):
        xE_v, xS_v = pk_E26["x"], pk_S26["x"]
        mE_v, mS_v = pk_E26["mstar"], pk_S26["mstar"]
        def nll(th):
            aE, bE, leE, aS, bS, leS, lm0, thv = th
            if thv <= 0.1 or thv > 3.0 or lm0 < 7.0 or lm0 > 11.5:
                return 1e12
            eE, eS = np.exp(leE), np.exp(leS)
            foE = f_occ_zou25(mE_v, lm0, 3.91, thv)
            foS = f_occ_zou25(mS_v, lm0, 3.91, thv)
            s_m0 = 0.32 if lm0 >= 9.46 else 0.51
            s_th = 0.55 if thv >= 0.80 else 0.30
            pen = 0.5*((lm0 - 9.46)/s_m0)**2 + 0.5*((thv - 0.80)/s_th)**2
            if mode == "M1":
                llE = float(np.sum(eval_ll_packed(pk_E26, aE + bE*xE_v, bE, eE, focc_override=foE)))
                llS = float(np.sum(eval_ll_packed(pk_S26, aS + bS*xS_v, bS, eS, focc_override=foS)))
            else:
                def eval_p(pk, xv, a, b, e, fo):
                    Mpl = 10.0**(a + b*xv); mu = np.log10(1e5 + Mpl); f_pl = Mpl/(1e5 + Mpl)
                    ep = e if seed_eps is None else np.sqrt((f_pl*e)**2 + ((1.0 - f_pl)*seed_eps)**2)
                    return float(np.sum(eval_ll_packed(pk, mu, b*f_pl, ep, focc_override=fo)))
                llE = eval_p(pk_E26, xE_v, aE, bE, eE, foE)
                llS = eval_p(pk_S26, xS_v, aS, bS, eS, foS)
            return -(llE + llS) + pen
        r = optimize.minimize(nll, [8.05, 4.26, np.log(0.40), 7.38, 3.50, np.log(0.55), 9.46, 0.80],
                              method="Nelder-Mead", options={"maxiter": 10000})
        r = optimize.minimize(nll, r.x, method="BFGS")
        return r.x, -r.fun

    xj1, lp1 = fit_joint_free_occ("M1")
    xj4, lp4 = fit_joint_free_occ("M4", None)
    xj4n, lp4n = fit_joint_free_occ("M4", 0.25)
    print(f"  Joint Dynamical + Zou+2025 Prior Free-f_occ MAP:")
    print(f"    M1 (PL):           logM0={xj1[6]:.2f}, theta={xj1[7]:.2f}, f_occ(9.5)={f_occ_zou25(9.5, xj1[6], 3.91, xj1[7]):.3f}, bE={xj1[1]:.2f}, bS={xj1[4]:.2f}")
    print(f"    M4 (Plume broad):  logM0={xj4[6]:.2f}, theta={xj4[7]:.2f}, dlnP={lp4-lp1:+.2f}")
    print(f"    M4 (Plume narrow): logM0={xj4n[6]:.2f}, theta={xj4n[7]:.2f}, dlnP={lp4n-lp1:+.2f}")

    # Two-channel hybrid mixture w_heavy profile (Morph-stratified)
    print("  Two-channel hybrid mixture w_heavy(M_seed=1e5) dlnL(vs M1):")
    for lbl, samp, occ in [("NWmax unity", s26_max, "unity"), ("NWmax zou25", s26_max, "zou25"),
                           ("NWbest unity", s26_best, "unity"), ("NWbest zou25", s26_best, "zou25")]:
        ear = [r for r in samp if r["ht"] in ("E", "S0")]
        lat = [r for r in samp if r["ht"] == "S"]
        pk_e = pack_sample(ear, occ); pk_l = pack_sample(lat, occ)
        xE, _, l1E, _ = fit_pl(ear, occ)
        xS, _, l1S, _ = fit_pl(lat, occ)
        ll0 = l1E + l1S
        row = []
        for w in [0.0, 0.25, 0.50, 0.75, 0.90, 1.0]:
            def opt_w(pk, xinit):
                xv = pk["x"]
                def f(th):
                    a, b, le = th; e = np.exp(le)
                    mu_pl = a + b*xv; Mpl = 10.0**mu_pl
                    mu_p = np.log10(1e5 + Mpl); sl_p = b * Mpl / (1e5 + Mpl)
                    return -float(np.sum(eval_ll_packed(pk, mu_pl, b, e, plume_mix=(w, mu_p, sl_p, e))))
                r = optimize.minimize(f, xinit, method="Nelder-Mead", options={"maxiter": 3000})
                return -r.fun
            dln = (opt_w(pk_e, xE) + opt_w(pk_l, xS)) - ll0
            row.append(f"w={w:.2f}:{dln:+6.2f}")
        print(f"    {lbl:13s}: " + " | ".join(row))

    # --------------------------------------------------------------------------
    # SECTION 4: HIGH-f_occ SENSITIVITY SWEEP & CRITICAL PHASE BOUNDARY
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] HIGH-f_occ SENSITIVITY SWEEP (ZOU25 / CHO24 / CONST / BURKE25 / f=1) & PHASE BOUNDARY")
    high_focc_res = {}
    for lbl, occ in [
        ("Zou+2025 16th%",  ZOU_LOW),
        ("Zou+2025 50th%",  ZOU_MED),
        ("Cho & Woo (2024)", "cho24"),
        ("Zou+2025 84th%",  ZOU_HIGH),
        ("Const f_occ=0.75", 0.75),
        ("Const f_occ=0.85", 0.85),
        ("Const f_occ=0.90", 0.90),
        ("Const f_occ=0.95", 0.95),
        ("Const f_occ=0.98", 0.98),
        ("Burke+2025 95%LB", "burke25"),
        ("Tobit f_occ=1.00", "unity"),
    ]:
        xS, seS, _, _ = fit_pl(lat26, occ)
        d_b, _, u_b = plume_profile_summary(s26_max, occ, None)
        d_n, _, u_n = plume_profile_summary(s26_max, occ, 0.25)
        f_90  = float(resolve_focc(np.array([9.0]), occ)[0])
        f_m33 = float(resolve_focc(np.array([math.log10(4.8e9)]), occ)[0])
        high_focc_res[lbl] = (f_90, f_m33, xS[1], d_b, u_b, d_n, u_n)
        print(f"  {lbl:18s} | f(9.0)={f_90:.3f} f(M33)={f_m33:.4f} | bS={xS[1]:.2f}+-{seS[1]:.2f} | "
              f"Brd: dlnL={d_b:+6.2f}, UL={u_b:.2f} | Nrw: dlnL={d_n:+6.2f}, UL={u_n:.2f}")

    def dln_const_f(fo, seed_eps=None):
        _, _, l1E, _ = fit_pl(ear26, fo, need_se=False)
        _, _, l1S, _ = fit_pl(lat26, fo, need_se=False)
        _, _, l4E, _ = fit_plume(ear26, fo, 5.0, seed_eps, need_se=False)
        _, _, l4S, _ = fit_plume(lat26, fo, 5.0, seed_eps, need_se=False)
        return (l4E + l4S) - (l1E + l1S)

    f_crit_brd_2 = optimize.brentq(lambda f: dln_const_f(f, None) + 2.0, 0.70, 0.9999, xtol=1e-4)
    f_crit_brd_3 = optimize.brentq(lambda f: dln_const_f(f, None) + 4.5, 0.70, 0.99999, xtol=1e-5)
    f_crit_nrw_2 = optimize.brentq(lambda f: dln_const_f(f, 0.25) + 2.0, 0.70, 0.9999, xtol=1e-4)
    f_crit_nrw_3 = optimize.brentq(lambda f: dln_const_f(f, 0.25) + 4.5, 0.70, 0.99999, xtol=1e-5)
    print(f"  Critical constant f_occ (Broad      ): 2sig (dlnL=-2.0) at f_crit={f_crit_brd_2:.4f}, 3sig (dlnL=-4.5) at f_crit={f_crit_brd_3:.4f}")
    print(f"  Critical constant f_occ (Narrow 0.25): 2sig (dlnL=-2.0) at f_crit={f_crit_nrw_2:.4f}, 3sig (dlnL=-4.5) at f_crit={f_crit_nrw_3:.4f}")

    # --------------------------------------------------------------------------
    # SECTION 5: FULL 140-OBJECT LEAVE-ONE-OUT (LOO) JACKKNIFE & ANCHOR AUDIT
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] FULL 140-OBJECT LEAVE-ONE-OUT (LOO) JACKKNIFE & ANCHOR SENSITIVITY")
    xE0, seE0, l1E0, _ = fit_pl(ear26, "zou25")
    xS0, seS0, l1S0, _ = fit_pl(lat26, "zou25")
    _, _, l4E0, _ = fit_plume(ear26, "zou25", 5.0, None, x0=xE0)
    _, _, l4S0, _ = fit_plume(lat26, "zou25", 5.0, None, x0=xS0)
    d0_z = (l4E0 + l4S0) - (l1E0 + l1S0)

    xEu0, _, l1Eu0, _ = fit_pl(ear26, "unity")
    xSu0, _, l1Su0, _ = fit_pl(lat26, "unity")
    _, _, l4Eu0, _ = fit_plume(ear26, "unity", 5.0, None, x0=xEu0)
    _, _, l4Su0, _ = fit_plume(lat26, "unity", 5.0, None, x0=xSu0)
    d0_u = (l4Eu0 + l4Su0) - (l1Eu0 + l1Su0)

    loo_E = []
    for i, r in enumerate(ear26):
        sub = ear26[:i] + ear26[i+1:]
        pk_z = pack_sample(sub, "zou25"); pk_u = pack_sample(sub, "unity")
        xe, _, l1, _ = fit_pl(sub, "zou25", x0=xE0, need_se=False, pk=pk_z)
        _, _, l4, _ = fit_plume(sub, "zou25", 5.0, None, x0=xe, need_se=False, pk=pk_z)
        _, _, l1u, _ = fit_pl(sub, "unity", x0=xEu0, need_se=False, pk=pk_u)
        _, _, l4u, _ = fit_plume(sub, "unity", 5.0, None, x0=xEu0, need_se=False, pk=pk_u)
        loo_E.append((r["name"], xe[1], np.exp(xe[2]), (l4 + l4S0) - (l1 + l1S0), (l4u + l4Su0) - (l1u + l1Su0)))

    loo_S = []
    for i, r in enumerate(lat26):
        sub = lat26[:i] + lat26[i+1:]
        pk_z = pack_sample(sub, "zou25"); pk_u = pack_sample(sub, "unity")
        xs, _, l1, _ = fit_pl(sub, "zou25", x0=xS0, need_se=False, pk=pk_z)
        _, _, l4, _ = fit_plume(sub, "zou25", 5.0, None, x0=xs, need_se=False, pk=pk_z)
        xsu, _, l1u, _ = fit_pl(sub, "unity", x0=xSu0, need_se=False, pk=pk_u)
        _, _, l4u, _ = fit_plume(sub, "unity", 5.0, None, x0=xsu, need_se=False, pk=pk_u)
        loo_S.append((r["name"], xs[1], np.exp(xs[2]), xsu[1], (l4E0 + l4) - (l1E0 + l1), (l4Eu0 + l4u) - (l1Eu0 + l1u)))

    def jack_se(arr):
        n = len(arr); return math.sqrt((n - 1.0) / n * float(np.sum((arr - np.mean(arr))**2)))

    bE_arr = np.array([v[1] for v in loo_E]); eE_arr = np.array([v[2] for v in loo_E])
    bS_arr = np.array([v[1] for v in loo_S]); eS_arr = np.array([v[2] for v in loo_S])
    bSu_arr = np.array([v[3] for v in loo_S])
    dz_all = np.array([v[3] for v in loo_E] + [v[4] for v in loo_S])
    du_all = np.array([v[4] for v in loo_E] + [v[5] for v in loo_S])

    print(f"  Early (N=88, zou25): bE in [{bE_arr.min():.3f}, {bE_arr.max():.3f}] (jack SE={jack_se(bE_arr):.3f} vs Hess {seE0[1]:.3f}), epsE in [{eE_arr.min():.3f}, {eE_arr.max():.3f}]")
    print(f"  Late  (N=52, zou25): bS in [{bS_arr.min():.3f}, {bS_arr.max():.3f}] (jack SE={jack_se(bS_arr):.3f} vs Hess {seS0[1]:.3f}), epsS in [{eS_arr.min():.3f}, {eS_arr.max():.3f}]")
    print(f"  Late  (N=52, unity): bS in [{bSu_arr.min():.3f}, {bSu_arr.max():.3f}] (jack SE={jack_se(bSu_arr):.3f})")
    print(f"  Plume dlnL(1e5) LOO range (all 140 drops): zou25 in [{dz_all.min():+.2f}, {dz_all.max():+.2f}] (fid {d0_z:+.2f}); unity in [{du_all.min():+.2f}, {du_all.max():+.2f}] (fid {d0_u:+.2f})")
    print("  Key low-mass anchors (Early):")
    for nm in ["M32", "NGC205", "NGC404", "NGC5102", "NGC5206", "NGC3593", "Fornax", "LeoI"]:
        row = [v for v in loo_E if v[0] == nm][0]
        print(f"    -{nm:8s}: bE={row[1]:.3f} (db={row[1]-xE0[1]:+.3f}), epsE={row[2]:.3f}, dlnL_zou={row[3]:+.2f}, dlnL_u={row[4]:+.2f}")
    print("  Key low-mass anchors (Late):")
    for nm in ["M33", "IC750", "IC342", "NGC4395", "NGC300", "NGC428", "NGC5055"]:
        row = [v for v in loo_S if v[0] == nm][0]
        print(f"    -{nm:8s}: bS_z={row[1]:.3f} (db={row[1]-xS0[1]:+.3f}), epsS={row[2]:.3f}, bS_u={row[3]:.3f}, dlnL_zou={row[4]:+.2f}, dlnL_u={row[5]:+.2f}")

    # --------------------------------------------------------------------------
    # SECTION 6: ERRORS-IN-VARIABLES (EIV) ATTENUATION & KELLY (2007) EIV TEST
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] ERRORS-IN-VARIABLES (EIV) ATTENUATION & KELLY (2007) HIERARCHICAL EIV")
    def fit_no_dx(sub, occ_mode="zou25"):
        return fit_pl([dict(r, dsigma=0.0) for r in sub], occ_mode)

    eiv_real = {}
    for name, sub, occ in [("Early (N=88, zou25)", ear26, "zou25"),
                           ("Late  (N=52, zou25)", lat26, "zou25"),
                           ("Late  (N=52, unity)", lat26, "unity")]:
        det_only = [r for r in sub if not r["is_lim"]]
        xd = np.array([math.log10(r["sigma"]/160.0) for r in det_only])
        yd = np.array([r["logMbh"] for r in det_only])
        b_ols, a_ols = np.polyfit(xd, yd, 1)
        e_ols = np.std(yd - (a_ols + b_ols*xd), ddof=2)
        x_nd, se_nd, _, _ = fit_no_dx(sub, occ)
        x_ev, se_ev, _, _ = fit_pl(sub, occ)
        x_kl, se_kl, _    = fit_kelly_eiv(sub, occ)
        eiv_real[name] = (b_ols, x_nd[1], x_ev[1], x_kl[1], np.exp(x_nd[2]), np.exp(x_ev[2]), np.exp(x_kl[2]))
        print(f"  {name}:")
        print(f"    Naive uncens OLS (no lim, dx=0): b={b_ols:.3f}, eps_rms={e_ols:.3f}")
        print(f"    Censored MLE (dx=0)            : b={x_nd[1]:.3f}+-{se_nd[1]:.3f}, eps={np.exp(x_nd[2]):.3f}")
        print(f"    Effective-var EIV (fiducial)   : b={x_ev[1]:.3f}+-{se_ev[1]:.3f}, eps={np.exp(x_ev[2]):.3f}")
        print(f"    Kelly (2007) hier. EIV         : b={x_kl[1]:.3f}+-{se_kl[1]:.3f}, eps={np.exp(x_kl[2]):.3f} (mu_x={x_kl[3]:.2f}, tau_x={np.exp(x_kl[4]):.3f})")

    # Synthetic EIV attenuation Monte Carlo (deterministic seed=20261227, 80 trials)
    rng_eiv = np.random.default_rng(20261227)
    x_emp = np.array([math.log10(r["sigma"]/160.0) for r in lat26])
    dx_emp = np.array([r["dsigma"]/(r["sigma"]*math.log(10.0)) for r in lat26])
    mstar_emp = np.array([r["logMstar"] for r in lat26])
    focc_emp = f_occ_zou25(mstar_emp, *ZOU_MED)
    dy_emp = np.array([r["dlogMbh"] if not r["is_lim"] else 0.08 for r in lat26])
    eiv_mc = {}
    for scale_lbl, dx_mult in [("1x empirical dsig/sig (~9%)", 1.0), ("2x dwarf dsig/sig (~18%)", 2.0)]:
        b_true, a_true, e_true = 3.50, 7.38, 0.55
        tau_x_tr = float(np.std(x_emp)); mu_x_tr = float(np.mean(x_emp))
        dx_sim = dx_emp * dx_mult
        res_nd, res_ev, res_kl = [], [], []
        for _ in range(80):
            xt = rng_eiv.normal(mu_x_tr, tau_x_tr, size=len(lat26))
            xo = xt + rng_eiv.normal(0.0, dx_sim)
            sig_o = 160.0 * (10.0**xo)
            dsig_o = sig_o * dx_sim * math.log(10.0)
            yt = rng_eiv.normal(a_true + b_true * xt, e_true)
            yo = yt + rng_eiv.normal(0.0, dy_emp)
            occ_draw = rng_eiv.random(len(lat26)) < focc_emp
            sim_recs = []
            for idx in range(len(lat26)):
                u_lim = 5.5
                if (not occ_draw[idx]) and (sig_o[idx] < 45.0):
                    sim_recs.append({"sigma": sig_o[idx], "dsigma": dsig_o[idx], "logMstar": mstar_emp[idx],
                                     "logMbh": u_lim, "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                                     "is_lim": True, "is_interval": False})
                elif occ_draw[idx] and (sig_o[idx] < 45.0) and (yo[idx] < u_lim):
                    sim_recs.append({"sigma": sig_o[idx], "dsigma": dsig_o[idx], "logMstar": mstar_emp[idx],
                                     "logMbh": u_lim, "dlogMbh": 0.0, "dlogMbh_lo": 0.0, "dlogMbh_hi": 0.0,
                                     "is_lim": True, "is_interval": False})
                elif occ_draw[idx]:
                    sim_recs.append({"sigma": sig_o[idx], "dsigma": dsig_o[idx], "logMstar": mstar_emp[idx],
                                     "logMbh": yo[idx], "dlogMbh": dy_emp[idx], "dlogMbh_lo": dy_emp[idx], "dlogMbh_hi": dy_emp[idx],
                                     "is_lim": False, "is_interval": False})
            x1, _, _, _ = fit_pl([dict(r, dsigma=0.0) for r in sim_recs], "zou25", need_se=False)
            x2, _, _, _ = fit_pl(sim_recs, "zou25", need_se=False)
            x3, _, _    = fit_kelly_eiv(sim_recs, "zou25", need_se=False)
            res_nd.append((x1[1], np.exp(x1[2])))
            res_ev.append((x2[1], np.exp(x2[2])))
            res_kl.append((x3[1], np.exp(x3[2])))
        res_nd = np.array(res_nd); res_ev = np.array(res_ev); res_kl = np.array(res_kl)
        eiv_mc[dx_mult] = (float(res_nd[:,0].mean() - b_true), float(res_ev[:,0].mean() - b_true), float(res_kl[:,0].mean() - b_true),
                           float(res_nd[:,1].mean()), float(res_ev[:,1].mean()), float(res_kl[:,1].mean()))
        print(f"  Synthetic EIV MC ({scale_lbl}, true b={b_true:.2f}, eps={e_true:.2f}):")
        print(f"    dx=0 MLE    : b={res_nd[:,0].mean():.3f} (bias={res_nd[:,0].mean()-b_true:+.3f}), eps={res_nd[:,1].mean():.3f}")
        print(f"    Eff-var EIV : b={res_ev[:,0].mean():.3f} (bias={res_ev[:,0].mean()-b_true:+.3f}), eps={res_ev[:,1].mean():.3f}")
        print(f"    Kelly07 EIV : b={res_kl[:,0].mean():.3f} (bias={res_kl[:,0].mean()-b_true:+.3f}), eps={res_kl[:,1].mean():.3f}")

    # --------------------------------------------------------------------------
    # SECTION 7: Analytical Occupation-Fraction Bound & ELT/HARMONI Forecast
    # --------------------------------------------------------------------------
    print("\n[SECTION 7] ANALYTICAL OCCUPATION-FRACTION BOUND & ELT/MICADO+HARMONI FORECAST")
    for fo in [0.90, 0.80, 0.66, 0.50, 0.33]:
        d_worst = math.log((1.0 - fo) + fo * 0.0) - math.log((1.0 - fo) + fo * 1.0)
        assert abs(d_worst - math.log(1.0 - fo)) < 1e-14
        pen = -math.log(1.0 - fo)
        n2 = math.ceil(2.0 / pen)
        n3 = math.ceil(4.5 / pen)
        print(f"  f_occ={fo:.2f}: floor ln(1-f)={d_worst:.4f} -> N_lim(2sig)>={n2:2d}, N_lim(3sig)>={n3:2d}")

    rng_mc = np.random.default_rng(20261227)
    mc_res = {}
    print("  Monte Carlo Power Forecast (depth U=10^4 M_sun, sigma~U[15,45] km/s, f_occ=0.60, eps=0.45, 500 trials):")
    for tm in ["PL", "Plume1e5"]:
        for N_new in [10, 20, 30, 50]:
            a0, b0, eps0, fo, depth = 7.70, 4.20, 0.45, 0.60, 4.0
            dls = np.empty(500)
            for k in range(500):
                sigs = rng_mc.uniform(15.0, 45.0, size=N_new)
                occ = rng_mc.random(N_new) < fo
                mu_pl = a0 + b0 * np.log10(sigs / 160.0)
                mu_pm = np.log10(1e5 + 10.0**mu_pl)
                y_tr = rng_mc.normal(mu_pl if tm == "PL" else mu_pm, eps0)
                is_det = occ & (y_tr >= depth)
                def ll_ev(mv):
                    ld = np.log(fo) - 0.5*np.log(2.0*np.pi*eps0**2) - 0.5*(y_tr[is_det] - mv[is_det])**2/eps0**2
                    ll = np.log((1.0 - fo) + fo * stats.norm.cdf((depth - mv[~is_det])/eps0))
                    return np.sum(ld) + np.sum(ll)
                dls[k] = ll_ev(mu_pm) - ll_ev(mu_pl)
            p2 = float(np.mean(dls <= -2.0)) if tm == "PL" else float(np.mean(dls >= 2.0))
            p3 = float(np.mean(dls <= -4.5)) if tm == "PL" else float(np.mean(dls >= 4.5))
            mc_res[(tm, N_new)] = (float(np.median(dls)), p2, p3)
            print(f"    True={tm:8s}, N_new={N_new:2d}: median dlnL={np.median(dls):+6.2f}, P(>2sig)={100*p2:5.1f}%, P(>3sig)={100*p3:5.1f}%")

    # --------------------------------------------------------------------------
    # SECTION 8: Pacucci+2018 Regime Audit (M_BH <= 10^5 M_sun) & AGN Forward MC
    # --------------------------------------------------------------------------
    print("\n[SECTION 8A] PACUCCI ET AL. (2018) SEC. IV.1 (M_BH <= 10^5 M_sun) REGIME & SENSITIVITY AUDIT")
    # Pacucci et al. (2018, arXiv:1808.09452) Sec. IV.1:
    #   - M_BH >= 10^5 M_sun: high-efficiency regime, likely to reach M_BH-sigma.
    #   - M_BH <= 10^5 M_sun: low-efficiency regime, only ~3% reach the M_BH-sigma cap
    #     (van den Bosch 2016, Eq. 1: log M = 8.32 + 5.35 log(sigma/200)).
    # (1) Per-galaxy log-likelihood decomposition of parametric Steep(b_lo=7) at sig_b=65 km/s
    dln_i_z = suites["NWmax_zou25"]["m3"][65.0]["steep_dlnL_per_gal"]
    dln_i_u = suites["NWmax_unity"]["m3"][65.0]["steep_dlnL_per_gal"]
    gt1e5_names = ["NGC4395", "NGC5206", "IC342", "NGC5102", "NGC404"]
    le1e5_anchors = ["NGC205", "M33", "IC750"]
    sum_gt1e5_z = sum(dln_i_z[n] for n in gt1e5_names)
    sum_gt1e5_u = sum(dln_i_u[n] for n in gt1e5_names)
    print("  Per-galaxy dlnL_i for parametric Steep(b_lo=7 at sig_b=65 km/s) vs Morph M1:")
    print(f"    5 detections > 10^5 M_sun (sig<50): sum dlnL_i = {sum_gt1e5_z:+.2f} (zou25), {sum_gt1e5_u:+.2f} (unity)")
    for n in gt1e5_names:
        print(f"      {n:8s}: dlnL_i = {dln_i_z[n]:+.2f} (zou25), {dln_i_u[n]:+.2f} (unity)")
    print("    Intact sub-10^5 M_sun anchors (both low-sigma anchors NGC205 & M33 FAVOR Steep b_lo=7):")
    for n in le1e5_anchors:
        print(f"      {n:8s}: dlnL_i = {dln_i_z[n]:+.2f} (zou25), {dln_i_u[n]:+.2f} (unity)")

    # (2) Local Volume (D <= 4.5 Mpc, sigma < 50 km/s) & catalog-wide M_BH <= 10^5 M_sun sensitivity census
    lv_all = [r for r in s26_max if r["dist"] <= 4.5 and r["sigma"] < 50.0]
    lv_det_gt1e5 = [r for r in lv_all if (not r["is_lim"]) and r["logMbh"] > 5.0]
    lv_lim_gt1e5 = [r for r in lv_all if r["is_lim"] and r["logMbh"] > 5.0 + 1e-9]
    lv_le1e5     = [r for r in lv_all if r["logMbh"] <= 5.0 + 1e-9]
    cat_le1e5    = [r for r in s26_max if r["logMbh"] <= 5.0 + 1e-9]
    xE_z, _, xS_z, _, _, _, _, _ = suites["NWmax_zou25"]["morph_m1"]
    def pred_vdb16(sig):
        return 8.32 + 5.35 * math.log10(sig / 200.0)
    def pred_m1_zou(r):
        x = math.log10(r["sigma"] / 160.0)
        return (xE_z[0] + xE_z[1]*x) if r["ht"] in ("E", "S0") else (xS_z[0] + xS_z[1]*x)

    lv_sens_msig = [r for r in lv_le1e5 if (not r["is_lim"]) or (r["logMbh"] <= pred_m1_zou(r))]
    lv_lim_above_msig = [r for r in lv_le1e5 if r["is_lim"] and (r["logMbh"] > pred_m1_zou(r))]
    assert len(lv_all) == 12 and len(lv_det_gt1e5) == 5 and len(lv_lim_gt1e5) == 3
    assert len(lv_lim_above_msig) == 2 and len(lv_sens_msig) == 2 and len(cat_le1e5) == 6
    print(f"\n  Local Volume (D<=4.5 Mpc, sig<50) census (N={len(lv_all)} intact galaxies, NW12 max):")
    print(f"    Detections > 10^5 M_sun (Pacucci high-eff regime)   : {len(lv_det_gt1e5)} {[r['name'] for r in lv_det_gt1e5]}")
    print(f"    Upper limits > 10^5 M_sun (above regime threshold)  : {len(lv_lim_gt1e5)} {[r['name'] for r in lv_lim_gt1e5]}")
    print(f"    Upper limits = 10^5 M_sun still > M-sigma (+1.4-3.6): {len(lv_lim_above_msig)} {[r['name'] for r in lv_lim_above_msig]}")
    print(f"    Probing <= 10^5 M_sun down to M-sigma               : {len(lv_sens_msig)} {[r['name'] for r in lv_sens_msig]}")
    print("  All catalog-wide N=140 objects with M_BH (or UL) <= 10^5 M_sun (NW12 max):")
    for r in sorted(cat_le1e5, key=lambda z: z["logMbh"]):
        mv = pred_vdb16(r["sigma"]); mm = pred_m1_zou(r)
        tp = "LIM" if r["is_lim"] else "DET"
        print(f"    {r['name']:8s} (D={r['dist']:5.2f} Mpc, sig={r['sigma']:5.1f}, {tp}): logM={r['logMbh']:.2f} | "
              f"vs vdB16={r['logMbh']-mv:+.2f} dex | vs MorphM1(zou25)={r['logMbh']-mm:+.2f} dex")

    print("  Apples-to-apples binomial tests on the actual M_BH <= 10^5 M_sun population vs Pacucci+18 p0=0.03:")
    sub1e5_pvals = {}
    for k, n, desc in [
        (0, 2, "0/2 LV M-sigma-sensitive <=1e5 (M33, NGC205) vs Morph M1"),
        (1, 2, "1/2 LV M-sigma-sensitive <=1e5 (NGC205 within 1sig of vdB16)"),
        (1, 4, "1/4 LV all <=1e5 (M33, NGC205, NGC300, Fornax; vs vdB16)"),
        (1, 6, "1/6 full N=140 <=1e5 (incl. NGC428, IC750; vs vdB16)"),
        (0, 6, "0/6 full N=140 <=1e5 vs Morph M1"),
    ]:
        p = stats.binomtest(k, n, 0.03, alternative="greater").pvalue
        z = stats.norm.isf(p) if p < 1.0 else -np.inf
        sub1e5_pvals[(k, n)] = (p, z)
        z_str = f"{z:.2f}sig" if np.isfinite(z) else "n/a"
        print(f"    {desc:62s}: p={p:.4f} ({z_str})")

    # Minimum M-sigma-sensitive sub-10^5 sample size to reject p0=0.03 at 3sigma (p<0.00135) with >=80% power
    alpha_3sig = stats.norm.sf(3.0)
    req_n_sub1e5 = {}
    for f_tr in [0.50, 0.30, 0.20]:
        for n_try in range(2, 120):
            # smallest k with P(X >= k | p0=0.03) < alpha_3sig
            k_crit = next(k for k in range(1, n_try + 1) if stats.binomtest(k, n_try, 0.03, alternative="greater").pvalue < alpha_3sig)
            pwr = float(stats.binom.sf(k_crit - 1, n_try, f_tr))
            if pwr >= 0.80:
                req_n_sub1e5[f_tr] = (n_try, k_crit, pwr)
                print(f"  Power forecast for testing p0=0.03 at 3sig (f_true={f_tr:.2f}): need N_sens >= {n_try:2d} (k_crit={k_crit}, power={100*pwr:.1f}%)")
                break

    print("\n[SECTION 8B] BROAD-LINE AGN DOUBLE-TRUNCATION AUDIT (2011-2025, N=85) & MATCHED-ESTIMATOR FORWARD MC")
    xiao_recs, diffs, gh07_masses, Fha_list = [], [], [], []
    c_km, H0 = 299792.458, 70.0
    dL_cm = lambda z: (c_km / H0) * z * (1.0 + 0.775 * z) * 3.08567758e24
    for name, flag, z, sig, dsig, f_gh, fwhm, lha, lmbh_x11 in XIAO11_AGN:
        lm_r13 = 6.57 + 0.47*(lha - 42.0) + 2.06*math.log10(fwhm / 1000.0)
        diffs.append(lm_r13 - lmbh_x11)
        if f_gh is not None:
            gh07_masses.append(math.log10(3.0e6) + 0.45*(lha - 42.0) + 2.06*math.log10(f_gh / 1000.0))
        Fha_list.append((10.0**lha) / (4.0*math.pi*(dL_cm(z)**2)))
        xiao_recs.append({"name": name, "z": z, "sigma": sig, "dsigma": dsig, "logMbh_R13": lm_r13, "is_xiao": True})
    bald_recs = [{"name": n, "z": z, "sigma": s, "dsigma": ds, "logMbh_R13": lm, "is_xiao": False}
                 for n, z, s, ds, lm in BALDASSARE20_AGN]
    sturm_recs = [{"name": n, "z": z, "sigma": s, "dsigma": ds, "logMbh_R13": lm, "is_xiao": False}
                  for n, z, s, ds, lm in STURM25_AGN]
    sdss_agn = xiao_recs + bald_recs
    all_agn  = sdss_agn + sturm_recs
    Fha_min = float(np.percentile(Fha_list, 5))
    print(f"  Homogenization offset (Reines+13 - Xiao+11): median={np.median(diffs):+.3f} dex, std={np.std(diffs):.3f} dex")
    print(f"  Xiao+2011 GH07 selection mass range: [{min(gh07_masses):.2f}, {max(gh07_masses):.2f}], 95th%={np.percentile(gh07_masses,95):.2f} (cut 6.30)")
    print(f"  Xiao+2011 empirical broad Halpha 5th% flux floor: F_min = {Fha_min:.2e} erg s^-1 cm^-2")

    def fit_agn_naive(rows, dy_vir=0.30):
        sig = np.array([r["sigma"] for r in rows])
        dsig = np.array([r["dsigma"] for r in rows])
        x = np.log10(sig / 160.0)
        dx = dsig / (sig * np.log(10.0))
        y = np.array([r["logMbh_R13"] for r in rows])
        def nll(th):
            a, b, le = th; e = np.exp(le)
            v = e**2 + dy_vir**2 + (b*dx)**2
            return -float(np.sum(-0.5*np.log(2.0*np.pi*v) - 0.5*(y - (a + b*x))**2 / v))
        r = optimize.minimize(nll, [6.8, 1.8, np.log(0.3)], method="Nelder-Mead", options={"maxiter": 6000})
        r = optimize.minimize(nll, r.x, method="BFGS")
        se, _, _ = num_hess_se(nll, r.x)
        return r.x[0], se[0], r.x[1], se[1], np.exp(r.x[2]), np.exp(r.x[2])*se[2]

    def fit_agn_mle_fast(x, dx, y, dy_vir=0.30):
        def nll(th):
            a, b, le = th; e2 = np.exp(2.0*le)
            v = e2 + dy_vir**2 + (b*dx)**2
            return float(0.5*np.sum(np.log(v) + (y - (a + b*x))**2 / v))
        sl, ic = np.polyfit(x, y, 1)
        r = optimize.minimize(nll, [ic, sl, np.log(0.25)], method="BFGS")
        return r.x[1], float(np.exp(r.x[2]))

    agn_fits = {}
    for lbl, rows in [("Combined 2011-25 AGN (N=85)", all_agn),
                      ("SDSS Xiao11+Bald20 (N=82)", sdss_agn),
                      ("Xiao11 ONLY (N=71)", xiao_recs)]:
        a, sa, b, sb, e, se = fit_agn_naive(rows)
        agn_fits[lbl] = (a, sa, b, sb, e, se)
        print(f"  {lbl:30s}: a={a:.2f}+-{sa:.2f}, b={b:.2f}+-{sb:.2f}, eps={e:.2f}+-{se:.2f}")

    # Deterministic Forward Monte Carlo Selection Simulation (both OLS and matched-MLE w/ simulated dx noise)
    rng_agn = np.random.default_rng(20261227)
    sig_s = np.array([r["sigma"] for r in sdss_agn])
    dsig_s = np.array([r["dsigma"] for r in sdss_agn])
    z_s   = np.array([r["z"] for r in sdss_agn])
    is_x  = np.array([r["is_xiao"] for r in sdss_agn])
    x_all = np.log10(sig_s / 160.0)
    dx_all = dsig_s / (sig_s * math.log(10.0))
    agn_mc = {}
    print("  Forward MC Selection Simulation (250 trials; true steep PL -> flux floor + GH07 cut + virial/sigma noise):")
    for m_lbl, a_tr, b_tr, e_tr in [
        ("Late-type Zou25 PL", suites["NWmax_zou25"]["morph_m1"][2][0], suites["NWmax_zou25"]["morph_m1"][2][1], np.exp(suites["NWmax_zou25"]["morph_m1"][2][2])),
        ("Late-type Unity PL", suites["NWmax_unity"]["morph_m1"][2][0], suites["NWmax_unity"]["morph_m1"][2][1], np.exp(suites["NWmax_unity"]["morph_m1"][2][2])),
        ("Early-type PL",      suites["NWmax_zou25"]["morph_m1"][0][0], suites["NWmax_zou25"]["morph_m1"][0][1], np.exp(suites["NWmax_zou25"]["morph_m1"][0][2])),
    ]:
        bs_ols, es_ols, bs_mle, es_mle = [], [], [], []
        n_fb = 0
        for _ in range(250):
            y_sim = np.empty(len(sdss_agn))
            x_obs = x_all + rng_agn.normal(0.0, dx_all)
            for k in range(len(sdss_agn)):
                L_min = 4.0*math.pi*(dL_cm(z_s[k])**2) * Fha_min
                mbh_tr = rng_agn.normal(a_tr + b_tr * x_all[k], e_tr, size=4000)
                log_ledd = np.clip(rng_agn.normal(-1.0, 0.45, size=4000), -3.0, 0.3)
                log_lbol = math.log10(1.26e38) + mbh_tr + log_ledd
                log_lha  = 42.0 + (log_lbol - math.log10(2.34e44)) / 0.86
                mbh_obs  = mbh_tr + rng_agn.normal(0.0, 0.30, size=4000)
                y_cap = 6.55 if is_x[k] else 6.20
                ok = (log_lha >= math.log10(L_min)) & (mbh_obs <= y_cap) & (mbh_obs >= 4.5)
                if np.any(ok):
                    y_sim[k] = mbh_obs[ok][0]
                else:
                    n_fb += 1
                    ok2 = mbh_obs <= y_cap
                    y_sim[k] = mbh_obs[ok2][np.argmax(log_lha[ok2])] if np.any(ok2) else y_cap
            sl, ic = np.polyfit(x_all, y_sim, 1)
            rstd = np.std(y_sim - (ic + sl * x_all), ddof=2)
            bs_ols.append(sl); es_ols.append(math.sqrt(max(rstd**2 - 0.30**2, 0.0)))
            bm, em = fit_agn_mle_fast(x_obs, dx_all, y_sim)
            bs_mle.append(bm); es_mle.append(em)
        agn_mc[m_lbl] = (float(np.mean(bs_mle)), float(np.std(bs_mle)), float(np.mean(es_mle)), float(np.std(es_mle)),
                         float(np.mean(bs_ols)), float(np.std(bs_ols)), float(np.mean(es_ols)), float(np.std(es_ols)), n_fb)
        print(f"    {m_lbl:18s} (b={b_tr:.2f}, e={e_tr:.2f}) -> "
              f"MLE(w/dx): b={np.mean(bs_mle):.2f}+-{np.std(bs_mle):.2f}, e={np.mean(es_mle):.2f}+-{np.std(es_mle):.2f} | "
              f"OLS: b={np.mean(bs_ols):.2f}+-{np.std(bs_ols):.2f}, e={np.mean(es_ols):.2f}+-{np.std(es_ols):.2f} (fb={n_fb})")

    # --------------------------------------------------------------------------
    # SECTION 9: AUTOMATED ASSERTIONS OF ALL KEY CLAIMS
    # --------------------------------------------------------------------------
    print("\n[SECTION 9] AUTOMATED ASSERTIONS")
    # 1. G20 audit: 3 duplicates shift parameters by <= 0.05
    for lbl, (r0, d0) in g20_summary.items():
        assert abs(r0[1] - d0[1]) <= 0.05, f"G20 alpha shift too large for {lbl}"
        assert abs(r0[3] - d0[3]) <= 0.06, f"G20 beta shift too large for {lbl}"
        assert abs(r0[5] - d0[5]) <= 0.02, f"G20 eps shift too large for {lbl}"

    # 2. Morphological stratification beats pooled (>5.5sig, dBIC < -20); honest low-sigma break & M2 audit
    st_z = suites["NWmax_zou25"]; st_u = suites["NWmax_unity"]
    st_bz = suites["NWbest_zou25"]; st_bu = suites["NWbest_unity"]
    assert st_z["morph_m1"][6] > 18.0 and st_z["morph_m1"][7] < -22.0
    assert st_z["pooled"][4] > 7.5 and st_z["pooled"][5] > 11.0
    # 2a. Exact low-sigma counts & underdetermined low-sigma break slope at 50 km/s
    assert low_sig_counts[50.0] == (6, 4, 2, 14, 2, 12)
    assert low_sig_counts[65.0] == (7, 5, 2, 14, 2, 12)
    assert low_sig_counts[100.0] == (14, 9, 5, 14, 2, 12)
    for k in suites:
        # 95% profile CI on db_low at 50 km/s is > 6.5 wide across all 4 treatments (underdetermined)
        assert prof_m3_res[(k, 50.0)]["width"] > 6.5
        for ss in [50.0, 65.0, 100.0]:
            assert suites[k]["m2"][ss][2] >= -1e-3
            assert suites[k]["m3"][ss]["dlnL_vs_M1"] >= -1e-3
    # 2b. Complete 4x3 heteroscedasticity audit: 7 non-significant vs 5 significant (p<0.05) cells,
    #     and Early-only never shows low-sigma heteroscedasticity (p > 0.50 everywhere)
    ns_cells = [
        ("NWmax_zou25", 50.0), ("NWmax_zou25", 65.0), ("NWmax_zou25", 100.0),
        ("NWmax_unity", 50.0), ("NWmax_unity", 65.0),
        ("NWbest_zou25", 50.0), ("NWbest_zou25", 65.0),
    ]
    sig_cells = [
        ("NWmax_unity", 100.0),
        ("NWbest_zou25", 100.0),
        ("NWbest_unity", 50.0), ("NWbest_unity", 65.0), ("NWbest_unity", 100.0),
    ]
    for k, ss in ns_cells:
        assert suites[k]["m2"][ss][3] > 0.05, f"Expected ns M2 for {k} @ {ss}"
    for k, ss in sig_cells:
        assert suites[k]["m2"][ss][3] < 0.05, f"Expected signif M2 for {k} @ {ss}"
    for k in suites:
        for ss in [50.0, 65.0, 100.0]:
            assert m2_sep_res[(k, ss)]["E"][2] > 0.50, f"Unexpected Early-only M2 for {k} @ {ss}"

    # 3. Occupation-fraction-censoring degeneracy overturns f_occ=1 plume exclusion (incl. global-opt narrow!)
    d50_u_b, _, u95_u_b = plume_results[("Fiducial 2026 Intact (NW max, broad)", "f=1")]
    d50_z_b, _, u95_z_b = plume_results[("Fiducial 2026 Intact (NW max, broad)", "Zou50%")]
    d50_u_n, _, u95_u_n = plume_results[("Fiducial 2026 Intact (NW max, narrow 0.25)", "f=1")]
    d50_z_n, _, u95_z_n = plume_results[("Fiducial 2026 Intact (NW max, narrow 0.25)", "Zou50%")]
    assert d50_u_b < -4.5 and u95_u_b < 4.7
    assert d50_u_n < -17.0 and u95_u_n < 3.8
    assert abs(d50_z_b) < 1.0 and u95_z_b > 5.4
    assert abs(d50_z_n) < 1.0 and u95_z_n > 5.4
    assert abs(lnB_marg_brd) < 1.0 and abs(lnB_marg_nrw) < 1.0
    assert abs(lp4 - lp1) < 0.5 and abs(lp4n - lp1) < 0.5
    assert abs(asym_check[("zou25", True)][0] - asym_check[("zou25", False)][0]) < 0.06
    assert abs(asym_check[("zou25", True)][1] - asym_check[("zou25", False)][1]) < 0.02
    assert abs(asym_check[("zou25", True)][2] - asym_check[("zou25", False)][2]) < 0.15

    # 4. High-f_occ phase boundary: Cho24 & f<=0.98 do NOT reach 2sig; Burke+25 95%LB DOES (>2.5sig); f_crit > 0.985
    assert high_focc_res["Cho & Woo (2024)"][3] > 0.0
    assert high_focc_res["Const f_occ=0.95"][3] > -1.0
    assert high_focc_res["Burke+2025 95%LB"][3] < -3.0 and high_focc_res["Burke+2025 95%LB"][4] < 4.8
    assert f_crit_brd_2 > 0.99 and f_crit_nrw_2 > 0.985

    # 5. Full 140-object LOO stability: zou25 never excludes 1e5 plume (min > -1.0); unity collapses when M33 dropped
    assert dz_all.min() > -1.0 and du_all.max() > -1.0 and du_all.min() < -6.5
    assert abs(xE_upd[1] - xE0[1]) < 0.05 and abs(xS_upd[1] - xS0[1]) < 0.05

    # 6. EIV attenuation test: Kelly (2007) matches fiducial within 0.10 on real data and cuts 2x dwarf bias >3x
    assert abs(eiv_real["Early (N=88, zou25)"][3] - eiv_real["Early (N=88, zou25)"][2]) < 0.05
    assert abs(eiv_real["Late  (N=52, zou25)"][3] - eiv_real["Late  (N=52, zou25)"][2]) < 0.10
    assert abs(eiv_mc[2.0][2]) < 0.5 * abs(eiv_mc[2.0][0])

    # 7. Steep b_lo=7 parametric break & Pacucci+2018 M_BH<=10^5 M_sun regime non-exclusion audit
    assert st_z["m3"][65.0]["sig_steep_vs_M3"] > 4.0 and st_u["m3"][65.0]["sig_steep_vs_M3"] > 3.5
    assert sum_gt1e5_z < -7.0 and sum_gt1e5_u < -6.0
    assert dln_i_z["NGC205"] > 0.0 and dln_i_u["NGC205"] > 0.0
    assert dln_i_z["M33"] > 0.0 and dln_i_u["M33"] > 0.0
    assert all(p > 0.05 for p, _ in sub1e5_pvals.values())
    assert sub1e5_pvals[(0, 2)][0] == 1.0 and abs(sub1e5_pvals[(1, 2)][0] - 0.0591) < 1e-4

    # 8. ELT/HARMONI MC forecast reaches >=94% / >=95% power at 3sigma by N_new=30
    assert mc_res[("PL", 30)][2] >= 0.94 and mc_res[("Plume1e5", 30)][2] >= 0.95

    # 9. AGN forward MC selection reproduces flattened SDSS slope & scatter within ~1sigma (both MLE and OLS)
    b_obs_sdss = agn_fits["SDSS Xiao11+Bald20 (N=82)"][2]
    e_obs_sdss = agn_fits["SDSS Xiao11+Bald20 (N=82)"][4]
    bm_z, sbm_z, em_z, _, bo_z, sbo_z, eo_z, _, fb_z = agn_mc["Late-type Zou25 PL"]
    bm_u, sbm_u, em_u, _, bo_u, sbo_u, eo_u, _, fb_u = agn_mc["Late-type Unity PL"]
    assert fb_z == 0 and fb_u == 0
    assert abs(bm_z - b_obs_sdss) < 1.2 * math.hypot(sbm_z, 0.28)
    assert abs(bm_u - b_obs_sdss) < 1.0 * math.hypot(sbm_u, 0.28)
    assert abs(em_z - e_obs_sdss) < 0.06 and abs(em_u - e_obs_sdss) < 0.06

    print(f"  ALL ASSERTIONS PASSED in {time.time() - t0:.1f} s.")

if __name__ == "__main__":
    main()
