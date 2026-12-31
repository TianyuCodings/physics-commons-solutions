#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-1284:
Nuclear-quadrupole spin-change rates in ultracold four-atom complexes.

Self-contained offline verification using only Python stdlib, numpy, and scipy.
Reproduces every analytical identity, multi-ensemble symplectic 4-atom DIM
trajectory spectral density (with independent-ensemble statistical uncertainties),
multi-block coupled GOE RMT simulation, 16-isotopologue rate/timescale/
probability/sensitivity table (marking direct-DIM vs scaled/assumed species),
electric-field J-mixing cascade threshold, and comparison against NSR, tensor c_3,
and an illustrative non-narrowed homonuclear scalar c_4 spin-exchange contrast.
"""

import os

# Prevent BLAS thread oversubscription on high-core-count hosts
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

from concurrent.futures import ProcessPoolExecutor
import math
import time
import numpy as np
from scipy import special

# ==============================================================================
# Physical constants (CODATA 2018)
# ==============================================================================
HBAR = 1.054571817e-34            # J s
H_PLANCK = 2.0 * np.pi * HBAR     # J s
KB = 1.380649e-23                 # J / K
EH = 4.3597447222071e-18          # J (Hartree)
AU_TIME_S = HBAR / EH             # s (~2.4188843e-17 s)
AU_TIME_FS = AU_TIME_S * 1e15     # fs (~0.024188843 fs)
BOHR_PER_ANG = 1.0 / 0.529177210903
HARTREE_PER_CM1 = 1.0 / 219474.63136320
ME_PER_AMU = 1822.888486209
MU_N_HZ_PER_G = 762.25932291      # mu_N / h in Hz / Gauss


# ==============================================================================
# Exact angular momentum & rank-2 nuclear-quadrupole spin helpers
# ==============================================================================
def wigner3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol for integer arguments (Racah formula)."""
    if m1 + m2 + m3 != 0 or not (abs(j1 - j2) <= j3 <= j1 + j2):
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    f = math.factorial
    tri = (f(j1 + j2 - j3) * f(j1 - j2 + j3) * f(-j1 + j2 + j3)
           / f(j1 + j2 + j3 + 1))
    t_min = max(0, j2 - j3 - m1, j1 - j3 + m2)
    t_max = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (f(t) * f(j3 - j2 + t + m1) * f(j3 - j1 + t - m2)
                 * f(j1 + j2 - j3 - t) * f(j1 - t - m1) * f(j2 - t + m2))
        s += ((-1) ** t) / denom
    pref = math.sqrt(tri * f(j1 + m1) * f(j1 - m1) * f(j2 + m2) * f(j2 - m2)
                     * f(j3 + m3) * f(j3 - m3))
    return ((-1) ** (j1 - j2 - m3)) * pref * s


def spin_quadrupole_tensors(I):
    """Return spherical rank-2 spin tensors T^(2)_q = [I x I]^(2)_q and m grid."""
    dim = int(round(2 * I + 1))
    m_vals = np.arange(I, -I - 0.5, -1.0)
    Iz = np.diag(m_vals)
    Ip = np.zeros((dim, dim), dtype=complex)
    for idx in range(dim - 1):
        m = m_vals[idx + 1]
        Ip[idx, idx + 1] = np.sqrt(I * (I + 1.0) - m * (m + 1.0))
    Im = Ip.T.conj()
    Ix = 0.5 * (Ip + Im)
    Iy = -0.5j * (Ip - Im)
    Ip1 = -(Ix + 1j * Iy) / np.sqrt(2.0)
    I0 = Iz
    Im1 = (Ix - 1j * Iy) / np.sqrt(2.0)
    T = {
        2: Ip1 @ Ip1,
        1: (Ip1 @ I0 + I0 @ Ip1) / np.sqrt(2.0),
        0: (Ip1 @ Im1 + 2.0 * (I0 @ I0) + Im1 @ Ip1) / np.sqrt(6.0),
        -1: (Im1 @ I0 + I0 @ Im1) / np.sqrt(2.0),
        -2: Im1 @ Im1,
    }
    return T, m_vals


def S_off_formula(I, m):
    """Exact off-diagonal rank-2 spin factor S_off(I, m) = sum_{m'!=m} |c|^2 / (pi (eQq)^2)."""
    num = I * (I + 1.0) * (2.0 * I - 1.0) * (2.0 * I + 3.0) - (3.0 * m * m - I * (I + 1.0)) ** 2
    return num / (20.0 * I * I * (2.0 * I - 1.0) ** 2)


def S_diag_formula(I, m):
    """Exact diagonal (Delta m = 0) rank-2 spin factor S_diag(I, m) = |c_0|^2 / (pi (eQq)^2)."""
    return (3.0 * m * m - I * (I + 1.0)) ** 2 / (20.0 * I * I * (2.0 * I - 1.0) ** 2)


def P_porter_thomas_flux(Xi):
    """Exact flux-weighted single-channel Porter-Thomas spin-change probability."""
    Xi = np.asarray(Xi, dtype=float)
    z = np.sqrt(Xi / 2.0)
    return Xi * (1.0 - np.sqrt(np.pi) * z * special.erfcx(z))


def P_porter_thomas_unweighted(Xi):
    """Exact unweighted single-resonance Porter-Thomas average E[Xi/(Xi + x)]."""
    Xi = np.asarray(Xi, dtype=float)
    z = np.sqrt(Xi / 2.0)
    return np.sqrt(np.pi) * z * special.erfcx(z)


def mean_sem(arr):
    """Return (mean, standard error of the mean) for a 1D array of independent ensembles."""
    a = np.asarray(arr, dtype=float)
    return float(np.mean(a)), float(np.std(a, ddof=1) / np.sqrt(len(a)))


# ==============================================================================
# SUITE 1: Exact Reproduction & Diagnosis of Man et al. (PRL 2022, arXiv:2203.13598)
# ==============================================================================
def suite_1_man_diagnosis():
    print("=" * 92)
    print("SUITE 1: Exact Reproduction & Error Diagnosis of Man et al. (arXiv:2203.13598)")
    print("=" * 92)

    # Man et al. Table II (DIM tau_stick) & Table IV (S_Y2(0,0) in hbar/Eh) & Sec. VI (eQq):
    cases = [
        ("RbCs (dm=-1, DIM 1869 us)", -779e3, 1.0 / 10.0, 2932.0, 1869e-6, 0.05856),
        ("RbCs (dm=-2, DIM 1869 us)", -779e3, 1.0 / 10.0, 2949.0, 1869e-6, 0.05873),
        ("RbCs (dm=-1, Chr  253 us)", -779e3, 1.0 / 10.0, 2932.0,  253e-6, 0.02155),
        ("NaK  (dm=-1, DIM 18.5 us)",  899e3, 3.0 / 80.0, 1153.0, 18.5e-6, 0.00258),
        ("NaK  (dm=-2, DIM 18.5 us)",  899e3, 3.0 / 280., 1144.0, 18.5e-6, 0.00137),
        ("NaK  (dm=-1, Chr 5.96 us)",  899e3, 3.0 / 80.0, 1153.0, 5.96e-6, 0.00147),
    ]
    for label, eQq_Hz, csq_pi, SY2_au, tau_s, expected_man in cases:
        S_Y2_s = SY2_au * AU_TIME_S
        c_Hz_sq = (eQq_Hz ** 2) * csq_pi * np.pi
        X = 2.0 * np.pi * c_Hz_sq * tau_s * S_Y2_s
        Omega_man = np.sqrt((216.0 / 10.0) * X)
        Omega_exact = np.sqrt((36.0 / 5.0) * X)
        Gamma_1ch = 8.0 * (np.pi ** 3) * c_Hz_sq * S_Y2_s
        Xi_1ch = Gamma_1ch * tau_s
        assert abs(Omega_man - expected_man) < 2e-4
        assert abs(Omega_man / Omega_exact - np.sqrt(3.0)) < 1e-12
        assert abs(Xi_1ch / (Omega_exact ** 2) - (5.0 * np.pi ** 2 / 9.0)) < 1e-12
        print(f"  {label:28s}: Omega_Man={Omega_man:.5f}, Omega_exact={Omega_exact:.5f}, "
              f"Gamma_1ch={Gamma_1ch:.3f} s^-1, Xi_1ch={Xi_1ch:.6f}")

    assert abs(1869.0 / 253.0 - 7.38735) < 1e-4
    assert abs(2949.0 * AU_TIME_FS - 71.33) < 0.05
    assert abs(1150.0 * AU_TIME_FS - 27.82) < 0.05
    print("  [PASS] Man et al. Table I/IV & Eq. (28)/(30) reproduced; 3x variance & 7.39x DIM-DOS discrepancies verified.")


# ==============================================================================
# SUITE 2: Exact Wigner-3j Feingold-Peres Theorem & J-Independence Sum Rule
# ==============================================================================
def suite_2_wigner3j_feingold_peres():
    print("\n" + "=" * 92)
    print("SUITE 2: Exact Wigner-3j Feingold-Peres Theorem (Chaotic Rotor Check)")
    print("=" * 92)
    rng = np.random.default_rng(12345)
    N_vib = 40

    def rand_orth(n):
        Q, _ = np.linalg.qr(rng.normal(size=(n, n)))
        return Q

    v_op = rand_orth(N_vib)
    max_err = 0.0
    test_channels = [
        (0, 0, 0, 2), (0, 0, 1, 2), (0, 0, 2, 2),
        (1, 0, 1, 1), (1, 0, 1, 2), (1, 0, 1, 3),
        (1, 1, 1, 2), (1, 1, 1, 3), (2, 0, 2, 2), (2, 0, 2, 4),
    ]
    for J, M, q, Jp in test_channels:
        Mp = M + q
        dimJ = (2 * J + 1) * N_vib
        dimJp = (2 * Jp + 1) * N_vib
        M_op = np.zeros((dimJp, dimJ))
        Ks = list(range(-J, J + 1))
        Kps = list(range(-Jp, Jp + 1))
        wM = wigner3j(J, 2, Jp, M, q, -Mp)
        for iK, K in enumerate(Ks):
            if K in Kps:
                iKp = Kps.index(K)
                wK = wigner3j(J, 2, Jp, -K, 0, K)
                fac = np.sqrt((2 * J + 1) * (2 * Jp + 1)) * ((-1) ** (Mp - K)) * wM * wK
                M_op[iKp * N_vib:(iKp + 1) * N_vib, iK * N_vib:(iK + 1) * N_vib] = fac * v_op
        U_J = rand_orth(dimJ)
        U_Jp = rand_orth(dimJp)
        M_eig = U_Jp.T @ M_op @ U_J
        ratio = np.mean(M_eig ** 2) / (0.2 / N_vib)
        pred = wM * wM
        err = abs(ratio - pred)
        max_err = max(max_err, err)
        print(f"  (J={J},M={M:+d}) --q={q:+d}--> (J'={Jp},M'={Mp:+d}): numerical={ratio:.6f}, exact 3j^2={pred:.6f}, err={err:.2e}")
    assert max_err < 1e-14

    for J in range(6):
        for M in range(-J, J + 1):
            for q in [-2, -1, 0, 1, 2]:
                s = sum((2 * Jp + 1) * wigner3j(J, 2, Jp, M, q, -(M + q)) ** 2
                        for Jp in range(abs(J - 2), J + 3))
                assert abs(s - 1.0) < 1e-14
    print(f"  [PASS] Max numerical discrepancy = {max_err:.2e} (< 1e-14); J-independence sum rule exact for J=0..5.")


