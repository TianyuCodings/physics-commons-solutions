#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-006942 (Revision 1):
High-conversion temporal-mode selectivity of a thin-film lithium niobate (TFLN)
quantum pulse gate (Babel et al., arXiv:2608.09346v2).

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Expected runtime: ~2 minutes on a single CPU core (exits 0 on all checks passing).

Data provenance:
- Waveguide geometry, pulse FWHM (1.0 THz spectral amplitude), operating frequencies
  (1553.4 / 872.6 / 558.7 nm fabricated; 1540 / 860 / 551.8 nm design), measured
  Delta_nu_PM = 583 GHz, phi_PM = (-3.0 +/- 0.3) deg, simulated Delta_nu_PM = 605 GHz,
  phi_PM = +2.29 deg, rep rate 80 MHz, A_eff = 0.6 um^2, in-coupling <= 30%,
  selectivity S = (96.8 +/- 1.7)% bright / (91.7 +/- 3.1)% single-photon at 3.5 mW,
  peak conversion (89.7 +/- 0.1)% at 45 mW, and PM-characterization Ti:Sapph pump
  bandwidth ~3 THz (~7.6 nm at ~870 nm) with weighted spectrum
  I_out(nu_out) proportional to |Phi(nu_in, nu_out)|^2 * |E_p(nu_out - nu_in)|^2
  are taken directly from arXiv:2608.09346v2 (main.tex).
- Embedded benchmark datasets (28 experimental Fig. 6 points, 24 authors' TO-fit
  points, 107 subsampled Fig. 4(b) PM cut points, and GVD values from Fig. 2(d))
  were extracted directly from the zlib-compressed vector graphics streams of
  picture2.pdf, picture4.pdf, and picture6.pdf in the arXiv:2608.09346v2 source tarball.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
from fractions import Fraction
import numpy as np
from scipy.special import j0, j1, jv, erf, erfinv
from scipy.optimize import minimize_scalar, brentq
from scipy.fft import fft as sp_fft, ifft as sp_ifft
from concurrent.futures import ProcessPoolExecutor
from numpy.polynomial.legendre import leggauss

# =============================================================================
# 1. Device Parameters & Embedded Extracted Vector-PDF Datasets
# =============================================================================
L_MM = 3.0
SINC_FWHM_CONST = 0.8858929414  # 2*x_half/pi with sinc(x_half/pi)^2 = 0.5
SIGMA_NU_THZ = 1.0 / (2.0 * math.sqrt(2.0 * math.log(2.0)))  # 0.424660900 THz
TAU0_PS = 1.0 / (2.0 * math.pi * SIGMA_NU_THZ)               # 0.374781227 ps
NU_MAIN_EXP = 536.057  # Measured main PM peak in Fig. 4(b) at nu_in = 193.4 THz

# GVD (beta_2 in ps^2/mm) extracted from 100-pt vector v_g(nu)/c curve in picture2.pdf (panel d)
GVD_FAB = (-2.129e-4, +1.863e-4, +6.024e-4)  # 1553.4 / 872.6 / 558.7 nm
GVD_DES = (-2.089e-4, +1.977e-4, +6.192e-4)  # 1540.0 / 860.0 / 551.8 nm

# 28 experimental internal conversion efficiency points extracted from picture6.pdf
P_EXP = np.array([
    2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0,
    15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 33.0,
    39.0, 42.0, 45.0
])
ETA_EXP = np.array([
    0.29176, 0.37718, 0.49870, 0.56075, 0.62494, 0.68552, 0.72998, 0.72862,
    0.76435, 0.76754, 0.78884, 0.81583, 0.84256, 0.81557, 0.84401, 0.84507,
    0.84716, 0.86372, 0.86849, 0.87582, 0.87032, 0.88254, 0.88668, 0.88835,
    0.89014, 0.89094, 0.89218, 0.89661
])
# 24 authors' "Time ordering fit" curve points extracted from picture6.pdf
P_TO = np.array([
    2.1, 4.1, 6.1, 8.1, 10.1, 12.1, 14.1, 16.1, 18.1, 20.1, 22.1, 24.1,
    26.1, 28.1, 30.1, 32.1, 34.1, 36.1, 38.1, 40.1, 42.1, 44.1, 46.1, 48.1
])
ETA_TO = np.array([
    0.29615, 0.49126, 0.62327, 0.70906, 0.76182, 0.79170, 0.80641, 0.81167,
    0.81161, 0.80909, 0.80603, 0.80374, 0.80292, 0.80358, 0.80566, 0.80924,
    0.81395, 0.81936, 0.82520, 0.83131, 0.83703, 0.84220, 0.84695, 0.85100
])

# 107 baseline-subtracted points of measured PM cut from picture4.pdf (panel b, nu in [532.5, 540.0] THz)
NU_FIG4B = np.array([
    532.5116, 532.5772, 532.6427, 532.7083, 532.7739, 532.8395, 532.9050, 532.9708,
    533.0364, 533.1021, 533.1679, 533.2336, 533.2993, 533.3870, 533.4528, 533.5186,
    533.5845, 533.6503, 533.7162, 533.8040, 533.8700, 533.9359, 534.0019, 534.0899,
    534.1558, 534.2438, 534.3320, 534.3981, 534.4643, 534.5303, 534.5965, 534.6627,
    534.7288, 534.7950, 534.8612, 534.9275, 534.9939, 535.0601, 535.1264, 535.1928,
    535.2591, 535.3255, 535.3919, 535.4583, 535.5247, 535.5912, 535.6798, 535.7463,
    535.8129, 535.9016, 535.9682, 536.0347, 536.1235, 536.1902, 536.2569, 536.3235,
    536.4125, 536.4792, 536.5461, 536.6128, 536.6796, 536.7463, 536.8132, 536.8800,
    536.9470, 537.0138, 537.0807, 537.1477, 537.2146, 537.2816, 537.3487, 537.4157,
    537.4826, 537.5721, 537.6615, 537.7287, 537.7957, 537.8854, 537.9525, 538.0198,
    538.1542, 538.2215, 538.2887, 538.3561, 538.4234, 538.4908, 538.5581, 538.6254,
    538.6930, 538.7828, 538.8504, 538.9178, 538.9853, 539.0528, 539.1204, 539.1880,
    539.2555, 539.3232, 539.3909, 539.4584, 539.5487, 539.6163, 539.6841, 539.7518,
    539.8196, 539.8874, 539.9552
])
I_FIG4B = np.array([
    0.0109, 0.0090, 0.0121, 0.0150, 0.0060, 0.0140, 0.0137, 0.0167,
    0.0561, 0.0371, 0.0607, 0.0763, 0.1114, 0.1201, 0.1183, 0.2018,
    0.1223, 0.1180, 0.1198, 0.1200, 0.1200, 0.1022, 0.0731, 0.0849,
    0.1475, 0.1873, 0.1911, 0.2183, 0.2356, 0.2481, 0.2234, 0.2069,
    0.1582, 0.1820, 0.1465, 0.1654, 0.1410, 0.0757, 0.0882, 0.1251,
    0.1308, 0.1746, 0.1898, 0.2531, 0.3000, 0.3419, 0.4842, 0.6600,
    0.7327, 0.8923, 0.9705, 0.9671, 0.9530, 0.8053, 0.6661, 0.5202,
    0.3372, 0.2675, 0.2619, 0.3782, 0.4479, 0.5410, 0.6154, 0.7609,
    0.8343, 0.8205, 0.7826, 0.7014, 0.6203, 0.4469, 0.3561, 0.1986,
    0.1567, 0.1572, 0.1797, 0.2875, 0.3993, 0.4764, 0.5017, 0.4994,
    0.3564, 0.2490, 0.1691, 0.1065, 0.0859, 0.0468, 0.0373, 0.0616,
    0.0721, 0.0652, 0.0998, 0.1062, 0.0335, 0.0442, 0.0428, 0.0021,
    0.0145, 0.0066, 0.0201, 0.0000, 0.0000, 0.0000, 0.0071, 0.0191,
    0.0244, 0.0000, 0.0330
])

# Unweighted Smooth-F4 parameters (fitted directly to |Phi|^2 = I_FIG4B, RMSE = 0.0680)
PM_F4_UNW_PARAMS = np.array([
    536.46997, 0.12889, 35.55071, 24.66982, 0.13262,
    -0.13020, -10.23125, -1.82294, 0.50272
])
NU_MAIN_F4_UNW = 535.9682

# Pump-spectrum-weighted Smooth-F4 parameters (forward-fitted to c * W_p(nu) * |Phi(nu)|^2 = I_FIG4B)
# Format: [dnu0, a1, a2, a3, a4, b1, b2, b3, b4] with phi(z) = sum_k [a_k cos(k*pi*z/L) + b_k sin(k*pi*z/L)] - 2*pi*db1*dnu0*z
PW_F4_GAUSS30_PARAMS = np.array([
    0.055660, 4.373611, 61.737265, -2.193461, -7.388847,
    90.706558, -2.855004, -28.190026, 1.623357
])
NU_PK_PW_GAUSS30 = 535.9682

PW_F4_SECH30_PARAMS = np.array([
    0.048911, 4.549716, 58.263629, -2.457760, -6.786064,
    85.567509, -3.172492, -26.437727, 1.706538
])
NU_PK_PW_SECH30 = 535.9682

PW_F4_GAUSS30_SHIFT_PARAMS = np.array([
    1.398908, -1.067774, 25.169690, -3.414834, -2.030799,
    35.437151, -3.435621, -10.637481, 1.936407
])
NU_PK_PW_SHIFT = 535.9016


