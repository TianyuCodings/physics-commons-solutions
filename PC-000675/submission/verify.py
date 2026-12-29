#!/usr/bin/env python3
"""
Self-contained, 100% offline verification script for PC-000675:
  Specific-heat exponent discrepancy at the helium-4 lambda transition.

Requirements: Python 3 standard library + numpy + scipy only (no network calls).
Reads the deposited APS EPAPS flight table LPE_Cp_040803.TXT (E-PRBMDO-68-041341)
located in the same directory, verifies its exact SHA-1 digest, reproduces every
numerical claim in SOLUTION.md, and asserts all core quantitative findings.
"""
import base64
import hashlib
import io
import os
import time
import zlib
import numpy as np
from scipy.optimize import least_squares, minimize_scalar

T_START = time.perf_counter()

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "LPE_Cp_040803.TXT")
EXPECTED_SHA1 = "291cdb300dd08155a364b25d9b51dc1dd5fdece0"

TL = 2.1768  # K, reference lambda temperature of LPE_Cp_040803.TXT
# Exact published 3D O(2) theoretical benchmarks (matching Liu 2026 conventions):
# Chester et al., JHEP 06 (2020) 142 (1912.03324): nu = 0.67175(10) => alpha = -0.01525(30)
#   (from Delta_s = 1.51136(22), nu = 0.671754(99) => alpha = -0.01526(30))
ALPHA_CB = 2.0 - 3.0 * 0.67175          # -0.01525
ALPHA_CB_ERR = 3.0 * 0.00010            #  0.00030
# Hasenbusch, PRB 112, 184512 (2025) (2507.19265): y_t = 1/nu = 1.48872(5) => alpha = -0.015154(68)
ALPHA_MC = 2.0 - 3.0 / 1.48872          # -0.01515395776...
ALPHA_MC_ERR = 3.0 * 0.00005 / (1.48872 ** 2)


# ==============================================================================
# 1. PROVENANCE CHECK & DATA LOADING
# ==============================================================================
_EMBEDDED_EPAPS_ZLIB_B64 = """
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
"""

def _load_epaps_bytes():
    if os.path.isfile(DATA_PATH):
        with open(DATA_PATH, "rb") as fh:
            return fh.read(), "disk (LPE_Cp_040803.TXT)"
    return zlib.decompress(base64.b64decode(_EMBEDDED_EPAPS_ZLIB_B64)), "embedded zlib+base64"

_epaps_bytes, _epaps_src = _load_epaps_bytes()
sha1 = hashlib.sha1(_epaps_bytes).hexdigest()
assert sha1 == EXPECTED_SHA1, f"SHA-1 mismatch: {sha1} != {EXPECTED_SHA1}"

raw = np.loadtxt(io.BytesIO(_epaps_bytes), skiprows=1)
assert raw.shape == (1723, 3), f"Unexpected shape {raw.shape}"
dT_all, Cp_all, sig_all = raw.T
assert np.all(np.diff(dT_all) > 0), "dT column must be strictly increasing"

t_all = dT_all / TL
m_win = (np.abs(t_all) > 5e-10) & (np.abs(t_all) < 1e-2)
dT, Cp, sig, t = dT_all[m_win], Cp_all[m_win], sig_all[m_win], t_all[m_win]
N = len(t)
assert N == 1720 and int(np.sum(dT < 0)) == 1345 and int(np.sum(dT > 0)) == 375

print("=========================================================================")
print("1. DATA PROVENANCE & EXACT-COMPONENT DUAL-HRT PAIRING")
print("=========================================================================")
print(f"File: LPE_Cp_040803.TXT ({_epaps_src}) | SHA-1={sha1} [OK]")
print(f"Rows: total=1723, Lipa window 5e-10<|t|<1e-2: N={N} (T<Tl: 1345, T>Tl: 375)")


def pair_exact_components(dT_in, Cp_in, sig_in):
    """
    Deterministic, sensor-ID-free dual-HRT pulse pairing via exact maximum-cardinality,
    minimum-cost matching on small connected proximity components.
    Returns pairs ordered as (iq, ino) with sig[iq]/Cp[iq] <= sig[ino]/Cp[ino],
    plus the list of unpaired singleton indices.
    """
    n = len(dT_in)
    used = set()
    pairs_out = []
    for side in (-1, +1):
        idxs = np.where(np.sign(dT_in) == side)[0]
        cands = []
        for a in range(len(idxs)):
            i = idxs[a]
            absT = abs(dT_in[i]) * 1e9
            dt_lim = (0.8 if absT < 92 else
                      6.6 if absT < 250 else
                      10.0 if absT < 15000 else
                      15.0 if absT < 800000 else 250.0)
            sr_lim = 4.0 if absT > 1e6 else (1.5 if absT < 92 else 1.8)
            for b in range(a + 1, min(len(idxs), a + 16)):
                j = idxs[b]
                ddt = abs(dT_in[j] - dT_in[i]) * 1e9
                if ddt > dt_lim:
                    break
                sr = max(sig_in[i] / Cp_in[i], sig_in[j] / Cp_in[j]) / min(
                    sig_in[i] / Cp_in[i], sig_in[j] / Cp_in[j]
                )
                if sr > sr_lim:
                    continue
                dt_sc = (0.2 if absT < 92 else
                         3.5 if absT < 15000 else
                         5.0 if absT < 800000 else 40.0)
                z_cp = abs(Cp_in[i] - Cp_in[j]) / np.hypot(sig_in[i], sig_in[j])
                score = (ddt / dt_sc) ** 2 + 0.5 * (np.log(sr) / 0.25) ** 2 + (
                    1.5 * z_cp ** 2 if 92 <= absT < 15000 else 0.0
                )
                cands.append((score, i, j))
        cands.sort()
        adj, edge_w = {}, {}
        for sc, i, j in cands:
            adj.setdefault(i, []).append(j)
            adj.setdefault(j, []).append(i)
            edge_w[(min(i, j), max(i, j))] = sc
        vis = set()
        for u in list(adj.keys()):
            if u in vis:
                continue
            comp, stack = [], [u]
            vis.add(u)
            while stack:
                x = stack.pop()
                comp.append(x)
                for y in adj[x]:
                    if y not in vis:
                        vis.add(y)
                        stack.append(y)
            if len(comp) == 2:
                i, j = comp[0], comp[1]
                used.add(i); used.add(j)
                pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
            elif len(comp) <= 10:
                comp.sort()
                best_m = (0, 1e18, [])
                def bt(rem, cur_p, cur_w):
                    nonlocal best_m
                    if len(cur_p) > best_m[0] or (len(cur_p) == best_m[0] and cur_w < best_m[1]):
                        best_m = (len(cur_p), cur_w, list(cur_p))
                    if len(cur_p) + len(rem) // 2 < best_m[0] or not rem:
                        return
                    v0, rest = rem[0], rem[1:]
                    for k, v1 in enumerate(rest):
                        e = (min(v0, v1), max(v0, v1))
                        if e in edge_w:
                            bt(rest[:k] + rest[k + 1:], cur_p + [(v0, v1)], cur_w + edge_w[e])
                    bt(rest, cur_p, cur_w)
                bt(comp, [], 0.0)
                for i, j in best_m[2]:
                    used.add(i); used.add(j)
                    pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
            else:
                ec = [(edge_w[(min(i, j), max(i, j))], i, j) for i in comp for j in adj[i] if i < j]
                ec.sort()
                for _, i, j in ec:
                    if i in used or j in used:
                        continue
                    used.add(i); used.add(j)
                    pairs_out.append((i, j) if sig_in[i] / Cp_in[i] <= sig_in[j] / Cp_in[j] else (j, i))
    pairs_out.sort(key=lambda p: dT_in[p[0]])
    return pairs_out, [i for i in range(n) if i not in used]


pairs, singles = pair_exact_components(dT, Cp, sig)
iq_arr = np.array([p[0] for p in pairs], dtype=int)
ino_arr = np.array([p[1] for p in pairs], dtype=int)
assert len(pairs) == 793 and len(singles) == 134
assert 119 in singles and abs(dT[119] * 1e6 - (-11.53901)) < 1e-4

print(f"Paired pulses: {len(pairs)} ({2*len(pairs)}/{N} = {200*len(pairs)/N:.1f}%), singletons: {len(singles)}")
print(f"Singleton marking -13 uK 2nd-HRT nulling: row 119 at dT = {dT[119]*1e6:.5f} uK")


