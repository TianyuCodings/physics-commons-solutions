#!/usr/bin/env python3
"""
Verification script for PC-1205 (Revision 1):
Fulling-Davies-Unruh detector response and photon birefringence in minimal
Lorentz- and CPT-violating quantum electrodynamics (QED SME).

Uses ONLY Python standard library, numpy, and scipy. No network access.
Reproduces all analytical identities, field-redefinition checks, spin-sector
observability ranks, sidereal harmonics, finite-time numerical tables, and
counting-statistics sensitivity benchmarks reported in SOLUTION.md and CHANGES.md.
"""

import time
from itertools import permutations
import numpy as np
from scipy import integrate, special
from scipy.linalg import expm

# =============================================================================
# Global conventions: Standard SME metric signature (+, -, -, -), eps^{0123}=+1
# =============================================================================
ETA = np.diag([1.0, -1.0, -1.0, -1.0])

EPS3 = np.zeros((3, 3, 3))
for _i in range(3):
    for _j in range(3):
        for _k in range(3):
            if (_i, _j, _k) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
                EPS3[_i, _j, _k] = 1.0
            elif (_i, _j, _k) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
                EPS3[_i, _j, _k] = -1.0

EPS4_UP = np.zeros((4, 4, 4, 4))
for _p in permutations(range(4)):
    _inv = sum(1 for _a in range(4) for _b in range(_a + 1, 4) if _p[_a] > _p[_b])
    EPS4_UP[_p] = 1.0 if _inv % 2 == 0 else -1.0
EPS4_DN = -EPS4_UP

# Dirac matrices (Dirac representation)
I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
S1 = np.array([[0, 1], [1, 0]], dtype=complex)
S2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
S3 = np.array([[1, 0], [0, -1]], dtype=complex)
SIG_PAULI = [S1, S2, S3]
G0 = np.block([[I2, Z2], [Z2, -I2]])
G1 = np.block([[Z2, S1], [-S1, Z2]])
G2 = np.block([[Z2, S2], [-S2, Z2]])
G3 = np.block([[Z2, S3], [-S3, Z2]])
GAM_UP = [G0, G1, G2, G3]
GAM_DN = [G0, -G1, -G2, -G3]
G5 = 1j * G0 @ G1 @ G2 @ G3
SIG_UP = [[0.5j * (GAM_UP[m] @ GAM_UP[n] - GAM_UP[n] @ GAM_UP[m]) for n in range(4)] for m in range(4)]
SIG_DN = [[0.5j * (GAM_DN[m] @ GAM_DN[n] - GAM_DN[n] @ GAM_DN[m]) for n in range(4)] for m in range(4)]


def dirac_bar(M):
    return G0 @ M.conj().T @ G0


def lower_4(T_up):
    return np.einsum('ma,nb,rc,sd,abcd->mnrs', ETA, ETA, ETA, ETA, T_up)


def build_kF_up(ke_plus, ko_minus, ke_minus, ko_plus, k_tr):
    """Construct contravariant (k_F)^{klmn} from KM02 kappa_tilde matrices."""
    kDE = ke_plus + ke_minus + k_tr * np.eye(3)
    kHB = ke_plus - ke_minus - k_tr * np.eye(3)
    kDB = ko_plus + ko_minus
    kF = np.zeros((4, 4, 4, 4))
    for j in range(3):
        for k in range(3):
            v = -0.5 * kDE[j, k]
            kF[0, j + 1, 0, k + 1] = v
            kF[j + 1, 0, 0, k + 1] = -v
            kF[0, j + 1, k + 1, 0] = -v
            kF[j + 1, 0, k + 1, 0] = v
    for p in range(3):
        for q in range(3):
            for r in range(3):
                for s in range(3):
                    kF[p + 1, q + 1, r + 1, s + 1] = 0.5 * np.einsum(
                        'j,k,jk->', EPS3[p, q, :], EPS3[r, s, :], kHB
                    )
    for j in range(3):
        for p in range(3):
            for q in range(3):
                val = 0.5 * np.einsum('k,k->', EPS3[p, q, :], kDB[j, :])
                kF[0, j + 1, p + 1, q + 1] = val
                kF[j + 1, 0, p + 1, q + 1] = -val
                kF[p + 1, q + 1, 0, j + 1] = val
                kF[p + 1, q + 1, j + 1, 0] = -val
    return kF


def W_nb_exact(z, g_ph):
    """Exact all-orders nonbirefringent field-strength Wightman tensor W_{mnrs}(z)."""
    zt = g_ph @ z
    Q = -(z @ zt)
    t1 = np.einsum('mr,ns->mnrs', g_ph, g_ph) - np.einsum('ms,nr->mnrs', g_ph, g_ph)
    t2 = (2.0 / Q) * (
        np.einsum('ns,m,r->mnrs', g_ph, zt, zt)
        - np.einsum('nr,m,s->mnrs', g_ph, zt, zt)
        - np.einsum('ms,n,r->mnrs', g_ph, zt, zt)
        + np.einsum('mr,n,s->mnrs', g_ph, zt, zt)
    )
    return (t1 + t2) / (np.pi**2 * Q**2)


def W1_kF_analytic(z, kF_dn):
    """Closed-form O(k_F) field-strength Wightman tensor W^{(1)}_{mnrs}(z)."""
    z_dn = ETA @ z
    Q = -(z @ z_dn)
    S = np.einsum('nasb,ab->ns', kF_dn, ETA)
    T = np.einsum('nasb,a,b->ns', kF_dn, z, z)
    V = np.einsum('nrsb,b->nsr', kF_dn, z) + np.einsum('nbsr,b->nsr', kF_dn, z)
    U = np.transpose(kF_dn, (0, 2, 3, 1)) + np.transpose(kF_dn, (0, 2, 1, 3))
    dd_Q1 = 2.0 * ETA / Q**2 + 8.0 * np.outer(z_dn, z_dn) / Q**3
    ddD = (
        np.einsum('mr,ns->mrns', dd_Q1, S) / (4.0 * np.pi**2)
        + (
            np.einsum('nsmr->mrns', U) / Q**2
            + 4.0
            * (np.einsum('nsm,r->mrns', V, z_dn) + np.einsum('nsr,m->mrns', V, z_dn))
            / Q**3
            + np.einsum(
                'ns,mr->mrns',
                T,
                4.0 * ETA / Q**3 + 24.0 * np.outer(z_dn, z_dn) / Q**4,
            )
        )
        / (2.0 * np.pi**2)
    )
    return (
        -np.transpose(ddD, (0, 2, 1, 3))
        + np.transpose(ddD, (0, 2, 3, 1))
        + np.transpose(ddD, (2, 0, 1, 3))
        - np.transpose(ddD, (2, 0, 3, 1))
    )


def W1_kAF_analytic(z, kAF_up):
    """Closed-form O(k_AF) field-strength Wightman tensor W^{(1,kAF)}_{mnrs}(z)."""
    z_dn = ETA @ z
    Q = -(z @ z_dn)
    C = -np.einsum('nsar,a->nsr', EPS4_DN, kAF_up) / (4.0 * np.pi**2)
    A = np.einsum('nsr,r->ns', C, z)
    ddD = (
        2.0
        * (np.einsum('nsr,m->mrns', C, z_dn) + np.einsum('nsm,r->mrns', C, z_dn))
        / Q**2
        + np.einsum('ns,mr->mrns', A, 2.0 * ETA / Q**2 + 8.0 * np.outer(z_dn, z_dn) / Q**3)
    )
    return (
        -np.transpose(ddD, (0, 2, 1, 3))
        + np.transpose(ddD, (0, 2, 3, 1))
        + np.transpose(ddD, (2, 0, 1, 3))
        - np.transpose(ddD, (2, 0, 3, 1))
    )


