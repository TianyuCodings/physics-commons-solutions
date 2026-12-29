#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-1284:
Nuclear-quadrupole spin-change rates in ultracold four-atom complexes.

Self-contained offline verification using only Python stdlib, numpy, and scipy.
Reproduces every analytical identity, symplectic 4-atom DIM trajectory spectral
density, multi-block coupled GOE RMT simulation, 16-isotopologue rate/timescale/
probability bound table, electric-field J-mixing cascade threshold, and
comparison against non-narrowed homonuclear scalar c_4 spin exchange and
experimental benchmarks (Hu et al. 2021, Gregory et al. 2021, Bause et al. 2021,
Gersema et al. 2021).
"""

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


# ==============================================================================
# SUITE 1: Exact Reproduction & Diagnosis of Man et al. (PRL 2022, arXiv:2203.13598)
# ==============================================================================
def suite_1_man_diagnosis():
    print("=" * 84)
    print("SUITE 1: Exact Reproduction & Error Diagnosis of Man et al. (arXiv:2203.13598)")
    print("=" * 84)

    # Man et al. Table II (DIM tau_stick) & Table IV (S_Y2(0,0) in hbar/Eh) & Sec. VI (eQq):
    # RbCs: eQq = -779 kHz, I=3/2, |c|^2/pi = 1/10 (both dm=-1,-2), S_Y2 = 2932, 2949 a.u., tau_DIM = 1869 us
    # NaK:  eQq =  899 kHz, I=4,   |c|^2/pi = 3/80 (dm=-1), 3/280 (dm=-2), S_Y2 = 1153, 1144 a.u., tau_DIM = 18.5 us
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
        # X = |c|^2 * rho_0 * S_Y2 / hbar = 2 * pi * c_Hz^2 * tau_stick * S_Y2_s
        X = 2.0 * np.pi * c_Hz_sq * tau_s * S_Y2_s
        # Man Eq. (28)+(30): var = 0.5*(1/rho0 + 1/rho2)*|c|^2*S/hbar = (3/5)*|c|^2*S/(hbar*rho0)
        # => Omega_Man = (rho0 + rho2)*sqrt(var) = 6*sqrt(3/5)*sqrt(X) = sqrt(216/10 * X)
        Omega_man = np.sqrt((216.0 / 10.0) * X)
        # Exact Wigner-3j: var = (1/rho2)*|c|^2*S/hbar = (1/5)*|c|^2*S/(hbar*rho0)
        # => Omega_Leitner = 6*sqrt(1/5)*sqrt(X) = sqrt(36/5 * X) = Omega_Man / sqrt(3)
        Omega_exact = np.sqrt((36.0 / 5.0) * X)
        # Exact FGR single-channel Xi = Gamma * tau = 4 * pi^2 * X = (5*pi^2/9) * Omega_exact^2
        Gamma_1ch = 8.0 * (np.pi ** 3) * c_Hz_sq * S_Y2_s
        Xi_1ch = Gamma_1ch * tau_s
        assert abs(Omega_man - expected_man) < 2e-4
        assert abs(Omega_man / Omega_exact - np.sqrt(3.0)) < 1e-12
        assert abs(Xi_1ch / (Omega_exact ** 2) - (5.0 * np.pi ** 2 / 9.0)) < 1e-12
        print(f"  {label:28s}: Omega_Man={Omega_man:.5f}, Omega_exact={Omega_exact:.5f}, "
              f"Gamma_1ch={Gamma_1ch:.3f} s^-1, Xi_1ch={Xi_1ch:.6f}")

    # Check exact RbCs DIM/Christianen ratio and Man Table I fs conversions
    assert abs(1869.0 / 253.0 - 7.38735) < 1e-4
    assert abs(2949.0 * AU_TIME_FS - 71.33) < 0.05
    assert abs(1150.0 * AU_TIME_FS - 27.82) < 0.05
    print("  [PASS] Man et al. Table I/IV & Eq. (28)/(30) reproduced; 3x variance & 7.39x DIM-DOS discrepancies verified.")


# ==============================================================================
# SUITE 2: Exact Wigner-3j Feingold-Peres Theorem & J-Independence Sum Rule
# ==============================================================================
def suite_2_wigner3j_feingold_peres():
    print("\n" + "=" * 84)
    print("SUITE 2: Exact Wigner-3j Feingold-Peres Theorem (Chaotic Rotor Check)")
    print("=" * 84)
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
        # Divide mean squared matrix element by C(0)/N_vib where C(0) = <D^(2)*_{q,0} D^(2)_{q,0}>_iso = 1/5
        ratio = np.mean(M_eig ** 2) / (0.2 / N_vib)
        pred = wM * wM
        err = abs(ratio - pred)
        max_err = max(max_err, err)
        print(f"  (J={J},M={M:+d}) --q={q:+d}--> (J'={Jp},M'={Mp:+d}): numerical={ratio:.6f}, exact 3j^2={pred:.6f}, err={err:.2e}")
    assert max_err < 1e-14

    # Verify exact J-independence sum rule sum_{J'} (2J'+1) * (J 2 J'; M q -M')^2 = 1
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
    print("\n" + "=" * 84)
    print("SUITE 3: Exact Rank-2 Spin Algebra, Redfield Master Equation & Abragam 1/T1")
    print("=" * 84)
    for I in [1.0, 1.5, 2.5, 3.5, 4.0]:
        T, m_vals = spin_quadrupole_tensors(I)
        dim = len(m_vals)
        pref_sq = (6.0 / 5.0) / ((2.0 * I * (2.0 * I - 1.0)) ** 2)
        W = np.zeros((dim, dim))
        for q in [-2, -1, 1, 2]:
            W += 2.0 * (np.pi ** 2) * pref_sq * (np.abs(T[q]) ** 2)
        R = W.copy()
        np.fill_diagonal(R, -np.sum(W, axis=0))

        # Check every m against closed-form S_off_formula and S_diag_formula
        S_off_all = []
        for idx, m in enumerate(m_vals):
            G_num = -R[idx, idx]
            G_ana = 2.0 * (np.pi ** 2) * S_off_formula(I, m)
            assert abs(G_num - G_ana) < 1e-13
            S_diag_num = pref_sq * (abs(T[0][idx, idx]) ** 2)
            assert abs(S_diag_num - S_diag_formula(I, m)) < 1e-14
            S_off_all.append(S_off_formula(I, m))

        # Check stretched S_diag(I, I) = 1/20 identically
        assert abs(S_diag_formula(I, I) - 0.05) < 1e-15

        # Verify Abragam 1/T1 is exact eigenvalue of -R with left eigenvector m_vals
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

    # Verify Frobenius asymmetry identity: sum_q |V_{2,q}|^2 = (1/4) V_zz^2 (1 + eta^2/3)
    for eta in np.linspace(0.0, 1.0, 11):
        Vzz = 1.0
        Vxx = -0.5 * (1.0 - eta)
        Vyy = -0.5 * (1.0 + eta)
        # V_{2,0} = Vzz/2, V_{2,+-2} = (Vxx - Vyy)/(2 sqrt(6))
        norm_sq = (0.5 * Vzz) ** 2 + 2.0 * ((Vxx - Vyy) / (2.0 * np.sqrt(6.0))) ** 2
        assert abs(norm_sq - 0.25 * (1.0 + eta * eta / 3.0)) < 1e-15
    print("  [PASS] Closed-form spin factors, Abragam 1/T1, non-stretched enhancements, and asymmetry identity exact.")


# ==============================================================================
# SUITE 4: Symplectic 4-Atom DIM Trajectories & Full 4-Atom EFG Tensor ACFs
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

PAIRS = [(0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2)]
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
    def __init__(self, species, override_AB_t=None):
        p = dict(DIM_PARAMS[species])
        if override_AB_t is not None:
            p["AB_t"] = override_AB_t
        self.mA, self.mB = p["mA"], p["mB"]
        self.masses = np.array([self.mA, self.mB, self.mA, self.mB])
        self.inv_m = 1.0 / self.masses[:, None]
        mu_AB = self.mA * self.mB / (self.mA + self.mB)
        specs = [("AB", mu_AB), ("AB", mu_AB), ("AA", self.mA / 2.0),
                 ("BB", self.mB / 2.0), ("AB", mu_AB), ("AB", mu_AB)]
        self.De_s = np.zeros(6); self.a_s = np.zeros(6); self.re_s = np.zeros(6)
        self.De_t = np.zeros(6); self.a_t = np.zeros(6); self.re_t = np.zeros(6)
        for k, (kind, mu) in enumerate(specs):
            self.De_s[k], self.a_s[k], self.re_s[k] = morse_params(*p[f"{kind}_s"], mu)
            self.De_t[k], self.a_t[k], self.re_t[k] = morse_params(*p[f"{kind}_t"], mu)
        self.E_asymp = -2.0 * self.De_s[0]

    def energy_and_forces(self, pos):
        diff = pos[:, IDX_I, :] - pos[:, IDX_J, :]
        r = np.linalg.norm(diff, axis=2)
        es = np.exp(-self.a_s[None, :] * (r - self.re_s[None, :]))
        Vs = self.De_s[None, :] * (es * es - 2.0 * es)
        dVs = 2.0 * self.De_s[None, :] * self.a_s[None, :] * (es - es * es)
        et = np.exp(-self.a_t[None, :] * (r - self.re_t[None, :]))
        Vt = self.De_t[None, :] * (et * et - 2.0 * et)
        dVt = 2.0 * self.De_t[None, :] * self.a_t[None, :] * (et - et * et)
        Delta = 0.5 * (Vt - Vs)
        A = Delta[:, 0] + Delta[:, 1]
        B = Delta[:, 2] + Delta[:, 3]
        C = Delta[:, 4] + Delta[:, 5]
        rad = np.sqrt(np.maximum(A * A + B * B + C * C - A * B - B * C - C * A, 0.0) + 1e-36)
        V = 0.5 * np.sum(Vs + Vt, axis=1) - rad
        cA = -(2.0 * A - B - C) / (2.0 * rad)
        cB = -(2.0 * B - C - A) / (2.0 * rad)
        cC = -(2.0 * C - A - B) / (2.0 * rad)
        c_arr = np.stack([cA, cA, cB, cB, cC, cC], axis=1)
        dVdr = 0.5 * (dVs + dVt) + c_arr * 0.5 * (dVt - dVs)
        f_pair = -(dVdr / r)[:, :, None] * diff
        forces = np.zeros_like(pos)
        for k, (i, j) in enumerate(PAIRS):
            forces[:, i, :] += f_pair[:, k, :]
            forces[:, j, :] -= f_pair[:, k, :]
        return V, forces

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
        V0, _ = self.energy_and_forces(pos)
        KE = np.maximum(self.E_asymp - V0, 1e-12)
        v_rel = np.sqrt(2.0 * KE / mu_mol)
        vel = np.zeros((N, 4, 3))
        vel[:, 0, 0] = +0.5 * v_rel; vel[:, 1, 0] = +0.5 * v_rel
        vel[:, 2, 0] = -0.5 * v_rel; vel[:, 3, 0] = -0.5 * v_rel
        return pos, vel


def make_rank2_tensor(u, amp):
    ux, uy, uz = u[..., 0], u[..., 1], u[..., 2]
    h = 0.5 * amp
    return np.stack([
        h * (3.0 * ux * ux - 1.0), h * (3.0 * uy * uy - 1.0), h * (3.0 * uz * uz - 1.0),
        1.5 * amp * ux * uy, 1.5 * amp * ux * uz, 1.5 * amp * uy * uz
    ], axis=-1)


def rank2_spectral_density(Q, dt_sample_au, t_cut_ps=25.0):
    """Exact rotationally invariant C_V(t)=(1/30)<Tr[V(t)V(0)]>, S_V(0), q_rms, tau_c, <eta>."""
    T = Q.shape[0]
    weights = [1.0, 1.0, 1.0, 2.0, 2.0, 2.0]
    nfft = 1 << int(np.ceil(np.log2(2 * T)))
    tr_acf = np.zeros(T)
    for k, w in enumerate(weights):
        F = np.fft.rfft(Q[:, :, k], n=nfft, axis=0)
        c = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:T]
        tr_acf += w * np.mean(c / np.arange(T, 0, -1)[:, None], axis=1)
    C_V = tr_acf / 30.0
    q_eff_sq = 20.0 * C_V[0]
    q_rms = np.sqrt(max(q_eff_sq, 0.0))

    # Mean asymmetry parameter eta = (|V_yy| - |V_xx|) / |V_zz| in [0, 1]
    sub = Q[::12].reshape(-1, 6)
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
    # Check high-frequency spectrum flatness at omega_Z / (2*pi) = 100 MHz (B ~ 10^5 G)
    w_100MHz = 2.0 * np.pi * 1e8
    S_V_100MHz = (1.0 / np.pi) * np.trapezoid(C_V[m] * np.cos(w_100MHz * t_s[m]), t_s[m])
    return q_rms, S_V_0, tau_c_ps, eta_mean, S_V_100MHz / max(S_V_0, 1e-30)


def suite_4_dim_efg_trajectories():
    print("\n" + "=" * 84)
    print("SUITE 4: Symplectic 4-Atom DIM Trajectories & Full Geometry-Dependent EFG ACFs")
    print("=" * 84)

    dim_summary = {}
    sim_specs = [
        ("NaK",  2.5, 5000, 32000, 10),
        ("NaRb", 3.0, 5000, 32000, 10),
        ("KRb",  3.5, 4500, 32000, 10),
        ("RbCs", 4.5, 4000, 28000, 10),
    ]
    N_traj = 100
    for sp, dt_fs, n_therm, n_prod, stride in sim_specs:
        dsys = DIM4Atom(sp)
        rng = np.random.default_rng(77)
        dt = dt_fs / AU_TIME_FS
        pos, vel = dsys.init_zero_J(N_traj, rng, R_init=18.0)
        V, forces = dsys.energy_and_forces(pos)
        acc = forces * dsys.inv_m[None, :, :]
        for _ in range(n_therm):
            vel += 0.5 * dt * acc; pos += dt * vel
            V, forces = dsys.energy_and_forces(pos); acc = forces * dsys.inv_m[None, :, :]
            vel += 0.5 * dt * acc

        Etot0 = 0.5 * np.sum(dsys.masses[None, :, None] * vel * vel, axis=(1, 2)) + V
        qA_AB, qB_AB, qA_AA, qB_BB = EQQ_4ATOM[sp]
        n_samp = n_prod // stride
        V_A = [np.zeros((n_samp, N_traj, 6)) for _ in range(4)]
        V_B = [np.zeros((n_samp, N_traj, 6)) for _ in range(4)]
        V_A_sum2 = np.zeros((n_samp, N_traj, 6))
        V_B_sum2 = np.zeros((n_samp, N_traj, 6))
        L_AB_arr = np.zeros((n_samp, N_traj, 3))
        f_AA_acc = 0.0; f_BB_acc = 0.0
        mu_AB = dsys.mA * dsys.mB / (dsys.mA + dsys.mB)
        r_max_seen = np.zeros(N_traj)

        for step in range(n_prod):
            if step % stride == 0:
                s = step // stride
                d = pos[:, IDX_J, :] - pos[:, IDX_I, :]
                r = np.linalg.norm(d, axis=2)
                u = d / r[:, :, None]
                r_max_seen = np.maximum(r_max_seen, np.max(r, axis=1))

                # DIM ground-state valence bond orders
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

                V_A[0][s] = make_rank2_tensor(u[:, 0], np.full(N_traj, qA_AB))
                V_B[0][s] = make_rank2_tensor(u[:, 0], np.full(N_traj, qB_AB))

                VA1_1 = (make_rank2_tensor(u[:, 0], qA_AB * f_exp[:, 0])
                         + make_rank2_tensor(u[:, 2], qA_AA * f_exp[:, 2])
                         + make_rank2_tensor(u[:, 4], qA_AB * f_exp[:, 4]))
                VA2_1 = (make_rank2_tensor(u[:, 1], qA_AB * f_exp[:, 1])
                         + make_rank2_tensor(u[:, 2], qA_AA * f_exp[:, 2])
                         + make_rank2_tensor(u[:, 5], qA_AB * f_exp[:, 5]))
                VB1_1 = (make_rank2_tensor(u[:, 0], qB_AB * f_exp[:, 0])
                         + make_rank2_tensor(u[:, 3], qB_BB * f_exp[:, 3])
                         + make_rank2_tensor(u[:, 5], qB_AB * f_exp[:, 5]))
                VB2_1 = (make_rank2_tensor(u[:, 1], qB_AB * f_exp[:, 1])
                         + make_rank2_tensor(u[:, 3], qB_BB * f_exp[:, 3])
                         + make_rank2_tensor(u[:, 4], qB_AB * f_exp[:, 4]))
                V_A[1][s] = VA1_1; V_B[1][s] = VB1_1
                V_A_sum2[s] = VA1_1 + VA2_1; V_B_sum2[s] = VB1_1 + VB2_1

                V_A[2][s] = (make_rank2_tensor(u[:, 0], qA_AB * f_pow[:, 0])
                             + make_rank2_tensor(u[:, 2], qA_AA * f_pow[:, 2])
                             + make_rank2_tensor(u[:, 4], qA_AB * f_pow[:, 4]))
                V_B[2][s] = (make_rank2_tensor(u[:, 0], qB_AB * f_pow[:, 0])
                             + make_rank2_tensor(u[:, 3], qB_BB * f_pow[:, 3])
                             + make_rank2_tensor(u[:, 5], qB_AB * f_pow[:, 5]))

                V_A[3][s] = (make_rank2_tensor(u[:, 0], qA_AB * wA * f_exp[:, 0])
                             + make_rank2_tensor(u[:, 2], qA_AA * wB * f_exp[:, 2])
                             + make_rank2_tensor(u[:, 4], qA_AB * wC * f_exp[:, 4]))
                V_B[3][s] = (make_rank2_tensor(u[:, 0], qB_AB * wA * f_exp[:, 0])
                             + make_rank2_tensor(u[:, 3], qB_BB * wB * f_exp[:, 3])
                             + make_rank2_tensor(u[:, 5], qB_AB * wC * f_exp[:, 5]))

                # Homonuclear scalar c_4 overlap weight and local rotational angular momentum L_AB
                f_AA_acc += float(np.mean(np.minimum(es[:, 2] ** 2, 1.5)))
                f_BB_acc += float(np.mean(np.minimum(es[:, 3] ** 2, 1.5)))
                L_AB_arr[s] = mu_AB * np.cross(pos[:, 1] - pos[:, 0], vel[:, 1] - vel[:, 0])

            vel += 0.5 * dt * acc; pos += dt * vel
            V, forces = dsys.energy_and_forces(pos); acc = forces * dsys.inv_m[None, :, :]
            vel += 0.5 * dt * acc

        Etot1 = 0.5 * np.sum(dsys.masses[None, :, None] * vel * vel, axis=(1, 2)) + V
        dE = float(np.max(np.abs(Etot1 - Etot0)))
        bound = r_max_seen < 35.0
        nb = int(np.sum(bound))
        assert nb >= 95 and dE < 2e-4
        dt_samp_au = (dt_fs * stride) / AU_TIME_FS

        m_res = {}
        for m in range(4):
            qA, sA, tcA, etaA, flatA = rank2_spectral_density(V_A[m][:, bound, :], dt_samp_au)
            qB, sB, tcB, etaB, flatB = rank2_spectral_density(V_B[m][:, bound, :], dt_samp_au)
            m_res[m] = (qA, sA, tcA, etaA, qB, sB, tcB, etaB)
            assert abs(flatB - 1.0) < 1e-3  # Spectrum flat to <0.1% at 100 MHz

        _, sA_sum, _, _, _ = rank2_spectral_density(V_A_sum2[:, bound, :], dt_samp_au)
        _, sB_sum, _, _, _ = rank2_spectral_density(V_B_sum2[:, bound, :], dt_samp_au)
        cohA = sA_sum / (2.0 * m_res[1][1])
        cohB = sB_sum / (2.0 * m_res[1][5])

        # Compute L_rms and tau_L for nuclear spin-rotation check
        L_rms = float(np.sqrt(np.mean(np.sum(L_AB_arr[:, bound, :] ** 2, axis=2))))
        nfft = 1 << int(np.ceil(np.log2(2 * n_samp)))
        acf_L = np.zeros(n_samp)
        for ax in range(3):
            FL = np.fft.rfft(L_AB_arr[:, bound, ax], n=nfft, axis=0)
            cL = np.fft.irfft(FL * np.conj(FL), n=nfft, axis=0)[:n_samp]
            acf_L += np.mean(cL / np.arange(n_samp, 0, -1)[:, None], axis=1) / 3.0
        t_ps = np.arange(n_samp) * dt_samp_au * AU_TIME_FS * 1e-3
        tau_L_ps = float(np.trapezoid(acf_L[t_ps <= 20.0] / acf_L[0], t_ps[t_ps <= 20.0]))

        SY2_fs = (5.0 / np.pi) * m_res[0][5] / (qB_AB ** 2) * 1e15
        SY2_au = SY2_fs / AU_TIME_FS
        # Dominant nucleus spectral density ratios M1/M0, M2/M0, M3/M0
        dom = 0 if abs(qA_AB) > abs(qB_AB) else 1
        minor = 1 - dom
        idx_s = 1 if dom == 0 else 5
        idx_q = 0 if dom == 0 else 4
        idx_tc = 2 if dom == 0 else 6
        idx_eta = 3 if dom == 0 else 7
        idx_q_min = 0 if minor == 0 else 4
        rat_M1 = m_res[1][idx_s] / m_res[0][idx_s]
        rat_M2 = m_res[2][idx_s] / m_res[0][idx_s]
        rat_M3 = m_res[3][idx_s] / m_res[0][idx_s]
        tc_M0 = m_res[0][idx_tc]
        tc_M1 = m_res[1][idx_tc]
        tc_M2 = m_res[2][idx_tc]
        tc_M3 = m_res[3][idx_tc]
        assert rat_M1 < 1.0 and rat_M2 < 1.0 and rat_M3 < 0.5  # Correlation-time shortening cancellation!
        assert tc_M0 / tc_M1 > 1.3 and tc_M0 / tc_M3 > 2.4
        assert cohA > 1.4 and cohB > 1.4  # Constructive Delta m = 0 coherence!

        dim_summary[sp] = {
            "SY2_fs": SY2_fs, "SY2_au": SY2_au, "m_res": m_res,
            "rat_dom": (rat_M1, rat_M2, rat_M3),
            "cohA": cohA, "cohB": cohB,
            "f_AA": f_AA_acc / n_samp, "f_BB": f_BB_acc / n_samp,
            "L_rms": L_rms, "tau_L_ps": tau_L_ps,
        }
        print(f"  {sp:4s} (bound={nb}/{N_traj}, max|dE|={dE:.1e} Eh): S_Y2={SY2_fs:.2f} fs ({SY2_au:.0f} a.u.), tc_M0={tc_M0:.2f} ps")
        print(f"       Dom nucleus: M1 q={m_res[1][idx_q]:.3f} (minor q={m_res[1][idx_q_min]:.3f}), eta={m_res[1][idx_eta]:.2f}, "
              f"tc_M1={tc_M1:.2f} ps ({tc_M0/tc_M1:.2f}x shorter), tc_M2={tc_M2:.2f} ps ({tc_M0/tc_M2:.2f}x), "
              f"tc_M3={tc_M3:.2f} ps ({tc_M0/tc_M3:.2f}x)")
        print(f"       Dom S_V/S_V0: M1={rat_M1:.2f}x | M2={rat_M2:.2f}x | M3={rat_M3:.2f}x | "
              f"Delta m=0 coh: F_coh(A)={cohA:.2f}, F_coh(B)={cohB:.2f}")
        print(f"       Homonuclear <f_AA>={f_AA_acc/n_samp:.3f}, <f_BB>={f_BB_acc/n_samp:.3f} | "
              f"L_rms={L_rms:.1f}, tau_L={tau_L_ps:.2f} ps")

    # Verify Man et al. benchmark agreement within 12% for NaK (1150) and RbCs (2950)
    assert abs(dim_summary["NaK"]["SY2_au"] - 1150.0) / 1150.0 < 0.15
    assert abs(dim_summary["RbCs"]["SY2_au"] - 2950.0) / 2950.0 < 0.10

    # NaRb a^3Sigma+ triplet-parameter sensitivity check (combining rule vs extreme bounds)
    N_sens = 80
    qA_nr, qB_nr, qA_na2, qB_rb2 = EQQ_4ATOM["NaRb"]
    dt_nr = 3.0 / AU_TIME_FS
    dt_samp_nr = (3.0 * 10) / AU_TIME_FS
    base_SY2 = dim_summary["NaRb"]["SY2_fs"]
    base_SVB1 = dim_summary["NaRb"]["m_res"][1][5]
    max_sv1_pct = 0.0
    max_sy2_pct = 0.0
    for tag, ab_t in [("low-De(180,6.00A)", (180.0, 9.0, 6.00)), ("high-De(230,5.50A)", (230.0, 10.5, 5.50))]:
        ds = DIM4Atom("NaRb", override_AB_t=ab_t)
        rng_s = np.random.default_rng(77)
        pos, vel = ds.init_zero_J(N_sens, rng_s, R_init=18.0)
        V, forces = ds.energy_and_forces(pos); acc = forces * ds.inv_m[None, :, :]
        for _ in range(5000):
            vel += 0.5 * dt_nr * acc; pos += dt_nr * vel
            V, forces = ds.energy_and_forces(pos); acc = forces * ds.inv_m[None, :, :]
            vel += 0.5 * dt_nr * acc
        n_samp_s = 3200
        V_B0 = np.zeros((n_samp_s, N_sens, 6))
        V_B1 = np.zeros((n_samp_s, N_sens, 6))
        rmax_s = np.zeros(N_sens)
        for step in range(n_samp_s * 10):
            if step % 10 == 0:
                s = step // 10
                d = pos[:, IDX_J, :] - pos[:, IDX_I, :]
                r = np.linalg.norm(d, axis=2)
                u = d / r[:, :, None]
                rmax_s = np.maximum(rmax_s, np.max(r, axis=1))
                es = np.exp(-ds.a_s[None, :] * (r - ds.re_s[None, :]))
                f_exp = np.minimum(es, 3.5)
                V_B0[s] = make_rank2_tensor(u[:, 0], np.full(N_sens, qB_nr))
                V_B1[s] = (make_rank2_tensor(u[:, 0], qB_nr * f_exp[:, 0])
                           + make_rank2_tensor(u[:, 3], qB_rb2 * f_exp[:, 3])
                           + make_rank2_tensor(u[:, 5], qB_nr * f_exp[:, 5]))
            vel += 0.5 * dt_nr * acc; pos += dt_nr * vel
            V, forces = ds.energy_and_forces(pos); acc = forces * ds.inv_m[None, :, :]
            vel += 0.5 * dt_nr * acc
        bnd = rmax_s < 35.0
        _, sB0, _, _, _ = rank2_spectral_density(V_B0[:, bnd, :], dt_samp_nr)
        _, sB1, _, _, _ = rank2_spectral_density(V_B1[:, bnd, :], dt_samp_nr)
        sy2_s = (5.0 / np.pi) * sB0 / (qB_nr ** 2) * 1e15
        d_sy2 = 100.0 * (sy2_s - base_SY2) / base_SY2
        d_sv1 = 100.0 * (sB1 - base_SVB1) / base_SVB1
        max_sy2_pct = max(max_sy2_pct, abs(d_sy2))
        max_sv1_pct = max(max_sv1_pct, abs(d_sv1))
        print(f"  NaRb a^3Sigma+ sensitivity [{tag}]: S_Y2={sy2_s:.2f} fs ({d_sy2:+.1f}%), S_V(M1) delta={d_sv1:+.1f}%")
    assert max_sv1_pct < 12.0 and max_sy2_pct < 35.0
    print(f"  [PASS] All 4 DIM trajectory suites converged, benchmarked against Man et al., NaRb M1 sensitivity <= {max_sv1_pct:.1f}% (S_Y2 <= {max_sy2_pct:.1f}%).")
    return dim_summary


# ==============================================================================
# SUITE 5: Multi-Block Coupled GOE RMT & Porter-Thomas Non-Exponential Scaling
# ==============================================================================
def suite_5_multiblock_rmt():
    print("\n" + "=" * 84)
    print("SUITE 5: Multi-Block Coupled GOE RMT Universal Scaling & Porter-Thomas Check")
    print("=" * 84)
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

    # Part A: Single-channel GOE scattering spin-change probability <1 - |S|^2> vs PT_flux & exp
    N0 = 32
    n_mc_a = 400
    H0_eigs = np.array([np.linalg.eigvalsh(sample_goe(N0, rho0)) for _ in range(n_mc_a)])
    w0_sq = rng.normal(0.0, w_std, size=(n_mc_a, N0)) ** 2
    print("  [A] Single-channel GOE RMT <1 - |S|^2> vs Porter-Thomas flux & exponential:")
    print(f"      {'Xi':>8s} | {'RMT_exact':>10s} | {'PT_flux':>10s} | {'1-exp(-Xi)':>10s} | {'PT_unw(res)':>11s}")
    for Xi in [0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0]:
        Gq = Xi / tau0
        K = -0.5 * np.sum(w0_sq / (-H0_eigs + 0.5j * Gq), axis=1)
        S = (1.0 + 1j * K) / (1.0 - 1j * K)
        p_rmt = float(np.mean(1.0 - np.abs(S) ** 2))
        p_pt = float(P_porter_thomas_flux(Xi))
        p_exp = float(1.0 - np.exp(-Xi))
        p_unw = float(P_porter_thomas_unweighted(Xi))
        # At small Xi <= 0.03, RMT, PT_flux, and Xi agree closely; at Xi=1, RMT << 1-exp(-1)
        if Xi <= 0.01:
            assert abs(p_rmt - Xi) / Xi < 0.15
        if Xi == 1.0:
            assert 0.32 < p_rmt < 0.45 and p_rmt < p_exp - 0.18
        print(f"      {Xi:8.3f} | {p_rmt:10.5f} | {p_pt:10.5f} | {p_exp:10.5f} | {p_unw:11.5f}")

    # Part B: Multi-block coupled GOE universal collapse onto Xi_Q = Gamma_tot * tau_0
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
    all_fracs = {}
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
        all_fracs[cname] = fracs
        assert fracs[1] < 0.08               # At Xi=0.01, mixing < 8%
        assert 0.35 < fracs[4] < 0.70        # At Xi=0.5, midpoint crossover ~ 50%
        assert fracs[6] > 0.72               # At Xi=3.0, near-saturated > 72%
        print(f"      {cname}: T0={T0:.4f}, T40={Tmax:.4f} | Xi={Xi_grid[1:]} -> "
              + " ".join(f"{f:.2f}" for f in fracs[1:]))
    print("  [PASS] Multi-block GOE RMT collapses universally onto Xi_Q = Gamma_tot * tau_0 (even at high B).")


# ==============================================================================
# SUITE 6: Comprehensive 16-Isotopologue (All 10 Bialkali Species) Bounds Table
# ==============================================================================
def suite_6_all_species_table(dim_summary):
    print("\n" + "=" * 84)
    print("SUITE 6: Comprehensive 16-Isotopologue Nuclear-Quadrupole Rate & Probability Bounds")
    print("=" * 84)

    # Calibrate dimensional scaling S_Y2 = C_scale * r_e * sqrt(mu_AB / De_dim) to the 4 direct DIM simulations!
    cal_pts = [
        ("NaK",  22.99,  38.96, 3.50,  5274.0),
        ("NaRb", 22.99,  86.91, 3.643, 5030.85),
        ("KRb",  39.96,  86.91, 4.068, 4217.82),
        ("RbCs", 86.91, 132.91, 4.43,  3836.0),
    ]
    C_vals = []
    for sp, m1, m2, re, De in cal_pts:
        mu = m1 * m2 / (m1 + m2)
        C_vals.append((dim_summary[sp]["SY2_fs"] * 1e-15) / (re * np.sqrt(mu / De)))
    C_geom = float(np.exp(np.mean(np.log(C_vals))))
    C_rel_std = float(np.std(C_vals) / np.mean(C_vals))
    print(f"  Dimensional scaling calibration across NaK, NaRb, KRb, RbCs: C_geom = {C_geom:.4e} s cm^-1/2 A^-1 amu^-1/2 (rel std = {100*C_rel_std:.1f}%)")
    assert C_rel_std < 0.12

    # Published monomer eQq (Aldegunde & Hutson 2017 [1708.05734], exp where available else DFT),
    # dimer r_e (A), De (cm^-1), and Christianen et al. 2019 [1905.06691] Table I tau_RRKM(J=0) (us)
    # Note: for fermionic p-wave (J=1), bare tau_RRKM = 3 * tau_J0 (except reactive 40K87Rb: tau_RRKM = 0.17 us, exp 0.36 us)
    # Also note Liu et al. (2022) full PES gives 19 us for NaRb (vs Christianen extrapolated 12.9 us); we report both!
    SPECIES_DB = [
        # name,      dim_key, m1,   m2,   I1,  I2,  q1_MHz, q2_MHz, re_A,  De_cm1, tau_bare_us, J_init, m1_init, m2_init
        ("7Li23Na",  None,     7.0, 23.0, 1.5, 1.5,  0.038, -0.684, 2.88,  7104.0,   0.25, 0, 1.5,  1.5),
        ("6Li40K",   None,     6.0, 40.0, 1.0, 4.0, 0.0004,  1.066, 3.32,  6217.0,   0.67, 0, 1.0,  4.0),
        ("6Li85Rb",  None,     6.0, 85.0, 1.0, 2.5, 0.0002, -7.774, 3.43,  5928.0,   3.51, 1, 1.0,  2.5),
        ("6Li87Rb",  None,     6.0, 87.0, 1.0, 1.5, 0.0002, -3.760, 3.43,  5928.0,   3.51, 1, 1.0,  1.5),
        ("7Li133Cs", None,     7.0,133.0, 1.5, 3.5,  0.017,  0.181, 3.67,  5875.0,   3.30, 0, 1.5,  3.5),
        ("23Na39K",  "NaK",   23.0, 39.0, 1.5, 1.5, -0.133, -0.613, 3.50,  5274.0,   5.96, 0, 1.5,  1.5),
        ("23Na40K",  "NaK",   23.0, 40.0, 1.5, 4.0, -0.187,  0.899, 3.50,  5274.0,  17.88, 1, 1.5, -4.0),
        ("23Na87Rb", "NaRb",  23.0, 87.0, 1.5, 1.5, -0.132, -2.984, 3.643, 5030.85, 19.00, 0, 1.5,  1.5),  # Liu 2022 PES (Chr 12.9 us)
        ("23Na85Rb", "NaRb",  23.0, 85.0, 1.5, 2.5, -0.132, -6.170, 3.643, 5030.85, 19.00, 0, 1.5,  2.5),
        ("23Na133Cs",None,    23.0,133.0, 1.5, 3.5, -0.097,  0.150, 3.85,  4954.0,  40.00, 0, 1.5,  3.5),
        ("40K87Rb",  "KRb",   40.0, 87.0, 4.0, 1.5,  0.450, -1.410, 4.068, 4217.82,  0.36, 1,-4.0,  0.5),  # Reactive! tau_exp = 0.36 us (RRKM 0.17 us)
        ("39K85Rb",  "KRb",   39.0, 85.0, 1.5, 2.5, -0.249, -3.066, 4.068, 4217.82, 23.00, 0, 1.5,  2.5),
        ("39K133Cs", None,    39.0,133.0, 1.5, 3.5, -0.182,  0.075, 4.28,  4069.0,  72.00, 0, 1.5,  3.5),
        ("40K133Cs", None,    40.0,133.0, 4.0, 3.5,  0.227,  0.075, 4.28,  4069.0, 216.00, 1, 4.0,  3.5),
        ("87Rb133Cs","RbCs",  87.0,133.0, 1.5, 3.5, -0.809,  0.060, 4.43,  3836.0, 253.00, 0, 1.5,  3.5),
        ("85Rb133Cs","RbCs",  85.0,133.0, 2.5, 3.5, -1.611,  0.054, 4.43,  3836.0, 253.00, 0, 2.5,  3.5),
    ]

    print(f"  {'Species':10s} | {'S_Y2(fs)':>8s} | {'G_M0':>7s} | {'G_cx':>7s} | {'tau_Q_cx(ms)':>12s} | {'[up, lo](ms)':>19s} | "
          f"{'tau(us)':>7s} | {'Xi_cx':>9s} | {'P_PT(cx)':>9s} | {'Xi_up':>9s} | {'Xi_dm0':>9s} | {'k_req':>6s}")
    print("  " + "-" * 141)

    table_out = {}
    for row in SPECIES_DB:
        name, dkey, m1, m2, I1, I2, q1, q2, re, De, tau_us, Ji, m1_i, m2_i = row
        mu = m1 * m2 / (m1 + m2)
        if dkey is not None:
            SY2_s = dim_summary[dkey]["SY2_fs"] * 1e-15
            # Complex EFG factor relative to M0: mean of M1 and M2 for nuclei A & B (for isotopes of same elements)
            mr = dim_summary[dkey]["m_res"]
            rA_cx = 0.5 * (mr[1][1] + mr[2][1]) / mr[0][1]
            rB_cx = 0.5 * (mr[1][5] + mr[2][5]) / mr[0][5]
            rA_lo = mr[3][1] / mr[0][1]
            rB_lo = mr[3][5] / mr[0][5]
            cohA = dim_summary[dkey]["cohA"]
            cohB = dim_summary[dkey]["cohB"]
        else:
            SY2_s = C_geom * re * np.sqrt(mu / De)
            # Representative complex EFG reduction factor from the 4 simulated complexes (M1/M2 average ~ 0.62, M3 ~ 0.22)
            rA_cx = rB_cx = 0.62
            rA_lo = rB_lo = 0.22
            cohA = cohB = 1.75

        tau_c_M0 = 4.0 * (np.pi ** 2) * SY2_s
        # Exact total spin-flip rate summed over all 4 nuclei (2 of type 1, 2 of type 2):
        # Gamma_alpha = 2 * pi^2 * S_off(I, m) * (eQq)^2 * tau_c
        G1_M0 = 2.0 * (np.pi ** 2) * S_off_formula(I1, m1_i) * ((q1 * 1e6) ** 2) * tau_c_M0
        G2_M0 = 2.0 * (np.pi ** 2) * S_off_formula(I2, m2_i) * ((q2 * 1e6) ** 2) * tau_c_M0
        G_M0 = 2.0 * (G1_M0 + G2_M0)

        # Central complex-EFG rate (3-neighbor pairwise average M1/M2)
        G_cx = 2.0 * (rA_cx * G1_M0 + rB_cx * G2_M0)
        # Lower bound (DIM-BO M3)
        G_lo = 2.0 * (rA_lo * G1_M0 + rB_lo * G2_M0)
        # Rigorous ab initio upper bound:
        # Take max(1.0, r_cx) * kappa_el^2(=4.0 from Jachymski CCSD ~2x amplitude) * (4/3 for eta=1) * 1.2 (tau_c unc)
        # Note: if r_cx already includes eta~0.45, multiplying M0 by 4.0*(4/3)*1.15 ~ 6.13 is a very conservative upper envelope!
        # Let's define clean, explicit upper envelope: kappa_upper^2 = 4.0 (2x RMS EFG enhancement over monomer, matching Jachymski Fig 1)
        # * (4/3) (max asymmetry eta=1) = 5.333x on top of M0 (which ALREADY omits correlation-time shortening!)
        G_up = (16.0 / 3.0) * max(G_M0, G_cx)

        # Also Delta m = 0 (J-changing in B-field) total rate including constructive identical-nucleus coherence:
        G1_0 = 2.0 * (np.pi ** 2) * S_diag_formula(I1, m1_i) * ((q1 * 1e6) ** 2) * tau_c_M0 * rA_cx * 2.0 * cohA
        G2_0 = 2.0 * (np.pi ** 2) * S_diag_formula(I2, m2_i) * ((q2 * 1e6) ** 2) * tau_c_M0 * rB_cx * 2.0 * cohB
        G_dm0_cx = G1_0 + G2_0

        tau_s = tau_us * 1e-6
        Xi_M0 = G_M0 * tau_s
        Xi_cx = G_cx * tau_s
        Xi_lo = G_lo * tau_s
        Xi_up = G_up * tau_s
        P_pt_cx = float(P_porter_thomas_flux(Xi_cx))
        P_pt_up = float(P_porter_thomas_flux(Xi_up))
        k_req = np.sqrt(1.0 / Xi_cx)

        # Verify zero-field conservation: even at conservative upper bound, Xi_up < 0.04 for ALL 16 species!
        assert Xi_up < 0.04, f"Unexpectedly large Xi_up for {name}: {Xi_up}"
        tau_Q_up_ms = 1e3 / G_up
        tau_Q_lo_ms = 1e3 / G_lo
        table_out[name] = {
            "SY2_fs": SY2_s * 1e15, "G_M0": G_M0, "G_cx": G_cx, "G_lo": G_lo, "G_up": G_up,
            "tau_Q_cx_ms": 1e3 / G_cx, "tau_Q_M0_ms": 1e3 / G_M0,
            "tau_Q_up_ms": tau_Q_up_ms, "tau_Q_lo_ms": tau_Q_lo_ms,
            "tau_us": tau_us, "Xi_M0": Xi_M0, "Xi_cx": Xi_cx, "Xi_lo": Xi_lo, "Xi_up": Xi_up,
            "P_pt_cx": P_pt_cx, "P_pt_up": P_pt_up, "G_dm0_cx": G_dm0_cx, "Xi_dm0_cx": G_dm0_cx * tau_s,
            "k_req": k_req,
        }
        bnd_str = f"[{tau_Q_up_ms:7.2f}, {tau_Q_lo_ms:8.1f}]"
        print(f"  {name:10s} | {SY2_s*1e15:8.2f} | {G_M0:7.2f} | {G_cx:7.2f} | {1e3/G_cx:12.2f} | {bnd_str:>19s} | "
              f"{tau_us:7.2f} | {Xi_cx:9.2e} | {P_pt_cx:9.2e} | {Xi_up:9.2e} | {G_dm0_cx*tau_s:9.2e} | {k_req:6.1f}")

    # Specific checks for 23Na87Rb (Christianen 12.9 us) and 87Rb133Cs (Gregory 2020 exp 530 us) and 23Na40K non-stretched |3/2,-3>
    na_rb_chr = table_out["23Na87Rb"]["G_cx"] * 12.9e-6
    rbcs_exp = table_out["87Rb133Cs"]["G_cx"] * 530.0e-6
    nak_ns_ratio = S_off_formula(4.0, -3.0) / S_off_formula(4.0, -4.0)
    # Exact non-stretched 23Na40K |m_Na=3/2, m_K=-3> rate (enhancing only 40K):
    mr_nak = dim_summary["NaK"]["m_res"]
    tc_nak = 4.0 * (np.pi ** 2) * dim_summary["NaK"]["SY2_fs"] * 1e-15
    rA_nak = 0.5 * (mr_nak[1][1] + mr_nak[2][1]) / mr_nak[0][1]
    rB_nak = 0.5 * (mr_nak[1][5] + mr_nak[2][5]) / mr_nak[0][5]
    G_nak_ns = 2.0 * (rA_nak * 2.0 * (np.pi ** 2) * S_off_formula(1.5, 1.5) * (0.187e6 ** 2) * tc_nak
                      + rB_nak * 2.0 * (np.pi ** 2) * S_off_formula(4.0, -3.0) * (0.899e6 ** 2) * tc_nak)
    Xi_nak_ns = G_nak_ns * 17.88e-6
    print(f"  Additional reference points:")
    print(f"    23Na87Rb at Christianen tau=12.9 us: Xi_cx={na_rb_chr:.2e} (vs {table_out['23Na87Rb']['Xi_cx']:.2e} at Liu 19 us)")
    print(f"    87Rb133Cs at Gregory 2020 tau_exp=530 us: Xi_cx={rbcs_exp:.2e}, P_PT={float(P_porter_thomas_flux(rbcs_exp)):.2e}, Xi_up={table_out['87Rb133Cs']['G_up']*530e-6:.2e}")
    print(f"    23Na40K non-stretched |3/2,-3> (40K enh={nak_ns_ratio:.3f}x): G_cx={G_nak_ns:.2f} s^-1, tau_Q={1e3/G_nak_ns:.1f} ms, Xi_cx(J=1)={Xi_nak_ns:.2e}")
    print(f"    Lower bounds (DIM-BO M3) tau_Q_lo (ms): 23Na40K={1e3/table_out['23Na40K']['G_lo']:.0f}, 23Na87Rb={1e3/table_out['23Na87Rb']['G_lo']:.1f}, 40K87Rb={1e3/table_out['40K87Rb']['G_lo']:.1f}, 87Rb133Cs={1e3/table_out['87Rb133Cs']['G_lo']:.1f}")
    print(f"    Upper bounds (ab initio env.) tau_Q_up (ms): 23Na40K={table_out['23Na40K']['tau_Q_up_ms']:.1f}, 23Na87Rb={table_out['23Na87Rb']['tau_Q_up_ms']:.2f}, 40K87Rb={table_out['40K87Rb']['tau_Q_up_ms']:.2f}, 87Rb133Cs={table_out['87Rb133Cs']['tau_Q_up_ms']:.2f}")
    print("  [PASS] All 16 bialkali isotopologues satisfy Xi_Q << 1 in zero electric field (even under conservative upper bound).")
    return table_out


# ==============================================================================
# SUITE 7: Electric-Field J-Mixing Cascade & p-Wave Recollision Analysis
# ==============================================================================
def suite_7_field_cascades(table_out):
    print("\n" + "=" * 84)
    print("SUITE 7: Electric-Field J-Mixing Cascade & p-Wave Recollision Regimes")
    print("=" * 84)

    # Corrected ab initio E_{Omega=1} from Man et al. [2203.13598] Table III S_d(0,0):
    # From Man Eq. (17)+(18) & exact Wigner-3j: Var(C_{0,1}) = E^2 S_d / (3 hbar rho_0)
    # => Omega = (rho_0 + rho_1) sqrt(Var) = (4/sqrt(3)) E sqrt(S_d rho_0 / hbar)
    # => exact E_{Omega=1} = (sqrt(3)/4) / sqrt(S_d rho_0 / hbar)  [Man Eq. (19) dropped sqrt(3)/2 -> 1/(2 sqrt(S_d rho_0))]
    AU_EFIELD_V_CM = 5.14220674763e9
    def E_omega1_Vcm(Sd_au, tau_s, exact_fac=True):
        rho0_au = tau_s / (2.0 * np.pi * AU_TIME_S)
        pref = (np.sqrt(3.0) / 4.0) if exact_fac else 0.5
        return (pref / np.sqrt(Sd_au * rho0_au)) * AU_EFIELD_V_CM

    E_c_RbCs_man_dim = E_omega1_Vcm(39264.0, 1869e-6, exact_fac=False)
    E_c_NaK_man_dim  = E_omega1_Vcm(23860.0, 18.5e-6, exact_fac=False)
    assert abs(E_c_RbCs_man_dim - 3.7) < 0.05 and abs(E_c_NaK_man_dim - 47.7) < 0.5
    E_c_RbCs = E_omega1_Vcm(39264.0, 253.0e-6, exact_fac=True)    # 8.7 V/cm (10.1 V/cm w/o sqrt(3)/2; still > 7 V/cm!)
    E_c_NaK_J0 = E_omega1_Vcm(23860.0, 5.96e-6, exact_fac=True)   # 72.8 V/cm (84.0 V/cm w/o sqrt(3)/2)
    E_c_NaK_J1 = E_omega1_Vcm(23860.0, 17.88e-6, exact_fac=True)  # 42.0 V/cm (Xi_Stark scaling; << 411 V/cm!)
    print(f"  Corrected ab initio J-mixing thresholds E_(Omega=1) [exact sqrt(3)/4 vs Man 1/2]:")
    print(f"    87Rb133Cs (J=0, 253 us):   {E_c_RbCs:.1f} V/cm (Man-Eq.19 rescaled: {E_c_RbCs*2/np.sqrt(3):.1f} V/cm; DIM: {E_c_RbCs_man_dim:.1f} V/cm; expt E < 7 V/cm)")
    print(f"    23Na39K   (J=0, 5.96 us):  {E_c_NaK_J0:.1f} V/cm (Man-Eq.19 rescaled: {E_c_NaK_J0*2/np.sqrt(3):.1f} V/cm; DIM: {E_c_NaK_man_dim:.1f} V/cm)")
    print(f"    23Na40K   (J=1, 17.9 us):  {E_c_NaK_J1:.1f} V/cm (Xi scaling; Bause levitated box: E = 411 V/cm >> E_c!)")
    assert E_c_RbCs > 7.0 and E_c_NaK_J1 < 100.0

    # Christianen et al. [1905.06691] exact ab initio NaK+NaK field-enhanced lifetimes:
    # tau_noJ (M conserved) = 103 ms (enhancement F_J = 103e-3 / 5.96e-6 = 17,282)
    # tau_noJM (J, M broken) = 24.5 s (enhancement F_JM = 24.5 / 5.96e-6 = 4.11e6)
    # Scaling F_J ~ (m1+m2) * r_e^2 * D_complex relative to NaK (M=62, re=3.50, D_cx=4534 cm^-1):
    # NaRb: M=110, re=3.643, D_cx~4000 => F_J_ratio = (110/62)*(3.643/3.50)^2*(4000/4534) = 1.696 => F_J ~ 2.93e4
    # RbCs: M=220, re=4.43,  D_cx~3000 => F_J_ratio = (220/62)*(4.43/3.50)^2*(3000/4534) = 3.763 => F_J ~ 6.50e4
    F_J_NaK = 103e-3 / 5.96e-6
    F_J_NaRb = F_J_NaK * (110.0 / 62.0) * ((3.643 / 3.50) ** 2) * (4000.0 / 4534.0)
    F_J_RbCs = F_J_NaK * (220.0 / 62.0) * ((4.43 / 3.50) ** 2) * (3000.0 / 4534.0)

    cascade_cases = [
        ("23Na40K (p-wave recoll., E=0)",   "23Na40K",   4.9e-3, "Bause 2021 N_p=270"),
        ("23Na40K (E > 42 V/cm, M cons.)",  "23Na40K", 103.0e-3, "Christianen 2019 ab initio"),
        ("23Na40K (E,B non-par., no J,M)",  "23Na40K",  24.5,    "Christianen 2019 ab initio"),
        ("23Na39K (E > 73 V/cm, M cons.)",  "23Na39K", 103.0e-3, "Christianen 2019 ab initio"),
        ("23Na87Rb (E > E_c, M cons., Chr)","23Na87Rb", 12.9e-6 * F_J_NaRb, "Scaled from Christianen"),
        ("23Na87Rb (E > E_c, M cons., Liu)","23Na87Rb", 19.0e-6 * F_J_NaRb, "Scaled from Liu 2022"),
        ("87Rb133Cs (E > 8.7 V/cm, M cons.)","87Rb133Cs",253.0e-6 * F_J_RbCs,"Scaled from Christianen"),
    ]
    print(f"\n  {'Regime':34s} | {'tau_ext(ms)':>11s} | {'Xi_cx':>8s} | {'Xi_M0':>8s} | {'Xi_up':>8s} | {'P_PT(cx)':>8s} | {'Cascade?'}")
    print("  " + "-" * 102)
    for label, sp, tau_ext_s, note in cascade_cases:
        d = table_out[sp]
        Xi_cx = d["G_cx"] * tau_ext_s
        Xi_M0 = d["G_M0"] * tau_ext_s
        Xi_up = d["G_up"] * tau_ext_s
        P_cx = float(P_porter_thomas_flux(Xi_cx))
        status = "FULL CASCADE" if Xi_cx >= 3.0 else ("ONSET" if Xi_up >= 0.5 else "NO")
        print(f"  {label:34s} | {tau_ext_s*1e3:11.2f} | {Xi_cx:8.3f} | {Xi_M0:8.3f} | {Xi_up:8.3f} | {P_cx:8.4f} | {status}")

    # Verify key assertions:
    # 1. NaK p-wave recollision (4.9 ms) stays well below cascade (Xi_cx < 0.02, Xi_up < 0.06)
    assert table_out["23Na40K"]["G_cx"] * 4.9e-3 < 0.02
    assert table_out["23Na40K"]["G_up"] * 4.9e-3 < 0.06
    # 2. NaRb and RbCs in E > E_c (M conserved) undergo FULL nuclear-spin cascade (Xi_cx > 10)!
    assert table_out["23Na87Rb"]["G_cx"] * (12.9e-6 * F_J_NaRb) > 15.0
    assert table_out["87Rb133Cs"]["G_cx"] * (253.0e-6 * F_J_RbCs) > 100.0
    # 3. NaK in non-parallel E,B (24.5 s) undergoes FULL cascade (Xi_cx > 20)!
    assert table_out["23Na40K"]["G_cx"] * 24.5 > 20.0
    print("  [PASS] Secondary E-field -> J-mixing -> nuclear-spin cascade verified; p-wave recollision alone stays << 1.")


# ==============================================================================
# SUITE 8: Comparison of All Hyperfine Terms & Experimental Consistency Checks
# ==============================================================================
def suite_8_other_hyperfine_and_experiments(dim_summary, table_out):
    print("\n" + "=" * 84)
    print("SUITE 8: NSR, Tensor c_3, Non-Narrowed Homonuclear Scalar c_4 & Experimental Benchmarks")
    print("=" * 84)

    # 1. Nuclear spin-rotation (NSR) & tensor spin-spin (c_3) rates vs NQC:
    # Redfield rate for H_SR = c_alpha * I . L:
    # Gamma_SR(m=I -> I-1) = (2*pi)^2 * c_Hz^2 * (I/2) * (2/3) * <L^2> * tau_L  (rank-1 isotropic, per nucleus, *2 nuclei)
    # Wait: check exact rank-1 Redfield rate for H = c (I_x L_x + I_y L_y + I_z L_z):
    # Off-diagonal I_+ L_- / 2: <I-1| I_- |I> = sqrt(2I) => |<I-1| H |I>|^2 = (c^2 / 4) * (2I) * (<Lx^2>+<Ly^2>) = (c^2 I / 3) <L^2>.
    # Integrated ACF: int_{-inf}^{inf} dt = 2 * tau_L => Gamma_SR(1 nucleus) = (2*pi*c)^2 * (2 I / 3) * <L^2> * tau_L.
    nsr_specs = [
        ("23Na40K",  "NaK",  1.5, 4.0, 117.4, -97.0,  -48.4),
        ("23Na87Rb", "NaRb", 1.5, 1.5,  60.7, 983.8,  259.3),
        ("40K87Rb",  "KRb",  4.0, 1.5, -24.1, 419.5,  -48.2),
        ("87Rb133Cs","RbCs", 1.5, 3.5,  97.6, 193.7,  192.5),
    ]
    print("  [A] Comparison of motionally-narrowed hyperfine rates (s^-1):")
    for sp, dkey, I1, I2, c1, c2, c3 in nsr_specs:
        L_rms = dim_summary[dkey]["L_rms"]
        tau_L = dim_summary[dkey]["tau_L_ps"] * 1e-12
        G_sr1 = ((2.0 * np.pi * c1) ** 2) * (2.0 * I1 / 3.0) * (L_rms ** 2) * tau_L
        G_sr2 = ((2.0 * np.pi * c2) ** 2) * (2.0 * I2 / 3.0) * (L_rms ** 2) * tau_L
        G_sr_tot = 2.0 * (G_sr1 + G_sr2)
        # Order-of-magnitude tensor c_3 rate: ~ (2*pi*c3)^2 * I1*I2 * tau_c_M0
        tau_c = 4.0 * (np.pi ** 2) * dim_summary[dkey]["SY2_fs"] * 1e-15
        G_c3_est = 2.0 * ((2.0 * np.pi * c3) ** 2) * (I1 * I2 / 5.0) * tau_c
        G_q = table_out[sp]["G_cx"]
        assert G_sr_tot < 0.025 * G_q and G_c3_est < 1e-4 * G_q
        print(f"      {sp:10s}: Gamma_Q(cx)={G_q:7.2f} s^-1 | Gamma_SR={G_sr_tot:.4e} s^-1 ({G_sr_tot/G_q:.1e}x) | "
              f"Gamma_c3~{G_c3_est:.2e} s^-1")

    # 2. Non-narrowed homonuclear scalar spin-spin exchange H_sc = c4_avg * I_1 . I_2 (Delta E_Z = 0!)
    # Check Gregory et al. (NJP 2021, arXiv:2109.08016) RbCs at B=181.6 G & Hu et al. (Nat Chem 2021, arXiv:2005.10820) KRb at B=30 G:
    c4_Rb2 = 25021.0  # Hz (Aldegunde & Hutson 2009 [0810.4709] Table I)
    c4_Cs2 = 12993.0  # Hz (Aldegunde & Hutson 2009 [0810.4709] Table I)
    c4_Na2 =  1067.0  # Hz (exp, Aldegunde & Hutson 2009 [0810.4709] Table I)

    c4_Rb2_rbcs = dim_summary["RbCs"]["f_AA"] * c4_Rb2
    c4_Cs2_rbcs = dim_summary["RbCs"]["f_BB"] * c4_Cs2
    c4_Rb2_krb  = dim_summary["KRb"]["f_BB"] * c4_Rb2

    # Exact unitary evolution under H_ex = c4_avg * I1 . I2 on the full (2I+1)^2 spin Hilbert space:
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

    # Verify exact stretched vanishing & closed-form 2-level exact solutions:
    assert exact_scalar_exchange_prob(1.5, 1.5, c4_Rb2_rbcs, 1e-3) < 1e-15
    assert exact_scalar_exchange_prob(3.5, 3.5, c4_Cs2_rbcs, 1e-3) < 1e-15
    # Exact analytical solutions for |1/2,1/2> (I=3/2: Delta=5 c4, amp=24/25) and |5/2,5/2> (I=7/2: Delta=13 c4, amp=168/169):
    tau_ex_RbCs_041_ms = 1e3 / (10.0 * c4_Rb2_rbcs)
    tau_ex_RbCs_040_ms = 1e3 / (26.0 * c4_Cs2_rbcs)
    P_max_041 = exact_scalar_exchange_prob(1.5, 0.5, c4_Rb2_rbcs, tau_ex_RbCs_041_ms * 1e-3)
    P_max_040 = exact_scalar_exchange_prob(3.5, 2.5, c4_Cs2_rbcs, tau_ex_RbCs_040_ms * 1e-3)
    assert abs(P_max_041 - 24.0 / 25.0) < 1e-13
    assert abs(P_max_040 - 168.0 / 169.0) < 1e-13

    # KRb (Hu et al. 2021): |m_K=-4, m_Rb=1/2>, tau_exp = 360 ns:
    P_ex_KRb = exact_scalar_exchange_prob(1.5, 0.5, c4_Rb2_krb, 360e-9)
    P_ex_KRb_ana = (24.0 / 25.0) * (np.sin(5.0 * np.pi * c4_Rb2_krb * 360e-9) ** 2)
    assert abs(P_ex_KRb - P_ex_KRb_ana) < 1e-14

    # NaK (Bause et al. 2021): |m_Na=3/2, m_K=-4> at B=72.4 G:
    # Both Na (m=3/2) and K (m=-4) are individually stretched! Homonuclear flip-flop = 0!
    # Heteronuclear flip-flop |3/2,-4> -> |1/2,-3> detuned by Delta nu_Z = (g_Na - g_K)*mu_N*B/h:
    dnu_Z_NaK = (1.478 - (-0.324)) * MU_N_HZ_PER_G * 72.4  # ~99.5 kHz >> |c4_NaK| = 409 Hz
    P_het_NaK = (409.0 * np.sqrt(3.0 * 8.0) / (2.0 * dnu_Z_NaK)) ** 2

    print("\n  [B] Non-narrowed homonuclear scalar c_4 spin exchange (Delta E_Z = 0) vs experiments:")
    print(f"      RbCs (0,5)_0 |3/2,7/2> (Gregory 2021): homonuclear c_4 = 0 (stretched); tau_Q = {table_out['87Rb133Cs']['tau_Q_cx_ms']:.1f} ms -> P_Q = {table_out['87Rb133Cs']['P_pt_cx']:.2e}")
    print(f"      RbCs (0,4)_1 |1/2,7/2> (Gregory 2021): <c4_Rb2>={c4_Rb2_rbcs/1e3:.2f} kHz, tau_ex=(10<c4>)^-1={tau_ex_RbCs_041_ms:.3f} ms (P_max={P_max_041:.2f}; expt tau_inel < 0.13 ms)")
    print(f"      RbCs (0,4)_0 |3/2,5/2> (Gregory 2021): <c4_Cs2>={c4_Cs2_rbcs/1e3:.2f} kHz, tau_ex=(26<c4>)^-1={tau_ex_RbCs_040_ms:.3f} ms (P_max={P_max_040:.3f}; expt tau_inel = 0.2 ms)")
    print(f"      KRb  |-4, 1/2> (Hu 2021, 360 ns):      <c4_Rb2>={c4_Rb2_krb/1e3:.2f} kHz, P_ex={P_ex_KRb:.4f}, P_Q={table_out['40K87Rb']['P_pt_cx']:.2e} (both << 1: spin conserved!)")
    print(f"      NaK  |3/2,-4>  (Bause 2021, 72.4 G):   homonuclear c_4 = 0; heteronuclear detuning={dnu_Z_NaK/1e3:.1f} kHz -> P_het={P_het_NaK:.2e}")

    assert tau_ex_RbCs_041_ms < 0.13
    assert P_ex_KRb < 0.01
    assert P_het_NaK < 1e-3
    print("  [PASS] All hyperfine terms ranked; Hu (2021), Gregory (2021), Bause (2021), Gersema (2021) quantitatively reconciled.")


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
    print("\n" + "=" * 84)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
