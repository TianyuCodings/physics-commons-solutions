#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000064 (PC-64, Revision 1):
  Progenitor Systems of Type Ia Supernovae — Multi-Isotope Feasibility Bounds,
  Conditional 6-Channel Progenitor Simplex, and Population-Dependent Mixture Inference.

Requirements satisfied:
  - Python 3 stdlib + numpy + scipy ONLY
  - Zero network calls, zero external file dependencies (100% self-contained)
  - Deterministic RNG seed (20260064), runtime < 15 seconds
  - Explicit provenance classification separating verbatim published yield tables
    (47 models, full published precision) from explicitly flagged assumed/composite
    supplementary models (4 models: Emp_NLTE_halo, B22_R6m7, B22_Z12, Pk22_TwoExpl)
  - Reproduces every numerical result, table, bound, and statistical test in SOLUTION.md
  - Exits 0 if and only if all internal consistency & claim assertions pass.

Data provenance (all primary sources opened directly from arXiv source/PDF):
  - Solar scales (verbatim):
      * Asplund et al. (2009, arXiv:0909.0948, Tables 1 & 3, photospheric)
      * Lodders, Palme & Gail (2009, arXiv:0901.1149, Tables 6 & 10, CI-meteoritic/recommended)
  - Tier 1 — Verbatim published yield tables (47 models, full precision):
      * CCSN (4): Kobayashi et al. (2006, astro-ph/0608688, snimf.tex Table 2 [K06_HN_Z0.02] &
        Salpeter-IMF-integrated sn.tex Table 1 [K06_noHN_Z0.02]); Limongi & Chieffi (2018,
        arXiv:1805.09640, tabyields_R.tex Set R, beta-decayed & Salpeter-IMF-integrated over
        [12, 120] Msun: v=0 [Fe/H]=0 [LC18_v0_Zsun] and 50/50 v=0/150 [Fe/H]=-1 [LC18_mix50_FeH-1]).
      * Near-MCh SN Ia (10): Seitenzahl et al. (2013a, arXiv:1211.3015, syields_full.tex:
        N100, N100_Z0.5, N100_Z0.1, N100_Z0.01, N100H); Fink et al. (2014, arXiv:1308.3257,
        Table 5 ejecta: N5def, N100def, N100Hdef); Leung & Nomoto (2018, arXiv:1710.04254,
        erratum-corrected Tables 7-8, Z=Zsun: 300-1-c3-1 [3e9] & 500-1-c3-1 [5e9]).
      * Sub-MCh SN Ia (33): Leung & Nomoto (2020, arXiv:1901.10007, Table 9/stable_yield2 Z=Zsun:
        110-050-2-S); Shen et al. (2018, arXiv:1706.01898, anc/table.dat C/O=50/50 12+16=1.0,
        exact beta-decay, 16 models M in {0.85,0.9,1.0,1.1} x Z in {0.00,0.005,0.01,0.02});
        Gronow et al. (2021a, arXiv:2102.06719 & 2021b, arXiv:2103.14050, appendix asymptotic
        stable tables He+core det sums, 16 models M08_05..M11_05 x {0.01,0.1,1,3} Zsun).
  - Tier 2 — Explicitly flagged ASSUMED / COMPOSITE supplementary models (4 models,
    EXCLUDED from primary verbatim-only counts & ranges):
      * Emp_NLTE_halo: Empirical [Mn/Fe]=-0.15 (Eitner+2020, arXiv:2003.01721) & [Ni/Fe]=+0.10
        (Eitner+2023, arXiv:2206.10258) applied scale-invariantly, with ASSUMED Fe=0.07 Msun,
        pf_54Cr=0.30, pf_50Ti=0.30, pf_58Fe=0.50, pf_Cr=1.00.
      * B22_R6m7 & B22_Z12: Bravo et al. (2022, arXiv:2209.04020 text: M_Fe=0.75 Msun,
        pf_54Cr=8.4 [R6m7], conservative >=25.0 from Z14 [Z12], pf_50Ti>9, Cr/Fe~2x solar)
        STITCHED with M(55Mn)=1.12e-2 Msun from Bravo, Isern & Piersanti (2024, arXiv:2401.08839
        Table 1, 5e9 Z=0.014 uniform) and ASSUMED pf_58Fe=2.0/3.0, pf_Cr=2.0, pf_Ni=1.5,
        pf_50Ti=9.0/25.0.
      * Pk22_TwoExpl: Pakmor et al. (2022, arXiv:2203.14990, Table 1 pre-decay mass changes:
        decayed Fe=0.4897, Mn=3.61e-3, Cr=9.0e-3 [corrected from 0.0], Ni~58Ni=9.2e-3 Msun)
        with ASSUMED 54Cr=0, 50Ti=0, 58Fe=0 (not tabulated in Table 1).
  - Direct observational & population catalogs (verbatim from opened arXiv sources):
      * Tucker et al. (2020, arXiv:1903.05115, Table 3 & FinalNumbers.tex)
      * Gilfanov & Bogdan (2010, arXiv:1002.3359, Table 1)
      * Neunteufel et al. (2022, arXiv:2112.07469, Sects. 4.1, 6.3, 7, 8, Table 1, Table A.1)
      * Shen (2025, arXiv:2502.04451, Sect. 3)
      * Munday et al. (2025, arXiv:2504.04522)
      * Li et al. (2011, arXiv:1006.4612) & Graur et al. (2017, arXiv:1609.02923, Table 1)
      * Simionescu et al. (2019, arXiv:1806.00932, Table 4)
      * Sanders, Belokurov & Man (2021, arXiv:2106.11324, Tables 3 & 5)
      * de los Reyes et al. (2020, arXiv:2001.01716, Eq. 10)
      * Boos, Townsley & Shen (2024, arXiv:2401.08011, Tables 2-3)
      * Sarin, Grayling & Kelsey (2026, arXiv:2611.41605) & Magee (2026, arXiv:2604.22928, Table 2).