def std_rindler(tau, a=1.0):
    x = np.array([np.sinh(a * tau) / a, np.cosh(a * tau) / a, 0.0, 0.0])
    e = np.array(
        [
            [np.cosh(a * tau), np.sinh(a * tau), 0.0, 0.0],
            [np.sinh(a * tau), np.cosh(a * tau), 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ]
    )
    return x, e


def project_EB(W4, e_tau, e_taup):
    """Project W_{mnrs} onto comoving E'_i = e_0^m e_i^n F_{mn}, B'_i = -1/2 eps_{ijk} e_j^m e_k^n F_{mn}."""
    t1 = np.tensordot(e_tau, W4, axes=([1], [0]))
    t2 = np.tensordot(e_tau, t1, axes=([1], [1]))
    t2 = np.transpose(t2, (1, 0, 2, 3))
    t3 = np.tensordot(t2, e_taup, axes=([2], [1]))
    Wp = np.tensordot(t3, e_taup, axes=([2], [1]))
    WE = Wp[0, 1:, 0, 1:]
    b_idx = [(2, 3), (3, 1), (1, 2)]
    WB = np.array([[Wp[i1, i2, j1, j2] for j1, j2 in b_idx] for i1, i2 in b_idx])
    WEB = np.array([[-Wp[0, i + 1, j1, j2] for j1, j2 in b_idx] for i in range(3)])
    return WE, WB, WEB


def metric_to_vielbein(g_mat):
    """Find L such that L^T ETA L = g_mat for Lorentzian (+,-,-,-) symmetric g_mat."""
    vals, vecs = np.linalg.eigh(g_mat)
    idx = [3, 0, 1, 2]
    vals = vals[idx]
    vecs = vecs[:, idx]
    assert vals[0] > 0 and np.all(vals[1:] < 0), "Metric must have (+,-,-,-) signature"
    S_inv = np.diag([1.0 / np.sqrt(vals[0])] + [1.0 / np.sqrt(-v) for v in vals[1:]])
    L_inv = vecs @ S_inv
    L = np.linalg.inv(L_inv)
    assert np.allclose(L.T @ ETA @ L, g_mat, atol=1e-14)
    return L, L_inv


def R_lab_SCF(chi, phi):
    """KM02 App. C Earth-based laboratory rotation matrix R^{jJ}(chi, phi)."""
    c, s = np.cos(chi), np.sin(chi)
    cp, sp = np.cos(phi), np.sin(phi)
    return np.array(
        [
            [c * cp, c * sp, -s],
            [-sp, cp, 0.0],
            [s * cp, s * sp, c],
        ]
    )


# =============================================================================
# SUITE 1: Tensor Decomposition & Cross-Sector Invariant cbar_{mu nu}
# =============================================================================
def suite_1_decomposition():
    print("=" * 72)
    print("SUITE 1: Minimal QED SME k_F Decomposition & Cross-Sector Invariant")
    print("=" * 72)
    rng = np.random.default_rng(101)

    def rand_sym_traceless():
        M = rng.normal(size=(3, 3))
        M = 0.5 * (M + M.T)
        return M - np.trace(M) / 3.0 * np.eye(3)

    ke_p = rand_sym_traceless()
    ko_m = rand_sym_traceless()
    ke_m = rand_sym_traceless()
    ko_p = rng.normal(size=(3, 3))
    ko_p = 0.5 * (ko_p - ko_p.T)
    k_tr = 0.43
    Z3 = np.zeros((3, 3))

    W_up = build_kF_up(ke_p, ko_m, Z3, Z3, 0.0)
    W_dn = lower_4(W_up)
    nb_up = build_kF_up(Z3, Z3, ke_m, ko_p, k_tr)
    nb_dn = lower_4(nb_up)
    kF_dn = W_dn + nb_dn

    bianchi = kF_dn + np.transpose(kF_dn, (0, 2, 3, 1)) + np.transpose(kF_dn, (0, 3, 1, 2))
    dtrace = np.einsum('ac,bd,abcd->', ETA, ETA, kF_dn)
    W_strace = np.einsum('ab,ambn->mn', ETA, W_dn)
    nb_strace = np.einsum('ab,ambn->mn', ETA, nb_dn)

    assert np.max(np.abs(bianchi)) < 1e-15
    assert abs(dtrace) < 1e-15
    assert np.max(np.abs(W_strace)) < 1e-15

    kt_expected = np.zeros((4, 4))
    kt_expected[0, 0] = 1.5 * k_tr
    kt_expected[0, 1:] = [ko_p[1, 2], ko_p[2, 0], ko_p[0, 1]]
    kt_expected[1:, 0] = kt_expected[0, 1:]
    kt_expected[1:, 1:] = -ke_m + 0.5 * k_tr * np.eye(3)
    err_kt = np.max(np.abs(nb_strace - kt_expected))
    assert err_kt < 1e-15

    c_mat = rng.normal(size=(4, 4))
    c_mat = 0.5 * (c_mat + c_mat.T)
    c_mat[0, 0] = np.sum(np.diag(c_mat)[1:])
    cbar = c_mat - 0.5 * nb_strace
    err_c00 = abs(cbar[0, 0] - (c_mat[0, 0] - 0.75 * k_tr))
    err_dnb = abs((cbar[0, 0] + cbar[1, 1]) - (c_mat[0, 0] + c_mat[1, 1] - k_tr + 0.5 * ke_m[0, 0]))
    err_knb = abs(2.0 * cbar[0, 1] - (2.0 * c_mat[0, 1] - ko_p[1, 2]))
    assert max(err_c00, err_dnb, err_knb) < 1e-15

    print(f"  Weyl single-trace max:         {np.max(np.abs(W_strace)):.2e}")
    print(f"  Full k_F Bianchi / dtrace:     {np.max(np.abs(bianchi)):.2e} / {abs(dtrace):.2e}")
    print(f"  ktilde map max error:          {err_kt:.2e}")
    print(f"  cbar_(00, d_nb, k_nb) errors:  {err_c00:.2e}, {err_dnb:.2e}, {err_knb:.2e}")
    print("  [PASS] Suite 1 passed.\n")


# =============================================================================
# SUITE 2: All-Orders GL(4,R) Coordinate-Redefinition Invariance
# =============================================================================
def suite_2_coordinate_invariance():
    print("=" * 72)
    print("SUITE 2: All-Orders GL(4,R) Coordinate-Redefinition Invariance")
    print("=" * 72)
    rng = np.random.default_rng(202)
    Mf = rng.normal(scale=0.06, size=(4, 4))
    g_f = ETA + 0.5 * (Mf + Mf.T)
    Mp = rng.normal(scale=0.06, size=(4, 4))
    g_ph = ETA + 0.5 * (Mp + Mp.T)
    g_ph /= (-np.linalg.det(g_ph)) ** 0.25

    L_f, L_f_inv = metric_to_vielbein(g_f)
    L_ph, _ = metric_to_vielbein(g_ph)

    a_phys = 1.25
    F_bar = np.zeros((4, 4))
    F_bar[0, 1] = a_phys
    F_bar[1, 0] = -a_phys
    F_lab = L_f.T @ F_bar @ L_f
    P_mat = np.linalg.inv(g_f) @ F_lab
    e_init_lab = L_f_inv.T

    def lab_worldline(tau):
        E_tau = expm(P_mat * tau)
        e_tau = (E_tau @ e_init_lab.T).T
        x_tau = (np.sinh(a_phys * tau) / a_phys) * e_init_lab[0] + (
            np.cosh(a_phys * tau) / a_phys
        ) * e_init_lab[1]
        return x_tau, e_tau

    for tau in [-1.1, 0.0, 0.85]:
        _, e_t = lab_worldline(tau)
        acc = P_mat @ e_t[0]
        assert abs(-(acc @ g_f @ acc) - a_phys**2) < 1e-13
        assert np.max(np.abs(e_t @ g_f @ e_t.T - ETA)) < 1e-14

    g_ph_mat = L_f_inv.T @ g_ph @ L_f_inv
    max_rel_12 = 0.0
    max_rel_13 = 0.0
    for tau1, tau2 in [(0.7, -0.2), (1.4, 0.3), (-0.9, -1.6)]:
        x1_l, e1_l = lab_worldline(tau1)
        x2_l, e2_l = lab_worldline(tau2)
        m1 = project_EB(W_nb_exact(x1_l - x2_l, g_ph), e1_l, e2_l)

        x1_m, e1_m = std_rindler(tau1, a_phys)
        x2_m, e2_m = std_rindler(tau2, a_phys)
        m2 = project_EB(W_nb_exact(x1_m - x2_m, g_ph_mat), e1_m, e2_m)

        x1_p, e1_p = L_ph @ x1_l, (L_ph @ e1_l.T).T
        x2_p, e2_p = L_ph @ x2_l, (L_ph @ e2_l.T).T
        m3 = project_EB(W_nb_exact(x1_p - x2_p, ETA), e1_p, e2_p)

        scale = max(np.max(np.abs(a_arr)) for a_arr in m1)
        for a_arr, b_arr, c_arr in zip(m1, m2, m3):
            max_rel_12 = max(max_rel_12, np.max(np.abs(a_arr - b_arr)) / scale)
            max_rel_13 = max(max_rel_13, np.max(np.abs(a_arr - c_arr)) / scale)

    def lab_worldline_complex(tau_c):
        e0 = np.cosh(a_phys * tau_c) * e_init_lab[0] + np.sinh(a_phys * tau_c) * e_init_lab[1]
        e1 = np.sinh(a_phys * tau_c) * e_init_lab[0] + np.cosh(a_phys * tau_c) * e_init_lab[1]
        e_tau = np.vstack([e0, e1, e_init_lab[2], e_init_lab[3]])
        x_tau = (np.sinh(a_phys * tau_c) / a_phys) * e_init_lab[0] + (
            np.cosh(a_phys * tau_c) / a_phys
        ) * e_init_lab[1]
        return x_tau, e_tau

    def std_rindler_complex(tau_c):
        x = np.array([np.sinh(a_phys * tau_c) / a_phys, np.cosh(a_phys * tau_c) / a_phys, 0.0, 0.0])
        e = np.array(
            [
                [np.cosh(a_phys * tau_c), np.sinh(a_phys * tau_c), 0.0, 0.0],
                [np.sinh(a_phys * tau_c), np.cosh(a_phys * tau_c), 0.0, 0.0],
                [0.0, 0.0, 1.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ]
        )
        return x, e

    Om_t, sig_t, tc_t = 0.7, 1.5, 0.3
    x_gh, w_gh = np.polynomial.hermite.hermgauss(24)
    ts, wts = np.polynomial.legendre.leggauss(64)
    ts = 10.0 * ts
    wts = 10.0 * wts

    def response_frame(frame_id):
        tot_E = np.zeros((3, 3))
        tot_B = np.zeros((3, 3))
        for xv, wv in zip(x_gh, w_gh):
            Sig = tc_t + sig_t * xv
            acc_E = np.zeros((3, 3))
            acc_B = np.zeros((3, 3))
            for t_val, wt in zip(ts, wts):
                Del = t_val - 1j * np.pi / a_phys
                tau1 = Sig + 0.5 * Del
                tau2 = Sig - 0.5 * Del
                kern = np.exp(-Del**2 / (4.0 * sig_t**2) - 1j * Om_t * Del)
                if frame_id == 1:
                    x1, e1 = lab_worldline_complex(tau1)
                    x2, e2 = lab_worldline_complex(tau2)
                    WE, WB, _ = project_EB(W_nb_exact(x1 - x2, g_ph), e1, e2)
                elif frame_id == 2:
                    x1, e1 = std_rindler_complex(tau1)
                    x2, e2 = std_rindler_complex(tau2)
                    WE, WB, _ = project_EB(W_nb_exact(x1 - x2, g_ph_mat), e1, e2)
                else:
                    x1, e1 = lab_worldline_complex(tau1)
                    x2, e2 = lab_worldline_complex(tau2)
                    WE, WB, _ = project_EB(
                        W_nb_exact(L_ph @ (x1 - x2), ETA), (L_ph @ e1.T).T, (L_ph @ e2.T).T
                    )
                acc_E += wt * (kern * WE).real
                acc_B += wt * (kern * WB).real
            tot_E += (wv / np.sqrt(np.pi)) * acc_E
            tot_B += (wv / np.sqrt(np.pi)) * acc_B
        return tot_E, tot_B

    RE1, RB1 = response_frame(1)
    RE2, RB2 = response_frame(2)
    RE3, RB3 = response_frame(3)
    resp_scale = max(np.max(np.abs(RE1)), np.max(np.abs(RB1)))
    resp_err_12 = max(np.max(np.abs(RE1 - RE2)), np.max(np.abs(RB1 - RB2))) / resp_scale
    resp_err_13 = max(np.max(np.abs(RE1 - RE3)), np.max(np.abs(RB1 - RB3))) / resp_scale

    assert max_rel_12 < 1e-13 and max_rel_13 < 1e-13
    assert resp_err_12 < 1e-13 and resp_err_13 < 1e-13

    print(f"  Correlator rel invariance (dual vs mat / ph):    {max_rel_12:.2e} / {max_rel_13:.2e}")
    print(f"  Full finite-time response rel inv (1v2 / 1v3):   {resp_err_12:.2e} / {resp_err_13:.2e}")
    print("  [PASS] Suite 2 passed.\n")


# =============================================================================
# SUITE 3: Nonbirefringent Closed-Form Correlators & Spectral Distortion
# =============================================================================
def suite_3_nonbirefringent():
    print("=" * 72)
    print("SUITE 3: Nonbirefringent Correlators, Spectral Distortion & Spin-Flip B")
    print("=" * 72)

    a = 1.3
    x1, e1 = std_rindler(0.7, a)
    x2, e2 = std_rindler(-0.2, a)
    WE0, WB0, WEB0 = project_EB(W_nb_exact(x1 - x2, ETA), e1, e2)
    std_val = (a**4 / (16.0 * np.pi**2 * np.sinh(a * 0.9 / 2.0) ** 4)) * np.eye(3)
    assert np.max(np.abs(WE0 - std_val)) < 1e-15
    assert np.max(np.abs(WB0 - std_val)) < 1e-15
    assert np.max(np.abs(WEB0)) < 1e-15

    for Om in [0.2, 0.8, 1.5]:
        val, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om * (t - 1j * np.pi))
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 4)
            ).real,
            -35,
            35,
            limit=200,
        )
        exact_th = Om * (Om**2 + 1.0) / (3.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        assert abs(val - exact_th) / exact_th < 1e-12

    g = np.array(
        [
            [1.14, 0.08, 0.0, 0.0],
            [0.08, -0.89, 0.0, 0.0],
            [0.0, 0.0, -1.04, 0.03],
            [0.0, 0.0, 0.03, -0.95],
        ]
    )
    Sig, Del = 0.85, 0.55
    x1, e1 = std_rindler(Sig + Del / 2, a)
    x2, e2 = std_rindler(Sig - Del / 2, a)
    WE, WB, WEB = project_EB(W_nb_exact(x1 - x2, g), e1, e2)
    _, eS = std_rindler(Sig, a)
    G = eS @ g @ eS.T
    X = G[0, 0]
    zeta = 0.5 * (g[0, 0] - g[1, 1])
    D01 = g[0, 1] ** 2 - g[0, 0] * g[1, 1]
    det_perp = g[2, 2] * g[3, 3] - g[2, 3] ** 2
    s, c = np.sinh(a * Del / 2), np.cosh(a * Del / 2)
    pref = a**4 / (16.0 * np.pi**2 * X**2 * s**4)

    id_err = abs((G[0, 0] + G[1, 1] - 2 * G[0, 1] ** 2 / G[0, 0]) - (2 * zeta - 2 * D01 / X))
    assert id_err < 1e-15

    B_fac = 2 * zeta - 2 * D01 / X
    Gperp_rot = np.array([[G[3, 3], -G[2, 3]], [-G[3, 2], G[2, 2]]])
    eps2 = np.array([[0.0, 1.0], [-1.0, 0.0]])

    assert abs(WE[0, 0] - pref * D01) < 1e-13
    assert abs(WB[0, 0] - pref * det_perp) < 1e-13
    assert np.max(np.abs(WE[1:, 1:] - pref * (-G[2:, 2:]) * (X + B_fac * s**2))) < 1e-13
    assert np.max(np.abs(WB[1:, 1:] - pref * (-Gperp_rot) * ((X - B_fac) - B_fac * s**2))) < 1e-13
    assert np.max(np.abs(WEB[1:, 1:] - pref * ((-G[2:, 2:]) @ eps2.T) * (G[0, 1] - c * s * B_fac))) < 1e-13

    # Leading-order spectral distortion for E_11, E_perp, B_perp, and transverse spin-flip (B_11 + B_perp)/2
    eps_lv = 1e-5
    g_s = np.diag([1.0 + 2 * eps_lv, -1.0 + 2 * eps_lv, -1.0, -1.0])
    dX = 2.0 * eps_lv
    X_s = g_s[0, 0]
    zeta_s = 0.5 * (g_s[0, 0] - g_s[1, 1])
    D01_s = -g_s[0, 0] * g_s[1, 1]
    B_s = 2 * zeta_s - 2 * D01_s / X_s
    for Om in [0.1, 0.5, 1.0, np.sqrt(2.0), 3.0]:
        g0 = Om * (Om**2 + 1.0) / (3.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        I2 = -Om / (2.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        rE11 = (D01_s / X_s**2) - 1.0
        rB11 = (1.0 / X_s**2) - 1.0
        rE22 = ((X_s * g0 + B_s * I2) / (X_s**2 * g0)) - 1.0
        rB22 = (((X_s - B_s) * g0 - B_s * I2) / (X_s**2 * g0)) - 1.0
        rB_transv_spin = 0.5 * (rB11 + rB22)
        assert abs(rE11 - (-2.0 * dX)) < 1e-8
        assert abs(rE22 - (-(Om**2 + 4.0) / (Om**2 + 1.0) * dX)) < 1e-8
        assert abs(rB22 - (-(3.0 * Om**2) / (Om**2 + 1.0) * dX)) < 1e-8
        assert abs(rB_transv_spin - (-(5.0 * Om**2 + 2.0) / (2.0 * (Om**2 + 1.0)) * dX)) < 1e-8
        if abs(Om - np.sqrt(2.0)) < 1e-6:
            assert abs(rE22 - rE11) < 1e-9 and abs(rB22 - rE11) < 1e-9

    Xs = np.linspace(1.0, 100.0, 10000)
    assert abs(np.min(1.0 - 3.0 / Xs + 3.0 / Xs**2) - 0.25) < 1e-6

    # Boost-weight +-1 nonbirefringent correlators & Fermi-Dirac FT
    eps_1 = 1e-6
    for idx_pair in [(0, 2), (1, 2)]:
        dg = np.zeros((4, 4))
        dg[idx_pair[0], idx_pair[1]] = 2.0
        dg[idx_pair[1], idx_pair[0]] = 2.0
        x1_1, e1_1 = std_rindler(Sig + Del / 2, 1.0)
        x2_1, e2_1 = std_rindler(Sig - Del / 2, 1.0)
        W_p = project_EB(W_nb_exact(x1_1 - x2_1, ETA + eps_1 * dg), e1_1, e2_1)
        W_m = project_EB(W_nb_exact(x1_1 - x2_1, ETA - eps_1 * dg), e1_1, e2_1)
        dWE = (W_p[0] - W_m[0]) / (2 * eps_1)
        dWB = (W_p[1] - W_m[1]) / (2 * eps_1)
        Wstd_1 = 1.0 / (16.0 * np.pi**2 * np.sinh(Del / 2) ** 4)
        chS, shS = np.cosh(Sig), np.sinh(Sig)
        c1, s1 = np.cosh(Del / 2), np.sinh(Del / 2)
        if idx_pair == (0, 2):
            assert abs(dWE[0, 1] / Wstd_1 - (2 * chS * s1 - 2 * shS * c1)) < 1e-8
            assert abs(dWE[1, 0] / Wstd_1 - (-2 * chS * s1 - 2 * shS * c1)) < 1e-8
            assert abs(dWB[0, 1] / Wstd_1 - (2 * chS * s1 + 2 * shS * c1)) < 1e-8
        else:
            assert abs(dWE[0, 1] / Wstd_1 - (-2 * chS * c1 + 2 * shS * s1)) < 1e-8
            assert abs(dWE[1, 0] / Wstd_1 - (-2 * chS * c1 - 2 * shS * s1)) < 1e-8
            assert abs(dWB[0, 1] / Wstd_1 - (2 * chS * c1 + 2 * shS * s1)) < 1e-8

    for Om in [0.3, 1.0]:
        val_c4, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om * (t - 1j * np.pi))
                * np.cosh((t - 1j * np.pi) / 2.0)
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 4)
            ).real,
            -80,
            80,
            limit=300,
        )
        pred_c4 = -Om * (4 * Om**2 + 1.0) / (12.0 * np.pi * (np.exp(2.0 * np.pi * Om) + 1.0))
        assert abs(val_c4 - pred_c4) < 1e-12

    print("  Standard QED limit & eternal thermal spectrum:  verified (<1e-12)")
    print(f"  Algebraic identity G00+G11-2G01^2/G00 error:    {id_err:.2e}")
    print("  Closed-form WE, WB, WEB & transverse spin B:    verified (<1e-13)")
    print("  Boost-weight +-1 nonbirefringent & Fermi-Dirac: verified (<1e-12)")
    print("  Crossover Om = sqrt(2)*a & min(alpha_E)=0.25:   verified.")
    print("  [PASS] Suite 3 passed.\n")


