#!/usr/bin/env python3
"""Production unsoftened adaptive DOPRI5 restricted three-body problem (R3BP)
scattering survey across mass ratios q in {1, 1/2, 1/4, 1/8, 1/16, 1/64}.

Physics & numerical method:
  - Binary units: G = M12 = a = 1, V_bin = 1, m1 = 1/(1+q), m2 = q/(1+q), mu = m1*m2,
    v2 = sqrt(Gm2/a) = sqrt(m2), rescaled speed v_tilde = v / v2.
  - Unsoftened Newtonian equations of motion integrated with adaptive 5th-order
    Dormand-Prince (rtol = 1e-10, atol = 1e-12), close-encounter dynamical-time &
    free-fall step caps relative to both m1 and m2.
  - Exact analytical Keplerian apocenter jumping outside r_jump(q) = max(5.0, 22*(4*mu)^(1/3)),
    keeping the binary quadrupole tidal perturbation mu/r_jump^3 <= 2.35e-5 across all q.
  - Two-stage adaptive step continuation: Stage 1 integrates all orbits up to max_steps_1;
    Stage 2 continues ONLY the small fraction (< 1%) of still-bound orbits from their
    exact saved phase-space state up to max_steps_2 (preventing load imbalance and
    avoiding premature truncation of long-lived chaotic captures).
  - Exact antithetic time-reversal pairing (omega, Omega) <-> (-omega, -Omega) at identical
    (r_p, cos_i) for unbiased variance reduction across all strata.
  - Records full physical decomposition at every (q, v_tilde):
      H1 (total), H_dir (single-pass escape, passages <= 1), H_cap (multi-pass capture),
      H_1pass (first-passage energy change), H_cap_hard (captured orbits with dE/mu > 20),
      H_deep_ej (captured orbits with dE > 0.25 V_bin^2),
      plus abandoned fraction (total & deeply bound E < -0.05) and Jacobi conservation.

Caps Numba threads to <= 32.
"""
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "32")
import argparse
import csv
import math
import time
import numpy as np
from numba import njit, prange, set_num_threads

# DOPRI5 Butcher tableau
A21 = 1.0 / 5.0
A31, A32 = 3.0 / 40.0, 9.0 / 40.0
A41, A42, A43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
A51, A52, A53, A54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
A61, A62, A63, A64, A65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
A71, A73, A74, A75, A76 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
E1, E3, E4, E5, E6, E7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0


@njit(inline="always")
def accel_scalar(t, x, y, z, m1, m2):
    ct = math.cos(t)
    st = math.sin(t)
    dx1 = x + m2 * ct
    dy1 = y + m2 * st
    r1_2 = dx1 * dx1 + dy1 * dy1 + z * z
    r1 = math.sqrt(r1_2)
    inv1 = m1 / (r1_2 * r1)
    dx2 = x - m1 * ct
    dy2 = y - m1 * st
    r2_2 = dx2 * dx2 + dy2 * dy2 + z * z
    r2 = math.sqrt(r2_2)
    inv2 = m2 / (r2_2 * r2)
    return -dx1 * inv1 - dx2 * inv2, -dy1 * inv1 - dy2 * inv2, -z * (inv1 + inv2), r1, r2


@njit(inline="always")
def ej_scalar(t, x, y, z, vx, vy, vz, m1, m2):
    ct = math.cos(t)
    st = math.sin(t)
    r1 = math.sqrt((x + m2 * ct) ** 2 + (y + m2 * st) ** 2 + z * z)
    r2 = math.sqrt((x - m1 * ct) ** 2 + (y - m1 * st) ** 2 + z * z)
    E = 0.5 * (vx * vx + vy * vy + vz * vz) - m1 / r1 - m2 / r2
    return E, E - (x * vy - y * vx)


