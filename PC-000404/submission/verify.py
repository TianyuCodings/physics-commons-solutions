#!/usr/bin/env python3
"""
Verification script for PC-000404:
"Open-Quantum, Orientational-Disorder, and Information-Theoretic Feasibility Limits
of Retinal Cryptochrome Radical-Pair Magnetoreception at Earth-Strength Fields"

Reproduces every analytical identity, Hamiltonian-independent open-quantum bound,
numerical spin-dynamics simulation, sensitivity check (dipolar tilt, exchange J/D,
nuclear-spin dilution, lifetime sweep, biaxial roll anchoring, Jones-Hore kinetics),
and nocturnal starlight feasibility table in SOLUTION.md using only the Python
standard library, NumPy, and SciPy. Exits with code 0 iff all assertions pass.
"""

from itertools import product
import time
import numpy as np
from scipy import linalg, special
from scipy.optimize import brentq

T_START = time.time()

# =============================================================================
# 0. CODATA 2018 PHYSICAL CONSTANTS & PUBLISHED BIOPHYSICAL PARAMETERS
# =============================================================================
GAMMA_E = 1.76085963e11          # rad s^-1 T^-1 (g_e mu_B / hbar)
MU0_OVER_4PI = 1.0e-7            # T m A^-1
MU_B = 9.2740100783e-24          # J T^-1
G_E = 2.00231930436256
K_B = 1.380649e-23               # J K^-1
T_BIRD = 310.0                   # K (physiological avian body temperature)
KT_BIRD = K_B * T_BIRD           # 4.2800119e-21 J
M_S_MAG = 4.8e5                  # A m^-1 (saturation magnetization of Fe3O4)
B0_EARTH = 50.0e-6               # T (50 uT geomagnetic field)

# Dipolar coupling prefactor: D_field = -(3/2)(mu0/4pi)(g_e mu_B / r^3) in mT * nm^3
D_PREF_MT_NM3 = -1.5 * MU0_OVER_4PI * G_E * MU_B * 1e3 * 1e27
R_TRPC_NM = 1.76                 # ErCry4 FAD-TrpC distance (Xu et al. 2021; Zoltowski et al. 2019)
R_TRPD_NM = 2.13                 # ErCry4 FAD-TrpD distance (Xu et al. 2021; Zoltowski et al. 2019)
D_TRPC_MT = D_PREF_MT_NM3 / (R_TRPC_NM ** 3)  # -0.5109 mT
D_TRPD_MT = D_PREF_MT_NM3 / (R_TRPD_NM ** 3)  # -0.2882 mT
D_STD_MT = -0.4000                            # Standard ~1.91 nm benchmark (Babcock & Kattnig 2020)

# Published hyperfine tensors (principal values in mT; Hiscock et al. 2016 PNAS)
A_N5 = np.diag([-0.087, -0.100, 1.757])
A_N10 = np.diag([-0.014, -0.024, 0.605])
A_TRPN1 = np.diag([0.0, 0.0, 1.0812])         # Axial N1 indole model (Hiscock et al. 2016)
A_H6_ISO = np.diag([-0.40, -0.40, -0.40])     # FAD H6 scale for nuclear-spin dilution test

# Published avian retinal nocturnal photon budget & behavioral inclination benchmarks:
# Hiscock et al. (2019) QRB: 3e-4 lux -> 0.3 photons um^-2 s^-1 * ~3 um^2/cone * 3e6 double cones
# = ~3e6 photons/s per eye (~6e6 photons/s binocularly).
# Lefeldt et al. (2015) JEB: migratory blackcaps orient at I = 85 deg, fail at I = 88 deg.
R_PHOTON_EYE = 3.0e6             # photons s^-1 impinging on double cones of one eye (moonless starlight)
I_EUR_DEG = 67.0                 # Central European migration geomagnetic inclination
I_HIGH_DEG = 85.0                # Steepest inclination at which blackcaps still orient (Lefeldt et al. 2015)
COS2_67 = float(np.cos(np.radians(I_EUR_DEG)) ** 2)
COS2_85 = float(np.cos(np.radians(I_HIGH_DEG)) ** 2)

# Non-asymptotic circular CRB requirement (Theorem 2c):
# I_bar >= (1 - e^2/2)^2 / e^2, with e = 2 sin(sigma/2)
E_5DEG = 2.0 * np.sin(np.radians(2.5))
E_1DEG = 2.0 * np.sin(np.radians(0.5))
I_REQ_5DEG = ((1.0 - 0.5 * E_5DEG**2) ** 2) / (E_5DEG**2)
I_REQ_1DEG = ((1.0 - 0.5 * E_1DEG**2) ** 2) / (E_1DEG**2)

# Spherical harmonics helper compatible across SciPy versions
_HAS_SPH_HARM_Y = hasattr(special, "sph_harm_y")


def Ylm(l, m, theta, phi):
    if _HAS_SPH_HARM_Y:
        return special.sph_harm_y(l, m, theta, phi)
    return special.sph_harm(m, l, phi, theta)


# =============================================================================
# SPIN-OPERATOR & BLOCK-DIAGONAL MASTER-EQUATION ENGINE
# =============================================================================
def spin_ops(I_val):
    dim = int(round(2 * I_val + 1))
    m = np.arange(I_val, -I_val - 1, -1.0)
    Sz = np.diag(m).astype(complex)
    Sp = np.zeros((dim, dim), dtype=complex)
    for idx in range(dim - 1):
        Sp[idx, idx + 1] = np.sqrt(I_val * (I_val + 1) - m[idx + 1] * (m[idx + 1] + 1))
    Sx = 0.5 * (Sp + Sp.conj().T)
    Sy = -0.5j * (Sp - Sp.conj().T)
    return Sx, Sy, Sz


def kron_list(ops):
    res = ops[0]
    for op in ops[1:]:
        res = np.kron(res, op)
    return res