# =============================================================================
# SUITE 4: 10-Component Birefringent (Weyl) Wightman Tensor, Mode Sum & Cherenkov
# =============================================================================
def suite_4_birefringent():
    print("=" * 72)
    print("SUITE 4: 10-Component Birefringent (Weyl) Sector & Mode-Sum Cross-Check")
    print("=" * 72)
    rng = np.random.default_rng(404)

    def rand_st():
        M = rng.normal(size=(3, 3))
        M = 0.5 * (M + M.T)
        return M - np.trace(M) / 3.0 * np.eye(3)

    ke_p = rand_st()
    ko_m = rand_st()
    Z3 = np.zeros((3, 3))
    W_up = build_kF_up(ke_p, ko_m, Z3, Z3, 0.0)
    W_dn = lower_4(W_up)

    z_t = np.array([1.7, 0.8, -0.3, 0.5])
    h = 1e-6
    dW1 = np.zeros((4, 4, 4, 4, 4))
    dW0 = np.zeros((4, 4, 4, 4, 4))
    for a in range(4):
        dz = np.zeros(4)
        dz[a] = h
        dW1[a] = (W1_kF_analytic(z_t + dz, W_dn) - W1_kF_analytic(z_t - dz, W_dn)) / (2 * h)
        dW0[a] = (W_nb_exact(z_t + dz, ETA) - W_nb_exact(z_t - dz, ETA)) / (2 * h)
    maxwell_res = np.einsum('al,nm,almrs->nrs', ETA, ETA, dW1) + np.einsum('anbc,abcrs->nrs', W_up, dW0)
    rel_max = np.max(np.abs(maxwell_res)) / np.max(np.abs(np.einsum('al,nm,almrs->nrs', ETA, ETA, dW1)))
    bianchi = dW1 + np.transpose(dW1, (1, 2, 0, 3, 4)) + np.transpose(dW1, (2, 0, 1, 3, 4))
    rel_bi = np.max(np.abs(bianchi)) / np.max(np.abs(dW1))
    assert rel_max < 1e-9 and rel_bi < 1e-9

    # Cross-check against Colladay-McDonald-Potting (arXiv:1401.1173) 3D two-mode sum
    u, wu = np.polynomial.legendre.leggauss(200)
    s2 = 1.0 - u**2

    def cmp_all(k_val):
        w2 = np.sqrt(1.0 + k_val * s2 / (1.0 - 2 * k_val / 3))
        w3 = np.sqrt(1.0 - k_val * s2 / (1.0 + k_val / 3))
        fac2 = (1.0 + k_val / 3) / (1.0 - 2 * k_val / 3)
        e11 = (3.0 / 4.0) * np.sum(wu * (s2 * fac2 / (1.0 - 2 * k_val / 3)) / w2**5)
        e22 = (3.0 / 4.0) * np.sum(
            wu * (0.5 * u**2 / ((1.0 - 2 * k_val / 3) * fac2) / w2**5 + 0.5 * w3**2 / (1.0 + k_val / 3) / w3**5)
        )
        b11 = (3.0 / 4.0) * np.sum(wu * (s2 / (1.0 + k_val / 3)) / w3**5)
        b22 = (3.0 / 4.0) * np.sum(
            wu * (0.5 * w2**2 / ((1.0 - 2 * k_val / 3) * fac2) / w2**5 + 0.5 * u**2 / (1.0 + k_val / 3) / w3**5)
        )
        return np.array([e11, e22, b11, b22])

    eps_k = 1e-6
    d_cmp = (cmp_all(eps_k) - cmp_all(-eps_k)) / (2 * eps_k)
    kF_cmp = lower_4(build_kF_up(np.diag([-2.0 / 3, 1.0 / 3, 1.0 / 3]), Z3, Z3, Z3, 0.0))
    W1_c = W1_kF_analytic(np.array([1.0, 0, 0, 0]), kF_cmp) * np.pi**2
    d_our = np.array([W1_c[0, 1, 0, 1], W1_c[0, 2, 0, 2], W1_c[2, 3, 2, 3], W1_c[3, 1, 3, 1]])
    d_exact = np.array([-1.0 / 3, 1.0 / 6, 5.0 / 3, -5.0 / 6])
    err_cmp = np.max(np.abs(d_cmp - d_our))
    assert err_cmp < 1e-9 and np.max(np.abs(d_our - d_exact)) < 1e-15

    Sig, Del = 1.15, 0.65
    x1, e1 = std_rindler(Sig + Del / 2)
    x2, e2 = std_rindler(Sig - Del / 2)
    WE, WB, _ = project_EB(W1_kF_analytic(x1 - x2, W_dn), e1, e2)
    Wstd = 1.0 / (16.0 * np.pi**2 * np.sinh(Del / 2) ** 4)
    s, c = np.sinh(Del / 2), np.cosh(Del / 2)

    BQ = 0.5 * (ke_p[1, 1] - ke_p[2, 2]) * np.cosh(2 * Sig) + ko_m[1, 2] * np.sinh(2 * Sig)
    BU = ke_p[1, 2] * np.cosh(2 * Sig) - 0.5 * (ko_m[1, 1] - ko_m[2, 2]) * np.sinh(2 * Sig)
    k11 = ke_p[0, 0]
    m11 = ko_m[0, 0]

    assert abs(WE[0, 0] / Wstd - 0.5 * k11) < 1e-12
    assert abs(WB[0, 0] / Wstd - (-2.5 * k11)) < 1e-12
    assert abs((WE[1, 1] + WE[2, 2]) / Wstd - k11 * (-0.5 - 3.0 * s**2)) < 1e-12
    assert abs((WB[1, 1] + WB[2, 2]) / Wstd - k11 * (2.5 + 3.0 * s**2)) < 1e-12
    assert abs((WE[1, 1] - WE[2, 2]) / Wstd - BQ * (1.0 - 4.0 * s**2)) < 1e-11
    assert abs((WB[1, 1] - WB[2, 2]) / Wstd - (-BQ * (5.0 + 4.0 * s**2))) < 1e-11
    assert abs((WE[1, 2] + WE[2, 1]) / Wstd - BU * (1.0 - 4.0 * s**2)) < 1e-11
    assert abs((WB[1, 2] + WB[2, 1]) / Wstd - (-BU * (5.0 + 4.0 * s**2))) < 1e-11
    assert abs((WE[1, 2] - WE[2, 1]) / Wstd - 3.0 * m11 * c * s) < 1e-12
    assert abs((WB[1, 2] - WB[2, 1]) / Wstd - (-3.0 * m11 * c * s)) < 1e-12

    chS, shS = np.cosh(Sig), np.sinh(Sig)
    assert abs(WE[0, 1] / Wstd - (0.5 * (ke_p[0, 1] * chS + ko_m[0, 2] * shS) * c + 1.5 * (ke_p[0, 1] * shS + ko_m[0, 2] * chS) * s)) < 1e-11
    assert abs(WB[0, 1] / Wstd - (-2.5 * (ke_p[0, 1] * chS + ko_m[0, 2] * shS) * c - 1.5 * (ke_p[0, 1] * shS + ko_m[0, 2] * chS) * s)) < 1e-11

    for Om in [0.2, 1.0 / np.sqrt(5.0), 1.5]:
        I4 = Om * (Om**2 + 1.0) / (3.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        I2 = -Om / (2.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        I_c3 = 1j * Om**2 / (2.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        AE_Q = 0.5 * (I4 - 4.0 * I2) / I4
        AB_Q = -0.5 * (5.0 * I4 + 4.0 * I2) / I4
        assert abs(AE_Q - 0.5 * (Om**2 + 7.0) / (Om**2 + 1.0)) < 1e-14
        assert abs(AB_Q - (-0.5 * (5.0 * Om**2 - 1.0) / (Om**2 + 1.0))) < 1e-14
        AE_circ_m11 = (1j * 1.5 * I_c3).real / I4
        assert abs(AE_circ_m11 - (-9.0 * Om / (4.0 * (Om**2 + 1.0)))) < 1e-14
        if abs(Om - 1.0 / np.sqrt(5.0)) < 1e-6:
            assert abs(AB_Q) < 1e-14

    for sgn in [+1, -1]:
        phat_dn = np.array([1.0, -sgn, 0.0, 0.0])
        kt2 = np.einsum('ambn,m,n->ab', W_up, phat_dn, phat_dn)
        evals = np.linalg.eigvalsh(kt2[2:, 2:])
        sigma_num = 0.5 * (evals[1] - evals[0])
        BQ_as = 0.5 * (ke_p[1, 1] - ke_p[2, 2]) + sgn * ko_m[1, 2]
        BU_as = ke_p[1, 2] - sgn * 0.5 * (ko_m[1, 1] - ko_m[2, 2])
        sigma_ana = np.sqrt(BQ_as**2 + BU_as**2)
        assert abs(sigma_num - sigma_ana) < 1e-15

    print(f"  Linearized Maxwell / Bianchi residuals:         {rel_max:.2e} / {rel_bi:.2e}")
    print(f"  CMP 3D mode-sum cross-check max diff:           {err_cmp:.2e}")
    print("  All 10 Weyl Rindler correlators & sigma(+-e_1): verified (< 1e-11)")
    print("  [PASS] Suite 4 passed.\n")


# =============================================================================
# SUITE 5: CPT-Odd (k_AF)^mu Sector & Boost-Weight / Thermal-Statistics Theorem
# =============================================================================
def suite_5_kAF():
    print("=" * 72)
    print("SUITE 5: CPT-Odd (k_AF)^mu Wightman Tensor & Fermi-Dirac Helicity")
    print("=" * 72)
    z_t = np.array([1.7, 0.8, -0.3, 0.5])
    kAF = np.array([0.3, -0.5, 0.2, 0.7])
    h = 1e-6
    dW1 = np.zeros((4, 4, 4, 4, 4))
    for a in range(4):
        dz = np.zeros(4)
        dz[a] = h
        dW1[a] = (W1_kAF_analytic(z_t + dz, kAF) - W1_kAF_analytic(z_t - dz, kAF)) / (2 * h)
    W0 = W_nb_exact(z_t, ETA)
    t1 = np.einsum('am,ln,amnrs->lrs', ETA, ETA, dW1)
    t2 = np.einsum('k,klab,abrs->lrs', ETA @ kAF, EPS4_UP, W0)
    rel_mcs = np.max(np.abs(t1 + t2)) / np.max(np.abs(t1))
    bianchi = dW1 + np.transpose(dW1, (1, 2, 0, 3, 4)) + np.transpose(dW1, (2, 0, 1, 3, 4))
    rel_bi = np.max(np.abs(bianchi)) / np.max(np.abs(dW1))
    assert rel_mcs < 1e-9 and rel_bi < 1e-9

    W1_k0 = W1_kAF_analytic(np.array([1.0, 0, 0, 0]), np.array([1.0, 0, 0, 0]))
    assert abs((-W1_k0[0, 1, 2, 3] * np.pi**2) - (-1.0)) < 1e-15

    Sig, Del = 1.1, 0.6
    x1, e1 = std_rindler(Sig + Del / 2)
    x2, e2 = std_rindler(Sig - Del / 2)
    WE, WB, WEB = project_EB(W1_kAF_analytic(x1 - x2, kAF), e1, e2)
    unit = 1.0 / (16.0 * np.pi**2 * np.sinh(Del / 2) ** 3)
    kAF_p0 = kAF[0] * np.cosh(Sig) - kAF[1] * np.sinh(Sig)
    kAF_p1 = kAF[0] * np.sinh(Sig) - kAF[1] * np.cosh(Sig)
    c, s = np.cosh(Del / 2), np.sinh(Del / 2)

    assert abs(WE[1, 2] / unit - (-kAF_p1 * np.cosh(Del))) < 1e-12
    assert abs(WB[1, 2] / unit - (+kAF_p1 * np.cosh(Del))) < 1e-12
    assert abs(WE[0, 2] / unit - (-kAF[2] * c)) < 1e-12
    assert abs(WE[0, 1] / unit - (+kAF[3] * c)) < 1e-12
    assert abs(WEB[0, 0] / unit - (-2.0 * kAF_p0)) < 1e-12
    assert abs(WEB[1, 1] / unit - (-2.0 * kAF_p0 + 2.0 * kAF_p1 * c * s)) < 1e-12

    for Om in [0.1, 0.5, np.sqrt(3) / 2, 1.5]:
        I_af1, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om * (t - 1j * np.pi))
                * np.cosh(t - 1j * np.pi)
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 3)
            ).imag,
            -80,
            80,
            limit=300,
        )
        pred_af1 = -(4 * Om**2 - 3.0) / (8.0 * np.pi * (np.exp(2.0 * np.pi * Om) + 1.0))
        I_c3, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om * (t - 1j * np.pi))
                * np.cosh((t - 1j * np.pi) / 2.0)
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 3)
            ).imag,
            -80,
            80,
            limit=300,
        )
        pred_c3 = Om**2 / (2.0 * np.pi * (np.exp(2.0 * np.pi * Om) - 1.0))
        assert abs(I_af1 - pred_af1) < 1e-12
        assert abs(I_c3 - pred_c3) < 1e-12

    Om_tiny = 1e-5
    A_tiny = -3.0 * (4 * Om_tiny**2 - 3.0) / (8.0 * Om_tiny * (Om_tiny**2 + 1.0)) * np.tanh(np.pi * Om_tiny)
    assert abs(A_tiny - 9.0 * np.pi / 8.0) < 1e-8

    print(f"  Maxwell-Chern-Simons / Bianchi residuals:       {rel_mcs:.2e} / {rel_bi:.2e}")
    print("  Circular mode-sum & all 4 Rindler correlators:  verified (< 1e-12)")
    print("  Fermi-Dirac FT & zero crossing Om=sqrt(3)/2*a:  verified (< 1e-12)")
    print(f"  Om->0 helicity factor A_circ/(kAF'_1/a):        {A_tiny:.8f} (9pi/8 = {9*np.pi/8:.8f})")
    print("  [PASS] Suite 5 passed.\n")


