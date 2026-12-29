#!/usr/bin/env python3
"""
Verification script for PC-003192 (Revision addressing Issue #11906 reviewer points 1-3):
Energy partition and outflow in relativistic collisionless pair reconnection.

Uses ONLY Python standard library + numpy + scipy. No network access.
Deterministic. Cleanly separates:
  PART I  -- Exact fluid-level RMHD conservation laws, exact asymptotics (including
             the 11/18 correction to Lyubarsky 2005 Eq. A33 and the general-Gamma_ad
             strong-guide-field theorem), exact analytical reconnection-rate ceiling
             R_max(sigma_h, b_g), exact parametric open-exhaust conservation bounds,
             and exact Diagnostic A <-> B mapping (ZERO free parameters).
  PART II -- Calibrated phenomenological 3D closure model (explicitly listing every
             assumed closure law and calibrated constant, separating single-anchor
             calibration from out-of-sample benchmarks, removing the flawed Boris
             orbit spectral-index routine and the ad-hoc 1.3 equipartition multiplier,
             and honestly reporting the b_g = 2 discrepancy with Werner & Uzdensky 2017).
"""

import time
import numpy as np
from scipy.optimize import root, brentq, minimize_scalar
from scipy.integrate import quad, dblquad
from scipy.special import kn


# ==============================================================================
# 0. Exact Relativistic Maxwell-Juttner (Synge) Equation of State
# ==============================================================================
def synge_h(theta):
    """Exact specific enthalpy h(theta) = K_3(1/theta) / K_2(1/theta) in units of mc^2."""
    if theta <= 1e-6:
        return 1.0 + 2.5 * theta + 1.875 * theta**2 - 1.875 * theta**3
    if theta >= 1e4:
        return 4.0 * theta + 0.5 / theta
    x = 1.0 / theta
    if x > 500.0:
        return 1.0 + 2.5 * theta + 1.875 * theta**2
    return float(kn(3, x) / kn(2, x))


def inv_synge_h(h):
    """Inverse of synge_h(theta) = h."""
    if h <= 1.0 + 1e-12:
        return 0.0
    if h > 4e4:
        return h / 4.0
    return float(brentq(lambda th: synge_h(th) - h, 1e-10, max(1.0, h)))


def synge_cs2(theta):
    """Exact sound speed squared c_s^2 = (dp/de)_s = (Gamma_synge * theta) / h(theta)."""
    if theta <= 1e-6:
        return (5.0 / 3.0) * theta / synge_h(theta)
    # Exact thermodynamic identity: dh/dtheta = c_p, c_v = c_p - 1, Gamma_ad = c_p / c_v
    eps = max(1e-7 * theta, 1e-10)
    dh_dth = (synge_h(theta + eps) - synge_h(theta - eps)) / (2.0 * eps)
    gam_ad = dh_dth / (dh_dth - 1.0)
    return float(gam_ad * theta / synge_h(theta))


def eos_w(rho, p, eos='gamma43'):
    if eos == 'gamma43':
        return rho + 4.0 * p
    elif eos == 'gamma53':
        return rho + 2.5 * p
    elif eos == 'synge':
        if rho <= 0.0 or p < 0.0:
            return np.nan
        return rho * synge_h(p / rho)
    raise ValueError(f"Unknown EOS: {eos}")


def eos_cs2(rho, p, w, eos='gamma43'):
    if p <= 0.0:
        return 0.0
    if eos == 'gamma43':
        return (4.0 / 3.0) * p / w
    elif eos == 'gamma53':
        return (5.0 / 3.0) * p / w
    elif eos == 'synge':
        return synge_cs2(p / rho)
    raise ValueError(f"Unknown EOS: {eos}")


# ==============================================================================
# PART I, SECTION 1: Exact Covariant Relativistic Guide-Field Petschek (RD + SS)
# ==============================================================================
def get_b4_clean(G, v_vec, B_vec):
    """Magnetic 4-vector b^mu and strictly positive invariant b^2 = B^2/G^2 + (v.B)^2."""
    vdotB = float(np.dot(v_vec, B_vec))
    b0 = G * vdotB
    b_vec = B_vec / G + b0 * v_vec
    b2 = float(np.dot(B_vec, B_vec)) / (G * G) + vdotB * vdotB
    return b0, b_vec, b2


def verify_8eq_jumps_and_evolutionary(info, eos='gamma43'):
    """
    Independently verify ALL 8 jump conditions across the RD (State 1 -> State 2),
    ALL 8 jump conditions across the SS (State 2 -> State 3), and the exact
    covariant Lichnerowicz slow-shock evolutionary inequalities:
      upstream of SS:   a_s2^2 < (u_2.n_s)^2 < a_A2^2
      downstream of SS: (u_3.n_s)^2 < a_s3^2
    where a_A^2 = (b.n)^2/(w+b^2) and a_s^2 is the slow root of
      w*(1 - c_s^2)*X^2 - (w*c_s^2 + b^2)*X + c_s^2*(b.n)^2 = 0.
    """
    psi_r, psi_s = info['psi_r'], info['psi_s']
    n_r = np.array([-np.sin(psi_r), np.cos(psi_r), 0.0])
    t_r = np.array([np.cos(psi_r), np.sin(psi_r), 0.0])
    n_s = np.array([-np.sin(psi_s), np.cos(psi_s), 0.0])
    t_s = np.array([np.cos(psi_s), np.sin(psi_s), 0.0])

    def jump_fluxes(rho, p, w, G, v, B, E, n_hat, t_hat):
        u = G * v
        un = float(np.dot(u, n_hat))
        b0, bvec, b2 = get_b4_clean(G, v, B)
        bn4 = float(np.dot(bvec, n_hat))
        T0n = (w + b2) * G * un - b0 * bn4
        Tvn = (w + b2) * u * un + (p + 0.5 * b2) * n_hat - bvec * bn4
        return np.array([
            rho * un,
            float(np.dot(B, n_hat)),
            float(np.dot(E, t_hat)),
            E[2],
            T0n,
            float(np.dot(Tvn, n_hat)),
            float(np.dot(Tvn, t_hat)),
            Tvn[2],
        ])

    F1_rd = jump_fluxes(info['rho1'], info['p1'], info['w1'], info['G1'], info['v1'], info['B1'], info['E1'], n_r, t_r)
    F2_rd = jump_fluxes(info['rho1'], info['p1'], info['w1'], info['G2'], info['v2'], info['B2'], info['E2'], n_r, t_r)
    rd_8eq_res = float(np.max(np.abs(F2_rd - F1_rd) / np.maximum(np.maximum(np.abs(F1_rd), np.abs(F2_rd)), 1e-12)))

    F2_ss = jump_fluxes(info['rho1'], info['p1'], info['w1'], info['G2'], info['v2'], info['B2'], info['E2'], n_s, t_s)
    F3_ss = jump_fluxes(info['rho3'], info['p3'], info['w3'], info['G3'], info['v3'], info['B3'], info['E3'], n_s, t_s)
    ss_8eq_res = float(np.max(np.abs(F3_ss - F2_ss) / np.maximum(np.maximum(np.abs(F2_ss), np.abs(F3_ss)), 1e-12)))

    def wave_a2(rho, p, w, G, v, B, n_hat):
        u = G * v
        a2 = float(np.dot(u, n_hat))**2
        _, bvec, b2 = get_b4_clean(G, v, B)
        Bk2 = float(np.dot(bvec, n_hat))**2
        cs2 = eos_cs2(rho, p, w, eos=eos)
        aA2 = Bk2 / (w + b2)
        qa = w * (1.0 - cs2)
        qb = -(w * cs2 + b2)
        qc = cs2 * Bk2
        disc = max(0.0, qb**2 - 4.0 * qa * qc)
        as2 = (-qb - np.sqrt(disc)) / (2.0 * qa)
        return a2, as2, aA2

    a2_2, as2_2, aA2_2 = wave_a2(info['rho1'], info['p1'], info['w1'], info['G2'], info['v2'], info['B2'], n_s)
    a2_3, as2_3, _ = wave_a2(info['rho3'], info['p3'], info['w3'], info['G3'], info['v3'], info['B3'], n_s)
    ev_up = (as2_2 < a2_2 < aA2_2)
    ev_dn = (a2_3 < as2_3)
    return rd_8eq_res, ss_8eq_res, (ev_up and ev_dn)


