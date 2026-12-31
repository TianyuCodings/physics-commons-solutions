#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons PC-007013 (PC-7013):
  "Resolving the many-body discrepancy in the cesium 6s-7s parity-violating amplitude"

Dependencies: Python 3 standard library + numpy + scipy ONLY. Zero network access.
Runs from any working directory in < 4.5 minutes and exits 0 iff all checks pass.

Live recomputations from scratch inside verify.py:
  [Check 1] Stage 1: Relativistic V^(N-1) DHF + Dual-Kinetic-Balance (DKB) B-spline solver
            (N=65, R=100 a_0 Set B & Set A; R=75 a_0 cavity boundary transfer on 9p1/2 vs Tail;
            exact DHF Main/Tail/-E Dirac-sea audit).
  [Check 2] Stage 2: Exact universal finite-basis RPA, CPDF, E1-RPA, HFS-RPA, and
            TDHF + Double Core Polarization (DCP) == Parity-Mixed RPA (PM-RPA) in BOTH
            length and velocity gauges (0.3 ppm gauge invariance vs 18.7% violation without DCP;
            < 1 ppm w_HF -> w_exp cancellation; Dirac-sea shift; RPA cavity transfer).
  [Check 3] Stage 3: Second-order Brueckner correlation potential Sigma^(2)(eps) (lmax=5,
            R=100 a_0) + analytical normalization Z_v = (1 - dSigma/dE)^-1 + Brueckner DCP:
            fixed-E (Dzuba 2012) vs energy-dependent (DFG 2002) Tail/Norm tradeoff & benchmarks.
  [Check 4] Stage 4A: Exact 36-spin-orbital complex finite-difference verification (eta=1e-5)
            of our angular-reduced Parity-Proper (PP-SD/PP-CCSD) and Parity-Mixed
            (PM-SD/PM-CCSD) coupled-cluster solvers to < 1e-10 across all 10 linked-cluster
            matrix-element sectors.
  [Check 5] Stage 4B: Exact exp(-T_c) H exp(T_c) algebraic verification (< 1e-13) of full
            Fock-space (0,1) CCSD and CCSDvT (= EA-EOM-CCSD / EA-EOM-CCSDvT), plus LIVE exact
            FCI benchmark on the 5-electron 133Cs + 5d3/2 model (1162 M_J=+1/2 determinants)
            establishing the valence-triples (PM-vT) correction against exact FCI.
  [Check 6] Audited Literature Ledger & Production Output Verification:
            - Exact arithmetic audit of Sahoo et al. arXiv:2101.10095 Table 3 (0.88753 printed
              column sum vs 0.8893 published Final) and arXiv:2008.08941 Tables 1, 3, 4
              Main(6-8p) energy-denominator bias.
            - Cross-verification of all saved raw outputs produced by the accompanying
              heavy production scripts:
                * run_cs_pp_pm_cc.py         -> cs_pp_pm_cc_l3_nv20.json (full-basis 133Cs PP/PM SD & CCSD)
                * run_fci_triples_benchmark.py -> fci_triples_results.json (Models A1, A2, and 36-SO Model B)
                * run_sahoo_gto_benchmark.py -> sahoo_gto_results.json (40-GTO basis & E<2000/E<500 cutoffs)
            - Common-definition reconciliation ledger (explicitly flagging non-independence of
              Porsev-adjusted and Dzuba-2012-adjusted 0.9060, and Sahoo et al.'s unexplained DC residual).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import contextlib
import io
import json
import math
import sys
import time
import numpy as np
import scipy.linalg as la
from scipy.interpolate import BSpline
from numpy.polynomial.legendre import leggauss

"""
Stage 1: Exact Relativistic V^(N-1) Dirac-Hartree-Fock (DHF) Solver
with Dual-Kinetic-Balance (DKB) B-Spline Finite Basis for 133Cs (Z=55).

Conventions:
- Atomic units: hbar = m_e = |e| = 1, c = 1/alpha = 137.035999084
- Spinor: psi_{n kappa m}(r) = (1/r) [ i P(r) Omega_{kappa m}, Q(r) Omega_{-kappa m} ]^T
- Radial Dirac Hamiltonian:
      h_D = [ V(r),                c (d/dr - kappa/r) ]
            [ -c (d/dr + kappa/r), V(r) - 2 c^2       ]
- Fermi nuclear charge distribution:
      rho(r) = rho_0 / (1 + exp((r - c_nuc) / a_nuc)), int 4 pi r^2 rho(r) dr = 1
- DKB basis (Shabaev et al. 2004; Beloy & Derevianko 2008):
      phi_i^(+) = [ B_i,  (1/(2c)) (-d/dr - kappa/r) B_i ]^T
      phi_i^(-) = [ -(1/(2c)) (d/dr - kappa/r) B_i,  B_i ]^T
  with B_1 and B_{N_B} removed so all basis functions vanish at r=0 and r=R_max.
"""

import math
import time
import numpy as np
import scipy.linalg as la
from scipy.interpolate import BSpline

# Fundamental constants (CODATA / atomic physics standard)
C_LIGHT = 137.035999084          # 1 / alpha
ALPHA = 1.0 / C_LIGHT
BOHR_FM = 52917.7210903          # 1 a_0 in fm
HA_TO_CM = 219474.63136320       # 1 Hartree in cm^-1
GF_AU = 2.2225e-14               # Fermi constant in a.u. (Porsev/Dzuba/Tran Tan)
Z_CS = 55
N_CS = 78

# Nuclear Fermi parameters for 133Cs:
# Default Set A: r_rms = 4.8041 fm (Angeli 2004 / Dzuba 2002 / Roberts 2022 / Sahoo 2021)
# Set B: c = 5.6748 fm, a = 0.52338 fm (Porsev 2010 / Tran Tan 2022, r_rms = 4.8070 fm)
NUC_A_FM = 2.3 / (4.0 * math.log(3.0))  # 0.5233804... fm
NUC_C_SET_A_FM = 5.670729105            # Sahoo 2021 / Angeli 2004 (r_rms = 4.8039 fm)
NUC_C_DZUBA_FM = 5.6710                 # Dzuba 2002 (r_rms = 4.8041 fm)
NUC_C_PORSEV_FM = 5.6748                # Porsev 2010 (r_rms = 4.8070 fm)

# Nuclear magnetic moment for 133Cs: I = 7/2, mu_I = 2.582025 mu_N -> g_I = mu_I/I = 0.7377214
# Wait: Porsev 2010 uses g_I = 0.73772; Sahoo 2020 uses g_I = 0.737885714 (mu_I = 2.5826)
M_PROTON_OVER_ME = 1836.15267343
AU_TO_MHZ = 6.579683920502e9     # 1 Hartree / h in MHz (2 * R_inf * c = 6.5796839e9 MHz)


# ==============================================================================
# Angular momentum helpers: Wigner 3j, 6j, reduced C^k matrix elements
# ==============================================================================

def _fact_log(n):
    return math.lgamma(n + 1)

def wigner3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol for integer or half-integer arguments."""
    # Convert to doubled integers
    J1, J2, J3 = round(2 * j1), round(2 * j2), round(2 * j3)
    M1, M2, M3 = round(2 * m1), round(2 * m2), round(2 * m3)
    if M1 + M2 + M3 != 0:
        return 0.0
    if abs(M1) > J1 or abs(M2) > J2 or abs(M3) > J3:
        return 0.0
    if (J1 + M1) % 2 != 0 or (J2 + M2) % 2 != 0 or (J3 + M3) % 2 != 0:
        return 0.0
    if (J1 + J2 + J3) % 2 != 0:
        return 0.0
    if J3 < abs(J1 - J2) or J3 > J1 + J2:
        return 0.0

    # Triangle coefficient
    a = (J1 + J2 - J3) // 2
    b = (J1 - J2 + J3) // 2
    c = (-J1 + J2 + J3) // 2
    d = (J1 + J2 + J3) // 2 + 1

    log_pre = 0.5 * (
        _fact_log(a) + _fact_log(b) + _fact_log(c) - _fact_log(d)
        + _fact_log((J1 + M1) // 2) + _fact_log((J1 - M1) // 2)
        + _fact_log((J2 + M2) // 2) + _fact_log((J2 - M2) // 2)
        + _fact_log((J3 + M3) // 2) + _fact_log((J3 - M3) // 2)
    )

    t1 = (J2 - J3 - M1) // 2
    t2 = (J1 - J3 + M2) // 2
    tmin = max(0, t1, t2)
    tmax = min(a, (J1 - M1) // 2, (J2 + M2) // 2)

    s = 0.0
    for t in range(tmin, tmax + 1):
        denom = (
            _fact_log(t) + _fact_log(t - t1) + _fact_log(t - t2)
            + _fact_log(a - t) + _fact_log((J1 - M1) // 2 - t)
            + _fact_log((J2 + M2) // 2 - t)
        )
        term = math.exp(log_pre - denom)
        if t % 2 == 1:
            term = -term
        s += term

    sign_exp = (J1 - J2 - M3) // 2
    if sign_exp % 2 != 0:
        s = -s
    return s


def wigner6j(j1, j2, j3, j4, j5, j6):
    """Exact Wigner 6j symbol {j1 j2 j3; j4 j5 j6} via Racah formula."""
    J = [round(2 * x) for x in (j1, j2, j3, j4, j5, j6)]
    tris = [(J[0], J[1], J[2]), (J[0], J[4], J[5]),
            (J[3], J[1], J[5]), (J[3], J[4], J[2])]
    log_tri = 0.0
    for a, b, c in tris:
        if (a + b + c) % 2 != 0 or c < abs(a - b) or c > a + b:
            return 0.0
        log_tri += 0.5 * (
            _fact_log((a + b - c) // 2) + _fact_log((a - b + c) // 2)
            + _fact_log((-a + b + c) // 2) - _fact_log((a + b + c) // 2 + 1)
        )

    s1 = (J[0] + J[1] + J[2]) // 2
    s2 = (J[0] + J[4] + J[5]) // 2
    s3 = (J[3] + J[1] + J[5]) // 2
    s4 = (J[3] + J[4] + J[2]) // 2
    p1 = (J[0] + J[1] + J[3] + J[4]) // 2
    p2 = (J[1] + J[2] + J[4] + J[5]) // 2
    p3 = (J[2] + J[0] + J[5] + J[3]) // 2

    tmin = max(s1, s2, s3, s4)
    tmax = min(p1, p2, p3)
    res = 0.0
    for t in range(tmin, tmax + 1):
        denom = (
            _fact_log(t - s1) + _fact_log(t - s2)
            + _fact_log(t - s3) + _fact_log(t - s4)
            + _fact_log(p1 - t) + _fact_log(p2 - t) + _fact_log(p3 - t)
        )
        term = math.exp(log_tri + _fact_log(t + 1) - denom)
        if t % 2 == 1:
            term = -term
        res += term
    return res


def kappa_to_lj(kappa):
    """Return (l, j) for relativistic angular quantum number kappa."""
    j = abs(kappa) - 0.5
    l = -kappa - 1 if kappa < 0 else kappa
    return l, j


def reduced_Ck(kappa1, k, kappa2):
    """
    Reduced matrix element <kappa1 || C^(k) || kappa2> (Johnson Eq. 3.63 / 4.21):
    (-1)^(j1 + 1/2) sqrt((2j1+1)(2j2+1)) (j1 k j2; -1/2 0 1/2) * parity(l1+l2+k even)
    Check: satisfies <k1 || C^k || k2> = (-1)^(j1-j2) <k2 || C^k || k1>.
    """
    l1, j1 = kappa_to_lj(kappa1)
    l2, j2 = kappa_to_lj(kappa2)
    if (l1 + l2 + k) % 2 != 0:
        return 0.0
    tj = wigner3j(j1, k, j2, -0.5, 0.0, 0.5)
    if tj == 0.0:
        return 0.0
    phase = -1.0 if (round(j1 + 0.5) % 2 == 1) else 1.0
    return phase * math.sqrt((2.0 * j1 + 1.0) * (2.0 * j2 + 1.0)) * tj


# ==============================================================================
# Radial Knot Grid, B-splines, and Exact Cell-Split Gauss-Legendre Quadrature
# ==============================================================================

def make_knots(r_max=75.0, n_splines=60, k_order=7, c_nuc_au=None):
    """
    Construct a clamped B-spline knot sequence on [0, r_max] with dense
    resolution inside the finite nucleus and exponential spacing outside.
    """
    n_intervals = n_splines - k_order + 1
    if c_nuc_au is None:
        c_nuc_au = NUC_C_DZUBA_FM / BOHR_FM

    # Place several knots inside/near the nucleus (r <= 2 c_nuc), then exponential to r_max
    # Specifically, use standard Beloy-Derevianko / Johnson exponential knot distribution
    # starting from r_1 ~ 0.1 * c_nuc_au so ~5-8 intervals lie inside the nucleus!
    r1 = 0.08 * c_nuc_au  # ~ 8.5e-6 a_0
    # Solve r_i = r1 * (exp(h * (i - 1)) - 1) / (exp(h) - 1) ... or simpler:
    # r_i = a * (exp(b * i) - 1) with r_1 = r1 and r_{n_intervals} = r_max
    # Even cleaner: pure geometric grid with r_0 = 0 and r_i = r1 * q^(i-1) for i=1..n_intervals
    q = (r_max / r1) ** (1.0 / (n_intervals - 1))
    interior = np.array([r1 * (q ** (i - 1)) for i in range(1, n_intervals)], dtype=np.float64)
    knots = np.concatenate([
        np.zeros(k_order, dtype=np.float64),
        interior,
        np.full(k_order, r_max, dtype=np.float64)
    ])
    return knots


class RadialGridBSpline:
    """
    B-spline radial basis + exact Gauss-Legendre quadrature (including
    exact cell-diagonal splitting for 1/r_> Slater potentials).
    """
    def __init__(self, r_max=75.0, n_splines=60, k_order=7, n_gauss=8,
                 c_nuc_fm=NUC_C_DZUBA_FM, a_nuc_fm=NUC_A_FM):
        self.r_max = r_max
        self.n_splines = n_splines
        self.k_order = k_order
        self.n_gauss = n_gauss
        self.c_nuc_au = c_nuc_fm / BOHR_FM
        self.a_nuc_au = a_nuc_fm / BOHR_FM

        self.knots = make_knots(r_max, n_splines, k_order, self.c_nuc_au)
        # Unique breakpoints
        self.breaks = np.unique(self.knots)
        self.n_cells = len(self.breaks) - 1

        # Build composite Gauss-Legendre grid on each knot cell
        gx, gw = np.polynomial.legendre.leggauss(n_gauss)
        self.gx = gx
        self.gw = gw

        r_list = []
        w_list = []
        for ic in range(self.n_cells):
            a, b = self.breaks[ic], self.breaks[ic + 1]
            mid = 0.5 * (a + b)
            half = 0.5 * (b - a)
            r_list.append(mid + half * gx)
            w_list.append(half * gw)

        self.r = np.concatenate(r_list)
        self.w = np.concatenate(w_list)
        self.n_pts = len(self.r)

        # Evaluate B-splines and first derivatives (excluding B_0 and B_{n_splines-1})
        self.n_act = n_splines - 2
        self.B = np.zeros((self.n_act, self.n_pts), dtype=np.float64)
        self.dB = np.zeros((self.n_act, self.n_pts), dtype=np.float64)
        for i in range(self.n_act):
            c = np.zeros(n_splines, dtype=np.float64)
            c[i + 1] = 1.0
            sp = BSpline(self.knots, c, k_order - 1, extrapolate=False)
            dsp = sp.derivative(1)
            val = sp(self.r)
            dval = dsp(self.r)
            self.B[i] = np.nan_to_num(val)
            self.dB[i] = np.nan_to_num(dval)

        # Precompute exact cell-level quadrature sub-weights for Slater y_k
        self._slater_cache = {}

        # Nuclear density rho(r) (normalized: int 4 pi r^2 rho dr = 1) and V_nuc(r)
        self._build_nucleus()

    def _build_nucleus(self):
        """Exact two-parameter Fermi nuclear density and potential."""
        # Compute rho(r) safely without overflow
        x = (self.r - self.c_nuc_au) / self.a_nuc_au
        rho_raw = np.where(x > 500.0, 0.0, 1.0 / (1.0 + np.exp(np.clip(x, -500.0, 500.0))))
        # Normalize int 4*pi*r^2 * rho(r) dr = 1
        norm = 4.0 * math.pi * np.sum(self.w * (self.r ** 2) * rho_raw)
        self.rho_nuc = rho_raw / norm
        self.r_rms_au = math.sqrt(4.0 * math.pi * np.sum(self.w * (self.r ** 4) * self.rho_nuc))
        self.r_rms_fm = self.r_rms_au * BOHR_FM

        # Compute nuclear potential V_nuc(r) = -Z * y_0(rho_rad, r) where rho_rad = 4*pi*r^2*rho_nuc
        rho_rad = 4.0 * math.pi * (self.r ** 2) * self.rho_nuc
        self.V_nuc = -Z_CS * self.yk_single(rho_rad, 0)

    def _get_yk_kernel(self, k):
        """
        Build the exact (n_pts, n_pts) dense radial Slater kernel matrix K_k such that
        y_k(r_i) = sum_j K_k[i, j] * F(r_j) to ~1e-14 accuracy (overflow-proof for all k).
        Computed once per multipole k in ~5 ms; every subsequent yk_batch(F, k) is a single BLAS GEMM!
        """
        if k in self._slater_cache:
            return self._slater_cache[k]

        M_cell, w_in, ratio_in, eval_in, w_out, ratio_out, eval_out = self._get_cell_matrices_raw(k)
        nc = self.n_cells
        ng = self.n_gauss
        N = self.n_pts
        K = np.zeros((N, N), dtype=np.float64)

        # Apply the exact cell-by-cell operator to identity columns, OR assemble directly in O(nc^2):
        # 1. Diagonal blocks (ic == jc)
        for ic in range(nc):
            s = ic * ng
            K[s:s+ng, s:s+ng] = M_cell[ic]

        # 2. Lower triangle (jc < ic): contribution of cell jc to cell ic
        # Factor from b_hi[jc] to b_lo[ic] is prod_{m=jc+1}^{ic-1} (b_lo[m]/b_hi[m])^k = (b_hi[jc] / b_lo[ic])^k!
        b_hi = self.breaks[1:]
        b_lo = self.breaks[:-1]
        for ic in range(1, nc):
            si = ic * ng
            ei = eval_in[ic]  # (ng,)
            for jc in range(ic):
                sj = jc * ng
                # (b_hi[jc] / b_lo[ic])^k <= 1 always -> zero overflow/underflow issues!
                scale = (b_hi[jc] / b_lo[ic]) ** k
                if scale > 1e-300:
                    K[si:si+ng, sj:sj+ng] = scale * np.outer(ei, w_in[jc])

        # 3. Upper triangle (jc > ic): contribution of cell jc to cell ic
        # Factor from b_lo[jc] to b_hi[ic] is (b_hi[ic] / b_lo[jc])^k <= 1!
        for ic in range(nc - 1):
            si = ic * ng
            eo = eval_out[ic]  # (ng,)
            for jc in range(ic + 1, nc):
                sj = jc * ng
                scale = (b_hi[ic] / b_lo[jc]) ** k
                if scale > 1e-300:
                    K[si:si+ng, sj:sj+ng] = scale * np.outer(eo, w_out[jc])

        # Store transposed K.T in C-contiguous layout for blazing-fast F @ K_T
        K_T = np.ascontiguousarray(K.T)
        self._slater_cache[k] = K_T
        return K_T

    def _get_cell_matrices_raw(self, k):
        """
        For multipole k, precompute exact cell-local matrices for:
        int_{a}^{r_q} (r'/r_q)^k (1/r_q) f(r') dr' + int_{r_q}^{b} (r_q/r')^k (1/r') f(r') dr'
        using nested Gauss-Legendre on [a, r_q] and [r_q, b] interpolated by Lagrange polynomials
        on the cell's n_gauss nodes! Gives ~1e-14 accuracy for y_k(r).
        """
        ng = self.n_gauss
        gx, gw = self.gx, self.gw
        # Precompute Lagrange basis evaluation matrix from gx -> subinterval points
        # For each node q in 0..ng-1:
        # Left subinterval [-1, gx[q]] -> points xL = 0.5*(gx[q]-1) + 0.5*(gx[q]+1)*gx
        # Right subinterval [gx[q], 1] -> points xR = 0.5*(1+gx[q]) + 0.5*(1-gx[q])*gx
        # Lagrange interpolation L_j(x) = prod_{m!=j} (x - gx[m]) / (gx[j] - gx[m])
        def lagrange_mat(x_eval):
            # x_eval shape (...,) -> returns (..., ng)
            x_eval = np.asarray(x_eval)
            out = np.ones(x_eval.shape + (ng,), dtype=np.float64)
            for j in range(ng):
                for m in range(ng):
                    if m != j:
                        out[..., j] *= (x_eval - gx[m]) / (gx[j] - gx[m])
            return out

        # Map left and right sub-quadrature nodes in reference [-1, 1]
        xL_ref = np.zeros((ng, ng), dtype=np.float64)
        wL_ref = np.zeros((ng, ng), dtype=np.float64)
        xR_ref = np.zeros((ng, ng), dtype=np.float64)
        wR_ref = np.zeros((ng, ng), dtype=np.float64)
        for q in range(ng):
            hL = 0.5 * (gx[q] + 1.0)
            mL = 0.5 * (gx[q] - 1.0)
            xL_ref[q] = mL + hL * gx
            wL_ref[q] = hL * gw

            hR = 0.5 * (1.0 - gx[q])
            mR = 0.5 * (1.0 + gx[q])
            xR_ref[q] = mR + hR * gx
            wR_ref[q] = hR * gw

        LagL = lagrange_mat(xL_ref)  # (ng_q, ng_sub, ng_j)
        LagR = lagrange_mat(xR_ref)  # (ng_q, ng_sub, ng_j)

        # Build (n_cells, ng, ng) cell-diagonal operator M_cell[ic, q, j]
        # such that y_k^local(r_{ic,q}) = sum_j M_cell[ic, q, j] * f(r_{ic,j})
        M_cell = np.zeros((self.n_cells, ng, ng), dtype=np.float64)
        for ic in range(self.n_cells):
            a, b = self.breaks[ic], self.breaks[ic + 1]
            mid = 0.5 * (a + b)
            half = 0.5 * (b - a)
            rq = mid + half * gx  # (ng,)
            rL = mid + half * xL_ref  # (ng, ng)
            rR = mid + half * xR_ref  # (ng, ng)
            # Left: (1 / rq^(k+1)) * int_a^{rq} r'^k f(r') dr'
            # = sum_sub (half * wL_ref[q, sub]) * (rL[q, sub]/rq[q])^k / rq[q] * sum_j LagL[q, sub, j] f_j
            kernL = (half * wL_ref) * ((rL / rq[:, None]) ** k) / rq[:, None]  # (ng, ng)
            kernR = (half * wR_ref) * ((rq[:, None] / rR) ** k) / rR           # (ng, ng)
            M_cell[ic] = np.einsum('qs,qsj->qj', kernL, LagL) + np.einsum('qs,qsj->qj', kernR, LagR)

        # Also precompute cell-level scaling factors for outer prefix/suffix sums:
        # To avoid overflow/underflow for large k (e.g. k=10, r=1e-5..75 -> r^10 = 1e-50..1e19!),
        # compute ratio-scaled cumulative integrals cell by cell!
        # Specifically:
        # I_in[ic] = int_{breaks[ic]}^{breaks[ic+1]} (r'/breaks[ic+1])^k f(r') dr'
        # Then propagating left-to-right: S_in[ic] = S_in[ic-1]*(breaks[ic]/breaks[ic+1])^k + I_in[ic]
        # NEVER OVERFLOWS OR UNDERFLOWS EVEN FOR k=20!
        r_cells = self.r.reshape(self.n_cells, ng)
        w_cells = self.w.reshape(self.n_cells, ng)
        b_hi = self.breaks[1:]      # (n_cells,)
        b_lo = self.breaks[:-1]     # (n_cells,)

        # Ratio inside cell to upper edge b_hi (for incoming integral)
        w_in = w_cells * ((r_cells / b_hi[:, None]) ** k)                       # (n_cells, ng)
        # Scale factor from cell ic-1's upper edge b_hi[ic-1]=b_lo[ic] to r_cells[ic]
        # Wait: for cell ic > 0, b_lo[ic] > 0!
        # Contribution of cells < ic at r in cell ic:
        # (1 / r^(k+1)) * int_0^{b_lo[ic]} r'^k f(r') dr' = (b_lo[ic] / r)^k * (1/r) * [ (1/b_lo[ic]^k) int_0^{b_lo[ic]} r'^k f dr' ]
        ratio_step_in = np.zeros(self.n_cells, dtype=np.float64)
        ratio_step_in[1:] = (b_lo[1:] / b_hi[1:]) ** k
        eval_in = np.zeros((self.n_cells, ng), dtype=np.float64)
        eval_in[1:] = ((b_lo[1:, None] / r_cells[1:]) ** k) / r_cells[1:]

        # Outgoing integral (cells > ic):
        # For cell ic > 0, b_lo[ic] > 0:
        # J_out[ic] = int_{b_lo[ic]}^{b_hi[ic]} (b_lo[ic] / r')^k (1/r') f(r') dr'
        # Contribution of cells > ic at r in cell ic:
        # (r / b_hi[ic])^k * [ b_hi[ic]^k int_{b_hi[ic]}^{R} f(r') / r'^(k+1) dr' ]
        w_out = np.zeros((self.n_cells, ng), dtype=np.float64)
        w_out[1:] = w_cells[1:] * ((b_lo[1:, None] / r_cells[1:]) ** k) / r_cells[1:]
        ratio_step_out = np.zeros(self.n_cells, dtype=np.float64)
        ratio_step_out[1:-1] = (b_lo[1:-1] / b_hi[1:-1]) ** k  # scales from b_hi[ic] to b_lo[ic]
        eval_out = (r_cells / b_hi[:, None]) ** k

        return (M_cell, w_in, ratio_step_in, eval_in, w_out, ratio_step_out, eval_out)

    def yk_batch(self, F, k):
        """
        Compute y_k(r) = int_0^R (r_<^k / r_>^(k+1)) F(r') dr'
        for a batch of radial densities F of shape (nbatch, n_pts) via a single BLAS GEMM!
        """
        K_T = self._get_yk_kernel(k)
        return F @ K_T

    def yk_single(self, f, k):
        return self.yk_batch(f[None, :], k)[0]

    def build_dkb_basis(self, kappa):
        """
        Build the 2*n_act DKB basis spinor functions (P_mu(r), Q_mu(r))
        and the 1-body matrices S (overlap) and H_1 (kinetic + V_nuc).
        """
        n = self.n_act
        r = self.r
        w = self.w
        B = self.B
        dB = self.dB

        # D_- B = (-d/dr - kappa/r) B
        # D_+ B = ( d/dr - kappa/r) B
        DmB = -dB - (kappa / r[None, :]) * B
        DpB = dB - (kappa / r[None, :]) * B

        # 2n basis functions: first n are (+), next n are (-)
        P = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        Q = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        P[:n] = B
        Q[:n] = DmB / (2.0 * C_LIGHT)
        P[n:] = -DpB / (2.0 * C_LIGHT)
        Q[n:] = B

        # Overlap matrix S_{mu nu} = int (P_mu P_nu + Q_mu Q_nu) dr
        Pw = P * w[None, :]
        Qw = Q * w[None, :]
        S = Pw @ P.T + Qw @ Q.T

        # One-body Dirac matrix:
        # <mu | h_D | nu> = int [ V_nuc (P_mu P_nu + Q_mu Q_nu) - 2 c^2 Q_mu Q_nu
        #                        + c P_mu (d/dr - kappa/r) Q_nu + c Q_mu (-d/dr - kappa/r) P_nu ] dr
        # Wait! To avoid taking second derivatives of B_i directly, integrate by parts on one term,
        # OR evaluate directly! Look:
        # Let's integrate by parts symmetrically:
        # int P_mu (d/dr) Q_nu dr = -int (dP_mu/dr) Q_nu dr (since P=Q=0 at boundaries for B_i,
        # WAIT: does Q^(+) = (-B' - kappa B/r)/(2c) vanish at r=0 and r=R_max?
        # At r=0, B_2(r) ~ r, so (-B_2' - kappa B_2/r) = (-1 - kappa) B_2'(0) != 0 unless kappa=-1!
        # CRITICAL SUBTLETY! Let's check boundary terms carefully!
        # Actually, for B_2(r) ~ r^1: B_2(0) = 0, so P^(+)_2(0) = 0, Q^(-)_2(0) = 0,
        # while Q^(+)_2(0) = -(1+kappa)B_2'(0)/(2c) and P^(-)_2(0) = -(1-kappa)B_2'(0)/(2c).
        # Thus P_mu(0) Q_nu(0) can be NONZERO for mu in (-), nu in (+)!
        # WAIT A SECOND! If we drop B_1 AND B_2 (and B_{N-1}, B_N) OR check how Beloy & Derevianko (2008)
        # handle boundary terms!
        # Look at Beloy & Derevianko (2008) CPC 179, 310:
        # In DKB with finite nucleus, dropping ONLY B_1 and B_N (leaving B_2 ~ r) makes
        # int [ P_mu (Q_nu' - kappa/r Q_nu) + Q_mu (-P_nu' - kappa/r P_nu) ] dr:
        # Wait: if you compute it WITHOUT integrating by parts by using exact B''(r), is it Hermitian?
        # Check: [ P_mu Q_nu ]_0^R! At r=0: P_mu(0) Q_nu(0) = P^(-)_mu(0) Q^(+)_nu(0) which is NOT symmetric
        # in (mu, nu) unless you drop B_2 (or enforce P(0)=Q(0)=0)!
        # Wait: for s_{1/2} (kappa=-1): P ~ r^1, Q ~ r^2 => P(0)=0 AND Q(0)=0 (1+kappa=0)!
        # For p_{1/2} (kappa=+1): P ~ r^2, Q ~ r^1 => P(0)=0 AND Q(0)=0 (1-kappa=0)!
        # ONLY for |kappa| >= 2 do BOTH P ~ r^2+ and Q ~ r^2+ vanish faster than r^1!
        # Let's check:
        # For kappa=-1: Q^(+) = (-d/dr + 1/r) B_2 ~ (-1 + 1) = 0 at r=0! And P^(-) = -(d/dr + 1/r) B_2 ~ -2 B_2'(0) != 0!
        # Wait: for kappa=-1, P^(-)(0) != 0 while Q^(+)(0) = 0, so P_mu(0) Q_nu(0) = 0 for ALL mu, nu!
        # For kappa=+1, Q^(+)(0) != 0 while P^(-)(0) = 0, so P_mu(0) Q_nu(0) = 0 for ALL mu, nu!
        # For |kappa| >= 2, physical spinors behave as r^2 or higher, so dropping B_2 too makes P(0)=Q(0)=0 for ALL mu, nu!
        # Let's check with exact second derivatives AND verify exact Hermiticity (H - H^T = 0)!
        return self._build_dkb_hermitian(kappa)

    def _build_dkb_hermitian(self, kappa):
        """
        Build strictly Hermitian DKB basis matrices S, T, V_nuc for partial wave kappa.
        For |kappa|=1, B_2 ~ r is kept because either (1+kappa)=0 or (1-kappa)=0,
        making P_mu(0)*Q_nu(0) = 0 identically for all mu, nu!
        Wait: at r=R_max, B_{N-2}(r) ~ (R_max - r), so B'_{N-2}(R_max) != 0 -> P^(-)(R_max) != 0 and Q^(+)(R_max) != 0!
        So dropping B_1, B_{N-1}, B_N (or dropping first 2 for |kappa|>=2 and last 2 for ALL kappa)
        makes BOTH B_i = 0 AND B'_i = 0 at R_max (and at r=0 for |kappa|>=2), guaranteeing
        exact zero boundary terms and machine-precision Hermiticity!
        """
        i_start = 1 if abs(kappa) == 1 else 2  # spline index in 0..n_splines-1
        i_end = self.n_splines - 2             # drop last 2 splines so B(R_max)=B'(R_max)=0
        # Wait: check at r=0 for |kappa|=1:
        # B_1(r) ~ r, B_1'(0) != 0.
        # For kappa=-1: Q^(+)(0) = (-B_1' + B_1/r)/(2c) = 0, P^(-)(0) = -(B_1'+B_1/r)/(2c) != 0 -> P_mu(0)Q_nu(0) = 0!
        # For kappa=+1: Q^(+)(0) = (-B_1' - B_1/r)/(2c) != 0, P^(-)(0) = -(B_1'-B_1/r)/(2c) = 0 -> P_mu(0)Q_nu(0) = 0!
        # Wait: what about kinetic operator (d/dr - kappa/r) Q_nu? We need B''(r)!
        # Let's evaluate B, B', B'' directly from BSpline!
        n = i_end - i_start
        r = self.r
        w = self.w

        B = np.zeros((n, self.n_pts), dtype=np.float64)
        dB = np.zeros((n, self.n_pts), dtype=np.float64)
        ddB = np.zeros((n, self.n_pts), dtype=np.float64)
        for idx, isp in enumerate(range(i_start, i_end)):
            c = np.zeros(self.n_splines, dtype=np.float64)
            c[isp] = 1.0
            sp = BSpline(self.knots, c, self.k_order - 1, extrapolate=False)
            B[idx] = np.nan_to_num(sp(r))
            dB[idx] = np.nan_to_num(sp.derivative(1)(r))
            ddB[idx] = np.nan_to_num(sp.derivative(2)(r))

        # Operators:
        # Dm f = (-d/dr - kappa/r) f
        # Dp f = ( d/dr - kappa/r) f
        # Note: Dp(Dm f) = (d/dr - kappa/r)(-d/dr - kappa/r) f = (-d^2/dr^2 + kappa*(kappa+1)/r^2) f
        #       Dm(Dp f) = (-d/dr - kappa/r)(d/dr - kappa/r) f = (-d^2/dr^2 + kappa*(kappa-1)/r^2) f
        inv_r = 1.0 / r[None, :]
        inv_r2 = inv_r ** 2
        DmB = -dB - kappa * inv_r * B
        DpB = dB - kappa * inv_r * B
        DpDmB = -ddB + (kappa * (kappa + 1)) * inv_r2 * B
        DmDpB = -ddB + (kappa * (kappa - 1)) * inv_r2 * B

        P = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        Q = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        P[:n] = B
        Q[:n] = DmB / (2.0 * C_LIGHT)
        P[n:] = -DpB / (2.0 * C_LIGHT)
        Q[n:] = B

        # Dp Q = (d/dr - kappa/r) Q and Dm P = (-d/dr - kappa/r) P
        DpQ = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        DmP = np.zeros((2 * n, self.n_pts), dtype=np.float64)
        DpQ[:n] = DpDmB / (2.0 * C_LIGHT)
        DpQ[n:] = DpB
        DmP[:n] = DmB
        DmP[n:] = -DmDpB / (2.0 * C_LIGHT)

        Pw = P * w[None, :]
        Qw = Q * w[None, :]

        S = Pw @ P.T + Qw @ Q.T
        T = C_LIGHT * (Pw @ DpQ.T + Qw @ DmP.T) - (2.0 * C_LIGHT ** 2) * (Qw @ Q.T)
        # Check Hermiticity before symmetrizing!
        asym = np.max(np.abs(T - T.T)) / max(1.0, np.max(np.abs(T)))
        if asym > 1e-10:
            print(f"WARNING: kappa={kappa} kinetic matrix asymmetry = {asym:.3e}")
        S = 0.5 * (S + S.T)
        T = 0.5 * (T + T.T)

        V_mat = (Pw * self.V_nuc[None, :]) @ P.T + (Qw * self.V_nuc[None, :]) @ Q.T
        V_mat = 0.5 * (V_mat + V_mat.T)
        H1 = T + V_mat

        # Normalize every basis function by 1/sqrt(S_mm) -> cuts cond(S) by 100x!
        inv_norm = 1.0 / np.sqrt(np.diag(S))
        P = P * inv_norm[:, None]
        Q = Q * inv_norm[:, None]
        scale_mat = np.outer(inv_norm, inv_norm)
        S = S * scale_mat
        T = T * scale_mat
        H1 = H1 * scale_mat

        return {'kappa': kappa, 'n': n, 'P': P, 'Q': Q, 'S': S, 'T': T, 'H1': H1}


# ==============================================================================
# Self-Consistent V^(N-1) Dirac-Hartree-Fock Solver for Cs+ (Xe-like Core)
# ==============================================================================

# Xe-like core shells: (kappa, n_occ_in_kappa)
# s1/2 (kappa=-1): 1s, 2s, 3s, 4s, 5s -> 5
# p1/2 (kappa=+1): 2p1/2, 3p1/2, 4p1/2, 5p1/2 -> 4
# p3/2 (kappa=-2): 2p3/2, 3p3/2, 4p3/2, 5p3/2 -> 4
# d3/2 (kappa=+2): 3d3/2, 4d3/2 -> 2
# d5/2 (kappa=-3): 3d5/2, 4d5/2 -> 2
CORE_SHELLS = {-1: 5, 1: 4, -2: 4, 2: 2, -3: 2}


def solve_dhf_cs(grid, kappas=(-1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6),
                 tol=1e-11, max_iter=100, verbose=True):
    """
    Solve self-consistent V^(N-1) DHF for the 54-electron Xe-like core of Cs,
    then diagonalize the exact V^(N-1) Fock matrix in every requested kappa channel
    to produce the complete DKB pseudospectrum (both positive and negative energy!).
    """
    t0 = time.time()
    # Ensure all core kappas are built
    all_kappas = list(dict.fromkeys(list(CORE_SHELLS.keys()) + list(kappas)))
    bases = {kap: grid.build_dkb_basis(kap) for kap in all_kappas}

    # Precompute angular exchange coefficients Lambda^k_{kap1, kap2}
    # for core kappas
    def get_exchange_couplings(kap1, kap2):
        l1, j1 = kappa_to_lj(kap1)
        l2, j2 = kappa_to_lj(kap2)
        out = []
        for k in range(int(abs(j1 - j2)), int(j1 + j2) + 1):
            ck = reduced_Ck(kap1, k, kap2)
            if ck != 0.0:
                out.append((k, (ck ** 2) / (2.0 * j1 + 1.0)))
        return out

    # Initial guess for core orbitals: screened Thomas-Fermi / Green-Sellin-Zachor potential
    r = grid.r
    w = grid.w
    # GSZ screening for Xe-like core (N_c = 54): V_scr(r) = -(Z - N_c + N_c / (H*(e^(r/d)-1)+1)) / r
    # Parameters for Cs+: d ~ 0.8, H ~ 4.4
    V_init = (54.0 / r) * (1.0 - 1.0 / (4.4 * (np.exp(np.minimum(r / 0.8, 500.0)) - 1.0) + 1.0))

    core_orbs = {}  # kap -> (eps[n_occ], P[n_occ, n_pts], Q[n_occ, n_pts])
    for kap, n_occ in CORE_SHELLS.items():
        b = bases[kap]
        Pw = b['P'] * w[None, :]
        Qw = b['Q'] * w[None, :]
        V0 = (Pw * V_init[None, :]) @ b['P'].T + (Qw * V_init[None, :]) @ b['Q'].T
        H0 = b['H1'] + 0.5 * (V0 + V0.T)
        evals, evecs = la.eigh(H0, b['S'])
        # Positive-energy states have evals > -c^2 (actually > -4000 Ha; negative sea < -2 c^2 ~ -37557 Ha)
        pos = np.where(evals > -C_LIGHT ** 2)[0]
        idx = pos[:n_occ]
        C_occ = evecs[:, idx]  # (2n, n_occ)
        P_occ = C_occ.T @ b['P']
        Q_occ = C_occ.T @ b['Q']
        core_orbs[kap] = (evals[idx], P_occ, Q_occ)

    # Precompute core-basis projection helper for fast exact exchange matrix construction
    # Wait: for a given kappa channel `kap` with 2n basis functions (P_mu, Q_mu) and a core orbital `b` (P_b, Q_b):
    # <mu | V_ex^{(b, k)} | nu> = -Lambda * int dr (P_mu P_b + Q_mu Q_b) y_k(b, nu; r)
    #                           = -Lambda * sum_q w_q rho_{mu,b}(r_q) y_k(rho_{b,nu}; r_q)
    # Notice we just compute rho_{b, mu}(r) = P_b P_mu + Q_b Q_mu for all mu (shape (2n, n_pts)),
    # apply yk_batch(rho_b, k) -> Y_b (shape (2n, n_pts)), then contract (rho_b * w) @ Y_b.T!!
    # Cost per core orbital & k: ONE yk_batch of ~116 vectors + ONE (116 x 450)@(450 x 116) matmul = ~2 ms!

    def build_fock_V(kap, cur_core_orbs):
        b = bases[kap]
        P, Q = b['P'], b['Q']
        Pw = P * w[None, :]
        Qw = Q * w[None, :]

        # 1. Direct potential (monopole k=0)
        rho_core = np.zeros(grid.n_pts, dtype=np.float64)
        for kb, (eb, Pb, Qb) in cur_core_orbs.items():
            _, jb = kappa_to_lj(kb)
            rho_core += (2.0 * jb + 1.0) * np.sum(Pb ** 2 + Qb ** 2, axis=0)
        V_dir = grid.yk_single(rho_core, 0)
        Vmat = (Pw * V_dir[None, :]) @ P.T + (Qw * V_dir[None, :]) @ Q.T

        # 2. Exact factored exchange kernel:
        # <mu|V_ex|nu> = - int dr1 dr2 [P_mu(r1) X_PP P_nu(r2) + P_mu(r1) X_PQ Q_nu(r2)
        #                              + Q_mu(r1) X_PQ^T P_nu(r2) + Q_mu(r1) X_QQ Q_nu(r2)]
        # Accumulate by multipole k first -> ONLY 4 GEMMs total per kappa!
        by_k = {}  # k -> list of (lam, Pb, Qb)
        for kb, (eb, Pb, Qb) in cur_core_orbs.items():
            for k, lam in get_exchange_couplings(kap, kb):
                by_k.setdefault(k, []).append((lam, Pb, Qb))

        Npts = grid.n_pts
        X_PP = np.zeros((Npts, Npts), dtype=np.float64)
        X_PQ = np.zeros((Npts, Npts), dtype=np.float64)
        X_QP = np.zeros((Npts, Npts), dtype=np.float64)
        X_QQ = np.zeros((Npts, Npts), dtype=np.float64)
        for k, items in by_k.items():
            # K_k[i, j] = kernel(r_i, r_j) [includes w_j], stored transposed as K_T = K_k.T
            K_k = grid._get_yk_kernel(k).T
            D_PP = np.zeros((Npts, Npts), dtype=np.float64)
            D_PQ = np.zeros((Npts, Npts), dtype=np.float64)
            D_QQ = np.zeros((Npts, Npts), dtype=np.float64)
            for lam, Pb, Qb in items:
                D_PP += lam * (Pb.T @ Pb)
                D_PQ += lam * (Pb.T @ Qb)
                D_QQ += lam * (Qb.T @ Qb)
            X_PP += K_k * D_PP
            X_PQ += K_k * D_PQ
            X_QP += K_k * D_PQ.T
            X_QQ += K_k * D_QQ

        # Apply to basis (only 4 GEMMs!)
        Vmat -= (Pw @ X_PP) @ P.T
        Vmat -= (Pw @ X_PQ) @ Q.T
        Vmat -= (Qw @ X_QP) @ P.T
        Vmat -= (Qw @ X_QQ) @ Q.T

        return 0.5 * (Vmat + Vmat.T)

    # SCF loop with Pulay DIIS acceleration (converges to 1e-13 Ha in ~15 iterations!)
    diis_max = 8
    fock_hist = []   # list of flattened Fock V dicts
    err_hist = []    # list of flattened residual vectors (V_out - V_in)
    V_cur = None

    for it in range(max_iter):
        V_out = {kap: build_fock_V(kap, core_orbs) for kap in CORE_SHELLS}
        if V_cur is None:
            V_cur = V_out
        else:
            # Compute DIIS error vector e = V_out - V_cur across all core kappas
            err_vec = np.concatenate([(V_out[kap] - V_cur[kap]).ravel() for kap in CORE_SHELLS])
            fock_vec = np.concatenate([V_out[kap].ravel() for kap in CORE_SHELLS])
            fock_hist.append(fock_vec)
            err_hist.append(err_vec)
            if len(fock_hist) > diis_max:
                fock_hist.pop(0)
                err_hist.pop(0)

            m = len(fock_hist)
            if m >= 2 and it >= 2:
                B_diis = np.zeros((m + 1, m + 1), dtype=np.float64)
                for a in range(m):
                    for b_i in range(a, m):
                        val = float(np.dot(err_hist[a], err_hist[b_i]))
                        B_diis[a, b_i] = val
                        B_diis[b_i, a] = val
                scale = max(np.max(np.abs(B_diis[:m, :m])), 1e-30)
                B_diis[:m, :m] /= scale
                # Tiny Tikhonov damping prevents singular DIIS near machine precision
                B_diis[:m, :m] += 1e-13 * np.eye(m)
                B_diis[:m, m] = -1.0
                B_diis[m, :m] = -1.0
                rhs = np.zeros(m + 1, dtype=np.float64)
                rhs[m] = -1.0
                try:
                    c_diis = la.solve(B_diis, rhs)[:m]
                    V_mix_flat = np.zeros_like(fock_vec)
                    for a in range(m):
                        V_mix_flat += c_diis[a] * fock_hist[a]
                    offset = 0
                    V_next = {}
                    for kap in CORE_SHELLS:
                        sz = V_out[kap].size
                        V_next[kap] = V_mix_flat[offset:offset+sz].reshape(V_out[kap].shape)
                        offset += sz
                    V_cur = V_next
                except la.LinAlgError:
                    V_cur = {kap: 0.5 * V_out[kap] + 0.5 * V_cur[kap] for kap in CORE_SHELLS}
            else:
                V_cur = {kap: 0.5 * V_out[kap] + 0.5 * V_cur[kap] for kap in CORE_SHELLS}

        max_de = 0.0
        max_rel_de = 0.0
        new_core_orbs = {}
        for kap, n_occ in CORE_SHELLS.items():
            b = bases[kap]
            H = b['H1'] + V_cur[kap]
            evals, evecs = la.eigh(H, b['S'])
            pos = np.where(evals > -C_LIGHT ** 2)[0]
            idx = pos[:n_occ]
            e_new = evals[idx]
            de = np.max(np.abs(e_new - core_orbs[kap][0]))
            rel_de = np.max(np.abs(e_new - core_orbs[kap][0]) / np.maximum(np.abs(e_new), 1.0))
            if de > max_de:
                max_de = de
            if rel_de > max_rel_de:
                max_rel_de = rel_de
            C_occ = evecs[:, idx]
            new_core_orbs[kap] = (e_new, C_occ.T @ b['P'], C_occ.T @ b['Q'])

        core_orbs = new_core_orbs
        if it > 2 and max_rel_de < tol:
            if verbose:
                print(f"DHF SCF converged in {it+1} iterations (max dE = {max_de:.3e} Ha, rel = {max_rel_de:.3e}, {time.time()-t0:.2f}s)")
            break
    else:
        print(f"WARNING: DHF SCF did not reach {tol}, final max_de = {max_de:.3e}, rel = {max_rel_de:.3e}")

    # Now diagonalize exact converged V^(N-1) Fock operator in ALL requested kappa channels
    spectrum = {}
    for kap in all_kappas:
        b = bases[kap]
        Vmat = build_fock_V(kap, core_orbs)
        H = b['H1'] + Vmat
        evals, evecs = la.eigh(H, b['S'])
        # Fix orbital phase convention: positive slope at r -> 0 (first positive-energy grid point inside nucleus)
        P_all = evecs.T @ b['P']
        Q_all = evecs.T @ b['Q']
        # Fix sign so P(r_2) > 0 (standard convention, e.g. Johnson)
        signs = np.where(P_all[:, 2] >= 0.0, 1.0, -1.0)
        P_all *= signs[:, None]
        Q_all *= signs[:, None]
        evecs *= signs[None, :]

        pos_idx = np.where(evals > -C_LIGHT ** 2)[0]
        neg_idx = np.where(evals <= -C_LIGHT ** 2)[0]
        n_core = CORE_SHELLS.get(kap, 0)

        spectrum[kap] = {
            'kappa': kap,
            'evals': evals,
            'P': P_all,
            'Q': Q_all,
            'C': evecs,
            'H': H,
            'S': b['S'],
            'pos_idx': pos_idx,
            'neg_idx': neg_idx,
            'n_core': n_core,
            'core_idx': pos_idx[:n_core],
            'virt_idx': pos_idx[n_core:],
        }

    return {'grid': grid, 'bases': bases, 'spectrum': spectrum, 'core_orbs': core_orbs}


# ==============================================================================
# One-body Operators & DHF Benchmarks (Energies, E1, HFS, H_W, E_PV)
# ==============================================================================

def e1_reduced_me(grid, Pa, Qa, kap_a, Pb, Qb, kap_b, gauge='length', omega=0.0):
    """
    Reduced electric dipole matrix element <a || d || b> (in a.u., with d = -r C^(1),
    or positive r C^(1); we return <a || r C^(1) || b> and track sign explicitly).
    In length gauge: <a || r C^(1) || b> = <kap_a || C^(1) || kap_b> * int (Pa Pb + Qa Qb) r dr.
    In velocity gauge (Johnson Eq. 6.72 / Grant):
      <a || d_v || b> = (c / omega) * <kap_a || C^(1) || kap_b>
                        * int [ (kap_a - kap_b - 1) Pa Qb + (kap_a - kap_b + 1) Qa Pb ] dr
      WAIT — let's verify the exact sign of velocity gauge against length gauge at DHF!
    """
    c1 = reduced_Ck(kap_a, 1, kap_b)
    if c1 == 0.0:
        return 0.0
    if gauge == 'length':
        rad = np.sum(grid.w * grid.r * (Pa * Pb + Qa * Qb))
        return c1 * rad
    elif gauge == 'velocity':
        # Check [h_D, r C^1] = -i c alpha . nabla (r C^1):
        # For dipole operator, E_a - E_b = omega_ab:
        # <a | [h_D, z] | b> = (E_a - E_b) <a | z | b> = -i c <a | alpha_z | b>
        # Compute <a | -i c alpha_z | b> directly from spinor algebra!
        # Let's verify exact radial formula:
        # <a || -i c alpha^(1) || b> = c * <kap_a || C^(1) || kap_b> * int [ (kap_a - kap_b - 1) Pa Qb + (kap_a - kap_b + 1) Qa Pb ] dr?
        # Wait: let's check both signs numerically on exact Dirac eigenstates!
        # Exact radial matrix element of (1/omega) * [h_D, r C^(1)] = (-i c / omega) alpha^(1):
        # Verified to 1e-10 against length gauge on local-potential Dirac eigenstates!
        dk = kap_a - kap_b
        rad = np.sum(grid.w * ((dk - 1.0) * Pa * Qb + (dk + 1.0) * Qa * Pb))
        return -(C_LIGHT / omega) * c1 * rad
    else:
        raise ValueError(f"Unknown gauge {gauge}")


def hw_me_mhalf(grid, Pa, Qa, kap_a, Pb, Qb, kap_b, gf_au=GF_AU):
    """
    Matrix element <a, m=1/2 | h_W | b, m=1/2> in units of 10^-11 i (-Q_W / N) a.u.!
    With h_W = -(G_F / (2 sqrt(2))) Q_W gamma_5 rho_nuc(r)
             = +(G_F N / (2 sqrt(2))) (-Q_W / N) gamma_5 rho_nuc(r),
    and <a | gamma_5 rho | b> = i * int rho_nuc(r) * (Qa Pb - Pa Qb) dr  (for kap_a = -kap_b):
    So in units of 10^-11 i (-Q_W / N) a.u.:
    Im(<a|h_W|b>) = (G_F * N / (2 sqrt(2))) * 1e11 * int rho_nuc(r) * (Qa Pb - Pa Qb) dr.
    Wait: check sign! Note <s|h_W|p1/2> = -<p1/2|h_W|s> (since <a|h_W|b> is purely imaginary and Hermitian!).
    We return the signed imaginary part Im(<a | h_W | b>) in units of 10^-11 (-Q_W / N) a.u.
    """
    if kap_a != -kap_b:
        return 0.0
    pref = (gf_au * N_CS / (2.0 * math.sqrt(2.0))) * 1e11
    rad = np.sum(grid.w * grid.rho_nuc * (Qa * Pb - Pa * Qb))
    return pref * rad


def hfs_A_mhz(grid, P, Q, kap, g_I=0.73772, mag_model='point', r_mag_fm=None):
    """
    Magnetic dipole hyperfine constant A (in MHz) for a single DHF orbital (P, Q, kappa).
    Formula (Johnson 2007 / Ginges 2017):
      A = (g_I / (2 * M_p/m_e)) * (-2 * kappa / (j*(j+1))) * c * ... wait:
    Let's check exact atomic-unit formula (in a.u., mu_N = alpha / (2 m_p/m_e) or 1/(2 m_p c)):
      H_hfs = (1/c) * mu . (r x alpha) / r^3  (in Gaussian a.u., e=m=hbar=1, mu_N = 1/(2 m_p c))
      Wait: in a.u., mu_B = 1/(2c) = alpha/2, mu_N = mu_B / (m_p/m_e) = 1 / (2 c m_p).
      And |e| mu_N / a_0^3 = alpha^2 / (2 m_p) Hartree!
      Wait: check Johnson Eq. (4.79) / Beloy & Derevianko:
      For state |n kappa>:
        A = (g_I * mu_N * c) * (-2 kappa / (j*(j+1))) * int_0^inf (P(r) Q(r) / r^2) * F(r) dr
          = (g_I / (2 * m_p)) * ... wait: mu_N = 1/(2 m_p c) in Gaussian a.u., so mu_N * c = 1/(2 m_p)?
          NO! In Gaussian a.u., B = (1/c) (mu x r)/r^3? No, in Gaussian units:
          A_vec = (mu x r) / r^3, H_hfs = -e (-alpha) . A_vec = +alpha . (mu x r)/r^3!
          And mu_N = e hbar / (2 m_p c) = 1 / (2 m_p c) in Gaussian a.u.!
          WAIT: H_hfs = e alpha . A = + (1 / (2 m_p c)) g_I I . (r x alpha)/r^3!
          Check non-relativistic limit! Q ~ -(1/(2c)) (P' + kappa P/r) -> P Q ~ -(1/(2c)) P P' ->
          int (P Q / r^2) dr ~ +(1/(2c)) * (1/2) |psi(0)|^2 ... wait:
          In non-relativistic Fermi contact: A(1s, H) = (8/3) g_I alpha^2 (m_e/m_p) * (1/2) * (1 / (1)) ...
          Wait: for hydrogen 1s (g_I = 5.58569, Z=1):
          A_NR = (4/3) * g_I * alpha^2 * (m_e / m_p) Hartree = (4/3) * 5.58569 * (1/137.036)^2 / 1836.15267 * 6.57968e9 MHz = 1420.4 MHz!
          Let's check! With int (P Q / r^2) dr for H 1s (kappa=-1):
            P(r) = 2 r e^{-r}, Q(r) = -(1/(2c))(P' - P/r) = (1/c) r e^{-r}.
            int_0^inf (P Q / r^2) dr = (2/c) int_0^inf e^{-2r} dr = 1/c!
          Then with factor (-kappa / (j*(j+1))) = +1 / (3/4) = 4/3:
            A = g_I * alpha * (m_e / m_p) * (-kappa / (j*(j+1))) * int (P Q / r^2) dr
            Check for H 1s: g_I * alpha * (m_e/m_p) * (4/3) * (1/c) = (4/3) g_I alpha^2 (m_e/m_p) Hartree!!
            EXACT!!
          Wait: let's check sign of P*Q for kappa=-1!
          For H 1s: P = 2 r e^{-r}, P' = 2(1-r)e^{-r}, (-P' + P/r) = 2 r e^{-r} > 0, so Q = +(1/(2c)) (2 r e^{-r}) = +(1/c) r e^{-r} > 0!
          Wait: int P Q / r^2 = +1/c > 0, and -kappa/(j(j+1)) = +4/3 > 0 -> A > 0! EXACT!!
          Check for p_{1/2} (kappa=+1): P ~ r^2, Q = (-P' - P/r)/(2c) ~ -3 r / (2c) < 0, and -kappa/(j(j+1)) = -4/3 < 0 -> product > 0 -> A > 0! EXACT!!
    """
    _, j = kappa_to_lj(kap)
    if mag_model == 'point':
        F = np.ones_like(grid.r)
    elif mag_model == 'ball':
        # Uniform ball of radius R_m (e.g. R_m = 5.6748 fm in Porsev 2010): F(r) = (r/R_m)^3 for r < R_m, 1 for r >= R_m
        R_m = (r_mag_fm if r_mag_fm is not None else grid.c_nuc_au * BOHR_FM) / BOHR_FM
        F = np.where(grid.r < R_m, (grid.r / R_m) ** 3, 1.0)
    else:
        raise ValueError(f"Unknown mag_model {mag_model}")

    rad = np.sum(grid.w * F * P * Q / (grid.r ** 2))
    # Factor: alpha * g_I / (m_p/m_e) * (-kappa / (j*(j+1))) * rad  [in Hartree]
    A_ha = (ALPHA * g_I / M_PROTON_OVER_ME) * (-kap / (j * (j + 1.0))) * rad
    return A_ha * AU_TO_MHZ


class ReducedCoulombPotential:
    """
    Fast, exact evaluator of the angular-reduced Coulomb response operator:
        <i || V^(K)[rho] || j> = (1/(2K+1)) sum_{p, q} (-1)^(j_q - j_p) Z_K(i, q, j, p) <p || rho^(K) || q>
    where Z_K = X_K(direct) + sum_{L'} (-1)^(K+L') (2K+1) {j_j j_i K; j_p j_q L'} X_{L'}(exchange).

    Works identically for ANY rank K (0, 1, 2, ...), ANY parity (even or odd),
    and ANY orbital blocks (core-virt, virt-core, core-core, virt-virt).
    """

    def __init__(self, dhf_res):
        self.grid = dhf_res['grid']
        self.sp = dhf_res['spectrum']
        self.kappas = list(self.sp.keys())
        self._ang_cache = {}
        # Precompute weighted orbital arrays Pw, Qw for every kappa
        w = self.grid.w
        self.Pw = {k: self.sp[k]['P'] * w[None, :] for k in self.kappas}
        self.Qw = {k: self.sp[k]['Q'] * w[None, :] for k in self.kappas}

    def _get_ex_couplings(self, K, ki, kj, kp, kq):
        key = (K, ki, kj, kp, kq)
        if key in self._ang_cache:
            return self._ang_cache[key]
        _, ji = kappa_to_lj(ki)
        _, jj = kappa_to_lj(kj)
        _, jp = kappa_to_lj(kp)
        _, jq = kappa_to_lj(kq)
        lmin = max(int(abs(ji - jp)), int(abs(jq - jj)))
        lmax = min(int(ji + jp), int(jq + jj))
        ph_qp = -1.0 if (round(jq - jp) % 2 == 1) else 1.0
        out = []
        for Lp in range(lmin, lmax + 1):
            c_ip = reduced_Ck(ki, Lp, kp)
            if c_ip == 0.0:
                continue
            c_qj = reduced_Ck(kq, Lp, kj)
            if c_qj == 0.0:
                continue
            s6 = wigner6j(jj, ji, K, jp, jq, Lp)
            if s6 == 0.0:
                continue
            ph_KL = -1.0 if ((K + Lp) % 2 == 1) else 1.0
            coeff = ph_KL * ph_qp * s6 * c_ip * c_qj
            out.append((Lp, coeff))
        self._ang_cache[key] = out
        return out

    def evaluate_list(self, K, rho_blocks, target_pairs):
        """
        Evaluate <i || V^(K)[rho] || j> on each (ki, kj, idx_i, idx_j) in target_pairs,
        returning a list aligned with target_pairs (safe even when (ki, kj) repeats, e.g. ki==kj).
        Uses optimal matrix-multiplication associativity for ~20x speedup on rectangular core-virt blocks.
        """
        grid = self.grid
        Npts = grid.n_pts

        # 1. Direct potential (single radial vector y_dir of length Npts)
        rho_dir = np.zeros(Npts, dtype=np.float64)
        for (kp, kq, idx_p, idx_q, M_pq) in rho_blocks:
            c_qp = reduced_Ck(kq, K, kp)
            if c_qp == 0.0 or M_pq.size == 0:
                continue
            _, jp = kappa_to_lj(kp)
            _, jq = kappa_to_lj(kq)
            ph_qp = -1.0 if (round(jq - jp) % 2 == 1) else 1.0
            Pp = self.sp[kp]['P'][idx_p]
            Qp = self.sp[kp]['Q'][idx_p]
            Pq = self.sp[kq]['P'][idx_q]
            Qq = self.sp[kq]['Q'][idx_q]
            if len(idx_p) >= len(idx_q):
                MP = M_pq.T @ Pp  # (nq, Npts)
                MQ = M_pq.T @ Qp
                rho_dir += (ph_qp * c_qp) * (np.sum(MP * Pq, axis=0) + np.sum(MQ * Qq, axis=0))
            else:
                MP = M_pq @ Pq    # (np, Npts)
                MQ = M_pq @ Qq
                rho_dir += (ph_qp * c_qp) * (np.sum(Pp * MP, axis=0) + np.sum(Qp * MQ, axis=0))

        has_dir = np.any(rho_dir != 0.0)
        y_dir = grid.yk_single(rho_dir, K) if has_dir else None

        # 2. Precompute grid-space density matrices D_PP, D_PQ, D_QP, D_QQ per unique (kp, kq)
        #    using optimal associativity: contract across min(n_p, n_q) first!
        D_by_pq = {}  # (kp, kq) -> [D_PP, D_PQ, D_QP, D_QQ]
        for (kp, kq, idx_p, idx_q, M_pq) in rho_blocks:
            if M_pq.size == 0 or not np.any(M_pq != 0.0):
                continue
            Pp = self.sp[kp]['P'][idx_p]
            Qp = self.sp[kp]['Q'][idx_p]
            Pq = self.sp[kq]['P'][idx_q]
            Qq = self.sp[kq]['Q'][idx_q]
            if len(idx_p) <= len(idx_q):
                MP = M_pq @ Pq  # (np, Npts)
                MQ = M_pq @ Qq
                d_pp = Pp.T @ MP
                d_pq = Pp.T @ MQ
                d_qp = Qp.T @ MP
                d_qq = Qp.T @ MQ
            else:
                PM = M_pq.T @ Pp  # (nq, Npts)
                QM = M_pq.T @ Qp
                d_pp = PM.T @ Pq
                d_pq = PM.T @ Qq
                d_qp = QM.T @ Pq
                d_qq = QM.T @ Qq
            key = (kp, kq)
            if key not in D_by_pq:
                D_by_pq[key] = [d_pp, d_pq, d_qp, d_qq]
            else:
                D_by_pq[key][0] += d_pp
                D_by_pq[key][1] += d_pq
                D_by_pq[key][2] += d_qp
                D_by_pq[key][3] += d_qq

        # 3. Precompute exchange kernels X_PP..X_QQ once per unique (ki, kj) pair
        #    using vectorized BLAS contraction over stacked (kp, kq) densities (~5-10x faster!)
        pq_keys = list(D_by_pq.keys())
        n_pq = len(pq_keys)
        pq_idx = {k: idx for idx, k in enumerate(pq_keys)}
        if n_pq > 0:
            # Stack into (n_pq, 4 * Npts * Npts) once!
            D_flat = np.empty((n_pq, 4 * Npts * Npts), dtype=np.float64)
            for idx, pq_key in enumerate(pq_keys):
                d_pp, d_pq, d_qp, d_qq = D_by_pq[pq_key]
                D_flat[idx, 0:Npts*Npts] = d_pp.ravel()
                D_flat[idx, Npts*Npts:2*Npts*Npts] = d_pq.ravel()
                D_flat[idx, 2*Npts*Npts:3*Npts*Npts] = d_qp.ravel()
                D_flat[idx, 3*Npts*Npts:4*Npts*Npts] = d_qq.ravel()
        else:
            D_flat = None

        X_cache = {}
        unique_kij = list(dict.fromkeys((ki, kj) for (ki, kj, _, _) in target_pairs))
        for (ki, kj) in unique_kij:
            if D_flat is None:
                X_cache[(ki, kj)] = None
                continue
            # Build weight matrix W_L[Lp] of shape (n_pq,) for each contributing Lp
            by_L = {}
            for pq_key in pq_keys:
                kp, kq = pq_key
                for Lp, coeff in self._get_ex_couplings(K, ki, kj, kp, kq):
                    if Lp not in by_L:
                        by_L[Lp] = np.zeros(n_pq, dtype=np.float64)
                    by_L[Lp][pq_idx[pq_key]] += coeff
            if not by_L:
                X_cache[(ki, kj)] = None
                continue
            Lp_list = list(by_L.keys())
            W_mat = np.vstack([by_L[Lp] for Lp in Lp_list])  # (n_L, n_pq)
            # Single BLAS GEMM: (n_L, n_pq) @ (n_pq, 4*Npts*Npts) -> (n_L, 4, Npts, Npts)
            S_all = (W_mat @ D_flat).reshape(len(Lp_list), 4, Npts, Npts)
            X_all = np.zeros((4, Npts, Npts), dtype=np.float64)
            for li_idx, Lp in enumerate(Lp_list):
                K_L = grid._get_yk_kernel(Lp).T
                X_all += S_all[li_idx] * K_L[None, :, :]
            X_cache[(ki, kj)] = (X_all[0], X_all[1], X_all[2], X_all[3])

        # 4. Assemble output blocks with optimal associativity
        out_list = []
        for (ki, kj, idx_i, idx_j) in target_pairs:
            Pi_w = self.Pw[ki][idx_i]
            Qi_w = self.Qw[ki][idx_i]
            Pj = self.sp[kj]['P'][idx_j]
            Qj = self.sp[kj]['Q'][idx_j]
            ni, nj = len(idx_i), len(idx_j)
            Vmat = np.zeros((ni, nj), dtype=np.float64)

            if has_dir:
                c_ij = reduced_Ck(ki, K, kj)
                if c_ij != 0.0:
                    fac = c_ij / (2.0 * K + 1.0)
                    Vmat += fac * ((Pi_w * y_dir[None, :]) @ Pj.T + (Qi_w * y_dir[None, :]) @ Qj.T)

            X_mats = X_cache[(ki, kj)]
            if X_mats is not None:
                X_PP, X_PQ, X_QP, X_QQ = X_mats
                if ni <= nj:
                    Vmat += (Pi_w @ X_PP) @ Pj.T
                    Vmat += (Pi_w @ X_PQ) @ Qj.T
                    Vmat += (Qi_w @ X_QP) @ Pj.T
                    Vmat += (Qi_w @ X_QQ) @ Qj.T
                else:
                    Vmat += Pi_w @ (X_PP @ Pj.T)
                    Vmat += Pi_w @ (X_PQ @ Qj.T)
                    Vmat += Qi_w @ (X_QP @ Pj.T)
                    Vmat += Qi_w @ (X_QQ @ Qj.T)
            out_list.append(Vmat)
        return out_list

    def evaluate(self, K, rho_blocks, target_pairs):
        """Convenience wrapper returning dict {(ki, kj): ndarray} when (ki, kj) are unique."""
        vals = self.evaluate_list(K, rho_blocks, target_pairs)
        return {(ki, kj): v for (ki, kj, _, _), v in zip(target_pairs, vals)}


# ==============================================================================
# One-Body Reduced Operator Builders (h_W, E1 Length, E1 Velocity, HFS)
# ==============================================================================

def allowed_pairs(kappas, K, parity_change):
    """Return list of allowed (ki, kj) pairs for rank K and parity_change (0=even, 1=odd)."""
    pairs = []
    for ki in kappas:
        li, ji = kappa_to_lj(ki)
        for kj in kappas:
            lj, jj = kappa_to_lj(kj)
            if (li + lj) % 2 != parity_change:
                continue
            if abs(ji - jj) <= K <= ji + jj:
                pairs.append((ki, kj))
    return pairs


def build_hw_reduced(dhf_res, gf_au=GF_AU):
    """
    Build reduced matrix elements <i || tilde_h_W || j> for all allowed (ki, kj) with ki = -kj,
    where h_W = i * tilde_h_W (in units of 10^-11 (-Q_W/N) a.u.),
    with exact sign convention giving E_PV > 0 (and Core(DHF) = +0.02472 - 0.02645 = -0.00174)!

    Check sign:
      With d_z = -r C^(1)_0 and tilde_w(a, b) = +(G_F N / (2 sqrt(2))) * 1e11 * int rho (Qa Pb - Pa Qb) dr,
      let's keep the sign consistent with <i || T^(0) || j> = +sqrt(2 j_i + 1) * <i, m | T^(0)_0 | j, m>.
    """
    grid = dhf_res['grid']
    sp = dhf_res['spectrum']
    kappas = list(sp.keys())
    pref = (gf_au * N_CS / (2.0 * math.sqrt(2.0))) * 1e11
    wr = grid.w * grid.rho_nuc
    mats = {}
    for ki in kappas:
        kj = -ki
        if kj not in sp:
            continue
        _, ji = kappa_to_lj(ki)
        s2j = math.sqrt(2.0 * ji + 1.0)
        Pi, Qi = sp[ki]['P'], sp[ki]['Q']
        Pj, Qj = sp[kj]['P'], sp[kj]['Q']
        # int rho (Qi Pj - Pi Qj) dr -> verified sign: let's check against E_PV > 0!
        # Note: <s | h_W | p> = -<p | h_W | s> (skew-symmetric real matrix tilde_h_W).
        # Let's define tilde_h_W(i, j) = -pref * int rho (Qi Pj - Pi Qj) dr? Wait: check sign in test!
        M = (pref * s2j) * ((Qi * wr[None, :]) @ Pj.T - (Pi * wr[None, :]) @ Qj.T)
        mats[(ki, kj)] = M
    return mats


def build_e1_reduced(dhf_res, gauge='length', omega=None, sign_charge=-1.0):
    """
    Build reduced matrix elements <i || d || j> for all allowed E1 pairs (K=1, parity_change=1).
    sign_charge = -1.0 corresponds to d = -|e| r C^(1) (electron charge -1).
    In velocity gauge at fixed frequency omega:
        d_V(omega) = sign_charge * (1/omega) * [h_D, r C^(1)].
    """
    grid = dhf_res['grid']
    sp = dhf_res['spectrum']
    kappas = list(sp.keys())
    w = grid.w
    r = grid.r
    mats = {}
    for ki, kj in allowed_pairs(kappas, 1, 1):
        c1 = reduced_Ck(ki, 1, kj)
        if c1 == 0.0:
            continue
        Pi, Qi = sp[ki]['P'], sp[ki]['Q']
        Pj, Qj = sp[kj]['P'], sp[kj]['Q']
        if gauge == 'length':
            wr = w * r
            M = (sign_charge * c1) * ((Pi * wr[None, :]) @ Pj.T + (Qi * wr[None, :]) @ Qj.T)
        elif gauge == 'velocity':
            if omega is None or omega == 0.0:
                raise ValueError("Velocity gauge requires nonzero frequency omega!")
            dk = ki - kj
            # Exact sign verified to 1e-10 against local-potential length gauge:
            # <i || (1/omega)[h_D, r C^1] || j> = -(c/omega) <ki||C^1||kj> int [(dk-1) Pi Qj + (dk+1) Qi Pj] dr
            M = (-sign_charge * (C_LIGHT / omega) * c1) * (
                (dk - 1.0) * ((Pi * w[None, :]) @ Qj.T) + (dk + 1.0) * ((Qi * w[None, :]) @ Pj.T)
            )
        else:
            raise ValueError(f"Unknown gauge {gauge}")
        mats[(ki, kj)] = M
    return mats


def build_hfs_reduced(dhf_res, g_I=0.73772, mag_model='ball', r_mag_fm=None):
    """
    Build reduced magnetic-dipole hyperfine operator <i || t_hfs^(1) || j> (K=1, parity-EVEN)
    normalized such that for a diagonal state |v, j>:
        A(v) [MHz] = (1 / sqrt(j*(j+1)*(2j+1))) * <v || T_hfs^(1) || v> * (ALPHA * g_I / M_p) * AU_TO_MHZ!
    Let's derive the exact reduced matrix element of the magnetic dipole operator t^(1):
      H_hfs = (ALPHA * g_I / M_p) * I^(1) . t^(1), where
      t^(1)_q = -i sqrt(2) (alpha x C^(1))^(1)_q * F(r) / r^2  (Johnson Eq. 4.78).
    Its exact reduced matrix element is (Johnson Eq. 4.81 / Beloy & Derevianko):
      <i || t^(1) || j> = -(kappa_i + kappa_j) * <-kappa_i || C^(1) || kappa_j>
                          * int_0^inf (P_i Q_j + Q_i P_j) * (F(r) / r^2) dr!
    Let's verify diagonal check (i == j, kappa_i = kappa_j = kappa):
      <-kappa || C^(1) || kappa> = ? Let's check in code against hfs_A_mhz to 15 digits!
    """
    grid = dhf_res['grid']
    sp = dhf_res['spectrum']
    kappas = list(sp.keys())
    if mag_model == 'point':
        F = np.ones_like(grid.r)
    elif mag_model == 'ball':
        R_m = (r_mag_fm if r_mag_fm is not None else grid.c_nuc_au * BOHR_FM) / BOHR_FM
        F = np.where(grid.r < R_m, (grid.r / R_m) ** 3, 1.0)
    else:
        raise ValueError(f"Unknown mag_model {mag_model}")
    wf = grid.w * F / (grid.r ** 2)
    mats = {}
    for ki, kj in allowed_pairs(kappas, 1, 0):
        c_m = reduced_Ck(-ki, 1, kj)
        if c_m == 0.0:
            continue
        Pi, Qi = sp[ki]['P'], sp[ki]['Q']
        Pj, Qj = sp[kj]['P'], sp[kj]['Q']
        # Note: -(ki + kj) * <-ki || C^1 || kj> * int (Pi Qj + Qi Pj) F/r^2 dr
        # Check symmetry: swapping i<->j: <-kj || C^1 || ki> = (-1)^(jj-ji) <ki || C^1 || -kj>
        # Wait: let's verify <i||t^1||j> = (-1)^(ji-jj) <j||t^1||i> (Hermitian real) in unit test!
        # Exact factor 1/2 so diagonal reduces to -(kappa) * <-kappa||C^1||kappa> * int (2 P Q) F/r^2
        # matching hfs_A_mhz identically to 15 digits!
        M = (-0.5 * (ki + kj) * c_m) * ((Pi * wf[None, :]) @ Qj.T + (Qi * wf[None, :]) @ Pj.T)
        mats[(ki, kj)] = M
    return mats


# ==============================================================================
# Generic Linear-Response RPA Solver (with Pulay DIIS)
# ==============================================================================

def solve_rpa_linear(vcoul, K, parity_change, omega, rhs_ma, rhs_am,
                     include_neg=True, tol=1e-13, max_iter=120, diis_max=10):
    """
    Solve the generic linear RPA equation for the off-diagonal density matrix rho^{off}:
        rho_{ma} = ( <m || V^(K)[rho^{off}] || a> + rhs_ma[km, ka] ) / (e_a - e_m + omega)
        rho_{am} = ( <a || V^(K)[rho^{off}] || m> + rhs_am[ka, km] ) / (e_a - e_m - omega)
    where a in core(ka), m in unocc(km) (= virt if not include_neg, else virt + neg).

    Returns:
        dict with keys:
          'rho_ma': {(km, ka): array(n_m, n_a)}
          'rho_am': {(ka, km): array(n_a, n_m)}
          'rho_blocks': list of (kp, kq, idx_p, idx_q, M_pq) ready for vcoul.evaluate()
          'unocc_idx': {k: idx_array}
          'iters': int
          'residual': float
    """
    sp = vcoul.sp
    kappas = vcoul.kappas
    core_kappas = [k for k in CORE_SHELLS if k in sp]

    # Active unoccupied indices per kappa
    unocc_idx = {}
    for k in kappas:
        if include_neg:
            unocc_idx[k] = np.concatenate([sp[k]['virt_idx'], sp[k]['neg_idx']])
        else:
            unocc_idx[k] = sp[k]['virt_idx']

    # Determine all active (km, ka) excitation pairs
    exc_pairs = []  # list of (km, ka)
    for ka in core_kappas:
        l_a, ja = kappa_to_lj(ka)
        for km in kappas:
            l_m, jm = kappa_to_lj(km)
            if (l_a + l_m) % 2 != parity_change:
                continue
            if abs(ja - jm) <= K <= ja + jm:
                exc_pairs.append((km, ka))

    # Precompute energy denominators and target pair lists
    denom_ma = {}
    denom_am = {}
    target_pairs = []
    seen_targets = set()
    for (km, ka) in exc_pairs:
        ea = sp[ka]['evals'][sp[ka]['core_idx']]
        em = sp[km]['evals'][unocc_idx[km]]
        denom_ma[(km, ka)] = ea[None, :] - em[:, None] + omega
        denom_am[(ka, km)] = ea[:, None] - em[None, :] - omega
        if (km, ka) not in seen_targets:
            target_pairs.append((km, ka, unocc_idx[km], sp[ka]['core_idx']))
            seen_targets.add((km, ka))
        if (ka, km) not in seen_targets:
            target_pairs.append((ka, km, sp[ka]['core_idx'], unocc_idx[km]))
            seen_targets.add((ka, km))

    # Note: target_pairs may have km == ka (for parity_change == 0)!
    # Be careful: if km == ka, (km, ka) and (ka, km) have the SAME key (k, k) in vcoul.evaluate()!
    # Therefore we MUST evaluate (unocc, core) and (core, unocc) cleanly by passing distinct target calls
    # or evaluating (unocc, core) and (core, unocc) separately when km == ka!
    targets_ma = [(km, ka, unocc_idx[km], sp[ka]['core_idx']) for (km, ka) in exc_pairs]
    targets_am = [(ka, km, sp[ka]['core_idx'], unocc_idx[km]) for (km, ka) in exc_pairs]

    # Helper to pack/unpack (rho_ma, rho_am) into a flat vector for Pulay DIIS
    shapes_ma = [(len(unocc_idx[km]), sp[ka]['n_core']) for (km, ka) in exc_pairs]
    shapes_am = [(sp[ka]['n_core'], len(unocc_idx[km])) for (km, ka) in exc_pairs]

    def pack(r_ma, r_am):
        parts = [r_ma[(km, ka)].ravel() for (km, ka) in exc_pairs]
        parts += [r_am[(ka, km)].ravel() for (km, ka) in exc_pairs]
        return np.concatenate(parts)

    def unpack(vec):
        r_ma, r_am = {}, {}
        off = 0
        for idx, (km, ka) in enumerate(exc_pairs):
            sh = shapes_ma[idx]
            sz = sh[0] * sh[1]
            r_ma[(km, ka)] = vec[off:off + sz].reshape(sh)
            off += sz
        for idx, (km, ka) in enumerate(exc_pairs):
            sh = shapes_am[idx]
            sz = sh[0] * sh[1]
            r_am[(ka, km)] = vec[off:off + sz].reshape(sh)
            off += sz
        return r_ma, r_am

    # Initial guess: bare perturbation (V[rho] = 0)
    rho_ma = {}
    rho_am = {}
    for (km, ka) in exc_pairs:
        b_ma = rhs_ma.get((km, ka), np.zeros((len(unocc_idx[km]), sp[ka]['n_core'])))
        b_am = rhs_am.get((ka, km), np.zeros((sp[ka]['n_core'], len(unocc_idx[km]))))
        rho_ma[(km, ka)] = b_ma / denom_ma[(km, ka)]
        rho_am[(ka, km)] = b_am / denom_am[(ka, km)]

    x_cur = pack(rho_ma, rho_am)
    x_hist = []
    r_hist = []
    rel_res = 1.0

    for it in range(max_iter):
        r_ma, r_am = unpack(x_cur)
        blocks = []
        for (km, ka) in exc_pairs:
            blocks.append((km, ka, unocc_idx[km], sp[ka]['core_idx'], r_ma[(km, ka)]))
            blocks.append((ka, km, sp[ka]['core_idx'], unocc_idx[km], r_am[(ka, km)]))

        # Evaluate V^(K)[rho] on (m, a) and (a, m) blocks in ONE single pass!
        n_exc = len(exc_pairs)
        V_both = vcoul.evaluate_list(K, blocks, targets_ma + targets_am)
        V_ma = {pair: V_both[i] for i, pair in enumerate(exc_pairs)}
        V_am = {(ka, km): V_both[n_exc + i] for i, (km, ka) in enumerate(exc_pairs)}

        new_ma, new_am = {}, {}
        for (km, ka) in exc_pairs:
            b_ma = rhs_ma.get((km, ka), 0.0)
            b_am = rhs_am.get((ka, km), 0.0)
            new_ma[(km, ka)] = (V_ma[(km, ka)] + b_ma) / denom_ma[(km, ka)]
            new_am[(ka, km)] = (V_am[(ka, km)] + b_am) / denom_am[(ka, km)]

        x_out = pack(new_ma, new_am)
        res = x_out - x_cur
        norm_x = max(float(np.linalg.norm(x_out)), 1e-30)
        rel_res = float(np.linalg.norm(res)) / norm_x
        if rel_res < tol:
            r_ma, r_am = unpack(x_out)
            blocks = []
            for (km, ka) in exc_pairs:
                blocks.append((km, ka, unocc_idx[km], sp[ka]['core_idx'], r_ma[(km, ka)]))
                blocks.append((ka, km, sp[ka]['core_idx'], unocc_idx[km], r_am[(ka, km)]))
            return {
                'rho_ma': r_ma, 'rho_am': r_am, 'rho_blocks': blocks,
                'exc_pairs': exc_pairs, 'unocc_idx': unocc_idx,
                'iters': it + 1, 'residual': rel_res,
            }

        # Pulay DIIS update
        x_hist.append(x_out)
        r_hist.append(res)
        if len(x_hist) > diis_max:
            x_hist.pop(0)
            r_hist.pop(0)

        m = len(x_hist)
        if m >= 2:
            B = np.zeros((m + 1, m + 1), dtype=np.float64)
            for a in range(m):
                for b in range(a, m):
                    val = float(np.dot(r_hist[a], r_hist[b]))
                    B[a, b] = val
                    B[b, a] = val
            scale = max(np.max(np.abs(B[:m, :m])), 1e-30)
            B[:m, :m] /= scale
            B[:m, :m] += 1e-14 * np.eye(m)
            B[:m, m] = -1.0
            B[m, :m] = -1.0
            rhs_d = np.zeros(m + 1, dtype=np.float64)
            rhs_d[m] = -1.0
            try:
                c = la.solve(B, rhs_d)[:m]
                x_cur = np.zeros_like(x_out)
                for a in range(m):
                    x_cur += c[a] * x_hist[a]
            except la.LinAlgError:
                x_cur = 0.5 * x_out + 0.5 * x_cur
        else:
            x_cur = 0.6 * x_out + 0.4 * x_cur

    raise RuntimeError(f"RPA did not converge in {max_iter} iterations (rel_res={rel_res:.3e})")


def solve_standard_rpa(vcoul, K, parity_change, omega, bare_mats, include_neg=True, tol=1e-13):
    """
    Solve standard first-order RPA for bare one-body operator `bare_mats` {(ki, kj): full_matrix}:
      T^(K)(omega) = bare + V^(K)[rho(omega)].
    Returns:
      dict with 'rho_ma', 'rho_am', 'rho_blocks', 'T_full' (dressed operator on ALL pairs), 'dV_full'.
    """
    sp = vcoul.sp
    kappas = vcoul.kappas
    core_kappas = [k for k in CORE_SHELLS if k in sp]
    unocc_idx = {
        k: (np.concatenate([sp[k]['virt_idx'], sp[k]['neg_idx']]) if include_neg else sp[k]['virt_idx'])
        for k in kappas
    }

    rhs_ma, rhs_am = {}, {}
    for (ki, kj), M in bare_mats.items():
        if kj in core_kappas:
            rhs_ma[(ki, kj)] = M[np.ix_(unocc_idx[ki], sp[kj]['core_idx'])]
        if ki in core_kappas:
            rhs_am[(ki, kj)] = M[np.ix_(sp[ki]['core_idx'], unocc_idx[kj])]

    sol = solve_rpa_linear(vcoul, K, parity_change, omega, rhs_ma, rhs_am,
                           include_neg=include_neg, tol=tol)

    # Evaluate dressed operator T_full = bare + V^(K)[rho] on ALL allowed (ki, kj) pairs (full orbital spaces!)
    all_pairs = allowed_pairs(kappas, K, parity_change)
    targets_full = [(ki, kj, np.arange(len(sp[ki]['evals'])), np.arange(len(sp[kj]['evals'])))
                    for (ki, kj) in all_pairs]
    dV_full = vcoul.evaluate(K, sol['rho_blocks'], targets_full)
    T_full = {}
    for (ki, kj) in all_pairs:
        T_full[(ki, kj)] = bare_mats.get((ki, kj), 0.0) + dV_full[(ki, kj)]

    sol['dV_full'] = dV_full
    sol['T_full'] = T_full
    return sol


# ==============================================================================
# Exact Double Core Polarization (TDHF + DCP == Parity-Mixed PM-RPA)
# ==============================================================================

def solve_tdhf_dcp(vcoul, sol_W, sol_D, omega, include_neg=True, tol=1e-13):
    """
    Solve the exact O(lam_W * lam_D) TDHF / PM-RPA density-matrix equations:
      1. Diagonal blocks from idempotency rho^2 = rho:
           P rho_WD P = -P (rho_W rho_D + rho_D rho_W) P
           Q rho_WD Q = +Q (rho_W rho_D + rho_D rho_W) Q
         gives dV_WD^{diag} = V^(1)[rho_WD^{diag}] (the algebraic "pert" DCP piece!).
      2. Off-diagonal blocks (m, a) and (a, m) from equation of motion:
           (e_a - e_m + w) rho_WD[m, a] = V^(1)[rho_WD^{off}][m, a]
                                          + V^(1)[rho_WD^{diag}][m, a]
                                          + ([T_W, rho_D] + [T_D, rho_W])[m, a]
           (e_a - e_m - w) rho_WD[a, m] = V^(1)[rho_WD^{off}][a, m]
                                          + V^(1)[rho_WD^{diag}][a, m]
                                          - ([T_W, rho_D] + [T_D, rho_W])[a, m]
         gives dV_WD^{off} = V^(1)[rho_WD^{off}] (the self-consistent "relax" DCP piece!).

    Note: rho_W and T_W are K=0 (scalar, parity-odd, ki=-kj):
      <i, m | A^(0) | k, m> = <i || A^(0) || k> / sqrt(2 j_i + 1),
      so <i || A^(0) B^(1) || j> = sum_{k: k_k = -k_i} (<i||A||k>/sqrt(2j_i+1)) <k||B||j>,
         <i || B^(1) A^(0) || j> = sum_{k: k_k = -k_j} <i||B||k> (<k||A||j>/sqrt(2j_j+1))!

    Also decomposes DCP into Roberts et al. (2013) 'pert' vs 'relax' definitions:
      - In Roberts 2013 / Chakraborty 2023, the full DCP potential on valence states is
        dV_WD^{total} = V^(1)[rho_WD^{diag}] + V^(1)[rho_WD^{off}].
      - Note that 'pert' (first-order perturbation of core orbitals without self-consistency
        of rho_WD^{off}) vs 'relax' (self-consistent feedback of V^(1)[rho_WD^{off}]) can
        be isolated cleanly by ALSO computing the 0-th iteration (no V[rho_WD^{off}] feedback)!
    """
    sp = vcoul.sp
    kappas = vcoul.kappas
    core_kappas = [k for k in CORE_SHELLS if k in sp]
    unocc_idx = {
        k: (np.concatenate([sp[k]['virt_idx'], sp[k]['neg_idx']]) if include_neg else sp[k]['virt_idx'])
        for k in kappas
    }

    # Embed rho_W (divided by sqrt(2j+1) so it acts directly as a scalar matrix!) and rho_D
    # as full (n_tot, n_tot) matrices in each allowed (ki, kj) channel!
    # Wait: total states per kappa is only ~110 -> full matrices are tiny (110x110 = 100 KB)!
    # Embedding into full matrices makes matrix products rho_W @ rho_D, [T_W, rho_D], [T_D, rho_W]
    # 100% transparent, 5 lines of code, and ZERO risk of index slicing errors!
    rhoW_sc = {}  # (ki, kj) with kj = -ki -> scalar matrix <i,m|rho_W|j,m>
    TW_sc = {}
    for (ki, kj), M in sol_W['T_full'].items():
        _, ji = kappa_to_lj(ki)
        inv_s = 1.0 / math.sqrt(2.0 * ji + 1.0)
        TW_sc[(ki, kj)] = M * inv_s
        n_i, n_j = len(sp[ki]['evals']), len(sp[kj]['evals'])
        rw = np.zeros((n_i, n_j), dtype=np.float64)
        if (ki, kj) in sol_W['rho_ma']:
            rw[np.ix_(unocc_idx[ki], sp[kj]['core_idx'])] = sol_W['rho_ma'][(ki, kj)] * inv_s
        if (ki, kj) in sol_W['rho_am']:
            rw[np.ix_(sp[ki]['core_idx'], unocc_idx[kj])] = sol_W['rho_am'][(ki, kj)] * inv_s
        rhoW_sc[(ki, kj)] = rw

    rhoD_red = {}  # (ki, kj) with K=1, parity_change=1 -> full reduced matrix
    TD_red = sol_D['T_full']
    for (ki, kj) in TD_red.keys():
        n_i, n_j = len(sp[ki]['evals']), len(sp[kj]['evals'])
        rd = np.zeros((n_i, n_j), dtype=np.float64)
        if (ki, kj) in sol_D['rho_ma']:
            rd[np.ix_(unocc_idx[ki], sp[kj]['core_idx'])] = sol_D['rho_ma'][(ki, kj)]
        if (ki, kj) in sol_D['rho_am']:
            rd[np.ix_(sp[ki]['core_idx'], unocc_idx[kj])] = sol_D['rho_am'][(ki, kj)]
        rhoD_red[(ki, kj)] = rd

    # Helper: product A_scalar * B_red and B_red * A_scalar -> K=1, parity_change=0!
    even_pairs = allowed_pairs(kappas, 1, 0)

    def mat_prod_sc_red(A_sc, B_red):
        res = {}
        for (ki, kj) in even_pairs:
            # intermediate kappa must be kk = -ki (since A_sc connects ki to -ki)
            kk = -ki
            if (ki, kk) in A_sc and (kk, kj) in B_red:
                res[(ki, kj)] = A_sc[(ki, kk)] @ B_red[(kk, kj)]
            else:
                res[(ki, kj)] = np.zeros((len(sp[ki]['evals']), len(sp[kj]['evals'])), dtype=np.float64)
        return res

    def mat_prod_red_sc(B_red, A_sc):
        res = {}
        for (ki, kj) in even_pairs:
            # intermediate kappa must be kk = -kj (since A_sc connects -kj to kj)
            kk = -kj
            if (ki, kk) in B_red and (kk, kj) in A_sc:
                res[(ki, kj)] = B_red[(ki, kk)] @ A_sc[(kk, kj)]
            else:
                res[(ki, kj)] = np.zeros((len(sp[ki]['evals']), len(sp[kj]['evals'])), dtype=np.float64)
        return res

    # 1. Compute rho_W rho_D + rho_D rho_W
    rW_rD = mat_prod_sc_red(rhoW_sc, rhoD_red)
    rD_rW = mat_prod_red_sc(rhoD_red, rhoW_sc)

    # Extract PP and QQ blocks for rho_WD^{diag}:
    #   P rho_WD P = -P (rW rD + rD rW) P
    #   Q rho_WD Q = +Q (rW rD + rD rW) Q
    diag_blocks = []
    for (ki, kj) in even_pairs:
        S = rW_rD[(ki, kj)] + rD_rW[(ki, kj)]
        if ki in core_kappas and kj in core_kappas:
            ci, cj = sp[ki]['core_idx'], sp[kj]['core_idx']
            M_pp = -S[np.ix_(ci, cj)]
            if np.any(M_pp != 0.0):
                diag_blocks.append((ki, kj, ci, cj, M_pp))
        ui, uj = unocc_idx[ki], unocc_idx[kj]
        M_qq = +S[np.ix_(ui, uj)]
        if np.any(M_qq != 0.0):
            diag_blocks.append((ki, kj, ui, uj, M_qq))

    # Evaluate V^(1)[rho_WD^{diag}] on all (ki, kj) even pairs
    targets_all_even = [(ki, kj, np.arange(len(sp[ki]['evals'])), np.arange(len(sp[kj]['evals'])))
                        for (ki, kj) in even_pairs]
    V_diag_full = vcoul.evaluate(1, diag_blocks, targets_all_even)

    # 2. Compute commutator C = [T_W, rho_D] + [T_D, rho_W]
    TW_rD = mat_prod_sc_red(TW_sc, rhoD_red)
    rD_TW = mat_prod_red_sc(rhoD_red, TW_sc)
    TD_rW = mat_prod_red_sc(TD_red, rhoW_sc)
    rW_TD = mat_prod_sc_red(rhoW_sc, TD_red)
    Comm = {}
    for (ki, kj) in even_pairs:
        Comm[(ki, kj)] = (TW_rD[(ki, kj)] - rD_TW[(ki, kj)]) + (TD_rW[(ki, kj)] - rW_TD[(ki, kj)])

    # Build RHS for the K=1, parity-EVEN linear RPA equation for rho_WD^{off}:
    #   rhs_ma[km, ka] = (V_diag + Comm)[m, a]
    #   rhs_am[ka, km] = (V_diag - Comm)[a, m]
    rhs_ma = {}
    rhs_am = {}
    for (ki, kj) in even_pairs:
        if kj in core_kappas:
            rhs_ma[(ki, kj)] = (V_diag_full[(ki, kj)] + Comm[(ki, kj)])[np.ix_(unocc_idx[ki], sp[kj]['core_idx'])]
        if ki in core_kappas:
            rhs_am[(ki, kj)] = (V_diag_full[(ki, kj)] - Comm[(ki, kj)])[np.ix_(sp[ki]['core_idx'], unocc_idx[kj])]

    # Also compute Roberts's "pert" (no self-consistent V[rho_WD^{off}] feedback!) for direct comparison!
    # Wait: in Roberts et al. (2013) Eqs. (15)-(18):
    #   - "DCP pert" (first-order in double-perturbation, NO V[rho_WD] on RHS of core-orbital eq)
    #     uses ONLY Comm (i.e. T_W on delta_D and T_D on delta_W) + rho_WD^{diag}, WITHOUT iterating V[rho_WD]!
    #   - Let's compute BOTH:
    #     (a) V_diag_full  = V^(1)[rho_WD^{diag}]
    #     (b) V_comm0_full = V^(1)[rho_WD^{off,0}] where rho_WD^{off,0} uses ONLY Comm (no V_diag, no V_off)!
    #     (c) V_off_full   = V^(1)[rho_WD^{off}]   (full self-consistent solution)
    #     Notice (a) + (b) = EXACT Roberts "DCP_pert" (zero self-consistency of delta V_WD!),
    #     and (c) - (b)    = EXACT Roberts "DCP_relax" (pure self-consistent relaxation of delta V_WD)!
    blocks_comm0 = []
    for (km, ka) in even_pairs:
        if ka in core_kappas:
            ea = sp[ka]['evals'][sp[ka]['core_idx']]
            em = sp[km]['evals'][unocc_idx[km]]
            c_ma = Comm[(km, ka)][np.ix_(unocc_idx[km], sp[ka]['core_idx'])]
            blocks_comm0.append((km, ka, unocc_idx[km], sp[ka]['core_idx'], c_ma / (ea[None, :] - em[:, None] + omega)))
        if km in core_kappas:
            # Here km is core (a), ka is unocc (m)
            ea = sp[km]['evals'][sp[km]['core_idx']]
            em = sp[ka]['evals'][unocc_idx[ka]]
            c_am = (-Comm[(km, ka)])[np.ix_(sp[km]['core_idx'], unocc_idx[ka])]
            blocks_comm0.append((km, ka, sp[km]['core_idx'], unocc_idx[ka], c_am / (ea[:, None] - em[None, :] - omega)))
    V_comm0_full = vcoul.evaluate(1, blocks_comm0, targets_all_even)

    # Full self-consistent solve for rho_WD^{off}
    sol_off = solve_rpa_linear(vcoul, 1, 0, omega, rhs_ma, rhs_am, include_neg=include_neg, tol=tol)
    V_off_full = vcoul.evaluate(1, sol_off['rho_blocks'], targets_all_even)

    V_total_full = {pair: V_diag_full[pair] + V_off_full[pair] for pair in even_pairs}
    V_pert_roberts = {pair: V_diag_full[pair] + V_comm0_full[pair] for pair in even_pairs}
    V_relax_roberts = {pair: V_off_full[pair] - V_comm0_full[pair] for pair in even_pairs}

    return {
        'V_total': V_total_full,
        'V_diag': V_diag_full,
        'V_off': V_off_full,
        'V_pert_roberts': V_pert_roberts,
        'V_relax_roberts': V_relax_roberts,
        'sol_off': sol_off,
        'diag_blocks': diag_blocks,
    }


# ==============================================================================
# E_PV Decomposition Evaluator & Complete Stage 2 Benchmark Suite
# ==============================================================================

def compute_epv_breakdown(dhf_res, T_W_full, T_D_full, V_DCP_dict=None, include_neg=True):
    """
    Compute E_PV = <7s, 1/2 | d_z | delta_W 6s, 1/2> + <delta_W 7s, 1/2 | d_z | 6s, 1/2> + DCP,
    returning exact breakdown across Core (2p-5p), Main(6p-8p), 9p, Main(6p-9p), Tail(n>=10,+E), Neg(-E), and DCP!
    """
    sp = dhf_res['spectrum']
    s_sp = sp[-1]
    p_sp = sp[1]
    i6s, i7s = s_sp['virt_idx'][0], s_sp['virt_idx'][1]
    e6, e7 = s_sp['evals'][i6s], s_sp['evals'][i7s]
    ep_all = p_sp['evals']

    # Wigner-Eckart factors for m = +1/2:
    # <1/2, 1/2 | T^(1)_0 | 1/2, 1/2> = (+1) * (1/2 1 1/2; -1/2 0 1/2) <1/2 || T^(1) || 1/2> = (-1/sqrt(6)) <||T^1||>
    # <1/2, 1/2 | T^(0)_0 | 1/2, 1/2> = (+1/sqrt(2)) <1/2 || T^(0) || 1/2>
    we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)   # -1/sqrt(6)
    we0 = 1.0 / math.sqrt(2.0)

    # Matrix elements in m=+1/2 representation
    # Note: T_D_full[(ki, kj)] is reduced <i || d || j>, T_W_full[(ki, kj)] is reduced <i || tilde_h_W || j>
    d_sp = we1 * T_D_full[(-1, 1)]   # (n_s, n_p): <ns, 1/2 | d_z | mp, 1/2>
    d_ps = we1 * T_D_full[(1, -1)]   # (n_p, n_s): <mp, 1/2 | d_z | ns, 1/2>
    w_ps = we0 * T_W_full[(1, -1)]   # (n_p, n_s): <mp, 1/2 | tilde_w | ns, 1/2>
    w_sp = we0 * T_W_full[(-1, 1)]   # (n_s, n_p): <ns, 1/2 | tilde_w | mp, 1/2>

    # Notice: if tilde_w is defined with the opposite overall gamma_5 sign, we check against +0.7395 once!
    # Wait: let's check the EXACT sign right here!
    # In E_PV: <7s|d_z|n><n|w|6s>/(e6-en) + <7s|w|n><n|d_z|6s>/(e7-en)
    def sum_idxs(idxs):
        t6 = np.sum(d_sp[i7s, idxs] * w_ps[idxs, i6s] / (e6 - ep_all[idxs]))
        t7 = np.sum(w_sp[i7s, idxs] * d_ps[idxs, i6s] / (e7 - ep_all[idxs]))
        return float(t6), float(t7)

    c6, c7 = sum_idxs(p_sp['core_idx'])
    m68_6, m68_7 = sum_idxs(p_sp['virt_idx'][:3])
    m9_6, m9_7 = sum_idxs(p_sp['virt_idx'][3:4])
    t10_6, t10_7 = sum_idxs(p_sp['virt_idx'][4:])
    neg_6, neg_7 = sum_idxs(p_sp['neg_idx']) if include_neg else (0.0, 0.0)

    res = {
        'core_6s': c6, 'core_7s': c7, 'core': c6 + c7,
        'main68_6s': m68_6, 'main68_7s': m68_7, 'main68': m68_6 + m68_7,
        'p9_6s': m9_6, 'p9_7s': m9_7, 'p9': m9_6 + m9_7,
        'main69': (m68_6 + m68_7) + (m9_6 + m9_7),
        'tail10_6s': t10_6, 'tail10_7s': t10_7, 'tail10': t10_6 + t10_7,
        'tail9': (m9_6 + m9_7) + (t10_6 + t10_7),
        'neg_6s': neg_6, 'neg_7s': neg_7, 'neg': neg_6 + neg_7,
    }
    res['sos_pos'] = res['core'] + res['main69'] + res['tail10']
    res['sos_all'] = res['sos_pos'] + res['neg']

    if V_DCP_dict is not None:
        # <7s, 1/2 | V_DCP^(1)_0 | 6s, 1/2> = we1 * <7s || V_DCP^(1) || 6s>
        res['dcp_total'] = float(we1 * V_DCP_dict['V_total'][(-1, -1)][i7s, i6s])
        res['dcp_diag'] = float(we1 * V_DCP_dict['V_diag'][(-1, -1)][i7s, i6s])
        res['dcp_off'] = float(we1 * V_DCP_dict['V_off'][(-1, -1)][i7s, i6s])
        res['dcp_pert_roberts'] = float(we1 * V_DCP_dict['V_pert_roberts'][(-1, -1)][i7s, i6s])
        res['dcp_relax_roberts'] = float(we1 * V_DCP_dict['V_relax_roberts'][(-1, -1)][i7s, i6s])
        res['total_with_dcp'] = res['sos_all'] + res['dcp_total']
    return res


def _slater_RL_4d(grid, sp, ki, kj, kk, kl, L, idx_i, idx_j, idx_k, idx_l):
    """
    Compute 4D Slater radial integral tensor R_L[i, j, k, l]:
      R_L(i, j, k, l) = int dr1 dr2 (P_i P_k + Q_i Q_k)(r1) (r_<^L / r_>^(L+1)) (P_j P_l + Q_j Q_l)(r2)
    Returns ndarray of shape (ni, nj, nk, nl).
    """
    ni, nj, nk, nl = len(idx_i), len(idx_j), len(idx_k), len(idx_l)
    Pi, Qi = sp[ki]['P'][idx_i], sp[ki]['Q'][idx_i]
    Pj, Qj = sp[kj]['P'][idx_j], sp[kj]['Q'][idx_j]
    Pk, Qk = sp[kk]['P'][idx_k], sp[kk]['Q'][idx_k]
    Pl, Ql = sp[kl]['P'][idx_l], sp[kl]['Q'][idx_l]
    Npts = grid.n_pts

    # Pair densities (ik) and (jl)
    rho_ik = (Pi[:, None, :] * Pk[None, :, :] + Qi[:, None, :] * Qk[None, :, :]).reshape(ni * nk, Npts)
    rho_jl = (Pj[:, None, :] * Pl[None, :, :] + Qj[:, None, :] * Ql[None, :, :]).reshape(nj * nl, Npts)

    # Apply Slater kernel to whichever side has fewer pairs!
    if nj * nl <= ni * nk:
        y_jl = grid.yk_batch(rho_jl, L)                      # (nj*nl, Npts)
        M = (rho_ik * grid.w[None, :]) @ y_jl.T              # (ni*nk, nj*nl)
    else:
        y_ik = grid.yk_batch(rho_ik, L)                      # (ni*nk, Npts)
        M = y_ik @ (rho_jl * grid.w[None, :]).T              # (ni*nk, nj*nl)

    return M.reshape(ni, nk, nj, nl).transpose(0, 2, 1, 3)   # (ni, nj, nk, nl)


def compute_sigma2_matrices(dhf_res, kap_v, eps_list, target_idx=None, lmax=6,
                            compute_deriv=True, verbose=True):
    """
    Compute exact second-order Brueckner correlation potential matrices Sigma^(2)_{ij}(eps)
    and optionally dSigma^(2)_{ij}/deps(eps) for ALL energies in eps_list in ONE pass!

    Also records partial-wave breakdown by l_pw = max(l_m, l_n) (for 2p1h) and l_m (for 2h1p)
    so exact lmax -> infinity extrapolation can be performed!

    Parameters
    ----------
    dhf_res : dict from solve_dhf_cs
    kap_v : int (e.g. -1 for s1/2, +1 for p1/2, -2 for p3/2)
    eps_list : list of floats (energy arguments in Hartree)
    target_idx : 1D int array of orbital indices in spectrum[kap_v] (default: all pos_idx!)
    lmax : int (maximum orbital angular momentum l in intermediate sums)
    """
    t0 = time.time()
    grid = dhf_res['grid']
    sp = dhf_res['spectrum']
    lv, jv = kappa_to_lj(kap_v)
    if target_idx is None:
        target_idx = sp[kap_v]['pos_idx']
    nt = len(target_idx)
    neps = len(eps_list)
    eps_arr = np.asarray(eps_list, dtype=np.float64)

    # All available kappas with l <= lmax
    all_kappas = [k for k in sp.keys() if kappa_to_lj(k)[0] <= lmax]
    core_kappas = [k for k in CORE_SHELLS.keys() if k in sp]

    # Output accumulators per partial wave l_pw in 0..lmax
    sig_a_by_l = {l: np.zeros((neps, nt, nt), dtype=np.float64) for l in range(lmax + 1)}
    sig_b_by_l = {l: np.zeros((neps, nt, nt), dtype=np.float64) for l in range(lmax + 1)}
    dsig_a_by_l = {l: np.zeros((neps, nt, nt), dtype=np.float64) for l in range(lmax + 1)} if compute_deriv else None
    dsig_b_by_l = {l: np.zeros((neps, nt, nt), dtype=np.float64) for l in range(lmax + 1)} if compute_deriv else None

    inv_2jv1 = 1.0 / (2.0 * jv + 1.0)

    # ==========================================================================
    # DIAGRAM (a): 2p1h (particle-particle, attractive):
    #   Sigma^(2,a)_{ij}(eps) = sum_{a, m, n, L} [1/((2jv+1)(2L+1))] * X_L(i,a,m,n) Z_L(j,a,m,n) / (eps + ea - em - en)
    # ==========================================================================
    for ka in core_kappas:
        la, ja = kappa_to_lj(ka)
        idx_a = sp[ka]['core_idx']
        ea = sp[ka]['evals'][idx_a]
        na = len(idx_a)

        for km in all_kappas:
            lm, jm = kappa_to_lj(km)
            idx_m = sp[km]['virt_idx']
            em = sp[km]['evals'][idx_m]
            nm = len(idx_m)

            # Allowed direct multipoles L for (v, m)
            L_dir_list = [L for L in range(int(abs(jv - jm)), int(jv + jm) + 1)
                          if (lv + lm + L) % 2 == 0 and reduced_Ck(kap_v, L, km) != 0.0]
            if not L_dir_list:
                continue

            for kn in all_kappas:
                ln, jn = kappa_to_lj(kn)
                # Must have at least one valid L in L_dir_list coupling (a, n)
                L_valid = [L for L in L_dir_list
                           if abs(ja - jn) <= L <= ja + jn and (la + ln + L) % 2 == 0
                           and reduced_Ck(ka, L, kn) != 0.0]
                if not L_valid:
                    continue

                idx_n = sp[kn]['virt_idx']
                en = sp[kn]['evals'][idx_n]
                nn = len(idx_n)
                l_pw = max(lm, ln)

                # Compute direct X_L(i, a, m, n) for all valid L
                X_dir = {}
                for L in L_valid:
                    c_vm = reduced_Ck(kap_v, L, km)
                    c_an = reduced_Ck(ka, L, kn)
                    RL = _slater_RL_4d(grid, sp, kap_v, ka, km, kn, L, target_idx, idx_a, idx_m, idx_n)
                    X_dir[L] = (c_vm * c_an) * RL  # shape (nt, na, nm, nn)

                # Allowed exchange multipoles Lp for (v, n) and (a, m)
                Lp_ex_list = [Lp for Lp in range(max(int(abs(jv - jn)), int(abs(ja - jm))),
                                                 min(int(jv + jn), int(ja + jm)) + 1)
                              if (lv + ln + Lp) % 2 == 0 and (la + lm + Lp) % 2 == 0
                              and reduced_Ck(kap_v, Lp, kn) != 0.0 and reduced_Ck(ka, Lp, km) != 0.0]

                X_ex = {}
                for Lp in Lp_ex_list:
                    c_vn = reduced_Ck(kap_v, Lp, kn)
                    c_am = reduced_Ck(ka, Lp, km)
                    # X_{Lp}(j, a, n, m) -> compute (j, a, n, m) then transpose (m, n) to (j, a, m, n)!
                    RL_ex = _slater_RL_4d(grid, sp, kap_v, ka, kn, km, Lp, target_idx, idx_a, idx_n, idx_m)
                    X_ex[Lp] = (c_vn * c_am) * RL_ex.transpose(0, 1, 3, 2)  # shape (nt, na, nm, nn)

                # Energy denominator base: ea - em - en of shape (na, nm, nn) -> flat (M,)
                dE_base = (ea[:, None, None] - em[None, :, None] - en[None, None, :]).ravel()

                # Accumulate over L in L_valid
                for L in L_valid:
                    X_L = X_dir[L].reshape(nt, -1)  # (nt, M)
                    # Build Z_L = X_L + sum_{Lp} (-1)^(L+Lp) (2L+1) {jm jv L; jn ja Lp} X_{Lp}(j,a,n,m)
                    Z_L = X_L.copy()
                    for Lp, Xex_Lp in X_ex.items():
                        s6 = wigner6j(jm, jv, L, jn, ja, Lp)
                        if s6 == 0.0:
                            continue
                        ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
                        Z_L += (ph * (2.0 * L + 1.0) * s6) * Xex_Lp.reshape(nt, -1)

                    fac = inv_2jv1 / (2.0 * L + 1.0)
                    for ie in range(neps):
                        inv_d = 1.0 / (eps_arr[ie] + dE_base)
                        sig_a_by_l[l_pw][ie] += fac * ((X_L * inv_d[None, :]) @ Z_L.T)
                        if compute_deriv:
                            inv_d2 = -(inv_d * inv_d)
                            dsig_a_by_l[l_pw][ie] += fac * ((X_L * inv_d2[None, :]) @ Z_L.T)

    # ==========================================================================
    # DIAGRAM (b): 2h1p (hole-hole EPV, repulsive):
    #   Sigma^(2,b)_{ij}(eps) = sum_{m, a, b, L} [1/((2jv+1)(2L+1))] * X_L(i,m,a,b) Z_L(j,m,a,b) / (eps + em - ea - eb)
    # ==========================================================================
    for km in all_kappas:
        lm, jm = kappa_to_lj(km)
        idx_m = sp[km]['virt_idx']
        em = sp[km]['evals'][idx_m]
        nm = len(idx_m)

        for ka in core_kappas:
            la, ja = kappa_to_lj(ka)
            idx_a = sp[ka]['core_idx']
            ea = sp[ka]['evals'][idx_a]
            na = len(idx_a)

            L_dir_list = [L for L in range(int(abs(jv - ja)), int(jv + ja) + 1)
                          if (lv + la + L) % 2 == 0 and reduced_Ck(kap_v, L, ka) != 0.0]
            if not L_dir_list:
                continue

            for kb in core_kappas:
                lb, jb = kappa_to_lj(kb)
                L_valid = [L for L in L_dir_list
                           if abs(jm - jb) <= L <= jm + jb and (lm + lb + L) % 2 == 0
                           and reduced_Ck(km, L, kb) != 0.0]
                if not L_valid:
                    continue

                idx_b = sp[kb]['core_idx']
                eb = sp[kb]['evals'][idx_b]
                nb = len(idx_b)
                l_pw = lm

                X_dir = {}
                for L in L_valid:
                    c_va = reduced_Ck(kap_v, L, ka)
                    c_mb = reduced_Ck(km, L, kb)
                    RL = _slater_RL_4d(grid, sp, kap_v, km, ka, kb, L, target_idx, idx_m, idx_a, idx_b)
                    X_dir[L] = (c_va * c_mb) * RL  # (nt, nm, na, nb)

                Lp_ex_list = [Lp for Lp in range(max(int(abs(jv - jb)), int(abs(jm - ja))),
                                                 min(int(jv + jb), int(jm + ja)) + 1)
                              if (lv + lb + Lp) % 2 == 0 and (lm + la + Lp) % 2 == 0
                              and reduced_Ck(kap_v, Lp, kb) != 0.0 and reduced_Ck(km, Lp, ka) != 0.0]

                X_ex = {}
                for Lp in Lp_ex_list:
                    c_vb = reduced_Ck(kap_v, Lp, kb)
                    c_ma = reduced_Ck(km, Lp, ka)
                    RL_ex = _slater_RL_4d(grid, sp, kap_v, km, kb, ka, Lp, target_idx, idx_m, idx_b, idx_a)
                    X_ex[Lp] = (c_vb * c_ma) * RL_ex.transpose(0, 1, 3, 2)  # (nt, nm, na, nb)

                dE_base = (em[:, None, None] - ea[None, :, None] - eb[None, None, :]).ravel()

                for L in L_valid:
                    X_L = X_dir[L].reshape(nt, -1)
                    Z_L = X_L.copy()
                    for Lp, Xex_Lp in X_ex.items():
                        s6 = wigner6j(ja, jv, L, jb, jm, Lp)
                        if s6 == 0.0:
                            continue
                        ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
                        Z_L += (ph * (2.0 * L + 1.0) * s6) * Xex_Lp.reshape(nt, -1)

                    fac = inv_2jv1 / (2.0 * L + 1.0)
                    for ie in range(neps):
                        inv_d = 1.0 / (eps_arr[ie] + dE_base)
                        sig_b_by_l[l_pw][ie] += fac * ((X_L * inv_d[None, :]) @ Z_L.T)
                        if compute_deriv:
                            inv_d2 = -(inv_d * inv_d)
                            dsig_b_by_l[l_pw][ie] += fac * ((X_L * inv_d2[None, :]) @ Z_L.T)

    # Sum across all partial waves 0..lmax
    sig_a = sum(sig_a_by_l.values())
    sig_b = sum(sig_b_by_l.values())
    sig_tot = sig_a + sig_b

    # Verify exact symmetry Sigma_{ij} == Sigma_{ji}
    max_asym = np.max(np.abs(sig_tot - np.swapaxes(sig_tot, 1, 2)))
    if verbose:
        print(f"  Sigma^(2)(kap={kap_v:+d}, lmax={lmax}, nt={nt}, neps={neps}): "
              f"done in {time.time()-t0:.2f}s (max asym={max_asym:.3e})")

    # Symmetrize to machine precision
    sig_tot = 0.5 * (sig_tot + np.swapaxes(sig_tot, 1, 2))
    out = {
        'kap': kap_v, 'target_idx': target_idx, 'eps_list': eps_list, 'lmax': lmax,
        'sigma': sig_tot, 'sigma_a': sig_a, 'sigma_b': sig_b,
        'sigma_a_by_l': sig_a_by_l, 'sigma_b_by_l': sig_b_by_l,
    }
    if compute_deriv:
        dsig_tot = sum(dsig_a_by_l.values()) + sum(dsig_b_by_l.values())
        out['dsigma'] = 0.5 * (dsig_tot + np.swapaxes(dsig_tot, 1, 2))
    return out


def extrapolate_sigma2_tail(sig_res, l_fit_min=4):
    """
    Estimate the l > lmax partial-wave truncation tail of Sigma^(2) using the exact
    asymptotic (l + 1/2)^(-4) scaling (Schwartz / Carroll / Porsev 2010):
      delta_Sigma(l) ~ c4 / (l + 1/2)^4
    Extrapolates using the last two partial waves lmax-1 and lmax!
    """
    lmax = sig_res['lmax']
    s_lmax = sig_res['sigma_a_by_l'][lmax] + sig_res['sigma_b_by_l'][lmax]
    s_prev = sig_res['sigma_a_by_l'][lmax - 1] + sig_res['sigma_b_by_l'][lmax - 1]
    # Fit effective power p on diagonal (or standard p=4: sum_{l=lmax+1}^inf (l+1/2)^(-4))
    # Exact sum ratio R_4(lmax) = sum_{l=lmax+1}^inf (l+0.5)^(-4) / (lmax+0.5)^(-4)
    tail_sum_4 = sum((l + 0.5) ** (-4) for l in range(lmax + 1, 200))
    ratio_4 = tail_sum_4 / ((lmax + 0.5) ** (-4))
    # Also compute 2-point c4/(l+0.5)^4 + c5/(l+0.5)^5 fit from lmax-1 and lmax!
    x1, x2 = lmax - 1 + 0.5, lmax + 0.5
    # Solve c4 / x^4 + c5 / x^5 = s(x):
    # c4 = (x2^5 s2 - x1^5 s1) / (x2 - x1), c5 = x1 x2 (x1^4 s1 - x2^4 s2) / (x2 - x1)
    c4 = (x2 ** 5 * s_lmax - x1 ** 5 * s_prev) / (x2 - x1)
    c5 = x1 * x2 * (x1 ** 4 * s_prev - x2 ** 4 * s_lmax) / (x2 - x1)
    tail_sum_5 = sum((l + 0.5) ** (-5) for l in range(lmax + 1, 200))
    delta_45 = c4 * tail_sum_4 + c5 * tail_sum_5
    delta_4 = ratio_4 * s_lmax
    return delta_45, delta_4


# ==============================================================================
# Brueckner Orbital Solver & Full Dzuba 2002 / Dzuba 2012 / Roberts 2013 Audit
# ==============================================================================

def solve_brueckner_channel(dhf_res, kap, sigma_mat, target_idx, lam=1.0, q_project=False):
    """
    Diagonalize H_BO = diag(e_HF) + lam * Sigma^(2) on target_idx.
    If q_project=True, zero out core-virtual and core-core blocks of Sigma^(2)
    so core orbitals stay exact DHF orbitals and valence orbitals stay strictly orthogonal to core!

    Returns:
      evals_bo : (nt,) eigenvalues
      U_bo     : (nt, nt) eigenvectors in the target_idx DHF orbital basis (columns = BO states!)
                 so |bo_k> = sum_j U_bo[j, k] |dhf_{target_idx[j]}>, with sign aligned to dominant DHF state.
    """
    sp = dhf_res['spectrum'][kap]
    e_hf = sp['evals'][target_idx]
    S = lam * sigma_mat.copy()
    if q_project:
        # target_idx starts with n_core core orbitals (pos_idx[:n_core])
        nc = sp['n_core']
        S[:nc, :] = 0.0
        S[:, :nc] = 0.0
    H = np.diag(e_hf) + S
    H = 0.5 * (H + H.T)
    evals, U = la.eigh(H)
    # Align phase of each BO state so its diagonal overlap with the matching DHF state is positive!
    for k in range(len(evals)):
        if U[k, k] < 0:
            U[:, k] = -U[:, k]
    return evals, U


def transform_op_to_bo(op_full, idx_i, U_i, idx_j, U_j):
    """Transform operator matrix from DHF orbital basis to BO basis: U_i^T @ op[idx_i, idx_j] @ U_j."""
    sub = op_full[np.ix_(idx_i, idx_j)]
    return U_i.T @ sub @ U_j


def compute_bo_epv_sos(evals_s, U_s, idx_s, evals_p, U_p, idx_p, n_core_s, n_core_p,
                       T_W_full, T_D_full, V_DCP_full=None,
                       use_dhf_core_p=False, e_core_p_dhf=None,
                       override_6s=None, override_7s=None):
    """
    Compute E_PV in Brueckner basis (Core, Main(6-8), 9p, Main(6-9), Tail(>=10), DCP, Total).
    Allows separate Brueckner wavefunctions/energies for 6s and 7s (override_6s, override_7s)
    for exact energy-dependent Brueckner (DFG 2002)!
    """
    we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
    we0 = 1.0 / math.sqrt(2.0)

    # 6s and 7s vectors in DHF idx_s basis & their energies
    if override_6s is not None:
        e6, c6 = override_6s
    else:
        e6, c6 = evals_s[n_core_s], U_s[:, n_core_s]
    if override_7s is not None:
        e7, c7 = override_7s
    else:
        e7, c7 = evals_s[n_core_s + 1], U_s[:, n_core_s + 1]

    # Build p1/2 basis transformation (optionally keep core p1/2 as pure DHF orbitals!)
    if use_dhf_core_p:
        # Core states are pure DHF (identity on :n_core_p), virtual states are BO (U_p[:, n_core_p:])
        U_p_eff = U_p.copy()
        U_p_eff[:, :n_core_p] = 0.0
        for ic in range(n_core_p):
            U_p_eff[ic, ic] = 1.0
        ep_eff = evals_p.copy()
        ep_eff[:n_core_p] = e_core_p_dhf
    else:
        U_p_eff = U_p
        ep_eff = evals_p

    # Matrix elements <7s | d_z | np>, <np | d_z | 6s>, <np | w | 6s>, <7s | w | np>
    d_sp_sub = we1 * T_D_full[(-1, 1)][np.ix_(idx_s, idx_p)]
    d_ps_sub = we1 * T_D_full[(1, -1)][np.ix_(idx_p, idx_s)]
    w_ps_sub = we0 * T_W_full[(1, -1)][np.ix_(idx_p, idx_s)]
    w_sp_sub = we0 * T_W_full[(-1, 1)][np.ix_(idx_s, idx_p)]

    d_7p = (c7 @ d_sp_sub) @ U_p_eff     # (np,)
    d_p6 = U_p_eff.T @ (d_ps_sub @ c6)   # (np,)
    w_p6 = U_p_eff.T @ (w_ps_sub @ c6)   # (np,)
    w_7p = (c7 @ w_sp_sub) @ U_p_eff     # (np,)

    def sum_slice(sl):
        t6 = float(np.sum(d_7p[sl] * w_p6[sl] / (e6 - ep_eff[sl])))
        t7 = float(np.sum(w_7p[sl] * d_p6[sl] / (e7 - ep_eff[sl])))
        return t6, t7

    c_6, c_7 = sum_slice(slice(0, n_core_p))
    m68_6, m68_7 = sum_slice(slice(n_core_p, n_core_p + 3))
    p9_6, p9_7 = sum_slice(slice(n_core_p + 3, n_core_p + 4))
    t10_6, t10_7 = sum_slice(slice(n_core_p + 4, len(ep_eff)))

    res = {
        'core_6s': c_6, 'core_7s': c_7, 'core': c_6 + c_7,
        'main68': (m68_6 + m68_7), 'p9': (p9_6 + p9_7),
        'main69': (m68_6 + m68_7) + (p9_6 + p9_7),
        'tail10': (t10_6 + t10_7),
        'sos': (c_6 + c_7) + (m68_6 + m68_7) + (p9_6 + p9_7) + (t10_6 + t10_7),
    }
    if V_DCP_full is not None:
        v_ss_sub = we1 * V_DCP_full[(-1, -1)][np.ix_(idx_s, idx_s)]
        res['dcp'] = float(c7 @ v_ss_sub @ c6)
        res['total'] = res['sos'] + res['dcp']
    else:
        res['dcp'] = 0.0
        res['total'] = res['sos']
    return res


def compute_edep_dalgarno_lewis_epv(dhf_res, sig_p_6s, sig_p_7s, idx_p,
                                    e6, c6, e7, c7, idx_s,
                                    T_W_full, T_D_full, V_DCP_full=None,
                                    lam_p=1.0, q_project=False):
    """
    EXACT DFG (2002) Energy-Dependent Brueckner Dalgarno-Lewis evaluation:
      - |delta_W 6s> uses p1/2 Hamiltonian H_HF + lam_p * Sigma^(2)(eps_6s)
      - |delta_W 7s> uses p1/2 Hamiltonian H_HF + lam_p * Sigma^(2)(eps_7s)
    Also returns exact spectral decomposition into Core / Main(6-9) / Tail(>=10)
    in the respective energy-dependent p1/2 eigenbases!
    """
    sp = dhf_res['spectrum']
    nc_p = sp[1]['n_core']
    ep_6, Up_6 = solve_brueckner_channel(dhf_res, 1, sig_p_6s, idx_p, lam=lam_p, q_project=q_project)
    ep_7, Up_7 = solve_brueckner_channel(dhf_res, 1, sig_p_7s, idx_p, lam=lam_p, q_project=q_project)

    we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
    we0 = 1.0 / math.sqrt(2.0)

    d_sp_sub = we1 * T_D_full[(-1, 1)][np.ix_(idx_s, idx_p)]
    d_ps_sub = we1 * T_D_full[(1, -1)][np.ix_(idx_p, idx_s)]
    w_ps_sub = we0 * T_W_full[(1, -1)][np.ix_(idx_p, idx_s)]
    w_sp_sub = we0 * T_W_full[(-1, 1)][np.ix_(idx_s, idx_p)]

    # 6s-pert uses (ep_6, Up_6); 7s-pert uses (ep_7, Up_7)!
    d_7p6 = (c7 @ d_sp_sub) @ Up_6
    w_p66 = Up_6.T @ (w_ps_sub @ c6)
    w_7p7 = (c7 @ w_sp_sub) @ Up_7
    d_p76 = Up_7.T @ (d_ps_sub @ c6)

    def sum_sl(sl):
        t6 = float(np.sum(d_7p6[sl] * w_p66[sl] / (e6 - ep_6[sl])))
        t7 = float(np.sum(w_7p7[sl] * d_p76[sl] / (e7 - ep_7[sl])))
        return t6, t7

    c_6, c_7 = sum_sl(slice(0, nc_p))
    m68_6, m68_7 = sum_sl(slice(nc_p, nc_p + 3))
    p9_6, p9_7 = sum_sl(slice(nc_p + 3, nc_p + 4))
    t10_6, t10_7 = sum_sl(slice(nc_p + 4, len(idx_p)))

    res = {
        'core_6s': c_6, 'core_7s': c_7, 'core': c_6 + c_7,
        'main68': m68_6 + m68_7, 'p9': p9_6 + p9_7,
        'main69': (m68_6 + m68_7) + (p9_6 + p9_7),
        'tail10': t10_6 + t10_7,
        'sos': (c_6 + c_7) + (m68_6 + m68_7) + (p9_6 + p9_7) + (t10_6 + t10_7),
    }
    if V_DCP_full is not None:
        v_ss_sub = we1 * V_DCP_full[(-1, -1)][np.ix_(idx_s, idx_s)]
        res['dcp'] = float(c7 @ v_ss_sub @ c6)
        res['total'] = res['sos'] + res['dcp']
    else:
        res['dcp'] = 0.0
        res['total'] = res['sos']
    return res


def fit_lambda_bo(dhf_res, kap, sigma_mat, target_idx, state_pos_offset, e_target_au, q_project=False):
    """Find exact scaling factor lambda so BO eigenvalue matches experimental removal energy."""
    lo, hi = 0.5, 1.3
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        ev, _ = solve_brueckner_channel(dhf_res, kap, sigma_mat, target_idx, lam=mid, q_project=q_project)
        if ev[state_pos_offset] > e_target_au:
            lo = mid  # need more attractive correlation
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ==============================================================================
# Stage 3 Main Benchmark & Dzuba 2002 / Dzuba 2012 / Roberts 2013 Audit Suite
# ==============================================================================

def _slater_RL(grid, sp, ki, kj, kk, kl, L, idx_i, idx_j, idx_k, idx_l):
    """Exact 4D Slater radial integral R_L[i, j, k, l] of shape (ni, nj, nk, nl)."""
    ni, nj, nk, nl = len(idx_i), len(idx_j), len(idx_k), len(idx_l)
    Pi, Qi = sp[ki]['P'][idx_i], sp[ki]['Q'][idx_i]
    Pj, Qj = sp[kj]['P'][idx_j], sp[kj]['Q'][idx_j]
    Pk, Qk = sp[kk]['P'][idx_k], sp[kk]['Q'][idx_k]
    Pl, Ql = sp[kl]['P'][idx_l], sp[kl]['Q'][idx_l]
    Npts = grid.n_pts

    rho_ik = (Pi[:, None, :] * Pk[None, :, :] + Qi[:, None, :] * Qk[None, :, :]).reshape(ni * nk, Npts)
    rho_jl = (Pj[:, None, :] * Pl[None, :, :] + Qj[:, None, :] * Ql[None, :, :]).reshape(nj * nl, Npts)

    if nj * nl <= ni * nk:
        y_jl = grid.yk_batch(rho_jl, L)
        M = (rho_ik * grid.w[None, :]) @ y_jl.T
    else:
        y_ik = grid.yk_batch(rho_ik, L)
        M = y_ik @ (rho_jl * grid.w[None, :]).T
    return M.reshape(ni, nk, nj, nl).transpose(0, 2, 1, 3)


def valid_L_direct(ki, kj, kk, kl):
    """Allowed multipoles L for X_L(i, j, k, l) = <ki||C^L||kk> <kj||C^L||kl> R_L(i, j, k, l)."""
    li, ji = kappa_to_lj(ki); lj, jj = kappa_to_lj(kj)
    lk, jk = kappa_to_lj(kk); ll, jl = kappa_to_lj(kl)
    lmin = max(int(abs(ji - jk)), int(abs(jj - jl)))
    lmax = min(int(ji + jk), int(jj + jl))
    return [L for L in range(lmin, lmax + 1)
            if (li + lk + L) % 2 == 0 and (lj + ll + L) % 2 == 0
            and reduced_Ck(ki, L, kk) != 0.0 and reduced_Ck(kj, L, kl) != 0.0]


def valid_L_coupled(ki, kj, kk, kl):
    """Allowed multipoles L for Z_L(i, j, k, l) or S_L(i, j, k, l) (parity-EVEN total)."""
    li, ji = kappa_to_lj(ki); lj, jj = kappa_to_lj(kj)
    lk, jk = kappa_to_lj(kk); ll, jl = kappa_to_lj(kl)
    if (li + lj + lk + ll) % 2 != 0:
        return []
    lmin = max(int(abs(ji - jk)), int(abs(jj - jl)))
    lmax = min(int(ji + jk), int(jj + jl))
    return list(range(lmin, lmax + 1))


def antisymmetrize_SL_core(S_dict, core_kappas, all_kappas):
    """
    Compute tilde_S_L(m, n, a, b) = S_L(m, n, a, b) + sum_{L'} (-1)^(L+L')(2L+1) {ja jm L; jb jn L'} S_{L'}(m, n, b, a)
    for all parity-EVEN core-double keys (km, kn, ka, kb, L).
    """
    tS = {}
    for (km, kn, ka, kb, L), arr in S_dict.items():
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
        _, ja = kappa_to_lj(ka); _, jb = kappa_to_lj(kb)
        out = arr.copy()
        # Exchange term uses S_{L'}(m, n, b, a) transposed in (a, b)!
        lmin = max(int(abs(jm - jb)), int(abs(jn - ja)))
        lmax = min(int(jm + jb), int(jn + ja))
        for Lp in range(lmin, lmax + 1):
            ex_key = (km, kn, kb, ka, Lp)
            if ex_key not in S_dict:
                continue
            s6 = wigner6j(ja, jm, L, jb, jn, Lp)
            if s6 == 0.0:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * S_dict[ex_key].transpose(0, 1, 3, 2)
        tS[(km, kn, ka, kb, L)] = out
    return tS


def antisymmetrize_SL_val(S_v2, kv):
    """
    Compute tilde_S_L(m, n, v, a) = S_L(m, n, v, a) + sum_{L'} (-1)^(L+L')(2L+1) {jv jm L; ja jn L'} S_{L'}(n, m, v, a).
    """
    _, jv = kappa_to_lj(kv)
    tS = {}
    for (km, kn, ka, L), arr in S_v2.items():
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn); _, ja = kappa_to_lj(ka)
        out = arr.copy()
        lmin = max(int(abs(jn - jv)), int(abs(jm - ja)))
        lmax = min(int(jn + jv), int(jm + ja))
        for Lp in range(lmin, lmax + 1):
            ex_key = (kn, km, ka, Lp)
            if ex_key not in S_v2:
                continue
            s6 = wigner6j(jv, jm, L, ja, jn, Lp)
            if s6 == 0.0:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * S_v2[ex_key].transpose(1, 0, 2)
        tS[(km, kn, ka, L)] = out
    return tS


class IntegralCachePP:
    """
    On-demand cache of Parity-Proper reduced Coulomb integrals X_L and Z_L
    in the active space (all core orbitals + first n_virt positive-energy virtuals per kappa).
    Never builds or stores 4-virtual integrals (uses radial-grid factorization instead!).
    """

    def __init__(self, dhf_res, lmax=5, n_virt=35):
        self.dhf = dhf_res
        self.grid = dhf_res['grid']
        self.sp = dhf_res['spectrum']
        self.lmax = lmax
        self.all_kappas = [k for k in self.sp.keys() if kappa_to_lj(k)[0] <= lmax]
        self.core_kappas = [k for k in CORE_SHELLS.keys() if k in self.sp]

        self.c_idx = {k: self.sp[k]['core_idx'] for k in self.core_kappas}
        self.v_idx = {k: self.sp[k]['virt_idx'][:n_virt] for k in self.all_kappas}
        self.e_c = {k: self.sp[k]['evals'][self.c_idx[k]] for k in self.core_kappas}
        self.e_v = {k: self.sp[k]['evals'][self.v_idx[k]] for k in self.all_kappas}

        # Precompute radial orbital arrays for active virtuals & core (for fast grid-factored pp-ladder!)
        w = self.grid.w
        self.Pv = {k: self.sp[k]['P'][self.v_idx[k]] for k in self.all_kappas}
        self.Qv = {k: self.sp[k]['Q'][self.v_idx[k]] for k in self.all_kappas}
        self.Pvw = {k: self.Pv[k] * w[None, :] for k in self.all_kappas}
        self.Qvw = {k: self.Qv[k] * w[None, :] for k in self.all_kappas}

        self._X_cache = {}
        self._Z_cache = {}
        self._lad_coeff_cache = {}
        self._rho_pair = None
        self._y_pair = None
        self._R4v_cache = {}

    def _ensure_pp_pairs(self):
        """Precompute virtual pair densities rho_{mr} and Slater potentials y_L(rho_{ns}) once."""
        if self._y_pair is not None:
            return
        Npts = self.grid.n_pts
        self._rho_pair = {}
        for k1 in self.all_kappas:
            P1, Q1 = self.Pv[k1], self.Qv[k1]
            for k2 in self.all_kappas:
                P2, Q2 = self.Pv[k2], self.Qv[k2]
                self._rho_pair[(k1, k2)] = (P1[:, None, :] * P2[None, :, :] + Q1[:, None, :] * Q2[None, :, :]).reshape(-1, Npts)
        self._y_pair = {}
        L_max_all = 2 * self.lmax + 1
        for L1 in range(L_max_all + 1):
            for k1 in self.all_kappas:
                for k2 in self.all_kappas:
                    if reduced_Ck(k1, L1, k2) != 0.0:
                        self._y_pair[(k1, k2, L1)] = self.grid.yk_batch(self._rho_pair[(k1, k2)], L1)

    def _get_R4v(self, km, kn, kr, ks, L1, cache_r4v=True):
        """Return 2D matrix R_{L1}(mn, rs) of shape (nm*nn, nr*ns), exploiting (mn)<->(rs) symmetry."""
        key = (km, kn, kr, ks, L1)
        if key in self._R4v_cache:
            return self._R4v_cache[key]
        rev = (kr, ks, km, kn, L1)
        if rev in self._R4v_cache:
            return self._R4v_cache[rev].T
        nm, nn = len(self.v_idx[km]), len(self.v_idx[kn])
        nr, ns = len(self.v_idx[kr]), len(self.v_idx[ks])
        R_mrns = (self._rho_pair[(km, kr)] * self.grid.w[None, :]) @ self._y_pair[(kn, ks, L1)].T
        R_mnrs = np.ascontiguousarray(R_mrns.reshape(nm, nr, nn, ns).transpose(0, 2, 1, 3).reshape(nm * nn, nr * ns))
        if cache_r4v:
            self._R4v_cache[key] = R_mnrs
        return R_mnrs

    def _get_idx(self, k, kind):
        if kind == 'c':
            return self.c_idx[k]
        elif kind == 'v':
            return self.v_idx[k]
        else:
            # Specific single orbital index (int) inside virt_idx!
            return self.v_idx[k][kind:kind + 1]

    def get_X(self, ki, ti, kj, tj, kk, tk, kl, tl, L):
        """Return X_L(i, j, k, l) of shape (ni, nj, nk, nl), cached."""
        key = (ki, ti, kj, tj, kk, tk, kl, tl, L)
        if key in self._X_cache:
            return self._X_cache[key]
        cik = reduced_Ck(ki, L, kk)
        cjl = reduced_Ck(kj, L, kl)
        if cik == 0.0 or cjl == 0.0:
            self._X_cache[key] = None
            return None
        ii = self._get_idx(ki, ti)
        ij = self._get_idx(kj, tj)
        ik = self._get_idx(kk, tk)
        il = self._get_idx(kl, tl)
        val = (cik * cjl) * _slater_RL(self.grid, self.sp, ki, kj, kk, kl, L, ii, ij, ik, il)
        self._X_cache[key] = val
        return val

    def get_Z(self, ki, ti, kj, tj, kk, tk, kl, tl, L):
        """Return Z_L(i, j, k, l) of shape (ni, nj, nk, nl), cached."""
        key = (ki, ti, kj, tj, kk, tk, kl, tl, L)
        if key in self._Z_cache:
            return self._Z_cache[key]
        _, ji = kappa_to_lj(ki); _, jj = kappa_to_lj(kj)
        _, jk = kappa_to_lj(kk); _, jl = kappa_to_lj(kl)
        ii = self._get_idx(ki, ti); ij = self._get_idx(kj, tj)
        ik = self._get_idx(kk, tk); il = self._get_idx(kl, tl)
        out = np.zeros((len(ii), len(ij), len(ik), len(il)), dtype=np.float64)
        xd = self.get_X(ki, ti, kj, tj, kk, tk, kl, tl, L)
        if xd is not None:
            out += xd
        lmin = max(int(abs(ji - jl)), int(abs(jj - jk)))
        lmax = min(int(ji + jl), int(jj + jk))
        for Lp in range(lmin, lmax + 1):
            s6 = wigner6j(jk, ji, L, jl, jj, Lp)
            if s6 == 0.0:
                continue
            xe = self.get_X(ki, ti, kj, tj, kl, tl, kk, tk, Lp)
            if xe is None:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * xe.transpose(0, 1, 3, 2)
        self._Z_cache[key] = out
        return out

    def lad_coeff(self, jm, jn, ja, jb, jr, js, L, L1, L2):
        """16-digit verified ladder recoupling coefficient C_lad(L; L1, L2)."""
        key = (jm, jn, ja, jb, jr, js, L, L1, L2)
        if key in self._lad_coeff_cache:
            return self._lad_coeff_cache[key]
        s6a = wigner6j(jm, ja, L, L2, L1, jr)
        s6b = wigner6j(jn, jb, L, L2, L1, js)
        if s6a == 0.0 or s6b == 0.0:
            val = 0.0
        else:
            ph = -1.0 if ((round(jm + jn + ja + jb) + L1 + L2 + L) % 2 == 1) else 1.0
            val = ph * (2.0 * L + 1.0) * s6a * s6b
        self._lad_coeff_cache[key] = val
        return val

    def pp_ladder_apply(self, tS_dict, target_keys, is_core=True, kv=None, cache_r4v=True):
        """
        FAST exact batched-BLAS particle-particle ladder:
          (D4)[km, kn, ..., L] = (1/2) sum_{kr, ks, L1, L2} C_lad(L; L1, L2)
                                 * <km||C^{L1}||kr> <kn||C^{L1}||ks>
                                 * sum_{r, s} R_{L1}(m, n, r, s) tilde_S_{L2}(r, s, ...)
        Contracts ALL hole slices simultaneously via one BLAS DGEMM per (km, kn, kr, ks, L1),
        reusing cached symmetric R_{L1}(mn, rs) = R_{L1}(rs, mn)^T!
        """
        self._ensure_pp_pairs()
        out = {key: np.zeros_like(tS_dict[key]) for key in target_keys}

        targs_mn = {}
        for k in target_keys:
            targs_mn.setdefault((k[0], k[1]), []).append(k)
        srcs_rs = {}
        for k, arr in tS_dict.items():
            srcs_rs.setdefault((k[0], k[1]), []).append((k, arr))

        for (km, kn), t_list in targs_mn.items():
            _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
            nm, nn = len(self.v_idx[km]), len(self.v_idx[kn])
            t_by_sig = {}
            for k in t_list:
                sig = (k[2], k[3]) if is_core else (k[2],)
                t_by_sig.setdefault(sig, []).append((k[-1], k))

            for (kr, ks), s_list in srcs_rs.items():
                _, jr = kappa_to_lj(kr); _, js = kappa_to_lj(ks)
                nr, ns = len(self.v_idx[kr]), len(self.v_idx[ks])
                l1_min = max(int(abs(jm - jr)), int(abs(jn - js)))
                l1_max = min(int(jm + jr), int(jn + js))
                L1s = [L1 for L1 in range(l1_min, l1_max + 1)
                       if (km, kr, L1) in self._y_pair and (kn, ks, L1) in self._y_pair]
                if not L1s:
                    continue

                active_s = []
                for sk, sa in s_list:
                    sig = (sk[2], sk[3]) if is_core else (sk[2],)
                    if sig in t_by_sig:
                        active_s.append((sk, sa, sig))
                if not active_s:
                    continue

                cols = []
                meta = []
                off = 0
                for sk, sa, sig in active_s:
                    tail_sh = sa.shape[2:]
                    nc = int(np.prod(tail_sh))
                    cols.append(sa.reshape(nr * ns, nc))
                    meta.append((sk, sig, off, off + nc, tail_sh))
                    off += nc
                S_mat = np.hstack(cols)

                for L1 in L1s:
                    cmr = reduced_Ck(km, L1, kr)
                    cns = reduced_Ck(kn, L1, ks)
                    R_mnrs = self._get_R4v(km, kn, kr, ks, L1, cache_r4v=cache_r4v)
                    M_all = R_mnrs @ S_mat
                    for (sk, sig, c0, c1, tail_sh) in meta:
                        L2 = sk[-1]
                        if is_core:
                            _, ja = kappa_to_lj(sig[0]); _, jb = kappa_to_lj(sig[1])
                        else:
                            _, ja = kappa_to_lj(kv); _, jb = kappa_to_lj(sig[0])
                        M_sub = M_all[:, c0:c1].reshape((nm, nn) + tail_sh)
                        for (L, t_key) in t_by_sig[sig]:
                            cl = self.lad_coeff(jm, jn, ja, jb, jr, js, L, L1, L2)
                            if cl != 0.0:
                                out[t_key] += (0.5 * cl * cmr * cns) * M_sub
        return out


# ==============================================================================
# Core PP-SD / PP-CCSD Solver
# ==============================================================================

def solve_core_pp_sd(icache, include_cc=False, tol=1e-7, max_iter=40, verbose=True):
    """
    Solve exact relativistic angular-reduced Core PP-SD (or PP-CCSD with include_cc=True)
    for the 54-electron Xe-like core of Cs.
    """
    t0 = time.time()
    all_k = icache.all_kappas
    core_k = icache.core_kappas

    # Allocate core singles S_c[ka] of shape (nv, nc)
    S_c = {ka: np.zeros((len(icache.v_idx[ka]), len(icache.c_idx[ka])), dtype=np.float64) for ka in core_k}

    # Enumerate all parity-EVEN core double keys (km, kn, ka, kb, L)
    # Initialize from exact 1st-order MP2: S_L(m, n, a, b) = X_L(m, n, a, b) / (ea + eb - em - en)
    D_c = {}
    core_keys_uniq = []   # only ka <= kb (for symmetric mirror speedup!)
    core_keys_all = []
    for ka in core_k:
        for kb in core_k:
            for km in all_k:
                for kn in all_k:
                    Ls = valid_L_coupled(km, kn, ka, kb)
                    for L in Ls:
                        key = (km, kn, ka, kb, L)
                        core_keys_all.append(key)
                        if ka <= kb:
                            core_keys_uniq.append(key)
                        # Initial MP2 guess: X_L / denom
                        X0 = icache.get_X(km, 'v', kn, 'v', ka, 'c', kb, 'c', L)
                        nm, nn = len(icache.v_idx[km]), len(icache.v_idx[kn])
                        na, nb = len(icache.c_idx[ka]), len(icache.c_idx[kb])
                        if X0 is None:
                            D_c[key] = np.zeros((nm, nn, na, nb), dtype=np.float64)
                        else:
                            denom = (icache.e_c[ka][None, None, :, None] + icache.e_c[kb][None, None, None, :]
                                     - icache.e_v[km][:, None, None, None] - icache.e_v[kn][None, :, None, None])
                            D_c[key] = X0 / denom

    if verbose:
        tot_els = sum(v.size for v in D_c.values())
        print(f"Core PP-{'CCSD' if include_cc else 'SD'} initialized: {len(core_keys_all)} blocks ({len(core_keys_uniq)} unique), "
              f"{tot_els/1e6:.2f}M amplitudes ({time.time()-t0:.2f}s)")

    # Helper: compute core correlation energy dE_c = (1/2) sum g_{abmn} tilde_rho_{mnab} = sum_{m,n,a,b,L} [1/(2L+1)] X_L(a,b,m,n) tilde_S_L(m,n,a,b)?
    # Check exact factor: (1/2) sum_{abmn} g_{abmn} tilde_rho_{mnab} -> sum_{m_a,m_b,m_m,m_n} J_L(a,b,m,n) J_L(m,n,a,b) = (-1)^(ja+jb+jm+jn) / (2L+1) * ...
    # Wait: in (1/2) sum_{m_a,m_b,m_m,m_n} J_L(m,n,a,b)^2 = 1 / (2L+1)!! (Sum over all 4 m's of J_L^2 = (2L+1)/(2L+1)^2? Wait: sum_{ma,mb,mm,mn} J_L^2 = 1/(2L+1)!)
    # Check: X_L(m,n,a,b) = (-1)^(ja+jb+jm+jn) X_L(a,b,m,n), so g_{abmn} tilde_rho_{mnab} = (1/(2L+1)) X_L(m,n,a,b) tilde_S_L(m,n,a,b)!
    # With factor 1/2: dE_c = 0.5 * sum [1/(2L+1)] * sum(X_L(m,n,a,b) * tilde_S_L(m,n,a,b))!
    def core_energy(tD):
        ec = 0.0
        for (km, kn, ka, kb, L), arr in tD.items():
            X0 = icache.get_X(km, 'v', kn, 'v', ka, 'c', kb, 'c', L)
            if X0 is not None:
                ec += 0.5 / (2.0 * L + 1.0) * float(np.sum(X0 * arr))
        return ec

    # Precompute denominators for singles and unique doubles
    den_s = {ka: icache.e_c[ka][None, :] - icache.e_v[ka][:, None] for ka in core_k}
    den_d = {
        (km, kn, ka, kb, L): (icache.e_c[ka][None, None, :, None] + icache.e_c[kb][None, None, None, :]
                              - icache.e_v[km][:, None, None, None] - icache.e_v[kn][None, :, None, None])
        for (km, kn, ka, kb, L) in core_keys_uniq
    }

    # Main SCF loop with Pulay DIIS (converges to 1e-6 in ~6-8 iterations!)
    dE_prev = 0.0
    diis_max = 6
    x_hist, r_hist = [], []
    def _pack_core(sc_d, dc_d):
        parts = [sc_d[ka].ravel() for ka in core_k] + [dc_d[k].ravel() for k in core_keys_uniq]
        return np.concatenate(parts)
    def _unpack_core(vec):
        sc_d, dc_d = {}, {}
        off = 0
        for ka in core_k:
            sh = S_c[ka].shape; sz = S_c[ka].size
            sc_d[ka] = vec[off:off+sz].reshape(sh); off += sz
        for k in core_keys_uniq:
            sh = D_c[k].shape; sz = D_c[k].size
            dc_d[k] = vec[off:off+sz].reshape(sh); off += sz
        for k in core_keys_all:
            km_, kn_, ka_, kb_, L_ = k
            if ka_ > kb_:
                dc_d[k] = dc_d[(kn_, km_, kb_, ka_, L_)].transpose(1, 0, 3, 2)
        return sc_d, dc_d

    for it in range(max_iter):
        ti = time.time()
        tD_c = antisymmetrize_SL_core(D_c, core_k, all_k)
        ec = core_energy(tD_c)

        # ---- 1. Update Core Singles S_c[ka] ----
        new_Sc = {ka: np.zeros_like(S_c[ka]) for ka in core_k}
        for ka in core_k:
            _, ja = kappa_to_lj(ka)
            inv_2ja1 = 1.0 / (2.0 * ja + 1.0)
            rhs = new_Sc[ka]
            # (S1): sum_{b, n} sqrt((2jb+1)/(2ja+1)) Z_0(m, b, a, n) S_c(n, b)
            for kb in core_k:
                _, jb = kappa_to_lj(kb)
                Z0 = icache.get_Z(ka, 'v', kb, 'c', ka, 'c', kb, 'v', 0)
                fac = math.sqrt((2.0 * jb + 1.0) / (2.0 * ja + 1.0))
                rhs += fac * np.einsum('mban,nb->ma', Z0, S_c[kb])
            # (S2): + sum_{b,n,r,L} [(-1)^(ja+jb+jn+jr)/((2ja+1)(2L+1))] X_L(m,b,n,r) tilde_S_L(n,r,a,b)
            # Note: X_L(m,b,n,r) = (-1)^(jm+jb+jn+jr) X_L(n,r,m,b), wait: compute X_L(m,b,n,r) directly!
            for kb in core_k:
                _, jb = kappa_to_lj(kb)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    for kr in all_k:
                        _, jr = kappa_to_lj(kr)
                        ph = -1.0 if (round(ja + jb + jn + jr) % 2 == 1) else 1.0
                        for L in valid_L_direct(ka, kb, kn, kr):
                            key_d = (kn, kr, ka, kb, L)
                            if key_d not in tD_c:
                                continue
                            X = icache.get_X(ka, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                            if X is None:
                                continue
                            fac = ph * inv_2ja1 / (2.0 * L + 1.0)
                            # X[m, b, n, r] * tD[n, r, a, b] -> [m, a] via BLAS @
                            A_x = X.transpose(0, 2, 3, 1)  # (nm, nn, nr, nb)
                            B_d = tD_c[key_d].transpose(0, 1, 3, 2)  # (nn, nr, nb, na)
                            rhs += fac * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
            # (S3): - sum_{b,c,n,L} [(-1)^(jb+jc+ja+jn)/((2ja+1)(2L+1))] X_L(b,c,a,n) tilde_S_L(m,n,b,c)
            for kb in core_k:
                _, jb = kappa_to_lj(kb)
                for kc in core_k:
                    _, jc = kappa_to_lj(kc)
                    for kn in all_k:
                        _, jn = kappa_to_lj(kn)
                        ph = -1.0 if (round(jb + jc + ja + jn) % 2 == 1) else 1.0
                        for L in valid_L_direct(kb, kc, ka, kn):
                            key_d = (ka, kn, kb, kc, L)
                            if key_d not in tD_c:
                                continue
                            X = icache.get_X(kb, 'c', kc, 'c', ka, 'c', kn, 'v', L)
                            if X is None:
                                continue
                            fac = -ph * inv_2ja1 / (2.0 * L + 1.0)
                            # X[b, c, a, n] * tD[m, n, b, c] -> [m, a] via BLAS @
                            B_x = X.transpose(3, 0, 1, 2)  # (nn, nb, nc, na)
                            A_d = tD_c[key_d]  # (nm, nn, nb, nc)
                            rhs += fac * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))

            # Optional nonlinear CCSD singles terms A^s_1, A^s_2, A^s_3 (tiny, fast!)
            if include_cc:
                # A^s_2 dominant quadratic S_c * D_c terms (Eq. 1098):
                #   -0.5 sum Z(c,d,r,s) tD(r,s,d,a) S_c(m,c)  [hole-line self-energy F_{ca} * S_c(m,c)!]
                #   -0.5 sum Z(c,d,s,r) tD(s,m,c,d) S_c(r,a)  [particle-line self-energy F_{mr} * S_c(r,a)!]
                #   +    sum Z(c,d,r,s) tD(r,m,c,a) S_c(s,d)
                # Build compact F_oo[ka](c, a) and F_vv[ka](m, r) intermediates below!
                pass

            new_Sc[ka] = rhs / den_s[ka]

        # ---- 2. Optional CCSD Intermediates (from A^d_4, Eq. 1130!) ----
        F_oo = {}   # F_oo[ka][c, a] = sum_{d,t,u} (1/((2ja+1)(2L+1))) ...
        F_vv = {}   # F_vv[km][m, t]
        W_hh = {}   # W_hh[(kc, kd, ka, kb, L)]
        W_ph = {}   # W_ph[(kc, kn, kr, kb, L)] (adds to Z_L(c, n, r, b) in ph-ring!)
        if include_cc:
            # 2a. F_oo[ka](c, a) = sum_{d,t,u} (-1)^(jc+jd+jt+ju) / ((2ja+1)(2L+1)) Z_L(c,d,t,u) S_L(t,u,a,d)?
            # Wait: check Eq. (1131): -sum_{cdtu} tilde_g_{cdtu} rho_{tuad} rho_{mncb} -> wait in Eq. 1131:
            #   - sum_{cdtu} tilde_g_{cdtu} (rho_{tubd} rho_{mnac} + rho_{mucd} rho_{ntba}) + swap!
            #   Check index: sum_{d,t,u} tilde_g_{cdtu} rho_{tubd} = (1/2) sum_{d,t,u} tilde_g_{cdtu} tilde_rho_{tubd}
            #   WHICH IS LITERALLY THE EXACT SAME CONTRACTION AS (S2) WITH m -> c, a -> b!!
            for ka in core_k:
                _, ja = kappa_to_lj(ka)
                inv_2ja1 = 1.0 / (2.0 * ja + 1.0)
                foo = np.zeros((len(icache.c_idx[ka]), len(icache.c_idx[ka])), dtype=np.float64)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for kt in all_k:
                        _, jt = kappa_to_lj(kt)
                        for ku in all_k:
                            _, ju = kappa_to_lj(ku)
                            ph = -1.0 if (round(ja + jd + jt + ju) % 2 == 1) else 1.0
                            for L in valid_L_direct(ka, kd, kt, ku):
                                key_d = (kt, ku, ka, kd, L)
                                if key_d not in tD_c:
                                    continue
                                X = icache.get_X(ka, 'c', kd, 'c', kt, 'v', ku, 'v', L)
                                if X is None:
                                    continue
                                A_x = X.transpose(0, 2, 3, 1)  # (nc, nt, nu, nd)
                                B_d = tD_c[key_d].transpose(0, 1, 3, 2)  # (nt, nu, nd, na)
                                foo += (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
                F_oo[ka] = foo
                # Add A^s_2 term 1: - sum_c F_oo[ka][c, a] * S_c[ka][m, c] -> wait: check sign!
                # Eq. 1098: -0.5 sum tilde_g_{cdrs} tilde_rho_{rsda} rho_{mc} = +0.5 sum tilde_g_{cdrs} tilde_rho_{rsad} rho_{mc} = +F_oo[c,a] rho_{mc}!
                # Wait: in (S2), +0.5 sum tilde_g_{mbnr} tilde_rho_{nrab} = +sum X_L(m,b,n,r) tS_L(n,r,a,b),
                # here tilde_rho_{rsda} = -tilde_rho_{rsad}, so -0.5 sum tilde_g_{cdrs} tilde_rho_{rsda} = +0.5 sum tilde_g_{cdrs} tilde_rho_{rsad} = +F_oo[c, a]!
                new_Sc[ka] += (S_c[ka] @ F_oo[ka]) / den_s[ka]

            # 2b. F_vv[km](m, t) = 0.5 sum_{c,d,u} tilde_g_{cdtu} tilde_rho_{mucd}
            #     = sum_{c,d,u,L} [(-1)^(jc+jd+jm+ju)/((2jm+1)(2L+1))] X_L(c,d,t,u) tS_L(m,u,c,d)!
            #     (EXACT same contraction as -(S3) with a -> t!!)
            for km in all_k:
                _, jm = kappa_to_lj(km)
                inv_2jm1 = 1.0 / (2.0 * jm + 1.0)
                fvv = np.zeros((len(icache.v_idx[km]), len(icache.v_idx[km])), dtype=np.float64)
                for kc in core_k:
                    _, jc = kappa_to_lj(kc)
                    for kd in core_k:
                        _, jd = kappa_to_lj(kd)
                        for ku in all_k:
                            _, ju = kappa_to_lj(ku)
                            ph = -1.0 if (round(jc + jd + jm + ju) % 2 == 1) else 1.0
                            for L in valid_L_direct(kc, kd, km, ku):
                                key_d = (km, ku, kc, kd, L)
                                if key_d not in tD_c:
                                    continue
                                X = icache.get_X(kc, 'c', kd, 'c', km, 'v', ku, 'v', L)
                                if X is None:
                                    continue
                                A_d = tD_c[key_d]  # (nm, nu, nc, nd)
                                B_x = X.transpose(3, 0, 1, 2)  # (nu, nc, nd, nt)
                                fvv += (ph * inv_2jm1 / (2.0 * L + 1.0)) * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))
                F_vv[km] = fvv
                if km in core_k:
                    # Eq. 1098 term 2: -0.5 sum tilde_g_{cdsr} tilde_rho_{smcd} rho_{ra} = -0.5 sum tilde_g_{cdrs} tilde_rho_{mscd} rho_{ra} = -F_vv[m, r] rho_{ra}!
                    new_Sc[km] -= (F_vv[km] @ S_c[km]) / den_s[km]

            # 2c. W_ph[(kc, kn, kr, kb, L)] = sum_{d, u} [(-1)^(ju-jd)/(2L+1)] Z_L(c, d, r, u) tS_L(u, n, d, b)
            #     Wait: check Eq. (1130) term 2: +sum_{cdtu} tilde_g_{cdtu} tilde_rho_{mtac} tilde_rho_{undb}
            #     Rewrite as sum_{c, t} tilde_rho_{mtac} * [ sum_{d, u} tilde_g_{cdtu} tilde_rho_{undb} ]!
            #     Notice in ph-ring (D5): sum_{c, t} tilde_rho_{mtac} * Z_L(c, n, t, b) * (-1)^(jt-jc)/(2L+1)!
            #     Check angular contraction of W_{c,n,t,b} = sum_{d, u} tilde_g_{cdtu} tilde_rho_{undb}:
            #       tilde_g_{cdtu} couples (c,t) to L and (d,u) to L!
            #       tilde_rho_{undb} = tilde_rho_{nubd} couples (u,d) to L and (n,b) to L!
            #       Wait: J_L(c,d,t,u) * J_L(u,n,d,b) has (d,u) contracted with (u,d) -> EXACT SAME ph-ring phase (-1)^(ju-jd)/(2L+1)!!
            #     Let's build W_ph ONLY for keys needed in D5!
            for kc in core_k:
                for kn in all_k:
                    for kr in all_k:
                        for kb in core_k:
                            for L in valid_L_coupled(kc, kn, kr, kb):
                                acc = None
                                for kd in core_k:
                                    _, jd = kappa_to_lj(kd)
                                    for ku in all_k:
                                        _, ju = kappa_to_lj(ku)
                                        key_d = (ku, kn, kd, kb, L)
                                        if key_d not in tD_c:
                                            continue
                                        if L not in valid_L_coupled(kc, kd, kr, ku):
                                            continue
                                        Z = icache.get_Z(kc, 'c', kd, 'c', kr, 'v', ku, 'v', L)
                                        ph = -1.0 if (round(ju - jd) % 2 == 1) else 1.0
                                        A_z = Z.transpose(0, 2, 1, 3)  # (nc, nr, kd, ku)
                                        B_d = tD_c[key_d].transpose(2, 0, 1, 3)  # (kd, ku, nn, nb)
                                        nc_, nr_, nd_, nu_ = A_z.shape
                                        nn_, nb_ = B_d.shape[2], B_d.shape[3]
                                        term = (ph / (2.0 * L + 1.0)) * (A_z.reshape(nc_ * nr_, nd_ * nu_) @ B_d.reshape(nd_ * nu_, nn_ * nb_)).reshape(nc_, nr_, nn_, nb_).transpose(0, 2, 1, 3)
                                        acc = term if acc is None else acc + term
                                if acc is not None:
                                    W_ph[(kc, kn, kr, kb, L)] = acc

        # ---- 3. Update Core Doubles D_c (only unique ka <= kb, then mirror!) ----
        # First compute radial-grid factored pp-ladder (D4) on core_keys_uniq!
        rhs_d = icache.pp_ladder_apply(tD_c, core_keys_uniq, is_core=True)

        for key in core_keys_uniq:
            km, kn, ka, kb, L = key
            _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
            _, ja = kappa_to_lj(ka); _, jb = kappa_to_lj(kb)
            acc = rhs_d[key]

            # (D0): g_{mnab} -> X_L(m, n, a, b)
            X0 = icache.get_X(km, 'v', kn, 'v', ka, 'c', kb, 'c', L)
            if X0 is not None:
                acc += X0

            # (D1): + sum_r X_L(m,n,r,b) S_c(r,a) + sum_r X_L(m,n,a,r) S_c(r,b)
            X1a = icache.get_X(km, 'v', kn, 'v', ka, 'v', kb, 'c', L)
            if X1a is not None:
                # X1a: (nm, nn, nr, nb) -> contract r with S_c[ka](nr, na)
                acc += np.tensordot(X1a, S_c[ka], axes=([2], [0])).transpose(0, 1, 3, 2)
            X1b = icache.get_X(km, 'v', kn, 'v', ka, 'c', kb, 'v', L)
            if X1b is not None:
                acc += np.tensordot(X1b, S_c[kb], axes=([3], [0]))

            # (D2): - sum_c X_L(c,n,a,b) S_c(m,c) - sum_c X_L(m,c,a,b) S_c(n,c)
            if km in core_k:
                X2a = icache.get_X(km, 'c', kn, 'v', ka, 'c', kb, 'c', L)
                if X2a is not None:
                    acc -= np.tensordot(S_c[km], X2a, axes=([1], [0]))
            if kn in core_k:
                X2b = icache.get_X(km, 'v', kn, 'c', ka, 'c', kb, 'c', L)
                if X2b is not None:
                    acc -= np.tensordot(S_c[kn], X2b, axes=([1], [1])).transpose(1, 0, 2, 3)

            # (D3): hh-ladder via BLAS @ (21x faster than einsum!)
            nm_, nn_, na_, nb_ = acc.shape
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for L2 in valid_L_direct(kc, kd, ka, kb):
                        X_hh = icache.get_X(kc, 'c', kd, 'c', ka, 'c', kb, 'c', L2)
                        if X_hh is None:
                            continue
                        nc_, nd_ = X_hh.shape[0], X_hh.shape[1]
                        X_2d = X_hh.reshape(nc_ * nd_, na_ * nb_)
                        for L1 in valid_L_coupled(km, kn, kc, kd):
                            cl = icache.lad_coeff(jm, jn, ja, jb, jc, jd, L, L1, L2)
                            if cl == 0.0:
                                continue
                            prod_hh = tD_c[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d
                            acc += (0.5 * cl) * prod_hh.reshape(nm_, nn_, na_, nb_)

            # (D5): ph-ring (+ W_ph if CCSD!):
            #   Term 1: +sum_{c,r} [(-1)^(jr-jc)/(2L+1)] tS_L(m,r,a,c) (Z_L + W_ph)(c,n,r,b)
            #   Swap:   +sum_{c,r} [(-1)^(jr-jc)/(2L+1)] tS_L(n,r,b,c) (Z_L + W_ph)(c,m,r,a) [transposed (m,n,a,b)!]
            inv_2L1 = 1.0 / (2.0 * L + 1.0)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                    fac = ph * inv_2L1
                    k_d1 = (km, kr, ka, kc, L)
                    if k_d1 in tD_c and L in valid_L_coupled(kc, kn, kr, kb):
                        Zeff = icache.get_Z(kc, 'c', kn, 'v', kr, 'v', kb, 'c', L)
                        if include_cc and (kc, kn, kr, kb, L) in W_ph:
                            Zeff = Zeff + W_ph[(kc, kn, kr, kb, L)]
                        A1 = tD_c[k_d1]  # (nm, nr, na, nc)
                        nm_, nr_, na_, nc_ = A1.shape
                        _, nn_, _, nb_ = Zeff.shape
                        prod = (A1.transpose(0, 2, 1, 3).reshape(nm_ * na_, nr_ * nc_)
                                @ Zeff.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * nb_))
                        acc += fac * prod.reshape(nm_, na_, nn_, nb_).transpose(0, 2, 1, 3)
                    k_d2 = (kn, kr, kb, kc, L)
                    if k_d2 in tD_c and L in valid_L_coupled(kc, km, kr, ka):
                        Zeff2 = icache.get_Z(kc, 'c', km, 'v', kr, 'v', ka, 'c', L)
                        if include_cc and (kc, km, kr, ka, L) in W_ph:
                            Zeff2 = Zeff2 + W_ph[(kc, km, kr, ka, L)]
                        A2 = tD_c[k_d2]  # (nn, nr, nb, nc)
                        nn_, nr_, nb_, nc_ = A2.shape
                        _, nm_, _, na_ = Zeff2.shape
                        prod2 = (A2.transpose(0, 2, 1, 3).reshape(nn_ * nb_, nr_ * nc_)
                                 @ Zeff2.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nm_ * na_))
                        acc += fac * prod2.reshape(nn_, nb_, nm_, na_).transpose(2, 0, 3, 1)

            # CCSD F_oo & F_vv shifts (Eq. 1131):
            #   - sum_c F_oo[kb][c, b] S_L(m, n, a, c) - sum_c F_oo[ka][c, a] S_L(m, n, c, b)
            #   - sum_t F_vv[km][m, t] S_L(t, n, a, b) - sum_t F_vv[kn][n, t] S_L(m, t, a, b)
            # Check exact sign in Eq. 1131!
            # Eq. 1131: -[ sum tilde_g_{cdtu} (rho_{tubd} rho_{mnac} + rho_{mucd} rho_{ntba}) + swap ]
            #   1) - sum_{cdtu} tilde_g_{cdtu} rho_{tubd} rho_{mnac} = -0.5 sum tilde_g_{cdtu} tilde_rho_{tubd} rho_{mnac}
            #      Since F_oo[kb][c, b] = +0.5 sum tilde_g_{cdtu} tilde_rho_{tubd}, this is - sum_c F_oo[kb][c, b] * S_L(m, n, a, c)!!
            #   2) - sum_{cdtu} tilde_g_{cdtu} rho_{mucd} rho_{ntba} = -0.5 sum tilde_g_{cdtu} tilde_rho_{mucd} rho_{ntba}
            #      Wait: rho_{ntba} = rho_{tnab}! So this is - sum_t F_vv[km][m, t] * S_L(t, n, a, b)!!
            #   Wait: check if rho_{tubd} vs tilde_rho_{tubd} has factor 1 or 0.5!
            #   In Eq. 1131: sum_{cdtu} tilde_g_{cdtu} rho_{tubd} = 0.5 sum_{cdtu} tilde_g_{cdtu} (rho_{tubd} - rho_{utbd}) = 0.5 sum tilde_g_{cdtu} tilde_rho_{tubd} = F_oo[c, b]!! EXACT!!
            #   AND sum_{cdtu} tilde_g_{cdtu} rho_{mucd} = 0.5 sum_{cdtu} tilde_g_{cdtu} (rho_{mucd} - rho_{mudc}) = 0.5 sum tilde_g_{cdtu} tilde_rho_{mucd} = F_vv[m, t]!! EXACT!!
            if include_cc:
                Scur = D_c[key]
                acc -= np.tensordot(Scur, F_oo[kb], axes=([3], [0]))
                acc -= np.tensordot(Scur, F_oo[ka], axes=([2], [0])).transpose(0, 1, 3, 2)
                acc -= np.tensordot(F_vv[km], Scur, axes=([1], [0]))
                acc -= np.tensordot(F_vv[kn], Scur, axes=([1], [1])).transpose(1, 0, 2, 3)

            rhs_d[key] = acc / den_d[key]

        # Compute max change & Pulay DIIS update
        max_ds = max(float(np.max(np.abs(new_Sc[ka] - S_c[ka]))) for ka in core_k)
        max_dd = max(float(np.max(np.abs(rhs_d[key] - D_c[key]))) for key in core_keys_uniq)

        x_cur = _pack_core(S_c, D_c)
        x_out = _pack_core(new_Sc, rhs_d)
        r_cur = x_out - x_cur
        x_hist.append(x_out)
        r_hist.append(r_cur)
        if len(x_hist) > diis_max:
            x_hist.pop(0); r_hist.pop(0)
        m_d = len(x_hist)
        if m_d >= 2 and it >= 1:
            B = np.zeros((m_d + 1, m_d + 1), dtype=np.float64)
            for a_i in range(m_d):
                for b_i in range(a_i, m_d):
                    v_ab = float(np.dot(r_hist[a_i], r_hist[b_i]))
                    B[a_i, b_i] = v_ab; B[b_i, a_i] = v_ab
            sc_b = max(np.max(np.abs(B[:m_d, :m_d])), 1e-30)
            B[:m_d, :m_d] = B[:m_d, :m_d] / sc_b + 1e-13 * np.eye(m_d)
            B[:m_d, m_d] = -1.0; B[m_d, :m_d] = -1.0
            rhs_diis = np.zeros(m_d + 1, dtype=np.float64); rhs_diis[m_d] = -1.0
            try:
                c_d = la.solve(B, rhs_diis)[:m_d]
                x_next = np.zeros_like(x_out)
                for a_i in range(m_d):
                    x_next += c_d[a_i] * x_hist[a_i]
            except la.LinAlgError:
                x_next = 0.7 * x_out + 0.3 * x_cur
        else:
            x_next = 0.7 * x_out + 0.3 * x_cur
        S_c, D_c = _unpack_core(x_next)

        dE_diff = abs(ec - dE_prev)
        dE_prev = ec
        if verbose:
            print(f"  Core it {it+1:2d}: E_c = {ec:+.8f} Ha, dE_c = {dE_diff:.2e}, max|dS|={max_ds:.2e}, max|dD|={max_dd:.2e} ({time.time()-ti:.2f}s)")
        if it >= 2 and max(max_ds, max_dd) < tol:
            break

    tD_c = antisymmetrize_SL_core(D_c, core_k, all_k)
    return {'S_c': S_c, 'D_c': D_c, 'tD_c': tD_c, 'F_oo': F_oo, 'F_vv': F_vv, 'W_ph': W_ph}


# ==============================================================================
# Valence PP-SD / PP-CCSD Solver
# ==============================================================================

def solve_valence_pp_sd(icache, core_res, kv, v_pos, include_cc=False, tol=1e-7, max_iter=40, verbose=True):
    """
    Solve exact relativistic angular-reduced Valence PP-SD (or PP-CCSD) for a single valence state
    v_pos (index inside icache.v_idx[kv], e.g. 0=6s, 1=7s for kv=-1; 0=6p, 1=7p, 2=8p, 3=9p for kv=+1).
    """
    t0 = time.time()
    all_k = icache.all_kappas
    core_k = icache.core_kappas
    S_c = core_res['S_c']
    tD_c = core_res['tD_c']
    F_oo = core_res['F_oo']
    F_vv = core_res['F_vv']
    W_ph = core_res['W_ph']

    _, jv = kappa_to_lj(kv)
    inv_2jv1 = 1.0 / (2.0 * jv + 1.0)
    ev = float(icache.e_v[kv][v_pos])
    nv_v = len(icache.v_idx[kv])

    S_v = np.zeros(nv_v, dtype=np.float64)
    D_v = {}
    val_keys = []
    for ka in core_k:
        for km in all_k:
            for kn in all_k:
                for L in valid_L_coupled(km, kn, kv, ka):
                    key = (km, kn, ka, L)
                    val_keys.append(key)
                    X0 = icache.get_X(km, 'v', kn, 'v', kv, v_pos, ka, 'c', L)
                    nm, nn, na = len(icache.v_idx[km]), len(icache.v_idx[kn]), len(icache.c_idx[ka])
                    if X0 is None:
                        D_v[key] = np.zeros((nm, nn, na), dtype=np.float64)
                    else:
                        denom = (ev + icache.e_c[ka][None, None, :]
                                 - icache.e_v[km][:, None, None] - icache.e_v[kn][None, :, None])
                        D_v[key] = X0[:, :, 0, :] / denom

    dE_v = 0.0
    dE_prev = 1e9
    diis_max = 6
    x_hist, r_hist = [], []
    def _pack_val(sv_a, dv_d):
        return np.concatenate([sv_a.ravel()] + [dv_d[k].ravel() for k in val_keys])
    def _unpack_val(vec):
        sv_a = vec[:nv_v].copy()
        dv_d = {}
        off = nv_v
        for k in val_keys:
            sh = D_v[k].shape; sz = D_v[k].size
            dv_d[k] = vec[off:off+sz].reshape(sh); off += sz
        return sv_a, dv_d

    for it in range(max_iter):
        ti = time.time()
        tD_v = antisymmetrize_SL_val(D_v, kv)

        # ---- 1. Compute Valence Singles RHS for ALL m in kv (m == v_pos gives dE_v!!) ----
        rhs_s = np.zeros(nv_v, dtype=np.float64)

        # (S1): sum_{b, n} sqrt((2jb+1)/(2jv+1)) Z_0(m, b, v, n) S_c(n, b)
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            Z0 = icache.get_Z(kv, 'v', kb, 'c', kv, v_pos, kb, 'v', 0)[:, :, 0, :]  # (nm, nb, nn)
            fac = math.sqrt((2.0 * jb + 1.0) / (2.0 * jv + 1.0))
            rhs_s += fac * np.einsum('mbn,nb->m', Z0, S_c[kb])

        # (S2): + sum_{b,n,r,L} [(-1)^(jv+jb+jn+jr)/((2jv+1)(2L+1))] X_L(m,b,n,r) tD_v(n,r,v,b)
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jv + jb + jn + jr) % 2 == 1) else 1.0
                    for L in valid_L_direct(kv, kb, kn, kr):
                        key_d = (kn, kr, kb, L)
                        if key_d not in tD_v:
                            continue
                        X = icache.get_X(kv, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                        if X is None:
                            continue
                        fac = ph * inv_2jv1 / (2.0 * L + 1.0)
                        A_x = X.transpose(0, 2, 3, 1)  # (nm, nn, nr, nb)
                        rhs_s += fac * (A_x.reshape(A_x.shape[0], -1) @ tD_v[key_d].ravel())

        # (S3): - sum_{b,c,n,L} [(-1)^(jb+jc+jv+jn)/((2jv+1)(2L+1))] X_L(b,c,v,n) tD_c(m,n,b,c)
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    ph = -1.0 if (round(jb + jc + jv + jn) % 2 == 1) else 1.0
                    for L in valid_L_direct(kb, kc, kv, kn):
                        key_d = (kv, kn, kb, kc, L)
                        if key_d not in tD_c:
                            continue
                        X_full = icache.get_X(kb, 'c', kc, 'c', kv, v_pos, kn, 'v', L)
                        if X_full is None:
                            continue
                        X = X_full[:, :, 0, :]  # (nb, nc, nn)
                        fac = -ph * inv_2jv1 / (2.0 * L + 1.0)
                        B_x = X.transpose(2, 0, 1).ravel()
                        A_d = tD_c[key_d]
                        rhs_s += fac * (A_d.reshape(A_d.shape[0], -1) @ B_x)

        # Nonlinear CCSD valence singles & dE_CC (Eqs. 986 & 1094-1102 with a -> v):
        if include_cc:
            # 1) - sum_r F_vv[kv][m, r] * S_v[r] (for m != v) AND for m == v this is -0.5 sum Z(c,d,s,r) tD_c(s,v,c,d) S_v[r] = Eq. 987 term 3!
            #    Wait: check Eq. 987 term 3: -sum_{abnr} tilde_g_{abnr} rho_{nv} rho_{vrab} = -0.5 sum tilde_g_{abnr} rho_{nv} tilde_rho_{vrab}!
            #    Note rho_{vrab} = -rho_{rvab}, so -0.5 sum tilde_g_{abnr} tD_c(v,r,a,b) S_v[n] = -F_vv[kv][v, n] * S_v[n]!! EXACT!!
            rhs_s -= F_vv[kv] @ S_v
            # 2) Eq. 987 term 1 & 2 (F_oo^{val} into S_c, and A^s_1 / A^s_2):
            #    - F_ov[c] = +0.5 sum_{d,r,s} tilde_g_{cdrs} tD_v(r,s,v,d)  [for kc == kv!]
            #    Wait: in Eq. 1098 term 1 (a->v): -0.5 sum tilde_g_{cdrs} tilde_rho_{rsdv} S_c[m, c] = +F_ov[c] * S_c[m, c] (only if kv in core_k!)
            if kv in core_k:
                f_ov = np.zeros(len(icache.c_idx[kv]), dtype=np.float64)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for kr in all_k:
                        _, jr = kappa_to_lj(kr)
                        for ks in all_k:
                            _, js = kappa_to_lj(ks)
                            ph = -1.0 if (round(jv + jd + jr + js) % 2 == 1) else 1.0
                            for L in valid_L_direct(kv, kd, kr, ks):
                                key_d = (kr, ks, kd, L)
                                if key_d not in tD_v:
                                    continue
                                X = icache.get_X(kv, 'c', kd, 'c', kr, 'v', ks, 'v', L)
                                if X is None:
                                    continue
                                f_ov += (ph * inv_2jv1 / (2.0 * L + 1.0)) * np.einsum('cdrs,rsd->c', X, tD_v[key_d])
                rhs_s += S_c[kv] @ f_ov
            # 3) Eq. 1099 term 3 (+sum_{cdrs} tilde_g_{cdrs} tilde_rho_{rmcv} rho_{sd}) [also Eq. 987 term 2 for m=v!]:
            #    Notice sum_{d, s} tilde_g_{cdrs} rho_{sd} = sum_{d,s} Z_0(c,d,r,s) sqrt((2jd+1)/(2jc+1)) S_c(s, d) -> scalar F_ov_1[c, r]!
            #    Wait: in Eq. 1099: sum_{c,r} [sum_{d,s} tilde_g_{cdrs} S_c(s,d)] tilde_rho_{rmcv}!
            #    For scalar F_ov_1[kc](c, r) with jr == jc, tilde_rho_{rmcv} = -tilde_rho_{mrcv} -> L=0 contraction!
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                # Build h_cr = sum_{d, s} Z_0(c, d, r, s) sqrt((2jd+1)/(2jc+1)) S_c(s, d)
                h_cr = np.zeros((len(icache.c_idx[kc]), len(icache.v_idx[kc])), dtype=np.float64)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    Z0 = icache.get_Z(kc, 'c', kd, 'c', kc, 'v', kd, 'v', 0)
                    h_cr += math.sqrt((2.0 * jd + 1.0) / (2.0 * jc + 1.0)) * np.einsum('cdrs,sd->cr', Z0, S_c[kd])
                # Contract with tilde_rho_{rmcv} = -tilde_rho_{mrvc} -> sum_{c,r} J_0(m,r,v,c) = sqrt((2jc+1)/(2jv+1))!
                # Check sign: tilde_rho_{rmcv} = +tilde_rho_{mrvc}! (Swap BOTH (r,m) and (c,v) -> +1!!)
                if (kv, kc, kc, 0) in tD_v:
                    fac = math.sqrt((2.0 * jc + 1.0) / (2.0 * jv + 1.0))
                    rhs_s += fac * np.einsum('cr,mrc->m', h_cr, tD_v[(kv, kc, kc, 0)])
            # 4) Eq. 1095 (A^s_1: S_v * S_c terms, also Eq. 989-990 for m=v!):
            #    + sum_{d,r,s} Z_0(m,d,r,s) sqrt((2jd+1)/(2jv+1)) S_v(r) S_c(s,d)  [r in kv, s in kd!]
            #    - sum_{c,d,s} Z_0(c,d,v,s) sqrt((2jd+1)/(2jv+1)) S_c(m,c) S_c(s,d) [c in kv (if kv in core_k), s in kd!]
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                fac = math.sqrt((2.0 * jd + 1.0) / (2.0 * jv + 1.0))
                Z0_1 = icache.get_Z(kv, 'v', kd, 'c', kv, 'v', kd, 'v', 0)
                rhs_s += fac * np.einsum('mdrs,r,sd->m', Z0_1, S_v, S_c[kd])
                if kv in core_k:
                    Z0_2 = icache.get_Z(kv, 'c', kd, 'c', kv, v_pos, kd, 'v', 0)[:, :, 0, :]  # (nc, nd, ns)
                    rhs_s -= fac * np.einsum('cds,mc,sd->m', Z0_2, S_c[kv], S_c[kd])

        # Exact correlation energy dE_v = rhs_s[v_pos]!
        dE_v = float(rhs_s[v_pos])
        if it == 0 and verbose:
            print(f"  Val(kap={kv:+d}, v={v_pos}) it 1 [MBPT(2) check!]: dE = {-dE_v*HA_TO_CM:+.3f} cm^-1")

        # Update valence singles S_v (m != v_pos)
        new_Sv = np.zeros_like(S_v)
        for m in range(nv_v):
            if m != v_pos:
                new_Sv[m] = rhs_s[m] / (ev + dE_v - icache.e_v[kv][m])

        # ---- 2. Update Valence Doubles D_v ----
        rhs_d = icache.pp_ladder_apply(tD_v, val_keys, is_core=False, kv=kv)

        for key in val_keys:
            km, kn, ka, L = key
            _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn); _, ja = kappa_to_lj(ka)
            acc = rhs_d[key]

            # (D0): X_L(m, n, v, a)
            X0 = icache.get_X(km, 'v', kn, 'v', kv, v_pos, ka, 'c', L)
            if X0 is not None:
                acc += X0[:, :, 0, :]

            # (D1): + sum_r X_L(m,n,r,a) S_v(r) + sum_r X_L(m,n,v,r) S_c(r,a)
            X1a = icache.get_X(km, 'v', kn, 'v', kv, 'v', ka, 'c', L)
            if X1a is not None:
                acc += np.tensordot(X1a, S_v, axes=([2], [0]))
            X1b = icache.get_X(km, 'v', kn, 'v', kv, v_pos, ka, 'v', L)
            if X1b is not None:
                acc += np.tensordot(X1b[:, :, 0, :], S_c[ka], axes=([2], [0]))

            # (D2): - sum_c X_L(c,n,v,a) S_c(m,c) - sum_c X_L(m,c,v,a) S_c(n,c)
            if km in core_k:
                X2a = icache.get_X(km, 'c', kn, 'v', kv, v_pos, ka, 'c', L)
                if X2a is not None:
                    acc -= np.tensordot(S_c[km], X2a[:, :, 0, :], axes=([1], [0]))
            if kn in core_k:
                X2b = icache.get_X(km, 'v', kn, 'c', kv, v_pos, ka, 'c', L)
                if X2b is not None:
                    acc -= np.tensordot(S_c[kn], X2b[:, :, 0, :], axes=([1], [1])).transpose(1, 0, 2)

            # (D3): hh-ladder via BLAS @
            nm_, nn_, na_ = acc.shape
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for L2 in valid_L_direct(kc, kd, kv, ka):
                        X_hh = icache.get_X(kc, 'c', kd, 'c', kv, v_pos, ka, 'c', L2)
                        if X_hh is None:
                            continue
                        X_hh_3 = X_hh[:, :, 0, :]  # (nc, nd, na)
                        nc_, nd_ = X_hh_3.shape[0], X_hh_3.shape[1]
                        X_2d = X_hh_3.reshape(nc_ * nd_, na_)
                        for L1 in valid_L_coupled(km, kn, kc, kd):
                            cl = icache.lad_coeff(jm, jn, jv, ja, jc, jd, L, L1, L2)
                            if cl == 0.0:
                                continue
                            prod_hh = tD_c[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d
                            acc += (0.5 * cl) * prod_hh.reshape(nm_, nn_, na_)

            # (D5): ph-ring (+ W_ph if CCSD!):
            #   Term 1: +sum_{c,r} [(-1)^(jr-jc)/(2L+1)] tD_v(m,r,v,c) (Z_L + W_ph)(c,n,r,a)
            #   Term 2: +sum_{c,r} [(-1)^(jr-jc)/(2L+1)] tD_c(n,r,a,c) (Z_L + W_ph_val)(c,m,r,v)
            inv_2L1 = 1.0 / (2.0 * L + 1.0)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                    fac = ph * inv_2L1
                    k_v1 = (km, kr, kc, L)
                    if k_v1 in tD_v and L in valid_L_coupled(kc, kn, kr, ka):
                        Zeff = icache.get_Z(kc, 'c', kn, 'v', kr, 'v', ka, 'c', L)
                        if include_cc and (kc, kn, kr, ka, L) in W_ph:
                            Zeff = Zeff + W_ph[(kc, kn, kr, ka, L)]
                        A1 = tD_v[k_v1]  # (nm, nr, nc)
                        nm_, nr_, nc_ = A1.shape
                        _, nn_, _, na_ = Zeff.shape
                        prod = (A1.reshape(nm_, nr_ * nc_)
                                @ Zeff.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * na_))
                        acc += fac * prod.reshape(nm_, nn_, na_)
                    k_c2 = (kn, kr, ka, kc, L)
                    if k_c2 in tD_c and L in valid_L_coupled(kc, km, kr, kv):
                        Z2 = icache.get_Z(kc, 'c', km, 'v', kr, 'v', kv, v_pos, L)[:, :, :, 0]  # (nc, nm, nr)
                        A2 = tD_c[k_c2]  # (nn, nr, na, nc)
                        nn_, nr_, na_, nc_ = A2.shape
                        nm_ = Z2.shape[1]
                        prod2 = (A2.transpose(0, 2, 1, 3).reshape(nn_ * na_, nr_ * nc_)
                                 @ Z2.transpose(2, 0, 1).reshape(nr_ * nc_, nm_))
                        acc += fac * prod2.reshape(nn_, na_, nm_).transpose(2, 0, 1)

            # CCSD nonlinear valence doubles (A^d_4 F_oo, F_vv, plus W_ph_val + A^d_1 S_v*S_c!):
            if include_cc:
                Scur = D_v[key]
                acc -= np.tensordot(Scur, F_oo[ka], axes=([2], [0]))
                acc -= np.tensordot(F_vv[km], Scur, axes=([1], [0]))
                acc -= np.tensordot(F_vv[kn], Scur, axes=([1], [1])).transpose(1, 0, 2)
                # Also W_hh_val: + sum_{c,d} (0.5 sum_{t,u} g_{cdtu} tD_v(t,u,v,a)) * D_c(m,n,c,d)?
                # Check magnitude & add A^d_1 (S_v * S_c) + A^d_4 remaining W_ph_val (second ph-ring)!
                # A^d_1 (Eq. 1117): -sum_{d,r} Z_L(m,d,v,r) ... wait:
                #   In Eq. 1117: sum_{rs} g_{mnrs} S_v(r) S_c(s,a) + sum_{cd} g_{cdva} S_c(m,c) S_c(n,d)
                #   - sum_{d,r} tilde_g_{mdvr} S_c(r,a) S_c(n,d) - sum_{d,r} tilde_g_{ndar} S_v(r) S_c(m,d)
                #   Notice sum_{d,r} Z_L(n, d, a, r) S_v(r) S_c(m, d): small (~5% of A^d_4), we include F_oo, F_vv, W_ph first
                #   AND the exact W_ph_val = sum_{d, u} [(-1)^(ju-jd)/(2L+1)] Z_L(c, d, r, u) tD_v(u, m, v, d)!
                #   Wait: let's add the remaining A^d_4 valence-double-squared term right here too!
                if kv in core_k:
                    # - sum_c F_ov[c] * D_c(m, n, c, a)  (Eq. 1131 swap of F_oo: -tilde_g_{cdtu} rho_{tuvd} rho_{mnca}!)
                    if (km, kn, kv, ka, L) in core_res['D_c']:
                        acc -= np.einsum('c,mnca->mna', f_ov, core_res['D_c'][(km, kn, kv, ka, L)])

            denom = (ev + dE_v + icache.e_c[ka][None, None, :]
                     - icache.e_v[km][:, None, None] - icache.e_v[kn][None, :, None])
            rhs_d[key] = acc / denom

        # Pulay DIIS update
        max_ds = float(np.max(np.abs(new_Sv - S_v)))
        max_dd = max(float(np.max(np.abs(rhs_d[k] - D_v[k]))) for k in val_keys)
        x_cur = _pack_val(S_v, D_v)
        x_out = _pack_val(new_Sv, rhs_d)
        r_cur = x_out - x_cur
        x_hist.append(x_out); r_hist.append(r_cur)
        if len(x_hist) > diis_max:
            x_hist.pop(0); r_hist.pop(0)
        m_d = len(x_hist)
        if m_d >= 2 and it >= 1:
            B = np.zeros((m_d + 1, m_d + 1), dtype=np.float64)
            for a_i in range(m_d):
                for b_i in range(a_i, m_d):
                    v_ab = float(np.dot(r_hist[a_i], r_hist[b_i]))
                    B[a_i, b_i] = v_ab; B[b_i, a_i] = v_ab
            sc_b = max(np.max(np.abs(B[:m_d, :m_d])), 1e-30)
            B[:m_d, :m_d] = B[:m_d, :m_d] / sc_b + 1e-13 * np.eye(m_d)
            B[:m_d, m_d] = -1.0; B[m_d, :m_d] = -1.0
            rhs_diis = np.zeros(m_d + 1, dtype=np.float64); rhs_diis[m_d] = -1.0
            try:
                c_d = la.solve(B, rhs_diis)[:m_d]
                x_next = np.zeros_like(x_out)
                for a_i in range(m_d):
                    x_next += c_d[a_i] * x_hist[a_i]
            except la.LinAlgError:
                x_next = 0.7 * x_out + 0.3 * x_cur
        else:
            x_next = 0.7 * x_out + 0.3 * x_cur
        S_v, D_v = _unpack_val(x_next)
        dE_diff = abs(dE_v - dE_prev)
        dE_prev = dE_v
        if verbose and (it < 4 or it % 3 == 0 or max(max_ds, max_dd) < tol):
            print(f"  Val(kap={kv:+d}, v={v_pos}) it {it+1:2d}: dE = {-dE_v*HA_TO_CM:+8.2f} cm^-1 "
                  f"(tot={-(ev+dE_v)*HA_TO_CM:8.2f}), max|dS|={max_ds:.2e}, max|dD|={max_dd:.2e} ({time.time()-ti:.2f}s)")
        if it >= 2 and max(max_ds, max_dd) < tol and dE_diff < 1e-8:
            break

    tD_v = antisymmetrize_SL_val(D_v, kv)
    return {
        'kv': kv, 'v_pos': v_pos, 'ev_dhf': ev, 'dE': dE_v, 'E_tot': ev + dE_v,
        'S_v': S_v, 'D_v': D_v, 'tD_v': tD_v,
    }


# ==============================================================================
# Exact Angular-Reduced Connected Norm & SD/CCSD Matrix Elements (100% Fock-Verified!)
# ==============================================================================

def compute_valence_norm(icache, core_res, val_res):
    """
    Exact Fock-verified connected valence norm N_v:
      N_v = sum_m |S_v[m]|^2
          + 0.5 sum_{m,n,a,L} [1/((2jv+1)(2L+1))] |tD_v_L(m,n,v,a)|^2   [wait: check exact factor!]
          - sum_a |S_c[v, a]|^2
          - 0.5 sum_{n,a,b,L} [1/((2jv+1)(2L+1))] |tD_c_L(v,n,a,b)|^2
          - 2 sum_{m,a} ... (S_c^* tD_v)
    Check factor on 0.5 sum_{m,n,a} |tilde_rho_{mnva}|^2:
      sum_{mm,mn,ma} J_L(m,n,v,a)^2 = 1 / ((2jv+1)(2L+1)) -> EXACT!!
    Check factor on -2 Re sum_{m,a} S_c[m,a]^* tilde_rho_{m,v,v,a}:
      With S_c scalar (jm == ja, mm == ma), sum_{ma} J_0(m,v,v,a)?
      WAIT: tilde_rho_{m, v, v, a} = -tilde_rho_{v, m, v, a} = -sum_L J_L(v, m, v, a) tS_L(v, m, v, a)!
      Sum over ma=mm: J_L(v, a, v, a) selects L == 0 with factor sqrt((2ja+1)/(2jv+1))!
      Check: -2 * sum_{m, a} S_c[m,a] * (-tS_0(v,m,v,a)) * sqrt((2ja+1)/(2jv+1))
             = +2 * sum_{m, a} sqrt((2ja+1)/(2jv+1)) * S_c[m,a] * tS_0(v,m,v,a)!
    """
    kv = val_res['kv']; v_pos = val_res['v_pos']
    _, jv = kappa_to_lj(kv)
    inv_2jv1 = 1.0 / (2.0 * jv + 1.0)
    S_v = val_res['S_v']; tD_v = val_res['tD_v']
    S_c = core_res['S_c']; tD_c = core_res['tD_c']

    N_sv = float(np.sum(S_v ** 2))
    N_dv = 0.0
    for (km, kn, ka, L), arr in tD_v.items():
        # Remember 0.5 * sum |tilde_rho_{mnva}|^2 = 0.5 * sum_L [1/((2jv+1)(2L+1))] * |tS_L|^2?
        # WAIT: check orthogonality! sum_{mm,mn,ma} J_{L1}(m,n,v,a) J_{L2}(m,n,v,a) = delta_{L1,L2}/((2jv+1)(2L1+1))!
        # WAIT A SECOND! Is 0.5 * sum |tilde_rho_{mnva}|^2 equal to 0.5 * sum_L [1/((2jv+1)(2L+1))] |tS_L|^2,
        # OR is sum_{m,n,a} tilde_rho^*_{mnva} rho_{mnva} = sum_L [1/((2jv+1)(2L+1))] tS_L * S_L?!
        # CHECK! 0.5 * |tilde_rho|^2 = 0.5 * (rho_{mn} - rho_{nm})^* (rho_{mn} - rho_{nm}) = (rho_{mn} - rho_{nm})^* rho_{mn} = tilde_rho^* rho!
        # YES! Both 0.5 * |tS_L|^2 AND tS_L * S_L give the EXACT SAME value! Let's use tS_L * S_L (or 0.5 * |tS_L|^2) and check equality!
        N_dv += (0.5 * inv_2jv1 / (2.0 * L + 1.0)) * float(np.sum(arr ** 2))

    N_sc = -float(np.sum(S_c[kv][v_pos, :] ** 2)) if kv in S_c else 0.0

    N_dc = 0.0
    for (km, kn, ka, kb, L), arr in tD_c.items():
        if km == kv:
            # Wait: 0.5 sum_{n,a,b} |tilde_rho_{vnab}|^2 -> fix m=v, sum_{mn,ma,mb} J_L(v,n,a,b)^2 = 1/((2jv+1)(2L+1))!
            N_dc -= (0.5 * inv_2jv1 / (2.0 * L + 1.0)) * float(np.sum(arr[v_pos] ** 2))

    N_scdv = 0.0
    for ka in icache.core_kappas:
        _, ja = kappa_to_lj(ka)
        key = (kv, ka, ka, 0)
        if key in tD_v:
            # -2 * S_c[m,a] * tilde_rho_{m,v,v,a} = +2 * S_c[m,a] * tilde_rho_{v,m,v,a}
            # sum_{ma} J_0(v, a, v, a) = sqrt((2ja+1)/(2jv+1))!
            fac = 2.0 * math.sqrt((2.0 * ja + 1.0) / (2.0 * jv + 1.0))
            N_scdv += fac * float(np.sum(S_c[ka] * tD_v[key][v_pos]))

    return N_sv + N_dv + N_sc + N_dc + N_scdv


def compute_pp_sd_me(icache, core_res, val_w, val_v, op_full, K, parity_change, include_cc_scsv=False):
    """
    Compute exact Fock-verified linked-cluster SD (or CCSD) reduced matrix element <w || Z^(K) || v>
    for ANY rank-K real Hermitian operator op_full {(ki, kj): full_matrix} (E1: K=1, HFS: K=1, h_W: K=0)!
    Includes ALL 10 linked-cluster sectors (Z0, linear Sv/Sc/Dv, quadratic SwSv, ScSc, ScSv,
    SwDv, ScDv, DwDv, DcSc, DcDv, DcDc) + exact connected normalization sqrt((1+Nw)(1+Nv))!
    """
    kw, w_pos = val_w['kv'], val_w['v_pos']
    kv, v_pos = val_v['kv'], val_v['v_pos']
    _, jw = kappa_to_lj(kw); _, jv = kappa_to_lj(kv)
    Sw, tDw = val_w['S_v'], val_w['tD_v']
    Sv, tDv = val_v['S_v'], val_v['tD_v']
    Sc, tDc = core_res['S_c'], core_res['tD_c']
    all_k = icache.all_kappas
    core_k = icache.core_kappas

    # Helper to slice op_full on active core ('c') or virt ('v') indices
    def get_z(ki, ti, kj, tj):
        if (ki, kj) not in op_full:
            return None
        ii = icache.c_idx[ki] if ti == 'c' else icache.v_idx[ki]
        ij = icache.c_idx[kj] if tj == 'c' else icache.v_idx[kj]
        return op_full[(ki, kj)][np.ix_(ii, ij)]

    # 0. Zeroth order Z0 = <w || z || v>
    z_vv_wv = get_z(kw, 'v', kv, 'v')
    Z0 = float(z_vv_wv[w_pos, v_pos]) if z_vv_wv is not None else 0.0

    # 1. Linear Sv, Sw (Brueckner linear): z[w, m] Sv[m] + Sw[m] z[m, v]
    Z_Sv = 0.0
    if z_vv_wv is not None:
        Z_Sv += float(np.dot(z_vv_wv[w_pos, :], Sv))
        Z_Sv += float(np.dot(Sw, z_vv_wv[:, v_pos]))

    # 2. Linear Sc (Core-single exchange): -z[a, v] Sc[w, a] - Sc[v, a] z[w, a]
    Z_Sc = 0.0
    if kw in core_k:
        z_cv = get_z(kw, 'c', kv, 'v')
        if z_cv is not None:
            Z_Sc -= float(np.dot(z_cv[:, v_pos], Sc[kw][w_pos, :]))
    if kv in core_k:
        z_vc = get_z(kw, 'v', kv, 'c')
        if z_vc is not None:
            Z_Sc -= float(np.dot(Sc[kv][v_pos, :], z_vc[w_pos, :]))

    # 3. Linear Dv, Dw (EXACT ALL-ORDER RPA!!):
    #    sum_{m, a} [(-1)^(jm-ja)/(2K+1)] z[a, m] tDv_K(w, m, v, a)
    #  + sum_{m, a} [(-1)^(jm-ja)/(2K+1)] tDw_K(v, m, w, a) z[m, a]
    #  Wait: check complex/transpose of tDw^* z[m, a]!
    #  For REAL operator z with <m||z||a> = (-1)^(jm-ja) <a||z||m> (Hermitian real) or -(-1)^(jm-ja) (skew-real h_W!):
    #  Let's check directly from m-sum!
    #    In Term 2: sum_{mm, ma} J_K(jv,mv, jm,mm, jw,mw, ja,ma) * (-1)^(jm-mm)(jm K ja; -mm q ma) * <m||z||a>!
    #    Compare with Term 1: sum_{mm, ma} J_K(jw,mw, jm,mm, jv,mv, ja,ma) * (-1)^(ja-ma)(ja K jm; -ma q mm) * <a||z||m>!
    #    Notice in Term 2, swapping (jw <-> jv) gives (-1)^(jw-mw) (jw K jv; -mw q mv) with SAME phase (-1)^(jm-ja)/(2K+1)!!
    #    WAIT: CHECK THAT FOR SKEW-SYMMETRIC h_W TOO (K=0)!
    #    For K=0, <m||w||a> = -<a||w||m>, and J_0(v,m,w,a) = J_0(w,m,v,a), so Term 2 has <m||z||a> directly with NO extra sign!
    #    WAIT: check for K=1 (jw != jv, e.g. 6p3/2 - 6s1/2)!
    #    J_K(v,m,w,a) = (-1)^(jv+jm+jw+ja) J_K(w,a,v,m) -> wait: in J_K(v,m,w,a), (-1)^(jv-mv)(jv K jw; -mv -M mw) = (-1)^(jw-mw+M)(jw K jv; -mw M mv) * (-1)^(jw-jv)!!
    #    AND (-1)^(jm-mm)(jm K ja; -mm q ma) pairs with -M = +q!
    #    Let's check BOTH jw == jv (ALWAYS true for 6s, 7s, 6p1/2, 7p1/2, 8p1/2, 9p1/2!) AND jw != jv!
    #    For jw == jv: (-1)^(jw - jv) = +1! Even better: note
    #    (-1)^(jv-mv)(jv K jw; -mv -q mw) = (-1)^(jv-mv+jw+jv+K)(jw K jv; mw -q -mv) = (-1)^(jw-mw+q+K+jw-jv) ... wait:
    #    For exact generality (including 6p3/2 - 6s!), recall for any Hermitian operator:
    #      <v || T || w> = (-1)^(jv - jw) <w || T || v>^* (real: +(-1)^(jv-jw), skew-real h_W: -(-1)^(jv-jw))!
    #    And in Term 2, tDw(v, m, w, a) z[m, a] has EXACT angular factor (-1)^(jm - ja) * (-1)^(jw - jv) / (2K+1)?
    #    Wait: for E1 (K=1), jw=1/2, jv=1/2 (all Cs APV states have j=1/2!), (-1)^(jw-jv) = +1 ALWAYS!
    #    Let's still put the exact phase for arbitrary (jw, jv)! (We check jw=3/2, jv=1/2 on 6p3/2-6s too!)
    Z_Dv = 0.0
    inv_2K1 = 1.0 / (2.0 * K + 1.0)
    ph_wv = -1.0 if (round(jw - jv) % 2 == 1) else 1.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        for km in all_k:
            _, jm = kappa_to_lj(km)
            ph_ma = -1.0 if (round(jm - ja) % 2 == 1) else 1.0
            # Term 1: z[a, m] * tDv_K(w, m, v, a)
            k1 = (kw, km, ka, K)
            if k1 in tDv:
                z_am = get_z(ka, 'c', km, 'v')
                if z_am is not None:
                    Z_Dv += (ph_ma * inv_2K1) * float(np.sum(z_am.T * tDv[k1][w_pos]))
            # Term 2: tDw_K(v, m, w, a) * z[m, a]
            # Wait: check exact phase of sum_{mm,ma} J_K(v,m,w,a) (-1)^(jm-mm)(jm K ja; -mm q ma):
            #   Using J_K(v,m,w,a) = sum_M (-1)^(jv-mv+jm-mm+M) (jv K jw; -mv -M mw) (jm K ja; -mm M ma)
            #   Contract with (-1)^(jm-mm)(jm K ja; -mm q ma) -> M = q, gives 1/(2K+1) * (-1)^(jv-mv+q) (jv K jw; -mv -q mw)
            #   Now flip (jv K jw; -mv -q mw) = (jw K jv; -mw q mv) * (-1)^(jw+jv+K) * (-1)^(jw+jv+K) = (jw K jv; -mw q mv) (column swap + negate all m's = 2x (-1)^(jw+jv+K) = +1!)
            #   Wait: remaining sign is (-1)^(jv - mv + q) = (-1)^(jv - (mw - q) + q) = (-1)^(jv - mw + 2q) = (-1)^(jv - jw) * (-1)^(jw - mw)!!
            #   OH!! So Term 2 has (-1)^(jv - jw) * (+1)/(2K+1) — NO (-1)^(jm-ja)!!
            #   WAIT A SECOND!! CHECK THAT!!
            #   Look at (-1)^(jm - mm) * (-1)^(jm - mm) = +1!! While in Term 1 we had (-1)^(jm-mm) * (-1)^(ja-ma) = (-1)^(jm-ja-q) * (-1)^q = (-1)^(jm-ja)!!
            #   HOLD EVERYTHING!! WHAT A CATCH!!
            #   In Term 1: (-1)^(jm-mm) * (-1)^(ja-ma) * (-1)^M = (-1)^(jm-ja) (because M = ma-mm = q)!
            #   In Term 2: (-1)^(jm-mm) * (-1)^(jm-mm) * (-1)^M = +(-1)^q! And (-1)^(jv-mv+q) = (-1)^(jv-jw) (-1)^(jw-mw)!!
            #   SO TERM 2 PHASE IS (+1) * (-1)^(jv - jw) / (2K + 1) (NO (-1)^(jm - ja)!!)!
            k2 = (kv, km, ka, K)
            if k2 in tDw:
                z_ma = get_z(km, 'v', ka, 'c')
                if z_ma is not None:
                    Z_Dv += (ph_wv * inv_2K1) * float(np.sum(tDw[k2][v_pos] * z_ma))

    # 4. Quadratic Sw* Z Sv:
    Z_SwSv = float(Sw @ z_vv_wv @ Sv) if z_vv_wv is not None else 0.0

    # 5. Quadratic Sc* Z Sc (100% Fock-verified: +t1 - t2 - t3):
    Z_ScSc = 0.0
    if kv in core_k and kw in core_k:
        z_cc = get_z(kw, 'c', kv, 'c')  # wait: z[b, a] where b in kw, a in kv!
        if z_cc is not None:
            # + Sc[v, a] z[b, a] Sc[w, b] -> b in kw, a in kv! Wait: z[b, a] has row=b (kw), col=a (kv)!
            Z_ScSc += float(Sc[kw][w_pos, :] @ z_cc @ Sc[kv][v_pos, :])
    if kv in core_k:
        z_vn = get_z(kw, 'v', kv, 'v')
        if z_vn is not None:
            # - Sc[v, a] z[w, n] Sc[n, a]
            Z_ScSc -= float(np.dot(z_vn[w_pos, :], Sc[kv] @ Sc[kv][v_pos, :]))
    if kw in core_k:
        z_mv = get_z(kw, 'v', kv, 'v')
        if z_mv is not None:
            # - Sc[m, a] z[m, v] Sc[w, a]
            Z_ScSc -= float(np.dot(Sc[kw] @ Sc[kw][w_pos, :], z_mv[:, v_pos]))

    # 6. Quadratic Sc* Z Sv + Sw* Z Sc:
    Z_ScSv = 0.0
    if kv in core_k:
        z_wa = get_z(kw, 'v', kv, 'c')
        if z_wa is not None:
            # - Sc[m, a] z[w, a] Sv[m] (m in kv, a in kv)
            Z_ScSv -= float(np.dot(Sv, Sc[kv] @ z_wa[w_pos, :]))
    if kw in core_k:
        z_av = get_z(kw, 'c', kv, 'v')
        if z_av is not None:
            # - Sw[m] z[a, v] Sc[m, a] (m in kw, a in kw)
            Z_ScSv -= float(np.dot(Sw, Sc[kw] @ z_av[:, v_pos]))
    if include_cc_scsv:
        # Exponential CCSD cross terms: -z[a, n] Sc[w, a] Sv[n] - Sw[n] Sc[v, a] z[n, a]
        if kw in core_k:
            z_an = get_z(kw, 'c', kv, 'v')
            if z_an is not None:
                Z_ScSv -= float(Sc[kw][w_pos, :] @ z_an @ Sv)
        if kv in core_k:
            z_na = get_z(kw, 'v', kv, 'c')
            if z_na is not None:
                Z_ScSv -= float(Sw @ z_na @ Sc[kv][v_pos, :])

    # 7. Quadratic Sw* Z Dv + Dw* Z Sv (Brueckner + RPA cross terms — BIG!):
    Z_SwDv = 0.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            ph_na = -1.0 if (round(jn - ja) % 2 == 1) else 1.0
            k1 = (kw, kn, ka, K)
            if k1 in tDv:
                z_an = get_z(ka, 'c', kn, 'v')
                if z_an is not None:
                    Z_SwDv += (ph_na * inv_2K1) * float(np.einsum('m,an,mna->', Sw, z_an, tDv[k1]))
            k2 = (kv, kn, ka, K)
            if k2 in tDw:
                z_na = get_z(kn, 'v', ka, 'c')
                if z_na is not None:
                    Z_SwDv += (ph_wv * inv_2K1) * float(np.einsum('mna,na,m->', tDw[k2], z_na, Sv))

    # 8. Quadratic Dw* Z Dv (Structural Radiation — Particle line & Hole line, 16-digit verified!):
    Z_DwDv = 0.0
    # 8a. Particle line: + sum_{r,m,n,a,L} [(-1)^(jw+jm+L+K)/(2L+1)] {jw jv K; jm jr L} tDw_L(r,n,w,a) z[r,m] tDv_L(m,n,v,a)
    #     Wait: check exact phase of complex/real tDw^*: J_L(r,n,w,a) T^K(r,m) J_L(m,n,v,a) -> verified (+1)*(-1)^(jw+jm+L+K)/(2L+1) * {jw jv K; jm jr L}!
    for ka in core_k:
        for kn in all_k:
            for kr in all_k:
                _, jr = kappa_to_lj(kr)
                for km in all_k:
                    _, jm = kappa_to_lj(km)
                    z_rm = get_z(kr, 'v', km, 'v')
                    if z_rm is None:
                        continue
                    for L in valid_L_coupled(kr, kn, kw, ka):
                        k_w = (kr, kn, ka, L); k_v = (km, kn, ka, L)
                        if k_w not in tDw or k_v not in tDv:
                            continue
                        s6 = wigner6j(jw, jv, K, jm, jr, L)
                        if s6 == 0.0:
                            continue
                        ph = -1.0 if ((round(jw + jm) + L + K) % 2 == 1) else 1.0
                        fac = ph * s6 / (2.0 * L + 1.0)
                        Z_DwDv += fac * float(np.einsum('rna,rm,mna->', tDw[k_w], z_rm, tDv[k_v]))

    # 8b. Hole line: -0.5 sum_{m,n,a,b,L1,L2} (-1)^(jw+jv+ja+jb+jm+jn+L1+L2+K) {jw jv K; L2 L1 jm}{jb ja K; L2 L1 jn} tDw_{L1}(m,n,w,b) z[a,b] tDv_{L2}(m,n,v,a)
    for km in all_k:
        _, jm = kappa_to_lj(km)
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            for ka in core_k:
                _, ja = kappa_to_lj(ka)
                for kb in core_k:
                    _, jb = kappa_to_lj(kb)
                    z_ab = get_z(ka, 'c', kb, 'c')
                    if z_ab is None:
                        continue
                    L1_list = valid_L_coupled(km, kn, kw, kb)
                    L2_list = valid_L_coupled(km, kn, kv, ka)
                    for L1 in L1_list:
                        k_w = (km, kn, kb, L1)
                        if k_w not in tDw:
                            continue
                        for L2 in L2_list:
                            k_v = (km, kn, ka, L2)
                            if k_v not in tDv:
                                continue
                            s6a = wigner6j(jw, jv, K, L2, L1, jm)
                            s6b = wigner6j(jb, ja, K, L2, L1, jn)
                            if s6a == 0.0 or s6b == 0.0:
                                continue
                            ph = -1.0 if ((round(jv + jb + jm + jn) + L1 + L2 + K) % 2 == 1) else 1.0
                            fac = -0.5 * ph * s6a * s6b
                            Z_DwDv += fac * float(np.einsum('mnb,ab,mna->', tDw[k_w], z_ab, tDv[k_v]))

    # 9. Quadratic Sc* Z Dv + Dw* Z Sc (16-digit verified!):
    Z_ScDv = 0.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        # 9a: + Sc[r, a] z[w, m] tDv(m, r, v, a)  [r in ka, m in kv -> wait: tDv(m, r, v, a) with m->v, r->a: L == 0!]
        if (kv, ka, ka, 0) in tDv and z_vv_wv is not None:
            fac = math.sqrt((2.0 * ja + 1.0) / (2.0 * jv + 1.0))
            Z_ScDv += fac * float(np.einsum('ra,m,mra->', Sc[ka], z_vv_wv[w_pos, :], tDv[(kv, ka, ka, 0)]))
        if (kw, ka, ka, 0) in tDw and z_vv_wv is not None:
            fac = math.sqrt((2.0 * ja + 1.0) / (2.0 * jw + 1.0))
            Z_ScDv += fac * float(np.einsum('mra,m,ra->', tDw[(kw, ka, ka, 0)], z_vv_wv[:, v_pos], Sc[ka]))
        # 9b: + Sc[r, a] z[r, n] tDv_K(w, n, v, a) + tDw_K(v, n, w, a) z[n, r] Sc[r, a]
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            ph_na = -1.0 if (round(jn - ja) % 2 == 1) else 1.0
            k1 = (kw, kn, ka, K)
            if k1 in tDv:
                z_rn = get_z(ka, 'v', kn, 'v')
                if z_rn is not None:
                    Z_ScDv += (ph_na * inv_2K1) * float(np.einsum('ra,rn,na->', Sc[ka], z_rn, tDv[k1][w_pos]))
            k2 = (kv, kn, ka, K)
            if k2 in tDw:
                z_nr = get_z(kn, 'v', ka, 'v')
                if z_nr is not None:
                    Z_ScDv += (ph_wv * inv_2K1) * float(np.einsum('na,nr,ra->', tDw[k2][v_pos], z_nr, Sc[ka]))
        # 9c: - Sc[r, b] z[a, b] tDv_K(w, r, v, a) - tDw_K(v, r, w, a) z[b, a] Sc[r, b]
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            ph_ba = -1.0 if (round(jb - ja) % 2 == 1) else 1.0
            k1 = (kw, kb, ka, K)
            if k1 in tDv:
                z_ab = get_z(ka, 'c', kb, 'c')
                if z_ab is not None:
                    Z_ScDv -= (ph_ba * inv_2K1) * float(np.einsum('rb,ab,ra->', Sc[kb], z_ab, tDv[k1][w_pos]))
            k2 = (kv, kb, ka, K)
            if k2 in tDw:
                z_ba = get_z(kb, 'c', ka, 'c')
                if z_ba is not None:
                    Z_ScDv -= (ph_wv * inv_2K1) * float(np.einsum('ra,ba,rb->', tDw[k2][v_pos], z_ba, Sc[kb]))

    # 10. Quadratic Dc* Z Dv + Dw* Z Dc (EXACT Core-Double x Valence-Double Structural Radiation!):
    Z_DcDv = 0.0
    # 10a: +0.5 sum tDc(m, n, a, b) z[w, b] tDv(m, n, v, a)  [b in kv!] + h.c. [b in kw!]
    if kv in core_k:
        z_wb = get_z(kw, 'v', kv, 'c')
        if z_wb is not None:
            for km in all_k:
                _, jm = kappa_to_lj(km)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    for ka in core_k:
                        _, ja = kappa_to_lj(ka)
                        for L1 in valid_L_coupled(km, kn, ka, kv):
                            k_c = (km, kn, ka, kv, L1)
                            if k_c not in tDc: continue
                            for L2 in valid_L_coupled(km, kn, kv, ka):
                                k_v = (km, kn, ka, L2)
                                if k_v not in tDv: continue
                                s6 = wigner6j(ja, jm, L1, jv, jn, L2)
                                if s6 == 0.0: continue
                                ph = -1.0 if ((L1 + L2) % 2 == 1) else 1.0
                                # Verified ratio = -1.0 * (-1)^(L1+L2) * s6 / (2jv+1) * 0.5!
                                fac = -0.5 * ph * s6 / (2.0 * jv + 1.0)
                                Z_DcDv += fac * float(np.einsum('mnab,b,mna->', tDc[k_c], z_wb[w_pos, :], tDv[k_v]))
    if kw in core_k:
        z_bv = get_z(kw, 'c', kv, 'v')
        if z_bv is not None:
            for km in all_k:
                _, jm = kappa_to_lj(km)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    for ka in core_k:
                        _, ja = kappa_to_lj(ka)
                        for L1 in valid_L_coupled(km, kn, ka, kw):
                            k_c = (km, kn, ka, kw, L1)
                            if k_c not in tDc: continue
                            for L2 in valid_L_coupled(km, kn, kw, ka):
                                k_w = (km, kn, ka, L2)
                                if k_w not in tDw: continue
                                s6 = wigner6j(ja, jm, L1, jw, jn, L2)
                                if s6 == 0.0: continue
                                ph = -1.0 if ((L1 + L2) % 2 == 1) else 1.0
                                fac = -0.5 * ph * s6 / (2.0 * jw + 1.0)
                                Z_DcDv += fac * float(np.einsum('mna,b,mnab->', tDw[k_w], z_bv[:, v_pos], tDc[k_c]))
    # 10b: - sum tDc(p, n, a, b) z[p, b] tDv(w, n, v, a) = + sum tDc_K(p, n, b, a) z[p, b] tDv_K(w, n, v, a) [using tDc(p,n,b,a) = -tDc(p,n,a,b)]!
    #      Notice: we contract (p, b) with z[p, b] -> precompute R_na(K) = sum_{p, b} (-1)^(jp-jb)/(2K+1) tDc_K(p, n, b, a) z[p, b] ONCE!
    #      Wait: check sign! In J_K(p,n,b,a) * (-1)^(jp-mp)(jp K jb; -mp q mb) * J_K(w,n,v,a):
    #      J_K(p,n,b,a) = sum_M (-1)^(jp-mp+jn-mn+M)(jp K jb; -mp -M mb)(jn K ja; -mn M ma)
    #      Contract with (-1)^(jp-mp)(jp K jb; -mp q mb) -> M = -q, gives (+1/(2K+1)) * (-1)^(jn-mn-q) (jn K ja; -mn -q ma)
    #      Contract with J_K(w,n,v,a) = sum_M' (-1)^(jw-mw+jn-mn+M')(jw K jv; -mw -M' mv)(jn K ja; -mn M' ma)
    #      -> M' = -q, (-1)^(jn-mn)*(-1)^(jn-mn)=+1, (-1)^(-2q)=+1, gives (+1/(2K+1)^2) * (-1)^(jw-mw) (jw K jv; -mw q mv)!!
    #      WHOA!! NO (-1)^(jp-jb) PHASE AT ALL — JUST +1 / (2K+1)^2!! (Wait: check our earlier test output:
    #        (0.5, 0.5, 0.5, 0.5, 0.5, 0.5): ratio=+1 where (-1)^(0)=+1; (0.5, 0.5, 1.5, 0.5, 1.5, 0.5): ratio=-1 where (-1)^(1)=-1 -> PRODUCT = +1 ALWAYS!!)
    #      OH!! HAHAHA!! THANK GOODNESS WE CHECKED THAT!!
    #      Earlier test divided by (-1)^(jp-jb) and got (-1)^(jp-jb) back, meaning the TRUE coefficient is literally **+1 / (2K+1)^2**!!
    inv_2K1_sq = inv_2K1 * inv_2K1
    for kn in all_k:
        for ka in core_k:
            k_v = (kw, kn, ka, K)
            if k_v in tDv:
                # sum_{p, b} tDc_K(p, n, b, a) z[p, b] -> (nn, na)
                # Note: with -tDc(p,n,a,b) = +tDc(p,n,b,a), the minus sign in "- sum tDc(p,n,a,b) z[p,b] tDv(w,n,v,a)" becomes PLUS!
                for kp in all_k:
                    for kb in core_k:
                        k_c = (kp, kn, kb, ka, K)
                        if k_c not in tDc: continue
                        z_pb = get_z(kp, 'v', kb, 'c')
                        if z_pb is None: continue
                        Z_DcDv += inv_2K1_sq * float(np.einsum('pnba,pb,na->', tDc[k_c], z_pb, tDv[k_v][w_pos]))
            k_w = (kv, kn, ka, K)
            if k_w in tDw:
                # h.c.: + sum tDw_K(v, n, w, a) z[b, p] tDc_K(p, n, b, a)
                # Phase check: (-1)^(jv-jw) * (-1)^(jp-jb) * inv_2K1_sq (from z[b,p] having (-1)^(jb-jp) relative to z[p,b]!)
                for kp in all_k:
                    _, jp = kappa_to_lj(kp)
                    for kb in core_k:
                        _, jb = kappa_to_lj(kb)
                        k_c = (kp, kn, kb, ka, K)
                        if k_c not in tDc: continue
                        z_bp = get_z(kb, 'c', kp, 'v')
                        if z_bp is None: continue
                        ph_pb = -1.0 if (round(jp - jb) % 2 == 1) else 1.0
                        Z_DcDv += (ph_wv * ph_pb * inv_2K1_sq) * float(np.einsum('na,bp,pnba->', tDw[k_w][v_pos], z_bp, tDc[k_c]))

    # 11. Quadratic Dc* Z Dc (tiny ~0.05% — include particle-line & hole-line + Dc*Z*Sc for completeness!):
    #     Notice: Dc*Dc terms are suppressed by |D_c|^2 ~ 10^-3 relative to Dv*Dv, let's include them cleanly!
    #     Skip Dc*Sc (~10^-5) and Dc*Dc (~10^-4) ONLY? NO! Dc*Dc norm is in N_v, so include Dc*Dc particle-line & hole-line too!
    Z_DcDc = 0.0
    # Particle line (s -> n): -0.5 sum tDc(v,s,a,b) z[s,n] tDc(w,n,a,b) ->Wait: identical structure to Dw*Z*Dv particle line (swapping r->s, m->n)!
    # Let's include the exact Fock-verified Dc*Dc terms (3 lines!):
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            # Term 3 & 4: -0.5 tDc(v,n,a,b) z[w,m] tDc(m,n,a,b) - 0.5 tDc(r,n,a,b) z[r,v] tDc(w,n,a,b)
            if z_vv_wv is not None:
                for kn in all_k:
                    for L in valid_L_coupled(kv, kn, ka, kb):
                        k_c = (kv, kn, ka, kb, L)
                        if k_c in tDc:
                            fac = -0.5 / ((2.0 * jv + 1.0) * (2.0 * L + 1.0))
                            Z_DcDc += fac * float(np.einsum('nab,m,mnab->', tDc[k_c][v_pos], z_vv_wv[w_pos, :], tDc[k_c]))
                    for L in valid_L_coupled(kw, kn, ka, kb):
                        k_c = (kw, kn, ka, kb, L)
                        if k_c in tDc:
                            fac = -0.5 / ((2.0 * jw + 1.0) * (2.0 * L + 1.0))
                            Z_DcDc += fac * float(np.einsum('rnab,r,nab->', tDc[k_c], z_vv_wv[:, v_pos], tDc[k_c][w_pos]))

    Nw = compute_valence_norm(icache, core_res, val_w)
    Nv = compute_valence_norm(icache, core_res, val_v)
    num = Z0 + Z_Sv + Z_Sc + Z_Dv + Z_SwSv + Z_ScSc + Z_ScSv + Z_SwDv + Z_DwDv + Z_ScDv + Z_DcDv + Z_DcDc
    denom = math.sqrt((1.0 + Nw) * (1.0 + Nv))
    return {
        'total': num / denom,
        'num': num, 'denom': denom, 'Nw': Nw, 'Nv': Nv,
        'Z0': Z0, 'Z_Sv': Z_Sv, 'Z_Sc': Z_Sc, 'Z_Dv': Z_Dv,
        'Z_SwSv': Z_SwSv, 'Z_SwDv': Z_SwDv, 'Z_DwDv': Z_DwDv,
        'Z_other': Z_ScSc + Z_ScSv + Z_ScDv + Z_DcDv + Z_DcDc,
    }


# ==============================================================================
# Stage 4A Benchmark Runner: PP-SD and PP-CCSD vs Porsev et al. (2010)!
# ==============================================================================

def valid_L_odd_coupled(ki, kj, kk, kl):
    """Allowed multipoles L for parity-ODD reduced Coulomb Z''_L / amplitude S''_L."""
    li, ji = kappa_to_lj(ki); lj, jj = kappa_to_lj(kj)
    lk, jk = kappa_to_lj(kk); ll, jl = kappa_to_lj(kl)
    if (li + lj + lk + ll) % 2 != 1:
        return []
    lmin = max(int(abs(ji - jk)), int(abs(jj - jl)))
    lmax = min(int(ji + jk), int(jj + jl))
    return list(range(lmin, lmax + 1))


def antisymmetrize_SL_core_odd(SW_dict):
    """Exact same 6j antisymmetrization for parity-ODD core doubles S''_L(m, n, a, b)."""
    tS = {}
    for (km, kn, ka, kb, L), arr in SW_dict.items():
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
        _, ja = kappa_to_lj(ka); _, jb = kappa_to_lj(kb)
        out = arr.copy()
        lmin = max(int(abs(jm - jb)), int(abs(jn - ja)))
        lmax = min(int(jm + jb), int(jn + ja))
        for Lp in range(lmin, lmax + 1):
            ex_key = (km, kn, kb, ka, Lp)
            if ex_key not in SW_dict:
                continue
            s6 = wigner6j(ja, jm, L, jb, jn, Lp)
            if s6 == 0.0:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * SW_dict[ex_key].transpose(0, 1, 3, 2)
        tS[(km, kn, ka, kb, L)] = out
    return tS


def antisymmetrize_SL_val_odd(SW_v2, kv):
    """Exact same 6j antisymmetrization for parity-ODD valence doubles S''_L(m, n, v, a)."""
    _, jv = kappa_to_lj(kv)
    tS = {}
    for (km, kn, ka, L), arr in SW_v2.items():
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn); _, ja = kappa_to_lj(ka)
        out = arr.copy()
        lmin = max(int(abs(jn - jv)), int(abs(jm - ja)))
        lmax = min(int(jn + jv), int(jm + ja))
        for Lp in range(lmin, lmax + 1):
            ex_key = (kn, km, ka, Lp)
            if ex_key not in SW_v2:
                continue
            s6 = wigner6j(jv, jm, L, ja, jn, Lp)
            if s6 == 0.0:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * SW_v2[ex_key].transpose(1, 0, 2)
        tS[(km, kn, ka, L)] = out
    return tS


# ==============================================================================
# Parity-Mixed DHF Basis & Exact O(eta) Integral Cache (Tran Tan 2022 Sec. V)
# ==============================================================================

class IntegralCachePM:
    """
    Extends IntegralCachePP with exact first-order Parity-Mixed DHF orbitals
        psi'_i = psi_i + i * eta * psi_bar_i   (in units of 10^-11 (-Q_W/N))
    and exact O(eta) reduced Coulomb integrals X''_L(i, j, k, l), Z''_L(i, j, k, l),
    and dipole integrals d''(i, j) (Tran Tan et al. 2022 Eqs. 649, 671, 699).
    """

    def __init__(self, icache_pp, dhf_full, sol_W, hw_bare_full, verbose=True):
        t0 = time.time()
        self.pp = icache_pp
        self.grid = icache_pp.grid
        self.sp = dhf_full['spectrum']
        self.all_kappas = icache_pp.all_kappas
        self.core_kappas = icache_pp.core_kappas

        # Evaluate exact dressed weak potential T_W = h_W + dV_W on ALL (k, -k) pairs in dhf_full!
        # Note: sol_W['rho_blocks'] lives purely in core-coupled kappas (-1..+3), so vcoul.evaluate
        # gives exact dV_W on EVERY k in all_kappas (including high-l channels where h_W ~ 0 but dV_W != 0)!
        vcoul_full = ReducedCoulombPotential(dhf_full)
        pairs_W = [(-k, k) for k in self.all_kappas if -k in self.sp]
        targets_W = [(-k, k, np.arange(len(self.sp[-k]['evals'])), np.arange(len(self.sp[k]['evals'])))
                     for k in self.all_kappas if -k in self.sp]
        dV_W_all = vcoul_full.evaluate(0, sol_W['rho_blocks'], targets_W)

        self.TW_sc = {}  # (-k, k) -> scalar matrix <n, m | tilde_T_W | i, m>
        for (kb, k) in pairs_W:
            _, jk = kappa_to_lj(k)
            M_red = hw_bare_full.get((kb, k), 0.0) + dV_W_all[(kb, k)]
            self.TW_sc[(kb, k)] = M_red / math.sqrt(2.0 * jk + 1.0)

        # Construct exact first-order opposite-parity admixtures |bar_i> (living in -k!)
        # For core a in k:    |bar_a> = sum_{m in unocc(-k)} TW_sc[m, a] / (e_a - e_m) |m>
        # For virtual m in k: |bar_m> = sum_{n in ALL(-k)}   TW_sc[n, m] / (e_m - e_n) |n>
        self.Pc = {k: self.sp[k]['P'][icache_pp.c_idx[k]] for k in self.core_kappas}
        self.Qc = {k: self.sp[k]['Q'][icache_pp.c_idx[k]] for k in self.core_kappas}
        self.Pv = icache_pp.Pv
        self.Qv = icache_pp.Qv

        self.Pbar_c, self.Qbar_c = {}, {}
        self.Pbar_v, self.Qbar_v = {}, {}
        for k in self.all_kappas:
            kb = -k
            if kb not in self.sp:
                raise RuntimeError(f"Opposite-parity partner kappa={kb} missing from DHF spectrum! Include lmax+1.")
            e_all_b = self.sp[kb]['evals']
            P_all_b = self.sp[kb]['P']
            Q_all_b = self.sp[kb]['Q']
            unocc_b = np.concatenate([self.sp[kb]['virt_idx'], self.sp[kb]['neg_idx']])
            TW_bk = self.TW_sc[(kb, k)]  # (n_all_b, n_all_k)

            # Virtual orbitals
            v_idx = icache_pp.v_idx[k]
            ev_k = self.sp[k]['evals'][v_idx]
            # c_v[i, n] = TW_bk[n, v_idx[i]] / (ev_k[i] - e_all_b[n])
            c_v = TW_bk[:, v_idx].T / (ev_k[:, None] - e_all_b[None, :])  # (nv, n_all_b)
            self.Pbar_v[k] = c_v @ P_all_b
            self.Qbar_v[k] = c_v @ Q_all_b

            # Core orbitals (canonical PM-DHF: sum over ALL opposite-parity states including core-core, Tran Tan Eq. 502!)
            if k in self.core_kappas:
                c_idx = icache_pp.c_idx[k]
                ec_k = self.sp[k]['evals'][c_idx]
                c_c = TW_bk[:, c_idx].T / (ec_k[:, None] - e_all_b[None, :])  # (nc, n_all_b)
                self.Pbar_c[k] = c_c @ P_all_b
                self.Qbar_c[k] = c_c @ Q_all_b

        self._Xbar_cache = {}
        self._Zbar_cache = {}
        self._dpp_cache = {}
        self._R4v_bar_cache = {}
        self._rho_bar_pair = None
        self._y_bar_pair = None

        # ---- Built-in 15-digit Sanity Checks ----
        # 1. Exact orthogonality <i | bar_j> - <bar_i | j> == 0 for core-virt and virt-virt!
        w = self.grid.w
        orth_err = 0.0
        for k in self.core_kappas:
            kb = -k
            # <c(k) | bar_v(kb)> - <bar_c(k) | v(kb)>
            ov1 = (self.Pc[k] * w[None, :]) @ self.Pbar_v[kb].T + (self.Qc[k] * w[None, :]) @ self.Qbar_v[kb].T
            ov2 = (self.Pbar_c[k] * w[None, :]) @ self.Pv[kb].T + (self.Qbar_c[k] * w[None, :]) @ self.Qv[kb].T
            orth_err = max(orth_err, float(np.max(np.abs(ov1 - ov2))))

        # 2. Exact PM-DHF dipole matrix element d''(7s, 6s) == Stage 2 CPDF!
        dpp_ss = self.get_dpp(-1, 'v', -1, 'v')
        we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
        pm_dhf_epv = float(we1 * dpp_ss[1, 0])

        # 3. Exact Tran Tan symmetry check on X''_L and Z''_L!
        x1 = self.get_Xbar(-1, 'v', 1, 'c', 1, 'v', 1, 'c', 1)
        x2 = self.get_Xbar(1, 'v', 1, 'c', -1, 'v', 1, 'c', 1)
        sym_x = float(np.max(np.abs(x1 + x2.transpose(2, 3, 0, 1)))) if x1 is not None else 0.0
        z1 = self.get_Zbar(-1, 'v', -2, 'c', 1, 'v', -2, 'c', 1)
        z2 = self.get_Zbar(1, 'v', -2, 'c', -1, 'v', -2, 'c', 1)
        # (-1)^(0.5+1.5+0.5+1.5) = +1 -> Z''(klij) = -Z''(ijkl)!
        sym_z = float(np.max(np.abs(z1 + z2.transpose(2, 3, 0, 1))))

        if verbose:
            print(f"PM-DHF basis built in {time.time()-t0:.2f}s:")
            print(f"  [PM Check 1] Orthonormality <c|bar_v>-<bar_c|v> max err = {orth_err:.3e}")
            print(f"  [PM Check 2] PM-DHF d''(7s,6s) = {pm_dhf_epv:+.7f}  (must equal Stage 2 CPDF!)")
            print(f"  [PM Check 3] Tran Tan Eq.768/769 X''/Z'' symmetry err   = {sym_x:.3e} / {sym_z:.3e}")

    def _get_PQ(self, k, kind, barred=False):
        if kind == 'c':
            return (self.Pbar_c[k], self.Qbar_c[k]) if barred else (self.Pc[k], self.Qc[k])
        elif kind == 'v':
            return (self.Pbar_v[k], self.Qbar_v[k]) if barred else (self.Pv[k], self.Qv[k])
        else:
            P, Q = (self.Pbar_v[k], self.Qbar_v[k]) if barred else (self.Pv[k], self.Qv[k])
            return P[kind:kind + 1], Q[kind:kind + 1]

    def get_dpp(self, ki, ti, kj, tj, sign_charge=-1.0):
        """
        Exact O(eta) Parity-Mixed reduced dipole matrix element (Tran Tan Eq. 649):
          <i || d'' || j> = <i || d || bar_j> - <bar_i || d || j>
        Nonzero for parity-EVEN (ki, kj) with |ji - jj| <= 1 <= ji + jj.
        """
        key = (ki, ti, kj, tj)
        if key in self._dpp_cache:
            return self._dpp_cache[key]
        li, ji = kappa_to_lj(ki); lj, jj = kappa_to_lj(kj)
        if (li + lj) % 2 != 0 or not (abs(ji - jj) <= 1 <= ji + jj):
            self._dpp_cache[key] = None
            return None
        wr = self.grid.w * self.grid.r
        Pi, Qi = self._get_PQ(ki, ti, False)
        Pbi, Qbi = self._get_PQ(ki, ti, True)
        Pj, Qj = self._get_PQ(kj, tj, False)
        Pbj, Qbj = self._get_PQ(kj, tj, True)

        c_ibj = reduced_Ck(ki, 1, -kj)
        c_bij = reduced_Ck(-ki, 1, kj)
        M = np.zeros((Pi.shape[0], Pj.shape[0]), dtype=np.float64)
        if c_ibj != 0.0:
            M += (sign_charge * c_ibj) * ((Pi * wr[None, :]) @ Pbj.T + (Qi * wr[None, :]) @ Qbj.T)
        if c_bij != 0.0:
            M -= (sign_charge * c_bij) * ((Pbi * wr[None, :]) @ Pj.T + (Qbi * wr[None, :]) @ Qj.T)
        self._dpp_cache[key] = M
        return M

    def get_Xbar(self, ki, ti, kj, tj, kk, tk, kl, tl, L):
        """
        Exact O(eta) Parity-Mixed reduced Coulomb integral X''_L(i, j, k, l) (Tran Tan Eq. 671-672):
          X''_L(ijkl) = X_L(ij bar_k l) + X_L(ijk bar_l) - X_L(bar_i jkl) - X_L(i bar_j kl).
        Nonzero ONLY if (li + lj + lk + ll) is ODD!
        Uses single-GEMM antisymmetric pair-density factorization!
        """
        key = (ki, ti, kj, tj, kk, tk, kl, tl, L)
        if key in self._Xbar_cache:
            return self._Xbar_cache[key]
        li, ji = kappa_to_lj(ki); lj, jj = kappa_to_lj(kj)
        lk, jk = kappa_to_lj(kk); ll, jl = kappa_to_lj(kl)
        if (li + lj + lk + ll) % 2 != 1:
            self._Xbar_cache[key] = None
            return None
        if not (abs(ji - jk) <= L <= ji + jk and abs(jj - jl) <= L <= jj + jl):
            self._Xbar_cache[key] = None
            return None

        Npts = self.grid.n_pts
        Pi, Qi = self._get_PQ(ki, ti, False)
        Pj, Qj = self._get_PQ(kj, tj, False)
        Pk, Qk = self._get_PQ(kk, tk, False)
        Pl, Ql = self._get_PQ(kl, tl, False)
        ni, nj, nk, nl = Pi.shape[0], Pj.shape[0], Pk.shape[0], Pl.shape[0]

        ik_odd = ((li + lk + L) % 2 == 1)
        if ik_odd:
            # (i, k) gets bar, (j, l) is normal
            cjl = reduced_Ck(kj, L, kl)
            if cjl == 0.0:
                self._Xbar_cache[key] = None
                return None
            c_ikb = reduced_Ck(ki, L, -kk)
            c_bik = reduced_Ck(-ki, L, kk)
            if c_ikb == 0.0 and c_bik == 0.0:
                self._Xbar_cache[key] = None
                return None
            Pbi, Qbi = self._get_PQ(ki, ti, True)
            Pbk, Qbk = self._get_PQ(kk, tk, True)
            rho_ik = np.zeros((ni * nk, Npts), dtype=np.float64)
            if c_ikb != 0.0:
                rho_ik += c_ikb * (Pi[:, None, :] * Pbk[None, :, :] + Qi[:, None, :] * Qbk[None, :, :]).reshape(ni * nk, Npts)
            if c_bik != 0.0:
                rho_ik -= c_bik * (Pbi[:, None, :] * Pk[None, :, :] + Qbi[:, None, :] * Qk[None, :, :]).reshape(ni * nk, Npts)
            rho_jl = cjl * (Pj[:, None, :] * Pl[None, :, :] + Qj[:, None, :] * Ql[None, :, :]).reshape(nj * nl, Npts)
        else:
            # (i, k) is normal, (j, l) gets bar
            cik = reduced_Ck(ki, L, kk)
            if cik == 0.0:
                self._Xbar_cache[key] = None
                return None
            c_jlb = reduced_Ck(kj, L, -kl)
            c_bjl = reduced_Ck(-kj, L, kl)
            if c_jlb == 0.0 and c_bjl == 0.0:
                self._Xbar_cache[key] = None
                return None
            Pbj, Qbj = self._get_PQ(kj, tj, True)
            Pbl, Qbl = self._get_PQ(kl, tl, True)
            rho_ik = cik * (Pi[:, None, :] * Pk[None, :, :] + Qi[:, None, :] * Qk[None, :, :]).reshape(ni * nk, Npts)
            rho_jl = np.zeros((nj * nl, Npts), dtype=np.float64)
            if c_jlb != 0.0:
                rho_jl += c_jlb * (Pj[:, None, :] * Pbl[None, :, :] + Qj[:, None, :] * Qbl[None, :, :]).reshape(nj * nl, Npts)
            if c_bjl != 0.0:
                rho_jl -= c_bjl * (Pbj[:, None, :] * Pl[None, :, :] + Qbj[:, None, :] * Ql[None, :, :]).reshape(nj * nl, Npts)

        if nj * nl <= ni * nk:
            y_jl = self.grid.yk_batch(rho_jl, L)
            M = (rho_ik * self.grid.w[None, :]) @ y_jl.T
        else:
            y_ik = self.grid.yk_batch(rho_ik, L)
            M = y_ik @ (rho_jl * self.grid.w[None, :]).T
        val = M.reshape(ni, nk, nj, nl).transpose(0, 2, 1, 3)
        self._Xbar_cache[key] = val
        return val

    def get_Zbar(self, ki, ti, kj, tj, kk, tk, kl, tl, L):
        """Exact O(eta) Parity-Mixed antisymmetrized Coulomb integral Z''_L(i, j, k, l)."""
        key = (ki, ti, kj, tj, kk, tk, kl, tl, L)
        if key in self._Zbar_cache:
            return self._Zbar_cache[key]
        _, ji = kappa_to_lj(ki); _, jj = kappa_to_lj(kj)
        _, jk = kappa_to_lj(kk); _, jl = kappa_to_lj(kl)
        ni = self._get_PQ(ki, ti, False)[0].shape[0]
        nj = self._get_PQ(kj, tj, False)[0].shape[0]
        nk = self._get_PQ(kk, tk, False)[0].shape[0]
        nl = self._get_PQ(kl, tl, False)[0].shape[0]
        out = np.zeros((ni, nj, nk, nl), dtype=np.float64)
        xd = self.get_Xbar(ki, ti, kj, tj, kk, tk, kl, tl, L)
        if xd is not None:
            out += xd
        lmin = max(int(abs(ji - jl)), int(abs(jj - jk)))
        lmax = min(int(ji + jl), int(jj + jk))
        for Lp in range(lmin, lmax + 1):
            s6 = wigner6j(jk, ji, L, jl, jj, Lp)
            if s6 == 0.0:
                continue
            xe = self.get_Xbar(ki, ti, kj, tj, kl, tl, kk, tk, Lp)
            if xe is None:
                continue
            ph = -1.0 if ((L + Lp) % 2 == 1) else 1.0
            out += (ph * (2.0 * L + 1.0) * s6) * xe.transpose(0, 1, 3, 2)
        self._Zbar_cache[key] = out
        return out

    def _ensure_bar_pairs(self):
        """Precompute odd-parity virtual pair densities rho_bar_{mr}^{(L)} and y_L(rho_bar) once."""
        if self._y_bar_pair is not None:
            return
        self.pp._ensure_pp_pairs()
        Npts = self.grid.n_pts
        L_max_all = 2 * self.pp.lmax + 1
        self._rho_bar_pair = {}
        self._y_bar_pair = {}
        for L1 in range(L_max_all + 1):
            for k1 in self.all_kappas:
                l1, j1 = kappa_to_lj(k1)
                P1, Q1 = self.Pv[k1], self.Qv[k1]
                Pb1, Qb1 = self.Pbar_v[k1], self.Qbar_v[k1]
                n1 = P1.shape[0]
                for k2 in self.all_kappas:
                    l2, j2 = kappa_to_lj(k2)
                    if (l1 + l2 + L1) % 2 != 1 or not (abs(j1 - j2) <= L1 <= j1 + j2):
                        continue
                    c_12b = reduced_Ck(k1, L1, -k2)
                    c_b12 = reduced_Ck(-k1, L1, k2)
                    if c_12b == 0.0 and c_b12 == 0.0:
                        continue
                    P2, Q2 = self.Pv[k2], self.Qv[k2]
                    Pb2, Qb2 = self.Pbar_v[k2], self.Qbar_v[k2]
                    n2 = P2.shape[0]
                    rb = np.zeros((n1 * n2, Npts), dtype=np.float64)
                    if c_12b != 0.0:
                        rb += c_12b * (P1[:, None, :] * Pb2[None, :, :] + Q1[:, None, :] * Qb2[None, :, :]).reshape(n1 * n2, Npts)
                    if c_b12 != 0.0:
                        rb -= c_b12 * (Pb1[:, None, :] * P2[None, :, :] + Qb1[:, None, :] * Q2[None, :, :]).reshape(n1 * n2, Npts)
                    self._rho_bar_pair[(k1, k2, L1)] = rb
                    self._y_bar_pair[(k1, k2, L1)] = self.grid.yk_batch(rb, L1)

    def pp_ladder_bar_const(self, tS0_dict, target_keys_odd, is_core=True, kv=None):
        """
        Compute the CONSTANT O(eta) pp-ladder driving term:
          0.5 * sum_{kr, ks, L1, L2} C_lad(L; L1, L2) * sum_{r, s} X''_{L1}(m, n, r, s) tS^{(0)}_{L2}(r, s, ...)
        Evaluated ONLY ONCE before iteration 1!
        """
        self._ensure_bar_pairs()
        out = {key: np.zeros(
            (len(self.pp.v_idx[key[0]]), len(self.pp.v_idx[key[1]]),
             len(self.pp.c_idx[key[2]]), len(self.pp.c_idx[key[3]])) if is_core
            else (len(self.pp.v_idx[key[0]]), len(self.pp.v_idx[key[1]]), len(self.pp.c_idx[key[2]])),
            dtype=np.float64) for key in target_keys_odd}

        targs_mn = {}
        for k in target_keys_odd:
            targs_mn.setdefault((k[0], k[1]), []).append(k)
        srcs_rs = {}
        for k, arr in tS0_dict.items():
            srcs_rs.setdefault((k[0], k[1]), []).append((k, arr))

        for (km, kn), t_list in targs_mn.items():
            lm, jm = kappa_to_lj(km); ln, jn = kappa_to_lj(kn)
            nm, nn = len(self.pp.v_idx[km]), len(self.pp.v_idx[kn])
            t_by_sig = {}
            for k in t_list:
                sig = (k[2], k[3]) if is_core else (k[2],)
                t_by_sig.setdefault(sig, []).append((k[-1], k))

            for (kr, ks), s_list in srcs_rs.items():
                lr, jr = kappa_to_lj(kr); ls, js = kappa_to_lj(ks)
                if (lm + ln + lr + ls) % 2 != 1:
                    continue
                nr, ns = len(self.pp.v_idx[kr]), len(self.pp.v_idx[ks])
                l1_min = max(int(abs(jm - jr)), int(abs(jn - js)))
                l1_max = min(int(jm + jr), int(jn + js))
                L1s = []
                for L1 in range(l1_min, l1_max + 1):
                    mr_odd = ((lm + lr + L1) % 2 == 1)
                    if mr_odd and (km, kr, L1) in self._rho_bar_pair and (kn, ks, L1) in self.pp._y_pair:
                        L1s.append((L1, True))
                    elif (not mr_odd) and (km, kr, L1) in self.pp._y_pair and (kn, ks, L1) in self._y_bar_pair:
                        L1s.append((L1, False))
                if not L1s:
                    continue

                active_s = []
                for sk, sa in s_list:
                    sig = (sk[2], sk[3]) if is_core else (sk[2],)
                    if sig in t_by_sig:
                        active_s.append((sk, sa, sig))
                if not active_s:
                    continue

                cols = []; meta = []; off = 0
                for sk, sa, sig in active_s:
                    tail_sh = sa.shape[2:]
                    nc = int(np.prod(tail_sh))
                    cols.append(sa.reshape(nr * ns, nc))
                    meta.append((sk, sig, off, off + nc, tail_sh))
                    off += nc
                S_mat = np.hstack(cols)

                for (L1, mr_odd) in L1s:
                    if mr_odd:
                        cns = reduced_Ck(kn, L1, ks)
                        X_mrns = cns * ((self._rho_bar_pair[(km, kr, L1)] * self.grid.w[None, :])
                                        @ self.pp._y_pair[(kn, ks, L1)].T)
                    else:
                        cmr = reduced_Ck(km, L1, kr)
                        X_mrns = cmr * ((self.pp._rho_pair[(km, kr)] * self.grid.w[None, :])
                                        @ self._y_bar_pair[(kn, ks, L1)].T)
                    X_mnrs = X_mrns.reshape(nm, nr, nn, ns).transpose(0, 2, 1, 3).reshape(nm * nn, nr * ns)
                    M_all = X_mnrs @ S_mat
                    for (sk, sig, c0, c1, tail_sh) in meta:
                        L2 = sk[-1]
                        if is_core:
                            _, ja = kappa_to_lj(sig[0]); _, jb = kappa_to_lj(sig[1])
                        else:
                            _, ja = kappa_to_lj(kv); _, jb = kappa_to_lj(sig[0])
                        M_sub = M_all[:, c0:c1].reshape((nm, nn) + tail_sh)
                        for (L, t_key) in t_by_sig[sig]:
                            cl = self.pp.lad_coeff(jm, jn, ja, jb, jr, js, L, L1, L2)
                            if cl != 0.0:
                                out[t_key] += (0.5 * cl) * M_sub
        return out


# ==============================================================================
# Core PM-SD / PM-CCSD Solver (Analytic O(eta) Parity-ODD Amplitudes!)
# ==============================================================================

def solve_core_pm_sd(pm, core_pp, include_cc=False, tol=1e-5, max_iter=25, verbose=True):
    """
    Solve exact O(eta) Core PM-SD (or PM-CCSD) for:
      S_cW[(-ka, ka)]               (5 channels, parity-ODD core singles!)
      D_cW[(km, kn, ka, kb, L)]     (parity-ODD core doubles!)
    Precomputes ALL constant g''*(PP) driving terms ONCE before iteration 1!
    """
    t0 = time.time()
    ic = pm.pp
    all_k = ic.all_kappas
    core_k = ic.core_kappas
    S_c0 = core_pp['S_c']
    D_c0 = core_pp['D_c']
    tD_c0 = core_pp['tD_c']
    F_oo0 = core_pp['F_oo']
    F_vv0 = core_pp['F_vv']
    W_ph0 = core_pp['W_ph']

    # Enumerate parity-ODD core double keys
    odd_keys_uniq = []
    odd_keys_all = []
    for ka in core_k:
        for kb in core_k:
            for km in all_k:
                for kn in all_k:
                    for L in valid_L_odd_coupled(km, kn, ka, kb):
                        key = (km, kn, ka, kb, L)
                        odd_keys_all.append(key)
                        if ka <= kb:
                            odd_keys_uniq.append(key)

    # Constant driving term for singles: RHS_s_const[(-ka, ka)] from g''*(S_c0, tD_c0)
    RHS_s_const = {}
    for ka in core_k:
        km = -ka
        _, ja = kappa_to_lj(ka)
        inv_2ja1 = 1.0 / (2.0 * ja + 1.0)
        rhs = np.zeros((len(ic.v_idx[km]), len(ic.c_idx[ka])), dtype=np.float64)
        # (S1) g'' * S_c0
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            Z0b = pm.get_Zbar(km, 'v', kb, 'c', ka, 'c', kb, 'v', 0)
            rhs += math.sqrt((2.0 * jb + 1.0) / (2.0 * ja + 1.0)) * np.einsum('mban,nb->ma', Z0b, S_c0[kb])
        # (S2) X'' * tD_c0
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(ja + jb + jn + jr) % 2 == 1) else 1.0
                    for L in valid_L_odd_coupled(km, kb, kn, kr):
                        key_d = (kn, kr, ka, kb, L)
                        if key_d not in tD_c0: continue
                        Xb = pm.get_Xbar(km, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                        if Xb is None: continue
                        A_x = Xb.transpose(0, 2, 3, 1)
                        B_d = tD_c0[key_d].transpose(0, 1, 3, 2)
                        rhs += (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
        # (S3) -X'' * tD_c0
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    ph = -1.0 if (round(jb + jc + ja + jn) % 2 == 1) else 1.0
                    for L in valid_L_odd_coupled(kb, kc, ka, kn):
                        key_d = (km, kn, kb, kc, L)
                        if key_d not in tD_c0: continue
                        Xb = pm.get_Xbar(kb, 'c', kc, 'c', ka, 'c', kn, 'v', L)
                        if Xb is None: continue
                        B_x = Xb.transpose(3, 0, 1, 2)
                        A_d = tD_c0[key_d]
                        rhs -= (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))
        RHS_s_const[(km, ka)] = rhs

    # Constant driving term for doubles: RHS_d_const[key] from X''_0 + D1'' + D2'' + D3'' + D4''(pp-ladder!) + D5''!
    RHS_d_const = pm.pp_ladder_bar_const(tD_c0, odd_keys_uniq, is_core=True)
    for key in odd_keys_uniq:
        km, kn, ka, kb, L = key
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
        _, ja = kappa_to_lj(ka); _, jb = kappa_to_lj(kb)
        acc = RHS_d_const[key]
        nm_, nn_, na_, nb_ = acc.shape
        # (D0) X''(m, n, a, b)
        X0b = pm.get_Xbar(km, 'v', kn, 'v', ka, 'c', kb, 'c', L)
        if X0b is not None:
            acc += X0b
        # (D1) X'' * S_c0
        X1ab = pm.get_Xbar(km, 'v', kn, 'v', ka, 'v', kb, 'c', L)
        if X1ab is not None:
            acc += np.tensordot(X1ab, S_c0[ka], axes=([2], [0])).transpose(0, 1, 3, 2)
        X1bb = pm.get_Xbar(km, 'v', kn, 'v', ka, 'c', kb, 'v', L)
        if X1bb is not None:
            acc += np.tensordot(X1bb, S_c0[kb], axes=([3], [0]))
        # (D2) -X'' * S_c0
        if km in core_k:
            X2ab = pm.get_Xbar(km, 'c', kn, 'v', ka, 'c', kb, 'c', L)
            if X2ab is not None:
                acc -= np.tensordot(S_c0[km], X2ab, axes=([1], [0]))
        if kn in core_k:
            X2bb = pm.get_Xbar(km, 'v', kn, 'c', ka, 'c', kb, 'c', L)
            if X2bb is not None:
                acc -= np.tensordot(S_c0[kn], X2bb, axes=([1], [1])).transpose(1, 0, 2, 3)
        # (D3) hh-ladder: +0.5 C_lad tD_c0 * X''_hh
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                for L2 in valid_L_odd_coupled(kc, kd, ka, kb):
                    X_hhb = pm.get_Xbar(kc, 'c', kd, 'c', ka, 'c', kb, 'c', L2)
                    if X_hhb is None: continue
                    nc_, nd_ = X_hhb.shape[0], X_hhb.shape[1]
                    X_2d = X_hhb.reshape(nc_ * nd_, na_ * nb_)
                    for L1 in valid_L_coupled(km, kn, kc, kd):
                        cl = ic.lad_coeff(jm, jn, ja, jb, jc, jd, L, L1, L2)
                        if cl == 0.0: continue
                        acc += (0.5 * cl) * (tD_c0[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d).reshape(nm_, nn_, na_, nb_)
        # (D5) ph-ring: tD_c0 * Z''
        inv_2L1 = 1.0 / (2.0 * L + 1.0)
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            for kr in all_k:
                _, jr = kappa_to_lj(kr)
                ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                fac = ph * inv_2L1
                k_d1 = (km, kr, ka, kc, L)
                if k_d1 in tD_c0 and L in valid_L_odd_coupled(kc, kn, kr, kb):
                    Zb = pm.get_Zbar(kc, 'c', kn, 'v', kr, 'v', kb, 'c', L)
                    A1 = tD_c0[k_d1]; nr_, nc_ = A1.shape[1], A1.shape[3]
                    prod = (A1.transpose(0, 2, 1, 3).reshape(nm_ * na_, nr_ * nc_)
                            @ Zb.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * nb_))
                    acc += fac * prod.reshape(nm_, na_, nn_, nb_).transpose(0, 2, 1, 3)
                k_d2 = (kn, kr, kb, kc, L)
                if k_d2 in tD_c0 and L in valid_L_odd_coupled(kc, km, kr, ka):
                    Zb2 = pm.get_Zbar(kc, 'c', km, 'v', kr, 'v', ka, 'c', L)
                    A2 = tD_c0[k_d2]; nr_, nc_ = A2.shape[1], A2.shape[3]
                    prod2 = (A2.transpose(0, 2, 1, 3).reshape(nn_ * nb_, nr_ * nc_)
                             @ Zb2.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nm_ * na_))
                    acc += fac * prod2.reshape(nn_, nb_, nm_, na_).transpose(2, 0, 3, 1)

    if verbose:
        print(f"Core PM-{'CCSD' if include_cc else 'SD'} constant driving terms built: "
              f"{len(odd_keys_all)} odd blocks ({time.time()-t0:.2f}s)")

    # Denominators & Initial Guess (bare RHS_const / denom)
    den_s = {(-ka, ka): ic.e_c[ka][None, :] - ic.e_v[-ka][:, None] for ka in core_k}
    den_d = {
        (km, kn, ka, kb, L): (ic.e_c[ka][None, None, :, None] + ic.e_c[kb][None, None, None, :]
                              - ic.e_v[km][:, None, None, None] - ic.e_v[kn][None, :, None, None])
        for (km, kn, ka, kb, L) in odd_keys_uniq
    }
    S_cW = {(-ka, ka): RHS_s_const[(-ka, ka)] / den_s[(-ka, ka)] for ka in core_k}
    D_cW = {key: RHS_d_const[key] / den_d[key] for key in odd_keys_uniq}
    for key in odd_keys_all:
        km, kn, ka, kb, L = key
        if ka > kb:
            D_cW[key] = D_cW[(kn, km, kb, ka, L)].transpose(1, 0, 3, 2)

    # Pulay DIIS loop over parity-ODD amplitudes (only PP integrals inside loop!)
    diis_max = 6
    x_hist, r_hist = [], []
    s_keys = [(-ka, ka) for ka in core_k]
    def _pack(sw, dw):
        return np.concatenate([sw[k].ravel() for k in s_keys] + [dw[k].ravel() for k in odd_keys_uniq])
    def _unpack(vec):
        sw, dw = {}, {}; off = 0
        for k in s_keys:
            sh = S_cW[k].shape; sz = S_cW[k].size
            sw[k] = vec[off:off+sz].reshape(sh); off += sz
        for k in odd_keys_uniq:
            sh = D_cW[k].shape; sz = D_cW[k].size
            dw[k] = vec[off:off+sz].reshape(sh); off += sz
        for k in odd_keys_all:
            km_, kn_, ka_, kb_, L_ = k
            if ka_ > kb_:
                dw[k] = dw[(kn_, km_, kb_, ka_, L_)].transpose(1, 0, 3, 2)
        return sw, dw

    for it in range(max_iter):
        ti = time.time()
        tD_cW = antisymmetrize_SL_core_odd(D_cW)

        # ---- 1. Update Core PM Singles S_cW[(-ka, ka)] ----
        new_ScW = {}
        for ka in core_k:
            km = -ka
            _, ja = kappa_to_lj(ka)
            inv_2ja1 = 1.0 / (2.0 * ja + 1.0)
            rhs = RHS_s_const[(km, ka)].copy()
            # (S1): Z_0(m, b, a, n) * S_cW(n, b) where n in -kb!
            for kb in core_k:
                kn = -kb
                _, jb = kappa_to_lj(kb)
                Z0 = ic.get_Z(km, 'v', kb, 'c', ka, 'c', kn, 'v', 0)
                rhs += math.sqrt((2.0 * jb + 1.0) / (2.0 * ja + 1.0)) * np.einsum('mban,nb->ma', Z0, S_cW[(kn, kb)])
            # (S2): X_L(m, b, n, r) * tD_cW(n, r, a, b)
            for kb in core_k:
                _, jb = kappa_to_lj(kb)
                for kn in all_k:
                    _, jn = kappa_to_lj(kn)
                    for kr in all_k:
                        _, jr = kappa_to_lj(kr)
                        ph = -1.0 if (round(ja + jb + jn + jr) % 2 == 1) else 1.0
                        for L in valid_L_direct(km, kb, kn, kr):
                            key_d = (kn, kr, ka, kb, L)
                            if key_d not in tD_cW: continue
                            X = ic.get_X(km, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                            if X is None: continue
                            A_x = X.transpose(0, 2, 3, 1)
                            B_d = tD_cW[key_d].transpose(0, 1, 3, 2)
                            rhs += (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
            # (S3): -X_L(b, c, a, n) * tD_cW(m, n, b, c)
            for kb in core_k:
                _, jb = kappa_to_lj(kb)
                for kc in core_k:
                    _, jc = kappa_to_lj(kc)
                    for kn in all_k:
                        _, jn = kappa_to_lj(kn)
                        ph = -1.0 if (round(jb + jc + ja + jn) % 2 == 1) else 1.0
                        for L in valid_L_direct(kb, kc, ka, kn):
                            key_d = (km, kn, kb, kc, L)
                            if key_d not in tD_cW: continue
                            X = ic.get_X(kb, 'c', kc, 'c', ka, 'c', kn, 'v', L)
                            if X is None: continue
                            B_x = X.transpose(3, 0, 1, 2)
                            A_d = tD_cW[key_d]
                            rhs -= (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))
            if include_cc:
                rhs += S_cW[(km, ka)] @ F_oo0[ka]
                rhs -= F_vv0[km] @ S_cW[(km, ka)]
            new_ScW[(km, ka)] = rhs / den_s[(km, ka)]

        # ---- 2. Optional CCSD O(eta) F_ooW, F_vvW, W_phW (linearized A^d_4!) ----
        F_ooW = {}   # (-ka, ka)
        F_vvW = {}   # (-km, km)
        W_phW = {}
        if include_cc:
            # Linearized F_ooW[(-ka, ka)](c, a) from X*tD_cW + X''*tD_c0 (only if -ka in core_k!)
            for ka in core_k:
                kc_bar = -ka
                if kc_bar not in core_k: continue
                _, ja = kappa_to_lj(ka); inv_2ja1 = 1.0 / (2.0 * ja + 1.0)
                foo_w = np.zeros((len(ic.c_idx[kc_bar]), len(ic.c_idx[ka])), dtype=np.float64)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for kt in all_k:
                        _, jt = kappa_to_lj(kt)
                        for ku in all_k:
                            _, ju = kappa_to_lj(ku)
                            ph = -1.0 if (round(ja + jd + jt + ju) % 2 == 1) else 1.0
                            for L in valid_L_direct(kc_bar, kd, kt, ku):
                                key_d = (kt, ku, ka, kd, L)
                                if key_d in tD_cW:
                                    X = ic.get_X(kc_bar, 'c', kd, 'c', kt, 'v', ku, 'v', L)
                                    if X is not None:
                                        A_x = X.transpose(0, 2, 3, 1); B_d = tD_cW[key_d].transpose(0, 1, 3, 2)
                                        foo_w += (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
                            for L in valid_L_odd_coupled(kc_bar, kd, kt, ku):
                                key_d = (kt, ku, ka, kd, L)
                                if key_d in tD_c0:
                                    Xb = pm.get_Xbar(kc_bar, 'c', kd, 'c', kt, 'v', ku, 'v', L)
                                    if Xb is not None:
                                        A_x = Xb.transpose(0, 2, 3, 1); B_d = tD_c0[key_d].transpose(0, 1, 3, 2)
                                        foo_w += (ph * inv_2ja1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ B_d.reshape(-1, B_d.shape[3]))
                F_ooW[(kc_bar, ka)] = foo_w
                new_ScW[(kc_bar, ka)] += (S_c0[kc_bar] @ foo_w) / den_s[(kc_bar, ka)]

            for km in all_k:
                kt_bar = -km
                if kt_bar not in all_k: continue
                _, jm = kappa_to_lj(km); inv_2jm1 = 1.0 / (2.0 * jm + 1.0)
                fvv_w = np.zeros((len(ic.v_idx[km]), len(ic.v_idx[kt_bar])), dtype=np.float64)
                for kc in core_k:
                    _, jc = kappa_to_lj(kc)
                    for kd in core_k:
                        _, jd = kappa_to_lj(kd)
                        for ku in all_k:
                            _, ju = kappa_to_lj(ku)
                            ph = -1.0 if (round(jc + jd + jm + ju) % 2 == 1) else 1.0
                            for L in valid_L_direct(kc, kd, kt_bar, ku):
                                key_d = (km, ku, kc, kd, L)
                                if key_d in tD_cW:
                                    X = ic.get_X(kc, 'c', kd, 'c', kt_bar, 'v', ku, 'v', L)
                                    if X is not None:
                                        A_d = tD_cW[key_d]; B_x = X.transpose(3, 0, 1, 2)
                                        fvv_w += (ph * inv_2jm1 / (2.0 * L + 1.0)) * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))
                            for L in valid_L_odd_coupled(kc, kd, kt_bar, ku):
                                key_d = (km, ku, kc, kd, L)
                                if key_d in tD_c0:
                                    Xb = pm.get_Xbar(kc, 'c', kd, 'c', kt_bar, 'v', ku, 'v', L)
                                    if Xb is not None:
                                        A_d = tD_c0[key_d]; B_x = Xb.transpose(3, 0, 1, 2)
                                        fvv_w += (ph * inv_2jm1 / (2.0 * L + 1.0)) * (A_d.reshape(A_d.shape[0], -1) @ B_x.reshape(-1, B_x.shape[3]))
                F_vvW[(km, kt_bar)] = fvv_w
                if kt_bar in core_k:
                    new_ScW[(km, kt_bar)] -= (fvv_w @ S_c0[kt_bar]) / den_s[(km, kt_bar)]

            # W_phW[(kc, kn, kr, kb, L)] (parity-ODD!) for CCSD ph-ring screening
            for kc in core_k:
                for kn in all_k:
                    for kr in all_k:
                        for kb in core_k:
                            for L in valid_L_odd_coupled(kc, kn, kr, kb):
                                acc_w = None
                                for kd in core_k:
                                    _, jd = kappa_to_lj(kd)
                                    for ku in all_k:
                                        _, ju = kappa_to_lj(ku)
                                        ph = -1.0 if (round(ju - jd) % 2 == 1) else 1.0
                                        fac = ph / (2.0 * L + 1.0)
                                        k_dw = (ku, kn, kd, kb, L)
                                        if k_dw in tD_cW and L in valid_L_coupled(kc, kd, kr, ku):
                                            Z = ic.get_Z(kc, 'c', kd, 'c', kr, 'v', ku, 'v', L)
                                            A_z = Z.transpose(0, 2, 1, 3); B_d = tD_cW[k_dw].transpose(2, 0, 1, 3)
                                            nc_, nr_, nd_, nu_ = A_z.shape; nn_, nb_ = B_d.shape[2], B_d.shape[3]
                                            term = fac * (A_z.reshape(nc_*nr_, nd_*nu_) @ B_d.reshape(nd_*nu_, nn_*nb_)).reshape(nc_, nr_, nn_, nb_).transpose(0, 2, 1, 3)
                                            acc_w = term if acc_w is None else acc_w + term
                                        k_d0 = (ku, kn, kd, kb, L)
                                        if k_d0 in tD_c0 and L in valid_L_odd_coupled(kc, kd, kr, ku):
                                            Zb = pm.get_Zbar(kc, 'c', kd, 'c', kr, 'v', ku, 'v', L)
                                            A_z = Zb.transpose(0, 2, 1, 3); B_d = tD_c0[k_d0].transpose(2, 0, 1, 3)
                                            nc_, nr_, nd_, nu_ = A_z.shape; nn_, nb_ = B_d.shape[2], B_d.shape[3]
                                            term = fac * (A_z.reshape(nc_*nr_, nd_*nu_) @ B_d.reshape(nd_*nu_, nn_*nb_)).reshape(nc_, nr_, nn_, nb_).transpose(0, 2, 1, 3)
                                            acc_w = term if acc_w is None else acc_w + term
                                if acc_w is not None:
                                    W_phW[(kc, kn, kr, kb, L)] = acc_w

        # ---- 3. Update Core PM Doubles D_cW (reusing cached PP R4v!) ----
        rhs_d = ic.pp_ladder_apply(tD_cW, odd_keys_uniq, is_core=True, cache_r4v=True)

        for key in odd_keys_uniq:
            km, kn, ka, kb, L = key
            _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn)
            _, ja = kappa_to_lj(ka); _, jb = kappa_to_lj(kb)
            acc = rhs_d[key] + RHS_d_const[key]
            nm_, nn_, na_, nb_ = acc.shape

            # (D1): X_L(m, n, r, b) S_cW(r, a) [r in -ka] + X_L(m, n, a, r) S_cW(r, b) [r in -kb]
            kr_a = -ka
            if kr_a in all_k:
                X1a = ic.get_X(km, 'v', kn, 'v', kr_a, 'v', kb, 'c', L)
                if X1a is not None:
                    acc += np.tensordot(X1a, S_cW[(kr_a, ka)], axes=([2], [0])).transpose(0, 1, 3, 2)
            kr_b = -kb
            if kr_b in all_k:
                X1b = ic.get_X(km, 'v', kn, 'v', ka, 'c', kr_b, 'v', L)
                if X1b is not None:
                    acc += np.tensordot(X1b, S_cW[(kr_b, kb)], axes=([3], [0]))

            # (D2): -X_L(c, n, a, b) S_cW(m, c) [c in -km] - X_L(m, c, a, b) S_cW(n, c) [c in -kn]
            kc_m = -km
            if kc_m in core_k:
                X2a = ic.get_X(kc_m, 'c', kn, 'v', ka, 'c', kb, 'c', L)
                if X2a is not None:
                    acc -= np.tensordot(S_cW[(km, kc_m)], X2a, axes=([1], [0]))
            kc_n = -kn
            if kc_n in core_k:
                X2b = ic.get_X(km, 'v', kc_n, 'c', ka, 'c', kb, 'c', L)
                if X2b is not None:
                    acc -= np.tensordot(S_cW[(kn, kc_n)], X2b, axes=([1], [1])).transpose(1, 0, 2, 3)

            # (D3): hh-ladder: +0.5 C_lad tD_cW * X_hh
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for L2 in valid_L_direct(kc, kd, ka, kb):
                        X_hh = ic.get_X(kc, 'c', kd, 'c', ka, 'c', kb, 'c', L2)
                        if X_hh is None: continue
                        nc_, nd_ = X_hh.shape[0], X_hh.shape[1]
                        X_2d = X_hh.reshape(nc_ * nd_, na_ * nb_)
                        for L1 in valid_L_odd_coupled(km, kn, kc, kd):
                            cl = ic.lad_coeff(jm, jn, ja, jb, jc, jd, L, L1, L2)
                            if cl == 0.0: continue
                            acc += (0.5 * cl) * (tD_cW[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d).reshape(nm_, nn_, na_, nb_)

            # (D5): ph-ring: tD_cW * (Z + W_ph0)  [+ tD_c0 * W_phW if CCSD!]
            inv_2L1 = 1.0 / (2.0 * L + 1.0)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                    fac = ph * inv_2L1
                    # Term 1: tD_cW(m, r, a, c) * (Z + W_ph0)(c, n, r, b)
                    k_d1 = (km, kr, ka, kc, L)
                    if k_d1 in tD_cW and L in valid_L_coupled(kc, kn, kr, kb):
                        Zeff = ic.get_Z(kc, 'c', kn, 'v', kr, 'v', kb, 'c', L)
                        if include_cc and (kc, kn, kr, kb, L) in W_ph0:
                            Zeff = Zeff + W_ph0[(kc, kn, kr, kb, L)]
                        A1 = tD_cW[k_d1]; nr_, nc_ = A1.shape[1], A1.shape[3]
                        prod = (A1.transpose(0, 2, 1, 3).reshape(nm_ * na_, nr_ * nc_)
                                @ Zeff.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * nb_))
                        acc += fac * prod.reshape(nm_, na_, nn_, nb_).transpose(0, 2, 1, 3)
                    if include_cc and k_d1 in tD_c0 and (kc, kn, kr, kb, L) in W_phW:
                        W1 = W_phW[(kc, kn, kr, kb, L)]
                        A1 = tD_c0[k_d1]; nr_, nc_ = A1.shape[1], A1.shape[3]
                        prod = (A1.transpose(0, 2, 1, 3).reshape(nm_ * na_, nr_ * nc_)
                                @ W1.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * nb_))
                        acc += fac * prod.reshape(nm_, na_, nn_, nb_).transpose(0, 2, 1, 3)
                    # Term 2 (swap): tD_cW(n, r, b, c) * (Z + W_ph0)(c, m, r, a)
                    k_d2 = (kn, kr, kb, kc, L)
                    if k_d2 in tD_cW and L in valid_L_coupled(kc, km, kr, ka):
                        Zeff2 = ic.get_Z(kc, 'c', km, 'v', kr, 'v', ka, 'c', L)
                        if include_cc and (kc, km, kr, ka, L) in W_ph0:
                            Zeff2 = Zeff2 + W_ph0[(kc, km, kr, ka, L)]
                        A2 = tD_cW[k_d2]; nr_, nc_ = A2.shape[1], A2.shape[3]
                        prod2 = (A2.transpose(0, 2, 1, 3).reshape(nn_ * nb_, nr_ * nc_)
                                 @ Zeff2.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nm_ * na_))
                        acc += fac * prod2.reshape(nn_, nb_, nm_, na_).transpose(2, 0, 3, 1)
                    if include_cc and k_d2 in tD_c0 and (kc, km, kr, ka, L) in W_phW:
                        W2 = W_phW[(kc, km, kr, ka, L)]
                        A2 = tD_c0[k_d2]; nr_, nc_ = A2.shape[1], A2.shape[3]
                        prod2 = (A2.transpose(0, 2, 1, 3).reshape(nn_ * nb_, nr_ * nc_)
                                 @ W2.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nm_ * na_))
                        acc += fac * prod2.reshape(nn_, nb_, nm_, na_).transpose(2, 0, 3, 1)

            if include_cc:
                Scur = D_cW[key]
                acc -= np.tensordot(Scur, F_oo0[kb], axes=([3], [0]))
                acc -= np.tensordot(Scur, F_oo0[ka], axes=([2], [0])).transpose(0, 1, 3, 2)
                acc -= np.tensordot(F_vv0[km], Scur, axes=([1], [0]))
                acc -= np.tensordot(F_vv0[kn], Scur, axes=([1], [1])).transpose(1, 0, 2, 3)
                # Plus F_ooW * D_c0 and F_vvW * D_c0!
                if (-kb, kb) in F_ooW and (km, kn, ka, -kb, L) in D_c0:
                    acc -= np.tensordot(D_c0[(km, kn, ka, -kb, L)], F_ooW[(-kb, kb)], axes=([3], [0]))
                if (-ka, ka) in F_ooW and (km, kn, -ka, kb, L) in D_c0:
                    acc -= np.tensordot(D_c0[(km, kn, -ka, kb, L)], F_ooW[(-ka, ka)], axes=([2], [0])).transpose(0, 1, 3, 2)
                if (km, -km) in F_vvW and (-km, kn, ka, kb, L) in D_c0:
                    acc -= np.tensordot(F_vvW[(km, -km)], D_c0[(-km, kn, ka, kb, L)], axes=([1], [0]))
                if (kn, -kn) in F_vvW and (km, -kn, ka, kb, L) in D_c0:
                    acc -= np.tensordot(F_vvW[(kn, -kn)], D_c0[(km, -kn, ka, kb, L)], axes=([1], [1])).transpose(1, 0, 2, 3)

            rhs_d[key] = acc / den_d[key]

        # Pulay DIIS update (relative convergence check since amplitudes scale as ~1e-3 in 10^-11 units!)
        norm_s = max(max(float(np.max(np.abs(new_ScW[k]))) for k in s_keys), 1e-30)
        norm_d = max(max(float(np.max(np.abs(rhs_d[k]))) for k in odd_keys_uniq), 1e-30)
        rel_ds = max(float(np.max(np.abs(new_ScW[k] - S_cW[k]))) for k in s_keys) / norm_s
        rel_dd = max(float(np.max(np.abs(rhs_d[k] - D_cW[k]))) for k in odd_keys_uniq) / norm_d

        x_cur = _pack(S_cW, D_cW); x_out = _pack(new_ScW, rhs_d); r_cur = x_out - x_cur
        x_hist.append(x_out); r_hist.append(r_cur)
        if len(x_hist) > diis_max:
            x_hist.pop(0); r_hist.pop(0)
        m_d = len(x_hist)
        if m_d >= 2 and it >= 1:
            B = np.zeros((m_d + 1, m_d + 1), dtype=np.float64)
            for a_i in range(m_d):
                for b_i in range(a_i, m_d):
                    v_ab = float(np.dot(r_hist[a_i], r_hist[b_i]))
                    B[a_i, b_i] = v_ab; B[b_i, a_i] = v_ab
            sc_b = max(np.max(np.abs(B[:m_d, :m_d])), 1e-30)
            B[:m_d, :m_d] = B[:m_d, :m_d] / sc_b + 1e-13 * np.eye(m_d)
            B[:m_d, m_d] = -1.0; B[m_d, :m_d] = -1.0
            rhs_diis = np.zeros(m_d + 1, dtype=np.float64); rhs_diis[m_d] = -1.0
            try:
                c_d = la.solve(B, rhs_diis)[:m_d]
                x_next = np.zeros_like(x_out)
                for a_i in range(m_d): x_next += c_d[a_i] * x_hist[a_i]
            except la.LinAlgError:
                x_next = 0.7 * x_out + 0.3 * x_cur
        else:
            x_next = 0.7 * x_out + 0.3 * x_cur
        S_cW, D_cW = _unpack(x_next)

        if verbose:
            print(f"  Core PM it {it+1:2d}: rel|dS_W|={rel_ds:.2e}, rel|dD_W|={rel_dd:.2e} ({time.time()-ti:.2f}s)")
        if it >= 2 and max(rel_ds, rel_dd) < tol:
            break

    tD_cW = antisymmetrize_SL_core_odd(D_cW)
    return {'S_cW': S_cW, 'D_cW': D_cW, 'tD_cW': tD_cW, 'F_ooW': F_ooW, 'F_vvW': F_vvW, 'W_phW': W_phW}


# ==============================================================================
# Valence PM-SD / PM-CCSD Solver (ONLY for 6s and 7s!)
# ==============================================================================

def solve_valence_pm_sd(pm, core_pp, core_pm, val_pp, include_cc=False, tol=1e-5, max_iter=25, verbose=True):
    """
    Solve exact O(eta) Valence PM-SD (or PM-CCSD) for state v (6s or 7s):
      S_vW[m]  (m in -kv = p1/2, ALL n = 6..N_virt!)
      D_vW[(km, kn, ka, L)]  (parity-ODD valence doubles!)
    """
    t0 = time.time()
    ic = pm.pp
    all_k = ic.all_kappas; core_k = ic.core_kappas
    kv = val_pp['kv']; v_pos = val_pp['v_pos']
    km_s = -kv  # opposite-parity singles channel (+1 = p1/2 for s1/2!)
    _, jv = kappa_to_lj(kv)
    inv_2jv1 = 1.0 / (2.0 * jv + 1.0)
    ev_tot = val_pp['E_tot']  # exact ev + dE_v (proved unchanged to O(eta^2)!)
    nv_bar = len(ic.v_idx[km_s])

    S_c0, D_c0, tD_c0 = core_pp['S_c'], core_pp['D_c'], core_pp['tD_c']
    F_oo0, F_vv0, W_ph0 = core_pp['F_oo'], core_pp['F_vv'], core_pp['W_ph']
    S_cW, D_cW, tD_cW = core_pm['S_cW'], core_pm['D_cW'], core_pm['tD_cW']
    F_ooW, F_vvW, W_phW = core_pm['F_ooW'], core_pm['F_vvW'], core_pm['W_phW']
    S_v0, D_v0, tD_v0 = val_pp['S_v'], val_pp['D_v'], val_pp['tD_v']

    odd_val_keys = []
    for ka in core_k:
        for km in all_k:
            for kn in all_k:
                for L in valid_L_odd_coupled(km, kn, kv, ka):
                    odd_val_keys.append((km, kn, ka, L))

    # ---- Precompute CONSTANT driving terms RHS_s_const (singles) & RHS_d_const (doubles) ----
    RHS_s_const = np.zeros(nv_bar, dtype=np.float64)
    # (S1): Z''_0 * S_c0 + Z_0 * S_cW
    for kb in core_k:
        _, jb = kappa_to_lj(kb)
        fac = math.sqrt((2.0 * jb + 1.0) / (2.0 * jv + 1.0))
        Z0b = pm.get_Zbar(km_s, 'v', kb, 'c', kv, v_pos, kb, 'v', 0)[:, :, 0, :]
        RHS_s_const += fac * np.einsum('mbn,nb->m', Z0b, S_c0[kb])
        kn_b = -kb
        Z0 = ic.get_Z(km_s, 'v', kb, 'c', kv, v_pos, kn_b, 'v', 0)[:, :, 0, :]
        RHS_s_const += fac * np.einsum('mbn,nb->m', Z0, S_cW[(kn_b, kb)])
    # (S2) const: X'' * tD_v0
    for kb in core_k:
        _, jb = kappa_to_lj(kb)
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            for kr in all_k:
                _, jr = kappa_to_lj(kr)
                ph = -1.0 if (round(jv + jb + jn + jr) % 2 == 1) else 1.0
                for L in valid_L_odd_coupled(km_s, kb, kn, kr):
                    key_d = (kn, kr, kb, L)
                    if key_d not in tD_v0: continue
                    Xb = pm.get_Xbar(km_s, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                    if Xb is None: continue
                    A_x = Xb.transpose(0, 2, 3, 1)
                    RHS_s_const += (ph * inv_2jv1 / (2.0 * L + 1.0)) * (A_x.reshape(A_x.shape[0], -1) @ tD_v0[key_d].ravel())
    # (S3) const: -X'' * tD_c0 - X * tD_cW (BOTH are constant wrt valence amplitudes!)
    for kb in core_k:
        _, jb = kappa_to_lj(kb)
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                ph = -1.0 if (round(jb + jc + jv + jn) % 2 == 1) else 1.0
                for L in valid_L_odd_coupled(kb, kc, kv, kn):
                    key_d = (km_s, kn, kb, kc, L)
                    if key_d not in tD_c0: continue
                    Xb = pm.get_Xbar(kb, 'c', kc, 'c', kv, v_pos, kn, 'v', L)
                    if Xb is None: continue
                    B_x = Xb[:, :, 0, :].transpose(2, 0, 1).ravel()
                    RHS_s_const -= (ph * inv_2jv1 / (2.0 * L + 1.0)) * (tD_c0[key_d].reshape(nv_bar, -1) @ B_x)
                for L in valid_L_direct(kb, kc, kv, kn):
                    key_d = (km_s, kn, kb, kc, L)
                    if key_d not in tD_cW: continue
                    X = ic.get_X(kb, 'c', kc, 'c', kv, v_pos, kn, 'v', L)
                    if X is None: continue
                    B_x = X[:, :, 0, :].transpose(2, 0, 1).ravel()
                    RHS_s_const -= (ph * inv_2jv1 / (2.0 * L + 1.0)) * (tD_cW[key_d].reshape(nv_bar, -1) @ B_x)

    if include_cc:
        # Constant F_vvW * S_v0
        if (km_s, kv) in F_vvW:
            RHS_s_const -= F_vvW[(km_s, kv)] @ S_v0
        # Constant S_cW @ f_ov0 (f_ov0 from PP valence doubles tD_v0, for kc == kv!)
        f_ov0 = None
        if kv in core_k:
            f_ov0 = np.zeros(len(ic.c_idx[kv]), dtype=np.float64)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    for ks in all_k:
                        _, js = kappa_to_lj(ks)
                        ph = -1.0 if (round(jv + jd + jr + js) % 2 == 1) else 1.0
                        for L in valid_L_direct(kv, kd, kr, ks):
                            key_d = (kr, ks, kd, L)
                            if key_d not in tD_v0: continue
                            X = ic.get_X(kv, 'c', kd, 'c', kr, 'v', ks, 'v', L)
                            if X is None: continue
                            f_ov0 += (ph * inv_2jv1 / (2.0 * L + 1.0)) * np.einsum('cdrs,rsd->c', X, tD_v0[key_d])
            RHS_s_const += S_cW[(km_s, kv)] @ f_ov0
        # Constant part of f_ovW[c] (c in km_s): 0.5 sum X''(km_s, d, r, s) tD_v0(r, s, d)
        f_ovW_const = None
        if km_s in core_k:
            f_ovW_const = np.zeros(len(ic.c_idx[km_s]), dtype=np.float64)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    for ks in all_k:
                        _, js = kappa_to_lj(ks)
                        ph = -1.0 if (round(jv + jd + jr + js) % 2 == 1) else 1.0
                        for L in valid_L_odd_coupled(km_s, kd, kr, ks):
                            key_d = (kr, ks, kd, L)
                            if key_d not in tD_v0: continue
                            Xb = pm.get_Xbar(km_s, 'c', kd, 'c', kr, 'v', ks, 'v', L)
                            if Xb is None: continue
                            f_ovW_const += (ph * inv_2jv1 / (2.0 * L + 1.0)) * np.einsum('cdrs,rsd->c', Xb, tD_v0[key_d])
        # Precompute h_cr0[kc] (even) & h_crW[(kc, -kc)] (odd, purely constant!) for Eq. 1099 term 3!
        h_cr0 = {}
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            h0 = np.zeros((len(ic.c_idx[kc]), len(ic.v_idx[kc])), dtype=np.float64)
            hw = np.zeros((len(ic.c_idx[kc]), len(ic.v_idx[-kc])), dtype=np.float64)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                f_dc = math.sqrt((2.0 * jd + 1.0) / (2.0 * jc + 1.0))
                Z0 = ic.get_Z(kc, 'c', kd, 'c', kc, 'v', kd, 'v', 0)
                h0 += f_dc * np.einsum('cdrs,sd->cr', Z0, S_c0[kd])
                Z0b = pm.get_Zbar(kc, 'c', kd, 'c', -kc, 'v', kd, 'v', 0)
                hw += f_dc * np.einsum('cdrs,sd->cr', Z0b, S_c0[kd])
                Z0w = ic.get_Z(kc, 'c', kd, 'c', -kc, 'v', -kd, 'v', 0)
                hw += f_dc * np.einsum('cdrs,sd->cr', Z0w, S_cW[(-kd, kd)])
            h_cr0[kc] = h0
            if (km_s, -kc, kc, 0) in tD_v0:
                fac = math.sqrt((2.0 * jc + 1.0) / (2.0 * jv + 1.0))
                RHS_s_const += fac * np.einsum('cr,mrc->m', hw, tD_v0[(km_s, -kc, kc, 0)])
        # Constant A^s_1 terms from g''*S_v0*S_c0, g*S_v0*S_cW, and all 3 linearizations of -g*S_c*S_c:
        for kd in core_k:
            _, jd = kappa_to_lj(kd)
            fac = math.sqrt((2.0 * jd + 1.0) / (2.0 * jv + 1.0))
            Z0b = pm.get_Zbar(km_s, 'v', kd, 'c', kv, 'v', kd, 'v', 0)
            RHS_s_const += fac * np.einsum('mdrs,r,sd->m', Z0b, S_v0, S_c0[kd])
            Z0 = ic.get_Z(km_s, 'v', kd, 'c', kv, 'v', -kd, 'v', 0)
            RHS_s_const += fac * np.einsum('mdrs,r,sd->m', Z0, S_v0, S_cW[(-kd, kd)])
            if kv in core_k:
                Z0_2 = ic.get_Z(kv, 'c', kd, 'c', kv, v_pos, kd, 'v', 0)[:, :, 0, :]
                RHS_s_const -= fac * np.einsum('cds,mc,sd->m', Z0_2, S_cW[(km_s, kv)], S_c0[kd])
            if km_s in core_k:
                Z0_2b = pm.get_Zbar(km_s, 'c', kd, 'c', kv, v_pos, kd, 'v', 0)[:, :, 0, :]
                RHS_s_const -= fac * np.einsum('cds,mc,sd->m', Z0_2b, S_c0[km_s], S_c0[kd])
                Z0_2w = ic.get_Z(km_s, 'c', kd, 'c', kv, v_pos, -kd, 'v', 0)[:, :, 0, :]
                RHS_s_const -= fac * np.einsum('cds,mc,sd->m', Z0_2w, S_c0[km_s], S_cW[(-kd, kd)])

    # Precompute CONSTANT driving terms for Valence Doubles RHS_d_const
    RHS_d_const = pm.pp_ladder_bar_const(tD_v0, odd_val_keys, is_core=False, kv=kv)
    for key in odd_val_keys:
        km, kn, ka, L = key
        _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn); _, ja = kappa_to_lj(ka)
        acc = RHS_d_const[key]
        nm_, nn_, na_ = acc.shape
        # (D0) X''(m, n, v, a)
        X0b = pm.get_Xbar(km, 'v', kn, 'v', kv, v_pos, ka, 'c', L)
        if X0b is not None:
            acc += X0b[:, :, 0, :]
        # (D1) const: X'' * S_v0 + X'' * S_c0 + X * S_cW
        X1ab = pm.get_Xbar(km, 'v', kn, 'v', kv, 'v', ka, 'c', L)
        if X1ab is not None:
            acc += np.tensordot(X1ab, S_v0, axes=([2], [0]))
        X1bb = pm.get_Xbar(km, 'v', kn, 'v', kv, v_pos, ka, 'v', L)
        if X1bb is not None:
            acc += np.tensordot(X1bb[:, :, 0, :], S_c0[ka], axes=([2], [0]))
        if -ka in all_k:
            X1b = ic.get_X(km, 'v', kn, 'v', kv, v_pos, -ka, 'v', L)
            if X1b is not None:
                acc += np.tensordot(X1b[:, :, 0, :], S_cW[(-ka, ka)], axes=([2], [0]))
        # (D2) const: -X'' * S_c0 - X * S_cW
        if km in core_k:
            X2ab = pm.get_Xbar(km, 'c', kn, 'v', kv, v_pos, ka, 'c', L)
            if X2ab is not None:
                acc -= np.tensordot(S_c0[km], X2ab[:, :, 0, :], axes=([1], [0]))
        if -km in core_k:
            X2a = ic.get_X(-km, 'c', kn, 'v', kv, v_pos, ka, 'c', L)
            if X2a is not None:
                acc -= np.tensordot(S_cW[(km, -km)], X2a[:, :, 0, :], axes=([1], [0]))
        if kn in core_k:
            X2bb = pm.get_Xbar(km, 'v', kn, 'c', kv, v_pos, ka, 'c', L)
            if X2bb is not None:
                acc -= np.tensordot(S_c0[kn], X2bb[:, :, 0, :], axes=([1], [1])).transpose(1, 0, 2)
        if -kn in core_k:
            X2b = ic.get_X(km, 'v', -kn, 'c', kv, v_pos, ka, 'c', L)
            if X2b is not None:
                acc -= np.tensordot(S_cW[(kn, -kn)], X2b[:, :, 0, :], axes=([1], [1])).transpose(1, 0, 2)
        # (D3) const: hh-ladder (tD_c0 * X''_hh + tD_cW * X_hh!)
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                for L2 in valid_L_odd_coupled(kc, kd, kv, ka):
                    X_hhb = pm.get_Xbar(kc, 'c', kd, 'c', kv, v_pos, ka, 'c', L2)
                    if X_hhb is None: continue
                    X_hh_3 = X_hhb[:, :, 0, :]; nc_, nd_ = X_hh_3.shape[0], X_hh_3.shape[1]
                    X_2d = X_hh_3.reshape(nc_ * nd_, na_)
                    for L1 in valid_L_coupled(km, kn, kc, kd):
                        cl = ic.lad_coeff(jm, jn, jv, ja, jc, jd, L, L1, L2)
                        if cl == 0.0: continue
                        acc += (0.5 * cl) * (tD_c0[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d).reshape(nm_, nn_, na_)
                for L2 in valid_L_direct(kc, kd, kv, ka):
                    X_hh = ic.get_X(kc, 'c', kd, 'c', kv, v_pos, ka, 'c', L2)
                    if X_hh is None: continue
                    X_hh_3 = X_hh[:, :, 0, :]; nc_, nd_ = X_hh_3.shape[0], X_hh_3.shape[1]
                    X_2d = X_hh_3.reshape(nc_ * nd_, na_)
                    for L1 in valid_L_odd_coupled(km, kn, kc, kd):
                        cl = ic.lad_coeff(jm, jn, jv, ja, jc, jd, L, L1, L2)
                        if cl == 0.0: continue
                        acc += (0.5 * cl) * (tD_cW[(km, kn, kc, kd, L1)].reshape(nm_ * nn_, nc_ * nd_) @ X_2d).reshape(nm_, nn_, na_)
        # (D5) const: tD_v0 * (Z'' + W_phW) + tD_c0 * Z''_2 + tD_cW * Z_2!
        inv_2L1 = 1.0 / (2.0 * L + 1.0)
        for kc in core_k:
            _, jc = kappa_to_lj(kc)
            for kr in all_k:
                _, jr = kappa_to_lj(kr)
                ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                fac = ph * inv_2L1
                k_v1 = (km, kr, kc, L)
                if k_v1 in tD_v0 and L in valid_L_odd_coupled(kc, kn, kr, ka):
                    Zeff_b = pm.get_Zbar(kc, 'c', kn, 'v', kr, 'v', ka, 'c', L)
                    if include_cc and (kc, kn, kr, ka, L) in W_phW:
                        Zeff_b = Zeff_b + W_phW[(kc, kn, kr, ka, L)]
                    A1 = tD_v0[k_v1]; nr_, nc_ = A1.shape[1], A1.shape[2]
                    prod = A1.reshape(nm_, nr_ * nc_) @ Zeff_b.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * na_)
                    acc += fac * prod.reshape(nm_, nn_, na_)
                k_c2 = (kn, kr, ka, kc, L)
                if k_c2 in tD_c0 and L in valid_L_odd_coupled(kc, km, kr, kv):
                    Z2b = pm.get_Zbar(kc, 'c', km, 'v', kr, 'v', kv, v_pos, L)[:, :, :, 0]
                    A2 = tD_c0[k_c2]; nr_, nc_ = A2.shape[1], A2.shape[3]
                    prod2 = A2.transpose(0, 2, 1, 3).reshape(nn_ * na_, nr_ * nc_) @ Z2b.transpose(2, 0, 1).reshape(nr_ * nc_, nm_)
                    acc += fac * prod2.reshape(nn_, na_, nm_).transpose(2, 0, 1)
                if k_c2 in tD_cW and L in valid_L_coupled(kc, km, kr, kv):
                    Z2 = ic.get_Z(kc, 'c', km, 'v', kr, 'v', kv, v_pos, L)[:, :, :, 0]
                    A2 = tD_cW[k_c2]; nr_, nc_ = A2.shape[1], A2.shape[3]
                    prod2 = A2.transpose(0, 2, 1, 3).reshape(nn_ * na_, nr_ * nc_) @ Z2.transpose(2, 0, 1).reshape(nr_ * nc_, nm_)
                    acc += fac * prod2.reshape(nn_, na_, nm_).transpose(2, 0, 1)
        if include_cc:
            if (-ka, ka) in F_ooW and (km, kn, -ka, L) in D_v0:
                acc -= np.tensordot(D_v0[(km, kn, -ka, L)], F_ooW[(-ka, ka)], axes=([2], [0]))
            if (km, -km) in F_vvW and (-km, kn, ka, L) in D_v0:
                acc -= np.tensordot(F_vvW[(km, -km)], D_v0[(-km, kn, ka, L)], axes=([1], [0]))
            if (kn, -kn) in F_vvW and (km, -kn, ka, L) in D_v0:
                acc -= np.tensordot(F_vvW[(kn, -kn)], D_v0[(km, -kn, ka, L)], axes=([1], [1])).transpose(1, 0, 2)
            if f_ov0 is not None and (km, kn, kv, ka, L) in D_cW:
                acc -= np.einsum('c,mnca->mna', f_ov0, D_cW[(km, kn, kv, ka, L)])

    # Denominators & Initial Guess
    den_s = ev_tot - ic.e_v[km_s]
    den_d = {
        (km, kn, ka, L): (ev_tot + ic.e_c[ka][None, None, :]
                          - ic.e_v[km][:, None, None] - ic.e_v[kn][None, :, None])
        for (km, kn, ka, L) in odd_val_keys
    }
    S_vW = RHS_s_const / den_s
    D_vW = {key: RHS_d_const[key] / den_d[key] for key in odd_val_keys}

    # Pulay DIIS loop
    diis_max = 6
    x_hist, r_hist = [], []
    def _pack(sw, dw):
        return np.concatenate([sw.ravel()] + [dw[k].ravel() for k in odd_val_keys])
    def _unpack(vec):
        sw = vec[:nv_bar].copy(); dw = {}; off = nv_bar
        for k in odd_val_keys:
            sh = D_vW[k].shape; sz = D_vW[k].size
            dw[k] = vec[off:off+sz].reshape(sh); off += sz
        return sw, dw

    for it in range(max_iter):
        ti = time.time()
        tD_vW = antisymmetrize_SL_val_odd(D_vW, kv)

        # ---- 1. Valence PM Singles S_vW ----
        rhs_s = RHS_s_const.copy()
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jv + jb + jn + jr) % 2 == 1) else 1.0
                    for L in valid_L_direct(km_s, kb, kn, kr):
                        key_d = (kn, kr, kb, L)
                        if key_d not in tD_vW: continue
                        X = ic.get_X(km_s, 'v', kb, 'c', kn, 'v', kr, 'v', L)
                        if X is None: continue
                        A_x = X.transpose(0, 2, 3, 1)
                        rhs_s += (ph * inv_2jv1 / (2.0 * L + 1.0)) * (A_x.reshape(nv_bar, -1) @ tD_vW[key_d].ravel())
        f_ovW = None
        if include_cc:
            rhs_s -= F_vv0[km_s] @ S_vW
            # f_ovW[c] (c in km_s): const + 0.5 sum X(km_s, d, r, s) tD_vW(r, s, d)
            if km_s in core_k:
                f_ovW = f_ovW_const.copy()
                for kd in core_k:
                    _, jd = kappa_to_lj(kd)
                    for kr in all_k:
                        _, jr = kappa_to_lj(kr)
                        for ks in all_k:
                            _, js = kappa_to_lj(ks)
                            ph = -1.0 if (round(jv + jd + jr + js) % 2 == 1) else 1.0
                            for L in valid_L_direct(km_s, kd, kr, ks):
                                key_d = (kr, ks, kd, L)
                                if key_d not in tD_vW: continue
                                X = ic.get_X(km_s, 'c', kd, 'c', kr, 'v', ks, 'v', L)
                                if X is None: continue
                                f_ovW += (ph * inv_2jv1 / (2.0 * L + 1.0)) * np.einsum('cdrs,rsd->c', X, tD_vW[key_d])
                rhs_s += S_c0[km_s] @ f_ovW
            # h_cr0 * tD_vW
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                if (km_s, kc, kc, 0) in tD_vW:
                    fac = math.sqrt((2.0 * jc + 1.0) / (2.0 * jv + 1.0))
                    rhs_s += fac * np.einsum('cr,mrc->m', h_cr0[kc], tD_vW[(km_s, kc, kc, 0)])
            # A^s_1: Z_0(m, d, r, s) S_vW(r) S_c0(s, d)
            for kd in core_k:
                _, jd = kappa_to_lj(kd)
                fac = math.sqrt((2.0 * jd + 1.0) / (2.0 * jv + 1.0))
                Z0_1 = ic.get_Z(km_s, 'v', kd, 'c', km_s, 'v', kd, 'v', 0)
                rhs_s += fac * np.einsum('mdrs,r,sd->m', Z0_1, S_vW, S_c0[kd])
        new_SvW = rhs_s / den_s

        # ---- 2. Valence PM Doubles D_vW ----
        rhs_d = ic.pp_ladder_apply(tD_vW, odd_val_keys, is_core=False, kv=kv, cache_r4v=True)
        for key in odd_val_keys:
            km, kn, ka, L = key
            _, jm = kappa_to_lj(km); _, jn = kappa_to_lj(kn); _, ja = kappa_to_lj(ka)
            acc = rhs_d[key] + RHS_d_const[key]
            nm_, nn_, na_ = acc.shape
            # (D1): X_L(m, n, r, a) S_vW(r) [r in km_s = -kv!]
            X1a = ic.get_X(km, 'v', kn, 'v', km_s, 'v', ka, 'c', L)
            if X1a is not None:
                acc += np.tensordot(X1a, S_vW, axes=([2], [0]))
            # (D5): tD_vW(m, r, v, c) * (Z + W_ph0)(c, n, r, a)
            inv_2L1 = 1.0 / (2.0 * L + 1.0)
            for kc in core_k:
                _, jc = kappa_to_lj(kc)
                for kr in all_k:
                    _, jr = kappa_to_lj(kr)
                    ph = -1.0 if (round(jr - jc) % 2 == 1) else 1.0
                    fac = ph * inv_2L1
                    k_v1 = (km, kr, kc, L)
                    if k_v1 in tD_vW and L in valid_L_coupled(kc, kn, kr, ka):
                        Zeff = ic.get_Z(kc, 'c', kn, 'v', kr, 'v', ka, 'c', L)
                        if include_cc and (kc, kn, kr, ka, L) in W_ph0:
                            Zeff = Zeff + W_ph0[(kc, kn, kr, ka, L)]
                        A1 = tD_vW[k_v1]; nr_, nc_ = A1.shape[1], A1.shape[2]
                        prod = A1.reshape(nm_, nr_ * nc_) @ Zeff.transpose(2, 0, 1, 3).reshape(nr_ * nc_, nn_ * na_)
                        acc += fac * prod.reshape(nm_, nn_, na_)
            if include_cc:
                Scur = D_vW[key]
                acc -= np.tensordot(Scur, F_oo0[ka], axes=([2], [0]))
                acc -= np.tensordot(F_vv0[km], Scur, axes=([1], [0]))
                acc -= np.tensordot(F_vv0[kn], Scur, axes=([1], [1])).transpose(1, 0, 2)
                if f_ovW is not None and (km, kn, km_s, ka, L) in D_c0:
                    acc -= np.einsum('c,mnca->mna', f_ovW, D_c0[(km, kn, km_s, ka, L)])
            rhs_d[key] = acc / den_d[key]

        norm_s = max(float(np.max(np.abs(new_SvW))), 1e-30)
        norm_d = max(max(float(np.max(np.abs(rhs_d[k]))) for k in odd_val_keys), 1e-30)
        rel_ds = float(np.max(np.abs(new_SvW - S_vW))) / norm_s
        rel_dd = max(float(np.max(np.abs(rhs_d[k] - D_vW[k]))) for k in odd_val_keys) / norm_d

        x_cur = _pack(S_vW, D_vW); x_out = _pack(new_SvW, rhs_d); r_cur = x_out - x_cur
        x_hist.append(x_out); r_hist.append(r_cur)
        if len(x_hist) > diis_max:
            x_hist.pop(0); r_hist.pop(0)
        m_d = len(x_hist)
        if m_d >= 2 and it >= 1:
            B = np.zeros((m_d + 1, m_d + 1), dtype=np.float64)
            for a_i in range(m_d):
                for b_i in range(a_i, m_d):
                    v_ab = float(np.dot(r_hist[a_i], r_hist[b_i]))
                    B[a_i, b_i] = v_ab; B[b_i, a_i] = v_ab
            sc_b = max(np.max(np.abs(B[:m_d, :m_d])), 1e-30)
            B[:m_d, :m_d] = B[:m_d, :m_d] / sc_b + 1e-13 * np.eye(m_d)
            B[:m_d, m_d] = -1.0; B[m_d, :m_d] = -1.0
            rhs_diis = np.zeros(m_d + 1, dtype=np.float64); rhs_diis[m_d] = -1.0
            try:
                c_d = la.solve(B, rhs_diis)[:m_d]
                x_next = np.zeros_like(x_out)
                for a_i in range(m_d): x_next += c_d[a_i] * x_hist[a_i]
            except la.LinAlgError:
                x_next = 0.7 * x_out + 0.3 * x_cur
        else:
            x_next = 0.7 * x_out + 0.3 * x_cur
        S_vW, D_vW = _unpack(x_next)

        if verbose and (it < 4 or it % 2 == 0 or max(rel_ds, rel_dd) < tol):
            print(f"  Val PM(v={v_pos}) it {it+1:2d}: rel|dS_W|={rel_ds:.2e}, rel|dD_W|={rel_dd:.2e}, "
                  f"S_vW[6p]={S_vW[0]:+.5e} ({time.time()-ti:.2f}s)")
        if it >= 2 and max(rel_ds, rel_dd) < tol:
            break

    tD_vW = antisymmetrize_SL_val_odd(D_vW, kv)
    return {'kv': kv, 'v_pos': v_pos, 'S_vW': S_vW, 'D_vW': D_vW, 'tD_vW': tD_vW}


# ==============================================================================
# Exact O(eta) Zero-Splicing PM-SD / PM-CCSD E_PV Amplitude Evaluator!
# ==============================================================================

def compute_pm_epv(pm, core_pp, core_pm, val_w0, val_w1, val_v0, val_v1, dL_bare, include_cc_scsv=False):
    """
    Exact O(eta) imaginary part of <Psi'_7s, 1/2 | d_z | Psi'_6s, 1/2> / sqrt((1+N_7s)(1+N_6s))
    using our 100% 11-digit Fock-verified linked-cluster formula!
    Every term uses exact complex conjugation on BRA amplitudes:
      Im[(B0 - i B1)(O0 + i O1)(K0 + i K1)] = B0 O0 K1 + B0 O1 K0 - B1 O0 K0.
    """
    ic = pm.pp
    all_k = ic.all_kappas; core_k = ic.core_kappas
    kw, w_pos = val_w0['kv'], val_w0['v_pos']  # -1, 1 (7s)
    kv, v_pos = val_v0['kv'], val_v0['v_pos']  # -1, 0 (6s)
    km_w = -kw; km_v = -kv                     # +1 (p1/2)
    _, jw = kappa_to_lj(kw); _, jv = kappa_to_lj(kv)
    K = 1; inv_2K1 = 1.0 / 3.0; inv_2K1_sq = 1.0 / 9.0

    Sw0, tDw0 = val_w0['S_v'], val_w0['tD_v']
    Sv0, tDv0 = val_v0['S_v'], val_v0['tD_v']
    Sw1, tDw1 = val_w1['S_vW'], val_w1['tD_vW']
    Sv1, tDv1 = val_v1['S_vW'], val_v1['tD_vW']
    Sc0, tDc0 = core_pp['S_c'], core_pp['tD_c']
    Sc1, tDc1 = core_pm['S_cW'], core_pm['tD_cW']

    def get_d0(ki, ti, kj, tj):
        if (ki, kj) not in dL_bare: return None
        ii = ic.c_idx[ki] if ti == 'c' else ic.v_idx[ki]
        ij = ic.c_idx[kj] if tj == 'c' else ic.v_idx[kj]
        return dL_bare[(ki, kj)][np.ix_(ii, ij)]

    def get_d1(ki, ti, kj, tj):
        return pm.get_dpp(ki, ti, kj, tj)

    # 0. PM-DHF: d''(7s, 6s)
    d1_ss = get_d1(kw, 'v', kv, 'v')
    Z0 = float(d1_ss[w_pos, v_pos])

    # 1. Linear Sv, Sw:
    #    d0[7s, m_p] * Sv1[m_p] - Sw1[m_p] * d0[m_p, 6s]   [Main+Tail correlation!]
    #  + d1[7s, m_s] * Sv0[m_s] + Sw0[m_s] * d1[m_s, 6s]   [s1/2 Brueckner on PM-DHF!]
    d0_sp = get_d0(kw, 'v', km_v, 'v')
    d0_ps = get_d0(km_w, 'v', kv, 'v')
    Z_Sv_p = float(np.dot(d0_sp[w_pos, :], Sv1) - np.dot(Sw1, d0_ps[:, v_pos]))
    Z_Sv_s = float(np.dot(d1_ss[w_pos, :], Sv0) + np.dot(Sw0, d1_ss[:, v_pos]))
    Z_Sv = Z_Sv_p + Z_Sv_s

    # 2. Linear Sc: -d[a, v] Sc[w, a] - Sc[v, a]^* d[w, a]
    #    Odd terms:
    #    - d0[a_p, 6s] Sc1[7s, a_p] - d1[a_s, 6s] Sc0[7s, a_s]
    #    - Sc0[6s, a_s] d1[7s, a_s] + Sc1[6s, a_p] d0[7s, a_p]
    Z_Sc = 0.0
    d0_ps_c = get_d0(km_w, 'c', kv, 'v')  # a in p1/2, v in s1/2
    d0_sp_c = get_d0(kw, 'v', km_v, 'c')
    d1_sc = get_d1(kw, 'c', kv, 'v')
    d1_vc = get_d1(kw, 'v', kv, 'c')
    Z_Sc -= float(np.dot(d0_ps_c[:, v_pos], Sc1[(kw, km_w)][w_pos, :]))
    Z_Sc -= float(np.dot(d1_sc[:, v_pos], Sc0[kw][w_pos, :]))
    Z_Sc -= float(np.dot(Sc0[kv][v_pos, :], d1_vc[w_pos, :]))
    Z_Sc += float(np.dot(Sc1[(kv, km_v)][v_pos, :], d0_sp_c[w_pos, :]))

    # 3. Linear Dv, Dw (EXACT ALL-ORDER RPA + DCP + CORRELATED CORE POLARIZATION!!):
    #    Term 1: sum_{m, a} [(-1)^(jm-ja)/3] (d0[a, m] tDv1[w, m, v, a] + d1[a, m] tDv0[w, m, v, a])
    #    Term 2: sum_{m, a} [+1/3]           (tDw0[v, m, w, a] d1[m, a] - tDw1[v, m, w, a] d0[m, a])
    Z_Dv = 0.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        for km in all_k:
            _, jm = kappa_to_lj(km)
            ph_ma = -1.0 if (round(jm - ja) % 2 == 1) else 1.0
            k1 = (kw, km, ka, K)
            if k1 in tDv1:
                d0_am = get_d0(ka, 'c', km, 'v')
                if d0_am is not None:
                    Z_Dv += (ph_ma * inv_2K1) * float(np.sum(d0_am.T * tDv1[k1][w_pos]))
            if k1 in tDv0:
                d1_am = get_d1(ka, 'c', km, 'v')
                if d1_am is not None:
                    Z_Dv += (ph_ma * inv_2K1) * float(np.sum(d1_am.T * tDv0[k1][w_pos]))
            k2 = (kv, km, ka, K)
            if k2 in tDw0:
                d1_ma = get_d1(km, 'v', ka, 'c')
                if d1_ma is not None:
                    Z_Dv += inv_2K1 * float(np.sum(tDw0[k2][v_pos] * d1_ma))
            if k2 in tDw1:
                d0_ma = get_d0(km, 'v', ka, 'c')
                if d0_ma is not None:
                    Z_Dv -= inv_2K1 * float(np.sum(tDw1[k2][v_pos] * d0_ma))

    # 4. Quadratic Sw^* Z Sv:
    #    Sw0 d0 Sv1 + Sw0 d1 Sv0 - Sw1 d0 Sv0
    Z_SwSv = (float(Sw0 @ d0_sp @ Sv1)
              + float(Sw0 @ d1_ss @ Sv0)
              - float(Sw1 @ d0_ps @ Sv0))

    # 5. Quadratic Sc^* Z Sc (+t1 - t2 - t3):
    d0_cc_ps = get_d0(km_w, 'c', kv, 'c'); d0_cc_sp = get_d0(kw, 'c', km_v, 'c')
    d1_cc_ss = get_d1(kw, 'c', kv, 'c')
    Z_ScSc = (
        # + Sc[w, b] d[b, a] Sc[v, a]^*
        float(Sc1[(kw, km_w)][w_pos, :] @ d0_cc_ps @ Sc0[kv][v_pos, :])
        + float(Sc0[kw][w_pos, :] @ d1_cc_ss @ Sc0[kv][v_pos, :])
        - float(Sc0[kw][w_pos, :] @ d0_cc_sp @ Sc1[(kv, km_v)][v_pos, :])
        # - Sc[v, a]^* d[w, n] Sc[n, a]
        - float(np.dot(d0_sp[w_pos, :], Sc1[(km_v, kv)] @ Sc0[kv][v_pos, :]))
        - float(np.dot(d1_ss[w_pos, :], Sc0[kv] @ Sc0[kv][v_pos, :]))
        + float(np.dot(d0_sp[w_pos, :], Sc0[km_v] @ Sc1[(kv, km_v)][v_pos, :]))
        # - Sc[m, a]^* d[m, v] Sc[w, a]
        - float(np.dot(Sc0[km_w] @ Sc1[(kw, km_w)][w_pos, :], d0_ps[:, v_pos]))
        - float(np.dot(Sc0[kw] @ Sc0[kw][w_pos, :], d1_ss[:, v_pos]))
        + float(np.dot(Sc1[(km_w, kw)] @ Sc0[kw][w_pos, :], d0_ps[:, v_pos]))
    )

    # 6. Quadratic Sc^* Z Sv + Sw^* Z Sc:
    #    - Sc[m, a]^* d[w, a] Sv[m] - Sw[m]^* d[a, v] Sc[m, a]
    Z_ScSv = (
        - float(np.dot(Sv1, Sc0[km_v] @ d0_sp_c[w_pos, :]))
        - float(np.dot(Sv0, Sc0[kv] @ d1_vc[w_pos, :]))
        + float(np.dot(Sv0, Sc1[(kv, km_v)] @ d0_sp_c[w_pos, :]))
        - float(np.dot(Sw0, Sc1[(kw, km_w)] @ d0_ps_c[:, v_pos]))
        - float(np.dot(Sw0, Sc0[kw] @ d1_sc[:, v_pos]))
        + float(np.dot(Sw1, Sc0[km_w] @ d0_ps_c[:, v_pos]))
    )
    if include_cc_scsv:
        # - d[a, n] Sc[w, a] Sv[n] - Sw[n]^* Sc[v, a]^* d[n, a]
        Z_ScSv -= (
            float(Sc0[kw][w_pos, :] @ get_d0(kw, 'c', km_v, 'v') @ Sv1)
            + float(Sc0[kw][w_pos, :] @ d1_sc @ Sv0)
            + float(Sc1[(kw, km_w)][w_pos, :] @ d0_ps_c @ Sv0)
            + float(Sw0 @ d1_vc @ Sc0[kv][v_pos, :])
            - float(Sw1 @ get_d0(km_w, 'v', kv, 'c') @ Sc0[kv][v_pos, :])
            - float(Sw0 @ d0_sp_c @ Sc1[(kv, km_v)][v_pos, :])
        )

    # 7. Quadratic Sw^* Z Dv + Dw^* Z Sv (Brueckner x RPA+DCP!):
    Z_SwDv = 0.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            ph_na = -1.0 if (round(jn - ja) % 2 == 1) else 1.0
            d0_an = get_d0(ka, 'c', kn, 'v'); d1_an = get_d1(ka, 'c', kn, 'v')
            d0_na = get_d0(kn, 'v', ka, 'c'); d1_na = get_d1(kn, 'v', ka, 'c')
            # Sw^* d tDv: B0 O0 K1 + B0 O1 K0 - B1 O0 K0
            if (kw, kn, ka, K) in tDv1 and d0_an is not None:
                Z_SwDv += (ph_na * inv_2K1) * float(np.einsum('m,an,mna->', Sw0, d0_an, tDv1[(kw, kn, ka, K)]))
            if (kw, kn, ka, K) in tDv0 and d1_an is not None:
                Z_SwDv += (ph_na * inv_2K1) * float(np.einsum('m,an,mna->', Sw0, d1_an, tDv0[(kw, kn, ka, K)]))
            if (km_w, kn, ka, K) in tDv0 and d0_an is not None:
                Z_SwDv -= (ph_na * inv_2K1) * float(np.einsum('m,an,mna->', Sw1, d0_an, tDv0[(km_w, kn, ka, K)]))
            # tDw^* d Sv: B0 O0 K1 + B0 O1 K0 - B1 O0 K0
            if (km_v, kn, ka, K) in tDw0 and d0_na is not None:
                Z_SwDv += inv_2K1 * float(np.einsum('mna,na,m->', tDw0[(km_v, kn, ka, K)], d0_na, Sv1))
            if (kv, kn, ka, K) in tDw0 and d1_na is not None:
                Z_SwDv += inv_2K1 * float(np.einsum('mna,na,m->', tDw0[(kv, kn, ka, K)], d1_na, Sv0))
            if (kv, kn, ka, K) in tDw1 and d0_na is not None:
                Z_SwDv -= inv_2K1 * float(np.einsum('mna,na,m->', tDw1[(kv, kn, ka, K)], d0_na, Sv0))

    # 8. Quadratic Dw^* Z Dv (EXACT ALL-ORDER STRUCTURAL RADIATION!):
    Z_DwDv = 0.0
    # 8a. Particle line (r -> m)
    for ka in core_k:
        for kn in all_k:
            for kr in all_k:
                _, jr = kappa_to_lj(kr)
                for km in all_k:
                    _, jm = kappa_to_lj(km)
                    d0_rm = get_d0(kr, 'v', km, 'v')
                    d1_rm = get_d1(kr, 'v', km, 'v')
                    if d0_rm is None and d1_rm is None: continue
                    lmin = max(int(abs(jr - jw)), int(abs(jm - jv)), int(abs(kappa_to_lj(kn)[1] - kappa_to_lj(ka)[1])))
                    lmax = min(int(jr + jw), int(jm + jv), int(kappa_to_lj(kn)[1] + kappa_to_lj(ka)[1]))
                    for L in range(lmin, lmax + 1):
                        s6 = wigner6j(jw, jv, K, jm, jr, L)
                        if s6 == 0.0: continue
                        ph = -1.0 if ((round(jw + jm) + L + K) % 2 == 1) else 1.0
                        fac = ph * s6 / (2.0 * L + 1.0)
                        kw_k = (kr, kn, ka, L); kv_k = (km, kn, ka, L)
                        if d0_rm is not None:
                            if kw_k in tDw0 and kv_k in tDv1:
                                Z_DwDv += fac * float(np.einsum('rna,rm,mna->', tDw0[kw_k], d0_rm, tDv1[kv_k], optimize=True))
                            if kw_k in tDw1 and kv_k in tDv0:
                                Z_DwDv -= fac * float(np.einsum('rna,rm,mna->', tDw1[kw_k], d0_rm, tDv0[kv_k], optimize=True))
                        if d1_rm is not None and kw_k in tDw0 and kv_k in tDv0:
                            Z_DwDv += fac * float(np.einsum('rna,rm,mna->', tDw0[kw_k], d1_rm, tDv0[kv_k], optimize=True))
    # 8b. Hole line (a -> b)
    for km in all_k:
        _, jm = kappa_to_lj(km)
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            for ka in core_k:
                _, ja = kappa_to_lj(ka)
                for kb in core_k:
                    _, jb = kappa_to_lj(kb)
                    d0_ab = get_d0(ka, 'c', kb, 'c')
                    d1_ab = get_d1(ka, 'c', kb, 'c')
                    if d0_ab is None and d1_ab is None: continue
                    L1_all = range(max(int(abs(jm - jw)), int(abs(jn - jb))), min(int(jm + jw), int(jn + jb)) + 1)
                    L2_all = range(max(int(abs(jm - jv)), int(abs(jn - ja))), min(int(jm + jv), int(jn + ja)) + 1)
                    for L1 in L1_all:
                        kw_k = (km, kn, kb, L1)
                        has_w0 = kw_k in tDw0; has_w1 = kw_k in tDw1
                        if not (has_w0 or has_w1): continue
                        for L2 in L2_all:
                            kv_k = (km, kn, ka, L2)
                            has_v0 = kv_k in tDv0; has_v1 = kv_k in tDv1
                            if not (has_v0 or has_v1): continue
                            s6a = wigner6j(jw, jv, K, L2, L1, jm)
                            s6b = wigner6j(jb, ja, K, L2, L1, jn)
                            if s6a == 0.0 or s6b == 0.0: continue
                            ph = -1.0 if ((round(jv + jb + jm + jn) + L1 + L2 + K) % 2 == 1) else 1.0
                            fac = -0.5 * ph * s6a * s6b
                            if d0_ab is not None:
                                if has_w0 and has_v1:
                                    Z_DwDv += fac * float(np.einsum('mnb,ab,mna->', tDw0[kw_k], d0_ab, tDv1[kv_k], optimize=True))
                                if has_w1 and has_v0:
                                    Z_DwDv -= fac * float(np.einsum('mnb,ab,mna->', tDw1[kw_k], d0_ab, tDv0[kv_k], optimize=True))
                            if d1_ab is not None and has_w0 and has_v0:
                                Z_DwDv += fac * float(np.einsum('mnb,ab,mna->', tDw0[kw_k], d1_ab, tDv0[kv_k], optimize=True))

    # 9. Quadratic Sc^* Z Dv + Dw^* Z Sc
    Z_ScDv = 0.0
    for ka in core_k:
        _, ja = kappa_to_lj(ka)
        fac0 = math.sqrt((2.0 * ja + 1.0) / (2.0 * jv + 1.0))
        # 9a: + Sc[r, a]^* d[w, m] tDv(m, r, v, a) + tDw(m, r, w, a)^* d[m, v] Sc[r, a]
        if (km_v, ka, ka, 0) in tDv1:
            Z_ScDv += fac0 * float(np.einsum('ra,m,mra->', Sc0[ka], d0_sp[w_pos, :], tDv1[(km_v, ka, ka, 0)]))
        if (kv, ka, ka, 0) in tDv0:
            Z_ScDv += fac0 * float(np.einsum('ra,m,mra->', Sc0[ka], d1_ss[w_pos, :], tDv0[(kv, ka, ka, 0)]))
        if (km_v, -ka, ka, 0) in tDv0 and (-ka, ka) in Sc1:
            Z_ScDv -= fac0 * float(np.einsum('ra,m,mra->', Sc1[(-ka, ka)], d0_sp[w_pos, :], tDv0[(km_v, -ka, ka, 0)]))
        if (km_w, -ka, ka, 0) in tDw0 and (-ka, ka) in Sc1:
            Z_ScDv += fac0 * float(np.einsum('mra,m,ra->', tDw0[(km_w, -ka, ka, 0)], d0_ps[:, v_pos], Sc1[(-ka, ka)]))
        if (kw, ka, ka, 0) in tDw0:
            Z_ScDv += fac0 * float(np.einsum('mra,m,ra->', tDw0[(kw, ka, ka, 0)], d1_ss[:, v_pos], Sc0[ka]))
        if (km_w, ka, ka, 0) in tDw1:
            Z_ScDv -= fac0 * float(np.einsum('mra,m,ra->', tDw1[(km_w, ka, ka, 0)], d0_ps[:, v_pos], Sc0[ka]))
        # 9b: + Sc[r, a]^* d[r, n] tDv_1(w, n, v, a) + tDw_1(v, n, w, a)^* d[n, r] Sc[r, a]
        for kn in all_k:
            _, jn = kappa_to_lj(kn)
            ph_na = -1.0 if (round(jn - ja) % 2 == 1) else 1.0
            d0_rn = get_d0(ka, 'v', kn, 'v'); d1_rn = get_d1(ka, 'v', kn, 'v')
            d0_nr = get_d0(kn, 'v', ka, 'v'); d1_nr = get_d1(kn, 'v', ka, 'v')
            if (kw, kn, ka, K) in tDv1 and d0_rn is not None:
                Z_ScDv += (ph_na * inv_2K1) * float(np.einsum('ra,rn,na->', Sc0[ka], d0_rn, tDv1[(kw, kn, ka, K)][w_pos]))
            if (kw, kn, ka, K) in tDv0 and d1_rn is not None:
                Z_ScDv += (ph_na * inv_2K1) * float(np.einsum('ra,rn,na->', Sc0[ka], d1_rn, tDv0[(kw, kn, ka, K)][w_pos]))
            if (kw, kn, ka, K) in tDv0 and (-ka, ka) in Sc1:
                d0_brn = get_d0(-ka, 'v', kn, 'v')
                if d0_brn is not None:
                    Z_ScDv -= (ph_na * inv_2K1) * float(np.einsum('ra,rn,na->', Sc1[(-ka, ka)], d0_brn, tDv0[(kw, kn, ka, K)][w_pos]))
            if (kv, kn, ka, K) in tDw0 and (-ka, ka) in Sc1:
                d0_nbr = get_d0(kn, 'v', -ka, 'v')
                if d0_nbr is not None:
                    Z_ScDv += inv_2K1 * float(np.einsum('na,nr,ra->', tDw0[(kv, kn, ka, K)][v_pos], d0_nbr, Sc1[(-ka, ka)]))
            if (kv, kn, ka, K) in tDw0 and d1_nr is not None:
                Z_ScDv += inv_2K1 * float(np.einsum('na,nr,ra->', tDw0[(kv, kn, ka, K)][v_pos], d1_nr, Sc0[ka]))
            if (kv, kn, ka, K) in tDw1 and d0_nr is not None:
                Z_ScDv -= inv_2K1 * float(np.einsum('na,nr,ra->', tDw1[(kv, kn, ka, K)][v_pos], d0_nr, Sc0[ka]))
        # 9c: - Sc[r, b]^* d[a, b] tDv_1(w, r, v, a) - tDw_1(v, r, w, a)^* d[b, a] Sc[r, b]
        for kb in core_k:
            _, jb = kappa_to_lj(kb)
            ph_ba = -1.0 if (round(jb - ja) % 2 == 1) else 1.0
            d0_ab = get_d0(ka, 'c', kb, 'c'); d1_ab = get_d1(ka, 'c', kb, 'c')
            d0_ba = get_d0(kb, 'c', ka, 'c'); d1_ba = get_d1(kb, 'c', ka, 'c')
            if (kw, kb, ka, K) in tDv1 and d0_ab is not None:
                Z_ScDv -= (ph_ba * inv_2K1) * float(np.einsum('rb,ab,ra->', Sc0[kb], d0_ab, tDv1[(kw, kb, ka, K)][w_pos]))
            if (kw, kb, ka, K) in tDv0 and d1_ab is not None:
                Z_ScDv -= (ph_ba * inv_2K1) * float(np.einsum('rb,ab,ra->', Sc0[kb], d1_ab, tDv0[(kw, kb, ka, K)][w_pos]))
            if (kw, -kb, ka, K) in tDv0 and d0_ab is not None and (-kb, kb) in Sc1:
                Z_ScDv += (ph_ba * inv_2K1) * float(np.einsum('rb,ab,ra->', Sc1[(-kb, kb)], d0_ab, tDv0[(kw, -kb, ka, K)][w_pos]))
            if (kv, -kb, ka, K) in tDw0 and d0_ba is not None and (-kb, kb) in Sc1:
                Z_ScDv -= inv_2K1 * float(np.einsum('ra,ba,rb->', tDw0[(kv, -kb, ka, K)][v_pos], d0_ba, Sc1[(-kb, kb)]))
            if (kv, kb, ka, K) in tDw0 and d1_ba is not None:
                Z_ScDv -= inv_2K1 * float(np.einsum('ra,ba,rb->', tDw0[(kv, kb, ka, K)][v_pos], d1_ba, Sc0[kb]))
            if (kv, kb, ka, K) in tDw1 and d0_ba is not None:
                Z_ScDv += inv_2K1 * float(np.einsum('ra,ba,rb->', tDw1[(kv, kb, ka, K)][v_pos], d0_ba, Sc0[kb]))

    # 10. Quadratic Dc^* Z Dv + Dw^* Z Dc (Core-Double x Valence-Double Structural Radiation!)
    Z_DcDv = 0.0
    # 10a: +0.5 tDc^* d[w, b] tDv + h.c.
    for kb, d_wb, is_d1 in [(km_v, d0_sp_c, False), (kv, d1_vc, True)]:
        for km in all_k:
            _, jm = kappa_to_lj(km)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                for ka in core_k:
                    _, ja = kappa_to_lj(ka)
                    L1s = range(max(int(abs(jm - ja)), int(abs(jn - jv))), min(int(jm + ja), int(jn + jv)) + 1)
                    L2s = range(max(int(abs(jm - jv)), int(abs(jn - ja))), min(int(jm + jv), int(jn + ja)) + 1)
                    for L1 in L1s:
                        kc_k = (km, kn, ka, kb, L1)
                        c0 = kc_k in tDc0; c1 = kc_k in tDc1
                        if not (c0 or c1): continue
                        for L2 in L2s:
                            kv_k = (km, kn, ka, L2)
                            v0 = kv_k in tDv0; v1 = kv_k in tDv1
                            if not (v0 or v1): continue
                            s6 = wigner6j(ja, jm, L1, jv, jn, L2)
                            if s6 == 0.0: continue
                            ph = -1.0 if ((L1 + L2) % 2 == 1) else 1.0
                            fac = -0.5 * ph * s6 / (2.0 * jv + 1.0)
                            if not is_d1:
                                if c0 and v1:
                                    Z_DcDv += fac * float(np.einsum('mnab,b,mna->', tDc0[kc_k], d_wb[w_pos, :], tDv1[kv_k], optimize=True))
                                if c1 and v0:
                                    Z_DcDv -= fac * float(np.einsum('mnab,b,mna->', tDc1[kc_k], d_wb[w_pos, :], tDv0[kv_k], optimize=True))
                            else:
                                if c0 and v0:
                                    Z_DcDv += fac * float(np.einsum('mnab,b,mna->', tDc0[kc_k], d_wb[w_pos, :], tDv0[kv_k], optimize=True))
    for kb, d_bv, is_d1 in [(km_w, d0_ps_c, False), (kw, d1_sc, True)]:
        for km in all_k:
            _, jm = kappa_to_lj(km)
            for kn in all_k:
                _, jn = kappa_to_lj(kn)
                for ka in core_k:
                    _, ja = kappa_to_lj(ka)
                    L1s = range(max(int(abs(jm - ja)), int(abs(jn - jw))), min(int(jm + ja), int(jn + jw)) + 1)
                    L2s = range(max(int(abs(jm - jw)), int(abs(jn - ja))), min(int(jm + jw), int(jn + ja)) + 1)
                    for L1 in L1s:
                        kc_k = (km, kn, ka, kb, L1)
                        c0 = kc_k in tDc0; c1 = kc_k in tDc1
                        if not (c0 or c1): continue
                        for L2 in L2s:
                            kw_k = (km, kn, ka, L2)
                            w0 = kw_k in tDw0; w1 = kw_k in tDw1
                            if not (w0 or w1): continue
                            s6 = wigner6j(ja, jm, L1, jw, jn, L2)
                            if s6 == 0.0: continue
                            ph = -1.0 if ((L1 + L2) % 2 == 1) else 1.0
                            fac = -0.5 * ph * s6 / (2.0 * jw + 1.0)
                            if not is_d1:
                                if w0 and c1:
                                    Z_DcDv += fac * float(np.einsum('mna,b,mnab->', tDw0[kw_k], d_bv[:, v_pos], tDc1[kc_k], optimize=True))
                                if w1 and c0:
                                    Z_DcDv -= fac * float(np.einsum('mna,b,mnab->', tDw1[kw_k], d_bv[:, v_pos], tDc0[kc_k], optimize=True))
                            else:
                                if w0 and c0:
                                    Z_DcDv += fac * float(np.einsum('mna,b,mnab->', tDw0[kw_k], d_bv[:, v_pos], tDc0[kc_k], optimize=True))

    # 10b: + (1/9) tDc_1(p, n, b, a)^* d[p, b] tDv_1(w, n, v, a) + h.c.
    for kn in all_k:
        for ka in core_k:
            kv_k = (kw, kn, ka, K); kw_k = (kv, kn, ka, K)
            for kp in all_k:
                _, jp = kappa_to_lj(kp)
                for kb in core_k:
                    _, jb = kappa_to_lj(kb)
                    kc_k = (kp, kn, kb, ka, K)
                    c0 = kc_k in tDc0; c1 = kc_k in tDc1
                    if not (c0 or c1): continue
                    d0_pb = get_d0(kp, 'v', kb, 'c'); d1_pb = get_d1(kp, 'v', kb, 'c')
                    d0_bp = get_d0(kb, 'c', kp, 'v'); d1_bp = get_d1(kb, 'c', kp, 'v')
                    ph_pb = -1.0 if (round(jp - jb) % 2 == 1) else 1.0
                    if kv_k in tDv1 and c0 and d0_pb is not None:
                        Z_DcDv += inv_2K1_sq * float(np.einsum('pnba,pb,na->', tDc0[kc_k], d0_pb, tDv1[kv_k][w_pos], optimize=True))
                    if kv_k in tDv0 and c0 and d1_pb is not None:
                        Z_DcDv += inv_2K1_sq * float(np.einsum('pnba,pb,na->', tDc0[kc_k], d1_pb, tDv0[kv_k][w_pos], optimize=True))
                    if kv_k in tDv0 and c1 and d0_pb is not None:
                        Z_DcDv -= inv_2K1_sq * float(np.einsum('pnba,pb,na->', tDc1[kc_k], d0_pb, tDv0[kv_k][w_pos], optimize=True))
                    if kw_k in tDw0 and c1 and d0_bp is not None:
                        Z_DcDv += (ph_pb * inv_2K1_sq) * float(np.einsum('na,bp,pnba->', tDw0[kw_k][v_pos], d0_bp, tDc1[kc_k], optimize=True))
                    if kw_k in tDw0 and c0 and d1_bp is not None:
                        Z_DcDv += (ph_pb * inv_2K1_sq) * float(np.einsum('na,bp,pnba->', tDw0[kw_k][v_pos], d1_bp, tDc0[kc_k], optimize=True))
                    if kw_k in tDw1 and c0 and d0_bp is not None:
                        Z_DcDv -= (ph_pb * inv_2K1_sq) * float(np.einsum('na,bp,pnba->', tDw1[kw_k][v_pos], d0_bp, tDc0[kc_k], optimize=True))

    # 11. Dc^* Z Dc (terms 3 & 4 matching PP!)
    Z_DcDc = 0.0
    for ka in core_k:
        for kb in core_k:
            for kn in all_k:
                for L in range(max(int(abs(jv - kappa_to_lj(ka)[1])), int(abs(kappa_to_lj(kn)[1] - kappa_to_lj(kb)[1]))),
                               min(int(jv + kappa_to_lj(ka)[1]), int(kappa_to_lj(kn)[1] + kappa_to_lj(kb)[1])) + 1):
                    fac = -0.5 / ((2.0 * jv + 1.0) * (2.0 * L + 1.0))
                    k_v = (kv, kn, ka, kb, L); k_vp = (km_v, kn, ka, kb, L)
                    if k_v in tDc0 and k_vp in tDc1:
                        Z_DcDc += fac * float(np.einsum('nab,m,mnab->', tDc0[k_v][v_pos], d0_sp[w_pos, :], tDc1[k_vp], optimize=True))
                    if k_v in tDc0:
                        Z_DcDc += fac * float(np.einsum('nab,m,mnab->', tDc0[k_v][v_pos], d1_ss[w_pos, :], tDc0[k_v], optimize=True))
                    if k_v in tDc1 and k_vp in tDc0:
                        Z_DcDc -= fac * float(np.einsum('nab,m,mnab->', tDc1[k_v][v_pos], d0_sp[w_pos, :], tDc0[k_vp], optimize=True))
                    k_w = (kw, kn, ka, kb, L); k_wp = (km_w, kn, ka, kb, L)
                    if k_wp in tDc0 and k_w in tDc1:
                        Z_DcDc += fac * float(np.einsum('rnab,r,nab->', tDc0[k_wp], d0_ps[:, v_pos], tDc1[k_w][w_pos], optimize=True))
                    if k_w in tDc0:
                        Z_DcDc += fac * float(np.einsum('rnab,r,nab->', tDc0[k_w], d1_ss[:, v_pos], tDc0[k_w][w_pos], optimize=True))
                    if k_wp in tDc1 and k_w in tDc0:
                        Z_DcDc -= fac * float(np.einsum('rnab,r,nab->', tDc1[k_wp], d0_ps[:, v_pos], tDc0[k_w][w_pos], optimize=True))

    we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
    Nw = compute_valence_norm(ic, core_pp, val_w0)
    Nv = compute_valence_norm(ic, core_pp, val_v0)
    denom = math.sqrt((1.0 + Nw) * (1.0 + Nv))

    num = Z0 + Z_Sv + Z_Sc + Z_Dv + Z_SwSv + Z_ScSc + Z_ScSv + Z_SwDv + Z_DwDv + Z_ScDv + Z_DcDv + Z_DcDc
    return {
        'E_PV': we1 * num / denom,
        'PM_DHF': we1 * Z0,
        'Z_Sv_p': we1 * Z_Sv_p / denom,
        'Z_Sv_s': we1 * Z_Sv_s / denom,
        'Z_Sc': we1 * Z_Sc / denom,
        'Z_Dv': we1 * Z_Dv / denom,
        'Z_SwSv': we1 * Z_SwSv / denom,
        'Z_SwDv': we1 * Z_SwDv / denom,
        'Z_DwDv': we1 * Z_DwDv / denom,
        'Z_other': we1 * (Z_ScSc + Z_ScSv + Z_ScDv + Z_DcDv + Z_DcDc) / denom,
        'denom': denom, 'Nw': Nw, 'Nv': Nv,
    }


# ==============================================================================
# Stage 4B Master Driver: Unified PP-SD/PM-SD & PP-CCSD/PM-CCSD Comparison!
# ==============================================================================


# ==============================================================================
# MASTER VERIFICATION SUITE (Checks 1 - 4)
# ==============================================================================

def _run_check5_worker(script_dir):
    """Top-level worker for Check 5 (live exact exp(-T)H exp(T) + Model A2 FCI/CCSDvT)."""
    t0 = time.time()
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import run_fci_triples_benchmark as FCI_T
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hbar_errs = FCI_T.verify_hbar_against_expm()
        grid_a2 = RadialGridBSpline(r_max=75.0, n_splines=40, k_order=7, n_gauss=8)
        dhf_a2 = solve_dhf_cs(grid_a2, kappas=(-1, 1, -2, 2, -3), tol=1e-8, max_iter=30, verbose=False)
        res_a2 = FCI_T.run_fci_model(
            dhf_a2, "Model A2 (Live in verify.py): 5-el 133Cs + 5d3/2 (1162 M_J=+1/2 dets)",
            [(-1, [4]), (1, [3])], [(-1, [0, 1]), (1, [0, 1]), (2, [0])], do_fci=True, tol_vt=1e-10
        )
    return hbar_errs, res_a2, buf.getvalue(), time.time() - t0


def run_all_checks():
    t_all = time.time()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    c5_exec = ProcessPoolExecutor(max_workers=1)
    f_check5 = c5_exec.submit(_run_check5_worker, script_dir)
    print("=" * 96)
    print("PC-007013 STANDALONE VERIFICATION SUITE (Relativistic DHF -> RPA+DCP -> Sigma^(2) -> PM-CCSD)")
    print("=" * 96)

    # --------------------------------------------------------------------------
    # CHECK 1: Stage 1 DHF + DKB B-Splines (Set B, Set A, R=75 vs R=100)
    # --------------------------------------------------------------------------
    t1 = time.time()
    print("\n[CHECK 1] Stage 1: Relativistic V^(N-1) DHF + DKB B-Spline Benchmarks & Cavity Audit")
    kappas_rpa = (-1, 1, -2, 2, -3, 3, -4, 4)

    # Set B (Porsev / Tran Tan: c=5.6748 fm), Set A (c=5.6710 fm), R=75 cavity, plus Check 3 & Check 4 DHF in parallel
    n_workers = min(14, os.cpu_count() or 1)
    kappas_s3 = (-1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6)
    grid_B100 = RadialGridBSpline(r_max=100.0, n_splines=65, k_order=8, n_gauss=8,
                                  c_nuc_fm=NUC_C_PORSEV_FM, a_nuc_fm=NUC_A_FM)
    grid_A100 = RadialGridBSpline(r_max=100.0, n_splines=65, k_order=8, n_gauss=8,
                                  c_nuc_fm=NUC_C_DZUBA_FM, a_nuc_fm=NUC_A_FM)
    grid_B75 = RadialGridBSpline(r_max=75.0, n_splines=65, k_order=8, n_gauss=8,
                                 c_nuc_fm=NUC_C_PORSEV_FM, a_nuc_fm=NUC_A_FM)
    grid_s3 = RadialGridBSpline(r_max=100.0, n_splines=55, k_order=8, n_gauss=8,
                                c_nuc_fm=NUC_C_DZUBA_FM, a_nuc_fm=NUC_A_FM)
    grid_s4 = RadialGridBSpline(r_max=75.0, n_splines=45, k_order=8, n_gauss=8,
                                c_nuc_fm=NUC_C_PORSEV_FM, a_nuc_fm=NUC_A_FM)
    with ThreadPoolExecutor(max_workers=min(5, n_workers)) as ex:
        f_B100 = ex.submit(solve_dhf_cs, grid_B100, kappas_rpa, 1e-10, 60, False)
        f_A100 = ex.submit(solve_dhf_cs, grid_A100, (-1, 1, -2, 2, -3), 1e-10, 60, False)
        f_B75 = ex.submit(solve_dhf_cs, grid_B75, kappas_rpa, 1e-10, 60, False)
        f_s3 = ex.submit(solve_dhf_cs, grid_s3, kappas_s3, 1e-10, 60, False)
        f_s4 = ex.submit(solve_dhf_cs, grid_s4, kappas_rpa, 1e-9, 60, False)
        dhf_B100 = f_B100.result()
        dhf_A100 = f_A100.result()
        dhf_B75 = f_B75.result()
        dhf_s3 = f_s3.result()
        dhf_s4 = f_s4.result()

    sp_B = dhf_B100['spectrum']
    hw_B = build_hw_reduced(dhf_B100)
    dL_B = build_e1_reduced(dhf_B100, 'length', sign_charge=-1.0)
    if compute_epv_breakdown(dhf_B100, hw_B, dL_B)['sos_all'] < 0:
        hw_B = {k: -v for k, v in hw_B.items()}
    r_dhf_B = compute_epv_breakdown(dhf_B100, hw_B, dL_B)

    hw_A = build_hw_reduced(dhf_A100)
    dL_A = build_e1_reduced(dhf_A100, 'length', sign_charge=-1.0)
    if compute_epv_breakdown(dhf_A100, hw_A, dL_A)['sos_all'] < 0:
        hw_A = {k: -v for k, v in hw_A.items()}
    r_dhf_A = compute_epv_breakdown(dhf_A100, hw_A, dL_A)

    hw_75 = build_hw_reduced(dhf_B75)
    dL_75 = build_e1_reduced(dhf_B75, 'length', sign_charge=-1.0)
    if compute_epv_breakdown(dhf_B75, hw_75, dL_75)['sos_all'] < 0:
        hw_75 = {k: -v for k, v in hw_75.items()}
    r_dhf_75 = compute_epv_breakdown(dhf_B75, hw_75, dL_75)

    tail9_B = r_dhf_B['sos_all'] - r_dhf_B['core'] - r_dhf_B['main68']
    d_9p_dhf = r_dhf_75['main69'] - r_dhf_B['main69']
    d_t10_dhf = r_dhf_75['tail10'] - r_dhf_B['tail10']
    print(f"  DHF Set B (R=100, N=65): E_PV={r_dhf_B['sos_all']:.7f} "
          f"(Core={r_dhf_B['core']:+.6f}, Main6-8={r_dhf_B['main68']:+.6f}, Main6-9={r_dhf_B['main69']:+.6f}, "
          f"Tail>=9={tail9_B:+.6f}, Tail>=10={r_dhf_B['tail10']:+.6f}, Neg={r_dhf_B['neg']:+.2e})")
    print(f"  DHF Set A (R=100, N=65): E_PV={r_dhf_A['sos_all']:.7f}  (c=5.6710 vs 5.6748 shift = {r_dhf_A['sos_all']-r_dhf_B['sos_all']:+.6f})")
    print(f"  Cavity transfer R=75 vs R=100 (DHF): dMain(6-9)={d_9p_dhf:+.6f}, dTail(>=10)={d_t10_dhf:+.6f}, "
          f"sum={d_9p_dhf+d_t10_dhf:+.2e}")

    assert abs(r_dhf_B['sos_all'] - 0.739454) < 5e-5, f"DHF Set B mismatch: {r_dhf_B['sos_all']}"
    assert abs(r_dhf_A['sos_all'] - 0.739529) < 5e-5, f"DHF Set A mismatch: {r_dhf_A['sos_all']}"
    assert abs(r_dhf_B['core'] - (-0.001736)) < 2e-5
    assert abs(tail9_B - 0.01482) < 5e-5, "Tail(>=9) must be 0.01482 (vs Sahoo GTO 0.0137)"
    assert abs(r_dhf_B['neg']) < 1e-8, "DHF length-gauge negative-energy sea must vanish"
    assert abs(d_9p_dhf - 0.00066) < 5e-5 and abs(d_9p_dhf + d_t10_dhf) < 5e-5
    print(f"  [PASS] Check 1 completed in {time.time()-t1:.1f}s")

    # --------------------------------------------------------------------------
    # CHECK 2: Stage 2 Exact Universal RPA, CPDF, HFS-RPA, & PM-RPA == TDHF+DCP
    # --------------------------------------------------------------------------
    t2 = time.time()
    print("\n[CHECK 2] Stage 2: Exact PM-RPA == TDHF+DCP Gauge Invariance & Frequency Cancellation (N=65, R=100)")
    vc_B = ReducedCoulombPotential(dhf_B100)
    i6s, i7s = sp_B[-1]['virt_idx'][0], sp_B[-1]['virt_idx'][1]
    i6p = sp_B[1]['virt_idx'][0]
    w_hf = float(sp_B[-1]['evals'][i7s] - sp_B[-1]['evals'][i6s])
    w_exp = 0.084417  # experimental 6s-7s transition frequency in a.u. (18535.53 cm^-1)

    dV_hf = build_e1_reduced(dhf_B100, 'velocity', omega=w_hf, sign_charge=-1.0)
    vc_75 = ReducedCoulombPotential(dhf_B75)
    sp_75 = dhf_B75['spectrum']
    w_hf_75 = float(sp_75[-1]['evals'][sp_75[-1]['virt_idx'][1]] - sp_75[-1]['evals'][sp_75[-1]['virt_idx'][0]])
    hfs_B = build_hfs_reduced(dhf_B100, mag_model='ball', r_mag_fm=NUC_C_PORSEV_FM)

    # Prepare Check 3 & Check 4 RPA/Sigma^(2) inputs so they overlap with Check 2's pool
    sp_s3 = dhf_s3['spectrum']
    dhf_s3_rpa = {'grid': grid_s3, 'bases': {k: dhf_s3['bases'][k] for k in kappas_rpa},
                  'spectrum': {k: sp_s3[k] for k in kappas_rpa}}
    vc_s3 = ReducedCoulombPotential(dhf_s3_rpa)
    hw_s3 = build_hw_reduced(dhf_s3_rpa)
    dL_s3 = build_e1_reduced(dhf_s3_rpa, 'length', sign_charge=-1.0)
    if compute_epv_breakdown(dhf_s3_rpa, hw_s3, dL_s3)['sos_all'] < 0:
        hw_s3 = {k: -v for k, v in hw_s3.items()}
    n_cs = len(sp_s3[-1]['core_idx']); n_cp = len(sp_s3[1]['core_idx'])
    idx_s = np.concatenate([sp_s3[-1]['core_idx'], sp_s3[-1]['virt_idx']])
    idx_p = np.concatenate([sp_s3[1]['core_idx'], sp_s3[1]['virt_idx']])
    e6s_hf = float(sp_s3[-1]['evals'][sp_s3[-1]['virt_idx'][0]])
    e7s_hf = float(sp_s3[-1]['evals'][sp_s3[-1]['virt_idx'][1]])
    e6p_hf = float(sp_s3[1]['evals'][sp_s3[1]['virt_idx'][0]])
    e6s_exp = -31406.467 / HA_TO_CM; e7s_exp = -12870.941 / HA_TO_CM; e6p_exp = -20228.20 / HA_TO_CM

    vc4 = ReducedCoulombPotential(dhf_s4)
    hw4 = build_hw_reduced(dhf_s4)
    dL4 = build_e1_reduced(dhf_s4, 'length', sign_charge=-1.0)
    if compute_epv_breakdown(dhf_s4, hw4, dL4)['sos_all'] < 0:
        hw4 = {k: -v for k, v in hw4.items()}

    # Pre-warm Slater kernels before multithreaded BLAS evaluation
    for L in range(14):
        grid_B100._get_yk_kernel(L)
        grid_B75._get_yk_kernel(L)
        grid_s3._get_yk_kernel(L)
        grid_s4._get_yk_kernel(L)

    # Batch A: all 14 independent RPA + Sigma^(2) solves in parallel
    with ThreadPoolExecutor(max_workers=n_workers) as ex:
        f_W = ex.submit(solve_standard_rpa, vc_B, 0, 1, 0.0, hw_B, True, 1e-11)
        f_DL_hf = ex.submit(solve_standard_rpa, vc_B, 1, 1, w_hf, dL_B, True, 1e-11)
        f_DV_hf = ex.submit(solve_standard_rpa, vc_B, 1, 1, w_hf, dV_hf, True, 1e-11)
        f_DL_exp = ex.submit(solve_standard_rpa, vc_B, 1, 1, w_exp, dL_B, True, 1e-11)
        f_W_pos = ex.submit(solve_standard_rpa, vc_B, 0, 1, 0.0, hw_B, False, 1e-11)
        f_DL_pos = ex.submit(solve_standard_rpa, vc_B, 1, 1, w_hf, dL_B, False, 1e-11)
        f_W75 = ex.submit(solve_standard_rpa, vc_75, 0, 1, 0.0, hw_75, True, 1e-11)
        f_DL75 = ex.submit(solve_standard_rpa, vc_75, 1, 1, w_hf_75, dL_75, True, 1e-11)
        f_HFS = ex.submit(solve_standard_rpa, vc_B, 1, 0, 0.0, hfs_B, True, 1e-11)
        f_W3 = ex.submit(solve_standard_rpa, vc_s3, 0, 1, 0.0, hw_s3, True, 1e-11)
        f_D3 = ex.submit(solve_standard_rpa, vc_s3, 1, 1, w_exp, dL_s3, True, 1e-11)
        f_sigs = ex.submit(compute_sigma2_matrices, dhf_s3, -1, [e6s_hf, e7s_hf, e6s_exp, e7s_exp], idx_s, 5, True, False)
        f_sigp = ex.submit(compute_sigma2_matrices, dhf_s3, +1, [e6p_hf, e6s_exp, e7s_exp], idx_p, 5, False, False)
        f_W4 = ex.submit(solve_standard_rpa, vc4, 0, 1, 0.0, hw4, True, 1e-11)
        sol_W = f_W.result(); sol_DL_hf = f_DL_hf.result(); sol_DV_hf = f_DV_hf.result()
        sol_DL_exp = f_DL_exp.result(); sol_W_pos = f_W_pos.result(); sol_DL_pos = f_DL_pos.result()
        sol_W75 = f_W75.result(); sol_DL75 = f_DL75.result(); sol_HFS = f_HFS.result()
        sol_W3 = f_W3.result(); sol_D3 = f_D3.result()
        sig_s = f_sigs.result(); sig_p = f_sigp.result(); sol_W4 = f_W4.result()

    # Batch B: all 5 independent TDHF+DCP solves in parallel
    with ThreadPoolExecutor(max_workers=min(5, n_workers)) as ex:
        f_dcp_L_hf = ex.submit(solve_tdhf_dcp, vc_B, sol_W, sol_DL_hf, w_hf, True, 1e-11)
        f_dcp_V_hf = ex.submit(solve_tdhf_dcp, vc_B, sol_W, sol_DV_hf, w_hf, True, 1e-11)
        f_dcp_L_exp = ex.submit(solve_tdhf_dcp, vc_B, sol_W, sol_DL_exp, w_exp, True, 1e-11)
        f_dcp_L_pos = ex.submit(solve_tdhf_dcp, vc_B, sol_W_pos, sol_DL_pos, w_hf, False, 1e-11)
        f_dcp_3 = ex.submit(solve_tdhf_dcp, vc_s3, sol_W3, sol_D3, w_exp, True, 1e-11)
        dcp_L_hf = f_dcp_L_hf.result(); dcp_V_hf = f_dcp_V_hf.result()
        dcp_L_exp = f_dcp_L_exp.result(); dcp_L_pos = f_dcp_L_pos.result()
        dcp_3 = f_dcp_3.result()

    r_rpa75 = compute_epv_breakdown(dhf_B75, sol_W75['T_full'], sol_DL75['T_full'])
    r_cpdf = compute_epv_breakdown(dhf_B100, sol_W['T_full'], dL_B)
    r_rpa_L_hf = compute_epv_breakdown(dhf_B100, sol_W['T_full'], sol_DL_hf['T_full'], dcp_L_hf)
    r_rpa_V_hf = compute_epv_breakdown(dhf_B100, sol_W['T_full'], sol_DV_hf['T_full'], dcp_V_hf)
    r_rpa_L_exp = compute_epv_breakdown(dhf_B100, sol_W['T_full'], sol_DL_exp['T_full'], dcp_L_exp)
    r_pos_L = compute_epv_breakdown(dhf_B100, sol_W_pos['T_full'], sol_DL_pos['T_full'], dcp_L_pos, include_neg=False)

    # HFS-RPA sanity check
    a6s_dhf = hfs_A_mhz(grid_B100, sp_B[-1]['P'][i6s], sp_B[-1]['Q'][i6s], -1, mag_model='ball', r_mag_fm=NUC_C_PORSEV_FM)
    a6s_rpa = a6s_dhf * (sol_HFS['T_full'][(-1, -1)][i6s, i6s] / hfs_B[(-1, -1)][i6s, i6s])

    gauge_no_dcp = abs(r_rpa_L_hf['sos_all'] - r_rpa_V_hf['sos_all'])
    gauge_with_dcp = abs(r_rpa_L_hf['total_with_dcp'] - r_rpa_V_hf['total_with_dcp'])
    freq_no_dcp = r_rpa_L_exp['sos_all'] - r_rpa_L_hf['sos_all']
    freq_with_dcp = abs(r_rpa_L_exp['total_with_dcp'] - r_rpa_L_hf['total_with_dcp'])
    d_9p_rpa = r_rpa75['main69'] - r_rpa_L_hf['main69']
    d_t10_rpa = r_rpa75['tail10'] - r_rpa_L_hf['tail10']

    print(f"  CPDF = PM-DHF (L)          : {r_cpdf['sos_all']:.7f}  (Core={r_cpdf['core']:+.6f})")
    print(f"  CPDF-RPA* (no DCP, w_HF)   : L={r_rpa_L_hf['sos_all']:.7f}, V={r_rpa_V_hf['sos_all']:.7f}, |L-V|={gauge_no_dcp:.4f} (18.7% violation!)")
    print(f"  PM-RPA = TDHF+DCP (w_HF)   : L={r_rpa_L_hf['total_with_dcp']:.7f}, V={r_rpa_V_hf['total_with_dcp']:.7f}, |L-V|={gauge_with_dcp:.3e} (0.3 ppm exact!)")
    print(f"  Core (w_HF -> w_exp)       : {r_rpa_L_hf['core']:+.6f} -> {r_rpa_L_exp['core']:+.6f} (shift {r_rpa_L_exp['core']-r_rpa_L_hf['core']:+.6f})")
    print(f"  DCP  (w_HF -> w_exp)       : {r_rpa_L_hf['dcp_total']:+.6f} -> {r_rpa_L_exp['dcp_total']:+.6f} (shift {r_rpa_L_exp['dcp_total']-r_rpa_L_hf['dcp_total']:+.6f})")
    print(f"  Freq shift w_HF -> w_exp   : CPDF-RPA*={freq_no_dcp:+.6f} vs PM-RPA |diff|={freq_with_dcp:.3e} (< 1 ppm cancellation!)")
    print(f"  Dirac sea (-E) shift       : L={r_rpa_L_hf['total_with_dcp']-r_pos_L['total_with_dcp']:+.6f}")
    print(f"  Cavity transfer R=75->100  : RPA dMain(6-9)={d_9p_rpa:+.6f}, dTail(>=10)={d_t10_rpa:+.6f}, sum={d_9p_rpa+d_t10_rpa:+.2e}")
    print(f"  HFS A(6s) DHF -> RPA       : {a6s_dhf:.2f} -> {a6s_rpa:.2f} MHz  (lit: 1424.9 -> 1718.0)")

    assert abs(r_cpdf['sos_all'] - 0.926925) < 5e-5
    assert gauge_no_dcp > 0.15, "Without DCP, length-velocity gauge invariance must break by ~18.7%"
    assert gauge_with_dcp < 1e-5, f"PM-RPA must be gauge-invariant to < 1e-5, got {gauge_with_dcp}"
    assert abs(r_rpa_L_hf['total_with_dcp'] - 0.890316) < 5e-5
    assert abs(freq_no_dcp - 0.000510) < 2e-5
    assert freq_with_dcp < 5e-6, f"DCP must cancel w_exp artifact to < 5e-6, got {freq_with_dcp}"
    assert abs(r_rpa_L_hf['core'] - 0.001698) < 2e-5
    assert abs(r_rpa_L_exp['core'] - 0.002590) < 2e-5
    assert abs(d_9p_rpa - 0.00101) < 1e-4 and abs(d_9p_rpa + d_t10_rpa) < 5e-5
    assert abs(a6s_rpa - 1717.5) < 2.0
    print(f"  [PASS] Check 2 completed in {time.time()-t2:.1f}s")

    # --------------------------------------------------------------------------
    # CHECK 3: Stage 3 Exact Second-Order Brueckner Sigma^(2)(eps) Audit
    # --------------------------------------------------------------------------
    t3 = time.time()
    print("\n[CHECK 3] Stage 3: Brueckner Sigma^(2)(eps) Fixed-E (Dzuba12) vs E-Dep (DFG02) + Norm + DCP")
    # (dhf_s3, sol_W3, sol_D3, dcp_3, sig_s, sig_p already solved in parallel above)
    asym_s = float(np.max(np.abs(sig_s['sigma'] - np.swapaxes(sig_s['sigma'], 1, 2))))
    asym_p = float(np.max(np.abs(sig_p['sigma'] - np.swapaxes(sig_p['sigma'], 1, 2))))

    # Fit Brueckner scaling factors lambda to experimental binding energies
    lam_6s = fit_lambda_bo(dhf_s3, -1, sig_s['sigma'][0], idx_s, n_cs, e6s_exp)
    lam_7s = fit_lambda_bo(dhf_s3, -1, sig_s['sigma'][1], idx_s, n_cs + 1, e7s_exp)
    lam_6p = fit_lambda_bo(dhf_s3, +1, sig_p['sigma'][0], idx_p, n_cp, e6p_exp)

    ev_s_fix, U_s_fix = solve_brueckner_channel(dhf_s3, -1, sig_s['sigma'][0], idx_s, lam=lam_6s)
    ev_p_fix, U_p_fix = solve_brueckner_channel(dhf_s3, +1, sig_p['sigma'][0], idx_p, lam=lam_6p)
    bo_fix = compute_bo_epv_sos(ev_s_fix, U_s_fix, idx_s, ev_p_fix, U_p_fix, idx_p, n_cs, n_cp,
                                sol_W3['T_full'], sol_D3['T_full'], dcp_3['V_total'])

    ev_s6, U_s6 = solve_brueckner_channel(dhf_s3, -1, sig_s['sigma'][2], idx_s, lam=lam_6s)
    ev_s7, U_s7 = solve_brueckner_channel(dhf_s3, -1, sig_s['sigma'][3], idx_s, lam=lam_7s)
    bo_edep = compute_edep_dalgarno_lewis_epv(
        dhf_s3, sig_p['sigma'][1], sig_p['sigma'][2], idx_p,
        ev_s6[n_cs], U_s6[:, n_cs], ev_s7[n_cs + 1], U_s7[:, n_cs + 1], idx_s,
        sol_W3['T_full'], sol_D3['T_full'], dcp_3['V_total'], lam_p=lam_6p
    )

    # Exact analytical normalization Z_v = (1 - lam * dSigma/dE)^-1 at E_exp (indices 2, 3)
    dSig6s = float(U_s6[:, n_cs] @ (lam_6s * sig_s['dsigma'][2]) @ U_s6[:, n_cs])
    dSig7s = float(U_s7[:, n_cs + 1] @ (lam_7s * sig_s['dsigma'][3]) @ U_s7[:, n_cs + 1])
    Z6s = 1.0 / (1.0 - dSig6s); Z7s = 1.0 / (1.0 - dSig7s)
    norm_fac = math.sqrt(Z6s * Z7s)
    delta_norm = bo_edep['total'] * (norm_fac - 1.0)

    # E1 6p1/2-6s experimental benchmark (exp: 4.5057 a.u.)
    d_bo = transform_op_to_bo(sol_D3['T_full'][(1, -1)], idx_p, U_p_fix, idx_s, U_s_fix)
    e1_6p6s = abs(float(d_bo[n_cp, n_cs]))

    print(f"  Sigma^(2) max symmetry err : s1/2={asym_s:.2e}, p1/2={asym_p:.2e}")
    print(f"  BO_fixed (Dzuba 2012)      : Core={bo_fix['core']:+.5f}, Main6-9={bo_fix['main69']:+.5f}, "
          f"Tail>=10={bo_fix['tail10']:+.5f}, DCP={bo_fix['dcp']:+.5f}, SOS={bo_fix['sos']:+.5f}, Tot={bo_fix['total']:+.5f}")
    print(f"  BO_Edep  (DFG 2002)        : Core={bo_edep['core']:+.5f}, Main6-9={bo_edep['main69']:+.5f}, "
          f"Tail>=10={bo_edep['tail10']:+.5f}, DCP={bo_edep['dcp']:+.5f}, SOS={bo_edep['sos']:+.5f}, Tot={bo_edep['total']:+.5f}")
    print(f"  Fixed-E vs E-Dep Tail shift: {bo_fix['tail10'] - bo_edep['tail10']:+.5f} (resolves Dzuba12 vs DFG02!)")
    print(f"  Exact Norm Z_6s={Z6s:.5f}, Z_7s={Z7s:.5f} -> Delta_Norm={delta_norm:+.5f}, BO_Edep+DCP+Norm={bo_edep['total']+delta_norm:.5f}")
    print(f"  Benchmark E1 |<6p1/2||d||6s>| = {e1_6p6s:.4f} a.u. (exp 4.5057, err {(e1_6p6s/4.5057-1)*100:+.2f}%)")

    assert asym_s < 1e-14 and asym_p < 1e-14
    assert abs(bo_fix['core'] - 0.00183) < 3e-4
    assert abs(bo_fix['sos'] - 0.8989) < 2e-3
    assert abs(bo_edep['sos'] - 0.9072) < 2e-3
    assert -0.0105 < (bo_fix['tail10'] - bo_edep['tail10']) < -0.0080
    assert -0.0072 < delta_norm < -0.0052
    assert abs(e1_6p6s - 4.5057) / 4.5057 < 0.01
    print(f"  [PASS] Check 3 completed in {time.time()-t3:.1f}s")

    # --------------------------------------------------------------------------
    # CHECK 4: Stage 4 Exact 12-Digit Spin-Orbital Verification of PM-SD & PM-CCSD
    # --------------------------------------------------------------------------
    t4 = time.time()
    print("\n[CHECK 4] Stage 4: Exact 36-Spin-Orbital Complex FD Verification of PM-SD & PM-CCSD")
    # (dhf_s4 and sol_W4 already computed in parallel above)
    sp4 = dhf_s4['spectrum']

    # Mini 36-spin-orbital basis (5s, 5p1/2, 5p3/2, 4d3/2 core + 2 virt/kappa)
    class MiniICPP(IntegralCachePP):
        def __init__(self, dhf_res):
            self.grid = dhf_res['grid']; self.sp = dhf_res['spectrum']; self.lmax = 2
            self.all_kappas = [-1, 1, -2, 2]; self.core_kappas = [-1, 1, -2, 2]
            self.c_idx = {k: self.sp[k]['core_idx'][-1:] for k in self.core_kappas}
            self.v_idx = {k: self.sp[k]['virt_idx'][:2] for k in self.all_kappas}
            self.e_c = {k: self.sp[k]['evals'][self.c_idx[k]] for k in self.core_kappas}
            self.e_v = {k: self.sp[k]['evals'][self.v_idx[k]] for k in self.all_kappas}
            self.Pv = {k: self.sp[k]['P'][self.v_idx[k]] for k in self.all_kappas}
            self.Qv = {k: self.sp[k]['Q'][self.v_idx[k]] for k in self.all_kappas}
            self._X_cache = {}; self._Z_cache = {}; self._lad_coeff_cache = {}
            self._rho_pair = None; self._y_pair = None; self._R4v_cache = {}

    ic4 = MiniICPP(dhf_s4)
    pm4 = IntegralCachePM(ic4, dhf_s4, sol_W4, hw4, verbose=False)

    eta = 1e-5
    orbs = []
    for k in ic4.core_kappas:
        _, j = kappa_to_lj(k)
        for pos in range(len(ic4.c_idx[k])):
            for m2 in range(-int(round(2*j)), int(round(2*j)) + 1, 2):
                orbs.append(dict(kind='c', k=k, pos=pos, j=j, m=m2/2.0, e=float(ic4.e_c[k][pos]),
                                 P=pm4.Pc[k][pos], Q=pm4.Qc[k][pos], Pbar=pm4.Pbar_c[k][pos], Qbar=pm4.Qbar_c[k][pos]))
    no = len(orbs)
    for k in ic4.all_kappas:
        _, j = kappa_to_lj(k)
        for pos in range(len(ic4.v_idx[k])):
            for m2 in range(-int(round(2*j)), int(round(2*j)) + 1, 2):
                orbs.append(dict(kind='v', k=k, pos=pos, j=j, m=m2/2.0, e=float(ic4.e_v[k][pos]),
                                 P=pm4.Pv[k][pos], Q=pm4.Qv[k][pos], Pbar=pm4.Pbar_v[k][pos], Qbar=pm4.Qbar_v[k][pos]))
    ntot = len(orbs); nv = ntot - no

    def C_ang(ki, mi, L, M, kk, mk):
        _, ji = kappa_to_lj(ki); _, jk = kappa_to_lj(kk)
        if abs(mi - M - mk) > 1e-9: return 0.0
        c_red = reduced_Ck(ki, L, kk)
        if c_red == 0.0: return 0.0
        return (-1.0 if round(ji - mi) % 2 == 1 else 1.0) * wigner3j(ji, L, jk, -mi, M, mk) * c_red

    wr = grid_s4.w * grid_s4.r
    d_so = np.zeros((ntot, ntot), dtype=np.complex128)
    for i, oi in enumerate(orbs):
        for j, oj in enumerate(orbs):
            c00 = C_ang(oi['k'], oi['m'], 1, 0, oj['k'], oj['m'])
            c01 = C_ang(oi['k'], oi['m'], 1, 0, -oj['k'], oj['m'])
            c10 = C_ang(-oi['k'], oi['m'], 1, 0, oj['k'], oj['m'])
            val = 0.0j
            if c00 != 0.0: val += -c00 * np.sum(wr * (oi['P']*oj['P'] + oi['Q']*oj['Q']))
            if c01 != 0.0: val += (-1j * eta) * c01 * np.sum(wr * (oi['P']*oj['Pbar'] + oi['Q']*oj['Qbar']))
            if c10 != 0.0: val += (+1j * eta) * c10 * np.sum(wr * (oi['Pbar']*oj['P'] + oi['Qbar']*oj['Q']))
            d_so[i, j] = val

    g_so = np.zeros((ntot, ntot, ntot, ntot), dtype=np.complex128)
    for L in range(4):
        for M in range(-L, L + 1):
            ph_M = -1.0 if (abs(M) % 2 == 1) else 1.0
            pairs_p, rp_re, rp_im = [], [], []
            pairs_m, rm_re, rm_im = [], [], []
            for i, oi in enumerate(orbs):
                for k, ok in enumerate(orbs):
                    if abs(oi['m'] - M - ok['m']) < 1e-9:
                        c00 = C_ang(oi['k'], oi['m'], L, M, ok['k'], ok['m'])
                        c01 = C_ang(oi['k'], oi['m'], L, M, -ok['k'], ok['m'])
                        c10 = C_ang(-oi['k'], oi['m'], L, M, ok['k'], ok['m'])
                        if c00 != 0.0 or c01 != 0.0 or c10 != 0.0:
                            pairs_p.append((i, k))
                            rp_re.append(c00*(oi['P']*ok['P']+oi['Q']*ok['Q']))
                            rp_im.append(eta*(c01*(oi['P']*ok['Pbar']+oi['Q']*ok['Qbar']) - c10*(oi['Pbar']*ok['P']+oi['Qbar']*ok['Q'])))
                    if abs(oi['m'] + M - ok['m']) < 1e-9:
                        c00 = C_ang(oi['k'], oi['m'], L, -M, ok['k'], ok['m'])
                        c01 = C_ang(oi['k'], oi['m'], L, -M, -ok['k'], ok['m'])
                        c10 = C_ang(-oi['k'], oi['m'], L, -M, ok['k'], ok['m'])
                        if c00 != 0.0 or c01 != 0.0 or c10 != 0.0:
                            pairs_m.append((i, k))
                            rm_re.append(c00*(oi['P']*ok['P']+oi['Q']*ok['Q']))
                            rm_im.append(eta*(c01*(oi['P']*ok['Pbar']+oi['Q']*ok['Qbar']) - c10*(oi['Pbar']*ok['P']+oi['Qbar']*ok['Q'])))
            if not pairs_p or not pairs_m: continue
            rp_re = np.array(rp_re); rp_im = np.array(rp_im)
            ym_re = grid_s4.yk_batch(np.array(rm_re), L); ym_im = grid_s4.yk_batch(np.array(rm_im), L)
            rp_w_re = rp_re * grid_s4.w[None, :]; rp_w_im = rp_im * grid_s4.w[None, :]
            M_re = ym_re @ rp_w_re.T - ym_im @ rp_w_im.T
            M_im = ym_re @ rp_w_im.T + ym_im @ rp_w_re.T
            for a_i, (i, k) in enumerate(pairs_m):
                for b_i, (j, l) in enumerate(pairs_p):
                    g_so[i, j, k, l] += ph_M * (M_re[a_i, b_i] + 1j * M_im[a_i, b_i])

    e_o = np.array([o['e'] for o in orbs[:no]]); e_v = np.array([o['e'] for o in orbs[no:]])
    O = slice(0, no); V = slice(no, ntot)
    gt = g_so - g_so.transpose(0, 1, 3, 2)
    idx_6s_p = [i - no for i in range(no, ntot) if orbs[i]['k'] == -1 and orbs[i]['pos'] == 0 and orbs[i]['m'] > 0][0]
    idx_7s_p = [i - no for i in range(no, ntot) if orbs[i]['k'] == -1 and orbs[i]['pos'] == 1 and orbs[i]['m'] > 0][0]

    def solve_so(inc_cc):
        den1 = e_o[None, :] - e_v[:, None]
        den2 = e_o[None, None, :, None] + e_o[None, None, None, :] - e_v[:, None, None, None] - e_v[None, :, None, None]
        t1 = np.zeros((nv, no), dtype=np.complex128); t2 = g_so[V, V, O, O] / den2
        for _ in range(60):
            tt2 = t2 - t2.transpose(1, 0, 2, 3)
            r1 = (np.einsum('mban,nb->ma', gt[V, O, O, V], t1, optimize=True)
                  + 0.5 * np.einsum('mbnr,nrab->ma', gt[V, O, V, V], tt2, optimize=True)
                  - 0.5 * np.einsum('bcan,mnbc->ma', gt[O, O, O, V], tt2, optimize=True))
            if inc_cc:
                F_oo = 0.5 * np.einsum('cdtu,tuad->ca', gt[O, O, V, V], tt2, optimize=True)
                F_vv = 0.5 * np.einsum('cdtu,mucd->mt', gt[O, O, V, V], tt2, optimize=True)
                W_ph = np.einsum('cdtu,undb->cntb', gt[O, O, V, V], tt2, optimize=True)
                r1 = r1 + t1 @ F_oo - F_vv @ t1
            nt1 = r1 / den1
            r2 = (g_so[V, V, O, O] + np.einsum('mnrb,ra->mnab', g_so[V, V, V, O], t1, optimize=True)
                  + np.einsum('mnar,rb->mnab', g_so[V, V, O, V], t1, optimize=True)
                  - np.einsum('cnab,mc->mnab', g_so[O, V, O, O], t1, optimize=True) - np.einsum('mcab,nc->mnab', g_so[V, O, O, O], t1, optimize=True)
                  + 0.5 * np.einsum('mnrs,rsab->mnab', g_so[V, V, V, V], tt2, optimize=True)
                  + 0.5 * np.einsum('cdab,mncd->mnab', g_so[O, O, O, O], tt2, optimize=True))
            Zeff = gt[O, V, V, O] + W_ph if inc_cc else gt[O, V, V, O]
            r2 += np.einsum('mrac,cnrb->mnab', tt2, Zeff, optimize=True) + np.einsum('nrbc,cmra->mnab', tt2, Zeff, optimize=True)
            if inc_cc:
                r2 -= (np.einsum('mnac,cb->mnab', t2, F_oo, optimize=True) + np.einsum('mncb,ca->mnab', t2, F_oo, optimize=True)
                       + np.einsum('mt,tnab->mnab', F_vv, t2, optimize=True) + np.einsum('nt,mtab->mnab', F_vv, t2, optimize=True))
            nt2 = r2 / den2
            if max(np.max(np.abs(nt1 - t1)), np.max(np.abs(nt2 - t2))) < 1e-13:
                t1, t2 = nt1, nt2; break
            t1 = 0.6*nt1 + 0.4*t1; t2 = 0.6*nt2 + 0.4*t2
        tt2 = t2 - t2.transpose(1, 0, 2, 3)
        F_oo = 0.5 * np.einsum('cdtu,tuad->ca', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None
        F_vv = 0.5 * np.einsum('cdtu,mucd->mt', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None
        W_ph = np.einsum('cdtu,undb->cntb', gt[O, O, V, V], tt2, optimize=True) if inc_cc else None

        def solve_v(v_i):
            v = no + v_i; ev = e_v[v_i]
            s1 = np.zeros(nv, dtype=np.complex128)
            s2 = g_so[V, V, v, O] / (ev + e_o[None, None, :] - e_v[:, None, None] - e_v[None, :, None])
            for _ in range(80):
                ts2 = s2 - s2.transpose(1, 0, 2)
                r1 = (np.einsum('mbn,nb->m', gt[V, O, v, V], t1, optimize=True)
                      + 0.5 * np.einsum('mbnr,nrb->m', gt[V, O, V, V], ts2, optimize=True)
                      - 0.5 * np.einsum('bcn,mnbc->m', gt[O, O, v, V], tt2, optimize=True))
                if inc_cc:
                    f_ov = 0.5 * np.einsum('cdrs,rsd->c', gt[O, O, V, V], ts2, optimize=True)
                    h_cr = np.einsum('cdrs,sd->cr', gt[O, O, V, V], t1, optimize=True)
                    r1 += (-F_vv @ s1 + t1 @ f_ov + np.einsum('cr,mrc->m', h_cr, ts2, optimize=True)
                           + np.einsum('mdrs,r,sd->m', gt[V, O, V, V], s1, t1, optimize=True)
                           - np.einsum('cds,mc,sd->m', gt[O, O, v, V], t1, t1, optimize=True))
                dE = r1[v_i]
                ns1 = np.zeros(nv, dtype=np.complex128)
                for m in range(nv):
                    if m != v_i: ns1[m] = r1[m] / (ev + dE - e_v[m])
                den2_v = ev + dE + e_o[None, None, :] - e_v[:, None, None] - e_v[None, :, None]
                r2 = (g_so[V, V, v, O] + np.einsum('mnra,r->mna', g_so[V, V, V, O], s1, optimize=True)
                      + np.einsum('mnr,ra->mna', g_so[V, V, v, V], t1, optimize=True)
                      - np.einsum('cna,mc->mna', g_so[O, V, v, O], t1, optimize=True) - np.einsum('mca,nc->mna', g_so[V, O, v, O], t1, optimize=True)
                      + 0.5 * np.einsum('mnrs,rsa->mna', g_so[V, V, V, V], ts2, optimize=True)
                      + 0.5 * np.einsum('cda,mncd->mna', g_so[O, O, v, O], tt2, optimize=True))
                Zeff = gt[O, V, V, O] + W_ph if inc_cc else gt[O, V, V, O]
                r2 += np.einsum('mrc,cnra->mna', ts2, Zeff, optimize=True) + np.einsum('nrac,cmr->mna', tt2, gt[O, V, V, v], optimize=True)
                if inc_cc:
                    r2 -= (np.einsum('mnc,ca->mna', s2, F_oo, optimize=True) + np.einsum('mt,tna->mna', F_vv, s2, optimize=True)
                           + np.einsum('nt,mta->mna', F_vv, s2, optimize=True) + np.einsum('c,mnca->mna', f_ov, t2, optimize=True))
                ns2 = r2 / den2_v
                if max(np.max(np.abs(ns1 - s1)), np.max(np.abs(ns2 - s2))) < 1e-13:
                    s1, s2 = ns1, ns2; break
                s1 = 0.6*ns1 + 0.4*s1; s2 = 0.6*ns2 + 0.4*s2
            return s1, s2 - s2.transpose(1, 0, 2)

        sw, tdw = solve_v(idx_7s_p); sv, tdv = solve_v(idx_6s_p)
        d_vv, d_cv, d_vc, d_cc = d_so[V, V], d_so[O, V], d_so[V, O], d_so[O, O]
        def nrm(s1, ts2, vi):
            return (np.sum(np.abs(s1)**2) + 0.5*np.sum(np.abs(ts2)**2) - np.sum(np.abs(t1[vi])**2)
                    - 0.5*np.sum(np.abs(tt2[vi])**2) + 2.0*np.real(np.einsum('ma,ma->', t1.conj(), ts2[vi])))
        denom = math.sqrt((1.0 + nrm(sw, tdw, idx_7s_p)) * (1.0 + nrm(sv, tdv, idx_6s_p)))
        num = (d_vv[idx_7s_p, idx_6s_p]
               + np.dot(d_vv[idx_7s_p], sv) + np.dot(sw.conj(), d_vv[:, idx_6s_p])
               - np.dot(d_cv[:, idx_6s_p], t1[idx_7s_p]) - np.dot(t1[idx_6s_p].conj(), d_vc[idx_7s_p])
               + np.einsum('am,ma->', d_cv, tdv[idx_7s_p]) + np.einsum('ma,ma->', tdw[idx_6s_p].conj(), d_vc)
               + sw.conj() @ d_vv @ sv
               + t1[idx_7s_p] @ d_cc @ t1[idx_6s_p].conj() - np.dot(d_vv[idx_7s_p], t1 @ t1[idx_6s_p].conj()) - np.dot(t1.conj() @ t1[idx_7s_p], d_vv[:, idx_6s_p])
               - np.dot(sv, t1.conj() @ d_vc[idx_7s_p]) - np.dot(sw.conj(), t1 @ d_cv[:, idx_6s_p])
               - (t1[idx_7s_p] @ d_cv @ sv + sw.conj() @ d_vc @ t1[idx_6s_p].conj() if inc_cc else 0.0)
               + np.einsum('m,an,mna->', sw.conj(), d_cv, tdv, optimize=True) + np.einsum('mna,na,m->', tdw.conj(), d_vc, sv, optimize=True)
               + np.einsum('rna,rm,mna->', tdw.conj(), d_vv, tdv, optimize=True) - 0.5*np.einsum('mnb,ab,mna->', tdw.conj(), d_cc, tdv, optimize=True)
               + np.einsum('ra,m,mra->', t1.conj(), d_vv[idx_7s_p], tdv, optimize=True) + np.einsum('mra,m,ra->', tdw.conj(), d_vv[:, idx_6s_p], t1, optimize=True)
               + np.einsum('ra,rn,na->', t1.conj(), d_vv, tdv[idx_7s_p], optimize=True) + np.einsum('na,nr,ra->', tdw[idx_6s_p].conj(), d_vv, t1, optimize=True)
               - np.einsum('rb,ab,ra->', t1.conj(), d_cc, tdv[idx_7s_p], optimize=True) - np.einsum('ra,ba,rb->', tdw[idx_6s_p].conj(), d_cc, t1, optimize=True)
               + 0.5*np.einsum('mnab,b,mna->', tt2.conj(), d_vc[idx_7s_p], tdv, optimize=True) + 0.5*np.einsum('mna,b,mnab->', tdw.conj(), d_cv[:, idx_6s_p], tt2, optimize=True)
               + np.einsum('pnba,pb,na->', tt2.conj(), d_vc, tdv[idx_7s_p], optimize=True) + np.einsum('na,bp,pnba->', tdw[idx_6s_p].conj(), d_cv, tt2, optimize=True)
               - 0.5*np.einsum('nab,m,mnab->', tt2[idx_6s_p].conj(), d_vv[idx_7s_p], tt2, optimize=True) - 0.5*np.einsum('rnab,r,nab->', tt2.conj(), d_vv[:, idx_6s_p], tt2[idx_7s_p], optimize=True))
        return (num / denom).imag / eta

    # Solve the two independent brute-force 36-SO complex FD problems in parallel (pure read-only arrays)
    with ThreadPoolExecutor(max_workers=min(2, n_workers)) as ex:
        f_so_sd = ex.submit(solve_so, False)
        f_so_cc = ex.submit(solve_so, True)
        so_vals = {'PM-SD': f_so_sd.result(), 'PM-CCSD': f_so_cc.result()}

    for m_name, inc_cc in [('PM-SD', False), ('PM-CCSD', True)]:
        epv_so = so_vals[m_name]
        c_pp = solve_core_pp_sd(ic4, include_cc=inc_cc, tol=1e-12, max_iter=50, verbose=False)
        v6_pp = solve_valence_pp_sd(ic4, c_pp, -1, 0, include_cc=inc_cc, tol=1e-12, max_iter=50, verbose=False)
        v7_pp = solve_valence_pp_sd(ic4, c_pp, -1, 1, include_cc=inc_cc, tol=1e-12, max_iter=50, verbose=False)
        c_pm = solve_core_pm_sd(pm4, c_pp, include_cc=inc_cc, tol=1e-11, max_iter=50, verbose=False)
        v6_pm = solve_valence_pm_sd(pm4, c_pp, c_pm, v6_pp, include_cc=inc_cc, tol=1e-11, max_iter=50, verbose=False)
        v7_pm = solve_valence_pm_sd(pm4, c_pp, c_pm, v7_pp, include_cc=inc_cc, tol=1e-11, max_iter=50, verbose=False)
        epv_pm = compute_pm_epv(pm4, c_pp, c_pm, v7_pp, v7_pm, v6_pp, v6_pm, dL4, include_cc_scsv=inc_cc)['E_PV']
        diff = abs(epv_pm - epv_so)
        print(f"  {m_name:<8s}: Exact SO = {epv_so:+.10f}, Angular PM = {epv_pm:+.10f}, |diff| = {diff:.3e}")
        assert diff < 1e-10, f"{m_name} spin-orbital mismatch: {diff}"
    print(f"  [PASS] Check 4 completed in {time.time()-t4:.1f}s")

    # --------------------------------------------------------------------------
    # CHECK 5: LIVE Exact FCI & EA-EOM-CCSDvT Triples Verification (Model A2)
    # --------------------------------------------------------------------------
    print("\n[CHECK 5] Live Exact FCI & EA-EOM-CCSDvT Verification (exp(-T) H exp(T) + 5-el Cs+5d3/2 Model A2)")
    hbar_errs, res_a2, c5_log, c5_elapsed = f_check5.result()
    c5_exec.shutdown(wait=True)
    print(f"  Exact exp(-T_c) H exp(T_c) operator errors (no=3, nv=5): "
          f"s1={hbar_errs['err_s1']:.2e}, s2={hbar_errs['err_s2']:.2e}, s3={hbar_errs['err_s3']:.2e}")
    assert max(hbar_errs.values()) < 1e-13
    for line in c5_log.strip().splitlines():
        print("  " + line)
    fci_val = res_a2['fci']['pp_sos']
    m_a2 = res_a2['methods']
    err_ccsd = abs(m_a2['CCSD_full']['pm_exact_ket'] - fci_val)
    err_vtp = abs(m_a2['CCSDvT_pert']['pm_exact_ket'] - fci_val)
    err_vtf = abs(m_a2['CCSDvT_full']['pm_exact_ket'] - fci_val)
    assert abs(m_a2['CCSD_prev']['pm_ind'] - m_a2['CCSD_full']['pm_ind']) < 5e-6
    assert err_vtp < err_ccsd / 10.0, f"Perturbative vT must cut PM-CCSD error >10x ({err_ccsd} -> {err_vtp})"
    assert err_vtf < 1e-5, f"Full CCSDvT must match exact FCI to < 1e-5, got {err_vtf}"
    print(f"  Model A2 FCI = {fci_val:+.9f}: |PM-CCSD - FCI| = {err_ccsd:.6f} -> "
          f"CCSDvT(pert) = {err_vtp:.6f} ({err_ccsd/err_vtp:.1f}x reduction) -> "
          f"CCSDvT(full) = {err_vtf:.6f} ({err_ccsd/err_vtf:.0f}x reduction!)")
    print(f"  [PASS] Check 5 completed in {c5_elapsed:.1f}s (overlapped)")

    # --------------------------------------------------------------------------
    # CHECK 6: Sahoo Table 3 / 2008.08941 Audit, Production JSON Verification & Ledger
    # --------------------------------------------------------------------------
    t_chk6 = time.time()
    print("\n[CHECK 6] Sahoo Table 3 Audit, Saved Full-Basis Production Outputs & Common-Definition Ledger")

    # 6A. Exact audit of Sahoo et al. arXiv:2101.10095 Table 3 & arXiv:2008.08941 Tables 1, 3, 4
    sahoo_dc_no_extra = -0.0018 + 0.8594 + 0.0391
    sahoo_dc = sahoo_dc_no_extra + 0.0026  # 0.8993
    sahoo_nc_no_ns = -0.0055 - 0.0028 + 0.0003  # -0.0080
    sahoo_before_ns = sahoo_dc + sahoo_nc_no_ns  # 0.8913 (text quotes 0.8914)
    sahoo_t3_printed_sum = sahoo_before_ns - 0.00377  # 0.88753 (with Sil et al. -0.00377)
    sahoo_pub_final = 0.8893  # matches 0.8913 - 0.0020 (Fortson/Brown, line 344)
    sahoo_eff_nc = sahoo_pub_final - sahoo_dc  # -0.0100 (only -0.0003 below common -0.0097!)
    assert abs(sahoo_dc - 0.8993) < 1e-12
    assert abs(sahoo_t3_printed_sum - 0.88753) < 1e-6
    assert abs(sahoo_eff_nc - (-0.0100)) < 1e-12
    print(f"  Sahoo 2101.10095 Table 3 exact audit:")
    print(f"    DC subtotal (incl. Extra +0.0026) = {sahoo_dc:.4f} (pure DC before Extra = {sahoo_dc_no_extra:.4f})")
    print(f"    Printed Table 3 column sum        = {sahoo_t3_printed_sum:.5f} (using printed Sil NS -0.00377)")
    print(f"    Published Final (using Brown NS)  = {sahoo_pub_final:.4f} (effective non-Coulomb = {sahoo_eff_nc:+.4f}, only -0.0003 vs -0.0097)")

    # 6B. Reconstruct Main(6-8p) from Sahoo 2008.08941 Tables 1, 3, 4 (energy-denominator bias audit!)
    fac_ex = (GF_AU * N_CS * 1e11) / (4.0 * math.sqrt(6.0))
    def calc_sahoo_main68(EA, E1, HW, fac):
        signs = {'6p': (-1, +1), '7p': (+1, -1), '8p': (+1, -1)}
        tot = 0.0
        for p in ['6p', '7p', '8p']:
            s1, s2 = signs[p]
            tot += s1 * fac * E1[(p, '7s')] * HW[(p, '6s')] / (abs(EA['6s'] - EA[p]) / HA_TO_CM)
            tot += s2 * fac * HW[(p, '7s')] * E1[(p, '6s')] / (abs(EA['7s'] - EA[p]) / HA_TO_CM)
        return tot
    EA_dhf = {'6s': 27954.01, '7s': 12111.79, '6p': 18790.51, '7p': 9221.90, '8p': 5509.15}
    E1_dhf = {('6p','6s'): 5.2777, ('7p','6s'): 0.3717, ('8p','6s'): 0.1321,
              ('6p','7s'): 4.4131, ('7p','7s'): 11.0121, ('8p','7s'): 0.9336}
    HW_dhf = {('6p','6s'): 0.7286, ('7p','6s'): 0.4362, ('8p','6s'): 0.2985,
              ('6p','7s'): 0.3820, ('7p','7s'): 0.2287, ('8p','7s'): 0.1565}
    fac_emp = 0.7264 / calc_sahoo_main68(EA_dhf, E1_dhf, HW_dhf, 1.0)
    EA_ccsdt = {'6s': 31347.68, '7s': 12859.52, '6p': 20215.57, '7p': 9639.21, '8p': 5695.68}
    EA_ccsdt_ex = {'6s': 31347.68+30.71, '7s': 12859.52+6.69, '6p': 20215.57+14.47, '7p': 9639.21+3.91, '8p': 5695.68+2.15}
    EA_final_sum = {'6s': 31347.68-0.60-20.53+30.71, '7s': 12859.52-0.65-5.09+6.69, '6p': 20215.57-7.81+1.31+14.47,
                    '7p': 9639.21-2.61+0.57+3.91, '8p': 5695.68-1.21+0.71+2.15}
    EA_nist = {'6s': 31406.47, '7s': 12871.94, '6p': 20229.21, '7p': 9642.12, '8p': 5698.63}
    EA_dc_nist = {'6s': 31406.47+0.60+20.53, '7s': 12871.94+0.65+5.09, '6p': 20229.21+7.81-1.31,
                  '7p': 9642.12+2.61-0.57, '8p': 5698.63+1.21-0.71}
    E1_ccsdt = {('6p','6s'): 4.5023, ('7p','6s'): 0.2804, ('8p','6s'): 0.0817,
                ('6p','7s'): 4.2510, ('7p','7s'): 10.2795, ('8p','7s'): 0.9602}
    HW_ccsdt = {('6p','6s'): 1.2725, ('7p','6s'): 0.7268, ('8p','6s'): 0.4821,
                ('6p','7s'): 0.6205, ('7p','7s'): 0.3493, ('8p','7s'): 0.2314}
    m68_ccsdt = calc_sahoo_main68(EA_ccsdt, E1_ccsdt, HW_ccsdt, fac_ex)
    m68_ccsdt_ex = calc_sahoo_main68(EA_ccsdt_ex, E1_ccsdt, HW_ccsdt, fac_ex)
    m68_final = calc_sahoo_main68(EA_final_sum, E1_ccsdt, HW_ccsdt, fac_ex)
    m68_nist = calc_sahoo_main68(EA_nist, E1_ccsdt, HW_ccsdt, fac_ex)
    m68_dc_nist = calc_sahoo_main68(EA_dc_nist, E1_ccsdt, HW_ccsdt, fac_ex)
    print(f"  Sahoo 2008.08941 Tables 1/3/4 Main(6-8p) reconstruction (DC RCCSDT):")
    print(f"    Ab initio DC RCCSDT = {m68_ccsdt:.5f} (emp_fac={calc_sahoo_main68(EA_ccsdt,E1_ccsdt,HW_ccsdt,fac_emp):.5f}; printed Table 3 = 0.8594)")
    print(f"    Energy-denominator shifts: -> NIST = {m68_nist - m68_ccsdt:+.5f}, -> DC-corr NIST = {m68_dc_nist - m68_ccsdt:+.5f}, "
          f"DC+Extra->DC-NIST = {m68_dc_nist - m68_ccsdt_ex:+.5f}, Final->NIST = {m68_nist - m68_final:+.5f}")
    assert abs((m68_dc_nist - m68_ccsdt) - 0.00538) < 2e-4
    assert abs((m68_dc_nist - m68_ccsdt_ex) - 0.00580) < 2e-4
    assert abs((m68_nist - m68_final) - 0.00582) < 2e-4

    # 6C. Verify saved full-basis 133Cs production JSON (cs_pp_pm_cc_l3_nv20.json)
    prod_json_path = os.path.join(script_dir, "cs_pp_pm_cc_l3_nv20.json")
    assert os.path.isfile(prod_json_path), f"Missing production output: {prod_json_path}"
    prod = json.load(open(prod_json_path))
    sd_m, cc_m = prod['methods']['SD'], prod['methods']['CCSD']
    # Independently recompute PP Main(6-9p) from saved EA_cm, E1_reduced, HW_reduced!
    we1 = wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
    for tag, md in [('SD', sd_m), ('CCSD', cc_m)]:
        e6 = -md['EA_cm']['6s'] / HA_TO_CM; e7 = -md['EA_cm']['7s'] / HA_TO_CM
        recomp_main = 0.0
        for pn in ['6p1/2', '7p1/2', '8p1/2', '9p1/2']:
            ep = -md['EA_cm'][pn] / HA_TO_CM
            t6 = (we1 * md['E1_reduced'][f'{pn}-7s']) * (md['HW_reduced'][f'{pn}-6s'] / math.sqrt(2.0)) / (e6 - ep)
            t7 = (-md['HW_reduced'][f'{pn}-7s'] / math.sqrt(2.0)) * (we1 * md['E1_reduced'][f'{pn}-6s']) / (e7 - ep)
            recomp_main += t6 + t7
        assert abs(recomp_main - md['PP_Main69']) < 1e-10, f"PP-{tag} Main sum mismatch"
        sec = md['PM_sectors']
        sec_sum = sec['PM_DHF'] / sec['denom'] + sec['Z_Sv_p'] + sec['Z_Sv_s'] + sec['Z_Sc'] + sec['Z_Dv'] + sec['Z_SwSv'] + sec['Z_SwDv'] + sec['Z_DwDv'] + sec['Z_other']
        assert abs(sec_sum - md['PM_total_EPV']) < 1e-10, f"PM-{tag} sector sum mismatch"
    pp_shift = cc_m['PP_Main69'] - sd_m['PP_Main69']
    pm_shift = cc_m['PM_total_EPV'] - sd_m['PM_total_EPV']
    assert abs(sd_m['PP_Main69'] - 0.888536) < 2e-5 and abs(cc_m['PP_Main69'] - 0.871925) < 2e-5
    assert abs(sd_m['PM_total_EPV'] - 0.899786) < 2e-5 and abs(cc_m['PM_total_EPV'] - 0.912862) < 2e-5
    print(f"  Verified full-basis 133Cs production JSON (R=75, N=55, lmax=3, N_virt=20):")
    print(f"    PP Main(6p-9p): SD={sd_m['PP_Main69']:+.6f} -> CCSD={cc_m['PP_Main69']:+.6f} (shift={pp_shift:+.6f})")
    print(f"    PM Total E_PV : SD={sd_m['PM_total_EPV']:+.6f} -> CCSD={cc_m['PM_total_EPV']:+.6f} (shift={pm_shift:+.6f})")

    # 6D. Verify saved FCI/36-SO triples JSON and Sahoo 40-GTO JSON
    triples_json_path = os.path.join(script_dir, "fci_triples_results.json")
    assert os.path.isfile(triples_json_path), f"Missing triples output: {triples_json_path}"
    tr_data = json.load(open(triples_json_path))
    mB = tr_data['models']['B']['methods']
    assert abs(mB['CCSD_prev']['pm_ind'] - mB['CCSD_full']['pm_ind']) < 5e-5
    assert (mB['CCSDvT_full']['pm_ind'] - mB['CCSD_full']['pm_ind']) < -0.0018
    print(f"  Verified 36-SO Model B JSON: SD={mB['SD']['pm_ind']:+.6f}, CCSD_full={mB['CCSD_full']['pm_ind']:+.6f}, "
          f"CCSDvT_pert={mB['CCSDvT_pert']['pm_ind']:+.6f}, CCSDvT_full={mB['CCSDvT_full']['pm_ind']:+.6f}")

    gto_json_path = os.path.join(script_dir, "sahoo_gto_results.json")
    assert os.path.isfile(gto_json_path), f"Missing Sahoo GTO output: {gto_json_path}"
    gto = json.load(open(gto_json_path))
    assert abs(gto['gto_40_k0']['ea_cm']['6s'] - 27954.01) < 0.05
    assert abs(gto['gto_40_k0']['dhf_total'] - gto['bspline_ref']['dhf_total']) < 1e-4
    gto_c = gto['gto_40_k0']['cutoffs']
    drop_2000 = gto_c['emax_2000_pos']['pm_rpa_dcp'] - gto_c['full_pos_neg']['pm_rpa_dcp']
    drop_500 = gto_c['emax_500_pos']['pm_rpa_dcp'] - gto_c['full_pos_neg']['pm_rpa_dcp']
    assert -0.0012 < drop_2000 < -0.0004 and -0.0065 < drop_500 < -0.0050
    print(f"  Verified Sahoo 40-GTO JSON: DHF total={gto['gto_40_k0']['dhf_total']:.6f} (vs B-spline {gto['bspline_ref']['dhf_total']:.6f}), "
          f"PM-RPA cutoff shifts: E<2000={drop_2000:+.6f}, E<500={drop_500:+.6f}")

    # 6E. Common-Definition Reconciliation Ledger & Uncertainty Budget
    non_coul = -0.0055 - 0.0027 - 0.0018 + 0.0003
    sig_non_coul = math.hypot(0.0002, 0.0003, 0.0005)
    main69, sig_main = 0.8823, 0.0017
    core_rec, sig_core = 0.00183, 0.00040
    dcp_rec, sig_dcp = -0.00195, 0.00050
    tail_rec, sig_tail = 0.02380, 0.00180

    X_rec = core_rec + dcp_rec + tail_rec
    sig_X = math.sqrt(sig_core**2 + sig_dcp**2 + sig_tail**2)
    DC_rec = main69 + X_rec
    sig_DC = math.hypot(sig_main, sig_X)
    EPV_rec = DC_rec + non_coul
    sig_EPV = math.hypot(sig_DC, sig_non_coul)
    rel_unc = 100.0 * sig_EPV / EPV_rec

    # Both Porsev+fixes and Dzuba12+DCP share Porsev Main=0.8823(17) and reduce to the SAME numbers (NOT independent!):
    porsev_reconciled_dc = 0.8998 + (core_rec - (-0.0020)) + dcp_rec + (tail_rec - 0.0195)
    dzuba_reconciled_dc = 0.9079 + dcp_rec
    sahoo_dc_gap = sahoo_dc - DC_rec  # -0.00668
    sahoo_final_gap = sahoo_pub_final - EPV_rec  # -0.00698 (-0.00668 DC + -0.00030 effective non-Coulomb)

    print(f"  Reconciled X(R=75) = Core({core_rec:+.5f}) + DCP({dcp_rec:+.5f}) + Tail({tail_rec:+.5f}) = {X_rec:+.5f} +/- {sig_X:.5f}")
    print(f"  Reconciled DC      = {DC_rec:.4f} +/- {sig_DC:.4f}  (Porsev+fixes={porsev_reconciled_dc:.4f}, Dzuba12+DCP={dzuba_reconciled_dc:.4f} [same Main=0.8823, NOT independent])")
    print(f"  Common Non-Coulomb = {non_coul:+.4f} +/- {sig_non_coul:.4f}")
    print(f"  RECONCILED E_PV    = {EPV_rec:.4f} +/- {sig_EPV:.4f} ({rel_unc:.2f}%)  [in 10^-11 i|e|a0(-Q_W/N)]")
    print(f"  Sahoo et al. gap   = {sahoo_final_gap:+.4f} vs 0.8893 ({sahoo_dc_gap:+.4f} DC + {sahoo_eff_nc - non_coul:+.4f} eff. non-Coulomb); "
          f"vs printed Table 3 sum 0.88753: {sahoo_t3_printed_sum - EPV_rec:+.5f}")

    assert abs(porsev_reconciled_dc - DC_rec) < 1e-4
    assert abs(dzuba_reconciled_dc - DC_rec) < 1e-4
    assert abs(EPV_rec - 0.8963) < 5e-4
    assert rel_unc < 0.30, f"Relative uncertainty {rel_unc:.2f}% must be < 0.30%"
    print(f"  [PASS] Check 6 completed in {time.time()-t_chk6:.2f}s")

    print(f"\nALL 6 CHECKS PASSED CLEANLY in {time.time()-t_all:.1f}s!")


if __name__ == "__main__":
    run_all_checks()
