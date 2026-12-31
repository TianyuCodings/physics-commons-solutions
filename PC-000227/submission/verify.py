#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000227 (Revised Submission):
"Reconciling hypertriton lifetimes with its Lambda separation energy"

Self-contained (Python 3 stdlib + numpy + scipy only; zero network or file I/O).
Computes ALL three mesonic hypertriton decay channels (3He pi-, pd pi-, ppn pi-,
plus pi0 via Delta I = 1/2) directly from the coupled-channel separable 3-body
Faddeev equations with rank-1 separable Yamaguchi NN (3S1 & 1S0) + Hermitian
rank-1 3N force, explicit Sigma-NN (31S0) admixtures in all three channels,
B_Lambda-dependent spectator pi-d (s+p-wave strong + Coulomb) and bracketed
short-range continuum pion FSI, and B_Lambda-dependent non-pionic decay.

Verifies:
  1. Exact 64-dim 3N spin-isospin algebra, T_3N=3/2 selection rule, and Gazda typo audit.
  2. Analytic audits of GG19 Frullani limit, Gazda polynomial turnover, and #12585 B_L->0 defect.
  3. 3N calibration (2-body B_3H, 3NF B_3H, a_1/2, a_3/2, B_3He), 3-body optical theorem below
     breakup, above-breakup contour invariance, partial-wave/quadrature convergence, Kamada 1998
     & Gazda 2024 benchmarks, Sigma-NN shape sensitivity, exact free-Lambda limit
     tau(B_Lambda -> 0+) = 263.2 ps, and full systematic uncertainty sweeps for Framework I
     (NLO13/19 r_Ld=2.78 fm) & Framework II (Gazda-matched).
  4. 2026 global experimental combinations, MAMI 4_Lambda H anchor shift, joint (tau, R3)
     consistency tests, extreme-uncertainty stress tests, weak-decay-only B_Lambda inference,
     and LHC Run 3 / STAR BES-II R_3 discrimination forecast.
