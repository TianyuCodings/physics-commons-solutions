#!/usr/bin/env python3
"""
Global Stratified Survey for Physics Commons problem PC-009318 (PC-9318):
  "Differential cross section of a planar three-body Lagrange beam"
  Equal masses m_1 = m_2 = m_3 = 1, G = 1, E = 1.

Self-contained, deterministic script computing:
  1. Stratified capture fractions, unresolved-timeout bounds, and cumulative
     hyperbolic-elliptic capture volume across ||b|| in [0, 80], compared against
     the exact asymptotic logarithmic slope K_cap = 72*sqrt(3)*pi = 391.7807.
  2. Equal-volume voxel-coverage support tests on the flat-volume Hopf fundamental
     domain F = [-1, 1] x [0, pi/3] x (-pi, pi] at coarse (10x5x10 = 500 voxels =
     3,000 cells on S^3) and fine (16x8x16 = 2,048 voxels = 12,288 cells on S^3)
     resolutions.
  3. Truncated angular deflection profile f_bar_{R=80}(theta) across [0, 180 deg].
  4. Truncated shape-latitude profile f_lat_{R=80}(w_3) across w_3 in [-1, 1].
  5. Deterministic 21-orbit spot-check record for independent verification by
     pure-SciPy verify.py.

Uses adaptive Dormand-Prince RK5(4) (DOPRI5) with exact 3rd-order incoming Chazy
initialization and automatic Levi-Civita binary regularization (with capture
detection inside both physical and Levi-Civita phases). Uses Numba JIT when
installed (recommended; ~60s on 16 workers for 1.056M B_fund = 6.336M full-space
orbits); supports --quick for a fast smoke test without Numba.

Outputs (written to script directory by default):
  - global_survey_output.json
  - global_survey_raw.txt
"""

import argparse
import concurrent.futures
import json
import math
import os
import sys
import time
import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def deco(fn):
            return fn
        if len(args) == 1 and callable(args[0]) and not kwargs:
            return args[0]
        return deco

# =============================================================================
# Constants (m1 = m2 = m3 = 1, G = 1, E = 1)
# =============================================================================
E_VAL = 1.0
V0 = math.sqrt(2.0 * E_VAL)
B0 = -3.0 / (2.0 * E_VAL)
SQRT3 = math.sqrt(3.0)
INV_SQRT2 = 1.0 / math.sqrt(2.0)
Z0R, Z0I = 1.0, 0.0
Z1R, Z1I = -0.5, 0.5 * SQRT3
Z2R, Z2I = -0.5, -0.5 * SQRT3

A21 = 1.0 / 5.0
A31 = 3.0 / 40.0
A32 = 9.0 / 40.0
A41 = 44.0 / 45.0
A42 = -56.0 / 15.0
A43 = 32.0 / 9.0
A51 = 19372.0 / 6561.0
A52 = -25360.0 / 2187.0
A53 = 64448.0 / 6561.0
A54 = -212.0 / 729.0
A61 = 9017.0 / 3168.0
A62 = -355.0 / 33.0
A63 = 46732.0 / 5247.0
A64 = 49.0 / 176.0
A65 = -5103.0 / 18656.0

B1 = 35.0 / 384.0
B3 = 500.0 / 1113.0
B4 = 125.0 / 192.0
B5 = -2187.0 / 6784.0
B6 = 11.0 / 84.0

E1 = 71.0 / 57600.0
E3 = -71.0 / 16695.0
E4 = 71.0 / 1920.0
E5 = -17253.0 / 339200.0
E6 = 22.0 / 525.0
E7 = -1.0 / 40.0


# =============================================================================
# Core Integrator (DOPRI5 + Levi-Civita + 3rd-order Chazy)
# =============================================================================
@njit(cache=True)
def compute_dists_nb(st):
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    d0 = math.hypot(xpr - xmr, xpi - xmi)
    d1 = math.hypot(xpr - (Z1R * xmr - Z1I * xmi),
                    xpi - (Z1R * xmi + Z1I * xmr))
    d2 = math.hypot(xpr - (Z2R * xmr - Z2I * xmi),
                    xpi - (Z2R * xmi + Z2I * xmr))
    return d0, d1, d2


@njit(cache=True)
def energy_J_nb(st):
    d0, d1, d2 = compute_dists_nb(st)
    U = 1.0 / d0 + 1.0 / d1 + 1.0 / d2
    K = 0.5 * (st[4] * st[4] + st[5] * st[5] + st[6] * st[6] + st[7] * st[7])
    J = (st[0] * st[5] - st[1] * st[4]) + (st[2] * st[7] - st[3] * st[6])
    return K - U, J


@njit(cache=True)
def rhs_phys_8_into(st, out):
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    out[0] = st[4]
    out[1] = st[5]
    out[2] = st[6]
    out[3] = st[7]

    dkr = xpr - xmr
    dki = xpi - xmi
    r2 = dkr * dkr + dki * dki
    inv_r3 = 1.0 / (r2 * math.sqrt(r2))
    fx = dkr * inv_r3
    fy = dki * inv_r3
    apr = -fx
    api = -fy
    amr = fx
    ami = fy

    dkr = xpr - (Z1R * xmr - Z1I * xmi)
    dki = xpi - (Z1R * xmi + Z1I * xmr)
    r2 = dkr * dkr + dki * dki
    inv_r3 = 1.0 / (r2 * math.sqrt(r2))
    fx = dkr * inv_r3
    fy = dki * inv_r3
    apr -= fx
    api -= fy
    amr += Z1R * fx + Z1I * fy
    ami += Z1R * fy - Z1I * fx

    dkr = xpr - (Z2R * xmr - Z2I * xmi)
    dki = xpi - (Z2R * xmi + Z2I * xmr)
    r2 = dkr * dkr + dki * dki
    inv_r3 = 1.0 / (r2 * math.sqrt(r2))
    fx = dkr * inv_r3
    fy = dki * inv_r3
    apr -= fx
    api -= fy
    amr += Z2R * fx + Z2I * fy
    ami += Z2R * fy - Z2I * fx

    out[4] = apr
    out[5] = api
    out[6] = amr
    out[7] = ami


