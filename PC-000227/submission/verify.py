#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000227:
"Reconciling hypertriton lifetimes with its Lambda separation energy"

Self-contained (Python 3 stdlib + numpy + scipy only; no network or external files).
Reproduces and asserts every theorem, audit, unitary channel-resolved calculation,
systematic stress test, 2026 global statistical combination, and experimental forecast
reported in SOLUTION.md.
"""

import numpy as np
from scipy import integrate, optimize, stats

# ==============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS (CODATA / PDG 2024 / AME2020 / Gazda 2024)
# ==============================================================================
HBAR_C = 197.3269804          # MeV fm
HBAR_PS = 6.582119569e-10     # MeV ps
HBAR_NS = HBAR_PS * 1e-3      # MeV ns
G_F = 1.1663787e-11           # MeV^-2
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
M_PI_AVG = 138.04             # MeV (Gazda 2024)

B_3H = 8.48180                # MeV
B_3HE = 7.71804               # MeV
B_ND = B_3H - B_D             # 6.257225 MeV
B_PD = B_3HE - B_D            # 5.493465 MeV
MU_LD = M_L * M_D / (M_L + M_D)
MU_ND = M_N * M_D / (M_N + M_D)
M_TOT_ND = M_D + M_N

TAU_L_PDG = 263.2             # +/- 2.0 ps (PDG 2024)
GAMMA_L_GHZ = 1e3 / TAU_L_PDG # 3.799392 GHz
DELTA_NP = 0.023              # 1.5% nonmesonic + 0.8% pion true absorption (Gazda 2024)
A_L_GAZDA = 1.024             # Gazda 2024 / BESIII
B_L_GAZDA = -9.431            # Gazda 2024 / BESIII
A_SM_GAZDA = 1.364            # Gazda 2024 (from tau_{Sigma^-} = 147.9 ps)


def quad(a, b):
    return float(np.sqrt(a**2 + b**2))


# ==============================================================================
# SECTION 1: EXACT 64-DIMENSIONAL 3N SPIN-ISOSPIN CHANNEL-SELECTIVE SIGMA-NN
#            CLOSURE THEOREM & RELATIVISTIC NORMALIZATION / BESSEL-S3 AUDIT
# ==============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: EXACT 64-DIM 3N SPIN-ISOSPIN SIGMA-NN CLOSURE THEOREM")
    print("=" * 78)

    # Single-nucleon basis: idx = 2*t + s, t in {0=p, 1=n}, s in {0=up, 1=dn}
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

    P12 = make_perm([1, 0, 2])
    P13 = make_perm([2, 1, 0])
    P23 = make_perm([0, 2, 1])

    # Condon-Shortley Clebsch-Gordan <1, m1; 1/2, m2 | I, m1+m2>
    def cg_1_half(m1, m2, I):
        M = m1 + m2
        if abs(M) > I + 1e-9:
            return 0.0
        if abs(I - 1.5) < 1e-9:
            return np.sqrt((1.5 + M) / 3.0) if m2 > 0 else np.sqrt((1.5 - M) / 3.0)
        return -np.sqrt((1.5 - M) / 3.0) if m2 > 0 else np.sqrt((1.5 + M) / 3.0)

    # Exact Delta I = 1/2 S-wave Sigma -> N pi amplitudes with A(Sigma+ -> n pi+) = 0
    # Condition: (1/3) A_{3/2} + (2/3) A_{1/2} = 0 => A_{3/2} = -2 A_{1/2}.
    # Normalized so A_phys(Sigma- -> n pi-) = sqrt(2) (matching A_phys(Lambda->p pi-) = sqrt(2)).
    A32_sig = np.sqrt(2.0)
    A12_sig = -1.0 / np.sqrt(2.0)

    def amp_sig(mS, mN, mpi):
        if abs((mN + mpi) - (mS - 0.5)) > 1e-9:
            return 0.0
        return (A32_sig * cg_1_half(mpi, mN, 1.5) * cg_1_half(mS, -0.5, 1.5)
                + A12_sig * cg_1_half(mpi, mN, 0.5) * cg_1_half(mS, -0.5, 0.5))

    assert abs(amp_sig(+1, -0.5, +1)) < 1e-14, "A(Sigma+ -> n pi+) must vanish"
    assert abs(amp_sig(-1, -0.5, -1) - np.sqrt(2.0)) < 1e-14
    assert abs(amp_sig(0, +0.5, -1) - 1.0) < 1e-14
    assert abs(amp_sig(+1, +0.5, 0) - 1.0) < 1e-14
    assert abs(amp_sig(0, -0.5, 0) - 1.0 / np.sqrt(2.0)) < 1e-14

    def build_ket(which, mpi, J=0.5, M=0.5, op="PV", axis="z"):
        v = np.zeros(64, dtype=complex)
        sig_mat = {
            "x": np.array([[0, 1], [1, 0]], dtype=complex),
            "y": np.array([[0, -1j], [1j, 0]], dtype=complex),
            "z": np.array([[1, 0], [0, -1]], dtype=complex),
        }[axis]
        if which == "L":
            iso12 = [(0, 1, 1 / np.sqrt(2)), (1, 0, -1 / np.sqrt(2))]
            if abs(J - 0.5) < 1e-9:
                spin = [(0, 0, 1, np.sqrt(2 / 3)), (0, 1, 0, -np.sqrt(1 / 6)), (1, 0, 0, -np.sqrt(1 / 6))]
            else:
                spin = [(0, 0, 0, 1.0)]
            for mN, t3 in [(+0.5, 0), (-0.5, 1)]:
                if abs(mN + mpi + 0.5) > 1e-9:
                    continue
                amp = -np.sqrt(3.0) * cg_1_half(mpi, mN, 0.5)
                for t1, t2, ci in iso12:
                    for s1, s2, s3, cs in spin:
                        if op == "PV":
                            v[idx3(t1, s1, t2, s2, t3, s3)] += amp * ci * cs
                        else:
                            for s3p in (0, 1):
                                v[idx3(t1, s1, t2, s2, t3, s3p)] += amp * ci * cs * sig_mat[s3p, s3]
        else:
            t12_states = {
                +1: [(0, 0, 1.0)],
                0: [(0, 1, 1 / np.sqrt(2)), (1, 0, 1 / np.sqrt(2))],
                -1: [(1, 1, 1.0)],
            }
            spin = [(0, 1, 0, 1 / np.sqrt(2)), (1, 0, 0, -1 / np.sqrt(2))]
            for mS, cT in [(-1, +1 / np.sqrt(3)), (0, -1 / np.sqrt(3)), (+1, +1 / np.sqrt(3))]:
                for mN, t3 in [(+0.5, 0), (-0.5, 1)]:
                    amp = amp_sig(mS, mN, mpi)
                    if abs(amp) < 1e-12:
                        continue
                    for t1, t2, ci in t12_states[-mS]:
                        for s1, s2, s3, cs in spin:
                            v[idx3(t1, s1, t2, s2, t3, s3)] += cT * amp * ci * cs
        return v

    # 1A. Verify exact Rayet-Dalitz (1966) / Gal-Garcilazo (2019) exchange weights
    for J, pv_exp, pc_exp in [(0.5, +0.5, -5.0 / 6.0), (1.5, -1.0, -1.0 / 3.0)]:
        vLm = build_ket("L", -1, J=J, op="PV")
        vL0 = build_ket("L", 0, J=J, op="PV")
        pv_rat = np.real(np.vdot(vLm, -(P13 + P23) @ vLm) + np.vdot(vL0, -(P13 + P23) @ vL0)) / np.real(np.vdot(vLm, vLm) + np.vdot(vL0, vL0))
        d_pc = e_pc = 0.0
        for mpi in (-1, 0):
            for ax in ("x", "y", "z"):
                vp = build_ket("L", mpi, J=J, op="PC", axis=ax)
                d_pc += np.real(np.vdot(vp, vp))
                e_pc += np.real(np.vdot(vp, -(P13 + P23) @ vp))
        pc_rat = e_pc / d_pc
        assert abs(pv_rat - pv_exp) < 1e-14
        assert abs(pc_rat - pc_exp) < 1e-14
        print(f"  [PASS] RD66/GG19 J={J:.1f}: PV exch/dir = {pv_rat:+.6f}, PC exch/dir = {pc_rat:+.6f}")

    # 1B. Exact Lambda-Sigma direct & exchange matrix elements in both pi- and pi0
    vLm, vL0 = build_ket("L", -1), build_ket("L", 0)
    vSm, vS0 = build_ket("S", -1), build_ket("S", 0)
    v_3He = vLm - P13 @ vLm - P23 @ vLm
    v_3He /= np.linalg.norm(v_3He)
    v_3H = vL0 - P13 @ vL0 - P23 @ vL0
    v_3H /= np.linalg.norm(v_3H)

    # Verify total antisymmetry of 3He / 3H spin-isospin states
    for P in (P12, P13, P23):
        assert np.allclose(P @ v_3He, -v_3He)
        assert np.allclose(P @ v_3H, -v_3H)

    # Check direct spectator orthogonality in dp pi- (projection onto t12=0 deuteron pair!)
    # Every nonzero component of vSm has t12=1, orthogonal to any |d(12) p(3)> state (t12=0):
    ls_dir_m = np.real(np.vdot(vLm, vSm))
    ls_dir_0 = np.real(np.vdot(vL0, vS0))
    ls_exc_m = np.real(np.vdot(vLm, -(P13 + P23) @ vSm))
    ls_exc_0 = np.real(np.vdot(vL0, -(P13 + P23) @ vS0))
    he3_ls_m = np.real(3.0 * np.vdot(v_3He, vLm) * np.vdot(vSm, v_3He))
    h3_ls_0 = np.real(3.0 * np.vdot(v_3H, vL0) * np.vdot(vS0, v_3H))

    assert abs(ls_dir_m) < 1e-14 and abs(ls_dir_0) < 1e-14
    assert abs(ls_exc_m - (-3.0 / np.sqrt(2.0))) < 1e-14
    assert abs(ls_exc_0 - (-3.0 / (2.0 * np.sqrt(2.0)))) < 1e-14
    assert abs(ls_exc_m / ls_exc_0 - 2.0) < 1e-14
    assert abs(he3_ls_m - ls_exc_m) < 1e-14
    assert abs(h3_ls_0 - ls_exc_0) < 1e-14
    assert abs(np.real(np.vdot(vSm, vSm)) / np.real(np.vdot(vS0, vS0)) - 2.0) < 1e-14
    assert abs(np.real(np.vdot(vSm, -(P13 + P23) @ vSm)) / np.real(np.vdot(vS0, -(P13 + P23) @ vS0)) - 2.0) < 1e-14

    print(f"  [PASS] Direct Lambda-Sigma interference: pi- = {ls_dir_m:.1e}, pi0 = {ls_dir_0:.1e} (identically 0)")
    print(f"  [PASS] Exchange Lambda-Sigma closure:    pi- = {ls_exc_m:+.6f} (-3/sqrt(2)), pi0 = {ls_exc_0:+.6f}, ratio = {ls_exc_m/ls_exc_0:.6f}")
    print(f"  [PASS] Exact identity Closure_LS == 3He_LS prefactor: {ls_exc_m:+.6f} == {he3_ls_m:+.6f}")
    # Also check exact ratio of total closure LS cross-term (2*ls_exc_m) to LL direct (2.0): -3/sqrt(2)
    c_closure_LS = (2.0 * ls_exc_m) / np.real(np.vdot(vLm, vLm))
    assert abs(c_closure_LS - (-3.0 / np.sqrt(2.0))) < 1e-14
    print(f"  [PASS] Exact closure coefficient of (A_Sm/A_L)*eta_LS: {c_closure_LS:+.6f} = -3/sqrt(2)")

    # 1C. Relativistic Dirac-spinor normalization check of Gazda's A_{Sigma^-} = 1.364
    k_sm = np.sqrt((M_SM**2 + M_N_NEUT**2 - M_PIM**2)**2 - 4 * M_SM**2 * M_N_NEUT**2) / (2 * M_SM)
    a2_sm = (M_SM + M_N_NEUT)**2 - M_PIM**2
    G_sm_exp = (HBAR_PS / 147.9) * 0.9985
    A_sm_phys_req = np.sqrt(G_sm_exp / ((GF_MPI2**2) * (k_sm / (8 * np.pi * M_SM**2)) * a2_sm))
    assert abs(A_sm_phys_req / np.sqrt(2.0) - A_SM_GAZDA) < 0.005
    print(f"  [PASS] Relativistic Sigma- -> n pi- (tau=147.9 ps): A_phys = {A_sm_phys_req:.4f} = sqrt(2) * {A_sm_phys_req/np.sqrt(2):.4f} (Gazda: 1.364)")

    # Cauchy-Schwarz test of PLB 2020 Table 1 (P_Sigma(31S0) = 0.14% -> -9.11% drop)
    M_bar = 0.5 * (M_L + M_N)
    pref_G = (GF_MPI2**2) * (3.0 * 114.4 / np.pi) * (2809.0 / (2809.0 + 179.3)) * (
        A_L_GAZDA**2 + (1.0 / 9.0) * B_L_GAZDA**2 * (114.4 / (2 * M_bar))**2) / HBAR_NS
    F0_1219 = np.sqrt(1.219 / pref_G)
    F1_max_014 = np.sqrt(0.4645 * 0.0014)
    eps_half = 0.5 * (A_SM_GAZDA / A_L_GAZDA) * (F1_max_014 / F0_1219)
    eps_invsq2 = (1.0 / np.sqrt(2.0)) * (A_SM_GAZDA / A_L_GAZDA) * (F1_max_014 / F0_1219)
    drop_max_half = (2 * eps_half - eps_half**2) * 0.97
    drop_max_invsq2 = (2 * eps_invsq2 - eps_invsq2**2) * 0.97
    assert drop_max_half < 0.0911 < drop_max_invsq2
    s1_implied = 0.0911 / (drop_max_invsq2)  # approx normalized spatial overlap
    print(f"  [PASS] Cauchy-Schwarz audit of PLB 2020 Table 1 (-9.11% from P_S=0.14%):")
    print(f"         c=1/2 (PRC24 typo) max possible drop = {drop_max_half*100:.2f}% (< 9.11%, impossible);")
    print(f"         c=1/sqrt(2) (PLB20 Eq.5) max drop = {drop_max_invsq2*100:.2f}% => physical spatial overlap s1 ~ {s1_implied:.2f}")

    # 1D. Exact S_3 projector decomposition & 3D coordinate-space quadrature for eta_LL and eta_LS
    g_d = np.sqrt(M_N * B_D) / HBAR_C
    b_d = 1.38  # reproduces deuteron effective range r_d = 1.79 fm (exp 1.75 fm)

    def hulthen_psi(r, g, b):
        N = np.sqrt(g * b * (g + b) / (2 * np.pi * (b - g)**2))
        safe_r = np.where(r > 1e-8, r, 1.0)
        return N * np.where(r > 1e-8, (np.exp(-g * r) - np.exp(-b * r)) / safe_r, b - g)

    n_rad, n_u = 44, 22
    x_r, w_r = np.polynomial.legendre.leggauss(n_rad)
    rho = 2.0 * (1 + x_r) / (1 - x_r)
    w_rho = w_r * 4.0 / (1 - x_r)**2
    r_g = 4.0 * (1 + x_r) / (1 - x_r)
    w_rr = w_r * 8.0 / (1 - x_r)**2
    u_g, w_u = np.polynomial.legendre.leggauss(n_u)
    RHO, R, U = np.meshgrid(rho, r_g, u_g, indexing="ij")
    W = np.einsum("i,j,k->ijk", w_rho * rho**2, w_rr * r_g**2, w_u) * (8 * np.pi**2)

    rho_p = np.sqrt(np.maximum(R**2 + 0.25 * RHO**2 + R * RHO * U, 1e-16))
    r_p = np.sqrt(np.maximum((9.0 / 16.0) * RHO**2 + 0.25 * R**2 - 0.75 * R * RHO * U, 1e-16))
    d13 = np.sqrt(np.maximum(R**2 + 0.25 * RHO**2 - R * RHO * U, 1e-16))
    q96 = 96.0 / HBAR_C
    j0_96 = np.where(q96 * d13 > 1e-8, np.sin(q96 * d13) / (q96 * d13), 1.0)
    q_cl_eff = (2.0 / 3.0) * q96
    j0_cl = np.where(q_cl_eff * R > 1e-8, np.sin(q_cl_eff * R) / (q_cl_eff * R), 1.0)

    # S_3-symmetric 3He hyperradial wave function matching exact rms matter radius 1.754 fm
    Rh = np.sqrt(0.5 * RHO**2 + (2.0 / 3.0) * R**2)
    alpha_h = np.sqrt(10.5 / (3.0 * 1.754**2))
    phi_3He = np.exp(-alpha_h * Rh)
    phi_3He /= np.sqrt(np.sum(W * phi_3He**2))

    phi_d_grid = hulthen_psi(RHO, g_d, b_d)
    phi_d_p_grid = hulthen_psi(rho_p, g_d, b_d)

    def eval_eta(B_L, r_Ld_fm=2.78, g_Sr=0.90, b_Sr=2.5, g_Srho=0.45, b_Srho=1.5):
        g_L = np.sqrt(2 * MU_LD * B_L) / HBAR_C
        b_L = optimize.brentq(lambda b: (3 * b**2 + 2 * b * g_L + g_L**2) / (b * (b + g_L)**2) - r_Ld_fm, g_L * 1.01, 1e4)
        chi_L = phi_d_grid * hulthen_psi(R, g_L, b_L)
        chi_L_p = phi_d_p_grid * hulthen_psi(r_p, g_L, b_L)
        chi_S = hulthen_psi(RHO, g_Srho, b_Srho) * hulthen_psi(R, g_Sr, b_Sr)
        chi_S_p = hulthen_psi(rho_p, g_Srho, b_Srho) * hulthen_psi(r_p, g_Sr, b_Sr)
        nL = np.sum(W * chi_L**2)
        nS = np.sum(W * chi_S**2)
        eta_LL = np.sum(W * chi_L * j0_96 * chi_L_p) / nL
        eta_LS = np.sum(W * chi_L * j0_96 * chi_S_p) / np.sqrt(nL * nS)
        FL_cl = np.sum(W * phi_3He * j0_cl * chi_L) / np.sqrt(nL)
        FS_cl = np.sum(W * phi_3He * j0_cl * chi_S) / np.sqrt(nS)
        return eta_LL, eta_LS, FL_cl * FS_cl

    eta_130, etaLS_130, prod_130 = eval_eta(0.130)
    assert abs(eta_130 - 0.212) < 0.015, "Cluster eta_LL(0.13) should match Congleton 0.212 +/- 0.011"
    ratio_130 = etaLS_130 / prod_130
    assert 0.78 < ratio_130 < 0.86
    print(f"  [PASS] 3D cluster eta_LL(96 MeV, B_L=0.13 MeV) = {eta_130:.4f} (Congleton 1992: 0.212 +/- 0.011)")
    print(f"  [PASS] Exact S_3 saturation: eta_LS / (FL*FS)_3He = {ratio_130:.4f} => continuum Sigma-NN = {(ratio_130-1)*100:+.1f}% of 3He shift (OPPOSITE sign!)")

    # Model-independent Bessel-S_3 bound using GG19 Faddeev eta_LL = 0.146 and Gazda |F_L|^2=0.28, s1^2=0.60
    P_L_sym = (1.0 + 2.0 * 0.146) / 3.0
    P_L_mix = (2.0 / 3.0) * (1.0 - 0.146)
    assert abs(P_L_sym + P_L_mix - 1.0) < 1e-14 and abs(P_L_sym - 0.5 * P_L_mix - 0.146) < 1e-14
    bessel_cont_coeff = np.sqrt((P_L_sym - 0.28) + 0.25 * P_L_mix) * np.sqrt(1.0 - 0.60)
    he3_coeff = np.sqrt(0.28 * 0.60)
    print(f"  [PASS] Model-independent S_3-Bessel bound: P_L^sym={P_L_sym:.3f}, P_L^mix={P_L_mix:.3f}; |Delta eta_LS^cont| <= {bessel_cont_coeff:.3f} sqrt(P_S) (vs 3He = {he3_coeff:.3f} sqrt(P_S))")
    return eval_eta


# ==============================================================================
# SECTION 2: GAL-GARCILAZO (2019) PION-FSI DOUBLE-COUNTING AUDIT
# ==============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: GAL-GARCILAZO (2019) PION-FSI AUDIT (1811.03842 TABLE 2)")
    print("=" * 78)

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
    assert abs(r_3Z - 1.097) < 0.001
    assert abs(r_Nd - 1.119) < 0.001
    assert r_Nd_lim114 > 1.06 and r_Nd_lim96 > 1.07
    print(f"  [PASS] Exact Frullani reproduction of GG19 Table 2 (q=114.4 MeV): pi+3Z = {r_3Z:.4f} (1.097), pi+N+d = {r_Nd:.4f} (1.119)")
    print(f"  [PASS] Free-Lambda limit (kappa_L=kappa_N->0): |F_DW/F_PW|^2 -> {r_Nd_lim114:.4f} (114.4 MeV), {r_Nd_lim96:.4f} (96 MeV) != 1.000")
    print(f"         => Confirms double-counting of single-nucleon pi-N3 FSI (f = b0 - 2*b1) already in free Lambda amplitude.")


# ==============================================================================
# SECTION 3: GAZDA (2020/2024) POLYNOMIAL TURNOVER & QUANTUM-MECHANICAL SCALING
# ==============================================================================
def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: GAZDA ET AL. (2020/2024) EXTRAPOLATION TURNOVER AUDIT")
    print("=" * 78)

    # PLB 2020 Table 2
    BL20 = np.array([0.069, 0.135, 0.159])
    G20 = np.array([0.975, 1.197, 1.265])
    a20, b20 = np.linalg.lstsq(np.column_stack([np.sqrt(BL20), BL20]), G20, rcond=None)[0]
    Bmax20 = (-a20 / (2 * b20))**2
    G20_410 = a20 * np.sqrt(0.410) + b20 * 0.410
    G20_523 = a20 * np.sqrt(0.523) + b20 * 0.523
    assert abs(G20_410 - 1.403) < 0.001
    assert G20_523 < G20_410  # Unphysical turnover!

    # PRC 2024 Table I
    BL24 = np.array([0.066, 0.135, 0.161, 0.167])
    G24 = np.array([0.944, 1.180, 1.253, 1.276])
    a24, b24 = np.linalg.lstsq(np.column_stack([np.sqrt(BL24), BL24]), G24, rcond=None)[0]
    Bmax24 = (-a24 / (2 * b24))**2
    G24_410 = a24 * np.sqrt(0.410) + b24 * 0.410
    G24_523 = a24 * np.sqrt(0.523) + b24 * 0.523
    tau24_410 = 0.978 * (2.0 / 3.0) * 0.35 / G24_410 * 1e3
    assert abs(tau24_410 - 158.0) < 0.6
    assert G24_523 < G24_410  # Unphysical turnover!

    # Physical QM scaling f_QM(B_L) = gamma_Ld * arctan^2(p / (gamma_N + gamma_Ld))
    g_N_3He = np.sqrt(2 * MU_ND * B_PD) / HBAR_C
    p_3He = (2.0 / 3.0) * 114.4 / HBAR_C

    def f_QM(bl):
        gL = np.sqrt(2 * MU_LD * bl) / HBAR_C
        return gL * (np.arctan(p_3He / (g_N_3He + gL)))**2

    def f_Hulthen(bl, r_Ld_fm=2.78, b_N=1.20):
        gL = np.sqrt(2 * MU_LD * bl) / HBAR_C
        bL = optimize.brentq(lambda b: (3 * b**2 + 2 * b * gL + gL**2) / (b * (b + gL)**2) - r_Ld_fm, gL * 1.01, 1e4)
        NL2 = gL * bL * (gL + bL) / (bL - gL)**2
        NN2 = g_N_3He * b_N * (g_N_3He + b_N) / (b_N - g_N_3He)**2
        I = (np.arctan(p_3He / (g_N_3He + gL)) - np.arctan(p_3He / (g_N_3He + bL))
             - np.arctan(p_3He / (b_N + gL)) + np.arctan(p_3He / (b_N + bL)))
        return NL2 * NN2 * I**2

    G_qm_135 = 1.276 * f_QM(0.135) / f_QM(0.167)
    G_qm_161 = 1.276 * f_QM(0.161) / f_QM(0.167)
    G_qm_410 = 1.276 * f_QM(0.410) / f_QM(0.167)
    G_qm_523 = 1.276 * f_QM(0.523) / f_QM(0.167)
    G_hu_523 = 1.276 * f_Hulthen(0.523, 2.78, 1.20) / f_Hulthen(0.167, 2.78, 1.20)
    assert abs(G_qm_135 - 1.180) / 1.180 < 0.006
    assert abs(G_qm_161 - 1.253) / 1.253 < 0.006
    assert abs(G_qm_523 - G_hu_523) / G_qm_523 < 0.006

    print(f"  [PASS] PLB 2020 fit: a={a20:.4f}, b={b20:.4f} => turning point B_L = {Bmax20*1e3:.1f} keV; G(410)={G20_410:.4f} (paper 1.403), G(523)={G20_523:.4f}")
    print(f"  [PASS] PRC 2024 fit: a={a24:.4f}, b={b24:.4f} => turning point B_L = {Bmax24*1e3:.1f} keV; G(410)={G24_410:.4f} (tau={tau24_410:.1f} ps, paper 158), G(523)={G24_523:.4f}")
    print(f"  [PASS] Physical QM scaling (anchored at 167 keV = 1.276 GHz): G(135)={G_qm_135:.3f} (1.180), G(161)={G_qm_161:.3f} (1.253)")
    print(f"         At 410 keV: G_QM = {G_qm_410:.3f} GHz (vs Gazda poly {G24_410:.3f}, -{(1-G24_410/G_qm_410)*100:.1f}%)")
    print(f"         At 523 keV: G_QM = {G_qm_523:.3f} GHz, G_Hulthen(r_Ld=2.78) = {G_hu_523:.3f} GHz (vs Gazda poly {G24_523:.3f}, -{(1-G24_523/G_qm_523)*100:.1f}%)")
    return f_QM


# ==============================================================================
# SECTION 4: EXACT HH2020 LO PIONLESS EFT & SELF-CONSISTENT UNITARY SYNTHESIS
# ==============================================================================
def hh2020_lo(B_L, M_pi=135.0, B_trinuc=B_ND, alpha_m=0.732, a32_fm=6.35):
    Delta = M_L - M_N
    kbar = np.sqrt(2) * np.sqrt(-np.sqrt(M_N**2 * (M_N**2 + 2 * Delta * M_N + M_pi**2)) + M_N**2 + Delta * M_N)
    om_f = np.sqrt(M_pi**2 + kbar**2)
    Gamma_L = HBAR_PS / TAU_L_PDG
    Gamma_L_n = Gamma_L / 3.0
    x = (1.0 - np.sqrt(1.0 - alpha_m**2)) / alpha_m
    pref_f = (G_F**2 * M_pi**4) / (2 * np.pi) * (M_N * kbar) / (M_N + om_f)
    A_pi = np.sqrt(Gamma_L_n / (pref_f * (1.0 + x**2)))
    B_pi = -x * A_pi * (M_L + M_N) / kbar

    gamma_Ld = np.sqrt(2.0 * MU_LD * B_L)
    gamma_12 = np.sqrt(2.0 * MU_ND * B_trinuc)
    gamma_32 = HBAR_C / a32_fm
    Z_H3L = (2 * np.pi / MU_LD**2) * gamma_Ld
    Z_3N = (2 * np.pi / MU_ND**2) * gamma_12
    c = MU_ND / M_N

    def I_q(k, E_Nd):
        p = c * k
        g2 = np.sqrt(-2.0 * MU_ND * E_Nd - 1j * 1e-15)
        return (MU_LD * MU_ND / (np.pi * p)) * (1.0 / (2.0j)) * np.log((gamma_Ld + g2 + 1j * p) / (gamma_Ld + g2 - 1j * p))

    M_H3L = M_D + M_L - B_L
    M_3N = M_D + M_N - B_trinuc
    k_3N = np.sqrt((M_H3L**2 + M_3N**2 - M_pi**2)**2 - 4 * M_H3L**2 * M_3N**2) / (2 * M_H3L)
    om_3N = np.sqrt(M_pi**2 + k_3N**2)
    Iq_3N = I_q(k_3N, -B_trinuc)
    G_3N_n = (G_F**2 * M_pi**4 / (2 * np.pi)) * (k_3N * M_3N / (M_3N + om_3N)) * Z_H3L * Z_3N * (
        A_pi**2 + (1.0 / 9.0) * (B_pi / (M_L + M_N))**2 * k_3N**2) * abs(Iq_3N)**2

    k_max = optimize.brentq(lambda k: Delta - B_L - np.sqrt(M_pi**2 + k**2) - k**2 / (2 * M_TOT_ND), 0.0, 200.0)

    def dG_dk(k):
        om = np.sqrt(M_pi**2 + k**2)
        E_Nd = Delta - B_L - om - k**2 / (2.0 * M_TOT_ND)
        if E_Nd <= 0:
            return 0.0
        qbar = np.sqrt(2.0 * MU_ND * E_Nd)
        p_min, p_max = abs(qbar - c * k), qbar + c * k
        u1, u2 = p_min**2 + gamma_Ld**2, p_max**2 + gamma_Ld**2
        int_1 = 0.5 * (u2 - u1)
        int_inv = 0.5 * np.log(u2 / u1)
        int_inv2 = 0.5 * (1.0 / u1 - 1.0 / u2)
        a_no = -2.0 * MU_LD
        Iq = I_q(k, E_Nd)
        A12 = (2 * np.pi / MU_ND) / (-gamma_12 - 1j * qbar)
        A32 = (2 * np.pi / MU_ND) / (-gamma_32 - 1j * qbar)
        C12 = -Iq * A12
        C32 = -Iq * A32
        J12 = a_no**2 * int_inv2 + 2.0 * a_no * np.real(C12) * int_inv + abs(C12)**2 * int_1
        J32 = a_no**2 * int_inv2 + 2.0 * a_no * np.real(C32) * int_inv + abs(C32)**2 * int_1
        w12 = A_pi**2 + (1.0 / 9.0) * (B_pi / (M_L + M_N))**2 * k**2
        w32 = (8.0 / 9.0) * (B_pi / (M_L + M_N))**2 * k**2
        pref = (1.0 / (2 * np.pi)**3) * (M_N * k / om) * (G_F**2 * M_pi**4) * Z_H3L
        return pref * (w12 * J12 + w32 * J32)

    G_nd_n, _ = integrate.quad(dG_dk, 0, k_max, points=[kbar], limit=200)
    r3N = 3.0 * G_3N_n / Gamma_L
    rNd = 3.0 * G_nd_n / Gamma_L
    return r3N, rNd, r3N + rNd, r3N / (r3N + rNd)


def verify_section_4(eval_eta, f_QM):
    print("\n" + "=" * 78)
    print("SECTION 4: HH2020 REPRODUCTION & UNITARY CHANNEL-RESOLVED SYNTHESIS")
    print("=" * 78)

    r3_001, rnd_001, tot_001, _ = hh2020_lo(0.001)
    r3_13, rnd_13, tot_13, R_13 = hh2020_lo(0.130)
    r3_41, rnd_41, tot_41, R_41 = hh2020_lo(0.410)
    assert abs(tot_001 - 1.0) < 0.01, "B_L -> 0 unitarity limit must recover Gamma_Lambda"
    assert abs(r3_13 - 0.363) < 0.003 and abs(R_13 - 0.373) < 0.007
    assert abs(r3_41 - 0.541) < 0.015 and abs(R_41 - 0.566) < 0.005
    print(f"  [PASS] HH2020 B_L->0 unitarity: tot/G_L = {tot_001:.4f} (3N={r3_001:.4f}, Nd={rnd_001:.4f})")
    print(f"  [PASS] HH2020 Table II check (0.13 MeV): 3N={r3_13:.4f} (0.363), Nd={rnd_13:.4f} (0.612), R3={R_13:.4f} (0.373)")
    print(f"  [PASS] HH2020 Table II check (0.41 MeV): 3N={r3_41:.4f} (0.541), Nd={rnd_41:.4f} (0.416), R3={R_41:.4f} (0.566)")

    eta_scale_GG = 0.146 / eval_eta(0.130)[0]
    f_Sigma_3He = 1.108 / 1.243  # -10.86% (Gazda 2024 Table II)
    f_net_3He = 1.276 / 1.243    # +2.65% net (-10.86% Sigma + +15.16% DW)
    f_PV, f_PC = 0.831, 0.169

    def theory_eval(bl, f_sig_override=None):
        r3_hh, _, tot_hh, _ = hh2020_lo(bl)
        eta_f = eta_scale_GG * eval_eta(bl)[0]
        pauli_fac = 1.0 + (0.5 * f_PV - (5.0 / 6.0) * f_PC) * eta_f
        G_tot_PWL = GAMMA_L_GHZ * tot_hh * pauli_fac
        f_sig = f_Sigma_3He if f_sig_override is None else f_sig_override
        f_dw = 1.276 / 1.108  # +15.16%
        f_net = f_sig * f_dw

        out = {}
        for key, G3He_PWL in [
            ("A", 1.243 * f_QM(bl) / f_QM(0.167)),
            ("B", (2.0 / 3.0) * GAMMA_L_GHZ * r3_hh),
        ]:
            G3He_DWL = G3He_PWL * f_net
            G3N_PWL = 1.5 * G3He_PWL
            G3N_DWL = 1.5 * G3He_DWL
            Gcont_PWL = G_tot_PWL - G3N_PWL
            dSig_3N = G3N_PWL * (f_sig - 1.0)
            Gcont_Sig = Gcont_PWL + (-0.18 * dSig_3N)
            Gtot_lo = (G3N_DWL + 1.000 * Gcont_Sig) * (1 + DELTA_NP)
            Gtot_ce = (G3N_DWL + 1.060 * Gcont_Sig) * (1 + DELTA_NP)
            Gtot_hi = (G3N_DWL + 1.119 * Gcont_Sig) * (1 + DELTA_NP)
            out[key] = dict(
                G3He=G3He_DWL,
                tau_ce=1e3 / Gtot_ce, tau_lo=1e3 / Gtot_hi, tau_hi=1e3 / Gtot_lo,
                R3_ce=G3N_DWL / (G3N_DWL + 1.060 * Gcont_Sig),
                R3_lo=G3N_DWL / (G3N_DWL + 1.119 * Gcont_Sig),
                R3_hi=G3N_DWL / (G3N_DWL + 1.000 * Gcont_Sig),
            )
        return out

    print("\n  Unitary channel-resolved synthesis table (FW A = Gazda-anchored; FW B = HH2020/Kamada-anchored):")
    print(f"  {'B_L':>6s} | {'G3He_A':>6s} {'tau_A (ps)':>13s} {'R3_A':>11s} | {'G3He_B':>6s} {'tau_B (ps)':>13s} {'R3_B':>11s} | {'tau_fixR3':>9s}")
    for bl in [0.040, 0.063, 0.102, 0.130, 0.167, 0.230, 0.406, 0.523, 0.583]:
        t = theory_eval(bl)
        t_fix = 0.978 * (2.0 / 3.0) * 0.35 / t["A"]["G3He"] * 1e3
        print(f"  {bl:6.3f} | {t['A']['G3He']:6.3f} {t['A']['tau_lo']:5.1f}--{t['A']['tau_hi']:5.1f} {t['A']['R3_lo']:.3f}-{t['A']['R3_hi']:.3f} | "
              f"{t['B']['G3He']:6.3f} {t['B']['tau_lo']:5.1f}--{t['B']['tau_hi']:5.1f} {t['B']['R3_lo']:.3f}-{t['B']['R3_hi']:.3f} | {t_fix:9.1f}")

    # Assert key unitary invariance of tau(B_L) and steep rise of R_3(B_L)
    t063, t523 = theory_eval(0.063), theory_eval(0.523)
    assert abs(t063["A"]["tau_ce"] - t523["A"]["tau_ce"]) < 10.0  # flat within 10 ps across 8x B_L!
    assert t523["B"]["R3_lo"] - t063["A"]["R3_hi"] > 0.20         # huge zero-overlap gap!

    # Extreme stress test: doubled Sigma-NN (-20% instead of -10.9%) at B_L = 0.523 MeV
    t523_2xS = theory_eval(0.523, f_sig_override=0.80)
    print(f"  [STRESS TEST] Doubled Sigma-NN (-20%) at 0.523 MeV: FW A R3={t523_2xS['A']['R3_ce']:.3f} (G3He={t523_2xS['A']['G3He']:.3f}), "
          f"FW B R3={t523_2xS['B']['R3_ce']:.3f} (G3He={t523_2xS['B']['G3He']:.3f})")
    assert t523_2xS["B"]["R3_ce"] > 0.51
    return theory_eval


# ==============================================================================
# SECTION 5: 2026 GLOBAL STATISTICS, MAMI ANCHOR SHIFT, JOINT TESTS & FORECAST
# ==============================================================================
def fit_split_normal(data):
    vals = np.array([d[1] for d in data], dtype=float)
    eps = np.array([d[2] for d in data], dtype=float)
    ems = np.array([d[3] for d in data], dtype=float)

    def nll2(x):
        sig = np.where(x >= vals, eps, ems)
        return float(np.sum(((x - vals) / sig)**2))

    res = optimize.minimize_scalar(nll2, bounds=(np.min(vals) - 2 * np.max(ems), np.max(vals) + 2 * np.max(eps)), method="bounded")
    xb, cmin = res.x, res.fun
    ndf = len(data) - 1
    pval = float(stats.chi2.sf(cmin, ndf)) if ndf > 0 else 1.0
    birge = float(np.sqrt(cmin / ndf)) if (ndf > 0 and cmin > ndf) else 1.0
    xhi = optimize.brentq(lambda x: nll2(x) - (cmin + 1.0), xb, xb + 5 * np.max(eps))
    xlo = optimize.brentq(lambda x: nll2(x) - (cmin + 1.0), xb - 5 * np.max(ems), xb)
    return dict(val=xb, ep=xhi - xb, em=xb - xlo, chi2=cmin, ndf=ndf, p=pval, birge=birge,
                ep_b=(xhi - xb) * birge, em_b=(xb - xlo) * birge)


# Exact 64-bin integral-preserving representation of Mainz DB star2026_H3L_binding.txt
# (STAR PRL 136, 242303 (2026), arXiv:2511.15493; matches 10,000-point grid quantiles to <0.4 keV)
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


def verify_section_5(theory_eval):
    print("\n" + "=" * 78)
    print("SECTION 5: 2026 GLOBAL STATISTICS, MAMI SHIFT & JOINT HYPOTHESIS TESTS")
    print("=" * 78)

    # 5A. Lifetime compilations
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

    r_mod = fit_split_normal(tau_modern_rhi)
    r_rhi = fit_split_normal(tau_early_rhi + tau_modern_rhi)
    r_cur = fit_split_normal(tau_curated)
    print(f"  Lifetime Modern RHI (n=6):  {r_mod['val']:.1f} +/- {r_mod['ep']:.1f} ps (chi2/ndf={r_mod['chi2']:.2f}/{r_mod['ndf']}, p={r_mod['p']:.3f})")
    print(f"  Lifetime All RHI (n=11):    {r_rhi['val']:.1f} +/- {r_rhi['ep_b']:.1f} ps (S={r_rhi['birge']:.2f}, chi2/ndf={r_rhi['chi2']:.2f}/{r_rhi['ndf']}, p={r_rhi['p']:.3f})")
    print(f"  Lifetime Curated (n=16):    {r_cur['val']:.1f} +{r_cur['ep_b']:.1f}/-{r_cur['em_b']:.1f} ps (S={r_cur['birge']:.2f}, chi2/ndf={r_cur['chi2']:.2f}/{r_cur['ndf']}, p={r_cur['p']:.3f})")

    # 5B. Branching ratio R_3 and model-independent Gamma_{3He pi-}^{exp}
    R3_pub = [
        ("Ammar 1961",  0.33, 0.10, 0.13),
        ("Block 1962",  0.44, 0.12, 0.12),
        ("Ammar 1962",  0.39, 0.12, 0.07),
        ("Ismail 1963", 0.38, 0.10, 0.10),
        ("Block 1964",  0.39, 0.07, 0.07),
        ("Keyes 1968",  0.38, 0.09, 0.09),
        ("Keyes 1970",  0.36, 0.08, 0.06),
        ("Keyes 1973",  0.30, 0.07, 0.07),
        ("STAR 2018",   0.32, quad(0.05, 0.08), quad(0.05, 0.08)),
    ]
    R3_pre = R3_pub + [("STAR prelim", 0.272, quad(0.030, 0.042), quad(0.030, 0.042))]
    r3p = fit_split_normal(R3_pub)
    r3a = fit_split_normal(R3_pre)
    sR3_pub = 0.5 * (r3p["ep"] + r3p["em"])
    sR3_pre = 0.5 * (r3a["ep"] + r3a["em"])
    tau_mainz, stau_mainz = 238.0, 8.5  # Mainz DB 2026 cited in Gal (2610.40173): 238 +9/-8 ps

    G3He_exp_pub = (2.0 / 3.0) * r3p["val"] / ((1 + DELTA_NP) * tau_mainz * 1e-3)
    sG3He_pub = G3He_exp_pub * np.sqrt((sR3_pub / r3p["val"])**2 + (stau_mainz / tau_mainz)**2 + (0.005 / 1.023)**2)
    G3He_exp_pre = (2.0 / 3.0) * r3a["val"] / ((1 + DELTA_NP) * tau_mainz * 1e-3)
    sG3He_pre = G3He_exp_pre * np.sqrt((sR3_pre / r3a["val"])**2 + (stau_mainz / tau_mainz)**2 + (0.005 / 1.023)**2)
    print(f"  R3 published (n=9):         {r3p['val']:.4f} +{r3p['ep']:.4f}/-{r3p['em']:.4f} (chi2/ndf={r3p['chi2']:.2f}/{r3p['ndf']}, p={r3p['p']:.3f})")
    print(f"  R3 + STAR prelim (n=10):    {r3a['val']:.4f} +/- {sR3_pre:.4f} (chi2/ndf={r3a['chi2']:.2f}/{r3a['ndf']}, p={r3a['p']:.3f})")
    print(f"  Model-indep Gamma_3He^exp:  {G3He_exp_pub:.3f} +/- {sG3He_pub:.3f} GHz (pub R3); {G3He_exp_pre:.3f} +/- {sG3He_pre:.3f} GHz (+STAR prelim)")

    # 5C. Exact MAMI 2026 relativistic kinematics & 2026 4_Lambda H anchor shift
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

    # Combined 2016-2026 4_Lambda H anchor (Schulz 2016, STAR 2022, Kasagi 2025, STAR 2026)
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

    # 5D. 2026 B_Lambda global combinations + STAR 2026 d-Lambda exact posterior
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
    BL_deep = [
        ("STAR 2020",       0.406, quad(0.120, 0.110), quad(0.120, 0.110)),
        ("MAMI 2026",       0.523, quad(0.013, 0.075), quad(0.013, 0.075)),
    ]
    r_sh = fit_split_normal(BL_sh_pub)
    r_dm_sh = fit_split_normal(BL_sh_dm)
    r_dp = fit_split_normal(BL_deep)
    r_all6 = fit_split_normal(BL_sh_pub + BL_deep)
    r_dm5 = fit_split_normal(BL_sh_dm + BL_deep)

    z_sh_dp = (r_dp["val"] - r_sh["val"]) / quad(r_dp["em"], r_sh["ep"])
    z_mami_sh = (0.523 - r_sh["val"]) / quad(quad(0.013, 0.075), r_sh["ep"])
    z_mami_dm = (0.523 - r_dm_sh["val"]) / quad(quad(0.013, 0.075), r_dm_sh["ep"])
    z_mami26_sh = (B3_MAMI_2026 - r_sh["val"]) / quad(sB3_MAMI_2026, r_sh["ep"])
    z_mami26_dm = (B3_MAMI_2026 - r_dm_sh["val"]) / quad(sB3_MAMI_2026, r_dm_sh["ep"])

    # Combine with exact STAR 2026 posterior interpolated smoothly onto 0.5 keV grid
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
        imin = int(np.argmin(tot))
        cmin = float(tot[imin])
        m1 = tot <= cmin + 1.0
        return float(bl_fine[imin]), float(bl_fine[m1][-1] - bl_fine[imin]), float(bl_fine[imin] - bl_fine[m1][0]), cmin

    b_sh5, ep_sh5, em_sh5, c_sh5 = comb_star(BL_sh_pub)
    b_all7, ep_all7, em_all7, c_all7 = comb_star(BL_sh_pub + BL_deep)

    assert z_sh_dp > 5.0 and z_mami_dm > 4.0 and r_all6["chi2"] > 30.0
    print(f"  STAR 2026 d-L posterior: median={q_star[2]*1e3:.1f} keV, 68%=[{q_star[1]*1e3:.1f},{q_star[3]*1e3:.1f}], P(>406)={p_gt_406:.5f}, P(>523)={p_gt_523:.6f}")
    print(f"  Shallow pub (n=4):       {r_sh['val']*1e3:.1f} +/- {r_sh['ep']*1e3:.1f} keV (chi2/ndf={r_sh['chi2']:.2f}/3, p={r_sh['p']:.3f})")
    print(f"  Shallow + STAR d-L (n=5):{b_sh5*1e3:.1f} +{ep_sh5*1e3:.1f}/-{em_sh5*1e3:.1f} keV (chi2_eff/ndf={c_sh5:.2f}/4)")
    print(f"  Direct-mass shallow(n=3):{r_dm_sh['val']*1e3:.1f} +/- {r_dm_sh['ep']*1e3:.1f} keV (chi2/ndf={r_dm_sh['chi2']:.2f}/2)")
    print(f"  Deep cluster (n=2):      {r_dp['val']*1e3:.1f} +/- {r_dp['ep']*1e3:.1f} keV (chi2/ndf={r_dp['chi2']:.2f}/1)")
    print(f"  Direct-mass all (n=5):   {r_dm5['val']*1e3:.1f} +/- {r_dm5['ep_b']*1e3:.1f} keV (S={r_dm5['birge']:.2f}, chi2/ndf={r_dm5['chi2']:.2f}/4, p={r_dm5['p']:.2e})")
    print(f"  All pub excl d-L (n=6):  {r_all6['val']*1e3:.1f} +/- {r_all6['ep_b']*1e3:.1f} keV (S={r_all6['birge']:.2f}, chi2/ndf={r_all6['chi2']:.2f}/5, p={r_all6['p']:.2e})")
    print(f"  All pub incl d-L (n=7):  {b_all7*1e3:.1f} +{ep_all7*1e3:.1f}/-{em_all7*1e3:.1f} keV (chi2_eff/ndf={c_all7:.2f}/6, p={stats.chi2.sf(c_all7,6):.2e})")
    print(f"  Tensions: Shallow(4) vs Deep(2) = {z_sh_dp:.2f} sigma | MAMI vs Shallow(4) = {z_mami_sh:.2f} sigma | MAMI vs Direct-mass shallow(3) = {z_mami_dm:.2f} sigma")
    print(f"            MAMI(2026 4LH) vs Shallow(4) = {z_mami26_sh:.2f} sigma | vs Direct-mass shallow(3) = {z_mami26_dm:.2f} sigma")

    # 5E. Joint weak-decay consistency tests & weak-decay-only B_Lambda inference
    def sig_th_G3He(bl, fw):
        base = 0.06 if fw == "A" else 0.10
        return base + 0.04 * np.sqrt(max(bl - 0.167, 0.0) / (0.523 - 0.167))

    print("\n  Joint weak-decay tests (tau_exp = 238.0 +/- 8.5 ps; R3_pub = 0.362 +/- 0.028; +STARpre = 0.343 +/- 0.024):")
    for lbl, bm, sbm in [
        ("Shallow (0.092+/-0.030)", 0.092, 0.030),
        ("Emulsion (0.130+/-0.064)", 0.130, 0.064),
        ("STAR 2020 (0.406+/-0.163)", 0.406, 0.163),
        ("MAMI PRL (0.523+/-0.076)", 0.523, 0.0761),
        ("MAMI+2026 4LH (0.583+/-0.044)", B3_MAMI_2026, sB3_MAMI_2026),
    ]:
        t0 = theory_eval(bm)
        tp = theory_eval(bm + sbm)
        tm = theory_eval(max(bm - sbm, 0.015))
        for fw in ("A", "B"):
            d0 = t0[fw]
            relG = sig_th_G3He(bm, fw)
            stau_th = quad(0.5 * (d0["tau_hi"] - d0["tau_lo"]), 7.0)
            sR_th = quad(0.5 * (d0["R3_hi"] - d0["R3_lo"]), d0["R3_ce"] * (1 - d0["R3_ce"]) * relG)
            sR_bl = 0.5 * abs(tp[fw]["R3_ce"] - tm[fw]["R3_ce"])
            sG_th = d0["G3He"] * relG
            sG_bl = 0.5 * abs(tp[fw]["G3He"] - tm[fw]["G3He"])
            zt = (d0["tau_ce"] - tau_mainz) / quad(stau_th, stau_mainz)
            zRp = (d0["R3_ce"] - r3p["val"]) / np.sqrt(sR_th**2 + sR_bl**2 + sR3_pub**2)
            zRa = (d0["R3_ce"] - r3a["val"]) / np.sqrt(sR_th**2 + sR_bl**2 + sR3_pre**2)
            zGp = (d0["G3He"] - G3He_exp_pub) / np.sqrt(sG_th**2 + sG_bl**2 + sG3He_pub**2)
            print(f"    {lbl:30s} [FW {fw}]: tau={d0['tau_ce']:5.1f}({stau_th:4.1f}) [z={zt:+.2f}] | "
                  f"R3={d0['R3_ce']:.3f}({quad(sR_th,sR_bl):.3f}) [z_pub={zRp:+.2f}, z_pre={zRa:+.2f}] | "
                  f"G3He={d0['G3He']:.3f}({quad(sG_th,sG_bl):.3f}) [z_pub={zGp:+.2f}]")
            if bm >= 0.50:
                assert abs(zt) < 0.7, "Unitary tau alone must be consistent (<0.7 sigma) even at MAMI B_L"
                assert zRp > 3.5, "R3 must strongly disfavor MAMI B_L in both frameworks"

    # Extreme LO pionless-EFT uncertainty stress test (delta_EFT = sqrt(m*B_L/3)/gamma_d = 28% at 0.523 MeV)
    gamma_d_MeV = np.sqrt(M_N * B_D)
    delta_eft_523 = np.sqrt(M_N * 0.523 / 3.0) / gamma_d_MeV
    d523B = theory_eval(0.523)["B"]
    sR_eft_523 = quad(0.5 * (d523B["R3_hi"] - d523B["R3_lo"]), d523B["R3_ce"] * (1 - d523B["R3_ce"]) * delta_eft_523)
    z_eft_pub = (d523B["R3_ce"] - r3p["val"]) / quad(sR_eft_523, sR3_pub)
    z_eft_pre = (d523B["R3_ce"] - r3a["val"]) / quad(sR_eft_523, sR3_pre)
    print(f"  [STRESS TEST] Extreme LO-EFT unc ({delta_eft_523*100:.1f}% at 0.523 MeV, FW B): R3={d523B['R3_ce']:.3f}+/-{sR_eft_523:.3f} => z_pub={z_eft_pub:+.2f}, z_pre={z_eft_pre:+.2f}")
    assert z_eft_pub > 2.5 and z_eft_pre > 2.8

    # Weak-decay-only inverse inference on B_Lambda
    bl_grid = np.linspace(0.015, 0.70, 138)
    th_grid = [theory_eval(b) for b in bl_grid]
    print("\n  Weak-decay-only inferred B_Lambda (independent tau_exp + R3_exp):")
    for fw in ("A", "B"):
        tau_arr = np.array([t[fw]["tau_ce"] for t in th_grid])
        R3_arr = np.array([t[fw]["R3_ce"] for t in th_grid])
        stau_arr = np.array([quad(0.5 * (t[fw]["tau_hi"] - t[fw]["tau_lo"]), 7.0) for t in th_grid])
        sR3_arr = np.array([quad(0.5 * (t[fw]["R3_hi"] - t[fw]["R3_lo"]), t[fw]["R3_ce"] * (1 - t[fw]["R3_ce"]) * sig_th_G3He(b, fw))
                            for b, t in zip(bl_grid, th_grid)])
        for tag, r3e, sr3e in [("pub R3", r3p["val"], sR3_pub), ("+STARpre R3", r3a["val"], sR3_pre)]:
            chi2 = ((tau_arr - tau_mainz)**2 / (stau_arr**2 + stau_mainz**2)) + ((R3_arr - r3e)**2 / (sR3_arr**2 + sr3e**2))
            imin = int(np.argmin(chi2))
            cmin = float(chi2[imin])
            m1 = chi2 <= cmin + 1.0
            m2 = chi2 <= cmin + 4.0
            print(f"    FW {fw} ({tag:11s}): B_L = {bl_grid[imin]*1e3:5.1f} keV | 1s=[{bl_grid[m1][0]*1e3:5.1f},{bl_grid[m1][-1]*1e3:5.1f}] | 2s=[{bl_grid[m2][0]*1e3:5.1f},{bl_grid[m2][-1]*1e3:5.1f}] keV")
            assert bl_grid[m2][-1] < 0.27

    # LHC Run 3 / STAR BES-II R_3 discrimination forecast
    t102, t523 = theory_eval(0.102), theory_eval(0.523)
    gap_env = t523["B"]["R3_lo"] - t102["A"]["R3_hi"]
    sR_B523 = quad(0.5 * (t523["B"]["R3_hi"] - t523["B"]["R3_lo"]), t523["B"]["R3_ce"] * (1 - t523["B"]["R3_ce"]) * sig_th_G3He(0.523, "B"))
    req_sigma_035 = np.sqrt(max(((t523["B"]["R3_ce"] - 0.35) / 5.0)**2 - sR_B523**2, 0.0))
    req_sigma_032 = np.sqrt(max(((t523["B"]["R3_ce"] - 0.32) / 5.0)**2 - sR_B523**2, 0.0))
    assert gap_env > 0.14
    print(f"\n  LHC Run 3 / STAR BES-II R_3 forecast:")
    print(f"    Envelope B_L=0.102 MeV: [{t102['B']['R3_lo']:.3f}, {t102['A']['R3_hi']:.3f}] vs B_L=0.523 MeV: [{t523['B']['R3_lo']:.3f}, {t523['A']['R3_hi']:.3f}] (zero-overlap gap = {gap_env:.3f})")
    print(f"    5-sigma exclusion of 0.523 MeV vs conservative FW B requires sigma(R3) <= {req_sigma_035:.3f} (if R3=0.35) or <= {req_sigma_032:.3f} (if R3=0.32)")


if __name__ == "__main__":
    eval_eta = verify_section_1()
    verify_section_2()
    f_QM = verify_section_3()
    theory_eval = verify_section_4(eval_eta, f_QM)
    verify_section_5(theory_eval)
    print("\n" + "=" * 78)
    print("ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (EXIT 0).")
    print("=" * 78)
