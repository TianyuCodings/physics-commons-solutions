#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-3326 (PC-003326),
revised for issue #11908:
"Nature of the pseudogap quantum critical point p* and missing diverging
length scale in hole-doped cuprates"

Reproduces every mathematical identity, statistical audit, thermodynamic bound,
fixed- vs temperature-dependent-parameter test (Zhu et al. 2023, Arpaia et al.
2023, Caprara et al. 2022), non-equilibrium Arrhenius spin-glass timescale
analysis (Missiaen et al. 2025, Campbell et al. 2025), and electron-doped NCCO
comparison (Motoyama et al. 2007) reported in SOLUTION.md and CHANGES.md,
using only Python 3 standard library, numpy, and scipy.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import curve_fit, minimize, brentq
from scipy.special import polygamma, gammaln, k0
from scipy.stats import t as t_dist, chi2 as chi2_dist

t_start = time.time()

# Exact SI / CODATA 2018 physical constants
kB = 0.08617333262145179         # meV / K
hbar_meV_s = 6.582119569e-13     # meV * s
R_gas = 8314.46261815324         # mJ / (mol K)
EV_PER_UC_TO_MJ_MOL = R_gas / (kB * 1e-3)  # 9.648533212e7 mJ/mol per eV/u.c.
ZETA3 = 1.2020569031595942       # zeta(3)
GLAISHER_A = 1.2824271291006226  # Glaisher-Kinkelin constant A = exp(1/12 - zeta'(-1))
Z50 = 0.6744897501960817         # Standard normal 75th percentile (50% CI half-width)

print("=" * 78)
print("SECTION 1: THEOREM 1 — EXACT AUDIT OF HUANG ET AL. (arXiv:2602.11011)")
print("=" * 78)

# Complete 14-point dataset extracted verbatim from Fig_s8.pdf and SI Sec. 1
# Columns: nominal_x, icp_x, sigma_x, T(K), m(meV), sigma_m_50CI, Gamma(meV), sigma_G_50CI
RAW_HUANG = [
    (0.12, 0.120, 0.005,  24, 14.67,   0.057,  8.32,   0.048),
    (0.12, 0.120, 0.005,  28, 14.40,   0.090,  9.31,   0.074),
    (0.12, 0.120, 0.005,  50, 16.74,   0.125, 11.73,   0.104),
    (0.12, 0.120, 0.005, 100, 19.99,   0.265, 14.97,   0.236),
    (0.15, 0.145, 0.005,  24, 12.11,   0.187, 11.99,   0.121),
    (0.15, 0.145, 0.005,  38, 12.04,   0.093, 13.00,   0.059),
    (0.15, 0.145, 0.005,  50, 13.69,   0.106, 12.93,   0.0765),
    (0.15, 0.145, 0.005,  80, 15.787,  0.121, 14.977,  0.0921),
    (0.15, 0.145, 0.005, 140, 18.32,   0.201, 20.85,   0.145),
    (0.17, 0.166, 0.004,  24,  8.4172, 0.521, 25.327,  0.132),
    (0.17, 0.166, 0.004,  31,  9.03,   1.060, 29.45,   0.269),
    (0.17, 0.166, 0.004,  50, 10.407,  1.120, 29.01,   0.333),
    (0.17, 0.166, 0.004,  80, 12.38,   0.623, 29.02,   0.230),
    (0.18, 0.182, 0.008,  24,  6.1622, 1.190, 25.964,  0.225),
]
arr = np.array(RAW_HUANG, dtype=float)
x_nom, x_icp, sx, T_h, m_h, sm50, G_h, sG50 = arr.T
sm1 = sm50 / Z50  # 1-sigma Gaussian uncertainties on m (meV)


def S_T_sym_matsubara(cq, m, G, T, N_mats=40000):
    """Exact Matsubara sum for S_T^sym(q) = (1/pi) int_0^inf coth(w/(2kT)) Im chi(q,w) dw."""
    kT = kB * T
    n = np.arange(1, N_mats + 1, dtype=float)
    wn = 2.0 * np.pi * n * kT
    w_sq = m**2 + cq**2
    s0 = kT / (w_sq + G**2)
    s_pos = 2.0 * kT * np.sum(1.0 / (w_sq + (G + wn)**2))
    u_cut = G + 2.0 * np.pi * (N_mats + 0.5) * kT
    w = math.sqrt(w_sq)
    tail = (1.0 / (np.pi * w)) * math.atan(w / u_cut) if w > 1e-12 else 1.0 / (np.pi * u_cut)
    return s0 + s_pos + tail


def xi2_T_over_c(m, G, T, N_mats=40000):
    """Exact second-moment correlation length xi_2(m, Gamma, T) / c."""
    kT = kB * T
    n = np.arange(1, N_mats + 1, dtype=float)
    wn = 2.0 * np.pi * n * kT
    w_sq = m**2
    d0 = 1.0 / (w_sq + G**2)
    d_pos = 2.0 * np.sum(1.0 / (w_sq + (G + wn)**2))
    u_cut = G + 2.0 * np.pi * (N_mats + 0.5) * kT
    w = abs(m)
    d_tail = (1.0 / (np.pi * kT)) * ((math.atan(w / u_cut) / w) if w > 1e-12 else (1.0 / u_cut))

    n0 = 1.0 / (w_sq + G**2)**2
    n_pos = 2.0 * np.sum(1.0 / (w_sq + (G + wn)**2)**2)
    if w > 1e-9:
        int_tail = (1.0 / (2.0 * w_sq)) * (math.atan(w / u_cut) / w - u_cut / (w_sq + u_cut**2))
    else:
        int_tail = 1.0 / (3.0 * u_cut**3)
    n_tail = (1.0 / (np.pi * kT)) * int_tail
    return math.sqrt((n0 + n_pos + n_tail) / (d0 + d_pos + d_tail))


def xi_hwhm_over_c(m, G, T):
    """Inverse HWHM of S_T^sym(q) in units of 1/c."""
    S0 = S_T_sym_matsubara(0.0, m, G, T, N_mats=6000)
    cq_half = brentq(
        lambda cq: S_T_sym_matsubara(cq, m, G, T, N_mats=6000) - 0.5 * S0,
        0.0, 5.0 * math.sqrt(m**2 + G**2)
    )
    return 1.0 / cq_half


def w_peak_imchi(m, G):
    """Exact peak position of Im chi_CDW(0, w) = 2Gw / [(w0^2 - w^2)^2 + 4 G^2 w^2]."""
    w0_sq = m**2 + G**2
    disc = (w0_sq - 2.0 * G**2)**2 + 3.0 * w0_sq**2
    return math.sqrt(((w0_sq - 2.0 * G**2) + math.sqrt(disc)) / 3.0)


# 1A. Verify Theorem 1 identities numerically
max_rel_err_fdt = 0.0
for idx in [0, 4, 9, 13]:
    m0, G0, T0 = m_h[idx], G_h[idx], T_h[idx]
    for cq in [0.0, 10.0, 25.0]:
        w0_sq = m0**2 + G0**2 + cq**2
        def fdt(w):
            x = w / (2.0 * kB * T0)
            coth_v = 1.0 / math.tanh(x) if x < 50.0 else 1.0
            return (1.0 / np.pi) * coth_v * (2.0 * G0 * w) / ((w0_sq - w**2)**2 + 4.0 * G0**2 * w**2)
        num_v, _ = quad(fdt, 0.0, np.inf, limit=400, epsabs=1e-13, epsrel=1e-12)
        mat_v = S_T_sym_matsubara(cq, m0, G0, T0, N_mats=25000)
        max_rel_err_fdt = max(max_rel_err_fdt, abs(num_v - mat_v) / num_v)
assert max_rel_err_fdt < 1e-11, f"FDT Matsubara mismatch: {max_rel_err_fdt}"
print(f"[PASS] Theorem 1 Matsubara identity vs FDT quadrature: max rel err = {max_rel_err_fdt:.2e}")

# Verify exact T=0 real-space decay rate kappa*c = sqrt(m^2 + G^2) (at m=6.1622, G=25.964, c=1)
m_test, G_test = 6.1622, 25.964
w0_test = math.sqrt(m_test**2 + G_test**2)
def G0_realspace(r, m, G):
    val, _ = quad(lambda u: k0(r * math.sqrt(m**2 + u**2)), G, G + 40.0 / r, limit=200, epsabs=1e-15, epsrel=1e-12)
    return val / (2.0 * np.pi**2)

r1, r2 = 0.5, 0.8
g1, g2 = G0_realspace(r1, m_test, G_test), G0_realspace(r2, m_test, G_test)
kappa_eff_r = -(math.log(g2 * r2**1.5) - math.log(g1 * r1**1.5)) / (r2 - r1)
rel_err_kappa = abs(kappa_eff_r - w0_test) / w0_test
assert rel_err_kappa < 0.02, f"Real-space decay rate mismatch: {kappa_eff_r} vs {w0_test}"
print(f"[PASS] T=0 real-space G_0(r) asymptotic decay rate (m=6.16, G=25.96, c=1): "
      f"kappa_eff*c = {kappa_eff_r:.3f} vs exact w0 = {w0_test:.3f} (claimed m = {m_test:.2f})")

# Verify T=0, m=0 exact limit c/xi_2(0, G, 0) = sqrt(3)*G
xi2_m0_lowT = xi2_T_over_c(0.0, 26.0, 0.01, N_mats=60000)
xi2_exact_m0 = 1.0 / (math.sqrt(3.0) * 26.0)
rel_err_xi2_m0 = abs(xi2_m0_lowT - xi2_exact_m0) / xi2_exact_m0
assert rel_err_xi2_m0 < 1e-4, f"xi_2(0,G,0) mismatch: {rel_err_xi2_m0}"
print(f"[PASS] Exact m=0, T->0 limit: c/xi_2 = {1.0/xi2_m0_lowT:.4f} vs sqrt(3)*G = {1.0/xi2_exact_m0:.4f} meV")

