#!/usr/bin/env python3
"""
Verification script for PC-000099 (PC-99):
Physical origin of the Galactic Center GeV gamma-ray excess (Revised).

Reproduces and asserts every analytical identity, discrete 3D-FFT compound-Poisson
check, 2D pixel-space validation, idealized expected-sensitivity & nuisance-profiling
benchmark, E_min spectral-break scan, finite-S heterogeneity MLE, recomputed
Theorem 4 Fundamental-Plane bulge-MSP scan (consistent with List et al. PRL 2026
arXiv:2507.17804 < 1 photon/source and nside=256 sensitivity), and full
(Gamma, E_cut, b) common-spectrum >10 GeV spectral map reported in SOLUTION.md
and CHANGES.md.

Uses only Python stdlib, numpy, and scipy. Runs offline in < 30 s.
"""

import time
import numpy as np
from scipy import integrate, special, optimize

t0 = time.perf_counter()

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED INPUT PARAMETERS (ALL CITED IN SOLUTION.md)
# ==============================================================================
GeV_to_erg = 1.602176634e-3
kpc_to_cm  = 3.085677581e21

# Galactic geometry & GCE luminosity:
# - d_GC = 8.2 kpc, gNFW inner slope gamma = 1.2 (Calore+ 2015 arXiv:1409.0042;
#   Di Mauro 2021 arXiv:2101.04694), scale radius r_s = 20 kpc
R_SUN     = 8.2
R_S       = 20.0
GAMMA_NFW = 1.2
# - L_GCE (>0.1 GeV, r < 3 kpc) = (2.1 +/- 0.3)e37 erg/s
#   (Dinsmore & Slatyer 2022 arXiv:2112.09699; Cholis+ 2022 arXiv:2112.09706;
#    Holst & Hooper 2025 arXiv:2403.00978)
L_GCE_BOL = 2.1e37

# Fermi-LAT 812-week P8R3 ULTRACLEANVETO PSF3 dataset (List+ PRL 2026 arXiv:2507.17804):
# - 1-photon flux threshold F_1gamma = 8.8e-12 ph cm^-2 s^-1 in 2-20 GeV (Sec. S.II.B)
F_1GAMMA  = 8.8e-12
E_EXP     = 1.0 / F_1GAMMA  # 1.13636e11 cm^2 s
Z_90      = 1.2815515655446004  # one-sided 90% Gaussian quantile
# - HEALPix nside=256 pixel solid angle & equivalent 1D Gaussian sigma
OMEGA_PIX_256 = 4.0 * np.pi / (12.0 * 256.0**2)
SIG_PIX_256   = np.sqrt(OMEGA_PIX_256 / 12.0)

# Holst & Hooper (PRD 2025 arXiv:2403.00978) 3PC disk MSP log-normal LF & threshold:
# - Best-fit disk LF: <L_gamma> = 5.9e32 erg/s, sigma_L = 2.3 (2.33 unrounded), L_0 = 3.9e31
# - 3PC sensitivity rescaling kappa = 5.1, log-normal threshold scatter sigma_F = 0.64
L0_DISK_HH24   = 3.9e31
SIGL_DISK_HH24 = 2.33  # L0 * exp(2.33^2 / 2) = 5.89e32 erg/s
SIG_F_3PC      = 0.64
L_TH_4FGL      = 2.0e34  # Dinsmore & Slatyer (2022 arXiv:2112.09699) bulge 4FGL threshold
L_MASK_3FGL    = 5.0e34  # 3FGL masking threshold for unresolved population in 2507.17804

# Kalapotharakos et al. (2019 arXiv:1904.01765; 2026 arXiv:2512.15065) Fundamental Plane:
# - L_gamma ~ Ec^{4/3} B_*^{1/6} Edot^{5/12}
# - Constant-efficiency RRLmax branch (L_gamma ~ 0.21 Edot): Ec ~ L_gamma^{7/16} B_*^{-1/8}
# - Steeper potential-drop-limited (PDL) branch below Edot_TR: Ec ~ L_gamma^{7/11}
# - High-Edot pair-regulated screening branch: Ec flattens (~ L_gamma^{1/8})
# - Empirical scatter around FP: 0.35 dex in L_gamma => sigma_ln_Ec = (0.35/(4/3))*ln(10)
BETA_LO    = 7.0 / 16.0
BETA_HI    = 1.0 / 8.0
BETA_PDL   = 7.0 / 11.0
SIG_DEX_FP = 0.35
SIG_LN_EC  = (SIG_DEX_FP / (4.0 / 3.0)) * np.log(10.0)  # 0.60443

# ==============================================================================
# SECTION 1: EXACT DISCRETE VERIFICATION OF THEOREMS 1 & 2 (3-BIN 3D FFT)
# ==============================================================================
print("=" * 80)
print("SECTION 1: EXACT DISCRETE VERIFICATION OF THEOREMS 1 & 2 (3-BIN 3D FFT)")
print("=" * 80)

mu_bg_t1  = np.array([0.35, 0.08, 0.015])
N_tot_t1  = 2.0
F_vals_t1 = np.array([0.05, 0.25])
w_t1      = np.array([0.80, 0.20])
q_t1      = np.array([[0.80, 0.17, 0.03],
                      [0.40, 0.38, 0.22]])

mu_gce_t1 = N_tot_t1 * np.sum(w_t1[:, None] * F_vals_t1[:, None] * q_t1, axis=0)
mu_tot_t1 = mu_bg_t1 + mu_gce_t1
C_t1      = N_tot_t1 * np.einsum('j,j,ja,jb->ab', w_t1, F_vals_t1**2, q_t1, q_t1)

def cpg_3bin_pmf(mu_bg, N_tot, F_vals, weights, q_mat, eps, K_max=28):
    """Exact discrete 3-energy-bin compound Poisson PMF via 3D FFT of ME-CPG."""
    idx = np.arange(K_max)
    z = np.exp(-2j * np.pi * idx / K_max)
    z1, z2, z3 = np.meshgrid(z, z, z, indexing='ij')
    dz = [z1 - 1.0, z2 - 1.0, z3 - 1.0]
    logG = mu_bg[0]*dz[0] + mu_bg[1]*dz[1] + mu_bg[2]*dz[2]
    if eps == 0.0:
        mg = N_tot * np.sum(weights[:, None] * F_vals[:, None] * q_mat, axis=0)
        logG = logG + mg[0]*dz[0] + mg[1]*dz[1] + mg[2]*dz[2]
    else:
        for w, F, q in zip(weights, F_vals, q_mat):
            arg = eps * F * (q[0]*dz[0] + q[1]*dz[1] + q[2]*dz[2])
            logG = logG + (N_tot / eps) * w * (np.exp(arg) - 1.0)
    return np.fft.ifftn(np.exp(logG)).real

I_t1_analytic = 0.5 * np.sum((C_t1**2) / np.outer(mu_tot_t1, mu_tot_t1))
h = 1e-4
P0  = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, 0.0, K_max=24)
Ph  = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, h,   K_max=24)
P2h = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, 2*h, K_max=24)
dP  = (-3.0*P0 + 4.0*Ph - P2h) / (2.0*h)
mask_p0 = P0 > 1e-11
I_t1_fft = np.sum((dP[mask_p0]**2) / P0[mask_p0])
rel_err_t1 = abs(I_t1_analytic - I_t1_fft) / I_t1_analytic

k_idx = np.arange(24)
k1, k2, k3 = np.meshgrid(k_idx, k_idx, k_idx, indexing='ij')

def charlier_score_grid(C_deriv, mu_model, K_max=24):
    ki = np.arange(K_max)
    g1, g2, g3 = np.meshgrid(ki, ki, ki, indexing='ij')
    gs = [g1, g2, g3]
    H1 = [(gs[e] - mu_model[e]) / mu_model[e] for e in range(3)]
    H2 = [((gs[e] - mu_model[e])**2 - gs[e]) / (mu_model[e]**2) for e in range(3)]
    U = np.zeros((K_max, K_max, K_max))
    for a in range(3):
        U += 0.5 * C_deriv[a, a] * H2[a]
        for b in range(a + 1, 3):
            U += C_deriv[a, b] * H1[a] * H1[b]
    return U

U_t1 = charlier_score_grid(C_t1, mu_tot_t1, K_max=24)
max_score_diff = np.max(np.abs(U_t1[mask_p0] - dP[mask_p0]/P0[mask_p0]) * P0[mask_p0])

print(f"Non-Gaussian regime mu_tot = {np.round(mu_tot_t1, 4)}")
print(f"  Theorem 1 analytical I(0)  = {I_t1_analytic:.12f}")
print(f"  Exact 3D-FFT discrete I(0) = {I_t1_fft:.12f}  (rel err = {rel_err_t1:.3e})")
print(f"  Max P0*|U_Charlier - dlnP| = {max_score_diff:.3e}")
assert rel_err_t1 < 1e-5
assert max_score_diff < 1e-6

# 1B. Theorem 2A (all-orders Leane-Slatyer non-negativity on smooth DM sky)
delta_mu_t2 = np.array([+0.20, -0.05, +0.012])
mu_true_dm  = mu_tot_t1 + delta_mu_t2
P_true_dm   = (
    np.exp(-mu_true_dm[0]) * (mu_true_dm[0]**k1) / special.factorial(k1) *
    np.exp(-mu_true_dm[1]) * (mu_true_dm[1]**k2) / special.factorial(k2) *
    np.exp(-mu_true_dm[2]) * (mu_true_dm[2]**k3) / special.factorial(k3)
)
EU_dm_num   = np.sum(P_true_dm * U_t1)
r_t2        = delta_mu_t2 / mu_tot_t1
EU_dm_ana   = 0.5 * (r_t2 @ C_t1 @ r_t2)
rel_err_t2a = abs(EU_dm_num - EU_dm_ana) / EU_dm_ana