# ==============================================================================
# SUITE 3: Exact Spin Algebra, Redfield Master Equation & Abragam 1/T1
# ==============================================================================
def suite_3_redfield_spin_algebra():
    print("\n" + "=" * 92)
    print("SUITE 3: Exact Rank-2 Spin Algebra, Redfield Master Equation & Abragam 1/T1")
    print("=" * 92)
    for I in [1.0, 1.5, 2.5, 3.5, 4.0]:
        T, m_vals = spin_quadrupole_tensors(I)
        dim = len(m_vals)
        pref_sq = (6.0 / 5.0) / ((2.0 * I * (2.0 * I - 1.0)) ** 2)
        W = np.zeros((dim, dim))
        for q in [-2, -1, 1, 2]:
            W += 2.0 * (np.pi ** 2) * pref_sq * (np.abs(T[q]) ** 2)
        R = W.copy()
        np.fill_diagonal(R, -np.sum(W, axis=0))

        S_off_all = []
        for idx, m in enumerate(m_vals):
            G_num = -R[idx, idx]
            G_ana = 2.0 * (np.pi ** 2) * S_off_formula(I, m)
            assert abs(G_num - G_ana) < 1e-13
            S_diag_num = pref_sq * (abs(T[0][idx, idx]) ** 2)
            assert abs(S_diag_num - S_diag_formula(I, m)) < 1e-14
            S_off_all.append(S_off_formula(I, m))

        assert abs(S_diag_formula(I, I) - 0.05) < 1e-15

        abragam = (3.0 * np.pi ** 2 / 10.0) * (2.0 * I + 3.0) / (I * I * (2.0 * I - 1.0))
        mR = m_vals @ R
        nz = np.abs(m_vals) > 1e-9
        assert np.max(np.abs(-mR[nz] / m_vals[nz] - abragam)) < 1e-13
        evals = np.sort(-np.linalg.eigvalsh(R))
        G_str = -R[0, 0]
        max_off = max(S_off_all)
        m_best = m_vals[int(np.argmax(S_off_all))]
        enh_non_str = max_off / S_off_all[0]
        ratio_T1 = G_str / abragam
        print(f"  I={I:3.1f}: G_flip(m=I)={G_str:7.4f}, 1/T1={abragam:7.4f} (G_flip*T1={ratio_T1:.3f}x), "
              f"max_non_stretched={enh_non_str:.3f}x (at m={m_best:+.1f}), slowest_eig={evals[1]:7.4f}")

    for eta in np.linspace(0.0, 1.0, 11):
        Vzz = 1.0
        Vxx = -0.5 * (1.0 - eta)
        Vyy = -0.5 * (1.0 + eta)
        norm_sq = (0.5 * Vzz) ** 2 + 2.0 * ((Vxx - Vyy) / (2.0 * np.sqrt(6.0))) ** 2
        assert abs(norm_sq - 0.25 * (1.0 + eta * eta / 3.0)) < 1e-15
    print("  [PASS] Closed-form spin factors, Abragam 1/T1, non-stretched enhancements, and asymmetry identity exact.")


# ==============================================================================
# SUITE 4: Multi-Ensemble Symplectic 4-Atom DIM Trajectories & Heuristic EFG ACFs
# ==============================================================================
# Morse parameters from opened sources:
# - NaK, RbCs, Na2, K2, Rb2, Cs2: Man et al. PRL 129, 243401 (2022) [arXiv:2203.13598] Table I
# - KRb X^1Sigma+ & a^3Sigma+: Pashov et al. PRA 76, 022511 (2007) [arXiv:0706.2849] Tables I & II
# - NaRb X^1Sigma+: Pashov et al. PRA 69, 042503 (2004) [arXiv:physics/0310077]
# - NaRb a^3Sigma+: combining rule from Na2 & Rb2 a^3Sigma+ in [arXiv:2203.13598] Table I (sensitivity tested)
DIM_PARAMS = {
    "NaK": {
        "mA": 22.98976928 * ME_PER_AMU, "mB": 38.96370649 * ME_PER_AMU,
        "AB_s": (5274.0, 61.9, 3.50),   "AB_t": (208.0, 11.3, 5.45),
        "AA_s": (6022.0, 79.4, 3.08),   "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (4451.0, 46.1, 3.92),   "BB_t": (255.0, 10.5, 5.73),
    },
    "NaRb": {
        "mA": 22.98976928 * ME_PER_AMU, "mB": 86.90918053 * ME_PER_AMU,
        "AB_s": (5030.85, 53.31, 3.643), "AB_t": (208.0, 9.5, 5.60),
        "AA_s": (6022.0, 79.4, 3.08),    "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (3912.0, 28.1, 4.23),    "BB_t": (250.0,  6.8, 6.06),
    },
    "KRb": {
        "mA": 39.96399817 * ME_PER_AMU, "mB": 86.90918053 * ME_PER_AMU,
        "AB_s": (4217.82, 37.37, 4.068), "AB_t": (249.03, 9.20, 5.903),
        "AA_s": (4451.0, 46.1, 3.92),    "AA_t": (255.0, 10.5, 5.73),
        "BB_s": (3912.0, 28.1, 4.23),    "BB_t": (250.0,  6.8, 6.06),
    },
    "RbCs": {
        "mA": 86.90918053 * ME_PER_AMU, "mB": 132.90545196 * ME_PER_AMU,
        "AB_s": (3836.0, 24.8, 4.43),   "AB_t": (259.0, 6.2, 6.22),
        "AA_s": (3912.0, 28.1, 4.23),   "AA_t": (250.0, 6.8, 6.06),
        "BB_s": (3650.0, 21.0, 4.63),   "BB_t": (279.0, 5.8, 6.24),
    },
}

# Monomer & homonuclear eQq constants (MHz) from Aldegunde & Hutson (2017) [1708.05734] & (2009) [0810.4709]
# Format: (eQq_A_in_AB, eQq_B_in_AB, eQq_A_in_AA, eQq_B_in_BB)
EQQ_4ATOM = {
    "NaK":  (-0.187,  0.899, -0.459,  0.362),  # 23Na40K (exp NaK/Na2, DFT 40K2)
    "NaRb": (-0.132, -2.984, -0.459, -1.188),  # 23Na87Rb
    "KRb":  ( 0.450, -1.410,  0.362, -1.188),  # 40K87Rb (exp KRb, DFT 40K2/87Rb2)
    "RbCs": (-0.809,  0.060, -1.188,  0.049),  # 87Rb133Cs (exp RbCs, DFT Rb2/Cs2)
}

IDX_I = [0, 2, 0, 1, 0, 1]
IDX_J = [1, 3, 2, 3, 3, 2]


def morse_params(De_cm1, ZPE_cm1, re_A, mu):
    De = De_cm1 * HARTREE_PER_CM1
    zpe = ZPE_cm1 * HARTREE_PER_CM1
    re = re_A * BOHR_PER_ANG
    we = 4.0 * De * (1.0 - np.sqrt(1.0 - zpe / De))
    a = we * np.sqrt(mu / (2.0 * De))
    return De, a, re


class DIM4Atom:
    """Vectorized 4-atom singlet DIM potential with pre-allocated work arrays."""

    def __init__(self, species, N, override_AB_t=None):
        p = dict(DIM_PARAMS[species])
        if override_AB_t is not None:
            p["AB_t"] = override_AB_t
        self.mA, self.mB = p["mA"], p["mB"]
        self.masses = np.array([self.mA, self.mB, self.mA, self.mB])
        self.invA = 1.0 / self.mA
        self.invB = 1.0 / self.mB
        mu_AB = self.mA * self.mB / (self.mA + self.mB)
        specs = [("AB", mu_AB), ("AB", mu_AB), ("AA", self.mA / 2.0),
                 ("BB", self.mB / 2.0), ("AB", mu_AB), ("AB", mu_AB)]
        self.De_s = np.zeros(6); self.a_s = np.zeros(6); self.re_s = np.zeros(6)
        self.De_t = np.zeros(6); self.a_t = np.zeros(6); self.re_t = np.zeros(6)
        for k, (kind, mu) in enumerate(specs):
            self.De_s[k], self.a_s[k], self.re_s[k] = morse_params(*p[f"{kind}_s"], mu)
            self.De_t[k], self.a_t[k], self.re_t[k] = morse_params(*p[f"{kind}_t"], mu)
        self.E_asymp = -2.0 * self.De_s[0]
        self.two_De_a_s = 2.0 * self.De_s * self.a_s
        self.two_De_a_t = 2.0 * self.De_t * self.a_t

        self.diff = np.empty((N, 6, 3))
        self.r = np.empty((N, 6))
        self.tmp = np.empty((N, 6))
        self.tmp2 = np.empty((N, 6))
        self.es = np.empty((N, 6))
        self.et = np.empty((N, 6))
        self.Vs = np.empty((N, 6))
        self.Vt = np.empty((N, 6))
        self.dVs = np.empty((N, 6))
        self.dVt = np.empty((N, 6))
        self.c_arr = np.empty((N, 6))
        self.coef = np.empty((N, 6))

    def init_zero_J(self, N, rng, R_init=18.0):
        re = self.re_s[0]
        M_AB = self.mA + self.mB
        mu_mol = M_AB / 2.0
        u1 = rng.normal(size=(N, 3)); u1 /= np.linalg.norm(u1, axis=1, keepdims=True)
        u2 = rng.normal(size=(N, 3)); u2 /= np.linalg.norm(u2, axis=1, keepdims=True)
        pos = np.zeros((N, 4, 3))
        c1 = np.zeros((N, 3)); c1[:, 0] = -0.5 * R_init
        c2 = np.zeros((N, 3)); c2[:, 0] = +0.5 * R_init
        pos[:, 0, :] = c1 - (self.mB / M_AB) * re * u1
        pos[:, 1, :] = c1 + (self.mA / M_AB) * re * u1
        pos[:, 2, :] = c2 - (self.mB / M_AB) * re * u2
        pos[:, 3, :] = c2 + (self.mA / M_AB) * re * u2
        acc = np.empty_like(pos)
        V0 = self.energy_and_acc(pos, acc, need_V=True)
        KE = np.maximum(self.E_asymp - V0, 1e-12)
        v_rel = np.sqrt(2.0 * KE / mu_mol)
        vel = np.zeros((N, 4, 3))
        vel[:, 0, 0] = +0.5 * v_rel; vel[:, 1, 0] = +0.5 * v_rel
        vel[:, 2, 0] = -0.5 * v_rel; vel[:, 3, 0] = -0.5 * v_rel
        return pos, vel

    def energy_and_acc(self, pos, acc, need_V=False):
        diff = self.diff
        p0, p1, p2, p3 = pos[:, 0], pos[:, 1], pos[:, 2], pos[:, 3]
        np.subtract(p0, p1, out=diff[:, 0])
        np.subtract(p2, p3, out=diff[:, 1])
        np.subtract(p0, p2, out=diff[:, 2])
        np.subtract(p1, p3, out=diff[:, 3])
        np.subtract(p0, p3, out=diff[:, 4])
        np.subtract(p1, p2, out=diff[:, 5])
        r = self.r
        tmp = self.tmp
        tmp2 = self.tmp2
        np.multiply(diff[:, :, 0], diff[:, :, 0], out=r)
        np.multiply(diff[:, :, 1], diff[:, :, 1], out=tmp); r += tmp
        np.multiply(diff[:, :, 2], diff[:, :, 2], out=tmp); r += tmp
        np.sqrt(r, out=r)

        es = self.es
        np.subtract(r, self.re_s, out=tmp)
        tmp *= -self.a_s
        np.exp(tmp, out=es)
        np.multiply(es, es, out=tmp)
        np.multiply(es, 2.0, out=tmp2)
        np.subtract(tmp, tmp2, out=self.Vs); self.Vs *= self.De_s
        np.subtract(es, tmp, out=self.dVs); self.dVs *= self.two_De_a_s

        et = self.et
        np.subtract(r, self.re_t, out=tmp)
        tmp *= -self.a_t
        np.exp(tmp, out=et)
        np.multiply(et, et, out=tmp)
        np.multiply(et, 2.0, out=tmp2)
        np.subtract(tmp, tmp2, out=self.Vt); self.Vt *= self.De_t
        np.subtract(et, tmp, out=self.dVt); self.dVt *= self.two_De_a_t

        np.subtract(self.Vt, self.Vs, out=tmp)
        tmp *= 0.5
        A = tmp[:, 0] + tmp[:, 1]
        B = tmp[:, 2] + tmp[:, 3]
        C = tmp[:, 4] + tmp[:, 5]
        rad = np.sqrt(np.maximum(A * A + B * B + C * C - A * B - B * C - C * A, 0.0) + 1e-36)
        inv2rad = -0.5 / rad
        cA = (2.0 * A - B - C) * inv2rad
        cB = (2.0 * B - C - A) * inv2rad
        cC = (2.0 * C - A - B) * inv2rad
        c_arr = self.c_arr
        c_arr[:, 0] = cA; c_arr[:, 1] = cA
        c_arr[:, 2] = cB; c_arr[:, 3] = cB
        c_arr[:, 4] = cC; c_arr[:, 5] = cC

        coef = self.coef
        np.subtract(self.dVt, self.dVs, out=coef)
        coef *= c_arr
        coef += self.dVs
        coef += self.dVt
        coef *= -0.5
        coef /= r
        diff *= coef[:, :, None]

        np.add(diff[:, 0], diff[:, 2], out=acc[:, 0]); acc[:, 0] += diff[:, 4]; acc[:, 0] *= self.invA
        np.subtract(diff[:, 3], diff[:, 0], out=acc[:, 1]); acc[:, 1] += diff[:, 5]; acc[:, 1] *= self.invB
        np.subtract(diff[:, 1], diff[:, 2], out=acc[:, 2]); acc[:, 2] -= diff[:, 5]; acc[:, 2] *= self.invA
        np.add(diff[:, 1], diff[:, 3], out=acc[:, 3]); acc[:, 3] += diff[:, 4]; acc[:, 3] *= -self.invB

        if need_V:
            return 0.5 * np.sum(self.Vs + self.Vt, axis=1) - rad
        return None