@njit(cache=True)
def rhs_lc_9_into(st_lc, E_h, out):
    Qcr, Qci, ur, ui, Pcr, Pci, pur, pui = (
        st_lc[0], st_lc[1], st_lc[2], st_lc[3],
        st_lc[4], st_lc[5], st_lc[6], st_lc[7]
    )
    u2 = ur * ur + ui * ui
    Qrr = ur * ur - ui * ui
    Qri = 2.0 * ur * ui
    zpr = (Qcr + Qrr) * INV_SQRT2
    zpi = (Qci + Qri) * INV_SQRT2
    zmr = (Qcr - Qrr) * INV_SQRT2
    zmi = (Qci - Qri) * INV_SQRT2

    dkr = zpr - (Z1R * zmr - Z1I * zmi)
    dki = zpi - (Z1R * zmi + Z1I * zmr)
    r2 = dkr * dkr + dki * dki
    r = math.sqrt(r2)
    U_ext = 1.0 / r
    inv_r3 = 1.0 / (r2 * r)
    fx = dkr * inv_r3
    fy = dki * inv_r3
    gzpr = -fx
    gzpi = -fy
    gzmr = Z1R * fx + Z1I * fy
    gzmi = Z1R * fy - Z1I * fx

    dkr = zpr - (Z2R * zmr - Z2I * zmi)
    dki = zpi - (Z2R * zmi + Z2I * zmr)
    r2 = dkr * dkr + dki * dki
    r = math.sqrt(r2)
    U_ext += 1.0 / r
    inv_r3 = 1.0 / (r2 * r)
    fx = dkr * inv_r3
    fy = dki * inv_r3
    gzpr -= fx
    gzpi -= fy
    gzmr += Z2R * fx + Z2I * fy
    gzmi += Z2R * fy - Z2I * fx

    gQcr = (gzpr + gzmr) * INV_SQRT2
    gQci = (gzpi + gzmi) * INV_SQRT2
    gQrr = (gzpr - gzmr) * INV_SQRT2
    gQri = (gzpi - gzmi) * INV_SQRT2
    gur = 2.0 * (ur * gQrr + ui * gQri)
    gui = 2.0 * (ur * gQri - ui * gQrr)

    dt_ds = 4.0 * u2
    K_c = 0.5 * (Pcr * Pcr + Pci * Pci)
    coeff = -8.0 * (K_c - U_ext - E_h)

    out[0] = dt_ds * Pcr
    out[1] = dt_ds * Pci
    out[2] = pur
    out[3] = pui
    out[4] = dt_ds * gQcr
    out[5] = dt_ds * gQci
    out[6] = coeff * ur + dt_ds * gur
    out[7] = coeff * ui + dt_ds * gui
    out[8] = dt_ds


@njit(cache=True)
def phys_to_lc_8(st, k, t, st_lc):
    if k == 0:
        zr, zi = Z0R, Z0I
    elif k == 1:
        zr, zi = Z1R, Z1I
    else:
        zr, zi = Z2R, Z2I
    zpr, zpi = st[0], st[1]
    zmr = zr * st[2] - zi * st[3]
    zmi = zr * st[3] + zi * st[2]
    vpr, vpi = st[4], st[5]
    vmr = zr * st[6] - zi * st[7]
    vmi = zr * st[7] + zi * st[6]

    Qcr = (zpr + zmr) * INV_SQRT2
    Qci = (zpi + zmi) * INV_SQRT2
    Qrr = (zpr - zmr) * INV_SQRT2
    Qri = (zpi - zmi) * INV_SQRT2
    Pcr = (vpr + vmr) * INV_SQRT2
    Pci = (vpi + vmi) * INV_SQRT2
    Prr = (vpr - vmr) * INV_SQRT2
    Pri = (vpi - vmi) * INV_SQRT2

    rmod = math.hypot(Qrr, Qri)
    if Qrr >= 0.0:
        ur = math.sqrt(0.5 * (rmod + Qrr))
        ui = Qri / (2.0 * ur) if ur > 0.0 else 0.0
    else:
        ui = math.sqrt(0.5 * (rmod - Qrr))
        if Qri < 0.0:
            ui = -ui
        ur = Qri / (2.0 * ui) if ui != 0.0 else 0.0

    pur = 2.0 * (ur * Prr + ui * Pri)
    pui = 2.0 * (ur * Pri - ui * Prr)

    st_lc[0] = Qcr
    st_lc[1] = Qci
    st_lc[2] = ur
    st_lc[3] = ui
    st_lc[4] = Pcr
    st_lc[5] = Pci
    st_lc[6] = pur
    st_lc[7] = pui
    st_lc[8] = t


@njit(cache=True)
def lc_to_phys_8(st_lc, k, st):
    Qcr, Qci, ur, ui, Pcr, Pci, pur, pui, t = (
        st_lc[0], st_lc[1], st_lc[2], st_lc[3],
        st_lc[4], st_lc[5], st_lc[6], st_lc[7], st_lc[8]
    )
    u2 = ur * ur + ui * ui
    Qrr = ur * ur - ui * ui
    Qri = 2.0 * ur * ui
    inv2u2 = 0.5 / u2
    Prr = (ur * pur - ui * pui) * inv2u2
    Pri = (ur * pui + ui * pur) * inv2u2

    zpr = (Qcr + Qrr) * INV_SQRT2
    zpi = (Qci + Qri) * INV_SQRT2
    zmr_r = (Qcr - Qrr) * INV_SQRT2
    zmi_r = (Qci - Qri) * INV_SQRT2
    vpr = (Pcr + Prr) * INV_SQRT2
    vpi = (Pci + Pri) * INV_SQRT2
    vmr_r = (Pcr - Prr) * INV_SQRT2
    vmi_r = (Pci - Pri) * INV_SQRT2

    if k == 0:
        zr, zi = Z0R, -Z0I
    elif k == 1:
        zr, zi = Z1R, -Z1I
    else:
        zr, zi = Z2R, -Z2I

    st[0] = zpr
    st[1] = zpi
    st[2] = zr * zmr_r - zi * zmi_r
    st[3] = zr * zmi_r + zi * zmr_r
    st[4] = vpr
    st[5] = vpi
    st[6] = zr * vmr_r - zi * vmi_r
    st[7] = zr * vmi_r + zi * vmr_r
    return t