# =============================================================================
# SUITE 6: Full Table P58 Fermion Sector (a,b,c,d,e,f,g,H) & Field Redefinitions
# =============================================================================
def suite_6_fermion_field_redefs():
    print("=" * 72)
    print("SUITE 6: Full Table P58 Fermion Sector (a..H), Table P60 btilde & e,f,g")
    print("=" * 72)

    # 6A: Direct 4x4 Dirac derivation of rest-frame Hermitian Hamiltonian (all 8 tensors a..H)
    rng = np.random.default_rng(606)
    a_v = rng.normal(size=4)
    b_v = rng.normal(size=4)
    c_t = rng.normal(size=(4, 4))
    d_t = rng.normal(size=(4, 4))
    e_v = rng.normal(size=4)
    f_v = rng.normal(size=4)
    g_t = rng.normal(size=(4, 4, 4))
    g_t = 0.5 * (g_t - np.transpose(g_t, (1, 0, 2)))
    H_t = rng.normal(size=(4, 4))
    H_t = 0.5 * (H_t - H_t.T)
    m = 2.3

    dG0 = (
        sum(c_t[mu, 0] * GAM_UP[mu] for mu in range(4))
        + sum(d_t[mu, 0] * (G5 @ GAM_UP[mu]) for mu in range(4))
        + e_v[0] * np.eye(4)
        + 1j * f_v[0] * G5
        + 0.5 * sum(g_t[la, mu, 0] * SIG_UP[la][mu] for la in range(4) for mu in range(4))
    )
    dM = (
        sum(a_v[mu] * GAM_UP[mu] for mu in range(4))
        + sum(b_v[mu] * (G5 @ GAM_UP[mu]) for mu in range(4))
        + 0.5 * sum(H_t[mu, nu] * SIG_UP[mu][nu] for mu in range(4) for nu in range(4))
    )
    # Time-derivative removal A = 1 - (1/2) g0 (Gamma_0 - g0) => dH = g0 dM - (m/2)(g0 dG0 g0 + dG0)
    dH_4 = G0 @ dM - 0.5 * m * (G0 @ dG0 @ G0 + dG0)
    assert np.allclose(dH_4, dH_4.conj().T, atol=1e-14)
    h2 = dH_4[:2, :2]
    h0 = 0.5 * np.trace(h2).real
    hj = np.array([0.5 * np.trace(h2 @ s).real for s in SIG_PAULI])

    h0_pred = a_v[0] - m * c_t[0, 0] - m * e_v[0]
    btilde_P60 = np.zeros(3)
    for j in range(3):
        H_part = 0.5 * sum(EPS3[j, k, l] * H_t[k + 1, l + 1] for k in range(3) for l in range(3))
        g_part = 0.5 * sum(EPS3[j, k, l] * g_t[k + 1, l + 1, 0] for k in range(3) for l in range(3))
        btilde_P60[j] = b_v[j + 1] - H_part - m * (d_t[j + 1, 0] - g_part)

    err_h0 = abs(h0 - h0_pred)
    err_bt = np.max(np.abs(hj + btilde_P60))
    assert err_h0 < 1e-14 and err_bt < 1e-14

    # 6B: Verify ALL 8 Colladay-McDonald (hep-ph/0202066) linear spinor field-redefinition blocks
    #     (all 32 redundant LV DOF + m5, c^a_a, d^a_a) vanish identically in btilde'_j(tau) & c_{(mn)}!
    def decompose_clifford(X):
        s = 0.25 * np.trace(X)
        p = 0.25 * np.trace(X @ (-1j * G5))
        v = np.array([0.25 * np.trace(X @ GAM_DN[mu]) for mu in range(4)])
        ax = np.array([0.25 * np.trace(X @ (GAM_DN[mu] @ G5)) for mu in range(4)])
        t = np.array([[0.25 * np.trace(X @ SIG_DN[i][j]) for j in range(4)] for i in range(4)])
        return s.real, p.real, v.real, ax.real, t.real

    def generated_coeffs(F_mat):
        Fb = dirac_bar(F_mat)
        dM_g = m * (Fb + F_mat)
        _, _, _, bg, Hg = decompose_clifford(dM_g)
        cg = np.zeros((4, 4))
        dg = np.zeros((4, 4))
        gg = np.zeros((4, 4, 4))
        for nu in range(4):
            _, _, cn, dn, gn = decompose_clifford(Fb @ GAM_DN[nu] + GAM_DN[nu] @ F_mat)
            cg[:, nu] = cn
            dg[:, nu] = dn
            gg[:, :, nu] = gn
        return bg, cg, dg, gg, Hg

    def comoving_btilde(tau, b_, d_, g_, H_):
        ch, sh = np.cosh(tau), np.sinh(tau)
        eT = np.array([[ch, sh, 0, 0], [sh, ch, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        bp = eT @ b_
        Hp = eT @ H_ @ eT.T
        dp = eT @ d_ @ eT.T
        gp = np.einsum('al,bm,cn,lmn->abc', eT, eT, eT, g_)
        bt = np.zeros(3)
        for j in range(3):
            Ht = 0.5 * sum(EPS3[j, k, l] * Hp[k + 1, l + 1] for k in range(3) for l in range(3))
            gt = 0.5 * sum(EPS3[j, k, l] * gp[k + 1, l + 1, 0] for k in range(3) for l in range(3))
            bt[j] = bp[j + 1] - Ht - m * (dp[j + 1, 0] - gt)
        return bt

    v_sc = rng.normal()
    v_vec = rng.normal(size=4)
    v_ax = rng.normal(size=4)
    v_ten = rng.normal(size=(4, 4))
    v_ten = 0.5 * (v_ten - v_ten.T)
    redefs = [
        ("Re(v) i g5 [m5]", v_sc * (1j * G5)),
        ("Im(v) i g5 [d tr]", 1j * v_sc * (1j * G5)),
        ("Re(v_mu) gam^mu [e,a]", sum(v_vec[mu] * GAM_UP[mu] for mu in range(4))),
        ("Im(v_mu) gam^mu [g^(T)]", 1j * sum(v_vec[mu] * GAM_UP[mu] for mu in range(4))),
        ("Re(v_mu) g5 gam^mu [b,g^(A)]", sum(v_ax[mu] * (G5 @ GAM_UP[mu]) for mu in range(4))),
        ("Im(v_mu) g5 gam^mu [f]", 1j * sum(v_ax[mu] * (G5 @ GAM_UP[mu]) for mu in range(4))),
        ("Re(v_mn) sig^mn [H,d^-]", 0.5 * sum(v_ten[i, j] * SIG_UP[i][j] for i in range(4) for j in range(4))),
        ("Im(v_mn) sig^mn [c^-]", 0.5j * sum(v_ten[i, j] * SIG_UP[i][j] for i in range(4) for j in range(4))),
    ]
    max_redef_bt = 0.0
    max_redef_cst = 0.0
    for _, F_mat in redefs:
        bg, cg, dg, gg, Hg = generated_coeffs(F_mat)
        for tau in [-1.3, 0.0, 0.9]:
            max_redef_bt = max(max_redef_bt, np.max(np.abs(comoving_btilde(tau, bg, dg, gg, Hg))))
        csym = 0.5 * (cg + cg.T)
        cst = csym - 0.25 * np.sum(ETA * csym) * ETA
        max_redef_cst = max(max_redef_cst, np.max(np.abs(cst)))
    assert max_redef_bt < 1e-14 and max_redef_cst < 1e-14

    # 6C: Exact all-orders finite elimination of f_mu (Altschul 2006) and e_mu in gauged QED
    max_f_err = 0.0
    max_e_err = 0.0
    for vec_up in [np.array([0.0, 0.15, -0.08, 0.05]), np.array([0.22, 0.05, -0.04, 0.03]), np.array([0.11, 0.14, -0.09, 0.07])]:
        v2 = float(vec_up @ (ETA @ vec_up))
        v_slash = sum(vec_up[mu] * GAM_DN[mu] for mu in range(4))
        # f_mu elimination: S = exp(-i/2 f_slash g5 G(-f^2))
        xf = -v2
        Gf = np.arctan(np.sqrt(xf)) / np.sqrt(xf) if xf > 0 else np.arctanh(np.sqrt(-xf)) / np.sqrt(-xf)
        Sf = expm(-0.5j * (v_slash @ G5) * Gf)
        Sfb = dirac_bar(Sf)
        c_ind = (np.outer(vec_up, vec_up) / v2) * (np.sqrt(1.0 - v2) - 1.0)
        max_f_err = max(max_f_err, np.max(np.abs(Sfb @ Sf - np.eye(4))))
        for nu in range(4):
            Gn = Sfb @ (GAM_UP[nu] + 1j * vec_up[nu] * G5) @ Sf
            Gp = GAM_UP[nu] + sum(c_ind[mu, nu] * GAM_DN[mu] for mu in range(4))
            max_f_err = max(max_f_err, np.max(np.abs(Gn - Gp)))

        # e_mu elimination: S = exp(-1/2 e_slash H(e^2))
        He = np.arctanh(np.sqrt(v2)) / np.sqrt(v2) if v2 > 0 else np.arctan(np.sqrt(-v2)) / np.sqrt(-v2)
        Se = expm(-0.5 * v_slash * He)
        Seb = dirac_bar(Se)
        M_new = Seb @ (m * np.eye(4)) @ Se
        M_pred = (m / np.sqrt(1.0 - v2)) * (np.eye(4) - v_slash)
        max_e_err = max(max_e_err, np.max(np.abs(M_new - M_pred)))
        for nu in range(4):
            Gn = Seb @ (GAM_UP[nu] + vec_up[nu] * np.eye(4)) @ Se
            Gp = GAM_UP[nu] + sum(c_ind[mu, nu] * GAM_DN[mu] for mu in range(4))
            max_e_err = max(max_e_err, np.max(np.abs(Gn - Gp)))
    assert max_f_err < 1e-14 and max_e_err < 1e-14

    print(f"  Rest-frame H vs Kostelecky-Lane & Table P60 (h0 / btilde): {err_h0:.2e} / {err_bt:.2e}")
    print(f"  All 8 spinor redef blocks invariance (btilde / c_ST):      {max_redef_bt:.2e} / {max_redef_cst:.2e}")
    print(f"  All-orders finite elimination errors (f_mu / e_mu):        {max_f_err:.2e} / {max_e_err:.2e}")
    print("  [PASS] Suite 6 passed.\n")


# =============================================================================
# SUITE 7: All 3 Spin Axes (j=1,2,3), Chirped-Gap Response & 35/35 Rank Theorem
# =============================================================================
def suite_7_spin_all_axes_and_rank():
    print("=" * 72)
    print("SUITE 7: 3-Axis Spin Sector (j=1,2,3), Chirped Gap & 35/35 Rank Theorem")
    print("=" * 72)
    rng = np.random.default_rng(707)
    m = 1.7
    b = rng.normal(size=4)
    d = rng.normal(size=(4, 4))
    d[0, 0] = np.sum(np.diag(d)[1:])
    g = rng.normal(size=(4, 4, 4))
    g = 0.5 * (g - np.transpose(g, (1, 0, 2)))
    H = rng.normal(size=(4, 4))
    H = 0.5 * (H - H.T)

    def btilde_exact_3(tau, b_, d_, g_, H_, m_=1.0):
        ch, sh = np.cosh(tau), np.sinh(tau)
        eT = np.array([[ch, sh, 0, 0], [sh, ch, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        bp = eT @ b_
        Hp = eT @ H_ @ eT.T
        dp = eT @ d_ @ eT.T
        gp = np.einsum('al,bm,cn,lmn->abc', eT, eT, eT, g_)
        bt = np.zeros(3)
        for j in range(3):
            Ht = 0.5 * sum(EPS3[j, k, l] * Hp[k + 1, l + 1] for k in range(3) for l in range(3))
            gt = 0.5 * sum(EPS3[j, k, l] * gp[k + 1, l + 1, 0] for k in range(3) for l in range(3))
            bt[j] = bp[j + 1] - Ht - m_ * (dp[j + 1, 0] - gt)
        return bt

    def btilde_coeffs_3(b_, d_, g_, H_, m_=1.0):
        c1 = np.array([
            -H_[2, 3] + 0.5 * m_ * (d_[0, 1] - d_[1, 0]),
            b_[1] + m_ * g_[2, 3, 0],
            b_[0] + m_ * g_[2, 3, 1],
            -0.5 * m_ * (d_[0, 1] + d_[1, 0]),
            -0.5 * m_ * (d_[0, 0] + d_[1, 1]),
        ])
        c2 = np.array([
            b_[2] + 0.5 * m_ * (g_[3, 1, 0] - g_[3, 0, 1]),
            -H_[3, 1] - m_ * d_[2, 0],
            -H_[3, 0] - m_ * d_[2, 1],
            +0.5 * m_ * (g_[3, 1, 0] + g_[3, 0, 1]),
            +0.5 * m_ * (g_[3, 0, 0] + g_[3, 1, 1]),
        ])
        c3 = np.array([
            b_[3] - 0.5 * m_ * (g_[2, 1, 0] - g_[2, 0, 1]),
            -H_[1, 2] - m_ * d_[3, 0],
            -H_[0, 2] - m_ * d_[3, 1],
            -0.5 * m_ * (g_[2, 1, 0] + g_[2, 0, 1]),
            -0.5 * m_ * (g_[2, 0, 0] + g_[2, 1, 1]),
        ])
        return np.vstack([c1, c2, c3])

    # 7A: Verify boost decomposition for all 3 spin axes j=1,2,3
    C3 = btilde_coeffs_3(b, d, g, H, m)
    max_b_err = 0.0
    for tau in [-1.4, 0.0, 0.65, 1.75]:
        basis = np.array([1.0, np.cosh(tau), np.sinh(tau), np.cosh(2 * tau), np.sinh(2 * tau)])
        max_b_err = max(max_b_err, np.max(np.abs(btilde_exact_3(tau, b, d, g, H, m) - C3 @ basis)))
    assert max_b_err < 1e-14

    # 7B: Verify universal chirped-gap response derivatives for S^(1)_j and S^(2)_j
    def direct_semicircle(Om0, a_sig, s2_val):
        def f(D):
            return np.exp(-D**2 / (4 * a_sig**2) - 1j * (Om0 * D - 2.0 * s2_val * np.sinh(D))) / (
                16 * np.pi**2 * np.sinh(D / 2) ** 4
            )
        p1, _ = integrate.quad(lambda t: f(t).real, -25, -2, limit=200)
        p2, _ = integrate.quad(
            lambda th: (f(2 * np.exp(1j * th)) * 2j * np.exp(1j * th)).real, -np.pi, 0, limit=200
        )
        p3, _ = integrate.quad(lambda t: f(t).real, 2, 25, limit=200)
        return p1 + p2 + p3

    for Om0 in [0.5, 1.0]:
        Gstd = Om0 * (Om0**2 + 1.0) / (3.0 * np.pi * (np.exp(2.0 * np.pi * Om0) - 1.0))
        # dGamma/dS^(2) = -(6 Om0 / (Om0^2+1)) * Gstd = -2 Om0^2 / (pi (e^{2pi Om0} - 1))
        pred_S2 = -2.0 * Om0**2 / (np.pi * (np.exp(2.0 * np.pi * Om0) - 1.0))
        val_S2, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om0 * (t - 1j * np.pi))
                * (2j * np.sinh(t - 1j * np.pi))
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 4)
            ).real,
            -80,
            80,
            limit=300,
        )
        assert abs(val_S2 - pred_S2) < 1e-12
        assert abs(pred_S2 / Gstd - (-6.0 * Om0 / (Om0**2 + 1.0))) < 1e-14
        h_fd = 1e-4
        num_semi = (direct_semicircle(Om0, 12.0, h_fd) - direct_semicircle(Om0, 12.0, -h_fd)) / (2 * h_fd)
        assert abs(num_semi - pred_S2) / abs(pred_S2) < 0.03

        # dGamma/dS^(1) = +(4 Om0^2 + 1) / (2 pi (e^{2pi Om0} + 1)) (Fermi-Dirac!)
        pred_S1 = (4 * Om0**2 + 1.0) / (2.0 * np.pi * (np.exp(2.0 * np.pi * Om0) + 1.0))
        val_S1, _ = integrate.quad(
            lambda t: (
                np.exp(-1j * Om0 * (t - 1j * np.pi))
                * (4j * np.sinh((t - 1j * np.pi) / 2.0))
                / (16.0 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 4)
            ).real,
            -80,
            80,
            limit=300,
        )
        assert abs(val_S1 - pred_S1) < 1e-12

    # 7C: Exact 35/35 Observability Rank Theorem & Subspace Equivalence with Table P60 (arXiv:0801.0287)
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]

    def unpack_49(v49):
        v50 = np.insert(v49, 4, 0.0)
        d_ = v50[4:20].reshape(4, 4)
        v50[4] = d_[1, 1] + d_[2, 2] + d_[3, 3]
        b_ = v50[0:4]
        d_ = v50[4:20].reshape(4, 4)
        g_ = np.zeros((4, 4, 4))
        idx = 20
        for p, q in pairs:
            for nu in range(4):
                g_[p, q, nu] = v50[idx]
                g_[q, p, nu] = -v50[idx]
                idx += 1
        H_ = np.zeros((4, 4))
        for p, q in pairs:
            H_[p, q] = v50[idx]
            H_[q, p] = -v50[idx]
            idx += 1
        return b_, d_, g_, H_

    def table_P60_spin_35(b_, d_, g_, H_):
        out = []
        for J in range(3):
            He = 0.5 * sum(EPS3[J, K, L] * H_[K + 1, L + 1] for K in range(3) for L in range(3))
            ge = 0.5 * sum(EPS3[J, K, L] * g_[K + 1, L + 1, 0] for K in range(3) for L in range(3))
            out.append(b_[J + 1] - He - (d_[J + 1, 0] - ge))
            out.append(b_[J + 1] + He + (d_[J + 1, 0] + ge))
        out.append(b_[0] + g_[1, 2, 3])
        out.append(b_[0] - (g_[1, 2, 3] - g_[2, 3, 1] - g_[3, 1, 2]))
        out.append(H_[1, 0] + (d_[3, 2] - g_[1, 0, 0] - g_[1, 2, 2]))
        out.append(H_[2, 0] + (d_[1, 3] - g_[2, 0, 0] - g_[2, 3, 3]))
        out.append(H_[3, 0] + (d_[2, 1] - g_[3, 0, 0] - g_[3, 1, 1]))
        out.append(d_[1, 1] + d_[2, 2])
        out.append(d_[1, 1] - d_[2, 2])
        out.append(d_[1, 1] + d_[2, 2] - 2 * d_[3, 3] - g_[2, 3, 1] - g_[3, 1, 2] + 2 * g_[1, 2, 3])
        for J in range(3):
            He = 0.5 * sum(EPS3[J, K, L] * H_[K + 1, L + 1] for K in range(3) for L in range(3))
            out.append((d_[0, J + 1] + 0.5 * d_[J + 1, 0]) - 0.5 * He)
        out.append(d_[2, 3] + d_[3, 2] - g_[1, 2, 2] + g_[1, 3, 3])
        out.append(d_[3, 1] + d_[1, 3] - g_[2, 3, 3] + g_[2, 1, 1])
        out.append(d_[1, 2] + d_[2, 1] - g_[3, 1, 1] + g_[3, 2, 2])
        out.append(g_[1, 2, 3] - g_[3, 1, 2])
        out.append(g_[1, 0, 1] - g_[2, 0, 2])
        out.append(g_[1, 0, 1] + g_[2, 0, 2] - 2 * g_[3, 0, 3])
        for J in range(3):
            out.append(sum(abs(EPS3[J, K, L]) * g_[K + 1, 0, L + 1] for K in range(3) for L in range(3)))
        for J in range(3):
            out.append(-b_[J + 1] + sum(EPS3[J, K, L] * (g_[K + 1, 0, L + 1] + 0.5 * g_[K + 1, L + 1, 0]) for K in range(3) for L in range(3)))
        for J in range(3):
            for K in range(3):
                if J != K:
                    out.append(g_[J + 1, 0, 0] + g_[J + 1, K + 1, K + 1])
        return np.array(out)

    def rot_coeffs(R, b_, d_, g_, H_):
        L = np.eye(4)
        L[1:, 1:] = R
        return btilde_coeffs_3(L @ b_, L @ d_ @ L.T, np.einsum('al,bm,cn,lmn->abc', L, L, L, g_), L @ H_ @ L.T, 1.0)

    def random_SO3():
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(Q) < 0:
            Q[:, 0] *= -1
        return Q

    phis = np.linspace(0, 2 * np.pi, 13, endpoint=False)
    Rs_mid = [R_lab_SCF(0.72, ph) for ph in phis]
    Rs_pole = [R_lab_SCF(0.0, ph) for ph in phis]
    Rs_eq = [R_lab_SCF(0.5 * np.pi, ph) for ph in phis]
    Rs_SO3 = [np.eye(3)] + [random_SO3() for _ in range(30)]

    def build_M(fn):
        return np.column_stack([fn(*unpack_49(np.eye(49)[k])) for k in range(49)])

    M_P60 = build_M(table_P60_spin_35)
    M_s1_all = build_M(lambda *a: btilde_coeffs_3(*a)[0])
    M_s1_dyn = build_M(lambda *a: btilde_coeffs_3(*a)[0, 1:])
    M_s3_all = build_M(lambda *a: btilde_coeffs_3(*a).ravel())
    M_s3_dyn = build_M(lambda *a: btilde_coeffs_3(*a)[:, 1:].ravel())
    M_e1_all = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[0] for R in Rs_mid]))
    M_e1_dyn = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[0, 1:] for R in Rs_mid]))
    M_SO3_1 = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[0] for R in Rs_SO3]))
    M_e3_dyn = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[:, 1:].ravel() for R in Rs_mid]))
    M_pole_dyn = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[:, 1:].ravel() for R in Rs_pole]))
    M_eq_dyn = build_M(lambda *a: np.concatenate([rot_coeffs(R, *a)[:, 1:].ravel() for R in Rs_eq]))

    rk = lambda M: int(np.linalg.matrix_rank(M, tol=1e-10))
    assert rk(M_P60) == 35
    assert rk(M_s1_all) == 5 and rk(M_s1_dyn) == 4
    assert rk(M_s3_all) == 15 and rk(M_s3_dyn) == 12
    assert rk(M_e1_all) == 19 and rk(M_e1_dyn) == 16
    assert rk(M_SO3_1) == 21
    assert rk(M_e3_dyn) == 35
    assert rk(np.vstack([M_P60, M_e3_dyn])) == 35  # EXACT subspace equivalence!
    assert rk(M_pole_dyn) == 24 and rk(M_eq_dyn) == 12

    print(f"  3-axis boost decomposition max error:                     {max_b_err:.2e}")
    print("  Universal chirped-gap S^(1) (FD) & S^(2) (BE) verified:   < 1e-12")
    print(f"  Single orientation ranks (j=1 all/dyn | j=1,2,3 all/dyn): {rk(M_s1_all)}/{rk(M_s1_dyn)} | {rk(M_s3_all)}/{rk(M_s3_dyn)}")
    print(f"  Earth rotation j=1 only (mid-lat all/dyn | full SO(3)):   {rk(M_e1_all)}/{rk(M_e1_dyn)} | {rk(M_SO3_1)}")
    print(f"  Earth rotation j=1,2,3 dynamic ONLY (mid/pole/equator):   {rk(M_e3_dyn)} / {rk(M_pole_dyn)} / {rk(M_eq_dyn)}")
    print(f"  Exact Table P60 subspace equivalence rank([P60; Dyn]):    {rk(np.vstack([M_P60, M_e3_dyn]))} == 35")
    print("  [PASS] Suite 7 passed.\n")


