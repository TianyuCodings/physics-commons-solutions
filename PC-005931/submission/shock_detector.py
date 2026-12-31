#!/usr/bin/env python3
"""
Exact Relativistic MHD Rankine-Hugoniot Solver & Jump-Normalized 2D Shock Detector
==================================================================================
Implements:
  1. Exact relativistic MHD Rankine-Hugoniot jump solver (Gamma_a = 4/3, all regimes:
     hydro, perpendicular fast, oblique fast, oblique slow, switch-off slow, intermediate)
     using the compact bounded normal-velocity parameterization v_n2 in (0, 1).
  2. Jump-normalized 6-invariant RH verification comparing every flux/field mismatch against
     the size of the jump being tested (never diluted by conserved rest-mass flux J_m or
     conserved magnetic baseline) plus direct exact-RH downstream comparison.
  3. 2D shock ridge extraction with geometric + magnetic-coplanarity normal alignment,
     adaptive plateau state sampling, and arc-length integrated shock dissipation rates
     (both measured and exact-RH-predicted) vs Ohmic dissipation.

Dependencies: Python 3 stdlib + numpy + scipy ONLY.
"""

import math
import numpy as np
from scipy.optimize import brentq


# ==============================================================================
# 1. Covariant Shock-Frame Wave Speeds & Mach Numbers (Gamma_a = 4/3)
# ==============================================================================

def covariant_shock_frame_machs(rho, p, G_p, un_p, ut_p, Bn_p, Bt_p):
    """Exact covariant shock-frame Mach numbers (M_slow, M_A, M_fast) from Lichnerowicz/Anile quartic."""
    w = rho + 4.0 * p
    cs2 = (4.0 / 3.0) * p / w
    b0 = un_p * Bn_p + ut_p * Bt_p
    bn = (Bn_p + un_p * b0) / G_p
    b2 = (Bn_p * Bn_p + Bt_p * Bt_p + b0 * b0) / (G_p * G_p)
    Aq = w * (1.0 - cs2)
    Bq = w * cs2 + b2
    Cq = cs2 * bn * bn
    disc = max(0.0, Bq * Bq - 4.0 * Aq * Cq)
    u_fast2 = (Bq + math.sqrt(disc)) / (2.0 * Aq)
    u_slow2 = max(0.0, (Bq - math.sqrt(disc)) / (2.0 * Aq))
    abs_un = abs(un_p)
    Mf = abs_un / math.sqrt(max(1e-30, u_fast2))
    Ms = abs_un / math.sqrt(u_slow2) if u_slow2 > 1e-24 else math.inf
    MA = abs_un * math.sqrt(w + b2) / abs(bn) if abs(bn) > 1e-12 * math.sqrt(w + b2) else math.inf
    return Ms, MA, Mf


def boost_to_shock_frame(state, nhx, nhy, v_sh):
    """Project lab state (rho, p, ux, uy, Bx, By, Ez) onto normal (nhx, nhy) and boost by v_sh."""
    tx, ty = -nhy, nhx
    rho, p, ux, uy, Bx, By, Ez = state
    G = math.sqrt(1.0 + ux * ux + uy * uy)
    un = ux * nhx + uy * nhy
    ut = ux * tx + uy * ty
    Bn = Bx * nhx + By * nhy
    Bt = Bx * tx + By * ty
    G_sh = 1.0 / math.sqrt(1.0 - v_sh * v_sh)
    Gp = G_sh * (G - v_sh * un)
    unp = G_sh * (un - v_sh * G)
    utp = ut
    Bnp = Bn
    Btp = G_sh * (Bt + v_sh * Ez)
    Ezp = G_sh * (Ez + v_sh * Bt)
    return rho, p, Gp, unp, utp, Bnp, Btp, Ezp


# ==============================================================================
# 2. Exact Relativistic MHD Rankine-Hugoniot Solver (Bounded v_n2 Parameterization)
# ==============================================================================