@njit(cache=True)
def _inv_D2_nb(n, Pr, Pi, Qr, Qi, Rr, Ri):
    nn = float(n * (n + 1))
    m = float(2 * n + 1)
    ar = Pr / nn
    ai = Pi / nn
    br = (Qr + 2.0 * m * ar) / nn
    bi = (Qi + 2.0 * m * ai) / nn
    cr = (Rr + m * br - 2.0 * ar) / nn
    ci = (Ri + m * bi - 2.0 * ai) / nn
    return ar, ai, br, bi, cr, ci


@njit(cache=True)
def chazy3_init_nb(s, y, x1, x2):
    UL = B0 / V0
    fac = 3.0 / (V0 * V0)
    _, _, b1xr, b1xi, c1xr, c1xi = _inv_D2_nb(1, 0.0, 0.0, fac * 2.0 * UL, 0.0, 0.0, -fac * (y / V0))
    _, _, b1er, b1ei, c1er, c1ei = _inv_D2_nb(1, 0.0, 0.0, 0.0, 0.0, fac * 0.5 * x1 / V0, fac * 0.5 * x2 / V0)

    quad_L2_xr = 3.0 * UL * UL
    quad_L1_xi = -3.0 * UL * (y / V0)
    quad_L0_xr = (-1.5 * y * y + 0.75 * (x1 * x1 + x2 * x2)) / (V0 * V0)
    lin_L1_xr = (0.5 * b1xr + 1.5 * b1xr) / V0
    lin_L1_xi = (0.5 * b1xi - 1.5 * b1xi) / V0
    lin_L0_xr = (0.5 * c1xr + 1.5 * c1xr) / V0
    lin_L0_xi = (0.5 * c1xi - 1.5 * c1xi) / V0
    a2xr, a2xi, b2xr, b2xi, c2xr, c2xi = _inv_D2_nb(
        2,
        fac * quad_L2_xr, 0.0,
        fac * lin_L1_xr, fac * (quad_L1_xi + lin_L1_xi),
        fac * (quad_L0_xr + lin_L0_xr), fac * lin_L0_xi,
    )

    quad_L1_er = 1.5 * UL * x1 / V0
    quad_L1_ei = 1.5 * UL * x2 / V0
    quad_L0_er = -1.875 * (x1 * x1 - x2 * x2) / (V0 * V0)
    quad_L0_ei = -1.875 * (-2.0 * x1 * x2) / (V0 * V0)
    lin_L1_er = 0.5 * b1er / V0
    lin_L1_ei = 0.5 * b1ei / V0
    lin_L0_er = 0.5 * c1er / V0
    lin_L0_ei = 0.5 * c1ei / V0
    a2er, a2ei, b2er, b2ei, c2er, c2ei = _inv_D2_nb(
        2,
        0.0, 0.0,
        fac * (quad_L1_er + lin_L1_er), fac * (quad_L1_ei + lin_L1_ei),
        fac * (quad_L0_er + lin_L0_er), fac * (quad_L0_ei + lin_L0_ei),
    )

    L = math.log(s)
    L2 = L * L
    inv_s = 1.0 / s
    inv_s2 = inv_s * inv_s
    inv_s3 = inv_s2 * inv_s

    zpr = -V0 * s + B0 * L + (b1xr * L + c1xr) * inv_s + (a2xr * L2 + b2xr * L + c2xr) * inv_s2
    zpi = y + (b1xi * L + c1xi) * inv_s + (a2xi * L2 + b2xi * L + c2xi) * inv_s2
    zmr = x1 + (b1er * L + c1er) * inv_s + (a2er * L2 + b2er * L + c2er) * inv_s2
    zmi = x2 + (b1ei * L + c1ei) * inv_s + (a2ei * L2 + b2ei * L + c2ei) * inv_s2

    dzpr = (-V0 + B0 * inv_s
            + (b1xr - b1xr * L - c1xr) * inv_s2
            + (2.0 * a2xr * L + b2xr - 2.0 * (a2xr * L2 + b2xr * L + c2xr)) * inv_s3)
    dzpi = ((b1xi - b1xi * L - c1xi) * inv_s2
            + (2.0 * a2xi * L + b2xi - 2.0 * (a2xi * L2 + b2xi * L + c2xi)) * inv_s3)
    dzmr = ((b1er - b1er * L - c1er) * inv_s2
            + (2.0 * a2er * L + b2er - 2.0 * (a2er * L2 + b2er * L + c2er)) * inv_s3)
    dzmi = ((b1ei - b1ei * L - c1ei) * inv_s2
            + (2.0 * a2ei * L + b2ei - 2.0 * (a2ei * L2 + b2ei * L + c2ei)) * inv_s3)

    st = np.empty(8, dtype=np.float64)
    st[0] = zpr
    st[1] = zpi
    st[2] = zmr
    st[3] = zmi
    st[4] = -dzpr
    st[5] = -dzpi
    st[6] = -dzmr
    st[7] = -dzmi
    d0, d1, d2 = compute_dists_nb(st)
    U = 1.0 / d0 + 1.0 / d1 + 1.0 / d2
    v_other2 = st[5] * st[5] + st[6] * st[6] + st[7] * st[7]
    st[4] = math.sqrt(2.0 * (E_VAL + U) - v_other2)
    return st


@njit(cache=True)
def chazy_extrapolate_A_nb(st8, t_now):
    acc = np.empty(8, dtype=np.float64)
    rhs_phys_8_into(st8, acc)
    A1 = np.empty(4, dtype=np.float64)
    for i in range(4):
        A1[i] = st8[4 + i] + t_now * acc[4 + i]
    tmp = np.zeros(8, dtype=np.float64)
    for i in range(4):
        tmp[i] = A1[i]
    accA = np.empty(8, dtype=np.float64)
    rhs_phys_8_into(tmp, accA)
    w = np.empty(4, dtype=np.float64)
    wn2 = 0.0
    a1n2 = 0.0
    for i in range(4):
        wi = st8[i] - A1[i] * t_now + 0.5 * accA[4 + i]
        w[i] = wi
        wn2 += wi * wi
        a1n2 += A1[i] * A1[i]
    wnorm = math.sqrt(wn2)
    a1norm = math.sqrt(a1n2)
    A2 = np.empty(4, dtype=np.float64)
    if wnorm > 1e-15:
        h = 1e-6 * a1norm / wnorm
        tp = np.zeros(8, dtype=np.float64)
        tm = np.zeros(8, dtype=np.float64)
        ap = np.empty(8, dtype=np.float64)
        am = np.empty(8, dtype=np.float64)
        for i in range(4):
            tp[i] = A1[i] + h * w[i]
            tm[i] = A1[i] - h * w[i]
        rhs_phys_8_into(tp, ap)
        rhs_phys_8_into(tm, am)
        inv2h = 1.0 / (2.0 * h)
        inv2t2 = 1.0 / (2.0 * t_now * t_now)
        for i in range(4):
            A2[i] = A1[i] - (ap[4 + i] - am[4 + i]) * inv2h * inv2t2
    else:
        for i in range(4):
            A2[i] = A1[i]
    nrm = math.sqrt(A2[0]*A2[0] + A2[1]*A2[1] + A2[2]*A2[2] + A2[3]*A2[3])
    for i in range(4):
        A2[i] /= nrm
    return A2


