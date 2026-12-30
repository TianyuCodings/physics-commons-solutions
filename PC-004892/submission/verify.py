#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-4892 (PC-004892):
State-specific magic trapping wavelength near the 137Ba19F X 2Sigma+ -> A' 2Delta_3/2
transition for the opposite-parity m_F = 5/2 science-state pair at B ~ 3241.5 G
with linear polarization parallel to the bias magnetic field (eps || B).

Dependencies: Python 3 standard library, numpy, scipy (no network, no numba).
"""

import time
from math import factorial
import numpy as np
from scipy import constants as sc

T_START = time.time()

# =============================================================================
# 0. PHYSICAL CONSTANTS & ANGULAR-MOMENTUM ALGEBRA
# =============================================================================
h = sc.h
hbar = sc.hbar
c = sc.c
e_chg = sc.e
eps0 = sc.epsilon_0
a0 = sc.physical_constants["Bohr radius"][0]
Eh = sc.physical_constants["Hartree energy"][0]
muB = sc.physical_constants["Bohr magneton"][0]
muN = sc.physical_constants["nuclear magneton"][0]

c_cm_MHz = c * 1e-4                              # 29979.2458 MHz / cm^-1
Eh_cm = Eh / (h * c * 100.0)                     # 219474.6313632 cm^-1
Eh_MHz = Eh_cm * c_cm_MHz
muB_MHz_G = (muB / h) * 1e-10                    # 1.3996244936 MHz / G
muN_MHz_G = (muN / h) * 1e-10                    # 0.0007622593 MHz / G
au_pol_SI = e_chg**2 * a0**2 / Eh                # C^2 m^2 / J
au_to_Hz_Wcm2 = (au_pol_SI / (2.0 * c * eps0 * h)) * 1e4  # 0.04687125 Hz/(W/cm^2)
Debye_kHz_Vcm = (1e-21 / c) * 100.0 / h / 1e3    # 503.411657 kHz/(V/cm) per Debye

_w3j_cache = {}

def w3j(j1, j2, j3, m1, m2, m3):
    key = (int(round(2*j1)), int(round(2*j2)), int(round(2*j3)),
           int(round(2*m1)), int(round(2*m2)), int(round(2*m3)))
    if key in _w3j_cache:
        return _w3j_cache[key]
    J1, J2, J3, M1, M2, M3 = key
    if (M1 + M2 + M3 != 0 or abs(M1) > J1 or abs(M2) > J2 or abs(M3) > J3 or
        (J1 + J2 + J3) % 2 != 0 or J3 < abs(J1 - J2) or J3 > J1 + J2 or
        (J1 - M1) % 2 != 0 or (J2 - M2) % 2 != 0 or (J3 - M3) % 2 != 0):
        _w3j_cache[key] = 0.0
        return 0.0
    a = (J1 + J2 - J3) // 2
    b = (J1 - J2 + J3) // 2
    cc = (-J1 + J2 + J3) // 2
    d = (J1 + J2 + J3) // 2 + 1
    tri = np.sqrt(factorial(a) * factorial(b) * factorial(cc) / factorial(d))
    pref = np.sqrt(
        factorial((J1+M1)//2) * factorial((J1-M1)//2) *
        factorial((J2+M2)//2) * factorial((J2-M2)//2) *
        factorial((J3+M3)//2) * factorial((J3-M3)//2)
    )
    t_min = max(0, (J2 - J3 - M1)//2, (J1 - J3 + M2)//2)
    t_max = min(a, (J1 - M1)//2, (J2 + M2)//2)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (factorial(t) * factorial(a - t) *
                 factorial((J1-M1)//2 - t) * factorial((J2+M2)//2 - t) *
                 factorial((J3-J2+M1)//2 + t) * factorial((J3-J1-M2)//2 + t))
        s += (-1)**t / denom
    val = ((-1)**((J1 - J2 - M3)//2)) * tri * pref * s
    _w3j_cache[key] = val
    return val

def cg(j1, m1, j2, m2, j3, m3):
    return ((-1)**int(round(j1 - j2 + m3))) * np.sqrt(2*j3 + 1) * w3j(j1, j2, j3, m1, m2, -m3)

def vec_me(j, mp, m, q):
    return ((-1)**int(round(j - mp))) * w3j(j, 1, j, -mp, q, m) * np.sqrt(j*(j+1)*(2*j+1))

def Ck_me(Np, mNp, N, mN, k, q):
    return ((-1)**int(round(mNp))) * np.sqrt((2*Np+1)*(2*N+1)) * w3j(Np, k, N, -mNp, q, mN) * w3j(Np, k, N, 0, 0, 0)

def T2_AB(j1, m1p, m1, j2, m2p, m2, Q):
    val = 0.0
    for q1 in (-1, 0, 1):
        q2 = Q - q1
        if abs(q2) > 1:
            continue
        val += ((-1)**Q) * np.sqrt(5.0) * w3j(1, 1, 2, q1, q2, -Q) * vec_me(j1, m1p, m1, q1) * vec_me(j2, m2p, m2, q2)
    return val

def T2_JJ(j, mp, m, Q):
    val = 0.0
    for q1 in (-1, 0, 1):
        q2 = Q - q1
        if abs(q2) > 1:
            continue
        m_mid = m + q2
        if abs(m_mid) > j + 1e-9:
            continue
        val += ((-1)**Q) * np.sqrt(5.0) * w3j(1, 1, 2, q1, q2, -Q) * vec_me(j, mp, m_mid, q1) * vec_me(j, m_mid, m, q2)
    return val

def D1_me(Jp, Omp, mJp, J, Om, mJ, p, q):
    return ((-1)**int(round(mJp - Omp))) * np.sqrt((2*Jp+1)*(2*J+1)) * w3j(Jp, 1, J, -mJp, p, mJ) * w3j(Jp, 1, J, -Omp, q, Om)

def D2_me(Jp, Omp, mJp, J, Om, mJ, p, q):
    return ((-1)**int(round(mJp - Omp))) * np.sqrt((2*Jp+1)*(2*J+1)) * w3j(Jp, 2, J, -mJp, p, mJ) * w3j(Jp, 2, J, -Omp, q, Om)

def wigner_d(J, m, k, beta):
    """Standard Wigner little-d matrix d^J_{m,k}(beta) = <J,m|exp(-i beta J_y)|J,k>."""
    J2, m2, k2 = int(round(2*J)), int(round(2*m)), int(round(2*k))
    pref = np.sqrt(factorial((J2+k2)//2)*factorial((J2-k2)//2)*factorial((J2+m2)//2)*factorial((J2-m2)//2))
    s_min = max(0, (k2 - m2)//2)
    s_max = min((J2 + k2)//2, (J2 - m2)//2)
    c2 = np.cos(beta/2.0)
    s2 = np.sin(beta/2.0)
    res = np.zeros_like(beta, dtype=float)
    for s in range(s_min, s_max + 1):
        denom = factorial((J2+k2)//2 - s) * factorial((J2-m2)//2 - s) * factorial((m2-k2)//2 + s) * factorial(s)
        sign = (-1)**((m2 - k2)//2 + s)
        res += sign * pref / denom * (c2**((2*J2+k2-m2)//2 - 2*s)) * (s2**((m2-k2)//2 + 2*s))
    return res

def case_b_to_a(N, mN, mS):
    """Exact transformation from Hund's case (b) |N,mN,S=1/2,mS> to case (a) |J,Omega=+-1/2,mJ>."""
    mJ = mN + mS
    res = {}
    for J in sorted(set([abs(N - 0.5), N + 0.5])):
        if abs(mJ) > J + 1e-9:
            continue
        cb = cg(N, mN, 0.5, mS, J, mJ)
        if abs(cb) < 1e-14:
            continue
        for Om in (-0.5, 0.5):
            ca = ((-1)**int(round(N - 0.5 + Om))) * np.sqrt(2*N + 1) * w3j(J, 0.5, N, Om, -Om, 0)
            res[(J, Om, mJ)] = res.get((J, Om, mJ), 0.0) + cb * ca
    return res

def dip_case_a(N, mN, mS, Jp, P_exc, kind, p=0):
    """
    Spherical E1 transition amplitude <e; J', P_exc, mJ'=mN+mS+p | d_p^(lab) | X; N, mN, mS> / M
    for kind in {'Om32' (A'^2Delta_3/2 or A^2Pi_3/2), 'Pi12' (A^2Pi_1/2), 'Sig' (B^2Sigma+)}.
    """
    mJp = mN + mS + p
    if abs(mJp) > Jp + 1e-9:
        return 0.0
    coeffs = case_b_to_a(N, mN, mS)
    phase_e = P_exc * ((-1)**int(round(Jp - 0.5)))
    amp = 0.0
    for (J, Om, mJ), coeff in coeffs.items():
        if kind == 'Om32':
            if Om == 0.5:
                amp += coeff * (1.0/np.sqrt(2.0)) * D1_me(Jp, 1.5, mJp, J, 0.5, mJ, p, +1)
            else:
                amp += coeff * (phase_e/np.sqrt(2.0)) * D1_me(Jp, -1.5, mJp, J, -0.5, mJ, p, -1)
        elif kind == 'Pi12':
            if Om == -0.5:
                amp += coeff * (1.0/np.sqrt(2.0)) * D1_me(Jp, 0.5, mJp, J, -0.5, mJ, p, +1)
            else:
                amp += coeff * (phase_e/np.sqrt(2.0)) * D1_me(Jp, -0.5, mJp, J, 0.5, mJ, p, -1)
        elif kind == 'Sig':
            if Om == 0.5:
                amp += coeff * (1.0/np.sqrt(2.0)) * D1_me(Jp, 0.5, mJp, J, 0.5, mJ, p, 0)
            else:
                amp += coeff * (phase_e/np.sqrt(2.0)) * D1_me(Jp, -0.5, mJp, J, -0.5, mJ, p, 0)
    return amp


# =============================================================================
# 1. PHASE-CONVENTION, EULER-QUADRATURE, SUM-RULE & RESIDUE-RATIO VERIFICATION
# =============================================================================
print("=" * 78)
print("1. ANGULAR-MOMENTUM IDENTITIES, EULER-ANGLE QUADRATURE & RESIDUE-RATIO CHECK")
print("=" * 78)

# 1A. Direct Gauss-Legendre Euler-angle quadrature verification of D1_me
x_gl, w_gl = np.polynomial.legendre.leggauss(40)
beta_gl = np.arccos(x_gl)
wt_gl = 0.5 * w_gl

def D1_me_quad(Jp, Omp, mJp, J, Om, mJ, p, q):
    if mJp - mJ != p or Omp - Om != q:
        return 0.0
    integrand = wigner_d(Jp, mJp, Omp, beta_gl) * wigner_d(1, p, q, beta_gl) * wigner_d(J, mJ, Om, beta_gl)
    return np.sqrt((2*Jp+1)*(2*J+1)) * np.sum(wt_gl * integrand)

max_D1_err = 0.0
for args in [
    (1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 0, 0),
    (1.5, 1.5, 0.5, 1.5, 1.5, 0.5, 0, 0),
    (2.5, 1.5, 0.5, 1.5, 1.5, 0.5, 0, 0),
    (1.5, 1.5, 0.5, 0.5, 0.5, 0.5, 0, 1),
    (1.5, 1.5, 0.5, 1.5, 0.5, 0.5, 0, 1),
    (2.5, 1.5, 0.5, 1.5, 0.5, 0.5, 0, 1),
    (1.5, -1.5, 0.5, 0.5, -0.5, 0.5, 0, -1),
    (2.5, -1.5, 0.5, 1.5, -0.5, 0.5, 0, -1),
]:
    max_D1_err = max(max_D1_err, abs(D1_me(*args) - D1_me_quad(*args)))
assert max_D1_err < 1e-13, f"D1_me vs Euler quadrature mismatch: {max_D1_err}"

# 1B. Gauge-invariant doorway Zeeman interference check for |1,+1,-1/2> -> A'^2Delta_3/2
# Normalized ground state under measure (1/2)sin(beta) d(beta) has factor sqrt(2N+1) = sqrt(3)
A_plus  = np.sqrt(3.0) * wigner_d(1, 1, 0, beta_gl) * wigner_d(0.5, -0.5, +0.5, beta_gl) * wigner_d(1, 0, +1, beta_gl)
A_minus = np.sqrt(3.0) * wigner_d(1, 1, 0, beta_gl) * wigner_d(0.5, -0.5, -0.5, beta_gl) * wigner_d(1, 0, -1, beta_gl)
norm_D = np.sum(wt_gl * (A_plus**2 + A_minus**2))
HZ_door_euler = np.sum(wt_gl * (A_plus**2 - A_minus**2) * np.cos(beta_gl)) / norm_D

d32 = dip_case_a(1, 1, -0.5, 1.5, +1, 'Om32', p=0)
d52 = dip_case_a(1, 1, -0.5, 2.5, +1, 'Om32', p=0)
h33 = D1_me(1.5, 1.5, 0.5, 1.5, 1.5, 0.5, 0, 0)
h55 = D1_me(2.5, 1.5, 0.5, 2.5, 1.5, 0.5, 0, 0)
h35 = D1_me(1.5, 1.5, 0.5, 2.5, 1.5, 0.5, 0, 0)
HZ_door_mat = (d32**2 * h33 + d52**2 * h55 + 2.0*d32*d52*h35) / (d32**2 + d52**2)

