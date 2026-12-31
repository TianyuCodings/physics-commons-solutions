#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons problem PC-009318 (PC-9318):
  "Differential cross section of a planar three-body Lagrange beam"
  Equal masses m_1 = m_2 = m_3 = 1, G = 1, scaled to E = 1.

Uses Python 3 standard library, NumPy, and SciPy ONLY (no Numba, no network).
Independently integrates the exact Newtonian 3-body ODE and its exact 3-column
variational (tangent-map) equations using scipy.integrate.solve_ivp (DOP853)
with exact Levi-Civita regularization for close binary encounters, verifying
every analytical theorem, asymptotic constant, tabulated lower-bound benchmark
value (all 12 benchmarks, 78 verified branches), parabolic-boundary transversality
check at Delta_23, and independent pure-SciPy spot checks of the saved global
survey (global_survey_output.json) and Monte Carlo estimator
(mc_estimator_output.json) raw outputs.
"""

import concurrent.futures
import json
import math
import os
import sys
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# Core physical constants (m1 = m2 = m3 = 1, G = 1, E = 1)
# =============================================================================
E_VAL = 1.0
V0 = math.sqrt(2.0 * E_VAL)
B0 = -3.0 / (2.0 * E_VAL)
SQRT3 = math.sqrt(3.0)
INV_SQRT2 = 1.0 / math.sqrt(2.0)
ZETA = complex(-0.5, 0.5 * SQRT3)
ZETAS_C = np.array([1.0 + 0j, ZETA, ZETA * ZETA])
ZETAS_R = np.array([1.0, -0.5, -0.5])
ZETAS_I = np.array([0.0, 0.5 * SQRT3, -0.5 * SQRT3])

V_IN = np.sqrt(2.0 * E_VAL / 3.0) * ZETAS_C  # incoming Lagrange velocities


# =============================================================================
# 1. Coordinate transforms, exact ODE, Levi-Civita regularization, & Chazy maps
# =============================================================================
def q_to_z(q):
    zp = (q[0] + (ZETA * ZETA) * q[1] + ZETA * q[2]) / SQRT3
    zm = (q[0] + ZETA * q[1] + (ZETA * ZETA) * q[2]) / SQRT3
    return zp, zm


def z_to_q(zp, zm):
    return np.array([
        (zp + zm) / SQRT3,
        (ZETA * zp + (ZETA * ZETA) * zm) / SQRT3,
        ((ZETA * ZETA) * zp + ZETA * zm) / SQRT3,
    ])


def v_to_omega(v):
    zp, zm = q_to_z(v)
    om = np.array([zp.real, zp.imag, zm.real, zm.imag], dtype=np.float64)
    return om / np.linalg.norm(om)


def compute_dists(st):
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    d0 = math.hypot(xpr - xmr, xpi - xmi)
    d1 = math.hypot(xpr - (ZETAS_R[1] * xmr - ZETAS_I[1] * xmi),
                    xpi - (ZETAS_R[1] * xmi + ZETAS_I[1] * xmr))
    d2 = math.hypot(xpr - (ZETAS_R[2] * xmr - ZETAS_I[2] * xmi),
                    xpi - (ZETAS_R[2] * xmi + ZETAS_I[2] * xmr))
    return d0, d1, d2


def energy_J(st):
    d0, d1, d2 = compute_dists(st)
    U = 1.0 / d0 + 1.0 / d1 + 1.0 / d2
    K = 0.5 * (st[4] * st[4] + st[5] * st[5] + st[6] * st[6] + st[7] * st[7])
    J = (st[0] * st[5] - st[1] * st[4]) + (st[2] * st[7] - st[3] * st[6])
    return K - U, J


def rhs_phys_8(st):
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    out = np.empty(8, dtype=np.float64)
    out[0], out[1], out[2], out[3] = st[4], st[5], st[6], st[7]
    apr = api = amr = ami = 0.0
    for k in range(3):
        zr, zi = ZETAS_R[k], ZETAS_I[k]
        dkr = xpr - (zr * xmr - zi * xmi)
        dki = xpi - (zr * xmi + zi * xmr)
        r2 = dkr * dkr + dki * dki
        inv_r3 = 1.0 / (r2 * math.sqrt(r2))
        fx = dkr * inv_r3
        fy = dki * inv_r3
        apr -= fx
        api -= fy
        amr += zr * fx + zi * fy
        ami += zr * fy - zi * fx
    out[4], out[5], out[6], out[7] = apr, api, amr, ami
    return out


def rhs_phys_var(t, st):
    """Exact physical ODE + 3 variational tangent vectors (32 real variables)."""
    xpr, xpi, xmr, xmi = st[0], st[1], st[2], st[3]
    out = np.zeros(32, dtype=np.float64)
    out[0:4] = st[4:8]
    out[8:12] = st[12:16]
    out[16:20] = st[20:24]
    out[24:28] = st[28:32]

    apr = api = amr = ami = 0.0
    for k in range(3):
        zr, zi = ZETAS_R[k], ZETAS_I[k]
        dkr = xpr - (zr * xmr - zi * xmi)
        dki = xpi - (zr * xmi + zi * xmr)
        r2 = dkr * dkr + dki * dki
        inv_r2 = 1.0 / r2
        inv_r3 = inv_r2 / math.sqrt(r2)
        inv_r5 = inv_r3 * inv_r2
        fx = dkr * inv_r3
        fy = dki * inv_r3
        apr -= fx
        api -= fy
        amr += zr * fx + zi * fy
        ami += zr * fy - zi * fx

        for j in range(3):
            off = 8 + 8 * j
            dxpr, dxpi, dxmr, dxmi = st[off], st[off + 1], st[off + 2], st[off + 3]
            ddkr = dxpr - (zr * dxmr - zi * dxmi)
            ddki = dxpi - (zr * dxmi + zi * dxmr)
            c = 3.0 * (dkr * ddkr + dki * ddki) * inv_r5
            dfx = ddkr * inv_r3 - c * dkr
            dfy = ddki * inv_r3 - c * dki
            out[off + 4] -= dfx
            out[off + 5] -= dfy
            out[off + 6] += zr * dfx + zi * dfy
            out[off + 7] += zr * dfy - zi * dfx

    out[4], out[5], out[6], out[7] = apr, api, amr, ami
    return out


def phys_to_lc_var(st, k, t):
    """Map 32-var physical state+tangents to 36-var Levi-Civita state+tangents (dt=0)."""
    zr, zi = ZETAS_R[k], ZETAS_I[k]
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

    st_lc = np.empty(36, dtype=np.float64)
    st_lc[0:9] = [Qcr, Qci, ur, ui, Pcr, Pci, pur, pui, t]

    inv2u2 = 0.5 / (ur * ur + ui * ui)
    for j in range(3):
        po = 8 + 8 * j
        lo = 9 + 9 * j
        dzpr, dzpi = st[po], st[po + 1]
        dzmr = zr * st[po + 2] - zi * st[po + 3]
        dzmi = zr * st[po + 3] + zi * st[po + 2]
        dvpr, dvpi = st[po + 4], st[po + 5]
        dvmr = zr * st[po + 6] - zi * st[po + 7]
        dvmi = zr * st[po + 7] + zi * st[po + 6]

        dQcr = (dzpr + dzmr) * INV_SQRT2
        dQci = (dzpi + dzmi) * INV_SQRT2
        dQrr = (dzpr - dzmr) * INV_SQRT2
        dQri = (dzpi - dzmi) * INV_SQRT2
        dPcr = (dvpr + dvmr) * INV_SQRT2
        dPci = (dvpi + dvmi) * INV_SQRT2
        dPrr = (dvpr - dvmr) * INV_SQRT2
        dPri = (dvpi - dvmi) * INV_SQRT2

        dur = (ur * dQrr + ui * dQri) * inv2u2
        dui = (ur * dQri - ui * dQrr) * inv2u2
        dpur = 2.0 * (dur * Prr + dui * Pri + ur * dPrr + ui * dPri)
        dpui = 2.0 * (dur * Pri - dui * Prr + ur * dPri - ui * dPrr)

        st_lc[lo:lo + 9] = [dQcr, dQci, dur, dui, dPcr, dPci, dpur, dpui, 0.0]
    return st_lc


def lc_to_phys_var(st_lc, k):
    """Map 36-var LC state+tangents back to 32-var physical state+tangents at fixed t."""
    Qcr, Qci, ur, ui, Pcr, Pci, pur, pui, t = st_lc[0:9]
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

    zr, zi = ZETAS_R[k], -ZETAS_I[k]
    st = np.empty(32, dtype=np.float64)
    st[0], st[1] = zpr, zpi
    st[2] = zr * zmr_r - zi * zmi_r
    st[3] = zr * zmi_r + zi * zmr_r
    st[4], st[5] = vpr, vpi
    st[6] = zr * vmr_r - zi * vmi_r
    st[7] = zr * vmi_r + zi * vmr_r

    F = rhs_phys_8(st[0:8])
    for j in range(3):
        po = 8 + 8 * j
        lo = 9 + 9 * j
        dQcr, dQci, dur, dui, dPcr, dPci, dpur, dpui, dt = st_lc[lo:lo + 9]
        dQrr = 2.0 * (ur * dur - ui * dui)
        dQri = 2.0 * (ui * dur + ur * dui)
        rhs_r = dpur - 2.0 * (dur * Prr + dui * Pri)
        rhs_i = dpui - 2.0 * (dur * Pri - dui * Prr)
        dPrr = (ur * rhs_r - ui * rhs_i) * inv2u2
        dPri = (ur * rhs_i + ui * rhs_r) * inv2u2

        dzpr = (dQcr + dQrr) * INV_SQRT2
        dzpi = (dQci + dQri) * INV_SQRT2
        dzmr_r = (dQcr - dQrr) * INV_SQRT2
        dzmi_r = (dQci - dQri) * INV_SQRT2
        dvpr = (dPcr + dPrr) * INV_SQRT2
        dvpi = (dPci + dPri) * INV_SQRT2
        dvmr_r = (dPcr - dPrr) * INV_SQRT2
        dvmi_r = (dPci - dPri) * INV_SQRT2

        st[po + 0] = dzpr - F[0] * dt
        st[po + 1] = dzpi - F[1] * dt
        st[po + 2] = (zr * dzmr_r - zi * dzmi_r) - F[2] * dt
        st[po + 3] = (zr * dzmi_r + zi * dzmr_r) - F[3] * dt
        st[po + 4] = dvpr - F[4] * dt
        st[po + 5] = dvpi - F[5] * dt
        st[po + 6] = (zr * dvmr_r - zi * dvmi_r) - F[6] * dt
        st[po + 7] = (zr * dvmi_r + zi * dvmr_r) - F[7] * dt
    return st, t


def rhs_lc_var(tau, st_lc, E_h):
    """Exact Levi-Civita ODE + 3 variational tangent vectors (36 vars, dE_h = 0)."""
    Qcr, Qci, ur, ui, Pcr, Pci, pur, pui = st_lc[0:8]
    u2 = ur * ur + ui * ui
    Qrr = ur * ur - ui * ui
    Qri = 2.0 * ur * ui
    zpr = (Qcr + Qrr) * INV_SQRT2
    zpi = (Qci + Qri) * INV_SQRT2
    zmr = (Qcr - Qrr) * INV_SQRT2
    zmi = (Qci - Qri) * INV_SQRT2

    U_ext = 0.0
    gzpr = gzpi = gzmr = gzmi = 0.0
    dkrs = [0.0, 0.0]
    dkis = [0.0, 0.0]
    ir3s = [0.0, 0.0]
    ir5s = [0.0, 0.0]
    for idx in range(2):
        k = idx + 1
        zr, zi = ZETAS_R[k], ZETAS_I[k]
        dkr = zpr - (zr * zmr - zi * zmi)
        dki = zpi - (zr * zmi + zi * zmr)
        r2 = dkr * dkr + dki * dki
        inv_r2 = 1.0 / r2
        r = math.sqrt(r2)
        U_ext += 1.0 / r
        inv_r3 = inv_r2 / r
        inv_r5 = inv_r3 * inv_r2
        dkrs[idx], dkis[idx], ir3s[idx], ir5s[idx] = dkr, dki, inv_r3, inv_r5
        fx = dkr * inv_r3
        fy = dki * inv_r3
        gzpr -= fx
        gzpi -= fy
        gzmr += zr * fx + zi * fy
        gzmi += zr * fy - zi * fx

    gQcr = (gzpr + gzmr) * INV_SQRT2
    gQci = (gzpi + gzmi) * INV_SQRT2
    gQrr = (gzpr - gzmr) * INV_SQRT2
    gQri = (gzpi - gzmi) * INV_SQRT2
    gur = 2.0 * (ur * gQrr + ui * gQri)
    gui = 2.0 * (ur * gQri - ui * gQrr)

    dt_ds = 4.0 * u2
    K_c = 0.5 * (Pcr * Pcr + Pci * Pci)
    coeff = -8.0 * (K_c - U_ext - E_h)

    out = np.empty(36, dtype=np.float64)
    out[0] = dt_ds * Pcr
    out[1] = dt_ds * Pci
    out[2] = pur
    out[3] = pui
    out[4] = dt_ds * gQcr
    out[5] = dt_ds * gQci
    out[6] = coeff * ur + dt_ds * gur
    out[7] = coeff * ui + dt_ds * gui
    out[8] = dt_ds

    for j in range(3):
        off = 9 + 9 * j
        dQcr, dQci, dur, dui, dPcr, dPci, dpur, dpui = st_lc[off:off + 8]
        ddt_ds = 8.0 * (ur * dur + ui * dui)
        dQrr = 2.0 * (ur * dur - ui * dui)
        dQri = 2.0 * (ui * dur + ur * dui)
        dzpr = (dQcr + dQrr) * INV_SQRT2
        dzpi = (dQci + dQri) * INV_SQRT2
        dzmr = (dQcr - dQrr) * INV_SQRT2
        dzmi = (dQci - dQri) * INV_SQRT2

        dU_ext = 0.0
        dgzpr = dgzpi = dgzmr = dgzmi = 0.0
        for idx in range(2):
            k = idx + 1
            zr, zi = ZETAS_R[k], ZETAS_I[k]
            dkr, dki, inv_r3, inv_r5 = dkrs[idx], dkis[idx], ir3s[idx], ir5s[idx]
            ddkr = dzpr - (zr * dzmr - zi * dzmi)
            ddki = dzpi - (zr * dzmi + zi * dzmr)
            dot = dkr * ddkr + dki * ddki
            dU_ext -= dot * inv_r3
            c = 3.0 * dot * inv_r5
            dfx = ddkr * inv_r3 - c * dkr
            dfy = ddki * inv_r3 - c * dki
            dgzpr -= dfx
            dgzpi -= dfy
            dgzmr += zr * dfx + zi * dfy
            dgzmi += zr * dfy - zi * dfx

        dgQcr = (dgzpr + dgzmr) * INV_SQRT2
        dgQci = (dgzpi + dgzmi) * INV_SQRT2
        dgQrr = (dgzpr - dgzmr) * INV_SQRT2
        dgQri = (dgzpi - dgzmi) * INV_SQRT2
        dgur = 2.0 * (dur * gQrr + ur * dgQrr + dui * gQri + ui * dgQri)
        dgui = 2.0 * (dur * gQri + ur * dgQri - dui * gQrr - ui * dgQrr)
        dcoeff = -8.0 * (Pcr * dPcr + Pci * dPci - dU_ext)

        out[off + 0] = ddt_ds * Pcr + dt_ds * dPcr
        out[off + 1] = ddt_ds * Pci + dt_ds * dPci
        out[off + 2] = dpur
        out[off + 3] = dpui
        out[off + 4] = ddt_ds * gQcr + dt_ds * dgQcr
        out[off + 5] = ddt_ds * gQci + dt_ds * dgQci
        out[off + 6] = dcoeff * ur + coeff * dur + ddt_ds * gur + dt_ds * dgur
        out[off + 7] = dcoeff * ui + coeff * dui + ddt_ds * gui + dt_ds * dgui
        out[off + 8] = ddt_ds
    return out


def rhs_lc_9(tau, st_lc, E_h):
    """State-only 9-var Levi-Civita ODE for fast pure-SciPy spot-checks."""
    Qcr, Qci, ur, ui, Pcr, Pci, pur, pui = st_lc[0:8]
    u2 = ur * ur + ui * ui
    Qrr = ur * ur - ui * ui
    Qri = 2.0 * ur * ui
    zpr = (Qcr + Qrr) * INV_SQRT2
    zpi = (Qci + Qri) * INV_SQRT2
    zmr = (Qcr - Qrr) * INV_SQRT2
    zmi = (Qci - Qri) * INV_SQRT2

    U_ext = 0.0
    gzpr = gzpi = gzmr = gzmi = 0.0
    for k in (1, 2):
        zr, zi = ZETAS_R[k], ZETAS_I[k]
        dkr = zpr - (zr * zmr - zi * zmi)
        dki = zpi - (zr * zmi + zi * zmr)
        r2 = dkr * dkr + dki * dki
        r = math.sqrt(r2)
        U_ext += 1.0 / r
        inv_r3 = 1.0 / (r2 * r)
        fx = dkr * inv_r3
        fy = dki * inv_r3
        gzpr -= fx
        gzpi -= fy
        gzmr += zr * fx + zi * fy
        gzmi += zr * fy - zi * fx

    gQcr = (gzpr + gzmr) * INV_SQRT2
    gQci = (gzpi + gzmi) * INV_SQRT2
    gQrr = (gzpr - gzmr) * INV_SQRT2
    gQri = (gzpi - gzmi) * INV_SQRT2
    gur = 2.0 * (ur * gQrr + ui * gQri)
    gui = 2.0 * (ur * gQri - ui * gQrr)

    dt_ds = 4.0 * u2
    K_c = 0.5 * (Pcr * Pcr + Pci * Pci)
    coeff = -8.0 * (K_c - U_ext - E_h)
    return np.array([
        dt_ds * Pcr, dt_ds * Pci, pur, pui,
        dt_ds * gQcr, dt_ds * gQci,
        coeff * ur + dt_ds * gur, coeff * ui + dt_ds * gui,
        dt_ds,
    ], dtype=np.float64)


def _inv_D2_c(n, P, Q, R):
    nn = float(n * (n + 1))
    m = float(2 * n + 1)
    a = P / nn
    b = (Q + 2.0 * m * a) / nn
    c = (R + m * b - 2.0 * a) / nn
    return a, b, c


def chazy3_init(s, y, x1, x2, exact_E=True):
    """Exact 3rd-order incoming Chazy expansion at t = -s (E = 1)."""
    UL = B0 / V0
    fac = 3.0 / (V0 * V0)
    z = complex(x1, x2)
    _, b1x, c1x = _inv_D2_c(1, 0.0, fac * 2.0 * UL, -fac * (1j * y / V0))
    _, b1e, c1e = _inv_D2_c(1, 0.0, 0.0, fac * 0.5 * z / V0)

    quad_L2_x = 3.0 * UL * UL
    quad_L1_x = -3.0 * UL * (1j * y / V0)
    quad_L0_x = (-1.5 * y * y + 0.75 * (x1 * x1 + x2 * x2)) / (V0 * V0)
    lin_L1_x = (0.5 * b1x + 1.5 * b1x.conjugate()) / V0
    lin_L0_x = (0.5 * c1x + 1.5 * c1x.conjugate()) / V0
    a2x, b2x, c2x = _inv_D2_c(2, fac * quad_L2_x, fac * (quad_L1_x + lin_L1_x), fac * (quad_L0_x + lin_L0_x))

    quad_L1_e = 1.5 * UL * z / V0
    quad_L0_e = -1.875 * (z.conjugate() ** 2) / (V0 * V0)
    lin_L1_e = 0.5 * b1e / V0
    lin_L0_e = 0.5 * c1e / V0
    a2e, b2e, c2e = _inv_D2_c(2, 0.0, fac * (quad_L1_e + lin_L1_e), fac * (quad_L0_e + lin_L0_e))

    L = math.log(s)
    L2 = L * L
    inv_s = 1.0 / s
    inv_s2 = inv_s * inv_s
    inv_s3 = inv_s2 * inv_s

    zp = -V0 * s + B0 * L + 1j * y + (b1x * L + c1x) * inv_s + (a2x * L2 + b2x * L + c2x) * inv_s2
    zm = z + (b1e * L + c1e) * inv_s + (a2e * L2 + b2e * L + c2e) * inv_s2
    dzp_ds = (-V0 + B0 * inv_s
              + (b1x - b1x * L - c1x) * inv_s2
              + (2.0 * a2x * L + b2x - 2.0 * (a2x * L2 + b2x * L + c2x)) * inv_s3)
    dzm_ds = ((b1e - b1e * L - c1e) * inv_s2
              + (2.0 * a2e * L + b2e - 2.0 * (a2e * L2 + b2e * L + c2e)) * inv_s3)

    st = np.array([zp.real, zp.imag, zm.real, zm.imag,
                   -dzp_ds.real, -dzp_ds.imag, -dzm_ds.real, -dzm_ds.imag], dtype=np.float64)
    if exact_E:
        d0, d1, d2 = compute_dists(st)
        U = 1.0 / d0 + 1.0 / d1 + 1.0 / d2
        v_other2 = st[5] * st[5] + st[6] * st[6] + st[7] * st[7]
        st[4] = math.sqrt(2.0 * (E_VAL + U) - v_other2)
    return st


def chazy3_init_var(s, y, x1, x2):
    st32 = np.empty(32, dtype=np.float64)
    st32[0:8] = chazy3_init(s, y, x1, x2, True)
    eps = 1e-6
    st32[8:16] = (chazy3_init(s, y + eps, x1, x2, True) - chazy3_init(s, y - eps, x1, x2, True)) / (2.0 * eps)
    st32[16:24] = (chazy3_init(s, y, x1 + eps, x2, True) - chazy3_init(s, y, x1 - eps, x2, True)) / (2.0 * eps)
    st32[24:32] = (chazy3_init(s, y, x1, x2 + eps, True) - chazy3_init(s, y, x1, x2 - eps, True)) / (2.0 * eps)
    return st32


def chazy_extrapolate_A(st8, t_now):
    acc = rhs_phys_8(st8)
    A1 = st8[4:8] + t_now * acc[4:8]
    tmp = np.zeros(8, dtype=np.float64)
    tmp[0:4] = A1
    accA = rhs_phys_8(tmp)
    w = st8[0:4] - A1 * t_now + 0.5 * accA[4:8]
    wnorm = float(np.linalg.norm(w))
    if wnorm > 1e-15:
        h = 1e-6 * float(np.linalg.norm(A1)) / wnorm
        tp = np.zeros(8); tm = np.zeros(8)
        tp[0:4] = A1 + h * w; tm[0:4] = A1 - h * w
        dgrad = (rhs_phys_8(tp)[4:8] - rhs_phys_8(tm)[4:8]) / (2.0 * h)
        A2 = A1 - dgrad / (2.0 * t_now * t_now)
    else:
        A2 = A1
    return A2 / np.linalg.norm(A2)


def chazy_extrapolate_omega_and_jac(st32, t_now):
    st0 = st32[0:8]
    omega = chazy_extrapolate_A(st0, t_now)
    Dw = np.empty((4, 3), dtype=np.float64)
    for j in range(3):
        v = st32[8 + 8 * j:16 + 8 * j]
        tn = float(np.linalg.norm(v))
        if tn == 0.0:
            Dw[:, j] = 0.0
            continue
        eps = 1e-6 * max(1.0, t_now) / tn
        om_p = chazy_extrapolate_A(st0 + eps * v, t_now)
        om_m = chazy_extrapolate_A(st0 - eps * v, t_now)
        Dw[:, j] = (om_p - om_m) / (2.0 * eps)
    det4 = float(np.linalg.det(np.column_stack([omega, Dw])))
    return omega, Dw, det4


def scipy_scatter_with_jac(y, x1, x2, s_init=30000.0, t_escape=5000.0, rtol=1e-13, atol=1e-14):
    """
    Pure-SciPy (DOP853) exact 3-body + variational Jacobian integrator with automatic
    Levi-Civita regularization for close binary encounters.
    """
    bnorm = math.sqrt(y * y + x1 * x1 + x2 * x2)
    s0 = max(s_init, 150.0 * bnorm)
    t_end = max(t_escape, 60.0 * bnorm)
    st = chazy3_init_var(s0, y, x1, x2)
    t = -s0
    E_init, _ = energy_J(st[0:8])
    J_exact = -V0 * y

    r_lc_enter = 0.18
    r_lc_exit = 0.25
    dmin_ever = 1e30

    def ev_enter_lc(ti, yi):
        return min(compute_dists(yi[0:8])) - r_lc_enter
    ev_enter_lc.terminal = True
    ev_enter_lc.direction = -1.0

    def ev_exit_lc(tau, ylc):
        u2 = ylc[2] * ylc[2] + ylc[3] * ylc[3]
        return math.sqrt(2.0) * u2 - r_lc_exit
    ev_exit_lc.terminal = True
    ev_exit_lc.direction = 1.0

    for _seg in range(400):
        if t >= t_end - 1e-9:
            break
        d0, d1, d2 = compute_dists(st[0:8])
        dm = min(d0, d1, d2)
        dmin_ever = min(dmin_ever, dm)
        if dm <= r_lc_enter + 1e-9:
            lc_k = 0 if (d0 <= d1 and d0 <= d2) else (1 if d1 <= d2 else 2)
            st_lc = phys_to_lc_var(st, lc_k, t)
            sol_lc = solve_ivp(
                lambda tau, yy: rhs_lc_var(tau, yy, E_init),
                (0.0, 200.0), st_lc, method="DOP853",
                events=ev_exit_lc, rtol=rtol, atol=atol
            )
            u2_arr = sol_lc.y[2] ** 2 + sol_lc.y[3] ** 2
            dmin_ever = min(dmin_ever, math.sqrt(2.0) * float(np.min(u2_arr)))
            st_lc = sol_lc.y[:, -1]
            st, t = lc_to_phys_var(st_lc, lc_k)
        else:
            sol = solve_ivp(
                rhs_phys_var, (t, t_end), st, method="DOP853",
                events=ev_enter_lc, rtol=rtol, atol=atol
            )
            st = sol.y[:, -1]
            t = float(sol.t[-1])
            d0, d1, d2 = compute_dists(st[0:8])
            dmin_ever = min(dmin_ever, min(d0, d1, d2))

    d0, d1, d2 = compute_dists(st[0:8])
    dm = min(d0, d1, d2)
    d_req = max(t_escape, 60.0 * bnorm)
    if dm < d_req:
        t_extra = t + max(6000.0, 2.5 * d_req)
        sol = solve_ivp(rhs_phys_var, (t, t_extra), st, method="DOP853",
                        events=ev_enter_lc, rtol=rtol, atol=atol)
        st = sol.y[:, -1]
        t = float(sol.t[-1])

    E_fin, J_fin = energy_J(st[0:8])
    dH = abs(E_fin - E_VAL)
    dJ = abs(J_fin - J_exact)
    omega, Dw, det4 = chazy_extrapolate_omega_and_jac(st, t)
    return omega, Dw, det4, dmin_ever, t, dH, dJ


def scipy_classify_state_only(b, s_init=4000.0, t_end=15000.0):
    """Pure-SciPy DOP853+LC state-only classifier for spot-checking survey/MC orbits."""
    y, x1, x2 = b
    bn = math.sqrt(y * y + x1 * x1 + x2 * x2)
    s0 = max(s_init, 100.0 * bn)
    te = max(t_end, 50.0 * bn)
    st = chazy3_init(s0, y, x1, x2, True)
    t = -s0
    E_init, _ = energy_J(st)
    r_enter, r_exit = 0.20, 0.28

    def rhs8(ti, yi):
        return rhs_phys_8(yi)

    def ev_enter(ti, yi):
        return min(compute_dists(yi)) - r_enter
    ev_enter.terminal = True
    ev_enter.direction = -1.0

    def ev_exit(tau, ylc):
        return math.sqrt(2.0) * (ylc[2] ** 2 + ylc[3] ** 2) - r_exit
    ev_exit.terminal = True
    ev_exit.direction = 1.0

    def check_cap_hyp(s8):
        xpr, xpi, xmr, xmi, vpr, vpi, vmr, vmi = s8
        all_hyp = True
        for k in range(3):
            zr, zi = ZETAS_R[k], ZETAS_I[k]
            zmr = zr * xmr - zi * xmi
            zmi = zr * xmi + zi * xmr
            vmrk = zr * vmr - zi * vmi
            vmik = zr * vmi + zi * vmr
            dkr, dki = xpr - zmr, xpi - zmi
            vdkr, vdki = vpr - vmrk, vpi - vmik
            r = math.hypot(dkr, dki)
            rdot = (dkr * vdkr + dki * vdki) / r
            E_pair = 0.25 * (vdkr * vdkr + vdki * vdki) - 1.0 / r
            if not (r > 30.0 and rdot > 0.0 and (0.25 * rdot * rdot - 2.5 / r) > 0.0):
                all_hyp = False
            if E_pair < -1e-4:
                skr, ski = xpr + zmr, xpi + zmi
                vskr, vski = vpr + vmrk, vpi + vmik
                smod = math.hypot(skr, ski)
                R_out = 0.5 * SQRT3 * smod
                Rdot = 0.5 * SQRT3 * (skr * vskr + ski * vski) / smod
                r_max = 1.0 / (-E_pair)
                if R_out > max(6.0, 10.0 * r_max, 10.0 * r) and Rdot > 0.0:
                    if (1.0 / 3.0) * Rdot * Rdot - 2.0 / (R_out - 0.5 * r_max) > 0.08:
                        return 2 + k
        return 1 if all_hyp else 0

    for _ in range(300):
        if t >= te:
            break
        if t > 0.0:
            code = check_cap_hyp(st)
            if code >= 2:
                return code, None
        d0, d1, d2 = compute_dists(st)
        if min(d0, d1, d2) <= r_enter + 1e-9:
            lc_k = 0 if (d0 <= d1 and d0 <= d2) else (1 if d1 <= d2 else 2)
            st32 = np.zeros(32); st32[:8] = st
            st_lc = phys_to_lc_var(st32, lc_k, t)[:9]
            sol_lc = solve_ivp(lambda tau, yy: rhs_lc_9(tau, yy, E_init), (0.0, 40.0), st_lc,
                               method="DOP853", events=ev_exit, rtol=1e-12, atol=1e-13)
            s36 = np.zeros(36); s36[:9] = sol_lc.y[:, -1]
            sp, t = lc_to_phys_var(s36, lc_k)
            st = sp[:8]
            if t > 0.0:
                code = check_cap_hyp(st)
                if code >= 2:
                    return code, None
        else:
            sol = solve_ivp(rhs8, (t, te), st, method="DOP853", events=ev_enter, rtol=1e-12, atol=1e-13)
            st = sol.y[:, -1]
            t = float(sol.t[-1])

    code = check_cap_hyp(st)
    if code == 1:
        return 1, chazy_extrapolate_A(st, t)
    return code, None


def _worker_eval(args):
    y, x1, x2, s_init, t_escape, rtol, atol = args
    return scipy_scatter_with_jac(y, x1, x2, s_init=s_init, t_escape=t_escape, rtol=rtol, atol=atol)


def _worker_spot(b):
    return scipy_classify_state_only(b)


# =============================================================================
# 2. Analytic helper formulas for Born, single-binary, double-binary, capture
# =============================================================================
def rot_pair(v, i, j, chi):
    out = v.copy()
    vcm = 0.5 * (v[i] + v[j])
    vrel = (v[i] - v[j]) * np.exp(1j * chi)
    out[i] = vcm + 0.5 * vrel
    out[j] = vcm - 0.5 * vrel
    return out


def delta_v0_tidal(phi):
    t1 = 0.5 * phi - 5.0 * math.pi / 12.0
    t2 = 0.5 * phi + 5.0 * math.pi / 12.0
    return (0.25 / E_VAL) * (math.tan(t1) + math.tan(t2) - 2.0 * SQRT3 * math.log(abs(math.cos(t1) / math.cos(t2))))


def b_from_v0_a(v0, a):
    x1 = a.real / SQRT3
    ypx2 = 2.0 * a.imag / SQRT3
    return 0.5 * (ypx2 + v0), x1, 0.5 * (ypx2 - v0)


def half_line_coulomb(r0, v):
    rm = abs(r0)
    vm = abs(v)
    vh = v / vm
    return (r0 / rm + vh) / (vm * (rm + (r0.conjugate() * vh).real))


def broken_line_dv1(a_vec, chi):
    v_out = rot_pair(V_IN, 1, 2, chi)
    r0 = -a_vec
    return (half_line_coulomb(r0, -(V_IN[1] - V_IN[0])) +
            half_line_coulomb(r0, -(V_IN[2] - V_IN[0])) +
            half_line_coulomb(r0, +(v_out[1] - V_IN[0])) +
            half_line_coulomb(r0, +(v_out[2] - V_IN[0])))


def det_dv1_da(a_vec, chi):
    R = abs(a_vec)
    phi = math.atan2(a_vec.imag, a_vec.real)
    eps = 1e-7
    g0 = broken_line_dv1(np.exp(1j * phi), chi)
    gp = (broken_line_dv1(np.exp(1j * (phi + eps)), chi) -
          broken_line_dv1(np.exp(1j * (phi - eps)), chi)) / (2.0 * eps)
    return -(g0.conjugate() * gp).imag / (R ** 4)


def coulomb_seg_integral(r0, u, s_a, s_b):
    um = abs(u)
    uh = u / um
    p = (uh.conjugate() * r0).real
    r_perp = r0 - p * uh
    d = abs(r_perp)

    def anti(s):
        if math.isinf(s):
            sgn = 1.0 if s > 0 else -1.0
            vp = (r_perp / (d * d)) * sgn if d > 1e-14 else 0j
            return vp / um
        x = p + um * s
        rm = math.hypot(d, x)
        if d > 1e-14:
            return ((r_perp / (d * d)) * (x / rm) + uh * (-1.0 / rm)) / um
        return (uh * (-1.0 / abs(x))) / um

    return anti(s_b) - anti(s_a)


def double_binary_asymptotics(chi1, chi2):
    v_mid = rot_pair(V_IN, 1, 2, chi1)
    v_fin = rot_pair(v_mid, 0, 1, chi2)
    w12 = v_mid[1] - V_IN[0]
    u12 = abs(w12)

    dv = np.zeros(3, dtype=np.complex128)
    def add_imp(i, j, Iij, sgn=1.0):
        dv[i] -= sgn * Iij
        dv[j] += sgn * Iij

    add_imp(0, 1, coulomb_seg_integral(w12, V_IN[0] - V_IN[1], -math.inf, 0.0), +1.0)
    add_imp(0, 2, coulomb_seg_integral(w12, V_IN[0] - V_IN[2], -math.inf, 0.0), +1.0)
    dv = rot_pair(dv, 1, 2, chi1)
    add_imp(0, 2, coulomb_seg_integral(w12, v_mid[0] - v_mid[2], 0.0, 1.0), +1.0)
    add_imp(1, 2, coulomb_seg_integral(0j, v_mid[1] - v_mid[2], 1.0, math.inf), -1.0)
    add_imp(0, 1, coulomb_seg_integral(w12, v_mid[0] - v_mid[1], -math.inf, 0.0), -1.0)
    dv = rot_pair(dv, 0, 1, chi2)
    rT = v_mid[1] - v_mid[2]
    add_imp(0, 2, coulomb_seg_integral(rT, v_fin[0] - v_fin[2], 0.0, math.inf), +1.0)
    add_imp(1, 2, coulomb_seg_integral(rT, v_fin[1] - v_fin[2], 0.0, math.inf), +1.0)

    dE_chk = float(np.sum(np.conj(v_fin) * dv).real)
    om = v_to_omega(v_fin)
    zpd, zmd = q_to_z(dv / math.sqrt(2.0 * E_VAL))
    W = np.array([zpd.real, zpd.imag, zmd.real, zmd.imag])
    W_tan = W - np.dot(W, om) * om

    eps = 1e-7
    d1 = (v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, chi1 + eps), 0, 1, chi2)) -
          v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, chi1 - eps), 0, 1, chi2))) / (2.0 * eps)
    d2 = (v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, chi1), 0, 1, chi2 + eps)) -
          v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, chi1), 0, 1, chi2 - eps))) / (2.0 * eps)
    M3 = np.column_stack([om, d1, d2])
    n_raw = np.array([((-1) ** (3 + idx)) * np.linalg.det(np.delete(M3, idx, axis=0)) for idx in range(4)])
    A_dbl = float(np.linalg.norm(n_raw))
    n_unit = n_raw / A_dbl
    kappa = float(np.dot(n_unit, W_tan))
    C_dbl = abs(kappa) / (6.0 * E_VAL * u12 * (math.sin(0.5 * chi1) ** 2) * (math.sin(0.5 * chi2) ** 2) * A_dbl)
    return om, n_unit, A_dbl, kappa, C_dbl, dE_chk


# =============================================================================
# 3. Tabulated 12-Benchmark Atlas (78 verified branches; certified lower bounds)
#    Format per branch: (b_vec, sgn_det, f_branch, is_codim2_binary_collision)
# =============================================================================
BENCHMARK_ATLAS = [
    ("P1_Born",
     [0.9981053979093212, -0.05988632387455927, 0.009981053979093213, 0.009981053979093213],
     3.0673831367e+09,
     [
      ([57.32417122370617, 24.188091541911255, 18.21010989722474], +1, 3.0673831366e+09, False),
      ([-0.05156755621284656, -0.1170265648827423, -0.13186563566248177], +1, 9.8570695048e-04, False),
      ([-0.050321558976767156, -0.05400542700277841, 0.1588489366061787], +1, 8.1387135709e-04, False),
      ([-0.0493482129936619, 0.15771028631650735, -0.031027028569796753], +1, 7.0640972263e-04, False),
      ([0.04148757126826612, -0.0536710007230029, -0.15838814653989744], +1, 7.0307915620e-04, False),
      ([0.0399765242015448, 0.15183736493195313, 0.029083250307966782], +1, 5.2498003465e-04, False),
      ([0.039801332649762954, -0.10058054686499879, 0.11595167443302352], +1, 5.1911518251e-04, False),
     ]),
    ("P2_Lagrange90",
     [0.0, -1.0, 0.0, 0.0],
     3.7754603923e+00,
     [
      ([-1.5517314535752798, -1.0240203210002803, -1.2941441516022318], +1, 1.2366158332e+00, False),
      ([-1.5517314535752798, -0.6087515509464526, 1.5338996877788542], +1, 1.2366158332e+00, False),
      ([-1.5517314535752798, 1.632771871946733, -0.2397555361766223], +1, 1.2366158331e+00, False),
      ([1.5, 0.0, 0.0], +1, 6.5489672017e-02, False),
      ([0.004607345154939747, 0.11072007747291124, 0.010035377084104555], +1, 4.1073621078e-05, False),
      ([0.004607345154939747, -0.04666914724506486, -0.10090408834257455], +1, 4.1073621077e-05, False),
      ([0.004607345154939747, -0.06405093022784637, 0.09086871125847001], +1, 4.1073621073e-05, False),
     ]),
    ("P3_Lagrange135",
     [-INV_SQRT2, -INV_SQRT2, 0.0, 0.0],
     1.4113949687e-04,
     [
      ([0.6213203435596427, 0.0, 0.0], +1, 6.9130977021e-05, False),
      ([0.0016430019649497623, -0.04880740152259026, -0.0936514223709723], +1, 2.4002840004e-05, False),
      ([0.0016430019649497623, -0.05670081011251317, 0.08909416079675662], +1, 2.4002839979e-05, False),
      ([0.0016430019649497623, 0.10550821163510345, 0.004557261574215683], +1, 2.4002839866e-05, False),
     ]),
    ("P4_Lminus_anti",
     [0.0, 0.0, 0.5, 0.5 * SQRT3],
     2.3276129524e+00,
     [
      ([1.5824891566438986, -0.9096251972261832, -0.15930961914120872], +1, 1.1636126909e+00, False),
      ([-1.5824891566438986, 0.3168464213695812, -0.8674133382909093], +1, 1.1636126907e+00, False),
      ([-0.11614649398647492, -0.1086735624510368, 0.09420837385072486], +1, 1.9378539934e-04, False),
      ([0.11614649398647492, 0.13592362622946774, -0.047009878876990124], +1, 1.9378539906e-04, False),
     ]),
    ("P5_Lminus_nearC",
     [0.04328323024845001, 0.024989584635339162, 0.9987502603949663, 0.0],
     4.4979578021e+05,
     [
      ([9.65237820430334, -46.8193008781645, 9.568489213098038], +1, 4.4979575232e+05, False),
      ([-0.2906648023607087, -0.3072445095690379, 0.24771093895056834], +1, 1.5586491035e-02, False),
      ([0.28538441171622086, -0.28616034407785595, -0.23499950861416494], +1, 1.2304216543e-02, False),
     ]),
    ("P6_C23_shadow",
     [0.5147727669757416, 0.48477726677324595, 0.5147727669757416, -0.48477726677324595],
     3.7948847987e+04,
     [
      ([-1.6937516525452971, -28.18410627461703, -0.45672872355738564], +1, 2.2304197976e+04, False),
      ([1.153064911862051, -31.372123687009427, 1.9242338982268816], +1, 1.5642216197e+04, False),
      ([0.40256518333915087, 1.206981707707335, 2.4330624509813137], +1, 2.4251460683e+00, False),
      ([0.17766674485641995, -0.20368148228332686, -0.2485822265674795], +1, 6.0026285897e-03, False),
      ([-0.09546896697781244, 0.4051088320725748, 0.03584548145234008], -1, 2.6150456167e-03, False),
      ([-0.0692861844898633, 0.06347381999091015, 0.01799955020936352], +1, 1.9808787059e-05, False),
      ([0.08535034395520653, 0.03735741573390115, 0.0013400180936579866], +1, 1.6679513407e-05, False),
      ([-0.017249834638960744, 0.06378523086968631, -0.004573225848723784], +1, 1.2631914137e-05, False),
      ([-0.004932329104775304, -0.006188290829923931, -0.00825403208405048], +1, 2.4200863128e-08, False),
     ]),
    ("P7_C23_lit2",
     [0.49768773348547896, 0.5228659073895916, 0.49768773348547896, -0.4808586931374256],
     3.2015259534e+08,
     [
      ([-80.628881120464, -230.41248200651572, -79.47591318212159], -1, 3.1068675021e+08, False),
      ([-62.50468265045066, 33.53366598129846, -59.53572753061611], +1, 9.4658432086e+06, False),
      ([0.3783099661563078, 1.0816531846157107, 2.2427787251645332], +1, 1.8954606716e+00, False),
      ([0.16577440342706176, -0.14891639204731838, -0.3159795355971005], +1, 1.6708241433e-02, False),
      ([-0.09720627119681707, 0.3806363565250447, 0.04514841259649043], -1, 2.4611869525e-03, False),
      ([0.10886978070650942, 0.049944171571974685, 0.0012481387077005611], +1, 4.7058028667e-05, False),
      ([-0.06665141323355497, 0.0595671662407983, 0.016741297606730834], +1, 1.9811681005e-05, False),
      ([-0.016356490908885767, 0.0663632871946575, -0.005023759381379393], +1, 1.2741007390e-05, False),
      ([-0.004884351292062789, -0.0071523095008314335, -0.009569306575789263], +1, 3.5327937805e-08, False),
     ]),
    ("P8_Euler90",
     [0.0, INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2, 0.5 * INV_SQRT2],
     2.5510154324e+01,
     [
      ([-2.239843934627835, -0.13198223024332406, 0.7026668905714777], +1, 1.2418214263e+01, False),
      ([-0.2539435211804166, 1.0168740808870862, -3.2827150000710046], +1, 6.6624995509e+00, False),
      ([1.4548793772017619, 1.4365212894383514, -0.24249410653518327], +1, 3.8398817561e+00, False),
      ([-0.26646818344224005, -3.0647984474099226, -1.2030497496777872], +1, 2.5834794113e+00, False),
      ([0.5468194561568136, -0.2190282010430364, 0.2317881924753039], +1, 5.9235850865e-03, False),
      ([-0.06722834084307867, -0.11605991328259835, 0.12443938395490278], -1, 1.5564173632e-04, False),
      ([-0.003967850746536145, -0.009312293723889937, 0.01770662032812716], +1, 1.0986390257e-07, False),
      ([-0.0008169035768137036, 0.008499429015483687, -0.0006495389644674993], +1, 5.9587461669e-09, False),
     ]),
    ("P9_Euler180",
     [-INV_SQRT2, 0.0, -0.5 * INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2],
     2.5657350050e+00,
     [
      ([-0.8046558514326608, 1.4140669657650349, -2.124500798808031], +1, 8.7215320972e-01, False),
      ([0.8046558514326608, -2.546905145010605, 0.16236751560088458], +1, 8.7215320441e-01, False),
      ([0.0, -1.0783921623822126, -1.8678300157296046], +1, 8.2130952040e-01, True),  # codim-2 binary collision locus Gamma_31
      ([0.14695262242522963, -0.01100941973632554, 0.0779231221709413], +1, 5.9535247009e-05, False),
      ([-0.14695262242522963, 0.07298811321039635, 0.029427123912886956], +1, 5.9535246183e-05, False),
     ]),
    ("P10_NearDelta",
     [0.5, 0.5, 0.4253364407842004, 0.5648795554284369],
     1.8191962717e+04,
     [
      ([-21.70893166881034, -1.1625804507506585, 54.252034554089434], +1, 1.8189281337e+04, False),
      ([0.7186228259825129, -2.659228155812673, 0.23768799470176402], +1, 2.6572278136e+00, False),
      ([0.18629339502962555, 0.5138096472334185, -0.009692026402903533], -1, 1.7443879865e-02, False),
      ([-0.11129387388872172, -0.2575830326153709, 0.3864658487810366], -1, 4.3011592212e-03, False),
      ([0.09675758172676963, 0.1993913099123058, 0.01755742392035629], +1, 1.7206100959e-03, False),
      ([0.1182704447701991, 0.17863031127118587, -0.03694332557743457], +1, 4.0267195269e-04, False),
      ([-0.09806901685452162, -0.10372824110008566, 0.10623666869387335], +1, 2.1650039733e-04, False),
      ([-0.02372364802200392, -0.04049286359395447, 0.08600200732716973], +1, 5.3400786617e-05, False),
      ([0.06375047280332083, -0.02288292651839369, 0.032566694317997226], +1, 1.4400943113e-05, False),
      ([-0.006834169400042998, 0.013024921647528147, -0.0016265535105103384], +1, 5.8306100303e-08, False),
     ]),
    ("P11_IntNorth",
     [-0.5 * SQRT3 * 0.5, 0.75, -0.5 * SQRT3 * 0.5, 0.25],
     1.0764743270e+01,
     [
      ([3.166737643217796, -6.1778476219058716, 2.6804778628861583], +1, 7.7106615805e+00, False),
      ([2.3945210057630497, 2.59486107670726, 0.2978213049119113], +1, 2.9491217955e+00, False),
      ([-0.04442216012338773, -0.862005577692845, -0.6890042754487973], +1, 1.0269968988e-01, False),
      ([-0.9896834524188867, -0.02519968052174646, 0.012854801014304473], +1, 2.2546733417e-03, False),
      ([-0.004253382980735995, -0.03189416581100367, 0.05980724987879019], +1, 5.4045611424e-06, False),
      ([-0.0007338377737004772, 0.02339692727722798, -0.0012364151595176006], +1, 1.2641438550e-07, False),
     ]),
    ("P12_IntSouth",
     [-0.25, -0.25 * SQRT3, 0.0, -0.5 * SQRT3],
     2.1031342143e+01,
     [
      ([0.8501056808605598, -1.5349150024779807, -4.69120210932936], +1, 2.0810270358e+01, False),
      ([0.2727355787985027, -1.1546583543412625, -0.4172864390003361], +1, 1.8716409380e-01, False),
      ([0.5109425190096266, 0.03967472282212905, 0.278680313805765], +1, 3.1231530630e-02, False),
      ([-0.2826647478483785, 0.10321625184395468, -0.17103426904964422], +1, 2.5630873802e-03, False),
      ([-0.1557231229074895, 0.024979951982634845, -0.06345564561428706], -1, 8.7927183087e-05, False),
      ([-0.10133837853978887, 0.08106182572757979, 0.02456351359156161], +1, 2.5145836368e-05, False),
     ]),
]


# =============================================================================
# 4. Seven Independent Verification Modules
# =============================================================================
def kepler_asymp_omega_23(st8, t_now):
    """Exact osculating hyperbolic Kepler extrapolation for near-parabolic pair (2,3)."""
    zp = complex(st8[0], st8[1]); zm = complex(st8[2], st8[3])
    vp = complex(st8[4], st8[5]); vm = complex(st8[6], st8[7])
    r = zp - zm
    v = vp - vm
    rm = abs(r)
    E_kep = 0.5 * (abs(v) ** 2) - 2.0 / rm
    L = (r.conjugate() * v).imag
    e_vec = -0.5j * L * v - r / rm
    e = abs(e_vec)
    sgnL = 1.0 if L >= 0.0 else -1.0
    v_inf_mag = math.sqrt(2.0 * E_kep)
    dir_inf = (e_vec / e) * complex(-1.0 / e, sgnL * math.sqrt(max(0.0, e * e - 1.0)) / e)
    v_rel_inf = v_inf_mag * dir_inf
    acc = rhs_phys_8(st8)
    ap = complex(acc[4], acc[5]); am = complex(acc[6], acc[7])
    v_sum_inf = (vp + vm) + t_now * (ap + am)
    vp_inf = 0.5 * (v_sum_inf + v_rel_inf)
    vm_inf = 0.5 * (v_sum_inf - v_rel_inf)
    om = np.array([vp_inf.real, vp_inf.imag, vm_inf.real, vm_inf.imag], dtype=np.float64)
    om /= np.linalg.norm(om)
    return om, 0.5 * E_kep


def _eval_delta23_branch(args):
    phi_s, b = args
    s0 = 30000.0
    t_end = 15000.0
    st = chazy3_init_var(s0, b[0], b[1], b[2])
    t = -s0
    E_init, _ = energy_J(st[0:8])
    r_enter, r_exit = 0.18, 0.25
    def ev_enter(ti, yi): return min(compute_dists(yi[0:8])) - r_enter
    ev_enter.terminal = True; ev_enter.direction = -1.0
    def ev_exit(tau, ylc): return math.sqrt(2.0) * (ylc[2] ** 2 + ylc[3] ** 2) - r_exit
    ev_exit.terminal = True; ev_exit.direction = 1.0
    for _ in range(200):
        if t >= t_end - 1e-9:
            break
        d0, d1, d2 = compute_dists(st[0:8])
        if min(d0, d1, d2) <= r_enter + 1e-9:
            lc_k = 0 if (d0 <= d1 and d0 <= d2) else (1 if d1 <= d2 else 2)
            st_lc = phys_to_lc_var(st, lc_k, t)
            sol_lc = solve_ivp(lambda tau, yy: rhs_lc_var(tau, yy, E_init), (0.0, 200.0), st_lc,
                               method="DOP853", events=ev_exit, rtol=1e-13, atol=1e-14)
            st, t = lc_to_phys_var(sol_lc.y[:, -1], lc_k)
        else:
            sol = solve_ivp(rhs_phys_var, (t, t_end), st, method="DOP853",
                            events=ev_enter, rtol=1e-13, atol=1e-14)
            st = sol.y[:, -1]; t = float(sol.t[-1])
    om, E23 = kepler_asymp_omega_23(st[0:8], t)
    Dw = np.empty((4, 3)); gE = np.empty(3)
    for j in range(3):
        v = st[8 + 8 * j:16 + 8 * j]
        eps = 1e-7 * max(1.0, t) / float(np.linalg.norm(v))
        omp, Ep = kepler_asymp_omega_23(st[0:8] + eps * v, t)
        omm, Em = kepler_asymp_omega_23(st[0:8] - eps * v, t)
        Dw[:, j] = (omp - omm) / (2.0 * eps)
        gE[j] = (Ep - Em) / (2.0 * eps)
    det4 = float(np.linalg.det(np.column_stack([om, Dw])))
    return phi_s, om, 1.0 / abs(det4), E23, float(np.linalg.norm(gE))


def run_all_checks():
    t0 = time.time()
    max_w = int(os.environ.get("PC_VERIFY_WORKERS", "16"))
    n_workers = max(1, min(max_w, os.cpu_count() or 1))
    total_branches = sum(len(x[3]) for x in BENCHMARK_ATLAS)
    print(f"PC-009318 Independent SciPy Verification Suite (workers={n_workers}, branches={total_branches})")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # MODULE 1: Exact Fourier coordinates, 3rd-order Chazy, & D_3 symmetry
    # -------------------------------------------------------------------------
    print("\n[1/7] Exact Fourier coordinates, 3rd-order Chazy, and D_3 equivariance...")
    rng = np.random.default_rng(42)
    for _ in range(20):
        q = rng.normal(size=3) + 1j * rng.normal(size=3)
        q -= np.mean(q)
        v = rng.normal(size=3) + 1j * rng.normal(size=3)
        v -= np.mean(v)
        zp, zm = q_to_z(q)
        vp, vm = q_to_z(v)
        assert abs(np.sum(np.abs(q) ** 2) - (abs(zp) ** 2 + abs(zm) ** 2)) < 1e-13
        U_q = 1.0 / abs(q[1] - q[2]) + 1.0 / abs(q[2] - q[0]) + 1.0 / abs(q[0] - q[1])
        U_z = sum(1.0 / abs(zp - ZETAS_C[k] * zm) for k in range(3))
        assert abs(U_q - U_z) / U_q < 1e-13
        J_q = float(np.sum((np.conj(q) * v).imag))
        J_z = float((zp.conjugate() * vp + zm.conjugate() * vm).imag)
        assert abs(J_q - J_z) < 1e-13

    st_ch = chazy3_init(10000.0, 1.3, -0.7, 2.1, exact_E=False)
    H_ch, J_ch = energy_J(st_ch)
    assert abs(H_ch - 1.0) < 1e-12, f"Chazy3 |dH|={abs(H_ch-1.0)}"
    assert abs(J_ch + V0 * 1.3) < 1e-9, f"Chazy3 |dJ|={abs(J_ch+V0*1.3)}"

    b_base = np.array([1.3, 0.8, -1.1])
    d3_tasks = []
    for g in range(6):
        k = g % 3
        refl = g >= 3
        yg = -b_base[0] if refl else b_base[0]
        zg = complex(b_base[1], -b_base[2] if refl else b_base[2]) * ZETAS_C[k]
        d3_tasks.append((yg, zg.real, zg.imag, 25000.0, 4000.0, 1e-13, 1e-14))

    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        d3_res = list(ex.map(_worker_eval, d3_tasks))

    om0, _, det0, _, _, dH0, dJ0 = d3_res[0]
    for g in range(6):
        omg, _, detg, _, _, dHg, dJg = d3_res[g]
        k = g % 3
        refl = g >= 3
        zp0 = complex(om0[0], om0[1])
        zm0 = complex(om0[2], om0[3])
        if refl:
            zp0 = zp0.conjugate()
            zm0 = zm0.conjugate()
        zm0 = zm0 * ZETAS_C[k]
        om_exp = np.array([zp0.real, zp0.imag, zm0.real, zm0.imag])
        assert np.linalg.norm(omg - om_exp) < 1e-10
        assert abs(abs(detg) - abs(det0)) / abs(det0) < 1e-9
        assert dHg < 1e-11 and dJg < 1e-9
    print(f"  PASS: Isometry, 3rd-order Chazy (|dH|={abs(H_ch-1):.1e}), and all 6 D_3 symmetries verified (<1e-10).")

    # -------------------------------------------------------------------------
    # MODULE 2: Exact Lagrange Kepler fiber (L_+) & McGehee exponent sqrt(13)
    # -------------------------------------------------------------------------
    print("\n[2/7] Exact Lagrange homographic fiber (L_+) & McGehee exponent sqrt(13)...")
    lag_ys = [5.0, 1.5, 1.5 * (math.sqrt(2.0) - 1.0), 0.2]
    lag_tasks = [(y, 0.0, 0.0, 40000.0, 12000.0, 1e-13, 1e-14) for y in lag_ys]
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        lag_res = list(ex.map(_worker_eval, lag_tasks))

    for y, (om, Dw, det4, dm, tf, dH, dJ) in zip(lag_ys, lag_res):
        th_num = math.atan2(om[1], om[0])
        th_ex = -2.0 * math.atan(3.0 / (2.0 * y))
        assert abs(th_num - th_ex) < 1e-10
        assert math.hypot(om[2], om[3]) < 1e-9
        B = Dw[2:4, 1:3]
        assert abs(B[0, 0] - B[1, 1]) / abs(B[0, 0]) < 1e-9
        assert max(abs(B[0, 1]), abs(B[1, 0])) / abs(B[0, 0]) < 1e-9
        det_formula = (3.0 / (y * y + 2.25)) * (B[0, 0] ** 2)
        assert abs(det4 - det_formula) / det_formula < 1e-9
        assert det4 > 0.0

    def hill_c(y):
        e = math.sqrt(1.0 + 4.0 * y * y / 9.0)
        Hmax = math.acosh((1e8 / 1.5 + 1.0) / e)
        def rhs_H(H, w):
            ec = e * math.cosh(H) - 1.0
            es = e * math.sinh(H)
            return [w[1], (es / ec) * w[1] + (0.5 / ec) * w[0]]
        sol = solve_ivp(rhs_H, (-Hmax, Hmax), [1.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
        r_end = 1.5 * (e * math.cosh(Hmax) - 1.0)
        return sol.y[1, -1] / r_end

    c_hill_15 = hill_c(1.5)
    c_3b_15 = lag_res[1][1][2, 1]
    assert abs(c_hill_15 - c_3b_15) / c_3b_15 < 1e-6
    c_a = hill_c(1e-2)
    c_b = hill_c(1e-3)
    exp_num = math.log(c_b / c_a) / math.log(10.0)
    exp_exact = math.sqrt(13.0)
    assert abs(exp_num - exp_exact) < 2e-3
    print(f"  PASS: Lagrange fiber exact (<1e-10), 1D Hill match ({c_hill_15:.6f} vs {c_3b_15:.6f}),")
    print(f"        McGehee exponent = {exp_num:.6f} vs exact sqrt(13) = {exp_exact:.6f}.")

    # -------------------------------------------------------------------------
    # MODULE 3: Undeflected direction omega_0 (theta^{-6} anisotropic Born law)
    # -------------------------------------------------------------------------
    print("\n[3/7] Undeflected direction omega_0 (theta^{-6} anisotropic Born formula)...")
    def f_born_analytic(om):
        eta, al, be = om[1], om[2], om[3]
        return 108.0 / (((-eta + 2.0 * be) ** 2) *
                        ((-eta - be + SQRT3 * al) ** 2) *
                        ((-eta - be - SQRT3 * al) ** 2))

    born_Rs = [50.0, 150.0, 500.0]
    b_dir = np.array([1.0, 0.2, 0.1])
    born_tasks = [(R * b_dir[0], R * b_dir[1], R * b_dir[2],
                   max(30000.0, 150.0 * R), max(5000.0, 60.0 * R), 1e-13, 1e-14) for R in born_Rs]
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        born_res = list(ex.map(_worker_eval, born_tasks))

    ratios_born = []
    for R, (om, _, det4, _, _, dH, _) in zip(born_Rs, born_res):
        f_ex = 1.0 / abs(det4)
        f_th = f_born_analytic(om)
        r = f_ex / f_th
        ratios_born.append(r)
        assert dH < 1e-11
        print(f"        R={R:5.1f}: theta={math.acos(om[0]):.5f} rad, f_exact/f_Born = {r:.6f}")
    assert abs(ratios_born[-1] - 1.0) < 0.02 and abs(ratios_born[-1] - 1.0) < abs(ratios_born[0] - 1.0)
    print("  PASS: Born theta^{-6} formula verified converging to 1.000 as O(1/R).")

    # -------------------------------------------------------------------------
    # MODULE 4: Single-binary C_ij, O(1) tidal shift, rho^{-4}, chi=pi, caustics
    # -------------------------------------------------------------------------
    print("\n[4/7] Single-binary circles C_ij, tidal shift, rho^{-4}, chi=pi, & caustics...")
    for phi_deg in [15, 70, 125, 215]:
        a_v = 100.0 * np.exp(1j * math.radians(phi_deg))
        dv1 = broken_line_dv1(a_v, math.pi)
        d2 = math.sqrt(1.5 / E_VAL) * dv1.real
        d1 = math.sqrt(0.75 / E_VAL) * dv1.imag
        f_gen = (2.0 / 9.0) / abs(det_dv1_da(a_v, math.pi))
        f_cls = 12.0 / ((3.0 * d2 * d2 - 2.0 * d1 * d1) ** 2)
        assert abs(f_gen / f_cls - 1.0) < 1e-7

    def detJ_unit(phi, chi):
        eps = 1e-7
        g0 = broken_line_dv1(np.exp(1j * phi), chi)
        gp = (broken_line_dv1(np.exp(1j * (phi + eps)), chi) -
              broken_line_dv1(np.exp(1j * (phi - eps)), chi)) / (2.0 * eps)
        return -(g0.conjugate() * gp).imag

    def min_detJ_sector(chi, sidx):
        vo = rot_pair(V_IN, 1, 2, chi)
        rays = sorted([
            math.atan2(-(V_IN[1] - V_IN[0]).imag, -(V_IN[1] - V_IN[0]).real) % (2 * math.pi),
            math.atan2(-(V_IN[2] - V_IN[0]).imag, -(V_IN[2] - V_IN[0]).real) % (2 * math.pi),
            math.atan2((vo[1] - V_IN[0]).imag, (vo[1] - V_IN[0]).real) % (2 * math.pi),
            math.atan2((vo[2] - V_IN[0]).imag, (vo[2] - V_IN[0]).real) % (2 * math.pi),
        ])
        a0, a1 = rays[sidx], rays[(sidx + 1) % 4]
        if a1 <= a0:
            a1 += 2 * math.pi
        ps = np.linspace(a0 + 1e-3 * (a1 - a0), a1 - 1e-3 * (a1 - a0), 400)
        vs = [detJ_unit(p, chi) for p in ps]
        k = int(np.argmin(vs))
        res = minimize_scalar(lambda p: detJ_unit(p, chi),
                              bounds=(ps[max(0, k - 2)], ps[min(len(ps) - 1, k + 2)]),
                              method="bounded", options={"xatol": 1e-13})
        return res.fun

    def detJ_d01_exact(phi, chi):
        vo = rot_pair(V_IN, 1, 2, chi)
        us = [-(V_IN[1] - V_IN[0]), -(V_IN[2] - V_IN[0]), +(vo[1] - V_IN[0]), +(vo[2] - V_IN[0])]
        ep = complex(math.cos(phi), math.sin(phi))
        g0 = g1 = g2 = 0j
        for u in us:
            um = abs(u)
            uh = u / um
            num = -ep + uh
            dnum = -1j * ep
            c = ep.real * uh.real + ep.imag * uh.imag
            D = 1.0 - c
            dD = ep.imag * uh.real - ep.real * uh.imag
            g0 += num / (um * D)
            g1 += (dnum * D - num * dD) / (um * D * D)
            g2 += ((ep * D - num * c) / (D * D) - 2.0 * (dnum * D - num * dD) * dD / (D * D * D)) / um
        return g0, -(g0.conjugate() * g1).imag, -(g0.conjugate() * g2).imag

    chi_c1 = brentq(lambda c: min_detJ_sector(c, 0), math.radians(50), math.radians(55), xtol=1e-12)
    chi_c2 = brentq(lambda c: min_detJ_sector(c, 2), math.radians(65), math.radians(70), xtol=1e-12)
    assert abs(chi_c1 - 0.931993609037) < 1e-8
    assert abs(chi_c2 - 1.177169576904) < 1e-8
    phi_c1 = brentq(lambda p: detJ_d01_exact(p, chi_c1)[2], math.radians(90), math.radians(140), xtol=1e-12)
    phi_c2 = brentq(lambda p: detJ_d01_exact(p, chi_c2)[2], math.radians(210), math.radians(260), xtol=1e-12)
    assert abs(math.degrees(phi_c1) - 112.8704) < 1e-3
    assert abs(math.degrees(phi_c2) - 224.4926) < 1e-3
    phi_fold_halfpi = brentq(lambda p: detJ_d01_exact(p, math.pi / 2.0)[1], math.radians(50), math.radians(150), xtol=1e-12)
    g_fold = detJ_d01_exact(phi_fold_halfpi, math.pi / 2.0)[0]
    psi_fold_halfpi = math.degrees(math.atan2(g_fold.imag * INV_SQRT2, g_fold.real))
    assert abs(math.degrees(phi_fold_halfpi) - 98.7623) < 1e-3
    assert abs(abs(psi_fold_halfpi) - 107.0584) < 1e-3
    # Central shadow boundary at chi=pi/2 (phi -> 30 deg+): arg(dv1) = -60 deg -> tan(psi) = -sqrt(3)/sqrt(2)
    psi_sh_edge = math.degrees(math.atan(math.sqrt(1.5)))
    assert abs(2.0 * psi_sh_edge - 101.5370) < 1e-3
    assert abs(2.0 * psi_sh_edge + 2.0 * ((180.0 - psi_sh_edge) - abs(psi_fold_halfpi)) - 145.88) < 0.02

    phi_t = 2.0
    dv0_t = delta_v0_tidal(phi_t)
    chi_tgt = math.pi / 2.0
    v0_shifted = -1.0 / math.tan(0.5 * chi_tgt) - dv0_t
    bin_Rs = [50.0, 150.0, 400.0]
    bin_tasks = []
    for R in bin_Rs:
        y_, x1_, x2_ = b_from_v0_a(v0_shifted, R * np.exp(1j * phi_t))
        bin_tasks.append((y_, x1_, x2_, max(30000.0, 150.0 * R), max(5000.0, 60.0 * R), 1e-13, 1e-14))
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        bin_res = list(ex.map(_worker_eval, bin_tasks))

    ratios_bin = []
    for R, (om, _, det4, _, _, dH, _) in zip(bin_Rs, bin_res):
        zp, zm = complex(om[0], om[1]), complex(om[2], om[3])
        chi_act = math.atan2((zp - zm).imag, (zp - zm).real)
        f_ex = 1.0 / abs(det4)
        f_th = (2.0 / (9.0 * (math.sin(0.5 * chi_act) ** 2))) / abs(det_dv1_da(R * np.exp(1j * phi_t), chi_act))
        ratios_bin.append(f_ex / f_th)
        assert dH < 1e-11
        print(f"        R={R:5.1f}: chi_act={chi_act:.5f} (tgt {chi_tgt:.5f}), f_exact/f_bin = {f_ex/f_th:.5f}")
    assert abs(chi_act - chi_tgt) < 0.004
    assert abs(ratios_bin[-1] - 1.0) < 0.03
    print(f"  PASS: Tidal shift, rho^{{-4}} cross section, chi=pi exact form, and caustics")
    print(f"        chi_c1={math.degrees(chi_c1):.6f} deg (phi={math.degrees(phi_c1):.4f} deg), "
          f"chi_c2={math.degrees(chi_c2):.6f} deg (phi={math.degrees(phi_c2):.4f} deg), "
          f"chi=pi/2 fold psi=+/-{abs(psi_fold_halfpi):.2f} deg verified.")

    # -------------------------------------------------------------------------
    # MODULE 5: Multi-binary hierarchy (k=2,3,4), K_cap, & Delta_23 transversality
    # -------------------------------------------------------------------------
    print("\n[5/7] Multi-binary hierarchy (k=2,3,4), K_cap = 72*sqrt(3)*pi, & Delta_23 transversality...")
    c1_t, c2_t = math.radians(120.0), math.radians(-70.0)
    om_db, n_db, A_db, kap_db, C_db, dE_chk = double_binary_asymptotics(c1_t, c2_t)
    assert abs(dE_chk) < 1e-14
    b_db_250 = [-51.65704521968538, -265.10928280487803, -50.98450377018654]
    om_db_num, _, det_db_num, _, _, dH_db, _ = scipy_scatter_with_jac(
        b_db_250[0], b_db_250[1], b_db_250[2], s_init=90000.0, t_escape=20000.0, rtol=1e-13, atol=1e-14
    )
    rho_db = float(np.dot(n_db, om_db_num - om_db))
    f_db_num = 1.0 / abs(det_db_num)
    f_db_th = C_db / (rho_db * rho_db)
    assert dH_db < 1e-11
    assert abs((250.0 * rho_db) / kap_db - 1.0) < 0.03
    assert abs(f_db_num / f_db_th - 1.0) < 0.03
    print(f"        Double-binary (+120,-70) T=250: T*rho/kappa={250*rho_db/kap_db:.5f}, f_scipy/(C_dbl*rho^-2)={f_db_num/f_db_th:.5f}")

    c1_a = math.asin(1.0 / SQRT3)
    c1_b = math.pi - c1_a
    grid_c = np.linspace(-math.pi, math.pi, 180, endpoint=False)
    min_rezp_S = min(v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, c1), 0, 1, c2))[0] for c1 in grid_c for c2 in grid_c)
    th_max_S = math.degrees(math.acos(min_rezp_S))
    assert abs(th_max_S - 158.158) < 0.1

    k4_hits = 0
    for c1 in np.linspace(c1_a + 1e-4, c1_b - 1e-4, 600):
        vm = rot_pair(V_IN, 1, 2, c1)
        dpos = vm[1] - vm[2]; epos = dpos / abs(dpos)
        C = -1.5 * vm[2]; Rc = 0.5 * abs(vm[1] - vm[0])
        bq = 2.0 * (epos.conjugate() * C).real; cq = abs(C) ** 2 - Rc ** 2
        s = 0.5 * (-bq + math.sqrt(bq * bq - 4.0 * cq))
        T2 = abs(dpos) / s
        c2_13 = math.atan2((2.0 * (-s * epos - C) / (vm[0] - vm[1])).imag,
                           (2.0 * (-s * epos - C) / (vm[0] - vm[1])).real)
        for c2, sidx in [(c2_13, 1), (c2_13 + math.pi, 0)]:
            va = rot_pair(vm, 0, 1, c2)
            d3 = vm[2] * (1.0 + T2) - (vm[1] + va[sidx] * T2)
            e3 = d3 / abs(d3)
            C3 = -1.5 * va[sidx]; R3 = 0.5 * s
            b3 = 2.0 * (e3.conjugate() * C3).real; c3 = abs(C3) ** 2 - R3 ** 2
            if b3 * b3 - 4.0 * c3 > 0 and 0.5 * (-b3 + math.sqrt(b3 * b3 - 4.0 * c3)) > 1e-12:
                k4_hits += 1
    assert k4_hits == 0

    K_S2312 = 0.0
    for c1s in [c1_a, c1_b]:
        vm = rot_pair(V_IN, 1, 2, c1s)
        u12 = abs(vm[1] - V_IN[0])
        assert abs(u12 - SQRT3) < 1e-13
        c2_13 = math.atan2((3.0 * vm[2] / (vm[0] - vm[1])).imag, (3.0 * vm[2] / (vm[0] - vm[1])).real)
        c2_23 = ((c2_13 + 2.0 * math.pi) % (2.0 * math.pi)) - math.pi
        for idx_a, c2s in [(0, c2_13), (1, c2_23)]:
            vf = rot_pair(vm, 0, 1, c2s)
            assert abs(vf[idx_a] - vf[2]) < 1e-13
            eps = 1e-7
            d1 = (rot_pair(rot_pair(V_IN, 1, 2, c1s + eps), 0, 1, c2s)[idx_a] -
                  rot_pair(rot_pair(V_IN, 1, 2, c1s + eps), 0, 1, c2s)[2] -
                  (rot_pair(rot_pair(V_IN, 1, 2, c1s - eps), 0, 1, c2s)[idx_a] -
                   rot_pair(rot_pair(V_IN, 1, 2, c1s - eps), 0, 1, c2s)[2])) / (2.0 * eps)
            d2 = (rot_pair(rot_pair(V_IN, 1, 2, c1s), 0, 1, c2s + eps)[idx_a] -
                  rot_pair(rot_pair(V_IN, 1, 2, c1s), 0, 1, c2s + eps)[2] -
                  (rot_pair(rot_pair(V_IN, 1, 2, c1s), 0, 1, c2s - eps)[idx_a] -
                   rot_pair(rot_pair(V_IN, 1, 2, c1s), 0, 1, c2s - eps)[2])) / (2.0 * eps)
            J_rel = abs(d1.real * d2.imag - d1.imag * d2.real)
            assert abs(J_rel - INV_SQRT2) < 1e-9
            K_S2312 += (4.0 * math.pi / (V0 * J_rel)) / (6.0 * E_VAL * u12 * (math.sin(0.5 * c1s) ** 2) * (math.sin(0.5 * c2s) ** 2))
    K_cap = 6.0 * K_S2312
    K_exact = 72.0 * SQRT3 * math.pi
    assert abs(K_cap - K_exact) / K_exact < 1e-9

    # 5c. Direct transversality & finite-limit check along P10 br#2 as phi_s -> 0+ (approaching Delta_23)
    delta23_pts = [
        (0.14, [0.71861754, -2.65921983, 0.23768247]),
        (0.04, [0.79632416, -2.70746762, 0.33305076]),
        (0.01, [0.82112748, -2.72824291, 0.36295327]),
        (0.005, [0.82534440, -2.73201268, 0.36801277]),
    ]
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        d23_res = list(ex.map(_eval_delta23_branch, delta23_pts))
    for phi_s, om_k, f_k, E23_k, gE_norm in d23_res:
        ap = math.pi / 4.0
        om_exp = np.array([INV_SQRT2 * math.cos(ap), INV_SQRT2 * math.sin(ap),
                           INV_SQRT2 * math.cos(ap + phi_s), INV_SQRT2 * math.sin(ap + phi_s)])
        assert np.linalg.norm(om_k - om_exp) < 1e-6
        assert abs(E23_k - (math.sin(0.5 * phi_s) ** 2)) < 5e-6
        assert 1.5 < gE_norm < 1.8 and 2.5 < f_k < 3.2
    print(f"        Delta_23 approach (P10 br#2, phi_s=0.14->0.005): E_23={d23_res[-1][3]:.2e}, "
          f"||grad E_23||={d23_res[-1][4]:.4f} > 0, f={d23_res[-1][2]:.4f} (finite limit).")
    print(f"  PASS: Double-binary dE={dE_chk:.1e}, max_theta(S)={th_max_S:.3f} deg, k=4 empty (0 hits),")
    print(f"        K_cap = {K_cap:.8f} == 72*sqrt(3)*pi = {K_exact:.8f} (rel diff {abs(K_cap-K_exact)/K_exact:.1e}).")

    # -------------------------------------------------------------------------
    # MODULE 6: Independent SciPy Verification of ALL 12 Benchmarks (78 branches)
    # -------------------------------------------------------------------------
    print(f"\n[6/7] Independent SciPy DOP853+LC verification of all 12 benchmarks ({total_branches} branches)...")
    all_tasks = []
    task_map = []
    for p_idx, (name, om_t, f_claim, branches) in enumerate(BENCHMARK_ATLAS):
        for b_idx, (b_vec, sgn_cl, fm_cl, is_coll) in enumerate(branches):
            bnorm = float(np.linalg.norm(b_vec))
            s0 = max(40000.0, 150.0 * bnorm)
            te = 300000.0 if name == "P10_NearDelta" else max(10000.0, 60.0 * bnorm)
            all_tasks.append((b_vec[0], b_vec[1], b_vec[2], s0, te, 1e-13, 1e-14))
            task_map.append((p_idx, b_idx))

    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        bench_res = list(ex.map(_worker_eval, all_tasks))

    per_pt = {i: [] for i in range(len(BENCHMARK_ATLAS))}
    for (p_idx, b_idx), res in zip(task_map, bench_res):
        per_pt[p_idx].append((b_idx, res))

    max_om_err = 0.0
    max_dH = 0.0
    max_rel_f = 0.0
    min_dmin_cf = 1e30
    for p_idx, (name, om_t, f_claim, branches) in enumerate(BENCHMARK_ATLAS):
        om_tgt = np.array(om_t, dtype=np.float64)
        om_tgt /= np.linalg.norm(om_tgt)
        f_sum = 0.0
        for b_idx, (om, Dw, det4, dm, tf, dH, dJ) in sorted(per_pt[p_idx]):
            b_vec, sgn_cl, fm_cl, is_coll = branches[b_idx]
            om_err = float(np.linalg.norm(om - om_tgt))
            fm = 1.0 / abs(det4)
            sgn = +1 if det4 > 0 else -1
            rel_br = abs(fm - fm_cl) / fm_cl
            max_om_err = max(max_om_err, om_err)
            max_dH = max(max_dH, dH)
            if not is_coll:
                min_dmin_cf = min(min_dmin_cf, dm)
                assert dm > 1e-4, f"{name} br#{b_idx+1} unexpectedly close to collision: dm={dm:.2e}"
            assert om_err < 1e-8, f"{name} br#{b_idx+1}: om_err={om_err:.2e}"
            assert dH < 1e-10, f"{name} br#{b_idx+1}: dH={dH:.2e}"
            assert sgn == sgn_cl, f"{name} br#{b_idx+1}: sign mismatch {sgn} vs {sgn_cl}"
            assert rel_br < 1e-5, f"{name} br#{b_idx+1}: f_m mismatch {fm:.8e} vs {fm_cl:.8e} (rel {rel_br:.2e})"
            f_sum += fm
        rel_f = abs(f_sum - f_claim) / f_claim
        max_rel_f = max(max_rel_f, rel_f)
        assert rel_f < 1e-5, f"{name}: f_sum={f_sum:.8e} vs claim={f_claim:.8e}"
        print(f"        {name:16s} ({len(branches):2d} br): f_lower={f_sum:14.7e}, claim={f_claim:14.7e}, rel_diff={rel_f:.2e}")

    # Verify P9 br#3 continuous Radon-Nikodym limit via strictly collision-free neighbor off g_3 r plane
    om_P9 = np.array(BENCHMARK_ATLAS[8][1], dtype=np.float64)
    om_P9_pert = om_P9 + np.array([0.0, 1e-4, 0.0, 0.0])
    om_P9_pert /= np.linalg.norm(om_P9_pert)
    om_nb, _, det_nb, dm_nb, _, dH_nb, _ = scipy_scatter_with_jac(
        1.90470589e-05, -1.07834914, -1.86785486, 40000.0, 10000.0, 1e-13, 1e-14
    )
    assert np.linalg.norm(om_nb - om_P9_pert) < 1e-7 and dm_nb > 1e-5 and dH_nb < 1e-11
    assert abs((1.0 / abs(det_nb)) - 0.82130952) / 0.82130952 < 1e-5
    print(f"        P9 off-plane neighbor (eps=1e-4): strictly collision-free (dmin={dm_nb:.2e}), f_br3={1/abs(det_nb):.8f}.")

    # Tolerance convergence check (rtol=1e-12 vs 1e-13) on a deep-LC branch (P2 br#1)
    b_conv = BENCHMARK_ATLAS[1][3][0][0]
    om_12, _, det_12, _, _, dH_12, _ = scipy_scatter_with_jac(b_conv[0], b_conv[1], b_conv[2], 40000.0, 10000.0, 1e-12, 1e-13)
    om_13 = per_pt[1][0][1][0]
    det_13 = per_pt[1][0][1][2]
    conv_om = float(np.linalg.norm(om_12 - om_13))
    conv_f = abs(abs(det_12) - abs(det_13)) / abs(det_13)
    assert conv_om < 1e-10 and conv_f < 1e-8

    # Verify P6_C23_shadow rho^{-3} grazing-binary boundary-layer scaling at rho=0.030 vs rho=0.015
    om_C23 = np.array([0.5, 0.5, 0.5, -0.5])
    n2_C23 = np.array([0.5, -0.5, 0.5, 0.5])
    b_sh15 = [-2.310582611470094, -59.844558316227754, -1.1434593646585172]
    om_sh15, _, det_sh15, _, _, dH_sh15, _ = scipy_scatter_with_jac(
        b_sh15[0], b_sh15[1], b_sh15[2], s_init=40000.0, t_escape=10000.0, rtol=1e-13, atol=1e-14
    )
    om_sh15_tgt = math.cos(0.015) * om_C23 + math.sin(0.015) * n2_C23
    assert np.linalg.norm(om_sh15 - om_sh15_tgt) < 1e-7 and dH_sh15 < 1e-11
    f_sh30 = 1.0 / abs(per_pt[5][0][1][2])
    f_sh15 = 1.0 / abs(det_sh15)
    assert abs(f_sh30 * (0.030 ** 3) - 0.602214) < 1e-4
    assert abs(f_sh15 * (0.015 ** 3) - 0.581397) < 1e-4
    sh_exp = math.log(f_sh15 / f_sh30) / math.log(2.0)
    assert 2.9 < sh_exp < 3.05
    print(f"        Shadow boundary layer (C_23, chi=pi/2): f(0.015)/f(0.030) = {f_sh15/f_sh30:.4f} (exponent {sh_exp:.4f} ~ 3).")

    # -------------------------------------------------------------------------
    # MODULE 7: Audit of global_survey_output.json & mc_estimator_output.json
    #           + pure-SciPy DOP853 re-integration of deterministic spot checks
    # -------------------------------------------------------------------------
    print("\n[7/7] Auditing global_survey_output.json & mc_estimator_output.json + SciPy spot-checks...")
    gs_path = os.path.join(SCRIPT_DIR, "global_survey_output.json")
    mc_path = os.path.join(SCRIPT_DIR, "mc_estimator_output.json")
    assert os.path.exists(gs_path), f"Missing {gs_path}"
    assert os.path.exists(mc_path), f"Missing {mc_path}"
    with open(gs_path, "r", encoding="utf-8") as f:
        gs = json.load(f)
    with open(mc_path, "r", encoding="utf-8") as f:
        mc = json.load(f)

    # Internal consistency of global_survey_output.json
    assert gs["meta"]["N_fund_total"] == sum(s["N_fund"] for s in gs["strata"])
    assert gs["meta"]["N_fund_total"] == 1056000
    assert gs["voxel_coverage"]["coarse_10x5x10_hit"] == 500
    assert gs["voxel_coverage"]["fine_16x8x16_hit"] == 2040
    assert abs(gs["cumulative_R80"]["V_cap"] - sum(s["V_cap"] for s in gs["strata"])) < 1e-6
    assert abs(gs["cumulative_R80"]["K_cap_exact"] - K_exact) < 1e-8

    # Internal consistency of mc_estimator_output.json
    assert mc["meta"]["N_fund_total"] == sum(s["N_fund"] for s in mc["strata"])
    assert mc["meta"]["N_fund_total"] == 3008000
    assert len(mc["benchmarks"]) == 12
    # Confirm P3 has genuine positive MC hits at r = 0.10
    p3_mc = mc["benchmarks"][2]["radii"]["0.10"]["R80"]
    assert p3_mc["raw_hits_fund"] >= 1 and p3_mc["mean"] > 0.0
    # Confirm every benchmark's embedded f_branches_all agrees with BENCHMARK_ATLAS
    for idx, bm in enumerate(mc["benchmarks"]):
        f_atlas = BENCHMARK_ATLAS[idx][2]
        assert abs(bm["f_branches_all"] - f_atlas) / f_atlas < 1e-5

    # Pure-SciPy DOP853 spot-check of 15 orbits spanning all strata of global_survey & mc_estimator
    spot_records = [r for r in (gs["spot_checks"][::3] + mc["spot_checks"][::2]) if r["status"] >= 1]
    spot_bs = [r["b"] for r in spot_records]
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        spot_res = list(ex.map(_worker_spot, spot_bs))

    n_hyp_chk = 0
    n_cap_chk = 0
    max_spot_om = 0.0
    for rec, (st_sc, om_sc) in zip(spot_records, spot_res):
        assert st_sc == rec["status"], f"Spot-check status mismatch for b={rec['b']}: SciPy={st_sc} vs saved={rec['status']}"
        if st_sc == 1:
            n_hyp_chk += 1
            err_sp = float(np.linalg.norm(om_sc - np.array(rec["omega"])))
            max_spot_om = max(max_spot_om, err_sp)
            assert err_sp < 1e-4, f"Spot-check omega mismatch {err_sp:.2e} for b={rec['b']}"
        elif st_sc >= 2:
            n_cap_chk += 1
    print(f"  PASS: Raw outputs verified (global_survey N_fund={gs['meta']['N_fund_total']:,}, "
          f"mc_estimator N_fund={mc['meta']['N_fund_total']:,}, P3 MC hits@0.10={p3_mc['raw_hits_fund']});")
    print(f"        {len(spot_records)}/{len(spot_records)} pure-SciPy spot-checks matched 100% ({n_hyp_chk} hyp, {n_cap_chk} cap, max |d_omega|={max_spot_om:.2e}).")

    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED in {dt:.1f} s!")
    print(f"  Verified benchmarks / total branches       = 12 / {total_branches} (77 strictly collision-free + P9#3 codim-2 limit)")
    print(f"  Max benchmark |omega_scipy - omega_target| = {max_om_err:.2e}")
    print(f"  Max benchmark |H_final - 1|                = {max_dH:.2e}")
    print(f"  Max benchmark relative |f_scipy - claim|   = {max_rel_f:.2e}")
    print(f"  Min pair separation (77 collision-free br) = {min_dmin_cf:.2e}")
    print(f"  Tolerance convergence (1e-12 vs 1e-13)     = d_om={conv_om:.2e}, d_f/f={conv_f:.2e}")
    return 0


if __name__ == "__main__":
    sys.exit(run_all_checks())
