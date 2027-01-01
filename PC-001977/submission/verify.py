#!/usr/bin/env python3
"""
Independent numerical verification script for Physics Commons problem PC-001977:
"Existence, unitarity, analyticity, and crossing symmetry of flat-space S-matrices
from the large-radius limit of CFT correlators" (unequal-mass and coupled-channel
extensions in general dimension d >= 2).

Dependencies: Python 3 standard library, numpy, scipy only (no network access).
Exit code: 0 if all verification suites pass; non-zero on any failure.
"""

from decimal import Decimal, getcontext
from math import factorial
import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, gammaln, hyp2f1, loggamma


# =============================================================================
# Common kinematic and special-function helpers
# =============================================================================

def rho_standard(z):
    """Standard radial coordinate rho(z) = (1 - sqrt(1 - z)) / (1 + sqrt(1 - z))."""
    sq = np.sqrt(1.0 - z + 0j)
    return (1.0 - sq) / (1.0 + sq)


def rho_eff(z, mu, ha, hb):
    """Canonical unequal-mass eikonal radial coordinate rho_eff(z; mu, a_hat, b_hat)."""
    B = 4.0 * ha * hb - mu**2
    C = (ha - hb)**2
    Lam = np.sqrt(mu**2 + B * z + C * z**2 + 0j)
    return (mu**2 * z) / (2.0 * mu**2 + B * z + 2.0 * mu * Lam)


def z_from_rho_eff(rho, mu, ha, hb):
    """Exact rational inverse z(rho_eff; mu, a_hat, b_hat)."""
    ap = (mu - 2.0 * ha) * (mu + 2.0 * hb) / (mu**2)
    am = (mu + 2.0 * ha) * (mu - 2.0 * hb) / (mu**2)
    return (4.0 * rho) / ((1.0 + ap * rho) * (1.0 + am * rho))


def Lambda_eik(z, mu, ha, hb):
    return np.sqrt(mu**2 * (1.0 - z) + 4.0 * ha * hb * z + (ha - hb)**2 * z**2 + 0j)


def W_factor(z, zb, mu, ha, hb):
    """Exact general-d unequal-mass Casimir-transport prefactor W(z, zb; mu, ha, hb)."""
    rz = rho_eff(z, mu, ha, hb)
    rzb = rho_eff(zb, mu, ha, hb)
    return (z * zb / (4.0 * (z - zb))) * (rz - rzb) / (rz * rzb)


def P_d(ell, d, eta):
    """Normalized Gegenbauer polynomial P_ell^{(d)}(eta) with P_ell^{(d)}(1) = 1."""
    if d == 2:
        return np.cos(ell * np.arccos(eta + 0j))
    nu = (d - 2) / 2.0
    if ell == 0:
        return 1.0 + 0j
    C0 = 1.0 + 0j
    C1 = 2.0 * nu * eta
    for k in range(2, ell + 1):
        Ck = (2.0 * (k + nu - 1.0) * eta * C1 - (k + 2.0 * nu - 2.0) * C0) / k
        C0, C1 = C1, Ck
    norm = gamma(ell + 2.0 * nu) / (gamma(ell + 1.0) * gamma(2.0 * nu))
    return C1 / norm


def k_series(Delta, a, b, z, nterms=220):
    """Exact 1D chiral block k_Delta^{a,b}(z) = z^{Delta/2} 2F1(Delta/2+a, Delta/2+b; Delta; z)."""
    h = Delta / 2.0
    term = 1.0 + 0j
    s = term
    for n in range(1, nterms):
        term *= (h + a + n - 1.0) * (h + b + n - 1.0) * z / ((2.0 * h + n - 1.0) * n)
        s += term
        if abs(term) < 1e-16 * abs(s):
            break
    return (z**h) * s


def k_euler_saddle(Delta, a, b, z, R):
    """Closed-form Euler saddle-point asymptotic of k_Delta^{a,b}(z) for Delta,a,b ~ R."""
    mu = Delta / R
    ha, hb = a / R, b / R
    Aq = (mu / 2.0 - ha) * z
    Bq = -mu + (ha - hb) * z
    Cq = mu / 2.0 + hb
    disc = np.sqrt(Bq**2 - 4.0 * Aq * Cq + 0j)
    t_s = (-Bq - disc) / (2.0 * Aq)
    phi = (
        (mu / 2.0) * np.log(z)
        + mu * np.log(mu)
        - (mu / 2.0 + hb) * np.log(mu / 2.0 + hb)
        - (mu / 2.0 - hb) * np.log(mu / 2.0 - hb)
        + (mu / 2.0 + hb) * np.log(t_s)
        + (mu / 2.0 - hb) * np.log(1.0 - t_s)
        - (mu / 2.0 + ha) * np.log(1.0 - z * t_s)
    )
    fpp = (
        -(mu / 2.0 + hb) / (t_s**2)
        - (mu / 2.0 - hb) / ((1.0 - t_s)**2)
        + (mu / 2.0 + ha) * (z**2) / ((1.0 - z * t_s)**2)
    )
    pref = np.sqrt(
        (mu / 2.0 + hb) * (mu / 2.0 - hb) / (mu * (-fpp))
    ) / (t_s * (1.0 - t_s))
    return pref * np.exp(R * phi)


def kinematics_4mass(m1, m2, m3, m4, s, eta):
    """Exact 4-unequal-mass CM kinematics, P_ij, cross-ratios (u, v), (z, zb), and det H_{3x3}."""
    mu = np.sqrt(s)
    E1 = (s + m1**2 - m2**2) / (2.0 * mu)
    E2 = (s + m2**2 - m1**2) / (2.0 * mu)
    E3 = (s + m3**2 - m4**2) / (2.0 * mu)
    E4 = (s + m4**2 - m3**2) / (2.0 * mu)
    lam12 = (s - (m1 + m2)**2) * (s - (m1 - m2)**2)
    lam34 = (s - (m3 + m4)**2) * (s - (m3 - m4)**2)
    p12 = np.sqrt(lam12) / (2.0 * mu)
    p34 = np.sqrt(lam34) / (2.0 * mu)
    t = m1**2 + m4**2 - 2.0 * E1 * E4 - 2.0 * p12 * p34 * eta
    u_m = m1**2 + m3**2 - 2.0 * E1 * E3 + 2.0 * p12 * p34 * eta
    P12 = ((m1 + m2)**2 - s) / (m1 * m2)
    P34 = ((m3 + m4)**2 - s) / (m3 * m4)
    P13 = ((m1 + m3)**2 - u_m) / (m1 * m3)
    P24 = ((m2 + m4)**2 - u_m) / (m2 * m4)
    P14 = ((m1 + m4)**2 - t) / (m1 * m4)
    P23 = ((m2 + m3)**2 - t) / (m2 * m3)
    u = (P12 * P34) / (P13 * P24)
    v = (P14 * P23) / (P13 * P24)
    Sz = 1.0 + u - v
    z = 0.5 * (Sz + np.sqrt(Sz**2 - 4.0 * u + 0j))
    zb = 0.5 * (Sz - np.sqrt(Sz**2 - 4.0 * u + 0j))
    ms = [m1, m2, m3, m4]
    Mtot = sum(ms)
    dots = np.zeros((4, 4))
    for i in range(4):
        dots[i, i] = ms[i]**2
    dots[0, 1] = dots[1, 0] = (s - m1**2 - m2**2) / 2.0
    dots[2, 3] = dots[3, 2] = (s - m3**2 - m4**2) / 2.0
    dots[0, 3] = dots[3, 0] = (t - m1**2 - m4**2) / 2.0
    dots[1, 2] = dots[2, 1] = (t - m2**2 - m3**2) / 2.0
    dots[0, 2] = dots[2, 0] = (u_m - m1**2 - m3**2) / 2.0
    dots[1, 3] = dots[3, 1] = (u_m - m2**2 - m4**2) / 2.0
    e2A = sum(
        (ms[i]**2 * ms[j]**2 - dots[i, j]**2) / (ms[i] * ms[j])
        for i in range(4)
        for j in range(i + 1, 4)
    )
    V2 = np.linalg.det(dots[:3, :3])
    detH3 = Mtot * (e2A - V2 / (m1 * m2 * m3 * m4))
    return {
        "E": [E1, E2, E3, E4],
        "p12": p12,
        "p34": p34,
        "t": t,
        "u_m": u_m,
        "P": (P12, P34, P13, P24, P14, P23),
        "u": u,
        "v": v,
        "z": z,
        "zb": zb,
        "detH3": detH3,
        "dots": dots,
    }


def detH3_from_st(m1, m2, m3, m4, s, t):
    u_m = m1**2 + m2**2 + m3**2 + m4**2 - s - t
    ms = [m1, m2, m3, m4]
    Mtot = sum(ms)
    dots = np.zeros((4, 4))
    for i in range(4):
        dots[i, i] = ms[i]**2
    dots[0, 1] = dots[1, 0] = (s - m1**2 - m2**2) / 2.0
    dots[2, 3] = dots[3, 2] = (s - m3**2 - m4**2) / 2.0
    dots[0, 3] = dots[3, 0] = (t - m1**2 - m4**2) / 2.0
    dots[1, 2] = dots[2, 1] = (t - m2**2 - m3**2) / 2.0
    dots[0, 2] = dots[2, 0] = (u_m - m1**2 - m3**2) / 2.0
    dots[1, 3] = dots[3, 1] = (u_m - m2**2 - m4**2) / 2.0
    e2A = sum(
        (ms[i]**2 * ms[j]**2 - dots[i, j]**2) / (ms[i] * ms[j])
        for i in range(4)
        for j in range(i + 1, 4)
    )
    V2 = np.linalg.det(dots[:3, :3])
    return Mtot * (e2A - V2 / (m1 * m2 * m3 * m4))


# =============================================================================
# Suite 1: Theorem 1A — Exact 4-Unequal-Mass Conformal Mandelstam Geometry
# =============================================================================

def suite_1_mandelstam_geometry():
    print("=" * 76)
    print("SUITE 1: Theorem 1A — 4-Unequal-Mass Conformal Mandelstam Geometry & Rapidities")
    print("=" * 76)
    m1, m2, m3, m4 = 1.0, 1.5, 1.2, 1.9
    ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
    max_inv_err = 0.0
    max_omz_err = 0.0
    max_tau_err = 0.0
    max_P_err = 0.0
    max_r_err = 0.0
    max_eta_err = 0.0
    max_W_err = 0.0

    for s in [10.5, 14.3, 25.0, 60.0]:
        mu = np.sqrt(s)
        ap = (mu - 2.0 * ha) * (mu + 2.0 * hb) / mu**2
        am = (mu + 2.0 * ha) * (mu - 2.0 * hb) / mu**2
        bp = (mu - 2.0 * ha) * (mu - 2.0 * hb) / mu**2
        bm = (mu + 2.0 * ha) * (mu + 2.0 * hb) / mu**2
        r12 = (s / (s - (m1 - m2)**2)) * (m1 + m2 - mu) / (m1 + m2 + mu)
        r34 = (s / (s - (m3 - m4)**2)) * (m3 + m4 - mu) / (m3 + m4 + mu)
        r_target = np.sqrt(r12 * r34)
        W_target = (m1 + m2 + mu) * (m3 + m4 + mu) / (2.0 * mu * (m1 + m2 + m3 + m4))

        for eta in [-0.95, -0.4, 0.0, 0.37, 0.92]:
            kin = kinematics_4mass(m1, m2, m3, m4, s, eta)
            z, zb = kin["z"], kin["zb"]
            rz = rho_eff(z, mu, ha, hb)
            rzb = rho_eff(zb, mu, ha, hb)

            z_back = z_from_rho_eff(rz, mu, ha, hb)
            max_inv_err = max(max_inv_err, abs(z_back - z))
            omz_fac = ((1.0 - bp * rz) * (1.0 - bm * rz)) / ((1.0 + ap * rz) * (1.0 + am * rz))
            max_omz_err = max(max_omz_err, abs((1.0 - z) - omz_fac))

            ms = [m1, m2, m3, m4]
            tau = [np.sqrt((Ei - mi) / (Ei + mi)) for Ei, mi in zip(kin["E"], ms)]
            ch2 = [(Ei + mi) / (2.0 * mi) for Ei, mi in zip(kin["E"], ms)]
            max_tau_err = max(
                max_tau_err,
                abs((tau[0] + tau[1]) - 2.0 * np.sqrt(abs(r12))),
                abs((tau[2] + tau[3]) - 2.0 * np.sqrt(abs(r34))),
                abs(tau[0] * tau[1] - (mu - m1 - m2) / (mu + m1 + m2)),
                abs(tau[2] * tau[3] - (mu - m3 - m4) / (mu + m3 + m4)),
                abs(tau[0] * tau[2] - am * r_target),
                abs(tau[1] * tau[3] - ap * r_target),
                abs(tau[0] * tau[3] - bm * r_target),
                abs(tau[1] * tau[2] - bp * r_target),
                abs((1.0 - np.prod(tau)) - 1.0 / W_target),
            )

            th = np.arccos(eta)
            ep = np.exp(1j * th)
            P12, P34, P13, P24, P14, P23 = kin["P"]
            max_P_err = max(
                max_P_err,
                abs(P13 - 4.0 * ch2[0] * ch2[2] * abs(1.0 - tau[0] * tau[2] * ep)**2),
                abs(P24 - 4.0 * ch2[1] * ch2[3] * abs(1.0 - tau[1] * tau[3] * ep)**2),
                abs(P14 - 4.0 * ch2[0] * ch2[3] * abs(1.0 + tau[0] * tau[3] * ep)**2),
                abs(P23 - 4.0 * ch2[1] * ch2[2] * abs(1.0 + tau[1] * tau[2] * ep)**2),
            )

            r_num = abs(np.sqrt(rz * rzb))
            eta_num = (rz + rzb) / (-2.0 * r_target)
            max_r_err = max(max_r_err, abs(r_num - r_target))
            max_eta_err = max(max_eta_err, abs(eta_num.real - eta), abs(eta_num.imag))
            W_num = W_factor(z, zb, mu, ha, hb)
            max_W_err = max(max_W_err, abs(W_num - W_target))

    print(f"  Masses (1.0, 1.5, 1.2, 1.9), 20 kinematic points (s in [10.5, 60], eta in [-0.95, 0.92]):")
    print(f"    max |z(rho_eff(z)) - z|          = {max_inv_err:.3e}")
    print(f"    max |(1-z) - 4-factor rational|  = {max_omz_err:.3e}")
    print(f"    max |tau_i rapidity identities|  = {max_tau_err:.3e}")
    print(f"    max |P_ij - 4 ch^2 |1+-t_i t_j|| = {max_P_err:.3e}")
    print(f"    max |r_eff - sqrt(r12 r34)|      = {max_r_err:.3e}")
    print(f"    max |eta_eff - cos(theta)|       = {max_eta_err:.3e}")
    print(f"    max |W - W_closed_form|          = {max_W_err:.3e}")
    assert max(max_inv_err, max_omz_err, max_tau_err, max_P_err, max_r_err, max_eta_err, max_W_err) < 1e-13
    print("  [PASS] Suite 1 passed.\n")