assert abs(norm_D - 0.4) < 1e-14
assert abs(HZ_door_euler - (-1.0/7.0)) < 1e-14
assert abs(HZ_door_mat - HZ_door_euler) < 1e-14
print(f"  Max |D1_me(3j) - D1_me(Euler quad)|   = {max_D1_err:.2e}  [PASS]")
print(f"  Doorway |1,+1,-1/2> norm              = {norm_D:.12f} (exact 2/5)")
print(f"  Doorway <D|sgn(Om')cos(b)|D> (Euler)  = {HZ_door_euler:+.12f} (exact -1/7 = {-1/7:+.12f})")
print(f"  Doorway <D|sgn(Om')cos(b)|D> (matrix) = {HZ_door_mat:+.12f} (diff = {abs(HZ_door_mat-HZ_door_euler):.2e}) [PASS]")
print(f"  Exact J'=3/2, 5/2 amplitudes: d32^2 = {d32**2:.6f} (8/25), d52^2 = {d52**2:.6f} (2/25), d32*d52*h35 = {d32*d52*h35:+.6f} (< 0 => destructive)")

# 1C. Exact Hönl-London weights & closure sum rules for pure ground components (p=0 -> Om'=3/2)
w00_32 = dip_case_a(0, 0, +0.5, 1.5, -1, 'Om32', p=0)**2
w11m_32 = dip_case_a(1, 1, -0.5, 1.5, +1, 'Om32', p=0)**2
w11m_52 = dip_case_a(1, 1, -0.5, 2.5, +1, 'Om32', p=0)**2
w11p_32 = dip_case_a(1, 1, +0.5, 1.5, +1, 'Om32', p=0)**2
w11p_52 = dip_case_a(1, 1, +0.5, 2.5, +1, 'Om32', p=0)**2
w10m_32 = dip_case_a(1, 0, -0.5, 1.5, +1, 'Om32', p=0)**2
w10m_52 = dip_case_a(1, 0, -0.5, 2.5, +1, 'Om32', p=0)**2
assert abs(w00_32 - 1/3) < 1e-14
assert abs(w11m_32 - 8/25) < 1e-14 and abs(w11m_52 - 2/25) < 1e-14
assert abs(w11p_32 - 6/25) < 1e-14 and abs(w11p_52 - 4/25) < 1e-14
assert abs(w10m_32 - 1/25) < 1e-14 and abs(w10m_52 - 4/25) < 1e-14
# Parity selection rule: opposite parity vanishes identically
assert abs(dip_case_a(0, 0, +0.5, 1.5, +1, 'Om32', p=0)) < 1e-15
assert abs(dip_case_a(1, 1, -0.5, 1.5, -1, 'Om32', p=0)) < 1e-15
print(f"  Exact Honl-London weights (eps||B, Om'=3/2):")
print(f"    (0,0,+1/2):  J'=3/2^-: {w00_32:.6f} (1/3),  J'=5/2^-: 0         | sum = {w00_32:.6f}")
print(f"    (1,+1,-1/2): J'=3/2^+: {w11m_32:.6f} (8/25), J'=5/2^+: {w11m_52:.6f} (2/25) | sum = {w11m_32+w11m_52:.6f} (2/5)")
print(f"    (1,+1,+1/2): J'=3/2^+: {w11p_32:.6f} (6/25), J'=5/2^+: {w11p_52:.6f} (4/25) | sum = {w11p_32+w11p_52:.6f} (2/5)")
print(f"    (1, 0,-1/2): J'=3/2^+: {w10m_32:.6f} (1/25), J'=5/2^+: {w10m_52:.6f} (4/25) | sum = {w10m_32+w10m_52:.6f} (1/5)")

# 1D. Residue-ratio identity for an isolated Omega'=3/2 transition (Caldwell & Tarbutt 2020)
# For |N=0, mN=0, mS=+1/2>:
#   p=0:  sum_{J'} |d_0|^2 = 1/3  (= Res alpha^(0))
#   p=+1: sum_{J'} |d_+1|^2 = 1/2
#   p=-1: sum_{J'} |d_-1|^2 = 1/6
#   => alpha^(0) residue = (w_0 + w_+1 + w_-1)/3 = 1/3
#   => alpha^(1) residue = -(w_+1 - w_-1)/(2 * m_S) * (1/2)? Check:
#      Caldwell2020 Eq.(A32): alpha_1 = (1/2)*(beta_{perp,1/2} - beta_{perp,3/2})
#      For isolated Om'=3/2: beta_{perp,3/2} = +1 (in units of Res), beta_{perp,1/2} = 0 => Res(alpha^(1)) = -1/2!
#      Verify via lab-frame shift of mS=+1/2: sigma+ - sigma- = w_+1 - w_-1 = 1/2 - 1/6 = +1/3!
#      Wait: check Caldwell2020 Eq.(7): U_vec = (1/2) alpha_1 (i eps* x eps)_z * <S_z>/S?
#      In Caldwell2020: <0,0,+1/2| H_AC(sigma+) - H_AC(sigma-) |0,0,+1/2> proportional to -(2/3) alpha_1 (for S=1/2, mS=+1/2)!
#      Check: -(2/3) * (-1/2) = +1/3 = w_+1 - w_-1!! EXACT!!
w00_p1 = sum(dip_case_a(0, 0, +0.5, Jp, -1, 'Om32', p=+1)**2 for Jp in (1.5, 2.5))
w00_m1 = sum(dip_case_a(0, 0, +0.5, Jp, -1, 'Om32', p=-1)**2 for Jp in (1.5, 2.5))
assert abs(w00_p1 - 0.5) < 1e-14 and abs(w00_m1 - 1.0/6.0) < 1e-14
res_a0 = (w00_32 + w00_p1 + w00_m1) / 3.0       # +1/3
res_a1 = -1.5 * (w00_p1 - w00_m1)               # -1/2 (from -(2/3)*alpha_1 = w_+1 - w_-1)
res_a2 = -res_a0                                # -1/3 (since alpha_2 = (1/3)(2*a_par - a_p12 - a_p32))
assert abs(res_a0 - 1/3) < 1e-14 and abs(res_a1 - (-0.5)) < 1e-14 and abs(res_a1/res_a0 - (-1.5)) < 1e-14
print(f"  Isolated Om'=3/2 exact residue weights: Res(a0)={res_a0:+.4f}, Res(a1)={res_a1:+.4f}, Res(a2)={res_a2:+.4f}")
print(f"    => Exact ratio Res(a1)/Res(a0) = {res_a1/res_a0:+.4f} (-3/2), vs Fig. 8 double-counted ratio -3/4 (-0.7500) [PASS]")


# =============================================================================
# 2. GROUND-STATE HAMILTONIAN & TABLE 1 BENCHMARK (arXiv:2608.06138v2)
# =============================================================================
print("\n" + "=" * 78)
print("2. 137Ba19F X 2Sigma+(v=0) BENCHMARK & TABLE 1 REPRODUCTION (arXiv:2608.06138v2)")
print("=" * 78)

S = 0.5; IBa = 1.5; IF = 0.5
gS_X = 2.00197; gl_X = -0.00593; gr_X = -2.61e-5; gNF = 5.258; gNBa = 0.625
gS_free = 2.0023193
g_Om_Ap = 2.0 + gS_free * (-0.5)    # +0.998840
g_Om_A32 = 1.0 + gS_free * (+0.5)   # +2.001160
g_Om_A12 = 1.0 + gS_free * (-0.5)   # -0.001160

# Isotopic mass scaling mu(138BaF)/mu(137BaF)
m138 = 137.905247; m137 = 136.905827; m19 = 18.998403
rho2 = (m138 * (m137 + m19)) / (m137 * (m138 + m19))

# Kogel et al. (2025) Phys. Rev. A 112, 042807 Table II (converted cm^-1 -> MHz)
PARAMS_KOGEL = dict(
    B0=(0.2167210 - 0.5*0.0011651)*c_cm_MHz, D0=1.8462e-7*c_cm_MHz, gamma0=2.7014e-3*c_cm_MHz,
    bF_Ba=77.6681e-3*c_cm_MHz, c_Ba=2.5083e-3*c_cm_MHz, eq0Q_Ba=-4.7927e-3*c_cm_MHz,
    bF_F=2.1965e-3*c_cm_MHz, c_F=0.2437e-3*c_cm_MHz, CI_Ba=0.0, CI_F=0.0,
)
# Preston et al. (2026) Phys. Rev. A 113, 042801 Tables II-III (MHz)
PARAMS_PRESTON = dict(
    B0=6497.133423 - 0.5*34.929527 + 0.25*0.01599, D0=5.53500e-3 + 0.5*9.14e-6,
    gamma0=80.987072 - 0.5*0.0532, bF_Ba=2327.63, c_Ba=75.1979, eq0Q_Ba=-143.680,
    bF_F=65.8494, c_F=7.3054, CI_Ba=1.70e-3, CI_F=26.13e-3,
)

def build_gs_ham(mF, Nmax, P):
    basis = []
    for N in range(Nmax + 1):
        for mN in range(-N, N + 1):
            for mS in (-0.5, 0.5):
                for mBa in (-1.5, -0.5, 0.5, 1.5):
                    mF2 = mF - mN - mS - mBa
                    if abs(mF2) <= 0.5 + 1e-9 and abs(2*mF2 - round(2*mF2)) < 1e-6:
                        basis.append((N, mN, mS, mBa, mF2))
    n = len(basis)
    H0 = np.zeros((n, n))
    HZ = np.zeros((n, n))
    for i, (Np, mNp, mSp, mBap, mFp) in enumerate(basis):
        for j in range(i, n):
            N, mN, mS, mBa, mF2 = basis[j]
            dN = abs(Np - N)
            if dN > 2 or (dN % 2 != 0):
                continue
            v0 = 0.0; vZ = 0.0
            if i == j:
                v0 += P["B0"]*N*(N+1) - P["D0"]*(N*(N+1))**2
                vZ += (gS_X*muB_MHz_G*mS - gr_X*muB_MHz_G*mN
                       - gNBa*muN_MHz_G*mBa - gNF*muN_MHz_G*mF2)
            if Np == N and mBap == mBa and mFp == mF2:
                for q in (-1, 0, 1):
                    v0 += P["gamma0"]*((-1)**q)*vec_me(N, mNp, mN, q)*vec_me(S, mSp, mS, -q)
            if Np == N and mNp == mN and mFp == mF2:
                for q in (-1, 0, 1):
                    v0 += P["bF_Ba"]*((-1)**q)*vec_me(IBa, mBap, mBa, q)*vec_me(S, mSp, mS, -q)
            if mFp == mF2:
                for Q in (-2, -1, 0, 1, 2):
                    ck = Ck_me(Np, mNp, N, mN, 2, Q)
                    if ck != 0.0:
                        v0 += P["c_Ba"]*np.sqrt(2.0/3.0)*((-1)**Q)*ck*T2_AB(IBa, mBap, mBa, S, mSp, mS, -Q)
                        if mSp == mS:
                            v0 += P["eq0Q_Ba"]*(np.sqrt(6.0)/(4.0*IBa*(2*IBa-1)))*((-1)**Q)*ck*T2_JJ(IBa, mBap, mBa, -Q)
            if Np == N and mNp == mN and mBap == mBa:
                for q in (-1, 0, 1):
                    v0 += P["bF_F"]*((-1)**q)*vec_me(IF, mFp, mF2, q)*vec_me(S, mSp, mS, -q)
            if mBap == mBa:
                for Q in (-2, -1, 0, 1, 2):
                    ck = Ck_me(Np, mNp, N, mN, 2, Q)
                    if ck != 0.0:
                        v0 += P["c_F"]*np.sqrt(2.0/3.0)*((-1)**Q)*ck*T2_AB(IF, mFp, mF2, S, mSp, mS, -Q)
            if P["CI_Ba"] != 0.0 and Np == N and mSp == mS and mFp == mF2:
                for q in (-1, 0, 1):
                    v0 += P["CI_Ba"]*((-1)**q)*vec_me(IBa, mBap, mBa, q)*vec_me(N, mNp, mN, -q)
            if P["CI_F"] != 0.0 and Np == N and mSp == mS and mBap == mBa:
                for q in (-1, 0, 1):
                    v0 += P["CI_F"]*((-1)**q)*vec_me(IF, mFp, mF2, q)*vec_me(N, mNp, mN, -q)
            if mBap == mBa and mFp == mF2:
                gl_me = (2.0/3.0)*mS if (Np == N and mNp == mN and mSp == mS) else 0.0
                for p in (-1, 0, 1):
                    c2 = Ck_me(Np, mNp, N, mN, 2, p)
                    if c2 != 0.0:
                        gl_me -= 5.0*np.sqrt(2.0/15.0)*w3j(1, 1, 2, 0, p, -p)*c2*vec_me(S, mSp, mS, -p)
                vZ += gl_X * muB_MHz_G * gl_me
            H0[i, j] = H0[j, i] = v0
            HZ[i, j] = HZ[j, i] = vZ
    return basis, H0, HZ