"""

import functools
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy import interpolate, optimize, stats
from scipy.special import sici

_ORIG_LEGGAUSS = np.polynomial.legendre.leggauss


@functools.lru_cache(maxsize=64)
def leggauss_cached(n):
    return _ORIG_LEGGAUSS(n)


np.polynomial.legendre.leggauss = leggauss_cached

T0_START = time.time()

# ==============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS (CODATA / PDG 2024 / AME2020 / Gazda 2024)
# ==============================================================================
HBAR_C = 197.3269804          # MeV fm
HBAR_PS = 6.582119569e-10     # MeV ps
HBAR_NS = HBAR_PS * 1e-3      # MeV ns
ALPHA_EM = 1.0 / 137.035999   # fine-structure constant
GF_MPI2 = 2.21e-7             # Gazda 2024 / Kamada 1998 convention

M_L = 1115.683                # MeV (Lambda)
M_SM = 1197.449               # MeV (Sigma^-)
M_P = 938.27208816            # MeV (proton)
M_N_NEUT = 939.56542052       # MeV (neutron)
M_N = 938.91875               # MeV (charge-averaged nucleon)
B_D = 2.224575                # MeV (deuteron)
M_D = 1875.61294257           # MeV (2H, AME2020)
M_3HE = 2808.39160743         # MeV (3He, AME2020)
M_3H = 2808.92113298          # MeV (3H, AME2020)
M_4HE = 3727.3794066          # MeV (4He, AME2020)
M_PIM = 139.57039             # MeV (pi^-)
M_PI0 = 134.9768              # MeV (pi^0)
M_PI = 138.04                 # MeV (charge-averaged pion, Gazda 2024 / Kamada 1998)
DELTA_M = M_L - M_N           # 176.76425 MeV

B_3H = 8.48180                # MeV (3H binding energy)
B_3HE = 7.71804               # MeV (3He binding energy)
B_PD = B_3HE - B_D            # 5.493465 MeV
GAMMA_D = np.sqrt(M_N * B_D)  # 45.702 MeV
MU_LD = M_L * M_D / (M_L + M_D)
MU_ND = M_N * M_D / (M_N + M_D)

TAU_L = 263.2                 # +/- 2.0 ps (PDG 2024)
SIG_TAU_L = 2.0               # ps
GAMMA_L_GHZ = 1e3 / TAU_L     # 3.799392 GHz
ALPHA_M = 0.732               # BESIII / PDG 2024 Lambda -> p pi- asymmetry
A_L = 1.024                   # Gazda 2024 / BESIII
B_L_AMP = -9.431              # Gazda 2024 / BESIII
A_SM = 1.364                  # Gazda 2024 (from tau_{Sigma^-} = 147.9 ps)
C_SIG_OP = (1.0 / np.sqrt(2.0)) * (A_SM / A_L)  # +0.941923...
DELTA_NP_167 = 0.023          # 1.5% non-mesonic + 0.8% pion absorption at B_L=0.167 MeV

# Free Lambda decay kinematics (charge-averaged pion mass)
KBAR_L = np.sqrt(2.0) * np.sqrt(-np.sqrt(M_N**2 * (M_N**2 + 2*DELTA_M*M_N + M_PI**2)) + M_N**2 + DELTA_M*M_N)
OM_L = np.sqrt(M_PI**2 + KBAR_L**2)
X_PC = (1.0 - np.sqrt(1.0 - ALPHA_M**2)) / ALPHA_M
F_PV = 1.0 / (1.0 + X_PC**2)
F_PC = X_PC**2 / (1.0 + X_PC**2)
NORM_L = M_N * KBAR_L / (M_N + OM_L)


def quad(a, b):
    return float(np.sqrt(a**2 + b**2))


# ==============================================================================
# SECTION 1: EXACT 64-DIMENSIONAL 3N SPIN-ISOSPIN ALGEBRA FOR LAMBDA & SIGMA-NN
# ==============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: EXACT 64-DIM 3N SPIN-ISOSPIN LAMBDA / SIGMA-NN THEOREM & AUDITS")
    print("=" * 78)

    def idx3(t1, s1, t2, s2, t3, s3):
        return 16 * (2 * t1 + s1) + 4 * (2 * t2 + s2) + (2 * t3 + s3)

    def make_perm(perm):
        P = np.zeros((64, 64))
        for i1 in range(4):
            for i2 in range(4):
                for i3 in range(4):
                    old = [i1, i2, i3]
                    new = [old[perm[0]], old[perm[1]], old[perm[2]]]
                    P[16 * new[0] + 4 * new[1] + new[2], 16 * i1 + 4 * i2 + i3] = 1.0
        return P

    P13 = make_perm([2, 1, 0])
    P23 = make_perm([0, 2, 1])
    Pcyc = make_perm([1, 2, 0]) + make_perm([2, 0, 1])

    def cg_1_half(m1, m2, I):
        M = m1 + m2
        if abs(M) > I + 1e-9:
            return 0.0
        if abs(I - 1.5) < 1e-9:
            return np.sqrt((1.5 + M) / 3.0) if m2 > 0 else np.sqrt((1.5 - M) / 3.0)
        return -np.sqrt((1.5 - M) / 3.0) if m2 > 0 else np.sqrt((1.5 + M) / 3.0)

    # Exact Delta I = 1/2 S-wave Sigma -> N pi amplitudes with A(Sigma+ -> n pi+) = 0
    A32_sig, A12_sig = np.sqrt(2.0), -1.0 / np.sqrt(2.0)

    def amp_sig(mS, mN, mpi):
        if abs((mN + mpi) - (mS - 0.5)) > 1e-9:
            return 0.0
        return (A32_sig * cg_1_half(mpi, mN, 1.5) * cg_1_half(mS, -0.5, 1.5)
                + A12_sig * cg_1_half(mpi, mN, 0.5) * cg_1_half(mS, -0.5, 0.5))

    assert abs(amp_sig(+1, -0.5, +1)) < 1e-14
    assert abs(amp_sig(-1, -0.5, -1) - np.sqrt(2.0)) < 1e-14
    assert abs(amp_sig(0, +0.5, -1) - 1.0) < 1e-14

    spin_1 = [(0, 0, 1, np.sqrt(2 / 3)), (0, 1, 0, -np.sqrt(1 / 6)), (1, 0, 0, -np.sqrt(1 / 6))]
    spin_0 = [(0, 1, 0, 1 / np.sqrt(2)), (1, 0, 0, -1 / np.sqrt(2))]
    t12_0 = [(0, 1, 1 / np.sqrt(2)), (1, 0, -1 / np.sqrt(2))]
    t12_1 = {+1: [(0, 0, 1.0)], 0: [(0, 1, 1 / np.sqrt(2)), (1, 0, 1 / np.sqrt(2))], -1: [(1, 1, 1.0)]}

    def make_3N_basis(S12, T12, Ttot, MT):
        v = np.zeros(64)
        sp = spin_1 if S12 == 1 else spin_0
        if T12 == 0:
            t3 = 0 if MT > 0 else 1
            for t1, t2, ct in t12_0:
                for s1, s2, s3, cs in sp:
                    v[idx3(t1, s1, t2, s2, t3, s3)] += ct * cs
        else:
            for m12 in (+1, 0, -1):
                for m3, t3 in [(+0.5, 0), (-0.5, 1)]:
                    if abs(m12 + m3 - MT) > 1e-9:
                        continue
                    cg = cg_1_half(m12, m3, Ttot)
                    for t1, t2, ct in t12_1[m12]:
                        for s1, s2, s3, cs in sp:
                            v[idx3(t1, s1, t2, s2, t3, s3)] += cg * ct * cs
        return v

    # Exact Faddeev recoupling matrix Lambda_{ab} = <xi_a | P123 + P132 | xi_b>
    xi_t = make_3N_basis(1, 0, 0.5, +0.5)
    xi_s = make_3N_basis(0, 1, 0.5, +0.5)
    Lam_chk = np.array([[np.vdot(v1, Pcyc @ v2) for v2 in (xi_t, xi_s)] for v1 in (xi_t, xi_s)])
    assert np.allclose(Lam_chk, [[0.5, -1.5], [-1.5, 0.5]], atol=1e-14)
    print(f"  [PASS] Exact 3N Faddeev spin-isospin recoupling matrix Lambda(S=1/2,T=1/2) = [[+0.5, -1.5], [-1.5, +0.5]]")

    def build_ket(which, mpi, J=0.5, op="PV", axis="z"):
        v = np.zeros(64, dtype=complex)
        sig_mat = {
            "x": np.array([[0, 1], [1, 0]], dtype=complex),
            "y": np.array([[0, -1j], [1j, 0]], dtype=complex),
            "z": np.array([[1, 0], [0, -1]], dtype=complex),
        }[axis]
        if which == "L":
            spin = spin_1 if abs(J - 0.5) < 1e-9 else [(0, 0, 0, 1.0)]
            for mN, t3 in [(+0.5, 0), (-0.5, 1)]:
                if abs(mN + mpi + 0.5) > 1e-9:
                    continue
                amp = -np.sqrt(3.0) * cg_1_half(mpi, mN, 0.5)
                for t1, t2, ci in t12_0:
                    for s1, s2, s3, cs in spin:
                        if op == "PV":
                            v[idx3(t1, s1, t2, s2, t3, s3)] += amp * ci * cs
                        else:
                            for s3p in (0, 1):
                                v[idx3(t1, s1, t2, s2, t3, s3p)] += amp * ci * cs * sig_mat[s3p, s3]
        else:
            for mS, cT in [(-1, +1 / np.sqrt(3)), (0, -1 / np.sqrt(3)), (+1, +1 / np.sqrt(3))]:
                for mN, t3 in [(+0.5, 0), (-0.5, 1)]:
                    amp = amp_sig(mS, mN, mpi)
                    if abs(amp) < 1e-12:
                        continue
                    for t1, t2, ci in t12_1[-mS]:
                        for s1, s2, s3, cs in spin_0:
                            v[idx3(t1, s1, t2, s2, t3, s3)] += cT * amp * ci * cs
        return v

    # 1A. Rayet-Dalitz exchange weights
    for J, pv_exp, pc_exp in [(0.5, +0.5, -5.0 / 6.0), (1.5, -1.0, -1.0 / 3.0)]:
        vLm, vL0 = build_ket("L", -1, J=J), build_ket("L", 0, J=J)
        pv_r = np.real(np.vdot(vLm, -(P13 + P23) @ vLm) + np.vdot(vL0, -(P13 + P23) @ vL0)) / np.real(np.vdot(vLm, vLm) + np.vdot(vL0, vL0))
        d_pc = e_pc = 0.0
        for mpi in (-1, 0):
            for ax in ("x", "y", "z"):
                vp = build_ket("L", mpi, J=J, op="PC", axis=ax)
                d_pc += np.real(np.vdot(vp, vp))
                e_pc += np.real(np.vdot(vp, -(P13 + P23) @ vp))
        assert abs(pv_r - pv_exp) < 1e-14 and abs(e_pc / d_pc - pc_exp) < 1e-14
        print(f"  [PASS] Rayet-Dalitz J={J:.1f}: PV exch/dir = {pv_r:+.6f}, PC exch/dir = {e_pc/d_pc:+.6f}")

    # 1B. Exact SU(2) T_3N=3/2 selection rule & exact operator ratio +1/sqrt(2) in BOTH pi- and pi0!
    for label, mpi, MT in [("pi- (3He/ppn)", -1, +0.5), ("pi0 (3H/pnn)", 0, -0.5)]:
        vL = build_ket("L", mpi); vS = build_ket("S", mpi)
        xt = make_3N_basis(1, 0, 0.5, MT)
        xs = make_3N_basis(0, 1, 0.5, MT)
        x32 = make_3N_basis(0, 1, 1.5, MT)
        proj_32 = abs(np.vdot(x32, vS))
        rat_op = np.real(np.vdot(xs, vS) / np.vdot(xt, vL))
        assert proj_32 < 1e-14 and abs(rat_op - 1.0 / np.sqrt(2.0)) < 1e-14 and abs(np.vdot(vL, vS)) < 1e-14
        print(f"  [PASS] {label:14s}: <T=3/2|v_S> = {proj_32:.1e}, <xi_s|v_S>/<xi_t|v_L> = {rat_op:+.6f} (+1/sqrt(2)), <v_L|v_S>=0")

    # 1C. Relativistic A_{Sigma^-} normalization & Cauchy-Schwarz proof of Gazda PRC24 Eqs. (10)/(A1)/(A3) typo
    k_sm = np.sqrt((M_SM**2 + M_N_NEUT**2 - M_PIM**2)**2 - 4 * M_SM**2 * M_N_NEUT**2) / (2 * M_SM)
    a2_sm = (M_SM + M_N_NEUT)**2 - M_PIM**2
    G_sm_exp = (HBAR_PS / 147.9) * 0.9985
    A_sm_req = np.sqrt(G_sm_exp / ((GF_MPI2**2) * (k_sm / (8 * np.pi * M_SM**2)) * a2_sm)) / np.sqrt(2.0)
    assert abs(A_sm_req - A_SM) < 0.005

    M_bar = 0.5 * (M_L + M_N)
    c0_3he = (GF_MPI2**2) * (3.0 * 114.4 / np.pi) * (2809.0 / (2809.0 + 179.3)) / HBAR_NS
    f_pv_3he = A_L**2 / (A_L**2 + (1.0 / 9.0) * B_L_AMP**2 * (114.4 / (2 * M_bar))**2)
    F1_max = np.sqrt(0.4645 * 0.0014)
    # Unconditional Cauchy-Schwarz upper bound (requiring only Gamma_PC >= 0):
    te_half = 0.5 * A_SM * np.sqrt(c0_3he / 1.219) * F1_max
    te_invsq2 = (1.0 / np.sqrt(2.0)) * A_SM * np.sqrt(c0_3he / 1.219) * F1_max
    drop_half_uncond = 2.0 * te_half - te_half**2
    drop_invsq2_uncond = 2.0 * te_invsq2 - te_invsq2**2
    drop_half_fpv = 2.0 * np.sqrt(f_pv_3he) * te_half - te_half**2
    drop_invsq2_fpv = 2.0 * np.sqrt(f_pv_3he) * te_invsq2 - te_invsq2**2
    assert drop_half_fpv < drop_half_uncond < 0.0911 < drop_invsq2_fpv < drop_invsq2_uncond
    print(f"  [PASS] Relativistic A_Sigma- = {A_sm_req:.4f} (Gazda: 1.364); Cauchy-Schwarz max drop (uncond / exact f_PV={f_pv_3he:.4f}):")
    print(f"         c=1/2 -> {drop_half_uncond*100:.2f}% / {drop_half_fpv*100:.2f}% (<9.11%), c=1/sqrt(2) -> {drop_invsq2_uncond*100:.2f}% / {drop_invsq2_fpv*100:.2f}%")


# ==============================================================================
# SECTION 2: ANALYTIC AUDITS OF PRIOR WORK & PREVIOUS #12585 B_L -> 0 DEFECT
# ==============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: ANALYTIC AUDITS (GG19 FRULLANI, GAZDA TURNOVER, #12585 B_L->0)")
    print("=" * 78)

    # 2A. Exact Frullani reproduction of Gal-Garcilazo (2019, 1811.03842 Table 2)
    def gg19_ratio(k_L, k_N, b_L, b_N, b_pi, f_q, q_MeV=114.4):
        q = q_MeV / HBAR_C
        p = (2.0 / 3.0) * q
        b_eff = (2.0 / 3.0) * b_pi
        terms = [(+1.0, k_N + k_L), (-1.0, k_N + b_L), (-1.0, b_N + k_L), (+1.0, b_N + b_L)]
        F_PW = sum(c * np.arctan(p / A) / p for c, A in terms)
        dF_DW = (f_q / (2.0 / 3.0)) * sum(c * np.log((A + b_eff) / (A - 1j * p)) for c, A in terms)
        return float(abs((F_PW + dF_DW) / F_PW)**2)

    r_3Z = gg19_ratio(0.068, 0.420, 1.2, 1.2, 0.806, 0.180, q_MeV=114.4)
    r_Nd = gg19_ratio(0.068, 0.068, 1.2, 1.2, 1.626, 0.225, q_MeV=114.4)
    r_Nd_lim114 = gg19_ratio(1e-5, 1e-5, 1.2, 1.2, 1.626, 0.225, q_MeV=114.4)
    r_Nd_lim96 = gg19_ratio(1e-5, 1e-5, 1.2, 1.2, 1.626, 0.225, q_MeV=96.0)
    assert abs(r_3Z - 1.097) < 0.001 and abs(r_Nd - 1.119) < 0.001
    assert r_Nd_lim114 > 1.06 and r_Nd_lim96 > 1.07
    print(f"  [PASS] GG19 Table 2 Frullani audit: pi+3Z={r_3Z:.4f} (1.097), pi+N+d={r_Nd:.4f} (1.119)")
    print(f"         Free-Lambda limit (kappa->0): {r_Nd_lim114:.4f} (114.4 MeV), {r_Nd_lim96:.4f} (96 MeV) != 1.000 (pi-N3 double counting)")

    # 2B. Gazda et al. (2020/2024) polynomial extrapolation turnover audit
    BL20 = np.array([0.069, 0.135, 0.159]); G20 = np.array([0.975, 1.197, 1.265])
    a20, b20 = np.linalg.lstsq(np.column_stack([np.sqrt(BL20), BL20]), G20, rcond=None)[0]
    Bmax20 = (-a20 / (2 * b20))**2
    G20_410 = a20 * np.sqrt(0.410) + b20 * 0.410
    G20_523 = a20 * np.sqrt(0.523) + b20 * 0.523

    BL24 = np.array([0.066, 0.135, 0.161, 0.167]); G24 = np.array([0.944, 1.180, 1.253, 1.276])
    a24, b24 = np.linalg.lstsq(np.column_stack([np.sqrt(BL24), BL24]), G24, rcond=None)[0]
    Bmax24 = (-a24 / (2 * b24))**2
    G24_410 = a24 * np.sqrt(0.410) + b24 * 0.410
    G24_523 = a24 * np.sqrt(0.523) + b24 * 0.523
    tau24_410 = 0.978 * (2.0 / 3.0) * 0.35 / G24_410 * 1e3
    assert abs(G20_410 - 1.403) < 0.001 and G20_523 < G20_410
    assert abs(tau24_410 - 158.0) < 0.6 and G24_523 < G24_410
    print(f"  [PASS] Gazda polynomial turnover: PLB20 peak={Bmax20*1e3:.1f} keV (G(410)={G20_410:.3f}>G(523)={G20_523:.3f}); PRC24 peak={Bmax24*1e3:.1f} keV (G(410)={G24_410:.3f}, tau={tau24_410:.1f} ps)")

    # 2C. Reproduce previous #12585 B_L -> 0+ defect (Request 1 diagnostic)
    # In previous verify.py: Gtot = Gtot_HH(B_L -> 0 = Gamma_L) * [1.000, 1.060, 1.119] * 1.023
    tau_prev_lim = TAU_L / (1.060 * 1.023)
    tau_prev_lo = TAU_L / (1.119 * 1.023)
    tau_prev_hi = TAU_L / (1.000 * 1.023)
    assert abs(tau_prev_lim - 242.72) < 0.05
    print(f"  [PASS] Previous #12585 B_L->0+ defect reproduced: central={tau_prev_lim:.2f} ps (FSI bracket {tau_prev_lo:.1f}..{tau_prev_hi:.1f} ps != 263.2 ps)")


# ==============================================================================
# SECTION 3: EXACT 3-BODY FADDEEV SOLVER (3He pi-, pd pi-, ppn pi-, + SIGMA-NN)
# ==============================================================================
def fit_yam_kr(kappa, r_fm):
    r = r_fm / HBAR_C
    b = optimize.brentq(lambda x: (3*x**2 + 2*x*kappa + kappa**2)/(x*(x+kappa)**2) - r, max(abs(kappa)*1.1, 50.0), 2000.0)
    return b, 4.0 * b * (b + kappa)**2 / (np.pi * M_N)


def fit_yam_ar(a_fm, r_fm):
    ai, r = HBAR_C / a_fm, r_fm / HBAR_C
    sol = optimize.root(lambda x: [x[0]*x[1]*(2*x[0]+x[1])/(2*(x[0]+x[1])**2)-ai,
                                   (3*x[0]**2+2*x[0]*x[1]+x[1]**2)/(x[0]*(x[0]+x[1])**2)-r], [250.0, -8.0])
    b, k = sol.x
    return b, 4.0 * b * (b + k)**2 / (np.pi * M_N), k


BETA_T, LAM_T = fit_yam_kr(GAMMA_D, 1.753)
BETA_S, LAM_S, KAPPA_S = fit_yam_ar(-23.74, 2.77)
R_D = 4.0 * BETA_T * GAMMA_D * (BETA_T + GAMMA_D)**3 / (np.pi * M_N**2)
BETAS = [BETA_T, BETA_S]
LAMS = [LAM_T, LAM_S]
LAM12 = np.array([[0.5, -1.5], [-1.5, 0.5]])
LAM32 = -1.0


def kappa_of_z(z):
    k = np.sqrt(-M_N * (z + 0j))
    return np.where(np.real(k) < 0, -k, k)


def tau_alpha(z, beta, lam):
    kappa = kappa_of_z(z)
    return 1.0 / (-1.0 / lam + np.pi * M_N / (4.0 * beta * (beta + kappa)**2))


def g_alpha(p, beta):
    return 1.0 / (p**2 + beta**2)


def phi_d(p):
    return -M_N * np.sqrt(R_D) / ((p**2 + GAMMA_D**2) * (p**2 + BETA_T**2))


def I3_exact(a, b, c):
    return np.pi / (2.0 * (a + b) * (a + c) * (b + c))


def int_PL_lin(A, B, L):
    A = np.asarray(A)
    B = np.asarray(B)
    is_cplx = np.iscomplexobj(A) or np.iscomplexobj(B)
    out = np.empty(np.broadcast(A, B).shape, dtype=np.complex128 if is_cplx else np.float64)
    A_b, B_b = np.broadcast_arrays(A, B)
    small = np.abs(B_b) < 1.5e-2 * np.abs(A_b)
    if np.any(small):
        As = A_b[small]
        t = B_b[small] / As
        t2 = t * t
        if L == 0:
            out[small] = (1.0 / As) * (1.0 + t2 * (1.0/3.0 + t2 * (1.0/5.0 + t2 * (1.0/7.0 + t2 / 9.0))))
        elif L == 1:
            out[small] = (-t / As) * (1.0/3.0 + t2 * (1.0/5.0 + t2 * (1.0/7.0 + t2 / 9.0)))
        elif L == 2:
            out[small] = (t2 / As) * (2.0/15.0 + t2 * (4.0/35.0 + t2 * (6.0/63.0 + t2 * 8.0/99.0)))
        else:
            out[small] = (-t * t2 / As) * (2.0/35.0 + t2 * (4.0/63.0 + t2 * 6.0/99.0))
    big = ~small
    if np.any(big):
        Ab = A_b[big]; Bb = B_b[big]
        if is_cplx:
            I0 = (np.log(Ab + Bb) - np.log(Ab - Bb)) / (2.0 * Bb)
        else:
            I0 = np.log((Ab + Bb) / (Ab - Bb)) / (2.0 * Bb)
        if L == 0:
            out[big] = I0
        elif L == 1:
            out[big] = (1.0 - Ab * I0) / Bb
        elif L == 2:
            r = Ab / Bb
            I2 = r * r * I0 - Ab / (Bb * Bb)
            out[big] = 0.5 * (3.0 * I2 - I0)
        else:
            r = Ab / Bb
            I2 = r * r * I0 - Ab / (Bb * Bb)
            I1 = (1.0 - Ab * I0) / Bb
            I3 = (1.0/3.0 - Ab * I2) / Bb
            out[big] = 0.5 * (5.0 * I3 - 3.0 * I1)
    return out


def int_PL_3fac(A1, A2, A3, B, L):
    A1, A2, A3, B_b = np.broadcast_arrays(A1, A2, A3, B)
    d12 = np.abs(A1 - A2); d13 = np.abs(A1 - A3); d23 = np.abs(A2 - A3)
    m13 = (d13 < d12) & (d13 <= d23)
    m23 = (d23 < d12) & (d23 < d13)
    X1 = np.where(m23, A2, A1)
    X2 = np.where(m13, A3, np.where(m23, A3, A2))
    X3 = np.where(m13, A2, np.where(m23, A1, A3))
    diff = X2 - X1
    near = np.abs(diff) < 1e-3 * np.abs(X1)
    d_safe = np.where(near, 1.0, diff)
    d13_s = np.where(np.abs(X3 - X1) < 1e-12, 1.0, X3 - X1)
    d23_s = np.where(np.abs(X3 - X2) < 1e-12, 1.0, X3 - X2)
    c1 = 1.0 / (d_safe * d13_s)
    c2 = 1.0 / ((-d_safe) * d23_s)
    c3 = 1.0 / (d13_s * d23_s)
    val = np.array(c1 * int_PL_lin(X1, B_b, L) + c2 * int_PL_lin(X2, B_b, L) + c3 * int_PL_lin(X3, B_b, L), copy=True)
    if np.any(near):
        Am = 0.5 * (X1 + X2)
        triple = near & (np.abs(X3 - Am) < 1e-3 * np.abs(Am))
        near2 = near & (~triple)
        if np.any(near2):
            Am_n = Am[near2]; X3_n = X3[near2]; Bn = B_b[near2]
            eps = 1e-4 * np.abs(Am_n)
            dI = -(int_PL_lin(Am_n + eps, Bn, L) - int_PL_lin(Am_n - eps, Bn, L)) / (2.0 * eps)
            dm3 = X3_n - Am_n
            val[near2] = dI / dm3 - int_PL_lin(Am_n, Bn, L) / (dm3**2) + int_PL_lin(X3_n, Bn, L) / (dm3**2)
        if np.any(triple):
            xg, wg = leggauss_cached(16)
            PL = np.polynomial.legendre.Legendre.basis(L)(xg)
            X1t = X1[triple][:, None]; X2t = X2[triple][:, None]; X3t = X3[triple][:, None]
            Bt = B_b[triple][:, None]
            val[triple] = 0.5 * np.sum((wg * PL)[None, :] / ((X1t + Bt*xg[None, :]) * (X2t + Bt*xg[None, :]) * (X3t + Bt*xg[None, :])), axis=1)
    return val


def Z_exact(q, qp, z, ba, bb, L=0):
    return -M_N * int_PL_3fac(0.25*q**2 + qp**2 + ba**2, q**2 + 0.25*qp**2 + bb**2, q**2 + qp**2 - M_N*z, q*qp, L)


def Y_at_exact(q, qp, ba, L=0):
    return -M_N * np.sqrt(R_D) * int_PL_3fac(0.25*q**2 + qp**2 + ba**2, q**2 + 0.25*qp**2 + BETA_T**2, q**2 + 0.25*qp**2 + GAMMA_D**2, q*qp, L)


def O_tt_exact(q, qp, L=0):
    fac = -M_N * np.sqrt(R_D) / (BETA_T**2 - GAMMA_D**2)
    return fac * (Y_at_exact(q, qp, GAMMA_D, L=L) - Y_at_exact(q, qp, BETA_T, L=L))


def hulthen_norm(a, b):
    return np.sqrt(4.0 * a * b * (a + b) / (np.pi * (b - a)**2))


def hulthen_params(B_L, r_Ld_fm=2.78):
    gL = np.sqrt(2.0 * MU_LD * B_L)
    if r_Ld_fm <= 1e-6:
        bL = 1e6
    else:
        r_MeV = r_Ld_fm / HBAR_C
        bL = optimize.brentq(lambda b: (3*b**2 + 2*b*gL + gL**2)/(b*(b+gL)**2) - r_MeV, gL*1.001, 1e6)
    return gL, bL, hulthen_norm(gL, bL)


def hulthen_L(q, Q, a, b, N_ab, L=0):
    return np.sqrt(2*L + 1) * N_ab * (int_PL_lin(q**2 + Q**2 + a**2, 2*q*Q, L) - int_PL_lin(q**2 + Q**2 + b**2, 2*q*Q, L))


def rho_LN_contact(B_L, r_Ld_fm=2.78):
    gL, bL, _ = hulthen_params(B_L, r_Ld_fm)
    gL_fm, bL_fm = gL / HBAR_C, bL / HBAR_C
    gd_fm, bt_fm = GAMMA_D / HBAR_C, BETA_T / HBAR_C
    NL_r2 = gL_fm * bL_fm * (gL_fm + bL_fm) / (2.0 * np.pi * (bL_fm - gL_fm)**2)
    Nd_r2 = gd_fm * bt_fm * (gd_fm + bt_fm) / (2.0 * np.pi * (bt_fm - gd_fm)**2)
    x, w = np.polynomial.legendre.leggauss(64)
    r = 2.0 * (1+x)/(1-x); wr = w * 4.0 / (1-x)**2
    psi_L2 = NL_r2 * ((np.exp(-gL_fm*r) - np.exp(-bL_fm*r)) / r)**2
    rho_d = 8.0 * Nd_r2 * ((np.exp(-2*gd_fm*r) - np.exp(-2*bt_fm*r)) / (2*r))**2
    return float(np.sum(wr * 4.0 * np.pi * r**2 * psi_L2 * rho_d))


def spectator_pid_fsi(B_L, k_MeV=98.0, r_Ld_fm=2.78, f0_fm=-0.037, f1_fm=0.083, beta_d_fm=1.25):
    gL, bL, _ = hulthen_params(B_L, r_Ld_fm)
    gL_fm, bL_fm = gL / HBAR_C, bL / HBAR_C
    NL_r2 = gL_fm * bL_fm * (gL_fm + bL_fm) / (2.0 * np.pi * (bL_fm - gL_fm)**2)
    k = k_MeV / HBAR_C
    om_pim = np.sqrt(M_PIM**2 + k_MeV**2)
    eta_C = ALPHA_EM / (k_MeV / om_pim)
    x, w = np.polynomial.legendre.leggauss(96)
    r = 4.0 * (1+x)/(1-x); wr = w * 8.0 / (1-x)**2
    w_psi2 = wr * 4.0 * np.pi * r**2 * NL_r2 * ((np.exp(-gL_fm*r) - np.exp(-bL_fm*r)) / r)**2
    kr = k * r
    j0 = np.sin(kr) / kr
    j1 = (np.sin(kr) - kr * np.cos(kr)) / kr**2
    d0 = f0_fm * (np.exp(1j * kr) - np.exp(-beta_d_fm * r)) / r
    d1 = f1_fm * (1.0/(k * r**2) - 1j/r) * np.exp(1j * kr) * (1.0 - np.exp(-beta_d_fm * r))**2
    d_s = float(np.sum(w_psi2 * (2.0 * np.real(j0 * d0) + np.abs(d0)**2)))
    d_p = float(np.sum(w_psi2 * 3.0 * (2.0 * np.real(j1 * d1) + np.abs(d1)**2)))
    si2, _ = sici(2.0 * kr)
    d_coul = float(np.sum(w_psi2 * eta_C * (np.pi - 2.0 * si2 + 2.0 * np.sin(kr)**2 / np.maximum(kr, 1e-12))))
    return dict(d_s=d_s, d_p=d_p, d_strong=d_s+d_p, d_coul=d_coul, d_pim=d_s+d_p+d_coul, d_pi0=d_s+d_p)


def pv_pole_int(F_vals, F_qd, q_arr, w_arr, q_d):
    return np.sum(w_arr * (F_vals - F_qd) / (q_d**2 - q_arr**2)) - 1j * np.pi * F_qd / (2.0 * q_d)


def make_qpp_mesh(Q, gL, q_d=None, n_pan=10, n_tail=12):
    pts = [0.0]
    for p in [Q - 12*gL, Q - 2.5*gL, Q, Q + 2.5*gL, Q + 12*gL, 250.0]:
        if p > 1e-3: pts.append(p)
    if q_d is not None and q_d > 1e-3:
        for p in [q_d - 2.5*gL, q_d, q_d + 2.5*gL]:
            if p > 1e-3: pts.append(p)
    pts = sorted(set(pts))
    clean = [pts[0]]
    for p in pts[1:]:
        if p - clean[-1] > max(1e-4, 0.25*gL): clean.append(p)
    q_l, w_l = [], []
    xg, wg = np.polynomial.legendre.leggauss(n_pan)
    for a, b in zip(clean[:-1], clean[1:]):
        q_l.append(0.5*(b-a)*xg + 0.5*(b+a))
        w_l.append(0.5*(b-a)*wg)
    xt, wt = np.polynomial.legendre.leggauss(n_tail)
    q_l.append(clean[-1] + 200.0*(1+xt)/(1-xt))
    w_l.append(wt * 400.0 / (1-xt)**2)
    return np.concatenate(q_l), np.concatenate(w_l)


def make_3nf(Lam3=260.0):
    N_om = 1.0 / np.sqrt((np.sqrt(np.pi)/4.0 * (Lam3/np.sqrt(2.0))**3) * (np.sqrt(np.pi)/4.0 * (Lam3/np.sqrt(1.5))**3))
    c_om = np.array([1.0/np.sqrt(2.0), -1.0/np.sqrt(2.0)])
    xp_om, wp_om = np.polynomial.legendre.leggauss(36)
    rp_om = 200.0 * (1+xp_om)/(1-xp_om); wrp_om = wp_om * 400.0 / (1-xp_om)**2
    p_om_c = rp_om * np.exp(-1j * np.deg2rad(18.0))
    wp_om_c = wrp_om * np.exp(-1j * np.deg2rad(18.0))
    I_d_om = float(np.real(np.sum(wrp_om * rp_om**2 * phi_d(rp_om) * np.exp(-rp_om**2 / Lam3**2))))
    return dict(Lam3=Lam3, N_om=N_om, c_om=c_om, rp_om=rp_om, wrp_om=wrp_om, p_om_c=p_om_c, wp_om_c=wp_om_c, I_d_om=I_d_om)


def eval_B_om(q_arr, z, tnf):
    Lam3, N_om, c_om = tnf["Lam3"], tnf["N_om"], tnf["c_om"]
    zq = z - 0.75 * q_arr**2 / M_N
    use_real = (np.real(z) <= 0.0 and np.max(np.abs(np.imag(q_arr))) < 1e-9)
    p_use = tnf["rp_om"] if use_real else tnf["p_om_c"]
    wp_use = tnf["wrp_om"] if use_real else tnf["wp_om_c"]
    denom = zq[:, None] - (p_use**2 / M_N)[None, :]
    exp_p = np.exp(-p_use**2 / Lam3**2)
    exp_q = np.exp(-0.75 * q_arr**2 / Lam3**2)
    B = np.zeros((2, len(q_arr)), dtype=complex)
    for a in range(2):
        B[a] = c_om[a] * N_om * exp_q * np.sum((wp_use * p_use**2 * g_alpha(p_use, BETAS[a]) * exp_p)[None, :] / denom, axis=1)
    return B


def make_sigma_wf(Lp1=120.0, Lp2=500.0, Lq1=220.0, Lq2=550.0):
    return dict(Lp1=Lp1, Lp2=Lp2, Np=-hulthen_norm(Lp1, Lp2), Lq1=Lq1, Lq2=Lq2, Nq=hulthen_norm(Lq1, Lq2))


def chi_p_val(p, swf):
    return swf["Np"] * (1.0 / (p**2 + swf["Lp1"]**2) - 1.0 / (p**2 + swf["Lp2"]**2))


def eval_B_sig(q_eval, q_int, wq_int, z, Q, swf, L=0):
    Lp1, Lp2, Np = swf["Lp1"], swf["Lp2"], swf["Np"]
    chi_q_int = hulthen_L(q_int, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L)
    chi_q_ev = hulthen_L(q_eval, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L)
    zq = z - 0.75 * q_eval**2 / M_N
    kq = kappa_of_z(zq)
    Ig_chi = -M_N * Np * (I3_exact(BETA_S, Lp1, kq) - I3_exact(BETA_S, Lp2, kq))
    B = np.zeros((2, len(q_eval)), dtype=complex)
    w_chi = wq_int * q_int**2 * chi_q_int
    for a in range(2):
        Z_as = Np * (Z_exact(q_eval[:, None], q_int[None, :], z, BETAS[a], Lp1, L=L)
                   - Z_exact(q_eval[:, None], q_int[None, :], z, BETAS[a], Lp2, L=L))
        exch = LAM12[a, 1] * (Z_as @ w_chi)
        direct = (chi_q_ev * Ig_chi) if a == 1 else 0.0
        B[a] = (1.0 / np.sqrt(3.0)) * (direct + exch)
    return B


def make_real_mesh(q_d=None, n1=16, n2=18):
    x1, w1 = np.polynomial.legendre.leggauss(n1)
    x2, w2 = np.polynomial.legendre.leggauss(n2)
    q_s = max(60.0, 2.0 * (q_d if q_d is not None else 60.0))
    r1 = 0.5 * q_s * (1+x1); wr1 = 0.5 * q_s * w1
    r2 = q_s + 180.0 * (1+x2)/(1-x2); wr2 = w2 * 360.0 / (1-x2)**2
    return np.concatenate([r1, r2]), np.concatenate([wr1, wr2])


def make_posE_contour(E, theta_deg=9.0, n1=13, n2=15, n3=11):
    q_d = np.sqrt((4.0/3.0) * M_N * (E + B_D))
    th = np.deg2rad(theta_deg)
    t_c = min(max(1.4 * q_d, 90.0), 34.0 / np.sin(th))
    if t_c < 1.3 * q_d:
        th = np.arcsin(34.0 / (1.35 * q_d))
        t_c = 1.35 * q_d
    t_mid = min(max(0.7 * q_d, 25.0), 0.5 * t_c)
    x1, w1 = np.polynomial.legendre.leggauss(n1)
    r1 = 0.5 * t_mid * (1+x1); wr1 = 0.5 * t_mid * w1
    x2, w2 = np.polynomial.legendre.leggauss(n2)
    r2 = 0.5*(t_c - t_mid)*x2 + 0.5*(t_c + t_mid); wr2 = 0.5*(t_c - t_mid)*w2
    rot = np.exp(-1j * th)
    q12 = np.concatenate([r1, r2]) * rot; wq12 = np.concatenate([wr1, wr2]) * rot
    x3, w3 = np.polynomial.legendre.leggauss(n3)
    t3 = t_c * np.cos(th) + 180.0*(1+x3)/(1-x3); wt3 = w3 * 360.0 / (1-x3)**2
    q3 = t3 - 1j * (t_c * np.sin(th))
    return np.concatenate([q12, q3]), np.concatenate([wq12, wt3 + 0j])


def nd_scattering_lengths(H3, tnf):
    """Exact threshold Nd scattering lengths a_1/2 (with 3NF) and a_3/2 (0 free params)."""
    q_r, wq_r = make_real_mesh(None, n1=22, n2=24)
    Nq = len(q_r)
    E = -B_D
    tau0 = np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_T, LAM_T))
    tau1 = np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_S, LAM_S))
    w0 = wq_r * q_r**2 * tau0
    w1 = wq_r * q_r**2 * tau1

    Z00 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_T, BETA_T, L=0))
    Z01 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_T, BETA_S, L=0))
    Z10 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_S, BETA_T, L=0))
    Z11 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_S, BETA_S, L=0))
    Z0_0 = np.real(Z_exact(q_r, 0.0, E, BETA_T, BETA_T, L=0))
    Z1_0 = np.real(Z_exact(q_r, 0.0, E, BETA_S, BETA_T, L=0))
    Z0_q0 = np.real(Z_exact(0.0, q_r, E, BETA_T, BETA_T, L=0))
    Z0_q1 = np.real(Z_exact(0.0, q_r, E, BETA_T, BETA_S, L=0))
    Z00_00 = float(np.real(Z_exact(0.0, 0.0, E, BETA_T, BETA_T, L=0)))

    # S = 3/2
    K32 = LAM32 * Z00 * w0[None, :]
    t32 = np.linalg.solve(np.eye(Nq) - K32, LAM32 * Z0_0)
    T32_00 = LAM32 * Z00_00 + LAM32 * float(np.sum(w0 * Z0_q0 * t32))
    a32_fm = (2.0 * np.pi / 3.0) * M_N * R_D * T32_00 * HBAR_C

    # S = 1/2 (with rank-1 Hermitian 3NF via Sherman-Morrison)
    K12 = np.zeros((2*Nq, 2*Nq))
    K12[:Nq, :Nq] = LAM12[0, 0] * Z00 * w0[None, :]
    K12[:Nq, Nq:] = LAM12[0, 1] * Z01 * w1[None, :]
    K12[Nq:, :Nq] = LAM12[1, 0] * Z10 * w0[None, :]
    K12[Nq:, Nq:] = LAM12[1, 1] * Z11 * w1[None, :]
    rhs_Z = np.concatenate([LAM12[0, 0] * Z0_0, LAM12[1, 0] * Z1_0])
    Bom = np.real(eval_B_om(q_r, E, tnf))
    rhs_O = np.concatenate([Bom[0], Bom[1]])
    sol = np.linalg.solve(np.eye(2*Nq) - K12, np.column_stack([rhs_Z, rhs_O]))
    t12 = sol[:, 0]; uOm = sol[:, 1]
    T12_2 = LAM12[0, 0] * Z00_00 + float(LAM12[0, 0] * np.sum(w0 * Z0_q0 * t12[:Nq]) + LAM12[0, 1] * np.sum(w1 * Z0_q1 * t12[Nq:]))
    Bom_0 = float(np.real(eval_B_om(np.array([0.0]), E, tnf)[0, 0]))
    uOm_0 = Bom_0 + float(LAM12[0, 0] * np.sum(w0 * Z0_q0 * uOm[:Nq]) + LAM12[0, 1] * np.sum(w1 * Z0_q1 * uOm[Nq:]))
    Lam3, N_om = tnf["Lam3"], tnf["N_om"]
    rp_om, wrp_om = tnf["rp_om"], tnf["wrp_om"]
    zq_r = E - 0.75 * q_r**2 / M_N
    int_p_om = np.sum((wrp_om * rp_om**2 * np.exp(-2.0*rp_om**2/Lam3**2))[None, :] / (zq_r[:, None] - (rp_om**2 / M_N)[None, :]), axis=1)
    G0_OO = (N_om**2) * float(np.sum(wq_r * q_r**2 * np.exp(-1.5*q_r**2/Lam3**2) * int_p_om))
    G2_OO = G0_OO + 3.0 * float(np.sum(w0 * Bom[0] * uOm[:Nq]) + np.sum(w1 * Bom[1] * uOm[Nq:]))
    T12_00 = T12_2 + (3.0 * H3 * uOm_0**2) / (1.0 - H3 * G2_OO)
    a12_fm = (2.0 * np.pi / 3.0) * M_N * R_D * T12_00 * HBAR_C
    return a12_fm, a32_fm


def solve_both_spins(E, Q, gL, bL, N_Ld, H3, tnf, swf=None, L=0, bound_only=False, theta_deg=9.0, compute_im_negE=False):
    do_sig = (swf is not None)
    use_3nf = (L == 0 and abs(H3) > 0)
    q_d = np.sqrt((4.0/3.0) * M_N * (E + B_D)) if E > -B_D else None
    qpp, wqpp = make_qpp_mesh(Q, gL, q_d, n_pan=10, n_tail=12)
    psi_qpp = np.real(hulthen_L(qpp, Q, gL, bL, N_Ld, L=L))
    psi_qd = float(np.real(hulthen_L(np.array([q_d]), Q, gL, bL, N_Ld, L=L)[0])) if q_d is not None else 0.0

    def eval_B_raw(q_eval, a):
        Y_mat = Y_at_exact(q_eval[:, None], qpp[None, :], BETAS[a], L=L)
        F_mat = Y_mat * (qpp**2 * psi_qpp)[None, :]
        if q_d is not None:
            Y_qd = Y_at_exact(q_eval, q_d, BETAS[a], L=L)
            F_qd = Y_qd * (q_d**2 * psi_qd)
            int_val = (4.0 * M_N / 3.0) * (
                np.sum(wqpp[None, :] * (F_mat - F_qd[:, None]) / (q_d**2 - qpp**2)[None, :], axis=1)
                - 1j * np.pi * F_qd / (2.0 * q_d)
            )
        else:
            int_val = np.sum(wqpp[None, :] * F_mat / (E + B_D - 0.75 * qpp**2 / M_N)[None, :], axis=1)
        return (1.0 / np.sqrt(3.0)) * int_val

    if E <= 0.0:
        q_r, wq_r = make_real_mesh(q_d, n1=16, n2=18)
        Nq = len(q_r)
        q0 = np.concatenate([q_r, [q_d]]) if q_d is not None else q_r
        N0 = len(q0); Ntot = N0 + Nq
        tau0_r = np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_T, LAM_T))
        if q_d is not None:
            w0_eff = np.empty(N0, dtype=complex)
            w0_eff[:Nq] = wq_r * q_r**2 * tau0_r
            w0_eff[Nq] = (4.0 * M_N * R_D / 3.0) * (q_d**2) * (-np.sum(wq_r / (q_d**2 - q_r**2)) - 1j * np.pi / (2.0 * q_d))
        else:
            w0_eff = (wq_r * q_r**2 * tau0_r) + 0j
        w1_eff = (wq_r * q_r**2 * np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_S, LAM_S))) + 0j

        Z00 = np.real(Z_exact(q0[:, None], q0[None, :], E, BETA_T, BETA_T, L=L))
        Z01 = np.real(Z_exact(q0[:, None], q_r[None, :], E, BETA_T, BETA_S, L=L))
        Z10 = Z01.T
        Z11 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_S, BETA_S, L=L))

        K12 = np.zeros((Ntot, Ntot), dtype=complex)
        K12[:N0, :N0] = LAM12[0, 0] * Z00 * w0_eff[None, :]
        K12[:N0, N0:] = LAM12[0, 1] * Z01 * w1_eff[None, :]
        K12[N0:, :N0] = LAM12[1, 0] * Z10 * w0_eff[None, :]
        K12[N0:, N0:] = LAM12[1, 1] * Z11 * w1_eff[None, :]

        B0_raw = eval_B_raw(q0, 0)
        B0 = LAM12[0, 0] * B0_raw
        B1 = LAM12[1, 0] * eval_B_raw(q_r, 1)
        cols = [np.concatenate([B0, B1])]
        if do_sig:
            BS_all = eval_B_sig(q0, q_r, wq_r, E, Q, swf, L=L)
            BS0 = BS_all[0]
            BS1 = BS_all[1, :Nq]
            cols.append(np.concatenate([BS0, BS1]))
        if use_3nf:
            Bom_all = eval_B_om(q0, E, tnf)
            Bom0 = Bom_all[0]; Bom1 = Bom_all[1, :Nq]
            cols.append(np.concatenate([Bom0, Bom1]))
        sol12 = np.linalg.solve(np.eye(Ntot) - K12, np.column_stack(cols))
        ic = 0
        u12_L = sol12[:, ic]; ic += 1
        u12_S = sol12[:, ic] if do_sig else None; ic += (1 if do_sig else 0)
        u12_Om = sol12[:, ic] if use_3nf else None

        M_pd_L2 = (psi_qd + np.sqrt(3.0 * R_D) * u12_L[Nq]) if q_d is not None else 0.0j
        M_pd_S2 = (np.sqrt(3.0 * R_D) * u12_S[Nq]) if (do_sig and q_d is not None) else 0.0j

        G2_OO = G2_OL = G2_OS = 0.0j
        if use_3nf:
            Lam3, N_om, c_om = tnf["Lam3"], tnf["N_om"], tnf["c_om"]
            rp_om, wrp_om = tnf["rp_om"], tnf["wrp_om"]
            zq_r = E - 0.75 * q_r**2 / M_N
            denom_om = zq_r[:, None] - (rp_om**2 / M_N)[None, :]
            int_p_om = np.sum((wrp_om * rp_om**2 * np.exp(-2.0*rp_om**2/Lam3**2))[None, :] / denom_om, axis=1)
            G0_OO = (N_om**2) * np.sum(wq_r * q_r**2 * np.exp(-1.5*q_r**2/Lam3**2) * int_p_om)
            G2_OO = G0_OO + 3.0 * (np.sum(w0_eff * Bom0 * u12_Om[:N0]) + np.sum(w1_eff * Bom1 * u12_Om[N0:]))
            om_qpp = np.sqrt(3.0) * c_om[0] * N_om * tnf["I_d_om"] * np.exp(-0.75 * qpp**2 / Lam3**2)
            if q_d is not None:
                om_qd = np.sqrt(3.0) * c_om[0] * N_om * tnf["I_d_om"] * np.exp(-0.75 * q_d**2 / Lam3**2)
                G_d_OL = (4.0 * M_N / 3.0) * pv_pole_int(qpp**2 * om_qpp * psi_qpp, q_d**2 * om_qd * psi_qd, qpp, wqpp, q_d)
            else:
                G_d_OL = np.sum(wqpp * qpp**2 * om_qpp * psi_qpp / (E + B_D - 0.75*qpp**2/M_N))
            G2_OL = G_d_OL + 3.0 * (np.sum(w0_eff * Bom0 * u12_L[:N0]) + np.sum(w1_eff * Bom1 * u12_L[N0:]))
            if do_sig:
                chi_q_r = np.real(hulthen_L(q_r, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L))
                int_p_OS = np.sum((wrp_om * rp_om**2 * np.exp(-rp_om**2/Lam3**2) * chi_p_val(rp_om, swf))[None, :] / denom_om, axis=1)
                G0_OS = np.sqrt(3.0) * c_om[1] * N_om * np.sum(wq_r * q_r**2 * np.exp(-0.75*q_r**2/Lam3**2) * chi_q_r * int_p_OS)
                G2_OS = G0_OS + 3.0 * (np.sum(w0_eff * Bom0 * u12_S[:N0]) + np.sum(w1_eff * Bom1 * u12_S[N0:]))
            denom_SM = 1.0 - H3 * G2_OO
            if abs(denom_SM) > 1e-12 and q_d is not None:
                uOm_qd = np.sqrt(3.0 * R_D) * u12_Om[Nq]
                M_pd_L12 = M_pd_L2 + H3 * G2_OL * uOm_qd / denom_SM
                M_pd_S12 = M_pd_S2 + H3 * G2_OS * uOm_qd / denom_SM
            else:
                M_pd_L12 = M_pd_S12 = 0.0j
        else:
            M_pd_L12, M_pd_S12 = M_pd_L2, M_pd_S2

        if bound_only:
            return dict(G2_OO=G2_OO, G2_OL=G2_OL, G2_OS=G2_OS)

        K32 = LAM32 * Z00 * w0_eff[None, :]
        u32 = np.linalg.solve(np.eye(N0) - K32, LAM32 * B0_raw)
        M_pd_32 = (psi_qd + np.sqrt(3.0 * R_D) * u32[Nq]) if q_d is not None else 0.0j

        ImG_LL12 = ImG_SL12 = ImG_SS12 = ImG_32 = 0.0
        if compute_im_negE and q_d is not None:
            im_pf = -(2.0 / 3.0) * M_N * np.pi * q_d
            Im_Gfree = im_pf * (psi_qd**2)
            O_qd = np.real(O_tt_exact(qpp, q_d, L=L))
            Im_G2a_raw = im_pf * psi_qd * np.sum(wqpp * qpp**2 * psi_qpp * O_qd)
            Y_qpp_qd = np.real(Y_at_exact(qpp, q_d, BETA_T, L=L))
            Y_qd_qpp = np.real(Y_at_exact(q_d, qpp, BETA_T, L=L))
            Y_qd_qd = float(np.real(Y_at_exact(np.array([q_d]), np.array([q_d]), BETA_T, L=L)[0]))
            Im_Bt_raw_qpp = (1.0 / np.sqrt(3.0)) * im_pf * psi_qd * Y_qpp_qd
            Im_Bt_raw_qd  = (1.0 / np.sqrt(3.0)) * im_pf * psi_qd * Y_qd_qd
            Re_Bt_raw_qd  = (1.0 / np.sqrt(3.0)) * (4.0 * M_N / 3.0) * np.sum(wqpp * (qpp**2 * Y_qd_qpp * psi_qpp - q_d**2 * Y_qd_qd * psi_qd) / (q_d**2 - qpp**2))
            Im_G2b_raw = np.sqrt(3.0 * R_D) * (4.0 * M_N / 3.0) * (
                np.sum(wqpp * (qpp**2 * psi_qpp * Im_Bt_raw_qpp - q_d**2 * psi_qd * Im_Bt_raw_qd) / (q_d**2 - qpp**2))
                - 0.5 * np.pi * q_d * psi_qd * Re_Bt_raw_qd
            )
            Im_G2_LL = Im_Gfree + LAM12[0, 0] * (Im_G2a_raw + Im_G2b_raw) + 3.0 * np.imag(np.sum(w0_eff * B0 * u12_L[:N0]) + np.sum(w1_eff * B1 * u12_L[N0:]))
            ImG_32 = Im_Gfree + LAM32 * (Im_G2a_raw + Im_G2b_raw) + 3.0 * np.imag(np.sum(w0_eff * (LAM32 * B0_raw) * u32))
            Im_G2_SL = Im_G2_SS = 0.0
            if do_sig:
                Lp1, Lp2, Np = swf["Lp1"], swf["Lp2"], swf["Np"]
                chi_q_r = np.real(hulthen_L(q_r, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L))
                Ost_qd = np.real(Np * (Y_at_exact(q_r, q_d, Lp1, L=L) - Y_at_exact(q_r, q_d, Lp2, L=L)))
                Im_G2_SL = LAM12[1, 0] * im_pf * psi_qd * np.sum(wq_r * q_r**2 * chi_q_r * Ost_qd) + 3.0 * np.imag(np.sum(w0_eff * BS0 * u12_L[:N0]) + np.sum(w1_eff * BS1 * u12_L[N0:]))
                Im_G2_SS = 3.0 * np.imag(np.sum(w0_eff * BS0 * u12_S[:N0]) + np.sum(w1_eff * BS1 * u12_S[N0:]))
            if use_3nf and abs(1.0 - H3 * G2_OO) > 1e-12:
                dSM = 1.0 - H3 * G2_OO
                ImG_LL12 = Im_G2_LL + np.imag(H3 * (G2_OL**2) / dSM)
                ImG_SL12 = Im_G2_SL + np.imag(H3 * (G2_OS * G2_OL) / dSM)
                ImG_SS12 = Im_G2_SS + np.imag(H3 * (G2_OS**2) / dSM)
            else:
                ImG_LL12, ImG_SL12, ImG_SS12 = Im_G2_LL, Im_G2_SL, Im_G2_SS

        return dict(M_pd_L12=M_pd_L12, M_pd_S12=M_pd_S12, M_pd_32=M_pd_32,
                    ImG_LL12=ImG_LL12, ImG_SL12=ImG_SL12, ImG_SS12=ImG_SS12, ImG_32=ImG_32,
                    G2_OO=G2_OO, G2_OL=G2_OL, G2_OS=G2_OS)
    else:
        z = E + 1e-12j
        q_c, wq_c = make_posE_contour(E, theta_deg=theta_deg, n1=13, n2=15, n3=11)
        Nq = len(q_c)
        B0_raw = eval_B_raw(q_c, 0)
        B1_raw = eval_B_raw(q_c, 1)
        B_L = [LAM12[0, 0] * B0_raw, LAM12[1, 0] * B1_raw]

        Q_m, QP_m = np.meshgrid(q_c, q_c, indexing="ij")
        tau_c = [tau_alpha(z - 0.75 * q_c**2 / M_N, BETAS[b], LAMS[b]) for b in range(2)]
        wt0 = wq_c * q_c**2 * tau_c[0]
        wt1 = wq_c * q_c**2 * tau_c[1]

        Z00 = Z_exact(Q_m, QP_m, z, BETA_T, BETA_T, L=L)
        Z01 = Z_exact(Q_m, QP_m, z, BETA_T, BETA_S, L=L)
        Z10 = Z01.T
        Z11 = Z_exact(Q_m, QP_m, z, BETA_S, BETA_S, L=L)

        K12 = np.zeros((2*Nq, 2*Nq), dtype=complex)
        K12[:Nq, :Nq] = LAM12[0, 0] * Z00 * wt0[None, :]
        K12[:Nq, Nq:] = LAM12[0, 1] * Z01 * wt1[None, :]
        K12[Nq:, :Nq] = LAM12[1, 0] * Z10 * wt0[None, :]
        K12[Nq:, Nq:] = LAM12[1, 1] * Z11 * wt1[None, :]

        cols = [np.concatenate([B_L[0], B_L[1]])]
        if do_sig:
            B_S = eval_B_sig(q_c, q_c, wq_c, z, Q, swf, L=L)
            cols.append(np.concatenate([B_S[0], B_S[1]]))
        if use_3nf:
            B_om = eval_B_om(q_c, z, tnf)
            cols.append(np.concatenate([B_om[0], B_om[1]]))
        sol12 = np.linalg.solve(np.eye(2*Nq) - K12, np.column_stack(cols))
        ic = 0
        u_L = [sol12[:Nq, ic], sol12[Nq:, ic]]; ic += 1
        u_S = [sol12[:Nq, ic], sol12[Nq:, ic]] if do_sig else None; ic += (1 if do_sig else 0)
        u_Om = [sol12[:Nq, ic], sol12[Nq:, ic]] if use_3nf else None

        u32 = np.linalg.solve(np.eye(Nq) - LAM32 * Z00 * wt0[None, :], LAM32 * B0_raw)

        im_pf = -(2.0 / 3.0) * M_N * np.pi * q_d
        Im_Gfree = im_pf * (psi_qd**2)
        O_qd = np.real(O_tt_exact(qpp, q_d, L=L))
        Im_G2a_raw = im_pf * psi_qd * np.sum(wqpp * qpp**2 * psi_qpp * O_qd)
        Y_qpp_qd = np.real(Y_at_exact(qpp, q_d, BETA_T, L=L))
        Y_qd_qpp = np.real(Y_at_exact(q_d, qpp, BETA_T, L=L))
        Y_qd_qd = float(np.real(Y_at_exact(np.array([q_d]), np.array([q_d]), BETA_T, L=L)[0]))
        Im_Bt_raw_qpp = (1.0 / np.sqrt(3.0)) * im_pf * psi_qd * Y_qpp_qd
        Im_Bt_raw_qd  = (1.0 / np.sqrt(3.0)) * im_pf * psi_qd * Y_qd_qd
        Re_Bt_raw_qd  = (1.0 / np.sqrt(3.0)) * (4.0 * M_N / 3.0) * np.sum(wqpp * (qpp**2 * Y_qd_qpp * psi_qpp - q_d**2 * Y_qd_qd * psi_qd) / (q_d**2 - qpp**2))
        Bt_raw_qd = Re_Bt_raw_qd + 1j * Im_Bt_raw_qd
        Im_G2b_raw = np.sqrt(3.0 * R_D) * (4.0 * M_N / 3.0) * (
            np.sum(wqpp * (qpp**2 * psi_qpp * Im_Bt_raw_qpp - q_d**2 * psi_qd * Im_Bt_raw_qd) / (q_d**2 - qpp**2))
            - 0.5 * np.pi * q_d * psi_qd * Re_Bt_raw_qd
        )
        Im_G2_LL12 = Im_Gfree + LAM12[0, 0] * (Im_G2a_raw + Im_G2b_raw) + 3.0 * np.imag(np.sum(wt0 * B_L[0] * u_L[0]) + np.sum(wt1 * B_L[1] * u_L[1]))
        Im_G32 = Im_Gfree + LAM32 * (Im_G2a_raw + Im_G2b_raw) + 3.0 * np.imag(np.sum(wt0 * (LAM32 * B0_raw) * u32))

        Z_qd_c0 = Z_exact(q_d, q_c, z, BETA_T, BETA_T, L=L)
        Z_qd_c1 = Z_exact(q_d, q_c, z, BETA_T, BETA_S, L=L)
        uL_qd = LAM12[0, 0] * Bt_raw_qd + LAM12[0, 0] * np.sum(wt0 * Z_qd_c0 * u_L[0]) + LAM12[0, 1] * np.sum(wt1 * Z_qd_c1 * u_L[1])
        M_pd_L2 = psi_qd + np.sqrt(3.0 * R_D) * uL_qd
        u32_qd = LAM32 * Bt_raw_qd + LAM32 * np.sum(wt0 * Z_qd_c0 * u32)
        M_pd_32 = psi_qd + np.sqrt(3.0 * R_D) * u32_qd

        Im_G2_SL12 = Im_G2_SS12 = 0.0; M_pd_S2 = 0.0j
        if do_sig:
            q_r, wq_r = make_real_mesh(q_d, n1=14, n2=16)
            Lp1, Lp2, Np = swf["Lp1"], swf["Lp2"], swf["Np"]
            chi_q_r = np.real(hulthen_L(q_r, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L))
            Ost_qd = np.real(Np * (Y_at_exact(q_r, q_d, Lp1, L=L) - Y_at_exact(q_r, q_d, Lp2, L=L)))
            Im_G2_SL12 = LAM12[1, 0] * im_pf * psi_qd * np.sum(wq_r * q_r**2 * chi_q_r * Ost_qd) + 3.0 * np.imag(np.sum(wt0 * B_S[0] * u_L[0]) + np.sum(wt1 * B_S[1] * u_L[1]))

            chi_q_c = hulthen_L(q_c, Q, swf["Lq1"], swf["Lq2"], swf["Nq"], L=L)
            zq_c = z - 0.75 * q_c**2 / M_N
            kq_c = kappa_of_z(zq_c)
            I_cc = -M_N * (Np**2) * (I3_exact(Lp1, Lp1, kq_c) - 2.0*I3_exact(Lp1, Lp2, kq_c) + I3_exact(Lp2, Lp2, kq_c))
            G0_SS_dir = np.sum(wq_c * q_c**2 * chi_q_c**2 * I_cc)
            Z_12_ss = Z_exact(Q_m, QP_m, z, Lp1, Lp2, L=L)
            Z_SS = (Np**2) * (
                Z_exact(Q_m, QP_m, z, Lp1, Lp1, L=L) - Z_12_ss
                - Z_12_ss.T + Z_exact(Q_m, QP_m, z, Lp2, Lp2, L=L)
            )
            w_chi_c = wq_c * q_c**2 * chi_q_c
            Im_G2_SS12 = np.imag(G0_SS_dir + LAM12[1, 1] * (w_chi_c @ Z_SS @ w_chi_c) + 3.0 * (np.sum(wt0 * B_S[0] * u_S[0]) + np.sum(wt1 * B_S[1] * u_S[1])))
            BS_qd = eval_B_sig(np.array([q_d]), q_c, wq_c, z, Q, swf, L=L)[0, 0]
            uS_qd = BS_qd + LAM12[0, 0] * np.sum(wt0 * Z_qd_c0 * u_S[0]) + LAM12[0, 1] * np.sum(wt1 * Z_qd_c1 * u_S[1])
            M_pd_S2 = np.sqrt(3.0 * R_D) * uS_qd

        if use_3nf:
            Lam3, N_om, c_om = tnf["Lam3"], tnf["N_om"], tnf["c_om"]
            p_om_c, wp_om_c = tnf["p_om_c"], tnf["wp_om_c"]
            zq_c = z - 0.75 * q_c**2 / M_N
            denom_om = zq_c[:, None] - (p_om_c**2 / M_N)[None, :]
            int_p_om = np.sum((wp_om_c * p_om_c**2 * np.exp(-2.0*p_om_c**2/Lam3**2))[None, :] / denom_om, axis=1)
            G0_OO = (N_om**2) * np.sum(wq_c * q_c**2 * np.exp(-1.5*q_c**2/Lam3**2) * int_p_om)
            G2_OO = G0_OO + 3.0 * (np.sum(wt0 * B_om[0] * u_Om[0]) + np.sum(wt1 * B_om[1] * u_Om[1]))
            om_qpp = np.sqrt(3.0) * c_om[0] * N_om * tnf["I_d_om"] * np.exp(-0.75 * qpp**2 / Lam3**2)
            om_qd = np.sqrt(3.0) * c_om[0] * N_om * tnf["I_d_om"] * np.exp(-0.75 * q_d**2 / Lam3**2)
            G_d_OL = (4.0 * M_N / 3.0) * pv_pole_int(qpp**2 * om_qpp * psi_qpp, q_d**2 * om_qd * psi_qd, qpp, wqpp, q_d)
            G2_OL = G_d_OL + 3.0 * (np.sum(wt0 * B_om[0] * u_L[0]) + np.sum(wt1 * B_om[1] * u_L[1]))
            G2_OS = 0.0j
            if do_sig:
                int_p_OS = np.sum((wp_om_c * p_om_c**2 * np.exp(-p_om_c**2/Lam3**2) * chi_p_val(p_om_c, swf))[None, :] / denom_om, axis=1)
                G0_OS = np.sqrt(3.0) * c_om[1] * N_om * np.sum(wq_c * q_c**2 * np.exp(-0.75*q_c**2/Lam3**2) * chi_q_c * int_p_OS)
                G2_OS = G0_OS + 3.0 * (np.sum(wt0 * B_om[0] * u_S[0]) + np.sum(wt1 * B_om[1] * u_S[1]))
            denom_SM = 1.0 - H3 * G2_OO
            ImG_LL12 = Im_G2_LL12 + np.imag(H3 * (G2_OL**2) / denom_SM)
            ImG_SL12 = Im_G2_SL12 + np.imag(H3 * (G2_OS * G2_OL) / denom_SM)
            ImG_SS12 = Im_G2_SS12 + np.imag(H3 * (G2_OS**2) / denom_SM)
            Bom_qd = eval_B_om(np.array([q_d]), z, tnf)[0, 0]
            uOm_qd = np.sqrt(3.0 * R_D) * (Bom_qd + LAM12[0, 0] * np.sum(wt0 * Z_qd_c0 * u_Om[0]) + LAM12[0, 1] * np.sum(wt1 * Z_qd_c1 * u_Om[1]))
            M_pd_L12 = M_pd_L2 + H3 * G2_OL * uOm_qd / denom_SM
            M_pd_S12 = M_pd_S2 + H3 * G2_OS * uOm_qd / denom_SM
        else:
            ImG_LL12, ImG_SL12, ImG_SS12 = Im_G2_LL12, Im_G2_SL12, Im_G2_SS12
            M_pd_L12, M_pd_S12 = M_pd_L2, M_pd_S2
            G2_OO = G2_OL = G2_OS = 0.0j

        return dict(M_pd_L12=M_pd_L12, M_pd_S12=M_pd_S12, M_pd_32=M_pd_32,
                    ImG_LL12=ImG_LL12, ImG_SL12=ImG_SL12, ImG_SS12=ImG_SS12, ImG_32=Im_G32,
                    G2_OO=G2_OO, G2_OL=G2_OL, G2_OS=G2_OS)


def int_h2(a, b, g, bt):
    return (1.0/(a+g**2) - 1.0/(b+g**2)) + (1.0/(a+bt**2) - 1.0/(b+bt**2)) - 2.0/(bt**2 - g**2) * np.log(((b+g**2)*(a+bt**2)) / ((a+g**2)*(b+bt**2)))


def calibrate_H3(B_3_target, tnf):
    gL0, bL0, NL0 = hulthen_params(0.167, 2.78)
    r = solve_both_spins(-B_3_target, 64.0, gL0, bL0, NL0, 1.0, tnf, swf=None, L=0, bound_only=True)
    return float(1.0 / np.real(r["G2_OO"]))


def calibrate_P_Sig_167(swf, target_drop=-0.1086, B_3=B_3HE, H3=None, tnf=None, r_Ld_fm=2.78):
    gL, bL, N_Ld = hulthen_params(0.167, r_Ld_fm)
    k_3N = optimize.brentq(lambda k: DELTA_M - 0.167 - B_D + B_3 - np.sqrt(M_PI**2 + k**2) - k**2/(6.0*M_N), 0.0, 200.0)
    r0 = solve_both_spins(-B_3, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3, tnf, swf=swf, L=0, bound_only=True)
    aL = np.real(r0["G2_OL"]); aS = np.real(r0["G2_OS"])
    w_pv = F_PV; w_pc = (1.0/9.0) * F_PC * (k_3N / KBAR_L)**2
    def res_fn(P_S):
        pv_rat = (np.sqrt(1.0 - P_S) + np.sqrt(P_S) * C_SIG_OP * (aS / aL))**2
        tot_rat = (w_pv * pv_rat + w_pc * (1.0 - P_S)) / (w_pv + w_pc)
        return (tot_rat - 1.0) - target_drop
    return optimize.brentq(res_fn, 1e-6, 0.05)


def compute_exact_r_dir(B_L, gL, bL, N_Ld, k_peak, k_max):
    bpts = [0.0]
    for mult in (-40, -12, -4, -1.2, 0.0, 1.2, 4, 12, 40):
        p = k_peak + mult * gL
        if 0.0 < p < k_max: bpts.append(p)
    bpts.append(k_max)
    bpts = sorted(set(bpts))
    xg, wg = np.polynomial.legendre.leggauss(24)
    val = 0.0
    for ak, bk in zip(bpts[:-1], bpts[1:]):
        if bk - ak < 1e-9: continue
        ks = 0.5*(bk-ak)*xg + 0.5*(bk+ak); wks = 0.5*(bk-ak)*wg
        oms = np.sqrt(M_PI**2 + ks**2)
        E3s = DELTA_M - B_L - B_D - oms - ks**2 / (6.0 * M_N)
        qds = np.sqrt(np.maximum(0.0, (4.0/3.0) * M_N * (E3s + B_D)))
        Qs = (2.0/3.0) * ks
        S_dir = (2.0/3.0) * M_N * qds * (N_Ld**2) * int_h2((qds-Qs)**2, (qds+Qs)**2, gL, bL) / (4.0 * np.maximum(qds*Qs, 1e-15))
        wt = F_PV + F_PC * (ks / KBAR_L)**2
        val += float(np.sum(wks * (ks**2 / oms) / NORM_L * wt * S_dir))
    return val


def compute_all_channels(B_L, swf, P_S_167_val, r_Ld_fm, B_3, H3, tnf, L_max=2, n_k=7):
    gL, bL, N_Ld = hulthen_params(B_L, r_Ld_fm)
    rho_ratio = rho_LN_contact(B_L, r_Ld_fm) / rho_LN_contact(0.167, r_Ld_fm)
    P_S = P_S_167_val * rho_ratio
    cL = np.sqrt(max(0.0, 1.0 - P_S))
    cS = np.sqrt(max(0.0, P_S)) * C_SIG_OP

    k_3N = optimize.brentq(lambda k: DELTA_M - B_L - B_D + B_3 - np.sqrt(M_PI**2 + k**2) - k**2/(6.0*M_N), 0.0, 200.0)
    om_3N = np.sqrt(M_PI**2 + k_3N**2)
    eps = 1e-3
    r0 = solve_both_spins(-B_3, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3, tnf, swf=swf, L=0, bound_only=True)
    rp = solve_both_spins(-B_3+eps, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3, tnf, swf=None, L=0, bound_only=True)
    rm = solve_both_spins(-B_3-eps, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3, tnf, swf=None, L=0, bound_only=True)
    dG_OO = -(np.real(rp["G2_OO"] - rm["G2_OO"]) / (2.0 * eps))
    ov2_L = abs(r0["G2_OL"])**2 / dG_OO
    ov2_LS = abs(cL * r0["G2_OL"] + cS * r0["G2_OS"])**2 / dG_OO if swf is not None else ov2_L
    pf_3N = (3.0 * M_N * k_3N / (3.0 * M_N + om_3N)) / NORM_L
    w_pc_3N = (1.0/9.0) * F_PC * (k_3N / KBAR_L)**2
    r3N_L  = pf_3N * (F_PV + w_pc_3N) * ov2_L
    r3N_LS = pf_3N * (F_PV * ov2_LS + w_pc_3N * (1.0 - P_S) * ov2_L) if swf is not None else r3N_L

    k_max = optimize.brentq(lambda k: DELTA_M - B_L - np.sqrt(M_PI**2 + k**2) - k**2/(6.0*M_N), 0.0, 200.0)
    k_br = optimize.brentq(lambda k: DELTA_M - B_L - B_D - np.sqrt(M_PI**2 + k**2) - k**2/(6.0*M_N), 0.0, k_max)
    k_peak = optimize.brentq(lambda k: DELTA_M - B_L - np.sqrt(M_PI**2 + k**2) - k**2/(2.0*M_N), 0.0, k_max)
    r_dir_exact = compute_exact_r_dir(B_L, gL, bL, N_Ld, k_peak, k_max)

    bpts = [0.0, k_br, k_max]
    for mult in (-12.0, -3.0, 0.0, 3.0, 12.0):
        p = k_peak + mult * gL
        if 0.0 < p < k_max: bpts.append(p)
    bpts = sorted(set(bpts))
    clean = [bpts[0]]
    for p in bpts[1:]:
        if p - clean[-1] > max(1e-3, 0.15*gL): clean.append(p)
    clean[-1] = k_max

    xg, wg = np.polynomial.legendre.leggauss(n_k)
    drpd_L = drpd_LS = rppn_L = rppn_LS = 0.0
    for ak, bk in zip(clean[:-1], clean[1:]):
        ks = 0.5*(bk-ak)*xg + 0.5*(bk+ak); wks = 0.5*(bk-ak)*wg
        for k, wk in zip(ks, wks):
            om = np.sqrt(M_PI**2 + k**2)
            E_3N = DELTA_M - B_L - B_D - om - k**2 / (6.0 * M_N)
            if E_3N <= -B_D + 1e-6: continue
            Q = (2.0/3.0) * k
            q_d = np.sqrt((4.0/3.0) * M_N * (E_3N + B_D))
            w_pv = F_PV
            w_pc12 = (1.0/9.0) * F_PC * (k / KBAR_L)**2
            w_pc32 = (8.0/9.0) * F_PC * (k / KBAR_L)**2
            pref = wk * (k**2 / om) / NORM_L
            pf_pd = (2.0/3.0) * M_N * q_d

            dSpd12_L = dSpd12_LS = dSpd32_L = 0.0
            Sppn12_L = Sppn12_LS = Sppn32_L = 0.0
            for L in range(L_max + 1):
                psi_L_qd = float(np.real(hulthen_L(np.array([q_d]), Q, gL, bL, N_Ld, L=L)[0]))
                S_dir_L = pf_pd * (psi_L_qd**2)
                res = solve_both_spins(E_3N, Q, gL, bL, N_Ld, H3, tnf, swf=swf, L=L)
                s_pd_L = pf_pd * abs(res["M_pd_L12"])**2
                s_pd_LS = pf_pd * abs(cL * res["M_pd_L12"] + cS * res["M_pd_S12"])**2 if swf is not None else s_pd_L
                s_pd_32 = pf_pd * abs(res["M_pd_32"])**2
                dSpd12_L  += (s_pd_L - S_dir_L)
                dSpd12_LS += (s_pd_LS - (1.0 - P_S) * S_dir_L)
                dSpd32_L  += (s_pd_32 - S_dir_L)
                if E_3N > 0.0:
                    s_tot_L = -res["ImG_LL12"] / np.pi
                    s_tot_LS = -(cL**2 * res["ImG_LL12"] + 2*cL*cS * res["ImG_SL12"] + cS**2 * res["ImG_SS12"]) / np.pi if swf is not None else s_tot_L
                    s_tot_32 = -res["ImG_32"] / np.pi
                    Sppn12_L  += max(0.0, s_tot_L - s_pd_L)
                    Sppn12_LS += max(0.0, s_tot_LS - s_pd_LS)
                    Sppn32_L  += max(0.0, s_tot_32 - s_pd_32)

            drpd_L  += pref * ((w_pv + w_pc12) * dSpd12_L + w_pc32 * dSpd32_L)
            drpd_LS += pref * (w_pv * dSpd12_LS + (1.0 - P_S) * (w_pc12 * dSpd12_L + w_pc32 * dSpd32_L))
            rppn_L  += pref * ((w_pv + w_pc12) * Sppn12_L + w_pc32 * Sppn32_L)
            rppn_LS += pref * (w_pv * Sppn12_LS + (1.0 - P_S) * (w_pc12 * Sppn12_L + w_pc32 * Sppn32_L))

    rpd_L = r_dir_exact + drpd_L
    rpd_LS = (1.0 - P_S) * r_dir_exact + drpd_LS if swf is not None else rpd_L
    fsi_pd = spectator_pid_fsi(B_L, k_MeV=k_peak, r_Ld_fm=r_Ld_fm)
    return dict(
        B_L=B_L, P_S=P_S, rho_ratio=rho_ratio, r_dir=r_dir_exact,
        r3N_L=r3N_L, rpd_L=rpd_L, rppn_L=rppn_L, rtot_L=r3N_L+rpd_L+rppn_L,
        r3N_LS=r3N_LS, rpd_LS=rpd_LS, rppn_LS=rppn_LS, rtot_LS=r3N_LS+rpd_LS+rppn_LS,
        fsi_pd=fsi_pd,
    )


def full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167):
    f_pd_pim = 1.0 + r["fsi_pd"]["d_pim"] + d_pd_short_167 * r["rho_ratio"]
    f_pd_pi0 = 1.0 + r["fsi_pd"]["d_pi0"] + d_pd_short_167 * r["rho_ratio"]
    r3_pim = F_pi_3He * r["r3N_LS"]
    r3_pi0 = F_pi_3H  * r["r3N_LS"]
    rpd_pim = f_pd_pim * r["rpd_LS"]
    rpd_pi0 = f_pd_pi0 * r["rpd_LS"]
    rppn_pim = F_pi_ppn * r["rppn_LS"]
    rppn_pi0 = (1.0 + 0.7*(F_pi_ppn - 1.0)) * r["rppn_LS"]

    rtot_pim = r3_pim + rpd_pim + rppn_pim
    rtot_pi0 = r3_pi0 + rpd_pi0 + rppn_pi0
    r_mes = (2.0/3.0) * rtot_pim + (1.0/3.0) * rtot_pi0
    r_np = d_np_167 * r["rho_ratio"]
    r_tot = r_mes + r_np
    tau = TAU_L / r_tot
    R3 = r3_pim / rtot_pim
    G3He = (2.0/3.0) * GAMMA_L_GHZ * r3_pim
    return dict(r3_pim=r3_pim, rpd_pim=rpd_pim, rppn_pim=rppn_pim, r_np=r_np, r_mes=r_mes, r_tot=r_tot, tau=tau, R3=R3, G3He=G3He)


def triton_2body_binding():
    """Two-body-only (H3 = 0) Yamaguchi triton binding energy where det(I - K12) = 0."""
    q_r, wq_r = make_real_mesh(None, n1=22, n2=24)
    Nq = len(q_r)
    def det_fn(B3):
        E = -B3
        w0 = wq_r * q_r**2 * np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_T, LAM_T))
        w1 = wq_r * q_r**2 * np.real(tau_alpha(E - 0.75 * q_r**2 / M_N, BETA_S, LAM_S))
        Z00 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_T, BETA_T, L=0))
        Z01 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_T, BETA_S, L=0))
        Z11 = np.real(Z_exact(q_r[:, None], q_r[None, :], E, BETA_S, BETA_S, L=0))
        K = np.zeros((2 * Nq, 2 * Nq))
        K[:Nq, :Nq] = LAM12[0, 0] * Z00 * w0[None, :]
        K[:Nq, Nq:] = LAM12[0, 1] * Z01 * w1[None, :]
        K[Nq:, :Nq] = LAM12[1, 0] * Z01.T * w0[None, :]
        K[Nq:, Nq:] = LAM12[1, 1] * Z11 * w1[None, :]
        return float(np.linalg.det(np.eye(2 * Nq) - K))
    return float(optimize.brentq(det_fn, 9.0, 12.0))


def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: COUPLED-CHANNEL SEPARABLE 3-BODY FADDEEV CALCULATION")
    print("=" * 78)

    B3_2body = triton_2body_binding()
    assert abs(B3_2body - 10.723) < 0.01
    tnf0 = make_3nf(260.0)
    H3_3H = calibrate_H3(B_3H, tnf0)
    H3_3He = calibrate_H3(B_3HE, tnf0)
    a12_3H, a32 = nd_scattering_lengths(H3_3H, tnf0)
    a12_3He, _ = nd_scattering_lengths(H3_3He, tnf0)
    assert abs(a32 - 6.314) < 0.02 and abs(a12_3H - 0.637) < 0.03
    print(f"  Yamaguchi 3S1: beta_t={BETA_T:.2f} MeV | 1S0: beta_s={BETA_S:.2f} MeV | 2-body-only B(3H)={B3_2body:.3f} MeV")
    print(f"  [PASS] 3N calibration (Lam3=260 MeV): H3(3H=8.4818)={H3_3H:.4f} MeV => a_1/2={a12_3H:.3f} fm (exp 0.65+/-0.04), a_3/2={a32:.3f} fm (exp 6.35)")
    print(f"         Physical 3He daughter:         H3(3He=7.7180)={H3_3He:.4f} MeV => a_1/2={a12_3He:.3f} fm")

    swf0 = make_sigma_wf(120.0, 500.0, 220.0, 550.0)

    # 3A. Exact 3-body optical theorem (E <= 0) & contour invariance (E > 0) WITH 3NF + Sigma-NN!
    gL0, bL0, NL0 = hulthen_params(0.167, 2.78)
    for E in (-1.5, -0.2):
        r = solve_both_spins(E, 64.0, gL0, bL0, NL0, H3_3He, tnf0, swf=swf0, L=0, compute_im_negE=True)
        q_d = np.sqrt((4.0/3.0) * M_N * (E + B_D))
        pf = (2.0/3.0) * M_N * q_d
        sLL_t, sLL_p = -r["ImG_LL12"]/np.pi, pf * abs(r["M_pd_L12"])**2
        sSL_t, sSL_p = -r["ImG_SL12"]/np.pi, pf * np.real(np.conj(r["M_pd_L12"]) * r["M_pd_S12"])
        sSS_t, sSS_p = -r["ImG_SS12"]/np.pi, pf * abs(r["M_pd_S12"])**2
        eLL = abs(sLL_t - sLL_p) / abs(sLL_t)
        eSL = abs(sSL_t - sSL_p) / abs(sSL_t)
        eSS = abs(sSS_t - sSS_p) / abs(sSS_t)
        assert eLL < 1e-5 and eSL < 1e-12 and eSS < 1e-12
        print(f"  [PASS] Optical theorem E={E:+5.2f} MeV (3NF+Sigma): LL={eLL:.2e}, SL={eSL:.2e}, SS={eSS:.2e}")

    r_c1 = solve_both_spins(5.0, 64.0, gL0, bL0, NL0, H3_3He, tnf0, swf=swf0, L=0, theta_deg=7.5)
    r_c2 = solve_both_spins(5.0, 64.0, gL0, bL0, NL0, H3_3He, tnf0, swf=swf0, L=0, theta_deg=10.5)
    dcLL = abs(r_c1["ImG_LL12"] - r_c2["ImG_LL12"]) / abs(r_c1["ImG_LL12"])
    dcSL = abs(r_c1["ImG_SL12"] - r_c2["ImG_SL12"]) / abs(r_c1["ImG_SL12"])
    assert dcLL < 5e-4 and dcSL < 5e-4
    print(f"  [PASS] Above-breakup contour invariance E=+5.0 MeV (7.5 vs 10.5 deg): dLL={dcLL:.2e}, dSL={dcSL:.2e}")

    # 3B. Calibrate Framework I (r_Ld = 2.78 fm, Kohno-Kamada NLO13/19) & Framework II (Gazda NCSM 1.276 GHz)
    ps_fw1 = calibrate_P_Sig_167(swf0, target_drop=-0.1086, B_3=B_3HE, H3=H3_3He, tnf=tnf0, r_Ld_fm=2.78)

    def g3he_bound_only(r_Ld, bl, with_sig=True, with_dw=True):
        ps = calibrate_P_Sig_167(swf0, target_drop=-0.1086, B_3=B_3HE, H3=H3_3He, tnf=tnf0, r_Ld_fm=r_Ld) if with_sig else 0.0
        gL, bL, N_Ld = hulthen_params(bl, r_Ld)
        rho_rat = rho_LN_contact(bl, r_Ld) / rho_LN_contact(0.167, r_Ld)
        P_S = ps * rho_rat
        cL = np.sqrt(1.0 - P_S); cS = np.sqrt(P_S) * C_SIG_OP
        k_3N = optimize.brentq(lambda k: DELTA_M - bl - B_D + B_3HE - np.sqrt(M_PI**2 + k**2) - k**2/(6.0*M_N), 0.0, 200.0)
        om_3N = np.sqrt(M_PI**2 + k_3N**2)
        eps = 1e-3
        r0 = solve_both_spins(-B_3HE, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3_3He, tnf0, swf=swf0 if with_sig else None, L=0, bound_only=True)
        rp = solve_both_spins(-B_3HE+eps, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3_3He, tnf0, swf=None, L=0, bound_only=True)
        rm = solve_both_spins(-B_3HE-eps, (2.0/3.0)*k_3N, gL, bL, N_Ld, H3_3He, tnf0, swf=None, L=0, bound_only=True)
        dG_OO = -(np.real(rp["G2_OO"] - rm["G2_OO"]) / (2.0 * eps))
        ov2_L = abs(r0["G2_OL"])**2 / dG_OO
        ov2_LS = abs(cL * r0["G2_OL"] + cS * r0["G2_OS"])**2 / dG_OO if with_sig else ov2_L
        pf_3N = (3.0 * M_N * k_3N / (3.0 * M_N + om_3N)) / NORM_L
        w_pc = (1.0/9.0) * F_PC * (k_3N / KBAR_L)**2
        r3N = pf_3N * (F_PV * ov2_LS + w_pc * (1.0 - P_S) * ov2_L)
        return (2.0/3.0) * GAMMA_L_GHZ * (1.152 if with_dw else 1.0) * r3N

    r_eff_fw2 = optimize.brentq(lambda r: g3he_bound_only(r, 0.167) - 1.276, 0.5, 2.5)
    ps_fw2 = calibrate_P_Sig_167(swf0, target_drop=-0.1086, B_3=B_3HE, H3=H3_3He, tnf=tnf0, r_Ld_fm=r_eff_fw2)
    g_kamada = g3he_bound_only(2.78, 0.143, with_sig=False, with_dw=False)
    assert abs(g_kamada / 0.936 - 1.0) < 0.015
    print(f"  [PASS] Kamada 1998 benchmark (B_L=0.143 MeV, PW Lambda): FW I = {g_kamada:.4f} GHz vs Kamada 0.936 GHz ({(g_kamada/0.936-1)*100:+.2f}%)")
    gazda_pts = [(0.066, 0.944), (0.135, 1.180), (0.161, 1.253), (0.167, 1.276)]
    g_chk = [(bl, gref, g3he_bound_only(r_eff_fw2, bl)) for bl, gref in gazda_pts]
    assert abs(g_chk[1][2] - 1.180) < 0.005 and abs(g_chk[2][2] - 1.253) < 0.010 and abs(g_chk[3][2] - 1.276) < 0.001
    print(f"  [PASS] Gazda 2024 Table I benchmark (FW II r_Ld_eff={r_eff_fw2:.3f} fm): " +
          ", ".join(f"{bl*1e3:.0f}keV: {gv:.3f}({gref:.3f})" for bl, gref, gv in g_chk))
    print(f"  Calibrated P_Sigma(31S0, 0.167 MeV): FW I = {ps_fw1*100:.4f}%, FW II = {ps_fw2*100:.4f}%")
    kp_167 = optimize.brentq(lambda k: DELTA_M - 0.167 - np.sqrt(M_PI**2 + k**2) - k**2/(2.0*M_N), 0.0, 200.0)
    kp_523 = optimize.brentq(lambda k: DELTA_M - 0.523 - np.sqrt(M_PI**2 + k**2) - k**2/(2.0*M_N), 0.0, 200.0)
    f167_sp = spectator_pid_fsi(0.167, k_MeV=kp_167, r_Ld_fm=2.78)
    f523_sp = spectator_pid_fsi(0.523, k_MeV=kp_523, r_Ld_fm=2.78)
    print(f"  Spectator pi-d FSI at k_peak (no pi-N3 double counting): 0.167 MeV (k={kp_167:.1f} MeV) -> strong={f167_sp['d_strong']*100:+.2f}%, Coul={f167_sp['d_coul']*100:+.2f}%, pi-={f167_sp['d_pim']*100:+.2f}% | 0.523 MeV (k={kp_523:.1f} MeV) -> strong={f523_sp['d_strong']*100:+.2f}%, Coul={f523_sp['d_coul']*100:+.2f}%, pi-={f523_sp['d_pim']*100:+.2f}%")

    # 3C. Sigma-NN spatial-shape sensitivity test at B_L = 0.167 MeV (all calibrated to -10.86% on 3He!)
    print("\n  [CHECK] Sigma-NN spatial-shape sensitivity in ALL channels at B_L = 0.167 MeV (FW I):")
    d_tots_sig = []
    r167_fw1_cached = None
    for sname, Lp1, Lp2, Lq1, Lq2 in [
        ("compact (default)", 120.0, 500.0, 220.0, 550.0),
        ("tighter p3",        140.0, 550.0, 280.0, 600.0),
        ("softer p3",          90.0, 400.0, 160.0, 450.0),
    ]:
        swf = swf0 if sname == "compact (default)" else make_sigma_wf(Lp1, Lp2, Lq1, Lq2)
        ps = ps_fw1 if sname == "compact (default)" else calibrate_P_Sig_167(swf, target_drop=-0.1086, B_3=B_3HE, H3=H3_3He, tnf=tnf0, r_Ld_fm=2.78)
        rs = compute_all_channels(0.167, swf, ps, 2.78, B_3HE, H3_3He, tnf0, L_max=2, n_k=7)
        if sname == "compact (default)":
            r167_fw1_cached = rs
        d3 = (rs["r3N_LS"]/rs["r3N_L"] - 1)*100
        dpd = (rs["rpd_LS"]/rs["rpd_L"] - 1)*100
        dppn = (rs["rppn_LS"]/rs["rppn_L"] - 1)*100
        dtot = (rs["rtot_LS"]/rs["rtot_L"] - 1)*100
        d_tots_sig.append(dtot)
        print(f"    {sname:18s} (P_S={ps*100:.3f}%): d3He={d3:+.2f}%, d_pd={dpd:+.2f}%, d_ppn={dppn:+.2f}%, d_TOT={dtot:+.2f}%")
    assert max(d_tots_sig) - min(d_tots_sig) < 0.15

    # Direct partial-wave & k-quadrature convergence verification at B_L = 0.167 MeV (L_max=2,n_k=7 vs L_max=3,n_k=9)
    r167_hi = compute_all_channels(0.167, swf0, ps_fw1, 2.78, B_3HE, H3_3He, tnf0, L_max=3, n_k=9)
    c167_base = full_observables(r167_fw1_cached)
    c167_hi = full_observables(r167_hi)
    d_conv_tot = abs(c167_hi["r_tot"] / c167_base["r_tot"] - 1.0)
    assert d_conv_tot < 1.5e-3
    print(f"  [PASS] Partial-wave/quadrature convergence (0.167 MeV, L<=2,n_k=7 vs L<=3,n_k=9): dGamma_tot={d_conv_tot*100:.2f}%, dtau={c167_hi['tau']-c167_base['tau']:+.2f} ps, dR3={c167_hi['R3']-c167_base['R3']:+.4f}")

    # 3D. Full B_Lambda tables for BOTH Framework I and Framework II
    bl_nodes = np.array([1e-5, 1e-4, 0.001, 0.010, 0.040, 0.063, 0.102, 0.130, 0.167, 0.250, 0.406, 0.523, 0.583, 0.680])
    fw_data = {}
    for fw_name, r_Ld, ps_val in [("I", 2.78, ps_fw1), ("II", r_eff_fw2, ps_fw2)]:
        rows = []
        print(f"\n  === FRAMEWORK {fw_name} (r_Ld = {r_Ld:.3f} fm, B_3 = B_3He = {B_3HE:.3f} MeV) ===")
        print(f"  {'B_L':>7s} | {'PW_L':>6s} {'PW_LS':>6s} | {'3He':>6s} {'pd':>6s} {'ppn':>6s} {'np':>6s} | {'TOT':>6s} {'tau(ps)':>7s} {'+-th':>5s} | {'R3':>6s} {'+-th':>5s} | {'G3He':>6s}")
        for bl in bl_nodes:
            if fw_name == "I" and bl == 0.167:
                r = r167_fw1_cached
            else:
                r = compute_all_channels(bl, swf0, ps_val, r_Ld, B_3HE, H3_3He, tnf0, L_max=2, n_k=7)
            c = full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167)
            c_lo_fsi = full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.000, F_pi_ppn=1.000, d_np_167=DELTA_NP_167)
            c_hi_fsi = full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.050, F_pi_ppn=1.150, d_np_167=DELTA_NP_167)
            c_lo_3n  = full_observables(r, F_pi_3He=1.112, F_pi_3H=1.070, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167)
            c_hi_3n  = full_observables(r, F_pi_3He=1.192, F_pi_3H=1.150, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167)
            c_lo_np  = full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167 - 0.006)
            c_hi_np  = full_observables(r, F_pi_3He=1.152, F_pi_3H=1.110, d_pd_short_167=0.025, F_pi_ppn=1.075, d_np_167=DELTA_NP_167 + 0.006)
            sig_tau_sig = 0.5 * abs(TAU_L / (c["r_tot"] + (r["rtot_L"] - r["rtot_LS"])) - c["tau"])
            sig_R3_sig  = 0.5 * abs((1.152 * r["r3N_L"]) / (1.152 * r["r3N_L"] + c["rpd_pim"] + c["rppn_pim"]) - c["R3"])
            sig_tau_c = 0.5 * abs(c_lo_fsi["tau"] - c_hi_fsi["tau"])
            sig_tau_3 = 0.5 * abs(c_lo_3n["tau"] - c_hi_3n["tau"])
            sig_tau_n = 0.5 * abs(c_lo_np["tau"] - c_hi_np["tau"])
            sig_tau_L = SIG_TAU_L * (c["tau"] / TAU_L)
            rel_sr_3He = 0.08 if fw_name == "I" else 0.07
            sig_tau_sr = 2.2 * min(1.5, r["rho_ratio"])
            sig_R3_c = 0.5 * abs(c_lo_fsi["R3"] - c_hi_fsi["R3"])
            sig_R3_3 = 0.5 * abs(c_lo_3n["R3"] - c_hi_3n["R3"])
            sig_R3_sr = c["R3"] * (1.0 - c["R3"]) * rel_sr_3He

            sig_tau = float(np.sqrt(sig_tau_c**2 + sig_tau_3**2 + sig_tau_n**2 + sig_tau_L**2 + sig_tau_sig**2 + sig_tau_sr**2))
            sig_R3  = float(np.sqrt(sig_R3_c**2 + sig_R3_3**2 + sig_R3_sig**2 + sig_R3_sr**2))
            sig_G3  = float(c["G3He"] * np.sqrt((0.04/1.152)**2 + 0.05**2 + rel_sr_3He**2))

            row = dict(B_L=bl, r=r, c=c, sig_tau=sig_tau, sig_R3=sig_R3, sig_G3=sig_G3,
                       tau_lo=c_hi_fsi["tau"], tau_hi=c_lo_fsi["tau"], R3_lo=c_hi_fsi["R3"], R3_hi=c_lo_fsi["R3"])
            rows.append(row)
            if bl in (1e-5, 1e-4, 0.001, 0.010, 0.063, 0.102, 0.130, 0.167, 0.406, 0.523, 0.583):
                print(f"  {bl:7.5f} | {r['rtot_L']:6.4f} {r['rtot_LS']:6.4f} | {c['r3_pim']:6.4f} {c['rpd_pim']:6.4f} {c['rppn_pim']:6.4f} {c['r_np']:6.4f} | {c['r_tot']:6.4f} {c['tau']:7.2f} {sig_tau:5.1f} | {c['R3']:6.4f} {sig_R3:5.3f} | {c['G3He']:6.3f}")

        # Exact B_Lambda -> 0+ limit assertions (at B_L = 10 eV, within < 0.7 ps of 263.2 ps across entire FSI band!)
        assert abs(rows[0]["c"]["tau"] - TAU_L) < 0.7, f"FW {fw_name} must converge to 263.2 ps as B_L -> 0+"
        assert abs(rows[0]["tau_lo"] - TAU_L) < 0.8 and abs(rows[0]["tau_hi"] - TAU_L) < 0.8
        print(f"  [PASS] Exact B_L->0+ limit (B_L=10 eV, FW {fw_name}): tau = {rows[0]['c']['tau']:.2f} ps (FSI band {rows[0]['tau_lo']:.2f}..{rows[0]['tau_hi']:.2f} ps -> 263.20 ps)")
        fw_data[fw_name] = rows

    # 3E. Key systematic sensitivity checks at B_L = 0.167 & 0.523 MeV (reusing cached FW I Faddeev amplitudes where identical)
    r167_fw1 = next(row["r"] for row in fw_data["I"] if row["B_L"] == 0.167)
    r523_fw1 = next(row["r"] for row in fw_data["I"] if row["B_L"] == 0.523)
    print("\n  === SYSTEMATIC SENSITIVITY CHECKS AT B_L = 0.167 & 0.523 MeV ===")
    print(f"  {'Variant':32s} | {'G3He(167)':>9s} {'tau(167)':>8s} {'R3(167)':>7s} | {'G3He(523)':>9s} {'tau(523)':>8s} {'R3(523)':>7s}")
    for lbl, rLd, B3, L3, dsig, F3h, F3t, dsh, Fpp in [
        ("FW I central (r=2.78, B3=3He)",  2.78, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("B3 = B_3H = 8.482 MeV",          2.78, B_3H,  260.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("r_Ld = 0.00 fm (zero-range LO)", 0.00, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("r_Ld = 2.30 fm",                 2.30, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("r_Ld = 3.30 fm (extreme large)", 3.30, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("3NF cutoff Lam3 = 200 MeV",      2.78, B_3HE, 200.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("3NF cutoff Lam3 = 320 MeV",      2.78, B_3HE, 320.0, -0.1086, 1.152, 1.110, 0.025, 1.075),
        ("NO Sigma-NN (0%)",               2.78, B_3HE, 260.0,  0.0000, 1.152, 1.110, 0.025, 1.075),
        ("Strong Sigma-NN (-16%)",         2.78, B_3HE, 260.0, -0.1600, 1.152, 1.110, 0.025, 1.075),
        ("PW pions (zero pion FSI)",       2.78, B_3HE, 260.0, -0.1086, 1.000, 1.000, 0.000, 1.000),
        ("Spectator pi-d FSI only (lo)",   2.78, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.000, 1.000),
        ("Upper short-range cont FSI(hi)", 2.78, B_3HE, 260.0, -0.1086, 1.152, 1.110, 0.050, 1.150),
    ]:
        if rLd == 2.78 and B3 == B_3HE and L3 == 260.0 and dsig == -0.1086:
            r1 = dict(r167_fw1); r2 = dict(r523_fw1)
        elif rLd == 2.78 and B3 == B_3HE and L3 == 260.0 and abs(dsig) < 1e-9:
            r1 = dict(r167_fw1, r3N_LS=r167_fw1["r3N_L"], rpd_LS=r167_fw1["rpd_L"], rppn_LS=r167_fw1["rppn_L"], rtot_LS=r167_fw1["rtot_L"])
            r2 = dict(r523_fw1, r3N_LS=r523_fw1["r3N_L"], rpd_LS=r523_fw1["rpd_L"], rppn_LS=r523_fw1["rppn_L"], rtot_LS=r523_fw1["rtot_L"])
        else:
            tnf_v = tnf0 if L3 == 260.0 else make_3nf(L3)
            H3_v = H3_3He if (L3 == 260.0 and B3 == B_3HE) else (H3_3H if (L3 == 260.0 and B3 == B_3H) else calibrate_H3(B3, tnf_v))
            ps_v = 0.0 if abs(dsig) < 1e-9 else calibrate_P_Sig_167(swf0, target_drop=dsig, B_3=B3, H3=H3_v, tnf=tnf_v, r_Ld_fm=rLd)
            r1 = compute_all_channels(0.167, swf0 if ps_v > 0 else None, ps_v, rLd, B3, H3_v, tnf_v, L_max=2, n_k=7)
            r2 = compute_all_channels(0.523, swf0 if ps_v > 0 else None, ps_v, rLd, B3, H3_v, tnf_v, L_max=2, n_k=7)
        if F3h == 1.0:
            # Pure PW pions: also zero out spectator pi-d FSI
            for rr in (r1, r2):
                rr["fsi_pd"] = dict(d_s=0.0, d_p=0.0, d_strong=0.0, d_coul=0.0, d_pim=0.0, d_pi0=0.0)
        c1 = full_observables(r1, F_pi_3He=F3h, F_pi_3H=F3t, d_pd_short_167=dsh, F_pi_ppn=Fpp)
        c2 = full_observables(r2, F_pi_3He=F3h, F_pi_3H=F3t, d_pd_short_167=dsh, F_pi_ppn=Fpp)
        print(f"  {lbl:32s} | {c1['G3He']:9.3f} {c1['tau']:8.2f} {c1['R3']:7.4f} | {c2['G3He']:9.3f} {c2['tau']:8.2f} {c2['R3']:7.4f}")

    # Build smooth cubic-in-sqrt(B_L) interpolators & verify accuracy at intermediate point B_L = 0.092 MeV
    u_nodes = np.sqrt(bl_nodes)
    interps = {}
    for fw_name in ("I", "II"):
        rows = fw_data[fw_name]
        interps[fw_name] = {
            k: interpolate.CubicSpline(u_nodes, [row["c"][k] if k in row["c"] else row[k] for row in rows])
            for k in ("tau", "R3", "G3He", "sig_tau", "sig_R3", "sig_G3")
        }

    def theory_eval(bl):
        u = np.sqrt(bl)
        return {fw: {k: float(interps[fw][k](u)) for k in interps[fw]} for fw in ("I", "II")}

    r092_dir = compute_all_channels(0.092, swf0, ps_fw1, 2.78, B_3HE, H3_3He, tnf0, L_max=2, n_k=7)
    c092_dir = full_observables(r092_dir)
    c092_spl = theory_eval(0.092)["I"]
    assert abs(c092_spl["tau"] - c092_dir["tau"]) / c092_dir["tau"] < 5e-4
    assert abs(c092_spl["R3"] - c092_dir["R3"]) / c092_dir["R3"] < 5e-4
    print(f"  [PASS] Spline verification at B_L=0.092 MeV (FW I): tau={c092_spl['tau']:.2f} vs direct {c092_dir['tau']:.2f} ps; R3={c092_spl['R3']:.4f} vs {c092_dir['R3']:.4f}")
    return theory_eval, fw_data


# ==============================================================================
# SECTION 4: 2026 GLOBAL DATA COMBINATION & JOINT WEAK-DECAY CONSISTENCY TESTS
# ==============================================================================
# Exact 64-bin integral-preserving representation of Mainz DB star2026_H3L_binding.txt
# (STAR PRL 136, 242303 (2026), arXiv:2511.15493; matches 10,000-pt quantiles to <0.4 keV)
STAR_EDGES = np.array([
    0.0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.055,
    0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095, 0.1, 0.105, 0.11, 0.115,
    0.12, 0.125, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16, 0.165, 0.17, 0.175,
    0.18, 0.185, 0.19, 0.195, 0.2, 0.225, 0.25, 0.275, 0.3, 0.325, 0.35, 0.375,
    0.4, 0.425, 0.45, 0.475, 0.5, 0.525, 0.55, 0.575, 0.6, 0.625, 0.65, 0.675,
    0.7, 0.725, 0.75, 0.775, 0.8
])
STAR_PBINS = np.array([
    0.0, 0.0, 0.000777659, 0.0122428, 0.031212, 0.0532588, 0.079992, 0.0956712,
    0.0957792, 0.0863165, 0.0724035, 0.0607366, 0.053364, 0.0444986, 0.0388289,
    0.0342418, 0.0285177, 0.0248611, 0.0216028, 0.018805, 0.0165857, 0.0149411,
    0.0127502, 0.0112, 0.00973353, 0.00857925, 0.00721874, 0.00642448, 0.00588684,
    0.00491677, 0.00443777, 0.00362975, 0.00328381, 0.00296338, 0.00257855,
    0.00244214, 0.00221117, 0.00205555, 0.00191114, 0.00171441, 0.00635828,
    0.00381769, 0.00269608, 0.0019109, 0.0013769, 0.00116157, 0.000893187,
    0.00074396, 0.000578044, 0.000393602, 0.000296162, 0.000235042, 0.000221529,
    8.83307e-05, 0.000164896, 0.000135282, 9.51992e-05, 0.000110472, 3.82429e-05,
    3.82669e-05, 3.22424e-05, 2.16016e-05, 0.0, 1.80014e-05
])


def fit_split_normal(data):
    def chi2_fn(mu):
        return sum(((mu - v) / (ep if mu >= v else em))**2 for _, v, ep, em in data)
    res = optimize.minimize_scalar(chi2_fn, bounds=(-0.5, 500.0), method="bounded")
    mu0, c0 = float(res.x), float(res.fun)
    ndf = len(data) - 1
    mu_hi = optimize.brentq(lambda x: chi2_fn(x) - (c0 + 1.0), mu0, mu0 + 200.0)
    mu_lo = optimize.brentq(lambda x: chi2_fn(x) - (c0 + 1.0), mu0 - 200.0, mu0)
    birge = float(np.sqrt(c0 / ndf)) if (ndf > 0 and c0 > ndf) else 1.0
    return dict(val=mu0, ep=mu_hi-mu0, em=mu0-mu_lo, ep_b=(mu_hi-mu0)*birge, em_b=(mu0-mu_lo)*birge,
                chi2=c0, ndf=ndf, p=float(stats.chi2.sf(c0, ndf)) if ndf > 0 else 1.0, birge=birge)


def run_section_4(theory_eval):
    print("\n" + "=" * 78)
    print("SECTION 4: 2026 GLOBAL EXPERIMENTAL DATA & JOINT WEAK-DECAY CONSISTENCY TESTS")
    print("=" * 78)

    # 4A. Lifetime combinations
    tau_modern_rhi = [
        ("ALICE 2019",        242.0, quad(34.0, 17.0), quad(38.0, 17.0)),
        ("STAR 2022",         221.0, quad(15.0, 19.0), quad(15.0, 19.0)),
        ("ALICE 2023",        253.0, quad(11.0,  6.0), quad(11.0,  6.0)),
        ("STAR 2024 matter",  254.0, quad(28.0, 14.0), quad(28.0, 14.0)),
        ("STAR 2024 anti",    238.0, quad(33.0, 28.0), quad(33.0, 28.0)),
        ("HADES 2026",        239.0, quad(23.0, 18.0), quad(23.0, 18.0)),
    ]
    tau_early_rhi = [
        ("Dubna 1992",        240.0, 170.0, 100.0),
        ("STAR 2010",         182.0, quad(89.0, 27.0), quad(45.0, 27.0)),
        ("HypHI 2013",        183.0, quad(42.0, 37.0), quad(32.0, 37.0)),
        ("ALICE 2016",        181.0, quad(54.0, 33.0), quad(39.0, 33.0)),
        ("STAR 2018",         142.0, quad(24.0, 29.0), quad(21.0, 29.0)),
    ]
    tau_curated = [
        ("Keyes 1968",        232.0,  45.0,  34.0),
        ("Phillips 1969",     285.0, 127.0, 105.0),
        ("Bohm 1970",         128.0,  35.0,  26.0),
        ("Keyes 1970",        264.0,  84.0,  52.0),
        ("Keyes 1973",        246.0,  62.0,  41.0),
    ] + tau_early_rhi + tau_modern_rhi
    tau_mod_plus_wasa = tau_modern_rhi + [("WASA-FRS 2026 pre", 234.0, quad(4.0, 10.0), quad(4.0, 10.0))]

    r_mod = fit_split_normal(tau_modern_rhi)
    r_rhi = fit_split_normal(tau_early_rhi + tau_modern_rhi)
    r_cur = fit_split_normal(tau_curated)
    r_mod_w = fit_split_normal(tau_mod_plus_wasa)
    tau_mainz, stau_mainz = 238.0, 8.5  # Mainz DB 2026 (Gal 2610.40173): 238 +9/-8 ps
    print(f"  Lifetime Modern RHI (n=6):        {r_mod['val']:.1f} +/- {r_mod['ep']:.1f} ps (chi2/ndf={r_mod['chi2']:.2f}/5, p={r_mod['p']:.3f})")
    print(f"  Lifetime Modern + WASA pre (n=7): {r_mod_w['val']:.1f} +/- {r_mod_w['ep']:.1f} ps (chi2/ndf={r_mod_w['chi2']:.2f}/6, p={r_mod_w['p']:.3f})")
    print(f"  Lifetime All RHI (n=11):          {r_rhi['val']:.1f} +/- {r_rhi['ep_b']:.1f} ps (S={r_rhi['birge']:.2f}, chi2/ndf={r_rhi['chi2']:.2f}/10, p={r_rhi['p']:.3f})")
    print(f"  Lifetime Curated (n=16):          {r_cur['val']:.1f} +{r_cur['ep_b']:.1f}/-{r_cur['em_b']:.1f} ps (S={r_cur['birge']:.2f}, chi2/ndf={r_cur['chi2']:.2f}/15, p={r_cur['p']:.3f})")

    # 4B. World R_3 (exact 9 published entries in Mainz DB + STAR prelim Leung 2022)
    R3_pub = [
        ("Ammar 1961",  0.33, 0.10, 0.13), ("Block 1962",  0.44, 0.12, 0.12),
        ("Ammar 1962",  0.39, 0.12, 0.07), ("Ismail 1963", 0.38, 0.10, 0.10),
        ("Block 1964",  0.39, 0.07, 0.07), ("Keyes 1968",  0.38, 0.09, 0.09),
        ("Keyes 1970",  0.36, 0.08, 0.06), ("Keyes 1973",  0.30, 0.07, 0.07),
        ("STAR 2018",   0.32, quad(0.05, 0.08), quad(0.05, 0.08)),
    ]
    R3_all = R3_pub + [("STAR prelim", 0.272, quad(0.030, 0.042), quad(0.030, 0.042))]
    r3p = fit_split_normal(R3_pub); r3a = fit_split_normal(R3_all)
    sR3_pub = 0.5 * (r3p["ep"] + r3p["em"])
    sR3_pre = 0.5 * (r3a["ep"] + r3a["em"])
    G3He_exp_pub = (2.0 / 3.0) * r3p["val"] / ((1 + DELTA_NP_167) * tau_mainz * 1e-3)
    sG3He_pub = G3He_exp_pub * np.sqrt((sR3_pub / r3p["val"])**2 + (stau_mainz / tau_mainz)**2 + (0.006 / 1.023)**2)
    G3He_exp_pre = (2.0 / 3.0) * r3a["val"] / ((1 + DELTA_NP_167) * tau_mainz * 1e-3)
    sG3He_pre = G3He_exp_pre * np.sqrt((sR3_pre / r3a["val"])**2 + (stau_mainz / tau_mainz)**2 + (0.006 / 1.023)**2)
    print(f"  World R3 pub (n=9):               {r3p['val']:.4f} +{r3p['ep']:.4f}/-{r3p['em']:.4f} (chi2/ndf={r3p['chi2']:.2f}/8, p={r3p['p']:.3f})")
    print(f"  World R3 + STAR pre (n=10):       {r3a['val']:.4f} +/- {sR3_pre:.4f} (chi2/ndf={r3a['chi2']:.2f}/9, p={r3a['p']:.3f})")
    print(f"  Model-indep Gamma_3He^exp:        {G3He_exp_pub:.3f} +/- {sG3He_pub:.3f} GHz (pub R3); {G3He_exp_pre:.3f} +/- {sG3He_pre:.3f} GHz (+STAR pre)")

    # 4C. MAMI 2026 kinematics & 2026 4_Lambda H anchor shift
    def B_L_from_p(p, m_core, m_dau):
        return m_core + M_L - (np.sqrt(m_dau**2 + p**2) + np.sqrt(M_PIM**2 + p**2))
    def p_from_B_L(B_L, m_core, m_dau):
        m_hyp = m_core + M_L - B_L
        return np.sqrt((m_hyp**2 + m_dau**2 - M_PIM**2)**2 - 4 * m_hyp**2 * m_dau**2) / (2 * m_hyp)

    p4_S = 132.867
    dp_MAMI, sdp_MAMI = 19.078, quad(0.022, 0.036)
    B4_S = B_L_from_p(p4_S, M_3H, M_4HE)
    B3_MAMI = B_L_from_p(p4_S - dp_MAMI, M_D, M_3HE)
    dB3_dp = abs(B_L_from_p(p4_S - dp_MAMI + 1e-3, M_D, M_3HE) - B3_MAMI) / 1e-3
    dB4_dp = abs(B_L_from_p(p4_S + 1e-3, M_3H, M_4HE) - B4_S) / 1e-3
    assert abs(B3_MAMI - 0.523) < 0.001

    h4_data = [(B4_S, 0.077), (2.220, quad(0.06, 0.14)), (2.250, quad(0.10, 0.06)), (2.240, quad(0.02, 0.04))]
    w4 = np.array([1.0 / s**2 for _, s in h4_data])
    B4_comb = float(np.sum([v / s**2 for v, s in h4_data]) / np.sum(w4))
    s4_comb = float(1.0 / np.sqrt(np.sum(w4)))
    B3_MAMI_2026 = B_L_from_p(p_from_B_L(B4_comb, M_3H, M_4HE) - dp_MAMI, M_D, M_3HE)
    sB3_MAMI_2026 = quad(s4_comb / dB4_dp, sdp_MAMI) * dB3_dp
    B3_MAMI_STAR26 = B_L_from_p(p_from_B_L(2.240, M_3H, M_4HE) - dp_MAMI, M_D, M_3HE)
    sB3_MAMI_STAR26 = quad(quad(0.02, 0.04) / dB4_dp, sdp_MAMI) * dB3_dp
    print(f"  [PASS] MAMI kinematics: B3(Schulz)={B3_MAMI:.4f} MeV (PRL: 0.523), slope dB3/dB4 = {dB3_dp/dB4_dp:.4f}")
    print(f"         With 2016-2026 4_LH ({B4_comb:.3f}+/-{s4_comb:.3f}): B3 = {B3_MAMI_2026:.3f} +/- {sB3_MAMI_2026:.3f} MeV")
    print(f"         With STAR 2026 4_LH (2.240+/-0.045): B3 = {B3_MAMI_STAR26:.3f} +/- {sB3_MAMI_STAR26:.3f} MeV")

    # 4D. 2026 B_Lambda global combinations + STAR 2026 exact posterior + ALICE 2026 femtometry
    c_star = np.concatenate([[0.0], np.cumsum(STAR_PBINS)])
    c_star /= c_star[-1]
    p_gt_406 = 1.0 - float(np.interp(0.406, STAR_EDGES, c_star))
    p_gt_523 = 1.0 - float(np.interp(0.523, STAR_EDGES, c_star))
    q_star = np.interp([0.025, 0.15865, 0.5, 0.84135, 0.975], c_star, STAR_EDGES)
    assert p_gt_406 < 0.0025 and p_gt_523 < 0.0008

    BL_sh_pub = [
        ("Juric 1973",      0.130, quad(0.050, 0.040), quad(0.050, 0.040)),
        ("ALICE 2023",      0.102, quad(0.063, 0.067), quad(0.063, 0.067)),
        ("Kasagi 2025",     0.230, quad(0.110, 0.050), quad(0.110, 0.050)),
        ("J-PARC E73 2026", 0.063, quad(0.029, 0.025), quad(0.023, 0.021)),
    ]
    BL_sh_dm = BL_sh_pub[:3]
    BL_sh_femto = BL_sh_pub + [("ALICE 2026 femto pre", 0.169, 0.051, 0.077)]
    BL_deep = [
        ("STAR 2020",       0.406, quad(0.120, 0.110), quad(0.120, 0.110)),
        ("MAMI 2026",       0.523, quad(0.013, 0.075), quad(0.013, 0.075)),
    ]
    r_sh = fit_split_normal(BL_sh_pub)
    r_dm_sh = fit_split_normal(BL_sh_dm)
    r_sh_f = fit_split_normal(BL_sh_femto)
    r_dp = fit_split_normal(BL_deep)
    r_all6 = fit_split_normal(BL_sh_pub + BL_deep)
    r_dm5 = fit_split_normal(BL_sh_dm + BL_deep)

    z_sh_dp = (r_dp["val"] - r_sh["val"]) / quad(r_dp["em"], r_sh["ep"])
    z_mami_sh = (0.523 - r_sh["val"]) / quad(quad(0.013, 0.075), r_sh["ep"])
    z_mami_dm = (0.523 - r_dm_sh["val"]) / quad(quad(0.013, 0.075), r_dm_sh["ep"])
    z_mami26_sh = (B3_MAMI_2026 - r_sh["val"]) / quad(sB3_MAMI_2026, r_sh["ep"])
    z_mami26_dm = (B3_MAMI_2026 - r_dm_sh["val"]) / quad(sB3_MAMI_2026, r_dm_sh["ep"])

    star_centers = 0.5 * (STAR_EDGES[:-1] + STAR_EDGES[1:])
    star_pdf_bins = STAR_PBINS / np.diff(STAR_EDGES)
    bl_fine = np.linspace(0.010, 0.780, 1541)
    star_pdf_fine = np.interp(bl_fine, star_centers, star_pdf_bins)
    nll2_star = -2.0 * (np.log(np.maximum(star_pdf_fine, 1e-300)) - np.log(np.max(star_pdf_fine)))

    def comb_star(dset):
        chi2_g = np.zeros_like(bl_fine)
        for _, v, ep, em in dset:
            sig = np.where(bl_fine >= v, ep, em)
            chi2_g += ((bl_fine - v) / sig)**2
        tot = chi2_g + nll2_star
        imin = int(np.argmin(tot)); cmin = float(tot[imin])
        m1 = tot <= cmin + 1.0
        return float(bl_fine[imin]), float(bl_fine[m1][-1] - bl_fine[imin]), float(bl_fine[imin] - bl_fine[m1][0]), cmin

    b_sh5, ep_sh5, em_sh5, c_sh5 = comb_star(BL_sh_pub)
    b_all7, ep_all7, em_all7, c_all7 = comb_star(BL_sh_pub + BL_deep)
    print(f"  STAR 2026 d-L posterior:          median={q_star[2]*1e3:.1f} keV, 68%=[{q_star[1]*1e3:.1f},{q_star[3]*1e3:.1f}], P(>406)={p_gt_406:.5f}, P(>523)={p_gt_523:.6f}")
    print(f"  Shallow pub (n=4):                {r_sh['val']*1e3:.1f} +/- {r_sh['ep']*1e3:.1f} keV (chi2/ndf={r_sh['chi2']:.2f}/3, p={r_sh['p']:.3f})")
    print(f"  Shallow + STAR d-L (n=5):         {b_sh5*1e3:.1f} +{ep_sh5*1e3:.1f}/-{em_sh5*1e3:.1f} keV (chi2_eff/ndf={c_sh5:.2f}/4)")
    print(f"  Shallow + ALICE26 femto (n=5):    {r_sh_f['val']*1e3:.1f} +/- {r_sh_f['ep']*1e3:.1f} keV (chi2/ndf={r_sh_f['chi2']:.2f}/4, p={r_sh_f['p']:.3f})")
    print(f"  Direct-mass shallow (n=3):        {r_dm_sh['val']*1e3:.1f} +/- {r_dm_sh['ep']*1e3:.1f} keV (chi2/ndf={r_dm_sh['chi2']:.2f}/2)")
    print(f"  Deep cluster (n=2):               {r_dp['val']*1e3:.1f} +/- {r_dp['ep']*1e3:.1f} keV (chi2/ndf={r_dp['chi2']:.2f}/1)")
    print(f"  Direct-mass all (n=5):            {r_dm5['val']*1e3:.1f} +/- {r_dm5['ep_b']*1e3:.1f} keV (S={r_dm5['birge']:.2f}, chi2/ndf={r_dm5['chi2']:.2f}/4, p={r_dm5['p']:.2e})")
    print(f"  All pub excl d-L (n=6):           {r_all6['val']*1e3:.1f} +/- {r_all6['ep_b']*1e3:.1f} keV (S={r_all6['birge']:.2f}, chi2/ndf={r_all6['chi2']:.2f}/5, p={r_all6['p']:.2e})")
    print(f"  All pub incl d-L (n=7):           {b_all7*1e3:.1f} +{ep_all7*1e3:.1f}/-{em_all7*1e3:.1f} keV (chi2_eff/ndf={c_all7:.2f}/6, p={stats.chi2.sf(c_all7,6):.2e})")
    print(f"  Direct B_L tensions: Shallow(4) vs Deep(2) = {z_sh_dp:.2f} sigma | MAMI vs Shallow(4) = {z_mami_sh:.2f} sigma | MAMI vs Direct-mass(3) = {z_mami_dm:.2f} sigma")
    print(f"                       MAMI(2026 4LH) vs Shallow(4) = {z_mami26_sh:.2f} sigma | vs Direct-mass(3) = {z_mami26_dm:.2f} sigma")

    # 4E. Joint weak-decay consistency tests (FW I & FW II exact 3-body Faddeev)
    print("\n  Joint weak-decay tests (tau_Mainz = 238.0 +/- 8.5 ps; tau_ALICE23 = 253.0 +/- 12.5 ps; R3_pub = 0.362 +/- 0.028; +STARpre = 0.343 +/- 0.024):")
    for lbl, bm, sbm in [
        ("Shallow pub (0.092+/-0.030)",    0.092, 0.030),
        ("ALICE 2023 (0.102+/-0.092)",     0.102, 0.092),
        ("Emulsion (0.130+/-0.064)",       0.130, 0.064),
        ("ALICE26 femto (0.169+/-0.064)",  0.169, 0.064),
        ("STAR 2020 (0.406+/-0.163)",      0.406, 0.163),
        ("MAMI PRL (0.523+/-0.076)",       0.523, 0.0761),
        ("MAMI+2026 4LH (0.583+/-0.044)",  B3_MAMI_2026, sB3_MAMI_2026),
    ]:
        t0 = theory_eval(bm)
        tp = theory_eval(min(bm + sbm, 0.68))
        tm = theory_eval(max(bm - sbm, 0.005))
        for fw in ("I", "II"):
            d0 = t0[fw]
            sR_bl = 0.5 * abs(tp[fw]["R3"] - tm[fw]["R3"])
            st_bl = 0.5 * abs(tp[fw]["tau"] - tm[fw]["tau"])
            sG_bl = 0.5 * abs(tp[fw]["G3He"] - tm[fw]["G3He"])
            zt_M = (d0["tau"] - tau_mainz)  / np.sqrt(d0["sig_tau"]**2 + st_bl**2 + stau_mainz**2)
            zt_A = (d0["tau"] - 253.0)      / np.sqrt(d0["sig_tau"]**2 + st_bl**2 + 12.53**2)
            zRp  = (d0["R3"]  - r3p["val"]) / np.sqrt(d0["sig_R3"]**2 + sR_bl**2 + sR3_pub**2)
            zRa  = (d0["R3"]  - r3a["val"]) / np.sqrt(d0["sig_R3"]**2 + sR_bl**2 + sR3_pre**2)
            zGp  = (d0["G3He"] - G3He_exp_pub) / np.sqrt(d0["sig_G3"]**2 + sG_bl**2 + sG3He_pub**2)
            print(f"    {lbl:30s} [FW {fw:2s}]: tau={d0['tau']:5.1f}({d0['sig_tau']:4.1f}) [z_M={zt_M:+.2f}, z_A={zt_A:+.2f}] | "
                  f"R3={d0['R3']:.3f}({quad(d0['sig_R3'], sR_bl):.3f}) [z_pub={zRp:+.2f}, z_pre={zRa:+.2f}] | "
                  f"G3He={d0['G3He']:.3f} [z_pub={zGp:+.2f}]")
            if bm >= 0.50:
                assert abs(zt_M) < 2.0, "Lifetime alone against Mainz DB remains < 2 sigma even at MAMI B_L"

    # 4F. Extreme LO-EFT uncertainty stress test at B_L = 0.523 MeV (delta_EFT = sqrt(m*B_L/3)/gamma_d = 28.0%)
    delta_eft_523 = np.sqrt(M_N * 0.523 / 3.0) / GAMMA_D
    t523 = theory_eval(0.523)
    tp_m = theory_eval(0.523 + 0.0761); tm_m = theory_eval(0.523 - 0.0761)
    print(f"\n  [STRESS TEST] Extreme LO-EFT Gamma_3He unc ({delta_eft_523*100:.1f}% at 0.523 MeV):")
    for fw in ("I", "II"):
        r523 = t523[fw]["R3"]
        sR_bl = 0.5 * abs(tp_m[fw]["R3"] - tm_m[fw]["R3"])
        sR_eft = quad(t523[fw]["sig_R3"], r523 * (1.0 - r523) * delta_eft_523)
        z_ep = (r523 - r3p["val"]) / np.sqrt(sR_eft**2 + sR_bl**2 + sR3_pub**2)
        z_ea = (r523 - r3a["val"]) / np.sqrt(sR_eft**2 + sR_bl**2 + sR3_pre**2)
        print(f"    FW {fw:2s}: R3={r523:.3f}+/-{sR_eft:.3f}(th)+/-{sR_bl:.3f}(B_L) => z_pub={z_ep:+.2f}, z_pre={z_ea:+.2f}")

    # 4G. Weak-decay-only inverse inference on B_Lambda
    bl_grid = np.linspace(0.005, 0.68, 271)
    print("\n  Weak-decay-only inferred B_Lambda (independent tau_Mainz + R3_exp):")
    for fw in ("I", "II"):
        tau_a = np.array([theory_eval(b)[fw]["tau"] for b in bl_grid])
        st_a  = np.array([theory_eval(b)[fw]["sig_tau"] for b in bl_grid])
        R3_a  = np.array([theory_eval(b)[fw]["R3"] for b in bl_grid])
        sR_a  = np.array([theory_eval(b)[fw]["sig_R3"] for b in bl_grid])
        for tag, r3e, sr3e in [("pub R3", r3p["val"], sR3_pub), ("+STARpre R3", r3a["val"], sR3_pre)]:
            chi2 = ((tau_a - tau_mainz)**2 / (st_a**2 + stau_mainz**2)) + ((R3_a - r3e)**2 / (sR_a**2 + sr3e**2))
            imin = int(np.argmin(chi2)); cmin = float(chi2[imin])
            m1 = chi2 <= cmin + 1.0; m2 = chi2 <= cmin + 4.0
            print(f"    FW {fw:2s} ({tag:11s}): B_L = {bl_grid[imin]*1e3:5.1f} keV | 1s=[{bl_grid[m1][0]*1e3:5.1f},{bl_grid[m1][-1]*1e3:5.1f}] | 2s=[{bl_grid[m2][0]*1e3:5.1f},{bl_grid[m2][-1]*1e3:5.1f}] keV")

    # 4H. LHC Run 3 / STAR BES-II R_3 discrimination forecast
    t102 = theory_eval(0.102)
    print("\n  LHC Run 3 / STAR BES-II R_3 discrimination forecast:")
    for fw in ("I", "II"):
        r102, s102 = t102[fw]["R3"], t102[fw]["sig_R3"]
        r523, s523 = t523[fw]["R3"], t523[fw]["sig_R3"]
        req_3s_035 = np.sqrt(max(((r523 - 0.35)/3.0)**2 - s523**2, 0.0))
        req_5s_035 = np.sqrt(max(((r523 - 0.35)/5.0)**2 - s523**2, 0.0))
        req_5s_032 = np.sqrt(max(((r523 - 0.32)/5.0)**2 - s523**2, 0.0))
        print(f"    FW {fw:2s}: R3(0.102)={r102:.3f}+/-{s102:.3f} vs R3(0.523)={r523:.3f}+/-{s523:.3f} (diff={r523-r102:.3f})")
        print(f"           vs R3=0.35: 3s needs sig_exp<={req_3s_035:.3f}, 5s needs sig_exp<={req_5s_035:.3f}; vs R3=0.32: 5s needs sig_exp<={req_5s_032:.3f}")


if __name__ == "__main__":
    verify_section_1()
    verify_section_2()
    theory_eval, fw_data = run_section_3()
    run_section_4(theory_eval)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (EXIT 0) in {time.time() - T0_START:.2f} s.")
    print("=" * 78)
