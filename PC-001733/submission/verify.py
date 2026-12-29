#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001733 (Revised):
"Finite-size circuit-level advantage from asymptotically good quantum LDPC codes"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network, no external files).
Reproduces and asserts EVERY algebraic, theorem-hypothesis departure, symplectic, MILP, fault-witness,
high-shot circuit-level Monte Carlo (with exact simultaneous 95% Clopper-Pearson confidence intervals),
direct matched-error-target memory comparison, universal Clifford+T architectural & error-budget audit
(across all 13 QT blocks + BB + HGP; no unsimulated codes), and scaling-law crossover extrapolation
reported in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import multiprocessing as mp
import resource
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csc_matrix, csr_matrix
from scipy.stats import beta as beta_dist


# =============================================================================
# EMBEDDED VERIFIED DATA (base-code schedules, exact HGP matrices, fault witnesses)
# All schedules and witnesses are independently verified from scratch below!
# =============================================================================

BASE_SCHEDULES = {
    '(6, 6, (1, 2, 6, 4, 5, 3), (1, 2, 6, 4, 5, 3))': (11, '12690837a90364572a631724a8953a126489913640857a3742096802831745a80153297651290786a625a4710336479812517568a302a209637853519a42862463581a96435179027a821604339a08615479a2340657a169358096a27153448a063597973450a864761803a92605784a9541680a9302357948a802a7961523549a0172745a6083a92431560a97348256a74390162718623a592a01643953850417a2'),
    '(6, 6, (1, 2, 3, 4, 5, 6), (1, 2, 6, 3, 5, 4))': (11, '1405936a806485a29740279a816210968735341602a795012647981705a9864320741a8502183754669578124078a026394a976315429a8461372a894351629a732148059702316468a5472938a5973460862543a79752436a89273610a85503218947531608a29510362a9812903564a314820a67273405a896894731023968a4150a3681250486a79530243697a215918a5430265874a01327965403154086a123'),
    '(6, 6, (1, 2, 6, 4, 5, 3), (1, 2, 5, 4, 6, 3))': (11, '28531069746a20538726910743873902654a20684953a05824a91653920814701647a52963a589021410a76532642751a838a3540671403612a75a80243761894321a75602985a316538a47203509a7681642a73981813745926937865a14a948627537a1934650a63924710958461a72832a65904081a5469259a1862341763a84595a839714637a4681051284a906314936a0250563a9178374025189306187259'),
    '(6, 6, (1, 2, 6, 4, 5, 3), (1, 2, 3, 4, 5, 6))': (11, '73a41806557a24963823871946554a36912865a07834942a36985741528a90720643a57831765a4085409763817528a91304107653a29a3867450521a879033409a6581a945628707418a3950172684590825641a73a78542916916205a74a81423957947230651a87523961832947a51863729a14974805a210312987a61520874a339826504739a04516203624a7980562a713401429658a2150437a912506748a'),
    '(6, 6, (1, 2, 3, 4, 5, 6), (1, 2, 4, 5, 3, 6))': (11, '69a5430276a729105379a3451263972801456a745239176a0142858a902637139a17608559a24816701923a768302a6784941287a69320463958a402931a675108a2964502947863401723956140a735928a4762510829a3650169a2781459546a172348567912057a839102a38962501a375164020867491322530486a90172843964235169a8130257689261745a98714623a8921930546a326481a97690351a84'),
    '(8, 6, (1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 5, 6, 3, 4))': (14, 'dca4b8591720cda280546371dcb3286a57919cdb461a3287cdb6591708a3bcd15720843acad6753294b8dcb8a2537694bad9260c4158cdb1809a7436dbc324761985b9da08c1342720378bd4c156401b79a23dc8130465bc728902145b8a3cd930529786da4c2107c936b5a41028395adb67401cba856937302d789acb65210a65b37984310468ac57b9210594683c7a5917468cd032562b7adc931048725b9a6103528cdb9361405367a984b0126b493c7da12079b68a543012628dcab953013596dc8b701297d4b8a5c0129cd8356470125dc3791a8024896245a71bdc450293678dca79a352684dbc83a561794dbca42810753db9b94807213daca71943652dcb1502783acbd9176543a28dcb28571b694cadb17324986dac4621b0738dc9'),
    '(6, 6, (1, 2, 3, 4, 5, 6), (1, 2, 5, 6, 4, 3))': (11, '3601875942701a34853019547681406239a702154836712035698701697823a10296a84721487956aa9648071295a31802489a73612569a178035a782056437a94825369a532086189a154607985620473463021795387620a49809413a67528430a79617243a891537426a9743602a58724513a980843517a9546379012752a864139a28753604196870235973a8042843a96251a6538420146297513097a546302'),
    '(6, 6, (1, 2, 3, 4, 5, 6), (1, 2, 5, 4, 6, 3))': (11, '20584a61902318764930185692a014769328204957368914a3685703567a41920653a47902174953a978604a53a963271549a627048195a2174087a9185236a6348057296a1082437a46209518a43516921724538a6805431a6951672398a741680a93734502a68342610a781526907a440573891a7104258693715980423876a50243a64981756831570426843721506a92470158754a206139a46807586a279043'),
    '(8, 6, (1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 4, 5, 3, 6))': (14, 'cad8b7194235dbc7a0561829cbd2498a7365dcb831972a56dbc37815a942cbd25964370adca645391b72bad487035196dbc634801279dcb2a8679340bdc8519637a2c9d703a15468102acd5b896320356c974a8113067ac29b84012769b835c41205a6397cb80321dca8b547503b9ac41d87021cdb35467a2109a8bd74360124d598a7c6301b74ca8259120a97458bd6bc89d247a06159384ab7c12058b7692ad103684cbda57123538c97a6b2101cdb943865029b74d65c8032a6b87c492031958a674d321076c9a5843012645c27a891035a78496cb13053067b849dca25a601894cbd39651804abcd4063a5791dbc42a038516bcd84137c520db6852641973dba87943b165cad29460ab35d8c361289754dbc913a74256cdb73a415286d9c'),
    '(8, 6, (1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 6, 4, 5, 3))': (14, '9cd024165b8ad8a4137c62b0bcd24536a87198dc5ba06124cbd7430a2915adc9b0184362cdb634985a70cbd89234715a9bc5a3620748cbd183659247bcd0a8172653cbd179a345062015a7c3b964310ba24576891407a68db5391204857d9c36032bac9854d720135dc49a8601639478b2cd105a7684db9c03162798ac5d2019a8c76543402d6ac53b711304865dca97945837d6b20183c6a497b02169d537a842016d549a78c031b3648a79510257b2cd948301576dab941230a4c59bd2831034a9c867521092b8da57403185b7c3a6d0428d3574cb912031578b26ac9d641578a29dcb074265139bdc42769083cdba6ac791043bd8690432ac5db88324675abd9c024319576bcda4c608312d9b78950a214dcb715483902dba1795a2086cdb'),
    '(8, 6, (1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 6, 5, 4, 3))': (14, 'adc06354872bcbd3172a9846bcd693a78145bcd54927683aadcb56093274dac42189b367bcd13849a056cdb980243a65acd035784912cbd8a6259437bcd793184526abd273468c19204756cbd981201c7ad96b581309ac7db658403d89ba2c760126ad3c578910236d485ca9207b4c56139d102a34b8759c01289653a4bc420ad6c8b371301c72869b5421054bad796c34ab968751028b94ac635021ca57d9b461206c854b79a031b4a76895c102d2a83c76b510a89b7562410396b5347a8012b376d98ac1409548ab27c01383796bd542015c6784a2b13023179640adb8120695834cd7097345821cba46831a597dbc715a38069bcd26185a4c3db909245a1b36d707324b518adc134802697dac85b917460dca4a9786521dcb928536017adb'),
    '844x844_bonus': (21, '6ce2j574dfb0h9i1ce90bj83a761i542de30a742k9g8cif198g07c13eij2afb69c60dgj4hei2bk13db90fc51jak72h64feb08ci197a3hdg29ig3caj12e46b580fda1e6928b537gh08cj3ai1069g5k2e7e781if32j9c46gd0acb0j592kid8g1f7g5i287h3bc60f9d19ec1g5b3f6a048h2j8d297a3h6f01ge48760eba49dh2f3c1c45jh29g8d3k67aea98k2e3ghb5j4d7i856k30ej7a4gf2bhb3ak54ge62hj7c0f8d5kh07fbg1cei9ja9ck5h4jb17g863fb7ak692hd4cie8jg6bej7i4k302d19ch597j2d6kgabh4ecfb56jh8gkcf1ida2e7a9k46fde1hg3j5i6b7k213ige8h9a4jbcekg18hf3dj569i4a9fdbeg172jc38icagk34de82ji56fhf67kb3ejda4g8c5i349e5b862dah07gc29hj36f41acd07e58gb51a9j034e2if635g42dhcbej60a98416i2ace5h3g0dbf17aj425d0gif3b6k1ih54bg92c6d07a81gfh4ci72d8a05e935dg4h697kjc08af03c64bf75j8i19he6k2j4aid17cb08e90a481jec3b972gfd6g8f524h3eaj09cb2eh41d386kia05793b9i2e586fkh1dag2fae461g3hdi07bcj8cah4g5i30ekdb7h270ged9kif4jc8ahfadji78g6b1k5c9dc31f92bj5i6kehakeb5jc7hg219if34g8eah341i95bk6dch9j2eg63if75ka8dj462g813f0ehid95hd9cgf2bka4ji367fhgdk7eic193j6baj5c3i46fdh02ka9bd1b7eh9ik85gj36ci3f7hca5k8e2j69dhd39j1b6e02fkca8k6ibf8d1h75gj2cafc84ji7gh506kad3'),
}

HGP_DATA = {
    'HGP-225': {'L': 3, 'd_exact': 6, 'k': 9, 'n': 225, 'H_rows': [[0, 4, 8, 10], [1, 3, 4, 6], [5, 6, 10, 11], [2, 3, 5, 7], [0, 2, 9, 10], [2, 4, 5, 9], [0, 1, 6, 8], [1, 7, 8, 11], [3, 7, 9, 11]]},
    'HGP-400': {'L': 4, 'd_exact': 6, 'k': 16, 'n': 400, 'H_rows': [[3, 7, 11, 15], [4, 6, 10, 12], [1, 5, 9, 10], [1, 5, 11, 15], [2, 4, 7, 14], [2, 4, 5, 11], [6, 8, 9, 13], [0, 8, 9, 10], [0, 1, 12, 13], [6, 13, 14, 15], [3, 7, 8, 14], [0, 2, 3, 12]]},
    'HGP-625': {'L': 5, 'd_exact': 8, 'k': 25, 'n': 625, 'H_rows': [[8, 9, 11, 12], [6, 8, 11, 18], [1, 4, 18, 19], [0, 13, 16, 17], [2, 5, 10, 15], [2, 5, 7, 12], [4, 11, 14, 16], [3, 4, 13, 17], [0, 5, 15, 17], [6, 7, 12, 13], [1, 8, 15, 18], [3, 7, 14, 16], [6, 9, 10, 14], [0, 2, 9, 19], [1, 3, 10, 19]]},
    'HGP-900': {'L': 6, 'd_exact': 8, 'k': 36, 'n': 900, 'H_rows': [[0, 3, 10, 22], [13, 19, 20, 23], [0, 6, 10, 18], [5, 12, 13, 18], [2, 11, 14, 17], [5, 18, 21, 23], [2, 4, 16, 23], [5, 7, 14, 21], [7, 9, 11, 22], [3, 6, 15, 20], [9, 19, 20, 22], [4, 12, 15, 16], [1, 2, 4, 8], [9, 13, 17, 21], [6, 8, 10, 19], [1, 14, 15, 16], [0, 3, 7, 12], [1, 8, 11, 17]]},
}

CIRC_WITNESSES = {
    'BB-72_R3_Z': [4, 13, 22, 25, 28, 34],
    'BB-144_R2_X': [806, 807, 1005, 1242, 1313, 1347, 1363, 1371, 1380, 1386],
    'HGP-225_R2_Z': [2439, 2511, 2552, 2754, 2772, 2781],
    'HGP-400_R2_Z': [2359, 2580, 2652, 3085, 3757, 4381],
    'QT-144-seq_R2_Z': [1960, 2079, 2097, 2237, 2268, 2402, 2416],
    'QT-144-seq_R2_X': [1142, 1290, 1442, 1445, 1448, 1698, 1770],
    'QT-144-int_R2_Z': [799, 1081, 1083, 1118, 1166, 1178, 1179, 1223, 1265, 1457],
    'QT-144-int_R2_X': [36, 395, 627, 803, 936, 939, 1054, 1266, 1533],
}

H633 = np.array([
    [1, 0, 0, 0, 1, 1],
    [0, 1, 0, 1, 0, 1],
    [0, 0, 1, 1, 1, 0],
], dtype=np.uint8)
G633 = np.array([
    [0, 1, 1, 1, 0, 0],
    [1, 0, 1, 0, 1, 0],
    [1, 1, 0, 0, 0, 1],
], dtype=np.uint8)

H844 = np.array([
    [1, 0, 0, 0, 0, 1, 1, 1],
    [0, 1, 0, 0, 1, 0, 1, 1],
    [0, 0, 1, 0, 1, 1, 0, 1],
    [0, 0, 0, 1, 1, 1, 1, 0],
], dtype=np.uint8)
G844 = np.array([
    [0, 1, 1, 1, 1, 0, 0, 0],
    [1, 0, 1, 1, 0, 1, 0, 0],
    [1, 1, 0, 1, 0, 0, 1, 0],
    [1, 1, 1, 0, 0, 0, 0, 1],
], dtype=np.uint8)


def decode_sched(s):
    return [int(ch, 36) for ch in s]


# =============================================================================
# GF(2) LINEAR ALGEBRA & CODE CONSTRUCTORS
# =============================================================================

def gf2_rank(M):
    A = (M.astype(np.uint8) & 1)
    m, n = A.shape
    n_words = (n + 63) // 64
    padded = np.zeros((m, n_words * 64), dtype=np.uint8)
    padded[:, :n] = A
    bits = np.ascontiguousarray(np.packbits(padded, axis=1, bitorder="little")).view(np.uint64)
    rank = 0
    for col in range(n):
        w = col >> 6
        mask = np.uint64(1) << np.uint64(col & 63)
        piv = -1
        for r in range(rank, m):
            if bits[r, w] & mask:
                piv = r
                break
        if piv == -1:
            continue
        if piv != rank:
            tmp = bits[rank].copy(); bits[rank] = bits[piv]; bits[piv] = tmp
        below = (bits[rank + 1:, w] & mask) != 0
        if np.any(below):
            bits[rank + 1:][below] ^= bits[rank]
        rank += 1
    return rank


def gf2_rref_and_nullspace(M):
    A = (M.astype(np.uint8) & 1).copy()
    m, n = A.shape
    pivots = []
    r = 0
    for c in range(n):
        idx = np.where(A[r:, c])[0]
        if len(idx) == 0:
            continue
        piv = r + int(idx[0])
        if piv != r:
            A[[r, piv]] = A[[piv, r]]
        mask = A[:, c].astype(bool)
        mask[r] = False
        if np.any(mask):
            A[mask] ^= A[r]
        pivots.append(c)
        r += 1
        if r == m:
            break
    piv_set = set(pivots)
    free_cols = [c for c in range(n) if c not in piv_set]
    null_basis = np.zeros((len(free_cols), n), dtype=np.uint8)
    for fi, fc in enumerate(free_cols):
        null_basis[fi, fc] = 1
        for ri, pc in enumerate(pivots):
            if A[ri, fc]:
                null_basis[fi, pc] = 1
    return A[:r], pivots, null_basis


def css_logical_basis(HX, HZ):
    n = HX.shape[1]
    _, _, kerZ = gf2_rref_and_nullspace(HZ)
    _, _, kerX = gf2_rref_and_nullspace(HX)
    rX_rref, pivX, _ = gf2_rref_and_nullspace(HX)
    LX_list = []
    cur_rref, cur_pivs = rX_rref.copy(), list(pivX)
    for v in kerZ:
        w = v.copy()
        for ri, pc in enumerate(cur_pivs):
            if w[pc]: w ^= cur_rref[ri]
        if np.any(w):
            LX_list.append(v.copy())
            cur_rref = np.vstack([cur_rref, w[None, :]])
            cur_pivs.append(int(np.where(w)[0][0]))
    LX = np.array(LX_list, dtype=np.uint8)

    rZ_rref, pivZ, _ = gf2_rref_and_nullspace(HZ)
    LZ_list = []
    cur_rref, cur_pivs = rZ_rref.copy(), list(pivZ)
    for v in kerX:
        w = v.copy()
        for ri, pc in enumerate(cur_pivs):
            if w[pc]: w ^= cur_rref[ri]
        if np.any(w):
            LZ_list.append(v.copy())
            cur_rref = np.vstack([cur_rref, w[None, :]])
            cur_pivs.append(int(np.where(w)[0][0]))
    LZ = np.array(LZ_list, dtype=np.uint8)
    k = LX.shape[0]
    assert LZ.shape[0] == k
    G = (LX.astype(np.int32) @ LZ.T.astype(np.int32)) % 2
    aug = np.hstack([G.astype(np.uint8), np.eye(k, dtype=np.uint8)])
    for c in range(k):
        piv = c + int(np.where(aug[c:, c])[0][0])
        if piv != c: aug[[c, piv]] = aug[[piv, c]]
        mask = aug[:, c].astype(bool); mask[c] = False
        if np.any(mask): aug[mask] ^= aug[c]
    LZ = ((aug[:, k:].T.astype(np.int32) @ LZ.astype(np.int32)) % 2).astype(np.uint8)
    assert np.array_equal((LX.astype(np.int32) @ LZ.T.astype(np.int32)) % 2, np.eye(k, dtype=np.int32))
    assert not np.any((HZ.astype(np.int32) @ LX.T.astype(np.int32)) % 2)
    assert not np.any((HX.astype(np.int32) @ LZ.T.astype(np.int32)) % 2)
    return LX, LZ