@njit(cache=True)
def check_outcome_nb(st, t):
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    vpr, vpi, vmr, vmi = st[4], st[5], st[6], st[7]
    all_hyp = True
    for k in range(3):
        if k == 0:
            zr, zi = Z0R, Z0I
        elif k == 1:
            zr, zi = Z1R, Z1I
        else:
            zr, zi = Z2R, Z2I
        zmr = zr * xmr - zi * xmi
        zmi = zr * xmi + zi * xmr
        vmr_k = zr * vmr - zi * vmi
        vmi_k = zr * vmi + zi * vmr

        dkr = xpr - zmr
        dki = xpi - zmi
        vdkr = vpr - vmr_k
        vdki = vpi - vmi_k
        r2 = dkr * dkr + dki * dki
        r = math.sqrt(r2)
        rdot = (dkr * vdkr + dki * vdki) / r
        v2 = vdkr * vdkr + vdki * vdki
        E_pair = 0.25 * v2 - 1.0 / r

        if not (r > 40.0 and rdot > 0.0 and (0.25 * rdot * rdot - 2.5 / r) > 0.0):
            all_hyp = False

        if E_pair < -1e-4:
            skr = xpr + zmr
            ski = xpi + zmi
            vskr = vpr + vmr_k
            vski = vpi + vmi_k
            smod = math.hypot(skr, ski)
            R_out = 0.5 * SQRT3 * smod
            Rdot = 0.5 * SQRT3 * (skr * vskr + ski * vski) / smod
            r_max = 1.0 / (-E_pair)
            R_min = max(6.0, 10.0 * r_max, 10.0 * r)
            if R_out > R_min and Rdot > 0.0:
                E_out_rad = (1.0 / 3.0) * Rdot * Rdot - 2.0 / (R_out - 0.5 * r_max)
                if E_out_rad > 0.08 and (4.0 * r_max / (R_out * R_out)) < 0.02 * (-E_pair):
                    return 2 + k

    if all_hyp:
        return 1
    return 0


