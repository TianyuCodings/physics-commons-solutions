#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-004010 (PC-4010, Issue #11757 rev-2):
  Part I:  Gradient-flow / SFTE renormalization, conserved-current reconciliation
           (HV-Fierz vs. Hieda-Suzuki / Borgulat et al. / Buras-Weisz NDR), closed-form
           one-loop 4-quark scheme conversion (LL/RR, LR, and penguins) to conserved-
           current schemes, power-divergence structure for h_pi^1 (|Delta I| = 1),
           and NNLO RG + gradient-flow matching for isotensor (|Delta I| = 2) HPV.
  Part II: Relativistic spin-1/2 finite-volume 2 + J -> 2 Lellouch-Luscher
           mapping (including ^3P_0-^3F_4 mixing) for |Delta I| = 2 pp scattering,
           incorporating Iritani et al. (1703.07210) physical-pole attribution,
           CalLat (1508.00886) Table II level comparisons, and L/a=24 q^4 ERE
           parameter-uncertainty & correlation-sensitivity Monte Carlo ensembles.

Dependencies: Python 3 stdlib, numpy, scipy only. No network or external files.
"""

from fractions import Fraction
from math import factorial
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import brentq, minimize_scalar
from scipy.special import spence, sph_harm_y

# =============================================================================
# GLOBAL CONSTANTS
# =============================================================================
HBARC = 197.3269804       # MeV * fm
HBARC_GEV = 0.1973269804  # GeV * fm
GAMMA_E = 0.5772156649015329
NC_F = Fraction(3)
CF_F = (NC_F * NC_F - 1) / (2 * NC_F)  # 4/3


def print_banner(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


# =============================================================================
# PART I: GRADIENT-FLOW SFTE RENORMALIZATION FOR |Delta I|=1 AND |Delta I|=2
# =============================================================================
def verify_part1():
    print_banner("PART I: GRADIENT-FLOW SFTE RENORMALIZATION FOR h_pi^1 AND |Delta I|=2")

    # -------------------------------------------------------------------------
    # I.1 Exact Euclidean chiral Fierz & SU(3) color-algebra checks
    # -------------------------------------------------------------------------
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    gE = [
        np.block([[Z2, -1j * s1], [1j * s1, Z2]]),
        np.block([[Z2, -1j * s2], [1j * s2, Z2]]),
        np.block([[Z2, -1j * s3], [1j * s3, Z2]]),
        np.block([[Z2, I2], [I2, Z2]]),
    ]
    g5E = gE[0] @ gE[1] @ gE[2] @ gE[3]
    I4 = np.eye(4, dtype=complex)
    PL, PR = 0.5 * (I4 - g5E), 0.5 * (I4 + g5E)
    gL = [gm @ PL for gm in gE]
    gR = [gm @ PR for gm in gE]

    # Matrix identity before Grassmann sign (-1): (gL)_{ab}(gL)_{cd} = -(gL)_{ad}(gL)_{cb}
    assert np.allclose(
        sum(np.einsum("ab,cd->adcb", gm, gm) for gm in gL),
        -sum(np.einsum("ad,cb->adcb", gm, gm) for gm in gL),
    )
    assert np.allclose(
        sum(np.einsum("ab,cd->adcb", gm, gm) for gm in gR),
        -sum(np.einsum("ad,cb->adcb", gm, gm) for gm in gR),
    )

    # Anti-Hermitian SU(3) generators T^A = -i lambda^A / 2 (2601.18883 convention):
    lam = [
        np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex),
        np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex),
        np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex),
        np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex),
        np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=complex) / np.sqrt(3),
    ]
    TA = [-1j * l / 2 for l in lam]
    I3 = np.eye(3, dtype=complex)
    assert np.allclose(
        sum(np.einsum("ab,cd->abcd", t, t) for t in TA),
        -0.5 * (np.einsum("ad,bc->abcd", I3, I3) - (1.0 / 3.0) * np.einsum("ab,cd->abcd", I3, I3)),
    )
    print("[PASS I.1] Euclidean chiral LL/RR Fierz and SU(3) anti-Hermitian generator identities verified.")

    # -------------------------------------------------------------------------
    # I.2 Exact proof for arbitrary N_c of the SU(2)_I-breaking Fierz-evanescent
    #     shift between Crosas-Stoffer (2601.18883) ud vs dd matching and exact
    #     restoration via Naterop-Stoffer (2310.13051) E^{LL/RR,(F1)} counterterm
    # -------------------------------------------------------------------------
    for Nc_int in [3, 4, 5]:
        Nc = Fraction(Nc_int)
        CF = (Nc * Nc - 1) / (2 * Nc)
        M_dd_dx = np.array([
            [-3 * CF - Fraction(11, 2 * Nc), Fraction(11, 2)],
            [Fraction(11, 2), -3 * CF - Fraction(11, 2 * Nc)],
        ], dtype=object)
        T = np.array([[Fraction(1), Fraction(1, Nc)], [Fraction(0), Fraction(-2)]], dtype=object)
        Tinv = np.array([[Fraction(1), Fraction(1, 2 * Nc)], [Fraction(0), Fraction(-1, 2)]], dtype=object)
        M_ud_18 = np.array([
            [-3 * CF, -11 * CF / (2 * Nc)],
            [Fraction(-11), -10 * Nc + 19 * CF],
        ], dtype=object)
        M_ud_dx = Tinv @ M_ud_18 @ T
        Delta_ev_dx = np.array([[Fraction(0), Fraction(-1)], [Fraction(0), Nc]], dtype=object)
        assert np.all(M_ud_dx - (M_dd_dx + Delta_ev_dx) == 0)

        if Nc_int == 3:
            c_uu = -3 * CF - Fraction(11, 2 * Nc) + Fraction(11, 2)
            assert c_uu == Fraction(-1, 3)
            v_ud = np.array([Fraction(-2), Fraction(-2)], dtype=object)
            naive_ratios = (M_ud_dx @ v_ud) / v_ud
            restored_ratios = ((M_ud_dx - Delta_ev_dx) @ v_ud) / v_ud
            assert list(naive_ratios) == [Fraction(-4, 3), Fraction(8, 3)]
            assert list(restored_ratios) == [Fraction(-1, 3), Fraction(-1, 3)]
            M_lt_18 = np.array([[Fraction(0), -6 * CF / (2 * Nc)], [Fraction(-6), -6 * Nc + 12 * CF]], dtype=object)
            M_dd_18 = T @ M_dd_dx @ Tinv
            assert np.all(M_dd_18 @ M_lt_18 - M_lt_18 @ M_dd_18 == 0)
            assert not np.all(M_ud_18 @ M_lt_18 - M_lt_18 @ M_ud_18 == 0)
    print("[PASS I.2] Rational Fierz-evanescent shift Delta_ev = [[0,-1],[0,Nc]] proved for N_c=3,4,5;")
    print("           naive 2601.18883 splits O^{Delta I=2} into (-1/3, -4/3, +8/3), restored to -1/3 uniformly.")

    # -------------------------------------------------------------------------
    # I.3 Complete N_f=3 (7x7) and N_f=4 (11x11) exact SFTE matching matrices
    #     for parity-even (2306.03211) and parity-odd (1201.4852/1711.09342) bases
    # -------------------------------------------------------------------------
    def build_left_engine(Nu, Nd, fierz_symmetric=True):
        Nc, CF = NC_F, CF_F

        def zero_coeffs():
            return {
                "uu_VLL":  np.full((Nu, Nu, Nu, Nu), Fraction(0), dtype=object),
                "uu_VRR":  np.full((Nu, Nu, Nu, Nu), Fraction(0), dtype=object),
                "uu_V1LR": np.full((Nu, Nu, Nu, Nu), Fraction(0), dtype=object),
                "uu_V8LR": np.full((Nu, Nu, Nu, Nu), Fraction(0), dtype=object),
                "dd_VLL":  np.full((Nd, Nd, Nd, Nd), Fraction(0), dtype=object),
                "dd_VRR":  np.full((Nd, Nd, Nd, Nd), Fraction(0), dtype=object),
                "dd_V1LR": np.full((Nd, Nd, Nd, Nd), Fraction(0), dtype=object),
                "dd_V8LR": np.full((Nd, Nd, Nd, Nd), Fraction(0), dtype=object),
                "ud_V1LL": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "ud_V8LL": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "ud_V1RR": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "ud_V8RR": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "ud_V1LR": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "ud_V8LR": np.full((Nu, Nu, Nd, Nd), Fraction(0), dtype=object),
                "du_V1LR": np.full((Nd, Nd, Nu, Nu), Fraction(0), dtype=object),
                "du_V8LR": np.full((Nd, Nd, Nu, Nu), Fraction(0), dtype=object),
            }

        def apply_delta1(L):
            out_c, out_lt, out_l4 = zero_coeffs(), zero_coeffs(), zero_coeffs()

            def add_t(k, idx, vc, vlt, vl4):
                out_c[k][idx] += vc
                out_lt[k][idx] += vlt
                out_l4[k][idx] += vl4

            P_uL = np.full((Nu, Nu), Fraction(0), dtype=object)
            P_uR = np.full((Nu, Nu), Fraction(0), dtype=object)
            P_dL = np.full((Nd, Nd), Fraction(0), dtype=object)
            P_dR = np.full((Nd, Nd), Fraction(0), dtype=object)
            for p in range(Nu):
                for r in range(Nu):
                    sL, sR = Fraction(0), Fraction(0)
                    for v in range(Nu):
                        sL += L["uu_V8LR"][p, r, v, v] - 2 * L["uu_VLL"][p, v, v, r] - 2 * L["uu_VLL"][v, r, p, v]
                        sR += L["uu_V8LR"][v, v, p, r] - 2 * L["uu_VRR"][p, v, v, r] - 2 * L["uu_VRR"][v, r, p, v]
                    for v in range(Nd):
                        sL += L["ud_V8LL"][p, r, v, v] + L["ud_V8LR"][p, r, v, v]
                        sR += L["ud_V8RR"][p, r, v, v] + L["du_V8LR"][v, v, p, r]
                    P_uL[p, r], P_uR[p, r] = sL, sR
            for p in range(Nd):
                for r in range(Nd):
                    sL, sR = Fraction(0), Fraction(0)
                    for v in range(Nd):
                        sL += L["dd_V8LR"][p, r, v, v] - 2 * L["dd_VLL"][p, v, v, r] - 2 * L["dd_VLL"][v, r, p, v]
                        sR += L["dd_V8LR"][v, v, p, r] - 2 * L["dd_VRR"][p, v, v, r] - 2 * L["dd_VRR"][v, r, p, v]
                    for v in range(Nu):
                        sL += L["ud_V8LL"][v, v, p, r] + L["du_V8LR"][p, r, v, v]
                        sR += L["ud_V8RR"][v, v, p, r] + L["ud_V8LR"][v, v, p, r]
                    P_dL[p, r], P_dR[p, r] = sL, sR

            for tag, Nq, PLq, PRq in [("uu", Nu, P_uL, P_uR), ("dd", Nd, P_dL, P_dR)]:
                for p in range(Nq):
                    for r in range(Nq):
                        for s in range(Nq):
                            for t in range(Nq):
                                for chi, Pq in [("LL", PLq), ("RR", PRq)]:
                                    k = f"{tag}_V{chi}"
                                    val, val_ex = L[k][p, r, s, t], L[k][p, t, s, r]
                                    c = -3 * CF * val - (Fraction(11) / (2 * Nc)) * val + Fraction(11, 2) * val_ex
                                    lt = -(Fraction(6) / (2 * Nc)) * val + Fraction(6, 2) * val_ex
                                    peng = Fraction(0)
                                    if p == t: peng += -Fraction(1, 48) * Pq[s, r]
                                    if s == r: peng += -Fraction(1, 48) * Pq[p, t]
                                    if p == r: peng += Fraction(1, 48) / Nc * Pq[s, t]
                                    if s == t: peng += Fraction(1, 48) / Nc * Pq[p, r]
                                    add_t(k, (p, r, s, t), c + 3 * peng, lt + 4 * peng, -2 * CF * val)
                                v1, v8 = L[f"{tag}_V1LR"][p, r, s, t], L[f"{tag}_V8LR"][p, r, s, t]
                                add_t(f"{tag}_V1LR", (p, r, s, t), -3 * CF * v1 + (CF / (2 * Nc)) * 7 * v8, (CF / (2 * Nc)) * 6 * v8, -2 * CF * v1)
                                c8 = 7 * v1 + (Nc * 7 / 2 - 17 * CF) * v8
                                lt8 = 6 * v1 + (Nc * 6 / 2 - 12 * CF) * v8
                                peng8 = Fraction(0)
                                if p == r: peng8 += Fraction(1, 12) * PRq[s, t]
                                if s == t: peng8 += Fraction(1, 12) * PLq[p, r]
                                add_t(f"{tag}_V8LR", (p, r, s, t), c8 + 3 * peng8, lt8 + 4 * peng8, -2 * CF * v8)

            diag_Nc = Fraction(-11) if fierz_symmetric else Fraction(-10)
            for p in range(Nu):
                for r in range(Nu):
                    for s in range(Nd):
                        for t in range(Nd):
                            for chi, Pu, Pd in [("LL", P_uL, P_dL), ("RR", P_uR, P_dR)]:
                                k1, k8 = f"ud_V1{chi}", f"ud_V8{chi}"
                                v1, v8 = L[k1][p, r, s, t], L[k8][p, r, s, t]
                                add_t(k1, (p, r, s, t), -3 * CF * v1 - (CF / (2 * Nc)) * 11 * v8, -(CF / (2 * Nc)) * 6 * v8, -2 * CF * v1)
                                c8 = -11 * v1 + (diag_Nc * Nc + 19 * CF) * v8
                                lt8 = -6 * v1 + (-6 * Nc + 12 * CF) * v8
                                peng8 = Fraction(0)
                                if p == r: peng8 += Fraction(1, 12) * Pd[s, t]
                                if s == t: peng8 += Fraction(1, 12) * Pu[p, r]
                                add_t(k8, (p, r, s, t), c8 + 3 * peng8, lt8 + 4 * peng8, -2 * CF * v8)
                            v1, v8 = L["ud_V1LR"][p, r, s, t], L["ud_V8LR"][p, r, s, t]
                            add_t("ud_V1LR", (p, r, s, t), -3 * CF * v1 + (CF / (2 * Nc)) * 7 * v8, (CF / (2 * Nc)) * 6 * v8, -2 * CF * v1)
                            c8 = 7 * v1 + (Nc * 7 / 2 - 17 * CF) * v8
                            lt8 = 6 * v1 + (Nc * 6 / 2 - 12 * CF) * v8
                            peng8 = Fraction(0)
                            if p == r: peng8 += Fraction(1, 12) * P_dR[s, t]
                            if s == t: peng8 += Fraction(1, 12) * P_uL[p, r]
                            add_t("ud_V8LR", (p, r, s, t), c8 + 3 * peng8, lt8 + 4 * peng8, -2 * CF * v8)

            for p in range(Nd):
                for r in range(Nd):
                    for s in range(Nu):
                        for t in range(Nu):
                            v1, v8 = L["du_V1LR"][p, r, s, t], L["du_V8LR"][p, r, s, t]
                            add_t("du_V1LR", (p, r, s, t), -3 * CF * v1 + (CF / (2 * Nc)) * 7 * v8, (CF / (2 * Nc)) * 6 * v8, -2 * CF * v1)
                            c8 = 7 * v1 + (Nc * 7 / 2 - 17 * CF) * v8
                            lt8 = 6 * v1 + (Nc * 6 / 2 - 12 * CF) * v8
                            peng8 = Fraction(0)
                            if p == r: peng8 += Fraction(1, 12) * P_uR[s, t]
                            if s == t: peng8 += Fraction(1, 12) * P_dL[p, r]
                            add_t("du_V8LR", (p, r, s, t), c8 + 3 * peng8, lt8 + 4 * peng8, -2 * CF * v8)

            return out_c, out_lt, out_l4

        def mass_power_div_and_dipole(L):
            res = {}
            for q, Nq in [("u", Nu), ("d", Nd)]:
                for p in range(Nq):
                    comb = L[f"{q}{q}_V1LR"][p, p, p, p] - CF * L[f"{q}{q}_V8LR"][p, p, p, p]
                    res[(q, p)] = {
                        "1/t": 2 * comb,
                        "m3_const": Fraction(34, 3) * comb,
                        "m3_lt": Fraction(4) * comb,
                        "dipole_m": 2 * comb,
                    }
            return res

        return zero_coeffs, apply_delta1, mass_power_div_and_dipole

    def add_bilinear(L, f1, chi1, f2, chi2, crossed, coeff):
        t1, i1 = f1
        t2, i2 = f2
        if t1 == t2:
            q = t1 + t1
            if chi1 == chi2:
                k = f"{q}_V{chi1}{chi2}"
                if not crossed:
                    L[k][i1, i1, i2, i2] += coeff / 2
                    L[k][i2, i2, i1, i1] += coeff / 2
                else:
                    L[k][i1, i2, i2, i1] += coeff / 2
                    L[k][i2, i1, i1, i2] += coeff / 2
            else:
                idx = (i1, i1, i2, i2) if chi1 == "L" else (i2, i2, i1, i1)
                if not crossed:
                    L[f"{q}_V1LR"][idx] += coeff
                else:
                    L[f"{q}_V1LR"][idx] += coeff / NC_F
                    L[f"{q}_V8LR"][idx] += -2 * coeff
        else:
            iu, id_, cu, cd = (i1, i2, chi1, chi2) if t1 == "u" else (i2, i1, chi2, chi1)
            if cu == cd:
                k1, k8, idx = f"ud_V1{cu}{cd}", f"ud_V8{cu}{cd}", (iu, iu, id_, id_)
            elif cu == "L":
                k1, k8, idx = "ud_V1LR", "ud_V8LR", (iu, iu, id_, id_)
            else:
                k1, k8, idx = "du_V1LR", "du_V8LR", (id_, id_, iu, iu)
            if not crossed:
                L[k1][idx] += coeff
            else:
                L[k1][idx] += coeff / NC_F
                L[k8][idx] += -2 * coeff

    def build_VA(zero_fn, f1s, c1s, tp1, f2s, c2s, tp2, crossed):
        L = zero_fn()
        ch = {"V": [("L", Fraction(1)), ("R", Fraction(1))], "A": [("L", Fraction(-1)), ("R", Fraction(1))]}
        for f1, c1 in zip(f1s, c1s):
            for f2, c2 in zip(f2s, c2s):
                for ch1, s1 in ch[tp1]:
                    for ch2, s2 in ch[tp2]:
                        add_bilinear(L, f1, ch1, f2, ch2, crossed, c1 * c2 * s1 * s2)
        return L

    def flatten_L(L):
        return np.concatenate([L[k].ravel() for k in sorted(L.keys())])

    def exact_proj(bvecs, tvec):
        m, n = len(tvec), len(bvecs)
        rows = [[bvecs[j][i] for j in range(n)] + [tvec[i]] for i in range(m) if any(bvecs[j][i] != 0 for j in range(n)) or tvec[i] != 0]
        r = 0
        for col in range(n):
            piv = next((i for i in range(r, len(rows)) if rows[i][col] != 0), None)
            if piv is None:
                continue
            rows[r], rows[piv] = rows[piv], rows[r]
            pv = rows[r][col]
            rows[r] = [x / pv for x in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][col] != 0:
                    fac = rows[i][col]
                    rows[i] = [rows[i][k] - fac * rows[r][k] for k in range(n + 1)]
            r += 1
        assert r == n
        for i in range(r, len(rows)):
            if rows[i][n] != 0:
                return None, False
        sol = [rows[i][n] for i in range(n)]
        for i in range(m):
            assert sum(sol[j] * bvecs[j][i] for j in range(n)) == tvec[i]
        return sol, True

    def project_hpv(Nf, fierz_sym=True):
        Nu, Nd = (1 if Nf == 3 else 2), 2
        zfn, d1fn, pdfn = build_left_engine(Nu, Nd, fierz_symmetric=fierz_sym)
        u, d, s, c = ("u", 0), ("d", 0), ("d", 1), ("u", 1)
        ops_e = [
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", False),
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", True),
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", False),
            build_VA(zfn, [s], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", False),
            build_VA(zfn, [s], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", True),
            build_VA(zfn, [s], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", False),
            build_VA(zfn, [s], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", True),
        ]
        ops_o = [
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", False),
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", True),
            build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", False),
            build_VA(zfn, [s], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", False),
            build_VA(zfn, [s], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", True),
            build_VA(zfn, [s], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", False),
            build_VA(zfn, [s], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", True),
        ]
        if Nf == 4:
            ops_e += [
                build_VA(zfn, [c], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", False),
                build_VA(zfn, [c], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "V", True),
                build_VA(zfn, [c], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", False),
                build_VA(zfn, [c], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", True),
            ]
            ops_o += [
                build_VA(zfn, [c], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", False),
                build_VA(zfn, [c], [Fraction(1)], "V", [u, d], [Fraction(1), Fraction(-1)], "A", True),
                build_VA(zfn, [c], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", False),
                build_VA(zfn, [c], [Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", True),
            ]
        th4p = build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "A", True)
        th4 = build_VA(zfn, [u, d], [Fraction(1), Fraction(1)], "A", [u, d], [Fraction(1), Fraction(-1)], "V", True)
        s4p, ok4p = exact_proj([flatten_L(o) for o in ops_e[:3]], flatten_L(th4p))
        s4, ok4 = exact_proj([flatten_L(o) for o in ops_o[:3]], flatten_L(th4))
        assert ok4p and s4p == [Fraction(1), Fraction(-1), Fraction(1)]
        assert ok4 and s4 == [Fraction(1), Fraction(-1), Fraction(1)]

        def run_sec(ops):
            n = len(ops)
            bvecs = [flatten_L(o) for o in ops]
            Mc = np.full((n, n), Fraction(0), dtype=object)
            Mlt = np.full((n, n), Fraction(0), dtype=object)
            Ml4 = np.full((n, n), Fraction(0), dtype=object)
            failed_c = []
            for j, op in enumerate(ops):
                oc, olt, ol4 = d1fn(op)
                sc, okc = exact_proj(bvecs, flatten_L(oc))
                slt, oklt = exact_proj(bvecs, flatten_L(olt))
                sl4, okl4 = exact_proj(bvecs, flatten_L(ol4))
                assert oklt and okl4
                if not okc:
                    failed_c.append(j)
                else:
                    for i in range(n):
                        Mc[i, j], Mlt[i, j], Ml4[i, j] = sc[i], slt[i], sl4[i]
            return Mc, Mlt, Ml4, failed_c, [pdfn(op) for op in ops]

        return run_sec(ops_e), run_sec(ops_o)

    (_, _, _, fail_e, _), (_, _, _, fail_o, _) = project_hpv(3, fierz_sym=False)
    assert fail_e == [4, 6] and fail_o == [4, 6]

    (Mc3, Mlt3, Ml43, fail3_e, pd3_e), (Mc3_o, Mlt3_o, Ml43_o, fail3_o, pd3_o) = project_hpv(3, fierz_sym=True)
    assert fail3_e == [] and fail3_o == []
    assert np.all(Mc3 == Mc3_o) and np.all(Mlt3 == Mlt3_o) and np.all(Ml43 == Ml43_o)
    assert np.all(Ml43 == -2 * CF_F * np.eye(7, dtype=object))

    def gm_raw(nf, nQ):
        return np.array([
            [Fraction(2, 9), Fraction(-2, 3), Fraction(1), Fraction(-3), 0, 0, 0, 0],
            [Fraction(-3, 2) + Fraction(2, 9) * nf, Fraction(9, 2) - Fraction(2, 3) * nf, Fraction(-3, 2), Fraction(-7, 2), 0, 0, 0, 0],
            [Fraction(11, 9), Fraction(-11, 3), 0, 0, 0, 0, 0, 0],
            [Fraction(-3, 2), Fraction(-7, 2), Fraction(-3, 2), Fraction(9, 2), 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, Fraction(1), Fraction(-3)],
            [Fraction(2, 9) * nQ, Fraction(-2, 3) * nQ, 0, 0, Fraction(-3, 2), Fraction(9, 2), Fraction(-3, 2), Fraction(-7, 2)],
            [0, 0, 0, 0, Fraction(1), Fraction(-3), 0, 0],
            [0, 0, 0, 0, Fraction(-3, 2), Fraction(-7, 2), Fraction(-3, 2), Fraction(9, 2)],
        ], dtype=object)

    P3 = np.array([
        [1, 0, 0, 1, 0, 0, 0],
        [0, 1, 0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0, 1, 0],
        [1, -1, 1, 0, 0, 0, 1],
        [0, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 1, 0],
        [0, 0, 0, 0, 0, 0, 1],
    ], dtype=object)
    assert np.all(P3.T @ (-2 * gm_raw(3, 1).T) - (2 * Mlt3) @ P3.T == 0)

    (Mc4, Mlt4, Ml44, fail4_e, _), (Mc4_o, Mlt4_o, Ml44_o, fail4_o, _) = project_hpv(4, fierz_sym=True)
    assert fail4_e == [] and fail4_o == [] and np.all(Mc4 == Mc4_o) and np.all(Mlt4 == Mlt4_o)
    P4 = np.array([
        [1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        [0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0],
        [1, -1, 1, 0, 0, 0, 1, 0, 0, 0, 1],
        [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0],
        [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    ], dtype=object)
    P4_diff = np.array([
        [1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        [0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0],
        [1, -1, 1, 0, 0, 0, 1, 0, 0, 0, 1],
        [0, 0, 0, 1, 0, 0, 0, -1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, -1, 0, 0],
        [0, 0, 0, 0, 0, 1, 0, 0, 0, -1, 0],
        [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, -1],
    ], dtype=object)
    assert np.all(P4.T @ (-2 * gm_raw(4, 2).T) - (2 * Mlt4) @ P4.T == 0)
    assert np.all(P4_diff.T @ (-2 * gm_raw(4, 0).T) - (2 * Mlt4) @ P4_diff.T == 0)
    assert np.linalg.matrix_rank(np.vstack([P4, P4_diff]).astype(float)) == 11
    print("[PASS I.3] Closed-form 7x7 (N_f=3) and 11x11 (N_f=4) HV-Fierz SFTE matrices closed, parity-even == parity-odd,")
    print("           and 49/49 (N_f=3) + 121/121 (N_f=4) entries of gamma_L^(0) = 2 M_lt match Gardner-Muralidhara (2203.00033 Eq. 21) identically.")
    names3 = ["th1'", "th2'", "th3'", "ths1'", "ths2'", "ths3'", "ths4'"]
    print("           Rational 7x7 M_c (Delta_1(L_i)|_const = sum_j M_c[i,j] L_j):")
    for i, nm in enumerate(names3):
        print(f"             {nm:>5s}: " + " ".join(f"{str(Mc3[i, j]):>7s}" for j in range(7)))
    print("           Rational 7x7 gamma_L^(0) = 2*M_lt:")
    for i, nm in enumerate(names3):
        print(f"             {nm:>5s}: " + " ".join(f"{str(2 * Mlt3[i, j]):>7s}" for j in range(7)))

    # -------------------------------------------------------------------------
    # I.4 Power-divergence (1/t), m^3, dipole vector & 2306.03211 Table II-IV test
    # -------------------------------------------------------------------------
    v_1t = [pd[("u", 0)]["1/t"] for pd in pd3_e]
    v_m3c = [pd[("u", 0)]["m3_const"] for pd in pd3_e]
    v_m3l = [pd[("u", 0)]["m3_lt"] for pd in pd3_e]
    v_dip = [pd[("u", 0)]["dipole_m"] for pd in pd3_e]
    assert v_1t == [Fraction(4), Fraction(12), Fraction(-4), 0, 0, 0, 0]
    assert v_m3c == [Fraction(68, 3), Fraction(68), Fraction(-68, 3), 0, 0, 0, 0]
    assert v_m3l == [Fraction(8), Fraction(24), Fraction(-8), 0, 0, 0, 0]
    assert v_dip == [Fraction(4), Fraction(12), Fraction(-4), 0, 0, 0, 0]
    for pd_e, pd_o in zip(pd3_e, pd3_o):
        assert pd_e[("u", 0)]["1/t"] == -pd_e[("d", 0)]["1/t"] and pd_e[("d", 1)]["1/t"] == 0
        assert pd_o[("u", 0)]["1/t"] == 0 and pd_o[("d", 0)]["1/t"] == 0 and pd_o[("d", 1)]["1/t"] == 0

    M1_bd, M2_bd, M3_bd = 1.307, 3.93, -1.320
    c13, c21 = M1_bd + M3_bd, M2_bd - 3.0 * M1_bd
    C_Tib = np.array([-0.055, 0.810, -0.627, 5.09, -2.55, 4.51, -3.36])
    div_proj = C_Tib[0] + 3.0 * C_Tib[1] - C_Tib[2]
    bd_weighted = C_Tib[0] * M1_bd + C_Tib[1] * M2_bd + C_Tib[2] * M3_bd
    bd_div_pred = div_proj * M1_bd
    assert abs(M2_bd / M1_bd - 3.0) < 0.01 and abs(M3_bd / M1_bd + 1.0) < 0.015
    assert abs(c13) / abs(M1_bd) < 0.011 and abs(c21) / abs(M2_bd) < 0.003
    print("[PASS I.4] O(alpha_s^0) power-divergence vector v_div = 4*(1, 3, -1, 0, 0, 0, 0) proved")
    print("           (same vector governs 1/t, m_l^3, and dim-5 dipole; all 7 parity-odd ops have 0).")
    print(f"           2306.03211 Table II test: M2/M1={M2_bd/M1_bd:.4f}, M3/M1={M3_bd/M1_bd:.4f};")
    print(f"           theta1'+theta3'={c13:+.4f} ({(1-abs(c13)/abs(M1_bd))*100:.2f}% cancel), "
          f"theta2'-3theta1'={c21:+.4f} ({(1-abs(c21)/abs(M2_bd))*100:.2f}% cancel);")
    print(f"           Tiburzi projection C1+3C2-C3={div_proj:.4f} predicts {bd_div_pred:.4f} vs bare sum {bd_weighted:.4f} ({bd_div_pred/bd_weighted*100:.2f}%).")

    # -------------------------------------------------------------------------
    # I.5a Conserved-vector-current reconciliation (2601.18883 "+4" vs.
    #      Hieda-Suzuki 1606.04193 / Borgulat 2311.16799 / NDR "-4/3") and
    #      withdrawal of the rev-1 "HV-Fierz = NDR" identity under V_cons^2-norm
    # -------------------------------------------------------------------------
    class Eps:
        """Exact Laurent series c0 + c1*eps (truncated at O(eps^2))."""
        def __init__(self, c0, c1=0):
            self.c0, self.c1 = Fraction(c0), Fraction(c1)
        def __add__(self, o):
            o = o if isinstance(o, Eps) else Eps(o)
            return Eps(self.c0 + o.c0, self.c1 + o.c1)
        def __radd__(self, o): return self + o
        def __sub__(self, o):
            o = o if isinstance(o, Eps) else Eps(o)
            return Eps(self.c0 - o.c0, self.c1 - o.c1)
        def __rsub__(self, o): return Eps(o) - self
        def __neg__(self): return Eps(-self.c0, -self.c1)
        def __mul__(self, o):
            o = o if isinstance(o, Eps) else Eps(o)
            return Eps(self.c0 * o.c0, self.c0 * o.c1 + self.c1 * o.c0)
        def __rmul__(self, o): return self * o
        def __truediv__(self, o):
            o = o if isinstance(o, Eps) else Eps(o)
            return Eps(self.c0 / o.c0, (self.c1 * o.c0 - self.c0 * o.c1) / (o.c0 * o.c0))

    D_e = Eps(4, -2)
    # 1-loop Feynman-gauge vertex numerators (1/4)*gamma^a gamma^r Gamma gamma_r gamma_a:
    #   V_mu (both NDR D-dim and HV 4D): (2 - D)^2 / 4 = 1 - 2*eps
    #   A_mu (HV 4D gammabar_mu gamma_5): (6 - D)^2 / 4 = 1 + 2*eps
    V_vert_ndr = (2 - D_e) * (2 - D_e) / 4
    V_vert_hv = (2 - D_e) * (2 - D_e) / 4
    A_vert_hv = (6 - D_e) * (6 - D_e) / 4
    assert V_vert_ndr.c0 == 1 and V_vert_ndr.c1 == -2
    assert V_vert_hv.c0 == 1 and V_vert_hv.c1 == -2
    assert A_vert_hv.c0 == 1 and A_vert_hv.c1 == 2
    # Bare HV axial shift relative to conserved vector current (Hieda-Suzuki 1606.04193 Eq. 2.6,
    # Borgulat et al. 2311.16799 Eq. A.18): Z_5 = 1 - 4*CF*(as/4pi)
    dA_bare_hv = (A_vert_hv - V_vert_ndr).c1  # +4 (times CF * as/4pi)
    assert dA_bare_hv == Fraction(4)
    # Chiral current J_L = (V - A)/2 in bare HV vs NDR:
    #   <J_L^{bare,HV}> - <J_L^{NDR}> = CF*(as/4pi)*(+2*J_L - 2*J_R)
    dJL_diag_bare = ((V_vert_hv + A_vert_hv) / 2 - V_vert_ndr).c1
    dJL_flip_bare = ((V_vert_hv - A_vert_hv) / 2).c1
    assert dJL_diag_bare == Fraction(2) and dJL_flip_bare == Fraction(-2)
    # Naterop-Stoffer minimal counterterm delta_chi(L_L) = +2*CF*(as/4pi)*L_R (2310.13051,
    # 2507.08926 Eq. 4.4) cancels ONLY the off-diagonal -2*J_R, leaving:
    #   J_{L,R}^{HV,NS} = (1 + 2*CF*as/(4pi)) J_{L,R}^{cons}
    #   V_mu^{HV,NS}    = (1 + 2*CF*as/(4pi)) V_mu^{cons}
    #   A_mu^{HV,NS}    = (1 + 2*CF*as/(4pi)) A_mu^{cons}
    # Equivalently, V_mu^{cons} = Z_V^{HV,NS->cons} V_mu^{HV,NS} with:
    dZV_HVNS_to_cons = -dJL_diag_bare * CF_F  # -2*CF = -8/3
    assert dZV_HVNS_to_cons == Fraction(-8, 3)
    # Reconciling 2601.18883 (eq:DeltaLVLLnuu/eq:DeltaLVLRnuu: -3/2 CF -> zeta_V^{-1} has +3/2 CF)
    # against conserved current (1606.04193 Eqs. 2.14, 2.20: -1/2 CF):
    zetaV_inv_const_HVNS = Fraction(3, 2) * CF_F   # +2 (squared: +4)
    zetaV_inv_const_cons = Fraction(-1, 2) * CF_F  # -2/3 (squared: -4/3)
    assert zetaV_inv_const_HVNS + dZV_HVNS_to_cons == zetaV_inv_const_cons
    assert 2 * zetaV_inv_const_HVNS == Fraction(4)
    assert 2 * zetaV_inv_const_cons == Fraction(-4, 3)
    assert 2 * zetaV_inv_const_HVNS - 2 * zetaV_inv_const_cons == 4 * CF_F == Fraction(16, 3)
    # Under TRUE conserved-vector-current V_cons^2 normalization
    # (dividing by [zeta_{V,cons}^{-1}]^2 = 1 + (as/4pi)*(-4/3 + (8/3)*ln432)):
    #   HV-Fierz: zeta_{++,Vcons}^{-1} = 1 + (as/4pi)*(+1/3 - (-4/3) - 2*lt) = 1 + (as/4pi)*(+5/3 - 2*lt) = 1 + a_s*(+5/12 - 1/2*lt)
    #   NDR(BW):  zeta_{++,Vcons}^{-1} = 1 + (as/4pi)*(-5   - (-4/3) - 2*lt) = 1 + (as/4pi)*(-11/3 - 2*lt) = 1 + a_s*(-11/12 - 1/2*lt)
    c_Vcons_HVF_4pi = Fraction(1, 3) - 2 * zetaV_inv_const_cons
    c_Vcons_NDR_4pi = Fraction(-5) - 2 * zetaV_inv_const_cons
    assert c_Vcons_HVF_4pi == Fraction(5, 3) and c_Vcons_HVF_4pi / 4 == Fraction(5, 12)
    assert c_Vcons_NDR_4pi == Fraction(-11, 3) and c_Vcons_NDR_4pi / 4 == Fraction(-11, 12)
    assert c_Vcons_HVF_4pi - c_Vcons_NDR_4pi == 4 * CF_F == Fraction(16, 3)
    # Multiplying O^{Delta I=2, HV-Fierz} by [Z_V^{HV,NS->cons}]^2 = 1 - 4*CF*(as/4pi) converts HV-Fierz -> NDR(BW):
    assert c_Vcons_HVF_4pi + 2 * dZV_HVNS_to_cons == c_Vcons_NDR_4pi
    print("[PASS I.5a] Conserved-current reconciliation proved from 1-loop D=4-2*eps vertex algebra:")
    print("            Z_5^{HV} = 1 - 4*CF*(as/4pi), V^{HV,NS} = (1 + 2*CF*as/4pi) V^{cons},")
    print("            Z_V^{HV,NS->cons} = 1 - 2*CF*(as/4pi) = 1 - (8/3)*(as/4pi);")
    print("            reconciles 2601.18883 (+4) vs. 1606.04193/2311.16799/NDR (-4/3) via 4 - 16/3 = -4/3.")
    print("            Rev-1 'HV-Fierz = NDR' identity WITHDRAWN: under true V_cons^2-norm,")
    print("            HV-Fierz gives +5/12 - (1/2)*lt vs. NDR -11/12 - (1/2)*lt (diff = +4*CF*(as/4pi) = +4/3 a_s).")

    # -------------------------------------------------------------------------
    # I.5b Direct one-loop 4-quark conversion HV-Fierz -> Buras-Weisz NDR
    #      (LL/RR, LR, Type-1 & Type-2 penguins) for general N_c, cross-checked
    #      against 2603.28517 (zetaInv1, zetaInv2, gamma2 Scheme 2) and
    #      hep-ph/9211304 (Eqs. 3.8, 3.9, 3.13 & full 6x6 2-loop RGE App. C),
    #      and evaluated on 7x7 (N_f=3) and 11x11 (N_f=4) |Delta I|=1 bases
    # -------------------------------------------------------------------------
    TR_F = Fraction(1, 2)
    for Nc_i in [3, 4, 5]:
        Nc = Fraction(Nc_i)
        CF = (Nc * Nc - 1) / (2 * Nc)
        C_same = np.array([[CF, Fraction(0)], [Fraction(1, 2), -Fraction(1, 2 * Nc)]], dtype=object)
        C_1324 = np.array([[-Fraction(1, 2 * Nc), Fraction(1, 2)], [Fraction(1, 2), -Fraction(1, 2 * Nc)]], dtype=object)
        C_1423 = np.array([[-Fraction(1, 2 * Nc), Fraction(1, 2)], [Fraction(0), CF]], dtype=object)

        def cc_1loop(dv, db13, db14):
            pole = 2 * dv.c0 * C_same + 2 * db13.c0 * C_1324 + 2 * db14.c0 * C_1423 - 2 * CF * np.eye(2, dtype=object)
            fin = 2 * dv.c1 * C_same + 2 * db13.c1 * C_1324 + 2 * db14.c1 * C_1423
            return pole, fin

        # NDR (Buras-Weisz / Dekens-Stoffer 1908.05295 Eq. 4.7 with b_ev = c_ev = 1):
        p_LL_n, f_LL_n = cc_1loop(Eps(1, -2), -Eps(16, -4) / 4, Eps(4, -8) / 4)
        p_LR_n, f_LR_n = cc_1loop(Eps(1, -2), -Eps(4, 4) / 4, Eps(16, -16) / 4)
        # Naterop-Stoffer HV (2310.13051 Sec. 3.2.2 Eq. 3.7 un-antisymmetrized E^{V(2)}):
        p_LL_h, f_LL_h = cc_1loop(Eps(1, 0), -Eps(16, 0) / 4, Eps(4, -4) / 4)
        p_LR_h, f_LR_h = cc_1loop(Eps(1, 0), -Eps(4, 0) / 4, Eps(16, -4) / 4)
        assert np.all(p_LL_n == p_LL_h) and np.all(p_LR_n == p_LR_h)
        Delta_ev_op = np.array([[Fraction(0), Fraction(0)], [Fraction(-1), Nc]], dtype=object)
        # Delta Z^{NDR(BW) <- HV-Fierz} = -(f_HV-Fierz - f_NDR):
        DZ_LL_dx = -((f_LL_h + Delta_ev_op) - f_LL_n)
        DZ_LR_dx = -(f_LR_h - f_LR_n)
        assert np.all(DZ_LL_dx == -4 * CF * np.eye(2, dtype=object))
        assert np.all(DZ_LR_dx == np.array([[-2 * Nc + Fraction(6, Nc), Fraction(-4)],
                                            [Fraction(-3), -3 * Nc + Fraction(6, Nc)]], dtype=object))
        # Basis transform to (V1, V8) with anti-Hermitian T^A (2601.18883):
        S_op = np.array([[Fraction(1), Fraction(0)], [Fraction(1, 2 * Nc), Fraction(-1, 2)]], dtype=object)
        S_op_inv = np.array([[Fraction(1), Fraction(0)], [Fraction(1, Nc), Fraction(-2)]], dtype=object)
        DZ_LR_18 = S_op @ DZ_LR_dx @ S_op_inv
        assert np.all(DZ_LR_18 == np.array([[-4 * CF, Fraction(8)],
                                            [4 * CF / Nc, -3 * Nc + Fraction(10, Nc)]], dtype=object))

        # Independent cross-check against 2603.28517 Zeta.py (Scheme 2: E11=E12=E13=E14=8):
        z_LL_HVF_dx = np.array([[3 * CF + Fraction(11, 2 * Nc), Fraction(-11, 2)],
                                [Fraction(-11, 2), 3 * CF + Fraction(11, 2 * Nc)]], dtype=object)
        z_LR_HVF_dx = np.array([[3 * CF - Fraction(7, 2 * Nc), Fraction(7, 2)],
                                [Fraction(0), 10 * CF]], dtype=object)
        S_herm = np.array([[Fraction(1), Fraction(0)], [-Fraction(1, 2 * Nc), Fraction(1, 2)]], dtype=object)
        S_herm_inv = np.array([[Fraction(1), Fraction(0)], [Fraction(1, Nc), Fraction(2)]], dtype=object)
        E_s2 = Fraction(8)
        z1_2603 = 4 * np.array([
            [TR_F / (4 * Nc) - Nc * TR_F / 4, Fraction(-3, 4) - E_s2 / 4],
            [(-3 - E_s2) * TR_F ** 2 / 4 + (3 + E_s2) * TR_F ** 2 / (4 * Nc ** 2),
             (7 + 2 * E_s2) * TR_F / (4 * Nc) + (6 - E_s2) * Nc * TR_F / 8],
        ], dtype=object)
        assert np.all(z_LL_HVF_dx + DZ_LL_dx == S_herm_inv @ z1_2603 @ S_herm)
        M_fierz = np.array([[Fraction(1, Nc), Fraction(2)], [Fraction(1), Fraction(0)]], dtype=object)
        M_fierz_inv = np.array([[Fraction(0), Fraction(1)], [Fraction(1, 2), -Fraction(1, 2 * Nc)]], dtype=object)
        z2_2603 = 4 * np.array([
            [-TR_F / Nc + Nc * TR_F, Fraction(1, 2) - E_s2 / 4],
            [(2 - E_s2) * TR_F ** 2 / 4 - (2 - E_s2) * TR_F ** 2 / (4 * Nc ** 2),
             (-4 + E_s2) * TR_F / (2 * Nc) + (6 - E_s2) * Nc * TR_F / 8],
        ], dtype=object)
        assert np.all(z_LR_HVF_dx + DZ_LR_dx == M_fierz @ z2_2603 @ M_fierz_inv)

    # Full 6x6 2-loop RGE cross-check (current-current + Type-1 & Type-2 penguins) against
    # hep-ph/9211304 App. C (for N_f=3,4,5) AND 2603.28517 gamma2 (Scheme 2) vs 9211304 gamma_LR^(1,NDR):
    for nf_i in [3, 4, 5]:
        f = Fraction(nf_i)
        b0 = Fraction(11) - Fraction(2, 3) * f
        P_vec = np.array([0, 0, Fraction(-1, 3), Fraction(1), Fraction(-1, 3), Fraction(1)], dtype=object)
        g0_6 = np.full((6, 6), Fraction(0), dtype=object)
        g0_6[0:2, 0:2] = [[Fraction(-2), Fraction(6)], [Fraction(6), Fraction(-2)]]
        g0_6[2:4, 2:4] = [[Fraction(-2), Fraction(6)], [Fraction(6), Fraction(-2)]]
        g0_6[4:6, 4:6] = [[Fraction(2), Fraction(-6)], [Fraction(0), Fraction(-16)]]
        g0_6[1, :] += Fraction(2, 3) * P_vec
        g0_6[2, :] += Fraction(4, 3) * P_vec
        g0_6[3, :] += Fraction(2, 3) * f * P_vec
        g0_6[5, :] += Fraction(2, 3) * f * P_vec
        Dr_BJLW = np.full((6, 6), Fraction(0), dtype=object)
        Dr_BJLW[0:2, 0:2] = [[Fraction(14, 3), Fraction(2)], [Fraction(2), Fraction(14, 3)]]
        Dr_BJLW[2:4, 2:4] = [[Fraction(14, 3), Fraction(2)], [Fraction(2), Fraction(14, 3)]]
        Dr_BJLW[4:6, 4:6] = [[Fraction(10, 3), Fraction(6)], [Fraction(4), Fraction(28, 3)]]
        Dr_BJLW[1, :] += Fraction(-1, 3) * P_vec
        Dr_BJLW[2, :] += Fraction(-2, 3) * P_vec
        g1_NDR_6 = np.array([
            [Fraction(-21, 2) - Fraction(2, 9) * f, Fraction(7, 2) + Fraction(2, 3) * f, Fraction(79, 9), Fraction(-7, 3), Fraction(-65, 9), Fraction(-7, 3)],
            [Fraction(7, 2) + Fraction(2, 3) * f, Fraction(-21, 2) - Fraction(2, 9) * f, Fraction(-202, 243), Fraction(1354, 81), Fraction(-1192, 243), Fraction(904, 81)],
            [0, 0, Fraction(-5911, 486) + Fraction(71, 9) * f, Fraction(5983, 162) + Fraction(1, 3) * f, Fraction(-2384, 243) - Fraction(71, 9) * f, Fraction(1808, 81) - Fraction(1, 3) * f],
            [0, 0, Fraction(379, 18) + Fraction(56, 243) * f, Fraction(-91, 6) + Fraction(808, 81) * f, Fraction(-130, 9) - Fraction(502, 243) * f, Fraction(-14, 3) + Fraction(646, 81) * f],
            [0, 0, Fraction(-61, 9) * f, Fraction(-11, 3) * f, Fraction(71, 3) + Fraction(61, 9) * f, Fraction(-99) + Fraction(11, 3) * f],
            [0, 0, Fraction(-682, 243) * f, Fraction(106, 81) * f, Fraction(-225, 2) + Fraction(1676, 243) * f, Fraction(-1343, 6) + Fraction(1348, 81) * f],
        ], dtype=object)
        g1_HV_6 = np.array([
            [Fraction(553, 6) - Fraction(58, 9) * f, Fraction(95, 2) - 2 * f, Fraction(23, 3), Fraction(1), Fraction(-25, 3), Fraction(1)],
            [Fraction(95, 2) - 2 * f, Fraction(553, 6) - Fraction(58, 9) * f, Fraction(-418, 243), Fraction(850, 81), Fraction(-1210, 243), Fraction(490, 81)],
            [0, 0, Fraction(43121, 486) + Fraction(11, 9) * f, Fraction(11095, 162) - f, Fraction(-2420, 243) - Fraction(25, 3) * f, Fraction(980, 81) + f],
            [0, 0, Fraction(377, 6) - Fraction(904, 243) * f, Fraction(565, 6) + Fraction(328, 81) * f, Fraction(-50, 3) - Fraction(1210, 243) * f, Fraction(2) + Fraction(490, 81) * f],
            [0, 0, Fraction(-73, 9) * f, Fraction(1, 3) * f, Fraction(121) + f, Fraction(-39) - Fraction(1, 3) * f],
            [0, 0, Fraction(-1246, 243) * f, Fraction(382, 81) * f, Fraction(95, 2) - Fraction(580, 243) * f, Fraction(-85, 2) + Fraction(436, 81) * f],
        ], dtype=object)
        assert np.all(g1_NDR_6 + (Dr_BJLW @ g0_6 - g0_6 @ Dr_BJLW) + 2 * b0 * Dr_BJLW == g1_HV_6)
        # Verify 2603.28517 gamma2 (Scheme 2) Fierz-mapped to (Q5, Q6) matches 9211304 current-current NDR LR block:
        NC, E13, E14 = Fraction(3), Fraction(8), Fraction(8)
        g2_mat = 32 * np.array([
            [(133 * TR_F ** 2) / 24 - (21 * TR_F ** 2) / (16 * NC ** 2) - (203 * NC ** 2 * TR_F ** 2) / 48 - (5 * f * TR_F ** 2) / (12 * NC) + (5 * NC * f * TR_F ** 2) / 12,
             (-9 * TR_F) / (4 * NC) - (53 * NC * TR_F) / 48 + (5 * (4 - E14) * NC * TR_F) / 6 + (f * TR_F) / 6 - ((4 - E14) * f * TR_F) / 12],
            [(9 * TR_F ** 3) / (4 * NC ** 3) - (127 * TR_F ** 3) / (48 * NC) - ((4 - E13) * TR_F ** 3) / (12 * NC) + (19 * NC * TR_F ** 3) / 48 + ((4 - E13) * NC * TR_F ** 3) / 12 + (f * TR_F ** 3) / 6 - ((4 - E13) * f * TR_F ** 3) / 12 - (f * TR_F ** 3) / (6 * NC ** 2) + ((4 - E13) * f * TR_F ** 3) / (12 * NC ** 2),
             (29 * TR_F ** 2) / 8 - (11 * (4 - E14) * TR_F ** 2) / 12 + (51 * TR_F ** 2) / (16 * NC ** 2) + (11 * NC ** 2 * TR_F ** 2) / 12 + (11 * (4 - E14) * NC ** 2 * TR_F ** 2) / 48 - (3 * f * TR_F ** 2) / (4 * NC) + ((4 - E14) * f * TR_F ** 2) / (6 * NC) - (NC * f * TR_F ** 2) / 6 - ((4 - E14) * NC * f * TR_F ** 2) / 24],
        ], dtype=object)
        Mf3 = np.array([[Fraction(1, 3), Fraction(2)], [Fraction(1), Fraction(0)]], dtype=object)
        Mf3i = np.array([[Fraction(0), Fraction(1)], [Fraction(1, 2), Fraction(-1, 6)]], dtype=object)
        g1_LR_NDR_cc = np.array([[Fraction(71, 3) - Fraction(22, 9) * f, Fraction(-99) + Fraction(22, 3) * f],
                                 [Fraction(-225, 2) + 4 * f, Fraction(-1343, 6) + Fraction(68, 9) * f]], dtype=object)
        assert np.all(Mf3 @ g2_mat @ Mf3i == g1_LR_NDR_cc)

    # Exact un-Fierzed 4-quark operator engine to evaluate HV-Fierz and NDR(BW) directly on
    # the 7-operator (N_f=3) and 11-operator (N_f=4) Petschlies bases (even & odd):
    def compute_unfierzed_scheme(Nf, scheme):
        Nc, CF = NC_F, CF_F
        def canon(f1, f2, f3, f4, c1, c2, col):
            return (f1, f2, f3, f4, c1, c2, col) if (f1, f2, c1) <= (f3, f4, c2) else (f3, f4, f1, f2, c2, c1, col)
        def add_op(D, key, val):
            if val == 0: return
            k = canon(*key)
            D[k] = D.get(k, Fraction(0)) + val
            if D[k] == 0: del D[k]
        def make_VA(f1s, w1s, tp1, f2s, w2s, tp2, col):
            ch = {"V": [("L", Fraction(1)), ("R", Fraction(1))], "A": [("L", Fraction(-1)), ("R", Fraction(1))]}
            D = {}
            for f1, w1 in zip(f1s, w1s):
                for f2, w2 in zip(f2s, w2s):
                    for c1, s1 in ch[tp1]:
                        for c2, s2 in ch[tp2]:
                            add_op(D, (f1, f1, f2, f2, c1, c2, col), w1 * w2 * s1 * s2)
            return D
        def fierz_4d(D):
            out = {}
            for (f1, f2, f3, f4, c1, c2, col), val in D.items():
                if col == "cross" and c1 == c2 and f1 == f2 == f3 == f4:
                    add_op(out, (f1, f2, f3, f4, c1, c2, "dir"), val)
                else:
                    add_op(out, (f1, f2, f3, f4, c1, c2, col), val)
            return out

        u, d, s, c = 0, 1, 2, 3
        ops_e = [
            make_VA([u, d], [1, 1], "V", [u, d], [1, -1], "V", "dir"),
            make_VA([u, d], [1, 1], "V", [u, d], [1, -1], "V", "cross"),
            make_VA([u, d], [1, 1], "A", [u, d], [1, -1], "A", "dir"),
            make_VA([s], [1], "V", [u, d], [1, -1], "V", "dir"),
            make_VA([s], [1], "V", [u, d], [1, -1], "V", "cross"),
            make_VA([s], [1], "A", [u, d], [1, -1], "A", "dir"),
            make_VA([s], [1], "A", [u, d], [1, -1], "A", "cross"),
        ]
        th4_e = make_VA([u, d], [1, 1], "A", [u, d], [1, -1], "A", "cross")
        ops_o = [
            make_VA([u, d], [1, 1], "V", [u, d], [1, -1], "A", "dir"),
            make_VA([u, d], [1, 1], "V", [u, d], [1, -1], "A", "cross"),
            make_VA([u, d], [1, 1], "A", [u, d], [1, -1], "V", "dir"),
            make_VA([s], [1], "V", [u, d], [1, -1], "A", "dir"),
            make_VA([s], [1], "V", [u, d], [1, -1], "A", "cross"),
            make_VA([s], [1], "A", [u, d], [1, -1], "V", "dir"),
            make_VA([s], [1], "A", [u, d], [1, -1], "V", "cross"),
        ]
        th4_o = make_VA([u, d], [1, 1], "A", [u, d], [1, -1], "V", "cross")
        if Nf == 4:
            ops_e += [make_VA([c], [1], t1, [u, d], [1, -1], t2, col) for t1, t2 in [("V", "V"), ("A", "A")] for col in ["dir", "cross"]]
            ops_o += [make_VA([c], [1], t1, [u, d], [1, -1], t2, col) for t1, t2 in [("V", "A"), ("A", "V")] for col in ["dir", "cross"]]

        z_LL_HVF = np.array([[3 * CF + Fraction(11, 2 * Nc), Fraction(-11, 2)], [Fraction(-11, 2), 3 * CF + Fraction(11, 2 * Nc)]], dtype=object)
        z_LR_HVF = np.array([[3 * CF - Fraction(7, 2 * Nc), Fraction(7, 2)], [Fraction(0), 10 * CF]], dtype=object)
        z_LL_lt = np.array([[Fraction(3, Nc), Fraction(-3)], [Fraction(-3), Fraction(3, Nc)]], dtype=object)
        z_LR_lt = np.array([[-Fraction(3, Nc), Fraction(3)], [Fraction(0), 6 * CF]], dtype=object)
        if scheme == "HV-Fierz":
            z_LL_c, z_LR_c, c_p1, c_p2 = z_LL_HVF, z_LR_HVF, Fraction(-1, 4), Fraction(-1, 4)
        elif scheme == "NDR(BW)":
            z_LL_c = z_LL_HVF - 4 * CF * np.eye(2, dtype=object)
            z_LR_c = z_LR_HVF - np.array([[2 * Nc - Fraction(6, Nc), Fraction(4)], [Fraction(3), 3 * Nc - Fraction(6, Nc)]], dtype=object)
            c_p1, c_p2 = Fraction(-1, 4), Fraction(1, 12)
        else:
            raise ValueError(scheme)

        def apply_op(op_d):
            oc, olt = {}, {}
            def add_p(p, r, chi, cc, clt):
                for q in range(Nf):
                    for chip in ("L", "R"):
                        add_op(oc, (p, r, q, q, chi, chip, "cross"), cc)
                        add_op(oc, (p, r, q, q, chi, chip, "dir"), -cc / Nc)
                        add_op(olt, (p, r, q, q, chi, chip, "cross"), clt)
                        add_op(olt, (p, r, q, q, chi, chip, "dir"), -clt / Nc)
            for (f1, f2, f3, f4, c1, c2, col), val in op_d.items():
                idx_in = 0 if col == "dir" else 1
                zc, zlt = (z_LL_c, z_LL_lt) if c1 == c2 else (z_LR_c, z_LR_lt)
                add_op(oc, (f1, f2, f3, f4, c1, c2, "dir"), val * zc[idx_in, 0])
                add_op(oc, (f1, f2, f3, f4, c1, c2, "cross"), val * zc[idx_in, 1])
                add_op(olt, (f1, f2, f3, f4, c1, c2, "dir"), val * zlt[idx_in, 0])
                add_op(olt, (f1, f2, f3, f4, c1, c2, "cross"), val * zlt[idx_in, 1])
                if col == "cross":
                    if f1 == f2: add_p(f3, f4, c2, val * c_p1, val * Fraction(-1, 3))
                    if f3 == f4: add_p(f1, f2, c1, val * c_p1, val * Fraction(-1, 3))
                elif c1 == c2:
                    if f2 == f3: add_p(f1, f4, c1, val * c_p2, val * Fraction(-1, 3))
                    if f4 == f1: add_p(f3, f2, c1, val * c_p2, val * Fraction(-1, 3))
            return oc, olt

        def proj(b_ops, t_d):
            b_r = [fierz_4d(o) for o in b_ops]
            t_r = fierz_4d(t_d)
            ks = sorted(set().union(*(o.keys() for o in b_r), t_r.keys()))
            return exact_proj([[o.get(k, Fraction(0)) for k in ks] for o in b_r], [t_r.get(k, Fraction(0)) for k in ks])

        def run_s(ops, th4):
            n = len(ops)
            Zc = np.full((n, n), Fraction(0), dtype=object)
            Zlt = np.full((n, n), Fraction(0), dtype=object)
            for i in range(n):
                oc, olt = apply_op(ops[i])
                sc, okc = proj(ops, oc)
                slt, oklt = proj(ops, olt)
                assert okc and oklt
                for j in range(n): Zc[i, j], Zlt[i, j] = sc[j], slt[j]
            oc4, _ = apply_op(th4)
            sc4, ok4 = proj(ops, oc4)
            assert ok4
            fierz_shift = [sc4[j] - (Zc[0, j] - Zc[1, j] + Zc[2, j]) for j in range(n)]
            return Zc, Zlt, fierz_shift

        Zc_e, Zlt_e, fs_e = run_s(ops_e, th4_e)
        Zc_o, Zlt_o, fs_o = run_s(ops_o, th4_o)
        assert np.all(Zc_e == Zc_o) and np.all(Zlt_e == Zlt_o) and fs_e == fs_o
        return Zc_e, Zlt_e, fs_e

    Zc3_HVF, Zlt3_HVF, fs3_HVF = compute_unfierzed_scheme(3, "HV-Fierz")
    Zc3_NDR, Zlt3_NDR, fs3_NDR = compute_unfierzed_scheme(3, "NDR(BW)")
    Zc4_HVF, Zlt4_HVF, fs4_HVF = compute_unfierzed_scheme(4, "HV-Fierz")
    Zc4_NDR, Zlt4_NDR, fs4_NDR = compute_unfierzed_scheme(4, "NDR(BW)")
    assert np.all(-Zc3_HVF.T == Mc3) and np.all(-Zlt3_HVF.T == Mlt3)
    assert np.all(-Zc4_HVF.T == Mc4) and np.all(-Zlt4_HVF.T == Mlt4)
    assert np.all(Zlt3_NDR == Zlt3_HVF) and np.all(Zlt4_NDR == Zlt4_HVF)
    assert fs3_HVF == [Fraction(0)] * 7 and fs4_HVF == [Fraction(0)] * 11
    assert fs3_NDR == [Fraction(4, 9), Fraction(-4, 3), 0, Fraction(4, 9), Fraction(-4, 3), 0, 0]
    assert fs4_NDR == [Fraction(4, 9), Fraction(-4, 3), 0, Fraction(4, 9), Fraction(-4, 3), 0, 0, Fraction(4, 9), Fraction(-4, 3), 0, 0]
    DZ3_NDR = Zc3_NDR - Zc3_HVF
    Mc3_NDR = -Zc3_NDR.T
    DZ4_NDR = Zc4_NDR - Zc4_HVF
    print("[PASS I.5b] One-loop conversion HV-Fierz -> Buras-Weisz NDR(BW) proved for N_c=3,4,5:")
    print("            LL/RR: Delta Z = -4*CF*I_2; LR(dir,cross): [[-2Nc+6/Nc, -4], [-3, -3Nc+6/Nc]]")
    print("            (matching 2603.28517 zetaInv1/zetaInv2/gamma2 Scheme 2 & 36/36 entries of 9211304 App. C 2-loop RGEs);")
    print("            N_f=3 (7x7) and N_f=4 (11x11) NDR(BW) matrices closed, parity-even == parity-odd,")
    print("            and NDR 1-loop penguin Fierz shift on th4'-(th1'-th2'+th3') = (4/9,-4/3,0, 4/9,-4/3,0,0) verified.")
    print("            Rational 7x7 Delta Z^{NDR(BW) <- HV-Fierz} (acting on O):")
    for i, nm in enumerate(names3):
        print(f"              {nm:>5s}: " + " ".join(f"{str(DZ3_NDR[i, j]):>7s}" for j in range(7)))
    print("            Rational 7x7 M_c^{NDR(BW)} = -Z_c^{NDR(BW),T} (acting on L):")
    for i, nm in enumerate(names3):
        print(f"              {nm:>5s}: " + " ".join(f"{str(Mc3_NDR[i, j]):>7s}" for j in range(7)))

    # -------------------------------------------------------------------------
    # I.5c Exact 2-loop NDR RGE identity between 2603.28517 Eq. (50)/(58) and
    #      Tiburzi 1207.4996 MSbar-NDR, NNLO |Delta I|=2 V_cons^2-norm scan,
    #      and corrected 7x7 (N_f=3) & 11x11 (N_f=4) V_cons^2-norm eigenvalues
    # -------------------------------------------------------------------------
    for nf in [3, 4, 5]:
        b0 = Fraction(11) - Fraction(2, 3) * nf
        g0 = Fraction(4)
        g1_NDR = Fraction(-7) + Fraction(4, 9) * nf
        c1_rat = Fraction(-5, 4)
        d1_rat = Fraction(-83, 32) + Fraction(7, 36) * nf
        d2_rat = Fraction(-9, 16) + Fraction(1, 24) * nf
        assert -(b0 / 2) * Fraction(-1, 2) + 4 * d2_rat == -(g0 / 4) * Fraction(-1, 2)
        g1_imp = 16 * (-(g0 / 4) * c1_rat + (b0 / 2) * c1_rat - 2 * d1_rat)
        assert g1_imp == g1_NDR

    def run_as_2loop(mu_t, mu0, as0, nf):
        b0 = 11.0 - 2.0 * nf / 3.0
        b1 = 102.0 - 38.0 * nf / 3.0
        sol = solve_ivp(
            lambda t, y: [-b0 * y[0] ** 2 - b1 * y[0] ** 3],
            [0.0, np.log((mu_t / mu0) ** 2)],
            [as0 / (4 * np.pi)],
            rtol=1e-13,
            atol=1e-15,
        )
        return 4 * np.pi * sol.y[0, -1]

    MZ, MW, mb = 91.1880, 80.377, 4.18
    as_MZ = 0.1180
    as_MW = run_as_2loop(MW, MZ, as_MZ, 5)
    as_mb = run_as_2loop(mb, MZ, as_MZ, 5)
    as_2 = run_as_2loop(2.0, mb, as_mb, 4)

    CZ0, CW0 = 0.5 - 0.23122, -0.5 * (0.97373 ** 2)
    C0 = CZ0 + CW0
    fZ = CZ0 / C0

    def li2(x):
        return float(spence(1.0 - x))

    c_chi_A, c_chi_F = -23.7947, 30.3914
    c_chi_R = (
        -131 / 18 + (46 / 3) * (np.pi ** 2 / 6) + (944 / 9) * np.log(2) + (160 / 3) * np.log(2) ** 2
        - (172 / 3) * np.log(3) + (104 / 3) * np.log(2) * np.log(3) - (178 / 3) * np.log(3) ** 2
        + (8 / 3) * li2(1 / 9) - (400 / 3) * li2(1 / 3) + (112 / 3) * li2(3 / 4)
    )
    assert abs(c_chi_R - (-3.92255)) < 1e-4

    def zeta_inv_ringed(as_mu, nf, mu, t_GeV2, order=2):
        a_s = as_mu / np.pi
        L = np.log(2.0 * (mu ** 2) * t_GeV2) + GAMMA_E
        if order == 0:
            return 1.0
        z1 = a_s * (-5 / 4 + (8 / 3) * np.log(2) + 2 * np.log(3) - 0.5 * L)
        if order == 1:
            return 1.0 + z1
        c_chi2 = 4.0 * c_chi_A + (16.0 / 9.0) * c_chi_F + (2.0 / 3.0) * nf * c_chi_R
        z2_0 = (
            -c_chi2 / 8.0 + 62527 / 3600 - (85 / 288) * nf + (409 / 288 - nf / 8) * (np.pi ** 2 / 6)
            + (367 / 24) * np.log(2) + (22 / 9) * np.log(2) ** 2 + 8 * np.log(2) * np.log(3)
            - (397 / 16) * np.log(3) + 3 * np.log(3) ** 2 - (883 / 48) * li2(0.25)
        )
        z2_1 = -83 / 32 + (7 / 36) * nf + (6 - (4 / 9) * nf) * np.log(2) + (9 / 2 - nf / 3) * np.log(3)
        z2_2 = -9 / 16 + nf / 24
        return 1.0 + z1 + (a_s ** 2) * (z2_0 + z2_1 * L + z2_2 * (L ** 2))

    def zeta_inv_Vnorm(as_mu, nf, mu, t_GeV2, order=2):
        a_s = as_mu / np.pi
        L = np.log(2.0 * (mu ** 2) * t_GeV2) + GAMMA_E
        if order == 0:
            return 1.0
        NC, TR, z2 = 3.0, 0.5, np.pi ** 2 / 6.0
        val = 1.0 + a_s * ((-11 * TR) / 4.0 - (3 * L * TR) / 2.0 + (11 * TR) / (4.0 * NC) + (3 * L * TR) / (2.0 * NC))
        if order == 1:
            return val
        c2 = (
            (917 * TR ** 2) / 60.0 + (121 * L * TR ** 2) / 12.0 + (5 * L ** 2 * TR ** 2) / 2.0
            + (27 * TR ** 2) / (10.0 * NC ** 3) + (1119 * TR ** 2) / (100.0 * NC ** 2)
            + (123 * L * TR ** 2) / (16.0 * NC ** 2) + (9 * L ** 2 * TR ** 2) / (8.0 * NC ** 2)
            - (644 * TR ** 2) / (25.0 * NC) - (105 * L * TR ** 2) / (8.0 * NC) - (9 * L ** 2 * TR ** 2) / (4.0 * NC)
            - (1123 * NC * TR ** 2) / 300.0 - (223 * L * NC * TR ** 2) / 48.0 - (11 * L ** 2 * NC * TR ** 2) / 8.0
            + (33 * NC ** 2 * TR ** 2) / 100.0 + (55 * nf * TR ** 2) / 48.0 + (5 * L * nf * TR ** 2) / 6.0
            + (L ** 2 * nf * TR ** 2) / 4.0 - (55 * nf * TR ** 2) / (48.0 * NC) - (5 * L * nf * TR ** 2) / (6.0 * NC)
            - (L ** 2 * nf * TR ** 2) / (4.0 * NC) - (TR ** 2 * z2) / 8.0 - (3 * TR ** 2 * z2) / (16.0 * NC ** 2)
            + (7 * TR ** 2 * z2) / (8.0 * NC) - (9 * NC * TR ** 2 * z2) / 16.0 + (nf * TR ** 2 * z2) / 4.0
            - (nf * TR ** 2 * z2) / (4.0 * NC) + (49 * TR ** 2 * np.log(2)) / 4.0
            - (19 * TR ** 2 * np.log(2)) / (2.0 * NC ** 2) + (19 * TR ** 2 * np.log(2)) / (2.0 * NC)
            - (49 * NC * TR ** 2 * np.log(2)) / 4.0 - (81 * TR ** 2 * np.log(3)) / 8.0
            + (27 * TR ** 2 * np.log(3)) / (4.0 * NC ** 2) - (27 * TR ** 2 * np.log(3)) / (4.0 * NC)
            + (81 * NC * TR ** 2 * np.log(3)) / 8.0 - (45 * TR ** 2 * li2(0.25)) / 8.0
            - (45 * TR ** 2 * li2(0.25)) / (4.0 * NC ** 2) + (81 * TR ** 2 * li2(0.25)) / (4.0 * NC)
            - (27 * NC * TR ** 2 * li2(0.25)) / 8.0
        )
        return val + (a_s ** 2) * c2

    def C_NDR_ratio_nf4(mu):
        g0 = 4.0
        c_MW = (1.0 + (-3.0 + 4.0 * fZ * np.log(MW / MZ)) * as_MW / (4 * np.pi)) * (1.0 + (20.0 / 3.0) * as_MW / (4 * np.pi))

        def seg(mu_lo, mu_hi, as_hi, nf):
            b0, b1, g1 = 11.0 - 2.0 * nf / 3.0, 102.0 - 38.0 * nf / 3.0, -7.0 + 4.0 * nf / 9.0
            as_lo = run_as_2loop(mu_lo, mu_hi, as_hi, nf)
            a_hi, a_lo = as_hi / (4 * np.pi), as_lo / (4 * np.pi)
            lnU = -(g0 / (2 * b0)) * np.log(a_lo / a_hi) + ((g0 * b1 - g1 * b0) / (2 * b0 * b1)) * np.log((b0 + b1 * a_lo) / (b0 + b1 * a_hi))
            return np.exp(lnU), as_lo

        U5, as_b = seg(mb, MW, as_MW, 5)
        U4, as_m = seg(mu, mb, as_b, 4)
        return c_MW * U5 * U4, as_m

    t_020 = (0.20 / HBARC_GEV) ** 2 / 8.0
    mus = [1.5, 2.0, 2.5, 3.0, 4.0]
    ring_lo, ring_nlo, ring_nnlo = [], [], []
    vn_nlo, vn_nnlo = [], []
    for mu in mus:
        Cr, as_m = C_NDR_ratio_nf4(mu)
        ring_lo.append(Cr)
        ring_nlo.append(Cr * zeta_inv_ringed(as_m, 4, mu, t_020, 1))
        ring_nnlo.append(Cr * zeta_inv_ringed(as_m, 4, mu, t_020, 2))
        vn_nlo.append(Cr * zeta_inv_Vnorm(as_m, 4, mu, t_020, 1))
        vn_nnlo.append(Cr * zeta_inv_Vnorm(as_m, 4, mu, t_020, 2))

    spread = lambda arr: (max(arr) - min(arr)) / np.mean(arr) * 100.0
    assert spread(vn_nnlo) < 1.1 and spread(vn_nnlo) < spread(vn_nlo) < spread(ring_lo)

    lt_020 = np.log(2.0 * (2.0 ** 2) * t_020) + GAMMA_E
    # Ringed and true V_cons^2-normalized spectra at mu=2 GeV, sqrt(8t)=0.20 fm
    # (true V_cons^2-norm divides by [zeta_{V,cons}^{-1}]^2 = 1 + (as/4pi)*(-CF + 2*CF*ln432),
    #  i.e. replaces +2*CF*ln(432)*I in zeta^{-1} by +CF*I = +(4/3)*I!):
    def eval_spectra(Zc_obj, Zlt_obj):
        n = Zc_obj.shape[0]
        Zcf, Zltf = Zc_obj.astype(float), Zlt_obj.astype(float)
        Z_ring = np.eye(n) + (as_2 / (4 * np.pi)) * (Zcf + Zltf * lt_020 + 2 * float(CF_F) * np.log(432.0) * np.eye(n))
        Z_vcons = np.eye(n) + (as_2 / (4 * np.pi)) * (Zcf + float(CF_F) * np.eye(n) + Zltf * lt_020)
        ev_r = np.linalg.eigvals(Z_ring)
        ev_v = np.linalg.eigvals(Z_vcons)
        assert np.max(np.abs(np.imag(ev_r))) < 1e-12 and np.max(np.abs(np.imag(ev_v))) < 1e-12
        return np.sort(np.real(ev_r)), np.sort(np.real(ev_v))

    e3_HVF_r, e3_HVF_v = eval_spectra(Zc3_HVF, Zlt3_HVF)
    e3_NDR_r, e3_NDR_v = eval_spectra(Zc3_NDR, Zlt3_NDR)
    e3_HVC_r, e3_HVC_v = eval_spectra(Zc3_HVF - 4 * CF_F * np.eye(7, dtype=object), Zlt3_HVF)
    e4_HVF_r, e4_HVF_v = eval_spectra(Zc4_HVF, Zlt4_HVF)
    e4_NDR_r, e4_NDR_v = eval_spectra(Zc4_NDR, Zlt4_NDR)
    # Cross-check: pure LL+RR Fierz-symmetric strange mode matches O^{Delta I=2} NLO V_cons^2-norm identically:
    zpp_vcons_HVF = 1.0 + (as_2 / (4 * np.pi)) * (5.0 / 3.0 - 2.0 * lt_020)
    zpp_vcons_NDR = zeta_inv_Vnorm(as_2, 4, 2.0, t_020, 1)
    assert abs(e3_HVF_v[1] - zpp_vcons_HVF) < 1e-12 and abs(e3_NDR_v[1] - zpp_vcons_NDR) < 1e-12

    print("[PASS I.5c] Two-loop NDR RGE identity (gamma_1 = -7 + 4*nf/9) verified for nf=3,4,5;")
    print(f"            |Delta I|=2 (NDR) at sqrt(8t)=0.20 fm, mu in [1.5,4.0] GeV (N_f=4, C_NDR(2GeV)/C0={ring_lo[1]:.5f}):")
    print(f"              Ringed zeta^-1(2GeV):  NLO={ring_nlo[1]/ring_lo[1]:.5f}, NNLO={ring_nnlo[1]/ring_lo[1]:.5f};  mu-spread: LO={spread(ring_lo):.2f}%, NLO={spread(ring_nlo):.2f}%, NNLO={spread(ring_nnlo):.2f}%")
    print(f"              V_cons^2-norm (2GeV):  NLO={vn_nlo[1]/ring_lo[1]:.5f}, NNLO={vn_nnlo[1]/ring_lo[1]:.5f};  mu-spread: LO={spread(ring_lo):.2f}%, NLO={spread(vn_nlo):.2f}%, NNLO={spread(vn_nnlo):.2f}%")
    print(f"              (HV-Fierz V_cons^2-norm NLO at 2 GeV, sqrt(8t)=0.20 fm: {zpp_vcons_HVF:.5f} vs. NDR {zpp_vcons_NDR:.5f})")
    print(f"              Flowed C_tilde_Vnorm(NNLO)/C0 at mu=2 GeV, sqrt(8t)=0.20 fm: {vn_nnlo[1]:.5f}")
    print(f"              |Delta I|=2 (NDR) flow-time scan at mu=2 GeV (N_f=4, as={as_2:.5f}):")
    print(f"                {'sqrt(8t)[fm]':>12s} {'z_ring(NLO)':>11s} {'z_ring(NNLO)':>12s} {'z_Vnorm(NLO)':>12s} {'z_Vnorm(NNLO)':>13s} {'C_Vnorm/C0':>11s}")
    for r_fm in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35]:
        tg = (r_fm / HBARC_GEV) ** 2 / 8.0
        zr1, zr2 = zeta_inv_ringed(as_2, 4, 2.0, tg, 1), zeta_inv_ringed(as_2, 4, 2.0, tg, 2)
        zv1, zv2 = zeta_inv_Vnorm(as_2, 4, 2.0, tg, 1), zeta_inv_Vnorm(as_2, 4, 2.0, tg, 2)
        print(f"                {r_fm:12.2f} {zr1:11.5f} {zr2:12.5f} {zv1:12.5f} {zv2:13.5f} {ring_lo[1]*zv2:11.5f}")
    print(f"            |Delta I|=1 zeta^-1 eigenvalues at mu=2 GeV, sqrt(8t)=0.20 fm (as={as_2:.5f}):")
    print(f"              N_f=3 (7x7)  HV-Fierz:               Ringed=[{e3_HVF_r[0]:.4f}, {e3_HVF_r[-1]:.4f}] | V_cons^2-norm=[{e3_HVF_v[0]:.4f}, {e3_HVF_v[-1]:.4f}]")
    print(f"              N_f=3 (7x7)  NDR(BW):                Ringed=[{e3_NDR_r[0]:.4f}, {e3_NDR_r[-1]:.4f}] | V_cons^2-norm=[{e3_NDR_v[0]:.4f}, {e3_NDR_v[-1]:.4f}]")
    print(f"              N_f=3 (7x7)  HV-Fierz*(1-4CF*as/4pi):Ringed=[{e3_HVC_r[0]:.4f}, {e3_HVC_r[-1]:.4f}] | V_cons^2-norm=[{e3_HVC_v[0]:.4f}, {e3_HVC_v[-1]:.4f}]")
    print(f"              N_f=4 (11x11) HV-Fierz:              Ringed=[{e4_HVF_r[0]:.4f}, {e4_HVF_r[-1]:.4f}] | V_cons^2-norm=[{e4_HVF_v[0]:.4f}, {e4_HVF_v[-1]:.4f}]")
    print(f"              N_f=4 (11x11) NDR(BW):               Ringed=[{e4_NDR_r[0]:.4f}, {e4_NDR_r[-1]:.4f}] | V_cons^2-norm=[{e4_NDR_v[0]:.4f}, {e4_NDR_v[-1]:.4f}]")


# =============================================================================
# PART II: RELATIVISTIC SPIN-1/2 FINITE-VOLUME 2 + J -> 2 MAPPING FOR |Delta I|=2
# =============================================================================
def verify_part2():
    print_banner("PART II: SPIN-1/2 FINITE-VOLUME 2 + J -> 2 MAPPING FOR |Delta I|=2 pp")

    # -------------------------------------------------------------------------
    # II.1 Fast, machine-precision Ewald zeta functions Z_{00}, Z_{40}, Z_{60}
    # -------------------------------------------------------------------------
    rng_n = np.arange(-7, 8)
    gx, gy, gz = np.meshgrid(rng_n, rng_n, rng_n, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=-1).astype(float)
    r2 = np.sum(pts ** 2, axis=1)
    r = np.sqrt(r2)
    cth = np.where(r > 0, pts[:, 2] / np.where(r > 0, r, 1.0), 0.0)
    Y00 = np.full_like(r, 1.0 / np.sqrt(4 * np.pi))
    Y40 = np.where(r > 0, np.sqrt(9 / (4 * np.pi)) * (35 * cth ** 4 - 30 * cth ** 2 + 3) / 8, 0.0)
    Y60 = np.where(r > 0, np.sqrt(13 / (4 * np.pi)) * (231 * cth ** 6 - 315 * cth ** 4 + 105 * cth ** 2 - 5) / 16, 0.0)
    uniq = np.unique(r2)
    R2_S = np.array(uniq)
    W0_S = np.array([np.sum(Y00[r2 == v]) for v in uniq])
    W4_S = np.array([np.sum((r[r2 == v] ** 4) * Y40[r2 == v]) for v in uniq])
    W6_S = np.array([np.sum((r[r2 == v] ** 6) * Y60[r2 == v]) for v in uniq])
    M_S = np.array([int(np.sum(r2 == v)) for v in uniq])

    gl_x, gl_w = np.polynomial.legendre.leggauss(48)
    gl_u, gl_wu = 0.5 * (gl_x + 1.0), 0.5 * gl_w

    def Z_lm_d(l, x2, lam=1.0):
        W = W0_S if l == 0 else (W4_S if l == 4 else W6_S)
        diff = R2_S - x2
        ex = np.exp(-lam * diff)
        t1 = np.sum(W * ex / diff)
        dt1 = np.sum(W * ex * (1.0 / diff ** 2 + lam / diff))
        if l == 0:
            t0 = lam * (gl_u ** 2)
            t2 = 0.5 * np.pi * (np.sum(gl_wu * 2.0 * np.expm1(t0 * x2) / (np.sqrt(lam) * gl_u ** 2)) - 2.0 / np.sqrt(lam))
            dt2 = 0.5 * np.pi * np.sum(gl_wu * 2.0 * np.sqrt(lam) * np.exp(t0 * x2))
        else:
            t2, dt2 = 0.0, 0.0
        md = (R2_S > 0) & (np.pi ** 2 * R2_S / lam < 55.0)
        td = lam * gl_u
        Svec = np.exp(-(np.pi ** 2) * R2_S[md][None, :] / td[:, None]) @ W[md]
        etx = np.exp(td * x2)
        pref = (np.pi ** 1.5) * (np.pi ** l) * ((-1) ** (l // 2)) * lam
        t3 = pref * np.sum(gl_wu * etx * (td ** (-(l + 1.5))) * Svec)
        dt3 = pref * np.sum(gl_wu * etx * (td ** (-(l + 0.5))) * Svec)
        return t1 + t2 + t3, dt1 + dt2 + dt3

    for l in [0, 4, 6]:
        for x2 in [-0.45, 0.38, 1.42]:
            z1, dz1 = Z_lm_d(l, x2, 0.8)
            z2, dz2 = Z_lm_d(l, x2, 1.35)
            zp, _ = Z_lm_d(l, x2 + 1e-6, 1.0)
            zm, _ = Z_lm_d(l, x2 - 1e-6, 1.0)
            assert abs(z1 - z2) < 1e-12 * max(1.0, abs(z1))
            assert abs(dz1 - dz2) < 1e-11 * max(1.0, abs(dz1))
            assert abs(dz1 - (zp - zm) / 2e-6) < 1e-7 * max(1.0, abs(dz1))
    for y in [0.8, 1.2, 1.8]:
        z0, _ = Z_lm_d(0, -y ** 2)
        lhs = (2.0 / np.sqrt(np.pi)) * z0
        mn = R2_S > 0
        rhs = -2 * np.pi * y + np.sum(M_S[mn] * np.exp(-2 * np.pi * y * np.sqrt(R2_S[mn])) / np.sqrt(R2_S[mn]))
        assert abs(lhs - rhs) < 1e-11
    print("[PASS II.1] Ewald Z_00, Z_40, Z_60 and derivatives verified (lam-invariance <1e-12, asymptotics <1e-11).")

    # -------------------------------------------------------------------------
    # II.2 Direct algebraic CG + Gaunt + O_h subduction verification of
    #      1305.4903 Eq. (C49) [label IV000A1] F_00, F_40, F_60 and rank-1 n^2=1 pole
    # -------------------------------------------------------------------------
    def cg(j1, m1, j2, m2, J, M):
        if m1 + m2 != M or abs(m1) > j1 or abs(m2) > j2 or abs(M) > J or J < abs(j1 - j2) or J > j1 + j2:
            return 0.0
        t1 = (2 * J + 1) * factorial(J + j1 - j2) * factorial(J - j1 + j2) * factorial(j1 + j2 - J) / factorial(j1 + j2 + J + 1)
        t2 = factorial(J + M) * factorial(J - M) * factorial(j1 - m1) * factorial(j1 + m1) * factorial(j2 - m2) * factorial(j2 + m2)
        s = 0.0
        for k in range(max(0, j2 - J - m1, j1 - J + m2), min(j1 + j2 - J, j1 - m1, j2 + m2) + 1):
            s += ((-1) ** k) / (factorial(k) * factorial(j1 + j2 - J - k) * factorial(j1 - m1 - k)
                                * factorial(j2 + m2 - k) * factorial(J - j2 + m1 + k) * factorial(J - j1 - m2 + k))
        return np.sqrt(t1 * t2) * s

    ct, wt = np.polynomial.legendre.leggauss(16)
    TH, PHI = np.meshgrid(np.arccos(ct), np.linspace(0, 2 * np.pi, 24, endpoint=False), indexing="ij")
    W2 = wt[:, None] * (2 * np.pi / 24.0)
    states = [(0, 1, {0: 1.0}), (4, 3, {0: np.sqrt(7 / 12), 4: np.sqrt(5 / 24), -4: np.sqrt(5 / 24)})]
    oh_rat = {0: {0: 1.0}, 4: {0: 1.0, 4: np.sqrt(5 / 14), -4: np.sqrt(5 / 14)}, 6: {0: 1.0, 4: -np.sqrt(7 / 2), -4: -np.sqrt(7 / 2)}}
    F_calc = {}
    for l_op, mr in oh_rat.items():
        Yop = sum(r_ * np.conj(sph_harm_y(l_op, M_, TH, PHI)) for M_, r_ in mr.items())
        Fm = np.zeros((2, 2))
        for a, (J1, L1, w1) in enumerate(states):
            for b, (J2, L2, w2) in enumerate(states):
                val = 0.0j
                for MJ1, c1 in w1.items():
                    for MJ2, c2 in w2.items():
                        for mS in [-1, 0, 1]:
                            c1g, c2g = cg(L1, MJ1 - mS, 1, mS, J1, MJ1), cg(L2, MJ2 - mS, 1, mS, J2, MJ2)
                            if c1g and c2g:
                                val += c1 * c2 * c1g * c2g * np.sum(W2 * np.conj(sph_harm_y(L1, MJ1 - mS, TH, PHI)) * Yop * sph_harm_y(L2, MJ2 - mS, TH, PHI))
                Fm[a, b] = np.real(np.sqrt(4 * np.pi) * val)
        F_calc[l_op] = Fm

    F40_A1m = np.array([[0.0, -4.0 / np.sqrt(21.0)], [-4.0 / np.sqrt(21.0), 6.0 / 11.0]])
    F60_A1m = np.array([[0.0, 0.0], [0.0, 100.0 / (33.0 * np.sqrt(13.0))]])
    assert np.allclose(F_calc[0], np.eye(2), atol=1e-13)
    assert np.allclose(np.abs(F_calc[4]), np.abs(F40_A1m), atol=1e-13) and abs(F_calc[4][1, 1] - 6 / 11) < 1e-13
    assert np.allclose(F_calc[6], F60_A1m, atol=1e-13)

    M_pole_n1 = np.eye(2) + (W4_S[1] / W0_S[1]) * F40_A1m + (W6_S[1] / W0_S[1]) * F60_A1m
    ev_p, evec_p = np.linalg.eigh(M_pole_n1)
    assert abs(ev_p[0]) < 1e-14 and abs(ev_p[1] - 10 / 3) < 1e-14
    assert abs(evec_p[0, 1] ** 2 - 0.3) < 1e-14 and abs(evec_p[1, 1] ** 2 - 0.7) < 1e-14
    print("[PASS II.2] Direct algebraic CG+Gaunt+O_h subduction reproduces 1305.4903 Eq. (C49) [label IV000A1] to <1e-13;")
    print("            analytic rank-1 n^2=1 pole verified (evals=[0, 10/3], ^3P_0/^3F_4 weights=[3/10, 7/10]).")

    # -------------------------------------------------------------------------
    # II.3 Relativistic 1D & 2D QC/residue solvers + free & bound-state tests
    # -------------------------------------------------------------------------
    def c_lm(l, q2, L_inv):
        k0 = 2.0 * np.pi / L_inv
        Z, dZ = Z_lm_d(l, q2 / (k0 ** 2))
        pref = np.sqrt(4 * np.pi) / (L_inv ** 3) * (k0 ** (l - 2))
        return pref * Z, pref * dZ / (k0 ** 2)

    def ere_fn(ell, inv_a, r_eff=0.0, P_s=0.0):
        def fn(q2):
            f = -inv_a + 0.5 * r_eff * q2 + (1.0 / 24.0) * P_s * (q2 ** 2)
            df = 0.5 * r_eff + (1.0 / 12.0) * P_s * q2
            return (f, df) if ell == 0 else (f / (q2 ** ell), (df * q2 - ell * f) / (q2 ** (ell + 1)))
        return fn

    def solve_1D(mN, L_fm, qc_fn, bracket):
        L_inv, xi = L_fm / HBARC, 0.5
        q2 = brentq(lambda x: qc_fn(x)[0] - 4 * np.pi * c_lm(0, x, L_inv)[0], bracket[0], bracket[1], xtol=1e-13, rtol=1e-13)
        E = 2.0 * np.sqrt(mN ** 2 + q2)
        qc, dqc = qc_fn(q2)
        c00, dc00 = c_lm(0, q2, L_inv)
        Dq2 = dqc - 4 * np.pi * dc00
        dKdE = (xi / (16 * np.pi)) * Dq2
        if q2 > 0:
            q = np.sqrt(q2)
            cotd = qc / q
            delta = np.arctan(1.0 / cotd)
            if delta < 0 and cotd > 0:
                delta += np.pi
            Rs = -((xi / (8 * np.pi * E)) ** 2 * (qc ** 2 + q2)) / dKdE
            dphidE = -(1.0 / (1.0 + cotd ** 2)) * (E / 2.0) * (Dq2 / q)
            assert abs(Rs - (xi * q / (8 * np.pi * E)) / dphidE) < 1e-10 * abs(Rs)
            return {"q2": q2, "q": q, "kappa": 0.0, "E": E, "dE": E - 2 * mN, "delta_deg": np.degrees(delta), "R": Rs, "dKdE": dKdE, "L_inv": L_inv}
        kap = np.sqrt(-q2)
        Minv = (xi / (8 * np.pi * E)) * (qc + kap)
        Rs = -(Minv ** 2) / dKdE
        return {"q2": q2, "q": 0.0, "kappa": kap, "E": E, "dE": E - 2 * mN, "delta_deg": np.nan, "R": Rs, "dKdE": dKdE, "L_inv": L_inv}

    def solve_2D_A1m(mN, L_fm, qcP_fn, qcF_fn, bracket):
        L_inv, xi = L_fm / HBARC, 0.5

        def mat(q2):
            qcP, dqcP = qcP_fn(q2)
            qcF, dqcF = qcF_fn(q2)
            c00, dc00 = c_lm(0, q2, L_inv)
            c40, dc40 = c_lm(4, q2, L_inv)
            c60, dc60 = c_lm(6, q2, L_inv)
            g0, dg0 = 4 * np.pi * c00, 4 * np.pi * dc00
            g4, dg4 = 4 * np.pi * c40 / (q2 ** 2), 4 * np.pi * (dc40 * q2 - 2 * c40) / (q2 ** 3)
            g6, dg6 = 4 * np.pi * c60 / (q2 ** 3), 4 * np.pi * (dc60 * q2 - 3 * c60) / (q2 ** 4)
            MK = np.diag([qcP, qcF]) - g0 * np.eye(2) - g4 * F40_A1m - g6 * F60_A1m
            dMK = np.diag([dqcP, dqcF]) - dg0 * np.eye(2) - dg4 * F40_A1m - dg6 * F60_A1m
            return MK, dMK, qcP, qcF

        q2 = brentq(lambda x: mat(x)[0][0, 0] * mat(x)[0][1, 1] - mat(x)[0][0, 1] ** 2, bracket[0], bracket[1], xtol=1e-13, rtol=1e-13)
        E, q = 2.0 * np.sqrt(mN ** 2 + q2), np.sqrt(q2)
        MK, dMK, qcP, qcF = mat(q2)
        alpha = xi / (8 * np.pi * E)
        ddet = dMK[0, 0] * MK[1, 1] + MK[0, 0] * dMK[1, 1] - 2 * MK[0, 1] * dMK[0, 1]
        adj = np.array([[MK[1, 1], -MK[0, 1]], [-MK[0, 1], MK[0, 0]]])
        Dinv = np.diag([qcP - 1j * q, qcF - 1j * q])
        Rmat = -alpha * (2.0 / E) * (Dinv @ adj @ Dinv) / ddet
        sv = np.linalg.svd(Rmat, compute_uv=False)
        assert sv[1] / sv[0] < 1e-12
        assert -alpha * (2.0 / E) * adj[0, 0] / ddet > 0.0
        return {"q2": q2, "E": E, "R_PP": abs(Rmat[0, 0]), "mix": np.sqrt(abs(Rmat[1, 1]) / abs(Rmat[0, 0]))}

    mNt, Lt = 938.272, 6.0
    Lit, k0t = Lt / HBARC, 2 * np.pi * HBARC / Lt
    for n2, exp_nu, ell in [(0, 0.5, 0), (1, 3.0, 0), (1, 3.0, 1)]:
        r_f = solve_1D(mNt, Lt, ere_fn(ell, 5e7 * (k0t ** (2 * ell))), (n2 * k0t ** 2 + 1e-11 * k0t ** 2, (n2 + 0.05) * k0t ** 2))
        assert abs(r_f["R"] * (r_f["E"] ** 2) * (Lit ** 3) - exp_nu) < 1e-5

    iab, rb = 36.4, 1.75 / HBARC
    kap_i = (1.0 - np.sqrt(1.0 - 2 * rb * iab)) / rb
    EB_i = 2.0 * np.sqrt(mNt ** 2 - kap_i ** 2)
    gB2_i = 64 * np.pi * EB_i * kap_i / (0.5 * (1.0 - rb * kap_i))
    rb_45 = solve_1D(mNt, 45.0, ere_fn(0, iab, rb), (-(2 * kap_i) ** 2, -(0.6 * kap_i) ** 2))
    rat_45 = (-1.0 / (gB2_i * rb_45["dKdE"])) / (1.0 / (2.0 * EB_i))
    assert abs(rat_45 - 1.0) < 5e-4
    print(f"[PASS II.3] Free limits (nu_0=1/2, nu_1=3) & bound-state L->inf limit ([R*M^2/g_B^2]/[1/(2E_B)]={rat_45:.6f} at L=45 fm) verified.")

    # -------------------------------------------------------------------------
    # II.4 Application 1: CalLat / Kurth (1508.00886 & 1511.02260),
    #      incorporating Iritani et al. (1703.07210) App. B / Fig. 5 attribution,
    #      1508.00886 Table II comparisons, and L/a=24 q^4 uncertainty MC
    # -------------------------------------------------------------------------
    mpi_CL, mN_CL, a_CL = 805.9, 1634.0, 0.1453
    rng = np.random.default_rng(20261227)
    N_MC = 400
    print("\n--- Application 1: CalLat / Kurth et al. (1508.00886, 1511.02260; cf. Iritani et al. 1703.07210) ---")

    # Infinite-volume physical-pole condition check (already established by Iritani et al. 1703.07210 Eq. (6), Fig. 5, App. B):
    ia0_q2, r0_q2 = 0.088 * mpi_CL, 4.47 / mpi_CL
    disc_q2 = 1.0 - 2.0 * r0_q2 * ia0_q2
    kap_q2_sh = (1.0 - np.sqrt(disc_q2)) / r0_q2
    kap_q2_dp = (1.0 + np.sqrt(disc_q2)) / r0_q2
    dE_q2_sh = 2.0 * np.sqrt(mN_CL ** 2 - kap_q2_sh ** 2) - 2.0 * mN_CL
    dE_q2_dp = 2.0 * np.sqrt(mN_CL ** 2 - kap_q2_dp ** 2) - 2.0 * mN_CL
    sl_q2_sh, sl_q2_dp = 1.0 - r0_q2 * kap_q2_sh, 1.0 - r0_q2 * kap_q2_dp
    assert sl_q2_sh > 0 and sl_q2_dp < 0

    ia0_q4, r0_q4, P0_q4 = 0.056 * mpi_CL, 5.45 / mpi_CL, -202.0 / mpi_CL ** 3
    f_q4_inf = lambda kap: -ia0_q4 + kap - 0.5 * r0_q4 * kap ** 2 + (1.0 / 24.0) * P0_q4 * kap ** 4
    df_q4_inf = lambda kap: 1.0 - r0_q4 * kap + (1.0 / 6.0) * P0_q4 * kap ** 3
    kap_q4_sh = brentq(f_q4_inf, 10.0, 120.0, xtol=1e-12)
    kap_q4_dp = brentq(f_q4_inf, 120.0, 300.0, xtol=1e-12)
    dE_q4_sh = 2.0 * np.sqrt(mN_CL ** 2 - kap_q4_sh ** 2) - 2.0 * mN_CL
    dE_q4_dp = 2.0 * np.sqrt(mN_CL ** 2 - kap_q4_dp ** 2) - 2.0 * mN_CL
    sl_q4_sh, sl_q4_dp = df_q4_inf(kap_q4_sh), df_q4_inf(kap_q4_dp)
    assert sl_q4_sh > 0 and sl_q4_dp < 0
    print(f"  L->inf q^2 ERE (central, cf. 1703.07210 Eq.(6)): shallow phys dE={dE_q2_sh:+.2f} MeV (slope={sl_q2_sh:+.4f}>0), "
          f"deep unphys dE={dE_q2_dp:+.2f} MeV (slope={sl_q2_dp:+.4f}<0)")
    print(f"  L->inf q^4 ERE (central, cf. 1703.07210 App.B):  shallow phys dE={dE_q4_sh:+.2f} MeV (slope={sl_q4_sh:+.4f}>0), "
          f"deep unphys dE={dE_q4_dp:+.2f} MeV (slope={sl_q4_dp:+.4f}<0)")

    R_p0_L24_central = None
    for L_lat in [24, 32]:
        L_fm = L_lat * a_CL
        L_inv = L_fm / HBARC
        k0 = 2 * np.pi / L_inv
        f_q2 = ere_fn(0, 0.088 * mpi_CL, 4.47 / mpi_CL)
        f_q4 = ere_fn(0, 0.056 * mpi_CL, 5.45 / mpi_CL, -202.0 / mpi_CL ** 3)
        f_p0 = ere_fn(1, 0.234 * mpi_CL ** 3)

        r_q2p = solve_1D(mN_CL, L_fm, f_q2, (-45000.0, -5000.0))
        r_q2s = solve_1D(mN_CL, L_fm, f_q2, (-80000.0, -45000.0))
        assert r_q2p["R"] > 0 and r_q2s["R"] < 0
        if L_lat == 24:
            # Central-value check only (parameter-uncertainty MC follows in II.4b):
            res_max = minimize_scalar(
                lambda x: -((f_q4(x * mpi_CL ** 2)[0] - 4 * np.pi * c_lm(0, x * mpi_CL ** 2, L_inv)[0]) / mpi_CL),
                bounds=(-0.25, -1e-4),
                method="bounded",
            )
            gmax_24 = -res_max.fun
            dE_max_24 = 2.0 * np.sqrt(mN_CL ** 2 + res_max.x * mpi_CL ** 2) - 2.0 * mN_CL
            assert gmax_24 < 0.0 and abs(gmax_24 - (-0.015936)) < 1e-4
        else:
            r_q4p = solve_1D(mN_CL, L_fm, f_q4, (-25000.0, -5000.0))
            r_q4s = solve_1D(mN_CL, L_fm, f_q4, (-50000.0, -25000.0))
            assert r_q4p["R"] > 0 and r_q4s["R"] < 0

        r_s1 = solve_1D(mN_CL, L_fm, f_q2, (0.05 * k0 ** 2, 0.995 * k0 ** 2))
        r_p0 = solve_1D(mN_CL, L_fm, f_p0, (1.0005 * k0 ** 2, 1.99 * k0 ** 2))
        if L_lat == 24:
            R_p0_L24_central = r_p0["R"]
        kp = np.sqrt((3.0 / (r_p0["E"] ** 2 * L_inv ** 3)) / r_p0["R"])
        ks1 = np.sqrt((3.0 / (r_s1["E"] ** 2 * L_inv ** 3)) / r_s1["R"])
        F_s1 = 1.0 / np.sqrt(r_p0["R"] * r_s1["R"])
        F_s0 = 1.0 / np.sqrt(r_p0["R"] * r_q2p["R"])

        kp_mc, ks_mc, ktot_mc, F1_mc, dE1_mc = [], [], [], [], []
        for _ in range(N_MC):
            ia0 = rng.normal(0.088, 0.010) * mpi_CL
            r0 = rng.normal(4.47, 0.31) / mpi_CL
            ia1 = rng.normal(0.234, 0.075) * mpi_CL ** 3
            if ia1 <= 0.02 * mpi_CL ** 3:
                continue
            rp = solve_1D(mN_CL, L_fm, ere_fn(1, ia1), (1.0002 * k0 ** 2, 1.99 * k0 ** 2))
            rs = solve_1D(mN_CL, L_fm, ere_fn(0, ia0, r0), (0.05 * k0 ** 2, 0.995 * k0 ** 2))
            kpm = np.sqrt((3.0 / (rp["E"] ** 2 * L_inv ** 3)) / rp["R"])
            ksm = np.sqrt((3.0 / (rs["E"] ** 2 * L_inv ** 3)) / rs["R"])
            kp_mc.append(kpm); ks_mc.append(ksm); ktot_mc.append(kpm * ksm)
            F1_mc.append(1.0 / np.sqrt(rp["R"] * rs["R"])); dE1_mc.append(rp["E"] - rs["E"])

        print(f"  L/a={L_lat} (L={L_fm:.4f} fm): q^2 central phys bound dE={r_q2p['dE']:+.2f} MeV (R={r_q2p['R']:+.3e}>0), "
              f"unphys deep dE={r_q2s['dE']:+.2f} MeV (R={r_q2s['R']:+.3e}<0)")
        if L_lat == 32:
            print(f"    q^4 central at L/a=32: phys dE={r_q4p['dE']:+.2f} MeV (R={r_q4p['R']:+.3e}>0; vs Table II dE1=-8.35(1.10) MeV, "
                  f"{abs(r_q4p['dE']-(-8.35))/np.hypot(0.99,0.48):.2f}s), "
                  f"unphys deep dE={r_q4s['dE']:+.2f} MeV (R={r_q4s['R']:+.3e}<0; vs Table II dE0=-17.3(2.9) MeV, "
                  f"{abs(r_q4s['dE']-(-17.3))/np.hypot(1.7,2.3):.2f}s)")
        else:
            print(f"    q^4 central ONLY at L/a=24: no real below-threshold root; max[qcot - 4pi c00]/mpi = {gmax_24:+.5f} at dE={dE_max_24:+.2f} MeV (see MC below).")
        print(f"    3P0(n=0): dE={r_p0['dE']:+.2f} MeV, delta={r_p0['delta_deg']:+.2f} deg, K_P0={kp:.4f} +/- {np.std(kp_mc):.4f} ({np.std(kp_mc)/kp*100:.2f}% from 32% a_1 err)")
        print(f"    1S0(n=1)->3P0(n=0): DE={r_p0['E']-r_s1['E']:+.2f}+/-{np.std(dE1_mc):.2f} MeV, K_LL={kp*ks1:.4f}+/-{np.std(ktot_mc):.4f}, F_LL(int)={F_s1:.3f}+/-{np.std(F1_mc):.3f} MeV^-1")
        print(f"    1S0(n=0,q^2)->3P0(n=0): DE={r_p0['E']-r_q2p['E']:+.2f} MeV, F_LL(int)={F_s0:.2f} MeV^-1 ({F_s0/F_s1:.2f}x larger than n=1->n=0)")

    # -------------------------------------------------------------------------
    # II.4b CalLat q^4 Parameter-Uncertainty MC at L/a=24 (and L/a=32) & Table II Check
    # -------------------------------------------------------------------------
    print("\n--- Application 1b: CalLat q^4 Parameter-Uncertainty MC & 1508.00886 Table II Comparison ---")
    L24_inv = (24.0 * a_CL) / HBARC
    L24_inv_145 = (24.0 * 0.145) / HBARC
    L32_inv = (32.0 * a_CL) / HBARC

    # 1. Direct comparison with 1508.00886 Table II measured 1S0 level at L/a=24: -20.2(2.1)(1.5) MeV
    dE_t2_24, s_t2_24 = -20.2, np.hypot(2.1, 1.5)
    q2_t2_24 = 0.25 * (2.0 * mN_CL + dE_t2_24) ** 2 - mN_CL ** 2
    x_t2_24 = q2_t2_24 / (mpi_CL ** 2)
    c00_t2_24 = 4.0 * np.pi * c_lm(0, q2_t2_24, L24_inv)[0] / mpi_CL
    c00_t2_24_145 = 4.0 * np.pi * c_lm(0, q2_t2_24, L24_inv_145)[0] / mpi_CL
    qcot_q4_t2 = -0.056 + 0.5 * 5.45 * x_t2_24 + (1.0 / 24.0) * (-202.0) * (x_t2_24 ** 2)
    sig_q4_t2_ind = np.sqrt(0.024 ** 2 + (0.5 * x_t2_24 * 0.76) ** 2 + ((1.0 / 24.0) * (x_t2_24 ** 2) * 114.0) ** 2)
    z_t2_24 = (qcot_q4_t2 - c00_t2_24) / sig_q4_t2_ind
    assert abs(x_t2_24 - (-0.05066)) < 1e-4 and abs(c00_t2_24 - (-0.19903)) < 1e-4 and abs(z_t2_24) < 0.6
    print(f"  Table II L/a=24 measured 1S0 level: dE0 = -20.2(2.1)(1.5) MeV (comb. +/-{s_t2_24:.2f} MeV) -> (q/mpi)^2 = {x_t2_24:.5f}")
    print(f"    Luscher 4*pi*c00/mpi = {c00_t2_24:.5f} (a=0.1453 fm) / {c00_t2_24_145:.5f} (a=0.145 fm) [cf. 1703.07210 Table XI: -0.20(2)(1)]")
    print(f"    Central q^4 ERE at this q^2: {qcot_q4_t2:.5f} +/- {sig_q4_t2_ind:.5f} (indep. param err), offset = {qcot_q4_t2-c00_t2_24:+.5f} ({z_t2_24:+.2f} sigma)")

    # 2. High-statistics independent Gaussian MC (N = 50,000; correlations unpublished in 1508.00886)
    x_grid = np.linspace(-0.25, -1e-5, 2000)
    q2_grid = x_grid * (mpi_CL ** 2)
    c00_24_grid = np.array([4.0 * np.pi * c_lm(0, q2, L24_inv)[0] / mpi_CL for q2 in q2_grid])
    c00_24_145_grid = np.array([4.0 * np.pi * c_lm(0, q2, L24_inv_145)[0] / mpi_CL for q2 in q2_grid])
    c00_32_grid = np.array([4.0 * np.pi * c_lm(0, q2, L32_inv)[0] / mpi_CL for q2 in q2_grid])

    # Precompute extended grid [-0.50, -1e-5] for t-channel-cut range check
    x_ext = np.linspace(-0.50, -1e-5, 2000)
    c00_24_ext = np.array([4.0 * np.pi * c_lm(0, x * mpi_CL ** 2, L24_inv)[0] / mpi_CL for x in x_ext])

    # Build fast pole-subtracted spline of 4*pi*c00(q^2) = 4*pi/(L^3*(-q^2)) + h(q^2)
    # where h(q^2) is analytic at q^2 = 0, cross-checked to <1e-12 against direct Ewald
    pole_24_grid = 4.0 * np.pi / ((L24_inv ** 3) * (-q2_grid))
    spl_h_24 = CubicSpline(q2_grid, c00_24_grid * mpi_CL - pole_24_grid)

    def fast_4pic00_24(q2):
        pole = 4.0 * np.pi / ((L24_inv ** 3) * (-q2))
        dpole = 4.0 * np.pi / ((L24_inv ** 3) * (q2 ** 2))
        return pole + float(spl_h_24(q2)), dpole + float(spl_h_24(q2, 1))

    for x_chk in [-0.21, -0.09, -0.05066, -0.02, -0.005, -0.0005]:
        q2_c = x_chk * mpi_CL ** 2
        c_dir, dc_dir = 4.0 * np.pi * c_lm(0, q2_c, L24_inv)[0], 4.0 * np.pi * c_lm(0, q2_c, L24_inv)[1]
        c_sp, dc_sp = fast_4pic00_24(q2_c)
        assert abs(c_sp - c_dir) < 1e-12 * max(1.0, abs(c_dir))
        assert abs(dc_sp - dc_dir) < 1e-10 * max(1.0, abs(dc_dir))

    rng_q4 = np.random.default_rng(20261229)
    N_Q4 = 50000
    Z_base = rng_q4.standard_normal((N_Q4, 3))
    mu_q4 = np.array([0.056, 5.45, -202.0])
    sig_q4 = np.array([0.024, 0.76, 114.0])
    a_s = mu_q4[0] + sig_q4[0] * Z_base[:, 0]
    r_s = mu_q4[1] + sig_q4[1] * Z_base[:, 1]
    p_s = mu_q4[2] + sig_q4[2] * Z_base[:, 2]
    a1_s = rng_q4.normal(0.234, 0.075, N_Q4)

    # Precompute 3P0 residue lookup on a fine grid of a1^-1 (valid for a1^-1 in [0.02, 0.65]*mpi^3)
    k0_24 = 2.0 * np.pi / L24_inv
    a1_tab = np.geomspace(0.015, 0.65, 200)
    R_p0_tab, E_p0_tab = [], []
    for a1v in a1_tab:
        rp = solve_1D(mN_CL, 24.0 * a_CL, ere_fn(1, a1v * mpi_CL ** 3), (1.00005 * k0_24 ** 2, 1.99 * k0_24 ** 2))
        R_p0_tab.append(rp["R"])
        E_p0_tab.append(rp["E"])
    spl_Rp0_24 = CubicSpline(a1_tab, R_p0_tab)
    spl_Ep0_24 = CubicSpline(a1_tab, E_p0_tab)
    assert abs(float(spl_Rp0_24(0.234)) - R_p0_L24_central) < 1e-10 * R_p0_L24_central

    def count_real_roots_mc(aa, rr, pp, xg, c00g, Linv, check_border=True):
        n_any, n_two, n_one, n_phys, n_unphys, n_extra = 0, 0, 0, 0, 0, 0
        for i0 in range(0, len(aa), 2000):
            i1 = min(len(aa), i0 + 2000)
            G = (-aa[i0:i1, None] + 0.5 * rr[i0:i1, None] * xg[None, :] + (1.0 / 24.0) * pp[i0:i1, None] * (xg[None, :] ** 2)) - c00g[None, :]
            sc = (G[:, :-1] * G[:, 1:]) < 0
            nr = np.sum(sc, axis=1)
            n_any += int(np.sum(nr >= 1))
            n_two += int(np.sum(nr == 2))
            n_one += int(np.sum(nr == 1))
            n_phys += int(np.sum(np.any((G[:, :-1] > 0) & (G[:, 1:] < 0), axis=1)))
            n_unphys += int(np.sum(np.any((G[:, :-1] < 0) & (G[:, 1:] > 0), axis=1)))
            if check_border:
                gmax = np.max(G, axis=1)
                for b in np.where((gmax < 0.0) & (gmax > -1e-4))[0]:
                    im = int(np.argmax(G[b]))
                    lo, hi = xg[max(0, im - 2)], xg[min(len(xg) - 1, im + 2)]
                    a_b, r_b, p_b = aa[i0 + b], rr[i0 + b], pp[i0 + b]
                    rm = minimize_scalar(
                        lambda x: -((-a_b + 0.5 * r_b * x + (1.0 / 24.0) * p_b * x ** 2) - 4.0 * np.pi * c_lm(0, x * mpi_CL ** 2, Linv)[0] / mpi_CL),
                        bounds=(lo, hi), method="bounded"
                    )
                    if -rm.fun >= 0.0:
                        n_extra += 1
        return n_any, n_two, n_one, n_phys, n_unphys, n_extra

    n24_any, n24_two, n24_one, n24_phys, n24_unphys, n24_extra = count_real_roots_mc(a_s, r_s, p_s, x_grid, c00_24_grid, L24_inv, True)
    n24_145_any, _, _, _, _, n24_145_extra = count_real_roots_mc(a_s, r_s, p_s, x_grid, c00_24_145_grid, L24_inv_145, True)
    n24_ext_any, _, _, _, _, _ = count_real_roots_mc(a_s, r_s, p_s, x_ext, c00_24_ext, L24_inv, False)
    n32_any, n32_two, _, n32_phys, n32_unphys, _ = count_real_roots_mc(a_s, r_s, p_s, x_grid, c00_32_grid, L32_inv, False)

    frac_24 = (n24_any + n24_extra) / N_Q4
    frac_24_145 = (n24_145_any + n24_145_extra) / N_Q4
    frac_24_ext = n24_ext_any / N_Q4
    frac_32 = n32_any / N_Q4
    assert 0.30 <= frac_24 <= 0.36 and 0.30 <= frac_24_145 <= 0.36 and n24_extra == 0
    assert n24_phys == n24_any and n32_phys == n32_any

    # Exact root & Lellouch-Luscher distributions across all L/a=24 draws with real roots below t-cut
    phys_dE, phys_R, phys_FLL_cent, phys_FLL_joint, phys_dEfi_joint = [], [], [], [], []
    unphys_dE, unphys_R = [], []
    tab2_lo, tab2_hi = dE_t2_24 - s_t2_24, dE_t2_24 + s_t2_24
    n_p_in1s, n_u_in1s, n_any_in1s = 0, 0, 0

    for i0 in range(0, N_Q4, 2000):
        i1 = min(N_Q4, i0 + 2000)
        G = (-a_s[i0:i1, None] + 0.5 * r_s[i0:i1, None] * x_grid[None, :] + (1.0 / 24.0) * p_s[i0:i1, None] * (x_grid[None, :] ** 2)) - c00_24_grid[None, :]
        has_sc = np.where(np.any((G[:, :-1] * G[:, 1:]) < 0, axis=1))[0]
        for b in has_sc:
            gi = i0 + b
            aa, rr, pp = a_s[gi], r_s[gi], p_s[gi]
            ia0_v, r0_v, P0_v = aa * mpi_CL, rr / mpi_CL, pp / (mpi_CL ** 3)
            idx = np.where((G[b, :-1] * G[b, 1:]) < 0)[0]
            got_p1s, got_u1s = False, False
            for k in idx:
                q2 = brentq(
                    lambda q: (-ia0_v + 0.5 * r0_v * q + (1.0 / 24.0) * P0_v * q ** 2) - fast_4pic00_24(q)[0],
                    q2_grid[k], q2_grid[k + 1], xtol=1e-12, rtol=1e-12
                )
                E = 2.0 * np.sqrt(mN_CL ** 2 + q2)
                dE = E - 2.0 * mN_CL
                qc = -ia0_v + 0.5 * r0_v * q2 + (1.0 / 24.0) * P0_v * q2 ** 2
                dqc = 0.5 * r0_v + (1.0 / 12.0) * P0_v * q2
                dc00 = fast_4pic00_24(q2)[1]
                dKdE = (0.5 / (16.0 * np.pi)) * (dqc - dc00)
                kap = np.sqrt(-q2)
                Minv = (0.5 / (8.0 * np.pi * E)) * (qc + kap)
                R = -(Minv ** 2) / dKdE
                if R > 0:
                    phys_dE.append(dE)
                    phys_R.append(R)
                    phys_FLL_cent.append(1.0 / np.sqrt(R * R_p0_L24_central))
                    if 0.02 < a1_s[gi] < 0.65:
                        Rp_j = float(spl_Rp0_24(a1_s[gi]))
                        Ep_j = float(spl_Ep0_24(a1_s[gi]))
                        phys_FLL_joint.append(1.0 / np.sqrt(R * Rp_j))
                        phys_dEfi_joint.append(Ep_j - E)
                    if tab2_lo <= dE <= tab2_hi:
                        got_p1s = True
                else:
                    unphys_dE.append(dE)
                    unphys_R.append(R)
                    if tab2_lo <= dE <= tab2_hi:
                        got_u1s = True
            if got_p1s: n_p_in1s += 1
            if got_u1s: n_u_in1s += 1
            if got_p1s or got_u1s: n_any_in1s += 1

    phys_dE = np.array(phys_dE); phys_R = np.array(phys_R)
    phys_FLL_cent = np.array(phys_FLL_cent); phys_FLL_joint = np.array(phys_FLL_joint)
    phys_dEfi_joint = np.array(phys_dEfi_joint); unphys_dE = np.array(unphys_dE)
    assert len(phys_dE) >= n24_phys and np.all(phys_R > 0) and np.all(np.isfinite(phys_FLL_cent))

    print(f"  L/a=24 q^4 independent Gaussian MC (N={N_Q4}, correlations unpublished; (q/mpi)^2 in [-0.25, 0)):")
    print(f"    Draws with >=1 real below-threshold root: {n24_any}/{N_Q4} = {100*frac_24:.2f}% (a=0.1453 fm) / {100*frac_24_145:.2f}% (a=0.145 fm)")
    print(f"      Extended [-0.50, 0): {100*frac_24_ext:.2f}% | Breakdown in [-0.25,0): 2 roots={100*n24_two/N_Q4:.2f}%, 1 root={100*n24_one/N_Q4:.2f}%, border-extra={n24_extra}")
    print(f"      Draws with physical (R>0) shallower root:   {n24_phys}/{N_Q4} = {100*n24_phys/N_Q4:.2f}%")
    print(f"      Draws with unphysical (R<0) deeper root:    {n24_unphys}/{N_Q4} = {100*n24_unphys/N_Q4:.2f}%")
    print(f"    Shallower physical (R>0) root (real-valued LL factor):")
    print(f"      dE [MeV]: median={np.median(phys_dE):.2f}, [16%,84%]=[{np.percentile(phys_dE,16):.2f}, {np.percentile(phys_dE,84):.2f}], [5%,95%]=[{np.percentile(phys_dE,5):.2f}, {np.percentile(phys_dE,95):.2f}]")
    print(f"      R [MeV]:  median={np.median(phys_R):.3e}, [16%,84%]=[{np.percentile(phys_R,16):.3e}, {np.percentile(phys_R,84):.3e}]")
    print(f"      F_LL(int) [MeV^-1] (central 3P0): median={np.median(phys_FLL_cent):.2f}, [16%,84%]=[{np.percentile(phys_FLL_cent,16):.2f}, {np.percentile(phys_FLL_cent,84):.2f}]")
    print(f"      F_LL(int) [MeV^-1] (joint 3P0 MC):median={np.median(phys_FLL_joint):.2f}, [16%,84%]=[{np.percentile(phys_FLL_joint,16):.2f}, {np.percentile(phys_FLL_joint,84):.2f}], [5%,95%]=[{np.percentile(phys_FLL_joint,5):.2f}, {np.percentile(phys_FLL_joint,95):.2f}]")
    print(f"      DE_fi(0->0) [MeV] (joint 3P0 MC): median={np.median(phys_dEfi_joint):+.2f}, [16%,84%]=[{np.percentile(phys_dEfi_joint,16):+.2f}, {np.percentile(phys_dEfi_joint,84):+.2f}]")
    print(f"    Deeper unphysical (R<0) root (imaginary LL factor):")
    print(f"      dE [MeV]: median={np.median(unphys_dE):.2f}, [16%,84%]=[{np.percentile(unphys_dE,16):.2f}, {np.percentile(unphys_dE,84):.2f}]")
    print(f"    Fraction of ALL draws with a root within 1-sigma of Table II (-20.2 +/- {s_t2_24:.2f} MeV):")
    print(f"      any root: {100*n_any_in1s/N_Q4:.2f}% | phys (R>0): {100*n_p_in1s/N_Q4:.2f}% | unphys (R<0): {100*n_u_in1s/N_Q4:.2f}%")
    print(f"  L/a=32 q^4 independent Gaussian MC (N={N_Q4}): >=1 root={100.0*n32_any/N_Q4:.2f}% (2 roots={100.0*n32_two/N_Q4:.2f}%, phys={100.0*n32_phys/N_Q4:.2f}%, unphys={100.0*n32_unphys/N_Q4:.2f}%)")

    # 3. Correlation sensitivity check at L/a=24 (since 1508.00886 does not publish ERE parameter correlations)
    pts_x = np.array([-0.0507, -0.043, -0.021, 0.073, 0.125])
    pts_ey = np.array([np.hypot(0.02, 0.01), np.hypot(0.01, 0.02), np.hypot(0.015, 0.01), np.hypot(0.03, 0.04), np.hypot(0.02, 0.04)])
    X_wls = np.column_stack([-np.ones_like(pts_x), 0.5 * pts_x, (1.0 / 24.0) * (pts_x ** 2)])
    cov_wls = np.linalg.inv(X_wls.T @ np.diag(1.0 / (pts_ey ** 2)) @ X_wls)
    std_wls = np.sqrt(np.diag(cov_wls))
    corr_wls = cov_wls / np.outer(std_wls, std_wls)

    corr_cases = [
        ("Independent (rho=0)", np.eye(3)),
        ("WLS-inspired (from 1703.07210 Table XI)", corr_wls),
        ("Moderate anti-corr (r_ar=-0.5,r_rP=-0.7,r_aP=+0.3)", np.array([[1.0, -0.5, 0.3], [-0.5, 1.0, -0.7], [0.3, -0.7, 1.0]])),
        ("Strong pos-ar corr (r_ar=+0.7,r_rP=-0.8,r_aP=-0.5)", np.array([[1.0, 0.7, -0.5], [0.7, 1.0, -0.8], [-0.5, -0.8, 1.0]])),
    ]
    print(f"  L/a=24 q^4 correlation-sensitivity scan (N={N_Q4} CRN each; CalLat correlations unpublished):")
    v_t2 = np.array([-1.0, 0.5 * x_t2_24, (1.0 / 24.0) * (x_t2_24 ** 2)])
    corr_fracs = {}
    for label, Rmat in corr_cases:
        assert np.min(np.linalg.eigvalsh(Rmat)) > 0
        Cmat = np.outer(sig_q4, sig_q4) * Rmat
        Lchol = np.linalg.cholesky(Cmat)
        dr = mu_q4[None, :] + Z_base @ Lchol.T
        n_c, _, _, _, _, _ = count_real_roots_mc(dr[:, 0], dr[:, 1], dr[:, 2], x_grid, c00_24_grid, L24_inv, False)
        sig_g = float(np.sqrt(v_t2 @ Cmat @ v_t2))
        corr_fracs[label] = n_c / N_Q4
        print(f"    {label:52s}: real-root frac = {100.0*n_c/N_Q4:5.2f}%, sig_g(-0.0507)/mpi = {sig_g:.4f}")
    assert abs(corr_fracs["Independent (rho=0)"] - frac_24) < 1e-12
    assert corr_fracs["WLS-inspired (from 1703.07210 Table XI)"] < corr_fracs["Independent (rho=0)"] < corr_fracs["Strong pos-ar corr (r_ar=+0.7,r_rP=-0.8,r_aP=-0.5)"]
    print("[PASS II.4b] CalLat q^4 L/a=24 parameter-uncertainty MC, correlation sensitivity, and Table II consistency verified.")

    # -------------------------------------------------------------------------
    # II.5 Application 2: BaSc (2505.05547), m_pi=714 MeV, L=48a=4.128 fm
    # -------------------------------------------------------------------------
    a_BS = 0.086
    mpi_BS, mN_BS, L_BS = 0.310810 * HBARC / a_BS, 0.70267 * HBARC / a_BS, 48 * a_BS
    L_inv_BS, k0_BS = L_BS / HBARC, 2 * np.pi * HBARC / L_BS
    r_bs0 = solve_1D(mN_BS, L_BS, ere_fn(0, mpi_BS / (-3.06), 12.2 / mpi_BS), (-15000.0, -50.0))
    r_bs1 = solve_1D(mN_BS, L_BS, ere_fn(0, mpi_BS / (-3.06), 12.2 / mpi_BS), (0.05 * k0_BS ** 2, 0.995 * k0_BS ** 2))
    r_bsp = solve_1D(mN_BS, L_BS, ere_fn(1, 0.234 * mpi_BS ** 3), (1.0005 * k0_BS ** 2, 1.99 * k0_BS ** 2))
    assert r_bs0["R"] > 0 and r_bs1["R"] > 0 and r_bsp["R"] > 0
    k_bs0 = np.sqrt((0.5 / (r_bs0["E"] ** 2 * L_inv_BS ** 3)) / r_bs0["R"])
    k_bs1 = np.sqrt((3.0 / (r_bs1["E"] ** 2 * L_inv_BS ** 3)) / r_bs1["R"])
    k_bsp = np.sqrt((3.0 / (r_bsp["E"] ** 2 * L_inv_BS ** 3)) / r_bsp["R"])

    k0_mc, k1_mc, d0_mc, d1_mc = [], [], [], []
    for _ in range(N_MC):
        a0m, r0m = rng.normal(-3.06, 0.91), rng.normal(12.2, 1.4)
        if a0m >= -0.3 or r0m <= 1.0:
            continue
        fn = ere_fn(0, mpi_BS / a0m, r0m / mpi_BS)
        try:
            s0 = solve_1D(mN_BS, L_BS, fn, (-25000.0, -10.0))
            s1 = solve_1D(mN_BS, L_BS, fn, (0.05 * k0_BS ** 2, 0.995 * k0_BS ** 2))
            if s0["R"] > 0 and s1["R"] > 0:
                k0_mc.append(np.sqrt((0.5 / (s0["E"] ** 2 * L_inv_BS ** 3)) / s0["R"]))
                k1_mc.append(np.sqrt((3.0 / (s1["E"] ** 2 * L_inv_BS ** 3)) / s1["R"]))
                d0_mc.append(s0["dE"]); d1_mc.append(s1["dE"])
        except ValueError:
            pass
    print("\n--- Application 2: BaSc (2505.05547, m_pi=714 MeV, virtual 1S0, L=4.128 fm) ---")
    print(f"  1S0(n=0): dE={r_bs0['dE']:+.2f}+/-{np.std(d0_mc):.2f} MeV (R={r_bs0['R']:.4e}>0), K_S0={k_bs0:.4f}+/-{np.std(k0_mc):.4f}")
    print(f"  1S0(n=1): dE={r_bs1['dE']:+.2f}+/-{np.std(d1_mc):.2f} MeV, delta={r_bs1['delta_deg']:+.2f} deg, K_S1={k_bs1:.4f}+/-{np.std(k1_mc):.4f}")
    print(f"  0->0: DE={r_bsp['E']-r_bs0['E']:+.2f} MeV, K_LL={k_bs0*k_bsp:.4f}, F_LL(int)={1/np.sqrt(r_bs0['R']*r_bsp['R']):.3f} MeV^-1")
    print(f"  1->0: DE={r_bsp['E']-r_bs1['E']:+.2f} MeV, K_LL={k_bs1*k_bsp:.4f}, F_LL(int)={1/np.sqrt(r_bs1['R']*r_bsp['R']):.3f} MeV^-1")

    # -------------------------------------------------------------------------
    # II.6 Application 3: Physical-point I=1 NN (Granada PWA 1410.8097) +
    #      2x2 coupled ^3P_0-^3F_4 mixing across L = 5..12 fm
    # -------------------------------------------------------------------------
    mN_p = 938.9187
    ELAB = np.array([0.0, 1.0, 5.0, 10.0, 25.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0])
    q2_t = 0.5 * mN_p * ELAB
    q_t = np.sqrt(q2_t)
    d1S0 = np.array([0.0, 62.105, 63.689, 60.038, 51.011, 40.644, 26.772, 16.791, 8.759, 1.982, -3.855])
    d3P0 = np.array([0.0, 0.178, 1.626, 3.672, 8.250, 10.955, 8.752, 3.937, -1.095, -5.757, -9.874])
    d3F4 = np.array([0.0, 0.000, 0.000, 0.001, 0.017, 0.098, 0.447, 0.978, 1.586, 2.170, 2.649])

    qc1S0_t = np.concatenate([[HBARC / 23.735], q_t[1:] / np.tan(np.radians(d1S0[1:]))])
    spl_S0 = CubicSpline(q2_t, qc1S0_t, bc_type=((1, 0.5 * 2.673 / HBARC), "not-a-knot"))
    t3P0_t = np.concatenate([[2.531 / HBARC ** 3], np.tan(np.radians(d3P0[1:])) / (q_t[1:] ** 3)])
    spl_P0 = CubicSpline(q2_t, t3P0_t, bc_type="not-a-knot")
    spl_F4 = CubicSpline(q2_t, np.radians(d3F4), bc_type=((1, 0.0), "not-a-knot"))
    pchip_F4 = PchipInterpolator(q2_t, np.radians(d3F4))

    def phys_S0(q2):
        if q2 < 0.0:
            c0, c1 = HBARC / 23.735, 0.5 * 2.673 / HBARC
            return c0 + c1 * q2, c1
        return float(spl_S0(q2)), float(spl_S0(q2, 1))

    def phys_P0(q2):
        g, dg = float(spl_P0(q2)), float(spl_P0(q2, 1))
        return 1.0 / (q2 * g), -(g + q2 * dg) / ((q2 * g) ** 2)

    def make_F4(sp):
        def fn(q2):
            q, d, dd = np.sqrt(q2), float(sp(q2)), float(sp(q2, 1))
            cotd = 1.0 / np.tan(d)
            return q * cotd, cotd / (2 * q) - q * (1.0 + cotd ** 2) * dd
        return fn

    phys_F4_cs, phys_F4_pc = make_F4(spl_F4), make_F4(pchip_F4)
    print("\n--- Application 3: Physical I=1 NN (Granada 1410.8097) & 2x2 ^3P_0-^3F_4 Mixing ---")
    print(f"  {'L[fm]':>5s} | {'dE_S0':>6s} {'dE_S1':>6s} {'dE_P0':>6s} | {'DE(0->0)':>8s} {'DE(1->0)':>8s} | {'K_LL(0->0)':>10s} {'K_LL(1->0)':>10s} | {'dR_F4/R(CS)':>11s} {'(PCHIP)':>9s} {'|E_F/E_P|':>9s}")
    for L_fm in [5.0, 6.0, 7.0, 8.0, 10.0, 12.0]:
        L_inv = L_fm / HBARC
        k0 = 2 * np.pi / L_inv
        xs = np.linspace(-0.30, -1e-4, 80)
        vs = [phys_S0(x * k0 ** 2)[0] - 4 * np.pi * c_lm(0, x * k0 ** 2, L_inv)[0] for x in xs]
        r_s0 = None
        for idx in range(len(xs) - 1, 0, -1):
            if vs[idx - 1] * vs[idx] < 0:
                cand = solve_1D(mN_p, L_fm, phys_S0, (xs[idx - 1] * k0 ** 2, xs[idx] * k0 ** 2))
                if cand["R"] > 0:
                    r_s0 = cand
                    break
        assert r_s0 is not None
        r_s1 = solve_1D(mN_p, L_fm, phys_S0, (0.05 * k0 ** 2, 0.999 * k0 ** 2))
        r_p1 = solve_1D(mN_p, L_fm, phys_P0, (0.5 * k0 ** 2, 0.9999 * k0 ** 2))
        r_p2_cs = solve_2D_A1m(mN_p, L_fm, phys_P0, phys_F4_cs, (0.5 * k0 ** 2, 0.9999 * k0 ** 2))
        r_p2_pc = solve_2D_A1m(mN_p, L_fm, phys_P0, phys_F4_pc, (0.5 * k0 ** 2, 0.9999 * k0 ** 2))

        ks0 = np.sqrt((0.5 / (r_s0["E"] ** 2 * L_inv ** 3)) / r_s0["R"])
        ks1 = np.sqrt((3.0 / (r_s1["E"] ** 2 * L_inv ** 3)) / r_s1["R"])
        kp0 = np.sqrt((3.0 / (r_p1["E"] ** 2 * L_inv ** 3)) / r_p1["R"])
        dR_cs = (r_p2_cs["R_PP"] - r_p1["R"]) / r_p1["R"]
        dR_pc = (r_p2_pc["R_PP"] - r_p1["R"]) / r_p1["R"]
        assert abs(dR_cs) < 0.015 and abs(r_p2_cs["mix"] - np.sqrt(7 / 3)) < 0.05
        print(f"  {L_fm:5.1f} | {r_s0['dE']:+6.2f} {r_s1['dE']:+6.2f} {r_p1['dE']:+6.2f} | "
              f"{r_p1['E']-r_s0['E']:+8.2f} {r_p1['E']-r_s1['E']:+8.2f} | "
              f"{ks0*kp0:10.4f} {ks1*kp0:10.4f} | {dR_cs:+11.3e} {dR_pc:+9.2e} {r_p2_cs['mix']:9.4f}")
    print("[PASS II.4-6] All CalLat, BaSc, and physical Granada PWA Lellouch-Luscher checks passed.")


if __name__ == "__main__":
    verify_part1()
    verify_part2()
    print("\nALL VERIFICATIONS PASSED SUCCESSFULLY (EXIT 0).")
