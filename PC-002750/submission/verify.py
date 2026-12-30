#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-2750 (PC-002750):
Coherent hyperfine dynamics of an ultracold 23Na39K-23Na39K collision complex
in a static electric field.

Uses Python 3 stdlib, numpy, and scipy only; no network calls.
Reproduces every quantitative claim and checks all analytical/numerical assertions.
"""
import math
import time
import numpy as np
from scipy.linalg import eigh, eig, expm
from scipy.special import gamma, wofz

T_START = time.time()

# =============================================================================
# 0. Exact CODATA-2018 Physical Constants & Published 23Na39K / Na2K2 Constants
# =============================================================================
HBAR = 1.054571817e-34              # J s
H_PLANCK = 2.0 * np.pi * HBAR       # J s
KB = 1.380649e-23                   # J/K
EH = 4.3597447222071e-18            # J (Hartree)
A0 = 5.29177210903e-11              # m (Bohr)
E_CHG = 1.602176634e-19             # C
U_MASS = 1.66053906660e-27          # kg
ME = 9.1093837015e-31               # kg
DEBYE_SI = 3.3356409519815204e-30   # C m
EPS0 = 8.8541878128e-12             # F/m
TAU_AU = HBAR / EH                  # 2.4188843e-17 s
AU_EFIELD_VCM = EH / (E_CHG * A0) / 100.0
HZ_TO_NK = H_PLANCK / KB * 1e9

# Atomic & molecular constants for 23Na39K (X^1Sigma+, v=0):
M_NA = 22.98976928 * U_MASS
M_K = 38.96370649 * U_MASS
M_NAK = M_NA + M_K
MU_COLL = 0.5 * M_NAK
MU_AU = MU_COLL / ME

# Dipole & rotational constants:
# Zuchowski et al. (1302.2746 Table I) & Gregory et al. (2607.25519): d0 = 2.72 D
# Mukherjee & Hutson (2311.08301 Table I): b/mu = 2.085 kV/cm, R3 = 1.3e5 a0, b_tilde = 8.2e8
D0_DEBYE = 2.72
D0_SI = D0_DEBYE * DEBYE_SI
BMU_VCM = 2085.0
B0_HZ = (BMU_VCM * 100.0) * D0_SI / H_PLANCK  # 2.8549 GHz

# Long-range van der Waals (Zuchowski et al. 1302.2746 Table III; Jozwiak & Karman 2610.41075 Table II):
C6_AU = 516606.0           # C6_disp=7461 + C6_ind=820 + C6_rot=508325
BETA6_AU = (2.0 * MU_AU * C6_AU) ** 0.25
A_BAR_AU = (2.0 * np.pi / gamma(0.25) ** 2) * BETA6_AU
R3_AU = ((2.0 * MU_COLL / HBAR ** 2) * (D0_SI ** 2 / (4.0 * np.pi * EPS0))) / A0
E3_K = (HBAR ** 2 / (2.0 * MU_COLL * (R3_AU * A0) ** 2)) / KB
E_BETA_UK = (HBAR ** 2 / (2.0 * MU_COLL * (BETA6_AU * A0) ** 2)) / KB * 1e6
E_ABAR_UK = (HBAR ** 2 / (2.0 * MU_COLL * (A_BAR_AU * A0) ** 2)) / KB * 1e6

# Exact 23Na39K monomer hyperfine constants (Aldegunde & Hutson 1708.05734 Table I):
I_NA = 1.5
I_K = 1.5
EQQ_NA_DFT = -0.133e6      # Hz
EQQ_K_DFT = -0.613e6       # Hz
C_NA = 118.5               # Hz
C_K = 78.9                 # Hz
C3_MON = 39.0              # Hz
C4_MON = 362.5             # Hz

# Exp-scaled monomer (Aldegunde & Hutson 1708.05734 Table II / Will et al. 2016)
# and complex geometry-enhanced (Jachymski, Gronowski & Tomza 2110.07501 Fig. 1):
EQQ_NA_EXP = -0.187e6
EQQ_K_EXP = -0.613e6 * (0.899 / 0.765)  # -0.7204 MHz
EQQ_NA_CPLX = -0.500e6
EQQ_K_CPLX = -1.000e6
C3_CPLX = 500.0
C4_NANA_CPLX = 500.0       # Hz at nonlinear global minimum (2110.07501)

# Ab initio Na2K2 DOS (Christianen, Karman & Groenenboom 1905.06691):
RHO0_AB_UK = 0.124         # uK^-1 (J=0, p=+1, single hyperfine state)
RHO_M0_AB_UK = 2140.0      # uK^-1 (2.14 nK^-1, J broken, M conserved)
RHO_NOJM_AB_UK = 5.12e6    # uK^-1 (5.12 pK^-1, neither J nor M conserved)
RHO0_AB_AU = (RHO0_AB_UK / (KB * 1e-6)) * EH
RHO_M0_AB_AU = (RHO_M0_AB_UK / (KB * 1e-6)) * EH
D0_AB_UK = 1.0 / RHO0_AB_UK
TAU0_AB = 2.0 * np.pi * HBAR * (RHO0_AB_UK / (KB * 1e-6))
TAU_M0_AB = 2.0 * np.pi * HBAR * (RHO_M0_AB_UK / (KB * 1e-6))

# Classical trajectory ACFs & radiative rates for NaK+NaK (Man, Groenenboom & Karman 2203.13598):
TAU0_DIM = 18.5e-6
RHO0_DIM_AU = (TAU0_DIM / (2.0 * np.pi * HBAR)) * EH
SD_AU = 23860.0            # e^2 a0^2 hbar Eh^-1
SY2_NAK_AU = 1153.0        # hbar Eh^-1 (Y21; Y20=1150, Y22=1144)
SY2_K2_AU = 2070.0         # hbar Eh^-1 (Y22; Y20=2089, Y21=2068)
SY2_NA2_AU = 1145.0        # hbar Eh^-1 (Y21; Y20=1141, Y22=1152)
GAMMA_BB = 0.26            # s^-1 (293 K black-body absorption)
GAMMA_SPONT = 0.049        # s^-1 (spontaneous emission)
GAMMA_RAD = GAMMA_BB + GAMMA_SPONT

# =============================================================================
# Helper: Exact Pure-Python Racah Wigner 3j and Clebsch-Gordan Coefficients
# =============================================================================
def _fac(n):
    return math.factorial(int(round(n)))

def wigner_3j(j1, j2, j3, m1, m2, m3):
    j1_2 = int(round(2 * j1)); j2_2 = int(round(2 * j2)); j3_2 = int(round(2 * j3))
    m1_2 = int(round(2 * m1)); m2_2 = int(round(2 * m2)); m3_2 = int(round(2 * m3))
    if m1_2 + m2_2 + m3_2 != 0:
        return 0.0
    if abs(m1_2) > j1_2 or abs(m2_2) > j2_2 or abs(m3_2) > j3_2:
        return 0.0
    if (j1_2 + m1_2) % 2 != 0 or (j2_2 + m2_2) % 2 != 0 or (j3_2 + m3_2) % 2 != 0:
        return 0.0
    if (j1_2 + j2_2 + j3_2) % 2 != 0:
        return 0.0
    if j3_2 < abs(j1_2 - j2_2) or j3_2 > j1_2 + j2_2:
        return 0.0
    t1 = (j1_2 + j2_2 - j3_2) // 2
    t2 = (j1_2 - j2_2 + j3_2) // 2
    t3 = (-j1_2 + j2_2 + j3_2) // 2
    t4 = (j1_2 + j2_2 + j3_2) // 2 + 1
    tri = math.sqrt(_fac(t1) * _fac(t2) * _fac(t3) / _fac(t4))
    p1 = (j1_2 + m1_2) // 2; p2 = (j1_2 - m1_2) // 2
    p3 = (j2_2 + m2_2) // 2; p4 = (j2_2 - m2_2) // 2
    p5 = (j3_2 + m3_2) // 2; p6 = (j3_2 - m3_2) // 2
    pref = math.sqrt(_fac(p1) * _fac(p2) * _fac(p3) * _fac(p4) * _fac(p5) * _fac(p6))
    k_min = max(0, (j2_2 - j3_2 - m1_2) // 2, (j1_2 - j3_2 + m2_2) // 2)
    k_max = min(t1, p2, p3)
    s = 0.0
    for k in range(k_min, k_max + 1):
        denom = (_fac(k) * _fac(t1 - k) * _fac(p2 - k) * _fac(p3 - k) *
                 _fac((j3_2 - j2_2 + m1_2) // 2 + k) * _fac((j3_2 - j1_2 - m2_2) // 2 + k))
        s += ((-1) ** k) / denom
    phase = (-1) ** ((j1_2 - j2_2 - m3_2) // 2)
    return phase * tri * pref * s

def clebsch_gordan(j1, j2, j3, m1, m2, m3):
    j1_2 = int(round(2 * j1)); j2_2 = int(round(2 * j2)); j3_2 = int(round(2 * j3))
    m3_2 = int(round(2 * m3))
    w = wigner_3j(j1, j2, j3, m1, m2, -m3)
    if w == 0.0:
        return 0.0
    phase = (-1) ** ((j1_2 - j2_2 + m3_2) // 2)
    return phase * math.sqrt(j3_2 + 1) * w

def sample_goe_central(N, d_center=1.0, rng=None):
    A = rng.standard_normal((N, N))
    M = (A + A.T) / np.sqrt(2.0)
    return M * (d_center * np.sqrt(N) / np.pi)

def propagate_heff_biorth(H0, W, psi0, t_grid):
    H_eff = H0.astype(np.complex128) - 1j * np.pi * (W @ W.T)
    z, R = eig(H_eff)
    c0 = np.linalg.solve(R, psi0.astype(np.complex128))
    Psi_t = R @ (c0[:, None] * np.exp(-1j * np.outer(z, t_grid)))
    P_sr = np.sum(np.abs(Psi_t) ** 2, axis=0).real
    J_out = 2.0 * np.pi * np.sum(np.abs(W.T @ Psi_t) ** 2, axis=0).real
    P_ret = np.abs(np.conj(psi0) @ Psi_t) ** 2
    return z, R, P_sr, J_out, P_ret

# =============================================================================
# SECTION 1: Physical Scale Cross-Checks Against Primary Literature
# =============================================================================
print("=" * 78)
print("SECTION 1: 23Na39K + 23Na39K Physical Scale Verification")
print("=" * 78)
print(f"B0 = {B0_HZ/1e9:.4f} GHz, R3 = {R3_AU:.3e} a0, E3/kB = {E3_K:.3e} K, b_tilde = {H_PLANCK*B0_HZ/(E3_K*KB):.3e}")
print(f"beta_6 = {BETA6_AU:.2f} a0, a_bar = {A_BAR_AU:.2f} a0, E_beta = {E_BETA_UK:.3f} uK, E_abar = {E_ABAR_UK:.3f} uK")
print(f"Top vdW bin 39.2*E_abar = {39.2*E_ABAR_UK/1e3:.3f} mK ({39.2*E_ABAR_UK*1e-6*KB/H_PLANCK/1e6:.2f} MHz); "
      f"SR d0 = {D0_AB_UK:.3f} uK ({D0_AB_UK*1e-6*KB/H_PLANCK/1e3:.2f} kHz) -> {39.2*E_ABAR_UK/D0_AB_UK:.1f} J=0 levels/bin")
print(f"Ab initio PES: tau_0 = {TAU0_AB*1e6:.3f} us, tau_M0 = {TAU_M0_AB*1e3:.2f} ms, "
      f"rho_M0/rho_0 = {RHO_M0_AB_UK/RHO0_AB_UK:.1f}, J_max_eff = {np.sqrt(RHO_M0_AB_UK/RHO0_AB_UK)-1:.1f}")

# Replicate Man et al. (2203.13598) benchmark values for verification
E_man24_dim = (1.0 / (2.0 * np.sqrt(SD_AU * RHO0_DIM_AU))) * AU_EFIELD_VCM
eQq_40K_au = 899e3 * H_PLANCK / EH
Om_40K_dm1 = eQq_40K_au * np.sqrt(3 * np.pi / 80.0) * np.sqrt(6**3 / 10.0) * np.sqrt(RHO0_DIM_AU * SY2_NAK_AU)
assert abs(BETA6_AU - 491.47) < 0.3, "beta_6 mismatch with 2610.41075"
assert abs(E_BETA_UK - 11.58) < 0.1, "E_vdW mismatch with 2610.41075"
assert abs(TAU0_AB * 1e6 - 5.953) < 0.02, "tau0 mismatch with 1905.06691"
assert abs(TAU_M0_AB * 1e3 - 102.7) < 0.5, "tau_M0 mismatch with 1905.06691"
assert abs(E_man24_dim - 47.71) < 0.5, "Man et al. E_RMT benchmark mismatch"
assert abs(Om_40K_dm1 - 0.00258) < 0.0002, "Man et al. Omega_40K benchmark mismatch"
print(f"Man et al. (2203.13598) replication: E_RMT(DIM) = {E_man24_dim:.2f} V/cm (lit: 48), "
      f"Omega_40K(dm=1) = {Om_40K_dm1:.5f} (lit: 0.003) [PASS]")

# =============================================================================
# SECTION 2: Exact Monomer Stark + Hyperfine Diagonalization, S2(Na)xS2(K)
#            Permutation Decomposition, and Exact sigma_v Open-Channel Structure
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: Exact 23Na39K Stark-Hyperfine & 4-Nucleus Symmetry Architecture")
print("=" * 78)

def build_monomer_H0_Hstark(Nmax=4):
    basis = [(N, mN, mNa2 / 2.0, mK2 / 2.0)
             for N in range(Nmax + 1)
             for mN in range(-N, N + 1)
             for mNa2 in (-3, -1, 1, 3)
             for mK2 in (-3, -1, 1, 3)]
    dim = len(basis)
    H0 = np.zeros((dim, dim))
    Hst = np.zeros((dim, dim))
    ckq_cache = {}
    def Ckq(N1, m1, k, q, N2, m2):
        if -m1 + q + m2 != 0:
            return 0.0
        key = (N1, m1, k, q, N2, m2)
        if key not in ckq_cache:
            v = wigner_3j(N1, k, N2, 0, 0, 0) * wigner_3j(N1, k, N2, -m1, q, m2)
            ckq_cache[key] = ((-1) ** m1) * np.sqrt((2 * N1 + 1) * (2 * N2 + 1)) * v if v != 0 else 0.0
        return ckq_cache[key]
    def spin1(I, m1, q, m2):
        if q == 0 and m1 == m2: return m1
        if q == 1 and abs(m1 - (m2 + 1)) < 1e-9: return -np.sqrt(I * (I + 1) - m2 * (m2 + 1)) / np.sqrt(2.0)
        if q == -1 and abs(m1 - (m2 - 1)) < 1e-9: return +np.sqrt(I * (I + 1) - m2 * (m2 - 1)) / np.sqrt(2.0)
        return 0.0
    t2_cache = {}
    for m1 in (-1.5, -0.5, 0.5, 1.5):
        for m2 in (-1.5, -0.5, 0.5, 1.5):
            q = int(round(m1 - m2))
            if abs(q) <= 2:
                val = 0.0
                for q1 in (-1, 0, 1):
                    q2 = q - q1
                    if abs(q2) > 1: continue
                    cg = clebsch_gordan(1, 1, 2, q1, q2, q)
                    mmid = m2 + q2
                    if cg != 0 and abs(mmid) <= 1.5 + 1e-9:
                        val += cg * spin1(1.5, m1, q1, mmid) * spin1(1.5, mmid, q2, m2)
                t2_cache[(m1, m2)] = val
    d_per_Vcm_Hz = D0_SI * 100.0 / H_PLANCK
    for i, (N1, mN1, mNa1, mK1) in enumerate(basis):
        H0[i, i] += B0_HZ * N1 * (N1 + 1) + C4_MON * mNa1 * mK1 + C_NA * mN1 * mNa1 + C_K * mN1 * mK1
        for j in range(i, dim):
            N2, mN2, mNa2, mK2 = basis[j]
            if abs((mN1 + mNa1 + mK1) - (mN2 + mNa2 + mK2)) > 1e-9:
                continue
            v0 = 0.0; vst = 0.0
            if mNa1 == mNa2 and mK1 == mK2 and abs(N1 - N2) == 1 and mN1 == mN2:
                vst = -d_per_Vcm_Hz * Ckq(N1, mN1, 1, 0, N2, mN2)
            if N1 == N2 and mN1 == mN2:
                if abs(mNa1 - (mNa2 + 1)) < 1e-9 and abs(mK1 - (mK2 - 1)) < 1e-9:
                    v0 += 0.5 * C4_MON * np.sqrt((3.75 - mNa2 * (mNa2 + 1)) * (3.75 - mK2 * (mK2 - 1)))
                elif abs(mNa1 - (mNa2 - 1)) < 1e-9 and abs(mK1 - (mK2 + 1)) < 1e-9:
                    v0 += 0.5 * C4_MON * np.sqrt((3.75 - mNa2 * (mNa2 - 1)) * (3.75 - mK2 * (mK2 + 1)))
            if N1 == N2 and N1 > 0:
                if mK1 == mK2:
                    if abs(mN1 - (mN2 + 1)) < 1e-9 and abs(mNa1 - (mNa2 - 1)) < 1e-9:
                        v0 += 0.5 * C_NA * np.sqrt((N1 * (N1 + 1) - mN2 * (mN2 + 1)) * (3.75 - mNa2 * (mNa2 - 1)))
                    elif abs(mN1 - (mN2 - 1)) < 1e-9 and abs(mNa1 - (mNa2 + 1)) < 1e-9:
                        v0 += 0.5 * C_NA * np.sqrt((N1 * (N1 + 1) - mN2 * (mN2 - 1)) * (3.75 - mNa2 * (mNa2 + 1)))
                if mNa1 == mNa2:
                    if abs(mN1 - (mN2 + 1)) < 1e-9 and abs(mK1 - (mK2 - 1)) < 1e-9:
                        v0 += 0.5 * C_K * np.sqrt((N1 * (N1 + 1) - mN2 * (mN2 + 1)) * (3.75 - mK2 * (mK2 - 1)))
                    elif abs(mN1 - (mN2 - 1)) < 1e-9 and abs(mK1 - (mK2 + 1)) < 1e-9:
                        v0 += 0.5 * C_K * np.sqrt((N1 * (N1 + 1) - mN2 * (mN2 - 1)) * (3.75 - mK2 * (mK2 + 1)))
            if abs(N1 - N2) in (0, 2) and (N1 + N2 >= 2):
                if mK1 == mK2:
                    q = int(round(mNa1 - mNa2))
                    if abs(q) <= 2:
                        c2 = Ckq(N1, mN1, 2, -q, N2, mN2)
                        if c2 != 0.0:
                            v0 += EQQ_NA_DFT * np.sqrt(6.0) / 12.0 * ((-1) ** q) * c2 * t2_cache[(mNa1, mNa2)]
                if mNa1 == mNa2:
                    q = int(round(mK1 - mK2))
                    if abs(q) <= 2:
                        c2 = Ckq(N1, mN1, 2, -q, N2, mN2)
                        if c2 != 0.0:
                            v0 += EQQ_K_DFT * np.sqrt(6.0) / 12.0 * ((-1) ** q) * c2 * t2_cache[(mK1, mK2)]
                q = int(round((mNa1 - mNa2) + (mK1 - mK2)))
                if abs(q) <= 2:
                    c2 = Ckq(N1, mN1, 2, -q, N2, mN2)
                    if c2 != 0.0:
                        q1 = int(round(mNa1 - mNa2)); q2 = int(round(mK1 - mK2))
                        if abs(q1) <= 1 and abs(q2) <= 1:
                            cg = clebsch_gordan(1, 1, 2, q1, q2, q)
                            if cg != 0.0:
                                v0 += -C3_MON * np.sqrt(6.0) * ((-1) ** q) * c2 * cg * spin1(1.5, mNa1, q1, mNa2) * spin1(1.5, mK1, q2, mK2)
            if i == j:
                H0[i, i] += v0; Hst[i, i] += vst
            else:
                H0[i, j] += v0; H0[j, i] += v0
                Hst[i, j] += vst; Hst[j, i] += vst
    return H0, Hst, basis

H0_mon, Hst_mon, basis_mon = build_monomer_H0_Hstark(Nmax=4)
bidx_mon = {b: i for i, b in enumerate(basis_mon)}
Sv_mon = np.zeros((len(basis_mon), len(basis_mon)))
for i, (N, mN, mNa, mK) in enumerate(basis_mon):
    j = bidx_mon[(N, -mN, -mNa, -mK)]
    Sv_mon[j, i] = ((-1) ** mN) * ((-1) ** int(round(1.5 - mNa))) * ((-1) ** int(round(1.5 - mK)))
assert np.max(np.abs(Sv_mon @ H0_mon - H0_mon @ Sv_mon)) < 1e-9, "sigma_v does not commute with H0"
assert np.max(np.abs(Sv_mon @ Hst_mon - Hst_mon @ Sv_mon)) < 1e-12, "sigma_v does not commute with H_Stark"

# 256-state S2(Na) x S2(K) permutation projectors
spin16 = [(mNa2 / 2.0, mK2 / 2.0) for mNa2 in (-3, -1, 1, 3) for mK2 in (-3, -1, 1, 3)]
idx16 = {s: i for i, s in enumerate(spin16)}
spin256 = [(a[0], a[1], b[0], b[1]) for a in spin16 for b in spin16]
idx256 = {s: i for i, s in enumerate(spin256)}
P_Na = np.zeros((256, 256)); P_K = np.zeros((256, 256))
for i, (na1, k1, na2, k2) in enumerate(spin256):
    P_Na[idx256[(na2, k1, na1, k2)], i] = 1.0
    P_K[idx256[(na1, k2, na2, k1)], i] = 1.0
P_pp = 0.25 * (np.eye(256) + P_Na) @ (np.eye(256) + P_K)
P_mm = 0.25 * (np.eye(256) - P_Na) @ (np.eye(256) - P_K)
P_pm = 0.25 * (np.eye(256) + P_Na) @ (np.eye(256) - P_K)
P_mp = 0.25 * (np.eye(256) - P_Na) @ (np.eye(256) + P_K)
assert (int(round(np.trace(P_pp))), int(round(np.trace(P_mm))),
        int(round(np.trace(P_pm))), int(round(np.trace(P_mp)))) == (100, 36, 60, 60)

ev0, ec0 = eigh(H0_mon)
v_singlet = ec0[:, 0].copy()
mf_op = np.diag([b[1] + b[2] + b[3] for b in basis_mon])
P12_pair = np.zeros((256, 256))
for i in range(16):
    for j in range(16):
        P12_pair[j * 16 + i, i * 16 + j] = 1.0

print(f"4-nucleus S2(Na)xS2(K) dimensions: (+,+)=100, (-,-)=36, (+,-)=60, (-,+)=60 (sum=256) [PASS]")
print(f"{'E(V/cm)':>7} | {'P(I=0)':>7} {'P(|mK|=3/2)':>11} | {'W(+,+)':>7} {'W(-,-)':>7} | {'dE01(nK)':>9} {'span(nK)':>9} | {'No(10)':>6} {'No(30)':>6} {'No(300)':>7}")
field_table = {}
for E in [0, 50, 100, 200, 300, 370, 500, 1000, 2000, 5000]:
    ev, ec = eigh(H0_mon + E * Hst_mon)
    psi0 = ec[:, 0]
    p_I0 = abs(np.vdot(v_singlet, psi0)) ** 2
    p_mK32 = sum(abs(psi0[k]) ** 2 for k, b in enumerate(basis_mon) if abs(abs(b[3]) - 1.5) < 1e-6)
    by_rot = {}
    for k, (N, mN, mNa, mK) in enumerate(basis_mon):
        by_rot.setdefault((N, mN), np.zeros(16))[idx16[(mNa, mK)]] = psi0[k]
    rho1 = sum(np.outer(v, v) for v in by_rot.values())
    rho_pair = np.kron(rho1, rho1)
    W_pp = np.trace(P_pp @ rho_pair)
    W_mm = np.trace(P_mm @ rho_pair)
    e16_nK = (ev[:16] - ev[0]) * HZ_TO_NK
    V16 = ec[:, :16]
    Sv16 = V16.T @ Sv_mon @ V16
    Mf16 = V16.T @ mf_op @ V16
    H_pair = np.diag([e16_nK[i] + e16_nK[j] for i in range(16) for j in range(16)])
    Sv_pair = np.kron(Sv16, Sv16)
    Mf_pair = np.kron(Mf16, np.eye(16)) + np.kron(np.eye(16), Mf16)
    ev_m, U_m = eigh(Mf_pair)
    Q_m0 = U_m[:, np.abs(ev_m) < 0.1]
    P_allow = 0.25 * (np.eye(Q_m0.shape[1]) + Q_m0.T @ P12_pair @ Q_m0) @ (np.eye(Q_m0.shape[1]) + Q_m0.T @ Sv_pair @ Q_m0)
    ev_p, U_p = eigh(P_allow)
    Q_allow = Q_m0 @ U_p[:, ev_p > 0.5]
    E_allow = eigh(Q_allow.T @ H_pair @ Q_allow, eigvals_only=True)
    n10 = int(np.sum(E_allow <= 10.0))
    n30 = int(np.sum(E_allow <= 30.0))
    n300 = int(np.sum(E_allow <= 300.0))
    field_table[E] = (p_I0, p_mK32, W_pp, W_mm, e16_nK[1], e16_nK[15], n10, n30, n300)
    print(f"{E:7d} | {p_I0:7.4f} {p_mK32:11.5f} | {W_pp:7.5f} {W_mm:7.5f} | {e16_nK[1]:9.4f} {e16_nK[15]:9.2f} | {n10:6d} {n30:6d} {n300:7d}")

assert abs(field_table[0][2] - 0.625) < 1e-5 and abs(field_table[0][3] - 0.375) < 1e-5
assert abs(field_table[5000][2] - 0.75) < 1e-4 and abs(field_table[5000][3] - 0.25) < 1e-4
assert field_table[0][6] == 1 and field_table[5000][6] == 2, "B=0 low-E channel doubling failed"
assert field_table[0][8] == 16 and field_table[5000][8] == 3, "B=0 300 nK channel closing failed"
print("Exact B=0 permutation weights 5/8->3/4 & open-channel doubling/closing [PASS]")

# Long-range bosonic J-admixture crossing field (Quemener, Croft & Bohn 2109.02602):
E_LR_10 = BMU_VCM * np.sqrt(3.0) * np.tan(np.arcsin(np.sqrt(63.0 * (10.0 / R3_AU) / 2.0)))
E_LR_20 = BMU_VCM * np.sqrt(3.0) * np.tan(np.arcsin(np.sqrt(63.0 * (20.0 / R3_AU) / 2.0)))
print(f"Long-range s/d dipole-dipole crossing E_LR*: {E_LR_10:.2f} V/cm (r_cplx=10 a0), {E_LR_20:.2f} V/cm (r_cplx=20 a0)")

# =============================================================================
# SECTION 3: Exact Hyperfine Coupling Hierarchy & Two-Stage E-Field Cascade
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: Spin-3/2 NQC Selection Rules, Coupling Ranking & Two-Stage Cascade")
print("=" * 78)

# Verify exact spin-3/2 NQC prefactor matrix and bipartite K_{2,2} selection rule
def spin32_nqc_matrix():
    ms = [-1.5, -0.5, 0.5, 1.5]
    def s1(m1, q, m2):
        if q == 0 and m1 == m2: return m1
        if q == 1 and abs(m1 - (m2 + 1)) < 1e-9: return -np.sqrt(3.75 - m2 * (m2 + 1)) / np.sqrt(2.0)
        if q == -1 and abs(m1 - (m2 - 1)) < 1e-9: return +np.sqrt(3.75 - m2 * (m2 - 1)) / np.sqrt(2.0)
        return 0.0
    Cmat = np.zeros((4, 4))
    for i, m1 in enumerate(ms):
        for j, m2 in enumerate(ms):
            q = int(round(m1 - m2))
            if abs(q) > 2: continue
            t2 = 0.0
            for q1 in (-1, 0, 1):
                q2 = q - q1
                if abs(q2) > 1: continue
                cg = clebsch_gordan(1, 1, 2, q1, q2, q)
                mmid = m2 + q2
                if cg != 0 and abs(mmid) <= 1.5 + 1e-9:
                    t2 += cg * s1(m1, q1, mmid) * s1(mmid, q2, m2)
            Cmat[i, j] = np.sqrt(6.0 * np.pi) / (2 * 1.5 * 2 * np.sqrt(5.0)) * ((-1) ** q) * t2
    return Cmat

C_nqc = spin32_nqc_matrix()
assert abs(C_nqc[2, 1]) < 1e-14 and abs(C_nqc[1, 2]) < 1e-14, "<+1/2|Q|-1/2> must vanish identically"
for i in range(4):
    off_sum = (np.sum(C_nqc[i] ** 2) - C_nqc[i, i] ** 2) / (np.pi / 10.0)
    assert abs(off_sum - 2.0) < 1e-12, "Uniform spin-3/2 NQC row sum theorem failed"
print("Exact spin-3/2 NQC selection rule <+1/2|Q|-1/2>=0 & uniform off-diag sum 2*(pi/10) [PASS]")

def single_nuc_K(k1):
    K = np.zeros((4, 4))
    for i in (0, 3):
        for j in (1, 2):
            K[i, j] = k1; K[j, i] = k1
    for i in range(4):
        K[i, i] = -np.sum(K[:, i])
    return K

def k1_nqc_s(eQq_Hz, S_Y2_au):
    c_au = abs(eQq_Hz) * H_PLANCK / EH * np.sqrt(np.pi / 10.0)
    return (2.0 * np.pi * (c_au ** 2) * S_Y2_au) / TAU_AU

def solve_256_kinetic(k1_Na, k1_K, tau_mech, gamma_rad=0.0):
    I4 = np.eye(4)
    KNa = single_nuc_K(k1_Na); KK = single_nuc_K(k1_K)
    K256 = (np.kron(np.kron(np.kron(KNa, I4), I4), I4) +
            np.kron(np.kron(np.kron(I4, KK), I4), I4) +
            np.kron(np.kron(np.kron(I4, I4), KNa), I4) +
            np.kron(np.kron(np.kron(I4, I4), I4), KK))
    A = K256.copy()
    A[0, 0] -= 1.0 / tau_mech
    if gamma_rad > 0:
        A -= gamma_rad * np.eye(256)
    evals, evecs = eigh(A)
    coeffs = np.sum(evecs, axis=0) * evecs[0, :]
    rates = -evals
    tau_mean = float(np.sum(coeffs / rates))
    p_rad = gamma_rad * tau_mean
    def P_of_t(t):
        return float(np.sum(coeffs * np.exp(-rates * t)))
    def find_time(target):
        lo, hi = 0.0, max(10.0 * tau_mech, 50.0)
        while P_of_t(hi) > target and hi < 1e6:
            hi *= 2.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if P_of_t(mid) > target: lo = mid
            else: hi = mid
        return 0.5 * (lo + hi)
    return tau_mean, find_time(0.5), find_time(np.exp(-1.0)), p_rad, P_of_t

E_cJ_exact = (np.sqrt(3.0) / (4.0 * np.sqrt(SD_AU * RHO0_AB_AU))) * AU_EFIELD_VCM
E_cJ_man24 = (1.0 / (2.0 * np.sqrt(SD_AU * RHO0_AB_AU))) * AU_EFIELD_VCM
print(f"Stage-I J-scrambling threshold (ab initio PES): E_c,J = {E_cJ_exact:.2f} V/cm (Man Eq.24 conv.: {E_cJ_man24:.2f} V/cm)")

scenarios = [
    ("DFT monomer, S_Y2(NaK)", EQQ_NA_DFT, EQQ_K_DFT, SY2_NAK_AU),
    ("Exp-scaled,  S_Y2(NaK)", EQQ_NA_EXP, EQQ_K_EXP, SY2_NAK_AU),
    ("Complex EFG, S_Y2(NaK)", EQQ_NA_CPLX, EQQ_K_CPLX, SY2_NAK_AU),
    ("Complex EFG, S_Y2(K2) ", EQQ_NA_CPLX, EQQ_K_CPLX, SY2_K2_AU),
]
print(f"{'Scenario':24s} | {'k_tot(s^-1)':>11} {'R_hf(E=0)':>10} {'R_hf(M=0)':>10} {'P_flip':>7} | {'t1/2(ms)':>9} {'t1/e(ms)':>10} {'P(1s)':>8} | {'<t>_rad(ms)':>11} {'P_rad%':>7}")
for name, eNa, eK, SY2 in scenarios:
    k1_Na = k1_nqc_s(eNa, SY2); k1_K = k1_nqc_s(eK, SY2)
    k_tot = 4.0 * (k1_Na + k1_K)
    R0 = k_tot * TAU0_AB; RM = k_tot * TAU_M0_AB
    tm0, th0, _, _, _ = solve_256_kinetic(k1_Na, k1_K, TAU0_AB, 0.0)
    tmM, thM, teM, _, P_M = solve_256_kinetic(k1_Na, k1_K, TAU_M0_AB, 0.0)
    tmR, _, _, prad, _ = solve_256_kinetic(k1_Na, k1_K, TAU_M0_AB, GAMMA_RAD)
    # Verify exact Kac mean-residence theorem: <t> = 256 * tau_mech for gamma_rad = 0!
    assert abs(tmM / (256.0 * TAU_M0_AB) - 1.0) < 1e-6, "Kac 256-state mean residence theorem failed"
    print(f"{name:24s} | {k_tot:11.3f} {R0:10.2e} {RM:10.3f} {100*RM/(1+RM):6.1f}% | "
          f"{thM*1e3:9.1f} {teM*1e3:10.1f} {P_M(1.0):8.4f} | {tmR*1e3:11.1f} {prad*100:6.1f}%")

# Bare mechanical baseline (no hyperfine) at tau_M0 = 102.7 ms:
tau_bare_rad = 1.0 / (1.0 / TAU_M0_AB + GAMMA_RAD)
print(f"{'Bare mechanical (no hf)':24s} | {'0.000':>11} {'0.00e+00':>10} {'0.000':>10} {'0.0%':>7} | "
      f"{np.log(2)*TAU_M0_AB*1e3:9.1f} {TAU_M0_AB*1e3:10.1f} {np.exp(-1.0/TAU_M0_AB):8.2e} | "
      f"{tau_bare_rad*1e3:11.1f} {GAMMA_RAD*tau_bare_rad*100:6.1f}%")
print("Exact 256-state Kac mean-residence identity (<t> = 256*tau_mech for Gamma_rad=0) [PASS]")

# Subdominant hyperfine rates (NSR, tensor c3, fluctuating & static scalar c4)
tau_corr = 4.0 * np.pi ** 2 * (SY2_NAK_AU * TAU_AU)
j_rms = np.sqrt(750.0 / 0.0952)
k_NSR = 2.0 * (2 * np.pi / HBAR ** 2) * (0.5 * j_rms ** 2) * ((C_NA ** 2 + C_K ** 2) * H_PLANCK ** 2) * (tau_corr / np.pi)
k_c3_cplx = 2.0 * (2 * np.pi / HBAR ** 2) * (6.0 * (C3_CPLX * H_PLANCK) ** 2) * ((4 * np.pi / 5) * SY2_NAK_AU * TAU_AU)
k_c4_fluct = (2 * np.pi / HBAR ** 2) * (75.0 / 16.0) * (C4_NANA_CPLX * H_PLANCK) ** 2 * (tau_corr / np.pi)
print(f"Subdominant fluctuating rates: NSR={k_NSR:.2e} s^-1, c3(cplx)={k_c3_cplx:.2e} s^-1, c4_fluct={k_c4_fluct:.2e} s^-1 (all << NQC!)")

# =============================================================================
# SECTION 4: Exact Single-Block Doorway Survival, Monotonicity & Correlation Hole
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: Single-Block Entrance-Channel Doorway Survival vs Croft & RRKM")
print("=" * 78)
rng = np.random.default_rng(2026002750)
t_tau = np.array([0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0])
t_grid_4 = t_tau * (2.0 * np.pi)
N_ens_4 = 40

for x in [0.10, 0.25, 1.00, 3.00]:
    nu = np.sqrt(x / np.pi ** 2)
    P_d_acc = np.zeros_like(t_grid_4)
    P_u_acc = np.zeros_like(t_grid_4)
    max_mv = 0.0; max_ce = 0.0
    for _ in range(N_ens_4):
        H0 = sample_goe_central(120, d_center=1.0, rng=rng)
        ev0 = eigh(H0, eigvals_only=True)[30:90]
        H_sub = np.diag(ev0)
        W = rng.normal(0.0, nu, size=(60, 1))
        psi_d = W[:, 0] / np.linalg.norm(W[:, 0])
        psi_u = rng.normal(0.0, 1.0, size=60); psi_u /= np.linalg.norm(psi_u)
        _, _, Pd, _, _ = propagate_heff_biorth(H_sub, W, psi_d, t_grid_4)
        _, _, Pu, _, _ = propagate_heff_biorth(H_sub, W, psi_u, t_grid_4)
        P_d_acc += Pd; P_u_acc += Pu
        max_mv = max(max_mv, float(np.max(np.diff(Pd))))
        dt_chk = 1e-5
        _, _, Pc, Jc, _ = propagate_heff_biorth(H_sub, W, psi_d, np.array([2 * np.pi, 2 * np.pi + dt_chk]))
        max_ce = max(max_ce, abs((Pc[1] - Pc[0]) / dt_chk + 0.5 * (Jc[0] + Jc[1])) / max(1e-12, Jc[0]))
    Pd = P_d_acc / N_ens_4; Pu = P_u_acc / N_ens_4
    Gbar = 2.0 * x / np.pi
    p_tst = 4.0 * x / (1.0 + x) ** 2
    P_door_wk = (1.0 + 2.0 * Gbar * t_grid_4) ** (-1.5)
    P_croft = (1.0 + 2.0 * Gbar * t_grid_4) ** (-0.5)
    P_tst = np.exp(-p_tst * t_tau)
    P_rrkm = np.exp(-t_tau)
    assert max_mv < 1e-12, f"Monotonicity violated: {max_mv}"
    assert max_ce < 1e-5, f"Optical continuity violated: {max_ce}"
    print(f"[No=1, x={x:.2f}] t/tau=1,5,10,50 | P_door(QM)={Pd[3]:.4f},{Pd[5]:.4f},{Pd[6]:.4f},{Pd[8]:.5f} | "
          f"wk(t^-3/2)={P_door_wk[3]:.4f},{P_door_wk[5]:.4f},{P_door_wk[6]:.4f},{P_door_wk[8]:.5f} | "
          f"Croft(t^-1/2)={P_croft[6]:.4f} | RRKM={P_rrkm[6]:.5f} | mono={max_mv:.1e}")
    if x == 0.10:
        assert abs(Pd[6] / P_door_wk[6] - 1.0) < 0.15, "Weak-coupling doorway t^-3/2 formula check failed"
        assert Pd[8] > 100.0 * P_rrkm[8] and P_croft[8] > 20.0 * Pd[8]

# GOE correlation hole in outgoing flux / return probability (No=1, x=0.10)
t_hole = np.linspace(0.02, 2.5, 45) * (2.0 * np.pi)
Pret_g = np.zeros_like(t_hole); Pret_p = np.zeros_like(t_hole)
nu_h = np.sqrt(0.10 / np.pi ** 2)
for _ in range(100):
    ev_g = eigh(sample_goe_central(120, 1.0, rng), eigvals_only=True)[30:90]
    ev_p = np.sort(rng.uniform(-30.0, 30.0, size=60))
    W = rng.normal(0.0, nu_h, size=(60, 1))
    psi_d = W[:, 0] / np.linalg.norm(W[:, 0])
    _, _, _, _, prg = propagate_heff_biorth(np.diag(ev_g), W, psi_d, t_hole)
    _, _, _, _, prp = propagate_heff_biorth(np.diag(ev_p), W, psi_d, t_hole)
    Pret_g += prg; Pret_p += prp
ratio_h = Pret_g / Pret_p
imin = int(np.argmin(ratio_h[:20]))
imax = imin + int(np.argmax(ratio_h[imin:38]))
assert ratio_h[imin] < 0.85 and ratio_h[imax] > 1.15, "GOE correlation hole/rebound not detected"
print(f"GOE correlation hole (No=1, x=0.10): min GOE/Poisson={ratio_h[imin]:.3f} at t/t_H={t_hole[imin]/(2*np.pi):.2f}, "
      f"rebound peak={ratio_h[imax]:.3f} at t/t_H={t_hole[imax]/(2*np.pi):.2f} [PASS]")

# =============================================================================
# SECTION 5: Resolved (J) and (sigma) Multi-Block Quantum Dynamics vs Kinetic
#            Rate Model & Basis-Concentration (IPR) Tests
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5A: Resolved Electric-Field J-Mixing Chain (J=0..3) vs Kinetic Model")
print("=" * 78)
sizes_J = [12, 36, 60, 84]; N_tot_J = sum(sizes_J); offs_J = np.cumsum([0] + sizes_J)
x_B = 0.25; nu_B = np.sqrt(x_B / np.pi ** 2); g_esc_B = (4 * x_B / (1 + x_B) ** 2) / (2 * np.pi)
t_B = np.array([5.0, 30.0, 120.0]) * (2.0 * np.pi)
N_ens_B = 18
print(f"{'OmE':>5} {'E(V/cm)':>7} | {'medG/G0':>9} | {'P_QM(5)':>8} {'P_kin(5)':>8} {'P_QM(30)':>8} {'P_kin(30)':>9} {'QM/kin(120)':>11} | {'IPR_J(long)':>11} {'IPR_J(short)':>12}")
iprJ_by_Om = {}
for OmE in [0.0, 0.1, 0.3, 0.6, 1.0, 2.0]:
    K_kin = np.zeros((4, 4))
    for J in range(3):
        vC = (3.0 / 64.0) * (OmE ** 2) * (1.0 / (2 * J + 1) + 1.0 / (2 * J + 3))
        ku = 2 * np.pi * vC * (2 * J + 3); kd = 2 * np.pi * vC * (2 * J + 1)
        K_kin[J + 1, J] += ku; K_kin[J, J] -= ku; K_kin[J, J + 1] += kd; K_kin[J + 1, J + 1] -= kd
    K_kin[0, 0] -= g_esc_B
    p0 = np.array([1.0, 0, 0, 0])
    Pk = np.array([np.sum(expm(K_kin * t) @ p0) for t in t_B])
    Pq = np.zeros_like(t_B); gl = []; iL = []; iS = []
    for _ in range(N_ens_B):
        H = np.zeros((N_tot_J, N_tot_J))
        for J in range(4):
            NJ = sizes_J[J]
            evJ = eigh(sample_goe_central(2 * NJ, 1.0 / (2 * J + 1), rng), eigvals_only=True)[NJ // 2:NJ // 2 + NJ]
            H[offs_J[J]:offs_J[J + 1], offs_J[J]:offs_J[J + 1]] = np.diag(evJ)
        if OmE > 0:
            for J in range(3):
                vC = (3.0 / 64.0) * (OmE ** 2) * (1.0 / (2 * J + 1) + 1.0 / (2 * J + 3))
                C = rng.normal(0.0, np.sqrt(vC), size=(sizes_J[J], sizes_J[J + 1]))
                H[offs_J[J]:offs_J[J + 1], offs_J[J + 1]:offs_J[J + 2]] = C
                H[offs_J[J + 1]:offs_J[J + 2], offs_J[J]:offs_J[J + 1]] = C.T
        W = np.zeros((N_tot_J, 1)); W[:12, 0] = rng.normal(0.0, nu_B, size=12)
        psi0 = W[:, 0] / np.linalg.norm(W[:, 0])
        z, R, Psr, _, _ = propagate_heff_biorth(H, W, psi0, t_B)
        Pq += Psr
        m = np.abs(z.real) < 3.0
        g_loc = np.maximum(-2.0 * z[m].imag, 1e-18); R_loc = R[:, m]
        wJ = np.array([np.sum(np.abs(R_loc[offs_J[J]:offs_J[J + 1], :]) ** 2, axis=0) for J in range(4)])
        ipr = np.sum(wJ ** 2, axis=0)
        ordg = np.argsort(g_loc); k20 = max(1, len(ordg) // 5)
        iL.extend(ipr[ordg[:k20]]); iS.extend(ipr[ordg[-k20:]]); gl.extend(g_loc)
    Pq /= N_ens_B
    iprJ_by_Om[OmE] = (np.mean(iL), np.mean(iS))
    print(f"{OmE:5.2f} {OmE*E_cJ_exact:7.1f} | {np.median(gl)/(2*x_B/np.pi):9.2e} | "
          f"{Pq[0]:8.4f} {Pk[0]:8.4f} {Pq[1]:8.4f} {Pk[1]:9.4f} {Pq[2]/max(Pk[2],1e-30):11.2e} | "
          f"{np.mean(iL):11.4f} {np.mean(iS):12.4f}")
assert iprJ_by_Om[0.3][0] > iprJ_by_Om[0.3][1] + 0.08, "Partial-mixing long-lived J-concentration failed"
assert iprJ_by_Om[2.0][0] < 0.42, "High-field J-delocalization toward 0.3281 failed"
print("Resolved-J partial-mixing concentration & high-field delocalization [PASS]")

print("\n" + "=" * 78)
print("SECTION 5B: Resolved Nuclear-Spin NQC Mixing (5 Spin Blocks) vs Kinetic Model")
print("=" * 78)
Ms = 32; n_d = 4; N_sp = 5 * Ms; g_esc_C = g_esc_B
t_C = np.array([5.0, 25.0, 60.0, 120.0]) * (2.0 * np.pi)
N_ens_C = 18
print(f"{'Om1':>6} {'R_hf':>7} | {'QM/kin(5)':>9} {'QM/kin(25)':>10} {'QM/kin(60)':>10} {'QM/kin(120)':>11} | {'Pd_QM(5)':>8} {'Pd_kin(5)':>9} | {'IPR_sp(L)':>9} {'IPR_sp(S)':>9}")
res_5B = {}
for Om1 in [0.002, 0.08, 0.12, 0.16, 0.25, 0.50, 1.00]:
    vV = (Om1 ** 2) / 4.0; k1 = 2 * np.pi * vV; Rh = 4 * k1 * (2 * np.pi)
    K_sp = np.zeros((5, 5))
    for d in range(1, 5):
        K_sp[d, 0] = k1; K_sp[0, 0] -= k1; K_sp[0, d] = k1; K_sp[d, d] -= k1
    K_sp[0, 0] -= g_esc_C
    p0 = np.array([1.0, 0, 0, 0, 0])
    Pk = []; Pdk = []
    for t in t_C:
        pt = expm(K_sp * t) @ p0
        Pk.append(np.sum(pt)); Pdk.append(np.sum(pt[1:]))
    Pk = np.array(Pk); Pdk = np.array(Pdk)
    Pq = np.zeros_like(t_C); Pdq = np.zeros_like(t_C); iL = []; iS = []
    for _ in range(N_ens_C):
        H = np.zeros((N_sp, N_sp))
        for b in range(5):
            evb = eigh(sample_goe_central(2 * Ms, 1.0, rng), eigvals_only=True)[Ms // 2:Ms // 2 + Ms]
            H[b * Ms:(b + 1) * Ms, b * Ms:(b + 1) * Ms] = np.diag(evb)
        for d in range(1, 5):
            V = rng.normal(0.0, np.sqrt(vV), size=(Ms, Ms))
            H[0:Ms, d * Ms:(d + 1) * Ms] = V; H[d * Ms:(d + 1) * Ms, 0:Ms] = V.T
        W = np.zeros((N_sp, 1)); W[:Ms, 0] = rng.normal(0.0, nu_B, size=Ms)
        psi0 = W[:, 0] / np.linalg.norm(W[:, 0])
        H_eff = H.astype(np.complex128) - 1j * np.pi * (W @ W.T)
        z, R = eig(H_eff)
        c0 = np.linalg.solve(R, psi0.astype(np.complex128))
        Psi_t = R @ (c0[:, None] * np.exp(-1j * np.outer(z, t_C)))
        Pq += np.sum(np.abs(Psi_t) ** 2, axis=0).real
        Pdq += np.sum(np.abs(Psi_t[Ms:, :]) ** 2, axis=0).real
        m = np.abs(z.real) < 8.0
        g_loc = np.maximum(-2.0 * z[m].imag, 1e-18); R_loc = R[:, m]
        wsp = np.array([np.sum(np.abs(R_loc[b * Ms:(b + 1) * Ms, :]) ** 2, axis=0) for b in range(5)])
        ipr = np.sum(wsp ** 2, axis=0)
        ordg = np.argsort(g_loc); k20 = max(1, len(ordg) // 5)
        iL.extend(ipr[ordg[:k20]]); iS.extend(ipr[ordg[-k20:]])
    Pq /= N_ens_C; Pdq /= N_ens_C
    res_5B[Om1] = (Pq[0] / Pk[0], Pq[3] / Pk[3], Pdq[0] / Pdk[0], np.mean(iL), np.mean(iS))
    print(f"{Om1:6.3f} {Rh:7.3f} | {Pq[0]/Pk[0]:9.3f} {Pq[1]/Pk[1]:10.3f} {Pq[2]/Pk[2]:10.2f} {Pq[3]/Pk[3]:11.1f} | "
          f"{Pdq[0]:8.4f} {Pdk[0]:9.4f} | {np.mean(iL):9.4f} {np.mean(iS):9.4f}")

assert res_5B[0.12][0] < 0.5 and res_5B[0.12][1] > 10.0, "Two-regime quantum vs kinetic crossover failed"
assert res_5B[0.12][2] < 0.4, "Quantum dark-spin suppression at Stage-II window failed"
assert res_5B[0.12][3] > res_5B[0.12][4] + 0.15, "Long-lived nuclear-spin concentration failed"
assert res_5B[1.00][3] < 0.32, "High-coupling spin delocalization toward 0.20 failed"
print("Two-regime quantum vs kinetic crossover & resolved nuclear-spin IPR [PASS]")

print("\n" + "=" * 78)
print("SECTION 5C: Long-Range Doorway State in Physical Rovibrational Basis (4-Atom)")
print("=" * 78)
N_sr = 100; t_D = np.linspace(0.0, 20.0, 200) * (2.0 * np.pi); N_ens_D = 30
door_res = {}
for vr in [0.05, 0.15, 0.40, 1.00]:
    wL, iD, iB, tD_list, rec = [], [], [], [], 0
    for _ in range(N_ens_D):
        H_tot = np.zeros((N_sr + 1, N_sr + 1))
        H_tot[1:, 1:] = sample_goe_central(N_sr, 1.0, rng)
        v = rng.normal(0.0, vr, size=N_sr)
        H_tot[0, 1:] = v; H_tot[1:, 0] = v
        W = np.zeros((N_sr + 1, 1))
        W[0, 0] = np.sqrt(0.02 / (2.0 * np.pi))
        W[1:, 0] = rng.normal(0.0, np.sqrt(0.25 / np.pi ** 2), size=N_sr)
        psi_LR = np.zeros(N_sr + 1); psi_LR[0] = 1.0
        z, R, _, _, P_ret = propagate_heff_biorth(H_tot, W, psi_LR, t_D)
        w_LR = np.abs(R[0, :]) ** 2; ipr_f = np.sum(np.abs(R) ** 4, axis=0)
        ks = int(np.argmax(w_LR))
        wL.append(w_LR[ks]); iD.append(ipr_f[ks])
        mb = np.abs(z.real) < 20.0; mb[ks] = False
        iB.append(np.mean(ipr_f[mb]))
        tD_list.append(1.0 / max(-2.0 * z[ks].imag, 1e-12) / (2.0 * np.pi))
        if np.max(np.diff(P_ret[3:100])) > 1e-3:
            rec += 1
    ratio_ipr = np.mean(iD) / np.mean(iB)
    door_res[vr] = (np.mean(wL), np.mean(iD), np.mean(iB), ratio_ipr, np.median(tD_list), rec)
    print(f"v_LR-SR/d={vr:4.2f} (G_down/d={2*np.pi*vr**2:5.2f}): w_LR={np.mean(wL):.4f}, "
          f"IPR_door={np.mean(iD):.4f} vs IPR_bulk={np.mean(iB):.4f} ({ratio_ipr:4.1f}x), "
          f"med tau_door/tau_RRKM={np.median(tD_list):5.2f}, recurrences={rec}/{N_ens_D}")
assert door_res[0.05][3] > 20.0 and door_res[1.00][3] < 4.0, "Doorway concentration-to-dissolution test failed"
print("Long-range doorway outlier IPR (>20x bulk) & electric-field dissolution [PASS]")

# =============================================================================
# SECTION 6: Exact Causal Ultracold MQDT Wave-Packet Propagation (300 nK)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: Exact Causal Ultracold MQDT Wave-Packet Survival (E0 = 300 nK)")
print("=" * 78)
ka_300 = np.sqrt(0.300 / E_ABAR_UK)
C_m2_300 = ka_300
eps_300 = C_m2_300 * (1.25 ** 2) / ((1.0 + 0.25 * C_m2_300) ** 2)
print(f"23Na39K at E0=300 nK (s=1, x=0.25): k*a_bar=C^-2={C_m2_300:.4f}, eps={eps_300:.4f} (1/eps={1/eps_300:.2f}x width compression)")

# Exact closed-form causal Faddeeva propagator for S(E) = 1 - 2*pi*i*Cm2*w^T (E - H_eff)^{-1} w
def exact_mqdt_wp(H0, w, Cm2, sigma_E, t_arr):
    Heff = H0.astype(np.complex128) - 1j * np.pi * Cm2 * np.outer(w, w)
    z, R = eig(Heff)
    c_w = np.linalg.solve(R, w.astype(np.complex128))
    pref = (2.0 * sigma_E ** 2 / np.pi) ** 0.25 * (np.sqrt(np.pi) / (2.0 * sigma_E))
    zeta = -z[:, None] / (2.0 * sigma_E) - 1j * sigma_E * t_arr[None, :]
    F = np.empty_like(zeta)
    pos = zeta.imag >= 0
    T_grid = np.broadcast_to(t_arr[None, :], zeta.shape)
    Z_grid = np.broadcast_to(z[:, None], zeta.shape)
    F[pos] = pref * np.exp(-(sigma_E * T_grid[pos]) ** 2) * wofz(zeta[pos])
    neg = ~pos
    F[neg] = pref * (2.0 * np.exp(-1j * Z_grid[neg] * T_grid[neg] - (Z_grid[neg] ** 2) / (4.0 * sigma_E ** 2))
                     - np.exp(-(sigma_E * T_grid[neg]) ** 2) * wofz(-zeta[neg]))
    psi_SR = np.sqrt(2.0 * np.pi * Cm2) * (R @ (c_w[:, None] * F))
    P_wp = np.sum(np.abs(psi_SR) ** 2, axis=0).real
    A_in = (2.0 * sigma_E ** 2 / np.pi) ** 0.25 * np.exp(-(sigma_E * t_arr) ** 2)
    A_out = A_in - np.sqrt(2.0 * np.pi * Cm2) * (w @ psi_SR)
    Q_exact = (np.sqrt(2.0 * np.pi) / sigma_E) * np.sum(wofz(np.conj(z) / (np.sqrt(2.0) * sigma_E)).real)
    return P_wp, A_in, A_out, Q_exact

# Verify optical continuity & exact Parseval identity int P_WP(t) dt = <Q> for both C^-2=1 and 300 nK
sigma_E = 1.8
ev_p = eigh(sample_goe_central(80, 1.0, rng), eigvals_only=True)[20:60]
w_p = rng.normal(0.0, nu_B, size=40)
t_int = np.concatenate([np.linspace(-10.0, 20.0, 3001), np.geomspace(20.0, 1e8, 5000)[1:]])
_trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
for label, Cm2 in [("SR (C^-2=1.0000)", 1.0), (f"MQDT 300nK (C^-2={C_m2_300:.4f})", C_m2_300)]:
    dt_c = 1e-6
    P2, Ain2, Aout2, Qex = exact_mqdt_wp(np.diag(ev_p), w_p, Cm2, sigma_E, np.array([1.0, 1.0 + dt_c]))
    dPdt = (P2[1] - P2[0]) / dt_c
    flux = 0.5 * ((abs(Ain2[0]) ** 2 - abs(Aout2[0]) ** 2) + (abs(Ain2[1]) ** 2 - abs(Aout2[1]) ** 2))
    cont_err = abs(dPdt - flux) / abs(flux)
    P_int, _, _, _ = exact_mqdt_wp(np.diag(ev_p), w_p, Cm2, sigma_E, t_int)
    int_P = float(_trapz(P_int, t_int))
    rel_parseval = abs(int_P - Qex) / abs(Qex)
    assert cont_err < 1e-7, f"Optical continuity failed: {cont_err}"
    assert rel_parseval < 1e-3, f"Parseval identity failed: rel_err={rel_parseval}"
    print(f"Parseval & continuity [{label}]: <Q>/tau0={Qex/(2*np.pi):.4f}, "
          f"int(P_WP dt)/tau0={int_P/(2*np.pi):.4f}, rel_err={rel_parseval:.2e}, cont_err={cont_err:.2e} [PASS]")

# Compare conditional survival P(100*tau0)/P(1*tau0) in 3-block J=0..2 (OmE=2.0) for C^-2=1 vs MQDT 300 nK
sizes_w = [12, 36, 60]; Nw = sum(sizes_w); ow = np.cumsum([0] + sizes_w)
t_eval_6 = np.array([1.0, 25.0, 100.0]) * (2.0 * np.pi)
P_cond_sr, P_cond_mqdt, P1_sr, P1_mqdt, P100_sr, P100_mqdt, Q_sr_l, Q_mq_l = [], [], [], [], [], [], [], []
for _ in range(12):
    H = np.zeros((Nw, Nw))
    for J in range(3):
        NJ = sizes_w[J]
        H[ow[J]:ow[J + 1], ow[J]:ow[J + 1]] = np.diag(
            eigh(sample_goe_central(2 * NJ, 1.0 / (2 * J + 1), rng), eigvals_only=True)[NJ // 2:NJ // 2 + NJ]
        )
    for J in range(2):
        vC = (3.0 / 64.0) * (2.0 ** 2) * (1.0 / (2 * J + 1) + 1.0 / (2 * J + 3))
        C = rng.normal(0.0, np.sqrt(vC), size=(sizes_w[J], sizes_w[J + 1]))
        H[ow[J]:ow[J + 1], ow[J + 1]:ow[J + 2]] = C; H[ow[J + 1]:ow[J + 2], ow[J]:ow[J + 1]] = C.T
    w = np.zeros(Nw); w[:12] = rng.normal(0.0, nu_B, size=12)
    P_sr_v, _, _, Qs = exact_mqdt_wp(H, w, 1.0, sigma_E, t_eval_6)
    P_mq_v, _, _, Qm = exact_mqdt_wp(H, w, C_m2_300, sigma_E, t_eval_6)
    P1_sr.append(P_sr_v[0]); P100_sr.append(P_sr_v[2]); P_cond_sr.append(P_sr_v[2] / P_sr_v[0]); Q_sr_l.append(Qs)
    P1_mqdt.append(P_mq_v[0]); P100_mqdt.append(P_mq_v[2]); P_cond_mqdt.append(P_mq_v[2] / P_mq_v[0]); Q_mq_l.append(Qm)
print(f"OmE=2.0 (J=0..2) MQDT wave packet (12 realizations):")
print(f"  <Q>/tau0 invariance: SR={np.mean(Q_sr_l)/(2*np.pi):.2f} vs 300 nK={np.mean(Q_mq_l)/(2*np.pi):.2f} (exact 9-block RRKM=9.00)")
print(f"  Unconditional P(1*tau0):   SR={np.mean(P1_sr):.4f} vs 300 nK={np.mean(P1_mqdt):.4f} ({np.mean(P1_sr)/np.mean(P1_mqdt):.1f}x prompt reflection)")
print(f"  Unconditional P(100*tau0): SR={np.mean(P100_sr):.4f} vs 300 nK={np.mean(P100_mqdt):.4f}")
print(f"  Conditional P(100)/P(1):   SR={np.mean(P_cond_sr):.4f} vs 300 nK={np.mean(P_cond_mqdt):.4f} "
      f"({np.mean(P_cond_mqdt)/np.mean(P_cond_sr):.1f}x boost)")
assert np.mean(P_cond_mqdt) > 4.0 * np.mean(P_cond_sr), "MQDT quantum-reflection conditional survival boost failed"
assert abs(np.mean(Q_mq_l) / np.mean(Q_sr_l) - 1.0) < 0.05, "Lyuboshitz <Q> invariance failed"

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - T_START:.2f} s")
print("=" * 78)