def build_rp(nuc_specs, D_mT=0.0, dip_axis=(0.0, 0.0, 1.0), J_mT=0.0):
    """Build full M=2 radical pair (for dense Liouvillian and block-diag cross-checks)."""
    dims = [2, 2] + [int(round(2 * sp[1] + 1)) for sp in nuc_specs]
    d = int(np.prod(dims))
    Z = d // 4
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    Stot = [s1[a] + s2[a] for a in range(3)]
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    P_S = 0.25 * np.eye(d, dtype=complex) - S12
    P_T = 0.75 * np.eye(d, dtype=complex) + S12

    u_factors = [linalg.expm(-1j * np.pi * spin_ops(0.5)[1]),
                 linalg.expm(-1j * np.pi * spin_ops(0.5)[1])]
    for sp in nuc_specs:
        u_factors.append(linalg.expm(-1j * np.pi * spin_ops(sp[1])[1]))
    U_TR = kron_list(u_factors)

    H_int = np.zeros((d, d), dtype=complex)
    conv = GAMMA_E * 1e-3
    for k_idx, (r_idx, I_val, A_mT) in enumerate(nuc_specs):
        Iops = [emb(o, 2 + k_idx) for o in spin_ops(I_val)]
        Se = s1 if r_idx == 0 else s2
        A = np.array(A_mT, dtype=float)
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 0.0:
                    H_int += conv * A[a, b] * (Se[a] @ Iops[b])

    if abs(J_mT) > 0.0:
        H_int += -2.0 * conv * J_mT * S12

    if abs(D_mT) > 0.0:
        u = np.array(dip_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s2u = sum(u[a] * s2[a] for a in range(3))
        H_int += (2.0 / 3.0) * conv * D_mT * (3.0 * (s1u @ s2u) - S12)

    return {
        "d": d, "Z": Z, "H_int": H_int, "Stot": Stot,
        "s1": s1, "s2": s2, "P_S": P_S, "P_T": P_T, "U_TR": U_TR,
    }


def build_rp_blocks(nuc_specs, D_mT=0.0, dip_axis=(0.0, 0.0, 1.0), J_mT=0.0):
    """
    Exact m_I-conserving block decomposition for M=2 radical pairs:
    Any nucleus with purely z-axial coupling (A_ij = 0 except A_zz) commutes with
    H(B) and P_S, factoring the d x d Hamiltonian into prod(2I+1) exact sub-blocks.
    """
    gen_nucs, z_nucs = [], []
    for sp in nuc_specs:
        A = np.array(sp[2], dtype=float)
        A_nozz = A.copy()
        A_nozz[2, 2] = 0.0
        (z_nucs if np.all(np.abs(A_nozz) == 0.0) else gen_nucs).append(sp)

    dims = [2, 2] + [int(round(2 * sp[1] + 1)) for sp in gen_nucs]
    d_sub = int(np.prod(dims))
    Z_sub = d_sub // 4
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    Stot = np.array([s1[a] + s2[a] for a in range(3)])
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    P_S = 0.25 * np.eye(d_sub, dtype=complex) - S12
    conv = GAMMA_E * 1e-3

    H_base = np.zeros((d_sub, d_sub), dtype=complex)
    for k_idx, (r_idx, I_val, A_mT) in enumerate(gen_nucs):
        Iops = [emb(o, 2 + k_idx) for o in spin_ops(I_val)]
        Se = s1 if r_idx == 0 else s2
        A = np.array(A_mT, dtype=float)
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 0.0:
                    H_base += conv * A[a, b] * (Se[a] @ Iops[b])

    if abs(J_mT) > 0.0:
        H_base += -2.0 * conv * J_mT * S12

    if abs(D_mT) > 0.0:
        u = np.array(dip_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s2u = sum(u[a] * s2[a] for a in range(3))
        H_base += (2.0 / 3.0) * conv * D_mT * (3.0 * (s1u @ s2u) - S12)

    m_lists = [np.arange(sp[1], -sp[1] - 1, -1.0) for sp in z_nucs]
    blocks = []
    for m_cfg in (product(*m_lists) if z_nucs else [()]):
        H_blk = H_base.copy()
        for (r_idx, _, A_mT), m_val in zip(z_nucs, m_cfg):
            Se = s1 if r_idx == 0 else s2
            H_blk += conv * float(A_mT[2, 2]) * m_val * Se[2]
        blocks.append(H_blk)

    # Low-rank orthonormal basis V_S of the singlet subspace (rank Z_sub = d_sub/4)
    evals_ps, evecs_ps = np.linalg.eigh(P_S)
    V_S = evecs_ps[:, evals_ps > 0.5]
    return {
        "d_sub": d_sub, "Z_tot": Z_sub * len(blocks),
        "blocks": np.array(blocks), "Stot": Stot, "P_S": P_S, "V_S": V_S,
    }


def phi_S_symK(sys, B_vec, k, g_dep=0.0):
    """Direct full-space singlet yield for K = k I plus global depolarization g_dep."""
    H = sys["H_int"] + GAMMA_E * sum(B_vec[a] * sys["Stot"][a] for a in range(3))
    evals, evecs = linalg.eigh(H)
    P_eig = evecs.conj().T @ sys["P_S"] @ evecs
    ke = k + g_dep
    diff = evals[:, None] - evals[None, :]
    W = (ke * ke) / (ke * ke + diff * diff)
    phi_eff = float(np.real(np.sum((np.abs(P_eig) ** 2) * W))) / sys["Z"]
    return 0.25 * (g_dep / ke) + (k / ke) * phi_eff


def phi_S_symK_batch(sys_b, B_vecs, k_list=(1.0e6,), g_deps=(0.0,), chunk=256):
    """
    Batched exact block-diagonal singlet yield for arbitrary (k, g_dep) grids.
    Reuses each eigendecomposition across all (k, g_dep) pairs.
    """
    B_vecs = np.atleast_2d(np.asarray(B_vecs, dtype=float))
    N = B_vecs.shape[0]
    pairs = [(k, g) for k in k_list for g in g_deps]
    out = {pair: np.empty(N, dtype=float) for pair in pairs}
    V_S_H = sys_b["V_S"].conj().T
    Stot = sys_b["Stot"]
    blocks = sys_b["blocks"]
    Z_tot = sys_b["Z_tot"]

    for start in range(0, N, chunk):
        end = min(N, start + chunk)
        Bv = B_vecs[start:end]
        Hz = GAMMA_E * (Bv[:, 0, None, None] * Stot[0]
                        + Bv[:, 1, None, None] * Stot[1]
                        + Bv[:, 2, None, None] * Stot[2])
        H_all = blocks[None, :, :, :] + Hz[:, None, :, :]
        evals, evecs = np.linalg.eigh(H_all)
        A = V_S_H @ evecs
        P_eig = A.conj().swapaxes(-1, -2) @ A
        P2 = P_eig.real**2 + P_eig.imag**2
        diff2 = (evals[..., :, None] - evals[..., None, :]) ** 2
        for (k, g) in pairs:
            ke = k + g
            ke2 = ke * ke
            phi_eff = np.sum(P2 * (ke2 / (ke2 + diff2)), axis=(-3, -2, -1)) / Z_tot
            out[(k, g)][start:end] = 0.25 * (g / ke) + (k / ke) * phi_eff
    return out


def build_liouvillian_local(sys, B_vec, k_S, k_T, gamma_loc=0.0, jones_hore=False):
    """Full Liouvillian superoperator (column-major) with Haberkorn or Jones-Hore kinetics & local relaxation."""
    d = sys["d"]
    H = sys["H_int"] + GAMMA_E * sum(B_vec[a] * sys["Stot"][a] for a in range(3))
    K = k_S * sys["P_S"] + k_T * sys["P_T"]
    I_d = np.eye(d, dtype=complex)
    L = (-1j * (np.kron(I_d, H) - np.kron(H.T, I_d))
         - 0.5 * (np.kron(I_d, K) + np.kron(K.T, I_d)))
    if jones_hore:
        # Jones-Hore (2010) extra ST dephasing: (k_S + k_T)/2 * (P_S rho P_S + P_T rho P_T - rho)
        P_S, P_T = sys["P_S"], sys["P_T"]
        L += 0.5 * (k_S + k_T) * (np.kron(P_S.T, P_S) + np.kron(P_T.T, P_T) - np.eye(d * d, dtype=complex))
    if gamma_loc > 0.0:
        for Se in (sys["s1"], sys["s2"]):
            for a in range(3):
                S = Se[a]
                L += gamma_loc * (np.kron(S.T, S) - 0.25 * np.eye(d * d, dtype=complex))
    return L


def phi_S_liouville(sys, B_vec, k_S, k_T, gamma_loc=0.0, jones_hore=False):
    d = sys["d"]
    L = build_liouvillian_local(sys, B_vec, k_S, k_T, gamma_loc, jones_hore=jones_hore)
    rho0 = (sys["P_S"] / sys["Z"]).reshape(-1, order="F")
    rho_bar = linalg.solve(-L, rho0).reshape((d, d), order="F")
    return float(np.real(k_S * np.trace(sys["P_S"] @ rho_bar)))


def maier_saupe_Sl(kappa, l_max=240):
    x, w = np.polynomial.legendre.leggauss(400)
    wt = np.exp(kappa * (x**2 - 1.0)) * w
    wt /= np.sum(wt)
    return {l: float(np.sum(wt * special.eval_legendre(l, x))) for l in range(0, l_max + 1, 2)}


def wobble_cone_Sl(beta0_rad, l_max=240):
    c0 = np.cos(beta0_rad)
    Sl = {0: 1.0}
    for l in range(2, l_max + 1, 2):
        Sl[l] = float((special.eval_legendre(l - 1, c0) - special.eval_legendre(l + 1, c0))
                      / ((2 * l + 1) * (1.0 - c0)))
    return Sl


def lambda_bessel(l, x):
    """Thermal Boltzmann-Langevin multipole transfer factor I_{l+1/2}(x)/I_{1/2}(x)."""
    if x == 0.0:
        return 1.0 if l == 0 else 0.0
    return float(special.iv(l + 0.5, x) / special.iv(0.5, x))


print("=" * 80)
print("PC-000404 VERIFICATION SUITE")
print("=" * 80)
print("Physical constants & published ErCry4a dipolar couplings:")
print(f"  D_prefactor = {D_PREF_MT_NM3:.6f} mT nm^3")
print(f"  RPC (r_C = {R_TRPC_NM:.2f} nm): D_C = {D_TRPC_MT:.4f} mT ({D_TRPC_MT*GAMMA_E*1e-3/(2*np.pi)/1e6:.3f} MHz)")
print(f"  RPD (r_D = {R_TRPD_NM:.2f} nm): D_D = {D_TRPD_MT:.4f} mT ({D_TRPD_MT*GAMMA_E*1e-3/(2*np.pi)/1e6:.3f} MHz)")
print(f"  Circular CRB Fisher requirement: 5 deg -> I_req = {I_REQ_5DEG:.4f} (asymp {1/np.radians(5)**2:.4f}); "
      f"1 deg -> I_req = {I_REQ_1DEG:.2f}")
print(f"  Inclination factors: cos^2(67 deg) = {COS2_67:.6f}, cos^2(85 deg) = {COS2_85:.6f} "
      f"(penalty ratio {COS2_67/COS2_85:.2f}x)")

assert abs(D_TRPC_MT - (-0.5109)) < 1e-3
assert abs(D_TRPD_MT - (-0.2882)) < 1e-3
assert abs(I_REQ_5DEG - 130.3975) < 1e-3

# Cross-check exact block-diagonal engine vs full 108x108 Hamiltonian
uD70 = np.array([np.sin(np.radians(70.0)), 0.0, np.cos(np.radians(70.0))])
_sys_full_chk = build_rp([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70)
_sys_blk_chk = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70)
_B_chk = B0_EARTH * np.array([0.37, -0.52, 0.7698701189161715])
_p_full = phi_S_symK(_sys_full_chk, _B_chk, 1.0e6, 1.0e6)
_p_blk = float(phi_S_symK_batch(_sys_blk_chk, _B_chk[None, :], (1.0e6,), (1.0e6,))[(1.0e6, 1.0e6)][0])
_err_blk = abs(_p_full - _p_blk)
print(f"  Block-diagonal (3x36) vs full (108x108) cross-check: |diff| = {_err_blk:.3e}")
assert _err_blk < 1e-14

# =============================================================================
# SECTION 1: THEOREM 1 — TIME-REVERSAL ADJOINT SELECTION RULE, JONES-HORE, & KATTNIG
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 1: THEOREM 1 — TIME-REVERSAL ADJOINT PARITY, JONES-HORE, & KATTNIG M=3")
print("=" * 80)

th_t, ph_t = np.radians(60.0), np.radians(25.0)
dip_t = np.array([np.sin(th_t) * np.cos(ph_t), np.sin(th_t) * np.sin(ph_t), np.cos(th_t)])
sys_tr = build_rp([(0, 1, A_N5)], D_mT=-0.40, dip_axis=dip_t, J_mT=0.15)
B_arb = B0_EARTH * np.array([0.37, -0.52, 0.7698701189161715])
L_plus = build_liouvillian_local(sys_tr, +B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6)
L_minus = build_liouvillian_local(sys_tr, -B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6)

d_tr = sys_tr["d"]
U_TR = sys_tr["U_TR"]
K_comm = np.zeros((d_tr * d_tr, d_tr * d_tr), dtype=complex)
for r in range(d_tr):
    for c in range(d_tr):
        K_comm[c * d_tr + r, r * d_tr + c] = 1.0
T_sup = np.kron(U_TR.conj(), U_TR) @ K_comm
err_tr_id = float(linalg.norm(T_sup @ L_plus @ T_sup - L_minus.conj().T) / linalg.norm(L_plus))
phi_plus = phi_S_liouville(sys_tr, +B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6)
phi_minus = phi_S_liouville(sys_tr, -B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6)
diff_m2 = abs(phi_plus - phi_minus)
print(f"  [M=2 Haberkorn ||T L(+B) T - L(-B)^dag|| / ||L||]: {err_tr_id:.3e}")
print(f"  [M=2 asymmetric k_S!=k_T + tilted D + J + local relax]: Phi(+B)={phi_plus:.12f}, "
      f"Phi(-B)={phi_minus:.12f}, |diff|={diff_m2:.3e}")
assert err_tr_id < 1e-13
assert diff_m2 < 1e-14

# Non-Haberkorn Jones-Hore (2010) reaction operator check
L_jh_p = build_liouvillian_local(sys_tr, +B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6, jones_hore=True)
L_jh_m = build_liouvillian_local(sys_tr, -B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6, jones_hore=True)
err_tr_jh = float(linalg.norm(T_sup @ L_jh_p @ T_sup - L_jh_m.conj().T) / linalg.norm(L_jh_p))
phi_jh_p = phi_S_liouville(sys_tr, +B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6, jones_hore=True)
phi_jh_m = phi_S_liouville(sys_tr, -B_arb, k_S=2.0e6, k_T=0.5e6, gamma_loc=1.0e6, jones_hore=True)
diff_jh = abs(phi_jh_p - phi_jh_m)
print(f"  [M=2 Jones-Hore ||T L_JH(+B) T - L_JH(-B)^dag|| / ||L_JH||]: {err_tr_jh:.3e}, |Phi(+B)-Phi(-B)|={diff_jh:.3e}")
assert err_tr_jh < 1e-13 and diff_jh < 1e-14

# Precompute Majewska et al. (2025) order parameters
kap_51 = brentq(lambda kp: maier_saupe_Sl(kp, 2)[2] - 0.51, 0.0, 500.0)
kap_60 = brentq(lambda kp: maier_saupe_Sl(kp, 2)[2] - 0.60, 0.0, 500.0)
Sl_51 = maier_saupe_Sl(kap_51, 240)
Sl_60 = maier_saupe_Sl(kap_60, 240)

# Precompute spherical quadrature grids & Fibonacci anchoring directions
N_th_s, N_ph_s = 16, 16
xs16, ws16 = np.polynomial.legendre.leggauss(N_th_s)
phs16 = np.linspace(0.0, 2.0 * np.pi, N_ph_s, endpoint=False)
ths16 = np.arccos(xs16)

idx_fib = np.arange(200)
z_fib = (idx_fib + 0.5) / 200.0
ph_fib = idx_fib * np.pi * (3.0 - np.sqrt(5.0))
th_fib = np.arccos(z_fib)


def _precompute_ylm_grid(l_list, ths, phs):
    return {(l, m): Ylm(l, m, ths[:, None], phs[None, :])
            for l in l_list for m in range(-l, l + 1)}


YLM_16_ALL = _precompute_ylm_grid(range(0, 7), ths16, phs16)
YLM_16_EVEN = _precompute_ylm_grid(range(0, 10, 2), ths16, phs16)
YLM_FIB_EVEN = {(l, m): Ylm(l, m, th_fib, ph_fib)
                for l in range(2, 10, 2) for m in range(-l, l + 1)}


def run_kattnig_triad(D_mT, th_D_deg, kX):
    dims = [2, 2, 2, 3]  # e1 (FAD), e2 (Trp), e3 (scavenger), N5 (I=1 on e1)
    d = int(np.prod(dims))
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    s3 = [emb(o, 2) for o in spin_ops(0.5)]
    Inuc = [emb(o, 3) for o in spin_ops(1.0)]
    Stot = [s1[a] + s2[a] + s3[a] for a in range(3)]
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    S23 = sum(s2[a] @ s3[a] for a in range(3))
    P_S12 = 0.25 * np.eye(d, dtype=complex) - S12
    P_S23 = 0.25 * np.eye(d, dtype=complex) - S23

    conv = GAMMA_E * 1e-3
    H_int = sum(conv * A_N5[a, a] * (s1[a] @ Inuc[a]) for a in range(3))
    u = np.array([np.sin(np.radians(th_D_deg)), 0.0, np.cos(np.radians(th_D_deg))])
    s1u = sum(u[a] * s1[a] for a in range(3))
    s2u = sum(u[a] * s2[a] for a in range(3))
    H_int += (2.0 / 3.0) * conv * D_mT * (3.0 * (s1u @ s2u) - S12)

    kb, kf = 1.0e6, 1.0e6
    K = kb * P_S12 + kf * np.eye(d, dtype=complex) + kX * P_S23
    rho0 = P_S12 / np.trace(P_S12)

    Pb_g = np.zeros((N_th_s, N_ph_s))
    PX_g = np.zeros((N_th_s, N_ph_s))
    Pf_g = np.zeros((N_th_s, N_ph_s))
    for it, c in enumerate(xs16):
        s = np.sqrt(max(0.0, 1.0 - c * c))
        for ip, p in enumerate(phs16):
            Bv = B0_EARTH * np.array([s * np.cos(p), s * np.sin(p), c])
            Heff = H_int + GAMMA_E * sum(Bv[a] * Stot[a] for a in range(3)) - 0.5j * K
            rb = linalg.solve_sylvester(1j * Heff, -1j * Heff.conj().T, rho0)
            Pb_g[it, ip] = float(np.real(kb * np.trace(P_S12 @ rb)))
            PX_g[it, ip] = float(np.real(kX * np.trace(P_S23 @ rb)))
            Pf_g[it, ip] = float(np.real(kf * np.trace(rb)))

    assert float(np.max(np.abs((Pb_g + PX_g + Pf_g) - 1.0))) < 1e-13
    res = {}
    for ch_key, G in [("Phi_b", Pb_g), ("Phi_X", PX_g), ("Phi_f", Pf_g)]:
        pw = {}
        clm = {}
        for l in range(0, 7):
            s_l = 0.0
            for m in range(-l, l + 1):
                c_val = complex(np.sum(ws16[:, None] * G * np.conj(YLM_16_ALL[(l, m)])) * (2.0 * np.pi / N_ph_s))
                clm[(l, m)] = c_val
                s_l += abs(c_val) ** 2
            pw[l] = float(np.sqrt(s_l / (4.0 * np.pi)))
        a0 = float(np.real(clm[(0, 0)] / np.sqrt(4.0 * np.pi)))
        v0 = max(1e-12, a0 * (1.0 - a0))
        sp1 = np.zeros(len(th_fib))
        sp51 = np.zeros(len(th_fib))
        for l in (2, 4, 6):
            al = np.real(sum(clm[(l, m)] * YLM_FIB_EVEN[(l, m)] for m in range(-l, l + 1)))
            wl = l * (l + 1) / (2 * l + 1)
            sp1 += wl * al**2
            sp51 += wl * (Sl_51[l] * al) ** 2
        idx_best = int(np.argmax(sp51))
        res[ch_key] = {
            "a0": a0, "rms_l1": pw[1], "rms_l2": pw[2], "rms_l3": pw[3], "rms_l4": pw[4],
            "i_S1": float(0.5 * sp1[idx_best] / v0), "i_S51": float(0.5 * sp51[idx_best] / v0),
        }
    return res


print("\n  Kattnig M=3 radical triad (FAD N5 + tilted dipolar th_D=70 deg, k_b=k_f=1e6 s^-1, 16x16 grid):")
kattnig_results = {}
for D_tag, D_val in [("RPC (-0.511 mT)", D_TRPC_MT), ("RPD (-0.288 mT)", D_TRPD_MT)]:
    for kX in [0.0, 1.0e7, 5.0e7]:
        r = run_kattnig_triad(D_val, 70.0, kX)
        kattnig_results[(D_tag, kX)] = r
        rb, rx, rf = r["Phi_b"], r["Phi_X"], r["Phi_f"]
        assert rb["rms_l1"] < 1e-14 and rb["rms_l3"] < 1e-14
        if kX > 0:
            assert rx["rms_l1"] > 1e-5 and rx["rms_l3"] > 1e-5
            # Since Phi_b is strictly even and Phi_b + Phi_X + Phi_f = 1, Phi_f odd harmonics equal -Phi_X odd harmonics!
            assert abs(rf["rms_l1"] - rx["rms_l1"]) < 1e-14
            assert abs(rf["rms_l3"] - rx["rms_l3"]) < 1e-14
            N5_67_X = I_REQ_5DEG / (COS2_67 * rx["i_S51"])
            N5_85_X = I_REQ_5DEG / (COS2_85 * rx["i_S51"])
            print(f"    {D_tag} kX={kX:.0e}: Phi_b rms(l=1)={rb['rms_l1']:.2e}, i51={rb['i_S51']:.2e} | "
                  f"Phi_X rms(l=1)={rx['rms_l1']:.2e} (=Phi_f), rms(l=2)={rx['rms_l2']:.2e}, rms(l=3)={rx['rms_l3']:.2e}, "
                  f"i51={rx['i_S51']:.2e}, N5(67)={N5_67_X:.2e}, N5(85)={N5_85_X:.2e}")
        else:
            N5_67_b = I_REQ_5DEG / (COS2_67 * rb["i_S51"])
            print(f"    {D_tag} kX=0e+00: Phi_b rms(l=1)={rb['rms_l1']:.2e}, rms(l=2)={rb['rms_l2']:.2e}, "
                  f"i51={rb['i_S51']:.2e}, N5(67)={N5_67_b:.2e}")

rescue_RPC = kattnig_results[("RPC (-0.511 mT)", 5.0e7)]["Phi_X"]["i_S51"] / kattnig_results[("RPC (-0.511 mT)", 0.0)]["Phi_b"]["i_S51"]
rescue_RPD = kattnig_results[("RPD (-0.288 mT)", 5.0e7)]["Phi_X"]["i_S51"] / kattnig_results[("RPD (-0.288 mT)", 0.0)]["Phi_b"]["i_S51"]
print(f"  Kattnig scavenging Fisher-info rescue at S2=0.51 (kX=5e7 vs 0): RPC = {rescue_RPC:.1f}x, RPD = {rescue_RPD:.1f}x")
assert rescue_RPC > 400.0 and rescue_RPD > 35.0

# =============================================================================
# SECTION 2: THEOREM 2 — SO(3) WIGNER-D CONVOLUTION, BIAXIAL GENERALIZATION,
#            QUANTUM-NEEDLE ANNIHILATION, CIRCULAR CRB, & 15/8 MINIMAX BOUND
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 2: THEOREM 2 — SO(3) MEMBRANE FILTERING, QUANTUM NEEDLE, & 15/8 BOUND")
print("=" * 80)

# 2A. Order-parameter spectrum at Majewska et al. (2025) S2 = 0.51 (PM-IRRAS) & 0.60 (MD)
kap_90 = brentq(lambda kp: maier_saupe_Sl(kp, 2)[2] - 0.90, 0.0, 500.0)
kap_5deg = brentq(lambda kp: maier_saupe_Sl(kp, 2)[2] - (1.0 - 1.5 * np.radians(5.0) ** 2), 0.0, 1000.0)
kap_2deg = brentq(lambda kp: maier_saupe_Sl(kp, 2)[2] - (1.0 - 1.5 * np.radians(2.0) ** 2), 0.0, 5000.0)
Sl_90 = maier_saupe_Sl(kap_90, 240)
Sl_5deg = maier_saupe_Sl(kap_5deg, 240)
Sl_2deg = maier_saupe_Sl(kap_2deg, 240)
beta0_51 = brentq(lambda b: wobble_cone_Sl(b, 2)[2] - 0.51, 1e-4, np.pi / 2)
Sl_cone51 = wobble_cone_Sl(beta0_51, 240)
beta_rig51 = float(np.arccos(np.sqrt((2.0 * 0.51 + 1.0) / 3.0)))
Sl_rig51 = {l: float(special.eval_legendre(l, np.cos(beta_rig51))) for l in range(0, 241, 2)}

x_ms, w_ms = np.polynomial.legendre.leggauss(400)
print("  Order-parameter spectra S_l (Maier-Saupe, wobble-in-a-cone, rigid tilt):")
for name, kap, Sl in [
    ("Majewska PM-IRRAS (S2=0.51, MS)", kap_51, Sl_51),
    ("Majewska MD       (S2=0.60, MS)", kap_60, Sl_60),
    ("Tight             (S2=0.90, MS)", kap_90, Sl_90),
    ("5 deg wobble      (S2=0.989, MS)", kap_5deg, Sl_5deg),
    ("2 deg wobble      (S2=0.998, MS)", kap_2deg, Sl_2deg),
]:
    wt = np.exp(kap * (x_ms**2 - 1.0)) * w_ms
    wt /= np.sum(wt)
    b_rms = float(np.degrees(np.sqrt(np.sum(wt * np.arccos(np.abs(x_ms)) ** 2))))
    print(f"    {name:33s}: kappa={kap:7.3f}, beta_rms={b_rms:5.2f} deg | "
          f"S2^2={Sl[2]**2:.4f}, S4^2={Sl[4]**2:.4f}, S6^2={Sl[6]**2:.2e}, S10^2={Sl[10]**2:.2e}, S20^2={Sl[20]**2:.2e}")
print(f"    Wobble-in-a-cone (S2=0.51)       : beta_0={np.degrees(beta0_51):5.2f} deg | "
      f"S2^2={Sl_cone51[2]**2:.4f}, S4^2={Sl_cone51[4]**2:.2e}, S6^2={Sl_cone51[6]**2:.2e}, S20^2={Sl_cone51[20]**2:.2e}")
print(f"    Rigid tilt 0 wobble (S2=0.51)    : beta_*={np.degrees(beta_rig51):5.2f} deg | "
      f"S2^2={Sl_rig51[2]**2:.4f}, S4^2={Sl_rig51[4]**2:.4f}, S6^2={Sl_rig51[6]**2:.4f}, S20^2={Sl_rig51[20]**2:.4f}")

assert abs(Sl_51[2] - 0.51) < 1e-6
assert Sl_51[10] ** 2 < 2e-6 and Sl_51[20] ** 2 < 1e-15

# 2B. Direct 3D Euler-angle Wigner-D convolution check (uniaxial AND biaxial frozen-roll)
sys_3d_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=-0.40, dip_axis=dip_t)
N_th_c, N_ph_c = 24, 24
x_c, w_c = np.polynomial.legendre.leggauss(N_th_c)
ph_c = np.linspace(0.0, 2.0 * np.pi, N_ph_c, endpoint=False)
th_c = np.arccos(x_c)
pos_c = np.where(x_c >= 0)[0]
B_c_list = np.array([[B0_EARTH * np.sqrt(1.0 - x_c[it]**2) * np.cos(p),
                      B0_EARTH * np.sqrt(1.0 - x_c[it]**2) * np.sin(p),
                      B0_EARTH * x_c[it]] for it in pos_c for p in ph_c])
vals_c = phi_S_symK_batch(sys_3d_b, B_c_list, (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(len(pos_c), N_ph_c)
Phi_3d = np.zeros((N_th_c, N_ph_c))
for ki, it in enumerate(pos_c):
    Phi_3d[it, :] = vals_c[ki, :]
    Phi_3d[N_th_c - 1 - it, :] = np.roll(vals_c[ki, :], N_ph_c // 2)

c_lm_3d = {}
for l in range(0, 17, 2):
    for m in range(-l, l + 1):
        Y = Ylm(l, m, th_c[:, None], ph_c[None, :])
        c_lm_3d[(l, m)] = complex(np.sum(w_c[:, None] * Phi_3d * np.conj(Y)) * (2.0 * np.pi / N_ph_c))

th_u, ph_u = np.radians(40.0), np.radians(70.0)
u_hat = np.array([np.sin(th_u) * np.cos(ph_u), np.sin(th_u) * np.sin(ph_u), np.cos(th_u)])
e1_u = np.array([np.cos(th_u) * np.cos(ph_u), np.cos(th_u) * np.sin(ph_u), -np.sin(th_u)])
e2_u = np.array([-np.sin(ph_u), np.cos(ph_u), 0.0])
R_mol_to_u = np.vstack([e1_u, e2_u, u_hat])
a_tilde_3d = {l: float(np.real(sum(c_lm_3d[(l, m)] * Ylm(l, m, th_u, ph_u) for m in range(-l, l + 1))))
              for l in range(0, 17, 2)}

x_b16, w_b16 = np.polynomial.legendre.leggauss(16)
wt_b16 = np.exp(kap_51 * (x_b16**2 - 1.0)) * w_b16
wt_b16 /= np.sum(wt_b16)
a16 = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
g16 = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
max_err_wigner = 0.0
for th_n_deg in [0.0, 30.0, 55.0, 90.0]:
    th_n = np.radians(th_n_deg)
    B_mem = B0_EARTH * np.array([np.sin(th_n), 0.0, np.cos(th_n)])
    B_eul = []
    for cb in x_b16:
        sb = np.sqrt(max(0.0, 1.0 - cb * cb))
        Ry = np.array([[cb, 0.0, -sb], [0.0, 1.0, 0.0], [sb, 0.0, cb]])
        for al in a16:
            ca, sa = np.cos(al), np.sin(al)
            b2 = Ry @ np.array([B_mem[0] * ca, -B_mem[0] * sa, B_mem[2]])
            for gm in g16:
                cg, sg = np.cos(gm), np.sin(gm)
                b3 = np.array([b2[0] * cg + b2[1] * sg, -b2[0] * sg + b2[1] * cg, b2[2]])
                B_eul.append(R_mol_to_u.T @ b3)
    vals_eul = phi_S_symK_batch(sys_3d_b, np.array(B_eul), (1.0e6,), (0.0,))[(1.0e6, 0.0)]
    vals_eul = vals_eul.reshape(len(x_b16), len(a16), len(g16))
    acc = float(np.sum(wt_b16 * np.mean(vals_eul, axis=(1, 2))))
    val_spec = sum(Sl_51[l] * a_tilde_3d[l] * special.eval_legendre(l, np.cos(th_n)) for l in range(0, 17, 2))
    max_err_wigner = max(max_err_wigner, abs(acc - val_spec))
print(f"\n  3D non-axial Wigner-D convolution vs direct 3D Euler quadrature: max_err = {max_err_wigner:.3e}")
assert max_err_wigner < 5e-6

# Biaxial / frozen-roll (gamma = 35 deg) generalization check
xb32, wb32 = np.polynomial.legendre.leggauss(32)
wt_b32 = np.exp(kap_51 * (xb32**2 - 1.0)) * wb32
wt_b32 /= np.sum(wt_b32)
th_b32 = np.arccos(xb32)
gam0 = np.radians(35.0)
bar_a_biax = {l: float(np.real(sum(c_lm_3d[(l, m)] * np.sum(wt_b32 * Ylm(l, m, th_b32, gam0))
                                   for m in range(-l, l + 1))))
              for l in range(0, 17, 2)}
als32 = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
max_err_biax = 0.0
for th_n_deg in [0.0, 30.0, 55.0, 90.0]:
    th_n = np.radians(th_n_deg)
    B_mem = B0_EARTH * np.array([np.sin(th_n), 0.0, np.cos(th_n)])
    B_bi = []
    cg, sg = np.cos(gam0), np.sin(gam0)
    Rz = np.array([[cg, -sg, 0.0], [sg, cg, 0.0], [0.0, 0.0, 1.0]])
    for cb in xb32:
        sb = np.sqrt(max(0.0, 1.0 - cb * cb))
        R = Rz @ np.array([[cb, 0.0, sb], [0.0, 1.0, 0.0], [-sb, 0.0, cb]])
        for al in als32:
            B_bi.append(R @ np.array([B_mem[0] * np.cos(al), B_mem[0] * np.sin(al), B_mem[2]]))
    vals_bi = phi_S_symK_batch(sys_3d_b, np.array(B_bi), (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(32, 32)
    acc_bi = float(np.sum(wt_b32 * np.mean(vals_bi, axis=1)))
    spec_bi = sum(bar_a_biax[l] * special.eval_legendre(l, np.cos(th_n)) for l in range(0, 17, 2))
    max_err_biax = max(max_err_biax, abs(acc_bi - spec_bi))
print(f"  Biaxial (frozen roll gamma=35 deg) spectral law vs direct quadrature: max_err = {max_err_biax:.3e}")
assert max_err_biax < 2e-5

# 2C. High-resolution (l_max = 240) Quantum-Needle Annihilation (batched & reusing eigendecomp!)
print("\n  High-resolution (l_max=240, 600-pt GL) Quantum-Needle Annihilation:")
sys_needle_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=0.0)
x_hi, w_hi = np.polynomial.legendre.leggauss(600)
pos_hi = x_hi >= 0
x_pos_hi = x_hi[pos_hi]
B_hi = np.column_stack([B0_EARTH * np.sqrt(1.0 - x_pos_hi**2), np.zeros_like(x_pos_hi), B0_EARTH * x_pos_hi])
needle_raw = phi_S_symK_batch(sys_needle_b, B_hi, k_list=(1.0e5, 5.0e4), g_deps=(0.0,))
Sl_1 = {l: 1.0 for l in range(0, 241, 2)}

# Precompute Legendre & associated Legendre tables on x_hi once
P_hi = {l: special.eval_legendre(l, x_hi) for l in range(0, 241, 2)}
P1_hi = {l: special.lpmv(1, l, x_hi) for l in range(2, 241, 2)}

needle_summary = {}
for tau_us, k_n in [(10.0, 1.0e5), (20.0, 5.0e4)]:
    phi_p = needle_raw[(k_n, 0.0)]
    phi_f = np.empty_like(x_hi)
    phi_f[pos_hi] = phi_p
    phi_f[~pos_hi] = phi_p[::-1]
    a_l = {l: 0.5 * (2 * l + 1) * float(np.sum(w_hi * phi_f * P_hi[l])) for l in range(0, 241, 2)}
    print(f"    [FAD(N5)-Trp(N1)] D=0, tau={tau_us:.0f} us:")
    for tag, Sl in [
        ("Rigid S2=1.00 (beta=0)", Sl_1),
        ("Wobble 2 deg (S2=0.998)", Sl_2deg),
        ("Wobble 5 deg (S2=0.989)", Sl_5deg),
        ("Majewska MD S2=0.60 (MS)", Sl_60),
        ("Majewska IRRAS S2=0.51 (MS)", Sl_51),
        ("IRRAS S2=0.51 (cone 51.2 deg)", Sl_cone51),
        ("Rigid tilt 34.9 deg (S2=0.51)", Sl_rig51),
    ]:
        Phi_r = sum(Sl[l] * a_l[l] * P_hi[l] for l in range(0, 241, 2))
        dPhi_r = sum(Sl[l] * a_l[l] * P1_hi[l] for l in range(2, 241, 2))
        v_r = Phi_r * (1.0 - Phi_r)
        i_ex = 0.25 * float(np.sum(w_hi * (dPhi_r**2) / v_r))
        w2 = (6.0 / 5.0) * (Sl[2] * a_l[2]) ** 2
        wtot = sum((l * (l + 1) / (2 * l + 1)) * (Sl[l] * a_l[l]) ** 2 for l in range(2, 241, 2))
        i_lo = 0.5 * wtot / float(np.max(v_r))
        i_hi = 0.5 * wtot / float(np.min(v_r))
        assert i_lo * (1.0 - 1e-10) <= i_ex <= i_hi * (1.0 + 1e-10)
        frac_hi = (1.0 - w2 / wtot) * 100.0
        boost = wtot / w2
        needle_summary[(tau_us, tag)] = (i_ex, frac_hi, boost)
        print(f"      {tag:31s}: i_hemi={i_ex:.4e} [{i_lo:.4e}..{i_hi:.4e}], l>=4={frac_hi:5.1f}%, boost={boost:4.2f}x")

assert needle_summary[(20.0, "Rigid S2=1.00 (beta=0)")][2] > 6.0
assert needle_summary[(20.0, "Wobble 5 deg (S2=0.989)")][2] < 1.05
assert needle_summary[(20.0, "Majewska IRRAS S2=0.51 (MS)")][1] < 0.05

# 2D. Non-asymptotic circular CRB check (von Mises channel on S^1)
rng = np.random.default_rng(2026)
for kap_vm in [0.5, 2.0, 10.0, 131.0]:
    r_vm = float(special.iv(1, kap_vm) / special.iv(0, kap_vm))
    I_vm = kap_vm * r_vm
    e2_mle = 2.0 * (1.0 - r_vm)
    e2_crb = 2.0 / (1.0 + I_vm + np.sqrt(I_vm**2 + 2.0 * I_vm))
    assert e2_mle >= e2_crb - 1e-12
print("\n  Non-asymptotic circular CRB verified on von Mises S^1 channel across kappa in [0.5, 131]")

# 2E. 15/8 = 1.875 Minimax-Optimal Retinal Ring Ceiling
print("\n  15/8 = 1.875 Minimax-Optimal Retinal Geometry Ceiling (pure l=2):")
vths_grid = np.linspace(0.0, 0.5 * np.pi, 2000)
phis_ring = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
a2_probe = 1.0e-3
for I_deg in [0.0, 20.0, np.degrees(np.arcsin(1.0 / np.sqrt(3.0))), 50.0, 67.0, 85.0]:
    I_rad = np.radians(I_deg)
    s2I = np.sin(I_rad) ** 2
    c2I = np.cos(I_rad) ** 2
    if s2I <= 1.0 / 3.0 + 1e-12:
        ratio_exact = (15.0 / 8.0) * c2I
        th_exact = 90.0
    else:
        ratio_exact = (15.0 * s2I**2) / (2.0 * (5.0 * s2I - 1.0))
        th_exact = float(np.degrees(np.arcsin(np.sqrt((2.0 * s2I) / (5.0 * s2I - 1.0)))))
    i_hemi_p = (12.0 / 5.0) * c2I * (a2_probe**2)
    cn = (np.cos(I_rad) * np.sin(vths_grid)[:, None] * np.cos(phis_ring)[None, :]
          + np.sin(I_rad) * np.cos(vths_grid)[:, None])
    dcn = -np.cos(I_rad) * np.sin(vths_grid)[:, None] * np.sin(phis_ring)[None, :]
    Phi_p = 0.5 + a2_probe * (1.5 * cn**2 - 0.5)
    dPhi_p = 3.0 * a2_probe * cn * dcn
    i_rings = np.mean((dPhi_p**2) / (Phi_p * (1.0 - Phi_p)), axis=1)
    idx_best = int(np.argmax(i_rings))
    ratio_num = float(i_rings[idx_best] / i_hemi_p)
    th_num = float(np.degrees(vths_grid[idx_best]))
    err_r = abs(ratio_exact - ratio_num)
    print(f"    I={I_deg:6.2f} deg: analytical={ratio_exact:.6f}, num={ratio_num:.6f}, err={err_r:.2e}, "
          f"vartheta*={th_exact:5.2f} deg (num {th_num:5.2f} deg)")
    assert err_r < 1e-5
    assert 1.25 - 1e-9 <= ratio_exact <= 1.875 + 1e-9

# =============================================================================
# SECTION 3: THEOREM 3 — OPEN-QUANTUM SPEED, 4TH-POWER RELAXATION, & QFI BOUNDS
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 3: THEOREM 3 — OPEN-QUANTUM SPEED, k^2/(k+g)^4 RELAXATION, & QFI")
print("=" * 80)

# 3A. Operator norm sharpness ||[E_c, A]||_inf <= M/2 for M=2, 3
for M_el in [2, 3]:
    de = 2 ** M_el
    ops_e = [np.eye(2, dtype=complex)] * M_el
    Sz_tot = np.zeros((de, de), dtype=complex)
    for m_i in range(M_el):
        o = list(ops_e)
        o[m_i] = spin_ops(0.5)[2]
        Sz_tot += kron_list(o)
    max_comm = 0.0
    for _ in range(500):
        G = rng.normal(size=(de, de)) + 1j * rng.normal(size=(de, de))
        H_r = G + G.conj().T
        _, ec = linalg.eigh(H_r)
        E_r = (ec * rng.uniform(0.0, 1.0, size=de)) @ ec.conj().T
        c_norm = float(linalg.norm(E_r @ Sz_tot - Sz_tot @ E_r, ord=2))
        max_comm = max(max_comm, c_norm)
    psi_sat = np.zeros(de, dtype=complex)
    psi_sat[0] = 1.0 / np.sqrt(2.0)
    psi_sat[-1] = 1.0 / np.sqrt(2.0)
    E_sat = np.outer(psi_sat, psi_sat.conj())
    sat_val = float(linalg.norm(E_sat @ Sz_tot - Sz_tot @ E_sat, ord=2))
    print(f"  Operator sharpness M={M_el}: max_random={max_comm:.4f} <= {M_el/2:.4f}, saturated={sat_val:.6f}")
    assert max_comm <= M_el / 2.0 + 1e-12
    assert abs(sat_val - M_el / 2.0) < 1e-12

# 3B. Fourth-power relaxation check (global depolarization, local random-field, & Jones-Hore)
sys_min = build_rp([(0, 1, A_N5)], D_mT=0.0)
k_t3 = 1.0e6
th_t3 = np.radians(45.0)
dth = 1.0e-6
print("\n  Relaxation suppression on [FAD(N5)-Z] (D=0, k=1e6 s^-1, theta=45 deg):")
for g_rel in [0.0, 1.0e5, 1.0e6, 3.0e6, 1.0e7]:
    p_p = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3 + dth), 0.0, np.cos(th_t3 + dth)]), k_t3, g_rel)
    p_m = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3 - dth), 0.0, np.cos(th_t3 - dth)]), k_t3, g_rel)
    p_0 = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3), 0.0, np.cos(th_t3)]), k_t3, g_rel)
    sl_dep = abs(p_p - p_m) / (2.0 * dth)
    iC_dep = (sl_dep**2) / (p_0 * (1.0 - p_0))

    pl_p = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 + dth), 0.0, np.cos(th_t3 + dth)]), k_t3, k_t3, g_rel)
    pl_m = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 - dth), 0.0, np.cos(th_t3 - dth)]), k_t3, k_t3, g_rel)
    pl_0 = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3), 0.0, np.cos(th_t3)]), k_t3, k_t3, g_rel)
    sl_loc = abs(pl_p - pl_m) / (2.0 * dth)
    iC_loc = (sl_loc**2) / (pl_0 * (1.0 - pl_0))

    sl_bnd_univ = GAMMA_E * B0_EARTH / k_t3
    sl_bnd_dep = 1.5 * k_t3 * GAMMA_E * B0_EARTH / ((k_t3 + g_rel) ** 2)
    iC_bnd_dep = (sl_bnd_dep**2) / (p_0 * (1.0 - p_0))
    assert sl_dep <= sl_bnd_dep and sl_loc <= sl_bnd_dep and sl_dep <= sl_bnd_univ
    assert iC_dep <= iC_bnd_dep and iC_loc <= iC_bnd_dep
    print(f"    g={g_rel:7.0e} s^-1: |dPhi/dth| dep={sl_dep:.3e}, loc={sl_loc:.3e} <= {sl_bnd_dep:.3e} | "
          f"i_C dep={iC_dep:.3e}, loc={iC_loc:.3e} <= {iC_bnd_dep:.3e}")

