#!/usr/bin/env python3
"""
Self-contained verification script for PC-002749 (PC-2749):
"Mechanism of higher-temperature enhancement of spatial density modulation in a dipolar supersolid"

Reproduces and checks every quantitative claim in SOLUTION.md across 6 modules on Sohmen et al.
(PRL 126, 233401, 2021)'s exact 164Dy trap omega_{x,y,z} = 2*pi*(36, 88, 141) Hz:
  Module 0: Exact analytical & numerical benchmarks (Robinson polylog g_{3/2}, dE_th/dn = H_th,
            isolated 2x-padded dipolar oblate-Gaussian energy, T-interpolated H_th accuracy,
            and 1390-mode Rayleigh-Jeans HO-SPGPE equipartition)
  Module 1: Pillar 1 — Isolated-trap 3D TeGPE along Sohmen Fig. 4, T=0 reference, full a_s-conditionality
            sweep across 85(5) a0 at physical a_dd = 130.78 a0 (showing 90-110% holds only near fitted
            a_s = 89.6 +/- 0.5 a0), 3 published H_th prescriptions, explicit periodic-box vs isolated and
            epsilon_dd/Q_5 controls for Decay #21 & #22, equilibrium hysteresis, and live L_3 regression
  Module 2: Pillar 2 — Self-consistent 3D HFB with macroscopic trapped thermal cloud (4-level hierarchy:
            tegpe_kck -> tegpe_trapped -> full_hfb_contact -> full_hfb + N_th=80k + in-situ masking)
            plus HFB a_s-conditionality check at a_dd = 130.78 a0 (a_s = 85.0 vs 89.58 a0)
  Module 3: Pillar 3 — 3D trapped HO-Galerkin BdG excitation spectrum (Kohn dipole mode, f-sum rule,
            roton softening omega_rot(T), even/odd Higgs-Goldstone split, Debye-Waller attenuation,
            pre-transition thermal roton contrast M_fluc at Birth #5/#6, low-k Bogoliubov occupation)
  Module 4: Pillar 4 — Nyquist-stable real-time 3D lossy TeGPE decay (conservative, undamped & damped
            exact Sohmen L_3, 14x upper-bound L_3) + 3D HO-SPGPE C-region vs I-region equilibrium AND
            multi-seed time-dependent fast-ramp (ramping T(t): 148->112 nK and mu(t): -1.0->+6.8 E_0)
  Module 5: Pillar 5 — Exact ballistic 2D TOF bimodal-fit N_c subtraction bias (self-consistent 3D HFB
            thermal cloud at Birth #9 vs Death #23, 26 ms vs 35 ms invariance, t_h=1 ms unsaturated sign flip)

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network access. Zero external files. Deterministic.
"""
import os

# Prevent BLAS/OpenMP thread oversubscription inside multiprocessing workers (ensures fast & deterministic 1-thread BLAS per worker)
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import time
import math
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft
from scipy.integrate import quad
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.linalg import eigh
from scipy.optimize import least_squares
from scipy.special import spence

# =============================================================================
# Physical constants & Sohmen et al. (PRL 126, 233401, 2021) exact 164Dy setup
# =============================================================================
HBAR = 1.054571817e-34
KB = 1.380649e-23
AMU = 1.66053906660e-27
A0 = 5.29177210903e-11
MU0 = 4.0 * np.pi * 1e-7
MUB = 9.2740100783e-24

MASS_DY = 163.9291748 * AMU
MU_DY = 9.93 * MUB
ADD_164DY_A0 = (MU0 * MU_DY**2 * MASS_DY / (12.0 * np.pi * HBAR**2)) / A0  # 130.78 a0
# Sanchez-Baena et al. (Nat. Commun. 14, 1868, 2023) baseline parameters: a_s = 4.7 nm = 88.82 a0, eps_dd = 1.460
AS_SB23 = 88.82
ADD_SB23 = 129.67

# Trap frequencies: dipoles along z (141 Hz), modulation along x (36 Hz)
FX, FY, FZ = 36.0, 88.0, 141.0
WX, WY, WZ = 2.0 * np.pi * FX, 2.0 * np.pi * FY, 2.0 * np.pi * FZ
WBAR = (WX * WY * WZ) ** (1.0 / 3.0)

# Dimensionless solver units: L0 = 1 um, E0 = hbar * w_z
L0 = 1.0e-6
E0 = HBAR * WZ
NK_PER_E0 = (E0 / KB) * 1e9  # 6.76693 nK

# Digitized Sohmen et al. (2021) Fig. 4 dataset (extracted from vector PDF Fig4_newversion_v11p0.pdf
# of arXiv:2101.06975, cross-checked with Sanchez-Baena et al. 2023 arXiv:2209.00335 Fig. 1b):
# Tuple format: (t_h_s, M_exp, sig_M, Nc, T_nK)
SOHMEN_FIG4 = {
    5:  (0.100, 0.1018, 0.0085,  5997, 122.7),
    6:  (0.125, 0.1199, 0.0072,  7522, 116.5),
    7:  (0.150, 0.2150, 0.0116,  8873, 117.9),
    8:  (0.175, 0.2306, 0.0099, 10068, 117.7),
    9:  (0.200, 0.3563, 0.0143, 11121, 112.0),  # Birth dashed line
    15: (0.600, 0.4294, 0.0229, 17018,  96.9),  # Peak Nc
    19: (1.000, 0.5545, 0.0323, 16063,  87.6),
    20: (1.500, 0.2514, 0.0163, 14423,  81.7),
    21: (2.000, 0.1876, 0.0145, 13392,  76.6),  # SB23 Fig. 3 point
    22: (3.000, 0.0028, 0.0084, 12164,  69.6),
    23: (4.000, 0.0000, 0.0000, 11218,  68.5),  # Death dashed line
    24: (6.000, 0.0092, 0.0067,  9571,  65.4),
    25: (8.000, 0.0051, 0.0043,  8167,  65.0),
    26: (10.00, 0.0000, 0.0000,  6968,  63.1),
}


# =============================================================================
# Core mathematical utilities & 3D isolated dipolar solver
# =============================================================================
def Q5_exact(eps_dd):
    """Real part of Lima & Pelster (2011) Q_5(eps_dd)."""
    u = np.linspace(0.0, 1.0, 4001)
    val = 1.0 - eps_dd + 3.0 * eps_dd * u**2
    return float(np.trapezoid(np.where(val > 0.0, np.maximum(val, 0.0) ** 2.5, 0.0), u))


def polylog_32(z):
    """Bose function g_{3/2}(z) accurate to < 6e-11 on [0, 1] via direct series + Robinson expansion."""
    z = np.asarray(z, dtype=np.float64)
    z_clip = np.clip(z, 0.0, 1.0)
    out = np.zeros_like(z_clip)
    lo = z_clip <= 0.85
    if np.any(lo):
        zl = z_clip[lo]
        s = np.zeros_like(zl)
        zp = zl.copy()
        for k in range(1, 125):
            s += zp * (k ** (-1.5))
            zp *= zl
        out[lo] = s
    hi = ~lo
    if np.any(hi):
        a = -np.log(np.minimum(z_clip[hi], 1.0))
        out[hi] = (
            2.6123753486854883
            - 2.0 * np.sqrt(np.pi * a)
            + 1.4603545088095866 * a
            - 0.2078862249773545 * (a**2) / 2.0
            + 0.0254852018898330 * (a**3) / 6.0
            + 0.0085169287778503 * (a**4) / 24.0
            - 0.0044410113354794 * (a**5) / 120.0
        )
    return out


def polylog_2(z):
    """Machine-precision dilogarithm g_2(z) = Li_2(z) = spence(1 - z)."""
    return spence(1.0 - np.clip(np.asarray(z, dtype=np.float64), 0.0, 1.0))


class HthModel:
    """Monotone PCHIP spline for H_th(n; T) with exact piecewise degree-5 antiderivative E_th(n)."""

    def __init__(self, a_s_a0, a_dd_a0, T_nK, mode="sb_box", kz_cut_inv_um=2 * np.pi / 3.0, krho_cut_inv_um=2 * np.pi / 5.0):
        self.a_s = a_s_a0 * A0
        self.a_dd = a_dd_a0 * A0
        self.T_nK = float(T_nK)
        self.mode = mode
        if T_nK <= 0.0:
            self.zero = True
            return
        self.zero = False
        s_grid = np.concatenate([[0.0], np.geomspace(1e7, np.sqrt(2e22), 110)])
        n_grid = s_grid**2
        if mode == "sb_box":
            H_vals = np.maximum(self._eval_sb_box(n_grid, kz_cut_inv_um * 1e6, krho_cut_inv_um * 1e6), 0.0)
        elif mode == "kck_extrap":
            H_vals = np.maximum(self._eval_kck_extrap(n_grid), 0.0)
        elif mode == "aybar_exact":
            H_vals = np.maximum(self._eval_aybar_exact(n_grid), 0.0)
        else:
            raise ValueError(mode)
        self.s_grid = s_grid
        self.n_max = n_grid[-1]
        self.H_sp = PchipInterpolator(s_grid, H_vals, extrapolate=True)
        self.c = self.H_sp.c
        E_knots = np.zeros_like(s_grid)
        for i in range(len(s_grid) - 1):
            si = s_grid[i]
            ds = s_grid[i + 1] - si
            c3, c2, c1, c0 = self.c[:, i]
            dE = (
                2 * si * (c3 / 4 * ds**4 + c2 / 3 * ds**3 + c1 / 2 * ds**2 + c0 * ds)
                + 2 * (c3 / 5 * ds**5 + c2 / 4 * ds**4 + c1 / 3 * ds**3 + c0 / 2 * ds**2)
            )
            E_knots[i + 1] = E_knots[i] + dE
        self.E_knots = E_knots

    def _eval_sb_box(self, n_grid, kzc, krc):
        g = 4.0 * np.pi * HBAR**2 * self.a_s / MASS_DY
        edd = self.a_dd / self.a_s
        kBT = KB * self.T_nK * 1e-9
        k_T = np.sqrt(2.0 * MASS_DY * kBT) / HBAR
        kmax = max(12.0 * k_T, 35e6)
        sz = np.linspace(0.0, np.arcsinh((kmax - kzc) / k_T), 100)
        sr = np.linspace(0.0, np.arcsinh((kmax - krc) / k_T), 100)
        kz = kzc + k_T * np.sinh(sz)
        kr = krc + k_T * np.sinh(sr)
        wz = np.ones_like(sz) * (sz[1] - sz[0]); wz[0] *= 0.5; wz[-1] *= 0.5; wz *= k_T * np.cosh(sz)
        wr = np.ones_like(sr) * (sr[1] - sr[0]); wr[0] *= 0.5; wr[-1] *= 0.5; wr *= k_T * np.cosh(sr)
        KZ, KR = np.meshgrid(kz, kr, indexing="ij")
        K2 = KZ**2 + KR**2
        Vk = g * (1.0 + edd * (3.0 * KZ**2 / K2 - 1.0))
        tau = HBAR**2 * K2 / (2.0 * MASS_DY)
        W2D = np.outer(wz, wr * kr) / (2.0 * np.pi**2)
        out = np.zeros_like(n_grid)
        for i, n in enumerate(n_grid):
            arg = tau * (tau + 2.0 * n * Vk)
            valid = arg > (1e-12 * kBT**2)
            eps = np.sqrt(np.where(valid, arg, 1.0))
            x = np.where(valid, eps / kBT, 100.0)
            fB = np.where(valid & (x < 60.0), 1.0 / np.expm1(np.minimum(x, 60.0)), 0.0)
            out[i] = np.sum(W2D * np.where(valid, Vk * fB * tau / eps, 0.0))
        return out

    def _eval_kck_extrap(self, n_grid):
        a_samps = np.array([1.02, 1.08, 1.15, 1.25, 1.38]) * self.a_dd
        kBT = KB * self.T_nK * 1e-9
        k_T = np.sqrt(2.0 * MASS_DY * kBT) / HBAR
        up, uw = np.polynomial.legendre.leggauss(32)
        u, wu = 0.5 * (up + 1.0), 0.5 * uw
        sk = np.linspace(1e-5, np.arcsinh(12.0), 130)
        k = k_T * np.sinh(sk)
        wk = np.ones_like(sk) * (sk[1] - sk[0]); wk[0] *= 0.5; wk[-1] *= 0.5; wk *= k_T * np.cosh(sk)
        K, U = np.meshgrid(k, u, indexing="ij")
        W2D = np.outer(wk * k**2, wu) / (2.0 * np.pi**2)
        tau = HBAR**2 * K**2 / (2.0 * MASS_DY)
        vals = np.zeros((len(a_samps), len(n_grid)))
        for ia, av in enumerate(a_samps):
            ga = 4.0 * np.pi * HBAR**2 * av / MASS_DY
            Vk = ga * (1.0 + (self.a_dd / av) * (3.0 * U**2 - 1.0))
            for j, n in enumerate(n_grid):
                eps = np.sqrt(tau * (tau + 2.0 * n * Vk))
                x = eps / kBT
                fB = np.where(x < 60.0, 1.0 / np.expm1(np.minimum(x, 60.0)), 0.0)
                vals[ia, j] = np.sum(W2D * Vk * fB * tau / eps)
        V = np.vander(a_samps / A0, 3)
        w_ex = np.array([(self.a_s / A0) ** 2, self.a_s / A0, 1.0]) @ np.linalg.pinv(V)
        return w_ex @ vals

    def _eval_aybar_exact(self, n_grid):
        g = 4.0 * np.pi * HBAR**2 * self.a_s / MASS_DY
        edd = self.a_dd / self.a_s
        kBT = KB * self.T_nK * 1e-9
        k_T = np.sqrt(2.0 * MASS_DY * kBT) / HBAR
        lam_dB = np.sqrt(2.0 * np.pi * HBAR**2 / (MASS_DY * kBT))
        up, uw = np.polynomial.legendre.leggauss(32)
        u, wu = 0.5 * (up + 1.0), 0.5 * uw
        out = np.zeros_like(n_grid)
        out[0] = g * 2.6123753486854883 / lam_dB**3
        for i, n in enumerate(n_grid):
            if n <= 0.0:
                continue
            kc = np.pi / (2.0 * (HBAR / np.sqrt(2.0 * MASS_DY * g * n)))
            kmax = max(12.0 * k_T, kc + 12.0 * k_T)
            sk = np.linspace(0.0, np.arcsinh((kmax - kc) / k_T), 120)
            k = kc + k_T * np.sinh(sk)
            wk = np.ones_like(sk) * (sk[1] - sk[0]); wk[0] *= 0.5; wk[-1] *= 0.5; wk *= k_T * np.cosh(sk)
            K, U = np.meshgrid(k, u, indexing="ij")
            W2D = np.outer(wk * k**2, wu) / (2.0 * np.pi**2)
            Vk = g * (1.0 + edd * (3.0 * U**2 - 1.0))
            tau = HBAR**2 * K**2 / (2.0 * MASS_DY)
            arg = tau * (tau + 2.0 * n * Vk)
            valid = arg > (1e-12 * kBT**2)
            eps = np.sqrt(np.where(valid, arg, 1.0))
            x = np.where(valid, eps / kBT, 100.0)
            fB = np.where(valid & (x < 60.0), 1.0 / np.expm1(np.minimum(x, 60.0)), 0.0)
            out[i] = np.sum(W2D * np.where(valid, Vk * fB * tau / eps, 0.0))
        return out

    def H(self, n):
        if self.zero:
            return np.zeros_like(n, dtype=np.float64)
        return self.H_sp(np.sqrt(np.clip(n, 0.0, self.n_max)))

    def E(self, n):
        if self.zero:
            return np.zeros_like(n, dtype=np.float64)
        s = np.sqrt(np.clip(n, 0.0, self.n_max))
        idx = np.clip(np.searchsorted(self.s_grid, s, side="right") - 1, 0, len(self.s_grid) - 2)
        si = self.s_grid[idx]
        ds = s - si
        c3, c2, c1, c0 = self.c[0, idx], self.c[1, idx], self.c[2, idx], self.c[3, idx]
        dE = (
            2 * si * (c3 / 4 * ds**4 + c2 / 3 * ds**3 + c1 / 2 * ds**2 + c0 * ds)
            + 2 * (c3 / 5 * ds**5 + c2 / 4 * ds**4 + c1 / 3 * ds**3 + c0 / 2 * ds**2)
        )
        return self.E_knots[idx] + dE