# ==============================================================================
# 2. SEGMENT-3 TEMPERATURE-COLUMN PROOF (50.6 SIGMA) & 4 RECONSTRUCTED SWEEPS
# ==============================================================================
print("\n=========================================================================")
print("2. TEMPERATURE-COLUMN CALIBRATION PROOF & 4 RECONSTRUCTED SWEEPS (A-D)")
print("=========================================================================")
seg3   = [(121,120),(123,122),(125,124),(127,126),(129,128),(131,130)]
trackA = [(137,136),(141,140),(147,146),(153,152),(161,160),(175,173),(185,184)]
trackB = [(132,133),(134,135),(138,139),(145,144),(151,150),(159,158),(169,168),(181,180),(191,190)]
trackC = [(143,142),(149,148),(155,154),(174,172),(187,186)]
trackD = [(157,156),(163,162),(165,164),(167,166),(171,170),(177,176),(179,178),(183,182),(189,188),(193,192)]

# Verify EVERY pair in Seg 3 + Tracks A-D is produced by our automated pair_exact_components!
pair_set = set(pairs)
for pl in (seg3, trackA, trackB, trackC, trackD):
    for p in pl:
        assert p in pair_set, f"Track pair {p} missing from automated pairing!"

# Verify strictly disjoint sig_n/sig_q noise ratios between Track C and Tracks A & B!
srA = [(sig[ino]/Cp[ino])/(sig[iq]/Cp[iq]) for iq, ino in trackA]
srB = [(sig[ino]/Cp[ino])/(sig[iq]/Cp[iq]) for iq, ino in trackB]
srC = [(sig[ino]/Cp[ino])/(sig[iq]/Cp[iq]) for iq, ino in trackC]
assert max(srA + srB) < min(srC), "Track C noise ratio must be strictly disjoint from A & B!"
print(f"Noise-ratio separation (sig_n/sig_q): Track A [{min(srA):.3f},{max(srA):.3f}], "
      f"Track B [{min(srB):.3f},{max(srB):.3f}], Track C [{min(srC):.3f},{max(srC):.3f}] (100% disjoint!)")

# Joint linear-in-T vs pulse-index-drift k test on Tracks B + C + D (N=24)
rows_T, rows_k, rows_Tk, y_bcd = [], [], [], []
for gi, pl in enumerate([trackB, trackC, trackD]):
    for k, (iq, ino) in enumerate(pl):
        Tu = dT[iq] * 1e6
        tnq = (dT[ino] - dT[iq]) * 1e9
        rT = [0.0, 0.0, 0.0, Tu]; rT[gi] = 1.0
        rk = [0.0]*6; rk[gi] = 1.0; rk[3 + gi] = float(k)
        rTk = [0.0, 0.0, 0.0, Tu, float(k)]; rTk[gi] = 1.0
        rows_T.append(rT); rows_k.append(rk); rows_Tk.append(rTk); y_bcd.append(tnq)
XT, Xk, XTk, y_bcd = map(np.array, (rows_T, rows_k, rows_Tk, y_bcd))
beta_T = np.linalg.lstsq(XT, y_bcd, rcond=None)[0]
rss_T = float(np.sum((y_bcd - XT @ beta_T) ** 2))
s2_T = rss_T / (len(y_bcd) - XT.shape[1])
se_slope_bcd = np.sqrt(s2_T * np.linalg.inv(XT.T @ XT)[3, 3])
slope_bcd_pct = beta_T[3] * 0.1
se_bcd_pct = se_slope_bcd * 0.1
t_bcd = slope_bcd_pct / se_bcd_pct
rms_bcd = np.sqrt(rss_T / len(y_bcd))

beta_k = np.linalg.lstsq(Xk, y_bcd, rcond=None)[0]
rss_k = float(np.sum((y_bcd - Xk @ beta_k) ** 2))
dBIC_T_vs_k = len(y_bcd) * np.log(rss_T / rss_k) - 2.0 * np.log(len(y_bcd))
beta_Tk = np.linalg.lstsq(XTk, y_bcd, rcond=None)[0]
rss_Tk = float(np.sum((y_bcd - XTk @ beta_Tk) ** 2))
F_k_given_T = ((rss_T - rss_Tk) / 1.0) / (rss_Tk / (len(y_bcd) - 5))

assert abs(slope_bcd_pct - (-0.09051)) < 0.0002
assert t_bcd < -50.0 and dBIC_T_vs_k < -80.0
print(f"Joint B+C+D (N=24): d(Tn-Tq)/dT = {slope_bcd_pct:+.5f}% +/- {se_bcd_pct:.5f}% "
      f"(t = {t_bcd:.1f} sigma, rms = {rms_bcd*1e3:.1f} pK)")
print(f"Time-drift rejection (B+C+D): rss_T={rss_T:.5f} vs rss_k={rss_k:.5f} nK^2, "
      f"dBIC(T vs k) = {dBIC_T_vs_k:.1f}, F(k|T) = {F_k_given_T:.2f}")

# Per-track joint (T + pulse-index k) reconciliation (including Track A!)
print("Per-track joint (T + pulse-index k) decomposition:")
for name, pl in [("Track A (7) ", trackA), ("Track B (9) ", trackB),
                 ("Track C (5) ", trackC), ("Track D (10)", trackD)]:
    Tq = np.array([dT[iq] * 1e6 for iq, _ in pl])
    Tnq = np.array([(dT[ino] - dT[iq]) * 1e9 for iq, ino in pl])
    dcp = np.array([(Cp[ino] - Cp[iq]) / Cp[iq] * 100 for iq, ino in pl])
    sd = np.array([np.hypot(sig[iq] / Cp[iq], sig[ino] / Cp[ino]) * 100 for iq, ino in pl])
    w = 1.0 / sd ** 2
    wm, wse = float(np.sum(w * dcp) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))
    k_arr = np.arange(len(pl), dtype=float)
    X = np.column_stack([np.ones_like(Tq), Tq, k_arr])
    b = np.linalg.lstsq(X, Tnq, rcond=None)[0]
    res = Tnq - X @ b
    se = np.sqrt((float(res @ res) / (len(pl) - 3)) * np.diag(np.linalg.inv(X.T @ X)))
    ratios = Tq[:-1] / Tq[1:]
    print(f"  {name}: slope_T={b[1]*0.1:+.4f}+/-{se[1]*0.1:.4f}%, drift_k={b[2]:+.4f}+/-{se[2]:.4f} nK/pulse "
          f"(rms={np.sqrt(np.mean(res**2))*1e3:4.1f} pK) | step_rat={np.mean(ratios):.2f} | wt dCp/Cp={wm:+.4f}+/-{wse:.4f}%")