# Jones-Hore vs Haberkorn sensitivity check on [FAD(N5)-Z] (k_S=k_T=1e6, g=0)
pjh_p = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 + dth), 0.0, np.cos(th_t3 + dth)]), k_t3, k_t3, 0.0, jones_hore=True)
pjh_m = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 - dth), 0.0, np.cos(th_t3 - dth)]), k_t3, k_t3, 0.0, jones_hore=True)
pjh_0 = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3), 0.0, np.cos(th_t3)]), k_t3, k_t3, 0.0, jones_hore=True)
sl_jh = abs(pjh_p - pjh_m) / (2.0 * dth)
iC_jh = (sl_jh**2) / (pjh_0 * (1.0 - pjh_0))

# 3C. Direct numerical time-tagged SLD Quantum Fisher Information vs Stinespring QFI ceiling
H_0 = sys_min["H_int"] + GAMMA_E * B0_EARTH * (np.sin(th_t3) * sys_min["Stot"][0] + np.cos(th_t3) * sys_min["Stot"][2])
H_p = sys_min["H_int"] + GAMMA_E * B0_EARTH * (np.sin(th_t3 + dth) * sys_min["Stot"][0] + np.cos(th_t3 + dth) * sys_min["Stot"][2])
H_m = sys_min["H_int"] + GAMMA_E * B0_EARTH * (np.sin(th_t3 - dth) * sys_min["Stot"][0] + np.cos(th_t3 - dth) * sys_min["Stot"][2])
rho0_min = sys_min["P_S"] / sys_min["Z"]
e0, v0 = linalg.eigh(H_0)
ep, vp = linalg.eigh(H_p)
em, vm = linalg.eigh(H_m)
u_lag, w_lag = np.polynomial.laguerre.laggauss(24)
FQ_num = 0.0
for u, wt in zip(u_lag, w_lag):
    t_val = u / k_t3
    U0 = (v0 * np.exp(-1j * e0 * t_val)) @ v0.conj().T
    Up = (vp * np.exp(-1j * ep * t_val)) @ vp.conj().T
    Um = (vm * np.exp(-1j * em * t_val)) @ vm.conj().T
    rt = U0 @ rho0_min @ U0.conj().T
    drt = (Up @ rho0_min @ Up.conj().T - Um @ rho0_min @ Um.conj().T) / (2.0 * dth)
    lams, vecs = linalg.eigh(rt)
    lams = np.maximum(lams, 0.0)
    dr_eig = vecs.conj().T @ drt @ vecs
    denom = lams[:, None] + lams[None, :]
    mask = denom > 1e-14
    FQ_num += wt * 2.0 * float(np.real(np.sum((np.abs(dr_eig[mask]) ** 2) / denom[mask])))

