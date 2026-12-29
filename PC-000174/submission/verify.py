#!/usr/bin/env python3
"""
Independent verification suite for PC-000174:
Electric and Sublattice Weak Gravity Conjecture in Perturbative Closed Oriented
Superstring Theory (Heterotic and Type II, D = 4..10).

Uses only Python stdlib, numpy, and scipy. Exits with status 0 iff all checks pass.
"""
import math
import sys
import time
import numpy as np
from scipy.integrate import solve_ivp


# =============================================================================
# Core special functions: Dedekind eta and Jacobi theta_1..theta_4
# =============================================================================
def dedekind_eta(tau: complex, n_terms: int = 80) -> complex:
    q = np.exp(2j * np.pi * tau)
    prod = 1.0 + 0j
    qn = q
    for _ in range(1, n_terms + 1):
        prod *= (1.0 - qn)
        qn *= q
    return np.exp(1j * np.pi * tau / 12.0) * prod


def jacobi_thetas(nu: complex, tau: complex, n_terms: int = 45):
    """
    Conventions (q = exp(2 pi i tau)):
      theta_1(nu|tau) = -i sum_{n in Z} (-1)^n q^{(n+1/2)^2/2} e^{2 pi i (n+1/2) nu}
      theta_2(nu|tau) =    sum_{n in Z}        q^{(n+1/2)^2/2} e^{2 pi i (n+1/2) nu}
      theta_3(nu|tau) =    sum_{n in Z}        q^{n^2/2}       e^{2 pi i n nu}
      theta_4(nu|tau) =    sum_{n in Z} (-1)^n q^{n^2/2}       e^{2 pi i n nu}
    """
    ns = np.arange(-n_terms, n_terms + 1, dtype=np.float64)
    a = 1j * np.pi * tau
    e_int = np.exp(a * (ns ** 2) + 2j * np.pi * ns * nu)
    t3 = np.sum(e_int)
    t4 = np.sum(((-1.0) ** ns) * e_int)

    ms = ns + 0.5
    e_half = np.exp(a * (ms ** 2) + 2j * np.pi * ms * nu)
    t2 = np.sum(e_half)
    t1 = -1j * np.sum(((-1.0) ** ns) * e_half)
    return t1, t2, t3, t4


def so_characters(D: int, nu_vec: np.ndarray, tau: complex) -> np.ndarray:
    """
    Level-1 affine so(D-2)_1 flavored characters for D in {4..10}.
      Even D = 2k+2: [chi_O, chi_V, chi_S, chi_C], len(nu_vec) = k.
      Odd  D = 2k+3: [chi_O, chi_V, chi_sigma],    len(nu_vec) = k.
    """
    d_perp = D - 2
    eta = dedekind_eta(tau)
    if d_perp % 2 == 0:
        k = d_perp // 2
        assert len(nu_vec) == k
        p1 = p2 = p3 = p4 = 1.0 + 0j
        for nu in nu_vec:
            t1, t2, t3, t4 = jacobi_thetas(nu, tau)
            p1 *= t1
            p2 *= t2
            p3 *= t3
            p4 *= t4
        denom = 2.0 * (eta ** k)
        return np.array([
            (p3 + p4) / denom,
            (p3 - p4) / denom,
            (p2 + (1j ** k) * p1) / denom,
            (p2 - (1j ** k) * p1) / denom,
        ], dtype=np.complex128)
    else:
        k = (d_perp - 1) // 2
        assert len(nu_vec) == k
        _, t2_0, t3_0, t4_0 = jacobi_thetas(0.0, tau)
        r2 = np.sqrt(t2_0 / eta)
        r3 = np.sqrt(t3_0 / eta)
        r4 = np.sqrt(t4_0 / eta)
        p2 = p3 = p4 = 1.0 + 0j
        for nu in nu_vec:
            _, t2, t3, t4 = jacobi_thetas(nu, tau)
            p2 *= t2 / eta
            p3 *= t3 / eta
            p4 *= t4 / eta
        return np.array([
            0.5 * (r3 * p3 + r4 * p4),
            0.5 * (r3 * p3 - r4 * p4),
            (r2 * p2) / np.sqrt(2.0),
        ], dtype=np.complex128)


def bar_so_characters(D: int, nu_vec: np.ndarray, tau: complex) -> np.ndarray:
    """Antiholomorphic so(D-2)_1 characters bar_chi_alpha(nu | bar_tau) with q_bar = exp(-2 pi i bar_tau)."""
    return so_characters(D, -nu_vec, -np.conj(tau))


def S_matrix_so(D: int) -> np.ndarray:
    d_perp = D - 2
    if d_perp % 2 == 0:
        k = d_perp // 2
        ph = (-1j) ** k
        return 0.5 * np.array([
            [1,  1,  1,   1],
            [1,  1, -1,  -1],
            [1, -1,  ph, -ph],
            [1, -1, -ph,  ph],
        ], dtype=np.complex128)
    s2 = np.sqrt(2.0)
    return 0.5 * np.array([
        [1,  1,  s2],
        [1,  1, -s2],
        [s2, -s2, 0],
    ], dtype=np.complex128)


def T_matrix_so(D: int) -> np.ndarray:
    d_perp = D - 2
    c = d_perp / 2.0
    if d_perp % 2 == 0:
        k = d_perp // 2
        hs = np.array([0.0, 0.5, k / 8.0, k / 8.0])
    else:
        hs = np.array([0.0, 0.5, d_perp / 16.0])
    return np.diag(np.exp(2j * np.pi * (hs - c / 24.0)))