# =============================================================================
# 2. Core Helpers: HG Basis, Pump Weighting, Phase Profiles, & Strang SSFM
# =============================================================================
def hg_basis(n_max, t, tau0=TAU0_PS):
    """Orthonormal Hermite-Gauss basis HG_0..HG_{n_max} via stable recurrence."""
    x = t / tau0
    psi = np.zeros((n_max + 1, len(t)), dtype=np.float64)
    psi[0] = (np.pi * tau0**2)**(-0.25) * np.exp(-0.5 * x**2)
    if n_max >= 1:
        psi[1] = np.sqrt(2.0) * x * psi[0]
    for n in range(1, n_max):
        psi[n + 1] = np.sqrt(2.0 / (n + 1)) * x * psi[n] - np.sqrt(n / (n + 1)) * psi[n - 1]
    return psi


def W_gauss(nu_arr, nu_c, fwhm_I):
    """Gaussian pump spectral intensity envelope |E_p(nu)|^2 with intensity FWHM fwhm_I."""
    return np.exp(-4.0 * math.log(2.0) * ((nu_arr - nu_c) / fwhm_I)**2)


def W_sech2(nu_arr, nu_c, fwhm_I):
    """sech^2 pump spectral intensity envelope |E_p(nu)|^2 with intensity FWHM fwhm_I."""
    a = 2.0 * math.acosh(math.sqrt(2.0)) / fwhm_I
    return 1.0 / np.cosh(a * (nu_arr - nu_c))**2


def phi_f4_unw_fn(z, db1_rp, reverse=False):
    """Unweighted Smooth-F4 phase profile phi(z) (rad) on z in [0, 3 mm]."""
    z_eval = (3.0 - z) if reverse else z
    phi = np.zeros_like(z_eval, dtype=np.float64)
    c = PM_F4_UNW_PARAMS[1:]
    for k in range(1, 5):
        ak, bk = c[2 * (k - 1)], c[2 * (k - 1) + 1]
        phi += ak * np.cos(k * np.pi * z_eval / 3.0) + bk * np.sin(k * np.pi * z_eval / 3.0)
    phi_op = phi + 2.0 * np.pi * db1_rp * (NU_MAIN_F4_UNW - PM_F4_UNW_PARAMS[0]) * z_eval
    return -phi_op if reverse else phi_op


def phi_pw_f4_fn(z, db1_rp, params, nu_pk, reverse=False):
    """Pump-weighted Smooth-F4 phase profile phi(z) (rad) on z in [0, 3 mm]."""
    z_eval = (3.0 - z) if reverse else z
    dnu0 = params[0]
    a_k = params[1:5]
    b_k = params[5:9]
    phi = -2.0 * np.pi * db1_rp * dnu0 * z_eval
    for k in range(1, 5):
        phi = phi + a_k[k - 1] * np.cos(k * np.pi * z_eval / 3.0) + b_k[k - 1] * np.sin(k * np.pi * z_eval / 3.0)
    phi_op = phi + 2.0 * np.pi * db1_rp * (nu_pk - NU_MAIN_EXP) * z_eval
    return -phi_op if reverse else phi_op


def gerchberg_saxton_unw(db1_rp, L=3.0):
    """Deterministic unweighted Gerchberg-Saxton phase retrieval from NU_FIG4B, I_FIG4B.
    Returns z_s, phi_A (GS-rev), phi_B (GS-fwd = -phi_A(L-z)), rmse, pk."""
    N_gs = 1024
    Z_win = 48.0
    dz_gs = Z_win / N_gs
    n_supp = int(round(L / dz_gs))
    L_eff = n_supp * dz_gs
    freqs = np.fft.fftfreq(N_gs, d=dz_gs) / db1_rp
    nu_ref = NU_MAIN_EXP
    I_targ = np.interp(nu_ref + freqs, NU_FIG4B, I_FIG4B, left=0.0, right=0.0)
    A_targ = np.sqrt(np.maximum(0.0, I_targ))
    A_targ *= np.sqrt(N_gs * n_supp / np.sum(A_targ**2))

    rng = np.random.default_rng(1)
    u_s = np.linspace(-1.0, 1.0, n_supp)
    phi_init = rng.uniform(-12, 12) * u_s**2 + rng.uniform(-6, 6) * u_s**3 + rng.normal(0, 0.3, n_supp)
    x = np.zeros(N_gs, dtype=np.complex128)
    x[:n_supp] = np.exp(1j * phi_init)
    in_win = (nu_ref + freqs >= 532.5) & (nu_ref + freqs <= 540.0)
    for _ in range(300):
        X = np.fft.ifft(x) * N_gs
        X_new = np.where(in_win, A_targ * np.exp(1j * np.angle(X)), X * 0.2)
        x_back = np.fft.fft(X_new) / N_gs
        x[:] = 0.0
        x[:n_supp] = np.exp(1j * np.angle(x_back[:n_supp]))
    z_s = (np.arange(n_supp) + 0.5) * dz_gs * (L / L_eff)
    phi_s = np.unwrap(np.angle(x[:n_supp]))
    ph_f = 2.0 * np.pi * db1_rp * (NU_FIG4B[:, None] - nu_ref) * z_s[None, :] + phi_s[None, :]
    I_mod = np.abs(np.mean(np.exp(1j * ph_f), axis=1))**2
    pk = float(np.max(I_mod))
    m_main = (NU_FIG4B >= 535.3) & (NU_FIG4B <= 536.5)
    nu_pk = NU_FIG4B[m_main][np.argmax(I_mod[m_main])]
    phi_B = phi_s + 2.0 * np.pi * db1_rp * (nu_pk - nu_ref) * z_s  # GS-fwd
    phi_A = -phi_B[::-1]  # GS-rev (z-reversed conjugate partner, identical |Phi|^2)
    rmse = float(np.sqrt(np.mean((I_mod / pk - I_FIG4B)**2)))
    return z_s, phi_A, phi_B, rmse, pk


def gerchberg_saxton_pw(db1_rp, W_arr, L=3.0, n_iter=350, diff_alpha=0.02, seed=1):
    """Deterministic pump-spectrum-weighted Gerchberg-Saxton phase retrieval.
    Minimizes weighted forward amplitude residual ||W^(1/2)|Phi| - s*sqrt(I_FIG4B)||^2
    with unit modulus |x(z)|=1 on [0, L]. Returns z_s, phi_A, phi_B, rmse, pk_main, pk_glob, dmax."""
    N_gs = 1024
    Z_win = 48.0
    dz_gs = Z_win / N_gs
    n_supp = int(round(L / dz_gs))
    L_eff = n_supp * dz_gs
    freqs = np.fft.fftfreq(N_gs, d=dz_gs) / db1_rp
    nu_grid = NU_MAIN_EXP + freqs
    in_win = (nu_grid >= 532.5) & (nu_grid <= 540.0)
    I_t = np.interp(nu_grid, NU_FIG4B, I_FIG4B, left=0.0, right=0.0)
    W_g = np.interp(nu_grid, NU_FIG4B, W_arr, left=1e-6, right=1e-6)
    sw = np.sqrt(W_g)
    si = np.sqrt(np.maximum(0.0, I_t))

    rng = np.random.default_rng(seed)
    u_s = np.linspace(-1.0, 1.0, n_supp)
    phi_init = rng.uniform(-10, 10) * u_s**2 + rng.uniform(-5, 5) * u_s**3
    x = np.zeros(N_gs, dtype=np.complex128)
    x[:n_supp] = np.exp(1j * phi_init)
    for _ in range(n_iter):
        X = np.fft.ifft(x) * N_gs
        amp = np.abs(X) / n_supp
        s_opt = float(np.sum((sw * amp * si)[in_win]) / (np.sum(I_t[in_win]) + 1e-30))
        ph_X = np.exp(1j * np.angle(X))
        step = 0.85
        X_new = np.where(in_win, (1.0 - step * W_g) * X + step * (sw * s_opt * si * n_supp) * ph_X, X * 0.85)
        x_back = np.fft.fft(X_new) / N_gs
        ang = np.unwrap(np.angle(x_back[:n_supp]))
        if diff_alpha > 0:
            ang_pad = np.pad(ang, 1, mode='edge')
            ang = ang + diff_alpha * (ang_pad[:-2] - 2.0 * ang_pad[1:-1] + ang_pad[2:])
        x[:] = 0.0
        x[:n_supp] = np.exp(1j * ang)
    z_s = (np.arange(n_supp) + 0.5) * dz_gs * (L / L_eff)
    phi_s = np.unwrap(np.angle(x[:n_supp]))
    ph_f = 2.0 * np.pi * db1_rp * (NU_FIG4B[:, None] - NU_MAIN_EXP) * z_s[None, :] + phi_s[None, :]
    I_pm = np.abs(np.mean(np.exp(1j * ph_f), axis=1))**2
    I_w = W_arr * I_pm
    c_opt = float(np.dot(I_w, I_FIG4B) / (np.dot(I_w, I_w) + 1e-30))
    rmse = float(np.sqrt(np.mean((c_opt * I_w - I_FIG4B)**2)))
    m_main = (NU_FIG4B >= 535.4) & (NU_FIG4B <= 536.5)
    nu_pk = NU_FIG4B[m_main][np.argmax(I_pm[m_main])]
    phi_A = phi_s + 2.0 * np.pi * db1_rp * (nu_pk - NU_MAIN_EXP) * z_s
    phi_B = -phi_A[::-1]
    dmax = float(np.max(np.abs(np.gradient(phi_A, z_s))))
    return z_s, phi_A, phi_B, rmse, float(np.max(I_pm[m_main])), float(np.max(I_pm)), dmax


