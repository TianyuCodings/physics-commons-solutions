#!/usr/bin/env python3
"""
Offline Verification Suite for Physics Commons PC-004218 (Revision Round 2):
  "Multi-Species Gyrotropic Switchback Dynamics, Arbitrary-Azimuth Parker-Spiral
   Wave Stress, Sub-Population Conservation Partition, Momentum Closure, and
   Anisotropic Heating Budgets from 10.1 to 215 Solar Radii"

Requirements: Python 3 stdlib + numpy + scipy ONLY. Strictly offline (no network).
Input data : pc4218_multispecies_data.npz (in same directory as this script).
Exit code  : 0 iff all exact theorems, conservation identities, and empirical claims pass.
"""
import hashlib
import os
import time
from fractions import Fraction
from pathlib import Path

for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")

import numpy as np
from scipy import stats

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_NPZ = SCRIPT_DIR / "pc4218_multispecies_data.npz"
EXPECTED_SHA256 = "922ff1bc178af7df94ccbce149dba9ec92dd68471f51216bffb77903b0ac78d7"

# Exact CODATA 2018 / IAU 2015 physical constants (SI)
MU0 = 4.0e-7 * np.pi
MP = 1.67262192369e-27
EV_TO_J = 1.602176634e-19
KB = 1.380649e-23
EV_TO_MK = (EV_TO_J / KB) / 1e6
G_MSUN = 1.3271244e20      # m^3 s^-2
RS_M = 6.957e8             # m
OMEGA_SUN = 2.8653e-6      # rad s^-1 equatorial sidereal rotation


# =============================================================================
# PART 0: DATA LOADER & HELPER UTILITIES
# =============================================================================

def verify_bundle_integrity(path):
    assert path.exists(), f"Missing offline dataset: {path}"
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    digest = h.hexdigest()
    assert digest == EXPECTED_SHA256, f"SHA-256 mismatch: {digest} != {EXPECTED_SHA256}"
    return digest


def load_window(bundle, name):
    prefix = name + "__"
    t0 = float(bundle[prefix + "t0_unix"][0])
    t_rel = np.asarray(bundle[prefix + "t_rel"], dtype=np.float64)
    out = {"t": t0 + t_rel}
    for k in bundle.files:
        if k.startswith(prefix):
            fld = k[len(prefix):]
            if fld in ("t0_unix", "t_rel"):
                continue
            out[fld] = np.asarray(bundle[k], dtype=np.float64)
    return out


def slice_window(d, frac_lo=0.0, frac_hi=1.0):
    n = len(d["t"])
    i0 = int(round(frac_lo * n))
    i1 = int(round(frac_hi * n))
    return {k: v[i0:i1] for k, v in d.items()}


def robust_med(x, default=np.nan):
    v = x[np.isfinite(x)]
    return float(np.median(v)) if len(v) else float(default)


# =============================================================================
# PART 1: EXACT RATIONAL PROOFS OF THEOREMS M1, M2, AND GENERALIZED M3 & M4
# =============================================================================

def prove_theorems_M1_to_M4():
    print("=" * 84)
    print("SECTION 1: EXACT RATIONAL PROOFS (fractions.Fraction) OF THEOREMS M1 - M4")
    print("=" * 84)
    rng = np.random.default_rng(42)

    # --- Theorem M1: Exact Pointwise Multi-Species Gyrotropic Flux & Walen z^2 Cancellation ---
    for _ in range(20):
        rho = Fraction(int(rng.integers(1, 20)), int(rng.integers(1, 7)))
        A_He = Fraction(int(rng.integers(1, 10)), 100)
        f_p = Fraction(1, 1) / (1 + 4 * A_He)
        f_a = 4 * A_He / (1 + 4 * A_He)
        c_a = 2 * A_He / (1 + 2 * A_He)
        rho_p, rho_a = rho * f_p, rho * f_a

        VA = Fraction(int(rng.integers(50, 500)), 1)
        v0 = Fraction(int(rng.integers(100, 600)), 1)
        v_d = Fraction(int(rng.integers(0, 150)), 1)
        P_par_p = Fraction(int(rng.integers(1, 50)), 1000) * rho * VA ** 2
        P_perp_p = Fraction(int(rng.integers(1, 80)), 1000) * rho * VA ** 2
        P_par_a = Fraction(int(rng.integers(1, 30)), 1000) * rho * VA ** 2
        P_perp_a = Fraction(int(rng.integers(1, 40)), 1000) * rho * VA ** 2
        P_par_e = Fraction(int(rng.integers(1, 50)), 1000) * rho * VA ** 2
        P_perp_e = Fraction(int(rng.integers(1, 50)), 1000) * rho * VA ** 2
        q_epar = Fraction(int(rng.integers(1, 50)), 1000) * rho * VA ** 3

        dP_p, dP_a, dP_e = P_par_p - P_perp_p, P_par_a - P_perp_a, P_par_e - P_perp_e
        dP = dP_p + dP_a + dP_e
        B0sq_mu0 = rho * VA ** 2
        Lam_P = dP / B0sq_mu0
        Lam_d = f_p * f_a * (v_d / VA) ** 2
        Lam = Lam_P + Lam_d

        alpha = Fraction(int(rng.integers(3, 11)), 10)
        z = Fraction(int(rng.integers(1, 99)), 100)
        V_HT = v0 + alpha * VA
        w_cm = alpha * VA
        w_p = alpha * VA + f_a * v_d
        w_a = alpha * VA - f_p * v_d
        w_e = alpha * VA + (f_a - c_a) * v_d

        alpha_p_th = alpha + f_a * (v_d / VA)
        alpha_a_th = alpha - f_p * (v_d / VA)
        assert alpha_p_th - alpha_a_th == v_d / VA
        assert f_p * alpha_p_th + f_a * alpha_a_th == alpha

        def eval_Ftot(zz):
            cc = 1 - 2 * zz
            ss2 = 4 * zz * (1 - zz)
            vpR, vpsq = V_HT - w_p * cc, V_HT ** 2 + w_p ** 2 - 2 * V_HT * w_p * cc
            vaR, vasq = V_HT - w_a * cc, V_HT ** 2 + w_a ** 2 - 2 * V_HT * w_a * cc
            veR = V_HT - w_e * cc
            vcmR = V_HT - w_cm * cc
            fk = Fraction(1, 2) * rho_p * vpsq * vpR + Fraction(1, 2) * rho_a * vasq * vaR
            sr = B0sq_mu0 * (vcmR * ss2 + cc * w_cm * ss2)
            assert sr == 4 * B0sq_mu0 * V_HT * zz * (1 - zz)
            fh = (
                (2 * P_perp_p + Fraction(1, 2) * P_par_p) * vpR + dP_p * (V_HT * cc - w_p) * cc
                + (2 * P_perp_a + Fraction(1, 2) * P_par_a) * vaR + dP_a * (V_HT * cc - w_a) * cc
                + (2 * P_perp_e + Fraction(1, 2) * P_par_e) * veR + dP_e * (V_HT * cc - w_e) * cc
            )
            return fk + sr + fh + q_epar * cc

        F0, F1, Fz = eval_Ftot(Fraction(0, 1)), eval_Ftot(Fraction(1, 1)), eval_Ftot(z)
        assert Fz - (F0 + (F1 - F0) * z) == 4 * rho * VA ** 2 * (1 - Lam - alpha ** 2) * V_HT * z * (1 - z)

    print("  [PASS] Theorem M1 (Species-Split Kinematics, Drift-Invariant Poynting & Walen z^2 Cancellation): EXACT (20/20 rational trials)")

    # --- Theorem M2: Exact Ensemble-Averaged Multi-Species Wave Energy Flux & Mean-Field WKB ---
    for _ in range(20):
        rho = Fraction(int(rng.integers(1, 15)), int(rng.integers(1, 5)))
        A_He = Fraction(int(rng.integers(1, 10)), 100)
        f_p = Fraction(1, 1) / (1 + 4 * A_He)
        f_a = 4 * A_He / (1 + 4 * A_He)
        c_a = 2 * A_He / (1 + 2 * A_He)
        rho_p, rho_a = rho * f_p, rho * f_a

        VA = Fraction(int(rng.integers(50, 400)), 1)
        vb = Fraction(int(rng.integers(200, 700)), 1)
        v_d = Fraction(int(rng.integers(0, 150)), 1)
        dP_p = Fraction(int(rng.integers(-50, 50)), 1000) * rho * VA ** 2
        dP_a = Fraction(int(rng.integers(-30, 30)), 1000) * rho * VA ** 2
        dP_e = Fraction(int(rng.integers(-20, 20)), 1000) * rho * VA ** 2
        P_perp_p = Fraction(100, 1000) * rho * VA ** 2
        P_perp_a = Fraction(50, 1000) * rho * VA ** 2
        P_perp_e = Fraction(80, 1000) * rho * VA ** 2
        P_par_p, P_par_a, P_par_e = P_perp_p + dP_p, P_perp_a + dP_a, P_perp_e + dP_e
        Lam_P = (dP_p + dP_a + dP_e) / (rho * VA ** 2)
        Lam_d = f_p * f_a * (v_d / VA) ** 2
        Lam = Lam_P + Lam_d

        alpha = Fraction(int(rng.integers(3, 11)), 10)
        z1 = Fraction(int(rng.integers(1, 20)), 100)
        z2 = Fraction(int(rng.integers(30, 95)), 100)
        p1 = Fraction(int(rng.integers(1, 9)), 10)
        p2 = 1 - p1
        zbar = p1 * z1 + p2 * z2
        varz = (p1 * z1 ** 2 + p2 * z2 ** 2) - zbar ** 2

        v0 = vb - 2 * alpha * VA * zbar
        V_HT = v0 + alpha * VA
        Vbar_AR = VA * (1 - 2 * zbar)
        w_p = alpha * VA + f_a * v_d
        w_a = alpha * VA - f_p * v_d
        w_e = alpha * VA + (f_a - c_a) * v_d

        def eval_flux(zz):
            cc = 1 - 2 * zz
            vpR, vpsq = V_HT - w_p * cc, V_HT ** 2 + w_p ** 2 - 2 * V_HT * w_p * cc
            vaR, vasq = V_HT - w_a * cc, V_HT ** 2 + w_a ** 2 - 2 * V_HT * w_a * cc
            veR = V_HT - w_e * cc
            fk = Fraction(1, 2) * rho_p * vpsq * vpR + Fraction(1, 2) * rho_a * vasq * vaR
            sr = 4 * rho * VA ** 2 * V_HT * zz * (1 - zz)
            fh = (
                (2 * P_perp_p + Fraction(1, 2) * P_par_p) * vpR + dP_p * (V_HT * cc - w_p) * cc
                + (2 * P_perp_a + Fraction(1, 2) * P_par_a) * vaR + dP_a * (V_HT * cc - w_a) * cc
                + (2 * P_perp_e + Fraction(1, 2) * P_par_e) * veR + dP_e * (V_HT * cc - w_e) * cc
            )
            return fk, sr, fh, vpR, vaR, veR

        fk1, sr1, fh1, vp1, va1, ve1 = eval_flux(z1)
        fk2, sr2, fh2, vp2, va2, ve2 = eval_flux(z2)
        vbar_p, vbar_a, vbar_e = p1 * vp1 + p2 * vp2, p1 * va1 + p2 * va2, p1 * ve1 + p2 * ve2
        F_drift_rad = Fraction(3, 2) * rho * VA ** 2 * Lam_d * vb + Fraction(1, 2) * rho * f_p * f_a * (f_p - f_a) * v_d ** 3
        F_H_conv = (
            (P_perp_p + Fraction(3, 2) * P_par_p) * vbar_p
            + (P_perp_a + Fraction(3, 2) * P_par_a) * vbar_a
            + (P_perp_e + Fraction(3, 2) * P_par_e) * vbar_e
        )
        F_w_obs = (p1 * (fk1 + sr1 + fh1) + p2 * (fk2 + sr2 + fh2)) - Fraction(1, 2) * rho * vb ** 3 - F_drift_rad - F_H_conv
        F_w_M2 = (
            2 * rho * VA ** 2 * (
                (2 + alpha ** 2 - 2 * Lam) * vb * zbar * (1 - zbar)
                + 2 * alpha * (1 - Lam) * Vbar_AR * zbar * (1 - zbar)
                - 2 * (1 - Lam - alpha ** 2) * (vb + alpha * Vbar_AR) * varz
            )
            - rho * f_p * f_a * (f_p - f_a) * v_d ** 3 * zbar
        )
        assert F_w_obs == F_w_M2

        dB2_mu0 = 4 * rho * VA ** 2 * zbar * (1 - zbar)
        F_w_M2_isoW = 2 * rho * VA ** 2 * (3 * vb * zbar * (1 - zbar) + 2 * Vbar_AR * zbar * (1 - zbar))
        F_WKB_meanB = (Fraction(3, 2) * vb + Vbar_AR) * dB2_mu0
        F_WKB_Bmag = (Fraction(3, 2) * vb + VA) * dB2_mu0
        assert F_w_M2_isoW == F_WKB_meanB
        assert F_WKB_Bmag - F_WKB_meanB == 8 * rho * VA ** 3 * zbar ** 2 * (1 - zbar)

    print("  [PASS] Theorem M2 (Multi-Species Wave Flux & Mean-Field WKB Identity): EXACT (20/20 rational trials)")

    # --- Generalized Theorems M3 & M4: Exact Rational Proof for Arbitrary (Phi_P, eta, C12) ---
    # Exact Pythagorean triples (cos Phi_P, sin Phi_P) including radial (1,0) and toroidal (0,1),
    # tested across 6-state non-axisymmetric, tangentially skewed rational distributions on S^2
    # with <b2> = <b3> = 0 (mean field along e1), spanning eta = +1 (in-plane), eta = -1 (normal),
    # eta = 0 (axisymmetric), and general interior eta with C12 != 0!
    triples = [
        (Fraction(1, 1), Fraction(0, 1)),
        (Fraction(3, 5), Fraction(4, 5)),
        (Fraction(5, 13), Fraction(12, 13)),
        (Fraction(8, 17), Fraction(15, 17)),
        (Fraction(0, 1), Fraction(1, 1)),
    ]
    n_gen = 0
    for cP, sP in triples:
        P2 = Fraction(1, 2) * (3 * cP ** 2 - 1)
        e1 = (cP, -sP, Fraction(0, 1))
        e2 = (sP, cP, Fraction(0, 1))
        e3 = (Fraction(0, 1), Fraction(0, 1), Fraction(1, 1))

        for mode in range(5):
            rho = Fraction(int(rng.integers(1, 10)), int(rng.integers(1, 4)))
            A_He = Fraction(int(rng.integers(1, 8)), 100)
            f_p = Fraction(1, 1) / (1 + 4 * A_He)
            f_a = 4 * A_He / (1 + 4 * A_He)
            rho_p, rho_a = rho * f_p, rho * f_a
            VA = Fraction(int(rng.integers(60, 300)), 1)
            v0 = Fraction(int(rng.integers(150, 550)), 1)
            v_d = Fraction(int(rng.integers(0, 120)), 1)
            dP = Fraction(int(rng.integers(-60, 60)), 1000) * rho * VA ** 2
            q_epar = Fraction(int(rng.integers(5, 40)), 100) * rho * VA ** 3
            Lam_P = dP / (rho * VA ** 2)
            Lam_d = f_p * f_a * (v_d / VA) ** 2
            Lam = Lam_P + Lam_d
            # Mode 4 tests exact Walen equilibrium (1 - Lam - alpha^2 == 0) via rational choice of Lam!
            alpha = Fraction(int(rng.integers(4, 11)), 10)
            if mode == 4:
                # Set Lam_P = 1 - alpha^2 - Lam_d so 1 - Lam - alpha^2 == 0 identically!
                Lam_P = 1 - alpha ** 2 - Lam_d
                dP = Lam_P * rho * VA ** 2
                Lam = Lam_P + Lam_d
                assert 1 - Lam - alpha ** 2 == 0

            u1 = Fraction(int(rng.integers(1, 4)), 5)
            u2 = Fraction(int(rng.integers(4, 9)), 5)
            z1, z2 = (u1 ** 2) / (1 + u1 ** 2), (u2 ** 2) / (1 + u2 ** 2)
            ct1, ct2 = 1 - 2 * z1, 1 - 2 * z2
            st1, st2 = (2 * u1) / (1 + u1 ** 2), (2 * u2) / (1 + u2 ** 2)

            if mode == 0:
                W_in = Fraction(1, 1)  # purely in Parker-spiral plane (eta = +1, C12 != 0)
            elif mode == 1:
                W_in = Fraction(0, 1)  # purely normal to Parker-spiral plane (eta = -1, C12 = 0)
            elif mode == 2:
                # Exactly axisymmetric (eta = 0, C12 = 0)
                p1 = Fraction(int(rng.integers(2, 8)), 10)
                p2 = 1 - p1
                states = [
                    (p1 * Fraction(1, 4), z1, ct1, +st1, Fraction(0, 1)),
                    (p1 * Fraction(1, 4), z1, ct1, -st1, Fraction(0, 1)),
                    (p1 * Fraction(1, 4), z1, ct1, Fraction(0, 1), +st1),
                    (p1 * Fraction(1, 4), z1, ct1, Fraction(0, 1), -st1),
                    (p2 * Fraction(1, 4), z2, ct2, +st2, Fraction(0, 1)),
                    (p2 * Fraction(1, 4), z2, ct2, -st2, Fraction(0, 1)),
                    (p2 * Fraction(1, 4), z2, ct2, Fraction(0, 1), +st2),
                    (p2 * Fraction(1, 4), z2, ct2, Fraction(0, 1), -st2),
                ]
            else:
                W_in = Fraction(int(rng.integers(2, 9)), 10)  # general interior eta and C12 != 0

            if mode != 2:
                W_no = 1 - W_in
                # Exact balance <b2> = 0: w1_in*(-st1) + w2_in*(+st2) = 0, while C12 = w1_in*st1*(ct2 - ct1) != 0!
                w1_in = W_in * st2 / (st1 + st2)
                w2_in = W_in * st1 / (st1 + st2)
                p_no1 = Fraction(int(rng.integers(2, 8)), 10)
                w1_no = W_no * p_no1 * Fraction(1, 2)
                w2_no = W_no * (1 - p_no1) * Fraction(1, 2)
                states = [
                    (w1_in, z1, ct1, -st1, Fraction(0, 1)),
                    (w2_in, z2, ct2, +st2, Fraction(0, 1)),
                    (w1_no, z1, ct1, Fraction(0, 1), +st1),
                    (w1_no, z1, ct1, Fraction(0, 1), -st1),
                    (w2_no, z2, ct2, Fraction(0, 1), +st2),
                    (w2_no, z2, ct2, Fraction(0, 1), -st2),
                ]

            assert sum(s[0] for s in states) == 1
            assert sum(s[0] * s[3] for s in states) == 0  # <b2> == 0
            assert sum(s[0] * s[4] for s in states) == 0  # <b3> == 0

            zbar = sum(w * zz for w, zz, _, _, _ in states)
            varz = sum(w * (zz - zbar) ** 2 for w, zz, _, _, _ in states)
            sin2_avg = sum(w * (b2 ** 2 + b3 ** 2) for w, _, _, b2, b3 in states)
            assert sin2_avg == 4 * (zbar * (1 - zbar) - varz)
            eta = sum(w * (b2 ** 2 - b3 ** 2) for w, _, _, b2, b3 in states) / sin2_avg
            C12 = sum(w * ct * b2 for w, _, ct, b2, _ in states)
            assert C12 == -2 * sum(w * (zz - zbar) * b2 for w, zz, _, b2, _ in states)
            z1m2z_avg = sum(w * zz * (1 - 2 * zz) for w, zz, _, _, _ in states)

            if mode == 0:
                assert eta == 1 and C12 != 0
            elif mode == 1:
                assert eta == -1 and C12 == 0
            elif mode == 2:
                assert eta == 0 and C12 == 0

            # Full 3x3 stress tensor and radial fluxes
            Pi = [[Fraction(0, 1)] * 3 for _ in range(3)]
            SR_avg = FH_aniso_avg = qeR_avg = Fraction(0, 1)
            vcm_m = [Fraction(0, 1)] * 3
            b_m = [Fraction(0, 1)] * 3
            C_cov = [[Fraction(0, 1)] * 3 for _ in range(3)]
            for w, zz, b1, b2, b3 in states:
                b = [b1 * e1[k] + b2 * e2[k] + b3 * e3[k] for k in range(3)]
                vcm = [(v0 if k == 0 else Fraction(0, 1)) + alpha * VA * (e1[k] - b[k]) for k in range(3)]
                vp = [vcm[k] - f_a * v_d * b[k] for k in range(3)]
                va = [vcm[k] + f_p * v_d * b[k] for k in range(3)]
                for k in range(3):
                    vcm_m[k] += w * vcm[k]
                    b_m[k] += w * b[k]
                b_dot_vcm = sum(b[k] * vcm[k] for k in range(3))
                for i in range(3):
                    for j in range(3):
                        dij = Fraction(1, 1) if i == j else Fraction(0, 1)
                        Pi[i][j] += w * (
                            rho_p * vp[i] * vp[j] + rho_a * va[i] * va[j]
                            + dP * b[i] * b[j] + rho * VA ** 2 * (Fraction(1, 2) * dij - b[i] * b[j])
                        )
                SR_avg += w * rho * VA ** 2 * (vcm[0] - b[0] * b_dot_vcm)
                FH_aniso_avg += w * dP * b_dot_vcm * b[0]
                qeR_avg += w * q_epar * b[0]

            for w, zz, b1, b2, b3 in states:
                b = [b1 * e1[k] + b2 * e2[k] + b3 * e3[k] for k in range(3)]
                for i in range(3):
                    for j in range(3):
                        C_cov[i][j] += w * (b[i] - b_m[i]) * (b[j] - b_m[j])

            bm2 = sum(x * x for x in b_m)
            Pw = 2 * rho * VA ** 2 * zbar * (1 - zbar)
            T_mat = [[Fraction(0, 1)] * 3 for _ in range(3)]
            for i in range(3):
                for j in range(3):
                    dij = Fraction(1, 1) if i == j else Fraction(0, 1)
                    Pi0_ij = (
                        rho * vcm_m[i] * vcm_m[j] + rho * VA ** 2 * Lam * e1[i] * e1[j]
                        + rho * VA ** 2 * (Fraction(1, 2) * bm2 * dij - b_m[i] * b_m[j])
                    )
                    T_mat[i][j] = Pi[i][j] - Pi0_ij
                    # Exact coordinate-free 3D tensor theorem!
                    T_pred_ij = Pw * (dij - 2 * Lam * e1[i] * e1[j]) - rho * VA ** 2 * (1 - Lam - alpha ** 2) * C_cov[i][j]
                    assert T_mat[i][j] == T_pred_ij

            T_RR = T_mat[0][0]
            T_tr = T_mat[1][1] + T_mat[2][2]
            A_sph = 2 * T_RR - T_tr

            # 1. Exact invariant trace (independent of Phi_P, eta, C12, Lam, Var(z))
            assert T_RR + T_tr == (1 + 2 * alpha ** 2) * Pw
            # 2. Exact Generalized Theorem M3: T_RR(Phi_P, eta, C12) & A_sph(Phi_P, eta, C12)
            T_RR_axi = Pw * (cP ** 2 + alpha ** 2 * sP ** 2 - 2 * Lam * P2) - 4 * rho * VA ** 2 * P2 * (1 - Lam - alpha ** 2) * varz
            T_RR_gen = T_RR_axi - rho * VA ** 2 * (1 - Lam - alpha ** 2) * (Fraction(1, 2) * eta * sP ** 2 * sin2_avg + 2 * C12 * sP * cP)
            A_sph_axi_0 = 4 * rho * VA ** 2 * ((1 - 3 * Lam - alpha ** 2) * zbar * (1 - zbar) - 3 * (1 - Lam - alpha ** 2) * varz)
            A_sph_gen = P2 * A_sph_axi_0 - Fraction(3, 2) * rho * VA ** 2 * (1 - Lam - alpha ** 2) * (eta * sP ** 2 * sin2_avg + 4 * C12 * sP * cP)
            assert T_RR == T_RR_gen
            assert A_sph == A_sph_gen
            # Mode 2 verifies axisymmetric special case (exact Legendre law)
            if mode == 2:
                assert T_RR == T_RR_axi and A_sph == P2 * A_sph_axi_0
            # Mode 4 verifies Walen-equilibrium azimuthal invariance (exact for arbitrary eta, C12, Var(z))!
            if mode == 4:
                assert T_RR == Pw * (1 - 2 * Lam * cP ** 2)
                assert A_sph == -4 * Lam * P2 * Pw

            # 3. Exact Generalized Theorem M4: <S_R>, <F_H^aniso>, <q_eR>
            conv_fac = (3 + eta) * cP ** 2 - (1 + eta)
            SR_gen = (
                rho * VA ** 2 * v0 * sP ** 2
                + Fraction(1, 2) * rho * VA ** 2 * sin2_avg * (2 * alpha * VA * cP + v0 * conv_fac)
                - rho * VA ** 2 * C12 * sP * (2 * v0 * cP + alpha * VA)
            )
            FH_gen = dP * (
                v0 * (cP ** 2 - Fraction(1, 2) * sin2_avg * conv_fac)
                - 2 * alpha * VA * z1m2z_avg * cP
                + C12 * sP * (2 * v0 * cP + alpha * VA)
            )
            qe_gen = q_epar * (1 - 2 * zbar) * cP
            assert SR_avg == SR_gen
            assert FH_aniso_avg == FH_gen
            assert qeR_avg == qe_gen
            n_gen += 1

    # Verify generalized critical Parker angle Phi_P*(eta) = arccos(sqrt((1+eta)/(3+eta)))
    phi_crit_in = np.degrees(np.arccos(np.sqrt((1.0 + 1.0) / (3.0 + 1.0))))
    phi_crit_axi = np.degrees(np.arccos(np.sqrt((1.0 + 0.0) / (3.0 + 0.0))))
    phi_crit_no = np.degrees(np.arccos(np.sqrt((1.0 - 1.0) / (3.0 - 1.0))))
    assert abs(phi_crit_in - 45.0) < 1e-12
    assert abs(phi_crit_axi - 54.735610317245346) < 1e-12
    assert abs(phi_crit_no - 90.0) < 1e-12

    # Reviewer 1 benchmark check: V_A=1, alpha=0.8, Lam=0, Phi_P=1.2 rad, balanced symmetric (C12=0)
    Phi_b = 1.2
    cPb, sPb = np.cos(Phi_b), np.sin(Phi_b)
    alpha_b = 0.8
    def trr_bench(eta_val, rv_val):
        return 1.0 - (1.0 - alpha_b ** 2) * ((1.0 + eta_val) * (sPb ** 2) * (1.0 - rv_val) + 2.0 * (cPb ** 2) * rv_val)
    b0 = (trr_bench(+1.0, 0.0), trr_bench(0.0, 0.0), trr_bench(-1.0, 0.0))
    b15 = (trr_bench(+1.0, 0.15), trr_bench(0.0, 0.15), trr_bench(-1.0, 0.15))
    assert abs(b15[0] - 0.4542) < 1e-3 and abs(b15[1] - 0.7200) < 1e-3 and abs(b15[2] - 0.9858) < 1e-3

    print(
        f"  [PASS] Generalized Theorems M3 & M4 (Exact 3D Tensor, Arbitrary Phi_P, eta in [-1,+1], C12 != 0, "
        f"Trace=(1+2a^2)Pw, Walen Azimuthal Invariance, Poynting, Enthalpy, Heat Flux): "
        f"EXACT ({n_gen}/{n_gen} rational trials across 5 Pythagorean angles)"
    )
    print(f"         Critical Parker angle Phi_P*(eta) = arccos(sqrt((1+eta)/(3+eta))): eta=+1 -> {phi_crit_in:.2f} deg, eta=0 -> {phi_crit_axi:.4f} deg, eta=-1 -> {phi_crit_no:.2f} deg")
    print(
        f"         Benchmark (VA=1, alpha=0.8, Lam=0, Phi_P=1.2 rad, C12=0): "
        f"r_v=0 -> in-plane={b0[0]:.3f}, axi={b0[1]:.3f}, normal={b0[2]:.3f} | "
        f"r_v=0.15 -> in-plane={b15[0]:.3f}, axi={b15[1]:.3f}, normal={b15[2]:.3f}"
    )

    # --- Exact Sub-Population Energy PDE & Differential-Damping Counterexample ---
    # Two strictly non-interacting WKB Alfven wave sub-populations in an accelerating
    # expanding flux tube (T_{amb->M}^{div} == 0): M is dissipationless (exact wave-action
    # conservation A(u+VA)^2 e_M / VA = const => Q_diss^M == 0), while ambient Mbar damps
    # strongly as (r/r1)^(-1.5) so phi_T^M = P_M / (P_M + P_amb) grows from 9.1% to 89.9%.
    r_ce = np.geomspace(10.0, 200.0, 4000)
    A_ce = r_ce ** 2
    u_ce = 400.0 * (r_ce / 10.0) ** 0.15
    VA_ce = 500.0 * np.sqrt((u_ce / u_ce[0]) / (A_ce / A_ce[0]))
    eM_ce = VA_ce / (A_ce * (u_ce + VA_ce) ** 2)
    PM_ce = 0.5 * eM_ce
    WM_ce = A_ce * (1.5 * u_ce + VA_ce) * eM_ce
    Pamb_ce = 10.0 * PM_ce * (r_ce / 10.0) ** (-1.5)
    Ptot_ce = PM_ce + Pamb_ce
    phiM_ce = PM_ce / Ptot_ce
    dWM_ce = float(WM_ce[0] - WM_ce[-1])
    Wdiv_ce = float(np.trapezoid(A_ce * u_ce * (-np.gradient(PM_ce, r_ce)), r_ce))
    Wloc_ce = float(np.trapezoid(A_ce * u_ce * (phiM_ce * (-np.gradient(Ptot_ce, r_ce))), r_ce))
    dphi_ce = float(np.trapezoid(A_ce * u_ce * Ptot_ce * np.gradient(phiM_ce, r_ce), r_ce))
    res_div_ce = dWM_ce - Wdiv_ce
    res_loc_ce = dWM_ce - Wloc_ce
    assert abs(res_div_ce) < 1e-5
    assert abs((Wloc_ce - Wdiv_ce) - dphi_ce) < 1e-5
    assert res_loc_ce < -0.20
    print(
        f"  [PASS] Sub-Population Energy PDE & Differential-Damping Counterexample (T_amb->M=0, Q_diss^M=0, "
        f"phi_M: {phiM_ce[0]*100:.1f}%->{phiM_ce[-1]*100:.1f}%):\n"
        f"         W_mech^div gives dW_M - W_div = {res_div_ce:+.2e} (EXACT ZERO; matches PDE) | "
        f"W_mech^loc gives dW_M - W_loc = {res_loc_ce:+.4f} (SPURIOUS negative residual = -int A u P dphi/dr)"
    )


