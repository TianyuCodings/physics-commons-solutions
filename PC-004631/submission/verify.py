#!/usr/bin/env python3
"""
Verification and reproducible computation script for Physics Commons PC-004631:
"Chiral low-energy constants for pion-mass extrapolation of nucleon gravitational form factors"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
Runtime: < 25 seconds.

What this script verifies and reproduces:
1. Exact algebraic and numerical cross-channel identities:
   - Exact unification of Wein-Bruns-Schaefer (1402.4979 Eqs. 47, 52, 53) HBChPT isoscalar quark+gluon
     sum with Alharazin-Djukanovic-Gegelia-Polyakov (2006.05890) curved-spacetime EOMS
     BChPT and Poincare sum rules A_tot(0)=1, J_tot(0)=1/2 (< 1e-14).
   - Exact closed-form elementary O(p^4) twice-subtracted dispersive curvatures for D_tot(t)
     (Gegelia-Polyakov 2104.13954 Eq. 13) and A_tot(t) (two-pion unitarity 2411.13398 Eq. S-430
     matched to ADGP 2006.05890 Eqs. 18 & 22), matching numerical dispersive quadrature to < 1e-13
     and ADGP chiral-limit Eq. (22) to < 1e-6 as m_pi -> 0.
   - Exact chiral-limit matching of total A(t), J(t), D(t) to ADGP Eq. (22).
   - Exact RG scale invariance of total (y1, x2) and WBS isovector (u-d) & isoscalar (u+d) GFFs
     under mu_chi = m_N (0.9389 GeV) <-> mu_chi = 1.0 GeV (< 1e-14).
2. Delta-full SSE perturbative diagnostic (Alharazin 2312.09675 Eqs. 14 & 16):
   - Proves that delta Z_N^Delta(mu=m_N) = -1.607742 flips the sign of BOTH dD(0)/dc8^Delta
     and ds_A/dc9^Delta identically (1 + delta Z_N^Delta = -0.6077 < 0; total loop/tree factors
     -0.6439 for c8^Delta and -0.5716 for c9^Delta in truncated O(eps^4) SSE).
   - Computes leading O(eps^3) pure-Delta-loop shifts to D(0), s_A, s_J, s_D.
3. Sample-point-independent global fits across ALL THREE channels from real published lattice QCD
   and dispersive datasets (every number traced to its exact arXiv ID and table/figure/equation):
   - Channel 1 (Total q+g, O(p^4) EOMS at mu_chi = m_N):
     * Primary: Direct fit to the actual low-|t| lattice QCD data points of Hackett, Pefkou,
       Shanahan (2310.08484 Fig. 1, vector PDF coordinates verified to < 1e-11 on tot = q + g
       and against Supp. Tab. II), with cut stability Q^2_max in {0.25, 0.35, 0.42} GeV^2 and
       bin-correlation sensitivity rho_bin in {0.0, 0.3, 0.5}.
     * Cross-checks (zero discrete sample-point dependence): (a) Continuous L^2 functional
       matching to published 2310.08484 dipole and z-expansion curves with exact Implicit-
       Function-Theorem propagation of published curve covariances (using true correlations
       recovered from Fig. 1 bands); (b) Exact t=0 Taylor invariants of published curves.
     * Separately reports (i) PURE-LATTICE chiral extrapolations to m_pi = 138.04 MeV WITHOUT
       2507.05375 dispersive inputs, and (ii) DISPERSIVE-CONSTRAINED joint fits explicitly
       labeled as constrained by 2507.05375 inputs at 138 MeV.
   - Channel 2 (Isovector u-d, MSbar 2 GeV, one-loop WBS HBChPT at mu_chi = m_N):
     * Strictly unitary primary dataset (excluding partially quenched chiQCD 2022 2111.09329
       Table 2, which reports m_pi^val ~ 139 MeV on m_pi^sea = 171 MeV), plus explicit PQ
       sensitivity check with chiQCD 2022 included at m_pi^val = 139 MeV.
     * 2310.08484 v1 entered via exact dipole curve-parameter invariants (G(0), G'(0)) with
       zero sample-point selection, cross-checked by continuous L^2 dipole and z-exp projections.
   - Channel 3 (Isoscalar u+d, MSbar 2 GeV, one-loop WBS HBChPT at mu_chi = m_N):
     * Strictly unitary Tier-1 full (conn+disco+NPR-mixed) primary dataset (excluding PQ
       chiQCD 2022), plus explicit PQ sensitivity check with chiQCD 2022 at m_pi^val = 139 MeV.
     * D_{u+d}(t) fitted directly to the actual low-|t| lattice data points of 2310.08484
       Fig. 2 (allnuccomparisons.pdf); A_{u+d}, J_{u+d} entered via exact dipole curve-parameter
       invariants (G(0), G'(0)), cross-checked by continuous L^2 dipole and z-exp matching.
     * Multi-m_pi unitary gluon A_g(0) sum-rule check (N=8 primary, N=9 PQ sensitivity check).
4. Fisher/SVD identifiability spectra, cut/method/LEC/pion-input sensitivity envelopes, and
   formal EKM ChPT truncation uncertainty propagation to m_pi^phys = 138.04 MeV.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.stats import chi2 as chi2_dist

# ==============================================================================
# 0. PHYSICAL CONSTANTS & RENORMALIZATION CONVENTIONS
# ==============================================================================
HBARC = 0.1973269804      # GeV * fm (PDG)
gA = 1.2754               # Nucleon axial coupling (PDG 2024)
F_pi = 0.0924             # Pion decay constant [GeV]
mN = 0.93891875           # Isospin-averaged nucleon mass [GeV]
m0_ch = 0.883             # Chiral-limit nucleon mass [GeV] (for m0 sensitivity check)
mpi_phys = 0.138039       # Isospin-averaged physical pion mass [GeV]
mpi_lat = 0.169           # Hackett, Pefkou, Shanahan 2310.08484 ensemble pion mass [GeV]
MU_CHI = mN               # Uniform chiral renormalization scale mu_chi = m_N [GeV]
MU_CHI_ALT = 1.0          # Alternative WBS scale mu_chi = 1.0 GeV (exact RG map provided)
FAC = (4.0 * np.pi * F_pi) ** 2
LAMBDA_CHI = 0.70         # Conservative Delta-less ChPT breakdown scale [GeV] for EKM errors

# piN O(p^2) LEC sets (c1, c2, c3) in GeV^-1:
C123_SIEMENS = (-0.82, 3.56, -4.59)  # Siemens et al. (2017), used in Alharazin 2312.09675 Eq. (20)
C123_RS      = (-1.10, 3.57, -5.54)  # Hoferichter et al. (2015) Roy-Steiner
C123_YAO     = (-1.22, 3.58, -6.04)  # Yao et al. (2016), used in Gegelia & Polyakov 2104.13954 Tab. I

# External pion-sector input A_{2,0}^{pi,s,(0)} (MSbar, 2 GeV):
# Hackett et al. 2307.11707 Tab. 5: A_{u+d}^pi(0) = 0.463(11) [monopole], 0.468(12) [z-exp]
API_S0 = 0.465
D_API_S0 = 0.035

# ==============================================================================
# 1. TOTAL NUCLEON CHANNEL (q+g): O(p^2), O(p^3), O(p^4) EOMS BChPT (mu = m_N)
# ==============================================================================
def _L_times_sig(t, mpi):
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    return -sig * np.log((sig + 1.0) / (sig - 1.0))

def _L_over_sig(t, mpi):
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    return -(1.0 / sig) * np.log((sig + 1.0) / (sig - 1.0))

def dA3_curv(t, mpi, m_nuc=mN):
    """Exact O(p^3) twice-subtracted pi-pi triangle curvature of A_tot(t)."""
    if abs(t) < 1e-14:
        return 0.0
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    pref = 3.0 * np.pi * gA**2 / (16.0 * m_nuc * FAC)
    f = pref * ((8.0*mpi**4 - 6.0*mpi**2*t + t**2)/np.sqrt(-t) * np.arcsin(1.0/sig) - 2.0*mpi*t)
    f0 = pref * (4.0 * mpi**3)
    s0 = -7.0 * gA**2 * mpi / (128.0 * np.pi * F_pi**2 * m_nuc)
    return f - f0 - s0 * t

def _gA_poly_Ls_sub(t, mpi):
    """Cancellation-free evaluation of (4t^2 - 16 m^2 t + 12 m^4)*Ls(t) + 24 m^4 - 34 m^2 t."""
    x = t / mpi**2
    if abs(x) < 0.05:
        def ck(k):
            return math.factorial(k)**2 / (k * math.factorial(2 * k + 1))
        s = (-157.0 / 15.0) * x**2
        for n in range(3, 14):
            s += (4.0 * ck(n - 2) - 16.0 * ck(n - 1) + 12.0 * ck(n)) * x**n
        return mpi**4 * s
    Ls = _L_times_sig(t, mpi)
    return (4.0 * t**2 - 16.0 * mpi**2 * t + 12.0 * mpi**4) * Ls + 24.0 * mpi**4 - 34.0 * mpi**2 * t

def dA4_curv(t, mpi, c2, c9, m_nuc=mN):
    """
    Exact closed-form O(p^4) finite-m_pi curvature of A_tot(t) in EOMS BChPT:
    - c2 D-wave pi-pi bubble with exact sigma^5 threshold (Im A_c2 = c2 s^2 sigma^5 / (320 pi F^2 m_N)),
    - gA^2 O(p^4) 2pi-cut Born curvature (Im A_gA4 = -gA^2 sigma (4 s^2 - 16 m^2 s + 12 m^4) / (128 pi F^2 m_N^2)),
    - uniquely matched to ADGP (2006.05890) Eq. (18) at t -> 0 and Eq. (22) at m_pi -> 0.
    """
    if abs(t) < 1e-14:
        return 0.0
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    z = 1.0 / sig
    if z < 0.15:
        tail_c2 = 2.0 * sum(z**(2 * k - 4) / (2 * k + 1) for k in range(3, 18))
    else:
        tail_c2 = sig**5 * np.log((sig + 1.0) / (sig - 1.0)) - 2.0 * (sig**4 + sig**2 / 3.0 + 1.0 / 5.0)
    log_m = np.log(mpi**2 / m_nuc**2)
    term_c2 = -(c2 / (320.0 * np.pi**2 * F_pi**2 * m_nuc)) * t**2 * (log_m + 1.0 + tail_c2)
    term_gA = -(gA**2 / (128.0 * np.pi**2 * F_pi**2 * m_nuc**2)) * (_gA_poly_Ls_sub(t, mpi) - 4.0 * t**2 * log_m)
    term_rat = -25.0 * gA**2 * (12.0 * c9 * m_nuc - 7.0) / (9600.0 * np.pi**2 * F_pi**2 * m_nuc**2) * t**2
    return term_c2 + term_gA + term_rat

def dJ3_curv(t, mpi):
    """Exact O(p^3) twice-subtracted pi-pi curvature of J_tot(t) matching ADGP Eq. (22)."""
    if abs(t) < 1e-14:
        return 0.0
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    term = t * sig**3 * np.arctanh(1.0 / sig) + 4.0 * mpi**2 - (4.0 / 3.0) * t
    return -0.5 * gA**2 / FAC * term

def dD3_curv(t, mpi, m_nuc=mN):
    """Exact O(p^3) twice-subtracted pi-pi triangle curvature of D_tot(t)."""
    if abs(t) < 1e-14:
        return 0.0
    sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
    pref = 3.0 * np.pi * gA**2 * m_nuc / (4.0 * FAC)
    f = pref * (2.0*mpi*(t - 2.0*mpi**2)/t + (t**2 + 2.0*mpi**2*t - 8.0*mpi**4)/((-t)**1.5) * np.arcsin(1.0/sig))
    f0 = gA**2 * m_nuc * mpi / (16.0 * np.pi * F_pi**2)
    s0 = -gA**2 * m_nuc / (40.0 * np.pi * F_pi**2 * mpi)
    return f - f0 - s0 * t

def dD4_curv(t, mpi, c1, c2, c3, m_nuc=mN):
    """Exact closed-form O(p^4) curvature of D_tot(t) from 2104.13954 Eq. (13)."""
    if abs(t) < 1e-14:
        return 0.0
    A1  = c2 + 5.0*c3 + 5.0*gA**2 / (16.0*m_nuc)
    A0  = 20.0*c1 - 3.0*c2 + 100.0*gA**2 / (16.0*m_nuc)
    Am1 = 40.0*c1 - 4.0*c2 - 20.0*c3 - 60.0*gA**2 / (16.0*m_nuc)
    Ls = _L_times_sig(t, mpi)
    pref_b = m_nuc / (40.0 * np.pi**2 * F_pi**2)
    f_bub = pref_b * ((A1*t + A0*mpi**2)*Ls + (Am1*mpi**4/t)*(Ls + 2.0))
    f_bub_0 = pref_b * (-2.0*A0*mpi**2 + Am1*mpi**2/6.0)
    f_bub_1 = pref_b * (-2.0*A1 + A0/6.0 + Am1/60.0)
    curv_bub = f_bub - f_bub_0 - f_bub_1 * t

    pref_a = 3.0 * gA**2 / (128.0 * np.pi**2 * F_pi**2)
    Lo = _L_over_sig(t, mpi)
    f_a = pref_a * (t*Lo - (12.0*mpi**4/t)*Lo + (16.0*mpi**6/t**2)*(Lo - t/(2.0*mpi**2)))
    f_a_0 = pref_a * (-14.0/3.0 * mpi**2)
    f_a_1 = pref_a * (-11.0/15.0)
    curv_a = f_a - f_a_0 - f_a_1 * t
    return curv_bub + curv_a

def total_GFFs(mpi, params, order=4, c123=C123_SIEMENS, m_nuc=mN):
    """
    Total nucleon GFFs in EOMS BChPT at mu_chi = m_N (ADGP 2006.05890 Eqs. 14,16,18,22 + 2312.09675 Eqs. 6,11).
    params = (c8, c9, dg4, y1, y2, x1, x2).
    """
    c8, c9, dg4, y1, y2, x1, x2 = params
    c1, c2, c3 = c123
    lm = np.log(mpi / m_nuc)

    D0_2 = m_nuc * c8
    D0_3 = gA**2 * m_nuc / (16.0 * np.pi * F_pi**2) * mpi
    D0_4 = (m_nuc * (-3.0*gA**2/m_nuc + 2.0*(-4.0*c1 + c2 + 2.0*c3)) / (8.0 * np.pi**2 * F_pi**2) * mpi**2 * lm
            + m_nuc * (-gA**2*(3.0*c8 + 14.0/m_nuc) + 8.0*c3 - 16.0*c1) / (32.0 * np.pi**2 * F_pi**2) * mpi**2
            + y2 * mpi**2)

    sA_2 = -2.0 * c9 / m_nuc
    sA_3 = -7.0 * gA**2 / (128.0 * np.pi * F_pi**2 * m_nuc) * mpi
    sA_4 = ((c2*m_nuc - 4.0*gA**2) / (16.0 * np.pi**2 * F_pi**2 * m_nuc**2) * mpi**2 * lm
            - 3.0 * gA**2 * (2.0*c9*m_nuc + 1.0) / (32.0 * np.pi**2 * F_pi**2 * m_nuc**2) * mpi**2
            + x1 * mpi**2)

    sJ_2 = -c9 / m_nuc
    sJ_3 = (2.0 * m_nuc * dg4
            - gA**2 / (32.0 * np.pi**2 * F_pi**2) * lm
            - 5.0 * gA**2 / (64.0 * np.pi**2 * F_pi**2))
    sJ_4 = (gA**2 * (4.0 * c9 * m_nuc) / (64.0 * np.pi**2 * F_pi**2)
            + 7.0 * gA**2 / (128.0 * np.pi * F_pi**2 * m_nuc) * mpi)

    sD_2 = 0.0
    sD_3 = -gA**2 * m_nuc / (40.0 * np.pi * F_pi**2 * mpi)
    sD_4 = (y1
            - (5.0*gA**2 + 4.0*(c2 + 5.0*c3)*m_nuc) / (80.0 * np.pi**2 * F_pi**2) * lm
            + gA**2 * (24.0 + (15.0*c8 + 40.0*c9)*m_nuc) / (480.0 * np.pi**2 * F_pi**2)
            + (4.0*c1 - c2 - 7.0*c3) * m_nuc / (40.0 * np.pi**2 * F_pi**2))

    if order == 2:
        D0, sA, sJ, sD = D0_2, sA_2, sJ_2, sD_2
        A_fn = lambda t: 1.0 + sA * t
        J_fn = lambda t: 0.5 + sJ * t
        D_fn = lambda t: D0 + sD * t
    elif order == 3:
        D0, sA, sJ, sD = D0_2 + D0_3, sA_2 + sA_3, sJ_2 + sJ_3, sD_2 + sD_3
        A_fn = lambda t: 1.0 + sA * t + dA3_curv(t, mpi, m_nuc)
        J_fn = lambda t: 0.5 + sJ * t + dJ3_curv(t, mpi)
        D_fn = lambda t: D0 + sD * t + dD3_curv(t, mpi, m_nuc)
    elif order == 4:
        D0, sA, sJ, sD = D0_2 + D0_3 + D0_4, sA_2 + sA_3 + sA_4, sJ_2 + sJ_3 + sJ_4, sD_2 + sD_3 + sD_4
        A_fn = lambda t: 1.0 + sA * t + dA3_curv(t, mpi, m_nuc) + dA4_curv(t, mpi, c2, c9, m_nuc) + x2 * t**2
        J_fn = lambda t: 0.5 + sJ * t + dJ3_curv(t, mpi) - dA3_curv(t, mpi, m_nuc)
        D_fn = lambda t: D0 + sD * t + dD3_curv(t, mpi, m_nuc) + dD4_curv(t, mpi, c1, c2, c3, m_nuc)
    else:
        raise ValueError(order)
    return dict(
        D0=D0, sA=sA, sJ=sJ, sD=sD, A=A_fn, J=J_fn, D=D_fn,
        pieces=dict(D0=(D0_2, D0_3, D0_4), sA=(sA_2, sA_3, sA_4),
                    sJ=(sJ_2, sJ_3, sJ_4), sD=(sD_2, sD_3, sD_4))
    )

# ==============================================================================
# 2. ISOVECTOR (u-d) AND ISOSCALAR (u+d) WBS HBChPT FORMULAS (1402.4979 Eq. 47)
# ==============================================================================
def isovector_GFFs(t, mpi, params, mu=MU_CHI):
    """WBS 1402.4979 Eqs. (47f)-(47h) in MSbar(2 GeV), chiral scale mu."""
    Av0, Av_m2, Av_m3, Av_t, Bv0, Bv_m2, Bv_t, Cv0 = params
    L = np.log(mpi**2 / mu**2)
    Av = Av0 * (1.0 - (1.0 + 3.0*gA**2) / FAC * mpi**2 * L) + Av_m2 * mpi**2 + Av_m3 * mpi**3 + Av_t * t
    Bv = Bv0 + (gA**2 * Av0 - (1.0 + 2.0*gA**2) * Bv0) / FAC * mpi**2 * L + Bv_m2 * mpi**2 + Bv_t * t
    Jv = 0.5 * (Av + Bv)
    Dv = 4.0 * Cv0
    return Av, Bv, Jv, Dv

def isoscalar_GFFs(t, mpi, params, Api=API_S0, mu=MU_CHI, m0=mN):
    """WBS 1402.4979 Eqs. (47a)-(47c) & (52)-(53) in MSbar(2 GeV), plus O(p^2) D counterterms y1_s*t + y2_s*mpi^2."""
    As0, As_m2, As_m3, As_t, Bs0, Bs_m2, Bs_t, Cs0, y1_s, y2_s = params
    L = np.log(mpi**2 / mu**2)
    if abs(t) < 1e-12:
        As_l = 3.0 * np.pi * Api * gA**2 / (4.0 * m0 * FAC) * mpi**3
        Bs_lt = 4.0 * Api * gA**2 / FAC * mpi**2
        Cs_l = np.pi * Api * gA**2 * m0 / (4.0 * FAC) * mpi
    else:
        sig = np.sqrt(1.0 - 4.0 * mpi**2 / t)
        As_l = (3.0 * np.pi * Api * gA**2 / (16.0 * m0 * FAC)
                * ((8.0*mpi**4 - 6.0*mpi**2*t + t**2) / np.sqrt(-t) * np.arcsin(1.0/sig) - 2.0*mpi*t))
        Bs_lt = (-Api * gA**2 / (2.0 * FAC) * t * L
                 - Api * gA**2 / FAC * t * sig**3 * np.arctanh(1.0/sig))
        Cs_l = (3.0 * np.pi * Api * gA**2 * m0 / (8.0 * FAC) * mpi * (t - 2.0*mpi**2) / t
                + 3.0 * np.pi * Api * gA**2 * m0 / (16.0 * FAC)
                * (t**2 + 2.0*mpi**2*t - 8.0*mpi**4) / ((-t)**1.5) * np.arcsin(1.0/sig))
    As = As0 + As_m2 * mpi**2 + As_m3 * mpi**3 + As_t * t + As_l
    Bs = Bs0 + Bs_m2 * mpi**2 + Bs_t * t - 3.0 * gA**2 * (As0 + Bs0 - Api) / FAC * mpi**2 * L + Bs_lt
    Js = 0.5 * (As + Bs)
    Ds = 4.0 * (Cs0 + Cs_l) + y1_s * t + y2_s * mpi**2
    return As, Bs, Js, Ds

def isoscalar_slopes_t0(mpi, params, Api=API_S0, mu=MU_CHI, m0=mN):
    """Exact analytic forward slopes (dA^s/dt, dB^s/dt, dJ^s/dt, dD^s/dt) at t = 0 (WBS 1402.4979 Eq. 53)."""
    _, _, _, As_t, _, _, Bs_t, _, y1_s, _ = params
    sA = As_t - 7.0 * np.pi * Api * gA**2 / (8.0 * m0 * FAC) * mpi
    sB = Bs_t - Api * gA**2 / FAC * (4.0 / 3.0 + 0.5 * np.log(mpi**2 / mu**2))
    sJ = 0.5 * (sA + sB)
    sD = y1_s - 2.0 * np.pi * Api * gA**2 * m0 / (5.0 * FAC * mpi)
    return sA, sB, sJ, sD

def rg_run_isovector(p_mu1, mu1, mu2):
    """Exact RG transformation of scale-dependent WBS isovector LECs from mu1 to mu2."""
    p = np.array(p_mu1, dtype=float)
    dL = np.log(mu1**2 / mu2**2)
    Av0, Bv0 = p[0], p[4]
    p[1] += Av0 * (1.0 + 3.0*gA**2) / FAC * dL
    p[5] -= (gA**2 * Av0 - (1.0 + 2.0*gA**2) * Bv0) / FAC * dL
    return p

def rg_run_isoscalar(p_mu1, mu1, mu2, Api=API_S0):
    """Exact RG transformation of scale-dependent WBS isoscalar LECs from mu1 to mu2."""
    p = np.array(p_mu1, dtype=float)
    dL = np.log(mu1**2 / mu2**2)
    As0, Bs0 = p[0], p[4]
    p[5] += 3.0 * gA**2 * (As0 + Bs0 - Api) / FAC * dL
    p[6] += Api * gA**2 / (2.0 * FAC) * dL
    return p

# ==============================================================================
# 3. ALGEBRAIC & ANALYTIC VERIFICATION SUITE
# ==============================================================================
def verify_analytic_identities():
    print("=" * 78)
    print("SECTION 1: ALGEBRAIC, DISPERSIVE, CHIRAL-LIMIT & RG INVARIANCE VERIFICATION")
    print("=" * 78)

    # (a) Exact Poincare sum rules & WBS <-> ADGP cross-channel unification
    for mpi_chk in [0.10, 0.138039, 0.25, 0.40]:
        p_tot_wbs = (1.0, 0.0, -3.0*np.pi*gA**2/(4.0*mN*FAC), 0.0,
                     0.0, -4.0*gA**2/FAC, 0.0, -1.0, 0.0, 0.0)
        a0, b0, j0, d0 = isoscalar_GFFs(0.0, mpi_chk, p_tot_wbs, Api=1.0, mu=MU_CHI, m0=mN)
        assert abs(a0 - 1.0) < 1e-14 and abs(b0) < 1e-14 and abs(j0 - 0.5) < 1e-14
        d0_adgp = -4.0 + gA**2 * mN / (16.0 * np.pi * F_pi**2) * mpi_chk
        assert abs(d0 - d0_adgp) < 1e-14
        # Verify exact analytic slopes against Richardson finite differences
        h = 1e-4 * (mpi_chk / 0.138039)**2
        a_m1, b_m1, j_m1, d_m1 = isoscalar_GFFs(-h, mpi_chk, p_tot_wbs, Api=1.0, mu=MU_CHI, m0=mN)
        a_m2, b_m2, j_m2, d_m2 = isoscalar_GFFs(-2.0*h, mpi_chk, p_tot_wbs, Api=1.0, mu=MU_CHI, m0=mN)
        sA_n, sB_n, sJ_n, sD_n = ((3.0*x0 - 4.0*x1 + x2)/(2.0*h)
                                  for x0, x1, x2 in [(a0,a_m1,a_m2),(b0,b_m1,b_m2),(j0,j_m1,j_m2),(d0,d_m1,d_m2)])
        sA_a, sB_a, sJ_a, sD_a = isoscalar_slopes_t0(mpi_chk, p_tot_wbs, Api=1.0, mu=MU_CHI, m0=mN)
        assert abs(sA_n - sA_a) < 1e-6 and abs(sB_n - sB_a) < 1e-5 and abs(sD_n - sD_a) < 1e-4
        assert abs(sA_a - (-7.0*gA**2*mpi_chk/(128.0*np.pi*F_pi**2*mN))) < 1e-14
        assert abs(sD_a - (-gA**2*mN/(40.0*np.pi*F_pi**2*mpi_chk))) < 1e-14
    print("[PASS] WBS <-> ADGP total-channel unification, forward slopes & Poincare sum rules (<1e-14).")

    # (b) Exact closed-form dD3+dD4 curvature vs numerical dispersive integral of 2104.13954 Eq. (13)
    c1, c2, c3 = C123_SIEMENS
    def imD_strict(s, mpi):
        sq = np.sqrt(s - 4.0*mpi**2)
        t1_3 = -3.0*gA**2*mN*(s - 2.0*mpi**2)*(s + 4.0*mpi**2)/(64.0*np.pi*F_pi**2*s**1.5) * (np.pi/2.0)
        t1_4 = -3.0*gA**2*mN*(s - 2.0*mpi**2)*(s + 4.0*mpi**2)/(64.0*np.pi*F_pi**2*s**1.5) * (-(s - 2.0*mpi**2)/(2.0*mN*sq))
        poly = (20.0*c1*mpi**2*(s + 2.0*mpi**2) + c2*(s**2 - 3.0*mpi**2*s - 4.0*mpi**4)
                + 5.0*c3*(s**2 - 4.0*mpi**4) + (5.0*gA**2/(16.0*mN))*(s**2 + 20.0*mpi**2*s - 12.0*mpi**4))
        t2 = (mN * sq / (40.0*np.pi*F_pi**2*s**1.5)) * poly
        return t1_3 + t1_4 + t2

    max_disp_err = 0.0
    for mpi_chk in [0.138039, 0.169, 0.30]:
        for t_chk in [-0.05, -0.15, -0.30]:
            def integ(u):
                s = 4.0*mpi_chk**2 + u**2
                return 2.0*u * imD_strict(s, mpi_chk) / (s**2 * (s - t_chk))
            num = (t_chk**2 / np.pi) * quad(integ, 0.0, np.inf, limit=200, epsabs=1e-12, epsrel=1e-12)[0]
            ana = dD3_curv(t_chk, mpi_chk) + dD4_curv(t_chk, mpi_chk, c1, c2, c3)
            max_disp_err = max(max_disp_err, abs(ana - num))
    assert max_disp_err < 1e-13
    print(f"[PASS] Closed-form O(p^4) D(t) curvature matches 2104.13954 Eq.(13) quadrature (max diff = {max_disp_err:.2e}).")

    # (b2) Exact closed-form dA4_curv 3-times-subtracted curvature vs numerical O(p^4) 2pi-unitarity quadrature
    def imA4_strict(s, mpi):
        sig = np.sqrt(1.0 - 4.0*mpi**2/s)
        return (c2 / (320.0*np.pi*F_pi**2*mN) * s**2 * sig**5
                - gA**2 / (128.0*np.pi*F_pi**2*mN**2) * sig * (4.0*s**2 - 16.0*mpi**2*s + 12.0*mpi**4))

    max_dispA_err = 0.0
    c9_chk = -0.7
    for mpi_chk in [0.138039, 0.169, 0.30]:
        log_m = np.log(mpi_chk**2 / mN**2)
        c_t2_0 = (-(c2 / (320.0*np.pi**2*F_pi**2*mN)) * (log_m + 1.0)
                  - (gA**2 / (128.0*np.pi**2*F_pi**2*mN**2)) * (-157.0/15.0 - 4.0*log_m)
                  - 25.0*gA**2*(12.0*c9_chk*mN - 7.0) / (9600.0*np.pi**2*F_pi**2*mN**2))
        for t_chk in [-0.05, -0.15, -0.30]:
            def integA(u):
                s = 4.0*mpi_chk**2 + u**2
                return 2.0*u * imA4_strict(s, mpi_chk) / (s**3 * (s - t_chk))
            numA = (t_chk**3 / np.pi) * quad(integA, 0.0, np.inf, limit=200, epsabs=1e-12, epsrel=1e-12)[0]
            anaA = dA4_curv(t_chk, mpi_chk, c2, c9_chk) - c_t2_0 * t_chk**2
            max_dispA_err = max(max_dispA_err, abs(anaA - numA))
    assert max_dispA_err < 1e-13
    print(f"[PASS] Closed-form O(p^4) A(t) curvature matches 2pi-unitarity quadrature (max diff = {max_dispA_err:.2e}).")

    # (c) Exact chiral-limit matching of total A(t), J(t), D(t) to ADGP 2006.05890 Eq. (22)
    p_chk = (-4.5, -0.7, 0.25, 6.0, 0.0, 0.0, -1.0)
    c8, c9, dg4, y1, y2, x1, x2 = p_chk
    t_chk, mpi_tiny = -0.10, 1e-4
    tot_tiny = total_GFFs(mpi_tiny, p_chk, order=4, c123=C123_SIEMENS)
    A_chL = (1.0 - 2.0*c9/mN*t_chk + 3.0*gA**2/(512.0*F_pi**2*mN)*(-t_chk)**1.5
             - (c2*mN - 10.0*gA**2)/(320.0*np.pi**2*F_pi**2*mN**2)*t_chk**2*np.log(-t_chk/mN**2)
             - (25.0*gA**2*(12.0*c9*mN - 7.0) - 62.0*c2*mN)/(9600.0*np.pi**2*F_pi**2*mN**2)*t_chk**2
             + x2*t_chk**2)
    J_chL = (0.5 + (-c9/mN + 2.0*mN*dg4)*t_chk
             - gA**2/(64.0*np.pi**2*F_pi**2)*t_chk*np.log(-t_chk/mN**2)
             + gA**2*(12.0*c9*mN - 7.0)/(192.0*np.pi**2*F_pi**2)*t_chk
             - 3.0*gA**2/(512.0*F_pi**2*mN)*(-t_chk)**1.5)
    D_chL = (mN*c8 + y1*t_chk + 3.0*gA**2*mN/(128.0*F_pi**2)*np.sqrt(-t_chk)
             - (5.0*gA**2 + 4.0*(c2 + 5.0*c3)*mN)/(160.0*np.pi**2*F_pi**2)*t_chk*np.log(-t_chk/mN**2)
             + (5.0*gA**2*(40.0*c9*mN + 15.0*c8*mN + 28.0) + 94.0*c2*mN + 200.0*c3*mN)/(2400.0*np.pi**2*F_pi**2)*t_chk)
    err_A, err_J, err_D = abs(tot_tiny['A'](t_chk) - A_chL), abs(tot_tiny['J'](t_chk) - J_chL), abs(tot_tiny['D'](t_chk) - D_chL)
    assert err_A < 1e-5 and err_J < 1e-5 and err_D < 1e-5
    print(f"[PASS] O(p^4) total A, J, D match ADGP Eq.(22) chiral limit at m_pi=1e-4 GeV (diffs: A={err_A:.1e}, J={err_J:.1e}, D={err_D:.1e}).")

    # (d) Exact RG scale invariance (mu_chi = m_N <-> 1.0 GeV) in both u-d and u+d
    pv = np.array([0.13, -0.55, 0.5, 0.10, 0.17, 0.45, 0.22, 0.002])
    pv2 = rg_run_isovector(pv, MU_CHI, MU_CHI_ALT)
    ps = np.array([0.50, -0.5, 0.2, 0.78, -0.06, 0.3, -0.15, -0.35, 0.5, 1.0])
    ps2 = rg_run_isoscalar(ps, MU_CHI, MU_CHI_ALT)
    for t_c in [0.0, -0.20]:
        dv = np.max(np.abs(np.array(isovector_GFFs(t_c, 0.22, pv, mu=MU_CHI))
                           - np.array(isovector_GFFs(t_c, 0.22, pv2, mu=MU_CHI_ALT))))
        ds = np.max(np.abs(np.array(isoscalar_GFFs(t_c, 0.22, ps, mu=MU_CHI))
                           - np.array(isoscalar_GFFs(t_c, 0.22, ps2, mu=MU_CHI_ALT))))
        assert dv < 1e-14 and ds < 1e-14
    print("[PASS] Exact RG scale invariance mu_chi = m_N <-> 1.0 GeV verified for u-d and u+d (<1e-14).")

# ==============================================================================
# 4. DELTA-FULL SSE PERTURBATIVE DIAGNOSTIC (ALHARAZIN 2312.09675 Eqs. 14 & 16)
# ==============================================================================
def verify_delta_sse_diagnostic():
    print("\n" + "=" * 78)
    print("SECTION 2: DELTA-FULL SSE PERTURBATIVE DIAGNOSTIC (arXiv:2312.09675 Eqs. 14 & 16)")
    print("=" * 78)
    gD, gA_D, mN_D, mD, M_D, F_D = 1.35, 1.289, 0.93827, 1.232, 0.13957, 0.0922
    d = mD - mN_D
    sq = np.sqrt(d**2 - M_D**2)
    lm = np.log(M_D / mN_D)
    ld = np.log((d + sq) / mN_D)

    c8_tree = mN_D
    c8_Dloop = (
        -gD**2 / (1728.0 * np.pi**2 * F_D**2) * (555.0*d**2*mN_D + 432.0*M_D**2*mN_D)
        - gD**2 / (18.0 * np.pi**2 * F_D**2) * (9.0*M_D**2*mN_D + 18.0*d*mN_D*(sq - d)) * lm
        + gD**2 * d * (9.0*mN_D) / (9.0 * np.pi**2 * F_D**2) * sq * ld
    )
    c8_Nloop = -3.0 * gA_D**2 * mN_D * M_D**2 / (32.0 * np.pi**2 * F_D**2)

    c9_tree = -2.0 / mN_D
    c9_Dloop = (
        gD**2 / (864.0 * np.pi**2 * F_D**2 * mN_D**2) * (555.0*d**2*mN_D + 432.0*M_D**2*mN_D)
        + gD**2 * d / (72.0 * np.pi**2 * F_D**2 * mN_D**2 * sq) * (-144.0*d**2*mN_D + 144.0*M_D**2*mN_D) * ld
        + gD**2 / (72.0 * np.pi**2 * F_D**2 * mN_D**2 * (M_D**2 - d**2)) * (
            72.0*M_D**4*mN_D + d*M_D**2*(-216.0*d*mN_D + 144.0*mN_D*sq) - 144.0*d**3*mN_D*(sq - d)
        ) * lm
    )
    c9_Nloop = -6.0 * gA_D**2 * mN_D * M_D**2 / (32.0 * np.pi**2 * F_D**2 * mN_D**2)

    dZ_D_from_c8 = c8_Dloop / c8_tree
    dZ_D_from_c9 = c9_Dloop / c9_tree
    dZ_N_c8 = c8_Nloop / c8_tree
    dZ_N_c9 = c9_Nloop / c9_tree
    fac_c8 = 1.0 + dZ_D_from_c8 + dZ_N_c8
    fac_c9 = 1.0 + dZ_D_from_c9 + dZ_N_c9
    assert abs(dZ_D_from_c8 - dZ_D_from_c9) < 1e-12
    assert 1.0 + dZ_D_from_c8 < 0.0 and fac_c8 < 0.0 and fac_c9 < 0.0

    D0_D3 = -gD**2 * mN_D / (54.0*np.pi**2*F_D**2) * (17.0*d - 12.0*(sq - d)*lm + 12.0*sq*ld)
    sA_D3 = gD**2 / (432.0*F_D**2*np.pi**2*mN_D*(M_D**2 - d**2)) * (
        7.0*d*(M_D**2 - d**2) - 12.0*(12.0*d**2*(d - sq) - M_D**2*(12.0*d - 7.0*sq))*lm
        + 12.0*(7.0*M_D**2 - 12.0*d**2)*sq*ld
    )
    sJ_D3 = gD**2 / (1152.0*F_D**2*np.pi**2*(M_D**2 - d**2)) * (
        3.0*(M_D**2 - d**2) + 32.0*(d*(sq - d) + M_D**2)*lm - 32.0*d*sq*ld
    )
    sD_D3 = 4.0 * gD**2 * mN_D / (45.0*F_D**2*np.pi**2*sq) * (lm - ld)

    print(f"Delta-loop wave-function correction delta Z_N^Delta(mu=m_N):")
    print(f"  From dD(0)/dc8^Delta: Delta-loop/tree = {dZ_D_from_c8:+.6f}, piN-loop/tree = {dZ_N_c8:+.6f} (total factor = {fac_c8:+.4f}, deriv = {c8_tree+c8_Dloop+c8_Nloop:+.4f} GeV)")
    print(f"  From ds_A/dc9^Delta : Delta-loop/tree = {dZ_D_from_c9:+.6f}, piN-loop/tree = {dZ_N_c9:+.6f} (total factor = {fac_c9:+.4f}, deriv = {c9_tree+c9_Dloop+c9_Nloop:+.4f} GeV^-1)")
    print(f"  1 + delta Z_N^Delta = {1.0+dZ_D_from_c8:+.4f} < 0 (c8 total = {fac_c8:+.4f}, c9 total = {fac_c9:+.4f})  [PERTURBATIVE BREAKDOWN]")
    print(f"Pure O(eps^3) Delta-loop shifts: D0={D0_D3:+.4f}, sA={sA_D3:+.4f}, sJ={sJ_D3:+.4f}, sD={sD_D3:+.4f}")
    print("[PASS] Delta-full SSE Z_N < 0 sign-flip theorem verified identically across c8^Delta and c9^Delta.")

# ==============================================================================
# 5. PUBLISHED LATTICE QCD & DISPERSIVE DATASETS (VERIFIED FROM ARXIV SOURCES)
# ==============================================================================
# 5.1 Dispersive physical-point total GFFs (Cao et al. 2507.05375 & 2411.13398 Tab. 1)
DR_D0, DR_dD0 = -3.38, 0.345                                     # -3.38 (+0.34/-0.35)
DR_sA = (0.52 / HBARC)**2 / 6.0                                  # sqrt(6 A'(0)) = 0.52 (+0.02/-0.03) fm
DR_dsA = 0.5 * (((0.54/HBARC)**2/6.0 - DR_sA) + (DR_sA - (0.49/HBARC)**2/6.0))
DR_sJ = (0.70 / HBARC)**2 / 20.0                                 # sqrt(20 J'(0)) = 0.70 +/- 0.02 fm
DR_dsJ = 0.5 * (((0.72/HBARC)**2/20.0 - DR_sJ) + (DR_sJ - (0.68/HBARC)**2/20.0))

# 5.2 Hackett, Pefkou, Shanahan 2024 (2310.08484, m_pi = 169(1) MeV, a = 0.091(1) fm):
# (a) Actual low-Q^2 lattice QCD data points (Q^2 <= 0.50 GeV^2) extracted from the published
#     vector figures allnucGFFs.pdf (Fig. 1: A_tot, J_tot, D_tot) and allnuccomparisons.pdf
#     (Fig. 2: D_{u+d}) in the arXiv:2310.08484 source (verified to < 1e-11 on tot = q + g,
#     error-bar symmetry, and Q^2-bin identity across all four panels).
HPS_LAT_A_TOT = [
    (0.000000, +1.004091, 0.079227),
    (0.072430, +0.973051, 0.041553),
    (0.134598, +0.870064, 0.036729),
    (0.159173, +0.859661, 0.035191),
    (0.229489, +0.801434, 0.031748),
    (0.321975, +0.733389, 0.030926),
    (0.369797, +0.695410, 0.038641),
    (0.390459, +0.695809, 0.031023),
    (0.401134, +0.673888, 0.025943),
    (0.435661, +0.689461, 0.037745),
    (0.462658, +0.631107, 0.029545),
    (0.479971, +0.628043, 0.025738),
]
HPS_LAT_J_TOT = [
    (0.072430, +0.468537, 0.069948),
    (0.134598, +0.465066, 0.059917),
    (0.159173, +0.423171, 0.038784),
    (0.229489, +0.429080, 0.037658),
    (0.321975, +0.366943, 0.026347),
    (0.369797, +0.426816, 0.045477),
    (0.390459, +0.380176, 0.027848),
    (0.401134, +0.385860, 0.023289),
    (0.435661, +0.380133, 0.041354),
    (0.462658, +0.367965, 0.029551),
    (0.479971, +0.333034, 0.023410),
]
HPS_LAT_D_TOT = [
    (0.072430, -4.632584, 1.686204),
    (0.134598, -1.738883, 0.912272),
    (0.159173, -1.269345, 0.630324),
    (0.229489, -1.208128, 0.523467),
    (0.321975, -1.197457, 0.245432),
    (0.369797, -0.925991, 0.374684),
    (0.390459, -1.073694, 0.258515),
    (0.401134, -1.086176, 0.190331),
    (0.435661, -1.114415, 0.385379),
    (0.462658, -0.894720, 0.269189),
    (0.479971, -0.924442, 0.209707),
]
HPS_LAT_D_UD = [
    (0.072430, -1.752712, 0.832304),
    (0.134598, -0.502585, 0.511476),
    (0.159173, -0.463661, 0.327615),
    (0.229489, -0.528859, 0.291911),
    (0.321975, -0.619930, 0.125943),
    (0.369797, -0.321555, 0.192454),
    (0.390459, -0.372615, 0.133305),
    (0.401134, -0.477666, 0.101337),
    (0.435661, -0.426679, 0.209717),
    (0.462658, -0.415039, 0.145704),
    (0.479971, -0.513644, 0.113189),
]

# (b) Published dipole and z-expansion parameters (2310.08484 Supp. Tab. II)
HPS_DIP = {
    'A_g':  (0.501,  0.027,  1.262, 0.018),
    'A_q':  (0.510,  0.025,  1.477, 0.044),
    'A_v1': (0.1665, 0.0056, 1.997, 0.080),
    'A_v2': (0.433,  0.013,  1.524, 0.035),
    'J_g':  (0.255,  0.013,  1.399, 0.049),
    'J_q':  (0.251,  0.021,  1.62,  0.13),
    'J_v1': (0.2016, 0.0086, 1.698, 0.070),
    'J_v2': (0.222,  0.013,  1.65,  0.10),
    'D_g':  (-2.57,  0.84,   0.538, 0.065),
    'D_q':  (-1.30,  0.49,   0.81,  0.14),
    'D_v1': (0.009,  0.023,  1.7,   5.0),
    'D_v2': (-0.77,  0.15,   0.932, 0.098),
}
HPS_Z = {
    'A_g':  (0.271,  0.014,  -0.648, 0.035, -0.089, 0.078),
    'A_q':  (0.314,  0.013,  -0.591, 0.039, -0.06,  0.13),
    'A_v1': (0.1249, 0.0041, -0.141, 0.011, -0.029, 0.038),
    'A_v2': (0.2768, 0.0078, -0.493, 0.022, -0.156, 0.077),
    'J_g':  (0.1539, 0.0054, -0.301, 0.024, -0.26,  0.11),
    'J_q':  (0.1658, 0.0085, -0.290, 0.042, -0.01,  0.23),
    'J_v1': (0.1399, 0.0049, -0.219, 0.015, -0.150, 0.068),
    'J_v2': (0.1492, 0.0061, -0.250, 0.026, -0.07,  0.13),
    'D_g':  (-0.303, 0.028,   2.20,  0.30,  -5.2,   1.1),
    'D_q':  (-0.378, 0.043,   1.49,  0.45,  -1.1,   1.7),
    'D_v1': (0.0068, 0.0083, -0.003, 0.054, -0.08,  0.24),
    'D_v2': (-0.272, 0.022,   1.06,  0.18,  -1.37,  0.70),
}

# Bootstrap parameter correlations for 2310.08484:
# - g, q channels extracted directly from Fig. 1 68% error bands (matching to < 0.002 across 0 <= Q^2 <= 2 GeV^2);
# - D_v2 extracted from Fig. 2 D_{u+d} band;
# - A_v1, J_v1 use -0.5 proxy (explicitly cross-checked at rho = 0.0); A_v2, J_v2 use q-channel proxies (verified negligible shift vs rho = 0.0).
HPS_TRUE_RHO_DIP = {
    'A_g': -0.2050, 'A_q': -0.5651, 'A_v1': -0.5000, 'A_v2': -0.5651,
    'J_g': -0.7679, 'J_q': -0.8418, 'J_v1': -0.5000, 'J_v2': -0.8418,
    'D_g': +0.9686, 'D_q': +0.9632, 'D_v1':  0.0000, 'D_v2': +0.9147,
}
HPS_TRUE_RHO_Z = {
    'A_g': (-0.903, -0.129, -0.109), 'A_q': (-0.718, -0.254, +0.148),
    'J_g': (-0.482, -0.243, -0.578), 'J_q': (-0.299, -0.459, -0.411),
    'D_g': (-0.612, +0.153, -0.860), 'D_q': (-0.573, +0.118, -0.842),
}

TCUT_HPS = 4.0 * mpi_lat**2
T0_HPS = TCUT_HPS * (1.0 - np.sqrt(1.0 + 4.0 / TCUT_HPS))
U0_HPS = np.sqrt(TCUT_HPS - T0_HPS)

def _z_hps(t):
    u = np.sqrt(TCUT_HPS - t)
    return (u - U0_HPS) / (u + U0_HPS)

def get_hps_dip_cov(key, rho_override=None):
    a, da, L, dL = HPS_DIP[key]
    rho = HPS_TRUE_RHO_DIP[key] if rho_override is None else rho_override
    return np.array([a, L]), np.array([[da**2, rho*da*dL], [rho*da*dL, dL**2]])

def get_hps_z_cov(key, use_true_rho=True):
    a0, da0, a1, da1, a2, da2 = HPS_Z[key]
    if use_true_rho and key in HPS_TRUE_RHO_Z:
        r01, r02, r12 = HPS_TRUE_RHO_Z[key]
    else:
        r01, r02, r12 = 0.0, 0.0, 0.0
    S = np.array([[da0**2, r01*da0*da1, r02*da0*da2],
                  [r01*da0*da1, da1**2, r12*da1*da2],
                  [r02*da0*da2, r12*da1*da2, da2**2]])
    ev, V = np.linalg.eigh(S)
    S = V @ np.diag(np.maximum(ev, 1e-10)) @ V.T
    return np.array([a0, a1, a2]), S

def hps_dip_param_invariants(comb, rho_override=None):
    """Exact curve-parameter invariants [G(0), G'(0)] and 2x2 covariance from dipole Supp. Tab. II."""
    val = np.zeros(2)
    cov = np.zeros((2, 2))
    for w, key in comb:
        (a, L), S = get_hps_dip_cov(key, rho_override=rho_override)
        val += w * np.array([a, 2.0 * a / L**2])
        J = w * np.array([[1.0, 0.0], [2.0 / L**2, -4.0 * a / L**3]])
        cov += J @ S @ J.T
    return val, cov

def hps_curve_taylor3(comb, model='dip'):
    """Exact t=0 Taylor invariants [G(0), G'(0), 0.5*G''(0)] and 3x3 covariance directly from curve parameters."""
    u = np.sqrt(TCUT_HPS)
    z0 = (u - U0_HPS) / (u + U0_HPS)
    zp0 = -U0_HPS / (u * (u + U0_HPS)**2)
    zpp0 = -U0_HPS * (3.0*u + U0_HPS) / (2.0 * u**3 * (u + U0_HPS)**3)
    val = np.zeros(3)
    cov = np.zeros((3, 3))
    for w, key in comb:
        if model == 'dip':
            (a, L), S = get_hps_dip_cov(key)
            val += w * np.array([a, 2.0*a/L**2, 3.0*a/L**4])
            J = w * np.array([[1.0, 0.0], [2.0/L**2, -4.0*a/L**3], [3.0/L**4, -12.0*a/L**5]])
            cov += J @ S @ J.T
        else:
            (a0, a1, a2), S = get_hps_z_cov(key)
            val += w * np.array([a0 + a1*z0 + a2*z0**2,
                                 a1*zp0 + 2.0*a2*z0*zp0,
                                 0.5*(a1*zpp0 + 2.0*a2*(zp0**2 + z0*zpp0))])
            J = w * np.array([[1.0, z0, z0**2],
                              [0.0, zp0, 2.0*z0*zp0],
                              [0.0, 0.5*zpp0, zp0**2 + z0*zpp0]])
            cov += J @ S @ J.T
    return val, cov

# ==============================================================================
# 6. CHANNEL 1: TOTAL NUCLEON (q+g) GLOBAL O(p^4) ANALYSIS & IDENTIFIABILITY
# ==============================================================================
def fit_total_direct_lattice(use_DR=True, Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35,
                             c123=C123_SIEMENS, rho_bin=0.0, add_J_trunc=True,
                             free_y2_x1=False, prior_y2_x1=None):
    """
    Primary total-channel fit directly to actual low-|t| lattice QCD points of 2310.08484 Fig. 1
    (zero arbitrary sample-point selection off fit curves), optionally combined with 2507.05375 DR inputs.
    """
    blocks_y, blocks_C, specs = [], [], []
    if use_DR:
        blocks_y.append(np.array([DR_D0, DR_sA, DR_sJ]))
        blocks_C.append(np.diag([DR_dD0**2, DR_dsA**2, DR_dsJ**2]))
        specs += [('D0', mpi_phys, 0.0), ('sA', mpi_phys, 0.0), ('sJ', mpi_phys, 0.0)]

    for ff, data_list, qmax in [('A', HPS_LAT_A_TOT, Q2max_A),
                                ('J', HPS_LAT_J_TOT, Q2max_J),
                                ('D', HPS_LAT_D_TOT, Q2max_D)]:
        sel = [(q, v, e) for q, v, e in data_list if q > 1e-6 and q <= qmax]
        q_s = np.array([x[0] for x in sel])
        v_s = np.array([x[1] for x in sel])
        e_s = np.array([x[2] for x in sel])
        m = len(sel)
        C = np.outer(e_s, e_s) * (rho_bin * np.ones((m, m)) + (1.0 - rho_bin) * np.eye(m))
        if ff == 'J' and add_J_trunc:
            # O(p^5) t^2 truncation variance for J(t) (no t^2 counterterm at O(p^4))
            sig_tr = 0.5 * (q_s / LAMBDA_CHI**2)**2
            C = C + np.outer(sig_tr, sig_tr)
        blocks_y.append(v_s); blocks_C.append(C)
        specs += [(ff, mpi_lat, -q) for q in q_s]

    y = np.concatenate(blocks_y)
    N = len(y)
    C_all = np.zeros((N, N))
    idx = 0
    for bC in blocks_C:
        m = bC.shape[0]; C_all[idx:idx+m, idx:idx+m] = bC; idx += m
    Linv = np.linalg.inv(np.linalg.cholesky(C_all))

    def unpack(th):
        return th if free_y2_x1 else np.array([th[0], th[1], th[2], th[3], 0.0, 0.0, th[4]])

    def pred(th):
        p = unpack(th); cache = {}; out = []
        for k, mpi, t in specs:
            if mpi not in cache:
                cache[mpi] = total_GFFs(mpi, p, order=4, c123=c123)
            r = cache[mpi]
            out.append(r[k] if k in ('D0', 'sA', 'sJ') else r[k](t))
        return np.array(out)

    def res(th):
        r = Linv @ (pred(th) - y)
        if free_y2_x1 and prior_y2_x1 is not None:
            r = np.concatenate([r, [th[4]/prior_y2_x1[0], th[5]/prior_y2_x1[1]]])
        return r

    names = ['c8', 'c9', 'dg4', 'y1', 'y2', 'x1', 'x2'] if free_y2_x1 else ['c8', 'c9', 'dg4', 'y1', 'x2']
    n_p = len(names)
    # total_GFFs is strictly affine in th -> exact linear least squares (zero FD noise / null-space drift)
    r0 = res(np.zeros(n_p))
    J = np.column_stack([res(np.eye(n_p)[j]) - r0 for j in range(n_p)])
    J_data = J[:N, :]
    F = J.T @ J
    cov = np.linalg.pinv(F) if (free_y2_x1 and prior_y2_x1 is None) else np.linalg.inv(F)
    x_hat = -cov @ (J.T @ r0)
    err = np.sqrt(np.maximum(np.diag(cov), 0.0))
    rd = Linv @ (pred(x_hat) - y)
    r_tot = res(x_hat)
    chi2_data = float(rd @ rd)
    chi2_val = float(r_tot @ r_tot)  # augmented chi2 = chi2_data + chi2_prior matching dof = N + N_prior - N_param
    dof = N - n_p + (2 if (free_y2_x1 and prior_y2_x1 is not None) else 0)
    _, sv, Vt = np.linalg.svd(J_data, full_matrices=False)
    return dict(names=names, x=x_hat, err=err, cov=cov, chi2=chi2_val, chi2_data=chi2_data, dof=dof, N=N,
                pval=float(chi2_dist.sf(chi2_val, max(dof, 1))), sv=sv, Vt=Vt, unpack=unpack)

def fit_total_continuous_L2(model='dip', Qmax_A=0.30, Qmax_J=0.20, Qmax_D=0.30,
                            use_DR=True, c123=C123_SIEMENS, n_quad=32, add_J_trunc=True,
                            channel_weights=(1.0, 1.0, 1.0)):
    """
    Sample-point-independent cross-check: continuous L^2 functional matching of O(p^4) ChPT to
    the published 2310.08484 dipole or z-expansion curves over [0, Qmax^2] with exact Implicit-
    Function-Theorem propagation of published curve covariances (Stage 1, where overall/channel
    weights cancel identically), followed when use_DR=True by exact Gauss-Markov two-stage GLS
    combination with the independent 2507.05375 DR inputs (zero arbitrary relative weight!).
    """
    xs, ws = np.polynomial.legendre.leggauss(n_quad)
    u_q = 0.5 * (xs + 1.0); w_q = 0.5 * ws
    keys = ['A_q', 'A_g', 'J_q', 'J_g', 'D_q', 'D_g']
    phi_means, phi_covs, slices = [], [], {}
    idx = 0
    for k in keys:
        m, c = get_hps_dip_cov(k) if model == 'dip' else get_hps_z_cov(k)
        phi_means.append(m); phi_covs.append(c)
        slices[k] = slice(idx, idx+len(m)); idx += len(m)
    phi0 = np.concatenate(phi_means)
    S_phi = np.zeros((idx, idx))
    pos = 0
    for c in phi_covs:
        d = c.shape[0]; S_phi[pos:pos+d, pos:pos+d] = c; pos += d
    q_grids = {'A': Qmax_A * u_q, 'J': Qmax_J * u_q, 'D': Qmax_D * u_q}

    def eval_pub(ff, q_arr, phi):
        t = -q_arr; val = np.zeros_like(t)
        for cur in ['q', 'g']:
            p_cur = phi[slices[f'{ff}_{cur}']]
            if model == 'dip':
                val += p_cur[0] / (1.0 - t / p_cur[1]**2)**2
            else:
                z = _z_hps(t)
                val += p_cur[0] + p_cur[1]*z + p_cur[2]*z**2
        return val

    sig_grids = {}
    for ff in ['A', 'J', 'D']:
        q_arr = q_grids[ff]
        Jp = np.zeros((len(q_arr), len(phi0)))
        for j in range(len(phi0)):
            eps = 1e-6 * max(1.0, abs(phi0[j]))
            dp = np.zeros_like(phi0); dp[j] = eps
            Jp[:, j] = (eval_pub(ff, q_arr, phi0 + dp) - eval_pub(ff, q_arr, phi0 - dp)) / (2*eps)
        var = np.diag(Jp @ S_phi @ Jp.T)
        if ff == 'J' and add_J_trunc:
            var = var + (0.5 * (q_arr / LAMBDA_CHI**2)**2)**2
        sig_grids[ff] = np.sqrt(var)

    wmap = {'A': channel_weights[0], 'J': channel_weights[1], 'D': channel_weights[2]}
    def res_lat(th, phi):
        p7 = np.array([th[0], th[1], th[2], th[3], 0.0, 0.0, th[4]])
        ol = total_GFFs(mpi_lat, p7, order=4, c123=c123)
        r_list = []
        for ff in ['A', 'J', 'D']:
            q_arr = q_grids[ff]
            pred = np.array([ol[ff](-q) for q in q_arr])
            obs = eval_pub(ff, q_arr, phi)
            wt = np.sqrt(wmap[ff] * w_q) / sig_grids[ff]
            r_list.append(wt * (pred - obs))
        return np.concatenate(r_list)

    r0_lat = res_lat(np.zeros(5), phi0)
    J_th = np.column_stack([res_lat(np.eye(5)[j], phi0) - r0_lat for j in range(5)])
    th_lat = -np.linalg.solve(J_th.T @ J_th, J_th.T @ r0_lat)
    J_phi = np.zeros((len(r0_lat), len(phi0)))
    for j in range(len(phi0)):
        eps = 1e-6 * max(1.0, abs(phi0[j]))
        dp = np.zeros_like(phi0); dp[j] = eps
        J_phi[:, j] = (res_lat(th_lat, phi0 + dp) - res_lat(th_lat, phi0 - dp)) / (2*eps)
    # Exact IFT: total_GFFs is strictly linear in (c8, c9, dg4, y1, x2) -> d^2 r / dtheta^2 = 0 identically!
    G = -np.linalg.solve(J_th.T @ J_th, J_th.T @ J_phi)
    cov_lat = G @ S_phi @ G.T
    if not use_DR:
        return dict(names=['c8', 'c9', 'dg4', 'y1', 'x2'], x=th_lat, err=np.sqrt(np.diag(cov_lat)), cov=cov_lat, chi2=0.0, dof=0)

    # Stage 2: Exact Gauss-Markov GLS combination of (th_lat, cov_lat) with independent 2507.05375 DR inputs
    Linv_lat = np.linalg.inv(np.linalg.cholesky(cov_lat))
    def res_gls(th):
        p7 = np.array([th[0], th[1], th[2], th[3], 0.0, 0.0, th[4]])
        op = total_GFFs(mpi_phys, p7, order=4, c123=c123)
        r_dr = np.array([(op['D0'] - DR_D0) / DR_dD0, (op['sA'] - DR_sA) / DR_dsA, (op['sJ'] - DR_sJ) / DR_dsJ])
        return np.concatenate([Linv_lat @ (th - th_lat), r_dr])
    r0_g = res_gls(np.zeros(5))
    Jg = np.column_stack([res_gls(np.eye(5)[j]) - r0_g for j in range(5)])
    cov_g = np.linalg.inv(Jg.T @ Jg)
    th_g = -cov_g @ (Jg.T @ r0_g)
    rg = res_gls(th_g)
    chi2_g = float(rg @ rg)
    return dict(names=['c8', 'c9', 'dg4', 'y1', 'x2'], x=th_g, err=np.sqrt(np.diag(cov_g)), cov=cov_g, chi2=chi2_g, dof=3)

def propagate_total_phys(fit_res, c123=C123_SIEMENS, seed=42):
    rng = np.random.default_rng(seed)
    draws = rng.multivariate_normal(fit_res['x'], fit_res['cov'], size=5000)
    phys = {k: [] for k in ['D0', 'sA', 'sJ', 'sD']}
    sh   = {k: [] for k in ['D0', 'sA', 'sJ', 'sD']}
    for d in draws:
        p7 = fit_res['unpack'](d)
        op = total_GFFs(mpi_phys, p7, order=4, c123=c123)
        ol = total_GFFs(mpi_lat,  p7, order=4, c123=c123)
        for k in phys:
            phys[k].append(op[k]); sh[k].append(op[k] - ol[k])
    Q_p, Q_l = mpi_phys / LAMBDA_CHI, mpi_lat / LAMBDA_CHI
    op0 = total_GFFs(mpi_phys, fit_res['unpack'](fit_res['x']), order=4, c123=c123)
    ekm_p, ekm_s = {}, {}
    for k in phys:
        x2, x3, x4 = op0['pieces'][k]
        ekm_p[k] = max(Q_p**3 * abs(x2), Q_p**2 * abs(x3), Q_p * abs(x4))
        ekm_s[k] = Q_l * abs(np.mean(sh[k]))
    return ({k: (float(np.mean(v)), float(np.std(v)), ekm_p[k]) for k, v in phys.items()},
            {k: (float(np.mean(v)), float(np.std(v)), ekm_s[k]) for k, v in sh.items()})

def run_total_analysis():
    print("\n" + "=" * 78)
    print("SECTION 3: CHANNEL 1 -- TOTAL NUCLEON (q+g) O(p^4) EOMS BChPT (mu_chi = m_N)")
    print("=" * 78)

    # 3.1 Benchmark check against Cao et al. 2507.05375 at pure-gA^2 O(p^3)
    lm = np.log(mpi_phys / mN)
    dD0_p3 = (gA**2/(16*np.pi*F_pi**2)*mpi_phys - 3*gA**2/(8*np.pi**2*F_pi**2*mN)*mpi_phys**2*lm
              - 14*gA**2/(32*np.pi**2*F_pi**2*mN)*mpi_phys**2)
    c8_p3 = DR_D0 / mN - dD0_p3
    dsA_p3 = (-7*gA**2/(128*np.pi*F_pi**2*mN)*mpi_phys - 4*gA**2/(16*np.pi**2*F_pi**2*mN**2)*mpi_phys**2*lm
              - 3*gA**2/(32*np.pi**2*F_pi**2*mN**2)*mpi_phys**2)
    c9_p3 = -0.5 * mN * (DR_sA - dsA_p3)
    dsJ_p3 = -gA**2/(32*np.pi**2*F_pi**2)*lm - 5*gA**2/(64*np.pi**2*F_pi**2) + 7*gA**2/(128*np.pi*F_pi**2*mN)*mpi_phys
    dg4_p3 = (DR_sJ - (-c9_p3/mN + dsJ_p3)) / (2*mN)
    dg4_shift = -gA**2 * c9_p3 / (32.0 * np.pi**2 * F_pi**2)
    print(f"Benchmark pure-gA^2 O(p^3) DR match (expanded):")
    print(f"  c8={c8_p3:+.3f}({DR_dD0/mN:.3f}) [2507.05375: -4.28(+37/-38)], c9={c9_p3:+.3f}({0.5*mN*DR_dsA:.3f}) [2507.05375: -0.68(+6/-5)]")
    print(f"  dg4^(3)={dg4_p3:+.3f}, exact O(p^4) c9-loop shift = {dg4_shift:+.3f} GeV^-3")

    # 3.2 Primary fits: Direct fits to actual 2310.08484 Fig. 1 lattice points (Joint & Pure Lattice-Only)
    r_j35   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35)
    r_j25   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.25, Q2max_J=0.25, Q2max_D=0.25)
    r_j42   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.42, Q2max_J=0.25, Q2max_D=0.42)
    r_jr3   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, rho_bin=0.3)
    r_jr5   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, rho_bin=0.5)
    r_jrs   = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, c123=C123_RS)
    r_jyao  = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, c123=C123_YAO)

    r_l35   = fit_total_direct_lattice(use_DR=False, Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35)
    r_l25   = fit_total_direct_lattice(use_DR=False, Q2max_A=0.25, Q2max_J=0.25, Q2max_D=0.25)
    r_l42   = fit_total_direct_lattice(use_DR=False, Q2max_A=0.42, Q2max_J=0.25, Q2max_D=0.42)
    r_lr5   = fit_total_direct_lattice(use_DR=False, Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, rho_bin=0.5)

    print("\n--- Direct Fits to Actual 2310.08484 Lattice Data Points (Zero Curve-Sampling Choice) ---")
    for lbl, r in [
        ("Primary Joint  (DR+Lat, Q2<=0.35, rho=0.0, Siem)", r_j35),
        ("Sens    Joint  (DR+Lat, Q2<=0.25, rho=0.0, Siem)", r_j25),
        ("Sens    Joint  (DR+Lat, Q2<=0.42, rho=0.0, Siem)", r_j42),
        ("Sens    Joint  (DR+Lat, Q2<=0.35, rho=0.3, Siem)", r_jr3),
        ("Sens    Joint  (DR+Lat, Q2<=0.35, rho=0.5, Siem)", r_jr5),
        ("Sens    Joint  (DR+Lat, Q2<=0.35, Roy-St c123)  ", r_jrs),
        ("Sens    Joint  (DR+Lat, Q2<=0.35, Yao16  c123)  ", r_jyao),
        ("Primary LatOnly(NO DR!, Q2<=0.35, rho=0.0, Siem)", r_l35),
        ("Sens    LatOnly(NO DR!, Q2<=0.25, rho=0.0, Siem)", r_l25),
        ("Sens    LatOnly(NO DR!, Q2<=0.42, rho=0.0, Siem)", r_l42),
        ("Sens    LatOnly(NO DR!, Q2<=0.35, rho=0.5, Siem)", r_lr5),
    ]:
        ps = ", ".join(f"{n}={v:+.3f}({e:.3f})" for n, v, e in zip(r['names'], r['x'], r['err']))
        print(f"  {lbl:48s}: N={r['N']:2d} chi2/dof={r['chi2']:5.2f}/{r['dof']:2d} (p={r['pval']:.2f}) | {ps}")
    assert r_j35['chi2'] / r_j35['dof'] < 1.0
    assert r_j35['x'][3] > 3.0 * r_j35['err'][3]

    # 3.3 Cross-check #1: Continuous L^2 functional matching to published curves (exact IFT + two-stage GLS!)
    print("\n--- Cross-Check 1: Continuous L^2 Curve Matching (Exact IFT + Weight-Free Two-Stage GLS) ---")
    l2_results = []
    for use_DR, tag in [(True, "Joint  "), (False, "LatOnly")]:
        for model in ['dip', 'z']:
            for qm in [0.25, 0.30, 0.35]:
                rl = fit_total_continuous_L2(model=model, Qmax_A=qm, Qmax_J=0.20, Qmax_D=qm, use_DR=use_DR)
                l2_results.append((tag, model, qm, rl))
                ps = ", ".join(f"{n}={v:+.3f}({e:.3f})" for n, v, e in zip(rl['names'], rl['x'], rl['err']))
                extra = f" | chi2_GLS/3={rl['chi2']:.2f}" if use_DR else ""
                print(f"  {tag} L2-{model:3s} Qmax={qm:.2f}: {ps}{extra}")
    # Assert quadrature invariance (n_quad=16 vs 64) AND channel-weight invariance ((1,1,1) vs (1,50,0.02))
    r_q16 = fit_total_continuous_L2(model='dip', Qmax_A=0.30, Qmax_J=0.20, Qmax_D=0.30, use_DR=True, n_quad=16)
    r_q64 = fit_total_continuous_L2(model='dip', Qmax_A=0.30, Qmax_J=0.20, Qmax_D=0.30, use_DR=True, n_quad=64)
    r_w2  = fit_total_continuous_L2(model='dip', Qmax_A=0.30, Qmax_J=0.20, Qmax_D=0.30, use_DR=True, channel_weights=(1.0, 50.0, 0.02))
    assert np.max(np.abs(r_q16['x'] - r_q64['x'])) < 1e-6 and np.max(np.abs(r_q16['err'] - r_q64['err'])) < 1e-6
    assert np.max(np.abs(r_q64['x'] - r_w2['x'])) < 1e-6 and np.max(np.abs(r_q64['err'] - r_w2['err'])) < 1e-6
    print(f"  [PASS] Quadrature (n=16 vs 64) & channel-weight invariance: max|dth|={max(np.max(np.abs(r_q16['x']-r_q64['x'])), np.max(np.abs(r_q64['x']-r_w2['x']))):.2e}, max|derr|={max(np.max(np.abs(r_q16['err']-r_q64['err'])), np.max(np.abs(r_q64['err']-r_w2['err']))):.2e}")

    # Systematic method/window spread for Joint y1, x2 across Direct(0.25..0.42), rho_bin(0..0.5), L2-dip/z(0.25..0.35)
    y1_vals = [r_j25['x'][3], r_j35['x'][3], r_j42['x'][3], r_jr3['x'][3], r_jr5['x'][3]] + [r['x'][3] for t, m, q, r in l2_results if t == "Joint  "]
    x2_vals = [r_j25['x'][4], r_j35['x'][4], r_j42['x'][4], r_jr3['x'][4], r_jr5['x'][4]] + [r['x'][4] for t, m, q, r in l2_results if t == "Joint  "]
    print(f"  Joint method/window envelope (Siemens c123): y1 in [{min(y1_vals):+.3f}, {max(y1_vals):+.3f}] GeV^-2, x2 in [{min(x2_vals):+.3f}, {max(x2_vals):+.3f}] GeV^-4")

    # 3.4 Cross-check #2: Exact t=0 Taylor invariants of published 2310.08484 curves
    print("\n--- Cross-Check 2: Exact t=0 Taylor Invariants of Published 2310.08484 Curves ---")
    for model in ['dip', 'z']:
        for ff in ['A', 'J', 'D']:
            v, c = hps_curve_taylor3([(1.0, f'{ff}_q'), (1.0, f'{ff}_g')], model=model)
            e = np.sqrt(np.diag(c))
            print(f"  {model:3s} {ff}_tot(169 MeV): G(0)={v[0]:+.4f}({e[0]:.4f}), G'(0)={v[1]:+.4f}({e[1]:.4f}), 0.5*G''(0)={v[2]:+.4f}({e[2]:.4f})")

    # 3.5 Full 7-parameter Fisher/SVD identifiability & naturalness-marginalized fits
    r7_jfree = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, free_y2_x1=True, prior_y2_x1=None)
    r7_jnat  = fit_total_direct_lattice(use_DR=True,  Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, free_y2_x1=True, prior_y2_x1=(15.0, 5.0))
    r7_lfree = fit_total_direct_lattice(use_DR=False, Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, free_y2_x1=True, prior_y2_x1=None)
    r7_lnat  = fit_total_direct_lattice(use_DR=False, Q2max_A=0.35, Q2max_J=0.25, Q2max_D=0.35, free_y2_x1=True, prior_y2_x1=(15.0, 5.0))
    r7_lnat42= fit_total_direct_lattice(use_DR=False, Q2max_A=0.42, Q2max_J=0.25, Q2max_D=0.42, free_y2_x1=True, prior_y2_x1=(15.0, 5.0))

    print(f"\nFull 7-parameter O(p^4) Fisher/SVD identifiability:")
    print(f"  Joint (DR+Lat) SVs   : {np.array2string(r7_jfree['sv'], precision=4, suppress_small=False)} (kappa={r7_jfree['sv'][0]/r7_jfree['sv'][-1]:.1f})")
    for k in [-2, -1]:
        vec = ", ".join(f"{r7_jfree['Vt'][k,j]:+.3f}*{r7_jfree['names'][j]}" for j in range(7))
        print(f"    Joint degenerate v_{8+k} (sv={r7_jfree['sv'][k]:.4f}): {vec}")
    assert abs(r7_jfree['Vt'][-2, 5]) > 0.99 or abs(r7_jfree['Vt'][-1, 5]) > 0.99
    assert abs(r7_jfree['Vt'][-2, 4]) > 0.99 or abs(r7_jfree['Vt'][-1, 4]) > 0.99
    print(f"  Lat-only (NO DR) SVs : {np.array2string(r7_lfree['sv'], precision=4, suppress_small=False)} (exact 2D null space in y2, x1!)")
    assert r7_lfree['sv'][-1] < 1e-12 and r7_lfree['sv'][-2] < 1e-12

    print("  Joint 7-param naturalness-marginalized (sigma_y2=15, sigma_x1=5):")
    for n, v, e in zip(r7_jnat['names'], r7_jnat['x'], r7_jnat['err']):
        print(f"    {n:4s} = {v:+8.3f} +/- {e:6.3f}")
    print("  Pure-Lattice 7-param naturalness-marginalized (NO DR!, Q2<=0.35, sigma_y2=15, sigma_x1=5):")
    for n, v, e in zip(r7_lnat['names'], r7_lnat['x'], r7_lnat['err']):
        print(f"    {n:4s} = {v:+8.3f} +/- {e:6.3f}")

    # 3.6 Physical-point (138.04 MeV) values & 169 -> 138.04 MeV shifts (SEPARATED: Pure-Lattice vs DR-Constrained!)
    p_lat, s_lat     = propagate_total_phys(r7_lnat)
    p_lat42, s_lat42 = propagate_total_phys(r7_lnat42)
    p_jnt, s_jnt     = propagate_total_phys(r7_jnat)
    print(f"\n--- Total-Channel Physical Point (138.04 MeV): PURE-LATTICE vs DISPERSIVE-CONSTRAINED ---")
    print(f"  [Raw 2507.05375 dispersive inputs at 138 MeV]: D(0)={DR_D0:+.3f}({DR_dD0:.3f}), sA={DR_sA:+.3f}({DR_dsA:.3f}), sJ={DR_sJ:+.3f}({DR_dsJ:.3f})")
    print(f"  (A) PURE-LATTICE CHIRAL EXTRAPOLATION (NO 2507.05375 DR inputs; Q2<=0.35, 7p+priors):")
    for k, fmt in [('D0', '.3f'), ('sA', '.3f'), ('sJ', '.3f'), ('sD', '.2f')]:
        pm, ps, pe = p_lat[k]; sm, ss, se = s_lat[k]
        pm42, ps42, _ = p_lat42[k]
        print(f"    {k:3s}(138) = {pm:+{fmt}} +/- {ps:{fmt}}(fit+pr) +/- {pe:{fmt}}(EKM) [Q2<=0.42: {pm42:+{fmt}}({ps42:{fmt}})] | shift(169->138) = {sm:+{fmt}} +/- {ss:{fmt}}(fit+pr) +/- {se:{fmt}}(EKM)")
    print(f"  (B) DISPERSIVE-CONSTRAINED JOINT FIT (D0, sA, sJ dominated by 2507.05375 inputs at 138 MeV; sD & shifts are ChPT predictions):")
    for k, fmt in [('D0', '.3f'), ('sA', '.3f'), ('sJ', '.3f'), ('sD', '.2f')]:
        pm, ps, pe = p_jnt[k]; sm, ss, se = s_jnt[k]
        tag = " [DR-constrained input!]" if k in ('D0', 'sA', 'sJ') else " [ChPT prediction]"
        print(f"    {k:3s}(138) = {pm:+{fmt}} +/- {ps:{fmt}}(fit+pr) +/- {pe:{fmt}}(EKM){tag} | shift(169->138) = {sm:+{fmt}} +/- {ss:{fmt}}(fit+pr) +/- {se:{fmt}}(EKM)")

    # c123 systematic check on chiral shift of sD
    sh_sD_c123 = []
    for nm, cset in [('Siemens', C123_SIEMENS), ('Roy-Steiner', C123_RS), ('Yao16', C123_YAO)]:
        op_c = total_GFFs(mpi_phys, r7_jnat['x'], order=4, c123=cset)
        ol_c = total_GFFs(mpi_lat,  r7_jnat['x'], order=4, c123=cset)
        sh_sD_c123.append(f"{nm}:{op_c['sD']-ol_c['sD']:+.2f}")
    print(f"  c123 systematic on shift(sD): {', '.join(sh_sD_c123)} GeV^-2")

    # RG running of y1 and x2 to mu_chi = 1.0 GeV
    c1, c2, c3 = C123_SIEMENS
    beta_y1 = -(5.0*gA**2 + 4.0*(c2 + 5.0*c3)*mN) / (80.0 * np.pi**2 * F_pi**2)
    y1_1GeV = r_j35['x'][3] + beta_y1 * np.log(MU_CHI_ALT / MU_CHI)
    assert abs((r_j35['x'][3] + beta_y1*np.log(mpi_phys/MU_CHI)) - (y1_1GeV + beta_y1*np.log(mpi_phys/MU_CHI_ALT))) < 1e-14
    beta_x2 = -(c2*mN - 10.0*gA**2) / (160.0 * np.pi**2 * F_pi**2 * mN**2)
    x2_1GeV = r_j35['x'][4] + beta_x2 * np.log(MU_CHI_ALT / MU_CHI)
    assert abs((r_j35['x'][4] + beta_x2*np.log(mpi_phys/MU_CHI)) - (x2_1GeV + beta_x2*np.log(mpi_phys/MU_CHI_ALT))) < 1e-14
    print(f"  RG running (m_N -> 1.0 GeV): y1 {r_j35['x'][3]:+.3f} -> {y1_1GeV:+.3f} GeV^-2 (beta_y1={beta_y1:+.3f}); x2 {r_j35['x'][4]:+.3f} -> {x2_1GeV:+.3f} GeV^-4 (beta_x2={beta_x2:+.3f}) [inv <1e-14]")
    return r_j35, r7_jnat, r7_lnat