def low_wt_basis(H_stab, L_init, n_trials=100, seed=42):
    rng = np.random.default_rng(seed)
    k, n = L_init.shape
    best = L_init.copy(); best_w = best.sum(1)
    r_s = gf2_rank(H_stab)
    n_words = (n + 63) // 64
    for _ in range(n_trials):
        perm = rng.permutation(n)
        A = H_stab[:, perm]
        m = A.shape[0]
        pad = np.zeros((m, n_words * 64), dtype=np.uint8); pad[:, :n] = A
        bits = np.ascontiguousarray(np.packbits(pad, axis=1, bitorder="little")).view(np.uint64)
        pivs = []; r = 0
        for c in range(n):
            w = c >> 6; mask = np.uint64(1) << np.uint64(c & 63)
            piv = -1
            for rr in range(r, m):
                if bits[rr, w] & mask: piv = rr; break
            if piv == -1: continue
            if piv != r: tmp = bits[r].copy(); bits[r] = bits[piv]; bits[piv] = tmp
            bel = (bits[r + 1:, w] & mask) != 0
            if np.any(bel): bits[r + 1:][bel] ^= bits[r]
            pivs.append((r, c)); r += 1
            if r == r_s: break
        padL = np.zeros((k, n_words * 64), dtype=np.uint8); padL[:, :n] = L_init[:, perm]
        lbits = np.ascontiguousarray(np.packbits(padL, axis=1, bitorder="little")).view(np.uint64)
        for rr, cc in pivs:
            w = cc >> 6; mask = np.uint64(1) << np.uint64(cc & 63)
            hit = (lbits[:, w] & mask) != 0
            if np.any(hit): lbits[hit] ^= bits[rr]
        unp = np.unpackbits(lbits.view(np.uint8), axis=1, bitorder="little")[:, :n]
        for i in range(k):
            wt = int(unp[i].sum())
            if wt < best_w[i]:
                best_w[i] = wt; v = np.zeros(n, dtype=np.uint8); v[perm] = unp[i]; best[i] = v
    return best


def parse_cycle_perm(cycles, deg):
    p = list(range(deg))
    for cyc in cycles:
        L = len(cyc)
        for i in range(L):
            p[cyc[i] - 1] = cyc[(i + 1) % L] - 1
    return tuple(p)


def perm_mul_gap(p, q):
    return tuple(q[p[i]] for i in range(len(p)))


def perm_inv(p):
    r = [0] * len(p)
    for i, x in enumerate(p): r[x] = i
    return tuple(r)


def generate_group_and_regular_perms(A_cycles, B_cycles, deg):
    A_el = [parse_cycle_perm(c, deg) for c in A_cycles]
    B_el = [parse_cycle_perm(c, deg) for c in B_cycles]
    ident = tuple(range(deg))
    elems = [ident]; seen = {ident: 0}
    gens = list(dict.fromkeys(A_el + B_el)); q = 0
    while q < len(elems):
        cur = elems[q]; q += 1
        for g in gens:
            for nxt in (perm_mul_gap(cur, g), perm_mul_gap(g, cur)):
                if nxt not in seen: seen[nxt] = len(elems); elems.append(nxt)
    lamA = [[seen[perm_mul_gap(a, elems[g])] for g in range(len(elems))] for a in A_el]
    rhoB = [[seen[perm_mul_gap(elems[g], perm_inv(b))] for g in range(len(elems))] for b in B_el]
    return elems, lamA, rhoB


def build_lifted_qt(lamA_perms, rhoB_perms, H0, G0, Hp0, Gp0, piA, piB):
    pA = [x - 1 for x in piA]; pB = [x - 1 for x in piB]
    H1, G1 = H0[:, pA], G0[:, pA]
    Hp1, Gp1 = Hp0[:, pB], Gp0[:, pB]
    ng = len(lamA_perms[0])
    nA, nB = H0.shape[1], Hp0.shape[1]
    n = nA * nB * ng
    def pmat(perm):
        M = np.zeros((ng, ng), dtype=np.uint8)
        for r, c in enumerate(perm): M[r, c] = 1
        return M
    lamA = [pmat(p) for p in lamA_perms]
    rhoB = [pmat(p) for p in rhoB_perms]
    for A in lamA:
        for B in rhoB:
            assert np.array_equal((A @ B) % 2, (B @ A) % 2)
    LA = np.zeros((n, n), dtype=np.uint8)
    RB = np.zeros((n, n), dtype=np.uint8)
    for i in range(nA):
        for j in range(nB):
            blk = (i * nB + j) * ng
            LA[blk:blk + ng, blk:blk + ng] = lamA[i]
            RB[blk:blk + ng, blk:blk + ng] = rhoB[j]
    Ig = np.eye(ng, dtype=np.uint8)
    HX0 = np.kron(np.kron(H0, Gp0), Ig)
    HX1 = (np.kron(np.kron(H1, Gp1), Ig) @ (LA @ RB)) % 2
    HZ0 = (np.kron(np.kron(G0, Hp1), Ig) @ RB) % 2
    HZ1 = (np.kron(np.kron(G1, Hp0), Ig) @ LA) % 2
    HX = np.vstack([HX0, HX1]) % 2
    HZ = np.vstack([HZ0, HZ1]) % 2
    assert not np.any((HX.astype(np.int32) @ HZ.T.astype(np.int32)) % 2)
    return dict(HX=HX, HZ=HZ, ng=ng, nA=nA, nB=nB, H0=H0, G0=G0, Hp0=Hp0, Gp0=Gp0,
                piA=piA, piB=piB, lamA=lamA_perms, rhoB=rhoB_perms)


def get_qt_catalog():
    """
    Fixed finite-instance catalog of 13 lifted QT blocks using canonical rate-1/2
    shortened/extended Hamming local codes ([6,3,3]x[6,3,3] w=9 and [8,4,4]x[6,3,3] w=12),
    k >= 6, n <= 864, drawn from Leverrier-Rozendaal-Zemor (2512.20532 Table 1b) and
    Mian et al. (2608.12509 Tables 1-3 & Appendix Tables 10-11).
    """
    cat = {}
    cat["QT-144"] = dict(source="2512.20532", group="C2xC2", pub_k=12, pub_d=(11, 11), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,6,4,5,3], piB=[1,2,6,4,5,3],
                         lamA=[[0,1,2,3],[0,1,2,3],[0,1,2,3],[1,0,3,2],[2,3,0,1],[3,2,1,0]],
                         rhoB=[[0,1,2,3],[0,1,2,3],[1,0,3,2],[1,0,3,2],[2,3,0,1],[2,3,0,1]])
    cat["QT-144b"] = dict(source="2512.20532", group="C2xC2", pub_k=8, pub_d=(12, 12), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                          piA=[1,2,6,4,5,3], piB=[1,2,6,4,5,3],
                          lamA=[[0,1,2,3],[0,1,2,3],[0,1,2,3],[1,0,3,2],[2,3,0,1],[3,2,1,0]],
                          rhoB=[[0,1,2,3],[0,1,2,3],[1,0,3,2],[1,0,3,2],[2,3,0,1],[3,2,1,0]])
    cat["QT-216"] = dict(source="2512.20532", group="C6", pub_k=8, pub_d=(18, 18), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,6,4,5,3], piB=[1,2,6,4,5,3],
                         lamA=[[0,1,2,3,4,5],[1,0,3,2,5,4],[4,5,0,1,2,3],[3,2,5,4,1,0],[3,2,5,4,1,0],[3,2,5,4,1,0]],
                         rhoB=[[0,1,2,3,4,5],[1,0,3,2,5,4],[4,5,0,1,2,3],[5,4,1,0,3,2],[2,3,4,5,0,1],[3,2,5,4,1,0]])
    cat["QT-288"] = dict(source="2512.20532", group="Q8", pub_k=16, pub_d=(16, 16), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,3,4,5,6], piB=[1,2,6,3,5,4],
                         lamA=[[5,0,7,1,2,3,4,6],[6,4,0,2,5,7,3,1],[7,6,1,4,0,2,5,3],[1,3,4,5,6,0,7,2],[2,7,3,6,1,4,0,5],[4,2,5,7,3,6,1,0]],
                         rhoB=[[5,0,4,1,6,3,7,2],[6,7,0,2,1,4,3,5],[3,5,6,0,7,1,2,4],[7,2,5,4,0,6,1,3],[1,3,7,5,2,0,4,6],[2,4,3,6,5,7,0,1]])
    cat["QT-432"] = dict(source="2512.20532", group="C6xC2", pub_k=20, pub_d=(22, 22), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,6,4,5,3], piB=[1,2,5,4,6,3],
                         lamA=[[8,0,1,11,2,3,4,5,6,7,9,10],[6,8,0,10,1,11,2,3,4,5,7,9],[3,5,7,0,9,1,10,2,11,4,6,8],
                               [4,6,8,9,0,10,1,11,2,3,5,7],[2,4,6,7,8,9,0,10,1,11,3,5],[9,10,11,4,3,6,5,8,7,0,1,2]],
                         rhoB=[[8,0,1,11,2,3,4,5,6,7,9,10],[6,8,0,10,1,11,2,3,4,5,7,9],[11,3,5,8,7,0,9,1,10,2,4,6],
                               [2,4,6,7,8,9,0,10,1,11,3,5],[10,11,3,6,5,8,7,0,9,1,2,4],[1,2,4,5,6,7,8,9,0,10,11,3]])
    cat["QT-576"] = dict(source="2512.20532", group="C4rC4", pub_k=28, pub_d=(24, 24), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,6,4,5,3], piB=[1,2,3,4,5,6],
                         lamA=[[7,0,12,13,1,2,3,4,15,5,6,8,9,10,11,14],[4,7,9,10,0,12,13,1,14,2,3,15,5,6,8,11],
                               [12,8,13,15,5,0,2,14,7,6,11,3,4,9,1,10],[13,3,15,7,6,8,0,10,12,11,1,2,14,4,5,9],
                               [1,4,5,6,7,9,10,0,11,12,13,14,2,3,15,8],[11,9,1,5,15,10,14,2,6,7,12,4,3,8,13,0]],
                         rhoB=[[7,0,15,13,1,8,3,4,12,11,6,2,14,10,5,9],[4,7,9,10,0,12,13,1,14,2,3,15,5,6,8,11],
                               [12,2,7,15,5,0,8,9,13,1,11,3,4,14,6,10],[1,4,11,6,7,14,10,0,5,15,13,9,8,3,12,2],
                               [10,13,14,4,3,15,7,6,9,8,0,12,11,1,2,5],[11,14,6,5,15,10,9,8,1,13,12,4,3,2,7,0]])

    A360 = [[], [(2,5),(3,4)], [(1,5,4,3,2)], [(1,5),(2,4)], [(1,4),(2,3)], [(1,2,3,4,5)]]
    _, l360, r360 = generate_group_and_regular_perms(A360, A360, 5)
    cat["QT-360"] = dict(source="2608.12509", group="D10", pub_k=6, pub_d=(18, 18), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,3,4,5,6], piB=[1,2,4,5,3,6], lamA=l360, rhoB=r360)

    A480 = [[], [], [(2,5),(3,4)], [(2,5),(3,4)], [(1,5,4,3,2)], [(1,5),(2,4)], [(1,5),(2,4)], [(1,4,2,5,3)]]
    B480 = [[], [(2,5),(3,4)], [(1,5,4,3,2)], [(1,5),(2,4)], [(1,4),(2,3)], [(1,2,3,4,5)]]
    _, l480, r480 = generate_group_and_regular_perms(A480, B480, 5)
    cat["QT-480"] = dict(source="2608.12509", group="D10", pub_k=8, pub_d=(21, 21), H0=H844, G0=G844, Hp0=H633, Gp0=G633,
                         piA=[1,2,3,4,5,6,7,8], piB=[1,2,5,6,3,4], lamA=l480, rhoB=r480)

    A648 = [[], [(5,6)], [(4,5,6)], [(1,3,2),(4,5)], [(1,2,3),(4,5)], [(1,3,2),(4,6)]]
    _, l648, r648 = generate_group_and_regular_perms(A648, A648, 6)
    cat["QT-648"] = dict(source="2608.12509", group="C3xS3", pub_k=10, pub_d=(18, 20), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,3,4,5,6], piB=[1,2,5,6,4,3], lamA=l648, rhoB=r648)

    A720 = [[], [(2,4,5,3)], [(1,5,4,3,2)], [(1,5,2,3)], [(1,3,4,2)], [(1,2,3,4,5)]]
    _, l720, r720 = generate_group_and_regular_perms(A720, A720, 5)
    cat["QT-720"] = dict(source="2608.12509", group="C5rC4", pub_k=6, pub_d=(30, 30), H0=H633, G0=G633, Hp0=H633, Gp0=G633,
                         piA=[1,2,3,4,5,6], piB=[1,2,5,4,6,3], lamA=l720, rhoB=r720)

    A864 = [[], [], [(5,6)], [(5,6)], [(1,3,2),(4,5,6)], [(1,3,2),(4,5)], [(1,3,2),(4,5)], [(1,3,2),(4,6,5)]]
    B864 = [[], [(5,6)], [(4,5,6)], [(1,3,2),(4,5)], [(1,2,3),(4,5)], [(1,3,2),(4,6)]]
    _, l864, r864 = generate_group_and_regular_perms(A864, B864, 6)
    cat["QT-864a"] = dict(source="2608.12509", group="C3xS3", pub_k=8, pub_d=(39, 31), H0=H844, G0=G844, Hp0=H633, Gp0=G633,
                          piA=[1,2,3,4,5,6,7,8], piB=[1,2,4,5,3,6], lamA=l864, rhoB=r864)
    cat["QT-864b"] = dict(source="2608.12509", group="C3xS3", pub_k=16, pub_d=(36, 32), H0=H844, G0=G844, Hp0=H633, Gp0=G633,
                          piA=[1,2,3,4,5,6,7,8], piB=[1,2,6,4,5,3], lamA=l864, rhoB=r864)
    cat["QT-864c"] = dict(source="2608.12509", group="C3xS3", pub_k=8, pub_d=(42, 40), H0=H844, G0=G844, Hp0=H633, Gp0=G633,
                          piA=[1,2,3,4,5,6,7,8], piB=[1,2,6,5,4,3], lamA=l864, rhoB=r864)
    return cat


def build_bb(name):
    specs = {
        "BB-72":  (6,  6,  [(3,0),(0,1),(0,2)], [(0,3),(1,0),(2,0)], 12, 6),
        "BB-144": (12, 6,  [(3,0),(0,1),(0,2)], [(0,3),(1,0),(2,0)], 12, 12),
        "BB-288": (12, 12, [(3,0),(0,2),(0,7)], [(0,3),(1,0),(2,0)], 12, 18),
        "BB-360": (30, 6,  [(9,0),(0,1),(0,2)], [(0,3),(25,0),(26,0)], 12, 24),
        "BB-756": (21, 18, [(3,0),(0,10),(0,17)], [(0,5),(3,0),(19,0)], 16, 34),
    }
    ell, m, At, Bt, pk, pd = specs[name]
    lm = ell * m
    def smat(a, b):
        M = np.zeros((lm, lm), dtype=np.uint8)
        for i in range(ell):
            for j in range(m):
                M[i * m + j, ((i + a) % ell) * m + ((j + b) % m)] = 1
        return M
    Am = [smat(a, b) for a, b in At]
    Bm = [smat(a, b) for a, b in Bt]
    A = sum(Am) % 2; B = sum(Bm) % 2
    HX = np.hstack([A, B]).astype(np.uint8)
    HZ = np.hstack([B.T, A.T]).astype(np.uint8)
    assert not np.any((HX.astype(np.int32) @ HZ.T.astype(np.int32)) % 2)
    return dict(HX=HX, HZ=HZ, ell=ell, m=m, A_mats=Am, B_mats=Bm, pub_k=pk, pub_d=pd, name=name)


def build_hgp_by_name(name):
    d = HGP_DATA[name]
    L = d["L"]
    H = np.zeros((3 * L, 4 * L), dtype=np.uint8)
    for r, cols in enumerate(d["H_rows"]):
        H[r, cols] = 1
    r1, n1 = H.shape
    HX = np.hstack([np.kron(H, np.eye(n1, dtype=np.uint8)),
                    np.kron(np.eye(r1, dtype=np.uint8), H.T)]).astype(np.uint8)
    HZ = np.hstack([np.kron(np.eye(n1, dtype=np.uint8), H),
                    np.kron(H.T, np.eye(r1, dtype=np.uint8))]).astype(np.uint8)
    assert not np.any((HX.astype(np.int32) @ HZ.T.astype(np.int32)) % 2)
    return dict(HX=HX, HZ=HZ, H1=H, H2=H, L=L, pub_k=d["k"], d_exact=d["d_exact"], name=name)


def build_rotated_sc(d):
    n = d * d
    x_checks, z_checks = [], []
    for r in range(d - 1):
        for c in range(d - 1):
            (z_checks if (r + c) % 2 == 0 else x_checks).append((r, c))
    for c in range(d - 1):
        if (-1 + c) % 2 == 0: z_checks.append((-1, c))
        if (d - 1 + c) % 2 == 0: z_checks.append((d - 1, c))
    for r in range(d - 1):
        if (r - 1) % 2 == 1: x_checks.append((r, -1))
        if (r + d - 1) % 2 == 1: x_checks.append((r, d - 1))
    mX, mZ = len(x_checks), len(z_checks)
    HX = np.zeros((mX, n), dtype=np.uint8); HZ = np.zeros((mZ, n), dtype=np.uint8)
    cnots = [[] for _ in range(4)]
    for idx, (r0, c0) in enumerate(x_checks):
        for t, (dr, dc) in enumerate([(0,0),(1,0),(0,1),(1,1)]):
            rr, cc = r0 + dr, c0 + dc
            if 0 <= rr < d and 0 <= cc < d:
                q = rr * d + cc; HX[idx, q] = 1; cnots[t].append((n + idx, q))
    for idx, (r0, c0) in enumerate(z_checks):
        for t, (dr, dc) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
            rr, cc = r0 + dr, c0 + dc
            if 0 <= rr < d and 0 <= cc < d:
                q = rr * d + cc; HZ[idx, q] = 1; cnots[t].append((q, n + mX + idx))
    assert not np.any((HX.astype(np.int32) @ HZ.T.astype(np.int32)) % 2)
    LX = np.zeros((1, n), dtype=np.uint8); LX[0, :d] = 1
    LZ = np.zeros((1, n), dtype=np.uint8); LZ[0, ::d] = 1
    circ = build_sync_css_circuit(HX, HZ, cnots)
    return dict(HX=HX, HZ=HZ, LX=LX, LZ=LZ, circ=circ, n=n, k=1, d=d)


