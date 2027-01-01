#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-6692 (PC-006692):
Model-independent bounds, threshold and collinear selection rules, and
spin-density matrix elements (GJ & SCH frames) for near-threshold exclusive
J/psi photoproduction (gamma p -> J/psi p, E_gamma in [8.21, 10.6] GeV).

Uses only Python standard library, numpy, and scipy. No network access.
Exits with status 0 iff all analytic identities, frame-rotation checks,
QED decay-distribution checks, collinear/threshold selection rules,
positivity/SCHC bounds, and literature reproductions pass within strict tolerances.
"""
import os

for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"

import sys
import numpy as np
from scipy.optimize import minimize

# ==============================================================================
# 0. Physical Constants & Dirac / Metric Conventions
# ==============================================================================
# PDG 2024 masses (GeV); Hatta-Yang (2018) / Syamtomov (2026) use rounded (0.94, 3.10)
M_PDG = 0.938272088
MPSI_PDG = 3.096900
M_HY = 0.94
MPSI_HY = 3.10
ALPHA_EM = 1.0 / 137.035999084
EG_TH_PDG = MPSI_PDG * (1.0 + MPSI_PDG / (2.0 * M_PDG))  # 8.207779 GeV
T_TH_PDG = -M_PDG * MPSI_PDG**2 / (M_PDG + MPSI_PDG)     # -2.230083 GeV^2

G_METRIC = np.diag([1.0, -1.0, -1.0, -1.0])
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ = np.array([[1, 0], [0, -1]], dtype=complex)
GAMMA0 = np.block([[I2, Z2], [Z2, -I2]])
GAMMA1 = np.block([[Z2, SX], [-SX, Z2]])
GAMMA2 = np.block([[Z2, SY], [-SY, Z2]])
GAMMA3 = np.block([[Z2, SZ], [-SZ, Z2]])
GAMMA5 = 1j * GAMMA0 @ GAMMA1 @ GAMMA2 @ GAMMA3
I4 = np.eye(4, dtype=complex)

EPS4 = np.zeros((4, 4, 4, 4), dtype=float)
for _i in range(4):
    for _j in range(4):
        for _k in range(4):
            for _l in range(4):
                if len({_i, _j, _k, _l}) == 4:
                    _arr = [_i, _j, _k, _l]
                    _inv = sum(_arr[a] > _arr[b] for a in range(4) for b in range(a + 1, 4))
                    EPS4[_i, _j, _k, _l] = 1.0 if _inv % 2 == 0 else -1.0


def dot(a, b):
    return a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]


def lower(v):
    return np.array([v[0], -v[1], -v[2], -v[3]], dtype=v.dtype)


def slash(v):
    return v[0] * GAMMA0 - v[1] * GAMMA1 - v[2] * GAMMA2 - v[3] * GAMMA3


def kallen(x, y, z):
    return x * x + y * y + z * z - 2.0 * (x * y + y * z + z * x)


def kibble_phi(s, t, M=M_PDG, Mpsi=MPSI_PDG):
    u = 2.0 * M**2 + Mpsi**2 - s - t
    return -t * (s - u)**2 - (4.0 * M**2 - t) * (Mpsi**2 - t)**2


def t_limits(E_gamma, M=M_PDG, Mpsi=MPSI_PDG):
    s = M**2 + 2.0 * M * E_gamma
    W = np.sqrt(s)
    q_cm = (s - M**2) / (2.0 * W)
    lam = kallen(s, Mpsi**2, M**2)
    if lam < 0.0:
        return None, None
    k_cm = np.sqrt(lam) / (2.0 * W)
    E_psi_cm = (s + Mpsi**2 - M**2) / (2.0 * W)
    t_min = Mpsi**2 - 2.0 * q_cm * (E_psi_cm - k_cm)
    t_max = Mpsi**2 - 2.0 * q_cm * (E_psi_cm + k_cm)
    return t_min, t_max


def kinematics(E_gamma, t, M=M_PDG, Mpsi=MPSI_PDG, clamp_t=False):
    """2->2 kinematics in CM, SCH (J/psi rest), and GJ (J/psi rest) frames.

    Frame conventions (Schilling-Seyboth-Wolf 1970, reproduced in Mathieu et al.
    1802.09403 App. A-B and Syamtomov 2609.33908v3 Sec. 4 & App. C):
      - Reaction plane is xz with common normal +y = (p_cm x p'_cm)/|...| = (q_cm x k_cm)/|...|.
      - SCH rest frame: k_H = (Mpsi, 0, 0, 0), +z_H = -p'_hat_H (CM J/psi flight direction),
        q_H = q_0 (-sin chi, 0, cos chi) with q_0 = (Mpsi^2 - t)/(2 Mpsi), chi in [0, pi].
      - GJ rest frame: obtained by rotating axes by R_y(-chi) (coordinates by R_y(+chi)),
        so k_GJ = (Mpsi, 0, 0, 0), +z_GJ = q_hat_GJ, p'_GJ = |p'|(-sin chi, 0, -cos chi).
      - Wigner rotation angle chi satisfies:
          cos chi = (cos theta_s - beta)/(1 - beta cos theta_s)
                  = [(s - M^2)(Mpsi^2 + t) - Mpsi^2(Mpsi^2 - t)] / [lam^{1/2} (Mpsi^2 - t)],
          sin chi = sin theta_s / [gamma (1 - beta cos theta_s)] >= 0.
        Limits: chi(t_min) = 0, chi(t_max) = pi, chi(E_gamma -> E_th+) = theta_s.
    """
    s = M**2 + 2.0 * M * E_gamma
    W = np.sqrt(s)
    q_cm = (s - M**2) / (2.0 * W)
    lam = kallen(s, Mpsi**2, M**2)
    if lam < 0.0:
        raise ValueError(f"Below threshold: E_gamma={E_gamma}")
    lam12 = np.sqrt(lam)
    k_cm = lam12 / (2.0 * W)
    E_psi_cm = (s + Mpsi**2 - M**2) / (2.0 * W)
    t_min = Mpsi**2 - 2.0 * q_cm * (E_psi_cm - k_cm)
    t_max = Mpsi**2 - 2.0 * q_cm * (E_psi_cm + k_cm)
    if clamp_t:
        t = min(t_min - 1e-10, max(t_max + 1e-10, t))
    if k_cm == 0.0 or abs(t - t_min) <= 1e-14 * max(1.0, abs(t_min)):
        cos_th_s, sin_th_s = 1.0, 0.0
    elif abs(t - t_max) <= 1e-14 * max(1.0, abs(t_max)):
        cos_th_s, sin_th_s = -1.0, 0.0
    else:
        cos_th_s = float(np.clip((t - Mpsi**2 + 2.0 * q_cm * E_psi_cm) / (2.0 * q_cm * k_cm), -1.0, 1.0))
        sin_th_s = float(np.sqrt(max(0.0, 1.0 - cos_th_s**2)))

    beta = k_cm / E_psi_cm
    gamma = E_psi_cm / Mpsi
    cos_chi = float(np.clip((cos_th_s - beta) / (1.0 - beta * cos_th_s), -1.0, 1.0))
    sin_chi = float(sin_th_s / (gamma * (1.0 - beta * cos_th_s)))
    chi = float(np.arctan2(sin_chi, cos_chi))

    # Verify closed-form Lorentz-invariant formula for cos(chi)
    if lam12 > 1e-12:
        cos_chi_inv = ((s - M**2) * (Mpsi**2 + t) - Mpsi**2 * (Mpsi**2 - t)) / (lam12 * (Mpsi**2 - t))
        tol_chi = 1e-11 if lam12 > 0.1 else 1e-8
        assert abs(cos_chi - np.clip(cos_chi_inv, -1.0, 1.0)) < tol_chi

    k_H = np.array([Mpsi, 0.0, 0.0, 0.0])
    q_mag = (Mpsi**2 - t) / (2.0 * Mpsi)
    q_H = np.array([q_mag, -q_mag * sin_chi, 0.0, q_mag * cos_chi])
    E_pp_H = (s - Mpsi**2 - M**2) / (2.0 * Mpsi)
    p_pp_H = np.sqrt(max(0.0, E_pp_H**2 - M**2))
    pp_H = np.array([E_pp_H, 0.0, 0.0, -p_pp_H])
    p_H = pp_H + k_H - q_H

    c, sn = np.cos(chi), np.sin(chi)

    def rot_y(v):
        return np.array([v[0], c * v[1] + sn * v[3], v[2], -sn * v[1] + c * v[3]], dtype=float)

    k_GJ, q_GJ, p_GJ, pp_GJ = rot_y(k_H), rot_y(q_H), rot_y(p_H), rot_y(pp_H)

    # Lorentz-invariant kinematic assertions
    assert abs(dot(p_H, p_H) - M**2) < 1e-8
    assert abs(dot(pp_H, pp_H) - M**2) < 1e-8
    assert abs(dot(q_H, q_H)) < 1e-9
    assert abs(dot(q_H - k_H, q_H - k_H) - t) < 1e-8
    assert abs(dot(p_H + q_H, p_H + q_H) - s) < 1e-8
    assert abs(q_GJ[1]) < 1e-10 and q_GJ[3] > 0.0
    # Common +y normal check: (p x p')_y >= 0 in both frames
    assert np.cross(p_H[1:], pp_H[1:])[1] >= -1e-10
    assert np.cross(p_GJ[1:], pp_GJ[1:])[1] >= -1e-10

    return dict(
        E_gamma=E_gamma, s=s, W=W, t=t, u=2.0 * M**2 + Mpsi**2 - s - t,
        t_min=t_min, t_max=t_max, q_cm=q_cm, k_cm=k_cm, E_psi_cm=E_psi_cm,
        beta=beta, gamma=gamma, cos_th_s=cos_th_s, sin_th_s=sin_th_s,
        cos_chi=cos_chi, sin_chi=sin_chi, chi=chi,
        k_H=k_H, q_H=q_H, p_H=p_H, pp_H=pp_H,
        k_GJ=k_GJ, q_GJ=q_GJ, p_GJ=p_GJ, pp_GJ=pp_GJ,
        M=M, Mpsi=Mpsi
    )


def d1_matrix(chi):
    """Wigner small-d matrix d^1_{m,m'}(chi) with indices ordered [+1, 0, -1]."""
    c, s = np.cos(chi), np.sin(chi)
    return np.array([
        [0.5 * (1.0 + c), -s / np.sqrt(2.0), 0.5 * (1.0 - c)],
        [s / np.sqrt(2.0), c, -s / np.sqrt(2.0)],
        [0.5 * (1.0 - c), s / np.sqrt(2.0), 0.5 * (1.0 + c)],
    ], dtype=float)


def pol_vectors_GJ():
    eps = {
        +1: np.array([0.0, -1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
        -1: np.array([0.0, +1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
    }
    xi = {
        +1: np.array([0.0, -1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
         0: np.array([0.0, 0.0, 0.0, 1.0], dtype=complex),
        -1: np.array([0.0, +1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
    }
    return eps, xi


def pol_vectors_H(chi):
    c, s = np.cos(chi), np.sin(chi)
    eps_x = np.array([0.0, c, 0.0, s], dtype=complex)
    eps_y = np.array([0.0, 0.0, 1.0, 0.0], dtype=complex)
    eps = {
        +1: (-eps_x - 1j * eps_y) / np.sqrt(2.0),
        -1: (+eps_x - 1j * eps_y) / np.sqrt(2.0),
    }
    xi = {
        +1: np.array([0.0, -1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
         0: np.array([0.0, 0.0, 0.0, 1.0], dtype=complex),
        -1: np.array([0.0, +1.0 / np.sqrt(2.0), -1j / np.sqrt(2.0), 0.0]),
    }
    return eps, xi


# ==============================================================================
# 1. Evaluated Covariant Exchange Amplitudes & GFF Parameter Sets
# ==============================================================================
def build_Pi(q, k, eps_vec, xi_conj):
    qk = dot(q, k)
    ex = dot(eps_vec, xi_conj)
    ke = dot(k, eps_vec)
    qx = dot(q, xi_conj)

    def sym(a, b):
        return 0.5 * (np.outer(a, b) + np.outer(b, a))

    Pi = sym(q, k) * ex + sym(eps_vec, xi_conj) * qk - sym(q, xi_conj) * ke - sym(k, eps_vec) * qx
    return Pi, np.sum(G_METRIC * Pi)


def dirac_HY(q, k, p, pp, eps_vec, xi_conj, gff, X=1.0, Y=-11.0 / 80.0, M=M_PDG):
    """Hatta-Yang (1808.02163 Eqs. 65-67) / Syamtomov (2609.33908) graviton+dilaton Dirac matrix."""
    Pi, Pi_tr = build_Pi(q, k, eps_vec, xi_conj)
    Pbar = 0.5 * (p + pp)
    Delta = pp - p
    t = dot(Delta, Delta)
    Ag, Bg, Gphi = gff['Ag'], gff['Bg'], gff['Gamma_phi']
    Pbar_dn = lower(Pbar)
    Delta_dn = lower(Delta)
    v_up = Pi @ Pbar_dn
    Pi_PP = np.einsum('ij,i,j->', Pi, Pbar_dn, Pbar_dn)
    Pi_DD = np.einsum('ij,i,j->', Pi, Delta_dn, Delta_dn)
    term1 = (Ag + Bg) * slash(v_up)
    term2 = -(Bg / M) * Pi_PP * I4
    term3 = (1.0 / 3.0) * (Ag * M + (t / (4.0 * M)) * Bg) * (Pi_DD / t - Pi_tr) * I4
    return X * (term1 + term2 + term3) + Y * Pi_tr * Gphi * I4


def dirac_pomeron(q, k, p, pp, eps_vec, xi_conj):
    """Minimal covariant vector-current Pomeron (1802.09403 Eq. C9, 2008.01001 Eq. 22, 2510.08845 Sec. 2.3)."""
    return slash(q) * dot(xi_conj, eps_vec) - dot(xi_conj, q) * slash(eps_vec)


def dirac_pseudoscalar(q, k, p, pp, eps_vec, xi_conj):
    """Elementary 0^{-+} pseudoscalar exchange (Mathieu et al. 1802.09403 Eq. C1)."""
    s = np.einsum('abcd,a,b,c,d->', EPS4, eps_vec, xi_conj, q, k)
    return 1j * s * GAMMA5


def dirac_lo_gpd(q, k, p, pp, eps_vec, xi_conj):
    """Leading-order GPD scalar-like photon-meson contraction xi^* . eps (Guo-Ji-Liu 2103.11506 Sec. VI.A)."""
    return dot(xi_conj, eps_vec) * I4


def gff_HY2018(t, b=0.0, Dg_zero=False, M=M_HY):
    """Original Hatta-Yang (2018, 1808.02163) & Syamtomov (2609.33908v2) parameter set."""
    Lam2 = 0.71
    Ag0, Aq0 = 0.43, 0.57
    nf, gam_m, g2b = 3.0, 0.20, -2.20
    dip = 1.0 / (1.0 - t / Lam2)**2
    trip = 1.0 / (1.0 - t / Lam2)**3
    Ag, Aq = Ag0 * dip, Aq0 * dip
    Cq = -0.4 * trip
    Cg = 0.0 if Dg_zero else (16.0 / (3.0 * nf)) * Cq
    Cbar_g = (((1.0 - b + gam_m) / (1.0 + gam_m) - Ag0) / 4.0) * dip
    Cbar_q = -Cbar_g
    Gphi = g2b * ((Ag - gam_m * Aq) * M - 3.0 * (t / M) * (Cg - gam_m * Cq) + 4.0 * (Cbar_g - gam_m * Cbar_q) * M)
    return dict(Ag=Ag, Bg=0.0, Gamma_phi=Gphi)


def gff_CLAS12(t, b=0.0, M=M_PDG):
    """CLAS12-2026 Combined Holographic-QCD tripole GFFs (2602.22128 Table III) with Lattice-2024 quark GFFs."""
    Ag0, mA, Cg0, mC = 0.414, 1.70, -0.38, 1.38
    Ag = Ag0 / (1.0 - t / mA**2)**3
    Cg = Cg0 / (1.0 - t / mC**2)**3
    Aq = (1.0 - Ag0) / (1.0 - t / 1.477**2)**2
    Cq = (-1.30 / 4.0) / (1.0 - t / 0.810**2)**2
    gam_m, g2b = 0.20, -2.20
    Cbar_g = (((1.0 - b + gam_m) / (1.0 + gam_m) - Ag0) / 4.0) / (1.0 - t / mA**2)**3
    Cbar_q = -Cbar_g
    Gphi = g2b * ((Ag - gam_m * Aq) * M - 3.0 * (t / M) * (Cg - gam_m * Cq) + 4.0 * (Cbar_g - gam_m * Cbar_q) * M)
    return dict(Ag=Ag, Bg=0.0, Gamma_phi=Gphi)


def gff_Lat24(t, b=0.0, M=M_PDG):
    """Hackett-Pefkou-Shanahan Lattice QCD 2024 dipole GFFs (2310.08484 Table III / SM tab:fitparams, mu=2 GeV MS-bar)."""
    Ag = 0.501 / (1.0 - t / 1.262**2)**2
    Aq = 0.510 / (1.0 - t / 1.477**2)**2
    Jg = 0.255 / (1.0 - t / 1.399**2)**2
    Jq = 0.251 / (1.0 - t / 1.620**2)**2
    Bg, Bq = 2.0 * Jg - Ag, 2.0 * Jq - Aq
    Cg, Cq = (-2.57 / 4.0) / (1.0 - t / 0.538**2)**2, (-1.30 / 4.0) / (1.0 - t / 0.810**2)**2
    gam_m, g2b = 0.20, -2.20
    Cbar_g = (((1.0 - b + gam_m) / (1.0 + gam_m) - 0.501) / 4.0) / (1.0 - t / 1.262**2)**2
    Cbar_q = -Cbar_g
    Gphi = g2b * (
        (Ag - gam_m * Aq) * M
        + (Bg - gam_m * Bq) * t / (4.0 * M)
        - 3.0 * (t / M) * (Cg - gam_m * Cq)
        + 4.0 * (Cbar_g - gam_m * Cbar_q) * M
    )
    return dict(Ag=Ag, Bg=Bg, Gamma_phi=Gphi)


def compute_sdmes_direct(kin, amp_fn, verify_direct_H=False):
    """Compute D and (rho^0, rho^1, rho^2) in GJ and SCH frames.
    When verify_direct_H=True, computes SCH independently from explicit 4-vector
    polarization tensors and asserts agreement with d^1(-chi) rho^GJ d^1(-chi)^T.
    """
    ms = [+1, 0, -1]

    def eval_in_frame(q, k, p, pp, eps, xi):
        M_dict = {(m, l): amp_fn(q, k, p, pp, eps[l], np.conj(xi[m])) for m in ms for l in [+1, -1]}
        P_in = slash(p) + kin['M'] * I4
        P_out = slash(pp) + kin['M'] * I4

        def ip(A, B):
            return 0.5 * np.trace(P_out @ A @ P_in @ (GAMMA0 @ B.conj().T @ GAMMA0))

        r0 = np.zeros((3, 3), dtype=complex)
        r1 = np.zeros((3, 3), dtype=complex)
        r2 = np.zeros((3, 3), dtype=complex)
        for i, m in enumerate(ms):
            for j, mp in enumerate(ms):
                a = ip(M_dict[(m, +1)], M_dict[(mp, +1)])
                b = ip(M_dict[(m, -1)], M_dict[(mp, -1)])
                c = ip(M_dict[(m, +1)], M_dict[(mp, -1)])
                d = ip(M_dict[(m, -1)], M_dict[(mp, +1)])
                r0[i, j] = a + b
                r1[i, j] = c + d
                r2[i, j] = -1j * (c - d)
        D = float(np.real(np.trace(r0)))
        f0 = float(np.real(2.0 * ip(M_dict[(+1, +1)], M_dict[(+1, +1)]))) / D
        f1 = float(np.real(2.0 * ip(M_dict[(0, +1)], M_dict[(0, +1)]))) / D
        f2 = float(np.real(2.0 * ip(M_dict[(-1, +1)], M_dict[(-1, +1)]))) / D
        return D, (r0 / D, r1 / D, r2 / D), (f0, f1, f2)

    eps_GJ, xi_GJ = pol_vectors_GJ()
    D_GJ, rhoG, fG = eval_in_frame(kin['q_GJ'], kin['k_GJ'], kin['p_GJ'], kin['pp_GJ'], eps_GJ, xi_GJ)
    d1 = d1_matrix(kin['chi'])
    rhoH_rot = tuple(d1.T @ r @ d1 for r in rhoG)

    if verify_direct_H:
        eps_H, xi_H = pol_vectors_H(kin['chi'])
        D_H, rhoH_dir, fH = eval_in_frame(kin['q_H'], kin['k_H'], kin['p_H'], kin['pp_H'], eps_H, xi_H)
        assert abs(D_GJ - D_H) / D_GJ < 1e-12
        for a, b in zip(rhoH_rot, rhoH_dir):
            assert np.max(np.abs(a - b)) < 1e-11
        return D_GJ, rhoG, rhoH_dir, fG, fH

    return D_GJ, rhoG, rhoH_rot, fG, None


def s9(rho_tuple):
    r0, r1, r2 = rho_tuple
    return {
        'rho0_00': float(np.real(r0[1, 1])),
        'Re_rho0_10': float(np.real(r0[0, 1])),
        'rho0_1m1': float(np.real(r0[0, 2])),
        'rho1_11': float(np.real(r1[0, 0])),
        'rho1_00': float(np.real(r1[1, 1])),
        'Re_rho1_10': float(np.real(r1[0, 1])),
        'rho1_1m1': float(np.real(r1[0, 2])),
        'Im_rho2_10': float(np.imag(r2[0, 1])),
        'Im_rho2_1m1': float(np.imag(r2[0, 2])),
    }


def lam_theta(r00):
    return (1.0 - 3.0 * r00) / (1.0 + r00)


def schc_bounds(sdH):
    T_tr = 1.0 - sdH['rho0_00']
    b2 = max(sdH['rho0_1m1']**2, sdH['rho1_11']**2)
    f2_lb = max(
        abs(sdH['rho1_1m1'] + sdH['Im_rho2_1m1']),
        0.5 * (T_tr - np.sqrt(max(0.0, T_tr**2 - 4.0 * b2))),
        ((sdH['Re_rho1_10'] + sdH['Im_rho2_10'])**2 / sdH['rho0_00']) if sdH['rho0_00'] > 1e-12 else 0.0,
    )
    f0_lb = max(
        abs(sdH['rho1_1m1'] - sdH['Im_rho2_1m1']),
        ((sdH['Re_rho1_10'] - sdH['Im_rho2_10'])**2 / sdH['rho0_00']) if sdH['rho0_00'] > 1e-12 else 0.0,
    )
    return sdH['rho0_00'] + f2_lb, 1.0 - f0_lb


# ==============================================================================
# Published GlueX (2304.03845 App. A) & CLAS12 (2602.22128 Tables V & VI) Data
# ==============================================================================
GLUEX_TOT = [
    (8.20, 8.38, 0.043, 0.012, 0.027), (8.38, 8.56, 0.136, 0.022, 0.026),
    (8.56, 8.74, 0.249, 0.029, 0.029), (8.74, 8.92, 0.326, 0.048, 0.016),
    (8.92, 9.10, 0.206, 0.059, 0.056), (9.10, 9.28, 0.200, 0.060, 0.018),
    (9.28, 9.46, 0.489, 0.087, 0.019), (9.46, 9.64, 0.710, 0.134, 0.064),
    (9.64, 9.82, 0.507, 0.080, 0.019), (9.82, 10.00, 0.683, 0.100, 0.116),
    (10.00, 10.18, 0.829, 0.119, 0.064), (10.18, 10.36, 0.848, 0.123, 0.059),
    (10.36, 10.54, 1.321, 0.193, 0.067), (10.54, 10.72, 0.981, 0.134, 0.104),
    (10.72, 10.90, 1.151, 0.140, 0.051), (10.90, 11.08, 1.114, 0.126, 0.034),
    (11.08, 11.26, 1.594, 0.208, 0.144), (11.26, 11.44, 1.791, 0.344, 0.026),
]
CLAS12_TOT = [
    (8.20, 8.65, 8.45, 0.107, 0.037, 0.031), (8.65, 8.90, 8.78, 0.146, 0.051, 0.037),
    (8.90, 9.05, 8.97, 0.280, 0.076, 0.080), (9.05, 9.20, 9.13, 0.373, 0.081, 0.070),
    (9.20, 9.50, 9.36, 0.456, 0.060, 0.110), (9.50, 9.70, 9.60, 0.526, 0.078, 0.116),
    (9.70, 10.00, 9.82, 0.783, 0.083, 0.153), (10.00, 10.20, 10.08, 1.050, 0.106, 0.181),
    (10.20, 10.40, 10.29, 1.233, 0.159, 0.312), (10.40, 10.60, 10.52, 1.220, 0.363, 0.405),
]
CLAS12_DIFF = [
    (0.77, 1.00, 0.90, 8.95, 0.473, 0.316, 0.225), (1.00, 1.50, 1.24, 8.92, 0.221, 0.054, 0.044),
    (1.50, 2.00, 1.70, 8.88, 0.097, 0.026, 0.023), (2.00, 2.50, 2.23, 8.90, 0.089, 0.023, 0.019),
    (2.50, 4.50, 2.98, 8.92, 0.030, 0.010, 0.008),
    (0.50, 0.75, 0.64, 9.71, 0.506, 0.201, 0.146), (0.75, 1.00, 0.87, 9.68, 0.451, 0.088, 0.100),
    (1.00, 1.25, 1.12, 9.67, 0.457, 0.070, 0.073), (1.25, 1.50, 1.37, 9.66, 0.305, 0.057, 0.080),
    (1.50, 1.75, 1.60, 9.67, 0.175, 0.043, 0.029), (1.75, 2.00, 1.87, 9.68, 0.189, 0.045, 0.055),
    (2.00, 2.50, 2.22, 9.65, 0.105, 0.026, 0.022), (2.50, 3.00, 2.72, 9.64, 0.098, 0.025, 0.024),
    (3.00, 6.00, 3.81, 9.64, 0.023, 0.006, 0.004),
    (0.50, 0.70, 0.60, 10.30, 1.176, 0.291, 0.356), (0.70, 0.90, 0.80, 10.29, 0.991, 0.179, 0.300),
    (0.90, 1.10, 1.00, 10.29, 0.609, 0.143, 0.179), (1.10, 1.30, 1.19, 10.25, 0.575, 0.137, 0.156),
    (1.30, 1.60, 1.43, 10.27, 0.354, 0.078, 0.135), (1.60, 2.00, 1.78, 10.25, 0.213, 0.060, 0.037),
    (2.00, 3.00, 2.36, 10.25, 0.136, 0.027, 0.034),
]
GLUEX_DIFF = [
    (0.92, 9.14, 0.313, 0.092, 0.120), (1.25, 8.96, 0.170, 0.018, 0.008),
    (1.72, 8.80, 0.097, 0.010, 0.040), (2.24, 8.77, 0.045, 0.007, 0.003),
    (2.94, 8.78, 0.018, 0.003, 0.009), (3.92, 8.95, 0.030, 0.006, 0.004),
    (4.95, 9.10, 0.033, 0.013, 0.012),
    (0.69, 10.00, 0.813, 0.088, 0.092), (0.87, 9.85, 0.499, 0.061, 0.016),
    (1.21, 9.83, 0.401, 0.037, 0.010), (1.71, 9.83, 0.231, 0.027, 0.006),
    (2.24, 9.82, 0.120, 0.021, 0.007), (2.97, 9.84, 0.075, 0.011, 0.005),
    (3.89, 9.86, 0.026, 0.008, 0.006), (5.06, 9.76, 0.019, 0.005, 0.002),
    (6.37, 9.93, 0.009, 0.004, 0.003),
    (0.46, 10.96, 1.611, 0.187, 0.139), (0.60, 10.87, 1.150, 0.084, 0.109),
    (0.88, 10.85, 1.015, 0.089, 0.023), (1.18, 10.86, 0.529, 0.042, 0.023),
    (1.69, 10.86, 0.242, 0.029, 0.008), (2.24, 10.83, 0.170, 0.025, 0.003),
    (2.87, 10.82, 0.072, 0.012, 0.008), (3.92, 10.81, 0.051, 0.009, 0.002),
    (4.93, 10.78, 0.016, 0.005, 0.001), (6.97, 10.70, 0.0058, 0.0026, 0.0008),
    (8.36, 10.70, 0.0047, 0.0024, 0.0002),
]


def main():
    print("================================================================================")
    print("PC-6692 VERIFICATION SUITE: NEAR-THRESHOLD J/psi PHOTOPRODUCTION SDMEs & SCHC")
    print("================================================================================")

    # --------------------------------------------------------------------------
    # TEST 1: Kinematics, Wigner rotation chi(E_gamma, t), and SCHC -> GJ / TCHC -> SCH maps
    # --------------------------------------------------------------------------
    print("\n[TEST 1] Relativistic Wigner-Rotation Kinematics & SCHC/TCHC Maps")
    print(f"Physical threshold (PDG 2024): W_th = {M_PDG + MPSI_PDG:.6f} GeV, "
          f"E_gamma,th = {EG_TH_PDG:.6f} GeV, -t_th = {-T_TH_PDG:.6f} GeV^2")
    print(f"{'Eg [GeV]':>8} {'W [GeV]':>8} {'-t_min':>8} {'-t_-(54.7)':>10} {'-t_*(90)':>9} "
          f"{'-t_+(125.3)':>11} {'-t_max':>8} {'beta':>7}")
    for Eg in [8.21, 8.30, 8.50, 8.92, 9.37, 9.67, 10.00, 10.27, 10.60]:
        tmin, tmax = t_limits(Eg)
        s = M_PDG**2 + 2.0 * M_PDG * Eg
        W = np.sqrt(s)
        lam12 = np.sqrt(kallen(s, MPSI_PDG**2, M_PDG**2))
        beta = lam12 / (s + MPSI_PDG**2 - M_PDG**2)
        t_star = -MPSI_PDG**2 * (2.0 * M_PDG * Eg - MPSI_PDG**2) / (2.0 * M_PDG * Eg + MPSI_PDG**2)

        def solve_t(c0):
            return MPSI_PDG**2 * (c0 * lam12 - (s - M_PDG**2 - MPSI_PDG**2)) / (
                s - M_PDG**2 + MPSI_PDG**2 + c0 * lam12
            )

        t_m, t_p = solve_t(+1.0 / np.sqrt(3.0)), solve_t(-1.0 / np.sqrt(3.0))
        assert abs(kinematics(Eg, tmin)['chi']) < 1e-12
        assert abs(kinematics(Eg, tmax)['chi'] - np.pi) < 1e-12
        assert abs(kinematics(Eg, t_m)['cos_chi'] - 1.0 / np.sqrt(3.0)) < 1e-11
        assert abs(kinematics(Eg, t_star)['cos_chi']) < 1e-11
        assert abs(kinematics(Eg, t_p)['cos_chi'] + 1.0 / np.sqrt(3.0)) < 1e-11
        print(f"{Eg:8.2f} {W:8.4f} {-tmin:8.4f} {-t_m:10.4f} {-t_star:9.4f} {-t_p:11.4f} {-tmax:8.4f} {beta:7.4f}")

    # Verify SCHC -> GJ and TCHC -> SCH 9-SDME analytic maps
    max_schc_err = max_tchc_err = 0.0
    for chi in np.linspace(0.0, np.pi, 31):
        s, c = np.sin(chi), np.cos(chi)
        d1 = d1_matrix(chi)
        for Psig in [-1.0, -0.4, 0.0, 0.6, 1.0]:
            r0 = np.diag([0.5, 0.0, 0.5]).astype(complex)
            r1 = np.array([[0, 0, 0.5 * Psig], [0, 0, 0], [0.5 * Psig, 0, 0]], dtype=complex)
            r2 = np.array([[0, 0, -0.5j * Psig], [0, 0, 0], [0.5j * Psig, 0, 0]], dtype=complex)
            sdG = s9((d1 @ r0 @ d1.T, d1 @ r1 @ d1.T, d1 @ r2 @ d1.T))
            sdH = s9((d1.T @ r0 @ d1, d1.T @ r1 @ d1, d1.T @ r2 @ d1))
            predG = {
                'rho0_00': 0.5 * s**2, 'Re_rho0_10': +(1.0 / (2.0 * np.sqrt(2.0))) * s * c,
                'rho0_1m1': 0.25 * s**2, 'rho1_11': 0.25 * Psig * s**2,
                'rho1_00': -0.5 * Psig * s**2, 'Re_rho1_10': -(1.0 / (2.0 * np.sqrt(2.0))) * Psig * s * c,
                'rho1_1m1': 0.25 * Psig * (1.0 + c**2),
                'Im_rho2_10': +(1.0 / (2.0 * np.sqrt(2.0))) * Psig * s, 'Im_rho2_1m1': -0.5 * Psig * c,
            }
            predH = dict(predG)
            predH['Re_rho0_10'] *= -1.0
            predH['Re_rho1_10'] *= -1.0
            predH['Im_rho2_10'] *= -1.0
            for k in predG:
                max_schc_err = max(max_schc_err, abs(sdG[k] - predG[k]))
                max_tchc_err = max(max_tchc_err, abs(sdH[k] - predH[k]))
    assert max_schc_err < 1e-14 and max_tchc_err < 1e-14
    print(f"PASS: SCHC->GJ max err = {max_schc_err:.2e}, TCHC->SCH max err = {max_tchc_err:.2e}")

    # --------------------------------------------------------------------------
    # TEST 2: Direct QED Lepton-Tensor Verification of W_{l+l-}(cos th, phi, Phi)
    # --------------------------------------------------------------------------
    print("\n[TEST 2] Direct QED Verification of 3-Angle Dilepton Distribution W_{l+l-}")
    kin_q = kinematics(9.50, -1.80)
    gff_q = gff_Lat24(-1.80, b=0.0)
    _, rhoG_q, rhoH_q, _, _ = compute_sdmes_direct(
        kin_q, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_q, M=M_PDG), verify_direct_H=True
    )
    _, xi_b = pol_vectors_GJ()
    ms = [+1, 0, -1]

    def W_qed(rho_t, cth, phi, Phi, Pg=0.8):
        sth = np.sqrt(max(0.0, 1.0 - cth**2))
        lp = 0.5 * MPSI_PDG * np.array([1.0, sth * np.cos(phi), sth * np.sin(phi), cth])
        lm = 0.5 * MPSI_PDG * np.array([1.0, -sth * np.cos(phi), -sth * np.sin(phi), -cth])
        rho = rho_t[0] - Pg * (rho_t[1] * np.cos(2.0 * Phi) + rho_t[2] * np.sin(2.0 * Phi))
        val = 0.0 + 0.0j
        for i, m in enumerate(ms):
            for j, mp in enumerate(ms):
                xm, xmp = xi_b[m], np.conj(xi_b[mp])
                L_mm = dot(xm, lp) * dot(xmp, lm) + dot(xm, lm) * dot(xmp, lp) - 0.5 * MPSI_PDG**2 * dot(xm, xmp)
                val += rho[i, j] * L_mm
        return float(np.real(val)) * (3.0 / (4.0 * np.pi * MPSI_PDG**2))

    def W_ana(rho_t, cth, phi, Phi, Pg=0.8):
        sd = s9(rho_t)
        sth2 = 1.0 - cth**2
        s2th = 2.0 * cth * np.sqrt(max(0.0, sth2))
        W0 = (3.0 / (16.0 * np.pi)) * (
            (1.0 + sd['rho0_00']) + (1.0 - 3.0 * sd['rho0_00']) * cth**2
            + 2.0 * np.sqrt(2.0) * sd['Re_rho0_10'] * s2th * np.cos(phi)
            + 2.0 * sd['rho0_1m1'] * sth2 * np.cos(2.0 * phi)
        )
        W1 = (3.0 / (16.0 * np.pi)) * (
            2.0 * sd['rho1_11'] * (1.0 + cth**2) + 2.0 * sd['rho1_00'] * sth2
            + 2.0 * np.sqrt(2.0) * sd['Re_rho1_10'] * s2th * np.cos(phi)
            + 2.0 * sd['rho1_1m1'] * sth2 * np.cos(2.0 * phi)
        )
        W2 = (3.0 / (16.0 * np.pi)) * (
            -2.0 * np.sqrt(2.0) * sd['Im_rho2_10'] * s2th * np.sin(phi)
            - 2.0 * sd['Im_rho2_1m1'] * sth2 * np.sin(2.0 * phi)
        )
        return W0 - Pg * np.cos(2.0 * Phi) * W1 - Pg * np.sin(2.0 * Phi) * W2

    rng = np.random.default_rng(12345)
    max_w_err = 0.0
    for _ in range(300):
        cth, phi, Phi = rng.uniform(-1, 1), rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)
        for rt in (rhoG_q, rhoH_q):
            max_w_err = max(max_w_err, abs(W_qed(rt, cth, phi, Phi) - W_ana(rt, cth, phi, Phi)))
    assert max_w_err < 1e-14
    print(f"PASS: Direct QED vs analytic W_{{l+l-}} max err = {max_w_err:.2e} (and direct SCH == Wigner-rotated GJ)")

    # --------------------------------------------------------------------------
    # TEST 3: Model-Independent Positivity, S-Wave Threshold & Collinear Selection
    #         Rules, and Two-Sided SCHC Bounds
    # --------------------------------------------------------------------------
    print("\n[TEST 3] S-Wave Threshold Theorem, Collinear Selection Rules, Positivity & SCHC Bounds")

    def parity_partner(T, m_minus_lam):
        sgn = 1.0 if (m_minus_lam % 2 == 0) else -1.0
        return sgn * np.array([[T[1, 1], -T[1, 0]], [-T[0, 1], T[0, 0]]], dtype=complex)

    def sdmes_from_T(Hp, Lp, Fp):
        Hm, Lm, Fm = parity_partner(Hp, 0), parity_partner(Lp, -1), parity_partner(Fp, -2)
        T = {(+1, +1): Hp, (0, +1): Lp, (-1, +1): Fp, (+1, -1): Fm, (0, -1): Lm, (-1, -1): Hm}

        def ip2(A, B):
            return 0.5 * np.trace(A @ B.conj().T)

        r0, r1, r2 = [np.zeros((3, 3), dtype=complex) for _ in range(3)]
        for i, m in enumerate(ms):
            for j, mp in enumerate(ms):
                a, b = ip2(T[(m, +1)], T[(mp, +1)]), ip2(T[(m, -1)], T[(mp, -1)])
                c, d = ip2(T[(m, +1)], T[(mp, -1)]), ip2(T[(m, -1)], T[(mp, +1)])
                r0[i, j], r1[i, j], r2[i, j] = a + b, c + d, -1j * (c - d)
        D = float(np.real(np.trace(r0)))
        f0 = float(np.real(2.0 * ip2(Hp, Hp))) / D
        f1 = float(np.real(2.0 * ip2(Lp, Lp))) / D
        f2 = float(np.real(2.0 * ip2(Fp, Fp))) / D
        return (r0 / D, r1 / D, r2 / D), (f0, f1, f2)

    # 3a: S-wave threshold selection rules (m - m' = lambda - lambda') across 500 random (f12, g12, g32)
    # Vanishing GJ matrix entries: all off-diagonal entries of rho^0 (Re rho^0_10, rho^0_{1,-1});
    # all diagonal and |m-m'|=1 entries of rho^1 and rho^2 (rho^1_11, rho^1_00, Re rho^1_10, Im rho^2_10).
    # Generally NONZERO GJ entries: diagonal rho^0_00 (and rho^0_{11}=rho^0_{-1,-1}=(1-rho^0_00)/2),
    # and off-diagonal double-flip entries rho^1_{1,-1} = -Im rho^2_{1,-1} = P_sigma / 2.
    max_swave_err = 0.0
    max_nonzero_offdiag = 0.0
    xg, wg = np.polynomial.legendre.leggauss(16)
    for _ in range(500):
        f12, g12, g32 = rng.normal(size=3) + 1j * rng.normal(size=3)
        h1 = np.sqrt(2.0 / 3.0) * f12 + np.sqrt(1.0 / 3.0) * g12
        l0 = -np.sqrt(1.0 / 3.0) * f12 + np.sqrt(2.0 / 3.0) * g12
        Hp = np.array([[g32, 0.0], [0.0, h1]], dtype=complex)
        Lp = np.array([[0.0, l0], [0.0, 0.0]], dtype=complex)
        Fp = np.zeros((2, 2), dtype=complex)
        rhoG_sw, _ = sdmes_from_T(Hp, Lp, Fp)
        g_sw = s9(rhoG_sw)
        r00_ex = abs(l0)**2 / (abs(g32)**2 + abs(h1)**2 + abs(l0)**2)
        Psig_ex = 2.0 * np.real(g32 * np.conj(h1)) / (abs(g32)**2 + abs(h1)**2 + abs(l0)**2)
        r0_ex = np.diag([0.5 * (1.0 - r00_ex), r00_ex, 0.5 * (1.0 - r00_ex)]).astype(complex)
        r1_ex = np.array([[0.0, 0.0, 0.5 * Psig_ex], [0.0, 0.0, 0.0], [0.5 * Psig_ex, 0.0, 0.0]], dtype=complex)
        r2_ex = np.array([[0.0, 0.0, -0.5j * Psig_ex], [0.0, 0.0, 0.0], [0.5j * Psig_ex, 0.0, 0.0]], dtype=complex)
        max_swave_err = max(
            max_swave_err,
            float(np.max(np.abs(rhoG_sw[0] - r0_ex))),
            float(np.max(np.abs(rhoG_sw[1] - r1_ex))),
            float(np.max(np.abs(rhoG_sw[2] - r2_ex))),
        )
        max_nonzero_offdiag = max(max_nonzero_offdiag, abs(g_sw['rho1_1m1']), abs(g_sw['Im_rho2_1m1']))
        assert abs(Psig_ex) <= 1.0 - r00_ex + 1e-12
        # Verify solid-angle average <rho0_00^H>_{cos theta_s} == 1/3 and all 9 SCH SDMEs at threshold
        avg_H = 0.0
        for wi, cth_s in zip(wg, xg):
            th_s = float(np.arccos(cth_s))
            sth_s = float(np.sin(th_s))
            d1 = d1_matrix(th_s)
            rhoH_sw = tuple(d1.T @ r @ d1 for r in rhoG_sw)
            h_sw = s9(rhoH_sw)
            pred_H_th = {
                'rho0_00': r00_ex * cth_s**2 + 0.5 * (1.0 - r00_ex) * sth_s**2,
                'Re_rho0_10': (3.0 * r00_ex - 1.0) / (2.0 * np.sqrt(2.0)) * sth_s * cth_s,
                'rho0_1m1': (1.0 - 3.0 * r00_ex) / 4.0 * sth_s**2,
                'rho1_11': 0.25 * Psig_ex * sth_s**2,
                'rho1_00': -0.5 * Psig_ex * sth_s**2,
                'Re_rho1_10': +(Psig_ex / (2.0 * np.sqrt(2.0))) * sth_s * cth_s,
                'rho1_1m1': 0.25 * Psig_ex * (1.0 + cth_s**2),
                'Im_rho2_10': -(Psig_ex / (2.0 * np.sqrt(2.0))) * sth_s,
                'Im_rho2_1m1': -0.5 * Psig_ex * cth_s,
            }
            for k in pred_H_th:
                max_swave_err = max(max_swave_err, abs(h_sw[k] - pred_H_th[k]))
            avg_H += 0.5 * wi * h_sw['rho0_00']
        max_swave_err = max(max_swave_err, abs(avg_H - 1.0 / 3.0))
        assert max(r00_ex, 0.5 * (1.0 - r00_ex)) >= 1.0 / 3.0 - 1e-14
    assert max_swave_err < 1e-13 and max_nonzero_offdiag > 0.45
    print(f"PASS: S-wave threshold 27-entry selection rule & 9-SDME SCH map verified over 500 draws, "
          f"max err = {max_swave_err:.2e} (max |rho1_1,-1| = max |Im rho2_1,-1| = {max_nonzero_offdiag:.4f} > 0)")

    # 3b: Exact collinear endpoints t = t_min (chi=0) and t = t_max (chi=pi) above threshold
    Eg_col = 9.50
    tmin_c, tmax_c = t_limits(Eg_col)
    max_col_vanish = 0.0
    for ep_lbl, tval, sgn_Im2H in [("t_min", tmin_c, -1.0), ("t_max", tmax_c, +1.0)]:
        kin_c = kinematics(Eg_col, tval)
        for mname, fn in [
            ("HY+Lat24 b=0", lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_Lat24(kin_c['t'], b=0.0), M=M_PDG)),
            ("Pomeron", dirac_pomeron),
            ("Pseudoscalar", dirac_pseudoscalar),
        ]:
            _, rG_c, rH_c, _, _ = compute_sdmes_direct(kin_c, fn, verify_direct_H=True)
            g_c, h_c = s9(rG_c), s9(rH_c)
            vanish_keys = ['Re_rho0_10', 'rho0_1m1', 'rho1_11', 'rho1_00', 'Re_rho1_10', 'Im_rho2_10']
            for k in vanish_keys:
                max_col_vanish = max(max_col_vanish, abs(g_c[k]), abs(h_c[k]))
            Psig_c = 2.0 * g_c['rho1_1m1']
            assert abs(g_c['Im_rho2_1m1'] + 0.5 * Psig_c) < 1e-12
            assert abs(h_c['rho1_1m1'] - 0.5 * Psig_c) < 1e-12
            assert abs(h_c['Im_rho2_1m1'] - sgn_Im2H * 0.5 * Psig_c) < 1e-12
            assert abs(Psig_c) <= 1.0 - g_c['rho0_00'] + 1e-12
            # Verify off-diagonal rho1_{1,-1} and Im rho2_{1,-1} are genuinely nonzero here
            assert abs(g_c['rho1_1m1']) > 0.05
    assert max_col_vanish < 1e-11
    print(f"PASS: Collinear endpoints (t_min, t_max at Eg={Eg_col:.2f} GeV) verified: "
          f"6 vanishing SDMEs max = {max_col_vanish:.2e}; off-diagonal rho1_{{1,-1}}, Im rho2_{{1,-1}} nonzero.")

    # 3c: Positivity & two-sided SCHC bounds on 10,000 random parity-conserving amplitudes
    violations = 0
    for _ in range(10000):
        Hp = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        Lp = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        Fp = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        sc = rng.choice([0.0, 0.05, 0.3, 1.0], size=3)
        if np.sum(sc) == 0:
            sc[0] = 1.0
        rho_r, (f0, f1, f2) = sdmes_from_T(Hp * sc[0], Lp * sc[1], Fp * sc[2])
        sd_r = s9(rho_r)
        lb, ub = schc_bounds(sd_r)
        tol = 1e-11
        ok = (
            (f1 + f2 >= lb - tol) and (f1 + f2 <= ub + tol)
            and (np.min(np.linalg.eigvalsh(rho_r[0] + rho_r[1])) >= -tol)
            and (np.min(np.linalg.eigvalsh(rho_r[0] - rho_r[1])) >= -tol)
            and (np.min(np.linalg.eigvalsh(rho_r[0] + rho_r[2])) >= -tol)
            and (np.min(np.linalg.eigvalsh(rho_r[0] - rho_r[2])) >= -tol)
        )
        if not ok:
            violations += 1
    assert violations == 0
    print("PASS: Positivity & two-sided SCHC-violation bounds verified on 10,000 random amplitudes (0 violations)")

    # --------------------------------------------------------------------------
    # TEST 4: Algebraic Tensor-Structure Identities (Hatta-Yang, Pomeron,
    #         Pure Dilaton / LO GPD, Elementary 0^{-+} Pseudoscalar)
    # --------------------------------------------------------------------------
    print("\n[TEST 4] Algebraic Tensor-Structure Identities: Hatta-Yang, Pomeron, Dilaton/GPD, Pseudoscalar")
    errs_HY = {'r11_r01m1': 0.0, 'R_opp': 0.0, 'Re10_rat': 0.0, 'det_perp': 0.0, 'dsdt_opp': 0.0}
    err_pom_all = 0.0
    err_ps_all = 0.0
    err_dil_all = 0.0
    for Eg in [8.25, 8.60, 9.00, 9.50, 10.00, 10.60]:
        tmin, tmax = t_limits(Eg)
        s = M_PDG**2 + 2.0 * M_PDG * Eg
        for t in np.linspace(tmax * 0.96 + tmin * 0.04, tmin * 0.96 + tmax * 0.04, 6):
            kin = kinematics(Eg, t)
            u = kin['u']
            phiK = kibble_phi(s, t)
            R_opp_ex = (MPSI_PDG**2 * (s - u)**2) / (MPSI_PDG**2 * (s - u)**2 + 2.0 * phiK)
            rat10_ex = -np.sqrt(phiK) / (np.sqrt(2.0) * MPSI_PDG * (s - u))

            for Ag, Bg, Gphi, X, Y in [
                (0.43, 0.0, -0.5, 1.0, -11.0 / 80.0),
                (0.50, 0.18, +0.9, 1.0, -11.0 / 80.0),
                (0.30, -0.25, +3.7, 1.2, 0.42),
                (1.00, 0.40, 0.0, 1.0, 0.0),
            ]:
                gff = dict(Ag=Ag, Bg=Bg, Gamma_phi=Gphi)
                D, rhoG, rhoH, _, _ = compute_sdmes_direct(
                    kin, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff, X=X, Y=Y, M=M_PDG),
                    verify_direct_H=(Ag == 0.50),
                )
                g = s9(rhoG)
                Psig = 2.0 * g['rho1_1m1'] - g['rho1_00']
                errs_HY['r11_r01m1'] = max(errs_HY['r11_r01m1'], abs(g['rho1_11'] - g['rho0_1m1']))
                errs_HY['R_opp'] = max(errs_HY['R_opp'], abs((g['rho0_00'] + g['rho1_00']) / (1.0 - Psig) - R_opp_ex))
                errs_HY['Re10_rat'] = max(errs_HY['Re10_rat'], abs((g['Re_rho0_10'] + g['Re_rho1_10']) / (g['rho0_00'] + g['rho1_00']) - rat10_ex))
                errs_HY['det_perp'] = max(errs_HY['det_perp'], abs(np.linalg.det(rhoG[0] + rhoG[1])), abs(np.linalg.det(rhoH[0] + rhoH[1])))

                # Opposite-parity differential cross section (Hatta-Yang 1808.02163 Eq. 72):
                dsdt_full = (ALPHA_EM / (8.0 * (s - M_PDG**2)**2)) * D
                dsdt_opp_num = 0.5 * (1.0 - Psig) * dsdt_full
                dsdt_opp_ex = (ALPHA_EM * X**2 / (512.0 * (s - M_PDG**2)**2)) * (Ag + Bg)**2 * (-t) * (
                    MPSI_PDG**2 * (s - u)**2 + 2.0 * phiK
                )
                errs_HY['dsdt_opp'] = max(errs_HY['dsdt_opp'], abs(dsdt_opp_num / dsdt_opp_ex - 1.0))

            # Closed-form 9-SDME Covariant Pomeron solution
            _, rhoG_p, _, _, _ = compute_sdmes_direct(kin, dirac_pomeron, verify_direct_H=True)
            gp = s9(rhoG_p)
            A_p = (s - M_PDG**2) * (M_PDG**2 - u)
            B_p = (-t) * (MPSI_PDG**2 - t)**2 / (4.0 * MPSI_PDG**2)
            C_p = phiK / (4.0 * MPSI_PDG**2)
            D_p = 2.0 * A_p + 2.0 * B_p + C_p
            re10_p = (s - u) * np.sqrt(phiK) / (4.0 * np.sqrt(2.0) * MPSI_PDG * D_p)
            pred_p = {
                'rho0_00': (2.0 * B_p + C_p) / D_p, 'Re_rho0_10': +re10_p,
                'rho0_1m1': 0.0, 'rho1_11': 0.0, 'rho1_00': -C_p / D_p,
                'Re_rho1_10': -re10_p, 'rho1_1m1': A_p / D_p,
                'Im_rho2_10': +re10_p, 'Im_rho2_1m1': -A_p / D_p,
            }
            for k in pred_p:
                err_pom_all = max(err_pom_all, abs(gp[k] - pred_p[k]))

            # Pure dilaton (X=0, Y=1) / LO GPD (xi^* . eps) -> pure TCHC with P_sigma = +1
            _, rhoG_dil, _, _, _ = compute_sdmes_direct(
                kin, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, dict(Ag=0.0, Bg=0.0, Gamma_phi=1.0), X=0.0, Y=1.0, M=M_PDG),
                verify_direct_H=True,
            )
            _, rhoG_gpd, _, _, _ = compute_sdmes_direct(kin, dirac_lo_gpd, verify_direct_H=True)
            gd, ggpd = s9(rhoG_dil), s9(rhoG_gpd)
            pred_tchc_pos = {
                'rho0_00': 0.0, 'Re_rho0_10': 0.0, 'rho0_1m1': 0.0,
                'rho1_11': 0.0, 'rho1_00': 0.0, 'Re_rho1_10': 0.0,
                'rho1_1m1': +0.5, 'Im_rho2_10': 0.0, 'Im_rho2_1m1': -0.5,
            }
            for k in pred_tchc_pos:
                err_dil_all = max(err_dil_all, abs(gd[k] - pred_tchc_pos[k]), abs(ggpd[k] - pred_tchc_pos[k]))

            # Elementary 0^{-+} pseudoscalar exchange (1802.09403 Eq. C1) -> pure TCHC with P_sigma = -1
            _, rhoG_ps, _, _, _ = compute_sdmes_direct(kin, dirac_pseudoscalar, verify_direct_H=True)
            gps = s9(rhoG_ps)
            pred_tchc_neg = {
                'rho0_00': 0.0, 'Re_rho0_10': 0.0, 'rho0_1m1': 0.0,
                'rho1_11': 0.0, 'rho1_00': 0.0, 'Re_rho1_10': 0.0,
                'rho1_1m1': -0.5, 'Im_rho2_10': 0.0, 'Im_rho2_1m1': +0.5,
            }
            for k in pred_tchc_neg:
                err_ps_all = max(err_ps_all, abs(gps[k] - pred_tchc_neg[k]))

    for k, v in errs_HY.items():
        assert v < 1e-10, f"HY identity {k} failed: {v}"
    assert err_pom_all < 1e-13 and err_dil_all < 1e-13 and err_ps_all < 1e-13
    print("PASS: Hatta-Yang GFF-independent identities max errors:",
          ", ".join(f"{k}={v:.2e}" for k, v in errs_HY.items()))
    print(f"PASS: Closed-form 9-SDME Covariant Pomeron max err = {err_pom_all:.2e}; "
          f"Dilaton/LO-GPD max err = {err_dil_all:.2e}; 0^-+ Pseudoscalar max err = {err_ps_all:.2e}")

    # --------------------------------------------------------------------------
    # TEST 5: Closed-Form Threshold Limits (Hatta-Yang & Pomeron)
    # --------------------------------------------------------------------------
    print("\n[TEST 5] Closed-Form Threshold Formulas (E_gamma -> E_th+)")
    r = M_PDG / MPSI_PDG
    Eg_eps = EG_TH_PDG + 1e-8
    tmin_e, tmax_e = t_limits(Eg_eps)
    kin_th = kinematics(Eg_eps, 0.5 * (tmin_e + tmax_e))
    max_hy_th_err = 0.0
    max_hy_psig_err = 0.0
    for kB in [-0.5, 0.0, 0.2813, 0.5, 1.0, 1.57905]:
        for kPhi in [-0.71677, -0.3431, 0.0, 0.3977]:
            gff_t = dict(Ag=1.0, Bg=kB, Gamma_phi=kPhi * M_PDG)
            _, rhoG_t, _, _, _ = compute_sdmes_direct(
                kin_th, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_t, X=1.0, Y=1.0, M=M_PDG)
            )
            num = float(np.real(rhoG_t[0][1, 1]))
            numA = 9.0 * r**2 * (1.0 + kB)**2
            denB = (4.0 * r * (r + 1.0) - kB + 24.0 * r**2 * kPhi)**2
            ex = numA / (numA + denB)
            max_hy_th_err = max(max_hy_th_err, abs(num - ex))
            psig_ex = 1.0 - ex
            r1_1m1 = float(np.real(rhoG_t[1][0, 2]))
            r1_00 = float(np.real(rhoG_t[1][1, 1]))
            im2_1m1 = float(np.imag(rhoG_t[2][0, 2]))
            psig_num = 2.0 * r1_1m1 - r1_00
            max_hy_psig_err = max(
                max_hy_psig_err,
                abs(psig_num - psig_ex),
                abs(2.0 * r1_1m1 - psig_ex),
                abs(-2.0 * im2_1m1 - psig_ex),
            )
    _, rhoG_pt, _, _, _ = compute_sdmes_direct(kin_th, dirac_pomeron)
    pom_th_ex = 1.0 / (4.0 * (1.0 + r)**2 + 1.0)
    pom_th_err = abs(float(np.real(rhoG_pt[0][1, 1])) - pom_th_ex)
    assert max_hy_th_err < 1e-6 and max_hy_psig_err < 1e-6 and pom_th_err < 1e-6
    print(f"PASS: HY threshold formula max err (24 pts) = {max_hy_th_err:.2e} (P_sig/rho1_1m1/-Im2_1m1 err {max_hy_psig_err:.2e}); "
          f"Pomeron threshold = {pom_th_ex:.6f} (err {pom_th_err:.2e})")
    for lbl_a, r00_a, Psig_a in [
        ("Pure Dilaton/LO GPD", 0.0, +1.0),
        ("0^-+ Pseudoscalar", 0.0, -1.0),
        ("Covariant Pomeron", pom_th_ex, 1.0 - pom_th_ex),
        ("Pure S-wave 1/2^-", 1.0 / 3.0, 0.0),
    ]:
        print(f"  {lbl_a:<20}: (analytic)            -> rho0_00^GJ={r00_a:.4f}, "
              f"lam^GJ={lam_theta(r00_a):+.4f}, P_sig={Psig_a:+.4f}, rho1_1m1=-Im2_1m1={0.5*Psig_a:+.4f}, "
              f"max_H={max(r00_a, 0.5*(1.0 - r00_a)):.4f}")
    for label, gff_v, Yv in [
        ("HY2018 b=0", gff_HY2018(T_TH_PDG, b=0.0, M=M_PDG), -11.0 / 80.0),
        ("HY2018 b=1", gff_HY2018(T_TH_PDG, b=1.0, M=M_PDG), -11.0 / 80.0),
        ("HY2018 b=0 Dg=0", gff_HY2018(T_TH_PDG, b=0.0, Dg_zero=True, M=M_PDG), -11.0 / 80.0),
        ("HY+CLAS12 b=0", gff_CLAS12(T_TH_PDG, b=0.0), -11.0 / 80.0),
        ("HY+CLAS12 b=1", gff_CLAS12(T_TH_PDG, b=1.0), -11.0 / 80.0),
        ("HY+Lat24 b=0", gff_Lat24(T_TH_PDG, b=0.0), -11.0 / 80.0),
        ("HY+Lat24 b=1", gff_Lat24(T_TH_PDG, b=1.0), -11.0 / 80.0),
        ("Pure TT (Bg=0)", dict(Ag=1.0, Bg=0.0, Gamma_phi=0.0), 0.0),
        ("Pure TT (Lat24 Bg)", gff_Lat24(T_TH_PDG, b=0.0), 0.0),
    ]:
        kB = gff_v['Bg'] / gff_v['Ag']
        kPhi = Yv * gff_v['Gamma_phi'] / (M_PDG * gff_v['Ag'])
        numA = 9.0 * r**2 * (1.0 + kB)**2
        denB = (4.0 * r * (r + 1.0) - kB + 24.0 * r**2 * kPhi)**2
        r00 = numA / (numA + denB)
        Psig = 1.0 - r00
        print(f"  {label:<20}: kB={kB:+.4f}, kPhi={kPhi:+.4f} -> rho0_00^GJ={r00:.4f}, "
              f"lam^GJ={lam_theta(r00):+.4f}, P_sig={Psig:.4f}, rho1_1m1=-Im2_1m1={0.5*Psig:+.4f}, "
              f"max_H={max(r00, 0.5*(1-r00)):.4f}")

    # --------------------------------------------------------------------------
    # TEST 6: Cross-Section Validation & Syamtomov (2609.33908 v2 & v3) Benchmarks
    # --------------------------------------------------------------------------
    print("\n[TEST 6] Cross-Section Validation (GlueX 2304.03845 + CLAS12 2602.22128) & 2609.33908 v2/v3 Checks")

    def dsdt_sh(Eg, t, gff_fn, Y=-11.0 / 80.0, M=M_HY, Mpsi=MPSI_HY):
        kin = kinematics(Eg, t, M=M, Mpsi=Mpsi, clamp_t=True)
        gff = gff_fn(kin['t'])
        D, _, _, _, _ = compute_sdmes_direct(kin, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff, X=1.0, Y=Y, M=M))
        return D / (kin['s'] - M**2)**2

    def sigma_sh(Eg, gff_fn, Y=-11.0 / 80.0, M=M_HY, Mpsi=MPSI_HY):
        tmin, tmax = t_limits(Eg, M=M, Mpsi=Mpsi)
        if tmin is None:
            return 0.0
        xg20, wg20 = np.polynomial.legendre.leggauss(20)
        ts = 0.5 * (tmin - tmax) * xg20 + 0.5 * (tmin + tmax)
        vals = [dsdt_sh(Eg, float(ti), gff_fn, Y=Y, M=M, Mpsi=Mpsi) for ti in ts]
        return float(0.5 * (tmin - tmax) * np.dot(wg20, vals))

    fit_results = {}
    for name, gff_fn, Yv, Mu, Mpsiu in [
        ("HY2018 b=0", lambda t: gff_HY2018(t, b=0.0, M=M_HY), -11.0 / 80.0, M_HY, MPSI_HY),
        ("HY2018 b=1", lambda t: gff_HY2018(t, b=1.0, M=M_HY), -11.0 / 80.0, M_HY, MPSI_HY),
        ("HY+CLAS12 b=0", lambda t: gff_CLAS12(t, b=0.0), -11.0 / 80.0, M_PDG, MPSI_PDG),
        ("HY+CLAS12 b=1", lambda t: gff_CLAS12(t, b=1.0), -11.0 / 80.0, M_PDG, MPSI_PDG),
        ("HY+Lat24 b=0", lambda t: gff_Lat24(t, b=0.0), -11.0 / 80.0, M_PDG, MPSI_PDG),
        ("HY+Lat24 b=1", lambda t: gff_Lat24(t, b=1.0), -11.0 / 80.0, M_PDG, MPSI_PDG),
        ("Pure TT (CLAS12)", lambda t: dict(Ag=0.414 / (1.0 - t / 1.70**2)**3, Bg=0.0, Gamma_phi=0.0), 0.0, M_PDG, MPSI_PDG),
    ]:
        fG = np.array([sigma_sh(0.5 * (a + b), gff_fn, Y=Yv, M=Mu, Mpsi=Mpsiu) for a, b, _, _, _ in GLUEX_TOT])
        yG = np.array([val for _, _, val, _, _ in GLUEX_TOT])
        eG = np.array([np.hypot(st, sy) for _, _, _, st, sy in GLUEX_TOT])
        fC = np.array([sigma_sh(em, gff_fn, Y=Yv, M=Mu, Mpsi=Mpsiu) for _, _, em, _, _, _ in CLAS12_TOT])
        yC = np.array([val for _, _, _, val, _, _ in CLAS12_TOT])
        eC = np.array([np.hypot(st, sy) for _, _, _, _, st, sy in CLAS12_TOT])

        fall, yall, eall = np.concatenate([fG, fC]), np.concatenate([yG, yC]), np.concatenate([eG, eC])
        Nall = np.sum(yall * fall / eall**2) / np.sum(fall**2 / eall**2)
        chi2_tot = float(np.sum(((yall - Nall * fall) / eall)**2))
        NC = np.sum(yC * fC / eC**2) / np.sum(fC**2 / eC**2)
        chi2_C = float(np.sum(((yC - NC * fC) / eC)**2))

        def chi2_nuis(params):
            N, dG = params
            return np.sum(((yG - N * (1.0 + dG) * fG) / eG)**2) + np.sum(((yC - N * fC) / eC)**2) + (dG / 0.195)**2

        res = minimize(chi2_nuis, [NC, 0.0], method='Nelder-Mead', options={'xatol': 1e-12, 'fatol': 1e-12})
        chi2_n, pull = float(res.fun), float(res.x[1] / 0.195)

        fd, yd, ed = [], [], []
        for _, _, mt, eg, val, st, sy in CLAS12_DIFF:
            fd.append(dsdt_sh(eg, -mt, gff_fn, Y=Yv, M=Mu, Mpsi=Mpsiu)); yd.append(val); ed.append(np.hypot(st, sy))
        for mt, eg, val, st, sy in GLUEX_DIFF:
            fd.append(dsdt_sh(eg, -mt, gff_fn, Y=Yv, M=Mu, Mpsi=Mpsiu)); yd.append(val); ed.append(np.hypot(st, sy))
        fd, yd, ed = np.array(fd), np.array(yd), np.array(ed)
        chi2_d_nt = float(np.sum(((yd - Nall * fd) / ed)**2))
        fit_results[name] = (chi2_C / 9.0, chi2_tot / 27.0, chi2_n / 26.0, pull, chi2_d_nt / 48.0)
        print(f"  {name:<18}: CLAS12 chi2/9={chi2_C/9:5.2f} | Comb chi2/27={chi2_tot/27:5.2f} "
              f"| Nuis chi2/26={chi2_n/26:5.2f} (pull {pull:+.2f}s) | Diff48@Ntot={chi2_d_nt/48:5.2f}")

    # Assert reproduction of Syamtomov (2609.33908v2) Table I
    assert abs(fit_results["HY2018 b=0"][0] - 0.38) < 0.01
    assert abs(fit_results["HY2018 b=1"][0] - 0.89) < 0.01
    assert abs(fit_results["HY2018 b=0"][1] - 3.65) < 0.01
    assert abs(fit_results["HY2018 b=1"][1] - 5.29) < 0.01
    assert abs(fit_results["HY2018 b=0"][2] - 3.36) < 0.01
    assert abs(fit_results["HY2018 b=1"][2] - 4.86) < 0.01
    assert abs(fit_results["HY2018 b=0"][3] - (-1.67)) < 0.02
    assert abs(fit_results["HY2018 b=1"][3] - (-2.12)) < 0.02
    print("PASS: Reproduction of 2609.33908v2 Table I (all 8 entries matched).")

    # Cross-check concurrent work Syamtomov (2609.33908v3) Sec. 4 benchmark at Eg=8.52 GeV, t=-2 GeV^2
    kin_v3 = kinematics(8.52, -2.0, M=M_HY, Mpsi=MPSI_HY)
    r00_v3_schc = 0.5 * kin_v3['sin_chi']**2
    r1m1_v3_schc = 0.25 * kin_v3['sin_chi']**2
    _, rG_v3_p, _, _, _ = compute_sdmes_direct(kin_v3, dirac_pomeron)
    gp_v3 = s9(rG_v3_p)
    assert abs(r00_v3_schc - 0.4443) < 1e-4 and abs(r1m1_v3_schc - 0.2221) < 1e-4
    assert abs(gp_v3['rho0_00'] - 0.1036) < 1e-4 and abs(gp_v3['rho0_1m1']) < 1e-14
    print(f"PASS: Cross-check with 2609.33908v3 Sec. 4 (Eg=8.52, t=-2): "
          f"SCHC=({r00_v3_schc:.4f}, {r1m1_v3_schc:.4f}), Vector-current=({gp_v3['rho0_00']:.4f}, 0).")

    # Verify GJ vs SCH ordering reversal at W=4.30 GeV (2609.33908v2 Fig. 2 kinematics)
    W43 = 4.30
    Eg43 = (W43**2 - M_HY**2) / (2.0 * M_HY)
    kin43 = kinematics(Eg43, -2.95, M=M_HY, Mpsi=MPSI_HY)
    vals43 = {}
    for lbl, b, dg0 in [("b=0", 0.0, False), ("b=1", 1.0, False), ("b=0,Dg=0", 0.0, True)]:
        gff = gff_HY2018(-2.95, b=b, Dg_zero=dg0, M=M_HY)
        _, rG, rH, _, _ = compute_sdmes_direct(
            kin43, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff, M=M_HY), verify_direct_H=True
        )
        g, h = s9(rG), s9(rH)
        vals43[lbl] = (g['rho0_00'], h['rho0_00'], g['Re_rho1_10'] - g['Im_rho2_10'])
        print(f"  W=4.30,-t=2.95 ({lbl:<8}): rho0_00^GJ={g['rho0_00']:.4f} (lam={lam_theta(g['rho0_00']):+.4f}), "
              f"rho0_00^H={h['rho0_00']:.4f} (lam={lam_theta(h['rho0_00']):+.4f}), R10-I20^GJ={g['Re_rho1_10']-g['Im_rho2_10']:+.4f}")
    assert vals43["b=1"][0] > vals43["b=0"][0] > vals43["b=0,Dg=0"][0]
    assert vals43["b=1"][1] < vals43["b=0"][1] < vals43["b=0,Dg=0"][1]
    print("PASS: Reversal of GJ vs SCH ordering across (b=1, b=0, b=0 Dg=0) verified at W=4.30 GeV, -t=2.95 GeV^2.")

    # --------------------------------------------------------------------------
    # TEST 7: Complete 9-SDME Tables (GJ & SCH), SCHC Diagnostics
    # --------------------------------------------------------------------------
    print("\n[TEST 7] Full 9-SDME Predictions (GJ & SCH) and SCHC-Violation Diagnostics")
    for Eg, mt in [(8.50, 1.60), (9.37, 1.50), (9.37, 2.83), (10.30, 1.00), (10.30, 2.36)]:
        kin = kinematics(Eg, -mt)
        print(f"\n  E_gamma = {Eg:.2f} GeV (W={kin['W']:.3f} GeV), -t = {mt:.2f} GeV^2, chi = {np.degrees(kin['chi']):.2f} deg:")
        for mname, fn in [
            ("HY+Lat24 b=0", lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_Lat24(-mt, b=0.0), M=M_PDG)),
            ("HY+CLAS12 b=0", lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_CLAS12(-mt, b=0.0), M=M_PDG)),
            ("HY2018 b=0", lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(-mt, b=0.0, M=M_PDG), M=M_PDG)),
            ("Pure TT Bg=0", lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, dict(Ag=1.0, Bg=0.0, Gamma_phi=0.0), Y=0.0, M=M_PDG)),
            ("Pomeron", dirac_pomeron),
        ]:
            _, rG, rH, _, fH = compute_sdmes_direct(kin, fn, verify_direct_H=True)
            g, h = s9(rG), s9(rH)
            lb, ub = schc_bounds(h)
            lt = (1.0 - 3.0 * g['rho0_00'] + 6.0 * g['rho0_1m1']) / (1.0 + g['rho0_00'] - 2.0 * g['rho0_1m1'])
            ltH = (1.0 - 3.0 * h['rho0_00'] + 6.0 * h['rho0_1m1']) / (1.0 + h['rho0_00'] - 2.0 * h['rho0_1m1'])
            assert abs(lt - ltH) < 1e-11
            Sig = 2.0 * g['rho1_11'] + g['rho1_00']
            Psig = 2.0 * g['rho1_1m1'] - g['rho1_00']
            fflip = fH[1] + fH[2]
            assert lb - 1e-11 <= fflip <= ub + 1e-11
            print(f"    {mname:<14} | l_tilde={lt:+.4f} Sig={Sig:+.4f} P_sig={Psig:.4f} "
                  f"| f_flip^H={fflip:.4f} (f1={fH[1]:.4f}, f2={fH[2]:.4f}) in [{lb:.4f},{ub:.4f}]")
            print(f"      GJ: r00={g['rho0_00']:+.4f} Re10={g['Re_rho0_10']:+.4f} r1m1={g['rho0_1m1']:+.4f} "
                  f"r1_11={g['rho1_11']:+.4f} r1_00={g['rho1_00']:+.4f} Re1_10={g['Re_rho1_10']:+.4f} "
                  f"r1_1m1={g['rho1_1m1']:+.4f} Im2_10={g['Im_rho2_10']:+.4f} Im2_1m1={g['Im_rho2_1m1']:+.4f}")
            print(f"      H : r00={h['rho0_00']:+.4f} Re10={h['Re_rho0_10']:+.4f} r1m1={h['rho0_1m1']:+.4f} "
                  f"r1_11={h['rho1_11']:+.4f} r1_00={h['rho1_00']:+.4f} Re1_10={h['Re_rho1_10']:+.4f} "
                  f"r1_1m1={h['rho1_1m1']:+.4f} Im2_10={h['Im_rho2_10']:+.4f} Im2_1m1={h['Im_rho2_1m1']:+.4f}")

    # --------------------------------------------------------------------------
    # TEST 8: CLAS12 21-Bin Audit & t-Integrated <lambda_theta(E_gamma)>
    # --------------------------------------------------------------------------
    print("\n[TEST 8] CLAS12 21-Bin Audit (Model-Dependent Sign of lambda_theta^GJ vs Pure SCHC)")
    neg_counts = {'SCHC': 0, 'HY18b0': 0, 'HY18b1': 0, 'CL12b0': 0, 'Lat24b0': 0, 'Pom': 0}
    min_lamG = {k: +1.0 for k in neg_counts}
    min_lamH_pom = +1.0
    for _, _, mt, eg, _, _, _ in CLAS12_DIFF:
        kin = kinematics(eg, -mt, clamp_t=True)
        l_schc = lam_theta(0.5 * kin['sin_chi']**2)
        min_lamG['SCHC'] = min(min_lamG['SCHC'], l_schc)
        if l_schc < 0.0:
            neg_counts['SCHC'] += 1
        for tag, fn in [
            ('HY18b0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(kin['t'], b=0.0, M=M_PDG), M=M_PDG)),
            ('HY18b1', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(kin['t'], b=1.0, M=M_PDG), M=M_PDG)),
            ('CL12b0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_CLAS12(kin['t'], b=0.0), M=M_PDG)),
            ('Lat24b0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_Lat24(kin['t'], b=0.0), M=M_PDG)),
            ('Pom', dirac_pomeron),
        ]:
            _, rG, rH, _, _ = compute_sdmes_direct(kin, fn)
            lG = lam_theta(float(np.real(rG[0][1, 1])))
            min_lamG[tag] = min(min_lamG[tag], lG)
            if lG < 0.0:
                neg_counts[tag] += 1
            if tag == 'Pom':
                min_lamH_pom = min(min_lamH_pom, lam_theta(float(np.real(rH[0][1, 1]))))
    assert neg_counts == {'SCHC': 10, 'HY18b0': 3, 'HY18b1': 10, 'CL12b0': 6, 'Lat24b0': 2, 'Pom': 0}
    print("  Number of CLAS12 bins (out of 21) with lambda_theta^GJ < 0:", neg_counts)
    print("  Minimum lambda_theta^GJ across the 21 bins:",
          ", ".join(f"{k}={v:+.3f}" for k, v in min_lamG.items()),
          f"| Pomeron min lambda_theta^H={min_lamH_pom:+.3f}")

    # Print full 21-bin CLAS12 lambda_theta table & t-integrated <lambda_theta(E_gamma)>
    print("\n  CLAS12 differential bins (Table VI of 2602.22128):")
    print(f"  {'Eg':>5} {'-t':>5} {'chi':>5} | {'SCHC_lG':>7} {'HY18b0_lG':>9} {'CL12b0_lG':>9} {'Lat24b0_lG':>10} {'Pom_lG':>7} | {'HY18b0_lH':>9} {'CL12b0_lH':>9} {'Lat24b0_lH':>10} {'Pom_lH':>7}")
    for _, _, mt, eg, _, _, _ in CLAS12_DIFF:
        kin = kinematics(eg, -mt, clamp_t=True)
        l_schc = lam_theta(0.5 * kin['sin_chi']**2)
        row = {}
        for tag, fn in [
            ('HY0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(kin['t'], b=0.0, M=M_PDG), M=M_PDG)),
            ('CL0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_CLAS12(kin['t'], b=0.0), M=M_PDG)),
            ('LA0', lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_Lat24(kin['t'], b=0.0), M=M_PDG)),
            ('POM', dirac_pomeron),
        ]:
            _, rG, rH, _, _ = compute_sdmes_direct(kin, fn)
            row[tag] = (lam_theta(float(np.real(rG[0][1, 1]))), lam_theta(float(np.real(rH[0][1, 1]))))
        print(f"  {eg:5.2f} {mt:5.2f} {np.degrees(kin['chi']):5.1f} | {l_schc:7.3f} {row['HY0'][0]:9.3f} {row['CL0'][0]:9.3f} {row['LA0'][0]:10.3f} {row['POM'][0]:7.3f} | {row['HY0'][1]:9.3f} {row['CL0'][1]:9.3f} {row['LA0'][1]:10.3f} {row['POM'][1]:7.3f}")

    print("\n  Cross-section-weighted t-integrated <lambda_theta(E_gamma)>:")
    print(f"  {'Eg':>5} | {'HY18b0_G':>8} {'HY18b1_G':>8} {'CL12b0_G':>8} {'Lat24b0_G':>9} {'Pom_G':>7} | {'HY18b0_H':>8} {'CL12b0_H':>8} {'Lat24b0_H':>9} {'Pom_H':>7}")
    xg24, wg24 = np.polynomial.legendre.leggauss(24)
    for Eg in [8.25, 8.50, 8.80, 9.10, 9.40, 9.70, 10.00, 10.30, 10.60]:
        tmin, tmax = t_limits(Eg)
        ts = 0.5 * (tmin - tmax) * xg24 + 0.5 * (tmin + tmax)
        res_t = {}
        for tag, fn_builder in [
            ('HY0', lambda kin: lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(kin['t'], b=0.0, M=M_PDG), M=M_PDG)),
            ('HY1', lambda kin: lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_HY2018(kin['t'], b=1.0, M=M_PDG), M=M_PDG)),
            ('CL0', lambda kin: lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_CLAS12(kin['t'], b=0.0), M=M_PDG)),
            ('LA0', lambda kin: lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_Lat24(kin['t'], b=0.0), M=M_PDG)),
            ('POM', lambda kin: lambda q, k, p, pp, e, x: dirac_pomeron(q, k, p, pp, e, x) / (1.0 - kin['t'] / 1.262**2)**2),
        ]:
            nG = nH = den = 0.0
            for wi, ti in zip(wg24, ts):
                kin = kinematics(Eg, float(ti))
                D, rG, rH, _, _ = compute_sdmes_direct(kin, fn_builder(kin))
                nG += wi * D * float(np.real(rG[0][1, 1]))
                nH += wi * D * float(np.real(rH[0][1, 1]))
                den += wi * D
            res_t[tag] = (lam_theta(nG / den), lam_theta(nH / den))
        print(f"  {Eg:5.2f} | {res_t['HY0'][0]:8.3f} {res_t['HY1'][0]:8.3f} {res_t['CL0'][0]:8.3f} {res_t['LA0'][0]:9.3f} {res_t['POM'][0]:7.3f} | {res_t['HY0'][1]:8.3f} {res_t['CL0'][1]:8.3f} {res_t['LA0'][1]:9.3f} {res_t['POM'][1]:7.3f}")

    # --------------------------------------------------------------------------
    # TEST 9: Lattice-2024 Parameter Uncertainty Propagation (500 MC draws, fixed seed)
    # --------------------------------------------------------------------------
    print("\n[TEST 9] Lattice-QCD-2024 (2310.08484 Table III / SM tab:fitparams) Parameter Uncertainty Bands (HY+Lat24 b=0)")
    rng_lat = np.random.default_rng(2026)
    for Eg, mt in [(8.92, 1.70), (9.65, 1.60), (9.64, 2.72), (10.25, 2.36)]:
        kin = kinematics(Eg, -mt)
        t = -mt
        acc = {k: [] for k in ['r00G', 'lamG', 'r00H', 'lamH', 'Psig', 'fflipH']}
        for _ in range(500):
            Ag0, LA = rng_lat.normal(0.501, 0.027), max(0.3, rng_lat.normal(1.262, 0.018))
            Aq0, LAq = rng_lat.normal(0.510, 0.025), max(0.3, rng_lat.normal(1.477, 0.044))
            Jg0, LJ = rng_lat.normal(0.255, 0.013), max(0.3, rng_lat.normal(1.399, 0.049))
            Jq0, LJq = rng_lat.normal(0.251, 0.021), max(0.3, rng_lat.normal(1.620, 0.130))
            Dg0, LD = rng_lat.normal(-2.57, 0.84), max(0.2, rng_lat.normal(0.538, 0.065))
            Dq0, LDq = rng_lat.normal(-1.30, 0.49), max(0.2, rng_lat.normal(0.810, 0.140))
            Ag, Aq = Ag0 / (1.0 - t / LA**2)**2, Aq0 / (1.0 - t / LAq**2)**2
            Jg, Jq = Jg0 / (1.0 - t / LJ**2)**2, Jq0 / (1.0 - t / LJq**2)**2
            Bg, Bq = 2.0 * Jg - Ag, 2.0 * Jq - Aq
            Cg, Cq = (Dg0 / 4.0) / (1.0 - t / LD**2)**2, (Dq0 / 4.0) / (1.0 - t / LDq**2)**2
            gam_m, g2b = 0.20, -2.20
            Cbar_g = ((1.0 - Ag0) / 4.0) / (1.0 - t / LA**2)**2
            Cbar_q = -Cbar_g
            Gphi = g2b * (
                (Ag - gam_m * Aq) * M_PDG + (Bg - gam_m * Bq) * t / (4.0 * M_PDG)
                - 3.0 * (t / M_PDG) * (Cg - gam_m * Cq) + 4.0 * (Cbar_g - gam_m * Cbar_q) * M_PDG
            )
            gff_s = dict(Ag=Ag, Bg=Bg, Gamma_phi=Gphi)
            _, rG, rH, _, fH = compute_sdmes_direct(
                kin, lambda q, k, p, pp, e, x: dirac_HY(q, k, p, pp, e, x, gff_s, M=M_PDG), verify_direct_H=True
            )
            g, h = s9(rG), s9(rH)
            acc['r00G'].append(g['rho0_00']); acc['lamG'].append(lam_theta(g['rho0_00']))
            acc['r00H'].append(h['rho0_00']); acc['lamH'].append(lam_theta(h['rho0_00']))
            acc['Psig'].append(2.0 * g['rho1_1m1'] - g['rho1_00'])
            acc['fflipH'].append(fH[1] + fH[2])

        def fmt(a):
            q16, q50, q84 = np.percentile(a, [16, 50, 84])
            return f"{q50:+.3f}(+{q84-q50:.3f}/-{q50-q16:.3f})"

        print(f"  Eg={Eg:5.2f}, -t={mt:4.2f}: r00^GJ={fmt(acc['r00G'])}, lam^GJ={fmt(acc['lamG'])}, "
              f"r00^H={fmt(acc['r00H'])}, lam^H={fmt(acc['lamH'])}, Psig={fmt(acc['Psig'])}, f_flip^H={fmt(acc['fflipH'])}")

    print("\nALL 9 VERIFICATION SUITES PASSED WITH EXIT CODE 0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