def make_rank2_tensor(u, amp):
    ux, uy, uz = u[..., 0], u[..., 1], u[..., 2]
    h = 0.5 * amp
    return np.stack([
        h * (3.0 * ux * ux - 1.0), h * (3.0 * uy * uy - 1.0), h * (3.0 * uz * uz - 1.0),
        1.5 * amp * ux * uy, 1.5 * amp * ux * uz, 1.5 * amp * uy * uz
    ], axis=-1)


def rank2_spectral_density(Q_list, dt_sample_au, t_cut_ps=25.0, compute_eta=True):
    """Exact rotationally invariant C_V(t)=(1/30)<Tr[V(t)V(0)]> averaged over equivalent tensors."""
    T = Q_list[0].shape[0]
    weights = [1.0, 1.0, 1.0, 2.0, 2.0, 2.0]
    nfft = 1 << int(np.ceil(np.log2(2 * T)))
    denom = np.arange(T, 0, -1)[:, None]
    tr_acf = np.zeros(T)
    for Q in Q_list:
        for k, w in enumerate(weights):
            F = np.fft.rfft(Q[:, :, k], n=nfft, axis=0)
            c = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:T]
            tr_acf += w * np.mean(c / denom, axis=1)
    tr_acf /= len(Q_list)
    C_V = tr_acf / 30.0
    q_eff_sq = 20.0 * C_V[0]
    q_rms = np.sqrt(max(q_eff_sq, 0.0))

    eta_mean = 0.0
    if compute_eta:
        sub = np.concatenate([Q[::12].reshape(-1, 6) for Q in Q_list], axis=0)
        mats = np.zeros((len(sub), 3, 3))
        mats[:, 0, 0] = sub[:, 0]; mats[:, 1, 1] = sub[:, 1]; mats[:, 2, 2] = sub[:, 2]
        mats[:, 0, 1] = mats[:, 1, 0] = sub[:, 3]
        mats[:, 0, 2] = mats[:, 2, 0] = sub[:, 4]
        mats[:, 1, 2] = mats[:, 2, 1] = sub[:, 5]
        evals = np.linalg.eigvalsh(mats)
        order = np.argsort(np.abs(evals), axis=1)
        sev = np.take_along_axis(evals, order, axis=1)
        nz = np.abs(sev[:, 2]) > 1e-12
        eta_mean = float(np.mean(np.abs((sev[nz, 0] - sev[nz, 1]) / sev[nz, 2])))

    t_s = np.arange(T) * dt_sample_au * AU_TIME_S
    m = (t_s * 1e12) <= t_cut_ps
    S_V_0 = (1.0 / np.pi) * np.trapezoid(C_V[m], t_s[m])
    tau_c_ps = (20.0 * np.pi * S_V_0 / max(q_eff_sq, 1e-30)) * 1e12
    w_100MHz = 2.0 * np.pi * 1e8
    S_V_100MHz = (1.0 / np.pi) * np.trapezoid(C_V[m] * np.cos(w_100MHz * t_s[m]), t_s[m])
    return q_rms, S_V_0, tau_c_ps, eta_mean, S_V_100MHz / max(S_V_0, 1e-30)