# 1B. Print complete 14-point table & verify strict inequality c/xi_2 > c/xi_stat = w0 > G everywhere
print("\nTable 1A: Complete 14-point diagnostic audit of Huang et al. (2602.11011, Fig. S8)")
print("  x_icp  T(K)    m      G     w0   G/w0  G_low w_peak  c/xi_2  c/xi_HW   S_T(0)")
for i in range(len(arr)):
    w0 = math.sqrt(m_h[i]**2 + G_h[i]**2)
    Glow = w0**2 / (2.0 * G_h[i])
    wp = w_peak_imchi(m_h[i], G_h[i])
    x2_inv = 1.0 / xi2_T_over_c(m_h[i], G_h[i], T_h[i])
    xhw_inv = 1.0 / xi_hwhm_over_c(m_h[i], G_h[i], T_h[i])
    ST0 = S_T_sym_matsubara(0.0, m_h[i], G_h[i], T_h[i], N_mats=15000)
    assert x2_inv > w0 > G_h[i], "Strict inequality c/xi_2 > c/xi_stat > G violated!"
    print(f"  {x_icp[i]:.3f}  {T_h[i]:3.0f}  {m_h[i]:5.2f}  {G_h[i]:5.2f}  {w0:5.2f}  "
          f"{G_h[i]/w0:.3f}  {Glow:5.2f}  {wp:5.2f}   {x2_inv:5.2f}    {xhw_inv:5.2f}   {ST0:.5f}")

idx24 = [0, 4, 9, 13]
w0_24 = np.sqrt(m_h[idx24]**2 + G_h[idx24]**2)
x2_24 = np.array([xi2_T_over_c(m_h[i], G_h[i], 24.0) for i in idx24])
xhw_24 = np.array([xi_hwhm_over_c(m_h[i], G_h[i], 24.0) for i in idx24])
ST0_24 = np.array([S_T_sym_matsubara(0.0, m_h[i], G_h[i], 24.0) for i in idx24])

print("\nTable 1B: T = 24 K velocity-normalized length ratios (xi/c) normalized to x = 0.120")
print("  (Physical xi ratios equal (xi/c) ratios ONLY under the doping-independent c assumption!)")
for k, i in enumerate(idx24):
    print(f"  x={x_icp[i]:.3f}: claimed (1/m)={m_h[0]/m_h[i]:.3f} | "
          f"(xi_stat/c)={w0_24[0]/w0_24[k]:.3f} | (xi_2/c)={x2_24[k]/x2_24[0]:.3f} | "
          f"(xi_HW/c)={xhw_24[k]/xhw_24[0]:.3f} | chi(0,0)={(w0_24[0]/w0_24[k])**2:.3f} | "
          f"S_24K(0)={ST0_24[k]/ST0_24[0]:.3f}")

f_stat = w0_24[-1] / w0_24[0]
f_xi2  = x2_24[0] / x2_24[-1]
f_xhw  = xhw_24[0] / xhw_24[-1]
f_m    = m_h[0] / m_h[idx24[-1]]
assert abs(f_stat - 1.582) < 0.002 and abs(f_xi2 - 1.709) < 0.002 and abs(f_xhw - 1.791) < 0.002
print(f"\nVelocity-dependence sensitivity between x=0.120 and x=0.182 (T=24 K):")
print(f"  Increase in c/xi (= shrinkage of xi/c, or of xi if c=const): "
      f"stat={f_stat:.3f}x, xi_2={f_xi2:.3f}x, HWHM={f_xhw:.3f}x")
print(f"  Required c(0.182)/c(0.120) just to keep xi CONSTANT:         "
      f"stat={f_stat:.3f}x, xi_2={f_xi2:.3f}x, HWHM={f_xhw:.3f}x")
print(f"  Required c(0.182)/c(0.120) to match claimed {f_m:.3f}x growth: "
      f"stat={f_m*f_stat:.3f}x, xi_2={f_m*f_xi2:.3f}x, HWHM={f_m*f_xhw:.3f}x")
print(f"  Required c(x -> x_c) for diverging xi at finite Gamma~26 meV: c -> infinity")

# 1C. Specific heat of Huang et al. Eq. (1) and clean (d=2, z=1) O(4) QCP
def C_dho_1mode(w0_sq, G, T):
    """Exact single-mode DHO specific heat C/kB for [w0^2 - w^2 - 2iGw]^{-1}."""
    def integrand(w):
        x = w / (kB * T)
        if x > 500.0:
            return 0.0
        Cosc = (x**2 * math.exp(x)) / (math.exp(x) - 1.0)**2 if x > 1e-6 else 1.0
        dos = (1.0 / np.pi) * 2.0 * G * (w0_sq + w**2) / ((w0_sq - w**2)**2 + 4.0 * G**2 * w**2)
        return Cosc * dos
    val, _ = quad(integrand, 0.0, 40.0 * kB * T, limit=200)
    return val

for m_t, G_t in [(6.1622, 25.964), (0.0, 26.0)]:
    c_num = C_dho_1mode(m_t**2 + G_t**2, G_t, 0.5) * R_gas / 0.5
    c_ana = (np.pi * R_gas * kB / 3.0) / ((m_t**2 + G_t**2) / (2.0 * G_t))
    assert abs(c_num - c_ana) / c_ana < 2e-4
print(f"\n[PASS] DHO T->0 limit gamma = pi*R*kB/(3*G_low) verified (< 2e-4)")

hc_huang = 390.0  # meV A (omega0 * xi = 17.72 * 22 A from Huang et al. PRX 2021 at x=0.145, 38 K)
a_lsco = 3.77     # A
def gamma_huang_2d(m, G, T, hc=390.0, N_comp=4, a=3.77):
    q_max = math.sqrt(np.pi) / a  # 4 disks fill 100% of BZ
    val, _ = quad(lambda q: q * C_dho_1mode(m**2 + G**2 + (hc * q)**2, G, T), 0.0, q_max, limit=100)
    return N_comp * R_gas * (a**2 / (2.0 * np.pi)) * val / T

g_h_vals = [gamma_huang_2d(0.0, 26.0, Tv) for Tv in [0.5, 2.0, 10.0, 24.0]]
print(f"2D BZ-integrated Huang Eq.(1) (m=0, G=26 meV, hc=390 meV A, N=4):")
print(f"  gamma(0.5, 2, 10, 24 K) = {[round(v, 4) for v in g_h_vals]} mJ/(mol K^2) "
      f"(Delta[0.5->10 K] = {g_h_vals[2]-g_h_vals[0]:+.4f})")
assert abs(g_h_vals[2] - g_h_vals[0]) < 0.02

print("Clean (d=2, z=1) O(4) hyperscaling gamma_O(4)(T) [hc = 390 meV A]:")
for Tv in [0.5, 2.0, 10.0]:
    g_free = (3.0 * ZETA3 / np.pi) * 4.0 * R_gas * (kB * a_lsco / hc_huang)**2 * Tv
    print(f"  T={Tv:4.1f} K: free = {g_free:.5f}, interacting (~0.8x) = {0.8*g_free:.5f} mJ/(mol K^2)")

print("\n" + "=" * 78)
print("SECTION 2: RG SCALING & STATISTICAL AUDIT OF arXiv:2602.11011")
print("=" * 78)

sample_idx = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3])
x_samp = np.array([0.120, 0.145, 0.166, 0.182])
sx_samp = np.array([0.005, 0.005, 0.004, 0.008])

def f_huang(XT, A, xc, nu, B):
    xx, tt = XT
    return A * np.maximum(xc - xx, 1e-12)**nu + B * tt**nu

def f_rg_lin(XT, A, xc, znu, cT):
    xx, tt = XT
    return A * np.maximum(xc - xx, 1e-12)**znu + cT * kB * tt

def f_free_b(XT, A, xc, a, cT, b):
    xx, tt = XT
    return A * np.maximum(xc - xx, 1e-12)**a + cT * (kB * tt)**b

def f_csy(XT, A, xc, znu, alphaT):
    xx, tt = XT
    d0 = A * np.maximum(xc - xx, 1e-12)**znu
    kT = alphaT * kB * tt
    return 2.0 * kT * np.arcsinh(0.5 * np.exp(np.clip(d0 / (2.0 * kT), -50.0, 50.0)))

popt_h, pcov_h = curve_fit(f_huang, (x_icp, T_h), m_h, p0=[82.0, 0.195, 0.74, 0.25], maxfev=20000)
perr_h = np.sqrt(np.diag(pcov_h))
t95_10 = t_dist.ppf(0.975, 10)
chi2_h_1sig = float(np.sum(((m_h - f_huang((x_icp, T_h), *popt_h)) / sm1)**2))
p_h_1sig = float(chi2_dist.sf(chi2_h_1sig, 10))
assert abs(popt_h[2] - 0.744) < 0.005 and abs(perr_h[2] - 0.086) < 0.005
print(f"Unweighted ICP-AES reproduction of Huang et al.:")
print(f"  A={popt_h[0]:.2f}±{perr_h[0]:.2f}, xc={popt_h[1]:.4f}±{perr_h[1]:.4f}, "
      f"nu={popt_h[2]:.3f}±{perr_h[2]:.3f}, B={popt_h[3]:.3f}±{perr_h[3]:.3f}")
print(f"  Published (SI p.4, mislabeled '95% CI'): A=81.68±16.2, xc=0.195±0.007, nu=0.74±0.08, B=0.25±0.11")
print(f"  True 95% t-CI (dof=10, t={t95_10:.3f}) BEFORE sx: [{popt_h[2]-t95_10*perr_h[2]:.3f}, {popt_h[2]+t95_10*perr_h[2]:.3f}]")
print(f"  Weighted chi2 (1-sigma sm) = {chi2_h_1sig:.2f} (dof=10, p = {p_h_1sig:.2e})")