print(f"Theorem 2A (smooth DM sky, large mismodeling r = {np.round(r_t2, 3)}):")
print(f"  Exact discrete E_true[U]   = {EU_dm_num:.12f}")
print(f"  Analytical 0.5 r^T C r     = {EU_dm_ana:.12f}  (rel err = {rel_err_t2a:.3e})")
assert rel_err_t2a < 1e-12
assert EU_dm_ana > 0.0

# 1C. Theorem 2B (exact all-orders signed mean-refitting dilution law on PS sky)
eps_true    = 2.0
delta_A     = 0.50
A_hat       = 1.0 + delta_A
mu_bg_model = mu_bg_t1 - np.array([0.04, 0.015, 0.002])
mu_model_2b = mu_bg_model + A_hat * mu_gce_t1
delta_mu_2b = mu_tot_t1 - mu_model_2b
C_deriv_hat = A_hat * C_t1
I_hat_2b    = 0.5 * np.sum((C_deriv_hat**2) / np.outer(mu_model_2b, mu_model_2b))

P_true_ps   = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, eps_true, K_max=32)
U_2b        = charlier_score_grid(C_deriv_hat, mu_model_2b, K_max=32)
eps_hat_num = np.sum(P_true_ps * U_2b) / I_hat_2b
r_2b        = delta_mu_2b / mu_model_2b
B_ls_2b     = (0.5 * (r_2b @ C_deriv_hat @ r_2b)) / I_hat_2b
eps_hat_ana = eps_true / (1.0 + delta_A) + B_ls_2b
rel_err_t2b = abs(eps_hat_num - eps_hat_ana) / eps_hat_ana

print(f"Theorem 2B (finite-S PS sky eps_true={eps_true:.1f}, GCE overfit delta_A=+{delta_A:.2f}):")
print(f"  Exact discrete E[eps_hat]  = {eps_hat_num:.12f}")
print(f"  Exact formula eps/(1+dA)+B = {eps_hat_ana:.12f}  (= {eps_true/(1+delta_A):.4f} + {B_ls_2b:.4f}, rel err = {rel_err_t2b:.3e})")
print(f"  Net bias (E[eps_hat]/true) = {eps_hat_ana/eps_true:.4f} (< 1: downward 'too dim' bias!)")
assert rel_err_t2b < 1e-11
assert eps_hat_ana < eps_true

# ==============================================================================
# SECTION 2: 2D PIXEL CHECK, IDEALIZED EXPECTED SENSITIVITY & NUISANCE PROFILING
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 2: 2D PIXEL CHECK, IDEALIZED EXPECTED SENSITIVITY & PROFILING (REQ. 2)")
print("=" * 80)

# 2A. 16x16 steep-cusp pixel-grid exact matrix Fisher sum vs Parseval formula
nx, ny = 16, 16
dth_g  = np.deg2rad(0.20)
dOm_g  = dth_g**2
xs = (np.arange(nx) - (nx - 1) / 2.0) * dth_g
ys = (np.arange(ny) - (ny - 1) / 2.0) * dth_g
Xg, Yg = np.meshgrid(xs, ys, indexing='ij')
coords_g = np.column_stack([Xg.ravel(), Yg.ravel()])
r_cent = np.sqrt(Xg**2 + (Yg + np.deg2rad(5.0))**2).ravel()
Phi_g_patch = 1.0e-6 * (r_cent / np.deg2rad(5.0))**(-1.5)
Phi_b_patch = 9.0e-6 * (np.deg2rad(5.0) / (Yg.ravel() + np.deg2rad(6.5)))
Q_3p   = np.array([0.65, 0.25, 0.10])
g_3p   = np.array([0.60, 0.27, 0.13])
sig_3p = np.deg2rad(np.array([0.22, 0.15, 0.10]))

Lbox = nx * dth_g
dx_g = coords_g[:, None, 0] - coords_g[None, :, 0]
dy_g = coords_g[:, None, 1] - coords_g[None, :, 1]
dx_g -= Lbox * np.round(dx_g / Lbox)
dy_g -= Lbox * np.round(dy_g / Lbox)
r2_g = dx_g**2 + dy_g**2

P_mats = []
for s in sig_3p:
    K = np.exp(-0.5 * r2_g / (s**2))
    K /= np.sum(K, axis=0, keepdims=True)
    P_mats.append(K)

mu_g_pe = np.column_stack([P_mats[e] @ (Phi_g_patch * dOm_g * E_EXP * Q_3p[e]) for e in range(3)])
mu_b_pe = np.column_stack([P_mats[e] @ (Phi_b_patch * dOm_g * E_EXP * g_3p[e]) for e in range(3)])
mu_t_pe = mu_g_pe + mu_b_pe

I_pix_exact = 0.0
src_w = Phi_g_patch * dOm_g
for a in range(3):
    for b in range(3):
        C_ab = (E_EXP**2 * Q_3p[a] * Q_3p[b]) * ((P_mats[a] * src_w[None, :]) @ P_mats[b].T)
        I_pix_exact += 0.5 * np.sum((C_ab**2) / np.outer(mu_t_pe[:, a], mu_t_pe[:, b]))

K_p3 = 1.0 / (8.0 * np.pi * (sig_3p[:, None]**2 + sig_3p[None, :]**2))
w_pe = (E_EXP * Q_3p[None, :]) * (mu_g_pe / mu_t_pe)
I_parseval = np.sum(np.einsum('pa,ab,pb->p', w_pe, K_p3, w_pe) * dOm_g)
rel_disc_2d = (I_parseval - I_pix_exact) / I_pix_exact
print(f"2D 16x16 steep-cusp pixel-space check: I_exact={I_pix_exact:.5e}, I_Parseval={I_parseval:.5e} (diff={rel_disc_2d*100:+.2f}%)")
assert abs(rel_disc_2d) < 0.03

# 2B. 2D Inner Galaxy ROI (r < 25 deg, |b| > 2 deg, 80% unmasked)
def spec_bpl(E):
    """Calore, Cholis & Weniger (2015, arXiv:1409.0042) best-fit broken power law."""
    return np.where(E < 2.06, (E / 2.06)**(-1.42), (E / 2.06)**(-2.63))

def spec_plec(E, Gamma=1.45, Ec=3.5, b=1.0):
    """MSP PLEC spectrum (McCann 2015 arXiv:1412.2422; 3PC arXiv:2307.11132)."""
    return (E / 2.0)**(-Gamma) * np.exp(-np.minimum((E / Ec)**b, 500.0))

def spec_dm40(E):
    """Representative 40 GeV DM -> b bbar spectral shape (Cholis+ 2022 arXiv:2112.09706)."""
    x = np.asarray(E) / 40.0
    out = np.zeros_like(x, dtype=float)
    m = (x > 0.0) & (x < 1.0)
    out[m] = (x[m]**(-1.5)) * ((1.0 - x[m])**3.5) * np.exp(-4.0 * x[m])
    return out if np.ndim(E) > 0 else float(out)

def aeff_rel(E):
    """Pass 8 ULTRACLEANVETO PSF3 relative effective area turn-on below 1 GeV."""
    return 1.0 / (1.0 + (0.35 / E)**1.5)

def sig_psf3_rad(E):
    """Fermi-LAT Pass 8 PSF3 1D Gaussian sigma."""
    r68_deg = np.sqrt((0.18 * (E / 2.0)**(-0.8))**2 + 0.045**2)
    return np.deg2rad(r68_deg / 1.509592145)

def rho_gnfw(r):
    return (r / R_S)**(-GAMMA_NFW) * (1.0 + r / R_S)**(-(3.0 - GAMMA_NFW))

def J_los(th_rad):
    def f(s):
        r = np.maximum(np.sqrt(R_SUN**2 + s**2 - 2.0 * R_SUN * s * np.cos(th_rad)), 1e-4)
        return rho_gnfw(r)**2
    s0 = R_SUN * np.cos(th_rad)
    return integrate.quad(f, 0.0, s0, limit=100)[0] + integrate.quad(f, s0, 30.0, limit=100)[0]

th_tab = np.geomspace(0.05, 26.0, 180)
J_tab  = np.array([J_los(np.deg2rad(t)) for t in th_tab])
m3k    = th_tab <= 21.5
J_tot_3kpc = 2.0 * np.pi * np.trapezoid(J_tab[m3k] * np.sin(np.deg2rad(th_tab[m3k])), np.deg2rad(th_tab[m3k]))