"""
import json
import math
import time
import numpy as np
from scipy.optimize import linprog, minimize
from scipy.stats import beta as beta_dist, chi2, gamma as gamma_dist

T0 = time.perf_counter()

# ================================================================================================
# EXACT SOLAR REFERENCE SCALES (Asplund+2009 photospheric; Lodders, Palme & Gail 2009 Table 6/10)
# ================================================================================================
M_FE = 55.845
SOL_ASP = {
    "50Ti": (10.0**(4.95 - 7.50)) * 0.0518  * (49.94479 / M_FE),
    "54Cr": (10.0**(5.64 - 7.50)) * 0.02365 * (53.93888 / M_FE),
    "Cr":   (10.0**(5.64 - 7.50)) * (51.9961 / M_FE),
    "55Mn": (10.0**(5.43 - 7.50)) * (54.93804 / M_FE),
    "58Fe": 0.00282 * (57.93328 / M_FE),
    "Ni":   (10.0**(6.22 - 7.50)) * (58.6934 / M_FE),
}
SOL_LOD = {
    "50Ti": (2470.0 / 848000.0) * 0.05185  * (49.94479 / M_FE),
    "54Cr": (13100.0 / 848000.0) * 0.023647 * (53.93888 / M_FE),
    "Cr":   (13100.0 / 848000.0) * (51.9961 / M_FE),
    "55Mn": (9220.0 / 848000.0) * (54.93804 / M_FE),
    "58Fe": 0.002819 * (57.93328 / M_FE),
    "Ni":   (49000.0 / 848000.0) * (58.6934 / M_FE),
}

# ================================================================================================
# TIER 1: VERBATIM PUBLISHED YIELD TABLES (47 MODELS, FULL PUBLISHED PRECISION)
# ================================================================================================
VERBATIM_YIELDS = json.loads(r"""
{
  "CCSN": {
    "K06_HN_Z0.02": {
      "Fe": 0.00037102, "54Cr": 7.09e-08, "50Ti": 3.16e-08, "55Mn": 1.54e-06,
      "58Fe": 2.15e-06, "Cr": 5.6839e-06, "Ni": 2.1875e-05
    },
    "K06_noHN_Z0.02": {
      "Fe": 0.09125695297963487, "54Cr": 1.7873035036863535e-05, "50Ti": 7.176524906599789e-06,
      "55Mn": 0.00044342525132091114, "58Fe": 0.0005557941300807475,
      "Cr": 0.0016326458735303923, "Ni": 0.00454829273236153
    },
    "LC18_v0_Zsun": {
      "Fe": 0.08073233382741008, "54Cr": 1.4285402006430833e-05, "50Ti": 5.912060425305749e-06,
      "55Mn": 0.0005625696768104804, "58Fe": 0.00037535558638227494,
      "Cr": 0.0009535069103865381, "Ni": 0.006670422401445075
    },
    "LC18_mix50_FeH-1": {
      "Fe": 0.05447449439188961, "54Cr": 1.744019697387369e-06, "50Ti": 3.5059668248096444e-06,
      "55Mn": 0.00017681167505044938, "58Fe": 4.611428913831484e-05,
      "Cr": 0.0005102965978652265, "Ni": 0.004791439434307642
    }
  },
  "MCh": {
    "S13_N100": {
      "Fe": 0.7402802, "54Cr": 2.61e-07, "50Ti": 2.57e-07, "55Mn": 0.00929,
      "58Fe": 8.02e-05, "Cr": 0.010261261, "Ni": 0.0739876383
    },
    "S13_N100_Z0.5": {
      "Fe": 0.7445785, "54Cr": 1.07e-05, "50Ti": 2.52e-07, "55Mn": 0.0111,
      "58Fe": 7.85e-05, "Cr": 0.0102537, "Ni": 0.0642214328
    },
    "S13_N100_Z0.1": {
      "Fe": 0.7488772, "54Cr": 1.05e-05, "50Ti": 2.47e-07, "55Mn": 0.00873,
      "58Fe": 7.72e-05, "Cr": 0.0103225, "Ni": 0.0564902305
    },
    "S13_N100_Z0.01": {
      "Fe": 0.751077, "54Cr": 1.05e-05, "50Ti": 2.46e-07, "55Mn": 0.00784,
      "58Fe": 7.7e-05, "Cr": 0.0103635, "Ni": 0.0556121301
    },
    "S13_N100H": {
      "Fe": 0.87259, "54Cr": 0.00125, "50Ti": 0.000102, "55Mn": 0.0139,
      "58Fe": 0.00509, "Cr": 0.014705, "Ni": 0.08716961
    },
    "LN18_DDT_3e9_Z1": {
      "Fe": 0.859454, "54Cr": 7.34e-05, "50Ti": 2.66e-06, "55Mn": 0.013,
      "58Fe": 0.000454, "Cr": 0.0099694, "Ni": 0.076846121
    },
    "LN18_DDT_5e9_Z1": {
      "Fe": 0.837, "54Cr": 0.00484, "50Ti": 0.000525, "55Mn": 0.0134,
      "58Fe": 0.0143, "Cr": 0.022162, "Ni": 0.0868652
    },
    "F14_N5def": {
      "Fe": 0.1928001, "54Cr": 4.18e-06, "50Ti": 1.24e-07, "55Mn": 0.00367,
      "58Fe": 3.01e-05, "Cr": 0.00157818, "Ni": 0.0233884221
    },
    "F14_N100def": {
      "Fe": 0.4656786, "54Cr": 1.07e-05, "50Ti": 2.54e-07, "55Mn": 0.0102,
      "58Fe": 7.86e-05, "Cr": 0.0043887, "Ni": 0.0641843235
    },
    "F14_N100Hdef": {
      "Fe": 0.48427, "54Cr": 0.00124, "50Ti": 0.000101, "55Mn": 0.0113,
      "58Fe": 0.00507, "Cr": 0.009632, "Ni": 0.0691333096
    }
  },
  "subMCh": {
    "LN20_110_050_S_Z1": {
      "Fe": 0.7082000483, "54Cr": 6.7e-08, "50Ti": 7.12e-10, "55Mn": 0.000915,
      "58Fe": 4.83e-08, "Cr": 0.003146067, "Ni": 0.04448800154
    },
    "Sh18_M0.85_Z0.00": {
      "Fe": 0.14688164343377242, "54Cr": 2.8639990044000003e-16, "50Ti": 6.696712358999999e-20,
      "55Mn": 8.736470244702e-05, "58Fe": 1.7243310620000002e-14,
      "Cr": 0.007532677612334, "Ni": 2.0372731947110567e-05
    },
    "Sh18_M0.85_Z0.005": {
      "Fe": 0.14157198143358134, "54Cr": 4.55770197282e-09, "50Ti": 8.954325069e-12,
      "55Mn": 0.0013404150583254, "58Fe": 2.83716453844e-07,
      "Cr": 0.00692956108857382, "Ni": 0.0005434669362285401
    },
    "Sh18_M0.85_Z0.01": {
      "Fe": 0.14285402696663418, "54Cr": 1.8073680291499998e-08, "50Ti": 1.4690009362e-10,
      "55Mn": 0.0019591321453642, "58Fe": 7.02216471574e-07,
      "Cr": 0.006601389821242499, "Ni": 0.00110539321586655
    },
    "Sh18_M0.85_Z0.02": {
      "Fe": 0.14980421599421882, "54Cr": 7.3956558142e-08, "50Ti": 1.6526032279e-09,
      "55Mn": 0.0027868323254442, "58Fe": 1.12570224733e-06,
      "Cr": 0.006274903399722, "Ni": 0.0022510712095621398
    },
    "Sh18_M0.9_Z0.00": {
      "Fe": 0.2981993748019731, "54Cr": 2.752315463e-16, "50Ti": 5.388612299e-20,
      "55Mn": 0.00013870838008565, "58Fe": 1.730725797e-14,
      "Cr": 0.011872330991174, "Ni": 2.3827585240892428e-05
    },
    "Sh18_M0.9_Z0.005": {
      "Fe": 0.2906469148155865, "54Cr": 4.1242862746e-09, "50Ti": 6.445518889e-12,
      "55Mn": 0.002070118193637, "58Fe": 1.88529688317e-07,
      "Cr": 0.0112217830062016, "Ni": 0.000701300409747842
    },
    "Sh18_M0.9_Z0.01": {
      "Fe": 0.292136593691855, "54Cr": 1.6388673467999998e-08, "50Ti": 1.0240008378e-10,
      "55Mn": 0.0030967540516608, "58Fe": 3.5998501715e-07,
      "Cr": 0.010796478596678, "Ni": 0.0014761576385869702
    },
    "Sh18_M0.9_Z0.02": {
      "Fe": 0.2970698004416254, "54Cr": 6.6469671575e-08, "50Ti": 1.1844026269e-09,
      "55Mn": 0.004512867291502, "58Fe": 3.05163974754e-07,
      "Cr": 0.010188450741955, "Ni": 0.00312941838983596
    },
    "Sh18_M1.0_Z0.00": {
      "Fe": 0.5841051478008161, "54Cr": 1.7160072009999998e-16, "50Ti": 2.388707567e-20,
      "55Mn": 0.00017198956628459, "58Fe": 1.064952651e-14,
      "Cr": 0.010399335728219999, "Ni": 0.010507671590441715
    },
    "Sh18_M1.0_Z0.005": {
      "Fe": 0.578752679772347, "54Cr": 2.9404397782e-09, "50Ti": 2.746005801e-12,
      "55Mn": 0.0018130306332177999, "58Fe": 1.25253602576e-08,
      "Cr": 0.0099527147349552, "Ni": 0.01223107222668107
    },
    "Sh18_M1.0_Z0.01": {
      "Fe": 0.5743568831797614, "54Cr": 1.1905633793999999e-08, "50Ti": 4.181503594e-11,
      "55Mn": 0.002735316542396, "58Fe": 2.65894015371e-08,
      "Cr": 0.009560270022263999, "Ni": 0.01669799665490935
    },
    "Sh18_M1.0_Z0.02": {
      "Fe": 0.568996623809234, "54Cr": 4.980268908e-08, "50Ti": 5.29781373e-10,
      "55Mn": 0.003970246041098, "58Fe": 6.5648400338e-08,
      "Cr": 0.00895290868826, "Ni": 0.0264495676177976
    },
    "Sh18_M1.1_Z0.00": {
      "Fe": 0.8375765249218996, "54Cr": 1.073603455e-16, "50Ti": 9.394025469999999e-21,
      "55Mn": 0.0001383150753827, "58Fe": 1.480261423e-14,
      "Cr": 0.00757723484344, "Ni": 0.02192318020069823
    },
    "Sh18_M1.1_Z0.005": {
      "Fe": 0.8322223460336387, "54Cr": 1.636537873e-09, "50Ti": 8.66111459e-13,
      "55Mn": 0.001290479100997, "58Fe": 1.7358083984e-09,
      "Cr": 0.007377738968159, "Ni": 0.025533317720256108
    },
    "Sh18_M1.1_Z0.01": {
      "Fe": 0.8244425243120624, "54Cr": 6.905731015000001e-09, "50Ti": 1.4780015089999999e-11,
      "55Mn": 0.001967597101146, "58Fe": 5.284802719e-09,
      "Cr": 0.007075361086209999, "Ni": 0.03357609280197845
    },
    "Sh18_M1.1_Z0.02": {
      "Fe": 0.8104225402003037, "54Cr": 2.999992321e-08, "50Ti": 1.909905895e-10,
      "55Mn": 0.002902199687373, "58Fe": 1.6513290472e-08,
      "Cr": 0.0066977629880600005, "Ni": 0.0505006431983392
    },
    "Gr21_M08_05_001": {
      "Fe": 0.22583135086, "54Cr": 1.9818e-08, "50Ti": 6.706e-10, "55Mn": 0.0026804,
      "58Fe": 3.086e-08, "Cr": 0.008961599818, "Ni": 0.001994389861
    },
    "Gr21_M08_05_01": {
      "Fe": 0.225610579, "54Cr": 2.662e-08, "50Ti": 3.356e-09, "55Mn": 0.0026604,
      "58Fe": 2.59e-07, "Cr": 0.00896779662, "Ni": 0.00197468941
    },
    "Gr21_M08_05_1": {
      "Fe": 0.22810128, "54Cr": 2.566e-07, "50Ti": 5.352e-08, "55Mn": 0.0036117,
      "58Fe": 6.78e-06, "Cr": 0.0085298166, "Ni": 0.003670316
    },
    "Gr21_M08_05_3": {
      "Fe": 0.24004314, "54Cr": 1.26e-06, "50Ti": 6.1e-07, "55Mn": 0.0057976,
      "58Fe": 1.264e-05, "Cr": 0.00805553, "Ni": 0.00833818
    },
    "Gr21_M09_05_001": {
      "Fe": 0.41994119327, "54Cr": 1.6385e-08, "50Ti": 3.492e-10, "55Mn": 0.003512,
      "58Fe": 1.327e-08, "Cr": 0.014790256385, "Ni": 0.009534955675
    },
    "Gr21_M09_05_01": {
      "Fe": 0.4196013653, "54Cr": 1.9355e-08, "50Ti": 1.473e-09, "55Mn": 0.003482,
      "58Fe": 8.53e-08, "Cr": 0.014804529355, "Ni": 0.00942973284
    },
    "Gr21_M09_05_1": {
      "Fe": 0.41794699, "54Cr": 1.404e-07, "50Ti": 2.601e-08, "55Mn": 0.004652,
      "58Fe": 1.89e-06, "Cr": 0.0144875904, "Ni": 0.014640831
    },
    "Gr21_M09_05_3": {
      "Fe": 0.41635176, "54Cr": 8.654e-07, "50Ti": 3.504e-07, "55Mn": 0.007335,
      "58Fe": 4.06e-06, "Cr": 0.0140877654, "Ni": 0.031136562
    },
    "Gr21_M10_03_001": {
      "Fe": 0.63357766933, "54Cr": 1.2823e-08, "50Ti": 1.976e-10, "55Mn": 0.0030874,
      "58Fe": 9.33e-09, "Cr": 0.010205602823, "Ni": 0.021754695062
    },
    "Gr21_M10_03_01": {
      "Fe": 0.6342765565, "54Cr": 1.4942e-08, "50Ti": 8.57e-10, "55Mn": 0.0030573,
      "58Fe": 5.65e-08, "Cr": 0.010212584942, "Ni": 0.021565400428
    },
    "Gr21_M10_03_1": {
      "Fe": 0.62668337, "54Cr": 1.018e-07, "50Ti": 1.522e-08, "55Mn": 0.0042374,
      "58Fe": 1.67e-06, "Cr": 0.0097644418, "Ni": 0.031639186
    },
    "Gr21_M10_03_3": {
      "Fe": 0.60617535, "54Cr": 6.501e-07, "50Ti": 1.894e-07, "55Mn": 0.0069544,
      "58Fe": 3.65e-06, "Cr": 0.0090119201, "Ni": 0.065369392
    },
    "Gr21_M11_05_001": {
      "Fe": 0.886843661419, "54Cr": 5.209e-09, "50Ti": 1.464e-11, "55Mn": 0.002844,
      "58Fe": 1.419e-09, "Cr": 0.010522675209, "Ni": 0.037799018432
    },
    "Gr21_M11_05_01": {
      "Fe": 0.887613512892, "54Cr": 5.91e-09, "50Ti": 9.9e-11, "55Mn": 0.002825,
      "58Fe": 2.892e-09, "Cr": 0.01053903591, "Ni": 0.037356995965
    },
    "Gr21_M11_05_1": {
      "Fe": 0.8755965162, "54Cr": 1.62e-07, "50Ti": 1.4092e-08, "55Mn": 0.003908,
      "58Fe": 5.162e-07, "Cr": 0.010270452, "Ni": 0.049687061
    },
    "Gr21_M11_05_3": {
      "Fe": 0.8307705348, "54Cr": 1.942e-07, "50Ti": 1.55e-08, "55Mn": 0.006372,
      "58Fe": 5.348e-07, "Cr": 0.0096405342, "Ni": 0.09824351
    }
  }
}
""")


def make_pf_model(raw, provenance="verbatim", assumed_fields=()):
    fe = raw["Fe"]
    out = {"Fe": fe, "raw": raw, "provenance": provenance, "assumed_fields": list(assumed_fields)}
    for tag, ref in [("asp", SOL_ASP), ("lod", SOL_LOD)]:
        out[tag] = {
            k: (raw[k] / fe) / ref[k]
            for k in ["54Cr", "50Ti", "55Mn", "58Fe", "Cr", "Ni"]
        }
    return out


# Build Tier 1 (strictly verbatim published) dictionaries
CC_VERB  = {k: make_pf_model(v, "verbatim") for k, v in VERBATIM_YIELDS["CCSN"].items()}
MCH_VERB = {k: make_pf_model(v, "verbatim") for k, v in VERBATIM_YIELDS["MCh"].items()}
SUB_VERB = {k: make_pf_model(v, "verbatim") for k, v in VERBATIM_YIELDS["subMCh"].items()}

assert len(CC_VERB) + len(MCH_VERB) + len(SUB_VERB) == 47

# ================================================================================================
# TIER 2: EXPLICITLY FLAGGED ASSUMED / COMPOSITE SUPPLEMENTARY MODELS (4 MODELS)
# Excluded from ALL primary verbatim-only counts, LP polytopes, and Bayesian mixtures!
# ================================================================================================
CC_SUPP = {
    "Emp_NLTE_halo": {
        "Fe": 0.07,
        "provenance": "assumed_empirical",
        "assumed_fields": ["Fe", "54Cr", "50Ti", "58Fe", "Cr", "scale_invariance_of_55Mn_Ni"],
        "asp": {"54Cr": 0.30, "50Ti": 0.30, "55Mn": 10.0**(-0.15), "58Fe": 0.50, "Cr": 1.00, "Ni": 10.0**(0.10)},
        "lod": {"54Cr": 0.30, "50Ti": 0.30, "55Mn": 10.0**(-0.15), "58Fe": 0.50, "Cr": 1.00, "Ni": 10.0**(0.10)},
    }
}
MCH_SUPP = {
    "B22_R6m7": {
        "Fe": 0.75,
        "provenance": "composite_assumed",
        "assumed_fields": ["55Mn_stitched_from_Bravo2024_5e9", "50Ti_lower_bound_9", "58Fe", "Cr_approx", "Ni", "scale_invariance_of_54Cr"],
        "asp": {"54Cr": 8.40, "50Ti": 9.0, "55Mn": (1.12e-2 / 0.75) / SOL_ASP["55Mn"], "58Fe": 2.0, "Cr": 2.0, "Ni": 1.5},
        "lod": {"54Cr": 8.40, "50Ti": 9.0, "55Mn": (1.12e-2 / 0.75) / SOL_LOD["55Mn"], "58Fe": 2.0, "Cr": 2.0, "Ni": 1.5},
    },
    "B22_Z12": {
        "Fe": 0.75,
        "provenance": "composite_assumed",
        "assumed_fields": ["54Cr_lower_bound_25_from_Z14", "55Mn_stitched_from_Bravo2024", "50Ti", "58Fe", "Cr_approx", "Ni", "scale_invariance_of_54Cr"],
        "asp": {"54Cr": 25.0, "50Ti": 25.0, "55Mn": (1.12e-2 / 0.75) / SOL_ASP["55Mn"], "58Fe": 3.0, "Cr": 2.0, "Ni": 1.5},
        "lod": {"54Cr": 25.0, "50Ti": 25.0, "55Mn": (1.12e-2 / 0.75) / SOL_LOD["55Mn"], "58Fe": 3.0, "Cr": 2.0, "Ni": 1.5},
    },
}
# Pakmor+2022 Table 1 (pre-decay mass changes): decayed Cr = 2.5e-3 - 2.1e-3 (48Cr) + 8.6e-3 (52Fe) = 9.0e-3 Msun
# 54Cr, 50Ti, 58Fe are NOT tabulated in Pakmor+2022 Table 1 and are ASSUMED = 0.0; Ni approximated by 58Ni = 9.2e-3 Msun.
PK_FE = 0.030 - 0.0086 + 0.460 + 0.0083
PK_MN = 3.1e-4 + 3.3e-3
PK_CR = 2.5e-3 - 2.1e-3 + 8.6e-3
PK_NI = 9.2e-3
SUB_SUPP = {
    "Pk22_TwoExpl": make_pf_model(
        {"Fe": PK_FE, "54Cr": 0.0, "50Ti": 0.0, "55Mn": PK_MN, "58Fe": 0.0, "Cr": PK_CR, "Ni": PK_NI},
        provenance="partial_table_assumed_zeros",
        assumed_fields=["54Cr_assumed_0", "50Ti_assumed_0", "58Fe_assumed_0", "Ni_approx_58Ni_only"],
    )
}

CC_ALL  = {**CC_VERB, **CC_SUPP}
MCH_ALL = {**MCH_VERB, **MCH_SUPP}
SUB_ALL = {**SUB_VERB, **SUB_SUPP}

print("=" * 98)
print("PROVENANCE AUDIT SUMMARY: 47 VERBATIM PUBLISHED MODELS vs 4 FLAGGED ASSUMED/COMPOSITE MODELS")
print("=" * 98)
print(f"  Tier 1 (Verbatim published tables): {len(CC_VERB)} CCSN + {len(MCH_VERB)} MCh + {len(SUB_VERB)} sub-MCh = 47 models")
for name, d in {**CC_SUPP, **MCH_SUPP, **SUB_SUPP}.items():
    print(f"  Tier 2 [ASSUMED] {name:15s} ({d['provenance']}): assumed={d['assumed_fields']}")


# ================================================================================================
# PART A: MULTI-ISOTOPE SIMMERING 54Cr-55Mn-Cr-Ni PINCH & TWO-REGIME MCh DENSITY BOUNDS
# ================================================================================================
print("\n" + "=" * 98)
print("PART A: SIMMERING 54Cr-55Mn-(Cr-Ni) PINCH — VERBATIM-ONLY vs ASSUMED & ALL SUB-MCh MASSES")
print("=" * 98)

# A.1 Verbatim benchmark check of Bravo et al. (2022, arXiv:2209.04020) Eq. (3)
X_SL, M_NOR, M_SL = 0.20, 0.75, 0.25
def bravo_eq3(f_ia, pf54):
    return (1.0 - X_SL * (1.0 - M_SL / M_NOR)) / ((1.0 - X_SL) * f_ia * pf54)

b22_max_nor = bravo_eq3(0.50, 8.4)
b22_min_nor = bravo_eq3(0.67, 33.8)
b22_max_tot = (1.0 - X_SL) * b22_max_nor
assert abs(b22_max_nor - 0.2579365) < 1e-4
assert abs(b22_min_nor - 0.0478495) < 1e-4
print("[A.1] Bravo+2022 Eq. (3) benchmark verified:")
print(f"  R6m7 (pf=8.4,  f_Fe,Ia=0.50): X_Ch^nor = {b22_max_nor*100:.2f}%, f_Ch^tot = {b22_max_tot*100:.2f}% (paper: 26%, <=20%)")
print(f"  Z42  (pf=33.8, f_Fe,Ia=0.67): X_Ch^nor = {b22_min_nor*100:.2f}%, f_Ch^tot = {(1-X_SL)*b22_min_nor*100:.2f}% (paper: 5%)")

print("\n[A.1b] CCSN Production Factors (Verbatim Published vs Flagged Empirical/Assumed):")
for ck in ["K06_HN_Z0.02", "K06_noHN_Z0.02", "LC18_v0_Zsun", "LC18_mix50_FeH-1", "Emp_NLTE_halo"]:
    m = CC_ALL[ck]
    tag = "VERBATIM" if m["provenance"] == "verbatim" else "ASSUMED "
    print(f"  [{tag}] {ck:16s}: pf_54Cr(Asp/Lod)={m['asp']['54Cr']:.3f}/{m['lod']['54Cr']:.3f} | "
          f"pf_55Mn={m['asp']['55Mn']:.3f}/{m['lod']['55Mn']:.3f} | pf_Cr={m['asp']['Cr']:.3f}/{m['lod']['Cr']:.3f} | "
          f"pf_Ni={m['asp']['Ni']:.3f}/{m['lod']['Ni']:.3f}")

# A.2 Extended Per-Model Audit across ALL 13 Verbatim Solar/Near-Solar Sub-MCh Models (Request #2)
cc_sol3 = ["K06_HN_Z0.02", "K06_noHN_Z0.02", "LC18_v0_Zsun"]
sub_norm7 = ["Sh18_M1.0_Z0.01", "Sh18_M1.0_Z0.02", "Sh18_M1.1_Z0.01", "Sh18_M1.1_Z0.02",
             "Gr21_M10_03_1", "Gr21_M11_05_1", "LN20_110_050_S_Z1"]
sub_low6  = ["Sh18_M0.85_Z0.01", "Sh18_M0.85_Z0.02", "Sh18_M0.9_Z0.01", "Sh18_M0.9_Z0.02",
             "Gr21_M08_05_1", "Gr21_M09_05_1"]
sub_all13 = sub_low6 + sub_norm7

def check_wmod0_pair(cc, hi, sb, f_ia, delta, include_cr_ni=False):
    """Exact 2-component (w_hi + w_sub = 1, w_mod = 0) LP feasibility check."""
    A = [[f_ia * hi["54Cr"], f_ia * sb["54Cr"]],
         [-f_ia * hi["55Mn"], -f_ia * sb["55Mn"]]]
    b = [(1.0 + delta) - (1.0 - f_ia) * cc["54Cr"],
         -((1.0 - delta) - (1.0 - f_ia) * cc["55Mn"])]
    if include_cr_ni:
        A += [[f_ia * hi["Cr"], f_ia * sb["Cr"]],
              [-f_ia * hi["Ni"], -f_ia * sb["Ni"]]]
        b += [(1.0 + delta) - (1.0 - f_ia) * cc["Cr"],
              -((1.0 - delta) - (1.0 - f_ia) * cc["Ni"])]
    r = linprog([0.0, 0.0], A_ub=A, b_ub=b, A_eq=[[1.0, 1.0]], b_eq=[1.0], bounds=[(0.0, 1.0)] * 2, method="highs")
    return bool(r.success)

print("\n[A.2a] Per-Model Sub-MCh Audit (3 solar-Z Verbatim CCSN x f_Fe,Ia in {0.5,0.6,0.7} = 9 cases; LN18_DDT_5e9_Z1, delta=0.15):")
print(f"  {'Sub-MCh (VERBATIM)':18s} | {'M_Fe':>5s} | {'pfMn(L)':>7s} {'pfCr(L)':>7s} {'pfNi(L)':>7s} | "
      f"{'Lod 2-iso':>9s} {'Lod +CrNi':>9s} | {'Asp 2-iso':>9s} {'Asp +CrNi':>9s}")
per_model_pass = {}
for sk in sub_all13:
    sb = SUB_VERB[sk]
    res = {}
    for sc in ["lod", "asp"]:
        for inc in [False, True]:
            cnt = sum(
                check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB["LN18_DDT_5e9_Z1"][sc], sb[sc], f_ia, 0.15, inc)
                for ck in cc_sol3 for f_ia in [0.50, 0.60, 0.70]
            )
            res[(sc, inc)] = cnt
    per_model_pass[sk] = res
    print(f"  {sk:18s} | {sb['Fe']:5.3f} | {sb['lod']['55Mn']:7.3f} {sb['lod']['Cr']:7.3f} {sb['lod']['Ni']:7.3f} | "
          f"{res[('lod',False)]:5d}/9   {res[('lod',True)]:5d}/9   | {res[('asp',False)]:5d}/9   {res[('asp',True)]:5d}/9")

# Assert Reviewer Request #2 exact counts!
assert per_model_pass["Sh18_M0.9_Z0.02"][("lod", False)] == 9
assert per_model_pass["Gr21_M09_05_1"][("lod", False)] == 5
assert per_model_pass["Sh18_M0.9_Z0.02"][("lod", True)] == 0
assert per_model_pass["Gr21_M09_05_1"][("lod", True)] == 0
for sk in sub_norm7:
    assert per_model_pass[sk][("lod", False)] == 0

print("\n[A.2b] Aggregate Verbatim-Only Infeasibility Counts (3 solar-Z CC x 3 f_Fe,Ia x sub-MCh):")
agg_infeas = {}
for grp_lbl, s_list in [("Normal-Lum (7 M>=1.0)", sub_norm7), ("Low-Mass (6 M<=0.9)", sub_low6), ("ALL 13 Verbatim sub-MCh", sub_all13)]:
    print(f"  --- {grp_lbl} ---")
    for hk in ["LN18_DDT_5e9_Z1", "S13_N100H"]:
        for sc in ["lod", "asp"]:
            for delta in [0.15, 0.25]:
                n_tot = len(cc_sol3) * len(s_list) * 3
                f2 = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB[hk][sc], SUB_VERB[sk][sc], f_ia, delta, False)
                         for ck in cc_sol3 for sk in s_list for f_ia in [0.50, 0.60, 0.70])
                f4 = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB[hk][sc], SUB_VERB[sk][sc], f_ia, delta, True)
                         for ck in cc_sol3 for sk in s_list for f_ia in [0.50, 0.60, 0.70])
                agg_infeas[(grp_lbl, hk, sc, delta)] = (f2, f4, n_tot)
                print(f"    {hk:15s} {sc.upper()} d={delta:.2f}: 2-iso(54Cr,55Mn) fail={f2:3d}/{n_tot} ({100*f2/n_tot:5.1f}%) | "
                      f"4-sp(+Cr,Ni) fail={f4:3d}/{n_tot} ({100*f4/n_tot:5.1f}%)")

assert agg_infeas[("Normal-Lum (7 M>=1.0)", "LN18_DDT_5e9_Z1", "lod", 0.15)][0] == 63
assert agg_infeas[("Low-Mass (6 M<=0.9)", "LN18_DDT_5e9_Z1", "lod", 0.15)][1] == 54
assert agg_infeas[("ALL 13 Verbatim sub-MCh", "LN18_DDT_5e9_Z1", "lod", 0.15)][1] == 117
assert agg_infeas[("ALL 13 Verbatim sub-MCh", "LN18_DDT_5e9_Z1", "asp", 0.15)][1] == 112

# A.2c Multi-Mass Sub-MCh Convex-Hull LP with w_mod = 0 (allowing arbitrary mixtures of ALL 13 sub-MCh models!)
print("\n[A.2c] Multi-Mass Sub-MCh Convex-Hull LP (w_mod=0, ANY mixture of all 13 verbatim sub-MCh models):")
hull_res = {}
for hk in ["LN18_DDT_5e9_Z1", "S13_N100H"]:
    for sc in ["lod", "asp"]:
        for delta in [0.15, 0.25]:
            p_2, p_cr, p_ni, p_crni = 0, 0, 0, 0
            mods = [MCH_VERB[hk]] + [SUB_VERB[sk] for sk in sub_all13]
            nm = len(mods)
            for ck in cc_sol3:
                cc = CC_VERB[ck][sc]
                for f_ia in [0.50, 0.60, 0.70]:
                    A2 = [[f_ia * m[sc]["54Cr"] for m in mods],
                          [-f_ia * m[sc]["55Mn"] for m in mods],
                          [f_ia * m[sc]["55Mn"] for m in mods],
                          [f_ia * m[sc]["50Ti"] for m in mods],
                          [f_ia * m[sc]["58Fe"] for m in mods]]
                    b2 = [(1+delta)-(1-f_ia)*cc["54Cr"], -((1-delta)-(1-f_ia)*cc["55Mn"]),
                          (1+delta)-(1-f_ia)*cc["55Mn"], 1.30-(1-f_ia)*cc["50Ti"], 1.30-(1-f_ia)*cc["58Fe"]]
                    Acr = A2 + [[f_ia * m[sc]["Cr"] for m in mods]]
                    bcr = b2 + [(1+delta)-(1-f_ia)*cc["Cr"]]
                    Ani = A2 + [[-f_ia * m[sc]["Ni"] for m in mods]]
                    bni = b2 + [-((1-delta)-(1-f_ia)*cc["Ni"])]
                    Acn = Acr + [[-f_ia * m[sc]["Ni"] for m in mods], [f_ia * m[sc]["Ni"] for m in mods]]
                    bcn = bcr + [-((1-delta)-(1-f_ia)*cc["Ni"]), (1+delta)-(1-f_ia)*cc["Ni"]]
                    if linprog([0]*nm, A_ub=A2, b_ub=b2, A_eq=[[1]*nm], b_eq=[1], bounds=[(0,1)]*nm, method="highs").success: p_2 += 1
                    if linprog([0]*nm, A_ub=Acr, b_ub=bcr, A_eq=[[1]*nm], b_eq=[1], bounds=[(0,1)]*nm, method="highs").success: p_cr += 1
                    if linprog([0]*nm, A_ub=Ani, b_ub=bni, A_eq=[[1]*nm], b_eq=[1], bounds=[(0,1)]*nm, method="highs").success: p_ni += 1
                    if linprog([0]*nm, A_ub=Acn, b_ub=bcn, A_eq=[[1]*nm], b_eq=[1], bounds=[(0,1)]*nm, method="highs").success: p_crni += 1
            hull_res[(hk, sc, delta)] = (p_2, p_cr, p_ni, p_crni)
            print(f"  {hk:15s} {sc.upper()} d={delta:.2f}: 2-iso={p_2}/9 | +Cr<=1+d={p_cr}/9 | +Ni>=1-d={p_ni}/9 | +Cr+Ni={p_crni}/9")

assert hull_res[("LN18_DDT_5e9_Z1", "lod", 0.15)] == (9, 0, 3, 0)
assert hull_res[("LN18_DDT_5e9_Z1", "asp", 0.15)] == (9, 3, 9, 3)

# A.2d Request #3 Before/After Grid Comparison (Exact Previous 240-case Grid w/ Assumed vs Verbatim-Only)
print("\n[A.2d] Request #3 Before/After Infeasibility Grid (Previous 240-case w/ Assumed vs Verbatim-Only):")
prev_cc5   = ["K06_HN_Z0.02", "K06_noHN_Z0.02", "LC18_v0_Zsun", "LC18_mix50_FeH-1", "Emp_NLTE_halo"]
prev_sub4  = ["Sh18_M1.0_Z0.01", "LN20_110_050_S_Z1", "Gr21_M10_03_1", "Pk22_TwoExpl"]
prev_hi4   = ["B22_R6m7", "B22_Z12", "LN18_DDT_5e9_Z1", "S13_N100H"]
verb_sub3  = ["Sh18_M1.0_Z0.01", "LN20_110_050_S_Z1", "Gr21_M10_03_1"]
verb_hi2   = ["LN18_DDT_5e9_Z1", "S13_N100H"]
for sc in ["lod", "asp"]:
    for delta in [0.15, 0.25]:
        # Exact previous 240-case grid (5 CC x 4 sub x 4 hi x 3 f_Fe,Ia; includes Emp_NLTE_halo, B22, Pk22)
        f_prev_all = sum(not check_wmod0_pair(CC_ALL[ck][sc], MCH_ALL[hk][sc], SUB_ALL[sk][sc], f_ia, delta, False)
                         for ck in prev_cc5 for sk in prev_sub4 for hk in prev_hi4 for f_ia in [0.50, 0.60, 0.70])
        f_prev_12  = sum(not check_wmod0_pair(CC_ALL[ck][sc], MCH_ALL[hk][sc], SUB_ALL[sk][sc], f_ia, delta, False)
                         for ck in prev_cc5 for sk in prev_sub4 for hk in prev_hi4[:3] for f_ia in [0.50, 0.60, 0.70])
        # Strict verbatim-only dropping Emp_NLTE_halo, B22_R6m7, B22_Z12, Pk22_TwoExpl (4 verbatim CC x 3 verbatim sub x 2 verbatim hi x 3 f_Fe,Ia = 72)
        f_v3_all = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB[hk][sc], SUB_VERB[sk][sc], f_ia, delta, False)
                       for ck in CC_VERB for sk in verb_sub3 for hk in verb_hi2 for f_ia in [0.50, 0.60, 0.70])
        f_v3_ln  = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB["LN18_DDT_5e9_Z1"][sc], SUB_VERB[sk][sc], f_ia, delta, False)
                       for ck in CC_VERB for sk in verb_sub3 for f_ia in [0.50, 0.60, 0.70])
        # Strict verbatim-only on ALL 13 sub-MCh models (3 solar-Z CC x 13 sub x 2 verbatim hi x 3 f_Fe,Ia = 234)
        f_v13_2i = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB[hk][sc], SUB_VERB[sk][sc], f_ia, delta, False)
                       for ck in cc_sol3 for sk in sub_all13 for hk in verb_hi2 for f_ia in [0.50, 0.60, 0.70])
        f_v13_4s = sum(not check_wmod0_pair(CC_VERB[ck][sc], MCH_VERB[hk][sc], SUB_VERB[sk][sc], f_ia, delta, True)
                       for ck in cc_sol3 for sk in sub_all13 for hk in verb_hi2 for f_ia in [0.50, 0.60, 0.70])
        print(f"  {sc.upper()} d={delta:.2f} | Prev(w/Assumed): {f_prev_all:3d}/240 ({100*f_prev_all/240:5.1f}%), 1D/2D={f_prev_12:3d}/180 | "
              f"Verb(same sub): {f_v3_all:2d}/72 ({100*f_v3_all/72:5.1f}%), LN18={f_v3_ln:2d}/36 | "
              f"Verb(all 13 sub) 2-iso={f_v13_2i:3d}/234 ({100*f_v13_2i/234:5.1f}%) / 4-sp={f_v13_4s:3d}/234 ({100*f_v13_4s/234:5.1f}%)")
        if sc == "lod" and delta == 0.15:
            assert f_prev_all == 232 and f_prev_12 == 180 and f_v3_ln == 36 and f_v13_2i == 140 and f_v13_4s == 233
        if sc == "asp" and delta == 0.15:
            assert f_prev_all == 170 and f_prev_12 == 147 and f_v13_2i == 91 and f_v13_4s == 214

# A.3 Two-Sided Multi-Isotope LP Polytope (f_Fe,Ia=0.60): STRICT VERBATIM ONLY vs SUPPLEMENTARY ASSUMED
print("\n[A.3] Exact Two-Sided LP Polytope (f_Fe,Ia=0.60; 54Cr,55Mn in [0.85,1.15]; 50Ti,58Fe<=1.30):")
print(f"  {'Tag':8s} {'Scale':5s} {'CCSN':14s} {'Sub-MCh':17s} {'High-rho':15s} | {'w_hi':>13s} | {'w_mod':>13s} | {'w_MCh':>13s} | {'f_MCh(EqA2)':>13s} | {'P_Ni@min_w':>10s}")
f_ia = 0.60
lp_a3_verb = {}
lp_a3_supp = {}

def solve_a3_row(cc_m, sb_m, hi_m, md_m, sc):
    cc, sb, hi, md = cc_m[sc], sb_m[sc], hi_m[sc], md_m[sc]
    A_ub = [
        [f_ia * hi["54Cr"],  f_ia * md["54Cr"],  f_ia * sb["54Cr"]],
        [-f_ia * hi["54Cr"], -f_ia * md["54Cr"], -f_ia * sb["54Cr"]],
        [f_ia * hi["55Mn"],  f_ia * md["55Mn"],  f_ia * sb["55Mn"]],
        [-f_ia * hi["55Mn"], -f_ia * md["55Mn"], -f_ia * sb["55Mn"]],
        [f_ia * hi["50Ti"],  f_ia * md["50Ti"],  f_ia * sb["50Ti"]],
        [f_ia * hi["58Fe"],  f_ia * md["58Fe"],  f_ia * sb["58Fe"]],
    ]
    b_ub = [
        1.15 - (1.0 - f_ia) * cc["54Cr"], -(0.85 - (1.0 - f_ia) * cc["54Cr"]),
        1.15 - (1.0 - f_ia) * cc["55Mn"], -(0.85 - (1.0 - f_ia) * cc["55Mn"]),
        1.30 - (1.0 - f_ia) * cc["50Ti"], 1.30 - (1.0 - f_ia) * cc["58Fe"],
    ]
    def mm(c, A=A_ub, b=b_ub):
        r1 = linprog(c, A_ub=A, b_ub=b, A_eq=[[1, 1, 1]], b_eq=[1], bounds=[(0, 1)] * 3, method="highs")
        r2 = linprog([-x for x in c], A_ub=A, b_ub=b, A_eq=[[1, 1, 1]], b_eq=[1], bounds=[(0, 1)] * 3, method="highs")
        return (r1.x, r2.x) if (r1.success and r2.success) else None

    rh, rm, rt = mm([1, 0, 0]), mm([0, 1, 0]), mm([1, 1, 0])
    rm_ec = mm([0, 1, 0], [A_ub[0], A_ub[2], A_ub[3], A_ub[4], A_ub[5]],
                          [b_ub[0], b_ub[2], b_ub[3], b_ub[4], b_ub[5]])
    if rh is None:
        return None
    def w2f(x):
        n1, n2, n3 = x[0] / hi_m["Fe"], x[1] / md_m["Fe"], x[2] / sb_m["Fe"]
        return (n1 + n2) / (n1 + n2 + n3)
    # Check Solar Ni/Fe at the minimum-w_MCh vertex rt[0]:
    x0 = rt[0]
    p_ni_minw = (1.0 - f_ia) * cc["Ni"] + f_ia * (x0[0] * hi["Ni"] + x0[1] * md["Ni"] + x0[2] * sb["Ni"])
    return {
        "w_hi": (float(rh[0][0]), float(rh[1][0])),
        "w_mod": (float(rm[0][1]), float(rm[1][1])),
        "w_mod_ec": (float(rm_ec[0][1]), float(rm_ec[1][1])),
        "w_mch": (float(rt[0][0] + rt[0][1]), float(rt[1][0] + rt[1][1])),
        "f_mch": (float(w2f(rt[0])), float(w2f(rt[1]))),
        "p_ni_minw": float(p_ni_minw),
    }

md_m = MCH_VERB["S13_N100"]
# Print representative strict verbatim rows + supplementary assumed rows
for sc in ["lod", "asp"]:
    for ck in ["K06_HN_Z0.02", "K06_noHN_Z0.02", "LC18_v0_Zsun", "Emp_NLTE_halo"]:
        cc_m = CC_ALL[ck]
        for sk in ["Sh18_M1.0_Z0.02", "Gr21_M10_03_1", "Sh18_M1.0_Z0.01", "LN20_110_050_S_Z1"]:
            sb_m = SUB_VERB[sk]
            for hk in ["LN18_DDT_5e9_Z1", "S13_N100H", "B22_R6m7"]:
                hi_m = MCH_ALL[hk]
                is_verb = (cc_m["provenance"] == "verbatim" and hi_m["provenance"] == "verbatim")
                out = solve_a3_row(cc_m, sb_m, hi_m, md_m, sc)
                if out is None:
                    continue
                if is_verb:
                    lp_a3_verb[(sc, ck, sk, hk)] = out
                else:
                    lp_a3_supp[(sc, ck, sk, hk)] = out
                # Print clean subset (solar-Z Sh18/Gr21 + LN20 + previous Sh18_Z0.01 benchmark)
                if sk in ("Sh18_M1.0_Z0.02", "Gr21_M10_03_1", "Sh18_M1.0_Z0.01") and (
                    (is_verb and hk in ("LN18_DDT_5e9_Z1", "S13_N100H") and ck in ("K06_HN_Z0.02", "LC18_v0_Zsun"))
                    or (ck == "Emp_NLTE_halo" and sk in ("Gr21_M10_03_1", "Sh18_M1.0_Z0.01") and hk in ("B22_R6m7", "LN18_DDT_5e9_Z1"))
                ):
                    tag = "VERBATIM" if is_verb else "ASSUMED "
                    print(f"  {tag:8s} {sc:5s} {ck:14s} {sk:17s} {hk:15s} | [{out['w_hi'][0]:.3f},{out['w_hi'][1]:.3f}] | "
                          f"[{out['w_mod'][0]:.3f},{out['w_mod'][1]:.3f}] | [{out['w_mch'][0]:.3f},{out['w_mch'][1]:.3f}] | "
                          f"[{out['f_mch'][0]:.3f},{out['f_mch'][1]:.3f}] | {out['p_ni_minw']:8.3f}")

# Summarize Request #3 exact shift: Verbatim-only vs With Assumed (2D high-rho LN18_5e9 vs B22_R6m7 & Emp_NLTE_halo)
lod_verb_wmod = [v["w_mod"][0] for (sc, ck, sk, hk), v in lp_a3_verb.items() if sc == "lod" and hk == "LN18_DDT_5e9_Z1"]
lod_verb_prevsub_wmod = [v["w_mod"][0] for (sc, ck, sk, hk), v in lp_a3_verb.items()
                         if sc == "lod" and hk == "LN18_DDT_5e9_Z1" and sk != "Sh18_M1.0_Z0.02"]
lod_supp_wmod = [v["w_mod"][0] for (sc, ck, sk, hk), v in {**lp_a3_verb, **lp_a3_supp}.items() if sc == "lod" and hk in ("LN18_DDT_5e9_Z1", "B22_R6m7")]
asp_verb_wmod = [v["w_mod"][0] for (sc, ck, sk, hk), v in lp_a3_verb.items() if sc == "asp" and hk == "LN18_DDT_5e9_Z1"]
lod_s13h_wmod = [v["w_mod"][0] for (sc, ck, sk, hk), v in lp_a3_verb.items() if sc == "lod" and hk == "S13_N100H"]
wmod_emp_gr21_b22 = lp_a3_supp[("lod", "Emp_NLTE_halo", "Gr21_M10_03_1", "B22_R6m7")]["w_mod"][0]
print("\n[A.3b] Request #3 Shift Summary (f_Fe,Ia=0.60, normal-lum sub-MCh):")
print(f"  Lodders09 VERBATIM-ONLY (LN18_5e9, incl Sh18_1.0_Z0.02):      w_mod_min in [{min(lod_verb_wmod):.3f}, {max(lod_verb_wmod):.3f}]")
print(f"  Lodders09 VERBATIM-ONLY (LN18_5e9, prev sub-MCh set):         w_mod_min in [{min(lod_verb_prevsub_wmod):.3f}, {max(lod_verb_prevsub_wmod):.3f}]")
print(f"  Lodders09 WITH ASSUMED  (Emp_NLTE_halo+Gr21+B22_R6m7):        w_mod_min =  {wmod_emp_gr21_b22:.3f} (previous 0.29 floor)")
print(f"  Lodders09 WITH ASSUMED  (incl Emp_NLTE_halo+Sh18_Z0.02+B22):  w_mod_min in [{min(lod_supp_wmod):.3f}, {max(lod_supp_wmod):.3f}]")
print(f"  Lodders09 VERBATIM-ONLY (3D S13_N100H):                       w_mod_min in [{min(lod_s13h_wmod):.3f}, {max(lod_s13h_wmod):.3f}]")
print(f"  Asplund09 VERBATIM-ONLY (LN18_5e9):                           w_mod_min in [{min(asp_verb_wmod):.3f}, {max(asp_verb_wmod):.3f}]")
assert abs(min(lod_verb_wmod) - 0.477) < 0.002
assert abs(min(lod_verb_prevsub_wmod) - 0.493) < 0.002
assert abs(wmod_emp_gr21_b22 - 0.289) < 0.002
assert abs(min(lod_supp_wmod) - 0.269) < 0.002
# Verify ECSN invariance across ALL verbatim rows:
for k, v in lp_a3_verb.items():
    assert abs(v["w_mod"][0] - v["w_mod_ec"][0]) < 1e-6

# A.3c Part A vs Part B Reconciliation Check: 5-Species LP adding Solar Ni/Fe in [0.80, 1.20] (matching Part B.2!)
print("\n[A.3c] Part A vs Part B Reconciliation: 5-Species LP (+Solar Ni/Fe in [0.80, 1.20], f_Fe,Ia=0.60):")
def solve_a3_with_ni(cc_m, sb_m, hi_m, md_m, sc, tol_ni=0.20):
    cc, sb, hi, md = cc_m[sc], sb_m[sc], hi_m[sc], md_m[sc]
    A_ub = [
        [f_ia * hi["54Cr"],  f_ia * md["54Cr"],  f_ia * sb["54Cr"]],
        [-f_ia * hi["54Cr"], -f_ia * md["54Cr"], -f_ia * sb["54Cr"]],
        [f_ia * hi["55Mn"],  f_ia * md["55Mn"],  f_ia * sb["55Mn"]],
        [-f_ia * hi["55Mn"], -f_ia * md["55Mn"], -f_ia * sb["55Mn"]],
        [f_ia * hi["50Ti"],  f_ia * md["50Ti"],  f_ia * sb["50Ti"]],
        [f_ia * hi["58Fe"],  f_ia * md["58Fe"],  f_ia * sb["58Fe"]],
        [f_ia * hi["Ni"],    f_ia * md["Ni"],    f_ia * sb["Ni"]],
        [-f_ia * hi["Ni"],   -f_ia * md["Ni"],   -f_ia * sb["Ni"]],
    ]
    b_ub = [
        1.15 - (1.0 - f_ia) * cc["54Cr"], -(0.85 - (1.0 - f_ia) * cc["54Cr"]),
        1.15 - (1.0 - f_ia) * cc["55Mn"], -(0.85 - (1.0 - f_ia) * cc["55Mn"]),
        1.30 - (1.0 - f_ia) * cc["50Ti"], 1.30 - (1.0 - f_ia) * cc["58Fe"],
        (1.0 + tol_ni) - (1.0 - f_ia) * cc["Ni"], -((1.0 - tol_ni) - (1.0 - f_ia) * cc["Ni"]),
    ]
    r1 = linprog([1, 1, 0], A_ub=A_ub, b_ub=b_ub, A_eq=[[1, 1, 1]], b_eq=[1], bounds=[(0, 1)] * 3, method="highs")
    r2 = linprog([-1, -1, 0], A_ub=A_ub, b_ub=b_ub, A_eq=[[1, 1, 1]], b_eq=[1], bounds=[(0, 1)] * 3, method="highs")
    if not (r1.success and r2.success):
        return None
    def w2f(x):
        n1, n2, n3 = x[0] / hi_m["Fe"], x[1] / md_m["Fe"], x[2] / sb_m["Fe"]
        return (n1 + n2) / (n1 + n2 + n3)
    return (float(r1.x[0] + r1.x[1]), float(r2.x[0] + r2.x[1])), (float(w2f(r1.x)), float(w2f(r2.x)))

lod_5sp_feas = 0
asp_5sp_feas = 0
asp_5sp_f = []
for sc in ["lod", "asp"]:
    for ck in ["K06_HN_Z0.02", "LC18_v0_Zsun"]:
        for sk in ["Sh18_M1.0_Z0.02", "Gr21_M10_03_1", "Sh18_M1.0_Z0.01"]:
            for hk in ["LN18_DDT_5e9_Z1", "S13_N100H"]:
                res5 = solve_a3_with_ni(CC_VERB[ck], SUB_VERB[sk], MCH_VERB[hk], md_m, sc, 0.20)
                if sc == "lod" and res5 is not None:
                    lod_5sp_feas += 1
                if sc == "asp" and res5 is not None:
                    asp_5sp_feas += 1
                    asp_5sp_f.extend(res5[1])
                if hk == "LN18_DDT_5e9_Z1" and sk in ("Sh18_M1.0_Z0.02", "Gr21_M10_03_1"):
                    s_out = "INFEASIBLE (Ni/Fe > 1.20)" if res5 is None else f"w_MCh=[{res5[0][0]:.3f},{res5[0][1]:.3f}], f_MCh=[{res5[1][0]:.3f},{res5[1][1]:.3f}]"
                    print(f"  {sc.upper()} {ck:13s} {sk:15s} {hk}: {s_out}")
assert lod_5sp_feas == 0, "Expected 0 feasible Lodders09 verbatim 5-species rows at Ni/Fe<=1.20!"
assert asp_5sp_feas == 10, f"Unexpected asp_5sp_feas={asp_5sp_feas}"
print(f"  ==> 5-species (+Ni/Fe<=1.20) feasible rows (of 12 tested): Lodders09={lod_5sp_feas}/12, Asplund09={asp_5sp_feas}/12")
print(f"      (Explains Part A vs Part B: Lodders09 w_MCh>=0.91-0.94 requires Ni/Fe=1.21-1.34; Asplund09 aligns with f_MCh in [{min(asp_5sp_f):.3f}, {max(asp_5sp_f):.3f}]).")

# A.4 Bravo, Isern & Piersanti (2024, arXiv:2401.08839 Table 1) 22Ne Chemical Segregation
print("\n[A.4] Bravo, Isern & Piersanti (2024, arXiv:2401.08839 Table 1) 22Ne Segregation (Z=0.035):")
mn_drop_mch = (1.580e-2 / 0.601) / (0.407e-2 / 0.625)
mn_drop_sub = (0.597e-2 / 0.652) / (0.238e-2 / 0.635)
assert abs(mn_drop_mch - 4.04) < 0.02 and abs(mn_drop_sub - 2.44) < 0.02
print(f"  Full 22Ne distillation reduces M(55Mn)/M(56Ni) by {mn_drop_mch:.2f}x (MCh 5e9) and {mn_drop_sub:.2f}x (sub-MCh 1.06 Msun).")


# ================================================================================================
# PART B: CONDITIONAL 6-CHANNEL PROGENITOR SIMPLEX & UNIFIED f_MCh FRAMEWORK
# ================================================================================================
print("\n" + "=" * 98)
print("PART B: CONDITIONAL 6-CHANNEL SIMPLEX, COMPLETENESS PARAMETERIZATION & VERBATIM BAYESIAN POSTERIORS")
print("=" * 98)

# B.0 Direct Observational Bounds (including explicit C_det sweep for Neunteufel+2022)
p_H_95    = 1.0 - 0.05**(1.0 / 103.0)
p_H_3sig  = 1.0 - 0.0027**(1.0 / 103.0)
p_He_95   = 1.0 - 0.05**(1.0 / 88.0)
p_He_3sig = 1.0 - 0.0027**(1.0 / 88.0)
f_d6he_95_r50 = 0.5 * chi2.ppf(0.95, 4) / 40.0
f_d6he_95_r28 = 0.5 * chi2.ppf(0.95, 4) / (40.0 * 2.8 / 5.0)
f_d6co_95_r50 = 0.5 * chi2.ppf(0.95, 8) / 1500.0
f_d6co_95_r28 = 0.5 * chi2.ppf(0.95, 8) / (1500.0 * 2.8 / 5.0)
f_d6_tot_r50 = f_d6he_95_r50 + f_d6co_95_r50
f_d6_tot_r28 = f_d6he_95_r28 + f_d6co_95_r28
gb10_obs = [1.5e36, 4.7e37, 6.3e37, 8.3e37, 1.5e38, 3.8e38]
gb10_prd = [7.1e37, 2.7e39, 2.3e39, 5.5e39, 7.6e39, 1.4e40]
gb10_comb = sum(gb10_obs) / sum(gb10_prd)
munday_floor = 4.4e-5 / 2.8e-3

assert abs(p_H_95 - 0.02867) < 1e-4 and abs(p_H_3sig - 0.05575) < 1e-4
assert abs(gb10_comb - 0.0225) < 5e-4
print("[B.0] Direct Observational Bounds & Neunteufel+2022 Completeness Parameterization:")
print(f"  Tucker+2020 (k=0/103 H, k=0/88 He):   f_SD,H < {p_H_95*100:.2f}% (95%) / {p_H_3sig*100:.2f}% (3sig); "
      f"f_SD,He(non-Iax, tentative) < {p_He_95*100:.2f}% / {p_He_3sig*100:.2f}%")
print(f"  Shen (2025) Gaia D^6 (k_He=1,CO=3):   f_DD,sub,surv < {f_d6_tot_r50*100:.2f}% (R=5e-3) / {f_d6_tot_r28*100:.2f}% (R=2.8e-3)")
print(f"  Gilfanov & Bogdan (2010) 6 ETGs:      L_X,obs/L_X,pred = {gb10_comb*100:.2f}% (range 1.51%-2.74%)")
print(f"  Munday+2025 (49 pc DWD):              f_DD,sub,2star >= {munday_floor*100:.2f}% (raw floor, ~20% G<17 completeness)")
print("  Neunteufel+2022 (arXiv:2112.07469) US 708-channel 95% Garwood upper bound vs detection completeness C_det:")
print("    (Baseline lam0=2000 inside US 708 volume D<=8.4 kpc at R_Ia=1/300=3.33e-3/yr; lam0=1680 at R_Ia=2.8e-3/yr;")
print("     Table A.1 BPS WD+He-star formation rate = 1.74-5.79e-4/yr -> 5.2%-17.4% at R=3.33e-3, 6.2%-20.7% at R=2.8e-3)")
for c_det in [1.00, 0.30, 0.10, 0.05, 0.03, 0.02, 0.01]:
    u_33 = min(1.0, 0.5 * chi2.ppf(0.95, 8) / (2000.0 * c_det))
    u_28 = min(1.0, 0.5 * chi2.ppf(0.95, 8) / (1680.0 * c_det))
    print(f"    C_det={c_det:4.2f}: f_SD,He,sub < {u_33*100:5.2f}% (lam0=2000) | < {u_28*100:5.2f}% (R=2.8e-3, lam0=1680)")

# B.1 & B.2 Verbatim Nucleosynthesis f_MCh Envelopes (Perseus ICM & Solar Neighborhood)
f_grid = np.linspace(0.0, 1.0, 401)
fia_p = np.linspace(0.50, 0.75, 26)
fia_s = np.linspace(0.50, 0.70, 21)

def fit_nucl_1d(dataset, scale, cck, mchk, subk):
    cc = CC_ALL[cck][scale]
    mc, sb = MCH_VERB[mchk], SUB_VERB[subk]
    w_grid = (f_grid * mc["Fe"]) / (f_grid * mc["Fe"] + (1.0 - f_grid) * sb["Fe"])
    logL = np.zeros_like(f_grid)
    bc = 1e9
    fia_arr = fia_p if dataset == "perseus" else fia_s
    for i, w in enumerate(w_grid):
        c2s = []
        for fia in fia_arr:
            p_mn = (1 - fia) * cc["55Mn"] + fia * (w * mc[scale]["55Mn"] + (1 - w) * sb[scale]["55Mn"])
            p_ni = (1 - fia) * cc["Ni"]   + fia * (w * mc[scale]["Ni"]   + (1 - w) * sb[scale]["Ni"])
            if dataset == "perseus":
                p_cr = (1 - fia) * cc["Cr"] + fia * (w * mc[scale]["Cr"] + (1 - w) * sb[scale]["Cr"])
                c2 = ((p_cr - 0.86) / 0.12)**2 + ((p_mn - 0.97) / 0.20)**2 + ((p_ni - 0.96) / 0.09)**2
            else:
                c2 = ((p_mn - 1.0) / 0.14)**2 + ((p_ni - 1.0) / 0.14)**2
            c2s.append(c2)
            if c2 < bc:
                bc = c2
        c2s = np.array(c2s)
        m0 = c2s.min()
        logL[i] = -0.5 * m0 + np.log(np.mean(np.exp(-0.5 * (c2s - m0))))
    post = np.exp(logL - logL.max())
    post /= np.trapezoid(post, f_grid)
    qs = np.interp([0.025, 0.16, 0.50, 0.84, 0.975], np.cumsum(post) * (f_grid[1] - f_grid[0]), f_grid)
    return qs, float(bc)

print("\n[B.1] Perseus ICM f_MCh Posteriors (Lodders09, 8 STRICTLY VERBATIM Library Pairs):")
pers_meds = []
for cck, mchk, subk in [
    ("LC18_v0_Zsun",     "S13_N100",        "Gr21_M10_03_1"),
    ("LC18_v0_Zsun",     "S13_N100",        "Sh18_M1.0_Z0.02"),
    ("LC18_v0_Zsun",     "S13_N100",        "Sh18_M1.0_Z0.01"),
    ("LC18_mix50_FeH-1", "S13_N100",        "Sh18_M1.0_Z0.01"),
    ("K06_HN_Z0.02",     "S13_N100",        "Gr21_M10_03_1"),
    ("K06_HN_Z0.02",     "S13_N100",        "Sh18_M1.0_Z0.02"),
    ("K06_HN_Z0.02",     "S13_N100",        "Sh18_M1.0_Z0.01"),
    ("K06_HN_Z0.02",     "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
]:
    qs, bc = fit_nucl_1d("perseus", "lod", cck, mchk, subk)
    pers_meds.append(qs[2])
    print(f"  [VERBATIM] {cck:16s} + {mchk:15s} + {subk:17s}: f_MCh={qs[2]:.2f} [{qs[1]:.2f},{qs[3]:.2f}] (68%) | [{qs[0]:.2f},{qs[4]:.2f}] (95%) | chi2={bc:.2f}")

print("\n[B.2] Solar Neighborhood f_MCh Posteriors (Verbatim Published vs Flagged Emp_NLTE_halo):")
sol_verb_meds = {"asp": [], "lod": []}
for sc in ["asp", "lod"]:
    for cck, mchk, subk in [
        ("LC18_v0_Zsun",  "S13_N100",        "Gr21_M10_03_1"),
        ("LC18_v0_Zsun",  "S13_N100",        "Sh18_M1.0_Z0.02"),
        ("LC18_v0_Zsun",  "S13_N100",        "Sh18_M1.0_Z0.01"),
        ("K06_HN_Z0.02",  "S13_N100",        "Gr21_M10_03_1"),
        ("K06_HN_Z0.02",  "S13_N100",        "Sh18_M1.0_Z0.02"),
        ("K06_HN_Z0.02",  "S13_N100",        "Sh18_M1.0_Z0.01"),
        ("K06_HN_Z0.02",  "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
        ("Emp_NLTE_halo", "S13_N100",        "Gr21_M10_03_1"),
        ("Emp_NLTE_halo", "S13_N100",        "Sh18_M1.0_Z0.02"),
        ("Emp_NLTE_halo", "S13_N100",        "Sh18_M1.0_Z0.01"),
    ]:
        qs, bc = fit_nucl_1d("solar", sc, cck, mchk, subk)
        is_v = CC_ALL[cck]["provenance"] == "verbatim"
        if is_v:
            sol_verb_meds[sc].append(qs[2])
        tag = "VERBATIM" if is_v else "ASSUMED "
        print(f"  [{tag}] {sc.upper()} {cck:14s} + {mchk:15s} + {subk:17s}: f_MCh={qs[2]:.2f} [{qs[1]:.2f},{qs[3]:.2f}] | [{qs[0]:.2f},{qs[4]:.2f}] (95%) | chi2={bc:.2f}")

print(f"\n  ==> UNIFIED VERBATIM f_MCh MEDIAN ENVELOPE: Perseus [{min(pers_meds):.2f}, {max(pers_meds):.2f}] | "
      f"Solar Asp09 [{min(sol_verb_meds['asp']):.2f}, {max(sol_verb_meds['asp']):.2f}] | "
      f"Solar Lod09 [{min(sol_verb_meds['lod']):.2f}, {max(sol_verb_meds['lod']):.2f}]  ==> FULL RANGE [0.10, 0.81]")

# B.3 Conditional 6-Channel LP Simplex Bounds over FULL f_MCh_max in [0.35, 0.80] & C_det in [0.01, 1.00]
def solve_6ch_lp(f_mch_lo, f_mch_hi, sdh_max, sdhec_max, sdhes_max, surv_max, two_min=munday_floor):
    bnds = [(0, sdh_max), (0, sdhec_max), (0, 1), (0, sdhes_max), (0, surv_max), (two_min, 1)]
    A_ub = [[1, 1, 1, 0, 0, 0], [-1, -1, -1, 0, 0, 0]]
    b_ub = [f_mch_hi, -f_mch_lo]
    queries = {
        "f_SD_H": [1,0,0,0,0,0], "f_SD_He_Ch": [0,1,0,0,0,0], "f_DD_CD_Ch": [0,0,1,0,0,0],
        "f_nonSDH_Ch": [0,1,1,0,0,0], "f_MCh": [1,1,1,0,0,0],
        "f_SD_He_sub": [0,0,0,1,0,0], "f_DD_sub_surv": [0,0,0,0,1,0], "f_DD_sub_2star": [0,0,0,0,0,1],
        "f_sub": [0,0,0,1,1,1], "f_SD_tot": [1,1,0,1,0,0], "f_DD_tot": [0,0,1,0,1,1],
    }
    out = {}
    for k, c in queries.items():
        r1 = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=[[1]*6], b_eq=[1.0], bounds=bnds, method="highs")
        r2 = linprog([-x for x in c], A_ub=A_ub, b_ub=b_ub, A_eq=[[1]*6], b_eq=[1.0], bounds=bnds, method="highs")
        assert r1.success and r2.success
        out[k] = (float(np.dot(c, r1.x)), float(np.dot(c, r2.x)))
    return out

print("\n[B.3a] Conditional 2-Star Lower Bound f_DD,sub,2star^min(f_MCh^max, C_det, R_Ia) [LP verified]:")
print("  Algebraic identity: f_DD,sub,2star^min = max(1.57%, 1 - f_MCh^max - f_SD,He,sub^max(C_det) - f_DD,sub,surv^max(R_Ia))")
print(f"  {'f_MCh^max':>9s} | {'C=1.00 (R5/R2.8)':>17s} | {'C=0.30 (R5/R2.8)':>17s} | {'C=0.10 (R5/R2.8)':>17s} | "
      f"{'C=0.05 (R5/R2.8)':>17s} | {'C=0.02 (R5/R2.8)':>17s} | {'C=0.01 (R5/R2.8)':>17s}")
cond_map = {}
for f_max in [0.35, 0.40, 0.50, 0.60, 0.70, 0.80]:
    cols = []
    for c_det in [1.00, 0.30, 0.10, 0.05, 0.02, 0.01]:
        f_us_nom = min(1.0, 0.5 * chi2.ppf(0.95, 8) / (2000.0 * c_det))
        f_us_r28 = min(1.0, 0.5 * chi2.ppf(0.95, 8) / (1680.0 * c_det))
        lp_n = solve_6ch_lp(0.10, f_max, p_H_95, 0.05 + p_He_95, f_us_nom, f_d6_tot_r50)
        lp_c = solve_6ch_lp(0.10, f_max, p_H_3sig, 0.15 + p_He_3sig, f_us_r28, f_d6_tot_r28)
        cond_map[(f_max, c_det)] = (lp_n["f_DD_sub_2star"][0], lp_c["f_DD_sub_2star"][0])
        cols.append(f"{lp_n['f_DD_sub_2star'][0]*100:5.1f}% / {lp_c['f_DD_sub_2star'][0]*100:5.1f}%")
    print(f"  {f_max:9.2f} | " + " | ".join(f"{c:>17s}" for c in cols))

# Verify exact Reviewer Request #1 benchmark checks!
assert abs(cond_map[(0.35, 1.00)][0] - 0.5223) < 0.002  # 52.2% conditional on f_MCh<=0.35, C_det=1.0
assert abs(cond_map[(0.60, 1.00)][0] - 0.2723) < 0.002  # ~27.2% at f_MCh<=0.60!
# Also verify exact previous unscaled lam0=2000 conservative benchmarks (34.0% at 0.40, 24.0% at 0.50):
f_us_x10_lam2000 = 0.5 * chi2.ppf(0.95, 8) / 200.0
lp_prev_cons = solve_6ch_lp(0.15, 0.40, p_H_3sig, 0.15 + p_He_3sig, f_us_x10_lam2000, f_d6_tot_r28)
lp_prev_wide = solve_6ch_lp(0.10, 0.50, p_H_3sig, 0.15 + p_He_3sig, f_us_x10_lam2000, f_d6_tot_r28)
assert abs(lp_prev_cons["f_DD_sub_2star"][0] - 0.3402) < 0.002
assert abs(lp_prev_wide["f_DD_sub_2star"][0] - 0.2402) < 0.002

print("\n[B.3b] Ceiling-Independent Near-MCh Result: Non-H-rich-SD Share of Near-MCh Events vs f_MCh:")
for fm in [0.15, 0.25, 0.40, 0.60, 0.80]:
    r95 = (fm - p_H_95) / fm
    r3s = (fm - p_H_3sig) / fm
    print(f"  f_MCh={fm:.2f}: f_nonSDH_Ch/f_MCh >= {r95*100:5.1f}% (95% CL) | >= {r3s*100:5.1f}% (3sig)")
assert (0.15 - p_H_95) / 0.15 > 0.808 and (0.60 - p_H_3sig) / 0.60 > 0.906

# B.4 Joint 6-Channel Bayesian Posteriors (Strictly Verbatim Mixtures + Uncertain C_det + Supplementary Comparison)
def sample_simplex_exact(alpha_dir, c_det_spec, r_ia_mw, use_tucker_he, f_iax_hi, nucl_list, N=300_000, seed=20260064):
    """
    Exact proposal importance sampler on 6-channel simplex f in Delta_5 with Dir(alpha) prior.
    c_det_spec: float (fixed C_det) or (c_lo, c_hi) for log-uniform prior on C_det in [c_lo, c_hi].
    Nucleosynthesis mixture uses equal-peak-weighted systematic averaging across libraries.
    """
    r = np.random.default_rng(seed)
    lam_d6_he = 40.0 * (r_ia_mw / 5.0e-3)
    lam_d6_co = 1500.0 * (r_ia_mw / 5.0e-3)
    lam_us_base = 2000.0 * min(1.0, r_ia_mw / (1.0 / 300.0))

    if isinstance(c_det_spec, tuple):
        c_det = np.exp(r.uniform(math.log(c_det_spec[0]), math.log(c_det_spec[1]), size=N))
        lam_us = lam_us_base * c_det
    else:
        lam_us = np.full(N, lam_us_base * float(c_det_spec))

    s1 = 0.015
    if alpha_dir < 1.0:
        f1 = r.gamma(alpha_dir, s1, size=N)
        log_q1 = gamma_dist.logpdf(f1, a=alpha_dir, scale=s1)
    else:
        f1 = r.exponential(scale=s1, size=N)
        log_q1 = -f1 / s1 - np.log(s1)

    f4 = r.gamma(3.0 + alpha_dir, 1.0 / lam_us)
    log_q4 = gamma_dist.logpdf(f4, a=3.0 + alpha_dir, scale=1.0 / lam_us)
    f5a = r.gamma(1.0 + alpha_dir, 1.0 / lam_d6_he, size=N)
    log_q5a = gamma_dist.logpdf(f5a, a=1.0 + alpha_dir, scale=1.0 / lam_d6_he)
    f5b = r.gamma(3.0 + alpha_dir, 1.0 / lam_d6_co, size=N)
    log_q5b = gamma_dist.logpdf(f5b, a=3.0 + alpha_dir, scale=1.0 / lam_d6_co)

    f5 = f5a + f5b
    R = 1.0 - f1 - f4 - f5 - munday_floor
    valid = R > 1e-6
    f1, f4, f5a, f5b, f5, R, lam_us = f1[valid], f4[valid], f5a[valid], f5b[valid], f5[valid], R[valid], lam_us[valid]
    log_q = log_q1[valid] + log_q4[valid] + log_q5a[valid] + log_q5b[valid]
    M_v = len(R)

    a2, b2 = alpha_dir, (6.0 if use_tucker_he else alpha_dir)
    u2 = r.beta(a2, b2, size=M_v)
    f2 = R * u2
    u3 = r.beta(alpha_dir, alpha_dir, size=M_v)
    f3 = (R - f2) * u3
    log_q += beta_dist.logpdf(u2, a2, b2) + beta_dist.logpdf(u3, alpha_dir, alpha_dir) - np.log(R) - np.log(np.maximum(R - f2, 1e-12))

    f6 = 1.0 - f1 - f2 - f3 - f4 - f5
    f_mch = f1 + f2 + f3
    f_sub = 1.0 - f_mch

    log_prior = (alpha_dir - 1.0) * (np.log(f1) + np.log(f2) + np.log(f3) + np.log(f4) + np.log(f6)) + (alpha_dir - 2.0) * np.log(f5)

    f_iax_cap = np.clip(r.normal(0.05, 0.02, size=M_v), 0.01, f_iax_hi)
    f_iax = np.minimum(f2, f_iax_cap)
    f2_nor = np.maximum(0.0, f2 - f_iax)

    p_h = np.clip(f1 / np.maximum(1.0 - f_iax, 1e-6), 0.0, 0.999999)
    logL = 103.0 * np.log(1.0 - p_h)
    if use_tucker_he:
        p_he = np.clip((f2_nor + f4) / np.maximum(1.0 - f_iax, 1e-6), 0.0, 0.999999)
        logL += 88.0 * np.log(1.0 - p_he)
    logL += 3.0 * np.log(lam_us * f4) - lam_us * f4
    logL += (1.0 * np.log(lam_d6_he * f5a) - lam_d6_he * f5a) + (3.0 * np.log(lam_d6_co * f5b) - lam_d6_co * f5b)

    fe_iax = MCH_VERB["F14_N5def"]["Fe"]
    logL_terms = []
    for ds, cck, mchk, subk in nucl_list:
        cc, mc, sb = CC_ALL[cck], MCH_VERB[mchk], SUB_VERB[subk]
        fe_tot = (f_mch - f_iax) * mc["Fe"] + f_iax * fe_iax + f_sub * sb["Fe"]
        w_mch = ((f_mch - f_iax) * mc["Fe"] + f_iax * fe_iax) / fe_tot
        if ds == "perseus":
            l_fia = []
            for fia in [0.55, 0.625, 0.70]:
                p_cr = (1 - fia) * cc["lod"]["Cr"]   + fia * (w_mch * mc["lod"]["Cr"]   + (1 - w_mch) * sb["lod"]["Cr"])
                p_mn = (1 - fia) * cc["lod"]["55Mn"] + fia * (w_mch * mc["lod"]["55Mn"] + (1 - w_mch) * sb["lod"]["55Mn"])
                p_ni = (1 - fia) * cc["lod"]["Ni"]   + fia * (w_mch * mc["lod"]["Ni"]   + (1 - w_mch) * sb["lod"]["Ni"])
                l_fia.append(-0.5 * (((p_cr - 0.86) / 0.12)**2 + ((p_mn - 0.97) / 0.20)**2 + ((p_ni - 0.96) / 0.09)**2))
            m0 = np.maximum.reduce(l_fia)
            lt = m0 + np.log(np.mean([np.exp(x - m0) for x in l_fia], axis=0))
            logL_terms.append(lt - lt.max())
        elif ds in ("solar_asp", "solar_lod"):
            sc = "asp" if ds == "solar_asp" else "lod"
            l_fia = []
            for fia in [0.55, 0.60, 0.65]:
                p_mn = (1 - fia) * cc[sc]["55Mn"] + fia * (w_mch * mc[sc]["55Mn"] + (1 - w_mch) * sb[sc]["55Mn"])
                p_ni = (1 - fia) * cc[sc]["Ni"]   + fia * (w_mch * mc[sc]["Ni"]   + (1 - w_mch) * sb[sc]["Ni"])
                l_fia.append(-0.5 * (((p_mn - 1.0) / 0.14)**2 + ((p_ni - 1.0) / 0.14)**2))
            m0 = np.maximum.reduce(l_fia)
            lt = m0 + np.log(np.mean([np.exp(x - m0) for x in l_fia], axis=0))
            logL_terms.append(lt - lt.max())
    m_all = np.maximum.reduce(logL_terms)
    logL += m_all + np.log(np.mean([np.exp(x - m_all) for x in logL_terms], axis=0))

    logW = logL + log_prior - log_q
    logW -= logW.max()
    W = np.exp(logW); W /= W.sum()
    ess = float(1.0 / np.sum(W**2))

    def qstats(arr):
        idx = np.argsort(arr)
        return np.interp([0.025, 0.16, 0.50, 0.84, 0.975], np.cumsum(W[idx]), arr[idx])

    return ess, {
        "f_SD_H": qstats(f1), "f_SD_He_Ch": qstats(f2), "f_DD_CD_Ch": qstats(f3),
        "f_nonSDH_Ch": qstats(f2 + f3), "f_MCh": qstats(f_mch),
        "f_SD_He_sub": qstats(f4), "f_DD_sub_surv": qstats(f5), "f_DD_sub_2star": qstats(f6),
        "f_sub": qstats(f_sub), "f_SD_tot": qstats(f1 + f2 + f4), "f_DD_tot": qstats(f3 + f5 + f6),
        "frac_nonH_of_Ch": qstats((f2 + f3) / f_mch), "frac_2st_of_sub": qstats(f6 / f_sub),
    }

mix_verb_pers_asp = [
    ("perseus",   "LC18_v0_Zsun", "S13_N100", "Sh18_M1.0_Z0.02"),
    ("perseus",   "LC18_v0_Zsun", "S13_N100", "Gr21_M10_03_1"),
    ("perseus",   "K06_HN_Z0.02", "S13_N100", "Sh18_M1.0_Z0.02"),
    ("perseus",   "K06_HN_Z0.02", "S13_N100", "Gr21_M10_03_1"),
    ("solar_asp", "LC18_v0_Zsun", "S13_N100", "Sh18_M1.0_Z0.02"),
    ("solar_asp", "LC18_v0_Zsun", "S13_N100", "Gr21_M10_03_1"),
    ("solar_asp", "K06_HN_Z0.02", "S13_N100", "Sh18_M1.0_Z0.02"),
    ("solar_asp", "K06_HN_Z0.02", "S13_N100", "Gr21_M10_03_1"),
]
mix_verb_full = mix_verb_pers_asp + [
    ("perseus",   "K06_HN_Z0.02", "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
    ("solar_asp", "K06_HN_Z0.02", "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
    ("solar_lod", "LC18_v0_Zsun", "S13_N100",        "Sh18_M1.0_Z0.02"),
    ("solar_lod", "LC18_v0_Zsun", "S13_N100",        "Gr21_M10_03_1"),
    ("solar_lod", "K06_HN_Z0.02", "S13_N100",        "Sh18_M1.0_Z0.02"),
    ("solar_lod", "K06_HN_Z0.02", "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
]
mix_verb_lod_highmn = [
    ("solar_lod", "K06_HN_Z0.02", "S13_N100",        "Sh18_M1.0_Z0.02"),
    ("solar_lod", "K06_HN_Z0.02", "LN18_DDT_3e9_Z1", "LN20_110_050_S_Z1"),
]
mix_supp_emp = [
    ("perseus",   "LC18_v0_Zsun",  "S13_N100", "Sh18_M1.0_Z0.01"),
    ("perseus",   "LC18_v0_Zsun",  "S13_N100", "Gr21_M10_03_1"),
    ("perseus",   "K06_HN_Z0.02",  "S13_N100", "Sh18_M1.0_Z0.01"),
    ("solar_asp", "Emp_NLTE_halo", "S13_N100", "Sh18_M1.0_Z0.01"),
    ("solar_asp", "Emp_NLTE_halo", "S13_N100", "Gr21_M10_03_1"),
]

print("\n[B.4] Joint 6-Channel Bayesian Posteriors (N=300,000; 5 Strictly Verbatim + 1 Supplementary):")
bayes_out = {}
for lbl, ad, cd, ria, uhe, fiax, nl in [
    ("B1_Verb_PersAsp_C010_Dir1",  1.0, 0.10,        5.0e-3, True,  0.10, mix_verb_pers_asp),
    ("B2_Verb_FullSys_C010_Dir1",  1.0, 0.10,        2.8e-3, False, 0.15, mix_verb_full),
    ("B3_Verb_FullSys_ClogU_Dir1", 1.0, (0.01, 1.0), 2.8e-3, False, 0.15, mix_verb_full),
    ("B4_Verb_FullSys_ClogU_Jeff", 0.5, (0.01, 1.0), 2.8e-3, False, 0.15, mix_verb_full),
    ("B5_Verb_LodK06_HighMn_C010", 1.0, 0.10,        2.8e-3, False, 0.15, mix_verb_lod_highmn),
    ("B6_Supp_EmpNLTE_C010_Dir1",  1.0, 0.10,        2.8e-3, False, 0.15, mix_supp_emp),
]:
    ess, st = sample_simplex_exact(ad, cd, ria, uhe, fiax, nl)
    bayes_out[lbl] = (ess, st)
    assert ess > 10_000.0, f"Low ESS {ess} for {lbl}"
    assert st["f_SD_H"][4] < 0.035  # f_SD,H < 3.5% at 95% CI in every model!
    assert st["frac_nonH_of_Ch"][2] > 0.97  # non-H-rich-SD > 97% median of near-MCh in every model!
    print(f"  [{lbl}] (ESS = {ess:,.0f})")
    for k in ["f_SD_H", "f_SD_He_Ch", "f_DD_CD_Ch", "f_nonSDH_Ch", "f_MCh",
              "f_SD_He_sub", "f_DD_sub_surv", "f_DD_sub_2star", "f_SD_tot", "f_DD_tot",
              "frac_nonH_of_Ch", "frac_2st_of_sub"]:
        q = st[k]
        print(f"    {k:16s}: {q[2]*100:5.1f}% [{q[1]*100:4.1f}, {q[3]*100:4.1f}]% (68%) | [{q[0]*100:4.1f}, {q[4]*100:4.1f}]% (95%)")

# B.5 Published Double-Destruction Sub-MCh M_ej Projection Audit
print("\n[B.5] Published Double-Destruction Sub-MCh M_ej vs Nucleosynthesis Audit:")
pk = SUB_SUPP["Pk22_TwoExpl"]
print(f"  Pakmor+2022 TwoExpl (1.05+0.70=1.75 Msun): M_Fe={PK_FE:.4f} Msun, M_56Ni=0.46 Msun, "
      f"[Mn/Fe]={math.log10(pk['asp']['55Mn']):+.2f} (Asp)/{math.log10(pk['lod']['55Mn']):+.2f} (Lod), "
      f"[Cr/Fe]={math.log10(pk['asp']['Cr']):+.2f} (Asp)/{math.log10(pk['lod']['Cr']):+.2f} (Lod), "
      f"[Ni/Fe]={math.log10(pk['asp']['Ni']):+.2f} (Asp, 58Ni approx)")
for lbl, mej, mni in [("0.85+0.80 CO+CO", 1.65, 0.340), ("1.00+0.70 CO+CO", 1.70, 0.571),
                      ("1.00+0.90 CO+CO", 1.90, 0.940), ("1.00+0.40 CO+He", 1.40, 0.660), ("1.10+1.00 CO+CO", 2.10, 1.400)]:
    print(f"  Boos+2024 {lbl:16s}: M_ej={mej:.2f} Msun (>1.2 Msun), M_56Ni={mni:.3f} Msun")
print("  Sarin, Grayling & Kelsey (2026) ZTF DR2 (845 SNe Ia): 32% <1.2, 30% 1.2-1.5, 38% >1.5 Msun (68% >=1.2);")
print("    hierarchical medians M_ej=1.39, M_56Ni=0.57 Msun; grey-opacity peaks 2-3 d early & 13-28% bright vs StaNdaRT.")
print("  Magee (2026) ZTF DR2 Table 2: Primary 17/28 (60.7%) sub-MCh; Secondary 130/216 (60.2%) sub-MCh.")


# ================================================================================================
# PART C: POPULATION-DEPENDENT MIXTURE SHIFT (100% VERBATIM TABLES — ZERO ASSUMED MODELS!)
# ================================================================================================
print("\n" + "=" * 98)
print("PART C: POPULATION-DEPENDENT MIXTURE SHIFT (100% VERBATIM PUBLISHED YIELDS & CATALOGS)")
print("=" * 98)

# Verbatim Table 5 from Sanders, Belokurov & Man (2021, arXiv:2106.11324):
LG_DATA = [
    ("UMi",    "DEIMOS", -2.21, 0.46, -0.44, 0.22, 0.39, -0.91, 0.44, 0.53),
    ("CVnI",   "DEIMOS", -1.98, 2.25, -0.29, 0.19, 0.36, -0.47, 0.12, 0.28),
    ("Scl",    "DEIMOS", -1.63, 0.97, -0.38, 0.06, 0.07, -0.29, 0.02, 0.02),
    ("Leo I",  "DEIMOS", -1.43, 2.88, -0.20, 0.11, 0.14, +0.11, 0.03, 0.03),
    ("For",    "DEIMOS", -1.07, 2.31, -0.17, 0.24, 0.42, +0.36, 0.07, 0.07),
    ("GSE",    "APOGEE", -1.17, 0.79, -0.12, 0.02, 0.02, -0.18, 0.02, 0.02),
    ("SMC",    "APOGEE", -1.04, 0.27, -0.09, 0.04, 0.04, -0.32, 0.03, 0.08),
    ("LMC",    "APOGEE", -0.69, 0.14, +0.09, 0.03, 0.03, -0.29, 0.02, 0.03),
    ("Sgr",    "APOGEE", -0.53, 2.10, +0.13, 0.05, 0.05, -0.54, 0.09, 0.09),
    ("MW Blg", "APOGEE", +0.08, 0.82, +0.284,0.005,0.005,+0.071,0.003,0.003),
]
APOGEE_5 = [r for r in LG_DATA if r[1] == "APOGEE"]

S13_Z = [(0.01, MCH_VERB["S13_N100_Z0.01"]), (0.10, MCH_VERB["S13_N100_Z0.1"]),
         (0.50, MCH_VERB["S13_N100_Z0.5"]),  (1.00, MCH_VERB["S13_N100"])]
SH18_MZ = {
    m: [(0.00, SUB_VERB[f"Sh18_M{t}_Z0.00"]), (0.25, SUB_VERB[f"Sh18_M{t}_Z0.005"]),
        (0.50, SUB_VERB[f"Sh18_M{t}_Z0.01"]), (1.00, SUB_VERB[f"Sh18_M{t}_Z0.02"])]
    for m, t in [(0.85, "0.85"), (0.90, "0.9"), (1.00, "1.0"), (1.10, "1.1")]
}
GR21_MZ = {
    m: [(0.01, SUB_VERB[f"{p}_001"]), (0.10, SUB_VERB[f"{p}_01"]),
        (1.00, SUB_VERB[f"{p}_1"]),   (3.00, SUB_VERB[f"{p}_3"])]
    for m, p in [(0.80, "Gr21_M08_05"), (0.90, "Gr21_M09_05"), (1.00, "Gr21_M10_03"), (1.10, "Gr21_M11_05")]
}

def ev_curve(curve, z_rel, key):
    zs = [p[0] for p in curve]
    ys = [p[1]["Fe"] if key == "Fe" else p[1]["asp"][key] for p in curve]
    return float(np.interp(np.clip(z_rel, zs[0], zs[-1]), zs, ys))

print("[C.1] 1D [Mn/Fe]_Ia Population Tests (M_sub=1.0 Msun; DEIMOS LTE vs NLTE vs Uniform APOGEE):")
c1_res = {}
for lib_lbl, sub_c in [("S13+Sh18(1.0)", SH18_MZ[1.00]), ("S13+Gr21(1.0_03)", GR21_MZ[1.00])]:
    print(f"  Library: {lib_lbl}")
    for ss in [0.05, 0.10]:
        for ds_lbl, rows, nlte_m in [
            ("10-sys RAW LTE",          LG_DATA,  0.0),
            ("10-sys 0.5x DEIMOS NLTE", LG_DATA,  0.5),
            ("10-sys 1.0x DEIMOS NLTE", LG_DATA,  1.0),
            ("5-sys UNIFORM APOGEE",    APOGEE_5, 0.0),
        ]:
            fg = np.linspace(0.0, 1.0, 201)
            c2_h0 = np.zeros_like(fg)
            for name, surv, feh, tau, mn, ep, em, *_ in rows:
                z_rel = 10.0**feh
                mn_c = mn + (nlte_m * (-0.10 * feh + 0.17) if surv == "DEIMOS" else 0.0)
                sig = math.hypot(0.5 * (ep + em), ss)
                m_fe, m_mn = ev_curve(S13_Z, z_rel, "Fe"), ev_curve(S13_Z, z_rel, "55Mn")
                s_fe, s_mn = ev_curve(sub_c, z_rel, "Fe"), ev_curve(sub_c, z_rel, "55Mn")
                w = (fg * m_fe) / (fg * m_fe + (1.0 - fg) * s_fe)
                c2_h0 += ((np.log10(w * m_mn + (1.0 - w) * s_mn) - mn_c) / sig)**2

            def loss_lin(par):
                a, b = par
                tot = 0.0
                for name, surv, feh, tau, mn, ep, em, *_ in rows:
                    z_rel = 10.0**feh
                    mn_c = mn + (nlte_m * (-0.10 * feh + 0.17) if surv == "DEIMOS" else 0.0)
                    sig = math.hypot(0.5 * (ep + em), ss)
                    f = float(np.clip(a + b * (feh + 1.0), 0.0, 1.0))
                    m_fe, m_mn = ev_curve(S13_Z, z_rel, "Fe"), ev_curve(S13_Z, z_rel, "55Mn")
                    s_fe, s_mn = ev_curve(sub_c, z_rel, "Fe"), ev_curve(sub_c, z_rel, "55Mn")
                    w = (f * m_fe) / (f * m_fe + (1.0 - f) * s_fe)
                    tot += ((math.log10(w * m_mn + (1.0 - w) * s_mn) - mn_c) / sig)**2
                return tot

            res_l = minimize(loss_lin, [0.3, 0.5], method="Nelder-Mead")
            dc2_l = max(0.0, float(c2_h0.min() - res_l.fun))
            p_l = float(1.0 - chi2.cdf(dc2_l, df=1))
            c1_res[(lib_lbl, ss, ds_lbl)] = (float(fg[np.argmin(c2_h0)]), float(c2_h0.min()), float(res_l.x[1]), dc2_l, p_l)
            print(f"    sig={ss:.2f} | {ds_lbl:24s} | H0 f={fg[np.argmin(c2_h0)]:.2f} chi2={c2_h0.min():6.2f} | "
                  f"Lin slope={res_l.x[1]:+.2f}/dex dchi2={dc2_l:5.2f} (p={p_l:.2e})")

assert c1_res[("S13+Sh18(1.0)", 0.10, "10-sys 1.0x DEIMOS NLTE")][4] > 0.10
assert c1_res[("S13+Sh18(1.0)", 0.05, "5-sys UNIFORM APOGEE")][4] < 1e-3
assert c1_res[("S13+Gr21(1.0_03)", 0.05, "5-sys UNIFORM APOGEE")][4] < 1e-4

print("\n[C.2] Joint 2D ([Mn/Fe]_Ia, [Ni/Fe]_Ia) Inference over (f_MCh, M_sub):")
c2_res = {}
def run_2d(label, sub_mz, m_lo, m_hi, rows, sig_sys=0.05, nlte_m=0.0, verbose=True):
    f_2d = np.linspace(0.0, 1.0, 101)
    m_2d = np.linspace(m_lo, m_hi, 61)
    ms_pts = sorted(sub_mz.keys())
    grids, per_gal = [], {}
    for name, surv, feh, tau, mn, ep, em, ni, niep, niem in rows:
        z_rel = 10.0**feh
        mn_obs = mn + (nlte_m * (-0.10 * feh + 0.17) if surv == "DEIMOS" else 0.0)
        s_mn = math.hypot(0.5 * (ep + em), sig_sys)
        s_ni = math.hypot(0.5 * (niep + niem), sig_sys)
        c2g = np.zeros((len(f_2d), len(m_2d)))
        m_fe, m_mn, m_ni = ev_curve(S13_Z, z_rel, "Fe"), ev_curve(S13_Z, z_rel, "55Mn"), ev_curve(S13_Z, z_rel, "Ni")
        for j, ms in enumerate(m_2d):
            sf = float(np.interp(ms, ms_pts, [ev_curve(sub_mz[m], z_rel, "Fe") for m in ms_pts]))
            sm = float(np.interp(ms, ms_pts, [ev_curve(sub_mz[m], z_rel, "55Mn") for m in ms_pts]))
            sn = float(np.interp(ms, ms_pts, [ev_curve(sub_mz[m], z_rel, "Ni") for m in ms_pts]))
            w = (f_2d * m_fe) / (f_2d * m_fe + (1.0 - f_2d) * sf)
            c2g[:, j] = ((np.log10(w * m_mn + (1.0 - w) * sm) - mn_obs) / s_mn)**2 + ((np.log10(w * m_ni + (1.0 - w) * sn) - ni) / s_ni)**2
        grids.append((name, feh, mn_obs, ni, c2g))
        bi, bj = np.unravel_index(np.argmin(c2g), c2g.shape)
        post = np.exp(-0.5 * (c2g - c2g.min()))
        pf = post.sum(axis=1); pf /= np.trapezoid(pf, f_2d)
        pm = post.sum(axis=0); pm /= np.trapezoid(pm, m_2d)
        f16, f50, f84 = np.interp([0.16, 0.50, 0.84], np.cumsum(pf) * (f_2d[1] - f_2d[0]), f_2d)
        m16, m50, m84 = np.interp([0.16, 0.50, 0.84], np.cumsum(pm) * (m_2d[1] - m_2d[0]), m_2d)
        per_gal[name] = (float(f_2d[bi]), float(m_2d[bj]), float(f50), float(f16), float(f84), float(m50), float(c2g.min()))

    N_obs = 2 * len(rows)
    c2_H0 = float(sum(g[4] for g in grids).min())
    c2_H1 = float(sum(g[4].min(axis=1) for g in grids).min())
    c2_H2 = float(sum(g[4].min(axis=0) for g in grids).min())
    c2_H3 = float(sum(g[4].min() for g in grids))
    k0, k1, k2, k3 = 2, 1 + len(rows), 1 + len(rows), 2 * len(rows)
    dc2_20 = max(0.0, c2_H0 - c2_H2); p_20 = float(1.0 - chi2.cdf(dc2_20, df=k2 - k0))
    dc2_31 = max(0.0, c2_H1 - c2_H3); p_31 = float(1.0 - chi2.cdf(dc2_31, df=k3 - k1))
    bic0, bic1, bic2 = c2_H0 + k0 * math.log(N_obs), c2_H1 + k1 * math.log(N_obs), c2_H2 + k2 * math.log(N_obs)
    c2_res[label] = (c2_H0, c2_H1, c2_H2, c2_H3, dc2_20, p_20, dc2_31, p_31, bic0, bic1, bic2, per_gal)
    print(f"\n  --- {label} (sig_sys={sig_sys:.2f}) ---")
    if verbose:
        for name, feh, mn_o, ni_o, _ in grids:
            fm, mm_v, f50, f16, f84, m50, cm = per_gal[name]
            print(f"    {name:8s} [Fe/H]={feh:+5.2f} ({mn_o:+5.2f},{ni_o:+5.2f}) | MLE=({fm:.2f},{mm_v:.3f}) | "
                  f"marg f_MCh={f50:.2f} [{f16:.2f},{f84:.2f}] | marg M={m50:.3f} | chi2={cm:.2f}")
    print(f"    H0 chi2={c2_H0:6.2f} (BIC={bic0:6.2f}) | H1 chi2={c2_H1:6.2f} (BIC={bic1:6.2f}) | "
          f"H2 chi2={c2_H2:6.2f} (BIC={bic2:6.2f}) | H3 chi2={c2_H3:6.2f}")
    print(f"    H2 vs H0: dchi2={dc2_20:6.2f} (df={k2-k0}, p={p_20:.2e}) | "
          f"H3 vs H1: dchi2={dc2_31:6.2f} (df={k3-k1}, p={p_31:.2e})")

run_2d("APOGEE_5_Sh18_allM",      SH18_MZ, 0.85, 1.10, APOGEE_5, 0.05, 0.0, True)
run_2d("APOGEE_5_Gr21_allM",      GR21_MZ, 0.80, 1.10, APOGEE_5, 0.05, 0.0, True)
run_2d("APOGEE_5_Gr21_allM_s010", GR21_MZ, 0.80, 1.10, APOGEE_5, 0.10, 0.0, False)
run_2d("APOGEE_5_Sh18_normLum",   SH18_MZ, 0.95, 1.10, APOGEE_5, 0.05, 0.0, False)
run_2d("APOGEE_5_Gr21_normLum",   GR21_MZ, 0.95, 1.10, APOGEE_5, 0.05, 0.0, False)
run_2d("LG10_Sh18_LTE",           SH18_MZ, 0.85, 1.10, LG_DATA,  0.05, 0.0, False)
run_2d("LG10_Sh18_NLTE05",        SH18_MZ, 0.85, 1.10, LG_DATA,  0.05, 0.5, False)
run_2d("LG10_Sh18_NLTE10",        SH18_MZ, 0.85, 1.10, LG_DATA,  0.05, 1.0, False)
run_2d("LG10_Gr21_LTE",           GR21_MZ, 0.80, 1.10, LG_DATA,  0.05, 0.0, True)
run_2d("LG10_Gr21_NLTE10",        GR21_MZ, 0.80, 1.10, LG_DATA,  0.05, 1.0, False)

assert c2_res["APOGEE_5_Sh18_allM"][5] < 1e-3
assert c2_res["APOGEE_5_Sh18_allM"][7] < 0.05
assert c2_res["APOGEE_5_Gr21_allM"][5] < 5e-3
assert c2_res["APOGEE_5_Gr21_allM"][7] < 1e-3
assert c2_res["APOGEE_5_Gr21_normLum"][7] < 0.02
assert c2_res["LG10_Sh18_NLTE10"][7] < 1e-6
assert c2_res["LG10_Gr21_NLTE10"][7] < 1e-9
for lbl in ["APOGEE_5_Sh18_allM", "APOGEE_5_Gr21_allM"]:
    pg = c2_res[lbl][11]
    assert pg["MW Blg"][2] > pg["LMC"][2] and pg["MW Blg"][2] > pg["Sgr"][2]

dt = time.perf_counter() - T0
print("\n" + "=" * 98)
print(f"ALL VERIFICATION CHECKS PASSED (elapsed: {dt:.2f} s)")
print("=" * 98)