# =============================================================================
# Suite 2: Theorem 1B — General-d Large-R Unequal-Mass Conformal Blocks
# =============================================================================

def exact_block_casimir_series(Delta, ell, a, b, d, z_val, zb_val, Nmax=60):
    """Exact unequal-mass conformal block G_{Delta,ell}^{2a,-2b}(z,zb) via exact Casimir recurrence."""
    nu = (d - 2) / 2.0
    c = {(0, ell): gamma(ell + 1.0) * gamma(2.0 * nu) / gamma(ell + 2.0 * nu)}
    C0_val = Delta * (Delta - d) + ell * (ell + d - 2.0)
    for N in range(1, Nmax + 1):
        E_prev = Delta + N - 1.0
        E_cur = Delta + N
        for j in range(max(0, ell - N), ell + N + 1):
            if (j - (ell + N)) % 2 != 0:
                continue
            rhs = 0.0
            if (N - 1, j - 1) in c and j - 1 >= 0:
                jp = j - 1
                ap = -(jp + 1.0) / (4.0 * (jp + nu)) * (E_prev + jp + 2.0 * a) * (E_prev + jp + 2.0 * b)
                rhs -= ap * c[(N - 1, jp)]
            if (N - 1, j + 1) in c:
                jm = j + 1
                am = -(jm + 2.0 * nu - 1.0) / (4.0 * (jm + nu)) * (E_prev - jm - 2.0 * nu + 2.0 * a) * (E_prev - jm - 2.0 * nu + 2.0 * b)
                rhs -= am * c[(N - 1, jm)]
            denom = 0.5 * (E_cur * (E_cur - d) + j * (j + d - 2.0) - C0_val)
            c[(N, j)] = rhs / denom

    r0 = np.sqrt(z_val * zb_val)
    y = (z_val + zb_val) / (2.0 * r0)
    Cvals = [1.0 + 0j, 2.0 * nu * y]
    for j in range(2, ell + Nmax + 2):
        Cvals.append((2.0 * (j + nu - 1.0) * y * Cvals[-1] - (j + 2.0 * nu - 2.0) * Cvals[-2]) / j)
    total = 0.0 + 0j
    for (N, j), coeff in c.items():
        total += coeff * (r0**N) * Cvals[j]
    return (r0**Delta) * total


def suite_2_conformal_blocks():
    print("=" * 76)
    print("SUITE 2: Theorem 1B — General-d Large-R Unequal-Mass Conformal Blocks")
    print("=" * 76)
    mu, ha, hb = 3.7, 0.35, -0.52
    z0, zb0 = 0.14 + 0.11j, 0.14 - 0.11j

    eps = 1e-7
    dlnW_dz = (np.log(W_factor(z0 + eps, zb0, mu, ha, hb)) - np.log(W_factor(z0 - eps, zb0, mu, ha, hb))) / (2.0 * eps)
    dlnW_dzb = (np.log(W_factor(z0, zb0 + eps, mu, ha, hb)) - np.log(W_factor(z0, zb0 - eps, mu, ha, hb))) / (2.0 * eps)
    Lz, Lzb = Lambda_eik(z0, mu, ha, hb), Lambda_eik(zb0, mu, ha, hb)
    pde_res = abs(z0 * Lz * dlnW_dz + zb0 * Lzb * dlnW_dzb + (zb0 * Lz - z0 * Lzb) / (z0 - zb0) + mu)
    print(f"  O(R^1) Casimir transport PDE residual for W(z, zb) = {pde_res:.3e}")
    assert pde_res < 1e-8

    k_errs = []
    for R in [50.0, 100.0, 200.0]:
        ex_k = k_series(mu * R, ha * R, hb * R, z0, nterms=300)
        as_k = k_euler_saddle(mu * R, ha * R, hb * R, z0, R)
        k_errs.append(abs(ex_k / as_k - 1.0))
    print(f"  1D chiral block Euler saddle |k_exact/k_saddle - 1| at R=50,100,200: "
          f"{[f'{e:.3e}' for e in k_errs]} (ratios: {k_errs[0]/k_errs[1]:.2f}, {k_errs[1]/k_errs[2]:.2f})")
    assert k_errs[2] < 5e-4 and 1.8 < k_errs[0] / k_errs[1] < 2.2 and 1.9 < k_errs[1] / k_errs[2] < 2.1

    rz = rho_eff(z0, mu, ha, hb)
    rzb = rho_eff(zb0, mu, ha, hb)
    eta = (rz + rzb) / (2.0 * np.sqrt(rz * rzb))
    W0 = W_factor(z0, zb0, mu, ha, hb)

    def hyp2f1_series(A, B, C, z, nterms=320):
        term = 1.0 + 0j
        s = term
        for n in range(1, nterms):
            term *= (A + n - 1.0) * (B + n - 1.0) * z / ((C + n - 1.0) * n)
            s += term
            if abs(term) < 1e-16 * abs(s):
                break
        return s

    def ratio_d4_exact_to_asym(Delta, ell, a, b, z_val, zb_val):
        h = Delta / 2.0
        f_p_z = hyp2f1_series(h + ell / 2.0 + a, h + ell / 2.0 + b, Delta + ell, z_val)
        f_p_zb = hyp2f1_series(h + ell / 2.0 + a, h + ell / 2.0 + b, Delta + ell, zb_val)
        f_m_z = hyp2f1_series(h - ell / 2.0 - 1.0 + a, h - ell / 2.0 - 1.0 + b, Delta - ell - 2.0, z_val)
        f_m_zb = hyp2f1_series(h - ell / 2.0 - 1.0 + a, h - ell / 2.0 - 1.0 + b, Delta - ell - 2.0, zb_val)
        f_0_z = hyp2f1_series(h + a, h + b, Delta, z_val)
        f_0_zb = hyp2f1_series(h + a, h + b, Delta, zb_val)
        num = (1.0 / (ell + 1.0)) * (z_val * zb_val / (z_val - zb_val)) * (
            (z_val**(ell / 2.0)) * (zb_val**(-ell / 2.0 - 1.0)) * f_p_z * f_m_zb
            - (zb_val**(ell / 2.0)) * (z_val**(-ell / 2.0 - 1.0)) * f_p_zb * f_m_z
        )
        den = f_0_z * f_0_zb * W0 * P_d(ell, 4, eta)
        return num / den

    Delta10, a10, b10 = mu * 10.0, ha * 10.0, hb * 10.0
    ex_d4_10 = (z0 * zb0)**(Delta10 / 2.0) * (
        (1.0 / 3.0) * (z0 * zb0 / (z0 - zb0)) * (
            (z0**1.0) * (zb0**(-2.0)) * hyp2f1_series(Delta10 / 2.0 + 1.0 + a10, Delta10 / 2.0 + 1.0 + b10, Delta10 + 2.0, z0)
            * hyp2f1_series(Delta10 / 2.0 - 2.0 + a10, Delta10 / 2.0 - 2.0 + b10, Delta10 - 4.0, zb0)
            - (zb0**1.0) * (z0**(-2.0)) * hyp2f1_series(Delta10 / 2.0 + 1.0 + a10, Delta10 / 2.0 + 1.0 + b10, Delta10 + 2.0, zb0)
            * hyp2f1_series(Delta10 / 2.0 - 2.0 + a10, Delta10 / 2.0 - 2.0 + b10, Delta10 - 4.0, z0)
        )
    )
    chk_d4 = abs(ex_d4_10 / exact_block_casimir_series(Delta10, 2, a10, b10, 4, z0, zb0, Nmax=55) - 1.0)
    print(f"  d=4 Dolan-Osborn vs Casimir-series cross-check (R=10, ell=2): rel diff = {chk_d4:.3e}")
    assert chk_d4 < 1e-13

    for d in [3, 4, 5]:
        R_grid = [60.0, 120.0, 240.0] if d == 4 else [15.0, 30.0, 60.0]
        print(f"  Exact unequal-mass block vs asymptotic formula in d = {d} (mu={mu}, ha={ha}, hb={hb}, R={R_grid}):")
        for ell in [0, 1, 2, 3]:
            errs = []
            for R in R_grid:
                Delta, aa, bb = mu * R, ha * R, hb * R
                if d == 4:
                    ratio = ratio_d4_exact_to_asym(Delta, ell, aa, bb, z0, zb0)
                else:
                    ex = exact_block_casimir_series(Delta, ell, aa, bb, d, z0, zb0, Nmax=65)
                    asym = k_series(Delta, aa, bb, z0) * k_series(Delta, aa, bb, zb0) * (W0**((d - 2) / 2.0)) * P_d(ell, d, eta)
                    ratio = ex / asym
                errs.append(abs(ratio - 1.0))
            r1 = errs[0] / errs[1]
            r2 = errs[1] / errs[2]
            print(f"    ell={ell}: |G_ex/G_asym - 1| = {[f'{e:.3e}' for e in errs]} (ratios: {r1:.2f}, {r2:.2f})")
            assert errs[2] < 2e-3 and 1.75 < r2 < 2.40
    print("  [PASS] Suite 2 passed.\n")


# =============================================================================
# Suite 3: Theorem 1C — 4-Mass Contact Diagram, Bidirectional Saddle & Factorization
# =============================================================================

