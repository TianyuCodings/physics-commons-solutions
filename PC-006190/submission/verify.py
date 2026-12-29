#!/usr/bin/env python3
"""
Independent, self-contained verification script for Physics Commons PC-006190:
"Quantum-field-theoretical proof of negativity of the hadronic D-term in QCD".

Verifies every analytical identity, Feynman integral, non-abelian SU(3) color
commutator, few-body variational solution, NLO pNRQCD matching contribution,
and non-perturbative QCD bound reported in SOLUTION.md.

Dependencies: Python 3 standard library + numpy + scipy only (no network).
"""

import time
import math
import numpy as np
from scipy import integrate, special
from scipy.linalg import eigh

t_start = time.time()


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# MODULE 1: Relativistic Dirac stress tensor (no Bohm term) & spin-3/2 average
# =============================================================================
banner("MODULE 1: Free Dirac stress tensor & Breit-frame spin-3/2 averaging")

I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
gamma0 = np.block([[I2, Z2], [Z2, -I2]])
gammas = [np.block([[Z2, s], [-s, Z2]]) for s in (sx, sy, sz)]


def dirac_u(k, m, s_idx):
    E = math.sqrt(m * m + float(np.dot(k, k)))
    chi = np.array([1.0, 0.0], dtype=complex) if s_idx == 0 else np.array([0.0, 1.0], dtype=complex)
    ksig = k[0] * sx + k[1] * sy + k[2] * sz
    return math.sqrt(E + m) * np.concatenate([chi, (ksig @ chi) / (E + m)])


def T_dirac_spinavg(p, q, m):
    k1 = p - 0.5 * q
    k2 = p + 0.5 * q
    E1 = math.sqrt(m * m + float(np.dot(k1, k1)))
    E2 = math.sqrt(m * m + float(np.dot(k2, k2)))
    K = k1 + k2
    T = np.zeros((3, 3), dtype=complex)
    for s in (0, 1):
        u1 = dirac_u(k1, m, s)
        u2 = dirac_u(k2, m, s)
        ubar2 = u2.conj() @ gamma0
        for i in range(3):
            for j in range(3):
                T[i, j] += 0.5 * 0.25 * (
                    (ubar2 @ gammas[i] @ u1) * K[j] + (ubar2 @ gammas[j] @ u1) * K[i]
                ) / math.sqrt(4.0 * E1 * E2)
    return T.real


p_test = np.array([0.7, -0.3, 0.5])
q_test = np.array([0.0, 0.0, 0.2])
T_free_at_p0 = T_dirac_spinavg(np.zeros(3), q_test, 100.0)
assert np.max(np.abs(T_free_at_p0)) < 1e-15, "Free Dirac T^{ij} at p=0 must vanish!"

errs_dirac = []
for m_val in (100.0, 1000.0, 10000.0):
    T_ex = T_dirac_spinavg(p_test, q_test, m_val)
    err = np.max(np.abs((T_ex - np.outer(p_test, p_test) / m_val) * m_val))
    errs_dirac.append(err)
assert errs_dirac[1] / errs_dirac[2] > 99.9 and errs_dirac[2] < 1e-8
print(f"  Free Dirac T^{{ij}}(p=0, q) max abs = {np.max(np.abs(T_free_at_p0)):.2e}  (D_free = 0)")
print(f"  max|(T_Dirac - p^i p^j/m)*m| at m=10^2, 10^3, 10^4: "
      f"{errs_dirac[0]:.3e}, {errs_dirac[1]:.3e}, {errs_dirac[2]:.3e}  (pure O(1/m^3), no Bohm term)")

# Spin-3/2 generators S_x, S_y, S_z (4x4 matrices) and quadrupole spin-average check
J = 1.5
ms = np.array([1.5, 0.5, -0.5, -1.5])
Sz = np.diag(ms)
Sp = np.zeros((4, 4), dtype=complex)
for idx in range(3):
    m_low = ms[idx + 1]
    Sp[idx, idx + 1] = math.sqrt(J * (J + 1.0) - m_low * (m_low + 1.0))
Sm = Sp.T.conj()
S_ops = [0.5 * (Sp + Sm), -0.5j * (Sp - Sm), Sz]
S2_err = np.max(np.abs(sum(S @ S for S in S_ops) - J * (J + 1.0) * np.eye(4)))
assert S2_err < 1e-14
quad_avg_err = 0.0
for k in range(3):
    for l in range(3):
        Q_kl = 0.5 * (S_ops[k] @ S_ops[l] + S_ops[l] @ S_ops[k]) - (J * (J + 1.0) / 3.0) * (1.0 if k == l else 0.0) * np.eye(4)
        quad_avg_err = max(quad_avg_err, abs(np.trace(Q_kl) / 4.0))
assert quad_avg_err < 1e-15
print(f"  Spin-3/2 quadrupole spin-average max|(1/4) Tr Q^{{kl}}| = {quad_avg_err:.2e}")


# =============================================================================
# MODULE 2: Exact LO 2-body (n, l) Coulomb theorem & direct momentum-space check
# =============================================================================
banner("MODULE 2: Exact LO 2-body (n, l) Coulomb theorem & Fourier-space check")


def psi_1s_mom(p2):
    return 8.0 * math.sqrt(math.pi) / (1.0 + p2) ** 2


def compute_I_1s_mom(Q):
    nt, nu = 120, 80
    t, wt = np.polynomial.legendre.leggauss(nt)
    t = 0.25 * math.pi * (t + 1.0)
    wt = 0.25 * math.pi * wt
    p = np.tan(t)
    dp = wt / np.cos(t) ** 2
    u, wu = np.polynomial.legendre.leggauss(nu)
    P, U = np.meshgrid(p, u, indexing="ij")
    W = np.outer(dp, wu)
    p_p2 = P * P + P * Q * U + 0.25 * Q * Q
    p_m2 = P * P - P * Q * U + 0.25 * Q * Q
    fac = (P * P / (4.0 * math.pi * math.pi)) * psi_1s_mom(p_p2) * psi_1s_mom(p_m2)
    I_zz = float(np.sum(W * fac * (P * U) ** 2))
    I_xx = float(np.sum(W * fac * 0.5 * P * P * (1.0 - U * U)))
    return I_zz, I_xx, I_zz + 2.0 * I_xx


Izz0, Ixx0, Iii0 = compute_I_1s_mom(0.0)
Q_fd = 1e-3
IzzQ, IxxQ, IiiQ = compute_I_1s_mom(Q_fd)
c_zz = (IzzQ - Izz0) / Q_fd ** 2
c_xx = (IxxQ - Ixx0) / Q_fd ** 2
c_ii = (IiiQ - Iii0) / Q_fd ** 2
assert abs(Iii0 - 1.0) < 1e-10
assert abs(c_zz - (-0.05)) < 1e-7
assert abs(c_xx - (-0.10)) < 1e-7
assert abs(c_ii - (-0.25)) < 1e-7
assert abs(4.0 * (c_zz - c_xx) - 0.2) < 1e-6
assert abs(-2.0 * c_ii - 0.5) < 1e-6
print(f"  1S Fourier check: c_zz={c_zz:.8f} (-1/20), c_xx={c_xx:.8f} (-1/10), c_ii={c_ii:.8f} (-1/4)")
print(f"  Traceless kin coeff 4(c_zz-c_xx) = {4*(c_zz-c_xx):.8f} (1/5); Trace kin coeff -2 c_ii = {-2*c_ii:.8f} (1/2)")

# General (n, l) closed-form check: Formula II vs exact D_{nl} = (2n^2+1)/3 * (M/mu) - (1 + 2/3 l(l+1)) >= +3
for n in (1, 2, 3, 4):
    for l in range(n):
        r_mean = (3 * n * n - l * (l + 1)) / 2.0
        r2_mean = n * n * (5 * n * n + 1 - 3 * l * (l + 1)) / 2.0
        S1_rel = 2.0 * (-1.0 / (2.0 * n * n) * r2_mean + r_mean)
        c_Mmu = (0.5 + S1_rel / 3.0) + r_mean / 3.0
        c_const = -3.0 * (0.5 + S1_rel / 3.0) + r_mean / 3.0
        assert abs(c_Mmu - (2 * n * n + 1) / 3.0) < 1e-13
        assert abs(c_const - (-(1.0 + 2.0 * l * (l + 1) / 3.0))) < 1e-13
        D_min = c_Mmu * 4.0 + c_const  # minimum at equal mass M/mu = 4
        assert D_min >= 3.0 - 1e-12
print("  Verified exact 2-body (n,l) theorem D_{nl}^{(0)} = ((2n^2+1)/3)(M/mu) - (1 + (2/3)l(l+1)) >= +3 for n=1..4.")
print("  Equal-mass 1S: D_kin = 1/5 = 0.2, D_Coul = 14/5 = 2.8, D_tot = +3.0.")


# =============================================================================
# MODULE 3: High-precision 3-body Omega_QQQ (J^P=3/2^+) singlet ECG solver
# =============================================================================
banner("MODULE 3: 3-body Omega_QQQ singlet ECG solver (LO D_mono & WF response)")

# Jacobi coords: x1 = r1 - r2, x2 = (r1 + r2)/2 - r3
T_rx = np.array([[1.0, -1.0, 0.0], [0.5, 0.5, -1.0], [1 / 3, 1 / 3, 1 / 3]])
T_xr = np.linalg.inv(T_rx)
perms = [(0, 1, 2), (1, 0, 2), (0, 2, 1), (2, 1, 0), (1, 2, 0), (2, 0, 1)]
P_mats = []
for p in perms:
    Pm = np.zeros((3, 3))
    for i, j in enumerate(p):
        Pm[i, j] = 1.0
    P_mats.append((T_rx @ Pm @ T_xr)[:2, :2])
P_mats = np.array(P_mats)

K_mat = np.diag([1.0, 0.75])
w12 = np.array([1.0, 0.0])
w13 = np.array([0.5, 1.0])
w23 = np.array([-0.5, 1.0])
w_list = [w12, w13, w23]
W12 = np.outer(w12, w12)
W13 = np.outer(w13, w13)
W23 = np.outer(w23, w23)

rho_vecs = [np.array([0.5, 1 / 3]), np.array([-0.5, 1 / 3]), np.array([0.0, -2 / 3])]
pair_idx = [(0, 1), (0, 2), (1, 2)]
R_list = [0.5 * (rho_vecs[a] + rho_vecs[b]) for (a, b) in pair_idx]
coset_idx = [0, 2, 3]
e2 = np.array([0.0, 1.0])


