#!/usr/bin/env python3
"""
Standalone verification suite for Physics Commons PC-008188 (PC-8188):
Mass-weighted reaction-path kinematics and conditional multidimensional
hydrogen-tunneling sensitivity study for N2 capture and N-N cleavage
in Mo-nitrogenase.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).
All active-core Cartesian geometries (7 Fe, Mo, Cc, 10 S, substrate N, reacting/adjacent H)
are embedded verbatim from Dance (2026a), ChemBioChem 27, e70429, Supporting Information
(CBIC-27-e70429-s002.pdf), rounded to 1e-5 A.

Note on scope: Dance (2026a) and its Supporting Information (CBIC-27-e70429-s001.pdf,
including Table S2 truncated TS models, and CBIC-27-e70429-s002.pdf) do not report DFT
Hessian matrices, imaginary frequencies, intermediate IRC structures, or frozen-heavy-atom
barrier scans. Section 1 computes exact geometry-derived kinematics from Dance's published
DFT structures; Sections 2-4 perform a conditional parametric sensitivity study over
assumed barrier curvatures (nu_2D#), heavy-atom gating fractions (f_iso / f_gate), and
H-jump widths (L_H), plus exact functional upper bounds and KIE falsification thresholds.
"""

import json
import time
import numpy as np
from scipy import integrate, interpolate, optimize

# =============================================================================
# CODATA 2018 PHYSICAL CONSTANTS & EXACT ISOTOPIC MASSES
# =============================================================================
HBAR_SI   = 1.054571817e-34      # J s
KB_SI     = 1.380649e-23         # J K^-1
NA        = 6.02214076e23        # mol^-1
AMU_SI    = 1.66053906660e-27    # kg
ANG_SI    = 1e-10                # m
KCAL_TO_J = 4184.0 / NA          # J per molecule for 1 kcal/mol
C_CM      = 2.99792458e10        # cm s^-1
R_KCAL    = KB_SI * NA / 4184.0  # kcal mol^-1 K^-1
H_PLANCK  = 2.0 * np.pi * HBAR_SI

# Mass-weighted units: length in amu^(1/2)*A, energy in kcal/mol, mass = 1 amu
W_PREF      = np.sqrt(2.0 * KCAL_TO_J * AMU_SI) * ANG_SI / HBAR_SI
F_TO_OMEGA2 = KCAL_TO_J / (AMU_SI * ANG_SI**2)
CM1_TO_KCAL = (H_PLANCK * C_CM) / KCAL_TO_J
HBAR_WU     = np.sqrt(2.0) / W_PREF  # hbar in (kcal/mol, amu^(1/2)*A) units

MASS = {
    'H':  1.00782503223,
    'D':  2.01410177812,
    'T':  3.01604928199,
    'C':  12.0,
    'N':  14.00307400443,
    'O':  15.99491461957,
    'S':  31.9720711744,
    'Fe': 55.9349375,
    'Mo': 97.90540482,
}
SQRT_MD_MH = np.sqrt(MASS['D'] / MASS['H'])
SQRT_MT_MH = np.sqrt(MASS['T'] / MASS['H'])

# 64-point Gauss-Legendre nodes/weights on [0, 1] for exact action quadrature
_GL64_X, _GL64_W = np.polynomial.legendre.leggauss(64)
GL64_T = 0.5 * (_GL64_X + 1.0)
GL64_W = 0.5 * _GL64_W

def F_from_cm1(nu): return ((2.0 * np.pi * C_CM * nu)**2) / F_TO_OMEGA2
def cm1_from_F(F):  return np.sqrt(max(0.0, F) * F_TO_OMEGA2) / (2.0 * np.pi * C_CM)
def Tc_from_cm1(nu): return (HBAR_SI * 2.0 * np.pi * C_CM * nu) / (2.0 * np.pi * KB_SI)

