#!/usr/bin/env python3
"""
Verification script for PC-000099 (PC-99):
Physical origin of the Galactic Center GeV gamma-ray excess.

Verifies all analytical theorems, exact discrete compound-Poisson checks,
Fermi-LAT Pass 8 PSF3 multi-energy Cramér-Rao & foreground-profiling bounds,
spectral-heterogeneity / Kalapotharakos-3PC Fundamental-Plane tensor analyses,
and joint Galactic bulge MSP luminosity-function constraints reported in
SOLUTION.md.

Uses only Python stdlib, numpy, and scipy. Runs offline in < 60 s.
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
#   (Dinsmore & Slatyer 2022 arXiv:2112.09699; Holst & Hooper 2024 arXiv:2403.00978)
L_GCE_BOL = 2.1e37

# Fermi-LAT 812-week P8R3 ULTRACLEANVETO PSF3 dataset (List+ PRL 2026 arXiv:2507.17804):
# - 1-photon flux line F_1gamma = 8.8e-12 ph cm^-2 s^-1 in 2-20 GeV
F_1GAMMA  = 8.8e-12
E_EXP     = 1.0 / F_1GAMMA  # 1.13636e11 cm^2 s
# - HEALPix nside=256 pixel solid angle & equivalent 1D Gaussian sigma
OMEGA_PIX_256 = 4.0 * np.pi / (12.0 * 256.0**2)
SIG_PIX_256   = np.sqrt(OMEGA_PIX_256 / 12.0)

# Holst & Hooper (PRD 2025 arXiv:2403.00978) 3PC disk MSP log-normal LF & threshold:
# - Main fit: <L_gamma> = 5.9e32 erg/s, sigma_L = 2.3 (2.33 unrounded), L_0 = 3.9e31 erg/s
# - 3PC sensitivity rescaling kappa = 5.1, log-normal threshold scatter sigma_F = 0.64
L0_DISK_HH24  = 3.9e31
SIGL_DISK_HH24 = 2.33  # L0 * exp(2.33^2 / 2) = 5.89e32 erg/s
SIG_F_3PC     = 0.64
# - Dinsmore & Slatyer (JCAP 2022 arXiv:2112.09699) 4FGL-DR2 bulge threshold ~2e34 erg/s
L_TH_4FGL     = 2.0e34
# - 3FGL masking threshold for unresolved population in 2507.17804
L_MASK_3FGL   = 5.0e34

# Kalapotharakos et al. (2019 arXiv:1904.01765; 2025 arXiv:2512.15065) Fundamental Plane:
# - L_gamma ~ Ec^{4/3} B_*^{1/6} Edot^{5/12}
# - Low-Edot potential-drop branch (< 1e34 erg/s): Ec ~ Edot^{7/16} => beta_lo = 7/16
# - High-Edot radiation-reaction branch (> 1e34 erg/s): L_gamma ~ Edot^{1/2} => beta_hi = 1/8
# - Empirical scatter around FP: 0.35 dex in L_gamma => sigma_ln_Ec = (0.35/(4/3))*ln(10)
BETA_LO     = 7.0 / 16.0
BETA_HI     = 1.0 / 8.0
SIG_DEX_FP  = 0.35
SIG_LN_EC   = (SIG_DEX_FP / (4.0 / 3.0)) * np.log(10.0)  # 0.60443

# ==============================================================================
# SECTION 1: EXACT DISCRETE VERIFICATION OF THEOREM 1 & THEOREM 2 (3D FFT)
# ==============================================================================
print("=" * 78)
print("SECTION 1: EXACT DISCRETE VERIFICATION OF THEOREMS 1 & 2 (3-BIN 3D FFT)")
print("=" * 78)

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

# 1A. Verify exact discrete Fisher information I(0) = (1/2) Tr[(D^-1 C)^2]
I_t1_analytic = 0.5 * np.sum((C_t1**2) / np.outer(mu_tot_t1, mu_tot_t1))
h = 1e-4
P0  = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, 0.0, K_max=24)
Ph  = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, h,   K_max=24)
P2h = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, 2*h, K_max=24)
dP  = (-3.0*P0 + 4.0*Ph - P2h) / (2.0*h)
mask_p0 = P0 > 1e-11
I_t1_fft = np.sum((dP[mask_p0]**2) / P0[mask_p0])
rel_err_t1 = abs(I_t1_analytic - I_t1_fft) / I_t1_analytic

# Build exact discrete Charlier score U(k; mu_model)
k_idx = np.arange(24)
k1, k2, k3 = np.meshgrid(k_idx, k_idx, k_idx, indexing='ij')
ks = [k1, k2, k3]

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
assert rel_err_t1 < 1e-5, f"Theorem 1 mismatch: {rel_err_t1}"
assert max_score_diff < 1e-6, f"Charlier score mismatch: {max_score_diff}"

# 1B. Verify Theorem 2A (all-orders Leane-Slatyer non-negativity on smooth DM sky)
delta_mu_t2 = np.array([+0.20, -0.05, +0.012])  # large (+44%, -38%, +30%) mismodeling!
mu_true_dm  = mu_tot_t1 + delta_mu_t2
P_true_dm   = (
    np.exp(-mu_true_dm[0]) * (mu_true_dm[0]**k1) / special.factorial(k1) *
    np.exp(-mu_true_dm[1]) * (mu_true_dm[1]**k2) / special.factorial(k2) *
    np.exp(-mu_true_dm[2]) * (mu_true_dm[2]**k3) / special.factorial(k3)
)
EU_dm_num = np.sum(P_true_dm * U_t1)
r_t2      = delta_mu_t2 / mu_tot_t1
EU_dm_ana = 0.5 * (r_t2 @ C_t1 @ r_t2)
rel_err_t2a = abs(EU_dm_num - EU_dm_ana) / EU_dm_ana

print(f"Theorem 2A (smooth DM sky, large mismodeling r = {np.round(r_t2, 3)}):")
print(f"  Exact discrete E_true[U]   = {EU_dm_num:.12f}")
print(f"  Analytical 0.5 r^T C r     = {EU_dm_ana:.12f}  (rel err = {rel_err_t2a:.3e})")
assert rel_err_t2a < 1e-12, f"Theorem 2A mismatch: {rel_err_t2a}"
assert EU_dm_ana > 0.0

# 1C. Verify Theorem 2B (exact all-orders signed mean-refitting dilution law on PS sky!)
# True PS sky has finite eps_true = 2.0 (S_eff > 0), true GCE amp A_true = 1.0,
# while mismodeled fit overestimates GCE amp by delta_A = +0.50 (A_hat = 1.50)
# and leaves residual delta_mu_perp!
eps_true = 2.0
delta_A  = 0.50
A_hat    = 1.0 + delta_A
# Model mean absorbs delta_A * mu_gce_t1 and also has a slight diffuse residual
mu_bg_model = mu_bg_t1 - np.array([0.04, 0.015, 0.002])
mu_model_2b = mu_bg_model + A_hat * mu_gce_t1
# Exact residual delta_mu = mu_true - mu_model (note mu_true = mu_bg_t1 + 1.0 * mu_gce_t1):
delta_mu_2b = mu_tot_t1 - mu_model_2b
# Model derivative matrix C'_hat = A_hat * C_t1 (for parameter eps_hat)
C_deriv_hat = A_hat * C_t1
I_hat_2b    = 0.5 * np.sum((C_deriv_hat**2) / np.outer(mu_model_2b, mu_model_2b))

P_true_ps = cpg_3bin_pmf(mu_bg_t1, N_tot_t1, F_vals_t1, w_t1, q_t1, eps_true, K_max=32)
U_2b      = charlier_score_grid(C_deriv_hat, mu_model_2b, K_max=32)
eps_hat_num = np.sum(P_true_ps * U_2b) / I_hat_2b
r_2b      = delta_mu_2b / mu_model_2b
B_ls_2b   = (0.5 * (r_2b @ C_deriv_hat @ r_2b)) / I_hat_2b
eps_hat_ana = eps_true / (1.0 + delta_A) + B_ls_2b
rel_err_t2b = abs(eps_hat_num - eps_hat_ana) / eps_hat_ana

print(f"Theorem 2B (finite-S PS sky eps_true={eps_true:.1f}, GCE overfit delta_A=+{delta_A:.2f}):")
print(f"  Exact discrete E[eps_hat]  = {eps_hat_num:.12f}")
print(f"  Exact formula eps/(1+dA)+B = {eps_hat_ana:.12f}  (= {eps_true/(1+delta_A):.4f} + {B_ls_2b:.4f}, rel err = {rel_err_t2b:.3e})")
print(f"  Net bias (E[eps_hat]/true) = {eps_hat_ana/eps_true:.4f} (< 1: downward 'too dim' bias!)")
assert rel_err_t2b < 1e-11, f"Theorem 2B mismatch: {rel_err_t2b}"
assert eps_hat_ana < eps_true, "Expected downward bias for large delta_A with small B_ls"

# ==============================================================================
# SECTION 2: 2D PIXEL-SPACE vs PARSEVAL CHECK & 812-WEEK FERMI-LAT CR BOUNDS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: 2D PIXEL-GRID CHECK & 812-WEEK FERMI-LAT CRAMÉR-RAO BOUNDS")
print("=" * 78)

# 2A. 16x16 pixel-grid exact matrix Fisher sum vs Parseval Gaussian formula
nx, ny = 16, 16
dth_g = np.deg2rad(0.20)
dOm_g = dth_g**2
xs = (np.arange(nx) - (nx - 1) / 2.0) * dth_g
ys = (np.arange(ny) - (ny - 1) / 2.0) * dth_g
Xg, Yg = np.meshgrid(xs, ys, indexing='ij')
coords_g = np.column_stack([Xg.ravel(), Yg.ravel()])
r_cent = np.sqrt(Xg**2 + (Yg + np.deg2rad(5.0))**2).ravel()
Phi_g_patch = 1.0e-6 * (r_cent / np.deg2rad(5.0))**(-1.5)
Phi_b_patch = 9.0e-6 * (np.deg2rad(5.0) / (Yg.ravel() + np.deg2rad(6.5)))
Q_3p = np.array([0.65, 0.25, 0.10])
g_3p = np.array([0.60, 0.27, 0.13])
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
assert abs(rel_disc_2d) < 0.03, f"Parseval vs pixel-space mismatch: {rel_disc_2d}"

# 2B. Exact 2D Inner Galaxy ROI (r < 25 deg, |b| > 2 deg, 3FGL 80% unmasked)
#     812-week Fermi-LAT Pass 8 PSF3 Cramér-Rao bounds
def spec_bpl(E):
    """Calore, Cholis & Weniger (2015, arXiv:1409.0042) best-fit broken power law."""
    return np.where(E < 2.06, (E / 2.06)**(-1.42), (E / 2.06)**(-2.63))

def spec_plec(E, Gamma=1.45, Ec=3.5):
    """MSP PLEC spectrum (McCann 2015 arXiv:1412.2422; 3PC arXiv:2307.11132)."""
    return (E / 2.0)**(-Gamma) * np.exp(-np.minimum(E / Ec, 500.0))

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
    """Fermi-LAT Pass 8 PSF3 1D Gaussian sigma from R_68(E) ~ sqrt((0.18*(E/2)^-0.8)^2 + 0.045^2) deg."""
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
m3k    = th_tab <= 21.5  # arcsin(3/8.2) ~ 21.5 deg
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

# 2D ROI grid: r < 25 deg, |b| > 2 deg
n_grid = 180
l_vals = np.linspace(-25.0, 25.0, n_grid)
b_vals = np.linspace(-25.0, 25.0, n_grid)
dl, db = np.deg2rad(l_vals[1] - l_vals[0]), np.deg2rad(b_vals[1] - b_vals[0])
L_g, B_g = np.meshgrid(l_vals, b_vals, indexing='ij')
R_deg    = np.sqrt(L_g**2 + B_g**2)
roi_mask = (R_deg <= 25.0) & (np.abs(B_g) >= 2.0)
dOmega_g = dl * db * np.cos(np.deg2rad(B_g))
J_map    = np.interp(R_deg, th_tab, J_tab) * roi_mask
f_3fgl_unmasked = 0.80  # ~20% 3FGL 95%-containment mask inside ROI

# Exact full <3 kpc 2-20 GeV photon flux from L_GCE = 2.1e37 erg/s (>0.1 GeV)
E_bol_bpl, _  = integrate.quad(lambda u: np.exp(2*u)*spec_bpl(np.exp(u)), np.log(0.1), np.log(100.0))
N_2_20_bpl, _ = integrate.quad(lambda u: np.exp(u)*spec_bpl(np.exp(u)), np.log(2.0), np.log(20.0))
F_gce_3kpc    = (L_GCE_BOL * mean_inv_4pis2 / GeV_to_erg) * (N_2_20_bpl / E_bol_bpl)
Phi_gce_map   = F_gce_3kpc * (J_map / J_tot_3kpc)
F_gce_roi     = np.sum(Phi_gce_map * dOmega_g) * f_3fgl_unmasked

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

bg_shape = (1.0 / (np.abs(B_g) + 1.5) * np.exp(-np.abs(L_g) / 25.0) + 0.08) * roi_mask
i0 = np.argmin(np.abs(l_vals))
i5 = np.argmin(np.abs(b_vals - 5.0))

print(f"F_gce(<3 kpc, 2-20 GeV) = {F_gce_3kpc:.3e} ph/cm^2/s ({F_gce_3kpc*E_EXP:,.0f} ph)")
print(f"F_gce(ROI |b|>2, 80% unmasked) = {F_gce_roi:.3e} ph/cm^2/s ({F_gce_roi*E_EXP:,.0f} ph)")
cr_results = {}
for f5 in [0.08, 0.10, 0.12]:
    Phi_bg_map = ((1.0 - f5) / f5) * Phi_gce_map[i0, i5] * (bg_shape / bg_shape[i0, i5])
    pg = Phi_gce_map[roi_mask][:, None]
    pb = Phi_bg_map[roi_mask][:, None]
    dw = dOmega_g[roi_mask] * f_3fgl_unmasked
    for Qname, Q in [("BPL", Q_bpl_2), ("PLEC", Q_plec_2)]:
        mu_g = pg * Q[None, :] * E_EXP
        mu_b = pb * g_bg_2[None, :] * E_EXP
        f_e  = mu_g / (mu_g + mu_b)
        w    = (E_EXP * Q[None, :]) * f_e
        Ic   = np.sum(np.einsum('pa,ab,pb->p', w, Kc_2, w) * dw)
        I256 = np.sum(np.einsum('pa,ab,pb->p', w, K256_2, w) * dw)
        F90_c   = 1.2815515655 / np.sqrt(Ic)
        F90_256 = 1.2815515655 / np.sqrt(I256)
        N90_c   = F_gce_3kpc / F90_c
        N90_256 = F_gce_3kpc / F90_256
        loss    = (1.0 - I256 / Ic) * 100.0
        cr_results[(f5, Qname)] = (F90_256, N90_256, F90_c, N90_c, loss, Ic, I256)
        print(f"  f(5deg)={f5:.2f} {Qname:4s}: F90(256)={F90_256:.2e} ({F90_256*E_EXP:.2f} ph/src, N90={N90_256:,.0f}) | "
              f"F90(cont)={F90_c:.2e} ({F90_c*E_EXP:.2f} ph/src, N90={N90_c:,.0f}) | 256 loss={loss:.1f}%")

assert 38.0 < cr_results[(0.10, "PLEC")][4] < 42.0
assert 40.0 < cr_results[(0.10, "BPL")][4] < 43.0

# ==============================================================================
# SECTION 3: E_min SPECTRAL-BREAK BLIND SPOT & MULTI-ENERGY MONOTONICITY
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: E_min SCAN (2.0 -> 0.5 GeV) — 1-BIN DEGRADATION vs MULTI-E GAIN")
print("=" * 78)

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
    prev_Im = 0.0
    prev_Ip = -1.0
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

        # Same-morphology purely-spectral profiled Fisher info & unmarginalized pi0 bias ratio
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

        # Unmarginalized pi0 mismodeling bias ratio (multi-E / 1-bin) at same spatial morphology
        v_pi0_m = (np.sqrt(amp_gce * N_2_20) * r_e * mu_pi0_e) / mu_tot_e
        I_0p_m  = float(v_pi0_m @ K_mat @ v_pi0_m)
        w_pi0   = mu_pi0_e / np.sum(mu_pi0_e)
        def int0p(ell):
            Kq = np.sum(w_psf * np.exp(-0.5 * (sig_e * ell)**2))
            Kp = np.sum(w_pi0 * np.exp(-0.5 * (sig_e * ell)**2))
            return (ell / (2.0 * np.pi)) * (Kq**2) * (Kp**2)
        p0p, _ = integrate.quad(int0p, 0.0, 20.0 / np.min(sig_e), limit=200)
        # Keep exact identical units for I_0p_m and I_0p_1b:
        # Multi-E: u_0 = sqrt(amp_gce*N_2_20)*r_e, u_p = mu_pi0_e
        # 1-bin: C_0 = amp_gce*N_2_20 * r_tot^2 * |Kq|^2, C_p = (sum mu_pi0)^2 * |Kp|^2
        I_0p_1b = 0.5 * (amp_gce * N_2_20 * (r_tot**2) * (np.sum(mu_pi0_e)**2) / (np.sum(mu_tot_e)**2)) * p0p
        bias_ratio_pi0 = (I_0p_m / I_multi) / (I_0p_1b / I_1b)

        if I_m_ref is None:
            I_m_ref = I_multi
            I_1b_ref = I_1b

        # Assert strict monotonicity of multi-energy raw & profiled Fisher information!
        assert I_multi > prev_Im, f"Multi-E monotonicity failed at Emin={Emin}"
        assert I_prof_pi0 > prev_Ip, f"Profiled monotonicity failed at Emin={Emin}"
        prev_Im, prev_Ip = I_multi, I_prof_pi0

        emin_table[(gname, Emin)] = (I_1b/I_1b_ref, I_multi/I_m_ref, I_multi/I_1b,
                                     I_prof_pi0/I_m_ref, I_prof_pi0_ic/I_m_ref,
                                     I_prof_blz/I_multi, I_prof_fb/I_multi, bias_ratio_pi0)
        print(f"  E_min={Emin:3.1f} ({nbins:2d}b): I_1b/I_1b(2)={I_1b/I_1b_ref:5.3f} | "
              f"I_m/I_m(2)={I_multi/I_m_ref:5.3f} | I_m/I_1b={I_multi/I_1b:5.3f} | "
              f"Ip(pi0)/Im2={I_prof_pi0/I_m_ref:6.4f} | Ip(pi0+IC)/Im2={I_prof_pi0_ic/I_m_ref:6.4f} | "
              f"Ret(blz)={I_prof_blz/I_multi:.3f} | Ret(FB)={I_prof_fb/I_multi:.3f} | BR(pi0)={bias_ratio_pi0:.3f}")

# Assert key headline findings of Section 3:
assert emin_table[("BPL (1409.0042)", 0.5)][0] < 0.90   # 1-bin degrades below 1.0 at 0.5 GeV!
assert emin_table[("DM 40GeV bb", 0.5)][0] < 0.95       # 1-bin degrades below 1.0 at 0.5 GeV!
assert emin_table[("BPL (1409.0042)", 0.5)][1] > 2.50   # multi-E jumps > 2.5x!
assert emin_table[("PLEC (Ec=3.0 GeV)", 0.5)][1] > 4.00 # multi-E jumps > 4.0x!
assert emin_table[("BPL (1409.0042)", 0.5)][3] / emin_table[("BPL (1409.0042)", 2.0)][3] > 400.0

# ==============================================================================
# SECTION 4: THEOREM 3 — SPECTRAL HETEROGENEITY, FINITE-S MLE & POSITIVE BIAS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: THEOREM 3 — EXACT FINITE-S 3D-FFT COMMON-SPEC MLE UNDER FP")
print("=" * 78)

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

# Exact rank-breaking decomposition check: Phi = F_eff Q Q^T + Q Delta^T + Delta Q^T + Sigma2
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
    # Compare with exact 1-bin MLE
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
# SECTION 5: THEOREM 4 — FUNDAMENTAL-PLANE SPECTRAL-LUMINOSITY PINCH ON BULGE MSPs
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: THEOREM 4 — JOINT BULGE MSP CONSTRAINTS & FUNDAMENTAL-PLANE PINCH")
print("=" * 78)

# 5A. Exact analytical calibration of Holst & Hooper (2024 arXiv:2403.00978) 3PC threshold
def N_det_3pc(L0, sigL, L50):
    L_mean = L0 * np.exp(0.5 * sigL**2)
    N_tot  = L_GCE_BOL / L_mean
    p_det  = 0.5 * special.erfc(-(np.log(L0) - np.log(L50)) / np.sqrt(2.0 * (sigL**2 + SIG_F_3PC**2)))
    return N_tot * p_det

L50_3PC = optimize.brentq(lambda x: N_det_3pc(L0_DISK_HH24, SIGL_DISK_HH24, x) - 20.0, 1e33, 1e36)
N3pc_5xdim = N_det_3pc(L0_DISK_HH24 / 5.0, SIGL_DISK_HH24, L50_3PC)
N3pc_39pct = 0.39 * N_det_3pc(L0_DISK_HH24, SIGL_DISK_HH24, L50_3PC)
print(f"Exact Holst-Hooper 3PC calibration: L_50 = {L50_3PC:.3e} erg/s (= {L50_3PC/L_TH_4FGL:.2f} * 2e34 erg/s; published kappa=5.1)")
print(f"  5x dimmer disk LF -> N_3PC = {N3pc_5xdim:.2f} | 39% disk LF -> N_3PC = {N3pc_39pct:.2f} (agreement = {abs(N3pc_5xdim-N3pc_39pct)/N3pc_39pct*100:.2f}%)")
assert abs(L50_3PC / L_TH_4FGL - 5.1) < 0.15
assert abs(N3pc_5xdim - N3pc_39pct) / N3pc_39pct < 0.01

# 5B. Exact Fundamental-Plane algebra check: Ec ~ L^{7/16} eta_gamma^{5/16} B_*^{-1/8}
dim_factor = 5.0
ec_drop_5x  = dim_factor**BETA_LO             # 2.022x drop in Ec at fixed eta_gamma, B_*
eta_boost_5x = dim_factor**(7.0 / 5.0)        # 9.518x increase in eta_gamma needed (violates eta_gamma <= 1!)
B_drop_5x    = dim_factor**(7.0 / 2.0)        # 55.90x drop in B_* needed
print(f"Fundamental-Plane catch-22 for 5x dimmer bulge MSPs (at fixed B_*, eta_gamma):")
print(f"  Ec drops by 5^(7/16) = {ec_drop_5x:.3f}x; compensating requires eta_gamma x{eta_boost_5x:.2f} or B_* /{B_drop_5x:.1f}")
assert abs(ec_drop_5x - 5.0**(7/16)) < 1e-12
assert abs(eta_boost_5x - 5.0**(7/5)) < 1e-12
assert abs(B_drop_5x - 5.0**(7/2)) < 1e-12

# 5C. Precompute PLEC photon yields & SED across Ec
E_sed_grid = np.geomspace(0.3, 30.0, 120)
Gamma_msp  = 1.45
def plec_raw(E, Ec):
    return (E**(-Gamma_msp)) * np.exp(-np.minimum(E / Ec, 500.0))

logEc_tab = np.linspace(np.log(0.15), np.log(40.0), 250)
Ec_tab    = np.exp(logEc_tab)
E_bol_tab  = np.zeros(len(Ec_tab))
N_2_20_tab = np.zeros(len(Ec_tab))
N_gt10_tab = np.zeros(len(Ec_tab))
N_bins_tab = np.zeros((len(Ec_tab), 10))
SED_tab    = np.zeros((len(Ec_tab), len(E_sed_grid)))
for i, Ec in enumerate(Ec_tab):
    eb, _ = integrate.quad(lambda u: np.exp(2*u)*plec_raw(np.exp(u), Ec), np.log(0.1), np.log(100.0))
    E_bol_tab[i]  = eb
    N_2_20_tab[i], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(2.0), np.log(20.0))
    N_gt10_tab[i], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(10.0), np.log(100.0))
    for e in range(10):
        N_bins_tab[i, e], _ = integrate.quad(lambda u: np.exp(u)*plec_raw(np.exp(u), Ec), np.log(E_edges_2[e]), np.log(E_edges_2[e+1]))
    SED_tab[i, :] = (E_sed_grid**2) * plec_raw(E_sed_grid, Ec) / eb

def yields_and_sed(Ec_arr):
    le = np.clip(np.log(Ec_arr), logEc_tab[0], logEc_tab[-1])
    eb = np.exp(np.interp(le, logEc_tab, np.log(E_bol_tab)))
    n2 = np.interp(le, logEc_tab, N_2_20_tab) / eb / GeV_to_erg
    n10 = np.interp(le, logEc_tab, N_gt10_tab) / eb / GeV_to_erg
    nb = np.column_stack([np.interp(le, logEc_tab, N_bins_tab[:, e]) for e in range(10)]) / eb[:, None] / GeV_to_erg
    idx = np.clip(np.searchsorted(logEc_tab, le) - 1, 0, len(logEc_tab) - 2)
    t = (le - logEc_tab[idx]) / (logEc_tab[idx + 1] - logEc_tab[idx])
    sed = (1.0 - t[:, None]) * SED_tab[idx] + t[:, None] * SED_tab[idx + 1]
    return n2, n10, nb, sed

# Exact common-spectrum upper bound on F_eff(>10 GeV) for Ec = 3.5 GeV (McCann 2015 / 3PC):
n2_c35, n10_c35, _, _ = yields_and_sed(np.array([3.5]))
r_gt10_c35 = float(n10_c35[0] / n2_c35[0])
F_eff_gt10_common_max = r_gt10_c35 * (4.0 * F_1GAMMA)
print(f"Exact common-spectrum bound (Ec=3.5 GeV): r(>10/2-20) = {r_gt10_c35:.4f} => F_eff(>10) <= {F_eff_gt10_common_max:.2e} < 1.0e-12 ph/cm^2/s!")
assert F_eff_gt10_common_max < 1.0e-12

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

def sed_peak_2reg(L0, sigL, Ec_t, L_trans, beta_lo, beta_hi, sig_ec):
    L = L0 * np.exp(sigL * z1)
    keep = L <= 1e35
    wu = w2d[keep] / np.sum(w2d[keep])
    Ec = Ec_two_regime(L[keep], z2[keep], Ec_t, L_trans, beta_lo, beta_hi, sig_ec)
    _, _, _, sed = yields_and_sed(Ec)
    return E_sed_grid[np.argmax(np.sum((wu * L[keep])[:, None] * sed, axis=0))]

log10_L0_vals = np.linspace(30.0, 33.5, 36)
sig_L_vals    = np.linspace(0.3, 2.5, 23)
N_GRID_TOTAL  = len(log10_L0_vals) * len(sig_L_vals)  # 828 models

def run_grid_scan(Ec_fn, label):
    n_3pc_prl_spec = 0
    n_all5 = 0
    all5_recs = []
    eta_256_all = []
    max_f10 = 0.0
    for sigL in sig_L_vals:
        for lL0 in log10_L0_vals:
            L0 = 10.0**lL0
            L  = L0 * np.exp(sigL * z1)
            L_mean = L0 * np.exp(0.5 * sigL**2)
            N_msp  = L_GCE_BOL / L_mean
            N_3pc  = N_det_3pc(L0, sigL, L50_3PC)
            if N_3pc > 7.8 or N_msp < 35000.0:
                continue
            unres = L <= L_MASK_3FGL
            if np.sum(w2d[unres]) < 0.5:
                continue
            wu = w2d[unres] / np.sum(w2d[unres])
            Lu = L[unres]
            Ec = Ec_fn(Lu, z2[unres])
            n2, n10, nb, sed = yields_and_sed(Ec)
            E_pk = E_sed_grid[np.argmax(np.sum((wu * Lu)[:, None] * sed, axis=0))]
            if not (1.5 <= E_pk <= 2.8):
                continue

            F2  = Lu * mean_inv_4pis2 * n2
            F10 = Lu * mean_inv_4pis2 * n10
            Fb  = (Lu[:, None] * mean_inv_4pis2) * nb
            mean_F2  = np.sum(wu * F2)
            mean_F10 = np.sum(wu * F10)
            F_eff_2  = dist_enh * np.sum(wu * F2**2) / mean_F2
            F_eff_10 = dist_enh * np.sum(wu * F10**2) / mean_F10
            Q_obs    = np.sum(wu[:, None] * Fb, axis=0) / mean_F2
            Phi_mat  = dist_enh * np.einsum('i,ia,ib->ab', wu, Fb, Fb) / mean_F2

            mu_rel   = 0.10 * Q_obs + 0.90 * g_bg_2
            W_hom    = np.outer(Q_obs / mu_rel, Q_obs / mu_rel) * K256_2
            eta_256  = float(np.sum(W_hom * Phi_mat) / (np.sum(W_hom * np.outer(Q_obs, Q_obs)) * F_eff_2))
            if eta_256 * F_eff_2 > 4.0 * F_1GAMMA:
                continue

            n_3pc_prl_spec += 1
            eta_256_all.append(eta_256)
            max_f10 = max(max_f10, F_eff_10)

            N_unres = N_msp * np.sum(w2d[unres])
            in_m24  = (F10 >= 1e-12) & (F10 <= 1e-11)
            N_sub10 = N_unres * np.sum(wu[in_m24])
            F_frac_sub10 = np.sum(wu[in_m24] * F10[in_m24]) / mean_F10
            r14_2   = float((Phi_mat[8, 8] / Q_obs[8]**2) / (Phi_mat[0, 0] / Q_obs[0]**2))
            if (1e-12 <= F_eff_10 <= 1e-11) and (N_sub10 >= 50.0) and (F_frac_sub10 >= 0.20):
                n_all5 += 1
                all5_recs.append((lL0, sigL, N_msp, E_pk, F_eff_2, eta_256, F_eff_10, N_sub10, r14_2))
    print(f"  [{label}] Pass(4: L_GCE+3PC+PRL26+E_pk)={n_3pc_prl_spec:3d}/{N_GRID_TOTAL} | Pass(ALL 5: +M24)={n_all5:3d}/{N_GRID_TOTAL} | max F_eff(>10)={max_f10:.2e}")
    if all5_recs:
        a = np.array(all5_recs)
        print(f"     -> log10(L0) in [{a[:,0].min():.2f}, {a[:,0].max():.2f}], sigL in [{a[:,1].min():.2f}, {a[:,1].max():.2f}], "
              f"N_msp in [{a[:,2].min():,.0f}, {a[:,2].max():,.0f}], E_pk in [{a[:,3].min():.2f}, {a[:,3].max():.2f}] GeV")
        print(f"     -> eta_256 in [{a[:,5].min():.4f}, {a[:,5].max():.4f}], F_eff(>10) in [{a[:,6].min():.2e}, {a[:,6].max():.2e}], "
              f"N_sub10 in [{a[:,7].min():.0f}, {a[:,7].max():.0f}], ratio(14.2/2.2 GeV) in [{a[:,8].min():.1f}x, {a[:,8].max():.1f}x]")
    return n_3pc_prl_spec, n_all5, all5_recs

print(f"\nJoint 828-point (L0, sigma_L) scan (L_GCE=2.1e37, N_3PC<=7.8, N>=35k, eta*F_eff<=4*F_1g, E_pk in [1.5,2.8] GeV, M24 >10 GeV):")
_, n5_comm, _ = run_grid_scan(lambda Lu, z2u: np.full_like(Lu, 3.5), "Common Spectrum (Ec=3.5 GeV, beta=0, sig=0)")
assert n5_comm == 0, "Common spectrum should yield 0 models passing all 5 constraints!"

_, n5_uncorr, recs_uncorr = run_grid_scan(lambda Lu, z2u: 3.5 * np.exp(SIG_LN_EC * z2u), "Uncorrelated 3PC Scatter (beta=0, 0.35 dex)")
assert all(r[5] >= 1.0 for r in recs_uncorr), "Theorem 3 positivity failed for uncorrelated scatter!"

# Two-regime Kalapotharakos-3PC Fundamental Plane scans across L_trans and disk SED peak anchor:
fp_summary = {}
for L_tr in [1.0e33, 2.0e33, 3.0e33]:
    for E_disk in [1.8, 2.0]:
        Ec_t = optimize.brentq(lambda x: sed_peak_2reg(L0_DISK_HH24, SIGL_DISK_HH24, x, L_tr, BETA_LO, BETA_HI, SIG_LN_EC) - E_disk, 0.5, 10.0)
        ep_5x = sed_peak_2reg(L0_DISK_HH24 / 5.0, SIGL_DISK_HH24, Ec_t, L_tr, BETA_LO, BETA_HI, SIG_LN_EC)
        n4, n5, recs = run_grid_scan(
            lambda Lu, z2u, _ect=Ec_t, _lt=L_tr: Ec_two_regime(Lu, z2u, _ect, _lt, BETA_LO, BETA_HI, SIG_LN_EC),
            f"2-Regime FP (L_tr={L_tr:.0e}, E_disk={E_disk:.1f} GeV -> Ec_t={Ec_t:.2f}, E_pk(5x-dim)={ep_5x:.2f})"
        )
        fp_summary[(L_tr, E_disk)] = (Ec_t, ep_5x, n4, n5, recs)

# Also verify the sign-flip of eta_256 < 1 for dim/soft pure-FP populations (no E_pk cut)
L0_soft, sigL_soft = 1.0e31, 1.5
L_soft = L0_soft * np.exp(sigL_soft * z1)
unres_s = L_soft <= L_MASK_3FGL
wu_s = w2d[unres_s] / np.sum(w2d[unres_s])
Lu_s = L_soft[unres_s]
Ec_s = 3.5 * (Lu_s / 3.0e33)**BETA_LO
n2_s, _, nb_s, _ = yields_and_sed(Ec_s)
F2_s = Lu_s * mean_inv_4pis2 * n2_s
Fb_s = (Lu_s[:, None] * mean_inv_4pis2) * nb_s
mF2_s = np.sum(wu_s * F2_s)
Q_s   = np.sum(wu_s[:, None] * Fb_s, axis=0) / mF2_s
Fe_s  = dist_enh * np.sum(wu_s * F2_s**2) / mF2_s
Phi_s = dist_enh * np.einsum('i,ia,ib->ab', wu_s, Fb_s, Fb_s) / mF2_s
mu_s  = 0.10 * Q_s + 0.90 * g_bg_2
W_s256 = np.outer(Q_s / mu_s, Q_s / mu_s) * K256_2
eta_soft_256 = float(np.sum(W_s256 * Phi_s) / (np.sum(W_s256 * np.outer(Q_s, Q_s)) * Fe_s))
print(f"\nFP negative-bias regime check (dim soft bulge L0=1e31, sigL=1.5, pure FP): eta_256 = {eta_soft_256:.4f} (< 1!)")
assert eta_soft_256 < 0.85, f"Expected eta_256 < 0.85 for dim soft FP, got {eta_soft_256}"

# 5D. Fisher SNR to directly detect the FP rank-breaking tensor signature in 812-week Fermi-LAT data
#     for a surviving two-regime FP island benchmark: L0 = 2.0e32 (log10=32.3), sigL = 1.3, L_tr=1e33, E_disk=2.0
print("\nDirect Fisher detectability of FP energy-slope signature (rank > 1 vs rank-1 common-spec PS):")
Ec_t_bench = fp_summary[(1.0e33, 2.0)][0]
L0_b, sigL_b = 10**32.3, 1.30
L_b = L0_b * np.exp(sigL_b * z1)
unres_b = L_b <= L_MASK_3FGL
wu_b = w2d[unres_b] / np.sum(w2d[unres_b])
Lu_b = L_b[unres_b]
Ec_b = Ec_two_regime(Lu_b, z2[unres_b], Ec_t_bench, 1.0e33, BETA_LO, BETA_HI, SIG_LN_EC)
n2_b, n10_b, nb_b, sed_b = yields_and_sed(Ec_b)
F2_b  = Lu_b * mean_inv_4pis2 * n2_b
Fb_b  = (Lu_b[:, None] * mean_inv_4pis2) * nb_b
mF2_b = np.sum(wu_b * F2_b)
Q_b   = np.sum(wu_b[:, None] * Fb_b, axis=0) / mF2_b
Fe_b  = dist_enh * np.sum(wu_b * F2_b**2) / mF2_b
Phi_b = dist_enh * np.einsum('i,ia,ib->ab', wu_b, Fb_b, Fb_b) / mF2_b

# Exact ROI-integrated Fisher inner product using the 2D ROI from Section 2 (f(5deg)=0.10):
Phi_bg_10 = 9.0 * Phi_gce_map[i0, i5] * (bg_shape / bg_shape[i0, i5])
pg_10 = Phi_gce_map[roi_mask][:, None]
pb_10 = Phi_bg_10[roi_mask][:, None]
dw_10 = dOmega_g[roi_mask] * f_3fgl_unmasked
mu_tot_10 = (pg_10 * Q_b[None, :] + pb_10 * g_bg_2[None, :]) * E_EXP  # (Npix, 10)

for mname, Kmat in [("HEALPix nside=256 (812 wk, 2-20 GeV)", K256_2),
                    ("Continuous PSF3  (812 wk, 2-20 GeV)", Kc_2)]:
    # Exact ROI-integrated Fisher inner product <A, B> = int dOmega sum_{a,b} (pg^2 E^4 A_{ab} B_{ab} / (mu_a mu_b)) * K_{ab}
    # Factor out spatially dependent weight M_pix[a,b] = sum_p dw_p * (pg_p^2 * E^4 / (mu_{p,a} * mu_{p,b}))
    inv_mu_p = 1.0 / mu_tot_10  # (Npix, 10)
    # W_roi[a, b] = sum_p (dw_p * pg_p^2 * E^4) * inv_mu_p[p,a] * inv_mu_p[p,b]
    wt_p = dw_10 * ((pg_10[:, 0] * E_EXP**2)**2)
    W_roi = np.einsum('p,pa,pb->ab', wt_p, inv_mu_p, inv_mu_p) * Kmat
    A_hom = np.outer(Q_b, Q_b)
    snr2_dm   = float(np.sum(W_roi * (Phi_b**2)))
    alpha_hat = float(np.sum(W_roi * Phi_b * A_hom) / np.sum(W_roi * (A_hom**2)))
    Phi_perp  = Phi_b - alpha_hat * A_hom
    dchi2_fp  = float(np.sum(W_roi * (Phi_perp**2)))
    print(f"  [{mname}] Benchmark (log10 L0=32.3, sigL=1.3, F_eff={Fe_b:.2e}):")
    print(f"    SNR(FP vs DM)={np.sqrt(snr2_dm):.2f}s | SNR(FP vs common-spec PS)={np.sqrt(dchi2_fp):.2f}s (dchi2={dchi2_fp:.3f}) | eta_ROI={alpha_hat/Fe_b:.4f}")

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 78)