for lbl_x, xv in [("ICP-AES", x_icp), ("Nominal", x_nom)]:
    print(f"\nModel fits ({lbl_x} dopings):")
    for name, fn, p0 in [
        ("Huang (T^nu) [unw]", f_huang, [82, 0.195, 0.74, 0.25]),
        ("Huang (T^nu) [wgt]", f_huang, [82, 0.195, 0.74, 0.25]),
        ("RG T^1 add   [unw]", f_rg_lin, [82, 0.200, 0.72, 0.73]),
        ("RG T^1 add   [wgt]", f_rg_lin, [82, 0.200, 0.72, 0.73]),
        ("Free T^b     [wgt]", f_free_b, [82, 0.195, 0.74, 1.0, 0.7]),
        ("2+1D CSY     [unw]", f_csy, [80, 0.199, 0.65, 1.15]),
        ("2+1D CSY     [wgt]", f_csy, [80, 0.199, 0.65, 1.15]),
    ]:
        if "[wgt]" in name:
            p, c = curve_fit(fn, (xv, T_h), m_h, p0=p0, sigma=sm1, absolute_sigma=True, maxfev=40000)
        else:
            p, c = curve_fit(fn, (xv, T_h), m_h, p0=p0, maxfev=40000)
        e = np.sqrt(np.diag(c))
        r = m_h - fn((xv, T_h), *p)
        c2 = float(np.sum((r / sm1)**2))
        print(f"  {name}: nu/a={p[2]:.3f}±{e[2]:.3f}, xc={p[1]:.4f}±{e[1]:.4f}, "
              f"rms={math.sqrt(float(np.mean(r**2))):.3f} meV, chi2={c2:.1f} (dof={len(m_h)-len(p)})"
              + (f", b={p[4]:.3f}±{e[4]:.3f}" if len(p) == 5 else ""))

def best_joint(fn, p0_full, sigma_floor=0.0):
    s_eff = np.sqrt(sm1**2 + sigma_floor**2)
    def obj(u):
        A, xc, nu, B, dx0, dx1, dx2, dx3 = u
        xs = x_samp + np.array([dx0, dx1, dx2, dx3])
        xx = xs[sample_idx]
        if xc <= np.max(xx) + 1e-4 or A <= 0 or B < 0 or nu <= 0.05:
            return 1e12
        pred = fn((xx, T_h), A, xc, nu, B)
        return float(np.sum(((m_h - pred) / s_eff)**2) + np.sum((np.array([dx0, dx1, dx2, dx3]) / sx_samp)**2))
    res = minimize(obj, list(p0_full) + [0.0, 0.0, 0.0, 0.0], method="Nelder-Mead", options={"maxiter": 25000})
    return minimize(obj, res.x, method="BFGS")

def exact_profile_chi2(fn, nu_grid, p0_rest, sigma_floor=0.34):
    s_eff = np.sqrt(sm1**2 + sigma_floor**2)
    vals = []
    for nu_fix in nu_grid:
        def obj(u):
            A, xc, B, dx0, dx1, dx2, dx3 = u
            xs = x_samp + np.array([dx0, dx1, dx2, dx3])
            xx = xs[sample_idx]
            if xc <= np.max(xx) + 1e-4 or A <= 0 or B < 0:
                return 1e12
            pred = fn((xx, T_h), A, xc, nu_fix, B)
            return float(np.sum(((m_h - pred) / s_eff)**2) + np.sum((np.array([dx0, dx1, dx2, dx3]) / sx_samp)**2))
        res = minimize(obj, list(p0_rest) + [0.0, 0.0, 0.0, 0.0], method="Nelder-Mead",
                       options={"maxiter": 15000, "xatol": 1e-6, "fatol": 1e-6})
        res = minimize(obj, res.x, method="BFGS")
        vals.append(res.fun)
    return np.array(vals)

print("\nExact correlated per-crystal profile-chi2 (propagating ICP-AES sx + sm1 + 0.34 meV floor):")
nu_grid = np.linspace(0.35, 1.35, 41)
for name, fn, p0 in [("Huang (T^nu)", f_huang, [82, 0.195, 0.74, 0.25]),
                     ("RG T^1 add  ", f_rg_lin, [82, 0.200, 0.72, 0.73])]:
    r0 = best_joint(fn, p0, sigma_floor=0.0)
    r_fl = best_joint(fn, p0, sigma_floor=0.34)
    c2_prof = exact_profile_chi2(fn, nu_grid, [r_fl.x[0], r_fl.x[1], r_fl.x[3]], sigma_floor=0.34)
    dc2 = c2_prof - np.min(c2_prof)
    in68 = nu_grid[dc2 <= 1.0]
    in95 = nu_grid[dc2 <= 3.841]
    print(f"  {name}: no-floor chi2={r0.fun:.2f} (nu={r0.x[2]:.3f}) | "
          f"floor chi2={np.min(c2_prof):.2f}, best nu={nu_grid[np.argmin(c2_prof)]:.3f}, "
          f"68% CI=[{in68[0]:.3f}, {in68[-1]:.3f}], 95% CI=[{in95[0]:.3f}, {in95[-1]:.3f}]")

rng = np.random.default_rng(202603326)
N_mc = 2000
print(f"\nCorrelated per-crystal Monte Carlo (N={N_mc} draws, fixed seed=202603326):")
for name, fn, p0 in [("Huang (T^nu) [unw MC]", f_huang, [82, 0.195, 0.74, 0.25]),
                     ("RG T^1 add   [unw MC]", f_rg_lin, [82, 0.200, 0.72, 0.73])]:
    nus_mc = []
    for _ in range(N_mc):
        xs_draw = x_samp + rng.normal(0.0, sx_samp)
        if not np.all(np.diff(xs_draw) > 0.002):
            continue
        xx_draw = xs_draw[sample_idx]
        m_draw = m_h + rng.normal(0.0, sm1)
        try:
            p_mc, _ = curve_fit(fn, (xx_draw, T_h), m_draw, p0=p0,
                                bounds=([1.0, np.max(xx_draw) + 1e-4, 0.1, 0.0], [500.0, 0.30, 2.5, 20.0]),
                                maxfev=6000)
            if 0.15 < p_mc[2] < 2.4:
                nus_mc.append(p_mc[2])
        except Exception:
            pass
    nus_mc = np.array(nus_mc)
    q025, q16, q50, q84, q975 = np.percentile(nus_mc, [2.5, 16.0, 50.0, 84.0, 97.5])
    assert q16 < 0.630 and q84 > 0.748, "Expected MC 68% CI to span Ising..O(4)!"
    print(f"  {name} (n_conv={len(nus_mc)}): median={q50:.3f}, "
          f"68% CI=[{q16:.3f}, {q84:.3f}], 95% CI=[{q025:.3f}, {q975:.3f}]")

print("\n" + "=" * 78)
print("SECTION 3: LEMMA 2.1, THEOREM 2A & FIXED- VS T-DEPENDENT PARAMETER TESTS")
print("=" * 78)

def K_exact(y):
    y = np.asarray(y, dtype=float)
    return y**2 * (polygamma(1, y) - 1.0 / y - 0.5 / y**2)

def F_exact(y):
    """Exact thermal free-energy kernel F(y), using Stirling series for y > 50."""
    y_arr = np.asarray(y, dtype=float)
    scalar = (y_arr.ndim == 0)
    y_arr = np.atleast_1d(y_arr)
    out = np.empty_like(y_arr)
    hi = y_arr > 50.0
    if np.any(~hi):
        yl = y_arr[~hi]
        out[~hi] = gammaln(yl) - (yl - 0.5) * np.log(yl) + yl - 0.5 * np.log(2.0 * np.pi)
    if np.any(hi):
        yh = y_arr[hi]
        inv = 1.0 / yh
        inv2 = inv * inv
        out[hi] = inv * (1.0/12.0 - inv2*(1.0/360.0 - inv2*(1.0/1260.0 - inv2/1680.0)))
    return float(out[0]) if scalar else out

def F_prime_exact(y):
    """Exact derivative F'(y) = psi(y) - ln(y) + 1/(2y), Stirling series for y > 50."""
    y_arr = np.asarray(y, dtype=float)
    scalar = (y_arr.ndim == 0)
    y_arr = np.atleast_1d(y_arr)
    out = np.empty_like(y_arr)
    hi = y_arr > 50.0
    if np.any(~hi):
        yl = y_arr[~hi]
        out[~hi] = polygamma(0, yl) - np.log(yl) + 0.5 / yl
    if np.any(hi):
        yh = y_arr[hi]
        inv2 = 1.0 / (yh * yh)
        out[hi] = -inv2 * (1.0/12.0 - inv2*(1.0/120.0 - inv2*(1.0/252.0 - inv2/240.0)))
    return float(out[0]) if scalar else out

def S_log_inf(y0):
    return 1.0 - 6.0 * y0 * float(K_exact(y0))

# 3A. Verify Lemma 2.1 & Glaisher-Kinkelin constants
max_k_err = 0.0
for y in [0.02, 0.1, 0.5, 1.5, 5.0, 20.0]:
    u = 2.0 * np.pi * y
    val, _ = quad(lambda x: (1.0 / np.pi) * (x**2 * math.exp(x) / (math.exp(x) - 1.0)**2) * (u / (u**2 + x**2)),
                  0.0, 50.0, limit=300, epsabs=1e-14, epsrel=1e-13)
    max_k_err = max(max_k_err, abs(val - float(K_exact(y))) / val)
assert max_k_err < 1e-12
print(f"[PASS] Lemma 2.1 exact trigamma K(y) vs quadrature: max rel err = {max_k_err:.2e}")

Y_big = 200.0
int_F, _ = quad(F_exact, 0.0, Y_big, limit=300, epsabs=1e-13, epsrel=1e-12)
CF0_num = int_F - (1.0 / 12.0) * math.log(Y_big) - 1.0 / (720.0 * Y_big**2)
CF0_exact = math.log(GLAISHER_A)