p_p0 = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3 + dth), 0.0, np.cos(th_t3 + dth)]), k_t3)
p_m0 = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3 - dth), 0.0, np.cos(th_t3 - dth)]), k_t3)
p_00 = phi_S_symK(sys_min, B0_EARTH * np.array([np.sin(th_t3), 0.0, np.cos(th_t3)]), k_t3)
iC_0 = ((p_p0 - p_m0) / (2.0 * dth)) ** 2 / (p_00 * (1.0 - p_00))
FQ_ceil_sym = 2.0 * (2.0 * GAMMA_E * B0_EARTH / k_t3) ** 2
FQ_ceil_gen = 4.0 * (2.0 * GAMMA_E * B0_EARTH / k_t3) ** 2
assert iC_jh < iC_0 < FQ_num < FQ_ceil_sym < FQ_ceil_gen
print(f"\n  Time-tagged SLD QFI & Jones-Hore check ([FAD(N5)-Z], tau=1 us, th=45 deg):")
print(f"    i_C(Jones-Hore) = {iC_jh:.4f} rad^-2 ({(1 - iC_jh/iC_0)*100:.1f}% below Haberkorn) < i_C(Haberkorn) = {iC_0:.4f} rad^-2")
print(f"    i_C = {iC_0:.4f} rad^-2  <  F_Q(SLD) = {FQ_num:.4f} rad^-2 ({FQ_num/iC_0:.1f}x)  "
      f"<  2(M gamma_e B0/k)^2 = {FQ_ceil_sym:.4f} rad^-2 ({FQ_ceil_sym/FQ_num:.2f}x)")
