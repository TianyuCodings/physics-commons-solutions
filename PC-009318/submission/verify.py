#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons problem PC-009318 (PC-9318):
  "Differential cross section of a planar three-body Lagrange beam"
  Equal masses m_1 = m_2 = m_3 = 1, G = 1, scaled to E = 1.

Uses Python 3 standard library, NumPy, and SciPy ONLY (no Numba, no network).
Independently integrates the exact Newtonian 3-body ODE and its exact 3-column
variational (tangent-map) equations using scipy.integrate.solve_ivp (DOP853)
with exact Levi-Civita regularization for close binary encounters, verifying
every analytical theorem, asymptotic constant, and tabulated benchmark value
reported in SOLUTION.md.
"""

import concurrent.futures
import math
import os
import sys
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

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

    # Ensure outgoing pair distances are large enough for accurate Chazy extrapolation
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


def _worker_eval(args):
    y, x1, x2, s_init, t_escape, rtol, atol = args
    return scipy_scatter_with_jac(y, x1, x2, s_init=s_init, t_escape=t_escape, rtol=rtol, atol=atol)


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
# 3. Tabulated 12-Benchmark Atlas (preimages & claimed f(omega) from SOLUTION.md)
# =============================================================================
BENCHMARK_ATLAS = [
    ("P1_Born",
     [0.9981053979093211, -0.059886323874559264, 0.009981053979093211, 0.009981053979093211],
     3.06738319e+09,
     [([57.32417156371114, 24.188091535429866, 18.2101113550433], +1, 3.06738319e+09)]),

    ("P2_Lagrange90",
     [0.0, -1.0, 0.0, 0.0],
     3.77546039,
     [([-1.5517314535752798, 1.632771871946733, -0.2397555361766223], +1, 1.23661583),
      ([-1.551731453561457, -0.6087515509446597, 1.533899687767584], +1, 1.23661583),
      ([-1.5517314535291653, -1.024020320971043, -1.2941441515785976], +1, 1.23661583),
      ([1.5, 0.0, 0.0], +1, 6.54896719e-02),
      ([0.004607345154939747, 0.11072007747291124, 0.010035377084104555], +1, 4.10736211e-05),
      ([0.004607345154941935, -0.06405093022789608, 0.09086871125853284], +1, 4.10736210e-05),
      ([0.004607345154967893, -0.046669147245602546, -0.10090408834383296], +1, 4.10736210e-05)]),

    ("P3_Lagrange135",
     [-INV_SQRT2, -INV_SQRT2, 0.0, 0.0],
     6.91309769e-05,
     [([1.5 * (math.sqrt(2.0) - 1.0), 0.0, 0.0], +1, 6.91309769e-05)]),

    ("P4_Lminus_anti",
     [0.0, 0.0, 0.5, 0.5 * SQRT3],
     2.32761295,
     [([-1.5824891566438986, 0.3168464213695812, -0.8674133382909093], +1, 1.16361269),
      ([1.5824891566871084, -0.9096251972511872, -0.15930961914417013], +1, 1.16361269),
      ([-0.11614649398647492, -0.1086735624510368, 0.09420837385072486], +1, 1.93785399e-04),
      ([0.11614649398657113, 0.13592362622968582, -0.04700987887713059], +1, 1.93785399e-04)]),

    ("P5_Lminus_nearC",
     [0.04328323024845001, 0.024989584635339162, 0.9987502603949663, 0.0],
     4.49796315e+05,
     [([9.652381339121735, -46.81931229835901, 9.568492338972115], +1, 4.49796287e+05),
      ([-0.2906648023607087, -0.3072445095690379, 0.24771093895056834], +1, 1.55864910e-02),
      ([0.28538441171622086, -0.28616034407785595, -0.23499950861416494], +1, 1.23042165e-02)]),

    ("P6_C23_shadow",
     [0.5147727669757416, 0.48477726677324595, 0.5147727669757416, -0.48477726677324595],
     3.79488635e+04,
     [([-1.6937517330618808, -28.184110257260347, -0.45672881913089525], +1, 2.23042093e+04),
      ([1.1530649463171618, -31.372127117250525, 1.9242339440947445], +1, 1.56422205e+04),
      ([0.40256514831229384, 1.206981648723675, 2.4330624267690353], +1, 2.42514516),
      ([0.17766674986544342, -0.20368149047809003, -0.24858223909745025], +1, 6.00262621e-03),
      ([-0.09546896685261486, 0.4051088307219045, 0.03584548139256983], -1, 2.61504475e-03)]),

    ("P7_C23_lit2",
     [0.49768773348547896, 0.5228659073895916, 0.49768773348547896, -0.4808586931374256],
     3.20152428e+08,
     [([-80.62888111249715, -230.41248105359216, -79.47591317620959], -1, 3.10686602e+08),
      ([-62.50463611030736, 33.53362083392154, -59.53568174820369], +1, 9.46582412e+06),
      ([0.37830990411380333, 1.0816530729234766, 2.242778666472914], +1, 1.89545923),
      ([0.16577440649000727, -0.14891639853812857, -0.3159795491433598], +1, 1.67082359e-02),
      ([0.10886977684903604, 0.04994416939152802, 0.0012481387144070689], +1, 4.70580007e-05)]),

    ("P8_Euler90",
     [0.0, INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2, 0.5 * INV_SQRT2],
     25.5101536,
     [([-2.239843934627835, -0.13198223024332406, 0.7026668905714777], +1, 12.4182140),
      ([-0.25394352264539866, 1.0168740721983736, -3.2827149799200273], +1, 6.66249927),
      ([1.4548793772017619, 1.4365212894383514, -0.24249410653518327], +1, 3.83988172),
      ([-0.26646818344224005, -3.0647984474099226, -1.2030497496777872], +1, 2.58347939),
      ([0.5468194561568136, -0.2190282010430364, 0.2317881924753039], +1, 5.92358499e-03),
      ([-0.06722834084307867, -0.11605991328259835, 0.12443938395490278], -1, 1.55641727e-04)]),

    ("P9_Euler180",
     [-INV_SQRT2, 0.0, -0.5 * INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2],
     2.56573494,
     [([-0.8046558514326608, 1.4140669657650349, -2.124500798808031], +1, 0.87215319),
      ([0.8046558495146103, -2.5469051412584407, 0.1623675135547184], +1, 0.87215318),
      ([0.0, -1.0783921623822126, -1.8678300157296046], +1, 0.82130950),
      ([0.14695262242522963, -0.01100941973632554, 0.0779231221709413], +1, 5.95352467e-05),
      ([-0.1469526223567851, 0.07298811312359753, 0.02942712388064304], +1, 5.95352439e-05)]),

    ("P10_NearDelta",
     [0.5, 0.5, 0.4253364407842004, 0.5648795554284369],
     1.81919406e+04,
     [([-21.70893166881034, -1.1625804507506585, 54.252034554089434], +1, 1.81892813e+04),
      ([0.7186228259825129, -2.659228155812673, 0.23768799470176402], +1, 2.65722781),
      ([0.09675758172676963, 0.1993913099123058, 0.01755742392035629], +1, 1.72061010e-03),
      ([-0.09806901685452162, -0.10372824110008566, 0.10623666869387335], +1, 2.16500397e-04),
      ([-0.02372364802200392, -0.04049286359395447, 0.08600200732716973], +1, 5.34007866e-05),
      ([0.06375047280332083, -0.02288292651839369, 0.032566694317997226], +1, 1.44009431e-05)]),

    ("P11_IntNorth",
     [-0.5 * SQRT3 * 0.5, 0.75, -0.5 * SQRT3 * 0.5, 0.25],
     10.7647427,
     [([3.166737538288411, -6.177847325653814, 2.6804777597065415], +1, 7.71066131),
      ([2.3945210510009263, 2.594861140578728, 0.29782131776381204], +1, 2.94912162),
      ([-0.044422160142275395, -0.8620055655004496, -0.6890042729349724], +1, 0.10269968),
      ([-0.9896834528897601, -0.025199680516950946, 0.012854800946855016], +1, 2.25467321e-03),
      ([-0.004253382953904734, -0.03189416547564638, 0.05980724926154302], +1, 5.40456054e-06)]),

    ("P12_IntSouth",
     [-0.25, -0.25 * SQRT3, 0.0, -0.5 * SQRT3],
     21.0286869,
     [([0.8501057119375769, -1.534914931738017, -4.691202119487815], +1, 20.8102662),
      ([0.27273558004825216, -1.1546583271109763, -0.4172864306909234], +1, 0.18716406),
      ([0.5109425240331384, 0.03967472424082016, 0.2786803111685382], +1, 3.12315261e-02),
      ([-0.10133837841207036, 0.08106182561391016, 0.024563513571058834], +1, 2.51458341e-05)]),
]


# =============================================================================
# 4. Six Independent Verification Modules
# =============================================================================
def run_all_checks():
    t0 = time.time()
    n_workers = min(32, os.cpu_count() or 1)
    print(f"PC-009318 Independent SciPy Verification Suite (workers={n_workers})")
    print("=" * 72)

    # -------------------------------------------------------------------------
    # MODULE 1: Exact Fourier coordinates, 3rd-order Chazy, & D_3 symmetry
    # -------------------------------------------------------------------------
    print("\n[1/6] Exact Fourier coordinates, 3rd-order Chazy, and D_3 equivariance...")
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

    # 3rd-order Chazy accuracy at s = 1e4
    st_ch = chazy3_init(10000.0, 1.3, -0.7, 2.1, exact_E=False)
    H_ch, J_ch = energy_J(st_ch)
    assert abs(H_ch - 1.0) < 1e-12, f"Chazy3 |dH|={abs(H_ch-1.0)}"
    assert abs(J_ch + V0 * 1.3) < 1e-9, f"Chazy3 |dJ|={abs(J_ch+V0*1.3)}"

    # D_3 equivariance of exact SciPy DOP853 scattering map across all 6 group elements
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
    print("\n[2/6] Exact Lagrange homographic fiber (L_+) & McGehee exponent sqrt(13)...")
    lag_ys = [5.0, 1.5, 1.5 * (math.sqrt(2.0) - 1.0), 0.2]
    lag_tasks = [(y, 0.0, 0.0, 40000.0, 12000.0, 1e-13, 1e-14) for y in lag_ys]
    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        lag_res = list(ex.map(_worker_eval, lag_tasks))

    for y, (om, Dw, det4, dm, tf, dH, dJ) in zip(lag_ys, lag_res):
        th_num = math.atan2(om[1], om[0])
        th_ex = -2.0 * math.atan(3.0 / (2.0 * y))
        assert abs(th_num - th_ex) < 1e-10, f"Lagrange angle err {abs(th_num-th_ex)}"
        assert math.hypot(om[2], om[3]) < 1e-9, f"|Zm|={math.hypot(om[2], om[3])}"
        B = Dw[2:4, 1:3]
        assert abs(B[0, 0] - B[1, 1]) / abs(B[0, 0]) < 1e-9
        assert max(abs(B[0, 1]), abs(B[1, 0])) / abs(B[0, 0]) < 1e-9
        det_formula = (3.0 / (y * y + 2.25)) * (B[0, 0] ** 2)
        assert abs(det4 - det_formula) / det_formula < 1e-9
        assert det4 > 0.0

    # Verify exact 1D Hill equation u'' - (3/(2 r^3)) u = 0 & McGehee exponent sqrt(13) as y -> 0+
    def hill_c(y):
        # Exact Kepler hyperbola in eccentric anomaly H:
        # mu = 3, E = 1 => a = mu/(2E) = 1.5, e = sqrt(1 + 2 E L^2 / mu^2) = sqrt(1 + 4 y^2 / 9),
        # r(H) = a*(e*cosh(H) - 1), dt/dH = a^{3/2}/sqrt(mu) * (e*cosh(H) - 1) = (3/2)/sqrt(2) * (e*cosh(H) - 1).
        # Let tau = H; with r(H) = a*(e*cosh H - 1) and dt/dH = r / sqrt(2E) = r / V0:
        # d/dt = (V0 / r) d/dH => d^2 u / dt^2 = (V0^2 / r^2) [ u_HH - (r_H / r) u_H ] = (3 / (2 r^3)) u
        # => u_HH - (r_H / r) u_H - (3 / (2 V0^2 r)) u = 0  (with 2 V0^2 = 4 => 3/(4 r) = 1/(2*(e cosh H - 1)))!
        # Wait: check! 3 / (2 * 2 * (1.5*(e cosh H - 1))) = 3 / (6*(e cosh H - 1)) = 1 / (2*(e cosh H - 1))!
        e = math.sqrt(1.0 + 4.0 * y * y / 9.0)
        Hmax = math.acosh((1e8 / 1.5 + 1.0) / e)
        # Asymptotically as H -> -inf: u = 1 + (1/(2 e)) * exp(H) * ... -> u(-Hmax) = 1, u_H(-Hmax) = 0
        def rhs_H(H, w):
            ec = e * math.cosh(H) - 1.0
            es = e * math.sinh(H)
            return [w[1], (es / ec) * w[1] + (0.5 / ec) * w[0]]
        sol = solve_ivp(rhs_H, (-Hmax, Hmax), [1.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
        # c(y) = u_t(+inf) / V0 = (u_H / r)(+Hmax)
        r_end = 1.5 * (e * math.cosh(Hmax) - 1.0)
        return sol.y[1, -1] / r_end

    # Cross-check 1D Hill equation against full 3-body ODE B[0,0] at y = 1.5!
    c_hill_15 = hill_c(1.5)
    c_3b_15 = lag_res[1][1][2, 1]
    assert abs(c_hill_15 - c_3b_15) / c_3b_15 < 1e-6, f"Hill vs 3B mismatch: {c_hill_15} vs {c_3b_15}"
    c_a = hill_c(1e-2)
    c_b = hill_c(1e-3)
    exp_num = math.log(c_b / c_a) / math.log(10.0)
    exp_exact = math.sqrt(13.0)
    assert abs(exp_num - exp_exact) < 2e-3, f"McGehee exp {exp_num} vs {exp_exact}"
    print(f"  PASS: Lagrange fiber exact (err <1e-10), 1D Hill match ({c_hill_15:.6f} vs {c_3b_15:.6f}),")
    print(f"        McGehee exponent = {exp_num:.6f} vs exact sqrt(13) = {exp_exact:.6f}.")

    # -------------------------------------------------------------------------
    # MODULE 3: Undeflected direction omega_0 (theta^{-6} anisotropic Born law)
    # -------------------------------------------------------------------------
    print("\n[3/6] Undeflected direction omega_0 (theta^{-6} anisotropic Born formula)...")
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
    print("\n[4/6] Single-binary circles C_ij, tidal shift, rho^{-4}, chi=pi, & caustics...")
    # 4a. Verify closed-form chi = pi limit f ~ 12 / (3 d2^2 - 2 d1^2)^2
    for phi_deg in [15, 70, 125, 215]:
        a_v = 100.0 * np.exp(1j * math.radians(phi_deg))
        dv1 = broken_line_dv1(a_v, math.pi)
        d2 = math.sqrt(1.5 / E_VAL) * dv1.real
        d1 = math.sqrt(0.75 / E_VAL) * dv1.imag
        f_gen = (2.0 / 9.0) / abs(det_dv1_da(a_v, math.pi))
        f_cls = 12.0 / ((3.0 * d2 * d2 - 2.0 * d1 * d1) ** 2)
        assert abs(f_gen / f_cls - 1.0) < 1e-7, f"phi={phi_deg}: ratio={f_gen/f_cls}"

    # 4b. Verify exact cusp bifurcation angles chi_c1 and chi_c2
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

    chi_c1 = brentq(lambda c: min_detJ_sector(c, 0), math.radians(50), math.radians(55), xtol=1e-12)
    chi_c2 = brentq(lambda c: min_detJ_sector(c, 2), math.radians(65), math.radians(70), xtol=1e-12)
    assert abs(chi_c1 - 0.931993607841) < 1e-9
    assert abs(chi_c2 - 1.177169574767) < 1e-9

    # 4c. Verify O(1) tidal shift & rho^{-4} Jacobian against SciPy DOP853 at R = 50, 150, 400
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
    print(f"        chi_c1={math.degrees(chi_c1):.6f} deg, chi_c2={math.degrees(chi_c2):.6f} deg verified.")

    # -------------------------------------------------------------------------
    # MODULE 5: Multi-binary hierarchy (k=2,3,4), double-binary rho^{-2}, & K_cap
    # -------------------------------------------------------------------------
    print("\n[5/6] Double/triple-binary hierarchy, rho^{-2} law, & K_cap = 72*sqrt(3)*pi...")
    # 5a. Double-binary energy orthogonality & direct SciPy DOP853 ODE check at (+120 deg, -70 deg), T=250
    c1_t, c2_t = math.radians(120.0), math.radians(-70.0)
    om_db, n_db, A_db, kap_db, C_db, dE_chk = double_binary_asymptotics(c1_t, c2_t)
    assert abs(dE_chk) < 1e-14, f"Double-binary dE_chk={dE_chk}"
    b_db_250 = [-51.65704521968538, -265.10928280487803, -50.98450377018654]
    om_db_num, _, det_db_num, _, _, dH_db, _ = scipy_scatter_with_jac(
        b_db_250[0], b_db_250[1], b_db_250[2], s_init=90000.0, t_escape=20000.0, rtol=1e-13, atol=1e-14
    )
    rho_db = float(np.dot(n_db, om_db_num - om_db))
    f_db_num = 1.0 / abs(det_db_num)
    f_db_th = C_db / (rho_db * rho_db)
    assert dH_db < 1e-11
    assert abs((250.0 * rho_db) / kap_db - 1.0) < 0.03, f"T*rho/kap={(250*rho_db)/kap_db}"
    assert abs(f_db_num / f_db_th - 1.0) < 0.03, f"f_db_num/f_db_th={f_db_num/f_db_th}"
    print(f"        Double-binary (+120,-70) T=250: T*rho/kappa={250*rho_db/kap_db:.5f}, f_scipy/(C_dbl*rho^-2)={f_db_num/f_db_th:.5f}")
    c1_a = math.asin(1.0 / SQRT3)
    c1_b = math.pi - c1_a
    # Check max theta on S_{23,12}:
    grid_c = np.linspace(-math.pi, math.pi, 180, endpoint=False)
    min_rezp_S = min(v_to_omega(rot_pair(rot_pair(V_IN, 1, 2, c1), 0, 1, c2))[0] for c1 in grid_c for c2 in grid_c)
    th_max_S = math.degrees(math.acos(min_rezp_S))
    assert abs(th_max_S - 158.158) < 0.1

    # Verify k=4 impossibility across k=3 arc (arcsin(1/sqrt(3)), pi - arcsin(1/sqrt(3))):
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
    assert k4_hits == 0, f"Unexpected k=4 hit: {k4_hits}"

    # 5b. Verify exact capture constant K_cap = 72*sqrt(3)*pi across all 24 tubes S_{ij,jk} cap Delta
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
    print(f"  PASS: Double-binary dE={dE_chk:.1e}, max_theta(S)={th_max_S:.3f} deg, k=4 empty (0 hits),")
    print(f"        K_cap = {K_cap:.8f} == 72*sqrt(3)*pi = {K_exact:.8f} (rel diff {abs(K_cap-K_exact)/K_exact:.1e}).")

    # -------------------------------------------------------------------------
    # MODULE 6: Independent SciPy Verification of ALL 12 Canonical Benchmarks
    # -------------------------------------------------------------------------
    print("\n[6/6] Independent SciPy DOP853+LC verification of all 12 benchmark points (52 branches)...")
    all_tasks = []
    task_map = []
    for p_idx, (name, om_t, f_claim, branches) in enumerate(BENCHMARK_ATLAS):
        for b_idx, (b_vec, sgn_cl, fm_cl) in enumerate(branches):
            bnorm = float(np.linalg.norm(b_vec))
            s0 = max(40000.0, 150.0 * bnorm)
            te = 300000.0 if name == "P10_NearDelta" else max(10000.0, 60.0 * bnorm)
            all_tasks.append((b_vec[0], b_vec[1], b_vec[2], s0, te, 1e-13, 1e-14))
            task_map.append((p_idx, b_idx))

    with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as ex:
        bench_res = list(ex.map(_worker_eval, all_tasks))

    # Collect per benchmark point and assert every single preimage and sum!
    per_pt = {i: [] for i in range(len(BENCHMARK_ATLAS))}
    for (p_idx, b_idx), res in zip(task_map, bench_res):
        per_pt[p_idx].append((b_idx, res))

    max_om_err = 0.0
    max_dH = 0.0
    max_rel_f = 0.0
    for p_idx, (name, om_t, f_claim, branches) in enumerate(BENCHMARK_ATLAS):
        om_tgt = np.array(om_t, dtype=np.float64)
        om_tgt /= np.linalg.norm(om_tgt)
        f_sum = 0.0
        for b_idx, (om, Dw, det4, dm, tf, dH, dJ) in sorted(per_pt[p_idx]):
            b_vec, sgn_cl, fm_cl = branches[b_idx]
            om_err = float(np.linalg.norm(om - om_tgt))
            fm = 1.0 / abs(det4)
            sgn = +1 if det4 > 0 else -1
            rel_br = abs(fm - fm_cl) / fm_cl
            max_om_err = max(max_om_err, om_err)
            max_dH = max(max_dH, dH)
            assert om_err < 1e-7, f"{name} br#{b_idx+1}: om_err={om_err:.2e}"
            assert dH < 1e-10, f"{name} br#{b_idx+1}: dH={dH:.2e}"
            assert sgn == sgn_cl, f"{name} br#{b_idx+1}: sign mismatch {sgn} vs {sgn_cl}"
            assert rel_br < 1e-5, f"{name} br#{b_idx+1}: f_m mismatch {fm:.8e} vs {fm_cl:.8e} (rel {rel_br:.2e})"
            f_sum += fm
        rel_f = abs(f_sum - f_claim) / f_claim
        max_rel_f = max(max_rel_f, rel_f)
        assert rel_f < 1e-5, f"{name}: f_sum={f_sum:.8e} vs claim={f_claim:.8e}"
        print(f"        {name:16s} ({len(branches):2d} br): f_scipy={f_sum:14.7e}, claim={f_claim:14.7e}, rel_diff={rel_f:.2e}")

    # Tolerance convergence check (rtol=1e-12 vs 1e-13) on a deep-LC benchmark branch (P2 br#1, dmin=0.011)
    b_conv = BENCHMARK_ATLAS[1][3][0][0]
    om_12, _, det_12, _, _, dH_12, _ = scipy_scatter_with_jac(b_conv[0], b_conv[1], b_conv[2], 40000.0, 10000.0, 1e-12, 1e-13)
    om_13, _, det_13, _, _, dH_13, _ = per_pt[1][0][1][0], None, per_pt[1][0][1][2], None, None, per_pt[1][0][1][5], None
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
    assert 2.9 < sh_exp < 3.05, f"Unexpected shadow exponent {sh_exp}"
    print(f"        Shadow boundary layer (C_23, chi=pi/2): f(0.015)/f(0.030) = {f_sh15/f_sh30:.4f} (exponent {sh_exp:.4f} ~ 3).")

    dt = time.time() - t0
    print("\n" + "=" * 72)
    print(f"ALL 6 VERIFICATION MODULES PASSED in {dt:.1f} s!")
    print(f"  Max benchmark |omega_scipy - omega_target| = {max_om_err:.2e}")
    print(f"  Max benchmark |H_final - 1|                = {max_dH:.2e}")
    print(f"  Max benchmark relative |f_scipy - claim|   = {max_rel_f:.2e}")
    print(f"  Tolerance convergence (1e-12 vs 1e-13)     = d_om={conv_om:.2e}, d_f/f={conv_f:.2e}")
    return 0


if __name__ == "__main__":
    sys.exit(run_all_checks())