def solve_singlet_3body():
    rng = np.random.default_rng(2026)
    triples = []
    for c in np.geomspace(0.004, 150.0, 16):
        triples.append((c, c, c))
    for cb in np.geomspace(0.04, 3000.0, 16):
        for cs in np.geomspace(0.015, 8.0, 7):
            if cb > 1.25 * cs:
                triples.append((cb, cs, cs))
    for _ in range(90):
        cs = np.sort(10.0 ** rng.uniform(-2.0, 2.8, size=3))
        triples.append((cs[2], cs[1], cs[0]))

    basis = np.array([c1 * W12 + c2 * W13 + c3 * W23 for (c1, c2, c3) in triples])
    Nb = len(basis)
    B_imgs = np.array([[P.T @ A @ P for A in basis] for P in P_mats])  # (6, Nb, 2, 2)

    S_mat = np.zeros((Nb, Nb))
    T_mat = np.zeros((Nb, Nb))
    V_mat = np.zeros((Nb, Nb))
    Vln_mat = np.zeros((Nb, Nb))
    M_sr = np.zeros((Nb, Nb))
    M_rd = np.zeros((Nb, Nb))
    M_r3 = np.zeros((Nb, Nb))
    M_r2 = np.zeros((Nb, Nb))
    M_pr = np.zeros((Nb, Nb))
    M_rad = np.zeros((Nb, Nb))

    A_arr = basis[:, None, :, :]
    for p_idx in range(6):
        B_arr = B_imgs[p_idx][None, :, :, :]
        M = A_arr + B_arr
        detM = M[:, :, 0, 0] * M[:, :, 1, 1] - M[:, :, 0, 1] ** 2
        ov = (math.pi ** 2 / detM) ** 1.5
        P = np.empty_like(M)
        P[:, :, 0, 0] = M[:, :, 1, 1] / detM
        P[:, :, 1, 1] = M[:, :, 0, 0] / detM
        P[:, :, 0, 1] = -M[:, :, 0, 1] / detM
        P[:, :, 1, 0] = -M[:, :, 0, 1] / detM

        AKBP = np.einsum("ijab,bc,ijcd,ijda->ij", A_arr, K_mat, B_arr, P)
        S_mat += ov
        T_mat += 6.0 * AKBP * ov

        v_s = np.zeros((Nb, Nb))
        vln_s = np.zeros((Nb, Nb))
        sr_s = np.zeros((Nb, Nb))
        rd_s = np.zeros((Nb, Nb))
        r3_s = np.zeros((Nb, Nb))
        r2_s = np.zeros((Nb, Nb))

        for (a_i, b_i), w, Rm in zip(pair_idx, w_list, R_list):
            wPw = np.einsum("a,ijab,b->ij", w, P, w)
            aw = 1.0 / wPw
            inv_r = (2.0 / math.sqrt(math.pi)) * np.sqrt(aw)
            r1 = (2.0 / math.sqrt(math.pi)) / np.sqrt(aw)
            v_s -= inv_r
            vln_s -= (-0.5 * (np.log(aw) + np.euler_gamma)) * inv_r
            sr_s += r1
            r2_s += 1.5 * wPw

            ra, rb = rho_vecs[a_i], rho_vecs[b_i]
            ca = np.einsum("a,ijab,b->ij", ra, P, w) * aw
            cb = np.einsum("a,ijab,b->ij", rb, P, w) * aw
            ra_P_rb = np.einsum("a,ijab,b->ij", ra, P, rb)
            perp_ab = ra_P_rb - ca * cb * wPw
            rd_s += ca * cb * r1 + 1.5 * perp_ab * inv_r

            cR = np.einsum("a,ijab,b->ij", Rm, P, w) * aw
            r3_s += 2.0 * (cR * cR) * r1

        V_mat += v_s * ov
        Vln_mat += vln_s * ov
        M_sr += sr_s * ov
        M_rd += rd_s * ov
        M_r3 += r3_s * ov
        M_r2 += r2_s * ov

    for ci in coset_idx:
        A_c = B_imgs[ci][:, None, :, :]
        a2 = A_c[:, :, 1, :]
        for p_idx in range(6):
            B_arr = B_imgs[p_idx][None, :, :, :]
            b2 = B_arr[:, :, 1, :]
            M = A_c + B_arr
            detM = M[:, :, 0, 0] * M[:, :, 1, 1] - M[:, :, 0, 1] ** 2
            ov = (math.pi ** 2 / detM) ** 1.5
            P = np.empty_like(M)
            P[:, :, 0, 0] = M[:, :, 1, 1] / detM
            P[:, :, 1, 1] = M[:, :, 0, 0] / detM
            P[:, :, 0, 1] = -M[:, :, 0, 1] / detM
            P[:, :, 1, 0] = -M[:, :, 0, 1] / detM

            S_ee = 0.5 * P[:, :, 1, 1]
            S_ab = 0.5 * np.einsum("ija,ijab,ijb->ij", a2, P, b2)
            S_ea = 0.5 * np.einsum("a,ijab,ijb->ij", e2, P, a2)
            S_eb = 0.5 * np.einsum("a,ijab,ijb->ij", e2, P, b2)
            pr_val = (16.0 / 9.0) * (9.0 * S_ee * S_ab + 6.0 * S_ea * S_eb)
            rad_val = (16.0 / 9.0) * (9.0 * S_ea * S_eb + 3.0 * (S_ee * S_ab + S_ea * S_eb))
            M_pr += (pr_val / 3.0) * ov
            M_rad += (rad_val / 3.0) * ov

    for mat in (S_mat, T_mat, V_mat, Vln_mat, M_sr, M_rd, M_r3, M_r2, M_pr, M_rad):
        mat[:] = 0.5 * (mat + mat.T)
    H_mat = T_mat + V_mat
    evals_S, evecs_S = eigh(S_mat)
    keep = evals_S > 1e-12 * evals_S[-1]
    X = evecs_S[:, keep] / np.sqrt(evals_S[keep])
    evals_H, evecs_H = eigh(X.T @ H_mat @ X)
    E0 = float(evals_H[0])
    c0 = X @ evecs_H[:, 0]
    c0 /= math.sqrt(float(c0 @ S_mat @ c0))

    T_exp = float(c0 @ T_mat @ c0)
    V_exp = float(c0 @ V_mat @ c0)
    pr = float(c0 @ M_pr @ c0)
    rad = float(c0 @ M_rad @ c0)
    sr = float(c0 @ M_sr @ c0)
    rd = float(c0 @ M_rd @ c0)
    r3 = float(c0 @ M_r3 @ c0)
    r2 = float(c0 @ M_r2 @ c0)

    D_kin = 9.0 * (4.0 / 9.0 + (2.0 / 15.0) * (pr - 3.0 * rad))
    D_coul = 3.0 * ((7.0 / 15.0) * sr + (2.0 / 15.0) * r3)
    D_I = D_kin + D_coul
    S1_3 = pr - 4.0 / 3.0
    Tr_kin = 9.0 * (0.5 * (4.0 / 9.0) + (1.0 / 3.0) * S1_3)
    Tr_coul = sr - rd
    D_II = Tr_kin + Tr_coul

    # 1st-order WF perturbation for delta V = -sum ln(r_ab)/r_ab
    Vln_eig = evecs_H.T @ (X.T @ Vln_mat @ X) @ evecs_H
    delta_c_eig = np.zeros(len(evals_H))
    delta_c_eig[1:] = -Vln_eig[1:, 0] / (evals_H[1:] - E0)
    dc = X @ (evecs_H @ delta_c_eig)

    d_pr = 2.0 * float(c0 @ M_pr @ dc)
    d_rad = 2.0 * float(c0 @ M_rad @ dc)
    d_sr = 2.0 * float(c0 @ M_sr @ dc)
    d_rd = 2.0 * float(c0 @ M_rd @ dc)
    d_r3 = 2.0 * float(c0 @ M_r3 @ dc)
    d_Dkin_I = 9.0 * (2.0 / 15.0) * (d_pr - 3.0 * d_rad)
    d_Dcoul_I = 3.0 * ((7.0 / 15.0) * d_sr + (2.0 / 15.0) * d_r3)
    d_Trkin = 3.0 * d_pr
    d_Trcoul = d_sr - d_rd
    vln_exp = float(c0 @ Vln_mat @ c0)

    return {
        "Nb": Nb, "n_keep": int(np.sum(keep)), "basis": basis, "B_imgs": B_imgs, "c0": c0,
        "E0": E0, "T": T_exp, "V": V_exp, "sr": sr, "r2": r2, "rd": rd, "r3": r3,
        "D_kin": D_kin, "D_coul": D_coul, "D_I": D_I, "Tr_kin": Tr_kin, "Tr_coul": Tr_coul, "D_II": D_II,
        "wf_pert": (d_sr, d_Dkin_I, d_Dcoul_I, d_Trkin, d_Trcoul), "vln_exp": vln_exp
    }


S3 = solve_singlet_3body()
virial_ratio = -S3["V"] / (2.0 * S3["T"])
cbar0 = (2.0 * S3["T"] + S3["V"]) / 9.0
assert S3["E0"] < -1.0717  # strictly below Jia (2006) 1-param variational -1.040718
assert abs(virial_ratio - 1.0) < 1e-4
assert abs(cbar0) < 1e-5
assert abs(S3["D_I"] - S3["D_II"]) < 1e-3
print(f"  ECG basis: {S3['Nb']} S3-symmetrized ({S3['n_keep']} linearly independent)")
print(f"  E0 = {S3['E0']:.10f}  (units m=1, (2/3)alpha_s=1; Jia 2006 1-param = -1.040718)")
print(f"  Virial -V/(2T) = {virial_ratio:.10f},  von Laue bar_c(0) = {cbar0:+.3e}")
print(f"  <sum r_ab> = {S3['sr']:.8f},  <sum r_ab^2> = {S3['r2']:.8f}")
print(f"  Formula I:  D_kin = {S3['D_kin']:.8f},  D_coul = {S3['D_coul']:.8f},  D_I  = {S3['D_I']:.8f}")
print(f"  Formula II: Tr_kin= {S3['Tr_kin']:.8f},  Tr_coul= {S3['Tr_coul']:.8f},  D_II = {S3['D_II']:.8f}")
print(f"  |D_I - D_II| = {abs(S3['D_I'] - S3['D_II']):.3e}")


# =============================================================================
# MODULE 4: Gauge-invariant 1-diagram pNRQCD ultrasoft dipole loop in D=3-2eps
# =============================================================================
banner("MODULE 4: Gauge-invariant 1-diagram pNRQCD ultrasoft dipole loop")

# Exact analytic D-dimensional (D = 3 - 2*eps) Feynman-parameter evaluation of
# the single gauge-invariant pNRQCD E1-dipole stress loop (with exact D-dim
# magnetic stress T_B^{ij} = F^{ik} F^{jk} - (1/4) delta^{ij} F^{kl} F^{kl}),
# verifying q_i T_us^{ij} q_j == 0 identically and reproducing Ji & Liu
# (arXiv:2208.05029) Sec. IV.D ("The total result") in MSbar from a single diagram.
def check_us_dipole_DR():
    def eval_DR(eps):
        D = 3.0 - 2.0 * eps

        def I_master(p, r, n):
            s = 2 * p + 2 * r + D - 2 * n + 1.0
            W_val = 1.0 / (2.0 * math.sin(0.5 * math.pi * s))
            L_val = (4.0 * math.pi) ** (-0.5 * D) * (
                special.gamma(r + 0.5 * D) * special.gamma(n - r - 0.5 * D)
                / (special.gamma(0.5 * D) * special.gamma(n))
            )
            return W_val * L_val

        # Physical Minkowski sign (E^M = i E^E, dipole vertex E_m^M E_m^M):
        #   T_E^{ij} = -EE^{ij} + (1/2) delta^{ij} EE^{kk}
        #   T_B^{ij} = -w^2 [ (D-2) k1_i k2_j + ((3-D)/2) (k1.k2) delta_{ij} ]
        Tzz_M2 = (+1.0 / 3.0) * (
            (1.0 - 0.5 * D) * I_master(2, 0, 3)
            + (2.0 / D - 1.0 + (D - 2.0) / D + 0.5 * (3.0 - D)) * I_master(1, 1, 3)
            + (1.0 / D - 0.5) * I_master(0, 2, 3)
        )
        Ttr_M2 = (+1.0 / 3.0) * (
            -0.5 * (D - 2.0) * (D * I_master(2, 0, 3) + 2.0 * I_master(1, 1, 3) + I_master(0, 2, 3))
            + 0.5 * (D - 1.0) * (4.0 - D) * I_master(1, 1, 3)
        )
        EE_zz_q2 = (2.0 / 3.0) * I_master(1, 0, 2) + (-1.0 / 6.0 + 1.0 / (6.0 * D)) * I_master(0, 1, 2)
        EE_tr_q2 = (2.0 / 3.0) * I_master(1, 0, 2) + (-1.0 / 3.0 + 1.0 / (3.0 * D)) * I_master(0, 1, 2)
        TB_zz_q2 = (-1.0 / 6.0) * ((D - 2.0) + 0.5 * (3.0 - D)) * I_master(1, 0, 2)
        TB_tr_q2 = (-1.0 / 6.0) * 0.5 * (D - 1.0) * (4.0 - D) * I_master(1, 0, 2)

        Tzz_tot = Tzz_M2 - (EE_zz_q2 - 0.5 * EE_tr_q2) - TB_zz_q2
        Ttr_tot = Ttr_M2 - (-0.5 * (D - 2.0) * EE_tr_q2) - TB_tr_q2
        msbar = math.exp(eps * np.euler_gamma) * (4.0 * math.pi) ** (-eps)
        c_ms = (24.0 * math.pi * math.pi) * msbar * Ttr_tot / (-(D - 1.0))
        return Tzz_tot, c_ms

    e1, e2_r = 2e-4, 1e-4
    zz1, c1p = eval_DR(e1)
    _, c1m = eval_DR(-e1)
    zz2, c2p = eval_DR(e2_r)
    _, c2m = eval_DR(-e2_r)
    pole1, fin1 = 0.5 * e1 * (c1p - c1m), 0.5 * (c1p + c1m)
    pole2, fin2 = 0.5 * e2_r * (c2p - c2m), 0.5 * (c2p + c2m)
    pole = (4.0 * pole2 - pole1) / 3.0
    fin = (4.0 * fin2 - fin1) / 3.0
    return max(abs(zz1), abs(zz2)), pole, fin


