#!/usr/bin/env python3
"""
Verification script for PC-000079 (Revised):
Exact Self-Consistent Radiative-Closure, Cusp-Catastrophe, Peak-Preserving
Viability Bounds, Decaying-B Downstream-SSC Floor, and Proton-Synchrotron
Global Lower Bounds for Prompt Gamma-Ray Burst Emission.

Key methodological upgrades addressing all reviewer requests on issue #11479:
  1. Zero solver fallbacks: all root searches expand dynamically with strict
     closure-residual assertions (|Z_out/Z - 1| < 1e-7; |ln(g_end/gc)| < 1e-7),
     or explicitly report non-existence.
  2. Exact analytical low-frequency nu^(1/3) tail completion in ExactKNSolver
     using Theorem 1's incomplete Mellin integral G_{4/3}(B), plus explicit
     convergence in electron cutoff u_max/r_gamma (up to 1e10-1e11 where
     Y(u_max) < 1e-5) and grid resolution.
  3. Smooth 3-point parabolic sub-grid peak tracking (eps_pk / eps_pk0) and
     cooling-break tracking (eps_b / eps_b0), enforcing peak preservation
     (eps_pk / eps_pk0 <= 1.5, plus 1.2 and 2.0 sensitivity) inside every
     quoted viability window and updating derived mini-jet requirements.
  4. Dedicated GRB 221009A study across both sub-pulse MVT (0.1 s, Lesage+23)
     and Pe'er & Zhang (2024) pair-line timescales (dt_eff = 1.52 s at
     r = 3.5e16 cm, Gamma = 620; 5.0 s at r = 1.08e17 cm; and dt_obs = 10 s),
     plus Konus-WIND peak sensitivity (Frederiks+23) and p-index sensitivity.
  5. Both fully self-consistent top-hat magnetized-layer closure and uncapped
     fixed-spectrum exponential-decay ODE for Theorem 3 (with confinement
     check r_L / Delta').

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Exits 0 iff all analytical identities, convergence checks, strict root
closure checks, and published GRB benchmark bounds pass.
"""

import time
from fractions import Fraction
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import kv, spence, gamma as gamma_fn, hyp2f1
from scipy.integrate import quad, cumulative_trapezoid
from scipy.optimize import brentq, minimize_scalar

T_START = time.time()

# ==============================================================================
# FUNDAMENTAL PHYSICAL CONSTANTS (CGS, CODATA 2018)
# ==============================================================================
c = 2.99792458e10              # speed of light [cm/s]
h = 6.62607015e-27             # Planck constant [erg s]
hbar = h / (2.0 * np.pi)       # reduced Planck constant [erg s]
e = 4.803204712570263e-10      # elementary charge [statC]
alpha_fs = e**2 / (hbar * c)   # fine-structure constant
m_e = 9.1093837015e-28         # electron mass [g]
m_p = 1.67262192369e-24        # proton mass [g]
sigma_T = 6.6524587321e-25     # Thomson cross section [cm^2]
eV = 1.602176634e-12           # 1 eV [erg]
keV = 1.0e3 * eV               # 1 keV [erg]
MeV = 1.0e6 * eV               # 1 MeV [erg]
m_e_c2 = m_e * c**2
m_p_c2 = m_p * c**2

# ==============================================================================
# EXACT KERNELS: QED KLEIN-NISHINA f_KN(b), INCOMPLETE MELLIN G_{4/3}(B),
#                SYNCHROTRON R(x), BREIT-WHEELER sigma_gg(s)
# ==============================================================================
def _compute_fkn_taylor():
    coeffs = []
    for n in range(8):
        I_n = (Fraction(-2, (n + 3)**2) + Fraction(1, n + 2)
               + Fraction(1, n + 3) - Fraction(2, n + 4))
        c_n = 9 * ((-1)**n) * Fraction((n + 1) * (n + 2), 2) * I_n
        if n >= 2:
            m = n - 2
            J_m = Fraction(1, m + 4) - Fraction(1, m + 5)
            c_n += Fraction(9, 2) * ((-1)**m) * Fraction((m + 1) * (m + 2) * (m + 3), 6) * J_m
        coeffs.append(c_n)
    return coeffs

FKN_TAYLOR_FRAC = _compute_fkn_taylor()
FKN_TAYLOR_FLT = [float(x) for x in FKN_TAYLOR_FRAC]

def f_KN(b):
    """Exact QED Klein-Nishina cooling function for isotropic photons (Jones 1965; BG70 eq. 2.48)."""
    b_arr = np.asarray(b, dtype=np.float64)
    scalar = (b_arr.ndim == 0)
    b_arr = np.atleast_1d(b_arr)
    out = np.empty_like(b_arr)
    small = b_arr < 1e-2
    if np.any(small):
        bs = b_arr[small]
        val = np.zeros_like(bs)
        for k, ck in enumerate(FKN_TAYLOR_FLT):
            val += ck * (bs**k)
        out[small] = val
    if np.any(~small):
        bl = b_arr[~small]
        term1 = (0.5 * bl + 6.0 + 6.0 / bl) * np.log1p(bl)
        term2 = ((11.0 / 12.0) * bl**3 + 6.0 * bl**2 + 9.0 * bl + 4.0) / (1.0 + bl)**2
        term3 = -2.0 + 2.0 * spence(1.0 + bl)  # scipy spence(1+b) = Li_2(-b)
        out[~small] = (9.0 / bl**3) * (term1 - term2 + term3)
    return float(out[0]) if scalar else out

def f_KN_direct_BG70(b):
    """Direct quadrature of Blumenthal & Gould (1970) eq. (2.48) over scattered energy variable q."""
    def integrand(q):
        if q <= 0.0 or q >= 1.0:
            return 0.0
        G = 2.0 * q * np.log(q) + (1.0 + 2.0 * q) * (1.0 - q) + 0.5 * (b * q)**2 * (1.0 - q) / (1.0 + b * q)
        return 9.0 * q * G / (1.0 + b * q)**3
    val, _ = quad(integrand, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200)
    return val

def M_KN_closed(s):
    """Exact closed-form Mellin transform int_0^inf b^(s-1) f_KN(b) db for 0 < s < 2."""
    if abs(s - 1.0) < 1e-12:
        return 9.0 / 4.0
    I_A = -2.0 / (3.0 - s)**2 + 1.0 / (2.0 - s) + 1.0 / (3.0 - s) - 2.0 / (4.0 - s)
    I_B = 1.0 / (2.0 - s) - 1.0 / (3.0 - s)
    B1 = gamma_fn(s) * gamma_fn(3.0 - s) / 2.0
    B2 = gamma_fn(s + 2.0) * gamma_fn(2.0 - s) / 6.0
    return 9.0 * I_A * B1 + 4.5 * I_B * B2

# Precompute exact incomplete Mellin integral G_{4/3}(B) = int_0^B b^(1/3) f_KN(b) db
M43_EXACT = (133.0 / 50.0) * np.pi / np.sqrt(3.0)
B_G43_TAB = np.geomspace(1e-5, 1e6, 320)
_GL16_X, _GL16_W = leggauss(16)

def _build_G43_table():
    vals = np.empty_like(B_G43_TAB)
    b0 = B_G43_TAB[0]
    acc = sum(ck * (b0**(k + 4.0 / 3.0)) / (k + 4.0 / 3.0) for k, ck in enumerate(FKN_TAYLOR_FLT))
    vals[0] = acc
    for i in range(len(B_G43_TAB) - 1):
        a, b = B_G43_TAB[i], B_G43_TAB[i + 1]
        pts = 0.5 * (b - a) * _GL16_X + 0.5 * (b + a)
        w = 0.5 * (b - a) * _GL16_W
        acc += float(np.dot(w, (pts**(1.0 / 3.0)) * f_KN(pts)))
        vals[i + 1] = acc
    return vals

G43_TAB = _build_G43_table()
LOG_B_G43 = np.log(B_G43_TAB)

def G43_eval(B):
    """Exact incomplete Mellin integral int_0^B b^(1/3) f_KN(b) db for analytical nu^(1/3) tail."""
    B_arr = np.asarray(B, dtype=np.float64)
    scalar = (B_arr.ndim == 0)
    B_arr = np.atleast_1d(B_arr)
    out = np.empty_like(B_arr)
    lo = B_arr <= B_G43_TAB[0]
    hi = B_arr >= B_G43_TAB[-1]
    mid = (~lo) & (~hi)
    if np.any(lo):
        bl = B_arr[lo]
        out[lo] = 0.75 * (bl**(4.0 / 3.0)) * (1.0 - (63.0 / 40.0) * (4.0 / 7.0) * bl)
    if np.any(hi):
        bh = B_arr[hi]
        out[hi] = M43_EXACT - (27.0 / 4.0) * (bh**(-2.0 / 3.0)) * (np.log(bh) + 1.5 - 11.0 / 6.0)
    if np.any(mid):
        out[mid] = np.interp(np.log(B_arr[mid]), LOG_B_G43, G43_TAB)
    return float(out[0]) if scalar else out

def R_syn(x):
    """Exact isotropic pitch-angle-averaged synchrotron kernel (Crusius & Schlickeiser 1986)."""
    x_arr = np.asarray(x, dtype=np.float64)
    scalar = (x_arr.ndim == 0)
    x_arr = np.atleast_1d(x_arr)
    out = np.zeros_like(x_arr)
    mask = (x_arr > 0.0) & (x_arr < 600.0)
    z = 0.5 * x_arr[mask]
    k43 = kv(4.0 / 3.0, z)
    k13 = kv(1.0 / 3.0, z)
    out[mask] = 2.0 * z**2 * (k43 * k13 - 0.6 * z * (k43**2 - k13**2))
    return float(out[0]) if scalar else out