def solve_crossing(mF, target_p, target_m, P, Nmax=4, Blo=3100.0, Bhi=3400.0, calc_observables=True):
    basis, H0, HZ = build_gs_ham(mF, Nmax, P)
    even_idx = [i for i, b in enumerate(basis) if b[0] % 2 == 0]
    odd_idx  = [i for i, b in enumerate(basis) if b[0] % 2 == 1]
    ip = even_idx.index(basis.index(target_p))
    im = odd_idx.index(basis.index(target_m))
    H0e, HZe = H0[np.ix_(even_idx, even_idx)], HZ[np.ix_(even_idx, even_idx)]
    H0o, HZo = H0[np.ix_(odd_idx, odd_idx)],   HZ[np.ix_(odd_idx, odd_idx)]
    def eval_B(B):
        ee, ve = np.linalg.eigh(H0e + B*HZe)
        eo, vo = np.linalg.eigh(H0o + B*HZo)
        ke = np.argmax(np.abs(ve[ip, :]))
        ko = np.argmax(np.abs(vo[im, :]))
        vp = np.zeros(len(basis)); vp[even_idx] = ve[:, ke]
        vm = np.zeros(len(basis)); vm[odd_idx]  = vo[:, ko]
        if vp[basis.index(target_p)] < 0: vp = -vp
        if vm[basis.index(target_m)] < 0: vm = -vm
        return ee[ke], eo[ko], vp, vm
    lo, hi = Blo, Bhi
    for _ in range(60):
        mid = 0.5*(lo + hi)
        ep, em, _, _ = eval_B(mid)
        if ep < em: lo = mid
        else: hi = mid
    Bc = 0.5*(lo + hi)
    Ep, Em, vp, vm = eval_B(Bc)
    assert abs(Ep - Em) < 1e-7
    Cval = np.nan; dval = np.nan
    if calc_observables:
        d_me = 0.0; C_me = 0.0j
        for i, (Np, mNp, mSp, mBap, mFp) in enumerate(basis):
            if abs(vm[i]) < 1e-12: continue
            for j, (N, mN, mS, mBa, mF2) in enumerate(basis):
                if abs(vp[j]) < 1e-12: continue
                if mSp == mS and mBap == mBa and mFp == mF2:
                    d_me += vm[i]*vp[j]*Ck_me(Np, mNp, N, mN, 1, 0)
                if mFp == mF2:
                    for p in (-1, 0, 1):
                        iba = vec_me(IBa, mBap, mBa, -p)
                        if iba == 0.0: continue
                        sxn = 0.0j
                        for q in (-1, 0, 1):
                            r = p - q
                            if abs(r) > 1: continue
                            sxn += (-1j*np.sqrt(2.0))*(((-1)**p)*np.sqrt(3.0)*w3j(1, 1, 1, q, r, -p))*vec_me(S, mSp, mS, q)*Ck_me(Np, mNp, N, mN, 1, r)
                        C_me += vm[i]*vp[j]*((-1)**p)*sxn*iba/IBa
        Cval = abs(C_me)
        dval = abs(d_me) * 3.17 * Debye_kHz_Vcm
    return Bc, Ep, vp, vm, basis, H0, HZ, eval_B, Cval, dval

Bc_list = []
for Nmax in (2, 4, 6):
    Bc_n, Ep_n, vp_n, vm_n, bas_n, H0_n, HZ_n, evalB_n, C_n, d_n = solve_crossing(
        2.5, (0,0,0.5,1.5,0.5), (1,1,-0.5,1.5,0.5), PARAMS_KOGEL, Nmax=Nmax
    )
    Bc_list.append(Bc_n)
    wp_n = vp_n[bas_n.index((0,0,0.5,1.5,0.5))]**2
    wm_n = vm_n[bas_n.index((1,1,-0.5,1.5,0.5))]**2
    print(f"  Kogel  Nmax={Nmax}: Bc={Bc_n:.5f} G, E={Ep_n:.3f} MHz, w+={wp_n*100:.4f}%, w-={wm_n*100:.4f}%, |C~|={C_n:.5f}, |d|/h={d_n:.4f} kHz/(V/cm)")
assert abs(Bc_list[1] - Bc_list[2]) < 1e-6, "Nmax=4 to Nmax=6 failed to converge!"
assert abs(Bc_list[2] - 3241.45) < 0.05, "Failed to reproduce Table 1 crossing 3241.5 G!"
assert abs(C_n - 0.442) < 0.001 and abs(d_n - 1.727) < 0.001

# Keep Nmax=6 converged benchmark states (and print dominant components of psi+, psi-)
Bc, Ep, vp, vm, basis, H0, HZ, eval_B, Cval, dval = Bc_n, Ep_n, vp_n, vm_n, bas_n, H0_n, HZ_n, evalB_n, C_n, d_n
print("  Dominant components of |psi+> and |psi-> at Bc = 3241.447 G (weight > 1e-6):")
for lbl, vec in [("|psi+>", vp), ("|psi->", vm)]:
    comps = sorted([(vec[i]**2, vec[i], basis[i]) for i in range(len(basis)) if vec[i]**2 > 1e-6], reverse=True)
    for wt, amp, st in comps:
        print(f"    {lbl}: {st}  amp={amp:+.6f}  weight={wt*100:8.4f}%")

# Check b vs b_F notation audit (Eq. 1 of arXiv:2608.06138v2)
PARAMS_KOGEL_b = dict(PARAMS_KOGEL)
PARAMS_KOGEL_b["bF_Ba"] -= PARAMS_KOGEL["c_Ba"]/3.0
PARAMS_KOGEL_b["bF_F"]  -= PARAMS_KOGEL["c_F"]/3.0
Bc_b, *_ = solve_crossing(2.5, (0,0,0.5,1.5,0.5), (1,1,-0.5,1.5,0.5), PARAMS_KOGEL_b, Nmax=4, calc_observables=False)
print(f"  Eq.(1) notation audit: using b = b_F - c/3 shifts crossing to {Bc_b:.2f} G (+{Bc_b-Bc:.2f} G) => Table 1 uses b_F.")

# Preston et al. (2026) global FTMW fit constants
Bc_P, Ep_P, vp_P, vm_P, bas_P, _, _, _, C_P, d_P = solve_crossing(
    2.5, (0,0,0.5,1.5,0.5), (1,1,-0.5,1.5,0.5), PARAMS_PRESTON, Nmax=4
)
print(f"  Preston2026 Nmax=4: Bc={Bc_P:.5f} G, w-={vm_P[bas_P.index((1,1,-0.5,1.5,0.5))]**2*100:.4f}%, |C~|={C_P:.5f}, |d|/h={d_P:.4f} kHz/(V/cm)")

# Additional Table 1 checks (m_F = 3/2 rows)
for tp, tm, blo, bhi, ref in [
    ((0,0,0.5,0.5,0.5),  (1,0,-0.5,1.5,0.5),  3500.0, 3600.0, "3547.6 G, 97.5%/97.5%, |C~|=0.330, |d|/h=1.905"),
    ((0,0,0.5,1.5,-0.5), (1,1,-0.5,1.5,-0.5), 3200.0, 3300.0, "3264.8 G, 100.0%/97.1%, |C~|=0.442, |d|/h=1.833"),
]:
    bc3, ep3, vp3, vm3, b3, _, _, _, c3, d3 = solve_crossing(1.5, tp, tm, PARAMS_KOGEL, Nmax=4, Blo=blo, Bhi=bhi)
    print(f"  Table 1 mF=3/2: Bc={bc3:.2f} G, w+={vp3[b3.index(tp)]**2*100:.1f}%, w-={vm3[b3.index(tm)]**2*100:.1f}%, |C~|={c3:.3f}, |d|/h={d3:.3f}  [Paper: {ref}]")
    if tp == (0,0,0.5,0.5,0.5):
        Bc_mF32, Ep_mF32, vp_mF32, vm_mF32, bas_mF32 = bc3, ep3, vp3, vm3, b3
assert abs(Bc_mF32 - 3547.55) < 0.1


# =============================================================================
# 3. EXCITED-STATE HAMILTONIANS, ELECTRONIC CALIBRATION & DOORWAY TRANSITIONS
# =============================================================================
print("\n" + "=" * 78)
print("3. EXCITED-STATE SPECTROSCOPY, SCHELLENBERG2026 CALIBRATION & DOORWAY LINES")
print("=" * 78)

# Excited-state rotational/Lambda-doubling/spin-rotation constants for 137Ba19F (MHz)
B_Ap_0    = (0.20975 - 0.5*0.00113) * rho2 * c_cm_MHz   # 6276.8 MHz (Barrow1988/Hao2019)
B_A_0     = 0.2117414 * rho2 * c_cm_MHz                 # 6353.5 MHz (Mooij2025/Kogel2025)
p_A_0     = -0.257310 * rho2 * c_cm_MHz                 # -7720.8 MHz (Mooij2025)
B_B_0     = (0.20784 - 0.5*0.0011) * rho2 * c_cm_MHz    # 6219.9 MHz (Barrow1988/Hao2019)
gamma_B_0 = -0.268 * c_cm_MHz                           # Effantin1990/NIST WebBook

# FCFs (Hao2019 X2C-FSCC, v'=0..3), experimental TDMs (Aggarwal2019, Berg1993) & Hao2019 M_Ap
FCF_Ap  = [0.9007, 0.09333, 0.005678, 0.0002597]
FCF_A12 = [0.9601, 0.03923, 0.0006894, 3.405e-6]
FCF_A32 = [0.9640, 0.03554, 0.0005060, 9.061e-7]
FCF_B   = [0.7995, 0.1760,  0.02221,   0.002105]
M_A12_exp = 2.345; M_A32_exp = 2.364; M_B_exp = 2.085; M_Ap_nom = 0.272
Gam_Ap  = 1.0 / 5289e-9     # Hao2019 (2*pi*30.09 kHz)
Gam_A12 = 1.0 / 57.1e-9     # Aggarwal2019
Gam_A32 = 1.0 / 47.9e-9     # Aggarwal2019
Gam_B   = 1.0 / 41.7e-9     # Berg1993

def vib_origins(T00, we, wexe, nv=4):
    return [T00 + we*v - wexe*v*(v+1) for v in range(nv)]

nu_Ap_T00 = vib_origins(10717.75, 436.9, 1.833, 4)   # T_00 from Barrow1988 T_e=10734 + ZPE diff
nu_Ap_Te  = vib_origins(10734.00, 436.9, 1.833, 4)   # T_e used in arXiv:2608.06138v2 Fig. 8
nu_A12    = vib_origins(11630.06, 438.15, 1.873, 4)  # Kogel2025 / Mooij2025
nu_A32    = vib_origins(12262.34, 438.15, 1.873, 4)  # Kogel2025 / Mooij2025
nu_B      = vib_origins(14040.163, 424.7, 1.852, 4)  # Effantin1990 / Mooij2025 / NIST

# Verify higher-state static + 1064 nm calibration against Schellenberg et al. (2026) Table I
def band_pol_cm(w_cm, nus, fcfs, M):
    return sum(M**2 * f * (Eh_cm/(nu - w_cm) + Eh_cm/(nu + w_cm)) for nu, f in zip(nus, fcfs))

apar_B_0  = band_pol_cm(0.0, nu_B, FCF_B, M_B_exp)
aperp_AB_0 = 0.5*(band_pol_cm(0.0, nu_A12, FCF_A12, M_A12_exp)
                + band_pol_cm(0.0, nu_A32, FCF_A32, M_A32_exp)
                + band_pol_cm(0.0, nu_Ap_T00, FCF_Ap, M_Ap_nom))
apar_hi_0  = 169.82 - apar_B_0     # 34.82 a.u. (exact Schellenberg X2C-FSCC static 169.82(77))
aperp_hi_0 = 277.80 - aperp_AB_0   # 72.76 a.u. (exact Schellenberg X2C-FSCC static 277.8(1.4))

# BG-1 (Nominal): exact Schellenberg static + NIST WebBook physical D^2Sigma+ (24176.54) & C^2Pi (20091.4) poles
def hi_states_BG1(lams):
    w = 1e7 / lams
    return (apar_hi_0 * (24176.54**2 / (24176.54**2 - w**2)),
            aperp_hi_0 * (20091.4**2 / (20091.4**2 - w**2)))

# BG-2 (Sensitivity bracket): matches BOTH Schellenberg static (169.82, 277.80) AND scalar LR-CCSD 1064 nm (288, 671)
w1064 = 1e7 / 1064.0
apar_B_1064 = band_pol_cm(w1064, nu_B, FCF_B, M_B_exp)
aperp_AB_1064 = 0.5*(band_pol_cm(w1064, nu_A12, FCF_A12, M_A12_exp)
                   + band_pol_cm(w1064, nu_A32, FCF_A32, M_A32_exp)
                   + band_pol_cm(w1064, nu_Ap_T00, FCF_Ap, M_Ap_nom))
nu_par_BG2  = w1064 / np.sqrt(1.0 - apar_hi_0 / (288.0 - apar_B_1064))
nu_perp_BG2 = w1064 / np.sqrt(1.0 - aperp_hi_0 / (671.0 - aperp_AB_1064))

def hi_states_BG2(lams):
    w = 1e7 / lams
    return (apar_hi_0 * (nu_par_BG2**2 / (nu_par_BG2**2 - w**2)),
            aperp_hi_0 * (nu_perp_BG2**2 / (nu_perp_BG2**2 - w**2)))

bg1_1064 = hi_states_BG1(np.array([1064.0]))
bg2_1064 = hi_states_BG2(np.array([1064.0]))
assert abs((apar_B_0 + apar_hi_0) - 169.82) < 1e-10
assert abs((aperp_AB_0 + aperp_hi_0) - 277.80) < 1e-10
assert abs((apar_B_1064 + bg2_1064[0][0]) - 288.0) < 1e-10
assert abs((aperp_AB_1064 + bg2_1064[1][0]) - 671.0) < 1e-10
print(f"  Static A+A'+B: par={apar_B_0:.2f}, perp={aperp_AB_0:.2f} a.u. => hi residual: par={apar_hi_0:.2f}, perp={aperp_hi_0:.2f} a.u.")
print(f"  1064 nm +BG-1 (NIST D=24176.5, C=20091.4 cm^-1): par={apar_B_1064+bg1_1064[0][0]:.2f}, perp={aperp_AB_1064+bg1_1064[1][0]:.2f} a.u.")
print(f"  1064 nm +BG-2 (eff poles {nu_par_BG2:.0f}, {nu_perp_BG2:.0f} cm^-1): par={apar_B_1064+bg2_1064[0][0]:.2f}, perp={aperp_AB_1064+bg2_1064[1][0]:.2f} a.u. [Schellenberg2026: 288, 671]")