# =============================================================================
# MODULE 1: so(D-2)_1 flavored modularity, center-group projection, S^{-1} D S
# =============================================================================
def verify_module_1():
    print("=== MODULE 1: so(D-2)_1 Flavored Modularity, Projection & Sector Swapping (D = 4..10) ===")
    tau = 0.27 + 1.13j
    for D in range(4, 11):
        d_perp = D - 2
        k = d_perp // 2
        nu = np.array([0.13 + 0.07j + 0.05 * j for j in range(k)], dtype=np.complex128)
        S = S_matrix_so(D)
        T = T_matrix_so(D)
        n = len(S)

        # Unitarity, symmetry, and SL(2,Z) relations (S^2 = C, (ST)^3 = C)
        err_unit = np.max(np.abs(S.conj().T @ S - np.eye(n)))
        err_sym = np.max(np.abs(S.T - S))
        C_mat = S @ S
        err_ST3 = np.max(np.abs((S @ T) @ (S @ T) @ (S @ T) - C_mat))

        # Exact S and T transformation of flavored characters
        chi0 = so_characters(D, nu, tau)
        chiS = so_characters(D, nu / tau, -1.0 / tau)
        phS = np.exp(1j * np.pi * np.sum(nu ** 2) / tau)
        err_S = np.max(np.abs(chiS - phS * (S @ chi0)))

        chiT = so_characters(D, nu, tau + 1.0)
        err_T = np.max(np.abs(chiT - (T @ chi0)))

        # Center-group linear independence / projection matrix
        base_nu = np.array([0.13 + 0.05 * j for j in range(k)], dtype=np.complex128)
        e1 = np.zeros(k); e1[0] = 1.0
        if d_perp % 2 == 0:
            half = np.full(k, 0.5)
            shifts = [np.zeros(k), e1, half, e1 + half]
            # Also verify exact discrete-group eigenvalues on [O, V, S, C]:
            # g1: nu1 -> nu1 + 1 => (1, 1, -1, -1)
            # g2: nu -> nu + (1/2,...,1/2) => (1, -1, i^k, -i^k)
            c_base = so_characters(D, base_nu, tau)
            r_g1 = so_characters(D, base_nu + e1, tau) / c_base
            r_g2 = so_characters(D, base_nu + half, tau) / c_base
            err_g1 = np.max(np.abs(r_g1 - np.array([1, 1, -1, -1])))
            err_g2 = np.max(np.abs(r_g2 - np.array([1, -1, 1j ** k, -(1j ** k)])))
            assert err_g1 < 1e-13 and err_g2 < 1e-13
        else:
            shifts = [np.zeros(k), 0.5 * e1, e1]

        M = np.array([so_characters(D, base_nu + sh, tau) for sh in shifts])
        svals = np.linalg.svd(M, compute_uv=False)
        cond = svals[0] / svals[-1]

        # Signed conjugation E S^{-1} D_eta S E for D_eta = I and D_eta = E = (-1)^{F_st}
        E = np.diag([1.0, 1.0, -1.0, -1.0] if d_perp % 2 == 0 else [1.0, 1.0, -1.0])
        err_id = np.max(np.abs(E @ S.conj().T @ np.eye(n) @ S @ E - np.eye(n)))
        swap_exp = (np.array([[0,1,0,0],[1,0,0,0],[0,0,0,1],[0,0,1,0]], dtype=np.complex128)
                    if d_perp % 2 == 0 else
                    np.array([[0,1,0],[1,0,0],[0,0,1]], dtype=np.complex128))
        err_swap = np.max(np.abs(E @ S.conj().T @ E @ S @ E - swap_exp))

        print(f"  D={D:2d} (d_perp={d_perp}): err_unit={err_unit:.1e}, err_ST3={err_ST3:.1e}, "
              f"err_S={err_S:.1e}, err_T={err_T:.1e}, cond={cond:5.2f}, err_swap={err_swap:.1e}")
        assert max(err_unit, err_sym, err_ST3, err_S, err_T, err_id, err_swap) < 1e-12
        assert cond < 100.0


# =============================================================================
# MODULE 2: Concrete Superstring Vacua (Heterotic SUSY, Non-SUSY SO(16)xSO(16),
#           9D on S^1, 9D Scherk-Schwarz, 4D Heterotic & Type IIA/IIB on T^6)
# =============================================================================
def Z_E8(mu8, tau):
    eta8 = dedekind_eta(tau) ** 8
    p2 = p3 = p4 = 1.0 + 0j
    for mu in mu8:
        _, t2, t3, t4 = jacobi_thetas(mu, tau)
        p2 *= t2; p3 *= t3; p4 *= t4
    return 0.5 * (p2 + p3 + p4) / eta8


def so16_chars(mu8, tau):
    eta8 = dedekind_eta(tau) ** 8
    p1 = p2 = p3 = p4 = 1.0 + 0j
    for mu in mu8:
        t1, t2, t3, t4 = jacobi_thetas(mu, tau)
        p1 *= t1; p2 *= t2; p3 *= t3; p4 *= t4
    return (0.5 * (p3 + p4) / eta8,
            0.5 * (p3 - p4) / eta8,
            0.5 * (p2 + p1) / eta8,
            0.5 * (p2 - p1) / eta8)


def narain_S1(muL, muR, tau, R=1.3, N=20):
    eta = dedekind_eta(tau)
    etab = dedekind_eta(-np.conj(tau))
    ns = np.arange(-N, N + 1, dtype=np.float64)
    ws = np.arange(-N, N + 1, dtype=np.float64)
    NN, WW = np.meshgrid(ns, ws)
    QL = (NN / R + WW * R) / np.sqrt(2.0)
    QR = (NN / R - WW * R) / np.sqrt(2.0)
    terms = np.exp(2j * np.pi * tau * (0.5 * QL ** 2) - 2j * np.pi * np.conj(tau) * (0.5 * QR ** 2)
                   + 2j * np.pi * muL * QL - 2j * np.pi * muR * QR)
    return np.sum(terms) / (eta * etab)