def suite_3_contact_and_saddles():
    print("=" * 76)
    print("SUITE 3: Theorem 1C — 4-Mass Contact Diagram, Bidirectional Saddle & Factorization")
    print("=" * 76)

    m1, m2, m3, m4 = 1.0, 1.5, 1.2, 1.9
    s_e = 4.2
    c12 = (s_e - m1**2 - m2**2) / (2.0 * m1 * m2)
    s12 = np.sqrt(1.0 - c12**2)
    k1 = np.array([m1, 0.0, 0.0])
    k2 = np.array([m2 * c12, m2 * s12, 0.0])
    Ptot = k1 + k2
    u_hat = Ptot / np.linalg.norm(Ptot)
    v_hat = np.array([-u_hat[1], u_hat[0], 0.0])
    w_hat = np.array([0.0, 0.0, 1.0])
    c3 = -(s_e + m3**2 - m4**2) / (2.0 * m3 * np.sqrt(s_e))
    s3 = np.sqrt(1.0 - c3**2)
    phi_rot = 0.73
    k3 = m3 * (c3 * u_hat + s3 * (np.cos(phi_rot) * v_hat + np.sin(phi_rot) * w_hat))
    k4 = -Ptot - k3
    ks = [k1, k2, k3, k4]
    ms = [m1, m2, m3, m4]
    assert np.linalg.norm(sum(ks)) < 1e-14
    for ki, mi in zip(ks, ms):
        assert abs(np.linalg.norm(ki) - mi) < 1e-14
    H_bulk = sum(ms) * np.eye(3) - sum(np.outer(ki, ki) / mi for ki, mi in zip(ks, ms))
    det_bulk = np.linalg.det(H_bulk)
    t_e = np.dot(k1 + k4, k1 + k4)
    det_formula = detH3_from_st(m1, m2, m3, m4, s_e, t_e)
    rel_H_err = abs(det_bulk - det_formula) / abs(det_bulk)
    print(f"  Explicit 4-mass bulk Hessian det vs closed-form det H_3x3: rel err = {rel_H_err:.3e}")
    assert rel_H_err < 1e-13

    mA, mB = 1.0, 1.7
    s_test, t_test = 11.4, -2.3
    u_test = 2.0 * mA**2 + 2.0 * mB**2 - s_test - t_test
    det_AABB = detH3_from_st(mA, mA, mB, mB, s_test, t_test)
    det_AABB_exact = ((mA + mB) / (2.0 * mA**2 * mB**2)) * (4.0 * mA * mB - s_test) * ((mA + mB)**2 - t_test) * ((mA + mB)**2 - u_test)
    err_AABB = abs(det_AABB - det_AABB_exact) / abs(det_AABB_exact)
    det_caustic = abs(detH3_from_st(mA, mA, mB, mB, 4.0 * mA * mB, t_test))
    det_ABAB_fwd = detH3_from_st(mA, mB, mB, mA, s_test, 0.0)
    lam_AB = (s_test - (mA + mB)**2) * (s_test - (mA - mB)**2)
    det_ABAB_fwd_exact = -(2.0 * (mA + mB) / (mA * mB)) * lam_AB
    err_ABAB_fwd = abs(det_ABAB_fwd - det_ABAB_fwd_exact) / abs(det_ABAB_fwd_exact)
    print(f"  AA->BB det H_3x3 factorization rel err = {err_AABB:.3e}; caustic det(s=4 mA mB) = {det_caustic:.3e}")
    print(f"  AB->AB forward (t=0) det H_3x3 rel err = {err_ABAB_fwd:.3e}")
    assert err_AABB < 1e-13 and det_caustic < 1e-13 and err_ABAB_fwd < 1e-13

    s = 14.3
    mu = np.sqrt(s)
    ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0

    def phi_k_val(z, mu_v):
        Aq = (mu_v / 2.0 - ha) * z
        Bq = -mu_v + (ha - hb) * z
        Cq = mu_v / 2.0 + hb
        t_s = (-Bq - np.sqrt(Bq**2 - 4.0 * Aq * Cq + 0j)) / (2.0 * Aq)
        phi = (
            (mu_v / 2.0) * np.log(z)
            + mu_v * np.log(mu_v)
            - (mu_v / 2.0 + hb) * np.log(mu_v / 2.0 + hb)
            - (mu_v / 2.0 - hb) * np.log(mu_v / 2.0 - hb)
            + (mu_v / 2.0 + hb) * np.log(t_s)
            + (mu_v / 2.0 - hb) * np.log(1.0 - t_s)
            - (mu_v / 2.0 + ha) * np.log(1.0 - z * t_s)
        )
        fpp = (
            -(mu_v / 2.0 + hb) / (t_s**2)
            - (mu_v / 2.0 - hb) / ((1.0 - t_s)**2)
            + (mu_v / 2.0 + ha) * (z**2) / ((1.0 - z * t_s)**2)
        )
        pref = np.sqrt((mu_v / 2.0 + hb) * (mu_v / 2.0 - hb) / (mu_v * (-fpp))) / (t_s * (1.0 - t_s))
        return phi, pref

    def phi_contact(mu_v, eta_v):
        kin_v = kinematics_4mass(m1, m2, m3, m4, mu_v**2, eta_v)
        P12, P34, P13, P24, P14, _ = kin_v["P"]
        return (
            ((m1 + m2) / 2.0) * np.log(abs(P12))
            + ((m3 + m4) / 2.0) * np.log(abs(P34))
            + ha * np.log(abs(P24 / P14))
            + hb * np.log(abs(P13 / P14))
            - (m1 + m2 + m3 + m4) * np.log(2.0)
        )

    def gpp_OPE(mu_v, eta_v):
        z_fix = kinematics_4mass(m1, m2, m3, m4, mu_v**2, eta_v)["z"]
        h = 1e-6
        def lrho(mv):
            return np.real(np.log(rho_eff(z_fix, mv, ha, hb)))
        def lr_eff(mv):
            sv = mv**2
            r12 = (sv / (sv - (m1 - m2)**2)) * (m1 + m2 - mv) / (m1 + m2 + mv)
            r34 = (sv / (sv - (m3 - m4)**2)) * (m3 + m4 - mv) / (m3 + m4 + mv)
            return 0.5 * np.log(r12 * r34)
        return (lrho(mu_v + h) - lrho(mu_v - h)) / (2.0 * h) - (lr_eff(mu_v + h) - lr_eff(mu_v - h)) / (2.0 * h)

    etas = [-0.8, -0.3, 0.0, 0.4, 0.85]
    exp_diffs = []
    pref_ratios = {2: [], 3: [], 4: []}
    jac_ratios = []
    leg_ratios = []
    for eta_v in etas:
        kin_v = kinematics_4mass(m1, m2, m3, m4, s, eta_v)
        z_v, zb_v = kin_v["z"], kin_v["zb"]
        ph_z, pr_z = phi_k_val(z_v, mu)
        ph_zb, pr_zb = phi_k_val(zb_v, mu)
        exp_blk = np.real(ph_z + ph_zb)
        exp_c = phi_contact(mu, eta_v)
        exp_diffs.append(exp_blk - exp_c)

        gpp = gpp_OPE(mu, eta_v)
        W_v = W_factor(z_v, zb_v, mu, ha, hb).real
        detH3_v = abs(kin_v["detH3"])
        for d in [2, 3, 4]:
            val = abs(pr_z * pr_zb) * (W_v**((d - 2) / 2.0)) * np.sqrt(detH3_v) / np.sqrt(abs(gpp))
            pref_ratios[d].append(val)

        h = 1e-6
        dz_dmu = (kinematics_4mass(m1, m2, m3, m4, (mu + h)**2, eta_v)["z"]
                  - kinematics_4mass(m1, m2, m3, m4, (mu - h)**2, eta_v)["z"]) / (2.0 * h)
        dz_deta = (kinematics_4mass(m1, m2, m3, m4, s, eta_v + h)["z"]
                   - kinematics_4mass(m1, m2, m3, m4, s, eta_v - h)["z"]) / (2.0 * h)
        J_xy = abs(np.imag(np.conj(dz_dmu) * dz_deta))
        drho_dz = (rho_eff(z_v + h, mu, ha, hb) - rho_eff(z_v - h, mu, ha, hb)) / (2.0 * h)
        r_eff_v = abs(rho_eff(z_v, mu, ha, hb))
        lhs_jac = abs(drho_dz)**2 * J_xy * np.sqrt(1.0 - eta_v**2) / (r_eff_v**2)
        jac_ratios.append(lhs_jac / abs(gpp))

        hL = 1e-4
        def f_inv(mp):
            kv = kinematics_4mass(m1, m2, m3, m4, mp**2, eta_v)
            p1, _ = phi_k_val(kv["z"], mu)
            p2, _ = phi_k_val(kv["zb"], mu)
            return -np.real(p1 + p2) + phi_contact(mp, eta_v)
        g2_inv = (f_inv(mu + hL) - 2.0 * f_inv(mu) + f_inv(mu - hL)) / (hL**2)
        leg_ratios.append(g2_inv / (-gpp))

    exp_spread = max(exp_diffs) - min(exp_diffs)
    pref_spread = {d: (max(v) - min(v)) / np.mean(v) for d, v in pref_ratios.items()}
    jac_err = max(abs(r - 1.0) for r in jac_ratios)
    leg_err = max(abs(r - 1.0) for r in leg_ratios)
    print(f"  4-mass (1.0,1.5,1.2,1.9) forward exponent spread across eta  = {exp_spread:.3e}")
    print(f"  4-mass 1-loop prefactor spread (d=2,3,4)                     = "
          f"({pref_spread[2]:.3e}, {pref_spread[3]:.3e}, {pref_spread[4]:.3e})")
    print(f"  4-mass inversion Jacobian |ratio - 1|                        = {jac_err:.3e}")
    print(f"  4-mass Legendre duality |g''_inv/(-g''_OPE) - 1|             = {leg_err:.3e}")
    assert exp_spread < 1e-13
    assert all(v < 1e-8 for v in pref_spread.values())
    assert jac_err < 1e-6 and leg_err < 1e-3

    def log_cc_AABB(Delta, DA, DB, d, R):
        h = d / 2.0
        return (
            np.log(2.0 * (2.0 * Delta - d) / 256.0)
            - 1.5 * d * np.log(np.pi)
            + (3.0 - d) * np.log(R)
            + 4.0 * gammaln(Delta / 2.0)
            + gammaln(Delta / 2.0 + DA - h)
            + gammaln(Delta / 2.0 + DB - h)
            + 2.0 * np.log(np.pi)
            - gammaln(1.0 + Delta / 2.0 - DA)
            - gammaln(1.0 + Delta / 2.0 - DB)
            - gammaln(Delta)
            - gammaln(Delta - h + 1.0)
            - 2.0 * gammaln(DA - h + 1.0)
            - 2.0 * gammaln(DB - h + 1.0)
        )

    # Non-tautological check directly from 2312.02273 Eqs. (3.17)-(3.19) on the complex principal series Delta = d/2 + i*nu
    def log_f_3pt(D1, D2, D3, d):
        h = d / 2.0
        def log_C(D):
            return loggamma(D) - np.log(2.0) - h * np.log(np.pi) - loggamma(D - h + 1.0)
        return (
            h * np.log(np.pi) - np.log(2.0)
            + log_C(D1) + log_C(D2) + log_C(D3)
            - loggamma(D1) - loggamma(D2) - loggamma(D3)
            + loggamma(0.5 * (D1 + D2 - D3))
            + loggamma(0.5 * (D1 + D2 + D3 - d))
            + loggamma(0.5 * (D2 + D3 - D1))
            + loggamma(0.5 * (D3 + D1 - D2))
        )

    max_fac_err = 0.0
    max_shad_err = 0.0
    for d in [2, 3, 4]:
        for R in [7.3, 45.2]:
            DA, DB = 1.0 * R, 1.53 * R
            Delta_ps = d / 2.0 + 1j * (4.1 * R)
            Delta_sh = d - Delta_ps
            # Check shadow symmetry of the Delta_I-dependent factor g(Delta_I; Delta) = g(Delta_I; d - Delta)
            # Note f_{I,I,Delta} = Phi(Delta) * g(Delta_I; Delta), so f(A,A,D)/f(B,B,D) == f(A,A,d-D)/f(B,B,d-D)
            shad_diff = abs(
                (log_f_3pt(DA, DA, Delta_ps, d) - log_f_3pt(DB, DB, Delta_ps, d))
                - (log_f_3pt(DA, DA, Delta_sh, d) - log_f_3pt(DB, DB, Delta_sh, d))
            )
            max_shad_err = max(max_shad_err, shad_diff)
            # Direct factorization [f_{AA,D} f_{BB,d-D}]^2 == [f_{AA,D} f_{AA,d-D}] [f_{BB,D} f_{BB,d-D}]
            l_AB = log_f_3pt(DA, DA, Delta_ps, d) + log_f_3pt(DB, DB, Delta_sh, d)
            l_AA = log_f_3pt(DA, DA, Delta_ps, d) + log_f_3pt(DA, DA, Delta_sh, d)
            l_BB = log_f_3pt(DB, DB, Delta_ps, d) + log_f_3pt(DB, DB, Delta_sh, d)
            max_fac_err = max(max_fac_err, abs(2.0 * l_AB - (l_AA + l_BB)))
            # Also check smooth envelope on the real axis above threshold
            Delta_r = 4.1 * R
            err_r = abs(2.0 * log_cc_AABB(Delta_r, DA, DB, d, R)
                        - (log_cc_AABB(Delta_r, DA, DA, d, R) + log_cc_AABB(Delta_r, DB, DB, d, R)))
            max_fac_err = max(max_fac_err, err_r)
    print(f"  Exact finite-R factorization |2 log c_c(AB) - log c_c(AA) - log c_c(BB)| = {max_fac_err:.3e} (shadow sym = {max_shad_err:.3e})")
    assert max_fac_err < 1e-11 and max_shad_err < 1e-11
    print("  [PASS] Suite 3 passed.\n")


# =============================================================================
# Suite 4: Theorem 2 — Coupled-Channel Block PSD, AA->BB Obstruction, & Elastic AB->AB
# =============================================================================