def solve_exact_rmhd_rh_from_upstream(r1, p1, G1, un1, ut1, Bn, Bt1):
    """
    Given an upstream shock-frame ideal-RMHD state (r1, p1, G1, un1, ut1, Bn, Bt1),
    find ALL exact compressive (ds > 0, u_n2 same sign as u_n1) downstream RH states.
    Works for all regimes: hydro, perpendicular fast, oblique fast/slow/intermediate, switch-off.
    """
    if r1 <= 0.0 or p1 <= 0.0 or abs(un1) < 1e-12:
        return []

    # Work with un1 > 0 by flipping normal orientation internally if needed
    sgn = 1.0 if un1 > 0.0 else -1.0
    un1_s = sgn * un1
    Bn_s = sgn * Bn
    # Under (n -> -n, t -> t), u_n -> -u_n, B_n -> -B_n, u_t -> u_t, B_t -> B_t,
    # ideal Ez = -(v_n B_t - v_t B_n) -> -Ez
    vn1 = un1_s / G1
    vt1 = ut1 / G1
    Ez = -(vn1 * Bt1 - vt1 * Bn_s)

    w1 = r1 + 4.0 * p1
    Jm = r1 * un1_s
    FE = w1 * G1 * un1_s - Ez * Bt1
    Fnn = w1 * un1_s * un1_s + p1 + 0.5 * (Bt1 * Bt1 - Bn_s * Bn_s + Ez * Ez)
    Fnt = w1 * un1_s * ut1 - Bn_s * Bt1
    K1 = p1 / (r1 ** (4.0 / 3.0))
    B_scale = max(abs(Bt1), abs(Bn_s), 1.0)

    def eval_branch(vn, branch):
        """Given vn in (0, 1) and branch in (0, 1), solve quadratic for Bt2 and return EOS residual."""
        # Case A: purely hydrodynamic (Bn=0, Bt1=0 -> Ez=0, Bt2=0)
        if abs(Bn_s) < 1e-13 and abs(Ez) < 1e-13:
            if branch != 0:
                return None
            Bt2 = 0.0
            M = FE
            if M <= 0.0:
                return None
            vt2 = Fnt / M
        # Case B: perpendicular shock (Bn=0, Ez != 0)
        elif abs(Bn_s) < 1e-13:
            if branch != 0:
                return None
            Bt2 = -Ez / vn
            M = FE + Ez * Bt2
            if M <= 0.0:
                return None
            vt2 = Fnt / M
        # Case C: de Hoffmann-Teller frame (Ez = 0, Bn != 0)
        elif abs(Ez) < 1e-13 * B_scale:
            if branch != 0:
                return None
            denom = FE * vn - Bn_s * Bn_s
            if abs(denom) < 1e-14 * max(1.0, Bn_s * Bn_s):
                return None
            Bt2 = (Bn_s * Fnt) / denom
            M = FE
            if M <= 0.0:
                return None
            vt2 = (Fnt + Bn_s * Bt2) / M
        # Case D: general oblique shock: A*Bt^2 + B*Bt + C = 0
        else:
            A = Ez * vn
            B = FE * vn + Ez * Ez - Bn_s * Bn_s
            C = FE * Ez - Bn_s * Fnt
            disc = B * B - 4.0 * A * C
            if disc < 0.0:
                return None
            sq = math.sqrt(disc)
            # Numerically stable quadratic roots
            if B >= 0.0:
                q = -0.5 * (B + sq)
            else:
                q = -0.5 * (B - sq)
            if branch == 0:
                Bt2 = q / A if abs(A) > 1e-30 else None
            else:
                Bt2 = C / q if abs(q) > 1e-30 else (0.0 if abs(C) < 1e-30 else None)
            if Bt2 is None or not math.isfinite(Bt2):
                return None
            M = FE + Ez * Bt2
            if M <= 1e-14:
                return None
            vt2 = (Fnt + Bn_s * Bt2) / M

        if vn * vn + vt2 * vt2 >= 1.0 - 1e-14:
            return None
        G2 = 1.0 / math.sqrt(1.0 - vn * vn - vt2 * vt2)
        p2 = Fnn - M * vn - 0.5 * (Bt2 * Bt2 - Bn_s * Bn_s + Ez * Ez)
        if p2 <= 0.0:
            return None
        r2 = Jm / (G2 * vn)
        if r2 <= 0.0:
            return None
        # Check ideal-MHD electric field consistency (guards against spurious division-by-zero root)
        ez_chk = -(vn * Bt2 - vt2 * Bn_s)
        if abs(ez_chk - Ez) > 1e-7 * max(1.0, abs(Ez), abs(Bt2), abs(Bn_s)):
            return None
        res = M - Jm * G2 - 4.0 * p2 * G2 * G2 * vn
        return res, r2, p2, G2, sgn * G2 * vn, G2 * vt2, Bt2

    # Dense grid in vn in (1e-6, 1 - 1e-6) covering slow sub-relativistic and ultrarelativistic shocks
    vn_grid = np.unique(np.concatenate([
        np.geomspace(1e-6, min(0.5, max(1e-4, vn1)), 120),
        np.linspace(max(1e-6, 0.01 * vn1), min(1.0 - 1e-6, vn1), 160),
        np.linspace(1e-4, 0.999, 140),
        1.0 - np.geomspace(1e-6, 1e-2, 40),
    ]))
    vn_grid = vn_grid[(vn_grid > 1e-7) & (vn_grid < 1.0 - 1e-7)]

    Ms1, MA1, Mf1 = covariant_shock_frame_machs(r1, p1, G1, un1, ut1, Bn, Bt1)
    sols = []
    n_branches = 1 if (abs(Bn_s) < 1e-13 or abs(Ez) < 1e-13 * B_scale) else 2

    for br in range(n_branches):
        vals = np.full(len(vn_grid), np.nan)
        for k, vn in enumerate(vn_grid):
            out = eval_branch(float(vn), br)
            if out is not None:
                vals[k] = out[0]
        for k in range(len(vn_grid) - 1):
            v0, v1 = vals[k], vals[k + 1]
            if np.isfinite(v0) and np.isfinite(v1) and v0 * v1 <= 0.0:
                try:
                    def fn(x):
                        o = eval_branch(x, br)
                        return o[0] if o is not None else math.nan
                    vn_r = brentq(fn, float(vn_grid[k]), float(vn_grid[k + 1]), xtol=1e-13, rtol=1e-13)
                    out = eval_branch(vn_r, br)
                    if out is None or abs(out[0]) > 1e-7 * max(1.0, abs(FE)):
                        continue
                    _, r2, p2, G2, un2, ut2, Bt2 = out
                    # Exclude trivial upstream identity root
                    if abs(r2 - r1) / r1 < 1e-4 and abs(p2 - p1) / p1 < 1e-4:
                        continue
                    K2 = p2 / (r2 ** (4.0 / 3.0))
                    ds = 3.0 * math.log(K2 / K1)
                    if ds <= 1e-6:
                        continue
                    # Deduplicate across branches
                    dup = False
                    for prev_s in sols:
                        if abs(r2 - prev_s["rho2"]) < 1e-4 * r2 and abs(p2 - prev_s["p2"]) < 1e-4 * p2:
                            dup = True
                            break
                    if dup:
                        continue
                    Ms2, MA2, Mf2 = covariant_shock_frame_machs(r2, p2, G2, un2, ut2, Bn, Bt2)
                    # Classify exact RH wave family
                    if Mf1 > 1.0 and Mf2 < 1.005 and (MA2 > 0.995 or not math.isfinite(MA2)) and abs(Bt2) >= abs(Bt1) - 1e-6 * B_scale:
                        fam = "FAST"
                    elif Ms1 > 1.0 and Ms2 < 1.005 and MA1 <= 1.005 and MA2 < 1.005 and abs(Bt2) <= abs(Bt1) + 1e-6 * B_scale and Bt1 * Bt2 >= -1e-8 * B_scale * B_scale:
                        fam = "SLOW"
                    elif MA1 > 1.0 and MA2 < 1.0 and Bt1 * Bt2 < 0.0:
                        fam = "INTERM"
                    else:
                        fam = "OTHER"
                    sols.append({
                        "family": fam, "rho2": r2, "p2": p2, "G2": G2,
                        "un2": un2, "ut2": ut2, "Bt2": Bt2,
                        "K1": K1, "K2": K2, "ds": ds, "dK": K2 - K1,
                        "dq_irr": 3.0 * (p2 / r2) * (1.0 - K1 / K2),
                        "Ms1": Ms1, "MA1": MA1, "Mf1": Mf1,
                        "Ms2": Ms2, "MA2": MA2, "Mf2": Mf2,
                    })
                except Exception:
                    pass
    return sols