def solve_petschek_rd_ss(sigma_h, b_g, v_in=0.1, theta_0=0.0, eos='gamma43', guess=None):
    """
    Exact covariant relativistic guide-field Petschek Rotational Discontinuity (RD)
    + Slow Shock (SS) solver in Heaviside-Lorentz units (w_1 = 1, c = 1, B_0 = sqrt(sigma_h)).
    """
    if eos == 'gamma43':
        h0 = 1.0 + 4.0 * theta_0
    elif eos == 'gamma53':
        h0 = 1.0 + 2.5 * theta_0
    else:
        h0 = synge_h(theta_0)
    rho1 = 1.0 / h0
    p1 = theta_0 / h0
    w1 = 1.0
    B0 = np.sqrt(sigma_h)
    Bg = b_g * B0
    G1 = 1.0 / np.sqrt((1.0 - v_in) * (1.0 + v_in))
    v1_vec = np.array([0.0, -v_in, 0.0])
    u1_vec = G1 * v1_vec

    def rd_state2(psi_r, phi_rot):
        s_r, c_r = np.sin(psi_r), np.cos(psi_r)
        A = (B0 / G1) * s_r
        K = G1 * c_r
        C = G1 * v_in * c_r
        W0 = w1 + (B0**2 + Bg**2) / (G1**2)
        qa = K**2 - C**2
        qb = -2.0 * K * A
        qc = A**2 - C**2 * W0
        disc = qb**2 - 4.0 * qa * qc
        if disc < 0.0:
            return None
        By1 = (-qb + np.sqrt(disc)) / (2.0 * qa)
        B1_vec = np.array([B0, By1, Bg])
        b0_1, b1_vec, b1_sq = get_b4_clean(G1, v1_vec, B1_vec)
        E_tot1 = w1 + b1_sq
        sqE = np.sqrt(E_tot1)

        n_r = np.array([-s_r, c_r, 0.0])
        t_r = np.array([c_r, s_r, 0.0])
        z_hat = np.array([0.0, 0.0, 1.0])

        q0 = G1 + b0_1 / sqE
        q_vec = u1_vec + b1_vec / sqE
        q_norm = np.sqrt(w1 / E_tot1)
        U0 = q0 / q_norm
        U_vec = q_vec / q_norm

        ud1 = float(np.dot(U_vec, b1_vec))
        b0_1p = U0 * b0_1 - ud1
        b1_p = b1_vec + (ud1 / (U0 + 1.0) - b0_1) * U_vec
        bn1p = float(np.dot(b1_p, n_r))
        bt1p = float(np.dot(b1_p, t_r))
        bz1p = float(b1_p[2])

        cp, sp = np.cos(phi_rot), np.sin(phi_rot)
        b2_p = bn1p * n_r + (bt1p * cp - bz1p * sp) * t_r + (bt1p * sp + bz1p * cp) * z_hat
        ud2 = float(np.dot(U_vec, b2_p))
        b0_2 = U0 * b0_1p + ud2
        b2_vec = b2_p + (ud2 / (U0 + 1.0) + b0_1p) * U_vec

        G2 = q0 - b0_2 / sqE
        u2_vec = q_vec - b2_vec / sqE
        v2_vec = u2_vec / G2
        B2_vec = G2 * (b2_vec - b0_2 * v2_vec)
        E2_vec = -np.cross(v2_vec, B2_vec)
        return {
            'By1': By1, 'B1': B1_vec, 'E1': -np.cross(v1_vec, B1_vec),
            'G2': G2, 'u2': u2_vec, 'v2': v2_vec, 'B2': B2_vec, 'E2': E2_vec,
            'b0_2': b0_2, 'b2_vec': b2_vec, 'b2_sq': b1_sq, 'n_r': n_r, 't_r': t_r
        }

    def eval_system(x, tight_p_scale=True):
        if np.any(np.abs(x) > 45.0):
            return np.full(4, 1e6), None
        tr = np.exp(x[0])
        psi_r = np.arctan(tr)
        phi_rot = x[1]
        ratio_ts = 1.0 / (1.0 + np.exp(-x[2]))
        ts = tr * ratio_ts
        psi_s = np.arctan(ts)
        p3 = p1 + np.exp(x[3])

        st2 = rd_state2(psi_r, phi_rot)
        if st2 is None:
            return np.full(4, 1e5), None

        s_s, c_s = np.sin(psi_s), np.cos(psi_s)
        n_s = np.array([-s_s, c_s, 0.0])
        t_s = np.array([c_s, s_s, 0.0])

        B2n = float(np.dot(st2['B2'], n_s))
        E2t = float(np.dot(st2['E2'], t_s))
        u2n = float(np.dot(st2['u2'], n_s))
        if B2n <= 1e-18 or u2n >= -1e-18:
            return np.full(4, 1e4), None

        By3 = B2n / c_s
        vx3 = v_in * B0 / By3
        if not (1e-12 < vx3 < 1.0 - 1e-15):
            return np.full(4, 1e4), None
        G3 = 1.0 / np.sqrt((1.0 - vx3) * (1.0 + vx3))
        Bz3 = E2t / (vx3 * s_s)
        u3n = -G3 * vx3 * s_s
        rho3 = rho1 * u2n / u3n
        if rho3 <= 0.0:
            return np.full(4, 1e4), None
        w3 = eos_w(rho3, p3, eos=eos)

        v3_vec = np.array([vx3, 0.0, 0.0])
        u3_vec = np.array([G3 * vx3, 0.0, 0.0])
        B3_vec = np.array([0.0, By3, Bz3])
        E3_vec = -np.cross(v3_vec, B3_vec)

        b0_2, b2_vec, b2_sq = st2['b0_2'], st2['b2_vec'], st2['b2_sq']
        b0_3, b3_vec, b3_sq = get_b4_clean(G3, v3_vec, B3_vec)
        b2n_4 = float(np.dot(b2_vec, n_s))
        b3n_4 = float(np.dot(b3_vec, n_s))

        F2 = np.array([
            (w1 + b2_sq) * st2['G2'] * u2n - b0_2 * b2n_4,
            *((w1 + b2_sq) * st2['u2'] * u2n + (p1 + 0.5 * b2_sq) * n_s - b2_vec * b2n_4)
        ])
        F3 = np.array([
            (w3 + b3_sq) * G3 * u3n - b0_3 * b3n_4,
            *((w3 + b3_sq) * u3_vec * u3n + (p3 + 0.5 * b3_sq) * n_s - b3_vec * b3n_4)
        ])
        F2_nt = np.array([F2[0], F2[1]*n_s[0] + F2[2]*n_s[1], F2[1]*t_s[0] + F2[2]*t_s[1], F2[3]])
        F3_nt = np.array([F3[0], F3[1]*n_s[0] + F3[2]*n_s[1], F3[1]*t_s[0] + F3[2]*t_s[1], F3[3]])
        if tight_p_scale:
            sc = np.array([max(abs(F2_nt[0]), 1e-12), max(p3, 1e-8), max(abs(F2_nt[2]), 1e-12), max(abs(F2_nt[3]), 1e-12)])
        else:
            sc = np.maximum(np.maximum(np.abs(F2_nt), np.abs(F3_nt)), 1e-12)
        res_vec = (F3_nt - F2_nt) / sc
        raw_rel = np.max(np.abs(F3_nt - F2_nt) / np.maximum(np.maximum(np.abs(F2_nt), np.abs(F3_nt)), 1e-12))

        info = {
            'psi_r': psi_r, 'psi_s': psi_s, 'phi_rot': phi_rot,
            'rho1': rho1, 'p1': p1, 'w1': w1, 'B0': B0, 'Bg': Bg, 'v_in': v_in, 'G1': G1,
            'B1': st2['B1'], 'E1': st2['E1'], 'v1': v1_vec,
            'G2': st2['G2'], 'v2': st2['v2'], 'B2': st2['B2'], 'E2': st2['E2'],
            'rho3': rho3, 'p3': p3, 'w3': w3, 'G3': G3, 'v3': v3_vec, 'B3': B3_vec, 'E3': E3_vec,
            'raw_rel_res': float(raw_rel), 'tight_res': float(np.max(np.abs(res_vec)))
        }
        return res_vec, info

    if guess is None:
        X = b_g**2 * sigma_h
        tr_g = min(0.8, v_in * (b_g**2 + 1.0 / (2.0 * sigma_h)) / np.sqrt(1.0 + b_g**2))
        psi_r_g = np.arctan(tr_g)
        phis = np.linspace(0.0, 2.0 * np.pi, 721)
        best_p, best_v = 0.1, 1e99
        for ph in phis:
            st = rd_state2(psi_r_g, ph)
            if st is not None and st['B2'][2] > 0.0 and abs(st['B2'][0]) < best_v:
                best_v = abs(st['B2'][0])
                best_p = ph
        rphi = root(lambda a: rd_state2(psi_r_g, a[0])['B2'][0], [best_p])
        phi_g = float(rphi.x[0]) if rphi.success else best_p
        rat = 1.0 / 3.0 if X > 2.0 else 0.85
        if b_g > 0.5:
            rat = max(0.005, min(0.5, 0.08 / (b_g**2)))
        dp3_g = max(1e-6, (B0**2 / 3.0) / (1.0 + X))
        guess = np.array([np.log(tr_g), phi_g, np.log(rat / (1.0 - rat)), np.log(dp3_g)])

    sol = root(lambda x: eval_system(x, True)[0], guess, method='hybr', tol=1e-13, options={'eps': 1e-8})
    rv, info = eval_system(sol.x, True)
    if (info is None) or (info['raw_rel_res'] > 1e-8):
        sol2 = root(lambda x: eval_system(x, False)[0], sol.x if info is not None else guess, method='lm', tol=1e-14)
        rv2, info2 = eval_system(sol2.x, False)
        if info2 is not None and (info is None or info2['raw_rel_res'] < info['raw_rel_res']):
            sol, info = sol2, info2
    if info is None:
        return None

    tr = np.tan(info['psi_r'])
    ts = np.tan(info['psi_s'])
    dt = tr - ts

    def eflux(w, rho, G, v, B, E):
        S = np.cross(E, B)
        return {
            'T0x': w * G**2 * v[0] + S[0],
            'F_mass': rho * G * v[0],
            'F_tot_mat': w * G**2 * v[0],
            'F_net_mat': (w * G - rho) * G * v[0],
            'S_g': E[1] * B[2],
            'S_rec': -E[2] * B[1],
        }

    ef2 = eflux(w1, rho1, info['G2'], info['v2'], info['B2'], info['E2'])
    ef3 = eflux(info['w3'], info['rho3'], info['G3'], info['v3'], info['B3'], info['E3'])
    S1 = np.cross(info['E1'], info['B1'])
    F_in_tot = -(w1 * G1**2 * (-v_in) + S1[1]) + S1[0] * tr
    F_in_mass = rho1 * G1 * v_in
    F_in_B0 = v_in * B0**2
    F_in_Bg = v_in * Bg**2
    F_in_mat_net = (w1 * G1 - rho1) * G1 * v_in

    F_out_tot = ef3['T0x'] * ts + ef2['T0x'] * dt
    F_out_mass = ef3['F_mass'] * ts + ef2['F_mass'] * dt
    F_out_tot_mat = ef3['F_tot_mat'] * ts + ef2['F_tot_mat'] * dt
    F_out_net_mat = ef3['F_net_mat'] * ts + ef2['F_net_mat'] * dt
    F_out_Sg = ef3['S_g'] * ts + ef2['S_g'] * dt

    rd_8eq, ss_8eq, ev_ok = verify_8eq_jumps_and_evolutionary(info, eos=eos)
    info['x_sol'] = sol.x
    info['rd_8eq_res'] = rd_8eq
    info['ss_8eq_res'] = ss_8eq
    info['ev_ok'] = ev_ok
    info['fluxes'] = {
        'f2': (ef2['F_net_mat'] * dt) / F_in_B0,
        'f3': (ef3['F_net_mat'] * ts) / F_in_B0,
        'f_mat': (F_out_net_mat - F_in_mat_net) / F_in_B0,
        'dSg': (F_out_Sg - F_in_Bg) / F_in_B0,
        'm3': (ef3['F_mass'] * ts) / F_out_mass,
        'ps_pr': ts / tr,
        'G_mass_avg': (ef3['F_mass'] * ts * info['G3'] + ef2['F_mass'] * dt * info['G2']) / F_out_mass,
        'sig_y_out_tot': F_out_Sg / F_out_tot_mat,
        'err_E_glob': abs(F_out_tot - F_in_tot) / F_in_tot,
        'err_M_glob': abs(F_out_mass - F_in_mass) / F_in_mass,
        'err_Bz_glob': abs(info['E3'][1] * ts + info['E2'][1] * dt - v_in * Bg) / max(v_in * Bg, 1e-12),
    }
    return info