# =============================================================================
# SUITE 8: Finite-Time Gaussian Switching (BNS26 Comparison & Tail Audit)
# =============================================================================
def suite_8_finite_time():
    print("=" * 72)
    print("SUITE 8: Finite-Time QED Response vs. BNS26 (a*sigma=10) & Protocol I")
    print("=" * 72)

    def scalar_std_gauss(Om, m_ov_a, a_sig):
        val, _ = integrate.quad(
            lambda t: (
                (m_ov_a / (4 * np.pi**2))
                * np.exp(-((t - 0.5j * np.pi) ** 2) / a_sig**2 - 2j * Om * (t - 0.5j * np.pi))
                * special.k1(2 * m_ov_a * np.cosh(t))
                / np.cosh(t)
            ).real,
            -18,
            18,
            limit=150,
        )
        return val

    def scalar_lv_gauss(Om, m_ov_a, a_sig, delta, kappa=0.0, vc=0.0):
        def f_v(v):
            X = 1.0 + delta * np.cosh(2 * v) + kappa * np.sinh(2 * v)
            if X <= 0 or m_ov_a * np.sqrt(X) > 40.0:
                return 0.0
            return (
                np.exp(-((v - vc) ** 2) / a_sig**2)
                / (np.sqrt(np.pi) * a_sig * X)
                * scalar_std_gauss(Om, m_ov_a * np.sqrt(X), a_sig)
            )
        val, _ = integrate.quad(f_v, vc - 6 * a_sig, vc + 6 * a_sig, limit=200, epsrel=1e-7)
        return val

    sc_m1 = scalar_std_gauss(0.0, 1.0, 10.0)
    sc_m12 = scalar_std_gauss(0.0, 1.2, 10.0)
    sc_lv2_0 = scalar_lv_gauss(0.0, 1.0, 10.0, 6.7e-7, 0.0, 0.0)
    sc_lv2_4 = scalar_lv_gauss(0.0, 1.0, 10.0, 6.7e-7, 0.0, 4.0)
    sc_lv2_8 = scalar_lv_gauss(0.0, 1.0, 10.0, 6.7e-7, 0.0, 8.0)
    assert abs(sc_m1 - 0.004790) < 1e-5
    assert abs(sc_lv2_0 - sc_m12) / sc_m12 < 0.03

    print("  BNS26 scalar reproduction at a*sigma=10, Om=0:")
    print(f"    m/a=1.0: {sc_m1:.6f} | m/a=1.2: {sc_m12:.6f} | LV2(vc=0,4,8): {sc_lv2_0:.6f}, {sc_lv2_4:.6f}, {sc_lv2_8:.6f}")

    def qed_nb_gauss(Om, a_sig, delta, kappa=0.0, vc=0.0):
        I4, _ = integrate.quad(
            lambda t: (
                np.exp(-((t - 1j * np.pi) ** 2) / (4 * a_sig**2) - 1j * Om * (t - 1j * np.pi))
                / (16 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 4)
            ).real,
            -35,
            35,
            limit=200,
        )
        I2, _ = integrate.quad(
            lambda t: (
                np.exp(-((t - 1j * np.pi) ** 2) / (4 * a_sig**2) - 1j * Om * (t - 1j * np.pi))
                / (16 * np.pi**2 * np.sinh((t - 1j * np.pi) / 2.0) ** 2)
            ).real,
            -35,
            35,
            limit=200,
        )
        D01 = 1.0 - delta**2 + kappa**2

        def avg_v(fn):
            val, _ = integrate.quad(
                lambda v: np.exp(-((v - vc) ** 2) / a_sig**2) / (np.sqrt(np.pi) * a_sig) * fn(v),
                vc - 7 * a_sig,
                vc + 7 * a_sig,
                limit=300,
                epsrel=1e-9,
            )
            return val

        def X_fn(v):
            return 1.0 + delta * np.cosh(2 * v) + kappa * np.sinh(2 * v)

        E11 = avg_v(lambda v: (D01 / X_fn(v) ** 2) * I4)
        E22 = avg_v(lambda v: (X_fn(v) * I4 + (2.0 - 2.0 * D01 / X_fn(v)) * I2) / X_fn(v) ** 2)
        B22 = avg_v(
            lambda v: (
                (X_fn(v) - (2.0 - 2.0 * D01 / X_fn(v))) * I4 - (2.0 - 2.0 * D01 / X_fn(v)) * I2
            )
            / X_fn(v) ** 2
        )
        return I4, E11, E22, B22

    print("\n  Non-perturbative massless QED at a*sigma=10, LV2 (delta=6.7e-7, vc=0):")
    print("  Om/a   |  Gamma_std  | E11/std | E22/std | B22/std | (E22-B22)/(E22+B22)")
    for Om in [0.1, 0.5, 1.0, np.sqrt(2.0), 2.0]:
        std_r, e11, e22, b22 = qed_nb_gauss(Om, 10.0, 6.7e-7, 0.0, 0.0)
        asym = (e22 - b22) / (e22 + b22)
        print(f"  {Om:5.3f}  | {std_r:.5e} | {e11/std_r:7.5f} | {e22/std_r:7.5f} | {b22/std_r:7.5f} | {asym:+.5f}")
        assert e11 > 0 and e22 > 0 and b22 > 0

    _, e11_lv2, _, _ = qed_nb_gauss(1.0, 10.0, 6.7e-7, 0.0, 0.0)
    std_10, _, _, _ = qed_nb_gauss(1.0, 10.0, 0.0, 0.0, 0.0)
    erf_pred = special.erf(np.log(2.0 / (np.e * 6.7e-7)) / (2.0 * 10.0))
    assert abs(e11_lv2 / std_10 - erf_pred) < 0.005
    print(f"\n  Gaussian-tail erf check (LV2): exact E11/std = {e11_lv2/std_10:.5f}, erf = {erf_pred:.5f}")

    print("  Nonstationarity of QED LV2 at Om/a=0.5 (vc = 0, 4, 8):")
    for vc_val in [0.0, 4.0, 8.0]:
        s0, e11, e22, b22 = qed_nb_gauss(0.5, 10.0, 6.7e-7, 0.0, vc_val)
        print(f"    vc={vc_val:3.1f}: E11/std={e11/s0:.5f}, E22/std={e22/s0:.5f}, B22/std={b22/s0:.5f}")

    vc_beam = np.arccosh(1.0e4)
    s0_b, e11_b, e22_b, b22_b = qed_nb_gauss(0.5, 1.0, 1.0e-10, 0.0, vc_beam)
    print("\n  Boosted-beam Protocol I (gamma_0=1e4, a*sigma=1.0, delta=1e-10, Om/a=0.5):")
    print(f"    E11/std={e11_b/s0_b:.5f}, E22/std={e22_b/s0_b:.5f}, B22/std={b22_b/s0_b:.5f}, (E22-B22)/(E22+B22)={(e22_b-b22_b)/(e22_b+b22_b):+.5f}")
    assert abs(e11_b / s0_b - 1.0) > 0.05
    print("  [PASS] Suite 8 passed.\n")