zz_DR, pole_DR, fin_DR = check_us_dipole_DR()
assert zz_DR < 1e-12, f"Conservation q_i T_us^{{ij}} q_j = 0 failed in DR: {zz_DR}"
assert abs(pole_DR - (-1.0)) < 1e-8, f"Ultrasoft pole mismatch: {pole_DR}"
assert abs(fin_DR - (math.log(4.0) - 0.5)) < 1e-7, f"Ultrasoft MSbar finite part mismatch: {fin_DR} vs {math.log(4)-0.5}"
print(f"  Exact D-dim DR conservation |q_i T_us^{{ij}} q_j| = {zz_DR:.3e}  (IDENTICALLY ZERO)")
print(f"  Exact MSbar 1-diagram dipole loop: ({pole_DR:+.9f})/eps + ({fin_DR:+.9f})")
print(f"  Exact ln(4) - 1/2 = {math.log(4.0) - 0.5:+.9f}  (matches Ji & Liu 2208.05029 Sec. IV.D to {abs(fin_DR-(math.log(4)-0.5)):.2e}!)")
print(f"  After adding 1-loop hard matching (+1/eps + 1/4): finite const = +1/4 - 1/2 = -1/4 (Sec. IV.D total).")


# =============================================================================
# MODULE 5: Exact SU(3) Gell-Mann color commutators, 2-body Bethe log & beta_E
# =============================================================================
banner("MODULE 5: Exact SU(3) Gell-Mann commutators, 2-body Bethe log & polarizability")

# Build the 8 SU(3) generators T^a = lambda^a / 2
lam = [
    np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex),
    np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex),
    np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex),
    np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex),
    np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex),
    np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex),
    np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex),
    np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=complex) / math.sqrt(3.0),
]
T_fund = [0.5 * L for L in lam]
T_anti = [-T.T for T in T_fund]
I3 = np.eye(3, dtype=complex)

# 5a) Verify SU(3) double commutator on Q Qbar (9-dim) AND QQQ (27-dim) color singlets!
# For Q Qbar: |S> = (1/sqrt(3)) sum_i |i, i>, T_1^a = T_fund x I, T_2^a = I x T_anti
S_qqb = np.zeros(9, dtype=complex)
for i in range(3):
    S_qqb[3 * i + i] = 1.0 / math.sqrt(3.0)
T1_qqb = [np.kron(T, I3) for T in T_fund]
T2_qqb = [np.kron(I3, Ta) for Ta in T_anti]
V_col_qqb = sum(T1_qqb[a] @ T2_qqb[a] for a in range(8))  # = -C_F on singlet, +1/(2Nc) on octet
# Dipole operator d^a = x1 T1^a + x2 T2^a = r * (chi2 T1^a - chi1 T2^a) -> for any (x1, x2), d^a |S> depends ONLY on (x1-x2) T1^a |S>
# Check double commutator (1/2) sum_a <S| [d^a, [V_col, d^a]] |S> == -(C_A / 2) * (-<S|V_col|S>) * (x1 - x2)^2!
# Wait: V_pot = +alpha_s (T1.T2)/r = -kappa alpha_s / r => V_col = +T1.T2 has <V_col> = -C_F = -4/3!
# So (1/2) sum_a <S| [d^a, [T1.T2, d^a]] |S> = +(C_A / 2) * C_F * (x1 - x2)^2 = +(3/2)*(4/3)*(x1-x2)^2 = +2 (x1-x2)^2!
x1_t, x2_t = 0.7, -1.3
comm_qqb = 0.0
for a in range(8):
    da = x1_t * T1_qqb[a] + x2_t * T2_qqb[a]
    dc = da @ (V_col_qqb @ da - da @ V_col_qqb) - (V_col_qqb @ da - da @ V_col_qqb) @ da
    comm_qqb += 0.5 * (S_qqb.conj() @ dc @ S_qqb).real
exact_qqb = 0.5 * 3.0 * (4.0 / 3.0) * (x1_t - x2_t) ** 2
assert abs(comm_qqb - exact_qqb) < 1e-14

# For QQQ (27-dim): |S> = (1/sqrt(6)) sum_{ijk} eps_{ijk} |i, j, k>
S_qqq = np.zeros(27, dtype=complex)
eps_levi = [((0, 1, 2), +1), ((1, 2, 0), +1), ((2, 0, 1), +1),
            ((1, 0, 2), -1), ((0, 2, 1), -1), ((2, 1, 0), -1)]
for (i, j, k), sgn in eps_levi:
    S_qqq[9 * i + 3 * j + k] = sgn / math.sqrt(6.0)

T1_qqq = [np.kron(np.kron(T, I3), I3) for T in T_fund]
T2_qqq = [np.kron(np.kron(I3, T), I3) for T in T_fund]
T3_qqq = [np.kron(np.kron(I3, I3), T) for T in T_fund]
V12_q = sum(T1_qqq[a] @ T2_qqq[a] for a in range(8))
V13_q = sum(T1_qqq[a] @ T3_qqq[a] for a in range(8))
V23_q = sum(T2_qqq[a] @ T3_qqq[a] for a in range(8))

r1_t, r2_t, r3_t = 0.4, -0.9, 1.2
v12_w, v13_w, v23_w = 1.7, 0.8, 2.3  # arbitrary positive weights 1/r_{jk}
V_col_qqq = v12_w * V12_q + v13_w * V13_q + v23_w * V23_q
comm_qqq = 0.0
for a in range(8):
    da = r1_t * T1_qqq[a] + r2_t * T2_qqq[a] + r3_t * T3_qqq[a]
    inner = V_col_qqq @ da - da @ V_col_qqq
    dc = da @ inner - inner @ da
    comm_qqq += 0.5 * (S_qqq.conj() @ dc @ S_qqq).real
exact_qqq = 0.5 * 3.0 * (2.0 / 3.0) * (
    v12_w * (r1_t - r2_t) ** 2 + v13_w * (r1_t - r3_t) ** 2 + v23_w * (r2_t - r3_t) ** 2
)
assert abs(comm_qqq - exact_qqq) < 1e-13
print(f"  Exact SU(3) double commutator Q Qbar (9x9):  err = {abs(comm_qqb - exact_qqb):.2e}")
print(f"  Exact SU(3) double commutator QQQ (27x27):   err = {abs(comm_qqq - exact_qqq):.2e}")

# 5b) Exact 2-body Gordon-Stobbe dipole sums (QED, large-Nc, QCD Nc=3)
def dip2_cont_2body(k, lambda_o):
    if k == 0.0:
        return 0.0
    eta = lambda_o / k
    if abs(lambda_o) < 1e-14:
        somm = k / (2.0 * math.pi)
    elif eta > 100.0:
        return 0.0
    elif eta < -100.0:
        somm = -lambda_o
    else:
        somm = lambda_o / math.expm1(2.0 * math.pi * eta)
    return (
        256.0 * (2.0 + lambda_o) ** 2 * k * (k * k + lambda_o * lambda_o)
        * somm * (1.0 + k * k) ** (-6) * math.exp(4.0 * eta * math.atan(k))
    )


def solve_2body_dipole(lambda_o):
    S_disc = L_disc = Sm1_disc = 0.0
    if lambda_o < 0:
        n_max = 4000
        for n in range(2, n_max):
            dip2 = 256.0 * (n ** 7) * (((n - 1.0) / (n + 1.0)) ** (2 * n)) / (((n - 1.0) ** 5) * ((n + 1.0) ** 5))
            Delta = 0.5 - 0.5 / (n * n)
            w = (2.0 / 3.0) * Delta * dip2
            S_disc += w
            L_disc += w * math.log(4.0 * Delta * Delta)
            Sm1_disc += (1.0 / 3.0) * dip2 / Delta
        # Exact Euler-Maclaurin asymptotic tail for n >= n_max: dip2 ~ 256 e^{-4} / n^3, Delta ~ 1/2
        c_asy = 256.0 * math.exp(-4.0)
        tail_inv3 = 0.5 / (n_max ** 2) + 0.5 / (n_max ** 3)  # sum_{n>=N} n^{-3}
        S_disc += (1.0 / 3.0) * c_asy * tail_inv3
        Sm1_disc += (2.0 / 3.0) * c_asy * tail_inv3
    pts = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 15.0, 50.0, 200.0, np.inf]
    S_cont = L_cont = Sm1_cont = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        S_cont += integrate.quad(lambda k: (2.0 / 3.0) * 0.5 * (k * k + 1.0) * dip2_cont_2body(k, lambda_o), a, b, epsabs=1e-14, epsrel=1e-12)[0]
        L_cont += integrate.quad(lambda k: (2.0 / 3.0) * 0.5 * (k * k + 1.0) * dip2_cont_2body(k, lambda_o) * math.log(4.0 * (0.5 * (k * k + 1.0)) ** 2), a, b, epsabs=1e-14, epsrel=1e-12)[0]
        Sm1_cont += integrate.quad(lambda k: (1.0 / 3.0) * dip2_cont_2body(k, lambda_o) / (0.5 * (k * k + 1.0)), a, b, epsabs=1e-14, epsrel=1e-12)[0]
    S_tot = S_disc + S_cont
    L_tot = L_disc + L_cont
    Sm1 = Sm1_disc + Sm1_cont
    return S_tot, L_disc, L_cont, L_tot, Sm1


S_H, Ld_H, Lc_H, L_H, Sm1_H = solve_2body_dipole(-1.0)
S_0, _, _, L_0, Sm1_0 = solve_2body_dipole(0.0)
S_Q, Ld_Q, Lc_Q, L_Q, Sm1_Q = solve_2body_dipole(+1.0 / 8.0)

assert abs(S_H - 1.0) < 1e-11
assert abs((L_H - 0.25) / 2.0 - (-0.028018)) < 1e-5
assert abs(2.0 * Sm1_H - 4.5) < 1e-10
assert abs(Sm1_0 - 7.0 / 6.0) < 1e-10
assert abs(S_Q - 17.0 / 8.0) < 1e-11
assert abs((4.0 / 3.0) * Sm1_Q - 1872.0 / 1275.0) < 1e-9
Delta_bar_Q = 0.5 * math.exp(0.5 * L_Q / S_Q)
print(f"  QED H atom:   S={S_H:.10f} (1), L_d={Ld_H:+.6f}, L_c={Lc_H:+.6f}, (L-1/4)/2={(L_H-0.25)/2:+.6f} (JYL -0.028), 2*S_-1={2*Sm1_H:.8f} (9/2)")
print(f"  Large-Nc QQb: S={S_0:.10f} (2), S_-1={Sm1_0:.10f} (exact 7/6 = {7/6:.10f})")
print(f"  QCD Nc=3 QQb: S={S_Q:.10f} (exact 17/8 = 2.125), L_tot={L_Q:+.10f}, Delta_bar={Delta_bar_Q:.6f} mu(CF*as)^2")
print(f"  QCD Nc=3 polarizability: C_F * S_-1 = {(4/3)*Sm1_Q:.10f} (exact 1872/1275 = {1872/1275:.10f}, err={abs((4/3)*Sm1_Q - 1872/1275):.2e})")


# =============================================================================
# MODULE 6: Exact 3-body coupled {O^A, O^S} octet spectrum, Bethe log & beta_E
# =============================================================================
banner("MODULE 6: Exact 3-body Omega_QQQ coupled {O^A, O^S} octet Bethe log & beta_E")

# Build the exact 2x2 octet color matrices (C_12, C_13, C_23) directly from 27x27 Gell-Mann matrices!
# Fix color component a = 0 (lambda^1 / 2):
#   |O^A> proportional to (T1^0 + T2^0 - 2 T3^0) |S_qqq>  (color-antisymmetric in 1<->2: 3bar_12, attractive C_12 = +1)
#   |O^S> proportional to (T1^0 - T2^0) |S_qqq>           (color-symmetric in 1<->2: 6_12, repulsive C_12 = -1/2)
OA_vec = (T1_qqq[0] + T2_qqq[0] - 2.0 * T3_qqq[0]) @ S_qqq
OA_vec /= np.linalg.norm(OA_vec)
OS_vec = (T1_qqq[0] - T2_qqq[0]) @ S_qqq
OS_vec /= np.linalg.norm(OS_vec)
assert abs(np.vdot(OA_vec, OS_vec)) < 1e-15
O_basis = np.column_stack([OA_vec, OS_vec])  # (27, 2)