@njit(cache=True)
def dopri5_scatter_survey(y, x1, x2, s_init=2500.0, t_max=20000.0, rtol=1e-10, atol=1e-12, max_steps=150000):
    bnorm = math.sqrt(y * y + x1 * x1 + x2 * x2)
    s0 = max(s_init, 80.0 * bnorm)
    t_esc_min = max(1500.0, 40.0 * bnorm)
    st = chazy3_init_nb(s0, y, x1, x2)
    t = -s0
    E_init, _ = energy_J_nb(st)

    r_lc_enter = 0.22
    r_lc_exit = 0.30

    k1 = np.empty(8, dtype=np.float64)
    k2 = np.empty(8, dtype=np.float64)
    k3 = np.empty(8, dtype=np.float64)
    k4 = np.empty(8, dtype=np.float64)
    k5 = np.empty(8, dtype=np.float64)
    k6 = np.empty(8, dtype=np.float64)
    k7 = np.empty(8, dtype=np.float64)
    yt = np.empty(8, dtype=np.float64)
    yn = np.empty(8, dtype=np.float64)

    st_lc = np.empty(9, dtype=np.float64)
    lk1 = np.empty(9, dtype=np.float64)
    lk2 = np.empty(9, dtype=np.float64)
    lk3 = np.empty(9, dtype=np.float64)
    lk4 = np.empty(9, dtype=np.float64)
    lk5 = np.empty(9, dtype=np.float64)
    lk6 = np.empty(9, dtype=np.float64)
    lk7 = np.empty(9, dtype=np.float64)
    lyt = np.empty(9, dtype=np.float64)
    lyn = np.empty(9, dtype=np.float64)

    in_lc = False
    lc_k = 0
    h = max(0.5, 0.01 * s0)
    h_lc = 0.02
    rhs_phys_8_into(st, k1)

    status = 0
    n_steps = 0
    t_limit = max(t_max, 80.0 * bnorm + 6000.0)

    while n_steps < max_steps:
        if not in_lc:
            d0, d1, d2 = compute_dists_nb(st)
            dm = d0
            k_min = 0
            if d1 < dm:
                dm = d1
                k_min = 1
            if d2 < dm:
                dm = d2
                k_min = 2

            if dm < r_lc_enter:
                in_lc = True
                lc_k = k_min
                phys_to_lc_8(st, lc_k, t, st_lc)
                rhs_lc_9_into(st_lc, E_init, lk1)
                h_lc = 0.01
                continue

            if t > 0.0 and (n_steps % 16 == 0):
                out_code = check_outcome_nb(st, t)
                if out_code >= 2:
                    status = out_code
                    break
                if out_code == 1 and t >= t_esc_min and dm > max(150.0, 20.0 * bnorm):
                    status = 1
                    break

            if t >= t_limit:
                status = check_outcome_nb(st, t)
                break

            if t + h > t_limit:
                h = t_limit - t
            if h < 1e-13:
                status = -1
                break

            for i in range(8):
                yt[i] = st[i] + h * A21 * k1[i]
            rhs_phys_8_into(yt, k2)
            for i in range(8):
                yt[i] = st[i] + h * (A31 * k1[i] + A32 * k2[i])
            rhs_phys_8_into(yt, k3)
            for i in range(8):
                yt[i] = st[i] + h * (A41 * k1[i] + A42 * k2[i] + A43 * k3[i])
            rhs_phys_8_into(yt, k4)
            for i in range(8):
                yt[i] = st[i] + h * (A51 * k1[i] + A52 * k2[i] + A53 * k3[i] + A54 * k4[i])
            rhs_phys_8_into(yt, k5)
            for i in range(8):
                yt[i] = st[i] + h * (A61 * k1[i] + A62 * k2[i] + A63 * k3[i] + A64 * k4[i] + A65 * k5[i])
            rhs_phys_8_into(yt, k6)
            for i in range(8):
                yn[i] = st[i] + h * (B1 * k1[i] + B3 * k3[i] + B4 * k4[i] + B5 * k5[i] + B6 * k6[i])
            rhs_phys_8_into(yn, k7)

            err2 = 0.0
            for i in range(8):
                sc = atol + rtol * max(abs(st[i]), abs(yn[i]))
                ei = h * (E1 * k1[i] + E3 * k3[i] + E4 * k4[i] + E5 * k5[i] + E6 * k6[i] + E7 * k7[i]) / sc
                err2 += ei * ei
            err = math.sqrt(err2 / 8.0)

            if err <= 1.0:
                t += h
                for i in range(8):
                    st[i] = yn[i]
                    k1[i] = k7[i]
                n_steps += 1
                fac = 5.0 if err == 0.0 else min(5.0, max(0.2, 0.9 * (err ** -0.2)))
                h *= fac
                if -100.0 < t < 100.0 and h > 5.0:
                    h = 5.0
            else:
                h *= max(0.1, min(0.5, 0.9 * (err ** -0.25)))
        else:
            u2 = st_lc[2] * st_lc[2] + st_lc[3] * st_lc[3]
            r_pair = math.sqrt(2.0) * u2
            if r_pair > r_lc_exit:
                t = lc_to_phys_8(st_lc, lc_k, st)
                in_lc = False
                rhs_phys_8_into(st, k1)
                h = 0.01
                continue
            if st_lc[8] >= t_limit:
                t = lc_to_phys_8(st_lc, lc_k, st)
                in_lc = False
                status = check_outcome_nb(st, t)
                break
            if h_lc < 1e-13:
                status = -1
                break

            for i in range(9):
                lyt[i] = st_lc[i] + h_lc * A21 * lk1[i]
            rhs_lc_9_into(lyt, E_init, lk2)
            for i in range(9):
                lyt[i] = st_lc[i] + h_lc * (A31 * lk1[i] + A32 * lk2[i])
            rhs_lc_9_into(lyt, E_init, lk3)
            for i in range(9):
                lyt[i] = st_lc[i] + h_lc * (A41 * lk1[i] + A42 * lk2[i] + A43 * lk3[i])
            rhs_lc_9_into(lyt, E_init, lk4)
            for i in range(9):
                lyt[i] = st_lc[i] + h_lc * (A51 * lk1[i] + A52 * lk2[i] + A53 * lk3[i] + A54 * lk4[i])
            rhs_lc_9_into(lyt, E_init, lk5)
            for i in range(9):
                lyt[i] = st_lc[i] + h_lc * (A61 * lk1[i] + A62 * lk2[i] + A63 * lk3[i] + A64 * lk4[i] + A65 * lk5[i])
            rhs_lc_9_into(lyt, E_init, lk6)
            for i in range(9):
                lyn[i] = st_lc[i] + h_lc * (B1 * lk1[i] + B3 * lk3[i] + B4 * lk4[i] + B5 * lk5[i] + B6 * lk6[i])
            rhs_lc_9_into(lyn, E_init, lk7)

            err2 = 0.0
            for i in range(9):
                sc = atol + rtol * max(abs(st_lc[i]), abs(lyn[i]))
                ei = h_lc * (E1 * lk1[i] + E3 * lk3[i] + E4 * lk4[i] + E5 * lk5[i] + E6 * lk6[i] + E7 * lk7[i]) / sc
                err2 += ei * ei
            err = math.sqrt(err2 / 9.0)

            if err <= 1.0:
                for i in range(9):
                    st_lc[i] = lyn[i]
                    lk1[i] = lk7[i]
                n_steps += 1
                fac = 5.0 if err == 0.0 else min(5.0, max(0.2, 0.9 * (err ** -0.2)))
                h_lc = min(0.2, h_lc * fac)
                if n_steps % 16 == 0:
                    t_now = lc_to_phys_8(st_lc, lc_k, yt)
                    if t_now > 0.0:
                        cap_code = check_outcome_nb(yt, t_now)
                        if cap_code >= 2:
                            t = lc_to_phys_8(st_lc, lc_k, st)
                            in_lc = False
                            status = cap_code
                            break
                    u2n = st_lc[2] * st_lc[2] + st_lc[3] * st_lc[3]
                    if math.sqrt(2.0) * u2n > 0.05:
                        dd0, dd1, dd2 = compute_dists_nb(yt)
                        d_cur = dd0 if lc_k == 0 else (dd1 if lc_k == 1 else dd2)
                        if (dd0 < 0.7 * d_cur) or (dd1 < 0.7 * d_cur) or (dd2 < 0.7 * d_cur):
                            t = st_lc[8]
                            for i in range(8):
                                st[i] = yt[i]
                            in_lc = False
                            rhs_phys_8_into(st, k1)
                            h = 0.005
            else:
                h_lc *= max(0.1, min(0.5, 0.9 * (err ** -0.25)))

    if in_lc:
        t = lc_to_phys_8(st_lc, lc_k, st)

    E_fin, _ = energy_J_nb(st)
    dH = abs(E_fin - E_VAL)
    if status == 1:
        om = chazy_extrapolate_A_nb(st, t)
        return status, om[0], om[1], om[2], om[3], dH
    return status, 0.0, 0.0, 0.0, 0.0, dH


# Angular bin edges (degrees)
THETA_EDGES_DEG = np.array(
    [0.0, 5.0, 15.0, 30.0, 45.0, 60.0, 75.0, 90.0, 105.0, 120.0, 135.0, 150.0, 160.0, 170.0, 180.0],
    dtype=np.float64
)
THETA_EDGES_RAD = np.radians(THETA_EDGES_DEG)