# Embedded verbatim active-core coordinates from Dance (2026a) CBIC-27-e70429-s002.pdf
CORE_DATASET_JSON = """[{"key":"P1_47_1/2","V1":26.0,"dE":-15.0,"n_full":490,"s1_full":7.247531,"s2_full":7.284472,"sch_full":10.513222,"fHxfer_full_rt":0.01157,"fHall_full_rt":0.02307,"h_label":"H366","d_label":"Fe144","a_label":"N422","h2_label":"H368","s2b_label":"S485","nb_label":"N424","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H366","H368","Mo370","N422","N424","S481","S482","S483","S484","S485","S486","S487","S488","S489","S490"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[3.58155,-0.6966,-2.22887],[3.88775,-1.968,-3.7376],[2.26873,0.71725,-1.40021],[5.00739,0.46114,-1.6042],[3.74354,0.55339,-3.8119],[3.87185,2.7342,-2.48209],[4.6652,-2.0505,-1.2778],[2.17814,-2.40622,-1.80584],[1.11665,-3.23687,-1.13174],[4.45607,-1.62357,0.14649],[-0.00668,-1.11217,-0.58916],[3.83815,-4.39397,-2.44756],[2.32967,-0.24638,1.32899],[2.06424,-1.32523,1.37472],[3.64535,4.91473,-2.44481],[2.02809,1.8702,-3.37127],[2.13736,-3.36127,-3.77176],[3.97021,1.96578,-0.44651],[0.57099,-0.86241,-1.80153],[4.05211,-0.73403,-5.57692],[3.33805,-3.51357,-0.31539],[5.62275,1.70657,-3.33118],[5.70288,-3.05904,-3.01713],[6.47053,-0.75711,-0.64983]],"TS":[[3.60094,-0.68509,-2.23699],[3.80238,-1.99742,-3.62323],[2.24433,0.70681,-1.42772],[5.03476,0.43397,-1.53479],[3.82992,0.49148,-3.77568],[3.85517,2.73599,-2.48512],[4.75168,-2.05454,-1.22284],[2.17147,-2.40136,-1.46376],[1.08953,-3.30997,-0.95424],[3.86235,-1.14458,0.03547],[0.13808,-0.93819,-0.53749],[3.84344,-4.40203,-2.3507],[2.62218,-0.822,0.29552],[1.89894,-1.61774,0.78358],[3.59491,4.95552,-2.44303],[2.09781,1.83956,-3.46918],[2.03765,-3.32332,-3.45616],[3.8761,1.93593,-0.43807],[0.53922,-0.86745,-1.84486],[3.98107,-0.83419,-5.50408],[3.53537,-3.61651,-0.18478],[5.6495,1.68937,-3.27555],[5.66484,-3.03845,-3.038],[6.37348,-0.80673,-0.35222]],"P":[[3.60505,-0.68454,-2.23744],[3.77701,-1.97991,-3.7166],[2.00835,0.5606,-1.29311],[4.95024,0.47652,-1.50114],[3.74846,0.53574,-3.73106],[3.75286,2.68903,-2.32088],[4.83081,-2.0341,-1.4046],[2.12293,-2.25412,-1.32286],[1.13141,-3.32274,-1.00694],[3.20108,-0.89149,0.52737],[0.50786,-1.48426,0.20683],[3.82854,-4.34558,-2.36311],[2.26218,-0.81994,0.10376],[1.44838,-1.75671,0.57244],[3.57581,4.93959,-2.3385],[1.97124,1.79862,-3.31935],[1.96644,-3.28457,-3.35777],[3.72421,1.76759,-0.28779],[0.33672,-0.94123,-1.92015],[3.96233,-0.71199,-5.5249],[3.64076,-3.49021,-0.19439],[5.59837,1.75708,-3.15081],[5.65444,-3.06854,-3.19284],[6.30139,-0.76137,-0.33878]]},{"key":"P1_35_3/2","V1":28.0,"dE":-14.0,"n_full":490,"s1_full":5.271444,"s2_full":6.866754,"sch_full":9.452204,"fHxfer_full_rt":0.01632,"fHall_full_rt":0.02251,"h_label":"H366","d_label":"Fe144","a_label":"N422","h2_label":"H368","s2b_label":"S485","nb_label":"N424","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H366","H368","Mo370","N422","N424","S481","S482","S483","S484","S485","S486","S487","S488","S489","S490"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[3.58693,-0.69922,-2.23508],[3.87029,-1.9949,-3.71019],[2.18734,0.8258,-1.6274],[5.05336,0.46637,-1.56374],[3.78323,0.54149,-3.82847],[3.89965,2.74184,-2.38076],[4.67315,-2.05896,-1.32731],[2.18123,-2.38367,-1.72127],[1.09925,-3.20673,-1.00333],[4.40096,-1.40434,-0.03622],[0.08184,-0.92986,-0.5657],[3.84804,-4.40258,-2.41107],[2.48258,-0.43871,1.324],[1.78518,-1.3003,1.21264],[3.5874,4.99051,-2.48822],[2.09522,1.99938,-3.52739],[2.1006,-3.36849,-3.66582],[3.81733,1.89899,-0.35137],[0.55716,-0.82881,-1.84037],[4.06554,-0.81925,-5.56627],[3.41506,-3.50728,-0.27045],[5.70325,1.68028,-3.31476],[5.71312,-3.10089,-3.07912],[6.42666,-0.85113,-0.4514]],"TS":[[3.60041,-0.68953,-2.23611],[3.79138,-2.02096,-3.64806],[2.21853,0.76483,-1.51881],[5.07927,0.49784,-1.55602],[3.79378,0.49738,-3.79376],[3.92372,2.74461,-2.38393],[4.7419,-1.99698,-1.24141],[2.19684,-2.39739,-1.54849],[1.14281,-3.23958,-0.87962],[3.77909,-1.17084,0.05199],[0.12738,-0.8535,-0.53491],[3.84084,-4.40003,-2.33634],[2.55462,-0.74759,0.36338],[1.76814,-1.52107,0.73784],[3.58696,4.98356,-2.48534],[2.10537,1.94353,-3.45818],[2.02106,-3.37823,-3.48362],[3.85069,1.93337,-0.34872],[0.54458,-0.82958,-1.84693],[4.01328,-0.84732,-5.52181],[3.55497,-3.54762,-0.16646],[5.67585,1.68156,-3.3581],[5.66762,-3.06195,-3.04581],[6.39002,-0.80331,-0.37255]],"P":[[3.74369,-0.63363,-2.01675],[4.00911,-1.92253,-3.47959],[2.19115,0.65466,-1.2294],[5.08702,0.56619,-1.15975],[3.9367,0.60745,-3.48314],[3.97309,2.79107,-1.94158],[4.98189,-1.95613,-1.14021],[2.26165,-2.20902,-1.16867],[1.26208,-3.27433,-0.89498],[3.21019,-0.82222,0.69278],[0.52574,-1.39195,0.30707],[4.017,-4.29675,-2.12516],[2.30939,-0.73536,0.20375],[1.4673,-1.65795,0.65882],[3.63266,5.00821,-2.15092],[2.22322,2.0296,-3.12414],[2.19567,-3.25163,-3.19967],[3.77487,1.89795,0.0576],[0.6032,-0.85696,-1.96813],[4.30314,-0.64636,-5.27198],[3.74092,-3.427,0.02879],[5.75571,1.7993,-2.90352],[5.8685,-3.01654,-2.87883],[6.38755,-0.75193,0.03145]]},{"key":"P1_47_3/2","V1":29.0,"dE":-14.0,"n_full":490,"s1_full":6.480049,"s2_full":7.323504,"sch_full":10.46121,"fHxfer_full_rt":0.00921,"fHall_full_rt":0.01776,"h_label":"H366","d_label":"Fe144","a_label":"N422","h2_label":"H368","s2b_label":"S485","nb_label":"N424","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H366","H368","Mo370","N422","N424","S481","S482","S483","S484","S485","S486","S487","S488","S489","S490"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[3.58872,-0.69529,-2.22973],[3.87634,-2.02544,-3.72069],[2.22266,0.81833,-1.51895],[5.01575,0.43031,-1.6356],[3.79812,0.51615,-3.83842],[3.7916,2.78624,-2.48851],[4.6805,-2.0551,-1.27771],[2.16309,-2.41773,-1.75255],[1.08912,-3.22761,-1.02834],[4.38753,-1.5364,0.08403],[0.10226,-0.95374,-0.54055],[3.84605,-4.40088,-2.43224],[2.6382,-0.44358,1.46034],[1.95857,-1.29704,1.23862],[3.57276,5.05757,-2.48492],[2.06617,1.84226,-3.55613],[2.09069,-3.39398,-3.69297],[3.90983,1.85522,-0.43286],[0.59102,-0.82911,-1.80745],[4.06744,-0.81276,-5.56701],[3.37451,-3.51314,-0.29528],[5.61011,1.76907,-3.3152],[5.72058,-3.09006,-3.04815],[6.41341,-0.77941,-0.56093]],"TS":[[3.60118,-0.68449,-2.23479],[3.80595,-2.005,-3.65844],[2.24373,0.7048,-1.45422],[5.05139,0.44443,-1.50889],[3.82394,0.49422,-3.76745],[3.85835,2.75067,-2.51941],[4.75169,-2.05736,-1.23808],[2.18346,-2.37457,-1.45761],[1.10372,-3.29198,-0.9662],[3.86019,-1.22102,0.04811],[0.14677,-0.9303,-0.53877],[3.83907,-4.40606,-2.34746],[2.63024,-0.81493,0.35686],[1.88221,-1.58623,0.83642],[3.59089,4.96759,-2.44028],[2.09297,1.85626,-3.4783],[2.01747,-3.36492,-3.44707],[3.83938,2.01472,-0.42516],[0.54077,-0.87401,-1.84296],[3.99396,-0.81335,-5.51867],[3.53073,-3.62976,-0.18242],[5.65238,1.68403,-3.29387],[5.67368,-3.06596,-3.04688],[6.3807,-0.86504,-0.33583]],"P":[[3.59936,-0.68865,-2.24056],[3.75085,-1.98486,-3.70226],[2.13083,0.60758,-1.33699],[4.9834,0.49523,-1.465],[3.77054,0.53503,-3.72913],[3.74057,2.74311,-2.40462],[4.87442,-2.04446,-1.42127],[2.15241,-2.24703,-1.29448],[1.16404,-3.30342,-0.92031],[3.28456,-0.88003,0.48768],[0.56494,-1.34766,0.24713],[3.82386,-4.35805,-2.34683],[2.34771,-0.75822,0.07765],[1.5049,-1.65469,0.5738],[3.54168,4.96274,-2.31496],[1.98815,1.82623,-3.37469],[1.94754,-3.30114,-3.30546],[3.75189,1.98036,-0.31092],[0.44021,-0.88379,-1.97332],[3.93074,-0.72238,-5.52143],[3.68018,-3.49271,-0.17779],[5.56488,1.77268,-3.23595],[5.63575,-3.09771,-3.22586],[6.33926,-0.83038,-0.34056]]},{"key":"P2_35_1/2","V1":34.0,"dE":-30.0,"n_full":491,"s1_full":2.566357,"s2_full":4.825766,"sch_full":5.762133,"fHxfer_full_rt":0.09152,"fHall_full_rt":0.10941,"h_label":"H365","d_label":"Fe145","a_label":"N373","h2_label":null,"s2b_label":"S486","nb_label":"N372","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H367","H368","H369","Mo371","N372","N373","S482","S483","S484","S485","S486","S487","S488","S489","S490","S491"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[-0.21886,-3.48938,2.29472],[-1.72818,-4.76653,2.37826],[0.75042,-2.0238,0.77511],[1.586,-3.61408,3.13068],[0.50382,-4.95519,1.21237],[3.02282,-4.09196,0.99524],[-0.69134,-3.43706,4.25251],[-1.64733,-1.85213,2.10247],[-2.98897,-1.16896,2.01521],[-1.3113,0.51858,1.24108],[0.40815,-0.68285,3.11876],[-1.44216,0.48346,2.96681],[-3.46705,-3.62304,4.2049],[0.01205,-0.72155,2.17057],[-1.17385,-0.0141,2.10856],[4.74473,-4.30647,-0.40579],[1.41249,-3.85211,-0.52781],[-3.40205,-3.37395,1.84208],[2.78633,-2.11774,2.0069],[-1.33502,-1.81049,-0.1488],[-1.09439,-6.49279,1.12778],[-2.05386,-1.66427,4.41008],[2.31452,-5.62293,2.42319],[-1.87446,-5.32394,4.56909],[1.2316,-3.32549,5.30857]],"TS":[[-0.21645,-3.49761,2.3009],[-1.74483,-4.78726,2.37358],[0.77612,-1.95431,0.71743],[1.5761,-3.62589,3.13699],[0.50181,-4.9761,1.21218],[3.01585,-4.1149,0.99771],[-0.70014,-3.47145,4.26089],[-1.50789,-2.00984,2.07601],[-2.50773,-0.56944,2.04039],[-1.42802,0.51941,1.23683],[0.36089,-0.67278,3.09302],[-1.52189,0.4888,2.94071],[-3.47728,-3.63289,4.19228],[0.06252,-0.77885,2.11234],[-1.48023,-0.07067,2.07818],[4.743,-4.31704,-0.4035],[1.40966,-3.84315,-0.52218],[-3.42208,-3.41785,1.81604],[2.76154,-2.13082,1.98616],[-1.31426,-1.79004,-0.19318],[-1.09634,-6.51663,1.12894],[-2.0358,-1.70516,4.37738],[2.30887,-5.64297,2.43034],[-1.8922,-5.34694,4.55685],[1.21725,-3.32057,5.31763]],"P":[[-0.19893,-3.50067,2.29928],[-1.76785,-4.64781,2.31874],[0.82048,-2.0231,0.81483],[1.63353,-3.65505,3.1231],[0.50767,-5.00899,1.24931],[3.05963,-4.17816,0.99868],[-0.64342,-3.50476,4.27785],[-1.35739,-1.87776,2.11244],[-3.33415,0.08934,1.97908],[-1.85895,0.47756,1.28038],[0.7597,-0.72221,2.98928],[-1.99286,0.42107,2.91338],[-3.45129,-3.573,4.19774],[0.21545,-0.876,2.12615],[-2.31895,-0.01237,2.0468],[4.77272,-4.3242,-0.41946],[1.42785,-3.93479,-0.48538],[-3.40954,-3.24256,1.84483],[2.87056,-2.2031,2.00066],[-1.21419,-1.84166,-0.15679],[-1.16742,-6.43188,1.11718],[-1.93847,-1.70564,4.43408],[2.31847,-5.70089,2.43064],[-1.90681,-5.33064,4.48165],[1.28101,-3.37682,5.30153]]},{"key":"P2_35_3/2","V1":32.0,"dE":-37.0,"n_full":491,"s1_full":3.162118,"s2_full":5.509005,"sch_full":6.198588,"fHxfer_full_rt":0.06195,"fHall_full_rt":0.07641,"h_label":"H365","d_label":"Fe145","a_label":"N373","h2_label":null,"s2b_label":"S486","nb_label":"N372","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H367","H368","H369","Mo371","N372","N373","S482","S483","S484","S485","S486","S487","S488","S489","S490","S491"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[-0.2193,-3.49115,2.29252],[-1.72874,-4.76093,2.3682],[0.7539,-2.0324,0.79612],[1.58533,-3.60717,3.12541],[0.51147,-4.96065,1.21389],[3.02889,-4.08333,0.99354],[-0.69501,-3.43529,4.24613],[-1.66846,-1.80412,2.11264],[-3.02117,-1.12513,2.04029],[-1.28554,0.51375,1.24071],[0.4237,-0.68504,3.13995],[-1.43248,0.48311,2.95549],[-3.44909,-3.60625,4.21331],[0.05392,-0.69594,2.18298],[-1.10749,0.01437,2.11008],[4.74681,-4.30005,-0.40557],[1.41888,-3.85892,-0.52524],[-3.3901,-3.34551,1.85107],[2.80247,-2.11478,2.0142],[-1.32222,-1.8352,-0.12653],[-1.0912,-6.49462,1.12785],[-2.03593,-1.64411,4.42054],[2.32483,-5.61276,2.4231],[-1.87297,-5.31873,4.56783],[1.22967,-3.3282,5.30143]],"TS":[[-0.21849,-3.49636,2.29943],[-1.74688,-4.78105,2.3659],[0.77609,-1.96665,0.72507],[1.5772,-3.61378,3.13336],[0.50937,-4.97041,1.21115],[3.02317,-4.10617,0.99853],[-0.69467,-3.47963,4.26664],[-1.50674,-2.04439,2.08549],[-2.50476,-0.54218,2.04346],[-1.41687,0.52003,1.24704],[0.35631,-0.67829,3.0965],[-1.51087,0.46796,2.95382],[-3.46502,-3.62615,4.19562],[0.06512,-0.79409,2.11098],[-1.48456,-0.05679,2.08243],[4.74445,-4.31335,-0.40427],[1.42066,-3.84493,-0.5231],[-3.42242,-3.42196,1.83329],[2.76863,-2.12059,1.98832],[-1.3101,-1.82819,-0.1871],[-1.08841,-6.5105,1.12553],[-2.01952,-1.69318,4.3987],[2.31607,-5.63021,2.4327],[-1.88626,-5.34421,4.56015],[1.22869,-3.32684,5.31687]],"P":[[-0.19526,-3.49831,2.29236],[-1.7445,-4.74073,2.3528],[0.75244,-2.1078,0.8648],[1.60446,-3.72034,3.15963],[0.50518,-4.9845,1.18308],[3.03873,-4.21804,1.00173],[-0.68,-3.39585,4.23042],[-1.37886,-1.7935,2.16869],[-3.43237,-0.13106,1.98935],[-2.08744,0.55226,1.26881],[0.71466,-0.64573,3.01387],[-2.22766,0.55526,2.89738],[-3.43944,-3.57866,4.18362],[0.1851,-0.87678,2.16135],[-2.41784,-0.0019,2.06066],[4.76381,-4.34577,-0.40889],[1.45279,-3.95063,-0.54951],[-3.39586,-3.34936,1.83498],[2.82946,-2.26665,2.03399],[-1.29055,-1.80963,-0.09851],[-1.13867,-6.47929,1.13884],[-2.00758,-1.64041,4.41125],[2.28018,-5.73722,2.42726],[-1.85011,-5.27962,4.533],[1.23105,-3.35025,5.3203]]},{"key":"P2_47_3/2","V1":32.0,"dE":-37.0,"n_full":491,"s1_full":3.149362,"s2_full":5.39122,"sch_full":6.145311,"fHxfer_full_rt":0.06453,"fHall_full_rt":0.07771,"h_label":"H365","d_label":"Fe145","a_label":"N373","h2_label":null,"s2b_label":"S486","nb_label":"N372","cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H365","H367","H368","H369","Mo371","N372","N373","S482","S483","S484","S485","S486","S487","S488","S489","S490","S491"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","H","Mo","N","N","S","S","S","S","S","S","S","S","S","S"],"R":[[-0.21454,-3.49253,2.29679],[-1.73378,-4.74461,2.35547],[0.78582,-2.04302,0.80479],[1.55594,-3.60626,3.15554],[0.5183,-5.00111,1.26115],[2.90435,-4.02308,0.81715],[-0.71592,-3.4413,4.26354],[-1.65925,-1.81268,2.10288],[-3.03254,-1.14303,2.02411],[-1.28255,0.51025,1.23752],[0.44654,-0.69371,3.13081],[-1.40802,0.4709,2.94888],[-3.46263,-3.60978,4.20928],[0.07462,-0.71092,2.17148],[-1.10373,-0.00629,2.0997],[4.798,-4.31885,-0.4215],[1.18462,-3.92974,-0.58698],[-3.39646,-3.3369,1.84539],[2.81455,-2.07001,2.04555],[-1.31435,-1.81304,-0.13011],[-1.10257,-6.50308,1.14235],[-2.04948,-1.64712,4.41245],[2.35467,-5.59417,2.36341],[-1.8907,-5.32544,4.55446],[1.19519,-3.31442,5.32978]],"TS":[[-0.21427,-3.49771,2.30051],[-1.74058,-4.7736,2.35819],[0.79542,-1.98389,0.74397],[1.55882,-3.60763,3.16169],[0.52568,-5.00208,1.24625],[2.91885,-4.06056,0.86751],[-0.70651,-3.48006,4.28423],[-1.49894,-2.05628,2.08391],[-2.50525,-0.55147,2.03952],[-1.49166,0.55204,1.24292],[0.32325,-0.6504,3.08954],[-1.5839,0.49565,2.95432],[-3.46694,-3.63008,4.19302],[0.02305,-0.76234,2.11089],[-1.52494,-0.0524,2.07788],[4.79138,-4.32476,-0.41181],[1.24537,-3.90516,-0.57334],[-3.42318,-3.42098,1.82959],[2.77969,-2.05628,2.03412],[-1.29704,-1.83431,-0.18416],[-1.08886,-6.51276,1.11877],[-2.02766,-1.69299,4.39873],[2.33044,-5.62295,2.40791],[-1.88848,-5.34825,4.5551],[1.2076,-3.32305,5.34304]],"P":[[-0.19451,-3.50157,2.29726],[-1.75546,-4.77811,2.33415],[0.81741,-2.11192,0.88344],[1.5638,-3.69132,3.14416],[0.52267,-5.03914,1.21992],[2.91559,-4.11515,0.77147],[-0.71524,-3.38582,4.16765],[-1.354,-1.78992,2.19537],[-3.39977,0.03941,1.98686],[-1.98123,0.49764,1.27523],[0.82641,-0.66888,2.96852],[-2.12786,0.51301,2.90752],[-3.45567,-3.5736,4.16761],[0.20922,-0.84252,2.15831],[-2.38036,-0.01071,2.06607],[4.82986,-4.32116,-0.44443],[1.18984,-4.03281,-0.62026],[-3.41282,-3.33144,1.83508],[2.86644,-2.19609,2.06796],[-1.25802,-1.82556,-0.07253],[-1.12417,-6.52866,1.13215],[-1.99841,-1.65025,4.41674],[2.35242,-5.66715,2.33231],[-1.85714,-5.26964,4.52398],[1.16333,-3.34463,5.28658]]},{"key":"CTRL_47_1","V1":21.0,"dE":-26.0,"n_full":486,"s1_full":2.666561,"s2_full":6.885384,"sch_full":7.013366,"fHxfer_full_rt":0.21456,"fHall_full_rt":0.25038,"h_label":"H367","d_label":"Fe145","a_label":"N370","h2_label":null,"s2b_label":null,"nb_label":null,"cc_label":"C138","labels":["C138","Fe139","Fe140","Fe141","Fe142","Fe143","Fe144","Fe145","H366","H367","H368","Mo369","N370","S477","S478","S479","S480","S481","S482","S483","S484","S485","S486"],"elems":["C","Fe","Fe","Fe","Fe","Fe","Fe","Fe","H","H","H","Mo","N","S","S","S","S","S","S","S","S","S","S"],"R":[[2.44282,-3.25232,-1.51661],[1.73004,-4.68533,-2.69499],[1.93915,-1.44199,-1.15157],[4.18582,-2.79252,-0.76005],[3.35216,-2.73448,-3.19247],[4.51124,-0.57782,-2.28072],[2.66106,-4.82099,-0.32599],[0.41343,-3.43656,-0.60309],[1.85269,-2.29749,1.29184],[-0.96149,-3.309,-0.01135],[0.4796,-1.38566,0.95826],[0.36516,-6.20163,-0.8913],[1.17292,-2.02877,0.57136],[5.83095,1.21857,-2.63585],[2.575,-0.63988,-3.34286],[-0.48962,-4.5632,-2.35847],[3.76784,-0.65568,-0.10068],[-0.19351,-1.47123,-1.60892],[2.72282,-4.26022,-4.6538],[0.83794,-4.8757,1.00076],[5.50265,-2.59688,-2.60269],[2.57284,-6.54052,-1.708],[4.61719,-4.4854,0.6051]],"TS":[[2.42884,-3.26032,-1.52097],[1.77658,-4.71215,-2.73545],[1.90011,-1.42964,-1.21767],[4.16909,-2.79095,-0.71852],[3.34283,-2.70949,-3.17543],[4.48749,-0.55421,-2.19827],[2.66756,-4.85706,-0.36419],[0.41814,-3.42218,-0.59906],[1.77519,-2.20386,1.33722],[-0.08929,-2.89469,0.74466],[0.51027,-1.18031,0.89397],[0.38367,-6.22755,-0.91865],[1.12204,-1.9412,0.58848],[5.83166,1.2358,-2.62063],[2.54124,-0.61361,-3.28789],[-0.47077,-4.55142,-2.34403],[3.69606,-0.65795,-0.01828],[-0.27153,-1.53499,-1.6613],[2.76535,-4.24222,-4.67952],[0.88347,-4.9336,0.98066],[5.47678,-2.57826,-2.57412],[2.58687,-6.57198,-1.76409],[4.57702,-4.5004,0.65474]],"P":[[2.4114,-3.26149,-1.52143],[1.81411,-4.73258,-2.72176],[2.0064,-1.38723,-1.70543],[4.11705,-2.68691,-0.69953],[3.48385,-2.83046,-3.21469],[4.46353,-0.53957,-2.33441],[2.72027,-4.84928,-0.32856],[0.60861,-3.38554,-0.65194],[1.75323,-2.3484,1.53821],[0.09843,-2.36898,1.71487],[0.7991,-1.22772,0.75419],[0.41561,-6.20793,-0.95214],[0.8614,-2.20506,1.05458],[5.82496,1.25016,-2.67863],[2.75986,-0.75021,-3.73997],[-0.38563,-4.49172,-2.37019],[3.47986,-0.51395,-0.24411],[-0.17012,-1.40942,-1.47857],[2.81579,-4.35921,-4.67039],[0.86449,-4.93429,0.95164],[5.55478,-2.5579,-2.46905],[2.64332,-6.57451,-1.7375],[4.63324,-4.40024,0.63756]]}]"""


