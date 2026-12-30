#!/usr/bin/env python3
"""
Self-contained numerical verification script for PC-007859 (PC-7859):
"Intermediate-density behavior of the two-flavor color-superconducting gap"

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Reproduces every theorem check, perturbative/Eliashberg/Bessel-RG audit number,
and QCD-vacuum-calibrated renormalized QMD result reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import j0, j1, y0, y1
from scipy.optimize import root, brentq
from scipy.interpolate import CubicSpline

t0 = time.perf_counter()

# Fundamental QCD constants for N_c = 3, N_f = 2
Nc = 3.0
Nf = 2.0
CF = (Nc**2 - 1.0) / (2.0 * Nc)                      # 4/3
beta0 = (11.0 * Nc - 2.0 * Nf) / 3.0                 # 29/3
beta1 = 34.0 * Nc**2 / 3.0 - (10.0 * Nc / 3.0 + 2.0 * CF) * Nf  # 230/3
c_fm_g1 = np.sqrt(2.0) / 3.0 + 5.0 * np.sqrt(2.0) * np.pi / 8.0  # FM (2411.03781) O(g) coeff in gamma_1
c_ggb_g1 = 1.09                                      # GGB (2403.18010) O(g^2) coeff in gamma_1


def g_1loop(Q, Lam):
    L = np.log((Q / Lam) ** 2)
    return np.sqrt(16.0 * np.pi**2 / (beta0 * L))


def g_2loop(Q, Lam):
    L = np.log((Q / Lam) ** 2)
    a_s = (4.0 * np.pi / (beta0 * L)) * (1.0 - (beta1 / beta0**2) * np.log(L) / L)
    return np.sqrt(4.0 * np.pi * a_s)


# ==============================================================================
# SECTION 1: ALL-ORDERS THERMODYNAMIC IDENTITIES & INTEGRAL OBSTRUCTION
# ==============================================================================
print("=" * 78)
print("SECTION 1: ALL-ORDERS THERMODYNAMIC IDENTITIES & INTEGRAL OBSTRUCTION (THEOREMS 1A/1B)")
print("=" * 78)

# 1A. Verify all-orders identity for FM Eq. (22) normal-phase drag and gap bracket,
#     plus all-orders dual sign criteria for c_s^2 and trace anomaly T.
mus_1 = np.geomspace(0.4, 3.0, 600)
lm_1 = np.log(mus_1)
gs_1 = g_2loop(2.0 * mus_1, 0.34)
g0_1 = 1.0 - gs_1**2 / (2.0 * np.pi**2)
g1_1 = 2.0 + c_ggb_g1 * gs_1**2
Pn_1 = (mus_1**4 / (2.0 * np.pi**2)) * g0_1
cs_Pn1 = CubicSpline(lm_1, Pn_1)
nn_1 = cs_Pn1(lm_1, 1) / mus_1
en_1 = mus_1 * nn_1 - Pn_1
Tn_1 = 1.0 / 3.0 - Pn_1 / en_1
cs2n_1 = nn_1 / CubicSpline(lm_1, nn_1)(lm_1, 1)

# Check FM Eq. (22) normal-phase drag error (5/36 vs exact 4/36 = 1/9 at O(g^4)):
mu_drag = np.geomspace(5.0, 1e6, 400)
lm_d = np.log(mu_drag)
g_d = g_1loop(2.0 * mu_drag, 0.265)
g0_d = 1.0 - g_d**2 / (2.0 * np.pi**2)
# Exact 1-loop analytical derivatives of gamma_0(mu) = 1 - g^2/(2*pi^2):
#   d(g^2)/d(ln mu) = -2*K*g^4 with K = beta0/(16*pi^2)
K_d = beta0 / (16.0 * np.pi**2)
dg0_dlm = (K_d / np.pi**2) * g_d**4                                     # mu * gamma_0'
d2g0_dlm = -4.0 * K_d * g_d**2 * dg0_dlm                                # d(mu*gamma_0')/d(ln mu) = mu*g0' + mu^2*g0''
mu2_g0pp = d2g0_dlm - dg0_dlm                                           # mu^2 * gamma_0''
# Independent numerical check via log-pressure spline:
lnPn_d = 4.0 * lm_d + np.log(g0_d / (2.0 * np.pi**2))
cs_lnPn = CubicSpline(lm_d, lnPn_d)
ln_n_d = lnPn_d - lm_d + np.log(cs_lnPn(lm_d, 1))
cs2n_d = 1.0 / CubicSpline(lm_d, ln_n_d)(lm_d, 1)
exact_drag = -(5.0 * dg0_dlm + mu2_g0pp) / (3.0 * (12.0 * g0_d + 8.0 * dg0_dlm + mu2_g0pp))
fm_drag = -(5.0 / 36.0) * dg0_dlm
corr_drag = -(1.0 / 9.0) * dg0_dlm
idx10 = np.argmin(np.abs(mu_drag - 10.0))
idx_hi = np.argmin(np.abs(mu_drag - 1e5))
ratio_fm_10 = fm_drag[idx10] / (cs2n_d[idx10] - 1.0 / 3.0)
ratio_corr_10 = corr_drag[idx10] / (cs2n_d[idx10] - 1.0 / 3.0)
ratio_fm_hi = fm_drag[idx_hi] / (cs2n_d[idx_hi] - 1.0 / 3.0)
ratio_corr_hi = corr_drag[idx_hi] / (cs2n_d[idx_hi] - 1.0 / 3.0)
exact_id_err = np.max(np.abs(exact_drag[5:-5] - (cs2n_d[5:-5] - 1.0 / 3.0)))
print(f"Normal-phase drag check (1-loop, Lam=0.265, X=2):")
print(f"  All-orders formula max |err| = {exact_id_err:.2e}")
print(f"  At mu=10 GeV:  FM -(5/36)mu*g0'/full = {ratio_fm_10:.5f}, Corrected -(1/9)mu*g0'/full = {ratio_corr_10:.5f}")
print(f"  At mu=1e5 GeV: FM -(5/36)mu*g0'/full = {ratio_fm_hi:.5f}, Corrected -(1/9)mu*g0'/full = {ratio_corr_hi:.5f}")
assert exact_id_err < 1e-8
assert abs(ratio_fm_hi - 1.25) < 0.02 and abs(ratio_corr_hi - 1.0) < 0.02

# Check exact bracket identity: 2*(D/mu)^2 - (D/mu)*D' - (D')^2 - D*D'' == (D/mu)^2 * [2(1-sig^2) - kap]
# on an arbitrary smooth non-power-law gap using direct finite differences in mu!
def D_fn_test(m):
    lm = np.log(m)
    return 0.05 * np.exp(-0.7 * lm + 0.35 * lm**2 + 0.12 * np.sin(2.0 * lm))
D_test = D_fn_test(mus_1)
sig_t = -0.7 + 0.70 * lm_1 + 0.24 * np.cos(2.0 * lm_1)
kap_t = 0.70 - 0.48 * np.sin(2.0 * lm_1)
h_m = 1e-4 * mus_1
Dp_t = (D_fn_test(mus_1 + h_m) - D_fn_test(mus_1 - h_m)) / (2.0 * h_m)
Dpp_t = (D_fn_test(mus_1 + h_m) - 2.0 * D_test + D_fn_test(mus_1 - h_m)) / (h_m**2)
lhs_br = 2.0 * (D_test / mus_1)**2 - (D_test / mus_1) * Dp_t - Dp_t**2 - D_test * Dpp_t
rhs_br = (D_test / mus_1)**2 * (2.0 * (1.0 - sig_t**2) - kap_t)
max_id_err = np.max(np.abs(lhs_br - rhs_br) / (D_test / mus_1)**2)
print(f"Log-coordinate bracket identity max error (scaled by (D/mu)^2) = {max_id_err:.2e}")
assert max_id_err < 1e-6

# Verify Theorem 1B exact all-orders integral obstruction bounds
def P_norm_NLO_2lp(mu):
    g = g_2loop(2.0 * mu, 0.34)
    return (mu**4 / (2.0 * np.pi**2)) * (1.0 - g**2 / (2.0 * np.pi**2))

def integral_bound(muL, muH, Pn_fn, sQ_H, g1_L=2.0, g1_H=2.0):
    h = 1e-4 * muH
    nH = (Pn_fn(muH + h) - Pn_fn(muH - h)) / (2.0 * h)
    R = (Pn_fn(muH) - Pn_fn(muL)) / (muH * nH)
    qmax = (muH / muL)**2 * (1.0 - (2.0 + sQ_H) * R)
    dmax = np.sqrt(max(0.0, qmax) * (g1_H / g1_L))
    return R, qmax, dmax

print("\nTheorem 1B sharp upper bounds on Delta(mu_L)/Delta(mu_H) if c_s^2 >= c_{s,norm}^2 on [mu_L, mu_H]:")
print(f"{'Interval [GeV]':>15} {'sQ(mu_H)':>9} {'R_conf':>8} {'D_L/D_H(conf)':>14} {'R_NLO':>8} {'D_L/D_H(const)':>15} {'D_L/D_H(GGB)':>13}")
for muL, muH in [(0.5, 2.0), (0.6, 2.0), (0.6, 3.0), (0.8, 3.0)]:
    gL = g_2loop(2.0 * muL, 0.34)
    gH = g_2loop(2.0 * muH, 0.34)
    g1L = 2.0 + c_ggb_g1 * gL**2
    g1H = 2.0 + c_ggb_g1 * gH**2
    for sQH in [0.0, -0.5, -1.0]:
        Rc, _, dc = integral_bound(muL, muH, lambda m: m**4 / (2.0 * np.pi**2), sQH)
        Rn, _, dn_c = integral_bound(muL, muH, P_norm_NLO_2lp, sQH, 2.0, 2.0)
        _, _, dn_g = integral_bound(muL, muH, P_norm_NLO_2lp, sQH, g1L, g1H)
        print(f"[{muL:3.1f}, {muH:3.1f}]      {sQH:+8.1f}  {Rc:8.5f} {dc:14.3f} {Rn:8.5f} {dn_c:15.3f} {dn_g:13.3f}")

# Verify exact extremal Q(mu) = A*mu^2 + B/mu^2 achieves c_s^2 == 1/3 identically for conformal P_norm!
A_ex, B_ex = 0.02, 0.05
Q_ext = A_ex * mus_1**2 + B_ex / mus_1**2
P_ext = mus_1**4 / (2.0 * np.pi**2) + (mus_1**2 / (2.0 * np.pi**2)) * Q_ext
n_ext = CubicSpline(mus_1, P_ext)(mus_1, 1)
cs2_ext = n_ext / (mus_1 * CubicSpline(mus_1, n_ext)(mus_1, 1))
max_ext_err = np.max(np.abs(cs2_ext[5:-5] - 1.0 / 3.0))
print(f"\nExtremal Q(mu)=A*mu^2+B/mu^2 saturation check: max |cs2 - 1/3| = {max_ext_err:.2e}")
assert max_ext_err < 1e-7

# Verify exact dual all-orders identities & dip-before-peak decoupling on smooth Scenario B bridges
print("\nConcrete Scenario B smooth tanh bridges (Delta_H=10 MeV -> Delta_L=200 MeV, NLO+GGB):")
for w in [0.25, 0.40, 0.60]:
    lnD = 0.5 * (np.log(0.200) + np.log(0.010)) - 0.5 * (np.log(0.200) - np.log(0.010)) * np.tanh((lm_1 - np.log(1.1)) / w)
    D_b = np.exp(lnD)
    Pg_b = (mus_1**2 / (2.0 * np.pi**2)) * g1_1 * (D_b**2)
    Pt_b = Pn_1 + Pg_b
    nt_b = CubicSpline(lm_1, Pt_b)(lm_1, 1) / mus_1
    et_b = mus_1 * nt_b - Pt_b
    Tt_b = 1.0 / 3.0 - Pt_b / et_b
    cs2t_b = nt_b / CubicSpline(lm_1, nt_b)(lm_1, 1)
    dcs2_b = cs2t_b - cs2n_1
    dT_b = Tt_b - Tn_1
    ng_b = nt_b - nn_1
    d_ng_nn = CubicSpline(lm_1, ng_b / nn_1)(lm_1, 1)
    d_Pg_Pn = CubicSpline(lm_1, Pg_b / Pn_1)(lm_1, 1)
    assert np.all(dcs2_b * (-d_ng_nn) >= -1e-16)
    assert np.all(dT_b * (+d_Pg_Pn) >= -1e-16)
    assert dT_b.max() < 0.0 and dcs2_b.min() < 0.0
    imin = np.argmin(dcs2_b)
    imax = np.argmax(cs2t_b)
    print(f"  w={w:.2f}: min dcs2={dcs2_b[imin]:+.5f} (cs2={cs2t_b[imin]:.4f}) at mu={mus_1[imin]:.3f} GeV; "
          f"peak cs2={cs2t_b[imax]:.4f} at mu={mus_1[imax]:.3f} GeV; max dT={dT_b.max():+.2e} (<0 everywhere)")


# ==============================================================================
# SECTION 2: PERTURBATIVE, ELIASHBERG (2411.03781), AND BESSEL-RG (2508.19728) AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: PERTURBATIVE / ELIASHBERG (2411.03781) / BESSEL-RG (2508.19728) AUDIT")
print("=" * 78)

# 2A. Exact closed-form Son/PR/BLR theorem (N_f=2, 1-loop running)
K_1lp = beta0 / (16.0 * np.pi**2)
A_son = 3.0 * np.pi**2 / np.sqrt(2.0)
B_son = 5.0
g_star = A_son / (2.0 * B_son)
sig_min_son = 1.0 - K_1lp * A_son**2 / (4.0 * B_son)
assert abs(sig_min_son - (1.0 - 87.0 * np.pi**2 / 640.0)) < 1e-14
gs_a = np.linspace(0.01, 4.0, 20000)
sig_a = 1.0 - K_1lp * A_son * gs_a + K_1lp * B_son * gs_a**2
kap_a = (K_1lp**2) * (gs_a**3) * (A_son - 2.0 * B_son * gs_a)
br_a = 2.0 * (1.0 - sig_a**2) - kap_a
# Local minimum in intermediate coupling region g in [0.5, 4.0]
mask_int = gs_a >= 0.5
br_int_min = br_a[mask_int].min()
g_int_min = gs_a[mask_int][np.argmin(br_a[mask_int])]
print("2A. Analytical Son/PR/BLR (J=0, 1-loop Nf=2):")
print(f"  Global min sigma = 1 - 87*pi^2/640 = {sig_min_son:.6f} > -1 at g* = {g_star:.6f}")
print(f"  Bracket [2(1-sig^2)-kap] > 0 for all g > 0; local min on g>=0.5 is {br_int_min:+.5f} at g={g_int_min:.4f}")
assert sig_min_son > -1.0 and br_a.min() > 0.0

# 2B. Exact Eliashberg g -> 0 audit: FM Eq. (20) (p_Z=2) vs Wang-Rischke (p_Z=1)
def solve_eliashberg(g, p_Z=1, nu_max_mode="b", A_mult=None, clamp_Z=True, n_pts=100):
    mD_bar = np.sqrt(Nf / (2.0 * np.pi**2)) * g
    b_val = 256.0 * (np.pi**4) * (g ** (-5))
    D_noZ = 2.0 * b_val * np.exp(-3.0 * np.pi**2 / (np.sqrt(2.0) * g))
    if nu_max_mode == "b":
        nu_max = b_val
    elif nu_max_mode == "mu":
        nu_max = 1.0
    elif nu_max_mode == "AmD":
        nu_max = A_mult * mD_bar
    else:
        raise ValueError(nu_max_mode)

    ln_D0 = np.log(max(D_noZ * 0.05, 1e-300))
    t_min = min(ln_D0 - 10.0, np.log(nu_max) - 24.0)
    t_max = np.log(nu_max)
    xg, wg = np.polynomial.legendre.leggauss(n_pts)
    t = 0.5 * (t_max + t_min) + 0.5 * (t_max - t_min) * xg
    dt = 0.5 * (t_max - t_min) * wg
    nu = np.exp(t)

    invZ = 1.0 + (g**2 * CF / (24.0 * np.pi**2)) * np.log(np.pi * mD_bar**2 / (4.0 * nu**2))
    if clamp_Z:
        invZ = np.maximum(invZ, 1.0)
    if np.any(invZ <= 0.0):
        return np.nan, D_noZ
    Z = 1.0 / invZ

    diff = np.abs(nu[:, None] - nu[None, :])
    np.fill_diagonal(diff, nu * dt / (2.0 * np.e))
    Kmat = (g**2 / (18.0 * np.pi**2)) * 0.5 * (np.log(b_val / diff) + np.log(b_val / (nu[:, None] + nu[None, :])))
    Zfac = np.ones_like(nu) if p_Z == 0 else (Z ** p_Z)
    W = Kmat * (nu * dt * Zfac)[None, :]

    D = np.full_like(nu, max(D_noZ * 0.15, 1e-250))
    for _ in range(1200):
        D_new = W @ (D / np.sqrt(nu**2 + D**2))
        if np.max(np.abs(D_new - D)) / (np.max(np.abs(D_new)) + 1e-300) < 1e-12:
            D = D_new
            break
        D = 0.6 * D_new + 0.4 * D
    return D[0], D_noZ


def analyze_pert_curve(mus, Ds, gs, gamma1_mode="const"):
    lm = np.log(mus)
    cs_D = CubicSpline(lm, np.log(Ds))
    sig = cs_D(lm, 1)
    kap = cs_D(lm, 2)
    g0 = 1.0 - gs**2 / (2.0 * np.pi**2)
    if gamma1_mode == "const":
        g1 = np.full_like(gs, 2.0)
    elif gamma1_mode == "FM":
        g1 = 2.0 + c_fm_g1 * gs
    elif gamma1_mode == "GGB":
        g1 = 2.0 + c_ggb_g1 * gs**2
    else:
        raise ValueError(gamma1_mode)
    Pn = (mus**4 / (2.0 * np.pi**2)) * g0
    Pg = (mus**2 / (2.0 * np.pi**2)) * g1 * (Ds**2)
    nn = CubicSpline(lm, Pn)(lm, 1) / mus
    cs2n = nn / CubicSpline(lm, nn)(lm, 1)
    nt = CubicSpline(lm, Pn + Pg)(lm, 1) / mus
    cs2t = nt / CubicSpline(lm, nt)(lm, 1)
    dcs2 = cs2t - cs2n
    cs_g1 = CubicSpline(lm, np.log(g1))
    sQ = 2.0 * sig + cs_g1(lm, 1)
    kQ = 2.0 * kap + cs_g1(lm, 2)
    d0 = 1.0 / 3.0 - cs2n
    br_ex = (4.0 - sQ**2 - kQ) + 3.0 * d0 * ((2.0 + sQ) * (1.0 + sQ) + kQ)
    neg = np.where(dcs2 < 0.0)[0]
    if len(neg) > 0:
        ic = neg[-1]
        if ic < len(mus) - 1:
            lm_f = brentq(lambda x: float(CubicSpline(lm, dcs2)(x)), lm[ic], lm[ic + 1])
        else:
            lm_f = lm[ic]
        return dict(flipped=True, mu_flip=np.exp(lm_f),
                    sig_flip=float(cs_D(lm_f, 1)), kap_flip=float(cs_D(lm_f, 2)),
                    min_dcs2=float(dcs2.min()), min_br=float(br_ex.min()))
    return dict(flipped=False, mu_flip=np.nan, sig_flip=np.nan, kap_flip=np.nan,
                min_dcs2=float(dcs2.min()), min_br=float(br_ex.min()), min_sig=float(sig.min()))


wr_exact = np.exp(-(4.0 + np.pi**2) / 8.0)
wr_sq = np.exp(-(4.0 + np.pi**2) / 4.0)
print(f"\n2B. Eliashberg g->0 limit: WR exp(-(4+pi^2)/8)={wr_exact:.6f}, FM Z^2 exp(-(4+pi^2)/4)={wr_sq:.6f} (ratio={wr_exact/wr_sq:.4f}):")
for gv in [0.40, 0.25, 0.15, 0.10]:
    d0, dn = solve_eliashberg(gv, p_Z=0, n_pts=110)
    d1, _ = solve_eliashberg(gv, p_Z=1, n_pts=110)
    d2, _ = solve_eliashberg(gv, p_Z=2, n_pts=110)
    print(f"  g={gv:.2f}: D/D_noZ -> noZ={d0/dn:.5f}, p_Z=1 (WR)={d1/dn:.5f}, p_Z=2 (FM)={d2/dn:.5f}")

g_3TeV = g_1loop(3000.0, 0.2)
A_p1 = np.exp(brentq(
    lambda lA: solve_eliashberg(g_3TeV, p_Z=1, nu_max_mode="AmD", A_mult=np.exp(lA), clamp_Z=True, n_pts=100)[0]
    / solve_eliashberg(g_3TeV, p_Z=1, nu_max_mode="AmD", A_mult=np.exp(lA), clamp_Z=True, n_pts=100)[1] - wr_exact,
    np.log(2.0), np.log(20.0), xtol=1e-6))
A_p2 = np.exp(brentq(
    lambda lA: solve_eliashberg(g_3TeV, p_Z=2, nu_max_mode="AmD", A_mult=np.exp(lA), clamp_Z=False, n_pts=100)[0]
    / solve_eliashberg(g_3TeV, p_Z=2, nu_max_mode="AmD", A_mult=np.exp(lA), clamp_Z=False, n_pts=100)[1] - wr_exact,
    np.log(30.0), np.log(200.0), xtol=1e-6))
mD_3TeV = np.sqrt(Nf / (2.0 * np.pi**2)) * g_3TeV
print(f"  3 TeV matching (1-loop, Lam=0.2, X=1, g={g_3TeV:.5f}):")
print(f"    Corrected WR (p_Z=1, clamped):   A = {A_p1:6.3f} (A*mD/mu = {A_p1*mD_3TeV:.3f})")
print(f"    FM Eq.(20)   (p_Z=2, unclamped): A = {A_p2:6.3f} (A*mD/mu = {A_p2*mD_3TeV:.3f})")
assert 65.0 < A_p2 < 71.0 and 7.5 < A_p1 < 9.0

mus_el = np.geomspace(0.65, 10.0, 45)
for run_lbl, g_fn, Lam, X in [
    ("FM 1-loop (Lam=0.20, X=1)", g_1loop, 0.2, 1.0),
    ("Fujimoto 2-loop (Lam=0.34, X=2)", g_2loop, 0.34, 2.0),
]:
    print(f"  Eliashberg scan on {run_lbl}:")
    gs_el = g_fn(X * mus_el, Lam)
    for lbl, kw in [
        ("FM Eq.(20) pZ=2, unclamped, A=67.69", dict(p_Z=2, nu_max_mode="AmD", A_mult=A_p2, clamp_Z=False)),
        ("WR pZ=1, clamped, A=8.30",          dict(p_Z=1, nu_max_mode="AmD", A_mult=A_p1, clamp_Z=True)),
        ("WR pZ=1, clamped, nu_max=b",        dict(p_Z=1, nu_max_mode="b",   clamp_Z=True)),
    ]:
        Ds_el = np.array([m * solve_eliashberg(g, n_pts=95, **kw)[0] for m, g in zip(mus_el, gs_el)])
        D1 = float(np.exp(CubicSpline(np.log(mus_el), np.log(Ds_el))(np.log(1.0)))) * 1e3
        D2 = float(np.exp(CubicSpline(np.log(mus_el), np.log(Ds_el))(np.log(2.0)))) * 1e3
        r_c = analyze_pert_curve(mus_el, Ds_el, gs_el, "const")
        r_f = analyze_pert_curve(mus_el, Ds_el, gs_el, "FM")
        r_g = analyze_pert_curve(mus_el, Ds_el, gs_el, "GGB")
        def fmt(r):
            return f"mu_flip={r['mu_flip']:.3f} (sig={r['sig_flip']:+.3f}, kap={r['kap_flip']:+.3f})" if r["flipped"] else f"NO FLIP (min_br={r['min_br']:+.2f})"
        print(f"    {lbl:36s} D(1,2GeV)=({D1:5.2f},{D2:5.2f}) MeV | const: {fmt(r_c)} | FM: {fmt(r_f)} | GGB: {fmt(r_g)}")

# 2C. Fujimoto (2508.19728) unexpanded Bessel RG root Y(t_BCS) = 0 [Eq. (111)] vs asymptotic Eq. (117)
def fujimoto_gap(g, channel="1S0"):
    OmE = g / (2.0 * np.pi)
    if channel == "1S0":
        a, b = 0.5, 1.0 / 6.0
        l = np.log(((1.0 + OmE**(-2)) ** 0.5) * (1.0 + (4.0 / np.pi) * OmE**(-3)))
    else:
        a, b = 0.5, 1.0 / 9.0
        l = np.log(((1.0 + OmE**(-2)) ** 1.5) * (1.0 + (4.0 / np.pi) * OmE**(-3)))
    c = 36.0 * a * b
    gbar = g / (18.0 * np.pi * np.sqrt(a * b))
    x0 = 1.0 / gbar
    z = 0.5 * (c * l - 1.0) * gbar
    t_as = np.pi / (c * gbar) + (1.0 + 0.25 * np.pi**2) / c - l
    A_c = c * gbar * l * j0(x0) - 2.0 * j1(x0)
    B_c = c * gbar * l * y0(x0) - 2.0 * y1(x0)
    def calY(u):
        return A_c * y0(u) - B_c * j0(u)
    u_prev, v_prev = x0, calY(x0)
    u_curr = x0 + 0.02
    while u_curr < x0 + 4.0:
        v_curr = calY(u_curr)
        if v_prev * v_curr <= 0.0:
            u_r = brentq(calY, u_prev, u_curr, xtol=1e-13)
            break
        u_prev, v_prev = u_curr, v_curr
        u_curr += 0.02
    t_ex = ((gbar * u_r)**2 - 1.0) / (c * gbar**2)
    return 2.0 * OmE * np.exp(-t_ex), 2.0 * OmE * np.exp(-t_as), z, t_ex, t_as

print("\n2C. Fujimoto (2508.19728) Unexpanded Bessel RG root Y(t_BCS)=0 [Eq.(111)] vs Asymptotic Eq.(117):")
mus_f = np.geomspace(0.65, 20.0, 200)
for run_lbl, g_fn, Lam, X in [
    ("Fujimoto 2-loop (Lam=0.34, X=2)", g_2loop, 0.34, 2.0),
    ("Fujimoto 2-loop (Lam=0.34, X=1)", g_2loop, 0.34, 1.0),
    ("GGB 1-loop (Lam=0.265, X=2)",     g_1loop, 0.265, 2.0),
]:
    print(f"  Baseline: {run_lbl}")
    gs_f = g_fn(X * mus_f, Lam)
    for ch in ["1S0", "J0"]:
        pts_str = []
        for mc in [1.0, 2.0, 1000.0]:
            g = g_fn(X * mc, Lam)
            De, Da, z, _, _ = fujimoto_gap(g, ch)
            pts_str.append(f"mu={mc:g}GeV(z={z:.3f}, D_ex={mc*De*1e3:.3f}, D_as={mc*Da*1e3:.3f}MeV, ex/as={De/Da:.3f})")
        print(f"    {ch:3s}: " + "; ".join(pts_str))
        De_a = np.array([m * fujimoto_gap(g, ch)[0] for m, g in zip(mus_f, gs_f)])
        Da_a = np.array([m * fujimoto_gap(g, ch)[1] for m, g in zip(mus_f, gs_f)])
        for kind, Darr in [("Unexp Bessel", De_a), ("Asymp Eq.117", Da_a)]:
            rc = analyze_pert_curve(mus_f, Darr, gs_f, "const")
            rf = analyze_pert_curve(mus_f, Darr, gs_f, "FM")
            rg = analyze_pert_curve(mus_f, Darr, gs_f, "GGB")
            def fmt2(r):
                return f"{r['mu_flip']:.3f}GeV(s={r['sig_flip']:+.3f},k={r['kap_flip']:+.3f})" if r["flipped"] else f"NONE(s_min={r['min_sig']:+.3f})"
            print(f"      {kind}: const={fmt2(rc)} | FM={fmt2(rf)} | GGB={fmt2(rg)}")


# ==============================================================================
# SECTION 3: QCD-VACUUM-CALIBRATED RENORMALIZED QMD (2606.23772 -> 2505.22542)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: QCD-VACUUM-CALIBRATED RENORMALIZED QMD (2606.23772 -> 2505.22542)")
print("=" * 78)

GL_X, GL_W = np.polynomial.legendre.leggauss(96)

def L_ren_and_derivs(mq, Dg, mu, M, mult_max=60.0):
    """Renormalized quark loop L_ren (2505.22542 Eq. (23)) and analytical partials."""
    S = max(mu, M, abs(mq), abs(Dg), 100.0)
    pc = np.sqrt(max(0.0, mu * mu - mq * mq))
    Pmax = mult_max * S
    pts = [0.0]
    if pc > 1e-6:
        pts.append(pc)
    for k in [0.4, 1.2, 3.0, 8.0, 20.0, mult_max]:
        v = k * S
        if all(abs(v - u) > 1e-4 * S for u in pts):
            pts.append(v)
    pts = sorted(pts)
    M2, m2, D2, mu2 = M * M, mq * mq, Dg * Dg, mu * mu

    def integrands(p):
        p2 = p * p
        ev2 = p2 + M2
        ev = np.sqrt(ev2)
        ev3 = ev2 * ev
        ev5 = ev3 * ev2
        eq = np.sqrt(p2 + m2)
        Ep = np.sqrt((eq + mu) ** 2 + D2)
        Em = np.sqrt((eq - mu) ** 2 + D2)
        in_fs = mu > eq
        # Safe denominators for unused outside-FS branch when Dg=0 and mu>eq
        den_m = np.where(in_fs, 1.0, Em + eq - mu)
        Em_out = np.where(in_fs, 1.0, Em)

        f0_out = (0.75 * m2 * (2 * p2 + 3 * M2) / ev3 - 3.0 * m2 / (eq + p) - 0.375 * m2 * m2 / ev3
                  + 0.5 * D2 * p2 * (2 * p2 + 5 * M2) / ev5 - D2 / (Ep + eq + mu) - D2 / den_m
                  + (D2 * mu2 - 0.25 * D2 * D2) / ev3 - 0.5 * D2 * m2 * (p2 - 2 * M2) / ev5)
        f0_in = (3.0 * p + (D2 * mu2 - 0.25 * D2 * D2 - 0.375 * m2 * m2) / ev3
                 + (0.5 * D2 * p2 * (2 * p2 + 5 * M2) - 0.5 * D2 * m2 * (p2 - 2 * M2)) / ev5
                 + 0.75 * m2 * (2 * p2 + 3 * M2) / ev3 - Ep - Em - mu)
        f0 = np.where(in_fs, f0_in, f0_out)

        fm_out = mq * (3.0 * (m2 - M2) / (ev * eq * (ev + eq)) + 1.5 * (M2 - m2) / ev3
                       - D2 * (p2 - 2 * M2) / ev5
                       + (D2 / eq) * (1.0 / (Ep * (Ep + eq + mu)) + 1.0 / (Em_out * den_m)))
        fm_in = (-1.5 * m2 * mq / ev3 - D2 * mq * (p2 - 2 * M2) / ev5 + 1.5 * mq * (2 * p2 + 3 * M2) / ev3
                 - ((eq + mu) / Ep) * (mq / eq) - ((eq - mu) / Em) * (mq / eq))
        fm = np.where(in_fs, fm_in, fm_out)

        fD_out = Dg * ((Ep * Ep - ev2) / (ev * Ep * (Ep + ev)) + (Em * Em - ev2) / (ev * Em_out * (Em_out + ev))
                       + (M2 + 2 * mu2 - D2) / ev3 - 3.0 * M2 * M2 / ev5 - m2 * (p2 - 2 * M2) / ev5)
        fD_in = (2.0 * Dg * mu2 / ev3 - D2 * Dg / ev3 + Dg * p2 * (2 * p2 + 5 * M2) / ev5
                 - Dg * m2 * (p2 - 2 * M2) / ev5 - Dg / Ep - Dg / Em)
        fD = np.where(in_fs, fD_in, fD_out)

        fmu_out = 2.0 * D2 * mu / ev3 + D2 * (1.0 / (Ep * (Ep + eq + mu)) - 1.0 / (Em_out * den_m))
        fmu_in = 2.0 * D2 * mu / ev3 - (eq + mu) / Ep + (eq - mu) / Em - 1.0
        fmu = np.where(in_fs, fmu_in, fmu_out)

        w = (2.0 / np.pi**2) * p2
        return np.vstack([w * f0, w * fm, w * fD, w * fmu])

    res = np.zeros(4)
    for a, b in zip(pts[:-1], pts[1:]):
        mid = 0.5 * (a + b)
        half = 0.5 * (b - a)
        x = mid + half * GL_X
        res += half * (integrands(x) @ GL_W)

    c5 = (-15.0 / 8.0 * M2**2 * D2 + 9.0 / 4.0 * M2 * D2 * m2 - 9.0 / 16.0 * M2**2 * m2
          - 1.5 * M2 * (D2 * mu2 - 0.25 * D2**2 - 0.375 * m2**2)
          - (3.0 / 16.0 * m2**3 + 3.0 / 8.0 * D2 * m2**2 - 1.5 * m2 * (D2 * mu2 - 0.25 * D2**2)
             + D2 * mu2**2 - 1.5 * D2**2 * mu2 + 0.125 * D2**3))
    dc5_dm = (4.5 * M2 * D2 * mq - 1.125 * M2**2 * mq + 2.25 * M2 * m2 * mq
              - (1.125 * m2**2 * mq + 1.5 * D2 * m2 * mq - 3.0 * mq * (D2 * mu2 - 0.25 * D2**2)))
    dc5_dD = (-3.75 * M2**2 * Dg + 4.5 * M2 * m2 * Dg - 1.5 * M2 * (2.0 * Dg * mu2 - D2 * Dg)
              - (0.75 * m2**2 * Dg - 1.5 * m2 * (2.0 * Dg * mu2 - D2 * Dg)
                 + 2.0 * Dg * mu2**2 - 6.0 * D2 * Dg * mu2 + 0.75 * D2**2 * Dg))
    dc5_dmu = -3.0 * M2 * D2 * mu - (-3.0 * m2 * D2 * mu + 4.0 * D2 * mu2 * mu - 3.0 * D2**2 * mu)
    fac = 1.0 / (np.pi**2 * Pmax**2)
    return res[0] + c5 * fac, res[1] + dc5_dm * fac, res[2] + dc5_dD * fac, res[3] + dc5_dmu * fac


# Verify quadrature vs closed-form Eq. (54) of 2505.22542 at mq=0
Ln_chk, _, dLD_chk, dLmu_chk = L_ren_and_derivs(0.0, 250.0, 500.0, 350.0)
Lex_chk = (1.0 / (8.0 * np.pi**2)) * (3 * 250.0**4 - 12 * 250.0**2 * 350.0**2 - 4 * 500.0**4
          + 4 * 250.0**2 * (250.0**2 - 4 * 500.0**2) * np.log(350.0 / 250.0))
dLD_ex = (250.0 / np.pi**2) * (250.0**2 + 2 * 500.0**2 - 3 * 350.0**2 + 2 * (250.0**2 - 2 * 500.0**2) * np.log(350.0 / 250.0))
dLmu_ex = -(2 * 500.0**3 / np.pi**2) - (4 * 250.0**2 * 500.0 / np.pi**2) * np.log(350.0 / 250.0)
print(f"Quadrature check vs 2505.22542 Eq.(54): relerr L={abs(Ln_chk-Lex_chk)/abs(Lex_chk):.2e}, "
      f"dL/dDg={abs(dLD_chk-dLD_ex)/abs(dLD_ex):.2e}, dL/dmu={abs(dLmu_chk-dLmu_ex)/abs(dLmu_ex):.2e}")
assert abs(Ln_chk - Lex_chk) / abs(Lex_chk) < 1e-7
assert abs(dLmu_chk - dLmu_ex) / abs(dLmu_ex) < 1e-7


def make_qmd(fpi, gphi, gD, msig2, mD2, lmix, lD, Zt, c_val):
    mq_vac = gphi * fpi
    a2_sig = -msig2 / 4.0 + 3.0 * c_val / (4.0 * fpi)
    a4_sig = -c_val / (8.0 * fpi**3) + msig2 / (8.0 * fpi**2)
    a2_D = mD2 - 0.5 * lmix * fpi**2
    Da = mq_vac * np.exp(-0.5 + 2.0 * np.pi**2 * Zt / gD**2)
    mD_eff2_sig0 = a2_D - (3.0 * gD**2 / (2.0 * np.pi**2)) * mq_vac**2

    def C_chiral(Dg):
        Del = Dg / gD
        return (-2 * np.pi**2 * mD2 + 3 * gD**2 * mq_vac**2 + np.pi**2 * fpi**2 * lmix
                - 4 * np.pi**2 * lD * Del**2 - Dg**2 * gD**2 * (1.0 + 2.0 * np.log(mq_vac / Dg)))

    def C_chiral_logderiv(Dg):
        return -2.0 * Dg**2 * (4 * np.pi**2 * lD / gD**2 + 2.0 * gD**2 * np.log(mq_vac / Dg))

    def chiral_exact(mu):
        Ca = C_chiral(Da)
        def f_eq(Dg):
            return C_chiral(Dg) - 4.0 * gD**2 * mu**2 * np.log(Dg / Da)
        if Ca > 0:
            lo = Da * (1.0 + 1e-10)
            hi = Da * 1.0005
            while f_eq(hi) > 0 and hi < 650.0:
                hi *= 1.05
            if f_eq(hi) > 0:
                return None
            Dg = brentq(f_eq, lo, hi, xtol=1e-12)
        else:
            hi = Da * (1.0 - 1e-10)
            lo = Da * 0.5
            while f_eq(lo) < 0 and lo > 1.0:
                lo *= 0.5
            if f_eq(lo) < 0:
                return None
            Dg = brentq(f_eq, lo, hi, xtol=1e-12)
        x = np.log(Dg / Da)
        C = C_chiral(Dg)
        Cp = C_chiral_logderiv(Dg)
        sig = -2.0 * x / (1.0 - x * Cp / C)
        cs2 = (mu**2 + Dg**2 * (1.0 - 2.0 * x)) / (3.0 * mu**2 + Dg**2 * (1.0 - 2.0 * x - 4.0 * x * sig))
        return Dg, x, sig, cs2

    def eval_all(sig, Del, mu):
        mq = gphi * abs(sig)
        Dg = gD * abs(Del)
        L, dLm, dLD, dLmu = L_ren_and_derivs(mq, Dg, mu, mq_vac)
        U = lD * Del**4 + a2_sig * sig**2 + a4_sig * sig**4 + 0.5 * lmix * sig**2 * Del**2 + a2_D * Del**2
        om = U - c_val * sig - 4.0 * Zt * Del**2 * mu**2 + L
        gs = 2 * a2_sig * sig + 4 * a4_sig * sig**3 + lmix * sig * Del**2 - c_val + gphi * np.sign(sig) * dLm
        gDel = 4 * lD * Del**3 + lmix * sig**2 * Del + 2 * a2_D * Del - 8.0 * Zt * Del * mu**2 + gD * np.sign(Del) * dLD
        nq = 8.0 * Zt * Del**2 * mu - dLmu
        return om, gs, gDel, nq

    om_vac = eval_all(fpi, 0.0, 0.0)[0]
    scale_g = max(abs(c_val), gD**2 * Da**2)

    def solve_2sc(mu, guess):
        sol = root(lambda x: np.array(eval_all(x[0], x[1], mu)[1:3]) / scale_g, guess, method="hybr", tol=1e-10)
        s, d = sol.x
        if s > 0 and d > 1e-4:
            om, gs, gDel, nq = eval_all(s, d, mu)
            if abs(gs) / scale_g < 1e-8 and abs(gDel) / scale_g < 1e-8:
                hs = max(1e-4, 1e-5 * s)
                hd = max(1e-4, 1e-5 * d)
                _, gsp, gdp, _ = eval_all(s + hs, d, mu)
                _, gsm, gdm, _ = eval_all(s - hs, d, mu)
                _, _, gddp, _ = eval_all(s, d + hd, mu)
                _, _, gddm, _ = eval_all(s, d - hd, mu)
                Hss = (gsp - gsm) / (2.0 * hs)
                Hsd = (gdp - gdm) / (2.0 * hs)
                Hdd = (gddp - gddm) / (2.0 * hd)
                if Hss > 0 and (Hss * Hdd - Hsd * Hsd) > 0:
                    return s, d, om, nq
        return None

    def solve_chi(mu, s_guess=None):
        sg = fpi if s_guess is None else s_guess
        sol = root(lambda x: [eval_all(x[0], 0.0, mu)[1] / scale_g], [sg], method="hybr", tol=1e-10)
        s = abs(sol.x[0])
        om, _, _, nq = eval_all(s, 0.0, mu)
        return s, 0.0, om, nq

    return dict(eval_all=eval_all, om_vac=om_vac, Da=Da, C_chiral=C_chiral, chiral_exact=chiral_exact,
                solve_2sc=solve_2sc, solve_chi=solve_chi, mq_vac=mq_vac, mD_eff2_sig0=mD_eff2_sig0)


Lp = 600.0
mq0 = 3.25 * 92.4
gD0 = 4.5
Zt_2505 = (gD0**2 / (2.0 * np.pi**2)) * (np.arctanh(Lp / np.sqrt(Lp**2 + mq0**2)) - Lp / np.sqrt(Lp**2 + mq0**2))

sets = {
    "2505_TabII": dict(fpi=92.4,  gphi=3.25, gD=4.5,   msig2=560.0**2,   mD2=600.0**2,    lmix=-7.24, lD=11.4,  Zt=Zt_2505, c=120.7**3),
    "QCD_r_flat": dict(fpi=71.55, gphi=4.89, gD=10.32, msig2=435.29**2, mD2=1029.72**2,  lmix=41.43, lD=36.99, Zt=1.0,     c=137.0**2 * 71.55),
    "QCD_r_exp2": dict(fpi=78.69, gphi=4.44, gD=9.42,  msig2=439.24**2, mD2=1112.67**2,  lmix=32.36, lD=31.30, Zt=1.0,     c=137.0**2 * 78.69),
    "QCD_r_exp1": dict(fpi=80.30, gphi=4.36, gD=9.27,  msig2=440.81**2, mD2=1187.00**2,  lmix=23.01, lD=28.14, Zt=1.0,     c=137.0**2 * 80.30),
}

mus_dn = np.unique(np.concatenate([np.geomspace(3000.0, 500.0, 55), np.linspace(500.0, 140.0, 110)]))[::-1]

for name, p in sets.items():
    q = make_qmd(p["fpi"], p["gphi"], p["gD"], p["msig2"], p["mD2"], p["lmix"], p["lD"], p["Zt"], p["c"])
    Ca = q["C_chiral"](q["Da"])
    D_inst = q["mq_vac"] * np.exp(0.75 + 2.0 * np.pi**2 * p["lD"] / p["gD"] ** 4)
    res_list = []
    ch0 = q["chiral_exact"](mus_dn[0])
    guess = (0.1, (ch0[0] if ch0 is not None else q["Da"]) / p["gD"])
    for m in mus_dn:
        r2 = q["solve_2sc"](m, guess)
        if r2 is None:
            break
        s2, d2, om2, n2 = r2
        _, _, omc, _ = q["solve_chi"](m, s_guess=p["fpi"])
        _, _, omc2, _ = q["solve_chi"](m, s_guess=0.1)
        if omc2 < omc:
            omc = omc2
        guess = (s2, d2)
        res_list.append((m, s2, d2, om2, n2, omc))
    res_list = res_list[::-1]
    arr = np.array(res_list)
    mu_a, sig_a, del_a, om2_a, n2_a, omc_a = arr.T
    diff_om = om2_a - omc_a
    idx_neg = np.where(diff_om < 0)[0]

    qloop_sub = -(3.0 * p["gD"]**2 / (2.0 * np.pi**2)) * q["mq_vac"]**2
    print(f"\n--- {name}: mq_vac={q['mq_vac']:.2f}, Da={q['Da']:.2f} MeV, C(Da)={Ca:+.3e} MeV^2, "
          f"mD^2={p['mD2']:.3e}, qloop={qloop_sub:+.3e}, mDeff^2(0,0)={q['mD_eff2_sig0']:+.3e} MeV^2, D_inst~{D_inst:.1f} MeV ---")
    if idx_neg[0] > 0:
        i0 = idx_neg[0] - 1
        def f_trans(m):
            t = (m - mu_a[i0]) / (mu_a[i0 + 1] - mu_a[i0])
            g = (sig_a[i0] * (1 - t) + sig_a[i0 + 1] * t, del_a[i0] * (1 - t) + del_a[i0 + 1] * t)
            return q["solve_2sc"](m, g)[2] - q["solve_chi"](m, p["fpi"])[2]
        mu_c = brentq(f_trans, mu_a[i0], mu_a[i0 + 1], xtol=1e-7)
        t = (mu_c - mu_a[i0]) / (mu_a[i0 + 1] - mu_a[i0])
        r_c = q["solve_2sc"](mu_c, (sig_a[i0] * (1 - t) + sig_a[i0 + 1] * t, del_a[i0] * (1 - t) + del_a[i0 + 1] * t))
        spin_str = f"spinodal={mu_a[0]:.2f}" if mu_a[0] > mus_dn[-1] + 1e-6 else f"stable down to mu={mu_a[0]:.2f}"
        print(f"  1st-order onset: mu_c = {mu_c:.3f} MeV (mu_B={3*mu_c:.2f}), Dg(mu_c+)={p['gD']*r_c[1]:.2f}, mq(mu_c+)={p['gphi']*r_c[0]:.2f} MeV ({spin_str})")
    else:
        mu_c = mu_a[0]
        print(f"  2SC favored down to spinodal mu_spin = {mu_c:.2f} MeV (om2-omc = {diff_om[0]:+.3e} MeV^4)")

    mask = mu_a > mu_c + 1e-3
    mu_p = mu_a[mask]
    mq_p = p["gphi"] * sig_a[mask]
    Dg_p = p["gD"] * del_a[mask]
    n_p = n2_a[mask]
    lm_p = np.log(mu_p)
    cs_n = CubicSpline(lm_p, n_p)
    cs2_p = n_p / cs_n(lm_p, 1)
    cs_D = CubicSpline(lm_p, np.log(Dg_p))
    sig_p = cs_D(lm_p, 1)
    kap_p = cs_D(lm_p, 2)
    imax = np.argmax(cs2_p)
    print(f"  Peak cs2 = {cs2_p[imax]:.5f} at mu = {mu_p[imax]:.2f} MeV (Dg={Dg_p[imax]:.2f}, sig={sig_p[imax]:+.4f}, kap={kap_p[imax]:+.4f})")
    print(f"  {'mu':>6} {'mq':>6} {'Dg':>7} {'sig':>8} {'kap':>8} {'2(1-s2)-k':>10} {'cs2_2D':>8} {'cs2_ch':>8} {'cs2_con':>8}")
    for mc in [200, 250, 300, 396, 500, 867, 1000, 2000]:
        if mc < mu_p[0] or mc > mu_p[-1]:
            continue
        lmc = np.log(mc)
        mq_v = float(CubicSpline(lm_p, mq_p)(lmc))
        Dg_v = float(np.exp(cs_D(lmc)))
        s_v = float(cs_D(lmc, 1))
        k_v = float(cs_D(lmc, 2))
        c_v = float(CubicSpline(lm_p, cs2_p)(lmc))
        c_con = (mc**2 + Dg_v**2) / (3.0 * mc**2 + Dg_v**2)
        ch = q["chiral_exact"](mc)
        print(f"  {mc:6.1f} {mq_v:6.2f} {Dg_v:7.2f} {s_v:+8.4f} {k_v:+8.4f} {2*(1-s_v**2)-k_v:+10.4f} {c_v:8.5f} {ch[3]:8.5f} {c_con:8.5f}")

    # Key assertions against exact known benchmarks and new findings
    if name == "2505_TabII":
        assert abs(q["Da"] - 315.22) < 0.05
        assert abs(mu_c - 272.85) < 0.1
        assert abs(cs2_p[imax] - 0.3992) < 0.001
        c867_2d = float(CubicSpline(lm_p, cs2_p)(np.log(867.0)))
        Dg867 = float(np.exp(cs_D(np.log(867.0))))
        c867_con = (867.0**2 + Dg867**2) / (3.0 * 867.0**2 + Dg867**2)
        rel_eq68_err = abs(c867_2d - c867_con) / (c867_2d - 1.0 / 3.0)
        print(f"  Eq.(68) constant-gap error in (cs2-1/3) at mu=867 MeV: {rel_eq68_err*100:.2f}% (2D={c867_2d:.5f} vs Eq.68={c867_con:.5f})")
        assert abs(rel_eq68_err - 0.128) < 0.01
    elif name == "QCD_r_flat":
        assert abs(q["Da"] - 255.43) < 0.05 and Ca > 0 and q["mD_eff2_sig0"] < 0
        c200 = float(CubicSpline(lm_p, cs2_p)(np.log(200.0)))
        assert c200 < 1.0 / 3.0  # curvature-driven subconformal dip while |sigma| < 1!
    elif name == "QCD_r_exp2":
        assert abs(q["Da"] - 264.71) < 0.05 and abs(mu_c - 195.49) < 0.1 and q["mD_eff2_sig0"] < 0
    elif name == "QCD_r_exp1":
        assert abs(q["Da"] - 267.19) < 0.05 and abs(mu_c - 227.14) < 0.1 and q["mD_eff2_sig0"] < 0

# Astrophysical NLO bound comparison (Geissel-Gorda-Braun 2504.03834: Delta_CFL(mu_B=2.6 GeV) <= 140 MeV):
D_2sc_astro = 140.0 * (2.0 ** (1.0 / 3.0))
print(f"\nAstrophysical NLO bound (2504.03834): Delta_CFL <= 140 MeV => Delta_2SC <= 2^(1/3)*140 = {D_2sc_astro:.2f} MeV at mu=867 MeV (QCD-QMD ~ 263 MeV, ratio = {263.0/D_2sc_astro:.2f}x)")
assert abs(D_2sc_astro - 176.39) < 0.05

elapsed = time.perf_counter() - t0
print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")