def sweep_petschek_bg(sigma_h, bgs_target, v_in=0.1, theta_0=0.0, eos='gamma43'):
    b_anchor = min(max(0.5 / np.sqrt(sigma_h), min(bgs_target)), max(bgs_target))
    r_anchor = solve_petschek_rd_ss(sigma_h, b_anchor, v_in=v_in, theta_0=theta_0, eos=eos)
    assert r_anchor is not None and r_anchor['raw_rel_res'] < 1e-9

    def cont(b0, x0, targets):
        out = {}
        b_cur, x_cur = b0, x0.copy()
        b_prev, x_prev = None, None
        for bt in targets:
            n_st = max(1, int(np.ceil(abs(np.log(bt / b_cur)) / np.log(1.06))))
            for bi in np.geomspace(b_cur, bt, n_st + 1)[1:]:
                if abs(bi - b_cur) < 1e-15:
                    continue
                if x_prev is not None and abs(b_cur - b_prev) > 1e-15:
                    g = x_cur + (x_cur - x_prev) * (np.log(bi / b_cur) / np.log(b_cur / b_prev))
                else:
                    g = x_cur
                r = solve_petschek_rd_ss(sigma_h, bi, v_in=v_in, theta_0=theta_0, eos=eos, guess=g)
                if r is None or r['raw_rel_res'] > 1e-8:
                    r = solve_petschek_rd_ss(sigma_h, bi, v_in=v_in, theta_0=theta_0, eos=eos, guess=x_cur)
                assert r is not None and r['raw_rel_res'] < 1e-7, f"Failed at sig={sigma_h}, bg={bi}"
                b_prev, x_prev = b_cur, x_cur
                b_cur, x_cur = bi, r['x_sol']
            out[bt] = r if abs(bt - b_anchor) > 1e-15 else r_anchor
        return out

    res = {}
    low = sorted([b for b in bgs_target if b < b_anchor], reverse=True)
    high = sorted([b for b in bgs_target if b >= b_anchor])
    if low:
        res.update(cont(b_anchor, r_anchor['x_sol'], low))
    if high:
        res.update(cont(b_anchor, r_anchor['x_sol'], high))
    return res


# ==============================================================================
# PART I, SECTION 2: Warm-Upstream Goodbred-Liu & Local Rate Ceiling R_max
# ==============================================================================
def R_max_local(sigma_h, b_g, n_mode='compressible'):
    """
    Zero-free-parameter microscale-embedded local max reconnection rate ceiling.
      n_mode='compressible':   n_1'/n_0' = (1-S^2)/(1+S^2) (Goodbred & Liu 2022)
      n_mode='incompressible': n_1'/n_0' = 1 (Liu et al. 2017; exact B_z=const)
    Both yield the identical sigma_h -> inf asymptote and differ by <3.8% at sigma_h>=10.
    """
    def neg_rate(S):
        fB = (1.0 - S**2) / (1.0 + S**2)
        n_rat = fB if n_mode == 'compressible' else 1.0
        sm = sigma_h * (fB**2) / n_rat
        sgm = sigma_h * (b_g**2) / n_rat
        v_out = np.sqrt((1.0 - S**2) * sm / (1.0 + (1.0 - S**2) * sm + sgm))
        return -S * fB * v_out
    res = minimize_scalar(neg_rate, bounds=(1e-6, 0.99999), method='bounded')
    return float(-res.fun), float(res.x)


R_INF_0, S_INF_0 = R_max_local(1e10, 0.0)


def goodbred_liu_warm_pressure(sigma_h_m, n3_over_n1, theta_0=0.0):
    """
    Exact warm-upstream Goodbred & Liu (2022) X-line pressure ratio 8*pi*P_yy/B_xm^2:
      - 1D Jensen upper bound (reduces identically to Goodbred & Liu Eq. 14 at theta_0=0)
      - 3D isotropic closure using exact Synge EOS (4x tighter at high sigma_h, exact Delta P->0 as sigma_h->0)
    """
    h0 = synge_h(theta_0)
    Gz = np.sqrt(1.0 + sigma_h_m / n3_over_n1)
    P_1d = (2.0 / sigma_h_m) * n3_over_n1 * ((1.0 + sigma_h_m) / Gz - Gz / (h0**2 * (1.0 + sigma_h_m)))
    h3 = h0 * (1.0 + sigma_h_m) / Gz
    th3 = inv_synge_h(h3)
    P_3d_iso = (2.0 / sigma_h_m) * n3_over_n1 * (th3 / h0)
    P_up = 2.0 * theta_0 / (h0 * sigma_h_m)
    return Gz, P_1d, P_3d_iso, P_up


# ==============================================================================
# PART I, SECTION 3: Exact Parametric Open-Exhaust Solver & Diagnostics A/B
# ==============================================================================
def solve_open_exhaust_parametric(sigma_h, b_g, f_xy, eta_mom, xi_anis, theta_0=0.0):
    """
    Exact numerical solution of the 3x3 macroscopic open-exhaust conservation system
    for arbitrary parametric inputs (f_xy, eta_mom, xi_anis):
      (1) Exact energy-flux conservation
      (2) Transverse y-virial balance with anisotropy xi_anis = (<Bx^2>-<By^2>)/(<Bx^2>+<By^2>)
      (3) Bulk x-momentum balance with coherent fraction eta_mom
    """
    h0 = synge_h(theta_0)
    f_mom = eta_mom * f_xy
    f_P_eff = 1.0 - xi_anis * (1.0 - f_xy)

    def res(x):
        G = 1.0 + np.exp(x[0])
        r = np.exp(x[1])
        th = np.exp(x[2])
        h = synge_h(th)
        eq1 = (G * (h / h0) - 1.0 + (G * r - 1.0) * sigma_h * b_g**2 - f_xy * sigma_h) / (1.0 + sigma_h)
        eq2 = (2.0 * r * (th / h0) + r**2 * sigma_h * b_g**2 - (sigma_h * (f_P_eff + b_g**2) + 2.0 * theta_0 / h0)) / (sigma_h * (f_P_eff + b_g**2) + 1.0)
        eq3 = ((r * (h / h0) + r**2 * sigma_h * b_g**2) * (G**2 - 1.0) - f_mom * sigma_h) / (f_mom * sigma_h + 1.0)
        return np.array([eq1, eq2, eq3])

    G_g = np.sqrt(1.0 + f_mom / max(2.0 * f_P_eff + b_g**2, 0.1))
    r_g = 1.0 + 0.5 * f_P_eff / (0.2 + b_g**2)
    th_g = max(0.05, 0.25 * f_xy * sigma_h * h0 / (G_g * (1.0 + 0.5 * b_g**2)))
    sol = root(res, [np.log(max(G_g - 1.0, 1e-6)), np.log(r_g), np.log(th_g)], method='hybr', tol=1e-13)
    if (not sol.success) or (np.max(np.abs(sol.fun)) > 1e-10):
        sol = root(res, sol.x, method='lm', tol=1e-14)
    max_res = float(np.max(np.abs(sol.fun)))
    assert max_res < 1e-11, f"3x3 exhaust residual {max_res} at sigma_h={sigma_h}, b_g={b_g}"

    G = 1.0 + np.exp(sol.x[0])
    r = np.exp(sol.x[1])
    th = np.exp(sol.x[2])
    h = synge_h(th)
    u_out = np.sqrt(G**2 - 1.0)
    beta_out = u_out / G
    g_com = h - th
    g_lab = G * h - th / G

    f_Sperp = 1.0 - f_xy
    f_dSg = (G * r - 1.0) * b_g**2
    f_pl = (G * h / h0 - 1.0) / sigma_h
    f_bulk_cov = (G - 1.0) * (h / h0) / sigma_h
    f_int_cov = (h / h0 - 1.0) / sigma_h
    sum_err = abs((f_Sperp + f_dSg + f_bulk_cov + f_int_cov) - 1.0)
    assert sum_err < 1e-12, f"Flux sum error {sum_err}"

    return {
        'res': max_res, 'sum_err': sum_err,
        'f_xy': f_xy, 'xi_anis': xi_anis,
        'G_out': G, 'u_out': u_out, 'beta_out': beta_out,
        'r_comp': r, 'th_eff': th, 'h_ds': h, 'g_com': g_com, 'g_lab': g_lab,
        'f_Sperp': f_Sperp, 'f_dSg': f_dSg, 'f_pl': f_pl,
        'f_bulk_cov': f_bulk_cov, 'f_int_cov': f_int_cov,
        'f_bulk_of_pl_cov': f_bulk_cov / f_pl,
        'eq_unw': f_pl / (f_pl + f_Sperp + b_g**2 + f_dSg),
    }