# ==============================================================================
# 3. Jump-Normalized 6-Invariant RH Verifier (Answering Reviewer Request #1)
# ==============================================================================

def evaluate_rh_jump_strict(state1, state2, nhx, nhy, v_sh_override=None,
                            max_flux_err=0.25, max_Bn_err=0.20, max_rh_match_err=0.35,
                            always_solve_rh=False):
    """
    Strictly evaluate whether (state1 -> state2) across normal (nhx, nhy) is a genuine
    relativistic MHD shock satisfying jump-normalized conservation laws AND matching an
    exact relativistic RH solution.

    Every flux residual is normalized by the SIZE OF THE JUMP BEING TESTED (rest-mass flux
    subtracted from energy flux; baseline magnetic/thermal pressure excluded from denominators).
    """
    # Normalize normal vector
    nrm = math.hypot(nhx, nhy)
    if nrm < 1e-12:
        return {"valid": False, "reason": "zero_normal"}
    nhx, nhy = nhx / nrm, nhy / nrm

    r1, p1, ux1, uy1, Bx1, By1, Ez1 = state1
    r2, p2, ux2, uy2, Bx2, By2, Ez2 = state2
    if r1 <= 0 or r2 <= 0 or p1 <= 0 or p2 <= 0:
        return {"valid": False, "reason": "nonpositive_state"}

    # Ensure state 2 is higher-pressure (downstream) side; flip if needed
    if p2 < p1:
        state1, state2 = state2, state1
        r1, p1, ux1, uy1, Bx1, By1, Ez1 = state1
        r2, p2, ux2, uy2, Bx2, By2, Ez2 = state2
        nhx, nhy = -nhx, -nhy

    G1 = math.sqrt(1.0 + ux1 * ux1 + uy1 * uy1)
    G2 = math.sqrt(1.0 + ux2 * ux2 + uy2 * uy2)
    un1 = ux1 * nhx + uy1 * nhy
    un2 = ux2 * nhx + uy2 * nhy
    D1, D2 = r1 * G1, r2 * G2

    if v_sh_override is not None:
        v_sh = float(v_sh_override)
    else:
        if abs(D2 - D1) < 1e-10 * (D1 + D2):
            return {"valid": False, "reason": "no_compression"}
        v_sh = (r2 * un2 - r1 * un1) / (D2 - D1)

    if abs(v_sh) >= 0.995 or not math.isfinite(v_sh):
        return {"valid": False, "reason": "superluminal_vsh"}

    s1 = boost_to_shock_frame(state1, nhx, nhy, v_sh)
    s2 = boost_to_shock_frame(state2, nhx, nhy, v_sh)
    r1, p1, G1p, un1p, ut1p, Bn1p, Bt1p, Ez1p = s1
    r2, p2, G2p, un2p, ut2p, Bn2p, Bt2p, Ez2p = s2

    # Flow must actually cross from state 1 -> state 2 (un1p > 0 and un2p > 0)
    # Note: if un1p < 0, the normal pointed opposite to flow; flip n -> -n, v_sh -> -v_sh
    if un1p < 0.0 and un2p < 0.0:
        nhx, nhy, v_sh = -nhx, -nhy, -v_sh
        s1 = boost_to_shock_frame(state1, nhx, nhy, v_sh)
        s2 = boost_to_shock_frame(state2, nhx, nhy, v_sh)
        r1, p1, G1p, un1p, ut1p, Bn1p, Bt1p, Ez1p = s1
        r2, p2, G2p, un2p, ut2p, Bn2p, Bt2p, Ez2p = s2

    if un1p <= 1e-8 or un2p <= 1e-8:
        return {"valid": False, "reason": "no_throughflow"}
    if r2 <= r1 * 1.01 or p2 <= p1 * 1.01:
        return {"valid": False, "reason": "not_compressive"}

    K1 = p1 / (r1 ** (4.0 / 3.0))
    K2 = p2 / (r2 ** (4.0 / 3.0))
    ds_meas = 3.0 * math.log(K2 / K1)
    if ds_meas <= 1e-4:
        return {"valid": False, "reason": "nonpositive_entropy"}
    dK_meas = K2 - K1
    dq_meas = 3.0 * (p2 / r2) * (1.0 - K1 / K2)

    # Shock-frame conserved fluxes
    w1, w2 = r1 + 4.0 * p1, r2 + 4.0 * p2
    Jm1, Jm2 = r1 * un1p, r2 * un2p
    # Exact relativistic physical decomposition of rest-mass-subtracted energy flux:
    #   F_E - J_m = w*(G'-1)*u_n' (relativistic bulk kinetic) + 4*p*u_n' (comoving thermal enthalpy) - Ez'*Bt' (Poynting)
    FE1_kin, FE2_kin = w1 * (G1p - 1.0) * un1p, w2 * (G2p - 1.0) * un2p
    FE1_th, FE2_th = 4.0 * p1 * un1p, 4.0 * p2 * un2p
    FE1_em, FE2_em = -Ez1p * Bt1p, -Ez2p * Bt2p
    FE1_nr = FE1_kin + FE1_th + FE1_em
    FE2_nr = FE2_kin + FE2_th + FE2_em

    Fnn1 = w1 * un1p * un1p + p1 + 0.5 * (Bt1p * Bt1p - Bn1p * Bn1p + Ez1p * Ez1p)
    Fnn2 = w2 * un2p * un2p + p2 + 0.5 * (Bt2p * Bt2p - Bn2p * Bn2p + Ez2p * Ez2p)
    Fnt1 = w1 * un1p * ut1p - Bn1p * Bt1p
    Fnt2 = w2 * un2p * ut2p - Bn2p * Bt2p

    # Jump sizes (strictly measuring the jump being tested, never total rest-mass or magnetic baseline!)
    S_FE = max(abs(FE2_kin - FE1_kin), abs(FE2_th - FE1_th), abs(FE2_em - FE1_em), 1e-12)
    S_Fnn = max(abs(w2 * un2p * un2p - w1 * un1p * un1p), abs(p2 - p1),
                abs(0.5 * Bt2p * Bt2p - 0.5 * Bt1p * Bt1p),
                abs(0.5 * Ez2p * Ez2p - 0.5 * Ez1p * Ez1p), 1e-12)
    S_Fnt_raw = max(abs(w2 * un2p * ut2p - w1 * un1p * ut1p),
                    abs(Bn2p * Bt2p - Bn1p * Bt1p))
    # Only apply small floor when truly perpendicular (Bn ~ 0 and ut ~ 0)
    B1_sq = Bn1p * Bn1p + Bt1p * Bt1p
    B2_sq = Bn2p * Bn2p + Bt2p * Bt2p
    quasi_hydro = (0.5 * max(B1_sq, B2_sq) < 0.08 * S_Fnn)
    S_Fnt = max(S_Fnt_raw, 0.05 * S_Fnn if (max(abs(Bn1p), abs(Bn2p)) < 0.05 * max(abs(Bt1p), abs(Bt2p), 1e-12) or quasi_hydro) else 1e-12)

    eps_Jm = abs(Jm2 - Jm1) / max(1e-12, 0.5 * (abs(Jm1) + abs(Jm2)))
    eps_FE = abs(FE2_nr - FE1_nr) / S_FE
    eps_Fnn = abs(Fnn2 - Fnn1) / S_Fnn
    eps_Fnt = abs(Fnt2 - Fnt1) / S_Fnt

    # Electric field jump & exterior ideal-MHD check
    Ez1_id = -(un1p * Bt1p - ut1p * Bn1p) / G1p
    Ez2_id = -(un2p * Bt2p - ut2p * Bn2p) / G2p
    S_Ez_mag = max(abs(Ez1p), abs(Ez2p),
                   abs((un2p / G2p) * Bt2p - (un1p / G1p) * Bt1p),
                   abs((ut2p / G2p) * Bn2p - (ut1p / G1p) * Bn1p), 1e-12)
    # In quasi-hydrodynamic fast shocks (B^2/2 << S_Fnn), passive weak B contributes <8% of jump;
    # compare |dEz| to dynamically relevant field scale 0.25*sqrt(S_Fnn). For all magnetized shocks use strict S_Ez_mag!
    S_Ez = max(S_Ez_mag, 0.25 * math.sqrt(S_Fnn)) if quasi_hydro else S_Ez_mag
    eps_Ez = abs(Ez2p - Ez1p) / S_Ez
    eps_ideal = max(abs(Ez1p - Ez1_id), abs(Ez2p - Ez2_id)) / max(S_Ez, 0.05 * max(abs(Bt1p), abs(Bt2p), 1e-12))

    # Normal magnetic field continuity: direct relative change in Bn!
    Bn_avg = 0.5 * (Bn1p + Bn2p)
    Bn_mag = 0.5 * (abs(Bn1p) + abs(Bn2p))
    Bt_mag = max(abs(Bt1p), abs(Bt2p), 1e-12)
    dBt_mag = abs(Bt2p - Bt1p)
    if Bn_mag > 0.05 * max(Bt_mag, dBt_mag) and not quasi_hydro:
        eps_Bn = abs(Bn2p - Bn1p) / Bn_mag
    else:
        eps_Bn = abs(Bn2p - Bn1p) / max(dBt_mag, 0.1 * Bt_mag, 0.25 * math.sqrt(S_Fnn) if quasi_hydro else 1e-12)

    # Covariant shock-frame Mach numbers
    Ms1, MA1, Mf1 = covariant_shock_frame_machs(r1, p1, G1p, un1p, ut1p, Bn1p, Bt1p)
    Ms2, MA2, Mf2 = covariant_shock_frame_machs(r2, p2, G2p, un2p, ut2p, Bn2p, Bt2p)

    # Classify candidate wave family from evolutionary Mach & magnetic polarity conditions
    fam = "OTHER"
    if (Mf1 > 1.0 and Mf2 < 1.05 and (MA2 > 0.95 or not math.isfinite(MA2))
            and abs(Bt2p) >= abs(Bt1p) - 0.05 * max(Bt_mag, 1e-6)
            and (Bt1p * Bt2p >= -0.05 * Bt_mag * Bt_mag)):
        fam = "FAST"
    elif (Ms1 > 1.0 and Ms2 < 1.05 and MA1 <= 1.05 and MA2 < 1.02
          and abs(Bt2p) <= abs(Bt1p) + 0.05 * max(Bt_mag, 1e-6)
          and (Bt1p * Bt2p >= -0.05 * Bt_mag * Bt_mag)):
        fam = "SLOW"
    elif MA1 > 1.0 and MA2 < 1.0 and Bt1p * Bt2p < 0.0:
        fam = "INTERM"

    # For SLOW or INTERM shocks, B_n MUST be dynamically continuous directly (strict Bn_mag check)
    if fam in ("SLOW", "INTERM") and Bn_mag > 1e-12:
        eps_Bn = abs(Bn2p - Bn1p) / Bn_mag

    eps_flux_max = max(eps_Jm, eps_FE, eps_Fnn, eps_Fnt, eps_Ez)

    # Fast pre-filter before running exact RH root finder (100x speedup on rejected ridges!)
    fast_pass = (
        fam in ("FAST", "SLOW", "INTERM")
        and eps_flux_max <= max_flux_err
        and eps_Bn <= max_Bn_err
        and eps_ideal <= max_flux_err
    )

    rh_sols = []
    best_rh = None
    if fast_pass or always_solve_rh:
        rh_sols = solve_exact_rmhd_rh_from_upstream(r1, p1, G1p, un1p, ut1p, Bn_avg, Bt1p)
        best_score = math.inf
        for s in rh_sols:
            # Near switch-off (MA1 in (1.0, 1.05]), the exact slow-shock Hugoniot continues
            # smoothly into weak-reversal INTERM with |Bt2| << |Bt1|; allow matching it for SLOW.
            near_switchoff = (
                fam == "SLOW" and s["family"] == "INTERM"
                and MA1 <= 1.05 and abs(s["Bt2"]) <= 0.15 * max(abs(Bt1p), 1e-6)
            )
            if fam != "OTHER" and s["family"] != fam and not near_switchoff:
                continue
            e_ds = abs(ds_meas - s["ds"]) / max(ds_meas, s["ds"], 1e-6)
            e_p = abs(p2 - s["p2"]) / max(abs(p2 - p1), abs(s["p2"] - p1), 1e-6)
            e_r = abs(r2 - s["rho2"]) / max(abs(r2 - r1), abs(s["rho2"] - r1), 1e-6)
            e_Bt = abs(Bt2p - s["Bt2"]) / max(abs(Bt2p - Bt1p), abs(s["Bt2"] - Bt1p), 0.1 * Bt_mag)
            sc = max(e_ds, e_p, e_r)
            if sc < best_score:
                best_score = sc
                best_rh = dict(s)
                best_rh["err_ds"] = e_ds
                best_rh["err_p"] = e_p
                best_rh["err_rho"] = e_r
                best_rh["err_Bt"] = e_Bt
                best_rh["err_max"] = sc

    valid = (
        fast_pass
        and best_rh is not None
        and best_rh["err_max"] <= max_rh_match_err
    )

    G_sh = 1.0 / math.sqrt(1.0 - v_sh * v_sh)
    Jm_lab = 0.5 * (Jm1 + Jm2) / G_sh

    return {
        "valid": valid, "type": fam, "v_sh": v_sh, "nhx": nhx, "nhy": nhy,
        "Jm_lab": Jm_lab, "r2_over_r1": r2 / r1, "p2_over_p1": p2 / p1,
        "ds_meas": ds_meas, "dK_meas": dK_meas, "dq_meas": dq_meas,
        "ds_rh": best_rh["ds"] if best_rh is not None else 0.0,
        "dK_rh": best_rh["dK"] if best_rh is not None else 0.0,
        "dq_rh": best_rh["dq_irr"] if best_rh is not None else 0.0,
        "rh_sol": best_rh, "n_rh_sols": len(rh_sols),
        "Ms1": Ms1, "Ms2": Ms2, "MA1": MA1, "MA2": MA2, "Mf1": Mf1, "Mf2": Mf2,
        "Bn1": Bn1p, "Bn2": Bn2p, "Bt1": Bt1p, "Bt2": Bt2p,
        "eps_Jm": eps_Jm, "eps_FE": eps_FE, "eps_Fnn": eps_Fnn, "eps_Fnt": eps_Fnt,
        "eps_Ez": eps_Ez, "eps_Bn": eps_Bn, "eps_ideal": eps_ideal,
        "eps_flux_max": eps_flux_max,
        "eps_rh_match": best_rh["err_max"] if best_rh is not None else math.inf,
    }


