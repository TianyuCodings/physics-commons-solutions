#!/usr/bin/env python3
"""Offline verification script for Physics Commons PC-3234 (PC-003234).

Reproduces and asserts every theoretical identity and empirical measurement in
SOLUTION.md using Python 3 stdlib + numpy + scipy ONLY, with NO network access.
Loads 926 raw complex (freq, Re, Im) spectra from roskilde_complex_spectra.npz
(packed losslessly from 12 SHA-256-checksummed Roskilde Glass & Time ZIP archives).
"""
import os
import json
import time
import numpy as np
from scipy.special import gamma
from scipy.optimize import minimize_scalar, least_squares
from scipy.stats import spearmanr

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
    """Exact KWW(beta=0.5) susceptibility via Levy-1/2 relaxation-time density
    G(ln tau) = (1/(2*sqrt(pi))) * sqrt(tau) * exp(-tau/4)."""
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

S_GRID = np.linspace(-0.35, 0.35, 29)  # 0.025 dec step -> parabolic refine

def min_rmse_shift(xw, yw, fn, beta):
    """Fast accurate shift-minimized log10 RMSE (matches minimize_scalar to <1e-5)."""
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
    # Coarse search on BETAS subset (every 0.04) then bounded Brent refinement
    b_coarse = np.arange(0.18, 0.99, 0.06)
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

# ==============================================================================
# PART 1: EXACT THEOREMS 1-4 VERIFICATION
# ==============================================================================
print("=== PART 1: EXACT VERIFICATION OF THEOREMS 1-4 ===")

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
print(f"[Theorem 1b] Exact CC(0.5) limit: W={cc05['W']:.5f}, sL(-0.8)={cc05['sL_m08']:.5f}, b15={cc05['b15']:.5f}, b20={cc05['b20']:.5f}")

W_TH = np.logspace(-6, 10, 3201)
PHI_GG05 = phi_gg(W_TH, 2.0, 0.5, u_min=-34.0, u_max=6.0, n_pts=2401)
PHI_CD05 = (1.0 + 1j * W_TH) ** (-0.5)
XR = np.linspace(-0.8, 1.5, 231)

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
TH1_DL = np.array([(exact_metrics(W_TH, -PHI_GG05.imag if R == 0 else (1.0 / (1.0 + R * PHI_GG05)).imag)["lw0"] - m_gg0["lw0"]) for R in R_DENSE])

# Theorem 2: Exact two-mode self+cross electric-modulus double-bind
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
    for Rs in np.logspace(-0.2, 1.5, 18):
        if (gK - 1.0) / (1.0 + gK * Rs) > 0.20 + 1e-12:
            continue
        Rc = (gK - 1.0) * Rs
        for r in np.logspace(-3.0, np.log10(0.25), 14):
            eps = 1.0 + Rs * PHI_S + Rc / (1.0 + 1j * W_2M / (r * W_S))
            Mi = (1.0 / eps).imag
            ly = np.log10(np.maximum(Mi, 1e-300))
            im = int(np.argmax(ly))
            if im < 5 or im > len(ly) - 5:
                continue
            # Fast 3-pt quadratic peak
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
print("[Theorem 2] Double-bind min RMSE(M'', GG(2,0.5)) for dMc/dMs<=0.20, r<=0.25: "
      + ", ".join(f"gK={k}:{v:.4f}" for k, v in th2_min_rgg.items()) + " (all > 0.025)")

# Theorem 3: Shear compliance-to-modulus large-R_J Cole-Cole(0.5) limit
J_HOD_100 = 1.0 + 1.0 / (1j * W_TH) + 100.0 / (1.0 + np.sqrt(1j * W_TH))
J_GG_100 = 1.0 + 1.0 / (1j * W_TH) + 100.0 * PHI_GG05
m_sh_hod = exact_metrics(W_TH, (1.0 / J_HOD_100).imag)
m_sh_gg = exact_metrics(W_TH, (1.0 / J_GG_100).imag)
assert abs(m_sh_hod["W"] - cc05["W"]) < 1e-3 and m_sh_hod["rCC"] < 1e-4
assert abs(m_sh_gg["W"] - cc05["W"]) < 1e-3 and m_sh_gg["rCC"] < 1e-4
print(f"[Theorem 3] Shear G'' at R_J=100: HOD W={m_sh_hod['W']:.4f} (rCC={m_sh_hod['rCC']:.5f}), "
      f"GG-ret W={m_sh_gg['W']:.4f} (rCC={m_sh_gg['rCC']:.5f})")

