#!/usr/bin/env python3
"""
Verification suite for PC-001280 (PC-1280):
Causal role of electroweak molecular parity violation in biological homochirality.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (zero network, zero external files).
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, fsolve
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import gamma as sp_gamma, iv
from scipy.stats import binom, norm

# Physical constants (CODATA / SI exact)
K_B_EV = 8.617333262e-5        # eV / K
HARTREE_EV = 27.211386245988   # eV / E_h
N_A = 6.02214076e23            # mol^-1
R_GAS_KJ = 8.314462618e-3      # kJ / (mol K)
EV_TO_JMOL = 96485.3321233     # J / mol per eV
YR_SEC = 365.25 * 86400.0      # seconds per Julian year


# =============================================================================
# MODULE 1: Exact Microreversible Electroweak Normal Form of Higgs-Blackmond (2025)
# =============================================================================
def hb_steady_and_linear(mode="constructive", ratio=1.658755, R=4.0, kref=10.0,
                         khomo=1.0, phi=0.1, K=100.0):
    """Racemic steady state & antisymmetric Jacobian of Higgs & Blackmond (2025, PNAS)."""
    if mode == "constructive":
        k2f = kref
        k1f = ratio * k2f
        k1b = k1f / K
        k2b = k2f / K
        phi_A_in, phi_ch = phi, 0.0
        guess = [0.044, 0.064]
    else:
        k1b = kref
        k2b = ratio * k1b
        k1f = K * k1b
        k2f = K * k2b
        phi_A_in, phi_ch = 0.0, 0.5 * phi
        guess = [0.654, 0.037]

    ksum_f = k1f + k2f
    ksum_b = k1b + k2b

    def res(v):
        A, M = v
        H = khomo * M * M / phi
        return [
            phi_A_in - phi * A - 2.0 * ksum_f * H * A + 2.0 * ksum_b * H * M,
            phi_ch + ksum_f * H * A - ksum_b * H * M - 2.0 * (1.0 + R) * khomo * M * M - phi * M,
        ]

    A, M = fsolve(res, guess, xtol=1e-12)
    H = khomo * M * M / phi
    Jnet = A - M / K
    Ax = ksum_b * H + 4.0 * khomo * M + phi
    Bxy = (k1f - k2f) * Jnet
    Byx = 2.0 * khomo * M
    J = np.array([[-Ax, Bxy], [Byx, -phi]])
    eigs = np.sort(np.linalg.eigvals(J).real)
    return dict(
        mode=mode, ratio=ratio, A=A, M=M, H=H, Jnet=Jnet,
        Ax=Ax, Bxy=Bxy, Byx=Byx, J=J, lam_min=eigs[0], lam_max=eigs[1],
        k1f=k1f, k2f=k2f, k1b=k1b, k2b=k2b, khomo=khomo, R=R, phi=phi,
        K=K, phi_A_in=phi_A_in, phi_ch=phi_ch,
    )


def hb_full_rhs(state, p, g):
    """Exact 7-species microreversible nonlinear ODEs with electroweak biases g."""
    A, L, D, LL, DD, LD, DL = state
    gM, gD, g1t, g2t, ght, gin = (g[k] for k in ("gM", "gD", "g1t", "g2t", "ght", "gin"))
    k1fL = p["k1f"] * np.exp(+(g1t - gD))
    k1fD = p["k1f"] * np.exp(-(g1t - gD))
    k1bL = p["k1b"] * np.exp(+(g1t - gM - gD))
    k1bD = p["k1b"] * np.exp(-(g1t - gM - gD))
    k2f_DLL = p["k2f"] * np.exp(+(g2t - gD))
    k2f_LDD = p["k2f"] * np.exp(-(g2t - gD))
    k2b_DLL = p["k2b"] * np.exp(+(g2t + gM - gD))
    k2b_LDD = p["k2b"] * np.exp(-(g2t + gM - gD))
    khL = p["khomo"] * np.exp(+(ght - 2.0 * gM))
    khD = p["khomo"] * np.exp(-(ght - 2.0 * gM))
    khet = p["R"] * p["khomo"]
    phi = p["phi"]

    phi_L_in = p["phi_ch"] * (1.0 + gin)
    phi_D_in = p["phi_ch"] * (1.0 - gin)
    r1L = k1fL * LL * A - k1bL * LL * L
    r1D = k1fD * DD * A - k1bD * DD * D
    r2L = k2f_LDD * DD * A - k2b_LDD * DD * L
    r2D = k2f_DLL * LL * A - k2b_DLL * LL * D
    r_homL = khL * L * L
    r_homD = khD * D * D
    r_het = khet * L * D
    return np.array([
        p["phi_A_in"] - phi * A - r1L - r1D - r2L - r2D,
        phi_L_in + r1L + r2L - 2.0 * r_homL - 2.0 * r_het - phi * L,
        phi_D_in + r1D + r2D - 2.0 * r_homD - 2.0 * r_het - phi * D,
        r_homL - phi * LL,
        r_homD - phi * DD,
        r_het - phi * LD,
        r_het - phi * DL,
    ])


def compute_hb_cubic_a3(mode, rc, Kval):
    """Homotopy continuation from supercritical branch to extract exact cubic coefficient a3."""
    p0 = hb_steady_and_linear(mode, rc, K=Kval)
    wL = np.array([p0["phi"], p0["Bxy"]]) / (p0["Ax"] + p0["phi"])
    dmu_dr = (
        hb_steady_and_linear(mode, rc + 1e-4, K=Kval)["lam_max"]
        - hb_steady_and_linear(mode, rc - 1e-4, K=Kval)["lam_max"]
    ) / 2e-4
    dr = 1e-4 / dmu_dr

    def ss_5(v, pp):
        A, L, D, LL, DD = v
        r1L = pp["k1f"] * LL * A - pp["k1b"] * LL * L
        r1D = pp["k1f"] * DD * A - pp["k1b"] * DD * D
        r2L = pp["k2f"] * DD * A - pp["k2b"] * DD * L
        r2D = pp["k2f"] * LL * A - pp["k2b"] * LL * D
        r_het = pp["R"] * pp["khomo"] * L * D
        return [
            pp["phi_A_in"] - pp["phi"] * A - r1L - r1D - r2L - r2D,
            pp["phi_ch"] + r1L + r2L - 2.0 * pp["khomo"] * L * L - 2.0 * r_het - pp["phi"] * L,
            pp["phi_ch"] + r1D + r2D - 2.0 * pp["khomo"] * D * D - 2.0 * r_het - pp["phi"] * D,
            pp["khomo"] * L * L - pp["phi"] * LL,
            pp["khomo"] * D * D - pp["phi"] * DD,
        ]

    p_big = hb_steady_and_linear(mode, rc + 50.0 * dr, K=Kval)
    sol = fsolve(
        ss_5,
        [p_big["A"], 1.5 * p_big["M"], 0.5 * p_big["M"], 2.25 * p_big["H"], 0.25 * p_big["H"]],
        args=(p_big,),
        xtol=1e-12,
    )
    prev_scale = 50.0
    for scale in (10.0, 2.0, 1.0):
        pt = hb_steady_and_linear(mode, rc + scale * dr, K=Kval)
        A, L, D, LL, DD = sol
        s_rat = math.sqrt(scale / prev_scale)
        x0 = 0.5 * (L - D) * s_rat
        y0 = 0.5 * (LL - DD) * s_rat
        sol = fsolve(ss_5, [pt["A"], pt["M"] + x0, pt["M"] - x0, pt["H"] + y0, pt["H"] - y0],
                     args=(pt,), xtol=1e-12)
        prev_scale = scale

    A, L, D, LL, DD = sol
    p1 = hb_steady_and_linear(mode, rc + dr, K=Kval)
    u_star = float(np.dot(wL, [0.5 * (L - D), 0.5 * (LL - DD)]))
    a3 = p1["lam_max"] / (u_star * u_star)
    return dmu_dr, a3


def run_module_1():
    print("=" * 78)
    print("MODULE 1: Higgs-Blackmond (2025) Microreversible Electroweak Normal Form")
    print("=" * 78)
    out = {}
    for mode, Kval, ts_key in (("constructive", 100.0, "g1t"), ("destructive", 0.01, "g2t")):
        rc = brentq(lambda r: hb_steady_and_linear(mode, r, K=Kval)["lam_max"],
                    1.01, 20.0, xtol=1e-13)
        p = hb_steady_and_linear(mode, rc, K=Kval)
        dmu_dr, a3 = compute_hb_cubic_a3(mode, rc, Kval)
        wL = np.array([p["phi"], p["Bxy"]]) / (p["Ax"] + p["phi"])
        vR = np.array([1.0, p["Byx"] / p["phi"]])
        assert abs(np.dot(wL, vR) - 1.0) < 1e-12
        assert np.max(np.abs(wL @ p["J"])) < 1e-11

        # Exact Wegscheider loop-product check (detailed balance for arbitrary g)
        gM_t, gD_t, g1_t, g2_t = 1.7e-3, -0.9e-3, 2.3e-3, -1.1e-3
        K_L_via_1 = (p["k1f"] * math.exp(g1_t - gD_t)) / (p["k1b"] * math.exp(g1_t - gM_t - gD_t))
        K_L_via_2 = (p["k2f"] * math.exp(-(g2_t - gD_t))) / (p["k2b"] * math.exp(-(g2_t + gM_t - gD_t)))
        K_D_via_1 = (p["k1f"] * math.exp(-(g1_t - gD_t))) / (p["k1b"] * math.exp(-(g1_t - gM_t - gD_t)))
        assert abs(K_L_via_1 / K_L_via_2 - 1.0) < 1e-14
        assert abs(K_L_via_1 / K_D_via_1 - math.exp(2.0 * gM_t)) < 1e-14

        # Analytical Theorem 1 sensitivities vs full 7-species finite differences
        fac = p["phi"] / (p["Ax"] + p["phi"])
        anal = {
            "gM": fac * (-p["phi"] * p["M"]),
            "gD": fac * (-p["H"] * p["Bxy"]),
            "g1t": fac * (p["H"] * p["Jnet"] * p["k1f"]),
            "g2t": fac * (-p["H"] * p["Jnet"] * p["k2f"]),
            "ght": fac * (0.5 * p["M"] * ((p["k1b"] + p["k2b"]) * p["H"] + p["phi"])),
            "gin": fac * p["phi_ch"],
        }
        s0 = np.array([
            p["A"], p["M"], p["M"], p["H"], p["H"],
            p["R"] * p["khomo"] * p["M"] ** 2 / p["phi"],
            p["R"] * p["khomo"] * p["M"] ** 2 / p["phi"],
        ])
        eps = 1e-8
        max_err = 0.0
        for key in ("gM", "gD", "g1t", "g2t", "ght", "gin"):
            g = {k: 0.0 for k in anal}
            g[key] = eps
            rp = hb_full_rhs(s0, p, g)
            g[key] = -eps
            rm = hb_full_rhs(s0, p, g)
            drhs = (rp - rm) / (2.0 * eps)
            num_val = float(np.dot(wL, [0.5 * (drhs[1] - drhs[2]), 0.5 * (drhs[3] - drhs[4])]))
            err = abs(num_val - anal[key])
            max_err = max(max_err, err)
            assert err < 1e-9, f"Mismatch for {mode} {key}: {err}"

        # Exact CME diffusion matrix S (D_CME = D0 / N0)
        Sxx = (
            0.5 * p["H"] * ((p["k1f"] + p["k2f"]) * p["A"] + (p["k1b"] + p["k2b"]) * p["M"])
            + 2.0 * p["khomo"] * p["M"] ** 2
            + 0.5 * p["phi"] * p["M"]
            + 0.5 * p["phi_ch"]
        )
        Syy = 0.5 * p["khomo"] * p["M"] ** 2 + 0.5 * p["phi"] * p["H"]
        Sxy = -p["khomo"] * p["M"] ** 2
        Smat = np.array([[Sxx, Sxy], [Sxy, Syy]])
        D0 = float(0.5 * (wL @ Smat @ wL))

        # Hammond/Bronsted interpolation coefficient for gM (theta1=theta2=th, theta_h=th_h)
        cM_mid = fac * (
            p["H"] * p["Jnet"] * (p["k1f"] + p["k2f"]) * 0.5
            + 0.5 * p["M"] * (p["k1b"] + p["k2b"]) * p["H"]
            - 0.5 * p["phi"] * p["M"]
        )
        cM_late = fac * (
            p["H"] * p["Jnet"] * (p["k1f"] + p["k2f"]) * 0.6
            + 0.4 * p["M"] * (p["k1b"] + p["k2b"]) * p["H"]
            - 0.6 * p["phi"] * p["M"]
        )

        # Ground-state vs assumed transition-state volume ratios (V_min ~ 1/c^2)
        v_ratio_gM = (anal[ts_key] / anal["gM"]) ** 2
        v_ratio_gD = (anal[ts_key] / anal["gD"]) ** 2

        print(f"[{mode.upper()}] r_c = {rc:.6f}, lam_min = {p['lam_min']:.6f}, "
              f"dmu/dr = {dmu_dr:.6f}, a3 = {a3:.4f}, D0 = {D0:.6e}")
        print(f"  Sensitivities (max |anal-num| = {max_err:.2e}):")
        print(f"    c_gM={anal['gM']:+.6e}, c_gD={anal['gD']:+.6e}, c_g1t={anal['g1t']:+.6e}, "
              f"c_g2t={anal['g2t']:+.6e}, c_ght={anal['ght']:+.6e}, c_gin={anal['gin']:+.6e}")
        print(f"  Unshifted-TS volume ratios vs {ts_key}: "
              f"V(gM)/V({ts_key}) = {v_ratio_gM:.2f}x (D-selecting), "
              f"V(gD)/V({ts_key}) = {v_ratio_gD:.2f}x (D-selecting)")
        print(f"  Hammond/Bronsted gM coeff: (th=th_h=0.5)={cM_mid:+.6e}, (th=th_h=0.6)={cM_late:+.6e}")

        # Sign-inversion and volume-ratio assertions
        assert anal["gM"] < 0.0 and anal["gD"] < 0.0
        if mode == "constructive":
            assert anal["g1t"] > 0.0 and anal["g2t"] < 0.0
            assert abs(v_ratio_gM - 21.4958) < 0.01
            assert abs(v_ratio_gD - 6.3404) < 0.01
        else:
            assert anal["g1t"] < 0.0 and anal["g2t"] > 0.0
            assert cM_mid > 0.0 and cM_late < 0.0  # exact sign flip across Bronsted square
            assert abs(v_ratio_gM - 59.9822) < 0.01
            assert abs(v_ratio_gD - 1.3666) < 0.01

        out[mode] = dict(rc=rc, p=p, dmu_dr=dmu_dr, a3=a3, wL=wL, D0=D0, anal=anal,
                         v_ratio_gM=v_ratio_gM, v_ratio_gD=v_ratio_gD)
    return out


# =============================================================================
# MODULE 2: 7-Species Discrete CME Sweeps, Kondepudi-Nelson Mapping & SDE Crossover
# =============================================================================
def simulate_hb_cme_sweep(hb_info, mode, Kval, N0, g_dict, dr_dt, n_trials=600, seed=100):
    rng = np.random.default_rng(seed)
    rc = hb_info["rc"]
    p0 = hb_info["p"]
    dmu_dr = hb_info["dmu_dr"]
    a3 = hb_info["a3"]
    D0 = hb_info["D0"]
    anal = hb_info["anal"]

    D_cme = D0 / N0
    gamma = dmu_dr * dr_dt
    hpv = sum(anal[k] * g_dict.get(k, 0.0) for k in anal)
    S_pred = (hpv / math.sqrt(D_cme)) * (math.pi / gamma) ** 0.25
    P_pred = float(norm.cdf(S_pred))
    lam_nl = gamma / (a3 * D_cme)

    t_kz = 1.0 / math.sqrt(gamma)
    T_half = 3.3 * t_kz
    dt = 0.10
    n_steps = int(2.0 * T_half / dt)
    r_start = max(1.05, rc - dr_dt * T_half)
    p_init = hb_steady_and_linear(mode, r_start, K=Kval)

    nA = np.full(n_trials, p_init["A"] * N0, dtype=np.float64)
    nL = np.full(n_trials, p_init["M"] * N0, dtype=np.float64)
    nD = np.full(n_trials, p_init["M"] * N0, dtype=np.float64)
    nLL = np.full(n_trials, p_init["H"] * N0, dtype=np.float64)
    nDD = np.full(n_trials, p_init["H"] * N0, dtype=np.float64)

    gM = g_dict.get("gM", 0.0)
    gD = g_dict.get("gD", 0.0)
    g1t = g_dict.get("g1t", 0.0)
    g2t = g_dict.get("g2t", 0.0)
    ght = g_dict.get("ght", 0.0)
    gin = g_dict.get("gin", 0.0)

    phi = p0["phi"]
    khomo = p0["khomo"]
    khet = p0["R"] * khomo
    e1, e1m = math.exp(+(g1t - gD)), math.exp(-(g1t - gD))
    e1b, e1bm = math.exp(+(g1t - gM - gD)), math.exp(-(g1t - gM - gD))
    e2, e2m = math.exp(+(g2t - gD)), math.exp(-(g2t - gD))
    e2b, e2bm = math.exp(+(g2t + gM - gD)), math.exp(-(g2t + gM - gD))
    ehL = khomo * math.exp(+(ght - 2.0 * gM))
    ehD = khomo * math.exp(-(ght - 2.0 * gM))
    invN0 = 1.0 / N0

    for step in range(n_steps):
        t = -T_half + step * dt
        r = max(1.05, rc + dr_dt * t)
        if mode == "constructive":
            k2f = 10.0
            k1f = r * k2f
            k1b = k1f / Kval
            k2b = k2f / Kval
            lam_Ain, lam_Lin, lam_Din = phi * N0 * dt, 0.0, 0.0
        else:
            k1b = 10.0
            k2b = r * k1b
            k1f = Kval * k1b
            k2f = Kval * k2b
            lam_Ain = 0.0
            lam_Lin = 0.5 * phi * (1.0 + gin) * N0 * dt
            lam_Din = 0.5 * phi * (1.0 - gin) * N0 * dt

        c1fL = rng.poisson(np.maximum(0.0, k1f * e1 * nLL * nA * invN0 * dt))
        c1fD = rng.poisson(np.maximum(0.0, k1f * e1m * nDD * nA * invN0 * dt))
        c1bL = rng.poisson(np.maximum(0.0, k1b * e1b * nLL * nL * invN0 * dt))
        c1bD = rng.poisson(np.maximum(0.0, k1b * e1bm * nDD * nD * invN0 * dt))
        c2fD = rng.poisson(np.maximum(0.0, k2f * e2 * nLL * nA * invN0 * dt))
        c2fL = rng.poisson(np.maximum(0.0, k2f * e2m * nDD * nA * invN0 * dt))
        c2bD = rng.poisson(np.maximum(0.0, k2b * e2b * nLL * nD * invN0 * dt))
        c2bL = rng.poisson(np.maximum(0.0, k2b * e2bm * nDD * nL * invN0 * dt))
        chL = rng.poisson(np.maximum(0.0, ehL * nL * (nL - 1.0) * invN0 * dt))
        chD = rng.poisson(np.maximum(0.0, ehD * nD * (nD - 1.0) * invN0 * dt))
        chet = rng.poisson(np.maximum(0.0, 2.0 * khet * nL * nD * invN0 * dt))
        oA = rng.poisson(np.maximum(0.0, phi * nA * dt))
        oL = rng.poisson(np.maximum(0.0, phi * nL * dt))
        oD = rng.poisson(np.maximum(0.0, phi * nD * dt))
        oLL = rng.poisson(np.maximum(0.0, phi * nLL * dt))
        oDD = rng.poisson(np.maximum(0.0, phi * nDD * dt))
        iA = rng.poisson(lam_Ain, size=n_trials) if lam_Ain > 0 else 0
        iL = rng.poisson(lam_Lin, size=n_trials) if lam_Lin > 0 else 0
        iD = rng.poisson(lam_Din, size=n_trials) if lam_Din > 0 else 0

        nA = np.maximum(0.0, nA + iA - oA - c1fL - c1fD - c2fL - c2fD + c1bL + c1bD + c2bL + c2bD)
        nL = np.maximum(0.0, nL + iL - oL + c1fL + c2fL - c1bL - c2bL - 2 * chL - chet)
        nD = np.maximum(0.0, nD + iD - oD + c1fD + c2fD - c1bD - c2bD - 2 * chD - chet)
        nLL = np.maximum(0.0, nLL + chL - oLL)
        nDD = np.maximum(0.0, nDD + chD - oDD)

    P_emp = float(np.mean(nL > nD))
    se = math.sqrt(max(P_emp * (1.0 - P_emp), 1e-6) / n_trials)
    z_score = (P_emp - P_pred) / se
    return lam_nl, S_pred, P_pred, P_emp, se, z_score


def run_module_2(hb):
    print("\n" + "=" * 78)
    print("MODULE 2: 7-Species Discrete CME Sweeps, Kondepudi-Nelson Mapping & Crossover")
    print("=" * 78)
    tests = [
        ("constructive", 100.0, 4e6, {"gM": 1.0e-3},  1.0e-3, 600, 101),
        ("constructive", 100.0, 4e6, {"g1t": 2.5e-4}, 1.0e-3, 600, 102),
        ("destructive",  0.01,  4e6, {"g2t": 6.5e-4}, 3.0e-3, 600, 103),
        ("destructive",  0.01,  4e6, {"gM": 4.0e-3},  3.0e-3, 600, 104),
        ("destructive",  0.01,  4e6, {"gD": 7.5e-4},  3.0e-3, 600, 105),
    ]
    for mode, Kval, N0, g_dict, dr_dt, n_tr, seed in tests:
        lam_nl, S_pred, P_pred, P_emp, se, z = simulate_hb_cme_sweep(
            hb[mode], mode, Kval, N0, g_dict, dr_dt, n_trials=n_tr, seed=seed
        )
        print(f"  CME [{mode:12s}, {str(g_dict):18s}]: Lambda={lam_nl:7.1f}, "
              f"S_pred={S_pred:+.4f}, P_pred={P_pred:.4f}, P_emp={P_emp:.4f}+/-{se:.4f} (z={z:+.2f})")
        assert abs(z) < 2.6, f"CME test failed: z={z}"
        if "gM" in g_dict or "gD" in g_dict:
            assert P_emp < 0.20, "Unshifted-TS ground-state gM>0 or gD>0 must invert sign to D!"

    # Kondepudi-Nelson full-line (-inf, inf) vs half-line [0, inf) factor of sqrt(2) check
    rng = np.random.default_rng(2026)
    a3, D = 10.0, 1e-4
    gamma_kn = 100.0 * a3 * D
    S_full = 1.2
    h_kn = S_full * math.sqrt(D) * (gamma_kn / math.pi) ** 0.25
    t_kz = 1.0 / math.sqrt(gamma_kn)
    n_tr_kn = 4000
    for label, t0, S_exp in (("Full-line (t0=-3.5*t_KZ)", -3.5 * t_kz, S_full),
                             ("Half-line (t0=0, u0=0)  ", 0.0, S_full / math.sqrt(2.0))):
        T1 = 4.5 * t_kz
        n_steps = 2500
        dt = (T1 - t0) / n_steps
        u = rng.normal(0.0, math.sqrt(D / abs(gamma_kn * t0)), size=n_tr_kn) if t0 < 0 else np.zeros(n_tr_kn)
        sq = math.sqrt(2.0 * D * dt)
        for i in range(n_steps):
            mu = gamma_kn * (t0 + i * dt)
            u += (mu * u - a3 * u * u * u + h_kn) * dt + sq * rng.standard_normal(n_tr_kn)
        P_emp = float(np.mean(u > 0.0))
        se = math.sqrt(P_emp * (1.0 - P_emp) / n_tr_kn)
        P_th = float(norm.cdf(S_exp))
        z = (P_emp - P_th) / se
        print(f"  KN {label}: S_th={S_exp:.4f}, P_th={P_th:.4f}, P_emp={P_emp:.4f}+/-{se:.4f} (z={z:+.2f})")
        assert abs(z) < 3.0

    # Nonlinear 1D SDE check across dynamical (Lambda=100, 10) vs adiabatic (Lambda=0.05)
    for lam_val, n_steps, T_end_mult in ((100.0, 2500, 4.5), (10.0, 2500, 4.5), (0.05, 6000, 1.5)):
        gamma = lam_val * a3 * D
        if lam_val >= 1.0:
            S_lin = 1.0
            h = S_lin * math.sqrt(D) * (gamma / math.pi) ** 0.25
        else:
            h = 0.45 * (a3 ** 0.25) * (D ** 0.75)
            S_lin = (h / math.sqrt(D)) * (math.pi / gamma) ** 0.25
        t_kz = 1.0 / math.sqrt(gamma)
        T0 = -3.5 * t_kz if lam_val >= 1.0 else -1.5 * math.sqrt(a3 * D) / gamma
        T1 = T_end_mult * t_kz if lam_val >= 1.0 else 6.0 * math.sqrt(a3 * D) / gamma
        dt = (T1 - T0) / n_steps
        n_tr = 3000
        u = rng.normal(0.0, math.sqrt(D / abs(gamma * T0)), size=n_tr)
        sq = math.sqrt(2.0 * D * dt)
        for i in range(n_steps):
            mu = gamma * (T0 + i * dt)
            u += (mu * u - a3 * u * u * u + h) * dt + sq * rng.standard_normal(n_tr)
        P_emp = float(np.mean(u > 0.0))
        se = math.sqrt(P_emp * (1.0 - P_emp) / n_tr)
        P_lin = float(norm.cdf(S_lin))
        if lam_val < 1.0:
            mu_K = brentq(
                lambda m: (m * m / (math.pi * math.sqrt(2.0))) * math.exp(-m * m / (4.0 * a3 * D)) - gamma,
                math.sqrt(a3 * D), 10.0 * math.sqrt(a3 * D),
            )
            beta_eff = 2.0 * h * math.sqrt(mu_K / a3) / D
            P_kramers = 1.0 / (1.0 + math.exp(-beta_eff))
            print(f"  1D SDE Adiabatic (Lambda={lam_val:5.2f}): P_emp={P_emp:.4f}+/-{se:.4f}, "
                  f"P_Kramers={P_kramers:.4f}, P_lin(naive)={P_lin:.4f} (saturates!)")
            assert P_emp < P_lin - 0.03, "Adiabatic regime must saturate below naive linear extrapolation!"
            assert abs(P_emp - P_kramers) < 0.08
        else:
            print(f"  1D SDE Dynamical (Lambda={lam_val:5.1f}): P_emp={P_emp:.4f}+/-{se:.4f}, P_lin={P_lin:.4f}")
            assert abs(P_emp - P_lin) < 3.0 * se


# =============================================================================
# MODULE 3: Exact Biased JBG (2015) SDE, 2D Discrete CME & Triple No-Go Theorem
# =============================================================================
def solve_exact_jbg_2d_cme(N, V, ka, kn, kd, g):
    """Exact stationary eigenvector of the 2D discrete CME for biased JBG (2015):
       A+L -> 2L at ka*(1+g)/V, A+D -> 2D at ka*(1-g)/V, A <-> L,D at kn, kd.
    """
    idx = {}
    states = []
    for nL in range(N + 1):
        for nD in range(N - nL + 1):
            idx[(nL, nD)] = len(states)
            states.append((nL, nD))
    M = len(states)
    Q = lil_matrix((M, M), dtype=np.float64)
    for i, (nL, nD) in enumerate(states):
        nA = N - nL - nD
        out = 0.0
        if nA > 0:
            rLp = (kn + ka * (1.0 + g) * nL / V) * nA
            rDp = (kn + ka * (1.0 - g) * nD / V) * nA
            Q[idx[(nL + 1, nD)], i] += rLp
            Q[idx[(nL, nD + 1)], i] += rDp
            out += rLp + rDp
        if nL > 0:
            rLm = kd * nL
            Q[idx[(nL - 1, nD)], i] += rLm
            out += rLm
        if nD > 0:
            rDm = kd * nD
            Q[idx[(nL, nD - 1)], i] += rDm
            out += rDm
        Q[i, i] = -out
    Q = Q.tocsr().tolil()
    Q[M - 1, :] = 1.0
    rhs = np.zeros(M, dtype=np.float64)
    rhs[M - 1] = 1.0
    p = spsolve(Q.tocsr(), rhs)
    p = np.maximum(p, 0.0)
    p /= p.sum()

    p_pos, p_eq, mean_w, mean_nch = 0.0, 0.0, 0.0, 0.0
    for i, (nL, nD) in enumerate(states):
        nch = nL + nD
        mean_nch += p[i] * nch
        if nL > nD:
            p_pos += p[i]
        elif nL == nD:
            p_eq += p[i]
        if nch > 0:
            mean_w += p[i] * (nL - nD) / nch
    return p_pos + 0.5 * p_eq, mean_w, mean_nch


def jbg_exact_mfpt(alpha, kappa):
    """Exact dimensionless MFPT tau(-1 -> 0) / (N_ch / k_d) from backward FP equation:
       (1/2) B(w) T'' + A(w) T' = -1, T'(-1) = 0, T(0) = 0,
       with A(w) = (-2*alpha*w + kappa*(1-w^2))*(k_d/N_ch), B(w) = 2*(1-w^2)*(k_d/N_ch).
       Endpoint singularities cancel analytically via y = -1 + u*(1+x) and v = u^alpha.
    """
    def inner(t):
        def f(v):
            u = v ** (1.0 / alpha)
            return ((2.0 - u * t) ** (alpha - 1.0)) * math.exp(kappa * (u - 1.0) * t) / alpha
        val, _ = quad(f, 0.0, 1.0, epsabs=1e-11, epsrel=1e-11)
        return val * ((2.0 - t) ** (-alpha))
    res, _ = quad(inner, 0.0, 1.0, epsabs=1e-10, epsrel=1e-10)
    return res


def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Exact Biased JBG (2015) SDE, 2D CME Validation & Triple No-Go")
    print("=" * 78)

    # 1. Exact zero-flux Fokker-Planck residual check: J(w) = A(w) P_s - 0.5 d/dw [B(w) P_s] == 0
    #    for A(w) = (-2*alpha*w + kappa*(1-w^2))*(k_d/N_ch), B(w) = (2*k_d/N_ch)*(1-w^2),
    #    and P_s(w) ~ (1-w^2)^(alpha-1) * exp(kappa*w) (factor of 1, NOT 2, in drift!)
    max_fp_res = 0.0
    for alpha, kappa in ((0.2, 1.2), (0.05, 1.5), (0.5, 0.8)):
        for w in (-0.8, -0.3, 0.0, 0.4, 0.85):
            # Analytic derivative of B(w)*P_s(w) = 2*(1-w^2)^alpha * exp(kappa*w) (setting k_d/N_ch = 1)
            A_val = -2.0 * alpha * w + kappa * (1.0 - w * w)
            Ps_val = ((1.0 - w * w) ** (alpha - 1.0)) * math.exp(kappa * w)
            d_BPs_dw = 2.0 * (((1.0 - w * w) ** (alpha - 1.0)) * math.exp(kappa * w) *
                              (-2.0 * alpha * w + kappa * (1.0 - w * w)))
            flux = A_val * Ps_val - 0.5 * d_BPs_dw
            max_fp_res = max(max_fp_res, abs(flux))
    print(f"  Zero-flux FP identity check max |A*P_s - 0.5*(B*P_s)'| = {max_fp_res:.2e}")
    assert max_fp_res < 1e-13

    # 2. Analytical Bessel normalization check
    for alpha, kappa in ((0.2, 1.2), (0.05, 1.5)):
        Z_num, _ = quad(lambda w: (1.0 - w * w) ** (alpha - 1.0) * math.exp(kappa * w),
                        -1.0, 1.0, limit=200)
        Z_anal = math.sqrt(math.pi) * sp_gamma(alpha) * (2.0 / kappa) ** (alpha - 0.5) * iv(alpha - 0.5, kappa)
        rel_err = abs(Z_anal - Z_num) / Z_num
        P_plus = quad(lambda w: (1.0 - w * w) ** (alpha - 1.0) * math.exp(kappa * w),
                      0.0, 1.0, limit=200)[0] / Z_num
        P_asymp = 1.0 / (1.0 + math.exp(-2.0 * kappa))
        print(f"  Bessel norm (alpha={alpha:.2f}, kappa={kappa:.2f}): Z_anal={Z_anal:.8f}, "
              f"rel_err={rel_err:.2e}, P(w>0)={P_plus:.5f} (asymp={P_asymp:.5f})")
        assert rel_err < 1e-9

    # 3. Direct validation against EXACT 2D discrete Chemical Master Equation (stationary null vector)
    print("  Exact 2D discrete CME validation of kappa = N_ch * g (with N_ch = N*(1 - k_d/(k_a*c))):")
    cme_cases = [
        ("kc>>kd, a=0.20, g=0.01 ", 120, 0.2, 1.0, 1.0, 1.0,        0.01),
        ("kc>>kd, a=0.50, g=0.01 ", 150, 0.5, 1.0, 1.0, 1.0,        0.01),
        ("kc=2kd, a=0.20, g=0.02 ", 120, 0.2, 1.0, 1.0, 300.0,      0.02),
        ("kc=3kd, a=0.30, g=0.015", 120, 0.3, 1.0, 1.0, 133.333333, 0.015),
    ]
    for label, N, V, ka, kn, kd, g in cme_cases:
        c = N / V
        alpha = V * kn / ka
        Nch = N * (1.0 - kd / (ka * c))
        kap = Nch * g
        p_cme, mw_cme, nch_cme = solve_exact_jbg_2d_cme(N, V, ka, kn, kd, g)
        Z = math.sqrt(math.pi) * sp_gamma(alpha) * (2.0 / kap) ** (alpha - 0.5) * iv(alpha - 0.5, kap)
        p_fp = quad(lambda w: (1.0 - w * w) ** (alpha - 1.0) * math.exp(kap * w), 0.0, 1.0, limit=200)[0] / Z
        mw_fp = quad(lambda w: w * (1.0 - w * w) ** (alpha - 1.0) * math.exp(kap * w), -1.0, 1.0, limit=200)[0] / Z
        Z2 = math.sqrt(math.pi) * sp_gamma(alpha) * (2.0 / (2.0 * kap)) ** (alpha - 0.5) * iv(alpha - 0.5, 2.0 * kap)
        p_fp2 = quad(lambda w: (1.0 - w * w) ** (alpha - 1.0) * math.exp(2.0 * kap * w), 0.0, 1.0, limit=200)[0] / Z2
        print(f"    [{label}] N_ch={Nch:5.1f} (<n_ch>={nch_cme:5.1f}), kap={kap:.4f}: "
              f"P_CME={p_cme:.5f} vs P_FP(kap)={p_fp:.5f} (err={abs(p_cme-p_fp):.4f}; wrong 2*kap={p_fp2:.5f})")
        assert abs(p_cme - p_fp) < 0.01, "2D CME must match exp(kappa*w) law!"
        assert abs(mw_cme - mw_fp) < 0.015
        assert abs(p_cme - p_fp2) > 0.08, "Wrong exp(2*kappa*w) law must be strongly excluded!"

    # 4. Exact 1D backward Fokker-Planck MFPT: symmetric baseline (kappa=0) AND biased (kappa=kappa_95)
    k95 = 0.5 * math.log(0.95 / 0.05)  # 1.472219
    for alpha in (0.5, 0.2, 0.05):
        tau_sym = jbg_exact_mfpt(alpha, 0.0)
        tau_bias = jbg_exact_mfpt(alpha, k95)
        lb_sym = 1.0 / (2.0 * alpha)
        lb_bias = (1.0 - math.exp(-k95)) / (2.0 * alpha * k95)
        print(f"  JBG MFPT (alpha={alpha:.2f}): sym={tau_sym:.6f} (lb={lb_sym:.4f}), "
              f"biased(k95)={tau_bias:.6f} (lb={lb_bias:.4f})")
        assert tau_sym > lb_sym and tau_bias > lb_bias

    # 5. Triple No-Go quantitative thresholds at g_PV = 1.20e-16, alpha = 0.05, k_d = 1 s^-1
    g_pv = 6.2e-18 / (2.0 * K_B_EV * 300.0)  # 1.1991e-16 (exact Quack 2022 Ala 6.2 aeV)
    Nch_95_stat = k95 / g_pv                 # 1.228e16 (stationary alpha->0+ threshold)
    Nch_95_hit = math.log(19.0) / g_pv       # 2.456e16 (first-hit from w0=0: P_hit = 1/(1+exp(-kappa)))
    tau_sym_yr = jbg_exact_mfpt(0.05, 0.0) * Nch_95_stat / YR_SEC
    tau_sym_lb_yr = (Nch_95_stat / (2.0 * 0.05)) / YR_SEC
    tau_bias_yr = jbg_exact_mfpt(0.05, k95) * Nch_95_stat / YR_SEC
    print(f"  JBG 95% stationary (g_PV={g_pv:.2e}, alpha=0.05, k_d=1/s):")
    print(f"    N_ch >= {Nch_95_stat:.2e} (first-hit from w0=0 requires 2x: N_ch >= {Nch_95_hit:.2e})")
    print(f"    tau_switch(-1->0): biased = {tau_bias_yr:.2e} yr, sym = {tau_sym_yr:.2e} yr (lb = {tau_sym_lb_yr:.2e} yr)")
    assert tau_bias_yr > 2e9 and tau_sym_lb_yr > 3.8e9


# =============================================================================
# MODULE 4: Conditional Prebiotic Phase Boundaries, Kibble-Zurek & Competing Biases
# =============================================================================
def run_module_4(hb):
    print("\n" + "=" * 78)
    print("MODULE 4: Conditional Phase Boundaries (TS vs Ground-State), KZ & Competing Biases")
    print("=" * 78)
    T_ref = 300.0
    kBT_eV = K_B_EV * T_ref
    kBT_Eh = kBT_eV / HARTREE_EV

    species = [
        ("Ala (Quack 2022 T2, 6.2 aeV)",          6.2e-18 / (2.0 * kBT_eV)),
        ("Ala (Aucar 2026 4c-B3LYP, 1.2e-19 Eh)", 1.2e-19 / (2.0 * kBT_Eh)),
        ("Glycerald. (Aucar 2026, 1.5e-19 Eh)",   1.5e-19 / (2.0 * kBT_Eh)),
        ("Cyano-oxirane (Quack 2022, 12.4 aeV)",  12.4e-18 / (2.0 * kBT_eV)),
        ("S-Ala (Aucar 2026 Z=16, 3.5e-18 Eh)",   3.5e-18 / (2.0 * kBT_Eh)),
        ("Te-Ala (Aucar 2026 Z=52, 3.5e-15 Eh)",  3.5e-15 / (2.0 * kBT_Eh)),
        ("Soai thresh. (Hawbaker 2019, 1.5e-5 J/mol)", 1.5e-5 / (2.0 * R_GAS_KJ * 1e3 * 298.0)),
    ]

    chi_con_TS = abs(hb["constructive"]["anal"]["g1t"]) / math.sqrt(hb["constructive"]["D0"])
    chi_des_TS = abs(hb["destructive"]["anal"]["g2t"]) / math.sqrt(hb["destructive"]["D0"])
    chi_des_gM = abs(hb["destructive"]["anal"]["gM"]) / math.sqrt(hb["destructive"]["D0"])
    chi_des_gD = abs(hb["destructive"]["anal"]["gD"]) / math.sqrt(hb["destructive"]["D0"])
    chi_con_gM = abs(hb["constructive"]["anal"]["gM"]) / math.sqrt(hb["constructive"]["D0"])
    chi_con_gD = abs(hb["constructive"]["anal"]["gD"]) / math.sqrt(hb["constructive"]["D0"])
    print(f"  Exact chi_eff (destructive):  assumed TS g2t={chi_des_TS:.4f} (L), "
          f"unshifted-TS gM={chi_des_gM:.5f} (D, 59.98x V), gD={chi_des_gD:.4f} (D, 1.37x V)")
    print(f"  Exact chi_eff (constructive): assumed TS g1t={chi_con_TS:.4f} (L), "
          f"unshifted-TS gM={chi_con_gM:.5f} (D, 21.50x V), gD={chi_con_gD:.4f} (D, 6.34x V)")

    C0 = 1e-3            # mol / L
    k_unit = 1e-4        # s^-1
    phi = 0.1
    tau_sweep = 1e4 * YR_SEC
    N_turn = k_unit * tau_sweep
    z95 = norm.ppf(0.95)
    gamma_dimless = 2.0 * phi / N_turn
    gamma_phys = gamma_dimless * k_unit**2

    print(f"\n  Sweep benchmark: C0={C0:.0e} M, k_unit={k_unit:.0e} s^-1, tau_sweep=1e4 yr "
          f"(N_turn={N_turn:.2e}, gamma_dimless={gamma_dimless:.2e})")
    print("  [A] Conditional on ASSUMED transition-state bias (g2t=g_PV des, g1t=g_PV con -> L-selecting):")
    print(f"  {'Species / Scale':44s} | {'g_PV':>9s} | {'N_min(des,L)':>12s} | {'V_min(des,L) L':>14s} | {'V_min(con,L) L':>14s}")
    for name, g_pv in species:
        Nmin_des = (z95**2 / (chi_des_TS**2 * g_pv**2)) * math.sqrt(2.0 * phi / (math.pi * N_turn))
        Nmin_con = (z95**2 / (chi_con_TS**2 * g_pv**2)) * math.sqrt(2.0 * phi / (math.pi * N_turn))
        Vmin_des = Nmin_des / (C0 * N_A)
        Vmin_con = Nmin_con / (C0 * N_A)
        print(f"  {name:44s} | {g_pv:9.2e} | {Nmin_des:12.2e} | {Vmin_des:14.2e} | {Vmin_con:14.2e}")

    print("\n  [B] Unshifted transition states (g_TS=0): pure L-stabilizing monomer (gM) or LL-dimer (gD) -> D-selecting:")
    print(f"  {'Species (CHNO biomolecules)':44s} | {'V_min(des,gM,D)':>15s} | {'V_min(des,gD,D)':>15s} | {'V_min(con,gM,D)':>15s}")
    for name, g_pv in species[:3]:
        V_des_gM = (z95**2 / (chi_des_gM**2 * g_pv**2)) * math.sqrt(2.0 * phi / (math.pi * N_turn)) / (C0 * N_A)
        V_des_gD = (z95**2 / (chi_des_gD**2 * g_pv**2)) * math.sqrt(2.0 * phi / (math.pi * N_turn)) / (C0 * N_A)
        V_con_gM = (z95**2 / (chi_con_gM**2 * g_pv**2)) * math.sqrt(2.0 * phi / (math.pi * N_turn)) / (C0 * N_A)
        print(f"  {name:44s} | {V_des_gM:15.2e} | {V_des_gD:15.2e} | {V_con_gM:15.2e}")

    # Kibble-Zurek freeze-out scale & spatial mixing
    tau_kz_phys = 1.0 / math.sqrt(gamma_phys)
    D_mol = 1e-9
    l_kz_mol = math.sqrt(D_mol * tau_kz_phys)
    V_kz_mol_L = (4.0 / 3.0) * math.pi * (l_kz_mol**3) * 1e3
    l_kz_eddy = math.sqrt(1e-2 * tau_kz_phys)
    g_ala = 6.2e-18 / (2.0 * kBT_eV)
    v_wall = g_ala * math.sqrt(D_mol * k_unit)
    dist_100Myr = v_wall * (1e8 * YR_SEC)
    print(f"\n  Kibble-Zurek freeze-out: tau_KZ = {tau_kz_phys:.2e} s ({tau_kz_phys/YR_SEC:.2f} yr)")
    print(f"    Quiescent molecular diffusion (D=1e-9 m^2/s): l_KZ = {l_kz_mol:.3f} m, V_KZ = {V_kz_mol_L:.1f} L")
    print(f"    Wind-mixed lake (D_eddy=1e-2 m^2/s):          l_KZ = {l_kz_eddy:.0f} m (coherent km-scale mixing)")
    print(f"    Domain-wall drift at g_PV={g_ala:.2e}: v_wall = {v_wall:.2e} m/s -> {dist_100Myr:.2e} m in 100 Myr")

    # Adiabatic Kramers floor (assumed TS g2t vs unshifted-TS monomer gM)
    a3_des = hb["destructive"]["a3"]
    D0_des = hb["destructive"]["D0"]
    c_des_ts = abs(hb["destructive"]["anal"]["g2t"])
    c_des_gM = abs(hb["destructive"]["anal"]["gM"])
    rhs_95 = math.log(0.95 / 0.05)
    N_floor_ts = (rhs_95 * (a3_des**0.25) * (D0_des**0.75) / (2.0 * math.sqrt(2.0) * c_des_ts * g_ala * (30.0**0.25))) ** (4.0 / 3.0)
    tau_ad_ts_yr = (2.0 * phi * N_floor_ts) / (a3_des * D0_des * k_unit * YR_SEC)
    N_floor_gM = (rhs_95 * (a3_des**0.25) * (D0_des**0.75) / (2.0 * math.sqrt(2.0) * c_des_gM * g_ala * (30.0**0.25))) ** (4.0 / 3.0)
    tau_ad_gM_yr = (2.0 * phi * N_floor_gM) / (a3_des * D0_des * k_unit * YR_SEC)
    print(f"  Adiabatic Kramers floor (g_PV={g_ala:.2e}, destructive):")
    print(f"    Assumed TS g2t:     N_floor = {N_floor_ts:.2e} (requires tau_sweep > {tau_ad_ts_yr:.2e} yr)")
    print(f"    Unshifted-TS gM:    N_floor = {N_floor_gM:.2e} (requires tau_sweep > {tau_ad_gM_yr:.2e} yr, D-selecting)")
    assert tau_ad_ts_yr > 1e10 and tau_ad_gM_yr > 1e11

    # Competing chiral bias ceilings in 4e9 L wind-mixed lake
    V_lake_L = 4e9
    N_lake_mol = C0 * V_lake_L
    M_ala_kg = N_lake_mol * 0.08909
    g_ciss = 0.050 / (2.0 * kBT_eV)
    f_mag_star = g_ala / g_ciss
    c_in_des = hb["destructive"]["anal"]["gin"]
    wLx_des = hb["destructive"]["wL"][0]

    f_met_ts = (c_des_ts / c_in_des) * (g_ala / 0.01)
    du0_ts = (c_des_ts * g_ala) * math.sqrt(2.0 * math.pi) * (k_unit * tau_kz_phys)
    m_pure_ts_ug = 2.0 * (du0_ts / wLx_des) * M_ala_kg * 1e9
    m_met_ts_mg = (m_pure_ts_ug / 0.01) * 1e-3

    f_met_gM = (c_des_gM / c_in_des) * (g_ala / 0.01)
    du0_gM = (c_des_gM * g_ala) * math.sqrt(2.0 * math.pi) * (k_unit * tau_kz_phys)
    m_pure_gM_ug = 2.0 * (du0_gM / wLx_des) * M_ala_kg * 1e9
    m_met_gM_mg = (m_pure_gM_ug / 0.01) * 1e-3

    print(f"\n  Competing-field dominance ceilings in 4e9 L lake (g_PV={g_ala:.2e}):")
    print(f"    CISS magnetite (H_SO=50 meV, g_CISS={g_ciss:.3f}): f_mag* = {f_mag_star:.2e}")
    print(f"    Steady meteoritic inflow (ee=1%): f_met* = {f_met_ts:.2e} (assumed TS g2t) / {f_met_gM:.2e} (unshifted-TS gM)")
    print(f"    Impulse during tau_KZ={tau_kz_phys/YR_SEC:.1f} yr:")
    print(f"      Assumed TS g2t:  {m_pure_ts_ug:.1f} ug pure L ({m_met_ts_mg:.2f} mg of 1% ee meteoritic aa)")
    print(f"      Unshifted-TS gM: {m_pure_gM_ug:.2f} ug pure L ({m_met_gM_mg:.2f} mg of 1% ee meteoritic aa)")
    assert f_mag_star < 1e-15 and m_met_ts_mg < 100.0 and m_met_gM_mg < 2.0


# =============================================================================
# MODULE 5: Boltzmann Conformational-Ensemble Sign-Reversal Sensitivity
# =============================================================================
def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Boltzmann Conformational-Ensemble Sign-Reversal Sensitivity")
    print("=" * 78)
    alpha_z = math.radians(50.0)
    alpha_min = math.radians(60.0)
    max_err = 0.0
    for V_b in (8.0, 15.0, 25.0):
        ratios = []
        for T in (290.0, 315.0, 343.0):
            kap = V_b / (2.0 * R_GAS_KJ * T)
            num, _ = quad(lambda a: math.sin(2.0 * (a - alpha_z)) * math.exp(kap * math.cos(2.0 * (a - alpha_min))),
                          0.0, math.pi)
            den, _ = quad(lambda a: math.exp(kap * math.cos(2.0 * (a - alpha_min))), 0.0, math.pi)
            avg_num = num / den
            avg_anal = math.sin(2.0 * (alpha_min - alpha_z)) * iv(1, kap) / iv(0, kap)
            max_err = max(max_err, abs(avg_num - avg_anal))
            ratios.append(avg_anal)
        dV_solv_star = 0.5 * V_b * math.sin(2.0 * (alpha_min - alpha_z))
        print(f"  V_b={V_b:4.1f} kJ/mol: <Epv>/Epv0 at 290/315/343 K = "
              f"{ratios[0]:.4f} / {ratios[1]:.4f} / {ratios[2]:.4f}; "
              f"sign-flip dV_solv* = {dV_solv_star:.2f} kJ/mol ({dV_solv_star/(R_GAS_KJ*315.0):.2f} kBT)")
    print(f"  Exact Bessel conformational-integral max error = {max_err:.2e}")
    assert max_err < 1e-14


# =============================================================================
# MODULE 6: Exact Statistical Identifiability Bounds & 5-Sigma Heavy-Atom Lab Protocol
# =============================================================================
def exact_binom_n_min(p1, alpha, power_target=0.90):
    """Exact minimum n for one-sided binomial test of H0: p=0.5 vs H1: p=p1."""
    if p1 >= 1.0 - 1e-12:
        return int(math.ceil(math.log2(1.0 / alpha)))
    z_a = norm.ppf(1.0 - alpha)
    z_b = norm.ppf(power_target)
    n_est = max(1, int(((z_a * 0.5 + z_b * math.sqrt(p1 * (1.0 - p1))) / (p1 - 0.5)) ** 2))
    lo = max(1, int(0.5 * n_est) - 5)
    hi = max(lo + 50, int(1.5 * n_est) + 20)

    def ok(n):
        kc = int(binom.isf(alpha, n, 0.5)) + 1
        while kc > 0 and binom.sf(kc - 2, n, 0.5) <= alpha:
            kc -= 1
        if kc > n:
            return False
        return binom.sf(kc - 1, n, p1) >= power_target

    while not ok(hi):
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def run_module_6(hb):
    print("\n" + "=" * 78)
    print("MODULE 6: Exact Identifiability Bounds & 5-Sigma Heavy-Atom (Z^5) Lab Protocol")
    print("=" * 78)
    alpha_05 = 0.05
    alpha_3s = float(norm.sf(3.0))
    alpha_5s = float(norm.sf(5.0))

    print("  1) Independent-biosphere sample size n* (exact binomial, power=0.90):")
    print(f"     {'S':>6s} | {'p=Phi(S)':>8s} | {'D_KL (nat)':>10s} | {'n*(p<0.05)':>10s} | {'n*(3-sig)':>10s} | {'n*(5-sig)':>10s}")
    for S in (0.10, 0.25, 0.50, 1.00, 1.6449, 2.3263, 10.0):
        p1 = float(norm.cdf(S))
        dkl = math.log(2.0) + (0.0 if p1 >= 1.0 - 1e-15 else p1 * math.log(p1) + (1.0 - p1) * math.log(1.0 - p1))
        n05 = exact_binom_n_min(p1, alpha_05, 0.90)
        n3s = exact_binom_n_min(p1, alpha_3s, 0.90)
        n5s = exact_binom_n_min(p1, alpha_5s, 0.90)
        print(f"     {S:6.3f} | {p1:8.5f} | {dkl:10.4e} | {n05:10d} | {n3s:10d} | {n5s:10d}")
        if S >= 10.0:
            assert n05 == 5 and n3s == 10 and n5s == 22

    print("\n  2) Laboratory heavy-atom (Z^5) autocatalytic bifurcation design (V=1 L, C0=0.1 M, tau=1 day, assumed TS g1t=g_PV):")
    V_lab = 1.0
    C0_lab = 0.1
    N0_lab = C0_lab * N_A * V_lab
    k_lab = 1e-2
    tau_lab = 86400.0
    N_turn_lab = k_lab * tau_lab
    phi = 0.1
    chi_lab = abs(hb["constructive"]["anal"]["g1t"]) / math.sqrt(hb["constructive"]["D0"])
    kBT_Eh = (K_B_EV * 300.0) / HARTREE_EV

    lab_series = [
        ("O  (Z=8,  Ala, Aucar 2026)",      8,  1.2e-19 / (2.0 * kBT_Eh)),
        ("S  (Z=16, S-Ala, Aucar 2026)",    16, 3.5e-18 / (2.0 * kBT_Eh)),
        ("Se (Z=34, Se-Ala, Aucar 2026)",   34, 2.5e-16 / (2.0 * kBT_Eh)),
        ("Te (Z=52, Te-Ala, Aucar 2026)",   52, 3.5e-15 / (2.0 * kBT_Eh)),
        ("Os (Z=76, Z^5-scaled M-complex)", 76, 3.5e-15 * (76.0 / 52.0) ** 5 / (2.0 * kBT_Eh)),
    ]
    print(f"     {'Candidate':34s} | {'g_PV':>9s} | {'S_lab':>9s} | {'N_1arm(5sig,90%)':>16s} | {'N_2arm/arm(5sig)':>16s} | {'ee* ceiling':>11s}")
    z_a5 = 5.0
    z_b90 = float(norm.ppf(0.90))
    for label, Z, g_pv in lab_series:
        S_lab = chi_lab * g_pv * math.sqrt(N0_lab) * (math.pi * N_turn_lab / (2.0 * phi)) ** 0.25
        p_lab = float(norm.cdf(S_lab))
        if S_lab < 0.05:
            dp1 = p_lab - 0.5
            n_1arm = int(math.ceil(((z_a5 * 0.5 + z_b90 * math.sqrt(p_lab * (1.0 - p_lab))) / dp1) ** 2))
        else:
            n_1arm = exact_binom_n_min(p_lab, alpha_5s, 0.90)
        dp2 = 2.0 * (p_lab - 0.5)
        n_2arm = max(
            int(math.ceil(0.5 * math.log2(1.0 / alpha_5s))),
            int(math.ceil(((z_a5 * math.sqrt(0.5) + z_b90 * math.sqrt(2.0 * p_lab * (1.0 - p_lab))) / dp2) ** 2)),
        )
        print(f"     {label:34s} | {g_pv:9.2e} | {S_lab:9.3e} | {n_1arm:16d} | {n_2arm:16d} | {g_pv:11.2e}")
        if Z == 76:
            assert S_lab > 1.0 and n_1arm <= 30


def main():
    t0 = time.perf_counter()
    hb = run_module_1()
    run_module_2(hb)
    run_module_3()
    run_module_4(hb)
    run_module_5()
    run_module_6(hb)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