def _run_dim_species_worker(args):
    """Run N_ens independent trajectory ensembles for one species (main or sensitivity)."""
    sp, dt_fs, n_therm, n_prod, stride, N_ens, N_per, base_seed, override_AB_t, sens_tag = args
    N_tot = N_ens * N_per
    dsys = DIM4Atom(sp, N_tot, override_AB_t=override_AB_t)
    dt = dt_fs / AU_TIME_FS
    half_dt = 0.5 * dt

    ss = np.random.SeedSequence(base_seed)
    pos = np.empty((N_tot, 4, 3))
    vel = np.empty((N_tot, 4, 3))
    d_init = DIM4Atom(sp, N_per, override_AB_t=override_AB_t)
    for e, child_ss in enumerate(ss.spawn(N_ens)):
        rng_e = np.random.default_rng(child_ss)
        sl = slice(e * N_per, (e + 1) * N_per)
        pos[sl], vel[sl] = d_init.init_zero_J(N_per, rng_e, R_init=18.0)

    acc = np.empty_like(pos)
    dsys.energy_and_acc(pos, acc, need_V=False)
    for _ in range(n_therm):
        vel += half_dt * acc
        pos += dt * vel
        dsys.energy_and_acc(pos, acc, need_V=False)
        vel += half_dt * acc

    V0 = dsys.energy_and_acc(pos, acc, need_V=True)
    Etot0 = 0.5 * np.sum(dsys.masses[None, :, None] * vel * vel, axis=(1, 2)) + V0
    qA_AB, qB_AB, qA_AA, qB_BB = EQQ_4ATOM[sp]
    n_samp = n_prod // stride
    ones = np.ones(N_tot)
    r_max_seen = np.zeros(N_tot)

    if sens_tag is not None:
        # Lightweight sensitivity run: M0 (all 4 AB pairs) and M1 (both B nuclei) for NaRb
        V_M0_AB = [np.empty((n_samp, N_tot, 6)) for _ in range(4)]
        V_B1 = np.empty((n_samp, N_tot, 6))
        V_B2 = np.empty((n_samp, N_tot, 6))
        for step in range(n_prod):
            if step % stride == 0:
                s = step // stride
                d = pos[:, IDX_J, :] - pos[:, IDX_I, :]
                r = np.linalg.norm(d, axis=2)
                u = d / r[:, :, None]
                r_max_seen = np.maximum(r_max_seen, np.max(r, axis=1))
                es = np.exp(-dsys.a_s[None, :] * (r - dsys.re_s[None, :]))
                f_exp = np.minimum(es, 3.5)
                T0 = make_rank2_tensor(u[:, 0], ones)
                T1 = make_rank2_tensor(u[:, 1], ones)
                T3 = make_rank2_tensor(u[:, 3], ones)
                T4 = make_rank2_tensor(u[:, 4], ones)
                T5 = make_rank2_tensor(u[:, 5], ones)
                V_M0_AB[0][s] = T0; V_M0_AB[1][s] = T1
                V_M0_AB[2][s] = T4; V_M0_AB[3][s] = T5
                V_B1[s] = (qB_AB * f_exp[:, 0:1]) * T0 + (qB_BB * f_exp[:, 3:4]) * T3 + (qB_AB * f_exp[:, 5:6]) * T5
                V_B2[s] = (qB_AB * f_exp[:, 1:2]) * T1 + (qB_BB * f_exp[:, 3:4]) * T3 + (qB_AB * f_exp[:, 4:5]) * T4
            vel += half_dt * acc
            pos += dt * vel
            dsys.energy_and_acc(pos, acc, need_V=False)
            vel += half_dt * acc
        bound = r_max_seen < 35.0
        dt_samp_au = (dt_fs * stride) / AU_TIME_FS
        sy2_arr, sv1_arr = [], []
        for e in range(N_ens):
            sl = slice(e * N_per, (e + 1) * N_per)
            b = bound[sl]
            _, s_unit, _, _, _ = rank2_spectral_density([T[:, sl, :][:, b, :] for T in V_M0_AB], dt_samp_au, compute_eta=False)
            _, sB1, _, _, _ = rank2_spectral_density([V_B1[:, sl, :][:, b, :], V_B2[:, sl, :][:, b, :]], dt_samp_au, compute_eta=False)
            sy2_arr.append((5.0 / np.pi) * s_unit * 1e15)
            sv1_arr.append(sB1)
        return ("sens", sens_tag, int(np.sum(bound)), N_tot, np.array(sy2_arr), np.array(sv1_arr))

    # Full production run: M0 (all 4 AB pairs), M1/M2/M3 (both A and both B nuclei), L_AB (both AB pairs)
    V_M0_AB = [np.empty((n_samp, N_tot, 6)) for _ in range(4)]
    V_A1 = [np.empty((n_samp, N_tot, 6)) for _ in range(3)]
    V_A2 = [np.empty((n_samp, N_tot, 6)) for _ in range(3)]
    V_B1 = [np.empty((n_samp, N_tot, 6)) for _ in range(3)]
    V_B2 = [np.empty((n_samp, N_tot, 6)) for _ in range(3)]
    L_AB_1 = np.empty((n_samp, N_tot, 3))
    L_AB_2 = np.empty((n_samp, N_tot, 3))
    f_AA_traj = np.zeros(N_tot)
    f_BB_traj = np.zeros(N_tot)
    mu_AB = dsys.mA * dsys.mB / (dsys.mA + dsys.mB)

    for step in range(n_prod):
        if step % stride == 0:
            s = step // stride
            d = pos[:, IDX_J, :] - pos[:, IDX_I, :]
            r = np.linalg.norm(d, axis=2)
            u = d / r[:, :, None]
            r_max_seen = np.maximum(r_max_seen, np.max(r, axis=1))

            es = np.exp(-dsys.a_s[None, :] * (r - dsys.re_s[None, :]))
            Vs = dsys.De_s[None, :] * (es * es - 2.0 * es)
            et = np.exp(-dsys.a_t[None, :] * (r - dsys.re_t[None, :]))
            Vt = dsys.De_t[None, :] * (et * et - 2.0 * et)
            Delta = 0.5 * (Vt - Vs)
            A = Delta[:, 0] + Delta[:, 1]
            B = Delta[:, 2] + Delta[:, 3]
            C = Delta[:, 4] + Delta[:, 5]
            dH = 0.5 * (B + C) - A
            H12 = 0.5 * np.sqrt(3.0) * (C - B)
            rad = np.sqrt(dH * dH + H12 * H12 + 1e-36)
            c0sq = 0.5 * (1.0 - dH / rad)
            c1sq = 0.5 * (1.0 + dH / rad)
            two_c0c1 = -H12 / rad
            s_A = 2.0 * c1sq
            s_B = 1.5 * c0sq + 0.5 * c1sq - 0.5 * np.sqrt(3.0) * two_c0c1
            s_C = 1.5 * c0sq + 0.5 * c1sq + 0.5 * np.sqrt(3.0) * two_c0c1
            bo_A = np.maximum(1.0 - (2.0 / 3.0) * s_A, 0.0)
            bo_B = np.maximum(1.0 - (2.0 / 3.0) * s_B, 0.0)
            bo_C = np.maximum(1.0 - (2.0 / 3.0) * s_C, 0.0)
            bs = bo_A + bo_B + bo_C + 1e-12
            wA, wB, wC = bo_A / bs, bo_B / bs, bo_C / bs

            f_exp = np.minimum(es, 3.5)
            f_pow = (dsys.re_s[None, :] / np.maximum(r, 0.7 * dsys.re_s[None, :])) ** 3

            T0 = make_rank2_tensor(u[:, 0], ones)
            T1 = make_rank2_tensor(u[:, 1], ones)
            T2 = make_rank2_tensor(u[:, 2], ones)
            T3 = make_rank2_tensor(u[:, 3], ones)
            T4 = make_rank2_tensor(u[:, 4], ones)
            T5 = make_rank2_tensor(u[:, 5], ones)

            V_M0_AB[0][s] = T0; V_M0_AB[1][s] = T1
            V_M0_AB[2][s] = T4; V_M0_AB[3][s] = T5

            # M1: 3-neighbor exponential decay (heuristic pairwise model)
            V_A1[0][s] = (qA_AB * f_exp[:, 0:1]) * T0 + (qA_AA * f_exp[:, 2:3]) * T2 + (qA_AB * f_exp[:, 4:5]) * T4
            V_A2[0][s] = (qA_AB * f_exp[:, 1:2]) * T1 + (qA_AA * f_exp[:, 2:3]) * T2 + (qA_AB * f_exp[:, 5:6]) * T5
            V_B1[0][s] = (qB_AB * f_exp[:, 0:1]) * T0 + (qB_BB * f_exp[:, 3:4]) * T3 + (qB_AB * f_exp[:, 5:6]) * T5
            V_B2[0][s] = (qB_AB * f_exp[:, 1:2]) * T1 + (qB_BB * f_exp[:, 3:4]) * T3 + (qB_AB * f_exp[:, 4:5]) * T4

            # M2: 3-neighbor r^-3 decay (heuristic pairwise model)
            V_A1[1][s] = (qA_AB * f_pow[:, 0:1]) * T0 + (qA_AA * f_pow[:, 2:3]) * T2 + (qA_AB * f_pow[:, 4:5]) * T4
            V_A2[1][s] = (qA_AB * f_pow[:, 1:2]) * T1 + (qA_AA * f_pow[:, 2:3]) * T2 + (qA_AB * f_pow[:, 5:6]) * T5
            V_B1[1][s] = (qB_AB * f_pow[:, 0:1]) * T0 + (qB_BB * f_pow[:, 3:4]) * T3 + (qB_AB * f_pow[:, 5:6]) * T5
            V_B2[1][s] = (qB_AB * f_pow[:, 1:2]) * T1 + (qB_BB * f_pow[:, 3:4]) * T3 + (qB_AB * f_pow[:, 4:5]) * T4

            # M3: DIM valence-bond-order weighted (heuristic)
            V_A1[2][s] = (qA_AB * (wA * f_exp[:, 0])[:, None]) * T0 + (qA_AA * (wB * f_exp[:, 2])[:, None]) * T2 + (qA_AB * (wC * f_exp[:, 4])[:, None]) * T4
            V_A2[2][s] = (qA_AB * (wA * f_exp[:, 1])[:, None]) * T1 + (qA_AA * (wB * f_exp[:, 2])[:, None]) * T2 + (qA_AB * (wC * f_exp[:, 5])[:, None]) * T5
            V_B1[2][s] = (qB_AB * (wA * f_exp[:, 0])[:, None]) * T0 + (qB_BB * (wB * f_exp[:, 3])[:, None]) * T3 + (qB_AB * (wC * f_exp[:, 5])[:, None]) * T5
            V_B2[2][s] = (qB_AB * (wA * f_exp[:, 1])[:, None]) * T1 + (qB_BB * (wB * f_exp[:, 3])[:, None]) * T3 + (qB_AB * (wC * f_exp[:, 4])[:, None]) * T4

            f_AA_traj += np.minimum(es[:, 2] ** 2, 1.5)
            f_BB_traj += np.minimum(es[:, 3] ** 2, 1.5)
            L_AB_1[s] = mu_AB * np.cross(pos[:, 1] - pos[:, 0], vel[:, 1] - vel[:, 0])
            L_AB_2[s] = mu_AB * np.cross(pos[:, 3] - pos[:, 2], vel[:, 3] - vel[:, 2])

        vel += half_dt * acc
        pos += dt * vel
        dsys.energy_and_acc(pos, acc, need_V=False)
        vel += half_dt * acc

    V1 = dsys.energy_and_acc(pos, acc, need_V=True)
    Etot1 = 0.5 * np.sum(dsys.masses[None, :, None] * vel * vel, axis=(1, 2)) + V1
    dE = float(np.max(np.abs(Etot1 - Etot0)))
    bound = r_max_seen < 35.0
    dt_samp_au = (dt_fs * stride) / AU_TIME_FS

    dom = 0 if abs(qA_AB) > abs(qB_AB) else 1
    keys = [
        "SY2_fs", "tc_M0", "tc_M1", "tc_M2", "tc_M3",
        "tc_rat_M1", "tc_rat_M2", "tc_rat_M3",
        "sv_rat_M1", "sv_rat_M2", "sv_rat_M3",
        "sB_M1", "rA_cx", "rB_cx", "rA_lo", "rB_lo",
        "q_dom_M1", "q_min_M1", "eta_M1", "cohA", "cohB",
        "f_AA", "f_BB", "L_rms", "tau_L_ps", "flat_max_err"
    ]
    ens = {k: [] for k in keys}
    nfft_L = 1 << int(np.ceil(np.log2(2 * n_samp)))
    denom_L = np.arange(n_samp, 0, -1)[:, None]
    t_ps = np.arange(n_samp) * dt_samp_au * AU_TIME_FS * 1e-3

    for e in range(N_ens):
        sl = slice(e * N_per, (e + 1) * N_per)
        b = bound[sl]
        _, s_unit, tc0, _, flat0 = rank2_spectral_density(
            [T[:, sl, :][:, b, :] for T in V_M0_AB], dt_samp_au, compute_eta=False
        )
        SY2_fs = (5.0 / np.pi) * s_unit * 1e15
        sA0 = s_unit * (qA_AB ** 2)
        sB0 = s_unit * (qB_AB ** 2)
        resA, resB = [], []
        max_flat_err = abs(flat0 - 1.0)
        for m in range(3):
            rA = rank2_spectral_density([V_A1[m][:, sl, :][:, b, :], V_A2[m][:, sl, :][:, b, :]], dt_samp_au, compute_eta=(m == 0))
            rB = rank2_spectral_density([V_B1[m][:, sl, :][:, b, :], V_B2[m][:, sl, :][:, b, :]], dt_samp_au, compute_eta=(m == 0))
            resA.append(rA); resB.append(rB)
            max_flat_err = max(max_flat_err, abs(rA[4] - 1.0), abs(rB[4] - 1.0))

        _, sA_sum, _, _, _ = rank2_spectral_density([(V_A1[0][:, sl, :] + V_A2[0][:, sl, :])[:, b, :]], dt_samp_au, compute_eta=False)
        _, sB_sum, _, _, _ = rank2_spectral_density([(V_B1[0][:, sl, :] + V_B2[0][:, sl, :])[:, b, :]], dt_samp_au, compute_eta=False)

        # L_rms and tau_L averaged over both initial AB pairs
        L1 = L_AB_1[:, sl, :][:, b, :]
        L2 = L_AB_2[:, sl, :][:, b, :]
        L_rms = float(np.sqrt(0.5 * (np.mean(np.sum(L1 ** 2, axis=2)) + np.mean(np.sum(L2 ** 2, axis=2)))))
        acf_L = np.zeros(n_samp)
        for Larr in (L1, L2):
            for ax in range(3):
                FL = np.fft.rfft(Larr[:, :, ax], n=nfft_L, axis=0)
                cL = np.fft.irfft(FL * np.conj(FL), n=nfft_L, axis=0)[:n_samp]
                acf_L += np.mean(cL / denom_L, axis=1) / 6.0
        tau_L_ps = float(np.trapezoid(acf_L[t_ps <= 20.0] / acf_L[0], t_ps[t_ps <= 20.0]))

        rD = resA if dom == 0 else resB
        rM = resB if dom == 0 else resA
        sD0 = sA0 if dom == 0 else sB0

        ens["SY2_fs"].append(SY2_fs)
        ens["tc_M0"].append(tc0)
        ens["tc_M1"].append(rD[0][2]); ens["tc_M2"].append(rD[1][2]); ens["tc_M3"].append(rD[2][2])
        ens["tc_rat_M1"].append(tc0 / rD[0][2])
        ens["tc_rat_M2"].append(tc0 / rD[1][2])
        ens["tc_rat_M3"].append(tc0 / rD[2][2])
        ens["sv_rat_M1"].append(rD[0][1] / sD0)
        ens["sv_rat_M2"].append(rD[1][1] / sD0)
        ens["sv_rat_M3"].append(rD[2][1] / sD0)
        ens["sB_M1"].append(resB[0][1])
        ens["rA_cx"].append(0.5 * (resA[0][1] + resA[1][1]) / sA0)
        ens["rB_cx"].append(0.5 * (resB[0][1] + resB[1][1]) / sB0)
        ens["rA_lo"].append(resA[2][1] / sA0)
        ens["rB_lo"].append(resB[2][1] / sB0)
        ens["q_dom_M1"].append(rD[0][0]); ens["q_min_M1"].append(rM[0][0])
        ens["eta_M1"].append(rD[0][3])
        ens["cohA"].append(sA_sum / (2.0 * resA[0][1]))
        ens["cohB"].append(sB_sum / (2.0 * resB[0][1]))
        ens["f_AA"].append(float(np.mean(f_AA_traj[sl][b]) / n_samp))
        ens["f_BB"].append(float(np.mean(f_BB_traj[sl][b]) / n_samp))
        ens["L_rms"].append(L_rms)
        ens["tau_L_ps"].append(tau_L_ps)
        ens["flat_max_err"].append(max_flat_err)

    return ("main", sp, int(np.sum(bound)), N_tot, dE, {k: np.array(v) for k, v in ens.items()})