def solve_diagnostic_A(g_com_target, p_nt, g_cut):
    """
    Diagnostic A: C^1-tangent-matched Maxwell-Juttner core + exponential-cutoff
    kinetic-energy power-law tail f_tail(x) ~ x^(-p_nt) exp(-x/x_cut), x = gamma - 1.
    Given (g_com_target, p_nt, g_cut), closes particle number & energy with zero extra params.
    """
    x_cut = max(g_cut - 1.0, 1.0)
    x_target = g_com_target - 1.0

    def find_x_inj(th):
        def eq(x):
            return x / (1.0 + x) + 0.5 + 0.5 * x / (x + 2.0) + p_nt - x * (1.0 / th - 1.0 / x_cut)
        if th >= x_cut * 0.99:
            return x_cut
        x_hi = max(10.0 * th, (3.0 + p_nt) * th / max(1.0 - th / x_cut, 1e-4) + 2.0)
        while eq(x_hi) > 0.0:
            x_hi *= 2.0
        return float(brentq(eq, 1e-12, x_hi))

    def eval_th(th):
        x_inj = find_x_inj(th)
        x_ref = min(x_inj, max(1e-6, 2.0 * th))
        def f_core(x):
            return (1.0 + x) * np.sqrt(max(0.0, x * (x + 2.0))) * np.exp(-(x - x_ref) / th)
        f_join = f_core(x_inj)
        def f_tail(x):
            return f_join * (x / x_inj)**(-p_nt) * np.exp(-(x - x_inj) / x_cut)

        N_core, _ = quad(lambda t: 2.0 * x_inj * t * f_core(x_inj * t * t), 0.0, 1.0, limit=120)
        E_core, _ = quad(lambda t: 2.0 * (x_inj**2) * (t**3) * f_core(x_inj * t * t), 0.0, 1.0, limit=120)
        u_max = np.log((x_inj + 40.0 * x_cut) / x_inj)
        N_tail, _ = quad(lambda u: x_inj * np.exp(u) * f_tail(x_inj * np.exp(u)), 0.0, u_max, limit=150)
        E_tail, _ = quad(lambda u: (x_inj * np.exp(u))**2 * f_tail(x_inj * np.exp(u)), 0.0, u_max, limit=150)
        u_mj = np.log((x_inj + 40.0 * th) / x_inj)
        N_mjw, _ = quad(lambda u: x_inj * np.exp(u) * f_core(x_inj * np.exp(u)), 0.0, u_mj, limit=120)
        E_mjw, _ = quad(lambda u: (x_inj * np.exp(u))**2 * f_core(x_inj * np.exp(u)), 0.0, u_mj, limit=120)

        N_tot = N_core + N_tail
        E_tot = E_core + E_tail
        return {
            'th': th, 'g_inj': 1.0 + x_inj, 'g_mean': 1.0 + E_tot / N_tot,
            'eta_N_thr': N_tail / N_tot, 'eta_E_thr': E_tail / E_tot,
            'eta_N_exc': max(0.0, (N_tail - N_mjw) / N_tot),
            'eta_E_exc': max(0.0, (E_tail - E_mjw) / E_tot),
        }

    th_lo = max(1e-5, 0.02 * x_target)
    th_hi = min(0.95 * x_cut, max(0.5, 0.8 * x_target))
    while eval_th(th_lo)['g_mean'] > g_com_target and th_lo > 1e-8:
        th_lo *= 0.25
    while eval_th(th_hi)['g_mean'] < g_com_target and th_hi < 0.98 * x_cut:
        th_hi = min(0.98 * x_cut, th_hi * 2.0)
    th_sol = brentq(lambda th: eval_th(th)['g_mean'] - g_com_target, th_lo, th_hi, xtol=1e-10)
    out = eval_th(th_sol)
    assert abs(out['g_mean'] - g_com_target) / g_com_target < 1e-7
    return out


def solve_diagnostic_B_kappa(g_com_target, p_nt, g_cut):
    """
    Diagnostic B (Hoshino 2023/2024): Relativistic kappa distribution with kappa = p_nt + 1
    and exponential cutoff g_cut, solving uniquely for theta_k so <gamma> == g_com_target.
    """
    kap = p_nt + 1.0

    def eval_k(th_k):
        def fk(g):
            return g * np.sqrt(max(0.0, g**2 - 1.0)) * (1.0 + (g - 1.0) / (kap * th_k))**(-(kap + 1.0)) * np.exp(-g / g_cut)
        def fmj(g):
            return g * np.sqrt(max(0.0, g**2 - 1.0)) * np.exp(-(g - 1.0) / th_k)
        u_max = np.log(1.0 + 40.0 * g_cut / th_k)
        N_k, _ = quad(lambda u: th_k * np.exp(u) * fk(1.0 + th_k * (np.exp(u) - 1.0)), 0.0, u_max, limit=150)
        E_k, _ = quad(lambda u: th_k**2 * (np.exp(u) - 1.0) * np.exp(u) * fk(1.0 + th_k * (np.exp(u) - 1.0)), 0.0, u_max, limit=150)
        u_mj = np.log(1.0 + 40.0)
        N_m, _ = quad(lambda u: th_k * np.exp(u) * fmj(1.0 + th_k * (np.exp(u) - 1.0)), 0.0, u_mj, limit=120)
        E_m, _ = quad(lambda u: th_k**2 * (np.exp(u) - 1.0) * np.exp(u) * fmj(1.0 + th_k * (np.exp(u) - 1.0)), 0.0, u_mj, limit=120)
        return {
            'kap': kap, 'th_k': th_k, 'g_mean': 1.0 + E_k / N_k,
            'eps_den': max(0.0, 1.0 - N_m / N_k),
            'eps_ene': max(0.0, 1.0 - E_m / E_k),
        }

    th_lo = max(1e-4, 0.01 * (g_com_target - 1.0))
    th_hi = max(0.5, 0.65 * (g_com_target - 1.0))
    while eval_k(th_lo)['g_mean'] > g_com_target and th_lo > 1e-6:
        th_lo *= 0.3
    while eval_k(th_hi)['g_mean'] < g_com_target and th_hi < 1e4:
        th_hi *= 2.0
    th_sol = brentq(lambda th: eval_k(th)['g_mean'] - g_com_target, th_lo, th_hi, xtol=1e-10)
    out = eval_k(th_sol)
    assert abs(out['g_mean'] - g_com_target) / g_com_target < 1e-7
    return out


# ==============================================================================
# PART II: Calibrated Phenomenological 3D Closure Model
# ==============================================================================
# Single-anchor calibration of eta_3D on Zhang et al. (2023) sigma=30, b_g=0.1 (beta_rec=0.063):
ETA_3D_CAL = 0.063 / R_max_local(30.0, 0.1)[0]


def beta_rec_3d_cal(sigma_h, b_g, eta_3d=ETA_3D_CAL):
    Rm, S_opt = R_max_local(sigma_h, b_g)
    return eta_3d * Rm, Rm, S_opt


def f_xy_3d_cal(b_g, f_xy_2d=0.55, b_ks=0.50, lam_kink=0.75, is_3d=True):
    """Calibrated 3D kink-relaxation ansatz for reversing-field dissipation fraction."""
    if (not is_3d) or (b_g >= b_ks):
        return f_xy_2d
    q_exc = 1.0 - (b_g / b_ks)**2
    chi_3d = q_exc * (1.0 - np.exp(-lam_kink * np.sqrt(q_exc)))
    return f_xy_2d + (1.0 - f_xy_2d) * chi_3d


def G_hier_plasmoid(sigma_h, b_g, kappa_pl=1.0):
    """Mass-weighted bulk Lorentz factor integrated over dN/dw ~ w^-2 plasmoid hierarchy (Sironi+2016)."""
    u_Ax = np.sqrt(sigma_h / (1.0 + sigma_h * b_g**2))
    val, _ = quad(lambda xi: np.sqrt(1.0 + (u_Ax * np.tanh(kappa_pl / (u_Ax * xi)))**2), 1e-10, 1.0, limit=150)
    return float(val)


def solve_calibrated_3d_exhaust(sigma_h, b_g, theta_0=0.0, is_3d=True,
                                f_xy_2d=0.55, eta_mom=0.35, e0=1.5,
                                b_ks=0.50, lam_kink=0.75, eta_3d=ETA_3D_CAL,
                                stiffen_e=True):
    """
    Calibrated phenomenological 3D/2D open-exhaust closure built on top of
    solve_open_exhaust_parametric with explicit calibrated closure inputs.
    """
    f_xy = f_xy_3d_cal(b_g, f_xy_2d=f_xy_2d, b_ks=b_ks, lam_kink=lam_kink, is_3d=is_3d)
    e2 = (e0**2) * (1.0 + b_g**2) if stiffen_e else (e0**2)
    xi_el = (e2 - 1.0) / (e2 + 1.0)
    st = solve_open_exhaust_parametric(sigma_h, b_g, f_xy, eta_mom, xi_el, theta_0=theta_0)
    b_rec, Rm, S_opt = beta_rec_3d_cal(sigma_h, b_g, eta_3d=eta_3d)
    st['beta_rec'] = b_rec
    st['R_max'] = Rm
    st['S_opt'] = S_opt
    st['G_jet'] = np.sqrt(1.0 + sigma_h / (1.0 + sigma_h * b_g**2))
    st['G_hier'] = G_hier_plasmoid(sigma_h, b_g, kappa_pl=1.0 if is_3d else 1.2)
    st['delta_ex_L'] = b_rec / (st['G_out'] * st['beta_out'] * st['r_comp'])
    return st


def solve_pinched_box_wu17(bg, f_xy, lam):
    """
    Cylindrical Bennett-pinch equilibrium in a periodic box given external inputs
    (bg, f_xy, reconnected flux fraction lam).
    """
    if bg == 0.0:
        return 0.0, f_xy, 1.0

    def eval_state(A_p):
        r_up = (1.0 - lam) / (1.0 - A_p)
        B_ze = r_up * bg
        B_phi0_sq = r_up**2
        Bz_avg_req = lam * bg / A_p
        if Bz_avg_req < B_ze:
            return None
        def avg_Bz(D):
            if D < 1e-12:
                return B_ze + D / (4.0 * B_ze)
            return (2.0 / (3.0 * D)) * ((B_ze**2 + D)**1.5 - B_ze**3)
        if avg_Bz(2.0 * B_phi0_sq) < Bz_avg_req:
            return None
        D = brentq(lambda d: avg_Bz(d) - Bz_avg_req, 0.0, 2.0 * B_phi0_sq)
        P_c = 2.0 * B_phi0_sq - D
        U_pl = 1.5 * P_c * A_p
        Bz2_avg = B_ze**2 + 0.5 * D
        dU_Bz = A_p * Bz2_avg + (1.0 - A_p) * B_ze**2 - bg**2
        return U_pl, dU_Bz

    A_grid = np.linspace(0.01, lam - 1e-7, 400)
    vals = []
    for a in A_grid:
        st = eval_state(a)
        if st is not None:
            vals.append((a, st[0] + st[1] - f_xy, st))
    for i in range(len(vals) - 1):
        if vals[i][1] * vals[i + 1][1] <= 0.0:
            A_sol = brentq(lambda a: sum(eval_state(a)) - f_xy, vals[i][0], vals[i + 1][0])
            U_pl, dU_Bz = eval_state(A_sol)
            return dU_Bz, U_pl, lam / A_sol
    return np.nan, np.nan, np.nan


