#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-006478 (PC-6478):
"Origin of slowly rising dwarf-galaxy rotation curves with a large central baryonic contribution"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls. Zero external file reads.

Embedded primary datasets (compressed JSON, lossless from published tables/vector figures):
  1. SPARC catalog (Lelli, McGaugh & Schombert 2016, AJ 152, 157; arXiv:1606.09251):
     - Exact 90 Santos-Santos et al. (2020, MNRAS 495, 58; arXiv:1911.09116, Table A1)
       resolved dwarf galaxies (Vmax < 150 km/s, i > 30 deg, R_last >= 2 r_fid, R_0 <= r_fid,
       excluding UGC01281): full metadata + radial mass-model curves (R, Vobs, eV, Vgas, Vdisk, Vbul).
     - Exact 51 SS20-resolved massive SPARC galaxies (Vmax >= 150 km/s) for inclination control.
     - Exact 5 SPARC galaxies satisfying i > 30 deg and R_last >= 2 r_fid excluded by SS20
       (4 unresolved R_0 > r_fid: DDO170, F563-V1, NGC3992, UGC00634; plus UGC01281).
  2. Mancera Pina et al. (2026; arXiv:2609.25220, Fig. 5):
     - 41 curated 3D-Barolo disc galaxies with asymmetric (eta_bar, eta_rot) uncertainties,
       calibrated against SS20 Table A1 (160 galaxies: max |deb|=0.0000, max |der|=0.0000).
     - 90 NIHAO simulated galaxies from SS20 / MP26 Fig. 5.
  3. Cruz et al. (2025, ApJ; arXiv:2510.11800, Fig. 5):
     - 85 simulated dwarfs (62 Massive Dwarfs + 23 Marvel-ous Dwarfs) in (eta_bar, eta_rot).
  4. UGCA 320 (= DDO 161) MHONGOOSE + MUSE + TRGB (D = 6.03 Mpc) dataset:
     - Yuan et al. (2026; arXiv:2611.15528): 53-pt composite RC (7 MUSE Ha + 40 HI 8.2" +
       3 HI 65.3" + 3 HI 94.2"), GIPSY ROTMOD V_gas & V_star, ISO fit, 40-ring pre- vs
       post-subtraction 3D-Barolo PV curves, 42-pt Sigma_gas(R), 40-pt RESWRI A_tot(R).
     - Zabel et al. (2026; arXiv:2603.25386): 8-ring TiRiFiC 3D thick/flared HI rotation curve.