class UnitaryQPG:
    """Fast vectorized Strang split-step Fourier propagator for SFG QPG."""
    def __init__(self, L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=GVD_FAB,
                 tau0=TAU0_PS, Nz=120, Nt=1024, Tmax=12.0, phi_z_fn=None, td_extra=0.0):
        self.L = L
        self.db1_rp = SINC_FWHM_CONST / (L * dnu_pm_ghz * 1e-3)
        self.phi_pm_deg = phi_pm_deg
        self.db1_sp = self.db1_rp * math.tan(math.radians(phi_pm_deg))
        self.b2_s, self.b2_p, self.b2_r = gvd
        self.tau0 = tau0
        self.zeta = self.db1_rp * L / tau0
        self.Nz = Nz
        self.Nt = Nt
        self.t = np.linspace(-Tmax, Tmax, Nt, endpoint=False)
        self.dt = self.t[1] - self.t[0]
        self.w = 2.0 * np.pi * np.fft.fftfreq(Nt, self.dt)
        self.nu = -self.w / (2.0 * np.pi)
        self.dz = L / Nz
        self.t_delay = -0.5 * self.db1_sp * L + td_extra
        z_mid = (np.arange(Nz) + 0.5) * self.dz
        self.phi_z = np.zeros(Nz) if phi_z_fn is None else phi_z_fn(z_mid)

        self.dp_h = np.exp(1j * (0.5 * self.b2_p * self.w**2) * (0.5 * self.dz))
        self.ds_h = np.exp(1j * (-self.db1_sp * self.w + 0.5 * self.b2_s * self.w**2) * (0.5 * self.dz))
        self.dr_h = np.exp(1j * (-self.db1_rp * self.w + 0.5 * self.b2_r * self.w**2) * (0.5 * self.dz))
        self.dp_f, self.ds_f, self.dr_f = self.dp_h**2, self.ds_h**2, self.dr_h**2
        self.filt_box = (np.abs(self.nu) <= 0.05).astype(np.float64)
        self.filt_gauss = np.exp(-2.0 * np.log(2.0) * (self.nu / 0.1)**2)

    def propagate_batch(self, Ap0, As0_batch, gt, kerr_n2=0.0, E_pJ=0.0):
        gamma = gt * math.sqrt(abs(self.db1_rp) / self.L)
        A_eff_m2 = 0.6e-12
        g_spm_p = (2.0 * np.pi * kerr_n2 / (0.8726e-6 * A_eff_m2)) * 1e-3
        g_xpm_s = 2.0 * (2.0 * np.pi * kerr_n2 / (1.5534e-6 * A_eff_m2)) * 1e-3
        g_xpm_r = 2.0 * (2.0 * np.pi * kerr_n2 / (0.5587e-6 * A_eff_m2)) * 1e-3

        Ap = sp_ifft(sp_fft(Ap0.astype(np.complex128)) * self.dp_h)
        As = sp_ifft(sp_fft(As0_batch.astype(np.complex128), axis=1) * self.ds_h[None, :], axis=1)
        Ar = np.zeros_like(As)

        for n in range(self.Nz):
            if kerr_n2 != 0.0:
                P_inst = E_pJ * np.abs(Ap)**2
                ph_p = np.exp(0.5j * g_spm_p * P_inst * self.dz)
                ph_s = np.exp(0.5j * g_xpm_s * P_inst * self.dz)[None, :]
                ph_r = np.exp(0.5j * g_xpm_r * P_inst * self.dz)[None, :]
                Ap = Ap * ph_p
                As = As * ph_s
                Ar = Ar * ph_r
            Ap_e = Ap * np.exp(-1j * self.phi_z[n])
            amp = np.abs(Ap_e)
            th = gamma * amp * self.dz
            safe_amp = np.where(amp > 1e-30, amp, 1.0)
            ph = np.where(amp > 1e-30, Ap_e / safe_amp, 1.0)[None, :]
            c, s = np.cos(th)[None, :], np.sin(th)[None, :]
            As, Ar = c * As + 1j * s * np.conj(ph) * Ar, c * Ar + 1j * s * ph * As
            if kerr_n2 != 0.0:
                Ap = Ap * ph_p
                As = As * ph_s
                Ar = Ar * ph_r
            if n < self.Nz - 1:
                Ap = sp_ifft(sp_fft(Ap) * self.dp_f)
                As = sp_ifft(sp_fft(As, axis=1) * self.ds_f[None, :], axis=1)
                Ar = sp_ifft(sp_fft(Ar, axis=1) * self.dr_f[None, :], axis=1)

        As = sp_ifft(sp_fft(As, axis=1) * self.ds_h[None, :], axis=1)
        Ar = sp_ifft(sp_fft(Ar, axis=1) * self.dr_h[None, :], axis=1)
        return As, Ar

    def eval_full(self, pump_idx, gt, N_hg=5, t_supp=None, kerr_n2=0.0, E_pJ=0.0, do_svd=True):
        """Propagate HG_0..HG_{N_hg-1} AND active pixel basis in a single vectorized batch."""
        if t_supp is None:
            t_supp = 2.0 if pump_idx == 0 else 3.1
        Ap0 = hg_basis(max(pump_idx, 4), self.t, self.tau0)[pump_idx]
        hg_s = hg_basis(N_hg - 1, self.t - self.t_delay, self.tau0)
        margin = t_supp + abs(self.db1_sp) * self.L + 0.35
        active = np.where(np.abs(self.t - self.t_delay) <= margin)[0]
        M = len(active)
        E_pix = np.zeros((M, self.Nt), dtype=np.complex128)
        E_pix[np.arange(M), active] = 1.0 / math.sqrt(self.dt)
        As_in = np.vstack([hg_s, E_pix])

        As_out, Ar_out = self.propagate_batch(Ap0, As_in, gt, kerr_n2=kerr_n2, E_pJ=E_pJ)
        Ar_hg, Ar_px = Ar_out[:N_hg], Ar_out[N_hg:]
        As_hg = As_out[:N_hg]

        u_err = float(np.max(np.abs((np.sum(np.abs(As_hg)**2, axis=1) + np.sum(np.abs(Ar_hg)**2, axis=1)) * self.dt - 1.0)))
        eta_hg = np.sum(np.abs(Ar_hg)**2, axis=1) * self.dt
        Sigma_inf = float(np.sum(np.abs(Ar_px)**2) * self.dt)

        Ar_hg_f = sp_fft(Ar_hg, axis=1)
        Ar_px_f = sp_fft(Ar_px, axis=1)
        eta_box = np.sum(np.abs(Ar_hg_f * self.filt_box[None, :])**2, axis=1) * (self.dt / self.Nt)
        Sigma_box = float(np.sum(np.abs(Ar_px_f * self.filt_box[None, :])**2) * (self.dt / self.Nt))
        eta_gau = np.sum(np.abs(Ar_hg_f * self.filt_gauss[None, :])**2, axis=1) * (self.dt / self.Nt)
        Sigma_gau = float(np.sum(np.abs(Ar_px_f * self.filt_gauss[None, :])**2) * (self.dt / self.Nt))

        rho1_sq = None
        if do_svd:
            sv = np.linalg.svd(Ar_px.T * math.sqrt(self.dt), compute_uv=False)
            rho1_sq = float(sv[0]**2)

        return {
            'u_err': u_err, 'eta_hg': eta_hg, 'Sigma_inf': Sigma_inf,
            'eta_box': eta_box, 'Sigma_box': Sigma_box,
            'eta_gau': eta_gau, 'Sigma_gau': Sigma_gau,
            'rho1_sq': rho1_sq,
        }


def propagate_power_curve_batch(P_arr, alpha, L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0,
                                gvd=GVD_FAB, phi_z_fn=None, kerr_n2=0.0, eta_cpl=0.0,
                                pump_chirp_ps2=0.0, td_extra=0.0, Nz=110, Nt=512, Tmax=12.0):
    """Fast vectorized propagation of ALL P_arr simultaneously (shape len(P) x Nt)."""
    db1_rp = SINC_FWHM_CONST / (L * dnu_pm_ghz * 1e-3)
    db1_sp = db1_rp * math.tan(math.radians(phi_pm_deg))
    b2_s, b2_p, b2_r = gvd
    t = np.linspace(-Tmax, Tmax, Nt, endpoint=False)
    dt = t[1] - t[0]
    w = 2.0 * np.pi * np.fft.fftfreq(Nt, dt)
    dz = L / Nz
    z_mid = (np.arange(Nz) + 0.5) * dz
    phi_z = np.zeros(Nz) if phi_z_fn is None else phi_z_fn(z_mid)

    dp_h = np.exp(1j * (0.5 * b2_p * w**2) * (0.5 * dz))[None, :]
    ds_h = np.exp(1j * (-db1_sp * w + 0.5 * b2_s * w**2) * (0.5 * dz))[None, :]
    dr_h = np.exp(1j * (-db1_rp * w + 0.5 * b2_r * w**2) * (0.5 * dz))[None, :]
    dp_f, ds_f, dr_f = dp_h**2, ds_h**2, dr_h**2

    td = -0.5 * db1_sp * L + td_extra
    Ap0 = (np.pi * TAU0_PS**2)**(-0.25) * np.exp(-0.5 * (t / TAU0_PS)**2)
    if pump_chirp_ps2 != 0.0:
        Ap0 = np.fft.ifft(np.fft.fft(Ap0) * np.exp(0.5j * pump_chirp_ps2 * w**2))
    As0 = (np.pi * TAU0_PS**2)**(-0.25) * np.exp(-0.5 * ((t - td) / TAU0_PS)**2)

    P_arr = np.asarray(P_arr, dtype=np.float64)
    M = len(P_arr)
    gamma = np.sqrt(alpha * P_arr * abs(db1_rp) / L)[:, None]
    E_pJ = (eta_cpl * P_arr * (1e9 / 80e6))[:, None]
    A_eff_m2 = 0.6e-12
    g_spm_p = (2.0 * np.pi * kerr_n2 / (0.8726e-6 * A_eff_m2)) * 1e-3
    g_xpm_s = 2.0 * (2.0 * np.pi * kerr_n2 / (1.5534e-6 * A_eff_m2)) * 1e-3
    g_xpm_r = 2.0 * (2.0 * np.pi * kerr_n2 / (0.5587e-6 * A_eff_m2)) * 1e-3

    Ap = sp_ifft(sp_fft(np.broadcast_to(Ap0, (M, Nt)).astype(np.complex128), axis=1) * dp_h, axis=1)
    As = sp_ifft(sp_fft(np.broadcast_to(As0, (M, Nt)).astype(np.complex128), axis=1) * ds_h, axis=1)
    Ar = np.zeros_like(As)

    for n in range(Nz):
        if kerr_n2 != 0.0:
            P_inst = E_pJ * np.abs(Ap)**2
            ph_p = np.exp(0.5j * g_spm_p * P_inst * dz)
            ph_s = np.exp(0.5j * g_xpm_s * P_inst * dz)
            ph_r = np.exp(0.5j * g_xpm_r * P_inst * dz)
            Ap *= ph_p
            As *= ph_s
            Ar *= ph_r
        Ap_e = Ap * np.exp(-1j * phi_z[n])
        amp = np.abs(Ap_e)
        th = gamma * amp * dz
        safe_amp = np.where(amp > 1e-30, amp, 1.0)
        ph = np.where(amp > 1e-30, Ap_e / safe_amp, 1.0)
        c, s = np.cos(th), np.sin(th)
        As, Ar = c * As + 1j * s * np.conj(ph) * Ar, c * Ar + 1j * s * ph * As
        if kerr_n2 != 0.0:
            Ap *= ph_p
            As *= ph_s
            Ar *= ph_r
        if n < Nz - 1:
            Ap = sp_ifft(sp_fft(Ap, axis=1) * dp_f, axis=1)
            As = sp_ifft(sp_fft(As, axis=1) * ds_f, axis=1)
            Ar = sp_ifft(sp_fft(Ar, axis=1) * dr_f, axis=1)
    Ar = sp_ifft(sp_fft(Ar, axis=1) * dr_h, axis=1)
    return np.sum(np.abs(Ar)**2, axis=1) * dt