# =============================================================================
# PART 1: EXACT ECKART-FRAME KINEMATICS & ELEMENTAL INERTIA DECOMPOSITION
# =============================================================================
def kabsch_align(P, Q, weights):
    w = weights / np.sum(weights)
    cP = np.sum(w[:, None] * P, axis=0)
    cQ = np.sum(w[:, None] * Q, axis=0)
    P0, Q0 = P - cP, Q - cQ
    U, _, Vt = np.linalg.svd((P0 * w[:, None]).T @ Q0)
    D = np.diag([1.0, 1.0, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return P0 @ R.T + cQ

def dist(c, i, j): return float(np.linalg.norm(c[i] - c[j]))

def angle_deg(a, b, c):
    v1, v2 = a - b, c - b
    return float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)), -1.0, 1.0))))

def analyze_dataset():
    data = json.loads(CORE_DATASET_JSON)
    print("=" * 98)
    print("SECTION 1: EXACT MASS-WEIGHTED KINEMATICS & INERTIA DECOMPOSITION (DANCE 2026a SI)")
    print("=" * 98)
    summary = {}
    for entry in data:
        key = entry['key']
        labels, elems = entry['labels'], entry['elems']
        cR = np.array(entry['R'], dtype=float)
        cT = np.array(entry['TS'], dtype=float)
        cP = np.array(entry['P'], dtype=float)
        m = np.array([MASS[e] for e in elems])
        cRa = kabsch_align(cR, cT, m)
        cPa = kabsch_align(cP, cT, m)

        # Verify Eckart zero-translation and zero-angular-momentum conditions
        dRT = cT - cRa
        dTP = cPa - cT
        dRP = cPa - cRa
        assert np.linalg.norm(np.sum(m[:, None] * dRT, axis=0)) < 1e-10
        assert np.linalg.norm(np.sum(m[:, None] * np.cross(cT, dRT), axis=0)) < 1e-8

        mw_RT = np.sqrt(m)[:, None] * dRT
        mw_TP = np.sqrt(m)[:, None] * dTP
        mw_RP = np.sqrt(m)[:, None] * dRP
        s1 = float(np.linalg.norm(mw_RT))
        s2 = float(np.linalg.norm(mw_TP))
        sch = float(np.linalg.norm(mw_RP))

        # Exact quadratic-Lagrange mass-weighted TS tangent and path curvature
        t_TS = (s2 / (s1 + s2)) * (mw_RT / s1) + (s1 / (s1 + s2)) * (mw_TP / s2)
        t_norm = float(np.linalg.norm(t_TS))
        t_hat = t_TS / t_norm
        k_vec = 2.0 * (mw_TP / s2 - mw_RT / s1) / (s1 + s2)
        k_perp = k_vec - np.sum(k_vec * t_hat) * t_hat
        kappa_path = float(np.linalg.norm(k_perp) / (t_norm**2))

        ih = labels.index(entry['h_label'])
        id_ = labels.index(entry['d_label'])
        ia = labels.index(entry['a_label'])
        fHx_rt = float(np.sum(mw_RT[ih]**2) / s1**2)
        fHx_tan = float(np.sum(t_hat[ih]**2))

        def frac(arr, el):
            tot = float(np.sum(arr**2))
            return float(sum(np.sum(arr[i]**2) for i, e in enumerate(elems) if e == el) / tot)

        fH_rt, fN_rt, fFe_rt, fS_rt = [frac(mw_RT, e) for e in ('H', 'N', 'Fe', 'S')]
        fH_tan, fN_tan, fFe_tan, fS_tan = [frac(t_hat, e) for e in ('H', 'N', 'Fe', 'S')]

        # Separate transferring-H vs collective heavy-core subspace
        heavy_mask = np.ones(len(elems), dtype=bool); heavy_mask[ih] = False
        sH1 = float(np.linalg.norm(mw_RT[ih]))
        sH2 = float(np.linalg.norm(mw_TP[ih]))
        sH_ch = float(np.linalg.norm(mw_RP[ih]))
        sQ1 = float(np.linalg.norm(mw_RT[heavy_mask]))
        sQ2 = float(np.linalg.norm(mw_TP[heavy_mask]))
        sQ_ch = float(np.linalg.norm(mw_RP[heavy_mask]))
        vQ_RT = mw_RT[heavy_mask].ravel(); vQ_TP = mw_TP[heavy_mask].ravel()
        vQ_RP = vQ_RT + vQ_TP
        t_Q = float(np.dot(vQ_RT, vQ_RP) / np.dot(vQ_RP, vQ_RP))
        ang_H = float(np.degrees(np.arccos(np.clip(np.dot(mw_RT[ih], mw_TP[ih]) / (sH1 * sH2), -1.0, 1.0))))
        m_eff_rt = MASS['H'] / fHx_rt
        m_eff_tan = MASS['H'] / fHx_tan

        # Key bond distances & fixed-TS-heavy H-jump distance
        rDH = (dist(cRa, id_, ih), dist(cT, id_, ih), dist(cPa, id_, ih))
        rAH = (dist(cRa, ia, ih), dist(cT, ia, ih), dist(cPa, ia, ih))
        rDA = (dist(cRa, id_, ia), dist(cT, id_, ia), dist(cPa, id_, ia))
        u_DH_TS = (cT[ih] - cT[id_]) / dist(cT, id_, ih)
        u_AH_TS = (cT[ih] - cT[ia]) / dist(cT, ia, ih)
        dr_H_gated = float(np.linalg.norm((cT[ia] + rAH[2]*u_AH_TS) - (cT[id_] + rDH[0]*u_DH_TS)))
        ang_DHA = (angle_deg(cRa[id_], cRa[ih], cRa[ia]), angle_deg(cT[id_], cT[ih], cT[ia]), angle_deg(cPa[id_], cPa[ih], cPa[ia]))

        print(f"\n[{key}] V1={entry['V1']:.1f}, dE={entry['dE']:.1f} kcal/mol | Core N={len(labels)} (Full N={entry['n_full']})")
        print(f"  MW arc (core): s1={s1:.3f}, s2={s2:.3f}, s1+s2={s1+s2:.3f}, chord={sch:.3f} amu^(1/2)*A "
              f"[Full model: s1={entry['s1_full']:.3f}, s2={entry['s2_full']:.3f}; core/full s1^2={100*(s1/entry['s1_full'])**2:.1f}%]")
        print(f"  H vs Heavy (core): sH(R->TS)={sH1:.3f}, sH(TS->P)={sH2:.3f}, sQ(R->TS)={sQ1:.3f}, sQ(R->P)={sQ_ch:.3f} | "
              f"sQ/sH(R->TS)={sQ1/sH1:.2f} | t_Q={t_Q:.2f} | ang_H={ang_H:.1f} deg")
        print(f"  R->TS inertia (% of s1^2): {entry['h_label']}={100*fHx_rt:5.2f}%, allH={100*fH_rt:5.2f}%, "
              f"N={100*fN_rt:5.1f}%, Fe={100*fFe_rt:5.1f}%, S={100*fS_rt:5.1f}% | m_eff^(H)={m_eff_rt:.1f} amu")
        print(f"  TS tangent (% of t_hat^2): {entry['h_label']}={100*fHx_tan:5.2f}%, allH={100*fH_tan:5.2f}%, "
              f"N={100*fN_tan:5.1f}%, Fe={100*fFe_tan:5.1f}%, S={100*fS_tan:5.1f}% | m_eff_tan={m_eff_tan:.1f} amu | kappa_path={kappa_path:.3f}")
        print(f"  Bonds: {entry['d_label']}-{entry['h_label']}={rDH[0]:.3f}->{rDH[1]:.3f}->{rDH[2]:.3f} A | "
              f"{entry['a_label']}-{entry['h_label']}={rAH[0]:.3f}->{rAH[1]:.3f}->{rAH[2]:.3f} A | "
              f"D-A={rDA[0]:.3f}->{rDA[1]:.3f}->{rDA[2]:.3f} A | ang(D-H-A)={ang_DHA[0]:.1f}->{ang_DHA[1]:.1f}->{ang_DHA[2]:.1f} deg | dr_H_gated={dr_H_gated:.3f} A")

        if key.startswith("P1"):
            ih2 = labels.index(entry['h2_label']); is2b = labels.index(entry['s2b_label']); inb = labels.index(entry['nb_label'])
            rSH = (dist(cRa, is2b, ih2), dist(cT, is2b, ih2), dist(cPa, is2b, ih2))
            rNN = (dist(cRa, ia, inb), dist(cT, ia, inb), dist(cPa, ia, inb))
            print(f"  P1 secondary: S2B-H368={rSH[0]:.3f}->{rSH[1]:.3f}->{rSH[2]:.3f} A (untransferred at TS!) | Na-Nb={rNN[0]:.3f}->{rNN[1]:.3f}->{rNN[2]:.3f} A")
            assert abs(rSH[1] - rSH[0]) < 0.015
            assert fHx_rt < 0.025 and fH_rt < 0.035
        elif key.startswith("P2"):
            inb = labels.index(entry['nb_label']); icc = labels.index(entry['cc_label']); ife6 = labels.index('Fe145')
            rNN = (dist(cRa, inb, ia), dist(cT, inb, ia), dist(cPa, inb, ia))
            rCFe = (dist(cRa, icc, ife6), dist(cT, icc, ife6), dist(cPa, icc, ife6))
            dr_fe6 = float(np.linalg.norm(cT[ife6] - cRa[ife6]))
            print(f"  P2 heavy-bond rupture: Na-Nb={rNN[0]:.3f}->{rNN[1]:.3f}->{rNN[2]:.3f} A | Cc-Fe6={rCFe[0]:.3f}->{rCFe[1]:.3f}->{rCFe[2]:.3f} A | |dr(Fe6)|={dr_fe6:.3f} A")
            assert fH_rt < 0.14 and (fFe_rt + fN_rt) > 0.78
            assert ang_H > 90.0
        else:
            assert fHx_rt > 0.40 and t_Q < 0.10

        summary[key] = {
            'V1': entry['V1'], 'dE': entry['dE'], 'V2': entry['V1'] - entry['dE'],
            's1': s1, 's2': s2, 'sch': sch, 's1_full': entry['s1_full'], 's2_full': entry['s2_full'],
            'sH1': sH1, 'sH2': sH2, 'sH_ch': sH_ch, 'sQ1': sQ1, 'sQ2': sQ2, 'sQ_ch': sQ_ch,
            'fHx_rt': fHx_rt, 'fHx_tan': fHx_tan, 'm_eff_rt': m_eff_rt, 'm_eff_tan': m_eff_tan,
            'dr_H_gated': dr_H_gated, 't_Q': t_Q, 'ang_H': ang_H,
        }
    return summary


# =============================================================================
# PART 2: CONDITIONAL 1D QUANTUM TUNNELING BENCHMARKS (SCHRODINGER + ECKART)
# =============================================================================
def eckart_logP(E, V1, V2, nu_cm1):
    E_min = max(0.0, V1 - V2)
    if E <= E_min:
        return -np.inf
    hnu = nu_cm1 * CM1_TO_KCAL
    B = (np.sqrt(V1) + np.sqrt(V2))**2
    pref = (4.0 * np.pi / hnu) * np.sqrt(V1 * V2 / B)
    disc = 16.0 * V1 * V2 / (hnu**2) - 1.0
    x1 = pref * np.sqrt(E)
    x2 = pref * np.sqrt(E + V2 - V1)
    s = x1 + x2
    lnum = np.log(0.5) + s + np.log(-np.expm1(-2.0 * x1)) + np.log(-np.expm1(-2.0 * x2))
    if disc >= 0.0:
        d2pi = np.pi * np.sqrt(disc)
        mv = max(s, d2pi)
        lden = np.log(0.5) + mv + np.log(
            np.exp(s - mv) + np.exp(-s - mv) + np.exp(d2pi - mv) + np.exp(-d2pi - mv)
        )
    else:
        d2pi = np.pi * np.sqrt(-disc)
        lden = s + np.log(0.5 * (1.0 + np.exp(-2.0 * s)) + np.cos(d2pi) * np.exp(-s))
    return lnum - lden

def eckart_kappa(V1, V2, nu_cm1, T_K):
    if nu_cm1 <= 1e-6 or V1 <= 1e-6:
        return 1.0, V1
    beta = 1.0 / (R_KCAL * T_K)
    E_min = max(0.0, V1 - V2)
    E_max = V1 + 40.0 / beta
    def integ(E):
        lp = eckart_logP(E, V1, V2, nu_cm1)
        if not np.isfinite(lp): return 0.0
        arg = beta * (V1 - E) + lp
        return beta * np.exp(arg) if arg > -700 else 0.0
    grid = np.linspace(E_min + 1e-5, E_max, 1200)
    vals = np.array([integ(e) for e in grid])
    ep = float(grid[np.argmax(vals)])
    pts = sorted(set([E_min, max(E_min, ep - 3.0/beta), ep, min(E_max, ep + 3.0/beta), V1, E_max]))
    tot = sum(integrate.quad(integ, a, b, epsabs=1e-12, epsrel=1e-9, limit=150)[0] for a, b in zip(pts[:-1], pts[1:]) if b > a)
    return float(tot), ep