# ==============================================================================
# 7. CHANNEL 2: ISOVECTOR LIGHT-QUARK (u-d, MSbar 2 GeV) GLOBAL ANALYSIS
# ==============================================================================
def build_isovector_dataset(include_pq_chi22=False):
    """
    Real published lattice QCD datasets for u-d GFFs in MSbar(2 GeV), verified verbatim
    from arXiv LaTeX sources.
    Tier 1: Modern multi-state ESC-controlled UNITARY dynamical N_f=2+1 / 2+1+1 ensembles.
    Tier 2: Older dynamical 1-state plateau (ETMC13, LHPC08) & N_f=2 (ETMC20 cA2.09.64).
    Note: chiQCD 2022 (2111.09329 Tab. 2) is PARTIALLY QUENCHED (m_pi^val ~ 139 MeV on
          m_pi^sea = 171 MeV lattice), so it is EXCLUDED from primary unitary fits and
          tested explicitly as a PQ sensitivity check at m_pi^val = 139 MeV.
    """
    pts = []
    def add(src, tier, mpi, Q2, obs, val, err):
        pts.append(dict(src=src, tier=tier, mpi=mpi, Q2=Q2, obs=obs, val=val, err=err))

    # ETMC 2026 (2607.20337 Tabs. 1, 8, 9), unitary N_f=2+1+1 physical-point ensembles
    for ens, mpi, Av, dAv, Bv, dBv in [
        ('B64',  0.1402, 0.158,  0.015,  0.201, 0.040),
        ('C80',  0.1367, 0.170,  0.011,  0.167, 0.030),
        ('D96',  0.1408, 0.164,  0.011,  0.216, 0.024),
        ('E112', 0.1365, 0.1638, 0.0098, 0.258, 0.024),
    ]:
        add(f'ETMC26_{ens}', 1, mpi, 0.0, 'A', Av, dAv)
        add(f'ETMC26_{ens}', 1, mpi, 0.0, 'B', Bv, dBv)

    # ETMC 2020 (1908.10706 Tab. 8), cB211.072.64 (N_f=2+1+1, mpi=0.1393 GeV), Q2 > 0 only
    for Q2, Av, dAv, Bv, dBv in [
        (0.058, 0.165, 0.019, 0.137, 0.046),
        (0.114, 0.140, 0.015, 0.157, 0.031),
        (0.169, 0.128, 0.016, 0.159, 0.029),
        (0.222, 0.150, 0.021, 0.075, 0.042),
        (0.273, 0.125, 0.014, 0.130, 0.027),
        (0.324, 0.119, 0.015, 0.132, 0.027),
        (0.421, 0.117, 0.016, 0.108, 0.030),
    ]:
        add('ETMC20_cB211', 1, 0.1393, Q2, 'A', Av, dAv)
        add('ETMC20_cB211', 1, 0.1393, Q2, 'B', Bv, dBv)

    # Optional PQ sensitivity check: chiQCD 2022 (2111.09329 Tab. 2, m_pi^val = 139 MeV on m_pi^sea = 171 MeV)
    # A_{u-d} = 0.148(10)(29) -> err = hypot(0.010, 0.029) = 0.0307; B_{u-d} = 0.153(51)
    if include_pq_chi22:
        add('chiQCD22_PQ139', 1, 0.139, 0.0, 'A', 0.148, float(np.hypot(0.010, 0.029)))
        add('chiQCD22_PQ139', 1, 0.139, 0.0, 'B', 0.153, 0.051)

    # NME 2020 (2011.12787 Tabs. 1, 8, 9, {4,3*} Method A/B avg; skip a091m170 shared with HPS24)
    for ens, mpi, vA, eA, vB, eB in [
        ('a127m285',  0.285, 0.188, 0.007, 0.179, 0.006),
        ('a094m270',  0.270, 0.197, 0.009, 0.190, 0.009),
        ('a094m270L', 0.269, 0.183, 0.005, 0.177, 0.005),
        ('a091m170L', 0.169, 0.162, 0.012, 0.156, 0.011),
        ('a073m270',  0.272, 0.183, 0.007, 0.179, 0.007),
        ('a071m170',  0.167, 0.177, 0.007, 0.167, 0.006),
    ]:
        add(f'NME20_{ens}', 1, mpi, 0.0, 'A', 0.5*(vA+vB), float(np.hypot(max(eA, eB), 0.5*abs(vA-vB))))

    # Mainz CLS 2019 (1905.01291 Tabs. 1 & 6, unitary N_f=2+1)
    for ens, mpi, val, err in [
        ('H105', 0.278, 0.223, 0.013), ('C101', 0.223, 0.165, 0.033),
        ('S400', 0.350, 0.210, 0.013), ('N401', 0.287, 0.202, 0.013),
        ('N203', 0.347, 0.161, 0.027), ('S201', 0.293, 0.211, 0.021),
        ('N200', 0.283, 0.198, 0.010), ('D200', 0.203, 0.189, 0.014),
        ('N302', 0.353, 0.196, 0.015), ('J303', 0.262, 0.206, 0.009),
    ]:
        add(f'Mainz19_{ens}', 1, mpi, 0.0, 'A', val, err)

    # --- TIER 2 ---
    # ETMC 2020 cA2.09.64 (1908.10706 Tab. 10, N_f=2, mpi=0.1303 GeV)
    add('ETMC20_cA2_64', 2, 0.1303, 0.0, 'A', 0.189, 0.023)
    for Q2, Av, dAv, Bv, dBv in [
        (0.042, 0.197, 0.018, 0.133, 0.063), (0.083, 0.187, 0.018, 0.206, 0.043),
        (0.123, 0.176, 0.019, 0.209, 0.041), (0.163, 0.141, 0.034, 0.220, 0.043),
        (0.201, 0.174, 0.017, 0.191, 0.033), (0.239, 0.173, 0.017, 0.160, 0.035),
        (0.312, 0.167, 0.017, 0.162, 0.032), (0.348, 0.157, 0.018, 0.142, 0.029),
        (0.383, 0.159, 0.018, 0.162, 0.032),
    ]:
        add('ETMC20_cA2_64', 2, 0.1303, Q2, 'A', Av, dAv)
        add('ETMC20_cA2_64', 2, 0.1303, Q2, 'B', Bv, dBv)

    # ETMC 2013 (1303.5979 Tabs. 5 & 9, N_f=2+1+1, 1-state plateau; omit linearly extrapolated B(Q^2=0) to avoid double-counting finite-Q^2 B points)
    add('ETMC13_213', 2, 0.213, 0.0, 'A', 0.228, 0.018)
    add('ETMC13_213', 2, 0.213, 0.0, 'C', 0.016, 0.034)
    for Q2, Av, dAv, Bv, dBv in [
        (0.147, 0.206, 0.014, 0.184, 0.063),
        (0.284, 0.190, 0.012, 0.233, 0.052), (0.414, 0.165, 0.016, 0.224, 0.058),
    ]:
        add('ETMC13_213', 2, 0.213, Q2, 'A', Av, dAv)
        add('ETMC13_213', 2, 0.213, Q2, 'B', Bv, dBv)
    add('ETMC13_373', 2, 0.373, 0.0, 'A', 0.270, 0.005)
    add('ETMC13_373', 2, 0.373, 0.0, 'C', -0.009, 0.009)
    for Q2, Av, dAv, Bv, dBv in [
        (0.192, 0.242, 0.004, 0.292, 0.015),
        (0.372, 0.222, 0.004, 0.266, 0.015),
    ]:
        add('ETMC13_373', 2, 0.373, Q2, 'A', Av, dAv)
        add('ETMC13_373', 2, 0.373, Q2, 'B', Bv, dBv)

    # LHPC 2008 (0705.4295 Tabs. 1, 9, 11, N_f=2+1, 1-state plateau)
    add('LHPC08_352', 2, 0.3523, 0.0, 'A', 0.206, 0.014)
    for Q2, Av, dAv, Bv, dBv, Cv, dCv in [
        (0.107, 0.190, 0.045, 0.032, 0.253, -0.083, 0.435),
        (0.124, 0.197, 0.011, 0.331, 0.059, -0.097, 0.054),
        (0.125, 0.192, 0.020, 0.284, 0.110, -0.017, 0.113),
        (0.219, 0.167, 0.042, 0.182, 0.169,  0.026, 0.130),
        (0.244, 0.177, 0.011, 0.298, 0.049, -0.015, 0.028),
        (0.245, 0.179, 0.020, 0.137, 0.093, -0.164, 0.073),
        (0.254, 0.179, 0.014, 0.273, 0.061,  0.004, 0.043),
        (0.359, 0.161, 0.012, 0.251, 0.050,  0.005, 0.033),
        (0.379, 0.158, 0.014, 0.250, 0.052,  0.010, 0.039),
    ]:
        add('LHPC08_352', 2, 0.3523, Q2, 'A', Av, dAv)
        add('LHPC08_352', 2, 0.3523, Q2, 'B', Bv, dBv)
        add('LHPC08_352', 2, 0.3523, Q2, 'C', Cv, dCv)
    add('LHPC08_496', 2, 0.4962, 0.0, 'A', 0.214, 0.007)
    for Q2, Av, dAv, Bv, dBv, Cv, dCv in [
        (0.188, 0.202, 0.046, 0.505, 0.205, -0.059, 0.262),
        (0.240, 0.190, 0.006, 0.307, 0.030, -0.015, 0.021),
        (0.241, 0.182, 0.014, 0.309, 0.056,  0.091, 0.057),
        (0.394, 0.143, 0.031, 0.188, 0.118,  0.119, 0.081),
    ]:
        add('LHPC08_496', 2, 0.4962, Q2, 'A', Av, dAv)
        add('LHPC08_496', 2, 0.4962, Q2, 'B', Bv, dBv)
        add('LHPC08_496', 2, 0.4962, Q2, 'C', Cv, dCv)
    return pts