def build_exc_no_hf(kind, B_rot_MHz, g_Om, B_field, mJp, mBa, mF2, P_exc,
                    p_LD_MHz=0.0, gamma_SR_MHz=0.0, LD_Delta_MHz=0.0,
                    Jmax=6.5, include_zeeman=True, include_rot=True,
                    include_Delta52=False):
    if include_Delta52 and kind == 'Om32':
        ebasis = [(Om_abs, J) for Om_abs in (1.5, 2.5)
                  for J in np.arange(Om_abs, Jmax + 0.1, 1.0) if J >= abs(mJp) - 1e-9]
        n = len(ebasis)
        H = np.zeros((n, n))
        g_Om_52 = 2.0 + gS_free * (+0.5)
        A_SO_MHz = 411.0 * c_cm_MHz
        B_52_MHz = (0.21044 - 0.5*0.00113) * rho2 * c_cm_MHz
        for a, (Oa, Ja) in enumerate(ebasis):
            for b in range(a, n):
                Ob, Jb = ebasis[b]
                val = 0.0
                if a == b:
                    if Oa == 1.5:
                        val += B_rot_MHz*(Ja*(Ja+1) - 2.25) + 0.5*LD_Delta_MHz*P_exc
                    else:
                        val += A_SO_MHz + B_52_MHz*(Ja*(Ja+1) - 6.25)
                    if include_zeeman:
                        val += -gNBa*muN_MHz_G*B_field*mBa - gNF*muN_MHz_G*B_field*mF2 - gr_X*muB_MHz_G*B_field*mJp
                if Oa == Ob and include_zeeman:
                    gO = g_Om if Oa == 1.5 else g_Om_52
                    val += gO * muB_MHz_G * B_field * D1_me(Ja, Oa, mJp, Jb, Ob, mJp, 0, 0)
                elif Oa != Ob:
                    if Ja == Jb:
                        val += -B_rot_MHz * np.sqrt(max(0.0, Ja*(Ja+1) - 3.75))
                    if include_zeeman:
                        val += gS_free * muB_MHz_G * B_field * (-1.0/np.sqrt(2.0)) * D1_me(Jb, 2.5, mJp, Ja, 1.5, mJp, 0, +1)
                H[a, b] = H[b, a] = val
        evals, evecs = np.linalg.eigh(H)
        return ebasis, evals, evecs

    Jmin = 1.5 if kind == 'Om32' else 0.5
    Jlist = [J for J in np.arange(Jmin, Jmax + 0.1, 1.0) if J >= abs(mJp) - 1e-9]
    n = len(Jlist)
    H = np.zeros((n, n))
    Om_abs = 1.5 if kind == 'Om32' else 0.5
    for a, Jp in enumerate(Jlist):
        for b, J in enumerate(Jlist):
            if a == b:
                if include_rot:
                    if kind == 'Sig':
                        if ((-1)**int(round(J - 0.5))) == P_exc:
                            Np = int(round(J - 0.5)); ns_val = 0.5*Np
                        else:
                            Np = int(round(J + 0.5)); ns_val = -0.5*(Np + 1)
                        H[a, b] += B_rot_MHz*Np*(Np+1) + gamma_SR_MHz*ns_val
                    else:
                        H[a, b] += B_rot_MHz*(J*(J+1) - Om_abs**2)
                        if kind == 'Pi12' and p_LD_MHz != 0.0:
                            H[a, b] += -0.5*p_LD_MHz*P_exc*((-1)**int(round(J - 0.5)))*(J + 0.5)
                        if kind == 'Om32' and LD_Delta_MHz != 0.0:
                            H[a, b] += 0.5*LD_Delta_MHz*P_exc
                if include_zeeman:
                    H[a, b] += -gNBa*muN_MHz_G*B_field*mBa - gNF*muN_MHz_G*B_field*mF2 - gr_X*muB_MHz_G*B_field*mJp
            if include_zeeman:
                if kind == 'Sig':
                    Na = int(round(Jp - 0.5)) if ((-1)**int(round(Jp - 0.5))) == P_exc else int(round(Jp + 0.5))
                    Nb = int(round(J  - 0.5)) if ((-1)**int(round(J  - 0.5))) == P_exc else int(round(J  + 0.5))
                    if Na == Nb:
                        sz = sum(cg(Na, mJp-mSl, 0.5, mSl, Jp, mJp)*cg(Nb, mJp-mSl, 0.5, mSl, J, mJp)*mSl
                                 for mSl in (-0.5, 0.5) if abs(mJp - mSl) <= Na + 1e-9)
                        H[a, b] += gS_free*muB_MHz_G*B_field*sz
                else:
                    H[a, b] += g_Om*muB_MHz_G*B_field*D1_me(Jp, Om_abs, mJp, J, Om_abs, mJp, 0, 0)
    evals, evecs = np.linalg.eigh(H)
    return Jlist, evals, evecs

def precompute_lines(vec, bas, E_g_MHz, kind, B_rot_MHz, g_Om, B_field,
                     p_LD_MHz=0.0, gamma_SR_MHz=0.0, LD_Delta_MHz=0.0,
                     p_pol=0, Jmax=6.5, include_zeeman=True, include_rot=True,
                     LU_ratio=0.0, include_Delta52=False, return_meta=False):
    groups = {}
    for i, amp in enumerate(vec):
        if abs(amp) < 1e-13: continue
        N, mN, mS, mBa, mF2 = bas[i]
        mJp = mN + mS + p_pol
        P_exc = -((-1)**N)
        groups.setdefault((mJp, mBa, mF2, P_exc), []).append((N, mN, mS, amp))
    lines = []
    meta = []
    for (mJp, mBa, mF2, P_exc), comps in groups.items():
        eb, evals, evecs = build_exc_no_hf(
            kind, B_rot_MHz, g_Om, B_field, mJp, mBa, mF2, P_exc,
            p_LD_MHz=p_LD_MHz, gamma_SR_MHz=gamma_SR_MHz, LD_Delta_MHz=LD_Delta_MHz,
            Jmax=Jmax, include_zeeman=include_zeeman, include_rot=include_rot,
            include_Delta52=include_Delta52
        )
        d_bare = np.zeros(len(eb))
        for idx_e, item in enumerate(eb):
            if include_Delta52 and kind == 'Om32':
                Om_abs, Jp = item
                if Om_abs != 1.5: continue
            else:
                Jp = item
            lu_fac = 1.0 + LU_ratio * np.sqrt(max(0.0, Jp*(Jp+1) - 0.75))
            for N, mN, mS, amp in comps:
                d_bare[idx_e] += amp * dip_case_a(N, mN, mS, Jp, P_exc, kind, p=p_pol) * lu_fac
        d_eig = evecs.T @ d_bare
        for k, E_rel in enumerate(evals):
            w = d_eig[k]**2
            if w > 1e-14:
                lines.append((E_rel - E_g_MHz, w))
                if return_meta:
                    dom_J = eb[np.argmax(np.abs(evecs[:, k]))]
                    meta.append((E_rel - E_g_MHz, w, dom_J, mJp, P_exc))
    return (lines, meta) if return_meta else lines

def precompute_Ap_hf_lines(vec, bas, E_g_MHz, B_field, B_rot_MHz, h32_Ba_MHz, eq0Q_Ba_MHz,
                           g_Om=g_Om_Ap, LD_Delta_MHz=0.0, p_pol=0, Jmax=5.5):
    groups = {}
    for i, amp in enumerate(vec):
        if abs(amp) < 1e-13: continue
        N, mN, mS, mBa, mF2 = bas[i]
        mFp = mN + mS + mBa + mF2 + p_pol
        P_exc = -((-1)**N)
        groups.setdefault((mFp, mF2, P_exc), []).append((N, mN, mS, mBa, amp))
    lines = []
    for (mFp, mF2, P_exc), comps in groups.items():
        ebasis = [(J, mFp - mBa - mF2, mBa)
                  for J in np.arange(1.5, Jmax + 0.1, 1.0)
                  for mBa in (-1.5, -0.5, 0.5, 1.5)
                  if abs(mFp - mBa - mF2) <= J + 1e-9]
        n = len(ebasis)
        H = np.zeros((n, n))
        for a, (Jp, mJp, mBap) in enumerate(ebasis):
            for b in range(a, n):
                J, mJ, mBa = ebasis[b]
                val = 0.0
                if a == b:
                    val += B_rot_MHz*(J*(J+1) - 2.25) + 0.5*LD_Delta_MHz*P_exc
                    val += -gNBa*muN_MHz_G*B_field*mBa - gNF*muN_MHz_G*B_field*mF2 - gr_X*muB_MHz_G*B_field*mJ
                if mBap == mBa and mJp == mJ:
                    val += g_Om*muB_MHz_G*B_field*D1_me(Jp, 1.5, mJp, J, 1.5, mJ, 0, 0)
                if h32_Ba_MHz != 0.0:
                    pv = int(round(mJp - mJ))
                    if abs(pv) <= 1:
                        val += h32_Ba_MHz*((-1)**pv)*D1_me(Jp, 1.5, mJp, J, 1.5, mJ, pv, 0)*vec_me(IBa, mBap, mBa, -pv)
                if eq0Q_Ba_MHz != 0.0:
                    Pv = int(round(mJp - mJ))
                    if abs(Pv) <= 2:
                        val += eq0Q_Ba_MHz*(np.sqrt(6.0)/(4.0*IBa*(2*IBa-1)))*((-1)**Pv)*D2_me(Jp, 1.5, mJp, J, 1.5, mJ, Pv, 0)*T2_JJ(IBa, mBap, mBa, -Pv)
                H[a, b] = H[b, a] = val
        evals, evecs = np.linalg.eigh(H)
        d_bare = np.zeros(n)
        for idx_e, (Jp, mJp, mBa_e) in enumerate(ebasis):
            for N, mN, mS, mBa_g, amp in comps:
                if mBa_g == mBa_e and abs((mN + mS + p_pol) - mJp) < 1e-9:
                    d_bare[idx_e] += amp * dip_case_a(N, mN, mS, Jp, P_exc, 'Om32', p=p_pol)
        d_eig = evecs.T @ d_bare
        for k, E_rel in enumerate(evals):
            w = d_eig[k]**2
            if w > 1e-14:
                lines.append((E_rel - E_g_MHz, w))
    return lines

def sum_lines_pol(lams_nm, lines, vib_nu_cm, fcfs, M_au, mult=1.0):
    w_MHz = (1e7 / lams_nm) * c_cm_MHz
    out = np.zeros_like(lams_nm, dtype=float)
    for nu_cm, fcf in zip(vib_nu_cm, fcfs):
        E0 = nu_cm * c_cm_MHz
        pref = M_au**2 * fcf * mult
        for dE_rel, wt in lines:
            dE = E0 + dE_rel
            out += pref * wt * (Eh_MHz/(dE - w_MHz) + Eh_MHz/(dE + w_MHz))
    return out

def sum_lines_scat(lam_nm, lines, vib_nu_cm, fcfs, M_au, Gamma_tot_s, mult=1.0):
    w_MHz = (1e7 / lam_nm) * c_cm_MHz
    pref_base = (1e4 * (e_chg * a0)**2) / (2.0 * eps0 * c * hbar**2) / (2.0 * np.pi * 1e6)**2
    R_per_Wcm2 = 0.0
    for nu_cm, fcf in zip(vib_nu_cm, fcfs):
        E0 = nu_cm * c_cm_MHz
        for dE_rel, wt in lines:
            dE = E0 + dE_rel
            d2 = M_au**2 * fcf * wt * mult
            R_per_Wcm2 += pref_base * Gamma_tot_s * d2 * ((w_MHz / dE)**3) * (1.0/(dE - w_MHz)**2 + 1.0/(dE + w_MHz)**2)
    return R_per_Wcm2

def find_roots(eval_pair_fn, lam_lo, lam_hi, n_grid=5000):
    lams = np.linspace(lam_lo, lam_hi, n_grid)
    with np.errstate(divide='ignore', invalid='ignore'):
        ap, am = eval_pair_fn(lams)
    diff = ap - am
    roots = []
    for k in range(len(lams) - 1):
        if not (np.isfinite(diff[k]) and np.isfinite(diff[k+1])):
            continue
        if diff[k]*diff[k+1] <= 0 and abs(diff[k] - diff[k+1]) < 400.0:
            a, b = lams[k], lams[k+1]
            fa = diff[k]
            for _ in range(55):
                m = 0.5*(a + b)
                with np.errstate(divide='ignore', invalid='ignore'):
                    apm, amm = eval_pair_fn(np.array([m]))
                    fm = (apm - amm)[0]
                if not np.isfinite(fm):
                    break
                if fa * fm <= 0: b = m
                else: a = m; fa = fm
            lm = 0.5*(a + b)
            with np.errstate(divide='ignore', invalid='ignore'):
                apm, amm = eval_pair_fn(np.array([lm]))
                fm_final = (apm - amm)[0]
            # Reject poles (bisection converges to vertical asymptotes where |fm| is huge)
            if not (np.isfinite(fm_final) and abs(fm_final) < 1e-2):
                continue
            dl = 1e-6
            with np.errstate(divide='ignore', invalid='ignore'):
                ap1, am1 = eval_pair_fn(np.array([lm - dl]))
                ap2, am2 = eval_pair_fn(np.array([lm + dl]))
                dnu_MHz = (1e7/(lm + dl) - 1e7/(lm - dl)) * c_cm_MHz
                slope = ((ap2 - am2)[0] - (ap1 - am1)[0]) / dnu_MHz
            if np.isfinite(slope):
                roots.append((lm, apm[0], slope))
    return roots

# Precompute benchmark transition lists at Bc (Nmax=6 eigenstates)
lines_Ap_p, meta_Ap_p = precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, return_meta=True)
lines_Ap_m, meta_Ap_m = precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, return_meta=True)
lines_Ap_p_noZ = precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_zeeman=False)
lines_Ap_m_noZ = precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_zeeman=False)
lines_Ap_p_noR = precompute_lines(vp, basis, 0.0, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_zeeman=False, include_rot=False)
lines_Ap_m_noR = precompute_lines(vm, basis, 0.0, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_zeeman=False, include_rot=False)