class InterpHthT:
    """Smooth T^{3/2}-linear interpolation of H_th(n; T) with fast dense s-LUT for evaporative ramps."""

    def __init__(self, a_s_a0, a_dd_a0, T_knots, mode="sb_box"):
        self.T_knots = np.asarray(T_knots, dtype=np.float64)
        self.T32 = self.T_knots ** 1.5
        self.models = [HthModel(a_s_a0, a_dd_a0, float(T), mode=mode) for T in self.T_knots]
        self.s_lut = np.linspace(0.0, np.sqrt(1.0e22), 8001)
        n_lut = self.s_lut ** 2
        self.H_luts = np.array([m.H(n_lut) / E0 for m in self.models])

    def H(self, n_SI, T_nK):
        if T_nK <= self.T_knots[0]:
            return self.models[0].H(n_SI)
        if T_nK >= self.T_knots[-1]:
            return self.models[-1].H(n_SI)
        i = int(np.searchsorted(self.T_knots, T_nK)) - 1
        w = (T_nK ** 1.5 - self.T32[i]) / (self.T32[i + 1] - self.T32[i])
        return (1.0 - w) * self.models[i].H(n_SI) + w * self.models[i + 1].H(n_SI)

    def get_lut_E0(self, T_nK):
        if T_nK <= self.T_knots[0]:
            return self.H_luts[0]
        if T_nK >= self.T_knots[-1]:
            return self.H_luts[-1]
        i = int(np.searchsorted(self.T_knots, T_nK)) - 1
        w = (T_nK ** 1.5 - self.T32[i]) / (self.T32[i + 1] - self.T32[i])
        return (1.0 - w) * self.H_luts[i] + w * self.H_luts[i + 1]


_KERNEL_MEM = {}
_P2_SEED_MEM = {}
_HTH_RAMP_888 = None


def build_isolated_dipolar_unit_k(Nx, Ny, Nz, dx, dy, dz):
    """Aliasing-free 2x zero-padded 3D dipolar kernel via Ronen spherical cutoff on non-aliased auxiliary box."""
    key = (Nx, Ny, Nz, round(dx, 6), round(dy, 6), round(dz, 6))
    if key in _KERNEL_MEM:
        return _KERNEL_MEM[key]
    Lx, Ly, Lz = Nx * dx, Ny * dy, Nz * dz
    Rc = np.sqrt(Lx**2 + Ly**2 + Lz**2) + 0.5
    Mx = fft.next_fast_len(int(np.ceil(max(2 * Nx, 2.05 * Rc / dx))))
    My = fft.next_fast_len(int(np.ceil(max(2 * Ny, 2.05 * Rc / dy))))
    Mz = fft.next_fast_len(int(np.ceil(max(2 * Nz, 2.05 * Rc / dz))))
    kx = 2 * np.pi * fft.fftfreq(Mx, d=dx)
    ky = 2 * np.pi * fft.fftfreq(My, d=dy)
    kz = 2 * np.pi * fft.rfftfreq(Mz, d=dz)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    kR = np.sqrt(K2) * Rc
    with np.errstate(divide="ignore", invalid="ignore"):
        cos2 = np.where(K2 > 0, KZ**2 / K2, 1.0 / 3.0)
        fac = np.where(kR > 1e-4, 1.0 + 3.0 * np.cos(kR) / (kR**2) - 3.0 * np.sin(kR) / (kR**3), 0.0)
    Uk_aux = (3.0 * cos2 - 1.0) * fac
    Uk_aux[0, 0, 0] = 0.0
    Ur_aux = fft.irfftn(Uk_aux, s=(Mx, My, Mz), workers=1)

    def crop(arr, N_out, ax):
        h = N_out // 2
        s1 = [slice(None)] * 3; s1[ax] = slice(0, h)
        s2 = [slice(None)] * 3; s2[ax] = slice(arr.shape[ax] - h, arr.shape[ax])
        return np.concatenate([arr[tuple(s1)], arr[tuple(s2)]], axis=ax)

    Ur_pad = crop(crop(crop(Ur_aux, 2 * Nx, 0), 2 * Ny, 1), 2 * Nz, 2)
    U_unit = np.real(fft.rfftn(Ur_pad, workers=1))
    _KERNEL_MEM[key] = U_unit
    return U_unit