def p_high_3d_ansatz(sigma_h, b_g):
    """
    Calibrated constant-capture-probability 3D spectral index ansatz:
      p_> = 1 + R_max(inf, 0) / R_max(sigma_h, b_g)
    Fixes p_>(inf, 0) = 2 by construction via calibrated capture probability P_cap.
    """
    Rm, _ = R_max_local(sigma_h, b_g)
    return 1.0 + R_INF_0 / Rm


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 96)
    print("PC-003192 VERIFICATION SUITE (REVISED): Exact Fluid RMHD + Calibrated 3D Closure Model")
    print("=" * 96)

    # ==========================================================================
    # PART I: EXACT FLUID-LEVEL RESULTS & ANALYTICAL BOUNDS (ZERO FREE PARAMS)
    # ==========================================================================
    print("\n" + "#" * 96)
    print("# PART I: EXACT FLUID-LEVEL CONSERVATION LAWS & ANALYTICAL BOUNDS (ZERO FREE PARAMETERS)")
    print("#" * 96)

    print("\n[1] EXACT COVARIANT RELATIVISTIC GUIDE-FIELD PETSCHEK (RD + SLOW SHOCK)")
    print("\n--- 1a. Exact 11/18 Theorem Correcting Lyubarsky (2005) Eq. (A33) (sigma_h^-1/2 << b_g << 1) ---")
    print("    All 8 RD jumps, 8 SS jumps, global wedge conservation, and Lichnerowicz evolutionary")
    print("    slow-shock inequalities verified at every point.")
    print(f"{'sigma_h':>9} {'b_g':>6} {'X':>7} {'RD_8':>8} {'SS_8':>8} {'ev':>4} | {'X*f2':>8} {'X*f3':>8} {'X*ftot':>8} | {'ps/pr':>7} {'m3':>7} {'G3/GAx':>7}")
    for sig, bg, vin in [(1e5, 0.05, 0.002), (4e5, 0.05, 0.002), (2.5e5, 0.02, 0.002), (2.5e6, 0.02, 0.002)]:
        r = solve_petschek_rd_ss(sig, bg, v_in=vin, theta_0=0.0, eos='gamma43')
        fl = r['fluxes']
        X = bg**2 * sig
        GAx = np.sqrt(1.0 + sig / (1.0 + sig * bg**2))
        assert r['rd_8eq_res'] < 1e-9 and r['ss_8eq_res'] < 1e-9 and r['ev_ok']
        assert fl['err_E_glob'] < 1e-8 and fl['err_M_glob'] < 1e-12 and fl['err_Bz_glob'] < 1e-10
        print(f"{sig:9.0f} {bg:6.3f} {X:7.1f} {r['rd_8eq_res']:8.1e} {r['ss_8eq_res']:8.1e} {'OK':>4} | {X*fl['f2']:8.5f} {X*fl['f3']:8.5f} {X*fl['f_mat']:8.5f} | {fl['ps_pr']:7.5f} {fl['m3']:7.5f} {r['G3']/GAx:7.5f}")
    r_a = solve_petschek_rd_ss(4e5, 0.05, v_in=0.002, eos='gamma43')
    r_b = solve_petschek_rd_ss(2.5e6, 0.02, v_in=0.002, eos='gamma43')
    ext_f2 = 1000.0 * (0.05 * r_b['fluxes']['f2'] - 0.02 * r_a['fluxes']['f2']) / 0.03
    ext_f3 = 1000.0 * (0.05 * r_b['fluxes']['f3'] - 0.02 * r_a['fluxes']['f3']) / 0.03
    ext_ft = 1000.0 * (0.05 * r_b['fluxes']['f_mat'] - 0.02 * r_a['fluxes']['f_mat']) / 0.03
    print(f"    Richardson b_g->0 at X=1000: X*f2={ext_f2:.5f} (1/6={1/6:.5f}), X*f3={ext_f3:.5f} (4/9={4/9:.5f}), X*ftot={ext_ft:.5f} (11/18={11/18:.5f})")
    assert abs(ext_f2 - 1.0/6.0) < 0.001
    assert abs(ext_f3 - 4.0/9.0) < 0.002
    assert abs(ext_ft - 11.0/18.0) < 0.002

    print("\n--- 1b. Exact Strong-Guide-Field General-Gamma_ad Theorem (b_g >> 1, X >> 1; sigma_h=20, v_in=0.005) ---")
    print("    Exact asymptotes: rho3/rho1 -> (G+1)/(G-1), b_g^2*(ps/pr) -> (G-1)/4, b_g^2*m3 -> (G+1)/4,")
    print("                      b_g^4*theta_3 -> (G-1)/8, Bz3/Bg -> 1 + 1/b_g^2, universal X*f_mat -> 1/2.")
    bgs_sgf = [0.2, 1.0, 2.0, 3.0, 4.0]
    for eos, gad_lim, lbl in [('gamma43', 4.0/3.0, 'Gamma_ad = 4/3'), ('synge', 5.0/3.0, 'Synge EOS (Gamma_ad -> 5/3 as th3->0)')]:
        sw = sweep_petschek_bg(20.0, bgs_sgf, v_in=0.005, theta_0=0.0, eos=eos)
        print(f"  {lbl}:")
        print(f"    {'b_g':>4} {'X':>5} {'SS_8':>8} {'ev':>3} | {'rho3/1':>6} {'bg2*ps/pr':>9} {'bg2*m3':>8} {'bg4*th3':>8} {'X*ftot':>8} {'Bz3/Bg':>8}")
        for bg in [1.0, 2.0, 3.0, 4.0]:
            r = sw[bg]; fl = r['fluxes']; X = 20.0 * bg**2; th3 = r['p3'] / r['rho3']
            assert r['rd_8eq_res'] < 1e-10 and r['ss_8eq_res'] < 1e-10 and r['ev_ok']
            print(f"    {bg:4.1f} {X:5.0f} {r['ss_8eq_res']:8.1e} {'OK':>3} | {r['rho3']/r['rho1']:6.3f} {bg**2*fl['ps_pr']:9.5f} {bg**2*fl['m3']:8.5f} {bg**4*th3:8.5f} {X*fl['f_mat']:8.5f} {r['B3'][2]/r['Bg']:8.5f}")
        r3, r4 = sw[3.0], sw[4.0]
        # 1/b_g^2 Richardson extrapolation from b_g = 3, 4 -> inf
        ex_ps = (16.0 * (16.0 * r4['fluxes']['ps_pr']) - 9.0 * (9.0 * r3['fluxes']['ps_pr'])) / 7.0
        ex_m3 = (16.0 * (16.0 * r4['fluxes']['m3']) - 9.0 * (9.0 * r3['fluxes']['m3'])) / 7.0
        ex_th = (16.0 * (256.0 * r4['p3']/r4['rho3']) - 9.0 * (81.0 * r3['p3']/r3['rho3'])) / 7.0
        ex_ft = (16.0 * (320.0 * r4['fluxes']['f_mat']) - 9.0 * (180.0 * r3['fluxes']['f_mat'])) / 7.0
        p_ex, m_ex, t_ex = (gad_lim - 1.0)/4.0, (gad_lim + 1.0)/4.0, (gad_lim - 1.0)/8.0
        print(f"    Richardson (3,4->inf): bg2*ps/pr={ex_ps:.5f} ({p_ex:.5f}), bg2*m3={ex_m3:.5f} ({m_ex:.5f}), bg4*th3={ex_th:.5f} ({t_ex:.5f}), X*ft={ex_ft:.5f} (0.50000)")
        assert abs(ex_ps - p_ex) < 0.002
        assert abs(ex_m3 - m_ex) < 0.005
        assert abs(ex_th - t_ex) < 0.001
        assert abs(ex_ft - 0.5) < 0.002
    # Also verify sigma_h=100, b_g=3 directly
    r_s100_b3 = solve_petschek_rd_ss(100.0, 3.0, v_in=0.005, eos='gamma43')
    assert abs(900.0 * r_s100_b3['fluxes']['f_mat'] - 0.5) < 0.002
    print(f"    High-sigma check (sigma_h=100, b_g=3, X=900): X*ftot = {900.0*r_s100_b3['fluxes']['f_mat']:.5f}, Bz3/Bg = {r_s100_b3['B3'][2]/r_s100_b3['Bg']:.5f} (1+1/9={1+1/9:.5f})")

    print("\n--- 1c. Exact RD+SS Sweep (sigma_h = 100, v_in = 0.05, gamma=4/3 vs exact Synge EOS) ---")
    bgs_sw = [0.001, 0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 1.5, 2.0]
    sw_g43 = sweep_petschek_bg(100.0, bgs_sw, v_in=0.05, theta_0=0.0, eos='gamma43')
    sw_syn = sweep_petschek_bg(100.0, bgs_sw, v_in=0.05, theta_0=0.0, eos='synge')
    print(f"{'b_g':>6} {'SS_8':>8} {'ev':>3} | {'G3':>6} {'GAx':>6} {'G2':>7} {'G_avg':>6} | {'ps/pr':>6} {'f_mat':>6} {'f_matS':>6} {'dSg':>7} {'Bz3/Bg':>7}")
    for b in bgs_sw:
        r = sw_g43[b]; rs = sw_syn[b]; fl = r['fluxes']; fls = rs['fluxes']
        GAx = np.sqrt(1.0 + 100.0 / (1.0 + 100.0 * b**2))
        assert r['ev_ok'] and rs['ev_ok'] and fl['err_E_glob'] < 1e-8 and fl['err_Bz_glob'] < 1e-10
        print(f"{b:6.3f} {r['ss_8eq_res']:8.1e} {'OK':>3} | {r['G3']:6.3f} {GAx:6.3f} {r['G2']:7.2f} {fl['G_mass_avg']:6.2f} | {fl['ps_pr']:6.4f} {fl['f_mat']:6.4f} {fls['f_mat']:6.4f} {fl['dSg']:+7.4f} {r['B3'][2]/r['Bg']:7.2f}")

    print("\n--- 1d. Exact Ideal-RMHD Benchmark vs Zenitani, Hesse & Klimas (2009) (sigma_x,in = 4) ---")
    zen_runs = [(0.001, 0.142, 0.00, 0.00), (0.25, 0.126, 0.25, 0.32), (0.50, 0.102, 1.00, 1.21),
                (1.00, 0.074, 4.00, 4.29), (1.50, 0.055, 9.00, 8.99)]
    print(f"{'b_g':>5} {'R_zen':>6} {'SS_8':>8} | {'vx3':>6} {'G3':>6} {'Bz3/Bg':>7} | {'sigy_in':>7} {'Zen_out':>7} {'Pet_out':>7}")
    for bg, Rz, sy_in, sy_out in zen_runs:
        r = solve_petschek_rd_ss(4.0, bg, v_in=Rz, theta_0=0.05, eos='gamma43')
        fl = r['fluxes']
        assert r['ss_8eq_res'] < 1e-11 and r['ev_ok']
        print(f"{bg:5.3f} {Rz:6.3f} {r['ss_8eq_res']:8.1e} | {r['v3'][0]:6.3f} {r['G3']:6.3f} {r['B3'][2]/r['Bg']:7.2f} | {sy_in:7.2f} {sy_out:7.2f} {fl['sig_y_out_tot']:7.2f}")

    # ------------------------------------------------------------------
    # SECTION 2: Warm-Upstream Goodbred-Liu & Local Rate Ceiling R_max
    # ------------------------------------------------------------------
    print("\n[2] WARM-UPSTREAM GOODBRED-LIU EXTENSION & LOCAL RATE CEILING R_max(sigma_h, b_g)")
    S0_exact = np.sqrt(np.sqrt(5.0) - 2.0)
    R0_exact = S0_exact * (1.0 - S0_exact**2) / (1.0 + S0_exact**2)
    Sinf_exact = np.sqrt((np.sqrt(89.0) - 9.0) / 4.0)
    Cinf_exact = Sinf_exact * (1.0 - Sinf_exact**2)**2.5 / (1.0 + Sinf_exact**2)**2
    ratio_exact = Cinf_exact / R0_exact
    R_sgf_lim, _ = R_max_local(1e10, 100.0)
    print(f"    Exact algebraic asymptotes (ZERO free parameters, independent of n_1'/n_0' at sigma_h>>1):")
    print(f"      b_g = 0:    S_0   = {S0_exact:.6f}, R_max(inf, 0)         = {R0_exact:.6f} (num {R_INF_0:.6f})")
    print(f"      b_g >> 1:   S_inf = {Sinf_exact:.6f}, b_g*R_max(inf, b_g)   = {Cinf_exact:.6f} (num {100.0*R_sgf_lim:.6f})")
    print(f"      Ratio to naive 1/b_g Alfvénic scaling: {ratio_exact:.6f} ({100.0*(1.0-ratio_exact):.2f}% steeper suppression)")
    assert abs(R_INF_0 - R0_exact) < 1e-6 and abs(100.0 * R_sgf_lim - Cinf_exact) < 1e-4

    # Check compressible vs incompressible upstream density closure at sigma_h = 10, 30
    for sig_chk, tol_chk in [(10.0, 0.04), (30.0, 0.02), (1000.0, 0.002)]:
        md = max(
            abs(R_max_local(sig_chk, bg, 'compressible')[0] - R_max_local(sig_chk, bg, 'incompressible')[0])
            / R_max_local(sig_chk, bg, 'compressible')[0]
            for bg in [0.0, 0.1, 0.3, 0.5, 1.0, 2.0, 5.0]
        )
        print(f"    Max relative diff (compressible vs incompressible) at sigma_h={sig_chk:6.1f}: {100.0*md:.3f}%")
        assert md < tol_chk

    print("\n--- 2a. Warm-Upstream & 3D Isotropic Goodbred-Liu X-line Pressure Ratio (n3'/n1' = 2) ---")
    print(f"{'sigma_hm':>8} {'theta_0':>7} | {'Gamma_z':>7} {'P_1D(GL)':>9} {'P_3D_iso':>9} {'P_up':>8} {'dP_3D':>8} {'P1D/P3D':>8}")
    for sig_m, th0 in [(10.0, 0.0), (100.0, 0.0), (100.0, 1.0), (100.0, 10.0), (1.0, 10.0)]:
        Gz, P1, P3, Pup = goodbred_liu_warm_pressure(sig_m, 2.0, theta_0=th0)
        print(f"{sig_m:8.1f} {th0:7.1f} | {Gz:7.3f} {P1:9.4f} {P3:9.4f} {Pup:8.4f} {P3-Pup:+8.4f} {P1/P3:8.3f}")
    _, P1_hi, P3_hi, _ = goodbred_liu_warm_pressure(1e5, 2.0, theta_0=0.0)
    assert abs(P1_hi / P3_hi - 4.0) < 0.02

    print("\n--- 2b. Zero-Parameter Dimensionless b_g-Shape R_max(sigma_h, b_g)/R_max(sigma_h, b_g,ref) Out-of-Sample Tests ---")
    print("  Test 1: Zenitani, Hesse & Klimas (2009) Table 1 (2D two-fluid, sigma_x=4, exact published R):")
    r4_0 = R_max_local(4.0, 0.0)[0]
    for bg, Rz in [(0.0, 0.142), (0.25, 0.126), (0.5, 0.102), (1.0, 0.074), (1.5, 0.055)]:
        rm = R_max_local(4.0, bg)[0] / r4_0
        va = np.sqrt(4.0 / (5.0 + 4.0 * bg**2)) / np.sqrt(4.0 / 5.0)
        print(f"    b_g={bg:4.2f} | Zenitani R/R0={Rz/0.142:.3f} | R_max/R_max0={rm:.3f} | naive vAx/vAx0={va:.3f}")
    print("  Test 2: Comisso & Jiang (2023) Fig. 1b (2D PIC, sigma_0=16, values read from Fig. 1b):")
    r16_0 = R_max_local(16.0, 0.125)[0]
    for bg, Rcj in [(0.125, 0.080), (0.25, 0.075), (0.5, 0.058), (1.0, 0.041), (2.0, 0.023), (4.0, 0.014), (8.0, 0.0072)]:
        rm = R_max_local(16.0, bg)[0] / r16_0
        va = np.sqrt((1.0 + 0.125**2) / (1.0 + bg**2))
        print(f"    b_g={bg:5.3f} | CJ23 Fig1b R/R_ref={Rcj/0.080:.3f} | R_max/R_max_ref={rm:.3f} | naive [1+bg^2]^-1/2={va:.3f}")

    # ------------------------------------------------------------------
    # SECTION 3: Exact Parametric Open-Exhaust Theorems & Diag A<->B Map
    # ------------------------------------------------------------------
    print("\n[3] EXACT PARAMETRIC OPEN-EXHAUST CONSERVATION THEOREMS & DIAGNOSTIC A <-> B MAPPING")
    print("\n--- 3a. Exact Elliptical Flux-Surface Virial Identity: <Bx^2>/<By^2> == e^2 for any A_z(x^2/e^2 + y^2) ---")
    for e_val in [1.0, 1.5, 2.5, 4.0]:
        # Test with non-quadratic profile A_z(u) = exp(-u) * (1 + 0.3*u) over u <= 1:
        # Bx = 2*y*A'(u), By = -(2*x/e^2)*A'(u)
        def Ap(u):
            return np.exp(-u) * (-0.7 - 0.3 * u)
        def int_bx2(phi, r):
            u = r * r
            bx = 2.0 * (r * np.sin(phi)) * Ap(u)
            return bx * bx * e_val * r
        def int_by2(phi, r):
            u = r * r
            by = -(2.0 * (e_val * r * np.cos(phi)) / (e_val * e_val)) * Ap(u)
            return by * by * e_val * r
        ibx, _ = dblquad(int_bx2, 0.0, 1.0, 0.0, 2.0 * np.pi)
        iby, _ = dblquad(int_by2, 0.0, 1.0, 0.0, 2.0 * np.pi)
        xi_num = (ibx - iby) / (ibx + iby)
        xi_ex = (e_val**2 - 1.0) / (e_val**2 + 1.0)
        assert abs(ibx / iby - e_val**2) < 1e-10 and abs(xi_num - xi_ex) < 1e-10
        print(f"    e={e_val:3.1f}: <Bx^2>/<By^2> = {ibx/iby:.8f} (exact e^2={e_val**2:.8f}), xi_anis = {xi_num:.8f} (exact {xi_ex:.8f})")

    print("\n--- 3b. Exact Parametric Strong-b_g Conservation Theorem (b_g=20, sigma_h=1000) ---")
    print("    Exact asymptote: f_pl -> (2/3)*[(1-eta_mom)*f_xy - (1-xi_anis)*(1-f_xy)]")
    print("    Positivity f_pl > 0 requires xi_anis > 1 - (1-eta_mom)*f_xy/(1-f_xy);")
    print("    circular flux ropes (xi_anis=0) fail whenever f_xy < 1/(2 - eta_mom).")
    for fxy_t, em_t, xi_t, desc in [
        (0.55, 0.35, 1.0, "Slab / strongly elongated (xi=1)"),
        (0.55, 0.35, 0.5, "Moderate elongation (xi=0.5, e=1.73)"),
        (0.55, 0.35, 0.3846, "Constant e=1.5 (xi=5/13=0.3846)"),
        (0.55, 0.99, 1.0, "Near-Petschek coherent jet (eta_mom=0.99, xi=1)"),
    ]:
        st = solve_open_exhaust_parametric(1000.0, 20.0, fxy_t, em_t, xi_t)
        fpl_ex = (2.0 / 3.0) * ((1.0 - em_t) * fxy_t - (1.0 - xi_t) * (1.0 - fxy_t))
        dSg_ex = ((1.0 + 2.0 * em_t) / 3.0) * fxy_t + (2.0 / 3.0) * (1.0 - xi_t) * (1.0 - fxy_t)
        assert abs(st['f_pl'] - fpl_ex) < 0.003 and abs(st['f_dSg'] - dSg_ex) < 0.003
        print(f"    {desc:48s}: f_pl={st['f_pl']:.5f} (exact {fpl_ex:.5f}), dSg={st['f_dSg']:.5f} (exact {dSg_ex:.5f})")
    xi_min = 1.0 - (1.0 - 0.35) * 0.55 / 0.45
    e_min = np.sqrt((1.0 + xi_min) / (1.0 - xi_min))
    print(f"    Minimum anisotropy for f_pl>0 at (f_xy=0.55, eta_mom=0.35): xi_min = {xi_min:.4f} (e_min = {e_min:.3f}); xi=0 gives unphysical f_pl = {(2/3)*((1-0.35)*0.55 - 0.45):+.4f}")

    print("\n--- 3c. Exact One-to-One Diagnostic A vs Diagnostic B (Hoshino) Mapping (<g_c>=15, g_cut=400) ---")
    print(f"{'p_nt':>5} {'kappa':>5} | {'A:th':>5} {'A:eN_T':>6} {'A:eE_T':>6} {'A:eE_E':>6} | {'B:th_k':>6} {'B:eden':>6} {'B:eene':>6} | {'B/A_exc':>7}")
    for p_nt in [1.9, 2.0, 2.2, 2.5, 2.8, 3.3, 4.0, 5.0]:
        dA = solve_diagnostic_A(15.0, p_nt, 400.0)
        dB = solve_diagnostic_B_kappa(15.0, p_nt, 400.0)
        print(f"{p_nt:5.2f} {dB['kap']:5.2f} | {dA['th']:5.2f} {dA['eta_N_thr']:6.3f} {dA['eta_E_thr']:6.3f} {dA['eta_E_exc']:6.3f} | {dB['th_k']:6.2f} {dB['eps_den']:6.3f} {dB['eps_ene']:6.3f} | {dB['eps_ene']/max(dA['eta_E_exc'],1e-9):7.2f}")

    # ==========================================================================
    # PART II: CALIBRATED PHENOMENOLOGICAL 3D CLOSURE MODEL
    # ==========================================================================
    print("\n" + "#" * 96)
    print("# PART II: CALIBRATED PHENOMENOLOGICAL 3D CLOSURE MODEL (EXPLICITLY CALIBRATED INPUTS)")
    print("#" * 96)
    print(f"  Calibrated inputs:")
    print(f"    eta_3D    = {ETA_3D_CAL:.4f} (single-anchor calibration on Zhang+2023 sigma=30, b_g=0.1: beta_rec=0.063)")
    print(f"    f_xy_2D   = 0.5500 (calibrated to Sironi, Petropoulou & Giannios 2015 at b_g=0)")
    print(f"    eta_mom   = 0.3500 (assumed bulk x-momentum retention; sensitivity [0.25, 0.50])")
    print(f"    e_0       = 1.5000 (Sironi+2016 at b_g=0; assumed stiffening e^2 = e_0^2*(1+b_g^2))")
    print(f"    b_g,KS    = 0.5000 (kink stabilization threshold from Werner & Uzdensky 2017)")
    print(f"    Lam_kink  = 0.7500 (open-exhaust kink-relaxation parameter; sensitivity [0.40, 1.20])")
    print(f"    P_cap     = pi*beta_z*beta_rec_3D(inf,0) (calibrated constant capture prob fixing p_>(inf,0)=2)")

    print("\n[4] SINGLE-ANCHOR 3D RECONNECTION RATE & OUT-OF-SAMPLE BENCHMARKS")
    print("  4a. Zhang et al. (2023) (3D open-boundary PIC, b_g=0.1):")
    for sig, pic in [(3.0, 0.040), (10.0, 0.058), (30.0, 0.063)]:
        br, Rm, _ = beta_rec_3d_cal(sig, 0.1)
        role = "[CALIBRATION ANCHOR]" if sig == 30.0 else "[OUT-OF-SAMPLE]"
        print(f"    sigma={sig:4.1f} | PIC={pic:.4f} | Model={br:.4f} (diff={br-pic:+.4f}) {role}")

    print("  4b. Karavola, Sironi & Petropoulou (2026) Eq. (4) linear fit [OUT-OF-SAMPLE]:")
    print("      NOTE: Karavola+2026 Eq. (4) is a LINEAR FIT <beta_rec> = (-0.025+-0.009)*b_g + (0.057+-0.004)")
    print("      over t >= 3 L/c (sigma=10), where +-0.004 is the intercept uncertainty and +-0.009 the slope")
    print("      uncertainty (NOT individual PIC simulation data points or per-point error bars).")
    R10_0 = R_max_local(10.0, 0.0)[0]
    for bg in [0.0, 0.1, 0.3, 0.5, 1.0]:
        br, Rm, _ = beta_rec_3d_cal(10.0, bg)
        fit_val = 0.057 - 0.025 * bg
        fit_sig = np.sqrt(0.004**2 + (0.009 * bg)**2)
        print(f"    b_g={bg:4.2f} | Karavola Eq.4 fit={fit_val:.4f} (+-{fit_sig:.4f}) | Model={br:.4f} (diff={br-fit_val:+.4f}) | Rm/Rm0={Rm/R10_0:.3f}")

    print("\n[5] CALIBRATED MACROSCOPIC 2D/3D EXHAUST BENCHMARKS (NO AD-HOC 1.3 FACTOR)")
    print("\n--- 5a. Benchmark vs Sironi, Petropoulou & Giannios (2015) Table 2 (2D, sigma=1, 10, 50) ---")
    print("    Reports model f_rec vs SPG15 PIC f_rec (and vs SPG15's own compression-free fit), plus UNWEIGHTED")
    print("    model eq_unw = u_e/(u_e+u_B) contrasted with SPG15's U_e-weighted <U_e/(U_e+U_B)> (no 1.3 multiplier).")
    spg_tab2 = {
        1.0:  [(0.0, 0.26, 0.75), (0.1, 0.25, 0.70), (0.3, 0.21, 0.57), (0.6, 0.15, 0.36), (1.0, 0.11, 0.22), (3.0, 0.03, 0.04)],
        10.0: [(0.0, 0.52, 0.72), (0.1, 0.48, 0.66), (0.3, 0.36, 0.52), (0.6, 0.24, 0.35), (1.0, 0.13, 0.22), (3.0, 0.03, 0.04)],
        50.0: [(0.0, 0.52, 0.70), (0.1, 0.50, 0.63), (0.3, 0.35, 0.49), (0.6, 0.25, 0.35), (1.0, 0.14, 0.21), (3.0, 0.04, 0.05)],
    }
    for sig, rows in spg_tab2.items():
        print(f"  sigma = {sig:4.1f}:")
        for bg, spg_f, spg_eq in rows:
            st = solve_calibrated_3d_exhaust(sig, bg, is_3d=False)
            f_rec = st['f_pl'] * sig / (sig * (1.0 + bg**2) + 2.0)
            f_spg0 = 0.55 * sig / (sig * (1.0 + bg**2) + 2.0)
            print(f"    bg={bg:3.1f} | G={st['G_out']:.3f} r={st['r_comp']:.2f} dSg={st['f_dSg']:+.3f} f_pl={st['f_pl']:.3f} | PIC_f={spg_f:.2f} Mod_f={f_rec:.3f} (SPG0={f_spg0:.3f}) | PIC_eq(w)={spg_eq:.2f} Mod_eq(unw)={st['eq_unw']:.3f} (ratio={spg_eq/st['eq_unw']:.2f})")

    print("\n--- 5b. Closed-Box Bennett Pinch vs Werner & Uzdensky (2017) Table 1 (sigma_h=25; external f_xy & lam) ---")
    wu17_2d = [(0.00, 0.39, 0.00, 0.39), (0.25, 0.34, 0.04, 0.30), (0.50, 0.26, 0.06, 0.20),
               (1.00, 0.15, 0.04, 0.11), (2.00, 0.08, 0.01, 0.08)]
    for bg, fxy, dubz_pic, dke_pic in wu17_2d:
        lam = min(0.85, 2.0 * fxy)
        dubz, upl, r_c = solve_pinched_box_wu17(bg, fxy, lam)
        print(f"    bg={bg:4.2f} (input f_xy={fxy:.2f}, lam=min(0.85,2*f_xy)={lam:.2f}) | PIC dUBz={dubz_pic:.3f} Pinch={dubz:.3f} | PIC dKE={dke_pic:.3f} Pinch={upl:.3f} | r={r_c:.3f}")

    print("\n[6] CALIBRATED 3D SPECTRAL INDEX ANSATZ p_> & COUPLED DIAGNOSTICS A/B (BORIS ROUTINE WITHDRAWN)")
    print("\n--- 6a. Constant-Capture-Probability Ansatz p_> = 1 + R_max(inf,0)/R_max(sigma_h, b_g) vs PIC ---")
    print("    NOTE: Fixes p_>(inf, 0) = 2 by construction via calibrated capture probability P_cap.")
    print("  Zhang et al. (2023) (3D, b_g=0.1; sigma=30 sets p->2 anchor):")
    for sig, p_pic in [(3.0, 2.40), (10.0, 2.10), (30.0, 2.00)]:
        pth = p_high_3d_ansatz(sig, 0.1)
        print(f"    sigma={sig:4.1f} | PIC={p_pic:.2f} | Ansatz={pth:.3f} (diff={pth-p_pic:+.2f})")
    print("  Werner & Uzdensky (2017) Table 1 (3D, sigma_h=25) -- note +0.90 (+3 sigma) DISCREPANCY at b_g=2:")
    for bg, p_pic, err in [(0.0, 2.0, 0.1), (0.25, 2.1, 0.1), (0.5, 2.2, 0.1), (1.0, 2.7, 0.2), (2.0, 3.3, 0.3)]:
        pth = p_high_3d_ansatz(25.0, bg)
        z = (pth - p_pic) / err
        flag = "  <-- OVERPREDICTS BY +3.0 sigma!" if abs(z) > 2.0 else ""
        print(f"    b_g={bg:4.2f} | PIC={p_pic:.2f}+/-{err:.1f} | Ansatz={pth:.3f} (diff={pth-p_pic:+.2f}, {z:+.1f} sigma){flag}")
    print("  French et al. (2023) Appendix B (2D, sigma_c=50, theta_0=0.25 -> exact sigma_h=29.11, l_x=407.3):")
    h0_f23 = synge_h(0.25)
    sig_h_f23 = 50.0 / h0_f23
    print(f"    (Exact h_0(0.25) = {h0_f23:.4f} => sigma_h = {sig_h_f23:.2f})")
    french_bench = [
        (0.1, 1.88,  9.0, 739.0, 0.35, 0.90),
        (0.3, 1.91,  7.7, 494.0, 0.35, 0.90),
        (0.5, 2.18,  9.8, 435.0, 0.27, 0.80),
        (1.0, 2.69, 14.5, 251.0, 0.15, 0.60),
    ]
    print(f"    {'b_g':>4} | {'<g_c>':>6} {'p_ans':>5} {'p_F':>5} | {'ginj_M':>6} {'ginj_F':>6} {'th_th':>5} | {'eN_thr':>6} {'eN_F':>5} | {'eE_thr':>6} {'eE_exc':>6} {'eE_F':>5} | {'B:e_ene':>7}")
    for bg, pF, ginjF, gcutF, eNF, eEF in french_bench:
        mac = solve_calibrated_3d_exhaust(sig_h_f23, bg, theta_0=0.25, is_3d=False)
        p_th = p_high_3d_ansatz(sig_h_f23, bg)
        dA = solve_diagnostic_A(mac['g_com'], p_th, gcutF)
        dB = solve_diagnostic_B_kappa(mac['g_com'], p_th, gcutF)
        print(f"    {bg:4.1f} | {mac['g_com']:6.2f} {p_th:5.2f} {pF:5.2f} | {dA['g_inj']:6.2f} {ginjF:6.2f} {dA['th']:5.2f} | {dA['eta_N_thr']:6.3f} {eNF:5.2f} | {dA['eta_E_thr']:6.3f} {dA['eta_E_exc']:6.3f} {eEF:5.2f} | {dB['eps_ene']:7.3f}")

    print("\n--- 6b. Calibrated 3D Prediction Tables (Cold Upstream theta_0=0, L/r_L0=300, eta_3D=0.2202) ---")
    print("    All flux fractions are of incoming reversing-field Poynting flux S_B0 = beta_rec*(B0^2/4pi)*c*L.")
    print("    Exact sum identity: f_Sperp + f_dSg + f_blk + f_th + f_nt == 1.0000 (verified to <1e-12).")
    print("    CAUTION at b_g=2.0: p_> from const-cap ansatz (4.19-4.22) exceeds WU17 PIC (3.3+-0.3); see Sec. 7c.")
    L_over_rL0 = 300.0
    for sig in [1.0, 3.0, 10.0, 30.0, 100.0]:
        print(f"\n=== Calibrated 3D Closure: sigma_h = {sig:5.1f} (theta_0 = 0, L/r_L0 = {L_over_rL0:.0f}) ===")
        print(f"{'b_g':>4} {'b_rec':>6} {'d/L':>6} | {'G_jet':>5} {'G_hr':>5} {'G_bk':>5} {'r_c':>4} | {'f_Sp':>5} {'f_dSg':>5} {'f_bk':>5} {'f_thA':>5} {'f_ntA':>5} | {'~bk':>5} {'~thA':>5} {'~ntA':>5} | {'p_>':>5} {'g_inj':>6} {'g_cut':>7} {'B:nt':>5}")
        for bg in [0.0, 0.1, 0.3, 0.5, 1.0, 2.0]:
            m = solve_calibrated_3d_exhaust(sig, bg, theta_0=0.0, is_3d=True)
            p_hi = p_high_3d_ansatz(sig, bg)
            g_cut = m['g_com'] + m['beta_rec'] * L_over_rL0 * sig
            dA = solve_diagnostic_A(m['g_com'], p_hi, g_cut)
            dB = solve_diagnostic_B_kappa(m['g_com'], p_hi, g_cut)
            f_ntA = m['f_int_cov'] * dA['eta_E_thr']
            f_thA = m['f_int_cov'] * (1.0 - dA['eta_E_thr'])
            tbk = m['f_bulk_cov'] / m['f_pl']
            tthA = f_thA / m['f_pl']
            tntA = f_ntA / m['f_pl']
            assert abs((m['f_Sperp'] + m['f_dSg'] + m['f_bulk_cov'] + f_thA + f_ntA) - 1.0) < 1e-12
            assert abs((tbk + tthA + tntA) - 1.0) < 1e-12
            print(f"{bg:4.1f} {m['beta_rec']:6.4f} {m['delta_ex_L']:6.4f} | {m['G_jet']:5.2f} {m['G_hier']:5.2f} {m['G_out']:5.2f} {m['r_comp']:4.2f} | {m['f_Sperp']:5.3f} {m['f_dSg']:5.3f} {m['f_bulk_cov']:5.3f} {f_thA:5.3f} {f_ntA:5.3f} | {tbk:5.3f} {tthA:5.3f} {tntA:5.3f} | {p_hi:5.2f} {dA['g_inj']:6.2f} {g_cut:7.1f} {dB['eps_ene']:5.3f}")

    # ------------------------------------------------------------------
    # SECTION 7: Sensitivity & Uncertainty Analysis
    # ------------------------------------------------------------------
    print("\n[7] SENSITIVITY & CLOSURE UNCERTAINTY ANALYSIS (sigma_h = 30)")
    print("  7a. System-size dependence L/r_L0 = 100, 300, 1000, 10000:")
    for bg in [0.0, 1.0]:
        m = solve_calibrated_3d_exhaust(30.0, bg, theta_0=0.0, is_3d=True)
        p_hi = p_high_3d_ansatz(30.0, bg)
        row = []
        for Lr in [100.0, 300.0, 1000.0, 10000.0]:
            gc = m['g_com'] + m['beta_rec'] * Lr * 30.0
            dA = solve_diagnostic_A(m['g_com'], p_hi, gc)
            row.append(f"L={Lr:5.0f}: th={dA['th']:.2f}, eE_T={dA['eta_E_thr']:.3f}, eE_E={dA['eta_E_exc']:.3f}")
        print(f"    b_g={bg:.1f} (p={p_hi:.2f}): " + " | ".join(row))

    print("  7b. Closure parameter band: eta_mom in [0.25, 0.50], lam_kink in [0.4, 1.2], and e(b_g) stiffening on/off:")
    for bg in [0.0, 0.5, 1.0, 2.0]:
        fpls, dSgs, Gs, blks = [], [], [], []
        for em in [0.25, 0.35, 0.50]:
            for lk in [0.40, 0.75, 1.20]:
                for stiff in [True, False]:
                    m = solve_calibrated_3d_exhaust(30.0, bg, is_3d=True, eta_mom=em, lam_kink=lk, stiffen_e=stiff)
                    fpls.append(m['f_pl']); dSgs.append(m['f_dSg']); Gs.append(m['G_out']); blks.append(m['f_bulk_of_pl_cov'])
        print(f"    b_g={bg:.1f}: f_pl in [{min(fpls):.3f}, {max(fpls):.3f}], dSg in [{min(dSgs):.3f}, {max(dSgs):.3f}], G_out in [{min(Gs):.3f}, {max(Gs):.3f}], bulk/pl in [{min(blks):.3f}, {max(blks):.3f}]")

    print("  7c. Spectral-index sensitivity at b_g = 2.0 (sigma_h = 30, L/r_L0 = 300):")
    m2 = solve_calibrated_3d_exhaust(30.0, 2.0, theta_0=0.0, is_3d=True)
    gc2 = m2['g_com'] + m2['beta_rec'] * 300.0 * 30.0
    for lbl, p_use in [("Const-cap ansatz (p=4.20)", p_high_3d_ansatz(30.0, 2.0)),
                       ("WU17 3D PIC     (p=3.30)", 3.30)]:
        dA = solve_diagnostic_A(m2['g_com'], p_use, gc2)
        dB = solve_diagnostic_B_kappa(m2['g_com'], p_use, gc2)
        f_ntA = m2['f_int_cov'] * dA['eta_E_thr']
        f_thA = m2['f_int_cov'] * (1.0 - dA['eta_E_thr'])
        print(f"    {lbl}: g_inj={dA['g_inj']:5.2f}, th={dA['th']:.2f}, (~bk,~thA,~ntA)=({m2['f_bulk_cov']/m2['f_pl']:.3f},{f_thA/m2['f_pl']:.3f},{f_ntA/m2['f_pl']:.3f}), A:exc={dA['eta_E_exc']:.3f}, B:nt={dB['eps_ene']:.3f}")

    print("  7d. Warm upstream sigma_h-invariance test at fixed sigma_h = 10 (theta_0 = 0, 0.25, 1.0, 10.0):")
    for bg in [0.0, 0.5]:
        for th0 in [0.0, 0.25, 1.0, 10.0]:
            m = solve_calibrated_3d_exhaust(10.0, bg, theta_0=th0, is_3d=True)
            h0 = synge_h(th0)
            print(f"    bg={bg:.1f} th0={th0:4.2f} (h0={h0:5.2f}) | G_out={m['G_out']:.3f} r={m['r_comp']:.2f} <g_c>/h0={m['g_com']/h0:.2f} f_pl={m['f_pl']:.3f} dSg={m['f_dSg']:.3f}")

    elapsed = time.time() - t0
    print("\n" + "=" * 96)
    print(f"ALL ASSERTIONS PASSED. Verification completed in {elapsed:.2f} s.")
    print("=" * 96)


if __name__ == '__main__':
    main()