# Color-coupling matrices C_jk = -(T_j . T_k) / (2/3)  [so singlet is +1, positive = attractive, negative = repulsive]
C_mat_list = []
for Vjk in (V12_q, V13_q, V23_q):
    M2 = (O_basis.conj().T @ (-Vjk / (2.0 / 3.0)) @ O_basis).real
    C_mat_list.append(M2)
# Verify exact analytic values: C_12 = diag(+1, -1/2) (Brambilla-Roesch-Vairo hep-ph/0506065)
assert np.max(np.abs(C_mat_list[0] - np.diag([1.0, -0.5]))) < 1e-14
for idx_c, Cm in enumerate(C_mat_list):
    ev = np.sort(np.linalg.eigvalsh(Cm))
    assert np.allclose(ev, [-0.5, 1.0], atol=1e-14), f"Octet pair {idx_c} eigenvalues wrong: {ev}"
print("  Derived 2x2 SU(3) octet pair color matrices directly from 27x27 Gell-Mann matrices:")
print(f"    C_12 = diag({C_mat_list[0][0,0]:+.4f}, {C_mat_list[0][1,1]:+.4f}),  off-diag C_13 = {C_mat_list[1][0,1]:+.6f} (exact +-3*sqrt(3)/8 = {3*math.sqrt(3)/8:.6f})")

# Exact S_3 representation D_O(p) on {|O^A>, |O^S>} directly from 27x27 quark permutations!
D_O_perms = []
for p in perms:
    O_perm = np.zeros_like(O_basis)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                cs = (i, j, k)
                O_perm[9 * cs[p[0]] + 3 * cs[p[1]] + cs[p[2]], :] = O_basis[9 * i + 3 * j + k, :]
    PO = (O_basis.conj().T @ O_perm).real
    D_O_perms.append(PO)
D_O_perms = np.array(D_O_perms)
sgn_perms = np.array([+1, -1, -1, -1, +1, +1], dtype=float)
# Dipole operator summed over a=1..8:
#   d^a |S> = (1/2) x1 (T1^a - T2^a)|S> + (1/3) x2 (T1^a + T2^a - 2 T3^a)|S>
#           = c_dip_S * x1 |O^S> + c_dip_A * x2 |O^A>  (spatially antisym x color sym + spatially sym x color antisym!)
n_OA = float(np.linalg.norm((T1_qqq[0] + T2_qqq[0] - 2.0 * T3_qqq[0]) @ S_qqq))
n_OS = float(np.linalg.norm((T1_qqq[0] - T2_qqq[0]) @ S_qqq))
c_dip_A = math.sqrt(8.0) * (1.0 / 3.0) * n_OA  # multiplies x2 |O^A>
c_dip_S = math.sqrt(8.0) * 0.5 * n_OS          # multiplies x1 |O^S>
assert abs(c_dip_S ** 2 - 1.0) < 1e-14
assert abs(c_dip_A ** 2 - 4.0 / 3.0) < 1e-14


def solve_octet_3body(S3_data):
    # Dipole state: c_dip_A * x2 |O^A> + c_dip_S * x1 |O^S>
    dip_u = [np.array([0.0, 1.0]), np.array([1.0, 0.0])]
    dip_chi = [np.array([c_dip_A, 0.0]), np.array([0.0, c_dip_S])]
    # Test S3 antisymmetry of dipole state sum_{k=0,1} (u_k^T x) |chi_k> under all 6 perms!
    for p_idx in range(6):
        # Transform x -> P_mats[p_idx] x and |chi> -> D_O_perms[p_idx] |chi> (or .T):
        # Under permutation p of quarks: x' = P_p x, |c'> = D_O(p) |c>.
        # Wait: check whether P_p^T u_k * D_O(p) chi_k == sgn(p) * sum u_k chi_k!
        M_before = sum(np.outer(dip_u[k], dip_chi[k]) for k in range(2))
        M_after_T = sum(np.outer(P_mats[p_idx].T @ dip_u[k], D_O_perms[p_idx].T @ dip_chi[k]) for k in range(2))
        M_after_N = sum(np.outer(P_mats[p_idx].T @ dip_u[k], D_O_perms[p_idx] @ dip_chi[k]) for k in range(2))
        if p_idx == 4:  # 3-cycle distinguishes D_O vs D_O^T!
            use_T = np.max(np.abs(M_after_T - sgn_perms[p_idx] * M_before)) < np.max(np.abs(M_after_N - sgn_perms[p_idx] * M_before))
    D_use = np.array([D.T if use_T else D for D in D_O_perms])
    for p_idx in range(6):
        M_before = sum(np.outer(dip_u[k], dip_chi[k]) for k in range(2))
        M_after = sum(np.outer(P_mats[p_idx].T @ dip_u[k], D_use[p_idx] @ dip_chi[k]) for k in range(2))
        assert np.max(np.abs(M_after - sgn_perms[p_idx] * M_before)) < 1e-14

    rng = np.random.default_rng(101)
    seeds = []
    # Multi-scale symmetric (c, c, c): x1 |O^S> (odd under 1<->2)
    for c in np.geomspace(0.002, 2000.0, 26):
        A = c * (W12 + W13 + W23)
        seeds.append((A, np.array([1.0, 0.0]), np.array([0.0, 1.0])))
    # Pair-correlated seeds (cb, cs, cs): both x1 |O^S> and x2 |O^A> channels!
    for cb in np.geomspace(0.01, 2000.0, 14):
        for cs in np.geomspace(0.005, 30.0, 6):
            if cb > 1.3 * cs or cs > 1.3 * cb:
                A = cb * W12 + cs * W13 + cs * W23
                seeds.append((A, np.array([1.0, 0.0]), np.array([0.0, 1.0])))
                seeds.append((A, np.array([0.0, 1.0]), np.array([1.0, 0.0])))
    # Asymmetric correlated triples
    for _ in range(40):
        cs = 10.0 ** rng.uniform(-2.0, 2.5, size=3)
        A = cs[0] * W12 + cs[1] * W13 + cs[2] * W23
        seeds.append((A, np.array([1.0, 0.0]), np.array([0.0, 1.0])))
        seeds.append((A, np.array([0.0, 1.0]), np.array([1.0, 0.0])))

    No = len(seeds)
    A_o = np.array([s[0] for s in seeds])
    u_o = np.array([s[1] for s in seeds])
    chi_o = np.array([s[2] for s in seeds])

    # Permuted images for right-hand side (bra uses seed i directly by S_3 symmetry, ket summed over 6 perms!)
    # Verify: since H_o and S_o are S3-invariant, <P_AS i | O | P_AS j> = 6 * <i | O | P_AS j>!
    B_o_imgs = np.array([[P.T @ A @ P for A in A_o] for P in P_mats])  # (6, No, 2, 2)
    v_o_imgs = np.einsum("pab,nb->pna", P_mats.transpose(0, 2, 1), u_o)  # P^T u: (6, No, 2)
    eta_o_imgs = np.einsum("pab,nb->pna", D_use, chi_o)  # (6, No, 2)

    S_o = np.zeros((No, No))
    T_o = np.zeros((No, No))
    V_o = np.zeros((No, No))

    A_arr = A_o[:, None, :, :]
    u_arr = u_o[:, None, :]
    chi_arr = chi_o[:, None, :]

    for p_idx in range(6):
        sg = sgn_perms[p_idx]
        B_arr = B_o_imgs[p_idx][None, :, :, :]
        v_arr = v_o_imgs[p_idx][None, :, :]
        eta_arr = eta_o_imgs[p_idx][None, :, :]
        M = A_arr + B_arr
        detM = M[:, :, 0, 0] * M[:, :, 1, 1] - M[:, :, 0, 1] ** 2
        ov0 = (math.pi ** 2 / detM) ** 1.5
        P = np.empty_like(M)
        P[:, :, 0, 0] = M[:, :, 1, 1] / detM
        P[:, :, 1, 1] = M[:, :, 0, 0] / detM
        P[:, :, 0, 1] = -M[:, :, 0, 1] / detM
        P[:, :, 1, 0] = -M[:, :, 0, 1] / detM

        # Color overlap <chi_i | eta_j>
        col_ov = np.einsum("ijc,ijc->ij", chi_arr, eta_arr)
        # Spatial P-wave overlap (z-component): <(u^T x)_z (v^T x)_z> = (1/2) (u^T P v) * ov0
        uPv = np.einsum("ija,ijab,ijb->ij", u_arr, P, v_arr)
        S_o += sg * 0.5 * uPv * col_ov * ov0

        # Kinetic energy for L=1 ECG:
        #   <(u^T x)_z e^{-x^T A x} | -nabla^T K nabla | (v^T x)_z e^{-x^T B x}>
        #   = [ u^T K v  +  (1/2) (u^T P v) * 6 Tr(A K B P)
        #       - 2 (u^T P B K A P v) ... wait: let's use exact identity:
        #       nabla_i [(v^T x)_z e^{-x^T B x}] = (v_i e_z - 2 (Bx)_i (v^T x)_z) e^{-x^T B x}!
        #     Integrate by parts: <nabla phi_A^T K nabla phi_B> =
        #       (u^T K v) * <1>
        #       - 2 <(u^T K B x)_z (v^T x)_z> - 2 <(u^T x)_z (v^T K A x)_z>
        #       + 4 < (x^T A K B x) * (u^T x)_z (v^T x)_z > !
        #     Evaluate the Gaussian moments (all exact!):
        #       <(a^T x)_z (b^T x)_z> / <1> = (1/2) (a^T P b)
        #       <(x^T Q x) (u^T x)_z (v^T x)_z> / <1> = (3/2) Tr(Q P) * (1/2)(u^T P v) + (1/2) (u^T P (Q + Q^T) P v) * (1/2)
        #       Check 1D (A=B=a, K=1, u=v=1, P=1/(2a), Q=a^2):
        #         1 - 2*(a/(4a)) - 2*(a/(4a)) + 4 * [ (3/2)(a/2)*(1/(4a)) + (1/4)*(2 a^2)/(4 a^2) ]
        #         = 1 - 1/2 - 1/2 + 4 * [ 3/16 + 1/8 ] = 5/4!
        #         Compare with exact 1D <z e^{-a r^2} | -nabla^2 | z e^{-a r^2}> / <e^{-2ar^2}>:
        #           <z^2> = 1/(4a), T_1s = 3a, T_p = 5a (for harmonic oscillator! Wait: E = (2n+l+3/2)*2a -> l=1 has 5/2 * 2a = 5a * <z^2> = 5a/(4a) = 5/4!! EXACT!!)
        uKv = np.einsum("ija,ab,ijb->ij", u_arr, K_mat, v_arr)
        KB = np.einsum("ab,ijbc->ijac", K_mat, B_arr)
        KA = np.einsum("ab,ijbc->ijac", K_mat, A_arr)
        uKB_P_v = np.einsum("ija,ijab,ijbc,ijc->ij", u_arr, KB, P, v_arr)
        vKA_P_u = np.einsum("ija,ijab,ijbc,ijc->ij", v_arr, KA, P, u_arr)
        AKB = np.einsum("ijab,bc,ijcd->ijad", A_arr, K_mat, B_arr)
        tr_AKBP = np.einsum("ijab,ijba->ij", AKB, P)
        Qsym = AKB + AKB.transpose(0, 1, 3, 2)
        uPQPu = np.einsum("ija,ijab,ijbc,ijcd,ijd->ij", u_arr, P, Qsym, P, v_arr)
        t_spat = uKv - uKB_P_v - vKA_P_u + 3.0 * tr_AKBP * uPv + uPQPu
        T_o += sg * t_spat * col_ov * ov0

        # Potential energy -sum_{jk} C_jk / r_{jk}:
        #   <(u^T x)_z (v^T x)_z / |w^T x|> / <1>:
        #   Decompose u = c_u w + u_perp, v = c_v w + v_perp under P:
        #     = c_u c_v * (1/3) * <|w^T x|> + (1/2) (u_perp^T P v_perp) * <1/|w^T x|>
        #   Check isotropic avg of (w^T x)_z^2 / |w^T x| = (1/3) |w^T x|! EXACT!
        v_tot = np.zeros((No, No))
        for Cm, w in zip(C_mat_list, w_list):
            col_c = np.einsum("ijc,cd,ijd->ij", chi_arr, Cm, eta_arr)
            wPw = np.einsum("a,ijab,b->ij", w, P, w)
            aw = 1.0 / wPw
            inv_r = (2.0 / math.sqrt(math.pi)) * np.sqrt(aw)
            r1 = (2.0 / math.sqrt(math.pi)) / np.sqrt(aw)
            cu = np.einsum("ija,ijab,b->ij", u_arr, P, w) * aw
            cv = np.einsum("ija,ijab,b->ij", v_arr, P, w) * aw
            u_perp_P_v_perp = uPv - cu * cv * wPw
            spat_v = (1.0 / 3.0) * cu * cv * r1 + 0.5 * u_perp_P_v_perp * inv_r
            v_tot -= col_c * spat_v
        V_o += sg * v_tot * ov0

    S_o = 0.5 * (S_o + S_o.T)
    H_o = 0.5 * ((T_o + V_o) + (T_o + V_o).T)
    evals_So, evecs_So = eigh(S_o)
    keep_o = evals_So > 1e-11 * evals_So[-1]
    Xo = evecs_So[:, keep_o] / np.sqrt(evals_So[keep_o])
    E_o, U_o = eigh(Xo.T @ H_o @ Xo)
    C_o = Xo @ U_o  # each column is normalized <P_AS phi_m | P_AS phi_m> / 6 = 1!
    # Wait: remember <P_AS i | P_AS j> = 6 * S_o[i, j]!
    # So normalized ket is |M> = (1/sqrt(6)) sum_i C_o[i, M] P_AS |i>!

    # Compute dipole transition matrix elements <M | d_z | 0_S>!
    # Normalized |0_S> = sum_j c0_S[j] P_S |j> where <P_S j | P_S k> = 6 * S_mat[j, k], wait:
    # Check normalization of c0_S in solve_singlet_3body!
    # In solve_singlet_3body: S_mat[i,j] = sum_{p=0..5} <i | P_p j> = <i | P_S j>, so <P_S i | P_S j> = 6 S_mat[i, j],
    # and we normalized c0^T S_mat c0 = 1 => |0_S> = (1/sqrt(6)) sum_j c0[j] P_S |j>!
    # Now compute <M | d_z | 0_S> = (1/6) sum_{i,j} C_o[i,M] c0[j] <P_AS i | d_z | P_S j>
    #   Since d_z |P_S j> is S3-antisymmetric, <P_AS i | d_z | P_S j> = 6 * <i | d_z | P_S j>!
    #   Therefore <M | d_z | 0_S> = sum_{i,j} C_o[i,M] c0[j] * sum_{p=0..5} <i | d_z | P_p j> !!
    Nb = S3_data["Nb"]
    B_imgs_S = S3_data["B_imgs"]
    c0_S = S3_data["c0"]
    D_mat = np.zeros((No, Nb))
    for p_idx in range(6):
        B_arr = B_imgs_S[p_idx][None, :, :, :]  # (1, Nb, 2, 2)
        M = A_arr + B_arr
        detM = M[:, :, 0, 0] * M[:, :, 1, 1] - M[:, :, 0, 1] ** 2
        ov0 = (math.pi ** 2 / detM) ** 1.5
        P = np.empty_like(M)
        P[:, :, 0, 0] = M[:, :, 1, 1] / detM
        P[:, :, 1, 1] = M[:, :, 0, 0] / detM
        P[:, :, 0, 1] = -M[:, :, 0, 1] / detM
        P[:, :, 1, 0] = -M[:, :, 0, 1] / detM

        # d_z |S> = c_dip_A (u_A^T x)_z |O^A> + c_dip_S (u_S^T x)_z |O^S>
        termA = 0.5 * np.einsum("ija,ijab,b->ij", u_arr, P, dip_u[0]) * (chi_arr[:, :, 0] * c_dip_A)
        termS = 0.5 * np.einsum("ija,ijab,b->ij", u_arr, P, dip_u[1]) * (chi_arr[:, :, 1] * c_dip_S)
        D_mat += (termA + termS) * ov0

    dz_M = C_o.T @ (D_mat @ c0_S)  # <M, z | d_z | 0_S> (already summed over color a=1..8!)
    # Note: W_M = (1/3) sum_{i=x,y,z} sum_{a=1..8} |<M, i, a | d_i^a | 0_S>|^2 = |<M, z | d_z | 0_S>|^2 = dz_M^2 !!
    # Wait: check 0th moment! sum_M W_M = (1/3) <0_S| sum_a (d^a)^2 |0_S> = (1/3) * (2/3) <sum r_ab^2> = (2/9) <sum r_ab^2> !
    W_M = dz_M ** 2
    Delta_M = E_o - S3_data["E0"]
    assert np.all(Delta_M > 0.0), f"Negative octet gap! min Delta = {np.min(Delta_M)}"
    sum_W = float(np.sum(W_M))
    sum_SR = float(np.sum(2.0 * Delta_M * W_M))
    L_tot = float(np.sum(2.0 * Delta_M * W_M * np.log(4.0 * Delta_M ** 2)))
    sum_pol = float(np.sum(W_M / Delta_M))
    return {
        "No": No, "n_keep": int(np.sum(keep_o)), "E_o0": float(E_o[0]), "Delta_min": float(Delta_M[0]),
        "sum_W": sum_W, "exact_W": (2.0 / 9.0) * S3_data["r2"],
        "sum_SR": sum_SR, "exact_SR": 4.0 + S3_data["sr"],
        "L_tot": L_tot, "Delta_bar": 0.5 * math.exp(0.5 * L_tot / sum_SR),
        "sum_pol": sum_pol, "beta_E_coeff": 0.25 * sum_pol
    }