lines_A12_p = precompute_lines(vp, basis, Ep, 'Pi12', B_A_0, g_Om_A12, Bc, p_LD_MHz=p_A_0)
lines_A12_m = precompute_lines(vm, basis, Ep, 'Pi12', B_A_0, g_Om_A12, Bc, p_LD_MHz=p_A_0)
lines_A32_p = precompute_lines(vp, basis, Ep, 'Om32', B_A_0, g_Om_A32, Bc)
lines_A32_m = precompute_lines(vm, basis, Ep, 'Om32', B_A_0, g_Om_A32, Bc)
lines_B_p   = precompute_lines(vp, basis, Ep, 'Sig',  B_B_0, 0.0,      Bc, gamma_SR_MHz=gamma_B_0)
lines_B_m   = precompute_lines(vm, basis, Ep, 'Sig',  B_B_0, 0.0,      Bc, gamma_SR_MHz=gamma_B_0)

wp_par = sum(w for _, w in lines_B_p); wp_p1 = sum(w for _, w in lines_A12_p); wp_p3 = sum(w for _, w in lines_A32_p)
wm_par = sum(w for _, w in lines_B_m); wm_p1 = sum(w for _, w in lines_A12_m); wm_p3 = sum(w for _, w in lines_A32_m)
assert abs(wp_par + wp_p1 + wp_p3 - 1.0) < 1e-12
assert abs(wm_par + wm_p1 + wm_p3 - 1.0) < 1e-12

# Verify A' hyperfine(0,0) reproduces no-HF identically
lines_Ap_m_hf0 = precompute_Ap_hf_lines(vm, basis, Ep, Bc, B_Ap_0, 0.0, 0.0, Jmax=5.5)
s_nohf = sum(w/(1e5 + dE) for dE, w in lines_Ap_m)
s_hf0  = sum(w/(1e5 + dE) for dE, w in lines_Ap_m_hf0)
assert abs(s_nohf - s_hf0) < 1e-12
print(f"  Self-check A' hyperfine(0,0) vs no-HF: diff = {abs(s_nohf - s_hf0):.2e} [PASS]")

print("  Exact A'^2Delta_3/2 (v'=0) doorway transitions at Bc = 3241.447 G (weight > 1e-4):")
for lbl, meta in [("|psi+>", meta_Ap_p), ("|psi->", meta_Ap_m)]:
    for dE_MHz, wt, Jdom, mJp, Pexc in sorted(meta, key=lambda x: x[0]):
        if wt > 1e-4:
            print(f"    {lbl} -> J'~{Jdom:.1f}{' +' if Pexc>0 else ' -'}, mJ'={mJp:+.1f}: dE_rel = {dE_MHz/1e3:+8.4f} GHz, weight = {wt:.6f}")

# Check rot-resolved vs closure contribution of A^2Pi_1/2, A^2Pi_3/2, B^2Sigma+ at 932.2 nm
l_chk = np.array([932.2])
print("  Off-resonant background rotational corrections at 932.2 nm:")
for name, lp, lm, wp, wm, nu_v, fcf, M in [
    ("A^2Pi_1/2", lines_A12_p, lines_A12_m, wp_p1,  wm_p1,  nu_A12, FCF_A12, M_A12_exp),
    ("A^2Pi_3/2", lines_A32_p, lines_A32_m, wp_p3,  wm_p3,  nu_A32, FCF_A32, M_A32_exp),
    ("B^2Sigma+", lines_B_p,   lines_B_m,   wp_par, wm_par, nu_B,   FCF_B,   M_B_exp),
]:
    ap_r = sum_lines_pol(l_chk, lp, nu_v, fcf, M)[0]
    am_r = sum_lines_pol(l_chk, lm, nu_v, fcf, M)[0]
    ap_c = sum_lines_pol(l_chk, [(0.0, wp)], nu_v, fcf, M)[0]
    am_c = sum_lines_pol(l_chk, [(0.0, wm)], nu_v, fcf, M)[0]
    print(f"    {name:10s}: d_alpha(rot)={ap_r-am_r:+9.4f}, d_alpha(closure)={ap_c-am_c:+9.4f}, rot_corr={(ap_r-am_r)-(ap_c-am_c):+.4f} a.u.")


# =============================================================================
# 4. THREE-TIER ABLATION LADDER, ANALYTIC FORMULA & SCATTERING RATES
# =============================================================================
print("\n" + "=" * 78)
print("4. ABLATION LADDER (MODELS I, II, III), QUADRATIC FORMULA & SCATTERING RATES")
print("=" * 78)

nu_A12_f8 = [11630.2, 12065.7]
nu_A32_f8 = [12262.6, 12699.3]
nu_B_f8   = [14040.6]

# Verify Model I pure_no_rot reproduces ALL THREE Fig. 8 zero crossings (a2=0, a0=0, a1=0)
l_scan_f8 = np.linspace(929.5, 934.5, 5000)
def f8_spherical_tensors(lams):
    apar = sum_lines_pol(lams, [(0.0, 1.0)], nu_B_f8, [0.7995], 2.10)
    ap12 = sum_lines_pol(lams, [(0.0, 1.0)], nu_A12_f8, FCF_A12[:2], 2.58)
    ap32 = sum_lines_pol(lams, [(0.0, 1.0)], nu_A32_f8, FCF_A32[:2], 2.58)
    aAp  = sum_lines_pol(lams, [(0.0, 1.0)], nu_Ap_Te[:2], FCF_Ap[:2], M_Ap_nom)
    # Fig. 8 double-counts A' in a_perp = (a_p12 + a_p32)/2 + aAp (instead of + aAp/2)
    aperp_f8 = 0.5*(ap12 + ap32) + aAp
    a0_f8 = (apar + 2.0*aperp_f8) / 3.0
    a2_f8 = (2.0/3.0)*(apar - aperp_f8)
    # Vector polarizability alpha_1 = (1/2)*(beta_p12 - beta_p32 - beta_Ap)
    w_MHz = (1e7 / lams) * c_cm_MHz
    def beta_band(nus, fcfs, M):
        out = np.zeros_like(lams)
        for nu_cm, fcf in zip(nus, fcfs):
            dE = nu_cm * c_cm_MHz
            out += M**2 * fcf * (Eh_MHz/(dE - w_MHz) - Eh_MHz/(dE + w_MHz))
        return out
    a1_f8 = 0.5*(beta_band(nu_A12_f8, FCF_A12[:2], 2.58)
               - beta_band(nu_A32_f8, FCF_A32[:2], 2.58)
               - beta_band(nu_Ap_Te[:2], FCF_Ap[:2], M_Ap_nom))
    return a0_f8, a1_f8, a2_f8

a0_f8, a1_f8, a2_f8 = f8_spherical_tensors(l_scan_f8)
def zero_1d(xs, ys):
    idx = [k for k in range(len(xs)-1) if ys[k]*ys[k+1] <= 0 and abs(ys[k]-ys[k+1]) < 400]
    assert len(idx) == 1
    k = idx[0]
    return xs[k] - ys[k]*(xs[k+1]-xs[k])/(ys[k+1]-ys[k])

z_a2 = zero_1d(l_scan_f8, a2_f8)
z_a0 = zero_1d(l_scan_f8, a0_f8)
z_a1 = zero_1d(l_scan_f8, a1_f8)
print(f"  Model I Fig. 8 reproduction: a^(2)=0 at {z_a2:.3f} nm (Fig.8: 930.445), a^(0)=0 at {z_a0:.3f} nm (930.760), a^(1)=0 at {z_a1:.3f} nm (933.665)")
assert abs(z_a2 - 930.45) < 0.03 and abs(z_a0 - 930.76) < 0.03 and abs(z_a1 - 933.67) < 0.05

def make_model_fig8(mult, mode):
    def eval_pair(lams):
        if mode == 'pure_no_rot':
            wpp, wp1, wp3 = 1/3, 1/3, 1/3
            wmp, wm1, wm3 = 1/5, 2/5, 2/5
            lp_Ap = [(0.0, 1/3)]; lm_Ap = [(0.0, 2/5)]
        elif mode == 'hfs_no_rot':
            wpp, wp1, wp3 = wp_par, wp_p1, wp_p3
            wmp, wm1, wm3 = wm_par, wm_p1, wm_p3
            lp_Ap = lines_Ap_p_noR; lm_Ap = lines_Ap_m_noR
        elif mode == 'rot_no_Z':
            wpp, wp1, wp3 = wp_par, wp_p1, wp_p3
            wmp, wm1, wm3 = wm_par, wm_p1, wm_p3
            lp_Ap = lines_Ap_p_noZ; lm_Ap = lines_Ap_m_noZ
        else:
            wpp, wp1, wp3 = wp_par, wp_p1, wp_p3
            wmp, wm1, wm3 = wm_par, wm_p1, wm_p3
            lp_Ap = lines_Ap_p; lm_Ap = lines_Ap_m

        if mode == 'full_rot_Z':
            ap_bg = (sum_lines_pol(lams, lines_B_p,   nu_B_f8,   [0.7995],    2.10)
                   + sum_lines_pol(lams, lines_A12_p, nu_A12_f8, FCF_A12[:2], 2.58)
                   + sum_lines_pol(lams, lines_A32_p, nu_A32_f8, FCF_A32[:2], 2.58))
            am_bg = (sum_lines_pol(lams, lines_B_m,   nu_B_f8,   [0.7995],    2.10)
                   + sum_lines_pol(lams, lines_A12_m, nu_A12_f8, FCF_A12[:2], 2.58)
                   + sum_lines_pol(lams, lines_A32_m, nu_A32_f8, FCF_A32[:2], 2.58))
        else:
            ap_bg = (sum_lines_pol(lams, [(0.0, wpp)], nu_B_f8,   [0.7995],    2.10)
                   + sum_lines_pol(lams, [(0.0, wp1)], nu_A12_f8, FCF_A12[:2], 2.58)
                   + sum_lines_pol(lams, [(0.0, wp3)], nu_A32_f8, FCF_A32[:2], 2.58))
            am_bg = (sum_lines_pol(lams, [(0.0, wmp)], nu_B_f8,   [0.7995],    2.10)
                   + sum_lines_pol(lams, [(0.0, wm1)], nu_A12_f8, FCF_A12[:2], 2.58)
                   + sum_lines_pol(lams, [(0.0, wm3)], nu_A32_f8, FCF_A32[:2], 2.58))
        ap = ap_bg + sum_lines_pol(lams, lp_Ap, nu_Ap_Te[:2], FCF_Ap[:2], M_Ap_nom, mult=mult)
        am = am_bg + sum_lines_pol(lams, lm_Ap, nu_Ap_Te[:2], FCF_Ap[:2], M_Ap_nom, mult=mult)
        return ap, am
    return eval_pair

def make_model_III(M_Ap_val=M_Ap_nom, T00_Ap=10717.75, bg_hi_fn=hi_states_BG1,
                   M_A12=M_A12_exp, M_A32=M_A32_exp, M_B=M_B_exp,
                   mode='full_rot_Z', lp_Ap_ov=None, lm_Ap_ov=None,
                   lp_A12_ov=None, lm_A12_ov=None, lp_A32_ov=None, lm_A32_ov=None,
                   lp_B_ov=None, lm_B_ov=None):
    nu_Ap_loc = vib_origins(T00_Ap, 436.9, 1.833, 4)
    lA12p = lines_A12_p if lp_A12_ov is None else lp_A12_ov
    lA12m = lines_A12_m if lm_A12_ov is None else lm_A12_ov
    lA32p = lines_A32_p if lp_A32_ov is None else lp_A32_ov
    lA32m = lines_A32_m if lm_A32_ov is None else lm_A32_ov
    lBp   = lines_B_p   if lp_B_ov   is None else lp_B_ov
    lBm   = lines_B_m   if lm_B_ov   is None else lm_B_ov
    wpp_l = sum(w for _, w in lBp); wpe_l = sum(w for _, w in lA12p) + sum(w for _, w in lA32p)
    wmp_l = sum(w for _, w in lBm); wme_l = sum(w for _, w in lA12m) + sum(w for _, w in lA32m)

    def eval_pair(lams):
        apar_hi, aperp_hi = bg_hi_fn(lams)
        if mode == 'pure_no_rot':
            ap_bg = (sum_lines_pol(lams, [(0.0, 1/3)], nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, [(0.0, 1/3)], nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, [(0.0, 1/3)], nu_A32, FCF_A32, M_A32)
                   + (1/3)*apar_hi + (2/3)*aperp_hi)
            am_bg = (sum_lines_pol(lams, [(0.0, 1/5)], nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, [(0.0, 2/5)], nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, [(0.0, 2/5)], nu_A32, FCF_A32, M_A32)
                   + (1/5)*apar_hi + (4/5)*aperp_hi)
            ap = ap_bg + sum_lines_pol(lams, [(0.0, 1/3)], nu_Ap_loc, FCF_Ap, M_Ap_val)
            am = am_bg + sum_lines_pol(lams, [(0.0, 2/5)], nu_Ap_loc, FCF_Ap, M_Ap_val)
        elif mode in ('hfs_no_rot', 'rot_no_Z', 'rot_Z_Ap_only'):
            lp_Ap = {'hfs_no_rot': lines_Ap_p_noR, 'rot_no_Z': lines_Ap_p_noZ, 'rot_Z_Ap_only': lines_Ap_p}[mode]
            lm_Ap = {'hfs_no_rot': lines_Ap_m_noR, 'rot_no_Z': lines_Ap_m_noZ, 'rot_Z_Ap_only': lines_Ap_m}[mode]
            ap_bg = (sum_lines_pol(lams, [(0.0, wp_par)], nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, [(0.0, wp_p1)],  nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, [(0.0, wp_p3)],  nu_A32, FCF_A32, M_A32)
                   + wp_par*apar_hi + (wp_p1+wp_p3)*aperp_hi)
            am_bg = (sum_lines_pol(lams, [(0.0, wm_par)], nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, [(0.0, wm_p1)],  nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, [(0.0, wm_p3)],  nu_A32, FCF_A32, M_A32)
                   + wm_par*apar_hi + (wm_p1+wm_p3)*aperp_hi)
            ap = ap_bg + sum_lines_pol(lams, lp_Ap, nu_Ap_loc, FCF_Ap, M_Ap_val)
            am = am_bg + sum_lines_pol(lams, lm_Ap, nu_Ap_loc, FCF_Ap, M_Ap_val)
        else:
            lp_Ap = lines_Ap_p if lp_Ap_ov is None else lp_Ap_ov
            lm_Ap = lines_Ap_m if lm_Ap_ov is None else lm_Ap_ov
            ap_bg = (sum_lines_pol(lams, lBp,   nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, lA12p, nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, lA32p, nu_A32, FCF_A32, M_A32)
                   + wpp_l*apar_hi + wpe_l*aperp_hi)
            am_bg = (sum_lines_pol(lams, lBm,   nu_B,   FCF_B,   M_B)
                   + sum_lines_pol(lams, lA12m, nu_A12, FCF_A12, M_A12)
                   + sum_lines_pol(lams, lA32m, nu_A32, FCF_A32, M_A32)
                   + wmp_l*apar_hi + wme_l*aperp_hi)
            ap = ap_bg + sum_lines_pol(lams, lp_Ap, nu_Ap_loc, FCF_Ap, M_Ap_val)
            am = am_bg + sum_lines_pol(lams, lm_Ap, nu_Ap_loc, FCF_Ap, M_Ap_val)
        return ap, am
    return eval_pair