# 3D gNFW (gamma=1.2, r < 3 kpc) exact line-of-sight distance distribution
r_pts = np.geomspace(0.05, 3.0, 60)
dr_w  = np.gradient(r_pts)
w_r   = (r_pts**2) * (rho_gnfw(r_pts)**2) * dr_w
w_r  /= np.sum(w_r)
ca_pts, ca_w = np.polynomial.legendre.leggauss(15)
ca_w /= 2.0
RR, CA = np.meshgrid(r_pts, ca_pts, indexing='ij')
S_kpc = np.sqrt(R_SUN**2 + RR**2 - 2.0 * R_SUN * RR * CA).ravel()
W_s   = np.outer(w_r, ca_w).ravel()
inv_4pis2      = 1.0 / (4.0 * np.pi * (S_kpc * kpc_to_cm)**2)
mean_inv_4pis2 = np.sum(W_s * inv_4pis2)
dist_enh       = np.sum(W_s * inv_4pis2**2) / (mean_inv_4pis2**2)
d_eff_kpc      = np.sqrt(1.0 / (4.0 * np.pi * mean_inv_4pis2)) / kpc_to_cm
print(f"3D gNFW (r<3 kpc) distance stats: d_eff={d_eff_kpc:.3f} kpc, E[s^-4]/(E[s^-2])^2={dist_enh:.4f}")

n_grid = 180
l_vals = np.linspace(-25.0, 25.0, n_grid)
b_vals = np.linspace(-25.0, 25.0, n_grid)
dl, db = np.deg2rad(l_vals[1] - l_vals[0]), np.deg2rad(b_vals[1] - b_vals[0])
L_g, B_g = np.meshgrid(l_vals, b_vals, indexing='ij')
R_deg    = np.sqrt(L_g**2 + B_g**2)
roi_mask = (R_deg <= 25.0) & (np.abs(B_g) >= 2.0)
dOmega_g = dl * db * np.cos(np.deg2rad(B_g))
J_map    = np.interp(R_deg, th_tab, J_tab) * roi_mask
f_3fgl_unmasked = 0.80

E_bol_bpl, _  = integrate.quad(lambda u: np.exp(2*u)*spec_bpl(np.exp(u)), np.log(0.1), np.log(100.0))
N_2_20_bpl, _ = integrate.quad(lambda u: np.exp(u)*spec_bpl(np.exp(u)), np.log(2.0), np.log(20.0))
F_gce_3kpc    = (L_GCE_BOL * mean_inv_4pis2 / GeV_to_erg) * (N_2_20_bpl / E_bol_bpl)
Phi_gce_map   = F_gce_3kpc * (J_map / J_tot_3kpc)
F_gce_roi     = np.sum(Phi_gce_map * dOmega_g) * f_3fgl_unmasked
J_norm_roi    = (J_map / J_tot_3kpc)[roi_mask]

E_edges_2 = np.geomspace(2.0, 20.0, 11)
Em_2      = np.sqrt(E_edges_2[:-1] * E_edges_2[1:])
def bfrac_2(fn):
    v = np.array([integrate.quad(fn, E_edges_2[i], E_edges_2[i+1])[0] for i in range(10)])
    return v / np.sum(v)

Q_bpl_2  = bfrac_2(spec_bpl)
Q_plec_2 = bfrac_2(lambda E: spec_plec(E, 1.45, 3.5))
g_pi0_2  = bfrac_2(lambda E: E**(-2.7))
g_ic_2   = bfrac_2(lambda E: E**(-2.4))
g_bg_2   = 0.75 * g_pi0_2 + 0.25 * g_ic_2

sig_c_2   = sig_psf3_rad(Em_2)
sig_256_2 = np.sqrt(sig_c_2**2 + SIG_PIX_256**2)
Kc_2      = 1.0 / (8.0 * np.pi * (sig_c_2[:, None]**2 + sig_c_2[None, :]**2))
K256_2    = 1.0 / (8.0 * np.pi * (sig_256_2[:, None]**2 + sig_256_2[None, :]**2))

bg_fid = (1.0 / (np.abs(B_g) + 1.5) * np.exp(-np.abs(L_g) / 25.0) + 0.08) * roi_mask
i0 = np.argmin(np.abs(l_vals))
i5 = np.argmin(np.abs(b_vals - 5.0))
pg_bpl = Phi_gce_map[roi_mask][:, None]
dw_roi = dOmega_g[roi_mask] * f_3fgl_unmasked

print(f"F_gce(<3 kpc, 2-20 GeV) = {F_gce_3kpc:.3e} ph/cm^2/s ({F_gce_3kpc*E_EXP:,.0f} ph)")
print(f"F_gce(ROI |b|>2, 80% unmasked) = {F_gce_roi:.3e} ph/cm^2/s ({F_gce_roi*E_EXP:,.0f} ph)")
print("\nIdealized unprofiled expected 90% sensitivity (fiducial schematic bg, NOT a sky bound):")
cr_results = {}
for f5 in [0.08, 0.10, 0.12]:
    Phi_bg_map = ((1.0 - f5) / f5) * Phi_gce_map[i0, i5] * (bg_fid / bg_fid[i0, i5])
    pb = Phi_bg_map[roi_mask][:, None]
    for Qname, Q in [("BPL", Q_bpl_2), ("PLEC", Q_plec_2)]:
        mu_g = pg_bpl * Q[None, :] * E_EXP
        mu_b = pb * g_bg_2[None, :] * E_EXP
        f_e  = mu_g / (mu_g + mu_b)
        w    = (E_EXP * Q[None, :]) * f_e
        Ic   = np.sum(np.einsum('pa,ab,pb->p', w, Kc_2, w) * dw_roi)
        I256 = np.sum(np.einsum('pa,ab,pb->p', w, K256_2, w) * dw_roi)
        F90_c   = Z_90 / np.sqrt(Ic)
        F90_256 = Z_90 / np.sqrt(I256)
        N90_c   = F_gce_3kpc / F90_c
        N90_256 = F_gce_3kpc / F90_256
        loss    = (1.0 - I256 / Ic) * 100.0
        cr_results[(f5, Qname)] = (F90_256, N90_256, F90_c, N90_c, loss, Ic, I256)
        print(f"  f(5deg)={f5:.2f} {Qname:4s}: F90(256)={F90_256:.2e} ({F90_256*E_EXP:.2f} ph/src, mono N90={N90_256:,.0f}) | "
              f"F90(cont)={F90_c:.2e} ({F90_c*E_EXP:.2f} ph/src, mono N90={N90_c:,.0f}) | 256 loss={loss:.1f}%")
        # Assert Request 2 fact: all nside=256 fiducial monochromatic sensitivities are < 35,000
        assert N90_256 < 35000.0

F90_256_FID = cr_results[(0.10, "PLEC")][0]  # 6.49e-12 ph/cm^2/s
assert 38.0 < cr_results[(0.10, "PLEC")][4] < 40.5
assert 40.5 < cr_results[(0.10, "BPL")][4] < 42.5

# 2C. Dependence on schematic diffuse spatial profile vs invariance of nside=256 pixelization loss
print("\nBackground spatial-shape sensitivity check (f(5deg)=0.10, nside=256):")
bg_variants = [
    ("Fiducial (b0=1.5, a=1.0, L=25, iso=0.08)", bg_fid),
    ("Steeper disk (b0=0.5, a=1.3, L=18, iso=0.05)",
     (1.0 / (np.abs(B_g) + 0.5)**1.3 * np.exp(-np.abs(L_g) / 18.0) + 0.05) * roi_mask),
    ("Flatter/thicker (b0=3.0, a=0.7, L=40, iso=0.15)",
     (1.0 / (np.abs(B_g) + 3.0)**0.7 * np.exp(-np.abs(L_g) / 40.0) + 0.15) * roi_mask),
    ("Purely exponential (exp(-|b|/4 - |l|/25)+0.08)",
     (np.exp(-np.abs(B_g)/4.0 - np.abs(L_g)/25.0) + 0.08) * roi_mask),
]
losses_bpl, losses_plec = [], []
for bname, bmap in bg_variants:
    Phi_bg = 9.0 * Phi_gce_map[i0, i5] * (bmap / bmap[i0, i5])
    pb = Phi_bg[roi_mask][:, None]
    out_parts = []
    for qn, Q in [("BPL", Q_bpl_2), ("PLEC", Q_plec_2)]:
        mu_g = pg_bpl * Q[None, :] * E_EXP
        mu_b = pb * g_bg_2[None, :] * E_EXP
        w    = (E_EXP * Q[None, :]) * (mu_g / (mu_g + mu_b))
        Ic   = np.sum(np.einsum('pa,ab,pb->p', w, Kc_2, w) * dw_roi)
        I256 = np.sum(np.einsum('pa,ab,pb->p', w, K256_2, w) * dw_roi)
        F90  = Z_90 / np.sqrt(I256)
        N90  = F_gce_3kpc / F90
        loss = (1.0 - I256 / Ic) * 100.0
        (losses_bpl if qn == "BPL" else losses_plec).append(loss)
        out_parts.append(f"{qn}: F90={F90:.2e} (N90={N90:,.0f}, loss={loss:.2f}%)")
    print(f"  {bname:48s} | " + " | ".join(out_parts))

# Assert exact spatial-morphology invariance of nside=256 pixelization loss
assert max(losses_bpl) - min(losses_bpl) < 0.05
assert max(losses_plec) - min(losses_plec) < 0.05