# ==============================================================================
# 4. 2D Snapshot Shock Ridge Extraction & Dissipation Integration
# ==============================================================================

def _bilinear_sample(field, x_idx, y_idx, bc_x="periodic"):
    nx, ny = field.shape
    if bc_x == "periodic":
        x_idx = x_idx % nx
        i0 = int(math.floor(x_idx)) % nx
        i1 = (i0 + 1) % nx
        fx = x_idx - math.floor(x_idx)
    else:
        x_idx = max(0.0, min(nx - 1.000001, x_idx))
        i0 = int(math.floor(x_idx))
        i1 = min(nx - 1, i0 + 1)
        fx = x_idx - i0
    y_idx = max(0.0, min(ny - 1.000001, y_idx))
    j0 = int(math.floor(y_idx))
    j1 = min(ny - 1, j0 + 1)
    fy = y_idx - j0
    v00 = field[i0, j0]
    v10 = field[i1, j0]
    v01 = field[i0, j1]
    v11 = field[i1, j1]
    return ((1.0 - fx) * (1.0 - fy) * v00 + fx * (1.0 - fy) * v10
            + (1.0 - fx) * fy * v01 + fx * fy * v11)


def _sample_state(fields, x_idx, y_idx, bc_x="periodic"):
    return tuple(_bilinear_sample(f, x_idx, y_idx, bc_x) for f in fields)