# Segment-3 T-column-only quadratic calibration fit (with & without Track C!)
def fit_tcol_quad(track_list):
    rows, y = [], []
    for gi, pl in enumerate(track_list):
        for iq, ino in pl:
            Tu = dT[iq] * 1e6
            tnq = (dT[ino] - dT[iq]) * 1e9
            r = [0.0] * len(track_list) + [Tu, 0.5 * Tu ** 2]
            r[gi] = 1.0
            rows.append(r); y.append(tnq)
    X, y = np.array(rows), np.array(y)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ beta
    s2 = float(res @ res) / (len(y) - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return (-beta[-2] * 1e-3, -beta[-1] * 1e-3,
            np.sqrt(cov[-2, -2]) * 1e-3, np.sqrt(cov[-1, -1]) * 1e-3,
            float(np.sqrt(np.mean(res ** 2))))

d0_all, d1_all, se0_all, se1_all, rms_q = fit_tcol_quad([seg3, trackB, trackC, trackD])
d0_noC, d1_noC, se0_noC, se1_noC, _ = fit_tcol_quad([seg3, trackB, trackD])
assert abs(d0_all - d0_noC) < 2e-6 and abs(d1_all - d1_noC) < 2e-7
print(f"Seg-3 T-column quadratic (Seg3+B+C+D, 30 pairs): delta(T) = "
      f"({d0_all*100:+.5f}+/-{se0_all*100:.5f})% + ({d1_all*100:+.5f}+/-{se1_all*100:.5f})%/uK * T (rms={rms_q:.4f} nK)")
print(f"Seg-3 T-column quadratic (Seg3+B+D,   25 pairs): delta(T) = "
      f"({d0_noC*100:+.5f}+/-{se0_noC*100:.5f})% + ({d1_noC*100:+.5f}+/-{se1_noC*100:.5f})%/uK * T [excl Track C]")


# ==============================================================================
# 3. NONPARAMETRIC TRACK-C INTER-RUN DISCREPANCY (ZERO CRITICAL-EXPONENT MODEL!)
# ==============================================================================
print("\n=========================================================================")
print("3. NONPARAMETRIC TRACK C vs TRACKS A+B TEST (ZERO CRITICAL-EXPONENT MODEL)")
print("=========================================================================")
iqA = np.array([p[0] for p in trackA]); inA = np.array([p[1] for p in trackA])
iqB = np.array([p[0] for p in trackB]); inB = np.array([p[1] for p in trackB])
iqC = np.array([p[0] for p in trackC]); inC = np.array([p[1] for p in trackC])
iqD = np.array([p[0] for p in trackD]); inD = np.array([p[1] for p in trackD])
iqAB = np.concatenate([iqA, iqB]); inAB = np.concatenate([inA, inB])

pAB_q = np.polyfit(np.log(np.abs(dT[iqAB]) * 1e6), Cp[iqAB], 2, w=1.0 / sig[iqAB])
pAB_n = np.polyfit(np.log(np.abs(dT[inAB]) * 1e6), Cp[inAB], 2, w=1.0 / sig[inAB])
c2_AB_q = float(np.sum(((Cp[iqAB] - np.polyval(pAB_q, np.log(np.abs(dT[iqAB]) * 1e6))) / sig[iqAB]) ** 2))
c2_AB_n = float(np.sum(((Cp[inAB] - np.polyval(pAB_n, np.log(np.abs(dT[inAB]) * 1e6))) / sig[inAB]) ** 2))

fC_q = np.polyval(pAB_q, np.log(np.abs(dT[iqC]) * 1e6))
fC_n = np.polyval(pAB_n, np.log(np.abs(dT[inC]) * 1e6))
rCq = (Cp[iqC] - fC_q) / fC_q * 100; wCq = 1.0 / (sig[iqC] / Cp[iqC] * 100) ** 2
rCn = (Cp[inC] - fC_n) / fC_n * 100; wCn = 1.0 / (sig[inC] / Cp[inC] * 100) ** 2
mCq, sCq = float(np.sum(wCq * rCq) / np.sum(wCq)), float(1.0 / np.sqrt(np.sum(wCq)))
mCn, sCn = float(np.sum(wCn * rCn) / np.sum(wCn)), float(1.0 / np.sqrt(np.sum(wCn)))

def tc_pair_chi2(dT_off_nK=0.0, scale_off=0.0, r=0.695):
    fq = np.polyval(pAB_q, np.log(np.abs(dT[iqC] - dT_off_nK * 1e-9) * 1e6)) * (1.0 + scale_off)
    fn = np.polyval(pAB_n, np.log(np.abs(dT[inC] - dT_off_nK * 1e-9) * 1e6)) * (1.0 + scale_off)
    zq = (Cp[iqC] - fq) / sig[iqC]
    zn = (Cp[inC] - fn) / sig[inC]
    return float(np.sum((zq ** 2 + zn ** 2 - 2.0 * r * zq * zn) / (1.0 - r ** 2)))

c2_0_r0 = tc_pair_chi2(0.0, 0.0, r=0.0)
c2_0_rc = tc_pair_chi2(0.0, 0.0, r=0.695)
opt_dt0 = minimize_scalar(lambda d: tc_pair_chi2(d, 0.0, r=0.0), bounds=(-40, 20), method="bounded")
opt_dtc = minimize_scalar(lambda d: tc_pair_chi2(d, 0.0, r=0.695), bounds=(-40, 20), method="bounded")
opt_scc = minimize_scalar(lambda s: tc_pair_chi2(0.0, s, r=0.695), bounds=(-0.01, 0.01), method="bounded")
Z_tc_r0 = np.sqrt(c2_0_r0 - opt_dt0.fun)
Z_tc_rc = np.sqrt(c2_0_rc - opt_dtc.fun)
assert Z_tc_r0 > 5.9 and Z_tc_rc > 4.5

print(f"Track A+B internal fit (16 pts, 13 dof): HRT-q chi2={c2_AB_q:.2f}, HRT-n chi2={c2_AB_n:.2f}")
print(f"Track C vs A+B: HRT-q = {mCq:+.4f}+/-{sCq:.4f}% ({mCq/sCq:+.2f}s), HRT-n = {mCn:+.4f}+/-{sCn:.4f}% ({mCn/sCn:+.2f}s)")
print(f"Track C pair chi2 (r=0.000): null={c2_0_r0:.2f} -> dT_C={opt_dt0.x:+.2f} nK: chi2={opt_dt0.fun:.2f} (Z={Z_tc_r0:.2f}s)")
print(f"Track C pair chi2 (r=0.695): null={c2_0_rc:.2f} -> dT_C={opt_dtc.x:+.2f} nK: chi2={opt_dtc.fun:.2f} (Z={Z_tc_rc:.2f}s)")
print(f"Track C pair chi2 (r=0.695): null={c2_0_rc:.2f} -> scale={opt_scc.x*100:+.4f}%: chi2={opt_scc.fun:.2f} (Z={np.sqrt(c2_0_rc-opt_scc.fun):.2f}s)")


# ==============================================================================
# 4. GLOBAL DUAL-BRANCH VARIABLE-PROJECTION + COMPLEX-STEP SOLVER (M0 & M1)
# ==============================================================================
dTl_lo = float(t[t < 0].max() * TL * 1e9 + 0.02)
dTl_hi = float(t[t > 0].min() * TL * 1e9 - 0.02)

def whiten(M, sig_u, p_iq, p_ino, rv):
    is1d = (M.ndim == 1)
    A = M[:, None] if is1d else M.copy()
    W = A / sig_u[:, None]
    if len(p_iq) > 0 and np.any(rv != 0):
        inv_s = 1.0 / np.sqrt(1.0 - rv ** 2)
        W[p_ino] = (W[p_ino] - rv[:, None] * W[p_iq]) * inv_s[:, None]
    return W[:, 0] if is1d else W

def fit_m0(t_u, Cp_u, sig_u, alpha_fixed=None, Delta=0.529):
    """Exact reproduction of Lipa (2003) Eq. (9) / Liu (2026) M0."""
    names = ([] if alpha_fixed is not None else ["alpha"]) + ["Pm", "Pp", "B", "am", "bm"]
    def res(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        lo = np.real(t_u) < 0
        x = np.where(lo, -t_u, t_u)
        xa = x ** (-a)
        Wm = 1.0 + q["am"] * x ** Delta + q["bm"] * x ** (2.0 * Delta)
        pred = np.where(lo, q["Pm"] * xa * Wm, q["Pp"] * xa) + q["B"]
        return (pred - Cp_u) / sig_u
    def jac(p):
        h = 1e-30
        out = np.empty((len(t_u), len(p)))
        for k in range(len(p)):
            pc = p.astype(complex); pc[k] += 1j * h
            out[:, k] = np.imag(res(pc)) / h
        return out
    a0 = -0.0127 if alpha_fixed is None else alpha_fixed
    P0 = 5.65 / a0
    init = dict(alpha=a0, Pm=P0, Pp=P0 * 1.053, B=-P0 + 15.0, am=-0.016, bm=0.33)
    p0 = np.array([init[n] for n in names])
    r = least_squares(res, p0, jac=jac, method="lm", x_scale="jac", xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=30000)
    J = r.jac; nrm = np.linalg.norm(J, axis=0); Jn = J / nrm
    cov = np.linalg.inv(Jn.T @ Jn) / np.outer(nrm, nrm)
    err = dict(zip(names, np.sqrt(np.clip(np.diag(cov), 0, None))))
    return dict(p=dict(zip(names, r.x)), err=err, chi2=float(np.sum(r.fun ** 2)), dof=len(t_u) - len(names))

def fit_m1_dual(t_u, Cp_u, sig_u, p_iq, p_ino, rv, alpha_fixed=None, birge=1.0,
                priors="liu_nat", sL=None, sA2=None, Delta=0.530,
                track_idx_list=None, trackC_scale_idx=None, add_omega2=False,
                tol=1e-13, warm_starts=None):
    """
    Bulletproof dual-branch (e<0 AND e>0) global variable-projection + complex-step TRF solver
    for RG-complete M1 (exact Liu 2026 form + GLS pair correlation + optional track nuisances).
    """
    nu = len(t_u)
    has_r = (len(p_iq) > 0) and np.any(rv != 0)
    inv_s = (1.0 / np.sqrt(1.0 - rv ** 2)) if has_r else None
    sb = sig_u * np.sqrt(birge)
    yw = whiten(Cp_u, sb, p_iq, p_ino, rv)

    tmasks, tnames = [], []
    if track_idx_list is not None:
        for k, idx_arr in enumerate(track_idx_list):
            m = np.zeros(nu); m[idx_arr] = 1.0
            tmasks.append(m); tnames.append(f"dT_tr{k}")
    has_sc = (trackC_scale_idx is not None)
    sc_mask = np.zeros(nu)
    if has_sc:
        sc_mask[trackC_scale_idx] = 1.0

    def vp_seed(al, ev, dv):
        tt = t_u - dv * 1e-9 / TL
        lo = tt < 0; x = np.abs(tt); xa = x ** (-al); z = np.zeros_like(t_u)
        g = xa * (1.0 + ev * tt)
        A = np.column_stack([
            np.where(lo, g, z), np.where(lo, g * x ** Delta, z), np.where(lo, g * x ** (2 * Delta), z),
            np.where(lo, z, g), np.where(lo, z, g * x ** Delta), np.where(lo, z, g * x ** (2 * Delta)),
            np.ones_like(t_u), tt
        ])
        Aw = whiten(A, sb, p_iq, p_ino, rv)
        rows_p, y_p = [], []
        P_est = 5.65 / al; B_est = -P_est + 15.0
        if priors == "liu_nat":
            for ci, sc in [(1, 3 * abs(P_est)), (2, 3 * abs(P_est)), (4, 3 * abs(P_est)),
                           (5, 3 * abs(P_est)), (7, abs(B_est))]:
                rr = np.zeros(8); rr[ci] = 1.0 / sc; rows_p.append(rr); y_p.append(0.0)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 100.0
            for ci, sc in [(1, 60.0), (2, sc2), (4, 60.0), (5, sc2), (7, abs(B_est))]:
                rr = np.zeros(8); rr[ci] = 1.0 / sc; rows_p.append(rr); y_p.append(0.0)
        if sL is not None:
            rr = np.zeros(8); rr[0] = ev / sL; rr[7] = 1.0 / sL; rows_p.append(rr); y_p.append(0.0)
        Ap, yp = (np.vstack([Aw] + rows_p), np.concatenate([yw, y_p])) if rows_p else (Aw, yw)
        nrm = np.linalg.norm(Ap, axis=0); nrm[nrm == 0] = 1.0
        c = np.linalg.lstsq(Ap / nrm, yp, rcond=None)[0] / nrm
        r = Ap @ c - yp
        c2 = float(r @ r) + (dv / 1.0) ** 2 + ((ev / 3.0) ** 2 if priors in ("liu_nat", "pole_free") else 0.0)
        return c2, c

    names = (([] if alpha_fixed is not None else ["alpha"])
             + ["Pm", "Pp", "B", "am", "bm", "ap", "bp", "e", "E", "dTl"]
             + tnames + (["epsC"] if has_sc else []) + (["cm2"] if add_omega2 else []))

    def res_exact(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        tt = t_u - q["dTl"] * 1e-9 / TL
        for k, tn in enumerate(tnames):
            tt = tt - q[tn] * 1e-9 / TL * tmasks[k]
        lo = np.real(tt) < 0; x = np.where(lo, -tt, tt); xa = x ** (-a)
        Wm = 1.0 + q["am"] * x ** Delta + q["bm"] * x ** (2 * Delta) + (q["cm2"] * x ** 1.35 if add_omega2 else 0.0)
        Wp = 1.0 + q["ap"] * x ** Delta + q["bp"] * x ** (2 * Delta)
        pred = np.where(lo, q["Pm"] * xa * Wm * (1.0 + q["e"] * tt),
                            q["Pp"] * xa * Wp * (1.0 + q["e"] * tt)) + q["B"] + q["E"] * tt
        if has_sc:
            pred = pred * (1.0 + q["epsC"] * sc_mask)
        w = (pred - Cp_u) / sb
        if has_r:
            w = w.copy()
            w[p_ino] = (w[p_ino] - rv * w[p_iq]) * inv_s
        pr = [q["dTl"] / 1.0]
        if priors == "liu_nat":
            pr += [q["am"] / 3.0, q["bm"] / 3.0, q["ap"] / 3.0, q["bp"] / 3.0, q["e"] / 3.0, q["E"] / q["B"]]
            if add_omega2:
                pr.append(q["cm2"] / 3.0)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 100.0
            pr += [(q["am"] * q["Pm"]) / 60.0, (q["bm"] * q["Pm"]) / sc2,
                   (q["ap"] * q["Pp"]) / 60.0, (q["bp"] * q["Pp"]) / sc2, q["e"] / 3.0, q["E"] / q["B"]]
            if add_omega2:
                pr.append((q["cm2"] * q["Pm"]) / sc2)
        if sL is not None:
            pr.append((q["E"] + q["e"] * q["Pm"]) / sL)
        return np.concatenate([w, np.array(pr)])

    def jac_cs(p):
        h = 1e-30
        out = np.empty((len(res_exact(p)), len(p)))
        for k in range(len(p)):
            pc = p.astype(complex); pc[k] += 1j * h
            out[:, k] = np.imag(res_exact(pc)) / h
        return out

    idx_map = {nm: k for k, nm in enumerate(names)}
    n_p = len(names)
    def jac_analytic(p):
        q = dict(zip(names, p))
        a = alpha_fixed if alpha_fixed is not None else q["alpha"]
        tt = t_u - q["dTl"] * 1e-9 / TL
        for k, tn in enumerate(tnames):
            tt = tt - q[tn] * 1e-9 / TL * tmasks[k]
        lo = tt < 0
        sgn = np.where(lo, -1.0, 1.0)
        x = np.where(lo, -tt, tt)
        xa = x ** (-a)
        xD = x ** Delta
        x2D = xD * xD
        xD2 = (x ** 1.35) if add_omega2 else None
        Wm = 1.0 + q["am"] * xD + q["bm"] * x2D + (q["cm2"] * xD2 if add_omega2 else 0.0)
        Wp = 1.0 + q["ap"] * xD + q["bp"] * x2D
        Pside = np.where(lo, q["Pm"], q["Pp"])
        Wside = np.where(lo, Wm, Wp)
        g = 1.0 + q["e"] * tt
        S = Pside * xa * Wside * g
        f0 = S + q["B"] + q["E"] * tt
        Msc = (1.0 + q["epsC"] * sc_mask) if has_sc else 1.0

        dWm_dx = (Delta * q["am"] * xD + 2.0 * Delta * q["bm"] * x2D + (1.35 * q["cm2"] * xD2 if add_omega2 else 0.0)) / x
        dWp_dx = (Delta * q["ap"] * xD + 2.0 * Delta * q["bp"] * x2D) / x
        dW_dx = np.where(lo, dWm_dx, dWp_dx)
        df0_dtt = sgn * Pside * xa * g * (-a * Wside / x + dW_dx) + q["e"] * Pside * xa * Wside + q["E"]
        dt_fac = -1e-9 / TL

        Jd = np.zeros((nu, n_p))
        if alpha_fixed is None:
            Jd[:, idx_map["alpha"]] = -S * np.log(x)
        Jd[:, idx_map["Pm"]] = np.where(lo, xa * Wm * g, 0.0)
        Jd[:, idx_map["Pp"]] = np.where(lo, 0.0, xa * Wp * g)
        Jd[:, idx_map["B"]] = 1.0
        Jd[:, idx_map["am"]] = np.where(lo, q["Pm"] * xa * xD * g, 0.0)
        Jd[:, idx_map["bm"]] = np.where(lo, q["Pm"] * xa * x2D * g, 0.0)
        Jd[:, idx_map["ap"]] = np.where(lo, 0.0, q["Pp"] * xa * xD * g)
        Jd[:, idx_map["bp"]] = np.where(lo, 0.0, q["Pp"] * xa * x2D * g)
        Jd[:, idx_map["e"]] = Pside * xa * Wside * tt
        Jd[:, idx_map["E"]] = tt
        Jd[:, idx_map["dTl"]] = df0_dtt * dt_fac
        for k, tn in enumerate(tnames):
            Jd[:, idx_map[tn]] = df0_dtt * dt_fac * tmasks[k]
        if add_omega2:
            Jd[:, idx_map["cm2"]] = np.where(lo, q["Pm"] * xa * xD2 * g, 0.0)
        if has_sc:
            Jd *= Msc[:, None]
            Jd[:, idx_map["epsC"]] = f0 * sc_mask

        Jw = Jd / sb[:, None]
        if has_r:
            Jw[p_ino] = (Jw[p_ino] - rv[:, None] * Jw[p_iq]) * inv_s[:, None]

        # Prior rows
        pr_rows = []
        r0 = np.zeros(n_p); r0[idx_map["dTl"]] = 1.0; pr_rows.append(r0)
        if priors == "liu_nat":
            for nm in ("am", "bm", "ap", "bp", "e"):
                rr = np.zeros(n_p); rr[idx_map[nm]] = 1.0 / 3.0; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / q["B"]; rr[idx_map["B"]] = -q["E"] / (q["B"] ** 2); pr_rows.append(rr)
            if add_omega2:
                rr = np.zeros(n_p); rr[idx_map["cm2"]] = 1.0 / 3.0; pr_rows.append(rr)
        elif priors == "pole_free":
            sc2 = sA2 if sA2 is not None else 100.0
            for c_nm, p_nm, sc in (("am", "Pm", 60.0), ("bm", "Pm", sc2), ("ap", "Pp", 60.0), ("bp", "Pp", sc2)):
                rr = np.zeros(n_p); rr[idx_map[c_nm]] = q[p_nm] / sc; rr[idx_map[p_nm]] = q[c_nm] / sc; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["e"]] = 1.0 / 3.0; pr_rows.append(rr)
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / q["B"]; rr[idx_map["B"]] = -q["E"] / (q["B"] ** 2); pr_rows.append(rr)
            if add_omega2:
                rr = np.zeros(n_p); rr[idx_map["cm2"]] = q["Pm"] / sc2; rr[idx_map["Pm"]] = q["cm2"] / sc2; pr_rows.append(rr)
        if sL is not None:
            rr = np.zeros(n_p); rr[idx_map["E"]] = 1.0 / sL; rr[idx_map["e"]] = q["Pm"] / sL; rr[idx_map["Pm"]] = q["e"] / sL; pr_rows.append(rr)
        return np.vstack([Jw, np.array(pr_rows)])

    lb = np.full(len(names), -np.inf); ub = np.full(len(names), np.inf)
    kd = names.index("dTl"); lb[kd], ub[kd] = dTl_lo, dTl_hi
    if "alpha" in names:
        ka = names.index("alpha"); lb[ka], ub[ka] = -0.030, -0.002
    for tn in tnames:
        k = names.index(tn); lb[k], ub[k] = -60.0, 60.0

    a_starts = [alpha_fixed] if alpha_fixed is not None else [-0.0150, -0.0135, -0.0118]
    starts = []
    e_branches = ([-15.0, -3.0, -0.5], [1.5, 3.5, 8.0]) if priors == "none" else ([-2.5, -0.7], [1.5, 3.0])
    for branch_es in e_branches:
        best_b = None
        for av in a_starts:
            for ev in branch_es:
                c2, lin = vp_seed(av, ev, -0.2)
                if best_b is None or c2 < best_b[0]:
                    best_b = (c2, av, ev, -0.2, lin)
        starts.append(best_b)
        if alpha_fixed is None:
            av2 = -0.0148 if branch_es[0] < 0 else -0.0122
            ev2 = -0.8 if branch_es[0] < 0 else 2.5
            c2, lin = vp_seed(av2, ev2, -0.2)
            starts.append((c2, av2, ev2, -0.2, lin))
        elif priors == "none":
            for ev2 in (-15.0, 2.5):
                c2, lin = vp_seed(alpha_fixed, ev2, -0.2)
                starts.append((c2, alpha_fixed, ev2, -0.2, lin))

    p0_list = []
    if warm_starts is not None:
        for sd_w in warm_starts:
            p0_list.append(np.clip(np.array([sd_w[n] for n in names]), lb + 1e-9, ub - 1e-9))
    else:
        for _, av, ev, dv, lin in starts:
            Pm, Qam, Qbm, Pp, Qap, Qbp, Bv, Ev = lin
            sd = dict(alpha=av, Pm=Pm, Pp=Pp, B=Bv, am=Qam / Pm, bm=Qbm / Pm,
                      ap=Qap / Pp, bp=Qbp / Pp, e=ev, E=Ev, dTl=dv, epsC=0.0015, cm2=0.0)
            for tn in tnames:
                sd[tn] = 0.0
            if len(tnames) == 1:
                sd[tnames[0]] = -14.0
            p0_list.append(np.clip(np.array([sd[n] for n in names]), lb + 1e-9, ub - 1e-9))

    if not getattr(fit_m1_dual, "_jac_checked", False) and len(p0_list) > 0:
        assert np.allclose(jac_analytic(p0_list[0]), jac_cs(p0_list[0]), rtol=1e-10, atol=1e-10), "Analytic Jacobian mismatch!"
        fit_m1_dual._jac_checked = True

    best = None; branch_sols = {}
    for p0 in p0_list:
        r = least_squares(res_exact, p0, jac=jac_analytic, bounds=(lb, ub), x_scale="jac",
                          xtol=tol, ftol=tol, gtol=tol, max_nfev=15000)
        if best is None or r.cost < best.cost:
            best = r
        br = "neg" if r.x[names.index("e")] < 0.5 else "pos"
        if br not in branch_sols or r.cost < branch_sols[br].cost:
            branch_sols[br] = r

    def pack(r):
        q = dict(zip(names, r.x))
        J = r.jac; nrm = np.linalg.norm(J, axis=0); nrm[nrm == 0] = 1.0
        Jn = J / nrm
        cov = np.linalg.inv(Jn.T @ Jn) / np.outer(nrm, nrm)
        err = dict(zip(names, np.sqrt(np.clip(np.diag(cov), 0, None))))
        sign, logdet = np.linalg.slogdet(J.T @ J)
        return dict(p=q, err=err, chi2_tot=float(np.sum(r.fun ** 2)), chi2_dat=float(np.sum(r.fun[:nu] ** 2)),
                    dof=nu - len(names), logdet=float(logdet) if sign > 0 else np.nan, wres=r.fun[:nu])

    out = pack(best)
    out["branches"] = {k: pack(v) for k, v in branch_sols.items()}
    return out


# ==============================================================================
# 5. ZERO-PARAMETER Cp VALIDATION & EMPIRICAL CORRELATED NOISE r_MLE(t)
# ==============================================================================
print("\n=========================================================================")
print("4. ZERO-PARAMETER Cp VALIDATION & SCALE-DEPENDENT CORRELATION r_MLE(t)")
print("=========================================================================")
is_q = np.zeros(N, dtype=bool); is_n = np.zeros(N, dtype=bool)
for iq, ino in pairs:
    if -13e-6 < dT[iq] <= -92e-9:
        is_q[iq] = True; is_n[ino] = True

def apply_tcal(Cp_in, lam=1.0, d0=d0_all, d1=d1_all):
    out = Cp_in.copy()
    for i in range(N):
        TuK = dT[i] * 1e6
        if -13.0 < TuK <= -0.092:
            delta = d0 + d1 * TuK
            if is_n[i]:
                out[i] /= (1.0 + lam * delta)
            elif is_q[i]:
                out[i] /= (1.0 - (1.0 - lam) * delta)
    return out

r_zero = np.zeros(len(pairs))
Cp_q1 = apply_tcal(Cp, 1.0)
Cp_q05 = apply_tcal(Cp, 0.5)
Cp_q0 = apply_tcal(Cp, 0.0)

f_ref_raw = fit_m1_dual(t, Cp, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")
f_ref_cln = fit_m1_dual(t, Cp_q1, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat")

rbands = [(0, 10), (10, 40), (40, 218), (218, 2177), (2177, 13000), (13000, 709000), (709000, 1e9)]
r_raw_map, r_cln_map = [], []
vv_ratios = {}
for lo, hi in rbands:
    sel = [k for k, (iq, _) in enumerate(pairs) if lo <= abs(dT[iq]) * 1e9 < hi]
    def calc_r(z):
        zq, zn = z[iq_arr[sel]], z[ino_arr[sel]]
        vu = float(np.mean(0.5 * (zq + zn) ** 2))
        vv = float(np.mean(0.5 * (zq - zn) ** 2))
        rmle = float(np.clip((vu - vv) / (vu + vv), 0.0, 0.95))
        return vu, vv, rmle
    vu0, vv0, r0 = calc_r(f_ref_raw["wres"])
    vu1, vv1, r1 = calc_r(f_ref_cln["wres"])
    r_raw_map.append((lo, hi, r0)); r_cln_map.append((lo, hi, r1))
    vv_ratios[(lo, hi)] = vv0 / vv1
    print(f"  [{lo:7.0f}, {hi:9.0f}) nK (Np={len(sel):3d}): RAW vu={vu0:.3f} vv={vv0:.3f} r={r0:.3f} | "
          f"T-QUAD vu={vu1:.3f} vv={vv1:.3f} r={r1:.3f} (Var(v) drop={vv0/vv1:.2f}x)")

assert vv_ratios[(218, 2177)] > 3.5 and vv_ratios[(2177, 13000)] > 2.2
# Verify monotonic rise of r_MLE(t) across 6 decades from <10 nK to 709 uK!
r_seq = [x[2] for x in r_cln_map[:6]]
assert all(r_seq[k] < r_seq[k + 1] for k in range(5)), f"r_clean not monotonic: {r_seq}"

def make_r(rmap):
    rv = np.zeros(len(pairs))
    for k, (iq, _) in enumerate(pairs):
        aT = abs(dT[iq]) * 1e9
        for lo, hi, val in rmap:
            if lo <= aT < hi:
                rv[k] = val; break
    return rv

r_raw = make_r(r_raw_map)
r_clean = make_r(r_cln_map)

def make_blue(Cp_u, rv):
    tb, cb, sb = [], [], []
    for k, (iq, ino) in enumerate(pairs):
        r = rv[k]; sq, sn = sig[iq], sig[ino]
        det = (1.0 - r ** 2) * sq ** 2 * sn ** 2
        w0 = (sn ** 2 - r * sq * sn) / det; w1 = (sq ** 2 - r * sq * sn) / det; ws = w0 + w1
        tb.append((w0 * t[iq] + w1 * t[ino]) / ws)
        cb.append((w0 * Cp_u[iq] + w1 * Cp_u[ino]) / ws)
        sb.append(1.0 / np.sqrt(ws))
    for i in singles:
        tb.append(t[i]); cb.append(Cp_u[i]); sb.append(sig[i])
    return np.array(tb), np.array(cb), np.array(sb)


# ==============================================================================
# 6. BENCHMARK REPRODUCTION & FULL STEP-BY-STEP DECOMPOSITION MATRIX
# ==============================================================================
print("\n=========================================================================")
print("5. BENCHMARK REPRODUCTION (LIPA 2003 & LIU 2026) + FULL S1/S2/S3 MATRIX")
print("=========================================================================")
m0_f = fit_m0(t, Cp, sig, None)
m0_cb = fit_m0(t, Cp, sig, ALPHA_CB)
m0_mc = fit_m0(t, Cp, sig, ALPHA_MC)
b_m0 = m0_f["chi2"] / m0_f["dof"]
z_m0_cb = np.sqrt((m0_cb["chi2"] - m0_f["chi2"]) / b_m0)
z_m0_mc = np.sqrt((m0_mc["chi2"] - m0_f["chi2"]) / b_m0)
assert abs(m0_f["p"]["alpha"] - (-0.01263)) < 0.0001 and abs(z_m0_cb - 11.0) < 0.2
print(f"  Lipa M0 baseline (r=0)                       | b={b_m0:.3f} | "
      f"a={m0_f['p']['alpha']:+.5f}({m0_f['err']['alpha']*np.sqrt(b_m0)*1e5:02.0f}) | "
      f"Z_CB={z_m0_cb:5.2f} Z_MC={z_m0_mc:5.2f}")

# Check Track C share of raw M1 dchi2(CB - free)
f_raw_cb_b1 = fit_m1_dual(t, Cp, sig, iq_arr, ino_arr, r_zero, alpha_fixed=ALPHA_CB, birge=1.0, priors="liu_nat")
dc2_raw_all = float(np.sum(f_raw_cb_b1["wres"] ** 2 - f_ref_raw["wres"] ** 2))
tc_idx = np.array(sorted([x for p in trackC for x in p]), dtype=int)
ta_idx = np.array(sorted([x for p in trackA for x in p]), dtype=int)
tb_idx = np.array(sorted([x for p in trackB for x in p]), dtype=int)
td_idx = np.array(sorted([x for p in trackD for x in p]), dtype=int)
dc2_raw_tc = float(np.sum(f_raw_cb_b1["wres"][tc_idx] ** 2 - f_ref_raw["wres"][tc_idx] ** 2))
dc2_raw_ab_q = float(np.sum(f_raw_cb_b1["wres"][iqAB] ** 2 - f_ref_raw["wres"][iqAB] ** 2))
assert dc2_raw_tc / dc2_raw_all > 0.60 and dc2_raw_ab_q < -15.0
print(f"  Raw M1 dchi2(CB-free, b=1): total={dc2_raw_all:+.2f} | Track C (10 rows)={dc2_raw_tc:+.2f} "
      f"({100*dc2_raw_tc/dc2_raw_all:.1f}%!) | Tracks A+B HRT-q={dc2_raw_ab_q:+.2f} (favors XY!)")

# Helper for clean row evaluation
results = {}
def run_model(key, lbl, Cp_u, rv, priors="liu_nat", sL=None, sA2=None,
              tlist=None, sc_idx=None, Delta=0.530, add_w2=False, blue=False, mask=None):
    if mask is not None:
        o2n = np.full(N, -1, dtype=int); o2n[mask] = np.arange(int(np.sum(mask)))
        pk = [(o2n[a], o2n[b]) for a, b in pairs if mask[a] and mask[b]]
        ruse = np.array([rv[k] for k, (a, b) in enumerate(pairs) if mask[a] and mask[b]])
        piq = np.array([p[0] for p in pk], int); pino = np.array([p[1] for p in pk], int)
        tu, cu, su = t[mask], Cp_u[mask], sig[mask]
        tl_use = [o2n[arr] for arr in tlist] if tlist is not None else None
    elif blue:
        tu, cu, su = make_blue(Cp_u, rv)
        piq, pino, ruse, tl_use = np.array([], int), np.array([], int), np.array([]), None
    else:
        tu, cu, su, piq, pino, ruse, tl_use = t, Cp_u, sig, iq_arr, ino_arr, rv, tlist

    if priors == "none":
        ff = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=1.0, priors="none", Delta=Delta, track_idx_list=tl_use)
        fc = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_CB, birge=1.0, priors="none", Delta=Delta, track_idx_list=tl_use)
        fm = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_MC, birge=1.0, priors="none", Delta=Delta, track_idx_list=tl_use)
        b = max(1.0, ff["chi2_dat"] / ff["dof"])
        z_cb = np.sqrt(max(0.0, fc["chi2_tot"] - ff["chi2_tot"]) / b)
        z_mc = np.sqrt(max(0.0, fm["chi2_tot"] - ff["chi2_tot"]) / b)
        ea = ff["err"]["alpha"] * np.sqrt(b)
    else:
        fb = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=1.0, priors=priors, sL=None, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, trackC_scale_idx=sc_idx, add_omega2=add_w2)
        b = max(1.0, fb["chi2_dat"] / fb["dof"])
        ff = fit_m1_dual(tu, cu, su, piq, pino, ruse, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, trackC_scale_idx=sc_idx, add_omega2=add_w2)
        fc = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_CB, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, trackC_scale_idx=sc_idx, add_omega2=add_w2)
        fm = fit_m1_dual(tu, cu, su, piq, pino, ruse, alpha_fixed=ALPHA_MC, birge=b, priors=priors, sL=sL, sA2=sA2,
                         Delta=Delta, track_idx_list=tl_use, trackC_scale_idx=sc_idx, add_omega2=add_w2)
        z_cb = np.sqrt(max(0.0, fc["chi2_tot"] - ff["chi2_tot"]))
        z_mc = np.sqrt(max(0.0, fm["chi2_tot"] - ff["chi2_tot"]))
        ea = ff["err"]["alpha"]
    d_cb = abs(ff["p"]["alpha"] - ALPHA_CB)
    z_cb_c = (d_cb / np.hypot(d_cb / z_cb, ALPHA_CB_ERR)) if z_cb > 1e-6 else 0.0
    a_rat = ff["p"]["Pp"] / ff["p"]["Pm"]
    Pval = (1.0 - a_rat) / ff["p"]["alpha"]
    Lf = ff["p"]["E"] + ff["p"]["e"] * ff["p"]["Pm"]
    print(f"  {lbl:44s} | b={b:.3f} | a={ff['p']['alpha']:+.5f}({ea*1e5:02.0f}) | "
          f"Z_CB={z_cb:4.2f}({z_cb_c:4.2f}) Z_MC={z_mc:4.2f} | A+/A-={a_rat:.4f} P={Pval:.3f} Lf={Lf:+5.0f}")
    results[key] = dict(b=b, a=ff["p"]["alpha"], ea=ea, z_cb=z_cb, z_cb_c=z_cb_c, z_mc=z_mc,
                        a_rat=a_rat, P=Pval, Lf=Lf, ff=ff, fc=fc)
    return results[key]

