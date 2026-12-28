#!/usr/bin/env python3
"""
Verification suite for PC-000239:
Demonstrating Non-Abelian Braiding of Majorana Modes in Semiconductor-Superconductor Wires
— 3-Mode Trivial ps-ABS Spoofing vs. 4-Mode Parity-Locking Obstruction & Certification Protocol.

Self-contained Python 3 script using ONLY stdlib + numpy + scipy (no network).
"""
import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"

import itertools
import time
import numpy as np
from scipy.linalg import eigh, expm
from scipy.optimize import brentq
from scipy.sparse import csc_matrix, lil_matrix
from scipy.sparse.linalg import eigsh
from scipy.special import erfc

# Physical constants
HBAR2_2ME = 38.0998212       # hbar^2 / (2 m_e) in meV * nm^2
HBAR_UEV_NS = 0.6582119569   # hbar in ueV * ns
HBAR_UEV_US = 6.582119569e-4 # hbar in ueV * us
KB_UEV_MK = 8.617333262e-2   # k_B in ueV / mK
KBT_50MK = KB_UEV_MK * 50.0  # 4.308667 ueV at T = 50 mK
E2_PER_UEV_AF = 1.602176634e5  # e^2 / (1 ueV) in aF

# Elementary Pauli and Clifford matrices
I2 = np.eye(2, dtype=complex)
X2 = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
Y2 = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
Z2 = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
PAULI_1Q = [I2, X2, Y2, Z2]
S_GATE = np.array([[1.0, 0.0], [0.0, 1j]], dtype=complex)
H_GATE = np.array([[1.0, 1.0], [1.0, -1.0]], dtype=complex) / np.sqrt(2.0)


def build_majoranas(n_dirac):
    """Construct 2*n_dirac Hermitian Majorana operators (2^n_dirac x 2^n_dirac) via Jordan-Wigner."""
    def kl(mats):
        out = mats[0]
        for m in mats[1:]:
            out = np.kron(out, m)
        return out
    G = []
    for j in range(n_dirac):
        G.append(kl([Z2] * j + [X2] + [I2] * (n_dirac - 1 - j)))
        G.append(kl([Z2] * j + [Y2] * 1 + [I2] * (n_dirac - 1 - j)))
    return G


# ==============================================================================
# PAULI TRANSFER MATRIX ENGINE FOR TWO-TETRON MEASUREMENT-BASED BRAIDING
# ==============================================================================
P4_BASIS = [np.kron(A, B) for A in PAULI_1Q for B in PAULI_1Q]


def _superop_to_ptm16(fn_4x4):
    M = np.zeros((16, 16), dtype=float)
    for b, Pb in enumerate(P4_BASIS):
        out = fn_4x4(Pb)
        for a, Pa in enumerate(P4_BASIS):
            M[a, b] = 0.25 * np.real(np.trace(Pa @ out))
    return M


def _ptm_1q(U):
    M = np.zeros((4, 4), dtype=float)
    for b, Pb in enumerate(PAULI_1Q):
        out = U @ Pb @ U.conj().T
        for a, Pa in enumerate(PAULI_1Q):
            M[a, b] = 0.5 * np.real(np.trace(Pa @ out))
    return M


def _ptm_depol1_A(p):
    d = np.ones(16)
    for i in range(4):
        for j in range(4):
            if i > 0:
                d[4 * i + j] = 1.0 - 4.0 * p / 3.0
    return np.diag(d)


def _ptm_depol1_B(p):
    d = np.ones(16)
    for i in range(4):
        for j in range(4):
            if j > 0:
                d[4 * i + j] = 1.0 - 4.0 * p / 3.0
    return np.diag(d)


def _ptm_depol2(p):
    """Two-qubit Pauli channel from arXiv:2502.12252 Eq. (A3)."""
    d = np.ones(16)
    for i in range(4):
        for j in range(4):
            if (i > 0) ^ (j > 0):
                d[4 * i + j] = 1.0 - 4.0 * p / 3.0
            elif i > 0 and j > 0:
                d[4 * i + j] = 1.0 - 8.0 * p / 9.0
    return np.diag(d)


def _ptm_Zrot_B(theta, sigma_theta):
    lam = np.exp(-2.0 * sigma_theta ** 2)
    c, s = lam * np.cos(2.0 * theta), lam * np.sin(2.0 * theta)
    M = np.eye(16)
    for i in range(4):
        M[4 * i + 1, 4 * i + 1] = c
        M[4 * i + 1, 4 * i + 2] = -s
        M[4 * i + 2, 4 * i + 1] = s
        M[4 * i + 2, 4 * i + 2] = c
    return M


MEAS_PTM = {}
for _name, _mat in [
    ("XI", np.kron(X2, I2)),
    ("YI", np.kron(Y2, I2)),
    ("ZZ+", np.kron(Z2, Z2)),
    ("ZZ-", np.kron(Z2, -Z2)),
    ("ZY+", np.kron(Z2, Y2)),
    ("ZY-", np.kron(Z2, -Y2)),
]:
    for _s in (+1, -1):
        _Pi = 0.5 * (np.eye(4, dtype=complex) + _s * _mat)
        MEAS_PTM[(_name, _s)] = _superop_to_ptm16(lambda r, P=_Pi: P @ r @ P)

CORR_PTM_B = {
    "I": np.diag([1.0, 1.0, 1.0, 1.0]),
    "X": np.diag([1.0, 1.0, -1.0, -1.0]),
    "Y": np.diag([1.0, -1.0, 1.0, -1.0]),
    "Z": np.diag([1.0, -1.0, -1.0, 1.0]),
}
PTM_S = _ptm_1q(S_GATE)
PTM_H = _ptm_1q(H_GATE)
PTM_SH = _ptm_1q(S_GATE @ H_GATE)
PTM_HS = _ptm_1q(H_GATE @ S_GATE)


def _corr_S(s):
    return "Z" if (1 + s[0] * s[1] * s[2]) // 2 == 1 else "I"


def _corr_H(s):
    # Target Y^((1+s0*s1*s2)/2) X H -> inverse Pauli is X Y^k (equivalent to Z if k=1 else X)
    return "Z" if (1 + s[0] * s[1] * s[2]) // 2 == 1 else "X"


def _corr_SH(s):
    a = (1 - s[1] * s[2]) // 2
    b = (1 - s[0] * s[2] * s[3]) // 2
    return {(0, 0): "I", (1, 0): "Z", (0, 1): "Y", (1, 1): "X"}[(a, b)]


def _corr_HS(s):
    a = (1 + s[0] * s[1] * s[3]) // 2
    b = (1 + s[1] * s[2]) // 2
    return {(0, 0): "I", (1, 0): "Z", (0, 1): "X", (1, 1): "Y"}[(a, b)]


def simulate_2tetron_ptm(
    seq_ops, corr_fn, pa, p1_A, p1_B, p2, q_lock,
    wiring="A", theta_Z=0.0, sig_Z=0.0, theta_id=0.0, sig_id=0.0
):
    """
    Exact 4x4 Pauli Transfer Matrix of the Pauli-corrected single-qubit channel on computational
    Tetron B for measurement sequence seq_ops (right-to-left execution order).
    wiring:
      'A': both ZZ and ZY use opposite-wire modes (p_Z = p_Y = P_outer)
      'B': ZZ uses opposite wire (p_Z = P_outer), ZY uses readout diagonal (p_Y = +1)
      'C': ZZ uses readout wire (p_Z = +1), ZY uses opposite diagonal (p_Y = P_outer)
    """
    D1A = _ptm_depol1_A(p1_A / 2.0)
    D1B = _ptm_depol1_B(p1_B / 2.0)
    D2 = _ptm_depol2(p2 / 2.0)
    RZ_ZZ = _ptm_Zrot_B(theta_Z / 2.0, sig_Z / np.sqrt(2.0))
    RZ_ID = _ptm_Zrot_B(theta_id / 2.0, sig_id / np.sqrt(2.0))

    E_init = np.zeros((16, 4))
    T_trA = np.zeros((4, 16))
    for j in range(4):
        E_init[0 * 4 + j, j] = 1.0
        E_init[1 * 4 + j, j] = 1.0  # auxiliary qubit A initialized in |+X>
        T_trA[j, 0 * 4 + j] = 1.0

    def step_ptm(op_name, s, pz, py):
        is_2q = op_name in ("ZZ", "ZY")
        key = op_name
        if op_name == "ZZ":
            key = "ZZ+" if pz > 0 else "ZZ-"
        elif op_name == "ZY":
            key = "ZY+" if py > 0 else "ZY-"
        N_m = (1.0 - pa) * MEAS_PTM[(key, s)] + pa * MEAS_PTM[(key, -s)]
        if is_2q:
            pre = D2 @ D1B @ D1A
            post = D1A @ D1B @ D2
            if op_name == "ZZ":
                pre = RZ_ZZ @ pre
                post = post @ RZ_ZZ
            return post @ N_m @ pre
        else:
            pre = RZ_ID @ D1B @ D1A
            post = D1A @ D1B @ RZ_ID
            return post @ N_m @ pre

    def run_sector(po):
        pz = po if wiring in ("A", "B") else +1
        py = po if wiring in ("A", "C") else +1
        cache = {(op, s): step_ptm(op, s, pz, py) for op in set(seq_ops) for s in (+1, -1)}
        M_tot = np.zeros((4, 4))
        for outcomes in itertools.product([+1, -1], repeat=len(seq_ops)):
            K = E_init
            for op, s in zip(seq_ops, outcomes):
                K = cache[(op, s)] @ K
            M_tot += CORR_PTM_B[corr_fn(outcomes)] @ (T_trA @ K)
        return M_tot

    wp, wm = 0.5 * (1.0 + q_lock), 0.5 * (1.0 - q_lock)
    M = wp * run_sector(+1)
    if wm > 0.0:
        M = M + wm * run_sector(-1)
    return M