def schrodinger_1d_transmission(V_func, s_grid, E, V_left, V_right):
    """High-accuracy 1D quantum scattering P(E) via log-derivative Riccati propagation (no overflow down to 10^-300)."""
    if E <= max(V_left, V_right) + 1e-12:
        return 0.0
    kL = np.sqrt(2.0 * (E - V_left)) / HBAR_WU
    kR = np.sqrt(2.0 * (E - V_right)) / HBAR_WU
    a = 0.0
    log_b = np.log(kR)
    s_mid = 0.5 * (s_grid[:-1] + s_grid[1:])
    hs = np.diff(s_grid)
    Vs = V_func(s_mid)
    for n in range(len(hs) - 1, -1, -1):
        h = hs[n]
        dE = E - Vs[n]
        b = np.exp(log_b) if log_b > -300 else 0.0
        if dE < 0.0:
            kap = np.sqrt(-2.0 * dE) / HBAR_WU
            x = kap * h
            th = np.tanh(x)
            dr = kap - a * th
            di = -b * th
            denom2 = dr * dr + di * di
            nr = kap * (a - kap * th)
            a = (nr * dr + kap * b * di) / denom2
            log_sech = np.log(2.0) - x - np.log1p(np.exp(-2.0 * x))
            log_b = log_b + 2.0 * np.log(kap) + 2.0 * log_sech - np.log(denom2)
        else:
            k = np.sqrt(2.0 * dE) / HBAR_WU
            if k * h < 1e-8:
                continue
            c = np.cos(k * h); s = np.sin(k * h)
            dr = k * c - a * s
            di = -b * s
            denom2 = dr * dr + di * di
            nr = k * (a * c + k * s)
            ni = k * b * c
            a = (nr * dr + ni * di) / denom2
            log_b = log_b + 2.0 * np.log(k) - np.log(denom2)
    b = np.exp(log_b) if log_b > -300 else 0.0
    denom2 = a * a + (kL + b)**2
    log_T = np.log(4.0 * kL) + log_b - np.log(denom2)
    return float(np.exp(log_T)) if log_T > -700 else 0.0

def run_section2_1d(summary):
    print("\n" + "=" * 98)
    print("SECTION 2: CONDITIONAL 1D QUANTUM TUNNELING BENCHMARKS (SMOOTH BARRIER WIDTHS VS PURE-H ARC)")
    print("=" * 98)
    V1, V2, nu = 26.0, 41.0, 1500.0
    B = (np.sqrt(V1) + np.sqrt(V2))**2; A = V1 - V2
    L_e = np.sqrt(2.0 * V1 * V2 / (B * F_from_cm1(nu)))
    V_eck = lambda s: A * np.exp(np.clip(s/L_e,-50,50))/(1+np.exp(np.clip(s/L_e,-50,50))) + B * np.exp(np.clip(s/L_e,-50,50))/(1+np.exp(np.clip(s/L_e,-50,50)))**2
    sg = np.linspace(-12*L_e, 12*L_e, 4001)
    max_rel = 0.0
    for E in [5.0, 10.0, 15.0, 20.0, 26.0, 30.0]:
        Pn = schrodinger_1d_transmission(V_eck, sg, E, 0.0, A)
        Pa = float(np.exp(eckart_logP(E, V1, V2, nu)))
        max_rel = max(max_rel, abs(Pn - Pa) / Pa)
    print(f"  1D Schrodinger vs Analytic Eckart (P = 5e-18 to 0.99): max_rel_err = {max_rel:.2e} [PASS]")
    assert max_rel < 1e-4

    T = 298.15; beta = 1.0 / (R_KCAL * T)
    print(f"\n  Conditional 1D Coupled-Arc vs Frozen-Heavy Pure-H-Arc Benchmarks at T = {T:.2f} K:")
    print(f"  (Barrier widths modeled from R-TS-P mass-weighted arcs; no DFT IRC/Hessian available)")
    print(f"  {'State':11s} {'nu_Hrm':>6s} {'Tc(K)':>6s} {'SchHrm':>7s} {'EckHrm':>7s} {'Eck5%':>7s} {'Eck2x':>7s} {'KIEMEP':>7s} | {'nuHarc':>6s} {'k_Harc':>10s} {'Suppress':>10s}")
    for key, st in summary.items():
        V1, V2, s1, s2 = st['V1'], st['V2'], st['s1'], st['s2']
        def V_herm(s):
            out = np.zeros_like(s)
            mL = (s > -s1) & (s <= 0.0)
            mR = (s > 0.0) & (s < s2)
            mP = s >= s2
            uL = s[mL] / s1; uR = s[mR] / s2
            out[mL] = V1 * (1.0 - 3.0*uL**2 - 2.0*uL**3)
            out[mR] = (V1 - V2) + V2 * (1.0 - 3.0*uR**2 + 2.0*uR**3)
            out[mP] = V1 - V2
            return out
        sg_h = np.linspace(-s1 - 0.1, s2 + 0.1, 1001)
        Es = np.concatenate([np.linspace(0.5, V1-1.0, 32), np.linspace(V1-0.9, V1+12.0, 36)])
        Ps = np.array([schrodinger_1d_transmission(V_herm, sg_h, e, 0.0, V1-V2) for e in Es])
        kap_sch = float(np.trapezoid(beta * np.exp(np.clip(beta*(V1 - Es), -700, 700)) * Ps, Es))

        nu_hm = np.sqrt(cm1_from_F(6.0*V1/s1**2) * cm1_from_F(6.0*V2/s2**2))
        B_ = (np.sqrt(V1) + np.sqrt(V2))**2
        L5 = (s1 + s2) / (4.0 * np.arccosh(np.sqrt(20.0)))
        nu_e5 = cm1_from_F(2.0 * V1 * V2 / (B_ * L5**2))
        k_ehm, _ = eckart_kappa(V1, V2, nu_hm, T)
        k_e5, _  = eckart_kappa(V1, V2, nu_e5, T)
        k_e2x, _ = eckart_kappa(V1, V2, 2.0 * nu_e5, T)

        nu_e5_D = nu_e5 / np.sqrt(1.0 + (MASS['D']/MASS['H'] - 1.0) * st['fHx_tan'])
        k_e5_D, _ = eckart_kappa(V1, V2, nu_e5_D, T)
        kie_mep = k_e5 / k_e5_D

        L5_H = (st['sH1'] + st['sH2']) / (4.0 * np.arccosh(np.sqrt(20.0)))
        nu_Harc = cm1_from_F(2.0 * V1 * V2 / (B_ * L5_H**2))
        k_Harc, _ = eckart_kappa(V1, V2, nu_Harc, T)
        print(f"  {key:11s} {nu_hm:6.0f} {Tc_from_cm1(nu_hm):6.1f} {kap_sch:7.3f} {k_ehm:7.3f} {k_e5:7.3f} {k_e2x:7.3f} {kie_mep:7.3f} | "
              f"{nu_Harc:6.0f} {k_Harc:10.2e} {k_Harc/k_e5:10.2e}")
        assert abs(kap_sch - k_ehm) / k_ehm < 0.05