model_results = {}
for mult_lbl, mult_val in [("Model I (Fig.8 baseline, T_e=10734, mult=2)", 2.0),
                           ("Model II (Corrected Fig.8, T_e=10734, mult=1)", 1.0)]:
    print(f"\n  --- {mult_lbl} ---")
    for mode in ('pure_no_rot', 'hfs_no_rot', 'rot_no_Z', 'rot_Z_Ap_only', 'full_rot_Z'):
        fn = make_model_fig8(mult_val, mode)
        roots = find_roots(fn, 929.5, 931.50, 2500)
        lm, amag, sl = roots[0]
        det_GHz = (1e7/lm - 10734.0)*c_cm_MHz/1e3
        sens = abs(sl / amag) * 1e6
        model_results[(mult_val, mode)] = (lm, det_GHz, amag, sens)
        print(f"    {mode:14s}: lam={lm:.5f} nm (det={det_GHz:+7.2f} GHz), alpha={amag:+7.2f} a.u. ({amag*au_to_Hz_Wcm2:+6.3f} Hz/(W/cm^2)), 1MHz-sens={sens:.3f} Hz/MHz")

print("\n  --- Model III (Full Physical Best Estimate: T_00=10717.75, exp lifetimes, Schellenberg2026 BG-1, mult=1) ---")
for mode in ('pure_no_rot', 'hfs_no_rot', 'rot_no_Z', 'rot_Z_Ap_only', 'full_rot_Z'):
    fn = make_model_III(mode=mode)
    roots = find_roots(fn, 931.0, 932.90, 2500)
    lm, amag, sl = roots[0]
    det_GHz = (1e7/lm - 10717.75)*c_cm_MHz/1e3
    sens = abs(sl / amag) * 1e6
    I_1MHz = 1e6 / (amag * au_to_Hz_Wcm2)
    lp_Ap_cur = lines_Ap_p if mode in ('rot_Z_Ap_only', 'full_rot_Z') else (lines_Ap_p_noZ if mode == 'rot_no_Z' else lines_Ap_p_noR)
    lm_Ap_cur = lines_Ap_m if mode in ('rot_Z_Ap_only', 'full_rot_Z') else (lines_Ap_m_noZ if mode == 'rot_no_Z' else lines_Ap_m_noR)
    Rp_Ap  = sum_lines_scat(lm, lp_Ap_cur,  nu_Ap_T00, FCF_Ap,  M_Ap_nom,  Gam_Ap)  * I_1MHz
    Rp_A12 = sum_lines_scat(lm, lines_A12_p, nu_A12,   FCF_A12, M_A12_exp, Gam_A12) * I_1MHz
    Rp_A32 = sum_lines_scat(lm, lines_A32_p, nu_A32,   FCF_A32, M_A32_exp, Gam_A32) * I_1MHz
    Rp_B   = sum_lines_scat(lm, lines_B_p,   nu_B,     FCF_B,   M_B_exp,   Gam_B)   * I_1MHz
    Rm_Ap  = sum_lines_scat(lm, lm_Ap_cur,  nu_Ap_T00, FCF_Ap,  M_Ap_nom,  Gam_Ap)  * I_1MHz
    Rm_A12 = sum_lines_scat(lm, lines_A12_m, nu_A12,   FCF_A12, M_A12_exp, Gam_A12) * I_1MHz
    Rm_A32 = sum_lines_scat(lm, lines_A32_m, nu_A32,   FCF_A32, M_A32_exp, Gam_A32) * I_1MHz
    Rm_B   = sum_lines_scat(lm, lines_B_m,   nu_B,     FCF_B,   M_B_exp,   Gam_B)   * I_1MHz
    Rp_tot = Rp_Ap + Rp_A12 + Rp_A32 + Rp_B
    Rm_tot = Rm_Ap + Rm_A12 + Rm_A32 + Rm_B
    model_results[('III', mode)] = (lm, det_GHz, amag, sens, Rp_tot, Rm_tot)
    print(f"    {mode:14s}: lam={lm:.5f} nm (det={det_GHz:+7.2f} GHz), alpha={amag:+7.2f} a.u. ({amag*au_to_Hz_Wcm2:+6.3f} Hz/(W/cm^2)), 1MHz-sens={sens:.3f} Hz/MHz")
    print(f"                    I_1MHz={I_1MHz/1e3:.2f} kW/cm^2, R_sc(+/-)={Rp_tot:.2f}/{Rm_tot:.2f} s^-1 [Ap:{Rp_Ap:.2f}/{Rm_Ap:.2f}, A12:{Rp_A12:.2f}/{Rm_A12:.2f}, A32:{Rp_A32:.2f}/{Rm_A32:.2f}, B:{Rp_B:.2f}/{Rm_B:.2f}]")

# Check closed-form analytic quadratic formula against exact numerical roots across ALL 3 models!
# Extract effective 2-pole weights & pole positions directly from computed meta_Ap_p, meta_Ap_m:
meta_p_sorted = sorted([m for m in meta_Ap_p if m[1] > 1e-4], key=lambda x: x[0])
E32_GHz = meta_p_sorted[0][0] / 1e3
Delta52_GHz = (meta_p_sorted[1][0] - meta_p_sorted[0][0]) / 1e3
w32_p = sum(w for dE, w in lines_Ap_p if dE < 15000.0)
w52_p = sum(w for dE, w in lines_Ap_p if dE >= 15000.0)
w32_m = sum(w for dE, w in lines_Ap_m if dE < 15000.0)
w52_m = sum(w for dE, w in lines_Ap_m if dE >= 15000.0)
dw32 = w32_m - w32_p
dw52 = w52_m - w52_p
r_eff = dw52 / (dw32 + dw52)

print("\n  Closed-form quadratic formula check:")
print(f"    Effective 2-pole parameters at 3241.45 G: E32={E32_GHz:.4f} GHz, Delta_5/2={Delta52_GHz:.4f} GHz, dw32={dw32:+.6f}, dw52={dw52:+.6f}, r_eff={r_eff:.5f}")
for lbl, key_norot, key_ap, key_full in [
    ("Model I  ", (2.0, 'hfs_no_rot'), (2.0, 'rot_Z_Ap_only'), (2.0, 'full_rot_Z')),
    ("Model II ", (1.0, 'hfs_no_rot'), (1.0, 'rot_Z_Ap_only'), (1.0, 'full_rot_Z')),
    ("Model III", ('III', 'hfs_no_rot'), ('III', 'rot_Z_Ap_only'), ('III', 'full_rot_Z')),
]:
    d0 = model_results[key_norot][1]
    d_ap = model_results[key_ap][1]
    d_full = model_results[key_full][1]
    delta_pred = 0.5*(d0 + Delta52_GHz) + np.sqrt(0.25*(d0 - Delta52_GHz)**2 + r_eff * d0 * Delta52_GHz)
    det_pred = delta_pred + E32_GHz
    diff_ap = det_pred - d_ap
    diff_full = det_pred - d_full
    assert abs(diff_ap) < 0.20, f"Analytic quadratic vs rot_Z_Ap_only mismatch: {diff_ap}"
    assert abs(diff_full) < 0.60, f"Analytic quadratic vs full_rot_Z mismatch: {diff_full}"
    print(f"    {lbl}: d0={d0:6.2f} GHz -> analytic={det_pred:6.2f} GHz vs Ap-rot={d_ap:6.2f} ({diff_ap:+.2f} GHz), full={d_full:6.2f} ({diff_full:+.2f} GHz) [PASS]")

# Verify analytical trapping lower bound alpha_magic > alpha_bg_par > 0
lm_III, det_III, a_III, sens_III, Rp_III, Rm_III = model_results[('III', 'full_rot_Z')]
fn_III_nom = make_model_III(mode='full_rot_Z')
apar_bg_at_magic = band_pol_cm(1e7/lm_III, nu_B, FCF_B, M_B_exp) + hi_states_BG1(np.array([lm_III]))[0][0]
assert a_III > apar_bg_at_magic > 0.0
print(f"  Analytical trapping bound check: alpha_magic ({a_III:.2f}) > alpha_bg,par ({apar_bg_at_magic:.2f}) > 0 [PASS]")


# =============================================================================
# 5. WAVELENGTH DEPENDENCE TABLE (926 - 938 nm & FINE CROSSING SCAN)
# =============================================================================
print("\n" + "=" * 78)
print("5. WAVELENGTH DEPENDENCE OF AC STARK SHIFT (MODEL III & MODEL I, eps || B)")
print("=" * 78)
fn_I_full = make_model_fig8(2.0, 'full_rot_Z')
grid_III = np.array([926.0, 928.0, 930.0, 931.0, 931.5, 932.0, lm_III, 932.5, 932.8, 932.95, 933.15, 933.5, 934.0, 936.0, 938.0])
ap_g, am_g = fn_III_nom(grid_III)
print("  Model III (Physical Best Estimate, T_00 = 10717.75 cm^-1, lam_00 = 933.032 nm):")
print(f"    {'lam (nm)':>10s} {'nu-T00 (GHz)':>13s} {'alpha(+) au':>12s} {'alpha(-) au':>12s} {'d_alpha au':>11s} {'dnu/I Hz/(W/cm2)':>17s}")
for lam, apv, amv in zip(grid_III, ap_g, am_g):
    det = (1e7/lam - 10717.75)*c_cm_MHz/1e3
    da = apv - amv
    dnu_I = -da * au_to_Hz_Wcm2  # U = -I/(2 eps0 c) * alpha => (U+ - U-)/h = -da * 0.04687125
    tag = " <-- MAGIC" if abs(lam - lm_III) < 1e-6 else ""
    print(f"    {lam:10.5f} {det:+13.2f} {apv:+12.2f} {amv:+12.2f} {da:+11.2f} {dnu_I:+17.4f}{tag}")

lm_I = model_results[(2.0, 'full_rot_Z')][0]
grid_I = np.array([928.0, 929.5, 930.0, lm_I, 930.46304, 931.0, 932.0, 934.0])
ap_g1, am_g1 = fn_I_full(grid_I)
print("\n  Model I (Paper Fig. 8 Electronic Baseline + Full Rot & Zeeman, T_e = 10734.0 cm^-1):")
print(f"    {'lam (nm)':>10s} {'nu-Te (GHz)':>13s} {'alpha(+) au':>12s} {'alpha(-) au':>12s} {'d_alpha au':>11s} {'dnu/I Hz/(W/cm2)':>17s}")
for lam, apv, amv in zip(grid_I, ap_g1, am_g1):
    det = (1e7/lam - 10734.0)*c_cm_MHz/1e3
    da = apv - amv
    dnu_I = -da * au_to_Hz_Wcm2
    tag = " <-- MAGIC" if abs(lam - lm_I) < 1e-6 else (" <-- no-rot" if abs(lam - 930.46304) < 1e-5 else "")
    print(f"    {lam:10.5f} {det:+13.2f} {apv:+12.2f} {amv:+12.2f} {da:+11.2f} {dnu_I:+17.4f}{tag}")


# =============================================================================
# 6. GROUND-STATE HF/ZEEMAN ISOLATION, A' PERTURBATIONS & ROOT CLASSIFICATION
# =============================================================================
print("\n" + "=" * 78)
print("6. GROUND-STATE COMPOSITION, A' EXCITED PERTURBATIONS & ROOT CLASSIFICATION")
print("=" * 78)

def primary_root_III(fn, T00_Ap=10717.75, span_blue=4.5):
    lam_pole = 1e7 / T00_Ap
    roots = find_roots(fn, lam_pole - span_blue, lam_pole - 0.125, 4000)
    attr = [r for r in roots if r[1] > 0.0]
    assert len(attr) >= 1
    # Select the primary low-sensitivity attractive magic root (avoiding tiny J'=7/2 Zeeman satellite if det < 79 GHz)
    return min(attr, key=lambda r: abs(r[2] / r[1]))