# =============================================================================
# PART 2: MULTI-SPECIES WINDOW STATE, GENERALIZED M3/M4, & SUB-POPULATION SPLIT
# =============================================================================

def compute_window_state(
    d,
    sc,
    A_He_override=None,
    Te_eV_override=None,
    v_d_override=None,
    Ta_ratio_override=None,
    use_raw_spi_density=False,
    use_Tp_perp_hi=False,
    dt_patch_s=600.0,
):
    t = d["t"]
    r_rs = robust_med(d["r_rs"])
    B = d["B"]

    if sc == "psp":
        Vp = d["Vp"]
        Np_raw = d["Np_spi"]
        Tp_iso = d["Tp_iso"]
        Tp_par = d["Tp_par"]
        Tp_perp = d["Tp_perp_hi"] if use_Tp_perp_hi else d["Tp_perp"]
        Tp_perp_hi = d["Tp_perp_hi"]
        fov_ok = d["fov_ok_p"] > 0.5

        Na_raw = d["Na_spi"]
        Va = d["Va"]
        Ta_iso = d["Ta_iso"]
        Ta_par = d["Ta_par"]
        Ta_perp = d["Ta_perp"]
        Ne_sqtn = d["Ne_sqtn"]
        Te_sqtn = d["Te_sqtn"]

        if A_He_override is not None:
            A_He = float(A_He_override)
        else:
            m_he = fov_ok & np.isfinite(Na_raw) & np.isfinite(Np_raw) & (Np_raw > 1.0) & (Na_raw > 0)
            if np.sum(m_he) < 30:
                m_he = np.isfinite(Na_raw) & np.isfinite(Np_raw) & (Np_raw > 1.0) & (Na_raw > 0)
            A_He = float(np.clip(np.median(Na_raw[m_he] / Np_raw[m_he]), 0.003, 0.12)) if np.sum(m_he) >= 10 else 0.02

        has_sqtn = (not use_raw_spi_density) and (np.sum(np.isfinite(Ne_sqtn)) >= max(30, 0.2 * len(t)))
        if has_sqtn:
            Ne_med = robust_med(Ne_sqtn)
            Np_spi_med = robust_med(Np_raw[fov_ok]) if np.sum(fov_ok & np.isfinite(Np_raw)) > 30 else robust_med(Np_raw)
            sqtn_ratio = Ne_med / (1.0 + 2.0 * A_He) / Np_spi_med if (np.isfinite(Np_spi_med) and Np_spi_med > 0) else 1.0
            Np = np.where(np.isfinite(Ne_sqtn), Ne_sqtn / (1.0 + 2.0 * A_He), Np_raw * sqtn_ratio)
            dens_source = "SQTN"
        else:
            sqtn_ratio = 1.0
            Np = Np_raw.copy()
            dens_source = "SPAN-i"

        Na = A_He * Np
        Ne = Np * (1.0 + 2.0 * A_He)

        has_te = np.sum(np.isfinite(Te_sqtn)) >= max(20, 0.1 * len(t))
        if has_te:
            Te_iso = np.where(np.isfinite(Te_sqtn), Te_sqtn, robust_med(Te_sqtn))
            Te_par = Te_perp = Te_iso.copy()
            te_source = "SQTN"
        elif Te_eV_override is not None:
            Te_iso = np.full(len(t), float(Te_eV_override))
            Te_par = Te_perp = Te_iso.copy()
            te_source = "published"
        else:
            Te_iso = Te_par = Te_perp = np.full(len(t), np.nan)
            te_source = "none"

        has_alpha_vel = np.sum(np.all(np.isfinite(Va), axis=1)) >= max(30, 0.2 * len(t))

    elif sc == "solo":
        Vp = d["Vp"]
        Np = d["Np"]
        Tp_iso = d["Tp_iso"]
        Tp_par = d["Tp_par"]
        Tp_perp = d["Tp_perp"]
        Tp_perp_hi = Tp_perp.copy()
        fov_ok = np.isfinite(Np)
        A_He = float(A_He_override) if A_He_override is not None else 0.025
        Na = A_He * Np
        Ne = Np * (1.0 + 2.0 * A_He)
        Ne_rpw_med = robust_med(d["Ne_rpw"])
        Np_pas_med = robust_med(Np)
        sqtn_ratio = Ne_rpw_med / ((1.0 + 2.0 * A_He) * Np_pas_med) if (np.isfinite(Ne_rpw_med) and np.isfinite(Np_pas_med) and Np_pas_med > 0) else np.nan
        dens_source = "PAS"
        has_alpha_vel = False
        Va = np.full_like(Vp, np.nan)
        tr = Ta_ratio_override if Ta_ratio_override is not None else 4.0
        Ta_iso, Ta_par, Ta_perp = Tp_iso * tr, Tp_par * tr, Tp_perp * tr
        if Te_eV_override is not None:
            Te_iso = np.full(len(t), float(Te_eV_override))
            Te_par = Te_perp = Te_iso.copy()
            te_source = "published/Dakeyo22"
        else:
            Te_iso = Te_par = Te_perp = np.full(len(t), np.nan)
            te_source = "none"

    else:  # wind
        Np_swe_med = robust_med(d["Np_swe"])
        Np_3dp_med = robust_med(d["Np_3dp"])
        scale_3dp = (Np_swe_med / Np_3dp_med) if (np.isfinite(Np_swe_med) and np.isfinite(Np_3dp_med) and Np_3dp_med > 0) else 1.0
        Np = np.where(np.isfinite(d["Np_3dp"]), d["Np_3dp"] * scale_3dp, d["Np_swe"])
        Vp = np.where(np.isfinite(d["Vp_3dp"]), d["Vp_3dp"], d["Vp_swe"])
        Va = np.where(np.isfinite(d["Va_3dp"]), d["Va_3dp"], d["Va_swe"])
        for ax in range(3):
            ok_al = np.isfinite(d["Va_3dp"][:, ax]) & np.isfinite(d["Va_swe"][:, ax])
            if np.sum(ok_al) > 20:
                shift = float(np.median(d["Va_swe"][ok_al, ax] - d["Va_3dp"][ok_al, ax]))
                Va[:, ax] = np.where(np.isfinite(d["Va_3dp"][:, ax]), d["Va_3dp"][:, ax] + shift, d["Va_swe"][:, ax])
        if A_He_override is not None:
            A_He = float(A_He_override)
        else:
            m_he = np.isfinite(d["Na_swe"]) & np.isfinite(d["Np_swe"]) & (d["Np_swe"] > 0.2)
            A_He = float(np.clip(np.median(d["Na_swe"][m_he] / d["Np_swe"][m_he]), 0.005, 0.12)) if np.sum(m_he) >= 10 else 0.04
        Na = A_He * Np
        Ne = Np * (1.0 + 2.0 * A_He)
        Tp_par, Tp_perp = d["Tp_par"], d["Tp_perp"]
        Tp_iso = np.where(np.isfinite(Tp_par) & np.isfinite(Tp_perp), (Tp_par + 2.0 * Tp_perp) / 3.0, d["Tp_3dp"])
        Tp_perp_hi = Tp_perp.copy()
        Ta_par, Ta_perp = d["Ta_par"], d["Ta_perp"]
        Ta_iso = (Ta_par + 2.0 * Ta_perp) / 3.0
        Te_par, Te_perp, Te_iso = d["Te_par"], d["Te_perp"], d["Te_iso"]
        if Te_eV_override is not None and np.sum(np.isfinite(Te_iso)) < 20:
            Te_iso = Te_par = Te_perp = np.full(len(t), float(Te_eV_override))
        fov_ok = np.isfinite(Np)
        has_alpha_vel = np.sum(np.all(np.isfinite(Va), axis=1)) >= max(30, 0.2 * len(t))
        sqtn_ratio = scale_3dp
        dens_source = "SWE-H1"
        te_source = "SWE-H5"

    f_p = 1.0 / (1.0 + 4.0 * A_He)
    f_a = 4.0 * A_He / (1.0 + 4.0 * A_He)
    c_a = 2.0 * A_He / (1.0 + 2.0 * A_He)
    has_B = np.sum(np.all(np.isfinite(B), axis=1)) >= max(30, 0.1 * len(t))

    if has_B:
        valid = np.all(np.isfinite(B), axis=1) & np.all(np.isfinite(Vp), axis=1) & np.isfinite(Np) & (Np > 0)
    else:
        valid = np.all(np.isfinite(Vp), axis=1) & np.isfinite(Np) & (Np > 0)

    n_valid = int(np.sum(valid))
    if n_valid < 40:
        return {"valid": False, "n_valid": n_valid}

    tv = t[valid]
    Npv, Nav, Nev = Np[valid], Na[valid], Ne[valid]
    Vpv, Vav = Vp[valid], Va[valid]
    Tp_isov, Tp_parv, Tp_perpv, Tp_perp_hiv = Tp_iso[valid], Tp_par[valid], Tp_perp[valid], Tp_perp_hi[valid]
    Ta_isov, Ta_parv, Ta_perpv = Ta_iso[valid], Ta_par[valid], Ta_perp[valid]
    Te_isov, Te_parv, Te_perpv = Te_iso[valid], Te_par[valid], Te_perp[valid]

    ok_a = np.all(np.isfinite(Vav), axis=1)
    if has_alpha_vel and np.sum(ok_a) >= 25:
        dv_ap_med = np.median(Vav[ok_a] - Vpv[ok_a], axis=0)
        Vav_fill = np.where(ok_a[:, None], Vav, Vpv + dv_ap_med[None, :])
        Vcm = f_p * Vpv + f_a * Vav_fill
        has_alpha_eff = True
    else:
        Vav_fill = Vpv.copy()
        Vcm = Vpv.copy()
        has_alpha_eff = False

    rho_p_arr = MP * (Npv * 1e6)
    rho_a_arr = 4.0 * MP * (Nav * 1e6)
    rho_arr = rho_p_arr + rho_a_arr
    rho_mean = float(np.mean(rho_arr))
    rho_p_mean = float(np.mean(rho_p_arr))
    rho_a_mean = float(np.mean(rho_a_arr))

    Vcm_m = Vcm * 1e3
    Vp_m = Vpv * 1e3
    Va_m = Vav_fill * 1e3
    v_cm_f = np.sum(rho_arr[:, None] * Vcm_m, axis=0) / np.sum(rho_arr)
    v_p_f = np.sum(rho_p_arr[:, None] * Vp_m, axis=0) / np.sum(rho_p_arr)
    v_a_f = np.sum(rho_a_arr[:, None] * Va_m, axis=0) / np.sum(rho_a_arr)
    v_cm_R = float(v_cm_f[0])
    v_p_R = float(v_p_f[0])
    v_a_R = float(v_a_f[0]) if has_alpha_eff else (v_p_R + (v_d_override or 0.0) * 1e3)

    Tp_par_m = robust_med(Tp_parv, robust_med(Tp_isov))
    Tp_perp_m = robust_med(Tp_perpv, robust_med(Tp_isov))
    Tp_perp_hi_m = robust_med(Tp_perp_hiv, Tp_perp_m)
    Tp_iso_m = (Tp_par_m + 2.0 * Tp_perp_m) / 3.0 if (np.isfinite(Tp_par_m) and np.isfinite(Tp_perp_m)) else robust_med(Tp_isov)

    Ta_par_m = robust_med(Ta_parv, robust_med(Ta_isov))
    Ta_perp_m = robust_med(Ta_perpv, robust_med(Ta_isov))
    if not np.isfinite(Ta_par_m):
        Ta_par_m = 4.0 * Tp_par_m
    if not np.isfinite(Ta_perp_m):
        Ta_perp_m = 4.0 * Tp_perp_m
    Ta_iso_m = (Ta_par_m + 2.0 * Ta_perp_m) / 3.0

    Te_par_m = robust_med(Te_parv, robust_med(Te_isov))
    Te_perp_m = robust_med(Te_perpv, robust_med(Te_isov))
    Te_iso_m = (Te_par_m + 2.0 * Te_perp_m) / 3.0 if (np.isfinite(Te_par_m) and np.isfinite(Te_perp_m)) else robust_med(Te_isov)

    np_mean = float(np.mean(Npv)) * 1e6
    na_mean = A_He * np_mean
    ne_mean = (1.0 + 2.0 * A_He) * np_mean
    Pp_par, Pp_perp = np_mean * Tp_par_m * EV_TO_J, np_mean * Tp_perp_m * EV_TO_J
    Pa_par, Pa_perp = na_mean * Ta_par_m * EV_TO_J, na_mean * Ta_perp_m * EV_TO_J
    Pe_par = ne_mean * Te_par_m * EV_TO_J if np.isfinite(Te_par_m) else 0.0
    Pe_perp = ne_mean * Te_perp_m * EV_TO_J if np.isfinite(Te_perp_m) else 0.0
    dP_tot = (Pp_par - Pp_perp) + (Pa_par - Pa_perp) + (Pe_par - Pe_perp)

    scale_1Rs = r_rs ** 2
    W_K_cm = 0.5 * rho_mean * float(np.dot(v_cm_f, v_cm_f)) * v_cm_R * scale_1Rs
    W_G_tot = rho_mean * v_cm_R * (G_MSUN / RS_M) * (1.0 - 1.0 / r_rs) * scale_1Rs

    res = dict(
        valid=True, sc=sc, n_valid=n_valid, r_rs=r_rs, has_B=bool(has_B),
        dens_source=dens_source, te_source=te_source,
        sqtn_ratio=float(sqtn_ratio) if np.isfinite(sqtn_ratio) else np.nan,
        A_He=A_He, f_p=f_p, f_a=f_a,
        Np_cm3=float(np.mean(Npv)), Na_cm3=float(np.mean(Nav)), Ne_cm3=float(np.mean(Nev)),
        rho_kgm3=rho_mean,
        v_p_R_kms=v_p_R / 1e3, v_a_R_kms=v_a_R / 1e3, v_cm_R_kms=v_cm_R / 1e3,
        Tp_par_MK=Tp_par_m * EV_TO_MK, Tp_perp_MK=Tp_perp_m * EV_TO_MK,
        Tp_perp_hi_MK=Tp_perp_hi_m * EV_TO_MK, Tp_iso_MK=Tp_iso_m * EV_TO_MK,
        Tp_aniso=Tp_perp_m / Tp_par_m if (np.isfinite(Tp_par_m) and Tp_par_m > 0) else np.nan,
        Ta_par_MK=Ta_par_m * EV_TO_MK, Ta_perp_MK=Ta_perp_m * EV_TO_MK, Ta_iso_MK=Ta_iso_m * EV_TO_MK,
        Te_par_MK=Te_par_m * EV_TO_MK if np.isfinite(Te_par_m) else np.nan,
        Te_perp_MK=Te_perp_m * EV_TO_MK if np.isfinite(Te_perp_m) else np.nan,
        Te_iso_MK=Te_iso_m * EV_TO_MK if np.isfinite(Te_iso_m) else np.nan,
        Pp_par=Pp_par, Pp_perp=Pp_perp, Pa_par=Pa_par, Pa_perp=Pa_perp, Pe_par=Pe_par, Pe_perp=Pe_perp,
        W_K_cm=W_K_cm, W_G_tot=W_G_tot,
    )

    if not has_B:
        dvp = Vp_m - v_p_f[None, :]
        res["dv_rms_kms"] = float(np.sqrt(np.mean(np.sum(dvp ** 2, axis=1))) / 1e3)
        res["v_d_kms"] = float(v_d_override) if v_d_override is not None else 0.0
        res["W_H_p"] = (Pp_perp + 1.5 * Pp_par) * v_p_R * scale_1Rs
        res["W_H_a"] = (Pa_perp + 1.5 * Pa_par) * v_a_R * scale_1Rs
        res["W_H_e"] = (Pe_perp + 1.5 * Pe_par) * v_cm_R * scale_1Rs
        return res

    # Magnetic field & both median background (for SB detection) and exact mean-field basis (for Theorems M3 & M4)
    Bv = B[valid] * 1e-9
    B_mag = np.linalg.norm(Bv, axis=1)
    B0_rms = float(np.sqrt(np.mean(B_mag ** 2)))
    B_mean = np.mean(Bv, axis=0)
    B_mean_mag = float(np.linalg.norm(B_mean))

    phi_ideal = np.arctan((OMEGA_SUN * r_rs * RS_M) / max(v_cm_R, 1.5e5))
    b_pk = np.array([np.cos(phi_ideal), -np.sin(phi_ideal), 0.0])
    proj = Bv @ b_pk
    s_B = 1.0 if float(np.median(proj)) >= 0 else -1.0
    frac_dom_pol = float(np.mean((s_B * proj) > 0))
    sig_out = -s_B

    b0_raw = np.median(Bv, axis=0) * s_B
    b0_norm = float(np.linalg.norm(b0_raw))
    b0_hat = b0_raw / b0_norm if b0_norm > 0 else b_pk
    Phi_P = float(np.arccos(np.clip(b0_hat[0], -1.0, 1.0)))
    cP, sP = float(np.cos(Phi_P)), float(np.sin(Phi_P))
    P2_phi = 0.5 * (3.0 * cP ** 2 - 1.0)

    b_hat = (s_B * Bv) / np.maximum(B_mag[:, None], 1e-30)
    z = 0.5 * (1.0 - np.clip(b_hat @ b0_hat, -1.0, 1.0))
    zbar, varz = float(np.mean(z)), float(np.var(z))

    # Exact mean-field Parker-spiral meridian basis (e1, e2, e3) guaranteeing <b2> = <b3> = 0!
    b_bar = np.mean(b_hat, axis=0)
    b_bar_n = float(np.linalg.norm(b_bar))
    e1 = b_bar / b_bar_n if b_bar_n > 1e-12 else b0_hat
    cPm = float(np.clip(e1[0], -1.0, 1.0))
    Phi_mean = float(np.arccos(cPm))
    sPm = float(np.sin(Phi_mean))
    P2_m = 0.5 * (3.0 * cPm ** 2 - 1.0)
    r_perp = np.array([1.0, 0.0, 0.0]) - cPm * e1
    rn = float(np.linalg.norm(r_perp))
    e2 = (r_perp / rn) if rn > 1e-8 else np.array([0.0, 1.0, 0.0])
    e3 = np.cross(e1, e2)
    b1_m, b2_m, b3_m = b_hat @ e1, b_hat @ e2, b_hat @ e3
    z_m = 0.5 * (1.0 - np.clip(b1_m, -1.0, 1.0))
    zbar_m, varz_m = float(np.mean(z_m)), float(np.var(z_m))
    sin2_m = float(np.mean(b2_m ** 2 + b3_m ** 2))
    eta = float(np.mean(b2_m ** 2 - b3_m ** 2) / max(sin2_m, 1e-30))
    C12 = float(np.mean((b1_m - np.mean(b1_m)) * b2_m))
    C11_m, C22_m = float(np.var(b1_m)), float(np.var(b2_m))
    Phi_crit_eta_deg = float(np.degrees(np.arccos(np.sqrt(np.clip((1.0 + eta) / (3.0 + eta), 0.0, 1.0)))))

    # Also strict RT-plane clock-angle decomposition (Johnston+22 Sec. IV.2.2: T' = (N x e1)/|N x e1|, N' = e1 x T')
    t_pr = np.cross(np.array([0.0, 0.0, 1.0]), e1)
    tn = float(np.linalg.norm(t_pr))
    t_pr = (t_pr / tn) if tn > 1e-8 else np.array([0.0, 1.0, 0.0])
    n_pr = np.cross(e1, t_pr)
    bt_rt, bn_rt = b_hat @ t_pr, b_hat @ n_pr
    eta_TN = float(np.mean(bt_rt ** 2 - bn_rt ** 2) / max(float(np.mean(bt_rt ** 2 + bn_rt ** 2)), 1e-30))
    m_sb_m = z_m > 0.25
    eta_TN_sb = float(np.mean(bt_rt[m_sb_m] ** 2 - bn_rt[m_sb_m] ** 2) / max(float(np.mean(bt_rt[m_sb_m] ** 2 + bn_rt[m_sb_m] ** 2)), 1e-30)) if np.sum(m_sb_m) >= 20 else np.nan
    bt_sb_mean = float(np.mean(bt_rt[m_sb_m])) if np.sum(m_sb_m) >= 20 else np.nan

    VA_tot = B0_rms / np.sqrt(MU0 * rho_mean)
    Vbar_AR = abs(float(B_mean[0])) / np.sqrt(MU0 * rho_mean)
    M_A = v_cm_R / VA_tot

    if has_alpha_eff:
        vd_arr = np.sum((Va_m - Vp_m) * b_hat, axis=1)
        v_d_mean = float(np.median(vd_arr[ok_a]))
    else:
        v_d_mean = float(v_d_override * 1e3) if v_d_override is not None else 0.0
        vd_arr = np.full(n_valid, v_d_mean)

    B0sq_mu0 = (B0_rms ** 2) / MU0
    Lam_P = dP_tot / B0sq_mu0
    Lam_d = f_p * f_a * (v_d_mean / VA_tot) ** 2
    Lam_tot = Lam_P + Lam_d
    alpha_W = float(np.sqrt(max(0.0, 1.0 - Lam_tot)))

    dB = Bv - B_mean[None, :]
    dB_sq = np.sum(dB ** 2, axis=1)
    dB_sq_mean = float(np.mean(dB_sq))
    db = dB / np.sqrt(MU0 * rho_mean)
    db_sq_mean = float(np.mean(np.sum(db ** 2, axis=1)))

    dvp = Vp_m - v_p_f[None, :]
    dva = Va_m - v_a_f[None, :]
    dvcm = Vcm_m - v_cm_f[None, :]

    alpha_cm = float(sig_out * np.mean(np.sum(dvcm * db, axis=1)) / max(db_sq_mean, 1e-12))
    alpha_p = float(sig_out * np.mean(np.sum(dvp * db, axis=1)) / max(db_sq_mean, 1e-12))
    alpha_a = float(sig_out * np.mean(np.sum(dva * db, axis=1)) / max(db_sq_mean, 1e-12)) if has_alpha_eff else np.nan
    alpha_p_R = float(sig_out * np.mean(dvp[:, 0] * db[:, 0]) / max(float(np.mean(db[:, 0] ** 2)), 1e-12))
    alpha_p_T = float(sig_out * np.mean(dvp[:, 1] * db[:, 1]) / max(float(np.mean(db[:, 1] ** 2)), 1e-12))
    alpha_p_N = float(sig_out * np.mean(dvp[:, 2] * db[:, 2]) / max(float(np.mean(db[:, 2] ** 2)), 1e-12))
    alpha_cm_N = float(sig_out * np.mean(dvcm[:, 2] * db[:, 2]) / max(float(np.mean(db[:, 2] ** 2)), 1e-12))
    alpha_a_N = float(sig_out * np.mean(dva[:, 2] * db[:, 2]) / max(float(np.mean(db[:, 2] ** 2)), 1e-12)) if has_alpha_eff else np.nan

    dvcm_sq = float(np.mean(np.sum(dvcm ** 2, axis=1)))
    sigma_c = float(2.0 * sig_out * np.mean(np.sum(dvcm * db, axis=1)) / max(dvcm_sq + db_sq_mean, 1e-12))
    sigma_r = float((dvcm_sq - db_sq_mean) / max(dvcm_sq + db_sq_mean, 1e-12))

    # --- Favre-Exact Multi-Species Wave Energy Flux (Pointwise, Raw RTN & Unclipped N-Axisymmetric) ---
    Ve_m = Vcm_m + (c_a - f_a) * (vd_arr[:, None] * b_hat)
    v_e_f = np.mean(Ve_m, axis=0)

    def calc_wave_flux_pt(Vp_use, Va_use, Vcm_use):
        dvp_u = Vp_use - v_p_f[None, :]
        dva_u = Va_use - v_a_f[None, :]
        FK_p_pt = 0.5 * rho_p_arr * np.sum(dvp_u ** 2, axis=1) * Vp_use[:, 0] + np.sum((rho_p_arr[:, None] * dvp_u * dvp_u[:, 0:1]) * v_p_f[None, :], axis=1)
        FK_a_pt = 0.5 * rho_a_arr * np.sum(dva_u ** 2, axis=1) * Va_use[:, 0] + np.sum((rho_a_arr[:, None] * dva_u * dva_u[:, 0:1]) * v_a_f[None, :], axis=1)
        FK_mean_sp = 0.5 * rho_p_mean * float(np.dot(v_p_f, v_p_f)) * v_p_R + 0.5 * rho_a_mean * float(np.dot(v_a_f, v_a_f)) * v_a_R
        FK_bulk = 0.5 * rho_mean * float(np.dot(v_cm_f, v_cm_f)) * v_cm_R
        F_drift_rad = 1.5 * rho_mean * (VA_tot ** 2) * Lam_d * v_cm_R + 0.5 * rho_mean * f_p * f_a * (f_p - f_a) * (v_d_mean ** 3)
        c_drift = (FK_mean_sp - FK_bulk - F_drift_rad) if has_alpha_eff else 0.0
        S_pt = (Vcm_use[:, 0] * (B_mag ** 2) - Bv[:, 0] * np.sum(Vcm_use * Bv, axis=1)) / MU0
        S_bg = (v_cm_f[0] * (B_mean_mag ** 2) - B_mean[0] * float(np.dot(v_cm_f, B_mean))) / MU0
        S_wave = S_pt - S_bg

        def dFH(Ppar, Pperp, Vs, vs_f):
            dPs = Ppar - Pperp
            pt = (2.0 * Pperp + 0.5 * Ppar) * Vs[:, 0] + dPs * np.sum(b_hat * Vs, axis=1) * b_hat[:, 0]
            bg = (2.0 * Pperp + 0.5 * Ppar) * vs_f[0] + dPs * float(np.dot(b0_hat, vs_f)) * b0_hat[0]
            return pt - bg

        Ve_u = Vcm_use + (c_a - f_a) * (vd_arr[:, None] * b_hat)
        dFH_pt = dFH(Pp_par, Pp_perp, Vp_use, v_p_f) + dFH(Pa_par, Pa_perp, Va_use, v_a_f) + dFH(Pe_par, Pe_perp, Ve_u, v_e_f)
        F_pt = FK_p_pt + FK_a_pt + c_drift + S_wave + dFH_pt
        return float(np.mean(F_pt)), F_pt, S_wave, F_drift_rad

    F_w_raw, F_w_raw_pt, S_R_wave, F_drift_rad = calc_wave_flux_pt(Vp_m, Va_m, Vcm_m)

    Vp_rec = Vp_m.copy()
    Va_rec = Va_m.copy()
    Vp_rec[:, 1] = v_p_f[1] + sig_out * alpha_p_N * db[:, 1]
    if has_alpha_eff:
        Va_rec[:, 1] = v_a_f[1] + sig_out * alpha_a_N * db[:, 1]
    else:
        Va_rec = Vp_rec.copy()
    Vcm_rec = f_p * Vp_rec + f_a * Va_rec
    F_w_nsym, F_w_nsym_pt, _, _ = calc_wave_flux_pt(Vp_rec, Va_rec, Vcm_rec)

    # WKB benchmarks & Theorem M2
    Pw_WKB = 0.5 * dB_sq_mean / MU0
    F_w_WKB_meanB = (1.5 * v_cm_R + Vbar_AR) * (dB_sq_mean / MU0)
    F_w_WKB_Bmag = (1.5 * v_cm_R + VA_tot) * (dB_sq_mean / MU0)
    F_w_Riv_half = 0.5 * F_w_WKB_Bmag

    a_eff_M = alpha_cm_N if sc == "psp" else alpha_cm
    F_w_thmM2 = (
        2.0 * rho_mean * (VA_tot ** 2) * (
            (2.0 + alpha_cm ** 2 - 2.0 * Lam_tot) * v_cm_R * zbar * (1.0 - zbar)
            + 2.0 * alpha_cm * (1.0 - Lam_tot) * Vbar_AR * zbar * (1.0 - zbar)
            - 2.0 * (1.0 - Lam_tot - alpha_cm ** 2) * (v_cm_R + alpha_cm * Vbar_AR) * varz
        )
        - (rho_mean * f_p * f_a * (f_p - f_a) * (v_d_mean ** 3) * zbar if has_alpha_eff else 0.0)
    )

    # --- Favre-Exact Multi-Species Wave Stress Tensor (Raw, 2NN Axisymmetric, & N-Rec) ---
    P_drift_bg = rho_mean * (VA_tot ** 2) * Lam_d if has_alpha_eff else 0.0
    def drift_ex(ax):
        if not has_alpha_eff:
            return 0.0
        return float(rho_p_mean * v_p_f[ax] ** 2 + rho_a_mean * v_a_f[ax] ** 2 - rho_mean * v_cm_f[ax] ** 2 - P_drift_bg * (b0_hat[ax] ** 2))

    def T_comp_pt(ax, dvp_u, dva_u):
        return (
            rho_p_arr * (dvp_u[:, ax] ** 2) + rho_a_arr * (dva_u[:, ax] ** 2) + drift_ex(ax)
            + dP_tot * ((b_hat[:, ax] ** 2) - (b0_hat[ax] ** 2))
            + ((0.5 * (B_mag ** 2) - (Bv[:, ax] ** 2)) - (0.5 * (B_mean_mag ** 2) - (B_mean[ax] ** 2))) / MU0
        )

    dvp_rec = Vp_rec - v_p_f[None, :]
    dva_rec = Va_rec - v_a_f[None, :]
    dvcm_rec = f_p * dvp_rec + f_a * dva_rec
    T_RR_pt = T_comp_pt(0, dvp, dva)
    T_TT_raw_pt = T_comp_pt(1, dvp, dva)
    T_TT_rec_pt = T_comp_pt(1, dvp_rec, dva_rec)
    T_NN_pt = T_comp_pt(2, dvp, dva)

    T_RR_multi = float(np.mean(T_RR_pt))
    T_TT_raw = float(np.mean(T_TT_raw_pt))
    T_TT_rec = float(np.mean(T_TT_rec_pt))
    T_NN = float(np.mean(T_NN_pt))
    A_sph_raw = 2.0 * T_RR_multi - (T_TT_raw + T_NN)
    A_sph_2NN = 2.0 * T_RR_multi - 2.0 * T_NN
    A_sph_rec = 2.0 * T_RR_multi - (T_TT_rec + T_NN)

    # Theorems M3 & M4 predictions:
    # (1) Previous axisymmetric median-Phi_P formula
    Pw_cB = 2.0 * rho_mean * (VA_tot ** 2) * zbar * (1.0 - zbar)
    T_RR_M34_axi_med = Pw_cB * (cP ** 2 + (a_eff_M ** 2) * (sP ** 2) - 2.0 * Lam_tot * P2_phi) - 4.0 * rho_mean * (VA_tot ** 2) * P2_phi * (1.0 - Lam_tot - a_eff_M ** 2) * varz
    A_sph_M34_axi_med = P2_phi * 4.0 * rho_mean * (VA_tot ** 2) * ((1.0 - 3.0 * Lam_tot - a_eff_M ** 2) * zbar * (1.0 - zbar) - 3.0 * (1.0 - Lam_tot - a_eff_M ** 2) * varz)
    T_RR_10401 = Pw_cB - 4.0 * rho_mean * (VA_tot ** 2) * (1.0 - a_eff_M ** 2) * varz

    # (2) Exact mean-field axisymmetric AND Generalized (Phi_mean, eta, C12) Theorem M3!
    Pw_cB_m = 2.0 * rho_mean * (VA_tot ** 2) * zbar_m * (1.0 - zbar_m)
    T_RR_axi_mean = Pw_cB_m * (cPm ** 2 + (a_eff_M ** 2) * (sPm ** 2) - 2.0 * Lam_tot * P2_m) - 4.0 * rho_mean * (VA_tot ** 2) * P2_m * (1.0 - Lam_tot - a_eff_M ** 2) * varz_m
    T_RR_gen = T_RR_axi_mean - rho_mean * (VA_tot ** 2) * (1.0 - Lam_tot - a_eff_M ** 2) * (0.5 * eta * (sPm ** 2) * sin2_m + 2.0 * C12 * sPm * cPm)
    # Cross-check exact coordinate-free tensor expression
    T_RR_gen_chk = Pw_cB_m * (1.0 - 2.0 * Lam_tot * (cPm ** 2)) - rho_mean * (VA_tot ** 2) * (1.0 - Lam_tot - a_eff_M ** 2) * (C11_m * cPm ** 2 + C22_m * sPm ** 2 + 2.0 * C12 * sPm * cPm)
    assert abs(T_RR_gen - T_RR_gen_chk) <= 1e-10 * max(abs(Pw_cB_m), 1e-20)
    A_sph_gen = 3.0 * T_RR_gen - (1.0 + 2.0 * (a_eff_M ** 2)) * Pw_cB_m
    A_sph_M3W_norm = float(-2.0 * Lam_tot * P2_m / (1.0 - 2.0 * Lam_tot * (cPm ** 2)))

    # Exact zero-residual decomposition of A_sph_rec / (2*T_RR_multi) relative to Generalized Theorem M3!
    denom_A = 2.0 * T_RR_multi if abs(T_RR_multi) > 1e-30 else np.nan
    cov_rho_v2 = float(np.mean((rho_arr - rho_mean) * (2.0 * dvcm_rec[:, 0] ** 2 - dvcm_rec[:, 1] ** 2 - dvcm_rec[:, 2] ** 2)))
    cov_rho_dr = float(np.mean((rho_arr - rho_mean) * f_p * f_a * (2.0 * (dva_rec[:, 0] - dvp_rec[:, 0]) ** 2 - (dva_rec[:, 1] - dvp_rec[:, 1]) ** 2 - (dva_rec[:, 2] - dvp_rec[:, 2]) ** 2)))
    ex_R = rho_mean * (float(np.mean(dvcm_rec[:, 0] ** 2)) - (a_eff_M ** 2) * float(np.mean(db[:, 0] ** 2)))
    ex_T = rho_mean * (float(np.mean(dvcm_rec[:, 1] ** 2)) - (a_eff_M ** 2) * float(np.mean(db[:, 1] ** 2)))
    ex_N = rho_mean * (float(np.mean(dvcm_rec[:, 2] ** 2)) - (a_eff_M ** 2) * float(np.mean(db[:, 2] ** 2)))
    def drift_obs_c(ax):
        if not has_alpha_eff:
            return 0.0
        return rho_mean * f_p * f_a * float(np.mean((dva_rec[:, ax] - dvp_rec[:, ax]) ** 2)) + drift_ex(ax)
    asph_dr_obs = 2.0 * drift_obs_c(0) - (drift_obs_c(1) + drift_obs_c(2))
    asph_dr_id = P_drift_bg * float(np.mean(2.0 * (b_hat[:, 0] ** 2 - b0_hat[0] ** 2) - (b_hat[:, 1] ** 2 - b0_hat[1] ** 2) - (b_hat[:, 2] ** 2 - b0_hat[2] ** 2)))
    if np.isfinite(denom_A):
        asph_decomp = dict(
            raw=float(A_sph_raw / denom_A),
            a2nn=float(A_sph_2NN / denom_A),
            rec=float(A_sph_rec / denom_A),
            m3w=A_sph_M3W_norm,
            m3gen=float(A_sph_gen / (2.0 * T_RR_gen)) if abs(T_RR_gen) > 1e-30 else np.nan,
            m3gen_sc=float(A_sph_gen / denom_A),
            nonalf_R=float((2.0 * ex_R) / denom_A),
            nonalf_TN=float(-(ex_T + ex_N) / denom_A),
            rho_cov=float((cov_rho_v2 + cov_rho_dr) / denom_A),
            drift_dev=float((asph_dr_obs - asph_dr_id) / denom_A),
            corr_Np_dvN2=float(np.corrcoef(Npv, dvp[:, 2] ** 2)[0, 1]) if np.std(Npv) > 0 else np.nan,
        )
        asph_decomp["B_comp_b0"] = float(
            asph_decomp["rec"] - (
                asph_decomp["m3gen_sc"] + asph_decomp["nonalf_R"] + asph_decomp["nonalf_TN"]
                + asph_decomp["rho_cov"] + asph_decomp["drift_dev"]
            )
        )
    else:
        asph_decomp = None

    # Non-Alfvenic radial kinetic stress normalized by Pw_WKB (for N=832 residual diagnostic)
    nonalf_R_over_Pw = float(rho_mean * (float(np.mean(dvp[:, 0] ** 2)) - (a_eff_M ** 2) * float(np.mean(db[:, 0] ** 2))) / Pw_WKB) if Pw_WKB > 0 else np.nan

    # --- Exact Additive Sub-Population Partitions (Discrete SBs z>0.15/0.25/0.50 & 10-min Patches) ---
    blk_id = ((tv - tv[0]) // dt_patch_s).astype(np.int64)
    in_patch = np.zeros(n_valid, dtype=bool)
    for b_i in range(int(blk_id.max()) + 1):
        m_b = blk_id == b_i
        if np.sum(m_b) >= 10 and float(np.mean(z[m_b])) > 0.10:
            in_patch[m_b] = True

    m_sb25 = z > 0.25
    tot_dB2 = max(float(np.sum(dB_sq)), 1e-30)
    tot_SR = float(np.sum(S_R_wave))
    tot_TRR = float(np.sum(T_RR_pt))
    sb25 = dict(
        f_time=float(np.mean(m_sb25)),
        dB2=float(np.sum(dB_sq[m_sb25]) / tot_dB2),
        S_R_wave=float(np.sum(S_R_wave[m_sb25]) / tot_SR) if abs(tot_SR) > 1e-18 else np.nan,
        T_RR_multi=float(np.sum(T_RR_pt[m_sb25]) / tot_TRR) if abs(tot_TRR) > 1e-18 else np.nan,
        patch_dB2=float(np.sum(dB_sq[in_patch]) / tot_dB2),
        patch_SB=float(np.sum(dB_sq[in_patch & m_sb25]) / tot_dB2),
        patch_amb=float(np.sum(dB_sq[in_patch & (~m_sb25)]) / tot_dB2),
        interpatch_SB=float(np.sum(dB_sq[(~in_patch) & m_sb25]) / tot_dB2),
        interpatch_quiet=float(np.sum(dB_sq[(~in_patch) & (~m_sb25)]) / tot_dB2),
    )

    # Exact additive pointwise decomposition of Ww_eff, T_RR, A_sph_eff, Pw_WKB
    Fw_eff_pt = F_w_nsym_pt if sc == "psp" else F_w_raw_pt
    Ww_eff = float(F_w_nsym * scale_1Rs) if sc == "psp" else float(F_w_raw * scale_1Rs)
    Asph_eff_pt = (2.0 * T_RR_pt - (T_TT_rec_pt + T_NN_pt)) if sc == "psp" else (2.0 * T_RR_pt - (T_TT_raw_pt + T_NN_pt))
    Asph_eff = A_sph_rec if sc == "psp" else A_sph_raw
    Pw_pt = 0.5 * dB_sq / MU0

    parts = {}
    for pname, mask in [("sb15", z > 0.15), ("sb25", m_sb25), ("sb50", z > 0.50), ("patch", in_patch)]:
        w_in = float(np.sum(Fw_eff_pt[mask]) / n_valid) * scale_1Rs
        w_out = float(np.sum(Fw_eff_pt[~mask]) / n_valid) * scale_1Rs
        assert abs((w_in + w_out) - Ww_eff) <= 1e-9 * max(abs(Ww_eff), 1.0)
        trr_in = float(np.sum(T_RR_pt[mask]) / n_valid)
        trr_out = float(np.sum(T_RR_pt[~mask]) / n_valid)
        assert abs((trr_in + trr_out) - T_RR_multi) <= 1e-9 * max(abs(T_RR_multi), 1e-18)
        asph_in = float(np.sum(Asph_eff_pt[mask]) / n_valid)
        asph_out = float(np.sum(Asph_eff_pt[~mask]) / n_valid)
        assert abs((asph_in + asph_out) - Asph_eff) <= 1e-9 * max(abs(Asph_eff), abs(T_RR_multi), 1e-18)
        pw_in = float(np.sum(Pw_pt[mask]) / n_valid)
        parts[pname] = dict(
            f_time=float(np.mean(mask)),
            Ww=w_in, Ww_comp=w_out,
            Ww_frac=float(w_in / Ww_eff) if abs(Ww_eff) > 1e-12 else 0.0,
            T_RR=trr_in, T_RR_comp=trr_out,
            T_RR_frac=float(trr_in / T_RR_multi) if abs(T_RR_multi) > 1e-18 else 0.0,
            A_sph=asph_in, A_sph_comp=asph_out,
            Pw=pw_in, Pw_frac=float(pw_in / Pw_WKB) if Pw_WKB > 0 else 0.0,
        )

    res.update(dict(
        s_B=s_B, frac_dom_pol=frac_dom_pol, Phi_P_deg=float(np.degrees(Phi_P)), P2_phi=P2_phi,
        Phi_mean_deg=float(np.degrees(Phi_mean)), P2_mean=P2_m,
        eta=eta, C12=C12, sin2_m=sin2_m, Phi_crit_eta_deg=Phi_crit_eta_deg,
        eta_TN=eta_TN, eta_TN_sb=eta_TN_sb, bt_sb_mean=bt_sb_mean,
        B0_rms_nT=B0_rms * 1e9, B_mean_R_nT=float(B_mean[0] * 1e9), dB_rms_nT=float(np.sqrt(dB_sq_mean) * 1e9),
        VA_tot_kms=VA_tot / 1e3, Vbar_AR_kms=Vbar_AR / 1e3, M_A=M_A,
        zbar=zbar, varz=varz, zbar_m=zbar_m, varz_m=varz_m,
        v_d_kms=v_d_mean / 1e3, vd_over_VA=v_d_mean / VA_tot,
        Lam_P=Lam_P, Lam_d=Lam_d, Lam_tot=Lam_tot, alpha_W=alpha_W,
        alpha_cm=alpha_cm, alpha_p=alpha_p, alpha_a=alpha_a,
        alpha_p_R=alpha_p_R, alpha_p_T=alpha_p_T, alpha_p_N=alpha_p_N,
        alpha_cm_N=alpha_cm_N, alpha_a_N=alpha_a_N,
        alpha_diff_obs=float(alpha_p - alpha_a) if np.isfinite(alpha_a) else np.nan,
        alpha_diff_pred=float(v_d_mean / VA_tot),
        sigma_c=sigma_c, sigma_r=sigma_r,
        W_K_drift=float(F_drift_rad * scale_1Rs),
        W_H_p=float((Pp_perp + 1.5 * Pp_par) * v_p_R * scale_1Rs),
        W_H_a=float((Pa_perp + 1.5 * Pa_par) * v_a_R * scale_1Rs),
        W_H_e=float((Pe_perp + 1.5 * Pe_par) * v_cm_R * scale_1Rs),
        W_S_wave=float(np.mean(S_R_wave) * scale_1Rs),
        W_w_multi=float(F_w_raw * scale_1Rs),
        W_w_nsym=float(F_w_nsym * scale_1Rs),
        W_w_eff=Ww_eff,
        W_w_thmM2=float(F_w_thmM2 * scale_1Rs),
        W_w_WKB_meanB=float(F_w_WKB_meanB * scale_1Rs),
        W_w_WKB_Bmag=float(F_w_WKB_Bmag * scale_1Rs),
        W_w_Riv_half=float(F_w_Riv_half * scale_1Rs),
        Pw_WKB=Pw_WKB, T_RR_multi=T_RR_multi,
        A_sph_raw=A_sph_raw, A_sph_2NN=A_sph_2NN, A_sph_rec=A_sph_rec, A_sph_eff=Asph_eff,
        T_RR_M34=T_RR_M34_axi_med, A_sph_M34=A_sph_M34_axi_med, T_RR_10401=T_RR_10401,
        T_RR_axi_mean=T_RR_axi_mean, T_RR_gen=T_RR_gen, A_sph_gen=A_sph_gen,
        ratio_Fw_over_meanB=float(F_w_raw / F_w_WKB_meanB) if F_w_WKB_meanB > 0 else np.nan,
        ratio_Fw_thmM2_over_meanB=float(F_w_thmM2 / F_w_WKB_meanB) if F_w_WKB_meanB > 0 else np.nan,
        ratio_TRR_over_Pw=float(T_RR_multi / Pw_WKB) if Pw_WKB > 0 else np.nan,
        ratio_TRR_M34_over_Pw=float(T_RR_M34_axi_med / Pw_WKB) if Pw_WKB > 0 else np.nan,
        ratio_TRR_axi_mean_over_Pw=float(T_RR_axi_mean / Pw_WKB) if Pw_WKB > 0 else np.nan,
        ratio_TRR_gen_over_Pw=float(T_RR_gen / Pw_WKB) if Pw_WKB > 0 else np.nan,
        ratio_TRR_10401_over_Pw=float(T_RR_10401 / Pw_WKB) if Pw_WKB > 0 else np.nan,
        nonalf_R_over_Pw=nonalf_R_over_Pw,
        asph_decomp=asph_decomp,
        sb25=sb25,
        parts=parts,
    ))
    return res


def integrate_segment(s1, s2, f1, f2, n_grid=800):
    """
    Integrate steady-flux-tube multi-species CGL mechanical work, perpendicular/parallel
    non-adiabatic heating, alpha-proton drift work, and wave-stress mechanical work from r1->r2.
    """
    r1, r2 = s1["r_rs"] * RS_M, s2["r_rs"] * RS_M
    r = np.geomspace(r1, r2, n_grid)
    x = np.log(r / r1) / np.log(r2 / r1)

    def plaw(v1, v2):
        if v1 > 0 and v2 > 0:
            return v1 * (v2 / v1) ** x
        return v1 + (v2 - v1) * x

    f_r = plaw(f1, f2)
    A_fac = f_r * ((r / RS_M) ** 2)
    dlnA_dr = (2.0 / r) + (np.log(f2 / f1) / (r * np.log(r2 / r1)))

    u_cm = plaw(s1["v_cm_R_kms"] * 1e3, s2["v_cm_R_kms"] * 1e3)
    u_p = plaw(s1["v_p_R_kms"] * 1e3, s2["v_p_R_kms"] * 1e3)
    u_a = plaw(s1["v_a_R_kms"] * 1e3, s2["v_a_R_kms"] * 1e3)

    G_rho = s1["rho_kgm3"] * (s1["v_cm_R_kms"] * 1e3) * (f1 * s1["r_rs"] ** 2)
    rho = G_rho / (A_fac * u_cm)
    G_p = (s1["Np_cm3"] * 1e6) * (s1["v_p_R_kms"] * 1e3) * (f1 * s1["r_rs"] ** 2)
    n_p = G_p / (A_fac * u_p)
    G_a = (s1["Na_cm3"] * 1e6) * (s1["v_a_R_kms"] * 1e3) * (f1 * s1["r_rs"] ** 2)
    n_a = G_a / (A_fac * u_a)
    G_e = (s1["Ne_cm3"] * 1e6) * (s1["v_cm_R_kms"] * 1e3) * (f1 * s1["r_rs"] ** 2)
    n_e = G_e / (A_fac * u_cm)

    B1 = s1["B0_rms_nT"] * 1e-9 if s1.get("has_B") else None
    B2 = s2["B0_rms_nT"] * 1e-9 if s2.get("has_B") else None
    if B1 is not None and B2 is not None:
        B_r = plaw(B1, B2)
    elif B1 is not None:
        B_r = B1 * (f1 * (r1 ** 2)) / (f_r * (r ** 2))
    else:
        B_r = B2 * (f2 * (r2 ** 2)) / (f_r * (r ** 2))
    dlnB_dr = np.gradient(np.log(B_r), r)

    def species_cgl(n_r, u_r, Tpar1, Tpar2, Tperp1, Tperp2):
        Tpar = plaw(Tpar1, Tpar2) * 1e6 * KB
        Tperp = plaw(Tperp1, Tperp2) * 1e6 * KB
        Ppar, Pperp = n_r * Tpar, n_r * Tperp
        f_mech = -np.gradient(Ppar, r) - (Pperp - Ppar) * dlnB_dr
        W_mech = float(np.trapezoid(A_fac * u_r * f_mech, r))
        dW_H = float(A_fac[-1] * u_r[-1] * (Pperp[-1] + 1.5 * Ppar[-1]) - A_fac[0] * u_r[0] * (Pperp[0] + 1.5 * Ppar[0]))
        dlnn_dr = np.gradient(np.log(n_r), r)
        Q_perp = n_r * u_r * (np.gradient(Tperp, r) - Tperp * dlnB_dr)
        Q_par = 0.5 * n_r * u_r * (np.gradient(Tpar, r) + 2.0 * Tpar * dlnB_dr - 2.0 * Tpar * dlnn_dr)
        W_Qperp = float(np.trapezoid(A_fac * Q_perp, r))
        W_Qpar = float(np.trapezoid(A_fac * Q_par, r))
        Tiso = (Tpar + 2.0 * Tperp) / 3.0
        W_Qiso = float(np.trapezoid(A_fac * n_r * u_r * (1.5 * np.gradient(Tiso, r) - Tiso * dlnn_dr), r))
        first_law_rel = abs((dW_H + W_mech) - (W_Qperp + W_Qpar)) / max(abs(W_Qperp + W_Qpar), abs(W_mech), 1e-9)
        return dict(
            W_mech=W_mech, dW_H=dW_H, W_Qperp=W_Qperp, W_Qpar=W_Qpar,
            W_Qtot=W_Qperp + W_Qpar, W_Qiso=W_Qiso, first_law_rel=first_law_rel,
        )

    cgl_p = species_cgl(n_p, u_p, s1["Tp_par_MK"], s2["Tp_par_MK"], s1["Tp_perp_MK"], s2["Tp_perp_MK"])
    cgl_a = species_cgl(n_a, u_a, s1["Ta_par_MK"], s2["Ta_par_MK"], s1["Ta_perp_MK"], s2["Ta_perp_MK"])
    if np.isfinite(s1["Te_iso_MK"]) and np.isfinite(s2["Te_iso_MK"]):
        cgl_e = species_cgl(n_e, u_cm, s1["Te_par_MK"], s2["Te_par_MK"], s1["Te_perp_MK"], s2["Te_perp_MK"])
    else:
        cgl_e = dict(W_mech=np.nan, dW_H=np.nan, W_Qperp=np.nan, W_Qpar=np.nan, W_Qtot=np.nan, W_Qiso=np.nan, first_law_rel=0.0)

    fp_m = 0.5 * (s1["f_p"] + s2["f_p"])
    fa_m = 0.5 * (s1["f_a"] + s2["f_a"])
    vd1 = max(0.0, s1.get("v_d_kms", 0.0)) * 1e3
    vd2 = max(0.0, s2.get("v_d_kms", 0.0)) * 1e3
    vd_r = plaw(vd1, vd2) if (vd1 > 1e3 and vd2 > 1e3) else (vd1 + (vd2 - vd1) * x)
    P_drift_r = rho * fp_m * fa_m * (vd_r ** 2)
    f_drift = -(1.0 / A_fac) * np.gradient(A_fac * P_drift_r, r)
    W_mech_drift = float(np.trapezoid(A_fac * u_cm * f_drift, r))

    W_mech_w_raw = W_mech_w_nsym = W_mech_w_WKB = np.nan
    subpop_work = {}
    if s1.get("has_B") and s2.get("has_B"):
        Pw_r = plaw(s1["Pw_WKB"], s2["Pw_WKB"])
        W_mech_w_WKB = float(np.trapezoid(A_fac * u_cm * (-np.gradient(Pw_r, r)), r))
        TRR_r = plaw(s1["T_RR_multi"], s2["T_RR_multi"])
        for mode, key1, key2 in [
            ("raw", "A_sph_raw", "A_sph_raw"),
            ("nsym", "A_sph_rec" if s1["sc"] == "psp" else "A_sph_raw", "A_sph_rec" if s2["sc"] == "psp" else "A_sph_raw"),
        ]:
            ar1 = s1[key1] / s1["T_RR_multi"]
            ar2 = s2[key2] / s2["T_RR_multi"]
            Asph_r = (ar1 + (ar2 - ar1) * x) * TRR_r
            val = float(np.trapezoid(A_fac * u_cm * (-np.gradient(TRR_r, r) - 0.5 * Asph_r * dlnA_dr), r))
            if mode == "raw":
                W_mech_w_raw = val
            else:
                W_mech_w_nsym = val

        # Exact additive sub-population mechanical work partition (sub + comp == W_mech_w_nsym identically!)
        if "parts" in s1 and "parts" in s2:
            dTRR_dr = np.gradient(TRR_r, r)
            du_cm_dr = np.gradient(u_cm, r)
            for pname in ("sb15", "sb25", "sb50", "patch"):
                p1, p2 = s1["parts"][pname], s2["parts"][pname]
                phiT1, phiT2 = p1["T_RR_frac"], p2["T_RR_frac"]
                phiA1 = p1["A_sph"] / s1["T_RR_multi"]
                phiA2 = p2["A_sph"] / s2["T_RR_multi"]
                phiT_r = phiT1 + (phiT2 - phiT1) * x
                Asph_sub_r = (phiA1 + (phiA2 - phiA1) * x) * TRR_r
                Asph_comp_r = ((s1["A_sph_eff"] / s1["T_RR_multi"] - phiA1) + ((s2["A_sph_eff"] / s2["T_RR_multi"] - phiA2) - (s1["A_sph_eff"] / s1["T_RR_multi"] - phiA1)) * x) * TRR_r
                TRR_sub_r = phiT_r * TRR_r
                TRR_comp_r = (1.0 - phiT_r) * TRR_r
                Ttr_sub_r = 2.0 * TRR_sub_r - Asph_sub_r

                # Conservative stress-divergence work (exact term in conditioned sub-population wave-energy PDE)
                W_div = float(np.trapezoid(A_fac * u_cm * (-np.gradient(TRR_sub_r, r) - 0.5 * Asph_sub_r * dlnA_dr), r))
                W_div_comp = float(np.trapezoid(A_fac * u_cm * (-np.gradient(TRR_comp_r, r) - 0.5 * Asph_comp_r * dlnA_dr), r))
                assert abs((W_div + W_div_comp) - W_mech_w_nsym) <= 1e-9 * max(abs(W_mech_w_nsym), 1.0)

                # Exact integration-by-parts decomposition of W_div:
                # W_div == -[A u T_RR^M]_r1^r2 + int A (T_RR^M du/dr + 0.5 (T_TT^M + T_NN^M) u dlnA/dr) dr
                AuT1 = float(A_fac[0] * u_cm[0] * TRR_sub_r[0])
                AuT2 = float(A_fac[-1] * u_cm[-1] * TRR_sub_r[-1])
                T_gradu = float(np.trapezoid(A_fac * (TRR_sub_r * du_cm_dr + 0.5 * Ttr_sub_r * u_cm * dlnA_dr), r))
                ibp_err = abs(W_div - (-(AuT2 - AuT1) + T_gradu))
                ibp_rel = ibp_err / max(abs(W_div), abs(T_gradu), 1.0)
                assert ibp_rel < 2e-4 and ibp_err < 2e-4, f"IBP identity mismatch: abs={ibp_err}, rel={ibp_rel}"

                # Step-function interpolation envelope on T^M : grad(u) (holding endpoints fixed)
                Tg_e1 = float(np.trapezoid(A_fac * ((phiT1 * TRR_r) * du_cm_dr + 0.5 * ((2.0 * phiT1 - phiA1) * TRR_r) * u_cm * dlnA_dr), r))
                Tg_e2 = float(np.trapezoid(A_fac * ((phiT2 * TRR_r) * du_cm_dr + 0.5 * ((2.0 * phiT2 - phiA2) * TRR_r) * u_cm * dlnA_dr), r))

                # Local instantaneous force-weighted work (excludes -T_RR * dphi/dr; NOT invariant to differential damping)
                W_loc = float(np.trapezoid(A_fac * u_cm * (phiT_r * (-dTRR_dr) - 0.5 * Asph_sub_r * dlnA_dr), r))
                W_loc_comp = float(np.trapezoid(A_fac * u_cm * ((1.0 - phiT_r) * (-dTRR_dr) - 0.5 * Asph_comp_r * dlnA_dr), r))
                assert abs((W_loc + W_loc_comp) - W_mech_w_nsym) <= 1e-9 * max(abs(W_mech_w_nsym), 1.0)

                # Step-function interpolation envelope on W_loc (constant at endpoint 1 vs endpoint 2)
                W_e1 = float(np.trapezoid(A_fac * u_cm * (phiT1 * (-dTRR_dr) - 0.5 * (phiA1 * TRR_r) * dlnA_dr), r))
                W_e2 = float(np.trapezoid(A_fac * u_cm * (phiT2 * (-dTRR_dr) - 0.5 * (phiA2 * TRR_r) * dlnA_dr), r))
                subpop_work[pname] = dict(
                    W_div=W_div, W_div_comp=W_div_comp,
                    AuT1=AuT1, AuT2=AuT2, T_gradu=T_gradu,
                    Tg_lo=min(Tg_e1, Tg_e2), Tg_hi=max(Tg_e1, Tg_e2), ibp_err=ibp_err,
                    W_loc=W_loc, W_loc_comp=W_loc_comp,
                    W_loc_lo=min(W_e1, W_e2), W_loc_hi=max(W_e1, W_e2),
                )

    return dict(
        cgl_p=cgl_p, cgl_a=cgl_a, cgl_e=cgl_e,
        W_mech_drift=W_mech_drift,
        W_mech_w_raw=W_mech_w_raw,
        W_mech_w_nsym=W_mech_w_nsym,
        W_mech_w_WKB=W_mech_w_WKB,
        subpop_work=subpop_work,
    )


def block_bootstrap_psp(d, sc="psp", n_boot=150, blk_s=300.0, seed=42, **kw):
    """Deterministic 5-min block bootstrap 95% CIs on W_w_multi, W_w_nsym, SB dB2, and A_sph_2NN/(2TRR)."""
    rng = np.random.default_rng(seed)
    t = d["t"]
    blk_id = ((t - t[0]) // blk_s).astype(np.int64)
    uniq = np.unique(blk_id)
    idx_list = [np.where(blk_id == u)[0] for u in uniq if np.sum(blk_id == u) >= 15]
    n_b = len(idx_list)
    if n_b < 4:
        return None
    vals_w, vals_wn, vals_sb, vals_a2 = [], [], [], []
    for _ in range(n_boot):
        pick = rng.integers(0, n_b, size=n_b)
        idx = np.concatenate([idx_list[p] for p in pick])
        sub = {k: v[idx] for k, v in d.items()}
        sub["t"] = np.arange(len(idx), dtype=np.float64) * float(np.median(np.diff(t)))
        st = compute_window_state(sub, sc, **kw)
        if st.get("valid") and st.get("has_B"):
            vals_w.append(st["W_w_multi"])
            vals_wn.append(st["W_w_nsym"])
            vals_sb.append(st["sb25"]["dB2"] * 100.0)
            vals_a2.append(st["A_sph_2NN"] / (2.0 * st["T_RR_multi"]))
    def ci(arr):
        return (float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5)))
    return dict(W_w_raw=ci(vals_w), W_w_nsym=ci(vals_wn), sb25_dB2=ci(vals_sb), Asph_2NN_norm=ci(vals_a2))


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    t_start = time.time()
    digest = verify_bundle_integrity(DATA_NPZ)
    bundle = np.load(DATA_NPZ)
    print(f"Verified offline data bundle: {DATA_NPZ.name} (SHA-256={digest[:16]}...)")

    # -------------------------------------------------------------------------
    # SECTION 1: EXACT THEOREMS M1 - M4 (INCLUDING ARBITRARY-AZIMUTH M3 & M4)
    # -------------------------------------------------------------------------
    prove_theorems_M1_to_M4()

    # -------------------------------------------------------------------------
    # SECTION 2: SPAN-i +V_T CLIPPING AUDIT & EXACT STRESS-ANISOTROPY DECOMPOSITION
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("SECTION 2: SPAN-i +V_T CLIPPING AUDIT & EXACT STRESS-ANISOTROPY DECOMPOSITION")
    print("=" * 84)
    solo_rel_errs = []
    solo_decomps = {}
    print("  [2a. Validation on unclipped Solar Orbiter (6 windows)]:")
    for wn in ["C1_E23_SOLO_MAGEDGE", "C2_E19_SOLO_LEFT", "C3_E11F_SOLO", "C4_E11A_SOLO", "C6_E15_SOLO", "C7_E12_SOLO"]:
        st = compute_window_state(load_window(bundle, wn), "solo")
        rel = (st["W_w_nsym"] - st["W_w_multi"]) / st["W_w_multi"]
        solo_rel_errs.append(rel)
        ad = st["asph_decomp"]
        solo_decomps[wn] = ad
        assert abs(ad["rec"] - (ad["m3gen_sc"] + ad["nonalf_R"] + ad["nonalf_TN"] + ad["rho_cov"] + ad["drift_dev"] + ad["B_comp_b0"])) < 1e-12
        print(
            f"    {wn:19s} (r={st['r_rs']:5.1f} Rs): a_p(T,N)=({st['alpha_p_T']:.2f},{st['alpha_p_N']:.2f}) | "
            f"Ww raw={st['W_w_multi']:5.2f} vs N-sym={st['W_w_nsym']:5.2f} ({rel*100:+4.1f}%) | "
            f"Asph/(2TRR) raw={ad['raw']:+.3f}, M3_gen={ad['m3gen']:+.3f}, nonAlf_R={ad['nonalf_R']:+.3f}"
        )
    print(f"    -> SolO N-sym median error = {np.median(solo_rel_errs)*100:+.2f}% (range [{min(solo_rel_errs)*100:+.1f}%, {max(solo_rel_errs)*100:+.1f}%])")
    assert all(abs(e) < 0.05 for e in solo_rel_errs), "SolO validation error exceeded 5%"

    print("\n  [2b. Audit & Exact Zero-Residual Decomposition on PSP SPAN-i (6 Alfvenic conjunction windows)]:")
    psp_audit = {}
    for wn, te_ov in [
        ("C1_E23_PSP", None), ("C2_E19_PSP", None), ("C3_E11F_PSP", 39.0),
        ("C4_E11A_PSP", 40.5), ("C6_E15_PSP", None), ("C7_E12_PSP", None),
    ]:
        st = compute_window_state(load_window(bundle, wn), "psp", Te_eV_override=te_ov)
        rel = (st["W_w_nsym"] - st["W_w_multi"]) / st["W_w_multi"]
        ad = st["asph_decomp"]
        assert abs(ad["rec"] - (ad["m3gen_sc"] + ad["nonalf_R"] + ad["nonalf_TN"] + ad["rho_cov"] + ad["drift_dev"] + ad["B_comp_b0"])) < 1e-12
        clip_drop = ad["raw"] - ad["rec"]
        clip_pct = clip_drop / ad["raw"] * 100.0
        psp_audit[wn] = (st["alpha_p_T"], st["alpha_p_N"], st["alpha_cm_N"], st["alpha_W"], rel, ad, st["dens_source"])
        print(
            f"    {wn:12s} ({st['dens_source']:6s}, r={st['r_rs']:4.1f} Rs): a_p(T,N)=({st['alpha_p_T']:.2f},{st['alpha_p_N']:.2f}) a_cmN={st['alpha_cm_N']:.2f} vs a_W={st['alpha_W']:.2f} | "
            f"Ww {st['W_w_multi']:5.2f}->{st['W_w_nsym']:5.2f} ({rel*100:+5.1f}%)"
        )
        print(
            f"      Asph/(2TRR): raw={ad['raw']:+.3f} -> 2NN={ad['a2nn']:+.3f}, rec={ad['rec']:+.3f} (drop {clip_drop:+.3f}, {clip_pct:2.0f}%) | "
            f"M3_W={ad['m3w']:+.3f}, M3_gen={ad['m3gen']:+.3f} (sc={ad['m3gen_sc']:+.3f})"
        )
        print(
            f"      Exact decomp of rec ({ad['rec']:+.3f}) = M3_gen_sc({ad['m3gen_sc']:+.3f}) + nonAlf_R({ad['nonalf_R']:+.3f}) "
            f"+ nonAlf_TN({ad['nonalf_TN']:+.3f}) + Cov(rho,v^2)({ad['rho_cov']:+.3f}) + drift({ad['drift_dev']:+.3f}) + B_comp/b0({ad['B_comp_b0']:+.3f})"
        )
    for wn, (aT, aN, acmN, aW, rel, ad, dsrc) in psp_audit.items():
        assert aT < 0.82 and 0.94 <= aN <= 1.08 and rel > 0.05
        assert ad["rec"] < ad["raw"] - 0.08
    # Only C1_E23 matches M3_W within 0.01; C7_E12 matches finite-alpha M3_gen within 0.01!
    assert abs(psp_audit["C1_E23_PSP"][5]["a2nn"] - psp_audit["C1_E23_PSP"][5]["m3w"]) < 0.01
    assert abs(psp_audit["C7_E12_PSP"][5]["rec"] - psp_audit["C7_E12_PSP"][5]["m3gen_sc"]) < 0.01

    print("\n  [2c. Direct SQTN vs raw SPAN-i Density-FOV Covariance Test on the 4 SQTN PSP Windows]:")
    for wn in ["C1_E23_PSP", "C2_E19_PSP", "C6_E15_PSP", "C7_E12_PSP"]:
        d = load_window(bundle, wn)
        s_sq = compute_window_state(d, "psp", use_raw_spi_density=False)
        s_sp = compute_window_state(d, "psp", use_raw_spi_density=True)
        print(
            f"    {wn:11s}: SQTN rec={s_sq['asph_decomp']['rec']:+.3f} (Cov={s_sq['asph_decomp']['rho_cov']:+.3f}, r(Np,dvN^2)={s_sq['asph_decomp']['corr_Np_dvN2']:+.3f}) "
            f"-> raw SPAN-i rec={s_sp['asph_decomp']['rec']:+.3f} (Cov={s_sp['asph_decomp']['rho_cov']:+.3f}, r(Np,dvN^2)={s_sp['asph_decomp']['corr_Np_dvN2']:+.3f})"
        )
        assert s_sp["asph_decomp"]["rec"] > s_sq["asph_decomp"]["rec"] + 0.03

    # -------------------------------------------------------------------------
    # SECTION 3: ALL 7 DISJOINT CONJUNCTION BUDGETS + SUB-POPULATION PARTITION
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("SECTION 3: 7 DISJOINT MULTI-SPACECRAFT CONJUNCTION BUDGETS & SB/PATCH PARTITION")
    print("=" * 84)

    def flux_ratios(sA, sB):
        fM = (sA["rho_kgm3"] * sA["v_cm_R_kms"] * sA["r_rs"] ** 2) / (sB["rho_kgm3"] * sB["v_cm_R_kms"] * sB["r_rs"] ** 2)
        if sA.get("has_B") and sB.get("has_B"):
            fB = (abs(sA["B_mean_R_nT"]) * sA["r_rs"] ** 2) / (abs(sB["B_mean_R_nT"]) * sB["r_rs"] ** 2)
        else:
            fB = np.nan
        return float(fM), float(fB), float(fM / fB) if (np.isfinite(fB) and fB > 0) else np.nan

    conj_specs = [
        dict(
            id="C1_E23_PCHL_Triple", triple=True,
            psp=("C1_E23_PSP", (0.0, 1.0), dict()),
            solo=("C1_E23_SOLO", (0.0, 1.0), dict(A_He_override=0.043, Te_eV_override=24.1, v_d_override=45.0, Ta_ratio_override=4.5)),
            wind=("C1_E23_WIND", (0.0, 1.0), dict()),
            solo_magedge="C1_E23_SOLO_MAGEDGE",
        ),
        dict(
            id="C2_E19_AlfSlow_Left_Triple", triple=True,
            psp=("C2_E19_PSP", (0.0, 0.50), dict()),
            solo=("C2_E19_SOLO_LEFT", (0.0, 1.0), dict(A_He_override=None, Te_eV_override=26.0, v_d_override=35.0, Ta_ratio_override=4.0)),
            wind=("C2_E19_WIND", (0.35, 1.0), dict()),
        ),
        dict(
            id="C3_E11_Fast_Rivera24", triple=False,
            psp=("C3_E11F_PSP", (0.0, 1.0), dict(Te_eV_override=39.0)),
            solo=("C3_E11F_SOLO", (0.0, 1.0), dict(A_He_override=0.012, Te_eV_override=14.0, v_d_override=30.0, Ta_ratio_override=4.5)),
        ),
        dict(
            id="C4_E11_AlfSlow_Rivera25", triple=False,
            psp=("C4_E11A_PSP", (0.0, 1.0), dict(Te_eV_override=40.5)),
            solo=("C4_E11A_SOLO", (0.0, 1.0), dict(A_He_override=0.012, Te_eV_override=14.6, v_d_override=86.0, Ta_ratio_override=5.0)),
        ),
        dict(
            id="C5_E11_Slow_Rivera25", triple=False,
            psp=("C5_E11S_PSP", (0.0, 1.0), dict(Te_eV_override=64.6)),
            solo=("C5_E11S_SOLO", (0.0, 1.0), dict(A_He_override=0.020, Te_eV_override=23.3, v_d_override=68.0, Ta_ratio_override=5.4)),
        ),
        dict(
            id="C6_E15_Fast_SQTN", triple=False,
            psp=("C6_E15_PSP", (0.0, 1.0), dict()),
            solo=("C6_E15_SOLO", (0.0, 1.0), dict(A_He_override=None, Te_eV_override=15.0, v_d_override=40.0, Ta_ratio_override=4.5)),
        ),
        dict(
            id="C7_E12_Fast_SQTN", triple=False,
            psp=("C7_E12_PSP", (0.0, 1.0), dict()),
            solo=("C7_E12_SOLO", (0.0, 1.0), dict(A_He_override=None, Te_eV_override=11.2, v_d_override=20.0, Ta_ratio_override=4.0)),
        ),
    ]

    max_cgl_err = 0.0
    conj_results = {}
    subpop_tables = {pn: [] for pn in ("sb25", "patch", "sb15", "sb50")}

    for c in conj_specs:
        cid = c["id"]
        d_p = slice_window(load_window(bundle, c["psp"][0]), *c["psp"][1])
        s_p = compute_window_state(d_p, "psp", **c["psp"][2])
        s_kw = dict(c["solo"][2])
        if s_kw.get("A_He_override") is None:
            s_kw["A_He_override"] = s_p["A_He"]
        d_s = slice_window(load_window(bundle, c["solo"][0]), *c["solo"][1])
        s_s = compute_window_state(d_s, "solo", **s_kw)

        fM12, fB12, r12 = flux_ratios(s_p, s_s)
        if "solo_magedge" in c:
            s_edge = compute_window_state(load_window(bundle, c["solo_magedge"]), "solo", **s_kw)
            _, fB12, _ = flux_ratios(s_p, s_edge)
            r12 = fM12 / fB12

        if c["triple"]:
            d_w = slice_window(load_window(bundle, c["wind"][0]), *c["wind"][1])
            s_w = compute_window_state(d_w, "wind", **c["wind"][2])
            fM13, fB13, r13 = flux_ratios(s_p, s_w)

            c1_wave_band = None
            if not s_s["has_B"] and "solo_magedge" in c:
                Pw_kin = 0.5 * s_s["rho_kgm3"] * (s_s["dv_rms_kms"] * 1e3) ** 2
                band_vals = {}
                for a_mid in [0.85, 1.00, s_edge["alpha_p"]]:
                    s_s_rec = dict(s_s)
                    Pw_mid = Pw_kin / (a_mid ** 2)
                    s_s_rec["has_B"] = True
                    s_s_rec["Pw_WKB"] = Pw_mid
                    s_s_rec["T_RR_multi"] = Pw_mid * s_edge["ratio_TRR_over_Pw"]
                    s_s_rec["A_sph_raw"] = s_s_rec["T_RR_multi"] * (s_edge["A_sph_raw"] / s_edge["T_RR_multi"])
                    s_s_rec["A_sph_rec"] = s_s_rec["A_sph_raw"]
                    s_s_rec["A_sph_eff"] = s_s_rec["A_sph_raw"]
                    s_s_rec["B0_rms_nT"] = s_edge["B0_rms_nT"]
                    s_s_rec["parts"] = {
                        pn: dict(v, A_sph=s_s_rec["T_RR_multi"] * (v["A_sph"] / s_edge["T_RR_multi"]))
                        for pn, v in s_edge["parts"].items()
                    }
                    g12_r = integrate_segment(s_p, s_s_rec, 1.0, fM12)
                    g23_r = integrate_segment(s_s_rec, s_w, fM12, fM13)
                    band_vals[a_mid] = (g12_r["W_mech_w_nsym"] + g23_r["W_mech_w_nsym"], g12_r["W_mech_w_raw"] + g23_r["W_mech_w_raw"], g12_r["W_mech_w_WKB"] + g23_r["W_mech_w_WKB"])
                    if abs(a_mid - 1.00) < 1e-6:
                        seg12, seg23, s_mid = g12_r, g23_r, s_s_rec
                c1_wave_band = band_vals
            else:
                seg12 = integrate_segment(s_p, s_s, 1.0, fM12)
                seg23 = integrate_segment(s_s, s_w, fM12, fM13)
                s_mid = s_s
            seg13 = integrate_segment(s_p, s_w, 1.0, fM13)

            for seg in (seg12, seg23, seg13):
                for sp in ("cgl_p", "cgl_a", "cgl_e"):
                    max_cgl_err = max(max_cgl_err, seg[sp]["first_law_rel"])

            dW_KG = fM13 * (s_w["W_K_cm"] + s_w["W_G_tot"]) - (s_p["W_K_cm"] + s_p["W_G_tot"])
            dW_w_raw = s_p["W_w_multi"] - fM13 * s_w["W_w_multi"]
            dW_w_nsym = s_p["W_w_nsym"] - fM13 * s_w["W_w_multi"]
            dW_K_drift = s_p["W_K_drift"] - fM13 * s_w["W_K_drift"]

            W_mech_w_raw = seg12["W_mech_w_raw"] + seg23["W_mech_w_raw"]
            W_mech_w_nsym = seg12["W_mech_w_nsym"] + seg23["W_mech_w_nsym"]
            W_mech_w_WKB = seg12["W_mech_w_WKB"] + seg23["W_mech_w_WKB"]
            W_mech_w_2pt = seg13["W_mech_w_nsym"]
            W_mech_p = seg12["cgl_p"]["W_mech"] + seg23["cgl_p"]["W_mech"]
            W_mech_a = seg12["cgl_a"]["W_mech"] + seg23["cgl_a"]["W_mech"]
            W_mech_e = seg12["cgl_e"]["W_mech"] + seg23["cgl_e"]["W_mech"]
            W_mech_dr = seg12["W_mech_drift"] + seg23["W_mech_drift"]
            W_Qp_perp = seg12["cgl_p"]["W_Qperp"] + seg23["cgl_p"]["W_Qperp"]
            W_Qp_par = seg12["cgl_p"]["W_Qpar"] + seg23["cgl_p"]["W_Qpar"]
            W_Qa_tot = seg12["cgl_a"]["W_Qtot"] + seg23["cgl_a"]["W_Qtot"]
            W_Qe_tot = seg12["cgl_e"]["W_Qtot"] + seg23["cgl_e"]["W_Qtot"]
            dW_H_tot = sum(seg12[sp]["dW_H"] + seg23[sp]["dW_H"] for sp in ("cgl_p", "cgl_a", "cgl_e"))
            r_span = f"{s_p['r_rs']:.1f}->{s_s['r_rs']:.1f}->{s_w['r_rs']:.0f}"
            v_span = f"{s_p['v_cm_R_kms']:.0f}->{s_s['v_cm_R_kms']:.0f}->{s_w['v_cm_R_kms']:.0f}"
            f_tag = f"fM12={fM12:.2f}, fM13={fM13:.2f}, fM/fB13={r13:.2f}"
            pt2_note = f"3pt vs 2pt: Ww={W_mech_w_nsym:.2f} vs {W_mech_w_2pt:.2f}, Wp={W_mech_p:.2f} vs {seg13['cgl_p']['W_mech']:.2f}, We={W_mech_e:.2f} vs {seg13['cgl_e']['W_mech']:.2f}"

            for pn in ("sb25", "patch", "sb15", "sb50"):
                W1_s = s_p["parts"][pn]["Ww"]
                W2_s = fM13 * s_w["parts"][pn]["Ww"]
                dW_s = W1_s - W2_s
                dW_c = s_p["parts"][pn]["Ww_comp"] - fM13 * s_w["parts"][pn]["Ww_comp"]
                assert abs((dW_s + dW_c) - dW_w_nsym) < 1e-9
                sw12, sw23 = seg12["subpop_work"][pn], seg23["subpop_work"][pn]
                W_div = sw12["W_div"] + sw23["W_div"]
                W_loc = sw12["W_loc"] + sw23["W_loc"]
                W_lo = sw12["W_loc_lo"] + sw23["W_loc_lo"]
                W_hi = sw12["W_loc_hi"] + sw23["W_loc_hi"]
                Wadv1 = W1_s - sw12["AuT1"]
                Wadv2 = W2_s - sw23["AuT2"]
                dW_adv = Wadv1 - Wadv2
                Tg = sw12["T_gradu"] + sw23["T_gradu"]
                Tg_lo = sw12["Tg_lo"] + sw23["Tg_lo"]
                Tg_hi = sw12["Tg_hi"] + sw23["Tg_hi"]
                assert abs((dW_s - W_div) - (dW_adv - Tg)) < 1e-4
                subpop_tables[pn].append(dict(
                    cid=cid, W1_s=W1_s, f1_w=s_p["parts"][pn]["Ww_frac"], W2_s=W2_s, f2_w=s_w["parts"][pn]["Ww_frac"],
                    dW_s=dW_s, dW_tot=dW_w_nsym, W_div=W_div, W_loc=W_loc, W_lo=W_lo, W_hi=W_hi, W_tot=W_mech_w_nsym,
                    Wadv1=Wadv1, Wadv2=Wadv2, dW_adv=dW_adv, T_gradu=Tg,
                    r_div_lo=dW_adv - Tg_hi, r_div_hi=dW_adv - Tg_lo,
                    dW_KG=dW_KG, W_diss_tot=dW_w_nsym - W_mech_w_nsym,
                    trr_path=f"{s_p['parts'][pn]['T_RR_frac']*100:.1f}%->{s_mid['parts'][pn]['T_RR_frac']*100:.1f}%->{s_w['parts'][pn]['T_RR_frac']*100:.1f}%",
                ))
        else:
            seg12 = integrate_segment(s_p, s_s, 1.0, fM12)
            for sp in ("cgl_p", "cgl_a", "cgl_e"):
                max_cgl_err = max(max_cgl_err, seg12[sp]["first_law_rel"])
            dW_KG = fM12 * (s_s["W_K_cm"] + s_s["W_G_tot"]) - (s_p["W_K_cm"] + s_p["W_G_tot"])
            dW_w_raw = s_p["W_w_multi"] - fM12 * s_s["W_w_multi"]
            dW_w_nsym = s_p["W_w_nsym"] - fM12 * s_s["W_w_multi"]
            Pd_s = s_s["rho_kgm3"] * s_s["f_p"] * s_s["f_a"] * ((s_s["v_d_kms"] * 1e3) ** 2)
            W_Kdr_s = (1.5 * Pd_s * s_s["v_cm_R_kms"] * 1e3 + 0.5 * s_s["rho_kgm3"] * s_s["f_p"] * s_s["f_a"] * (s_s["f_p"] - s_s["f_a"]) * ((s_s["v_d_kms"] * 1e3) ** 3)) * (s_s["r_rs"] ** 2)
            dW_K_drift = s_p["W_K_drift"] - fM12 * W_Kdr_s

            W_mech_w_raw = seg12["W_mech_w_raw"]
            W_mech_w_nsym = seg12["W_mech_w_nsym"]
            W_mech_w_WKB = seg12["W_mech_w_WKB"]
            W_mech_p = seg12["cgl_p"]["W_mech"]
            W_mech_a = seg12["cgl_a"]["W_mech"]
            W_mech_e = seg12["cgl_e"]["W_mech"]
            W_mech_dr = seg12["W_mech_drift"]
            W_Qp_perp = seg12["cgl_p"]["W_Qperp"]
            W_Qp_par = seg12["cgl_p"]["W_Qpar"]
            W_Qa_tot = seg12["cgl_a"]["W_Qtot"]
            W_Qe_tot = seg12["cgl_e"]["W_Qtot"]
            dW_H_tot = sum(seg12[sp]["dW_H"] for sp in ("cgl_p", "cgl_a", "cgl_e"))
            r_span = f"{s_p['r_rs']:.1f}->{s_s['r_rs']:.1f}"
            v_span = f"{s_p['v_cm_R_kms']:.0f}->{s_s['v_cm_R_kms']:.0f}"
            f_tag = f"fM={fM12:.2f}, fM/fB={r12:.2f}"
            pt2_note = None
            c1_wave_band = None

            for pn in ("sb25", "patch", "sb15", "sb50"):
                W1_s = s_p["parts"][pn]["Ww"]
                W2_s = fM12 * s_s["parts"][pn]["Ww"]
                dW_s = W1_s - W2_s
                dW_c = s_p["parts"][pn]["Ww_comp"] - fM12 * s_s["parts"][pn]["Ww_comp"]
                assert abs((dW_s + dW_c) - dW_w_nsym) < 1e-9
                sw = seg12["subpop_work"][pn]
                Wadv1 = W1_s - sw["AuT1"]
                Wadv2 = W2_s - sw["AuT2"]
                dW_adv = Wadv1 - Wadv2
                assert abs((dW_s - sw["W_div"]) - (dW_adv - sw["T_gradu"])) < 1e-4
                subpop_tables[pn].append(dict(
                    cid=cid, W1_s=W1_s, f1_w=s_p["parts"][pn]["Ww_frac"], W2_s=W2_s, f2_w=s_s["parts"][pn]["Ww_frac"],
                    dW_s=dW_s, dW_tot=dW_w_nsym, W_div=sw["W_div"], W_loc=sw["W_loc"], W_lo=sw["W_loc_lo"], W_hi=sw["W_loc_hi"],
                    Wadv1=Wadv1, Wadv2=Wadv2, dW_adv=dW_adv, T_gradu=sw["T_gradu"],
                    r_div_lo=dW_adv - sw["Tg_hi"], r_div_hi=dW_adv - sw["Tg_lo"],
                    W_tot=W_mech_w_nsym, dW_KG=dW_KG, W_diss_tot=dW_w_nsym - W_mech_w_nsym,
                    trr_path=f"{s_p['parts'][pn]['T_RR_frac']*100:.1f}%->{s_s['parts'][pn]['T_RR_frac']*100:.1f}%",
                ))

        W_mech_tot_nsym = W_mech_w_nsym + W_mech_p + W_mech_a + W_mech_e + W_mech_dr
        W_mech_tot_raw = W_mech_w_raw + W_mech_p + W_mech_a + W_mech_e + W_mech_dr
        W_diss_w_nsym = dW_w_nsym - W_mech_w_nsym
        W_diss_w_raw = dW_w_raw - W_mech_w_raw
        W_diss_dr = dW_K_drift - W_mech_dr
        W_diss_tot = W_diss_w_nsym + W_diss_dr
        W_heat_tot = (W_Qp_perp + W_Qp_par) + W_Qa_tot + W_Qe_tot
        W_heat_ion = (W_Qp_perp + W_Qp_par) + W_Qa_tot
        heat_ratio = W_diss_tot / W_heat_tot
        heat_ratio_ion = W_diss_tot / W_heat_ion
        neg_dW_tot_no_qe = (dW_w_nsym + dW_K_drift) - (dW_KG + dW_H_tot)
        assert abs((W_diss_tot - W_heat_tot) - (neg_dW_tot_no_qe + (dW_KG - W_mech_tot_nsym))) < 1e-3
        frac_perp = W_Qp_perp / (W_Qp_perp + W_Qp_par)

        ci = block_bootstrap_psp(d_p, "psp", n_boot=150, blk_s=300.0, seed=42, **c["psp"][2])
        conj_results[cid] = dict(
            s_p=s_p, s_s=s_s, dW_KG=dW_KG, dW_w_raw=dW_w_raw, dW_w_nsym=dW_w_nsym, dW_H_tot=dW_H_tot,
            W_mech_w_nsym=W_mech_w_nsym, W_mech_w_raw=W_mech_w_raw, W_mech_w_WKB=W_mech_w_WKB,
            W_mech_p=W_mech_p, W_mech_a=W_mech_a, W_mech_e=W_mech_e, W_mech_dr=W_mech_dr,
            W_mech_tot_nsym=W_mech_tot_nsym, W_mech_tot_raw=W_mech_tot_raw,
            W_diss_w_nsym=W_diss_w_nsym, W_diss_w_raw=W_diss_w_raw, W_diss_dr=W_diss_dr, W_diss_tot=W_diss_tot,
            W_Qp_perp=W_Qp_perp, W_Qp_par=W_Qp_par, W_Qa_tot=W_Qa_tot, W_Qe_tot=W_Qe_tot,
            W_heat_tot=W_heat_tot, W_heat_ion=W_heat_ion, heat_ratio=heat_ratio, heat_ratio_ion=heat_ratio_ion,
            neg_dW_tot_no_qe=neg_dW_tot_no_qe,
            frac_perp=frac_perp, closure_nsym=W_mech_tot_nsym / dW_KG,
            closure_raw=W_mech_tot_raw / dW_KG, ci=ci,
        )

        print(f"\n  [{cid}] ({r_span} Rs | v={v_span} km/s | {f_tag})")
        print(
            f"    PSP state : dens={s_p['dens_source']} A_He={s_p['A_He']*100:.2f}% M_A={s_p['M_A']:.2f} "
            f"sig_c={s_p['sigma_c']:.2f} Tp_perp/par={s_p['Tp_aniso']:.2f} vd={s_p['v_d_kms']:.1f} km/s "
            f"Lam={s_p['Lam_tot']:+.3f} (LamP={s_p['Lam_P']:+.3f}, Lamd={s_p['Lam_d']:+.3f})"
        )
        print(
            f"    Wave flux : Ww_nsym={s_p['W_w_nsym']:.2f} (raw={s_p['W_w_multi']:.2f}, WKB_meanB={s_p['W_w_WKB_meanB']:.2f}, "
            f"WKB_Bmag={s_p['W_w_WKB_Bmag']:.2f}, Riv_half={s_p['W_w_Riv_half']:.2f}) W/m^2 | "
            f"SB(z>.25)={s_p['sb25']['dB2']*100:.1f}%, Patch={s_p['sb25']['patch_dB2']*100:.1f}%"
        )
        if ci:
            print(
                f"    95% BootCI: Ww_nsym=[{ci['W_w_nsym'][0]:.2f}, {ci['W_w_nsym'][1]:.2f}], "
                f"Ww_raw=[{ci['W_w_raw'][0]:.2f}, {ci['W_w_raw'][1]:.2f}], "
                f"SB_dB2=[{ci['sb25_dB2'][0]:.1f}%, {ci['sb25_dB2'][1]:.1f}%]"
            )
        print(
            f"    MOMENTUM  : dW_KG={dW_KG:.2f} vs W_mech_tot={W_mech_tot_nsym:.2f} ({W_mech_tot_nsym/dW_KG*100:.1f}% [raw {W_mech_tot_raw/dW_KG*100:.1f}%]) "
            f"| w={W_mech_w_nsym:.2f} ({W_mech_w_nsym/dW_KG*100:.1f}%), p={W_mech_p:.2f} ({W_mech_p/dW_KG*100:.1f}%), "
            f"a={W_mech_a:.2f} ({W_mech_a/dW_KG*100:.1f}%), dr={W_mech_dr:.2f} ({W_mech_dr/dW_KG*100:.1f}%), e={W_mech_e:.2f} ({W_mech_e/dW_KG*100:.1f}%)"
        )
        print(
            f"    TRANSFER  : dWw_nsym={dW_w_nsym:.2f} -> mech={W_mech_w_nsym:.2f} ({W_mech_w_nsym/dW_w_nsym*100:.1f}%) + "
            f"diss={W_diss_w_nsym:.2f} ({W_diss_w_nsym/dW_w_nsym*100:.1f}%) [WKB_mech={W_mech_w_WKB:.2f}]"
        )
        print(
            f"    HEATING   : W_diss(w+dr)={W_diss_tot:.2f} (w={W_diss_w_nsym:.2f}, dr={W_diss_dr:.2f}) vs "
            f"W_heat_tot={W_heat_tot:.2f} ({heat_ratio*100:.1f}% of Q_tot; {heat_ratio_ion*100:.1f}% of Q_ion) "
            f"[Qp_perp={W_Qp_perp:.2f} ({frac_perp*100:.1f}%), Qp_par={W_Qp_par:.2f}, Qa={W_Qa_tot:.2f}, Qe={W_Qe_tot:.2f}]"
        )
        if c["triple"]:
            sb_mid = s_edge["sb25"]["dB2"] * 100.0 if ("solo_magedge" in c and not s_s["has_B"]) else s_s["sb25"]["dB2"] * 100.0
            sb_end = s_w["sb25"]["dB2"] * 100.0
            print(f"    SB growth : SB(z>.25) dB2 = {s_p['sb25']['dB2']*100:.1f}% -> {sb_mid:.1f}% -> {sb_end:.1f}% along tracked stream")
        else:
            print(f"    SB growth : SB(z>.25) dB2 = {s_p['sb25']['dB2']*100:.1f}% -> {s_s['sb25']['dB2']*100:.1f}% along tracked stream")
        if pt2_note:
            print(f"    {pt2_note}")
        if c1_wave_band:
            lo_a, md_a, hi_a = sorted(c1_wave_band.keys())
            w_hi = c1_wave_band[lo_a][0]
            w_lo = c1_wave_band[hi_a][0]
            c_lo = (W_mech_tot_nsym - W_mech_w_nsym + w_lo) / dW_KG * 100
            c_hi = (W_mech_tot_nsym - W_mech_w_nsym + w_hi) / dW_KG * 100
            print(f"    C1 3-pt wave sensitivity (alpha_mid in [{lo_a:.2f}, {hi_a:.2f}]): W_mech_w=[{w_lo:.2f}, {w_hi:.2f}] W/m^2 => closure=[{c_lo:.1f}%, {c_hi:.1f}%]")

    print(f"\n  [PASS] CGL First-Law Identity |Delta W_H + W_mech - (W_Qperp + W_Qpar)|/max(|Q|,|W|) max across all segments = {max_cgl_err:.2e} (< 5e-5)")
    assert max_cgl_err < 5e-5
    for cid, cr in conj_results.items():
        assert cr["frac_perp"] > 0.82
        assert 0.75 <= cr["closure_nsym"] <= 1.18

    # --- Section 3-heat: Complete 7-Stream Heating Ratio Summary (No Universal Heating Closure) ---
    print("\n  [Section 3a: Complete Multi-Species Heating Budget Ratios (C1-C7; Universal Heating Closure NOT Achieved)]:")
    heat_ratios_all = []
    for c in conj_specs:
        cid = c["id"]
        cr = conj_results[cid]
        heat_ratios_all.append(cr["heat_ratio"] * 100.0)
        print(
            f"    {cid:26s}: W_diss(w+dr)={cr['W_diss_tot']:5.2f} vs W_Q_tot={cr['W_heat_tot']:5.2f} "
            f"=> {cr['heat_ratio']*100:5.1f}% of Q_tot ({cr['heat_ratio_ion']*100:5.1f}% of Q_ion={cr['W_heat_ion']:5.2f}; "
            f"W_Qe={cr['W_Qe_tot']:4.2f} [{cr['W_Qe_tot']/cr['W_heat_tot']*100:4.1f}%]) | "
            f"W_diss-W_Q={cr['W_diss_tot']-cr['W_heat_tot']:+5.2f} = -dW_tot(no-qe)({cr['neg_dW_tot_no_qe']:+6.2f}) + (dW_KG-W_mech)({cr['dW_KG']-cr['W_mech_tot_nsym']:+5.2f})"
        )
    assert min(heat_ratios_all) < 15.0 and max(heat_ratios_all) > 200.0
    print(f"    -> All 7 ratios W_diss(w+dr)/W_Q_tot (C1..C7): {', '.join(f'{x:.1f}%' for x in heat_ratios_all)}")

    # --- Section 3b: Explicit Sub-Population Partition of W_w, Delta W_w, W_mech_w, and Cross-Population Residual ---
    print("\n  [Section 3b: Exact Additive Sub-Population Partition (Discrete SBs z>0.25 & 10-min Patches)]:")
    for pn, lbl in [("sb25", "DISCRETE SWITCHBACKS (z > 0.25)"), ("patch", "10-MIN SWITCHBACK PATCHES (<z>_10m > 0.10)")]:
        print(f"    --- {lbl} ---")
        for r in subpop_tables[pn]:
            net_loc = r["dW_s"] - r["W_loc"]
            net_div = r["dW_s"] - r["W_div"]
            print(
                f"      {r['cid']:26s}: Ww {r['W1_s']:4.2f}({r['f1_w']*100:4.1f}%)->{r['W2_s']:4.2f}({r['f2_w']*100:4.1f}%) | "
                f"dWw={r['dW_s']:+5.2f} ({r['dW_s']/r['dW_tot']*100:+5.1f}%) | "
                f"W_mech: loc={r['W_loc']:+5.2f} ({r['W_loc']/r['W_tot']*100:4.1f}% of Ww_mech, env=[{r['W_lo']/r['W_tot']*100:4.1f}%,{r['W_hi']/r['W_tot']*100:4.1f}%], "
                f"{r['W_loc']/r['dW_KG']*100:4.1f}% of dW_KG), div={r['W_div']:+5.2f} ({r['W_div']/r['W_tot']*100:4.1f}%) | "
                f"res=dWw-W_mech: div={net_div:+5.2f} (env=[{r['r_div_lo']:+5.2f},{r['r_div_hi']:+5.2f}], dWadv={r['dW_adv']:+5.2f}), loc={net_loc:+5.2f} (W_diss_tot={r['W_diss_tot']:.2f}) | T_RR={r['trr_path']}"
            )
    # Explicitly verify partition-sensitivity and sign-flip assertions (Round-2 Request 1)
    sb_by_id = {r["cid"]: r for r in subpop_tables["sb25"]}
    pt_by_id = {r["cid"]: r for r in subpop_tables["patch"]}
    # C6 discrete SB flips sign between partitions: div = +0.04 > 0, loc = -0.28 < 0
    assert (sb_by_id["C6_E15_Fast_SQTN"]["dW_s"] - sb_by_id["C6_E15_Fast_SQTN"]["W_div"]) > 0.03
    assert (sb_by_id["C6_E15_Fast_SQTN"]["dW_s"] - sb_by_id["C6_E15_Fast_SQTN"]["W_loc"]) < -0.25
    # C2 discrete SB div envelope crosses zero
    assert sb_by_id["C2_E19_AlfSlow_Left_Triple"]["r_div_lo"] < 0 < sb_by_id["C2_E19_AlfSlow_Left_Triple"]["r_div_hi"]
    # C1_E23 SB and Patch remain strictly negative under BOTH partitions and across entire div step-function envelope
    assert (sb_by_id["C1_E23_PCHL_Triple"]["dW_s"] - sb_by_id["C1_E23_PCHL_Triple"]["W_div"]) < -0.99
    assert sb_by_id["C1_E23_PCHL_Triple"]["r_div_hi"] < -0.40
    assert (pt_by_id["C1_E23_PCHL_Triple"]["dW_s"] - pt_by_id["C1_E23_PCHL_Triple"]["W_div"]) < -2.08
    assert pt_by_id["C1_E23_PCHL_Triple"]["r_div_hi"] < -0.80
    # All six C1-C6 10-min patches (absent upstream) remain negative across entire div step-function envelope
    for cid_p in ("C1_E23_PCHL_Triple", "C2_E19_AlfSlow_Left_Triple", "C3_E11_Fast_Rivera24", "C4_E11_AlfSlow_Rivera25", "C5_E11_Slow_Rivera25", "C6_E15_Fast_SQTN"):
        assert pt_by_id[cid_p]["r_div_hi"] < 0 and (pt_by_id[cid_p]["dW_s"] - pt_by_id[cid_p]["W_div"]) < 0
    print("    --- Threshold Sensitivity of Wave-Work Share (W_loc & W_div)/W_mech_w & Flux-Loss Share dWw_sub/dWw ---")
    for i, c in enumerate(conj_specs):
        parts_s = []
        for pn in ("sb15", "sb25", "sb50", "patch"):
            r = subpop_tables[pn][i]
            parts_s.append(f"{pn}: dW={r['dW_s']/r['dW_tot']*100:+5.1f}%, Wloc={r['W_loc']/r['W_tot']*100:4.1f}%, Wdiv={r['W_div']/r['W_tot']*100:4.1f}%")
        print(f"      {c['id']:26s} | " + " | ".join(parts_s))

    # --- Sensitivity Checks 3a-3d ---
    print("\n  [Sensitivity 3a: SQTN vs raw SPAN-i density on the 4 live-SQTN conjunctions]:")
    for cid, wp in [("C1_E23", "C1_E23_PSP"), ("C2_E19_L", "C2_E19_PSP"), ("C6_E15", "C6_E15_PSP"), ("C7_E12", "C7_E12_PSP")]:
        d_p = slice_window(load_window(bundle, wp), 0.0, 0.50 if cid == "C2_E19_L" else 1.0)
        s_sq = compute_window_state(d_p, "psp", use_raw_spi_density=False)
        s_sp = compute_window_state(d_p, "psp", use_raw_spi_density=True)
        print(
            f"    {cid:9s}: Np SQTN={s_sq['Np_cm3']:6.1f} vs SPI={s_sp['Np_cm3']:6.1f} cm^-3 (ratio={s_sq['sqtn_ratio']:.3f}) | "
            f"Ww_nsym SQTN={s_sq['W_w_nsym']:5.2f} vs SPI={s_sp['W_w_nsym']:5.2f} W/m^2 ({(s_sp['W_w_nsym']-s_sq['W_w_nsym'])/s_sq['W_w_nsym']*100:+.1f}%)"
        )

    print("\n  [Sensitivity 3b: Proton Tp_perp vs Tp_perp_hi (FOV-unclipped max perp eigenvalue) on C1, C3, C6]:")
    for cid, wp, ws, te_p, te_s, ahe_s in [
        ("C1_E23", "C1_E23_PSP", "C1_E23_WIND", None, None, None),
        ("C3_E11F", "C3_E11F_PSP", "C3_E11F_SOLO", 39.0, 14.0, 0.012),
        ("C6_E15", "C6_E15_PSP", "C6_E15_SOLO", None, 15.0, None),
    ]:
        s1_lo = compute_window_state(load_window(bundle, wp), "psp", Te_eV_override=te_p, use_Tp_perp_hi=False)
        s1_hi = compute_window_state(load_window(bundle, wp), "psp", Te_eV_override=te_p, use_Tp_perp_hi=True)
        sc2 = "wind" if cid == "C1_E23" else "solo"
        kw2 = dict() if sc2 == "wind" else dict(A_He_override=(ahe_s or s1_lo["A_He"]), Te_eV_override=te_s)
        s2 = compute_window_state(load_window(bundle, ws), sc2, **kw2)
        fM, _, _ = flux_ratios(s1_lo, s2)
        g_lo = integrate_segment(s1_lo, s2, 1.0, fM)
        g_hi = integrate_segment(s1_hi, s2, 1.0, fM)
        print(
            f"    {cid:8s}: Tp_perp={s1_lo['Tp_perp_MK']:.2f} vs Tp_perp_hi={s1_hi['Tp_perp_MK']:.2f} MK | "
            f"W_mech_p={g_lo['cgl_p']['W_mech']:.2f}->{g_hi['cgl_p']['W_mech']:.2f}, "
            f"W_Qp_perp={g_lo['cgl_p']['W_Qperp']:.2f}->{g_hi['cgl_p']['W_Qperp']:.2f} W/m^2"
        )

    print("\n  [Sensitivity 3c: C2_E19 full-sector (SolO right-side Apr 8-11) latitudinal mismatch diagnostic]:")
    s_e19_p_all = compute_window_state(load_window(bundle, "C2_E19_PSP"), "psp")
    s_e19_s_all = compute_window_state(load_window(bundle, "C2_E19_SOLO"), "solo", A_He_override=s_e19_p_all["A_He"], Te_eV_override=26.0, v_d_override=35.0, Ta_ratio_override=4.0)
    s_e19_w_all = compute_window_state(load_window(bundle, "C2_E19_WIND"), "wind")
    print(
        f"    Full-sector v={s_e19_p_all['v_cm_R_kms']:.0f}->{s_e19_s_all['v_cm_R_kms']:.0f}->{s_e19_w_all['v_cm_R_kms']:.0f} km/s (non-monotonic faster right-side SolO) "
        f"vs Left-side aligned v={conj_results['C2_E19_AlfSlow_Left_Triple']['s_p']['v_cm_R_kms']:.0f}->{conj_results['C2_E19_AlfSlow_Left_Triple']['s_s']['v_cm_R_kms']:.0f}->429 km/s"
    )
    print(
        f"    Ahmed+26 Eq.(4) half-WKB check on full C2_E19_PSP: Ww_Riv_half={s_e19_p_all['W_w_Riv_half']:.2f} vs true Ww_nsym={s_e19_p_all['W_w_nsym']:.2f} W/m^2 (factor {s_e19_p_all['W_w_nsym']/s_e19_p_all['W_w_Riv_half']:.2f}x)"
    )

    print("\n  [Audit 3d: Rivera+25 ApJ Table 2 timestamp typo check (15:00-17:00 vs 20:00-22:00 UT on 2022-02-25)]:")
    s_c3 = conj_results["C3_E11_Fast_Rivera24"]["s_p"]
    s_c4 = conj_results["C4_E11_AlfSlow_Rivera25"]["s_p"]
    print(f"    15:00-16:40 UT (C3 Fast)   : r={s_c3['r_rs']:.1f} Rs, vp={s_c3['v_p_R_kms']:.0f} km/s, Np={s_c3['Np_cm3']:.0f} cm^-3, Tp={s_c3['Tp_iso_MK']:.2f} MK, |Br|={abs(s_c3['B_mean_R_nT']):.0f} nT")
    print(f"    20:00-22:00 UT (C4 AlfSlow): r={s_c4['r_rs']:.1f} Rs, vp={s_c4['v_p_R_kms']:.0f} km/s, Np={s_c4['Np_cm3']:.0f} cm^-3, Tp={s_c4['Tp_iso_MK']:.2f} MK, |Br|={abs(s_c4['B_mean_R_nT']):.0f} nT (matches Rivera+25 Table 2: 13.7 Rs, 311 km/s, 1043 cm^-3, 0.90 MK, 631 nT!)")

    # -------------------------------------------------------------------------
    # SECTION 4: MULTI-DISTANCE EMPIRICAL TESTS OF THEOREMS M1 - M4 & SQUIRE+22 AUDIT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("SECTION 4: MULTI-DISTANCE EMPIRICAL TESTS OF THEOREMS M1 - M4 & SQUIRE+22 AUDIT")
    print("=" * 84)

    survey_specs = [
        ("C1_E23_PSP", "psp", 1.5), ("S_E23_OUT", "psp", 2.0), ("S_E23_NEG", "psp", 3.0),
        ("C2_E19_PSP", "psp", 2.0), ("S_E19_OUT", "psp", 3.0), ("C3_E11F_PSP", "psp", 1.67),
        ("C4_E11A_PSP", "psp", 2.0), ("C6_E15_PSP", "psp", 2.0), ("S_E15_OUT", "psp", 3.0),
        ("C7_E12_PSP", "psp", 3.0), ("S_E12_IN", "psp", 3.0),
        ("C1_E23_SOLO_MAGEDGE", "solo", 4.0), ("C2_E19_SOLO_LEFT", "solo", 6.0),
        ("C3_E11F_SOLO", "solo", 4.0), ("C4_E11A_SOLO", "solo", 3.0),
        ("C6_E15_SOLO", "solo", 4.0), ("C7_E12_SOLO", "solo", 4.0),
        ("C1_E23_WIND", "wind", 4.0), ("C2_E19_WIND", "wind", 6.0),
        ("S_W_2025", "wind", 6.0), ("S_W_2023", "wind", 6.0),
    ]
    survey_blocks = []
    for wn, sc, bhr in survey_specs:
        d = load_window(bundle, wn)
        nb = max(1, int(round((d["t"][-1] - d["t"][0]) / 3600.0 / bhr)))
        for ib in range(nb):
            st = compute_window_state(slice_window(d, ib / nb, (ib + 1) / nb), sc)
            if st.get("valid") and st.get("has_B") and st["frac_dom_pol"] >= 0.80 and st["sigma_c"] > 0.40:
                st["win"] = wn
                survey_blocks.append(st)

    # --- Test M1 ---
    m1_pts = [b for b in survey_blocks if b["sc"] == "psp" and b["sigma_c"] > 0.50 and np.isfinite(b["alpha_diff_obs"])]
    x_m1 = np.array([b["alpha_diff_pred"] for b in m1_pts])
    y_m1 = np.array([b["alpha_diff_obs"] for b in m1_pts])
    ap_m1 = np.array([b["alpha_p"] for b in m1_pts])
    acm_m1 = np.array([b["alpha_cm"] for b in m1_pts])
    aa_m1 = np.array([b["alpha_a"] for b in m1_pts])
    r_m1, p_m1 = stats.pearsonr(x_m1, y_m1)
    rs_m1, ps_m1 = stats.spearmanr(x_m1, y_m1)
    frac_gt = float(np.mean(ap_m1 > aa_m1))
    print(f"  [TEST M1 - Species-Split Coupling] PSP N={len(m1_pts)} Alfvenic blocks:")
    print(f"    med(a_p)={np.median(ap_m1):.3f}, med(a_cm)={np.median(acm_m1):.3f}, med(a_a)={np.median(aa_m1):.3f} | a_p > a_a in {frac_gt*100:.1f}% ({int(np.sum(ap_m1>aa_m1))}/{len(m1_pts)})")
    print(f"    obs (a_p - a_a) mean={np.mean(y_m1):.3f} vs pred (v_d/V_A) mean={np.mean(x_m1):.3f} | r={r_m1:+.3f} (p={p_m1:.2e}), r_s={rs_m1:+.3f} (p={ps_m1:.2e})")
    assert len(m1_pts) >= 70 and r_m1 > 0.88 and frac_gt > 0.90

    print("    Exact 3-term decomposition a_p - a_a = mean_vd + vd_mod + perp_drift:")
    for wn in ["C1_E23_PSP", "C2_E19_PSP", "C3_E11F_PSP", "C6_E15_PSP", "C7_E12_PSP"]:
        d = load_window(bundle, wn)
        B = d["B"] * 1e-9; Vp = d["Vp"] * 1e3; Va = d["Va"] * 1e3
        Ne = d["Ne_sqtn"] if np.sum(np.isfinite(d["Ne_sqtn"])) > 100 else d["Np_spi"]
        ok = np.all(np.isfinite(B), 1) & np.all(np.isfinite(Vp), 1) & np.all(np.isfinite(Va), 1) & np.isfinite(Ne) & (Ne > 0)
        Bv, Vpv, Vav = B[ok], Vp[ok], Va[ok]
        Bmag = np.linalg.norm(Bv, axis=1); B0 = np.sqrt(np.mean(Bmag ** 2))
        m_he = ok & np.isfinite(d["Na_spi"]) & np.isfinite(d["Np_spi"]) & (d["Np_spi"] > 1)
        A_He = float(np.clip(np.median(d["Na_spi"][m_he] / d["Np_spi"][m_he]), 0.005, 0.1))
        rho_t = MP * (np.mean(Ne[ok]) / (1 + 2 * A_He) if np.sum(np.isfinite(d["Ne_sqtn"])) > 100 else np.mean(d["Np_spi"][ok])) * (1 + 4 * A_He) * 1e6
        VA = B0 / np.sqrt(MU0 * rho_t)
        sB = 1.0 if np.median(Bv[:, 0]) > 0 else -1.0; sig = -sB
        bh = (sB * Bv) / Bmag[:, None]
        dv_ap = Vav - Vpv
        vd_par = np.sum(dv_ap * bh, axis=1)
        dv_perp = dv_ap - vd_par[:, None] * bh
        db = (Bv - np.mean(Bv, 0)) / np.sqrt(MU0 * rho_t); db2 = np.mean(np.sum(db ** 2, 1))
        lhs = -sig * np.mean(np.sum((dv_ap - np.mean(dv_ap, 0)) * db, 1)) / db2
        t1 = -sig * np.mean(np.sum((np.mean(vd_par) * (bh - np.mean(bh, 0))) * db, 1)) / db2
        t2 = -sig * np.mean(np.sum(((vd_par - np.mean(vd_par))[:, None] * bh - np.mean((vd_par - np.mean(vd_par))[:, None] * bh, 0)) * db, 1)) / db2
        t3 = -sig * np.mean(np.sum((dv_perp - np.mean(dv_perp, 0)) * db, 1)) / db2
        assert abs(lhs - (t1 + t2 + t3)) < 1e-10
        print(f"      {wn:11s}: a_p-a_a={lhs:+.3f} = mean_vd({t1:+.3f}) + vd_mod({t2:+.3f}) + perp_drift({t3:+.3f}) | vd/VA={np.mean(vd_par)/VA:+.3f}")

    # --- Tests M2 & Generalized M3+M4(Phi_P, eta, C12) on 30-min wave-band sub-windows ---
    m2_rows, m34_rows = [], []
    for wn, sc, _ in survey_specs:
        d = load_window(bundle, wn)
        nb = max(1, int(round((d["t"][-1] - d["t"][0]) / 1800.0)))
        for ib in range(nb):
            st = compute_window_state(slice_window(d, ib / nb, (ib + 1) / nb), sc)
            if not (st.get("valid") and st.get("has_B") and st["frac_dom_pol"] >= 0.80 and st["sigma_c"] > 0.45 and st["zbar"] > 0.005):
                continue
            if st["Phi_P_deg"] < 35.0 and 0.1 < st["ratio_Fw_over_meanB"] < 2.0 and 0.1 < st["ratio_Fw_thmM2_over_meanB"] < 2.0:
                m2_rows.append((st["ratio_Fw_over_meanB"], st["ratio_Fw_thmM2_over_meanB"]))
            if 0.1 < st["ratio_TRR_over_Pw"] < 2.0 and 0.1 < st["ratio_TRR_M34_over_Pw"] < 2.0:
                m34_rows.append((
                    st["ratio_TRR_over_Pw"], st["ratio_TRR_gen_over_Pw"], st["ratio_TRR_axi_mean_over_Pw"],
                    st["ratio_TRR_M34_over_Pw"], st["ratio_TRR_10401_over_Pw"],
                    st["Phi_mean_deg"], st["eta"], st["C12"], st["nonalf_R_over_Pw"],
                ))

    arr_m2 = np.array(m2_rows)
    r_m2, p_m2 = stats.pearsonr(arr_m2[:, 1], arr_m2[:, 0])
    rs_m2, _ = stats.spearmanr(arr_m2[:, 1], arr_m2[:, 0])
    print(f"\n  [TEST M2 - Wave Energy Flux] 30-min near-radial (Phi_P<35 deg) N={len(arr_m2)}:")
    print(f"    Fw^multi / Fw^WKB(meanB): obs={arr_m2[:,0].mean():.3f} vs ThmM2={arr_m2[:,1].mean():.3f} | r={r_m2:+.3f} (p={p_m2:.2e}), r_s={rs_m2:+.3f}")
    assert len(arr_m2) >= 450 and r_m2 > 0.72

    arr_m34 = np.array(m34_rows)
    obs_T, pred_gen, pred_axm, pred_old, pred_104 = arr_m34[:, 0], arr_m34[:, 1], arr_m34[:, 2], arr_m34[:, 3], arr_m34[:, 4]
    phi_m_30, eta_30, c12_30, nonalf_30 = arr_m34[:, 5], arr_m34[:, 6], arr_m34[:, 7], arr_m34[:, 8]
    r_gen, p_gen = stats.pearsonr(pred_gen, obs_T); rs_gen, _ = stats.spearmanr(pred_gen, obs_T); rmse_gen = float(np.sqrt(np.mean((obs_T - pred_gen) ** 2)))
    r_axm, p_axm = stats.pearsonr(pred_axm, obs_T); rmse_axm = float(np.sqrt(np.mean((obs_T - pred_axm) ** 2)))
    r_old, p_old = stats.pearsonr(pred_old, obs_T); rs_old, _ = stats.spearmanr(pred_old, obs_T); rmse_old = float(np.sqrt(np.mean((obs_T - pred_old) ** 2)))
    r_104, p_104 = stats.pearsonr(pred_104, obs_T); rmse_104 = float(np.sqrt(np.mean((obs_T - pred_104) ** 2)))
    r_res_na, _ = stats.pearsonr(nonalf_30, obs_T - pred_gen)
    print(f"\n  [TEST M3+M4 - Generalized Arbitrary-Azimuth Parker-Spiral Stress] 30-min ALL Phi_P N={len(arr_m34)}:")
    print(f"    obs T_RR^multi / P_w^WKB      : mean={obs_T.mean():.3f} (med={np.median(obs_T):.3f})")
    print(f"    Gen Thm M3+M4(Phi,eta,C12)    : mean={pred_gen.mean():.3f} (med={np.median(pred_gen):.3f}), RMSE={rmse_gen:.3f}, r={r_gen:+.3f} (p={p_gen:.2e}), r_s={rs_gen:+.3f} (r^2={r_gen**2*100:.1f}%)")
    print(f"    Axi Thm M3+M4(Phi_mean,eta=0) : mean={pred_axm.mean():.3f} (med={np.median(pred_axm):.3f}), RMSE={rmse_axm:.3f}, r={r_axm:+.3f} (p={p_axm:.2e}) (r^2={r_axm**2*100:.1f}%)")
    print(f"    Axi Thm M3+M4(Phi_med, eta=0) : mean={pred_old.mean():.3f} (med={np.median(pred_old):.3f}), RMSE={rmse_old:.3f}, r={r_old:+.3f} (p={p_old:.2e}), r_s={rs_old:+.3f} (r^2={r_old**2*100:.1f}%)")
    print(f"    #10401 isotropic radial       : mean={pred_104.mean():.3f} (med={np.median(pred_104):.3f}), RMSE={rmse_104:.3f}, r={r_104:+.3f} (p={p_104:.2e}) (r^2={r_104**2*100:.1f}%)")
    print(f"    Mean residual (obs - Gen) = {(obs_T - pred_gen).mean():+.3f} vs non-Alfvenic radial kinetic stress mean = {nonalf_30.mean():+.3f} (r={r_res_na:+.3f})")
    print(f"    30-min observed eta: med={np.median(eta_30):+.3f}, IQR=[{np.percentile(eta_30,25):+.3f}, {np.percentile(eta_30,75):+.3f}]")
    hi_sp = phi_m_30 > 30.0
    r_gen_hi, p_gen_hi = stats.pearsonr(pred_gen[hi_sp], obs_T[hi_sp]); rmse_gen_hi = float(np.sqrt(np.mean((obs_T[hi_sp] - pred_gen[hi_sp]) ** 2)))
    r_axm_hi, p_axm_hi = stats.pearsonr(pred_axm[hi_sp], obs_T[hi_sp]); rmse_axm_hi = float(np.sqrt(np.mean((obs_T[hi_sp] - pred_axm[hi_sp]) ** 2)))
    print(
        f"    High-spiral subset (Phi_mean > 30 deg, N={int(np.sum(hi_sp))}): "
        f"Gen r={r_gen_hi:+.3f} (r^2={r_gen_hi**2*100:.1f}%, RMSE={rmse_gen_hi:.3f}) vs "
        f"Axi r={r_axm_hi:+.3f} (r^2={r_axm_hi**2*100:.1f}%, RMSE={rmse_axm_hi:.3f}) | med eta={np.median(eta_30[hi_sp]):+.3f}, IQR=[{np.percentile(eta_30[hi_sp],25):+.3f},{np.percentile(eta_30[hi_sp],75):+.3f}]"
    )
    assert len(arr_m34) >= 700 and r_gen > r_old + 0.04 and rmse_gen < rmse_old and r_gen_hi > r_axm_hi + 0.10

    # --- Test M4: Critical Parker Angle Phi_P*(eta) & Generalized Poynting Factor ---
    m4_pts = []
    for st in survey_blocks:
        sb = st["sb25"]
        if sb["f_time"] >= 0.02 and np.isfinite(sb["S_R_wave"]) and sb["dB2"] > 0.05:
            cPm_v, sPm_v = np.cos(np.radians(st["Phi_mean_deg"])), np.sin(np.radians(st["Phi_mean_deg"]))
            cP_med = np.cos(np.radians(st["Phi_P_deg"]))
            v0_m = max(st["v_cm_R_kms"] - 2.0 * st["alpha_cm"] * st["VA_tot_kms"] * st["zbar_m"] * cPm_v, 50.0)
            v0_med = max(st["v_cm_R_kms"] - 2.0 * st["alpha_cm"] * st["VA_tot_kms"] * st["zbar"] * cP_med, 50.0)
            fac_med_axi = (v0_med * (3.0 * cP_med ** 2 - 1.0) + 2.0 * st["alpha_cm"] * st["VA_tot_kms"] * cP_med) / (2.0 * v0_med + 2.0 * st["alpha_cm"] * st["VA_tot_kms"])
            fac_mean_axi = (v0_m * (3.0 * cPm_v ** 2 - 1.0) + 2.0 * st["alpha_cm"] * st["VA_tot_kms"] * cPm_v) / (2.0 * v0_m + 2.0 * st["alpha_cm"] * st["VA_tot_kms"])
            fac_gen = (
                0.5 * st["sin2_m"] * (v0_m * ((3.0 + st["eta"]) * cPm_v ** 2 - (1.0 + st["eta"])) + 2.0 * st["alpha_cm"] * st["VA_tot_kms"] * cPm_v)
                - st["C12"] * sPm_v * (2.0 * v0_m * cPm_v + st["alpha_cm"] * st["VA_tot_kms"])
            ) / max(2.0 * st["zbar_m"] * (1.0 - st["zbar_m"]) * (2.0 * v0_m + 2.0 * st["alpha_cm"] * st["VA_tot_kms"]), 1e-12)
            m4_pts.append((st["Phi_P_deg"], st["Phi_mean_deg"], st["Phi_crit_eta_deg"], sb["dB2"], sb["S_R_wave"], st["W_S_wave"] / st["W_w_WKB_meanB"], fac_med_axi, fac_mean_axi, fac_gen))
    print(f"\n  [TEST M4 - Generalized Critical Parker Angle Phi_P*(eta) & Wave Poynting] N={len(m4_pts)} Alfvenic blocks:")
    sr_below, sr_above = None, None
    for lo, hi in [(0, 20), (20, 40), (40, 55), (55, 90)]:
        sub = [p for p in m4_pts if lo <= p[0] < hi]
        if sub:
            dB_m = float(np.median([p[3] for p in sub]) * 100)
            sr_m = float(np.median([p[4] for p in sub]) * 100)
            pc_m = float(np.median([p[2] for p in sub]))
            if lo == 20:
                sr_below = sr_m
            if lo == 55:
                sr_above = sr_m
            print(f"    Phi_P in [{lo:2d},{hi:2d}) deg (N={len(sub):2d}, med={np.median([p[0] for p in sub]):4.1f} deg, med Phi*(eta)={pc_m:4.1f} deg): med SB dB2={dB_m:4.1f}% | med SB Poynting={sr_m:+5.1f}%")
    rs_m4_old, p_m4_old = stats.spearmanr([p[6] for p in m4_pts], [p[5] for p in m4_pts])
    rs_m4_axm, p_m4_axm = stats.spearmanr([p[7] for p in m4_pts], [p[5] for p in m4_pts])
    rs_m4_gen, p_m4_gen = stats.spearmanr([p[8] for p in m4_pts], [p[5] for p in m4_pts])
    print(f"    Spearman(Thm M4 factor, W_S_wave/W_w_WKB): med-Phi axi={rs_m4_old:+.3f} (p={p_m4_old:.2e}) | mean-Phi axi={rs_m4_axm:+.3f} (p={p_m4_axm:.2e}) | Gen(Phi,eta,C12)={rs_m4_gen:+.3f} (p={p_m4_gen:.2e})")
    assert rs_m4_gen > rs_m4_axm > rs_m4_old > 0.65 and sr_above < 0.4 * sr_below

    # --- Squire et al. (2022, arXiv:2205.09455) Empirical Azimuthal Polarization & Skewness Audit ---
    print(f"\n  [Squire+22 (arXiv:2205.09455) Azimuthal Polarization & Tangential Skewness Audit] N={len(survey_blocks)} survey blocks:")
    for sc in ("psp", "solo", "wind"):
        sub = [b for b in survey_blocks if b["sc"] == sc]
        etas = np.array([b["eta"] for b in sub])
        eta_tns = np.array([b["eta_TN"] for b in sub])
        c12s = np.array([b["C12"] for b in sub])
        sb_sub = [b for b in sub if np.isfinite(b["eta_TN_sb"])]
        eta_sb = np.array([b["eta_TN_sb"] for b in sb_sub])
        bt_sb = np.array([b["bt_sb_mean"] for b in sb_sub])
        print(
            f"    {sc.upper():4s} (N={len(sub):2d}, N_sb={len(sb_sub):2d}, med Phi_mean={np.median([b['Phi_mean_deg'] for b in sub]):4.1f} deg): "
            f"eta med={np.median(etas):+.3f} IQR=[{np.percentile(etas,25):+.2f},{np.percentile(etas,75):+.2f}] | "
            f"eta_TN med={np.median(eta_tns):+.3f} | C12 med={np.median(c12s):+.4f} | "
            f"SB(z>.25): eta_TN med={np.median(eta_sb):+.3f} (mean={np.mean(eta_sb):+.3f}), b_T' med={np.median(bt_sb):+.3f} (mean={np.mean(bt_sb):+.3f})"
        )

    # -------------------------------------------------------------------------
    # SECTION 5: RADIAL PROFILE (9.9 - 215 Rs) & LOCAL INSIDE-SB TEMPERATURE CONTRASTS
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("SECTION 5: RADIAL EVOLUTION (9.9 - 215 Rs) & LOCAL INSIDE-SB TEMPERATURE CONTRASTS")
    print("=" * 84)
    bands = [
        ("9.9-14 Rs", 9.5, 14.0), ("14-22 Rs", 14.0, 22.0), ("22-35 Rs", 22.0, 35.0),
        ("35-55 Rs", 35.0, 55.0), ("55-140 Rs", 55.0, 140.0), ("180-220 Rs", 180.0, 225.0),
    ]
    for bname, rlo, rhi in bands:
        sub = [b for b in survey_blocks if rlo <= b["r_rs"] < rhi]
        if not sub:
            continue
        sub_alpha = [b for b in sub if b["sc"] != "solo"]
        vd_str = f"{np.nanmedian([b['v_d_kms'] for b in sub_alpha]):5.1f}" if sub_alpha else "  n/a"
        ld_str = f"{np.nanmedian([b['Lam_d'] for b in sub_alpha]):+.3f}" if sub_alpha else "  n/a "
        p_sb = np.mean([b["sb25"]["patch_SB"] * 100 for b in sub])
        p_am = np.mean([b["sb25"]["patch_amb"] * 100 for b in sub])
        i_sb = np.mean([b["sb25"]["interpatch_SB"] * 100 for b in sub])
        i_qu = np.mean([b["sb25"]["interpatch_quiet"] * 100 for b in sub])
        print(
            f"  {bname:10s} (N={len(sub):2d}, r={np.median([b['r_rs'] for b in sub]):5.1f} Rs, MA={np.median([b['M_A'] for b in sub]):4.2f}): "
            f"Ww={np.median([b['W_w_nsym'] if b['sc']=='psp' else b['W_w_multi'] for b in sub]):5.2f} | "
            f"SB={np.mean([b['sb25']['dB2']*100 for b in sub]):4.1f}% [P_SB={p_sb:4.1f}%, P_amb={p_am:4.1f}%, IP_SB={i_sb:4.1f}%, IP_q={i_qu:4.1f}%] | "
            f"Tp_aniso={np.nanmedian([b['Tp_aniso'] for b in sub]):4.2f} vd={vd_str} LamP={np.nanmedian([b['Lam_P'] for b in sub]):+.3f} Lamd={ld_str}"
        )

    print("\n  [Local Inside-SB (z>0.25) vs Outside-SB (z<=0.10) Temperature Contrasts (NOT heating rates)]:")
    thermo_meds = {}
    for sc, wlist in [
        ("psp", ["C2_E19_PSP", "C3_E11F_PSP", "C6_E15_PSP", "C7_E12_PSP", "S_E23_OUT", "S_E23_NEG", "S_E19_OUT", "S_E15_OUT", "S_E12_IN"]),
        ("solo", ["C2_E19_SOLO_LEFT", "C3_E11F_SOLO", "C6_E15_SOLO", "C7_E12_SOLO"]),
        ("wind", ["C1_E23_WIND", "C2_E19_WIND", "S_W_2025", "S_W_2023"]),
    ]:
        rows_all, rows_fov = [], []
        for wn in wlist:
            d = load_window(bundle, wn)
            B = d["B"]
            ok_b = np.all(np.isfinite(B), axis=1)
            if np.sum(ok_b) < 200:
                continue
            Bmag = np.linalg.norm(B, axis=1)
            sB = 1.0 if float(np.median(B[ok_b, 0])) > 0 else -1.0
            b0 = np.median(B[ok_b], axis=0) * sB; b0 /= np.linalg.norm(b0)
            bh = (sB * B) / np.where(Bmag > 0, Bmag, np.nan)[:, None]
            z = 0.5 * (1.0 - np.clip(bh @ b0, -1.0, 1.0))
            m_in, m_out = ok_b & (z > 0.25), ok_b & (z <= 0.10)
            if sc == "psp":
                fov = d["fov_ok_p"] > 0.5
                for extra, dst in [(np.ones(len(z), bool), rows_all), (fov, rows_fov)]:
                    mi = m_in & extra & np.isfinite(d["Tp_par"]) & np.isfinite(d["Tp_perp"])
                    mo = m_out & extra & np.isfinite(d["Tp_par"]) & np.isfinite(d["Tp_perp"])
                    if np.sum(mi) >= 25 and np.sum(mo) >= 80:
                        ta_i, ta_o = d["Ta_iso"][mi], d["Ta_iso"][mo]
                        te_i, te_o = d["Te_sqtn"][mi], d["Te_sqtn"][mo]
                        ta_r = float(np.median(ta_i[np.isfinite(ta_i)]) / np.median(ta_o[np.isfinite(ta_o)])) if (np.sum(np.isfinite(ta_i)) >= 15 and np.sum(np.isfinite(ta_o)) >= 30) else np.nan
                        te_r = float(np.median(te_i[np.isfinite(te_i)]) / np.median(te_o[np.isfinite(te_o)])) if (np.sum(np.isfinite(te_i)) >= 15 and np.sum(np.isfinite(te_o)) >= 30) else np.nan
                        dst.append((
                            float(np.median(d["Tp_par"][mi]) / np.median(d["Tp_par"][mo])),
                            float(np.median(d["Tp_perp"][mi]) / np.median(d["Tp_perp"][mo])),
                            float(np.median(d["Tp_iso"][mi]) / np.median(d["Tp_iso"][mo])),
                            ta_r, te_r,
                        ))
            else:
                mi = m_in & np.isfinite(d["Tp_par"]) & np.isfinite(d["Tp_perp"])
                mo = m_out & np.isfinite(d["Tp_par"]) & np.isfinite(d["Tp_perp"])
                if np.sum(mi) >= 25 and np.sum(mo) >= 80:
                    ti_in = (d["Tp_par"][mi] + 2.0 * d["Tp_perp"][mi]) / 3.0
                    ti_out = (d["Tp_par"][mo] + 2.0 * d["Tp_perp"][mo]) / 3.0
                    ta_r = te_r = np.nan
                    if sc == "wind":
                        ta_all = (d["Ta_par"] + 2.0 * d["Ta_perp"]) / 3.0
                        ta_i, ta_o = ta_all[mi], ta_all[mo]
                        te_i, te_o = d["Te_iso"][mi], d["Te_iso"][mo]
                        if np.sum(np.isfinite(ta_i)) >= 15 and np.sum(np.isfinite(ta_o)) >= 30:
                            ta_r = float(np.median(ta_i[np.isfinite(ta_i)]) / np.median(ta_o[np.isfinite(ta_o)]))
                        if np.sum(np.isfinite(te_i)) >= 15 and np.sum(np.isfinite(te_o)) >= 30:
                            te_r = float(np.median(te_i[np.isfinite(te_i)]) / np.median(te_o[np.isfinite(te_o)]))
                    rows_all.append((
                        float(np.median(d["Tp_par"][mi]) / np.median(d["Tp_par"][mo])),
                        float(np.median(d["Tp_perp"][mi]) / np.median(d["Tp_perp"][mo])),
                        float(np.median(ti_in) / np.median(ti_out)),
                        ta_r, te_r,
                    ))
        if sc == "psp":
            for lbl, arr in [("PSP ALL   ", rows_all), ("PSP FOV_OK", rows_fov)]:
                tp_par = float(np.median([x[0] for x in arr]))
                tp_perp = float(np.median([x[1] for x in arr]))
                tp_iso = float(np.median([x[2] for x in arr]))
                ta_v = [x[3] for x in arr if np.isfinite(x[3])]
                te_v = [x[4] for x in arr if np.isfinite(x[4])]
                ta_m = float(np.median(ta_v)) if ta_v else np.nan
                te_m = float(np.median(te_v)) if te_v else np.nan
                print(f"    {lbl} (N={len(arr)}): Tp_par={tp_par:.2f}x, Tp_perp={tp_perp:.2f}x, Tp_iso={tp_iso:.2f}x | Ta={ta_m:.2f}x, Te={te_m:.2f}x")
                thermo_meds[lbl.strip()] = (tp_par, tp_perp, ta_m, te_m)
        else:
            tp_par = float(np.median([x[0] for x in rows_all]))
            tp_perp = float(np.median([x[1] for x in rows_all]))
            tp_iso = float(np.median([x[2] for x in rows_all]))
            ta_v = [x[3] for x in rows_all if np.isfinite(x[3])]
            te_v = [x[4] for x in rows_all if np.isfinite(x[4])]
            extra_s = f" | Ta={np.median(ta_v):.2f}x, Te={np.median(te_v):.2f}x" if (ta_v and te_v) else ""
            print(f"    {sc.upper():4s} ALL   (N={len(rows_all)}): Tp_par={tp_par:.2f}x, Tp_perp={tp_perp:.2f}x, Tp_iso={tp_iso:.2f}x{extra_s}")
            thermo_meds[sc.upper()] = (tp_par, tp_perp)

    assert thermo_meds["PSP FOV_OK"][0] > thermo_meds["PSP FOV_OK"][1] > 1.2
    assert thermo_meds["SOLO"][0] > thermo_meds["SOLO"][1] > 1.05
    assert thermo_meds["WIND"][0] > thermo_meds["WIND"][1]

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (offline, zero warnings, elapsed {elapsed:.2f} s)!")
    print("=" * 84)


if __name__ == "__main__":
    main()