# =============================================================================
# PART 3: CONDITIONAL 2D MULTIDIMENSIONAL SENSITIVITY STUDY (GATED-ECKART & EVB)
# =============================================================================
class GatedEckart2D:
    """Heavy-Atom-Gated 2D Eckart-Reorganization PES V(q, Q) with closed-form turning curves."""
    def __init__(self, dQ, V1, dE, f_gate_iso, nu_H_cm1=None, L_H=None):
        self.dQ = float(dQ); self.V1 = float(V1); self.dE = float(dE); self.V2 = float(V1 - dE)
        self.L_tot = (np.sqrt(V1) + np.sqrt(self.V2))**2
        self.E_gate_iso = float(f_gate_iso) * self.V1
        if f_gate_iso < 1e-6:
            self.lam_Q = 0.0; self.B_H = self.L_tot; self.FQ = F_from_cm1(400.0)
            self.dQ_eff = 0.0; self.Q_iso = 0.0
        else:
            self.lam_Q = (np.sqrt(self.E_gate_iso) + np.sqrt(self.E_gate_iso - self.dE))**2
            self.B_H = self.L_tot - self.lam_Q
            self.dQ_eff = self.dQ
            self.FQ = 2.0 * self.lam_Q / (self.dQ_eff**2)
            self.Q_iso = (0.5 + self.dE / (2.0 * self.lam_Q)) * self.dQ_eff
        self.s_ts = 0.5 + self.dE / (2.0 * self.L_tot)
        self.Q_ts = self.s_ts * self.dQ_eff
        if L_H is not None:
            self.L_H = float(L_H)
            F_H = 2.0 * self.B_H * (self.s_ts * (1.0 - self.s_ts))**2 / (self.L_H**2)
            self.nu_H_cm1 = cm1_from_F(F_H)
        else:
            self.nu_H_cm1 = float(nu_H_cm1)
            F_H = F_from_cm1(nu_H_cm1)
            self.L_H = np.sqrt(2.0 * self.B_H * (self.s_ts * (1.0 - self.s_ts))**2 / F_H)
        self.q_ts = self.L_H * np.log(self.s_ts / (1.0 - self.s_ts))
        self.zT = np.array([self.q_ts, self.Q_ts])
        H = self.hess(self.q_ts, self.Q_ts)
        ev, ec = np.linalg.eigh(H)
        self.F_imag = -ev[0]; self.F_perp = ev[1]
        self.nu_imag = cm1_from_F(self.F_imag); self.nu_perp = cm1_from_F(self.F_perp)
        self.u_imag = ec[:, 0]
        if self.u_imag[0] < 0: self.u_imag = -self.u_imag
        self.nu_Q = cm1_from_F(self.FQ)

    def V(self, q, Q):
        s = 1.0 / (1.0 + np.exp(-np.clip(q / self.L_H, -60.0, 60.0)))
        VR = 0.5 * self.FQ * Q**2
        VP = self.dE + 0.5 * self.FQ * (Q - self.dQ_eff)**2
        return (1.0 - s) * VR + s * VP + self.B_H * s * (1.0 - s)

    def grad(self, q, Q):
        s = 1.0 / (1.0 + np.exp(-np.clip(q / self.L_H, -60.0, 60.0)))
        ds_dq = s * (1.0 - s) / self.L_H
        VR = 0.5 * self.FQ * Q**2; VP = self.dE + 0.5 * self.FQ * (Q - self.dQ_eff)**2
        return np.array([ds_dq * ((VP - VR) + self.B_H * (1.0 - 2.0 * s)), self.FQ * (Q - s * self.dQ_eff)])

    def grad_vec(self, q, Q):
        s = 1.0 / (1.0 + np.exp(-np.clip(q / self.L_H, -60.0, 60.0)))
        ds_dq = s * (1.0 - s) / self.L_H
        VR = 0.5 * self.FQ * Q**2; VP = self.dE + 0.5 * self.FQ * (Q - self.dQ_eff)**2
        return ds_dq * ((VP - VR) + self.B_H * (1.0 - 2.0 * s)), self.FQ * (Q - s * self.dQ_eff)

    def hess(self, q, Q):
        s = 1.0 / (1.0 + np.exp(-np.clip(q / self.L_H, -60.0, 60.0)))
        ds_dq = s * (1.0 - s) / self.L_H
        d2s_dq2 = ds_dq * (1.0 - 2.0 * s) / self.L_H
        VR = 0.5 * self.FQ * Q**2; VP = self.dE + 0.5 * self.FQ * (Q - self.dQ_eff)**2
        Hqq = d2s_dq2 * ((VP - VR) + self.B_H * (1.0 - 2.0 * s)) - 2.0 * self.B_H * ds_dq**2
        HqQ = -ds_dq * self.FQ * self.dQ_eff
        return np.array([[Hqq, HqQ], [HqQ, self.FQ]])

    def turning_q(self, Q, E, side):
        """Exact closed-form turning point q(Q) solving V(q, Q) = E, plus exact dq/dQ.
        side = -1 for reactant turning curve (s < s_ridge), +1 for product (s > s_ridge).
        """
        VR = 0.5 * self.FQ * Q**2
        VP = self.dE + 0.5 * self.FQ * (Q - self.dQ_eff)**2
        b = VP - VR + self.B_H
        disc = b*b - 4.0 * self.B_H * (E - VR)
        if disc <= 1e-18:
            s = np.clip(b / (2.0 * self.B_H), 1e-12, 1.0 - 1e-12)
            return float(self.L_H * np.log(s / (1.0 - s))), 0.0
        s = np.clip((b + side * np.sqrt(disc)) / (2.0 * self.B_H), 1e-12, 1.0 - 1e-12)
        q = self.L_H * np.log(s / (1.0 - s))
        gq, gQ = self.grad(q, Q)
        dq_dQ = -gQ / gq if abs(gq) > 1e-12 else 0.0
        return float(q), float(dq_dQ)

    def valid_Q_bounds(self, E):
        eps_E = 1e-6
        qR_lim = np.sqrt(2.0 * max(E - eps_E, 1e-9) / self.FQ)
        Q1_lo = max(-0.2 * self.dQ_eff, -qR_lim)
        Q1_hi = min(1.2 * self.dQ_eff, qR_lim)
        qP_lim = np.sqrt(2.0 * max(E - self.dE - eps_E, 1e-9) / self.FQ)
        Q2_lo = max(-0.2 * self.dQ_eff, self.dQ_eff - qP_lim)
        Q2_hi = min(1.2 * self.dQ_eff, self.dQ_eff + qP_lim)
        return (Q1_lo, Q1_hi), (Q2_lo, Q2_hi)

    def trace_full_mep(self, ds_step=0.006):
        def branch(sign):
            pts = [self.zT.copy(), self.zT + sign * 0.002 * self.u_imag]
            ss = [0.0, sign * 0.002]
            V_target = 0.005 if sign < 0 else self.dE + 0.005
            for _ in range(20000):
                z = pts[-1]
                if self.V(z[0], z[1]) <= V_target: break
                g = self.grad(z[0], z[1]); gn = np.linalg.norm(g)
                if gn < 1e-6: break
                h = ds_step if abs(z[0] - self.q_ts) < 5.0 * self.L_H else 2.5 * ds_step
                zm = z + 0.5 * h * (-g / gn)
                gm = self.grad(zm[0], zm[1]); gmn = np.linalg.norm(gm)
                if gmn < 1e-6: break
                z_new = z + h * (-gm / gmn)
                z_new[0] = np.clip(z_new[0], self.q_ts - 18.0*self.L_H, self.q_ts + 18.0*self.L_H)
                pts.append(z_new); ss.append(ss[-1] + sign * float(np.linalg.norm(z_new - z)))
            return np.array(ss), np.array(pts)
        sb, pb = branch(-1.0); sf, pf = branch(+1.0)
        s_mep = np.concatenate([sb[::-1][:-1], sf])
        p_mep = np.vstack([pb[::-1][:-1], pf])
        return s_mep, p_mep, self.V(p_mep[:, 0], p_mep[:, 1])

    def W_zct_exact(self, Es):
        """Converged W_zct(E) along steepest-descent MEP with cubic-spline turning-point roots + GL64."""
        if self.dQ_eff < 1e-8:
            Ws = []
            for E in Es:
                E_e = max(E, 1e-6)
                qa, _ = self.turning_q(0.0, E_e, -1)
                qb, _ = self.turning_q(0.0, E_e, +1)
                q_gl = qa + GL64_T * (qb - qa)
                Ws.append(W_PREF * (qb - qa) * np.sum(GL64_W * np.sqrt(np.maximum(0.0, self.V(q_gl, 0.0) - E_e))))
            return np.array(Ws)
        s_mep, _, V_mep = self.trace_full_mep(ds_step=0.006)
        cs_V = interpolate.CubicSpline(s_mep, V_mep)
        i0 = int(np.argmin(np.abs(s_mep)))
        Ws = []
        for E in Es:
            if E >= self.V1 - 1e-7:
                Ws.append(0.0); continue
            iL = i0
            while iL > 0 and V_mep[iL] > E: iL -= 1
            iR = i0
            while iR < len(s_mep) - 1 and V_mep[iR] > E: iR += 1
            sL = optimize.brentq(lambda s: float(cs_V(s)) - E, s_mep[iL], s_mep[min(iL+1, i0)]) if V_mep[iL] <= E else s_mep[iL]
            sR = optimize.brentq(lambda s: float(cs_V(s)) - E, s_mep[max(iR-1, i0)], s_mep[iR]) if V_mep[iR] <= E else s_mep[iR]
            s_pts = [sL, sL + 0.1*(sR-sL), sR - 0.1*(sR-sL), sR]
            tot = 0.0
            for a, b in zip(s_pts[:-1], s_pts[1:]):
                sg = a + GL64_T * (b - a)
                tot += (b - a) * np.sum(GL64_W * np.sqrt(np.maximum(0.0, cs_V(sg) - E)))
            Ws.append(W_PREF * tot)
        return np.array(Ws)

    def solve_lct_and_2d(self, E, K=6):
        """Converged LCT straight-line chord action W_lct(E) and 1/m-preconditioned spectral 2D geodesic
        action W_2d(E) with closed-form turning-point endpoints (guarantees W_2d <= W_lct to <1e-12).
        """
        if E >= self.V1 - 1e-7:
            return 0.0, 0.0, np.array([self.zT, self.zT])
        if self.dQ_eff < 1e-8:
            E_e = max(E, 1e-6)
            qa, _ = self.turning_q(0.0, E_e, -1)
            qb, _ = self.turning_q(0.0, E_e, +1)
            q_gl = qa + GL64_T * (qb - qa)
            W = W_PREF * (qb - qa) * np.sum(GL64_W * np.sqrt(np.maximum(0.0, self.V(q_gl, 0.0) - E_e)))
            return float(W), float(W), np.column_stack([np.linspace(qa, qb, 25), np.zeros(25)])

        (Q1_lo, Q1_hi), (Q2_lo, Q2_hi) = self.valid_Q_bounds(E)

        def lct_obj(x):
            Q1, Q2 = x[0], x[1]
            q1, dq1 = self.turning_q(Q1, E, -1)
            q2, dq2 = self.turning_q(Q2, E, +1)
            dq = q2 - q1; dQ = Q2 - Q1
            L = np.hypot(dq, dQ)
            if L < 1e-12:
                return 0.0, np.zeros(2)
            q_t = q1 + GL64_T * dq
            Q_t = Q1 + GL64_T * dQ
            dV = self.V(q_t, Q_t) - E
            eps = 1e-10
            srad = np.sqrt(dV*dV + eps*eps)
            pos = 0.5 * (dV + srad)
            f = np.sqrt(pos)
            df_dV = (0.5 / np.maximum(f, 1e-14)) * 0.5 * (1.0 + dV / srad)
            I = np.sum(GL64_W * f)
            W = W_PREF * L * I
            gq, gQ = self.grad_vec(q_t, Q_t)
            w_df = W_PREF * L * GL64_W * df_dV
            dW_dq1 = W_PREF * I * (-dq / L) + np.sum(w_df * gq * (1.0 - GL64_T))
            dW_dQ1 = W_PREF * I * (-dQ / L) + np.sum(w_df * gQ * (1.0 - GL64_T))
            dW_dq2 = W_PREF * I * ( dq / L) + np.sum(w_df * gq * GL64_T)
            dW_dQ2 = W_PREF * I * ( dQ / L) + np.sum(w_df * gQ * GL64_T)
            return float(W), np.array([dW_dQ1 + dW_dq1 * dq1, dW_dQ2 + dW_dq2 * dq2])

        q1_cands = np.unique(np.clip(np.concatenate([
            np.linspace(max(0.0, Q1_lo), Q1_hi * 0.995, 7),
            [self.Q_ts, self.Q_iso, 0.98 * Q1_hi]
        ]), Q1_lo + 1e-6, Q1_hi - 1e-6))
        q2_cands = np.unique(np.clip(np.concatenate([
            np.linspace(max(Q2_lo, 0.0), min(Q2_hi, self.dQ_eff), 7),
            [self.Q_ts, self.Q_iso, max(Q2_lo + 1e-4, self.Q_ts)]
        ]), Q2_lo + 1e-6, Q2_hi - 1e-6))
        best_val = np.inf; best_x = [q1_cands[-1], q2_cands[0]]
        for q1v in q1_cands:
            for q2v in q2_cands:
                val, _ = lct_obj([q1v, q2v])
                if val < best_val:
                    best_val = val; best_x = [q1v, q2v]
        res_lct = optimize.minimize(lct_obj, best_x, jac=True, method='L-BFGS-B',
                                    bounds=[(Q1_lo, Q1_hi), (Q2_lo, Q2_hi)],
                                    options={'ftol': 1e-14, 'gtol': 1e-10, 'maxiter': 100})
        Q1_opt, Q2_opt = res_lct.x if res_lct.fun <= best_val else best_x
        q1_l, _ = self.turning_q(Q1_opt, E, -1)
        q2_l, _ = self.turning_q(Q2_opt, E, +1)
        W_lct = float(W_PREF * np.hypot(q2_l - q1_l, Q2_opt - Q1_opt) *
                      np.sum(GL64_W * np.sqrt(np.maximum(0.0, self.V(q1_l + GL64_T*(q2_l-q1_l), Q1_opt + GL64_T*(Q2_opt-Q1_opt)) - E))))

        # Gauge-fixed monotonic-q 2D geodesic with 1/m mode preconditioning:
        # q(t) = (1-t)*q1 + t*q2, Q(t) = (1-t)*Q1 + t*Q2 + sum (y_m/m) sin(m*pi*t)
        ms = np.arange(1, K + 1, dtype=float)
        S_mat = np.sin(np.outer(GL64_T, ms * np.pi))
        dS_mat = (ms * np.pi) * np.cos(np.outer(GL64_T, ms * np.pi))

        def geo_obj(x):
            Q1, Q2 = x[0], x[1]
            b = x[2:2+K] / ms
            q1, dq1 = self.turning_q(Q1, E, -1)
            q2, dq2 = self.turning_q(Q2, E, +1)
            dq_dt = q2 - q1
            q_t = q1 + GL64_T * dq_dt
            Q_t = (1.0 - GL64_T) * Q1 + GL64_T * Q2 + S_mat @ b
            dQ_dt = (Q2 - Q1) + dS_mat @ b
            sp = np.sqrt(dq_dt**2 + dQ_dt**2 + 1e-16)
            dV = self.V(q_t, Q_t) - E
            eps = 1e-10
            srad = np.sqrt(dV*dV + eps*eps)
            pos = 0.5 * (dV + srad)
            f = np.sqrt(pos)
            df_dV = (0.5 / np.maximum(f, 1e-14)) * 0.5 * (1.0 + dV / srad)
            W = W_PREF * np.sum(GL64_W * f * sp)
            gq, gQ = self.grad_vec(q_t, Q_t)
            wf_sp = W_PREF * GL64_W * f / sp
            w_df_sp = W_PREF * GL64_W * df_dV * sp
            gb = (S_mat.T @ (w_df_sp * gQ) + dS_mat.T @ (wf_sp * dQ_dt)) / ms
            dW_dq1 = np.sum(w_df_sp * gq * (1.0 - GL64_T) - wf_sp * dq_dt)
            dW_dq2 = np.sum(w_df_sp * gq * GL64_T         + wf_sp * dq_dt)
            dW_dQ1 = np.sum(w_df_sp * gQ * (1.0 - GL64_T) - wf_sp * dQ_dt)
            dW_dQ2 = np.sum(w_df_sp * gQ * GL64_T         + wf_sp * dQ_dt)
            return float(W), np.concatenate([[dW_dQ1 + dW_dq1 * dq1, dW_dQ2 + dW_dq2 * dq2], gb])

        x0 = np.zeros(2 + K)
        x0[0] = Q1_opt; x0[1] = Q2_opt
        bounds = [(Q1_lo, Q1_hi), (Q2_lo, Q2_hi)] + [(-1.5 * m, 1.5 * m) for m in ms]
        res_geo = optimize.minimize(geo_obj, x0, jac=True, method='L-BFGS-B',
                                    bounds=bounds, options={'ftol': 1e-14, 'gtol': 1e-10, 'maxiter': 200})
        x = res_geo.x
        q1, _ = self.turning_q(x[0], E, -1)
        q2, _ = self.turning_q(x[1], E, +1)
        b = x[2:2+K] / ms
        q_t = q1 + GL64_T * (q2 - q1)
        Q_t = (1.0 - GL64_T) * x[0] + GL64_T * x[1] + S_mat @ b
        dQ_dt = (x[1] - x[0]) + dS_mat @ b
        W_2d = float(W_PREF * np.sum(GL64_W * np.sqrt(np.maximum(0.0, self.V(q_t, Q_t) - E)) * np.hypot(q2 - q1, dQ_dt)))
        ts = np.linspace(0.0, 1.0, 25)
        S25 = np.sin(np.outer(ts, ms * np.pi))
        if W_2d <= W_lct:
            path = np.column_stack([q1 + ts*(q2 - q1), (1-ts)*x[0] + ts*x[1] + S25@b])
        else:
            W_2d = W_lct
            path = np.column_stack([q1_l + ts*(q2_l - q1_l), (1-ts)*Q1_opt + ts*Q2_opt])
        return W_lct, W_2d, path

    def solve_canonical_rpi(self, T_K, N_beads=48, init_path=None):
        beta = 1.0 / (R_KCAL * T_K)
        tau_b = beta * HBAR_WU / (2.0 * N_beads)
        ds = np.linalg.norm(np.diff(init_path, axis=0), axis=1)
        s_cum = np.concatenate([[0.0], np.cumsum(ds)])
        s_new = np.linspace(0.0, s_cum[-1], N_beads + 1)
        Z = np.column_stack([np.interp(s_new, s_cum, init_path[:,0]), np.interp(s_new, s_cum, init_path[:,1])])
        dim = 2 * (N_beads + 1)
        gnorm = np.inf
        for _ in range(80):
            g = np.zeros((N_beads + 1, 2)); H = np.zeros((dim, dim))
            w_v = np.ones(N_beads + 1); w_v[0] = 0.5; w_v[-1] = 0.5
            for k in range(N_beads + 1):
                g[k] += tau_b * w_v[k] * self.grad(Z[k,0], Z[k,1])
                H[2*k:2*k+2, 2*k:2*k+2] += tau_b * w_v[k] * self.hess(Z[k,0], Z[k,1])
            inv_t = 1.0 / tau_b
            for k in range(N_beads):
                diff = Z[k+1] - Z[k]
                g[k] -= inv_t * diff; g[k+1] += inv_t * diff
                for d in range(2):
                    H[2*k+d, 2*k+d] += inv_t; H[2*k+2+d, 2*k+2+d] += inv_t
                    H[2*k+d, 2*k+2+d] -= inv_t; H[2*k+2+d, 2*k+d] -= inv_t
            gnorm = float(np.linalg.norm(g))
            if gnorm < 1e-10: break
            evals, evecs = np.linalg.eigh(H)
            step = evecs @ (-(evecs.T @ g.ravel()) / np.where(np.abs(evals) > 1e-8, evals, 1e-8))
            sn = float(np.linalg.norm(step))
            if sn > 0.25: step *= 0.25 / sn
            Z += step.reshape(N_beads + 1, 2)
        Vs = self.V(Z[:,0], Z[:,1])
        w_v = np.ones(N_beads + 1); w_v[0] = 0.5; w_v[-1] = 0.5
        S_half = np.sum(np.diff(Z, axis=0)**2) / (2.0 * tau_b) + tau_b * np.sum(w_v * Vs)
        S_over_hbar = float(2.0 * S_half / HBAR_WU)

        P = 2 * N_beads
        Z_full = np.vstack([Z[:-1], Z[:0:-1]])
        H_U = np.zeros((2*P, 2*P)); inv_t2 = 1.0 / (tau_b**2); B_P = 0.0
        for k in range(P):
            kp = (k + 1) % P
            B_P += float(np.sum((Z_full[kp] - Z_full[k])**2))
            H_U[2*k:2*k+2, 2*k:2*k+2] += self.hess(Z_full[k,0], Z_full[k,1])
            for d in range(2):
                H_U[2*k+d, 2*k+d] += inv_t2; H_U[2*kp+d, 2*kp+d] += inv_t2
                H_U[2*k+d, 2*kp+d] -= inv_t2; H_U[2*kp+d, 2*k+d] -= inv_t2
        ev_inst = np.linalg.eigvalsh(H_U)
        ns = np.arange(P)
        wn2 = (2.0 / tau_b)**2 * np.sin(np.pi * ns / P)**2
        ev_ref = np.concatenate([wn2[1:], wn2 + self.F_perp])
        ev_inst_nz = np.concatenate([ev_inst[:1], ev_inst[2:]])
        log_det_ratio = 0.5 * np.sum(np.log(ev_ref) - np.log(np.abs(ev_inst_nz)))
        pref_rpi = np.sqrt(2.0 * np.pi * P * B_P / (beta * HBAR_WU**2)) * np.exp(log_det_ratio)
        kap_rpi = float(pref_rpi * np.exp(beta * self.V1 - S_over_hbar))
        return S_over_hbar, kap_rpi, gnorm, int(np.sum(ev_inst < -1e-5)), float(abs(ev_inst[1])), Z

    def integrate_W_thermal(self, Es, Ws, T_K):
        """Microcanonical Kemble thermal transmission integral with monotone PCHIP interpolation of W(E)."""
        beta = 1.0 / (R_KCAL * T_K)
        Es_f = np.append(Es, self.V1)
        Ws_f = np.append(Ws, 0.0)
        pchip = interpolate.PchipInterpolator(Es_f, Ws_f)
        e_b = np.linspace(Es_f[0], self.V1, 2000)
        w_b = np.maximum(0.0, pchip(e_b))
        lp_b = np.where(2.0 * w_b > 500.0, -2.0 * w_b, -np.log1p(np.exp(np.minimum(2.0 * w_b, 500.0))))
        arg_b = beta * (self.V1 - e_b) + lp_b
        ib = np.where(arg_b > -700.0, beta * np.exp(np.maximum(arg_b, -700.0)), 0.0)
        k_below = float(np.trapezoid(ib, e_b))
        hnu = self.nu_imag * CM1_TO_KCAL
        e_a = np.linspace(self.V1, self.V1 + 35.0 / beta, 1000)
        x_a = 2.0 * np.pi * (e_a - self.V1) / hnu
        lp_a = np.where(x_a < 500.0, -np.log1p(np.exp(-np.minimum(x_a, 500.0))), 0.0)
        arg_a = beta * (self.V1 - e_a) + lp_a
        ia = np.where(arg_a > -700.0, beta * np.exp(np.maximum(arg_a, -700.0)), 0.0)
        return k_below + float(np.trapezoid(ia, e_a))