@njit(inline="always")
def init_orbit_state(rp, v_inf, cos_i, omega, Om, m1, m2, r_sph):
    e = 1.0 + rp * v_inf * v_inf
    a_h = 1.0 / (v_inf * v_inf)
    cosh_H = (r_sph / a_h + 1.0) / e
    if cosh_H < 1.0:
        cosh_H = 1.0
    H = math.acosh(cosh_H)
    sinh_H = math.sinh(H)
    t = -a_h * math.sqrt(a_h) * (e * sinh_H - H)
    sq = math.sqrt(max(0.0, e * e - 1.0))
    xo = a_h * (e - cosh_H)
    yo = -a_h * sq * sinh_H
    fac = math.sqrt(a_h) / r_sph
    vxo = fac * sinh_H
    vyo = fac * sq * cosh_H
    si = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    cO = math.cos(Om); sO = math.sin(Om)
    co = math.cos(omega); so = math.sin(omega)
    Px = cO * co - sO * so * cos_i; Py = sO * co + cO * so * cos_i; Pz = so * si
    Sx = -cO * so - sO * co * cos_i; Sy = -sO * so + cO * co * cos_i; Sz = co * si
    x = xo * Px + yo * Sx; y = xo * Py + yo * Sy; z = xo * Pz + yo * Sz
    vx = vxo * Px + vyo * Sx; vy = vxo * Py + vyo * Sy; vz = vxo * Pz + vyo * Sz
    E0, Jc0 = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
    _, _, _, r1, r2 = accel_scalar(t, x, y, z, m1, m2)
    vmag = math.sqrt(vx * vx + vy * vy + vz * vz)
    h = min(0.25, 0.22 * min(r1, r2) / (vmag + 1.5))
    return t, x, y, z, vx, vy, vz, E0, Jc0, h