keep_noC = np.ones(N, dtype=bool); keep_noC[tc_idx] = False
m_no2076 = ~((dT > -76e-9) & (dT <= -20e-9))
m_noHP = ~((sig / Cp < 5e-5) & (dT < -250e-6))

# Liu benchmarks
run_model("liu_ls",   "0a. Liu M1 LS (raw, r=0)",                   Cp, r_zero, priors="none")
run_model("liu_nat",  "0b. Liu M1 MAP nat (raw, r=0)",              Cp, r_zero)
run_model("liu_L50",  "0c. Liu M1 MAP L~50 (raw, r=0)",             Cp, r_zero, sL=50.0)
# Step-by-step S1, S2, S3
run_model("s1",       "1a. S1 only: Raw + r_raw (MAP nat)",         Cp, r_raw)
run_model("s1_blue",  "1b. S1 only: 927-pulse BLUE raw (MAP nat)",  Cp, r_raw, blue=True)
run_model("s1_s3",    "2a. S1+S3: Raw + r_raw + dT_C (MAP nat)",    Cp, r_raw, tlist=[tc_idx])
run_model("s1_s2_05", "3a. S1+S2(lam=0.5): T-quad + r_clean",       Cp_q05, r_clean)
run_model("s1_s2_10", "3b. S1+S2(lam=1.0): T-quad + r_clean",       Cp_q1, r_clean)
run_model("s1_s2_bl", "3c. S1+S2(lam=1.0): 927-pulse BLUE",         Cp_q1, r_clean, blue=True)
run_model("all_00",   "4a. S1+S2(0.0)+S3(dT_C) (MAP nat)",          Cp_q0, r_clean, tlist=[tc_idx])
run_model("all_05",   "4b. S1+S2(0.5)+S3(dT_C) (MAP nat)",          Cp_q05, r_clean, tlist=[tc_idx])
run_model("all_10",   "4c. S1+S2(1.0)+S3(dT_C) (MAP nat)",          Cp_q1, r_clean, tlist=[tc_idx])
run_model("all_10r0", "4d. S2(1.0)+S3(dT_C) at r=0 (MAP nat)",      Cp_q1, r_zero, tlist=[tc_idx])
run_model("all_drop", "4e. S1+S2(1.0)+S3(drop C, N=1710) MAP nat",  Cp_q1, r_clean, mask=keep_noC)
run_model("all_ls",   "4f. S1+S2(1.0)+S3(drop C) LS (no priors!)",  Cp_q1, r_clean, priors="none", mask=keep_noC)
run_model("all_4tr",  "4g. Symmetric 4-track (A,B,C,D) + S2(1.0)",  Cp_q1, r_clean, tlist=[ta_idx, tb_idx, tc_idx, td_idx])
run_model("all_sc",   "4h. S1+S2(1.0)+S3(Track-C scale epsC)",      Cp_q1, r_clean, sc_idx=tc_idx)
run_model("cal_noC",  "4i. Cal Seg3+B+D only (excl C) + dT_C",      apply_tcal(Cp, 1.0, d0_noC, d1_noC), r_clean, tlist=[tc_idx])
run_model("cal_lo",   "4j. Cal -1 sigma error band + dT_C",         apply_tcal(Cp, 1.0, d0_all-se0_all, d1_all-se1_all), r_clean, tlist=[tc_idx])
run_model("cal_hi",   "4k. Cal +1 sigma error band + dT_C",         apply_tcal(Cp, 1.0, d0_all+se0_all, d1_all+se1_all), r_clean, tlist=[tc_idx])
# Priors & subleading operators
run_model("pf200",    "5a. S1+S2(1.0)+S3(dT_C), pole-free 200",     Cp_q1, r_clean, priors="pole_free", sL=200.0, sA2=200.0, tlist=[tc_idx])
run_model("L50_all",  "5b. S1+S2(1.0)+S3(dT_C), Liu L~50",          Cp_q1, r_clean, sL=50.0, tlist=[tc_idx])
run_model("L50_w2",   "5c. S1+S2(1.0)+S3(dT_C) + omega_2, L~50",    Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], add_w2=True)
run_model("L50_no20", "5d. Drop [20,76) nK + S1+S2(1)+S3, L~50",    Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], mask=m_no2076)
run_model("L50_noHP", "5e. Drop 27 HP pulses + S1+S2(1)+S3, L~50",  Cp_q1, r_clean, sL=50.0, tlist=[tc_idx], mask=m_noHP)
# Uniform-r pathology check (showing Birge explosion at uniform r=0.7!)
run_model("raw_r07",  "6a. Pathology check: Raw uniform r=0.7",     Cp, np.full(len(pairs), 0.7))