# 2D. 2D ROI Nuisance-Parameter Profiling (Fiducial bg, f(5deg)=0.10, nside=256)
print("\n2D ROI Nuisance-Parameter Profiling (Fiducial bg, f(5deg)=0.10, 2-20 GeV, nside=256):")
Phi_bg_10 = 9.0 * Phi_gce_map[i0, i5] * (bg_fid / bg_fid[i0, i5])
pb_10     = Phi_bg_10[roi_mask][:, None]
for qn, Q in [("BPL", Q_bpl_2), ("PLEC", Q_plec_2)]:
    mu_t = (pg_bpl * Q[None, :] + pb_10 * g_bg_2[None, :]) * E_EXP
    for scen, fg_sp in [("Diffuse-shaped pi0/IC clumping", pb_10[:, 0]),
                        ("GCE-shaped pi0/IC mismodeling",  pg_bpl[:, 0])]:
        s_list = [pg_bpl[:, 0] * (E_EXP**2), fg_sp * (E_EXP**2), fg_sp * (E_EXP**2)]
        u_list = [Q, g_pi0_2, g_ic_2]
        Fmat = np.zeros((3, 3))
        for j in range(3):
            for k in range(j, 3):
                w_jk = (u_list[j][None, :] * u_list[k][None, :]) / mu_t
                val  = np.sum(dw_roi * s_list[j] * s_list[k] * np.einsum('pa,ab,pb->p', w_jk, K256_2, w_jk))
                Fmat[j, k] = Fmat[k, j] = val
        I_un = Fmat[0, 0]
        I_p1 = Fmat[0, 0] - Fmat[0, 1]**2 / Fmat[1, 1]
        I_p2 = float(Fmat[0, 0] - Fmat[0, 1:] @ np.linalg.solve(Fmat[1:, 1:], Fmat[1:, 0]))
        F90_un, F90_p1, F90_p2 = Z_90 / np.sqrt(I_un), Z_90 / np.sqrt(I_p1), Z_90 / np.sqrt(I_p2)
        print(f"  {qn:4s} | {scen:30s} | unprof: F90={F90_un:.2e} (N90={F_gce_3kpc/F90_un:6,.0f}) | "
              f"+pi0: F90={F90_p1:.2e} (N90={F_gce_3kpc/F90_p1:6,.0f}, ret={I_p1/I_un*100:5.1f}%) | "
              f"+pi0+IC: F90={F90_p2:.2e} (N90={F_gce_3kpc/F90_p2:6,.0f}, ret={I_p2/I_un*100:5.1f}%)")
        assert I_p2 < I_p1 < I_un

# ==============================================================================
# SECTION 3: E_min SPECTRAL-BREAK BLIND SPOT & MULTI-ENERGY MONOTONICITY
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 3: E_min SCAN (2.0 -> 0.5 GeV) — 1-BIN DEGRADATION vs MULTI-E GAIN")
print("=" * 80)

def g_pi0_fn(E): return (E / 2.0)**(-2.7)
def g_ic_fn(E):  return (E / 2.0)**(-2.4)
def g_fb_fn(E):  return (E / 2.0)**(-2.0)
def g_blz_fn(E): return (E / 2.0)**(-2.2)

emin_table = {}
for gname, gce_fn in [("BPL (1409.0042)", spec_bpl),
                      ("PLEC (Ec=3.0 GeV)", lambda E: spec_plec(E, 1.45, 3.0)),
                      ("DM 40GeV bb", spec_dm40)]:
    print(f"\n--- {gname} (fixed target parameter: F_eff in [2, 20] GeV; f_GCE(2 GeV)=0.12) ---")
    g2 = gce_fn(2.0)
    def gce_norm(E): return gce_fn(E) / g2
    amp_gce = 0.12 / 0.88
    N_2_20, _ = integrate.quad(gce_norm, 2.0, 20.0)

    I_m_ref = I_1b_ref = None
    prev_Im, prev_Ip = 0.0, -1.0
    for Emin in [2.0, 1.4, 1.0, 0.7, 0.5]:
        nbins = int(round(10.0 * np.log10(20.0 / Emin)))
        Ee = np.geomspace(Emin, 20.0, nbins + 1)
        Em = np.sqrt(Ee[:-1] * Ee[1:])
        r_e      = np.array([integrate.quad(lambda E: aeff_rel(E)*gce_norm(E), Ee[i], Ee[i+1])[0] for i in range(nbins)]) / N_2_20
        mu_gce_e = amp_gce * N_2_20 * r_e
        mu_pi0_e = np.array([integrate.quad(lambda E: aeff_rel(E)*g_pi0_fn(E), Ee[i], Ee[i+1])[0] for i in range(nbins)])
        mu_ic_e  = np.array([integrate.quad(lambda E: aeff_rel(E)*g_ic_fn(E),  Ee[i], Ee[i+1])[0] for i in range(nbins)])
        mu_fb_e  = np.array([integrate.quad(lambda E: aeff_rel(E)*g_fb_fn(E),  Ee[i], Ee[i+1])[0] for i in range(nbins)])
        mu_blz_e = np.array([integrate.quad(lambda E: aeff_rel(E)*g_blz_fn(E), Ee[i], Ee[i+1])[0] for i in range(nbins)])
        mu_bg_e  = 0.75 * mu_pi0_e + 0.25 * mu_ic_e
        mu_tot_e = mu_gce_e + mu_bg_e

        sig_e = np.sqrt(sig_psf3_rad(Em)**2 + SIG_PIX_256**2)
        K_mat = 1.0 / (8.0 * np.pi * (sig_e[:, None]**2 + sig_e[None, :]**2))

        v0 = (mu_gce_e * r_e) / mu_tot_e
        I_multi = float(v0 @ K_mat @ v0)

        r_tot = np.sum(r_e)
        w_psf = r_e / r_tot
        def int1(ell):
            Kb = np.sum(w_psf * np.exp(-0.5 * (sig_e * ell)**2))
            return (ell / (2.0 * np.pi)) * (Kb**4)
        psf1, _ = integrate.quad(int1, 0.0, 20.0 / np.min(sig_e), limit=200)
        I_1b = 0.5 * ((np.sum(mu_gce_e) * r_tot / np.sum(mu_tot_e))**2) * psf1

        def prof_I(fg_vecs):
            us = [np.sqrt(amp_gce * N_2_20) * r_e] + fg_vecs
            M = len(us)
            F = np.zeros((M, M))
            for i in range(M):
                for j in range(i, M):
                    vv = (us[i] * us[j]) / mu_tot_e
                    F[i, j] = F[j, i] = vv @ K_mat @ vv
            return float(F[0, 0] - F[0, 1:] @ np.linalg.solve(F[1:, 1:], F[1:, 0]))

        I_prof_pi0    = prof_I([mu_pi0_e])
        I_prof_pi0_ic = prof_I([mu_pi0_e, mu_ic_e])
        I_prof_blz    = prof_I([mu_blz_e])
        I_prof_fb     = prof_I([mu_fb_e])

        v_pi0_m = (np.sqrt(amp_gce * N_2_20) * r_e * mu_pi0_e) / mu_tot_e
        I_0p_m  = float(v_pi0_m @ K_mat @ v_pi0_m)
        w_pi0   = mu_pi0_e / np.sum(mu_pi0_e)
        def int0p(ell):
            Kq = np.sum(w_psf * np.exp(-0.5 * (sig_e * ell)**2))
            Kp = np.sum(w_pi0 * np.exp(-0.5 * (sig_e * ell)**2))
            return (ell / (2.0 * np.pi)) * (Kq**2) * (Kp**2)
        p0p, _ = integrate.quad(int0p, 0.0, 20.0 / np.min(sig_e), limit=200)
        I_0p_1b = 0.5 * (amp_gce * N_2_20 * (r_tot**2) * (np.sum(mu_pi0_e)**2) / (np.sum(mu_tot_e)**2)) * p0p
        bias_ratio_pi0 = (I_0p_m / I_multi) / (I_0p_1b / I_1b)

        if I_m_ref is None:
            I_m_ref, I_1b_ref = I_multi, I_1b

        assert I_multi > prev_Im
        assert I_prof_pi0 > prev_Ip
        prev_Im, prev_Ip = I_multi, I_prof_pi0

        emin_table[(gname, Emin)] = (I_1b/I_1b_ref, I_multi/I_m_ref, I_multi/I_1b,
                                     I_prof_pi0/I_m_ref, I_prof_pi0_ic/I_m_ref,
                                     I_prof_blz/I_multi, I_prof_fb/I_multi, bias_ratio_pi0)
        print(f"  E_min={Emin:3.1f} ({nbins:2d}b): I_1b/I_1b(2)={I_1b/I_1b_ref:5.3f} | "
              f"I_m/I_m(2)={I_multi/I_m_ref:5.3f} | I_m/I_1b={I_multi/I_1b:5.3f} | "
              f"Ip(pi0)/Im2={I_prof_pi0/I_m_ref:6.4f} | Ip(pi0+IC)/Im2={I_prof_pi0_ic/I_m_ref:6.4f} | "
              f"Ret(blz)={I_prof_blz/I_multi:.3f} | Ret(FB)={I_prof_fb/I_multi:.3f} | BR(pi0)={bias_ratio_pi0:.3f}")

assert emin_table[("BPL (1409.0042)", 0.5)][0] < 0.90
assert emin_table[("DM 40GeV bb", 0.5)][0] < 0.95
assert emin_table[("BPL (1409.0042)", 0.5)][1] > 2.50
assert emin_table[("PLEC (Ec=3.0 GeV)", 0.5)][1] > 4.00
assert emin_table[("BPL (1409.0042)", 0.5)][3] / emin_table[("BPL (1409.0042)", 2.0)][3] > 400.0

# ==============================================================================
# SECTION 4: THEOREM 3 — SPECTRAL HETEROGENEITY, FINITE-S MLE & POSITIVE BIAS
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 4: THEOREM 3 — EXACT FINITE-S 3D-FFT COMMON-SPEC MLE UNDER FP")
print("=" * 80)