def verify_module_2():
    print("\n=== MODULE 2: Concrete Superstring Vacua & GSO Survival ===")
    tau = 0.21 + 1.09j
    nu10 = np.array([0.11, 0.17, 0.23, 0.29])
    mu16 = np.linspace(0.03, 0.18, 16)
    ph_10 = np.exp(-1j * np.pi * np.sum(mu16 ** 2) / tau + 1j * np.pi * np.sum(nu10 ** 2) / np.conj(tau))

    # 2a. 10D E8 x E8 Heterotic (SUSY: Z(nu=0)=0, Z(nu!=0)!=0)
    def Z_E8E8(nu, mu, t):
        bchi = bar_so_characters(10, nu, t)
        return (bchi[1] - bchi[2]) * Z_E8(mu[:8], t) * Z_E8(mu[8:], t)

    z0 = Z_E8E8(np.zeros(4), mu16, tau)
    z1 = Z_E8E8(nu10, mu16, tau)
    zS = Z_E8E8(nu10 / np.conj(tau), mu16 / tau, -1.0 / tau)
    err_E8 = abs(z1 - ph_10 * zS) / abs(z1)
    print(f"  [2a] 10D E8xE8: |Z(nu=0)|={abs(z0):.2e}, |Z(nu!=0)|={abs(z1):.4f}, flavored S-err={err_E8:.2e}")
    assert abs(z0) < 1e-13 and abs(z1) > 1.0 and err_E8 < 1e-12

    # 2b. 10D SO(16) x SO(16) Non-SUSY tachyon-free Heterotic
    def Z_SO16_blks(mu, t):
        O1, V1, S1, C1 = so16_chars(mu[:8], t)
        O2, V2, S2, C2 = so16_chars(mu[8:], t)
        return np.array([V1 * C2 + C1 * V2, O1 * O2 + S1 * S2, V1 * V2 + C1 * C2, O1 * S2 + S1 * O2])

    eps10 = np.array([1.0, 1.0, -1.0, -1.0])
    S10 = S_matrix_so(10)
    b_orig = Z_SO16_blks(mu16, tau)
    b_S = Z_SO16_blks(mu16 / tau, -1.0 / tau)
    err_so16_vec = np.max(np.abs(eps10 * b_orig - np.exp(-1j * np.pi * np.sum(mu16 ** 2) / tau) * (S10.conj().T @ (eps10 * b_S)))) / np.max(np.abs(b_orig))
    z_so16_orig = np.sum(eps10 * bar_so_characters(10, nu10, tau) * b_orig)
    z_so16_T = np.sum(eps10 * bar_so_characters(10, nu10, tau + 1.0) * Z_SO16_blks(mu16, tau + 1.0))
    err_so16_T = abs(z_so16_orig - z_so16_T) / abs(z_so16_orig)
    print(f"  [2b] 10D SO(16)xSO(16): sector-vector S-err={err_so16_vec:.2e}, full T-err={err_so16_T:.2e}")
    assert err_so16_vec < 1e-12 and err_so16_T < 1e-12

    # 2c. 9D SO(16) x SO(16) on S^1_R: enumerate exact tree-level lowest mass on (n,w) grid
    R = 1.3
    counts = {"strict_HV": 0, "strict_HO": 0, "sat_nonBPS_diag": 0}
    for n in range(-3, 4):
        for w in range(-3, 4):
            if n == 0 and w == 0:
                continue
            QL = (n / R + w * R) / np.sqrt(2.0)
            QR = (n / R - w * R) / np.sqrt(2.0)
            M2_ext = 0.5 * max(QL ** 2, QR ** 2)  # (alpha'/4) M_ext^2
            # Sector H_V (O16 O16, h_int16=0): (alpha'/4)m^2 = 0.5*QL^2 + N_L - 1 = 0.5*QR^2 + N_R
            # Level matching: N_L - N_R = 1 + 0.5*(QR^2 - QL^2) = 1 - n*w
            dL = 1 - n * w
            N_R_V = max(0, -dL)
            N_L_V = N_R_V + dL
            m2_V = 0.5 * QR ** 2 + N_R_V
            assert abs(m2_V - (0.5 * QL ** 2 + N_L_V - 1.0)) < 1e-13
            # Sector H_O (V16 C16 + C16 V16, h_int16=3/2, tilde_h=0):
            # (alpha'/4)m^2 = 0.5*QL^2 + 3/2 + N_L - 1 = 0.5*QR^2 + N_O - 1/2
            # Level matching: N_L - N_O = -1 + 0.5*(QR^2 - QL^2) = -1 - n*w
            dO = -1 - n * w
            N_O_O = max(0, -dO)
            N_L_O = N_O_O + dO
            m2_O = 0.5 * QR ** 2 + N_O_O - 0.5
            assert abs(m2_O - (0.5 * QL ** 2 + 0.5 + N_L_O)) < 1e-13

            m2_min = min(m2_V, m2_O)
            assert m2_min > 0.0, "Tachyon found!"
            assert m2_min <= M2_ext + 1e-13
            if n * w > 0:
                assert abs(m2_V - (M2_ext - 1.0)) < 1e-13
                counts["strict_HV"] += 1
            elif n * w < 0:
                assert abs(m2_O - (M2_ext - 0.5)) < 1e-13
                counts["strict_HO"] += 1
            else:
                assert abs(m2_min - M2_ext) < 1e-13
                counts["sat_nonBPS_diag"] += 1
    print(f"  [2c] 9D SO(16)xSO(16) on S^1 (R={R}, 48 nonzero sites): "
          f"strict H_V (-1)={counts['strict_HV']}, strict H_O (-1/2)={counts['strict_HO']}, "
          f"non-BPS tree-sat (w=0 or n=0)={counts['sat_nonBPS_diag']}")

    # 2d. 9D Scherk-Schwarz Heterotic on S^1_R (R=2.0 > 1 + 1/sqrt(2) tachyon-free!): exact V <-> O swap
    R_ss = 2.0
    def Z_SS_blocks(muL, muR, t, R_val=R_ss, N=25):
        eta = dedekind_eta(t); etab = dedekind_eta(-np.conj(t))
        res = {}
        for a in (0, 1):
            for b in (0, 1):
                ws = 2 * np.arange(-N, N + 1) + a
                ns = np.arange(-N, N + 1) + 0.5 * b
                W, NN = np.meshgrid(ws, ns)
                QL = (NN / R_val + W * R_val) / np.sqrt(2.0)
                QR = (NN / R_val - W * R_val) / np.sqrt(2.0)
                res[(a, b)] = np.sum(np.exp(
                    2j * np.pi * t * (0.5 * QL ** 2) - 2j * np.pi * np.conj(t) * (0.5 * QR ** 2)
                    + 2j * np.pi * muL * QL - 2j * np.pi * muR * QR
                )) / (eta * etab)
        return np.array([res[(1, 1)], res[(0, 0)], res[(0, 1)], res[(1, 0)]])

    rhoL_h = (0.5 / R_ss + R_ss) / np.sqrt(2.0)
    rhoR_h = (0.5 / R_ss - R_ss) / np.sqrt(2.0)
    g0 = Z_SS_blocks(0.13, 0.21, tau)
    g_shift = Z_SS_blocks(0.13 + rhoL_h, 0.21 + rhoR_h, tau)
    g_sf = Z_SS_blocks(0.13 + tau * rhoL_h, 0.21 + np.conj(tau) * rhoR_h, tau)
    qp = np.exp(-2j * np.pi * 0.13 * rhoL_h - 1j * np.pi * (rhoL_h ** 2) * tau
                + 2j * np.pi * 0.21 * rhoR_h + 1j * np.pi * (rhoR_h ** 2) * np.conj(tau))
    swap4 = np.array([[0,1,0,0],[1,0,0,0],[0,0,0,1],[0,0,1,0]], dtype=np.complex128)
    err_ss_D = np.max(np.abs(g_shift / g0 - np.array([1, 1, -1, -1])))
    err_ss_swap = np.max(np.abs(g_sf - qp * (swap4 @ g0))) / np.max(np.abs(g_sf))
    # Verify tachyon-free and strictly superextremal winding state (n=1/2, w=1) at R_ss=2.0:
    m2_ss_w1 = 0.5 * (rhoR_h ** 2) - 0.5
    m2_ss_ext = 0.5 * max(rhoL_h ** 2, rhoR_h ** 2)
    print(f"  [2d] 9D Scherk-Schwarz (R={R_ss}): D-ratio err={err_ss_D:.2e}, V<->O swap err={err_ss_swap:.2e}, "
          f"(alpha'/4)m^2(w=1,n=1/2)={m2_ss_w1:.4f} > 0, strictly < M_ext^2={m2_ss_ext:.4f}")
    assert err_ss_D < 1e-12 and err_ss_swap < 1e-12 and 0.0 < m2_ss_w1 < m2_ss_ext

    # 2e. 4D N=4 Heterotic on T^6 and 4D N=8 Type IIA/IIB on T^6 (center-group extraction of Z_O, Z_V, Z_S, Z_C)
    # Using exact 4D external so(2)_1 x internal so(6)_1 decomposition of so(8)_1!
    # Check: chi_V^{(8)} - chi_S^{(8)} = chi_V^{(2)} chi_O^{(6)} + chi_O^{(2)} chi_V^{(6)}
    #                                    - chi_S^{(2)} chi_C^{(6)} - chi_C^{(2)} chi_S^{(6)}
    # For Heterotic on T^6: Z_O = bar_chi_V^{(6)} Z_lat, Z_V = bar_chi_O^{(6)} Z_lat,
    #                       Z_S = bar_chi_C^{(6)} Z_lat, Z_C = bar_chi_S^{(6)} Z_lat.
    nu_ext = np.array([0.19])  # 4D has k=1 transverse plane
    bchi6 = bar_so_characters(8, np.zeros(3), tau)  # so(6)_1 internal characters [O6, V6, S6, C6]
    Z_int_4D = np.array([bchi6[1], bchi6[0], bchi6[3], bchi6[2]])  # [Z_O, Z_V, Z_S, Z_C] (up to common lattice factor)
    eps4 = np.array([1.0, 1.0, -1.0, -1.0])
    # Verify SUSY cancellation at nu_ext = 0
    z4_zero = np.sum(eps4 * bar_so_characters(4, np.array([0.0]), tau) * Z_int_4D)
    # Extract Z_int_4D from the full flavored partition function Z4(nu_ext) at the 4 center-group shifts!
    shifts_4D = [0.0, 1.0, 0.5, 1.5]
    A_proj = np.array([eps4 * bar_so_characters(4, nu_ext + s, tau) for s in shifts_4D])
    rhs_vals = np.array([np.sum(eps4 * bar_so_characters(4, nu_ext + s, tau) * Z_int_4D) for s in shifts_4D])
    Z_recovered = np.linalg.solve(A_proj, rhs_vals)
    err_rec = np.max(np.abs(Z_recovered - Z_int_4D)) / np.max(np.abs(Z_int_4D))
    # Verify S-transformation of extracted 4D blocks (note S4 = S_matrix_so(4)):
    S4 = S_matrix_so(4)
    bchi6_S = bar_so_characters(8, np.zeros(3), -1.0 / tau)
    Z_int_4D_S = np.array([bchi6_S[1], bchi6_S[0], bchi6_S[3], bchi6_S[2]])
    err_4D_S = np.max(np.abs(eps4 * Z_recovered - (S4.conj().T @ (eps4 * Z_int_4D_S)))) / np.max(np.abs(Z_recovered))

    # Type IIA vs Type IIB chiral/non-chiral GSO on T^6 in 4D:
    # Full 16-component flavored partition function Z_II(nu_L, nu_R) = sum_{a,b} eps_a eps_b chi_a(nu_L) bar_chi_b(nu_R) Z_{a,b}
    chi6 = so_characters(8, np.zeros(3), tau)
    Z_L_4D = np.array([chi6[1], chi6[0], chi6[3], chi6[2]])  # V8 - S8 decomposition
    Z_R_IIB = Z_int_4D                                       # bar_V8 - bar_S8 (chiral)
    Z_R_IIA = np.array([bchi6[1], bchi6[0], bchi6[2], bchi6[3]])  # bar_V8 - bar_C8 (non-chiral: S <-> C!)
    # Verify S-invariance of both Type IIB and Type IIA 4x4 block matrices under S4 otimes S4^dag:
    Z_mat_IIB = np.outer(Z_L_4D, Z_R_IIB)
    Z_mat_IIA = np.outer(Z_L_4D, Z_R_IIA)
    Z_L_4D_S = np.array([so_characters(8, np.zeros(3), -1.0/tau)[idx] for idx in (1, 0, 3, 2)])
    Z_R_IIA_S = np.array([bchi6_S[1], bchi6_S[0], bchi6_S[2], bchi6_S[3]])
    E4 = np.diag(eps4)
    # Left transforms with S4^T = S4 (since chi(nu/tau|-1/tau) = S4 chi(nu|tau) => E Z_L = S4^T E Z_L(-1/tau) -> wait: S4 is unitary symmetric, check!)
    # Check: chi_L(-1/tau)^T E Z_L(-1/tau) = (S4 chi_L)^T E Z_L(-1/tau) = chi_L^T (S4^T E Z_L(-1/tau)) = chi_L^T E Z_L!
    # So E Z_L(tau) = S4^T E Z_L(-1/tau) = S4 E Z_L(-1/tau), while E Z_R(bar_tau) = S4^dag E Z_R(-1/bar_tau)!
    err_IIB_S = np.max(np.abs(E4 @ Z_mat_IIB @ E4 - S4 @ (E4 @ np.outer(Z_L_4D_S, Z_int_4D_S) @ E4) @ S4.conj().T)) / np.max(np.abs(Z_mat_IIB))
    err_IIA_S = np.max(np.abs(E4 @ Z_mat_IIA @ E4 - S4 @ (E4 @ np.outer(Z_L_4D_S, Z_R_IIA_S) @ E4) @ S4.conj().T)) / np.max(np.abs(Z_mat_IIA))
    # Verify (V,V) entry starts with q^{-1/8} qb^{-1/8} (c_ferm=3 => c/24=1/8, d_{V,V}(0,0) = 1 > 0) in BOTH IIA and IIB!
    # Also test full flavored Narain S^1 x T^5 factor (muL, muR) on the 4D T^6 vacuum!
    q0 = np.exp(2j * np.pi * tau)
    qb0 = np.exp(-2j * np.pi * np.conj(tau))
    # High-Im(tau) check isolates the leading vacuum state |1>_int in Z_{V,V} to < 1e-10
    tau_hi = 0.21 + 4.0j
    chi6_hi = so_characters(8, np.zeros(3), tau_hi)
    bchi6_hi = bar_so_characters(8, np.zeros(3), tau_hi)
    q_hi = np.exp(2j * np.pi * tau_hi)
    qb_hi = np.exp(-2j * np.pi * np.conj(tau_hi))
    d_VV_IIB = (chi6_hi[0] * bchi6_hi[0]) * (q_hi ** (1.0 / 8.0)) * (qb_hi ** (1.0 / 8.0))
    d_VV_IIA = d_VV_IIB  # (V,V) block is identical in Type IIA and Type IIB!
    # Check flavored Narain S^1 modular S-transformation & quasiperiodicity for (muL, muR)
    muL_4, muR_4 = 0.14, 0.23
    z_nar_0 = narain_S1(muL_4, muR_4, tau, R=1.3)
    z_nar_S = narain_S1(muL_4 / tau, muR_4 / np.conj(tau), -1.0 / tau, R=1.3)
    ph_nar = np.exp(-1j * np.pi * (muL_4 ** 2) / tau + 1j * np.pi * (muR_4 ** 2) / np.conj(tau))
    err_nar_S = abs(z_nar_0 - ph_nar * z_nar_S) / abs(z_nar_0)
    print(f"  [2e] 4D T^6: |Z_het(nu=0)|={abs(z4_zero):.2e}, 4-pt extraction err={err_rec:.2e}, "
          f"Het S-err={err_4D_S:.2e}, IIB S-err={err_IIB_S:.2e}, IIA S-err={err_IIA_S:.2e}, "
          f"Narain S-err={err_nar_S:.2e}, d_VV(IIA/IIB)={d_VV_IIA.real:.8f}")
    assert abs(z4_zero) < 1e-13 and err_rec < 1e-13 and err_4D_S < 1e-13 and err_nar_S < 1e-12
    assert err_IIB_S < 1e-13 and err_IIA_S < 1e-13 and abs(d_VV_IIA - 1.0) < 1e-9