@njit
def integrate_from_state(t, x, y, z, vx, vy, vz, E0, Jc0, h,
                         was_in, got_fp, dE_fp, passages, n_jumps, E_min,
                         m1, m2, r_sph, r_jump, rtol, atol, max_steps):
    """Integrate orbit from an arbitrary state up to max_steps; returns updated state + status.
    status: 0 = escaped (E>0 at r>=r_sph), 1 = step limit reached (can continue), 3 = step underflow.
    """
    ax1, ay1, az1, r1, r2 = accel_scalar(t, x, y, z, m1, m2)
    rsph2 = r_sph * r_sph
    rjump2 = r_jump * r_jump
    inv_m1 = 1.0 / max(m1, 1e-12)
    inv_m2 = 1.0 / max(m2, 1e-12)

    for _ in range(max_steps):
        x2 = x + h * A21 * vx; y2 = y + h * A21 * vy; z2 = z + h * A21 * vz
        vx2 = vx + h * A21 * ax1; vy2 = vy + h * A21 * ay1; vz2 = vz + h * A21 * az1
        ax2, ay2, az2, _, _ = accel_scalar(t + 0.2 * h, x2, y2, z2, m1, m2)

        x3 = x + h * (A31 * vx + A32 * vx2); y3 = y + h * (A31 * vy + A32 * vy2); z3 = z + h * (A31 * vz + A32 * vz2)
        vx3 = vx + h * (A31 * ax1 + A32 * ax2); vy3 = vy + h * (A31 * ay1 + A32 * ay2); vz3 = vz + h * (A31 * az1 + A32 * az2)
        ax3, ay3, az3, _, _ = accel_scalar(t + 0.3 * h, x3, y3, z3, m1, m2)

        x4 = x + h * (A41 * vx + A42 * vx2 + A43 * vx3)
        y4 = y + h * (A41 * vy + A42 * vy2 + A43 * vy3)
        z4 = z + h * (A41 * vz + A42 * vz2 + A43 * vz3)
        vx4 = vx + h * (A41 * ax1 + A42 * ax2 + A43 * ax3)
        vy4 = vy + h * (A41 * ay1 + A42 * ay2 + A43 * ay3)
        vz4 = vz + h * (A41 * az1 + A42 * az2 + A43 * az3)
        ax4, ay4, az4, _, _ = accel_scalar(t + 0.8 * h, x4, y4, z4, m1, m2)

        x5 = x + h * (A51 * vx + A52 * vx2 + A53 * vx3 + A54 * vx4)
        y5 = y + h * (A51 * vy + A52 * vy2 + A53 * vy3 + A54 * vy4)
        z5 = z + h * (A51 * vz + A52 * vz2 + A53 * vz3 + A54 * vz4)
        vx5 = vx + h * (A51 * ax1 + A52 * ax2 + A53 * ax3 + A54 * ax4)
        vy5 = vy + h * (A51 * ay1 + A52 * ay2 + A53 * ay3 + A54 * ay4)
        vz5 = vz + h * (A51 * az1 + A52 * az2 + A53 * az3 + A54 * az4)
        ax5, ay5, az5, _, _ = accel_scalar(t + (8.0 / 9.0) * h, x5, y5, z5, m1, m2)

        x6 = x + h * (A61 * vx + A62 * vx2 + A63 * vx3 + A64 * vx4 + A65 * vx5)
        y6 = y + h * (A61 * vy + A62 * vy2 + A63 * vy3 + A64 * vy4 + A65 * vy5)
        z6 = z + h * (A61 * vz + A62 * vz2 + A63 * vz3 + A64 * vz4 + A65 * vz5)
        vx6 = vx + h * (A61 * ax1 + A62 * ax2 + A63 * ax3 + A64 * ax4 + A65 * ax5)
        vy6 = vy + h * (A61 * ay1 + A62 * ay2 + A63 * ay3 + A64 * ay4 + A65 * ay5)
        vz6 = vz + h * (A61 * az1 + A62 * az2 + A63 * az3 + A64 * az4 + A65 * az5)
        ax6, ay6, az6, _, _ = accel_scalar(t + h, x6, y6, z6, m1, m2)

        xn = x + h * (A71 * vx + A73 * vx3 + A74 * vx4 + A75 * vx5 + A76 * vx6)
        yn = y + h * (A71 * vy + A73 * vy3 + A74 * vy4 + A75 * vy5 + A76 * vy6)
        zn = z + h * (A71 * vz + A73 * vz3 + A74 * vz4 + A75 * vz5 + A76 * vz6)
        vxn = vx + h * (A71 * ax1 + A73 * ax3 + A74 * ax4 + A75 * ax5 + A76 * ax6)
        vyn = vy + h * (A71 * ay1 + A73 * ay3 + A74 * ay4 + A75 * ay5 + A76 * ay6)
        vzn = vz + h * (A71 * az1 + A73 * az3 + A74 * az4 + A75 * az5 + A76 * az6)
        ax7, ay7, az7, r1n, r2n = accel_scalar(t + h, xn, yn, zn, m1, m2)

        ex = h * (E1 * vx + E3 * vx3 + E4 * vx4 + E5 * vx5 + E6 * vx6 + E7 * vxn)
        ey = h * (E1 * vy + E3 * vy3 + E4 * vy4 + E5 * vy5 + E6 * vy6 + E7 * vyn)
        ez = h * (E1 * vz + E3 * vz3 + E4 * vz4 + E5 * vz5 + E6 * vz6 + E7 * vzn)
        evx = h * (E1 * ax1 + E3 * ax3 + E4 * ax4 + E5 * ax5 + E6 * ax6 + E7 * ax7)
        evy = h * (E1 * ay1 + E3 * ay3 + E4 * ay4 + E5 * ay5 + E6 * ay6 + E7 * ay7)
        evz = h * (E1 * az1 + E3 * az3 + E4 * az4 + E5 * az5 + E6 * az6 + E7 * az7)

        sx = atol + rtol * max(abs(x), abs(xn))
        sy = atol + rtol * max(abs(y), abs(yn))
        sz = atol + rtol * max(abs(z), abs(zn))
        svx = atol + rtol * max(abs(vx), abs(vxn))
        svy = atol + rtol * max(abs(vy), abs(vyn))
        svz = atol + rtol * max(abs(vz), abs(vzn))
        err = math.sqrt(((ex / sx) ** 2 + (ey / sy) ** 2 + (ez / sz) ** 2 +
                         (evx / svx) ** 2 + (evy / svy) ** 2 + (evz / svz) ** 2) / 6.0)

        if err <= 1.0:
            t += h
            x = xn; y = yn; z = zn
            vx = vxn; vy = vyn; vz = vzn
            ax1 = ax7; ay1 = ay7; az1 = az7
            r1 = r1n; r2 = r2n

            er = max(err, 1e-16)
            h = h * min(5.0, max(0.2, 0.9 * er ** (-0.2)))
            r_min = min(r1, r2)
            v_mag = math.sqrt(vx * vx + vy * vy + vz * vz)
            h_loc = 0.22 * r_min / (v_mag + 1.5)
            h_ff = 0.22 * math.sqrt(r1 * r1 * r1 * inv_m1 if r1 < r2 else r2 * r2 * r2 * inv_m2)
            r2_cm = x * x + y * y + z * z
            if r2_cm < 9.0:
                h_cap = 0.35
            elif r2_cm < 100.0:
                h_cap = 0.90
            else:
                h_cap = 2.5
            if h > h_loc: h = h_loc
            if h > h_ff: h = h_ff
            if h > h_cap: h = h_cap

            rdotv = x * vx + y * vy + z * vz
            if was_in and rdotv > 0.0:
                passages += 1
                was_in = False
            elif (not was_in) and rdotv < 0.0:
                E_ap, _ = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
                if (not got_fp) and passages >= 1:
                    dE_fp = E_ap - E0
                    got_fp = True
                if E_ap < E_min:
                    E_min = E_ap
                was_in = True

            if rdotv > 0.0 and r2_cm >= rsph2:
                E_c, Jc_c = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
                if E_c > 0.0:
                    dE = E_c - E0
                    return (0, dE, Jc_c - Jc0, (dE_fp if got_fp else dE), passages, n_jumps, E_min, E_c,
                            t, x, y, z, vx, vy, vz, h, was_in, got_fp)

            if rdotv > 0.0 and r2_cm >= rjump2:
                E_j, _ = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
                if E_j < 0.0:
                    if not got_fp:
                        dE_fp = E_j - E0
                        got_fp = True
                    if E_j < E_min:
                        E_min = E_j
                    r = math.sqrt(r2_cm)
                    Ek = 0.5 * (vx * vx + vy * vy + vz * vz) - 1.0 / r
                    if Ek < -1e-12:
                        a_s = -0.5 / Ek
                        Lx = y * vz - z * vy; Ly = z * vx - x * vz; Lz = x * vy - y * vx
                        exk = (vy * Lz - vz * Ly) - x / r
                        eyk = (vz * Lx - vx * Lz) - y / r
                        ezk = (vx * Ly - vy * Lx) - z / r
                        ek = math.sqrt(exk * exk + eyk * eyk + ezk * ezk)
                        if ek > 1e-10:
                            cos_E = (1.0 - r / a_s) / ek
                            if -1.0 < cos_E < 1.0:
                                E_a = math.acos(cos_E)
                                dt = 2.0 * a_s * math.sqrt(a_s) * (math.pi - E_a + ek * math.sin(E_a))
                                ie = 1.0 / ek
                                ihx = exk * ie; ihy = eyk * ie; ihz = ezk * ie
                                re = x * ihx + y * ihy + z * ihz
                                ve = vx * ihx + vy * ihy + vz * ihz
                                t = t + dt
                                x = 2.0 * re * ihx - x; y = 2.0 * re * ihy - y; z = 2.0 * re * ihz - z
                                vx = vx - 2.0 * ve * ihx; vy = vy - 2.0 * ve * ihy; vz = vz - 2.0 * ve * ihz
                                ax1, ay1, az1, r1, r2 = accel_scalar(t, x, y, z, m1, m2)
                                was_in = True
                                n_jumps += 1
                                if h > 0.25: h = 0.25
        else:
            er = max(err, 1e-16)
            h = h * max(0.1, min(0.5, 0.9 * er ** (-0.25)))
            if h < 1e-14:
                E_end, Jc_end = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
                return (3, 0.0, Jc_end - Jc0, (dE_fp if got_fp else 0.0), passages, n_jumps, E_min, E_end,
                        t, x, y, z, vx, vy, vz, h, was_in, got_fp)

    E_end, Jc_end = ej_scalar(t, x, y, z, vx, vy, vz, m1, m2)
    return (1, E_end - E0, Jc_end - Jc0, (dE_fp if got_fp else E_end - E0), passages, n_jumps, E_min, E_end,
            t, x, y, z, vx, vy, vz, h, was_in, got_fp)