O3 = solve_octet_3body(S3)
err_W = abs(O3["sum_W"] - O3["exact_W"]) / O3["exact_W"]
err_SR = abs(O3["sum_SR"] - O3["exact_SR"]) / O3["exact_SR"]
assert err_W < 1e-3, f"3-body 0th dipole sum rule err too large: {err_W}"
assert err_SR < 1e-3, f"3-body 1st SU(3) sum rule err too large: {err_SR}"
print(f"  Coupled {{O^A, O^S}} L=1^- ECG basis: {O3['No']} ({O3['n_keep']} kept)")
print(f"  Lowest octet energy E_{{o,0}} = {O3['E_o0']:+.6f}  (gap Delta_min = {O3['Delta_min']:.6f} > 0)")
print(f"  0th sum rule: sum W_M         = {O3['sum_W']:.6f} vs exact {O3['exact_W']:.6f} (err {100*err_W:.3f}%)")
print(f"  1st SU(3) SR: sum 2*Delta*W_M = {O3['sum_SR']:.6f} vs exact {O3['exact_SR']:.6f} (err {100*err_SR:.3f}%)")
print(f"  Exact 3-body Bethe log L_tot  = {O3['L_tot']:+.6f}  (Delta_bar = {O3['Delta_bar']:.5f} m_Q((2/3)as)^2)")
print(f"  Exact 3-body polarizability:    sum W_M/Delta_M = {O3['sum_pol']:.6f}  => beta_E = {O3['beta_E_coeff']:.6f} / [m_Q^3 ((2/3)as)^4]")


# =============================================================================
# MODULE 7: Exact 1-loop soft QCD (Coulomb-gauge gluon IR pole + quark triangle
#           + 2-body & 3-body soft running-coupling / WI / n_f stress)
# =============================================================================
banner("MODULE 7: Soft 1-loop QCD (gluon IR pole, quark triangle, 2- & 3-body NLO)")

# 7a) Exact 1-loop Coulomb-gauge gluon self-energy Pi^{00}_Coul = -(11/3/eps + 31/9) C_A alpha_s/(4pi) k^2
def compute_coulomb_pi00(eps):
    D = 3.0 - 2.0 * eps
    msbar = math.exp(eps * np.euler_gamma) * (4.0 * math.pi) ** (-eps)
    pref = (4.0 * math.pi) ** 2 * msbar * (4.0 * math.pi) ** (-0.5 * D)
    A1 = 0.5 * pref * (special.gamma(eps) / special.gamma(1.5)) * (
        special.gamma(0.5 - eps) * special.gamma(1.0 - eps) / special.gamma(1.5 - 2.0 * eps)
    )
    A2_u = 1.5 * 0.5 * pref * (special.gamma(eps) / special.gamma(2.5)) * (
        special.gamma(1.5 - eps) * special.gamma(1.0 - eps) / special.gamma(2.5 - 2.0 * eps)
    )
    A2_k = 1.5 * pref * (special.gamma(1.0 + eps) / special.gamma(2.5)) * (
        special.gamma(0.5 - eps) * special.gamma(2.0 - eps) / special.gamma(2.5 - 2.0 * eps)
    )
    Pi_A = -2.0 * (A1 - A2_u - A2_k)
    I_4D_0 = msbar * (4.0 * math.pi) ** eps * special.gamma(eps) * (special.gamma(1 - eps) ** 2 / special.gamma(2 - 2 * eps))
    I_4D_w2 = msbar * (4.0 * math.pi) ** eps * (-0.5) * (special.gamma(eps) / (1.0 - eps)) * (
        special.gamma(2 - eps) ** 2 / special.gamma(4 - 2 * eps)
    )
    C1 = pref * (special.gamma(0.5 - 0.5 * D) * special.gamma(0.5 * D + 0.5) * special.gamma(0.5 * D - 1.0)) / (
        special.gamma(-0.5) * special.gamma(1.0) * special.gamma(D - 0.5)
    )
    B1_4D = 8.0 * math.log(2.0)
    B2_4D = 0.5 * A1 - I_4D_0
    B3_4D = 0.5 * C1 + I_4D_w2
    Pi_B = -2.0 * ((D - 1.5) * I_4D_w2 + 0.25 * B1_4D - B2_4D + 0.5 * B3_4D)
    return Pi_A + Pi_B


ep = 1e-5
pT_p, pT_m = compute_coulomb_pi00(ep), compute_coulomb_pi00(-ep)
pole_Pi, fin_Pi = 0.5 * ep * (pT_p - pT_m), 0.5 * (pT_p + pT_m)
assert abs(pole_Pi - (-11.0 / 3.0)) < 1e-8
assert abs(fin_Pi - (-31.0 / 9.0)) < 1e-7
print(f"  Coulomb-gauge 1-loop Pi^{{00}}_g: ({pole_Pi:+.8f})/eps + ({fin_Pi:+.8f})  [exact: -11/3/eps - 31/9]")

# 7b) Exact soft IR pole matching ultrasoft C_A UV pole: <T_zz_log> = -4/45 => +4/(9 eps_IR)
def compute_coulomb_IR_log(khat):
    q = np.array([0.0, 0.0, 1.0])
    ez = np.array([0.0, 0.0, 1.0])
    xc, wc = np.polynomial.legendre.leggauss(24)
    phis = np.linspace(0.0, 2.0 * math.pi, 16, endpoint=False)
    wphi = 2.0 * math.pi / len(phis)

    def eval_at_R(R):
        out = np.zeros(4)
        for cth, wcth in zip(xc, wc):
            sth = math.sqrt(max(0.0, 1.0 - cth * cth))
            for ph in phis:
                p = R * np.array([sth * math.cos(ph), sth * math.sin(ph), cth])
                p1, p2 = p - 0.5 * q, p + 0.5 * q
                p1sq, p2sq = float(np.dot(p1, p1)), float(np.dot(p2, p2))
                p1m, p2m = math.sqrt(p1sq), math.sqrt(p2sq)
                p1p2 = float(np.dot(p1, p2))
                I0 = 1.0 / (2.0 * p1m * p2m * (p1m + p2m))
                I2 = 1.0 / (2.0 * (p1m + p2m))
                P1 = np.eye(3) - np.outer(p1, p1) / p1sq
                P2 = np.eye(3) - np.outer(p2, p2) / p2sq
                T_ii = (-0.5 * I2 + 0.5 * I0 * p1p2) * np.eye(3) - 0.5 * I0 * np.outer(p2, p1)
                T_E_zz = (-I2) * (0.5 * np.eye(3) - np.outer(ez, ez))
                B_zz = p1[2] * p2[2] * np.eye(3) - p1[2] * np.outer(p2, ez) - p2[2] * np.outer(ez, p1) + p1p2 * np.outer(ez, ez)
                B_tr = 2.0 * (p1p2 * np.eye(3) - np.outer(p2, p1))
                T_zz = T_E_zz + I0 * (B_zz - 0.25 * B_tr)
                M_ii = P1 @ T_ii @ P2
                M_zz = P1 @ T_zz @ P2
                wt = (1.0 / math.pi) * wcth * wphi
                out[0] += wt * np.trace(M_ii)
                out[1] += wt * np.trace(M_zz)
                out[2] += wt * float(khat @ M_ii @ khat)
                out[3] += wt * float(khat @ M_zz @ khat)
        return out

    Rs = np.array([10.0, 20.0, 40.0, 80.0])
    vals = np.array([eval_at_R(R) for R in Rs])
    Amat = np.column_stack([Rs ** (-1), Rs ** (-3), Rs ** (-5), Rs ** (-7)])
    return np.linalg.solve(Amat, vals)[1]