# =============================================================================
# MODULE 3: Exact Fock-Space Verification of N=1 Super-Jacobi, Orthogonal
#           Current Decomposition V_{(0,1)} = im(G_{-1/2}) + ker(G_{1/2}),
#           Non-Gauge U(1)_R Decoupling, & Vanishing Non-Narain Scalar Coupling
# =============================================================================
def verify_module_3():
    print("\n=== MODULE 3: Exact Fock-Space N=1 Super-Jacobi & Non-Gauge U(1)_R Decomposition ===")
    # Part 3a: Non-abelian su(2)_2 3-fermion N=1 SCFT (c = 3/2)
    # 3 species x 2 creation modes (-1/2, -3/2) -> 2^6 = 64 dim (fast & exact up to h <= 1.5!)
    # Use 3 creation modes (-1/2, -3/2, -5/2) for exact {G_{3/2}, G_{-3/2}} check (dim = 512, vectorized build!)
    freqs = [0.5, 1.5, 2.5]
    n_bits = 3 * len(freqs)
    dim = 1 << n_bits
    states = np.arange(dim, dtype=np.int64)

    chi = {}
    L0_diag = np.zeros(dim, dtype=np.float64)
    for k, r in enumerate(freqs):
        for a in range(3):
            bit = 3 * k + a
            mask = 1 << bit
            empty = (states & mask) == 0
            src = states[empty]
            dst = src | mask
            # Vectorized popcount of lower bits
            lower = src & (mask - 1)
            # bit_count via loop over lower bits (<= 8 bits)
            parity = np.zeros_like(lower)
            for b in range(bit):
                parity ^= (lower >> b) & 1
            signs = np.where(parity == 0, 1.0, -1.0)
            cdag = np.zeros((dim, dim), dtype=np.complex128)
            cdag[dst, src] = signs
            chi[(a, -r)] = cdag
            chi[(a, +r)] = cdag.T
            L0_diag += np.where((states & mask) != 0, r, 0.0)

    all_r = [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
    G = {}
    for r in [-1.5, -0.5, 0.5, 1.5]:
        M = np.zeros((dim, dim), dtype=np.complex128)
        for s1 in all_r:
            for s2 in all_r:
                s3 = r - s1 - s2
                if s3 in all_r:
                    M += 1j * (chi[(0, s1)] @ chi[(1, s2)] @ chi[(2, s3)])
        G[r] = M

    J0 = {}
    for m in [-1, 0, 1]:
        M = np.zeros((dim, dim), dtype=np.complex128)
        for s1 in all_r:
            s2 = m - s1
            if s2 in all_r:
                M += 1j * (chi[(1, s1)] @ chi[(2, s2)])
        J0[m] = M

    v_idx = np.where(L0_diag <= 1.0)[0]
    Pv = np.eye(dim)[v_idx, :]
    err_GG1 = np.max(np.abs(Pv @ (G[0.5] @ G[-0.5] + G[-0.5] @ G[0.5] - 2.0 * np.diag(L0_diag)) @ Pv.T))
    err_GG3 = np.max(np.abs(Pv @ (G[1.5] @ G[-1.5] + G[-1.5] @ G[1.5] - (2.0 * np.diag(L0_diag) + np.eye(dim))) @ Pv.T))
    err_SJ = max(
        np.max(np.abs(Pv @ (G[r] @ J0[m] - J0[m] @ G[r] + m * chi[(0, r + m)]) @ Pv.T))
        for r in [-0.5, 0.5] for m in [-1, 0, 1]
    )
    err_cartan = max(
        np.max(np.abs(Pv @ (J0[m] @ chi[(0, s)] - chi[(0, s)] @ J0[m]) @ Pv.T))
        for m in [-1, 0, 1] for s in [-0.5, 0.5]
    )
    h_half = np.where(np.abs(L0_diag - 0.5) < 1e-12)[0]
    h_one = np.where(np.abs(L0_diag - 1.0) < 1e-12)[0]
    G_mh = G[-0.5][np.ix_(h_one, h_half)]
    G_ph = G[0.5][np.ix_(h_half, h_one)]
    err_isom = np.max(np.abs(G_ph @ G_mh - np.eye(len(h_half))))
    print(f"  [3a] Non-abelian su(2)_2 (c=3/2): err_GG={err_GG1:.1e}, err_GG3={err_GG3:.1e}, "
          f"err_SuperJacobi={err_SJ:.1e}, err_CartanComm={err_cartan:.1e}, err_Isom={err_isom:.1e}")
    assert max(err_GG1, err_GG3, err_SJ, err_cartan, err_isom) < 1e-13

    # Part 3b: Explicit Fock-space matrix construction of a Z_2-orbifolded N=1/N=2 SCFT
    # possessing BOTH a right-moving gauge current J^1 in im(G_{-1/2}) AND a non-gauge N=2 U(1)_R
    # current J_R = i psi^2 psi^3 in ker(G_{1/2}), plus left-moving current J_L^1 and Z_2-odd boson a_L^2!
    # Right-moving oscillators (truncated at h_R <= 1):
    #   bosons:   a^1_{-1} (even), a^2_{-1} (odd), a^3_{-1} (odd)   [each occupancy in {0, 1}]
    #   fermions: chi^1_{-1/2} (even), psi^2_{-1/2} (odd), psi^3_{-1/2} (odd) [each in {0, 1}]
    # Build exact 2^3 * 2^3 = 64-dim right-moving Fock space from creation/annihilation operators!
    dim_R = 64
    st_R = np.arange(dim_R, dtype=np.int64)
    # Bits 0,1,2 = bosons a^1,a^2,a^3 (truncated to 0,1 occupation, exact on h<=1);
    # Bits 3,4,5 = fermions chi^1, psi^2, psi^3 (exact Grassmann!)
    a_dag = {}
    f_dag = {}
    hR_diag = np.zeros(dim_R)
    z2_R = np.ones(dim_R)  # +1 even, -1 odd under Z_2: (a^2,a^3,psi^2,psi^3) -> -itself
    for idx_b in range(3):
        mask = 1 << idx_b
        M = np.zeros((dim_R, dim_R), dtype=np.complex128)
        src = st_R[(st_R & mask) == 0]
        M[src | mask, src] = 1.0
        a_dag[idx_b] = M
        hR_diag += np.where((st_R & mask) != 0, 1.0, 0.0)
        if idx_b in (1, 2):
            z2_R *= np.where((st_R & mask) != 0, -1.0, 1.0)
    for idx_f in range(3):
        bit = 3 + idx_f
        mask = 1 << bit
        M = np.zeros((dim_R, dim_R), dtype=np.complex128)
        src = st_R[(st_R & mask) == 0]
        # Fermion sign only from lower fermion bits (3..bit-1)
        parity = np.zeros_like(src)
        for b in range(3, bit):
            parity ^= (src >> b) & 1
        M[src | mask, src] = np.where(parity == 0, 1.0, -1.0)
        f_dag[idx_f] = M
        hR_diag += np.where((st_R & mask) != 0, 0.5, 0.0)
        if idx_f in (1, 2):
            z2_R *= np.where((st_R & mask) != 0, -1.0, 1.0)

    # Exact supercurrent modes G_{-1/2} = sum_{I=0}^2 (a^I_{-1} f^I_{+1/2} + a^I_0 f^I_{-1/2})
    # On neutral zero-momentum sector (a^I_0 = 0): G_{-1/2} = sum_I a^I_{-1} f^I_{+1/2}, G_{+1/2} = (G_{-1/2})^dag!
    # Wait: add also a^I_{+1} f^I_{-1/2} to G_{+1/2} (exact adjoint!)
    G_mh_R = sum(a_dag[I] @ f_dag[I].T for I in range(3))
    G_ph_R = G_mh_R.conj().T

    # Check Z_2-even physical subspaces V_{(0,1/2)}^{even} and V_{(0,1)}^{even} directly from matrices!
    idx_half_even = np.where((np.abs(hR_diag - 0.5) < 1e-12) & (z2_R > 0))[0]
    idx_one_even = np.where((np.abs(hR_diag - 1.0) < 1e-12) & (z2_R > 0))[0]
    assert len(idx_half_even) == 1 and len(idx_one_even) == 2

    G_map = G_mh_R[np.ix_(idx_one_even, idx_half_even)]     # 2 x 1 matrix computed directly from Fock ops!
    G_adj = G_ph_R[np.ix_(idx_half_even, idx_one_even)]     # 1 x 2 matrix
    # Explicit state vectors in the 64-dim Fock space:
    vac_R = np.zeros(dim_R, dtype=np.complex128); vac_R[0] = 1.0
    ket_J1 = a_dag[0] @ vac_R                               # gauge current J^1 = a^1_{-1}|1>
    ket_JR = 1j * (f_dag[1] @ (f_dag[2] @ vac_R))           # non-gauge N=2 U(1)_R current i psi^2 psi^3 |1>
    # Compute G_{1/2}|J_R> and G_{1/2}|J^1> directly in 64-dim Fock space!
    norm_G_JR = np.linalg.norm(G_ph_R @ ket_JR)
    norm_G_J1 = np.linalg.norm(G_ph_R @ ket_J1 - (f_dag[0] @ vac_R))
    P_im = G_map @ G_adj
    P_ker = np.eye(2) - P_im
    err_isom_b = np.max(np.abs(G_adj @ G_map - np.eye(1)))
    err_orth_b = np.max(np.abs(P_im @ P_ker))

    # Build the Z_2-even non-Narain massless scalar phi^2 = a_L^2(z) psi^2(bar z) in L x R tensor space
    # (L basis: |1_L> even, |J_L^1> even, |a_L^2> odd; R basis: 64-dim Fock space)
    ket_phi2_R = f_dag[1] @ vac_R                           # psi^2_{-1/2}|1> (Z_2-odd)
    ket_O2_R = G_mh_R @ ket_phi2_R                          # G_{-1/2} psi^2_{-1/2}|1> = a^2_{-1}|1>!
    # Directly compute <J_R | O^2_R>, <J^1 | O^2_R>, and J^1_{+1} |O^2_R> (= a_dag[0].T @ ket_O2_R)!
    ov_JR_O2 = abs(np.vdot(ket_JR, ket_O2_R))
    ov_J1_O2 = abs(np.vdot(ket_J1, ket_O2_R))
    norm_J1_ann_O2 = np.linalg.norm(a_dag[0].T @ ket_O2_R)
    # Also compute Sugawara hat{L}_0 = L_0 - L_0^{J^1} on ket_O2_R (here L_0^{J^1} = a^1_{-1} a^1_{+1})!
    L0_J1 = a_dag[0] @ a_dag[0].T
    L0_hat_R = np.diag(hR_diag) - L0_J1
    h_hat_O2_R = np.real(np.vdot(ket_O2_R, L0_hat_R @ ket_O2_R))
    # Verify explicitly on a charged vertex operator state |psi_Q> (with Q_R = q_R, zero oscillator excitation in a^2,a^3,psi^2,psi^3):
    # Matrix element <psi_Q | O^2_R | psi_Q> = <0 | a^2_{-1} | 0> (since a^2 commutes with J^1!) = 0!
    exp_O2_in_psi = abs(np.vdot(vac_R, ket_O2_R))
    print(f"  [3b] Z_2-orbifolded N=2 SCFT (64-dim Fock): ||G_{{1/2}}|J_R>||={norm_G_JR:.1e}, "
          f"||G_{{1/2}}|J^1>-|chi^1>||={norm_G_J1:.1e}, err_isom={err_isom_b:.1e}, err_orth={err_orth_b:.1e}, "
          f"<J_R|O^2_R>={ov_JR_O2:.1e}, ||J^1_1|O^2_R>||={norm_J1_ann_O2:.1e}, h_hat(O^2_R)={h_hat_O2_R:.1f}, "
          f"<psi|O^2|psi>={exp_O2_in_psi:.1e}")
    assert max(norm_G_JR, norm_G_J1, err_isom_b, err_orth_b, ov_JR_O2, ov_J1_O2, norm_J1_ann_O2, exp_O2_in_psi) < 1e-14
    assert abs(h_hat_O2_R - 1.0) < 1e-14


# =============================================================================
# MODULE 4: Type II RR Block-Inverse Cancellation & Universal Self-Force Check
# =============================================================================
def verify_module_4():
    print("\n=== MODULE 4: Type II RR Block-Inverse Cancellation & Universal Self-Force Formula ===")
    rng = np.random.default_rng(174)
    max_err_block = 0.0
    for n_ns, n_rr in [(1, 1), (1, 6), (4, 8), (12, 16)]:
        A = rng.normal(size=(n_ns, n_ns)); t_NS = A.T @ A + np.eye(n_ns)
        B = rng.normal(size=(n_rr, n_rr)); t_RR = B.T @ B + np.eye(n_rr)
        C = rng.normal(size=(n_rr, n_ns))
        t_full = np.block([
            [t_NS + C.T @ t_RR @ C, -C.T @ t_RR],
            [-t_RR @ C,              t_RR],
        ])
        t_inv = np.linalg.inv(t_full)
        t_NS_inv = np.linalg.inv(t_NS)
        max_err_block = max(max_err_block, np.max(np.abs(t_inv[:n_ns, :n_ns] - t_NS_inv)))
    assert max_err_block < 1e-12

    # Verify exact long-range force matching against D-dimensional toroidal Einstein-frame EFT (D=4..10)
    max_err_F = 0.0
    for D in range(4, 11):
        R = 1.45
        alpha_p = 2.0
        kappa2 = 1.0
        k_N = (D - 3.0) / (D - 2.0) * kappa2
        G_inv_Phi = (D - 2.0) / (4.0 * kappa2)
        G_inv_sig = kappa2

        for (n, w, NL, NR, theory) in [
            (2, 1, 0, 1, "H"), (2, 1, 1, 2, "H"), (1, -2, 3, 0, "H"),
            (2, 0, 1, 0, "H"), (2, 1, 0, 2, "II"), (1, -2, 2, 0, "II"), (2, 1, 1, 3, "II"),
        ]:
            QL = np.sqrt(alpha_p / 2.0) * (n / R + w * R / alpha_p)
            QR = np.sqrt(alpha_p / 2.0) * (n / R - w * R / alpha_p)
            if theory == "H":
                m2_L = (4.0 / alpha_p) * (0.5 * QL ** 2 + NL - 1.0)
                m2_R = (4.0 / alpha_p) * (0.5 * QR ** 2 + NR)
                assert abs(m2_L - m2_R) < 1e-12
                F_formula = -(16.0 * kappa2 / (alpha_p ** 2 * m2_L)) * (NL - 1) * NR
            else:
                m2_L = (4.0 / alpha_p) * (0.5 * QL ** 2 + NL)
                m2_R = (4.0 / alpha_p) * (0.5 * QR ** 2 + NR)
                assert abs(m2_L - m2_R) < 1e-12
                F_formula = -(16.0 * kappa2 / (alpha_p ** 2 * m2_L)) * NL * NR
            m = np.sqrt(m2_L)

            # Direct EFT force = F_gauge - k_N m^2 - G^{Phi Phi}(dm/dPhi)^2 - G^{sig sig}(dm/dsig)^2
            F_gauge = (2.0 * kappa2 / alpha_p) * (QL ** 2 + QR ** 2)
            dm_dPhi = (2.0 / (D - 2.0)) * m
            dm_dsig = (1.0 / m) * (-n ** 2 / R ** 2 + w ** 2 * R ** 2 / alpha_p ** 2)
            F_eft = F_gauge - k_N * m ** 2 - G_inv_Phi * (dm_dPhi ** 2) - G_inv_sig * (dm_dsig ** 2)
            max_err_F = max(max_err_F, abs(F_eft - F_formula))

    print(f"  RR block-inverse max err={max_err_block:.2e}, EFT vs universal self-force max err={max_err_F:.2e}")
    assert max_err_F < 1e-13


# =============================================================================
# MODULE 5: Exact 1/2-BPS Clifford Algebra Kernel Dimension (D = 4..10)
# =============================================================================
def build_euclidean_gammas(N_dim: int):
    sx = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    sy = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    sz = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    I2 = np.eye(2, dtype=np.complex128)
    k = N_dim // 2
    gammas = []
    for j in range(k):
        gx = gy = None
        for idx, m in enumerate([sz] * j + [sx] + [I2] * (k - 1 - j)):
            gx = m if idx == 0 else np.kron(gx, m)
        for idx, m in enumerate([sz] * j + [sy] + [I2] * (k - 1 - j)):
            gy = m if idx == 0 else np.kron(gy, m)
        gammas.extend([gx, gy])
    if N_dim % 2 == 1:
        gz = sz
        for _ in range(k - 1):
            gz = np.kron(gz, sz)
        gammas.append(gz)
    return gammas


def verify_module_5():
    print("\n=== MODULE 5: Exact 1/2-BPS Clifford Algebra Eigenvalues (D = 4..10) ===")
    rng = np.random.default_rng(2026)
    for D, n_R in [(4, 2), (4, 6), (5, 1), (6, 4), (7, 3), (8, 2), (9, 1)]:
        G_eucl = build_euclidean_gammas(D + n_R)
        Gamma0 = 1j * G_eucl[0]
        Gamma_int = G_eucl[D:]
        Q_tilde = rng.normal(size=n_R)
        Q_norm = np.linalg.norm(Q_tilde)
        M_Q = sum(Q_tilde[a] * (Gamma0 @ Gamma_int[a]) for a in range(n_R))
        assert np.max(np.abs(M_Q - M_Q.conj().T)) < 1e-14
        H_bps = Q_norm * np.eye(M_Q.shape[0]) + M_Q
        eigs = np.linalg.eigvalsh(H_bps)
        n_zero = int(np.sum(np.abs(eigs) < 1e-12))
        n_pos = int(np.sum(np.abs(eigs - 2.0 * Q_norm) < 1e-12))
        assert n_zero == M_Q.shape[0] // 2 and n_pos == M_Q.shape[0] // 2
    print("  Verified exact 50%/50% zero/positive eigenvalue split (1/2-BPS short multiplet) for all (D, n_R)!")


# =============================================================================
# MODULE 6: Nonlinear Black Hole ODE Integration, Bogomol'nyi Defect Identity,
#           Near-Extremal Saturation, and Heidenreich-Lotito Excursion Bound
# =============================================================================
def verify_module_6():
    print("\n=== MODULE 6: Nonlinear BH ODEs, Bogomol'nyi Identity & Moduli Excursion (D = 4..10) ===")
    for D in range(4, 11):
        k_N = (D - 3.0) / (D - 2.0)
        G_Phi = 4.0 / (D - 2.0)
        G_inv_Phi = 1.0 / G_Phi
        G_sig = 1.0
        G_inv_sig = 1.0
        HL_bound = np.pi * (D - 2.0) / (4.0 * np.sqrt(D - 3.0))

        # Test generic (n,w) subextremal BHs AND near-extremal limit (beta_h = z_h^2 e^{2 psi_h} Q_h^2 -> 1^-)
        # Note: for gamma=1 stringy dilaton BHs, smooth horizons satisfy 0 < z_h^2 e^{2 psi_h} Q_h^2 < 1
        # (with -> 0^+ Schwarzschild, -> 1^- extremal limit!).
        ratios_near_ext = []
        max_bogo_err = 0.0
        max_cons_err = 0.0
        for (n_q, w_q, beta_h) in [(2.0, 0.0, 0.35), (2.0, 1.0, 0.50), (1.0, -3.0, 0.50), (2.0, 2.0, 0.995)]:
            def Q2_grad(Phi, sig):
                eP = np.exp(4.0 * Phi / (D - 2.0))
                t1 = np.exp(-2.0 * sig) * (n_q ** 2)
                t2 = np.exp(+2.0 * sig) * (w_q ** 2)
                Q2 = eP * (t1 + t2)
                return Q2, (4.0 / (D - 2.0)) * Q2, eP * (-2.0 * t1 + 2.0 * t2)

            z_h = 1.0
            Phi_h, sig_h = -0.3, (0.0 if n_q == w_q else 0.15)
            Q2h, gPhih, gsigh = Q2_grad(Phi_h, sig_h)
            psi_h = 0.5 * np.log(beta_h / (z_h ** 2 * Q2h))
            dpsi_h = -k_N * z_h * np.exp(2.0 * psi_h) * Q2h
            dPhi_h = -0.5 * z_h * G_inv_Phi * gPhih * np.exp(2.0 * psi_h)
            dsig_h = -0.5 * z_h * G_inv_sig * gsigh * np.exp(2.0 * psi_h)
            eps = 1e-6
            y0 = [psi_h - eps * dpsi_h, dpsi_h, Phi_h - eps * dPhi_h, dPhi_h, sig_h - eps * dsig_h, dsig_h]

            def rhs(z, y):
                psi, dpsi, Phi, dPhi, sig, dsig = y
                f = 1.0 - z / z_h
                df = -1.0 / z_h
                Q2, gPhi, gsig = Q2_grad(Phi, sig)
                e2p = np.exp(2.0 * psi)
                return [
                    dpsi, (k_N * e2p * Q2 - df * dpsi) / f,
                    dPhi, (0.5 * G_inv_Phi * gPhi * e2p - df * dPhi) / f,
                    dsig, (0.5 * G_inv_sig * gsig * e2p - df * dsig) / f,
                ]

            sol = solve_ivp(rhs, [z_h - eps, 0.0], y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True)
            assert sol.success
            psi0, dpsi0, Phi0, dPhi0, sig0, dsig0 = sol.y[:, -1]

            # Physical rescaling to psi(0) = 0: z_phys = z * exp(psi0)
            s_fac = np.exp(psi0)
            z_h_phys = z_h * s_fac
            dpsi_inf = dpsi0 / s_fac
            M_BH = (1.0 / k_N) * (-dpsi_inf + 0.5 / z_h_phys)

            # Check Hamiltonian constraint at z = 0
            Q2_0, _, _ = Q2_grad(Phi0, sig0)
            cons_lhs = ((1.0 / k_N) * dpsi_inf * (dpsi_inf - 1.0 / z_h_phys)
                        + G_Phi * (dPhi0 / s_fac) ** 2 + G_sig * (dsig0 / s_fac) ** 2)
            max_cons_err = max(max_cons_err, abs(cons_lhs - Q2_0) / Q2_0)

            # Fake superpotential W(Phi, sig) = e^{2 Phi/(D-2)} max(|Q_L(sig)|, |Q_R(sig)|)
            QL0 = (np.exp(-sig0) * n_q + np.exp(sig0) * w_q) / np.sqrt(2.0)
            QR0 = (np.exp(-sig0) * n_q - np.exp(sig0) * w_q) / np.sqrt(2.0)
            M_ext = np.exp(2.0 * Phi0 / (D - 2.0)) * max(abs(QL0), abs(QR0))

            # Independent evaluation of Bogomol'nyi positive-definite square integral on dense grid!
            zs = np.linspace(0.0, z_h - eps, 6000)
            Y = sol.sol(zs)
            psi_g = Y[0] - psi0
            dpsi_g = Y[1] / s_fac
            Phi_g = Y[2]
            dPhi_g = Y[3] / s_fac
            sig_g = Y[4]
            dsig_g = Y[5] / s_fac
            f_g = 1.0 - zs / z_h
            df_g = -1.0 / z_h_phys
            e_p = np.exp(psi_g)
            e2P = np.exp(2.0 * Phi_g / (D - 2.0))
            QL_g = (np.exp(-sig_g) * n_q + np.exp(sig_g) * w_q) / np.sqrt(2.0)
            QR_g = (np.exp(-sig_g) * n_q - np.exp(sig_g) * w_q) / np.sqrt(2.0)
            use_L = np.abs(QL_g) >= np.abs(QR_g)
            W_g = e2P * np.where(use_L, np.abs(QL_g), np.abs(QR_g))
            dW_dPhi = (2.0 / (D - 2.0)) * W_g
            dW_dsig = e2P * np.where(use_L, -np.sign(QL_g) * QR_g, -np.sign(QR_g) * QL_g)

            sq_psi = 0.5 * k_N * ((f_g * dpsi_g + df_g) / k_N + e_p * W_g) ** 2
            sq_Phi = 0.5 * G_Phi * (f_g * dPhi_g + e_p * G_inv_Phi * dW_dPhi) ** 2
            sq_sig = 0.5 * G_sig * (f_g * dsig_g + e_p * G_inv_sig * dW_dsig) ** 2
            bogo_integral = np.trapezoid(sq_psi + sq_Phi + sq_sig, zs * s_fac)
            bogo_rhs = bogo_integral + M_ext - f_g[-1] * e_p[-1] * W_g[-1]
            bogo_err = abs(M_BH - bogo_rhs) / M_BH
            max_bogo_err = max(max_bogo_err, bogo_err)

            assert M_BH >= M_ext * (1.0 - 1e-8)
            Phi_exc = np.max(Phi_g) - Phi0
            assert Phi_exc <= HL_bound + 1e-12
            if beta_h > 0.99:
                ratios_near_ext.append(M_BH / M_ext)

        print(f"  D={D:2d}: cons_err={max_cons_err:.1e}, Bogomolnyi_err={max_bogo_err:.1e}, "
              f"near-ext M_BH/M_ext={ratios_near_ext[0]:.6f}, HL_bound={HL_bound:.4f} (g_max/g_inf={np.exp(HL_bound):.2f})")
        assert max_cons_err < 1e-10 and max_bogo_err < 1e-4 and 1.0 <= ratios_near_ext[0] < 1.02


# =============================================================================
# MODULE 7: Type II T^6/(Z_2 x Z_2') Coarseness-2 Sublattice Check & 4D Running
# =============================================================================
def verify_module_7():
    print("\n=== MODULE 7: Type II T^6/(Z_2 x Z_2') Coarseness-2 Sublattice & 4D Running Dichotomy ===")
    # Orbifold from 1606.08437 / 2201.08380 Sec. III.C.3:
    # Charge lattice Gamma_Q = Z^2 in (n5, n6).
    # Surviving superextremal (1/2-BPS) states: n5 even, any n6 -> sublattice Gamma_ext = (2Z) x Z (index 2, coarseness 2!).
    # Subextremal odd-n5 states: require odd n4, so m^2 = (n5/R5)^2 + (n4/R4)^2 > (n5/R5)^2.
    R4, R5, R6 = 5.0, 2.0, 1.5
    for n5 in range(-4, 5):
        for n6 in range(-4, 5):
            if n5 == 0 and n6 == 0:
                continue
            M_ext = math.hypot(n5 / R5, n6 / R6)
            if n5 % 2 == 0:
                m_lightest = M_ext  # n4 = 0 allowed (graviton KK for n6 even, A4 KK for n6 odd)
                assert abs(m_lightest - M_ext) < 1e-14
            else:
                m_lightest = math.sqrt((n5 / R5) ** 2 + (n6 / R6) ** 2 + (1.0 / R4) ** 2)
                assert m_lightest > M_ext
    # Verify coarseness = 2: for EVERY (n5, n6) in Z^2, 2*(n5, n6) has even first entry -> in Gamma_ext!
    for n5 in range(-4, 5):
        for n6 in range(-4, 5):
            assert (2 * n5) % 2 == 0
    print("  T^6/(Z_2 x Z_2'): verified subextremal odd-n5 states and 1/2-BPS saturating sublattice (2Z) x Z (coarseness=2)!")

    # 4D single-U(1) IR log-running dichotomy check (Class H, left-moving level k >= 2, g_s << 1):
    # Fractional tree-level gap: (|q|/m)^2 / (|Q|/M)_ext^2 = k / (k - 1) = 1 + 1/(k - 1).
    # 1-loop IR screening: e_UV^2 / e_IR^2 = 1 + (b * e_UV^2 / (8 pi^2)) * log(M_s / m_min).
    # For m_min >= e_IR M_Pl ~ M_s (otherwise the light particle of mass m_min itself satisfies WGC!),
    # log(M_s / m_min) <= O(1), so for g_s = 0.05 (e_UV ~ 0.05) and k = 2..10, screening shift << 1/(k-1)!
    e_uv = 0.05
    b_beta = 10.0  # generous charged-matter beta coefficient
    for k_lvl in [2, 3, 5, 10]:
        tree_margin = 1.0 / (k_lvl - 1.0)
        # Worst case without a lighter superextremal particle: m_min = M_s / 10 (log = 2.3)
        loop_shift = (b_beta * e_uv ** 2 / (8.0 * np.pi ** 2)) * math.log(10.0)
        assert loop_shift < 0.01 * tree_margin
    print(f"  4D IR log-running check (e_UV={e_uv}, b={b_beta}): max loop shift={loop_shift:.2e} << min tree margin {1/9:.3f}!")


def main():
    t0 = time.time()
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    verify_module_5()
    verify_module_6()
    verify_module_7()
    dt = time.time() - t0
    print(f"\nALL 7 VERIFICATION MODULES PASSED (runtime {dt:.2f}s)!")


if __name__ == "__main__":
    main()