def suite_4_dim_efg_trajectories(seed_base=202600):
    print("\n" + "=" * 92)
    print("SUITE 4: Multi-Ensemble Symplectic 4-Atom DIM Trajectories & Heuristic Complex-EFG ACFs")
    print("=" * 92)

    # 6 independent ensembles x 40 trajectories = 240 bound trajectories/species
    # (symmetry-averaged over all 4 AB pairs for M0 and both identical A/B nuclei for M1-M3)
    N_ens, N_per = 6, 40
    tasks = [
        ("NaK",  2.5, 5000, 32000, 10, N_ens, N_per, seed_base + 1, None, None),
        ("NaRb", 3.0, 5000, 32000, 10, N_ens, N_per, seed_base + 2, None, None),
        ("KRb",  3.0, 5000, 32000, 10, N_ens, N_per, seed_base + 3, None, None),
        ("RbCs", 4.5, 4000, 28000, 10, N_ens, N_per, seed_base + 4, None, None),
        # NaRb a^3Sigma+ triplet sensitivity checks (4 independent ensembles x 40 = 160 trajs each)
        ("NaRb", 3.0, 5000, 32000, 10, 4, 40, seed_base + 11, (180.0,  9.0, 6.00), "low-De(180,6.00A)"),
        ("NaRb", 3.0, 5000, 32000, 10, 4, 40, seed_base + 12, (230.0, 10.5, 5.50), "high-De(230,5.50A)"),
    ]
    n_workers = min(len(tasks), os.cpu_count() or 1)
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            results = list(ex.map(_run_dim_species_worker, tasks))
    else:
        results = [_run_dim_species_worker(t) for t in tasks]

    dim_summary = {}
    sens_results = []
    for item in results:
        if item[0] == "sens":
            sens_results.append(item)
            continue
        _, sp, nb, ntot, dE, ens = item
        assert nb >= int(0.95 * ntot), f"{sp}: bound={nb}/{ntot}"
        assert dE < 5e-4, f"{sp}: max|dE|={dE:.2e} Eh"
        assert float(np.max(ens["flat_max_err"])) < 2e-3

        SY2_m, SY2_e = mean_sem(ens["SY2_fs"])
        SY2_au_m, SY2_au_e = SY2_m / AU_TIME_FS, SY2_e / AU_TIME_FS
        tc0_m, tc0_e = mean_sem(ens["tc_M0"])
        tc1_m, tc1_e = mean_sem(ens["tc_M1"])
        tc2_m, tc2_e = mean_sem(ens["tc_M2"])
        tc3_m, tc3_e = mean_sem(ens["tc_M3"])
        tr1_m, tr1_e = mean_sem(ens["tc_rat_M1"])
        tr2_m, tr2_e = mean_sem(ens["tc_rat_M2"])
        tr3_m, tr3_e = mean_sem(ens["tc_rat_M3"])
        sr1_m, sr1_e = mean_sem(ens["sv_rat_M1"])
        sr2_m, sr2_e = mean_sem(ens["sv_rat_M2"])
        sr3_m, sr3_e = mean_sem(ens["sv_rat_M3"])
        qd_m, qd_e = mean_sem(ens["q_dom_M1"])
        qm_m, qm_e = mean_sem(ens["q_min_M1"])
        eta_m, eta_e = mean_sem(ens["eta_M1"])
        cohA_m, cohA_e = mean_sem(ens["cohA"])
        cohB_m, cohB_e = mean_sem(ens["cohB"])
        fAA_m, fAA_e = mean_sem(ens["f_AA"])
        fBB_m, fBB_e = mean_sem(ens["f_BB"])
        Lrms_m, Lrms_e = mean_sem(ens["L_rms"])
        tauL_m, tauL_e = mean_sem(ens["tau_L_ps"])

        # Statistically justified thresholds (with wide margins beyond ensemble SEM)
        assert sr1_m < 0.90 and (sr1_m + 2.5 * sr1_e) < 1.0, f"{sp}: M1 S_V/S_V0={sr1_m:.3f}+-{sr1_e:.3f}"
        assert sr2_m < 0.95 and (sr2_m + 2.0 * sr2_e) < 1.0, f"{sp}: M2 S_V/S_V0={sr2_m:.3f}+-{sr2_e:.3f}"
        assert sr3_m < 0.45, f"{sp}: M3 S_V/S_V0={sr3_m:.3f}+-{sr3_e:.3f}"
        assert tr1_m > 1.15 and (tr1_m - 2.5 * tr1_e) > 1.05, f"{sp}: tc0/tc1={tr1_m:.3f}+-{tr1_e:.3f}"
        assert tr2_m > 1.04 and (tr2_m - 2.0 * tr2_e) > 1.00, f"{sp}: tc0/tc2={tr2_m:.3f}+-{tr2_e:.3f}"
        assert tr3_m > 2.20 and (tr3_m - 2.5 * tr3_e) > 2.00, f"{sp}: tc0/tc3={tr3_m:.3f}+-{tr3_e:.3f}"
        assert cohA_m > 1.35 and cohB_m > 1.35, f"{sp}: F_coh=({cohA_m:.2f}, {cohB_m:.2f})"

        dim_summary[sp] = {
            "N_ens": N_ens, "N_tot": ntot, "nb": nb, "dE": dE, "ens": ens,
            "SY2_fs": (SY2_m, SY2_e), "SY2_au": (SY2_au_m, SY2_au_e),
            "tc_M0": (tc0_m, tc0_e), "tc_M1": (tc1_m, tc1_e),
            "tc_M2": (tc2_m, tc2_e), "tc_M3": (tc3_m, tc3_e),
            "tc_rat": ((tr1_m, tr1_e), (tr2_m, tr2_e), (tr3_m, tr3_e)),
            "sv_rat": ((sr1_m, sr1_e), (sr2_m, sr2_e), (sr3_m, sr3_e)),
            "q_dom_M1": (qd_m, qd_e), "q_min_M1": (qm_m, qm_e), "eta_M1": (eta_m, eta_e),
            "cohA": (cohA_m, cohA_e), "cohB": (cohB_m, cohB_e),
            "f_AA": (fAA_m, fAA_e), "f_BB": (fBB_m, fBB_e),
            "L_rms": (Lrms_m, Lrms_e), "tau_L_ps": (tauL_m, tauL_e),
        }
        print(f"  {sp:4s} ({N_ens}x{N_per}, bound={nb}/{ntot}, max|dE|={dE:.1e} Eh):")
        print(f"       S_Y2 = {SY2_m:.2f} +/- {SY2_e:.2f} fs ({SY2_au_m:.0f} +/- {SY2_au_e:.0f} a.u.), "
              f"tc_M0 = {tc0_m:.3f} +/- {tc0_e:.3f} ps")
        print(f"       Dom M1: q={qd_m:.3f}+/-{qd_e:.3f} (minor {qm_m:.3f}+/-{qm_e:.3f}), eta={eta_m:.3f}+/-{eta_e:.3f}, "
              f"tc_M1={tc1_m:.3f}+/-{tc1_e:.3f} ps ({tr1_m:.2f}+/-{tr1_e:.2f}x shorter)")
        print(f"       tc0/tc2 = {tr2_m:.2f}+/-{tr2_e:.2f}x | tc0/tc3 = {tr3_m:.2f}+/-{tr3_e:.2f}x | "
              f"Dom S_V/S_V0: M1={sr1_m:.3f}+/-{sr1_e:.3f}, M2={sr2_m:.3f}+/-{sr2_e:.3f}, M3={sr3_m:.3f}+/-{sr3_e:.3f}")
        print(f"       Delta m=0 coh: F_coh(A)={cohA_m:.2f}+/-{cohA_e:.2f}, F_coh(B)={cohB_m:.2f}+/-{cohB_e:.2f} | "
              f"<f_AA>={fAA_m:.3f}+/-{fAA_e:.3f}, <f_BB>={fBB_m:.3f}+/-{fBB_e:.3f} | "
              f"L_rms={Lrms_m:.1f}+/-{Lrms_e:.1f}, tau_L={tauL_m:.2f}+/-{tauL_e:.2f} ps")

    # Benchmark vs Man et al. Table IV (NaK: 1150 a.u., RbCs: 2950 a.u.) within 15%
    assert abs(dim_summary["NaK"]["SY2_au"][0] - 1150.0) / 1150.0 < 0.15
    assert abs(dim_summary["RbCs"]["SY2_au"][0] - 2950.0) / 2950.0 < 0.12

    # NaRb a^3Sigma+ triplet sensitivity summary with combined SEMs
    base_sy2_m, base_sy2_e = dim_summary["NaRb"]["SY2_fs"]
    base_sv1_m, base_sv1_e = mean_sem(dim_summary["NaRb"]["ens"]["sB_M1"])
    max_sv1_pct = 0.0
    max_sy2_pct = 0.0
    for _, tag, nb_s, nt_s, sy2_arr, sv1_arr in sens_results:
        sm, se = mean_sem(sy2_arr)
        vm, ve = mean_sem(sv1_arr)
        d_sy2 = 100.0 * (sm - base_sy2_m) / base_sy2_m
        d_sy2_err = 100.0 * (sm / base_sy2_m) * np.sqrt((se / sm) ** 2 + (base_sy2_e / base_sy2_m) ** 2)
        d_sv1 = 100.0 * (vm - base_sv1_m) / base_sv1_m
        d_sv1_err = 100.0 * (vm / base_sv1_m) * np.sqrt((ve / vm) ** 2 + (base_sv1_e / base_sv1_m) ** 2)
        max_sy2_pct = max(max_sy2_pct, abs(d_sy2))
        max_sv1_pct = max(max_sv1_pct, abs(d_sv1))
        print(f"  NaRb a^3Sigma+ sensitivity [{tag}] ({nb_s}/{nt_s} bound): "
              f"S_Y2={sm:.2f}+/-{se:.2f} fs ({d_sy2:+.1f}+/-{d_sy2_err:.1f}%), "
              f"S_V(M1) delta={d_sv1:+.1f}+/-{d_sv1_err:.1f}%")
    assert max_sv1_pct < 22.0 and max_sy2_pct < 35.0
    print(f"  [PASS] All 4 DIM multi-ensemble trajectory suites converged with SEMs; benchmarked vs Man et al.")
    return dim_summary


# ==============================================================================
# SUITE 5: Multi-Block Coupled GOE RMT & Porter-Thomas Non-Exponential Scaling
# ==============================================================================
def suite_5_multiblock_rmt():
    print("\n" + "=" * 92)
    print("SUITE 5: Multi-Block Coupled GOE RMT Universal Scaling & Porter-Thomas Check")
    print("=" * 92)
    rng = np.random.default_rng(2026)
    rho0 = 1.0
    tau0 = 2.0 * np.pi * rho0
    w_std = np.sqrt(2.0 / (np.pi * rho0))  # exact universal capture T=1 (x=1)

    def sample_goe(N, rho, shift=0.0):
        v = np.sqrt(N) / (np.pi * rho)
        A = rng.normal(0.0, v, size=(N, N))
        H = (A + A.T) / np.sqrt(2.0)
        if shift != 0.0:
            H += shift * np.eye(N)
        return H

    N0 = 32
    n_mc_a = 400
    H0_eigs = np.array([np.linalg.eigvalsh(sample_goe(N0, rho0)) for _ in range(n_mc_a)])
    w0_sq = rng.normal(0.0, w_std, size=(n_mc_a, N0)) ** 2
    print("  [A] Single-channel GOE RMT <1 - |S|^2> (+/- MC SEM) vs Porter-Thomas flux & exponential:")
    print(f"      {'Xi':>8s} | {'RMT_exact':>16s} | {'PT_flux':>10s} | {'1-exp(-Xi)':>10s} | {'PT_unw(res)':>11s}")
    for Xi in [0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0]:
        Gq = Xi / tau0
        K = -0.5 * np.sum(w0_sq / (-H0_eigs + 0.5j * Gq), axis=1)
        S = (1.0 + 1j * K) / (1.0 - 1j * K)
        p_vals = 1.0 - np.abs(S) ** 2
        p_rmt, p_sem = mean_sem(p_vals)
        p_pt = float(P_porter_thomas_flux(Xi))
        p_exp = float(1.0 - np.exp(-Xi))
        p_unw = float(P_porter_thomas_unweighted(Xi))
        if Xi <= 0.01:
            assert abs(p_rmt - Xi) / Xi < 0.20
        if Xi == 1.0:
            assert 0.32 < p_rmt < 0.45 and p_rmt < p_exp - 0.18
        print(f"      {Xi:8.3f} | {p_rmt:7.5f}+/-{p_sem:7.5f} | {p_pt:10.5f} | {p_exp:10.5f} | {p_unw:11.5f}")

    Gamma_L = 0.08 / tau0
    N0_mb = 24
    n_mc_b = 100
    Xi_grid = [0.0, 0.01, 0.05, 0.2, 0.5, 1.0, 3.0, 10.0, 40.0]
    configs = [
        ("1blk_rho5_B0   ", [(5.0, 0.0)]),
        ("4blk_rho2_B0   ", [(2.0, 0.0), (2.0, 0.0), (2.0, 0.0), (2.0, 0.0)]),
        ("4blk_rho2_highB", [(2.0, 4.0), (2.0, -4.0), (2.0, 8.0), (2.0, -8.0)]),
    ]
    print("  [B] Multi-block coupled GOE normalized DOS-rise vs Xi_Q = Gamma_tot * tau_0:")
    for cname, bspecs in configs:
        dims = [N0_mb] + [int(round(N0_mb * rb / rho0)) for rb, _ in bspecs]
        tot_dim = sum(dims)
        sum_rb = sum(rb for rb, _ in bspecs)
        H_bases, C_units, w_vecs = [], [], []
        for _ in range(n_mc_b):
            Hd = np.zeros((tot_dim, tot_dim))
            Hd[:N0_mb, :N0_mb] = sample_goe(N0_mb, rho0, 0.0)
            Cu = np.zeros((tot_dim, tot_dim))
            off = N0_mb
            for (rb, sh), Nb in zip(bspecs, dims[1:]):
                Hd[off:off + Nb, off:off + Nb] = sample_goe(Nb, rb, sh)
                blk = rng.normal(0.0, 1.0, size=(N0_mb, Nb))
                Cu[:N0_mb, off:off + Nb] = blk
                Cu[off:off + Nb, :N0_mb] = blk.T
                off += Nb
            w = np.zeros(tot_dim)
            w[:N0_mb] = rng.normal(0.0, w_std, size=N0_mb)
            H_bases.append(Hd); C_units.append(Cu); w_vecs.append(w)

        T_vals = []
        for Xi in Xi_grid:
            sig = np.sqrt(Xi / (4.0 * np.pi ** 2 * rho0 * sum_rb)) if Xi > 0 else 0.0
            ts = []
            for Hd, Cu, w in zip(H_bases, C_units, w_vecs):
                M = -(Hd + sig * Cu) + 0.5j * Gamma_L * np.eye(tot_dim)
                x = np.linalg.solve(M, w)
                K = -0.5 * np.dot(w, x)
                S = (1.0 + 1j * K) / (1.0 - 1j * K)
                ts.append(1.0 - abs(S) ** 2)
            T_vals.append(float(np.mean(ts)))
        T0, Tmax = T_vals[0], T_vals[-1]
        fracs = [(tv - T0) / (Tmax - T0) for tv in T_vals]
        assert fracs[1] < 0.08
        assert 0.35 < fracs[4] < 0.70
        assert fracs[6] > 0.72
        print(f"      {cname}: T0={T0:.4f}, T40={Tmax:.4f} | Xi={Xi_grid[1:]} -> "
              + " ".join(f"{f:.2f}" for f in fracs[1:]))
    print("  [PASS] Multi-block GOE RMT collapses universally onto Xi_Q = Gamma_tot * tau_0 (even at high B).")