@njit(parallel=True)
def run_stage1(rp, ci, om, Om, v_inf, m1, m2, r_sph, r_jump, rtol, atol, max_steps_1):
    n = len(rp)
    st = np.empty(n, dtype=np.int32)
    dE = np.empty(n, dtype=np.float64)
    dJc = np.empty(n, dtype=np.float64)
    dEfp = np.empty(n, dtype=np.float64)
    ps = np.empty(n, dtype=np.int32)
    nj = np.empty(n, dtype=np.int32)
    Emin = np.empty(n, dtype=np.float64)
    Eend = np.empty(n, dtype=np.float64)
    # State vectors for potential Stage 2 continuation
    sv = np.empty((n, 10), dtype=np.float64)  # t, x, y, z, vx, vy, vz, E0, Jc0, h
    flags = np.empty((n, 2), dtype=np.int8)   # was_in, got_fp

    for i in prange(n):
        t0, x0, y0, z0, vx0, vy0, vz0, E0, Jc0, h0 = init_orbit_state(
            rp[i], v_inf, ci[i], om[i], Om[i], m1, m2, r_sph
        )
        res = integrate_from_state(
            t0, x0, y0, z0, vx0, vy0, vz0, E0, Jc0, h0,
            True, False, 0.0, 0, 0, E0,
            m1, m2, r_sph, r_jump, rtol, atol, max_steps_1
        )
        s = res[0]; de = res[1]; djc = res[2]; dfp = res[3]
        p = res[4]; njump = res[5]; em = res[6]; eend = res[7]

        # Smart retry ONLY for close-encounter drift (not harmless Keplerian-jump quadrupole noise)
        if s == 0 and abs(djc) > 1e-4 and njump < 5:
            res2 = integrate_from_state(
                t0, x0, y0, z0, vx0, vy0, vz0, E0, Jc0, h0,
                True, False, 0.0, 0, 0, E0,
                m1, m2, r_sph, r_jump, rtol * 0.01, atol * 0.01, max_steps_1 * 2
            )
            if res2[0] == 0 and abs(res2[2]) < abs(djc):
                res = res2
                s = res[0]; de = res[1]; djc = res[2]; dfp = res[3]
                p = res[4]; njump = res[5]; em = res[6]; eend = res[7]

        st[i] = s; dE[i] = de; dJc[i] = djc; dEfp[i] = dfp
        ps[i] = p; nj[i] = njump; Emin[i] = em; Eend[i] = eend
        sv[i, 0] = res[8]; sv[i, 1] = res[9]; sv[i, 2] = res[10]; sv[i, 3] = res[11]
        sv[i, 4] = res[12]; sv[i, 5] = res[13]; sv[i, 6] = res[14]
        sv[i, 7] = E0; sv[i, 8] = Jc0; sv[i, 9] = res[15]
        flags[i, 0] = 1 if res[16] else 0
        flags[i, 1] = 1 if res[17] else 0

    return st, dE, dJc, dEfp, ps, nj, Emin, Eend, sv, flags