# 6A. Isolated ground-state hyperfine/Zeeman composition shift
vp_pure = np.zeros_like(vp); vp_pure[basis.index((0,0,0.5,1.5,0.5))] = 1.0
vm_pure = np.zeros_like(vm); vm_pure[basis.index((1,1,-0.5,1.5,0.5))] = 1.0
fn_pure_rot = make_model_III(
    lp_Ap_ov =precompute_lines(vp_pure, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap,  Bc),
    lm_Ap_ov =precompute_lines(vm_pure, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap,  Bc),
    lp_A12_ov=precompute_lines(vp_pure, basis, Ep, 'Pi12', B_A_0,  g_Om_A12, Bc, p_LD_MHz=p_A_0),
    lm_A12_ov=precompute_lines(vm_pure, basis, Ep, 'Pi12', B_A_0,  g_Om_A12, Bc, p_LD_MHz=p_A_0),
    lp_A32_ov=precompute_lines(vp_pure, basis, Ep, 'Om32', B_A_0,  g_Om_A32, Bc),
    lm_A32_ov=precompute_lines(vm_pure, basis, Ep, 'Om32', B_A_0,  g_Om_A32, Bc),
    lp_B_ov  =precompute_lines(vp_pure, basis, Ep, 'Sig',  B_B_0,  0.0,      Bc, gamma_SR_MHz=gamma_B_0),
    lm_B_ov  =precompute_lines(vm_pure, basis, Ep, 'Sig',  B_B_0,  0.0,      Bc, gamma_SR_MHz=gamma_B_0),
)
lmp, ap_pure, _ = primary_root_III(fn_pure_rot)
detp = (1e7/lmp - 10717.75)*c_cm_MHz/1e3
print(f"  Pure decoupled (full rot+Z): lam={lmp:.6f} nm (det={detp:+.3f} GHz), alpha={ap_pure:.2f} a.u.")
print(f"  Exact HF+Z eigenstates:      lam={lm_III:.6f} nm (det={det_III:+.3f} GHz), alpha={a_III:.2f} a.u.")
print(f"  Isolated ground HF+Z shift:  dlam={(lm_III-lmp)*1e3:+.3f} pm, dnu={det_III-detp:+.3f} GHz, dalpha={a_III-ap_pure:+.2f} a.u.")

# Preston2026 ground constants & v1 magnetic field (3215.7 G) check
fn_Preston = make_model_III(
    lp_Ap_ov =precompute_lines(vp_P, bas_P, Ep_P, 'Om32', B_Ap_0, g_Om_Ap,  Bc_P),
    lm_Ap_ov =precompute_lines(vm_P, bas_P, Ep_P, 'Om32', B_Ap_0, g_Om_Ap,  Bc_P),
    lp_A12_ov=precompute_lines(vp_P, bas_P, Ep_P, 'Pi12', B_A_0,  g_Om_A12, Bc_P, p_LD_MHz=p_A_0),
    lm_A12_ov=precompute_lines(vm_P, bas_P, Ep_P, 'Pi12', B_A_0,  g_Om_A12, Bc_P, p_LD_MHz=p_A_0),
    lp_A32_ov=precompute_lines(vp_P, bas_P, Ep_P, 'Om32', B_A_0,  g_Om_A32, Bc_P),
    lm_A32_ov=precompute_lines(vm_P, bas_P, Ep_P, 'Om32', B_A_0,  g_Om_A32, Bc_P),
    lp_B_ov  =precompute_lines(vp_P, bas_P, Ep_P, 'Sig',  B_B_0,  0.0,      Bc_P, gamma_SR_MHz=gamma_B_0),
    lm_B_ov  =precompute_lines(vm_P, bas_P, Ep_P, 'Sig',  B_B_0,  0.0,      Bc_P, gamma_SR_MHz=gamma_B_0),
)
lmP, aP, _ = primary_root_III(fn_Preston)
detP = (1e7/lmP - 10717.75)*c_cm_MHz/1e3
print(f"  Preston2026 constants (Bc={Bc_P:.2f} G): lam={lmP:.6f} nm (det={detP:+.3f} GHz, dnu={detP-det_III:+.4f} GHz)")

B_v1 = 3215.7
ep_v1, em_v1, vp_v1, vm_v1 = eval_B(B_v1)
fn_v1 = make_model_III(
    lp_Ap_ov =precompute_lines(vp_v1, basis, ep_v1, 'Om32', B_Ap_0, g_Om_Ap,  B_v1),
    lm_Ap_ov =precompute_lines(vm_v1, basis, em_v1, 'Om32', B_Ap_0, g_Om_Ap,  B_v1),
    lp_A12_ov=precompute_lines(vp_v1, basis, ep_v1, 'Pi12', B_A_0,  g_Om_A12, B_v1, p_LD_MHz=p_A_0),
    lm_A12_ov=precompute_lines(vm_v1, basis, em_v1, 'Pi12', B_A_0,  g_Om_A12, B_v1, p_LD_MHz=p_A_0),
    lp_A32_ov=precompute_lines(vp_v1, basis, ep_v1, 'Om32', B_A_0,  g_Om_A32, B_v1),
    lm_A32_ov=precompute_lines(vm_v1, basis, em_v1, 'Om32', B_A_0,  g_Om_A32, B_v1),
    lp_B_ov  =precompute_lines(vp_v1, basis, ep_v1, 'Sig',  B_B_0,  0.0,      B_v1, gamma_SR_MHz=gamma_B_0),
    lm_B_ov  =precompute_lines(vm_v1, basis, em_v1, 'Sig',  B_B_0,  0.0,      B_v1, gamma_SR_MHz=gamma_B_0),
)
lm_v1, a_v1, _ = primary_root_III(fn_v1)
det_v1 = (1e7/lm_v1 - 10717.75)*c_cm_MHz/1e3
print(f"  v1 B-field check (B=3215.7 G):          lam={lm_v1:.6f} nm (det={det_v1:+.3f} GHz, dnu={det_v1-det_III:+.3f} GHz, dlam={(lm_v1-lm_III)*1e3:+.3f} pm)")

# 6B. Excited-state A'^2Delta_3/2 perturbations
print("\n  Excited-state A'^2Delta_3/2 perturbation sensitivity (Model III):")
pert_cases = [
    ("Ba HF h32=+200, eq0Q=-100 MHz",  precompute_Ap_hf_lines(vp, basis, Ep, Bc, B_Ap_0, +200.0, -100.0), precompute_Ap_hf_lines(vm, basis, Ep, Bc, B_Ap_0, +200.0, -100.0)),
    ("Ba HF h32=-200, eq0Q=-100 MHz",  precompute_Ap_hf_lines(vp, basis, Ep, Bc, B_Ap_0, -200.0, -100.0), precompute_Ap_hf_lines(vm, basis, Ep, Bc, B_Ap_0, -200.0, -100.0)),
    ("Omega-doubling +20 MHz",         precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LD_Delta_MHz=+20.0), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LD_Delta_MHz=+20.0)),
    ("Omega-doubling -20 MHz",         precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LD_Delta_MHz=-20.0), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LD_Delta_MHz=-20.0)),
    ("SO-mixed g_Om=+1.0088 (+1% A32)",precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, 1.0088,  Bc), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, 1.0088, Bc)),
    ("Spin-uncoupling to A'^2Delta_5/2", precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_Delta52=True), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, include_Delta52=True)),
    ("L-uncoupling to A^2Pi_1/2 (+)",  precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LU_ratio=+0.0040), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LU_ratio=+0.0040)),
    ("L-uncoupling to A^2Pi_1/2 (-)",  precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LU_ratio=-0.0040), precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap, Bc, LU_ratio=-0.0040)),
]
for lbl, lp_o, lm_o in pert_cases:
    fn = make_model_III(lp_Ap_ov=lp_o, lm_Ap_ov=lm_o)
    lm, am, _ = primary_root_III(fn)
    det = (1e7/lm - 10717.75)*c_cm_MHz/1e3
    print(f"    {lbl:34s}: lam={lm:.6f} nm (det={det:+.3f} GHz, dnu={det-det_III:+.3f} GHz), alpha={am:.2f} a.u.")

# 6C. Complete root classification near A'^2Delta_3/2 (931.8 - 933.3 nm)
print("\n  Complete root classification across 931.8 - 933.3 nm:")
hf_p_pos, hf_m_pos = pert_cases[0][1], pert_cases[0][2]
for lbl, fn in [
    ("Nominal (no A' HF)", fn_III_nom),
    ("With A' Ba HF (h32=+200, eq0Q=-100 MHz)", make_model_III(lp_Ap_ov=hf_p_pos, lm_Ap_ov=hf_m_pos)),
]:
    roots = find_roots(fn, 931.8, 933.3, 12000)
    print(f"    [{lbl}]: {len(roots)} roots found")
    for lm, am, sl in roots:
        det = (1e7/lm - 10717.75)*c_cm_MHz/1e3
        trap = "ATTRACTIVE" if am > 0 else "REPULSIVE "
        print(f"      {trap} lam={lm:.6f} nm (det={det:+8.3f} GHz), alpha={am:+11.2f} a.u., 1MHz-sens={abs(sl/am)*1e6:8.2f} Hz/MHz")


# =============================================================================
# 7. FULL PARAMETER UNCERTAINTY BUDGET (MODEL III)
# =============================================================================
print("\n" + "=" * 78)
print("7. PARAMETER UNCERTAINTY BUDGET (MODEL III, U/h = 1 MHz)")
print("=" * 78)
for lbl, kw, T00_ref, span_b in [
    ("M_Ap = 0.272 (Hao2019 nominal)",    dict(M_Ap_val=0.272),                10717.75, 4.5),
    ("M_Ap = 0.2176 (-20%, Hao2019 low)", dict(M_Ap_val=0.272*0.8),            10717.75, 4.5),
    ("M_Ap = 0.3264 (+20%, Hao2019 hi)",  dict(M_Ap_val=0.272*1.2),            10717.75, 4.5),
    ("M_Ap = 0.200 (Kang2016)",           dict(M_Ap_val=0.200),                10717.75, 4.5),
    ("M_Ap = 0.100 (very weak test)",     dict(M_Ap_val=0.100),                10717.75, 4.5),
    ("M_Ap = 1.330 (Chen2016 220 ns)",    dict(M_Ap_val=1.330),                10717.75, 22.0),
    ("BG-2 (Schellenberg 1064nm exact)",  dict(bg_hi_fn=hi_states_BG2),        10717.75, 4.5),
    ("M_A12/32/B +1sigma exp lifetimes",  dict(M_A12=2.351, M_A32=2.381, M_B=2.093), 10717.75, 4.5),
    ("M_A12/32/B -1sigma exp lifetimes",  dict(M_A12=2.339, M_A32=2.347, M_B=2.077), 10717.75, 4.5),
    ("T00_Ap +1.0 cm^-1 (10718.75)",      dict(T00_Ap=10718.75),               10718.75, 4.5),
    ("T00_Ap -1.0 cm^-1 (10716.75)",      dict(T00_Ap=10716.75),               10716.75, 4.5),
]:
    fn = make_model_III(**kw)
    lm, am, sl = primary_root_III(fn, T00_Ap=T00_ref, span_blue=span_b)
    det = (1e7/lm - T00_ref)*c_cm_MHz/1e3
    sens = abs(sl/am)*1e6
    M_cur = kw.get("M_Ap_val", M_Ap_nom)
    I_1MHz = 1e6 / (am * au_to_Hz_Wcm2)
    nu_Ap_cur = vib_origins(T00_ref, 436.9, 1.833, 4)
    Gam_cur = Gam_Ap * (M_cur / M_Ap_nom)**2
    Rp = (sum_lines_scat(lm, lines_Ap_p, nu_Ap_cur, FCF_Ap, M_cur, Gam_cur)
        + sum_lines_scat(lm, lines_A12_p, nu_A12, FCF_A12, kw.get("M_A12", M_A12_exp), Gam_A12)
        + sum_lines_scat(lm, lines_A32_p, nu_A32, FCF_A32, kw.get("M_A32", M_A32_exp), Gam_A32)
        + sum_lines_scat(lm, lines_B_p,   nu_B,   FCF_B,   kw.get("M_B",   M_B_exp),   Gam_B)) * I_1MHz
    Rm = (sum_lines_scat(lm, lines_Ap_m, nu_Ap_cur, FCF_Ap, M_cur, Gam_cur)
        + sum_lines_scat(lm, lines_A12_m, nu_A12, FCF_A12, kw.get("M_A12", M_A12_exp), Gam_A12)
        + sum_lines_scat(lm, lines_A32_m, nu_A32, FCF_A32, kw.get("M_A32", M_A32_exp), Gam_A32)
        + sum_lines_scat(lm, lines_B_m,   nu_B,   FCF_B,   kw.get("M_B",   M_B_exp),   Gam_B)) * I_1MHz
    assert am > 0.0
    print(f"  {lbl:34s}: lam={lm:.5f} nm (det={det:+8.2f} GHz), alpha={am:6.1f} a.u., sens={sens:.2f} Hz/MHz, Rsc={0.5*(Rp+Rm):.2f} s^-1")


# =============================================================================
# 8. EXPERIMENTAL SENSITIVITIES & EXACT O(I^2) HYPERPOLARIZABILITY
# =============================================================================
print("\n" + "=" * 78)
print(f"8. EXPERIMENTAL SENSITIVITIES & O(I^2) HYPERPOLARIZABILITY AT lam={lm_III:.5f} nm")
print("=" * 78)
I_1MHz = 1e6 / (a_III * au_to_Hz_Wcm2)

# 8A. Magnetic field sensitivity d(Delta_nu_AC)/dB
dB = 1.0
da_Bs = []
for sgn in (-1.0, +1.0):
    B_cur = Bc + sgn * dB
    ep_b, em_b, vp_b, vm_b = eval_B(B_cur)
    fn_b = make_model_III(
        lp_Ap_ov =precompute_lines(vp_b, basis, ep_b, 'Om32', B_Ap_0, g_Om_Ap,  B_cur),
        lm_Ap_ov =precompute_lines(vm_b, basis, em_b, 'Om32', B_Ap_0, g_Om_Ap,  B_cur),
        lp_A12_ov=precompute_lines(vp_b, basis, ep_b, 'Pi12', B_A_0,  g_Om_A12, B_cur, p_LD_MHz=p_A_0),
        lm_A12_ov=precompute_lines(vm_b, basis, em_b, 'Pi12', B_A_0,  g_Om_A12, B_cur, p_LD_MHz=p_A_0),
        lp_A32_ov=precompute_lines(vp_b, basis, ep_b, 'Om32', B_A_0,  g_Om_A32, B_cur),
        lm_A32_ov=precompute_lines(vm_b, basis, em_b, 'Om32', B_A_0,  g_Om_A32, B_cur),
        lp_B_ov  =precompute_lines(vp_b, basis, ep_b, 'Sig',  B_B_0,  0.0,      B_cur, gamma_SR_MHz=gamma_B_0),
        lm_B_ov  =precompute_lines(vm_b, basis, em_b, 'Sig',  B_B_0,  0.0,      B_cur, gamma_SR_MHz=gamma_B_0),
    )
    apb, amb = fn_b(np.array([lm_III]))
    da_Bs.append((apb - amb)[0])