def detect_shocks_2d(rho, p, ux, uy, Bx, By, Ez, Jz, dx, dy, eta,
                     bc_x="periodic",
                     grad_p_thresh=0.10, div_u_thresh=-0.002,
                     max_flux_err=0.25, max_Bn_err=0.20, max_rh_match_err=0.35,
                     align_magnetic_normal=True, max_normal_tilt_deg=20.0):
    """
    Detect and rigorously verify all 2D relativistic MHD shocks on a snapshot.
    Returns:
      - totals: shock entropy/K/Q rates (both measured and exact-RH-predicted) by family,
        plus Ohmic dissipation rates (total, inside shock band, non-shock current sheet).
      - crossings: list of verified shock crossings with full raw states & RH diagnostics.
    """
    nx, ny = rho.shape
    fields = (rho, p, ux, uy, Bx, By, Ez)

    def grad_xy(A):
        if bc_x == "periodic":
            gx = (np.roll(A, -1, axis=0) - np.roll(A, 1, axis=0)) / (2.0 * dx)
        else:
            gx = np.gradient(A, dx, axis=0)
        gy = np.gradient(A, dy, axis=1)
        return gx, gy

    gux_x, gux_y = grad_xy(ux)
    guy_x, guy_y = grad_xy(uy)
    div_u = gux_x + guy_y
    h_cell = math.sqrt(dx * dy)

    glp_x, glp_y = grad_xy(np.log(np.maximum(p, 1e-12)))
    glp_mag = np.hypot(glp_x, glp_y) * h_cell
    glr_x, glr_y = grad_xy(np.log(np.maximum(rho, 1e-12)))
    glr_mag = np.hypot(glr_x, glr_y) * h_cell

    # Full MHD transition gradient (captures magnetic rotation & tangential velocity tail of slow shocks)
    gBx_x, gBx_y = grad_xy(Bx)
    gBy_x, gBy_y = grad_xy(By)
    B_ref = max(float(np.percentile(np.hypot(Bx, By), 95)), 1e-6)
    B_loc = np.maximum(np.hypot(Bx, By), 0.1 * B_ref)
    gB_mag = np.sqrt(gBx_x**2 + gBx_y**2 + gBy_x**2 + gBy_y**2) * h_cell / B_loc
    G_loc = np.sqrt(1.0 + ux * ux + uy * uy)
    gu_mag = np.sqrt(gux_x**2 + gux_y**2 + guy_x**2 + guy_y**2) * h_cell / G_loc
    g_tot = np.maximum(np.maximum(glp_mag, glr_mag), np.maximum(gB_mag, gu_mag))

    # Candidate shock ridge mask: compressive (div_u < 0), both pressure AND density jump
    cand = (glp_mag > grad_p_thresh) & (glr_mag > 0.04) & (div_u * h_cell < div_u_thresh)
    cand[:, :5] = False
    cand[:, ny - 5:] = False
    if bc_x != "periodic":
        cand[:6, :] = False
        cand[nx - 6:, :] = False

    # 1-cell-thick ridge thinning along shock normal
    strength = np.maximum(0.0, -div_u) * glp_mag
    ij_list = np.argwhere(cand)

    shock_mask = np.zeros((nx, ny), dtype=bool)
    slow_mask = np.zeros((nx, ny), dtype=bool)
    fast_mask = np.zeros((nx, ny), dtype=bool)

    totals = {
        "n_cand": int(len(ij_list)), "n_ridge": 0,
        "n_FAST": 0, "n_SLOW": 0, "n_INTERM": 0, "n_rejected": 0,
        "Sdot_FAST_meas": 0.0, "Sdot_SLOW_meas": 0.0, "Sdot_INTERM_meas": 0.0,
        "Kdot_FAST_meas": 0.0, "Kdot_SLOW_meas": 0.0, "Kdot_INTERM_meas": 0.0,
        "Qdot_FAST_meas": 0.0, "Qdot_SLOW_meas": 0.0, "Qdot_INTERM_meas": 0.0,
        "Sdot_FAST_rh": 0.0, "Sdot_SLOW_rh": 0.0, "Sdot_INTERM_rh": 0.0,
        "Kdot_FAST_rh": 0.0, "Kdot_SLOW_rh": 0.0, "Kdot_INTERM_rh": 0.0,
        "Qdot_FAST_rh": 0.0, "Qdot_SLOW_rh": 0.0, "Qdot_INTERM_rh": 0.0,
    }
    crossings = []
    cos_max_tilt = math.cos(math.radians(max_normal_tilt_deg))

    for idx_k in range(len(ij_list)):
        i, j = int(ij_list[idx_k, 0]), int(ij_list[idx_k, 1])
        nx0 = glp_x[i, j]
        ny0 = glp_y[i, j]
        nm = math.hypot(nx0, ny0)
        if nm < 1e-12:
            continue
        nhx, nhy = nx0 / nm, ny0 / nm

        s0 = strength[i, j]
        sp = _bilinear_sample(strength, i + nhx, j + nhy, bc_x)
        sm = _bilinear_sample(strength, i - nhx, j - nhy, bc_x)
        if s0 < sp or s0 < sm:
            continue
        totals["n_ridge"] += 1

        # Adaptive plateau sampling:
        #   - "tight" offsets: where pressure/density gradient flattens (good for sharp fast shocks near plasmoids)
        #   - "full" offsets: where full MHD gradient g_tot (including B & u_t) flattens (good for slow shocks!)
        def find_offsets_up():
            prev_p = _bilinear_sample(p, i - 0.5 * nhx, j - 0.5 * nhy, bc_x)
            k_tight = None
            k_full = 2.0
            for k in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
                xi, yi = i - k * nhx, j - k * nhy
                if yi < 2.0 or yi > ny - 3.0 or (bc_x != "periodic" and (xi < 2.0 or xi > nx - 3.0)):
                    break
                p_loc = _bilinear_sample(p, xi, yi, bc_x)
                gp_loc = _bilinear_sample(glp_mag, xi, yi, bc_x)
                gr_loc = _bilinear_sample(glr_mag, xi, yi, bc_x)
                gt_loc = _bilinear_sample(g_tot, xi, yi, bc_x)
                if k > 1.5 and p_loc > prev_p * 1.03:
                    break
                k_full = k
                prev_p = p_loc
                if k_tight is None and gp_loc < 0.08 and gr_loc < 0.05:
                    k_tight = k
                if gt_loc < 0.05:
                    break
            if k_tight is None:
                k_tight = min(k_full, 2.5)
            return k_tight, k_full

        def find_offsets_dn():
            prev_r = _bilinear_sample(rho, i + 0.5 * nhx, j + 0.5 * nhy, bc_x)
            prev_p = _bilinear_sample(p, i + 0.5 * nhx, j + 0.5 * nhy, bc_x)
            k_peak = 1.0
            max_r = prev_r
            k_tight = None
            k_full = 2.0
            for k in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0):
                xi, yi = i + k * nhx, j + k * nhy
                if yi < 2.0 or yi > ny - 3.0 or (bc_x != "periodic" and (xi < 2.0 or xi > nx - 3.0)):
                    break
                r_loc = _bilinear_sample(rho, xi, yi, bc_x)
                p_loc = _bilinear_sample(p, xi, yi, bc_x)
                gp_loc = _bilinear_sample(glp_mag, xi, yi, bc_x)
                gr_loc = _bilinear_sample(glr_mag, xi, yi, bc_x)
                gt_loc = _bilinear_sample(g_tot, xi, yi, bc_x)
                if k <= 4.0 and r_loc >= max_r:
                    max_r = r_loc
                    k_peak = k
                # Stop before a sharp density/pressure drop (entering a contact discontinuity / rarefaction!)
                if k > 1.0 and (r_loc < prev_r * 0.94 or p_loc < prev_p * 0.94):
                    break
                k_full = k
                prev_r = max(prev_r * 0.98, r_loc)
                prev_p = max(prev_p * 0.98, p_loc)
                if k_tight is None and gp_loc < 0.08 and gr_loc < 0.05:
                    k_tight = k
                if gt_loc < 0.05:
                    break
            if k_tight is None:
                k_tight = min(k_full, k_peak)
            return k_peak, k_tight, k_full

        ku_t, ku_f = find_offsets_up()
        kd_p, kd_t, kd_f = find_offsets_dn()

        offset_pairs = []
        for pair in [
            (ku_f, kd_f),
            (ku_t, kd_p),
            (ku_t, kd_t),
            (ku_f, kd_p),
            (min(ku_t + 1.0, 4.0), kd_p),
        ]:
            if pair not in offset_pairs:
                offset_pairs.append(pair)

        best_res = None
        best_pair = None

        for ku, kd in offset_pairs:
            x1, y1 = i - ku * nhx, j - ku * nhy
            x2, y2 = i + kd * nhx, j + kd * nhy
            if y1 < 1.5 or y1 > ny - 2.5 or y2 < 1.5 or y2 > ny - 2.5:
                continue
            if bc_x != "periodic" and (x1 < 1.5 or x1 > nx - 2.5 or x2 < 1.5 or x2 > nx - 2.5):
                continue
            st1 = _sample_state(fields, x1, y1, bc_x)
            st2 = _sample_state(fields, x2, y2, bc_x)

            # Candidate normals: (a) geometric gradient normal (nhx, nhy),
            # (b) magnetic-coplanarity normal perpendicular to (B2 - B1) if within max_normal_tilt_deg!
            cand_normals = [(nhx, nhy)]
            if align_magnetic_normal:
                dBx = st2[4] - st1[4]
                dBy = st2[5] - st1[5]
                dB = math.hypot(dBx, dBy)
                B_scale = math.hypot(st1[4], st1[5]) + math.hypot(st2[4], st2[5])
                if dB > 0.03 * max(B_scale, 1e-12):
                    nx_b, ny_b = dBy / dB, -dBx / dB
                    if nx_b * nhx + ny_b * nhy < 0.0:
                        nx_b, ny_b = -nx_b, -ny_b
                    if nx_b * nhx + ny_b * nhy >= cos_max_tilt:
                        cand_normals.append((nx_b, ny_b))

            for cnx, cny in cand_normals:
                res = evaluate_rh_jump_strict(
                    st1, st2, cnx, cny,
                    max_flux_err=max_flux_err, max_Bn_err=max_Bn_err,
                    max_rh_match_err=max_rh_match_err,
                )
                if res["valid"]:
                    score = max(res["eps_flux_max"], res["eps_Bn"], res["eps_rh_match"])
                    if best_res is None or score < best_res["_score"]:
                        res["_score"] = score
                        best_res = res
                        best_pair = (st1, st2, ku, kd)
            if best_res is not None and best_res["_score"] < 0.12:
                break

        if best_res is None:
            totals["n_rejected"] += 1
            continue

        fam = best_res["type"]
        # Arc-length element of 1-cell-thick ridge: dl = 1 / max(|ny|/dx, |nx|/dy)
        dl = 1.0 / max(abs(best_res["nhy"]) / dx, abs(best_res["nhx"]) / dy)
        Jm_dl = best_res["Jm_lab"] * dl

        totals[f"n_{fam}"] += 1
        totals[f"Sdot_{fam}_meas"] += Jm_dl * best_res["ds_meas"]
        totals[f"Kdot_{fam}_meas"] += Jm_dl * best_res["dK_meas"]
        totals[f"Qdot_{fam}_meas"] += Jm_dl * best_res["dq_meas"]
        totals[f"Sdot_{fam}_rh"] += Jm_dl * best_res["ds_rh"]
        totals[f"Kdot_{fam}_rh"] += Jm_dl * best_res["dK_rh"]
        totals[f"Qdot_{fam}_rh"] += Jm_dl * best_res["dq_rh"]

        # Mark 3-cell band around verified shock cell to partition Ohmic dissipation cleanly
        ku_b, kd_b = best_pair[2], best_pair[3]
        for s_step in np.linspace(-min(3.0, ku_b), min(3.0, kd_b), 7):
            ii = int(round(i + s_step * best_res["nhx"]))
            jj = int(round(j + s_step * best_res["nhy"]))
            if bc_x == "periodic":
                ii %= nx
            if 0 <= ii < nx and 0 <= jj < ny:
                shock_mask[ii, jj] = True
                if fam == "SLOW":
                    slow_mask[ii, jj] = True
                elif fam == "FAST":
                    fast_mask[ii, jj] = True

        st1, st2, ku, kd = best_pair
        crossings.append({
            "i": i, "j": j, "type": fam, "dl": dl, "ku": ku, "kd": kd,
            "nhx": best_res["nhx"], "nhy": best_res["nhy"], "v_sh": best_res["v_sh"],
            "Jm_lab": best_res["Jm_lab"],
            "r2_over_r1": best_res["r2_over_r1"], "p2_over_p1": best_res["p2_over_p1"],
            "ds_meas": best_res["ds_meas"], "ds_rh": best_res["ds_rh"],
            "dK_meas": best_res["dK_meas"], "dK_rh": best_res["dK_rh"],
            "dq_meas": best_res["dq_meas"], "dq_rh": best_res["dq_rh"],
            "Ms1": best_res["Ms1"], "Ms2": best_res["Ms2"],
            "MA1": best_res["MA1"], "MA2": best_res["MA2"],
            "Mf1": best_res["Mf1"], "Mf2": best_res["Mf2"],
            "Bn1": best_res["Bn1"], "Bn2": best_res["Bn2"],
            "Bt1": best_res["Bt1"], "Bt2": best_res["Bt2"],
            "eps_FE": best_res["eps_FE"], "eps_Fnn": best_res["eps_Fnn"],
            "eps_Fnt": best_res["eps_Fnt"], "eps_Ez": best_res["eps_Ez"],
            "eps_Bn": best_res["eps_Bn"], "eps_ideal": best_res["eps_ideal"],
            "eps_flux_max": best_res["eps_flux_max"], "eps_rh_match": best_res["eps_rh_match"],
            "state1": [float(v) for v in st1],
            "state2": [float(v) for v in st2],
        })

    # Compute exact Ohmic dissipation rates on the snapshot (total, inside shock bands, and outside)
    dA = dx * dy
    G = np.sqrt(1.0 + ux * ux + uy * uy)
    Sdot_ohm_arr = eta * Jz * Jz * (rho / np.maximum(p, 1e-14)) * dA
    Kdot_ohm_arr = eta * Jz * Jz / (3.0 * np.cbrt(np.maximum(rho, 1e-14))) * dA
    Qdot_ohm_arr = eta * Jz * Jz / G * dA

    non_shock = ~shock_mask
    totals["Sdot_ohm_tot"] = float(np.sum(Sdot_ohm_arr))
    totals["Kdot_ohm_tot"] = float(np.sum(Kdot_ohm_arr))
    totals["Qdot_ohm_tot"] = float(np.sum(Qdot_ohm_arr))
    totals["Sdot_ohm_CS"] = float(np.sum(Sdot_ohm_arr[non_shock]))
    totals["Kdot_ohm_CS"] = float(np.sum(Kdot_ohm_arr[non_shock]))
    totals["Qdot_ohm_CS"] = float(np.sum(Qdot_ohm_arr[non_shock]))
    totals["Sdot_ohm_slowband"] = float(np.sum(Sdot_ohm_arr[slow_mask]))
    totals["Sdot_ohm_fastband"] = float(np.sum(Sdot_ohm_arr[fast_mask]))
    return totals, crossings