def suite_4_unitarity():
    print("=" * 76)
    print("SUITE 4: Theorem 2 — Coupled-Channel Block PSD, AA->BB Contact Check & Elastic AB->AB")
    print("=" * 76)

    # --- 4A: Bare AM-GM violation, finite-R 2Kx2K PSD block matrix, & diagonal cutoff-raising lemma ---
    mA, mB, s = 1.0, 1.3, 7.2
    vAA = 0.25 * (s - 4.0 * mA**2) / mA
    vBB = 0.25 * (s - 4.0 * mB**2) / mB
    vAB = 1.0 / (2.0 * mA / (s - 4.0 * mA**2) + 2.0 * mB / (s - 4.0 * mB**2))
    kappa_AB = np.sqrt(0.5 * (1.0 / vAA + 1.0 / vBB) * np.sqrt(vAA * vBB))

    # Independent cross-check of 1/(R * vAB) against numerical 2nd derivative of exact finite-R OPE density
    R_chk = 20000.0
    DA_c, DB_c, D0_c = mA * R_chk, mB * R_chk, R_chk * np.sqrt(s)
    r_c = np.sqrt(((np.sqrt(s) - 2.0 * mA) / (np.sqrt(s) + 2.0 * mA)) * ((np.sqrt(s) - 2.0 * mB) / (np.sqrt(s) + 2.0 * mB)))
    def log_ope_env(D):
        return (4.0 * gammaln(D / 2.0) + gammaln(D / 2.0 + DA_c - 1.0) + gammaln(D / 2.0 + DB_c - 1.0)
                - gammaln(1.0 + D / 2.0 - DA_c) - gammaln(1.0 + D / 2.0 - DB_c)
                - 2.0 * gammaln(D) + D * np.log(4.0 * r_c))
    inv_sig2_num = -(log_ope_env(D0_c + 1.0) - 2.0 * log_ope_env(D0_c) + log_ope_env(D0_c - 1.0))
    inv_sig2_ana = 1.0 / (R_chk * vAB)
    assert abs(inv_sig2_num / inv_sig2_ana - 1.0) < 2e-3

    R_res = 400.0
    sigAA, sigBB, sigAB = np.sqrt(R_res * vAA), np.sqrt(R_res * vBB), np.sqrt(R_res * vAB)
    K_bare = np.array([
        [1.0 / (np.sqrt(2.0 * np.pi) * sigAA), 1.0 / (np.sqrt(2.0 * np.pi) * sigAB)],
        [1.0 / (np.sqrt(2.0 * np.pi) * sigAB), 1.0 / (np.sqrt(2.0 * np.pi) * sigBB)],
    ])
    det_K_bare = np.linalg.det(K_bare)
    det_K_formula = -(1.0 / (4.0 * np.pi)) * (1.0 / sigAA - 1.0 / sigBB)**2
    assert abs(det_K_bare - det_K_formula) / abs(det_K_formula) < 1e-13

    u_bare = np.array([(2.0 * np.pi * sigAA**2)**0.25, (2.0 * np.pi * sigBB**2)**0.25])
    Mt_bare_single = np.outer(u_bare, u_bare) * K_bare
    min_eig_bare = np.min(np.linalg.eigvalsh(Mt_bare_single))
    print(f"  4A. Bare kernel obstruction (mA={mA}, mB={mB}, s={s}):")
    print(f"      kappa_AB = {kappa_AB:.6f}, bare off-diag = {Mt_bare_single[0,1]:.6f}, min eig(Mt_bare) = {min_eig_bare:+.6f} (< 0)")
    assert abs(Mt_bare_single[0, 1] - kappa_AB) < 1e-12 and min_eig_bare < -0.3

    # Exact K=3 finite-R 2Kx2K Hermitian PSD block inequality with non-integer Delta_I
    rng = np.random.default_rng(42)
    K = 3
    Deltas_ext = np.array([100.37, 131.82, 174.19])
    D_phi = np.diag(np.exp(1j * np.pi * Deltas_ext))
    Mtilde = np.zeros((K, K), dtype=float)
    S_mat = np.zeros((K, K), dtype=complex)
    for _ in range(60):
        v = rng.normal(size=K)
        Delta_O = rng.uniform(350.0, 420.0)
        w_K = rng.uniform(0.01, 1.0)
        Mtilde += w_K * np.outer(v, v)
        phase = np.exp(1j * np.pi * (Delta_O - Deltas_ext[:, None] - Deltas_ext[None, :]))
        S_mat += w_K * np.outer(v, v) * phase
    A11 = D_phi.conj().T @ Mtilde @ D_phi
    A22 = D_phi @ Mtilde @ D_phi.conj().T
    B_2K = np.block([[A11, S_mat], [S_mat.conj().T, A22]])
    schur = A22 - S_mat.conj().T @ np.linalg.inv(A11) @ S_mat
    min_B = np.min(np.linalg.eigvalsh(B_2K))
    min_schur = np.min(np.linalg.eigvalsh(schur))
    print(f"      Random finite-R K=3 block PSD: min eig(B_2K) = {min_B:+.3e}, min eig(Schur) = {min_schur:+.3e}")
    assert min_B >= -1e-12 and min_schur >= -1e-12

    # Analytic diagonal cutoff-raising lemma: f_I(mu) = 2 m_K ln|r_II(mu^2)| - E_c^{(II)}(mu^2) has f_I'(mu) < 0 for mu > 2 m_K
    max_diag_diff = -1e9
    max_fp_err = 0.0
    for mI, mK in [(1.0, 1.3), (1.0, 1.53), (1.0, 3.0)]:
        def f_diag(mu_v):
            rII = (mu_v - 2.0 * mI) / (mu_v + 2.0 * mI)
            return 2.0 * mK * np.log(rII) - 2.0 * mI * np.log((mu_v**2 - 4.0 * mI**2) / (4.0 * mI**2))
        f0 = f_diag(2.0 * mK)
        for mu_v in [2.0 * mK + 0.05, 2.0 * mK + 1.0, 5.0 * mK]:
            diff_val = f_diag(mu_v) - f0
            max_diag_diff = max(max_diag_diff, diff_val)
            eps = 1e-6
            fp_num = (f_diag(mu_v + eps) - f_diag(mu_v - eps)) / (2.0 * eps)
            fp_ana = 4.0 * mI * (2.0 * mK - mu_v) / (mu_v**2 - 4.0 * mI**2)
            max_fp_err = max(max_fp_err, abs(fp_num - fp_ana))
            assert diff_val < 0.0 and fp_ana < 0.0
    print(f"      Diagonal cutoff-raising lemma (mu > 2 m_K): max [f_I(mu)-f_I(2 m_K)] = {max_diag_diff:+.4e} (< 0), "
          f"|f'_num - f'_ana| <= {max_fp_err:.2e}")
    assert max_fp_err < 1e-8

    # --- 4B: AA->BB reflected contact-ratio obstruction & exact d=2 AA->BB trimmed contact check ---
    print("  4B. AA->BB reflected contact-ratio growth (obstruction to naive H3 proof) & exact d=2 trimmed contact check:")
    d = 2
    h = 1.0
    mA_t, mB_t = 1.0, 1.53
    def dEc_AABB(sv):
        return (mA_t * np.log(4.0 * mA_t**2 / sv) + mB_t * np.log(4.0 * mB_t**2 / sv)
                + (mA_t - mB_t) * np.log((sv - 4.0 * mB_t**2) / (sv - 4.0 * mA_t**2)))
    s_crit_AB = brentq(dEc_AABB, 4.0 * mB_t**2 + 1e-10, 100.0 * mB_t**2)
    # Verify exact AA->BB reflected involution at s = 9.8636, eta = 0.3:
    s_inv_chk = 4.0 * mB_t**2 + 0.5
    eta_inv_chk = 0.3
    t_inv = mA_t**2 + mB_t**2 - 0.5 * s_inv_chk - 0.5 * np.sqrt((s_inv_chk - 4.0 * mA_t**2) * (s_inv_chk - 4.0 * mB_t**2)) * eta_inv_chk
    u_inv = 2.0 * mA_t**2 + 2.0 * mB_t**2 - s_inv_chk - t_inv
    st_inv = 16.0 * mA_t**2 * mB_t**2 / s_inv_chk
    tt_inv = (mA_t + mB_t)**2 - (4.0 * mA_t * mB_t / s_inv_chk) * ((mA_t + mB_t)**2 - u_inv)
    ut_inv = (mA_t + mB_t)**2 - (4.0 * mA_t * mB_t / s_inv_chk) * ((mA_t + mB_t)**2 - t_inv)
    u_phys = (s_inv_chk - 4.0 * mA_t**2) * (s_inv_chk - 4.0 * mB_t**2) / ((mA_t + mB_t)**2 - u_inv)**2
    v_phys = ((mA_t + mB_t)**2 - t_inv)**2 / ((mA_t + mB_t)**2 - u_inv)**2
    u_refl = (4.0 * mA_t**2 - st_inv) * (4.0 * mB_t**2 - st_inv) / ((mA_t + mB_t)**2 - ut_inv)**2
    v_refl = ((mA_t + mB_t)**2 - tt_inv)**2 / ((mA_t + mB_t)**2 - ut_inv)**2
    inv_uv_err = max(abs(u_refl - u_phys / v_phys), abs(v_refl - 1.0 / v_phys))
    dEc_dir = (
        mA_t * np.log((4.0 * mA_t**2 - st_inv) / (s_inv_chk - 4.0 * mA_t**2))
        + mB_t * np.log((4.0 * mB_t**2 - st_inv) / (s_inv_chk - 4.0 * mB_t**2))
    )
    assert inv_uv_err < 1e-14 and abs(dEc_dir - dEc_AABB(s_inv_chk)) < 1e-14
    print(f"      mA={mA_t}, mB={mB_t} (4 mB^2={4*mB_t**2:.4f}): s_crit(Delta E_c=0) = {s_crit_AB:.4f}, involution err = {inv_uv_err:.2e}")

    for s_t in [9.56, 4.0 * mB_t**2 + 0.5, 11.36]:
        dEc_val = dEc_AABB(s_t)
        rA_t = (np.sqrt(s_t) - 2.0 * mA_t) / (np.sqrt(s_t) + 2.0 * mA_t)
        rB_t = (np.sqrt(s_t) - 2.0 * mB_t) / (np.sqrt(s_t) + 2.0 * mB_t)
        r_pos = np.sqrt(rA_t * rB_t)
        ref_vals = []
        phys_last = 0.0j
        for R in [40.0, 80.0, 160.0]:
            DA, DB = mA_t * R, mB_t * R
            detH_no_tu = ((mA_t + mB_t) / (2.0 * mA_t**2 * mB_t**2)) * (s_t - 4.0 * mA_t * mB_t)
            pref_Gc = ((1.0 / (4.0 * np.pi**2))**2) / (R**2) * (2.0 * np.pi * R)**1.5 / np.sqrt(detH_no_tu)
            log_abs_Gc = (
                np.log(pref_Gc)
                + DA * np.log(s_t / (4.0 * mA_t**2) - 1.0)
                + DB * np.log(s_t / (4.0 * mB_t**2) - 1.0)
                - np.log((s_t + 4.0 * mA_t * mB_t) / 2.0)
            )

            def log_common(Delta):
                return (
                    np.log(2.0 * (2.0 * Delta - d) / 256.0)
                    - 3.0 * np.log(np.pi)
                    + np.log(R)
                    + 4.0 * gammaln(Delta / 2.0)
                    + gammaln(Delta / 2.0 + DA - h)
                    + gammaln(Delta / 2.0 + DB - h)
                    - gammaln(Delta)
                    - gammaln(Delta - h + 1.0)
                    - 2.0 * gammaln(DA - h + 1.0)
                    - 2.0 * gammaln(DB - h + 1.0)
                )

            sin_diff = np.sin(np.pi * (DB - DA))
            sum_ref = 0.0
            sum_phys = 0.0 + 0.0j
            n_start = int(np.ceil(DB - DA))
            for n in range(n_start, n_start + int(8 * R)):
                Delta = 2.0 * DA + 2.0 * n
                lm = log_common(Delta) + np.log(2.0 * np.pi) - gammaln(n + 1.0) - gammaln(1.0 + n - (DB - DA)) + Delta * np.log(4.0 * r_pos) - log_abs_Gc
                if lm > -50.0:
                    blk_fac = float(hyp2f1(Delta / 2.0, 0.5, (Delta + 1.0) / 2.0, -r_pos**2))**2
                    val = np.exp(lm) * blk_fac / sin_diff
                    sum_ref += val
                    sum_phys += val * np.exp(1j * np.pi * (Delta - DA - DB))
            for m in range(0, int(8 * R)):
                Delta = 2.0 * DB + 2.0 * m
                lm = log_common(Delta) + np.log(2.0 * np.pi) - gammaln(m + 1.0) - gammaln(1.0 + m + (DB - DA)) + Delta * np.log(4.0 * r_pos) - log_abs_Gc
                if lm > -50.0:
                    blk_fac = float(hyp2f1(Delta / 2.0, 0.5, (Delta + 1.0) / 2.0, -r_pos**2))**2
                    val = -np.exp(lm) * blk_fac / sin_diff
                    sum_ref += val
                    sum_phys += val * np.exp(1j * np.pi * (Delta - DA - DB))
            ref_vals.append(abs(sum_ref))
            phys_last = sum_phys
        print(f"      s={s_t:7.4f} (Delta E_c={dEc_val:+.4f}): |ref_trim|(R=40,80,160) = "
              f"[{ref_vals[0]:.2e}, {ref_vals[1]:.2e}, {ref_vals[2]:.2e}], phys(160) = {phys_last.real:+.5f}{phys_last.imag:+.5f}j")
        assert abs(phys_last - (-1j)) < 0.01
        assert ref_vals[2] < 0.1 * ref_vals[1] < 0.05 * ref_vals[0]

    # --- 4C: N_d correction, elastic AB->AB disconnected phase space, & closed-form reflected suppression ---
    print("  4C. Normalization N_d, elastic AB->AB disconnected integral, and reflected Euclidean suppression:")
    for dim in [2, 3, 4, 5]:
        hd = (dim - 1) / 2.0
        Nd_true = (16.0 * np.pi)**(-hd) / gamma(hd)
        for ell in [0, 1, 2, 3]:
            if dim == 2 and ell == 0:
                n_ell = (2.0**(dim + 1) * np.pi**hd) / gamma(hd)
            else:
                n_ell = (2.0**(dim + 1) * np.pi**hd * (2 * ell + dim - 2) * gamma(ell + dim - 2)) / (gamma(hd) * gamma(ell + 1))
            lhs_orth, _ = quad(lambda x: 0.5 * (1.0 - x**2)**((dim - 3) / 2.0) * (P_d(ell, dim, x).real**2), -1.0, 1.0)
            rhs_orth = 1.0 / (Nd_true * n_ell)
            assert abs(lhs_orth - rhs_orth) / rhs_orth < 1e-10
    print("      Gegenbauer orthogonality verified for d=2,3,4,5, ell=0..3 with N_d = (16 pi)^{(1-d)/2}/Gamma((d-1)/2).")

    mA_e, mB_e, s_e = 1.0, 1.7, 12.5
    lam_e = (s_e - (mA_e + mB_e)**2) * (s_e - (mA_e - mB_e)**2)
    Mtot_e = 2.0 * (mA_e + mB_e)
    for dim in [2, 3, 4]:
        hd = (dim - 1) / 2.0
        Nd_true = (16.0 * np.pi)**(-hd) / gamma(hd)
        target_inv_phi = 0.5 * (s_e**((dim - 1) / 2.0)) * (lam_e**(-(dim - 2) / 2.0))
        A_exp = ((mA_e + mB_e) / (8.0 * mA_e * mB_e)) * (lam_e / s_e)
        detH3_0 = (2.0 * (mA_e + mB_e) / (mA_e * mB_e)) * lam_e
        Gc_pref = (
            ((mA_e * mB_e)**((dim - 2) / 2.0) / (4.0 * np.pi**dim))
            * ((2.0 * np.pi)**((dim + 1) / 2.0))
            / ((Mtot_e**((dim - 2) / 2.0)) * np.sqrt(detH3_0))
        )
        I_t = (Nd_true / 2.0) * (2.0**(hd - 1.0)) * gamma(hd) * (A_exp**(-hd)) / Gc_pref
        rel_disc = abs(I_t - target_inv_phi) / target_inv_phi
        print(f"      d={dim}: I_t(AB->AB) = {I_t:.8f}, 1/Phi_AB^dist = {target_inv_phi:.8f} (rel err = {rel_disc:.3e})")
        assert rel_disc < 1e-13

    for mA_r, mB_r in [(1.0, 1.0), (1.0, 1.7), (1.0, 10.0), (1.0, 100.0)]:
        M = mA_r + mB_r
        max_dE = -1e9
        min_gram = 1e9
        max_id_err = 0.0
        for eps_s in [1e-4, 1e-2, 0.2, 2.0, 20.0]:
            s_p = M**2 * (1.0 + eps_s)
            lam_p = (s_p - (mA_r + mB_r)**2) * (s_p - (mA_r - mB_r)**2)
            for eta_p in [-1.0, -0.7, 0.0, 0.7, 1.0]:
                t_p = -lam_p / (2.0 * s_p) * (1.0 - eta_p)
                u_p = 2.0 * mA_r**2 + 2.0 * mB_r**2 - s_p - t_p
                beta = np.sqrt((4.0 * mA_r**2 - t_p) * (4.0 * mB_r**2 - t_p)) / (s_p - u_p)
                R_sq = np.sqrt((mA_r - mB_r)**2 + 4.0 * mA_r * mB_r * beta**2)
                t_E = 4.0 * mA_r * mB_r * (M - R_sq) / (M + R_sq)
                Y = 8.0 * mA_r * mB_r * M / (M + R_sq)
                A_u = (s_p - M**2) / (M**2 - u_p)
                X = Y / (1.0 + A_u)
                u_E = M**2 - X
                s_E = M**2 - A_u * X
                assert -1e-12 <= t_E < 4.0 * min(mA_r, mB_r)**2
                rA = (4.0 * mA_r**2 - t_E) / (4.0 * mA_r**2 - t_p)
                rB = (4.0 * mB_r**2 - t_E) / (4.0 * mB_r**2 - t_p)
                dE_sym = mA_r * np.log(rA) + mB_r * np.log(rB)
                dE_dir = (mA_r + mB_r) * np.log((M**2 - s_E) / (s_p - M**2)) + (mB_r - mA_r) * np.log(((M**2 - u_E) / (M**2 - u_p)) / rA)
                max_id_err = max(max_id_err, abs(dE_sym - dE_dir))
                max_dE = max(max_dE, dE_sym)
                g12 = (s_E - mA_r**2 - mB_r**2) / (2.0 * mA_r * mB_r)
                g13 = (u_E - mA_r**2 - mB_r**2) / (2.0 * mA_r * mB_r)
                g23 = (t_E - 2.0 * mB_r**2) / (2.0 * mB_r**2)
                G = np.array([[1.0, g12, g13], [g12, 1.0, g23], [g13, g23, 1.0]])
                detG_exact = (t_E * (Y**2) * (M**2) * (-t_p)) / (4.0 * mA_r**2 * mB_r**4 * (s_p - u_p)**2)
                assert abs(np.linalg.det(G) - detG_exact) < 1e-12
                assert (mA_r - mB_r)**2 - 1e-10 <= s_E < M**2 and (mA_r - mB_r)**2 - 1e-10 <= u_E < M**2
                min_gram = min(min_gram, np.min(np.linalg.eigvalsh(G)))
        print(f"      Reflected AB->AB (mA={mA_r:3.1f}, mB={mB_r:5.1f}): max dE = {max_dE:+.4e} (< 0), "
              f"min Gram eig = {min_gram:+.2e}, id err = {max_id_err:.2e}")
        assert max_dE < 0.0 and min_gram >= -1e-13 and max_id_err < 1e-6
    print("  [PASS] Suite 4 passed.\n")