# =============================================================================
# 3. Verification Checks
# =============================================================================
def check_1_analytical_ssvm():
    print("\n[CHECK 1] Closed-form zeta->inf SSVM Bessel theorems, rational series & RRM ceiling")
    def j_ser(nu, N=9):
        return {2 * k + nu: Fraction((-1)**k, math.factorial(k) * math.factorial(k + nu)) for k in range(N)}
    def mul_ser(a, b, maxp=14):
        out = {}
        for pa, va in a.items():
            for pb, vb in b.items():
                if pa + pb <= maxp:
                    out[pa + pb] = out.get(pa + pb, Fraction(0)) + va * vb
        return out
    J0, J1, J2 = j_ser(0), j_ser(1), j_ser(2)
    J0_2, J1_2, J0J2 = mul_ser(J0, J0), mul_ser(J1, J1), mul_ser(J0, J2)
    eta_s = {p: (Fraction(1) if p == 0 else Fraction(0)) - J0_2.get(p, 0) - J1_2.get(p, 0) for p in range(0, 13, 2)}
    sig_s = {p + 2: J0_2.get(p, 0) + 2 * J1_2.get(p, 0) - J0J2.get(p, 0) for p in range(0, 11, 2)}
    s_s = {}
    for m in range(6):
        rhs = eta_s[2 * m + 2]
        for k in range(m):
            rhs -= s_s[2 * k] * sig_s[2 * (m - k) + 2]
        s_s[2 * m] = rhs / sig_s[2]
    assert eta_s[2] == Fraction(1) and eta_s[4] == Fraction(-1, 2) and eta_s[6] == Fraction(5, 36)
    assert sig_s[2] == Fraction(1) and sig_s[4] == Fraction(-1, 2) and sig_s[6] == Fraction(1, 6)
    assert s_s[0] == 1 and s_s[2] == 0 and s_s[4] == Fraction(-1, 36) and s_s[6] == Fraction(-1, 288) and s_s[8] == Fraction(41, 43200)
    print("  Rational series verified: S_matched = 1 - (1/36)gt^4 - (1/288)gt^6 + (41/43200)gt^8 + ...")

    nodes, weights = leggauss(120)
    u = 0.5 * (nodes + 1.0)
    w = 0.5 * weights
    sw = np.sqrt(w)
    Vg, Ug = np.meshgrid(u, u, indexing='ij')
    S_vu = np.sqrt((1.0 - Vg) * (1.0 - Ug))
    tp_u = erfinv(np.clip(2.0 * u - 1.0, -1 + 1e-15, 1 - 1e-15))

    def svd_inf(gt):
        K = gt * j0(2.0 * gt * S_vu) * (sw[:, None] * sw[None, :])
        rho2 = np.linalg.svd(K, compute_uv=False)**2
        x = 2.0 * gt
        sig = gt**2 * (j0(x)**2 + 2.0 * j1(x)**2 - j0(x) * jv(2, x))
        eta_m = 1.0 - j0(x)**2 - j1(x)**2
        g_m = (gt * j0(2.0 * gt * S_vu)) @ w
        eta_m_num = float(np.sum(w * g_m**2))
        dc_num = float(abs(np.sum(w * g_m))**2)
        dc_ana = float((1.0 - j0(x))**2 / gt**2)
        assert abs(rho2.sum() - sig) < 1e-12
        assert abs(eta_m_num - eta_m) < 1e-12
        assert abs(dc_num - dc_ana) < 1e-12
        return rho2, sig, eta_m

    for gt in [0.5, 1.0, 1.915853, 3.0]:
        svd_inf(gt)
    print("  Closed-form eta_matched, Sigma^(inf), and S_DC verified against 120-pt GL quadrature to < 1e-12.")

    opt_rrm = minimize_scalar(lambda g: -(svd_inf(g)[0][0]**2 / svd_inf(g)[1]), bounds=(1.3, 1.9), method='bounded', options={'xatol': 1e-9})
    max_rrm = -opt_rrm.fun
    assert abs(max_rrm - 0.82964422) < 1e-6
    print(f"  Universal single-stage RRM ceiling: max |rho1|^4/Sigma = {max_rrm:.8f} at gt = {opt_rrm.x:.6f}")

    def eta_del(gt, td):
        ft = np.exp(td * tp_u - 0.5 * td**2)
        g_out = (gt * j0(2.0 * gt * S_vu)) @ (w * ft)
        return float(np.sum(w * g_out**2))

    print("  Target-conversion table (zeta->inf SSVM):")
    for eta_t, exp_Sm, exp_Sdc, exp_Sdel, exp_Sopt in [
        (0.55, 0.9800, 0.9842, 0.9930, 0.9937),
        (0.80, 0.8855, 0.8952, 0.9627, 0.9663),
        (0.90, 0.4730, 0.0916, 0.9082, 0.9203),
    ]:
        gt_m = brentq(lambda g: (1.0 - j0(2 * g)**2 - j1(2 * g)**2) - eta_t, 0.05, 4.0)
        _, sig_m, _ = svd_inf(gt_m)
        S_m = eta_t / sig_m
        S_dc = (1.0 - j0(2 * gt_m))**2 / (gt_m**2 * eta_t)
        gt_o = brentq(lambda g: svd_inf(g)[0][0] - eta_t, 0.05, 3.0)
        _, sig_o, _ = svd_inf(gt_o)
        S_o = eta_t / sig_o
        def max_ed(g):
            r = minimize_scalar(lambda td: -eta_del(g, td), bounds=(-0.05, 1.2), method='bounded')
            return -r.fun, r.x
        gt_d = brentq(lambda g: max_ed(g)[0] - eta_t, 0.05, 3.0)
        _, td_star = max_ed(gt_d)
        _, sig_d, _ = svd_inf(gt_d)
        S_d = eta_t / sig_d
        assert abs(S_m - exp_Sm) < 2e-3 and abs(S_dc - exp_Sdc) < 2e-3
        assert abs(S_d - exp_Sdel) < 2e-3 and abs(S_o - exp_Sopt) < 2e-3
        print(f"    eta={eta_t*100:4.0f}%: S_match={S_m*100:5.2f}% (gt={gt_m:.3f}), S_DC={S_dc*100:5.2f}%, S_delay={S_d*100:5.2f}% (gt={gt_d:.3f}, td={td_star:+.3f}*t0), S_opt={S_o*100:5.2f}% (gt={gt_o:.3f})")


def _eval_parseval_worker(args):
    lbl, dnu, phi, phi_z_arr, nz_p = args
    pfn = None if phi_z_arr is None else (lambda z, a=phi_z_arr: a)
    m = UnitaryQPG(L=3.0, dnu_pm_ghz=dnu, phi_pm_deg=phi, gvd=GVD_FAB, Nz=nz_p, Nt=768, Tmax=12.0, phi_z_fn=pfn)
    r = m.eval_full(0, gt=0.05, N_hg=5, do_svd=False)
    parseval = 0.05**2 / abs(1.0 - math.tan(math.radians(phi)))
    rel_err = (r['Sigma_inf'] - parseval) / parseval
    return lbl, parseval, r['Sigma_inf'], rel_err, float(r['eta_hg'][0] / r['Sigma_inf'])


def _fit_fig6_worker(args):
    lbl, kw_base, phi_z_arr = args
    low_m = P_EXP <= 10.5
    hi_m = P_EXP >= 15.5
    kw = dict(kw_base)
    if phi_z_arr is not None:
        kw['phi_z_fn'] = lambda z, a=phi_z_arr: a
    a_bounds = (0.08, 0.60) if phi_z_arr is None else (0.20, 1.80)
    opt = minimize_scalar(
        lambda a: float(np.mean((propagate_power_curve_batch(P_EXP[low_m], a, **kw) - ETA_EXP[low_m])**2)),
        bounds=a_bounds, method='bounded', options={'xatol': 5e-4}
    )
    pred = propagate_power_curve_batch(P_EXP, opt.x, **kw)
    ra = float(np.sqrt(np.mean((pred - ETA_EXP)**2)))
    rh = float(np.sqrt(np.mean((pred[hi_m] - ETA_EXP[hi_m])**2)))
    return lbl, float(opt.x), ra, rh, float(pred[-1])