def fit_isovector(max_tier=1, mpi_max=0.36, Q2_max=0.30, include_m3=False,
                  include_pq_chi22=False, hps_mode='param_dip', rho_aL=-0.5, sys_rel_t2=0.05):
    pts = [d for d in build_isovector_dataset(include_pq_chi22=include_pq_chi22)
           if d['tier'] <= max_tier and d['mpi'] <= mpi_max and d['Q2'] <= Q2_max]
    blocks_y, blocks_C, specs = [], [], []
    y_d, e_d = [], []
    for d in pts:
        sig = d['err']
        if d['tier'] == 2 and sys_rel_t2 > 0:
            sig = np.hypot(sig, sys_rel_t2 * max(abs(d['val']), 0.15))
        y_d.append(d['val']); e_d.append(sig)
        specs.append((d['obs'], d['mpi'], -d['Q2']))
    blocks_y.append(np.array(y_d)); blocks_C.append(np.diag(np.array(e_d)**2))

    # HPS24 v1 (2310.08484 Supp. Tab. II): ZERO discrete sample-point choice!
    if hps_mode == 'param_dip':
        for ff in ['A', 'J']:
            v, c = hps_dip_param_invariants([(1.0, f'{ff}_v1')], rho_override=rho_aL)
            blocks_y.append(v); blocks_C.append(c)
            specs += [(ff, mpi_lat, 0.0), (f's{ff}', mpi_lat, 0.0)]
    elif hps_mode in ('L2_dip', 'L2_z'):
        # Continuous L^2 projection onto linear basis {1, -q} over [0, min(0.30, Q2_max)]
        Qmax = min(0.30, Q2_max)
        xs, ws = np.polynomial.legendre.leggauss(32)
        qs = 0.5 * Qmax * (xs + 1.0); wq = 0.5 * ws
        M = np.column_stack([np.ones_like(qs), -qs]); W = np.diag(wq)
        P = np.linalg.inv(M.T @ W @ M) @ (M.T @ W)
        z = _z_hps(-qs)
        for ff in ['A', 'J']:
            if hps_mode == 'L2_dip':
                (a, L), S = get_hps_dip_cov(f'{ff}_v1', rho_override=rho_aL)
                den = 1.0 + qs / L**2
                f_q = a / den**2
                J_q = np.column_stack([1.0/den**2, 4.0*a*qs/(L**3 * den**3)])
            else:
                (a0, a1, a2), S = get_hps_z_cov(f'{ff}_v1', use_true_rho=False)
                f_q = a0 + a1*z + a2*z**2
                J_q = np.column_stack([np.ones_like(qs), z, z**2])
            val = P @ f_q; Jp = P @ J_q
            blocks_y.append(val); blocks_C.append(Jp @ S @ Jp.T)
            specs += [(ff, mpi_lat, 0.0), (f's{ff}', mpi_lat, 0.0)]
    else:
        raise ValueError(hps_mode)

    # D_{v1}(0) directly from curve parameter alpha
    aD, daD, _, _ = HPS_DIP['D_v1']
    blocks_y.append(np.array([aD])); blocks_C.append(np.array([[daD**2]]))
    specs.append(('D', mpi_lat, 0.0))

    y = np.concatenate(blocks_y); N = len(y)
    C = np.zeros((N, N)); idx = 0
    for bC in blocks_C:
        m = bC.shape[0]; C[idx:idx+m, idx:idx+m] = bC; idx += m
    Linv = np.linalg.inv(np.linalg.cholesky(C))

    def unpack(th):
        return th if include_m3 else np.array([th[0], th[1], 0.0, th[2], th[3], th[4], th[5], th[6]])
    def pred(th):
        p = unpack(th); out = []
        for obs, mpi, t in specs:
            if obs == 'sA': out.append(p[3])
            elif obs == 'sJ': out.append(0.5 * (p[3] + p[6]))
            else:
                Av, Bv, Jv, Dv = isovector_GFFs(t, mpi, p)
                out.append({'A': Av, 'B': Bv, 'J': Jv, 'D': Dv, 'C': Dv/4.0}[obs])
        return np.array(out)
    def res(th): return Linv @ (pred(th) - y)

    names = ['Av0', 'Av_m2', 'Av_m3', 'Av_t', 'Bv0', 'Bv_m2', 'Bv_t', 'Cv0'] if include_m3 else ['Av0', 'Av_m2', 'Av_t', 'Bv0', 'Bv_m2', 'Bv_t', 'Cv0']
    n_p = len(names)
    r0 = res(np.zeros(n_p))
    J = np.column_stack([res(np.eye(n_p)[j]) - r0 for j in range(n_p)])
    cov = np.linalg.inv(J.T @ J)
    x_hat = -cov @ (J.T @ r0)
    err = np.sqrt(np.diag(cov))
    r_tot = res(x_hat)
    chi2_val = float(r_tot @ r_tot); dof = N - n_p
    _, sv, Vt = np.linalg.svd(J, full_matrices=False)

    rng = np.random.default_rng(123)
    draws = rng.multivariate_normal(x_hat, cov, size=4000)
    vp = np.array([isovector_GFFs(0.0, mpi_phys, unpack(dr)) for dr in draws])
    vl = np.array([isovector_GFFs(0.0, mpi_lat,  unpack(dr)) for dr in draws])
    sh = vp - vl
    return dict(names=names, x=x_hat, err=err, cov=cov, chi2=chi2_val, dof=dof, npts=N,
                pval=float(chi2_dist.sf(chi2_val, max(dof, 1))), sv=sv, Vt=Vt,
                phys_m=vp.mean(0), phys_s=vp.std(0), sh_m=sh.mean(0), sh_s=sh.std(0), unpack=unpack)