int_K, _ = quad(K_exact, 0.0, Y_big, limit=300, epsabs=1e-13, epsrel=1e-12)
CK0_num = 6.0 * int_K - math.log(Y_big) - 1.0 / (10.0 * Y_big**2)
CK0_exact = 12.0 * math.log(GLAISHER_A) - 1.5
UV_pref = math.exp(CK0_exact) / (2.0 * np.pi)
assert abs(CF0_num - CF0_exact) < 1e-10 and abs(CK0_num - CK0_exact) < 1e-9
print(f"[PASS] Glaisher-Kinkelin constants verified (< 1e-9):")
print(f"  C_F(0) = ln(A) = {CF0_exact:.10f} (num: {CF0_num:.10f})")
print(f"  C_K(0) = 12*ln(A) - 3/2 = {CK0_exact:.10f} (num: {CK0_num:.10f})")
print(f"  Exact UV scale prefactor A^12 * e^(-3/2) / (2*pi) = {UV_pref:.8f}")

# 3B. Zhu et al. (2023) Eq. (12) benchmarks & fixed-(26 K, B=0) parameter extrapolation
def gamma_zhu_2d(T, hG_delta, xi_inv_A, delta_rlu, a=3.77, Nm=3, Ngrid=80, w_cut=None):
    """BZ-integrated Ishigaki-Moriya / Zhu et al. (2023) Eq. (2)-(3),(12) gamma (mJ/mol K^2)."""
    h = (np.arange(Ngrid) + 0.5) / Ngrid
    H, K = np.meshgrid(h, h, indexing="ij")
    dH, dK = H - 0.5, K - 0.5
    R_rlu2 = (1.0 / (4.0 * delta_rlu**2)) * ((dH**2 + dK**2 - delta_rlu**2)**2 + 4.0 * dH**2 * dK**2)
    R_A2 = R_rlu2 * (2.0 * np.pi / a)**2
    hG_Q = hG_delta * (1.0 + R_A2 / (xi_inv_A**2))
    if w_cut is None:
        y_Q = hG_Q / (2.0 * np.pi * kB * T)
        C_mean = float(np.mean(K_exact(y_Q)))
    else:
        xs = np.concatenate([np.geomspace(1e-6, 0.1, 150), np.linspace(0.1, w_cut / (kB * T), 400)[1:]])
        dx = np.diff(xs)
        xm = 0.5 * (xs[:-1] + xs[1:])
        Cosc = (xm**2 * np.exp(xm)) / (np.exp(xm) - 1.0)**2
        u_Q = (hG_Q / (kB * T)).ravel()
        kernel_avg = np.array([float(np.mean(u_Q / (u_Q**2 + xj**2))) for xj in xm])
        C_mean = float((1.0 / np.pi) * np.sum(Cosc * kernel_avg * dx))
    return Nm * R_gas * C_mean / T

g_zhu_22_26 = gamma_zhu_2d(26.0, 4.6, 0.053, 0.134)
g_zhu_22_cut = gamma_zhu_2d(26.0, 4.6, 0.053, 0.134, w_cut=10.0)
g_zhu_14_35 = gamma_zhu_2d(35.0, 9.6, 0.037, 0.123)
frac_10 = g_zhu_22_cut / g_zhu_22_26
assert abs(g_zhu_22_26 - 16.5) / 16.5 < 0.015 and abs(g_zhu_14_35 - 5.0) / 5.0 < 0.01 and abs(frac_10 - 0.93) < 0.01
print(f"\n[PASS] Zhu et al. (2023) Eq. (12) benchmarks:")
print(f"  LSCO p=0.22 (26 K, B=0): {g_zhu_22_26:.2f} vs published 16.5±3 mJ/(mol K^2); w_c=10 meV frac = {frac_10:.3f} vs 0.93")
print(f"  LSCO p=0.14 (35 K, B=0): {g_zhu_14_35:.2f} vs published 5±1 mJ/(mol K^2)")

zhu_Ts = [0.5, 1.0, 2.0, 5.0, 10.0, 26.0]
zhu_gs = [gamma_zhu_2d(Tv, 4.6, 0.053, 0.134) for Tv in zhu_Ts]
print(f"  Fixed-(26 K, B=0) parameter extrapolation (xi=19 A, hG_d=4.6 meV): {[round(v, 3) for v in zhu_gs]} mJ/(mol K^2)")
print(f"    Delta(2->10 K) = {zhu_gs[2]-zhu_gs[4]:.3f} vs Girod 2.0*ln(5)={2.0*math.log(5):.2f} ({(2.0*math.log(5))/(zhu_gs[2]-zhu_gs[4]):.1f}x too flat)")
print(f"    Delta(0.5->2 K) = {zhu_gs[0]-zhu_gs[2]:.4f} vs Eu-LSCO 2.5*ln(4)={2.5*math.log(4):.2f} ({(2.5*math.log(4))/(zhu_gs[0]-zhu_gs[2]):.0f}x too flat)")

# 3C. Theorem 2A Stiffness-Independent Lower Bounds
print("\nTheorem 2A exact slope-retention thresholds y_*(f):")
y_star = {}
for f_thr in [0.90, 0.80, 0.70, 0.50]:
    ys = brentq(lambda y: S_log_inf(y) - f_thr, 1e-6, 10.0)
    y_star[f_thr] = ys
    print(f"  f = {f_thr:.2f}: y_* = {ys:.5f} => hbar*Gamma_0 / (kB*T_min) <= {2*np.pi*ys:.4f}")

MATERIALS = [
    ("Eu-LSCO p=0.24 (Girod Tab.I)",  2.5, 0.50, 10.0, 3.78),
    ("Nd-LSCO p=0.24 (Michon 3d/4b)", 3.2, 0.50, 10.0, 3.78),
    ("Bi2201 #1      (Girod Tab.I)",  2.8, 0.65,  4.0, 3.81),
    ("Bi2201 #2      (Girod Tab.I)",  3.2, 0.65,  4.0, 3.81),
    ("Bi2201 #3      (Girod Tab.I)",  2.5, 0.65,  4.0, 3.81),
    ("LSCO p=0.22 #5 (Girod Tab.I)",  2.0, 2.00, 10.0, 3.77),
    ("LSCO p=0.24 #6 (Girod Tab.I)",  2.2, 2.00, 10.0, 3.77),
    ("LSCO p=0.25 #7 (Girod Tab.I)",  2.1, 2.00, 10.0, 3.77),
]

for f_thr, f_lbl in [(0.80, "f=0.80 (<=20% flattening)"), (0.50, "f=0.50 (conservative 50% flattening)")]:
    ys = y_star[f_thr]
    print(f"\nTable 2A ({f_lbl}, y_*={ys:.4f}, hbar*Gamma_0 <= {2*np.pi*ys:.3f} kB*T_min):")
    print("  Material                        hG0_max(meV)  N=1(nem)     N=4(CDW)     N=12(ICAF)    hD_req(N=12)")
    for mname, Bexp, Tmin, Tmax, aA in MATERIALS:
        hG0_max = 2.0 * np.pi * ys * kB * Tmin
        bnds = {N: math.sqrt(N * R_gas / (24.0 * np.pi * ys * Bexp * Tmin)) for N in [1, 4, 12]}
        hD12 = 12.0 * R_gas * aA**2 * kB / (12.0 * Bexp)
        print(f"  {mname:30s}   {hG0_max:7.4f}     "
              f"{bnds[1]:4.1f}a({bnds[1]*aA:3.0f}A)  "
              f"{bnds[4]:4.1f}a({bnds[4]*aA:3.0f}A)  "
              f"{bnds[12]:5.1f}a({bnds[12]*aA:3.0f}A)   {hD12:5.0f} meV A^2")

for Nm_c in [1, 3]:
    hG_bz = np.pi * Nm_c * R_gas * kB / (3.0 * 2.5)
    T0_bz = UV_pref * hG_bz / kB
    print(f"Clean 2D z=2 BZ UV cutoff (B=2.5, Nm={Nm_c}): hG_max^BZ = {hG_bz:.2f} meV, "
          f"T0^BZ = {T0_bz:.0f} K, B*ln(T0^BZ) = {2.5*math.log(T0_bz):.2f} mJ/(mol K^2)")

# 3D. Exact Planckian z=2 QC formula verification
def F_2D_QC(T, B2D, hG_band, alpha):
    y0 = alpha / (2.0 * np.pi)
    ymax = y0 + hG_band / (2.0 * np.pi * kB * T)
    val, _ = quad(F_exact, y0, ymax, limit=300, epsabs=1e-14, epsrel=1e-13)
    return -6.0 * B2D * (T**2) * val

max_qc_exact_err = 0.0
max_qc_asymp_err = 0.0
for alpha_t in [0.5, 1.0, 2.0]:
    B2D_t, hG_b, T_t = 2.5, 900.36, 1.0
    dT = 1e-3
    g_num = -(F_2D_QC(T_t + dT, B2D_t, hG_b, alpha_t) - 2.0 * F_2D_QC(T_t, B2D_t, hG_b, alpha_t)
              + F_2D_QC(T_t - dT, B2D_t, hG_b, alpha_t)) / (dT**2)
    y0_t = alpha_t / (2.0 * np.pi)
    yb_t = hG_b / (2.0 * np.pi * kB * T_t)
    ym_t = y0_t + yb_t
    I_t, _ = quad(F_exact, y0_t, ym_t, limit=300, epsabs=1e-14, epsrel=1e-13)
    g_exact = 6.0 * B2D_t * (2.0 * I_t - 2.0 * yb_t * F_exact(ym_t) + (yb_t**2) * F_prime_exact(ym_t))
    int_F0, _ = quad(F_exact, 0.0, y0_t, limit=200, epsabs=1e-14, epsrel=1e-13)
    CF_y0 = CF0_exact - int_F0
    g_asymp = B2D_t * (math.log(yb_t) + 12.0 * CF_y0 - 1.5 + 3.0 * y0_t / yb_t)
    max_qc_exact_err = max(max_qc_exact_err, abs(g_num - g_exact) / g_exact)
    max_qc_asymp_err = max(max_qc_asymp_err, abs(g_exact - g_asymp) / g_exact)