c_perp = compute_coulomb_IR_log(np.array([1.0, 0.0, 0.0]))
c_par = compute_coulomb_IR_log(np.array([0.0, 0.0, 1.0]))
avg_Tii = -c_perp[0] + 4.0 * (2.0 * c_perp[2] + c_par[2]) / 3.0
avg_Tzz = -c_perp[1] + 4.0 * (2.0 * c_perp[3] + c_par[3]) / 3.0
assert abs(avg_Tii) < 1e-8
assert abs(avg_Tzz - (-4.0 / 45.0)) < 1e-8
assert abs(-5.0 * avg_Tzz - (4.0 / 9.0)) < 1e-7
print(f"  Soft gluon IR log: <T_ii> = {avg_Tii:+.2e}, <T_zz> = {avg_Tzz:+.10f} (exact -4/45)")
print(f"  Matching soft IR pole coeff = -5*<T_zz> = {-5*avg_Tzz:+.10f} (exact +4/9 matching ultrasoft C_A pole!)")

# 7c) Exact 1-loop massless quark triangle V_eff_q^{ij} = V_WI + (1/6) T_1 - (1/18) T_2
def V_tree(k_vec, q_vec):
    k1, k2 = k_vec - 0.5 * q_vec, k_vec + 0.5 * q_vec
    return 0.5 * float(np.dot(k1, k2)) * np.eye(3) - 0.5 * (np.outer(k1, k2) + np.outer(k2, k1))


def V_WI(k_vec, q_vec, beta0, a1):
    k1, k2 = k_vec - 0.5 * q_vec, k_vec + 0.5 * q_vec
    k1sq, k2sq = float(np.dot(k1, k1)), float(np.dot(k2, k2))
    ksq, qsq, kq = float(np.dot(k_vec, k_vec)), float(np.dot(q_vec, q_vec)), float(np.dot(k_vec, q_vec))
    f1, f2 = -beta0 * math.log(k1sq) + a1, -beta0 * math.log(k2sq) + a1
    df = -beta0 / (0.5 * (k1sq + k2sq)) if abs(k2sq - k1sq) < 1e-12 * ksq else (f2 - f1) / (k2sq - k1sq)
    S = 4.0 * (ksq + 0.75 * qsq) * np.outer(k_vec, k_vec) - 2.0 * kq * (np.outer(k_vec, q_vec) + np.outer(q_vec, k_vec))
    return 0.5 * (f1 + f2) * V_tree(k_vec, q_vec) + 0.25 * df * S


def V_eff_q_hp(k_vec, q_vec):
    k1, k2 = k_vec - 0.5 * q_vec, k_vec + 0.5 * q_vec
    k1sq, k2sq, qsq = float(np.dot(k1, k1)), float(np.dot(k2, k2)), float(np.dot(q_vec, q_vec))
    w_pts, w_wts = [], []
    xg, wg = np.polynomial.legendre.leggauss(20)
    for a, b in [(0.0, 1e-5), (1e-5, 1e-3), (1e-3, 0.05), (0.05, 0.5), (0.5, 2.0), (2.0, 6.0), (6.0, 14.0), (14.0, 32.0)]:
        t = 0.5 * (b - a) * xg + 0.5 * (b + a)
        wt = 0.5 * (b - a) * wg
        w_pts.append(np.exp(-t))
        w_wts.append(np.exp(-t) * wt)
    ws_arr, ww_arr = np.concatenate(w_pts), np.concatenate(w_wts)
    xs0, ws0 = np.polynomial.legendre.leggauss(48)
    x = 0.5 * (xs0 + 1.0)
    wx = 0.5 * ws0
    den = x ** 3 + (1.0 - x) ** 3
    s_arr = (x ** 3) / den
    sw_arr = wx * 3.0 * (x * x) * ((1.0 - x) ** 2) / (den * den)
    W = ws_arr[:, None]
    S = s_arr[None, :]
    omW = 1.0 - W
    U, V = omW * S, omW * (1.0 - S)
    JAC = omW * ww_arr[:, None] * sw_arr[None, :]
    M2 = U * W * k2sq + V * W * k1sq + U * V * qsq
    lnM2 = np.log(M2)
    A0 = (1.0 - U)[:, :, None] * k2 - V[:, :, None] * k1
    B0 = -U[:, :, None] * k2 + (1.0 - V)[:, :, None] * k1
    C0 = -U[:, :, None] * k2 - V[:, :, None] * k1
    P0 = 0.5 * (A0 + B0)
    BC = np.sum(B0 * C0, axis=-1)
    AC = np.sum(A0 * C0, axis=-1)
    AB = np.sum(A0 * B0, axis=-1)
    ABC = A0 + B0 - C0
    V0 = A0 * BC[:, :, None] + B0 * AC[:, :, None] - C0 * AB[:, :, None]
    J_fin = np.sum(JAC * (0.5 * M2 * lnM2 - 0.5 * lnM2 * (BC + AC - AB))) * np.eye(3)
    J_fin += np.einsum("ij,ija,ijb->ab", JAC * (-lnM2 - 1.0), ABC, P0)
    J_fin += np.einsum("ij,ija,ijb->ab", JAC * (-0.5 * lnM2), A0, B0 + C0)
    J_fin += np.einsum("ij,ija,ijb->ab", JAC * (-0.5 * lnM2), B0, A0 + C0)
    J_fin -= np.einsum("ij,ija,ijb->ab", JAC * (-0.5 * lnM2), C0, A0 + B0)
    J_fin += np.einsum("ij,ija,ijb->ab", JAC / M2, V0, P0)
    J_fin = 2.0 * (J_fin + J_fin.T)
    Vt = V_tree(k_vec, q_vec)
    Pi1_f = (2.0 / 3.0) * (-math.log(k1sq) + 5.0 / 3.0)
    Pi2_f = (2.0 / 3.0) * (-math.log(k2sq) + 5.0 / 3.0)
    return -0.5 * J_fin - (Pi1_f + Pi2_f) * Vt


k0 = np.array([0.0, 0.0, 1.0])
qs_tri = np.array([0.02, 0.01, 0.005])
c1_vals, c2_vals = [], []
for q_t in qs_tri:
    dV_t = V_eff_q_hp(k0, np.array([q_t, 0.0, 0.0])) - V_WI(k0, np.array([q_t, 0.0, 0.0]), -2.0 / 3.0, -10.0 / 9.0)
    c1_vals.append(-dV_t[1, 1] / q_t ** 2)
    c2_vals.append((dV_t[2, 2] - dV_t[1, 1]) / q_t ** 2)
    if q_t == qs_tri[-1]:
        wi_q_err = np.linalg.norm(np.array([q_t, 0.0, 0.0]) @ dV_t) / (q_t ** 3)
# Exact 3-point fit c(q) = c0 + a * q^2 ln(q^2) + b * q^2 to cancel chiral O(q^4 ln q^2) threshold!
A_tri = np.column_stack([np.ones_like(qs_tri), qs_tri ** 2 * np.log(qs_tri ** 2), qs_tri ** 2])
c1_ext = float(np.linalg.solve(A_tri, c1_vals)[0])
c2_ext = float(np.linalg.solve(A_tri, c2_vals)[0])
assert wi_q_err < 1e-7, f"Quark triangle WI err: {wi_q_err}"
assert abs(c1_ext - 1.0 / 6.0) < 2e-6, f"c1_ext={c1_ext}"
assert abs(c2_ext - (-1.0 / 18.0)) < 2e-6, f"c2_ext={c2_ext}"
print(f"  1-loop quark triangle: |q.dV|/q^3 = {wi_q_err:.2e}, c1 = {c1_ext:+.9f} (+1/6), c2 = {c2_ext:+.9f} (-1/18)")

# 7d) Exact 2-body soft NLO (Formula I = Formula II = (13/18) beta0 (M/mu) alpha_s/(4pi) & (5/27)(M/mu) nf alpha_s/pi)
def compute_2body_soft(beta0, a1, c1, c2, chi1, chi2):
    delta = chi2 - chi1
    M_mu = 1.0 / (chi1 * chi2)
    xc, wc = np.polynomial.legendre.leggauss(8)

    def integrand_k(k):
        k2 = k * k
        f = -beta0 * math.log(k2) + a1
        x = 0.25 * k2
        rho0 = 2.0 * x * (2.0 + x) / ((1.0 + x) ** 2)
        zz_WI = xx_WI = 0.0
        for c, w in zip(xc, wc):
            c2_ = c * c
            g2 = c2_ - 0.5
            Vt0_zz, Vt0_xx = k2 * (0.5 - c2_), k2 * (0.5 * c2_)
            Vt2_zz, Vt2_xx = 0.125, -0.125
            f_2 = beta0 * (0.5 * c2_ - 0.25) / k2
            df0 = -0.25 * beta0 / k2
            df2 = -0.25 * beta0 * (c2_ / 3.0 - 0.25) / (k2 * k2)
            S0_zz, S0_xx = 4.0 * k2 * k2 * c2_, 2.0 * k2 * k2 * (1.0 - c2_)
            S2_zz, S2_xx = -k2 * c2_, 1.5 * k2 * (1.0 - c2_)
            V0_zz = f * Vt0_zz + df0 * S0_zz
            V0_xx = f * Vt0_xx + df0 * S0_xx
            V2_zz = f * Vt2_zz + f_2 * Vt0_zz + df0 * S2_zz + df2 * S0_zz
            V2_xx = f * Vt2_xx + f_2 * Vt0_xx + df0 * S2_xx + df2 * S0_xx
            M0_zz, M0_xx = V0_zz / (k2 * k2), V0_xx / (k2 * k2)
            M2_zz = (V2_zz + V0_zz * g2 / k2) / (k2 * k2)
            M2_xx = (V2_xx + V0_xx * g2 / k2) / (k2 * k2)
            rho2 = delta * delta * (0.25 * (1.0 + 0.25 * k2) ** (-3) - 0.375 * k2 * c2_ * (1.0 + 0.25 * k2) ** (-4))
            zz_WI += w * (rho0 * M2_zz + rho2 * M0_zz)
            xx_WI += w * (rho0 * M2_xx + rho2 * M0_xx)
        return (k2 / math.pi) * zz_WI, (k2 / math.pi) * xx_WI

    # Smooth endpoint mappings: k = 2*t^2 on (0,2] and k = 2/t^2 on [2, inf) eliminate ln(k) endpoint singularities!
    zz_WI = integrate.quad(lambda t: integrand_k(2.0 * t * t)[0] * (4.0 * t), 0.0, 1.0, epsabs=1e-12, epsrel=1e-11)[0] + \
            integrate.quad(lambda t: integrand_k(2.0 / (t * t))[0] * (4.0 / (t ** 3)), 0.0, 1.0, epsabs=1e-12, epsrel=1e-11)[0]
    xx_WI = integrate.quad(lambda t: integrand_k(2.0 * t * t)[1] * (4.0 * t), 0.0, 1.0, epsabs=1e-12, epsrel=1e-11)[0] + \
            integrate.quad(lambda t: integrand_k(2.0 / (t * t))[1] * (4.0 / (t ** 3)), 0.0, 1.0, epsabs=1e-12, epsrel=1e-11)[0]
    DI_WI = 4.0 * M_mu * (zz_WI - xx_WI)
    DII_WI = -2.0 * M_mu * (zz_WI + 2.0 * xx_WI)
    D_trans = 6.0 * (c1 - (2.0 / 3.0) * c2) * M_mu
    d_r = -0.25 + 1.5 * (np.euler_gamma + math.log(2.0))
    d_KI = 1.0 / 3.0
    c0 = 2.0 * beta0 * np.euler_gamma + a1
    DI_c0, DII_c0 = 0.8 * M_mu - 0.4, 0.5 * (M_mu + 1.0)
    dWF_I = (M_mu - 3.0) * (-4.0 / 15.0) * (2.0 * beta0 * d_KI) + (DI_c0 / 1.5) * (2.0 * beta0 * d_r) - c0 * DI_c0
    dWF_II = (M_mu - 3.0) * (1.0 / 3.0) * (2.0 * beta0 * d_KI) + (DII_c0 / 1.5) * (2.0 * beta0 * d_r) - c0 * DII_c0
    return (dWF_I + DI_WI + D_trans), (dWF_II + DII_WI + D_trans)