# ==============================================================================
# SUITE 6: 16-Isotopologue Rates, Uncertainties & Assumed Sensitivity Benchmarks
# ==============================================================================
def suite_6_all_species_table(dim_summary):
    print("\n" + "=" * 92)
    print("SUITE 6: 16-Isotopologue Rates, Statistical Uncertainties & Assumed EFG Sensitivity Benchmarks")
    print("=" * 92)

    # Calibrate dimensional scaling S_Y2 = C_geom * r_e * sqrt(mu_AB / De_dim) across the 4 DIM species
    cal_pts = [
        ("NaK",  22.99,  38.96, 3.50,  5274.0),
        ("NaRb", 22.99,  86.91, 3.643, 5030.85),
        ("KRb",  39.96,  86.91, 4.068, 4217.82),
        ("RbCs", 86.91, 132.91, 4.43,  3836.0),
    ]
    N_ens = dim_summary["NaK"]["N_ens"]
    C_per_sp = []
    C_ens_geom = np.ones(N_ens)
    for sp, m1, m2, re, De in cal_pts:
        mu = m1 * m2 / (m1 + m2)
        denom = re * np.sqrt(mu / De)
        sy_mean = dim_summary[sp]["SY2_fs"][0] * 1e-15
        C_per_sp.append(sy_mean / denom)
        C_ens_geom *= (dim_summary[sp]["ens"]["SY2_fs"] * 1e-15 / denom) ** 0.25
    C_geom = float(np.exp(np.mean(np.log(C_per_sp))))
    C_rel_std = float(np.std(C_per_sp, ddof=1) / np.mean(C_per_sp))  # cross-species model scatter
    C_ens_sem = float(np.std(C_ens_geom, ddof=1) / np.sqrt(N_ens))

    # Representative assumed reduction factors for the 6 unsimulated species, derived from the
    # 4 simulated complexes' dominant-nucleus M1/M2 average and M3 values:
    dom_rcx_list, dom_rlo_list, coh_list = [], [], []
    for sp in ("NaK", "NaRb", "KRb", "RbCs"):
        qA, qB, _, _ = EQQ_4ATOM[sp]
        dom_key = "rA" if abs(qA) > abs(qB) else "rB"
        dom_rcx_list.append(float(np.mean(dim_summary[sp]["ens"][f"{dom_key}_cx"])))
        dom_rlo_list.append(float(np.mean(dim_summary[sp]["ens"][f"{dom_key}_lo"])))
        coh_list.append(dim_summary[sp]["cohA"][0])
        coh_list.append(dim_summary[sp]["cohB"][0])
    r_cx_assumed = float(np.mean(dom_rcx_list))
    r_cx_spread = float(np.std(dom_rcx_list, ddof=1))
    r_lo_assumed = float(np.mean(dom_rlo_list))
    r_lo_spread = float(np.std(dom_rlo_list, ddof=1))
    coh_assumed = float(np.mean(coh_list))

    print(f"  Dimensional scaling across NaK, NaRb, KRb, RbCs: C_geom = {C_geom:.4e} +/- {C_ens_sem:.1e} (SEM) "
          f"[cross-species rel SD = {100*C_rel_std:.1f}%]")
    print(f"  Assumed reduction factors for 6 unsimulated pairs (from 4 DIM benchmarks): "
          f"r_cx = {r_cx_assumed:.2f} +/- {r_cx_spread:.2f}, r_lo = {r_lo_assumed:.2f} +/- {r_lo_spread:.2f}, "
          f"F_coh = {coh_assumed:.2f}")
    assert C_rel_std < 0.12

    # Published monomer eQq (Aldegunde & Hutson 2017 [1708.05734], exp where available else DFT),
    # dimer r_e (A), De (cm^-1), and Christianen et al. 2019 [1905.06691] Table I tau_RRKM(J=0) (us)
    SPECIES_DB = [
        # name,       dim_key, m1,   m2,   I1,  I2,  q1_MHz, q2_MHz, re_A,  De_cm1, tau_bare_us, J_init, m1_init, m2_init
        ("7Li23Na",   None,     7.0, 23.0, 1.5, 1.5,  0.038, -0.684, 2.88,  7104.0,   0.25, 0, 1.5,  1.5),
        ("6Li40K",    None,     6.0, 40.0, 1.0, 4.0, 0.0004,  1.066, 3.32,  6217.0,   0.67, 0, 1.0,  4.0),
        ("6Li85Rb",   None,     6.0, 85.0, 1.0, 2.5, 0.0002, -7.774, 3.43,  5928.0,   3.51, 1, 1.0,  2.5),
        ("6Li87Rb",   None,     6.0, 87.0, 1.0, 1.5, 0.0002, -3.760, 3.43,  5928.0,   3.51, 1, 1.0,  1.5),
        ("7Li133Cs",  None,     7.0,133.0, 1.5, 3.5,  0.017,  0.181, 3.67,  5875.0,   3.30, 0, 1.5,  3.5),
        ("23Na39K",   "NaK",   23.0, 39.0, 1.5, 1.5, -0.133, -0.613, 3.50,  5274.0,   5.96, 0, 1.5,  1.5),
        ("23Na40K",   "NaK",   23.0, 40.0, 1.5, 4.0, -0.187,  0.899, 3.50,  5274.0,  17.88, 1, 1.5, -4.0),
        ("23Na87Rb",  "NaRb",  23.0, 87.0, 1.5, 1.5, -0.132, -2.984, 3.643, 5030.85, 19.00, 0, 1.5,  1.5),
        ("23Na85Rb",  "NaRb",  23.0, 85.0, 1.5, 2.5, -0.132, -6.170, 3.643, 5030.85, 19.00, 0, 1.5,  2.5),
        ("23Na133Cs", None,    23.0,133.0, 1.5, 3.5, -0.097,  0.150, 3.85,  4954.0,  40.00, 0, 1.5,  3.5),
        ("40K87Rb",   "KRb",   40.0, 87.0, 4.0, 1.5,  0.450, -1.410, 4.068, 4217.82,  0.36, 1,-4.0,  0.5),
        ("39K85Rb",   "KRb",   39.0, 85.0, 1.5, 2.5, -0.249, -3.066, 4.068, 4217.82, 23.00, 0, 1.5,  2.5),
        ("39K133Cs",  None,    39.0,133.0, 1.5, 3.5, -0.182,  0.075, 4.28,  4069.0,  72.00, 0, 1.5,  3.5),
        ("40K133Cs",  None,    40.0,133.0, 4.0, 3.5,  0.227,  0.075, 4.28,  4069.0, 216.00, 1, 4.0,  3.5),
        ("87Rb133Cs", "RbCs",  87.0,133.0, 1.5, 3.5, -0.809,  0.060, 4.43,  3836.0, 253.00, 0, 1.5,  3.5),
        ("85Rb133Cs", "RbCs",  85.0,133.0, 2.5, 3.5, -1.611,  0.054, 4.43,  3836.0, 253.00, 0, 2.5,  3.5),
    ]

    print("\n  Note: 'DIM' rows use direct 4-atom DIM trajectories & heuristic M1/M2/M3 EFG models (errors = ensemble SEM).")
    print("        'Scaled*' rows use calibrated dimensional S_Y2 scaling & ASSUMED reduction factors (errors = model scatter).")
    print("        Xi_sens(2x) = (16/3)*max(Xi_M0, Xi_cx) and Xi_sens(5x) = (100/3)*max(Xi_M0, Xi_cx) are ASSUMED sensitivity factors,")
    print("        NOT proved ab initio upper bounds (cf. ~5x short-range 23Na enhancement in linear NaK-NaK, arXiv:2110.07501 Fig. 2d).\n")
    hdr = (f"  {'Species':10s} | {'Method':7s} | {'S_Y2(fs)':>11s} | {'G_M0':>7s} | {'G_cx(s^-1)':>13s} | "
           f"{'tau_Q_cx(ms)':>14s} | {'tau(us)':>6s} | {'Xi_cx':>9s} | {'P_PT(cx)':>9s} | {'Xi_s(2x)':>8s} | {'Xi_s(5x)':>8s} | {'k_req0':>6s}")
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))

    table_out = {}
    for row in SPECIES_DB:
        name, dkey, m1, m2, I1, I2, q1, q2, re, De, tau_us, Ji, m1_i, m2_i = row
        mu = m1 * m2 / (m1 + m2)
        tau_s = tau_us * 1e-6
        c1_off = 2.0 * (np.pi ** 2) * S_off_formula(I1, m1_i) * ((q1 * 1e6) ** 2)
        c2_off = 2.0 * (np.pi ** 2) * S_off_formula(I2, m2_i) * ((q2 * 1e6) ** 2)
        c1_diag = 2.0 * (np.pi ** 2) * S_diag_formula(I1, m1_i) * ((q1 * 1e6) ** 2)
        c2_diag = 2.0 * (np.pi ** 2) * S_diag_formula(I2, m2_i) * ((q2 * 1e6) ** 2)

        if dkey is not None:
            method = "DIM"
            ens = dim_summary[dkey]["ens"]
            SY2_arr_s = ens["SY2_fs"] * 1e-15
            tc0_arr = 4.0 * (np.pi ** 2) * SY2_arr_s
            G1_M0_arr = c1_off * tc0_arr
            G2_M0_arr = c2_off * tc0_arr
            G_M0_arr = 2.0 * (G1_M0_arr + G2_M0_arr)
            G_cx_arr = 2.0 * (ens["rA_cx"] * G1_M0_arr + ens["rB_cx"] * G2_M0_arr)
            G_lo_arr = 2.0 * (ens["rA_lo"] * G1_M0_arr + ens["rB_lo"] * G2_M0_arr)
            G_dm0_arr = 2.0 * (c1_diag * tc0_arr * ens["rA_cx"] * ens["cohA"]
                               + c2_diag * tc0_arr * ens["rB_cx"] * ens["cohB"])

            SY2_fs_m, SY2_fs_e = mean_sem(ens["SY2_fs"])
            G_M0, G_M0_e = mean_sem(G_M0_arr)
            G_cx, G_cx_e = mean_sem(G_cx_arr)
            G_lo, G_lo_e = mean_sem(G_lo_arr)
            tau_Q_cx_ms, tau_Q_cx_e = mean_sem(1e3 / G_cx_arr)
            G_dm0_cx, _ = mean_sem(G_dm0_arr)
        else:
            method = "Scaled*"
            SY2_s = C_geom * re * np.sqrt(mu / De)
            SY2_fs_m = SY2_s * 1e15
            # Relative uncertainty on S_Y2 combines cross-species calibration scatter and C_geom SEM
            rel_sy2 = np.sqrt(C_rel_std ** 2 + (C_ens_sem / C_geom) ** 2)
            SY2_fs_e = SY2_fs_m * rel_sy2
            tc0 = 4.0 * (np.pi ** 2) * SY2_s
            G_M0 = 2.0 * (c1_off + c2_off) * tc0
            G_M0_e = G_M0 * rel_sy2
            G_cx = r_cx_assumed * G_M0
            rel_cx = np.sqrt(rel_sy2 ** 2 + (r_cx_spread / r_cx_assumed) ** 2)
            G_cx_e = G_cx * rel_cx
            G_lo = r_lo_assumed * G_M0
            G_lo_e = G_lo * np.sqrt(rel_sy2 ** 2 + (r_lo_spread / r_lo_assumed) ** 2)
            tau_Q_cx_ms = 1e3 / G_cx
            tau_Q_cx_e = tau_Q_cx_ms * rel_cx
            G_dm0_cx = 2.0 * (c1_diag + c2_diag) * tc0 * r_cx_assumed * coh_assumed

        # Assumed sensitivity benchmarks (NOT ab initio upper bounds):
        # 2x RMS EFG enhancement + eta=1 (16/3) and 5x RMS EFG enhancement + eta=1 (100/3)
        G_base_max = max(G_M0, G_cx)
        G_sens_2x = (16.0 / 3.0) * G_base_max
        G_sens_5x = (100.0 / 3.0) * G_base_max

        Xi_M0 = G_M0 * tau_s
        Xi_cx = G_cx * tau_s
        Xi_cx_e = G_cx_e * tau_s
        Xi_sens_2x = G_sens_2x * tau_s
        Xi_sens_5x = G_sens_5x * tau_s
        P_pt_cx = float(P_porter_thomas_flux(Xi_cx))
        k_req_M0 = 1.0 / np.sqrt(Xi_M0)
        k_req_cx = 1.0 / np.sqrt(Xi_cx)

        assert Xi_M0 < 0.01, f"Unexpectedly large Xi_M0 for {name}: {Xi_M0}"
        assert Xi_sens_2x < 0.05, f"Unexpectedly large Xi_sens_2x for {name}: {Xi_sens_2x}"

        table_out[name] = {
            "method": method,
            "SY2_fs": (SY2_fs_m, SY2_fs_e),
            "G_M0": (G_M0, G_M0_e), "G_cx": (G_cx, G_cx_e), "G_lo": (G_lo, G_lo_e),
            "G_sens_2x": G_sens_2x, "G_sens_5x": G_sens_5x,
            "tau_Q_cx_ms": (tau_Q_cx_ms, tau_Q_cx_e),
            "tau_Q_M0_ms": 1e3 / G_M0,
            "tau_Q_s2x_ms": 1e3 / G_sens_2x,
            "tau_Q_lo_ms": 1e3 / G_lo,
            "tau_us": tau_us,
            "Xi_M0": Xi_M0, "Xi_cx": (Xi_cx, Xi_cx_e),
            "Xi_sens_2x": Xi_sens_2x, "Xi_sens_5x": Xi_sens_5x,
            "P_pt_cx": P_pt_cx, "G_dm0_cx": G_dm0_cx, "Xi_dm0_cx": G_dm0_cx * tau_s,
            "k_req_M0": k_req_M0, "k_req_cx": k_req_cx,
        }
        sy_str = f"{SY2_fs_m:5.2f}+/-{SY2_fs_e:4.2f}"
        gm0_str = f"{G_M0:7.2f}" if G_M0 >= 1.0 else f"{G_M0:7.3f}"
        gcx_str = f"{G_cx:6.2f}+/-{G_cx_e:5.2f}" if G_cx >= 0.5 else f"{G_cx:6.3f}+/-{G_cx_e:5.3f}"
        tq_str = f"{tau_Q_cx_ms:7.1f}+/-{tau_Q_cx_e:5.1f}" if tau_Q_cx_ms >= 50 else f"{tau_Q_cx_ms:6.2f}+/-{tau_Q_cx_e:4.2f}"
        print(f"  {name:10s} | {method:7s} | {sy_str:>11s} | {gm0_str} | {gcx_str:>13s} | "
              f"{tq_str:>14s} | {tau_us:6.2f} | {Xi_cx:9.2e} | {P_pt_cx:9.2e} | {Xi_sens_2x:8.2e} | {Xi_sens_5x:8.2e} | {k_req_M0:6.1f}")

    # Verify contrast between light/small-NQC pairs vs heavy Rb-containing pairs under 5x sensitivity
    for light_sp in ("7Li23Na", "6Li40K", "7Li133Cs", "23Na39K", "23Na40K", "23Na133Cs", "40K87Rb", "39K133Cs", "40K133Cs"):
        assert table_out[light_sp]["Xi_sens_5x"] < 0.005
    assert table_out["85Rb133Cs"]["Xi_sens_5x"] > 0.15  # enters onset under uniform 5x enhancement!

    # Additional reference points
    na_rb_chr = table_out["23Na87Rb"]["G_cx"][0] * 12.9e-6
    rbcs_exp = table_out["87Rb133Cs"]["G_cx"][0] * 530.0e-6
    rbcs_exp_s2 = table_out["87Rb133Cs"]["G_sens_2x"] * 530.0e-6
    rbcs_exp_s5 = table_out["87Rb133Cs"]["G_sens_5x"] * 530.0e-6
    nak_ns_ratio = S_off_formula(4.0, -3.0) / S_off_formula(4.0, -4.0)
    ens_nak = dim_summary["NaK"]["ens"]
    tc_nak = 4.0 * (np.pi ** 2) * ens_nak["SY2_fs"] * 1e-15
    G_nak_ns_arr = 2.0 * (ens_nak["rA_cx"] * 2.0 * (np.pi ** 2) * S_off_formula(1.5, 1.5) * (0.187e6 ** 2) * tc_nak
                          + ens_nak["rB_cx"] * 2.0 * (np.pi ** 2) * S_off_formula(4.0, -3.0) * (0.899e6 ** 2) * tc_nak)
    G_nak_ns, G_nak_ns_e = mean_sem(G_nak_ns_arr)
    print("\n  Additional reference points:")
    print(f"    23Na87Rb at Christianen tau=12.9 us: Xi_cx={na_rb_chr:.2e} (vs {table_out['23Na87Rb']['Xi_cx'][0]:.2e} at Liu 19 us)")
    print(f"    87Rb133Cs at Gregory 2020 tau_exp=530 us: Xi_cx={rbcs_exp:.2e}, P_PT={float(P_porter_thomas_flux(rbcs_exp)):.2e}, "
          f"Xi_sens(2x)={rbcs_exp_s2:.2e}, Xi_sens(5x)={rbcs_exp_s5:.2e}")
    print(f"    23Na40K non-stretched |3/2,-3> (40K enh={nak_ns_ratio:.3f}x): G_cx={G_nak_ns:.2f}+/-{G_nak_ns_e:.2f} s^-1, "
          f"tau_Q={1e3/G_nak_ns:.1f} ms, Xi_cx(J=1)={G_nak_ns*17.88e-6:.2e}")
    print(f"    k_req(cx) for Xi_cx=1: 23Na39K={table_out['23Na39K']['k_req_cx']:.0f}, 23Na40K={table_out['23Na40K']['k_req_cx']:.0f}, "
          f"23Na87Rb={table_out['23Na87Rb']['k_req_cx']:.1f}, 87Rb133Cs={table_out['87Rb133Cs']['k_req_cx']:.1f}, 85Rb133Cs={table_out['85Rb133Cs']['k_req_cx']:.1f}")
    print(f"    Max Delta m=0 (J-changing in B) Xi_dm0_cx across all 16 species: "
          f"{max(v['Xi_dm0_cx'] for v in table_out.values()):.2e}")
    print("  [PASS] All 16 species satisfy Xi_M0 < 0.01 and Xi_sens(2x) < 0.05 in zero E-field; 5x sensitivity differentiates light vs heavy Rb pairs.")
    return table_out