assert max_qc_exact_err < 1e-6 and max_qc_asymp_err < 1e-6
print(f"[PASS] Exact Planckian z=2 QC specific heat verified vs -d^2F/dT^2 "
      f"(exact rel err = {max_qc_exact_err:.2e}, O(y0/yb) asymp rel err = {max_qc_asymp_err:.2e})")

print("Planckian z=2 quantum-critical correlation length xi_QC(p*, T) (alpha=1):")
for lbl, Bexp, T_ev, aA in [("Eu-LSCO p=0.24 (0.5 K)", 2.5, 0.5, 3.78),
                            ("LSCO p=0.22    (2.0 K)", 2.0, 2.0, 3.77)]:
    vals = {N: math.sqrt(N * R_gas / (12.0 * 1.0 * Bexp * T_ev)) for N in [1, 4, 12]}
    print(f"  {lbl}: N=1 -> {vals[1]:.1f}a ({vals[1]*aA:.0f} A), "
          f"N=4 -> {vals[4]:.1f}a ({vals[4]*aA:.0f} A), "
          f"N=12 -> {vals[12]:.1f}a ({vals[12]*aA:.0f} A)")

# 3E. Minimax Free-D Optimization (constant D, constant xi_0)
print("\nTable 2B: Minimax free-D test (constant D > 0, constant xi_0, q_max = q_BZ) for N=12 ICAF:")
def best_gamma_curve_err(xi0_A, Bexp, Tmin, Tmax, Nm, nQ, aA):
    q_bz = 2.0 * math.sqrt(np.pi) / (aA * math.sqrt(nQ))
    Ts = np.geomspace(Tmin, Tmax, 25)
    target = Bexp * np.log(Tmax / Ts)
    def resid_rms(log_hD):
        hD = math.exp(float(log_hD))
        hG0 = hD / (xi0_A**2)
        hGmax = hG0 + hD * q_bz**2
        B2D = (Nm * nQ * R_gas * aA**2 * kB) / (12.0 * hD)
        gs = np.array([6.0 * B2D * quad(K_exact, hG0/(2*np.pi*kB*Tv), hGmax/(2*np.pi*kB*Tv), limit=100)[0] for Tv in Ts])
        dg = gs - gs[-1]
        offset = float(np.mean(dg - target))
        return math.sqrt(float(np.mean((dg - offset - target)**2)))
    res = minimize(lambda x: resid_rms(x[0]), [math.log(4000.0)], method="Nelder-Mead")
    hD_opt = math.exp(float(res.x[0]))
    hG0 = hD_opt / (xi0_A**2)
    hGmax = hG0 + hD_opt * q_bz**2
    B2D = (Nm * nQ * R_gas * aA**2 * kB) / (12.0 * hD_opt)
    def B_loc(Tv):
        y0, ym = hG0 / (2 * np.pi * kB * Tv), hGmax / (2 * np.pi * kB * Tv)
        return B2D * (6.0 * ym * float(K_exact(ym)) - 6.0 * y0 * float(K_exact(y0)))
    return res.fun, hD_opt, B_loc(Tmin), B_loc(Tmax)

for lbl, Bexp, Tmin, Tmax, Nm, nQ, aA, xis in [
    ("Eu-LSCO p=0.24 (0.5-10 K, B=2.5)", 2.5, 0.5, 10.0, 3, 4, 3.78, [20, 50, 100, 150, 250, 400]),
    ("LSCO p=0.22    (2.0-10 K, B=2.0)", 2.0, 2.0, 10.0, 3, 4, 3.77, [19, 40, 80, 120, 200]),
]:
    print(f"  {lbl}:")
    for xiA in xis:
        rms, hDo, bmin, bmax = best_gamma_curve_err(xiA, Bexp, Tmin, Tmax, Nm, nQ, aA)
        print(f"    xi0={xiA:3d} A ({xiA/aA:5.1f}a): rms={rms:.3f} mJ/(mol K^2), "
              f"opt hD={hDo:5.0f} meV A^2, B_loc(Tmin)={bmin:.2f}, B_loc(Tmax)={bmax:.2f}")

# 3F. Exact 1-real-field BZ DHO phase-shift DOS rho1_dho & Arpaia et al. (2023) fixed vs T-dependent w0(T)
def rho1_dho(w, w0_val, nu0_meV, g_val, wbar_meV, nQ=4):
    """Exact BZ-averaged DHO density of states (1 real field, nQ pockets filling 1st BZ in rlu^2)."""
    if w <= 0.0:
        qmax2 = 1.0 / (math.pi * nQ)
        return nQ * (g_val / nu0_meV) * math.log(1.0 + nu0_meV * qmax2 / w0_val) if w0_val > 0 else np.inf
    qmax2 = 1.0 / (math.pi * nQ)
    Wm = w0_val / (g_val * w) - w / (g_val * wbar_meV)
    Wp = Wm + (nu0_meV * qmax2) / (g_val * w)
    # Numerically stable log((1 + Wp^2)/(1 + Wm^2))
    log_ratio = math.log1p(Wp * Wp) - math.log1p(Wm * Wm) if abs(Wm) < 1e6 else 2.0 * math.log(abs(Wp / Wm))
    return nQ * ((g_val / (2.0 * nu0_meV)) * log_ratio
                 + (2.0 * w / (nu0_meV * wbar_meV)) * (math.atan(Wp) - math.atan(Wm)))