# =============================================================================
# Suite 5: Theorem 3 — Flat-Space Limit of Carmi-Moreno-Sukholuski CDR (2503.08774)
# =============================================================================

def F3_wkb_unified(alpha, beta, xi, eta):
    """
    Large-R 1-loop asymptotic of F_3(1/2+alpha*R, 1/2-beta*R, 1/2-alpha*R, 1/2+beta*R; 1; xi, eta)
    handling all three non-trivial regimes without singularity:
      - alpha = 0, beta > 0 (elastic a = b != 0): boundary endpoint Laplace integral at t = 0
      - beta = 0, alpha > 0 (elastic a = -b != 0): boundary endpoint Laplace integral at t = 1
      - alpha > 0, beta > 0 (general 4-mass, incl. a=0 or b=0): interior saddle via stable Citardauq root
    """
    if alpha < 1e-14:
        phi0 = 2.0 * beta * np.arcsinh(np.sqrt(-eta))
        pref_F3 = 1.0 / np.sqrt(4.0 * np.pi * beta * np.sqrt(-eta * (1.0 - eta)))
        return phi0, pref_F3, 0.0, -beta / np.sqrt(-eta * (1.0 - eta))
    if beta < 1e-14:
        phi0 = 2.0 * alpha * np.arcsinh(np.sqrt(-xi))
        pref_F3 = 1.0 / np.sqrt(4.0 * np.pi * alpha * np.sqrt(-xi * (1.0 - xi)))
        return phi0, pref_F3, -alpha / np.sqrt(-xi * (1.0 - xi)), 0.0

    A1 = alpha**2 * (-xi)
    B1 = beta**2 * (-eta)
    qa = B1 * xi - A1 * eta
    qb = A1 * (2.0 * eta - 1.0) - B1
    qc = A1 * (1.0 - eta)
    # Numerically stable Citardauq formula (always qb < 0, qc > 0, valid even when qa = 0 i.e. alpha = beta)
    t_s = 2.0 * qc / (-qb + np.sqrt(max(0.0, qb**2 - 4.0 * qa * qc)))
    phi0 = 2.0 * alpha * np.arcsinh(np.sqrt(-t_s * xi)) + 2.0 * beta * np.arcsinh(np.sqrt(-(1.0 - t_s) * eta))
    phi_tt = (
        -0.5 * alpha * np.sqrt(-xi) * (1.0 - 2.0 * t_s * xi) / ((t_s * (1.0 - t_s * xi))**1.5)
        - 0.5 * beta * np.sqrt(-eta) * (1.0 - 2.0 * (1.0 - t_s) * eta) / (((1.0 - t_s) * (1.0 - (1.0 - t_s) * eta))**1.5)
    )
    phi_u = alpha * np.sqrt(-t_s * xi) / np.sqrt(1.0 - t_s * xi) + beta * np.sqrt(-(1.0 - t_s) * eta) / np.sqrt(1.0 - (1.0 - t_s) * eta)
    denom1 = np.sqrt(4.0 * np.pi * alpha * np.sqrt(-t_s * xi * (1.0 - t_s * xi)))
    denom2 = np.sqrt(4.0 * np.pi * beta * np.sqrt(-(1.0 - t_s) * eta * (1.0 - (1.0 - t_s) * eta)))
    pref_F3 = (phi_u / (denom1 * denom2)) * np.sqrt(2.0 * np.pi / (-phi_tt))
    dphi_dxi = -alpha * np.sqrt(t_s) / np.sqrt(-xi * (1.0 - t_s * xi))
    dphi_deta = -beta * np.sqrt(1.0 - t_s) / np.sqrt(-eta * (1.0 - (1.0 - t_s) * eta))
    return phi0, pref_F3, dphi_dxi, dphi_deta