# Verify core assertions!
assert abs(results["liu_ls"]["z_cb"] - 4.58) < 0.05
assert abs(results["liu_nat"]["z_cb"] - 4.94) < 0.05
assert abs(results["liu_L50"]["z_cb"] - 6.20) < 0.05
assert results["s1"]["z_cb"] < 4.35
assert results["s1_s2_10"]["z_cb"] < 2.20
assert results["all_05"]["z_cb"] < 2.80
assert results["all_10"]["z_cb"] < 0.80 and results["all_10"]["z_mc"] < 0.65
assert results["all_10r0"]["z_cb"] < 1.35
assert results["all_drop"]["z_cb"] < 0.65
assert results["all_ls"]["z_cb"] < 1.55
assert results["all_4tr"]["z_cb"] < 2.10
assert results["pf200"]["z_cb"] < 1.70
assert results["L50_w2"]["z_cb"] < 1.15
assert results["raw_r07"]["b"] > 2.10

# Print 4-track fitted offsets and L~50 data-vs-prior breakdown
f4_cb = results["all_4tr"]["fc"]
print("  4-track shifts at alpha_CB: " + ", ".join(
    [f"{nm}={f4_cb['p'][f'dT_tr{k}']:+.1f}+/-{f4_cb['err'][f'dT_tr{k}']:.1f} nK"
     for k, nm in enumerate(["A", "B", "C", "D"])]
))
fL_fr, fL_cb = results["L50_all"]["ff"], results["L50_all"]["fc"]
dchi2_L50_dat = float(np.sum(fL_cb["wres"] ** 2 - fL_fr["wres"] ** 2))
dchi2_L50_pri = (fL_cb["chi2_tot"] - fL_cb["chi2_dat"]) - (fL_fr["chi2_tot"] - fL_fr["chi2_dat"])
assert dchi2_L50_dat < 2.0 and dchi2_L50_pri > 5.5
print(f"  L~50 breakdown: data dchi2_eff={dchi2_L50_dat:+.2f} (all 1720 pts!) vs prior penalty={dchi2_L50_pri:+.2f}")
print(f"  dT_C(4c MAP nat): free={results['all_10']['ff']['p']['dT_tr0']:+.2f} nK, CB={results['all_10']['fc']['p']['dT_tr0']:+.2f} nK")
print(f"  epsC(4h scale):   free={results['all_sc']['ff']['p']['epsC']*100:+.4f}%, CB={results['all_sc']['fc']['p']['epsC']*100:+.4f}%")
# Free-alpha chi2_tot(lambda) profile at b=1 (transparency check: free-alpha alone does NOT force lam=1!)
lam_c2 = {}
for lv in (0.0, 0.5, 1.0):
    fl = fit_m1_dual(t, apply_tcal(Cp, lv), sig, iq_arr, ino_arr, r_clean, birge=1.0, priors="liu_nat", track_idx_list=[tc_idx])
    lam_c2[lv] = fl["chi2_tot"]