def F_dho_mJ(T, w0_val, nu0_meV, g_val, wbar_meV, nQ=4):
    """Exact one-loop thermal free energy F_th (mJ/mol) via u = w/(kB*T) substitution."""
    def integ(u):
        if u > 500.0:
            return 0.0
        w = u * kB * T
        return math.log(-math.expm1(-u)) * rho1_dho(w, w0_val, nu0_meV, g_val, wbar_meV, nQ=nQ)
    val, _ = quad(integ, 0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
    return R_gas * (T**2) * kB * val

def S_LW_dho_mJ(T, w0_val, nu0_meV, g_val, wbar_meV, nQ=4):
    """Stationary Luttinger-Ward entropy S_LW = -(dF/dT)|_{params fixed} (mJ/(mol K))."""
    def integ(u):
        if u > 500.0:
            return 0.0
        w = u * kB * T
        s_osc = (u / math.expm1(u) - math.log(-math.expm1(-u))) if u > 1e-7 else (1.0 - math.log(u))
        return s_osc * rho1_dho(w, w0_val, nu0_meV, g_val, wbar_meV, nQ=nQ)
    val, _ = quad(integ, 0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
    return R_gas * T * kB * val

def C_fixed_dho_mJ(T, w0_val, nu0_meV, g_val, wbar_meV, nQ=4):
    """Fixed-parameter C/T (mJ/(mol K^2))."""
    def integ(u):
        if u > 500.0:
            return 0.0
        w = u * kB * T
        eu = math.exp(u)
        c_osc = (u * u * eu) / (math.expm1(u)**2) if u > 1e-6 else 1.0
        return c_osc * rho1_dho(w, w0_val, nu0_meV, g_val, wbar_meV, nQ=nQ)
    val, _ = quad(integ, 0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
    return R_gas * kB * val

# Cross-check exact analytical q-integral rho1_dho vs direct 2D q-quadrature (gamma_arpaia_cdf)
def gamma_arpaia_q_quad(T, w0_meV, v0_eV_rlu2, gamma_d, wbar_meV, nQ=4):
    q_max = 1.0 / math.sqrt(np.pi * nQ)
    G_dho = 0.5 * gamma_d * wbar_meV
    def q_int(q_rlu):
        w_sq = wbar_meV * (w0_meV + (v0_eV_rlu2 * 1000.0) * q_rlu**2)
        return 2.0 * np.pi * q_rlu * C_dho_1mode(w_sq, G_dho, T)
    val, _ = quad(q_int, 0.0, q_max, limit=80)
    return nQ * R_gas * val / T

chk_q = gamma_arpaia_q_quad(2.0, 5.0, 1.26, 1.6, 45.55, nQ=4)
chk_r = C_fixed_dho_mJ(2.0, 5.0, 1260.0, 1.6, 45.55, nQ=4)
assert abs(chk_q - chk_r) / chk_r < 1e-6
print(f"\n[PASS] Exact BZ DHO DOS rho1_dho vs 2D q-quadrature: {chk_r:.6f} vs {chk_q:.6f} (rel err {abs(chk_q-chk_r)/chk_r:.2e})")

# Verify exact sum rule int_0^inf rho1_dho(w) dw = 1 via change of variable w = tan(theta)
for nQ_sr, g_sr in [(1, 10.0), (4, 50.0)]:
    sr_val, _ = quad(lambda th: rho1_dho(100.0 * math.tan(th), 10.0, 1000.0, g_sr, 30.0, nQ=nQ_sr)
                     * 100.0 / (math.cos(th)**2), 0.0, 0.5 * math.pi, limit=400, epsabs=1e-9, epsrel=1e-8)
    assert abs(sr_val - 1.0) < 1e-6, f"Sum rule failed: {sr_val}"
    print(f"[PASS] Exact 1-real-field BZ sum rule (nQ={nQ_sr}, g={g_sr}): int_0^inf rho1(w) dw = {sr_val:.8f}")

print("\nDirect tests of Arpaia et al. (2023) CDF Eq. (2) — Fixed parameters:")
for cname, w0_c, nu0_c, gd_c, wb_c in [
    ("YBCO p=0.185 (global fit Fig.2: w0=5, g=1.6) ",  5.0, 1260.0, 1.6, 45.55),
    ("YBCO p=0.185 (HR RIXS p.7: w0=10, g=1.0)     ", 10.0, 1260.0, 1.0, 45.55),
    ("Bi2212 p=0.19 (global fit Fig.S2: w0=7, g=1.0)",  7.0, 1520.0, 1.0, 64.0),
]:
    vals = [C_fixed_dho_mJ(Tv, w0_c, nu0_c, gd_c, wb_c, nQ=4) for Tv in [0.5, 1.0, 2.0, 5.0, 10.0]]
    print(f"  {cname}: gamma(0.5..10 K) = {[round(v, 3) for v in vals]} | "
          f"Delta(0.5->2 K)={vals[0]-vals[2]:.3f}, Delta(0.5->10 K)={vals[0]-vals[4]:.3f}")
    assert (vals[0] - vals[2]) < 0.15

print("\nDirect tests of Arpaia et al. (2023) CDF WITH T-dependent omega_0(T) = w0_0 + c1*T (const gamma):")
c1_ybco = 15.0 / 205.0  # (20 - 5 meV) / (290 - 85 K) = 0.07317 meV/K = 0.849 kB
print(f"  Normal-state linear slope YBCO: c1 = {c1_ybco:.5f} meV/K = {c1_ybco/kB:.3f} kB")
print(f"  Benchmark curvature ratio Delta(0.5->2)/Delta(2->10): exact log = {math.log(4)/math.log(5):.3f}, exact linear = {1.5/8.0:.3f}")
for lbl, w0_0, c1, gd_c, nu0_c, wb_c in [
    ("YBCO w0(T)=5.0 + 0.0732 T, g=1.6", 5.0, c1_ybco, 1.6, 1260.0, 45.55),
    ("YBCO w0(T)=4.5 + 0.0732 T, g=1.0", 4.5, c1_ybco, 1.0, 1260.0, 45.55),
    ("Bi2212 w0(T)=7.0 + 0.075 T, g=1.0", 7.0, 0.075,   1.0, 1520.0, 64.0),
    ("YBCO QCP w0(T)=0 + 0.0732 T, g=1.6", 0.0, c1_ybco, 1.6, 1260.0, 45.55),
]:
    Ts_t = [0.5, 2.0, 10.0]
    g_d2F, g_LW, g_fix = [], [], []
    for Tv in Ts_t:
        dT = 1e-3 * Tv
        fp = F_dho_mJ(Tv + dT, w0_0 + c1*(Tv + dT), nu0_c, gd_c, wb_c, nQ=4)
        f0 = F_dho_mJ(Tv,      w0_0 + c1*Tv,        nu0_c, gd_c, wb_c, nQ=4)
        fm = F_dho_mJ(Tv - dT, w0_0 + c1*(Tv - dT), nu0_c, gd_c, wb_c, nQ=4)
        g_d2F.append(-(fp - 2.0*f0 + fm) / (dT**2))
        sp = S_LW_dho_mJ(Tv + dT, w0_0 + c1*(Tv + dT), nu0_c, gd_c, wb_c, nQ=4)
        sm = S_LW_dho_mJ(Tv - dT, w0_0 + c1*(Tv - dT), nu0_c, gd_c, wb_c, nQ=4)
        g_LW.append((sp - sm) / (2.0*dT))
        g_fix.append(C_fixed_dho_mJ(Tv, w0_0 + c1*Tv, nu0_c, gd_c, wb_c, nQ=4))
    r_d2F = (g_d2F[0] - g_d2F[1]) / (g_d2F[1] - g_d2F[2])
    r_LW  = (g_LW[0]  - g_LW[1])  / (g_LW[1]  - g_LW[2])
    r_fix = (g_fix[0] - g_fix[1]) / (g_fix[1] - g_fix[2])
    if w0_0 > 0:
        assert r_d2F < 0.25 and r_LW < 0.25 and r_fix < 0.25
    else:
        assert abs(r_d2F - math.log(4)/math.log(5)) < 0.05
    print(f"  {lbl}:")
    print(f"    -d2F/dT2  (0.5, 2, 10 K) = {[round(v, 2) for v in g_d2F]} | D(0.5->2)/D(2->10) = {r_d2F:.3f}")
    print(f"    dS_LW/dT  (0.5, 2, 10 K) = {[round(v, 2) for v in g_LW]} | D(0.5->2)/D(2->10) = {r_LW:.3f}")
    print(f"    fixed-par (0.5, 2, 10 K) = {[round(v, 2) for v in g_fix]} | D(0.5->2)/D(2->10) = {r_fix:.3f}")

# Clean d=2, z=3 nematic check
Ts_eu = np.geomspace(0.5, 10.0, 50)
g_log_eu = 20.1 - 2.5 * np.log(Ts_eu / 0.5)
popt_z3, _ = curve_fit(lambda T, g0, A: g0 + A * T**(-1.0 / 3.0), Ts_eu, g_log_eu)
g_z3 = popt_z3[0] + popt_z3[1] * Ts_eu**(-1.0 / 3.0)
max_dev_z3 = float(np.max(np.abs(g_z3 - g_log_eu)))
print(f"\nClean d=2, z=3 (g0 + A*T^-1/3) vs Eu-LSCO ln(1/T) [0.5-10 K]: "
      f"g0={popt_z3[0]:.2f}, A={popt_z3[1]:.2f}, max |dev| = {max_dev_z3:.2f} mJ/(mol K^2) "
      f"({100*np.max(np.abs(g_z3-g_log_eu)/g_log_eu):.1f}%)")

print("\n" + "=" * 78)
print("SECTION 4: THEOREM 2B (T-INDEPENDENT P(Gamma)) & ARRHENIUS TIMESCALE AUDIT")
print("=" * 78)

# 4A. Power-law Griffiths P(Gamma) ~ Gamma^aP => gamma(T) ~ T^aP
aP = -0.3
def gamma_power_P(T, aP_val):
    val, _ = quad(lambda hG: (hG**aP_val) * float(K_exact(hG / (2 * np.pi * kB * T))), 0.0, 500.0 * kB * T, limit=200)
    return val / T
ratio_pow = gamma_power_P(4.0, aP) / gamma_power_P(1.0, aP)
assert abs(ratio_pow - 4.0**aP) / (4.0**aP) < 1e-3
print(f"[PASS] Power-law Griffiths P(G)~G^{aP}: gamma(4K)/gamma(1K) = {ratio_pow:.5f} vs exact 4^{aP} = {4.0**aP:.5f}")

# 4B. Flat quantum local P(Gamma) = P_0 on [Gamma_min, Gamma_max] (H2)
hG_max_flat3 = np.pi * 3.0 * R_gas * kB / (3.0 * 2.5)  # 900.36 meV for Nm=3, f_act=1
print(f"Flat T-independent local P(G)=P_0 (B=2.5): 1/(Nm*P_0) = {hG_max_flat3/3.0:.2f} meV (Nm=3 => hG_max/f_act = {hG_max_flat3:.2f} meV):")
for hG_min in [0.0, 0.05, 0.20, 1.00]:
    gs = [6.0 * 2.5 * quad(K_exact, hG_min/(2*np.pi*kB*Tv), hG_max_flat3/(2*np.pi*kB*Tv), limit=200)[0]
          for Tv in [0.5, 1.0, 2.0, 5.0, 10.0]]
    B_lo = (gs[0] - gs[2]) / math.log(4.0)
    B_hi = (gs[2] - gs[4]) / math.log(5.0)
    print(f"  hG_min={hG_min:4.2f} meV: gamma(0.5..10 K)={[round(v, 2) for v in gs]} | "
          f"B_eff(0.5-2 K)={B_lo:.2f}, B_eff(2-10 K)={B_hi:.2f}")
for name_f, T0_fl in [("Eu-LSCO (gamma_0=5 -> T0^fl=213 K)", 213.0),
                      ("Eu-LSCO (gamma_0=0 -> T0=1570 K)  ", 1570.0),
                      ("Bi2201 #3 (gamma_0=0 -> T0=100 K) ", 100.0)]:
    hGm = kB * T0_fl / UV_pref
    f3 = hGm / hG_max_flat3
    f1 = hGm / (hG_max_flat3 / 3.0)
    print(f"  Sum-rule check {name_f}: hG_max = {hGm:.1f} meV => f_act = {100*f3:.1f}% (Nm=3) / {100*f1:.1f}% (Nm=1)")

# 4C. Non-equilibrium relaxation-time & frozen-fraction audit of published Arrhenius spin-glass fits
# (Replaces the withdrawn constant-Gamma 1/T calculation per Reviewer Request 2)
print("\nNon-equilibrium relaxation-time audit of published Arrhenius spin-glass fits:")
tau_inf = 1e-13  # s (Missiaen et al. 2025; Campbell et al. 2025)
# Michon et al. (2019, Methods p.22): AC modulation frequency f = 0.5-20 Hz, temperature oscillates at 2*omega = 4*pi*f
for f_hz in [0.5, 20.0]:
    tau_m = 1.0 / (4.0 * math.pi * f_hz)
    print(f"  Michon AC calorimetry f={f_hz:4.1f} Hz => tau_meas = 1/(2*omega) = {tau_m:.4f} s, ln(tau_meas/tau_inf) = {math.log(tau_m/tau_inf):.2f}")

def frozen_fraction_trunc_gauss(T, E0_bar, rel_w, tau_meas):
    sig = E0_bar * rel_w
    E_cut = T * math.log(tau_meas / tau_inf)
    Z_tot, _ = quad(lambda E: math.exp(-0.5 * ((E - E0_bar) / sig)**2), 0.0, E0_bar + 10.0 * sig)
    if E_cut >= E0_bar + 10.0 * sig:
        return 0.0, E_cut
    Z_frz, _ = quad(lambda E: math.exp(-0.5 * ((E - E0_bar) / sig)**2), E_cut, E0_bar + 10.0 * sig)
    return Z_frz / Z_tot, E_cut

for glbl, E0b, rw in [
    ("Missiaen (2025) Eu-LSCO p=0.21 (E0=70 K, dE/E=0.3)", 70.0, 0.3),
    ("Campbell (2025) LSCO p=0.168   (E0=19.9 K, dE/E=0.8)", 19.9, 0.8),
]:
    print(f"  {glbl}:")
    for Tv in [0.5, 2.0, 5.0, 10.0]:
        tau_med = tau_inf * math.exp(E0b / Tv)
        f_20Hz, Ec_20 = frozen_fraction_trunc_gauss(Tv, E0b, rw, 1.0 / (4.0 * math.pi * 20.0))
        f_05Hz, Ec_05 = frozen_fraction_trunc_gauss(Tv, E0b, rw, 1.0 / (4.0 * math.pi * 0.5))
        f_10s,  Ec_10 = frozen_fraction_trunc_gauss(Tv, E0b, rw, 10.0)
        print(f"    T={Tv:4.1f} K: median tau = {tau_med:.2e} s | frozen frac (20Hz/0.5Hz/10s) = "
              f"{100*f_20Hz:.1f}% / {100*f_05Hz:.1f}% / {100*f_10s:.1f}% (E_cut={Ec_20:.1f}/{Ec_05:.1f}/{Ec_10:.1f} K)")
    if E0b == 70.0:
        f_chk, _ = frozen_fraction_trunc_gauss(0.5, E0b, rw, 0.1592)
        assert f_chk > 0.99
    else:
        f_chk, _ = frozen_fraction_trunc_gauss(0.5, E0b, rw, 0.1592)
        assert f_chk > 0.70

# Compare against active-mode equilibration timescale in H2 (hbar*Gamma ~ kB*T)
tau_H2_05K = (hbar_meV_s) / (kB * 0.5)
print(f"  Compare H2 active modes at T=0.5 K (hbar*Gamma ~ kB*T): tau ~ {tau_H2_05K:.2e} s << tau_meas (~10^-2 s) [equilibrated]")

print("\n" + "=" * 78)
print("SECTION 5: THEOREM 2C — GROWING DAMPING gamma(T) AT FINITE xi (HYPOTHESIS H3)")
print("=" * 78)

# 5A. Verify exact low-T asymptotic formula of Theorem 2C:
# F_th(T) = -K0 * gamma(T) * T^2 + O(T^4 gamma^3 / m^2)
# => -d^2 F / dT^2 = K0 * [2*g(T) + 4*T*g'(T) + T^2*g''(T)]
m_cap, nu_cap, Om_cap = 10.0, 1000.0, 30.0  # meV, meV rlu^-2, meV (Caprara et al. 2012.11697)
T0_nd, pc_nd, A_nd, B_nd, C_nd = 200.0, 0.235, 0.12, 1.28, 3.4
T0_eu, pc_eu, A_eu, B_eu, C_eu = 120.0, 0.232, 0.27, 5.97, 1.1

def gamma_cap_fn(p, T, T0, pc, A, B, C):
    return 1.0 / (A / (C + math.log(1.0 + T0 / T)) + B * abs(p - pc))

K0_cap = {}
for nQ_c in [1, 4]:
    qmax2 = 1.0 / (math.pi * nQ_c)
    K0_cap[nQ_c] = (math.pi**2 * nQ_c * R_gas * kB / (6.0 * nu_cap)) * math.log(1.0 + nu_cap * qmax2 / m_cap)

print("Theorem 2C asymptotic convergence check at p=p_c (Nd-LSCO, nQ=1, K0 = %.3f mJ/(mol K^2)):" % K0_cap[1])
for Tv in [0.02, 0.05, 0.10, 0.20, 0.50]:
    gfn = lambda T: (C_nd + math.log(1.0 + T0_nd / T)) / A_nd
    dT = 1e-3 * Tv
    g_num = -(F_dho_mJ(Tv + dT, m_cap, nu_cap, gfn(Tv + dT), Om_cap, nQ=1)
              - 2.0 * F_dho_mJ(Tv, m_cap, nu_cap, gfn(Tv), Om_cap, nQ=1)
              + F_dho_mJ(Tv - dT, m_cap, nu_cap, gfn(Tv - dT), Om_cap, nQ=1)) / (dT**2)
    gv = gfn(Tv)
    gp = -(T0_nd / (Tv * (Tv + T0_nd))) / A_nd
    gpp = (T0_nd * (2.0 * Tv + T0_nd) / (Tv**2 * (Tv + T0_nd)**2)) / A_nd
    g_ana = K0_cap[1] * (2.0 * gv + 4.0 * Tv * gp + Tv**2 * gpp)
    rel_e = abs(g_num - g_ana) / g_num
    y0 = m_cap / (2.0 * math.pi * gv * kB * Tv)
    print(f"  T={Tv:4.2f} K (y0={y0:5.2f}): exact -d2F/dT2 = {g_num:6.2f} vs analytic = {g_ana:6.2f} (rel err = {rel_e:.4f})")
    if Tv == 0.02:
        assert rel_e < 1e-3

# 5B. Full comparison of Caprara et al. (2012.11697) printed rho_B vs exact unit-normalized 1-real BZ (nQ=1, 4)
def rho_cap_printed(w, g, with_typo=True):
    if w <= 0.0:
        return (2.0 * g / (math.pi**2 * nu_cap)) * math.log(1.0 + math.pi * nu_cap / m_cap)
    Wm = m_cap / (g * w) - w / (g * Om_cap)
    Wp = Wm + (math.pi * nu_cap) / (g * w)
    log_ratio = math.log1p(Wp * Wp) - math.log1p(Wm * Wm) if abs(Wm) < 1e6 else 2.0 * math.log(abs(Wp / Wm))
    denom = (g * Om_cap) if with_typo else Om_cap
    return (g / (math.pi**2 * nu_cap)) * log_ratio + \
           (4.0 * w / (math.pi**2 * nu_cap * denom)) * (math.atan(Wp) - math.atan(Wm))

# Verify sum rule of Caprara's printed rho_B (with & without arctan gamma typo) and <0.2% low-T impact
sr_cap_notypo, _ = quad(lambda th: rho_cap_printed(100.0 * math.tan(th), 10.0, with_typo=False)
                        * 100.0 / (math.cos(th)**2), 0.0, 0.5 * math.pi, limit=400, epsabs=1e-9, epsrel=1e-8)
sr_cap_typo, _ = quad(lambda th: rho_cap_printed(100.0 * math.tan(th), 10.0, with_typo=True)
                      * 100.0 / (math.cos(th)**2), 0.0, 0.5 * math.pi, limit=400, epsabs=1e-9, epsrel=1e-8)
assert abs(sr_cap_notypo - 2.0) < 1e-6 and abs(sr_cap_typo - 0.2) < 1e-6
max_typo_rel = 0.0
for Tv in [0.5, 2.0, 10.0]:
    dT = 1e-3 * Tv
    vals_t = []
    for wt in [True, False]:
        def F_tmp(T):
            gv = gamma_cap_fn(0.24, T, T0_nd, pc_nd, A_nd, B_nd, C_nd)
            v, _ = quad(lambda u: math.log(-math.expm1(-u)) * rho_cap_printed(u * kB * T, gv, with_typo=wt),
                        0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
            return R_gas * (T**2) * kB * v
        vals_t.append(-(F_tmp(Tv + dT) - 2.0 * F_tmp(Tv) + F_tmp(Tv - dT)) / (dT**2))
    max_typo_rel = max(max_typo_rel, abs(vals_t[1] - vals_t[0]) / vals_t[1])
assert max_typo_rel < 2e-3
print(f"\n[PASS] Caprara printed rho_B sum rule (g=10): no-typo = {sr_cap_notypo:.6f} (1 complex field, q in rad, 4 pockets), "
      f"with-typo = {sr_cap_typo:.6f}; low-T (0.5-10 K) impact = {100*max_typo_rel:.2f}% (< 0.2%)")

def caprara_eval_prescriptions(p_val, Ts_list, T0, pc, A, B, C, nQ_flag):
    """Evaluate -d2F/dT2, dS_LW/dT, (du_B/dT)/T, fixed-g in mJ/(mol K^2)."""
    out = {"-d2F/dT2": [], "dS_LW/dT": [], "(du/dT)/T": [], "fixed-g": []}
    for Tv in Ts_list:
        dT = 1e-3 * Tv
        def rfn(w, T):
            gv = gamma_cap_fn(p_val, T, T0, pc, A, B, C)
            return rho_cap_printed(w, gv) if nQ_flag is None else rho1_dho(w, m_cap, nu_cap, gv, Om_cap, nQ=nQ_flag)
        def Fv(T):
            val, _ = quad(lambda u: math.log(-math.expm1(-u)) * rfn(u * kB * T, T), 0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
            return R_gas * (T**2) * kB * val
        def Sv(T):
            val, _ = quad(lambda u: ((u / math.expm1(u) - math.log(-math.expm1(-u))) if u > 1e-7 else (1.0 - math.log(u))) * rfn(u * kB * T, T),
                          0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
            return R_gas * T * kB * val
        def uv(T):
            val, _ = quad(lambda u: ((u / math.expm1(u)) if u > 1e-7 else 1.0) * rfn(u * kB * T, T),
                          0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
            return R_gas * (T**2) * kB * val
        def cfix(T):
            val, _ = quad(lambda u: ((u * u * math.exp(u) / (math.expm1(u)**2)) if u > 1e-6 else 1.0) * rfn(u * kB * T, T),
                          0.0, 50.0, limit=300, epsabs=1e-12, epsrel=1e-10)
            return R_gas * kB * val
        out["-d2F/dT2"].append(-(Fv(Tv + dT) - 2.0 * Fv(Tv) + Fv(Tv - dT)) / (dT**2))
        out["dS_LW/dT"].append((Sv(Tv + dT) - Sv(Tv - dT)) / (2.0 * dT))
        out["(du/dT)/T"].append((uv(Tv + dT) - uv(Tv - dT)) / (2.0 * dT * Tv))
        out["fixed-g"].append(cfix(Tv))
    return out

print("\nCaprara et al. (2012.11697) Nd-LSCO p=0.24 across all 4 thermodynamic prescriptions (exp C_el/T - gamma_0 ~ 18.3 mJ/(mol K^2) at 0.5 K):")
Ts_c = [0.5, 2.0, 10.0]
for mode_lbl, nQ_flag in [("Caprara printed rho_B", None), ("Exact 1-real BZ (nQ=1)", 1), ("Exact 1-real BZ (nQ=4)", 4)]:
    res = caprara_eval_prescriptions(0.24, Ts_c, T0_nd, pc_nd, A_nd, B_nd, C_nd, nQ_flag)
    print(f"  [{mode_lbl}]:")
    for plbl in ["-d2F/dT2", "dS_LW/dT", "(du/dT)/T", "fixed-g"]:
        vals = res[plbl]
        B_lo = (vals[0] - vals[1]) / math.log(4.0)
        B_hi = (vals[1] - vals[2]) / math.log(5.0)
        print(f"    {plbl:10s}: gamma(0.5, 2, 10 K) = {[round(v, 2) for v in vals]} | "
              f"B_eff(0.5-2)={B_lo:6.2f}, B_eff(2-10)={B_hi:6.2f} | ratio vs 18.3 = {vals[0]/18.3:5.2f}x")
    if nQ_flag is None:
        assert abs(res["-d2F/dT2"][0] / 18.3 - 6.82) < 0.15

# Verify asymptotic B_diss = 2*K0/A and unrescaled amplitude vs T_FL = m/gamma tension
print("\nTheorem 2C unrescaled amplitude vs T_FL = m/gamma(T) tension (m=10 meV, nu=1000 meV):")
K0_printed = (R_gas * kB / (3.0 * nu_cap)) * math.log(1.0 + math.pi * nu_cap / m_cap)
for lbl_k, K0 in [("Caprara printed rho_B (q in rad, 1 complex field)", K0_printed),
                  ("Exact 1-real BZ (nQ=1, q in rlu)                 ", K0_cap[1]),
                  ("Exact 1-real BZ (nQ=4, q in rlu)                 ", K0_cap[4])]:
    print(f"  {lbl_k.strip()} [K0={K0:.3f} mJ/(mol K^2)]:")
    print(f"    Caprara Nd-LSCO (A=0.12): asymp B_diss = 2*K0/A = {2*K0/A_nd:.2f} mJ/(mol K^2) ({(2*K0/A_nd)/3.2:.1f}x vs exp B=3.2)")
    print(f"    Caprara Eu-LSCO (A=0.27): asymp B_diss = 2*K0/A = {2*K0/A_eu:.2f} mJ/(mol K^2) ({(2*K0/A_eu)/2.5:.1f}x vs exp B=2.5)")
    for mat_lbl, Bexp in [("Eu-LSCO (B=2.5)", 2.5), ("Nd-LSCO (B=3.2)", 3.2)]:
        dg_dln = Bexp / (2.0 * K0)
        dg_05_10 = dg_dln * math.log(20.0)
        g_05 = 1.0 + dg_05_10  # starting from gamma(10 K) = 1 (Arpaia et al. 2023)
        w0_05 = m_cap / g_05
        print(f"    Unrescaled {mat_lbl}: max dg/dln(1/T) = {dg_dln:.4f} => g(0.5K)={g_05:.3f} (from g(10K)=1) "
              f"=> w0(0.5K)=m/g={w0_05:.2f} meV ({w0_05/kB:.1f} K >> 0.5 K)")

# 5C. Zhu et al. (2023) LSCO p=0.22 spin fluctuations with fixed xi=19 A and T-dependent Gamma_delta(T) (H3 in spin channel)
print("\nZhu et al. (2023) LSCO p=0.22 spin fluctuations with T-dependent Gamma_delta(T) at FIXED xi=19 A (H3):")
Ngrid = 80
h_g = (np.arange(Ngrid) + 0.5) / Ngrid
H_g, K_g = np.meshgrid(h_g, h_g, indexing="ij")
dH_g, dK_g = H_g - 0.5, K_g - 0.5
delta_lsco = 0.134
R_rlu2 = (1.0 / (4.0 * delta_lsco**2)) * ((dH_g**2 + dK_g**2 - delta_lsco**2)**2 + 4.0 * dH_g**2 * dK_g**2)
R_A2 = R_rlu2 * (2.0 * np.pi / a_lsco)**2
xi_inv_zhu = 0.053
geom_zhu = float(np.mean(1.0 / (1.0 + R_A2 / (xi_inv_zhu**2))))
K_zhu_meV = np.pi * R_gas * kB * geom_zhu
c_log_zhu = 2.0 / K_zhu_meV  # matches Girod LSCO p=0.22 B = 2.0 mJ/(mol K^2) without rescaling!
print(f"  BZ geometric constant <1/(1+xi^2 R(Q))>_BZ = {geom_zhu:.6f} => K_zhu = {K_zhu_meV:.3f} mJ/(mol K^2)*meV")
print(f"  Required c_log = d(1/hG_delta)/dln(1/T) for unrescaled B=2.0: {c_log_zhu:.5f} meV^-1")

def F_zhu_T(T, hG_d):
    y_Q = hG_d * (1.0 + R_A2 / (xi_inv_zhu**2)) / (2.0 * np.pi * kB * T)
    return -3.0 * R_gas * T * float(np.mean(F_exact(y_Q)))

def S_LW_zhu_T(T, hG_d):
    y_Q = hG_d * (1.0 + R_A2 / (xi_inv_zhu**2)) / (2.0 * np.pi * kB * T)
    # S_1mode = -(dF/dT)|_Gamma = kB * [F(y) - y F'(y)]
    return 3.0 * R_gas * float(np.mean(F_exact(y_Q) - y_Q * F_prime_exact(y_Q)))

hG_zhu_fn = lambda T: 1.0 / (1.0 / 4.6 + c_log_zhu * math.log(26.0 / T))
g_zhu_d2F, g_zhu_LW = [], []
for Tv in [0.5, 1.0, 2.0, 5.0, 10.0, 26.0]:
    dT = 1e-3 * Tv
    d2F = -(F_zhu_T(Tv + dT, hG_zhu_fn(Tv + dT)) - 2.0 * F_zhu_T(Tv, hG_zhu_fn(Tv))
            + F_zhu_T(Tv - dT, hG_zhu_fn(Tv - dT))) / (dT**2)
    dS  = (S_LW_zhu_T(Tv + dT, hG_zhu_fn(Tv + dT)) - S_LW_zhu_T(Tv - dT, hG_zhu_fn(Tv - dT))) / (2.0 * dT)
    g_zhu_d2F.append(d2F)
    g_zhu_LW.append(dS)
    print(f"  T={Tv:4.1f} K: hG_delta(T) = {hG_zhu_fn(Tv):.3f} meV | -d2F/dT2 = {d2F:.2f}, dS_LW/dT = {dS:.2f} mJ/(mol K^2)")
B_zhu_lo = (g_zhu_d2F[0] - g_zhu_d2F[2]) / math.log(4.0)
B_zhu_hi = (g_zhu_d2F[2] - g_zhu_d2F[4]) / math.log(5.0)
assert abs(B_zhu_lo - 2.0) < 0.1 and abs(B_zhu_hi - 2.0) < 0.5
print(f"  Effective log slopes (-d2F/dT2): B_eff(0.5-2 K) = {B_zhu_lo:.2f}, B_eff(2-10 K) = {B_zhu_hi:.2f} mJ/(mol K^2) [target B=2.0]")

print("\n" + "=" * 78)
print("SECTION 6: ELECTRON-DOPED NCCO BENCHMARK (MOTOYAMA ET AL., NATURE 2007)")
print("=" * 78)

a_ncco = 3.93   # A
vF_ncco = 2.2e7 # cm/s
hvF_ncco = hbar_meV_s * vF_ncco * 1e8  # meV A
Tstar_slope = 2.6 * hvF_ncco / (np.pi * kB * a_ncco * 0.96)
print(f"NCCO hbar*vF = {hvF_ncco:.1f} meV A => xi_th(T)/a = {hvF_ncco/(np.pi*kB*a_ncco):.1f} / T(K)")
print(f"Motoyama Eq. (2) [xi*/a = 0.96/(0.171 - x)] + xi* = 2.6*xi_th => T*(x) = {Tstar_slope:.0f} * (0.171 - x) K:")
for xx in [0.038, 0.075, 0.106, 0.129, 0.145]:
    xistar_a = 0.96 / (0.171 - xx)
    Tst = Tstar_slope * (0.171 - xx)
    print(f"  x={xx:.3f}: xi*/a = {xistar_a:5.1f} ({xistar_a*a_ncco:5.1f} A), T* = {Tst:5.0f} K")

J_ncco = 125.0  # meV
hc_ncco = 1.18 * math.sqrt(2.0) * J_ncco * a_ncco
g_ncco_05 = (3.0 * ZETA3 / np.pi) * 3.0 * R_gas * (kB * a_ncco / hc_ncco)**2 * 0.5
print(f"Clean (d=2, z=1) AF QCP in NCCO (Nm=3, hc_sw={hc_ncco:.0f} meV A): "
      f"gamma_AF(T=0.5 K) = {g_ncco_05:.5f} mJ/(mol K^2) (vanishes as T^+1!)")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS AND VERIFICATION CHECKS PASSED! (elapsed: {time.time() - t_start:.1f} s)")
print("=" * 78)
