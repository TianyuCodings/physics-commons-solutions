#!/usr/bin/env python3
"""Offline verification script for Physics Commons PC-3234 (PC-003234, revised).

Reproduces and asserts every theoretical identity, identifiability bound,
anti-circularity check, and empirical table in SOLUTION.md and CHANGES.md using
Python 3 stdlib + numpy + scipy ONLY, with NO network access. Loads 926 raw
complex (freq, Re, Im) spectra from roskilde_complex_spectra.npz (located
alongside this script; packed losslessly from 10 of 12 SHA-256-checksummed
Roskilde Glass & Time archives, with 9 archives analyzed directly below).
"""
from pathlib import Path
import json
import time
import numpy as np
from scipy.special import gamma
from scipy.optimize import minimize_scalar, least_squares, brentq
from scipy.stats import spearmanr, kendalltau

t0 = time.time()

# ==============================================================================
# 0. Exact linear-response kernels & peak-normalized templates
# ==============================================================================
def phi_gg(w, alpha=2.0, beta=0.5, u_min=-34.0, u_max=6.0, n_pts=2401):
    """Complex generalized-gamma susceptibility int G(u)/(1 + i*w*e^u) du."""
    w = np.asarray(w, dtype=np.float64)
    q = beta / alpha
    u = np.linspace(u_min, u_max, n_pts)
    du = u[1] - u[0]
    eu = np.exp(u)
    logG = (np.log(alpha) + q * np.log(q) - np.log(gamma(q))
            + beta * u - q * np.exp(alpha * u))
    G = np.exp(np.clip(logG, -700.0, 0.0))
    wt = np.full_like(u, du)
    wt[0] *= 0.5
    wt[-1] *= 0.5
    G /= np.sum(G * wt)
    return (G * wt) @ (1.0 / (1.0 + 1j * np.outer(w, eu))).T


def phi_kww05(w, u_min=-30.0, u_max=6.0, n_pts=2401):
    """Exact KWW(beta=0.5) susceptibility via Levy-1/2 relaxation-time density."""
    u = np.linspace(u_min, u_max, n_pts)
    du = u[1] - u[0]
    tau = np.exp(u)
    G = (1.0 / (2.0 * np.sqrt(np.pi))) * np.sqrt(tau) * np.exp(-tau / 4.0)
    wt = np.full_like(u, du)
    wt[0] *= 0.5
    wt[-1] *= 0.5
    norm = float(np.sum(G * wt))
    assert abs(norm - 1.0) < 1e-6, f"KWW(0.5) density normalization drift: {norm}"
    G /= norm
    return (G * wt) @ (1.0 / (1.0 + 1j * np.outer(w, tau))).T


def phi_kww(w, beta):
    """Exact complex KWW(beta) susceptibility via pi/4 contour-rotated Laplace integral."""
    w = np.asarray(w, dtype=np.float64)
    theta = np.pi / 4.0
    rot = np.exp(-1j * theta)
    y = np.linspace(-42.0, 12.0, 2701)
    dy = y[1] - y[0]
    s = np.exp(y)
    wt = np.full_like(y, dy)
    wt[0] *= 0.5
    wt[-1] *= 0.5
    t = s * rot
    tb = (s ** beta) * np.exp(-1j * beta * theta)
    out = np.empty(len(w), dtype=np.complex128)
    for k in range(0, len(w), 400):
        wc = w[k:k + 400]
        arg = -1j * np.outer(wc, t) - tb[None, :]
        ex = np.exp(np.clip(arg.real, -700.0, 0.0) + 1j * arg.imag)
        out[k:k + 400] = 1.0 - 1j * wc * (ex @ (t * wt))
    return out


def c_gg_exact(alpha=2.0, beta=0.5):
    q = beta / alpha
    return (alpha * (q ** q) / gamma(q)) * (np.pi / np.sin(np.pi * beta))


def cc_exact(beta=0.5):
    c = np.cos(np.pi * beta / 2.0)
    W = (2.0 / beta) * np.log10(2.0 + c + np.sqrt((2.0 + c) ** 2 - 1.0))

    def slope(x):
        a = beta * x * np.log(10.0)
        return -beta * np.sinh(a) / (np.cosh(a) + c)

    return {"W": W, "sL_m08": slope(-0.8), "b15": -slope(1.5), "b20": -slope(2.0)}


# Precompute peak-normalized GG(2, beta) lookup table
X_TMPL = np.linspace(-2.5, 3.0, 1101)
BETAS = np.round(np.arange(0.16, 1.001, 0.02), 3)
W_REF = np.logspace(-6, 8, 1401)
GG_TABLE = np.empty((len(BETAS), len(X_TMPL)), dtype=np.float64)
for idx_b, b in enumerate(BETAS):
    if abs(b - 1.0) < 1e-6:
        loss = W_REF / (1.0 + W_REF ** 2)
    else:
        loss = -phi_gg(W_REF, 2.0, b, u_min=-26.0, u_max=6.0, n_pts=901).imag
    lw = np.log10(W_REF)
    ly = np.log10(np.maximum(loss, 1e-300))
    im = int(np.argmax(ly))
    p = np.polyfit(lw[im - 1:im + 2], ly[im - 1:im + 2], 2)
    lw0 = -p[1] / (2.0 * p[0])
    ly0 = float(np.polyval(p, lw0))
    GG_TABLE[idx_b] = np.interp(X_TMPL, lw - lw0, ly - ly0)


def eval_gg(x, beta):
    bc = float(np.clip(beta, BETAS[0], BETAS[-1]))
    i = int(np.searchsorted(BETAS, bc))
    if i == 0:
        return np.interp(x, X_TMPL, GG_TABLE[0])
    if i >= len(BETAS):
        return np.interp(x, X_TMPL, GG_TABLE[-1])
    b0, b1 = BETAS[i - 1], BETAS[i]
    t = (bc - b0) / (b1 - b0)
    return (1.0 - t) * np.interp(x, X_TMPL, GG_TABLE[i - 1]) + t * np.interp(x, X_TMPL, GG_TABLE[i])


def eval_cc(x, beta):
    c = np.cos(np.pi * beta / 2.0)
    ub = 10.0 ** (beta * x)
    return np.log10(2.0 * (1.0 + c) * ub / (1.0 + 2.0 * c * ub + ub ** 2))


S_GRID = np.linspace(-0.35, 0.35, 29)


def min_rmse_shift(xw, yw, fn, beta):
    """Shift-minimized log10 RMSE with vertical mean alignment."""
    X_shift = xw[None, :] - S_GRID[:, None]
    M = fn(X_shift, beta)
    D = yw[None, :] - M
    D -= D.mean(axis=1, keepdims=True)
    rmses = np.sqrt(np.mean(D * D, axis=1))
    k = int(np.argmin(rmses))
    s_lo = S_GRID[max(0, k - 1)]
    s_hi = S_GRID[min(len(S_GRID) - 1, k + 1)]

    def obj(s):
        d = yw - fn(xw - s, beta)
        d -= d.mean()
        return float(np.sqrt(np.mean(d * d)))

    return float(minimize_scalar(obj, bounds=(s_lo, s_hi), method="bounded", options={"xatol": 1e-4}).fun)


def fit_free_beta(xw, yw, fn):
    b_coarse = np.append(np.arange(0.18, 0.99, 0.06), 1.00)
    vals = [min_rmse_shift(xw, yw, fn, b) for b in b_coarse]
    k = int(np.argmin(vals))
    b_lo = float(b_coarse[max(0, k - 1)])
    b_hi = float(b_coarse[min(len(b_coarse) - 1, k + 1)])
    res = minimize_scalar(lambda b: min_rmse_shift(xw, yw, fn, b),
                          bounds=(b_lo, b_hi), method="bounded", options={"xatol": 1e-3})
    return float(res.fun), float(res.x)


def nanmed(seq):
    a = np.asarray(seq, dtype=np.float64)
    a = a[np.isfinite(a)]
    return float(np.median(a)) if len(a) > 0 else np.nan


W_TH = np.logspace(-6, 10, 3201)
XR = np.linspace(-0.8, 1.5, 231)


def norm_on_XR(w, loss):
    lw = np.log10(w)
    ly = np.log10(np.maximum(loss, 1e-300))
    im = int(np.argmax(ly))
    p = np.polyfit(lw[im - 1:im + 2], ly[im - 1:im + 2], 2)
    lw0 = -p[1] / (2.0 * p[0])
    ly0 = float(np.polyval(p, lw0))
    return np.interp(XR, lw - lw0, ly - ly0)


def exact_metrics(w, loss):
    lw = np.log10(w)
    ly = np.log10(np.maximum(loss, 1e-300))
    im = int(np.argmax(ly))
    p = np.polyfit(lw[im - 1:im + 2], ly[im - 1:im + 2], 2)
    lw0 = -p[1] / (2.0 * p[0])
    ly0 = float(np.polyval(p, lw0))
    x = lw - lw0
    y = ly - ly0
    dy = np.gradient(y, x)
    tgt = -np.log10(2.0)
    iL = np.where((x < 0) & (y <= tgt))[0]
    iR = np.where((x > 0) & (y <= tgt))[0]
    xL = float(np.interp(tgt, [y[iL[-1]], y[iL[-1] + 1]], [x[iL[-1]], x[iL[-1] + 1]]))
    xR = float(np.interp(tgt, [y[iR[0]], y[iR[0] - 1]], [x[iR[0]], x[iR[0] - 1]]))
    yr = np.interp(XR, x, y)
    return {
        "lw0": lw0, "W": xR - xL, "A": (-xL) / xR,
        "sL": float(np.interp(-0.8, x, dy)),
        "b15": float(-np.min(dy[(x >= 0.1) & (x <= 1.5)])),
        "b20": float(-np.min(dy[(x >= 0.1) & (x <= 2.0)])),
        "rGG": min_rmse_shift(XR, yr, eval_gg, 0.5),
        "rCC": min_rmse_shift(XR, yr, eval_cc, 0.5),
    }


# ==============================================================================
# PART 1: EXACT VERIFICATION OF THEOREMS 1-4
# ==============================================================================
print("=== PART 1: EXACT VERIFICATION OF THEOREMS 1-4 ===")