@njit(parallel=True)
def run_stage2(idx_arr, sv, flags, dEfp_in, ps_in, nj_in, Emin_in,
               m1, m2, r_sph, r_jump, rtol, atol, max_steps_2):
    m = len(idx_arr)
    st = np.empty(m, dtype=np.int32)
    dE = np.empty(m, dtype=np.float64)
    dJc = np.empty(m, dtype=np.float64)
    dEfp = np.empty(m, dtype=np.float64)
    ps = np.empty(m, dtype=np.int32)
    nj = np.empty(m, dtype=np.int32)
    Emin = np.empty(m, dtype=np.float64)
    Eend = np.empty(m, dtype=np.float64)
    sv_out = np.empty((m, 10), dtype=np.float64)
    fl_out = np.empty((m, 2), dtype=np.int8)

    for k in prange(m):
        i = idx_arr[k]
        res = integrate_from_state(
            sv[i, 0], sv[i, 1], sv[i, 2], sv[i, 3],
            sv[i, 4], sv[i, 5], sv[i, 6],
            sv[i, 7], sv[i, 8], sv[i, 9],
            flags[i, 0] == 1, flags[i, 1] == 1, dEfp_in[i],
            ps_in[i], nj_in[i], Emin_in[i],
            m1, m2, r_sph, r_jump, rtol, atol, max_steps_2
        )
        st[k] = res[0]; dE[k] = res[1]; dJc[k] = res[2]; dEfp[k] = res[3]
        ps[k] = res[4]; nj[k] = res[5]; Emin[k] = res[6]; Eend[k] = res[7]
        sv_out[k, 0] = res[8]; sv_out[k, 1] = res[9]; sv_out[k, 2] = res[10]; sv_out[k, 3] = res[11]
        sv_out[k, 4] = res[12]; sv_out[k, 5] = res[13]; sv_out[k, 6] = res[14]
        sv_out[k, 7] = sv[i, 7]; sv_out[k, 8] = sv[i, 8]; sv_out[k, 9] = res[15]
        fl_out[k, 0] = 1 if res[16] else 0
        fl_out[k, 1] = 1 if res[17] else 0

    return st, dE, dJc, dEfp, ps, nj, Emin, Eend, sv_out, fl_out