print(f"  Free-alpha chi2_tot(lambda, b=1, free dT_C): lam=0.0:{lam_c2[0.0]:.2f}, lam=0.5:{lam_c2[0.5]:.2f}, lam=1.0:{lam_c2[1.0]:.2f}")


# ==============================================================================
# 7. EXACT 1D BIMODAL-SAFE PROFILE-INTEGRATED BAYES FACTORS ln B(XY vs free)
# ==============================================================================
print("\n=========================================================================")
print("6. EXACT 1D PROFILE-INTEGRATED BAYES FACTORS ln B (BOTH e<0, e>0 BRANCHES)")
print("=========================================================================")
def exact_lnB(lbl, Cp_u, rv, priors="liu_nat", sL=None, sA2=None, tlist=None):
    fb = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, birge=1.0, priors=priors,
                     sL=None, sA2=sA2, track_idx_list=tlist)
    b = max(1.0, fb["chi2_dat"] / fb["dof"])
    a_grid = np.linspace(-0.0185, -0.0085, 15)
    prev_ws = [None]
    def log_Z_at(ath, use_ws=False):
        ws = prev_ws[0] if (use_ws and prev_ws[0] is not None and len(prev_ws[0]) >= 2) else None
        fa = fit_m1_dual(t, Cp_u, sig, iq_arr, ino_arr, rv, alpha_fixed=ath, birge=b,
                         priors=priors, sL=sL, sA2=sA2, track_idx_list=tlist, tol=1e-11, warm_starts=ws)
        if use_ws and len(fa["branches"]) >= 2:
            prev_ws[0] = [sol["p"] for sol in fa["branches"].values()]
        uniq = []
        for sol in sorted(fa["branches"].values(), key=lambda x: x["chi2_tot"]):
            if all(abs(sol["p"]["e"] - u["p"]["e"]) > 1.0 for u in uniq):
                uniq.append(sol)
        lterms = np.array([-0.5 * u["chi2_tot"] - 0.5 * u["logdet"] for u in uniq])
        m = float(np.max(lterms))
        return m + float(np.log(np.sum(np.exp(lterms - m))))
    log_w = np.array([log_Z_at(av, use_ws=True) for av in a_grid])
    m0 = float(np.max(log_w))
    log_Z_free = m0 + float(np.log(np.trapezoid(np.exp(log_w - m0), a_grid))) - np.log(0.02)
    lnB_cb = log_Z_at(ALPHA_CB) - log_Z_free
    lnB_mc = log_Z_at(ALPHA_MC) - log_Z_free
    p_a = np.exp(log_w - m0); p_a /= np.trapezoid(p_a, a_grid)
    amean = float(np.trapezoid(a_grid * p_a, a_grid))
    astd = float(np.sqrt(np.trapezoid((a_grid - amean) ** 2 * p_a, a_grid)))
    print(f"  {lbl:42s} | post_alpha={amean:+.5f}+/-{astd:.5f} | lnB(CB)={lnB_cb:+6.2f} | lnB(MC)={lnB_mc:+6.2f}")
    return lnB_cb, lnB_mc