mu_bg_s4 = np.array([1.20, 0.35, 0.12])
w_s4     = np.array([0.85, 0.15])
F_rel_s4 = np.array([1.0, 5.0])
q_s4     = np.array([[0.82, 0.16, 0.02],
                     [0.46, 0.34, 0.20]])
F_mean_s4 = np.sum(w_s4 * F_rel_s4)
Q_obs_s4  = np.sum((w_s4 * F_rel_s4)[:, None] * q_s4, axis=0) / F_mean_s4
F_eff_s4  = np.sum(w_s4 * F_rel_s4**2) / F_mean_s4
mu_gce_s4 = 0.25 * Q_obs_s4
mu_tot_s4 = mu_bg_s4 + mu_gce_s4

Phi_s4   = np.einsum('j,j,ja,jb->ab', w_s4, F_rel_s4**2, q_s4, q_s4) / F_mean_s4
dq_s4    = q_s4 - Q_obs_s4[None, :]
Delta_s4 = np.sum((w_s4 * F_rel_s4**2)[:, None] * dq_s4, axis=0) / F_mean_s4
Sig2_s4  = np.einsum('j,j,ja,jb->ab', w_s4, F_rel_s4**2, dq_s4, dq_s4) / F_mean_s4
decomp_err_s4 = np.max(np.abs(Phi_s4 - (F_eff_s4*np.outer(Q_obs_s4, Q_obs_s4) + np.outer(Q_obs_s4, Delta_s4) + np.outer(Delta_s4, Q_obs_s4) + Sig2_s4)))
assert decomp_err_s4 < 1e-14
assert abs(np.sum(Delta_s4)) < 1e-14
assert np.max(np.abs(Sig2_s4 @ np.ones(3))) < 1e-14
assert np.min(np.linalg.eigvalsh(Sig2_s4)) >= -1e-14

W_s4 = np.outer(Q_obs_s4 / mu_tot_s4, Q_obs_s4 / mu_tot_s4)
eta_lmp_s4 = float(np.sum(W_s4 * Phi_s4) / (np.sum(W_s4 * np.outer(Q_obs_s4, Q_obs_s4)) * F_eff_s4))
print(f"Exact tensor decomposition max err = {decomp_err_s4:.2e} | Analytical LMP eta(0) = {eta_lmp_s4:.4f}")

def cpg_pmf_s4_true(S_eff_t, K_max=32):
    scale = S_eff_t / F_eff_s4
    return np.maximum(cpg_3bin_pmf(mu_bg_s4, 0.25/(F_mean_s4*scale), F_rel_s4*scale, w_s4, q_s4, 1.0, K_max=K_max), 0.0)

def cpg_pmf_s4_comm(S_fit, K_max=32):
    if S_fit <= 1e-8:
        return np.maximum(cpg_3bin_pmf(mu_bg_s4, 1.0, np.array([0.25]), np.array([1.0]), Q_obs_s4[None, :], 0.0, K_max=K_max), 0.0)
    return np.maximum(cpg_3bin_pmf(mu_bg_s4, 0.25/S_fit, np.array([S_fit]), np.array([1.0]), Q_obs_s4[None, :], 1.0, K_max=K_max), 0.0)

for S_true in [0.1, 0.5, 1.0, 2.0, 4.0, 8.0]:
    P_tr = cpg_pmf_s4_true(S_true, K_max=32)
    m = P_tr > 1e-14
    res = optimize.minimize_scalar(lambda s: -np.sum(P_tr[m]*np.log(np.maximum(cpg_pmf_s4_comm(s, K_max=32)[m], 1e-300))),
                                   bounds=(1e-5, 3.0*S_true + 1.0), method='bounded')
    S_hat = res.x
    K1 = 48
    z1d = np.exp(-2j * np.pi * np.arange(K1) / K1)
    dz1 = z1d - 1.0
    scale = S_true / F_eff_s4
    N_s = 0.25 / (F_mean_s4 * scale)
    P1_tr = np.maximum(np.fft.ifft(np.exp(np.sum(mu_bg_s4)*dz1 + N_s*np.sum(w_s4[:,None]*(np.exp((F_rel_s4*scale)[:,None]*dz1[None,:])-1.0), axis=0))).real, 0.0)
    m1 = P1_tr > 1e-14
    res1 = optimize.minimize_scalar(lambda s: -np.sum(P1_tr[m1]*np.log(np.maximum(np.fft.ifft(np.exp(np.sum(mu_bg_s4)*dz1 + (0.25/s)*(np.exp(s*dz1)-1.0))).real[m1], 1e-300))),
                                    bounds=(1e-5, 3.0*S_true + 1.0), method='bounded')
    print(f"  S_eff={S_true:4.1f} ph/src: Multi-E MLE/true={S_hat/S_true:.4f} | 1-bin MLE/true={res1.x/S_true:.4f} | Ratio={S_hat/res1.x:.4f}")
    if S_true == 0.1:
        assert abs(S_hat/S_true - eta_lmp_s4) < 1e-3
    assert S_hat > S_true

# ==============================================================================
# SECTION 5: THEOREM 4A — RECOMPUTED FUNDAMENTAL-PLANE PINCH (REQUEST 1)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 5: THEOREM 4A — RECOMPUTED FUNDAMENTAL-PLANE PINCH (< 1 PHOTON, REQ. 1)")
print("=" * 80)

# 5A. Exact analytical Holst & Hooper 3PC calibration, FP algebra & L_1gamma scale
def N_det_3pc(L0, sigL, L50):
    L_mean = L0 * np.exp(0.5 * sigL**2)
    N_tot  = L_GCE_BOL / L_mean
    p_det  = 0.5 * special.erfc(-(np.log(L0) - np.log(L50)) / np.sqrt(2.0 * (sigL**2 + SIG_F_3PC**2)))
    return N_tot * p_det

L50_3PC    = optimize.brentq(lambda x: N_det_3pc(L0_DISK_HH24, SIGL_DISK_HH24, x) - 20.0, 1e33, 1e36)
N3pc_5xdim = N_det_3pc(L0_DISK_HH24 / 5.0, SIGL_DISK_HH24, L50_3PC)
N3pc_39pct = 0.39 * N_det_3pc(L0_DISK_HH24, SIGL_DISK_HH24, L50_3PC)
print(f"Holst-Hooper 3PC calibration: L_50 = {L50_3PC:.3e} erg/s (= {L50_3PC/L_TH_4FGL:.2f} * 2e34; published kappa=5.1)")
print(f"  5x dimmer disk LF -> N_3PC = {N3pc_5xdim:.2f} | 39% disk LF -> N_3PC = {N3pc_39pct:.2f} (diff = {abs(N3pc_5xdim-N3pc_39pct)/N3pc_39pct*100:.2f}%)")
assert abs(L50_3PC / L_TH_4FGL - 5.1) < 0.15
assert abs(N3pc_5xdim - N3pc_39pct) / N3pc_39pct < 0.01

dim_factor   = 5.0
ec_drop_5x   = dim_factor**BETA_LO       # 2.022x
eta_boost_5x = dim_factor**(7.0 / 5.0)   # 9.518x
B_drop_5x    = dim_factor**(7.0 / 2.0)   # 279.51x
print(f"Fundamental-Plane algebra (5x dimmer bulge MSPs): Ec /{ec_drop_5x:.3f}, offset needs eta_gamma x{eta_boost_5x:.2f} or B_* /{B_drop_5x:.1f}")
print(f"McCann (2015) stacked disk MSPs (b=1, Gamma=1.46, Ec=3.60 GeV): E_peak = {(2.0-1.46)*3.60:.2f} GeV")
assert abs(ec_drop_5x - 5.0**(7/16)) < 1e-12
assert abs(eta_boost_5x - 5.0**(7/5)) < 1e-12
assert abs(B_drop_5x - 5.0**(7/2)) < 1e-12

# Smooth log-parabolic SED peak finder (eliminating discrete grid quantization)
E_sed_grid = np.geomspace(0.3, 30.0, 400)
lnE_sed    = np.log(E_sed_grid)

def smooth_peak(sed_vec):
    k = int(np.argmax(sed_vec))
    if 0 < k < len(sed_vec) - 1:
        y0, y1, y2 = sed_vec[k-1], sed_vec[k], sed_vec[k+1]
        denom = y0 - 2.0*y1 + y2
        if denom < 0.0:
            delta = 0.5 * (y0 - y2) / denom
            return float(np.exp(lnE_sed[k] + delta * (lnE_sed[k+1] - lnE_sed[k])))
    return float(E_sed_grid[k])