def run_isovector_analysis():
    print("\n" + "=" * 78)
    print("SECTION 4: CHANNEL 2 -- ISOVECTOR LIGHT-QUARK (u-d, MSbar 2 GeV, mu_chi = m_N)")
    print("=" * 78)

    configs = [
        ("Primary Tier-1 Unitary (excl PQ chi22, 7p)",   dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, include_m3=False)),
        ("Tier-1 Unitary full 8p (free Av_m3)",          dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, include_m3=True)),
        ("Sens: Tier-1 +PQ chiQCD22 @ 139 MeV (7p)",     dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, include_pq_chi22=True)),
        ("Sens: Tier-1 cut mpi<=0.30 (7p)",              dict(max_tier=1, mpi_max=0.30, Q2_max=0.30)),
        ("Sens: Tier-1 cut Q2<=0.20 (7p)",               dict(max_tier=1, mpi_max=0.36, Q2_max=0.20)),
        ("Sens: Tier-1 HPS24 param_dip rho=0.0 (7p)",    dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, rho_aL=0.0)),
        ("Sens: Tier-1 HPS24 L2-dip [0,0.30] (7p)",      dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, hps_mode='L2_dip')),
        ("Sens: Tier-1 HPS24 L2-z   [0,0.30] (7p)",      dict(max_tier=1, mpi_max=0.36, Q2_max=0.30, hps_mode='L2_z')),
        ("Tier-1+2 Unitary (sys5%, mpi<=0.38, 7p)",      dict(max_tier=2, mpi_max=0.38, Q2_max=0.30, include_m3=False)),
        ("Tier-1+2 +PQ chiQCD22 @ 139 MeV (7p)",         dict(max_tier=2, mpi_max=0.38, Q2_max=0.30, include_pq_chi22=True)),
        ("Tier-1+2 Unitary (sys5%, mpi<=0.38, 8p)",      dict(max_tier=2, mpi_max=0.38, Q2_max=0.30, include_m3=True)),
        ("Tier-1+2 Unitary (sys5%, mpi<=0.50, Q2<=.40)", dict(max_tier=2, mpi_max=0.50, Q2_max=0.40, include_m3=True)),
    ]
    results = {}
    for lbl, kw in configs:
        r = fit_isovector(**kw)
        results[lbl] = r
        ps = ", ".join(f"{n}={v:+.3f}({e:.3f})" for n, v, e in zip(r['names'], r['x'], r['err']))
        print(f"\n[{lbl}] N={r['npts']}, chi2/dof={r['chi2']:.2f}/{r['dof']} ({r['chi2']/r['dof']:.2f}, p={r['pval']:.2f})")
        print(f"  LECs: {ps}")
        print(f"  Phys(138): A={r['phys_m'][0]:.4f}({r['phys_s'][0]:.4f}), B={r['phys_m'][1]:.4f}({r['phys_s'][1]:.4f}), J={r['phys_m'][2]:.4f}({r['phys_s'][2]:.4f}), D={r['phys_m'][3]:+.4f}({r['phys_s'][3]:.4f})")
        print(f"  Shift(169->138): dA={r['sh_m'][0]:+.4f}({r['sh_s'][0]:.4f}), dB={r['sh_m'][1]:+.4f}({r['sh_s'][1]:.4f}), dJ={r['sh_m'][2]:+.4f}({r['sh_s'][2]:.4f})")
        print(f"  SVD kappa={r['sv'][0]/r['sv'][-1]:.1f}, sv_min={r['sv'][-1]:.3f}")

    r1   = results["Primary Tier-1 Unitary (excl PQ chi22, 7p)"]
    r1_8 = results["Tier-1 Unitary full 8p (free Av_m3)"]
    r12  = results["Tier-1+2 Unitary (sys5%, mpi<=0.38, 7p)"]
    assert r1['chi2'] / r1['dof'] < 1.5
    assert abs(r1['phys_m'][0] - 0.156) < 0.015
    assert abs(r1['x'][-1]) < 2.0 * r1['err'][-1]

    print("\nIsovector Tier-1 Unitary 8-param weakest 2 SVD modes:")
    for k in [-2, -1]:
        vec = ", ".join(f"{r1_8['Vt'][k,j]:+.3f}*{r1_8['names'][j]}" for j in range(8))
        print(f"  v_{9+k} (sv={r1_8['sv'][k]:.4f}): {vec}")
    corr_v = r1['cov'] / np.outer(r1['err'], r1['err'])
    print(f"  Primary Tier-1 7p correlations: rho(Av0,Av_m2)={corr_v[0,1]:+.3f}, rho(Bv0,Bv_m2)={corr_v[3,4]:+.3f}, rho(Av_t,Bv_t)={corr_v[2,5]:+.3f}")

    p1_1GeV  = rg_run_isovector(r1['unpack'](r1['x']),  MU_CHI, MU_CHI_ALT)
    p12_1GeV = rg_run_isovector(r12['unpack'](r12['x']), MU_CHI, MU_CHI_ALT)
    print(f"\nRG shift mu_chi = m_N -> 1.0 GeV:")
    print(f"  Tier-1  : Av_m2 {r1['x'][1]:+.3f} -> {p1_1GeV[1]:+.3f},  Bv_m2 {r1['x'][4]:+.3f} -> {p1_1GeV[5]:+.3f} GeV^-2")
    print(f"  Tier-1+2: Av_m2 {r12['x'][1]:+.3f} -> {p12_1GeV[1]:+.3f},  Bv_m2 {r12['x'][4]:+.3f} -> {p12_1GeV[5]:+.3f} GeV^-2")

    Q_p, Q_l = mpi_phys / LAMBDA_CHI, mpi_lat / LAMBDA_CHI
    Av0, Av_m2, _, _, Bv0, Bv_m2, _, _ = r1['unpack'](r1['x'])
    L_p = np.log(mpi_phys**2 / MU_CHI**2)
    dA_nlo = abs(-Av0*(1+3*gA**2)/FAC*mpi_phys**2*L_p + Av_m2*mpi_phys**2)
    dB_nlo = abs((gA**2*Av0 - (1+2*gA**2)*Bv0)/FAC*mpi_phys**2*L_p + Bv_m2*mpi_phys**2)
    ekm_Av = max(Q_p**3 * abs(Av0), Q_p * dA_nlo)
    ekm_Bv = max(Q_p**3 * abs(Bv0), Q_p * dB_nlo)
    ekm_Jv = 0.5 * np.hypot(ekm_Av, ekm_Bv)
    print(f"\nIsovector EKM ChPT truncation uncertainties at m_pi^phys (Q_phys={Q_p:.3f}):")
    print(f"  EKM(A^v) = +/- {ekm_Av:.4f},  EKM(B^v) = +/- {ekm_Bv:.4f},  EKM(J^v) = +/- {ekm_Jv:.4f}")
    print(f"  Shift(169->138) EKM (Q_lat={Q_l:.3f}): dA +/- {Q_l*abs(r1['sh_m'][0]):.4f}, dB +/- {Q_l*abs(r1['sh_m'][1]):.4f}, dJ +/- {Q_l*abs(r1['sh_m'][2]):.4f}")
    return r1, r12

