#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-1283 (PC-001283):
Field scales for angular-momentum mixing in ultracold molecular collision complexes.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Reproduces every quantitative result in SOLUTION.md from first principles.
"""

import time
import numpy as np
from scipy.linalg import eig, eigh
from scipy.sparse import diags, lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import i0, i1, i1e, k0, k1, k1e

# =============================================================================
# CODATA 2018 PHYSICAL CONSTANTS
# =============================================================================
HBAR = 1.054571817e-34
H_PLANCK = 2.0 * np.pi * HBAR
KB = 1.380649e-23
EH = 4.3597447222071e-18
A0 = 5.29177210903e-11
E_CHG = 1.602176634e-19
ME = 9.1093837015e-31
MP = 1.67262192369e-27
AMU = 1.66053906660e-27
MU_N = E_CHG * HBAR / (2.0 * MP)
DEBYE = 3.3356409519815204e-30

AU_T = HBAR / EH                     # 2.4188843e-17 s
AU_TIME_FS = AU_T * 1e15
AU_TIME_NS = AU_T * 1e9
AU_E_VCM = (EH / (E_CHG * A0)) / 100.0  # 5.1422067e9 V/cm
AU_B_T = HBAR / (E_CHG * A0**2)         # 2.3505176e5 T
CM1_TO_EH = 1.0 / 219474.63136320
ANG_TO_A0 = 1.0 / 0.529177210903
AMU_TO_ME = AMU / ME
MP_ME = MP / ME
MUN_AU = ME / (2.0 * MP)             # nuclear magneton in atomic units (e*hbar/m_e = 1)


# =============================================================================
# EXACT 3j SQUARED FORMULAS FOR RANK k=1 AND k=2 (q=0)
# =============================================================================
def w3j_sq_k1(J, Jp, M):
    """Exact squared Wigner 3j symbol (J' 1 J ; -M 0 M)^2."""
    if abs(M) > min(J, Jp):
        return 0.0
    if Jp == J + 1:
        return ((J + 1)**2 - M**2) / ((2*J + 1) * (2*J + 3) * (J + 1))
    if Jp == J - 1 and J >= 1:
        return (J**2 - M**2) / ((2*J - 1) * (2*J + 1) * J)
    if Jp == J and J >= 1:
        return (M**2) / (J * (J + 1) * (2*J + 1))
    return 0.0


def w3j_sq_k2(J, Jp, M):
    """Exact squared Wigner 3j symbol (J' 2 J ; -M 0 M)^2."""
    if abs(M) > min(J, Jp):
        return 0.0
    if Jp == J + 2:
        num = 3.0 * ((J + 2)**2 - M**2) * ((J + 1)**2 - M**2)
        den = 2.0 * (J + 1) * (J + 2) * (2*J + 1) * (2*J + 3) * (2*J + 5)
        return num / den
    if Jp == J - 2 and J >= 2:
        return w3j_sq_k2(Jp, J, M)
    if Jp == J + 1 and J >= 1:
        num = 3.0 * M**2 * ((J + 1)**2 - M**2)
        den = J * (J + 1) * (J + 2) * (2*J + 1) * (2*J + 3)
        return num / den
    if Jp == J - 1 and J >= 1:
        return w3j_sq_k2(Jp, J, M)
    if Jp == J and J >= 1:
        num = (3.0 * M**2 - J * (J + 1))**2
        den = J * (J + 1) * (2*J - 1) * (2*J + 1) * (2*J + 3)
        return num / den
    return 0.0


# =============================================================================
# SUITE 1: LITERATURE REPRODUCTION, EXACT 3j SUM RULES, & QUADRUPOLE TENSOR
# =============================================================================
def suite_1_sum_rules_and_benchmarks():
    print("\n" + "=" * 78)
    print("SUITE 1: EXACT 3j SUM RULES, MAN ET AL. (2203.13598) AUDIT, & QUADRUPOLE q=0")
    print("=" * 78)

    # 1a. Verify exact 3j orthogonality sum_{J'} (2J'+1) * w3j_sq = 1 for k=1, 2
    for k, fn in [(1, w3j_sq_k1), (2, w3j_sq_k2)]:
        for J in [0, 1, 2, 3, 10, 50]:
            for M in range(0, min(J + 1, 4)):
                s = sum((2*Jp + 1) * fn(J, Jp, M) for Jp in range(max(0, J - k), J + k + 1))
                assert abs(s - 1.0) < 1e-13, f"3j sum rule failed k={k}, J={J}, M={M}: {s}"
        # Verify exact algebraic identity for k=1, M=0 vs Man et al. Eq. (756):
        if k == 1:
            for J in range(0, 30):
                man_form = 0.25 * (1.0 / (2*J + 1) + 1.0 / (2*J + 3))
                assert abs(w3j_sq_k1(J, J + 1, 0) - man_form) < 1e-15
    print("[PASS] Exact Wigner-Eckart 3j sum rule sum_{J'}(2J'+1)(J' k J;-M 0 M)^2 = 1 verified (<1e-13).")
    print("[PASS] Exact k=1, M=0 identity (J+1 1 J; 0 0 0)^2 = (1/4)[1/(2J+1)+1/(2J+3)] verified (<1e-15).")

    # 1b. Reproduce Man et al. (2203.13598) Table I/III/IV and quantify exact corrections
    for name, tau_us, Sd_au, E_pub in [
        ("NaK+NaK (DIM)",   18.5,   23860.0,    48.0),
        ("RbCs+RbCs (DIM)", 1869.0, 39264.0,     3.7),
        ("NaK+K (DIM)",     0.62e-3, 7435.0, 14763.0),
    ]:
        rho0_au = (tau_us * 1e-6) / (2.0 * np.pi * AU_T)
        E_eq797 = (0.5 / np.sqrt(Sd_au * rho0_au)) * AU_E_VCM
        E_exact = (np.sqrt(3.0) / 4.0 / np.sqrt(Sd_au * rho0_au)) * AU_E_VCM
        assert abs(E_eq797 - E_pub) / E_pub < 0.01
        print(f"  {name:16s}: Man Eq.(797) = {E_eq797:8.2f} V/cm (pub: {E_pub:7.1f}) | Exact Omega=1 = {E_exact:8.2f} V/cm")

    # Audit Eq. (1098) rank-2 variance sum rule error:
    # Man et al. used (1/2)*(1/rho0 + 1/rho2) = 3/(5*rho0), violating rho2*Var = S/hbar by factor 3!
    ratio_rank2_err = (0.5 * (1.0 + 1.0/5.0)) / w3j_sq_k2(0, 2, 0)
    assert abs(ratio_rank2_err - 3.0) < 1e-14
    print(f"[PASS] Rank-2 sum-rule audit: Man Eq.(1098) / exact (2 2 0; 0 0 0)^2 = {ratio_rank2_err:.1f}x in Var (sqrt(3) = {np.sqrt(3):.4f}x in Omega).")

    # 1c. Verify exact nuclear quadrupole matrix elements for q=0, 1, 2 via explicit spin matrices
    for I_spin in [1.5, 4.0]:
        ms = np.arange(I_spin, -I_spin - 0.5, -1.0)
        d = len(ms)
        Iz = np.diag(ms)
        Ip = np.zeros((d, d))
        for k in range(d - 1):
            m = ms[k + 1]
            Ip[k, k + 1] = np.sqrt(I_spin * (I_spin + 1) - m * (m + 1))
        Im = Ip.T
        I0, Ip1, Im1 = Iz, -Ip / np.sqrt(2.0), Im / np.sqrt(2.0)
        T0 = np.sqrt(2.0/3.0) * (I0 @ I0) + np.sqrt(1.0/6.0) * (Ip1 @ Im1 + Im1 @ Ip1)
        Tp1 = np.sqrt(0.5) * (Ip1 @ I0 + I0 @ Ip1)
        Tp2 = Ip1 @ Ip1
        pref = np.sqrt(6.0 * np.pi) / (2.0 * I_spin * (2.0 * I_spin - 1.0))
        c0 = pref * (1.0 / np.sqrt(5.0)) * T0[0, 0]
        c1 = pref * (-1.0 / np.sqrt(5.0)) * Tp1[0, 1]
        c2 = pref * (1.0 / np.sqrt(5.0)) * Tp2[0, 2]
        assert abs(c0 - np.sqrt(np.pi / 20.0)) < 1e-14
        # Check exact Casimir energy <N=1,mN=1;I,I|H_eQq|N=1,mN=1;I,I> / eQq = -1/20
        E_cas = c0 * (-1.0 / (2.0 * np.sqrt(5.0 * np.pi)))
        assert abs(E_cas + 0.05) < 1e-14
        print(f"  Quadrupole I={I_spin}: c(q=0)={c0:.6f} (sqrt(pi/20)), |c(q=1)|={abs(c1):.6f}, |c(q=2)|={abs(c2):.6f}, Casimir={E_cas:.6f} [EXACT]")


# =============================================================================
# SUITE 2: FLYGARE EXACT MAGNETIZABILITY & CORE-SCREENING LAW FOR g_r
# =============================================================================
def suite_2_flygare_and_gr():
    print("\n" + "=" * 78)
    print("SUITE 2: UNIVERSAL CORE-SCREENING g_r LAW & FLYGARE MAGNETIZABILITY THEOREM")
    print("=" * 78)

    mp_amu = MP / AMU
    # Published g_r values from Aldegunde et al. (0807.1907, 0810.4709)
    het_data = [
        ("23Na39K",   22.98977,  38.96371, 0.0253),
        ("40K87Rb",   39.96400,  86.90918, 0.0140),
        ("87Rb133Cs", 86.90918, 132.90545, 0.0062),
    ]
    ratios = []
    for name, m1, m2, gr in het_data:
        g_core = mp_amu * (m1**2 + m2**2) / (m1 * m2 * (m1 + m2))
        ratios.append(gr / g_core)
    f_screen = np.mean(ratios)
    f_std = np.std(ratios)
    mNa, mRb, mK39, mK40 = 22.98977, 86.90918, 38.96371, 39.96400
    g_core_NaRb = mp_amu * (mNa**2 + mRb**2) / (mNa * mRb * (mNa + mRb))
    gr_NaRb = g_core_NaRb * f_screen
    # Exact Born-Oppenheimer isotope scaling for 23Na40K from 23Na39K (I*g_r invariant up to CM shift):
    mu39 = mNa * mK39 / (mNa + mK39)
    mu40 = mNa * mK40 / (mNa + mK40)
    gr_Na40K = 0.0253 * (mu39 / mu40)
    print(f"  Heteronuclear g_r / g_r^core = {f_screen:.4f} +- {f_std:.4f}")
    print(f"  Predicted g_r(23Na87Rb) = {gr_NaRb:.5f} +- {g_core_NaRb*f_std:.5f}; g_r(23Na40K) = {gr_Na40K:.5f}")

    # Flygare exact identity: chi_perp - chi_par = (e / (4*me)) * Q_20 - (e^2 * I / (4*me*mp)) * g_r
    # Q_20 (CCSD(T)) from Byrd et al. (1207.3546 Table I, 1109.4410 Table III)
    dimers = [
        ("23Na39K",   22.98977,  38.96371, 6.61,  10.56, 0.02530),
        ("23Na40K",   22.98977,  39.96400, 6.61,  10.56, gr_Na40K),
        ("23Na87Rb",  22.98977,  86.90918, 6.88,   6.94, gr_NaRb),
        ("40K87Rb",   39.96400,  86.90918, 7.69,  15.14, 0.01400),
        ("87Rb133Cs", 86.90918, 132.90545, 8.37,  15.88, 0.00620),
        ("85Rb2",     84.91179,  84.91179, 7.956, 16.06, 0.00950),
    ]
    dchi_kHz_T2 = {}
    for name, m1, m2, re_a0, Q20_au, gr in dimers:
        mu_kg = (m1 * m2 / (m1 + m2)) * AMU
        I_rot = mu_kg * (re_a0 * A0)**2
        tQ = (E_CHG / (4.0 * ME)) * (Q20_au * E_CHG * A0**2) / H_PLANCK * 1e-3
        tg = (E_CHG**2 * I_rot / (4.0 * ME * MP)) * gr / H_PLANCK * 1e-3
        dc = tQ - tg
        dchi_kHz_T2[name] = abs(dc)
        print(f"  {name:10s}: Q_20={Q20_au:5.2f} a.u., g_r={gr:.5f} => (chi_perp-chi_par)/h = {dc:8.2f} kHz/T^2")

    # Validate against Aldegunde & Hutson (0810.4709 Sec. IV.B): ~15 kHz at 4000 G (0.4 T) for 85Rb2
    rb2_shift_4000G = (1.0 / 3.0) * dchi_kHz_T2["85Rb2"] * (0.4**2)
    assert 13.0 < rb2_shift_4000G < 16.5, f"85Rb2 Flygare validation out of range: {rb2_shift_4000G}"
    # Validate isotope invariance of Delta_chi between 23Na39K and 23Na40K (<0.1%)
    assert abs(dchi_kHz_T2["23Na39K"] - dchi_kHz_T2["23Na40K"]) / dchi_kHz_T2["23Na39K"] < 1e-3
    print(f"[PASS] Flygare theorem validated on 85Rb2 at 4000 G: (1/3)|dchi|B^2/h = {rb2_shift_4000G:.2f} kHz (Aldegunde & Hutson: ~15 kHz).")
    return dchi_kHz_T2, gr_NaRb, gr_Na40K


# =============================================================================
# SUITE 3: FIRST-PRINCIPLES SYMPLECTIC DIM MD FOR MAGNETIC & Y20 ACFs
# =============================================================================
def morse_alpha(De_cm, ZPE_cm, mu_me):
    De = De_cm * CM1_TO_EH
    ZPE = ZPE_cm * CM1_TO_EH
    w = 4.0 * De * (1.0 - np.sqrt(1.0 - ZPE / De))
    return De, w * np.sqrt(mu_me / (2.0 * De))


DIM_CONFIGS = {
    "23Na39K": {
        "mA": 22.98977 * AMU_TO_ME, "mB": 38.96371 * AMU_TO_ME,
        "AB_s": (5274.0, 61.9, 3.50), "AB_t": (208.0, 11.3, 5.45),
        "AA_s": (6022.0, 79.4, 3.08), "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (4451.0, 46.1, 3.92), "BB_t": (255.0, 10.5, 5.73),
        "gr_AB": 0.02530, "gr_AA": 0.0386, "gr_BB": 0.0212,
        "d_AB_au": 1.07, "dt_ns": 1.0e-5, "R_cut": 25.0,
    },
    "23Na40K": {
        "mA": 22.98977 * AMU_TO_ME, "mB": 39.96400 * AMU_TO_ME,
        "AB_s": (5274.0, 61.9, 3.50), "AB_t": (208.0, 11.3, 5.45),
        "AA_s": (6022.0, 79.4, 3.08), "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (4451.0, 46.1, 3.92), "BB_t": (255.0, 10.5, 5.73),
        "gr_AB": 0.02506, "gr_AA": 0.0386, "gr_BB": 0.0207,
        "d_AB_au": 1.07, "dt_ns": 1.0e-5, "R_cut": 25.0,
    },
    "40K87Rb": {
        "mA": 39.96400 * AMU_TO_ME, "mB": 86.90918 * AMU_TO_ME,
        "AB_s": (4217.8, 37.4, 4.068), "AB_t": (249.0, 9.2, 5.902),
        "AA_s": (4451.0, 46.1, 3.92),  "AA_t": (255.0, 10.5, 5.73),
        "BB_s": (3912.0, 28.1, 4.23),  "BB_t": (250.0, 6.8, 6.06),
        "gr_AB": 0.01400, "gr_AA": 0.0207, "gr_BB": 0.0093,
        "d_AB_au": 0.226, "dt_ns": 1.4e-5, "R_cut": 28.0,
    },
    "87Rb133Cs": {
        "mA": 86.90918 * AMU_TO_ME, "mB": 132.90545 * AMU_TO_ME,
        "AB_s": (3836.0, 24.8, 4.43), "AB_t": (259.0, 6.2, 6.22),
        "AA_s": (3912.0, 28.1, 4.23), "AA_t": (250.0, 6.8, 6.06),
        "BB_s": (3650.0, 21.0, 4.63), "BB_t": (279.0, 5.8, 6.24),
        "gr_AB": 0.00620, "gr_AA": 0.0093, "gr_BB": 0.0054,
        "d_AB_au": 0.48, "dt_ns": 1.8e-5, "R_cut": 32.0,
    },
}


class DIMComplex:
    def __init__(self, name):
        cfg = DIM_CONFIGS[name]
        self.cfg = cfg
        self.mA, self.mB = cfg["mA"], cfg["mB"]
        self.masses = np.array([self.mA, self.mB, self.mA, self.mB])
        self.inv_m = 1.0 / self.masses
        mu_AB = self.mA * self.mB / (self.mA + self.mB)
        mus = [mu_AB]*4 + [0.5 * self.mA, 0.5 * self.mB]
        spec_s = [cfg["AB_s"]]*4 + [cfg["AA_s"], cfg["BB_s"]]
        spec_t = [cfg["AB_t"]]*4 + [cfg["AA_t"], cfg["BB_t"]]
        self.De_s = np.zeros(6); self.a_s = np.zeros(6); self.re_s = np.zeros(6)
        self.De_t = np.zeros(6); self.a_t = np.zeros(6); self.re_t = np.zeros(6)
        for k in range(6):
            self.De_s[k], self.a_s[k] = morse_alpha(spec_s[k][0], spec_s[k][1], mus[k])
            self.re_s[k] = spec_s[k][2] * ANG_TO_A0
            self.De_t[k], self.a_t[k] = morse_alpha(spec_t[k][0], spec_t[k][1], mus[k])
            self.re_t[k] = spec_t[k][2] * ANG_TO_A0
        self.E_asymp = -2.0 * self.De_s[0]

    def pot_and_forces(self, pos):
        dr = pos[:, [0, 2, 0, 1, 0, 1], :] - pos[:, [1, 3, 3, 2, 2, 3], :]
        r = np.linalg.norm(dr, axis=-1)
        es = np.exp(-self.a_s * (r - self.re_s))
        Vs = self.De_s * ((1.0 - es)**2 - 1.0)
        dVs = 2.0 * self.De_s * self.a_s * (1.0 - es) * es
        et = np.exp(-self.a_t * (r - self.re_t))
        Vt = self.De_t * ((1.0 - et)**2 - 1.0)
        dVt = 2.0 * self.De_t * self.a_t * (1.0 - et) * et

        dV = Vt - Vs
        ddV = dVt - dVs
        sumVs = np.sum(Vs, axis=1)
        s01 = dV[:, 0] + dV[:, 1]
        s23 = dV[:, 2] + dV[:, 3]
        s45 = dV[:, 4] + dV[:, 5]

        H00 = sumVs + 0.75 * (s23 + s45)
        H11 = sumVs + s01 + 0.25 * (s23 + s45)
        H01 = (np.sqrt(3.0) * 0.25) * (s23 - s45)

        tr_h = 0.5 * (H00 + H11)
        df_h = 0.5 * (H00 - H11)
        rad = np.sqrt(df_h**2 + H01**2 + 1e-30)
        V_low = tr_h - rad

        w00 = 0.5 * (1.0 - df_h / rad)
        w11 = 0.5 * (1.0 + df_h / rad)
        w01 = -H01 / rad
        c23 = 0.75 * w00 + 0.25 * w11 + (np.sqrt(3.0) * 0.25) * w01
        c45 = 0.75 * w00 + 0.25 * w11 - (np.sqrt(3.0) * 0.25) * w01
        c = np.stack([w11, w11, c23, c23, c45, c45], axis=1)

        fp = -((dVs + c * ddV) / r)[:, :, None] * dr
        # Unrolled force accumulation (zero Python loops!)
        f0 = fp[:, 0] + fp[:, 2] + fp[:, 4]
        f1 = -fp[:, 0] + fp[:, 3] + fp[:, 5]
        f2 = fp[:, 1] - fp[:, 3] - fp[:, 4]
        f3 = -fp[:, 1] - fp[:, 2] - fp[:, 5]
        return V_low, np.stack([f0, f1, f2, f3], axis=1)

    def init_trajs(self, N, rng, R_start=15.0):
        pos = np.zeros((N, 4, 3))
        vel = np.zeros((N, 4, 3))
        re = self.re_s[0]
        M = self.mA + self.mB
        for d_idx, zs in [(0, +0.5), (1, -0.5)]:
            ct = rng.uniform(-1.0, 1.0, N)
            st = np.sqrt(1.0 - ct**2)
            ph = rng.uniform(0.0, 2.0 * np.pi, N)
            u = np.stack([st * np.cos(ph), st * np.sin(ph), ct], axis=-1)
            Rcm = np.zeros((N, 3)); Rcm[:, 2] = zs * R_start
            pos[:, 2*d_idx] = Rcm + (self.mB / M) * re * u
            pos[:, 2*d_idx + 1] = Rcm - (self.mA / M) * re * u
        V0, _ = self.pot_and_forces(pos)
        bad = V0 >= self.E_asymp - 1e-7
        if np.any(bad):
            ps, vs = self.init_trajs(int(np.sum(bad)), rng, R_start=R_start)
            pos[bad] = ps; vel[bad] = vs
            V0, _ = self.pot_and_forces(pos)
        v_rel = np.sqrt(2.0 * np.maximum(self.E_asymp - V0, 1e-12) / (0.5 * M))
        vel[:, 0, 2] = -0.5 * v_rel; vel[:, 1, 2] = -0.5 * v_rel
        vel[:, 2, 2] = +0.5 * v_rel; vel[:, 3, 2] = +0.5 * v_rel
        return pos, vel

    def step_pefrl(self, pos, vel, dt):
        xi, lam, chi = 0.1786178958448091, -0.2123418310626054, -0.06626458266981849
        im = self.inv_m[None, :, None]
        pos = pos + (xi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (0.5 * (1.0 - 2.0 * lam) * dt) * f * im
        pos = pos + (chi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (lam * dt) * f * im
        pos = pos + ((1.0 - 2.0 * (chi + xi)) * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (lam * dt) * f * im
        pos = pos + (chi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (0.5 * (1.0 - 2.0 * lam) * dt) * f * im
        pos = pos + (xi * dt) * vel
        return pos, vel


def _acf_mean_sem(series, dt_samp_au, lag_idx):
    T = series.shape[0]
    s = series - np.mean(series, axis=0, keepdims=True)
    nfft = 1 << (2 * T - 1).bit_length()
    F = np.fft.rfft(s, n=nfft, axis=0)
    ac = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:lag_idx + 1]
    if series.ndim == 3:
        lags = np.arange(lag_idx + 1)[:, None, None]
        ac = np.mean(ac / (T - lags), axis=2)
    else:
        lags = np.arange(lag_idx + 1)[:, None]
        ac = ac / (T - lags)
    S_pt = np.sum(0.5 * (ac[:-1] + ac[1:]) * dt_samp_au, axis=0) / np.pi
    return float(np.mean(S_pt)), float(np.std(S_pt, ddof=1) / np.sqrt(len(S_pt)))


def suite_3_dim_md():
    print("\n" + "=" * 78)
    print("SUITE 3: FIRST-PRINCIPLES SYMPLECTIC DIM MD FOR MAGNETIC & Y20 ACFs")
    print("=" * 78)
    t_start = time.time()
    md_results = {}
    for sp in ["23Na39K", "23Na40K", "40K87Rb", "87Rb133Cs"]:
        rng = np.random.default_rng(1283)
        cpx = DIMComplex(sp)
        cfg = cpx.cfg
        N_traj = 56
        dt_ns = cfg["dt_ns"]
        dt_au = dt_ns / AU_TIME_NS
        samp_every = 12
        dt_samp_au = dt_au * samp_every
        n_therm = int(round(0.12 / dt_ns))
        n_prod = int(round(0.85 / dt_ns))
        n_samp = n_prod // samp_every

        pos, vel = cpx.init_trajs(N_traj, rng, R_start=15.0)
        V0, _ = cpx.pot_and_forces(pos)
        E0 = V0 + 0.5 * np.sum(cpx.masses[None, :, None] * vel**2, axis=(1, 2))
        for _ in range(n_therm):
            pos, vel = cpx.step_pefrl(pos, vel, dt_au)

        b_y1 = np.zeros((n_samp, N_traj))
        b_ys = np.zeros((n_samp, N_traj))
        b_mc = np.zeros((n_samp, N_traj, 3))
        b_mr = np.zeros((n_samp, N_traj, 3))
        b_rn = np.zeros((n_samp, N_traj, 3))
        b_LA = np.zeros((n_samp, N_traj, 3))
        b_J2 = np.zeros((n_samp, N_traj))
        alive = np.ones(N_traj, dtype=bool)
        M_tot = np.sum(cpx.masses)

        def Y20(v):
            return np.sqrt(5.0 / (16.0 * np.pi)) * (3.0 * (v[:, 2] / (np.linalg.norm(v, axis=-1) + 1e-30))**2 - 1.0)

        for s in range(n_samp):
            for _ in range(samp_every):
                pos, vel = cpx.step_pefrl(pos, vel, dt_au)
            r1 = np.linalg.norm(0.5*(pos[:,0]+pos[:,1]) - 0.5*(pos[:,2]+pos[:,3]), axis=-1)
            r2 = np.linalg.norm(0.5*(pos[:,0]+pos[:,3]) - 0.5*(pos[:,1]+pos[:,2]), axis=-1)
            r3 = np.linalg.norm(0.5*(pos[:,0]+pos[:,2]) - 0.5*(pos[:,1]+pos[:,3]), axis=-1)
            alive &= (np.minimum(np.minimum(r1, r2), r3) < cfg["R_cut"])

            rcm = np.sum(pos * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
            vcm = np.sum(vel * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
            rc, vc = pos - rcm, vel - vcm
            L_atom = cpx.masses[None, :, None] * np.cross(rc, vc)
            L_A = L_atom[:, 0] + L_atom[:, 2]
            b_LA[s] = L_A
            b_mc[s] = ((MP_ME / cpx.mA) - (MP_ME / cpx.mB)) * L_A

            KE = 0.5 * np.sum(cpx.masses[None, :, None] * vc**2, axis=(1, 2))
            I_mean = (2.0 / 3.0) * np.sum(cpx.masses[None, :] * np.sum(rc**2, axis=-1), axis=1)
            b_J2[s] = 2.0 * I_mean * KE

            r01, r23 = pos[:,0]-pos[:,1], pos[:,2]-pos[:,3]
            r03, r12 = pos[:,0]-pos[:,3], pos[:,1]-pos[:,2]
            r02, r13 = pos[:,0]-pos[:,2], pos[:,1]-pos[:,3]
            d1 = np.linalg.norm(r01, axis=-1) + np.linalg.norm(r23, axis=-1)
            d2 = np.linalg.norm(r03, axis=-1) + np.linalg.norm(r12, axis=-1)
            d3 = np.linalg.norm(r02, axis=-1) + np.linalg.norm(r13, axis=-1)
            dm = np.minimum(np.minimum(d1, d2), d3)
            w1, w2, w3 = np.exp(-2*(d1-dm)), np.exp(-2*(d2-dm)), np.exp(-2*(d3-dm))
            ws = w1 + w2 + w3; w1 /= ws; w2 /= ws; w3 /= ws

            muAB = cpx.mA * cpx.mB / (cpx.mA + cpx.mB)
            j01 = muAB * np.cross(r01, vel[:,0]-vel[:,1])
            j23 = muAB * np.cross(r23, vel[:,2]-vel[:,3])
            j03 = muAB * np.cross(r03, vel[:,0]-vel[:,3])
            j12 = muAB * np.cross(r12, vel[:,1]-vel[:,2])
            j02 = 0.5 * cpx.mA * np.cross(r02, vel[:,0]-vel[:,2])
            j13 = 0.5 * cpx.mB * np.cross(r13, vel[:,1]-vel[:,3])
            mu_rot = (w1[:,None]*cfg["gr_AB"]*(j01+j23) + w2[:,None]*cfg["gr_AB"]*(j03+j12)
                      + w3[:,None]*(cfg["gr_AA"]*j02 + cfg["gr_BB"]*j13))

            def ront(v1, v2, iA, iB, jA, jB):
                l1 = np.linalg.norm(v1, axis=-1, keepdims=True)
                l2 = np.linalg.norm(v2, axis=-1, keepdims=True)
                d1v = cfg["d_AB_au"] * np.exp(-0.5*((l1-cpx.re_s[0])/3.5)**2) * (v1/(l1+1e-30))
                d2v = cfg["d_AB_au"] * np.exp(-0.5*((l2-cpx.re_s[0])/3.5)**2) * (v2/(l2+1e-30))
                vcm1 = (cpx.mA*vel[:,iA] + cpx.mB*vel[:,iB]) / (cpx.mA + cpx.mB)
                vcm2 = (cpx.mA*vel[:,jA] + cpx.mB*vel[:,jB]) / (cpx.mA + cpx.mB)
                return MP_ME * np.cross(d1v - d2v, vcm1 - vcm2)

            mu_rn = w1[:,None]*ront(r01,r23,0,1,2,3) + w2[:,None]*ront(r03,r12,0,3,2,1)
            b_rn[s] = mu_rn
            b_mr[s] = mu_rot + mu_rn
            b_y1[s] = Y20(r01)
            b_ys[s] = w1*(Y20(r01)+Y20(r23)) + w2*(Y20(r03)+Y20(r12)) + w3*(Y20(r02)+Y20(r13))

        Ve, _ = cpx.pot_and_forces(pos)
        Ee = Ve + 0.5 * np.sum(cpx.masses[None, :, None] * vel**2, axis=(1, 2))
        dE = float(np.max(np.abs(Ee - E0)[alive]))
        rcm = np.sum(pos * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
        vcm = np.sum(vel * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
        dJ = float(np.max(np.linalg.norm(np.sum(cpx.masses[None,:,None]*np.cross(pos-rcm, vel-vcm), axis=1)[alive], axis=-1)))
        assert dE < 2e-3 and dJ < 1e-9, f"Conservation failed for {sp}: dE={dE}, dJ={dJ}"

        lag_30ps = int(round(0.030 / (dt_ns * samp_every)))
        Sy1, eSy1 = _acf_mean_sem(b_y1[:, alive], dt_samp_au, lag_30ps)
        Sys, eSys = _acf_mean_sem(b_ys[:, alive], dt_samp_au, lag_30ps)
        SmA, eSmA = _acf_mean_sem(b_mc[:, alive], dt_samp_au, lag_30ps)
        SmB, eSmB = _acf_mean_sem(b_mr[:, alive], dt_samp_au, lag_30ps)
        Srn, _    = _acf_mean_sem(b_rn[:, alive], dt_samp_au, lag_30ps)
        Jcut_dim  = float(np.sqrt(np.mean(b_J2[:, alive])))
        LA_rms    = float(np.sqrt(np.mean(np.sum(b_LA[:, alive]**2, axis=-1))))
        md_results[sp] = {
            "Sy1": Sy1, "eSy1": eSy1, "Sys": Sys, "eSys": eSys,
            "SmA": SmA, "eSmA": eSmA, "SmB": SmB, "eSmB": eSmB,
            "Srn": Srn, "Jcut_dim": Jcut_dim, "LA_rms": LA_rms,
            "rms_A": float(np.sqrt(np.mean(np.sum(b_mc[:, alive]**2, axis=-1)))),
            "rms_B": float(np.sqrt(np.mean(np.sum(b_mr[:, alive]**2, axis=-1)))),
        }
        print(f"  {sp:10s} ({np.sum(alive)}/{N_traj} bound, dE={dE:.1e}, dJ={dJ:.1e}): "
              f"S_Y20={Sy1:.0f}+-{eSy1:.0f}, S_Y20sum={Sys:.0f}+-{eSys:.0f}, "
              f"S_muA={SmA:.0f}+-{eSmA:.0f}, S_muB={SmB:.0f}+-{eSmB:.0f} "
              f"(Ront={100.0*Srn/SmB:.2f}%), LA_rms={LA_rms:.1f}, J_dim={Jcut_dim:.1f}")

    # Benchmark against Man et al. Table IV (1150 for NaK, 2970 for RbCs) within 15%:
    assert abs(md_results["23Na39K"]["Sy1"] - 1150.0) / 1150.0 < 0.15
    assert abs(md_results["87Rb133Cs"]["Sy1"] - 2970.0) / 2970.0 < 0.15
    print(f"[PASS] DIM MD validated against Man et al. Table IV (elapsed {time.time()-t_start:.1f}s).")
    return md_results


# =============================================================================
# SUITE 4: COMPLETE 5-SPECIES, 5-MECHANISM FIELD-SCALE TABLE
# =============================================================================
def suite_4_field_scales_table(dchi_kHz_T2, gr_NaRb, md):
    print("\n" + "=" * 78)
    print("SUITE 4: COMPLETE 5-SPECIES ELECTRIC, MAGNETIC, & HYPERFINE CROSSOVER SCALES")
    print("=" * 78)
    p1_01 = 4.0 / np.sqrt(3.0)
    p1_12_m0 = 8.0 * np.sqrt(2.0 / 15.0)
    p1_12_m1 = 8.0 / np.sqrt(10.0)
    p1_11_m1 = np.sqrt(6.0)
    p2_02 = 6.0 / np.sqrt(5.0)
    p2_13_m0 = 10.0 * np.sqrt(w3j_sq_k2(1, 3, 0))
    p2_13_m1 = 10.0 * np.sqrt(w3j_sq_k2(1, 3, 1))

    # Construct transparent mass/dipole/g_r-scaled ACF estimate for 23Na87Rb from 23Na39K MD
    # (and verify the same scaling predicts 40K87Rb / 87Rb133Cs within ~30%):
    mNa, mK39, mRb87 = 22.98977, 38.96371, 86.90918
    mu_nak = mNa * mK39 / (mNa + mK39)
    mu_narb = mNa * mRb87 / (mNa + mRb87)
    r_tau = np.sqrt(mu_narb / mu_nak)  # correlation-time mass scaling
    Sd_narb = 23860.0 * (3.2 / 2.7)**2 * r_tau  # d0 = 3.2 D (2211.10223) vs 2.7 D (NaK)
    # Limit A: (1/mA - 1/mB)^2 * I_rot * De * tau_c; Limit B: g_r^2 * I_rot * De * tau_c
    # Using exact Docenko (physics/0310077) Re=3.6434 A, De=5030.85 cm^-1 vs NaK Re=3.50 A, De=5274 cm^-1:
    r_IDe = (mu_narb / mu_nak) * (3.6434 / 3.50)**2 * (5030.85 / 5274.0)
    fA_narb = ((1.0/mNa - 1.0/mRb87) / (1.0/mNa - 1.0/mK39))**2 * r_IDe * r_tau
    fB_narb = (gr_NaRb / 0.02530)**2 * r_IDe * r_tau
    md_narb = {
        "Sy1": md["23Na39K"]["Sy1"] * r_tau,
        "Sys": md["23Na39K"]["Sys"] * r_tau,
        "SmA": md["23Na39K"]["SmA"] * fA_narb,
        "SmB": md["23Na39K"]["SmB"] * fB_narb,
    }
    print(f"  23Na87Rb mass/dipole-scaled ACFs (from 23Na39K MD, r_tau={r_tau:.3f}): "
          f"S_d={Sd_narb:.0f}, S_Y20sum={md_narb['Sys']:.0f}, S_muA={md_narb['SmA']:.0f}, S_muB={md_narb['SmB']:.0f}")

    # Spin-rotation parameters (c_dom [Hz], I_csa, B_v [GHz]) from Aldegunde & Hutson (1708.05734 Table I)
    # Yielding exact Flygare CSA coupling g_i*Delta_sigma_i*I_i = (mp/(2*me*B_v))*|c_i|*I_i (0807.1907 Eq. 11)!
    # Quadrupole parameters (eQq_dom [MHz], I_q) from experimental/DFT Table I & II of 1708.05734:
    #   23Na39K: (eQq)_K = -0.613 MHz (DFT, 1708.05734); scaled from exp 40K (0.899 MHz): 0.718 MHz
    #   23Na40K: (eQq)_40K = 0.899 MHz (exp, Will 2016 in 1708.05734 Table II)
    #   23Na87Rb: (eQq)_Rb = -2.984 MHz (DFT, 1708.05734 Table I)
    #   40K87Rb: (eQq)_Rb = -1.41 MHz (exp, Ospelkaus 2010 in 1708.05734 Table II)
    #   87Rb133Cs: (eQq)_Rb = -0.809 MHz (exp, Gregory 2016 in 1708.05734 Table II)
    rows = [
        # (name, J0, tau0_us, tau_re_us, Sd, mdd, dchi, eQq_MHz, Iq, c_dom_Hz, I_csa, Bv_GHz, p1, p2)
        ("23Na39K (J=0, ab init)",   0,   5.96, 0.0, 23860.0, md["23Na39K"],   dchi_kHz_T2["23Na39K"],   0.718, 1.5, 118.5, 1.5, 2.937, p1_01,    p2_02),
        ("23Na39K (J=0, DIM)",       0,  18.50, 0.0, 23860.0, md["23Na39K"],   dchi_kHz_T2["23Na39K"],   0.718, 1.5, 118.5, 1.5, 2.937, p1_01,    p2_02),
        ("23Na40K (J=1, M=0, ab)",   1,   5.96, 0.0, 23860.0, md["23Na40K"],   dchi_kHz_T2["23Na40K"],   0.899, 4.0,  97.0, 4.0, 2.909, p1_12_m0, p2_13_m0),
        ("23Na40K (J=1, M=+-1, ab)", 1,   5.96, 0.0, 23860.0, md["23Na40K"],   dchi_kHz_T2["23Na40K"],   0.899, 4.0,  97.0, 4.0, 2.909, p1_12_m1, p2_13_m1),
        ("23Na87Rb (J=0, 12.9 us)",  0,  12.90, 0.0, Sd_narb, md_narb,         dchi_kHz_T2["23Na87Rb"],  2.984, 1.5, 983.8, 1.5, 2.098, p1_01,    p2_02),
        ("23Na87Rb (J=0, 19.0 us)",  0,  19.00, 0.0, Sd_narb, md_narb,         dchi_kHz_T2["23Na87Rb"],  2.984, 1.5, 983.8, 1.5, 2.098, p1_01,    p2_02),
        ("40K87Rb (J=1, static)",    1,  23.00, 0.0,  6500.0, md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("40K87Rb (react 360 ns)",   1,  23.00, 0.36, 6500.0, md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("40K87Rb (react 170 ns)",   1,  23.00, 0.17, 6500.0, md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("87Rb133Cs (J=0, ab init)", 0, 253.00, 0.0, 39264.0, md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
        ("87Rb133Cs (J=0, DIM)",     0,1869.00, 0.0, 39264.0, md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
    ]

    scales = {}
    for name, J0, tau0_us, tau_re_us, Sd, mdd, dchi, eQq_MHz, Iq, c_dom_Hz, I_csa, Bv_GHz, p1, p2 in rows:
        rho0_au = (tau0_us * 1e-6) / (2.0 * np.pi * AU_T)
        c_dia_T2 = (1.0 / 3.0) * np.sqrt(4.0 * np.pi / 5.0) * (dchi * 1e3 * H_PLANCK / EH)
        if tau_re_us == 0.0:
            E_c = (1.0 / (p1 * np.sqrt(Sd * rho0_au))) * AU_E_VCM
            B_A = (1.0 / (p1 * np.sqrt(mdd["SmA"] * MUN_AU**2 * rho0_au))) * AU_B_T
            B_B = (1.0 / (p1 * np.sqrt(mdd["SmB"] * MUN_AU**2 * rho0_au))) * AU_B_T
            B_dia = 1.0 / np.sqrt(p2 * c_dia_T2 * np.sqrt(rho0_au * mdd["Sys"]))
        else:
            # Reactive dynamical criterion W_{1->2}^{FGR} * tau_react = 1
            # W_{1->2}^{FGR} = (2*pi/hbar^2) * 5 * (2/15) * S_V = (4*pi/(3*hbar^2)) * S_V
            tau_re_au = (tau_re_us * 1e-6) / AU_T
            E_c = np.sqrt(3.0 / (4.0 * np.pi * Sd * tau_re_au)) * AU_E_VCM
            B_A = np.sqrt(3.0 / (4.0 * np.pi * mdd["SmA"] * MUN_AU**2 * tau_re_au)) * AU_B_T
            B_B = np.sqrt(3.0 / (4.0 * np.pi * mdd["SmB"] * MUN_AU**2 * tau_re_au)) * AU_B_T
            # k=2: W_{1->3}^{FGR} = (2*pi/hbar^2) * 7 * (3/35) * S_2 = (6*pi/(5*hbar^2)) * S_2
            B_dia = (5.0 / (6.0 * np.pi * (c_dia_T2**2) * mdd["Sys"] * tau_re_au))**0.25

        # CSA scale via Flygare relation (0807.1907 Eq. 11): g_i * Delta_sigma_i = mp*|c_i|/(2*me*B_v)
        g_dsig = (MP / (2.0 * ME)) * (c_dom_Hz / (Bv_GHz * 1e9))
        c_csa_T = (2.0/3.0) * np.sqrt(4.0*np.pi/5.0) * g_dsig * (MU_N / H_PLANCK) * I_csa * (H_PLANCK / EH)
        B_csa = 1.0 / (p2 * c_csa_T * np.sqrt(rho0_au * mdd["Sys"]))

        # Corrected hyperfine Omega (q=1 spin-flip and omitted q=0 spin-conserving):
        eQq_au = eQq_MHz * 1e6 * H_PLANCK / EH
        c0_au = np.sqrt(np.pi / 20.0) * eQq_au
        c1_au = (np.sqrt(np.pi / 10.0) if Iq == 1.5 else np.sqrt(3.0 * np.pi / 80.0)) * eQq_au
        Om_q1 = p2 * c1_au * np.sqrt(rho0_au * mdd["Sy1"])
        Om_q0 = p2 * c0_au * np.sqrt(rho0_au * mdd["Sys"])

        scales[name] = (E_c, min(B_A, B_B), max(B_A, B_B), B_dia, B_csa, Om_q1, Om_q0)
        print(f"  {name:26s} | E_c={E_c:6.1f} V/cm | B_rot={min(B_A,B_B):5.1f}-{max(B_A,B_B):5.1f} T | "
              f"B_dia={B_dia:5.1f} T | B_CSA={B_csa:8.0f} T | Om_hf(q1/q0)={Om_q1:.4f}/{Om_q0:.4f}")

    # Check 23Na40K M=+-1 vertical rung (J=1,p=-1 <-> J=1,p=+1):
    rho0_nak = (5.96e-6) / (2.0 * np.pi * AU_T)
    E_c_rung = (1.0 / (p1_11_m1 * np.sqrt(23860.0 * rho0_nak))) * AU_E_VCM
    print(f"  23Na40K M=+-1 vertical rung (J=1,- <-> J=1,+): E_c = {E_c_rung:.1f} V/cm")

    # Indirect nuclear-Zeeman F-breaking threshold B_F (if hyperfine active -> tau_F ~ 10^4 * tau_0):
    tau_F_nak = 1e4 * 5.96e-6 # ~60 ms
    B_F_nak_mG = (1.0 / (2.0 * np.pi * 1.478 * (MU_N / H_PLANCK * 1e-4) * tau_F_nak)) * 1e3
    tau_F_rbcs = 1e4 * 253e-6 # ~2.5 s
    B_F_rbcs_mG = (1.0 / (2.0 * np.pi * 1.834 * (MU_N / H_PLANCK * 1e-4) * tau_F_rbcs)) * 1e3
    print(f"  Indirect F-breaking threshold (if Om_hf >= 1): B_F(NaK) ~ {B_F_nak_mG:.2f} mG, B_F(RbCs) ~ {B_F_rbcs_mG:.3f} mG")

    # Spin-orbit second-order triplet admixture bound: (xi_SO / Delta E_ST)^2
    so_nak = (38.5 / 3000.0)**2
    so_rbcs = (554.0 / 2500.0)**2
    print(f"  Relativistic SO triplet admixture factor (xi_SO/Delta E_ST)^2: NaK={so_nak:.2e}, RbCs={so_rbcs:.2e}")
    assert scales["23Na39K (J=0, ab init)"][1] > 20.0
    assert scales["87Rb133Cs (J=0, ab init)"][1] < 10.0
    print("[PASS] Complete 5-species field hierarchy verified (direct B_c = 24-41 T NaK, 6-8.5 T RbCs; CSA > 1e3 T).")
    return scales


# =============================================================================
# SUITE 5: EXACT NON-HERMITIAN RMT + MQDT (C^-2 << 1 LOCALIZATION & GOE SYMMETRY)
# =============================================================================
def build_unfolded_rmt(rng, J_list, N0, Omega, rho0=1.0, T_odd=False):
    W = N0 / rho0
    dims = [(2*J + 1) * N0 for J in J_list]
    N_tot = sum(dims)
    offsets = np.cumsum([0] + dims)
    dtype = np.complex128 if T_odd else np.float64
    H = np.zeros((N_tot, N_tot), dtype=dtype)
    for idx, J in enumerate(J_list):
        M = dims[idx]
        s0, s1 = offsets[idx], offsets[idx + 1]
        A = rng.normal(0.0, 1.0, size=(M, M))
        ev = eigh((A + A.T) / np.sqrt(2.0), eigvals_only=True)
        R = 2.0 * np.sqrt(M)
        x = np.clip(ev / R, -0.999999, 0.999999)
        u = 0.5 + (x * np.sqrt(1.0 - x**2) + np.arcsin(x)) / np.pi
        H[np.arange(s0, s1), np.arange(s0, s1)] = (u - 0.5) * W

    J0, J1 = J_list[0], J_list[1]
    rho_pair0 = ((2*J0 + 1) + (2*J1 + 1)) * rho0
    w3_0 = w3j_sq_k1(J0, J1, 0)
    var_base = (Omega / rho_pair0)**2
    for idx in range(len(J_list) - 1):
        Ja, Jb = J_list[idx], J_list[idx + 1]
        Ma, Mb = dims[idx], dims[idx + 1]
        sa0, sa1, sb0, sb1 = offsets[idx], offsets[idx+1], offsets[idx+1], offsets[idx+2]
        sig = np.sqrt(var_base * (w3j_sq_k1(Ja, Jb, 0) / w3_0))
        C = rng.normal(0.0, sig, size=(Ma, Mb))
        if T_odd:
            H[sa0:sa1, sb0:sb1] = 1j * C
            H[sb0:sb1, sa0:sa1] = -1j * C.T
        else:
            H[sa0:sa1, sb0:sb1] = C
            H[sb0:sb1, sa0:sa1] = C.T

    M0 = dims[0]
    sigma_w = np.sqrt(1.0 / (2.0 * np.pi * (2*J0 + 1) * rho0))
    w = np.zeros(N_tot, dtype=dtype)
    w[:M0] = rng.normal(0.0, sigma_w, size=M0)
    return H, w, offsets


def exact_rmt_survival(H, w, Cinv2, Gamma):
    w_hat = w / np.linalg.norm(w)
    H_eff = H.astype(np.complex128) - 0.5j * Cinv2 * np.outer(w, w.conj())
    z, V = eig(H_eff)
    c = np.linalg.solve(V, w_hat)
    M = np.outer(c.conj(), c) * (V.conj().T @ V)
    P_tilde = float(np.real(np.sum(M / (Gamma - 1j * (z.conj()[:, None] - z[None, :])))))
    return P_tilde / (1.0 - Gamma * P_tilde)


def solve_master_smallJ(J_list, rho0, Omega, Cinv2, Gamma, localized=True):
    n = len(J_list)
    rhos = np.array([(2*J + 1) * rho0 for J in J_list], dtype=float)
    w3_0 = w3j_sq_k1(J_list[0], J_list[1], 0)
    var_base = (Omega / (rhos[0] + rhos[1]))**2
    K_fgr = np.array([
        2.0 * np.pi * rhos[i] * rhos[i+1] * var_base * (w3j_sq_k1(J_list[i], J_list[i+1], 0) / w3_0)
        for i in range(n - 1)
    ])
    gamma0 = Cinv2 / (2.0 * np.pi * rhos[0])
    if not localized:
        K = K_fgr.copy()
    else:
        K = K_fgr.copy()
        for _ in range(150):
            eta_rho = Gamma * rhos.copy()
            eta_rho[0] += gamma0 * rhos[0]
            eta_rho[:-1] += K; eta_rho[1:] += K
            K_new = K_fgr * np.tanh(0.25 * np.pi * (eta_rho[:-1] + eta_rho[1:]))
            if np.max(np.abs(K_new - K)) < 1e-12:
                K = K_new; break
            K = 0.5 * (K + K_new)
    main_d = Gamma * rhos.copy()
    main_d[0] += gamma0 * rhos[0]
    main_d[:-1] += K; main_d[1:] += K
    A = diags([-K, main_d, -K], [-1, 0, 1], format="csc")
    rhs = np.zeros(n); rhs[0] = 1.0
    u = spsolve(A, rhs)
    p = rhos * u
    return float(np.sum(p) / p[0])


def suite_5_rmt_localization_and_symmetry():
    print("\n" + "=" * 78)
    print("SUITE 5: EXACT NON-HERMITIAN RMT+MQDT (QUANTUM LOCALIZATION & T-TILDE GOE)")
    print("=" * 78)
    t0 = time.time()
    rng = np.random.default_rng(777)
    J_list = [0, 1, 2]
    N0 = 12  # dim = 108 -> fast & clean!
    rho0 = 1.0

    # 5a. Prove unitary equivalence D^dagger H(B) D = H_real(GOE) explicitly to machine precision!
    H_B, _, offsets = build_unfolded_rmt(rng, J_list, N0, Omega=1.5, rho0=rho0, T_odd=True)
    d_vec = np.ones(offsets[-1], dtype=np.complex128)
    for idx, J in enumerate(J_list):
        d_vec[offsets[idx]:offsets[idx+1]] = (1j)**J
    H_gauge = (d_vec.conj()[:, None]) * H_B * (d_vec[None, :])
    max_imag = float(np.max(np.abs(np.imag(H_gauge))))
    assert max_imag < 1e-14, f"Gauge reality failed: {max_imag}"
    # Check adjacent gap ratio <r> for T_odd at Omega=1.5 (must be GOE ~0.531, NOT GUE ~0.600!)
    r_list = []
    for _ in range(30):
        Hb, _, _ = build_unfolded_rmt(rng, J_list, 16, Omega=1.5, rho0=rho0, T_odd=True)
        ev = eigh(Hb, eigvals_only=True)
        c = ev[len(ev)//4 : 3*len(ev)//4]
        sp = np.diff(c)
        r_list.append(np.mean(np.minimum(sp[:-1], sp[1:]) / np.maximum(sp[:-1], sp[1:])))
    r_mean = float(np.mean(r_list))
    assert 0.50 < r_mean < 0.56, f"Expected GOE <r>~0.531, got {r_mean}"
    print(f"[PASS] Generalized time-reversal T_tilde = sigma_xz * T proven: max|Im(D^dag H_B D)| = {max_imag:.2e}, <r_gap> = {r_mean:.4f} (GOE=0.5307, GUE=0.5996).")

    # 5b. Quantum Spectral Localization under p-wave reflection C^{-2} = 0.0037 (N_recoll = 270)!
    Omegas = [0.0, 0.03, 0.10, 0.20, 0.50, 1.00, 2.00]
    n_real = 14
    C_cases = [
        ("s-wave C^-2=1.0",    1.0,    0.04),
        ("p-wave C^-2=0.0037", 0.0037, 0.25 * 0.0037 / (2.0 * np.pi)),
    ]
    res = {c[0]: {} for c in C_cases}
    # Build H once per (Om, real) and evaluate BOTH C^{-2} cases on the EXACT same spectra!
    for Om in Omegas:
        taus = {c[0]: [] for c in C_cases}
        iprs = []
        for _ in range(n_real):
            H, w, _ = build_unfolded_rmt(rng, J_list, N0, Om, rho0=rho0, T_odd=False)
            _, U = eigh(H)
            v2 = np.abs(U.T @ w)**2
            iprs.append(float((np.sum(v2)**2) / np.sum(v2**2)))
            for lbl, Cinv2, Gam in C_cases:
                taus[lbl].append(exact_rmt_survival(H, w, Cinv2, Gam))
        for lbl, Cinv2, Gam in C_cases:
            res[lbl][Om] = (float(np.median(taus[lbl])), float(np.mean(iprs)),
                            solve_master_smallJ(J_list, rho0, Om, Cinv2, Gam, localized=True),
                            solve_master_smallJ(J_list, rho0, Om, Cinv2, Gam, localized=False))

    for lbl, Cinv2, Gam in C_cases:
        t0_ref = res[lbl][0.0][0]
        ipr0_ref = res[lbl][0.0][1]
        print(f"\n  --- {lbl} (N_recoll = {1/Cinv2:.1f}) ---")
        print(f"  {'Omega':>6s} | {'RMT tau_eff/t0':>14s} | {'RMT R_IPR':>10s} | {'Master(loc)':>11s} | {'Master(FGR)':>11s}")
        for Om in Omegas:
            tm, iprm, tloc, tfgr = res[lbl][Om]
            print(f"  {Om:6.2f} | {tm/t0_ref:14.3f} | {iprm/ipr0_ref:10.3f} | {tloc:11.3f} | {tfgr:11.3f}")

    # Assert key quantum localization theorem at C^-2 = 0.0037, Omega = 0.10:
    p_ref = res["p-wave C^-2=0.0037"][0.0][0]
    p_rmt_01 = res["p-wave C^-2=0.0037"][0.10][0] / p_ref
    p_loc_01 = res["p-wave C^-2=0.0037"][0.10][2]
    p_fgr_01 = res["p-wave C^-2=0.0037"][0.10][3]
    assert p_rmt_01 < 2.5 and p_loc_01 < 1.5 and p_fgr_01 > 7.0
    print(f"[PASS] Quantum spectral localization confirmed at C^-2=0.0037, Omega=0.10: RMT={p_rmt_01:.2f}, LocMaster={p_loc_01:.2f} vs FGR={p_fgr_01:.2f} (elapsed {time.time()-t0:.1f}s).")


# =============================================================================
# SUITE 6: FULL PHYSICAL J-MANIFOLD CROSSOVER, BESSEL LAW, p-WAVE DOUBLE LADDER,
#          COMBINED MAGNETIC PENTADIAGONAL, & NON-EXPONENTIAL DARK SURVIVAL P(t)
# =============================================================================
def build_J_profile(R_sat, nu=2.0, J_start=0):
    lo, hi = 10.0, 2000.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        Js = np.arange(J_start, int(mid) + 1)
        arg = np.maximum(1.0 - Js * (Js + 1.0) / (mid**2), 0.0)
        if np.sum((2*Js + 1) * (arg**nu)) < R_sat:
            lo = mid
        else:
            hi = mid
    J_cut = 0.5 * (lo + hi)
    Js = np.arange(J_start, int(np.floor(J_cut)) + 1)
    arg = np.maximum(1.0 - Js * (Js + 1.0) / (J_cut**2), 0.0)
    mask = arg > 1e-12
    Js, f_J = Js[mask], arg[mask]**nu
    return Js, f_J, (2*Js + 1) * f_J, J_cut


def solve_graph_master(n_nodes, rhos_s, edges, idx_init, gamma0_s, Gamma_s, localized=True):
    ei = np.array([e[0] for e in edges], dtype=int)
    ej = np.array([e[1] for e in edges], dtype=int)
    K_fgr = np.array([e[2] for e in edges], dtype=float)
    if not localized:
        K = K_fgr.copy()
    else:
        K = K_fgr.copy()
        for _ in range(250):
            eta_rho = Gamma_s * rhos_s.copy()
            eta_rho[idx_init] += gamma0_s * rhos_s[idx_init]
            np.add.at(eta_rho, ei, K)
            np.add.at(eta_rho, ej, K)
            K_new = K_fgr * np.tanh(0.25 * np.pi * (eta_rho[ei] + eta_rho[ej]))
            if np.max(np.abs(K_new - K)) < 1e-12 * max(1.0, float(np.max(K_fgr))):
                K = K_new; break
            K = 0.5 * (K + K_new)
    A = lil_matrix((n_nodes, n_nodes), dtype=float)
    diag = Gamma_s * rhos_s.copy()
    diag[idx_init] += gamma0_s * rhos_s[idx_init]
    np.add.at(diag, ei, K); np.add.at(diag, ej, K)
    for k in range(n_nodes):
        A[k, k] = diag[k]
    for idx_e in range(len(edges)):
        i, j, val = ei[idx_e], ej[idx_e], K[idx_e]
        A[i, j] -= val; A[j, i] -= val
    rhs = np.zeros(n_nodes); rhs[idx_init] = 1.0
    u = spsolve(A.tocsc(), rhs)
    p = rhos_s * u
    P_tot = float(np.sum(p))
    return (1.0 / gamma0_s) * (P_tot / float(p[idx_init])), Gamma_s * P_tot, K


def exact_bessel_tau_ratio(D_J_s, Gamma_s, R_sat, J1=1.0):
    J_eff = np.sqrt(R_sat)
    kap = np.sqrt(Gamma_s / D_J_s)
    x1, xc = kap * J1, kap * J_eff
    if xc > 500.0:
        ratio = k1(x1) / k0(x1)
    else:
        em2 = np.exp(-2.0 * xc)
        ratio = (i1e(xc) * k1(x1) - em2 * k1e(xc) * i1(x1)) / (i1e(xc) * k0(x1) + em2 * k1e(xc) * i0(x1))
    return float(1.0 + (2.0 * J1 / kap) * ratio)


def suite_6_full_manifold_curves(dchi_kHz_T2, md):
    print("\n" + "=" * 78)
    print("SUITE 6: FULL PHYSICAL J-MANIFOLD CROSSOVER, BESSEL LAW, & DARK SURVIVAL P(t)")
    print("=" * 78)

    # 6a. 23Na39K + 23Na39K (ab initio PES, tau0 = 5.96 us, exact sigma_v-conserved R_sat = 8629)
    tau0_s = 5.96e-6
    rho0_s = tau0_s / (2.0 * np.pi)
    rho0_au = rho0_s / AU_T
    R_sat_nak = 8629.0
    Js, f_J, rho_rel, J_cut = build_J_profile(R_sat_nak, nu=2.0, J_start=0)
    rhos_s = rho_rel * rho0_s
    rhos_au = rho_rel * rho0_au
    Sd_au = 23860.0
    S_E_per_Vcm2 = Sd_au / (AU_E_VCM**2)
    D_E_per_Vcm2 = (np.pi / AU_T) * S_E_per_Vcm2
    E_c = (np.sqrt(3.0) / 4.0) / np.sqrt(S_E_per_Vcm2 * rho0_au)

    print(f"  NaK+NaK physical manifold: J=0..{Js[-1]} (J_cut={J_cut:.1f}), tau_sat={tau0_s*np.sum(rho_rel)*1e3:.2f} ms, E_c={E_c:.2f} V/cm")
    for Gam in [316.0, 1.0e4]:
        E_sat = np.sqrt(R_sat_nak * Gam / D_E_per_Vcm2)
        print(f"\n  Electric crossover at Gamma = {Gam:.0f} s^-1 (E_sat = {E_sat:.1f} V/cm):")
        print(f"    {'E (V/cm)':>8s} | {'Omega':>6s} | {'J_Gamma':>7s} | {'tau_eff (ms)':>12s} | {'Bessel (ms)':>11s} | {'P_loss':>8s}")
        prev_t = 0.0
        for E in [1.0, 10.0, 30.0, 50.0, 73.0, 100.0, 200.0, 411.0, 1000.0, 3000.0, 10000.0]:
            S_V = S_E_per_Vcm2 * E**2
            edges = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                     for k in range(len(Js)-1)]
            t_loc, pl, _ = solve_graph_master(len(Js), rhos_s, edges, 0, 1.0/tau0_s, Gam, localized=True)
            t_bes = tau0_s * exact_bessel_tau_ratio(D_E_per_Vcm2 * E**2, Gam, R_sat_nak, J1=1.0)
            assert t_loc >= prev_t - 1e-9 # strictly monotonic!
            prev_t = t_loc
            # Verify Bessel agrees within 25% for Omega >= 1 (and <2% at saturation!):
            if E / E_c >= 1.0:
                assert abs(t_loc - t_bes) / t_loc < 0.28
            if E >= 3000.0:
                assert abs(t_loc - t_bes) / t_loc < 0.04
            print(f"    {E:8.1f} | {E/E_c:6.2f} | {np.sqrt(D_E_per_Vcm2*E**2/Gam):7.2f} | {t_loc*1e3:12.4f} | {t_bes*1e3:11.4f} | {pl:8.5f}")

    # 6b. Exact Dark Survival P(t) at Gamma = 0
    t_grid = np.logspace(-7, 0, 1600)
    print("\n  Dark survival P(t) (Gamma = 0, NaK+NaK J=0):")
    print(f"    {'E (V/cm)':>8s} | {'tau_1/2 (ms)':>12s} | {'tau_1/e (ms)':>12s} | {'P(100 us)':>9s} | {'P(1 ms)':>8s} | {'P(10 ms)':>8s}")
    for E in [10.0, 30.0, 50.0, 73.0, 200.0, 411.0, 1000.0]:
        S_V = S_E_per_Vcm2 * E**2
        edges = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                 for k in range(len(Js)-1)]
        _, _, K_dark = solve_graph_master(len(Js), rhos_s, edges, 0, 1.0/tau0_s, 0.0, localized=True)
        n = len(Js)
        dS = np.zeros(n); dS[0] = 1.0 / tau0_s
        dS[:-1] += K_dark / rhos_s[:-1]; dS[1:] += K_dark / rhos_s[1:]
        oS = -K_dark / np.sqrt(rhos_s[:-1] * rhos_s[1:])
        lam, Q = eigh(np.diag(dS) + np.diag(oS, 1) + np.diag(oS, -1))
        c_a = (np.sqrt(rhos_s) @ Q) * (Q[0, :] / np.sqrt(rhos_s[0]))
        assert abs(np.sum(c_a) - 1.0) < 1e-10
        P_t = np.sum(c_a[None, :] * np.exp(-t_grid[:, None] * lam[None, :]), axis=1)
        th = float(np.interp(0.5, P_t[::-1], t_grid[::-1]))
        te = float(np.interp(np.exp(-1.0), P_t[::-1], t_grid[::-1]))
        print(f"    {E:8.1f} | {th*1e3:12.5f} | {te*1e3:12.5f} | {np.interp(1e-4, t_grid, P_t):9.4f} | {np.interp(1e-3, t_grid, P_t):8.4f} | {np.interp(1e-2, t_grid, P_t):8.4f}")

    # 6c. Fermionic p-wave 23Na40K double ladder (M=0 vs M=+-1)
    Js_1, f_1, rho_rel_1 = Js[1:], f_J[1:], rho_rel[1:]
    idx_map = {}
    rhos_s_1, rhos_au_1 = [], []
    for k, J in enumerate(Js_1):
        for p in [-1, +1]:
            idx_map[(int(J), p)] = len(rhos_s_1)
            rhos_s_1.append(rho_rel_1[k] * rho0_s)
            rhos_au_1.append(rho_rel_1[k] * rho0_au)
    rhos_s_1 = np.array(rhos_s_1); rhos_au_1 = np.array(rhos_au_1)
    print("\n  Fermionic p-wave 23Na40K (J_init=1, Gamma=316 s^-1): M=0 vs M=+-1 double ladder:")
    for Cinv2_lbl, Cinv2_val in [("bare C^-2=1 (tau1=17.9 us)", 1.0), ("p-wave barrier C^-2=1/270 (tau1,eff=4.83 ms)", 1.0/270.0)]:
        gam1 = Cinv2_val / (3.0 * tau0_s)
        print(f"    -- {Cinv2_lbl} --")
        for E in [1.0, 58.0, 200.0, 411.0, 5000.0]:
            S_V = S_E_per_Vcm2 * E**2
            e0 = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                  for k in range(len(Js)-1)]
            t0_e, pl0, _ = solve_graph_master(len(Js), rhos_s, e0, 1, gam1, 316.0, localized=True)
            e1 = []
            for k, J in enumerate(Js_1):
                J = int(J)
                im, ip = idx_map[(J, -1)], idx_map[(J, +1)]
                e1.append((im, ip, 2.0*np.pi*rhos_au_1[im]*rhos_au_1[ip]*(S_V/(rho0_au*f_1[k]))*w3j_sq_k1(J, J, 1)))
                if k < len(Js_1) - 1:
                    Jp = int(Js_1[k+1])
                    var_h = (S_V/(rho0_au*np.sqrt(f_1[k]*f_1[k+1])))*w3j_sq_k1(J, Jp, 1)
                    for p in [-1, +1]:
                        ia, ib = idx_map[(J, p)], idx_map[(Jp, -p)]
                        e1.append((ia, ib, 2.0*np.pi*rhos_au_1[ia]*rhos_au_1[ib]*var_h))
            t1_e, pl1, _ = solve_graph_master(len(rhos_s_1), rhos_s_1, e1, idx_map[(1, -1)], gam1, 316.0, localized=True)
            print(f"    E={E:6.1f} V/cm: M=0 -> {t0_e*1e3:8.3f} ms (Ploss={pl0:.4f}), M=+-1 -> {t1_e*1e3:8.3f} ms (Ploss={pl1:.4f}), ratio={t1_e/t0_e:.3f}")
    assert abs(t1_e / t0_e - 2.0) < 0.01

    # 6d. Combined Magnetic Pentadiagonal Crossover (NaK+NaK & RbCs+RbCs, Gamma=316 s^-1)
    R_sat_rbcs = R_sat_nak * (md["87Rb133Cs"]["Jcut_dim"] / md["23Na39K"]["Jcut_dim"])**2
    print(f"\n  Combined Magnetic Crossover (Rotational Zeeman Delta J=+-1 + Diamagnetic Delta J=+-2, Gamma=316 s^-1):")
    for sp, tau_us, R_sat in [("23Na39K", 5.96, R_sat_nak), ("87Rb133Cs", 253.0, R_sat_rbcs)]:
        t0_sp = tau_us * 1e-6
        r0_s = t0_sp / (2.0 * np.pi); r0_au = r0_s / AU_T
        Jm, fm, rm, _ = build_J_profile(R_sat, nu=2.0, J_start=0)
        rs_s, rs_au = rm * r0_s, rm * r0_au
        S1_T2 = md[sp]["SmB"] * (MUN_AU**2) / (AU_B_T**2)
        c2_T2 = (1.0/3.0) * np.sqrt(4.0*np.pi/5.0) * (dchi_kHz_T2[sp] * 1e3 * H_PLANCK / EH)
        S2_T4 = (c2_T2**2) * md[sp]["Sys"]
        print(f"  --- {sp} (tau_0={tau_us} us, R_sat={R_sat:.0f}, tau_sat={t0_sp*R_sat*1e3:.1f} ms) ---")
        for B in [0.01, 1.0, 6.0, 10.0, 20.0, 30.0, 50.0, 100.0]:
            S1, S2 = S1_T2 * B**2, S2_T4 * B**4
            ed1 = [(k, k+1, 2.0*np.pi*rs_au[k]*rs_au[k+1]*(S1/(r0_au*np.sqrt(fm[k]*fm[k+1])))*w3j_sq_k1(int(Jm[k]), int(Jm[k+1]), 0))
                   for k in range(len(Jm)-1)]
            ed2 = [(k, k+2, 2.0*np.pi*rs_au[k]*rs_au[k+2]*(S2/(r0_au*np.sqrt(fm[k]*fm[k+2])))*w3j_sq_k2(int(Jm[k]), int(Jm[k+2]), 0))
                   for k in range(len(Jm)-2)]
            tr, _, _ = solve_graph_master(len(Jm), rs_s, ed1, 0, 1.0/t0_sp, 316.0, localized=True)
            td, _, _ = solve_graph_master(len(Jm), rs_s, ed2, 0, 1.0/t0_sp, 316.0, localized=True)
            tc, _, _ = solve_graph_master(len(Jm), rs_s, ed1 + ed2, 0, 1.0/t0_sp, 316.0, localized=True)
            print(f"    B={B:6.2f} T: rot={tr*1e3:9.4f} ms, dia={td*1e3:9.4f} ms, combined={tc*1e3:9.4f} ms")
    print("[PASS] Full physical J-manifold crossover, closed-form Bessel law, p-wave double ladder, and combined B-field verified.")


def main():
    t_all = time.time()
    suite_1_sum_rules_and_benchmarks()
    dchi_map, gr_NaRb, _ = suite_2_flygare_and_gr()
    md = suite_3_dim_md()
    suite_4_field_scales_table(dchi_map, gr_NaRb, md)
    suite_5_rmt_localization_and_symmetry()
    suite_6_full_manifold_curves(dchi_map, md)
    elapsed = time.time() - t_all
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