plec_cache = {}
def get_plec_tables(Gamma_msp):
    if Gamma_msp in plec_cache:
        return plec_cache[Gamma_msp]
    def plec_raw(E, Ec):
        return (E**(-Gamma_msp)) * np.exp(-np.minimum(E / Ec, 500.0))
    logEc_tab  = np.linspace(np.log(0.15), np.log(40.0), 250)
    Ec_tab     = np.exp(logEc_tab)
    E_bol_tab  = np.zeros(len(Ec_tab))
    N_2_20_tab = np.zeros(len(Ec_tab))
    N_gt10_tab = np.zeros(len(Ec_tab))
    N_bins_tab = np.zeros((len(Ec_tab), 10))
    SED_tab    = np.zeros((len(Ec_tab), len(E_sed_grid)))
    for i, Ec in enumerate(Ec_tab):
        eb, _ = integrate.quad(lambda u: np.exp(2*u)*plec_raw(np.exp(u), Ec), np.log(0.1), np.log(100.0))
        E_bol_tab[i]     = eb
        N_2_20_tab[i], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(2.0), np.log(20.0))
        N_gt10_tab[i], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(10.0), np.log(300.0))
        for e in range(10):
            N_bins_tab[i, e], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(E_edges_2[e]), np.log(E_edges_2[e+1]))
        SED_tab[i, :] = (E_sed_grid**2) * plec_raw(E_sed_grid, Ec) / eb
    def yields_and_sed(Ec_arr, weights_L=None):
        le = np.clip(np.log(Ec_arr), logEc_tab[0], logEc_tab[-1])
        eb = np.exp(np.interp(le, logEc_tab, np.log(E_bol_tab)))
        n2 = np.interp(le, logEc_tab, N_2_20_tab) / eb / GeV_to_erg
        n10 = np.interp(le, logEc_tab, N_gt10_tab) / eb / GeV_to_erg
        nb = np.column_stack([np.interp(le, logEc_tab, N_bins_tab[:, e]) for e in range(10)]) / eb[:, None] / GeV_to_erg
        idx = np.clip(np.searchsorted(logEc_tab, le) - 1, 0, len(logEc_tab) - 2)
        t = (le - logEc_tab[idx]) / (logEc_tab[idx + 1] - logEc_tab[idx])
        if weights_L is not None:
            w_tab = (np.bincount(idx, weights=weights_L * (1.0 - t), minlength=len(Ec_tab)) +
                     np.bincount(idx + 1, weights=weights_L * t, minlength=len(Ec_tab)))
            sed = w_tab @ SED_tab
        else:
            sed = (1.0 - t[:, None]) * SED_tab[idx] + t[:, None] * SED_tab[idx + 1]
        return n2, n10, nb, sed
    plec_cache[Gamma_msp] = yields_and_sed
    return yields_and_sed

# Coincidence of scales: 1-photon bolometric luminosity L_1gamma vs FP transition L_trans
print("\n1-photon bolometric luminosity scale L_1gamma at d_eff = 8.157 kpc (E_peak = 2.0 GeV):")
for g in [1.45, 1.20, 1.00]:
    ys = get_plec_tables(g)
    ec2 = 2.0 / (2.0 - g)
    n2_v, _, _, _ = ys(np.array([ec2]))
    L_1g = F_1GAMMA / (mean_inv_4pis2 * n2_v[0])
    print(f"  Gamma={g:.2f} (Ec={ec2:.2f} GeV): L_1gamma = {L_1g:.3e} erg/s")
    assert 9.0e32 < L_1g < 1.2e33

# 2D Gauss-Hermite quadrature over (ln L, delta_Ec)
gh_x, gh_w = np.polynomial.hermite.hermgauss(31)
gh_w = gh_w / np.sqrt(np.pi)
z1, z2 = np.meshgrid(gh_x * np.sqrt(2.0), gh_x * np.sqrt(2.0), indexing='ij')
w2d = np.outer(gh_w, gh_w).ravel()
z1, z2 = z1.ravel(), z2.ravel()

def Ec_two_regime(L, z2_arr, Ec_t, L_trans, beta_lo, beta_hi, sig_ec):
    ratio = L / L_trans
    scaling = np.where(ratio >= 1.0, ratio**beta_hi, ratio**beta_lo)
    return Ec_t * scaling * np.exp(sig_ec * z2_arr)

def sed_peak_2reg(L0, sigL, Ec_t, L_trans, beta_lo, beta_hi, sig_ec, ys_fn):
    L = L0 * np.exp(sigL * z1)
    keep = L <= 1e35
    wu = w2d[keep] / np.sum(w2d[keep])
    Ec = Ec_two_regime(L[keep], z2[keep], Ec_t, L_trans, beta_lo, beta_hi, sig_ec)
    _, _, _, sed_avg = ys_fn(Ec, weights_L=wu * L[keep])
    return smooth_peak(sed_avg)

def eval_single_model(lL0, sigL, Ec_fn, ys_fn):
    L0 = 10.0**lL0
    L  = L0 * np.exp(sigL * z1)
    L_mean = L0 * np.exp(0.5 * sigL**2)
    N_msp  = L_GCE_BOL / L_mean
    N_3pc  = N_det_3pc(L0, sigL, L50_3PC)
    unres  = L <= L_MASK_3FGL
    if np.sum(w2d[unres]) < 0.5:
        return None
    wu = w2d[unres] / np.sum(w2d[unres])
    Lu = L[unres]
    Ec = Ec_fn(Lu, z2[unres])
    n2, n10, nb, sed_avg = ys_fn(Ec, weights_L=wu * Lu)
    E_pk = smooth_peak(sed_avg)
    F2   = Lu * mean_inv_4pis2 * n2
    F10  = Lu * mean_inv_4pis2 * n10
    Fb   = (Lu[:, None] * mean_inv_4pis2) * nb
    mean_F2  = np.sum(wu * F2)
    mean_F10 = np.sum(wu * F10)
    F_gce_mod = N_msp * np.sum(w2d[unres]) * mean_F2
    F_eff_2  = dist_enh * np.sum(wu * F2**2) / mean_F2
    F_eff_10 = dist_enh * np.sum(wu * F10**2) / mean_F10
    Q_obs    = np.sum(wu[:, None] * Fb, axis=0) / mean_F2
    Phi_mat  = dist_enh * np.einsum('i,ia,ib->ab', wu, Fb, Fb) / mean_F2
    mu_rel   = 0.10 * Q_obs + 0.90 * g_bg_2
    W_hom    = np.outer(Q_obs / mu_rel, Q_obs / mu_rel) * K256_2
    eta_256  = float(np.sum(W_hom * Phi_mat) / (np.sum(W_hom * np.outer(Q_obs, Q_obs)) * F_eff_2))
    f_sub1g  = float(np.sum(wu[F2 <= F_1GAMMA] * F2[F2 <= F_1GAMMA]) / mean_F2)
    r14_2    = float((Phi_mat[8, 8] / Q_obs[8]**2) / (Phi_mat[0, 0] / Q_obs[0]**2))
    return dict(lL0=lL0, sigL=sigL, N_msp=N_msp, N_3pc=N_3pc, E_pk=E_pk,
                F_eff_2=F_eff_2, eta_256=eta_256, eff_obs=eta_256*F_eff_2,
                F_eff_10=F_eff_10, f_sub1g=f_sub1g, r14_2=r14_2,
                Q_obs=Q_obs, Phi_mat=Phi_mat, F_gce_mod=F_gce_mod)

def roi_snr(rec, Kmat=K256_2, use_self_flux=True):
    F_tot = rec['F_gce_mod'] if use_self_flux else F_gce_3kpc
    pg_m  = (F_tot * J_norm_roi)[:, None]
    Q_obs = rec['Q_obs']
    Phi   = rec['Phi_mat']
    mu_t  = (pg_m * Q_obs[None, :] + pb_10 * g_bg_2[None, :]) * E_EXP
    inv_m = 1.0 / mu_t
    wt_p  = dw_roi * ((pg_m[:, 0] * E_EXP**2)**2)
    W_roi = ((inv_m * wt_p[:, None]).T @ inv_m) * Kmat
    A_hom = np.outer(Q_obs, Q_obs)
    snr_dm   = np.sqrt(float(np.sum(W_roi * (Phi**2))))
    alpha    = float(np.sum(W_roi * Phi * A_hom) / np.sum(W_roi * (A_hom**2)))
    Phi_perp = Phi - alpha * A_hom
    dchi2_fp = float(np.sum(W_roi * (Phi_perp**2)))
    return snr_dm, np.sqrt(max(dchi2_fp, 0.0)), dchi2_fp, alpha / rec['F_eff_2']

# 5B. Explicit diagnostic of the retracted previous benchmark (log10 L0=32.3, sigL=1.3)
ys_145 = get_plec_tables(1.45)
Ec_t_fid = optimize.brentq(lambda x: sed_peak_2reg(L0_DISK_HH24, SIGL_DISK_HH24, x, 1.0e33, BETA_LO, BETA_HI, SIG_LN_EC, ys_145) - 2.0, 0.2, 20.0)
old_bench = eval_single_model(32.3, 1.30, lambda Lu, z2u: Ec_two_regime(Lu, z2u, Ec_t_fid, 1.0e33, BETA_LO, BETA_HI, SIG_LN_EC), ys_145)
snr_old_bpl, snr_fp_old_bpl, _, _ = roi_snr(old_bench, K256_2, use_self_flux=False)
snr_old_self, snr_fp_old_self, _, _ = roi_snr(old_bench, K256_2, use_self_flux=True)
print(f"\nRetracted previous benchmark (log10 L0=32.3, sigL=1.3, Ltr=1e33, Ed=2.0, G=1.45):")
print(f"  F_eff(2-20) = {old_bench['F_eff_2']:.2e} ({old_bench['F_eff_2']/F_1GAMMA:.2f} F_1g), eta*F_eff = {old_bench['eff_obs']:.2e}")
print(f"  f_flux(<1 ph) = {old_bench['f_sub1g']*100:.1f}%, SNR_256(BPL-norm) = {snr_old_bpl:.2f}s, SNR_256(self-cons) = {snr_old_self:.2f}s")
print(f"  => EXCLUDED under both List+ (< 1 photon) and our own nside=256 90% sensitivity!")
assert old_bench['eff_obs'] > 2.5 * F_1GAMMA
assert snr_old_self > 4.0