for chi1, chi2 in [(0.5, 0.5), (0.25, 0.75), (0.05, 0.95)]:
    M_mu = 1.0 / (chi1 * chi2)
    wi_I, wi_II = compute_2body_soft(1.0, 0.0, 0.0, 0.0, chi1, chi2)
    nf_I, nf_II = compute_2body_soft(-2.0 / 3.0, -10.0 / 9.0, 1.0 / 6.0, -1.0 / 18.0, chi1, chi2)
    assert abs(wi_I - wi_II) < 1e-9
    assert abs(wi_I - (13.0 / 18.0) * M_mu) < 1e-9
    assert abs(nf_I - nf_II) < 1e-9
    assert abs(nf_I - (20.0 / 27.0) * M_mu) < 1e-9
print("  Verified exact 2-body closed-form soft NLO across mass ratios (|I - II| < 1e-9):")
print("    Pure WI+WF running = +(13/18) beta_0 (M/mu) alpha_s/(4pi)  [a_1 & ln(mu a_0) cancel identically!]")
print("    Complete light-quark (n_f) soft = +(5/27) (M/mu) n_f alpha_s/pi")

# 7e) Exact 3-body soft NLO (Formula I = Formula II!)
def compute_3body_soft(S3_data):
    edges_k = [0.0, 0.05, 0.2, 0.6, 1.5, 4.0, 12.0, 40.0, 200.0, 2000.0, 20000.0, 200000.0]
    xg, wg = np.polynomial.legendre.leggauss(20)
    ks = np.concatenate([0.5 * (b - a) * xg + 0.5 * (b + a) for a, b in zip(edges_k[:-1], edges_k[1:])])
    wks = np.concatenate([0.5 * (b - a) * wg for a, b in zip(edges_k[:-1], edges_k[1:])])
    k2s = ks * ks
    F0 = np.zeros_like(ks)
    F2_iso = np.zeros_like(ks)
    F2_aniso = np.zeros_like(ks)
    A_arr = S3_data["basis"][:, None, :, :]
    C_mat = np.outer(S3_data["c0"], S3_data["c0"])
    for p_idx in range(6):
        B_arr = S3_data["B_imgs"][p_idx][None, :, :, :]
        M = A_arr + B_arr
        detM = M[:, :, 0, 0] * M[:, :, 1, 1] - M[:, :, 0, 1] ** 2
        W_ov = (C_mat * ((math.pi ** 2 / detM) ** 1.5)).ravel()
        P = np.empty_like(M)
        P[:, :, 0, 0] = M[:, :, 1, 1] / detM
        P[:, :, 1, 1] = M[:, :, 0, 0] / detM
        P[:, :, 0, 1] = -M[:, :, 0, 1] / detM
        P[:, :, 1, 0] = -M[:, :, 0, 1] / detM
        for w, Rm in zip(w_list, R_list):
            aw = 0.25 * np.einsum("a,ijab,b->ij", w, P, w).ravel()
            bw = 0.25 * np.einsum("a,ijab,b->ij", w, P, Rm).ravel()
            dw = 0.25 * np.einsum("a,ijab,b->ij", Rm, P, Rm).ravel()
            E_exp = np.exp(-np.outer(aw, k2s))
            F0 += W_ov @ E_exp
            F2_iso += (W_ov * (-dw)) @ E_exp
            F2_aniso += (W_ov * (2.0 * bw * bw)) @ E_exp * k2s

    xc, wc = np.polynomial.legendre.leggauss(8)
    zz_WI = xx_WI = zz_LO = xx_LO = 0.0
    for ik in range(len(ks)):
        k2, wk = k2s[ik], wks[ik]
        f = -math.log(k2)
        rho0 = 2.0 * (3.0 - F0[ik])
        for c, w in zip(xc, wc):
            c2_ = c * c
            g2 = c2_ - 0.5
            Vt0_zz, Vt0_xx = k2 * (0.5 - c2_), k2 * (0.5 * c2_)
            Vt2_zz, Vt2_xx = 0.125, -0.125
            Mt0_zz, Mt0_xx = Vt0_zz / (k2 * k2), Vt0_xx / (k2 * k2)
            Mt2_zz = (Vt2_zz + Vt0_zz * g2 / k2) / (k2 * k2)
            Mt2_xx = (Vt2_xx + Vt0_xx * g2 / k2) / (k2 * k2)
            f_2 = (0.5 * c2_ - 0.25) / k2
            df0 = -0.25 / k2
            df2 = -0.25 * (c2_ / 3.0 - 0.25) / (k2 * k2)
            S0_zz, S0_xx = 4.0 * k2 * k2 * c2_, 2.0 * k2 * k2 * (1.0 - c2_)
            S2_zz, S2_xx = -k2 * c2_, 1.5 * k2 * (1.0 - c2_)
            V0_zz = f * Vt0_zz + df0 * S0_zz
            V0_xx = f * Vt0_xx + df0 * S0_xx
            V2_zz = f * Vt2_zz + f_2 * Vt0_zz + df0 * S2_zz + df2 * S0_zz
            V2_xx = f * Vt2_xx + f_2 * Vt0_xx + df0 * S2_xx + df2 * S0_xx
            M0_zz, M0_xx = V0_zz / (k2 * k2), V0_xx / (k2 * k2)
            M2_zz = (V2_zz + V0_zz * g2 / k2) / (k2 * k2)
            M2_xx = (V2_xx + V0_xx * g2 / k2) / (k2 * k2)
            rho2 = -2.0 * (F2_iso[ik] + c2_ * F2_aniso[ik])
            fac = (k2 / math.pi) * wk * w
            zz_LO += fac * (rho0 * Mt2_zz + rho2 * Mt0_zz)
            xx_LO += fac * (rho0 * Mt2_xx + rho2 * Mt0_xx)
            zz_WI += fac * (rho0 * M2_zz + rho2 * M0_zz)
            xx_WI += fac * (rho0 * M2_xx + rho2 * M0_xx)

    # Add exact analytic tail for k in [K_max, inf) where F0(k) = 0 to machine precision:
    #   int_K^inf dk / k^2 = 1/K,  int_K^inf ln(k)/k^2 dk = (ln(K) + 1)/K
    K_max = edges_k[-1]
    A_zz = B_zz = A_xx = B_xx = 0.0
    for c, w in zip(xc, wc):
        c2_ = c * c
        g2 = c2_ - 0.5
        A_zz += w * (0.125 + (0.5 - c2_) * g2)
        A_xx += w * (-0.125 + 0.5 * c2_ * g2)
        B_zz += w * ((0.5 * c2_ - 0.25) * (0.5 - c2_) + (-0.25) * (-c2_) + (-0.25) * (c2_ / 3.0 - 0.25) * (4.0 * c2_) + (-0.25) * (4.0 * c2_) * g2)
        B_xx += w * ((0.5 * c2_ - 0.25) * (0.5 * c2_) + (-0.25) * (1.5 * (1.0 - c2_)) + (-0.25) * (c2_ / 3.0 - 0.25) * (2.0 * (1.0 - c2_)) + (-0.25) * (2.0 * (1.0 - c2_)) * g2)
    zz_LO += (6.0 / math.pi) * A_zz / K_max
    xx_LO += (6.0 / math.pi) * A_xx / K_max
    zz_WI += (6.0 / math.pi) * (-2.0 * A_zz * (math.log(K_max) + 1.0) / K_max + B_zz / K_max)
    xx_WI += (6.0 / math.pi) * (-2.0 * A_xx * (math.log(K_max) + 1.0) / K_max + B_xx / K_max)

    DI_LO, DII_LO = 12.0 * (zz_LO - xx_LO), -6.0 * (zz_LO + 2.0 * xx_LO)
    DI_WI, DII_WI = 12.0 * (zz_WI - xx_WI), -6.0 * (zz_WI + 2.0 * xx_WI)
    d_sr, d_Dkin_I, d_Dcoul_I, d_Trkin, d_Trcoul = S3_data["wf_pert"]
    WI_I = 2.0 * (d_Dkin_I + d_Dcoul_I) - 2.0 * np.euler_gamma * DI_LO + DI_WI
    WI_II = 2.0 * (d_Trkin + d_Trcoul) - 2.0 * np.euler_gamma * DII_LO + DII_WI
    D_trans_nf = 12.0 * (11.0 / 54.0) * S3_data["sr"]
    nf_I = (-2.0 / 3.0) * WI_I + D_trans_nf
    nf_II = (-2.0 / 3.0) * WI_II + D_trans_nf
    return DI_LO, DII_LO, WI_I, WI_II, nf_I / 4.0, nf_II / 4.0, (11.0 / 12.0) * WI_I


DI_LO_3, DII_LO_3, WI_3_I, WI_3_II, c_nf_3_I, c_nf_3_II, c_CA_WI_3 = compute_3body_soft(S3)
assert abs(DI_LO_3 - S3["D_coul"]) < 1e-4
assert abs(DII_LO_3 - S3["Tr_coul"]) < 1e-4
assert abs(WI_3_I - WI_3_II) / abs(WI_3_I) < 1e-3
print(f"  3-body soft running WI+WF (coeff of beta_0 alpha_s/(4pi)): I = {WI_3_I:+.6f}, II = {WI_3_II:+.6f} (|I-II| = {abs(WI_3_I-WI_3_II):.2e})")
print(f"  3-body complete light-quark (n_f alpha_s/pi): {c_nf_3_I:+.6f}  (Formula II: {c_nf_3_II:+.6f})")
print(f"  3-body gluon WI+WF (C_A alpha_s/pi):          {c_CA_WI_3:+.6f}")


# =============================================================================
# MODULE 8: 2-loop alpha_s(mu), stability margins, NP bounds & phenomenology
# =============================================================================
banner("MODULE 8: Physical 6f/5f pure-QCD & asymptotic phenomenology + error budget")


def alpha_s_2loop(mu):
    def run_seg(a0, mu0, mu1, nf_seg):
        b0 = (11.0 - 2.0 * nf_seg / 3.0) / (4.0 * math.pi)
        b1 = (102.0 - 38.0 * nf_seg / 3.0) / (16.0 * math.pi ** 2)
        nstep = 400
        dt = (math.log(mu1 * mu1) - math.log(mu0 * mu0)) / nstep
        a = a0
        for _ in range(nstep):
            f1 = -b0 * a * a - b1 * a ** 3
            a2 = a + 0.5 * dt * f1
            f2 = -b0 * a2 * a2 - b1 * a2 ** 3
            a3 = a + 0.5 * dt * f2
            f3 = -b0 * a3 * a3 - b1 * a3 ** 3
            a4 = a + dt * f3
            f4 = -b0 * a4 * a4 - b1 * a4 ** 3
            a += (dt / 6.0) * (f1 + 2 * f2 + 2 * f3 + f4)
        return a

    a_MZ, MZ, mb, mc, mt = 0.1180, 91.1876, 4.78, 1.67, 172.57
    if mu >= mt:
        a_mt = run_seg(a_MZ, MZ, mt, 5)
        return run_seg(a_mt, mt, mu, 6)
    if mu >= mb:
        return run_seg(a_MZ, MZ, mu, 5)
    a_mb = run_seg(a_MZ, MZ, mb, 5)
    if mu >= mc:
        return run_seg(a_mb, mb, mu, 4)
    a_mc = run_seg(a_mb, mb, mc, 4)
    return run_seg(a_mc, mc, mu, 3)


def solve_pB(m_scale, kappa):
    p = 0.15 * m_scale
    for _ in range(60):
        a = alpha_s_2loop(max(p, 0.7))
        p = kappa * a * m_scale
    return p, alpha_s_2loop(max(p, 0.7))