class Dipolar3D:
    def __init__(self, Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0,
                 a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True, q5_approx=False):
        self.Nx, self.Ny, self.Nz = Nx, Ny, Nz
        self.shape = (Nx, Ny, Nz)
        self.isolated = isolated
        self.a_s_a0, self.a_dd_a0 = a_s_a0, a_dd_a0
        self.a_s, self.a_dd = a_s_a0 * A0, a_dd_a0 * A0
        self.eps_dd = self.a_dd / self.a_s
        g_SI = 4.0 * np.pi * HBAR**2 * self.a_s / MASS_DY
        g_dd_SI = 4.0 * np.pi * HBAR**2 * self.a_dd / MASS_DY
        q5_val = (1.0 + 1.5 * self.eps_dd**2) if q5_approx else Q5_exact(self.eps_dd)
        gqu_SI = (32.0 / 3.0) * g_SI * np.sqrt(self.a_s**3 / np.pi) * q5_val
        self.g = g_SI / (E0 * L0**3)
        self.g_dd = g_dd_SI / (E0 * L0**3)
        self.gqu = gqu_SI / (E0 * L0**4.5)
        self.Lx, self.Ly, self.Lz = Lx_um, Ly_um, Lz_um
        self.dx, self.dy, self.dz = Lx_um / Nx, Ly_um / Ny, Lz_um / Nz
        self.dV = self.dx * self.dy * self.dz
        self.x = (np.arange(Nx) - Nx // 2) * self.dx
        self.y = (np.arange(Ny) - Ny // 2) * self.dy
        self.z = (np.arange(Nz) - Nz // 2) * self.dz
        X, Y, Z = np.meshgrid(self.x, self.y, self.z, indexing="ij")
        self.X, self.Y, self.Z = X, Y, Z
        c_trap = 0.5 * MASS_DY * L0**2 / E0
        self.V_trap = c_trap * (WX**2 * X**2 + WY**2 * Y**2 + WZ**2 * Z**2)
        kx = 2 * np.pi * fft.fftfreq(Nx, d=self.dx)
        ky = 2 * np.pi * fft.fftfreq(Ny, d=self.dy)
        kz = 2 * np.pi * fft.rfftfreq(Nz, d=self.dz)
        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
        self.K2 = KX**2 + KY**2 + KZ**2
        self.T_k = (HBAR**2 / (2.0 * MASS_DY * L0**2 * E0)) * self.K2
        if isolated:
            self.pad_shape = (2 * Nx, 2 * Ny, 2 * Nz)
            self.U_dd_pad_k = self.g_dd * build_isolated_dipolar_unit_k(Nx, Ny, Nz, self.dx, self.dy, self.dz)
            self._n_pad = np.zeros(self.pad_shape, dtype=np.float64)
        else:
            with np.errstate(divide="ignore", invalid="ignore"):
                cos2 = np.where(self.K2 > 0, KZ**2 / self.K2, 1.0 / 3.0)
            self.U_dd_k = self.g_dd * (3.0 * cos2 - 1.0)
            self.U_dd_k[0, 0, 0] = 0.0

    def dipolar_pot(self, n):
        if self.isolated:
            self._n_pad.fill(0.0)
            self._n_pad[: self.Nx, : self.Ny, : self.Nz] = n
            nk = fft.rfftn(self._n_pad, workers=1)
            phi = fft.irfftn(self.U_dd_pad_k * nk, s=self.pad_shape, workers=1, overwrite_x=True)
            return phi[: self.Nx, : self.Ny, : self.Nz].copy()
        return fft.irfftn(self.U_dd_k * fft.rfftn(n, workers=1), s=self.shape, workers=1, overwrite_x=True)

    def dipolar_pot_fast(self, n):
        """Algebraically exact pruned 3D FFT for 2x zero-padded dipolar convolution (skips empty zero-padded slices)."""
        if self.isolated:
            fz = fft.rfft(n, n=2 * self.Nz, axis=2, workers=1)
            fzy = fft.fft(fz, n=2 * self.Ny, axis=1, workers=1)
            fk = fft.fft(fzy, n=2 * self.Nx, axis=0, workers=1)
            fk *= self.U_dd_pad_k
            ix = fft.ifft(fk, axis=0, workers=1, overwrite_x=True)[: self.Nx]
            ixy = fft.ifft(ix, axis=1, workers=1, overwrite_x=True)[:, : self.Ny]
            return fft.irfft(ixy, n=2 * self.Nz, axis=2, workers=1, overwrite_x=True)[:, :, : self.Nz]
        return fft.irfftn(self.U_dd_k * fft.rfftn(n, workers=1), s=self.shape, workers=1, overwrite_x=True)

    def energy_and_grad(self, psi, Hth_model=None, V_ext_extra=None):
        n = psi**2
        Tpsi = fft.irfftn(self.T_k * fft.rfftn(psi, workers=1), s=self.shape, workers=1, overwrite_x=True)
        Phi_dd = self.dipolar_pot(n)
        n15 = n * np.sqrt(n)
        F = (
            np.sum(psi * Tpsi)
            + np.sum(self.V_trap * n)
            + 0.5 * np.sum((self.g * n + Phi_dd) * n)
            + 0.4 * self.gqu * np.sum(n15 * n)
        ) * self.dV
        V_eff = self.V_trap + self.g * n + Phi_dd + self.gqu * n15
        if Hth_model is not None and not Hth_model.zero:
            n_SI = n * 1e18
            F += np.sum(Hth_model.E(n_SI)) * (L0**3 / E0) * self.dV
            V_eff = V_eff + Hth_model.H(n_SI) / E0
        if V_ext_extra is not None:
            F += np.sum(V_ext_extra * n) * self.dV
            V_eff = V_eff + V_ext_extra
        return float(F), Tpsi + V_eff * psi

    def solve_ground_state(self, Nc, Hth_model=None, V_ext_extra=None, psi0=None,
                           seed_mod=0.05, seed_phase=0.0, maxiter=280, tol=1e-6):
        if psi0 is None:
            psi = np.exp(-0.5 * (self.X**2 / 3.2**2 + self.Y**2 / 1.0**2 + self.Z**2 / 0.8**2))
            if seed_mod != 0.0:
                psi *= 1.0 + seed_mod * np.cos(2 * np.pi * self.X / 3.0 + seed_phase)
        else:
            psi = psi0.copy()
        psi *= np.sqrt(Nc / (np.sum(psi**2) * self.dV))
        P_inv = 1.0 / (1.0 + 0.5 * self.T_k)
        F, Hpsi = self.energy_and_grad(psi, Hth_model, V_ext_extra)
        mu = float(np.sum(psi * Hpsi) * self.dV / Nc)
        g_cur = Hpsi - mu * psi
        pg_cur = fft.irfftn(P_inv * fft.rfftn(g_cur, workers=1), s=self.shape, workers=1, overwrite_x=True)
        pg_cur -= (np.sum(psi * pg_cur) * self.dV / Nc) * psi
        d = -pg_cur
        g_pg_prev = float(np.sum(g_cur * pg_cur) * self.dV)
        alpha = 0.25
        for _ in range(maxiter):
            res = float(np.sqrt(np.sum(g_cur**2) * self.dV / Nc))
            if res < tol:
                break
            d_norm = float(np.sqrt(np.sum(d**2) * self.dV))
            if d_norm < 1e-16:
                break
            d_hat = d * (np.sqrt(Nc) / d_norm)
            slope = float(2.0 * np.sum(g_cur * d_hat) * self.dV)
            if slope >= 0.0:
                d = -pg_cur
                d_norm = float(np.sqrt(np.sum(d**2) * self.dV))
                d_hat = d * (np.sqrt(Nc) / d_norm)
                slope = float(2.0 * np.sum(g_cur * d_hat) * self.dV)
            th = min(alpha * d_norm / np.sqrt(Nc), 0.35)
            accepted = False
            for _ in range(12):
                psi_try = np.cos(th) * psi + np.sin(th) * d_hat
                F_try, Hpsi_try = self.energy_and_grad(psi_try, Hth_model, V_ext_extra)
                if F_try <= F + 1e-4 * th * slope:
                    accepted = True
                    break
                th *= 0.45
            if not accepted:
                d = -pg_cur
                alpha *= 0.5
                if alpha < 1e-6:
                    break
                continue
            psi, F, Hpsi = psi_try, F_try, Hpsi_try
            mu = float(np.sum(psi * Hpsi) * self.dV / Nc)
            g_new = Hpsi - mu * psi
            pg_new = fft.irfftn(P_inv * fft.rfftn(g_new, workers=1), s=self.shape, workers=1, overwrite_x=True)
            pg_new -= (np.sum(psi * pg_new) * self.dV / Nc) * psi
            g_pg_new = float(np.sum(g_new * pg_new) * self.dV)
            y_pg = float(np.sum((g_new - g_cur) * pg_new) * self.dV)
            beta = max(0.0, y_pg / (g_pg_prev + 1e-30))
            d_t = d - (np.sum(psi * d) * self.dV / Nc) * psi
            d = -pg_new + beta * d_t
            g_cur, pg_cur, g_pg_prev = g_new, pg_new, g_pg_new
            alpha = min(0.8, 1.3 * th * np.sqrt(Nc) / (d_norm + 1e-30))
        res = float(np.sqrt(np.sum(g_cur**2) * self.dV / Nc))
        return psi, F, mu, res

    def axial_contrast(self, psi, psf_sigma_um=0.0):
        n = np.abs(psi) ** 2
        rho1d = np.sum(n, axis=(1, 2)) * self.dy * self.dz
        pad = 8 * self.Nx
        fk = np.abs(np.fft.rfft(rho1d, n=pad)) * self.dx
        ks = 2 * np.pi * np.fft.rfftfreq(pad, d=self.dx)
        if psf_sigma_um > 0.0:
            fk = fk * np.exp(-0.5 * (ks * psf_sigma_um) ** 2)
        f0 = float(fk[0])
        band = (ks >= 1.45) & (ks <= 2.65)
        b_fk, b_ks = fk[band], ks[band]
        loc = np.where((b_fk[1:-1] > b_fk[:-2]) & (b_fk[1:-1] >= b_fk[2:]))[0] + 1
        if len(loc) > 0:
            im = loc[np.argmax(b_fk[loc])]
            return float(b_fk[im] / f0), float(b_ks[im])
        i2 = np.argmin(np.abs(b_ks - 2.0))
        return float(b_fk[i2] / f0), float(b_ks[i2])


def ho_1d_basis(grid_um, omega_rad_s, n_max):
    l_ho = np.sqrt(HBAR / (MASS_DY * omega_rad_s)) * 1e6
    xi = grid_um / l_ho
    out = np.zeros((n_max + 1, len(grid_um)), dtype=np.float64)
    out[0] = np.exp(-0.25 * np.log(np.pi) - 0.5 * np.log(l_ho) - 0.5 * xi**2)
    if n_max >= 1:
        out[1] = np.sqrt(2.0) * xi * out[0]
    for n in range(2, n_max + 1):
        out[n] = np.sqrt(2.0 / n) * xi * out[n - 1] - np.sqrt((n - 1.0) / n) * out[n - 2]
    return out


class HOProjector3D:
    def __init__(self, solver, E_cut_E0=11.0):
        rx, ry, rz = FX / FZ, FY / FZ, 1.0
        self.nx_m = int(np.floor(E_cut_E0 / rx))
        self.ny_m = int(np.floor(E_cut_E0 / ry))
        self.nz_m = int(np.floor(E_cut_E0 / rz))
        Bx = ho_1d_basis(solver.x, WX, self.nx_m) * np.sqrt(solver.dx)
        By = ho_1d_basis(solver.y, WY, self.ny_m) * np.sqrt(solver.dy)
        Bz = ho_1d_basis(solver.z, WZ, self.nz_m) * np.sqrt(solver.dz)
        self.Bx = np.ascontiguousarray(np.linalg.qr(Bx.T, mode="reduced")[0].T)
        self.By = np.ascontiguousarray(np.linalg.qr(By.T, mode="reduced")[0].T)
        self.Bz = np.ascontiguousarray(np.linalg.qr(Bz.T, mode="reduced")[0].T)
        nx_i = np.arange(self.nx_m + 1)[:, None, None]
        ny_i = np.arange(self.ny_m + 1)[None, :, None]
        nz_i = np.arange(self.nz_m + 1)[None, None, :]
        self.E_ho = (nx_i + 0.5) * rx + (ny_i + 0.5) * ry + (nz_i + 0.5) * rz
        self.mask = (self.E_ho <= E_cut_E0).astype(np.float64)
        self.n_modes = int(np.sum(self.mask))
        self.sqrt_dV = np.sqrt(solver.dV)
        self.Nx, self.Ny, self.Nz = solver.Nx, solver.Ny, solver.Nz
        self.mx, self.my, self.mz = self.Bx.shape[0], self.By.shape[0], self.Bz.shape[0]
        self.Bx_s = np.ascontiguousarray(self.Bx * self.sqrt_dV)
        self.BxT_s = np.ascontiguousarray(self.Bx.T / self.sqrt_dV)
        self.ByT = np.ascontiguousarray(self.By.T)
        self.BzT = np.ascontiguousarray(self.Bz.T)

    def to_ho(self, psi):
        p = np.ascontiguousarray(psi).view(np.float64).reshape(self.Nx, self.Ny * self.Nz * 2)
        t1 = (self.Bx_s @ p).reshape(self.mx, self.Ny, self.Nz * 2)
        t2 = np.matmul(self.By, t1).reshape(self.mx * self.my, self.Nz, 2)
        t3 = np.matmul(self.Bz, t2).reshape(self.mx, self.my, self.mz, 2)
        return t3.view(np.complex128).reshape(self.mx, self.my, self.mz)

    def from_ho(self, c):
        cv = np.ascontiguousarray(c * self.mask).view(np.float64).reshape(self.mx, self.my * self.mz * 2)
        t1 = (self.BxT_s @ cv).reshape(self.Nx, self.my, self.mz * 2)
        t2 = np.matmul(self.ByT, t1).reshape(self.Nx * self.Ny, self.mz, 2)
        t3 = np.matmul(self.BzT, t2).reshape(self.Nx, self.Ny, self.Nz, 2)
        return t3.view(np.complex128).reshape(self.Nx, self.Ny, self.Nz)


# =============================================================================
# Worker functions (top-level for pickle / fork compatibility)
# =============================================================================
def _worker_p1(args):
    tag, Nc, T_nK, a_s, a_dd, mode, grid_cfg, isolated, q5_approx = args
    Nx, Ny, Nz, Lx, Ly, Lz = grid_cfg
    solver = Dipolar3D(Nx=Nx, Ny=Ny, Nz=Nz, Lx_um=Lx, Ly_um=Ly, Lz_um=Lz,
                       a_s_a0=a_s, a_dd_a0=a_dd, isolated=isolated, q5_approx=q5_approx)
    hm = HthModel(a_s, a_dd, T_nK, mode=mode) if T_nK > 0.0 else None
    best = None
    for smod, sph in [(0.35, 0.0), (0.35, np.pi)]:
        psi, F, mu, res = solver.solve_ground_state(Nc, Hth_model=hm, seed_mod=smod, seed_phase=sph, maxiter=240, tol=1e-6)
        if best is None or F < best[0]:
            best = (F, psi, mu, res)
    F, psi, mu, res = best
    M, km = solver.axial_contrast(psi, 0.0)
    M30, _ = solver.axial_contrast(psi, 0.30)
    n = psi**2
    n2_avg = float(np.sum(n**3) * solver.dV / Nc * 1e36)  # SI m^-6
    rho1d = np.sum(n, axis=(1, 2)) * solver.dy * solver.dz / Nc
    return dict(tag=tag, Nc=Nc, T_nK=T_nK, a_s=a_s, mode=mode, M=M, M30=M30, km=km,
                n2_avg=n2_avg, F=F, peak=float(np.max(rho1d)), res=res)


def _worker_hyst_branch(args):
    T_nK, direction, Nc_list = args
    solver = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
    hm = HthModel(AS_SB23, ADD_SB23, T_nK, mode="sb_box")
    psi = None
    res_map = {}
    if direction == "in":
        for Nc in Nc_list:
            psi, F, _, _ = solver.solve_ground_state(Nc, Hth_model=hm, psi0=psi, seed_mod=0.01, maxiter=260, tol=1e-6)
            M, _ = solver.axial_contrast(psi)
            res_map[Nc] = (M, F)
    else:
        for Nc in reversed(Nc_list):
            psi, F, _, _ = solver.solve_ground_state(Nc, Hth_model=hm, psi0=psi, seed_mod=0.38, seed_phase=0.0, maxiter=260, tol=1e-6)
            M, _ = solver.axial_contrast(psi)
            res_map[Nc] = (M, F)
    return T_nK, direction, res_map


class HFBTable2D:
    """2D cutoff-free KCK table of (H_th(n_c, delta), n_th(n_c, delta)) with exact ideal Bose limit at n_c=0."""

    def __init__(self, a_s_a0, a_dd_a0, T_nK):
        self.a_s, self.a_dd = a_s_a0 * A0, a_dd_a0 * A0
        self.g = 4.0 * np.pi * HBAR**2 * self.a_s / MASS_DY
        self.kBT = KB * T_nK * 1e-9
        self.lam_dB = np.sqrt(2.0 * np.pi * HBAR**2 / (MASS_DY * self.kBT))
        self.s_grid = np.concatenate([[0.0], np.geomspace(1e8, np.sqrt(1.5e22), 28)])
        self.u_grid = np.concatenate([[0.0], np.geomspace(1e-3, 18.0, 28)])
        a_samps = np.array([1.02, 1.08, 1.16, 1.26, 1.40]) * self.a_dd
        k_T = np.sqrt(2.0 * MASS_DY * self.kBT) / HBAR
        mp_, mw_ = np.polynomial.legendre.leggauss(24)
        mu_u, w_mu = 0.5 * (mp_ + 1.0), 0.5 * mw_
        sk = np.linspace(1e-5, np.arcsinh(13.0), 115)
        k = k_T * np.sinh(sk)
        wk = np.ones_like(sk) * (sk[1] - sk[0]); wk[0] *= 0.5; wk[-1] *= 0.5; wk *= k_T * np.cosh(sk)
        K, MU = np.meshgrid(k, mu_u, indexing="ij")
        W2D = np.outer(wk * k**2, w_mu) / (2.0 * np.pi**2)
        tau = HBAR**2 * K**2 / (2.0 * MASS_DY)
        ns, nu = len(self.s_grid), len(self.u_grid)
        H_arr = np.zeros((len(a_samps), ns, nu))
        N_arr = np.zeros((len(a_samps), ns, nu))
        for ia, av in enumerate(a_samps):
            ga = 4.0 * np.pi * HBAR**2 * av / MASS_DY
            Vk = ga * (1.0 + (self.a_dd / av) * (3.0 * MU**2 - 1.0))
            for iu, uval in enumerate(self.u_grid):
                td = tau + uval * self.kBT
                for is_, sval in enumerate(self.s_grid):
                    nc = sval**2
                    eps = np.sqrt(td * (td + 2.0 * nc * Vk))
                    x = eps / self.kBT
                    fB = np.where(x < 60.0, 1.0 / np.expm1(np.minimum(x, 60.0)), 0.0)
                    H_arr[ia, is_, iu] = np.sum(W2D * Vk * fB * td / eps)
                    N_arr[ia, is_, iu] = np.sum(W2D * fB * (td + nc * Vk) / eps)
        V = np.vander(a_samps / A0, 3)
        w_ex = np.array([a_s_a0**2, a_s_a0, 1.0]) @ np.linalg.pinv(V)
        H_tab = np.maximum(np.tensordot(w_ex, H_arr, axes=([0], [0])), 0.0)
        N_tab = np.maximum(np.tensordot(w_ex, N_arr, axes=([0], [0])), 0.0)
        n_id = polylog_32(np.exp(-self.u_grid)) / self.lam_dB**3
        self.ideal_err = (
            float(np.max(np.abs(N_tab[0, 1:] - n_id[1:]) / np.maximum(n_id[1:], 1e-100))),
            float(np.max(np.abs(H_tab[0, 1:] - self.g * n_id[1:]) / np.maximum(self.g * n_id[1:], 1e-100))),
        )
        self.H_itp = RegularGridInterpolator((self.s_grid, self.u_grid), H_tab, bounds_error=False, fill_value=0.0)
        self.N_itp = RegularGridInterpolator((self.s_grid, self.u_grid), N_tab, bounds_error=False, fill_value=0.0)

    def eval_H_and_n(self, n_c_SI, delta_SI):
        s = np.sqrt(np.clip(n_c_SI, 0.0, self.s_grid[-1] ** 2))
        u = np.clip(delta_SI / self.kBT, 0.0, self.u_grid[-1])
        pts = np.stack([s.ravel(), u.ravel()], axis=-1)
        H = self.H_itp(pts).reshape(n_c_SI.shape)
        nth = self.N_itp(pts).reshape(n_c_SI.shape)
        far = (delta_SI / self.kBT) > self.u_grid[-1]
        if np.any(far):
            nf = np.exp(-delta_SI[far] / self.kBT) / self.lam_dB**3
            nth[far] = nf
            H[far] = self.g * nf
        return H, nth


def _worker_p2(args):
    label, Nc, T_nK, level, Nth_ov, a_s, a_dd = args
    solver = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0, a_s_a0=a_s, a_dd_a0=a_dd, isolated=True)
    th_box = Dipolar3D(Nx=72, Ny=36, Nz=36, Lx_um=80.0, Ly_um=36.0, Lz_um=24.0, a_s_a0=a_s, a_dd_a0=a_dd, isolated=False)
    tab = HFBTable2D(a_s, a_dd, T_nK)
    kBT_E0 = (KB * T_nK * 1e-9) / E0
    lam_um = tab.lam_dB / L0
    seed_key = (Nc, T_nK, a_s, a_dd)
    if seed_key in _P2_SEED_MEM:
        psi, mu = _P2_SEED_MEM[seed_key][0].copy(), _P2_SEED_MEM[seed_key][1]
    else:
        hm_kck = HthModel(a_s, a_dd, T_nK, mode="kck_extrap")
        psi, F_b, mu = None, 1e99, 0.0
        for sm, sp in [(0.35, 0.0), (0.35, np.pi)]:
            p, F, m, _ = solver.solve_ground_state(Nc, Hth_model=hm_kck, seed_mod=sm, seed_phase=sp, maxiter=240, tol=1e-6)
            if F < F_b:
                psi, F_b, mu = p, F, m
    pts_fine = np.stack([solver.X.ravel(), solver.Y.ravel(), solver.Z.ravel()], axis=-1)
    pts_big = np.stack([th_box.X.ravel(), th_box.Y.ravel(), th_box.Z.ravel()], axis=-1)

    if level == "tegpe_kck":
        n_c = psi**2
        Phi_c = solver.dipolar_pot(n_c)
        n_th_big = polylog_32(np.exp(-np.maximum(0.0, th_box.V_trap - mu) / kBT_E0)) / lam_um**3
        _, n_th_SI = tab.eval_H_and_n(n_c * 1e18, np.maximum(0.0, solver.V_trap + solver.g * n_c + Phi_c - mu) * E0)
        n_th_fine = n_th_SI * 1e-18
        Phi_dd_th_tot = np.zeros_like(n_c)
    else:
        n_th_fine = np.zeros_like(psi)
        n_th_big = np.zeros(th_box.shape)
        mu_th = mu
        for outer in range(14):
            n_c = psi**2
            Phi_c = solver.dipolar_pot(n_c)
            n_c_big = RegularGridInterpolator((solver.x, solver.y, solver.z), n_c, bounds_error=False, fill_value=0.0)(pts_big).reshape(th_box.shape)
            Phi_c_big = th_box.dipolar_pot(n_c_big)
            for _ in range(8):
                Phi_th_big = th_box.dipolar_pot(n_th_big) if "contact_only" not in level else 0.0
                delta_big = np.maximum(0.0, th_box.V_trap + th_box.g * n_c_big + 2.0 * th_box.g * n_th_big + Phi_c_big + Phi_th_big - mu_th)
                n_th_big = 0.5 * n_th_big + 0.5 * polylog_32(np.exp(-delta_big / kBT_E0)) / lam_um**3
            N_eq = float(np.sum(n_th_big) * th_box.dV)
            scale = (Nth_ov / N_eq) if (Nth_ov is not None and N_eq > 0) else 1.0
            n_th_big *= scale
            Phi_th_big = th_box.dipolar_pot(n_th_big) if "contact_only" not in level else np.zeros(th_box.shape)
            Phi_th_fine = RegularGridInterpolator((th_box.x, th_box.y, th_box.z), Phi_th_big, bounds_error=False, fill_value=0.0)(pts_fine).reshape(solver.shape)
            delta_fine = np.maximum(0.0, solver.V_trap + solver.g * n_c + 2.0 * solver.g * n_th_fine + Phi_c + Phi_th_fine - mu_th)
            H_SI, n_SI = tab.eval_H_and_n(n_c * 1e18, delta_fine * E0)
            n_th_new = (n_SI * 1e-18) * scale
            H_fine = (H_SI / E0) * scale
            nth_big_f = RegularGridInterpolator((th_box.x, th_box.y, th_box.z), n_th_big, bounds_error=False, fill_value=0.0)(pts_fine).reshape(solver.shape)
            Phi_dd_th_tot = (Phi_th_fine + solver.dipolar_pot(n_th_new - nth_big_f)) if "contact_only" not in level else np.zeros_like(psi)
            n_th_fine = 0.5 * n_th_fine + 0.5 * n_th_new
            V_th = H_fine if level == "tegpe_trapped" else (solver.g * n_th_fine + Phi_dd_th_tot + H_fine)
            psi_n, _, mu_n, _ = solver.solve_ground_state(Nc, Hth_model=None, V_ext_extra=V_th, psi0=psi, maxiter=120, tol=1e-6)
            diff = float(np.sqrt(np.sum((psi_n - psi) ** 2) * solver.dV / Nc))
            psi = 0.65 * psi_n + 0.35 * psi
            psi *= np.sqrt(Nc / (np.sum(psi**2) * solver.dV))
            mu = mu_th = mu_n
            if outer >= 6 and diff < 3e-4:
                break
        psi, _, mu, _ = solver.solve_ground_state(Nc, Hth_model=None, V_ext_extra=V_th, psi0=psi, maxiter=200, tol=1e-6)

    M_c, km = solver.axial_contrast(psi, 0.0)
    M_p30, _ = solver.axial_contrast(psi, 0.30)
    rho_c = np.sum(psi**2, axis=(1, 2)) * solver.dy * solver.dz
    rho_th = np.sum(n_th_fine, axis=(1, 2)) * solver.dy * solver.dz
    x = solver.x
    roi = np.abs(x) <= 7.5
    rho_raw = (rho_c + rho_th)[roi]
    M_raw = float(np.abs(np.sum(rho_raw * np.exp(-1j * km * x[roi])) * solver.dx) / (np.sum(rho_raw) * solver.dx))
    ped = float(np.mean(rho_th[np.abs(x) >= 7.5]))
    rho_sub = np.maximum((rho_c + rho_th - ped)[roi], 0.0)
    M_sub = float(np.abs(np.sum(rho_sub * np.exp(-1j * km * x[roi])) * solver.dx) / (np.sum(rho_sub) * solver.dx))
    ic, jc, kc = solver.Nx // 2, solver.Ny // 2, solver.Nz // 2
    return dict(
        label=label, M_c=M_c, M_p30=M_p30, M_raw=M_raw, M_sub=M_sub,
        N_th=float(np.sum(n_th_big) * th_box.dV),
        N_th_75=float(np.sum(rho_th[roi]) * solver.dx),
        g_nth_nK=float(solver.g * n_th_fine[ic, jc, kc] * NK_PER_E0),
        Pdd_th_nK=float(Phi_dd_th_tot[ic, jc, kc] * NK_PER_E0),
        ideal_err=tab.ideal_err,
    )


def _worker_p3(args):
    label, Nc, T_nK, a_s, smod, sph = args
    solver = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=19.2, Ly_um=7.2, Lz_um=7.2, a_s_a0=a_s, a_dd_a0=ADD_SB23, isolated=True)
    hm = HthModel(a_s, ADD_SB23, T_nK, mode="sb_box") if T_nK > 0.0 else None
    psi0, F, mu, res = solver.solve_ground_state(Nc, Hth_model=hm, seed_mod=smod, seed_phase=sph, maxiter=300, tol=1e-7)
    M_coh, km_coh = solver.axial_contrast(psi0, 0.0)
    M_coh30, _ = solver.axial_contrast(psi0, 0.30)

    n0 = psi0**2
    psi_hat = psi0 / np.sqrt(Nc)
    Phi0 = solver.dipolar_pot(n0)
    V_eff = solver.V_trap + solver.g * n0 + Phi0 + solver.gqu * (n0 * np.sqrt(n0))
    dH_dn = np.zeros_like(n0)
    if hm is not None:
        n_SI = n0 * 1e18
        V_eff = V_eff + hm.H(n_SI) / E0
        s_SI = np.sqrt(np.clip(n_SI, 1e10, hm.n_max))
        dH_dn = np.where(n_SI > 1e14, hm.H_sp.derivative()(s_SI) / (2.0 * s_SI * E0 * 1e-18), 0.0)
    V_minus = V_eff - mu
    W_loc = 2.0 * n0 * (solver.g + 1.5 * solver.gqu * np.sqrt(n0) + dH_dn)

    # 3D HO-Galerkin basis in (y-even, z-even) sector (E_cut = 16.0 E0, ~880 modes)
    phix = ho_1d_basis(solver.x, WX, 34)
    phiy = ho_1d_basis(solver.y, WY, 10)
    phiz = ho_1d_basis(solver.z, WZ, 8)
    rx, ry = FX / FZ, FY / FZ
    sqrt_dV = np.sqrt(solver.dV)
    kx_f = 2 * np.pi * fft.fftfreq(solver.Nx, d=solver.dx)
    dpsi_dx = np.real(fft.ifft(1j * kx_f[:, None, None] * fft.fft(psi0, axis=0), axis=0))
    raw = [psi_hat.ravel() * sqrt_dV, dpsi_dx.ravel() * sqrt_dV]
    for ny in range(0, 11, 2):
        for nz in range(0, 9, 2):
            for nx in range(0, 35):
                if nx * rx + ny * ry + nz <= 16.0:
                    raw.append((phix[nx][:, None, None] * phiy[ny][None, :, None] * phiz[nz][None, None, :]).ravel() * sqrt_dV)
    B = np.column_stack(raw)
    q0 = B[:, 0] / np.linalg.norm(B[:, 0])
    rest = B[:, 1:] - np.outer(q0, q0 @ B[:, 1:])
    Qp, Rp = np.linalg.qr(rest, mode="reduced")
    Qp = Qp[:, np.abs(np.diag(Rp)) > 1e-8]
    M_dim = Qp.shape[1]

    LQm = np.empty_like(Qp)
    LQp = np.empty_like(Qp)
    for j in range(M_dim):
        v = Qp[:, j].reshape(solver.shape)
        Tv = fft.irfftn(solver.T_k * fft.rfftn(v, workers=1), s=solver.shape, workers=1, overwrite_x=True)
        lm = Tv + V_minus * v
        lp = lm + W_loc * v + 2.0 * psi0 * solver.dipolar_pot_fast(psi0 * v)
        LQm[:, j] = lm.ravel()
        LQp[:, j] = lp.ravel()
    Mm = 0.5 * (Qp.T @ LQm + (Qp.T @ LQm).T)
    Mp = 0.5 * (Qp.T @ LQp + (Qp.T @ LQp).T)
    em, Um = eigh(Mm)
    pos = em > 1e-10
    sqm = np.sqrt(em[pos])
    Up = Um[:, pos]
    H_sym = (sqm[:, None] * (Up.T @ Mp @ Up)) * sqm[None, :]
    lam_all, Y_all = eigh(0.5 * (H_sym + H_sym.T))

    pad = 8 * solver.Nx
    ks = 2 * np.pi * np.fft.rfftfreq(pad, d=solver.dx)
    P_1d = np.einsum("xyz,xyzm->xm", psi0, Qp.reshape(solver.Nx, solver.Ny, solver.Nz, M_dim)) * (solver.dy * solver.dz / sqrt_dV)
    FT_P = np.fft.rfft(P_1d, n=pad, axis=0) * solver.dx

    kBT = (KB * max(T_nK, 1e-6) * 1e-9) / E0
    var_nk = np.zeros_like(ks)
    var_even_k = np.zeros_like(ks)
    var_odd_k = np.zeros_like(ks)
    f_sum = np.zeros_like(ks)
    N_bog_lowk = 0.0
    kohn_Hz = rot_even_Hz = rot_odd_Hz = None
    for j in range(len(lam_all)):
        if lam_all[j] <= 1e-12:
            continue
        w = float(np.sqrt(lam_all[j]))
        yj = Y_all[:, j]
        cp = (Up @ (sqm * yj)) / np.sqrt(w)
        cm = (Up @ (yj / sqm)) * np.sqrt(w)
        uv_n = 0.5 * (float(np.dot(cp, cp)) + float(np.dot(cm, cm)))
        drho = P_1d @ cp
        parity = "even" if np.sum((drho + drho[::-1]) ** 2) >= np.sum((drho - drho[::-1]) ** 2) else "odd"
        Mkx = np.abs(FT_P @ cp)
        k_dom = float(ks[np.argmax(Mkx)])
        M_band = float(np.max(Mkx[(ks >= 1.5) & (ks <= 2.6)]))
        NB = 1.0 / np.expm1(w / kBT) if (T_nK > 0.0 and w / kBT < 50.0) else 0.0
        coth = 2.0 * NB + 1.0
        var_nk += (Mkx**2) * coth
        if parity == "even":
            var_even_k += (Mkx**2) * coth
        else:
            var_odd_k += (Mkx**2) * coth
        f_sum += w * (Mkx**2)
        if k_dom <= 2.5:
            N_bog_lowk += NB * uv_n
        w_Hz = w * FZ
        if kohn_Hz is None and parity == "odd" and abs(w_Hz - FX) < 3.0 and k_dom < 0.8:
            kohn_Hz = w_Hz
        if 1.3 <= k_dom <= 2.5 and M_band > 10.0:
            if parity == "even" and rot_even_Hz is None:
                rot_even_Hz = w_Hz
            if parity == "odd" and rot_odd_Hz is None:
                rot_odd_Hz = w_Hz

    S_kx = var_nk / Nc
    band = (ks >= 1.6) & (ks <= 2.4)
    S_rot = float(np.max(S_kx[band]))
    k_rot = float(ks[band][np.argmax(S_kx[band])])
    sig_M = float(np.sqrt(S_rot / Nc))
    M_fluc = float(0.5 * np.sqrt(np.pi) * sig_M)
    M_fluc30 = float(M_fluc * np.exp(-0.5 * (k_rot * 0.30) ** 2))
    idx_km = np.argmin(np.abs(ks - (km_coh if M_coh > 0.1 else 2.0)))
    sig_even = float(np.sqrt(var_even_k[idx_km]) / Nc)
    sig_odd = float(np.sqrt(var_odd_k[idx_km]) / Nc)
    dw = float(np.exp(-0.5 * min((sig_odd / M_coh) ** 2, 10.0))) if M_coh > 0.1 else 0.0
    idx_20 = np.argmin(np.abs(ks - 2.0))
    fsum_frac = float(f_sum[idx_20] / (Nc * (HBAR**2 * (2.0e6) ** 2 / (2.0 * MASS_DY)) / E0))
    return dict(
        label=label, kohn_Hz=kohn_Hz, rot_even_Hz=rot_even_Hz, rot_odd_Hz=rot_odd_Hz,
        M_coh=M_coh, M_coh30=M_coh30, S_rot=S_rot, M_fluc=M_fluc, M_fluc30=M_fluc30,
        sig_even=sig_even, sig_odd=sig_odd, dw=dw, fsum_frac=fsum_frac, N_bog_lowk=N_bog_lowk,
    )


def _worker_p4_loss(args):
    name, L3_SI, G1_SI, gamma, dur_s = args
    solver = Dipolar3D(Nx=56, Ny=22, Nz=22, Lx_um=17.5, Ly_um=6.6, Lz_um=6.6, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
    hm = HthModel(AS_SB23, ADD_SB23, 81.7, mode="sb_box")
    psi0, F0 = None, 1e99
    for sph in [0.0, np.pi]:
        p, F, _, _ = solver.solve_ground_state(14500, Hth_model=hm, seed_mod=0.35, seed_phase=sph, maxiter=220, tol=1e-6)
        if F < F0:
            psi0, F0 = p, F
    kx = 2 * np.pi * fft.fftfreq(solver.Nx, d=solver.dx)
    ky = 2 * np.pi * fft.fftfreq(solver.Ny, d=solver.dy)
    kz = 2 * np.pi * fft.fftfreq(solver.Nz, d=solver.dz)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    T_k = (HBAR**2 / (2.0 * MASS_DY * L0**2 * E0)) * (KX**2 + KY**2 + KZ**2)
    dt_tau = 0.015  # strictly below Nyquist limit
    expT = np.exp(-0.5j * (1.0 - 1j * gamma) * T_k * dt_tau)
    psi = psi0.astype(np.complex128).copy()
    L3_d, G1_d = L3_SI * 1e36 / WZ, G1_SI / WZ
    for _ in range(int(dur_s * WZ / dt_tau)):
        if gamma > 0.0:
            # Target norm after explicit 3-body & 1-body loss step; re-preserve norm across damping step
            n_pre = np.abs(psi) ** 2
            N_pre = float(np.sum(n_pre) * solver.dV)
            dN_loss = float(np.sum((L3_d * n_pre**2 + G1_d) * n_pre) * solver.dV * dt_tau)
            N_target = max(N_pre - dN_loss, 1.0)
        psi = fft.ifftn(expT * fft.fftn(psi, workers=1), workers=1, overwrite_x=True)
        n = np.abs(psi) ** 2
        V = solver.V_trap + solver.g * n + solver.dipolar_pot(n) + solver.gqu * (n * np.sqrt(n)) + hm.H(n * 1e18) / E0
        if gamma > 0.0:
            psi *= np.exp(-1j * (1.0 - 1j * gamma) * V * dt_tau)
        else:
            psi *= np.exp((-1j * V - 0.5 * (L3_d * n**2 + G1_d)) * dt_tau)
        psi = fft.ifftn(expT * fft.fftn(psi, workers=1), workers=1, overwrite_x=True)
        if gamma > 0.0:
            psi *= np.sqrt(N_target / (np.sum(np.abs(psi) ** 2) * solver.dV))
    Nc1 = float(np.sum(np.abs(psi) ** 2) * solver.dV)
    M_dyn, _ = solver.axial_contrast(psi)
    pe, Fe = None, 1e99
    for sph in [0.0, np.pi]:
        p, F, _, _ = solver.solve_ground_state(Nc1, Hth_model=hm, seed_mod=0.30, seed_phase=sph, maxiter=200, tol=1e-6)
        if F < Fe:
            pe, Fe = p, F
    M_eq, _ = solver.axial_contrast(pe)
    return dict(name=name, Nc1=Nc1, M_dyn=M_dyn, M_eq=M_eq, dM=M_dyn - M_eq)


def _worker_p4_spgpe(args):
    """Constant-(T, mu) equilibrium 3D HO-SPGPE worker."""
    name, T_nK, mu_val, a_s, use_Hth, dur_s, seed = args
    rng = np.random.default_rng(seed)
    solver = Dipolar3D(Nx=72, Ny=32, Nz=24, Lx_um=26.0, Ly_um=11.0, Lz_um=8.0, a_s_a0=a_s, a_dd_a0=ADD_SB23, isolated=True)
    proj = HOProjector3D(solver, E_cut_E0=11.0)
    gamma = 0.020
    dt_tau = 0.035
    dt_s = dt_tau / WZ
    kBT = (KB * T_nK * 1e-9) / E0
    expH0 = np.exp(-0.5j * (1.0 - 1j * gamma) * (proj.E_ho - mu_val) * dt_tau) * proj.mask
    amp = np.sqrt(gamma * kBT * dt_tau) * proj.mask
    if use_Hth:
        hm = HthModel(a_s, ADD_SB23, T_nK, mode="sb_box")
        s_lut = np.linspace(0.0, np.sqrt(1.0e22), 8001)
        H_lut_E0 = hm.H(s_lut ** 2) / E0
    else:
        s_lut = H_lut_E0 = None
    c = np.zeros_like(proj.E_ho, dtype=np.complex128)
    c[0, 0, 0] = 95.0
    n_steps = int(dur_s / dt_s)
    n_burn = int(0.10 / dt_s)
    NCs, Nlows, Ms = [], [], []
    low_mask = proj.E_ho <= 4.0
    fac_V = -1j * (1.0 - 1j * gamma) * dt_tau
    for s in range(n_steps):
        psi = proj.from_ho(expH0 * c)
        n = psi.real * psi.real + psi.imag * psi.imag
        sn = np.sqrt(n)
        V = solver.g * n + solver.dipolar_pot_fast(n) + solver.gqu * (n * sn)
        if H_lut_E0 is not None:
            V = V + np.interp(sn * 1e9, s_lut, H_lut_E0)
        psi *= np.exp(fac_V * V)
        c = expH0 * proj.to_ho(psi) + amp * (rng.standard_normal(c.shape) + 1j * rng.standard_normal(c.shape))
        if s >= n_burn and s % 35 == 0:
            p2 = c.real * c.real + c.imag * c.imag
            NCs.append(float(np.sum(p2)))
            Nlows.append(float(np.sum(p2[low_mask])))
            Ms.append(solver.axial_contrast(proj.from_ho(c))[0])
    return dict(name=name, seed=seed, mu=mu_val, NC=float(np.mean(NCs)), Nlow=float(np.mean(Nlows)),
                M=float(np.mean(Ms)), M_std=float(np.std(Ms)))


def _worker_p4_spgpe_ramp(args):
    """Genuine time-dependent fast-ramp 3D HO-SPGPE: ramps T(t): 148->112 nK & mu(t): -1.0->+6.8 E_0."""
    tag, mu_end, t_ramp_s, t_hold_s, seed = args
    rng = np.random.default_rng(seed)
    solver = Dipolar3D(Nx=72, Ny=32, Nz=24, Lx_um=26.0, Ly_um=11.0, Lz_um=8.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
    proj = HOProjector3D(solver, E_cut_E0=11.0)
    gamma, dt_tau = 0.020, 0.035
    dt_s = dt_tau / WZ
    T0, mu0, T_end = 148.0, -1.0, 112.0
    n_th = int(0.04 / dt_s)
    n_rmp = int(t_ramp_s / dt_s)
    n_hld = int(t_hold_s / dt_s)
    kBT0 = (KB * T0 * 1e-9) / E0
    var0 = np.where(proj.mask > 0.5, kBT0 / np.maximum(proj.E_ho - mu0, 0.1), 0.0)
    c = np.sqrt(0.5 * var0) * (rng.standard_normal(proj.E_ho.shape) + 1j * rng.standard_normal(proj.E_ho.shape))
    expH0 = amp = H_lut_cur = None
    s_lut = _HTH_RAMP_888.s_lut
    T_cur = T0
    low_mask = proj.E_ho <= 4.0
    fac_V = -1j * (1.0 - 1j * gamma) * dt_tau
    traj = []
    for s in range(n_th + n_rmp + n_hld):
        if s == 0 or (n_th <= s <= n_th + n_rmp and (s - n_th) % 20 == 0) or s == n_th + n_rmp:
            if s < n_th:
                T_cur, mu_cur = T0, mu0
            elif s < n_th + n_rmp:
                frac = (s - n_th) / float(n_rmp)
                T_cur = T0 + frac * (T_end - T0)
                mu_cur = mu0 + frac * (mu_end - mu0)
            else:
                T_cur, mu_cur = T_end, mu_end
            kBT = (KB * T_cur * 1e-9) / E0
            expH0 = np.exp(-0.5j * (1.0 - 1j * gamma) * (proj.E_ho - mu_cur) * dt_tau) * proj.mask
            amp = np.sqrt(gamma * kBT * dt_tau) * proj.mask
            H_lut_cur = _HTH_RAMP_888.get_lut_E0(T_cur)
        psi = proj.from_ho(expH0 * c)
        n = psi.real * psi.real + psi.imag * psi.imag
        sn = np.sqrt(n)
        V = solver.g * n + solver.dipolar_pot_fast(n) + solver.gqu * (n * sn) + np.interp(sn * 1e9, s_lut, H_lut_cur)
        psi *= np.exp(fac_V * V)
        c = expH0 * proj.to_ho(psi) + amp * (rng.standard_normal(c.shape) + 1j * rng.standard_normal(c.shape))
        if s >= n_th and (s - n_th) % 50 == 0:
            p2 = c.real * c.real + c.imag * c.imag
            traj.append(((s - n_th) * dt_s, T_cur, float(np.sum(p2)), float(np.sum(p2[low_mask])), solver.axial_contrast(proj.from_ho(c))[0]))
    return dict(tag=tag, seed=seed, traj=np.asarray(traj, dtype=np.float64))


def _worker_p5_group(args):
    """Solve 3D HF thermal cloud once per (N0_true, T_nK) and evaluate one or more ballistic TOF projections."""
    N0_true, T_nK, projections = args
    th = Dipolar3D(Nx=72, Ny=36, Nz=36, Lx_um=100.0, Ly_um=44.0, Lz_um=30.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=False)
    kBT_E0 = (KB * T_nK * 1e-9) / E0
    lam_um = np.sqrt(2.0 * np.pi * HBAR**2 / (MASS_DY * KB * T_nK * 1e-9)) / L0
    if N0_true > 0:
        cond = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
        hm = HthModel(AS_SB23, ADD_SB23, T_nK, mode="sb_box")
        psi_b, F_b, mu_c = None, 1e99, 0.0
        for sph in [0.0, np.pi]:
            p, F, m, _ = cond.solve_ground_state(N0_true, Hth_model=hm, seed_mod=0.30, seed_phase=sph, maxiter=220, tol=1e-6)
            if F < F_b:
                psi_b, F_b, mu_c = p, F, m
        pts_big = np.stack([th.X.ravel(), th.Y.ravel(), th.Z.ravel()], axis=-1)
        pts_fine = np.stack([cond.X.ravel(), cond.Y.ravel(), cond.Z.ravel()], axis=-1)
        n_th = np.zeros(th.shape)
        for outer in range(6):
            n_c = RegularGridInterpolator((cond.x, cond.y, cond.z), psi_b**2, bounds_error=False, fill_value=0.0)(pts_big).reshape(th.shape)
            n_c *= N0_true / (np.sum(n_c) * th.dV)
            Phi_c = th.dipolar_pot(n_c)
            for _ in range(14):
                V_HF = th.V_trap + 2.0 * th.g * (n_c + n_th) + Phi_c + th.dipolar_pot(n_th)
                n_th = 0.5 * n_th + 0.5 * polylog_32(np.exp(-np.maximum(0.0, V_HF - mu_c) / kBT_E0)) / lam_um**3
            if outer < 5:
                V_H = th.g * n_th + th.dipolar_pot(n_th)
                V_Hf = RegularGridInterpolator((th.x, th.y, th.z), V_H, bounds_error=False, fill_value=0.0)(pts_fine).reshape(cond.shape)
                psi_b, _, mu_n, _ = cond.solve_ground_state(N0_true, Hth_model=hm, V_ext_extra=V_Hf, psi0=psi_b, maxiter=120, tol=1e-6)
                mu_c = 0.6 * mu_n + 0.4 * mu_c
    else:
        n_c = np.zeros(th.shape)
        Phi_c = np.zeros(th.shape)
        n_th = np.zeros(th.shape)
        for _ in range(18):
            V_HF = th.V_trap + 2.0 * th.g * n_th + th.dipolar_pot(n_th)
            mu_c = float(np.min(V_HF))
            n_th = 0.5 * n_th + 0.5 * polylog_32(np.exp(-np.maximum(0.0, V_HF - mu_c) / kBT_E0)) / lam_um**3

    V_HF = th.V_trap + 2.0 * th.g * (n_c + n_th) + Phi_c + th.dipolar_pot(n_th)
    mu_use = mu_c if N0_true > 0 else float(np.min(V_HF))
    delta_r = np.maximum(0.0, V_HF - mu_use)
    n_th = polylog_32(np.exp(-delta_r / kBT_E0)) / lam_um**3
    N_th_true = float(np.sum(n_th) * th.dV)
    N_th_ideal = float(1.202056903159594 * (KB * T_nK * 1e-9 / (HBAR * WBAR)) ** 3)
    z3 = np.exp(-delta_r / kBT_E0)

    results = []
    for label, t_tof_ms, R_mask_um, axis in projections:
        t_s = t_tof_ms * 1e-3
        sig_p = np.sqrt(KB * T_nK * 1e-9 / MASS_DY) * t_s * 1e6
        L_tof = max(420.0, 9.5 * sig_p)
        N2 = 224
        d2 = L_tof / N2
        u2 = (np.arange(N2) - N2 // 2) * d2
        U1, U2 = np.meshgrid(u2, u2, indexing="ij")
        k2 = 2 * np.pi * fft.fftfreq(N2, d=d2)
        K1, K2 = np.meshgrid(k2, k2, indexing="ij")
        K2_sq = K1**2 + K2**2
        if axis == "z":
            ax_i, g1, g2, di, d1, d2g, wa, wb = 2, th.x, th.y, th.dz, th.dx, th.dy, WX, WY
        else:
            ax_i, g1, g2, di, d1, d2g, wa, wb = 1, th.x, th.z, th.dy, th.dx, th.dz, WX, WZ
        E1 = np.exp(-1j * np.outer(k2, g1)) * d1
        E2 = np.exp(-1j * np.outer(k2, g2)) * d2g
        n_tof_k = np.zeros((N2, N2), dtype=np.complex128)
        z_pow = z3.copy()
        sum_j = np.zeros_like(z3)
        for j in range(1, 131):
            sum_j += z_pow / (j**1.5)
            pk = (E1 @ (np.sum(z_pow, axis=ax_i) * di)) @ E2.T
            n_tof_k += (1.0 / (j**1.5 * lam_um**3)) * np.exp(-0.5 * (sig_p**2 / j) * K2_sq) * pk
            z_pow *= z3
        tail = np.maximum(polylog_32(z3) - sum_j, 0.0)
        pk_t = (E1 @ (np.sum(tail, axis=ax_i) * di)) @ E2.T
        n_tof_k += (1.0 / lam_um**3) * np.exp(-0.5 * (sig_p**2 / 260.0) * K2_sq) * pk_t
        n_tof_2d = np.real(fft.ifft2(n_tof_k * np.exp(1j * (K1 * u2[0] + K2 * u2[0])))) / (d2 * d2)
        N_chk = float(np.sum(n_tof_2d) * d2 * d2)

        R = np.sqrt(U1**2 + U2**2)
        m = (R >= R_mask_um) & (R <= 3.5 * sig_p)
        sx0 = np.sqrt(sig_p**2 + (KB * T_nK * 1e-9 / (MASS_DY * wa**2)) * 1e12)
        sy0 = np.sqrt(sig_p**2 + (KB * T_nK * 1e-9 / (MASS_DY * wb**2)) * 1e12)
        sol = least_squares(
            lambda p: p[0] * polylog_2(np.exp(-0.5 * (U1[m] ** 2 / p[1] ** 2 + U2[m] ** 2 / p[2] ** 2))) - n_tof_2d[m],
            [N_th_true / (2 * np.pi * sx0 * sy0 * 1.202), sx0, sy0],
            bounds=([0, 5.0, 5.0], [np.inf, 300.0, 300.0]),
        )
        Af, sxf, syf = sol.x
        N_fit = float(2.0 * np.pi * sxf * syf * Af * 1.202056903159594)
        Tx = MASS_DY * (sxf * 1e-6) ** 2 / (KB * (1.0 / wa**2 + t_s**2)) * 1e9
        Ty = MASS_DY * (syf * 1e-6) ** 2 / (KB * (1.0 / wb**2 + t_s**2)) * 1e9
        results.append(dict(
            label=label, mu_nK=mu_use * NK_PER_E0, N_id=N_th_ideal, N_HF=N_th_true, N_chk=N_chk,
            N_fit=N_fit, dNc_HF=N_chk - N_fit, T_fit=0.5 * (Tx + Ty),
        ))
    return results


def _detect_workers():
    """Choose worker count matching container cgroup CPU quota (capped at 10) without oversubscription."""
    avail = os.cpu_count() or 4
    try:
        with open("/sys/fs/cgroup/cpu.max") as fh:
            parts = fh.read().split()
            if parts[0] != "max":
                avail = min(avail, max(1, int(parts[0]) // int(parts[1])))
    except OSError:
        pass
    return min(10, avail)


# =============================================================================
# Main verification suite
# =============================================================================
def main():
    global _HTH_RAMP_888
    t_all = time.time()
    n_workers = _detect_workers()
    ctx = mp.get_context("fork") if hasattr(os, "fork") else mp.get_context()
    print(f"=== PC-002749 VERIFICATION SUITE (workers={n_workers}) ===", flush=True)

    # Pre-build shared isolated dipolar kernels, ramp H_th table & shared Module 2 Birth #9 seed ONCE in parent (zero-copy fork)
    t0 = time.time()
    build_isolated_dipolar_unit_k(72, 28, 28, 18.0 / 72, 7.0 / 28, 7.0 / 28)
    build_isolated_dipolar_unit_k(72, 28, 28, 19.2 / 72, 7.2 / 28, 7.2 / 28)
    build_isolated_dipolar_unit_k(56, 22, 22, 17.5 / 56, 6.6 / 22, 6.6 / 22)
    build_isolated_dipolar_unit_k(72, 32, 24, 26.0 / 72, 11.0 / 32, 8.0 / 24)
    _HTH_RAMP_888 = InterpHthT(AS_SB23, ADD_SB23, np.linspace(112.0, 148.0, 13), mode="sb_box")
    s_p2_seed = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
    hm_kck_112 = HthModel(AS_SB23, ADD_SB23, 112.0, mode="kck_extrap")
    psi_s, F_s, mu_s = None, 1e99, 0.0
    for sm, sp in [(0.35, 0.0), (0.35, np.pi)]:
        p, F, m, _ = s_p2_seed.solve_ground_state(11121, Hth_model=hm_kck_112, seed_mod=sm, seed_phase=sp, maxiter=240, tol=1e-6)
        if F < F_s:
            psi_s, F_s, mu_s = p, F, m
    _P2_SEED_MEM[(11121, 112.0, AS_SB23, ADD_SB23)] = (psi_s, mu_s)
    print(f"[Init] Isolated 2x-padded 3D dipolar kernels & ramp H_th table built in {time.time()-t0:.2f} s", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 0: Exact Analytical & Numerical Benchmarks
    # -------------------------------------------------------------------------
    t0 = time.time()
    print("\n--- MODULE 0: EXACT ANALYTICAL & NUMERICAL BENCHMARKS ---", flush=True)
    max_g32_err = 0.0
    for a in [1e-5, 1e-3, 0.05, 0.12, 0.1625, 0.25, 1.0, 4.0]:
        ex = (2.0 / np.sqrt(np.pi)) * quad(lambda x: np.sqrt(x) / (np.exp(x + a) - 1.0), 0.0, 100.0, epsabs=1e-13, epsrel=1e-12)[0]
        err = abs(float(polylog_32(np.exp(-a))) - ex) / ex
        max_g32_err = max(max_g32_err, err)
    assert max_g32_err < 1e-9, f"polylog_32 error too large: {max_g32_err}"

    max_antideriv_err = 0.0
    for mode in ("sb_box", "kck_extrap", "aybar_exact"):
        hm = HthModel(AS_SB23, ADD_SB23, 112.0, mode=mode)
        n_test = np.geomspace(1e18, 2e21, 20)
        dn = n_test * 1e-6
        num_H = (hm.E(n_test + dn) - hm.E(n_test - dn)) / (2.0 * dn)
        err = float(np.max(np.abs(num_H - hm.H(n_test)) / np.maximum(hm.H(n_test), 1e-50)))
        max_antideriv_err = max(max_antideriv_err, err)
    assert max_antideriv_err < 1e-8, f"antiderivative error: {max_antideriv_err}"

    # Verify T^{3/2}-interpolation of H_th at off-knot midpoint T = 128.5 nK vs exact HthModel
    hm_128 = HthModel(AS_SB23, ADD_SB23, 128.5, mode="sb_box")
    n_tcheck = np.geomspace(1e18, 2e21, 20)
    t_interp_err = float(np.max(np.abs(_HTH_RAMP_888.H(n_tcheck, 128.5) - hm_128.H(n_tcheck)) / np.maximum(hm_128.H(n_tcheck), 1e-50)))
    assert t_interp_err < 2e-3, f"T-interp H_th error too large: {t_interp_err}"

    s_g = Dipolar3D(Nx=72, Ny=28, Nz=28, Lx_um=18.0, Ly_um=7.0, Lz_um=7.0, a_s_a0=AS_SB23, a_dd_a0=ADD_SB23, isolated=True)
    kappa = 2.0
    sz_g = 0.55; sr_g = kappa * sz_g
    n_g = np.exp(-(s_g.X**2 + s_g.Y**2) / sr_g**2 - s_g.Z**2 / sz_g**2)
    n_g /= np.sum(n_g) * s_g.dV
    E_dd_num = 0.5 * float(np.sum(n_g * s_g.dipolar_pot(n_g)) * s_g.dV)
    E_c_num = 0.5 * s_g.g_dd * float(np.sum(n_g**2) * s_g.dV)
    f_num = -E_dd_num / E_c_num
    f_exact = (1.0 + 2.0 * kappa**2) / (1.0 - kappa**2) + 3.0 * kappa**2 * np.arctan(np.sqrt(kappa**2 - 1.0)) / (kappa**2 - 1.0) ** 1.5
    rel_dip = abs(f_num - f_exact) / abs(f_exact)
    assert rel_dip < 3e-3, f"dipolar Gaussian rel err: {rel_dip}"

    s_rj = Dipolar3D(Nx=72, Ny=32, Nz=24, Lx_um=26.0, Ly_um=11.0, Lz_um=8.0, isolated=True)
    proj_rj = HOProjector3D(s_rj, E_cut_E0=11.0)
    kBT_rj = (KB * 112.0 * 1e-9) / E0
    mu_rj, gam_rj, dt_rj = -1.0, 0.08, 0.04
    rng_rj = np.random.default_rng(42)
    c_rj = np.zeros_like(proj_rj.E_ho, dtype=np.complex128)
    expH_rj = np.exp(-1j * (1.0 - 1j * gam_rj) * (proj_rj.E_ho - mu_rj) * dt_rj) * proj_rj.mask
    amp_rj = np.sqrt(gam_rj * kBT_rj * dt_rj) * proj_rj.mask
    acc_rj = np.zeros_like(proj_rj.E_ho)
    ns_rj = 0
    for st in range(3200):
        c_rj = expH_rj * c_rj + amp_rj * (rng_rj.standard_normal(c_rj.shape) + 1j * rng_rj.standard_normal(c_rj.shape))
        if st >= 1200 and st % 5 == 0:
            acc_rj += np.abs(c_rj) ** 2
            ns_rj += 1
    mb = proj_rj.mask > 0.5
    rj_ratio = float(np.mean((acc_rj[mb] / ns_rj) * (proj_rj.E_ho[mb] - mu_rj) / kBT_rj))
    assert abs(rj_ratio - 1.0) < 0.05, f"Rayleigh-Jeans ratio off: {rj_ratio}"

    print(f"  polylog_32 max rel err vs quad : {max_g32_err:.2e} (< 1e-9 PASS)")
    print(f"  dE_th/dn = H_th max rel err    : {max_antideriv_err:.2e} (< 1e-8 PASS)")
    print(f"  Ramp H_th(T=128.5nK) interp err: {t_interp_err:.2e} (< 2e-3 PASS)")
    print(f"  Oblate Gaussian f(kappa=2)     : num={f_num:.5f} vs exact={f_exact:.5f} (rel={rel_dip:.4f} PASS)")
    print(f"  HO-SPGPE Rayleigh-Jeans ({proj_rj.n_modes}m): {rj_ratio:.4f} (exact 1.0000 PASS) [{time.time()-t0:.1f}s]", flush=True)

    # -------------------------------------------------------------------------
    # Job specifications for Modules 1–5 (executed in ONE unified pool with LPT scheduling)
    # -------------------------------------------------------------------------
    G_STD = (72, 28, 28, 18.0, 7.0, 7.0)
    dec_idxs = [19, 20, 21, 22, 23, 24, 25, 26]
    p1_decay_jobs = []
    for idx in dec_idxs:
        _, _, _, Nc, T = SOHMEN_FIG4[idx]
        p1_decay_jobs.append((f"sb23_#{idx}", Nc, T, AS_SB23, ADD_SB23, "sb_box", G_STD, True, False))
    p1_other_jobs = []
    for idx in [5, 6, 7, 9, 15]:
        _, _, _, Nc, T = SOHMEN_FIG4[idx]
        p1_other_jobs.append((f"sb23_#{idx}", Nc, T, AS_SB23, ADD_SB23, "sb_box", G_STD, True, False))
    p1_other_jobs.append(("T0_#9",  SOHMEN_FIG4[9][3],  0.0, AS_SB23, ADD_SB23, "sb_box", G_STD, True, False))
    p1_other_jobs.append(("T0_#23", SOHMEN_FIG4[23][3], 0.0, AS_SB23, ADD_SB23, "sb_box", G_STD, True, False))
    AS_SWEEP = [85.0, 87.0, 88.0, 89.0, 89.58, 90.0, 90.5, 91.5]
    for a_s in AS_SWEEP:
        p1_other_jobs.append((f"as{a_s}_#9",  SOHMEN_FIG4[9][3],  SOHMEN_FIG4[9][4],  a_s, ADD_164DY_A0, "sb_box", G_STD, True, False))
        p1_other_jobs.append((f"as{a_s}_#23", SOHMEN_FIG4[23][3], SOHMEN_FIG4[23][4], a_s, ADD_164DY_A0, "sb_box", G_STD, True, False))
    for mode in ("kck_extrap", "aybar_exact"):
        p1_other_jobs.append((f"{mode}_#9",  SOHMEN_FIG4[9][3],  SOHMEN_FIG4[9][4],  89.58, ADD_164DY_A0, mode, G_STD, True, False))
        p1_other_jobs.append((f"{mode}_#23", SOHMEN_FIG4[23][3], SOHMEN_FIG4[23][4], 89.58, ADD_164DY_A0, mode, G_STD, True, False))
    for idx in [21, 22]:
        _, _, _, Nc, T = SOHMEN_FIG4[idx]
        p1_other_jobs.append((f"per7_#{idx}",    Nc, T, AS_SB23, ADD_SB23, "sb_box", (72, 28, 28, 18.0, 7.0, 7.0),   False, False))
        p1_other_jobs.append((f"per10_#{idx}",   Nc, T, AS_SB23, ADD_SB23, "sb_box", (72, 40, 40, 18.0, 10.0, 10.0), False, False))
        p1_other_jobs.append((f"per12_#{idx}",   Nc, T, AS_SB23, ADD_SB23, "sb_box", (72, 48, 48, 18.0, 12.0, 12.0), False, False))
        p1_other_jobs.append((f"iso89_#{idx}",   Nc, T, 89.00,   ADD_164DY_A0, "sb_box", G_STD, True, False))
        p1_other_jobs.append((f"isoQ5a_#{idx}",  Nc, T, AS_SB23, ADD_SB23, "sb_box", G_STD, True, True))
    hyst_specs = [
        (112.0, [7500, 9500, 11121, 13500, 15500]),
        (68.5,  [9500, 11218, 13000, 14500, 15500, 16500]),
    ]

    p2_jobs = [
        ("Birth #9 | tegpe_kck",          11121, 112.0, "tegpe_kck",             None,    AS_SB23, ADD_SB23),
        ("Birth #9 | tegpe_trapped",      11121, 112.0, "tegpe_trapped",         None,    AS_SB23, ADD_SB23),
        ("Birth #9 | full_hfb_contact",   11121, 112.0, "full_hfb_contact_only", None,    AS_SB23, ADD_SB23),
        ("Birth #9 | full_hfb",           11121, 112.0, "full_hfb",              None,    AS_SB23, ADD_SB23),
        ("Birth #9 | full_hfb (Nth=80k)", 11121, 112.0, "full_hfb",              80000.0, AS_SB23, ADD_SB23),
        ("Death #23| full_hfb",           11218,  68.5, "full_hfb",              None,    AS_SB23, ADD_SB23),
        ("Decay #21| full_hfb",           13392,  76.6, "full_hfb",              None,    AS_SB23, ADD_SB23),
        ("Decay #22| full_hfb",           12164,  69.6, "full_hfb",              None,    AS_SB23, ADD_SB23),
        ("Birth #9 | HFB a_s=85.0",       11121, 112.0, "full_hfb",              None,    85.00,   ADD_164DY_A0),
        ("Death #23| HFB a_s=85.0",       11218,  68.5, "full_hfb",              None,    85.00,   ADD_164DY_A0),
        ("Birth #9 | HFB a_s=89.58",      11121, 112.0, "full_hfb",              None,    89.58,   ADD_164DY_A0),
        ("Death #23| HFB a_s=89.58",      11218,  68.5, "full_hfb",              None,    89.58,   ADD_164DY_A0),
    ]
    p2_order = p2_jobs[8:] + p2_jobs[5:8] + p2_jobs[:5]

    p3_jobs = [
        ("Kohn BEC (11.2k, T=0, as=95)",   11218,   0.0, 95.00, 0.0,  0.0),
        ("Nc=11.1k, T=0 (BEC)",            11121,   0.0, AS_SB23, 0.0, 0.0),
        ("Death #23 (11.2k, 68.5nK, BEC)", 11218,  68.5, AS_SB23, 0.0, 0.0),
        ("Nc=11.1k, T=85nK (near soft)",   11121,  85.0, AS_SB23, 0.0, 0.0),
        ("Birth #9 (11.1k, 112nK, SS)",    11121, 112.0, AS_SB23, 0.35, np.pi),
        ("Birth #5 (6.0k, 122.7nK, BEC)",   5997, 122.7, AS_SB23, 0.0, 0.0),
        ("Birth #6 (7.5k, 116.5nK, BEC)",   7522, 116.5, AS_SB23, 0.0, 0.0),
        ("Decay #21 (13.4k, 76.6nK, SS)",  13392,  76.6, AS_SB23, 0.35, 0.0),
    ]
    p3_order = [p3_jobs[4], p3_jobs[7], p3_jobs[0], p3_jobs[1], p3_jobs[2], p3_jobs[3], p3_jobs[5], p3_jobs[6]]

    spgpe_eq_jobs = [
        ("Bare88.8 HO-SPGPE T=112nK",        112.0, 6.2, AS_SB23, False, 0.18, 101),
        ("Bare88.8 HO-SPGPE T=68.5nK",        68.5, 5.6, AS_SB23, False, 0.18, 201),
        ("STeGPE88.8 HO-SPGPE T=68.5nK",      68.5, 5.8, AS_SB23, True,  0.18, 401),
        ("STeGPE88.8 eq T=112 mu=6.2",       112.0, 6.2, AS_SB23, True,  0.18, 501),
        ("STeGPE88.8 eq T=112 mu=6.8",       112.0, 6.8, AS_SB23, True,  0.18, 301),
    ]
    spgpe_ramp_jobs = [
        ("STeGPE88.8 fast-ramp 120ms", 6.8, 0.12, 0.14, 700 + k) for k in range(3)
    ]

    p5_labels = [
        "Birth #9 (11.1k, 112nK, 26ms, R=30, y)",
        "Birth #9 (11.1k, 112nK, 35ms, R=40, z)",
        "Death #23 (11.2k, 68.5nK, 26ms, R=30, y)",
        "Decay #21 (13.4k, 76.6nK, 26ms, R=30, y)",
        "Bench #1 (0, 148nK, sat HF, 26ms)",
    ]
    p5_groups = [
        (11121, 112.0, [
            ("Birth #9 (11.1k, 112nK, 26ms, R=30, y)", 26.0, 30.0, "y"),
            ("Birth #9 (11.1k, 112nK, 35ms, R=40, z)", 35.0, 40.0, "z"),
        ]),
        (11218, 68.5, [("Death #23 (11.2k, 68.5nK, 26ms, R=30, y)", 26.0, 30.0, "y")]),
        (13392, 76.6, [("Decay #21 (13.4k, 76.6nK, 26ms, R=30, y)", 26.0, 30.0, "y")]),
        (0,    148.0, [("Bench #1 (0, 148nK, sat HF, 26ms)",         26.0, 35.0, "y")]),
    ]

    t_pool = time.time()
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        # LPT submission: start the 3 slowest fast-ramp jobs + 8 short decay points first so L_3/Gamma_1
        # are fitted within a few seconds and the 4 loss jobs enter the FRONT of the queue (zero tail stall!).
        f_rmp = [ex.submit(_worker_p4_spgpe_ramp, j) for j in spgpe_ramp_jobs]
        f_p1_dec = [ex.submit(_worker_p1, j) for j in p1_decay_jobs]

        # Compute fast 2D unsaturated t_h=1ms TOF benchmark in main thread while decay points finish
        t_s = 0.026
        sig1 = np.sqrt(KB * 148.0 * 1e-9 / MASS_DY) * t_s * 1e6
        u = (np.arange(224) - 112) * (600.0 / 224)
        U1, U2 = np.meshgrid(u, u, indexing="ij")
        R = np.sqrt(U1**2 + U2**2)
        z_tr = 0.65
        g3_tr = sum(z_tr**k / k**3 for k in range(1, 200))
        N_tr = 60000.0
        img = (N_tr / (2 * np.pi * sig1**2 * g3_tr)) * polylog_2(z_tr * np.exp(-0.5 * R**2 / sig1**2))
        m_u = (R >= 35.0) & (R <= 240.0)
        sol_u = least_squares(lambda p: p[0] * polylog_2(np.exp(-0.5 * R[m_u] ** 2 / p[1] ** 2)) - img[m_u], [img.max(), sig1], bounds=([0, 10], [np.inf, 300]))
        dNc_unsat = float(N_tr - 2 * np.pi * sol_u.x[1] ** 2 * sol_u.x[0] * 1.202056903159594)

        # Collect the 8 short decay points -> fit L_3 & Gamma_1 -> submit loss jobs near front of LPT queue
        p1_res = {}
        for f in f_p1_dec:
            r = f.result()
            p1_res[r["tag"]] = r
        rs, n2m = [], []
        for k in range(len(dec_idxs) - 1):
            i1, i2 = dec_idxs[k], dec_idxs[k + 1]
            t1, _, _, N1, _ = SOHMEN_FIG4[i1]
            t2, _, _, N2, _ = SOHMEN_FIG4[i2]
            rs.append(-math.log(N2 / N1) / (t2 - t1))
            n2m.append(0.5 * (p1_res[f"sb23_#{i1}"]["n2_avg"] + p1_res[f"sb23_#{i2}"]["n2_avg"]) / 1e40)
        rs, n2m = np.array(rs), np.array(n2m)
        A_l = np.column_stack([np.ones_like(n2m), n2m])
        c_l, _, _, _ = np.linalg.lstsq(A_l, rs, rcond=None)
        G1_fit, L3_fit = float(c_l[0]), float(c_l[1] * 1e-40)
        R2_fit = float(1.0 - np.sum((rs - A_l @ c_l) ** 2) / np.sum((rs - rs.mean()) ** 2))

        loss_jobs = [
            ("Conservative check (L3=0, 50ms)",         0.0,     0.0,    0.0,    0.050),
            ("Undamped exact Sohmen L3 (75ms)",         L3_fit,  G1_fit, 0.0,    0.075),
            ("Damped Sohmen L3 (g=7.5e-3, 100ms)",      L3_fit,  G1_fit, 0.0075, 0.100),
            ("Undamped 14x bound L3 (75ms)",            1.3e-41, G1_fit, 0.0,    0.075),
        ]
        # Submit remaining jobs in longest-first (LPT) order: SPGPE eq, loss, BdG, HFB, hysteresis, TOF, TeGPE
        f_sp = [ex.submit(_worker_p4_spgpe, j) for j in spgpe_eq_jobs]
        f_loss = [ex.submit(_worker_p4_loss, loss_jobs[i]) for i in (2, 1, 3, 0)]
        f_p3 = [ex.submit(_worker_p3, j) for j in p3_order]
        f_p2 = [ex.submit(_worker_p2, j) for j in p2_order]
        f_hyst = [
            ex.submit(_worker_hyst_branch, (T_h, d_h, ncs_h))
            for T_h, ncs_h in reversed(hyst_specs)
            for d_h in ("out", "in")
        ]
        f_p5 = [ex.submit(_worker_p5_group, g) for g in p5_groups]
        p1_other_sorted = sorted(p1_other_jobs, key=lambda j: j[6][1] * j[6][2], reverse=True)
        f_p1_oth = [ex.submit(_worker_p1, j) for j in p1_other_sorted]

        # Collect Module 1 results and print Module 1
        for f in f_p1_oth:
            r = f.result()
            p1_res[r["tag"]] = r
        hyst_branches = {(r[0], r[1]): r[2] for r in (f.result() for f in f_hyst)}
        hyst_res = [
            (T_h, [(Nc, hyst_branches[(T_h, "in")][Nc][0], hyst_branches[(T_h, "out")][Nc][0],
                    (hyst_branches[(T_h, "out")][Nc][1] - hyst_branches[(T_h, "in")][Nc][1]) / Nc) for Nc in ncs_h])
            for T_h, ncs_h in hyst_specs
        ]
        t_m1 = time.time() - t_pool

        print("\n--- MODULE 1: PILLAR 1 (3D TeGPE, a_s CONDITIONALITY, BOX/PARAM CONTROLS, HYSTERESIS & L_3) ---", flush=True)
        print("  [Sohmen Fig. 4 key points at fitted eps_dd=1.460 (SB23 a_s=88.82, a_dd=129.67 a0; isolated 72x28x28)]:")
        for idx in [5, 6, 7, 9, 15, 20, 21, 22, 23]:
            r = p1_res[f"sb23_#{idx}"]
            th, mexp, sm, Nc, T = SOHMEN_FIG4[idx]
            print(f"    #{idx:2d} (t={th:4.2f}s, Nc={Nc:5d}, T={T:5.1f}nK): M_exp={mexp:.4f}({sm:.4f}) | M_eq={r['M']:.4f} M_p30={r['M30']:.4f} km={r['km']:.2f}")
        dM_T0 = p1_res["T0_#9"]["M"] - p1_res["T0_#23"]["M"]
        dM_sb = p1_res["sb23_#9"]["M"] - p1_res["sb23_#23"]["M"]
        dM_sb30 = p1_res["sb23_#9"]["M30"] - p1_res["sb23_#23"]["M30"]
        print(f"  Matched Nc~1.12e4 contrast gap (#9 - #23) at fitted eps=1.460: T=0 -> {dM_T0:+.4f} | TeGPE -> {dM_sb:+.4f} (PSF30 {dM_sb30:+.4f}, exp +0.3563)")
        assert abs(dM_T0) < 0.005, f"T=0 contrast difference should vanish: {dM_T0}"
        assert 0.35 < dM_sb < 0.50 and 0.30 < dM_sb30 < 0.42

        print("  [Scattering-length conditionality sweep at physical 164Dy a_dd=130.78 a0 (exp a_s=85(5) a0)]:")
        for a_s in AS_SWEEP:
            r9, r23 = p1_res[f"as{a_s}_#9"], p1_res[f"as{a_s}_#23"]
            dM_r = r9["M"] - r23["M"]
            dM_30 = r9["M30"] - r23["M30"]
            print(f"    a_s={a_s:5.2f} a0 (eps={ADD_164DY_A0/a_s:.4f}): #9={r9['M']:.4f} #23={r23['M']:.4f} | dM={dM_r:+.4f} (PSF30 {dM_30:+.4f}, {100*dM_30/0.3563:5.1f}% of exp)")
        for mode in ("kck_extrap", "aybar_exact"):
            r9, r23 = p1_res[f"{mode}_#9"], p1_res[f"{mode}_#23"]
            dM_r = r9["M"] - r23["M"]
            dM_30 = r9["M30"] - r23["M30"]
            print(f"    a_s=89.58 ({mode:11s}): #9={r9['M']:.4f} #23={r23['M']:.4f} | dM={dM_r:+.4f} (PSF30 {dM_30:+.4f}, {100*dM_30/0.3563:5.1f}% of exp)")
        assert p1_res["as85.0_#9"]["M"] - p1_res["as85.0_#23"]["M"] < 0.08
        assert p1_res["as89.58_#9"]["M"] - p1_res["as89.58_#23"]["M"] > 0.34
        assert p1_res["as91.5_#9"]["M"] - p1_res["as91.5_#23"]["M"] < 0.02

        print("  [Periodic-box vs isolated & parameter-sensitivity controls for Decay #21 and #22 (SB23 Fig.3 M=0.352, Fig.1b #22>0.2)]:")
        for lbl, k21, k22 in [
            ("Periodic 18x7x7  (eps=1.460)", "per7_#21",   "per7_#22"),
            ("Periodic 18x10x10(eps=1.460)", "per10_#21",  "per10_#22"),
            ("Periodic 18x12x12(eps=1.460)", "per12_#21",  "per12_#22"),
            ("Isolated 18x7x7  (eps=1.460)", "sb23_#21",   "sb23_#22"),
            ("Isolated a=89.0,add=130.78(1.469)", "iso89_#21", "iso89_#22"),
            ("Isolated eps=1.460, Q5=1+1.5e^2",  "isoQ5a_#21", "isoQ5a_#22"),
        ]:
            r21, r22 = p1_res[k21], p1_res[k22]
            print(f"    {lbl:34s}: #21 M={r21['M']:.4f} (pk={r21['peak']:.3f}) | #22 M={r22['M']:.4f}")
        assert p1_res["per7_#21"]["M"] > 0.70 and 0.28 < p1_res["per12_#21"]["M"] < 0.33
        assert p1_res["per12_#22"]["M"] < 0.04 and p1_res["sb23_#22"]["M"] < 0.03
        assert 0.32 < p1_res["iso89_#21"]["M"] < 0.38 and p1_res["iso89_#22"]["M"] > 0.20

        print("  [Equilibrium hysteresis (M_out - M_in) at fitted eps_dd=1.460]:")
        for T_h, rows in hyst_res:
            s_str = ", ".join(f"Nc={nc}:{mo-mi:+.4f}" for nc, mi, mo, _ in rows)
            print(f"    T={T_h:5.1f}nK: {s_str}")
            if T_h == 112.0:
                d11 = [mo - mi for nc, mi, mo, _ in rows if nc == 11121][0]
                assert abs(d11) < 0.01
            if T_h == 68.5:
                d11 = [mo - mi for nc, mi, mo, _ in rows if nc == 11218][0]
                diffs_68 = [mo - mi for _, mi, mo, _ in rows]
                assert abs(d11) < 0.01 and max(diffs_68) > 0.02 and min(diffs_68) > -0.01

        print(f"  [Live 3-body loss regression t_h>=1.0s]: Gamma_1={G1_fit:.4f} s^-1, L_3={L3_fit:.3e} m^6/s, R^2={R2_fit:.4f} [{t_m1:.1f}s]", flush=True)
        assert R2_fit > 0.96 and 5e-43 < L3_fit < 2e-42 and 0.05 < G1_fit < 0.085

        # Collect Module 2 results and print Module 2
        p2_res = {f.result()["label"]: f.result() for f in f_p2}
        t_m2 = time.time() - t_pool
        print("\n--- MODULE 2: PILLAR 2 (SELF-CONSISTENT 3D HFB + MACROSCOPIC THERMAL CLOUD) ---", flush=True)
        for lbl, *_ in p2_jobs:
            r = p2_res[lbl]
            print(f"  {lbl:30s}: M_c={r['M_c']:.4f} M_p30={r['M_p30']:.4f} M_raw={r['M_raw']:.4f} M_sub={r['M_sub']:.4f} | Nth={r['N_th']:6.0f} Nth75={r['N_th_75']:5.0f} | gnth={r['g_nth_nK']:.2f} Pdd={r['Pdd_th_nK']:+.2f} nK")
        dMsub_hfb85 = p2_res["Birth #9 | HFB a_s=85.0"]["M_sub"] - p2_res["Death #23| HFB a_s=85.0"]["M_sub"]
        dMsub_hfb896 = p2_res["Birth #9 | HFB a_s=89.58"]["M_sub"] - p2_res["Death #23| HFB a_s=89.58"]["M_sub"]
        print(f"  HFB a_s conditionality (a_dd=130.78): dM_sub(85.0 a0)={dMsub_hfb85:+.4f} vs dM_sub(89.58 a0)={dMsub_hfb896:+.4f}")
        assert max(p2_res["Birth #9 | full_hfb"]["ideal_err"]) < 1e-4
        assert p2_res["Birth #9 | tegpe_trapped"]["M_c"] < p2_res["Birth #9 | tegpe_kck"]["M_c"]
        assert p2_res["Birth #9 | full_hfb"]["M_c"] > p2_res["Birth #9 | full_hfb_contact"]["M_c"] > p2_res["Birth #9 | tegpe_trapped"]["M_c"]
        assert p2_res["Death #23| full_hfb"]["M_c"] < 0.03 and p2_res["Decay #22| full_hfb"]["M_c"] < 0.05
        assert p2_res["Birth #9 | full_hfb"]["M_raw"] < 0.25 and p2_res["Birth #9 | full_hfb"]["M_sub"] > 0.34
        assert dMsub_hfb85 < 0.0 and dMsub_hfb896 > 0.32
        print(f"  HFB ideal-gas limit err = {p2_res['Birth #9 | full_hfb']['ideal_err'][0]:.2e} (< 1e-4 PASS) [{t_m2:.1f}s]", flush=True)

        # Collect Module 3 results and print Module 3
        p3_res = {f.result()["label"]: f.result() for f in f_p3}
        t_m3 = time.time() - t_pool
        print("\n--- MODULE 3: PILLAR 3 (3D TRAPPED HO-GALERKIN BdG & THERMAL ROTONS, eps_dd=1.460) ---", flush=True)
        for lbl, *_ in p3_jobs:
            r = p3_res[lbl]
            kh = f"{r['kohn_Hz']:5.2f}" if r["kohn_Hz"] else "  ---"
            re = f"{r['rot_even_Hz']:5.1f}" if r["rot_even_Hz"] else "  ---"
            ro = f"{r['rot_odd_Hz']:5.1f}" if r["rot_odd_Hz"] else "  ---"
            print(f"  {lbl:31s}: Kohn={kh} w_e={re} w_o={ro}Hz | S_rot={r['S_rot']:6.1f} M_coh={r['M_coh']:.4f} M_flc30={r['M_fluc30']:.4f} | se={r['sig_even']:.3f} so={r['sig_odd']:.3f} DW={r['dw']:.3f} | fsum={100*r['fsum_frac']:5.1f}% NBog={r['N_bog_lowk']:4.0f}")
        assert abs(p3_res["Kohn BEC (11.2k, T=0, as=95)"]["kohn_Hz"] - 36.0) < 0.6
        assert 0.96 <= p3_res["Death #23 (11.2k, 68.5nK, BEC)"]["fsum_frac"] <= 1.04
        assert p3_res["Nc=11.1k, T=0 (BEC)"]["rot_even_Hz"] > p3_res["Death #23 (11.2k, 68.5nK, BEC)"]["rot_even_Hz"] > p3_res["Nc=11.1k, T=85nK (near soft)"]["rot_even_Hz"]
        assert 0.08 < p3_res["Birth #5 (6.0k, 122.7nK, BEC)"]["M_fluc30"] < 0.14
        assert 0.09 < p3_res["Birth #6 (7.5k, 116.5nK, BEC)"]["M_fluc30"] < 0.15
        assert p3_res["Birth #9 (11.1k, 112nK, SS)"]["sig_odd"] > 4.0 * p3_res["Birth #9 (11.1k, 112nK, SS)"]["sig_even"]
        print(f"  Kohn, f-sum, roton softening & Goldstone/Higgs split verified [{t_m3:.1f}s]", flush=True)

        # Collect Module 4 results and print Module 4
        p4_rmp = [f.result() for f in f_rmp]
        p4_sp = {f.result()["name"]: f.result() for f in f_sp}
        p4_loss = {f.result()["name"]: f.result() for f in f_loss}
        t_m4 = time.time() - t_pool
        print("\n--- MODULE 4: PILLAR 4 (REAL-TIME 3D LOSSY DECAY & 3D HO-SPGPE EQ + FAST RAMP) ---", flush=True)
        for nm, *_ in loss_jobs:
            r = p4_loss[nm]
            print(f"  [Loss]  {nm:36s}: Nc={r['Nc1']:6.0f} | M_dyn={r['M_dyn']:.4f} M_eq={r['M_eq']:.4f} dM={r['dM']:+.4f}")
        assert abs(p4_loss["Conservative check (L3=0, 50ms)"]["dM"]) < 0.005
        assert abs(p4_loss["Undamped exact Sohmen L3 (75ms)"]["dM"]) < 0.010
        assert abs(p4_loss["Damped Sohmen L3 (g=7.5e-3, 100ms)"]["dM"]) < 0.015
        assert p4_loss["Undamped 14x bound L3 (75ms)"]["dM"] > -0.04

        for nm in ["Bare88.8 HO-SPGPE T=112nK", "Bare88.8 HO-SPGPE T=68.5nK", "STeGPE88.8 HO-SPGPE T=68.5nK"]:
            r = p4_sp[nm]
            print(f"  [SPGPE] {nm:36s}: N_C={r['NC']:6.0f} | M={r['M']:.4f} +/- {r['M_std']:.4f}")

        r62 = p4_sp["STeGPE88.8 eq T=112 mu=6.2"]
        r68 = p4_sp["STeGPE88.8 eq T=112 mu=6.8"]
        nc_eq62, m_eq62, nl_eq62 = r62["NC"], r62["M"], r62["Nlow"]
        nc_eq68, m_eq68, nl_eq68 = r68["NC"], r68["M"], r68["Nlow"]
        print(f"  [SPGPE] STeGPE88.8 eq T=112 mu=6.2          : N_C={nc_eq62:6.0f} (N_low={nl_eq62:5.0f}) | M_eq={m_eq62:.4f} +/- {r62['M_std']:.4f}")
        print(f"  [SPGPE] STeGPE88.8 eq T=112 mu=6.8          : N_C={nc_eq68:6.0f} (N_low={nl_eq68:5.0f}) | M_eq={m_eq68:.4f} +/- {r68['M_std']:.4f}")

        # Analyze 3-seed fast-ramp trajectories in matched-NC active growth window & post-ramp settled window
        arr_r = np.array([r["traj"] for r in p4_rmp])  # (3, n_t, 5): t_s, T_nK, NC, Nlow, M
        nc_eq_pts = np.array([nc_eq62, nc_eq68])
        m_eq_pts = np.array([m_eq62, m_eq68])
        g_ms, g_ncs, g_nls, h_ms, h_ncs, h_nls = [], [], [], [], [], []
        for k in range(arr_r.shape[0]):
            t_ms = arr_r[k, :, 0] * 1000.0
            ncs = arr_r[k, :, 2]
            nls = arr_r[k, :, 3]
            ms = arr_r[k, :, 4]
            w_grow = (ncs >= 11500.0) & (ncs <= 14500.0)
            w_hold = (t_ms >= 180.0) & (t_ms <= 260.0)
            g_ms.append(float(np.mean(ms[w_grow]))); g_ncs.append(float(np.mean(ncs[w_grow]))); g_nls.append(float(np.mean(nls[w_grow])))
            h_ms.append(float(np.mean(ms[w_hold]))); h_ncs.append(float(np.mean(ncs[w_hold]))); h_nls.append(float(np.mean(nls[w_hold])))
        nc_g, nl_g = float(np.mean(g_ncs)), float(np.mean(g_nls))
        m_g, se_g = float(np.mean(g_ms)), float(np.std(g_ms, ddof=1) / np.sqrt(len(g_ms)))
        meq_g = float(np.interp(nc_g, nc_eq_pts, m_eq_pts))
        dM_ramp_grow = m_g - meq_g

        nc_h, nl_h = float(np.mean(h_ncs)), float(np.mean(h_nls))
        m_h, se_h = float(np.mean(h_ms)), float(np.std(h_ms, ddof=1) / np.sqrt(len(h_ms)))
        meq_h = float(np.interp(nc_h, nc_eq_pts, m_eq_pts))
        dM_ramp_hold = m_h - meq_h
        print(f"  [Ramp]  Fast-ramp growth (NC 11.5-14.5k, 3s): N_C={nc_g:6.0f} (N_low={nl_g:5.0f}) | M_ramp={m_g:.4f}+/-{se_g:.4f} vs M_eq={meq_g:.4f} -> dM={dM_ramp_grow:+.4f}")
        print(f"  [Ramp]  Fast-ramp hold   (180-260ms, 3s)    : N_C={nc_h:6.0f} (N_low={nl_h:5.0f}) | M_ramp={m_h:.4f}+/-{se_h:.4f} vs M_eq={meq_h:.4f} -> dM={dM_ramp_hold:+.4f}")

        assert p4_sp["Bare88.8 HO-SPGPE T=112nK"]["M"] < 0.10
        assert m_eq68 > p4_sp["Bare88.8 HO-SPGPE T=112nK"]["M"]
        assert m_eq68 > p4_sp["STeGPE88.8 HO-SPGPE T=68.5nK"]["M"]
        assert -0.02 < dM_ramp_grow < 0.08 and abs(dM_ramp_hold) < 0.04
        print(f"  Loss adiabaticity & SPGPE C/I-region + fast-ramp checks passed [{t_m4:.1f}s]", flush=True)

        # Collect Module 5 results and print Module 5
        p5_res = {}
        for f in f_p5:
            for r in f.result():
                p5_res[r["label"]] = r
        t_m5 = time.time() - t_pool

    print("\n--- MODULE 5: PILLAR 5 (SELF-CONSISTENT 3D HF BALLISTIC TOF N_c BIAS) ---", flush=True)
    for lbl in p5_labels:
        r = p5_res[lbl]
        print(f"  {lbl:42s}: mu={r['mu_nK']:4.1f}nK N_id={r['N_id']:6.0f} N_HF={r['N_HF']:6.0f} N_chk={r['N_chk']:6.0f} N_fit={r['N_fit']:6.0f} | dNc_HF={r['dNc_HF']:+6.0f} T_fit={r['T_fit']:5.1f}nK")
        assert abs(r["N_HF"] - r["N_chk"]) / max(r["N_HF"], 1.0) < 2e-3
    print(f"  Unsaturated z=0.65 (148nK, N=60k) fit z=1 : dNc_inferred = {dNc_unsat:+.0f} (matches negative sign at t_h=1ms!) [{t_m5:.1f}s]")

    b9 = p5_res["Birth #9 (11.1k, 112nK, 26ms, R=30, y)"]
    b9_35 = p5_res["Birth #9 (11.1k, 112nK, 35ms, R=40, z)"]
    d23 = p5_res["Death #23 (11.2k, 68.5nK, 26ms, R=30, y)"]
    diff_dNc_HF = b9["dNc_HF"] - d23["dNc_HF"]
    assert abs(b9["dNc_HF"] - b9_35["dNc_HF"]) < 50.0
    assert diff_dNc_HF > 500.0
    assert dNc_unsat < -1000.0

    # -------------------------------------------------------------------------
    # FINAL SUMMARY
    # -------------------------------------------------------------------------
    print("\n=== ALL PC-002749 VERIFICATION CHECKS PASSED ===")
    print(f"  Sohmen exp Delta M (#9 - #23)            : +0.3563 +/- 0.0143")
    print(f"  T=0 3D eGPE Delta M (eps=1.460)          : {dM_T0:+.4f} (fails completely)")
    print(f"  TeGPE a_s-conditionality (a_dd=130.78 a0): 85a0={p1_res['as85.0_#9']['M']-p1_res['as85.0_#23']['M']:+.4f} | 88a0={p1_res['as88.0_#9']['M']-p1_res['as88.0_#23']['M']:+.4f} | 89.58a0(fit)={p1_res['as89.58_#9']['M']-p1_res['as89.58_#23']['M']:+.4f} | 90.5a0={p1_res['as90.5_#9']['M']-p1_res['as90.5_#23']['M']:+.4f} | 91.5a0={p1_res['as91.5_#9']['M']-p1_res['as91.5_#23']['M']:+.4f}")
    print(f"  Equilibrium 3D TeGPE (fitted eps=1.460)  : {dM_sb:+.4f} raw / {dM_sb30:+.4f} PSF30")
    print(f"  Full 3D HFB (fitted eps=1.460; M_c/M_sub): {p2_res['Birth #9 | full_hfb']['M_c'] - p2_res['Death #23| full_hfb']['M_c']:+.4f} / {p2_res['Birth #9 | full_hfb']['M_sub'] - p2_res['Death #23| full_hfb']['M_sub']:+.4f} (at 85a0 M_sub: {dMsub_hfb85:+.4f})")
    print(f"  Pre-transition BdG M_fluc30 (#5/#6)      : {p3_res['Birth #5 (6.0k, 122.7nK, BEC)']['M_fluc30']:.4f} / {p3_res['Birth #6 (7.5k, 116.5nK, BEC)']['M_fluc30']:.4f} (exp 0.1018 / 0.1199)")
    print(f"  3-body loss dM (1x undamp/damp / 14x)    : {p4_loss['Undamped exact Sohmen L3 (75ms)']['dM']:+.4f} / {p4_loss['Damped Sohmen L3 (g=7.5e-3, 100ms)']['dM']:+.4f} / {p4_loss['Undamped 14x bound L3 (75ms)']['dM']:+.4f}")
    print(f"  Fast-ramp 3D HO-SPGPE dM (growth / hold) : {dM_ramp_grow:+.4f} +/- {se_g:.4f} / {dM_ramp_hold:+.4f} +/- {se_h:.4f}")
    print(f"  Differential TOF bias dNc_HF (#9 - #23)  : {diff_dNc_HF:+.0f} atoms (true N0 LOWER at Birth #9 -> opposes dM > 0)")
    print(f"Total runtime: {time.time()-t_all:.2f} s", flush=True)


if __name__ == "__main__":
    main()