print(f"    General K >= k_min I Stinespring ceiling 4(M gamma_e B0/k_min)^2 = {FQ_ceil_gen:.4f} rad^-2")

# Asymmetric K slope check (k_S = 2e6, k_T = 5e5 -> k_min = 5e5)
pa_p = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 + dth), 0.0, np.cos(th_t3 + dth)]), 2e6, 5e5, 0.0)
pa_m = phi_S_liouville(sys_min, B0_EARTH * np.array([np.sin(th_t3 - dth), 0.0, np.cos(th_t3 - dth)]), 2e6, 5e5, 0.0)
sl_asym = abs(pa_p - pa_m) / (2.0 * dth)
assert sl_asym <= GAMMA_E * B0_EARTH / 5e5
print(f"    Asymmetric K (k_S=2e6, k_T=5e5): |dPhi_S/dth| = {sl_asym:.4f} <= {GAMMA_E*B0_EARTH/5e5:.4f} rad^-1")

# =============================================================================
# SECTION 4: THEOREM 4 — HORE (FEB 2026) HYBRID COMPASS BESSEL TRANSFER,
#            ORIENTATION/DISK GEOMETRY, SINGLE-DOMAIN WINDOW, & CROSSOVER
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 4: THEOREM 4 — HORE (FEB 2026) HYBRID COMPASS THERMAL & GEOMETRY LIMITS")
print("=" * 80)