dda_dB = (da_Bs[1] - da_Bs[0]) / (2.0 * dB)
dnu_dB = -dda_dB * au_to_Hz_Wcm2 * I_1MHz   # Delta_nu = (U+ - U-)/h = -(alpha+ - alpha-)*I*conv
print(f"  B-field: d(Delta_alpha)/dB = {dda_dB:+.6f} a.u./G => d(Delta_nu_AC)/dB = {dnu_dB:+.3f} Hz/G (in 1 MHz trap)")

# 8B. Polarization angle beta & circular ellipticity (p = +1, -1)
pol_pm = {}
for p_pol in (+1, -1):
    fn_p = make_model_III(
        lp_Ap_ov =precompute_lines(vp, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap,  Bc, p_pol=p_pol),
        lm_Ap_ov =precompute_lines(vm, basis, Ep, 'Om32', B_Ap_0, g_Om_Ap,  Bc, p_pol=p_pol),
        lp_A12_ov=precompute_lines(vp, basis, Ep, 'Pi12', B_A_0,  g_Om_A12, Bc, p_LD_MHz=p_A_0, p_pol=p_pol),
        lm_A12_ov=precompute_lines(vm, basis, Ep, 'Pi12', B_A_0,  g_Om_A12, Bc, p_LD_MHz=p_A_0, p_pol=p_pol),
        lp_A32_ov=precompute_lines(vp, basis, Ep, 'Om32', B_A_0,  g_Om_A32, Bc, p_pol=p_pol),
        lm_A32_ov=precompute_lines(vm, basis, Ep, 'Om32', B_A_0,  g_Om_A32, Bc, p_pol=p_pol),
        lp_B_ov  =precompute_lines(vp, basis, Ep, 'Sig',  B_B_0,  0.0,      Bc, gamma_SR_MHz=gamma_B_0, p_pol=p_pol),
        lm_B_ov  =precompute_lines(vm, basis, Ep, 'Sig',  B_B_0,  0.0,      Bc, gamma_SR_MHz=gamma_B_0, p_pol=p_pol),
    )
    ap_v, am_v = fn_p(np.array([lm_III]))
    pol_pm[p_pol] = (ap_v[0], am_v[0])

ap_x = 0.5*(pol_pm[+1][0] + pol_pm[-1][0])
am_x = 0.5*(pol_pm[+1][1] + pol_pm[-1][1])
da_x = ap_x - am_x
dnu_x = -da_x * au_to_Hz_Wcm2 * I_1MHz
av_p = 0.5*(pol_pm[+1][0] - pol_pm[-1][0])
av_m = 0.5*(pol_pm[+1][1] - pol_pm[-1][1])
dnu_vec = -(av_p - av_m) * au_to_Hz_Wcm2 * I_1MHz
print(f"  Pol tilt beta: alpha_x(+)={ap_x:.2f}, alpha_x(-)={am_x:.2f}, Delta_alpha(90 deg)={da_x:+.2f} a.u.")
print(f"    => d(Delta_nu)/dbeta|_0 = 0 exactly; Delta_nu(beta) = ({dnu_x/1e3:+.3f} kHz)*sin^2(beta) ({dnu_x*np.sin(np.radians(1.0))**2:+.2f} Hz at 1 deg, {dnu_x*1e-6:+.4f} Hz at 1 mrad)")
print(f"  Vector shift (if k||B): alpha_vec(+)={av_p:+.1f}, alpha_vec(-)={av_m:+.1f} => Delta_nu_vec = ({dnu_vec/1e6:+.3f} MHz)*sin(2 xi)")
print(f"    => For k perp B, eps || B: linear-in-xi vector shift vanishes identically at 1st order.")

# 8C. Ground-state X-X rotational (D=3.17 D) & vibrational (v=0->1) shifts at 932.2 nm
D_au = 3.17 / 2.541746473
w_mag_cm = 1e7 / lm_III
dE_01 = 2.0*PARAMS_KOGEL["B0"]/c_cm_MHz; dE_12 = 4.0*PARAMS_KOGEL["B0"]/c_cm_MHz
a_rot_p = (1/3)*D_au**2 * (Eh_cm/(dE_01 - w_mag_cm) + Eh_cm/(dE_01 + w_mag_cm))
a_rot_m = (1/5)*D_au**2 * (Eh_cm/(dE_12 - w_mag_cm) + Eh_cm/(dE_12 + w_mag_cm))
a_vib_diff = (1/3 - 1/5) * (0.10**2) * (Eh_cm/(465.7 - w_mag_cm) + Eh_cm/(465.7 + w_mag_cm))
print(f"  X-X rot shift diff: {a_rot_p-a_rot_m:+.3e} a.u.; X(v=0->1) vib diff (mu_vib~0.1 au): {a_vib_diff:+.3e} a.u.")

# 8D. Exact O(I^2) hyperpolarizability via full AC-Stark matrix diagonalization in Nmax=4 basis
_, Ep4, vp4, vm4, bas4, H0_4, HZ_4, _, _, _ = solve_crossing(2.5, (0,0,0.5,1.5,0.5), (1,1,-0.5,1.5,0.5), PARAMS_KOGEL, Nmax=4, calc_observables=False)
def build_HAC_matrix_au(lam_nm, bas, B_val, E_ref_MHz):
    n = len(bas)
    H_ac = np.zeros((n, n))
    w_MHz = (1e7 / lam_nm) * c_cm_MHz
    apar_hi, aperp_hi = hi_states_BG1(np.array([lam_nm]))
    apar_hi = apar_hi[0]; aperp_hi = aperp_hi[0]
    groups = {}
    for idx, (N, mN, mS, mBa, mF2) in enumerate(bas):
        groups.setdefault((mN+mS, mBa, mF2, -((-1)**N)), []).append(idx)
    manifolds = [
        ('Om32', B_Ap_0, g_Om_Ap,  0.0,   0.0,       nu_Ap_T00, FCF_Ap,  M_Ap_nom,  False),
        ('Pi12', B_A_0,  g_Om_A12, p_A_0, 0.0,       nu_A12,    FCF_A12, M_A12_exp, True),
        ('Om32', B_A_0,  g_Om_A32, 0.0,   0.0,       nu_A32,    FCF_A32, M_A32_exp, True),
        ('Sig',  B_B_0,  0.0,      0.0,   gamma_B_0, nu_B,      FCF_B,   M_B_exp,   True),
    ]
    for (mJp, mBa, mF2, P_exc), idxs in groups.items():
        for kind, B_rot, gO, pLD, gSR, nu_v, fcfs, M_au, add_hi in manifolds:
            Jlist, evals, evecs = build_exc_no_hf(kind, B_rot, gO, B_val, mJp, mBa, mF2, P_exc, p_LD_MHz=pLD, gamma_SR_MHz=gSR, Jmax=6.5)
            D_bare = np.zeros((len(Jlist), len(idxs)))
            for iJ, Jp in enumerate(Jlist):
                for loc_i, gi in enumerate(idxs):
                    N, mN, mS, _, _ = bas[gi]
                    D_bare[iJ, loc_i] = dip_case_a(N, mN, mS, Jp, P_exc, kind, p=0)
            D_eig = evecs.T @ D_bare
            denom = np.zeros(len(evals))
            for nu_cm, fcf in zip(nu_v, fcfs):
                dE = nu_cm * c_cm_MHz + evals - E_ref_MHz
                denom += (M_au**2 * fcf) * (Eh_MHz/(dE - w_MHz) + Eh_MHz/(dE + w_MHz))
            M_blk = (D_eig.T * denom) @ D_eig
            if add_hi:
                M_blk = M_blk + (D_bare.T @ D_bare) * (apar_hi if kind == 'Sig' else aperp_hi)
            for a_loc, ga in enumerate(idxs):
                for b_loc, gb in enumerate(idxs):
                    H_ac[ga, gb] += M_blk[a_loc, b_loc]
    return H_ac

H_ac_au = build_HAC_matrix_au(lm_III, bas4, Bc, Ep4)
chk_p = vp4 @ H_ac_au @ vp4
chk_m = vm4 @ H_ac_au @ vm4
assert abs(chk_p - a_III) < 1e-4 and abs(chk_p - chk_m) < 1e-4
print(f"  Full H_AC matrix self-check: <+|H_ac|+>={chk_p:.4f}, <-|H_ac|->={chk_m:.4f}, diff={chk_p-chk_m:+.2e} a.u. [PASS]")
even4 = [i for i, b in enumerate(bas4) if b[0] % 2 == 0]
odd4  = [i for i, b in enumerate(bas4) if b[0] % 2 == 1]
ip4 = even4.index(bas4.index((0,0,0.5,1.5,0.5)))
im4 = odd4.index(bas4.index((1,1,-0.5,1.5,0.5)))
for U_MHz in (1.0, 5.0):
    I_Wcm2 = (U_MHz * 1e6) / (a_III * au_to_Hz_Wcm2)
    H_tot = H0_4 + Bc*HZ_4 - (I_Wcm2 * au_to_Hz_Wcm2 * 1e-6) * H_ac_au
    ee, ve = np.linalg.eigh(H_tot[np.ix_(even4, even4)])
    eo, vo = np.linalg.eigh(H_tot[np.ix_(odd4, odd4)])
    dE_Hz = (ee[np.argmax(np.abs(ve[ip4, :]))] - eo[np.argmax(np.abs(vo[im4, :]))]) * 1e6
    print(f"  O(I^2) hyperpolarizability at U/h={U_MHz:.0f} MHz (I={I_Wcm2/1e3:.2f} kW/cm^2): Delta_nu = {dE_Hz:+.4f} Hz")


# =============================================================================
# 9. CONTRAST WITH m_F = 3/2 (N=1, m_N=0) CROSSING AT 3547.6 G
# =============================================================================
print("\n" + "=" * 78)
print("9. CONTRAST: m_F = 3/2 CROSSING AT 3547.55 G (N=1, m_N=0 STATE)")
print("=" * 78)
lp_Ap_32  = precompute_lines(vp_mF32, bas_mF32, Ep_mF32, 'Om32', B_Ap_0, g_Om_Ap,  Bc_mF32)
lm_Ap_32  = precompute_lines(vm_mF32, bas_mF32, Ep_mF32, 'Om32', B_Ap_0, g_Om_Ap,  Bc_mF32)
lp_A12_32 = precompute_lines(vp_mF32, bas_mF32, Ep_mF32, 'Pi12', B_A_0,  g_Om_A12, Bc_mF32, p_LD_MHz=p_A_0)
lm_A12_32 = precompute_lines(vm_mF32, bas_mF32, Ep_mF32, 'Pi12', B_A_0,  g_Om_A12, Bc_mF32, p_LD_MHz=p_A_0)
lp_A32_32 = precompute_lines(vp_mF32, bas_mF32, Ep_mF32, 'Om32', B_A_0,  g_Om_A32, Bc_mF32)
lm_A32_32 = precompute_lines(vm_mF32, bas_mF32, Ep_mF32, 'Om32', B_A_0,  g_Om_A32, Bc_mF32)
lp_B_32   = precompute_lines(vp_mF32, bas_mF32, Ep_mF32, 'Sig',  B_B_0,  0.0,      Bc_mF32, gamma_SR_MHz=gamma_B_0)
lm_B_32   = precompute_lines(vm_mF32, bas_mF32, Ep_mF32, 'Sig',  B_B_0,  0.0,      Bc_mF32, gamma_SR_MHz=gamma_B_0)

for M_test in (0.272, 0.200, 0.150):
    fn3 = make_model_III(M_Ap_val=M_test, lp_Ap_ov=lp_Ap_32, lm_Ap_ov=lm_Ap_32,
                         lp_A12_ov=lp_A12_32, lm_A12_ov=lm_A12_32,
                         lp_A32_ov=lp_A32_32, lm_A32_ov=lm_A32_32,
                         lp_B_ov=lp_B_32, lm_B_ov=lm_B_32)
    r3 = find_roots(fn3, 931.0, 932.90, 4000)
    attr3 = [r for r in r3 if r[1] > 0.0]
    broad3 = [r for r in attr3 if (1e7/r[0] - 10717.75)*c_cm_MHz/1e3 > 80.0]
    rep3  = [r for r in r3 if r[1] <= 0.0]
    desc_a = ", ".join(
        f"lam={lm:.4f} nm (det={(1e7/lm-10717.75)*c_cm_MHz/1e3:+.1f} GHz, alpha={am:+.1f} a.u., sens={abs(sl/am)*1e6:.1f} Hz/MHz)"
        for lm, am, sl in attr3
    ) if attr3 else "NONE (attractive far-blue zero vanishes!)"
    print(f"  mF=3/2 (1,0,-1/2) M_Ap={M_test:.3f}: {len(broad3)} broad-blue (>80 GHz), {len(attr3)} total attractive, {len(rep3)} repulsive -> {desc_a}")
    if M_test == 0.272:
        assert len(broad3) == 1
    else:
        assert len(broad3) == 0, f"Expected mF=3/2 broad attractive far-blue root to vanish at M_Ap={M_test}!"

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED. Total runtime: {time.time() - T_START:.2f} s")
print("=" * 78)