def default_r_jump(q):
    mu = q / ((1.0 + q) ** 2)
    return max(5.0, 22.0 * (4.0 * mu) ** (1.0 / 3.0))


def run_r3bp_velocity_point(q, vt, n_pairs_tot, seed,
                            r_p_max=5.0, r_jump=None, r_sph=None,
                            rtol=1e-10, atol=1e-12,
                            max_steps_1=250000, max_steps_2=2000000):
    """Integrate one (q, v_tilde) point with stratified pericenter sampling & antithetic pairing."""
    m1 = 1.0 / (1.0 + q); m2 = q / (1.0 + q); mu = m1 * m2
    v2 = math.sqrt(m2)
    v_inf = vt * v2
    if r_jump is None:
        r_jump = default_r_jump(q)
    if r_sph is None:
        r_sph = max(50.0, r_jump + 20.0)

    # Stratified pericenter domains scaled to r_p_max
    if v_inf >= 1.4:
        strata = [(0.0, 0.35, 0.25), (0.35, 0.75, 0.35), (0.75, 1.5, 0.25), (1.5, r_p_max, 0.15)]
    elif q >= 0.24:
        strata = [(0.0, 1.2, 0.50), (1.2, 2.5, 0.35), (2.5, r_p_max, 0.15)]
    else:
        strata = [(0.0, 0.75, 0.28), (0.75, 1.25, 0.42), (1.25, 2.3, 0.20), (2.3, r_p_max, 0.10)]

    rng = np.random.default_rng(seed)
    H = 0.0; var_H = 0.0
    H_dir = 0.0; var_dir = 0.0
    H_cap = 0.0; var_cap = 0.0
    H_1p = 0.0; var_1p = 0.0
    H_hard = 0.0; var_hard = 0.0
    H_deep = 0.0; var_deep = 0.0
    n_orbits = 0; n_ab = 0; n_ab_deep = 0
    all_dJc = []

    for rlo, rhi, fr in strata:
        np_s = max(200, int(round(n_pairs_tot * fr)))
        b2_lo = rlo * rlo + 2.0 * rlo / (v_inf * v_inf)
        b2_hi = rhi * rhi + 2.0 * rhi / (v_inf * v_inf)
        db2 = b2_hi - b2_lo
        pref = 2.0 * math.pi * v_inf * v_inf * db2 / mu

        b2 = b2_lo + db2 * rng.random(np_s)
        iv2 = 1.0 / (v_inf * v_inf)
        rp_p = b2 / (iv2 + np.sqrt(iv2 * iv2 + b2))
        ci_p = rng.uniform(-1.0, 1.0, np_s)
        om_p = rng.uniform(0.0, 2.0 * math.pi, np_s)
        Om_p = rng.uniform(0.0, 2.0 * math.pi, np_s)

        rp = np.concatenate([rp_p, rp_p])
        ci = np.concatenate([ci_p, ci_p])
        om = np.concatenate([om_p, -om_p])
        Om = np.concatenate([Om_p, -Om_p])

        st, dE, dJc, dEfp, ps, nj, Emin, Eend, sv, flags = run_stage1(
            rp, ci, om, Om, v_inf, m1, m2, r_sph, r_jump, rtol, atol, max_steps_1
        )

        # Stage 2 continuation for unfinished (status == 1) orbits
        if max_steps_2 > 0:
            rem = np.where(st == 1)[0]
            if len(rem) > 0:
                # Shuffle rem so heavy orbits distribute evenly across prange threads
                rng.shuffle(rem)
                st2, dE2, dJc2, dEfp2, ps2, nj2, Emin2, Eend2, _, _ = run_stage2(
                    rem, sv, flags, dEfp, ps, nj, Emin,
                    m1, m2, r_sph, r_jump, rtol, atol, max_steps_2
                )
                st[rem] = st2; dE[rem] = dE2; dJc[rem] = dJc2; dEfp[rem] = dEfp2
                ps[rem] = ps2; nj[rem] = nj2; Emin[rem] = Emin2; Eend[rem] = Eend2

        ok = (st == 0)
        dEc = np.where(ok, dE, 0.0)
        d_dir = np.where(ok & (ps <= 1), dE, 0.0)
        d_cap = np.where(ok & (ps > 1), dE, 0.0)
        d_hard = np.where(ok & (ps > 1) & (dE / mu > 20.0), dE, 0.0)
        # Scale-separated non-MWH deep-capture ejection (dE > 0.25 V_bin^2, independent of q)
        d_deep = np.where(ok & (ps > 1) & (dE > 0.25), dE, 0.0)
        # First-pass energy change is well-defined for all orbits that completed passage 1
        d_1p = np.where(ok | (ps >= 1), dEfp, 0.0)

        pt = 0.5 * (dEc[:np_s] + dEc[np_s:]) * pref
        pd = 0.5 * (d_dir[:np_s] + d_dir[np_s:]) * pref
        pc = 0.5 * (d_cap[:np_s] + d_cap[np_s:]) * pref
        p1 = 0.5 * (d_1p[:np_s] + d_1p[np_s:]) * pref
        ph = 0.5 * (d_hard[:np_s] + d_hard[np_s:]) * pref
        pdp = 0.5 * (d_deep[:np_s] + d_deep[np_s:]) * pref

        H += float(np.mean(pt)); var_H += float(np.var(pt, ddof=1) / np_s)
        H_dir += float(np.mean(pd)); var_dir += float(np.var(pd, ddof=1) / np_s)
        H_cap += float(np.mean(pc)); var_cap += float(np.var(pc, ddof=1) / np_s)
        H_1p += float(np.mean(p1)); var_1p += float(np.var(p1, ddof=1) / np_s)
        H_hard += float(np.mean(ph)); var_hard += float(np.var(ph, ddof=1) / np_s)
        H_deep += float(np.mean(pdp)); var_deep += float(np.var(pdp, ddof=1) / np_s)

        n_orbits += 2 * np_s
        n_ab += int(np.sum(~ok))
        n_ab_deep += int(np.sum((~ok) & (Eend < -0.05)))
        if np.any(ok):
            all_dJc.append(np.abs(dJc[ok]))

    djc_all = np.concatenate(all_dJc) if all_dJc else np.array([0.0])
    return {
        "q": q,
        "x_m2": m2,
        "v_tilde": vt,
        "v_over_Vbin": v_inf,
        "H1": H,
        "H1_err": math.sqrt(var_H),
        "H_dir": H_dir,
        "H_dir_err": math.sqrt(var_dir),
        "H_cap": H_cap,
        "H_cap_err": math.sqrt(var_cap),
        "H_1pass": H_1p,
        "H_1pass_err": math.sqrt(var_1p),
        "H_cap_hard": H_hard,
        "H_cap_hard_err": math.sqrt(var_hard),
        "H_deep_ej": H_deep,
        "H_deep_ej_err": math.sqrt(var_deep),
        "n_orbits": n_orbits,
        "ab_frac": n_ab / n_orbits,
        "ab_deep_frac": n_ab_deep / n_orbits,
        "med_dJc": float(np.median(djc_all)),
        "p99_dJc": float(np.percentile(djc_all, 99)),
        "r_p_max": r_p_max,
        "r_jump": r_jump,
        "r_sph": r_sph,
        "max_steps_total": max_steps_1 + max_steps_2,
        "seed": seed,
    }