class CalibratedEVB2D:
    """Independent 2D PES family (Two-State Harmonic EVB) cross-checking PES-form sensitivity."""
    def __init__(self, dq, dQ, V1, dE, f_gate, nu_q=2000.0):
        self.dq = float(dq); self.dQ = float(dQ); self.V1 = float(V1); self.dE = float(dE); self.V2 = float(V1 - dE)
        self.Fq = F_from_cm1(nu_q)
        L_min = (np.sqrt(V1) + np.sqrt(self.V2))**2
        if 0.5 * self.Fq * dq**2 < (1.0 - f_gate) * L_min * 1.10:
            self.Fq = 2.0 * (1.0 - f_gate) * L_min * 1.15 / (dq**2)
        target_gate = f_gate * V1
        def raw_V(q, Q, FQ, Del, dE0):
            VR = 0.5*self.Fq*q**2 + 0.5*FQ*Q**2
            VP = dE0 + 0.5*self.Fq*(q - dq)**2 + 0.5*FQ*(Q - dQ)**2
            dif = 0.5*(VR - VP)
            return 0.5*(VR + VP) - np.sqrt(dif*dif + Del*Del)
        def stat_u(FQ, Del, dE0):
            v1d = lambda u: raw_V(u*dq, u*dQ, FQ, Del, dE0)
            rR = optimize.minimize_scalar(v1d, bounds=(-0.15, 0.35), method='bounded')
            rP = optimize.minimize_scalar(v1d, bounds=(0.65, 1.15), method='bounded')
            rT = optimize.minimize_scalar(lambda u: -v1d(u), bounds=(rR.x+1e-4, rP.x-1e-4), method='bounded')
            return rR.x, rR.fun, rT.x, -rT.fun, rP.x, rP.fun
        def resid(x):
            FQ, Del, dE0 = np.exp(x[0]), np.exp(x[1]), x[2]
            uR, vR, uT, vT, _, vP = stat_u(FQ, Del, dE0)
            rg = optimize.minimize_scalar(lambda q: raw_V(q, uT*dQ, FQ, Del, dE0), bounds=(uR*dq-0.5, uT*dq), method='bounded')
            return [(vT - vR) - V1, (vP - vR) - dE, (rg.fun - vR) - target_gate]
        uT_est = np.sqrt(V1) / (np.sqrt(V1) + np.sqrt(self.V2))
        FQ_i = 2.0 * target_gate / max((uT_est * dQ)**2, 1e-4)
        lam_i = 0.5*self.Fq*dq**2 + 0.5*FQ_i*dQ**2
        Del_i = max(0.5, (lam_i + dE)**2 / (4.0*lam_i) - V1)
        sol = optimize.root(resid, [np.log(FQ_i), np.log(Del_i), dE], method='hybr', tol=1e-10)
        if not sol.success:
            sol = optimize.root(resid, [np.log(FQ_i), np.log(max(1.0, Del_i)), dE], method='lm')
        assert np.max(np.abs(sol.fun)) < 1e-5
        self.FQ = float(np.exp(sol.x[0])); self.Delta = float(np.exp(sol.x[1])); self.dE0 = float(sol.x[2])
        uR, vR, uT, _, uP, _ = stat_u(self.FQ, self.Delta, self.dE0)
        self.V_offset = vR
        self.zR = np.array([uR*dq, uR*dQ]); self.zT = np.array([uT*dq, uT*dQ]); self.zP = np.array([uP*dq, uP*dQ])
        ev, _ = np.linalg.eigh(self.hess(self.zT[0], self.zT[1]))
        self.F_imag = -ev[0]; self.F_perp = ev[1]
        self.nu_imag = cm1_from_F(self.F_imag)

    def V(self, q, Q):
        VR = 0.5*self.Fq*q**2 + 0.5*self.FQ*Q**2
        VP = self.dE0 + 0.5*self.Fq*(q - self.dq)**2 + 0.5*self.FQ*(Q - self.dQ)**2
        dif = 0.5*(VR - VP)
        return 0.5*(VR + VP) - np.sqrt(dif*dif + self.Delta**2) - self.V_offset

    def grad(self, q, Q):
        VR = 0.5*self.Fq*q**2 + 0.5*self.FQ*Q**2
        VP = self.dE0 + 0.5*self.Fq*(q - self.dq)**2 + 0.5*self.FQ*(Q - self.dQ)**2
        dif = 0.5*(VR - VP); rad = np.sqrt(dif*dif + self.Delta**2)
        cR = 0.5*(1.0 - dif/rad); cP = 0.5*(1.0 + dif/rad)
        return np.array([self.Fq*(cR*q + cP*(q - self.dq)), self.FQ*(cR*Q + cP*(Q - self.dQ))])

    def hess(self, q, Q):
        VR = 0.5*self.Fq*q**2 + 0.5*self.FQ*Q**2
        VP = self.dE0 + 0.5*self.Fq*(q - self.dq)**2 + 0.5*self.FQ*(Q - self.dQ)**2
        dif = 0.5*(VR - VP); rad = np.sqrt(dif*dif + self.Delta**2)
        dd = np.array([0.5*self.Fq*self.dq, 0.5*self.FQ*self.dQ])
        return np.diag([self.Fq, self.FQ]) - (self.Delta**2 / rad**3) * np.outer(dd, dd)

    def solve_rpi(self, T_K, N_beads=48):
        beta = 1.0 / (R_KCAL * T_K); tau_b = beta * HBAR_WU / (2.0 * N_beads)
        Z = np.column_stack([np.linspace(0.05*self.dq, 0.95*self.dq, N_beads + 1), np.full(N_beads + 1, self.zT[1])])
        dim = 2 * (N_beads + 1)
        gnorm = np.inf
        for _ in range(90):
            g = np.zeros((N_beads + 1, 2)); H = np.zeros((dim, dim))
            w_v = np.ones(N_beads + 1); w_v[0] = 0.5; w_v[-1] = 0.5
            for k in range(N_beads + 1):
                g[k] += tau_b * w_v[k] * self.grad(Z[k,0], Z[k,1])
                H[2*k:2*k+2, 2*k:2*k+2] += tau_b * w_v[k] * self.hess(Z[k,0], Z[k,1])
            inv_t = 1.0 / tau_b
            for k in range(N_beads):
                diff = Z[k+1] - Z[k]
                g[k] -= inv_t * diff; g[k+1] += inv_t * diff
                for d in range(2):
                    H[2*k+d, 2*k+d] += inv_t; H[2*k+2+d, 2*k+2+d] += inv_t
                    H[2*k+d, 2*k+2+d] -= inv_t; H[2*k+2+d, 2*k+d] -= inv_t
            gnorm = float(np.linalg.norm(g))
            if gnorm < 1e-10: break
            evals, evecs = np.linalg.eigh(H)
            step = evecs @ (-(evecs.T @ g.ravel()) / np.where(np.abs(evals) > 1e-8, evals, 1e-8))
            sn = float(np.linalg.norm(step))
            if sn > 0.20: step *= 0.20 / sn
            Z += step.reshape(N_beads + 1, 2)
        Vs = self.V(Z[:,0], Z[:,1])
        w_v = np.ones(N_beads + 1); w_v[0] = 0.5; w_v[-1] = 0.5
        S_over_hbar = float(2.0 * (np.sum(np.diff(Z, axis=0)**2)/(2*tau_b) + tau_b*np.sum(w_v*Vs)) / HBAR_WU)
        P = 2 * N_beads; Z_full = np.vstack([Z[:-1], Z[:0:-1]])
        H_U = np.zeros((2*P, 2*P)); inv_t2 = 1.0 / (tau_b**2); B_P = 0.0
        for k in range(P):
            kp = (k + 1) % P; B_P += float(np.sum((Z_full[kp] - Z_full[k])**2))
            H_U[2*k:2*k+2, 2*k:2*k+2] += self.hess(Z_full[k,0], Z_full[k,1])
            for d in range(2):
                H_U[2*k+d, 2*k+d] += inv_t2; H_U[2*kp+d, 2*kp+d] += inv_t2
                H_U[2*k+d, 2*kp+d] -= inv_t2; H_U[2*kp+d, 2*k+d] -= inv_t2
        ev_inst = np.linalg.eigvalsh(H_U)
        ns = np.arange(P); wn2 = (2.0/tau_b)**2 * np.sin(np.pi*ns/P)**2
        ev_ref = np.concatenate([wn2[1:], wn2 + self.F_perp])
        ev_inst_nz = np.concatenate([ev_inst[:1], ev_inst[2:]])
        pref = np.sqrt(2.0*np.pi*P*B_P/(beta*HBAR_WU**2)) * np.exp(0.5*np.sum(np.log(ev_ref)-np.log(np.abs(ev_inst_nz))))
        return S_over_hbar, float(pref * np.exp(beta*self.V1 - S_over_hbar)), gnorm, int(np.sum(ev_inst < -1e-5)), float(Z[0,1]), float(Z[-1,1])


def make_pes_fixed_nu2d(dQ, V1, dE, f_iso, nu2d_target):
    if f_iso < 1e-6:
        return GatedEckart2D(dQ, V1, dE, f_gate_iso=0.0, nu_H_cm1=nu2d_target)
    nuH_opt = optimize.brentq(lambda x: GatedEckart2D(dQ, V1, dE, f_gate_iso=f_iso, nu_H_cm1=x).nu_imag - nu2d_target, 200.0, nu2d_target)
    return GatedEckart2D(dQ, V1, dE, f_gate_iso=f_iso, nu_H_cm1=nuH_opt)

def energy_grid(V1):
    return np.concatenate([np.linspace(0.25, V1*0.80, 15), np.linspace(V1*0.83, V1-0.10, 8)])