"""

import base64
import json
import time
import zlib
import numpy as np
from scipy import stats
from scipy.optimize import brentq, differential_evolution, minimize, minimize_scalar
from scipy.special import i0, i1, j0, j1, k0, k1, zeta

t_start = time.time()

# Physical & cosmological constants
G_KPC = 4.3009172706e-6  # (km/s)^2 kpc / Msun
H0 = 70.0                # km/s/Mpc
RHO_CRIT = 3.0 * (H0 / 1e3)**2 / (8.0 * np.pi * G_KPC)
ERG_PER_MSUN_KMS2 = 1.98841e43
# Mancera Pina et al. (2026) Eq. 12: Chabrier IMF (Rf=0.441, <m*>=0.83, xi=0.00978, e_SN=1e51 erg)
E_SN_PER_MSUN_TOT = (1.0 / ((1.0 - 0.441) * 0.83)) * 0.00978 * 1e51  # 2.1088e49 erg/Msun
E_SN_PER_MSUN_RE = 0.5 * E_SN_PER_MSUN_TOT                           # 1.0544e49 erg/Msun

EMBEDDED_B64 = """
eNrtvVuPLEl2pfdfznNmwu1uxrcZcsghBhAFEuqXRqNQ6m5RBMRho4qkpBnMf5etb23ziDhV1V1VXSy2IOEg/URGeni422Vf1177
v3/6+ndffvXrL37zf3751f/29Rfr+vRnv/zlpz//8h//46e38lH62/WR+1t+6+3jetPP9XGN9pY+cnobH3Pt3+vQmyn7zf3f2y+v
j6RP1rQPTX8eZR/WPuPqOk3n7o+lj7F+9fbL9LHWW/2Y9a3vN97mx9x/4vSsQ/3Yv/aP+Zb3ZTld3/97fzhr9n3RXPdd96Qrj33D
+zA/at2HrsM19x+WLlo+9lMtbmrf1b7J/UbWd8+31HSVfUxJR+6Iz1wejt/386t92qe/aCm/509caN9S21d/a32fkHxWye0tf5Sx
v5+R2d+2/zATF8lvl75padxW3ufNuSdmln3hrOEpZT9yGfvKZd+b3v0YexZ0qB9p7adfc79b/az70uOjNj06I7+fb3/3/koN7r6x
rC/+5qPFY/T6Pj/tzw5Ne55aFmWfMHxS0Rxr0C6N1KVR3+/m9fwYLWkN6CFb2Td51X3YX7uvMvZXzI/mgX5LS/O9n/gtV316rzzP
fNHK0UWmfnShvQb3hRpzuKevfez76B9Fi2mvgH1vTYe6/961nvfM9z3Ql9bZ0EAkrYvevns+/fC9pPfxSUtoP8pH0sO3fRndun5f
sa73AC7GQSPkR09+9D3q3gKlcfv5g2nvewo/Ut2Hpk2wR6R+VL1aWrlFE8jG2Bfba1jTlxZDpVEYuo5WUtGli3ZK2dvnre5Rfat7
4b9V/dr0fU1reS+7/tb2h3Vob20/jg7Fg8tNaY2V5ldniDXgTfu16QGmJmFpkSWN/d7b5SPvb/5YTU/Aq+p71D7SnHft4cnqWJpU
VkdGLtyvy/Qf96EWnb2fex/3KCVNkI6SHn3P8r74ktDYa6Ux5nvH7tWyt5CukPmqrg8UPlCyztRfGdvY20WDvUXMnpi95/es7WOd
On7bFvihP141f/E3V6+f3pBefN1bv25BmhjSrPtEUna21d47hbv0stEftKDqOmdM5KgOWQfd8kdnO/AlTOKwQMne/Kye/bwMWNfo
7H2nJbLXTpPcKG/10oqpElBdv+5Rfn21ECJdAux7HOb6/L2uuZ7eaO/pI5W3d4b+/ZIozjyxBP9e+AhCbnh/bk9f5pa3RtmTq3Mv
7VnJq6WnSMMqpGvXp/3RPnhW5jx5wbBVCstJx/WRWIjNr1kurM/OiTn9+Ok/057anna28yXh+tbrLSuupvnUgmYNX5qofdLQ5ln9
SErme90TvDSZlRmVuKz9bLdaj6zYm2YL+6zRKJae+2LTcqFILmTJhUuz3GNuh+aWP/CqheaU7p4hxCS1/BCPH+6fvydER7Fg2je1
Zf9k+AvKc6C5WeFsx8X46oE6G65Li2hNSlzsrbjnb3+qNTQ/21JThLhdmsupsRpW5QjEqcM+X4vkh0/aPVk9SbI3y+Rt2FwP5dxq
bF1JmXqMlzKmTujaptg7/Rg5EzGvKbsQmFrbV/YCP5MngakNUrTct5JqWpVNYpYB6VJMQ1809A3TT75X/pJiXZLTurmmY0Pfap0k
xj9pLUiopbCe9lSwQbA3une/9bxWSI0VgiUh86RopqqeZ6+VwZLQClnSIVtfaAU3TEGdtxXgkEDb4y8N03UVLIK92ptMxr0nNaxd
8u8c+v2q6GDja2+JKr0ioTT0gHu76Leh4evtmD37mYtkXbHuZHugebELZvduiX2TEJF6rxSr3SyxmVE0kpMllJ2W+WLauj8bM10S
snOrwCmBsfYNJ4zaPcpbwsqcs6qpGkopooJVVJFMTdJrC1h970AsD81wnjHo+40lpVq0n0rSGt/TsDXcPu653nZdLjruu41jluEV
5/h8fXRfpWZdcS8VvsJbqWGnZqSgbnagfibDmiU19m3KnmxYgHt1JL3e+lK2VtJftfD3ztbpujTKf6+byepJ2GgayWnVfrHBKxte
S7DrO2Qus8Ebw7VvWRYnm7yijROW9uTY1h+vdX8KjZ36lOjODW18jNwedl4KvTs1PdiyWhJavuUW3dLZMyz5ZPW2hyfk95TBJwlg
Cx15rR21x7pqMvcelMisUhhtqzcdVlhvze9d6GLdSQmPJ8WPvlRfktlJe8Ho6l6zeDva98xi1rRezC0LYq//7O32OGLCSUBn2cwP
B2jhji3WFEJ88Tr5aItrfP+5ZNz/09/9TUr9/a+2H/kJ0wwRuUXx0Zt7QnB/5KZdqIVwJrbUsEj04DNtWKhs84mNrb2elmVHle3R
NHtd8qRrPQ45IVNKC89gOx/SJrLlJQsvC78tyrYw1tBNTeCS9ExXRlU0jovjfLxGhyRZlPvoedMsF62gowwQZFoPWG5T9yaVnrGv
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
zRFP5ZqGvddKTFexyokhT7la8cZqaRab28WI2c8ehT6fnmsvVF8tTUTZsNHA1RxcqD1u1uMQS+negOVMybToDH7jNi6b7PfDRSuZ
HlOwbDde43kg5yrxqAbIplgP1thbLp2BdPSjPM3IiPvcxpoXXhBhV4eN9ljHqKVqtvX2vMNqPmNkgkRrFa0c6/zZzw4bXqklVvUK
sRmD1JHvc+anhTR6TFhd05rvYNbtSUV6WgaeY32xeoq13tmOsfBisj3cIzbIFpXuhRlLtiUchBXrv8z6MmLtYvBXjYVYZ4nwazwF
6ns/qn/fa6I6jhSfdjzp7OU2MLqHQ5oyy8I6PEvBHvpWRnFzOQRFfPngXrerEULNjsU4UsmW+XYCPAx7V1p9hWDZltqy5RC7xtrm
7MEtdbu/Den766/+5b/l9sW0o6owv4W3V1S3vXLe3jYJScXm0MJ9dojN4qDs/fZ0t/BJPeX99taFbIxmjXefXZmSvelezk52KhtD
+3iXrO31clmbhLOll1tW5zjHzF4uWx0WmwVR8Lhus74fn93EtFIv6eW5y8XaV3Dp5StxRLZKen1sW9d7Y73eSC5mq7leLr31Qo3A
/svb9vy2qHi5yN5uNfyNl7czQzJqaa/XjsU+8+vkZgvjzy5SLB7CZH8MtyXS+Oxt+4t7rb7c9xaO2VTkr8Nt42BYPT9NDtGxbZu8
jEm92P8rzf5639NGeXqZhVq4yPhsBPfWK3ZPX9+u9vj6eH3bdnuvNAd8Wg/I8vH6jclioL/eRrIJnK6X1b69FKZ9vj5ivuy67VF8
/T4b11d+mZrcIkX/+fqjRfrr7rhS+/y97Ybb33u96nb05sMIf1y0WLG/DkR37XD5bNhKMtzuM4GwnGFZ8+UiuWPXhtp+mpJodvx6
ckUYrtLqt+yuWV5HP8+oaKyvq9Se/LDR8jTMK8y/V2Fjj30bR589JFb1FoblMxHi/fK6A0q+6pM3/iRRERZlxdtf/avftm0xW35+
O9s13k74fHnbLmdv6/Xty81N2ygvb3cmZ109vbzt+Mmo1+tFbPOOI6zPu3Ze+mwvtx3+xhovT7OtPDt88/Uhp1dJrq/fWEd4AC/3
l1aOHZo/u217jvXlTqoN3G1pvN53x298zEKcnb2o7t14ZqFb016vb88wmMpnb2dHSOZ6+cpIan8+Ncm25Gdf6F2myNbWzf/y97/+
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
"""

DATA = json.loads(zlib.decompress(base64.b64decode(EMBEDDED_B64)).decode("utf-8"))

# ==============================================================================
# SHARED ASTROPHYSICAL HELPERS
# ==============================================================================
def dutton_maccio_c200(M200):
    return 10.0**(0.905 - 0.101 * np.log10(M200 * 0.70 / 1e12))

def moster13_logMstar(M200):
    M1 = 10.0**11.590; N = 0.0351; beta = 1.376; gamma = 0.608
    x = M200 / M1
    return np.log10(2.0 * N * M200 / (x**(-beta) + x**gamma))

def nfw_params(M200, c200):
    R200 = (3.0 * M200 / (4.0 * np.pi * 200.0 * RHO_CRIT))**(1.0 / 3.0)
    rs = R200 / c200
    gc = np.log(1.0 + c200) - c200 / (1.0 + c200)
    return R200, rs, gc

def M_nfw(r, M200, c200):
    R200, rs, gc = nfw_params(M200, c200)
    x = r / rs
    return M200 * (np.log(1.0 + x) - x / (1.0 + x)) / gc

def M_cnfw(r, M200, c200, rc, n):
    return M_nfw(r, M200, c200) * (np.tanh(r / rc)**n)

def exact_E_core(M200, c200, rc, n, R_bar, V_bar, nr=1000):
    R200, _, _ = nfw_params(M200, c200)
    r = np.geomspace(1e-3, R200, nr)
    mn = M_nfw(r, M200, c200)
    mc = M_cnfw(r, M200, c200, rc, n)
    vb = np.interp(r, R_bar, V_bar, left=0.0, right=V_bar[-1])
    mbar_max = R_bar[-1] * V_bar[-1]**2 / G_KPC
    mbar = np.where(r <= R_bar[-1], r * vb**2 / G_KPC, mbar_max)
    dW_dm = -0.5 * np.trapezoid(G_KPC * (mc**2 - mn**2) / r**2, r) * ERG_PER_MSUN_KMS2
    dW_bd = -1.0 * np.trapezoid(G_KPC * mbar * (mc - mn) / r**2, r) * ERG_PER_MSUN_KMS2
    return 0.5 * dW_dm, 0.5 * (dW_dm + dW_bd)

# ==============================================================================
# MODULE 1: EXACT SPARC SAMPLE AUDIT, Q-CONFOUNDER AUDIT & INCLINATION TREND
# ==============================================================================
print("=" * 80)
print("MODULE 1: SPARC SAMPLE AUDIT (SS20 vs #10402), Q-CONFOUNDERS & INCLINATION")
print("=" * 80)

dwarfs = []
for row in DATA["sparc_dwarfs_90"]:
    (g, D, eD, fD, Inc, eInc, L36, Reff, SBeff, Rdisk, MHI, RHI, Q, has_ad,
     R, Vo, eV, Vg, Vd, Vb) = row
    R = np.array(R); Vo = np.array(Vo); eV = np.array(eV)
    Vg = np.array(Vg); Vd = np.array(Vd); Vb = np.array(Vb)
    Vmax = float(np.max(Vo)); imax = int(np.argmax(Vo)); eVmax = float(eV[imax])
    rfid = 2.0 * Vmax / 70.0
    Vbar2 = np.sign(Vg)*Vg**2 + 0.5*np.sign(Vd)*Vd**2 + 0.7*np.sign(Vb)*Vb**2
    Vbar = np.sign(Vbar2) * np.sqrt(np.abs(Vbar2))
    Vfid = float(np.interp(rfid, R, Vo)); eVfid = float(np.interp(rfid, R, eV))
    Vbfid = float(np.interp(rfid, R, Vbar))
    er = Vfid / Vmax; eb = float(np.sign(Vbfid) * (Vbfid / Vfid)**2)
    edm = er * np.sqrt(max(0.0, 1.0 - eb))
    Mstar = 0.5 * L36 * 1e9; Mgas = 1.33 * MHI * 1e9
    fgas = Mgas / (Mstar + Mgas)
    Rg = max(2.0 * Rdisk, RHI / 3.0) if RHI > 0 else 2.0 * Rdisk
    dwarfs.append(dict(g=g, D=D, eD=eD, fD=fD, Inc=Inc, eInc=eInc, L36=L36,
                       Reff=Reff, SBeff=SBeff, Rdisk=Rdisk, MHI=MHI, RHI=RHI,
                       Q=Q, has_ad=bool(has_ad), R=R, Vobs=Vo, eV=eV, Vgas=Vg,
                       Vdisk=Vd, Vbul=Vb, Vbar=np.maximum(0.0, Vbar),
                       Vmax=Vmax, eVmax=eVmax, Vfid=Vfid, eVfid=eVfid, rfid=rfid,
                       er=er, eb=eb, edm=edm, Mstar=Mstar, Mgas=Mgas, fgas=fgas, Rg=Rg))

massive = DATA["sparc_massive_51"]
excluded = DATA["sparc_excluded_5"]
assert len(dwarfs) == 90 and len(massive) == 51 and len(excluded) == 5
assert sum(d["Q"] == 1 for d in dwarfs) == 53
assert sum(d["Q"] == 2 for d in dwarfs) == 32
assert sum(d["Q"] == 3 for d in dwarfs) == 5

out_dw = [d for d in dwarfs if d["edm"] < 0.38 and d["er"] < 0.65]
box_dw = [d for d in dwarfs if d["er"] < 0.55 and d["eb"] > 0.40]
reg2_dw = [d for d in dwarfs if d["er"] < 0.45 and d["eb"] > 0.40]
unp_dw = [d for d in dwarfs if d["eb"] > 1.0]
assert len(out_dw) == 16 and len(box_dw) == 14 and len(reg2_dw) == 7 and len(unp_dw) == 2

n_fake_unres = sum(1 for x in excluded if x[4] > x[5] and x[3] < 150.0 and x[9] < 0.38 and x[7] < 0.65)
assert n_fake_unres == 3
print("Exact SS20-resolved SPARC sample: 141 total (90 dwarfs: 53 Q=1, 32 Q=2, 5 Q=3; 51 massive)")
print("Resolved SPARC dwarf census: Out(edm<0.38,er<0.65)=16 (5 Q=1, 10 Q=2, 1 Q=3), Box=14, RegII=7, eb>1=2")
print(f"Excluded by SS20 (erroneously included by #10402): 4 unresolved R0>rfid + UGC01281 -> {n_fake_unres} fabricated dwarf outliers:")
for x in excluded:
    tag = "UNRESOLVED R0>rfid" if x[4] > x[5] else f"min(Vgas)={x[6]:.2f} km/s"
    print(f"  {x[0]:9s} Q={x[1]} Vmax={x[3]:5.1f} R0={x[4]:.2f} rfid={x[5]:.2f} ({tag}) | extrap er={x[7]:.3f} eb={x[8]:.3f} edm={x[9]:.3f}")

# Controlled Q=1 vs Q=2,3 confounder audit
q1 = [d for d in dwarfs if d["Q"] == 1]; q23 = [d for d in dwarfs if d["Q"] >= 2]
a1 = sum(d["edm"] < 0.38 and d["er"] < 0.65 for d in q1)
a2 = sum(d["edm"] < 0.38 and d["er"] < 0.65 for d in q23)
or_raw, p_raw = stats.fisher_exact([[a2, len(q23) - a2], [a1, len(q1) - a1]])
mh_n = mh_d = mh_e = mh_v = 0.0
for lo, hi in [(0, 65), (65, 95), (95, 150)]:
    s1 = [d for d in q1 if lo <= d["Vmax"] < hi]; s2 = [d for d in q23 if lo <= d["Vmax"] < hi]
    a = sum(d["edm"] < 0.38 and d["er"] < 0.65 for d in s2); b = len(s2) - a
    c = sum(d["edm"] < 0.38 and d["er"] < 0.65 for d in s1); dd = len(s1) - c
    n = a + b + c + dd
    if n > 1:
        mh_n += a * dd / n; mh_d += b * c / n
        mh_e += (a + b) * (a + c) / n; mh_v += (a + b) * (c + dd) * (a + c) * (b + dd) / (n * n * (n - 1))
cmh_chi2 = (abs(a2 - mh_e) - 0.5)**2 / mh_v
cmh_p = 1.0 - stats.chi2.cdf(cmh_chi2, df=1)
or_mh = mh_n / mh_d

y_out = np.array([1.0 if (d["edm"] < 0.38 and d["er"] < 0.65) else 0.0 for d in dwarfs])
X_log = np.column_stack([
    np.ones(len(dwarfs)),
    [1.0 if d["Q"] >= 2 else 0.0 for d in dwarfs],
    np.log10([d["Vmax"] for d in dwarfs]),
    np.log10([d["SBeff"] for d in dwarfs]),
    [d["fgas"] for d in dwarfs],
    [d["Inc"] / 90.0 for d in dwarfs],
    [1.0 if d["fD"] == 1 else 0.0 for d in dwarfs],
])
def fit_logit(X, y):
    res = minimize(lambda b: np.sum(np.logaddexp(0, X @ b) - y * (X @ b)), np.zeros(X.shape[1]),
                   jac=lambda b: X.T @ (1.0 / (1.0 + np.exp(-X @ b)) - y), method="BFGS")
    b = res.x; p = 1.0 / (1.0 + np.exp(-X @ b))
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ np.diag(p * (1.0 - p)) @ X)))
    return b, se, -res.fun
b_lg, se_lg, ll1 = fit_logit(X_log, y_out)
_, _, ll0 = fit_logit(np.delete(X_log, 1, axis=1), y_out)
lrt_q = 2.0 * (ll1 - ll0); p_lrt_q = 1.0 - stats.chi2.cdf(lrt_q, 1)
print(f"\nQ=1 vs Q=2,3 audit: Q1={a1}/53 ({100*a1/53:.1f}%) vs Q23={a2}/37 ({100*a2/37:.1f}%) | unadj OR={or_raw:.2f} (Fisher p={p_raw:.4f})")
print(f"  Vmax-stratified CMH: OR_MH={or_mh:.2f} (p={cmh_p:.4f}) | Multivar logit (face-on SBeff): adj OR(Q>=2)={np.exp(b_lg[1]):.2f} (LRT p={p_lrt_q:.4f}), Inc/90 p={2*(1-stats.norm.cdf(abs(b_lg[5]/se_lg[5]))):.4f}")
assert abs(or_raw - 4.06) < 0.02 and p_raw < 0.025 and abs(np.exp(b_lg[1]) - 2.49) < 0.05

# SPARC Dwarf Inclination Systematic vs Massive Control
dw_inc = np.array([d["Inc"] for d in dwarfs]); dw_eb = np.array([d["eb"] for d in dwarfs])
dw_er = np.array([d["er"] for d in dwarfs]); dw_edm = np.array([d["edm"] for d in dwarfs])
r_inc_eb, p_inc_eb = stats.spearmanr(dw_inc, dw_eb)
r_inc_v, p_inc_v = stats.spearmanr(dw_inc, [d["Vmax"] for d in dwarfs])
r_inc_sb, p_inc_sb = stats.spearmanr(dw_inc, [d["SBeff"] for d in dwarfs])
r_inc_re, p_inc_re = stats.spearmanr(dw_inc, [d["Reff"] for d in dwarfs])
lo_i = dw_inc < 55.0; hi_i = dw_inc >= 55.0
_, p_mw_inc = stats.mannwhitneyu(dw_eb[lo_i], dw_eb[hi_i])
out_lo_i = int(np.sum((dw_edm < 0.38) & (dw_er < 0.65) & lo_i))
out_hi_i = int(np.sum((dw_edm < 0.38) & (dw_er < 0.65) & hi_i))
mass_inc = np.array([x[1] for x in massive]); mass_eb = np.array([x[5] for x in massive])
r_m_eb, p_m_eb = stats.spearmanr(mass_inc, mass_eb)
print(f"\nInclination systematic (90 SPARC dwarfs): Spearman(Inc, eta_bar) r={r_inc_eb:+.3f} (p={p_inc_eb:.4f})")
print(f"  Intrinsic controls (Inc vs Vmax/SBeff/Reff): p={p_inc_v:.2f} / {p_inc_sb:.2f} / {p_inc_re:.2f}")
print(f"  i<55 (N={lo_i.sum()}) vs i>=55 (N={hi_i.sum()}): med(eb)={np.median(dw_eb[lo_i]):.3f} vs {np.median(dw_eb[hi_i]):.3f} (MW p={p_mw_inc:.4f}); outliers={out_lo_i}/{lo_i.sum()} ({100*out_lo_i/lo_i.sum():.1f}%) vs {out_hi_i}/{hi_i.sum()} ({100*out_hi_i/hi_i.sum():.1f}%)")
print(f"  Massive control (51 SPARC Vmax>=150): Spearman(Inc, eta_bar) r={r_m_eb:+.3f} (p={p_m_eb:.4f})")
assert r_inc_eb > 0.28 and p_inc_eb < 0.01 and p_m_eb > 0.20

# ==============================================================================
# MODULE 2: FULL-PLANE CENSUS, MP26 SELECTION BIAS & 2D->3D SHIFT VECTORS
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 2: FULL-PLANE CENSUS (SPARC vs MP26 vs NIHAO vs CRUZ+25) & 2D->3D SHIFTS")
print("=" * 80)

sp_q1_eb = np.array([d["eb"] for d in q1]); sp_q1_er = np.array([d["er"] for d in q1])
sp_q23_eb = np.array([d["eb"] for d in q23]); sp_q23_er = np.array([d["er"] for d in q23])
sp_all_eb = np.concatenate([dw_eb, mass_eb]); sp_all_er = np.concatenate([dw_er, [x[4] for x in massive]])
mp_eb = np.array([x[1] for x in DATA["mp26_41"]]); mp_er = np.array([x[2] for x in DATA["mp26_41"]])
ni_eb = np.array([x[0] for x in DATA["nihao_90"]]); ni_er = np.array([x[1] for x in DATA["nihao_90"]])
cr_eb = np.array([x[1] for x in DATA["cruz25_85"]]); cr_er = np.array([x[2] for x in DATA["cruz25_85"]])

def census(label, eb, er):
    edm = er * np.sqrt(np.maximum(0.0, 1.0 - eb))
    n = len(eb)
    n_out = int(np.sum((edm < 0.38) & (er < 0.65)))
    n_box = int(np.sum((er < 0.55) & (eb > 0.40)))
    n_r2  = int(np.sum((er < 0.45) & (eb > 0.40)))
    n_unp = int(np.sum(eb > 1.0))
    n_flo = int(np.sum((er >= 0.75) & (eb < 0.40)))
    n_fhi = int(np.sum((er >= 0.75) & (eb >= 0.40)))
    print(f"  {label:24s} N={n:3d} | med(edm)={np.median(edm):.3f} min={edm.min():.3f} | Out={n_out:2d}({100*n_out/n:4.1f}%) Box={n_box:2d}({100*n_box/n:4.1f}%) R2={n_r2:2d}({100*n_r2/n:4.1f}%) >1={n_unp:1d} | FLo={n_flo:2d}({100*n_flo/n:4.1f}%) FHi={n_fhi:2d}")
    return dict(n=n, out=n_out, box=n_box, r2=n_r2, unp=n_unp, flo=n_flo, fhi=n_fhi, min_edm=float(edm.min()))

c_dw = census("SPARC Dwarfs (90)", dw_eb, dw_er)
c_q1 = census("  SPARC Q=1 (53)", sp_q1_eb, sp_q1_er)
c_q23 = census("  SPARC Q=2,3 (37)", sp_q23_eb, sp_q23_er)
c_all = census("SPARC All (141)", sp_all_eb, sp_all_er)
c_mp = census("MP26 3D-Barolo (41)", mp_eb, mp_er)
c_ni = census("NIHAO (90)", ni_eb, ni_er)
c_cr = census("Cruz+25 All (85)", cr_eb, cr_er)
assert c_mp["out"] == 7 and c_mp["box"] == 3 and c_mp["r2"] == 0 and c_mp["unp"] == 0 and c_mp["flo"] == 2
assert c_ni["out"] == 6 and c_ni["flo"] == 4
assert c_cr["out"] == 2 and c_cr["box"] == 0 and c_cr["flo"] == 25

def energy_2d(eb1, er1, eb2, er2, n_perm=1000, seed=42):
    X = np.column_stack([np.log10(np.clip(eb1, 0.09, 5.0)), er1])
    Y = np.column_stack([np.log10(np.clip(eb2, 0.09, 5.0)), er2])
    Z = np.vstack([X, Y]); n, m = len(X), len(Y)
    D = np.sqrt(np.sum((Z[:, None, :] - Z[None, :, :])**2, axis=-1))
    def stat(i1, i2): return 2.0 * D[np.ix_(i1, i2)].mean() - D[np.ix_(i1, i1)].mean() - D[np.ix_(i2, i2)].mean()
    obs = stat(np.arange(n), np.arange(n, n + m))
    rng = np.random.default_rng(seed)
    ge = sum(1 for _ in range(n_perm) if (lambda p: stat(p[:n], p[n:]) >= obs)(rng.permutation(n + m)))
    ks_d, ks_p = stats.ks_2samp(er1 * np.sqrt(np.maximum(0, 1 - eb1)), er2 * np.sqrt(np.maximum(0, 1 - eb2)))
    return float(obs), (ge + 1) / (n_perm + 1), float(ks_d), float(ks_p)

print("\n2D Energy Distance (1000 perms) & KS(eta_DM) tests:")
for lbl, a, b, c, d in [
    ("SPARC Q=1 (53) vs MP26 (41)", sp_q1_eb, sp_q1_er, mp_eb, mp_er),
    ("SPARC Dwarfs (90) vs MP26 (41)", dw_eb, dw_er, mp_eb, mp_er),
    ("SPARC Dwarfs (90) vs NIHAO (90)", dw_eb, dw_er, ni_eb, ni_er),
    ("SPARC Dwarfs (90) vs Cruz+25 (85)", dw_eb, dw_er, cr_eb, cr_er),
    ("SPARC Q=1 (53) vs Cruz+25 (85)", sp_q1_eb, sp_q1_er, cr_eb, cr_er),
    ("MP26 (41) vs NIHAO (90)", mp_eb, mp_er, ni_eb, ni_er),
]:
    e2, pe, kd, pk = energy_2d(a, b, c, d)
    print(f"  {lbl:34s}: E_2D={e2:.4f} (p={pe:.4f}) | KS(edm)={kd:.3f} (p={pk:.4f})")
    if "Q=1 (53) vs MP26" in lbl:
        assert kd > 0.42 and pk < 0.001 and pe < 0.02

# ==============================================================================
# MODULE 3: FORENSIC RESOLUTION OF UGCA 320 (= DDO 161) [YUAN+26 vs ZABEL+26]
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 3: FORENSIC RESOLUTION OF UGCA 320 (= DDO 161) [2611.15528 vs 2603.25386]")
print("=" * 80)

U = DATA["ugca320"]
def Fz_sech2(x):
    w, wt = np.polynomial.legendre.leggauss(48); w = 0.5 * (w + 1.0); wt = 0.5 * wt
    return np.sum(wt[:, None] * 4.0 * (w[:, None]**(np.asarray(x)[None, :] + 1.0)) / (1.0 + w[:, None]**2)**2, axis=0)

def vcirc_disk_hankel(Re, Rp, Sp, z0, zlaw="sech2"):
    r0 = np.concatenate([[0.0], Rp, [Rp[-1] + 0.5, Rp[-1] + 2.0]])
    s0 = np.concatenate([[Sp[0]], Sp, [Sp[-1] * 0.2, 0.0]])
    rg = np.linspace(0.0, r0[-1], 1000); sg_ = np.interp(rg, r0, s0) * 1e6
    dr = rg[1] - rg[0]; wr = np.ones_like(rg) * dr; wr[0] *= 0.5; wr[-1] *= 0.5
    kg = np.linspace(1e-4, 25.0, 2000); dk = kg[1] - kg[0]; wk = np.ones_like(kg) * dk; wk[0] *= 0.5; wk[-1] *= 0.5
    Sk = j0(kg[:, None] * rg[None, :]) @ (rg * sg_ * wr)
    Fz = Fz_sech2(kg * z0) if zlaw == "sech2" else np.ones_like(kg)
    win = np.exp(-(kg / 21.0)**8)
    V2 = 2.0 * np.pi * G_KPC * Re * (j1(Re[:, None] * kg[None, :]) @ (kg * Sk * Fz * win * wk))
    return np.sign(V2) * np.sqrt(np.abs(V2))

# Benchmark Hankel solver against exact Freeman (1970) exponential thin disk
Rf_prof = np.linspace(0.05, 25.0, 200); Sf_prof = 100.0 * np.exp(-Rf_prof / 2.0)
Rf_eval = np.array([1.0, 2.0, 4.0, 6.0, 10.0])
Vf_han = vcirc_disk_hankel(Rf_eval, Rf_prof, Sf_prof, 0.0, "thin")
yf = Rf_eval / 4.0
Vf_ex = np.sqrt(4.0 * np.pi * G_KPC * 1e8 * 2.0 * yf**2 * (i0(yf)*k0(yf) - i1(yf)*k1(yf)))
max_freeman_err = float(np.max(np.abs(Vf_han / Vf_ex - 1.0)))
print(f"3D Hankel disk-gravity benchmark vs Freeman (1970) [R=1..10 kpc]: max rel err = {max_freeman_err:.5f}")
assert max_freeman_err < 5e-4

R_mod = np.array(U["R_mod"]); V_gas_y = np.array(U["V_gas_y"]); V_star_y = np.array(U["V_star_y"])
Rg_p = np.array(U["Rg_p"]); Sigg_p = np.array(U["Sigg_p"])
Vg01 = vcirc_disk_hankel(R_mod, Rg_p, Sigg_p, 0.1, "sech2")
soft_05 = vcirc_disk_hankel(R_mod, Rg_p, Sigg_p, 0.5, "sech2") / np.maximum(1e-6, Vg01)
soft_10 = vcirc_disk_hankel(R_mod, Rg_p, Sigg_p, 1.0, "sech2") / np.maximum(1e-6, Vg01)
print(f"Thick-disk softening S(r_fid=1.88 kpc) on Yuan+26 Sigma_gas(R): z0=0.5 kpc -> {np.interp(1.88, R_mod, soft_05):.4f}, z0=1.0 kpc -> {np.interp(1.88, R_mod, soft_10):.4f}")

R_ha, V_ha, eV_ha = map(np.array, U["Ha"])
R_hi8, V_hi8, eV_hi8 = map(np.array, U["HI8"])
R_hi65, V_hi65, eV_hi65 = map(np.array, U["HI65"])
R_hi94, V_hi94, eV_hi94 = map(np.array, U["HI94"])
R_pv_pre, Vrot_pre = np.array(U["R_pv_pre"]), np.array(U["Vrot_pre"])
R_pv_post, Vrot_post = np.array(U["R_pv_post"]), np.array(U["Vrot_post"])
R_nc, A_tot, R_rat, A_rat = map(np.array, [U["R_nc"], U["A_tot"], U["R_rat"], U["A_rat"]])
R_zab, Vrot_zab, eV_zab = map(np.array, [U["R_zab"], U["Vrot_zab"], U["eV_zab"]])

Vad2_yuan = np.maximum(0.0, V_hi8**2 - np.interp(R_hi8, R_pv_post, Vrot_post)**2)
Vcirc_pre = np.sqrt(np.interp(R_hi8, R_pv_pre, Vrot_pre)**2 + Vad2_yuan)
Vcirc_zab = np.sqrt(Vrot_zab**2 + np.interp(R_zab, R_hi8, Vad2_yuan))

print(f"PV tangential-velocity subtraction bias (0.60-1.80 kpc): dV = {np.min(Vcirc_pre[2:8]-V_hi8[2:8]):+.2f} to {np.max(Vcirc_pre[2:8]-V_hi8[2:8]):+.2f} km/s (at r_fid=1.88: {np.interp(1.88, R_hi8, V_hi8):.2f} vs pre-sub {np.interp(1.88, R_hi8, Vcirc_pre):.2f} km/s)")
print(f"RESWRI non-circular motions: A_tot(0.60)={np.interp(0.60,R_nc,A_tot):.2f} km/s ({100*np.interp(0.60,R_rat,A_rat):.1f}%), A_tot(1.88)={np.interp(1.88,R_nc,A_tot):.2f} km/s ({100*np.interp(1.88,R_rat,A_rat):.1f}%), max={A_tot.max():.2f} km/s")

R_hi = np.concatenate([R_hi8, R_hi65, R_hi94]); eV_hi = np.concatenate([eV_hi8, eV_hi65, eV_hi94])
V_post = np.concatenate([V_hi8, V_hi65, V_hi94]); V_pre = np.concatenate([Vcirc_pre, V_hi65, V_hi94])
R_53 = np.concatenate([R_ha, R_hi]); V_53 = np.concatenate([V_ha, V_post]); eV_53 = np.concatenate([eV_ha, eV_hi])
A_hi = np.interp(R_hi, R_nc, A_tot, right=A_tot[-1]); eV_hi_nc = np.sqrt(eV_hi**2 + A_hi**2)
Re_u = 2.02; M_y = 10.0**8.31; M_w = 10.0**7.91

def audit_ugca(label, Rd, Vd, eVd, Vgc, Vsc, Mst):
    Vg = np.interp(Rd, R_mod, Vgc); Vs = np.interp(Rd, R_mod, Vsc); Vb = np.sqrt(Vg**2 + Vs**2)
    Vmax = float(np.max(Vd)); rfid = 2.0 * Vmax / 70.0; o = np.argsort(Rd)
    Vfid = float(np.interp(rfid, Rd[o], Vd[o]))
    Vbfid = float(np.sqrt(np.interp(rfid, R_mod, Vgc)**2 + np.interp(rfid, R_mod, Vsc)**2))
    er = Vfid / Vmax; eb = (Vbfid / Vfid)**2; edm = er * np.sqrt(max(0.0, 1.0 - eb))
    max_eb = float(np.max((Vb / Vd)**2)); logMs = np.log10(Mst)
    r_iso = minimize(lambda p: 1e12 if (p[0] < 10 or p[0] > 400 or p[1] < 0.1 or p[1] > 50)
                     else np.sum(((Vd - np.sqrt(Vb**2 + np.maximum(0.0, p[0]**2 * (1.0 - (p[1]/Rd)*np.arctan(Rd/p[1]))))) / eVd)**2),
                     [90.0, 4.0], method="Nelder-Mead")
    c2_iso = float(r_iso.fun / (len(Rd) - 2))
    def obj_nfw(p):
        M200 = 10**p[0]; c200 = 10**p[1]
        v2dm = G_KPC * M_nfw(Rd, M200, c200) / Rd
        return np.sum(((Vd - np.sqrt(Vb**2 + v2dm)) / eVd)**2) + ((p[1] - np.log10(dutton_maccio_c200(M200))) / 0.11)**2 + ((logMs - moster13_logMstar(M200)) / 0.25)**2
    r_nfw = differential_evolution(obj_nfw, [(9.5, 11.8), (0.5, 1.5)], seed=42, tol=1e-5, polish=True)
    c2_nfw = float(np.sum(((Vd - np.sqrt(Vb**2 + G_KPC * M_nfw(Rd, 10**r_nfw.x[0], 10**r_nfw.x[1]) / Rd)) / eVd)**2) / (len(Rd) - 2))
    def obj_r16(p):
        M200 = 10**p[0]; c200 = 10**p[1]
        v2dm = G_KPC * M_cnfw(Rd, M200, c200, 1.5 * Re_u, p[2]) / Rd
        return np.sum(((Vd - np.sqrt(Vb**2 + v2dm)) / eVd)**2) + ((p[1] - np.log10(dutton_maccio_c200(M200))) / 0.11)**2 + ((logMs - moster13_logMstar(M200)) / 0.25)**2
    r_r16 = differential_evolution(obj_r16, [(9.5, 11.8), (0.5, 1.5), (0.0, 1.0)], seed=42, tol=1e-5, polish=True)
    lm16, lc16, n16 = r_r16.x
    c2_r16 = float(np.sum(((Vd - np.sqrt(Vb**2 + G_KPC * M_cnfw(Rd, 10**lm16, 10**lc16, 1.5 * Re_u, n16) / Rd)) / eVd)**2) / (len(Rd) - 3))
    _, Et16 = exact_E_core(10**lm16, 10**lc16, 1.5 * Re_u, n16, R_mod, np.sqrt(Vgc**2 + Vsc**2))
    eps16 = 100.0 * Et16 / (E_SN_PER_MSUN_RE * Mst)
    def obj_n1(p):
        M200 = 10**p[0]; c200 = 10**p[1]
        v2dm = G_KPC * M_cnfw(Rd, M200, c200, p[2], 1.0) / Rd
        return np.sum(((Vd - np.sqrt(Vb**2 + v2dm)) / eVd)**2) + ((p[1] - np.log10(dutton_maccio_c200(M200))) / 0.11)**2 + ((logMs - moster13_logMstar(M200)) / 0.25)**2
    r_n1 = differential_evolution(obj_n1, [(9.5, 11.8), (0.5, 1.5), (0.3, 18.0)], seed=42, tol=1e-5, polish=True)
    lm1, lc1, rc1 = r_n1.x
    c2_n1 = float(np.sum(((Vd - np.sqrt(Vb**2 + G_KPC * M_cnfw(Rd, 10**lm1, 10**lc1, rc1, 1.0) / Rd)) / eVd)**2) / (len(Rd) - 3))
    dc1 = (lc1 - np.log10(dutton_maccio_c200(10**lm1))) / 0.11
    ds1 = (logMs - moster13_logMstar(10**lm1)) / 0.25
    _, Et1 = exact_E_core(10**lm1, 10**lc1, rc1, 1.0, R_mod, np.sqrt(Vgc**2 + Vsc**2))
    eps1 = 100.0 * Et1 / (E_SN_PER_MSUN_RE * Mst)
    print(f"  {label:40s} | er={er:.3f} eb={eb:.3f} edm={edm:.3f} (max={max_eb:.3f}) | ISO Rc={r_iso.x[1]:4.2f}({r_iso.x[1]/Re_u:.2f}Re,c2={c2_iso:4.2f}) | NFW c2={c2_nfw:5.2f} | cNFW1.5 n={n16:.2f} c2={c2_r16:4.2f} eps={eps16:4.2f}% | cNFW(n=1) rc={rc1:5.2f} dc={dc1:+.2f}s shmr={ds1:+.2f}s c2={c2_n1:4.2f} eps={eps1:5.2f}%")
    return dict(er=er, eb=eb, edm=edm, max_eb=max_eb, iso_rc=float(r_iso.x[1]), c2_iso=c2_iso, c2_nfw=c2_nfw, c2_r16=c2_r16, eps16=float(eps16), rc1=float(rc1), eps1=float(eps1))

print("\nComplete 2x2 Ablation Matrix for UGCA 320 (= DDO 161):")
res_A1 = audit_ugca("A1. Yuan post + thin + Y=0.5 (53p)",        R_53, V_53, eV_53, V_gas_y, V_star_y, M_y)
res_B1 = audit_ugca("B1. Yuan post + thick + WISE (53p)",       R_53, V_53, eV_53, V_gas_y*soft_10, V_star_y*np.sqrt(M_w/M_y), M_w)
res_C1 = audit_ugca("C1. Yuan PRE  + thin + Y=0.5 (46p)",        R_hi, V_pre, eV_hi, V_gas_y, V_star_y, M_y)
res_D1 = audit_ugca("D1. Yuan PRE  + thick + WISE (46p)",       R_hi, V_pre, eV_hi, V_gas_y*soft_10, V_star_y*np.sqrt(M_w/M_y), M_w)
res_D2 = audit_ugca("D2. Yuan PRE  + thick + WISE (eV+Atot)",   R_hi, V_pre, eV_hi_nc, V_gas_y*soft_10, V_star_y*np.sqrt(M_w/M_y), M_w)
res_E1 = audit_ugca("E1. Zabel TiRiFiC + thick + WISE (8p)",    R_zab, Vcirc_zab, eV_zab, V_gas_y*soft_10, V_star_y*np.sqrt(M_w/M_y), M_w)
res_F1 = audit_ugca("F1. Zabel TiRiFiC + thin + Y=0.5 (8p)",    R_zab, Vcirc_zab, eV_zab, V_gas_y, V_star_y, M_y)

assert abs(res_A1["c2_iso"] - 2.04) < 0.02 and res_A1["max_eb"] > 1.04 and res_A1["eps1"] > 12.0
assert res_B1["eps1"] > 22.0 and res_C1["max_eb"] < 0.65 and res_D1["c2_nfw"] < res_D1["c2_iso"]
assert res_D2["c2_r16"] < 0.85 and res_D2["eps16"] < 1.0
assert res_E1["eb"] < 0.37 and res_E1["edm"] > 0.35 and res_E1["iso_rc"] / Re_u < 1.55 and res_E1["eps16"] < 1.0

print("\nEmpirical 2D -> 3D shift vectors & slopes dlog(er)/dlog(eb) [pure inner-V error = -0.500]:")
shifts = [
    ("IC 2574 (SS20 -> MP26)",              (0.414, 0.289), (0.276, 0.382)),
    ("CVn I dwA (SS20 -> MP26)",            (0.851, 0.346), (0.575, 0.616)),
    ("DDO 87 (SS20 -> MP26)",               (0.046, 0.403), (0.103, 0.573)),
    ("NGC 5055 (SS20 -> MP26)",             (0.949, 0.978), (0.772, 0.960)),
    ("DDO 161 (SPARC -> Zabel+thick+WISE)", (0.606, 0.476), (res_E1["eb"], res_E1["er"])),
    ("UGCA 320 (Yuan post -> Zabel+thk+W)", (res_A1["eb"], res_A1["er"]), (res_E1["eb"], res_E1["er"])),
    ("UGCA 320 (Yuan post -> pre+thk+W)",   (res_A1["eb"], res_A1["er"]), (res_D1["eb"], res_D1["er"])),
]
for nm, (eb0, er0), (eb1, er1) in shifts:
    edm0 = er0 * np.sqrt(max(0, 1 - eb0)); edm1 = er1 * np.sqrt(max(0, 1 - eb1))
    slope = np.log10(er1 / er0) / np.log10(eb1 / eb0)
    print(f"  {nm:38s}: eb {eb0:.3f}->{eb1:.3f}, er {er0:.3f}->{er1:.3f}, edm {edm0:.3f}->{edm1:.3f} | slope={slope:+.3f}")

# ==============================================================================
# MODULE 4: VARIATIONAL SN-ENERGETICS THEOREM & 16-OUTLIER UNCERTAINTY AUDIT
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 4: VARIATIONAL SN-ENERGETICS THEOREM & 16-OUTLIER UNCERTAINTY AUDIT")
print("=" * 80)

# Multi-panel 64-pt Gauss-Legendre quadrature on u in [0, 50] (1e-14 accuracy, zero warnings)
_gl_x, _gl_w = np.polynomial.legendre.leggauss(64)
_edges = [0.0, 1e-4, 1e-2, 0.1, 0.5, 1.5, 4.0, 10.0, 25.0, 50.0]
_u_pts = np.concatenate([0.5 * (b - a) * _gl_x + 0.5 * (b + a) for a, b in zip(_edges[:-1], _edges[1:])])
_u_wts = np.concatenate([0.5 * (b - a) * _gl_w for a, b in zip(_edges[:-1], _edges[1:])])
_th_pts = np.tanh(_u_pts)
_ln_th_pts = np.log(_th_pts)
_u2_wts = (_u_pts**2) * _u_wts

def I_DM(n): return float(np.sum(_u2_wts * (1.0 - _th_pts**(2.0 * n))))
def dI_DM_dn(n): return float(np.sum(-2.0 * _u2_wts * (_th_pts**(2.0 * n)) * _ln_th_pts))
def I_bDM(n, p=2.0): return float(np.sum((_u_pts**p) * _u_wts * (1.0 - _th_pts**n)))
def dIb_dn(n, p=2.0): return float(np.sum(-(_u_pts**p) * _u_wts * (_th_pts**n) * _ln_th_pts))
def h_func(x): return -x * np.log(x) / ((1.0 - x**2) * np.arctanh(x))
def logPhi_DM(n, S): return np.log(I_DM(n)) - 3.0 * np.log(np.arctanh(S**(2.0 / n)))
def dlogPhi_DM(n, S): return (dI_DM_dn(n) / I_DM(n)) - (3.0 / n) * h_func(S**(2.0 / n))
def dlogPhi_bDM(n, S, p=2.0): return (dIb_dn(n, p) / I_bDM(n, p)) - ((p + 1.0) / n) * h_func(S**(2.0 / n))

I1 = I_DM(1.0); Ib1 = I_bDM(1.0, 2.0); dI0 = dI_DM_dn(0.0); dI1 = dI_DM_dn(1.0); dIb1 = dIb_dn(1.0, 2.0)
S_crit = brentq(lambda S: dlogPhi_DM(1.0, S), 0.90, 0.999, xtol=1e-14)
S_crit_b = brentq(lambda S: dlogPhi_bDM(1.0, S, 2.0), 0.90, 0.999, xtol=1e-14)
d2_at_crit = (dlogPhi_DM(1.0, S_crit) - dlogPhi_DM(1.0 - 1e-6, S_crit)) / 1e-6

# Verify strict monotonicity of Phi_DM and Phi_bDM on n in [1e-3, 1 - 1e-7] (including n in (0.99, 1.0)!)
n_dense = np.sort(np.unique(np.concatenate([
    np.geomspace(1e-3, 0.1, 40), np.linspace(0.1, 0.99, 100), 1.0 - np.geomspace(1e-7, 0.01, 50)
])))
max_d_dm = max(dlogPhi_DM(n, S_crit) for n in n_dense)
max_d_bdm = max(dlogPhi_bDM(n, S_crit_b, 2.0) for n in n_dense)
assert max_d_dm < 0.0 and max_d_bdm < 0.0 and d2_at_crit > 0.12

# Verify h'(x) < 0 across (1e-12, 1-1e-12)
xs_h = np.sort(np.unique(np.concatenate([np.geomspace(1e-12, 0.5, 400), 1.0 - np.geomspace(1e-12, 0.5, 400)])))
assert np.all(np.diff(h_func(xs_h)) < 0.0)

# Explicitly verify interior minimum n* < 1 for S > S_crit (including former S_glob = 0.972885)
res_above1 = minimize_scalar(lambda n: logPhi_DM(n, 0.972820) - logPhi_DM(1.0, 0.972820), bounds=(0.98, 1.0), method="bounded", options={"xatol": 1e-10})
res_above2 = minimize_scalar(lambda n: logPhi_DM(n, 0.972885) - logPhi_DM(1.0, 0.972885), bounds=(0.98, 1.0), method="bounded", options={"xatol": 1e-10})
assert res_above1.fun < 0.0 and 0.99 < res_above1.x < 1.0
assert res_above2.fun < 0.0 and 0.99 < res_above2.x < 1.0

print(f"Analytic constants: I_DM(1) = pi^2/12 = {I1:.10f} (err={abs(I1-np.pi**2/12):.2e})")
print(f"                    I_bDM(1,p=2) = (3/8)zeta(3) = {Ib1:.10f} (err={abs(Ib1-0.375*zeta(3)):.2e})")
print(f"                    I_DM'(0+) = pi^4/96 = {dI0:.10f} (err={abs(dI0-np.pi**4/96):.2e})")
print(f"Sharp variational n=1 iff thresholds (verified on n in [1e-3, 1-1e-7], d2lnPhi/dn2={d2_at_crit:+.4f}):")
print(f"  DM self-energy:  S_crit   = {S_crit:.6f} (max dlnPhi/dn on n<1 at S_crit = {max_d_dm:.3e})")
print(f"  Baryon-DM (p=2): S_crit_b = {S_crit_b:.6f} (max dlnPhib/dn on n<1 at S_crit_b = {max_d_bdm:.3e})")
print(f"  Above S_crit check: S=0.972820 -> n*={res_above1.x:.6f} (dlnPhi={res_above1.fun:+.3e}); S=0.972885 -> n*={res_above2.x:.6f} (dlnPhi={res_above2.fun:+.3e})")
assert abs(I1 - np.pi**2 / 12.0) < 1e-13 and abs(Ib1 - 0.375 * zeta(3)) < 1e-13 and abs(dI0 - np.pi**4 / 96.0) < 1e-13
assert abs(S_crit - 0.972809) < 1e-6 and abs(S_crit_b - 0.965180) < 1e-6

# Continuous self-consistent 2-eq frontier at Vmax=70 km/s
def sc_frontier_eps(eb, er, Vmax=70.0, dlogc_sig=0.0, f_gas=0.5, u_fid=1.5):
    if eb >= 1.0: return np.inf, np.inf
    rfid = 2.0 * Vmax / 70.0; R_d = rfid / u_fid
    f_enc = 1.0 - (1.0 + u_fid) * np.exp(-u_fid)
    M_bar_tot = (rfid * Vmax**2 / G_KPC) * eb * (er**2) / f_enc
    M_star = (1.0 - f_gas) * M_bar_tot
    v_dm_fid = Vmax * er * np.sqrt(1.0 - eb)
    def resid(logM):
        M200 = 10**logM; c200 = dutton_maccio_c200(M200) * 10**(0.11 * dlogc_sig)
        R200, rs, _ = nfw_params(M200, c200)
        s2 = (v_dm_fid**2) / (G_KPC * M_nfw(rfid, M200, c200) / rfid)
        r_scan = np.geomspace(rfid, min(R200, 10.0 * rs), 200)
        u_s = r_scan / R_d
        v2_b = G_KPC * M_bar_tot * (1.0 - (1.0 + u_s) * np.exp(-u_s)) / r_scan
        v2_dm = G_KPC * M_nfw(r_scan, M200, c200) / r_scan
        if s2 < 1.0: v2_dm = v2_dm * np.tanh(r_scan / (rfid / np.arctanh(s2)))
        return np.max(np.sqrt(v2_dm + v2_b)) - Vmax
    lgrid = np.linspace(9.0, 13.5, 91); vals = [resid(lm) for lm in lgrid]
    idx = [i for i in range(len(vals) - 1) if vals[i] <= 0 and vals[i + 1] >= 0]
    if not idx: return np.inf, np.inf
    logM = brentq(resid, lgrid[idx[0]], lgrid[idx[0] + 1])
    M200 = 10**logM; c200 = dutton_maccio_c200(M200) * 10**(0.11 * dlogc_sig)
    s2 = (v_dm_fid**2) / (G_KPC * M_nfw(rfid, M200, c200) / rfid)
    if s2 >= 1.0: return 0.0, 0.0
    rc = rfid / np.arctanh(s2); R200, rs, _ = nfw_params(M200, c200)
    r_g = np.geomspace(1e-4 * rs, R200, 1000)
    mn = M_nfw(r_g, M200, c200); mc = mn * np.tanh(r_g / rc)
    u_g = r_g / R_d; mbar = M_bar_tot * (1.0 - (1.0 + u_g) * np.exp(-u_g))
    dW_dm = -0.5 * np.trapezoid(G_KPC * (mc**2 - mn**2) / r_g**2, r_g) * ERG_PER_MSUN_KMS2
    dW_bd = -1.0 * np.trapezoid(G_KPC * mbar * (mc - mn) / r_g**2, r_g) * ERG_PER_MSUN_KMS2
    return 100.0 * 0.5 * (dW_dm + dW_bd) / (E_SN_PER_MSUN_RE * M_star), rc / rfid

print("\nSelf-consistent 2-eq continuous frontier eps_SN(<Re) [Vmax=70 km/s, u_fid=1.5, n=1]:")
for eb in [0.40, 0.60, 0.80]:
    for er in [0.45, 0.40, 0.35]:
        e20, r0 = sc_frontier_eps(eb, er, 70.0, 0.0, 0.20)
        e20_2s, _ = sc_frontier_eps(eb, er, 70.0, -2.0, 0.20)
        e85, _  = sc_frontier_eps(eb, er, 70.0, 0.0, 0.85)
        e85_2s, _ = sc_frontier_eps(eb, er, 70.0, -2.0, 0.85)
        print(f"  eb={eb:.2f}, er={er:.2f} (edm={er*np.sqrt(1-eb):.3f}, rc/rfid={r0:5.2f}): fg=0.20->{e20:5.1f}% (-2s:{e20_2s:5.1f}%) | fg=0.85->{e85:5.1f}% (-2s:{e85_2s:5.1f}%)")
        if abs(eb - 0.80) < 1e-6 and abs(er - 0.35) < 1e-6:
            assert e85 > 220.0 and e85_2s > 58.0 and abs(e20_2s - 11.0) < 0.2

# Self-consistent 2-eq solver with explicit physical classification
def solve_2eq_classified(R, Vbar, Vmax, Vfid, Mstar, dlogc_sig=0.0, n=1.0, nr=1000, rfid_override=None):
    rfid = (2.0 * Vmax / 70.0) if rfid_override is None else rfid_override
    if rfid > R[-1] or Vfid <= 0.0 or Vmax <= 0.0:
        return "unphys", np.nan, np.nan, np.nan, np.nan
    Vbfid = float(np.interp(rfid, R, Vbar))
    if Vbfid >= Vfid or float(np.max(Vbar)) >= Vmax:
        return "unphys", np.nan, np.nan, np.nan, np.nan
    v_dm_fid = np.sqrt(Vfid**2 - Vbfid**2)
    # Solid-body (constant-density core) ceiling for any monotonically non-increasing spherical DM halo
    v_sb_max = float(np.max(np.sqrt((v_dm_fid * R / rfid)**2 + Vbar**2)))
    if v_sb_max < Vmax:
        return "super_sb", np.nan, np.nan, np.nan, v_sb_max
    def resid(logM):
        M200 = 10.0**logM; c200 = dutton_maccio_c200(M200) * 10.0**(0.11 * dlogc_sig)
        s2 = (v_dm_fid**2) / (G_KPC * M_nfw(rfid, M200, c200) / rfid)
        v2_dm = G_KPC * M_nfw(R, M200, c200) / R
        if s2 < 1.0:
            v2_dm = v2_dm * (np.tanh(R / (rfid / np.arctanh(s2**(1.0 / n))))**n)
        return float(np.max(np.sqrt(v2_dm + Vbar**2))) - Vmax
    lgrid = np.linspace(8.0, 14.5, 66); vals = [resid(lm) for lm in lgrid]
    idx = [i for i in range(len(vals) - 1) if vals[i] <= 0.0 and vals[i + 1] >= 0.0]
    if not idx:
        return "unsolved", np.nan, np.nan, np.nan, v_sb_max
    logM = brentq(resid, lgrid[idx[0]], lgrid[idx[0] + 1], xtol=1e-6)
    M200 = 10.0**logM; c200 = dutton_maccio_c200(M200) * 10.0**(0.11 * dlogc_sig)
    s2 = (v_dm_fid**2) / (G_KPC * M_nfw(rfid, M200, c200) / rfid)
    if s2 >= 1.0:
        return "ok", 0.0, 0.0, logM, v_sb_max
    rc = rfid / np.arctanh(s2**(1.0 / n))
    _, Etot = exact_E_core(M200, c200, rc, n, R, Vbar, nr=nr)
    return "ok", rc, 100.0 * Etot / (E_SN_PER_MSUN_RE * Mstar), logM, v_sb_max

print("\nNominal SPARC 2-eq coreNFW(n=1) classification for all 16 resolved outliers (4 disjoint categories):")
out_sorted = sorted(out_dw, key=lambda x: x["edm"])
n_unp = n_sb = n_fin_gt10_m = n_fin_le10_m = n_fin_gt10_2 = n_fin_le10_2 = n_q1_gt10_2 = 0
finite_n1_opt_all = True
for d in out_sorted:
    st0, rc0, eps0, lm0, vsb = solve_2eq_classified(d["R"], d["Vbar"], d["Vmax"], d["Vfid"], d["Mstar"], 0.0, nr=1000)
    st2, rc2, eps2, lm2, _   = solve_2eq_classified(d["R"], d["Vbar"], d["Vmax"], d["Vfid"], d["Mstar"], -2.0, nr=1000)
    if st0 == "unphys":
        n_unp += 1
        print(f"  {d['g']:10s} Q={d['Q']} i={d['Inc']:2.0f} eb={d['eb']:.3f} edm={d['edm']:.3f} | UNPHYS(eb>=1): no non-negative DM profile (no energy computed)")
    elif st0 == "super_sb":
        n_sb += 1
        print(f"  {d['g']:10s} Q={d['Q']} i={d['Inc']:2.0f} eb={d['eb']:.3f} edm={d['edm']:.3f} | NOSOL(superSB): V_sb,max={vsb:5.2f} < Vmax={d['Vmax']:5.2f}+-{d['eVmax']:4.2f} km/s (ratio={vsb/d['Vmax']:.3f})")
    else:
        if eps0 > 10.0: n_fin_gt10_m += 1
        else: n_fin_le10_m += 1
        if eps2 > 10.0:
            n_fin_gt10_2 += 1
            if d["Q"] == 1: n_q1_gt10_2 += 1
        else: n_fin_le10_2 += 1
        # Verify finite-rc/rs optimality of n=1 over n in {0.6, 0.8, 0.95, 0.99}
        for nt in (0.6, 0.8, 0.95, 0.99):
            stn, _, epsn, _, _ = solve_2eq_classified(d["R"], d["Vbar"], d["Vmax"], d["Vfid"], d["Mstar"], 0.0, n=nt, nr=400)
            if stn == "ok" and epsn < eps0 - 1e-6:
                finite_n1_opt_all = False
        Re = d["Reff"]
        print(f"  {d['g']:10s} Q={d['Q']} i={d['Inc']:2.0f} eb={d['eb']:.3f} edm={d['edm']:.3f} | FINITE (Vsb/Vmax={vsb/d['Vmax']:.2f}) | med: lgM={lm0:5.2f} rc={rc0:5.2f}({rc0/Re:5.2f}Re) eps={eps0:7.2f}% | -2s: rc={rc2:5.2f}({rc2/Re:5.2f}Re) eps={eps2:6.2f}%")

print(f"Nominal breakdown (16 outliers): unphys(eb>=1)={n_unp}/16, noSol(superSB)={n_sb}/16, finite=12/16")
print(f"  Finite solutions (12): med c200 -> >10%={n_fin_gt10_m}/12, <=10%={n_fin_le10_m}/12 | -2s c200 -> >10%={n_fin_gt10_2}/12 (Q=1: {n_q1_gt10_2}/5), <=10%={n_fin_le10_2}/12")
print(f"  Finite-rc/rs n=1 optimality verified across all 12 solvable outliers: {finite_n1_opt_all}")
assert n_unp == 2 and n_sb == 2 and n_fin_gt10_m == 3 and n_fin_le10_m == 9 and n_fin_gt10_2 == 1 and n_fin_le10_2 == 11 and n_q1_gt10_2 == 0 and finite_n1_opt_all

# Explicit UGC08837 Vmax-target sensitivity check (Vmax = 48.0 +- 3.0 km/s, 6.25% error)
u88 = [d for d in out_sorted if d["g"] == "UGC08837"][0]
print("\nUGC08837 sensitivity (nominal Vmax=48.00+-3.00 km/s [6.25%], V_sb,max=49.42 km/s [1.030 Vmax]):")
for frac in (1.00, 0.95, 0.9375):
    Vt = u88["Vmax"] * frac
    _, rc_f0, e_f0, lm_f0, _ = solve_2eq_classified(u88["R"], u88["Vbar"], Vt, u88["Vfid"], u88["Mstar"], 0.0, nr=1000, rfid_override=u88["rfid"])
    _, rc_f2, e_f2, lm_f2, _ = solve_2eq_classified(u88["R"], u88["Vbar"], Vt, u88["Vfid"], u88["Mstar"], -2.0, nr=1000, rfid_override=u88["rfid"])
    _, rc_s2, e_s2, lm_s2, _ = solve_2eq_classified(u88["R"], u88["Vbar"], Vt, float(np.interp(2.0*Vt/70.0, u88["R"], u88["Vobs"])), u88["Mstar"], -2.0, nr=1000)
    print(f"  Vmax={Vt:5.2f} ({100*(frac-1):+5.2f}%): fixed-rfid med={e_f0:7.2f}%, -2s={e_f2:6.2f}% (lgM={lm_f2:5.2f}, rc={rc_f2:5.2f}) | self-cons rfid -2s={e_s2:6.2f}%")
    if abs(frac - 0.95) < 1e-6:
        assert 4.5 < e_f2 < 5.5 and 5.0 < e_s2 < 6.0

# Observational uncertainty propagation MC (N_MC=500) over (D, i, Vmax, Vfid, Y_d)
N_MC = 500
rng_mc = np.random.default_rng(2026)
cnt_m = {k: np.zeros(N_MC, int) for k in ("unphys", "super_sb", "fin_gt10", "fin_le10")}
cnt_2 = {k: np.zeros(N_MC, int) for k in ("unphys", "super_sb", "fin_gt10", "fin_le10")}
cnt_2_q1 = {k: np.zeros(N_MC, int) for k in ("unphys", "super_sb", "fin_gt10", "fin_le10")}
max_p_fin_gt10_2s = 0.0

print(f"\nCorrelated observational MC across all 16 outliers (N_MC={N_MC}: D, i, Vmax, Vfid, Yd[0.11 dex]):")
for d in out_sorted:
    stm_l, epsm_l, st2_l, eps2_l = [], [], [], []
    for k in range(N_MC):
        fD = np.clip(rng_mc.normal(1.0, d["eD"] / d["D"]), 0.3, 2.5)
        inc_d = np.clip(rng_mc.normal(d["Inc"], d["eInc"]), 20.0, 89.5)
        sin_fac = np.sin(np.radians(d["Inc"])) / np.sin(np.radians(inc_d))
        Yd = 0.5 * 10.0**(rng_mc.normal(0.0, 0.11))
        Vmaxd = max(2.0, (d["Vmax"] + rng_mc.normal(0.0, d["eVmax"])) * sin_fac)
        rfidd = 2.0 * Vmaxd / 70.0
        Rd = d["R"] * fD
        v_base = float(np.interp(rfidd, Rd, d["Vobs"]))
        ev_base = float(np.interp(rfidd, Rd, d["eV"]))
        Vfidd = max(0.5, (v_base + rng_mc.normal(0.0, ev_base)) * sin_fac)
        Vb2 = (np.sign(d["Vgas"])*d["Vgas"]**2 + Yd*np.sign(d["Vdisk"])*d["Vdisk"]**2 + 0.7*np.sign(d["Vbul"])*d["Vbul"]**2) * fD
        Vbard = np.sqrt(np.maximum(0.0, Vb2))
        Mstard = d["Mstar"] * (fD**2) * (Yd / 0.5)
        stm, _, epsm, _, _ = solve_2eq_classified(Rd, Vbard, Vmaxd, Vfidd, Mstard, 0.0, nr=400)
        st2, _, eps2, _, _ = solve_2eq_classified(Rd, Vbard, Vmaxd, Vfidd, Mstard, -2.0, nr=400)
        stm_l.append(stm); epsm_l.append(epsm); st2_l.append(st2); eps2_l.append(eps2)
        for cnt, st, ep in ((cnt_m, stm, epsm), (cnt_2, st2, eps2)):
            if st == "unphys": cnt["unphys"][k] += 1
            elif st in ("super_sb", "unsolved"): cnt["super_sb"][k] += 1
            elif ep > 10.0: cnt["fin_gt10"][k] += 1
            else: cnt["fin_le10"][k] += 1
        if d["Q"] == 1:
            if st2 == "unphys": cnt_2_q1["unphys"][k] += 1
            elif st2 in ("super_sb", "unsolved"): cnt_2_q1["super_sb"][k] += 1
            elif eps2 > 10.0: cnt_2_q1["fin_gt10"][k] += 1
            else: cnt_2_q1["fin_le10"][k] += 1
    p_u = float(np.mean([s == "unphys" for s in stm_l]))
    p_s = float(np.mean([s in ("super_sb", "unsolved") for s in stm_l]))
    p_gm = float(np.mean([s == "ok" and e > 10.0 for s, e in zip(stm_l, epsm_l)]))
    p_lm = float(np.mean([s == "ok" and e <= 10.0 for s, e in zip(stm_l, epsm_l)]))
    p_g2 = float(np.mean([s == "ok" and e > 10.0 for s, e in zip(st2_l, eps2_l)]))
    p_l2 = float(np.mean([s == "ok" and e <= 10.0 for s, e in zip(st2_l, eps2_l)]))
    max_p_fin_gt10_2s = max(max_p_fin_gt10_2s, p_g2)
    e2_fin = np.array([e for s, e in zip(st2_l, eps2_l) if s == "ok"])
    if len(e2_fin) >= 25:
        q_str = f"{np.median(e2_fin):5.1f}% [{np.percentile(e2_fin,16):4.1f}-{np.percentile(e2_fin,84):5.1f}]"
    else:
        q_str = "  n/a (<5% finite)"
    print(f"  {d['g']:10s} Q={d['Q']} | P(unp)={p_u:.2f} P(sb)={p_s:.2f} | med: >10%={p_gm:.2f} <=10%={p_lm:.2f} | -2s: >10%={p_g2:.2f} <=10%={p_l2:.2f} | eps_-2s|fin={q_str}")

def fmt_cnt(a):
    return f"{np.median(a):.0f} [{np.percentile(a,16):.0f}-{np.percentile(a,84):.0f}] ({a.mean():.2f}+-{a.std():.2f})"
print("MC population counts (median [16-84%], mean+-SD):")
print(f"  MED c200 (16): unphys={fmt_cnt(cnt_m['unphys'])} | superSB={fmt_cnt(cnt_m['super_sb'])} | fin>10%={fmt_cnt(cnt_m['fin_gt10'])} | fin<=10%={fmt_cnt(cnt_m['fin_le10'])}")
print(f"  -2s c200 (16): unphys={fmt_cnt(cnt_2['unphys'])} | superSB={fmt_cnt(cnt_2['super_sb'])} | fin>10%={fmt_cnt(cnt_2['fin_gt10'])} | fin<=10%={fmt_cnt(cnt_2['fin_le10'])}")
print(f"  -2s Q=1  ( 5): unphys={fmt_cnt(cnt_2_q1['unphys'])} | superSB={fmt_cnt(cnt_2_q1['super_sb'])} | fin>10%={fmt_cnt(cnt_2_q1['fin_gt10'])} | fin<=10%={fmt_cnt(cnt_2_q1['fin_le10'])}")
assert max_p_fin_gt10_2s < 0.50 and np.median(cnt_2["fin_gt10"]) <= 2.0

# ==============================================================================
# MODULE 5: 12-CELL (6-CELL x Q1/Q23) FULL-PLANE JOINT LIKELIHOOD (N_rep = 500)
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 5: 12-CELL (6-CELL x Q1/Q23) FULL-PLANE JOINT LIKELIHOOD (N_rep=500)")
print("=" * 80)

GL_X, GL_W = np.polynomial.legendre.leggauss(32)
GL_U = 0.5 * (GL_X + 1.0); GL_WU = 0.5 * GL_W
def dc14_abg(X):
    X = np.clip(X, -4.1, -1.3)
    alpha = 2.94 - np.log10((10.0**(X + 2.33))**(-1.08) + (10.0**(X + 2.33))**(2.29))
    beta  = 4.23 + 1.34 * X + 0.26 * X**2
    gamma = -0.06 + np.log10((10.0**(X + 2.56))**(-0.68) + 10.0**(X + 2.56))
    return alpha, beta, gamma
def dc14_int(y, a, b, g):
    y = np.asarray(y, float); y1 = np.minimum(y, 1.0); p = (b - g) / a
    I1 = np.sum(GL_WU * 2.0 * (y1[..., None]**(3.0 - g)) * (GL_U**(5.0 - 2.0*g)) / (1.0 + (y1[..., None]*(GL_U**2))**a)**p, axis=-1)
    m = y > 1.0; I2 = np.zeros_like(y)
    if np.any(m):
        ly = np.log(y[m]); t2 = np.exp(ly[..., None] * GL_U)
        I2[m] = np.sum(GL_WU * ly[..., None] * (t2**(3.0 - g)) / (1.0 + t2**a)**p, axis=-1)
    return I1 + I2
def V2_dc14(r, M200, c200_nfw, Mstar):
    X = np.log10(Mstar / M200); a, b, g = dc14_abg(X)
    c_dc = c200_nfw * (1.0 + 3e-5 * np.exp(3.4 * (np.clip(X, -4.5, -1.3) + 4.5)))
    R200 = (3.0 * M200 / (4.0 * np.pi * 200.0 * RHO_CRIT))**(1.0 / 3.0)
    rs = (R200 / c_dc) / (((2.0 - g) / (b - 2.0))**(1.0 / a))
    return G_KPC * (M200 * dc14_int(r / rs, a, b, g) / dc14_int(R200 / rs, a, b, g)) / r

# Exponential thick-disk softening lookup table
y_tab = np.geomspace(0.05, 15.0, 60); q_tab = np.linspace(0.0, 0.5, 21)
u_t = np.linspace(1e-4, 40.0, 4000); du_t = u_t[1] - u_t[0]; wu_t = np.ones_like(u_t) * du_t; wu_t[0] *= 0.5; wu_t[-1] *= 0.5
base_t = u_t / (1.0 + u_t**2)**1.5; J1_t = j1(y_tab[:, None] * u_t[None, :]); win_t = np.exp(-(u_t / 34.0)**8)
v0_t = J1_t @ (base_t * win_t * wu_t); S_tab = np.ones((len(q_tab), len(y_tab)))
for iq, qv in enumerate(q_tab):
    if qv > 0: S_tab[iq] = np.clip((J1_t @ (base_t / (1.0 + u_t * qv) * win_t * wu_t)) / np.maximum(1e-12, v0_t), 0.2, 1.1)
def get_thick(yv, qv): return np.interp(yv, y_tab, S_tab[np.clip(int(round(qv / (q_tab[1] - q_tab[0]))), 0, len(q_tab) - 1)])

obs_q1 = np.array([d["Q"] == 1 for d in dwarfs])
def classify_cells(eb, er, q1_m):
    edm = er * np.sqrt(np.maximum(0.0, 1.0 - eb))
    c_unp = (eb > 1.0); c_r2 = (~c_unp) & (edm < 0.38) & (er < 0.45)
    c_r1 = (~c_unp) & (edm < 0.38) & (er >= 0.45) & (er < 0.65)
    c_fl = (~c_unp) & (~c_r1) & (~c_r2) & (er >= 0.75) & (eb < 0.40)
    c_fh = (~c_unp) & (~c_r1) & (~c_r2) & (er >= 0.75) & (eb >= 0.40)
    c_bk = (~c_unp) & (~c_r1) & (~c_r2) & (~c_fl) & (~c_fh)
    ms = [c_fl, c_fh, c_bk, c_r1, c_r2, c_unp]
    c6 = np.array([m.sum() for m in ms], float)
    c12 = np.array([np.sum(m & q1_m) for m in ms] + [np.sum(m & (~q1_m)) for m in ms], float)
    return c6, c12, (edm < 0.38) & (er < 0.65), (er < 0.55) & (eb > 0.40), (er < 0.45) & (eb > 0.40)

obs_6, obs_12, obs_out, obs_box, obs_r2 = classify_cells(dw_eb, dw_er, obs_q1)
obs_q1_out, obs_q23_out = int(np.sum(obs_out & obs_q1)), int(np.sum(obs_out & (~obs_q1)))
assert obs_6.astype(int).tolist() == [24, 6, 44, 7, 7, 2]
assert obs_12.astype(int).tolist() == [16, 4, 28, 3, 2, 0, 8, 2, 16, 4, 5, 2]
print(f"Observed 12-cell: Q1={obs_12[:6].astype(int).tolist()}, Q23={obs_12[6:].astype(int).tolist()} | Out=16 (Q1=5, Q23=11)")

def feat_2d(eb, er): return np.column_stack([np.log10(np.clip(eb, 0.05, 5.0)), er])
OBS_F = feat_2d(dw_eb, dw_er)
D_OO = np.sqrt(np.sum((OBS_F[:, None, :] - OBS_F[None, :, :])**2, axis=-1)).mean()
def pdev(O, E):
    Es = np.maximum(0.05, E)
    return float(2.0 * np.sum(np.where(O > 0, O * np.log(np.maximum(O, 1e-30) / Es), 0.0) - (O - Es)))

def cal_M200(d, mode, n_mean, rc_fac, q_mean):
    R = d["R"]; soft = get_thick(R / d["Rg"], q_mean) if q_mean > 0 else np.ones_like(R)
    Vb2 = np.sign(d["Vgas"])*d["Vgas"]**2*soft + 0.5*np.sign(d["Vdisk"])*d["Vdisk"]**2 + 0.7*np.sign(d["Vbul"])*d["Vbul"]**2
    rc = rc_fac * d["Reff"]
    def f(lm):
        M200 = 10**lm; c200 = dutton_maccio_c200(M200)
        if mode == "NFW": v2 = G_KPC * M_nfw(R, M200, c200) / R
        elif mode == "coreNFW": v2 = G_KPC * M_nfw(R, M200, c200) * (np.tanh(R / rc)**n_mean) / R
        else: v2 = V2_dc14(R, M200, c200, d["Mstar"])
        return np.max(np.sqrt(np.maximum(1.0, Vb2 + v2))) - d["Vmax"]
    try: return 10**brentq(f, 8.5, 13.2)
    except ValueError: return 10**10.5

def run_scen(name, mode, n_dist="zero", rc_fac=1.50, thick=False, omit_ad=False,
             Anc1=0.0, Anc2=0.0, dis1=0.0, dis2=0.0, n_rep=500, seed=2026):
    rng = np.random.default_rng(seed)
    n_mean = {"zero": 0.0, "U01": 0.5, "U051": 0.75, "bimodal40": 0.40}[n_dist]
    M_cal = [cal_M200(d, mode, n_mean, rc_fac, 0.275 if thick else 0.0) for d in dwarfs]
    c6_a = np.zeros((n_rep, 6)); c12_a = np.zeros((n_rep, 12))
    ot = np.zeros(n_rep); o1 = np.zeros(n_rep); o2 = np.zeros(n_rep); bx = np.zeros(n_rep); r2 = np.zeros(n_rep)
    ebp, erp = [], []
    for rep in range(n_rep):
        ebr = np.empty(90); err = np.empty(90)
        for i, d in enumerate(dwarfs):
            M200 = M_cal[i]; c200 = dutton_maccio_c200(M200) * 10**(rng.normal(0.0, 0.11)); R = d["R"]
            soft = get_thick(R / d["Rg"], rng.uniform(0.15, 0.40)) if thick else np.ones_like(R)
            Yd = 0.5 * 10**(rng.normal(0.0, 0.11))
            Vb2 = np.sign(d["Vgas"])*d["Vgas"]**2*soft + Yd*np.sign(d["Vdisk"])*d["Vdisk"]**2 + 0.7*np.sign(d["Vbul"])*d["Vbul"]**2
            if mode == "NFW": v2 = G_KPC * M_nfw(R, M200, c200) / R
            elif mode == "coreNFW":
                nv = rng.uniform(0, 1) if n_dist == "U01" else (rng.uniform(0.5, 1) if n_dist == "U051" else (rng.uniform(0.7, 1) if rng.random() < 0.40 else rng.uniform(0, 0.25)))
                v2 = G_KPC * M_nfw(R, M200, c200) * (np.tanh(R / (rc_fac * d["Reff"]))**nv) / R
            else: v2 = V2_dc14(R, M200, c200, d["Mstar"] * (Yd / 0.5))
            Vt = np.sqrt(np.maximum(1.0, Vb2 + v2))
            if omit_ad and (not d["has_ad"]):
                sig = np.clip(rng.normal(8.0, 2.0), 3.0, 15.0)
                Vt = np.sqrt(np.maximum(1.0, Vt**2 - (sig**2) * (R / d["Rg"])))
            isq1 = (d["Q"] == 1)
            da = dis1 if isq1 else dis2
            if da > 0: Vt = Vt * (1.0 - da * np.exp(-(R / (2.0 * d["rfid"]))**2))
            Anc = Anc1 if isq1 else Anc2
            if Anc > 0: Vt = np.maximum(1.0, Vt - Anc * np.cos(2.0 * rng.uniform(0.0, np.pi)) * np.exp(-R**2 / (8.0 * d["rfid"]**2)))
            Df = np.clip(rng.normal(1.0, d["eD"] / d["D"]), 0.4, 2.0)
            io = np.clip(rng.normal(d["Inc"], d["eInc"]), 20.0, 89.5)
            Vm = np.maximum(1.0, Vt * (np.sin(np.radians(d["Inc"])) / np.sin(np.radians(io))) + rng.normal(0.0, d["eV"]))
            Ro = R * Df
            Vb2o = (np.sign(d["Vgas"])*d["Vgas"]**2 + 0.5*np.sign(d["Vdisk"])*d["Vdisk"]**2 + 0.7*np.sign(d["Vbul"])*d["Vbul"]**2) * Df
            Vbo = np.sign(Vb2o) * np.sqrt(np.abs(Vb2o))
            Vmx = np.max(Vm); rfm = 2.0 * Vmx / 70.0
            vf = np.interp(rfm, Ro, Vm); vbf = np.interp(rfm, Ro, Vbo)
            err[i] = vf / Vmx; ebr[i] = np.sign(vbf) * (vbf / vf)**2
        c6, c12, io_, ib_, ir_ = classify_cells(ebr, err, obs_q1)
        c6_a[rep] = c6; c12_a[rep] = c12; ot[rep] = io_.sum(); o1[rep] = np.sum(io_ & obs_q1); o2[rep] = np.sum(io_ & (~obs_q1))
        bx[rep] = ib_.sum(); r2[rep] = ir_.sum()
        if rep < 20: ebp.append(ebr); erp.append(err)
    E6 = c6_a.mean(axis=0); E12 = c12_a.mean(axis=0); Eq = np.array([o1.mean(), o2.mean()])
    g6 = pdev(obs_6, E6); g12 = pdev(obs_12, E12)
    gq = pdev(np.array([obs_q1_out, obs_q23_out], float), Eq)
    p6 = float(np.mean([pdev(c6_a[r], E6) >= g6 for r in range(n_rep)]))
    pq = float(np.mean([pdev(np.array([o1[r], o2[r]]), Eq) >= gq for r in range(n_rep)]))
    p12 = float(np.mean([pdev(c12_a[r], E12) >= g12 for r in range(n_rep)]))
    Ms = feat_2d(np.concatenate(ebp), np.concatenate(erp))[:900]
    e2d = float(2.0 * np.sqrt(np.sum((OBS_F[:, None, :] - Ms[None, :, :])**2, axis=-1)).mean() - D_OO - np.sqrt(np.sum((Ms[:, None, :] - Ms[None, :, :])**2, axis=-1)).mean())
    print(f"  {name:25s} | Out={ot.mean():4.1f}+-{ot.std():3.1f} (Q1={o1.mean():4.1f},Q23={o2.mean():4.1f}) Box={bx.mean():4.1f} R2={r2.mean():3.1f} >1={E6[5]:3.1f} FLo={E6[0]:4.1f} | G2_6={g6:5.2f}({p6:.3f}) G2_Q={gq:5.2f}({pq:.3f}) G2_12={g12:5.2f}({p12:.3f}) E2D={e2d:.4f}")
    return dict(g6=g6, p6=p6, gq=gq, pq=pq, g12=g12, p12=p12, e2d=e2d, q1=float(o1.mean()), q23=float(o2.mean()))

scens = [
    ("1a. NFW_sym_only",          dict(mode="NFW")),
    ("1b. NFW_thAD_nc10_unif",    dict(mode="NFW", thick=True, omit_ad=True, Anc1=10.0, Anc2=10.0)),
    ("1c. NFW_thAD_Qstrat_d15",   dict(mode="NFW", thick=True, omit_ad=True, Anc1=3.0, Anc2=10.0, dis2=0.15)),
    ("1d. NFW_extreme_unif_d15",  dict(mode="NFW", thick=True, omit_ad=True, Anc1=10.0, Anc2=10.0, dis1=0.15, dis2=0.15)),
    ("2a. cNFW175_sym_only",      dict(mode="coreNFW", n_dist="U051", rc_fac=1.75)),
    ("2b. cNFW175_thAD_noNC",     dict(mode="coreNFW", n_dist="U051", rc_fac=1.75, thick=True, omit_ad=True)),
    ("2c. DC14_sym_only",         dict(mode="DC14")),
    ("2d. DC14_thAD_noNC",        dict(mode="DC14", thick=True, omit_ad=True)),
    ("3a. cNFW_U01_sym_only",     dict(mode="coreNFW", n_dist="U01", rc_fac=1.50)),
    ("3b. cNFW_U01_thAD_nc10u",   dict(mode="coreNFW", n_dist="U01", rc_fac=1.50, thick=True, omit_ad=True, Anc1=10.0, Anc2=10.0)),
    ("3c. DC14_thAD_nc8_unif",    dict(mode="DC14", thick=True, omit_ad=True, Anc1=8.0, Anc2=8.0)),
    ("4a. cNFW_U01_Qstrat_2_9d",  dict(mode="coreNFW", n_dist="U01", rc_fac=1.50, thick=True, omit_ad=True, Anc1=2.0, Anc2=9.0, dis2=0.12)),
    ("4b. cNFW_bi40_Qstrat_2_9d", dict(mode="coreNFW", n_dist="bimodal40", rc_fac=1.50, thick=True, omit_ad=True, Anc1=2.0, Anc2=9.0, dis2=0.12)),
    ("4c. DC14_Qstrat_2_9d",      dict(mode="DC14", thick=True, omit_ad=True, Anc1=2.0, Anc2=9.0, dis2=0.12)),
]
out_s = {nm: run_scen(nm, **kw) for nm, kw in scens}

pass_p12 = [nm for nm, r in out_s.items() if r["p12"] > 0.05]
rej_p12  = [nm for nm, r in out_s.items() if r["p12"] <= 0.05]
pass_all3 = [nm for nm, r in out_s.items() if r["p6"] > 0.05 and r["pq"] > 0.05 and r["p12"] > 0.05]
print(f"\nModel-selection summary across 14 scenarios (alpha=0.05):")
print(f"  Pass omnibus p_12 > 0.05 ({len(pass_p12)}/14): " + ", ".join(nm.split(".")[0] for nm in pass_p12))
print(f"  Rejected at p_12 <= 0.05 ({len(rej_p12)}/14): " + ", ".join(nm.split(".")[0] for nm in rej_p12))
print(f"  Pass all three p_6, p_Q, p_12 > 0.05 ({len(pass_all3)}/14): " + ", ".join(nm.split(".")[0] for nm in pass_all3))

# Key statistical assertions across all 14 scenarios
assert len(pass_p12) == 9 and len(rej_p12) == 5 and len(pass_all3) == 4
assert out_s["1a. NFW_sym_only"]["p12"] < 0.005 and out_s["1b. NFW_thAD_nc10_unif"]["p12"] < 0.005
assert out_s["1d. NFW_extreme_unif_d15"]["p6"] > 0.20 and out_s["1d. NFW_extreme_unif_d15"]["p12"] > 0.10
assert out_s["2a. cNFW175_sym_only"]["p12"] < 0.05 and out_s["2b. cNFW175_thAD_noNC"]["p12"] < 0.05
assert out_s["2c. DC14_sym_only"]["g6"] < 1.0 and out_s["2c. DC14_sym_only"]["p12"] > 0.15 and out_s["2c. DC14_sym_only"]["pq"] < 0.02
assert out_s["3a. cNFW_U01_sym_only"]["p12"] < 0.05 and out_s["3b. cNFW_U01_thAD_nc10u"]["p12"] > 0.35
assert out_s["4b. cNFW_bi40_Qstrat_2_9d"]["g12"] < 6.0 and out_s["4b. cNFW_bi40_Qstrat_2_9d"]["p12"] > 0.70 and out_s["4b. cNFW_bi40_Qstrat_2_9d"]["gq"] < 1.5
assert out_s["4a. cNFW_U01_Qstrat_2_9d"]["g12"] < 6.5 and out_s["4a. cNFW_U01_Qstrat_2_9d"]["p12"] > 0.65

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f}s.")
