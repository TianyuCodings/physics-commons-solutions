#!/usr/bin/env python3
"""
Verification script for PC-005837 (PC-5837):
Existence and uniqueness for the semiclassical Einstein-Klein-Gordon Cauchy problem.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Verifies all symbolic identities, numerical bounds, curvature checks, Segre
classification, zero-symmetry Killing-vector absence, and closed-FLRW
non-uniqueness examples in SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import brentq


# =============================================================================
# Core 4D Differential Geometry Utilities (Wald / MTW, signature (-,+,+,+))
#   R^a_{bcd} = d_c Gamma^a_{bd} - d_d Gamma^a_{bc} + Gamma^a_{ce} Gamma^e_{bd} - Gamma^a_{de} Gamma^e_{bc}
#   R_{bd}    = R^a_{bad}
#   I_{ab}    = 2 nabla_a nabla_b R - 2 g_{ab} Box R - 2 R R_{ab} + (1/2) g_{ab} R^2
#   J_{ab}    = nabla_a nabla_b R - (1/2) g_{ab} Box R - Box R_{ab} + (1/2) g_{ab} R_{cd}R^{cd} - 2 R^{cd} R_{cadb}
#   B_{ab}    = 2 J_{ab} - (2/3) I_{ab}
#   H^{(3)}_{ab} = R_a^c R_{cb} - (2/3) R R_{ab} - (1/2)(R_{cd}R^{cd}) g_{ab} + (1/4) R^2 g_{ab}
# =============================================================================

ETA = np.diag([-1.0, 1.0, 1.0, 1.0])


def geom_from_g_dg_d2g(g, dg, d2g):
    """Exact ginv, Gamma, dGamma, Riem^a_{bcd}, Ric_{bd}, R from g, dg, d2g."""
    ginv = np.linalg.inv(g)
    dginv = -np.einsum("ae,cef,fb->cab", ginv, dg, ginv)
    # T[d, b, c] = d_b g_{dc} + d_c g_{db} - d_d g_{bc}
    T = np.transpose(dg, (1, 0, 2)) + np.transpose(dg, (1, 2, 0)) - dg
    G = 0.5 * np.einsum("ad,dbc->abc", ginv, T)
    dT = (
        np.transpose(d2g, (0, 2, 1, 3))
        + np.transpose(d2g, (0, 2, 3, 1))
        - np.transpose(d2g, (0, 1, 2, 3))
    )
    dG = 0.5 * (
        np.einsum("ead,dbc->eabc", dginv, T) + np.einsum("ad,edbc->eabc", ginv, dT)
    )
    Riem = (
        np.transpose(dG, (1, 2, 0, 3))
        - np.transpose(dG, (1, 2, 3, 0))
        + np.einsum("ace,ebd->abcd", G, G)
        - np.einsum("ade,ebc->abcd", G, G)
    )
    Ric = np.einsum("abac->bc", Riem)
    Rsc = float(np.einsum("ab,ab->", ginv, Ric))
    return ginv, G, dG, Riem, Ric, Rsc


def geom_fd_4th(g_fn, X, d=2e-4):
    """Independent 4th-order central finite-difference evaluation of g, Gamma, Ric, R, G, H^{(3)}."""
    g = g_fn(X)
    dg = np.zeros((4, 4, 4))
    d2g = np.zeros((4, 4, 4, 4))
    for c in range(4):
        ec = np.zeros(4)
        ec[c] = d
        gp1 = g_fn(X + ec)
        gm1 = g_fn(X - ec)
        gp2 = g_fn(X + 2 * ec)
        gm2 = g_fn(X - 2 * ec)
        dg[c] = (-gp2 + 8 * gp1 - 8 * gm1 + gm2) / (12 * d)
        d2g[c, c] = (-gp2 + 16 * gp1 - 30 * g + 16 * gm1 - gm2) / (12 * d**2)
    for c in range(4):
        for e in range(c + 1, 4):
            def mix(h):
                hc = np.zeros(4); hc[c] = h
                he = np.zeros(4); he[e] = h
                return (g_fn(X + hc + he) - g_fn(X + hc - he) - g_fn(X - hc + he) + g_fn(X - hc - he)) / (4 * h**2)
            val = (4 * mix(d) - mix(2 * d)) / 3.0
            d2g[c, e] = d2g[e, c] = val
    ginv, G, dG, Riem, Ric, Rsc = geom_from_g_dg_d2g(g, dg, d2g)
    G_ab = Ric - 0.5 * Rsc * g
    Ric_up = np.einsum("ac,bd,cd->ab", ginv, ginv, Ric)
    Ric2 = float(np.einsum("ab,ab->", Ric_up, Ric))
    R_ac_Rcb = np.einsum("ac,cd,db->ab", Ric, ginv, Ric)
    H3 = R_ac_Rcb - (2.0 / 3.0) * Rsc * Ric - 0.5 * Ric2 * g + 0.25 * (Rsc**2) * g
    return g, ginv, G, Riem, Ric, Rsc, G_ab, H3


def fourth_order_tensors_from_exact_geom(geom_fn, X, d=2e-3):
    """Compute ddR, BoxR, BoxRic, I_ab, J_ab, B_ab, V2_ab, tilde_V1 from exact geom_fn(Y)."""
    g, ginv, G, dG, Riem, Ric, Rsc = geom_fn(X)

    def get_RR(Y):
        _, _, _, _, _, ri, rs = geom_fn(Y)
        return ri, rs

    dR = np.zeros(4)
    d2R = np.zeros((4, 4))
    dRic = np.zeros((4, 4, 4))
    d2Ric = np.zeros((4, 4, 4, 4))
    for a in range(4):
        ea = np.zeros(4); ea[a] = d
        Rp1, Rsp1 = get_RR(X + ea)
        Rm1, Rsm1 = get_RR(X - ea)
        Rp2, Rsp2 = get_RR(X + 2 * ea)
        Rm2, Rsm2 = get_RR(X - 2 * ea)
        dR[a] = (-Rsp2 + 8 * Rsp1 - 8 * Rsm1 + Rsm2) / (12 * d)
        dRic[a] = (-Rp2 + 8 * Rp1 - 8 * Rm1 + Rm2) / (12 * d)
        d2R[a, a] = (-Rsp2 + 16 * Rsp1 - 30 * Rsc + 16 * Rsm1 - Rsm2) / (12 * d**2)
        d2Ric[a, a] = (-Rp2 + 16 * Rp1 - 30 * Ric + 16 * Rm1 - Rm2) / (12 * d**2)
    for a in range(4):
        for b in range(a + 1, 4):
            def mix(h):
                ha = np.zeros(4); ha[a] = h
                hb = np.zeros(4); hb[b] = h
                Rpp, Rspp = get_RR(X + ha + hb)
                Rpm, Rspm = get_RR(X + ha - hb)
                Rmp, Rsmp = get_RR(X - ha + hb)
                Rmm, Rsmm = get_RR(X - ha - hb)
                return (
                    (Rpp - Rpm - Rmp + Rmm) / (4 * h**2),
                    (Rspp - Rspm - Rsmp + Rsmm) / (4 * h**2),
                )
            vRic1, vR1 = mix(d)
            vRic2, vR2 = mix(2 * d)
            d2R[a, b] = d2R[b, a] = (4 * vR1 - vR2) / 3.0
            d2Ric[a, b] = d2Ric[b, a] = (4 * vRic1 - vRic2) / 3.0

    ddR = d2R - np.einsum("cab,c->ab", G, dR)
    BoxR = float(np.einsum("ab,ab->", ginv, ddR))

    nRic = dRic - np.einsum("eca,eb->cab", G, Ric) - np.einsum("ecb,ae->cab", G, Ric)
    dnRic = (
        d2Ric
        - np.einsum("deca,eb->dcab", dG, Ric)
        - np.einsum("eca,deb->dcab", G, dRic)
        - np.einsum("decb,ae->dcab", dG, Ric)
        - np.einsum("ecb,dae->dcab", G, dRic)
    )
    nnRic = (
        dnRic
        - np.einsum("edc,eab->dcab", G, nRic)
        - np.einsum("eda,ceb->dcab", G, nRic)
        - np.einsum("edb,cae->dcab", G, nRic)
    )
    BoxRic = np.einsum("dc,dcab->ab", ginv, nnRic)

    Riem_down = np.einsum("ae,ebcd->abcd", g, Riem)
    Riem_up = np.einsum("ae,bf,cg,dh,efgh->abcd", ginv, ginv, ginv, ginv, Riem_down)
    Ric_up = np.einsum("ac,bd,cd->ab", ginv, ginv, Ric)
    Ric2 = float(np.einsum("ab,ab->", Ric_up, Ric))
    Riem2 = float(np.einsum("abcd,abcd->", Riem_up, Riem_down))
    RcdRcadb = np.einsum("cd,cadb->ab", Ric_up, Riem_down)
    R_cdea_cdeb = np.einsum("cdef,fa,cdeb->ab", Riem_up, g, Riem_down)
    # Wait: R^{cde}_a R_{cdeb} = R^{cdef} g_{fa} R_{cdeb} = R^{cde}_a R_{cdeb}: check index ordering!
    # R^{cde}_a = g^{cm} g^{dn} g^{ep} R_{mnpa}, so R^{cde}_a R_{cdeb} = Riem_up[c,d,e,f] * g[f,a] * Riem_down[c,d,e,b]
    # Let's contract directly with ginv:
    R_cdea_cdeb = np.einsum("cm,dn,ep,mnpa,cdeb->ab", ginv, ginv, ginv, Riem_down, Riem_down)
    R_ac_Rcb = np.einsum("ac,cd,db->ab", Ric, ginv, Ric)

    I_ab = 2 * ddR - 2 * g * BoxR - 2 * Rsc * Ric + 0.5 * g * (Rsc**2)
    J_ab = ddR - 0.5 * g * BoxR - BoxRic + 0.5 * g * Ric2 - 2 * RcdRcadb
    B_ab = 2 * J_ab - (2.0 / 3.0) * I_ab

    return {
        "g": g, "ginv": ginv, "G": G, "Riem_down": Riem_down, "Ric": Ric, "Rsc": Rsc,
        "ddR": ddR, "BoxR": BoxR, "BoxRic": BoxRic,
        "Ric2": Ric2, "Riem2": Riem2, "RcdRcadb": RcdRcadb,
        "R_cdea_cdeb": R_cdea_cdeb, "R_ac_Rcb": R_ac_Rcb,
        "I_ab": I_ab, "J_ab": J_ab, "B_ab": B_ab,
    }


def decanini_folacci_V2_and_V1(T, xi, m):
    """Exact Decanini-Folacci (2008) / JKMS (2406.01498 eqs. VTaylor02, VTaylor10) formulas."""
    g = T["g"]; Ric = T["Ric"]; Rsc = T["Rsc"]
    ddR = T["ddR"]; BoxR = T["BoxR"]; BoxRic = T["BoxRic"]
    dxi = xi - 1.0 / 6.0
    V2_ab = (
        (1.0 / 6.0) * (xi - 3.0 / 20.0) * ddR
        - (1.0 / 120.0) * BoxRic
        - (1.0 / 180.0) * T["R_cdea_cdeb"]
        - (1.0 / 180.0) * T["RcdRcadb"]
        + (1.0 / 90.0) * T["R_ac_Rcb"]
        + (1.0 / 12.0) * dxi * Rsc * Ric
        + (1.0 / 12.0) * (m**2) * Ric
    )
    V1 = (
        -(1.0 / 24.0) * (xi - 1.0 / 5.0) * BoxR
        + (1.0 / 720.0) * T["Riem2"]
        - (1.0 / 720.0) * T["Ric2"]
        + (1.0 / 8.0) * (dxi**2) * (Rsc**2)
        + (1.0 / 4.0) * dxi * (m**2) * Rsc
        + (1.0 / 8.0) * (m**4)
    )
    return V2_ab, V1


# =============================================================================
# CHECK 1: 4D Lovelock Identity & Exact Hadamard-to-Bach Tensor Identity
# =============================================================================
def check_1_lovelock_and_bach_identity():
    print("\n[CHECK 1] 4D Lovelock Identity & Exact [V_{2ab} + tilde_V1 g_{ab}] Identity")
    rng = np.random.default_rng(2026)

    def sym4():
        M = rng.normal(size=(4, 4))
        return 0.5 * (M + M.T)

    # Generic zero-symmetry degree-4 polynomial 4D Lorentzian metric around X=0
    g0 = ETA + 0.1 * sym4()
    g1 = np.array([0.08 * sym4() for _ in range(4)])
    g2 = np.zeros((4, 4, 4, 4))
    for a in range(4):
        for b in range(a, 4):
            S = 0.06 * sym4()
            g2[a, b] = g2[b, a] = S
    g3 = np.zeros((4, 4, 4, 4, 4))
    for a in range(4):
        for b in range(a, 4):
            for c in range(b, 4):
                S = 0.05 * sym4()
                for perm in {(a, b, c), (a, c, b), (b, a, c), (b, c, a), (c, a, b), (c, b, a)}:
                    g3[perm] = S
    g4 = np.zeros((4, 4, 4, 4, 4, 4))
    for a in range(4):
        for b in range(a, 4):
            for c in range(b, 4):
                for d_idx in range(c, 4):
                    S = 0.04 * sym4()
                    # Symmetrize over first 4 indices
                    import itertools
                    for perm in set(itertools.permutations((a, b, c, d_idx))):
                        g4[perm] = S

    def exact_poly_geom(X):
        g = (
            g0
            + np.einsum("a,aij->ij", X, g1)
            + 0.5 * np.einsum("a,b,abij->ij", X, X, g2)
            + (1.0 / 6.0) * np.einsum("a,b,c,abcij->ij", X, X, X, g3)
            + (1.0 / 24.0) * np.einsum("a,b,c,d,abcdij->ij", X, X, X, X, g4)
        )
        dg = (
            g1
            + np.einsum("b,abij->aij", X, g2)
            + 0.5 * np.einsum("b,c,abcij->aij", X, X, g3)
            + (1.0 / 6.0) * np.einsum("b,c,d,abcdij->aij", X, X, X, g4)
        )
        d2g = (
            g2
            + np.einsum("c,abcij->abij", X, g3)
            + 0.5 * np.einsum("c,d,abcdij->abij", X, X, g4)
        )
        ginv, G, dG, Riem, Ric, Rsc = geom_from_g_dg_d2g(g, dg, d2g)
        return g, ginv, G, dG, Riem, Ric, Rsc

    X0 = np.array([0.05, -0.03, 0.04, -0.02])
    T = fourth_order_tensors_from_exact_geom(exact_poly_geom, X0, d=2e-3)

    # 1a. Verify 4D Lovelock/Gauss-Bonnet identity:
    # R^{cde}_a R_{cdeb} - 2 R^{cd} R_{cadb} - 2 R^c_a R_{cb} + R R_{ab} = (1/4) g_{ab} (R_{cdef}^2 - 4 R_{cd}^2 + R^2)
    lhs_lov = T["R_cdea_cdeb"] - 2 * T["RcdRcadb"] - 2 * T["R_ac_Rcb"] + T["Rsc"] * T["Ric"]
    rhs_lov = 0.25 * T["g"] * (T["Riem2"] - 4 * T["Ric2"] + T["Rsc"]**2)
    err_lov = float(np.max(np.abs(lhs_lov - rhs_lov)))

    # 1b. Verify traces of I_{ab}, J_{ab}, B_{ab}
    tr_I = float(np.einsum("ab,ab->", T["ginv"], T["I_ab"]))
    tr_J = float(np.einsum("ab,ab->", T["ginv"], T["J_ab"]))
    tr_B = float(np.einsum("ab,ab->", T["ginv"], T["B_ab"]))
    err_trI = abs(tr_I - (-6.0 * T["BoxR"]))
    err_trJ = abs(tr_J - (-2.0 * T["BoxR"]))
    err_trB = abs(tr_B)

    # 1c. Verify exact Hadamard-to-Bach identity at m=0, xi=1/6
    V2_conf, V1_conf = decanini_folacci_V2_and_V1(T, xi=1.0 / 6.0, m=0.0)
    S_conf = V2_conf + V1_conf * T["g"]
    err_conf = float(np.max(np.abs(S_conf - (1.0 / 240.0) * T["B_ab"])))

    # 1d. Verify general-(m, xi) identity
    max_err_gen = 0.0
    for (m_val, xi_val) in [(0.0, 1.0 / 6.0), (0.7, 0.0), (1.3, 0.5), (0.5, -0.3)]:
        V2_ab, V1 = decanini_folacci_V2_and_V1(T, xi=xi_val, m=m_val)
        S_direct = V2_ab + V1 * T["g"]
        dxi = xi_val - 1.0 / 6.0
        S_formula = (
            (1.0 / 240.0) * T["B_ab"]
            + (dxi / 6.0) * T["ddR"]
            - (dxi / 24.0) * T["g"] * T["BoxR"]
            + (dxi / 12.0) * T["Rsc"] * T["Ric"]
            + (dxi**2 / 8.0) * (T["Rsc"]**2) * T["g"]
            + (m_val**2 / 12.0) * T["Ric"]
            + (dxi / 4.0) * (m_val**2) * T["Rsc"] * T["g"]
            + (m_val**4 / 8.0) * T["g"]
        )
        max_err_gen = max(max_err_gen, float(np.max(np.abs(S_direct - S_formula))))

    print(f"  4D Lovelock identity max error            : {err_lov:.3e}")
    print(f"  Trace errors |tr(I)+6BoxR|, |tr(J)+2BoxR|, |tr(B)|: {err_trI:.3e}, {err_trJ:.3e}, {err_trB:.3e}")
    print(f"  [V2 + tilde_V1 g]_(m=0,xi=1/6) == B/240   : {err_conf:.3e}")
    print(f"  General (m, xi) formula max error         : {max_err_gen:.3e}")

    assert err_lov < 1e-14
    assert err_trI < 1e-12 and err_trJ < 1e-9 and err_trB < 1e-9
    assert err_conf < 1e-14
    assert max_err_gen < 1e-14
    print("  -> PASS")


# =============================================================================
# CHECK 2: Gaussian-Normal Jet Extraction Operators L_xi and M_xi (Orders 4 & 5)
# =============================================================================
def check_2_jet_extraction_operators():
    print("\n[CHECK 2] Gaussian-Normal Jet Extraction Operators L_xi & M_xi (Orders 4 & 5)")
    rng = np.random.default_rng(42)

    def sym3():
        M = rng.normal(size=(3, 3))
        return 0.5 * (M + M.T)

    h0 = np.eye(3) + 0.15 * sym3()
    h0_inv = np.linalg.inv(h0)
    h0_grad = np.array([0.10 * sym3() for _ in range(3)])
    h0_hess = np.zeros((3, 3, 3, 3))
    for a in range(3):
        for b in range(a, 3):
            S = 0.08 * sym3()
            h0_hess[a, b] = h0_hess[b, a] = S
    h1 = 0.20 * sym3()
    h1_grad = np.array([0.08 * sym3() for _ in range(3)])
    h2 = 0.20 * sym3()
    h3 = 0.20 * sym3()
    h4_0 = 0.20 * sym3()
    h5_0 = 0.20 * sym3()
    dh = sym3()

    def make_gnc_geom_fn(h4, h5):
        def fn(X):
            t = X[0]; x = X[1:]
            g = np.zeros((4, 4)); g[0, 0] = -1.0
            g[1:, 1:] = (
                h0
                + np.einsum("k,kij->ij", x, h0_grad)
                + 0.5 * np.einsum("k,l,klij->ij", x, x, h0_hess)
                + t * (h1 + np.einsum("k,kij->ij", x, h1_grad))
                + 0.5 * (t**2) * h2
                + (t**3 / 6.0) * h3
                + (t**4 / 24.0) * h4
                + (t**5 / 120.0) * h5
            )
            dg = np.zeros((4, 4, 4))
            dg[0, 1:, 1:] = (
                h1 + np.einsum("k,kij->ij", x, h1_grad)
                + t * h2 + 0.5 * (t**2) * h3 + (t**3 / 6.0) * h4 + (t**4 / 24.0) * h5
            )
            for k in range(3):
                dg[k + 1, 1:, 1:] = h0_grad[k] + np.einsum("l,lij->ij", x, h0_hess[k]) + t * h1_grad[k]
            d2g = np.zeros((4, 4, 4, 4))
            d2g[0, 0, 1:, 1:] = h2 + t * h3 + 0.5 * (t**2) * h4 + (t**3 / 6.0) * h5
            for k in range(3):
                d2g[0, k + 1, 1:, 1:] = h1_grad[k]
                d2g[k + 1, 0, 1:, 1:] = h1_grad[k]
                for l in range(3):
                    d2g[k + 1, l + 1, 1:, 1:] = h0_hess[k, l]
            ginv, G, dG, Riem, Ric, Rsc = geom_from_g_dg_d2g(g, dg, d2g)
            return g, ginv, G, dG, Riem, Ric, Rsc
        return fn

    def eval_S_and_M(X, h4, h5, xi, m=0.7):
        T = fourth_order_tensors_from_exact_geom(make_gnc_geom_fn(h4, h5), X, d=2e-3)
        V2_ab, V1 = decanini_folacci_V2_and_V1(T, xi=xi, m=m)
        S_ab = V2_ab + V1 * T["g"]
        # [dbar dbar' V] = (1/2) dbar^2 V_0 - V_{2,00} + tilde_V1 = (1/4)(xi - 1/6) ddR[0,0] - S_{00}
        M_val = 0.25 * (xi - 1.0 / 6.0) * T["ddR"][0, 0] - S_ab[0, 0]
        return S_ab, M_val

    dh_tr = float(np.einsum("ij,ij->", h0_inv, dh))
    dh_tf = dh - (dh_tr / 3.0) * h0
    X0 = np.zeros(4)

    for xi in [0.0, 1.0 / 6.0, 0.5, -0.3]:
        # Order-4 extraction: dbar^3 K_{ij} = -(1/2) h^{(4)}_{ij} + lower
        Sp, Mp = eval_S_and_M(X0, h4_0 + dh, h5_0, xi)
        Sm, Mm = eval_S_and_M(X0, h4_0 - dh, h5_0, xi)
        dS4 = 0.5 * (Sp[1:, 1:] - Sm[1:, 1:])
        dM4 = 0.5 * (Mp - Mm)
        dS00 = 0.5 * (Sp[0, 0] - Sm[0, 0])

        # L_xi(-(1/2) dh) = +(1/240) dh^{TF} + (1/24)(xi - 1/6)(tr dh) h0
        pred_S4 = (1.0 / 240.0) * dh_tf + (1.0 / 24.0) * (xi - 1.0 / 6.0) * dh_tr * h0
        # M_xi(-(1/2) dh) = +(1/8)(xi - 1/6)(tr dh)
        pred_M4 = (1.0 / 8.0) * (xi - 1.0 / 6.0) * dh_tr

        err_S4 = float(np.max(np.abs(dS4 - pred_S4)))
        err_M4 = abs(dM4 - pred_M4)

        # Order-5 extraction: partial_t (V_{2ij} + tilde_V1 h_{ij})|_{t=0} via 4th-order central FD in t
        dt = 2e-3
        def dt_S(h5_mat):
            Sp1, _ = eval_S_and_M(np.array([dt, 0, 0, 0]), h4_0, h5_mat, xi)
            Sm1, _ = eval_S_and_M(np.array([-dt, 0, 0, 0]), h4_0, h5_mat, xi)
            Sp2, _ = eval_S_and_M(np.array([2 * dt, 0, 0, 0]), h4_0, h5_mat, xi)
            Sm2, _ = eval_S_and_M(np.array([-2 * dt, 0, 0, 0]), h4_0, h5_mat, xi)
            return (-Sp2[1:, 1:] + 8 * Sp1[1:, 1:] - 8 * Sm1[1:, 1:] + Sm2[1:, 1:]) / (12 * dt)

        dS5 = 0.5 * (dt_S(h5_0 + dh) - dt_S(h5_0 - dh))
        err_S5 = float(np.max(np.abs(dS5 - pred_S4)))

        # Verify explicit inverse of L_xi when xi != 1/6
        if abs(xi - 1.0 / 6.0) > 1e-12:
            tr_S = float(np.einsum("ij,ij->", h0_inv, dS4))
            tf_S = dS4 - (tr_S / 3.0) * h0
            # X = -(1/2) dh -> dh = -2 X = 240 tf_S + (8/(xi-1/6)) (tr_S / 3) h0? Check:
            # tr(pred_S4) = (1/24)(xi - 1/6) dh_tr * 3 = (1/8)(xi - 1/6) dh_tr
            # => dh_tr = 8/(xi - 1/6) * tr_S, and dh_tf = 240 * tf_S
            # => dh = 240 * tf_S + (8 / (3 * (xi - 1/6))) * tr_S * h0
            # Equivalently X = -120 * tf_S - (4 / (3 * (xi - 1/6))) * tr_S * h0!
            dh_rec = 240.0 * tf_S + (8.0 / (3.0 * (xi - 1.0 / 6.0))) * tr_S * h0
            inv_err = float(np.max(np.abs(dh_rec - dh)))
            assert inv_err < 1e-7
            inv_str = f"inv_err={inv_err:.2e}"
        else:
            # Verify pure-trace kernel at xi = 1/6!
            Sp_tr, Mp_tr = eval_S_and_M(X0, h4_0 + h0, h5_0, xi)
            Sm_tr, Mm_tr = eval_S_and_M(X0, h4_0 - h0, h5_0, xi)
            ker_S = float(np.max(np.abs(0.5 * (Sp_tr[1:, 1:] - Sm_tr[1:, 1:]))))
            ker_M = abs(0.5 * (Mp_tr - Mm_tr))
            assert ker_S < 1e-10 and ker_M < 1e-10 and abs(dS00) < 1e-10
            inv_str = f"trace_kernel=(|L(h)|={ker_S:.2e}, |M(h)|={ker_M:.2e}, |dS00|={abs(dS00):.2e})"

        print(f"  xi={xi:+.4f}: err_S4={err_S4:.2e}, err_M4={err_M4:.2e}, err_S5={err_S5:.2e}, {inv_str}")
        assert err_S4 < 1e-9 and err_M4 < 1e-9 and err_S5 < 1e-7

    print("  -> PASS")


# =============================================================================
# CHECK 3: Complete 4D Lorentzian Segre Classification of Q_{ab}(A) = 0
# =============================================================================
def check_3_segre_classification():
    print("\n[CHECK 3] Complete 4D Lorentzian Segre Classification of Q_{ab}(A) = 0")

    def Q_mixed(A_mix):
        """Given mixed tensor A^a_b, compute Q^a_b = A^2 - (2/3) tr(A) A - (1/2) tr(A^2) I + (1/4) (tr A)^2 I."""
        trA = np.trace(A_mix)
        A2 = A_mix @ A_mix
        trA2 = np.trace(A2)
        return A2 - (2.0 / 3.0) * trA * A_mix + (0.25 * trA**2 - 0.5 * trA2) * np.eye(4)

    # Class (i): A = 0
    assert np.max(np.abs(Q_mixed(np.zeros((4, 4))))) == 0.0

    # Class (ii): A_{ab} = s (g_{ab} +/- 2 u_a u_b) with u_a u^a = +/- 1 => eigenvalues (3s, s, s, s)
    s = -1.73
    # Timelike u (u_a u^a = -1): A_{ab} = s (eta_{ab} - 2 u_a u_b)
    u_tl = np.array([np.cosh(0.4), np.sinh(0.4), 0.0, 0.0])
    assert abs(u_tl @ ETA @ u_tl - (-1.0)) < 1e-14
    u_tl_down = ETA @ u_tl
    A_tl_down = s * (ETA - 2.0 * np.outer(u_tl_down, u_tl_down))
    err_ii_tl = float(np.max(np.abs(Q_mixed(ETA @ A_tl_down))))

    # Spacelike u (u_a u^a = +1): A_{ab} = s (eta_{ab} + 2 u_a u_b)
    u_sl = np.array([np.sinh(0.3), np.cosh(0.3) * 0.6, np.cosh(0.3) * 0.8, 0.0])
    assert abs(u_sl @ ETA @ u_sl - 1.0) < 1e-14
    u_sl_down = ETA @ u_sl
    A_sl_down = s * (ETA + 2.0 * np.outer(u_sl_down, u_sl_down))
    err_ii_sl = float(np.max(np.abs(Q_mixed(ETA @ A_sl_down))))

    # Class (iii): A_{ab} = f l_a l_b with l_a l^a = 0 (Segre [(211)])
    ell = np.array([1.0, 0.6, 0.8, 0.0])
    assert abs(ell @ ETA @ ell) < 1e-14
    ell_down = ETA @ ell
    A_null_down = 2.3 * np.outer(ell_down, ell_down)
    err_iii = float(np.max(np.abs(Q_mixed(ETA @ A_null_down))))

    # Verify non-existence of (2, 2) diagonal split (alpha, alpha, beta, beta) for alpha != beta:
    # Polynomial Q(lambda) for diag(a, a, b, b): tr=2(a+b), trA^2=2(a^2+b^2),
    # Q(a) = a^2 - (4/3)(a+b)a - (a^2+b^2) + (a+b)^2 = (2/3) a(b - a) = 0 => a=0 or a=b;
    # and Q(b) = (2/3) b(a - b) = 0 => b=0 or a=b; hence a=b=0!
    A_22 = np.diag([1.0, 1.0, 2.5, 2.5])
    norm_22 = float(np.max(np.abs(Q_mixed(A_22))))

    # Verify non-existence of non-zero Segre [2,11] with nonzero eigenvalue lambda:
    # Nilpotent block N (N^2=0) at eigenvalue lam: Q(A) has nilpotent part (2 lam - (2/3) trA) N = 0
    # => trA = 3 lam. Meanwhile Q(lam) = lam^2 - (2/3)(3 lam) lam - (1/2) trA^2 + (1/4)(3 lam)^2
    # = (5/4) lam^2 - (1/2)(2 lam^2 + mu1^2 + mu2^2) = (1/4) lam^2 - (1/2)(mu1^2 + mu2^2) = 0
    # with mu1 + mu2 = lam => mu1^2 + mu2^2 >= (1/2) lam^2 => (1/4) lam^2 - (1/2)(mu1^2+mu2^2) <= 0,
    # equality iff mu1 = mu2 = lam/2! Wait: check Q(mu1) = Q(lam/2) = (1/4)lam^2 - lam^2 + (9/4)lam^2 - (1/2)((5/2)lam^2) = (1/4)lam^2 != 0 unless lam=0!
    A_II_test = np.array([[1.0, 1.0, 0.0, 0.0],
                          [0.0, 1.0, 0.0, 0.0],
                          [0.0, 0.0, 0.5, 0.0],
                          [0.0, 0.0, 0.0, 0.5]])
    norm_II_nonzero = float(np.max(np.abs(Q_mixed(A_II_test))))

    # Verify non-existence of Segre [3,1] (3x3 Jordan block N^2 != 0):
    # Q(A) has N^2 coefficient = +1 != 0!
    A_III_test = np.array([[0.0, 1.0, 0.0, 0.0],
                           [0.0, 0.0, 1.0, 0.0],
                           [0.0, 0.0, 0.0, 0.0],
                           [0.0, 0.0, 0.0, 0.0]])
    norm_III = float(np.max(np.abs(Q_mixed(A_III_test))))

    # Verify non-existence of Segre [z, zbar, 1, 1] with Im(z) = beta != 0:
    # Since Q is quadratic with real coefficients, Q(z)=0 and Q(zbar)=0 imply z+zbar = (2/3) trA,
    # i.e. 2 alpha = (2/3)(2 alpha + mu1 + mu2) => alpha = mu1 + mu2.
    # Also Q(z) = 0 => |z|^2 = alpha^2 + beta^2 = (1/2) trA^2 - (1/4)(trA)^2.
    # Wait: trA = 3 alpha, trA^2 = 2(alpha^2 - beta^2) + mu1^2 + mu2^2, so
    # alpha^2 + beta^2 = (alpha^2 - beta^2) + (1/2)(mu1^2 + mu2^2) - (9/4) alpha^2
    # => 2 beta^2 = (1/2)(mu1^2 + mu2^2) - (9/4) alpha^2 <= (1/2)(mu1^2 + mu2^2) - (9/4)(mu1 + mu2)^2.
    # Wait: could mu1 = -mu2 make alpha=0 and mu1^2+mu2^2 > 0? Check Q(mu1) = 0!
    # If alpha=0, trA = 0, then Q(lambda) = lambda^2 - (1/2) trA^2 = 0 has roots +/- sqrt(trA^2 / 2):
    # for z = i beta: -beta^2 = (1/2)(-2 beta^2 + 2 mu1^2) => 0 = mu1^2 => mu1 = 0 => Q(0) = +beta^2 != 0!
    # Test explicitly across a dense grid of (alpha, beta > 0, mu1):
    min_IV = 1e9
    for alpha in [-1.0, 0.0, 0.5, 1.0]:
        for beta in [0.1, 0.5, 1.0, 2.0]:
            for mu1 in np.linspace(-3.0, 3.0, 25):
                mu2 = alpha - mu1
                M = np.array([[alpha, -beta, 0.0, 0.0],
                              [beta, alpha, 0.0, 0.0],
                              [0.0, 0.0, mu1, 0.0],
                              [0.0, 0.0, 0.0, mu2]])
                min_IV = min(min_IV, float(np.max(np.abs(Q_mixed(M)))))

    print(f"  Class (ii) timelike / spacelike max|Q|    : {err_ii_tl:.3e}, {err_ii_sl:.3e}")
    print(f"  Class (iii) null rank-1 max|Q|            : {err_iii:.3e}")
    print(f"  Ruled-out (2,2) / [2,11](lam!=0) / [3,1]  : {norm_22:.3e}, {norm_II_nonzero:.3e}, {norm_III:.3e}")
    print(f"  Ruled-out Type IV min|Q| (beta>=0.1)      : {min_IV:.3e}")

    assert err_ii_tl < 1e-14 and err_ii_sl < 1e-14 and err_iii < 1e-14
    assert norm_22 > 1.0 and norm_II_nonzero > 0.2 and norm_III >= 1.0 and min_IV > 1e-3
    print("  -> PASS")


# =============================================================================
# CHECK 4: Exact 1+1 Planar Inhomogeneous Cauchy Developments & Caustic Blow-up
# =============================================================================
def check_4_planar_1p1_cauchy():
    print("\n[CHECK 4] Exact 1+1 Planar Inhomogeneous Cauchy Developments & Finite-Time Caustic")
    Hc = 1.0
    # f(z) = 3.0 + 0.4 * cos(z), f'(z) = -0.4 * sin(z), f''(z) = -0.4 * cos(z)
    # Exact caustic blow-up time: t_* = inf_{f''<0} (Hc^2 + f'^2)^{3/2} / (Hc^2 |f''|)
    # At z0 = 0: f'(0) = 0, f''(0) = -0.4 => t_* = 1.0 / 0.4 = 2.5 (global min since numerator >= 1, |f''| <= 0.4)
    z_grid = np.linspace(-np.pi, np.pi, 10001)
    fp_g = -0.4 * np.sin(z_grid)
    fpp_g = -0.4 * np.cos(z_grid)
    mask = fpp_g < -1e-12
    t_star_num = float(np.min((Hc**2 + fp_g[mask]**2)**1.5 / (Hc**2 * np.abs(fpp_g[mask]))))
    t_star_exact = 2.5
    assert abs(t_star_num - t_star_exact) < 1e-12

    def solve_phi_1p1(t, z):
        # Characteristic equation: G(z0) = z0 + t * f'(z0) / sqrt(Hc^2 + f'(z0)^2) - z = 0
        # Since |f'/sqrt(1+f'^2)| < 1 and |t| < 2.5, G'(z0) = 1 + t*Hc^2*f''/(Hc^2+f'^2)^{3/2} > 0!
        def G(z0):
            fp = -0.4 * np.sin(z0)
            return z0 + t * fp / np.sqrt(Hc**2 + fp**2) - z
        z0 = brentq(G, z - 3.0, z + 3.0, xtol=1e-15, rtol=1e-15)
        f = 3.0 + 0.4 * np.cos(z0)
        fp = -0.4 * np.sin(z0)
        fpp = -0.4 * np.cos(z0)
        E = np.sqrt(Hc**2 + fp**2)
        phi = f - t * (Hc**2) / E
        R_exact = 12.0 * Hc**2 + (6.0 * Hc**2 * phi * fpp) / (E**2 + t * Hc**2 * fpp / E)
        return phi, R_exact, z0

    def g_1p1(X):
        phi, _, _ = solve_phi_1p1(X[0], X[3])
        return (phi**-2) * ETA

    test_pts = [
        np.array([0.0, 0.1, -0.2, 0.3]),
        np.array([0.8, 0.0, 0.0, 0.5]),
        np.array([-1.1, 0.2, 0.4, 1.2]),
        np.array([1.7, -0.3, 0.1, -0.4]),
        np.array([2.0, 0.0, 0.0, 0.0]),
    ]
    max_E = 0.0
    max_R_err = 0.0
    R_vals = []
    for X in test_pts:
        g, ginv, G_chr, Riem, Ric, Rsc, G_ab, H3 = geom_fd_4th(g_1p1, X, d=1e-3)
        E_ab = G_ab + 1.5 * (Hc**2) * g + (0.5 / (Hc**2)) * H3
        _, R_exact, _ = solve_phi_1p1(X[0], X[3])
        max_E = max(max_E, float(np.max(np.abs(E_ab))))
        max_R_err = max(max_R_err, abs(Rsc - R_exact))
        R_vals.append(Rsc)

    # Check caustic blow-up as t -> t_* = 2.5 along z = 0 (where z0 = 0 identically)
    phi_near, R_near, _ = solve_phi_1p1(2.499, 0.0)
    print(f"  Exact caustic time t_*                    : {t_star_exact:.6f} (grid min {t_star_num:.6f})")
    print(f"  Independent 4D FD max|E_ab| (10 comps)    : {max_E:.3e}")
    print(f"  Scalar curvature formula max|R - R_exact| : {max_R_err:.3e}")
    print(f"  Scalar curvature range across sample pts  : [{min(R_vals):.4f}, {max(R_vals):.4f}] (non-constant)")
    print(f"  Near caustic t=2.499, z=0                 : phi={phi_near:.4f} > 0, R={R_near:.1f} -> -inf")

    assert max_E < 1e-8
    assert max_R_err < 1e-7
    assert (max(R_vals) - min(R_vals)) > 5.0
    assert phi_near > 0.9 and R_near < -2000.0
    print("  -> PASS")


# =============================================================================
# CHECK 5: Exact 3+1 ZERO-SYMMETRY Analytic & C^infty Non-Analytic Developments
# =============================================================================
def conformal_killing_basis(X):
    """Exact 15-dim basis of so(2,4) conformal Killing fields (K^a, psi) of Minkowski eta."""
    rows = []
    # 4 translations
    for mu in range(4):
        K = np.zeros(4); K[mu] = 1.0
        rows.append((K, 0.0))
    # 6 Lorentz rotations/boosts
    for mu in range(4):
        for nu in range(mu + 1, 4):
            Om = np.zeros((4, 4)); Om[mu, nu] = 1.0; Om[nu, mu] = -1.0
            rows.append(((ETA @ Om) @ X, 0.0))
    # 1 dilation
    rows.append((X.copy(), 1.0))
    # 4 special conformal transformations
    x2 = float(X @ ETA @ X)
    for mu in range(4):
        b = np.zeros(4); b[mu] = 1.0
        bx = float(b @ ETA @ X)
        rows.append((2.0 * bx * X - x2 * b, 2.0 * bx))
    return rows


def check_5_zero_symmetry_3p1():
    print("\n[CHECK 5] Exact 3+1 Zero-Symmetry Developments on M = D_eta(B_0.5(0))")
    Hc = 1.0
    r = 0.5

    def bump_na(u, alpha=0.002):
        """Smooth C^infty non-analytic bump exp(-alpha / u^2) for u > 0, 0 for u <= 0."""
        if u <= 0.0:
            return 0.0, 0.0, 0.0
        u2 = u * u
        e = np.exp(-alpha / u2)
        bp = (2.0 * alpha / (u2 * u)) * e
        bpp = (4.0 * alpha**2 / (u2**3) - 6.0 * alpha / (u2**2)) * e
        return e, bp, bpp

    def make_curve(nonanalytic=False):
        def curve(s):
            if not nonanalytic:
                p = np.array([0.6 * s, 0.5 * s**2, 0.4 * s**3])
                dp = np.array([0.6, 1.0 * s, 1.2 * s**2])
                d2p = np.array([0.0, 1.0, 2.4 * s])
                c = 4.0 + 2.0 * s**2
                dc = 4.0 * s
                d2c = 4.0
            else:
                b0, b1, b2 = bump_na(s, alpha=0.008)
                eps = 0.002
                p = np.array([0.6 * s, 0.5 * s**2, 0.4 * s**3 + eps * b0])
                dp = np.array([0.6, 1.0 * s, 1.2 * s**2 + eps * b1])
                d2p = np.array([0.0, 1.0, 2.4 * s + eps * b2])
                c = 4.0 + 1.0 * s**2
                dc = 2.0 * s
                d2c = 2.0
            E = np.sqrt(Hc**2 + float(np.dot(p, p)))
            dE = float(np.dot(p, dp)) / E
            d2E = (float(np.dot(dp, dp)) + float(np.dot(p, d2p)) - dE**2) / E
            P = np.array([-E, p[0], p[1], p[2]])
            dP = np.array([-dE, dp[0], dp[1], dp[2]])
            d2P = np.array([-d2E, d2p[0], d2p[1], d2p[2]])
            return P, dP, d2P, c, dc, d2c
        return curve

    rng = np.random.default_rng(314159)
    pts = []
    while len(pts) < 25:
        t = rng.uniform(-0.22, 0.22)
        x = rng.uniform(-0.28, 0.28, size=3)
        if abs(t) + np.linalg.norm(x) <= 0.46:
            pts.append(np.array([t, x[0], x[1], x[2]]))

    for label, is_na in [("5A Real-Analytic Twisted Cubic", False), ("5B C^infty Non-Analytic Curve", True)]:
        curve = make_curve(nonanalytic=is_na)
        s_max = 0.5

        # 1. Verify global positivity and invertibility bounds on all of closure(D_eta(B_0.5(0)))
        # For any X in closure(D_eta(B_0.5)), |t| + |x| <= 0.5, so |V_a X^a| <= 0.5 * max(|V_0|, |vec V|).
        ss = np.linspace(-s_max, s_max, 4001)
        min_Fp = 1e9
        min_phi = 1e9
        for s in ss:
            P, dP, d2P, c, dc, d2c = curve(s)
            min_Fp = min(min_Fp, d2c - r * max(abs(d2P[0]), float(np.linalg.norm(d2P[1:]))))
            min_phi = min(min_phi, c - r * max(abs(P[0]), float(np.linalg.norm(P[1:]))))
        _, dP_hi, _, _, dc_hi, _ = curve(s_max)
        _, dP_lo, _, _, dc_lo, _ = curve(-s_max)
        F_hi_min = dc_hi - r * max(abs(dP_hi[0]), float(np.linalg.norm(dP_hi[1:])))
        F_lo_max = dc_lo + r * max(abs(dP_lo[0]), float(np.linalg.norm(dP_lo[1:])))
        assert F_lo_max < -0.1 and F_hi_min > 0.1 and min_Fp > 0.5 and min_phi > 3.0

        def solve_s(X):
            def F(s):
                _, dP, _, _, dc, _ = curve(s)
                return float(np.dot(dP, X)) + dc
            return brentq(F, -s_max, s_max, xtol=1e-15, rtol=1e-15)

        def g_3p1(X):
            s = solve_s(X)
            P, _, _, c, _, _ = curve(s)
            phi = float(np.dot(P, X)) + c
            return (phi**-2) * ETA

        # 2. Check exact analytic E_{ab} = 0 across all 25 random points
        max_E_an = 0.0
        R_vals = []
        s_vals = []
        A_kill = np.zeros((len(pts), 15))
        for i, X in enumerate(pts):
            s = solve_s(X)
            s_vals.append(s)
            P, dP, d2P, c, dc, d2c = curve(s)
            phi = float(np.dot(P, X)) + c
            denom = float(np.dot(d2P, X)) + d2c
            d2phi = -np.outer(dP, dP) / denom
            g = (phi**-2) * ETA
            ginv = (phi**2) * ETA
            Box_phi = float(np.einsum("ab,ab->", ETA, d2phi))
            dphi2 = float(np.einsum("ab,a,b->", ETA, P, P))
            Ric = (2.0 / phi) * d2phi + ETA * (Box_phi / phi - 3.0 * dphi2 / (phi**2))
            Rsc = float(np.einsum("ab,ab->", ginv, Ric))
            G_ab = Ric - 0.5 * Rsc * g
            Ric_up = np.einsum("ac,bd,cd->ab", ginv, ginv, Ric)
            Ric2 = float(np.einsum("ab,ab->", Ric_up, Ric))
            H3 = np.einsum("ac,cd,db->ab", Ric, ginv, Ric) - (2.0 / 3.0) * Rsc * Ric - 0.5 * Ric2 * g + 0.25 * (Rsc**2) * g
            E_ab = G_ab + 1.5 * (Hc**2) * g + (0.5 / (Hc**2)) * H3
            max_E_an = max(max_E_an, float(np.max(np.abs(E_ab))))
            R_vals.append(Rsc)
            for j, (K, psi) in enumerate(conformal_killing_basis(X)):
                A_kill[i, j] = float(np.dot(K, P)) - psi * phi

        # 3. Independent raw 4D Christoffel finite-difference check at 5 points (covering s<0 and s>0)
        fd_pts = [
            np.array([0.05, -0.15, 0.08, -0.06]),
            np.array([-0.08, 0.14, -0.05, 0.07]),
            np.array([0.10, -0.12, -0.09, 0.05]),
            np.array([-0.04, 0.18, 0.06, -0.05]),
            np.array([0.02, -0.18, 0.04, 0.09]),
        ]
        max_E_fd = 0.0
        for X in fd_pts:
            g, ginv, G_chr, Riem, Ric, Rsc, G_ab, H3 = geom_fd_4th(g_3p1, X, d=2e-3)
            E_ab = G_ab + 1.5 * (Hc**2) * g + (0.5 / (Hc**2)) * H3
            max_E_fd = max(max_E_fd, float(np.max(np.abs(E_ab))))

        # 4. Check nabla^a H^{(3)}_{ab} = 0 at an active point (s > 0) via 4th-order FD of exact H^{(3)}(X)
        def exact_geom_and_H3(X):
            s = solve_s(X)
            P, dP, d2P, c, dc, d2c = curve(s)
            phi = float(np.dot(P, X)) + c
            denom = float(np.dot(d2P, X)) + d2c
            d2phi = -np.outer(dP, dP) / denom
            g = (phi**-2) * ETA; ginv = (phi**2) * ETA
            I4 = np.eye(4); P_up = ETA @ P
            G = -(np.einsum("ab,c->abc", I4, P) + np.einsum("ac,b->abc", I4, P) - np.einsum("bc,a->abc", ETA, P_up)) / phi
            Box_phi = float(np.einsum("ab,ab->", ETA, d2phi))
            dphi2 = float(np.einsum("ab,a,b->", ETA, P, P))
            Ric = (2.0 / phi) * d2phi + ETA * (Box_phi / phi - 3.0 * dphi2 / (phi**2))
            Rsc = float(np.einsum("ab,ab->", ginv, Ric))
            Ric_up = np.einsum("ac,bd,cd->ab", ginv, ginv, Ric)
            Ric2 = float(np.einsum("ab,ab->", Ric_up, Ric))
            H3 = np.einsum("ac,cd,db->ab", Ric, ginv, Ric) - (2.0 / 3.0) * Rsc * Ric - 0.5 * Ric2 * g + 0.25 * (Rsc**2) * g
            return g, ginv, G, H3

        X_div = np.array([0.05, -0.18, 0.06, -0.05])
        s_div = solve_s(X_div)
        g0, ginv0, G0, H3_0 = exact_geom_and_H3(X_div)
        dH3 = np.zeros((4, 4, 4))
        hd = 5e-4
        for c in range(4):
            ec = np.zeros(4); ec[c] = hd
            _, _, _, H3_p1 = exact_geom_and_H3(X_div + ec)
            _, _, _, H3_m1 = exact_geom_and_H3(X_div - ec)
            _, _, _, H3_p2 = exact_geom_and_H3(X_div + 2 * ec)
            _, _, _, H3_m2 = exact_geom_and_H3(X_div - 2 * ec)
            dH3[c] = (-H3_p2 + 8 * H3_p1 - 8 * H3_m1 + H3_m2) / (12 * hd)
        nH3 = dH3 - np.einsum("eca,eb->cab", G0, H3_0) - np.einsum("ecb,ae->cab", G0, H3_0)
        div_H3 = np.einsum("ca,cab->b", ginv0, nH3)
        err_div = float(np.max(np.abs(div_H3)))

        # 5. Killing SVD check
        sv = np.linalg.svd(A_kill, compute_uv=False)
        rank = int(np.sum(sv > 1e-10))

        print(f"  [{label}]")
        print(f"    Bounds on D_eta(B_0.5)   : F(-0.5)<={F_lo_max:.4f}, F(+0.5)>={F_hi_min:.4f}, min F'>={min_Fp:.4f}, min phi>={min_phi:.4f}")
        print(f"    Sample s range / R range : s in [{min(s_vals):.4f}, {max(s_vals):.4f}], R in [{min(R_vals):.4f}, {max(R_vals):.4f}]")
        if is_na:
            b_active = bump_na(max(s_vals), alpha=0.008)[0]
            print(f"    Non-analytic bump value  : b(s_min<=0)=0, b(s_max={max(s_vals):.4f})={0.002*b_active:.4e} (genuinely nonzero)")
            assert min(s_vals) < -0.02 and 0.002 * b_active > 5e-4
        print(f"    Analytic max|E_ab|       : {max_E_an:.3e}")
        print(f"    Independent FD max|E_ab| : {max_E_fd:.3e}, |nabla^a H^(3)_ab|={err_div:.3e} (at s={s_div:.4f})")
        print(f"    Killing SVD (15 params)  : sv_max={sv[0]:.3e}, sv_min(15th)={sv[-1]:.3e}, rank={rank}/15")

        assert max_E_an < 1e-14
        assert max_E_fd < 1e-7
        assert err_div < 1e-7
        assert (max(R_vals) - min(R_vals)) > 0.1
        assert rank == 15 and sv[-1] > 1e-9

    # Baseline check: exact de Sitter phi = 4 - Hc*t must have 10 Killing vectors (rank 5/15)
    A_dS = np.zeros((len(pts), 15))
    P_dS = np.array([-Hc, 0.0, 0.0, 0.0])
    for i, X in enumerate(pts):
        phi_dS = 4.0 - Hc * X[0]
        for j, (K, psi) in enumerate(conformal_killing_basis(X)):
            A_dS[i, j] = float(np.dot(K, P_dS)) - psi * phi_dS
    sv_dS = np.linalg.svd(A_dS, compute_uv=False)
    rank_dS = int(np.sum(sv_dS > 1e-10))
    print(f"  [Baseline: exact de Sitter] Killing SVD: rank={rank_dS}/15 (10 zero sv <= {sv_dS[5]:.3e})")
    assert rank_dS == 5 and sv_dS[5] < 1e-13
    print("  -> PASS")


# =============================================================================
# CHECK 6: Closed FLRW (S^3) Second-Order Non-Uniqueness & C^1 Branching
# =============================================================================
def check_6_closed_flrw_nonuniqueness():
    print("\n[CHECK 6] Closed FLRW (C = S^3) Second-Order Non-Uniqueness & C^1 Spontaneous Branching")
    Hc = 1.3  # arbitrary positive critical Hubble scale

    # 4D metric in stereographic coordinates on S^3:
    # g = -dt^2 + a(t)^2 * (4 / (1 + |x|^2)^2) * delta_{ij} dx^i dx^j
    def make_flrw_metric(a_fn):
        def g_fn(X):
            t = X[0]; x = X[1:]
            a = a_fn(t)
            conf_s3 = 4.0 / (1.0 + float(np.dot(x, x)))**2
            g = np.zeros((4, 4))
            g[0, 0] = -1.0
            g[1, 1] = g[2, 2] = g[3, 3] = (a**2) * conf_s3
            return g
        return g_fn

    a1 = lambda t: 1.0 / Hc                           # Einstein static: R = 6 Hc^2
    a2 = lambda t: (1.0 / Hc) * np.cosh(Hc * t)       # Global de Sitter: R = 12 Hc^2
    t0 = 0.7
    a_branch = lambda t: (1.0 / Hc) if t <= t0 else (1.0 / Hc) * np.cosh(Hc * (t - t0))

    # Check identical (g^{(0)}, g^{(1)}) at t = 0 and differing g^{(2)}
    x_test = np.array([0.2, -0.3, 0.15])
    g1_fn = make_flrw_metric(a1)
    g2_fn = make_flrw_metric(a2)
    X_init = np.array([0.0, x_test[0], x_test[1], x_test[2]])
    dt = 1e-4
    et = np.array([dt, 0.0, 0.0, 0.0])

    g1_0 = g1_fn(X_init); g2_0 = g2_fn(X_init)
    g1_1 = (g1_fn(X_init + et) - g1_fn(X_init - et)) / (2 * dt)
    g2_1 = (g2_fn(X_init + et) - g2_fn(X_init - et)) / (2 * dt)
    g1_2 = (g1_fn(X_init + et) - 2 * g1_0 + g1_fn(X_init - et)) / (dt**2)
    g2_2 = (g2_fn(X_init + et) - 2 * g2_0 + g2_fn(X_init - et)) / (dt**2)

    diff_g0 = float(np.max(np.abs(g1_0 - g2_0)))
    diff_g1 = float(np.max(np.abs(g1_1 - g2_1)))
    diff_g2 = float(np.max(np.abs(g1_2 - g2_2)))

    # Verify all 10 semiclassical Einstein equations via raw 4D Christoffel FD for BOTH solutions
    max_E1 = 0.0; max_E2 = 0.0
    R1_vals = []; R2_vals = []
    for t_val in [-0.6, 0.0, 0.4, 1.1]:
        X = np.array([t_val, x_test[0], x_test[1], x_test[2]])
        g1, _, _, _, _, R1, G1, H3_1 = geom_fd_4th(g1_fn, X, d=2e-3)
        g2, _, _, _, _, R2, G2, H3_2 = geom_fd_4th(g2_fn, X, d=2e-3)
        E1 = G1 + 1.5 * (Hc**2) * g1 + (0.5 / (Hc**2)) * H3_1
        E2 = G2 + 1.5 * (Hc**2) * g2 + (0.5 / (Hc**2)) * H3_2
        max_E1 = max(max_E1, float(np.max(np.abs(E1))))
        max_E2 = max(max_E2, float(np.max(np.abs(E2))))
        R1_vals.append(R1); R2_vals.append(R2)

    # Verify C^1 branching solution a_{t0}(t) on both sides of t0 = 0.7
    gb_fn = make_flrw_metric(a_branch)
    gb_L, _, _, _, _, Rb_L, Gb_L, H3_bL = geom_fd_4th(gb_fn, np.array([0.3, 0.1, -0.2, 0.2]), d=2e-3)
    gb_R, _, _, _, _, Rb_R, Gb_R, H3_bR = geom_fd_4th(gb_fn, np.array([1.2, 0.1, -0.2, 0.2]), d=2e-3)
    Eb_L = float(np.max(np.abs(Gb_L + 1.5 * (Hc**2) * gb_L + (0.5 / (Hc**2)) * H3_bL)))
    Eb_R = float(np.max(np.abs(Gb_R + 1.5 * (Hc**2) * gb_R + (0.5 / (Hc**2)) * H3_bR)))
    # Check C^1 continuity and C^2 jump at t = t0:
    eps = 1e-6
    a_jump = abs(a_branch(t0 + eps) - a_branch(t0 - eps))
    adot_L = (a_branch(t0) - a_branch(t0 - eps)) / eps
    adot_R = (a_branch(t0 + eps) - a_branch(t0)) / eps
    addot_L = 0.0
    addot_R = (a_branch(t0 + 2 * eps) - 2 * a_branch(t0 + eps) + a_branch(t0)) / (eps**2)

    print(f"  At t=0 (S^3): |g1^(0)-g2^(0)|={diff_g0:.2e}, |g1^(1)-g2^(1)|={diff_g1:.2e}, |g1^(2)-g2^(2)|={diff_g2:.4f}")
    print(f"  Einstein static (a=1/Hc): max|E_ab|={max_E1:.3e}, R={R1_vals[0]:.6f} (exact 6 Hc^2={6*Hc**2:.6f})")
    print(f"  Global de Sitter        : max|E_ab|={max_E2:.3e}, R={R2_vals[0]:.6f} (exact 12 Hc^2={12*Hc**2:.6f})")
    print(f"  C^1 branch (t0={t0})    : max|E_L|={Eb_L:.3e}, max|E_R|={Eb_R:.3e}, R_L={Rb_L:.4f}, R_R={Rb_R:.4f}")
    print(f"  At t=t0: |da|={a_jump:.2e}, |da_dot|={abs(adot_R-adot_L):.2e}, d(a_ddot)={addot_R-addot_L:.6f} (exact Hc={Hc:.6f})")

    assert diff_g0 == 0.0 and diff_g1 < 1e-12 and diff_g2 > 1.0
    assert max_E1 < 1e-9 and max_E2 < 1e-9
    assert abs(R1_vals[0] - 6 * Hc**2) < 1e-8 and abs(R2_vals[0] - 12 * Hc**2) < 1e-8
    assert Eb_L < 1e-9 and Eb_R < 1e-9
    assert a_jump < 1e-11 and abs(adot_R - adot_L) < 1e-5 and abs((addot_R - addot_L) - Hc) < 1e-3
    print("  -> PASS")


def main():
    t0 = time.perf_counter()
    print("=" * 78)
    print("PC-005837 (PC-5837) Independent Numerical & Symbolic Identity Verification")
    print("=" * 78)
    check_1_lovelock_and_bach_identity()
    check_2_jet_extraction_operators()
    check_3_segre_classification()
    check_4_planar_1p1_cauchy()
    check_5_zero_symmetry_3p1()
    check_6_closed_flrw_nonuniqueness()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION CHECKS PASSED (elapsed: {elapsed:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