def run_section3_2d(summary):
    print("\n" + "=" * 98)
    print("SECTION 3: CONDITIONAL 2D MULTIDIMENSIONAL SENSITIVITY STUDY (ZCT, LCT, 2D-MICRO, 2D-RPI, EVB)")
    print("=" * 98)
    T = 298.15; beta = 1.0 / (R_KCAL * T)
    results_3 = {'3B': {}, '3C': {}, '3D': {}}

    # 3A. Validate 2D RPI (N=48 & N=96 bead convergence), K=6 vs K=10 spectral convergence, and RPI<>LCT regime check
    p1d = GatedEckart2D(5.0, 26.0, -15.0, 0.0, nu_H_cm1=1800.0)
    k_eck_ref, ep_ref = eckart_kappa(26.0, 41.0, 1800.0, T)
    _, _, path0 = p1d.solve_lct_and_2d(ep_ref, K=6)
    S48, k48, gn48, nneg48, ev0_48, _ = p1d.solve_canonical_rpi(T, N_beads=48, init_path=path0)
    S96, k96, gn96, nneg96, ev0_96, _ = p1d.solve_canonical_rpi(T, N_beads=96, init_path=path0)
    print(f"  3A. Converged 2D RPI & Spectral Geodesic Validation (T = {T:.2f} K):")
    print(f"      1D Eckart (V1=26, V2=41, nu=1800): N=48 S={S48:.4f}, k_RPI={k48:.2f}; N=96 S={S96:.4f}, k_RPI={k96:.2f} vs Exact={k_eck_ref:.2f} (ratio={k96/k_eck_ref:.3f})")
    assert nneg48 == 1 and nneg96 == 1 and ev0_48 < 1e-8 and ev0_96 < 1e-8
    assert gn48 < 1e-8 and gn96 < 1e-8 and abs(k96 / k_eck_ref - 1.0) < 0.08
    # Check K=6 vs K=10 thermal convergence & N=48 vs N=96 on coupled P2_35_1/2 f_iso=0.30
    st_chk = summary['P2_35_1/2']
    pes_chk = make_pes_fixed_nu2d(st_chk['sQ_ch'], st_chk['V1'], st_chk['dE'], 0.30, 1800.0)
    Es_chk = energy_grid(st_chk['V1'])
    Wl_chk, W6, W10, p_chk = [], [], [], []
    for E in Es_chk:
        wl, w6, p = pes_chk.solve_lct_and_2d(E, K=6)
        _, w10, _ = pes_chk.solve_lct_and_2d(E, K=10)
        Wl_chk.append(wl); W6.append(w6); W10.append(w10); p_chk.append(p)
    Wl_chk = np.array(Wl_chk); W6 = np.array(W6); W10 = np.array(W10)
    k6 = pes_chk.integrate_W_thermal(Es_chk, W6, T)
    k10 = pes_chk.integrate_W_thermal(Es_chk, W10, T)
    assert np.max(W10 - W6) <= 1e-9  # strict variational nesting W_{K=10} <= W_{K=6}
    imin_c = int(np.argmin(beta * Es_chk + 2.0 * W6))
    Sc48, kc48, _, nnc48, _, _ = pes_chk.solve_canonical_rpi(T, N_beads=48, init_path=p_chk[imin_c])
    Sc96, kc96, _, nnc96, _, Zc96 = pes_chk.solve_canonical_rpi(T, N_beads=96, init_path=p_chk[imin_c])
    Erpi_c = pes_chk.V(Zc96[0,0], Zc96[0,1])
    _, W_erpi_c, _ = pes_chk.solve_lct_and_2d(Erpi_c, K=6)
    S_leg_c = beta * Erpi_c + 2.0 * W_erpi_c
    S_rich = (4.0 * Sc96 - Sc48) / 3.0
    # Bidirectional RPI vs LCT regime demonstration on the same coupled PES (Tc = 412.2 K):
    # T = 298.15 K -> RPI < LCT; T = 90 K (deep tunneling) & T = 380 K (near Tc-) -> RPI > LCT
    kl_298 = pes_chk.integrate_W_thermal(Es_chk, Wl_chk, T)
    b90 = 1.0 / (R_KCAL * 90.0); kl_90 = pes_chk.integrate_W_thermal(Es_chk, Wl_chk, 90.0)
    _, kr_90, gn90, nn90, _, _ = pes_chk.solve_canonical_rpi(90.0, N_beads=64, init_path=p_chk[int(np.argmin(b90*Es_chk + 2.0*W6))])
    b380 = 1.0 / (R_KCAL * 380.0); kl_380 = pes_chk.integrate_W_thermal(Es_chk, Wl_chk, 380.0)
    _, kr_380, gn380, nn380, _, _ = pes_chk.solve_canonical_rpi(380.0, N_beads=48, init_path=p_chk[int(np.argmin(b380*Es_chk + 2.0*W6))])
    assert gn90 < 1e-8 and nn90 == 1 and gn380 < 1e-8 and nn380 == 1
    assert kc48 < kl_298 and kr_90 > kl_90 and kr_380 > kl_380
    print(f"      Coupled P2_35_1/2 (f_iso=0.30, 1800 cm^-1): k_2D(K=6)={k6:.3f} vs k_2D(K=10)={k10:.3f} (rel={abs(k6-k10)/k10:.2e})")
    print(f"      Bead convergence: N=48 (S={Sc48:.4f}, k_RPI={kc48:.2f}), N=96 (S={Sc96:.4f}, k_RPI={kc96:.2f}), S_Rich={S_rich:.4f} vs S_leg={S_leg_c:.4f} [PASS]")
    print(f"      RPI/LCT non-universality on same PES: T=90 K -> {kr_90/kl_90:.3f} (>1); T=298.15 K -> {kc48/kl_298:.3f} (<1); T=380 K -> {kr_380/kl_380:.3f} (>1) [PASS]")
    assert abs(k6 - k10) / k10 < 1e-4 and nnc48 == 1 and nnc96 == 1
    assert abs(S_rich - S_leg_c) / S_leg_c < 1e-4 and abs(kc48 - kc96) / kc96 < 0.01

    # 3B. Coupled 2D Tunneling Sensitivity at Fixed Saddle Curvature nu_2D# = 1800 and 1400 cm^-1
    print(f"\n  3B. Conditional 2D Sensitivity at Fixed Saddle Curvature nu_2D# = 1800 & 1400 cm^-1 (T = {T:.2f} K):")
    print("      [Exact invariants verified: W_2D(E) <= min(W_ZCT(E), W_LCT(E)), max(ZCT,LCT) <= 2Dinst,")
    print("       and S_RPI/hbar = min_E(beta*E + 2*W_2D); on these 12 coupled rows at 298.15 K, RPI < LCT via")
    print("       2D transverse fluctuation det (not universal across all T/PES; see bidirectional check in 3A)]")
    for nu2d in [1800.0, 1400.0]:
        print(f"\n  --- Fixed 2D Saddle Curvature nu_2D# = {nu2d:.0f} cm^-1 (Tc = {Tc_from_cm1(nu2d):.1f} K) ---")
        for key in ["P1_47_1/2", "P2_35_3/2", "P2_35_1/2"]:
            st = summary[key]
            V1, dE, dQ = st['V1'], st['dE'], st['sQ_ch']
            print(f"\n  [{key}] V1={V1:.0f}, dE={dE:.0f} kcal/mol, dQ_core={dQ:.3f} amu^(1/2)*A:")
            print(f"  {'f_iso':>5s} {'E_gate':>6s} {'ZCT':>8s} {'LCT':>8s} {'2Dinst':>8s} {'ddG_2D':>6s} {'RPI':>8s} {'S_RPI':>7s} {'S_leg':>7s} {'KIE_2D':>7s} {'Q_in->out':>12s}")
            for fg in [0.0, 0.30, 0.50, 0.65, 0.80]:
                pes = make_pes_fixed_nu2d(dQ, V1, dE, fg, nu2d)
                pesD = GatedEckart2D(dQ, V1, dE, f_gate_iso=fg, L_H=pes.L_H * SQRT_MD_MH)
                Es = energy_grid(V1)
                W_zct = pes.W_zct_exact(Es)
                W_lct, W_2d, paths = [], [], []
                for E in Es:
                    wl, w2, p = pes.solve_lct_and_2d(E, K=6)
                    W_lct.append(wl); W_2d.append(w2); paths.append(p)
                W_lct = np.array(W_lct); W_2d = np.array(W_2d)
                kz = pes.integrate_W_thermal(Es, W_zct, T)
                kl = pes.integrate_W_thermal(Es, W_lct, T)
                k2 = pes.integrate_W_thermal(Es, W_2d, T)
                # Rigorous mathematical variational invariants for microcanonical Maupertuis-Jacobi action
                assert np.max(W_2d - W_lct) <= 1e-6, f"Action violation W_2d > W_lct: {np.max(W_2d - W_lct)}"
                assert np.max(W_2d - W_zct) <= 1e-4, f"Action violation W_2d > W_zct: {np.max(W_2d - W_zct)}"
                assert max(kz, kl) <= k2 * (1.0 + 1e-4), f"Microcanonical Kemble ordering violation: {kz}, {kl}, {k2}"

                W_2d_D = np.array([pesD.solve_lct_and_2d(E, K=6)[1] for E in Es])
                k2_D = pesD.integrate_W_thermal(Es, W_2d_D, T)
                ddG2 = R_KCAL * T * np.log(k2)

                # Canonical 2D RPI (valid below crossover temperature Tc; at 1400 cm^-1 Tc=320.6 K is close to 298 K)
                phi = beta * Es + 2.0 * W_2d
                imin = int(np.argmin(phi))
                if nu2d >= 1600.0:
                    S_rpi, k_rpi, gn, nneg, ev0, Z_rpi = pes.solve_canonical_rpi(T, N_beads=48, init_path=paths[imin])
                    assert gn < 1e-8 and nneg == 1 and ev0 < 1e-8
                    E_rpi = pes.V(Z_rpi[0,0], Z_rpi[0,1])
                    _, W_erpi, _ = pes.solve_lct_and_2d(E_rpi, K=6)
                    S_leg = beta * E_rpi + 2.0 * W_erpi
                    assert abs(S_rpi - S_leg) / S_rpi < 5e-4, f"S_rpi={S_rpi} vs S_leg={S_leg}"
                    if fg > 0.0:
                        # At 298.15 K on these 12 coupled surfaces, 2D transverse fluctuation stiffening reduces RPI below LCT
                        assert k_rpi < kl, f"Expected k_rpi < kl at fg={fg}: {k_rpi} vs {kl}"
                    print(f"  {fg:5.2f} {pes.E_gate_iso:6.2f} {kz:8.2f} {kl:8.2f} {k2:8.2f} {ddG2:6.2f} {k_rpi:8.2f} {S_rpi:7.3f} {S_leg:7.3f} {k2/k2_D:7.2f} {Z_rpi[0,1]:5.2f}->{Z_rpi[-1,1]:5.2f}")
                    results_3['3B'][(nu2d, key, fg)] = (kz, kl, k2, k_rpi, k2/k2_D)
                else:
                    S_leg = float(phi[imin])
                    print(f"  {fg:5.2f} {pes.E_gate_iso:6.2f} {kz:8.2f} {kl:8.2f} {k2:8.2f} {ddG2:6.2f} {'(near Tc)':>8s} {'--':>7s} {S_leg:7.3f} {k2/k2_D:7.2f} {'--':>12s}")
                    results_3['3B'][(nu2d, key, fg)] = (kz, kl, k2, None, k2/k2_D)

    # 3C. Fixed Geometry-Anchored H-Jump Width L_H (sharp gated 0.15, full H arc 0.20) + Control Step
    print(f"\n  3C. Geometry-Anchored 2D Sensitivity (Fixed Assumed H-Jump Width L_H, T = {T:.2f} K):")
    for label, dQ, V1, dE, LH in [
        ("P1_47_1/2 gated L_H=0.15",  summary['P1_47_1/2']['sQ_ch'], 26.0, -15.0, 0.15),
        ("P1_47_1/2 H-arc L_H=0.20",  summary['P1_47_1/2']['sQ_ch'], 26.0, -15.0, 0.20),
        ("P2_35_3/2 gated L_H=0.15",  summary['P2_35_3/2']['sQ_ch'], 32.0, -37.0, 0.15),
        ("P2_35_3/2 H-arc L_H=0.20",  summary['P2_35_3/2']['sQ_ch'], 32.0, -37.0, 0.20),
        ("CTRL_47_1 H-arc L_H=0.27",  summary['CTRL_47_1']['sQ_ch'], 21.0, -26.0, 0.27),
    ]:
        print(f"\n  {label}:")
        Es = energy_grid(V1)
        for fg in [0.0, 0.30, 0.50, 0.65, 0.80]:
            pes = GatedEckart2D(dQ, V1, dE, f_gate_iso=fg, L_H=LH)
            pesD = GatedEckart2D(dQ, V1, dE, f_gate_iso=fg, L_H=LH * SQRT_MD_MH)
            W_H = np.array([pes.solve_lct_and_2d(E, K=6)[1] for E in Es])
            W_D = np.array([pesD.solve_lct_and_2d(E, K=6)[1] for E in Es])
            kH = pes.integrate_W_thermal(Es, W_H, T)
            kD = pesD.integrate_W_thermal(Es, W_D, T)
            ddG = R_KCAL * T * np.log(kH)
            print(f"    f_iso={fg:.2f} (Eg={pes.E_gate_iso:5.2f}, nu2D#={pes.nu_imag:5.0f} cm^-1): kappa_2D={kH:11.2e} (ddG={ddG:5.2f} kcal/mol) | KIE_2D={kH/kD:8.2f}")
            results_3['3C'][(label, fg)] = (pes.nu_imag, kH, ddG, kH/kD)

    # 3D. Cross-Check on Independent 2D PES Family: Calibrated Two-State Harmonic EVB (Direct 2D RPI)
    print(f"\n  3D. Independent 2D PES Cross-Check (Two-State EVB using Dance's Full H Arc sH1+sH2, T = {T:.2f} K):")
    for key in ["P1_47_1/2", "P2_35_1/2"]:
        st = summary[key]
        dq_arc = st['sH1'] + st['sH2']; dQ = st['sQ_ch']
        print(f"  [{key}] dq_arc={dq_arc:.3f}, dQ={dQ:.3f}, V1={st['V1']:.0f}, dE={st['dE']:.0f}:")
        for fg in [0.40, 0.55, 0.70, 0.85]:
            evb = CalibratedEVB2D(dq_arc, dQ, st['V1'], st['dE'], f_gate=fg, nu_q=2000.0)
            if Tc_from_cm1(evb.nu_imag) > T * 1.12:
                S_e, k_e, gn, nneg, qin, qout = evb.solve_rpi(T, N_beads=48)
                assert gn < 1e-8 and nneg == 1
                ddG_e = R_KCAL * T * np.log(k_e)
                print(f"    f_gate={fg:.2f} (nu2D#={evb.nu_imag:5.0f} cm^-1): kappa_EVB_RPI={k_e:8.2f} (ddG={ddG_e:4.2f} kcal/mol, S={S_e:.2f}, Q:{qin:.2f}->{qout:.2f})")
                results_3['3D'][(key, fg)] = (evb.nu_imag, k_e)
            else:
                k_eck, _ = eckart_kappa(st['V1']*(1.0-fg), st['V1']*(1.0-fg)+abs(st['dE']), evb.nu_imag, T)
                print(f"    f_gate={fg:.2f} (nu2D#={evb.nu_imag:5.0f} cm^-1, near/above Tc): kappa_Eck={k_eck:6.2f} (ddG={R_KCAL*T*np.log(k_eck):4.2f} kcal/mol)")
                results_3['3D'][(key, fg)] = (evb.nu_imag, k_eck)

    # 3E. Temperature Dependence Across Enzyme Turnover Range T = 293.15 - 310.15 K (f_iso = 0.30 and 0.55)
    print(f"\n  3E. Enzyme-Turnover Temperature Dependence (293.15 - 310.15 K, f_iso = 0.30 & 0.55, nu_2D# = 1400 & 1800 cm^-1):")
    for key in ["P1_47_1/2", "P2_35_3/2"]:
        st = summary[key]
        Es = energy_grid(st['V1'])
        for fg in [0.30, 0.55]:
            for nu2d in [1400.0, 1800.0]:
                pesH = make_pes_fixed_nu2d(st['sQ_ch'], st['V1'], st['dE'], fg, nu2d)
                pesD = GatedEckart2D(st['sQ_ch'], st['V1'], st['dE'], f_gate_iso=fg, L_H=pesH.L_H * SQRT_MD_MH)
                W_H = np.array([pesH.solve_lct_and_2d(E, K=6)[1] for E in Es])
                W_D = np.array([pesD.solve_lct_and_2d(E, K=6)[1] for E in Es])
                print(f"  [{key}] f_iso={fg:.2f}, nu_2D#={nu2d:.0f} cm^-1 (Tc={Tc_from_cm1(nu2d):.1f} K):")
                prev_kH = np.inf
                for Tk in [293.15, 298.15, 303.15, 310.15]:
                    kH = pesH.integrate_W_thermal(Es, W_H, Tk)
                    kD = pesD.integrate_W_thermal(Es, W_D, Tk)
                    assert kH < prev_kH  # strict temperature monotonicity
                    prev_kH = kH
                    print(f"    T={Tk:6.2f} K: kappa_2D(H)={kH:7.2f} (ddG={R_KCAL*Tk*np.log(kH):4.2f} kcal/mol) | kappa_2D(D)={kD:6.2f} | KIE_2D={kH/kD:5.2f}")

    # 3F. H/D/T Triple-Isotope Tunneling Swain-Schaad Exponent & Arrhenius KIE(T) Diagnostic (T = 298.15 K, nu_2D# = 1800 cm^-1)
    sc_HT_HD = (MASS['H']**-0.5 - MASS['T']**-0.5) / (MASS['H']**-0.5 - MASS['D']**-0.5)
    sc_HT_DT = (MASS['H']**-0.5 - MASS['T']**-0.5) / (MASS['D']**-0.5 - MASS['T']**-0.5)
    print(f"\n  3F. H/D/T Swain-Schaad Exponent & Physiological Arrhenius KIE(T) Diagnostic (nu_2D# = 1800 cm^-1; T=278.15..318.15 K; semiclassical ZPE: H/T:D/T = {sc_HT_DT:.2f}, H/T:H/D = {sc_HT_HD:.3f}):")
    Ts_arr = np.array([278.15, 293.15, 298.15, 303.15, 318.15])
    invRT = 1.0 / (R_KCAL * Ts_arr)
    for key in ["P1_47_1/2", "P2_35_3/2"]:
        st = summary[key]
        Es = energy_grid(st['V1'])
        print(f"  [{key}] V#={st['V1']:.0f}, dE={st['dE']:.0f}, dQ={st['sQ_ch']:.3f}:")
        prev_sse = np.inf
        prev_dEa = np.inf
        for fg in [0.00, 0.30, 0.55, 0.80]:
            pesH = make_pes_fixed_nu2d(st['sQ_ch'], st['V1'], st['dE'], fg, 1800.0)
            pesD = GatedEckart2D(st['sQ_ch'], st['V1'], st['dE'], f_gate_iso=fg, L_H=pesH.L_H * SQRT_MD_MH)
            pesT = GatedEckart2D(st['sQ_ch'], st['V1'], st['dE'], f_gate_iso=fg, L_H=pesH.L_H * SQRT_MT_MH)
            WH = np.array([pesH.solve_lct_and_2d(E, K=6)[1] for E in Es])
            WD = np.array([pesD.solve_lct_and_2d(E, K=6)[1] for E in Es])
            WT = np.array([pesT.solve_lct_and_2d(E, K=6)[1] for E in Es])
            kH = pesH.integrate_W_thermal(Es, WH, T)
            kD = pesD.integrate_W_thermal(Es, WD, T)
            kT = pesT.integrate_W_thermal(Es, WT, T)
            sse_dt = float(np.log(kH / kT) / np.log(kD / kT))
            sse_hd = float(np.log(kH / kT) / np.log(kH / kD))
            # Arrhenius fit of ln[KIE_tun(T)] = ln(A_H/A_D)_tun + dEa_tun(D-H)/(R*T) over 278.15..318.15 K
            ln_kie_T = np.array([np.log(pesH.integrate_W_thermal(Es, WH, Tk) / pesD.integrate_W_thermal(Es, WD, Tk)) for Tk in Ts_arr])
            dEa_DH, ln_AH_AD = np.polyfit(invRT, ln_kie_T, 1)
            AH_AD = float(np.exp(ln_AH_AD))
            assert sse_dt < prev_sse and sse_dt > sc_HT_DT
            assert dEa_DH < prev_dEa and dEa_DH > 0.0 and AH_AD < 1.0
            prev_sse = sse_dt
            prev_dEa = dEa_DH
            print(f"    f_iso={fg:.2f}: kH={kH:7.2f}, kD={kD:6.2f}, kT={kT:5.2f} | H/D={kH/kD:6.2f}, H/T={kH/kT:6.2f} | SSE(H/T:D/T)={sse_dt:4.2f} (H/T:H/D={sse_hd:5.3f}) | dEa_tun(D-H)={dEa_DH:4.2f} kcal/mol, (A_H/A_D)_tun={AH_AD:.3f}")
    return results_3