def avg_gate_fid_from_ptm(M_chan, PTM_target):
    # F_proc = (1/4) Tr(PTM_target^T M_chan), F_avg = (2 F_proc + 1) / 3
    F_proc = 0.25 * np.trace(PTM_target.T @ M_chan)
    return (2.0 * F_proc + 1.0) / 3.0


def order_dist_from_ptms(M_SH, M_HS):
    # Trace distances on |+X>, |+Y>, |0> (=|+Z>) are 0.5 * ||b_SH - b_HS||_2
    Ds = [0.5 * np.linalg.norm(M_SH[1:, k] - M_HS[1:, k]) for k in (1, 2, 3)]
    return min(Ds), Ds


# ==============================================================================
# MICROSCOPIC 1D RASHBA-ZEEMAN-S-WAVE BDG SOLVER & 4-MAJORANA PROJECTION
# ==============================================================================
def build_wire_bdg_sparse(N, a_nm, m_eff, alpha_meVnm, mu_meV, Vz_meV, Delta_arr, V_arr):
    """
    1D tight-binding Rashba-Zeeman-s-wave BdG Hamiltonian in basis (c_up, c_dn, c_up^dag, c_dn^dag)
    per site, real symmetric with exact particle-hole symmetry C = tau_x K (C H C^-1 = -H).
    """
    t = HBAR2_2ME / (m_eff * a_nm ** 2)
    t_so = alpha_meVnm / (2.0 * a_nm)
    H = lil_matrix((4 * N, 4 * N), dtype=float)
    for i in range(N):
        b = 4 * i
        eps = 2.0 * t - mu_meV + V_arr[i]
        H[b + 0, b + 0] = eps
        H[b + 1, b + 1] = eps
        H[b + 0, b + 1] = Vz_meV
        H[b + 1, b + 0] = Vz_meV
        H[b + 2, b + 2] = -eps
        H[b + 3, b + 3] = -eps
        H[b + 2, b + 3] = -Vz_meV
        H[b + 3, b + 2] = -Vz_meV
        d = Delta_arr[i]
        H[b + 0, b + 3] = d
        H[b + 1, b + 2] = -d
        H[b + 3, b + 0] = d
        H[b + 2, b + 1] = -d
        if i < N - 1:
            bn = 4 * (i + 1)
            H[b + 0, bn + 0] = -t
            H[bn + 0, b + 0] = -t
            H[b + 1, bn + 1] = -t
            H[bn + 1, b + 1] = -t
            H[b + 2, bn + 2] = +t
            H[bn + 2, b + 2] = +t
            H[b + 3, bn + 3] = +t
            H[bn + 3, b + 3] = +t
            H[bn + 0, b + 1] = -t_so
            H[b + 1, bn + 0] = -t_so
            H[bn + 1, b + 0] = +t_so
            H[b + 0, bn + 1] = +t_so
            H[bn + 2, b + 3] = +t_so
            H[b + 3, bn + 2] = +t_so
            H[bn + 3, b + 2] = -t_so
            H[b + 2, bn + 3] = -t_so
    return csc_matrix(H)


def wire_4M_projection(H, N, a_nm, E_D_ueV=10.0, T_ueV=KBT_50MK):
    """
    Extract the 2 lowest positive-energy BdG modes (E1, E2), construct the Schrieffer-Wolff
    energy-filtered physical boundary Majorana basis (g1, tg1, tg2, g2), project H_BdG onto
    h_ab (in ueV), and compute exact fixed-M thermal outer-parity locking q_lock for a
    two-wire tetron made of identical wires.
    """
    evals, evecs = eigsh(H, k=6, sigma=0.0, which="LM")
    idx = np.argsort(evals)
    evals, evecs = evals[idx], evecs[:, idx]
    E1, E2, E3 = evals[3] * 1e3, evals[4] * 1e3, evals[5] * 1e3
    v1, v2 = evecs[:, 3], evecs[:, 4]

    def apply_C(v):
        w = v.reshape(N, 4)
        return np.column_stack([w[:, 2], w[:, 3], w[:, 0], w[:, 1]]).ravel()

    v1m, v2m = apply_C(v1), apply_C(v2)
    B = np.column_stack([
        (v1 + v1m) / np.sqrt(2.0),
        1j * (v1 - v1m) / np.sqrt(2.0),
        (v2 + v2m) / np.sqrt(2.0),
        1j * (v2 - v2m) / np.sqrt(2.0),
    ])
    S = np.real(B.conj().T @ B)
    se, sv = eigh(S)
    B = B @ (sv @ np.diag(1.0 / np.sqrt(se)) @ sv.T)

    # Energy-weighted (Schrieffer-Wolff) boundary operators at left/right 15% of wire
    w_E = np.array([1.0 / np.hypot(E_D_ueV, E1)] * 2 + [1.0 / np.hypot(E_D_ueV, E2)] * 2)
    Bw = B * w_E[None, :]
    n_end = max(2, int(round(0.15 * N)))
    P_L = np.zeros(4 * N)
    P_L[: 4 * n_end] = 1.0
    P_R = np.zeros(4 * N)
    P_R[-4 * n_end:] = 1.0

    GL = np.real(Bw.conj().T @ (P_L[:, None] * Bw))
    _, vecL = eigh(GL)
    c_g1 = vecL[:, -1]
    Q3 = vecL[:, :3]
    Bw3 = Bw @ Q3
    GR3 = np.real(Bw3.conj().T @ (P_R[:, None] * Bw3))
    _, vecR = eigh(GR3)
    c_g2 = Q3 @ vecR[:, -1]
    Q2 = Q3 @ vecR[:, :2]

    x_grid = np.repeat(np.arange(N) * a_nm, 4)
    B2 = B @ Q2
    X_pos2 = np.real(B2.conj().T @ (x_grid[:, None] * B2))
    _, vecX = eigh(X_pos2)
    c_tg1 = Q2 @ vecX[:, 0]
    c_tg2 = Q2 @ vecX[:, 1]
    O = np.column_stack([c_g1, c_tg1, c_tg2, c_g2])
    B_ord = B @ O

    H_4 = B_ord.conj().T @ (H @ B_ord)
    h_ueV = 0.5 * np.imag(H_4) * 1e3

    # Exact barrier-coupling ratio eta1, eta2 at outermost 30 nm
    n_bar = max(1, int(round(30.0 / a_nm)))
    wL = np.sqrt(np.sum(np.abs(B_ord[: 4 * n_bar, :]) ** 2, axis=0))
    wR = np.sqrt(np.sum(np.abs(B_ord[-4 * n_bar:, :]) ** 2, axis=0))
    eta1 = wL[1] / max(wL[0], 1e-15)
    eta2 = wR[2] / max(wR[3], 1e-15)
    x_pos = np.real(np.diag(B_ord.conj().T @ (x_grid[:, None] * B_ord)))

    # Exact 4-Majorana many-body thermal outer-parity locking q_lock (identical top & bottom wires, M=+1)
    G4 = [np.kron(X2, I2), np.kron(Z2, X2), np.kron(Z2, Y2), np.kron(Y2, I2)]
    H4m = np.zeros((4, 4), dtype=complex)
    for a in range(4):
        for b in range(a + 1, 4):
            H4m += 1j * h_ueV[a, b] * (G4[a] @ G4[b])
    Z_out = 1j * G4[0] @ G4[3]
    Z_hid = 1j * G4[1] @ G4[2]
    P_w = Z_out @ Z_hid

    evP, VP = eigh(P_w)
    res_p = {}
    for p in (+1, -1):
        Up = VP[:, evP * p > 0]
        Hp = Up.conj().T @ H4m @ Up
        Zh_p = Up.conj().T @ Z_hid @ Up
        ev, V = eigh(Hp)
        res_p[p] = (ev, np.real(np.diag(V.conj().T @ Zh_p @ V)))

    all_E, all_val = [], []
    for p in (+1, -1):
        ev, s = res_p[p]
        for i in range(2):
            for j in range(2):
                all_E.append(ev[i] + ev[j])
                all_val.append(s[i] * s[j])
    all_E, all_val = np.array(all_E), np.array(all_val)
    w = np.exp(-(all_E - np.min(all_E)) / T_ueV)
    w /= np.sum(w)
    qlock = float(np.sum(w * all_val))

    return dict(
        E1=E1, E2=E2, E3=E3,
        u1=abs(h_ueV[0, 1]), u2=abs(h_ueV[2, 3]),
        E0=abs(h_ueV[1, 2]), E12=abs(h_ueV[0, 3]),
        eta1=eta1, eta2=eta2, x_nm=x_pos, qlock=qlock, h_ueV=h_ueV,
    )