m_pi = 0.13957
I_pipi_bare = integrate.quad(lambda t: math.sqrt(1.0 - 4.0 * m_pi ** 2 / t) * (1.0 + 2.0 * m_pi ** 2 / t), 4.0 * m_pi ** 2, 1.0)[0]


def eval_baryon(mQ, nf_soft, mu_fac=1.0, c_soft_CA=-7.0 / 6.0, G2=0.012, mG=1.60, omnes=2.5, Lam_IR=0.30):
    M = 3.0 * mQ
    kappa = 2.0 / 3.0
    pB, _ = solve_pB(mQ, kappa)
    a = alpha_s_2loop(max(mu_fac * pB, 0.7))
    EB = abs(S3["E0"]) * mQ * (kappa * a) ** 2
    D_LO = S3["D_I"]
    S_kin, S_CA = 4.0, S3["sr"]
    pref = 2.0 * a / math.pi
    dD_CF = pref * S_kin * (math.log((kappa * a) ** 4) - 0.25)
    dD_CA = pref * S_CA * (math.log((kappa * a) ** 2) + c_soft_CA)
    dD_Beth = pref * O3["L_tot"]
    dD_nf = c_nf_3_I * nf_soft * a / math.pi
    dD_WI = c_CA_WI_3 * 3.0 * a / math.pi
    dD_NLO = dD_CF + dD_CA + dD_Beth + dD_nf + dD_WI

    beta_E = O3["beta_E_coeff"] / (mQ ** 3 * (kappa * a) ** 4)
    dM_G2 = 0.5 * math.pi ** 2 * beta_E * G2
    dD_gb = -(16.0 / 3.0) * M * dM_G2 / (mG * mG)
    dD_2pi = -omnes * (M * beta_E / 36.0) * I_pipi_bare
    dD_IR = -S3["r2"] * Lam_IR / (mQ * kappa * a)
    dD_NP = dD_gb + dD_2pi + dD_IR
    return {
        "M": M, "pB": pB, "a": a, "EB": EB, "D_LO": D_LO,
        "dD_CF": dD_CF, "dD_CA": dD_CA, "dD_Beth": dD_Beth, "dD_nf": dD_nf, "dD_WI": dD_WI,
        "dD_NLO": dD_NLO, "beta_E": beta_E, "dM_G2": dM_G2,
        "dD_gb": dD_gb, "dD_2pi": dD_2pi, "dD_IR": dD_IR, "dD_NP": dD_NP,
        "D_tot": D_LO + dD_NLO + dD_NP
    }


def eval_meson(m1, m2, nf_soft, mu_fac=1.0, c_soft_CA=-7.0 / 6.0, G2=0.012, mG=1.60, omnes=2.5, Lam_IR=0.30):
    M = m1 + m2
    mu = m1 * m2 / M
    chi1, chi2 = m1 / M, m2 / M
    m_eff = math.exp(chi2 * math.log(m1) + chi1 * math.log(m2))
    CF, CA = 4.0 / 3.0, 3.0
    pB, _ = solve_pB(mu, CF)
    a = alpha_s_2loop(max(mu_fac * pB, 0.7))
    EB = 0.5 * mu * (CF * a) ** 2
    D_LO = M / mu - 1.0
    dD_CF = (2.0 * CF * a / (3.0 * math.pi)) * (M / mu) * (math.log((mu ** 2 * (CF * a) ** 4) / m_eff ** 2) - 0.25)
    dD_CA = (CA * a / (3.0 * math.pi)) * (M / mu) * (math.log((CF * a) ** 2) + c_soft_CA)
    dD_Beth = (2.0 * CF * a / (3.0 * math.pi)) * (M / mu) * L_Q
    dD_nf = (5.0 * nf_soft * a / (27.0 * math.pi)) * (M / mu)
    dD_WI = (143.0 * CA * a / (216.0 * math.pi)) * (M / mu)
    dD_NLO = dD_CF + dD_CA + dD_Beth + dD_nf + dD_WI

    beta_E = 0.25 * CF * Sm1_Q / (mu ** 3 * (CF * a) ** 4)
    dM_G2 = 0.5 * math.pi ** 2 * beta_E * G2
    dD_gb = -(16.0 / 3.0) * M * dM_G2 / (mG * mG)
    dD_2pi = -omnes * (M * beta_E / 36.0) * I_pipi_bare
    dD_IR = -(M / mu) * Lam_IR / (mu * CF * a)
    dD_NP = dD_gb + dD_2pi + dD_IR
    return {
        "M": M, "pB": pB, "a": a, "EB": EB, "D_LO": D_LO,
        "dD_CF": dD_CF, "dD_CA": dD_CA, "dD_Beth": dD_Beth, "dD_nf": dD_nf, "dD_WI": dD_WI,
        "dD_NLO": dD_NLO, "beta_E": beta_E, "dM_G2": dM_G2,
        "dD_gb": dD_gb, "dD_2pi": dD_2pi, "dD_IR": dD_IR, "dD_NP": dD_NP,
        "D_tot": D_LO + dD_NLO + dD_NP
    }


# Stability margins
m_t, m_b, m_c = 172.57, 4.78, 1.67
om_ttt = eval_baryon(m_t, nf_soft=5)
pB_tt, a_tt = solve_pB(0.5 * m_t, 2.0 / 3.0)
EB_tt = 0.5 * (0.5 * m_t) * ((2.0 / 3.0) * a_tt) ** 2
Lambda_bar = 0.50
stab_ttt = (om_ttt["EB"] - EB_tt) + 2.0 * Lambda_bar
assert stab_ttt > 2.0

Tb = eval_meson(m_t, m_b, nf_soft=4)
stab_Tb = Tb["EB"] + 2.0 * Lambda_bar
assert stab_Tb > 1.0

# Complete Omega_ttt++ error budget
lo_mu = eval_baryon(m_t, 5, mu_fac=0.5)
hi_mu = eval_baryon(m_t, 5, mu_fac=2.0)
err_mu = 0.5 * abs(hi_mu["D_tot"] - lo_mu["D_tot"])
lo_c = eval_baryon(m_t, 5, c_soft_CA=-7.0 / 6.0 - 4.0)
hi_c = eval_baryon(m_t, 5, c_soft_CA=-7.0 / 6.0 + 4.0)
err_c = 0.5 * abs(hi_c["D_tot"] - lo_c["D_tot"])
worst_np = eval_baryon(m_t, 5, G2=0.018, mG=1.40, omnes=4.0, Lam_IR=0.50)
mild_np = eval_baryon(m_t, 5, G2=0.006, mG=1.70, omnes=1.0, Lam_IR=0.20)
err_np = abs(worst_np["dD_NP"] - om_ttt["dD_NP"])
err_nnlo = (om_ttt["dD_NLO"] / om_ttt["D_LO"]) ** 2 * om_ttt["D_LO"]
err_rel = om_ttt["D_LO"] * ((2.0 / 3.0) * om_ttt["a"]) ** 2
err_quad = math.sqrt(err_mu ** 2 + err_c ** 2 + err_np ** 2 + err_nnlo ** 2 + err_rel ** 2)
extreme_worst = eval_baryon(m_t, 5, mu_fac=0.5, c_soft_CA=-7.0 / 6.0 - 4.0, G2=0.018, mG=1.40, omnes=4.0, Lam_IR=0.50)["D_tot"] - err_nnlo - err_rel
c_crit = -om_ttt["D_tot"] / (2.0 * om_ttt["a"] / math.pi * S3["sr"])

# Upper-bound Cornell linear string tension check (sigma = 0.18 GeV^2, Y-junction/Delta-law 0.5*sigma*sum r_ab)
sigma_str = 0.18
# Trace contribution -(M/3) * (1/2) * sigma * <r^3>_pair ~ -(M/3) * 0.5 * sigma * sum <r_ab^3> (order of magnitude check using <r^2>^{3/2})
r_rms_ttt = math.sqrt(S3["r2"] / 3.0) / om_ttt["pB"]  # GeV^{-1}
dD_cornell_est = -om_ttt["M"] * (0.5 * sigma_str) * (3.0 * r_rms_ttt ** 3) / 3.0

assert om_ttt["D_tot"] > 5.0
assert om_ttt["D_tot"] - err_quad > 2.5
assert extreme_worst > 1.0

print(f"  Omega_ttt++ (6f pure QCD, J^P=3/2^+, strictly stable by >= {stab_ttt:.2f} GeV):")
print(f"    p_B = {om_ttt['pB']:.3f} GeV, alpha_s(p_B) = {om_ttt['a']:.5f}, |E_B^LO| = {om_ttt['EB']:.4f} GeV (Lambda/E_B = {0.3/om_ttt['EB']:.3f})")
print(f"    D_LO    = {om_ttt['D_LO']:+.4f}")
print(f"    NLO: CF_log={om_ttt['dD_CF']:+.4f}, CA_log={om_ttt['dD_CA']:+.4f}, Bethe={om_ttt['dD_Beth']:+.4f}, nf={om_ttt['dD_nf']:+.4f}, WI={om_ttt['dD_WI']:+.4f}")
print(f"    dD_NLO  = {om_ttt['dD_NLO']:+.4f}  (LO+NLO = {om_ttt['D_LO']+om_ttt['dD_NLO']:+.4f})")
print(f"    NP:  dM_<G^2>={om_ttt['dM_G2']*1000:.4f} MeV, glueball={om_ttt['dD_gb']:+.4f}, 2pi+sig={om_ttt['dD_2pi']:+.4f}, IR={om_ttt['dD_IR']:+.4f} (dD_NP={om_ttt['dD_NP']:+.4f})")
print(f"    Naive Cornell string check (sigma=0.18 GeV^2 all the way to r=0): {dD_cornell_est:+.4f}")
print(f"    CENTRAL D_mono(Omega_ttt++) = {om_ttt['D_tot']:+.3f} +/- {err_quad:.3f}  (scale pm{err_mu:.3f}, c_soft pm{err_c:.3f}, NP pm{err_np:.3f}, NNLO pm{err_nnlo:.3f}, rel pm{err_rel:.3f})")
print(f"    EXTREME simultaneous worst case = {extreme_worst:+.3f} > 0; critical c_tilde_soft to reach D=0 = {c_crit:.2f}")

print("\n  Comparison table across physical & asymptotic pure-QCD hadrons:")
print(f"  {'Hadron':28s} | {'p_B(GeV)':>8s} | {'as(pB)':>6s} | {'E_B(GeV)':>8s} | {'Lam/EB':>6s} | {'D_LO':>7s} | {'dD_NLO':>7s} | {'dD_NP':>8s} | {'D_tot':>8s}")
print("  " + "-" * 107)
rows = [
    ("Omega_ttt++ (6f, 3/2+)", om_ttt),
    ("T_b+ (6f, t bbar, 0-)", Tb),
    ("Omega_bbb- (5f, 3/2+)", eval_baryon(m_b, 4)),
    ("B_c+ (5f, c bbar, 0-)", eval_meson(m_b, m_c, 3)),
    ("Asymp Omega_QQQ (1 TeV)", eval_baryon(1000.0, 6)),
    ("Asymp Omega_QQQ (1 PeV)", eval_baryon(1e6, 6)),
    ("Asymp Q1Q2bar (1,1.01 TeV)", eval_meson(1000.0, 1010.0, 6)),
    ("Asymp Q1Q2bar (1,1.01 PeV)", eval_meson(1e6, 1.01e6, 6)),
]
for label, r in rows:
    print(f"  {label:28s} | {r['pB']:8.2f} | {r['a']:6.4f} | {r['EB']:8.3f} | {0.3/r['EB']:6.3f} | {r['D_LO']:+7.3f} | {r['dD_NLO']:+7.3f} | {r['dD_NP']:+8.3f} | {r['D_tot']:+8.3f}")

# Verify monotone asymptotic convergence to D_LO > 0 as m_Q -> inf
asymp_1T = rows[4][1]
asymp_1P = rows[5][1]
assert asymp_1P["D_tot"] > asymp_1T["D_tot"] > 6.0
assert abs(asymp_1P["dD_NP"]) < 1e-3
assert rows[7][1]["D_tot"] > rows[6][1]["D_tot"] > 1.9
assert abs(rows[7][1]["dD_NP"]) < 1e-3

elapsed = time.time() - t_start
banner(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