def suite_5_cms_dispersion():
    print("=" * 76)
    print("SUITE 5: Theorem 3 — Flat-Space Limit of Carmi-Moreno-Sukholuski CDR (2503.08774)")
    print("=" * 76)

    # --- 5A: Exact finite-R 1D Legendre integral & endpoint Laplace asymptotics for elastic a = +-b ---
    def F3_series(A, B, xi, eta, N=25):
        tot = 0.0
        for m in range(N):
            pm = 1.0
            for k in range(m):
                pm *= (0.5 + A + k) * (0.5 - A + k) / (k + 1)
            for n in range(N):
                pn = 1.0
                for k in range(n):
                    pn *= (0.5 + B + k) * (0.5 - B + k) / (k + 1)
                tot += pm * pn / factorial(m + n) * (xi**m) * (eta**n)
        return tot

    def F3_integral(A, B, xi, eta):
        a1, b1 = 0.5 + A, 0.5 - A
        a2, b2 = 0.5 + B, 0.5 - B
        def integ(t):
            f1 = hyp2f1(a1, b1, 1.0, t * xi)
            f2 = hyp2f1(a2, b2, 1.0, (1.0 - t) * eta)
            df1 = (a1 * b1) * hyp2f1(a1 + 1.0, b1 + 1.0, 2.0, t * xi) * (t * xi)
            df2 = (a2 * b2) * hyp2f1(a2 + 1.0, b2 + 1.0, 2.0, (1.0 - t) * eta) * ((1.0 - t) * eta)
            return f1 * f2 + df1 * f2 + f1 * df2
        val, _ = quad(integ, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
        return val

    A_t, B_t, xi_t, eta_t = 0.37, 0.21, -0.25, -0.18
    f3_err = abs(F3_series(A_t, B_t, xi_t, eta_t) - F3_integral(A_t, B_t, xi_t, eta_t))
    # Also verify both Appell F_3 PDEs outside the series disk (xi=-2.3, eta=-1.7) for analytic continuation
    A_p, B_p, xi_p, eta_p, h_p = 0.73, -0.41, -2.3, -1.7, 1e-4
    f00 = F3_integral(A_p, B_p, xi_p, eta_p)
    fpx, fmx = F3_integral(A_p, B_p, xi_p + h_p, eta_p), F3_integral(A_p, B_p, xi_p - h_p, eta_p)
    fpy, fmy = F3_integral(A_p, B_p, xi_p, eta_p + h_p), F3_integral(A_p, B_p, xi_p, eta_p - h_p)
    fpp = F3_integral(A_p, B_p, xi_p + h_p, eta_p + h_p)
    fpm = F3_integral(A_p, B_p, xi_p + h_p, eta_p - h_p)
    fmp = F3_integral(A_p, B_p, xi_p - h_p, eta_p + h_p)
    fmm = F3_integral(A_p, B_p, xi_p - h_p, eta_p - h_p)
    pde1 = xi_p * (1.0 - xi_p) * ((fpx - 2.0 * f00 + fmx) / h_p**2) + eta_p * ((fpp - fpm - fmp + fmm) / (4.0 * h_p**2)) + (1.0 - 2.0 * xi_p) * ((fpx - fmx) / (2.0 * h_p)) + (A_p**2 - 0.25) * f00
    pde2 = eta_p * (1.0 - eta_p) * ((fpy - 2.0 * f00 + fmy) / h_p**2) + xi_p * ((fpp - fpm - fmp + fmm) / (4.0 * h_p**2)) + (1.0 - 2.0 * eta_p) * ((fpy - fmy) / (2.0 * h_p)) + (B_p**2 - 0.25) * f00
    pde_out_err = max(abs(pde1 / f00), abs(pde2 / f00))
    print(f"  5A. Exact 1D Legendre integral vs Appell F_3 double series: diff = {f3_err:.3e}; outside-disk PDE rel res = {pde_out_err:.3e}")
    assert f3_err < 1e-13 and pde_out_err < 1e-6

    # Direct finite-R check of endpoint Laplace asymptotics for BOTH degenerate elastic cases:
    # (1) a = b != 0 (alpha=0, endpoint t=0) and (2) a = -b != 0 (beta=0, endpoint t=1)
    gl_x, gl_w = np.polynomial.legendre.leggauss(72)
    phis_gl = 0.5 * np.pi * (gl_x + 1.0)
    wts_gl = 0.5 * np.pi * gl_w
    cos_gl = np.cos(phis_gl)

    def P_leg_scaled(nu, w):
        a_h = 2.0 * np.arcsinh(np.sqrt(-w))
        arg = 0.5 * (1.0 + cos_gl) + 0.5 * np.exp(-2.0 * a_h) * (1.0 - cos_gl)
        return (1.0 / np.pi) * np.sum(wts_gl * (arg**nu)), nu * a_h

    xi_ep, eta_ep, nu_ep = -0.35, -0.22, 0.65
    for mode_label, w_main, w_other, at_zero in [
        ("Elastic a=b (alpha=0, t=0)", eta_ep, xi_ep, True),
        ("Elastic a=-b (beta=0, t=1)", xi_ep, eta_ep, False),
    ]:
        ep_errs = []
        for R in [40.0, 80.0, 160.0, 320.0]:
            B_ep = nu_ep * R
            def I_ep(u):
                a0 = 2.0 * np.arcsinh(np.sqrt(-u * w_main))
                shift = (B_ep - 0.5) * a0
                def integ(t):
                    t_other = t if at_zero else (1.0 - t)
                    t_main = (1.0 - t) if at_zero else t
                    p1 = hyp2f1(0.5, 0.5, 1.0, u * t_other * w_other)
                    v2, l2 = P_leg_scaled(B_ep - 0.5, u * t_main * w_main)
                    return p1 * v2 * np.exp(l2 - shift)
                tc = min(0.5, 25.0 / R)
                if at_zero:
                    va, _ = quad(integ, 0.0, tc, epsabs=1e-13, epsrel=1e-12)
                    vb, _ = quad(integ, tc, 1.0, epsabs=1e-13, epsrel=1e-12)
                else:
                    va, _ = quad(integ, 0.0, 1.0 - tc, epsabs=1e-13, epsrel=1e-12)
                    vb, _ = quad(integ, 1.0 - tc, 1.0, epsabs=1e-13, epsrel=1e-12)
                return u * (va + vb), shift
            eps_u = 1e-6
            vp, sp = I_ep(1.0 + eps_u)
            _, s0 = I_ep(1.0)
            vm, sm = I_ep(1.0 - eps_u)
            f3_s = (vp * np.exp(sp - s0) - vm * np.exp(sm - s0)) / (2.0 * eps_u)
            asym_s = (np.sqrt(-w_main) + np.sqrt(1.0 - w_main)) / np.sqrt(4.0 * np.pi * B_ep * np.sqrt(-w_main * (1.0 - w_main)))
            ep_errs.append(abs(f3_s / asym_s - 1.0))
        print(f"      {mode_label} endpoint Laplace |F3_ex/F3_as - 1| at R=40,80,160,320: "
              f"{[f'{e:.3e}' for e in ep_errs]} (ratios: {ep_errs[0]/ep_errs[1]:.2f}, {ep_errs[1]/ep_errs[2]:.2f}, {ep_errs[2]/ep_errs[3]:.2f})")
        assert ep_errs[3] < 3e-4 and ep_errs[3] < ep_errs[2] < ep_errs[1] < ep_errs[0] and 1.80 < ep_errs[2] / ep_errs[3] < 2.20

    # Helper to compute stripped kinematics & Mellin contact saddle variables g_ij
    def get_kin_st(m1, m2, m3, m4, s, t):
        Mtot = m1 + m2 + m3 + m4
        ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
        u_m = m1**2 + m2**2 + m3**2 + m4**2 - s - t
        P12 = ((m1 + m2)**2 - s) / (m1 * m2)
        P34 = ((m3 + m4)**2 - s) / (m3 * m4)
        P14 = ((m1 + m4)**2 - t) / (m1 * m4)
        P23 = ((m2 + m3)**2 - t) / (m2 * m3)
        P13 = ((m1 + m3)**2 - u_m) / (m1 * m3)
        P24 = ((m2 + m4)**2 - u_m) / (m2 * m4)
        u = (P12 * P34) / (P13 * P24)
        v = (P14 * P23) / (P13 * P24)
        Sz = 1.0 + u - v
        z = 0.5 * (Sz + np.sqrt(Sz**2 - 4.0 * u + 0j))
        zb = 0.5 * (Sz - np.sqrt(Sz**2 - 4.0 * u + 0j))
        Ec = (
            ((m1 + m2) / 2.0) * np.log(abs(P12) / 4.0)
            + ((m3 + m4) / 2.0) * np.log(abs(P34) / 4.0)
            + ha * np.log(abs(P24 / P14))
            + hb * np.log(abs(P13 / P14))
        )
        g = {
            "12": ((m1 + m2)**2 - s) / (2.0 * Mtot),
            "34": ((m3 + m4)**2 - s) / (2.0 * Mtot),
            "14": ((m1 + m4)**2 - t) / (2.0 * Mtot),
            "23": ((m2 + m3)**2 - t) / (2.0 * Mtot),
            "13": ((m1 + m3)**2 - u_m) / (2.0 * Mtot),
            "24": ((m2 + m4)**2 - u_m) / (2.0 * Mtot),
        }
        return u, v, z, zb, Ec, g, detH3_from_st(m1, m2, m3, m4, s, t)

    def solve_L_star(alpha, beta, Vz, Vw, target_Q):
        """Unique root L* > (alpha+beta)/2 of Q(L) = (p'(L)^2 - alpha^2/4)/(p(L)^2 - alpha^2/4) = target_Q."""
        L0 = 0.5 * (alpha + beta)
        def p_and_pp(L):
            dz = Vz * L**2 + (1.0 - Vz) * (beta**2 / 4.0 - Vz * alpha**2 / 4.0)
            p = (L**2 - beta**2 / 4.0 + Vz * alpha**2 / 4.0) / (L + np.sqrt(max(0.0, dz)))
            dw = Vw * L**2 + (1.0 - Vw) * (beta**2 / 4.0 - Vw * alpha**2 / 4.0)
            pp = (L + np.sqrt(max(0.0, dw))) / (1.0 - Vw)
            return p, pp
        def fQ(L):
            p, pp = p_and_pp(L)
            # Use exact algebraic identity p^2 - alpha^2/4 = ((L - p)^2 - beta^2/4) / Vz to avoid cancellation near p -> alpha/2
            den = ((L - p)**2 - beta**2 / 4.0) / Vz
            return (pp**2 - alpha**2 / 4.0) / den - target_Q
        lo = L0 + 1e-4
        while fQ(lo) <= 0.0:
            lo = L0 + 0.1 * (lo - L0)
        hi = max(L0 + 1.0, 2.0)
        while fQ(hi) >= 0.0:
            hi *= 2.0
        Ls = brentq(fQ, lo, hi, xtol=1e-13, rtol=1e-13)
        p, pp = p_and_pp(Ls)
        return Ls, p, pp

    # --- 5B: Analytic proof verification across ALL 7 mass regimes + 200 random 4-mass Euclidean cases ---
    cases_7 = [
        ("Elastic a=b>0 (AB->AB)", (1.0, 1.5, 1.5, 1.0), 3.2, 1.5, [10.0, 20.0, 50.0]),
        ("Elastic a=b<0 (BA->BA)", (2.3, 1.0, 1.0, 2.3), 5.0, 2.0, [30.0]),
        ("Elastic a=-b>0 (AB->BA)", (1.0, 2.1, 1.0, 2.1), 5.5, 2.0, [15.0]),
        ("Elastic a=-b<0 (BA->AB)", (2.1, 1.0, 2.1, 1.0), 5.5, 2.0, [15.0]),
        ("Special b=0, a!=0", (1.0, 2.5, 1.7, 1.7), 4.0, 2.0, [25.0]),
        ("Special a=0, b!=0", (1.7, 1.7, 1.0, 2.5), 4.0, 2.0, [25.0]),
        ("General 4-mass", (1.0, 1.5, 1.2, 1.9), 3.2, 2.0, [10.0, 15.0, 30.0, 80.0]),
    ]
    print("  5B. Analytic proof & 1-loop Cauchy kernel check across all 7 non-trivial mass regimes:")
    for label, (m1, m2, m3, m4), s_z, t_z, tw_list in cases_7:
        Mtot = m1 + m2 + m3 + m4
        ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
        alpha, beta = abs(ha - hb), abs(ha + hb)
        uz, vz, z, zb, Ec_z, gz, detH3_z = get_kin_st(m1, m2, m3, m4, s_z, t_z)
        s_max = min((m1 + m2)**2, (m3 + m4)**2)
        for t_w in tw_list:
            # Analytic s_+(t_w) boundary & unique s_KC in (s_+(t_w), s_z)
            E1t = (t_w + m1**2 - m4**2) / (2.0 * np.sqrt(t_w))
            E2t = (t_w + m2**2 - m3**2) / (2.0 * np.sqrt(t_w))
            p14 = np.sqrt((t_w - (m1 + m4)**2) * (t_w - (m1 - m4)**2)) / (2.0 * np.sqrt(t_w))
            p23 = np.sqrt((t_w - (m2 + m3)**2) * (t_w - (m2 - m3)**2)) / (2.0 * np.sqrt(t_w))
            s_plus = m1**2 + m2**2 - 2.0 * E1t * E2t + 2.0 * p14 * p23
            assert s_plus <= min((m1 - m2)**2, (m3 - m4)**2) + 1e-12 < s_z < s_max

            def psi_diff(s_try):
                uw_t, vw_t, _, _, _, _, _ = get_kin_st(m1, m2, m3, m4, s_try, t_w)
                return np.sqrt(uw_t) / (1.0 - np.sqrt(vw_t)) - np.sqrt(uz) / (1.0 + np.sqrt(vz))

            s_KC = brentq(psi_diff, s_plus + 1e-10, s_z, xtol=1e-13)
            _, vw_kc, _, _, Ec_kc, _, _ = get_kin_st(m1, m2, m3, m4, s_KC, t_w)
            E_KC = 0.5 * (ha + hb) * np.log(vw_kc / vz) + (Ec_kc - Ec_z)

            def tot_exp(s_w):
                uw, vw, _, _, Ec_w, _, _ = get_kin_st(m1, m2, m3, m4, s_w, t_w)
                y = np.sqrt(vz * vw)
                sC = (uz * (1.0 - vw) + uw * (1.0 - vz)) / np.sqrt(uz * uw)
                xi = 0.5 * (1.0 + y - 0.5 * sC)
                eta = xi / y
                phi0, _, _, _ = F3_wkb_unified(alpha, beta, xi, eta)
                return phi0 + 0.5 * (ha + hb) * np.log(vw / vz) + (Ec_w - Ec_z)

            # Check analytic E''_KB(s_z) vs 4th-order finite difference
            uw0, vw0, w, wb, Ec_w0, gw0, detH3_w = get_kin_st(m1, m2, m3, m4, s_z, t_w)
            w0, wb0 = sorted([w.real, wb.real])
            L_z = 0.5 * (m1 + m2) - gz["12"]
            p_z = 0.5 * (gz["13"] + gz["24"])
            pp_z = 0.5 * (gw0["13"] + gw0["24"])
            A_z = 1.0 / (L_z - alpha**2 / (4.0 * p_z) - beta**2 / (4.0 * (L_z - p_z)))
            B_z = 1.0 / (L_z - alpha**2 / (4.0 * pp_z) + beta**2 / (4.0 * (pp_z - L_z)))
            S12 = 1.0 / gz["12"] + 1.0 / gz["34"]
            Epp_ana = -(1.0 / (8.0 * Mtot**2)) * (2.0 * A_z + S12) * (2.0 * B_z + S12) / (A_z - B_z)

            E0 = tot_exp(s_z)
            eps_d = 2e-4
            Epp_num = (-tot_exp(s_z + 2 * eps_d) + 16 * tot_exp(s_z + eps_d) - 30 * E0
                       + 16 * tot_exp(s_z - eps_d) - tot_exp(s_z - 2 * eps_d)) / (12.0 * eps_d**2)
            epp_rel = abs(Epp_ana - Epp_num) / abs(Epp_ana)

            # Check exact Envelope-Theorem derivative & strict unimodality on (s_KC, s_max)
            for s_chk in [0.5 * (s_KC + s_z), 0.5 * (s_z + s_max)]:
                uw_c, vw_c, _, _, _, gw_c, _ = get_kin_st(m1, m2, m3, m4, s_chk, t_w)
                Ls, p_c, pp_c = solve_L_star(alpha, beta, vz, vw_c, uz / uw_c)
                g12_s = 0.5 * (m1 + m2) - Ls
                g34_s = 0.5 * (m3 + m4) - Ls
                g13p_s = pp_c - 0.5 * (ha - hb)
                g24p_s = pp_c + 0.5 * (ha - hb)
                dE_ana = (g13p_s / gw_c["13"] + g24p_s / gw_c["24"] - g12_s / gw_c["12"] - g34_s / gw_c["34"]) / (2.0 * Mtot)
                h_d = 1e-6
                dE_num = (tot_exp(s_chk + h_d) - tot_exp(s_chk - h_d)) / (2.0 * h_d)
                assert abs(dE_ana - dE_num) < 1e-6 * (1.0 + abs(dE_ana))
                if s_chk < s_z:
                    assert dE_ana > 0.0 and tot_exp(s_chk) < 0.0
                else:
                    assert dE_ana < 0.0 and tot_exp(s_chk) < 0.0

            # 1-loop saddle prefactor vs 1/(pi*(t_w - t_z)) using exact Epp_ana
            y0 = np.sqrt(vz * vw0)
            sC0 = (uz * (1.0 - vw0) + uw0 * (1.0 - vz)) / np.sqrt(uz * uw0)
            xi0 = 0.5 * (1.0 + y0 - 0.5 * sC0)
            eta0 = xi0 / y0
            x0 = 4.0 * y0 / ((0.5 * sC0)**2 - (1.0 - y0)**2)
            _, pref_F3, dxi, deta = F3_wkb_unified(alpha, beta, xi0, eta0)
            dxi_dx = y0 / (x0**2 * (0.5 * sC0))
            dphi_dx = dxi_dx * dxi + (dxi_dx / y0) * deta
            eps_j = 1e-5
            def wwb(sv, tv):
                _, _, ww, wwb_, _, _, _ = get_kin_st(m1, m2, m3, m4, sv, tv)
                return sorted([ww.real, wwb_.real])
            wps, wbps = wwb(s_z + eps_j, t_w); wms, wbms = wwb(s_z - eps_j, t_w)
            wpt, wbpt = wwb(s_z, t_w + eps_j); wmt, wbmt = wwb(s_z, t_w - eps_j)
            jac = abs(((wps - wms) / (2 * eps_j)) * ((wbpt - wbmt) / (2 * eps_j))
                      - ((wpt - wmt) / (2 * eps_j)) * ((wbps - wbms) / (2 * eps_j)))
            KB_pref = (1.0 / (2.0 * np.pi * (w0 * wb0)**2)) * (abs(z * zb) * (wb0 - w0) * sC0 * x0**2 / (8.0 * y0**1.5)) * abs(dphi_dx) * pref_F3
            res_saddle = KB_pref * np.sqrt(abs(detH3_z / detH3_w)) * jac * np.sqrt(2.0 * np.pi / (-Epp_ana))
            target = 1.0 / (np.pi * (t_w - t_z))
            ratio_t = res_saddle / target
            print(f"      {label:24s} t_w={t_w:4.1f}: x_*={x0:.4f}<1, E0={E0:+.1e}, E''_err={epp_rel:.1e}, "
                  f"E_KC={E_KC:+.4f}<0, KB/target={ratio_t:.10f}")
            assert 0.0 < x0 < 1.0 and abs(E0) < 1e-12 and epp_rel < 1e-5 and Epp_ana < 0.0
            assert E_KC < -1e-4 and abs(ratio_t - 1.0) < 1e-8

    # Randomized stress test across 200 arbitrary 4-unequal-mass Euclidean configurations
    rng_5 = np.random.default_rng(2026)
    n_rand_ok = 0
    max_rand_E0 = 0.0
    max_rand_EKC = -1e9
    min_rand_invB_m_invA = 1e9
    for _ in range(250):
        m1, m2, m3, m4 = rng_5.uniform(0.25, 4.0, size=4)
        s_lo = max((m1 - m2)**2, (m3 - m4)**2)
        s_hi = min((m1 + m2)**2, (m3 + m4)**2)
        if s_lo >= s_hi - 0.15:
            continue
        s_z = rng_5.uniform(s_lo + 0.05 * (s_hi - s_lo), s_hi - 0.05 * (s_hi - s_lo))
        c12 = (s_z - m1**2 - m2**2) / (2.0 * m1 * m2)
        s12 = np.sqrt(max(0.0, 1.0 - c12**2))
        k1 = np.array([m1, 0.0, 0.0])
        k2 = np.array([m2 * c12, m2 * s12, 0.0])
        Ptot = k1 + k2
        uhat = Ptot / np.linalg.norm(Ptot)
        vhat = np.array([-uhat[1], uhat[0], 0.0])
        what = np.array([0.0, 0.0, 1.0])
        c3 = -(s_z + m3**2 - m4**2) / (2.0 * m3 * np.sqrt(s_z))
        s3 = np.sqrt(max(0.0, 1.0 - c3**2))
        phi = rng_5.uniform(0.15, np.pi - 0.15)
        k3 = m3 * (c3 * uhat + s3 * (np.cos(phi) * vhat + np.sin(phi) * what))
        k4 = -Ptot - k3
        t_z = np.dot(k1 + k4, k1 + k4)
        t_w = max((m1 + m4)**2, (m2 + m3)**2) + rng_5.uniform(0.3, 40.0)
        ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
        alpha, beta = abs(ha - hb), abs(ha + hb)
        uz, vz, _, _, Ec_z, gz, _ = get_kin_st(m1, m2, m3, m4, s_z, t_z)
        uw0, vw0, _, _, Ec_w0, gw0, _ = get_kin_st(m1, m2, m3, m4, s_z, t_w)
        assert np.sqrt(uw0) + np.sqrt(vw0) < 1.0
        L_z = 0.5 * (m1 + m2) - gz["12"]
        p_z = 0.5 * (gz["13"] + gz["24"])
        pp_z = 0.5 * (gw0["13"] + gw0["24"])
        invA = L_z - alpha**2 / (4.0 * p_z) - beta**2 / (4.0 * (L_z - p_z))
        invB = L_z - alpha**2 / (4.0 * pp_z) + beta**2 / (4.0 * (pp_z - L_z))
        min_rand_invB_m_invA = min(min_rand_invB_m_invA, invB - invA)
        assert invB > invA > 0.0
        y0 = np.sqrt(vz * vw0)
        sC0 = (uz * (1.0 - vw0) + uw0 * (1.0 - vz)) / np.sqrt(uz * uw0)
        xi0 = 0.5 * (1.0 + y0 - 0.5 * sC0)
        eta0 = xi0 / y0
        phi0, _, _, _ = F3_wkb_unified(alpha, beta, xi0, eta0)
        E0 = phi0 + 0.5 * (ha + hb) * np.log(vw0 / vz) + (Ec_w0 - Ec_z)
        max_rand_E0 = max(max_rand_E0, abs(E0))
        E1t = (t_w + m1**2 - m4**2) / (2.0 * np.sqrt(t_w))
        E2t = (t_w + m2**2 - m3**2) / (2.0 * np.sqrt(t_w))
        p14 = np.sqrt((t_w - (m1 + m4)**2) * (t_w - (m1 - m4)**2)) / (2.0 * np.sqrt(t_w))
        p23 = np.sqrt((t_w - (m2 + m3)**2) * (t_w - (m2 - m3)**2)) / (2.0 * np.sqrt(t_w))
        s_plus = m1**2 + m2**2 - 2.0 * E1t * E2t + 2.0 * p14 * p23
        s_KC = brentq(lambda st: np.sqrt(get_kin_st(m1, m2, m3, m4, st, t_w)[0]) / (1.0 - np.sqrt(get_kin_st(m1, m2, m3, m4, st, t_w)[1]))
                      - np.sqrt(uz) / (1.0 + np.sqrt(vz)), s_plus + 1e-10, s_z)
        _, vw_kc, _, _, Ec_kc, _, _ = get_kin_st(m1, m2, m3, m4, s_KC, t_w)
        E_KC = 0.5 * (ha + hb) * np.log(vw_kc / vz) + (Ec_kc - Ec_z)
        max_rand_EKC = max(max_rand_EKC, E_KC)
        assert abs(E0) < 1e-11 and E_KC < 0.0
        n_rand_ok += 1
        if n_rand_ok == 200:
            break
    print(f"      200 random 4-unequal-mass tests: max |E_KB(s_z)| = {max_rand_E0:.2e}, "
          f"max E_KC = {max_rand_EKC:+.4e} (< 0), min(1/B - 1/A) = {min_rand_invB_m_invA:+.4e} (> 0)")

    # Extreme-mass-hierarchy, negative-(a,b), and L_w <= (alpha+beta)/2 edge-case stress tests
    edge_specs = [
        ("Hierarchy a=b>0 (1,20,20,1)", (1.0, 20.0, 20.0, 1.0), 0.35, 1.1, 2500.0),
        ("Hierarchy a=b<0 (20,1,1,20)", (20.0, 1.0, 1.0, 20.0), 0.35, 1.1, 2500.0),
        ("Hierarchy a=-b>0, Lw<(a+b)/2", (1.0, 5.0, 1.0, 5.0), 0.20, 1.2, 200.0),
        ("Hierarchy a=-b<0, Lw<(a+b)/2", (5.0, 1.0, 5.0, 1.0), 0.20, 1.2, 200.0),
        ("Hierarchy 4-mass (0.5,15,0.8,15.2)", (0.5, 15.0, 0.8, 15.2), 0.25, 0.9, 600.0),
    ]
    n_lw_below = 0
    max_edge_E0 = 0.0
    max_edge_EKC = -1e9
    min_edge_slope_diff = 1e9
    for elabel, (m1, m2, m3, m4), s_frac, phi_e, t_w in edge_specs:
        Mtot = m1 + m2 + m3 + m4
        ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
        alpha, beta = abs(ha - hb), abs(ha + hb)
        s_lo_e = max((m1 - m2)**2, (m3 - m4)**2)
        s_hi_e = min((m1 + m2)**2, (m3 + m4)**2)
        s_z = s_lo_e + s_frac * (s_hi_e - s_lo_e)
        c12 = (s_z - m1**2 - m2**2) / (2.0 * m1 * m2)
        k1 = np.array([m1, 0.0, 0.0])
        k2 = np.array([m2 * c12, m2 * np.sqrt(1.0 - c12**2), 0.0])
        Ptot = k1 + k2
        uhat = Ptot / np.linalg.norm(Ptot)
        vhat = np.array([-uhat[1], uhat[0], 0.0])
        what = np.array([0.0, 0.0, 1.0])
        c3 = -(s_z + m3**2 - m4**2) / (2.0 * m3 * np.sqrt(s_z))
        k3 = m3 * (c3 * uhat + np.sqrt(1.0 - c3**2) * (np.cos(phi_e) * vhat + np.sin(phi_e) * what))
        k4 = -Ptot - k3
        t_z = float(np.dot(k1 + k4, k1 + k4))
        assert t_w > max((m1 + m4)**2, (m2 + m3)**2)
        uz, vz, _, _, Ec_z, gz, _ = get_kin_st(m1, m2, m3, m4, s_z, t_z)
        E1t = (t_w + m1**2 - m4**2) / (2.0 * np.sqrt(t_w))
        E2t = (t_w + m2**2 - m3**2) / (2.0 * np.sqrt(t_w))
        p14 = np.sqrt((t_w - (m1 + m4)**2) * (t_w - (m1 - m4)**2)) / (2.0 * np.sqrt(t_w))
        p23 = np.sqrt((t_w - (m2 + m3)**2) * (t_w - (m2 - m3)**2)) / (2.0 * np.sqrt(t_w))
        s_plus = m1**2 + m2**2 - 2.0 * E1t * E2t + 2.0 * p14 * p23
        s_KC = brentq(lambda st: np.sqrt(get_kin_st(m1, m2, m3, m4, st, t_w)[0]) / (1.0 - np.sqrt(get_kin_st(m1, m2, m3, m4, st, t_w)[1]))
                      - np.sqrt(uz) / (1.0 + np.sqrt(vz)), s_plus + 1e-10, s_z, xtol=1e-13)
        _, vw_kc, _, _, Ec_kc, _, _ = get_kin_st(m1, m2, m3, m4, s_KC, t_w)
        E_KC = 0.5 * (ha + hb) * np.log(vw_kc / vz) + (Ec_kc - Ec_z)
        def tot_exp_e(sw):
            uw, vw, _, _, Ec_w, _, _ = get_kin_st(m1, m2, m3, m4, sw, t_w)
            y = np.sqrt(vz * vw)
            sC = (uz * (1.0 - vw) + uw * (1.0 - vz)) / np.sqrt(uz * uw)
            xi = 0.5 * (1.0 + y - 0.5 * sC)
            phi0, _, _, _ = F3_wkb_unified(alpha, beta, xi, xi / y)
            return phi0 + 0.5 * (ha + hb) * np.log(vw / vz) + (Ec_w - Ec_z)
        E0_e = tot_exp_e(s_z)
        max_edge_E0 = max(max_edge_E0, abs(E0_e))
        max_edge_EKC = max(max_edge_EKC, E_KC)
        # Check point near s_KC (explicitly exercising L_w <= (alpha+beta)/2 where applicable)
        s_near = s_KC + 0.05 * (s_z - s_KC)
        uw_n, vw_n, _, _, _, gw_n, _ = get_kin_st(m1, m2, m3, m4, s_near, t_w)
        Lw_n = 0.5 * (m1 + m2) - gw_n["12"]
        pw_n = 0.5 * (gw_n["13"] + gw_n["24"])
        Ls_n, _, pp_n = solve_L_star(alpha, beta, vz, vw_n, uz / uw_n)
        if Lw_n <= 0.5 * (alpha + beta):
            n_lw_below += 1
        assert Ls_n > Lw_n and pp_n > pw_n
        min_edge_slope_diff = min(min_edge_slope_diff, (pp_n - Ls_n) - vw_n * pp_n)
        assert (pp_n - Ls_n) - vw_n * pp_n > 0.0
        g12_n, g34_n = 0.5 * (m1 + m2) - Ls_n, 0.5 * (m3 + m4) - Ls_n
        dE_ana_n = ((pp_n - 0.5 * (ha - hb)) / gw_n["13"] + (pp_n + 0.5 * (ha - hb)) / gw_n["24"]
                    - g12_n / gw_n["12"] - g34_n / gw_n["34"]) / (2.0 * Mtot)
        h_n = 1e-5
        dE_num_n = (tot_exp_e(s_near + h_n) - tot_exp_e(s_near - h_n)) / (2.0 * h_n)
        assert abs(E0_e) < 1e-11 and E_KC < 0.0 and dE_ana_n > 0.0 and abs(dE_ana_n - dE_num_n) < 1e-5 * (1.0 + abs(dE_ana_n))
    assert n_lw_below >= 2
    print(f"      Extreme-hierarchy & Lw<=(a+b)/2 stress tests ({len(edge_specs)} cases, {n_lw_below} with Lw<=(a+b)/2): "
          f"max |E0| = {max_edge_E0:.2e}, max E_KC = {max_edge_EKC:+.4e} (< 0), min(q'_abs - Vw p') = {min_edge_slope_diff:+.4e} (> 0)")

    # --- 5C: Pairwise equal AA->BB (a = b = 0) ---
    mA_c, mB_c = 1.0, 1.5
    s_z_c, t_z_c = 2.5, 1.2
    _, _, z_c, zb_c, Ec_zc, _, _ = get_kin_st(mA_c, mA_c, mB_c, mB_c, s_z_c, t_z_c)
    rz_c, rzb_c = rho_standard(z_c), rho_standard(zb_c)
    t_w_c = 12.0
    _, _, w_c, wb_c, Ec_wc, _, _ = get_kin_st(mA_c, mA_c, mB_c, mB_c, s_z_c, t_w_c)
    wr_c, wbr_c = sorted([w_c.real, wb_c.real])
    rw_c, rwb_c = rho_standard(wr_c).real, rho_standard(wbr_c).real
    kc_locus_err = abs(rw_c - (rz_c * rzb_c).real * rwb_c)
    kc_exp_err = abs(Ec_wc - Ec_zc)
    print(f"  5C. Pairwise equal AA->BB (a=b=0, mA=1.0, mB=1.5): |rw - rz*rzb*rwb| at s_w=s_z = {kc_locus_err:.3e}, |Ec_w - Ec_z| = {kc_exp_err:.3e}")
    assert kc_locus_err < 1e-14 and kc_exp_err < 1e-14
    print("  [PASS] Suite 5 passed.\n")


# =============================================================================
# Suite 6: Theorem 4 — 4-Unequal-Mass Partial-Wave Conjecture (d=2 t-Exchange)
# =============================================================================

def hyp2f1_dec(A, B, C, w, prec=220, tol_exp=-150):
    getcontext().prec = prec
    A, B, C, w = Decimal(str(A)), Decimal(str(B)), Decimal(str(C)), Decimal(str(w))
    term = Decimal(1)
    s = term
    tol = Decimal(10) ** tol_exp
    n = 0
    while True:
        term = term * (A + n) * (B + n) * w / ((C + n) * (n + 1))
        s += term
        n += 1
        if n > 5 and abs(term) < tol * (abs(s) + Decimal('1e-160')):
            break
        if n > 4000:
            break
    return s


def log_2f1_euler_pos(A, B, C, z):
    qa = (C - A) * z
    qb = -(C + (B - A) * z)
    qc = B
    t_s = (-qb - np.sqrt(qb**2 - 4.0 * qa * qc)) / (2.0 * qa)
    F0 = (B - 1.0) * np.log(t_s) + (C - B - 1.0) * np.log(1.0 - t_s) - A * np.log(1.0 - z * t_s)
    fpp = -(B - 1.0) / t_s**2 - (C - B - 1.0) / (1.0 - t_s)**2 + A * z**2 / (1.0 - z * t_s)**2
    sig = 1.0 / np.sqrt(abs(fpp))
    lo = max(1e-14, t_s - 12.0 * sig)
    hi = min(1.0 - 1e-14, t_s + 12.0 * sig)
    xs, ws = np.polynomial.legendre.leggauss(64)
    ts = 0.5 * (hi - lo) * xs + 0.5 * (hi + lo)
    wts = 0.5 * (hi - lo) * ws
    lf = (B - 1.0) * np.log(ts) + (C - B - 1.0) * np.log(1.0 - ts) - A * np.log(1.0 - z * ts) - F0
    return gammaln(C) - gammaln(B) - gammaln(C - B) + F0 + np.log(np.sum(wts * np.exp(lf)))


def suite_6_exchange_partial_waves():
    print("=" * 76)
    print("SUITE 6: Theorem 4 — 4-Unequal-Mass Partial-Wave Conjecture (d=2 t-Exchange)")
    print("=" * 76)
    m1, m2, m3, m4 = 1.0, 1.3, 1.15, 1.45
    s_val, mu_exch = 2.5, 3.3
    lam12 = (s_val - (m1 + m2)**2) * (s_val - (m1 - m2)**2)
    lam34 = (s_val - (m3 + m4)**2) * (s_val - (m3 - m4)**2)
    E1 = (s_val + m1**2 - m2**2) / (2.0 * np.sqrt(s_val))
    E4 = (s_val + m4**2 - m3**2) / (2.0 * np.sqrt(s_val))
    t0 = m1**2 + m4**2 - 2.0 * E1 * E4
    dt = np.sqrt(abs(lam12 * lam34)) / (2.0 * s_val)
    u_m_s = m1**2 + m2**2 + m3**2 + m4**2 - s_val - mu_exch**2
    u_s = ((s_val - (m1 + m2)**2) * (s_val - (m3 + m4)**2)) / ((u_m_s - (m1 + m3)**2) * (u_m_s - (m2 + m4)**2))
    v_s = ((mu_exch**2 - (m2 + m3)**2) * (mu_exch**2 - (m1 + m4)**2)) / ((u_m_s - (m1 + m3)**2) * (u_m_s - (m2 + m4)**2))
    Sz_s = 1.0 + u_s - v_s
    w_sad1 = 0.5 * (Sz_s - np.sqrt(Sz_s**2 - 4.0 * u_s))
    w_sad2 = 0.5 * (Sz_s + np.sqrt(Sz_s**2 - 4.0 * u_s))

    targets = {}
    for ell in [0, 1, 2, 3]:
        pref_cheb = 1.0 / np.pi if ell == 0 else 2.0 / np.pi
        val, _ = quad(lambda th: (1.0 / (mu_exch**2 - (t0 + dt * np.cos(th)))) * np.cos(ell * th), 0.0, np.pi)
        targets[ell] = pref_cheb * val
    print(f"  Masses (1.0, 1.3, 1.15, 1.45), m_ex={mu_exch}, s={s_val}; saddles w_1*={w_sad1:.6f}, w_2*={w_sad2:.6f}")
    print("  Flat-space n_ell^(2) f_ell(s):", {k: f"{v:.8f}" for k, v in targets.items()})

    gl_x, gl_w = np.polynomial.legendre.leggauss(36)
    results = {}
    for R in [20.13, 40.13, 80.13, 160.13]:
        D1, D2, D3, D4 = m1 * R, m2 * R, m3 * R, m4 * R
        a, b = (D2 - D1) / 2.0, (D3 - D4) / 2.0
        a_t, b_t = (D4 - D1) / 2.0, (D3 - D2) / 2.0
        Dh = mu_exch * R
        Delta = 1.0 + R * np.sqrt(s_val)
        p_exp = (D3 + D4) / 2.0

        log_At_sin = (
            np.log(R**2 / (2.0 * (Dh - 1.0)))
            + np.log((Dh - 1.0) * R / (64.0 * np.pi**3))
            - gammaln(D1) - gammaln(D4) - gammaln(D2) - gammaln(D3) - 2.0 * gammaln(Dh)
            + gammaln((D1 + D4 + Dh - 2.0) / 2.0) + gammaln((D2 + D3 + Dh - 2.0) / 2.0)
            + gammaln((Dh + D1 - D4) / 2.0) + gammaln((Dh + D4 - D1) / 2.0)
            + gammaln((Dh + D2 - D3) / 2.0) + gammaln((Dh + D3 - D2) / 2.0)
            + 2.0 * np.log(np.pi) - gammaln(1.0 + (Dh - D1 - D4) / 2.0) - gammaln(1.0 + (Dh - D2 - D3) / 2.0)
        )
        log_cc_s = (
            np.log((Delta - 1.0) * R / (64.0 * np.pi**3))
            - gammaln(D1) - gammaln(D2) - gammaln(D3) - gammaln(D4) - 2.0 * gammaln(Delta)
            + gammaln((D1 + D2 + Delta - 2.0) / 2.0) + gammaln((D3 + D4 + Delta - 2.0) / 2.0)
            + gammaln((Delta + D1 - D2) / 2.0) + gammaln((Delta + D2 - D1) / 2.0)
            + gammaln((Delta + D3 - D4) / 2.0) + gammaln((Delta + D4 - D3) / 2.0)
            + gammaln((D1 + D2 - Delta) / 2.0) + gammaln((D3 + D4 - Delta) / 2.0)
        )

        hw1 = min(w_sad1 * 0.90, 5.5 / np.sqrt(R))
        w1_pts, w1_wts = w_sad1 + hw1 * gl_x, hw1 * gl_w
        hw2 = min((1.0 - w_sad2) * 0.90, 4.5 / np.sqrt(R))
        w2_pts, w2_wts = w_sad2 + hw2 * gl_x, hw2 * gl_w
        lyt_1 = np.array([log_2f1_euler_pos(Dh / 2.0 + a_t, Dh / 2.0 + b_t, Dh, 1.0 - w) for w in w1_pts])
        lyt_2 = np.array([log_2f1_euler_pos(Dh / 2.0 + a_t, Dh / 2.0 + b_t, Dh, 1.0 - w) for w in w2_pts])

        prec = 140 if R < 100 else 220
        tol_e = -90 if R < 100 else -150
        row = {}
        parts = []
        for ell in [0, 1, 2, 3]:
            h_s = (Delta - ell) / 2.0
            hb_s = (Delta + ell) / 2.0
            beta = Delta + ell
            log_kap = (
                gammaln(beta / 2.0 - a) + gammaln(beta / 2.0 + a)
                + gammaln(beta / 2.0 - b) + gammaln(beta / 2.0 + b)
                - np.log(2.0 * np.pi**2) - gammaln(beta - 1.0) - gammaln(beta)
            )
            f1_vals = [hyp2f1_dec(1.0 - h_s + a, 1.0 - h_s + b, 2.0 - 2.0 * h_s, w, prec=prec, tol_exp=tol_e) for w in w1_pts]
            s1_arr = np.array([1.0 if v >= 0 else -1.0 for v in f1_vals])
            l1_arr = np.array([float(abs(v).ln()) for v in f1_vals])
            lv1 = (p_exp - 2.0 + 1.0 - h_s) * np.log(w1_pts) + (Dh / 2.0 - (D1 + D4) / 2.0) * np.log(1.0 - w1_pts) + l1_arr + lyt_1
            m1_max = np.max(lv1)
            I1 = np.sum(w1_wts * s1_arr * np.exp(lv1 - m1_max))
            lI1 = m1_max + np.log(abs(I1))
            sgn1 = np.sign(I1)

            l2_arr = np.array([log_2f1_euler_pos(hb_s + a, hb_s + b, 2.0 * hb_s, w) for w in w2_pts])
            lv2 = (p_exp - 2.0 + hb_s) * np.log(w2_pts) + (Dh / 2.0 - (D1 + D4) / 2.0) * np.log(1.0 - w2_pts) + l2_arr + lyt_2
            m2_max = np.max(lv2)
            I2 = np.sum(w2_wts * np.exp(lv2 - m2_max))
            lI2 = m2_max + np.log(I2)

            norm_blk = 1.0 if ell == 0 else 2.0
            val = norm_blk * sgn1 * np.exp(log_kap + log_At_sin + lI1 + lI2 - log_cc_s)
            row[ell] = val / targets[ell]
            parts.append(f"ell={ell}: {row[ell]:.6f}")
        results[R] = row
        print(f"  R={R:6.2f} | CFT / flat-space -> " + " | ".join(parts))

    for ell in [0, 1, 2, 3]:
        assert abs(results[160.13][ell] - 1.0) < 0.02
    for ell in [1, 2, 3]:
        e40 = abs(results[40.13][ell] - 1.0)
        e80 = abs(results[80.13][ell] - 1.0)
        e160 = abs(results[160.13][ell] - 1.0)
        assert e160 < 0.55 * e80 and e80 < 0.45 * e40
    print("  [PASS] Suite 6 passed.\n")


# =============================================================================
# Suite 7: Theorem 5 — Elastic AB->AB Dispersion Positivity & KSW Boundary
# =============================================================================

def suite_7_dispersion_and_ksw():
    print("=" * 76)
    print("SUITE 7: Theorem 5 — Elastic AB->AB Dispersion Positivity & KSW Gap Boundary")
    print("=" * 76)
    for mA, mB in [(1.0, 1.0), (1.0, 1.7), (1.0, 3.5)]:
        mu_crit = np.sqrt(mA**2 + mB**2)
        M = mA + mB
        t_crit = 4.0 * mA**2 * mB**2 / (mA**2 + mB**2)

        m_int_c = mu_crit / 2.0
        y1_c = (2.0 * m_int_c**2 - mA**2) / (2.0 * m_int_c**2)
        y2_c = (2.0 * m_int_c**2 - mB**2) / (2.0 * m_int_c**2)
        assert abs(y1_c + y2_c) < 1e-14

        m_int_b = 0.5 * (0.5 * max(mA, mB) + m_int_c)
        y1_b = (2.0 * m_int_b**2 - mA**2) / (2.0 * m_int_b**2)
        y2_b = (2.0 * m_int_b**2 - mB**2) / (2.0 * m_int_b**2)
        assert y1_b + y2_b < 0.0 and abs(y1_b) < 1.0 and abs(y2_b) < 1.0
        y3_b = y1_b * y2_b - np.sqrt((1.0 - y1_b**2) * (1.0 - y2_b**2))
        s_anom = 2.0 * m_int_b**2 * (1.0 - y3_b)
        assert s_anom < (2.0 * m_int_b)**2

        mu_sub = 0.5 * (mu_crit + M)
        assert 2.0 * mu_sub**2 - 2.0 * (mA**2 + mB**2) > 0.0
        for ell in [0, 1, 2, 3]:
            assert abs(P_d(ell, 3, 1.0).real - 1.0) < 1e-14

        assert 2.0 * min(mA, mB)**2 <= t_crit < 4.0 * min(mA, mB)**2 + 1e-14
        for mu_c in [M * 1.05, M * 2.5]:
            lam_c = (mu_c**2 - (mA + mB)**2) * (mu_c**2 - (mA - mB)**2)
            eta_c = 1.0 + 2.0 * mu_c**2 * t_crit / lam_c
            assert eta_c > 1.0
            for ell in [0, 1, 2, 3]:
                assert P_d(ell, 3, eta_c).real >= 1.0

        lam_s = (mu_sub**2 - (mA + mB)**2) * (mu_sub**2 - (mA - mB)**2)
        eta_s = 1.0 + 2.0 * mu_sub**2 * t_crit / lam_s
        p_sub = [P_d(ell, 3, eta_s).real for ell in [0, 1, 2, 3]]
        assert eta_s < -1.0 and p_sub[0] >= 1.0 and p_sub[2] >= 1.0 and p_sub[1] <= -1.0 and p_sub[3] <= -1.0
        print(f"  mA={mA:.1f}, mB={mB:.1f}: mu_crit={mu_crit:.4f}, t_crit={t_crit:.4f}, "
              f"y1+y2={y1_c+y2_c:+.1e}, subthreshold P_[0..3](eta={eta_s:.3f})={[round(float(x), 3) for x in p_sub]}")
    print("  [PASS] Suite 7 passed.\n")


def main():
    t_start = time.time()
    suite_1_mandelstam_geometry()
    suite_2_conformal_blocks()
    suite_3_contact_and_saddles()
    suite_4_unitarity()
    suite_5_cms_dispersion()
    suite_6_exchange_partial_waves()
    suite_7_dispersion_and_ksw()
    elapsed = time.time() - t_start
    print("=" * 76)
    print(f"ALL 7 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.2f}s.")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    sys.exit(main())
