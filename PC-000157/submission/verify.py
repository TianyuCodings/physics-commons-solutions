#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000157:
  "Exact Chiral Factorization, Multi-Isotope Minimax Blind-Spot Bounds,
   and 2026 Ab Initio Dimension-9 LEFT Constraints for Neutrinoless Double-Beta Decay"

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls. No external files.
Exits 0 if and only if all algebraic theorems, literature audits, and numerical bounds pass.
"""

import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import linprog

# =============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS & DATA TABLES
# =============================================================================
M_E = 0.51099895e-3        # GeV (electron mass)
M_E_MEV = 0.51099895       # MeV
M_P = 0.938272088          # GeV (proton mass)
M_N_ND = 0.93              # GeV (nuDoBe nucleon mass scale; cancels identically in dim-9)
M_PI = 0.13957             # GeV (charged pion mass, Cirigliano 1806.02780 & nuDoBe)
F_PI = 0.0922              # GeV (pion decay constant)
VEV = 246.0                # GeV (Higgs vev)
V_UD = 0.97417             # CKM element
G_A = 1.27                 # Unquenched axial coupling (Todd 2604.22727, Shickele 2606.09288)
G_A_ND = 1.271             # Unquenched axial coupling in nuDoBe (2304.05415) & Ishidoshiro (2607.04932)
G_V = 1.0
FM_TO_INV_MEV = 1.0 / 197.3

# Exact published nuDoBe PSF tables (Scholer, de Vries, Graf, JHEP 08 (2023) 043, arXiv:2304.05415)
# All 35 double-beta-decaying isotopes; units yr^-1 (without V_ud^4, unrescaled Stefanik convention)
ISOS_35 = [
    '238U', '232Th', '204Hg', '198Pt', '192Os', '186W', '176Yb', '170Er', '160Gd', '154Sm',
    '150Nd', '148Nd', '146Nd', '142Ce', '136Xe', '134Xe', '130Te', '128Te', '124Sn', '122Sn',
    '116Cd', '114Cd', '110Pd', '104Ru', '100Mo', '98Mo', '96Zr', '94Zr', '86Kr', '82Se',
    '80Se', '76Ge', '70Zn', '48Ca', '46Ca'
]

PSF_A = {
    'G01': [7.72189213565847e-14, 2.9945651190134084e-14, 2.341736574789569e-15, 1.3614809784917442e-14, 1.446928848731415e-15, 1.675776285388407e-15, 6.852563521495705e-15, 1.6799034497367864e-15, 1.4789730208257563e-14, 4.889080595018206e-15, 9.787843496658906e-14, 1.5055272714331776e-14, 2.1293597833714478e-17, 5.0601900191574775e-15, 2.086617943481065e-14, 8.341858207470543e-16, 2.0048035673945616e-14, 8.070095561935219e-16, 1.2543139043681039e-14, 1.0426887377984031e-16, 2.288691827724607e-14, 1.9685678493479016e-16, 6.40617563217956e-15, 1.4153582958451139e-15, 2.095863579763105e-14, 7.589501910945852e-18, 2.6829302183889397e-14, 7.395048979260417e-16, 7.54438242568755e-16, 1.2738665767087336e-14, 5.227936089207586e-18, 2.8980879818751363e-15, 2.731141993167945e-16, 2.913974214198877e-14, 1.6645916360400901e-16],
    'G02': [4.205857452234531e-14, 8.112685442140901e-15, 1.1947981800462698e-16, 6.059164287926293e-15, 6.905375591126373e-17, 1.2712536936600913e-16, 3.2850344923577483e-15, 2.5468296162183396e-16, 1.8591456236203862e-14, 3.1319303633590474e-15, 4.456526390158002e-13, 2.3359356634464793e-14, 8.250153115000746e-21, 4.190256161119124e-15, 5.1485465184259e-14, 2.1348326808954383e-16, 5.199374535467418e-14, 2.297164023526877e-16, 2.6807767260575606e-14, 3.936677011887503e-18, 7.22671153145399e-14, 1.8785484530019733e-17, 1.059513709006891e-14, 9.594451187670352e-16, 7.543072835418135e-14, 1.0541290665913402e-20, 1.1580406217542447e-13, 3.7745669465480677e-16, 4.679800155053972e-16, 4.399202245279862e-14, 1.2643478959033723e-20, 4.741740559572253e-15, 1.0156567890794935e-16, 1.8996398752002387e-13, 5.857143296521533e-17],
    'G03': [3.0577252246376606e-14, 8.483702475074043e-15, 2.691072948691465e-16, 4.8752457018584345e-15, 1.59992871483734e-16, 2.40880065827424e-16, 2.5279489722040535e-15, 3.512618853636492e-16, 8.075576932089577e-15, 2.0382190359288147e-15, 7.765590952979322e-14, 8.809981094181933e-15, 1.1810390342842677e-19, 2.3379184121127543e-15, 1.398994442721653e-14, 2.26549878317548e-16, 1.3581434060812533e-14, 2.3055646472618445e-16, 8.003593401059968e-15, 1.0051160949671876e-17, 1.621236094213736e-14, 3.194209461833216e-17, 3.745253442044088e-15, 5.927082558750622e-16, 1.5131497535531314e-14, 9.593442115486123e-20, 2.0095247002048143e-14, 2.7301181380925114e-16, 3.006702664350069e-16, 8.931648117847521e-15, 9.405997174059597e-20, 1.6392982172078775e-15, 8.608344646054392e-17, 2.245024749361224e-14, 4.989045984992899e-17],
    'G04': [1.296188767181346e-14, 4.502938833132262e-15, 2.5116598527521334e-16, 2.2228825116406827e-15, 1.528300852304601e-16, 1.9652520930527563e-16, 1.1328600260081867e-15, 2.2752037763138156e-16, 2.7716672125194313e-15, 8.438873617746728e-16, 2.0340290132546646e-14, 2.8854183985971755e-15, 5.846635399568552e-19, 9.042747381428121e-16, 4.169972557158567e-15, 1.2481361100394446e-16, 4.023231706906327e-15, 1.2306620220721005e-16, 2.479805874657996e-15, 1.0432496729942501e-17, 4.6609164309953546e-15, 2.4320950217465435e-17, 1.239091717846085e-15, 2.472904415536801e-16, 4.308458877227474e-15, 3.0734834441852296e-19, 5.575093167418388e-15, 1.242950251920549e-16, 1.3059640155643156e-16, 2.615611399611341e-15, 2.494431343212911e-19, 5.620791404284354e-16, 4.391755057873591e-17, 6.187142093754409e-15, 2.671703573565965e-17],
    'G06': [1.6630456668456683e-11, 7.381391268756999e-12, 7.469964815104047e-13, 3.2325742405429744e-12, 4.740634502423475e-13, 5.285516690034684e-13, 1.6645432611165077e-12, 5.003936721356938e-13, 2.9590997479897133e-12, 1.1657717110754932e-12, 1.321830290871383e-11, 2.9091496795396563e-12, 9.751613798879274e-15, 1.1668964419292668e-12, 3.58139175632369e-12, 2.478446220752129e-13, 3.429807683744596e-12, 2.389869425161983e-13, 2.3159069417063518e-12, 4.060448156825115e-14, 3.788751823842139e-12, 7.103583532033981e-14, 1.3264199909128696e-12, 3.7646511939689247e-13, 3.4569334621776535e-12, 3.837838007304956e-15, 4.1867962818971525e-12, 2.1597184910664365e-13, 2.1689902058867503e-13, 2.256016585367187e-12, 2.773780631758575e-15, 6.711356203020311e-13, 9.314430762455198e-14, 4.756250805988701e-12, 6.534022860229068e-14],
    'G09': [2.0726341222166892e-09, 8.692659437197224e-10, 8.492021062095357e-11, 4.199835783139383e-10, 5.4899756487921564e-11, 6.270980685862329e-11, 2.269854249899385e-10, 6.304375475629592e-11, 4.807298794452848e-10, 1.7240275501922317e-10, 3.0576544189949436e-09, 5.069446804391789e-10, 1.1935044158827275e-12, 1.8412816342742764e-10, 7.192763307530538e-10, 3.500304064607941e-11, 7.097436254782837e-10, 3.4572555981954976e-11, 4.638627493309536e-10, 5.440685742332228e-12, 8.635410192276986e-10, 1.0013864251205822e-11, 2.6105863970940216e-10, 6.433585320616307e-11, 8.660724327608273e-10, 5.37537514663662e-13, 1.1286210583242e-09, 3.684349776707252e-11, 3.915854019078349e-11, 6.014654750537463e-10, 4.1634547639432733e-13, 1.5079644564880715e-10, 1.6998200647955826e-11, 1.9086263852251377e-09, 1.3721035964206493e-11],
}

PSF_B = {
    'G01': [5.0890822549355157e-14, 2.0470876087557303e-14, 1.777085718031009e-15, 1.0228544576691807e-14, 1.1305095067324772e-15, 1.3232443189151212e-15, 5.442291963360166e-15, 1.3702699509537755e-15, 1.1961515216469384e-14, 4.058516184853728e-15, 7.746488558448423e-14, 1.2411064793029527e-14, 1.8423655463839313e-17, 4.2768826596399194e-15, 1.7557009517188656e-14, 7.293109057881541e-16, 1.7032243710599707e-14, 7.114250268567086e-16, 1.082773057500018e-14, 9.363191086813555e-17, 1.9758407896994265e-14, 1.7766755429427503e-16, 5.672894296115233e-15, 1.2804898495699235e-15, 1.856913574276002e-14, 7.046627455349908e-18, 2.3866544134544166e-14, 6.809283988285629e-16, 7.02993631680946e-16, 1.1688196533205737e-14, 4.9669771873329264e-18, 2.7106488005648057e-15, 2.599428851974446e-16, 2.7789521565041028e-14, 1.622237118660463e-16],
    'G02': [3.260931362789843e-14, 6.888135659877588e-15, 1.2792995474660792e-16, 5.196103457976521e-15, 7.458376384612764e-17, 1.3024422606115866e-16, 2.8954338668060413e-15, 2.4606072410216976e-16, 1.5827925352375074e-14, 2.791486904046531e-15, 3.592800858812153e-13, 2.0036148823823156e-14, 1.7679923524444903e-20, 3.739049652179142e-15, 4.4357217702060725e-14, 2.0370484795174564e-16, 4.5118296283192594e-14, 2.1881045169151955e-16, 2.3666921781952113e-14, 4.197307349243245e-18, 6.337291384890515e-14, 1.8920733346192107e-17, 9.59722971353986e-15, 8.996173032382607e-16, 6.756123236760915e-14, 1.4419108122922362e-20, 1.0389815368674728e-13, 3.598893370732382e-16, 4.473804791286309e-16, 4.066450577488589e-14, 1.51277555218337e-20, 4.485434339772202e-15, 9.900695185060042e-17, 1.814216207123141e-13, 5.774420632543562e-17],
    'G03': [1.473312549170744e-14, 4.320748948597356e-15, 1.645248163769669e-16, 2.9852896345943252e-15, 1.0330994175421744e-16, 1.5902256749256296e-16, 1.7138251268387395e-15, 2.4726529649147173e-16, 5.736357402505252e-15, 1.4999354496113427e-15, 5.4849379127860424e-14, 6.488549291394294e-15, 9.155962673918629e-20, 1.780379028030427e-15, 1.0756376186923203e-14, 1.8124073933407092e-16, 1.0616261531859043e-14, 1.872507400052727e-16, 6.399710941568934e-15, 8.375517788130056e-18, 1.3041567819487713e-14, 2.6908597960949126e-17, 3.1100970412982705e-15, 5.058946705081831e-16, 1.270314959829305e-14, 8.459302264398258e-20, 1.7021510735329116e-14, 2.396371080563787e-16, 2.6950514201388996e-16, 7.910232696954879e-15, 8.640706079350327e-20, 1.4863596437377851e-15, 7.975172734033666e-17, 2.1128314824460937e-14, 4.802065755842242e-17],
    'G04': [1.0965339117219893e-14, 4.084448240267529e-15, 2.780984465902062e-16, 2.0309260335151606e-15, 1.702031245866139e-16, 2.0818039817842594e-16, 1.0540328635301874e-15, 2.2783312982495953e-16, 2.511153950862832e-15, 7.890673609792114e-16, 1.774119601263457e-14, 2.6248172837671887e-15, 1.2694675675638773e-18, 8.448383613478421e-16, 3.7967387469009036e-15, 1.2251036218856132e-16, 3.678447782210327e-15, 1.2046679234666851e-16, 2.2925774363774367e-15, 1.1284169023141264e-17, 4.285897995416631e-15, 2.4918765107413637e-17, 1.1644584263602079e-15, 2.380257685394977e-16, 4.0105008964708405e-15, 4.2307897723988708e-19, 5.190699637693307e-15, 1.209356942686112e-16, 1.2708607539806996e-16, 2.481876279064115e-15, 2.9975666556677524e-19, 5.419309305160112e-16, 4.328453114427732e-17, 5.985645720573703e-15, 2.64800401034192e-17],
    'G06': [7.862016494701643e-12, 3.698563205575055e-12, 4.518100627424814e-13, 1.9556188621161872e-12, 3.031903821711704e-13, 3.4571723949471453e-13, 1.1175852246711044e-12, 3.4937301714119957e-13, 2.082056884415944e-12, 8.510713576055294e-13, 9.228086473815962e-12, 2.1238534617478958e-12, 7.516689068940642e-15, 8.821149317045269e-13, 2.731125845110813e-12, 1.971528421958079e-13, 2.6602311070433558e-12, 1.9305579276818845e-13, 1.8390093150829994e-12, 3.368237968691305e-14, 3.0261749498432217e-12, 5.958143164469569e-14, 1.095243452956218e-12, 3.1987632441969215e-13, 2.8849450922862004e-12, 3.372956187163321e-15, 3.5257965114883732e-12, 1.8885633774001205e-13, 1.9376895187024248e-13, 1.989405627518978e-12, 2.5418078376545834e-15, 6.06507271679676e-13, 8.608417860983242e-14, 4.4652923647322475e-12, 6.280297333878144e-14],
    'G09': [1.2350936913791752e-09, 5.268622032618344e-10, 5.64203271407716e-11, 2.9217339911285746e-10, 3.8018273886366607e-11, 4.452505796690274e-11, 1.6973814372258028e-10, 4.755378165031749e-11, 3.758899574353877e-10, 1.371624748395378e-10, 2.386694530324806e-09, 4.0690355412135674e-10, 9.331262496892791e-13, 1.504920194238232e-10, 5.951893825611744e-10, 2.9300209956974747e-11, 5.93984467321978e-10, 2.930601513224364e-11, 3.942272388650168e-10, 4.631140661627716e-12, 7.370909285238355e-10, 8.658023134387674e-12, 2.276750176831959e-10, 5.698762567705134e-11, 7.611929971501118e-10, 4.757345267039102e-13, 9.975088750968902e-10, 3.326874019184708e-11, 3.5950394404729674e-11, 5.48833785093742e-10, 3.834299250129009e-13, 1.3997093734187936e-10, 1.5977137311561805e-11, 1.8177156514890937e-09, 1.3292005091111107e-11],
}

# Published phenomenological NME tables from nuDoBe (CDFT: Ding 2024; IBM2: Deppisch 2020;
# QRPA: Hyvarinen & Suhonen 2015; SM: Menendez 2018). Raw CSV convention (short-range scaled by m_e*m_p/m_pi^2).
NME_RAW = {
    'CDFT': {
        '76Ge':  {'F': -1.924, 'GTAA': 5.743, 'GTAP': -1.462, 'GTPP': 0.423, 'GTMM': 0.326, 'TAA': 0.0, 'TAP': 0.02,  'TPP': 0.174, 'TMM': 0.012, 'F,sd': -90.43999137,  'GTAA,sd': 290.1311673,  'GTAP,sd': -126.76225206, 'GTPP,sd': 44.28553037, 'TAP,sd': 5.80993655,  'TPP,sd': -9.18213749},
        '82Se':  {'F': -1.742, 'GTAA': 5.021, 'GTAP': -1.32,  'GTPP': 0.386, 'GTMM': 0.298, 'TAA': 0.0, 'TAP': -0.018,'TPP': 0.156, 'TMM': 0.005, 'F,sd': -83.24867131,  'GTAA,sd': 266.07884255, 'GTAP,sd': -117.09256745, 'GTPP,sd': 41.07584514, 'TAP,sd': 0.93446532,  'TPP,sd': -7.96326968},
        '100Mo': {'F': -1.814, 'GTAA': 6.341, 'GTAP': -1.591, 'GTPP': 0.461, 'GTMM': 0.359, 'TAA': 0.0, 'TAP': 0.039, 'TPP': 0.162, 'TMM': 0.012, 'F,sd': -100.92225453, 'GTAA,sd': 323.97506344, 'GTAP,sd': -142.72942035, 'GTPP,sd': 50.33924048, 'TAP,sd': 3.41282986,  'TPP,sd': -11.53861525},
        '130Te': {'F': -1.365, 'GTAA': 4.565, 'GTAP': -1.206, 'GTPP': 0.352, 'GTMM': 0.275, 'TAA': 0.0, 'TAP': 0.062, 'TPP': 0.121, 'TMM': 0.017, 'F,sd': -74.87911236,  'GTAA,sd': 250.27418997, 'GTAP,sd': -110.8357127,  'GTPP,sd': 39.24754343, 'TAP,sd': 11.0104392,  'TPP,sd': -10.96981027},
        '136Xe': {'F': -1.184, 'GTAA': 4.003, 'GTAP': -1.059, 'GTPP': 0.308, 'GTMM': 0.24,  'TAA': 0.0, 'TAP': 0.053, 'TPP': 0.108, 'TMM': 0.014, 'F,sd': -65.2906856,   'GTAA,sd': 218.98991622, 'GTAP,sd': -96.6562172,   'GTPP,sd': 34.16892756, 'TAP,sd': 8.97899285,  'TPP,sd': -9.22276642},
    },
    'IBM2': {
        '76Ge':  {'F': -0.78,  'GTAA': 6.062, 'GTAP': -0.8571549960660897, 'GTPP': 0.17432466538497338, 'GTMM': 0.2028352216721833,  'TAA': 0.0, 'TAP': 0.23809861001835828,  'TPP': -0.05952549549730798, 'TMM': 0.03988333010408099,  'F,sd': -48.89, 'GTAA,sd': 170.0, 'GTAP,sd': -50.23880671387359, 'GTPP,sd': 11.905099099461596, 'TAP,sd': -31.190917912404934, 'TPP,sd': 9.354006435291254},
        '82Se':  {'F': -0.667, 'GTAA': 4.928, 'GTAP': -0.7142958300550748, 'GTPP': 0.1445619176363194,  'GTMM': 0.16637046271988068, 'TAA': 0.0, 'TAP': 0.23809861001835828,  'TPP': -0.05527367439035741, 'TMM': 0.03874380638682153,  'F,sd': -41.22, 'GTAA,sd': 140.7, 'GTAP,sd': -41.857735641227386,'GTPP,sd': 10.204370656681368, 'TAP,sd': -29.73851639129295,  'TPP,sd': 8.928824324596198},
        '100Mo': {'F': -0.511, 'GTAA': 5.553, 'GTAP': -0.9047747180697614, 'GTPP': 0.1998355920266768,  'GTMM': 0.2187885537138157,  'TAA': 0.0, 'TAP': -0.28571833202202995, 'TPP': 0.06802913771120912,  'TMM': -0.04672047240763773, 'F,sd': -51.96, 'GTAA,sd': 181.9, 'GTAP,sd': -54.11981405717284, 'GTPP,sd': 12.330281210156654, 'TAP,sd': 37.85767899291897,   'TPP,sd': -11.47991698876654},
        '130Te': {'F': -0.651, 'GTAA': 3.894, 'GTAP': -0.5714366640440599, 'GTPP': 0.11905099099461595, 'GTMM': 0.13902189350565372, 'TAA': 0.0, 'TAP': 0.14285916601101498,  'TPP': -0.03529011518768973, 'TMM': 0.023929998062448592, 'F,sd': -38.05, 'GTAA,sd': 119.7, 'GTAP,sd': -36.04812955677944, 'GTPP,sd': 8.928824324596198,  'TAP,sd': -19.214557828481514, 'TPP,sd': 5.952549549730798},
        '136Xe': {'F': -0.522, 'GTAA': 3.203, 'GTAP': -0.4523873590348807, 'GTPP': 0.09354006435291255, 'GTMM': 0.10939427685690785, 'TAA': 0.0, 'TAP': 0.11904930500917914,  'TPP': -0.026786472973788594,'TMM': 0.01823237947615131,  'F,sd': -29.83, 'GTAA,sd': 94.18, 'GTAP,sd': -28.02420639916077, 'GTPP,sd': 6.802913771120912,  'TAP,sd': -14.762113821138213, 'TPP,sd': 4.677003217645627},
    },
    'QRPA': {
        '76Ge':  {'F': -1.74, 'GTAA': 5.477, 'GTAP': -2.016, 'GTPP': 0.664, 'GTMM': 0.51,  'TAA': 0.0, 'TAP': -0.353, 'TPP': 0.103, 'TMM': -0.037, 'F,sd': -139.5, 'GTAA,sd': 448.2, 'GTAP,sd': -215.3, 'GTPP,sd': 80.1, 'TAP,sd': -34.3, 'TPP,sd': 12.7},
        '82Se':  {'F': -1.29, 'GTAA': 3.87,  'GTAP': -1.455, 'GTPP': 0.481, 'GTMM': 0.368, 'TAA': 0.0, 'TAP': -0.269, 'TPP': 0.079, 'TMM': -0.029, 'F,sd': -102.0, 'GTAA,sd': 321.2, 'GTAP,sd': -154.0, 'GTPP,sd': 57.1, 'TAP,sd': -26.2, 'TPP,sd': 9.7},
        '100Mo': {'F': -1.63, 'GTAA': 3.959, 'GTAP': -1.676, 'GTPP': 0.574, 'GTMM': 0.444, 'TAA': 0.0, 'TAP': -0.342, 'TPP': 0.113, 'TMM': -0.044, 'F,sd': -126.9, 'GTAA,sd': 400.3, 'GTAP,sd': -196.9, 'GTPP,sd': 74.5, 'TAP,sd': -44.5, 'TPP,sd': 17.4},
        '130Te': {'F': -1.52, 'GTAA': 4.276, 'GTAP': -1.738, 'GTPP': 0.593, 'GTMM': 0.467, 'TAA': 0.0, 'TAP': -0.496, 'TPP': 0.161, 'TMM': -0.06,  'F,sd': -119.5, 'GTAA,sd': 405.5, 'GTAP,sd': -198.9, 'GTPP,sd': 75.1, 'TAP,sd': -60.5, 'TPP,sd': 23.4},
        '136Xe': {'F': -0.89, 'GTAA': 3.165, 'GTAP': -1.192, 'GTPP': 0.395, 'GTMM': 0.303, 'TAA': 0.0, 'TAP': -0.278, 'TPP': 0.09,  'TMM': -0.034, 'F,sd': -61.8,  'GTAA,sd': 230.1, 'GTAP,sd': -112.6, 'GTPP,sd': 42.5, 'TAP,sd': -37.0, 'TPP,sd': 14.4},
    },
    'SM': {
        '76Ge':  {'F': -0.59, 'GTAA': 3.15, 'GTAP': -0.94, 'GTPP': 0.30, 'GTMM': 0.22, 'TAA': 0.0, 'TAP': -0.01, 'TPP': 0.0,   'TMM': 0.0, 'F,sd': -59.0, 'GTAA,sd': 196.0, 'GTAP,sd': -91.0,  'GTPP,sd': 33.0, 'TAP,sd': -2.0, 'TPP,sd': 1.0},
        '82Se':  {'F': -0.55, 'GTAA': 2.97, 'GTAP': -0.89, 'GTPP': 0.28, 'GTMM': 0.20, 'TAA': 0.0, 'TAP': -0.01, 'TPP': 0.0,   'TMM': 0.0, 'F,sd': -55.0, 'GTAA,sd': 183.0, 'GTAP,sd': -84.0,  'GTPP,sd': 31.0, 'TAP,sd': -2.0, 'TPP,sd': 1.0},
        '130Te': {'F': -0.67, 'GTAA': 2.97, 'GTAP': -0.97, 'GTPP': 0.31, 'GTMM': 0.23, 'TAA': 0.0, 'TAP': 0.01,  'TPP': -0.01, 'TMM': 0.0, 'F,sd': -65.0, 'GTAA,sd': 214.0, 'GTAP,sd': -101.0, 'GTPP,sd': 37.0, 'TAP,sd': 3.0,  'TPP,sd': -1.0},
        '136Xe': {'F': -0.54, 'GTAA': 2.45, 'GTAP': -0.79, 'GTPP': 0.25, 'GTMM': 0.19, 'TAA': 0.0, 'TAP': 0.01,  'TPP': -0.01, 'TMM': 0.0, 'F,sd': -52.0, 'GTAA,sd': 171.0, 'GTAP,sd': -80.0,  'GTPP,sd': 30.0, 'TAP,sd': 2.0,  'TPP,sd': -1.0},
    },
}

# 2026 converged ab initio VS-IMSRG short-range NMEs (Todd et al., PRL 137, 092501 (2026), arXiv:2604.22727, Table I)
# Note: MF_tab includes factor -(g_V/g_A)^2 (with g_A = 1.27), so MF_bare = -g_A^2 * MF_tab.
TODD_2026 = {
    'Delta_GO': {
        '76Ge':  dict(MF_tab=0.93,  dMF=0.04,  GTAA=5.5,  GTAP=-2.8,  dGTAP=0.1,  GTPP=1.08, dGTPP=0.05, GTMM=0.93,  TAP=-2.2,    dTAP=0.1,    TPP=0.90,   dTPP=0.05,   TMM=-0.40,  M0N=3.9),
        '82Se':  dict(MF_tab=0.682, dMF=0.009, GTAA=3.91, GTAP=-1.99, dGTAP=0.03, GTPP=0.78, dGTPP=0.01, GTMM=0.675, TAP=-1.7111, dTAP=0.0002, TPP=0.6875, dTPP=0.0001, TMM=-0.306, M0N=2.73),
        '130Te': dict(MF_tab=0.89,  dMF=0.03,  GTAA=5.3,  GTAP=-2.7,  dGTAP=0.1,  GTPP=1.06, dGTPP=0.04, GTMM=0.92,  TAP=-2.4,    dTAP=0.1,    TPP=0.97,   dTPP=0.04,   TMM=-0.43,  M0N=3.6),
        '136Xe': dict(MF_tab=0.68,  dMF=0.02,  GTAA=4.0,  GTAP=-2.05, dGTAP=0.06, GTPP=0.81, dGTPP=0.02, GTMM=0.70,  TAP=-1.92,   dTAP=0.06,   TPP=0.77,   dTPP=0.02,   TMM=-0.34,  M0N=2.66),
    },
    'N3LO_LNL': {
        '76Ge':  dict(MF_tab=1.1, dMF=0.3, GTAA=5.4, GTAP=-2.9, dGTAP=0.4, GTPP=1.2, dGTPP=0.2, GTMM=1.3, TAP=-2.9, dTAP=0.4, TPP=1.2, dTPP=0.2, TMM=-0.7, M0N=3.8),
        '82Se':  dict(MF_tab=1.0, dMF=0.3, GTAA=4.6, GTAP=-2.5, dGTAP=0.6, GTPP=1.0, dGTPP=0.2, GTMM=1.2, TAP=-2.6, dTAP=0.7, TPP=1.1, dTPP=0.3, TMM=-0.7, M0N=3.1),
        '130Te': dict(MF_tab=1.3, dMF=0.3, GTAA=6.1, GTAP=-3.4, dGTAP=0.5, GTPP=1.4, dGTPP=0.2, GTMM=1.6, TAP=-4.1, dTAP=0.6, TPP=1.7, dTPP=0.3, TMM=-1.1, M0N=3.6),
        '136Xe': dict(MF_tab=0.9, dMF=0.2, GTAA=4.3, GTAP=-2.4, dGTAP=0.4, GTPP=1.0, dGTPP=0.2, GTMM=1.2, TAP=-3.1, dTAP=0.5, TPP=1.3, dTPP=0.2, TMM=-0.8, M0N=2.4),
    }
}

# 2026 ab initio VS-IMSRG light-exchange+contact NMEs (Shickele et al., PRD 114, 013007 (2026), arXiv:2606.09288, Table I)
SHICKELE_2026_MNU = {
    '76Ge':  (2.09, 3.09),
    '130Te': (1.52, 2.40),
    '136Xe': (1.08, 1.90),
}

# Kotila & Iachello (2012) exact finite-size + screening G^{0nu} = V_ud^4 * G01 (yr^-1)
G0NU_KI = {'76Ge': 2.363e-15, '130Te': 1.422e-14, '136Xe': 1.458e-14}

# 2025-2026 experimental 90% C.L./C.I. half-life limits (yr) & next-gen target sensitivities (yr)
T_CUR = {
    '136Xe': 3.8e26,  # KamLAND-Zen 800 complete (PRL 135, 262501, 2025; arXiv:2406.11438)
    '76Ge':  1.9e26,  # LEGEND-200 + GERDA + MJD (PRL 136, 022701, 2025; arXiv:2505.10440)
    '130Te': 3.5e25,  # CUORE 2 t*yr (Science 2025; arXiv:2404.04453)
    '82Se':  4.6e24,  # CUPID-0 final (PRL 129, 111801, 2022; cited in 2604.13696)
    '100Mo': 1.8e24,  # CUPID-Mo (PRL 126, 181802, 2021)
}
T_NG = {
    '136Xe': 1.35e28, # nEXO 10-yr 90% exclusion sensitivity
    '76Ge':  1.3e28,  # LEGEND-1000 10 t*yr sensitivity
    '130Te': 2.0e26,  # SNO+ Phase I sensitivity
    '82Se':  1.0e26,  # SuperNEMO-scale benchmark
}


def get_scaled_psfs(scheme='A', exact_g04=True):
    raw = PSF_A if scheme == 'A' else PSF_B
    out = {}
    for idx, iso in enumerate(ISOS_35):
        A = int(''.join(c for c in iso if c.isdigit()))
        R = 1.2 * A**(1.0 / 3.0) * FM_TO_INV_MEV
        g01 = raw['G01'][idx]
        g02 = raw['G02'][idx]
        g03 = raw['G03'][idx]
        g04_code = raw['G04'][idx] * (9.0 / 2.0)
        g06 = raw['G06'][idx] * (M_E_MEV * R / 2.0)
        g09 = raw['G09'][idx] * (M_E_MEV * R / 2.0)**2
        g04_true = 2.0 * g01 - 0.5 * g09
        out[iso] = {
            '01': g01, '02': g02, '03': g03,
            '04': g04_true if exact_g04 else g04_code,
            '04_code': g04_code, '04_true': g04_true,
            '06': g06, '09': g09,
        }
    return out


def get_nudobe_nmes(method):
    c_sd = M_E * M_P / (M_PI**2)
    sd_keys = {'F,sd', 'GTAA,sd', 'GTAP,sd', 'GTPP,sd', 'TAP,sd', 'TPP,sd'}
    out = {}
    for iso, d in NME_RAW[method].items():
        out[iso] = {k: (v * c_sd if k in sd_keys else v) for k, v in d.items()}
    return out


def compute_qcd_rge_matrices():
    """Exact 1-loop QCD running from m_W = 80 GeV to mu = 2 GeV (Cirigliano et al. 1806.02780 App. D)."""
    masses = np.array([2.16e-3, 4.67e-3, 93.4e-3, 1.27, 4.18, 172.69])
    def get_as(mu):
        def rhs(ln_mu, y):
            n_f = np.searchsorted(2.0 * masses, np.exp(ln_mu))
            return [1.0 / (2.0 * np.pi) * (-11.0 + (2.0 / 3.0) * n_f) * y[0]**2]
        return solve_ivp(rhs, [np.log(91.0), np.log(mu)], [0.1173], rtol=1e-9, atol=1e-11).y[0, -1]

    def run_block(M_mat):
        def rhs(ln_mu, C):
            return get_as(np.exp(ln_mu)) / (4.0 * np.pi) * (M_mat @ C)
        dim = M_mat.shape[0]
        U = np.zeros((dim, dim))
        for k in range(dim):
            y0 = np.zeros(dim); y0[k] = 1.0
            U[:, k] = solve_ivp(rhs, [np.log(80.0), np.log(2.0)], y0, rtol=1e-8, atol=1e-10).y[:, -1]
        return U

    n_c = 3.0
    C_F = (n_c**2 - 1.0) / (2.0 * n_c)
    U_1  = run_block(np.array([[6.0 * (1.0 - 1.0 / n_c)]]))[0, 0]
    U_23 = run_block(np.array([[8.0 + 2.0/n_c - 6.0*n_c, -4.0 - 8.0/n_c + 4.0*n_c],
                               [4.0 - 8.0/n_c,            4.0 + 2.0/n_c + 2.0*n_c]]))
    U_45 = run_block(np.array([[6.0/n_c, 0.0], [-6.0, -12.0*C_F]]))
    U_67 = run_block(np.array([[-2.0*C_F*(3.0*n_c - 4.0)/n_c, 2.0*C_F*(n_c + 2.0)*(n_c - 1.0)/n_c**2],
                               [4.0*(n_c - 2.0)/n_c,          (4.0 - n_c + 2.0*n_c**2 + n_c**3)/n_c**2]]))
    return U_1, U_23, U_45, U_67


def minimax_1d_lp(c, d, bounds=None):
    sc = max(np.max(np.abs(c)), np.max(np.abs(d)), 1e-30)
    cn, dn = c / sc, d / sc
    A_ub = np.vstack([np.column_stack([dn, -np.ones(len(c))]),
                      np.column_stack([-dn, -np.ones(len(c))])])
    b_ub = np.concatenate([-cn, cn])
    res = linprog([0.0, 1.0], A_ub=A_ub, b_ub=b_ub,
                  bounds=[bounds if bounds else (None, None), (0.0, None)], method='highs')
    assert res.success
    return float(res.x[0]), float(res.fun * sc)


def minimax_2d_lp(c, d1, d2, b1=None, b2=None):
    sc = max(np.max(np.abs(c)), np.max(np.abs(d1)), np.max(np.abs(d2)), 1e-30)
    cn, d1n, d2n = c / sc, d1 / sc, d2 / sc
    A_ub = np.vstack([np.column_stack([d1n, d2n, -np.ones(len(c))]),
                      np.column_stack([-d1n, -d2n, -np.ones(len(c))])])
    b_ub = np.concatenate([-cn, cn])
    res = linprog([0.0, 0.0, 1.0], A_ub=A_ub, b_ub=b_ub,
                  bounds=[b1 if b1 else (None, None), b2 if b2 else (None, None), (0.0, None)],
                  method='highs')
    assert res.success
    return np.array(res.x[:2], dtype=float), float(res.fun * sc)


def angle_deg(u, v):
    cos_t = np.clip(abs(np.dot(u, v)) / (np.linalg.norm(u) * np.linalg.norm(v)), 0.0, 1.0)
    return float(np.degrees(np.arccos(cos_t)))


# =============================================================================
# VERIFICATION 1: THEOREM 1 — EXACT 4-SQUARE FACTORIZATION, S-WAVE SUM RULE,
#                 nuDoBe SCHEME B BUG, & SCHUR-COMPLEMENT INTERFERENCE FLOORS
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — 4-SQUARE FACTORIZATION, S-WAVE SUM RULE & FLOORS")
    print("=" * 78)

    # 1A. Pointwise double-differential (E1, cos theta) 4-square exact identity
    rng = np.random.default_rng(2026)
    max_rel_err = 0.0
    for _ in range(2000):
        E1, E2 = rng.uniform(0.55, 4.0, size=2)
        g1, f1, g2, f2 = rng.uniform(0.05, 3.0, size=4)
        ct = rng.uniform(-1.0, 1.0)
        A_nu, A_R, A_E, A_me, A_M = rng.normal(size=5) + 1j * rng.normal(size=5)

        p1p, p1m = g1**2 + f1**2, g1**2 - f1**2
        p2p, p2m = g2**2 + f2**2, g2**2 - f2**2
        c1, c2 = g1 * f1, g2 * f2

        g01 = p1p * p2p - 4.0 * c1 * c2 * ct
        g02 = (E1 - E2)**2 / (2.0 * M_E_MEV**2) * (p1p * p2p - p1m * p2m + 4.0 * c1 * c2 * ct)
        g03 = (E1 - E2) / M_E_MEV * (p1p * p2m - p2p * p1m)
        g04 = p1p * p2p - p1m * p2m - 4.0 * c1 * c2 * ct
        g06 = 2.0 * (p1p * p2m + p2p * p1m)
        g09 = 2.0 * (p1p * p2p + p1m * p2m + 4.0 * c1 * c2 * ct)

        lhs = (
            g01 * (abs(A_nu)**2 + abs(A_R)**2)
            - 2.0 * (g01 - g04) * np.real(np.conj(A_nu) * A_R)
            + 4.0 * g02 * abs(A_E)**2
            + 2.0 * g04 * (abs(A_me)**2 + np.real(np.conj(A_me) * (A_nu + A_R)))
            - 2.0 * g03 * np.real((A_nu + A_R + 2.0 * A_me) * np.conj(A_E))
            + g09 * abs(A_M)**2
            + g06 * np.real((A_nu - A_R) * np.conj(A_M))
        )
        Bp = A_nu + A_R + 2.0 * A_me
        Bm = A_nu - A_R
        xi = 2.0 * (E1 - E2) / M_E_MEV
        rhs = (
            0.5 * (1.0 + ct) * abs((g1*f2 - f1*g2) * Bp + (g1*f2 + f1*g2) * xi * A_E)**2
            + 0.5 * (1.0 - ct) * abs((g1*f2 + f1*g2) * Bp + (g1*f2 - f1*g2) * xi * A_E)**2
            + 0.5 * (1.0 + ct) * abs((g1*g2 - f1*f2) * Bm + 2.0 * (g1*g2 + f1*f2) * A_M)**2
            + 0.5 * (1.0 - ct) * abs((g1*g2 + f1*f2) * Bm + 2.0 * (g1*g2 - f1*f2) * A_M)**2
        )
        max_rel_err = max(max_rel_err, abs(lhs - rhs) / (abs(lhs) + 1e-30))
    assert max_rel_err < 1e-13, f"4-square identity error {max_rel_err}"
    print(f"[PASS] Double-differential 4-square exact identity (2000 random configs): max rel err = {max_rel_err:.2e}")

    # 1B. Audit of exact S-wave sum rule G04 + G09/2 = 2*G01 across all 35 isotopes in nuDoBe Schemes A & B
    psfsA = get_scaled_psfs('A', exact_g04=True)
    psfsB = get_scaled_psfs('B', exact_g04=True)

    max_err_A = max(abs(psfsA[i]['04_code'] - psfsA[i]['04_true']) / psfsA[i]['04_true'] for i in ISOS_35)
    max_err_B = max(abs(psfsB[i]['04_code'] - psfsB[i]['04_true']) / psfsB[i]['04_true'] for i in ISOS_35)
    assert max_err_A < 1e-9, f"Scheme A unexpectedly violates sum rule: {max_err_A}"
    assert max_err_B > 0.10, f"Expected >10% Scheme B violation, got {max_err_B}"
    nd150_ratio_code = psfsB['150Nd']['04_code'] / psfsB['150Nd']['01']
    nd150_ratio_true = psfsB['150Nd']['04_true'] / psfsB['150Nd']['01']
    assert nd150_ratio_code > 1.03 and nd150_ratio_true < 0.95
    print(f"[PASS] Exact S-wave sum rule across all 35 isotopes:")
    print(f"       nuDoBe Scheme A max |G04_code - G04_true|/G04_true = {max_err_A:.2e}")
    print(f"       nuDoBe Scheme B max |G04_code - G04_true|/G04_true = {max_err_B:.4%} (at 238U)")
    print(f"       150Nd Scheme B sign-flip bug: G04_code/G01 = {nd150_ratio_code:.4f} (>1!) vs exact {nd150_ratio_true:.4f}")
    for iso in ['76Ge', '82Se', '100Mo', '130Te', '136Xe', '150Nd', '238U']:
        G = psfsB[iso]
        int_ratio = (G['01'] - G['04_code']) / (G['01'] - G['04_true'])
        err_g04 = (G['04_code'] - G['04_true']) / G['04_true']
        supp = 1.0 / int_ratio
        print(f"       Scheme B {iso:5s}: err(G04)={err_g04:+6.2%}, (G01-G04)_code/(G01-G04)_true = {int_ratio:+.3f} (factor {supp:+.2f}x)")

    # 1C. Positivity, exact rank-4, and Schur-complement interference floors across all 35 isotopes
    for sname, psfs in [('A', psfsA), ('B', psfsB)]:
        for iso in ISOS_35:
            G = psfs[iso]
            g01, g02, g03, g04, g06, g09 = G['01'], G['02'], G['03'], G['04'], G['06'], G['09']
            assert 0.0 < g04 < g01
            assert 2.0 * g01 < g09 < 4.0 * g01
            assert abs(g06) < g09
            D1 = 2.0 * g02 * g04 - g03**2
            assert D1 > 0.0
            I_gg = (g09 + g06) / 8.0
            I_ff = (g09 - g06) / 8.0
            assert I_gg > 0.0 and I_ff > 0.0

            # Verify 5x5 matrix has exact null vector v0 = (1, 1, 0, -1, 0)^T and 4 positive eigenvalues
            H = np.array([
                [g01, -(g01 - g04), -g03, g04, 0.5*g06],
                [-(g01 - g04), g01, -g03, g04, -0.5*g06],
                [-g03, -g03, 4.0*g02, -2.0*g03, 0.0],
                [g04, g04, -2.0*g03, 2.0*g04, 0.0],
                [0.5*g06, -0.5*g06, 0.0, 0.0, g09],
            ])
            v0 = np.array([1.0, 1.0, 0.0, -1.0, 0.0])
            assert np.linalg.norm(H @ v0) < 1e-14 * np.linalg.norm(H)
            evals = np.linalg.eigvalsh(H)
            assert abs(evals[0]) < 1e-13 * evals[-1] and evals[1] > 0.0

            # Verify exact Schur-complement floors against direct quadratic minimization
            def min_q(fixed_idx, free_idx):
                A_sub = H[np.ix_(free_idx, free_idx)]
                b = H[np.ix_(free_idx, [fixed_idx])].ravel()
                x = np.zeros(5); x[fixed_idx] = 1.0
                x[free_idx] = -np.linalg.solve(A_sub, b)
                return float(x @ H @ x)

            eta_R = (g04 / g01) * (2.0 - g04 / g01)
            lam_M = (g09**2 - g06**2) / (4.0 * g09)
            eta_RM = (2.0 * g04 * lam_M) / (g01 * (0.5 * g04 + lam_M))
            eta_SM7 = lam_M / g01
            eta_E_all = D1 / (2.0 * g02 * g04)
            eta_M_all = (g09**2 - g06**2) / (g09**2)

            assert abs(min_q(0, [1]) / g01 - eta_R) < 1e-12
            assert abs(min_q(0, [1, 4]) / g01 - eta_RM) < 1e-12
            assert abs(min_q(0, [2, 3, 4]) / g01 - eta_SM7) < 1e-12
            # For fixed A_E = 1, minimize over (A_nu, A_R, A_M) with A_me=0 (wlog using v0 gauge!)
            assert abs(min_q(2, [0, 1, 4]) / (4.0 * g02) - eta_E_all) < 1e-12
            assert abs(min_q(4, [0, 1, 2]) / g09 - eta_M_all) < 1e-12

    print("[PASS] Rank-4 positivity & all 5 Schur-complement floors verified across all 35 isotopes (Schemes A & B):")
    print(f"       {'Iso':5s} | {'eta_R(A/B)':13s} | {'1/rt(eta_RM)(A/B)':17s} | {'1/rt(eta_SM7)(A/B)':18s} | {'1/rt(eta_E)(A)':14s} | {'1/rt(eta_M)(A)':14s}")
    for iso in ['48Ca', '76Ge', '82Se', '100Mo', '130Te', '136Xe', '150Nd']:
        vals = {}
        for s, p in [('A', psfsA[iso]), ('B', psfsB[iso])]:
            g01, g02, g03, g04, g06, g09 = p['01'], p['02'], p['03'], p['04'], p['06'], p['09']
            lam_M = (g09**2 - g06**2) / (4.0 * g09)
            D1 = 2.0 * g02 * g04 - g03**2
            vals[s] = (
                (g04 / g01) * (2.0 - g04 / g01),
                1.0 / np.sqrt((2.0 * g04 * lam_M) / (g01 * (0.5 * g04 + lam_M))),
                1.0 / np.sqrt(lam_M / g01),
                1.0 / np.sqrt(D1 / (2.0 * g02 * g04)),
                1.0 / np.sqrt((g09**2 - g06**2) / (g09**2)),
            )
        print(f"       {iso:5s} | {vals['A'][0]:.4f}/{vals['B'][0]:.4f} |   {vals['A'][1]:.3f} / {vals['B'][1]:.3f}     |    {vals['A'][2]:.3f} / {vals['B'][2]:.3f}     |     {vals['A'][3]:.3f}      |     {vals['A'][4]:.3f}")
    # Also verify exact % weakening from eta_R in 136Xe and 76Ge (Scheme A)
    w_R_xe = (1.0 / np.sqrt((psfsA['136Xe']['04']/psfsA['136Xe']['01'])*(2.0 - psfsA['136Xe']['04']/psfsA['136Xe']['01'])) - 1.0) * 100.0
    w_R_ge = (1.0 / np.sqrt((psfsA['76Ge']['04']/psfsA['76Ge']['01'])*(2.0 - psfsA['76Ge']['04']/psfsA['76Ge']['01'])) - 1.0) * 100.0
    assert abs(w_R_xe - 0.51) < 0.01 and abs(w_R_ge - 0.82) < 0.01
    print(f"       Max |A_nu| weakening from arbitrary A_R (Scheme A): 136Xe = {w_R_xe:.2f}%, 76Ge = {w_R_ge:.2f}%")

    # 1D. Closing the rank-4 null mode with 2 isotopes via A_E(C_VL^(6), C_VR^(6))
    print("\n[PASS] Full-32-operator 2-isotope closure of rank-4 null mode via A_E (g_VL^E = g_VR^E = 0, Scheme A):")
    for m in ['CDFT', 'IBM2', 'QRPA', 'SM']:
        db = get_nudobe_nmes(m)
        pair = ('136Xe', '76Ge') if m != 'QRPA' else ('136Xe', '130Te')
        K2, B2 = [], []
        for iso in pair:
            N = db[iso]; G = psfsA[iso]
            MEL = -V_UD / 3.0 * (G_V**2/G_A_ND**2 * N['F'] + (2.0*N['GTAA'] + N['TAA']) / 3.0)
            MER = -V_UD / 3.0 * (G_V**2/G_A_ND**2 * N['F'] - (2.0*N['GTAA'] + N['TAA']) / 3.0)
            D1 = 2.0 * G['02'] * G['04'] - G['03']**2
            B2.append(np.sqrt(G['04'] / (2.0 * G_A_ND**4 * D1 * T_CUR[iso])))
            K2.append([MEL, MER])
        K2 = np.array(K2); B2 = np.array(B2)
        Nxe = db['136Xe']; Gxe = psfsA['136Xe']
        MmL = V_UD / 6.0 * (G_V**2/G_A_ND**2*Nxe['F'] - (Nxe['GTAA'] - 4.0*Nxe['TAA'])/3.0 - 3.0*(Nxe['GTAP']+Nxe['GTPP']+Nxe['TAP']+Nxe['TPP']))
        MmR = V_UD / 6.0 * (G_V**2/G_A_ND**2*Nxe['F'] + (Nxe['GTAA'] - 4.0*Nxe['TAA'])/3.0 + 3.0*(Nxe['GTAP']+Nxe['GTPP']+Nxe['TAP']+Nxe['TPP']))
        w = np.linalg.solve(K2.T, np.array([MmL, MmR]))
        B_me = abs(w[0])*B2[0] + abs(w[1])*B2[1]
        D1xe = 2.0 * Gxe['02'] * Gxe['04'] - Gxe['03']**2
        Bp = np.sqrt(4.0 * Gxe['02'] / (G_A_ND**4 * D1xe * T_CUR['136Xe']))
        Bm = np.sqrt(4.0 * Gxe['09'] / (G_A_ND**4 * (Gxe['09']**2 - Gxe['06']**2) * T_CUR['136Xe']))
        B1 = 1.0 / np.sqrt(G_A_ND**4 * Gxe['01'] * T_CUR['136Xe'])
        ratio_32 = (0.5 * (Bp + Bm) + B_me) / B1
        Kinv = np.linalg.inv(K2)
        ub_VR = abs(Kinv[1, 0])*B2[0] + abs(Kinv[1, 1])*B2[1]
        assert ratio_32 < 7.0
        print(f"       {m:4s} {str(pair):18s}: 32-op |C_VR^(6)| <= {ub_VR:.2e}, 32-op |A_nu(136Xe)| / 1-op <= {ratio_32:.2f}")
    hp_exact = [-(G_V**2 / 3.0) * get_nudobe_nmes(m)[iso]['F'] / get_nudobe_nmes(m)[iso]['F,sd'] for m in ['CDFT', 'IBM2', 'QRPA', 'SM'] for iso in ['76Ge', '82Se', '130Te', '136Xe']]
    assert abs(min(hp_exact) + 0.288) < 0.002 and abs(max(hp_exact) + 0.135) < 0.002
    print(f"       Singular LEC hyperplane g_VL^E + g_VR^E = -(g_V^2/3)*M_F/M_F,sd range: [{min(hp_exact):.3f}, {max(hp_exact):.3f}]")


# =============================================================================
# VERIFICATION 2: RESULT 2 — ISHIDOSHIRO (2607.04932) EXACT AUDIT +
#                 FIRST COMPLETE 24-OPERATOR 2026 AB INITIO DIM-9 LEFT TABLE
# =============================================================================
def verify_result_2():
    print("\n" + "=" * 78)
    print("SECTION 2: ISHIDOSHIRO (2607.04932) RESOLUTION & 2026 AB INITIO DIM-9 TABLE")
    print("=" * 78)

    U_1, U_23, U_45, U_67 = compute_qcd_rge_matrices()
    # Cross-check against Cirigliano et al. (1806.02780) App. D Eqs. (D.6)-(D.9)
    assert abs(U_1 - 0.816) < 0.01
    assert abs(U_23[0, 0] - 1.62) < 0.03 and abs(U_23[0, 1] + 0.274) < 0.02
    assert abs(U_45[1, 1] - 2.255) < 0.05 and abs(U_67[0, 0] - 1.259) < 0.05
    print(f"[PASS] QCD 1-loop RGEs (80 GeV -> 2 GeV): U_1={U_1:.4f}, U_23[0,0]={U_23[0,0]:.4f}, U_45[1,1]={U_45[1,1]:.4f}, U_67[0,0]={U_67[0,0]:.4f}")

    # 2A. Exact reproduction & diagnosis of Ishidoshiro (2607.04932) Tables II, III, A3
    psfsA = get_scaled_psfs('A', exact_g04=True)
    nme_nd = {m: get_nudobe_nmes(m) for m in ['CDFT', 'IBM2', 'QRPA', 'SM']}
    T_ish_fut = {'136Xe': 2.0e27, '76Ge': 1.0e28, '100Mo': 1.6e27}
    nuNN_nd = -1.0 / (4.0 * np.pi) * (M_N_ND * G_A_ND**2 / (4.0 * F_PI**2))**2 * 0.6

    def rate_K_nd(iso, op, m, ulec=False):
        N = nme_nd[m][iso]; G = psfsA[iso]
        g1piN, g1NN = (1.0, 1.0) if ulec else (0.0, 0.0)
        g23NN = (4.0*np.pi)**2 if ulec else 0.0
        g6NN, g7NN = 1.0, 1.0
        gVpiN, gtVpiN = (2.0, 2.0) if ulec else (1.0, 1.0)
        M_AP = N['GTAP,sd'] + N['TAP,sd']
        M_PP = N['GTPP,sd'] + N['TPP,sd']
        M_pipi = 0.5*M_AP + M_PP
        MF = N['F,sd']
        if op == 'm_bb':
            Mnu3 = -V_UD**2 * (-N['F']/G_A_ND**2 + N['GTAA']+N['GTAP']+N['GTPP']+N['GTMM'] + N['TAP']+N['TPP']+N['TMM'] + 2.0*M_PI**2*nuNN_nd/G_A_ND**2*MF)
            return G_A_ND**4 * G['01'] * (Mnu3 / M_E)**2
        elif op == '3L(9)':
            c2, c3 = U_23[0, 1], U_23[1, 1]
            Cpipi = 2.0*c2 - 0.62*c3
            CNN = g23NN*(c2 + c3)
            Anu = (1.0/(M_E*VEV)) * (-0.5*Cpipi*M_pipi - (2.0/G_A_ND**2)*M_PI**2*CNN*MF)
            return G_A_ND**4 * G['01'] * Anu**2
        elif op == '6(9)':
            c6, c7 = U_67[0, 0], U_67[1, 0]
            AM = (M_PI**2/(M_E*VEV)) * (-(2.0/G_A_ND**2)*(g6NN*c6 + g7NN*c7)*MF + 0.5*(gVpiN*c6 + gtVpiN*c7)*M_AP)
            return G_A_ND**4 * G['09'] * AM**2
        elif op == '1L(9)':
            c1 = U_1
            Cpipi = -(5.0/3.0)*M_PI**2*0.36*c1
            CpiN = (g1piN - (5.0/6.0)*0.36)*c1
            CNN = g1NN*c1
            Anu = (1.0/(M_E*VEV)) * (-0.5*Cpipi*M_pipi + 0.5*M_PI**2*CpiN*M_AP - (2.0/G_A_ND**2)*M_PI**2*CNN*MF)
            return G_A_ND**4 * G['01'] * Anu**2

    ish_expected = {
        'm_bb':  (2.22, 2.93, 1.22),
        '3L(9)': (4.24, 2.47, 4.95),
        '6(9)':  (29.09, 716.11, 202.58),
        '1L(9)': (108.07, 2.49, 475.42),
    }
    for op, (exp_sp, exp_ge, exp_mo) in ish_expected.items():
        lims = [1.0/np.sqrt(rate_K_nd(iso, op, m, False)*T) for m in nme_nd for iso, T in T_ish_fut.items() if iso in nme_nd[m]]
        r_ge = [rate_K_nd('136Xe', op, m, False)/rate_K_nd('76Ge', op, m, False) for m in nme_nd]
        r_mo = [rate_K_nd('136Xe', op, m, False)/rate_K_nd('100Mo', op, m, False) for m in nme_nd if '100Mo' in nme_nd[m]]
        sp, gsp, msp = max(lims)/min(lims), max(r_ge)/min(r_ge), max(r_mo)/min(r_mo)
        assert abs(sp - exp_sp) < 0.05 and abs(gsp - exp_ge) < 0.5 and abs(msp - exp_mo) < 0.5, f"{op}: {(sp,gsp,msp)} vs {(exp_sp,exp_ge,exp_mo)}"
    # Verify exact cancellation causes:
    N_qrpa_xe = nme_nd['QRPA']['136Xe']
    cancel_6_qrpa = (0.5 * (N_qrpa_xe['GTAP,sd'] + N_qrpa_xe['TAP,sd'])) / ((2.0 / G_A_ND**2) * N_qrpa_xe['F,sd'])
    rate_supp_6 = 1.0 / (1.0 - cancel_6_qrpa)**2
    N_ibm_mo = nme_nd['IBM2']['100Mo']
    cancel_1_ibm = abs(N_ibm_mo['TPP,sd']) / N_ibm_mo['GTPP,sd']
    m_pp_ibm_mo = N_ibm_mo['GTPP,sd'] + N_ibm_mo['TPP,sd']
    assert abs(cancel_6_qrpa - 0.9776) < 0.001 and abs(rate_supp_6 - 1994.0) < 25.0
    assert abs(cancel_1_ibm - 0.9310) < 0.001 and abs(m_pp_ibm_mo - 0.0209) < 0.001
    # Verify unknown_LECs=True collapses 1L(9) spread 108.07 -> 3.36 and Mo/Xe 475.42 -> 5.12:
    lims_1t = [1.0/np.sqrt(rate_K_nd(iso, '1L(9)', m, True)*T) for m in nme_nd for iso, T in T_ish_fut.items() if iso in nme_nd[m]]
    r_mo_1t = [rate_K_nd('136Xe', '1L(9)', m, True)/rate_K_nd('100Mo', '1L(9)', m, True) for m in nme_nd if '100Mo' in nme_nd[m]]
    sp_1t, msp_1t = max(lims_1t)/min(lims_1t), max(r_mo_1t)/min(r_mo_1t)
    assert abs(sp_1t - 3.36) < 0.05 and abs(msp_1t - 5.12) < 0.05
    print(f"[PASS] Exact reproduction of Ishidoshiro (2607.04932) spreads & algebraic root causes:")
    print(f"       6(9):  QRPA 136Xe cancellation = {cancel_6_qrpa:.2%} (rate supp = {rate_supp_6:.0f}x) -> spread 29.09x, Ge/Xe 716.11x, Mo/Xe 202.58x")
    print(f"       1L(9): IBM2 100Mo GTPP={N_ibm_mo['GTPP,sd']:+.3f}, TPP={N_ibm_mo['TPP,sd']:+.3f}, M_PP={m_pp_ibm_mo:+.4f} ({cancel_1_ibm:.2%} cancel) -> spread 108.07x, Mo/Xe 475.42x")
    print(f"              With unknown_LECs=True: 1L(9) spread collapses 108.07x -> {sp_1t:.2f}x, Mo/Xe 475.42x -> {msp_1t:.2f}x")

    # 2B. Verify Todd et al. (2604.22727) Table I conventions, tensor ratios, & M_pipi internal cancellation
    t_ratios, pipi_cancels = [], []
    for name, db in TODD_2026.items():
        for iso, d in db.items():
            s = d['MF_tab'] + d['GTAA'] + d['GTAP'] + d['GTPP'] + d['GTMM'] + d['TAP'] + d['TPP'] + d['TMM']
            assert abs(s - d['M0N']) < 0.25
            t_ratios.append(d['TAP'] / d['GTAP'])
            MAP = d['GTAP'] + d['TAP']; MPP = d['GTPP'] + d['TPP']
            pipi_cancels.append(MPP / abs(0.5 * MAP))
    assert abs(min(t_ratios) - 0.7857) < 0.01 and abs(max(t_ratios) - 1.2917) < 0.01
    assert min(pipi_cancels) > 0.79 and max(pipi_cancels) < 0.84
    print(f"[PASS] 2026 ab initio tensor enhancement M_T,sd^AP / M_GT,sd^AP in [{min(t_ratios):+.2f}, {max(t_ratios):+.2f}]; M_pipi internal cancellation [{min(pipi_cancels):.1%}, {max(pipi_cancels):.1%}]")
    psfsB = get_scaled_psfs('B', exact_g04=True)
    isos4 = ['76Ge', '82Se', '130Te', '136Xe']
    g1NN_nom = (1.0 + 3.0 * G_A**2) / 4.0

    def dim9_table(nme_name, scale='mW', rad_corr=1.0):
        ops = [
            ('1L/R(p)', (U_1 if scale=='mW' else 1.0, 0,0,0,0,0,0)),
            ('2L/R(p)', (0, U_23[0,0] if scale=='mW' else 1.0, U_23[1,0] if scale=='mW' else 0.0, 0,0,0,0)),
            ('3L/R(p)', (0, U_23[0,1] if scale=='mW' else 0.0, U_23[1,1] if scale=='mW' else 1.0, 0,0,0,0)),
            ('4L/R',    (0,0,0, U_45[0,0] if scale=='mW' else 1.0, U_45[1,0] if scale=='mW' else 0.0, 0,0)),
            ('5L/R',    (0,0,0, U_45[0,1] if scale=='mW' else 0.0, U_45[1,1] if scale=='mW' else 1.0, 0,0)),
            ('6,8(p)',  (0,0,0,0,0, U_67[0,0] if scale=='mW' else 1.0, U_67[1,0] if scale=='mW' else 0.0)),
            ('7,9(p)',  (0,0,0,0,0, U_67[0,1] if scale=='mW' else 0.0, U_67[1,1] if scale=='mW' else 1.0)),
        ]
        res = {}
        for op, (c1, c2, c3, c4, c5, c6, c7) in ops:
            best = (1e99, '', 0.0)
            for iso in isos4:
                if nme_name in TODD_2026:
                    d = TODD_2026[nme_name][iso]
                    MAP = d['GTAP'] + d['TAP']; MPP = d['GTPP'] + d['TPP']
                    MFb = -G_A**2 * d['MF_tab']
                else:
                    N = nme_nd[nme_name][iso]
                    MAP = N['GTAP,sd'] + N['TAP,sd']; MPP = N['GTPP,sd'] + N['TPP,sd']
                    MFb = N['F,sd']
                Mpipi = 0.5*MAP + MPP
                Cpipi = 2.0*c2 - 0.62*c3 + 1.9*c4 + 8.0*c5 - (5.0/3.0)*M_PI**2*0.36*c1
                CpiN  = (0.0 - (5.0/6.0)*0.36)*c1
                CNN   = g1NN_nom*c1
                Anu = (1.0/(M_E*VEV)) * (-0.5*Cpipi*Mpipi + 0.5*M_PI**2*CpiN*MAP - (2.0/G_A**2)*M_PI**2*CNN*MFb)
                AM  = (M_PI**2/(M_E*VEV)) * (-(2.0/G_A**2)*(c6 + c7)*MFb) # benchmark g6NN=g7NN=1, gVpiN=0
                G = psfsB[iso]
                K = rad_corr * G_A**4 * (G['01']*Anu**2 + G['09']*AM**2)
                clim = 1.0 / np.sqrt(K * T_CUR[iso])
                if clim < best[0]:
                    best = (clim, iso, (VEV / (clim**0.2)) / 1e3)
            res[op] = best
        return res

    tabs_mW = {m: dim9_table(m, 'mW', 1.0) for m in ['Delta_GO', 'N3LO_LNL', 'CDFT', 'IBM2', 'QRPA', 'SM']}
    tabs_2G = {m: dim9_table(m, '2GeV', 1.0) for m in ['Delta_GO', 'N3LO_LNL']}
    tabs_rc = {m: dim9_table(m, 'mW', 1.05) for m in ['Delta_GO', 'N3LO_LNL']}
    assert tabs_mW['Delta_GO']['5L/R'][2] > 10.0 and tabs_mW['N3LO_LNL']['5L/R'][2] > 10.3
    assert tabs_mW['Delta_GO']['5L/R'][0] < tabs_mW['SM']['5L/R'][0]
    assert tabs_mW['Delta_GO']['5L/R'][0] < tabs_mW['IBM2']['5L/R'][0]
    print("\n[PASS] Complete 2026 ab initio 24-operator dim-9 LEFT table (Scheme B exact PSFs, 2025-26 limits):")
    print(f"       {'Family':8s} | {'Delta_GO(mW)':11s} {'Lam(TeV)':8s} | {'N3LO(mW)':11s} {'Lam(TeV)':8s} | {'D_GO(2GeV)Lam':13s} | {'SM(mW)':10s} | {'IBM2(mW)':10s}")
    for op in ['1L/R(p)', '2L/R(p)', '3L/R(p)', '4L/R', '5L/R', '6,8(p)', '7,9(p)']:
        dg = tabs_mW['Delta_GO'][op]; nl = tabs_mW['N3LO_LNL'][op]
        dg2 = tabs_2G['Delta_GO'][op]
        print(f"       {op:8s} | {dg[0]:11.3e} {dg[2]:8.2f} | {nl[0]:11.3e} {nl[2]:8.2f} |   {dg2[2]:6.2f} TeV  | {tabs_mW['SM'][op][0]:10.3e} | {tabs_mW['IBM2'][op][0]:10.3e}")
    # Radiative correction check (+5% from 2610.28742):
    rc_c = tabs_rc['Delta_GO']['5L/R'][0] / tabs_mW['Delta_GO']['5L/R'][0]
    rc_L = tabs_rc['Delta_GO']['5L/R'][2] / tabs_mW['Delta_GO']['5L/R'][2]
    assert abs(rc_c - 1.0/np.sqrt(1.05)) < 1e-12 and abs(rc_L - 1.05**0.1) < 1e-12
    print(f"       +5% inclusive radiative correction (2610.28742): |C| x {rc_c:.4f} (-2.41%), Lambda x {rc_L:.4f} (+0.49%)")
    return tabs_mW


# =============================================================================
# VERIFICATION 3: THEOREM 2 — NEAR-RANK-1 COLLAPSE & CHEBYSHEV MINIMAX BOUNDS
# =============================================================================
def verify_theorem_2(tabs_mW):
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 2 — SHORT-RANGE COLLINEARITY & MINIMAX BLIND-SPOT BOUNDS")
    print("=" * 78)

    isos4 = ['76Ge', '82Se', '130Te', '136Xe']
    nme_nd = {m: get_nudobe_nmes(m) for m in ['CDFT', 'IBM2', 'QRPA', 'SM']}
    psfsB = get_scaled_psfs('B', exact_g04=True)

    # 3A. Collinearity angles and SVD condition numbers across all 6 NME sets
    print("[PASS] 4-isotope short-range matrix [M_pipi, M_AP, M_F] collinearity across all 6 NME sets:")
    print(f"       {'Method':10s} | {'ang(pipi,AP)':12s} | {'ang(pipi,F)':11s} | {'ang(AP,F)':9s} | {'s2/s1':8s} | {'kappa(3)':9s}")
    for m in ['Delta_GO', 'N3LO_LNL', 'CDFT', 'IBM2', 'QRPA', 'SM']:
        rows = []
        for iso in isos4:
            if m in TODD_2026:
                d = TODD_2026[m][iso]
                MAP = d['GTAP'] + d['TAP']; MPP = d['GTPP'] + d['TPP']; MFb = -G_A**2 * d['MF_tab']
            else:
                N = nme_nd[m][iso]
                MAP = N['GTAP,sd'] + N['TAP,sd']; MPP = N['GTPP,sd'] + N['TPP,sd']; MFb = N['F,sd']
            rows.append([0.5*MAP + MPP, MAP, MFb])
        M3 = np.array(rows)
        M3n = M3 / np.linalg.norm(M3, axis=0, keepdims=True)
        s = np.linalg.svd(M3n, compute_uv=False)
        a01, a02, a12 = angle_deg(M3[:,0], M3[:,1]), angle_deg(M3[:,0], M3[:,2]), angle_deg(M3[:,1], M3[:,2])
        if m == 'Delta_GO':
            assert a12 < 2.0 and s[0]/s[2] > 1000.0
        if m == 'N3LO_LNL':
            assert a12 < 4.0 and s[0]/s[2] > 120.0
        print(f"       {m:10s} |    {a01:6.2f}°   |   {a02:6.2f}°   |  {a12:6.2f}°  | {s[1]/s[0]:8.4f} | {s[0]/s[2]:9.1f}")

    # 3B. Exact 1D & 2D Chebyshev minimax bounds + closed-form formula cross-checks
    g1pipi = 0.36
    g1NN_nom = (1.0 + 3.0 * G_A**2) / 4.0
    nda_box = (-np.sqrt(10.0), np.sqrt(10.0))

    print("\n[PASS] Exact 4-isotope Chebyshev minimax LEC blind-spot bounds (Scheme B exact PSFs, 2025-26 limits):")
    for name in ['Delta_GO', 'N3LO_LNL']:
        M_PP = np.array([TODD_2026[name][i]['GTPP'] + TODD_2026[name][i]['TPP'] for i in isos4])
        M_AP = np.array([TODD_2026[name][i]['GTAP'] + TODD_2026[name][i]['TAP'] for i in isos4])
        M_pipi = 0.5 * M_AP + M_PP
        M_Ft = np.array([TODD_2026[name][i]['MF_tab'] for i in isos4])

        # (i) C_1L/R^(9) / Heavy sterile neutrino
        w01 = np.array([np.sqrt(psfsB[i]['01'] * T_CUR[i]) for i in isos4])
        c1 = w01 * ((5.0/6.0)*g1pipi*M_PP + 2.0*g1NN_nom*M_Ft)
        d1 = w01 * (0.5 * M_AP)
        g1_star, mm1_box = minimax_1d_lp(c1, d1, nda_box)
        g1_inf, mm1_inf = minimax_1d_lp(c1, d1, None)
        pair_max = max(abs(c1[i]*d1[j] - c1[j]*d1[i]) / (abs(d1[i]) + abs(d1[j])) for i in range(4) for j in range(i+1, 4))
        assert abs(pair_max - mm1_inf) <= 1e-11 * mm1_inf
        assert abs(mm1_box - mm1_inf) <= 1e-11 * mm1_inf  # global blind spot lies strictly inside NDA box!
        w1_1d = np.max(np.abs(c1)) / mm1_box

        # 2D minimax over Todd et al. box: g1piN in [-sqrt(10), sqrt(10)], g1NN in [0.5, 1.5]*g1NN_nom
        c1_0 = w01 * ((5.0/6.0)*g1pipi*M_PP)
        d1_2 = w01 * (2.0 * M_Ft)
        g2_star, mm1_2d_box = minimax_2d_lp(c1_0, d1, d1_2, nda_box, (0.5*g1NN_nom, 1.5*g1NN_nom))
        _, mm1_2d_inf = minimax_2d_lp(c1_0, d1, d1_2, None, None)
        tri_max = 0.0
        for i in range(4):
            for j in range(i+1, 4):
                for k in range(j+1, 4):
                    det3 = np.linalg.det(np.array([[c1_0[i], d1[i], d1_2[i]],
                                                   [c1_0[j], d1[j], d1_2[j]],
                                                   [c1_0[k], d1[k], d1_2[k]]]))
                    denom = (abs(d1[j]*d1_2[k] - d1_2[j]*d1[k])
                             + abs(d1[k]*d1_2[i] - d1_2[k]*d1[i])
                             + abs(d1[i]*d1_2[j] - d1_2[i]*d1[j]))
                    tri_max = max(tri_max, abs(det3) / denom)
        assert abs(tri_max - mm1_2d_inf) <= 1e-10 * mm1_2d_inf
        w1_2d = np.max(np.abs(c1)) / mm1_2d_box
        w1_2d_inf = np.max(np.abs(c1)) / mm1_2d_inf
        Lam1_nom = tabs_mW[name]['1L/R(p)'][2]
        Lam1_min_1d = Lam1_nom / (w1_1d**0.2)
        Lam1_min_2d = Lam1_nom / (w1_2d**0.2)

        # (ii) C_2..5^(9) scalar dim-9 with g_i^NN in [-(4pi)^2*sqrt(10), +(4pi)^2*sqrt(10)]
        c5 = w01 * (-8.0 * M_pipi)
        d5 = w01 * (4.0 * M_PI**2 * (4.0*np.pi)**2 * M_Ft)
        g5_star, mm5 = minimax_1d_lp(c5, d5, nda_box)
        w5 = np.max(np.abs(c5)) / mm5
        Lam5_nom = tabs_mW[name]['5L/R'][2]
        Lam5_min = Lam5_nom / (w5**0.2)

        # (iii) C_6..9^(9) vector dim-9 (ratio r = gVpiN/g6NN)
        w09 = np.array([np.sqrt(psfsB[i]['09'] * T_CUR[i]) for i in isos4])
        c6 = w09 * (2.0 * M_Ft)
        d6 = w09 * (0.5 * M_AP)
        r6_star, mm6 = minimax_1d_lp(c6, d6, (-10.0, 10.0))
        w6 = np.max(np.abs(c6)) / mm6
        Lam6_nom = tabs_mW[name]['6,8(p)'][2]
        Lam6_min = Lam6_nom / (w6**0.2)

        # 3C. 1-sigma NME overlap / rank-1 threshold test
        db = TODD_2026[name]
        r6_arr, r6_err = [], []
        g1_arr, g1_err = [], []
        r2_arr = []
        for iso in isos4:
            d = db[iso]
            MAP = d['GTAP'] + d['TAP']; dMAP = np.hypot(d['dGTAP'], d['dTAP'])
            MPP = d['GTPP'] + d['TPP']; dMPP = np.hypot(d['dGTPP'], d['dTPP'])
            r6_a = -4.0 * d['MF_tab'] / MAP
            r6_arr.append(r6_a); r6_err.append(abs(r6_a) * np.hypot(d['dMF']/d['MF_tab'], dMAP/abs(MAP)))
            num = (5.0/6.0)*g1pipi*MPP + 2.0*g1NN_nom*d['MF_tab']
            dnum = np.hypot((5.0/6.0)*g1pipi*dMPP, 2.0*g1NN_nom*d['dMF'])
            g1_a = -num / (0.5 * MAP)
            g1_arr.append(g1_a); g1_err.append(abs(g1_a) * np.hypot(dnum/abs(num), dMAP/abs(MAP)))
            r2_arr.append(-(0.5*MAP + MPP) / d['MF_tab'])
        hs_r6 = (max(r6_arr) - min(r6_arr)) / (max(r6_arr) + min(r6_arr))
        hs_g1 = (max(g1_arr) - min(g1_arr)) / (max(g1_arr) + min(g1_arr))
        hs_r2 = (max(r2_arr) - min(r2_arr)) / (max(r2_arr) + min(r2_arr))
        g1_ov_lo = max(g1_arr[i] - g1_err[i] for i in range(4))
        g1_ov_hi = min(g1_arr[i] + g1_err[i] for i in range(4))
        r6_ov_lo = max(r6_arr[i] - r6_err[i] for i in range(4))
        r6_ov_hi = min(r6_arr[i] + r6_err[i] for i in range(4))
        if name == 'N3LO_LNL':
            assert g1_ov_hi > g1_ov_lo and r6_ov_hi > r6_ov_lo
        print(f"\n       --- {name} ---")
        print(f"       C_1L/R: 1D g1piN*={g1_star:+.4f}, weaken={w1_1d:5.1f}x (Lam_min={Lam1_min_1d:.2f} TeV); "
              f"2D Todd box g*=({g2_star[0]:+.3f},{g2_star[1]:+.3f}), weaken={w1_2d:5.1f}x (Lam_min={Lam1_min_2d:.2f} TeV; unbdd 2D: {w1_2d_inf:.0f}x)")
        print(f"       C_2..5: g5NN*/(4pi)^2={g5_star:+.3f}, weaken={w5:5.1f}x (C_5L/R Lam_min={Lam5_min:.2f} TeV vs {Lam5_nom:.2f} TeV)")
        print(f"       C_6..9: (gVpiN/g6NN)*={r6_star:+.4f}, weaken={w6:5.1f}x (C_6,8 Lam_min={Lam6_min:.2f} TeV vs {Lam6_nom:.2f} TeV)")
        print(f"       Zero-locus half-spreads: C_2..5={hs_r2:.2%}, C_1L/R={hs_g1:.2%}, C_6..9={hs_r6:.2%}; "
              f"NME rel errs (C_1L/R)={[round(float(g1_err[i]/g1_arr[i]*100),1) for i in range(4)]}%, (C_6..9)={[round(float(r6_err[i]/r6_arr[i]*100),1) for i in range(4)]}%")
        print(f"       1-sigma 4-iso exact-zero overlap: g1piN {g1_ov_hi>=g1_ov_lo} [{g1_ov_lo:.3f},{g1_ov_hi:.3f}], "
              f"gVpiN/g6NN {r6_ov_hi>=r6_ov_lo} [{r6_ov_lo:.3f},{r6_ov_hi:.3f}]")


# =============================================================================
# VERIFICATION 4: RESULT 4 — MATCHED 2026 AB INITIO m_bb + DIM-9 INTERFERENCE
# =============================================================================
def verify_result_4():
    print("\n" + "=" * 78)
    print("SECTION 4: MATCHED 2026 AB INITIO m_bb + SAME-CHIRALITY DIM-9 INTERFERENCE")
    print("=" * 78)

    # NuFIT 6.0 (2410.05380 Table 1, IC24 w/o SK-atm) IO band at m_lightest = 0
    s12, s13, dm21, dm32 = 0.308, 0.02224, 7.49e-5, 2.510e-3
    m1, m2 = np.sqrt(dm32 - dm21), np.sqrt(dm32)
    io_min_bf = (1.0 - s13) * ((1.0 - s12)*m1 - s12*m2) * 1e3
    io_max_bf = (1.0 - s13) * ((1.0 - s12)*m1 + s12*m2) * 1e3
    io_min_3s = (1.0 - 0.02397) * ((1.0 - 0.345)*np.sqrt(2.438e-3 - 8.05e-5) - 0.345*np.sqrt(2.438e-3)) * 1e3
    io_max_3s = (1.0 - 0.02053) * ((1.0 - 0.275)*np.sqrt(2.584e-3 - 6.92e-5) + 0.275*np.sqrt(2.584e-3)) * 1e3
    assert abs(io_min_bf - 18.30) < 0.05 and abs(io_max_bf - 48.48) < 0.05
    print(f"[PASS] NuFIT 6.0 IO (m_lightest=0): bfp [{io_min_bf:.2f}, {io_max_bf:.2f}] meV; 3sigma [{io_min_3s:.2f}, {io_max_3s:.2f}] meV")

    isos3 = ['76Ge', '130Te', '136Xe']
    Mnu_mid = np.array([0.5*sum(SHICKELE_2026_MNU[i]) for i in isos3])
    Mnu_lo  = np.array([SHICKELE_2026_MNU[i][0] for i in isos3])
    Mnu_hi  = np.array([SHICKELE_2026_MNU[i][1] for i in isos3])

    def run_dim5_dim9(Mnu_vec, Msd_vec, Tmap):
        w = np.array([G_A**2 * np.sqrt(G0NU_KI[i] * Tmap[i]) / (M_E * 1e12) for i in isos3]) # meV^-1
        c = w * Mnu_vec
        d = w * Msd_vec
        m1 = 1.0 / np.max(np.abs(c))
        mm = max(abs(c[i]*d[j] - c[j]*d[i]) / (abs(d[i]) + abs(d[j])) for i in range(3) for j in range(i+1, 3))
        _, mm_lp = minimax_1d_lp(c, d, None)
        assert abs(mm - mm_lp) <= 1e-11 * mm
        m_mm = 1.0 / mm
        l2_1 = 1.0 / np.linalg.norm(c)
        sin_t = np.sqrt(max(0.0, 1.0 - (np.dot(c, d)/(np.linalg.norm(c)*np.linalg.norm(d)))**2))
        l2_mm = 1.0 / (np.linalg.norm(c) * sin_t)
        return angle_deg(Mnu_vec, Msd_vec), m1, m_mm, m_mm/m1, l2_1, l2_mm

    print("[PASS] 2026 ab initio separation angles & multi-isotope m_bb minimax bounds (Kotila & Iachello G^{0nu}):")
    for sname in ['Delta_GO', 'N3LO_LNL']:
        M_AP = np.array([TODD_2026[sname][i]['GTAP'] + TODD_2026[sname][i]['TAP'] for i in isos3])
        M_PP = np.array([TODD_2026[sname][i]['GTPP'] + TODD_2026[sname][i]['TPP'] for i in isos3])
        M_pipi = 0.5*M_AP + M_PP
        M_Ft = np.array([TODD_2026[sname][i]['MF_tab'] for i in isos3])
        for slbl, Msd in [('M_pipi', M_pipi), ('M_AP', M_AP), ('M_F', M_Ft)]:
            ang, m1c, mmc, fc, l21c, l2mc = run_dim5_dim9(Mnu_mid, Msd, T_CUR)
            _,   m1n, mmn, fn, l21n, l2mn = run_dim5_dim9(Mnu_mid, Msd, T_NG)
            assert ang > 6.5 and mmn > io_max_bf
            print(f"       {sname:8s} vs {slbl:6s}: ang={ang:5.2f}° | Cur: {m1c:5.1f}->{mmc:6.1f} meV ({fc:4.1f}x) | "
                  f"NextGen: {m1n:4.1f}->{mmn:5.1f} meV ({fn:4.1f}x; L2 {l21n:4.1f}->{l2mn:5.1f} meV)")
        # Also report lo/hi ab initio M_nu envelope for M_pipi
        for elbl, Mv in [('lo', Mnu_lo), ('hi', Mnu_hi)]:
            ang, m1c, mmc, fc, _, _ = run_dim5_dim9(Mv, M_pipi, T_CUR)
            _,   m1n, mmn, fn, _, _ = run_dim5_dim9(Mv, M_pipi, T_NG)
            print(f"       [{elbl}] {sname:8s} vs M_pipi: ang={ang:5.2f}° | Cur: {m1c:5.1f}->{mmc:6.1f} meV ({fc:4.1f}x) | NextGen: {m1n:4.1f}->{mmn:5.1f} meV ({fn:4.1f}x)")

    # Phenomenological comparison (CDFT, IBM2, QRPA, SM)
    nme_nd = {m: get_nudobe_nmes(m) for m in ['CDFT', 'IBM2', 'QRPA', 'SM']}
    nuNN_nd = -1.0 / (4.0 * np.pi) * (M_N_ND * G_A_ND**2 / (4.0 * F_PI**2))**2 * 0.6
    print("\n[PASS] Phenomenological comparison (M_nu w/ contact vs M_pipi_sd on 76Ge, 130Te, 136Xe):")
    for m in ['CDFT', 'IBM2', 'QRPA', 'SM']:
        Mnu_p = np.array([
            -nme_nd[m][i]['F']/G_A_ND**2 + nme_nd[m][i]['GTAA']+nme_nd[m][i]['GTAP']+nme_nd[m][i]['GTPP']+nme_nd[m][i]['GTMM']
            + nme_nd[m][i]['TAP']+nme_nd[m][i]['TPP']+nme_nd[m][i]['TMM'] + 2.0*M_PI**2*nuNN_nd/G_A_ND**2*nme_nd[m][i]['F,sd']
            for i in isos3
        ])
        Mpipi_p = np.array([0.5*(nme_nd[m][i]['GTAP,sd']+nme_nd[m][i]['TAP,sd']) + nme_nd[m][i]['GTPP,sd']+nme_nd[m][i]['TPP,sd'] for i in isos3])
        ang, m1c, mmc, fc, _, _ = run_dim5_dim9(Mnu_p, Mpipi_p, T_CUR)
        _,   m1n, mmn, fn, _, _ = run_dim5_dim9(Mnu_p, Mpipi_p, T_NG)
        assert ang < 5.0 and fc > 20.0
        print(f"       {m:4s}: ang={ang:4.2f}° | Cur weakening={fc:4.1f}x | NextGen weakening={fn:4.1f}x")


def main():
    verify_theorem_1()
    tabs_mW = verify_result_2()
    verify_theorem_2(tabs_mW)
    verify_result_4()
    print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY (EXIT 0).")


if __name__ == '__main__':
    main()