# --- Theorem 1a/b/c: Universal large-R CC(beta) collapse ---
c_ex = c_gg_exact(2.0, 0.5)
c_num = phi_gg(np.array([1e6]), 2.0, 0.5, u_min=-34.0, u_max=6.0, n_pts=3001)[0] * ((1j * 1e6) ** 0.5)
assert abs(c_ex - np.sqrt(2.0) * np.pi / gamma(0.25)) < 1e-12
assert abs(c_num.real - c_ex) / c_ex < 1e-3 and abs(c_num.imag) < 1e-3
print(f"[Theorem 1a] c_GG(2, 0.5) = sqrt(2)*pi/Gamma(1/4) = {c_ex:.10f} (num at w=1e6: {c_num.real:.6f})")

cc05 = cc_exact(0.5)
assert abs(cc05["W"] - 2.8715947244) < 1e-7
assert abs(cc05["sL_m08"] - 0.2444123490) < 1e-7
assert abs(cc05["b15"] - 0.3773556550) < 1e-7
assert abs(cc05["b20"] - 0.4299034383) < 1e-7
print(f"[Theorem 1b] Exact CC(0.5) limit: W={cc05['W']:.5f}, sL(-0.8)={cc05['sL_m08']:.5f}, "
      f"b15={cc05['b15']:.5f}, b20={cc05['b20']:.5f}")

PHI_GG05 = phi_gg(W_TH, 2.0, 0.5, u_min=-34.0, u_max=6.0, n_pts=2401)
PHI_CD05 = (1.0 + 1j * W_TH) ** (-0.5)
m_gg0 = exact_metrics(W_TH, -PHI_GG05.imag)
m_gg_R1 = exact_metrics(W_TH, (1.0 / (1.0 + 1.0 * PHI_GG05)).imag)
m_gg_R10 = exact_metrics(W_TH, (1.0 / (1.0 + 10.0 * PHI_GG05)).imag)
m_gg_R100 = exact_metrics(W_TH, (1.0 / (1.0 + 100.0 * PHI_GG05)).imag)
m_cd_R100 = exact_metrics(W_TH, (1.0 / (1.0 + 100.0 * PHI_CD05)).imag)
assert m_gg_R1["rGG"] > 0.028 and m_gg_R1["rCC"] < 0.019
assert abs(m_gg_R100["W"] - cc05["W"]) < 1e-3 and m_gg_R100["rCC"] < 1e-4
assert abs(m_cd_R100["W"] - cc05["W"]) < 2e-3 and m_cd_R100["rCC"] < 1e-4
print(f"[Theorem 1c] GG(2,0.5) inversion: R=1 -> rGG={m_gg_R1['rGG']:.4f}, rCC={m_gg_R1['rCC']:.4f}; "
      f"R=10 -> W={m_gg_R10['W']:.4f}, sL={m_gg_R10['sL']:.4f}, rCC={m_gg_R10['rCC']:.4f}; "
      f"R=100 -> W={m_gg_R100['W']:.4f} (CD R=100: W={m_cd_R100['W']:.4f})")

R_DENSE = np.concatenate([[0.0], np.logspace(-2.5, 2.5, 40)])
TH1_DL = np.array([
    exact_metrics(W_TH, -PHI_GG05.imag if R == 0 else (1.0 / (1.0 + R * PHI_GG05)).imag)["lw0"] - m_gg0["lw0"]
    for R in R_DENSE
])

# --- Theorem 1d (Request 1): Non-specificity & beta-identifiability loss of M'' vs CC(0.5) ---
print("\n[Theorem 1d: Non-specificity of M'' vs CC(0.5) for CD(beta) and GG(2,beta)]")
R_TEST = [2.34, 5.22, 8.83, 17.26, 100.0]
BETA_SCAN = [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]
print("  CD(beta) -> M'' RMSE vs CC(0.5) [shift-aligned] (and direct eps'' vs GG(2,0.5)):")
print("  beta | eps->GG | " + " | ".join(f"R={R:>5.2f}" for R in R_TEST))
for b in BETA_SCAN:
    phi = (1.0 + 1j * W_TH) ** (-b)
    ye = norm_on_XR(W_TH, -phi.imag)
    re_gg = min_rmse_shift(XR, ye, eval_gg, 0.5)
    vals = []
    for R in R_TEST:
        ym = norm_on_XR(W_TH, (1.0 / (1.0 + R * phi)).imag)
        rm = min_rmse_shift(XR, ym, eval_cc, 0.5)
        vals.append(rm)
        if b in (0.40, 0.45):
            assert rm <= 0.025, f"CD({b}) at R={R} expected <= 0.025, got {rm}"
    print(f"  {b:4.2f} |  {re_gg:6.4f} | " + " | ".join(f" {v:6.4f}" for v in vals))

print("  CD(beta) -> M'' RMSE vs CC(0.5) [NO-SHIFT]:")
for b in [0.40, 0.45, 0.50, 0.55]:
    phi = (1.0 + 1j * W_TH) ** (-b)
    ns_vals = []
    for R in R_TEST:
        ym = norm_on_XR(W_TH, (1.0 / (1.0 + R * phi)).imag)
        r_ns = float(np.sqrt(np.mean((ym - eval_cc(XR, 0.5)) ** 2)))
        ns_vals.append(r_ns)
        if b == 0.45:
            assert r_ns <= 0.025, f"CD(0.45) no-shift at R={R} expected <= 0.025, got {r_ns}"
    print(f"  CD({b:4.2f}) no-shift: " + ", ".join(f"R={R:.2f}:{v:.4f}" for R, v in zip(R_TEST, ns_vals)))

print("  GG(2,beta) -> M'' RMSE vs CC(0.5) [shift-aligned] (and direct eps'' vs GG(2,0.5)):")
print("  beta | eps->GG | " + " | ".join(f"R={R:>5.2f}" for R in R_TEST))
for b in BETA_SCAN:
    phi = phi_gg(W_TH, 2.0, b, u_min=-30.0, u_max=6.0, n_pts=1201)
    ye = norm_on_XR(W_TH, -phi.imag)
    re_gg = min_rmse_shift(XR, ye, eval_gg, 0.5)
    vals = []
    for R in R_TEST:
        ym = norm_on_XR(W_TH, (1.0 / (1.0 + R * phi)).imag)
        rm = min_rmse_shift(XR, ym, eval_cc, 0.5)
        vals.append(rm)
        if b in (0.40, 0.45, 0.50, 0.55):
            assert rm <= 0.025, f"GG(2,{b}) at R={R} expected <= 0.025, got {rm}"
    print(f"  {b:4.2f} |  {re_gg:6.4f} | " + " | ".join(f" {v:6.4f}" for v in vals))