# Theorem 4: Universal (W, b20) width ceiling for beta=1/2 self + pure Debye cross (vectorized over gK!)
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
        # Broadcast (n_gK, n_w)
        loss_mat = (1.0 - f_vec)[:, None] * S[None, :] + f_vec[:, None] * D[None, :]
        ly_mat = np.log10(np.maximum(loss_mat, 1e-300))
        ims = np.argmax(ly_mat, axis=1)
        # Central difference derivative d(ly)/d(lw)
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
                # Left and right half-height crossings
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
        print(f"[Theorem 4a] GG(2,0.5)+Debye non-monotonic dip min b20 = {min_b20_dip:.4f} (< 0.4678)")
print("[Theorem 4b] Universal beta=1/2 + Debye FWHM ceiling (b20>=0.574 / >=0.603): "
      + ", ".join(f"{k}: {v[0]:.4f} / {v[1]:.4f}" for k, v in th4_bounds.items()))

# ==============================================================================
# PART 2: EMPIRICAL VERIFICATION ON 926 RAW COMPLEX ROSKILDE SPECTRA
# ==============================================================================
print("\n=== PART 2: EMPIRICAL VERIFICATION ON RAW COMPLEX ROSKILDE SPECTRA ===")
npz_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roskilde_complex_spectra.npz")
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
    return {
        "L": lf0, "W": float(W), "sL": float(sL), "b15": float(b15), "b20": float(b20),
        "r_gg05": r_gg05, "r_gg05_ns": r_gg05_ns, "r_cc05": r_cc05,
        "b_gg": b_gg, "full_cov": bool(x[0] <= -0.8 and x[-1] >= 1.5),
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

# --- 2A. Paired calibrated dielectric eps'' vs M'' (<=100 kHz) ---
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
    diel_by.setdefault(liq, []).append({"T": T, "R": R, "dL": dL, "e": ae, "M": am})

uniq_nm = []
for liq, items in sorted(diel_by.items(), key=lambda kv: nanmed([x["R"] for x in kv[1]])):
    if liq in MONO or liq in ("DC704_09", "Squalane_21"):
        continue
    uniq_nm.append((
        liq, len(items), nanmed([x["R"] for x in items]), nanmed([x["dL"] for x in items]),
        nanmed([x["e"]["W"] for x in items]), nanmed([x["M"]["W"] for x in items]),
        nanmed([x["e"]["sL"] for x in items]), nanmed([x["M"]["sL"] for x in items]),
        nanmed([x["e"]["b15"] for x in items]), nanmed([x["M"]["b15"] for x in items]),
        nanmed([x["M"]["r_gg05"] for x in items]), nanmed([x["M"]["r_cc05"] for x in items]),
    ))

assert len(uniq_nm) == 23
Rs = np.array([r[2] for r in uniq_nm])
dLs = np.array([r[3] for r in uniq_nm])
dW = np.array([r[5] - r[4] for r in uniq_nm])
dsL = np.array([r[7] - r[6] for r in uniq_nm])
db15 = np.array([r[9] - r[8] for r in uniq_nm])

rho_dL = spearmanr(Rs, dLs)
rho_dW = spearmanr(Rs[np.isfinite(dW)], dW[np.isfinite(dW)])
rho_dsL = spearmanr(Rs[np.isfinite(dsL)], dsL[np.isfinite(dsL)])
rho_db15 = spearmanr(Rs[np.isfinite(db15)], db15[np.isfinite(db15)])
assert rho_dL.statistic > 0.95 and rho_dL.pvalue < 1e-12
assert rho_dW.statistic > 0.85 and rho_dW.pvalue < 1e-6
assert rho_dsL.statistic < -0.80 and rho_dsL.pvalue < 1e-5
assert rho_db15.statistic < -0.95 and rho_db15.pvalue < 1e-12

hiR = [r for r in uniq_nm if r[2] >= 2.0]
assert len(hiR) == 8
n_cc_pass = sum(r[11] <= 0.025 for r in hiR)
n_gg_pass = sum(r[10] <= 0.025 for r in hiR)
med_rCC_hi = float(np.median([r[11] for r in hiR]))
med_rGG_hi = float(np.median([r[10] for r in hiR]))
assert n_cc_pass == 7 and n_gg_pass == 1 and med_rCC_hi < 0.016 and med_rGG_hi > 0.044
print(f"[Pillar 1: Dielectric M'' vs eps'', n=23 unique calibrated] "
      f"rho(R,dL)={rho_dL.statistic:+.4f} (p={rho_dL.pvalue:.2e}), "
      f"rho(R,dW)={rho_dW.statistic:+.4f}, rho(R,dsL)={rho_dsL.statistic:+.4f}, "
      f"rho(R,db15)={rho_db15.statistic:+.4f}")
print(f"  High-R (R>=2, n=8): CC(0.5) pass={n_cc_pass}/8 (med RMSE={med_rCC_hi:.4f}) vs GG(2,0.5) pass={n_gg_pass}/8 (med RMSE={med_rGG_hi:.4f})")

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
        print(f"  2E1H at 161.5K bimodal M'': Debye at logf={f1:.2f} (M''={m1:.4f}), alpha at logf={f2:.2f} (M''={m2:.4f}, ratio={m1/m2:.2f}x)")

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
    print(f"[Pillar 3A: Bulk {liq:<13}] N={len(items):2d}, R_kap={Rk:.3f}, dL={dL:+.3f} (Th1={dL_th:+.3f}), "
          f"bGG: {bGG_k:.3f}->{bGG_c:.3f}, rGG05: {rGG_k:.4f}->{rGG_c:.4f}")
assert nanmed([x["kap"]["r_gg05"] for x in bulk_by["126HT_bulk"]]) <= 0.025
assert nanmed([x["K"]["r_gg05"] for x in bulk_by["126HT_bulk"]]) > 0.035

# --- 2C. Complex Shear G* -> R_J & Theorem 3 across 16 unique pure liquids ---
def fit_hod(freq, gr, gi, lf0):
    o = np.argsort(freq); f, gr, gi = freq[o], gr[o], gi[o]
    x = np.log10(f) - lf0
    wf = (x >= -1.2) & (x <= 1.8) & (gr / gi > 0.03)
    if np.sum(wf) < 12:
        return np.nan, np.nan, np.nan
    fw, grw, giw = f[wf], gr[wf], gi[wf]
    w = 2.0 * np.pi * fw
    lgr, lgi = np.log10(grw), np.log10(giw)
    Ginf0 = float(np.max(grw)) * 1.3
    tau0 = 1.0 / (2.0 * np.pi * (10.0 ** lf0))
    p0 = [np.log10(Ginf0), np.log10(tau0), np.log10(2.0), np.log10(tau0)]
    lb = [np.log10(Ginf0) - 0.5, np.log10(tau0) - 3.0, -2.0, np.log10(tau0) - 4.0]
    ub = [np.log10(Ginf0) + 1.0, np.log10(tau0) + 3.0,  2.5, np.log10(tau0) + 4.0]
    def res(p):
        Ginf, tM, RJ, tr = 10.0 ** p[0], 10.0 ** p[1], 10.0 ** p[2], 10.0 ** p[3]
        Gm = Ginf / (1.0 + 1.0 / (1j * w * tM) + RJ / (1.0 + np.sqrt(1j * w * tr)))
        if np.any(Gm.real <= 0) or np.any(Gm.imag <= 0):
            return np.full(2 * len(w), 10.0)
        return np.concatenate([np.log10(Gm.real) - lgr, np.log10(Gm.imag) - lgi])
    sol = least_squares(res, p0, bounds=(lb, ub), max_nfev=300)
    return float(10.0 ** sol.x[2]), float(10.0 ** (sol.x[3] - sol.x[1])), float(np.sqrt(np.mean(sol.fun ** 2)))

shear_scans = get_scans("shear")
shear_by = {}
for ds, liq, T, P, f, re, im in shear_scans:
    ag = analyze_exp(f, im, max_freq=None, screen_cond=False)
    if ag is None:
        continue
    RJ, lam, crmse = fit_hod(f, re, im, ag["L"])
    shear_by.setdefault(liq, []).append({"ag": ag, "RJ": RJ, "lam": lam, "crmse": crmse})

uniq_sh_names = [k for k in shear_by if k not in ("DC704", "PPE", "Squalane", "PB20")]
assert len(uniq_sh_names) == 16
sh_rows = []
for k in uniq_sh_names:
    it = shear_by[k]
    sh_rows.append((k, len(it), nanmed([x["RJ"] for x in it]), nanmed([x["crmse"] for x in it]),
                    nanmed([x["ag"]["W"] for x in it]), nanmed([x["ag"]["sL"] for x in it]),
                    nanmed([x["ag"]["b_gg"] for x in it]), nanmed([x["ag"]["r_gg05"] for x in it]),
                    nanmed([x["ag"]["r_cc05"] for x in it])))

RJ_s = np.array([r[2] for r in sh_rows])
W_s = np.array([r[4] for r in sh_rows])
sL_s = np.array([r[5] for r in sh_rows])
rho_sh_W = spearmanr(RJ_s, W_s)
rho_sh_sL = spearmanr(RJ_s, sL_s)
med_crmse = float(np.median([r[3] for r in sh_rows]))
assert med_crmse < 0.006
assert rho_sh_W.statistic > 0.60 and rho_sh_W.pvalue < 0.01
assert rho_sh_sL.statistic < -0.65 and rho_sh_sL.pvalue < 0.005

hb_set = {"Glycerol", "PG", "126HT", "TPG", "2-butanol", "2E1H"}
vdw_set = {"DC704_13", "DC705", "PPE_13", "TPE", "Cumene"}
hb_sh = [r for r in sh_rows if r[0] in hb_set]
vdw_sh = [r for r in sh_rows if r[0] in vdw_set]
assert len(hb_sh) == 6 and sum(r[8] <= 0.025 for r in hb_sh) == 6 and sum(r[7] <= 0.025 for r in hb_sh) == 0
assert len(vdw_sh) == 5 and sum(r[7] <= 0.025 for r in vdw_sh) == 5
print(f"[Pillar 3B: Complex Shear, n=16 unique pure] med HOD complex RMSE={med_crmse:.4f}; "
      f"rho(R_J,G_W)={rho_sh_W.statistic:+.4f} (p={rho_sh_W.pvalue:.3g}), "
      f"rho(R_J,G_sL)={rho_sh_sL.statistic:+.4f} (p={rho_sh_sL.pvalue:.3g})")
print(f"  H-bonded/monoalcohol (n=6): med R_J={np.median([r[2] for r in hb_sh]):.2f}, "
      f"CC(0.5) pass=6/6 (med {np.median([r[8] for r in hb_sh]):.4f}) vs GG(2,0.5) pass=0/6 (med {np.median([r[7] for r in hb_sh]):.4f})")
print(f"  Apolar/weakly-polar vdW (n=5 incl. Cumene): med R_J={np.median([r[2] for r in vdw_sh]):.2f}, "
      f"GG(2,0.5) pass=5/5 (med {np.median([r[7] for r in vdw_sh]):.4f})")

# --- 2D. Pillar 4: Glycerol/TPG/126HT within-liquid K_F(T) sign-inversion + High-P DC704 up to 283K ---
def K_F(T, es, ei_fix):
    return T * (es - ei_fix) * (2.0 * es + ei_fix) / (es * (ei_fix + 2.0) ** 2)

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
    print(f"[Pillar 4A: Ambient {target} (N={len(rows)}, fixed ei={ei_fix})] "
          f"rho(K_F, bGG)={rho_kf_b.statistic:+.3f} (p={rho_kf_b.pvalue:.2e}), "
          f"W=[{min(r[4] for r in rows):.3f},{max(r[4] for r in rows):.3f}], b15=[{min(b15s):.3f},{max(b15s):.3f}]")
    if target == "Glycerol":
        for r in rows:
            if np.isfinite(r[3]):
                assert r[3] >= 0.573 and r[4] >= 1.540 > 1.46, f"Glycerol manifold check failed: {r}"
        print("  Glycerol violates universal CD/GG/KWW(0.5)+Debye width ceiling (<1.45) at all 8 b20-resolved temperatures (W=1.542..1.666)!")

hp_scans = get_scans("diel_hp")
for Tk, exp_N in [(253, 8), (263, 5), (283, 4)]:
    rows = []
    for ds, liq, T, P, f, re, im in hp_scans:
        if ds == "PhilMag88" and liq == f"DC704_{Tk}K":
            ae = analyze_exp(f, im, max_freq=1e5, screen_cond=True)
            if ae is not None and ae["full_cov"]:
                rows.append((P, ae["L"], ae["b_gg"], ae["r_gg05"], ae["r_gg05_ns"]))
    assert len(rows) == exp_N
    arr = np.array(rows)
    med_rGG = float(np.median(arr[:, 3]))
    mean_bGG = float(np.mean(arr[:, 2]))
    assert med_rGG <= 0.011 and 0.54 <= mean_bGG <= 0.57
    print(f"[Pillar 4B: High-P DC704 {Tk}K (PhilMag88, <=100kHz full-cov)] N={len(rows)}, "
          f"P={arr[:,0].min():.0f}-{arr[:,0].max():.0f} bar, L={arr[:,1].min():+.2f}..{arr[:,1].max():+.2f}, "
          f"bGG={mean_bGG:.4f}+/-{np.std(arr[:,2], ddof=1):.4f}, med rGG05={med_rGG:.4f} (no-shift={np.median(arr[:,4]):.4f})")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.1f}s.")