# 5C. Full 1,775-point fine-grid scan (log10 L0 in [30.0, 33.5] step 0.05, sigL in [0.1, 2.5] step 0.1)
log10_L0_fine = np.linspace(30.0, 33.5, 71)
sig_L_fine    = np.linspace(0.1, 2.5, 25)
N_FINE = len(log10_L0_fine) * len(sig_L_fine)  # 1775

def run_fine_scan(Ec_fn, ys_fn, label, N_min=35000.0):
    base = []
    for sigL in sig_L_fine:
        for lL0 in log10_L0_fine:
            L0 = 10.0**lL0
            L_mean = L0 * np.exp(0.5 * sigL**2)
            if (L_GCE_BOL / L_mean) < N_min or N_det_3pc(L0, sigL, L50_3PC) > 7.8:
                continue
            rec = eval_single_model(lL0, sigL, Ec_fn, ys_fn)
            if rec is None or not (1.5 <= rec['E_pk'] <= 2.8):
                continue
            snr_s, _, _, eta_r = roi_snr(rec, K256_2, use_self_flux=True)
            rec['snr_self'] = snr_s
            rec['eta_roi']  = eta_r
            base.append(rec)
    s_f90  = [r for r in base if r['eff_obs'] <= F90_256_FID]
    s_snr  = [r for r in base if r['snr_self'] <= Z_90]
    s_1g   = [r for r in base if r['eff_obs'] <= F_1GAMMA]
    s_2g   = [r for r in base if r['eff_obs'] <= 2.0 * F_1GAMMA]
    s_1g_h = [r for r in s_1g if 1.0e-12 <= r['F_eff_10'] <= 1.0e-11]
    print(f"\n  [{label}] Base(3PC+N+Epk)={len(base):4d}/{N_FINE} | <=F90_256:{len(s_f90):4d} | SNR<=1.28s:{len(s_snr):4d} | <=1*F1g:{len(s_1g):4d} (w/ F10>=1e-12:{len(s_1g_h):3d}) | <=2*F1g:{len(s_2g):4d}")
    if base:
        min_eff = min(r['eff_obs'] for r in base)
        min_snr = min(r['snr_self'] for r in base)
        eta_min = min(r['eta_256'] for r in base)
        eta_max = max(r['eta_256'] for r in base)
        print(f"    All base: min(eta*Feff)={min_eff:.2e} ({min_eff/F_1GAMMA:.2f} F1g), min SNR_self={min_snr:.2f}s, eta_256=[{eta_min:.4f}, {eta_max:.4f}]")
        assert eta_min >= 1.0 - 1e-12, f"Expected eta_256 >= 1 for GCE-peak-consistent models, got {eta_min}"
    if s_1g:
        print(f"    Surviving <=1*F1g: logL0=[{min(r['lL0'] for r in s_1g):.2f},{max(r['lL0'] for r in s_1g):.2f}], "
              f"sigL=[{min(r['sigL'] for r in s_1g):.2f},{max(r['sigL'] for r in s_1g):.2f}], "
              f"N=[{min(r['N_msp'] for r in s_1g):,.0f},{max(r['N_msp'] for r in s_1g):,.0f}], "
              f"Epk=[{min(r['E_pk'] for r in s_1g):.2f},{max(r['E_pk'] for r in s_1g):.2f}], "
              f"SNR=[{min(r['snr_self'] for r in s_1g):.2f},{max(r['snr_self'] for r in s_1g):.2f}]s, "
              f"f(<1ph)=[{min(r['f_sub1g'] for r in s_1g)*100:.1f}%,{max(r['f_sub1g'] for r in s_1g)*100:.1f}%], "
              f"max F10={max(r['F_eff_10'] for r in s_1g):.2e}, r14/2=[{min(r['r14_2'] for r in s_1g):.2f},{max(r['r14_2'] for r in s_1g):.2f}]x")
    if N_min < 35000.0 and s_2g:
        print(f"    Model A <=2*F1g:   logL0=[{min(r['lL0'] for r in s_2g):.2f},{max(r['lL0'] for r in s_2g):.2f}], "
              f"sigL=[{min(r['sigL'] for r in s_2g):.2f},{max(r['sigL'] for r in s_2g):.2f}], "
              f"N=[{min(r['N_msp'] for r in s_2g):,.0f},{max(r['N_msp'] for r in s_2g):,.0f}], "
              f"Epk=[{min(r['E_pk'] for r in s_2g):.2f},{max(r['E_pk'] for r in s_2g):.2f}], "
              f"SNR=[{min(r['snr_self'] for r in s_2g):.2f},{max(r['snr_self'] for r in s_2g):.2f}]s, "
              f"max F10={max(r['F_eff_10'] for r in s_2g):.2e}")
    return dict(base=base, s_f90=s_f90, s_snr=s_snr, s_1g=s_1g, s_2g=s_2g, s_1g_h=s_1g_h)

print(f"\nPrimary 1,775-point fine-grid scan (NO Manconi requirement; optional >10 GeV count also shown):")

# Reference non-FP baselines (Gamma=1.45, Ec=3.5 GeV)
res_comm   = run_fine_scan(lambda Lu, z2u: np.full_like(Lu, 3.5), ys_145, "Common Spectrum (G=1.45, Ec=3.5 GeV)")
res_uncorr = run_fine_scan(lambda Lu, z2u: 3.5 * np.exp(SIG_LN_EC * z2u), ys_145, "Uncorrelated 0.35 dex scatter (G=1.45, Ec=3.5)")
assert len(res_comm['s_1g_h']) == 0
assert len(res_uncorr['s_1g_h']) == 0

# Disk-anchored two-regime Fundamental-Plane scans (Model O: N >= 35,000)
fp_configs = [
    (1.45, 1e33, 1.8, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=1e33, Ed=1.8, Model O)"),
    (1.45, 1e33, 2.0, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=1e33, Ed=2.0, Model O)"),
    (1.45, 1e33, 2.2, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=1e33, Ed=2.2, Model O)"),
    (1.45, 2e33, 1.8, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=2e33, Ed=1.8, Model O)"),
    (1.45, 2e33, 2.0, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=2e33, Ed=2.0, Model O)"),
    (1.45, 3e33, 2.0, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.45, Ltr=3e33, Ed=2.0, Model O)"),
    (1.45, 1e33, 2.0, BETA_PDL, 1.0, 35000.0, "Disk FP PDL 7/11 (G=1.45, Ltr=1e33, Ed=2.0)"),
    (1.20, 1e33, 2.0, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.20, Ltr=1e33, Ed=2.0, Model O)"),
    (1.00, 1e33, 2.0, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.00, Ltr=1e33, Ed=2.0, Model O)"),
    (1.00, 1e33, 2.2, BETA_LO,  1.0, 35000.0, "Disk FP (G=1.00, Ltr=1e33, Ed=2.2, Model O)"),
    # Escape hatches: Model A diffuse systematic & shifted bulge FP
    (1.45, 1e33, 2.0, BETA_LO,  1.0, 10000.0, "Escape A: Model A (G=1.45, Ltr=1e33, N>=10k)"),
    (1.45, 2e33, 2.0, BETA_LO,  1.0, 10000.0, "Escape A: Model A (G=1.45, Ltr=2e33, N>=10k)"),
    (1.45, 2e33, 2.0, BETA_LO,  1.5, 35000.0, "Escape B: Shifted FP x1.5 (G=1.45, Ltr=2e33)"),
    (1.45, 2e33, 2.0, BETA_LO,  2.0, 35000.0, "Escape B: Shifted FP x2.0 (G=1.45, Ltr=2e33)"),
]

scan_out = {}
for g, ltr, ed, blo, boost, nmin, lbl in fp_configs:
    ys_fn = get_plec_tables(g)
    Ec_t  = optimize.brentq(lambda x: sed_peak_2reg(L0_DISK_HH24, SIGL_DISK_HH24, x, ltr, blo, BETA_HI, SIG_LN_EC, ys_fn) - ed, 0.2, 20.0)
    ep_5x = sed_peak_2reg(L0_DISK_HH24 / 5.0, SIGL_DISK_HH24, Ec_t, ltr, blo, BETA_HI, SIG_LN_EC, ys_fn)
    Ec_t_eff = Ec_t * boost
    out = run_fine_scan(lambda Lu, z2u, _ect=Ec_t_eff, _lt=ltr, _bl=blo: Ec_two_regime(Lu, z2u, _ect, _lt, _bl, BETA_HI, SIG_LN_EC),
                        ys_fn, f"{lbl} | Ec_t={Ec_t:.2f}, Epk(5x)={ep_5x:.2f}", N_min=nmin)
    scan_out[lbl] = (Ec_t, ep_5x, out)

# Key Theorem 4A assertions (zero internal contradiction with nside=256 sensitivity!)
assert len(scan_out["Disk FP (G=1.45, Ltr=1e33, Ed=1.8, Model O)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP (G=1.45, Ltr=2e33, Ed=1.8, Model O)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP (G=1.45, Ltr=2e33, Ed=2.0, Model O)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP (G=1.45, Ltr=3e33, Ed=2.0, Model O)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP PDL 7/11 (G=1.45, Ltr=1e33, Ed=2.0)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP (G=1.20, Ltr=1e33, Ed=2.0, Model O)"][2]['s_1g']) == 0
assert len(scan_out["Disk FP (G=1.00, Ltr=1e33, Ed=2.0, Model O)"][2]['s_1g']) == 0
# Zero disk-anchored FP models reach F_eff(>10) >= 1e-12 while obeying <= 1*F_1gamma!
for g, ltr, ed, blo, boost, nmin, lbl in fp_configs:
    if boost == 1.0 and nmin == 35000.0:
        assert len(scan_out[lbl][2]['s_1g_h']) == 0