# =============================================================================
# THEOREM-HYPOTHESIS DEPARTURE DIAGNOSTICS (Leverrier-Zemor 2202.13641)
# =============================================================================

def verify_dual_tensor_robustness_counterexamples():
    """
    Verify explicit counterexample codewords violating Leverrier-Zemor (2202.13641, Def. 5)
    w-robustness for the small local dual-tensor codes C_A x F_2^{n_B} + F_2^{n_A} x C_B:
      - [6,3,3] x [6,3,3] (dA=3, dB=3): weight-5 codeword not coverable by <=1 row and <=1 col.
      - [8,4,4] x [6,3,3] (dA=4, dB=3): weight-7 codeword not coverable by <=2 rows and <=1 col.
    """
    # 1. [6,3,3] x [6,3,3]: rows 0,1 = G633[1] = (1,0,1,0,1,0); col 0 = G633[2] = (1,1,0,0,0,1)
    M6 = np.zeros((6, 6), dtype=np.uint8)
    M6[0, :] ^= G633[1]; M6[1, :] ^= G633[1]; M6[:, 0] ^= G633[2]
    # Verify membership in (C_A^perp x C_B^perp)^perp = ker(H633 x H633)
    assert not np.any((H633 @ M6 @ H633.T) % 2), "M6 not in dual tensor code!"
    w6 = int(M6.sum()); assert w6 == 5
    lim6 = w6 // 3  # floor(5/3) = 1
    coverable6 = False
    for kr in range(lim6 + 1):
        for rset in combinations(range(6), kr):
            rem = M6.copy()
            for r in rset: rem[r, :] = 0
            if int((rem.sum(axis=0) > 0).sum()) <= lim6:
                coverable6 = True
    assert not coverable6, "M6 unexpectedly coverable!"

    # 2. [8,4,4] x [6,3,3]: cols 0,1 = G844[1] (wt 4), row 0 = G633[2] = (1,1,0,0,0,1) (wt 3)
    #    Wait: G844[1] = (1,0,1,1,0,1,0,0); row 0 cancels (0,0) and (0,1), adds (0,5) -> wt 4+4+3-4 = 7!
    M8 = np.zeros((8, 6), dtype=np.uint8)
    M8[:, 0] ^= G844[1]; M8[:, 1] ^= G844[1]; M8[0, :] ^= G633[2]
    assert not np.any((H844 @ M8 @ H633.T) % 2), "M8 not in dual tensor code!"
    w8 = int(M8.sum()); assert w8 == 7
    lim_r8, lim_c8 = w8 // 3, w8 // 4  # <= 2 rows, <= 1 col
    coverable8 = False
    for kr in range(lim_r8 + 1):
        for rset in combinations(range(8), kr):
            rem = M8.copy()
            for r in rset: rem[r, :] = 0
            if int((rem.sum(axis=0) > 0).sum()) <= lim_c8:
                coverable8 = True
    assert not coverable8, "M8 unexpectedly coverable!"
    return w6, w8


def analyze_qt_theorem_departures(c):
    """Compute exact group, multiset, spectral-Ramanujan, and redundancy diagnostics for a lifted QT block."""
    ng, nA, nB = c["ng"], c["nA"], c["nB"]
    ident = tuple(range(ng))
    lA = [tuple(p) for p in c["lamA"]]
    rB = [tuple(p) for p in c["rhoB"]]
    def gen_sub(perms):
        elems = [ident]; seen = {ident}; q = 0
        while q < len(elems):
            cur = elems[q]; q += 1
            for g in perms:
                for nxt in (perm_mul_gap(cur, g), perm_mul_gap(g, cur)):
                    if nxt not in seen: seen.add(nxt); elems.append(nxt)
        return elems
    GA = gen_sub(lA); GB = gen_sub(rB)
    comm = lambda p, q: perm_mul_gap(p, q) == perm_mul_gap(q, p)
    abel = all(comm(x, y) for x in GA for y in GA)
    Z = [x for x in GA if all(comm(x, y) for y in GA)]
    idA = sum(1 for x in lA if x == ident)
    idB = sum(1 for x in rB if x == ident)
    symA = (Counter(lA) == Counter(perm_inv(x) for x in lA))
    symB = (Counter(rB) == Counter(perm_inv(x) for x in rB))
    MA = np.zeros((ng, ng), dtype=float)
    for p in lA:
        for r, col in enumerate(p): MA[r, col] += 1.0
    MB = np.zeros((ng, ng), dtype=float)
    for p in rB:
        for r, col in enumerate(p): MB[r, col] += 1.0
    sA = np.sort(np.linalg.svd(MA, compute_uv=False))[::-1]
    sB = np.sort(np.linalg.svd(MB, compute_uv=False))[::-1]
    ramA_bound = 2.0 * math.sqrt(nA - 1)
    ramB_bound = 2.0 * math.sqrt(nB - 1)
    rX = gf2_rank(c["HX"]); rZ = gf2_rank(c["HZ"])
    mX, mZ = c["HX"].shape[0], c["HZ"].shape[0]
    n = c["HX"].shape[1]
    assert mX + mZ == n, "Expected mX+mZ == n for rate-1/2 local codes"
    assert (mX - rX) + (mZ - rZ) == n - rX - rZ
    return dict(ng=ng, abel=abel, Z_ord=len(Z), nA=nA, distA=len(set(lA)), idA=idA, symA=symA, genA=(len(GA) == ng),
                sig2A=float(sA[1]), ramA=(sA[1] <= ramA_bound + 1e-9), ramA_b=ramA_bound,
                nB=nB, distB=len(set(rB)), idB=idB, symB=symB, genB=(len(GB) == ng),
                sig2B=float(sB[1]), ramB=(sB[1] <= ramB_bound + 1e-9), ramB_b=ramB_bound,
                red_tot=(mX - rX) + (mZ - rZ))


# =============================================================================
# CIRCUIT BUILDERS & EXACT SYMPLECTIC VERIFICATION
# =============================================================================

def build_sync_css_circuit(HX, HZ, cnots_by_tick):
    n = HX.shape[1]; mX, mZ = HX.shape[0], HZ.shape[0]; D = len(cnots_by_tick)
    ops = [{"initX": list(range(n, n + mX)), "initZ": list(range(n + mX, n + mX + mZ)),
             "cnots": [], "measX": [], "measZ": []}]
    for t in range(D):
        ops.append({"initX": [], "initZ": [], "cnots": list(cnots_by_tick[t]), "measX": [], "measZ": []})
    ops.append({"initX": [], "initZ": [], "cnots": [],
                 "measX": list(range(n, n + mX)), "measZ": list(range(n + mX, n + mX + mZ))})
    return dict(n=n, mX=mX, mZ=mZ, P=D + 2, D=D, ops=ops, HX=HX, HZ=HZ)


def build_bb_circuit(bb):
    HX, HZ = bb["HX"], bb["HZ"]
    lm = bb["ell"] * bb["m"]; n = 2 * lm
    A1, A2, A3 = bb["A_mats"]; B1, B2, B3 = bb["B_mats"]
    def xc(M, off):
        rs, cs = np.where(M)
        return [(n + int(r), off + int(c)) for r, c in zip(rs, cs)]
    def zc(MT, off):
        rs, cs = np.where(MT)
        return [(off + int(c), n + lm + int(r)) for r, c in zip(rs, cs)]
    ops = [
        {"initX": list(range(n, n + lm)), "initZ": [], "cnots": zc(A1.T, lm), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(A2, 0) + zc(A3.T, lm), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(B2, lm) + zc(B1.T, 0), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(B1, lm) + zc(B2.T, 0), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(B3, lm) + zc(B3.T, 0), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(A1, 0) + zc(A2.T, lm), "measX": [], "measZ": []},
        {"initX": [], "initZ": [], "cnots": xc(A3, 0), "measX": [], "measZ": list(range(n + lm, n + 2 * lm))},
        {"initX": [], "initZ": list(range(n + lm, n + 2 * lm)), "cnots": [], "measX": list(range(n, n + lm)), "measZ": []},
    ]
    pre = [{"initX": [], "initZ": list(range(n + lm, n + 2 * lm)), "cnots": [], "measX": [], "measZ": []}]
    return dict(n=n, mX=lm, mZ=lm, P=8, D=7, ops=ops, pre_ops=pre, HX=HX, HZ=HZ)


def konig_color_bipartite(H):
    m, nb = H.shape
    Delta = max(int(H.sum(1).max()), int(H.sum(0).max()))
    c_col = [[-1] * Delta for _ in range(m)]
    q_col = [[-1] * Delta for _ in range(nb)]
    ec = {}
    for r in range(m):
        for c in np.where(H[r])[0]:
            c = int(c)
            free = [k for k in range(Delta) if c_col[r][k] == -1 and q_col[c][k] == -1]
            if free:
                k = free[0]; c_col[r][k] = c; q_col[c][k] = r; ec[(r, c)] = k
            else:
                a = next(k for k in range(Delta) if c_col[r][k] == -1)
                b = next(k for k in range(Delta) if q_col[c][k] == -1)
                chain = []; side = 0; v = r; ck = b
                while True:
                    nxt = c_col[v][ck] if side == 0 else q_col[v][ck]
                    if nxt == -1: break
                    chain.append((v, nxt, ck) if side == 0 else (nxt, v, ck))
                    side ^= 1; v = nxt; ck = a if ck == b else b
                for rr, cc, ok in chain: c_col[rr][ok] = -1; q_col[cc][ok] = -1
                for rr, cc, ok in chain:
                    nk = a if ok == b else b
                    c_col[rr][nk] = cc; q_col[cc][nk] = rr; ec[(rr, cc)] = nk
                c_col[r][b] = c; q_col[c][b] = r; ec[(r, c)] = b
    return Delta, ec


def build_hgp_cardinal_circuit(hgp):
    H1, H2 = hgp["H1"], hgp["H2"]
    HX, HZ = hgp["HX"], hgp["HZ"]
    r1, n1 = H1.shape; r2, n2 = H2.shape
    nL = n1 * n2; n = nL + r1 * r2; mX = r1 * n2
    D1, c1 = konig_color_bipartite(H1)
    D2, c2 = konig_color_bipartite(H2)
    Delta = max(D1, D2)
    D = 2 * Delta + 1
    cnots = [[] for _ in range(D)]
    for (i, k), col in c1.items():
        tk = 2 * col
        for j in range(n2): cnots[tk].append((n + i * n2 + j, k * n2 + j))
    for (l, j), col in c2.items():
        tk = 2 * (Delta - 1 - col) + 1
        for i in range(r1): cnots[tk].append((n + i * n2 + j, nL + i * r2 + l))
    for (l, j), col in c2.items():
        tk = 2 * col + 1
        for k in range(n1): cnots[tk].append((k * n2 + j, n + mX + k * r2 + l))
    for (i, k), col in c1.items():
        tk = 2 * (Delta - 1 - col) + 2
        for l in range(r2): cnots[tk].append((nL + i * r2 + l, n + mX + k * r2 + l))
    return build_sync_css_circuit(HX, HZ, cnots)


def build_base_emap_and_overlaps(H0, G0, Hp0, Gp0, piA, piB):
    pA = [x - 1 for x in piA]; pB = [x - 1 for x in piB]
    HX0 = np.kron(H0, Gp0); HX1 = np.kron(H0[:, pA], Gp0[:, pB])
    HZ0 = np.kron(G0, Hp0[:, pB]); HZ1 = np.kron(G0[:, pA], Hp0)
    HX = np.vstack([HX0, HX1]); HZ = np.vstack([HZ0, HZ1])
    mX0, mX = HX0.shape[0], HX.shape[0]; mZ0, mZ = HZ0.shape[0], HZ.shape[0]
    nA, nB = H0.shape[1], Hp0.shape[1]
    emap = {}; edges = []
    for c in range(mX):
        for q in np.where(HX[c])[0]:
            emap[(0, c, int(q))] = len(edges); edges.append((c, int(q)))
    for c in range(mZ):
        for q in np.where(HZ[c])[0]:
            emap[(1, c, int(q))] = len(edges); edges.append((mX + c, int(q)))
    ovs = []
    for x in range(mX0):
        for z in range(mZ0):
            for j in range(nB):
                qs = [i * nB + j for i in range(nA) if HX[x, i * nB + j] and HZ[z, i * nB + j]]
                if qs: ovs.append(([emap[(0, x, q)] for q in qs], [emap[(1, z, q)] for q in qs]))
    for x in range(mX0):
        for z in range(mZ0, mZ):
            for i in range(nA):
                qs = [i * nB + j for j in range(nB) if HX[x, i * nB + j] and HZ[z, i * nB + j]]
                if qs: ovs.append(([emap[(0, x, q)] for q in qs], [emap[(1, z, q)] for q in qs]))
    for x in range(mX0, mX):
        for z in range(mZ0):
            for i in range(nA):
                qs = [i * nB + j for j in range(nB) if HX[x, i * nB + j] and HZ[z, i * nB + j]]
                if qs: ovs.append(([emap[(0, x, q)] for q in qs], [emap[(1, z, q)] for q in qs]))
    for x in range(mX0, mX):
        for z in range(mZ0, mZ):
            for j in range(nB):
                qs = [i * nB + j for i in range(nA) if HX[x, i * nB + j] and HZ[z, i * nB + j]]
                if qs: ovs.append(([emap[(0, x, q)] for q in qs], [emap[(1, z, q)] for q in qs]))
    return emap, edges, ovs


def verify_base_schedule_lift_universal(H0, G0, Hp0, Gp0, piA, piB, D, sol):
    emap, edges, ovs = build_base_emap_and_overlaps(H0, G0, Hp0, Gp0, piA, piB)
    assert len(sol) == len(edges)
    used_c, used_q = set(), set()
    for e, (c, q) in enumerate(edges):
        t = sol[e]
        assert 0 <= t < D
        assert (c, t) not in used_c and (q, t) not in used_q
        used_c.add((c, t)); used_q.add((q, t))
    for xs, zs in ovs:
        assert len(xs) % 2 == 0 and len(xs) >= 2
        par = sum(1 for ex, ez in zip(xs, zs) if sol[ex] < sol[ez]) % 2
        assert par == 0, "Lift-universal overlap parity violated!"
    return emap, len(ovs)