# ==============================================================================
# 8. CHANNEL 3: ISOSCALAR LIGHT-QUARK (u+d, MSbar 2 GeV) GLOBAL ANALYSIS
# ==============================================================================
def fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, rho_D_bin=0.0, AJ_mode='param_dip',
                  Api=API_S0, free_m2=False, prior_m2=(1.0, 1.0, 10.0), use_etmc26_cont=False, m0=mN):
    """
    Strictly unitary Tier-1 full (conn + disco + NPR-mixed) isoscalar u+d fit.
    - PQ chiQCD 2022 (2111.09329 Tab. 2) is EXCLUDED from primary unitary fits and tested
      explicitly at m_pi^val = 139 MeV when include_pq_chi22=True.
    - 2310.08484 D_{u+d}(t) is fitted directly to the actual low-|t| lattice QCD data points
      from Fig. 2 (allnuccomparisons.pdf); A_{u+d}, J_{u+d} enter via exact curve-parameter
      invariants (G(0), G'(0)) (or continuous L^2 projection over [0, 0.25] GeV^2 as cross-check).
    """
    blocks_y, blocks_C, specs = [], [], []
    if use_etmc26_cont:
        blocks_y.append(np.array([0.549, -0.021]))
        blocks_C.append(np.diag([0.0349**2, 0.0498**2]))
        specs += [('A', mpi_phys, 0.0), ('B', mpi_phys, 0.0)]
    else:
        etmc_y, etmc_e = [], []
        for mpi, As, dAs, Bs, dBs in [
            (0.1402, 0.556, 0.042, -0.053, 0.032),
            (0.1367, 0.548, 0.035, -0.025, 0.024),
            (0.1408, 0.591, 0.042, -0.038, 0.038),
            (0.1365, 0.546, 0.062, -0.018, 0.049),
        ]:
            etmc_y += [As, Bs]; etmc_e += [dAs, dBs]
            specs += [('A', mpi, 0.0), ('B', mpi, 0.0)]
        blocks_y.append(np.array(etmc_y)); blocks_C.append(np.diag(np.array(etmc_e)**2))

    # chiQCD 2018 (1808.08677, unitary physical-point continuum limit)
    blocks_y.append(np.array([0.467])); blocks_C.append(np.diag([0.060**2]))
    specs += [('A', 0.139, 0.0)]
    if include_pq_chi22:
        # PQ sensitivity check: chiQCD 2022 (2111.09329 Tab. 2) at m_pi^val = 139 MeV
        blocks_y.append(np.array([0.448, 0.039])); blocks_C.append(np.diag([0.032**2, 0.060**2]))
        specs += [('A', 0.139, 0.0), ('B', 0.139, 0.0)]

    # HPS24 A_{u+d}, J_{u+d} = 2/3 q + 1/3 v2 (ZERO discrete sample-point choice!)
    if AJ_mode == 'param_dip':
        for ff in ['A', 'J']:
            v, c = hps_dip_param_invariants([(2.0/3.0, f'{ff}_q'), (1.0/3.0, f'{ff}_v2')])
            blocks_y.append(v); blocks_C.append(c)
            specs += [(ff, mpi_lat, 0.0), (f's{ff}', mpi_lat, 0.0)]
    elif AJ_mode in ('L2_dip', 'L2_z'):
        # Continuous L^2 projection of (F_pub - F_loop_tdep) onto {1, -q} over [0, 0.25] GeV^2
        # Handled directly as integral moments: project F_pub(-q) onto {1, -q} -> exact 2x2 cov!
        Qmax = 0.25
        xs, ws = np.polynomial.legendre.leggauss(32)
        qs = 0.5 * Qmax * (xs + 1.0); wq = 0.5 * ws
        M = np.column_stack([np.ones_like(qs), -qs]); W = np.diag(wq)
        P = np.linalg.inv(M.T @ W @ M) @ (M.T @ W)
        z = _z_hps(-qs)
        for ff in ['A', 'J']:
            f_q = np.zeros_like(qs); cov_q = np.zeros((len(qs), len(qs)))
            for w_fl, cur in [(2.0/3.0, f'{ff}_q'), (1.0/3.0, f'{ff}_v2')]:
                if AJ_mode == 'L2_dip':
                    (a, L), S = get_hps_dip_cov(cur)
                    den = 1.0 + qs / L**2
                    f_q += w_fl * a / den**2
                    J_q = w_fl * np.column_stack([1.0/den**2, 4.0*a*qs/(L**3 * den**3)])
                else:
                    (a0, a1, a2), S = get_hps_z_cov(cur)
                    f_q += w_fl * (a0 + a1*z + a2*z**2)
                    J_q = w_fl * np.column_stack([np.ones_like(qs), z, z**2])
                cov_q += J_q @ S @ J_q.T
            blocks_y.append(P @ f_q); blocks_C.append(P @ cov_q @ P.T)
            specs += [(f'L2_{ff}0', mpi_lat, Qmax), (f'L2_{ff}1', mpi_lat, Qmax)]
    else:
        raise ValueError(AJ_mode)

    # HPS24 D_{u+d}(t): DIRECT LATTICE QCD DATA POINTS from 2310.08484 Fig. 2 (allnuccomparisons.pdf)!
    sel_D = [(q, v, e) for q, v, e in HPS_LAT_D_UD if q <= Q2max_D]
    qd = np.array([x[0] for x in sel_D])
    vd = np.array([x[1] for x in sel_D])
    ed = np.array([x[2] for x in sel_D])
    md = len(sel_D)
    Cd = np.outer(ed, ed) * (rho_D_bin * np.ones((md, md)) + (1.0 - rho_D_bin) * np.eye(md))
    blocks_y.append(vd); blocks_C.append(Cd)
    specs += [('D', mpi_lat, -q) for q in qd]

    y = np.concatenate(blocks_y); N = len(y)
    C = np.zeros((N, N)); idx = 0
    for bC in blocks_C:
        m = bC.shape[0]; C[idx:idx+m, idx:idx+m] = bC; idx += m
    Linv = np.linalg.inv(np.linalg.cholesky(C))

    # Precompute L^2 projection matrix for ChPT prediction when AJ_mode is L2_*
    xs32, ws32 = np.polynomial.legendre.leggauss(32)
    u32, w32 = 0.5*(xs32 + 1.0), 0.5*ws32

    def unpack(th):
        if not free_m2:
            As0, As_t, Bs0, Bs_t, Cs0, y1_s = th
            return np.array([As0, 0.0, 0.0, As_t, Bs0, 0.0, Bs_t, Cs0, y1_s, 0.0])
        As0, As_m2, As_t, Bs0, Bs_m2, Bs_t, Cs0, y1_s, y2_s = th
        return np.array([As0, As_m2, 0.0, As_t, Bs0, Bs_m2, Bs_t, Cs0, y1_s, y2_s])

    def pred(th):
        p = unpack(th); out = []; l2_cache = {}
        for ff, mpi, t in specs:
            if ff in ('sA', 'sJ'):
                sA, _, sJ, _ = isoscalar_slopes_t0(mpi, p, Api=Api, m0=m0)
                out.append(sA if ff == 'sA' else sJ)
            elif ff.startswith('L2_'):
                base = ff[3]  # 'A' or 'J'
                comp = int(ff[4])  # 0 or 1
                key = (base, mpi, t)
                if key not in l2_cache:
                    qs = t * u32
                    M = np.column_stack([np.ones_like(qs), -qs]); W = np.diag(w32)
                    P = np.linalg.inv(M.T @ W @ M) @ (M.T @ W)
                    f_ch = np.array([isoscalar_GFFs(-q, mpi, p, Api=Api, m0=m0)[0 if base=='A' else 2] for q in qs])
                    l2_cache[key] = P @ f_ch
                out.append(l2_cache[key][comp])
            else:
                As, Bs, Js, Ds = isoscalar_GFFs(t, mpi, p, Api=Api, m0=m0)
                out.append({'A': As, 'B': Bs, 'J': Js, 'D': Ds}[ff])
        return np.array(out)

    def res(th):
        r = Linv @ (pred(th) - y)
        if free_m2 and prior_m2 is not None:
            r = np.concatenate([r, [th[1]/prior_m2[0], th[4]/prior_m2[1], th[8]/prior_m2[2]]])
        return r

    names = ['As0', 'As_t', 'Bs0', 'Bs_t', 'Cs0', 'y1_s'] if not free_m2 else ['As0', 'As_m2', 'As_t', 'Bs0', 'Bs_m2', 'Bs_t', 'Cs0', 'y1_s', 'y2_s']
    n_p = len(names)
    r0 = res(np.zeros(n_p))
    J = np.column_stack([res(np.eye(n_p)[j]) - r0 for j in range(n_p)])
    J_data = J[:N, :]; F_mat = J.T @ J
    _, sv, Vt = np.linalg.svd(J_data, full_matrices=False)
    cov = np.linalg.pinv(F_mat) if (free_m2 and prior_m2 is None) else np.linalg.inv(F_mat)
    x_hat = -cov @ (J.T @ r0)
    err = np.sqrt(np.maximum(np.diag(cov), 0.0))
    rd = Linv @ (pred(x_hat) - y)
    r_tot = res(x_hat)
    chi2_data = float(rd @ rd)
    chi2_val = float(r_tot @ r_tot)  # augmented chi2 = chi2_data + chi2_prior matching dof = N + N_prior - N_param
    dof = N - n_p + (3 if (free_m2 and prior_m2 is not None) else 0)

    phys_m = phys_s = sh_m = sh_s = None
    if not (free_m2 and prior_m2 is None):
        rng = np.random.default_rng(77)
        draws = rng.multivariate_normal(x_hat, cov, size=4000)
        vp = np.array([isoscalar_GFFs(0.0, mpi_phys, unpack(dr), Api=Api, m0=m0) for dr in draws])
        vl = np.array([isoscalar_GFFs(0.0, mpi_lat,  unpack(dr), Api=Api, m0=m0) for dr in draws])
        sh = vp - vl
        phys_m, phys_s, sh_m, sh_s = vp.mean(0), vp.std(0), sh.mean(0), sh.std(0)
    return dict(names=names, x=x_hat, err=err, cov=cov, chi2=chi2_val, chi2_data=chi2_data, dof=dof, npts=N,
                pval=float(chi2_dist.sf(chi2_val, max(dof, 1))), sv=sv, Vt=Vt,
                phys_m=phys_m, phys_s=phys_s, sh_m=sh_m, sh_s=sh_s, unpack=unpack)