def gen_correlated_disorder(N, a_nm, sigma_meV, lc_nm, rng):
    if sigma_meV <= 0.0:
        return np.zeros(N)
    raw = rng.normal(0.0, 1.0, N)
    half = int(round(4.0 * lc_nm / a_nm))
    ks = np.arange(-half, half + 1) * a_nm
    kern = np.exp(-0.5 * (ks / lc_nm) ** 2)
    kern /= np.sqrt(np.sum(kern ** 2))
    V = np.convolve(raw, kern, mode="same")
    return V * (sigma_meV / np.std(V))


# ==============================================================================
# MAIN VERIFICATION SUITES
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-000239 VERIFICATION SUITE — NON-ABELIAN MAJORANA BRAIDING vs TRIVIAL ps-ABS")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # SUITE 1: PUBLISHED BASELINE VALIDATIONS
    # --------------------------------------------------------------------------
    print("\n[SUITE 1] Published Baseline Validations (2401.09549, 2507.08795, 2610.07169, 2502.12252, 2507.11039)")

    # 1a. Nature 2025 (arXiv:2401.09549) Eqs. (1)-(2) TQDI quantum capacitance
    def nature2025_CQ(ED_ueV, EM_ueV, tL_ueV, tR_ueV, phi, alpha=0.45, T_mK=50.0):
        kBT = KB_UEV_MK * T_mK
        pref = E2_PER_UEV_AF * (alpha ** 2)
        vals = {}
        for Z in (+1, -1):
            tC2 = tL_ueV ** 2 + tR_ueV ** 2 + 2.0 * Z * tL_ueV * tR_ueV * np.sin(phi)
            denom = np.sqrt((ED_ueV + 2.0 * Z * EM_ueV) ** 2 + 4.0 * tC2)
            vals[Z] = 0.0 if denom < 1e-14 else pref * (2.0 * tC2 / (denom ** 3)) * np.tanh(denom / (2.0 * kBT))
        return vals[+1], vals[-1], abs(vals[+1] - vals[-1])

    cp0, cm0, dcq0 = nature2025_CQ(0.9, 0.0, 1.5, 1.5, np.pi / 2.0)
    _, _, dcq0_pi = nature2025_CQ(0.9, 0.0, 1.5, 1.5, 0.0)
    _, _, dcq0_3pi2 = nature2025_CQ(0.9, 0.0, 1.5, 1.5, 3.0 * np.pi / 2.0)
    _, _, dcq3_0 = nature2025_CQ(0.0, 3.0, 1.29, 1.60, np.pi / 2.0)
    _, _, dcq3_shift = nature2025_CQ(6.0, 3.0, 1.29, 1.60, np.pi / 2.0)
    assert abs(dcq0 - dcq0_3pi2) < 1e-10 and dcq0_pi < 1e-12, "h/2e periodicity failed"
    assert 1000.0 < dcq0 < 2000.0, f"Expected ~1 fF scale, got {dcq0}"
    assert dcq3_shift > 2.0 * dcq3_0, "h/e zig-zag peak shift to ED=2*E_M failed"
    print(f"  1a. [2401.09549] Balanced TQDI dCQ(ED=0.9ueV, E_M=0) = {dcq0:.1f} aF (h/2e-periodic: dCQ(0)=0, dCQ(3pi/2)={dcq0_3pi2:.1f} aF)")
    print(f"      E_M=3 ueV zig-zag shift: dCQ(ED=0)={dcq3_0:.1f} aF -> dCQ(ED=2E_M=6ueV)={dcq3_shift:.1f} aF [PASS]")

    # 1b. Tetron X-lifetime (2507.08795 Eq. A2) & One-Sided Doublon (2610.07169 Eq. 5-6)
    def doublon_tau_us(E12, E34, delta, t1, t3, ED, phi, Sn0_GHz=0.05):
        H_noise = np.diag([0.5, -0.5, 0.5, -0.5])
        P_DL = np.diag([-1.0, -1.0, +1.0, +1.0])
        rates = []
        for M in (+1, -1):
            ep = E12 + E34 * M
            em = E12 - E34 * M
            am = t1 - 1j * t3 * np.exp(-1j * phi)
            ap = t1 + 1j * t3 * np.exp(-1j * phi)
            H = np.array([
                [ED / 2.0 - M * delta, am, -1j * em, 0.0],
                [np.conj(am), -ED / 2.0 - M * delta, 0.0, 1j * ep],
                [1j * em, 0.0, ED / 2.0 + M * delta, ap],
                [0.0, -1j * ep, np.conj(ap), -ED / 2.0 + M * delta],
            ], dtype=complex)
            _, V = eigh(H)
            pdl = np.real(np.diag(V.conj().T @ P_DL @ V))
            i_neg = np.where(pdl < 0)[0][0]
            i_pos = np.where(pdl > 0)[0][0]
            mat_el = abs(V[:, i_pos].conj().T @ H_noise @ V[:, i_neg]) ** 2
            rates.append(1000.0 * Sn0_GHz * mat_el)
        return 2.0 / (rates[0] + rates[1])

    tau_0 = doublon_tau_us(0.15, 0.85, 0.0, 2.0, 3.0, 4.0, np.pi / 2.0, 0.05)
    tau_4 = doublon_tau_us(0.15, 0.85, 4.0, 2.0, 3.0, 4.0, np.pi / 2.0, 0.05)
    tau_8 = doublon_tau_us(0.15, 0.85, 8.0, 2.0, 3.0, 4.0, np.pi / 2.0, 0.05)
    tau_20 = doublon_tau_us(0.15, 0.85, 20.0, 2.0, 3.0, 4.0, np.pi / 2.0, 0.05)
    assert tau_4 < tau_0, "Expected non-monotonic dip near delta=4 ueV (2610.07169 Fig. 9)"
    assert tau_8 > 10.0 * tau_0 and tau_20 > 1000.0 * tau_0, "Expected 10x-1000x enhancement"
    print(f"  1b. [2507.08795/2610.07169] Doublon tau: delta=0->{tau_0:.2f}us, delta=4->{tau_4:.2f}us (dip), "
          f"delta=8->{tau_8:.1f}us ({tau_8/tau_0:.0f}x), delta=20->{tau_20:.0f}us ({tau_20/tau_0:.0f}x) [PASS]")

    # 1c. Microsoft Roadmap (2502.12252) Eqs. (A20)-(A24) & Fig. 6 benchmark
    for nm, seq, cf, PTM_t in [
        ("S", ["XI", "ZZ", "YI", "XI"], _corr_S, PTM_S),
        ("H", ["XI", "ZY", "YI", "XI"], _corr_H, PTM_H),
        ("SH", ["XI", "ZZ", "ZY", "YI", "XI"], _corr_SH, PTM_SH),
        ("HS", ["XI", "ZY", "ZZ", "YI", "XI"], _corr_HS, PTM_HS),
    ]:
        M_id = simulate_2tetron_ptm(seq, cf, 0.0, 0.0, 0.0, 0.0, 1.0)
        assert abs(avg_gate_fid_from_ptm(M_id, PTM_t) - 1.0) < 1e-14, f"Ideal {nm} failed"
    M_S_fig6 = simulate_2tetron_ptm(["XI", "ZZ", "YI", "XI"], _corr_S, 0.01, 0.01, 0.01, 0.10, 1.0)
    F_S_fig6 = avg_gate_fid_from_ptm(M_S_fig6, PTM_S)
    assert abs(F_S_fig6 - 0.9020) < 1e-3
    print(f"  1c. [2502.12252] Ideal [S],[H],[SH],[HS] F_avg=1.000000; Fig. 6 benchmark (pa=p1=0.01, p2=0.10): F_S={F_S_fig6:.4f} [PASS]")

    # 1d. Nitsch et al. (2507.11039) imperfect-MBS double-braid similarity
    for eta in (0.0, 0.25, 0.5, 0.8):
        phi_eff = (np.pi / 4.0) * (1.0 - eta ** 2) / np.sqrt(1.0 + eta ** 2 + eta ** 4)
        S1 = np.sin(2.0 * phi_eff) ** 2
        S2 = np.sin((np.pi / 2.0) * np.sqrt((1.0 - eta ** 2) ** 3 / (1.0 - eta ** 6))) ** 2
        assert abs(S1 - S2) < 1e-14
    print("  1d. [2507.11039] Imperfect-MBS double-braid similarity S(U) identity verified to 1e-14 [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 2: EXACT 8-MAJORANA ALGEBRA & THERMAL CROSSOVER THEOREM (THEOREM 2A)
    # --------------------------------------------------------------------------
    print("\n[SUITE 2] Exact 8-Majorana Fock-Space Identities & Thermal Locking Crossover (Theorem 2A)")
    G8 = build_majoranas(4)
    g1, tg1, g2, tg2, g3, tg3, g4, tg4 = G8
    A1, A2, A3, A4 = 1j * g1 @ tg1, 1j * g2 @ tg2, 1j * g3 @ tg3, 1j * g4 @ tg4
    M_tot = A1 @ A2 @ A3 @ A4
    P_out = -g1 @ g2 @ g3 @ g4
    P_hid = -tg1 @ tg2 @ tg3 @ tg4
    Z_top, Z_bot = 1j * g1 @ g2, 1j * g3 @ g4
    X_23 = 1j * g2 @ g3

    assert np.allclose(P_out @ P_hid, M_tot)
    assert np.allclose(Z_top, P_out @ Z_bot)
    for Ak in (A1, A2, A3, A4):
        assert np.allclose(Ak @ P_out + P_out @ Ak, 0.0)
    assert np.allclose(Z_top @ P_out - P_out @ Z_top, 0.0)
    assert np.allclose(Z_bot @ P_out - P_out @ Z_bot, 0.0)

    # Complementary adiabatic braid identity
    B12 = expm((np.pi / 4.0) * g1 @ g2)
    B34 = expm((np.pi / 4.0) * g3 @ g4)
    assert np.allclose((B12 @ B34.conj().T).conj().T @ X_23 @ (B12 @ B34.conj().T), P_out @ X_23)
    assert np.allclose((B12 @ B34).conj().T @ X_23 @ (B12 @ B34), -P_out @ X_23)

    # Exact thermal outer-parity locking crossover formula in fixed-M subspace
    evM, VM = eigh(M_tot)
    U_Mp = VM[:, evM > 0]
    U_Mm = VM[:, evM < 0]

    def thermal_qlock_analytic(E0t, E0b, E12, E34, u_vals, M_val=+1, T_ueV=KBT_50MK):
        def wblock(E0, Eov, ua, ub, p):
            Ez, Ex = E0 + p * Eov, ua - p * ub
            E = np.hypot(Ez, Ex)
            Z = np.cosh(E / T_ueV)
            sz = -(Ez / E) * np.tanh(E / T_ueV) if E > 1e-14 else 0.0
            return Z, sz
        Ztp, stp = wblock(E0t, E12, u_vals[0], u_vals[1], +1)
        Ztm, stm = wblock(E0t, E12, u_vals[0], u_vals[1], -1)
        Zbp, sbp = wblock(E0b, E34, u_vals[2], u_vals[3], M_val)
        Zbm, sbm = wblock(E0b, E34, u_vals[2], u_vals[3], -M_val)
        return M_val * (Ztp * Zbp * stp * sbp + Ztm * Zbm * stm * sbm) / (Ztp * Zbp + Ztm * Zbm)

    max_err_th = 0.0
    for M_val, U_sub in [(+1, U_Mp), (-1, U_Mm)]:
        for (E0t, E0b, E12, E34, uv) in [
            (0.0, 0.0, 0.0, 0.0, [0.5, 0.7, 0.3, 0.9]),
            (30.0, 0.0, 0.2, 0.0, [0.1, 0.2, 0.3, 0.4]),
            (6.5, 4.2, 0.3, 0.5, [0.4, 0.9, 0.3, 1.1]),
            (30.0, 30.0, 0.15, 0.15, [0.01, 0.01, 0.01, 0.01]),
        ]:
            H8 = (
                uv[0] * A1 + uv[1] * A2 + uv[2] * A3 + uv[3] * A4
                + E0t * (1j * tg1 @ tg2) + E0b * (1j * tg3 @ tg4)
                + E12 * Z_top + E34 * Z_bot
            )
            Hs = U_sub.conj().T @ H8 @ U_sub
            Ps = U_sub.conj().T @ P_out @ U_sub
            ev, V = eigh(Hs)
            w = np.exp(-(ev - np.min(ev)) / KBT_50MK)
            w /= np.sum(w)
            q_num = float(np.sum(w * np.real(np.diag(V.conj().T @ Ps @ V))))
            q_ana = thermal_qlock_analytic(E0t, E0b, E12, E34, uv, M_val)
            max_err_th = max(max_err_th, abs(q_num - q_ana))
            if E0t == 0.0 or E0b == 0.0:
                assert abs(q_num) < 1e-14, "Single trivial wire must give q_lock = 0!"
    assert max_err_th < 1e-14
    print(f"  2a. Anticommutation {{i u_k g_k tg_k, P_out}}=0 & complementary braid identity verified [PASS]")
    print(f"  2b. Exact asymmetric thermal q_lock formula max error = {max_err_th:.2e}; hybrid 1-trivial-wire q_lock = 0.0 [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 3: ACTIVE POST-SELECTION LOOPHOLE CLOSURE (THEOREM 2B)
    # --------------------------------------------------------------------------
    print("\n[SUITE 3] Active Post-Selection Loophole Closure — Idle, Spectator & Backaction Laws (Theorem 2B)")
    u_vec = [0.11, 0.17, 0.23, 0.31]
    H_loc = u_vec[0] * A1 + u_vec[1] * A2 + u_vec[2] * A3 + u_vec[3] * A4
    t_test = 1.7
    Ut = expm(-1j * H_loc * t_test)
    max_err_idle = 0.0
    for M_val in (+1, -1):
        rho0 = (0.5 * (np.eye(16) + M_val * M_tot)) @ (0.5 * (np.eye(16) + P_out)) / 4.0
        p_num = float(np.real(np.trace((Ut @ rho0 @ Ut.conj().T) @ P_out)))
        p_ana = np.prod([np.cos(2.0 * uk * t_test) for uk in u_vec]) + M_val * np.prod([np.sin(2.0 * uk * t_test) for uk in u_vec])
        max_err_idle = max(max_err_idle, abs(p_num - p_ana))
    assert max_err_idle < 1e-14

    # Spectator precession during Z12 measurement vs topological invariance
    rho0_z = ((0.5 * (np.eye(16) + M_tot)) @ (0.5 * (np.eye(16) + P_out)) @ (0.5 * (np.eye(16) + Z_top))) / 2.0
    Ut_meas = expm(-1j * (15.0 * Z_top + H_loc) * t_test)
    p_spec_num = float(np.real(np.trace((Ut_meas @ rho0_z @ Ut_meas.conj().T) @ P_out)))
    p_spec_ana = np.cos(2.0 * u_vec[2] * t_test) * np.cos(2.0 * u_vec[3] * t_test)
    assert abs(p_spec_num - p_spec_ana) < 2e-3
    Ut_topo = expm(-1j * (15.0 * Z_top + 0.25 * Z_top + 0.35 * Z_bot) * t_test)
    p_topo_num = float(np.real(np.trace((Ut_topo @ rho0_z @ Ut_topo.conj().T) @ P_out)))
    assert abs(p_topo_num - 1.0) < 1e-14

    # Measurement-backaction leakage from weak hidden dot coupling eta_a, eta_b (at u=0!)
    rho0_mp = (0.5 * (np.eye(16) + M_tot)) @ (0.5 * (np.eye(16) + P_out)) / 4.0
    max_err_back = 0.0
    for ea, eb in [(0.05, 0.05), (0.15, 0.20), (0.5, 0.5), (1.0, 1.0)]:
        ga_e = (g1 + ea * tg1) / np.sqrt(1.0 + ea ** 2)
        gb_e = (g2 + eb * tg2) / np.sqrt(1.0 + eb ** 2)
        Om = 1j * ga_e @ gb_e
        Pip, Pim = 0.5 * (np.eye(16) + Om), 0.5 * (np.eye(16) - Om)
        rho1 = Pip @ rho0_mp @ Pip + Pim @ rho0_mp @ Pim
        p_num = float(np.real(np.trace(rho1 @ P_out)))
        p_ana = 1.0 - (ea ** 2 + eb ** 2) / ((1.0 + ea ** 2) * (1.0 + eb ** 2))
        max_err_back = max(max_err_back, abs(p_num - p_ana))
    assert max_err_back < 1e-14
    print(f"  3a. Exact idle precession max error = {max_err_idle:.2e} [PASS]")
    print(f"  3b. Spectator precession during Z12 meas: ps-ABS P_out={p_spec_num:.5f} (cos*cos={p_spec_ana:.5f}) vs Topo P_out={p_topo_num:.12f} [PASS]")
    print(f"  3c. Measurement-backaction P_out leakage Lambda_back(eta_a,eta_b) max error = {max_err_back:.2e} [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 4: EXACT CLOSED-FORM TWO-TETRON BRAIDING THEOREM & F<=2/3 CEILING (THEOREM 2C)
    # --------------------------------------------------------------------------
    print("\n[SUITE 4] Exact Closed-Form Two-Tetron Braiding Formulas & F <= 2/3 Ceiling (Theorem 2C)")
    rng = np.random.default_rng(2026)
    max_err_ptm = 0.0
    for _ in range(10):
        pa = rng.uniform(0.0, 0.15)
        p1A = rng.uniform(0.0, 0.15)
        p1B = rng.uniform(0.0, 0.15)
        p2 = rng.uniform(0.0, 0.20)
        ql = rng.uniform(0.0, 1.0)
        sig = rng.uniform(0.0, 0.5)

        a = 1.0 - 2.0 * pa
        d1A = 1.0 - 2.0 * p1A / 3.0
        d1B = 1.0 - 2.0 * p1B / 3.0
        d2s = 1.0 - 2.0 * p2 / 3.0
        d2t = 1.0 - 4.0 * p2 / 9.0
        lz = np.exp(-2.0 * sig ** 2)

        # Case A exact Pauli diagonals
        dS_a = np.array([ql * (a ** 3) * (d1A ** 4) * (d1B ** 8) * (d2t ** 2) * (lz ** 4),
                         ql * (a ** 3) * (d1A ** 4) * (d1B ** 8) * (d2t ** 2) * (lz ** 4),
                         (d1B ** 8) * (d2s ** 2)])
        dH_a = np.array([ql * (a ** 3) * (d1A ** 4) * (d1B ** 8) * (d2t ** 2) * (lz ** 1),
                         (d1B ** 8) * (d2s ** 2) * (lz ** 3),
                         ql * (a ** 3) * (d1A ** 4) * (d1B ** 8) * (d2t ** 2) * (lz ** 2)])
        dSH_a = np.array([ql * (a ** 3) * (d1A ** 6) * (d1B ** 10) * (d2t ** 4) * (lz ** 2),
                          ql * (a ** 3) * (d1A ** 6) * (d1B ** 10) * (d2t ** 4) * (lz ** 4),
                          (a ** 2) * (d1A ** 2) * (d1B ** 8) * (d2s ** 4) * (lz ** 2)])
        dHS_a = np.array([ql * (a ** 3) * (d1A ** 6) * (d1B ** 10) * (d2t ** 4) * (lz ** 4),
                          (a ** 2) * (d1A ** 2) * (d1B ** 8) * (d2s ** 4) * (lz ** 1),
                          ql * (a ** 3) * (d1A ** 6) * (d1B ** 10) * (d2t ** 4) * (lz ** 3)])

        MS = simulate_2tetron_ptm(["XI", "ZZ", "YI", "XI"], _corr_S, pa, p1A, p1B, p2, ql, "A", 0, sig, 0, sig)
        MH = simulate_2tetron_ptm(["XI", "ZY", "YI", "XI"], _corr_H, pa, p1A, p1B, p2, ql, "A", 0, sig, 0, sig)
        MSH = simulate_2tetron_ptm(["XI", "ZZ", "ZY", "YI", "XI"], _corr_SH, pa, p1A, p1B, p2, ql, "A", 0, sig, 0, sig)
        MHS = simulate_2tetron_ptm(["XI", "ZY", "ZZ", "YI", "XI"], _corr_HS, pa, p1A, p1B, p2, ql, "A", 0, sig, 0, sig)

        max_err_ptm = max(
            max_err_ptm,
            np.max(np.abs(np.diag(PTM_S.T @ MS)[1:] - dS_a)),
            np.max(np.abs(np.diag(PTM_H.T @ MH)[1:] - dH_a)),
            np.max(np.abs(np.diag(PTM_SH.T @ MSH)[1:] - dSH_a)),
            np.max(np.abs(np.diag(PTM_HS.T @ MHS)[1:] - dHS_a)),
        )
        _, Ds_num = order_dist_from_ptms(MSH, MHS)
        Ds_ana = [0.5 * np.hypot(dSH_a[k], dHS_a[k]) for k in range(3)]
        max_err_ptm = max(max_err_ptm, np.max(np.abs(np.array(Ds_num) - np.array(Ds_ana))))

    assert max_err_ptm < 1e-14

    # Verify exact trivial ps-ABS ceiling (q_lock = 0, noiseless!) across ALL 3 wiring topologies A, B, C
    for w_mode in ("A", "B", "C"):
        MSH_0 = simulate_2tetron_ptm(["XI", "ZZ", "ZY", "YI", "XI"], _corr_SH, 0, 0, 0, 0, 0.0, w_mode)
        MHS_0 = simulate_2tetron_ptm(["XI", "ZY", "ZZ", "YI", "XI"], _corr_HS, 0, 0, 0, 0, 0.0, w_mode)
        Fsh0 = avg_gate_fid_from_ptm(MSH_0, PTM_SH)
        Fhs0 = avg_gate_fid_from_ptm(MHS_0, PTM_HS)
        Dmin0, Ds0 = order_dist_from_ptms(MSH_0, MHS_0)
        assert abs(Fsh0 - 2.0 / 3.0) < 1e-14 and abs(Fhs0 - 2.0 / 3.0) < 1e-14
        assert abs(Dmin0) < 1e-14, f"Expected D_min=0 in wiring {w_mode}, got {Dmin0}"
        print(f"  4. Wiring {w_mode} (q_lock=0, noiseless): F_SH={Fsh0:.6f}, F_HS={Fhs0:.6f} (exact 2/3), D_order(X,Y,Z)={np.round(Ds0,4)}, D_min=0.0000 [PASS]")
    print(f"     Exact closed-form PTM & D_order formulas max error across 10 random 6-param sets = {max_err_ptm:.2e} [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 5: ADIABATIC 3-MODE SPOOFING (THEOREM 1) vs 4-MODE PARETO BOUND (THEOREM 2D)
    # --------------------------------------------------------------------------
    print("\n[SUITE 5] Adiabatic 3-Mode Spoofing (Theorem 1) vs. 4-Mode Complementary-Braid Pareto Bound (Theorem 2D)")
    # First cross-check exact SO(10) covariance evolution against exact 16D fixed-parity many-body evolution
    G10 = build_majoranas(5)
    M10 = (1j * G10[0] @ G10[1]) @ (1j * G10[2] @ G10[3]) @ (1j * G10[4] @ G10[5]) @ (1j * G10[6] @ G10[7]) @ (1j * G10[8] @ G10[9])
    evM10, VM10 = eigh(M10)
    UM10 = VM10[:, evM10 > 0]

    def q16(a, b):
        return UM10.conj().T @ (1j * G10[a] @ G10[b]) @ UM10

    def run_braid_so10(j_idx, k_idx, T_ns, u_vals, eta_vals, E0_vals, Eov_vals,
                       E0_dot=100.0, tc=100.0, n_steps=35, reverse=False):
        A_st = np.zeros((10, 10))
        def addp(a, b, v):
            A_st[a, b] += v
            A_st[b, a] -= v
        for m in range(4):
            addp(2 * m, 2 * m + 1, u_vals[m])
        addp(1, 3, E0_vals[0])
        addp(5, 7, E0_vals[1])
        addp(0, 2, Eov_vals[0])
        addp(4, 6, Eov_vals[1])

        A_ab = np.zeros((10, 10))
        A_ab[8, 9], A_ab[9, 8] = 1.0, -1.0
        A_j = np.zeros((10, 10))
        A_j[8, 2 * j_idx], A_j[2 * j_idx, 8] = 1.0, -1.0
        A_j[9, 2 * j_idx + 1], A_j[2 * j_idx + 1, 9] = -eta_vals[j_idx], eta_vals[j_idx]
        A_k = np.zeros((10, 10))
        A_k[8, 2 * k_idx], A_k[2 * k_idx, 8] = 1.0, -1.0
        A_k[9, 2 * k_idx + 1], A_k[2 * k_idx + 1, 9] = -eta_vals[k_idx], eta_vals[k_idx]
        if reverse:
            A_j, A_k = A_k, A_j
        dt = T_ns / n_steps
        R = np.eye(10)
        for leg in range(3):
            for s in range(n_steps):
                tau = (s + 0.5) / n_steps
                cdn, cup = 0.5 * (1.0 + np.cos(np.pi * tau)), 0.5 * (1.0 - np.cos(np.pi * tau))
                if leg == 0:
                    ed, tj, tk = E0_dot * cdn, tc * cup, 0.0
                elif leg == 1:
                    ed, tj, tk = 0.0, tc * cdn, tc * cup
                else:
                    ed, tj, tk = E0_dot * cup, 0.0, tc * cdn
                R = expm((2.0 * dt / HBAR_UEV_NS) * (A_st + ed * A_ab + tj * A_j + tk * A_k)) @ R
        return R

    # Cross-check SO(10) vs exact 16D many-body density-matrix evolution on a non-trivial ps-ABS point
    uv_chk, ev_chk = [0.235] * 4, [0.003] * 4
    H_st16 = sum(uv_chk[m] * q16(2 * m, 2 * m + 1) for m in range(4)) + 100.0 * q16(8, 9)
    ev16, V16 = eigh(H_st16)
    w16 = np.exp(-(ev16 - np.min(ev16)) / KBT_50MK)
    w16 /= np.sum(w16)
    rho_th16 = V16 @ np.diag(w16) @ V16.conj().T
    Pz16 = 0.5 * (np.eye(16) + q16(0, 2))
    Pd16 = 0.5 * (np.eye(16) - q16(8, 9))
    rho0_16 = Pz16 @ Pd16 @ rho_th16 @ Pd16 @ Pz16
    rho0_16 /= np.real(np.trace(rho0_16))
    # Build exact 16D unitary for B12
    U12_16 = np.eye(16, dtype=complex)
    Op0 = q16(8, 0) - ev_chk[0] * q16(9, 1)
    Op1 = q16(8, 2) - ev_chk[1] * q16(9, 3)
    dt_c = 0.12 / 35
    H_loc16 = sum(uv_chk[m] * q16(2 * m, 2 * m + 1) for m in range(4))
    for leg in range(3):
        for s in range(35):
            tau = (s + 0.5) / 35
            cdn, cup = 0.5 * (1.0 + np.cos(np.pi * tau)), 0.5 * (1.0 - np.cos(np.pi * tau))
            ed, tj, tk = [(100 * cdn, 100 * cup, 0), (0, 100 * cdn, 100 * cup), (100 * cup, 0, 100 * cdn)][leg]
            U12_16 = expm((-1j * dt_c / HBAR_UEV_NS) * (H_loc16 + ed * q16(8, 9) + tj * Op0 + tk * Op1)) @ U12_16
    R12_c = run_braid_so10(0, 1, 0.12, uv_chk, ev_chk, [0, 0], [0, 0], n_steps=35)
    M0_chk = np.zeros((10, 10))
    for a in range(10):
        for b in range(a + 1, 10):
            v = float(np.real(np.trace(rho0_16 @ q16(a, b))))
            M0_chk[a, b], M0_chk[b, a] = v, -v
    M1_so10 = R12_c @ M0_chk @ R12_c.T
    rho1_16 = U12_16 @ rho0_16 @ U12_16.conj().T
    err_so10 = max(abs(M1_so10[a, b] - np.real(np.trace(rho1_16 @ q16(a, b)))) for a in range(10) for b in range(a + 1, 10))
    assert err_so10 < 1e-12, f"SO(10) vs 16D mismatch: {err_so10}"
    print(f"  5a. SO(10) vs exact 16D many-body evolution cross-check max error = {err_so10:.2e} [PASS]")

    # Exact initial covariance matrix for trivial ps-ABS (E0=0) vs topological MZM (E0=100 ueV)
    def cov_init(u_val, E0_val, mode="Z12"):
        M0 = np.zeros((10, 10))
        M0[8, 9], M0[9, 8] = -1.0, +1.0
        if E0_val > 50.0:
            # Topological: inner modes gapped at E0 >> kBT -> P_hid = +1; with M10 = +1 and Q_ab = -1,
            # P_out = M10 * Q_ab * P_hid = -1 -> Z34 = -Z12, -i g1 g4 = -X23!
            M0[1, 3], M0[3, 1] = -1.0, +1.0
            M0[5, 7], M0[7, 5] = -1.0, +1.0
            if mode == "Z12":
                M0[0, 2], M0[2, 0] = +1.0, -1.0
                M0[4, 6], M0[6, 4] = -1.0, +1.0
            else:
                M0[2, 4], M0[4, 2] = +1.0, -1.0
                M0[0, 6], M0[6, 0] = -1.0, +1.0  # i g1 g4 = +P_out * X23 = -1 -> M0[0,6] = -1
        else:
            th = -np.tanh(u_val / KBT_50MK)
            if mode == "Z12":
                M0[0, 2], M0[2, 0] = +1.0, -1.0
                M0[4, 5], M0[5, 4] = th, -th
                M0[6, 7], M0[7, 6] = th, -th
            else:
                M0[2, 4], M0[4, 2] = +1.0, -1.0
                M0[0, 1], M0[1, 0] = th, -th
                M0[6, 7], M0[7, 6] = th, -th
        return M0

    # Topological reference at T_leg = 0.12 ns and 2*T_leg = 0.24 ns (two-speed invariance check)
    # Chiral complementary-braid witness: W_comp = 0.5 * |<X23>_{B12 B34^dag} - <X23>_{B12 B34}|
    # (cancels failed-braid identity leakage at large u while equaling |P_out| = 1 for topological MZMs)
    def eval_adiabatic_witness(T_leg, u_vals, eta_vals, E0_vals, Eov_vals, n_steps=35):
        R12 = run_braid_so10(0, 1, T_leg, u_vals, eta_vals, E0_vals, Eov_vals, n_steps=n_steps)
        R23 = run_braid_so10(1, 2, T_leg, u_vals, eta_vals, E0_vals, Eov_vals, n_steps=n_steps)
        R34 = run_braid_so10(2, 3, T_leg, u_vals, eta_vals, E0_vals, Eov_vals, n_steps=n_steps, reverse=False)
        R34d = run_braid_so10(2, 3, T_leg, u_vals, eta_vals, E0_vals, Eov_vals, n_steps=n_steps, reverse=True)
        M0Z = cov_init(u_vals[0], E0_vals[0], "Z12")
        M0X = cov_init(u_vals[0], E0_vals[0], "X23")
        MA = (R12 @ R23) @ M0Z @ (R12 @ R23).T
        MB = (R23 @ R12) @ M0Z @ (R23 @ R12).T
        MCp = (R12 @ R34d) @ M0X @ (R12 @ R34d).T
        MCm = (R12 @ R34) @ M0X @ (R12 @ R34).T
        F_ord = 0.5 * (max(0.0, MA[2, 4]) + max(0.0, MB[0, 4]))
        W_comp = 0.5 * abs(MCp[2, 4] - MCm[2, 4])
        return F_ord, W_comp, MCp[2, 4], MCm[2, 4]

    F_ord_t1, W_comp_t1, xp_t1, xm_t1 = eval_adiabatic_witness(0.12, [0.005] * 4, [1e-4] * 4, [97.2, 97.2], [0.171, 0.171])
    F_ord_t2, W_comp_t2, _, _ = eval_adiabatic_witness(0.24, [0.005] * 4, [1e-4] * 4, [97.2, 97.2], [0.171, 0.171])
    W_topo_2T = min(F_ord_t1, W_comp_t1, F_ord_t2, W_comp_t2)
    assert F_ord_t1 > 0.99 and W_comp_t1 > 0.99 and W_topo_2T > 0.99

    # Global 2D Pareto sweep over ALL (u, T_leg) for trivial ps-ABS (E0=0, eta=0.003)
    # T_grid spaced by 2^(1/3) so T_grid[it + 3] == 2 * T_grid[it] exactly (zero extra work for two-speed test!)
    u_grid = np.concatenate([[0.0], np.geomspace(0.01, 50.0, 22)])
    T_grid = 0.03 * (2.0 ** (np.arange(18) / 3.0))  # 0.030 ns to 1.524 ns
    Fo_grid = np.zeros((len(u_grid), len(T_grid)))
    Wc_grid = np.zeros((len(u_grid), len(T_grid)))
    best_3m, best_min_1T, best_prod_1T = 0.0, 0.0, 0.0
    best_3pt, best_1T_pt = None, None
    for iu, u in enumerate(u_grid):
        uv, ev = [u] * 4, [0.003] * 4
        M0Z, M0X = cov_init(u, 0.0, "Z12"), cov_init(u, 0.0, "X23")
        for it, T in enumerate(T_grid):
            R12 = run_braid_so10(0, 1, T, uv, ev, [0, 0], [0, 0], n_steps=24)
            R23 = run_braid_so10(1, 2, T, uv, ev, [0, 0], [0, 0], n_steps=24)
            R34 = run_braid_so10(2, 3, T, uv, ev, [0, 0], [0, 0], n_steps=24, reverse=False)
            R34d = run_braid_so10(2, 3, T, uv, ev, [0, 0], [0, 0], n_steps=24, reverse=True)
            MA = (R12 @ R23) @ M0Z @ (R12 @ R23).T
            MB = (R23 @ R12) @ M0Z @ (R23 @ R12).T
            MCp = (R12 @ R34d) @ M0X @ (R12 @ R34d).T
            MCm = (R12 @ R34) @ M0X @ (R12 @ R34).T
            F_ord = 0.5 * (max(0.0, MA[2, 4]) + max(0.0, MB[0, 4]))
            W_comp = 0.5 * abs(MCp[2, 4] - MCm[2, 4])
            Fo_grid[iu, it] = F_ord
            Wc_grid[iu, it] = W_comp
            if F_ord > best_3m:
                best_3m, best_3pt = F_ord, (u, T, W_comp)
            if min(F_ord, W_comp) > best_min_1T:
                best_min_1T, best_1T_pt = min(F_ord, W_comp), (u, T, F_ord, W_comp)
            if F_ord * W_comp > best_prod_1T:
                best_prod_1T = F_ord * W_comp

    # Two-speed ramp-invariant Pareto bound: min(F_ord(T), W_comp(T), F_ord(2T), W_comp(2T))
    best_min_2T, best_2T_pt = 0.0, None
    for iu, u in enumerate(u_grid):
        for it in range(len(T_grid) - 3):
            w2 = min(Fo_grid[iu, it], Wc_grid[iu, it], Fo_grid[iu, it + 3], Wc_grid[iu, it + 3])
            if w2 > best_min_2T:
                best_min_2T = w2
                best_2T_pt = (u, T_grid[it], Fo_grid[iu, it], Wc_grid[iu, it], Fo_grid[iu, it + 3], Wc_grid[iu, it + 3])

    assert best_3m > 0.98, "Theorem 1: Trivial ps-ABS must achieve >98% 3-mode order-reversal spoofing!"
    assert best_min_1T < 0.30 and best_prod_1T < 0.12, "Theorem 2D: Single-speed 4-mode chiral Pareto bound violated!"
    assert best_min_2T < 0.15, "Theorem 2D: Two-speed (T, 2T) 4-mode chiral Pareto bound violated!"
    print(f"  5b. Topological MZM (Vz=1.15 Vzc): T=0.12ns (F_ord={F_ord_t1:.4f}, W_chiral={W_comp_t1:.4f} [<X>={xp_t1:+.4f}/{xm_t1:+.4f}]), "
          f"2T=0.24ns (F_ord={F_ord_t2:.4f}, W_chiral={W_comp_t2:.4f}), W_2spd={W_topo_2T:.4f}")
    print(f"      Trivial ps-ABS max 3-mode spoofing: F_ord={best_3m:.4f} (at u={best_3pt[0]:.2f}ueV, T={best_3pt[1]:.3f}ns) with W_chiral={best_3pt[2]:.5f}")
    print(f"      Trivial ps-ABS single-speed chiral ceiling: max min(F_ord,W_chiral)={best_min_1T:.4f} (u={best_1T_pt[0]:.2f}ueV, T={best_1T_pt[1]:.3f}ns), max(F_ord*W_chiral)={best_prod_1T:.4f}")
    print(f"      Trivial ps-ABS two-speed (T,2T) chiral ceiling: max W_2spd={best_min_2T:.4f} (u={best_2T_pt[0]:.2f}ueV, T={best_2T_pt[1]:.3f}ns) vs Topo {W_topo_2T:.4f} [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 6: MICROSCOPIC BDG SMOOTH-BARRIER CROSSOVER & LOCAL PERTURBATION TEST
    # --------------------------------------------------------------------------
    print("\n[SUITE 6] Microscopic BdG Smooth-Barrier Crossover (1806.02801/2004.13070) & Local Perturbation Test")
    a_nm, L_nm = 10.0, 3000.0
    N = int(L_nm / a_nm)
    x = np.arange(N) * a_nm
    Delta0, mu = 0.25, 1.25
    Vzc = np.hypot(mu, Delta0)
    V_vuik = 1.5 * (np.exp(-(x / 200.0) ** 2) + np.exp(-((L_nm - a_nm - x) / 200.0) ** 2))
    Delta_unif = np.full(N, Delta0)

    print(f"  {'Vz/Vzc':>6s} | {'E1(ueV)':>7s} {'E2(ueV)':>7s} | {'u1(ueV)':>7s} {'E0(ueV)':>7s} {'eta1':>7s} | {'q_lock':>8s} {'F_SH':>7s} {'D_min':>7s}")
    for ratio in [0.65, 0.80, 0.90, 0.95, 1.02, 1.15, 1.35]:
        H = build_wire_bdg_sparse(N, a_nm, 0.03, 40.0, mu, ratio * Vzc, Delta_unif, V_vuik)
        r = wire_4M_projection(H, N, a_nm)
        ql = abs(r["qlock"])
        Fsh = (2.0 + ql) / 3.0
        Dmin = ql / np.sqrt(2.0)
        print(f"  {ratio:6.2f} | {r['E1']:7.3f} {r['E2']:7.2f} | {r['u1']:7.3f} {r['E0']:7.2f} {r['eta1']:7.4f} | {ql:8.5f} {Fsh:7.4f} {Dmin:7.4f}")
        if ratio <= 0.95:
            assert ql < 0.01 and Fsh < 0.670, f"Trivial ps-ABS at {ratio} should stay near 2/3 ceiling"
        if ratio >= 1.02:
            assert ql > 0.99 and Fsh > 0.995, f"Topological MZM at {ratio} should saturate q_lock -> 1"

    # Local end-barrier perturbation test (dV_loc = 0 vs 300 ueV at x=300 nm)
    bump = np.exp(-((x - 300.0) / 40.0) ** 2)
    r_abs0 = wire_4M_projection(build_wire_bdg_sparse(N, a_nm, 0.03, 40.0, mu, 0.95 * Vzc, Delta_unif, V_vuik), N, a_nm)
    r_abs3 = wire_4M_projection(build_wire_bdg_sparse(N, a_nm, 0.03, 40.0, mu, 0.95 * Vzc, Delta_unif, V_vuik + 0.300 * bump), N, a_nm)
    r_top0 = wire_4M_projection(build_wire_bdg_sparse(N, a_nm, 0.03, 40.0, mu, 1.15 * Vzc, Delta_unif, V_vuik), N, a_nm)
    r_top3 = wire_4M_projection(build_wire_bdg_sparse(N, a_nm, 0.03, 40.0, mu, 1.15 * Vzc, Delta_unif, V_vuik + 0.300 * bump), N, a_nm)
    assert r_abs3["u1"] > 4.0 * r_abs0["u1"] and abs(r_abs3["qlock"]) < 0.01
    assert abs(r_top3["qlock"]) > 0.9999 and r_top3["E1"] / 2.0 < 0.25
    print(f"  6b. Local perturbation (dV=300ueV at x=300nm): ps-ABS u1 {r_abs0['u1']:.3f}->{r_abs3['u1']:.3f}ueV ({r_abs3['u1']/r_abs0['u1']:.1f}x, q={abs(r_abs3['qlock']):.4f}) "
          f"| Topo E_M {r_top0['E1']/2:.3f}->{r_top3['E1']/2:.3f}ueV (q={abs(r_top3['qlock']):.6f}) [PASS]")

    # --------------------------------------------------------------------------
    # SUITE 7: PUBLISHED InAs-Al & InAs-Pb HARDWARE THRESHOLDS & DISORDER ENSEMBLES
    # --------------------------------------------------------------------------
    print("\n[SUITE 7] Published InAs-Al (2401.09549/2507.08795) & InAs-Pb (2606.03884/2610.07169) Thresholds & Disorder")

    # 7a. Clean length scaling & coherence length extraction
    for mat, D_ind, alpha_so, mu_m, L_list in [
        ("InAs-Al", 0.110, 10.0, 0.30, [2.5, 3.5, 5.0, 7.0]),
        ("InAs-Pb", 0.570, 14.0, 0.80, [2.0, 3.5, 5.0, 7.0]),
    ]:
        Vz_m = 1.45 * np.hypot(mu_m, D_ind)
        EMs, E2s, qls = [], [], []
        for L_um in L_list:
            a = 15.0
            Nw = int(round(L_um * 1000.0 / a))
            H = build_wire_bdg_sparse(Nw, a, 0.026, alpha_so, mu_m, Vz_m, np.full(Nw, D_ind), np.zeros(Nw))
            r = wire_4M_projection(H, Nw, a)
            EMs.append(r["E1"] / 2.0)
            E2s.append(r["E2"])
            qls.append(abs(r["qlock"]))
        # Log-linear fit of E_M vs L -> effective coherence length xi_eff
        slope = np.polyfit(L_list, np.log(np.maximum(EMs, 1e-8)), 1)[0]
        xi_eff = -1.0 / slope
        assert all(q > 0.99 for q in qls)
        print(f"  7a. Clean {mat} (Delta={D_ind*1e3:.0f}ueV, alpha={alpha_so:.0f}meV*nm): xi_eff={xi_eff:.2f}um | "
              + ", ".join(f"L={L:.1f}um:E_M={em:.4f}ueV" for L, em in zip(L_list, EMs)))

    # 7b. Microscopic disorder ensemble (lc=20 nm, 16 realizations per point, L=3.5 um)
    rng_d = np.random.default_rng(42)
    crit_dis = {}
    for mat, D_ind, alpha_so, mu_m, sigmas in [
        ("InAs-Al", 0.110, 10.0, 0.30, [0.0, 0.25, 0.50, 0.90]),
        ("InAs-Pb", 0.570, 14.0, 0.80, [0.0, 0.50, 1.00, 1.40, 1.80]),
    ]:
        a = 15.0
        Nw = int(round(3500.0 / a))
        Vz_m = 1.45 * np.hypot(mu_m, D_ind)
        print(f"  7b. Disordered {mat} (L=3.5um, lc=20nm, 16 realizations):")
        mean_qs = []
        for sig in sigmas:
            n_r = 1 if sig == 0.0 else 16
            ems, e2s, qs = [], [], []
            for _ in range(n_r):
                Vd = gen_correlated_disorder(Nw, a, sig, 20.0, rng_d)
                H = build_wire_bdg_sparse(Nw, a, 0.026, alpha_so, mu_m, Vz_m, np.full(Nw, D_ind), Vd)
                r = wire_4M_projection(H, Nw, a)
                ems.append(r["E1"] / 2.0)
                e2s.append(r["E2"])
                qs.append(abs(r["qlock"]))
            mq = float(np.mean(qs))
            mean_qs.append(mq)
            print(f"      sigma_V={sig:4.2f}meV | med E_M={np.median(ems):7.4f}ueV | med E2={np.median(e2s):6.2f}ueV | mean q_lock={mq:.4f} | frac(q>0.5)={np.mean(np.array(qs)>0.5):.2f}")
        # Interpolate critical disorder sigma_{V,c} where mean q_lock crosses 0.5
        sig_c = float(np.interp(0.5, mean_qs[::-1], sigmas[::-1]))
        crit_dis[mat] = sig_c
        print(f"      -> Critical disorder threshold sigma_{{V,c}} (mean q_lock=0.5) = {sig_c:.2f} meV")
    assert crit_dis["InAs-Pb"] > 2.0 * crit_dis["InAs-Al"], "InAs-Pb must have >2x disorder tolerance vs InAs-Al"

    # 7c. Exact critical splitting-noise bounds & hardware scenario predictions
    def F_SH_analytic(pa, p1, p2, ql, sig_th):
        a = 1.0 - 2.0 * pa
        d1 = 1.0 - 2.0 * p1 / 3.0
        d2s = 1.0 - 2.0 * p2 / 3.0
        d2t = 1.0 - 4.0 * p2 / 9.0
        lz = np.exp(-2.0 * sig_th ** 2)
        return 0.5 + (ql * (a ** 3) * (d1 ** 16) * (d2t ** 4) * (lz ** 2 + lz ** 4)
                      + (a ** 2) * (d1 ** 10) * (d2s ** 4) * (lz ** 2)) / 6.0

    print("  7c. Exact critical splitting-noise threshold sigma_EM_max to surpass F_SH > 2/3:")
    for label, tau_m, snr1, p1, p2 in [
        ("InAs-Al current (SNR=1.35/us^1/2, tau_m=2us)", 2.0, 1.35, 0.01, 0.03),
        ("InAs-Pb current (SNR=1.50/us^1/2, tau_m=2us)", 2.0, 1.50, 0.005, 0.02),
        ("Next-gen 2x SNR (SNR=3.00/us^1/2, tau_m=1us)", 1.0, 3.00, 0.001, 0.01),
    ]:
        pa = 0.5 * erfc(snr1 * np.sqrt(tau_m) / np.sqrt(2.0))
        sc = brentq(lambda s: F_SH_analytic(pa, p1, p2, 1.0, s) - 2.0 / 3.0, 0.0, 5.0)
        s80 = brentq(lambda s: F_SH_analytic(pa, p1, p2, 1.0, s) - 0.80, 0.0, 5.0)
        print(f"      {label:46s} | beat 2/3: sig_EM < {sc*HBAR_UEV_US/tau_m*1e3:.3f} neV | F>0.80: sig_EM < {s80*HBAR_UEV_US/tau_m*1e3:.3f} neV")

    # Exact one-sided tetron (2610.07169) bridge-locking & effective splitting from Theorem 2A
    ql_1s_20 = abs(thermal_qlock_analytic(20.0, 20.0, 0.0, 0.0, [0.05] * 4, +1, KBT_50MK))
    ql_1s_3 = abs(thermal_qlock_analytic(3.0, 3.0, 0.0, 0.0, [0.05] * 4, +1, KBT_50MK))
    Eeff_1s_Pb = (0.05 ** 2) / 20.0  # E12*E34/delta = 0.125 neV = 1.25e-4 ueV
    print(f"  7d. One-sided InAs-Pb (2610.07169, E_M=50neV): bridge delta=20ueV -> q_lock={ql_1s_20:.5f}, E_eff={Eeff_1s_Pb*1e3:.3f}neV "
          f"(warning: weak bridge delta=3ueV -> thermal unlock q_lock={ql_1s_3:.4f}!)")

    print("  7e. Hardware scenario forecast (frame-calibrated [SH]/[HS] fidelity & D_min; 30% quasistatic sig_EM = 0.30*E_M):")
    hw_cases = [
        ("InAs-Al 2-sided (2507.08795, L=3.5um, E_M=150neV)",     2.0, 1.35, 14.5,    0.05, 0.30 * 0.150,       0.996),
        ("InAs-Al 2-sided (1% noise floor, sig_EM=1.5neV)",      2.0, 1.35, 14.5,    0.05, 0.01 * 0.150,       0.996),
        ("InAs-Pb 2-sided (2606.03884, L=3.5um, E_M=50neV)",     2.0, 1.50, 180.0,   0.03, 0.30 * 0.050,       1.000),
        ("InAs-Pb 2-sided (1% noise floor, sig_EM=0.5neV)",      2.0, 1.50, 180.0,   0.03, 0.01 * 0.050,       1.000),
        ("One-sided InAs-Pb (2610.07169, L=3.5um, d=20ueV)",     2.0, 1.50, 5000.0,  0.02, 0.30 * Eeff_1s_Pb,  ql_1s_20),
        ("One-sided InAs-Pb (weak bridge d=3ueV, unlocked!)",    2.0, 1.50, 180.0,   0.02, 0.30 * (0.05**2/3), ql_1s_3),
        ("Extended InAs-Pb (L=7.0um, E_M=0.1neV, tau=2us)",      2.0, 1.50, 20000.0, 0.02, 0.30 * 1e-4,        1.000),
        ("Extended InAs-Pb + 2xSNR (L=7.0um, tau=1us)",          1.0, 3.00, 20000.0, 0.01, 0.30 * 1e-4,        1.000),
        ("Trivial 8-qMZM ps-ABS (unlocked, noiseless)",          2.0, np.inf, np.inf, 0.00, 0.0,              0.000),
    ]
    res_hw = {}
    for nm, tau_m, snr1, tlife, p2, sigEM, ql in hw_cases:
        pa = 0.0 if np.isinf(snr1) else 0.5 * erfc(snr1 * np.sqrt(tau_m) / np.sqrt(2.0))
        p1 = 0.0 if np.isinf(tlife) else 0.75 * (1.0 - np.exp(-tau_m / tlife))
        sig_th = (sigEM * tau_m) / HBAR_UEV_US
        MSH = simulate_2tetron_ptm(["XI", "ZZ", "ZY", "YI", "XI"], _corr_SH, pa, p1, p1, p2, ql, "A", 0.0, sig_th, 0.0, sig_th)
        MHS = simulate_2tetron_ptm(["XI", "ZY", "ZZ", "YI", "XI"], _corr_HS, pa, p1, p1, p2, ql, "A", 0.0, sig_th, 0.0, sig_th)
        Fsh = avg_gate_fid_from_ptm(MSH, PTM_SH)
        Fhs = avg_gate_fid_from_ptm(MHS, PTM_HS)
        Dmin, _ = order_dist_from_ptms(MSH, MHS)
        res_hw[nm] = (Fsh, Fhs, Dmin)
        flag = "CERTIFIED (>2/3)" if (Fsh > 2.0 / 3.0 and Fhs > 2.0 / 3.0 and Dmin > 0.1) else "BELOW CEILING"
        print(f"      {nm:51s} | F_SH={Fsh:.4f}, F_HS={Fhs:.4f}, D_min={Dmin:.4f} | {flag}")

    assert res_hw["InAs-Al 2-sided (2507.08795, L=3.5um, E_M=150neV)"][0] < 2.0 / 3.0
    assert res_hw["InAs-Al 2-sided (1% noise floor, sig_EM=1.5neV)"][0] < 2.0 / 3.0
    assert res_hw["InAs-Pb 2-sided (2606.03884, L=3.5um, E_M=50neV)"][0] < 2.0 / 3.0
    assert res_hw["InAs-Pb 2-sided (1% noise floor, sig_EM=0.5neV)"][0] < 2.0 / 3.0
    assert res_hw["One-sided InAs-Pb (2610.07169, L=3.5um, d=20ueV)"][0] > 0.80
    assert res_hw["One-sided InAs-Pb (weak bridge d=3ueV, unlocked!)"][0] < 2.0 / 3.0
    assert res_hw["Extended InAs-Pb (L=7.0um, E_M=0.1neV, tau=2us)"][0] > 0.90
    assert abs(res_hw["Trivial 8-qMZM ps-ABS (unlocked, noiseless)"][0] - 2.0 / 3.0) < 1e-14

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