def _eval_sel_worker(args):
    lbl, nz_s, td_extra, phi_z_arr, a_val, cpl, P = args
    pfn = None if phi_z_arr is None else (lambda z, a=phi_z_arr: a)
    mod = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=GVD_FAB, Nz=nz_s, Nt=768, Tmax=12.0,
                     phi_z_fn=pfn, td_extra=td_extra)
    gt = math.sqrt(a_val * P)
    E_pJ = cpl * P * (1e9 / 80e6)
    r = mod.eval_full(0, gt, N_hg=5, kerr_n2=(1.8e-19 if cpl > 0 else 0.0), E_pJ=E_pJ, do_svd=True)
    e0 = float(r['eta_hg'][0])
    s5 = float(e0 / r['eta_hg'].sum())
    si = float(e0 / r['Sigma_inf'])
    so = float(r['rho1_sq'] / r['Sigma_inf'])
    bx = float(r['eta_box'][0] / r['Sigma_box'])
    return lbl, P, e0, s5, si, so, r['Sigma_inf'], bx


def check_2_unitarity_parseval_and_reciprocity():
    print("\n[CHECK 2] Unitarity, Finite-zeta SSVM, Low-Gain Parseval, & Orientation-Reversal Reciprocity")
    m_ssvm = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=0.0, gvd=(0, 0, 0), Nz=80, Nt=768, Tmax=12.0)
    zeta = m_ssvm.zeta
    assert abs(zeta - 4.0545) < 0.001
    tp_n, tp_w = leggauss(100)
    tp, wtp = 6.0 * tp_n, 6.0 * tp_w
    tau_n, tau_w = leggauss(80)
    tau, wtau = 0.5 * zeta * (tau_n + 1.0), 0.5 * zeta * tau_w
    Ap_sq = (np.pi**(-0.5)) * np.exp(-tp**2)
    eta_int = np.maximum(0.0, 0.5 * (erf(tp[:, None] + tau[None, :]) - erf(tp[:, None])))
    xi = np.maximum(0.0, zeta - tau[None, :])

    for gt in [0.2, 1.5]:
        gb = gt / math.sqrt(zeta)
        sig_ana = float((gt**2 / zeta) * np.sum((Ap_sq * wtp)[:, None] * (j0(2.0 * gb * np.sqrt(eta_int * xi))**2) * wtau[None, :]))
        r = m_ssvm.eval_full(0, gt, N_hg=5, do_svd=False)
        rel_err = (r['Sigma_inf'] - sig_ana) / sig_ana
        assert r['u_err'] < 1e-13 and abs(rel_err) < 0.008
        print(f"  SSVM zeta={zeta:.4f}, gt={gt:3.1f}: u_err={r['u_err']:.2e}, ana={sig_ana:.6f}, SSFM_pixel={r['Sigma_inf']:.6f} (rel_err={rel_err:+.4f})")

    db1_583 = SINC_FWHM_CONST / (3.0 * 0.583)
    W_g30 = W_gauss(NU_FIG4B, NU_MAIN_EXP, 3.0)
    W_s30 = W_sech2(NU_FIG4B, NU_MAIN_EXP, 3.0)
    z_gs, phi_gs_A, phi_gs_B, _, _ = gerchberg_saxton_unw(db1_583, L=3.0)
    z_pwgs_g, phi_pwgs_gA, _, _, _, _, _ = gerchberg_saxton_pw(db1_583, W_g30, L=3.0)

    p_tasks = []
    for lbl, dnu, phi, pfn, nz_p in [
        ("Fab-Meas (-3.0deg)",      583.0, -3.0, None, 80),
        ("Fab-Sim (+2.29deg)",      605.0, +2.29, None, 80),
        ("Design (+0.20deg)",       606.0, +0.20, None, 80),
        ("Unw-GS",                  583.0, -3.0, lambda z: np.interp(z, z_gs, phi_gs_A), 110),
        ("Unw-SmoothF4",            583.0, -3.0, lambda z: phi_f4_unw_fn(z, db1_583, False), 110),
        ("PW-SmoothF4 (Gauss3.0)",  583.0, -3.0, lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_PARAMS, NU_PK_PW_GAUSS30, False), 160),
        ("PW-GS (Gauss3.0)",        583.0, -3.0, lambda z: np.interp(z, z_pwgs_g, phi_pwgs_gA), 160),
        ("PW-SmoothF4 (sech2 3.0)", 583.0, -3.0, lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_SECH30_PARAMS, NU_PK_PW_SECH30, False), 160),
        ("PW-SmoothF4 (+0.5THz)",   583.0, -3.0, lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_SHIFT_PARAMS, NU_PK_PW_SHIFT, False), 140),
    ]:
        z_mid = (np.arange(nz_p) + 0.5) * (3.0 / nz_p)
        p_tasks.append((lbl, dnu, phi, None if pfn is None else pfn(z_mid), nz_p))
    with ProcessPoolExecutor(max_workers=8) as ex:
        for lbl, parseval, sig_px, rel_err, s0_inf in ex.map(_eval_parseval_worker, p_tasks):
            print(f"  Parseval ({lbl:24s}): theory={parseval:.7f}, pixel={sig_px:.7f} (rel_err={rel_err:+.4f}), S0(inf)={s0_inf*100:.2f}%")
            assert abs(rel_err) < 0.010

    # Verify Theorem 4 (High-gain Orientation-Reversal Reciprocity): identical |Phi|^2, identical Sigma^(inf) & S_opt at high gain
    z_pm = np.linspace(0.0, 3.0, 160)
    ph_A = 2.0 * np.pi * db1_583 * (NU_FIG4B[:, None] - NU_MAIN_F4_UNW) * z_pm[None, :] + phi_f4_unw_fn(z_pm, db1_583, False)[None, :]
    ph_B = 2.0 * np.pi * db1_583 * (NU_FIG4B[:, None] - NU_MAIN_F4_UNW) * z_pm[None, :] + phi_f4_unw_fn(z_pm, db1_583, True)[None, :]
    diff_pm = float(np.max(np.abs(np.abs(np.mean(np.exp(1j * ph_A), axis=1))**2 - np.abs(np.mean(np.exp(1j * ph_B), axis=1))**2)))
    assert diff_pm < 1e-14
    mA = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=(0, 0, 0), Nz=110, Nt=768, Tmax=12.0,
                    phi_z_fn=lambda z: phi_f4_unw_fn(z, db1_583, False))
    mB = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=(0, 0, 0), Nz=110, Nt=768, Tmax=12.0,
                    phi_z_fn=lambda z: phi_f4_unw_fn(z, db1_583, True))
    rA = mA.eval_full(0, gt=4.5, N_hg=5, do_svd=True)
    rB = mB.eval_full(0, gt=4.5, N_hg=5, do_svd=True)
    d_sig = abs(rA['Sigma_inf'] - rB['Sigma_inf']) / rA['Sigma_inf']
    d_rho1 = abs(rA['rho1_sq'] - rB['rho1_sq'])
    d_eta0 = abs(rA['eta_hg'][0] - rB['eta_hg'][0])
    assert d_sig < 1e-6 and d_rho1 < 1e-6 and d_eta0 > 0.05
    print(f"  Theorem 4 reciprocity at gt=4.5 (Smooth-F4 A vs B): max|d|Phi|^2|={diff_pm:.2e}, |dSigma|/Sigma={d_sig:.2e}, |d|rho1|^2|={d_rho1:.2e}, while |d_eta0|={d_eta0*100:.2f} pp")