# ==============================================================================
# SUITE 7: Electric-Field J-Mixing Cascade & p-Wave Recollision Analysis
# ==============================================================================
def suite_7_field_cascades(table_out):
    print("\n" + "=" * 92)
    print("SUITE 7: Electric-Field J-Mixing Cascade & p-Wave Recollision Regimes")
    print("=" * 92)

    AU_EFIELD_V_CM = 5.14220674763e9

    def E_omega1_Vcm(Sd_au, tau_s, exact_fac=True):
        rho0_au = tau_s / (2.0 * np.pi * AU_TIME_S)
        pref = (np.sqrt(3.0) / 4.0) if exact_fac else 0.5
        return (pref / np.sqrt(Sd_au * rho0_au)) * AU_EFIELD_V_CM

    E_c_RbCs_man_dim = E_omega1_Vcm(39264.0, 1869e-6, exact_fac=False)
    E_c_NaK_man_dim  = E_omega1_Vcm(23860.0, 18.5e-6, exact_fac=False)
    assert abs(E_c_RbCs_man_dim - 3.7) < 0.05 and abs(E_c_NaK_man_dim - 47.7) < 0.5
    E_c_RbCs = E_omega1_Vcm(39264.0, 253.0e-6, exact_fac=True)
    E_c_NaK_J0 = E_omega1_Vcm(23860.0, 5.96e-6, exact_fac=True)
    E_c_NaK_J1 = E_omega1_Vcm(23860.0, 17.88e-6, exact_fac=True)
    print("  Corrected J-mixing thresholds E_(Omega=1) [exact sqrt(3)/4 vs Man Eq. 19 prefactor 1/2]:")
    print(f"    87Rb133Cs (J=0, 253 us):   {E_c_RbCs:.1f} V/cm (Man-Eq.19 rescaled: {E_c_RbCs*2/np.sqrt(3):.1f} V/cm; DIM: {E_c_RbCs_man_dim:.1f} V/cm; expt E < 7 V/cm)")
    print(f"    23Na39K   (J=0, 5.96 us):  {E_c_NaK_J0:.1f} V/cm (Man-Eq.19 rescaled: {E_c_NaK_J0*2/np.sqrt(3):.1f} V/cm; DIM: {E_c_NaK_man_dim:.1f} V/cm)")
    print(f"    23Na40K   (J=1, 17.9 us):  {E_c_NaK_J1:.1f} V/cm (Xi scaling; Bause levitated box: E = 411 V/cm >> E_c!)")
    assert E_c_RbCs > 7.0 and E_c_NaK_J1 < 100.0

    F_J_NaK = 103e-3 / 5.96e-6
    F_J_NaRb = F_J_NaK * (110.0 / 62.0) * ((3.643 / 3.50) ** 2) * (4000.0 / 4534.0)
    F_J_RbCs = F_J_NaK * (220.0 / 62.0) * ((4.43 / 3.50) ** 2) * (3000.0 / 4534.0)

    cascade_cases = [
        ("23Na40K (p-wave recoll., E=0)",   "23Na40K",   4.9e-3),
        ("23Na40K (E > 42 V/cm, M cons.)",  "23Na40K", 103.0e-3),
        ("23Na40K (E,B non-par., no J,M)",  "23Na40K",  24.5),
        ("23Na39K (E > 73 V/cm, M cons.)",  "23Na39K", 103.0e-3),
        ("23Na87Rb (E > E_c, M cons., Chr)","23Na87Rb", 12.9e-6 * F_J_NaRb),
        ("23Na87Rb (E > E_c, M cons., Liu)","23Na87Rb", 19.0e-6 * F_J_NaRb),
        ("87Rb133Cs (E > 8.7 V/cm, M cons.)","87Rb133Cs",253.0e-6 * F_J_RbCs),
    ]
    print(f"\n  {'Regime':34s} | {'tau_ext(ms)':>11s} | {'Xi_cx (+/-SEM)':>15s} | {'Xi_M0':>8s} | {'Xi_s(2x)':>8s} | {'P_PT(cx)':>8s} | {'Cascade?'}")
    print("  " + "-" * 110)
    for label, sp, tau_ext_s in cascade_cases:
        d = table_out[sp]
        Xi_cx = d["G_cx"][0] * tau_ext_s
        Xi_cx_e = d["G_cx"][1] * tau_ext_s
        Xi_M0 = d["G_M0"][0] * tau_ext_s
        Xi_s2 = d["G_sens_2x"] * tau_ext_s
        P_cx = float(P_porter_thomas_flux(Xi_cx))
        status = "FULL CASCADE" if Xi_cx >= 3.0 else ("ONSET" if Xi_s2 >= 0.5 else "NO")
        if Xi_cx < 0.05:
            xstr = f"{Xi_cx:7.4f}+/-{Xi_cx_e:6.4f}"
        elif Xi_cx < 10:
            xstr = f"{Xi_cx:7.3f}+/-{Xi_cx_e:5.3f}"
        else:
            xstr = f"{Xi_cx:7.1f}+/-{Xi_cx_e:4.1f}"
        print(f"  {label:34s} | {tau_ext_s*1e3:11.2f} | {xstr:>15s} | {Xi_M0:8.3f} | {Xi_s2:8.3f} | {P_cx:8.4f} | {status}")

    assert table_out["23Na40K"]["G_cx"][0] * 4.9e-3 < 0.02
    assert table_out["23Na40K"]["G_sens_2x"] * 4.9e-3 < 0.08
    assert table_out["23Na87Rb"]["G_cx"][0] * (12.9e-6 * F_J_NaRb) > 15.0
    assert table_out["87Rb133Cs"]["G_cx"][0] * (253.0e-6 * F_J_RbCs) > 100.0
    assert table_out["23Na40K"]["G_cx"][0] * 24.5 > 20.0
    print("  [PASS] Secondary E-field -> J-mixing -> nuclear-spin cascade verified; p-wave recollision alone stays << 1.")