# 4A. Langevin-Bessel Lambda_l(x) across single-domain magnetite window
print("  Thermal Boltzmann-Langevin Bessel transfer Lambda_l(x) = I_{l+1/2}(x)/I_{1/2}(x) (B0=50 uT, T=310 K):")
for tag, m_fAm2 in [
    ("r=20 nm sphere (SD lower)", 4.0 / 3.0 * np.pi * (20e-9) ** 3 * M_S_MAG * 1e15),
    ("r~25 nm sphere (0.03 fAm2)", 0.03),
    ("r~31 nm sphere (0.06 fAm2)", 0.06),
    ("r~37 nm sphere (0.10 fAm2)", 0.10),
    ("r=40 nm SD sphere limit", 4.0 / 3.0 * np.pi * (40e-9) ** 3 * M_S_MAG * 1e15),
    ("Hore r=50 nm bench (vortex?)", 0.25),
]:
    xv = (m_fAm2 * 1e-15) * B0_EARTH / KT_BIRD
    L1 = lambda_bessel(1, xv)
    L2 = lambda_bessel(2, xv)
    L4 = lambda_bessel(4, xv)
    L2_cf = 1.0 - (3.0 / xv) * (1.0 / np.tanh(xv) - 1.0 / xv)
    assert abs(L2 - L2_cf) < 1e-14
    print(f"    {tag:28s}: m={m_fAm2:.4f} fAm2, x={xv:.4f}, L1={L1:.4f} (killed), "
          f"L2={L2:.5f}, L2^2={L2**2:.3e}, L4={L4:.3e}")

# 4B. Direct 2D Boltzmann quadrature verification of Funk-Hecke Bessel convolution (S2=0 AND S2=1)
sys_hyb_fast_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=D_STD_MT, dip_axis=uD70)
B_eq0 = 2.5e-3  # 2.5 mT equatorial -> 5.0 mT pole field (Hore Feb 2026)

xm24, wm24 = np.polynomial.legendre.leggauss(24)
B_tab = np.geomspace(0.05e-3, 15.0e-3, 40)
xb12, wb12 = np.polynomial.legendre.leggauss(12)
pb12 = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
pos_b12 = np.where(xb12 > 0)[0]
B_iso_vecs = np.array([[Bm * np.sqrt(1.0 - xb12[it]**2) * np.cos(p),
                        Bm * np.sqrt(1.0 - xb12[it]**2) * np.sin(p),
                        Bm * xb12[it]] for Bm in B_tab for it in pos_b12 for p in pb12])
vals_iso_tab = phi_S_symK_batch(sys_hyb_fast_b, B_iso_vecs, (1.0e6,), (0.0,))[(1.0e6, 0.0)]
vals_iso_tab = vals_iso_tab.reshape(len(B_tab), len(pos_b12), len(pb12))
phi_iso_tab = np.einsum("t,btp->b", wb12[pos_b12], vals_iso_tab) / len(pb12)

psi_S0 = np.interp(B_eq0 * np.sqrt(1.0 + 3.0 * xm24**2), B_tab, phi_iso_tab)
pos_m24 = np.where(xm24 > 0)[0]
pm16 = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
B_zpar_list, B_zperp_list = [], []
for idx_m in pos_m24:
    cm = xm24[idx_m]
    sm = np.sqrt(1.0 - cm * cm)
    for pm in pm16:
        B_lab = B_eq0 * np.array([-sm * np.cos(pm), -sm * np.sin(pm), 2.0 * cm])
        B_zpar_list.append(B_lab)
        B_zperp_list.append([B_lab[2], B_lab[1], -B_lab[0]])
v_zp = phi_S_symK_batch(sys_hyb_fast_b, np.array(B_zpar_list), (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(len(pos_m24), len(pm16))
v_zq = phi_S_symK_batch(sys_hyb_fast_b, np.array(B_zperp_list), (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(len(pos_m24), len(pm16))
psi_zpar = np.zeros_like(xm24)
psi_zperp = np.zeros_like(xm24)
psi_zpar[pos_m24] = psi_zpar[23 - pos_m24] = np.mean(v_zp, axis=1)
psi_zperp[pos_m24] = psi_zperp[23 - pos_m24] = np.mean(v_zq, axis=1)

a_hyb_S0 = {l: 0.5 * (2 * l + 1) * float(np.sum(wm24 * psi_S0 * special.eval_legendre(l, xm24))) for l in range(0, 14, 2)}
a_hyb_zpar = {l: 0.5 * (2 * l + 1) * float(np.sum(wm24 * psi_zpar * special.eval_legendre(l, xm24))) for l in range(0, 14, 2)}
a_hyb_zperp = {l: 0.5 * (2 * l + 1) * float(np.sum(wm24 * psi_zperp * special.eval_legendre(l, xm24))) for l in range(0, 14, 2)}

x_check = (0.10e-15) * B0_EARTH / KT_BIRD
ph_m_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
for lbl, psi_arr, adict in [("S2=0 (isotropic)", psi_S0, a_hyb_S0),
                            ("S2=1 (z||n)", psi_zpar, a_hyb_zpar),
                            ("S2=1 (z perp n)", psi_zperp, a_hyb_zperp)]:
    merr = 0.0
    for th_deg in [0.0, 35.0, 60.0, 90.0]:
        th_r = np.radians(th_deg)
        sm24 = np.sqrt(1.0 - xm24**2)
        bw = np.exp(x_check * (sm24[:, None] * np.sin(th_r) * np.cos(ph_m_q)[None, :] + xm24[:, None] * np.cos(th_r)))
        mw = np.mean(bw, axis=1)
        val_2d = float(np.sum(wm24 * psi_arr * mw) / np.sum(wm24 * mw))
        val_bes = sum(lambda_bessel(l, x_check) * adict[l] * special.eval_legendre(l, np.cos(th_r))
                      for l in range(0, 14, 2))
        merr = max(merr, abs(val_2d - val_bes))
    assert merr < 1e-12
    print(f"  Direct 2D Boltzmann vs Bessel series [{lbl:16s}]: a2={adict[2]:+.5f}, max_err={merr:.3e}")

# 4C. Flat Photoreceptor Disk Membrane Integration (Magic-Cone Cancellation)
print("\n  Flat Disk Membrane Integration (S2=0 Cry4a, B_eq(center)=2.5 mT -> B_pole=5.0 mT):")
P2_m24 = special.eval_legendre(2, xm24)


def a2_mfe_fast(B_eq_T):
    vals = np.interp(B_eq_T * np.sqrt(1.0 + 3.0 * xm24**2), B_tab, phi_iso_tab)
    return 2.5 * float(np.sum(wm24 * vals * P2_m24))


a2_axial_ref = a2_mfe_fast(B_eq0)
for r_rat in [0.5, 1.0, np.sqrt(2.0), 2.0, 3.0, 5.0]:
    rhos = np.linspace(0.0, r_rat, 400)
    w_a = rhos * (rhos[1] - rhos[0])
    w_a /= np.sum(w_a)
    cos_a = 1.0 / np.sqrt(1.0 + rhos**2)
    P2_a = 0.5 * (3.0 * cos_a**2 - 1.0)
    B_r = B_eq0 * (cos_a**3)
    a2_eff = sum(w_a[i] * P2_a[i] * a2_mfe_fast(B_r[i]) for i in range(len(rhos)))
    Q_unw = float(np.sum(w_a * P2_a))
    fish_loss = (a2_axial_ref / a2_eff) ** 2
    print(f"    R_patch/z0={r_rat:4.2f}: Q_unw={Q_unw:+.4f}, a2_disk={a2_eff:+.5f} "
          f"(ratio {a2_eff/a2_axial_ref:.3f}, Fisher ratio axial/disk {fish_loss:6.1f}x)")

# =============================================================================
# SECTION 5: THEOREM 5 — UNIFIED LIOUVILLE-SPACE NOCTURNAL STARLIGHT
#            FEASIBILITY MAP, LIFETIME SWEEP, & CONVERGED HYBRID CROSSOVER m_crit
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 5: UNIFIED NOCTURNAL STARLIGHT FEASIBILITY MAP (ErCry4a vs HYBRID)")
print("=" * 80)

pos_16 = np.where(xs16 > 0)[0]
B_50uT_16 = np.array([[B0_EARTH * np.sqrt(1.0 - xs16[it]**2) * np.cos(p),
                       B0_EARTH * np.sqrt(1.0 - xs16[it]**2) * np.sin(p),
                       B0_EARTH * xs16[it]] for it in pos_16 for p in phs16])


def eval_3d_multi(sys_b, k_list=(1.0e6,), g_deps=(0.0,)):
    """Evaluate 3D spherical-harmonic spectrum and optimal uniaxial Fisher info across (k, g_dep)."""
    raw = phi_S_symK_batch(sys_b, B_50uT_16, k_list=k_list, g_deps=g_deps)
    out = {}
    for pair, flat_vals in raw.items():
        vals = flat_vals.reshape(len(pos_16), N_ph_s)
        Pgrid = np.zeros((N_th_s, N_ph_s))
        for ki, it in enumerate(pos_16):
            Pgrid[it, :] = vals[ki, :]
            Pgrid[N_th_s - 1 - it, :] = np.roll(vals[ki, :], N_ph_s // 2)
        clm = {(l, m): complex(np.sum(ws16[:, None] * Pgrid * np.conj(YLM_16_EVEN[(l, m)])) * (2.0 * np.pi / N_ph_s))
               for l in range(0, 10, 2) for m in range(-l, l + 1)}
        a0 = float(np.real(clm[(0, 0)] / np.sqrt(4.0 * np.pi)))
        v0 = a0 * (1.0 - a0)
        sp1 = np.zeros(len(th_fib))
        sp60 = np.zeros(len(th_fib))
        sp51 = np.zeros(len(th_fib))
        for l in range(2, 10, 2):
            al = np.real(sum(clm[(l, m)] * YLM_FIB_EVEN[(l, m)] for m in range(-l, l + 1)))
            wl = l * (l + 1) / (2 * l + 1)
            sp1 += wl * al**2
            sp60 += wl * (Sl_60[l] * al) ** 2
            sp51 += wl * (Sl_51[l] * al) ** 2
        idx_best = int(np.argmax(sp51))
        out[pair] = {
            "dphi": float(np.ptp(Pgrid)),
            "i_S1": float(0.5 * sp1[idx_best] / v0),
            "i_S60": float(0.5 * sp60[idx_best] / v0),
            "i_S51": float(0.5 * sp51[idx_best] / v0),
        }
    return out


# 5A. Core models + ErCry4a RPC / RPD relaxation sweeps
sys_Z_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10)], D_mT=0.0)
sys_Trp0_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=0.0)
sys_RPC_70_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPC_MT, dip_axis=uD70)
sys_RPD_70_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70)