def check_3_tfln_models_tilt_gvd_and_delay():
    print("\n[CHECK 3] TFLN Device Models (Fab-Meas, Fab-Sim, Design, Long 18mm), Optimal Tilt & GVD Ablation")
    m_gvd = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=GVD_FAB, Nz=80, Nt=768, Tmax=12.0)
    m_nog = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=(0, 0, 0), Nz=80, Nt=768, Tmax=12.0)
    r1 = m_gvd.eval_full(0, 1.6, N_hg=5, do_svd=False)
    r0 = m_nog.eval_full(0, 1.6, N_hg=5, do_svd=False)
    d_eta = abs(r1['eta_hg'][0] - r0['eta_hg'][0])
    d_S = abs(r1['eta_hg'][0] / r1['Sigma_inf'] - r0['eta_hg'][0] / r0['Sigma_inf'])
    assert d_eta < 1e-4 and d_S < 3e-4
    print(f"  GVD ablation at gt=1.6: |d_eta0|={d_eta:.2e}, |d_S0(inf)|={d_S:.2e} (negligible: L/L_D <= 0.013)")

    m_sim = UnitaryQPG(L=3.0, dnu_pm_ghz=605.0, phi_pm_deg=+2.29, gvd=GVD_FAB, Nz=80, Nt=768, Tmax=12.0)
    m_des = UnitaryQPG(L=3.0, dnu_pm_ghz=606.0, phi_pm_deg=+0.20, gvd=GVD_DES, Nz=80, Nt=768, Tmax=12.0)
    m_m12 = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-12.0, gvd=GVD_FAB, Nz=80, Nt=768, Tmax=12.0)
    S_sim = m_sim.eval_full(0, 0.2, N_hg=5, do_svd=False)
    S_des = m_des.eval_full(0, 0.2, N_hg=5, do_svd=False)
    S_fab = m_gvd.eval_full(0, 0.2, N_hg=5, do_svd=False)
    S_m12 = m_m12.eval_full(0, 0.2, N_hg=5, do_svd=True)
    s_sim, s_des, s_fab, s_m12 = [x['eta_hg'][0] / x['Sigma_inf'] for x in (S_sim, S_des, S_fab, S_m12)]
    assert s_fab > s_des > s_sim and s_m12 > s_fab
    assert abs(s_m12 - S_m12['rho1_sq'] / S_m12['Sigma_inf']) < 5e-4
    print(f"  Finite-zeta tilt ordering (gt=0.2): Fab-Sim(+2.29°)={s_sim*100:.2f}% < Design(+0.2°)={s_des*100:.2f}% < Fab-Meas(-3.0°)={s_fab*100:.2f}% < Opt(-12°)={s_m12*100:.2f}%")

    print("  Fab-Meas Uniform (L=3 mm, 583 GHz, -3.0 deg, GVD) HG0:")
    for gt, e_ref, s5_ref, si_ref, so_ref, bx_ref in [
        (0.90, 0.4762, 0.8587, 0.8051, 0.8132, 0.9922),
        (1.70, 0.8303, 0.7649, 0.6832, 0.7502, 0.9156),
        (3.00, 0.7793, 0.4565, 0.3724, 0.4775, 0.2397),
        (3.80, 0.8929, 0.4298, 0.3311, 0.3708, 0.0275),
    ]:
        r = m_gvd.eval_full(0, gt, N_hg=5, do_svd=True)
        e0 = float(r['eta_hg'][0])
        s5 = float(e0 / r['eta_hg'].sum())
        si = float(e0 / r['Sigma_inf'])
        so = float(r['rho1_sq'] / r['Sigma_inf'])
        bx = float(r['eta_box'][0] / r['Sigma_box'])
        assert abs(e0 - e_ref) < 3e-3 and abs(s5 - s5_ref) < 4e-3 and abs(si - si_ref) < 5e-3
        assert abs(so - so_ref) < 5e-3 and abs(bx - bx_ref) < 8e-3
        print(f"    gt={gt:4.2f}: eta0={e0*100:5.2f}%, S0(5)={s5*100:5.2f}%, S0(inf)={si*100:5.2f}%, S_opt={so*100:5.2f}% (|rho1|^2={r['rho1_sq']*100:5.2f}%), Box0.1 S0(inf)={bx*100:5.2f}%")

    Ap0 = hg_basis(0, m_gvd.t, m_gvd.tau0)[0]
    As_del = hg_basis(0, m_gvd.t - (m_gvd.t_delay + 0.407 * TAU0_PS), m_gvd.tau0)
    _, Ar_del = m_gvd.propagate_batch(Ap0, As_del, 1.70)
    eta_del = float(np.sum(np.abs(Ar_del)**2) * m_gvd.dt)
    r17 = m_gvd.eval_full(0, 1.70, N_hg=5, do_svd=True)
    S_del = eta_del / r17['Sigma_inf']
    assert eta_del > 0.90 and S_del > 0.74
    print(f"    Delay-only at gt=1.70 (td=+0.407*tau0=+153 fs): eta_del={eta_del*100:.2f}%, S_del(inf)={S_del*100:.2f}% (99.0% of S_opt={r17['rho1_sq']/r17['Sigma_inf']*100:.2f}%)")

    m_18 = UnitaryQPG(L=18.0, dnu_pm_ghz=101.0, phi_pm_deg=0.0, gvd=GVD_DES, Nz=110, Nt=768, Tmax=24.0)
    r18_lo = m_18.eval_full(0, 0.20, N_hg=5, do_svd=False)
    r18_mid = m_18.eval_full(0, 1.58, N_hg=5, do_svd=True)
    Ap18 = hg_basis(0, m_18.t, m_18.tau0)[0]
    As18_del = hg_basis(0, m_18.t - (m_18.t_delay + 0.415 * TAU0_PS), m_18.tau0)
    _, Ar18_del = m_18.propagate_batch(Ap18, As18_del, 1.58)
    eta18_del = float(np.sum(np.abs(Ar18_del)**2) * m_18.dt)
    s18_del = eta18_del / r18_mid['Sigma_inf']
    r18_hi = m_18.eval_full(0, 3.00, N_hg=5, do_svd=True)
    s18_lo = float(r18_lo['eta_hg'][0] / r18_lo['Sigma_inf'])
    s18_hi = float(r18_hi['eta_hg'][0] / r18_hi['Sigma_inf'])
    assert s18_lo > 0.96 and eta18_del > 0.895 and s18_del > 0.870
    assert abs(r18_hi['eta_hg'][0] - 0.891) < 0.005 and abs(s18_hi - 0.455) < 0.01
    print(f"  Long L=18 mm (zeta={m_18.zeta:.2f}): gt=0.20 S0(inf)={s18_lo*100:.2f}%; gt=1.58 delay-only eta={eta18_del*100:.2f}%, S_del={s18_del*100:.2f}% (S_opt={r18_mid['rho1_sq']/r18_mid['Sigma_inf']*100:.2f}%); gt=3.00 unadapted eta0={r18_hi['eta_hg'][0]*100:.2f}%, S0(inf)={s18_hi*100:.2f}%")


def check_4_tail_scaling_and_5mode_asymmetry():
    print("\n[CHECK 4] HG j^(-3/2) Power-Law Tail, Truncation Bias, & Row-vs-Column Matrix Asymmetry")
    m_tail = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=GVD_FAB, Nz=110, Nt=1024, Tmax=16.0)
    Ap0 = hg_basis(0, m_tail.t, m_tail.tau0)[0]
    hg90 = hg_basis(89, m_tail.t - m_tail.t_delay, m_tail.tau0)
    _, Ar90 = m_tail.propagate_batch(Ap0, hg90, 1.60)
    eta90 = np.sum(np.abs(Ar90)**2, axis=1) * m_tail.dt
    js = np.arange(20, 85)
    slope, _ = np.polyfit(np.log(js), np.log(eta90[js]), 1)
    assert abs(slope - (-1.5)) < 0.04
    print(f"  HG tail exponent at gt=1.60 (j=20..84): {slope:.4f} (analytical theory: -1.5000)")

    m = UnitaryQPG(L=3.0, dnu_pm_ghz=583.0, phi_pm_deg=-3.0, gvd=GVD_FAB, Nz=80, Nt=768, Tmax=12.0)
    for gt, lbl in [(0.90, "3.5 mW"), (3.00, "high gain")]:
        M_u, M_b = np.zeros((5, 5)), np.zeros((5, 5))
        Sig_u, Sig_b = np.zeros(5), np.zeros(5)
        for i in range(5):
            r = m.eval_full(i, gt, N_hg=5, do_svd=False)
            M_u[i], M_b[i] = r['eta_hg'], r['eta_box']
            Sig_u[i], Sig_b[i] = r['Sigma_inf'], r['Sigma_box']
        S_col5 = np.array([M_u[i, i] / M_u[i].sum() for i in range(5)])
        S_colinf = np.array([M_u[i, i] / Sig_u[i] for i in range(5)])
        Sb_colinf = np.array([M_b[i, i] / Sig_b[i] for i in range(5)])
        Sb_row5 = np.array([M_b[j, j] / M_b[:, j].sum() for j in range(5)])
        print(f"  5-mode Fab-Meas Uniform at gt={gt:.2f} ({lbl}):")
        print(f"    Unfilt S_col(5) mean={S_col5.mean()*100:.2f}% vs S_col(inf) mean={S_colinf.mean()*100:.2f}% (bias={(S_col5.mean()-S_colinf.mean())*100:+.2f} pp)")
        print(f"    Box0.1 S_col(inf): {np.round(Sb_colinf*100, 2)} (mean={Sb_colinf.mean()*100:.2f}%)")
        print(f"    Box0.1 S_row(5)  : {np.round(Sb_row5*100, 2)} (mean={Sb_row5.mean()*100:.2f}%)")
        if gt == 0.90:
            assert abs(Sb_colinf.mean() - 0.982) < 0.005 and abs(S_colinf.mean() - 0.601) < 0.006
        else:
            assert Sb_row5[0] > 0.93 and Sb_colinf[0] < 0.26 and (Sb_row5[0] - Sb_colinf[0]) > 0.68