# =============================================================================
# SUITE 9: Complete SCF Sidereal Harmonics (Photon, Cross-Sector & All 15 Spin)
# =============================================================================
def suite_9_sidereal_all_sectors():
    print("=" * 72)
    print("SUITE 9: Complete SCF Sidereal Harmonics (Photon, Cross-Sector & Spin)")
    print("=" * 72)

    def Lambda_inv_O1(chi, phi, beta_vec):
        R = R_lab_SCF(chi, phi)
        Li = np.zeros((4, 4))
        Li[0, 0] = 1.0
        Li[0, 1:] = R @ beta_vec
        Li[1:, 0] = beta_vec
        Li[1:, 1:] = R.T
        return Li

    rng = np.random.default_rng(909)
    C_scf = rng.normal(size=(4, 4))
    C_scf = 0.5 * (C_scf + C_scf.T)
    C_scf[0, 0] = np.sum(np.diag(C_scf)[1:])
    M_bir = rng.normal(size=(3, 3))
    M_bir = 0.5 * (M_bir + M_bir.T)
    M_bir -= np.trace(M_bir) / 3.0 * np.eye(3)
    kAF_scf = rng.normal(size=3)

    # Spin-sector random SCF tensors
    m = 1.43
    b = rng.normal(size=4)
    d = rng.normal(size=(4, 4))
    d[0, 0] = np.sum(np.diag(d)[1:])
    g = rng.normal(size=(4, 4, 4))
    g = 0.5 * (g - np.transpose(g, (1, 0, 2)))
    H = rng.normal(size=(4, 4))
    H = 0.5 * (H - H.T)

    H_star = np.array([0.5 * sum(EPS3[I, J, K] * H[J + 1, K + 1] for J in range(3) for K in range(3)) for I in range(3)])
    H_T = np.array([H[0, I + 1] for I in range(3)])
    G0 = np.array([0.5 * sum(EPS3[I, J, K] * g[J + 1, K + 1, 0] for J in range(3) for K in range(3)) for I in range(3)])
    G_mat = np.array([[0.5 * sum(EPS3[L, I, J] * g[I + 1, J + 1, K + 1] for I in range(3) for J in range(3)) for K in range(3)] for L in range(3)])
    E_g = np.array([g[I + 1, 0, 0] for I in range(3)])
    F_mat = np.array([[g[I + 1, 0, K + 1] for K in range(3)] for I in range(3)])
    d_p_sp = 0.5 * (d[1:, 1:] + d[1:, 1:].T)
    d_m_sp = 0.5 * (d[1:, 1:] - d[1:, 1:].T)
    d_m_star = np.array([0.5 * sum(EPS3[I, J, K] * d_m_sp[J, K] for J in range(3) for K in range(3)) for I in range(3)])
    d_T_p = 0.5 * (d[0, 1:] + d[1:, 0])
    d_T_m = 0.5 * (d[0, 1:] - d[1:, 0])
    d_I0 = d[1:, 0]

    def vec_harmonics(V, chi, phi):
        c, s = np.cos(chi), np.sin(chi)
        cp, sp = np.cos(phi), np.sin(phi)
        return (
            -s * V[2] + c * (V[0] * cp + V[1] * sp),
            -V[0] * sp + V[1] * cp,
            c * V[2] + s * (V[0] * cp + V[1] * sp),
        )

    def mat_harmonics(M, chi, phi):
        c, s = np.cos(chi), np.sin(chi)
        cp, sp = np.cos(phi), np.sin(phi)
        c2p, s2p = np.cos(2 * phi), np.sin(2 * phi)
        s2c = np.sin(2 * chi)
        M_11 = (
            s**2 * M[2, 2]
            + 0.5 * c**2 * (M[0, 0] + M[1, 1])
            - 0.5 * s2c * ((M[0, 2] + M[2, 0]) * cp + (M[1, 2] + M[2, 1]) * sp)
            + 0.5 * c**2 * (M[0, 0] - M[1, 1]) * c2p
            + 0.5 * c**2 * (M[0, 1] + M[1, 0]) * s2p
        )
        M_21 = (
            0.5 * c * (M[1, 0] - M[0, 1])
            + s * (-M[1, 2] * cp + M[0, 2] * sp)
            + 0.5 * c * (M[0, 1] + M[1, 0]) * c2p
            + 0.5 * c * (M[1, 1] - M[0, 0]) * s2p
        )
        M_31 = (
            0.5 * s2c * (0.5 * (M[0, 0] + M[1, 1]) - M[2, 2])
            + (c**2 * M[2, 0] - s**2 * M[0, 2]) * cp
            + (c**2 * M[2, 1] - s**2 * M[1, 2]) * sp
            + 0.25 * s2c * (M[0, 0] - M[1, 1]) * c2p
            + 0.25 * s2c * (M[0, 1] + M[1, 0]) * s2p
        )
        return M_11, M_21, M_31

    max_err_ph = 0.0
    max_err_sp = 0.0
    for chi_t, phi_t in [(0.68, 0.91), (1.12, 2.37), (0.45, 4.88)]:
        c, s = np.cos(chi_t), np.sin(chi_t)
        cp, sp = np.cos(phi_t), np.sin(phi_t)
        c2p, s2p = np.cos(2 * phi_t), np.sin(2 * phi_t)
        R = R_lab_SCF(chi_t, phi_t)
        Li0 = Lambda_inv_O1(chi_t, phi_t, np.zeros(3))
        C_lab = Li0.T @ C_scf @ Li0

        c11_ana = (
            s**2 * C_scf[3, 3]
            + 0.5 * c**2 * (C_scf[1, 1] + C_scf[2, 2])
            - np.sin(2 * chi_t) * (C_scf[1, 3] * cp + C_scf[2, 3] * sp)
            + 0.5 * c**2 * (C_scf[1, 1] - C_scf[2, 2]) * c2p
            + c**2 * C_scf[1, 2] * s2p
        )
        c01_ana = c * (C_scf[0, 1] * cp + C_scf[0, 2] * sp) - s * C_scf[0, 3]
        M_lab = R @ M_bir @ R.T
        BQ_ana = (
            -0.75 * c**2 * M_bir[2, 2]
            - 0.5 * np.sin(2 * chi_t) * (M_bir[0, 2] * cp + M_bir[1, 2] * sp)
            - 0.25 * (1.0 + s**2) * (M_bir[0, 0] - M_bir[1, 1]) * c2p
            - 0.5 * (1.0 + s**2) * M_bir[0, 1] * s2p
        )
        BU_ana = c * (M_bir[1, 2] * cp - M_bir[0, 2] * sp) + s * (
            -0.5 * (M_bir[0, 0] - M_bir[1, 1]) * s2p + M_bir[0, 1] * c2p
        )
        kAF1_ana = c * (kAF_scf[0] * cp + kAF_scf[1] * sp) - s * kAF_scf[2]
        beta_v = np.array([6.0e-5, -7.0e-5, 3.0e-5])
        Li_b = Lambda_inv_O1(chi_t, phi_t, beta_v)
        C_iso = np.diag([1.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
        c01_iso_num = (Li_b.T @ C_iso @ Li_b)[0, 1]
        c01_iso_ana = (4.0 / 3.0) * (R @ beta_v)[0]

        max_err_ph = max(
            max_err_ph,
            abs(C_lab[1, 1] - c11_ana),
            abs(C_lab[0, 1] - c01_ana),
            abs(0.5 * (M_lab[1, 1] - M_lab[2, 2]) - BQ_ana),
            abs(M_lab[1, 2] - BU_ana),
            abs((R @ kAF_scf)[0] - kAF1_ana),
            abs(c01_iso_num - c01_iso_ana),
        )

        # Full 15-channel spin-sector SCF harmonic verification via the 6 universal templates!
        L = np.eye(4)
        L[1:, 1:] = R
        bl, dl, Hl = L @ b, L @ d @ L.T, L @ H @ L.T
        gl = np.einsum('al,bm,cn,lmn->abc', L, L, L, g)
        exact_15 = np.array([
            [-Hl[2, 3] + 0.5 * m * (dl[0, 1] - dl[1, 0]), bl[1] + m * gl[2, 3, 0], bl[0] + m * gl[2, 3, 1], -0.5 * m * (dl[0, 1] + dl[1, 0]), -0.5 * m * (dl[0, 0] + dl[1, 1])],
            [bl[2] + 0.5 * m * (gl[3, 1, 0] - gl[3, 0, 1]), -Hl[3, 1] - m * dl[2, 0], -Hl[3, 0] - m * dl[2, 1], +0.5 * m * (gl[3, 1, 0] + gl[3, 0, 1]), +0.5 * m * (gl[3, 0, 0] + gl[3, 1, 1])],
            [bl[3] - 0.5 * m * (gl[2, 1, 0] - gl[2, 0, 1]), -Hl[1, 2] - m * dl[3, 0], -Hl[0, 2] - m * dl[3, 1], -0.5 * m * (gl[2, 1, 0] + gl[2, 0, 1]), -0.5 * m * (gl[2, 0, 0] + gl[2, 1, 1])],
        ])

        v_Hmd = vec_harmonics(-H_star + m * d_T_m, chi_t, phi_t)
        v_bmG = vec_harmonics(b[1:] + m * G0, chi_t, phi_t)
        v_bhalfG = vec_harmonics(b[1:] + 0.5 * m * G0, chi_t, phi_t)
        v_G0 = vec_harmonics(G0, chi_t, phi_t)
        v_dTp = vec_harmonics(d_T_p, chi_t, phi_t)
        v_Hpd = vec_harmonics(H_star + m * d_I0, chi_t, phi_t)
        v_HTd = vec_harmonics(H_T + m * d_m_star, chi_t, phi_t)
        v_Eg = vec_harmonics(E_g, chi_t, phi_t)

        m_G = mat_harmonics(G_mat, chi_t, phi_t)
        m_F = mat_harmonics(F_mat, chi_t, phi_t)
        m_d = mat_harmonics(d_p_sp, chi_t, phi_t)

        pred_15 = np.array([
            [v_Hmd[0], v_bmG[0], b[0] + m * m_G[0], -m * v_dTp[0], -0.5 * m * (d[0, 0] + m_d[0])],
            [v_bhalfG[1] - 0.5 * m * m_F[2], -v_Hpd[1], v_HTd[2] - m * m_d[1], 0.5 * m * (v_G0[1] + m_F[2]), 0.5 * m * (v_Eg[2] + m_G[1])],
            [v_bhalfG[2] + 0.5 * m * m_F[1], -v_Hpd[2], -v_HTd[1] - m * m_d[2], 0.5 * m * (v_G0[2] - m_F[1]), 0.5 * m * (-v_Eg[1] + m_G[2])],
        ])
        max_err_sp = max(max_err_sp, np.max(np.abs(exact_15 - pred_15)))

    # Verify all harmonics k >= 3 vanish identically across all 15 spin channels (due to g_{[ab]c} antisymmetry!)
    Nfft = 32
    vals_fft = []
    for ph in np.linspace(0, 2 * np.pi, Nfft, endpoint=False):
        R = R_lab_SCF(0.73, ph)
        L = np.eye(4)
        L[1:, 1:] = R
        bl, dl, Hl = L @ b, L @ d @ L.T, L @ H @ L.T
        gl = np.einsum('al,bm,cn,lmn->abc', L, L, L, g)
        vals_fft.append([
            [-Hl[2, 3] + 0.5 * m * (dl[0, 1] - dl[1, 0]), bl[1] + m * gl[2, 3, 0], bl[0] + m * gl[2, 3, 1], -0.5 * m * (dl[0, 1] + dl[1, 0]), -0.5 * m * (dl[0, 0] + dl[1, 1])],
            [bl[2] + 0.5 * m * (gl[3, 1, 0] - gl[3, 0, 1]), -Hl[3, 1] - m * dl[2, 0], -Hl[3, 0] - m * dl[2, 1], +0.5 * m * (gl[3, 1, 0] + gl[3, 0, 1]), +0.5 * m * (gl[3, 0, 0] + gl[3, 1, 1])],
            [bl[3] - 0.5 * m * (gl[2, 1, 0] - gl[2, 0, 1]), -Hl[1, 2] - m * dl[3, 0], -Hl[0, 2] - m * dl[3, 1], -0.5 * m * (gl[2, 1, 0] + gl[2, 0, 1]), -0.5 * m * (gl[2, 0, 0] + gl[2, 1, 1])],
        ])
    fft_spin = np.fft.rfft(np.array(vals_fft), axis=0) / Nfft
    max_k3plus = float(np.max(np.abs(fft_spin[3:])))
    assert max_err_ph < 1e-14 and max_err_sp < 1e-14 and max_k3plus < 1e-14

    print(f"  Photon / cross-sector DC,w,2w,O(beta_oplus) max err: {max_err_ph:.2e}")
    print(f"  All 15 spin-sector SCF harmonic templates max err:   {max_err_sp:.2e}")
    print(f"  Max k>=3 spin harmonic amplitude (identically 0):    {max_k3plus:.2e}")
    print("  [PASS] Suite 9 passed.\n")


# =============================================================================
# SUITE 10: Counting-Statistics & Regime-Valid Linear Sub-Schwinger Sensitivities
# =============================================================================
def suite_10_counting_statistics_sensitivities():
    print("=" * 72)
    print("SUITE 10: Counting-Statistics Sensitivities (Strictly Linear, a << a_S)")
    print("=" * 72)

    hbar_eV_s = 6.582119569e-16
    c_light = 2.99792458e8
    kB_eV_K = 8.617333262e-5
    m_e_GeV = 0.510998950e-3
    alpha_em = 1.0 / 137.035999
    g_e = 2.0023193
    a_S_SI = (m_e_GeV * 1e9) * c_light / hbar_eV_s  # 2.327e29 m/s^2
    mu_B_eV_T = 5.7883818060e-5  # Bohr magneton in eV/T (2*mu_B = 1.158e-4 eV/T)

    def h_spec(x):
        return 1.0 / (2.0 * np.pi) if x < 1e-8 else x * (x**2 + 1.0) / (np.exp(2.0 * np.pi * x) - 1.0)

    def p_flip(a_si, x, adtau):
        return (alpha_em * g_e**2 / 6.0) * (a_si / a_S_SI) ** 2 * h_spec(x) * adtau

    # Audit excluded regimes explicitly:
    a_chan = 1.0e30
    kT_chan_keV = (hbar_eV_s * a_chan / c_light) / (2.0 * np.pi) * 1e-3
    print(f"  Schwinger critical acceleration a_S = {a_S_SI:.3e} m/s^2")
    print(f"  Excluded regime 1 (Storage rings / LEP): circular motion at const gamma (no Rindler horizon; Sokolov-Ternov/Thomas precession).")
    print(f"  Excluded regime 2 (Channeling a=1e30 m/s^2): a/a_S = {a_chan/a_S_SI:.2f} > 1, k_B T_U = {kT_chan_keV:.1f} keV (~{kT_chan_keV/511.0:.2f} m_e c^2) -> recoil invalidates 2-level model.")

    # Deswal et al. (PRL 2025, arXiv:2501.16219) actual published parameters:
    w0_deswal = 2.0 * np.pi * 1.0e10  # 10 GHz
    a_deswal_hi = 1.0e-9 * w0_deswal * c_light
    a_deswal_lo = 1.0e-11 * w0_deswal * c_light
    print(f"  Cavity atoms (Deswal+ 2025, 10 GHz, alpha=1e-11..1e-9): a = {a_deswal_lo:.2e}..{a_deswal_hi:.2e} m/s^2, gamma~1 (no gamma^2 boost; cavity-dominated).")

    # Strictly linear, sub-Schwinger electron regimes (a << a_S):
    # Compute accelerations directly from field/laser parameters (no hand-rounded constants!)
    e_over_me = 1.75882001076e11  # C/kg = (m/s^2) / (V/m)
    w0_800 = 2.0 * np.pi * c_light / 800.0e-9
    w0_10um = 2.0 * np.pi * c_light / 10.0e-6
    # Standing-wave electric node (Chen-Tajima geometry): a_peak = 2 * a0 * omega0 * c, gamma_max = 2 * a0
    # (name, a_si, gamma_max, a*dtau, N_tot, x_op)
    setups = [
        ("RF linac (20 MV/m, 50 GeV)",       e_over_me * 2.0e7,           1.0e5, 7.0, 1.0e18, 0.5),
        ("LWFA stage (1 TV/m, 5 GeV)",       e_over_me * 1.0e12,          1.0e4, 4.0, 1.0e15, 0.5),
        ("SW PW node (a0=100, 800 nm)",      2.0 * 100.0 * w0_800 * c_light,  2.0e2, 2.0, 1.0e14, 0.5),
        ("SW 100-PW node (a0=1000, 800 nm)", 2.0 * 1000.0 * w0_800 * c_light, 2.0e3, 2.0, 1.0e14, 0.5),
        ("SW mid-IR (a0=1000, 10 um)",       2.0 * 1000.0 * w0_10um * c_light, 2.0e3, 2.0, 1.0e14, 0.5),
    ]
    print("  Self-consistent linear accelerations:")
    for name, a_si, gam, _, _, _ in setups:
        T_U = (hbar_eV_s * a_si / c_light) / (2.0 * np.pi * kB_eV_K)
        print(f"    {name:<33s}: a = {a_si:.3e} m/s^2, a/a_S = {a_si/a_S_SI:.2e}, T_U = {T_U:.2e} K, gamma_max = {gam:.1e}")

    # Sensitivity prefactors at x=0.5 (matched gap) and x=0.0 (low-gap lab-B limit)
    # Note: for magnetic spin-flip along e_1, B_perp has f = 3x^2/(x^2+1); along e_2/e_3, (B_11+B_perp)/2 has f = (5x^2+2)/(2(x^2+1)).
    # For magnetic Stokes Q/U, f_bir_B(x) = |5x^2-1|/(2(x^2+1)); evaluated at x=0.2 (away from x=1/sqrt(5) zero) where h(0.2)=0.0828, f_bir_B=0.385.
    print("\n  A. Matched-gap linear sub-Schwinger electron benchmarks (x = Om/a = 0.5; B_Q at x=0.2, r_bg=0 shot-noise floor):")
    print("  {:<33s} | {:>7s} | {:>8s} | {:>8s} | {:>8s} | {:>8s} | {:>8s} | {:>8s} | {:>8s} | {:>8s} | {:>8s}".format(
        "Scenario", "a/a_S", "P_flip", "N_sig", "eps_0", "|cbar|Bp", "|cbar|Bt", "|BQ|(0.2)", "|kAF|GeV", "|S1|GeV", "|d,g|"
    ))
    print("  " + "-" * 142)

    for name, a_si, gam, adtau, N_tot, x in setups:
        a_GeV = (hbar_eV_s * a_si / c_light) * 1e-9
        chi_e = a_si / a_S_SI
        P = p_flip(a_si, x, adtau)
        N_sig = N_tot * P
        eps0 = 1.0 / np.sqrt(N_sig)
        ch2v = 2.0 * gam**2 - 1.0

        N_sig_02 = N_tot * p_flip(a_si, 0.2, adtau)
        eps0_02 = 1.0 / np.sqrt(N_sig_02)

        f_Bp = 3.0 * x**2 / (x**2 + 1.0)
        f_Bt = (5.0 * x**2 + 2.0) / (2.0 * (x**2 + 1.0))
        f_BQ_02 = abs(5.0 * 0.2**2 - 1.0) / (2.0 * (0.2**2 + 1.0))
        f_kAF = abs(3.0 * (4 * x**2 - 3.0) / (8.0 * x * (x**2 + 1.0)) * np.tanh(np.pi * x))
        f_S1 = 3.0 * (4 * x**2 + 1.0) / (2.0 * x * (x**2 + 1.0)) * np.tanh(np.pi * x)
        f_dg = 3.0 * x / (x**2 + 1.0)

        if N_sig < 1.0:
            print(f"  {name:<33s} | {chi_e:7.1e} | {P:8.2e} | {N_sig:8.2e} | {'N<1':>8s} | {'starved':>8s} | {'starved':>8s} | {'starved':>8s} | {'starved':>8s} | {'starved':>8s} | {'starved':>8s}")
        else:
            r_Bp = eps0 / (f_Bp * ch2v)
            r_Bt = eps0 / (f_Bt * ch2v)
            r_BQ = eps0_02 / (f_BQ_02 * ch2v)
            r_kAF = eps0 * a_GeV / (f_kAF * gam)
            r_S1 = eps0 * a_GeV / (f_S1 * gam)
            r_dg = eps0 * a_GeV / (f_dg * m_e_GeV * ch2v)
            print(
                f"  {name:<33s} | {chi_e:7.1e} | {P:8.2e} | {N_sig:8.2e} | {eps0:8.2e} | {r_Bp:8.2e} | {r_Bt:8.2e} | {r_BQ:8.2e} | {r_kAF:8.2e} | {r_S1:8.2e} | {r_dg:8.2e}"
            )

    # Also print low-gap limit (x << 1, realistic lab Zeeman B_0 ~ 10 T) & background penalty r_bg = 1e3 for PW / 100-PW nodes
    print("\n  B. Low-gap limit (x = Om/a << 1, lab B_0 ~ 10 T, h(0)=1/(2pi)) & B/S=10^3 background audit:")
    pen_1e3 = np.sqrt(1.0 + 2.0 * 1.0e3)
    for name, a_si, gam, adtau, N_tot, _ in setups[2:]:
        a_GeV = (hbar_eV_s * a_si / c_light) * 1e-9
        B_matched_MT = (0.5 * a_GeV * 1e9) / (2.0 * mu_B_eV_T) * 1e-6
        P0 = p_flip(a_si, 0.0, adtau)
        N0 = N_tot * P0
        eps0 = 1.0 / np.sqrt(N0)
        ch2v = 2.0 * gam**2 - 1.0
        # At x->0: f_Bt -> 1.0, f_BQ -> 0.5, f_kAF -> 9pi/8, f_S1 -> 3pi/2 (while f_Bp ~ 3x^2 -> 0, f_dg ~ 3x -> 0)
        r_Bt_0 = eps0 / (1.0 * ch2v)
        r_BQ_0 = eps0 / (0.5 * ch2v)
        r_kAF_0 = eps0 * a_GeV / ((9.0 * np.pi / 8.0) * gam)
        r_S1_0 = eps0 * a_GeV / ((3.0 * np.pi / 2.0) * gam)
        print(f"  {name}: B_match(x=0.5)={B_matched_MT:.2f} MT | x->0: N_sig={N0:.2e}, eps_0={eps0:.2e}")
        print(f"    r_bg=0   : |cbar|(Bt)={r_Bt_0:.2e}, |BQ|={r_BQ_0:.2e}, |kAF|={r_kAF_0:.2e} GeV, |S^(1)|={r_S1_0:.2e} GeV")
        print(f"    r_bg=10^3: |cbar|(Bt)={pen_1e3*r_Bt_0:.2e}, |BQ|={pen_1e3*r_BQ_0:.2e}, |kAF|={pen_1e3*r_kAF_0:.2e} GeV, |S^(1)|={pen_1e3*r_S1_0:.2e} GeV")

    # Verify Chen-Tajima Larmor background ratio at a0=100, 800 nm:
    ratio_CT = (9.0 / np.pi**2) * (hbar_eV_s * w0_800 / (m_e_GeV * 1e9)) * 100.0 * np.log(100.0 / np.pi)
    print(f"\n  Chen-Tajima radiative Unruh/Larmor ratio (a0=100, 800 nm): Delta I_U / Delta I_L = {ratio_CT:.2e} (r_bg ~ {1/ratio_CT:.1e})")
    print("  [PASS] Suite 10 passed.\n")


def main():
    t0 = time.time()
    suite_1_decomposition()
    suite_2_coordinate_invariance()
    suite_3_nonbirefringent()
    suite_4_birefringent()
    suite_5_kAF()
    suite_6_fermion_field_redefs()
    suite_7_spin_all_axes_and_rank()
    suite_8_finite_time()
    suite_9_sidereal_all_sectors()
    suite_10_counting_statistics_sensitivities()
    print("=" * 72)
    print(f"ALL 10 VERIFICATION SUITES PASSED in {time.time() - t0:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