lnB_raw = exact_lnB("0. Liu raw (r=0, MAP nat)", Cp, r_zero)
lnB_s12 = exact_lnB("1. S1+S2(1.0) (no dT_C, MAP nat)", Cp_q1, r_clean)
lnB_05  = exact_lnB("2. S1+S2(0.5)+S3(dT_C) (MAP nat)", Cp_q05, r_clean, tlist=[tc_idx])
lnB_10  = exact_lnB("3. S1+S2(1.0)+S3(dT_C) (MAP nat)", Cp_q1, r_clean, tlist=[tc_idx])
lnB_pf  = exact_lnB("4. S1+S2(1.0)+S3(dT_C) (pole-free 200)", Cp_q1, r_clean, priors="pole_free", sL=200.0, sA2=200.0, tlist=[tc_idx])
lnB_L50 = exact_lnB("5. S1+S2(1.0)+S3(dT_C) (Liu L~50)", Cp_q1, r_clean, sL=50.0, tlist=[tc_idx])

assert lnB_raw[0] < -8.5 and lnB_s12[0] > 0.0 and lnB_10[0] > 1.5 and lnB_pf[0] > 1.0 and lnB_L50[1] > -0.5


# ==============================================================================
# 8. MONTE CARLO INJECTION-RECOVERY VALIDATION (TRUE 3D XY alpha = -0.01525)
# ==============================================================================
print("\n=========================================================================")
print("7. MONTE CARLO INJECTION-RECOVERY VALIDATION (TRUE alpha = -0.01525)")
print("=========================================================================")
qt = results["all_10"]["fc"]["p"]
tt_inj = t - qt["dTl"] * 1e-9 / TL
tt_inj[tc_idx] -= (-14.3) * 1e-9 / TL
lo_i = tt_inj < 0; x_i = np.abs(tt_inj); xa_i = x_i ** (0.01525)
Cp_inj_base = np.where(
    lo_i,
    qt["Pm"] * xa_i * (1 + qt["am"] * x_i ** 0.53 + qt["bm"] * x_i ** 1.06) * (1 + qt["e"] * tt_inj),
    qt["Pp"] * xa_i * (1 + qt["ap"] * x_i ** 0.53 + qt["bp"] * x_i ** 1.06) * (1 + qt["e"] * tt_inj),
) + qt["B"] + qt["E"] * tt_inj
for i in range(N):
    if is_n[i]:
        Cp_inj_base[i] *= (1.0 + d0_all + d1_all * (dT[i] * 1e6))