def check_5_pump_weighting_both_orientations_and_selectivity():
    print("\n[CHECK 5] Pump-Spectrum Weighting of Fig. 4(b), Both Orientations in Fig. 6, & Updated Selectivity")
    db1_583 = SINC_FWHM_CONST / (3.0 * 0.583)

    # 5a. Quantify pump-spectrum weighting across Fig. 4(b) lobes (3.0 THz Ti:Sapph FWHM from Sec. 3.2)
    lobes = [("L2", 533.52), ("L1", 534.42), ("MAIN", 536.06), ("R1", 537.06), ("R2", 537.91), ("R3", 538.92)]
    wg_lobes = {n: float(W_gauss(f, NU_MAIN_EXP, 3.0)) for n, f in lobes}
    ws_lobes = {n: float(W_sech2(f, NU_MAIN_EXP, 3.0)) for n, f in lobes}
    edge_amp_g = 1.0 / float(W_gauss(NU_MAIN_EXP + 4.0, NU_MAIN_EXP, 3.0))
    edge_amp_s = 1.0 / float(W_sech2(NU_MAIN_EXP + 4.0, NU_MAIN_EXP, 3.0))
    assert edge_amp_g > 130.0 and edge_amp_s > 25.0
    print("  Pump-spectrum weighting W_p(nu) for 3.0 THz FWHM centered at main peak (536.06 THz):")
    print("    Gauss 3.0 THz:", ", ".join(f"{n}={wg_lobes[n]:.3f}" for n, _ in lobes), f"| edge noise amp at +/-4 THz: {edge_amp_g:.1f}x")
    print("    sech2 3.0 THz:", ", ".join(f"{n}={ws_lobes[n]:.3f}" for n, _ in lobes), f"| edge noise amp at +/-4 THz: {edge_amp_s:.1f}x")

    # 5b. Verify unweighted & pump-weighted Fig. 4(b) reconstructions
    z_pm = np.linspace(0.0, 3.0, 160)
    W_g30 = W_gauss(NU_FIG4B, NU_MAIN_EXP, 3.0)
    W_s30 = W_sech2(NU_FIG4B, NU_MAIN_EXP, 3.0)
    W_g30_sh = W_gauss(NU_FIG4B, 536.55, 3.0)
    m_main = (NU_FIG4B >= 535.4) & (NU_FIG4B <= 536.5)

    def eval_f4_fit(phi_vals, nu_ref, W_arr):
        ph = 2.0 * np.pi * db1_583 * (NU_FIG4B[:, None] - nu_ref) * z_pm[None, :] + phi_vals[None, :]
        I_pm = np.abs(np.mean(np.exp(1j * ph), axis=1))**2
        I_w = W_arr * I_pm
        c_opt = float(np.dot(I_w, I_FIG4B) / (np.dot(I_w, I_w) + 1e-30))
        rmse = float(np.sqrt(np.mean((c_opt * I_w - I_FIG4B)**2)))
        if np.allclose(W_arr, 1.0):
            rmse_pk = float(np.sqrt(np.mean((I_pm / np.max(I_pm) - I_FIG4B)**2)))
        else:
            rmse_pk = rmse
        dmax = float(np.max(np.abs(np.gradient(phi_vals, z_pm))))
        return rmse_pk, float(np.max(I_pm[m_main])), float(np.max(I_pm)), dmax

    phi_unw_f4 = phi_f4_unw_fn(z_pm, db1_583, False)
    r_unw_f4 = eval_f4_fit(phi_unw_f4, NU_MAIN_F4_UNW, np.ones_like(NU_FIG4B))
    z_gs, phi_gs_A, phi_gs_B, rmse_gs, pk_gs = gerchberg_saxton_unw(db1_583, L=3.0)
    dmax_gs = float(np.max(np.abs(np.gradient(phi_gs_A, z_gs))))

    phi_pw_g = phi_pw_f4_fn(z_pm, db1_583, PW_F4_GAUSS30_PARAMS, NU_PK_PW_GAUSS30, False)
    r_pw_g = eval_f4_fit(phi_pw_g, NU_PK_PW_GAUSS30, W_g30)
    phi_pw_s = phi_pw_f4_fn(z_pm, db1_583, PW_F4_SECH30_PARAMS, NU_PK_PW_SECH30, False)
    r_pw_s = eval_f4_fit(phi_pw_s, NU_PK_PW_SECH30, W_s30)
    phi_pw_sh = phi_pw_f4_fn(z_pm, db1_583, PW_F4_GAUSS30_SHIFT_PARAMS, NU_PK_PW_SHIFT, False)
    r_pw_sh = eval_f4_fit(phi_pw_sh, NU_PK_PW_SHIFT, W_g30_sh)

    z_pwgs_g, phi_pwgs_gA, phi_pwgs_gB, rmse_pwgs_g, pkm_pwgs_g, pkg_pwgs_g, dmax_pwgs_g = gerchberg_saxton_pw(db1_583, W_g30, L=3.0)
    z_pwgs_s, phi_pwgs_sA, phi_pwgs_sB, rmse_pwgs_s, pkm_pwgs_s, pkg_pwgs_s, dmax_pwgs_s = gerchberg_saxton_pw(db1_583, W_s30, L=3.0)

    print("  Fig. 4(b) PMF reconstructions (unweighted vs pump-weighted forward fits):")
    print(f"    Unweighted Smooth-F4         : RMSE={r_unw_f4[0]:.4f}, |Phi(main)|^2={r_unw_f4[1]:.4f}, max|Phi|^2={r_unw_f4[2]:.4f}, max|dphi/dz|={r_unw_f4[3]:.2f} rad/mm")
    print(f"    Unweighted GS                : RMSE={rmse_gs:.4f}, |Phi(main)|^2={pk_gs:.4f}, max|Phi|^2={pk_gs:.4f}, max|dphi/dz|={dmax_gs:.2f} rad/mm")
    print(f"    PW-Smooth-F4 (Gauss 3.0 THz) : RMSE={r_pw_g[0]:.4f}, |Phi(main)|^2={r_pw_g[1]:.4f}, max|Phi|^2={r_pw_g[2]:.4f}, max|dphi/dz|={r_pw_g[3]:.2f} rad/mm")
    print(f"    PW-GS        (Gauss 3.0 THz) : RMSE={rmse_pwgs_g:.4f}, |Phi(main)|^2={pkm_pwgs_g:.4f}, max|Phi|^2={pkg_pwgs_g:.4f}, max|dphi/dz|={dmax_pwgs_g:.2f} rad/mm")
    print(f"    PW-Smooth-F4 (sech2 3.0 THz) : RMSE={r_pw_s[0]:.4f}, |Phi(main)|^2={r_pw_s[1]:.4f}, max|Phi|^2={r_pw_s[2]:.4f}, max|dphi/dz|={r_pw_s[3]:.2f} rad/mm")
    print(f"    PW-GS        (sech2 3.0 THz) : RMSE={rmse_pwgs_s:.4f}, |Phi(main)|^2={pkm_pwgs_s:.4f}, max|Phi|^2={pkg_pwgs_s:.4f}, max|dphi/dz|={dmax_pwgs_s:.2f} rad/mm")
    print(f"    PW-Smooth-F4 (G3.0, +0.5THz) : RMSE={r_pw_sh[0]:.4f}, |Phi(main)|^2={r_pw_sh[1]:.4f}, max|Phi|^2={r_pw_sh[2]:.4f}, max|dphi/dz|={r_pw_sh[3]:.2f} rad/mm")
    assert r_pw_g[0] < 0.060 and r_pw_s[0] < 0.060 and rmse_pwgs_g < 0.065 and rmse_pwgs_s < 0.065

    # 5c. Fig. 6 high-power comparison: ALL mechanisms & BOTH orientations A and B (alpha fitted ONLY on P <= 10 mW)
    low_m = P_EXP <= 10.5
    hi_m = P_EXP >= 15.5
    eta_to_i = np.interp(P_EXP, P_TO, ETA_TO)
    print(f"  Authors' TO curve (Fig. 6 blue): RMSE_all={np.sqrt(np.mean((eta_to_i-ETA_EXP)**2)):.5f}, RMSE_hi={np.sqrt(np.mean((eta_to_i[hi_m]-ETA_EXP[hi_m])**2)):.5f}, e(45)={eta_to_i[-1]:.4f} (exp={ETA_EXP[-1]:.4f})")

    cb_gs_A = lambda z: np.interp(z, z_gs, phi_gs_A)
    cb_gs_B = lambda z: np.interp(z, z_gs, phi_gs_B)
    cb_f4_A = lambda z: phi_f4_unw_fn(z, db1_583, False)
    cb_f4_B = lambda z: phi_f4_unw_fn(z, db1_583, True)
    cb_pwf4_gA = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_PARAMS, NU_PK_PW_GAUSS30, False)
    cb_pwf4_gB = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_PARAMS, NU_PK_PW_GAUSS30, True)
    cb_pwgs_gA = lambda z: np.interp(z, z_pwgs_g, phi_pwgs_gA)
    cb_pwgs_gB = lambda z: np.interp(z, z_pwgs_g, phi_pwgs_gB)
    cb_pwf4_sA = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_SECH30_PARAMS, NU_PK_PW_SECH30, False)
    cb_pwf4_sB = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_SECH30_PARAMS, NU_PK_PW_SECH30, True)
    cb_pwgs_sA = lambda z: np.interp(z, z_pwgs_s, phi_pwgs_sA)
    cb_pwgs_sB = lambda z: np.interp(z, z_pwgs_s, phi_pwgs_sB)
    cb_pwf4_shA = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_SHIFT_PARAMS, NU_PK_PW_SHIFT, False)
    cb_pwf4_shB = lambda z: phi_pw_f4_fn(z, db1_583, PW_F4_GAUSS30_SHIFT_PARAMS, NU_PK_PW_SHIFT, True)

    models = [
        ("Uniform Fab-Meas (-3deg, GVD)",       dict(phi_pm_deg=-3.0, Nz=110)),
        ("Uniform Fab-Sim (+2.29deg, GVD)",     dict(dnu_pm_ghz=605.0, phi_pm_deg=+2.29, Nz=110)),
        ("Uniform + Pump chirp +0.10 ps^2",     dict(phi_pm_deg=-3.0, pump_chirp_ps2=0.10, Nz=110)),
        ("Uniform + Kerr SPM/XPM (30%)",        dict(phi_pm_deg=-3.0, kerr_n2=1.8e-19, eta_cpl=0.30, Nz=110)),
        ("Uniform + Delay td = +0.08 ps",       dict(phi_pm_deg=-3.0, td_extra=0.08, Nz=110)),
        ("Unw GS orient A (GS-rev)",            dict(phi_pm_deg=-3.0, phi_z_fn=cb_gs_A, Nz=110)),
        ("Unw GS orient B (GS-fwd)",            dict(phi_pm_deg=-3.0, phi_z_fn=cb_gs_B, Nz=110)),
        ("Unw GS orient A + td=+0.05 ps",       dict(phi_pm_deg=-3.0, phi_z_fn=cb_gs_A, td_extra=0.05, Nz=110)),
        ("Unw Smooth-F4 orient A (fwd)",        dict(phi_pm_deg=-3.0, phi_z_fn=cb_f4_A, Nz=110)),
        ("Unw Smooth-F4 orient B (rev)",        dict(phi_pm_deg=-3.0, phi_z_fn=cb_f4_B, Nz=110)),
        ("Unw Smooth-F4 A + td=+0.05 ps",       dict(phi_pm_deg=-3.0, phi_z_fn=cb_f4_A, td_extra=0.05, Nz=110)),
        ("Unw Smooth-F4 B + Kerr (30%)",        dict(phi_pm_deg=-3.0, phi_z_fn=cb_f4_B, kerr_n2=1.8e-19, eta_cpl=0.30, Nz=110)),
        ("PW-F4 (Gauss 3.0) orient A",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_gA, Nz=160)),
        ("PW-F4 (Gauss 3.0) orient B",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_gB, Nz=160)),
        ("PW-F4 (Gauss 3.0) A + Kerr 30%",      dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_gA, kerr_n2=1.8e-19, eta_cpl=0.30, Nz=160)),
        ("PW-F4 (Gauss 3.0) B + Kerr 30%",      dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_gB, kerr_n2=1.8e-19, eta_cpl=0.30, Nz=160)),
        ("PW-GS (Gauss 3.0) orient A",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwgs_gA, Nz=160)),
        ("PW-GS (Gauss 3.0) orient B",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwgs_gB, Nz=160)),
        ("PW-F4 (sech2 3.0) orient A",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_sA, Nz=160)),
        ("PW-F4 (sech2 3.0) orient B",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_sB, Nz=160)),
        ("PW-GS (sech2 3.0) orient A",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwgs_sA, Nz=160)),
        ("PW-GS (sech2 3.0) orient B",          dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwgs_sB, Nz=160)),
        ("PW-F4 (G3.0, +0.5THz) orient A",      dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_shA, Nz=140)),
        ("PW-F4 (G3.0, +0.5THz) orient B",      dict(phi_pm_deg=-3.0, phi_z_fn=cb_pwf4_shB, Nz=140)),
    ]
    fit_tasks = []
    for lbl, kw in models:
        kw_b = dict(kw)
        pfn = kw_b.pop('phi_z_fn', None)
        nz_m = kw_b.get('Nz', 110)
        z_mid = (np.arange(nz_m) + 0.5) * (3.0 / nz_m)
        fit_tasks.append((lbl, kw_b, None if pfn is None else pfn(z_mid)))

    rmses, alphas = {}, {}
    with ProcessPoolExecutor(max_workers=8) as ex:
        for lbl, a_opt, ra, rh, e45 in ex.map(_fit_fig6_worker, fit_tasks):
            rmses[lbl] = (ra, rh, e45)
            alphas[lbl] = a_opt
            print(f"    {lbl:34s}: alpha={a_opt:.4f}, RMSE_all={ra:.5f}, RMSE_hi={rh:.5f}, e(45)={e45:.4f}")

    # Assert key diagnostic inequalities (including opposite-orientation failure & delay degeneracy!)
    assert rmses["Uniform + Pump chirp +0.10 ps^2"][1] > rmses["Uniform Fab-Meas (-3deg, GVD)"][1]
    assert rmses["Uniform + Kerr SPM/XPM (30%)"][1] > rmses["Uniform Fab-Meas (-3deg, GVD)"][1]
    assert abs(rmses["Uniform + Delay td = +0.08 ps"][1] - 0.0387) < 0.002
    assert abs(rmses["Unw GS orient A (GS-rev)"][1] - 0.0368) < 0.002
    assert abs(rmses["Unw GS orient B (GS-fwd)"][1] - 0.0762) < 0.002
    assert abs(rmses["Unw Smooth-F4 orient A (fwd)"][1] - 0.0429) < 0.002
    assert abs(rmses["Unw Smooth-F4 orient B (rev)"][1] - 0.0843) < 0.002
    assert rmses["PW-F4 (Gauss 3.0) orient B"][1] > rmses["PW-F4 (Gauss 3.0) orient A"][1]

    # 5d. Converged selectivity sensitivity across uniform, uniform+delay, unweighted, and pump-weighted profiles
    print("  Converged selectivity sensitivity (HG0 pump, pixel HS trace):")
    sel_specs = [
        ("Uniform (no Kerr)",         80,  0.0,  None,        alphas["Uniform Fab-Meas (-3deg, GVD)"],      0.0,  [45.0]),
        ("Uniform (Kerr 30%)",        80,  0.0,  None,        alphas["Uniform + Kerr SPM/XPM (30%)"],       0.30, [45.0]),
        ("Uniform (+0.08 ps delay)",  80,  0.08, None,        alphas["Uniform + Delay td = +0.08 ps"],      0.0,  [3.5, 15.0, 45.0]),
        ("Unw GS orient A",           110, 0.0,  cb_gs_A,     alphas["Unw GS orient A (GS-rev)"],           0.0,  [3.5, 15.0, 45.0]),
        ("Unw GS orient B",           110, 0.0,  cb_gs_B,     alphas["Unw GS orient B (GS-fwd)"],           0.0,  [45.0]),
        ("Unw Smooth-F4 orient A",    110, 0.0,  cb_f4_A,     alphas["Unw Smooth-F4 orient A (fwd)"],       0.0,  [3.5, 15.0, 45.0]),
        ("Unw Smooth-F4 orient B",    110, 0.0,  cb_f4_B,     alphas["Unw Smooth-F4 orient B (rev)"],       0.0,  [45.0]),
        ("Unw Smooth-F4 A (Kerr30)",  110, 0.0,  cb_f4_A,     alphas["Unw Smooth-F4 orient A (fwd)"],       0.30, [45.0]),
        ("Unw Smooth-F4 B (Kerr30)",  110, 0.0,  cb_f4_B,     alphas["Unw Smooth-F4 B + Kerr (30%)"],       0.30, [45.0]),
        ("PW-F4 (Gauss3.0) A",        160, 0.0,  cb_pwf4_gA,  alphas["PW-F4 (Gauss 3.0) orient A"],         0.0,  [3.5, 15.0, 45.0]),
        ("PW-F4 (Gauss3.0) B",        160, 0.0,  cb_pwf4_gB,  alphas["PW-F4 (Gauss 3.0) orient B"],         0.0,  [45.0]),
        ("PW-F4 (G3.0) A + Kerr30",   160, 0.0,  cb_pwf4_gA,  alphas["PW-F4 (Gauss 3.0) A + Kerr 30%"],     0.30, [45.0]),
        ("PW-F4 (G3.0) B + Kerr30",   160, 0.0,  cb_pwf4_gB,  alphas["PW-F4 (Gauss 3.0) B + Kerr 30%"],     0.30, [45.0]),
        ("PW-GS (Gauss3.0) A",        160, 0.0,  cb_pwgs_gA,  alphas["PW-GS (Gauss 3.0) orient A"],         0.0,  [3.5, 15.0, 45.0]),
        ("PW-GS (Gauss3.0) B",        160, 0.0,  cb_pwgs_gB,  alphas["PW-GS (Gauss 3.0) orient B"],         0.0,  [45.0]),
        ("PW-F4 (sech2 3.0) A",       160, 0.0,  cb_pwf4_sA,  alphas["PW-F4 (sech2 3.0) orient A"],         0.0,  [3.5, 15.0, 45.0]),
        ("PW-F4 (G3.0,+0.5THz) A",    140, 0.0,  cb_pwf4_shA, alphas["PW-F4 (G3.0, +0.5THz) orient A"],     0.0,  [3.5, 15.0, 45.0]),
    ]
    sel_tasks = []
    for lbl, nz_s, td_e, pfn, a_val, cpl, p_list in sel_specs:
        z_mid = (np.arange(nz_s) + 0.5) * (3.0 / nz_s)
        arr = None if pfn is None else pfn(z_mid)
        for P in p_list:
            sel_tasks.append((lbl, nz_s, td_e, arr, a_val, cpl, P))

    with ProcessPoolExecutor(max_workers=8) as ex:
        for lbl, P, e0, s5, si, so, sig_inf, bx in ex.map(_eval_sel_worker, sel_tasks):
            print(f"    {lbl:25s} P={P:4.1f} mW: eta0={e0*100:5.2f}%, S0(5)={s5*100:5.2f}%, S0(inf)={si*100:5.2f}%, S_opt={so*100:5.2f}%, Sig={sig_inf:.3f}, Box0.1={bx*100:5.2f}%")
            if lbl.startswith("Unw "):
                if P == 3.5:
                    assert 0.29 < si < 0.33 and bx > 0.985
                if P == 45.0:
                    assert 0.13 < si < 0.17 and 0.18 < so < 0.21
            elif lbl.startswith("PW-F4 (Gauss3.0)") or lbl.startswith("PW-F4 (G3.0) ") or lbl.startswith("PW-F4 (sech2"):
                if P == 3.5:
                    assert 0.20 < si < 0.25 and bx > 0.985
                if P == 45.0:
                    assert 0.09 < si < 0.13 and 0.13 < so < 0.16
            elif lbl.startswith("PW-GS (Gauss3.0)"):
                if P == 3.5:
                    assert 0.14 < si < 0.18 and bx > 0.980
                if P == 45.0:
                    assert 0.06 < si < 0.10 and 0.11 < so < 0.13
            elif lbl == "Uniform (+0.08 ps delay)" and P == 45.0:
                assert 0.39 < si < 0.43 and 0.46 < so < 0.50


def main():
    t0 = time.time()
    print("=" * 80)
    print("PC-006942 Verification Suite (Rev. 1): High-Conversion Selectivity of TFLN QPG")
    print("=" * 80)
    check_1_analytical_ssvm()
    check_2_unitarity_parseval_and_reciprocity()
    check_3_tfln_models_tilt_gvd_and_delay()
    check_4_tail_scaling_and_5mode_asymmetry()
    check_5_pump_weighting_both_orientations_and_selectivity()
    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL VERIFICATION CHECKS PASSED (runtime = {dt:.2f} s)")
    print("=" * 80)


if __name__ == "__main__":
    main()