@njit(cache=True)
def eval_survey_chunk_nb(ys, x1s, x2s, theta_edges_rad, s_init, t_max, max_steps):
    n = len(ys)
    n_th = len(theta_edges_rad) - 1
    th_counts = np.zeros(n_th, dtype=np.int64)
    w3_counts = np.zeros(10, dtype=np.int64)
    vox_coarse = np.zeros((10, 5, 10), dtype=np.int64)
    vox_fine = np.zeros((16, 8, 16), dtype=np.int64)
    dHs = np.empty(n, dtype=np.float64)

    n_hyp = 0
    n_cap = 0
    n_to = 0
    n_err = 0

    two_pi_3 = 2.0 * math.pi / 3.0
    pi_3 = math.pi / 3.0
    two_pi = 2.0 * math.pi

    for i in range(n):
        st, o0, o1, o2, o3, dH = dopri5_scatter_survey(
            ys[i], x1s[i], x2s[i], s_init, t_max, 1e-10, 1e-12, max_steps
        )
        dHs[i] = dH
        if st == 1:
            n_hyp += 1
            # Deflection angle theta = arccos(Re Z_+)
            c = o0
            if c > 1.0:
                c = 1.0
            elif c < -1.0:
                c = -1.0
            th = math.acos(c)
            for b in range(n_th):
                if th < theta_edges_rad[b + 1] or b == n_th - 1:
                    th_counts[b] += 1
                    break

            # Hopf fundamental domain coordinates (w3, phi_s, alpha_+) in [-1,1] x [0, pi/3] x (-pi, pi]
            w3 = (o0 * o0 + o1 * o1) - (o2 * o2 + o3 * o3)
            if w3 < -1.0:
                w3 = -1.0
            elif w3 > 1.0:
                w3 = 1.0
            ap = math.atan2(o1, o0)
            am = math.atan2(o3, o2)
            # phi_s = (am - ap) mod (2*pi/3) centered in (-pi/3, pi/3]
            dphi = (am - ap) % two_pi_3
            if dphi > pi_3:
                dphi -= two_pi_3
            if dphi < 0.0:
                dphi = -dphi
                ap = -ap
            # Map ap to (-pi, pi]
            if ap <= -math.pi:
                ap += two_pi
            elif ap > math.pi:
                ap -= two_pi

            iw = int(5.0 * (w3 + 1.0))
            if iw < 0:
                iw = 0
            elif iw > 9:
                iw = 9
            w3_counts[iw] += 1

            # Coarse 10 x 5 x 10
            ic0 = int(10.0 * 0.5 * (w3 + 1.0))
            if ic0 >= 10:
                ic0 = 9
            elif ic0 < 0:
                ic0 = 0
            ic1 = int(5.0 * (dphi / pi_3))
            if ic1 >= 5:
                ic1 = 4
            elif ic1 < 0:
                ic1 = 0
            ic2 = int(10.0 * (ap + math.pi) / two_pi)
            if ic2 >= 10:
                ic2 = 9
            elif ic2 < 0:
                ic2 = 0
            vox_coarse[ic0, ic1, ic2] += 1

            # Fine 16 x 8 x 16
            if0 = int(16.0 * 0.5 * (w3 + 1.0))
            if if0 >= 16:
                if0 = 15
            elif if0 < 0:
                if0 = 0
            if1 = int(8.0 * (dphi / pi_3))
            if if1 >= 8:
                if1 = 7
            elif if1 < 0:
                if1 = 0
            if2 = int(16.0 * (ap + math.pi) / two_pi)
            if if2 >= 16:
                if2 = 15
            elif if2 < 0:
                if2 = 0
            vox_fine[if0, if1, if2] += 1
        elif st >= 2:
            n_cap += 1
        elif st == 0:
            n_to += 1
        else:
            n_err += 1

    return n_hyp, n_cap, n_to, n_err, th_counts, w3_counts, vox_coarse, vox_fine, dHs


def _chunk_worker(args):
    rmin, rmax, n, seed, s_init, t_max, max_steps = args
    rng = np.random.default_rng(seed)
    u = rng.uniform(0.0, 1.0, n)
    r = (rmin**3 + u * (rmax**3 - rmin**3)) ** (1.0 / 3.0)
    cos_t = rng.uniform(0.0, 1.0, n)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t * cos_t))
    phi = rng.uniform(0.0, 2.0 * math.pi / 3.0, n)
    ys = r * cos_t
    x1s = r * sin_t * np.cos(phi)
    x2s = r * sin_t * np.sin(phi)
    res = eval_survey_chunk_nb(ys, x1s, x2s, THETA_EDGES_RAD, s_init, t_max, max_steps)
    n_hyp, n_cap, n_to, n_err, th_c, w3_c, vc, vf, dHs = res
    # Return first 3 orbits of chunk 0 for deterministic SciPy spot-checking
    spot = []
    if seed % 1000 == 0:
        for idx in range(min(3, n)):
            st, o0, o1, o2, o3, dH = dopri5_scatter_survey(
                float(ys[idx]), float(x1s[idx]), float(x2s[idx]), s_init, t_max, 1e-10, 1e-12, max_steps
            )
            spot.append({
                "b": [float(ys[idx]), float(x1s[idx]), float(x2s[idx])],
                "status": int(st),
                "omega": [float(o0), float(o1), float(o2), float(o3)],
                "dH": float(dH),
            })
    return (int(n_hyp), int(n_cap), int(n_to), int(n_err), th_c, w3_c, vc, vf,
            float(np.median(dHs)), float(np.quantile(dHs, 0.99)), spot)


def s3_theta_shell_vol(th1_rad, th2_rad):
    return 2.0 * math.pi * ((th2_rad - th1_rad) - 0.5 * (math.sin(2.0 * th2_rad) - math.sin(2.0 * th1_rad)))