res_Z = eval_3d_multi(sys_Z_b, (1.0e6,), (0.0,))
res_Trp0 = eval_3d_multi(sys_Trp0_b, (1.0e6,), (0.0,))
res_RPC = eval_3d_multi(sys_RPC_70_b, (1.0e6,), (0.0, 1.0e6, 1.0e7))
res_RPD_all = eval_3d_multi(sys_RPD_70_b, (2.0e6, 1.0e6, 5.0e5, 2.0e5, 1.0e5), (0.0, 1.0e6, 1.0e7))

print("  [Table A] Published Radical-Pair Models (tau=1 us, optimal anchoring axis u_hat*, S2=0.51, 16x16 grid):")
pure_benchmarks = {
    "[FAD(N5,N10)-Z] D=0, g=0": res_Z[(1.0e6, 0.0)],
    "[FAD(N5,N10)-Trp(N1)] D=0, g=0": res_Trp0[(1.0e6, 0.0)],
    "ErCry4a RPC (1.76nm, D=-0.511mT, th=70, g=0)": res_RPC[(1.0e6, 0.0)],
    "ErCry4a RPC (1.76nm, D=-0.511mT, th=70, g=1e6)": res_RPC[(1.0e6, 1.0e6)],
    "ErCry4a RPC (1.76nm, D=-0.511mT, th=70, g=1e7)": res_RPC[(1.0e6, 1.0e7)],
    "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=0)": res_RPD_all[(1.0e6, 0.0)],
    "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=1e6)": res_RPD_all[(1.0e6, 1.0e6)],
    "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=1e7)": res_RPD_all[(1.0e6, 1.0e7)],
}
for label, r in pure_benchmarks.items():
    N5_67 = I_REQ_5DEG / (COS2_67 * r["i_S51"])
    N5_85 = I_REQ_5DEG / (COS2_85 * r["i_S51"])
    T_67_e1 = N5_67 / R_PHOTON_EYE
    T_67_e05 = T_67_e1 / 0.05
    print(f"    {label:46s}: dPhi={r['dphi']:.4f}, i(S1)={r['i_S1']:.2e}, i(S51)={r['i_S51']:.2e}, "
          f"N5(67)={N5_67:.2e} ({T_67_e1:6.1f}s @eta=1; {T_67_e05:7.1f}s @eta=5%), N5(85)={N5_85:.2e}")

# 5B. Dipolar tilt sensitivity (RPC & RPD across theta_D = 0, 30, 54.7, 70, 90 deg)
print("\n  [Table B] Dipolar Tilt Sensitivity (tau=1 us, g=0, S2=0.51):")
for name, D_val in [("RPC (-0.511 mT)", D_TRPC_MT), ("RPD (-0.288 mT)", D_TRPD_MT)]:
    vals_str = []
    for th_deg in [0.0, 30.0, 54.7356, 70.0, 90.0]:
        uD = (np.sin(np.radians(th_deg)), 0.0, np.cos(np.radians(th_deg)))
        r = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_val, dip_axis=uD))[(1.0e6, 0.0)]
        N5_67 = I_REQ_5DEG / (COS2_67 * r["i_S51"])
        vals_str.append(f"th={th_deg:4.1f}: i51={r['i_S51']:.2e} (N5={N5_67:.2e})")
    print(f"    {name}: " + " | ".join(vals_str))

# 5C. Exchange J/D sweep, Nuclear-Spin Dilution, & Lifetime sweep (tau = 0.5..10 us)
print("\n  [Table C] Exchange J/D Sweep on RPD (D=-0.288 mT, th_D=70 deg, tau=1 us, g=0, S2=0.51):")
for J_val in [-0.288, -0.144, 0.0, +0.144, +0.288]:
    r = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)],
                                      D_mT=D_TRPD_MT, dip_axis=uD70, J_mT=J_val))[(1.0e6, 0.0)]
    N5_67 = I_REQ_5DEG / (COS2_67 * r["i_S51"])
    print(f"    J={J_val:+.3f} mT: dPhi={r['dphi']:.4f}, i(S51)={r['i_S51']:.2e}, N5(67)={N5_67:.2e}")

print("\n  [Table D] Nuclear-Spin Dilution (RPD D=-0.288 mT, th_D=70 deg, tau=1 us, g=0, S2=0.51):")
r_Z9 = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70))[(1.0e6, 0.0)]
r_Z18 = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (0, 0.5, A_H6_ISO), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70))[(1.0e6, 0.0)]
r_Z27 = pure_benchmarks["ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=0)"]
assert r_Z9["i_S51"] > r_Z18["i_S51"] > r_Z27["i_S51"]
for z_lbl, rz in [("Z=9  [FAD(N5)-Trp(N1)]", r_Z9),
                  ("Z=18 [FAD(N5,H6)-Trp(N1)]", r_Z18),
                  ("Z=27 [FAD(N5,N10)-Trp(N1)]", r_Z27)]:
    print(f"    {z_lbl:28s}: i(S51)={rz['i_S51']:.2e}, N5(67)={I_REQ_5DEG/(COS2_67*rz['i_S51']):.2e}")

print("\n  [Table D2] Lifetime Sweep on ErCry4a RPD (D=-0.288 mT, th_D=70 deg, S2=0.51) at g=0 vs g=1e6 s^-1:")
for tau_us, k_v in [(0.5, 2.0e6), (1.0, 1.0e6), (2.0, 5.0e5), (5.0, 2.0e5), (10.0, 1.0e5)]:
    r0 = res_RPD_all[(k_v, 0.0)]
    r1 = res_RPD_all[(k_v, 1.0e6)]
    print(f"    tau={tau_us:4.1f} us: g=0 -> i51={r0['i_S51']:.2e} (N5={I_REQ_5DEG/(COS2_67*r0['i_S51']):.2e}) | "
          f"g=1e6 -> i51={r1['i_S51']:.2e} (N5={I_REQ_5DEG/(COS2_67*r1['i_S51']):.2e})")
assert res_RPD_all[(1.0e5, 1.0e6)]["i_S51"] < 0.05 * res_RPD_all[(1.0e6, 1.0e6)]["i_S51"]

# 5D. Hore (Feb 2026) Hybrid on IDENTICAL ErCry4a RPD Hamiltonian across g_dep = 0, 1e6, 1e7:
#     Converged Theorem 2a spectral convolution (32x32 spherical grid, l_max=18) for S2=0 & S2=0.51,
#     plus converged 64-pt direct azimuthal quadrature for S2=1 constructive (z perp n)!
print("\n  [Table E] Hore (Feb 2026) Hybrid on Identical ErCry4a RPD (D=-0.288 mT, th=70, B_eq=2.5 mT -> B_pole=5.0 mT):")
xm16, wm16 = np.polynomial.legendre.leggauss(16)
pos_m16 = np.where(xm16 > 0)[0]
n_sph_h = 32
xs_h, ws_h = np.polynomial.legendre.leggauss(n_sph_h)
phs_h = np.linspace(0.0, 2.0 * np.pi, n_sph_h, endpoint=False)
ths_h = np.arccos(xs_h)
pos_h = np.where(xs_h > 0)[0]
YLM_H = _precompute_ylm_grid(range(0, 19, 2), ths_h, phs_h)
YLM_UX = {(l, m): Ylm(l, m, 0.5 * np.pi, 0.0) for l in range(0, 19, 2) for m in range(-l, l + 1)}