CSV_COLUMNS = [
    "q_label", "q", "x_m2", "v_tilde", "v_over_Vbin",
    "H1", "H1_err", "H_dir", "H_dir_err", "H_cap", "H_cap_err",
    "H_1pass", "H_1pass_err", "H_cap_hard", "H_cap_hard_err",
    "H_deep_ej", "H_deep_ej_err",
    "n_orbits", "ab_frac", "ab_deep_frac", "med_dJc", "p99_dJc",
    "r_p_max", "r_jump", "r_sph", "max_steps_total", "seed"
]


def run_survey(out_csv, q_filter=None, scale=1.0):
    set_num_threads(min(32, os.cpu_count() or 4))

    # Warmup JIT compilation
    run_r3bp_velocity_point(1.0, 0.8, 200, 1, max_steps_1=5000, max_steps_2=5000)

    # Core 6 mass ratios: q = 1, 1/2, 1/4, 1/8, 1/16, 1/64
    # (q = 1/256 and 1/1024 are handled with higher orbit counts & deeper step caps in r3bp_smallq_boost.py)
    configs = [
        ("1",    1.0,        100000, 2000000),
        ("1/2",  0.5,        100000, 2000000),
        ("1/4",  0.25,       100000, 2000000),
        ("1/8",  0.125,      100000, 2500000),
        ("1/16", 1.0 / 16.0, 100000, 3500000),
        ("1/64", 1.0 / 64.0, 120000, 4500000),
    ]

    vt_common = [
        0.02, 0.05, 0.10, 0.20, 0.35, 0.50,
        0.65, 0.72, 0.78, 0.82, 0.86, 0.90, 0.94, 0.98, 1.05,
        1.25, 1.50, 1.75, 2.00, 2.50, 3.00
    ]
    # Extra high-v points at q = 1 to map the v = 2 V_bin dip and Gould 8*pi/3 recovery
    vt_q1_extra = [
        1.5 * math.sqrt(2.0),  # v = 1.5 V_bin (vt = 2.1213)
        2.0 * math.sqrt(2.0),  # v = 2.0 V_bin (vt = 2.8284)
        2.5 * math.sqrt(2.0),  # v = 2.5 V_bin (vt = 3.5355)
        3.0 * math.sqrt(2.0),  # v = 3.0 V_bin (vt = 4.2426)
        4.0 * math.sqrt(2.0),  # v = 4.0 V_bin (vt = 5.6569)
    ]

    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    rows = []
    t_all = time.time()

    for q_idx, (qlab, q, base_orbs, ms2) in enumerate(configs):
        if q_filter is not None and qlab not in q_filter:
            continue
        vt_list = list(vt_common)
        if qlab == "1":
            vt_list = sorted(vt_list + vt_q1_extra)
        print(f"\n=== Mass ratio q = {qlab} (r_jump={default_r_jump(q):.2f}, ms2={ms2}) ===", flush=True)
        for v_idx, vt in enumerate(vt_list):
            # Allocate extra orbits to plateau (vt<=0.05), crossover (0.65..1.05), and high-v dip (v>=1.5 V_bin)
            v_inf = vt * math.sqrt(q / (1.0 + q))
            if vt <= 0.05:
                n_orbs = int(round(base_orbs * 1.4 * scale))
            elif 0.65 <= vt <= 1.05:
                n_orbs = int(round(base_orbs * 1.2 * scale))
            elif v_inf >= 1.4:
                n_orbs = int(round(base_orbs * 3.0 * scale))  # fast single-pass orbits, beat cancellation noise!
            else:
                n_orbs = int(round(base_orbs * 0.8 * scale))
            n_pairs = max(1000, n_orbs // 2)
            seed = 100000 * (q_idx + 1) + 1000 * (v_idx + 1) + 77
            t0 = time.time()
            r = run_r3bp_velocity_point(q, vt, n_pairs, seed, max_steps_1=250000, max_steps_2=ms2)
            r["q_label"] = qlab
            rows.append(r)
            dt = time.time() - t0
            print(f"  vt={vt:6.4f} (v/Vb={v_inf:5.3f}) | N={r['n_orbits']:6d} | "
                  f"H1={r['H1']:7.3f}+/-{r['H1_err']:5.3f} | Hdir={r['H_dir']:6.2f} Hcap={r['H_cap']:6.2f} "
                  f"H1p={r['H_1pass']:+6.2f} Hhard={r['H_cap_hard']:5.2f} | "
                  f"ab={r['ab_frac']:.1e} (deep={r['ab_deep_frac']:.1e}) | dJc={r['med_dJc']:.1e} | {dt:5.1f}s",
                  flush=True)

            # Flush CSV incrementally so partial progress is never lost
            with open(out_csv, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
                w.writeheader()
                for row in rows:
                    w.writerow({k: (f"{row[k]:.8g}" if isinstance(row[k], float) else row[k]) for k in CSV_COLUMNS})

    print(f"\nSurvey complete: {len(rows)} points written to {out_csv} in {time.time() - t_all:.1f}s.")


if __name__ == "__main__":
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=str, default=os.path.join(_script_dir, "data", "r3bp_survey_raw.csv"))
    ap.add_argument("--q", type=str, nargs="*", default=None, help="Optional subset of q labels, e.g. 1 1/4")
    ap.add_argument("--scale", type=float, default=1.0, help="Orbit count scale factor")
    args = ap.parse_args()
    run_survey(args.out, q_filter=args.q, scale=args.scale)