# Surviving Model O edge-case corner (G=1.45, Ltr=1e33, Ed=2.0) is genuinely consistent with smooth emission!
surv_fid = scan_out["Disk FP (G=1.45, Ltr=1e33, Ed=2.0, Model O)"][2]['s_1g']
assert len(surv_fid) == 4
assert max(r['snr_self'] for r in surv_fid) < 1.5
assert max(r['sigL'] for r in surv_fid) <= 0.75

# Dim/soft pure-FP negative-bias check (Theorem 3 sign-flip verification)
L0_soft, sigL_soft = 1.0e31, 1.5
rec_soft = eval_single_model(np.log10(L0_soft), sigL_soft,
                             lambda Lu, z2u: 3.5 * (Lu / 3.0e33)**BETA_LO, ys_145)
print(f"\nTheorem 3 negative-bias sign-flip check (dim soft pure FP, logL0=31.0, sigL=1.5): eta_256 = {rec_soft['eta_256']:.4f} (< 1)")
assert rec_soft['eta_256'] < 0.85

# Direct Fisher SNR for surviving sub-1-photon edge-case benchmark (log10 L0=32.70, sigL=0.50)
new_bench = eval_single_model(32.70, 0.50, lambda Lu, z2u: Ec_two_regime(Lu, z2u, Ec_t_fid, 1.0e33, BETA_LO, BETA_HI, SIG_LN_EC), ys_145)
print(f"\nSurviving sub-1-photon edge-case benchmark (log10 L0=32.70, sigL=0.50, Ltr=1e33, Ed=2.0, G=1.45):")
print(f"  N_msp={new_bench['N_msp']:,.0f}, N_3PC={new_bench['N_3pc']:.2e}, E_pk={new_bench['E_pk']:.2f} GeV, "
      f"F_eff(2-20)={new_bench['F_eff_2']:.2e} ({new_bench['F_eff_2']/F_1GAMMA:.2f} F_1g), "
      f"f(<1 ph)={new_bench['f_sub1g']*100:.1f}%, F_eff(>10)={new_bench['F_eff_10']:.2e}")
for mname, Kmat in [("HEALPix nside=256 (812 wk, 2-20 GeV)", K256_2),
                    ("Continuous PSF3  (812 wk, 2-20 GeV)", Kc_2)]:
    s_dm, s_fp, dc2_fp, eta_r = roi_snr(new_bench, Kmat, use_self_flux=True)
    print(f"  [{mname}] SNR(FP vs DM)={s_dm:.2f}s | SNR(FP vs common-spec PS)={s_fp:.2f}s (dchi2={dc2_fp:.4f}) | eta_ROI={eta_r:.4f}")
assert roi_snr(new_bench, K256_2, use_self_flux=True)[0] < Z_90

# ==============================================================================
# SECTION 6: THEOREM 4B — FULL (Gamma, E_cut, b) COMMON-SPECTRUM >10 GeV MAP (REQ. 3)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 6: THEOREM 4B — FULL (Gamma, E_cut, b) >10 GeV SPECTRAL MAP (REQ. 3)")
print("=" * 80)

def r_gt10_plec(Gamma, Ec, b=1.0):
    n2, _  = integrate.quad(lambda E: (E**(-Gamma))*np.exp(-np.minimum((E/Ec)**b, 500.0)), 2.0, 20.0)
    n10, _ = integrate.quad(lambda E: (E**(-Gamma))*np.exp(-np.minimum((E/Ec)**b, 500.0)), 10.0, 300.0)
    return n10 / n2

# 6A. Exact verification of reviewer's counterexample: Gamma = 1.0, E_cut = 3.5 GeV (b = 1)
r_10_35  = r_gt10_plec(1.0, 3.5, 1.0)
r_145_35 = r_gt10_plec(1.45, 3.5, 1.0)
F10_10_35_4g  = r_10_35 * 4.0 * F_1GAMMA
F10_10_35_1g  = r_10_35 * 1.0 * F_1GAMMA
F10_10_35_256 = r_10_35 * F90_256_FID
gamma_crit_4g_35 = optimize.brentq(lambda g: r_gt10_plec(g, 3.5, 1.0) * 4.0 * F_1GAMMA - 1.0e-12, 0.2, 1.8)

print("Exact check of Gamma=1.0 vs Gamma=1.45 at E_cut=3.5 GeV (b=1):")
print(f"  Gamma=1.45, Ec=3.5 (E_pk=1.93 GeV): r(>10/2-20)={r_145_35:.5f} | 4*F1g->{r_145_35*4*F_1GAMMA:.3e} | 1*F1g->{r_145_35*F_1GAMMA:.3e} | F90(256)->{r_145_35*F90_256_FID:.3e}")
print(f"  Gamma=1.00, Ec=3.5 (E_pk=3.50 GeV): r(>10/2-20)={r_10_35:.5f} | 4*F1g->{F10_10_35_4g:.3e} | 1*F1g->{F10_10_35_1g:.3e} | F90(256)->{F10_10_35_256:.3e}")
print(f"  Under retracted 4*F_1g at Ec=3.5 GeV: crosses 1.0e-12 for Gamma <= {gamma_crit_4g_35:.3f}")
assert abs(F10_10_35_4g - 1.146e-12) < 0.01e-12
assert F10_10_35_4g > 1.0e-12
assert F10_10_35_1g < 3.0e-13

# 6B. Full (Gamma, E_cut) table for b=1 under 1*F_1gamma (List+ energy-dependent) and 4*F_1gamma
Gammas = [0.5, 0.67, 0.8, 1.0, 1.2, 1.45, 1.6, 1.8]
Ecuts  = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0]
print("\nPure-exponential (b=1) max F_eff(>10 GeV) under F_eff(2-20) <= 1*F_1gamma = 8.80e-12 [units of 1e-12]:")
hdr = "Gamma \\ Ec | " + " | ".join(f"{ec:5.1f} GeV" for ec in Ecuts)
print(hdr)
print("-" * len(hdr))
for g in Gammas:
    vals = []
    for ec in Ecuts:
        val = r_gt10_plec(g, ec, 1.0) * F_1GAMMA / 1e-12
        epk = (2.0 - g) * ec
        star = "*" if (1.5 <= epk <= 2.8) else " "
        vals.append(f"{val:8.3f}{star}")
    print(f"  {g:5.2f}    | " + " | ".join(vals))
print("  (* marks GCE-consistent SED peak E_peak = (2 - Gamma)*E_cut in [1.5, 2.8] GeV)")

# 6C. Exact critical cutoff E_cut_crit(Gamma) where F_eff_common(>10) = 1.0e-12 (b=1)
print("\nExact b=1 boundary E_cut_crit(Gamma) where r(>10)*F_max = 1.0e-12 (and implied E_peak):")
for lbl, fmax in [("F90(256) = 6.49e-12", F90_256_FID),
                  ("1*F_1g   = 8.80e-12", F_1GAMMA),
                  ("2*F_1g   = 1.76e-11", 2.0 * F_1GAMMA),
                  ("4*F_1g   = 3.52e-11", 4.0 * F_1GAMMA)]:
    parts = []
    for g in [0.67, 1.0, 1.2, 1.45, 1.6, 1.8]:
        ec_c = optimize.brentq(lambda ec: r_gt10_plec(g, ec, 1.0) * fmax - 1.0e-12, 0.5, 60.0)
        ep_c = (2.0 - g) * ec_c
        parts.append(f"G={g:.2f}: Ec={ec_c:.2f}(Epk={ep_c:.2f})")
        if fmax <= F_1GAMMA:
            assert ep_c > 3.5, f"Expected E_peak > 3.5 GeV at {lbl}, G={g}, got {ep_c}"
    print(f"  {lbl}: " + " | ".join(parts))

# 6D. Check upper GCE SED-peak edge (E_peak = 2.8 GeV) across Gamma and sub-exponential b in {1.0, 0.7, 2/3}
print("\nMax F_eff_common(>10 GeV) at upper GCE peak E_peak = 2.8 GeV across Gamma and b in {1.0, 0.7, 2/3}:")
for b_val in [1.0, 0.7, 2.0 / 3.0]:
    max_g16_1g = 0.0
    max_g18_1g = 0.0
    row_items = []
    for g in [0.5, 0.67, 1.0, 1.2, 1.45, 1.6, 1.8]:
        Ec_28 = 2.8 * (b_val / (2.0 - g))**(1.0 / b_val)
        r28 = r_gt10_plec(g, Ec_28, b_val)
        f1g = r28 * F_1GAMMA
        f256 = r28 * F90_256_FID
        if g <= 1.6:
            max_g16_1g = max(max_g16_1g, f1g)
        max_g18_1g = max(max_g18_1g, f1g)
        row_items.append(f"G={g:.2f}:{f1g/1e-12:.2f}(256:{f256/1e-12:.2f})")
    print(f"  b={b_val:.3f} [1e-12]: " + " | ".join(row_items))
    assert max_g16_1g < 1.0e-12
    if b_val == 1.0:
        assert max_g18_1g < 1.0e-12

elapsed = time.perf_counter() - t0
print("\n" + "=" * 80)
print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 80)