B_hyb_sph = np.array([[B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * np.sqrt(1.0 - xs_h[it]**2) * np.cos(p),
                       B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * np.sqrt(1.0 - xs_h[it]**2) * np.sin(p),
                       B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * xs_h[it]]
                      for idx in pos_m16 for it in pos_h for p in phs_h])
raw_hyb_sph = phi_S_symK_batch(sys_RPD_70_b, B_hyb_sph, k_list=(1.0e6,), g_deps=(0.0, 1.0e6, 1.0e7))

pm64 = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
B_hyb_p64 = []
for idx in pos_m16:
    cm = xm16[idx]
    sm = np.sqrt(1.0 - cm * cm)
    for pm in pm64:
        B_lab = B_eq0 * np.array([-sm * np.cos(pm), -sm * np.sin(pm), 2.0 * cm])
        B_hyb_p64.append([B_lab[2], B_lab[1], -B_lab[0]])
raw_hyb_p64 = phi_S_symK_batch(sys_RPD_70_b, np.array(B_hyb_p64), k_list=(1.0e6,), g_deps=(0.0, 1.0e6, 1.0e7))

# Cross-check Theorem 2a spectral S2=0.51 vs direct 3D Euler quadrature (16x16x16) at one cm point!
cm_chk = xm16[pos_m16[3]]
sm_chk = np.sqrt(1.0 - cm_chk * cm_chk)
B_mem_chk = B_eq0 * np.array([-sm_chk, 0.0, 2.0 * cm_chk])
xb16c, wb16c = np.polynomial.legendre.leggauss(16)
wt16c = np.exp(kap_51 * (xb16c**2 - 1.0)) * wb16c
wt16c /= np.sum(wt16c)
al16c = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
B_dir_chk = []
for cb in xb16c:
    sb = np.sqrt(max(0.0, 1.0 - cb * cb))
    Ry = np.array([[cb, 0.0, -sb], [0.0, 1.0, 0.0], [sb, 0.0, cb]])
    for al in al16c:
        ca, sa = np.cos(al), np.sin(al)
        b2 = Ry @ np.array([B_mem_chk[0] * ca, -B_mem_chk[0] * sa, B_mem_chk[2]])
        for gm in al16c:
            cg, sg = np.cos(gm), np.sin(gm)
            b3 = np.array([b2[0] * cg + b2[1] * sg, -b2[0] * sg + b2[1] * cg, b2[2]])
            B_dir_chk.append([b3[2], b3[1], -b3[0]])
vals_dir_chk = phi_S_symK_batch(sys_RPD_70_b, np.array(B_dir_chk), (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(16, 16, 16)
psi51_dir_chk = float(np.sum(wt16c * np.mean(vals_dir_chk, axis=(1, 2))))

hyb_rel_ratios = {}
for g_dep, pure_key in [
    (0.0, "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=0)"),
    (1.0e6, "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=1e6)"),
    (1.0e7, "ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=1e7)"),
]:
    vals_g = raw_hyb_sph[(1.0e6, g_dep)].reshape(len(pos_m16), len(pos_h), n_sph_h)
    psi_i = np.zeros_like(xm16)
    psi_51 = np.zeros_like(xm16)
    for k_i, idx in enumerate(pos_m16):
        cm = xm16[idx]
        cos_thB = 2.0 * cm / np.sqrt(1.0 + 3.0 * cm * cm)
        Pgrid = np.zeros((n_sph_h, n_sph_h))
        for ki_t, it in enumerate(pos_h):
            Pgrid[it, :] = vals_g[k_i, ki_t, :]
            Pgrid[n_sph_h - 1 - it, :] = np.roll(vals_g[k_i, ki_t, :], n_sph_h // 2)
        v_iso = 0.0
        v_51 = 0.0
        for l in range(0, 19, 2):
            atilde = sum(float(np.real(
                np.sum(ws_h[:, None] * Pgrid * np.conj(YLM_H[(l, m)])) * (2.0 * np.pi / n_sph_h) * YLM_UX[(l, m)]
            )) for m in range(-l, l + 1))
            if l == 0:
                v_iso = atilde
            v_51 += Sl_51[l] * atilde * float(special.eval_legendre(l, cos_thB))
        psi_i[idx] = psi_i[15 - idx] = v_iso
        psi_51[idx] = psi_51[15 - idx] = v_51

    if g_dep == 0.0:
        err_hyb51_chk = abs(psi_51[pos_m16[3]] - psi51_dir_chk)
        print(f"    [Theorem 2a spectral (32x32) S2=0.51 vs direct 3D Euler (16x16x16) cross-check: |diff| = {err_hyb51_chk:.3e}]")
        assert err_hyb51_chk < 2e-4

    psi_p = np.zeros_like(xm16)
    vp_arr = raw_hyb_p64[(1.0e6, g_dep)].reshape(len(pos_m16), len(pm64))
    psi_p[pos_m16] = psi_p[15 - pos_m16] = np.mean(vp_arr, axis=1)

    P2_m16 = special.eval_legendre(2, xm16)
    a0_i, a2_i = 0.5 * float(np.sum(wm16 * psi_i)), 2.5 * float(np.sum(wm16 * psi_i * P2_m16))
    a0_51, a2_51 = 0.5 * float(np.sum(wm16 * psi_51)), 2.5 * float(np.sum(wm16 * psi_51 * P2_m16))
    a0_p, a2_p = 0.5 * float(np.sum(wm16 * psi_p)), 2.5 * float(np.sum(wm16 * psi_p * P2_m16))
    i_pure_RPD = pure_benchmarks[pure_key]["i_S51"]

    def solve_mcrit(a0_h, a2_h, target_i):
        def fn(m_f):
            xv = (m_f * 1e-15) * B0_EARTH / KT_BIRD
            L2 = lambda_bessel(2, xv)
            ih = 0.5 * (6.0 / 5.0) * ((L2 * a2_h) ** 2) / (a0_h * (1.0 - a0_h))
            return ih - target_i
        return float(brentq(fn, 1e-3, 5.0))

    mc_iso = solve_mcrit(a0_i, a2_i, i_pure_RPD)
    mc_51 = solve_mcrit(a0_51, a2_51, i_pure_RPD)
    mc_perp = solve_mcrit(a0_p, a2_p, i_pure_RPD)

    gain_51_vs_0 = ((a2_51**2) / (a0_51 * (1.0 - a0_51))) / ((a2_i**2) / (a0_i * (1.0 - a0_i)))
    gain_1_vs_0 = ((a2_p**2) / (a0_p * (1.0 - a0_p))) / ((a2_i**2) / (a0_i * (1.0 - a0_i)))

    hyb_rel_ratios[g_dep] = (a2_i, a2_51, a2_p, mc_iso, mc_51, mc_perp, gain_51_vs_0, gain_1_vs_0)
    print(f"    g_dep={g_dep:5.0e} s^-1: a2_MFE(S2=0)={a2_i:+.5f}, a2_MFE(S2=0.51 perp)={a2_51:+.5f} ({gain_51_vs_0:.2f}x Fisher), "
          f"a2_MFE(S2=1 perp)={a2_p:+.5f} ({gain_1_vs_0:.2f}x Fisher)")
    print(f"      m_crit vs pure RPD(S2=0.51): S2=0 -> {mc_iso:.3f} fAm2, S2=0.51 -> {mc_51:.3f} fAm2, S2=1 -> {mc_perp:.3f} fAm2")
    for m_f in [0.03, 0.10, 0.129, 0.25]:
        xv = (m_f * 1e-15) * B0_EARTH / KT_BIRD
        L2 = lambda_bessel(2, xv)
        i_iso = 0.5 * (6.0 / 5.0) * ((L2 * a2_i) ** 2) / (a0_i * (1.0 - a0_i))
        i_51h = 0.5 * (6.0 / 5.0) * ((L2 * a2_51) ** 2) / (a0_51 * (1.0 - a0_51))
        i_prp = 0.5 * (6.0 / 5.0) * ((L2 * a2_p) ** 2) / (a0_p * (1.0 - a0_p))
        N5_iso = I_REQ_5DEG / (COS2_67 * i_iso)
        N5_51h = I_REQ_5DEG / (COS2_67 * i_51h)
        N5_prp = I_REQ_5DEG / (COS2_67 * i_prp)
        N5_85_iso = I_REQ_5DEG / (COS2_85 * i_iso)
        N5_85_51h = I_REQ_5DEG / (COS2_85 * i_51h)
        T_iso = N5_iso / R_PHOTON_EYE
        T_51h = N5_51h / R_PHOTON_EYE
        print(f"      m={m_f:5.3f} fAm2 (L2={L2:.5f}): S2=0 i={i_iso:.2e} ({i_iso/i_pure_RPD:5.2f}x, N5(67)={N5_iso:.2e} [{T_iso:.2f}s], N5(85)={N5_85_iso:.2e}) | "
              f"S2=0.51 i={i_51h:.2e} ({i_51h/i_pure_RPD:5.2f}x, N5(67)={N5_51h:.2e} [{T_51h:.2f}s], N5(85)={N5_85_51h:.2e}) | "
              f"S2=1(perp) i={i_prp:.2e} ({i_prp/i_pure_RPD:5.2f}x, N5(67)={N5_prp:.2e})")

# Verify quadratic vs fourth-power relaxation resilience of hybrid vs pure RPD
drop_pure = pure_benchmarks["ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=0)"]["i_S51"] / pure_benchmarks["ErCry4a RPD (2.13nm, D=-0.288mT, th=70, g=1e7)"]["i_S51"]
drop_hyb_a2 = (hyb_rel_ratios[0.0][0] / hyb_rel_ratios[1.0e7][0]) ** 2
print(f"\n  Relaxation drop g=0 -> 1e7 s^-1: Pure RPD Fisher drop = {drop_pure:.1f}x vs Hybrid a2^2 drop = {drop_hyb_a2:.1f}x "
      f"(m_crit shrinks {hyb_rel_ratios[0.0][3]:.3f} -> {hyb_rel_ratios[1.0e7][3]:.3f} fAm2 for S2=0, "
      f"{hyb_rel_ratios[0.0][4]:.3f} -> {hyb_rel_ratios[1.0e7][4]:.3f} fAm2 for S2=0.51)")
assert drop_pure > 2.0 * drop_hyb_a2
assert hyb_rel_ratios[1.0e7][3] < hyb_rel_ratios[0.0][3]
assert hyb_rel_ratios[1.0e7][4] < hyb_rel_ratios[0.0][4]

elapsed = time.time() - T_START
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
print("=" * 80)