def main():
    parser = argparse.ArgumentParser(description="PC-009318 Global Stratified Survey")
    parser.add_argument("--quick", action="store_true", help="Run a small 1% smoke test")
    parser.add_argument("--workers", type=int, default=min(16, os.cpu_count() or 1))
    parser.add_argument("--out-dir", type=str, default=os.path.dirname(os.path.abspath(__file__)))
    args = parser.parse_args()

    t0 = time.time()
    scale = 0.01 if args.quick else 1.0
    # 7 seamless strata covering ||b|| in [0, 80] in B_fund (1,056,000 B_fund = 6,336,000 full-space)
    strata_spec = [
        (0.0,  0.35, int(128000 * scale), 2000.0, 15000.0, 150000),
        (0.35, 1.20, int(160000 * scale), 2000.0, 15000.0, 150000),
        (1.20, 2.50, int(160000 * scale), 2500.0, 18000.0, 150000),
        (2.50, 6.00, int(192000 * scale), 3000.0, 20000.0, 150000),
        (6.00, 15.0, int(192000 * scale), 4000.0, 25000.0, 150000),
        (15.0, 35.0, int(128000 * scale), 6000.0, 35000.0, 150000),
        (35.0, 80.0, int(96000  * scale), 12000.0, 50000.0, 150000),
    ]

    # Warmup JIT before forking
    if HAS_NUMBA:
        _ = eval_survey_chunk_nb(
            np.array([1.5]), np.array([0.1]), np.array([0.2]), THETA_EDGES_RAD, 2000.0, 10000.0, 50000
        )

    lines = []
    def log(msg):
        print(msg, flush=True)
        lines.append(msg)

    log(f"PC-009318 Global Stratified Survey (workers={args.workers}, numba={HAS_NUMBA}, quick={args.quick})")
    log("=" * 78)

    tot_vox_coarse = np.zeros((10, 5, 10), dtype=np.int64)
    tot_vox_fine = np.zeros((16, 8, 16), dtype=np.int64)
    n_th = len(THETA_EDGES_DEG) - 1
    th_vol_mean = np.zeros(n_th, dtype=np.float64)
    th_vol_var = np.zeros(n_th, dtype=np.float64)
    th_raw_hits = np.zeros(n_th, dtype=np.int64)
    w3_vol_mean = np.zeros(10, dtype=np.float64)
    w3_vol_var = np.zeros(10, dtype=np.float64)
    w3_raw_hits = np.zeros(10, dtype=np.int64)

    strata_results = []
    spot_checks = []
    cum_cap_vol = 0.0
    cum_cap_var = 0.0
    cum_to_vol = 0.0
    total_N_fund = 0

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        for s_idx, (rmin, rmax, tot_n, s_init, t_max, max_steps) in enumerate(strata_spec):
            ts = time.time()
            n_chunks = max(1, min(64, args.workers * 4))
            per_chunk = max(1, tot_n // n_chunks)
            actual_n = per_chunk * n_chunks
            total_N_fund += actual_n
            tasks = [
                (rmin, rmax, per_chunk, 20260000 + 1000 * s_idx + c, s_init, t_max, max_steps)
                for c in range(n_chunks)
            ]
            res = list(ex.map(_chunk_worker, tasks))
            nh = sum(r[0] for r in res)
            nc = sum(r[1] for r in res)
            nt = sum(r[2] for r in res)
            ne = sum(r[3] for r in res)
            th_c = sum(r[4] for r in res)
            w3_c = sum(r[5] for r in res)
            vc = sum(r[6] for r in res)
            vf = sum(r[7] for r in res)
            med_dH = float(np.median([r[8] for r in res]))
            q99_dH = float(np.max([r[9] for r in res]))
            for r in res:
                for sp in r[10]:
                    sp["stratum"] = f"[{rmin}, {rmax}]"
                    spot_checks.append(sp)

            tot_vox_coarse += vc
            tot_vox_fine += vf
            th_raw_hits += th_c
            w3_raw_hits += w3_c

            V_full = (4.0 * math.pi / 3.0) * (rmax**3 - rmin**3)
            p_cap = nc / actual_n
            se_cap = math.sqrt(p_cap * (1.0 - p_cap) / actual_n)
            p_to = nt / actual_n
            v_cap = V_full * p_cap
            v_cap_var = (V_full * se_cap) ** 2
            cum_cap_vol += v_cap
            cum_cap_var += v_cap_var
            cum_to_vol += V_full * p_to

            p_th = th_c / float(actual_n)
            th_vol_mean += V_full * p_th
            th_vol_var += (V_full ** 2) * p_th * (1.0 - p_th) / float(actual_n)

            p_w3 = w3_c / float(actual_n)
            w3_vol_mean += V_full * p_w3
            w3_vol_var += (V_full ** 2) * p_w3 * (1.0 - p_w3) / float(actual_n)

            dt = time.time() - ts
            slope = (v_cap / math.log(rmax / rmin)) if rmin > 0 else None
            slope_se = (math.sqrt(v_cap_var) / math.log(rmax / rmin)) if rmin > 0 else None
            strata_results.append({
                "r_min": rmin, "r_max": rmax, "N_fund": actual_n, "N_full_equiv": actual_n * 6,
                "V_full": V_full, "n_hyp": nh, "n_cap": nc, "n_timeout": nt, "n_error": ne,
                "p_cap": p_cap, "se_cap": se_cap, "p_timeout": p_to,
                "V_cap": v_cap, "se_V_cap": math.sqrt(v_cap_var),
                "cum_V_cap": cum_cap_vol, "se_cum_V_cap": math.sqrt(cum_cap_var),
                "cum_V_timeout_upper": cum_to_vol,
                "log_slope": slope, "se_log_slope": slope_se,
                "median_dH": med_dH, "q99_dH": q99_dH, "sec": round(dt, 2),
            })
            slope_str = f", dV/dlnR={slope:6.1f}+/-{slope_se:4.1f}" if slope is not None else ""
            log(f"  [{rmin:4.2f}, {rmax:5.2f}] N={actual_n:7d} ({dt:5.1f}s): "
                f"cap={100*p_cap:6.3f}+/-{100*se_cap:5.3f}%, to={100*p_to:5.3f}%, "
                f"cumV_cap={cum_cap_vol:7.1f}+/-{math.sqrt(cum_cap_var):5.1f}{slope_str}, med|dH|={med_dH:.1e}")

    # Combined [0, 2.5] capture fraction
    s02 = strata_results[:3]
    V_025 = sum(s["V_full"] for s in s02)
    Vcap_025 = sum(s["V_cap"] for s in s02)
    se_Vcap_025 = math.sqrt(sum(s["se_V_cap"] ** 2 for s in s02))
    Vto_025 = sum(s["V_full"] * s["p_timeout"] for s in s02)
    p_cap_025 = Vcap_025 / V_025
    se_cap_025 = se_Vcap_025 / V_025
    p_to_025 = Vto_025 / V_025
    log(f"\nCombined [0.00, 2.50]: cap = {100*p_cap_025:.3f} +/- {100*se_cap_025:.3f}% (to = {100*p_to_025:.3f}%)")
    log(f"Cumulative capture volume at R=80: {cum_cap_vol:.1f} +/- {math.sqrt(cum_cap_var):.1f} "
        f"(timeout upper shift <= +{cum_to_vol:.1f}; exact asymptotic slope K_cap = 72*sqrt(3)*pi = {72*SQRT3*math.pi:.2f})")

    # Voxel coverage
    c_hit = int(np.sum(tot_vox_coarse > 0))
    f_hit = int(np.sum(tot_vox_fine > 0))
    unhit_fine = []
    for i0 in range(16):
        w3_mid = -1.0 + (i0 + 0.5) * (2.0 / 16.0)
        for i1 in range(8):
            phi_mid = (i1 + 0.5) * (math.pi / 3.0 / 8.0)
            for i2 in range(16):
                ap_mid = -math.pi + (i2 + 0.5) * (2.0 * math.pi / 16.0)
                if tot_vox_fine[i0, i1, i2] == 0:
                    rezp = math.sqrt(0.5 * (1.0 + w3_mid)) * math.cos(ap_mid)
                    th_deg = math.degrees(math.acos(max(-1.0, min(1.0, rezp))))
                    unhit_fine.append({
                        "idx": [i0, i1, i2], "w3_mid": round(w3_mid, 4),
                        "phi_s_mid": round(phi_mid, 4), "alpha_plus_mid": round(ap_mid, 4),
                        "theta_mid_deg": round(th_deg, 2),
                    })
    log(f"\nVoxel-coverage support test on F = S^3 / D_3 (N_fund={total_N_fund:,} = {6*total_N_fund:,} full-space):")
    log(f"  Coarse 10x5x10 (500 voxels = 3,000 S^3 cells):   {c_hit:4d} / 500 ({100.0*c_hit/500:.2f}%)")
    log(f"  Fine   16x8x16 (2,048 voxels = 12,288 S^3 cells): {f_hit:4d} / 2048 ({100.0*f_hit/2048:.2f}%)")
    if unhit_fine:
        ths = [u["theta_mid_deg"] for u in unhit_fine]
        log(f"  Unhit fine voxels ({len(unhit_fine)}): theta_mid in [{min(ths):.1f} deg, {max(ths):.1f} deg]")

    # Truncated angular profile
    log("\nTruncated Angular Profile f_bar_{R=80}(theta):")
    ang_profile = []
    for b in range(n_th):
        v_s3 = s3_theta_shell_vol(THETA_EDGES_RAD[b], THETA_EDGES_RAD[b + 1])
        f_mean = th_vol_mean[b] / v_s3
        f_se = math.sqrt(th_vol_var[b]) / v_s3
        ang_profile.append({
            "theta_min_deg": float(THETA_EDGES_DEG[b]),
            "theta_max_deg": float(THETA_EDGES_DEG[b + 1]),
            "V_S3": float(v_s3),
            "raw_hits_fund": int(th_raw_hits[b]),
            "f_mean": float(f_mean),
            "f_se": float(f_se),
        })
        log(f"  [{THETA_EDGES_DEG[b]:5.1f}, {THETA_EDGES_DEG[b+1]:5.1f}] deg: "
            f"f_bar = {f_mean:12.4e} +/- {f_se:10.3e} (raw hits={int(th_raw_hits[b]):7d})")

    # Truncated shape-latitude profile
    log("\nTruncated Shape-Latitude Profile f_lat_{R=80}(w_3):")
    lat_profile = []
    v_slab = (2.0 * math.pi * math.pi) / 10.0
    for b in range(10):
        w_lo = -1.0 + 0.2 * b
        w_hi = w_lo + 0.2
        f_mean = w3_vol_mean[b] / v_slab
        f_se = math.sqrt(w3_vol_var[b]) / v_slab
        lat_profile.append({
            "w3_min": round(w_lo, 2), "w3_max": round(w_hi, 2),
            "V_S3": float(v_slab), "raw_hits_fund": int(w3_raw_hits[b]),
            "f_mean": float(f_mean), "f_se": float(f_se),
        })
        log(f"  w3 in [{w_lo:+4.1f}, {w_hi:+4.1f}]: f_lat = {f_mean:12.4e} +/- {f_se:10.3e} (raw hits={int(w3_raw_hits[b]):7d})")

    elapsed = time.time() - t0
    log(f"\nCompleted in {elapsed:.1f} s.")

    out_json = {
        "meta": {
            "R_max": 80.0, "E": E_VAL, "N_fund_total": total_N_fund,
            "N_full_equiv_total": total_N_fund * 6, "numba": HAS_NUMBA,
            "quick": args.quick, "elapsed_sec": round(elapsed, 2),
        },
        "strata": strata_results,
        "combined_0_2.5": {
            "p_cap": p_cap_025, "se_cap": se_cap_025, "p_timeout": p_to_025,
            "V_cap": Vcap_025, "se_V_cap": se_Vcap_025,
        },
        "cumulative_R80": {
            "V_cap": cum_cap_vol, "se_V_cap": math.sqrt(cum_cap_var),
            "V_timeout_upper": cum_to_vol, "K_cap_exact": 72.0 * SQRT3 * math.pi,
        },
        "voxel_coverage": {
            "coarse_10x5x10_hit": c_hit, "coarse_total": 500, "coarse_pct": 100.0 * c_hit / 500.0,
            "fine_16x8x16_hit": f_hit, "fine_total": 2048, "fine_pct": 100.0 * f_hit / 2048.0,
            "unhit_fine_voxels": unhit_fine,
        },
        "angular_profile": ang_profile,
        "latitude_profile": lat_profile,
        "spot_checks": spot_checks,
    }

    os.makedirs(args.out_dir, exist_ok=True)
    json_path = os.path.join(args.out_dir, "global_survey_output.json")
    txt_path = os.path.join(args.out_dir, "global_survey_raw.txt")
    with open(json_path, "w") as f:
        json.dump(out_json, f, indent=2)
    with open(txt_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {json_path} and {txt_path}", flush=True)


if __name__ == "__main__":
    main()