# ==============================================================================
# SUITE 8: NSR, Tensor c_3 & Illustrative Non-Narrowed Scalar c_4 Contrast
# ==============================================================================
def suite_8_other_hyperfine_and_experiments(dim_summary, table_out):
    print("\n" + "=" * 92)
    print("SUITE 8: NSR, Tensor c_3 & Illustrative Non-Narrowed Homonuclear Scalar c_4 Contrast")
    print("=" * 92)

    nsr_specs = [
        ("23Na40K",  "NaK",  1.5, 4.0, 117.4, -97.0,  -48.4),
        ("23Na87Rb", "NaRb", 1.5, 1.5,  60.7, 983.8,  259.3),
        ("40K87Rb",  "KRb",  4.0, 1.5, -24.1, 419.5,  -48.2),
        ("87Rb133Cs","RbCs", 1.5, 3.5,  97.6, 193.7,  192.5),
    ]
    print("  [A] Comparison of motionally-narrowed hyperfine rates (s^-1, mean +/- ensemble SEM):")
    for sp, dkey, I1, I2, c1, c2, c3 in nsr_specs:
        ens = dim_summary[dkey]["ens"]
        L_arr = ens["L_rms"]
        tauL_arr = ens["tau_L_ps"] * 1e-12
        G_sr_arr = 2.0 * (
            ((2.0 * np.pi * c1) ** 2) * (2.0 * I1 / 3.0) * (L_arr ** 2) * tauL_arr
            + ((2.0 * np.pi * c2) ** 2) * (2.0 * I2 / 3.0) * (L_arr ** 2) * tauL_arr
        )
        G_sr_m, G_sr_e = mean_sem(G_sr_arr)
        tc_m = 4.0 * (np.pi ** 2) * dim_summary[dkey]["SY2_fs"][0] * 1e-15
        G_c3_est = 2.0 * ((2.0 * np.pi * c3) ** 2) * (I1 * I2 / 5.0) * tc_m
        G_q = table_out[sp]["G_cx"][0]
        assert G_sr_m < 0.03 * G_q and G_c3_est < 1e-4 * G_q
        print(f"      {sp:10s}: Gamma_Q(cx)={G_q:6.2f} s^-1 | Gamma_SR={G_sr_m:.3e}+/-{G_sr_e:.1e} s^-1 ({G_sr_m/G_q:.1e}x) | "
              f"Gamma_c3~{G_c3_est:.2e} s^-1")

    # Non-narrowed homonuclear scalar spin-spin exchange toy model (Delta E_Z = 0)
    # Serves as a qualitative/order-of-magnitude contrast against rank-2 motional narrowing;
    # NOT a quantitative model of exit-channel decay times in Gregory et al. (arXiv:2109.08016).
    c4_Rb2 = 25021.0  # Hz (Aldegunde & Hutson 2009 [0810.4709] Table I)
    c4_Cs2 = 12993.0  # Hz (Aldegunde & Hutson 2009 [0810.4709] Table I)

    c4_Rb2_rbcs_arr = dim_summary["RbCs"]["ens"]["f_AA"] * c4_Rb2
    c4_Cs2_rbcs_arr = dim_summary["RbCs"]["ens"]["f_BB"] * c4_Cs2
    c4_Rb2_krb_arr  = dim_summary["KRb"]["ens"]["f_BB"] * c4_Rb2
    c4_Rb2_rbcs, c4_Rb2_rbcs_e = mean_sem(c4_Rb2_rbcs_arr)
    c4_Cs2_rbcs, c4_Cs2_rbcs_e = mean_sem(c4_Cs2_rbcs_arr)
    c4_Rb2_krb, c4_Rb2_krb_e   = mean_sem(c4_Rb2_krb_arr)

    def exact_scalar_exchange_prob(I, m, c4_Hz, t_s):
        dim = int(round(2 * I + 1))
        m_vals = np.arange(I, -I - 0.5, -1.0)
        Iz = np.diag(m_vals)
        Ip = np.zeros((dim, dim), dtype=complex)
        for idx in range(dim - 1):
            mv = m_vals[idx + 1]
            Ip[idx, idx + 1] = np.sqrt(I * (I + 1.0) - mv * (mv + 1.0))
        Im = Ip.T.conj()
        H_dot = np.kron(Iz, Iz) + 0.5 * (np.kron(Ip, Im) + np.kron(Im, Ip))
        evals, evecs = np.linalg.eigh(H_dot)
        idx_m = int(round(I - m))
        psi0 = np.zeros(dim * dim, dtype=complex)
        psi0[idx_m * dim + idx_m] = 1.0
        coeffs = evecs.T.conj() @ psi0
        amp = np.sum((np.abs(coeffs) ** 2) * np.exp(-1j * 2.0 * np.pi * c4_Hz * evals * t_s))
        return float(1.0 - np.abs(amp) ** 2)

    assert exact_scalar_exchange_prob(1.5, 1.5, c4_Rb2_rbcs, 1e-3) < 1e-15
    assert exact_scalar_exchange_prob(3.5, 3.5, c4_Cs2_rbcs, 1e-3) < 1e-15

    tau_ex_041_ms, tau_ex_041_e = mean_sem(1e3 / (10.0 * c4_Rb2_rbcs_arr))
    tau_ex_040_ms, tau_ex_040_e = mean_sem(1e3 / (26.0 * c4_Cs2_rbcs_arr))
    P_max_041 = exact_scalar_exchange_prob(1.5, 0.5, c4_Rb2_rbcs, 1.0 / (10.0 * c4_Rb2_rbcs))
    P_max_040 = exact_scalar_exchange_prob(3.5, 2.5, c4_Cs2_rbcs, 1.0 / (26.0 * c4_Cs2_rbcs))
    assert abs(P_max_041 - 24.0 / 25.0) < 1e-13
    assert abs(P_max_040 - 168.0 / 169.0) < 1e-13

    P_ex_KRb = exact_scalar_exchange_prob(1.5, 0.5, c4_Rb2_krb, 360e-9)
    P_ex_KRb_ana = (24.0 / 25.0) * (np.sin(5.0 * np.pi * c4_Rb2_krb * 360e-9) ** 2)
    assert abs(P_ex_KRb - P_ex_KRb_ana) < 1e-14

    dnu_Z_NaK = (1.478 - (-0.324)) * MU_N_HZ_PER_G * 72.4
    P_het_NaK = (409.0 * np.sqrt(3.0 * 8.0) / (2.0 * dnu_Z_NaK)) ** 2

    ratio_gregory_040 = 0.2 / tau_ex_040_ms
    print("\n  [B] Illustrative non-narrowed homonuclear scalar c_4 contrast (Delta E_Z = 0):")
    print(f"      RbCs (0,5)_0 |3/2,7/2> (stretched): homonuclear c_4 = 0; tau_Q = {table_out['87Rb133Cs']['tau_Q_cx_ms'][0]:.1f} ms -> P_Q = {table_out['87Rb133Cs']['P_pt_cx']:.2e}")
    print(f"      RbCs (0,4)_1 |1/2,7/2>: <c4_Rb2>={c4_Rb2_rbcs/1e3:.2f}+/-{c4_Rb2_rbcs_e/1e3:.2f} kHz, internal tau_ex={tau_ex_041_ms:.4f}+/-{tau_ex_041_e:.4f} ms (Gregory 2021 exit tau_inel < 0.13 ms, 68% CL)")
    print(f"      RbCs (0,4)_0 |3/2,5/2>: <c4_Cs2>={c4_Cs2_rbcs/1e3:.2f}+/-{c4_Cs2_rbcs_e/1e3:.2f} kHz, internal tau_ex={tau_ex_040_ms:.4f}+/-{tau_ex_040_e:.4f} ms")
    print(f"         NOTE: Gregory et al. (2109.08016) report exit-channel tau_inel = 0.2 (+0.5, -0.1) ms (~{ratio_gregory_040:.0f}x larger than internal tau_ex);")
    print("               this toy internal-exchange estimate does NOT quantitatively match or reconcile Gregory et al.")
    print(f"      KRb  |-4, 1/2> (Hu 2021, 360 ns): <c4_Rb2>={c4_Rb2_krb/1e3:.2f}+/-{c4_Rb2_krb_e/1e3:.2f} kHz, P_ex={P_ex_KRb:.4f}, P_Q={table_out['40K87Rb']['P_pt_cx']:.2e} (both << 1)")
    print(f"      NaK  |3/2,-4>  (Bause 2021, 72.4 G): homonuclear c_4 = 0; heteronuclear detuning={dnu_Z_NaK/1e3:.1f} kHz -> P_het={P_het_NaK:.2e}")

    assert P_ex_KRb < 0.01
    assert P_het_NaK < 1e-3
    print("  [PASS] Motionally-narrowed hyperfine hierarchy verified; qualitative c_4 contrast and Gregory et al. discrepancy documented.")


def main():
    t0 = time.time()
    suite_1_man_diagnosis()
    suite_2_wigner3j_feingold_peres()
    suite_3_redfield_spin_algebra()
    dim_summary = suite_4_dim_efg_trajectories()
    suite_5_multiblock_rmt()
    table_out = suite_6_all_species_table(dim_summary)
    suite_7_field_cascades(table_out)
    suite_8_other_hyperfine_and_experiments(dim_summary, table_out)
    elapsed = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 92)


if __name__ == "__main__":
    main()