print("  KWW(beta) -> M'' RMSE vs CC(0.5) [shift-aligned] (and direct eps'' vs GG(2,0.5)):")
print("  beta | eps->GG | " + " | ".join(f"R={R:>5.2f}" for R in R_TEST))
W_KWW = np.logspace(-5, 9, 2801)
w_kww_chk = np.logspace(-4, 6, 101)
assert float(np.max(np.abs(phi_kww(w_kww_chk, 0.5) - phi_kww05(w_kww_chk, u_min=-44.0, n_pts=3001)))) < 1e-8
for b in [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
    phi = phi_kww(W_KWW, b)
    ye = norm_on_XR(W_KWW, -phi.imag)
    re_gg = min_rmse_shift(XR, ye, eval_gg, 0.5)
    vals = []
    for R in R_TEST:
        ym = norm_on_XR(W_KWW, (1.0 / (1.0 + R * phi)).imag)
        rm = min_rmse_shift(XR, ym, eval_cc, 0.5)
        vals.append(rm)
        if b in (0.40, 0.45, 0.50, 0.55):
            assert rm <= 0.025, f"KWW({b}) at R={R} expected <= 0.025, got {rm}"
    print(f"  {b:4.2f} |  {re_gg:6.4f} | " + " | ".join(f" {v:6.4f}" for v in vals))

# Exact admissible beta intervals (step 0.01) for CD(beta), GG(2,beta) M'' vs CC(0.5) and pure CC(beta) vs CC(0.5)
b_fine = np.round(np.arange(0.30, 0.701, 0.01), 2)
cc_pass = [b for b in b_fine if min_rmse_shift(XR, eval_cc(XR, b), eval_cc, 0.5) <= 0.025]
gg_pass_sh = [b for b in b_fine if min_rmse_shift(XR, eval_gg(XR, b), eval_gg, 0.5) <= 0.025]
gg_pass_ns = [b for b in b_fine if float(np.sqrt(np.mean((eval_gg(XR, b) - eval_gg(XR, 0.5)) ** 2))) <= 0.025]
cd_pass_R234 = [b for b in b_fine if min_rmse_shift(XR, norm_on_XR(W_TH, (1.0 / (1.0 + 2.34 * ((1.0 + 1j * W_TH) ** (-b)))).imag), eval_cc, 0.5) <= 0.025]
cd_pass_R17 = [b for b in b_fine if min_rmse_shift(XR, norm_on_XR(W_TH, (1.0 / (1.0 + 17.26 * ((1.0 + 1j * W_TH) ** (-b)))).imag), eval_cc, 0.5) <= 0.025]
gg_phi_fine = {b: phi_gg(W_TH, 2.0, b, u_min=-28.0, u_max=6.0, n_pts=901) for b in b_fine if 0.33 <= b <= 0.62}
gg_M_pass_R234 = [b for b, ph in gg_phi_fine.items() if min_rmse_shift(XR, norm_on_XR(W_TH, (1.0 / (1.0 + 2.34 * ph)).imag), eval_cc, 0.5) <= 0.025]
gg_M_pass_R17 = [b for b, ph in gg_phi_fine.items() if min_rmse_shift(XR, norm_on_XR(W_TH, (1.0 / (1.0 + 17.26 * ph)).imag), eval_cc, 0.5) <= 0.025]
assert (min(gg_M_pass_R234), max(gg_M_pass_R234)) == (0.35, 0.58)
assert (min(gg_M_pass_R17), max(gg_M_pass_R17)) == (0.39, 0.59)
print(f"  Admissible beta bands (RMSE<=0.025 on [-0.8, 1.5]):")
print(f"    CC(beta) vs CC(0.5) [shift]:          [{min(cc_pass):.2f}, {max(cc_pass):.2f}]")
print(f"    CD(beta) M'' at R=2.34 vs CC(0.5):    [{min(cd_pass_R234):.2f}, {max(cd_pass_R234):.2f}]")
print(f"    CD(beta) M'' at R=17.26 vs CC(0.5):   [{min(cd_pass_R17):.2f}, {max(cd_pass_R17):.2f}]")
print(f"    GG(2,beta) M'' at R=2.34 vs CC(0.5):  [{min(gg_M_pass_R234):.2f}, {max(gg_M_pass_R234):.2f}]")
print(f"    GG(2,beta) M'' at R=17.26 vs CC(0.5): [{min(gg_M_pass_R17):.2f}, {max(gg_M_pass_R17):.2f}]")
print(f"    GG(2,beta) eps'' vs GG(2,0.5) [sh/ns]: [{min(gg_pass_sh):.2f}, {max(gg_pass_sh):.2f}] / [{min(gg_pass_ns):.2f}, {max(gg_pass_ns):.2f}]")

# Exact shift-projected L2 beta-sensitivity in the CC(beta) and GG(2,beta) limits on [-0.8, 1.5]
db = 1e-3
ycc0 = eval_cc(XR, 0.5)
dy_db = (eval_cc(XR, 0.5 + db) - eval_cc(XR, 0.5 - db)) / (2.0 * db)
dy_dx = np.gradient(ycc0, XR)
A_proj = np.column_stack([np.ones_like(XR), dy_dx])
coef, *_ = np.linalg.lstsq(A_proj, dy_db, rcond=None)
S_cc_beta = float(np.sqrt(np.mean((dy_db - A_proj @ coef) ** 2)))
# Compare with exact direct-quadrature GG(2,beta) eps'' sensitivity (no table interpolation)
ygg0 = norm_on_XR(W_TH, -PHI_GG05.imag)
ygg_p = norm_on_XR(W_TH, -phi_gg(W_TH, 2.0, 0.5 + db, u_min=-34.0, u_max=6.0, n_pts=2401).imag)
ygg_m = norm_on_XR(W_TH, -phi_gg(W_TH, 2.0, 0.5 - db, u_min=-34.0, u_max=6.0, n_pts=2401).imag)
dy_db_gg = (ygg_p - ygg_m) / (2.0 * db)
dy_dx_gg = np.gradient(ygg0, XR)
A_gg = np.column_stack([np.ones_like(XR), dy_dx_gg])
coef_gg, *_ = np.linalg.lstsq(A_gg, dy_db_gg, rcond=None)
S_gg_beta = float(np.sqrt(np.mean((dy_db_gg - A_gg @ coef_gg) ** 2)))
assert abs(S_cc_beta - 0.2590) < 1e-3 and abs(S_gg_beta - 0.1764) < 1e-3
print(f"  Exact shift-projected L2 sensitivity at beta=0.5 on [-0.8, 1.5]: "
      f"CC(beta) S_beta={S_cc_beta:.4f} (tol 0.025 -> +/-{0.025/S_cc_beta:.3f}); "
      f"GG(2,beta) S_beta={S_gg_beta:.4f} (tol 0.025 -> +/-{0.025/S_gg_beta:.3f})")

# --- Theorem 2: Exact two-mode self+cross electric-modulus double-bind ---
W_2M = np.logspace(-6, 9, 2251)
LW_2M = np.log10(W_2M)
DLW = LW_2M[1] - LW_2M[0]
PHI_S = phi_gg(W_2M, 2.0, 0.5, u_min=-30.0, u_max=6.0, n_pts=2001)
S_GG = -PHI_S.imag
IM_S = int(np.argmax(S_GG))
W_S = W_2M[IM_S]
S_MAX = S_GG[IM_S]
KAPPA_RATIO = 0.5 / S_MAX
assert abs(KAPPA_RATIO - 1.6756) < 2e-3

th2_min_rgg = {}
for gK in [1.5, 2.0, 2.5, 3.0, 4.0, 5.0]:
    best = 1e9
    Rs_min = max(0.01, ((gK - 1.0) / 0.20 - 1.0) / gK)
    for Rs in np.geomspace(Rs_min, 50.0, 22):
        Rc = (gK - 1.0) * Rs
        for r in np.geomspace(1e-3, 0.25, 16):
            eps = 1.0 + Rs * PHI_S + Rc / (1.0 + 1j * W_2M / (r * W_S))
            Mi = (1.0 / eps).imag
            ly = np.log10(np.maximum(Mi, 1e-300))
            im = int(np.argmax(ly))
            if im < 5 or im > len(ly) - 5:
                continue
            y0, y1, y2 = ly[im - 1], ly[im], ly[im + 1]
            denom = y0 - 2.0 * y1 + y2
            dx0 = 0.5 * (y0 - y2) / denom if denom < 0 else 0.0
            lw0 = LW_2M[im] + dx0 * DLW
            ly0 = y1 - 0.25 * (y0 - y2) * dx0 if denom < 0 else y1
            yr = np.interp(XR, LW_2M - lw0, ly - ly0)
            rg = min_rmse_shift(XR, yr, eval_gg, 0.5)
            if rg < best:
                best = rg
    th2_min_rgg[gK] = best
    assert best > 0.025, f"Theorem 2 double-bind violated at gK={gK}: {best}"
# Also verify KWW(0.5) self-mode vs GG(2,0.5) and CD(0.5) self-mode vs itself (CD(0.5))
PHI_KWW_2M = phi_kww05(W_2M, n_pts=2001)
W_KWW_PK = W_2M[int(np.argmax(-PHI_KWW_2M.imag))]
PHI_CD_2M = (1.0 + 1j * W_2M) ** (-0.5)
W_CD_PK = W_2M[int(np.argmax(-PHI_CD_2M.imag))]
lw_cd0 = float(LW_2M[int(np.argmax(-PHI_CD_2M.imag))])
ly_cd0 = float(np.log10(np.max(-PHI_CD_2M.imag)))
X_CD_T = LW_2M - lw_cd0
Y_CD_T = np.log10(np.maximum(-PHI_CD_2M.imag, 1e-300)) - ly_cd0
eval_cd05 = lambda x, _b: np.interp(x, X_CD_T, Y_CD_T)
th2_kww = {}
th2_cd_self = {}
for gK in [1.5, 2.0, 3.0, 5.0]:
    Rs_min = max(0.01, ((gK - 1.0) / 0.20 - 1.0) / gK)
    bk, bc = 1e9, 1e9
    for Rs in np.geomspace(Rs_min, 50.0, 16):
        Rc = (gK - 1.0) * Rs
        for r in np.geomspace(1e-3, 0.25, 10):
            yk = norm_on_XR(W_2M, (1.0 / (1.0 + Rs * PHI_KWW_2M + Rc / (1.0 + 1j * W_2M / (r * W_KWW_PK)))).imag)
            bk = min(bk, min_rmse_shift(XR, yk, eval_gg, 0.5))
            yc = norm_on_XR(W_2M, (1.0 / (1.0 + Rs * PHI_CD_2M + Rc / (1.0 + 1j * W_2M / (r * W_CD_PK)))).imag)
            bc = min(bc, min_rmse_shift(XR, yc, eval_cd05, 0.5))
    th2_kww[gK] = bk
    th2_cd_self[gK] = bc
    assert bk > 0.035 and bc > 0.040
print("\n[Theorem 2] Double-bind min RMSE (dMc/dMs<=0.20, r<=0.25):")
print("  GG(2,0.5) self -> vs GG(2,0.5): " + ", ".join(f"gK={k}:{v:.4f}" for k, v in th2_min_rgg.items()) + " (all > 0.025)")
print("  KWW(0.5)  self -> vs GG(2,0.5): " + ", ".join(f"gK={k}:{v:.4f}" for k, v in th2_kww.items()) + " (all > 0.035)")
print("  CD(0.5)   self -> vs CD(0.5):   " + ", ".join(f"gK={k}:{v:.4f}" for k, v in th2_cd_self.items()) + " (all > 0.040)")

# --- Theorem 3 (UPGRADED, Request 2): Distinguished Viscoelastic Limit G_Lambda(u) ---
print("\n[Theorem 3: Shear Distinguished Viscoelastic Limit G_Lambda(u) = 1/(1 + Lambda/(iu) + (iu)^(-1/2))]")
for Lam in [0.00, 0.15, 0.25, 0.35, 0.50, 0.70, 1.05, 1.50]:
    Gm = 1.0 / (1.0 + Lam / (1j * W_TH) + 1.0 / np.sqrt(1j * W_TH))
    m = exact_metrics(W_TH, Gm.imag)
    tag = ""
    if abs(Lam - 0.00) < 1e-9:
        tag = "  [CC(0.5) limit]"
        assert abs(m["W"] - cc05["W"]) < 2e-3 and m["rCC"] < 1e-4
    elif abs(Lam - 0.25) < 1e-9:
        tag = "  [exact BEL 1967]"
        assert abs(m["rGG"] - 0.0307) < 1e-3 and abs(m["rCC"] - 0.0151) < 1e-3
    elif abs(Lam - 0.35) < 1e-9:
        tag = "  [CC/GG crossover]"
        assert abs(m["rGG"] - m["rCC"]) < 5e-4
    elif abs(Lam - 0.70) < 1e-9:
        tag = "  [GG(2,0.5) minimum]"
        assert m["rGG"] < 0.0055 and m["rCC"] > 0.040
    print(f"  Lambda={Lam:4.2f}: W={m['W']:.3f}, sL={m['sL']:.3f}, b15={m['b15']:.3f}, "
          f"rGG={m['rGG']:.4f}, rCC={m['rCC']:.4f}{tag}")

# Verify universality across HOD, CD(0.5), GG(2,0.5) at R_J = 100 and fixed Lambda
for Lam in [0.0, 0.25, 0.70]:
    y_univ = norm_on_XR(W_TH, (1.0 / (1.0 + Lam / (1j * W_TH) + 1.0 / np.sqrt(1j * W_TH))).imag)
    RJ = 100.0
    y_hod = norm_on_XR(W_TH, (1.0 / (1.0 + Lam / (1j * W_TH) + RJ / (1.0 + np.sqrt(1j * W_TH * (RJ ** 2))))).imag)
    y_cd = norm_on_XR(W_TH, (1.0 / (1.0 + Lam / (1j * W_TH) + RJ * ((1.0 + 1j * W_TH * (RJ ** 2)) ** (-0.5)))).imag)
    y_gg = norm_on_XR(W_TH, (1.0 / (1.0 + Lam / (1j * W_TH) + RJ * phi_gg(W_TH * ((RJ * c_ex) ** 2), 2.0, 0.5))).imag)
    eh = float(np.sqrt(np.mean((y_hod - y_univ) ** 2)))
    ec = float(np.sqrt(np.mean((y_cd - y_univ) ** 2)))
    eg = float(np.sqrt(np.mean((y_gg - y_univ) ** 2)))
    assert eh < 2e-3 and ec < 1e-4 and eg < 1e-3
    print(f"  Universality at R_J=100, Lambda={Lam:.2f} (RMSE vs G_Lambda): HOD={eh:.5f}, CD={ec:.5f}, GG={eg:.5f}")

# Exact finite-R_J crossover Lambda*(R_J) for HOD(beta=0.5)
def _hod_diff(Lam, RJ):
    Gm = 1.0 / (1.0 + Lam / (1j * W_TH) + (1.0 / np.sqrt(1j * W_TH) if np.isinf(RJ) else 1.0 / (1.0 / RJ + np.sqrt(1j * W_TH))))
    yg = norm_on_XR(W_TH, Gm.imag)
    return min_rmse_shift(XR, yg, eval_gg, 0.5) - min_rmse_shift(XR, yg, eval_cc, 0.5)

fin_cross = []
for RJ_c in [2.5, 3.25, 4.5, 10.0, np.inf]:
    Ls = float(brentq(_hod_diff, 0.15, 0.70, args=(RJ_c,), xtol=1e-4))
    fin_cross.append((RJ_c, Ls))
assert abs(fin_cross[1][1] - 0.536) < 0.005 and abs(fin_cross[-1][1] - 0.351) < 0.002
print("  Finite-R_J CC/GG crossover Lambda*(R_J): "
      + ", ".join(f"R_J={'inf' if np.isinf(r) else f'{r:.2f}'}:{L:.3f}" for r, L in fin_cross))

# --- Theorem 4: Universal (W, b20) width ceiling for beta=1/2 self + pure Debye cross ---
S_CD = -((1.0 + 1j * W_2M) ** (-0.5)).imag
S_KWW = -phi_kww05(W_2M, n_pts=2001).imag
gK_vec = np.linspace(1.2, 5.0, 77)
f_vec = (gK_vec - 1.0) / gK_vec
r_vec = np.logspace(-2.5, 0.0, 61)
tgt_half = -np.log10(2.0)

th4_bounds = {}
for name, S in [("CD(0.5)", S_CD), ("GG(2,0.5)", S_GG), ("KWW(0.5)", S_KWW)]:
    ws_k = W_2M[int(np.argmax(S))]
    max_W_574, max_W_603, min_b20_dip = -1.0, -1.0, 1.0
    for r in r_vec:
        t = W_2M / (r * ws_k)
        D = t / (1.0 + t ** 2)
        loss_mat = (1.0 - f_vec)[:, None] * S[None, :] + f_vec[:, None] * D[None, :]
        ly_mat = np.log10(np.maximum(loss_mat, 1e-300))
        ims = np.argmax(ly_mat, axis=1)
        dy_mat = np.empty_like(ly_mat)
        dy_mat[:, 1:-1] = (ly_mat[:, 2:] - ly_mat[:, :-2]) / (2.0 * DLW)
        dy_mat[:, 0] = dy_mat[:, 1]
        dy_mat[:, -1] = dy_mat[:, -2]
        for j in range(len(gK_vec)):
            im = int(ims[j])
            ly = ly_mat[j]
            y0, y1, y2 = ly[im - 1], ly[im], ly[im + 1]
            denom = y0 - 2.0 * y1 + y2
            dx0 = 0.5 * (y0 - y2) / denom if denom < 0 else 0.0
            lw0 = LW_2M[im] + dx0 * DLW
            ly0 = y1 - 0.25 * (y0 - y2) * dx0 if denom < 0 else y1
            i1 = im + int(np.ceil(0.1 / DLW))
            i2 = min(len(ly) - 1, im + int(np.floor(2.0 / DLW)))
            b20 = float(-np.min(dy_mat[j, i1:i2 + 1]))
            if name == "GG(2,0.5)" and b20 < min_b20_dip:
                min_b20_dip = b20
            if b20 >= 0.574:
                y_rel = ly - ly0
                iL = int(np.where(y_rel[:im] <= tgt_half)[0][-1])
                iR = im + int(np.where(y_rel[im:] <= tgt_half)[0][0])
                xL = (LW_2M[iL] - lw0) + (tgt_half - y_rel[iL]) * DLW / (y_rel[iL + 1] - y_rel[iL])
                xR = (LW_2M[iR - 1] - lw0) + (tgt_half - y_rel[iR - 1]) * DLW / (y_rel[iR] - y_rel[iR - 1])
                W = float(xR - xL)
                if W > max_W_574:
                    max_W_574 = W
                if b20 >= 0.603 and W > max_W_603:
                    max_W_603 = W
    th4_bounds[name] = (max_W_574, max_W_603)
    assert max_W_574 < 1.46 and max_W_603 < 1.40, f"{name}: {max_W_574}, {max_W_603}"
    if name == "GG(2,0.5)":
        assert min_b20_dip < 0.35
        print(f"\n[Theorem 4a] GG(2,0.5)+Debye non-monotonic dip min b20 = {min_b20_dip:.4f} (< 0.4678)")
print("[Theorem 4b] Universal beta=1/2 + Debye FWHM ceiling (b20>=0.574 / >=0.603): "
      + ", ".join(f"{k}: {v[0]:.4f} / {v[1]:.4f}" for k, v in th4_bounds.items()))

# ==============================================================================
# PART 2: EMPIRICAL VERIFICATION ON 926 RAW COMPLEX ROSKILDE SPECTRA
# ==============================================================================
print("\n=== PART 2: EMPIRICAL VERIFICATION ON RAW COMPLEX ROSKILDE SPECTRA ===")
npz_path = Path(__file__).resolve().parent / "roskilde_complex_spectra.npz"
data = np.load(npz_path, allow_pickle=False)
meta_obj = json.loads(bytes(data["meta_json"]).decode("utf-8"))
meta_recs = meta_obj["records"]
offsets = data["offsets"]
freq_all = data["freq"]
re_all = data["re"]
im_all = data["im"]
assert len(meta_recs) == 926 and len(meta_obj["source_zip_sha256"]) == 12


def get_scans(kind_filter):
    out = []
    for idx, m in enumerate(meta_recs):
        if m[0] == kind_filter:
            a, b = int(offsets[idx]), int(offsets[idx + 1])
            out.append((m[1], m[2], m[3], m[4], freq_all[a:b], re_all[a:b], im_all[a:b]))
    return out


def analyze_exp(freq, loss, max_freq=1e5, screen_cond=True):
    m = np.isfinite(freq) & np.isfinite(loss) & (freq > 0) & (loss > 0) & (loss < 1e12)
    if max_freq is not None:
        m &= (freq <= max_freq * 1.001)
    freq, loss = freq[m], loss[m]
    if len(freq) < 12:
        return None
    o = np.argsort(freq)
    freq, loss = freq[o], loss[o]
    _, u = np.unique(freq, return_index=True)
    freq, loss = freq[u], loss[u]
    if len(freq) < 12:
        return None

    lf = np.log10(freq)
    ly = np.log10(loss)
    keep = np.ones(len(lf), dtype=bool)
    for i in range(1, len(lf) - 1):
        pred = ly[i - 1] + (ly[i + 1] - ly[i - 1]) * (lf[i] - lf[i - 1]) / max(lf[i + 1] - lf[i - 1], 1e-9)
        if abs(ly[i] - pred) > 0.25:
            keep[i] = False
    lf, ly, freq, loss = lf[keep], ly[keep], freq[keep], loss[keep]
    if len(lf) < 12:
        return None

    cands = [i for i in range(2, len(ly) - 2)
             if ly[i] >= ly[i - 1] and ly[i] >= ly[i + 1] and ly[i] > ly[i - 2] and ly[i] > ly[i + 2]]
    best_i, best_val = None, -1e9
    for i in cands:
        if np.any(ly[:i] < ly[i] - 0.05) and ly[i] > best_val:
            best_val, best_i = ly[i], i
    if best_i is None:
        return None

    if screen_cond:
        lmin = 0
        for i in range(best_i - 1, 0, -1):
            if ly[i] < ly[i - 1] and ly[i] <= ly[i + 1]:
                lmin = i
                break
        lf, ly, freq, loss = lf[lmin:], ly[lmin:], freq[lmin:], loss[lmin:]
        best_i -= lmin
        if best_i < 2 or best_i > len(ly) - 3:
            return None

    sl = slice(max(0, best_i - 1), min(len(lf), best_i + 2))
    p = np.polyfit(lf[sl], ly[sl], 2)
    if p[0] < 0 and lf[max(0, best_i - 1)] <= -p[1] / (2.0 * p[0]) <= lf[min(len(lf) - 1, best_i + 1)]:
        lf0 = float(-p[1] / (2.0 * p[0]))
        ly0 = float(np.polyval(p, lf0))
    else:
        lf0, ly0 = float(lf[best_i]), float(ly[best_i])
    x = lf - lf0
    y = ly - ly0
    if x[0] > -0.6 or x[-1] < 1.2:
        return None

    tgt = -np.log10(2.0)
    xL = np.nan
    for k in range(best_i - 1, -1, -1):
        if y[k] <= tgt <= y[k + 1]:
            xL = x[k] + (tgt - y[k]) * (x[k + 1] - x[k]) / (y[k + 1] - y[k])
            break
    xR = np.nan
    for k in range(best_i, len(x) - 1):
        if y[k + 1] <= tgt <= y[k]:
            xR = x[k] + (tgt - y[k]) * (x[k + 1] - x[k]) / (y[k + 1] - y[k])
            break
    W = (xR - xL) if (np.isfinite(xL) and np.isfinite(xR)) else np.nan
    w_half_norm = (xR / 0.5719475) if np.isfinite(xR) else np.nan  # W_D/2 = log10(2+sqrt(3))

    def loc_slope(x0, side=None):
        for hw in (0.22, 0.30, 0.40):
            ms = np.abs(x - x0) <= hw
            if side == "R":
                ms &= (x >= 0.0)
            if side == "L":
                ms &= (x <= 0.0)
            if np.sum(ms) >= 4:
                return float(np.polyfit(x[ms] - x0, y[ms], 2)[1])
        return np.nan

    sL = loc_slope(-0.8, "L") if x[0] <= -0.75 else np.nan
    s15 = [-loc_slope(xi, "R") for xi in x if 0.15 <= xi <= 1.5]
    s15 = [v for v in s15 if np.isfinite(v)]
    b15 = float(max(s15)) if s15 else np.nan
    s20 = [-loc_slope(xi, "R") for xi in x if 0.15 <= xi <= 2.0]
    s20 = [v for v in s20 if np.isfinite(v)]
    b20 = float(max(s20)) if (s20 and x[-1] >= 1.75) else np.nan

    wf = (x >= -0.8) & (x <= 1.5) & (y >= -2.5)
    if np.sum(wf) < 10 or (x[wf][-1] - x[wf][0]) < 1.2:
        return None
    xw, yw = x[wf], y[wf]

    r_gg05_ns = float(np.sqrt(np.mean((yw - eval_gg(xw, 0.5)) ** 2)))
    r_gg05 = min_rmse_shift(xw, yw, eval_gg, 0.5)
    r_cc05 = min_rmse_shift(xw, yw, eval_cc, 0.5)
    _, b_gg = fit_free_beta(xw, yw, eval_gg)
    _, b_cc = fit_free_beta(xw, yw, eval_cc)
    return {
        "L": lf0, "W": float(W), "wR": float(w_half_norm),
        "sL": float(sL), "b15": float(b15), "b20": float(b20),
        "r_gg05": r_gg05, "r_gg05_ns": r_gg05_ns, "r_cc05": r_cc05,
        "b_gg": b_gg, "b_cc": b_cc, "full_cov": bool(x[0] <= -0.8 and x[-1] >= 1.5),
    }


def est_R(f, r, im, lf_pk, max_f=1e5):
    m = (f <= max_f * 1.001) & (r < 1e5) & (im < 1e5)
    f, r, im = f[m], r[m], im[m]
    o = np.argsort(f)
    f, r, im = f[o], r[o], im[o]
    x = np.log10(f) - lf_pk
    ip = int(np.argmin(np.abs(x)))
    lmin = 0
    for i in range(ip - 1, 0, -1):
        if im[i] < im[i - 1] and im[i] <= im[i + 1]:
            lmin = i
            break
    f, r, im, x = f[lmin:], r[lmin:], im[lmin:], x[lmin:]
    hi = r[x >= 1.4]
    ei = float(np.min(hi[-3:])) if len(hi) >= 2 else float(np.min(r[-3:]))
    lo = r[x <= -0.7]
    es = float(np.max(lo[-min(len(lo), 6):])) if len(lo) >= 2 else float(r[0])
    R = (es - ei) / ei if (ei > 0 and es > ei) else np.nan
    return es, ei, R


# --- 2A. Paired calibrated dielectric eps'' vs M'' (<=100 kHz, Request 1) ---
diel_scans = get_scans("diel")
MONO = {"2-butanol", "2E1H"}
diel_by = {}
for ds, liq, T, P, f, re, im in diel_scans:
    v = (re < 1e5) & (im < 1e5)
    if np.sum(v) < 12:
        continue
    fv, rv, iv = f[v], re[v], im[v]
    ae = analyze_exp(fv, iv, max_freq=1e5, screen_cond=True)
    am = analyze_exp(fv, iv / (rv ** 2 + iv ** 2), max_freq=1e5, screen_cond=True)
    if ae is None or am is None:
        continue
    es, ei, R = est_R(fv, rv, iv, ae["L"], max_f=1e5)
    dL = am["L"] - ae["L"]
    if not (np.isfinite(R) and 1.8 <= ei <= 4.5 and dL >= -0.05):
        continue
    diel_by.setdefault(liq, []).append({"T": T, "ei": ei, "R": R, "dL": dL, "e": ae, "M": am})

uniq_nm = []
print("\n[Pillar 1: Calibrated Dielectric eps'' vs M'' (<=100 kHz, 1.8<=eps_inf<=4.5)]")
print(f"  {'Liquid':<12} {'N':>2} {'ei':>4} {'R':>6} {'dL':>5} {'e_rGG':>6} {'e_rNS':>6} {'e_bGG':>5} "
      f"{'M_rGG':>6} {'M_rCC':>6} {'M_bCC':>5} {'e_W->M_W':>11} {'e_sL->M_sL':>11} {'e_b15->M_b15':>13}")
for liq, items in sorted(diel_by.items(), key=lambda kv: nanmed([x["R"] for x in kv[1]])):
    if liq in ("DC704_09", "Squalane_21"):
        continue
    row = {
        "liq": liq, "N": len(items),
        "ei": nanmed([x["ei"] for x in items]),
        "R": nanmed([x["R"] for x in items]),
        "dL": nanmed([x["dL"] for x in items]),
        "e_rGG": nanmed([x["e"]["r_gg05"] for x in items]),
        "e_rNS": nanmed([x["e"]["r_gg05_ns"] for x in items]),
        "e_bGG": nanmed([x["e"]["b_gg"] for x in items]),
        "M_rGG": nanmed([x["M"]["r_gg05"] for x in items]),
        "M_rCC": nanmed([x["M"]["r_cc05"] for x in items]),
        "M_bCC": nanmed([x["M"]["b_cc"] for x in items]),
        "e_W": nanmed([x["e"]["W"] for x in items]),
        "M_W": nanmed([x["M"]["W"] for x in items]),
        "e_sL": nanmed([x["e"]["sL"] for x in items]),
        "M_sL": nanmed([x["M"]["sL"] for x in items]),
        "e_b15": nanmed([x["e"]["b15"] for x in items]),
        "M_b15": nanmed([x["M"]["b15"] for x in items]),
    }
    tag = "*" if liq in MONO else ""
    print(f"  {liq+tag:<12} {row['N']:2d} {row['ei']:4.2f} {row['R']:6.2f} {row['dL']:+5.2f} "
          f"{row['e_rGG']:6.4f} {row['e_rNS']:6.4f} {row['e_bGG']:5.3f} "
          f"{row['M_rGG']:6.4f} {row['M_rCC']:6.4f} {row['M_bCC']:5.3f} "
          f"{row['e_W']:4.2f}->{row['M_W']:4.2f}  {row['e_sL']:4.2f}->{row['M_sL']:4.2f}  "
          f"{row['e_b15']:5.3f}->{row['M_b15']:5.3f}")
    if liq not in MONO:
        uniq_nm.append(row)

assert len(uniq_nm) == 23
Rs = np.array([r["R"] for r in uniq_nm])
dLs = np.array([r["dL"] for r in uniq_nm])
dW = np.array([r["M_W"] - r["e_W"] for r in uniq_nm])
dsL = np.array([r["M_sL"] - r["e_sL"] for r in uniq_nm])
db15 = np.array([r["M_b15"] - r["e_b15"] for r in uniq_nm])

rho_dL = spearmanr(Rs, dLs)
rho_dW = spearmanr(Rs[np.isfinite(dW)], dW[np.isfinite(dW)])
rho_dsL = spearmanr(Rs[np.isfinite(dsL)], dsL[np.isfinite(dsL)])
rho_db15 = spearmanr(Rs[np.isfinite(db15)], db15[np.isfinite(db15)])
assert rho_dL.statistic > 0.95 and rho_dL.pvalue < 1e-12
assert rho_dW.statistic > 0.85 and rho_dW.pvalue < 1e-6
assert rho_dsL.statistic < -0.80 and rho_dsL.pvalue < 1e-5
assert rho_db15.statistic < -0.95 and rho_db15.pvalue < 1e-12

hiR = [r for r in uniq_nm if r["R"] >= 2.0]
assert len(hiR) == 8
hiR_eps_pass = [r["liq"] for r in hiR if r["e_rGG"] <= 0.025]
hiR_eps_ns_pass = [r["liq"] for r in hiR if r["e_rNS"] <= 0.025]
hiR_M_cc_pass = [r["liq"] for r in hiR if r["M_rCC"] <= 0.025]
hiR_M_gg_pass = [r["liq"] for r in hiR if r["M_rGG"] <= 0.025]
assert set(hiR_eps_pass) == {"TODDA", "APAED", "DPGDME", "TPG", "126HT"}
assert len(hiR_eps_ns_pass) == 0
assert len(hiR_M_cc_pass) == 7 and len(hiR_M_gg_pass) == 1
print(f"  Correlations (n=23 non-MA): rho(R,dL)={rho_dL.statistic:+.4f} (p={rho_dL.pvalue:.2e}), "
      f"rho(R,dW)={rho_dW.statistic:+.4f} (p={rho_dW.pvalue:.2e}), "
      f"rho(R,dsL)={rho_dsL.statistic:+.4f} (p={rho_dsL.pvalue:.2e}), "
      f"rho(R,db15)={rho_db15.statistic:+.4f} (p={rho_db15.pvalue:.2e})")
print(f"  High-R (R>=2, n=8): direct eps'' passes GG(2,0.5) [shift] = {len(hiR_eps_pass)}/8 {hiR_eps_pass} "
      f"(unshifted = {len(hiR_eps_ns_pass)}/8);")
print(f"    M'' passes CC(0.5) = {len(hiR_M_cc_pass)}/8 (med {np.median([r['M_rCC'] for r in hiR]):.4f}; "
      f"incl. TODDA with eps'' b_GG=0.369!), M'' passes GG(2,0.5) = {len(hiR_M_gg_pass)}/8 (med {np.median([r['M_rGG'] for r in hiR]):.4f})")

for mono_name in ["2E1H", "2-butanol"]:
    items = diel_by[mono_name]
    med_W = nanmed([x["M"]["W"] for x in items])
    med_sL = nanmed([x["M"]["sL"] for x in items])
    med_rGG = nanmed([x["M"]["r_gg05"] for x in items])
    assert med_W < 1.30 and med_sL > 0.90 and med_rGG > 0.085
    print(f"  Monoalcohol {mono_name}: primary M'' peak remains upshifted Debye (W={med_W:.2f}, sL={med_sL:.2f}, rGG={med_rGG:.4f})")

for ds, liq, T, P, f, re, im in diel_scans:
    if liq == "2E1H" and T is not None and abs(T - 161.5) < 0.1:
        m = (f <= 1e5)
        fv, rv, iv = f[m], re[m], im[m]
        o = np.argsort(fv); fv, rv, iv = fv[o], rv[o], iv[o]
        Mv = iv / (rv ** 2 + iv ** 2)
        lm = np.log10(Mv)
        pks = [i for i in range(2, len(lm) - 2)
               if lm[i] >= lm[i - 1] and lm[i] >= lm[i + 1] and lm[i] > lm[i - 2] and lm[i] > lm[i + 2]]
        assert len(pks) == 2
        f1, m1 = float(np.log10(fv[pks[0]])), float(Mv[pks[0]])
        f2, m2 = float(np.log10(fv[pks[1]])), float(Mv[pks[1]])
        assert abs(f2 - f1 - 2.18) < 0.05 and abs(m1 / m2 - 7.6) < 0.2
        print(f"  2E1H at 161.5K bimodal M'': Debye at logf={f1:.2f} (M''={m1:.4f}), "
              f"alpha at logf={f2:.2f} (M''={m2:.4f}, ratio={m1/m2:.2f}x)")

# --- 2B. Complex Bulk Modulus K'' vs Bulk Compressibility kappa'' ---
bulk_scans = get_scans("bulk")
bulk_by = {}
for ds, liq, T, P, f, re, im in bulk_scans:
    o = np.argsort(f); f, re, im = f[o], re[o], im[o]
    ak = analyze_exp(f, im, max_freq=None, screen_cond=False)
    ac = analyze_exp(f, im / (re ** 2 + im ** 2), max_freq=None, screen_cond=False)
    if ak is None or ac is None:
        continue
    K0 = float(np.median(re[:3])); Kinf = float(np.median(re[-3:]))
    bulk_by.setdefault(liq, []).append({"Rk": (Kinf - K0) / K0, "dL": ak["L"] - ac["L"], "K": ak, "kap": ac})

assert len(bulk_by) == 4
print("\n[Pillar 2: Complex Bulk K* -> kappa* = 1/K* (n=4 liquids, 0 free params)]")
for liq in ["DC704_bulk", "PPE_bulk", "126HT_bulk", "Squalane_bulk"]:
    items = bulk_by[liq]
    Rk = nanmed([x["Rk"] for x in items])
    dL = nanmed([x["dL"] for x in items])
    dL_th = float(np.interp(Rk, R_DENSE, TH1_DL))
    rGG_k = nanmed([x["K"]["r_gg05"] for x in items])
    rGG_c = nanmed([x["kap"]["r_gg05"] for x in items])
    bGG_k = nanmed([x["K"]["b_gg"] for x in items])
    bGG_c = nanmed([x["kap"]["b_gg"] for x in items])
    assert dL > 0 and bGG_c > bGG_k
    print(f"  {liq:<14} N={len(items):2d}, R_kap={Rk:.3f}, dL={dL:+.3f} (Th1={dL_th:+.3f}), "
          f"bGG: {bGG_k:.3f}->{bGG_c:.3f}, rGG05: {rGG_k:.4f}->{rGG_c:.4f}")
assert nanmed([x["kap"]["r_gg05"] for x in bulk_by["126HT_bulk"]]) <= 0.025
assert nanmed([x["K"]["r_gg05"] for x in bulk_by["126HT_bulk"]]) > 0.035

# --- 2C. COMPLETE 16-Liquid Complex Shear Audit (Request 2) ---
def fit_hod_both(freq, gr, gi, lf0):
    """Fit both fixed-beta=0.5 HOD and free-beta_ret HOD simultaneously to (G', G'')."""
    o = np.argsort(freq); f, gr, gi = freq[o], gr[o], gi[o]
    x = np.log10(f) - lf0
    wf = (x >= -1.2) & (x <= 1.8) & (gr > 0) & (gi > 0) & (gr / gi > 0.03)
    if np.sum(wf) < 12:
        return None
    fw, grw, giw = f[wf], gr[wf], gi[wf]
    w = 2.0 * np.pi * fw
    lgr, lgi = np.log10(grw), np.log10(giw)
    Ginf0 = float(np.max(grw)) * 1.3
    tau0 = 1.0 / (2.0 * np.pi * (10.0 ** lf0))
    p0 = [np.log10(Ginf0), np.log10(tau0), np.log10(2.0), np.log10(tau0)]
    lb = [np.log10(Ginf0) - 0.5, np.log10(tau0) - 3.0, -2.0, np.log10(tau0) - 4.0]
    ub = [np.log10(Ginf0) + 1.0, np.log10(tau0) + 3.0,  2.5, np.log10(tau0) + 4.0]

    def res05(p):
        Ginf, tM, RJ, tr = 10.0 ** p[0], 10.0 ** p[1], 10.0 ** p[2], 10.0 ** p[3]
        Gm = Ginf / (1.0 + 1.0 / (1j * w * tM) + RJ / (1.0 + np.sqrt(1j * w * tr)))
        if np.any(Gm.real <= 0) or np.any(Gm.imag <= 0):
            return np.full(2 * len(w), 10.0)
        return np.concatenate([np.log10(Gm.real) - lgr, np.log10(Gm.imag) - lgi])

    s05 = least_squares(res05, p0, bounds=(lb, ub), max_nfev=350)
    RJ = float(10.0 ** s05.x[2])
    lam = float(10.0 ** (s05.x[3] - s05.x[1]))
    Lam = lam / (RJ ** 2)
    crmse05 = float(np.sqrt(np.mean(s05.fun ** 2)))

    # G'-ONLY HOD(beta=0.5) fit (anti-circularity test: strictly zero G'' data used!)
    def res_gp(p):
        Ginf, tM, RJg, trg = 10.0 ** p[0], 10.0 ** p[1], 10.0 ** p[2], 10.0 ** p[3]
        Gm = Ginf / (1.0 + 1.0 / (1j * w * tM) + RJg / (1.0 + np.sqrt(1j * w * trg)))
        if np.any(Gm.real <= 0):
            return np.full(len(w), 10.0)
        return np.log10(Gm.real) - lgr

    sgp = least_squares(res_gp, p0, bounds=(lb, ub), max_nfev=350)
    RJ_gp = float(10.0 ** sgp.x[2])
    lam_gp = float(10.0 ** (sgp.x[3] - sgp.x[1]))
    Lam_gp = lam_gp / (RJ_gp ** 2)
    # Model-independent storage/loss ratio G'/G'' at loss peak (x = 0)
    gp_rat = float(np.interp(0.0, np.log10(fw) - lf0, grw / giw))

    # Free-beta_ret HOD fit
    def resfr(p):
        Ginf, tM, RJf, tr, br = 10.0 ** p[0], 10.0 ** p[1], 10.0 ** p[2], 10.0 ** p[3], p[4]
        Gm = Ginf / (1.0 + 1.0 / (1j * w * tM) + RJf / (1.0 + (1j * w * tr) ** br))
        if np.any(Gm.real <= 0) or np.any(Gm.imag <= 0):
            return np.full(2 * len(w), 10.0)
        return np.concatenate([np.log10(Gm.real) - lgr, np.log10(Gm.imag) - lgi])

    sfr = least_squares(resfr, list(s05.x) + [0.5], bounds=(lb + [0.15], ub + [0.95]), max_nfev=350)
    bret = float(sfr.x[4])
    RJf = float(10.0 ** sfr.x[2])
    lamf = float(10.0 ** (sfr.x[3] - sfr.x[1]))
    Lam_b = lamf / (RJf ** (1.0 / bret))
    crmsefr = float(np.sqrt(np.mean(sfr.fun ** 2)))

    # Exact HOD(beta=0.5) and HOD(free-beta) model predictions for G'' vs GG(2,0.5) / CC(0.5)
    Gm05 = 1.0 / (1.0 + 1.0 / (1j * W_TH) + RJ / (1.0 + np.sqrt(1j * W_TH * lam)))
    yg05 = norm_on_XR(W_TH, Gm05.imag)
    th05_rGG = min_rmse_shift(XR, yg05, eval_gg, 0.5)
    th05_rCC = min_rmse_shift(XR, yg05, eval_cc, 0.5)

    Gmfr = 1.0 / (1.0 + 1.0 / (1j * W_TH) + RJf / (1.0 + (1j * W_TH * lamf) ** bret))
    ygfr = norm_on_XR(W_TH, Gmfr.imag)
    thfr_rCC = min_rmse_shift(XR, ygfr, eval_cc, 0.5)

    return {
        "RJ": RJ, "lam": lam, "Lam": Lam, "crmse05": crmse05,
        "Lam_gp": Lam_gp, "gp_rat": gp_rat,
        "bret": bret, "Lam_b": Lam_b, "crmsefr": crmsefr,
        "th05_rGG": th05_rGG, "th05_rCC": th05_rCC, "thfr_rCC": thfr_rCC,
    }


shear_scans = get_scans("shear")
shear_by = {}
for ds, liq, T, P, f, re, im in shear_scans:
    ag = analyze_exp(f, im, max_freq=None, screen_cond=False)
    if ag is None:
        continue
    hf = fit_hod_both(f, re, im, ag["L"])
    if hf is None:
        continue
    shear_by.setdefault(liq, []).append({"ds": ds, "ag": ag, **hf})

# 16 unique pure molecular liquids (excluding 3 older JCP123 duplicates of DC704_13, PPE_13, Squalane_21, plus oligomer PB20)
uniq_sh_names = [k for k in shear_by if k not in ("DC704", "PPE", "Squalane", "PB20")]
assert len(uniq_sh_names) == 16

sh_rows = []
for k in uniq_sh_names:
    it = shear_by[k]
    sh_rows.append({
        "liq": k, "ds": it[0]["ds"], "N": len(it),
        "RJ": nanmed([x["RJ"] for x in it]),
        "lam": nanmed([x["lam"] for x in it]),
        "Lam": nanmed([x["Lam"] for x in it]),
        "Lam_gp": nanmed([x["Lam_gp"] for x in it]),
        "gp_rat": nanmed([x["gp_rat"] for x in it]),
        "cR05": nanmed([x["crmse05"] for x in it]),
        "bret": nanmed([x["bret"] for x in it]),
        "Lam_b": nanmed([x["Lam_b"] for x in it]),
        "cRfr": nanmed([x["crmsefr"] for x in it]),
        "W": nanmed([x["ag"]["W"] for x in it]),
        "sL": nanmed([x["ag"]["sL"] for x in it]),
        "b15": nanmed([x["ag"]["b15"] for x in it]),
        "bGG": nanmed([x["ag"]["b_gg"] for x in it]),
        "rGG": nanmed([x["ag"]["r_gg05"] for x in it]),
        "rCC": nanmed([x["ag"]["r_cc05"] for x in it]),
        "thGG": nanmed([x["th05_rGG"] for x in it]),
        "thCC": nanmed([x["th05_rCC"] for x in it]),
        "thfrCC": nanmed([x["thfr_rCC"] for x in it]),
    })

sh_rows.sort(key=lambda r: -r["Lam"])
print("\n[Pillar 3: Complete Un-Cherry-Picked Audit of ALL 16 Unique Pure Shear Liquids (sorted by Lambda = lam/R_J^2)]")
print(f"  {'Liquid':<12} {'N':>2} {'R_J':>6} {'lam':>6} {'Lam':>6} {'cR05':>6} {'b_ret':>6} {'cRfr':>6} "
      f"{'W':>5} {'sL':>5} {'b15':>5} {'rGG':>6} {'rCC':>6} {'thGG':>6} {'thCC':>6}")
for r in sh_rows:
    print(f"  {r['liq']:<12} {r['N']:2d} {r['RJ']:6.2f} {r['lam']:6.2f} {r['Lam']:6.3f} {r['cR05']:6.4f} "
          f"{r['bret']:6.3f} {r['cRfr']:6.4f} {r['W']:5.2f} {r['sL']:5.2f} {r['b15']:5.3f} "
          f"{r['rGG']:6.4f} {r['rCC']:6.4f} {r['thGG']:6.4f} {r['thCC']:6.4f}")

sh_by_name = {r["liq"]: r for r in sh_rows}
# Check reviewer's finite-R_J counterexample explicitly resolved by Lambda
assert sh_by_name["TPE"]["RJ"] > sh_by_name["126HT"]["RJ"] > sh_by_name["TPG"]["RJ"]
assert sh_by_name["TPE"]["Lam"] > 1.0 and sh_by_name["TPG"]["Lam"] < 0.35 and sh_by_name["126HT"]["Lam"] < 0.25
assert sh_by_name["TPE"]["rGG"] <= 0.010 and sh_by_name["TPE"]["rCC"] > 0.045
assert sh_by_name["TPG"]["rCC"] <= 0.020 and sh_by_name["126HT"]["rCC"] <= 0.015

# Compare R_J alone vs Lambda = lam/R_J^2 across ALL 16 liquids
RJ_arr = np.array([r["RJ"] for r in sh_rows])
Lam_arr = np.array([r["Lam"] for r in sh_rows])
W_arr = np.array([r["W"] for r in sh_rows])
sL_arr = np.array([r["sL"] for r in sh_rows])
rGG_arr = np.array([r["rGG"] for r in sh_rows])
rCC_arr = np.array([r["rCC"] for r in sh_rows])
pref_arr = rGG_arr - rCC_arr  # >0 prefers CC(0.5), <0 prefers GG(2,0.5)

sp_RJ_W = spearmanr(RJ_arr, W_arr)
sp_RJ_sL = spearmanr(RJ_arr, sL_arr)
sp_RJ_rGG = spearmanr(RJ_arr, rGG_arr)
sp_RJ_rCC = spearmanr(RJ_arr, rCC_arr)
sp_RJ_pref = spearmanr(RJ_arr, pref_arr)
sp_Lam_pref = spearmanr(Lam_arr, pref_arr)
kt_Lam_pref = kendalltau(Lam_arr, pref_arr)
sp_Lam_W = spearmanr(Lam_arr, W_arr)
sp_Lam_sL = spearmanr(Lam_arr, sL_arr)
sp_Lam_rGG = spearmanr(Lam_arr, rGG_arr)
sp_Lam_rCC = spearmanr(Lam_arr, rCC_arr)
med_cR05 = float(np.median([r["cR05"] for r in sh_rows]))
assert med_cR05 < 0.006
assert sp_Lam_pref.statistic < -0.95 and sp_Lam_pref.pvalue < 1e-9
assert sp_Lam_W.statistic < -0.90 and sp_Lam_sL.statistic > 0.90
print(f"  All 16 liquids median fixed-beta=0.5 HOD complex RMSE = {med_cR05:.4f}")
print(f"  All 16 liquids — R_J alone vs W/sL/rGG/rCC/(rGG-rCC): "
      f"rho={sp_RJ_W.statistic:+.4f} (p={sp_RJ_W.pvalue:.3g}) / {sp_RJ_sL.statistic:+.4f} (p={sp_RJ_sL.pvalue:.3g}) / "
      f"{sp_RJ_rGG.statistic:+.4f} (p={sp_RJ_rGG.pvalue:.3g}) / {sp_RJ_rCC.statistic:+.4f} (p={sp_RJ_rCC.pvalue:.3g}) / "
      f"{sp_RJ_pref.statistic:+.4f} (p={sp_RJ_pref.pvalue:.3g})")
print(f"  All 16 liquids — Lambda=lam/R_J^2 vs:")
print(f"    W:       rho={sp_Lam_W.statistic:+.4f} (p={sp_Lam_W.pvalue:.2e})")
print(f"    sL:      rho={sp_Lam_sL.statistic:+.4f} (p={sp_Lam_sL.pvalue:.2e})")
print(f"    rGG:     rho={sp_Lam_rGG.statistic:+.4f} (p={sp_Lam_rGG.pvalue:.2e})")
print(f"    rCC:     rho={sp_Lam_rCC.statistic:+.4f} (p={sp_Lam_rCC.pvalue:.2e})")
print(f"    rGG-rCC: rho={sp_Lam_pref.statistic:+.4f} (p={sp_Lam_pref.pvalue:.2e}), tau={kt_Lam_pref.statistic:+.4f} (p={kt_Lam_pref.pvalue:.2e})")

# Anti-circularity checks: G'-only Lambda, model-independent G'/G''@peak, free-beta Lambda_b
Lam_gp_arr = np.array([r["Lam_gp"] for r in sh_rows])
gp_rat_arr = np.array([r["gp_rat"] for r in sh_rows])
Lam_b_arr = np.array([r["Lam_b"] for r in sh_rows])
sp_gp_pref = spearmanr(Lam_gp_arr, pref_arr)
sp_rat_pref = spearmanr(gp_rat_arr, pref_arr)
sp_Lb_pref = spearmanr(Lam_b_arr, pref_arr)
assert sp_gp_pref.statistic < -0.92 and sp_rat_pref.statistic > 0.88 and sp_Lb_pref.statistic < -0.96
print(f"  Anti-circularity checks (n=16 vs rGG-rCC): "
      f"G'-only Lam rho={sp_gp_pref.statistic:+.4f} (p={sp_gp_pref.pvalue:.2e}); "
      f"model-free G'/G''@peak rho={sp_rat_pref.statistic:+.4f} (p={sp_rat_pref.pvalue:.2e}); "
      f"free-beta Lam_b rho={sp_Lb_pref.statistic:+.4f} (p={sp_Lb_pref.pvalue:.2e})")

# Split into clean beta_ret ~ 0.5 subset (n=10) vs broadened/multi-process subset (n=6)
clean_sh = [r for r in sh_rows if r["cR05"] <= 0.007 and 0.45 <= r["bret"] <= 0.55]
broad_sh = [r for r in sh_rows if r not in clean_sh]
assert len(clean_sh) == 10 and len(broad_sh) == 6
sp_c10_Lam = spearmanr([r["Lam"] for r in clean_sh], [r["rGG"] - r["rCC"] for r in clean_sh])
sp_c10_gp = spearmanr([r["Lam_gp"] for r in clean_sh], [r["rGG"] - r["rCC"] for r in clean_sh])
sp_c10_rat = spearmanr([r["gp_rat"] for r in clean_sh], [r["rGG"] - r["rCC"] for r in clean_sh])
assert sp_c10_Lam.statistic < -0.98 and sp_c10_gp.statistic < -0.99 and sp_c10_rat.statistic > 0.95
print(f"  Clean-10 anti-circularity: Lam rho={sp_c10_Lam.statistic:+.4f} (p={sp_c10_Lam.pvalue:.2e}), "
      f"G'-only Lam rho={sp_c10_gp.statistic:+.4f}, G'/G''@peak rho={sp_c10_rat.statistic:+.4f} (p={sp_c10_rat.pvalue:.2e})")
assert set(r["liq"] for r in clean_sh) == {"TPE", "PPE_13", "DC704_13", "Cumene", "DC705", "DBP", "DEP", "mTol", "PG", "Glycerol"}
assert set(r["liq"] for r in broad_sh) == {"2E1H", "TPG", "126HT", "2-butanol", "Squalane_21", "DHIQ"}
print(f"  Clean beta_ret~0.5 subset (n=10, cR05 in [{min(r['cR05'] for r in clean_sh):.4f},{max(r['cR05'] for r in clean_sh):.4f}], "
      f"b_ret in [{min(r['bret'] for r in clean_sh):.3f},{max(r['bret'] for r in clean_sh):.3f}]): {[r['liq'] for r in clean_sh]}")
print(f"    -> 8 vdW (Lam in [0.504,1.054]): 7/8 pass GG(2,0.5)<=0.025 (mTol=0.0260); 2 polyalcohols (Glycerol, PG; Lam=0.136,0.276): 2/2 pass CC(0.5) (0.0076,0.0123)")
print(f"  Broadened/multi-process subset (n=6, cR05 in [{min(r['cR05'] for r in broad_sh):.4f},{max(r['cR05'] for r in broad_sh):.4f}], "
      f"b_ret in [{min(r['bret'] for r in broad_sh):.3f},{max(r['bret'] for r in broad_sh):.3f}]): {[r['liq'] for r in broad_sh]}")
for nm in ["TPG", "126HT", "2E1H", "2-butanol"]:
    assert sh_by_name[nm]["thfrCC"] <= 0.025
print(f"    -> Even with free b_ret in [0.395,0.424], model G'' still matches CC(0.5) within <=0.025 for TPG ({sh_by_name['TPG']['thfrCC']:.4f}), "
      f"126HT ({sh_by_name['126HT']['thfrCC']:.4f}), 2E1H ({sh_by_name['2E1H']['thfrCC']:.4f}), 2-butanol ({sh_by_name['2-butanol']['thfrCC']:.4f})!")

# --- 2D. Pillar 4A: Glycerol & TPG within-liquid K_F(T) sign-inversion + width ceiling ---
def K_F(T, es, ei_fix):
    return T * (es - ei_fix) * (2.0 * es + ei_fix) / (es * (ei_fix + 2.0) ** 2)


print("\n[Pillar 4A: Within-Liquid K_F(T) & Theorem 4 Glycerol Width-Ceiling Falsification]")
for target, ei_fix, exp_sign in [("Glycerol", 3.55, -1), ("TPG", 3.15, +1)]:
    rows = []
    for ds, liq, T, P, f, re, im in diel_scans:
        if liq != target:
            continue
        v = (re < 1e5) & (im < 1e5)
        ae = analyze_exp(f[v], im[v], max_freq=1e5, screen_cond=True)
        if ae is None or not ae["full_cov"]:
            continue
        es, _, _ = est_R(f[v], re[v], im[v], ae["L"], max_f=1e5)
        if np.isfinite(es) and es > ei_fix:
            rows.append((T, K_F(T, es, ei_fix), ae["b15"], ae["b20"], ae["W"], ae["b_gg"]))
    rows.sort()
    kfs = [r[1] for r in rows]
    b15s = [r[2] for r in rows]
    bggs = [r[5] for r in rows]
    rho_kf_b = spearmanr(kfs, bggs)
    assert np.sign(rho_kf_b.statistic) == exp_sign and abs(rho_kf_b.statistic) > 0.90 and rho_kf_b.pvalue < 1e-4
    print(f"  Ambient {target} (N={len(rows)}, fixed ei={ei_fix}): "
          f"rho(K_F, bGG)={rho_kf_b.statistic:+.3f} (p={rho_kf_b.pvalue:.2e}), "
          f"W=[{min(r[4] for r in rows):.3f},{max(r[4] for r in rows):.3f}], b15=[{min(b15s):.3f},{max(b15s):.3f}]")
    if target == "Glycerol":
        b20_rows = [r for r in rows if np.isfinite(r[3])]
        assert len(b20_rows) == 8
        for r in b20_rows:
            assert r[3] >= 0.573 and r[4] >= 1.540 > 1.46, f"Glycerol manifold check failed: {r}"
        # Thermal-expansion density check: rho(T)/rho(200K) ~ 1 - 5e-4*(T-200)
        kfs_rho = [r[1] / (1.0 - 5e-4 * (r[0] - 200.0)) for r in rows]
        rho_kf_rho = spearmanr(kfs_rho, bggs)
        assert rho_kf_rho.statistic < -0.90 and rho_kf_rho.pvalue < 1e-3
        print(f"    Glycerol (b20-resolved N={len(b20_rows)}, W=[{min(r[4] for r in b20_rows):.3f},{max(r[4] for r in b20_rows):.3f}]) "
              f"violates CD/GG/KWW(0.5)+Debye ceiling (<1.45) at every T; density-corrected rho(K_F/rho, bGG)={rho_kf_rho.statistic:+.3f} (p={rho_kf_rho.pvalue:.2e}).")

# --- 2E. Pillar 4B (Request 3): High-P DC704 re-analysis (Nielsen et al. Phil. Mag. 88, 4101 (2008)) ---
print("\n[Pillar 4B: DC704 Ambient (215.4-231.6 K) vs High-P Isotherms (Nielsen et al. Phil. Mag. 88, 4101 (2008), <=100 kHz full-cov)]")
amb_dc704 = []
for ds, liq, T, P, f, re, im in diel_scans:
    if liq in ("DC704", "DC704_09"):
        v = (re < 1e5) & (im < 1e5)
        ae = analyze_exp(f[v], im[v], max_freq=1e5, screen_cond=True)
        if ae is not None and ae["full_cov"]:
            amb_dc704.append((T, 1.0, ae["L"], ae["W"], ae["wR"], ae["b20"], ae["b_gg"], ae["r_gg05"], ae["r_gg05_ns"]))
amb_dc704.sort()
amb_arr = np.array(amb_dc704)
assert len(amb_dc704) == 12
print(f"  Ambient 0.1 MPa (JCP123+JCP130, N=12, T={amb_arr[:,0].min():.1f}-{amb_arr[:,0].max():.1f} K): "
      f"L=[{amb_arr[:,2].min():+.2f},{amb_arr[:,2].max():+.2f}], W={np.mean(amb_arr[:,3]):.3f}, "
      f"w1/2={np.mean(amb_arr[:,4]):.3f}, b20={nanmed(amb_arr[:,5]):.4f}, "
      f"bGG={np.mean(amb_arr[:,6]):.4f}+/-{np.std(amb_arr[:,6], ddof=1):.4f}, "
      f"med rGG05={np.median(amb_arr[:,7]):.4f} (no-shift={np.median(amb_arr[:,8]):.4f})")

hp_scans = get_scans("diel_hp")
iso_summary = []
# Matched isochronal window L in [0.7, 2.0]
amb_iso = amb_arr[(amb_arr[:, 2] >= 0.7) & (amb_arr[:, 2] <= 2.0)]
iso_summary.append(("Ambient 221.5-226.0 K (0.1 MPa)", len(amb_iso), amb_iso))

for Tk, exp_raw, exp_dedup in [(253, 8, 7), (263, 5, 4), (283, 4, 4)]:
    raw_scans = [(P, f, im) for ds, liq, T, P, f, re, im in hp_scans if ds == "PhilMag88" and liq == f"DC704_{Tk}K"]
    dedup_rows = []
    raw_rows = []
    seen_im = []
    dup_pairs = []
    for P, f, im in raw_scans:
        ae = analyze_exp(f, im, max_freq=1e5, screen_cond=True)
        if ae is None or not ae["full_cov"]:
            continue
        rec = (Tk, P, ae["L"], ae["W"], ae["wR"], ae["b20"], ae["b_gg"], ae["r_gg05"], ae["r_gg05_ns"])
        raw_rows.append(rec)
        dup_idx = None
        for j, (prev_P, prev_im) in enumerate(seen_im):
            if len(im) == len(prev_im) and np.allclose(im, prev_im):
                dup_idx = j
                dup_pairs.append((prev_P, P))
                break
        if dup_idx is None:
            seen_im.append((P, im))
            dedup_rows.append(rec)
        else:
            # Retain the higher-pressure label (1141 over 1043 bar at 253 K; 1446 over 1333 bar at 263 K),
            # which matches the smooth isothermal slope d(log10 nu_max)/dP ~ -0.5 dec / 100 bar.
            seen_im[dup_idx] = (P, im)
            dedup_rows[dup_idx] = rec
    assert len(raw_rows) == exp_raw and len(dedup_rows) == exp_dedup
    arr = np.array(dedup_rows)
    med_rGG = float(np.median(arr[:, 7]))
    med_rNS = float(np.median(arr[:, 8]))
    mean_bGG = float(np.mean(arr[:, 6]))
    sd_bGG = float(np.std(arr[:, 6], ddof=1))
    assert med_rGG <= 0.011 and med_rNS <= 0.020 and 0.54 <= mean_bGG <= 0.57
    max_rGG = float(np.max(arr[:, 7]))
    dup_str = f" [removed archive dup: {dup_pairs}]" if dup_pairs else ""
    print(f"  High-P {Tk} K (N={len(dedup_rows)} dedup / {len(raw_rows)} raw, P={arr[:,1].min()/10:.1f}-{arr[:,1].max()/10:.1f} MPa): "
          f"L=[{arr[:,2].min():+.2f},{arr[:,2].max():+.2f}], W={np.mean(arr[:,3]):.3f}, "
          f"w1/2={np.mean(arr[:,4]):.3f}, b20={nanmed(arr[:,5]):.4f}, "
          f"bGG={mean_bGG:.4f}+/-{sd_bGG:.4f}, med rGG05={med_rGG:.4f} (max={max_rGG:.4f}, no-shift={med_rNS:.4f}){dup_str}")
    sub_iso = arr[(arr[:, 2] >= 0.7) & (arr[:, 2] <= 2.0)]
    iso_summary.append((f"High-P {Tk} K ({sub_iso[:,1].min()/10:.0f}-{sub_iso[:,1].max()/10:.0f} MPa)", len(sub_iso), sub_iso))

print("  Matched-isochronal comparison (log10 nu_max in [0.7, 2.0]):")
iso_bggs = []
iso_Ws = []
for label, n_i, sub in iso_summary:
    mW, mWR, mb20, mbGG, mrGG, mrNS = (
        float(np.mean(sub[:, 3])), float(np.mean(sub[:, 4])), nanmed(sub[:, 5]),
        float(np.mean(sub[:, 6])), float(np.median(sub[:, 7])), float(np.median(sub[:, 8]))
    )
    iso_bggs.append(mbGG)
    iso_Ws.append(mW)
    print(f"    {label:<32} N={n_i}: W={mW:.3f}, w1/2={mWR:.3f}, b20={mb20:.4f}, bGG={mbGG:.4f}, med rGG={mrGG:.4f} (ns={mrNS:.4f})")
# Verify monotonic isochronal narrowing in beta_GG and W across 224 -> 253 -> 263 -> 283 K
assert iso_bggs[0] < iso_bggs[1] < iso_bggs[2] < iso_bggs[3]
assert iso_Ws[0] > iso_Ws[1] > iso_Ws[2] > iso_Ws[3]

print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.1f}s.")