# =============================================================================
# PART 4: GATING CEILING PARAMETERIZATION, MORSE HEURISTICS, TURNOVER & KIE BOUND
# =============================================================================
def run_section4_bounds_and_turnover(summary, results_3):
    print("\n" + "=" * 98)
    print("SECTION 4: GATING CEILING (FUNCTION OF E_gate), MORSE HEURISTICS, TURNOVER & KIE FALSIFICATION")
    print("=" * 98)
    T = 298.15; beta = 1.0 / (R_KCAL * T); pref = KB_SI * T / H_PLANCK
    dG_exp = R_KCAL * T * np.log(pref / 1.0)

    # 4A. Explicit parametric heavy-atom-gating ceiling (NOT numerically PES-independent until E_gate is computed!)
    print(f"  4A. Heavy-Atom-Gating Ceiling as an Explicit Function of Unknown E_gate^iso (T = {T:.2f} K, dG#_exp = {dG_exp:.2f} kcal/mol):")
    print("      (Exact functional bound kappa_no_heavy_tun <= exp(beta*(V# - E_gate)); numerically conditional on E_gate!)")
    for key in ["P1_47_1/2", "P1_47_3/2", "P2_35_3/2", "P2_35_1/2"]:
        st = summary[key]; V1 = st['V1']; dE = st['dE']
        k_tst = pref * np.exp(-beta * V1)
        f_crit = dG_exp / V1
        print(f"      [{key}] V#={V1:.0f}, k_TST={k_tst:.3e} s^-1, k_req={1.0/k_tst:.2e} | m_H->0 ceiling blocks 1 s^-1 iff E_gate > {dG_exp:.2f} (f_iso > {f_crit:.3f}):")
        row = []
        for fg in [0.00, 0.30, 0.50, 0.65, 0.80]:
            Eg = fg * V1
            c_m0 = np.exp(beta * (V1 - Eg))
            k1d_18, _ = eckart_kappa(V1 - Eg, V1 - Eg - dE, 1800.0, T)
            row.append(f"f={fg:.2f}(Eg={Eg:4.1f}): ceil={c_m0:8.2e}, 1D_1800={k1d_18:6.1f}")
        print("        " + " | ".join(row[:3]))
        print("        " + " | ".join(row[3:]))

    # 4B. Heuristic gas-phase Morse N-N stretch benchmarks (order-of-magnitude motivation only, NOT ab initio E_gate)
    k_NN3 = F_from_cm1(2359.0) * (MASS['N'] / 2.0)
    De_NN3 = 228.0; alpha_NN3 = np.sqrt(k_NN3 / (2.0 * De_NN3))
    E_morse_P1 = De_NN3 * (1.0 - np.exp(-alpha_NN3 * 0.069))**2
    k_NN1 = F_from_cm1(1050.0) * (MASS['N'] / 2.0)
    De_NN1 = 65.0; alpha_NN1 = np.sqrt(k_NN1 / (2.0 * De_NN1))
    E_morse_P2 = De_NN1 * (1.0 - np.exp(-alpha_NN1 * 0.340))**2
    lam_min_P1 = (np.sqrt(26.0) + np.sqrt(41.0))**2
    lam_min_P2 = (np.sqrt(32.0) + np.sqrt(69.0))**2
    print(f"\n  4B. Heuristic Gas-Phase Morse N-N Stretch Benchmarks (NOT ab initio DFT E_gate):")
    print(f"      P1 N===N stretch (+0.069 A): k={k_NN3:.0f} kcal/(mol*A^2), E_Morse = {E_morse_P1:.2f} kcal/mol ({100*E_morse_P1/26.0:.1f}% of V#=26); Marcus lam_min = {lam_min_P1:.1f} kcal/mol")
    print(f"      P2 N-N   stretch (+0.340 A): k={k_NN1:.0f} kcal/(mol*A^2), E_Morse = {E_morse_P2:.2f} kcal/mol ({100*E_morse_P2/32.0:.1f}% of V#=32); Marcus lam_min = {lam_min_P2:.1f} kcal/mol")

    # 4C. Conditional Turnover Comparison Across BOTH Moderate (f_iso=0.55) AND Low-Gating / Sharp (f_iso=0.30, L_H=0.15) Corners
    zpe2_fac = float(np.exp(2.0 * beta))
    print(f"\n  4C. Conditional Turnover Comparison at T = {T:.2f} K (k_B*T/h = {pref:.3e} s^-1, k_exp = 1.0 s^-1 -> dG#_exp = {dG_exp:.2f} kcal/mol, -2 kcal/mol ZPE factor = {zpe2_fac:.2f}x):")
    print(f"  {'Pathway / State':14s} {'V#':>3s} {'k_TST(s^-1)':>11s} {'k_req':>9s} | {'k2D(0.55,1800)':>14s} {'k_q(0.55)':>10s} {'Gap55':>5s} | {'k2D(0.30,1800)':>14s} {'k_q(0.30)':>10s} {'Gap30':>5s}")
    for key in ["P1_47_1/2", "P1_35_3/2", "P1_47_3/2", "P2_35_3/2", "P2_47_3/2", "P2_35_1/2"]:
        st = summary[key]; V1 = st['V1']; Es = energy_grid(V1)
        k_tst = pref * np.exp(-beta * V1)
        k_req = 1.0 / k_tst
        pes_m = make_pes_fixed_nu2d(st['sQ_ch'], V1, st['dE'], 0.55, 1800.0)
        k_m = pes_m.integrate_W_thermal(Es, np.array([pes_m.solve_lct_and_2d(E, K=6)[1] for E in Es]), T)
        pes_l = make_pes_fixed_nu2d(st['sQ_ch'], V1, st['dE'], 0.30, 1800.0)
        k_l = pes_l.integrate_W_thermal(Es, np.array([pes_l.solve_lct_and_2d(E, K=6)[1] for E in Es]), T)
        kq_m = k_tst * k_m; kq_l = k_tst * k_l
        print(f"  {key:14s} {V1:3.0f} {k_tst:11.3e} {k_req:9.2e} | {k_m:14.1f} {kq_m:10.2e} {np.log10(1.0/kq_m):5.2f} | {k_l:14.1f} {kq_l:10.2e} {np.log10(1.0/kq_l):5.2f}")
        if key.startswith("P1"):
            assert kq_l < 1e-3
        elif key.startswith("P2"):
            assert kq_l < 1e-7
    # Control step evaluated separately at its low-gating parameters (f_iso=0.15 and 0.00, nu_2D#=1800 cm^-1)
    st_c = summary["CTRL_47_1"]; Es_c = energy_grid(st_c['V1']); k_tst_c = pref * np.exp(-beta * st_c['V1'])
    pes_c15 = make_pes_fixed_nu2d(st_c['sQ_ch'], st_c['V1'], st_c['dE'], 0.15, 1800.0)
    k_c15 = pes_c15.integrate_W_thermal(Es_c, np.array([pes_c15.solve_lct_and_2d(E, K=6)[1] for E in Es_c]), T)
    pes_c00 = make_pes_fixed_nu2d(st_c['sQ_ch'], st_c['V1'], st_c['dE'], 0.00, 1800.0)
    k_c00 = pes_c00.integrate_W_thermal(Es_c, np.array([pes_c00.solve_lct_and_2d(E, K=6)[1] for E in Es_c]), T)
    print(f"  CTRL_47_1 (V#=21, k_TST={k_tst_c:.3e} s^-1, k_req={1/k_tst_c:.2e}): at f_iso=0.15,1800 -> k2D={k_c15:.1f}, k_q={k_tst_c*k_c15:.2e} s^-1 (with -2 ZPE: {k_tst_c*k_c15*zpe2_fac:.2e}); at f_iso=0.00 -> k2D={k_c00:.1f}, k_q={k_tst_c*k_c00:.2e} s^-1")

    # Also explicitly report the sharpest coupled sensitivity corner (f_iso=0.30, L_H=0.15) & EVB f_gate=0.40
    print("\n  Extreme coupled sensitivity corners at T = 298.15 K (reconciled with Sections 3C & 3D):")
    k_tst_p1 = pref * np.exp(-beta * 26.0)
    k_tst_p2_32 = pref * np.exp(-beta * 32.0)
    k_tst_p2_34 = pref * np.exp(-beta * 34.0)
    nu_p1_15, k_p1_15, _, kie_p1_15 = results_3['3C'][("P1_47_1/2 gated L_H=0.15", 0.30)]
    nu_p2_15, k_p2_15, _, kie_p2_15 = results_3['3C'][("P2_35_3/2 gated L_H=0.15", 0.30)]
    _, k_p1_evb40 = results_3['3D'][("P1_47_1/2", 0.40)]
    _, k_p2_evb40 = results_3['3D'][("P2_35_1/2", 0.40)]
    print(f"      P1 47(1/2) [f_iso=0.30, L_H=0.15, nu2D#={nu_p1_15:.0f} cm^-1]: kappa={k_p1_15:.2e}, k_q={k_tst_p1*k_p1_15:.2e} s^-1 (gap={np.log10(1/(k_tst_p1*k_p1_15)):.2f} dec, KIE={kie_p1_15:.1f})")
    print(f"      P2 35(3/2) [f_iso=0.30, L_H=0.15, nu2D#={nu_p2_15:.0f} cm^-1]: kappa={k_p2_15:.2e}, k_q={k_tst_p2_32*k_p2_15:.2e} s^-1 (gap={np.log10(1/(k_tst_p2_32*k_p2_15)):.2f} dec, KIE={kie_p2_15:.1f})")
    print(f"      P1 47(1/2) [EVB f_gate=0.40]: kappa_RPI={k_p1_evb40:.2f}, k_q={k_tst_p1*k_p1_evb40:.2e} s^-1 (gap={np.log10(1/(k_tst_p1*k_p1_evb40)):.2f} dec)")
    print(f"      P2 35(1/2) [EVB f_gate=0.40]: kappa_RPI={k_p2_evb40:.2f}, k_q={k_tst_p2_34*k_p2_evb40:.2e} s^-1 (gap={np.log10(1/(k_tst_p2_34*k_p2_evb40)):.2f} dec)")
    # Unphysical zero-gating f_iso=0, L_H=0.15 corner (where tunneling WOULD exceed 1 s^-1, but with huge KIE)
    nu_p1_0, k_p1_0, _, kie_p1_0 = results_3['3C'][("P1_47_1/2 gated L_H=0.15", 0.00)]
    nu_p2_0, k_p2_0, _, kie_p2_0 = results_3['3C'][("P2_35_3/2 gated L_H=0.15", 0.00)]
    print(f"      Zero-gating limit [f_iso=0.00, L_H=0.15]: P1 k_q={k_tst_p1*k_p1_0:.2e} s^-1 (KIE={kie_p1_0:.0f}); P2 k_q={k_tst_p2_32*k_p2_0:.2e} s^-1 (KIE={kie_p2_0:.0f})")

    # 4D. KIE Falsification Bound (Pure-H Zero-Gating Limit Required to Reach k_quant = 1.0 s^-1)
    print(f"\n  4D. KIE Falsification Bound (Pure-H Zero-Gating Limit Required to Reach k_quant = 1.0 s^-1 at {T:.2f} K):")
    for label, V1, V2 in [("P1 47(1/2) [V#=26, dE=-15]", 26.0, 41.0),
                          ("P1 47(3/2) [V#=29, dE=-14]", 29.0, 43.0),
                          ("P2 35(3/2) [V#=32, dE=-37]", 32.0, 69.0),
                          ("P2 35(1/2) [V#=34, dE=-30]", 34.0, 64.0)]:
        k_req = 1.0 / (pref * np.exp(-beta * V1))
        nu_req = optimize.brentq(lambda x: np.log(eckart_kappa(V1, V2, x, T)[0]) - np.log(k_req), 1000.0, 4500.0)
        kH, _ = eckart_kappa(V1, V2, nu_req, T)
        kD, _ = eckart_kappa(V1, V2, nu_req / SQRT_MD_MH, T)
        kie_req = kH / kD
        print(f"      {label}: requires pure-H nu# >= {nu_req:6.0f} cm^-1 (Tc={Tc_from_cm1(nu_req):5.0f} K) -> forces KIE_tun = {kie_req:10.2e}")
        assert nu_req > 2500.0 and kie_req > 1900.0


if __name__ == '__main__':
    t0 = time.time()
    summary = analyze_dataset()
    run_section2_1d(summary)
    results_3 = run_section3_2d(summary)
    run_section4_bounds_and_turnover(summary, results_3)
    print("\n" + "=" * 98)
    print(f"ALL VERIFICATION CHECKS PASSED (elapsed: {time.time() - t0:.2f} s)")
    print("=" * 98)