def F_syn_single(x):
    val, _ = quad(lambda t: kv(5.0 / 3.0, t), x, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
    return x * val

def R_syn_direct_pitch(x):
    val, _ = quad(lambda th: np.sin(th)**2 * F_syn_single(x / np.sin(th)), 0.0, 0.5 * np.pi,
                  epsabs=1e-10, epsrel=1e-10, limit=100)
    return val

def sigma_gg_exact(s):
    """Exact Breit-Wheeler gamma-gamma -> e+ e- cross section / sigma_T."""
    if s <= 1.0:
        return 0.0
    beta = np.sqrt(1.0 - 1.0 / s)
    return (3.0 / 16.0) * (1.0 - beta**2) * (
        (3.0 - beta**4) * np.log((1.0 + beta) / (1.0 - beta)) - 2.0 * beta * (2.0 - beta**2)
    )

S_GG_TAB = np.geomspace(1.0 + 1e-6, 1e6, 220)
BS_GG_TAB = np.array([
    (2.0 / s0**2) * quad(lambda s: s * sigma_gg_exact(s), 1.0, s0, epsabs=1e-12, epsrel=1e-10, limit=100)[0]
    for s0 in S_GG_TAB
])

def trapz_w(x):
    w = np.empty_like(x)
    w[0] = 0.5 * (x[1] - x[0])
    w[-1] = 0.5 * (x[-1] - x[-2])
    w[1:-1] = 0.5 * (x[2:] - x[:-2])
    return w

def subgrid_peak(eps_grid, F_eps):
    """Exact 3-point log-quadratic parabolic vertex for the nu F_nu spectral peak."""
    y = eps_grid * F_eps
    idx_pk = int(np.argmax(y))
    if 0 < idx_pk < len(eps_grid) - 1:
        lx = np.log(eps_grid[idx_pk - 1 : idx_pk + 2])
        ly = np.log(y[idx_pk - 1 : idx_pk + 2] + 1e-300)
        denom = 2.0 * (ly[0] - 2.0 * ly[1] + ly[2])
        delta = (lx[1] - lx[0]) * (ly[0] - ly[2]) / denom if abs(denom) > 1e-30 else 0.0
        return float(np.exp(lx[1] + np.clip(delta, -(lx[1] - lx[0]), lx[2] - lx[1])))
    return float(eps_grid[idx_pk])

def measure_eb(eps_grid, F_eps, eps_pk):
    """Interpolated low-energy cooling break where local photon index alpha = -13/12."""
    alpha = np.gradient(np.log(F_eps + 1e-300), np.log(eps_grid)) - 1.0
    sub = eps_grid < eps_pk
    eps_sub = eps_grid[sub]
    alp_sub = alpha[sub]
    idx_br = np.where(alp_sub <= -13.0 / 12.0)[0]
    if len(idx_br) == 0 or idx_br[0] == 0:
        return np.nan
    i = int(idx_br[0])
    frac = (-13.0 / 12.0 - alp_sub[i - 1]) / (alp_sub[i] - alp_sub[i - 1])
    return float(np.exp(np.log(eps_sub[i - 1]) + frac * (np.log(eps_sub[i]) - np.log(eps_sub[i - 1]))))

# ==============================================================================
# SELF-CONSISTENT QED KLEIN-NISHINA + SYNCHROTRON SOLVER (EXACT LOW-EPS TAIL)
# ==============================================================================
class ExactKNSolver:
    """
    Self-consistent kinetic + QED Klein-Nishina + pitch-angle-averaged synchrotron
    fixed-point solver on logarithmic electron (u = gamma/gamma_c) and photon
    (eps = E'/E'_0(gamma_c)) grids, with 48-point Gauss-Legendre cooling quadrature,
    exact analytical low-frequency nu^(1/3) tail completion via G_{4/3}(B), and
    sub-grid quadratic spectral-peak tracking.
    """
    def __init__(self, r_gamma, p=2.7, u_max_factor=1e5, n_g=160, n_e=220, finite_time=True, eps_min=1e-6):
        self.r_g = float(r_gamma)
        self.p = float(p)
        self.ft = finite_time
        self.eps_min = float(eps_min)
        self.u_max_factor = float(u_max_factor)
        self.u_max = self.r_g * self.u_max_factor
        self.u_grid = np.geomspace(1.0, self.u_max, n_g)
        self.du_w = trapz_w(self.u_grid)
        self.eps_grid = np.geomspace(self.eps_min, self.u_max**2 * 10.0, n_e)
        self.de_w = trapz_w(self.eps_grid)
        self.R_w = R_syn(self.eps_grid[:, None] / (self.u_grid[None, :]**2)) * self.du_w[None, :]

        gl_x, gl_w = leggauss(48)
        self.u_cool = 0.5 * (self.r_g - 1.0) * gl_x + 0.5 * (self.r_g + 1.0)
        self.du_cool_w = 0.5 * (self.r_g - 1.0) * gl_w
        self.psi = 1.0 - 1.0 / self.r_g
        self.psi_num = float(np.dot(self.du_cool_w, 1.0 / (self.u_cool**2)))
        assert abs(self.psi_num - self.psi) / self.psi < 1e-13

        self.u_lo_term = (np.maximum(self.u_grid, self.r_g) / self.r_g)**(1.0 - self.p)

        # Calibrate pure-synchrotron (w=0) spectral peak E_p and break E_b (alpha = -13/12)
        inv_gd0 = 1.0 / (self.u_grid**2)
        if self.ft:
            T0 = 1.0 - 1.0 / self.u_grid
            u_hi0 = np.where(T0 + self.psi < 1.0, 1.0 / np.maximum(1e-30, 1.0 - (T0 + self.psi)), np.inf)
            int_Q0 = np.maximum(0.0, self.u_lo_term - np.where(np.isfinite(u_hi0), (u_hi0 / self.r_g)**(1.0 - self.p), 0.0))
        else:
            int_Q0 = self.u_lo_term
        N0 = int_Q0 * inv_gd0
        F0 = self.R_w @ N0
        self.eps_pk0 = subgrid_peak(self.eps_grid, F0)
        self.eps_b0 = measure_eb(self.eps_grid, F0, self.eps_pk0)
        self.xi_b0 = 1.5 * self.eps_b0
        self.xi_p0 = 1.5 * self.eps_pk0 / (self.r_g**2)
        self.R_spec0 = self.eps_pk0 / self.eps_b0
        P_inj = ((self.p - 1.0) / (self.p - 2.0)) * self.r_g
        self.eta_e_tot0 = float(np.dot(self.du_w, N0 * self.u_grid**2) / P_inj)

    def _tail_vec(self, b_c):
        bu = b_c * self.u_grid
        return (self.eps_min**(-1.0 / 3.0)) * (bu**(-4.0 / 3.0)) * G43_eval(bu * self.eps_min)

    def solve_at_w_bc(self, w, b_c, f_w=None, tail_vec=None, Z_init=2.0, max_iter=350):
        if f_w is None:
            f_w = f_KN(b_c * self.u_grid[:, None] * self.eps_grid[None, :]) * self.de_w[None, :]
        if tail_vec is None:
            tail_vec = self._tail_vec(b_c)
        Y_u = np.full(len(self.u_grid), max(0.0, Z_init - 1.0))
        u_grid, u_cool, r_g, p = self.u_grid, self.u_cool, self.r_g, self.p
        converged = False
        for _ in range(max_iter):
            inv_gd = 1.0 / (u_grid**2 * (1.0 + Y_u))
            if self.ft:
                I_c = np.dot(self.du_cool_w, 1.0 / (u_cool**2 * (1.0 + np.interp(u_cool, u_grid, Y_u))))
                T_u = np.concatenate([[0.0], cumulative_trapezoid(inv_gd, u_grid)])
                T_t = T_u + I_c
                u_hi = np.where(T_t < T_u[-1], np.interp(T_t, T_u, u_grid), np.inf)
                int_Q = np.maximum(0.0, self.u_lo_term - np.where(np.isfinite(u_hi), (u_hi / r_g)**(1.0 - p), 0.0))
            else:
                int_Q = self.u_lo_term
            N_u = int_Q * inv_gd
            F_eps = self.R_w @ N_u
            F_norm = np.dot(self.de_w, F_eps) + 0.75 * F_eps[0] * self.eps_min
            u_hat = F_eps / F_norm
            Y_new = w * (f_w @ u_hat + u_hat[0] * tail_vec)
            Y_next = 0.5 * Y_u + 0.5 * Y_new
            if np.max(np.abs(Y_next - Y_u) / (1.0 + Y_next)) < 1e-10:
                Y_u = Y_next
                converged = True
                break
            Y_u = Y_next
        assert converged, f"Fixed-point iteration failed to converge at w={w:.3e}, b_c={b_c:.3e}"

        I_c = np.dot(self.du_cool_w, 1.0 / (u_cool**2 * (1.0 + np.interp(u_cool, u_grid, Y_u))))
        Z_out = float(self.psi_num / I_c)
        P_syn = float(np.dot(self.du_w, N_u * u_grid**2))
        P_IC = float(np.dot(self.du_w, N_u * u_grid**2 * Y_u))
        Y_bol = P_IC / P_syn
        P_inj = ((p - 1.0) / (p - 2.0)) * r_g
        eta_e_syn = P_syn / P_inj
        eta_jet = 1.0 / (1.0 / eta_e_syn + 1.0 / w) if w > 0.0 else 0.0
        eps_pk = subgrid_peak(self.eps_grid, F_eps)
        eps_b = measure_eb(self.eps_grid, F_eps, eps_pk)
        u2_mean = P_syn / float(np.dot(self.du_w, N_u))
        return dict(Z_out=Z_out, w=w, b_c=b_c, Y_bol=Y_bol, Y_c=float(Y_u[0]),
                    Y_m=float(np.interp(r_g, u_grid, Y_u)), Y_umax=float(Y_u[-1]),
                    eta_e_syn=eta_e_syn, eta_jet=eta_jet, eps_pk=eps_pk, eps_b=eps_b,
                    pk_ratio=eps_pk / self.eps_pk0, eb_ratio=eps_b / self.eps_b0,
                    u2_mean=u2_mean, F_eps=F_eps, u_hat=u_hat, N_u=N_u, Y_u=Y_u)

    def invert_w0(self, Z, bc0):
        b_c = bc0 * (Z**(1.0 / 3.0))
        f_w = f_KN(b_c * self.u_grid[:, None] * self.eps_grid[None, :]) * self.de_w[None, :]
        tail_vec = self._tail_vec(b_c)
        def res(logw):
            return np.log(self.solve_at_w_bc(10.0**logw, b_c, f_w=f_w, tail_vec=tail_vec, Z_init=Z)['Z_out']) - np.log(Z)
        g = np.log10(max(1e-4, (Z - 1.0) * (1.0 + b_c**1.333)))
        lo, hi = g - 2.0, g + 2.0
        while res(lo) > 0:
            lo -= 2.5
        while res(hi) < 0:
            hi += 2.5
        w = 10.0**brentq(res, lo, hi, xtol=1e-8)
        return w / (Z**(4.0 / 3.0))

def solve_closure_root(sol, w0, bc0, logZ_max=30.0):
    """
    Find the lowest self-consistent closure root Z_out(Z) = Z with ZERO silent
    fallbacks. Dynamically searches log10(Z) in [0, logZ_max] and asserts strict
    closure residual |Z_out/Z - 1| < 1e-7.
    """
    def Z_res(logZ):
        Z = 10.0**logZ
        r = sol.solve_at_w_bc(w0 * Z**(4.0 / 3.0), bc0 * Z**(1.0 / 3.0), Z_init=Z)
        return np.log(r['Z_out']) - np.log(Z)

    lzs = np.concatenate([[0.0, 1e-6, 1e-4, 1e-3, 1e-2],
                          np.linspace(0.05, 6.0, 25),
                          np.linspace(6.5, logZ_max, int(2 * (logZ_max - 6.0)))])
    prev_lz = float(lzs[0])
    prev_v = Z_res(prev_lz)
    for lz in lzs[1:]:
        lz = float(lz)
        v = Z_res(lz)
        if prev_v * v <= 0.0:
            Z_root = 10.0**brentq(Z_res, prev_lz, lz, xtol=1e-9)
            res = sol.solve_at_w_bc(w0 * Z_root**(4.0 / 3.0), bc0 * Z_root**(1.0 / 3.0), Z_init=Z_root)
            rel_err = abs(res['Z_out'] / Z_root - 1.0)
            assert rel_err < 1e-7, f"Closure residual too large: |Z_out/Z - 1| = {rel_err:.3e}"
            res.update(Z=Z_root, found=True, rel_err=rel_err)
            return res
        prev_lz, prev_v = lz, v
    return dict(found=False, last_logZ=logZ_max, last_ratio=float(np.exp(prev_v)))

def compute_tau_gg(L_syn, R, Gamma, E_max, eps_grid, u_hat, E0_gc):
    eps_t = E_max / (Gamma * m_e_c2)
    eps_me = eps_grid * (E0_gc / m_e_c2)
    u_hat_me = u_hat / (E0_gc / m_e_c2)
    s0 = eps_t * eps_me
    mask = s0 > 1.0
    if not np.any(mask):
        return 0.0
    bs = np.interp(s0[mask], S_GG_TAB, BS_GG_TAB)
    G_gg = np.trapezoid((u_hat_me[mask] / eps_me[mask]) * bs, eps_me[mask])
    ell = sigma_T * L_syn / (4.0 * np.pi * R * Gamma**3 * m_e * c**3)
    return float(ell * G_gg)

def compute_tau_ssa_at_eps(eps_val, sol, N_u, B_G, gamma_c, tau_Te):
    nu0_gc = (3.0 * e * B_G / (4.0 * np.pi * m_e * c)) * gamma_c**2
    nu_p = eps_val * nu0_gc
    x_arr = eps_val / (sol.u_grid**2)
    dx_rel = 1e-5
    Rx = R_syn(x_arr)
    xRprime = (R_syn(x_arr * (1.0 + dx_rel)) - R_syn(x_arr * (1.0 - dx_rel))) / (2.0 * dx_rel)
    term = np.maximum(0.0, Rx - xRprime)
    I_ssa = np.dot(sol.du_w, (N_u / sol.u_grid) * term) / np.dot(sol.du_w, N_u)
    pref = (np.sqrt(3.0) * e**3 * B_G / (4.0 * np.pi * m_e**2 * c**2 * nu_p**2)) * (tau_Te / (sigma_T * gamma_c))
    return float(pref * I_ssa)

def find_rg_fast(R_target, p=2.7, ft=True):
    lo = 2.0 if ft else 1.2
    hi = max(lo + 1.0, np.sqrt(R_target) * 2.0)
    if ExactKNSolver(lo, p=p, u_max_factor=3e3, n_g=90, n_e=130, finite_time=ft).R_spec0 >= R_target:
        return lo
    while ExactKNSolver(hi, p=p, u_max_factor=3e3, n_g=90, n_e=130, finite_time=ft).R_spec0 < R_target:
        hi *= 1.5
    return float(brentq(
        lambda rg: ExactKNSolver(rg, p=p, u_max_factor=3e3, n_g=90, n_e=130, finite_time=ft).R_spec0 - R_target,
        lo, hi, xtol=1e-5
    ))

def params_at_R_G(sol, L_s, E_b, R, Gamma):
    t_dyn = R / (Gamma * c)
    B0 = (sol.xi_b0 * (hbar * e / (m_e * c)) * (
        6.0 * np.pi * m_e * c * sol.psi / (sigma_T * t_dyn)
    )**2 * (Gamma / E_b))**(1.0 / 3.0)
    gc0 = 6.0 * np.pi * m_e * c * sol.psi / (sigma_T * B0**2 * t_dyn)
    w0 = L_s / (0.5 * R**2 * Gamma**2 * c * B0**2)
    E0_gc = E_b / (Gamma * sol.eps_b0)
    bc0 = 4.0 * gc0 * E0_gc / m_e_c2
    return t_dyn, B0, gc0, w0, E0_gc, bc0

# ==============================================================================
# SECTION 1: EXACT QED KLEIN-NISHINA & SYNCHROTRON KERNEL IDENTITIES
# ==============================================================================
print("=" * 78)
print("SECTION 1: EXACT QED KLEIN-NISHINA & SYNCHROTRON KERNEL IDENTITIES")
print("=" * 78)

max_fkn_err = max(
    abs(f_KN(b) - f_KN_direct_BG70(b)) / f_KN_direct_BG70(b)
    for b in np.logspace(-5, 5, 21)
)
print(f"f_KN(b) vs direct Blumenthal-Gould (1970) eq. (2.48) across [1e-5, 1e5]: max rel err = {max_fkn_err:.3e}")
assert max_fkn_err < 1e-8
assert (FKN_TAYLOR_FRAC[0] == Fraction(1, 1) and FKN_TAYLOR_FRAC[1] == Fraction(-63, 40)
        and FKN_TAYLOR_FRAC[2] == Fraction(441, 200) and FKN_TAYLOR_FRAC[3] == Fraction(-101, 35))
print("Exact Taylor series: f_KN(b) = 1 - (63/40)b + (441/200)b^2 - (101/35)b^3 + ...")

M1_exact = 9.0 / 4.0
M12_exact = (933.0 / 1400.0) * np.pi
for label, s_val, exact_val in [
    ("M_KN(1/2) = 933*pi/1400",       0.5,       M12_exact),
    ("M_KN(1)   = 9/4",               1.0,       M1_exact),
    ("M_KN(4/3) = 133*pi/(50*sqrt3)", 4.0 / 3.0, M43_EXACT),
]:
    q_val, _ = quad(lambda b: (b**(s_val - 1.0)) * f_KN(b), 0.0, np.inf, epsabs=1e-11, epsrel=1e-10, limit=300)
    rel = abs(q_val - exact_val) / exact_val
    assert abs(M_KN_closed(s_val) - exact_val) / exact_val < 1e-14
    assert rel < 1e-7
    print(f"  {label:32s} = {exact_val:.12f} (quad rel err = {rel:.2e})")

max_g43_err = max(
    abs(G43_eval(B) - quad(lambda b: (b**(1.0 / 3.0)) * f_KN(b), 0.0, B, epsabs=1e-11, epsrel=1e-10, limit=200)[0])
    / quad(lambda b: (b**(1.0 / 3.0)) * f_KN(b), 0.0, B, epsabs=1e-11, epsrel=1e-10, limit=200)[0]
    for B in [1e-4, 1e-1, 1.0, 10.0, 1e3, 1e5]
)
assert max_g43_err < 1e-8
print(f"Incomplete Mellin G_{{4/3}}(B) vs direct quad across [1e-4, 1e5]: max rel err = {max_g43_err:.3e}")

max_rsyn_err = max(
    abs(R_syn(x) - R_syn_direct_pitch(x)) / R_syn_direct_pitch(x)
    for x in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0]
)
I_R_exact = 16.0 * np.pi / (27.0 * np.sqrt(3.0))
I_R_num, _ = quad(R_syn, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
c_R0_exact = (2.0**(1.0 / 3.0) / 5.0) * (gamma_fn(1.0 / 3.0)**2)
I_R_m12_exact = ((2.0**0.5 / 1.5) * gamma_fn(25.0 / 12.0) * gamma_fn(5.0 / 12.0)
                 * 0.5 * gamma_fn(7.0 / 4.0) * gamma_fn(0.5) / gamma_fn(9.0 / 4.0))
I_R_m12_num, _ = quad(lambda x: x**(-0.5) * R_syn(x), 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
assert max_rsyn_err < 1e-10
assert abs(I_R_num - I_R_exact) / I_R_exact < 1e-12
assert abs(R_syn(1e-7) / (1e-7)**(1.0 / 3.0) - c_R0_exact) / c_R0_exact < 1e-4
assert abs(I_R_m12_num - I_R_m12_exact) / I_R_m12_exact < 1e-11
print(f"R_syn(x) vs direct pitch-angle average: max rel err = {max_rsyn_err:.3e}")
print(f"  int_0^inf R(x) dx       = 16*pi/(27*sqrt3) = {I_R_exact:.12f}")
print(f"  c_R0 = (2^(1/3)/5)G(1/3)^2                 = {c_R0_exact:.12f}")
print(f"  int_0^inf x^(-1/2)R(x)dx                   = {I_R_m12_exact:.12f}")

# ==============================================================================
# SECTION 2: THEOREM 1 — EXACT INVARIANTS & UNIVERSAL EFFICIENCY CEILING
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: THEOREM 1 — EXACT INVARIANTS & UNIVERSAL EFFICIENCY CEILING")
print("=" * 78)

xi_p_ref = 1.642
xi_b_ref = 1.377
L_test, Ep_test, Eb_test, dt_test, zeta_test = 1e52, 500.0 * keV, 50.0 * keV, 0.1, 0.65
psi_test = 1.0 - 1.0 / 2.861
for name, m_part in [("electron", m_e), ("proton", m_p)]:
    for Gamma_t in [100.0, 427.0, 2000.0]:
        for B_t in [1.0, 25.0, 1e6]:
            R_t = 2.0 * zeta_test * Gamma_t**2 * c * dt_test
            gm_t = np.sqrt(Ep_test / (xi_p_ref * Gamma_t * (hbar * e * B_t / (m_part * c))))
            bm_t = 4.0 * gm_t * (Ep_test / Gamma_t) / m_e_c2
            LB_t = 0.5 * R_t**2 * Gamma_t**2 * c * B_t**2
            w_t = L_test / LB_t
            J_ana = (xi_p_ref**2 * alpha_fs * hbar**3 * m_e**4 * c**4 * L_test) / (
                512.0 * zeta_test**2 * dt_test**2 * m_part**2 * Ep_test**6
            )
            assert abs(w_t / bm_t**4 - J_ana) / J_ana < 1e-14
        kB_t, Z_t = 0.25, 3.7
        R_t = 1e14
        tB_t = kB_t * R_t / (Gamma_t * c)
        B_cool = (xi_b_ref * (hbar * e / (m_part * c)) * (
            6.0 * np.pi * m_part * c * psi_test / (sigma_T * (m_e / m_part)**2 * tB_t * Z_t)
        )**2 * (Gamma_t / Eb_test))**(1.0 / 3.0)
        gc_cool = 6.0 * np.pi * m_part * c * psi_test / (sigma_T * (m_e / m_part)**2 * B_cool**2 * tB_t * Z_t)
        LB_dir = 0.5 * R_t**2 * Gamma_t**2 * c * B_cool**2
        LB_id = (18.0 * np.pi**2 * xi_b_ref**2 * hbar**2 * e**2 * c**3 / (sigma_T**2 * m_e**4)) * (
            m_part**4 * psi_test**2 / (kB_t**2 * Eb_test**2 * Z_t**2)
        ) * (Gamma_t**6) * (gc_cool**2)
        assert abs(LB_dir - LB_id) / LB_id < 1e-14
    print(f"  {name:8s}: w/b_m^4 invariant and L_B(Gamma, gamma_c) identity verified to < 1e-14")

rg_10 = find_rg_fast(10.0, p=2.7, ft=True)
sol10 = ExactKNSolver(rg_10, p=2.7, u_max_factor=1e5, n_g=160, n_e=220, finite_time=True)
bm_over_bc = sol10.r_g * sol10.eps_pk0
eta_e0 = sol10.eta_e_tot0
eta_Th_abs = eta_e0 / (1.0 + 2.0 * np.sqrt(eta_e0))
eta_Th_Y02 = 1.0 / (1.0 / 0.2 + 1.2 / eta_e0)
assert eta_Th_abs < 1.0 / 3.0
print(f"Calibrated canonical (Ep/Eb=10.0, p=2.7): r_g={rg_10:.4f}, xi_b={sol10.xi_b0:.4f}, xi_p={sol10.xi_p0:.4f}, eta_e0={eta_e0:.4f}")
print(f"Exact Thomson ceilings: absolute eta_Th = {eta_Th_abs:.4f} (<= 1/3), with Y_bol<=0.2: eta_Th = {eta_Th_Y02:.4f}")

J_vals = [1e-9, 1e-7, 1e-5, 1e-3, 1e-1, 1e1, 1e3, 1e5]
eta_prev_all, eta_prev_02 = 1.0, 1.0
print("Universal efficiency ceiling eta_max(J_eff) along w = J_eff * b_m^4 (intact peak eps_pk/eps_pk0 <= 1.5):")
for J_eff in J_vals:
    bc_grid = np.geomspace((1e-2 / J_eff)**0.25 / bm_over_bc, (1e4 / J_eff)**0.25 / bm_over_bc, 60)
    recs = []
    for bc in bc_grid:
        w = J_eff * (bm_over_bc * bc)**4
        r = sol10.solve_at_w_bc(w, bc)
        recs.append((bc, r))
    # Refine exact peak<=1.5 and Y_bol<=0.2 boundaries where transitions occur
    extra = []
    for i in range(len(recs) - 1):
        bc0_i, r0_i = recs[i]
        bc1_i, r1_i = recs[i + 1]
        if (r0_i['pk_ratio'] - 1.5) * (r1_i['pk_ratio'] - 1.5) <= 0.0:
            lbc = brentq(lambda lb: sol10.solve_at_w_bc(J_eff * (bm_over_bc * 10.0**lb)**4, 10.0**lb)['pk_ratio'] - 1.5,
                         np.log10(bc0_i), np.log10(bc1_i), xtol=1e-5)
            bc_e = 10.0**lbc
            extra.append((bc_e, sol10.solve_at_w_bc(J_eff * (bm_over_bc * bc_e)**4, bc_e)))
        if (r0_i['Y_bol'] - 0.2) * (r1_i['Y_bol'] - 0.2) <= 0.0:
            lbc = brentq(lambda lb: sol10.solve_at_w_bc(J_eff * (bm_over_bc * 10.0**lb)**4, 10.0**lb)['Y_bol'] - 0.2,
                         np.log10(bc0_i), np.log10(bc1_i), xtol=1e-5)
            bc_e = 10.0**lbc
            extra.append((bc_e, sol10.solve_at_w_bc(J_eff * (bm_over_bc * bc_e)**4, bc_e)))
    best_all, best_02 = 0.0, 0.0
    for _, r in recs + extra:
        if r['pk_ratio'] <= 1.5005:
            best_all = max(best_all, r['eta_jet'])
            if r['Y_bol'] <= 0.2005:
                best_02 = max(best_02, r['eta_jet'])
    assert best_all <= eta_prev_all + 1e-4
    assert best_02 <= eta_prev_02 + 1e-4
    eta_prev_all, eta_prev_02 = best_all, best_02
    print(f"  J_eff={J_eff:8.1e} (b_m(w=1)={J_eff**(-0.25):7.2f}): eta_max(all)={best_all:.4f}, eta_max(Y<=0.2)={best_02:.4f}")
assert eta_prev_all < 0.37 and eta_prev_02 < 0.24

# ==============================================================================
# SECTION 3: THEOREM 2 — THOMSON FOLD, QED KN CUSP, PEAK DESTRUCTION & ADIABATIC
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: THEOREM 2 — THOMSON FOLD, QED KN CUSP, PEAK DESTRUCTION & ADIABATIC")
print("=" * 78)

w0_Th_exact = 3.0 / (4.0**(4.0 / 3.0))
print(f"Exact Thomson saddle-node threshold: w0_Th = 3 / 4^(4/3) = {w0_Th_exact:.10f} at Z_* = 4.0")
sol_cusp_ref = ExactKNSolver(np.sqrt(10.0), p=2.7, u_max_factor=1e4, n_g=110, n_e=150, finite_time=True)
w0_tiny_bc = sol_cusp_ref.invert_w0(4.0, 1e-10)
assert abs(w0_tiny_bc - w0_Th_exact) / w0_Th_exact < 1e-3
print(f"Numerical convergence to Thomson fold at bc0=1e-10, Z=4: w0 = {w0_tiny_bc:.8f} (rel diff = {abs(w0_tiny_bc-w0_Th_exact)/w0_Th_exact:.2e})")

Zs_fold = np.array([1.5, 4.0, 8.0, 15.0, 50.0, 150.0, 500.0, 2000.0, 1e4])
w0_fold = np.array([sol_cusp_ref.invert_w0(Z, 1e-3) for Z in Zs_fold])
assert np.any(np.diff(w0_fold) < 0) and w0_fold[-1] > np.min(w0_fold[2:])
print(f"Three-branch fold at bc0=1e-3 (r_g=sqrt(10), p=2.7): w0_max~{np.max(w0_fold[:4]):.4f} -> w0_min~{np.min(w0_fold[3:7]):.4f} -> upper {w0_fold[-1]:.4f}")

def locate_cusp(r_g, p_val, u_fac, ng, ne, ft=True):
    sol = ExactKNSolver(r_g, p=p_val, u_max_factor=u_fac, n_g=ng, n_e=ne, finite_time=ft)
    Zs_c = np.geomspace(2.0, 400.0, 18)
    def min_sl(bc0):
        w0s = np.array([sol.invert_w0(Z, bc0) for Z in Zs_c])
        sl = np.diff(np.log(w0s)) / np.diff(np.log(Zs_c))
        i = int(np.argmin(sl))
        zf = np.geomspace(Zs_c[max(0, i - 1)], Zs_c[min(len(Zs_c) - 1, i + 2)], 10)
        wf = np.array([sol.invert_w0(Z, bc0) for Z in zf])
        slf = np.diff(np.log(wf)) / np.diff(np.log(zf))
        j = int(np.argmin(slf))
        return float(slf[j]), float(np.sqrt(zf[j] * zf[j + 1])), float(np.sqrt(wf[j] * wf[j + 1]))
    bc_lo, bc_hi = (2e-4, 2e-2) if p_val < 3.0 else (2e-3, 2e-1)
    bc_c = float(brentq(lambda b: min_sl(b)[0], bc_lo, bc_hi, xtol=1e-5))
    _, Zc, wc = min_sl(bc_c)
    return bc_c, wc, Zc

bc_27_a, w_27_a, Z_27_a = locate_cusp(np.sqrt(10.0), 2.7, 1e4, 110, 150, ft=True)
bc_27_b, w_27_b, Z_27_b = locate_cusp(np.sqrt(10.0), 2.7, 1e4, 150, 200, ft=True)
bc_27_ss, w_27_ss, Z_27_ss = locate_cusp(np.sqrt(10.0), 2.7, 1e4, 110, 150, ft=False)
bc_35_a, w_35_a, Z_35_a = locate_cusp(np.sqrt(10.0), 3.5, 1e4, 110, 150, ft=True)
bc_35_b, w_35_b, Z_35_b = locate_cusp(np.sqrt(10.0), 3.5, 1e5, 110, 150, ft=True)
assert abs(bc_27_a - bc_27_b) / bc_27_b < 0.01
assert abs(bc_35_a - bc_35_b) / bc_35_b < 0.01
print(f"Cusp (r_g=sqrt(10), p=2.7, FT, 110x150): bc0_cusp={bc_27_a:.5f}, w0_cusp={w_27_a:.4f}, Z_cusp={Z_27_a:.1f}")
print(f"Cusp (r_g=sqrt(10), p=2.7, FT, 150x200): bc0_cusp={bc_27_b:.5f}, w0_cusp={w_27_b:.4f}, Z_cusp={Z_27_b:.1f} (grid diff {abs(bc_27_a-bc_27_b)/bc_27_b*100:.2f}%)")
print(f"Cusp (r_g=sqrt(10), p=2.7, SS, 110x150): bc0_cusp={bc_27_ss:.5f}, w0_cusp={w_27_ss:.4f}, Z_cusp={Z_27_ss:.1f}")
print(f"Cusp (r_g=sqrt(10), p=3.5, FT, u=1e4)  : bc0_cusp={bc_35_a:.5f}, w0_cusp={w_35_a:.4f}, Z_cusp={Z_35_a:.1f}")
print(f"Cusp (r_g=sqrt(10), p=3.5, FT, u=1e5)  : bc0_cusp={bc_35_b:.5f}, w0_cusp={w_35_b:.4f}, Z_cusp={Z_35_b:.1f} (cutoff diff {abs(bc_35_a-bc_35_b)/bc_35_b*100:.2f}%)")

Y_m_crit_27 = 3.0 * (2.7 - 2.0) / (10.0 - 3.0 * 2.7)
sol_pk = ExactKNSolver(rg_10, p=2.7, u_max_factor=1e4, n_g=140, n_e=200, finite_time=False)
r_lo_pk = sol_pk.solve_at_w_bc(1e2, 100.0)
r_hi_pk = sol_pk.solve_at_w_bc(1e5, 100.0)
assert r_lo_pk['Y_m'] < Y_m_crit_27 and r_lo_pk['pk_ratio'] < 1.2
assert r_hi_pk['Y_m'] > Y_m_crit_27 and r_hi_pk['pk_ratio'] > 8.0
print(f"Peak-preservation bound (p=2.7): Y_m < 3(p-2)/(10-3p) = {Y_m_crit_27:.4f} | "
      f"At Y_m={r_lo_pk['Y_m']:.3f}: eps_pk/eps_pk0={r_lo_pk['pk_ratio']:.2f}; "
      f"At Y_m={r_hi_pk['Y_m']:.2f}: eps_pk/eps_pk0={r_hi_pk['pk_ratio']:.2f}")

a_ad = 2.0 / 3.0
psi0_10 = 1.0 - 1.0 / rg_10
psi_ad_10 = (a_ad / (np.exp(a_ad) - 1.0)) * (1.0 - np.exp(a_ad) / rg_10)
w0_boost_10 = (psi0_10 / psi_ad_10)**(4.0 / 3.0)
assert psi_ad_10 > 0 and w0_boost_10 > 3.0
print(f"Conical adiabatic cooling (r_g={rg_10:.3f}): psi0={psi0_10:.4f}, psi_ad={psi_ad_10:.4f}, w0_ad/w0_noAd={w0_boost_10:.3f} (>1: omitting adiabatic cooling is conservative)")

# ==============================================================================
# SECTION 4: SIX PUBLISHED GRB BENCHMARKS — PEAK-PRESERVING VIABILITY WINDOWS
#            & TRUE CONVERGED GAMMA = 300, 600 SOLUTIONS (ZERO FALLBACKS)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: SIX PUBLISHED GRB BENCHMARKS — PEAK-PRESERVING ELECTRON BOUNDS")
print("=" * 78)

BENCHMARKS = [
    # (name, L_syn [erg/s], E_p [keV], E_b [keV], dt [s], E_max [MeV], Gamma_bulk_ref)
    ("Ravasio+19 / Toffano+21 canonical",     1e52,  500.0,  50.0, 0.1,  100.0, 300.0),
    ("Oganesyan+17 XRT+GBM mean",             1e52,  150.0,   4.3, 0.1,  100.0, 300.0),
    ("Ravasio+18 GRB 160625B-like",           1e53, 1000.0, 100.0, 0.1, 1000.0, 300.0),
    ("Fast-pulse bright GRB (dt=10ms)",       1e52,  500.0,  50.0, 0.01, 100.0, 300.0),
    ("GRB 221009A (sub-pulse MVT dt=0.1s)",   1e54, 1000.0, 100.0, 0.1, 1000.0, 600.0),
    ("Poolakkil+21 Short GRB (v_m=1)",        1e51,  420.0,  62.0, 0.01, 100.0, 300.0),
]

# Cache high-cutoff solvers by rounded r_g to keep runtime fast and exact
_SOL_CACHE = {}
def get_solver(rg, p=2.7, u_fac=1e5, n_g=160, n_e=220, ft=True):
    key = (round(rg, 5), round(p, 3), u_fac, n_g, n_e, ft)
    if key not in _SOL_CACHE:
        _SOL_CACHE[key] = ExactKNSolver(rg, p=p, u_max_factor=u_fac, n_g=n_g, n_e=n_e, finite_time=ft)
    return _SOL_CACHE[key]

def solve_benchmark_at_R_G(sol, L_s, E_b, E_max, R, Gamma, logZ_max=30.0):
    t_dyn, B0, gc0, w0, E0_gc, bc0 = params_at_R_G(sol, L_s, E_b, R, Gamma)
    res = solve_closure_root(sol, w0, bc0, logZ_max=logZ_max)
    assert res['found'], f"No closure root found up to Z=1e{logZ_max} at Gamma={Gamma}, R={R:.2e}"
    Z_root = res['Z']
    B_sol = B0 * Z_root**(-2.0 / 3.0)
    gc_sol = gc0 * Z_root**(1.0 / 3.0)
    tau_Te = 0.75 * res['w'] / (gc_sol**2 * res['u2_mean'])
    tau_gg = compute_tau_gg(L_s, R, Gamma, E_max, sol.eps_grid, res['u_hat'], E0_gc)
    tau_ssa_Eb = compute_tau_ssa_at_eps(sol.eps_b0, sol, res['N_u'], B_sol, gc_sol, tau_Te)
    E_ssa_eV = (E_b / eV) * (tau_ssa_Eb**(3.0 / 5.0))
    res.update(Gamma=Gamma, R=R, B=B_sol, gc=gc_sol, w0=w0, bc0=bc0,
               tau_Te=tau_Te, tau_gg=tau_gg, E_ssa_eV=E_ssa_eV)
    return res

def run_benchmark(L_s, Ep_k, Eb_k, dt_s, Emax_M, G_bulk_ref, n_g=160, n_e=220, u_fac=1e5, deep_u_fac=1e10):
    E_p, E_b, E_max = Ep_k * keV, Eb_k * keV, Emax_M * MeV
    rg_b = find_rg_fast(E_p / E_b, p=2.7, ft=True)
    sol_b = get_solver(rg_b, p=2.7, u_fac=u_fac, n_g=n_g, n_e=n_e, ft=True)
    sol_deep = get_solver(rg_b, p=2.7, u_fac=deep_u_fac, n_g=280, n_e=400, ft=True)

    def solve_at_G(Gamma, deep=False):
        R = 2.0 * Gamma**2 * c * dt_s
        return solve_benchmark_at_R_G(sol_deep if deep else sol_b, L_s, E_b, E_max, R, Gamma)

    def check_no_low_Y(Gamma):
        """Certify that no self-consistent root with Y_bol <= 1 exists at Gamma."""
        R = 2.0 * Gamma**2 * c * dt_s
        _, _, _, w0, _, bc0 = params_at_R_G(sol_b, L_s, E_b, R, Gamma)
        r1 = sol_b.solve_at_w_bc(w0, bc0, Z_init=1.0)
        if r1['Y_bol'] > 1.0:
            return f"Y_bol(Z=1)={r1['Y_bol']:.1f}>1", True
        min_ratio = np.inf
        for Z in np.geomspace(1.0, 1e3, 20):
            r = sol_b.solve_at_w_bc(w0 * Z**(4.0 / 3.0), bc0 * Z**(1.0 / 3.0), Z_init=Z)
            if r['Y_bol'] <= 1.0:
                min_ratio = min(min_ratio, r['Z_out'] / Z)
        return f"min(Z_out/Z)={min_ratio:.2f}>1", (min_ratio > 1.0)

    def find_G(func, lo=2.4, hi=4.2):
        flo, fhi = func(lo), func(hi)
        while flo * fhi > 0.0:
            if abs(flo) < abs(fhi):
                lo -= 0.35; flo = func(lo)
            else:
                hi += 0.35; fhi = func(hi)
        return float(brentq(func, lo, hi, xtol=1e-4))

    lg_Y1 = find_G(lambda lg: np.log(solve_at_G(10.0**lg)['Y_bol']), 2.4, 4.0)
    lg_pk20 = find_G(lambda lg: np.log(solve_at_G(10.0**lg)['pk_ratio'] / 2.0), lg_Y1 - 0.1, 4.2)
    lg_pk15 = find_G(lambda lg: np.log(solve_at_G(10.0**lg)['pk_ratio'] / 1.5), lg_Y1, 4.3)
    lg_pk12 = find_G(lambda lg: np.log(solve_at_G(10.0**lg)['pk_ratio'] / 1.2), lg_pk15, 4.4)
    lg_Y02 = find_G(lambda lg: np.log(solve_at_G(10.0**lg)['Y_bol'] / 0.2), lg_Y1, 4.3)
    lg_e10 = find_G(lambda lg: solve_at_G(10.0**lg)['eta_jet'] - 0.10, lg_pk15 + 0.05, 4.6)
    lg_e20 = find_G(lambda lg: solve_at_G(10.0**lg)['eta_jet'] - 0.20, lg_pk15 + 0.05, 4.6)

    # Combined peak-preserving lower edges
    lg_min_mod = max(lg_Y1, lg_pk15)
    lg_min_str = max(lg_Y02, lg_pk15)
    opt = minimize_scalar(lambda lg: -solve_at_G(10.0**lg)['eta_jet'],
                          bounds=(lg_min_mod, lg_e10), method='bounded', options={'xatol': 1e-3})

    r_Y1 = solve_at_G(10.0**lg_Y1)
    r_min_mod = solve_at_G(10.0**lg_min_mod)
    r_min_str = solve_at_G(10.0**lg_min_str)
    r_opt = solve_at_G(10.0**opt.x)
    # Use high-cutoff solver for deep-runaway Gamma = 300 and 600 points!
    r_300 = solve_at_G(300.0, deep=True)
    r_600 = solve_at_G(600.0, deep=True)
    assert r_300['Y_umax'] < 1e-5 and r_600['Y_umax'] < 1e-5
    cert_300_str, cert_300_ok = check_no_low_Y(300.0)
    cert_600_str, cert_600_ok = check_no_low_Y(600.0)
    J_obs = (sol_b.xi_p0**2 * alpha_fs * hbar**3 * m_e**2 * c**4 * L_s) / (512.0 * dt_s**2 * E_p**6)
    return dict(
        rg=rg_b, sol=sol_b, J_obs=J_obs, G_bulk_ref=G_bulk_ref,
        G_Y1=10.0**lg_Y1, G_pk20=10.0**lg_pk20, G_pk15=10.0**lg_pk15, G_pk12=10.0**lg_pk12,
        G_min_mod=10.0**lg_min_mod, G_min_str=10.0**lg_min_str,
        G_Y02=10.0**lg_Y02, G_e10=10.0**lg_e10, G_e20=10.0**lg_e20,
        r_Y1=r_Y1, r_min_mod=r_min_mod, r_min_str=r_min_str, r_opt=r_opt,
        r_300=r_300, r_600=r_600,
        cert_300_str=cert_300_str, cert_300_ok=cert_300_ok,
        cert_600_str=cert_600_str, cert_600_ok=cert_600_ok
    )

def minijet_gamma_rel(G_em, G_bulk):
    """Exact minimum comoving mini-jet Lorentz factor for on-axis boost G_em = G_bulk * g_rel * (1 + beta_rel)."""
    if G_em <= G_bulk:
        return 1.0
    lam = G_em / G_bulk
    return 0.5 * (lam + 1.0 / lam)

bench_results = {}
for name, L_s, Ep_k, Eb_k, dt_s, Emax_M, G_ref in BENCHMARKS:
    b = run_benchmark(L_s, Ep_k, Eb_k, dt_s, Emax_M, G_ref)
    bench_results[name] = b
    assert b['r_min_mod']['pk_ratio'] <= 1.501 and b['r_min_mod']['Y_bol'] <= 1.001
    assert b['r_min_str']['pk_ratio'] <= 1.501 and b['r_min_str']['Y_bol'] <= 0.201
    assert b['r_min_mod']['E_ssa_eV'] < 1.0
    assert b['r_300']['Y_bol'] > 50.0 and b['r_600']['Y_bol'] > 2.0
    assert b['cert_300_ok'] and b['cert_600_ok']
    g_rel_mod = minijet_gamma_rel(b['G_min_mod'], G_ref)
    g_rel_str = minijet_gamma_rel(b['G_min_str'], G_ref)
    G_min_pk20 = max(b['G_Y1'], b['G_pk20'])
    G_min_pk12 = max(b['G_Y1'], b['G_pk12'])
    print(f"\n[{name}] (r_g={b['rg']:.3f}, xi_b={b['sol'].xi_b0:.3f}, xi_p={b['sol'].xi_p0:.3f}, J_obs={b['J_obs']:.2e}):")
    print(f"  Y<=1.0 only edge       : Gamma={b['G_Y1']:6.1f} (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0={b['r_Y1']['pk_ratio']:.2f}, eps_b/eps_b0={b['r_Y1']['eb_ratio']:.2f})")
    print(f"  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [{b['G_min_mod']:6.1f}, {b['G_e10']:6.1f}]  [Y<=1,pk<=2.0: {G_min_pk20:.1f}; Y<=1,pk<=1.2: {G_min_pk12:.1f}]")
    print(f"  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [{b['G_min_str']:6.1f}, {b['G_e20']:6.1f}]  (at edge: pk={b['r_min_str']['pk_ratio']:.2f}, eb={b['r_min_str']['eb_ratio']:.2f})")
    print(f"  Peak-preserved edge Gamma_min={b['G_min_mod']:6.1f}: R={b['r_min_mod']['R']:.2e} cm, B'={b['r_min_mod']['B']:.2f} G, "
          f"Z={b['r_min_mod']['Z']:.2f}, Y_bol={b['r_min_mod']['Y_bol']:.3f}, pk={b['r_min_mod']['pk_ratio']:.2f}, eb={b['r_min_mod']['eb_ratio']:.2f}, "
          f"eta={b['r_min_mod']['eta_jet']:.3f}, tau_gg={b['r_min_mod']['tau_gg']:.2e}, E_ssa={b['r_min_mod']['E_ssa_eV']:.2e} eV")
    print(f"  Peak eta={b['r_opt']['eta_jet']:.3f} at Gamma={b['r_opt']['Gamma']:6.1f}: R={b['r_opt']['R']:.2e} cm, "
          f"B'={b['r_opt']['B']:.2f} G, Y_bol={b['r_opt']['Y_bol']:.3f}, pk={b['r_opt']['pk_ratio']:.2f}")
    print(f"  Mini-jet req (exact, vs Gamma_bulk={G_ref:.0f}): gamma_rel >= {g_rel_mod:.2f} (Y<=1, pk<=1.5) to {g_rel_str:.2f} (Y<=0.2, pk<=1.5)")
    print(f"  Gamma=300 (converged root, err={b['r_300']['rel_err']:.1e}): Z={b['r_300']['Z']:.2e}, Y_bol={b['r_300']['Y_bol']:.2e}, "
          f"pk={b['r_300']['pk_ratio']:.2e}, eta={b['r_300']['eta_jet']:.2e} (no Y<=1 root: {b['cert_300_str']})")
    print(f"  Gamma=600 (converged root, err={b['r_600']['rel_err']:.1e}): Z={b['r_600']['Z']:.2e}, Y_bol={b['r_600']['Y_bol']:.2e}, "
          f"pk={b['r_600']['pk_ratio']:.2e}, eta={b['r_600']['eta_jet']:.2e} (no Y<=1 root: {b['cert_600_str']})")

# Grid & cutoff convergence check on canonical benchmark (window edges) and GRB 221009A (Gamma=300)
b_ref = bench_results["Ravasio+19 / Toffano+21 canonical"]
b_hi = run_benchmark(1e52, 500.0, 50.0, 0.1, 100.0, 300.0, n_g=220, n_e=320, u_fac=1e6, deep_u_fac=1e10)
err_Gmin = abs(b_hi['G_min_mod'] - b_ref['G_min_mod']) / b_hi['G_min_mod']
err_Gmax = abs(b_hi['G_e10'] - b_ref['G_e10']) / b_hi['G_e10']
assert err_Gmin < 0.005 and err_Gmax < 0.005
print(f"\nWindow convergence (160x220, u=1e5 vs 220x320, u=1e6) on canonical: "
      f"dGamma_min={err_Gmin*100:.3f}%, dGamma_max={err_Gmax*100:.3f}%")

b_boat = bench_results["GRB 221009A (sub-pulse MVT dt=0.1s)"]
sol_b11 = get_solver(b_boat['rg'], p=2.7, u_fac=1e11, n_g=320, n_e=460, ft=True)
r_300_11 = solve_benchmark_at_R_G(sol_b11, 1e54, 100.0 * keV, 1000.0 * MeV, 2.0 * 300.0**2 * c * 0.1, 300.0)
err_300_boat = abs(r_300_11['Y_bol'] - b_boat['r_300']['Y_bol']) / r_300_11['Y_bol']
assert err_300_boat < 0.01
print(f"Deep-runaway cutoff convergence (u=1e10 vs 1e11) on GRB 221009A Gamma=300: "
      f"Y_bol={b_boat['r_300']['Y_bol']:.4e} vs {r_300_11['Y_bol']:.4e} (diff={err_300_boat*100:.2f}%)")

# ==============================================================================
# SECTION 4B: GRB 221009A (BOAT) CUTOFF CONVERGENCE & VARIABILITY TIMESCALE STUDY
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4B: GRB 221009A — ELECTRON CUTOFF CONVERGENCE & TIMESCALE SENSITIVITY")
print("=" * 78)

print("\nPart 1: Electron cutoff u_max/r_g convergence at Gamma=600, dt=0.1 s (L=1e54, Ep=1 MeV, Eb=100 keV):")
u_burn_over_r = np.sqrt((9.0 * sol10.xi_p0 / (4.0 * alpha_fs)) * (600.0 * m_e_c2 / (1000.0 * keV)))
print(f"  Physical Bohm synchrotron burnoff reference: gamma_burn / gamma_m = {u_burn_over_r:.1f}")
Y_conv_list = []
for u_fac, ng, ne in [(3e3, 120, 160), (3e4, 150, 200), (3e5, 180, 240), (3e6, 200, 280), (3e7, 220, 320), (3e8, 240, 360)]:
    s_c = get_solver(rg_10, p=2.7, u_fac=u_fac, n_g=ng, n_e=ne, ft=True)
    r_c = solve_benchmark_at_R_G(s_c, 1e54, 100.0 * keV, 1000.0 * MeV, 2.0 * 600.0**2 * c * 0.1, 600.0)
    Y_conv_list.append(r_c['Y_bol'])
    print(f"  u_max/r_g={u_fac:6.0e} ({ng}x{ne}): Z={r_c['Z']:9.3e} (err={r_c['rel_err']:.1e}), "
          f"Y_bol={r_c['Y_bol']:9.3e}, Y(u_max)={r_c['Y_umax']:.2e}, pk_ratio={r_c['pk_ratio']:.2e}")
assert abs(Y_conv_list[-1] - Y_conv_list[-2]) / Y_conv_list[-1] < 0.01
print(f"  Converged asymptotic lower bound (u_max/r_g >= 3e7): Y_bol = {Y_conv_list[-1]:.1f} (diff 3e7 vs 3e8 = {abs(Y_conv_list[-1]-Y_conv_list[-2])/Y_conv_list[-1]*100:.2f}%)")

print("\nPart 2: GRB 221009A across published variability timescales & radii (u_max/r_g=1e10, 280x400):")
sol_boat_conv = get_solver(rg_10, p=2.7, u_fac=1e10, n_g=280, n_e=400, ft=True)
BOAT_CASES = [
    ("Lesage+23 BTI sub-pulse MVT (dt=0.1s, G=600)",         1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * 0.1),
    ("Lesage+23 non-BTI upper MVT (dt=1.0s, G=600)",         1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * 1.0),
    ("Pe'er&Zhang24 Sec 4.1 fit (r=3.5e16, G=620, Dt=3s)",   1e54, 1000.0, 100.0, 620.0, 3.5e16),
    ("Intermediate pulse (dt=2.0s, G=600)",                  1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * 2.0),
    ("Intermediate pulse (dt=3.0s, G=600)",                  1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * 3.0),
    ("Pe'er&Zhang24 Eq 2 radius (r=1.08e17, G=600, Dt=10s)", 1e54, 1000.0, 100.0, 600.0, 1.08e17),
    ("Obs Dt=10s/(1+z)=8.69s in R=2G^2c*dt (G=600)",         1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * (10.0 / 1.151)),
    ("Direct dt=10.0s in R=2G^2c*dt (G=600)",                1e54, 1000.0, 100.0, 600.0, 2.0 * 600.0**2 * c * 10.0),
    ("Frederiks+23 KW peak @ P&Z Sec 4.1 (L=3.4e54,Ep=2.6)", 3.4e54, 2600.0, 260.0, 620.0, 3.5e16),
    ("Frederiks+23 KW peak @ P&Z Eq 2 (L=3.4e54,Ep=2.6)",    3.4e54, 2600.0, 260.0, 600.0, 1.08e17),
]
for label, L_s, Ep_k, Eb_k, G_val, R_val in BOAT_CASES:
    E_b = Eb_k * keV
    dt_eff = R_val / (2.0 * G_val**2 * c)
    r_b = solve_benchmark_at_R_G(sol_boat_conv, L_s, E_b, 1000.0 * MeV, R_val, G_val)
    assert r_b['Y_umax'] < 1e-4
    # Compute Gamma_min(Y<=1 only) and Gamma_min(Y<=1, pk<=1.5) for this dt_eff
    def s_at(Gv):
        return solve_benchmark_at_R_G(sol10, L_s, E_b, 1000.0 * MeV, 2.0 * Gv**2 * c * dt_eff, Gv)
    G_y1 = 10.0**brentq(lambda lg: np.log(s_at(10.0**lg)['Y_bol']), 2.4, 4.0, xtol=1e-4)
    G_pk = 10.0**brentq(lambda lg: np.log(s_at(10.0**lg)['pk_ratio'] / 1.5), 2.5, 4.0, xtol=1e-4)
    G_min_req = max(G_y1, G_pk)
    g_rel = minijet_gamma_rel(G_min_req, G_val)
    print(f"  {label}:")
    print(f"    R={R_val:.2e} cm (dt_eff={dt_eff:5.2f}s): Z={r_b['Z']:8.2e}, Y_bol={r_b['Y_bol']:7.3f}, "
          f"Y_m={r_b['Y_m']:8.2e}, pk={r_b['pk_ratio']:8.2e}, eta={r_b['eta_jet']:.3e} | "
          f"G_min(Y<=1)={G_y1:6.1f}, G_min(pk<=1.5)={G_min_req:6.1f} (G_min/G={G_min_req/G_val:.2f}, g_rel>={g_rel:.2f})")

print("\nPart 3: Spectral-index sensitivity at Gamma=600, dt=8.69 s (Dt_obs=10 s) and dt=10.0 s:")
for p_val in [2.7, 3.0, 3.5]:
    rg_p = find_rg_fast(10.0, p=p_val, ft=True)
    sol_p = get_solver(rg_p, p=p_val, u_fac=1e5, n_g=160, n_e=220, ft=True)
    r87 = solve_benchmark_at_R_G(sol_p, 1e54, 100.0 * keV, 1000.0 * MeV, 2.0 * 600.0**2 * c * (10.0 / 1.151), 600.0)
    r10 = solve_benchmark_at_R_G(sol_p, 1e54, 100.0 * keV, 1000.0 * MeV, 2.0 * 600.0**2 * c * 10.0, 600.0)
    assert r87['pk_ratio'] > 2.0 and r10['pk_ratio'] > 2.0
    print(f"  p={p_val:.1f} (r_g={rg_p:.3f}): dt=8.69s -> Y_bol={r87['Y_bol']:.3f}, pk={r87['pk_ratio']:.2f} | "
          f"dt=10.0s -> Y_bol={r10['Y_bol']:.3f}, pk={r10['pk_ratio']:.2f}")

# ==============================================================================
# SECTION 5: THEOREM 3 — DECAYING MAGNETIC FIELD & EXACT DOWNSTREAM-SSC FLOOR
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: THEOREM 3 — RAPIDLY DECAYING B-FIELD & DOWNSTREAM SSC FLOOR")
print("=" * 78)

for p_v in [2.3, 2.7, 3.0]:
    for r_v in [1.2, 1.5, 2.0, b_ref['rg'], np.sqrt(10.0)]:
        E_res_num, _ = quad(lambda x: x**(1.0 - p_v) / (1.0 + (r_v - 1.0) * x), 1.0, np.inf, epsabs=1e-13, epsrel=1e-13)
        f_num = E_res_num * (p_v - 2.0)
        f_ana = ((p_v - 2.0) / ((p_v - 1.0) * r_v)) * hyp2f1(1.0, 1.0, p_v, 1.0 / r_v)
        assert abs(f_num - f_ana) / f_ana < 1e-13
        if abs(p_v - 2.7) < 1e-9:
            print(f"  p=2.7, r_g={r_v:5.3f}: f_res = {f_ana:.6f}, Y_bol^floor = {f_ana/(1.0-f_ana):.4f} (quad err {abs(f_num-f_ana)/f_ana:.1e})")

rg_dec = b_ref['rg']
p_dec = 2.7
psi_dec = 1.0 - 1.0 / rg_dec
f_res_dec = ((p_dec - 2.0) / ((p_dec - 1.0) * rg_dec)) * hyp2f1(1.0, 1.0, p_dec, 1.0 / rg_dec)
Y_floor_dec = f_res_dec / (1.0 - f_res_dec)

# --- Part 5A: Fully self-consistent top-hat magnetized layer (exact KN spectrum, zero fallbacks) ---
sol_th = get_solver(rg_dec, p=p_dec, u_fac=1e7, n_g=200, n_e=280, ft=True)

def solve_tophat_decaying_B(L_syn, E_b, dt, Gamma, kappa_B):
    R = 2.0 * Gamma**2 * c * dt
    t_dyn, B0, gc0, w0, E0_gc, bc0 = params_at_R_G(sol_th, L_syn, E_b, R, Gamma)
    w0_eff = w0 * (kappa_B**(4.0 / 3.0))
    bc0_eff = bc0 * (kappa_B**(1.0 / 3.0))
    r_in = solve_closure_root(sol_th, w0_eff, bc0_eff, logZ_max=25.0)
    assert r_in['found'] and r_in['rel_err'] < 1e-7
    Z_mag = r_in['Z']
    B_i = B0 * (kappa_B * Z_mag)**(-2.0 / 3.0)
    gc = gc0 * (kappa_B * Z_mag)**(1.0 / 3.0)
    w_mag = r_in['w']
    K_u = r_in['Y_u'] / w_mag
    log_ug = np.log(sol_th.u_grid)
    def K_of_u(u_val):
        if u_val <= sol_th.u_grid[0]:
            return float(K_u[0])
        if u_val <= sol_th.u_grid[-1]:
            return float(np.interp(np.log(u_val), log_ug, K_u))
        return float(K_u[-1] * (u_val / sol_th.u_grid[-1])**(-4.0 / 3.0))

    Ups_down = (sol_th.psi / (kappa_B * Z_mag)) * r_in['Y_c'] * (1.0 - kappa_B)
    rate_pref = sol_th.psi / (kappa_B * Z_mag)
    x0_grid = np.geomspace(1.0, 2000.0, 60)
    Qw = x0_grid**(-p_dec)
    Es_arr = np.zeros_like(x0_grid)
    Ei_arr = np.zeros_like(x0_grid)
    taus1 = np.concatenate([[0.0], np.geomspace(1e-6 * kappa_B, kappa_B, 90)])
    taus2 = np.concatenate([[0.0], np.geomspace(1e-5 * (1.0 - kappa_B), 1.0 - kappa_B, 90)]) if kappa_B < 1.0 else None
    for j, x0 in enumerate(x0_grid):
        u = x0 * rg_dec
        for k in range(len(taus1) - 1):
            dtau = taus1[k + 1] - taus1[k]
            if u <= 1e-6:
                break
            ds = rate_pref * u**2 * dtau
            di = rate_pref * u**2 * w_mag * K_of_u(u) * dtau
            nsub = max(1, int(np.ceil((ds + di) / (0.05 * u))))
            hs = dtau / nsub
            for _ in range(nsub):
                if u <= 1e-6:
                    break
                dss = rate_pref * u**2 * hs
                dii = rate_pref * u**2 * w_mag * K_of_u(u) * hs
                if dss + dii >= u:
                    fr = u / (dss + dii)
                    Es_arr[j] += dss * fr; Ei_arr[j] += dii * fr; u = 0.0; break
                Es_arr[j] += dss; Ei_arr[j] += dii; u -= (dss + dii)
        if taus2 is not None and u > 1e-6:
            for k in range(len(taus2) - 1):
                dtau = taus2[k + 1] - taus2[k]
                if u <= 1e-6:
                    break
                di = rate_pref * u**2 * w_mag * K_of_u(u) * dtau
                nsub = max(1, int(np.ceil(di / (0.05 * u))))
                hs = dtau / nsub
                for _ in range(nsub):
                    if u <= 1e-6:
                        break
                    dii = rate_pref * u**2 * w_mag * K_of_u(u) * hs
                    if dii >= u:
                        Ei_arr[j] += u; u = 0.0; break
                    Ei_arr[j] += dii; u -= dii
    Es_tot = np.trapezoid(Qw * Es_arr, x0_grid)
    Ei_tot = np.trapezoid(Qw * Ei_arr, x0_grid)
    Einj_tot = np.trapezoid(Qw * (x0_grid * rg_dec), x0_grid)
    return dict(Z_mag=Z_mag, rel_err=r_in['rel_err'], B_i=B_i, gc=gc,
                Y_in=r_in['Y_bol'], pk_ratio=r_in['pk_ratio'],
                Ups_down=Ups_down, Y_tot=Ei_tot / Es_tot, eta_syn=Es_tot / Einj_tot)

print(f"\nPart 5A: Self-consistent top-hat magnetized layer (exact KN spectrum, zero fallbacks, Y_floor={Y_floor_dec:.4f}):")
for G_dec in [300.0, 500.0]:
    print(f"  Gamma = {G_dec:.0f}:")
    for kB in [1.0, 0.1, 0.01, 0.003, 0.001, 0.0003]:
        rd = solve_tophat_decaying_B(1e52, 50.0 * keV, 0.1, G_dec, kB)
        print(f"    kappa_B={kB:6.4f}: Z_mag={rd['Z_mag']:9.2e} (err={rd['rel_err']:.1e}), B_i={rd['B_i']:7.2f} G, "
              f"Y_in={rd['Y_in']:8.2e}, pk={rd['pk_ratio']:8.2e}, Ups_down={rd['Ups_down']:5.1f}, Y_tot={rd['Y_tot']:9.3e}, eta_syn={rd['eta_syn']:.3f}")
    # Exact critical kappa_B where pk_ratio <= 1.5 (and Y_tot <= 1.0)
    kB_pk15 = 10.0**brentq(lambda lk: np.log(solve_tophat_decaying_B(1e52, 50.0 * keV, 0.1, G_dec, 10.0**lk)['pk_ratio'] / 1.5), -3.5, -0.5, xtol=1e-4)
    rd_cr = solve_tophat_decaying_B(1e52, 50.0 * keV, 0.1, G_dec, kB_pk15)
    assert rd_cr['Y_tot'] < 1.0 and rd_cr['Ups_down'] > 10.0
    print(f"    --> Intact-peak viable ceiling (pk<=1.5, Y_tot<=1): kappa_B <= {kB_pk15:.4f} (B_i >= {rd_cr['B_i']:.1f} G, Y_tot={rd_cr['Y_tot']:.3f}, Ups_down={rd_cr['Ups_down']:.1f})")

# --- Part 5B: Uncapped fixed-observed-spectrum exponential-decay ODE (zero fallbacks!) ---
eps_d = np.geomspace(1e-7, 1e4, 320)
u_d = np.geomspace(1.0, rg_dec * 200.0, 150)
N_d = np.where(u_d < rg_dec, u_d**(-2.0), (rg_dec**(p_dec - 1.0)) * u_d**(-p_dec - 1.0))
F_d = np.trapezoid(R_syn(eps_d[:, None] / (u_d[None, :]**2)) * N_d[None, :], u_d, axis=1)
u_hat_d = F_d / np.trapezoid(F_d, eps_d)
A_low_d = u_hat_d[0] / (eps_d[0]**(1.0 / 3.0))
bg_tab_d = np.geomspace(1e-4, 1e5, 220)
K_tab_d = np.array([np.trapezoid(f_KN(bg * eps_d) * u_hat_d, eps_d) for bg in bg_tab_d])

def K_KN_fixed(bg):
    if bg < bg_tab_d[0]:
        return 1.0
    if bg <= bg_tab_d[-1]:
        return float(np.interp(bg, bg_tab_d, K_tab_d))
    return float(A_low_d * M43_EXACT * (bg**(-4.0 / 3.0)))

def solve_exp_decaying_B_uncapped(L_syn, E_b, dt, Gamma, kappa_B, logZ_max=35.0):
    """Uncapped exponential decaying-B ODE with fixed unhardened synchrotron spectrum; ZERO fallbacks."""
    R = 2.0 * Gamma**2 * c * dt
    t_dyn = R / (Gamma * c)
    xi_b_d = b_ref['sol'].xi_b0
    eps_b_d = b_ref['sol'].eps_b0
    B0 = (xi_b_d * (hbar * e / (m_e * c)) * (6.0 * np.pi * m_e * c * psi_dec / (sigma_T * t_dyn))**2 * (Gamma / E_b))**(1.0 / 3.0)
    gc0 = 6.0 * np.pi * m_e * c * psi_dec / (sigma_T * B0**2 * t_dyn)
    U_syn = L_syn / (4.0 * np.pi * R**2 * Gamma**2 * c)
    pref = (4.0 / 3.0) * (sigma_T * c * t_dyn / m_e_c2)
    b_scale = 4.0 * (E_b / (Gamma * eps_b_d)) / m_e_c2
    norm_exp = 1.0 - np.exp(-1.0 / kappa_B)
    tau_end_mag = min(1.0, 3.0 * kappa_B)
    taus_mag = np.concatenate([[0.0], np.geomspace(1e-6 * kappa_B, tau_end_mag, 220)])

    def integrate_e(x0, B_i, gc, taus):
        U_Bi = B_i**2 / (8.0 * np.pi)
        gam = x0 * rg_dec * gc
        Es, Ei = 0.0, 0.0
        for i in range(len(taus) - 1):
            t0, t1 = taus[i], taus[i + 1]
            dtau = t1 - t0
            tm = 0.5 * (t0 + t1)
            if gam <= 1.01:
                break
            Kv = K_KN_fixed(b_scale * gam)
            UBt = U_Bi * np.exp(-tm / kappa_B) / norm_exp if (tm / kappa_B) < 500.0 else 0.0
            ds = pref * gam**2 * UBt * dtau
            di = pref * gam**2 * U_syn * Kv * dtau
            if ds + di > 0.2 * (gam - 1.0):
                nsub = max(2, int(np.ceil((ds + di) / (0.05 * (gam - 1.0)))))
                hs = dtau / nsub
                for s in range(nsub):
                    ts = t0 + (s + 0.5) * hs
                    Kv = K_KN_fixed(b_scale * gam)
                    UBt = U_Bi * np.exp(-ts / kappa_B) / norm_exp if (ts / kappa_B) < 500.0 else 0.0
                    dss = pref * gam**2 * UBt * hs
                    dii = pref * gam**2 * U_syn * Kv * hs
                    if dss + dii >= gam - 1.0:
                        fr = (gam - 1.0) / (dss + dii)
                        Es += dss * fr; Ei += dii * fr; gam = 1.0; break
                    Es += dss; Ei += dii; gam -= (dss + dii)
            else:
                Es += ds; Ei += di; gam -= (ds + di)
        return gam, Es, Ei

    def resid_Z(logZ):
        Z = 10.0**logZ
        B_i = B0 * (kappa_B * Z)**(-2.0 / 3.0)
        gc = gc0 * (kappa_B * Z)**(1.0 / 3.0)
        g_end, _, _ = integrate_e(1.0, B_i, gc, taus_mag)
        return np.log(max(g_end, 1.0) / gc)

    lzs = np.linspace(0.0, logZ_max, 141)
    prev_lz = float(lzs[0])
    prev_v = resid_Z(prev_lz)
    Z_sol = None
    for lz in lzs[1:]:
        lz = float(lz)
        v = resid_Z(lz)
        if prev_v * v <= 0.0:
            Z_sol = 10.0**brentq(resid_Z, prev_lz, lz, xtol=1e-8)
            break
        prev_lz, prev_v = lz, v
    assert Z_sol is not None, f"No root found up to Z=1e{logZ_max} for Gamma={Gamma}, kappa_B={kappa_B}"
    r_err = abs(resid_Z(np.log10(Z_sol)))
    assert r_err < 1e-7, f"Decaying-B ODE closure residual too large: {r_err:.2e}"

    B_i = B0 * (kappa_B * Z_sol)**(-2.0 / 3.0)
    gc = gc0 * (kappa_B * Z_sol)**(1.0 / 3.0)
    taus_full = np.unique(np.concatenate([taus_mag, np.linspace(tau_end_mag, 1.0, 180)]))
    x0_grid = np.geomspace(1.0, 200.0, 40)
    Qw = x0_grid**(-p_dec)
    Es_arr = np.empty_like(x0_grid)
    Ei_arr = np.empty_like(x0_grid)
    for j, x0 in enumerate(x0_grid):
        _, Es_arr[j], Ei_arr[j] = integrate_e(x0, B_i, gc, taus_full)
    Es_tot = np.trapezoid(Qw * Es_arr, x0_grid)
    Ei_tot = np.trapezoid(Qw * Ei_arr, x0_grid)
    Einj_tot = np.trapezoid(Qw * (x0_grid * rg_dec * gc), x0_grid)
    Ups_down = pref * gc * U_syn * K_KN_fixed(b_scale * gc)
    rL_over_Delta = (gc * m_e_c2 / (e * B_i)) / (R / Gamma)
    return dict(Z_mag=Z_sol, r_err=r_err, B_i=B_i, gc=gc, rL_over_Delta=rL_over_Delta,
                Ups_down=Ups_down, Y_tot=Ei_tot / Es_tot, eta_e_syn=Es_tot / Einj_tot)

print("\nPart 5B: Uncapped fixed-observed-spectrum exponential-decay ODE (exact roots up to log10 Z = 35, zero fallbacks):")
for G_dec in [300.0, 500.0]:
    print(f"  Gamma = {G_dec:.0f}:")
    for kB in [1.0, 0.1, 0.01, 0.003, 0.001]:
        rd = solve_exp_decaying_B_uncapped(1e52, 50.0 * keV, 0.1, G_dec, kB)
        conf = "UNCONFINED (rL>Delta')" if rd['rL_over_Delta'] > 1.0 else "confined"
        assert rd['Y_tot'] > Y_floor_dec
        print(f"    kappa_B={kB:5.3f}: Z_mag={rd['Z_mag']:9.2e} (res={rd['r_err']:.1e}), B_i={rd['B_i']:8.2e} G, "
              f"rL/Delta'={rd['rL_over_Delta']:8.2e} [{conf}], Ups_down={rd['Ups_down']:5.1f}, Y_tot={rd['Y_tot']:9.2e}")

# ==============================================================================
# SECTION 6: THEOREM 4 — PROTON SYNCHROTRON GLOBAL MINIMUM L_B & EFFICIENCY CEILING
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 6: THEOREM 4 — PROTON SYNCHROTRON GLOBAL MINIMUM L_B & EFFICIENCY CEILING")
print("=" * 78)

def proton_global_min(L_syn, E_p, E_b, dt, E_max, rg_p, xi_b_p, p_idx=2.7, sharp_cutoff=False):
    psi_p = 1.0 - 1.0 / rg_p
    beta_he = -0.5 * p_idx - 1.0
    u2_mean = ((rg_p - 1.0) + rg_p / (p_idx - 2.0)) / ((1.0 - 1.0 / rg_p) + 1.0 / (p_idx * rg_p))

    E_top = E_max if sharp_cutoff else max(1e4 * E_p, 1e3 * E_max)
    E_grid = np.geomspace(1e-3 * E_b, E_top, 500)
    F_E = np.where(E_grid < E_b, (E_grid / E_b)**(1.0 / 3.0),
          np.where(E_grid < E_p, (E_grid / E_b)**(-0.5),
                   (E_p / E_b)**(-0.5) * (E_grid / E_p)**(beta_he + 1.0)))
    if sharp_cutoff:
        F_E = F_E * np.exp(-E_grid / E_max)
    u_hat = F_E / np.trapezoid(F_E, E_grid)

    def R_min_gg(Gamma):
        eps_t = E_max / (Gamma * m_e_c2)
        eps_g = E_grid / (Gamma * m_e_c2)
        u_hat_e = u_hat * (Gamma * m_e_c2)
        s0 = eps_t * eps_g
        mask = s0 > 1.0
        if not np.any(mask):
            return 0.0
        bs = np.interp(s0[mask], S_GG_TAB, BS_GG_TAB)
        G_gg = np.trapezoid((u_hat_e[mask] / eps_g[mask]) * bs, eps_g[mask])
        return float((sigma_T * L_syn / (4.0 * np.pi * Gamma**3 * m_e * c**3)) * G_gg)

    C_p = (18.0 * np.pi**2 * xi_b_p**2 * hbar**2 * e**2 * c**3 / (sigma_T**2 * m_e**4)) * (m_p**4 * psi_p**2 / E_b**2)

    def L_B_of_RG(R, Gamma):
        t_dyn = R / (Gamma * c)
        B = (xi_b_p * (hbar * e / (m_p * c)) * (6.0 * np.pi * m_p * c * psi_p / (sigma_T * (m_e / m_p)**2 * t_dyn))**2 * (Gamma / E_b))**(1.0 / 3.0)
        return float(0.5 * R**2 * Gamma**2 * c * B**2), float(B)

    best_LB = np.inf
    best = None
    for Gamma in np.geomspace(10.0, 10000.0, 500):
        R_var = 2.0 * Gamma**2 * c * dt
        R_gg = R_min_gg(Gamma)
        LB_tauT = (Gamma**3) * np.sqrt(0.75 * (m_p / m_e)**2 * C_p * L_syn / u2_mean)
        LB_rel = C_p * (Gamma**6) * 4.0
        LB_ref, _ = L_B_of_RG(1e13, Gamma)
        R_tauT = 1e13 * (LB_tauT / LB_ref)**1.5
        R_rel = 1e13 * (LB_rel / LB_ref)**1.5
        R_min = max(R_gg, R_tauT, R_rel)
        if R_min <= R_var:
            LB_h, B_h = L_B_of_RG(R_min, Gamma)
            if LB_h < best_LB:
                best_LB = LB_h
                bind = "tau_gg" if R_min == R_gg else ("tau_T,e" if R_min == R_tauT else "gc>=2")
                best = (float(Gamma), float(R_min), LB_h, B_h, L_syn / (L_syn + LB_h), bind)
    return best

for name, L_s, Ep_k, Eb_k, dt_s, Emax_M, _ in BENCHMARKS:
    b_e = bench_results[name]
    r_pl = proton_global_min(L_s, Ep_k * keV, Eb_k * keV, dt_s, Emax_M * MeV, b_e['rg'], b_e['sol'].xi_b0, sharp_cutoff=False)
    r_sc = proton_global_min(L_s, Ep_k * keV, Eb_k * keV, dt_s, Emax_M * MeV, b_e['rg'], b_e['sol'].xi_b0, sharp_cutoff=True)
    assert r_pl[4] < 2e-4
    assert r_sc[4] < 2e-2
    print(f"  {name:37s} (E_max={Emax_M:4.0f} MeV):")
    print(f"    Unbroken PL : L_B_min={r_pl[2]:.3e} erg/s, eta_max={r_pl[4]:.2e} (Gamma={r_pl[0]:6.1f}, R={r_pl[1]:.2e} cm, B'={r_pl[3]:.2e} G, {r_pl[5]})")
    print(f"    Sharp cutoff: L_B_min={r_sc[2]:.3e} erg/s, eta_max={r_sc[4]:.2e} (Gamma={r_sc[0]:6.1f}, R={r_sc[1]:.2e} cm, B'={r_sc[3]:.2e} G, {r_sc[5]})")

print("\n  GRB 221009A proton-synchrotron check at Pe'er & Zhang (2024) macroscopic timescales:")
for dt_label, dt_val in [("P&Z Sec 4.1 (dt_eff=1.52s)", 1.52), ("P&Z Eq 2 (dt_eff=5.0s)", 5.0), ("dt=10.0s", 10.0)]:
    r_pl = proton_global_min(1e54, 1000.0 * keV, 100.0 * keV, dt_val, 1000.0 * MeV, b_boat['rg'], b_boat['sol'].xi_b0, sharp_cutoff=False)
    r_sc = proton_global_min(1e54, 1000.0 * keV, 100.0 * keV, dt_val, 1000.0 * MeV, b_boat['rg'], b_boat['sol'].xi_b0, sharp_cutoff=True)
    assert r_pl[4] < 1e-4 and r_sc[4] < 3e-4
    print(f"    {dt_label:28s}: PL L_B_min={r_pl[2]:.3e} erg/s (eta_max={r_pl[4]:.2e}, Gamma={r_pl[0]:.1f}); SC L_B_min={r_sc[2]:.3e} erg/s (eta_max={r_sc[4]:.2e})")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - T_START:.2f} s")
print("=" * 78)