rng = np.random.default_rng(20260675)
a_naive, z_naive, a_rec, z_rec = [], [], [], []
b_true = results["all_10"]["b"]
N_MC = 10
for _ in range(N_MC):
    eps = np.zeros(N)
    for k, (iq, ino) in enumerate(pairs):
        z1, z2 = rng.standard_normal(2)
        rk = r_clean[k]
        eps[iq] = sig[iq] * np.sqrt(b_true) * z1
        eps[ino] = sig[ino] * np.sqrt(b_true) * (rk * z1 + np.sqrt(1.0 - rk ** 2) * z2)
    for i in singles:
        eps[i] = sig[i] * np.sqrt(b_true) * rng.standard_normal()
    Cp_sim = Cp_inj_base + eps
    ws0_f = [sol["p"] for sol in results["liu_nat"]["ff"]["branches"].values()]
    ws0_c = [sol["p"] for sol in results["liu_nat"]["fc"]["branches"].values()]
    ws1_f = [sol["p"] for sol in results["all_10"]["ff"]["branches"].values()]
    ws1_c = [sol["p"] for sol in results["all_10"]["fc"]["branches"].values()]
    fb0 = fit_m1_dual(t, Cp_sim, sig, iq_arr, ino_arr, r_zero, birge=1.0, priors="liu_nat", tol=1e-11, warm_starts=ws0_f)
    b0 = max(1.0, fb0["chi2_dat"] / fb0["dof"])
    ff0 = fit_m1_dual(t, Cp_sim, sig, iq_arr, ino_arr, r_zero, birge=b0, priors="liu_nat", tol=1e-11, warm_starts=ws0_f)
    fc0 = fit_m1_dual(t, Cp_sim, sig, iq_arr, ino_arr, r_zero, alpha_fixed=ALPHA_CB, birge=b0, priors="liu_nat", tol=1e-11, warm_starts=ws0_c)
    a_naive.append(ff0["p"]["alpha"]); z_naive.append(np.sqrt(max(0.0, fc0["chi2_tot"] - ff0["chi2_tot"])))

    Cp_sim_c = apply_tcal(Cp_sim, 1.0)
    fb1 = fit_m1_dual(t, Cp_sim_c, sig, iq_arr, ino_arr, r_clean, birge=1.0, priors="liu_nat", track_idx_list=[tc_idx], tol=1e-11, warm_starts=ws1_f)
    b1 = max(1.0, fb1["chi2_dat"] / fb1["dof"])
    ff1 = fit_m1_dual(t, Cp_sim_c, sig, iq_arr, ino_arr, r_clean, birge=b1, priors="liu_nat", track_idx_list=[tc_idx], tol=1e-11, warm_starts=ws1_f)
    fc1 = fit_m1_dual(t, Cp_sim_c, sig, iq_arr, ino_arr, r_clean, alpha_fixed=ALPHA_CB, birge=b1, priors="liu_nat", track_idx_list=[tc_idx], tol=1e-11, warm_starts=ws1_c)
    a_rec.append(ff1["p"]["alpha"]); z_rec.append(np.sqrt(max(0.0, fc1["chi2_tot"] - ff1["chi2_tot"])))

a_naive, z_naive, a_rec, z_rec = map(np.array, (a_naive, z_naive, a_rec, z_rec))
print(f"  Naive Liu M1 (r=0, uncorrected, N_MC={N_MC}): mean alpha={np.mean(a_naive):+.5f}+/-{np.std(a_naive):.5f} "
      f"(bias={np.mean(a_naive)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z_naive):.2f}s (max={np.max(z_naive):.2f}s)")
print(f"  Corrected S1+S2(1)+S3(dTC) (N_MC={N_MC}):     mean alpha={np.mean(a_rec):+.5f}+/-{np.std(a_rec):.5f} "
      f"(bias={np.mean(a_rec)-ALPHA_CB:+.5f}), mean Z_CB={np.mean(z_rec):.2f}s (max={np.max(z_rec):.2f}s)")
assert np.mean(a_naive) - ALPHA_CB > 0.0015 and np.mean(z_naive) > 3.0
assert abs(np.mean(a_rec) - ALPHA_CB) < 0.0006 and np.mean(z_rec) < 1.3

elapsed = time.perf_counter() - T_START
print(f"\nALL ASSERTIONS PASSED in {elapsed:.1f} s.")