def build_qt_seq_circuit(code):
    HX, HZ, ng = code["HX"], code["HZ"], code["ng"]
    n, mX, mZ = HX.shape[1], HX.shape[0], HZ.shape[0]
    H0, G0, Hp0, Gp0 = code["H0"], code["G0"], code["Hp0"], code["Gp0"]
    pA = [x - 1 for x in code["piA"]]; pB = [x - 1 for x in code["piB"]]
    HXb = np.vstack([np.kron(H0, Gp0), np.kron(H0[:, pA], Gp0[:, pB])])
    HZb = np.vstack([np.kron(G0, Hp0[:, pB]), np.kron(G0[:, pA], Hp0)])
    DX, colX = konig_color_bipartite(HXb)
    DZ, colZ = konig_color_bipartite(HZb)
    cnots = [[] for _ in range(DX + DZ)]
    for r in range(mX):
        rb = r // ng
        for q in np.where(HX[r])[0]: cnots[colX[(rb, int(q) // ng)]].append((n + r, int(q)))
    for r in range(mZ):
        rb = r // ng
        for q in np.where(HZ[r])[0]: cnots[DX + colZ[(rb, int(q) // ng)]].append((int(q), n + mX + r))
    return build_sync_css_circuit(HX, HZ, cnots)


def build_qt_int_circuit(code):
    key = str((code["H0"].shape[1], code["Hp0"].shape[1], tuple(code["piA"]), tuple(code["piB"])))
    D, s_enc = BASE_SCHEDULES[key]
    sol = decode_sched(s_enc)
    emap, _ = verify_base_schedule_lift_universal(code["H0"], code["G0"], code["Hp0"], code["Gp0"],
                                                  code["piA"], code["piB"], D, sol)
    HX, HZ, ng = code["HX"], code["HZ"], code["ng"]
    n, mX, mZ = HX.shape[1], HX.shape[0], HZ.shape[0]
    cnots = [[] for _ in range(D)]
    for r in range(mX):
        rb = r // ng
        for q in np.where(HX[r])[0]: cnots[sol[emap[(0, rb, int(q) // ng)]]].append((n + r, int(q)))
    for r in range(mZ):
        rb = r // ng
        for q in np.where(HZ[r])[0]: cnots[sol[emap[(1, rb, int(q) // ng)]]].append((int(q), n + mX + r))
    return build_sync_css_circuit(HX, HZ, cnots)


def verify_circuit_symplectic_full(circ, check_forward_2n=False):
    n, mX, mZ = circ["n"], circ["mX"], circ["mZ"]
    HX, HZ = circ["HX"], circ["HZ"]
    N_tot = n + mX + mZ
    timeline = list(circ.get("pre_ops", [])) + list(circ["ops"]) + list(circ["ops"])
    for t, op in enumerate(timeline):
        used = list(op["initX"]) + list(op["initZ"]) + list(op["measX"]) + list(op["measZ"])
        for c, tg in op["cnots"]: used.extend([c, tg])
        assert len(used) == len(set(used)), f"Collision at tick {t}"
    T = len(timeline); start_last = T - len(circ["ops"])
    for t_meas in range(start_last, T):
        if timeline[t_meas]["measX"]:
            vx = np.zeros((mX, N_tot), dtype=np.uint8); vz = np.zeros((mX, N_tot), dtype=np.uint8)
            for i, q in enumerate(timeline[t_meas]["measX"]): vx[i, q] = 1
            for t in range(t_meas - 1, -1, -1):
                if timeline[t]["cnots"]:
                    cs = np.array([c for c, _ in timeline[t]["cnots"]])
                    ts = np.array([tg for _, tg in timeline[t]["cnots"]])
                    vx[:, ts] ^= vx[:, cs]; vz[:, cs] ^= vz[:, ts]
                if timeline[t]["initX"]: break
            assert np.array_equal(vx[:, :n], HX) and not np.any(vz) and not np.any(vx[:, n + mX:])
        if timeline[t_meas]["measZ"]:
            vx = np.zeros((mZ, N_tot), dtype=np.uint8); vz = np.zeros((mZ, N_tot), dtype=np.uint8)
            for i, q in enumerate(timeline[t_meas]["measZ"]): vz[i, q] = 1
            for t in range(t_meas - 1, -1, -1):
                if timeline[t]["cnots"]:
                    cs = np.array([c for c, _ in timeline[t]["cnots"]])
                    ts = np.array([tg for _, tg in timeline[t]["cnots"]])
                    vx[:, ts] ^= vx[:, cs]; vz[:, cs] ^= vz[:, ts]
                if timeline[t]["initZ"]: break
            assert np.array_equal(vz[:, :n], HZ) and not np.any(vx) and not np.any(vz[:, n:n + mX])

    if check_forward_2n:
        fx = np.zeros((n, N_tot), dtype=np.uint8); fz = np.zeros((n, N_tot), dtype=np.uint8)
        for q in range(n): fx[q, q] = 1
        for op in circ["ops"]:
            if op["cnots"]:
                cs = np.array([c for c, _ in op["cnots"]]); ts = np.array([tg for _, tg in op["cnots"]])
                fx[:, ts] ^= fx[:, cs]; fz[:, cs] ^= fz[:, ts]
        assert np.array_equal(fx[:, :n], np.eye(n, dtype=np.uint8))
        assert not np.any(fx[:, n:n + mX]) and np.array_equal(fx[:, n + mX:], HZ.T) and not np.any(fz)

        fx = np.zeros((n, N_tot), dtype=np.uint8); fz = np.zeros((n, N_tot), dtype=np.uint8)
        for q in range(n): fz[q, q] = 1
        for op in circ["ops"]:
            if op["cnots"]:
                cs = np.array([c for c, _ in op["cnots"]]); ts = np.array([tg for _, tg in op["cnots"]])
                fx[:, ts] ^= fx[:, cs]; fz[:, cs] ^= fz[:, ts]
        assert np.array_equal(fz[:, :n], np.eye(n, dtype=np.uint8))
        assert np.array_equal(fz[:, n:n + mX], HX.T) and not np.any(fz[:, n + mX:]) and not np.any(fx)
    return True


# =============================================================================
# CIRCUIT-LEVEL DEM TEMPLATE COMPILER & FAST PURE-NUMPY DAMPED BP + OSD-CS
# =============================================================================

def compile_dem_template(circ, LX, LZ, n_rounds, basis="Z"):
    """
    Compile DEM topology ONCE per (circ, n_rounds, basis) storing exact (n_cnot, n_pm, n_idle)
    channel counts per distinct detector/observable column. Evaluating at arbitrary (p, idle_ratio)
    via exact parity-XOR product reproduces iterative p0*(1-q)+q*(1-p0) to machine precision (<1e-15).
    """
    n, mX, mZ = circ["n"], circ["mX"], circ["mZ"]
    HX, HZ = circ["HX"], circ["HZ"]
    N_tot = n + mX + mZ
    is_Z = (basis == "Z")
    m_det = mZ if is_Z else mX
    H_check = HZ if is_Z else HX
    L_obs = LZ if is_Z else LX
    k = L_obs.shape[0]

    timeline = []
    if "pre_ops" in circ:
        for op in circ["pre_ops"]: timeline.append(dict(op))
    for r in range(n_rounds):
        for ti, op in enumerate(circ["ops"]):
            oc = dict(op)
            if r == n_rounds - 1 and "pre_ops" in circ and ti == len(circ["ops"]) - 1:
                oc["initZ"] = []
            timeline.append(oc)
    T = len(timeline)
    meas_key = "measZ" if is_Z else "measX"
    init_key = "initZ" if is_Z else "initX"
    opp_meas_key = "measX" if is_Z else "measZ"

    n_det = (n_rounds + 1) * m_det
    n_rows = n_det + k
    n_words = (n_rows + 63) // 64
    sens = np.zeros((N_tot, n_words), dtype=np.uint64)

    def xor_bit(arr, r_idx, b_idx):
        arr[r_idx, b_idx >> 6] ^= (np.uint64(1) << np.uint64(b_idx & 63))

    last_det = n_rounds * m_det
    for q in range(n):
        for j in np.where(H_check[:, q])[0]: xor_bit(sens, q, last_det + int(j))
        for l in range(k):
            if L_obs[l, q]: xor_bit(sens, q, n_det + l)

    live = np.zeros((T, N_tot), dtype=bool)
    cur_live = np.zeros(N_tot, dtype=bool); cur_live[:n] = True
    for t in range(T):
        op = timeline[t]
        for q in op["initX"]: cur_live[q] = True
        for q in op["initZ"]: cur_live[q] = True
        live[t] = cur_live.copy()
        for q in op["measX"]: cur_live[q] = False
        for q in op["measZ"]: cur_live[q] = False

    faults = {}; zero_b = bytes(n_words * 8)
    def add_f(vec, kind):
        b = vec.tobytes()
        if b == zero_b: return
        rec = faults.get(b)
        if rec is None:
            rec = [0, 0, 0]; faults[b] = rec
        rec[kind] += 1

    round_idx = n_rounds - 1
    for t in range(T - 1, -1, -1):
        op = timeline[t]
        if op[meas_key]:
            for idx_a, q in enumerate(op[meas_key]):
                sens[q, :] = 0
                xor_bit(sens, q, round_idx * m_det + idx_a)
                xor_bit(sens, q, (round_idx + 1) * m_det + idx_a)
                add_f(sens[q], 1)
            round_idx -= 1
        for q in op[opp_meas_key]: sens[q, :] = 0
        touched = set(op["initX"]) | set(op["initZ"]) | set(op["measX"]) | set(op["measZ"])
        for c, tg in op["cnots"]:
            touched.add(c); touched.add(tg)
            add_f(sens[c], 0); add_f(sens[tg], 0); add_f(sens[c] ^ sens[tg], 0)
        for q in range(N_tot):
            if live[t, q] and q not in touched: add_f(sens[q], 2)
        for q in op[init_key]: add_f(sens[q], 1)
        if op["cnots"]:
            for c, tg in op["cnots"]:
                if is_Z: sens[c] ^= sens[tg]
                else:    sens[tg] ^= sens[c]
        for q in op["initX"]: sens[q, :] = 0
        for q in op["initZ"]: sens[q, :] = 0

    n_err = len(faults)
    cols_u64 = np.empty((n_err, n_words), dtype=np.uint64)
    counts = np.empty((n_err, 3), dtype=np.int32)
    for idx, (b, rec) in enumerate(faults.items()):
        cols_u64[idx] = np.frombuffer(b, dtype=np.uint64)
        counts[idx] = rec
    bits = np.unpackbits(cols_u64.view(np.uint8), axis=1, bitorder="little")[:, :n_rows]
    return np.ascontiguousarray(bits[:, :n_det].T), np.ascontiguousarray(bits[:, n_det:].T), counts


def dem_probs_from_counts(counts, p, idle_ratio):
    p_c = 4.0 * p / 15.0
    p_m = p
    p_i = 2.0 * (p * idle_ratio) / 3.0
    prod = ((1.0 - 2.0 * p_c) ** counts[:, 0]) * ((1.0 - 2.0 * p_m) ** counts[:, 1]) * ((1.0 - 2.0 * p_i) ** counts[:, 2])
    return 0.5 * (1.0 - prod)


def prepare_fast_bp(H_dem, L_dem):
    m, n = H_dem.shape
    rows, cols = np.where(H_dem)
    nE = len(rows)
    r_list = rows.tolist(); c_list = cols.tolist()
    row_counts = np.bincount(rows, minlength=m)
    d_max = int(row_counts.max())
    RE_cols = np.full((m, d_max), n, dtype=np.int32)
    valid_r = np.zeros((m, d_max), dtype=bool)
    r_pos = np.zeros(m, dtype=np.int32)
    col_ints = [0] * n
    grid_rows = np.empty(nE, dtype=np.int32)
    grid_cols = cols.astype(np.int32)
    for e, (r, c) in enumerate(zip(r_list, c_list)):
        pos = int(r_pos[r]); r_pos[r] = pos + 1
        RE_cols[r, pos] = c
        valid_r[r, pos] = True
        grid_rows[e] = r * d_max + pos
        col_ints[c] |= (1 << r)
    pad_slot = m * d_max
    E2V_T = csr_matrix((np.ones(nE, dtype=np.float32), (grid_cols, grid_rows)), shape=(n, pad_slot))
    basis_tmp = [0] * m; rank = 0
    for v in col_ints:
        while v:
            idx = v.bit_length() - 1
            b = basis_tmp[idx]
            if b: v ^= b
            else: basis_tmp[idx] = v; rank += 1; break
    HT_sp = csc_matrix(H_dem.T.astype(np.int32))
    LT_sp = csc_matrix(L_dem.T.astype(np.int32))
    return dict(m=m, n=n, nE=nE, d_max=d_max, pad_slot=pad_slot,
                RE_cols=RE_cols, inv_valid=(~valid_r), E2V_T=E2V_T,
                col_ints=col_ints, rank=rank, HT_sp=HT_sp, LT_sp=LT_sp)


def osd_fast(col_ints, m, target_rank, synd, post_llr, llr_prior, osd_cs_k=8):
    n = len(col_ints)
    k_cut = min(n, max(4 * m, 512))
    if k_cut < n:
        part = np.argpartition(post_llr, k_cut)
        head = part[:k_cut]
        head = head[np.argsort(post_llr[head])]
        order = head.tolist()
        tail_done = False
    else:
        order = np.argsort(post_llr).tolist()
        tail_done = True

    basis = [0] * m; comb = [0] * m
    piv_cols, piv_llrs, free_cols, fpiv, fllr = [], [], [], [], []
    n_piv = 0; n_free = 0

    def process_cols(col_iter):
        nonlocal n_piv, n_free
        for c in col_iter:
            if n_piv == target_rank and n_free >= osd_cs_k:
                return True
            v = col_ints[c]; cm = 0
            while v:
                idx = v.bit_length() - 1
                b = basis[idx]
                if b: v ^= b; cm ^= comb[idx]
                else:
                    basis[idx] = v; comb[idx] = cm | (1 << n_piv)
                    piv_cols.append(c); piv_llrs.append(float(llr_prior[c]))
                    n_piv += 1
                    break
            else:
                if n_free < osd_cs_k:
                    free_cols.append(c); fpiv.append(cm); fllr.append(float(llr_prior[c]))
                    n_free += 1
        return (n_piv == target_rank and n_free >= osd_cs_k)

    if not process_cols(order) and not tail_done:
        tail = part[k_cut:]
        tail = tail[np.argsort(post_llr[tail])]
        process_cols(tail.tolist())

    sv = 0
    for r in np.where(synd)[0].tolist(): sv |= (1 << r)
    e0 = 0
    while sv:
        idx = sv.bit_length() - 1
        b = basis[idx]
        if b: sv ^= b; e0 ^= comb[idx]
        else: sv ^= (1 << idx)
    best_mask = e0; best_f = ()
    if n_free > 0:
        def cost_of(mask):
            cst = 0.0; x = mask
            while x:
                lsb = x & -x; cst += piv_llrs[lsb.bit_length() - 1]; x ^= lsb
            return cst
        best_cost = cost_of(e0)
        for f1 in range(n_free):
            cand = e0 ^ fpiv[f1]; cst = cost_of(cand) + fllr[f1]
            if cst < best_cost: best_cost = cst; best_mask = cand; best_f = (f1,)
        for f1 in range(n_free):
            m1 = e0 ^ fpiv[f1]; c1 = fllr[f1]
            for f2 in range(f1 + 1, n_free):
                cand = m1 ^ fpiv[f2]; cst = cost_of(cand) + c1 + fllr[f2]
                if cst < best_cost: best_cost = cst; best_mask = cand; best_f = (f1, f2)
    e_out = np.zeros(n, dtype=np.uint8)
    x = best_mask
    while x:
        lsb = x & -x; e_out[piv_cols[lsb.bit_length() - 1]] = 1; x ^= lsb
    for fi in best_f: e_out[free_cols[fi]] = 1
    return e_out


def run_chunk_fast(bp, probs, llr, n_sh, seed, osd_cs_k, batch_size=None):
    rng = np.random.default_rng(seed)
    m, n, d_max, pad_slot = bp["m"], bp["n"], bp["d_max"], bp["pad_slot"]
    if batch_size is None:
        batch_size = 16 if n >= 5000 else 32
    RE_cols, inv_valid, E2V_T, HT_sp, LT_sp = bp["RE_cols"], bp["inv_valid"], bp["E2V_T"], bp["HT_sp"], bp["LT_sp"]
    llr32 = llr.astype(np.float32)
    fails = 0; conv_c = 0; done = 0
    while done < n_sh:
        B = min(batch_size, n_sh - done)
        errs = (rng.random((B, n)) < probs[None, :]).astype(np.uint8)
        synds = ((errs.astype(np.int32) @ HT_sp) & 1).astype(np.uint8)
        post = np.broadcast_to(llr32[None, :], (B, n)).copy()
        hard = np.zeros((B, n), dtype=np.uint8)
        active = np.any(synds != 0, axis=1)
        conv = ~active
        act_idx = np.where(active)[0]
        if len(act_idx) > 0:
            Ba = len(act_idx)
            c2v_flat = np.zeros((Ba, pad_slot), dtype=np.float32)
            c2v_g = c2v_flat.reshape(Ba, m, d_max)
            post_buf = np.empty((Ba, n + 1), dtype=np.float32)
            post_buf[:, :n] = post[act_idx]
            post_buf[:, n] = np.float32(1e6)
            synds_a = synds[act_idx].astype(np.int16)
            vals = np.empty((Ba, m, d_max), dtype=np.float32)
            avals = np.empty((Ba, m, d_max), dtype=np.float32)
            neg = np.empty((Ba, m, d_max), dtype=bool)
            for it in range(16):
                if Ba == 0: break
                np.take(post_buf, RE_cols, axis=1, out=vals)
                vals -= c2v_g
                np.abs(vals, out=avals)
                np.less(vals, 0.0, out=neg)
                tot_neg = ((neg.sum(axis=2, dtype=np.int16, keepdims=True) + synds_a[:, :, None]) & 1).astype(bool)
                np.bitwise_xor(tot_neg, neg, out=neg)
                idx1 = np.argmin(avals, axis=2)
                min1 = np.take_along_axis(avals, idx1[:, :, None], axis=2)
                np.put_along_axis(avals, idx1[:, :, None], np.float32(1e6), axis=2)
                min2 = np.min(avals, axis=2, keepdims=True)
                np.copyto(avals, min1)
                np.put_along_axis(avals, idx1[:, :, None], min2, axis=2)
                avals *= np.float32(0.75)
                np.minimum(avals, np.float32(40.0), out=avals)
                np.negative(avals, out=avals, where=neg)
                avals[:, inv_valid] = np.float32(0.0)
                if it == 0:
                    np.copyto(c2v_g, avals)
                else:
                    c2v_g += avals
                    c2v_g *= np.float32(0.5)
                post_buf[:, :n] = (E2V_T @ c2v_flat.T).T + llr32[None, :]
                if it in (0, 2, 5, 9, 15):
                    h_a = (post_buf[:, :n] < 0.0)
                    chk = (h_a.astype(np.int32) @ HT_sp) & 1
                    ok_m = np.all(chk == synds_a, axis=1)
                    if np.any(ok_m):
                        done_orig = act_idx[ok_m]; conv[done_orig] = True
                        hard[done_orig] = h_a[ok_m].astype(np.uint8); post[done_orig] = post_buf[ok_m, :n]
                        keep = ~ok_m; act_idx = act_idx[keep]
                        Ba = len(act_idx)
                        if Ba == 0: break
                        post_buf = post_buf[keep]
                        c2v_flat = np.ascontiguousarray(c2v_flat[keep])
                        c2v_g = c2v_flat.reshape(Ba, m, d_max)
                        synds_a = synds_a[keep]
                        vals = vals[:Ba]; avals = avals[:Ba]; neg = neg[:Ba]
            if Ba > 0:
                hard[act_idx] = (post_buf[:, :n] < 0.0).astype(np.uint8); post[act_idx] = post_buf[:, :n]
        conv_c += int(conv.sum())
        for bi in np.where(~conv)[0]:
            hard[bi] = osd_fast(bp["col_ints"], m, bp["rank"], synds[bi], post[bi], llr, osd_cs_k)
        lerr = ((errs ^ hard).astype(np.int32) @ LT_sp) & 1
        fails += int(np.any(lerr != 0, axis=1).sum())
        done += B
    return fails, conv_c


# Fork-shared globals for Stage 5 (main process remains single-threaded; Stage 4 MILP uses 'spawn')
_CIRCS_MC = None
_TEMPLATES_MC = None

def _build_tpl_worker(args):
    lbl, R, basis = args
    circ, LX, LZ = _CIRCS_MC[lbl]
    H_dem, L_dem, counts = compile_dem_template(circ, LX, LZ, R, basis=basis)
    bp = prepare_fast_bp(H_dem, L_dem)
    return (lbl, basis), (bp, counts)

def _mc_chunk_worker(args):
    lbl, basis, p, ir, n_sh, seed, osd_k = args
    bp, counts = _TEMPLATES_MC[(lbl, basis)]
    probs = dem_probs_from_counts(counts, p, ir)
    llr = np.log((1.0 - probs) / probs)
    f, cv = run_chunk_fast(bp, probs, llr, n_sh, seed, osd_k)
    return lbl, ir, p, basis, n_sh, f, cv


# =============================================================================
# EXACT FINITE-SAMPLE CLOPPER-PEARSON CONFIDENCE INTERVALS
# =============================================================================

def clopper_pearson_ci(f, n, alpha=0.05):
    lo = 0.0 if f == 0 else float(beta_dist.ppf(alpha / 2.0, f, n - f + 1))
    hi = 1.0 if f == n else float(beta_dist.ppf(1.0 - alpha / 2.0, f + 1, n - f))
    return lo, hi


def combined_pL_ci(fZ, nZ, fX, nX, R, alpha=0.05):
    """
    Point estimate and guaranteed >= (1-alpha) simultaneous Bonferroni-Clopper-Pearson CI
    for combined per-round logical error rate p_L = 1 - (1 - p_{L,Z}^{(1)})(1 - p_{L,X}^{(1)}).
    Each basis uses exact two-sided Clopper-Pearson at level 1 - alpha/2 (tail alpha/4).
    Also returns exact joint one-sided (1-alpha) upper bound 1 - alpha^(1/(N*R)) when fZ=fX=0, nZ=nX=N.
    """
    pZ = 1.0 - (1.0 - fZ / nZ) ** (1.0 / R) if fZ < nZ else 1.0
    pX = 1.0 - (1.0 - fX / nX) ** (1.0 / R) if fX < nX else 1.0
    pt = 1.0 - (1.0 - pZ) * (1.0 - pX)
    loZ, hiZ = clopper_pearson_ci(fZ, nZ, alpha / 2.0)
    loX, hiX = clopper_pearson_ci(fX, nX, alpha / 2.0)
    pZ_lo = 1.0 - (1.0 - loZ) ** (1.0 / R) if loZ < 1.0 else 1.0
    pZ_hi = 1.0 - (1.0 - hiZ) ** (1.0 / R) if hiZ < 1.0 else 1.0
    pX_lo = 1.0 - (1.0 - loX) ** (1.0 / R) if loX < 1.0 else 1.0
    pX_hi = 1.0 - (1.0 - hiX) ** (1.0 / R) if hiX < 1.0 else 1.0
    lo = 1.0 - (1.0 - pZ_lo) * (1.0 - pX_lo)
    hi = 1.0 - (1.0 - pZ_hi) * (1.0 - pX_hi)
    joint_1s = (1.0 - (alpha ** (1.0 / (nZ * R)))) if (fZ == 0 and fX == 0 and nZ == nX) else None
    return dict(fZ=fZ, nZ=nZ, fX=fX, nX=nX, R=R, pt=pt, lo=lo, hi=hi, joint_1s=joint_1s)


def ratio_ci_95(recA, recB, seed=99991, n_mc=60000):
    """
    Report BOTH:
      1. Conservative exact simultaneous >= 95% finite-sample CI via 4-basis Bonferroni Clopper-Pearson
         (alpha_basis = 0.05/4 = 0.0125 per basis, guaranteeing joint coverage >= 95% even in worst-case corners).
      2. Standard 95% Jeffreys-Beta exact-likelihood interval (Beta(f+0.5, N-f+0.5) draws on all 4 independent
         binomial experiments) for well-calibrated two-sided 95% interval widths on non-zero failure counts.
    """
    cA = combined_pL_ci(recA["fZ"], recA["nZ"], recA["fX"], recA["nX"], recA["R"], alpha=0.025)
    cB = combined_pL_ci(recB["fZ"], recB["nZ"], recB["fX"], recB["nX"], recB["R"], alpha=0.025)
    pt = (cA["pt"] / cB["pt"]) if cB["pt"] > 0 else float("inf")
    b_lo = (cA["lo"] / cB["hi"]) if cB["hi"] > 0 else float("inf")
    b_hi = (cA["hi"] / cB["lo"]) if cB["lo"] > 0 else float("inf")
    rng = np.random.default_rng(seed)
    pZA = rng.beta(recA["fZ"] + 0.5, recA["nZ"] - recA["fZ"] + 0.5, size=n_mc)
    pXA = rng.beta(recA["fX"] + 0.5, recA["nX"] - recA["fX"] + 0.5, size=n_mc)
    pZB = rng.beta(recB["fZ"] + 0.5, recB["nZ"] - recB["fZ"] + 0.5, size=n_mc)
    pXB = rng.beta(recB["fX"] + 0.5, recB["nX"] - recB["fX"] + 0.5, size=n_mc)
    pLA = 1.0 - ((1.0 - pZA) ** (1.0 / recA["R"])) * ((1.0 - pXA) ** (1.0 / recA["R"]))
    pLB = 1.0 - ((1.0 - pZB) ** (1.0 / recB["R"])) * ((1.0 - pXB) ** (1.0 / recB["R"]))
    rr = pLA / pLB
    j_lo, j_hi = float(np.quantile(rr, 0.025)), float(np.quantile(rr, 0.975))
    return pt, j_lo, j_hi, b_lo, b_hi


def crossing_ci_95(ps, pts_dict, k):
    """
    Log-log crossing p_0 of p_L(p) = k*p using ONLY resolved non-zero failure rates (NO heuristic proxies!).
    p0_lo comes from intersecting the upper 95% CI curve p_hi(p) = k*p; p0_hi from p_lo(p) = k*p.
    """
    def interp(vals):
        for i in range(len(vals) - 1):
            p1, v1 = vals[i]; p2, v2 = vals[i + 1]
            if v1 <= 0.0 or v2 <= 0.0: continue
            r1 = math.log(v1 / (k * p1)); r2 = math.log(v2 / (k * p2))
            if r1 <= 0.0 <= r2:
                frac = -r1 / (r2 - r1) if r2 != r1 else 0.0
                return math.exp(math.log(p1) + frac * (math.log(p2) - math.log(p1)))
        return float("nan")
    v_pt = [(p, pts_dict[p]["pt"]) for p in ps if pts_dict[p]["pt"] > 0.0]
    v_hi = [(p, pts_dict[p]["hi"]) for p in ps if pts_dict[p]["hi"] > 0.0]
    v_lo = [(p, pts_dict[p]["lo"]) for p in ps if pts_dict[p]["lo"] > 0.0]
    p0 = interp(v_pt); p0_lo = interp(v_hi); p0_hi = interp(v_lo)
    # Check if every simulated point already exceeds k*p (upper bound on p0)
    if math.isnan(p0) and v_pt and v_pt[0][1] > k * v_pt[0][0]:
        p0 = -v_pt[0][0]
    return p0, p0_lo, p0_hi


# =============================================================================
# 3-XOR POLYTOPE EXACT MILP CERTIFICATION (scipy.optimize.milp)
# =============================================================================

def milp_exact_distance_row(args):
    H_check, L_row, time_limit = args
    m, n = H_check.shape
    rows_A, cols_A, vals_A, ubs = [], [], [], []
    n_vars = n
    def add_3xor(a, b, c, t):
        pats = [(1,1,1,2),(1,-1,-1,0),(-1,1,-1,0),(-1,-1,1,0)] if t == 0 else [(-1,-1,-1,-1),(1,1,-1,1),(1,-1,1,1),(-1,1,1,1)]
        for s1, s2, s3, rhs in pats:
            r = len(ubs); rows_A.extend([r,r,r]); cols_A.extend([a,b,c]); vals_A.extend([s1,s2,s3]); ubs.append(rhs)
    def add_par(vs, target):
        nonlocal n_vars
        vs = list(vs)
        while len(vs) > 3:
            nxt = []; i = 0
            while i + 1 < len(vs):
                aux = n_vars; n_vars += 1; add_3xor(vs[i], vs[i+1], aux, 0); nxt.append(aux); i += 2
            if i < len(vs): nxt.append(vs[i])
            vs = nxt
        if len(vs) == 3: add_3xor(vs[0], vs[1], vs[2], target)
        elif len(vs) == 2:
            a, b = vs
            pats = [(1,-1,0),(-1,1,0)] if target == 0 else [(1,1,1),(-1,-1,-1)]
            for s1, s2, rhs in pats:
                r = len(ubs); rows_A.extend([r,r]); cols_A.extend([a,b]); vals_A.extend([s1,s2]); ubs.append(rhs)
        elif len(vs) == 1:
            r = len(ubs); rows_A.append(r); cols_A.append(vs[0]); vals_A.append(1 if target == 0 else -1); ubs.append(0 if target == 0 else -1)
    for i in range(m): add_par(np.where(H_check[i])[0], 0)
    add_par(np.where(L_row)[0], 1)
    c_obj = np.zeros(n_vars); c_obj[:n] = 1.0
    A = csc_matrix((vals_A, (rows_A, cols_A)), shape=(len(ubs), n_vars))
    res = milp(c=c_obj, integrality=np.ones(n_vars), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, -np.inf, np.array(ubs, dtype=float)),
               options={"time_limit": time_limit})
    return int(res.status), (int(round(res.fun)) if res.fun is not None else None), float(res.mip_dual_bound)


def exact_bipartite_thickness_lb(HX, HZ):
    n = HX.shape[1]; n_anc = HX.shape[0] + HZ.shape[0]
    E = int(HX.sum() + HZ.sum())
    V = n + n_anc
    return math.ceil(E / (2 * V - 4))


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    import sys
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass
    t_total = time.time()
    eff_cpus = os.cpu_count() or 1
    try:
        if os.path.exists("/sys/fs/cgroup/cpu.max"):
            parts = open("/sys/fs/cgroup/cpu.max").read().split()
            if parts[0] != "max":
                eff_cpus = min(eff_cpus, max(1, int(round(int(parts[0]) / int(parts[1])))))
    except Exception:
        pass
    n_workers = min(16, eff_cpus)
    print(f"PC-001733 Revised Verification Suite (pure stdlib + numpy + scipy, workers={n_workers})")
    print("=" * 105)

    # -------------------------------------------------------------------------
    # STAGE 1 & 2: ALGEBRAIC CATALOG, THEOREM-HYPOTHESIS DEPARTURES & SYMPLECTIC SCHEDULES
    # -------------------------------------------------------------------------
    t0 = time.time()
    print("\n[STAGE 1 & 2] Algebraic Construction, Theorem-Hypothesis Departure Audit & Symplectic Verification")

    # 1a. Verify explicit dual-tensor w-robustness counterexamples (2202.13641 Def. 5)
    w6_ce, w8_ce = verify_dual_tensor_robustness_counterexamples()
    print(f"  Dual-tensor w-robustness counterexamples (2202.13641 Def. 5): "
          f"[6,3,3]x[6,3,3] fails at w={w6_ce} (< Delta=6); [8,4,4]x[6,3,3] fails at w={w8_ce} (< 8) [EXACT PASS]")

    qt_cat = get_qt_catalog()
    qt_codes = {}
    qt_dep = {}
    print(f"\n  {'Code':8s} {'Grp':6s} {'[[n,k,d_UB]]':14s} {'w':>2s} {'qM':>2s} {'th':>2s} | "
          f"{'D_s(P_s)':>8s} {'D_i(P_i)':>8s} {'Red%':>6s} | "
          f"{'Ab':>2s} {'dA/nA':>5s} {'idA':>3s} {'syA':>3s} {'sig2A':>5s} {'rA':>2s} | "
          f"{'dB/nB':>5s} {'idB':>3s} {'syB':>3s} {'sig2B':>5s} {'rB':>2s} | {'Red=k':>5s}")
    for name, spec in qt_cat.items():
        c = build_lifted_qt(spec["lamA"], spec["rhoB"], spec["H0"], spec["G0"], spec["Hp0"], spec["Gp0"], spec["piA"], spec["piB"])
        c.update({k: spec[k] for k in ("source", "group", "pub_k", "pub_d")})
        n = c["HX"].shape[1]
        k = n - gf2_rank(c["HX"]) - gf2_rank(c["HZ"])
        assert k == spec["pub_k"], f"{name}: k={k} != {spec['pub_k']}"
        w = int(c["HX"].sum(1).max()); qmax = int((c["HX"].sum(0) + c["HZ"].sum(0)).max())
        th = exact_bipartite_thickness_lb(c["HX"], c["HZ"])
        assert th == (3 if w == 9 else 4)
        dep = analyze_qt_theorem_departures(c)
        assert dep["red_tot"] == k and dep["genA"] and dep["genB"]
        # Assert exact Ramanujan status: all 9 w=9 satisfy sigma_2 <= 2*sqrt(5); all 4 w=12 violate sigma_2(M_A) <= 2*sqrt(7)!
        if w == 9:
            assert dep["ramA"] and dep["ramB"], f"{name}: expected Ramanujan bound satisfied"
        else:
            assert (not dep["ramA"]) and dep["ramB"], f"{name}: expected A-side Ramanujan violation"
        c_seq = build_qt_seq_circuit(c)
        c_int = build_qt_int_circuit(c)
        assert verify_circuit_symplectic_full(c_seq, check_forward_2n=True)
        assert verify_circuit_symplectic_full(c_int, check_forward_2n=True)
        expected_D = 11 if w == 9 else 14
        assert c_int["D"] == expected_D
        red = 100.0 * (c_seq["D"] - c_int["D"]) / c_seq["D"]
        print(f"  {name:8s} {spec['group']:6s} [[{n:3d},{k:2d},<={min(spec['pub_d']):2d}]] {w:2d} {qmax:2d} {th:2d} | "
              f"{c_seq['D']:2d}({c_seq['P']:2d})   {c_int['D']:2d}({c_int['P']:2d})   {red:5.1f}% | "
              f"{'Y' if dep['abel'] else 'N':>2s} {dep['distA']:2d}/{dep['nA']:<2d} {dep['idA']:3d} {'Y' if dep['symA'] else 'N':>3s} {dep['sig2A']:5.2f} {'Y' if dep['ramA'] else 'N':>2s} | "
              f"{dep['distB']:2d}/{dep['nB']:<2d} {dep['idB']:3d} {'Y' if dep['symB'] else 'N':>3s} {dep['sig2B']:5.2f} {'Y' if dep['ramB'] else 'N':>2s} | {dep['red_tot']:5d}")
        c["c_seq"] = c_seq; c["c_int"] = c_int; c["k"] = k; c["w"] = w; c["th"] = th
        qt_codes[name] = c; qt_dep[name] = dep

    # Count aggregate theorem departures
    n_abel = sum(1 for d in qt_dep.values() if d["abel"])
    n_has_id = sum(1 for d in qt_dep.values() if d["idA"] > 0 or d["idB"] > 0)
    n_multiset = sum(1 for d in qt_dep.values() if d["distA"] < d["nA"] or d["distB"] < d["nB"])
    n_asym = sum(1 for d in qt_dep.values() if (not d["symA"]) or (not d["symB"]))
    n_ram_viol = sum(1 for d in qt_dep.values() if (not d["ramA"]) or (not d["ramB"]))
    assert (n_abel, n_has_id, n_multiset, n_asym, n_ram_viol) == (4, 10, 7, 10, 4)
    print(f"  Departure summary across 13 QT blocks: abelian={n_abel}/13, contains_identity={n_has_id}/13, "
          f"repeated_multiset={n_multiset}/13, asymmetric={n_asym}/13, Ramanujan_violated={n_ram_viol}/13, rate_bound_0=13/13")

    D88, s88 = BASE_SCHEDULES["844x844_bonus"]
    assert D88 == 21
    _, n_ov88 = verify_base_schedule_lift_universal(H844, G844, H844, G844, [1,2,3,4,5,6,7,8], [1,2,3,4,5,6,8,7], D88, decode_sched(s88))
    print(f"  Bonus [8,4,4]x[8,4,4] (w=16, seq D=32, Delta_T=18): lift-universal D={D88} (P={D88+2}, -34.4%, {n_ov88} overlaps) EXACT PASS")

    # Baselines: BB (5), HGP (4), SC (3)
    bb_codes = {}
    for name in ("BB-72", "BB-144", "BB-288", "BB-360", "BB-756"):
        bb = build_bb(name)
        n = bb["HX"].shape[1]; k = n - gf2_rank(bb["HX"]) - gf2_rank(bb["HZ"])
        assert k == bb["pub_k"]
        th = exact_bipartite_thickness_lb(bb["HX"], bb["HZ"])
        assert th == 2
        circ = build_bb_circuit(bb)
        assert verify_circuit_symplectic_full(circ, check_forward_2n=False)
        bb["circ"] = circ; bb["k"] = k; bb["th"] = th
        bb_codes[name] = bb
    print("  BB-72..756 (5 codes, w=6, qMax=6, thLB=2, D=7, P=8): ALL EXACT PASS")

    hgp_codes = {}
    for name in ("HGP-225", "HGP-400", "HGP-625", "HGP-900"):
        hg = build_hgp_by_name(name)
        n = hg["HX"].shape[1]; k = n - gf2_rank(hg["HX"]) - gf2_rank(hg["HZ"])
        assert k == hg["pub_k"]
        th = exact_bipartite_thickness_lb(hg["HX"], hg["HZ"])
        assert th == 2
        circ = build_hgp_cardinal_circuit(hg)
        assert verify_circuit_symplectic_full(circ, check_forward_2n=True)
        hg["circ"] = circ; hg["k"] = k; hg["th"] = th
        hgp_codes[name] = hg
    print("  HGP-225..900 (4 codes, w=7, qMax=8, thLB=2, D=9, P=11): ALL EXACT PASS")

    sc_codes = {}
    for d in (5, 7, 9):
        sc = build_rotated_sc(d)
        th = exact_bipartite_thickness_lb(sc["HX"], sc["HZ"])
        assert th == 1
        assert verify_circuit_symplectic_full(sc["circ"], check_forward_2n=True)
        sc["th"] = th; sc_codes[f"SC-d{d}"] = sc
    print(f"  SC-d5/7/9 (3 codes, w=4, qMax=4, thLB=1, D=4, P=6): ALL EXACT PASS  [Stage 1&2: {time.time()-t0:.1f}s]")

    # -------------------------------------------------------------------------
    # STAGE 3: EXACT VERTICAL-SLICE DECOMPOSITION, SHIFT-AUT COLLAPSE & TIGHT 1D-SLICE SURGERY BOUNDS
    # -------------------------------------------------------------------------
    t0 = time.time()
    print("\n[STAGE 3] Exact Vertical-Slice Decomposition, Shift-Automorphism Collapse & Tight 1D-Slice Logicals")
    print(f"  {'Code':8s} {'Grp':6s} {'|G|':>3s} {'k':>3s} | {'XB':>3s} {'XA':>3s} {'rk(XB,ZA)':>9s} {'dim(XAB)':>8s} {'Slice?':>10s} | "
          f"{'|C_A|':>5s} {'|Aut|':>5s} {'|Log|':>5s} {'mOrb':>4s} {'sMin':>4s} | {'minW(X,Z)':>9s} {'u_pair':>6s}")
    qt_aut_stats = {}
    qt_surg_best = {}
    for name, c in qt_codes.items():
        HX, HZ, ng, nA, nB = c["HX"], c["HZ"], c["ng"], c["nA"], c["nB"]
        H0, G0, Hp0, Gp0 = c["H0"], c["G0"], c["Hp0"], c["Gp0"]
        pA = [x - 1 for x in c["piA"]]; pB = [x - 1 for x in c["piB"]]
        H1, G1, Hp1, Gp1 = H0[:, pA], G0[:, pA], Hp0[:, pB], Gp0[:, pB]
        n = HX.shape[1]; rX = gf2_rank(HX); rZ = gf2_rank(HZ); k = c["k"]
        def pmat(perm):
            M = np.zeros((ng, ng), dtype=np.uint8)
            for r, col in enumerate(perm): M[r, col] = 1
            return M
        Ig = np.eye(ng, dtype=np.uint8)
        LAs = np.zeros((nA * ng, nA * ng), dtype=np.uint8)
        for i in range(nA): LAs[i*ng:(i+1)*ng, i*ng:(i+1)*ng] = pmat(c["lamA"][i])
        RBs = np.zeros((nB * ng, nB * ng), dtype=np.uint8)
        for j in range(nB): RBs[j*ng:(j+1)*ng, j*ng:(j+1)*ng] = pmat(c["rhoB"][j])
        def embA_all(ker):
            V = np.zeros((nB * len(ker), n), dtype=np.uint8); idx = 0
            for j0 in range(nB):
                for v in ker:
                    for i in range(nA): V[idx, (i*nB+j0)*ng:(i*nB+j0+1)*ng] = v[i*ng:(i+1)*ng]
                    idx += 1
            return V
        def embB_all(ker):
            V = np.zeros((nA * len(ker), n), dtype=np.uint8); idx = 0
            for i0 in range(nA):
                for u in ker:
                    for j in range(nB): V[idx, (i0*nB+j)*ng:(i0*nB+j+1)*ng] = u[j*ng:(j+1)*ng]
                    idx += 1
            return V
        def embA_one(ker):
            V = np.zeros((len(ker), n), dtype=np.uint8)
            for idx, v in enumerate(ker):
                for i in range(nA): V[idx, (i*nB)*ng:(i*nB+1)*ng] = v[i*ng:(i+1)*ng]
            return V
        def embB_one(ker):
            V = np.zeros((len(ker), n), dtype=np.uint8)
            for idx, u in enumerate(ker):
                for j in range(nB): V[idx, j*ng:(j+1)*ng] = u[j*ng:(j+1)*ng]
            return V
        _, _, kTA_H = gf2_rref_and_nullspace(np.vstack([np.kron(H0, Ig), (np.kron(H1, Ig) @ LAs) % 2]) % 2)
        _, _, kTB_H = gf2_rref_and_nullspace(np.vstack([np.kron(Hp0, Ig), (np.kron(Hp1, Ig) @ RBs) % 2]) % 2)
        _, _, kTA_G = gf2_rref_and_nullspace(np.vstack([np.kron(G0, Ig), (np.kron(G1, Ig) @ LAs) % 2]) % 2)
        _, _, kTB_G = gf2_rref_and_nullspace(np.vstack([np.kron(Gp0, Ig), (np.kron(Gp1, Ig) @ RBs) % 2]) % 2)
        Z_A = embA_all(kTA_H); X_B = embB_all(kTB_H); X_A = embA_all(kTA_G)
        dim_XB = gf2_rank(np.vstack([HX, X_B])) - rX
        dim_XA = gf2_rank(np.vstack([HX, X_A])) - rX
        dim_Xtot = gf2_rank(np.vstack([HX, X_B, X_A])) - rX
        symp_rk = gf2_rank((X_B.astype(np.int32) @ Z_A.T.astype(np.int32)) % 2)
        assert dim_XB == k // 2 and dim_XA == k // 2
        assert dim_Xtot == (k // 2) + symp_rk

        # Shift-automorphism subgroup C_G(A) x C_G(B)
        def gen_sub(perms):
            ident = tuple(range(ng)); elems = [ident]; seen = {ident}; q = 0
            while q < len(elems):
                cur = elems[q]; q += 1
                for g in perms:
                    nxt = tuple(g[cur[i]] for i in range(ng))
                    if nxt not in seen: seen.add(nxt); elems.append(nxt)
            return elems
        LG = gen_sub([tuple(p) for p in c["lamA"]])
        RG = gen_sub([tuple(p) for p in c["rhoB"]])
        comm = lambda p, q: all(q[p[i]] == p[q[i]] for i in range(ng))
        CLA = [x for x in LG if all(comm(x, a) for a in c["lamA"])]
        CRB = [y for y in RG if all(comm(y, b) for b in c["rhoB"])]
        auts = set(tuple(y[x[i]] for i in range(ng)) for x in CLA for y in CRB)
        LX, LZ = css_logical_basis(HX, HZ)
        c["LX"], c["LZ"] = LX, LZ
        n_base = nA * nB
        lmats = set()
        for p in auts:
            cmap = np.array([qb * ng + p[g] for qb in range(n_base) for g in range(ng)], dtype=np.int32)
            assert not np.any((HX[:, cmap].astype(np.int32) @ HZ.T.astype(np.int32)) % 2)
            assert not np.any((HZ[:, cmap].astype(np.int32) @ HX.T.astype(np.int32)) % 2)
            MX = (LX[:, cmap].astype(np.int32) @ LZ.T.astype(np.int32)) % 2
            lmats.add(tuple(MX.ravel().tolist()))
        mats = [np.array(m, dtype=np.uint8).reshape(k, k) for m in lmats]
        rng_o = np.random.default_rng(42); max_orb = 0
        for i in range(k):
            v = np.zeros(k, dtype=np.uint8); v[i] = 1
            max_orb = max(max_orb, gf2_rank(np.array([(M @ v) % 2 for M in mats], dtype=np.uint8)))
        for _ in range(150):
            v = rng_o.integers(0, 2, size=k, dtype=np.uint8)
            if np.any(v):
                max_orb = max(max_orb, gf2_rank(np.array([(M @ v) % 2 for M in mats], dtype=np.uint8)))
        min_seeds = math.ceil(k / max_orb)
        qt_aut_stats[name] = dict(dim_Xtot=dim_Xtot, symp_rk=symp_rk, n_auts=len(auts),
                                  n_log_auts=len(lmats), max_orb=max_orb, min_seeds=min_seeds)

        # Fast vectorized search for tightest explicit 1D-slice + low-wt logical pair (L_X, L_Z)
        # Non-triviality tested exactly via (L_opp @ V.T) % 2 != 0!
        def best_slice_logical(V_basis, L_opp, H_opp):
            d = len(V_basis)
            if d == 0: return None
            if d <= 11:
                coeffs = np.arange(1, 1 << d, dtype=np.uint32)
                bits = ((coeffs[:, None] >> np.arange(d, dtype=np.uint32)) & 1).astype(np.uint8)
                cands = (bits.astype(np.int32) @ V_basis.astype(np.int32)) & 1
            else:
                rng_s = np.random.default_rng(77)
                bits = rng_s.integers(0, 2, size=(512, d), dtype=np.uint8)
                cands = np.vstack([V_basis, ((bits.astype(np.int32) @ V_basis.astype(np.int32)) & 1).astype(np.uint8)])
            nontriv = np.any(((cands.astype(np.int32) @ L_opp.T.astype(np.int32)) & 1) != 0, axis=1)
            cands = cands[nontriv]
            if len(cands) == 0: return None
            wts = cands.sum(axis=1)
            # Check top-16 lowest-weight candidates for minimal w + |C_opp(supp)|
            top = np.argsort(wts)[:16]
            best = None
            for idx_c in top:
                v = cands[idx_c]
                wt = int(wts[idx_c])
                copp = int((H_opp[:, v.astype(bool)].sum(1) > 0).sum())
                if best is None or (wt + copp) < (best[0] + best[1]):
                    best = (wt, copp)
            return best

        bx_cands = [best_slice_logical(embB_one(kTB_H), LZ, HZ), best_slice_logical(embA_one(kTA_G), LZ, HZ)]
        bz_cands = [best_slice_logical(embA_one(kTA_H), LX, HX), best_slice_logical(embB_one(kTB_G), LX, HX)]
        # Also include low_wt_basis (12 trials) in case a 2D logical has even lower weight!
        LX_lw = low_wt_basis(HX, LX, n_trials=12, seed=77)
        LZ_lw = low_wt_basis(HZ, LZ, n_trials=12, seed=78)
        bx_cands.append(min((int(v.sum()), int((HZ[:, v.astype(bool)].sum(1) > 0).sum())) for v in LX_lw))
        bz_cands.append(min((int(v.sum()), int((HX[:, v.astype(bool)].sum(1) > 0).sum())) for v in LZ_lw))
        bx = min([x for x in bx_cands if x is not None], key=lambda t: t[0] + t[1])
        bz = min([z for z in bz_cands if z is not None], key=lambda t: t[0] + t[1])
        upair = bx[0] + bx[1] + bz[0] + bz[1]
        qt_surg_best[name] = (bx[0], bz[0], upair)
        canon_str = "YES (100%)" if dim_Xtot == k else f"NO ({dim_Xtot}/{k})"
        print(f"  {name:8s} {c['group']:6s} {ng:3d} {k:3d} | {dim_XB:3d} {dim_XA:3d} {symp_rk:9d} {dim_Xtot:8d} {canon_str:>10s} | "
              f"{len(CLA):5d} {len(auts):5d} {len(lmats):5d} {max_orb:4d} {min_seeds:4d} | ({bx[0]:2d},{bz[0]:2d})   {upair:6d}")

    assert qt_aut_stats["QT-360"]["n_auts"] == 1 and qt_aut_stats["QT-480"]["n_auts"] == 1 and qt_aut_stats["QT-720"]["n_auts"] == 1
    assert qt_aut_stats["QT-864a"]["n_log_auts"] == 1 and qt_aut_stats["QT-864b"]["n_log_auts"] == 1 and qt_aut_stats["QT-864c"]["n_log_auts"] == 1
    assert qt_aut_stats["QT-288"]["n_auts"] == 2 and qt_aut_stats["QT-576"]["n_auts"] == 4
    print(f"  [Stage 3 complete in {time.time()-t0:.1f}s]")

    # -------------------------------------------------------------------------
    # STAGE 4: CERTIFIED EXACT DISTANCES & VERIFIED CIRCUIT-LEVEL FAULT WITNESSES
    # -------------------------------------------------------------------------
    t0 = time.time()
    print("\n[STAGE 4] Exact Distance Proofs (Tillich-Zemor & 3-XOR MILP) + Circuit-Level Fault Witnesses")
    for name, hg in hgp_codes.items():
        H = hg["H1"]
        assert gf2_rank(H) == H.shape[0]
        _, _, ker = gf2_rref_and_nullspace(H)
        kc = ker.shape[0]
        coeffs = np.arange(1, 1 << kc, dtype=np.uint32)
        bits = ((coeffs[:, None] >> np.arange(kc, dtype=np.uint32)) & 1).astype(np.uint8)
        d_ex = int(((bits @ ker) & 1).sum(axis=1).min())
        assert d_ex == hg["d_exact"]
        print(f"  PROVED EXACT (Tillich-Zemor exhaustive 2^{kc}): {name} d_X = d_Z = {d_ex}")

    sc5 = sc_codes["SC-d5"]; sc7 = sc_codes["SC-d7"]
    Hz5_2, Lz5_2, _ = compile_dem_template(sc5["circ"], sc5["LX"], sc5["LZ"], 2, "Z")
    pA0 = [0, 1, 5, 3, 4, 2]
    HX36 = np.vstack([np.kron(H633, G633), np.kron(H633[:, pA0], G633[:, pA0])])
    HZ36 = np.vstack([np.kron(G633, H633[:, pA0]), np.kron(G633[:, pA0], H633)])
    LX36, LZ36 = css_logical_basis(HX36, HZ36)
    bb72 = bb_codes["BB-72"]
    LX72, LZ72 = css_logical_basis(bb72["HX"], bb72["HZ"])
    LZ72_lw = low_wt_basis(bb72["HZ"], LZ72, 120, seed=42)

    milp_jobs = [
        (sc5["HZ"], sc5["LZ"][0], 15.0),
        (sc5["HX"], sc5["LX"][0], 15.0),
        (Hz5_2,     Lz5_2[0],     25.0),
        (sc7["HZ"], sc7["LZ"][0], 15.0),
        (sc7["HX"], sc7["LX"][0], 15.0),
    ]
    milp_jobs.extend((HZ36, LZ36[l], 10.0) for l in range(LX36.shape[0]))
    milp_jobs.extend((bb72["HZ"], LZ72_lw[l], 25.0) for l in range(12))

    spawn_ctx = mp.get_context("spawn")
    with ProcessPoolExecutor(max_workers=min(12, n_workers), mp_context=spawn_ctx) as ex:
        mres = list(ex.map(milp_exact_distance_row, milp_jobs))

    assert mres[0][0] == 0 and mres[0][1] == 5 and mres[1][0] == 0 and mres[1][1] == 5 and mres[2][0] == 0 and mres[2][1] == 5
    print("  PROVED EXACT (scipy.optimize.milp 3-XOR): SC-d5 static d=5 AND 2-round circuit d_circ_Z=5")
    assert mres[3][0] == 0 and mres[3][1] == 7 and mres[4][0] == 0 and mres[4][1] == 7
    print("  PROVED EXACT (scipy.optimize.milp 3-XOR): SC-d7 static d_X = d_Z = 7")
    r36 = mres[5:5 + LX36.shape[0]]
    assert all(x[0] == 0 for x in r36) and min(x[1] for x in r36) == 4
    print("  PROVED EXACT (scipy.optimize.milp 3-XOR): QT-36 unlifted base [[36,8,4]] d_X = 4")
    r72 = mres[5 + LX36.shape[0]:]
    assert all(x[0] == 0 for x in r72) and min(x[1] for x in r72) == 6
    print("  PROVED EXACT (scipy.optimize.milp 3-XOR, all 12 rows): BB-72 static d_X = 6")

    # Verify circuit-level fault witnesses (upper bounds d_circ <= w)
    def check_witness(label, circ, LX, LZ, R, basis, w_key, expected_w):
        H_d, L_d, _ = compile_dem_template(circ, LX, LZ, R, basis=basis)
        idxs = CIRC_WITNESSES[w_key]
        assert len(idxs) == expected_w
        e = np.zeros(H_d.shape[1], dtype=np.uint8); e[idxs] = 1
        assert not np.any((H_d.astype(np.int32) @ e.astype(np.int32)) % 2)
        assert np.any((L_d.astype(np.int32) @ e.astype(np.int32)) % 2)
        print(f"  VERIFIED FAULT WITNESS (R={R}, {basis}-mem): {label:12s} d_circ_{basis} <= {expected_w:2d}")

    bb144 = bb_codes["BB-144"]; LX144, LZ144 = css_logical_basis(bb144["HX"], bb144["HZ"])
    bb_codes["BB-72"]["LX"], bb_codes["BB-72"]["LZ"] = LX72, LZ72
    bb_codes["BB-144"]["LX"], bb_codes["BB-144"]["LZ"] = LX144, LZ144
    LX288, LZ288 = css_logical_basis(bb_codes["BB-288"]["HX"], bb_codes["BB-288"]["HZ"])
    bb_codes["BB-288"]["LX"], bb_codes["BB-288"]["LZ"] = LX288, LZ288
    for hname in ("HGP-225", "HGP-400", "HGP-625"):
        hgp_codes[hname]["LX"], hgp_codes[hname]["LZ"] = css_logical_basis(hgp_codes[hname]["HX"], hgp_codes[hname]["HZ"])

    check_witness("BB-72",      bb72["circ"],  LX72,  LZ72,  3, "Z", "BB-72_R3_Z", 6)
    check_witness("BB-144",     bb144["circ"], LX144, LZ144, 2, "X", "BB-144_R2_X", 10)
    check_witness("HGP-225",    hgp_codes["HGP-225"]["circ"], hgp_codes["HGP-225"]["LX"], hgp_codes["HGP-225"]["LZ"], 2, "Z", "HGP-225_R2_Z", 6)
    check_witness("HGP-400",    hgp_codes["HGP-400"]["circ"], hgp_codes["HGP-400"]["LX"], hgp_codes["HGP-400"]["LZ"], 2, "Z", "HGP-400_R2_Z", 6)
    q144 = qt_codes["QT-144"]
    check_witness("QT-144-seq", q144["c_seq"], q144["LX"], q144["LZ"], 2, "Z", "QT-144-seq_R2_Z", 7)
    check_witness("QT-144-seq", q144["c_seq"], q144["LX"], q144["LZ"], 2, "X", "QT-144-seq_R2_X", 7)
    LXq144_lw = low_wt_basis(q144["HX"], q144["LX"], 200, seed=42)
    LZq144_lw = low_wt_basis(q144["HZ"], q144["LZ"], 200, seed=42)
    check_witness("QT-144-int", q144["c_int"], LXq144_lw, LZq144_lw, 2, "Z", "QT-144-int_R2_Z", 10)
    check_witness("QT-144-int", q144["c_int"], LXq144_lw, LZq144_lw, 2, "X", "QT-144-int_R2_X", 9)
    print(f"  [Stage 4 complete in {time.time()-t0:.1f}s]")

    # -------------------------------------------------------------------------
    # STAGE 5A: HIGH-SHOT CIRCUIT-LEVEL MEMORY MC (ALL 13 QT-INT + 4 QT-SEQ + 6 BASELINES)
    # -------------------------------------------------------------------------
    t0 = time.time()
    print("\n[STAGE 5A] Circuit-Level Memory Monte Carlo (ALL 13 QT-int + 4 QT-seq + 6 Baselines, 95% Clopper-Pearson CIs)")

    global _CIRCS_MC, _TEMPLATES_MC
    circs_mc = {}
    meta_mc = {}
    for d, R in ((5, 5), (7, 6)):
        sc = sc_codes[f"SC-d{d}"]
        lbl = f"SC-d{d}"; circs_mc[lbl] = (sc["circ"], sc["LX"], sc["LZ"])
        meta_mc[lbl] = dict(n=sc["n"], k=1, d_pub=d, w=4, D=4, P=6, N=sc["n"]+sc["HX"].shape[0]+sc["HZ"].shape[0], R=R)
    for name, R in (("BB-144", 6), ("BB-288", 4)):
        b = bb_codes[name]; circs_mc[name] = (b["circ"], b["LX"], b["LZ"])
        meta_mc[name] = dict(n=b["HX"].shape[1], k=b["k"], d_pub=b["pub_d"], w=6, D=7, P=8, N=b["HX"].shape[1]+b["HX"].shape[0]+b["HZ"].shape[0], R=R)
    for name, R in (("HGP-400", 4), ("HGP-625", 3)):
        h = hgp_codes[name]; circs_mc[name] = (h["circ"], h["LX"], h["LZ"])
        meta_mc[name] = dict(n=h["HX"].shape[1], k=h["k"], d_pub=h["d_exact"], w=7, D=9, P=11, N=h["HX"].shape[1]+h["HX"].shape[0]+h["HZ"].shape[0], R=R)
    for name, c in qt_codes.items():
        n = c["HX"].shape[1]; R = 4 if n <= 360 else 3
        N_tot = n + c["HX"].shape[0] + c["HZ"].shape[0]
        lbl_i = name + "-int"
        circs_mc[lbl_i] = (c["c_int"], c["LX"], c["LZ"])
        meta_mc[lbl_i] = dict(n=n, k=c["k"], d_pub=min(c["pub_d"]), w=c["w"], D=c["c_int"]["D"], P=c["c_int"]["P"], N=N_tot, R=R)
        if name in ("QT-144", "QT-288", "QT-648", "QT-864b"):
            lbl_s = name + "-seq"
            circs_mc[lbl_s] = (c["c_seq"], c["LX"], c["LZ"])
            meta_mc[lbl_s] = dict(n=n, k=c["k"], d_pub=min(c["pub_d"]), w=c["w"], D=c["c_seq"]["D"], P=c["c_seq"]["P"], N=N_tot, R=R)
    _CIRCS_MC = circs_mc

    # Precompile all 46 DEM+BP templates once in parallel
    tpl_jobs = [(lbl, meta_mc[lbl]["R"], b) for lbl in circs_mc for b in ("Z", "X")]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        _TEMPLATES_MC = dict(ex.map(_build_tpl_worker, tpl_jobs))

    # Carefully balanced high-shot plan: brackets p_0 with non-zero failures on all 13 QT-int + baselines
    # and resolves high-precision CIs at common comparison points p=2e-3 & p=3e-3 (Model A) and Model B!
    plan_A = [
        ("SC-d5",       [(0.002, 1536), (0.003, 1024), (0.004, 512), (0.006, 256)], 8),
        ("SC-d7",       [(0.002, 2048), (0.003, 1536), (0.004, 768), (0.007, 256)], 8),
        ("BB-144",      [(0.002, 3072), (0.003, 4096), (0.004, 768), (0.006, 256), (0.008, 160)], 8),
        ("BB-288",      [(0.003, 1536), (0.004, 1536), (0.006, 320), (0.008, 160)], 8),
        ("HGP-400",     [(0.002, 1024), (0.003, 512), (0.004, 160)], 4),
        ("HGP-625",     [(0.002, 768), (0.003, 640), (0.004, 160), (0.005, 128)], 4),
        ("QT-144-seq",  [(0.001, 768), (0.0015, 384), (0.002, 384)], 8),
        ("QT-144-int",  [(0.001, 1024), (0.002, 1024), (0.003, 384)], 8),
        ("QT-144b-int", [(0.002, 768), (0.003, 384)], 8),
        ("QT-216-int",  [(0.002, 768), (0.003, 512), (0.004, 160)], 8),
        ("QT-288-seq",  [(0.0015, 384), (0.002, 384), (0.003, 160)], 8),
        ("QT-288-int",  [(0.002, 2048), (0.003, 768), (0.004, 160)], 8),
        ("QT-360-int",  [(0.002, 768), (0.003, 512), (0.004, 160)], 4),
        ("QT-432-int",  [(0.002, 384), (0.003, 512), (0.004, 160), (0.0045, 96)], 4),
        ("QT-480-int",  [(0.001, 256), (0.002, 256), (0.003, 96)], 4),
        ("QT-576-int",  [(0.002, 512), (0.003, 768), (0.004, 160), (0.005, 96)], 4),
        ("QT-648-seq",  [(0.002, 384), (0.003, 160)], 4),
        ("QT-648-int",  [(0.002, 512), (0.003, 768), (0.004, 160)], 4),
        ("QT-720-int",  [(0.002, 384), (0.003, 768), (0.004, 160)], 4),
        ("QT-864a-int", [(0.001, 192), (0.002, 192), (0.003, 96)], 4),
        ("QT-864b-seq", [(0.001, 160), (0.0015, 160)], 4),
        ("QT-864b-int", [(0.001, 256), (0.0015, 192), (0.002, 192), (0.003, 96)], 4),
        ("QT-864c-int", [(0.001, 192), (0.002, 192), (0.003, 96)], 4),
    ]
    plan_B = [
        ("BB-144",      [(0.004, 1024), (0.006, 512), (0.009, 256)], 8),
        ("HGP-400",     [(0.003, 768), (0.004, 512)], 4),
        ("QT-144-seq",  [(0.002, 768), (0.003, 384)], 8),
        ("QT-144-int",  [(0.002, 768), (0.003, 384)], 8),
        ("QT-288-int",  [(0.003, 768), (0.004, 512)], 8),
        ("QT-648-seq",  [(0.004, 256), (0.005, 256)], 4),
        ("QT-648-int",  [(0.004, 256), (0.005, 256)], 4),
    ]

    mc_jobs = []
    for ir, plan, base_seed in ((1.0, plan_A, 100000), (0.1, plan_B, 700000)):
        for ci, (lbl, plist, ok) in enumerate(plan):
            for pi, (p, nsh) in enumerate(plist):
                for bi, basis in enumerate(("Z", "X")):
                    nc = 8 if nsh >= 2048 else (4 if nsh >= 512 else 2)
                    q, r = divmod(nsh, nc)
                    for k_c in range(nc):
                        sh = q + (1 if k_c < r else 0)
                        seed = base_seed + ci * 2000 + pi * 200 + bi * 40 + k_c
                        mc_jobs.append((lbl, basis, p, ir, sh, seed, ok))
    # Sort heaviest chunks first to prevent tail stragglers across workers!
    mc_jobs.sort(key=lambda j: meta_mc[j[0]]["n"] * meta_mc[j[0]]["w"] * j[4], reverse=True)

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        mc_out = list(ex.map(_mc_chunk_worker, mc_jobs, chunksize=1))

    agg = {}
    for lbl, ir, p, basis, nsh, f, cv in mc_out:
        key = (ir, lbl, p, basis)
        if key not in agg: agg[key] = [0, 0, 0]
        agg[key][0] += f; agg[key][1] += nsh; agg[key][2] += cv

    mc_res = {"Model_A": {}, "Model_B": {}}
    for m_key, m_title, ir, plan in (("Model_A", "Model A (Uniform, p_idle = p)", 1.0, plan_A),
                                     ("Model_B", "Model B (Low-idle, p_idle = 0.1*p)", 0.1, plan_B)):
        print(f"\n  --- {m_title} ---")
        for lbl, plist, _ in plan:
            mm = meta_mc[lbl]; R = mm["R"]; k = mm["k"]
            pts = {}
            parts = []
            for p, _ in plist:
                fZ, nZ, _ = agg[(ir, lbl, p, "Z")]
                fX, nX, _ = agg[(ir, lbl, p, "X")]
                rec = combined_pL_ci(fZ, nZ, fX, nX, R, alpha=0.05)
                pts[p] = rec
                if rec["pt"] == 0.0:
                    parts.append(f"p={p:.4g}:(0,0)/{nZ} <= {rec['hi']:.2e} (1s:{rec['joint_1s']:.2e})")
                else:
                    parts.append(f"p={p:.4g}:({fZ:3d},{fX:3d})/{nZ} {rec['pt']:.2e}[{rec['lo']:.2e},{rec['hi']:.2e}]")
            p0, p0_lo, p0_hi = crossing_ci_95([p for p, _ in plist], pts, k)
            mc_res[m_key][lbl] = dict(meta=mm, pts=pts, p0=p0, p0_lo=p0_lo, p0_hi=p0_hi)
            if math.isnan(p0): p0s = "   N/A              "
            elif p0 < 0: p0s = f"<{abs(p0)*100:.2f}%              "
            else:
                ls = f"{p0_lo*100:.3f}" if not math.isnan(p0_lo) else f"<{plist[0][0]*100:.2f}"
                hs = f"{p0_hi*100:.3f}" if not math.isnan(p0_hi) else f">{plist[-1][0]*100:.2f}"
                p0s = f"{p0*100:.3f}%[{ls},{hs}]"
            print(f"  {lbl:12s} w={mm['w']:2d} D={mm['D']:2d} P={mm['P']:2d} R={R} N/k={mm['N']/k:5.1f} p0={p0s:21s} | " + " ; ".join(parts))

    # Pairwise 95% ratio CIs (BOTH Jeffreys-Beta 95% CI AND conservative 4-basis Bonferroni CP bound)
    A = mc_res["Model_A"]; B = mc_res["Model_B"]
    print("\n  --- Key Pairwise Logical Error Rate Ratios (95% Jeffreys-Beta CI & Conservative 4-Basis Bonferroni CP) ---")
    ratio_specs = [
        ("Model A: QT-144-seq / QT-144-int @ p=2e-3",      A["QT-144-seq"]["pts"][0.002],   A["QT-144-int"]["pts"][0.002]),
        ("Model A: QT-288-seq / QT-288-int @ p=2e-3",      A["QT-288-seq"]["pts"][0.002],   A["QT-288-int"]["pts"][0.002]),
        ("Model A: QT-288-seq / QT-288-int @ p=3e-3",      A["QT-288-seq"]["pts"][0.003],   A["QT-288-int"]["pts"][0.003]),
        ("Model A: QT-648-seq / QT-648-int @ p=3e-3",      A["QT-648-seq"]["pts"][0.003],   A["QT-648-int"]["pts"][0.003]),
        ("Model A: QT-864b-seq / QT-864b-int @ p=1.5e-3",  A["QT-864b-seq"]["pts"][0.0015], A["QT-864b-int"]["pts"][0.0015]),
        ("Model B: QT-144-seq / QT-144-int @ p=3e-3",      B["QT-144-seq"]["pts"][0.003],   B["QT-144-int"]["pts"][0.003]),
        ("Model B: QT-648-seq / QT-648-int @ p=5e-3",      B["QT-648-seq"]["pts"][0.005],   B["QT-648-int"]["pts"][0.005]),
        ("Model A: HGP-400 / QT-288-int @ p=2e-3 (k=16)",  A["HGP-400"]["pts"][0.002],      A["QT-288-int"]["pts"][0.002]),
        ("Model A: HGP-400 / QT-288-int @ p=3e-3 (k=16)",  A["HGP-400"]["pts"][0.003],      A["QT-288-int"]["pts"][0.003]),
        ("Model A: HGP-625 / QT-576-int @ p=3e-3 (k~25)",  A["HGP-625"]["pts"][0.003],      A["QT-576-int"]["pts"][0.003]),
        ("Model A: QT-144-int / BB-144 @ p=3e-3 (k=12)",   A["QT-144-int"]["pts"][0.003],   A["BB-144"]["pts"][0.003]),
        ("Model A: QT-576-int / BB-288 @ p=4e-3",          A["QT-576-int"]["pts"][0.004],   A["BB-288"]["pts"][0.004]),
        ("Model A: QT-648-int / BB-288 @ p=4e-3",          A["QT-648-int"]["pts"][0.004],   A["BB-288"]["pts"][0.004]),
        ("Model A: QT-864b-int / QT-288-int @ p=2e-3",     A["QT-864b-int"]["pts"][0.002],  A["QT-288-int"]["pts"][0.002]),
        ("Model A: QT-864b-int / QT-576-int @ p=3e-3",     A["QT-864b-int"]["pts"][0.003],  A["QT-576-int"]["pts"][0.003]),
        ("Model B: HGP-400 / QT-288-int @ p=3e-3",         B["HGP-400"]["pts"][0.003],      B["QT-288-int"]["pts"][0.003]),
        ("Model B: HGP-400 / QT-288-int @ p=4e-3",         B["HGP-400"]["pts"][0.004],      B["QT-288-int"]["pts"][0.004]),
    ]
    ratios = {}
    for ri, (desc, rA, rB) in enumerate(ratio_specs):
        pt, j_lo, j_hi, b_lo, b_hi = ratio_ci_95(rA, rB, seed=99991 + ri)
        ratios[desc] = (pt, j_lo, j_hi, b_lo, b_hi)
        pts_s = f"{pt:7.2f}x" if math.isfinite(pt) else "   inf  "
        bhis_s = f"{b_hi:7.2f}x" if math.isfinite(b_hi) else "    inf "
        print(f"  {desc:48s}: {pts_s} | Jeffreys 95%: [{j_lo:6.2f}x, {j_hi:7.2f}x] | Bonf-CP: [{b_lo:5.2f}x, {bhis_s}]")
    print(f"  [Stage 5A complete in {time.time()-t0:.1f}s]")

    # Statistical assertions on Stage 5A (using rigorous 95% Jeffreys CI lower bounds AND conservative Bonf-CP!)
    assert 0.0055 <= A["BB-144"]["p0"] <= 0.0072 and 0.0062 <= A["BB-288"]["p0"] <= 0.0080
    # 1. Interleaved strictly beats sequential (95% Jeffreys CI lower bound >> 1 across all tested pairs)!
    assert ratios["Model A: QT-144-seq / QT-144-int @ p=2e-3"][1] > 4.0 and ratios["Model A: QT-144-seq / QT-144-int @ p=2e-3"][3] > 2.0
    assert ratios["Model A: QT-288-seq / QT-288-int @ p=2e-3"][1] > 10.0 and ratios["Model A: QT-288-seq / QT-288-int @ p=2e-3"][3] > 5.0
    assert ratios["Model A: QT-288-seq / QT-288-int @ p=3e-3"][1] > 10.0 and ratios["Model A: QT-288-seq / QT-288-int @ p=3e-3"][3] > 7.0
    assert ratios["Model A: QT-648-seq / QT-648-int @ p=3e-3"][1] > 40.0 and ratios["Model A: QT-648-seq / QT-648-int @ p=3e-3"][3] > 15.0
    assert ratios["Model A: QT-864b-seq / QT-864b-int @ p=1.5e-3"][1] > 2.0
    assert ratios["Model B: QT-144-seq / QT-144-int @ p=3e-3"][1] > 1.5
    assert ratios["Model B: QT-648-seq / QT-648-int @ p=5e-3"][1] > 3.0
    # 2. Finite QT-int beats matched HGP (95% Jeffreys CI lower bound > 1)!
    assert ratios["Model A: HGP-400 / QT-288-int @ p=2e-3 (k=16)"][1] > 4.0 and ratios["Model A: HGP-400 / QT-288-int @ p=2e-3 (k=16)"][3] > 1.5
    assert ratios["Model A: HGP-400 / QT-288-int @ p=3e-3 (k=16)"][1] > 1.3
    assert ratios["Model A: HGP-625 / QT-576-int @ p=3e-3 (k~25)"][1] > 2.0 and ratios["Model A: HGP-625 / QT-576-int @ p=3e-3 (k~25)"][3] > 1.0
    # 3. BB beats QT-int at 95% CI lower bound >> 1!
    assert ratios["Model A: QT-144-int / BB-144 @ p=3e-3 (k=12)"][1] > 60.0 and ratios["Model A: QT-144-int / BB-144 @ p=3e-3 (k=12)"][3] > 30.0
    assert ratios["Model A: QT-576-int / BB-288 @ p=4e-3"][1] > 50.0 and ratios["Model A: QT-576-int / BB-288 @ p=4e-3"][3] > 15.0
    assert ratios["Model A: QT-648-int / BB-288 @ p=4e-3"][1] > 40.0 and ratios["Model A: QT-648-int / BB-288 @ p=4e-3"][3] > 15.0
    # 4. Universal check-weight cliff: ALL 4 w=12 QT blocks have p_L(2e-3) > 1.0e-2 and p0 < 0.26% < all larger w=9 QT!
    assert ratios["Model A: QT-864b-int / QT-576-int @ p=3e-3"][1] > 15.0
    for w12 in ("QT-480-int", "QT-864a-int", "QT-864b-int", "QT-864c-int"):
        assert A[w12]["pts"][0.002]["pt"] > 0.010, f"{w12} did not exhibit w=12 cliff!"
        assert A[w12]["p0"] < 0.0026, f"{w12} p0 unexpectedly high: {A[w12]['p0']}"
    for w9_big in ("QT-288-int", "QT-360-int", "QT-432-int", "QT-576-int", "QT-648-int", "QT-720-int"):
        assert A[w9_big]["p0"] > 0.0030, f"{w9_big} p0 unexpectedly low!"

    # -------------------------------------------------------------------------
    # STAGE 5B: DIRECT MATCHED-LOGICAL-ERROR-TARGET MEMORY COMPARISON (ZERO EXTRAPOLATION!)
    # -------------------------------------------------------------------------
    print("\n[STAGE 5B] Direct Matched-Logical-Error-Target Memory Comparison (Model A, 100% Measured 95% CIs)")

    def eval_memory_workload(title, K_w, T_ticks, p_op, eps_target, code_list):
        print(f"\n  --- {title}: K={K_w} logical qubits, T_mem={T_ticks} ticks, p={p_op:.0e}, target eps_mem={eps_target:.2f} ---")
        print(f"  {'Code':12s} {'M':>3s} {'k_tot':>5s} {'P':>2s} {'R_m':>3s} {'Q_mem':>6s} {'V_mem(q-tk)':>11s} | {'P_reg [95% CI]':>28s} | {'Status(95%)'}")
        res_wl = {}
        for lbl in code_list:
            mm = A[lbl]["meta"]; rec = A[lbl]["pts"][p_op]
            M = math.ceil(K_w / mm["k"])
            Rm = math.ceil(T_ticks / mm["P"])
            Q = M * mm["N"]
            V = Q * (Rm * mm["P"])
            mR = M * Rm
            Preg_pt = 1.0 - (1.0 - rec["pt"]) ** mR
            Preg_lo = 1.0 - (1.0 - rec["lo"]) ** mR
            Preg_hi = 1.0 - (1.0 - rec["hi"]) ** mR
            if Preg_hi <= eps_target: status = "PASS (95%)"
            elif Preg_lo > eps_target: status = "FAIL (95%)"
            else: status = "BORDERLINE"
            res_wl[lbl] = dict(M=M, Q=Q, V=V, pt=Preg_pt, lo=Preg_lo, hi=Preg_hi, status=status)
            print(f"  {lbl:12s} {M:3d} {M*mm['k']:5d} {mm['P']:2d} {Rm:3d} {Q:6d} {V:11,d} | "
                  f"{Preg_pt:7.4f} [{Preg_lo:7.4f}, {Preg_hi:7.4f}] | {status}")
        return res_wl

    wl_M1 = eval_memory_workload(
        "Workload M1", 16, 104, 0.002, 0.05,
        ["BB-144", "QT-144-int", "QT-144b-int", "QT-216-int", "QT-288-int", "QT-360-int",
         "QT-432-int", "QT-576-int", "QT-648-int", "QT-720-int",
         "QT-480-int", "QT-864a-int", "QT-864b-int", "QT-864c-int",
         "HGP-400", "HGP-625", "SC-d5", "SC-d7"]
    )
    wl_M2 = eval_memory_workload(
        "Workload M2", 24, 104, 0.003, 0.10,
        ["BB-144", "BB-288", "QT-144-int", "QT-144b-int", "QT-216-int", "QT-288-int", "QT-360-int",
         "QT-432-int", "QT-576-int", "QT-648-int", "QT-720-int",
         "QT-480-int", "QT-864a-int", "QT-864b-int", "QT-864c-int",
         "HGP-400", "HGP-625", "SC-d5", "SC-d7"]
    )
    # Assert certified matched-error-target memory outcomes!
    assert wl_M1["BB-144"]["status"] == "PASS (95%)"
    assert wl_M1["QT-288-int"]["status"] == "PASS (95%)"
    assert wl_M1["HGP-400"]["status"] != "PASS (95%)"
    assert wl_M1["SC-d5"]["status"] == "FAIL (95%)"
    assert wl_M1["QT-288-int"]["V"] < wl_M1["HGP-625"]["V"] / 2.0
    assert wl_M1["QT-288-int"]["V"] < wl_M1["SC-d7"]["V"] / 2.5
    assert wl_M2["BB-144"]["status"] == "PASS (95%)" and wl_M2["BB-288"]["status"] == "PASS (95%)"
    assert wl_M2["QT-576-int"]["status"] == "PASS (95%)"
    assert wl_M2["HGP-625"]["status"] == "FAIL (95%)"
    assert wl_M2["BB-144"]["V"] < wl_M2["QT-576-int"]["V"]

    # -------------------------------------------------------------------------
    # STAGE 6: ALL-13-QT + BB + HGP CLIFFORD+T ARCHITECTURAL & ERROR-BUDGET AUDIT
    # (NO UNSIMULATED MITTEN CODES; EXPLICITLY USES MEASURED p_L, N_T, AND eps_tot!)
    # -------------------------------------------------------------------------
    print("\n[STAGE 6] Universal Clifford+T Architectural Resource Accounting & Error-Budget Audit (K=120, n_fac=4)")
    print("  Note: Surgery circuits are NOT simulated; per-cycle volumes are architectural estimates using")
    print("        matrix-computed optimistic L=1 CKBB/CHRY pair bounds and Stage-3 shift-automorphism minSeeds.")
    print("        Every row is explicitly audited against its measured Stage-5 memory p_L 95% CI!")

    K_target = 120; n_fac = 4; a_fac = 29
    N_T_large = 10_000_000; eps_large = 0.01; eps_meas_budget = 0.05

    # Compute HGP-400 and HGP-625 optimistic L=1 CKBB pair bounds
    hgp_surg = {}
    for hname in ("HGP-400", "HGP-625"):
        hg = hgp_codes[hname]
        LX_lw = low_wt_basis(hg["HX"], hg["LX"], n_trials=60, seed=77)
        LZ_lw = low_wt_basis(hg["HZ"], hg["LZ"], n_trials=60, seed=78)
        bx = min((int(v.sum()), int((hg["HZ"][:, v.astype(bool)].sum(1) > 0).sum())) for v in LX_lw)
        bz = min((int(v.sum()), int((hg["HX"][:, v.astype(bool)].sum(1) > 0).sum())) for v in LZ_lw)
        hgp_surg[hname] = (bx[0], bz[0], bx[0] + bx[1] + bz[0] + bz[1])

    # Build complete 17-architecture table: BB-144, BB-288, HGP-400, HGP-625, and ALL 13 QT-int blocks!
    # d_surg = published minimum distance upper bound (exact for HGP); no arbitrary hardcoded values!
    archs = [
        # (lbl, k, ku, c, P, d_surg, th, u_stat, u_dyn, a_inter, f_fac, p_audit)
        ("BB-144",      12, 11,  288,  8, 12, 2,   90,   90, 22, 454, 0.003),
        ("BB-288",      12, 11,  576,  8, 18, 2,  158,  158, 34, 463, 0.003),
        ("HGP-400",     16, 15,  784, 11,  6, 2, 2*hgp_surg["HGP-400"][2], hgp_surg["HGP-400"][2], 20, 463, 0.003),
        ("HGP-625",     25, 24, 1225, 11,  8, 2, 2*hgp_surg["HGP-625"][2], hgp_surg["HGP-625"][2], 25, 463, 0.003),
    ]
    for qname, qc in qt_codes.items():
        lbl = qname + "-int"
        k = qc["k"]; c_mod = qc["HX"].shape[1] + qc["HX"].shape[0] + qc["HZ"].shape[0]
        d_s = min(qc["pub_d"]); ms = qt_aut_stats[qname]["min_seeds"]
        up = qt_surg_best[qname][2]
        u_stat = min(ms * up, c_mod)  # conservative cap at 1.0*c_mod
        u_dyn = up
        a_inter = 2 * d_s  # minimal 2*d_surg inter-module bridge proxy
        p_aud = 0.003 if (0.003 in A[lbl]["pts"]) else 0.002
        archs.append((lbl, k, k - 1, c_mod, qc["c_int"]["P"], d_s, qc["th"], u_stat, u_dyn, a_inter, 463, p_aud))

    M_ref = math.ceil(K_target / 11)
    Q_ref = M_ref * (576 + 158 + 34) - 34 + n_fac * (463 + a_fac)
    V_ref = Q_ref * (18 * 8)

    print(f"\n  {'Arch':12s} {'M':>2s} {'th':>2s} {'P':>2s} {'d_s':>3s} {'u_st':>4s} {'u_dy':>4s} | "
          f"{'Q_stat':>7s} {'Q_dyn':>7s} {'tau_M':>5s} {'V_SC/BB':>7s} {'V_NA/BB':>7s} | "
          f"{'p_aud':>5s} {'N_T_max(eps=0.05) [95% CI]':>27s} | {'pL_req(1e7,1e-2)':>16s}")
    arch_ratios = {}
    for lbl, k, ku, c_mod, P, ds, th, ust, udy, ai, ff, p_aud in archs:
        M = math.ceil(K_target / ku)
        Q_st = M * (c_mod + ust + ai) - ai + n_fac * (ff + a_fac)
        Q_dy = M * (c_mod + udy + ai) - ai + n_fac * (ff + a_fac)
        tau = ds * P
        r_sc = (Q_st * tau) / V_ref; r_na = (Q_dy * tau) / V_ref
        arch_ratios[lbl] = (r_sc, r_na, M, ds)
        # Memory-only max T-count N_T_max at p_aud for eps_tot = 0.05:
        # 1 - (1 - p_L)^(M * (N_T / n_fac) * ds) <= eps_meas_budget
        rec = A[lbl]["pts"][p_aud]
        def max_nt(pL_val):
            if pL_val <= 0.0: return float("inf")
            if pL_val >= 1.0: return 0.0
            cyc_max = math.log(1.0 - eps_meas_budget) / (M * ds * math.log(1.0 - pL_val))
            return n_fac * cyc_max
        nt_pt = max_nt(rec["pt"]); nt_lo = max_nt(rec["hi"]); nt_hi = max_nt(rec["lo"])
        # Required per-round p_L for K=120, N_T=10^7, eps_tot=10^-2:
        R_tot_large = math.ceil(N_T_large / n_fac) * ds
        pL_req = 1.0 - (1.0 - eps_large) ** (1.0 / (M * R_tot_large))
        nt_hi_s = f"{nt_hi:8.1f}" if math.isfinite(nt_hi) else "     inf"
        nt_pt_s = f"{nt_pt:8.1f}" if math.isfinite(nt_pt) else "     inf"
        print(f"  {lbl:12s} {M:2d} {th:2d} {P:2d} {ds:3d} {ust:4d} {udy:4d} | "
              f"{Q_st:7,d} {Q_dy:7,d} {tau:5d} {r_sc:6.2f}x {r_na:6.2f}x | "
              f"{p_aud:.0e} {nt_pt_s} [{nt_lo:6.1f}, {nt_hi_s}] | {pL_req:16.2e}")

    # Empirical exclusion check at p = 1e-3 for N_T=10^7, eps_tot=1e-2 (using measured p_L(1e-3) 95% CI lower bound!)
    print("\n  Empirical exclusion check for (K=120, N_T=10^7, eps_tot=10^-2) at p=1e-3 (Model A):")
    for lbl in ("QT-144-int", "QT-480-int", "QT-864a-int", "QT-864b-int", "QT-864c-int"):
        rec = A[lbl]["pts"][0.001]
        _, _, M, ds = arch_ratios[lbl]
        pL_req = 1.0 - (1.0 - eps_large) ** (1.0 / (M * math.ceil(N_T_large / n_fac) * ds))
        if rec["lo"] > 0:
            ratio_exc = rec["lo"] / pL_req
            print(f"    {lbl:12s}: measured p_L(1e-3) 95% CI lower bound = {rec['lo']:.2e} vs pL_req = {pL_req:.2e} "
                  f"(EXCEEDS target by > {ratio_exc:.1e}x -> EXCLUDED)")
        else:
            print(f"    {lbl:12s}: measured p_L(1e-3) 95% CI = [0, {rec['hi']:.2e}] vs pL_req = {pL_req:.2e} (0 failures in {rec['nZ']} sh/basis)")
    assert A["QT-144-int"]["pts"][0.001]["lo"] > 1e5 * (1.0 - (1.0 - eps_large) ** (1.0 / (arch_ratios["QT-144-int"][2] * math.ceil(N_T_large / n_fac) * arch_ratios["QT-144-int"][3])))
    assert A["QT-864b-int"]["pts"][0.001]["lo"] > 1e5 * (1.0 - (1.0 - eps_large) ** (1.0 / (arch_ratios["QT-864b-int"][2] * math.ceil(N_T_large / n_fac) * arch_ratios["QT-864b-int"][3])))
    # Assert every distance-comparable (d_pub >= 16) QT block exceeds BB-288 on BOTH static SC and dynamic NA per-cycle volume!
    for qn in ("QT-216-int", "QT-288-int", "QT-360-int", "QT-432-int", "QT-480-int",
               "QT-576-int", "QT-648-int", "QT-720-int", "QT-864a-int", "QT-864b-int", "QT-864c-int"):
        assert arch_ratios[qn][0] > 1.0 and arch_ratios[qn][1] > 1.0, f"{qn} beat BB-288!"

    # -------------------------------------------------------------------------
    # STAGE 7: SCALING-LAW CROSSOVER EXTRAPOLATIONS FROM ASSUMED THRESHOLDS (NOT BOUNDS!)
    # -------------------------------------------------------------------------
    print("\n[STAGE 7] Scaling-Law Crossover Extrapolations from Assumed Thresholds (Illustrative Only — NOT Rigorous Bounds)")
    print("  Assumed ansatz: p_L(p) = (p / p_th)^(0.5 * eta * d) [unit prefactor A=1], constant-rate QT (R_Q, delta_Q)")
    print("  vs fixed-k BB (d_B = c_B * sqrt(n_B), c_B = 1.06). True asymptotic thresholds & prefactors are not proved.")
    crossover_cases = [
        ("Model A Extrap: QT-int (w=9, P=13, assumed p_th=0.43%, eta=0.85, R=0.0486, delta=0.0417) vs BB (p_th=0.70%, P=8)",
         0.0043, 0.85, 0.0486, 0.0417, 13, 0.0070, 0.85, 12, 1.06, 8),
        ("Model A Extrap: QT-seq (w=9, P=20, assumed p_th=0.24%, eta=0.70, R=0.0486, delta=0.0417) vs BB (p_th=0.70%, P=8)",
         0.0024, 0.70, 0.0486, 0.0417, 20, 0.0070, 0.85, 12, 1.06, 8),
        ("Model B Extrap: QT-int (w=9, P=13, assumed p_th=0.60%, eta=0.85, R=0.0486, delta=0.0417) vs BB (p_th=0.95%, P=8)",
         0.0060, 0.85, 0.0486, 0.0417, 13, 0.0095, 0.85, 12, 1.06, 8),
        ("Hypothetical Sensitivity: future QT (p_th=0.55%, eta=0.90, R=0.06, delta=0.06, P=13) vs BB (p_th=0.70%, P=8)",
         0.0055, 0.90, 0.0600, 0.0600, 13, 0.0070, 0.85, 12, 1.06, 8),
    ]
    for desc, ptQ, eQ, RQ, dQ, PQ, ptB, eB, kB, cB, PB in crossover_cases:
        print(f"\n  {desc}")
        print(f"    {'p':>8s} | {'L(p)=dQ/dB':>10s} | {'n_err*(p)':>10s} | {'d_BB*_cyc':>9s} {'n_BB*_cyc':>10s} {'n_QT*_cyc':>10s} | {'eps_L*(cyc)':>12s}")
        for p in (0.002, 0.001, 0.0005, 0.0002, 0.0001):
            if p >= ptQ * 0.98:
                print(f"    {p:8.4f} | ABOVE ASSUMED QT THRESHOLD -> NO FINITE CROSSOVER")
                continue
            Lp = (eB * math.log(ptB / p)) / (eQ * math.log(ptQ / p))
            n_err = ((eB * cB) / (eQ * dQ) * math.log(ptB / p) / math.log(ptQ / p)) ** 2
            dB_s = cB * math.sqrt((kB / RQ) * (PQ / PB) * Lp)
            nB_s = (dB_s / cB) ** 2
            nQ_s = (Lp * dB_s) / dQ
            eps_s = (p / ptB) ** (0.5 * eB * dB_s)
            print(f"    {p:8.4f} | {Lp:10.2f} | {n_err:10.0f} | {dB_s:9.1f} {nB_s:10.0f} {nQ_s:10.0f} | {eps_s:12.2e}")

    elapsed = time.time() - t_total
    ru_self = resource.getrusage(resource.RUSAGE_SELF)
    ru_chld = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_tot = ru_self.ru_utime + ru_self.ru_stime + ru_chld.ru_utime + ru_chld.ru_stime
    print("\n" + "=" * 105)
    print(f"ALL PC-001733 REVISED VERIFICATIONS PASSED (EXIT 0) in {elapsed:.1f}s wall ({cpu_tot:.1f}s total CPU across {n_workers} workers)!")
    assert elapsed < 300.0, f"Exceeded 5-minute limit: {elapsed:.1f}s"


if __name__ == "__main__":
    main()