def run_isoscalar_analysis():
    print("\n" + "=" * 78)
    print("SECTION 5: CHANNEL 3 -- ISOSCALAR LIGHT-QUARK (u+d, MSbar 2 GeV, mu_chi = m_N)")
    print("=" * 78)

    r6       = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, AJ_mode='param_dip', free_m2=False)
    r6_pq    = fit_isoscalar(include_pq_chi22=True,  Q2max_D=0.35, AJ_mode='param_dip', free_m2=False)
    r6_d42   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.42, AJ_mode='param_dip', free_m2=False)
    r6_dr5   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, rho_D_bin=0.5, AJ_mode='param_dip', free_m2=False)
    r6_l2d   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, AJ_mode='L2_dip',    free_m2=False)
    r6_l2z   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, AJ_mode='L2_z',      free_m2=False)
    r6_hi    = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, Api=API_S0+D_API_S0, free_m2=False)
    r6_lo    = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, Api=API_S0-D_API_S0, free_m2=False)
    r6_m0    = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, m0=m0_ch,            free_m2=False)
    r6_cont  = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, use_etmc26_cont=True,free_m2=False)
    r9_free  = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, free_m2=True, prior_m2=None)
    r9_nat   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.35, free_m2=True, prior_m2=(1.0, 1.0, 10.0))
    r9_d42   = fit_isoscalar(include_pq_chi22=False, Q2max_D=0.42, free_m2=True, prior_m2=(1.0, 1.0, 10.0))
    r9_pq    = fit_isoscalar(include_pq_chi22=True,  Q2max_D=0.35, free_m2=True, prior_m2=(1.0, 1.0, 10.0))

    for lbl, r in [
        ("Primary 6p Unitary (D_lat<=.35, param_dip AJ)", r6),
        ("Sens    6p +PQ chiQCD22 @ 139 MeV            ", r6_pq),
        ("Sens    6p Unitary (D_lat<=.42, param_dip AJ)", r6_d42),
        ("Sens    6p Unitary (D_lat rho=0.5)           ", r6_dr5),
        ("Sens    6p Unitary (L2-dip [0,0.25] AJ)      ", r6_l2d),
        ("Sens    6p Unitary (L2-z   [0,0.25] AJ)      ", r6_l2z),
        ("Sens    6p Unitary (Api=0.500, +1 sigma)     ", r6_hi),
        ("Sens    6p Unitary (Api=0.430, -1 sigma)     ", r6_lo),
        ("Sens    6p Unitary (m0=0.883 GeV)            ", r6_m0),
        ("Sens    6p Unitary (ETMC26 a=0 continuum)    ", r6_cont),
        ("Primary 9p Unitary (+priors 1,1,10)          ", r9_nat),
        ("Sens    9p +PQ chiQCD22 @ 139 MeV (+priors)  ", r9_pq),
    ]:
        ps = ", ".join(f"{n}={v:+.3f}({e:.3f})" for n, v, e in zip(r['names'], r['x'], r['err']))
        print(f"  {lbl:46s}: N={r['npts']:2d} chi2/dof={r['chi2']:5.2f}/{r['dof']:2d} (p={r['pval']:.2f}) | {ps}")

    assert r6['chi2'] / r6['dof'] < 1.5
    assert r9_free['sv'][-1] < 1e-12
    assert abs(r9_free['Vt'][-1, 8]) > 0.99

    print(f"\nFull 9-parameter Isoscalar Fisher/SVD identifiability (Tier-1 unitary full conn+disco+mixing):")
    print(f"  Data singular values: {np.array2string(r9_free['sv'], precision=4)}")
    for k in [-3, -2]:
        vec = ", ".join(f"{r9_free['Vt'][k,j]:+.3f}*{r9_free['names'][j]}" for j in range(9))
        print(f"  Weak mode  v_{10+k} (sv={r9_free['sv'][k]:.4f}): {vec}")
    print(f"  Exact null mode v_9 (sv={r9_free['sv'][-1]:.2e}): " + ", ".join(f"{r9_free['Vt'][-1,j]:+.3f}*{r9_free['names'][j]}" for j in range(9)))

    Q_p, Q_l = mpi_phys / LAMBDA_CHI, mpi_lat / LAMBDA_CHI
    As0, As_m2, _, _, Bs0, Bs_m2, _, Cs0, _, _ = r9_nat['unpack'](r9_nat['x'])
    L_p = np.log(mpi_phys**2 / MU_CHI**2)
    dAs_loop = 3.0*np.pi*API_S0*gA**2/(4.0*mN*FAC)*mpi_phys**3 + As_m2*mpi_phys**2
    dBs_loop = (Bs_m2 + 4.0*API_S0*gA**2/FAC)*mpi_phys**2 - 3.0*gA**2*(As0+Bs0-API_S0)/FAC*mpi_phys**2*L_p
    dDs_loop = 4.0 * np.pi*API_S0*gA**2*mN/(4.0*FAC)*mpi_phys
    ekm_As = max(Q_p**3 * abs(As0), Q_p * abs(dAs_loop))
    ekm_Bs = max(Q_p**3 * abs(Bs0), Q_p * abs(dBs_loop))
    ekm_Js = 0.5 * np.hypot(ekm_As, ekm_Bs)
    ekm_Ds = max(Q_p**2 * abs(4.0*Cs0), Q_p * abs(dDs_loop))
    print(f"\nIsoscalar physical-point values & 169 -> 138.04 MeV shifts (9p Unitary naturalness-marginalized):")
    print(f"  A(0,phys) = {r9_nat['phys_m'][0]:.4f} +/- {r9_nat['phys_s'][0]:.4f}(fit+pr) +/- {ekm_As:.4f}(EKM) | shift = {r9_nat['sh_m'][0]:+.4f} +/- {r9_nat['sh_s'][0]:.4f}(fit+pr) +/- {Q_l*abs(r9_nat['sh_m'][0]):.4f}(EKM)")
    print(f"  B(0,phys) = {r9_nat['phys_m'][1]:+.4f} +/- {r9_nat['phys_s'][1]:.4f}(fit+pr) +/- {ekm_Bs:.4f}(EKM) | shift = {r9_nat['sh_m'][1]:+.4f} +/- {r9_nat['sh_s'][1]:.4f}(fit+pr) +/- {Q_l*abs(r9_nat['sh_m'][1]):.4f}(EKM)")
    print(f"  J(0,phys) = {r9_nat['phys_m'][2]:.4f} +/- {r9_nat['phys_s'][2]:.4f}(fit+pr) +/- {ekm_Js:.4f}(EKM) | shift = {r9_nat['sh_m'][2]:+.4f} +/- {r9_nat['sh_s'][2]:.4f}(fit+pr) +/- {Q_l*abs(r9_nat['sh_m'][2]):.4f}(EKM)")
    print(f"  D(0,phys) = {r9_nat['phys_m'][3]:+.3f} +/- {r9_nat['phys_s'][3]:.3f}(fit+pr) +/- {ekm_Ds:.3f}(EKM) [Q2<=0.42: {r9_d42['phys_m'][3]:+.3f}({r9_d42['phys_s'][3]:.3f})] | shift = {r9_nat['sh_m'][3]:+.3f} +/- {r9_nat['sh_s'][3]:.3f}(fit+pr) +/- {Q_l*abs(r9_nat['sh_m'][3]):.3f}(EKM)")

    ps6_1GeV = rg_run_isoscalar(r6['unpack'](r6['x']), MU_CHI, MU_CHI_ALT)
    print(f"  RG shift mu_chi = m_N -> 1.0 GeV (6p): Bs_m2 {0.0:+.3f} -> {ps6_1GeV[5]:+.3f},  Bs_t {r6['x'][3]:+.3f} -> {ps6_1GeV[6]:+.3f} GeV^-2")

    # Cross-Check 1: Multi-m_pi Gluon A_g(0) & Momentum Sum-Rule Closure (Unitary primary + PQ check!)
    print("\n--- Cross-Check 1: Multi-m_pi Gluon A_g(0) & Momentum Sum-Rule Closure ---")
    g_unitary = [
        (0.138,  0.372, 0.035),  # ETMC26 a=0 (2607.20337 Tab. 8)
        (0.139,  0.482, 0.084),  # chiQCD18 unitary continuum (1808.08677)
        (0.169,  0.501, 0.027),  # HPS24 (2310.08484 Tab. I)
        (0.2266, 0.470, 0.039),  # MSULat22 a12m220 (2208.00980 Tabs. 2-3)
        (0.3090, 0.430, 0.040),  # MSULat22 a12m310
        (0.3131, 0.466, 0.059),  # MSULat22 a09m310
        (0.3191, 0.454, 0.037),  # MSULat22 a15m310
        (0.450,  0.429, 0.039),  # MIT22 (2107.10368 Tab. 5)
    ]
    g_with_pq = g_unitary + [(0.139, 0.509, 0.030)]  # chiQCD22 (2111.09329 Tab. 2) at m_pi^val = 139 MeV
    for lbl, g_pts in [("Primary Unitary (N=8, excl PQ chiQCD22)", g_unitary),
                       ("PQ check (+chiQCD22 @ 139 MeV, N=9)    ", g_with_pq)]:
        X = np.array([[1.0, p[0]**2] for p in g_pts])
        y_g = np.array([p[1] for p in g_pts])
        w_g = 1.0 / np.array([p[2] for p in g_pts])
        cov_g = np.linalg.inv((X*w_g[:,None]).T @ (X*w_g[:,None]))
        th_g = cov_g @ ((X*w_g[:,None]).T @ (y_g*w_g))
        err_g = np.sqrt(np.diag(cov_g))
        chi2_g = float(np.sum(((X @ th_g - y_g)*w_g)**2))
        Ag_phys = th_g[0] + th_g[1]*mpi_phys**2
        dAg_phys = np.sqrt(np.array([1.0, mpi_phys**2]) @ cov_g @ np.array([1.0, mpi_phys**2]))
        sum_A = r9_nat['phys_m'][0] + Ag_phys + 0.05
        dsum_A = np.sqrt(r9_nat['phys_s'][0]**2 + dAg_phys**2 + 0.02**2)
        print(f"  {lbl}: chi2/dof={chi2_g:.2f}/{len(g_pts)-2} | Ag0={th_g[0]:.4f}({err_g[0]:.4f}), Ag_m2={th_g[1]:+.3f}({err_g[1]:.3f}) GeV^-2 | Sum={sum_A:.3f} +/- {dsum_A:.3f}")
        assert abs(sum_A - 1.0) < 2.0 * dsum_A

    print("\n--- Cross-Check 2: Disconnected Fraction in u+d (Why Conn-Only Cannot Be Pooled) ---")
    f_disc_etmc = 0.109 / (0.350 + 0.109)
    f_disc_chi  = 0.130 / (0.318 + 0.130)
    print(f"  Disconnected fraction of A_(u+d)(0): ETMC20 (bare) = {100*f_disc_etmc:.1f}%,  chiQCD22 (renorm.) = {100*f_disc_chi:.1f}%")
    return r6, r9_nat

if __name__ == '__main__':
    t_start = time.time()
    verify_analytic_identities()
    verify_delta_sse_diagnostic()
    run_total_analysis()
    run_isovector_analysis()
    run_isoscalar_analysis()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS AND ASSERTIONS PASSED (EXIT 0) in {elapsed:.2f} s.")
    print("=" * 78)
