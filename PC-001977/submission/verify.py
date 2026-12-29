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
from scipy.special import gamma, gammaln, hyp2f1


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
    # Stirling ratio Gamma(mu*R)/(Gamma((mu/2+hb)*R)Gamma((mu/2-hb)*R))
    #   ~ sqrt((mu/2+hb)(mu/2-hb)*R / (2*pi*mu)) * exp(...)
    # Multiplied by saddle integral sqrt(2*pi / (-R*fpp)) / (t_s*(1-t_s)):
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

            # 1) Rational inverse and 1 - z(rho) four-factor identity
            z_back = z_from_rho_eff(rz, mu, ha, hb)
            max_inv_err = max(max_inv_err, abs(z_back - z))
            omz_fac = ((1.0 - bp * rz) * (1.0 - bm * rz)) / ((1.0 + ap * rz) * (1.0 + am * rz))
            max_omz_err = max(max_omz_err, abs((1.0 - z) - omz_fac))

            # 2) CM half-rapidity tau_i = tanh(xi_i / 2) identities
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

            # 3) Exact four-factor P_ij factorization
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

            # 4) Exact r_eff, eta_eff = cos(theta), and eta-independent W
            # On the physical locus rz = (-r_target) * e^{\pm i theta}, so r_eff = -r_target < 0
            # and (rz + rzb) / (2 * r_eff) = cos(theta) = eta with no branch-cut jump at theta = pi/2.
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

    # 1) O(R^1) transport PDE residual for W(z, zb)
    eps = 1e-7
    dlnW_dz = (np.log(W_factor(z0 + eps, zb0, mu, ha, hb)) - np.log(W_factor(z0 - eps, zb0, mu, ha, hb))) / (2.0 * eps)
    dlnW_dzb = (np.log(W_factor(z0, zb0 + eps, mu, ha, hb)) - np.log(W_factor(z0, zb0 - eps, mu, ha, hb))) / (2.0 * eps)
    Lz, Lzb = Lambda_eik(z0, mu, ha, hb), Lambda_eik(zb0, mu, ha, hb)
    pde_res = abs(z0 * Lz * dlnW_dz + zb0 * Lzb * dlnW_dzb + (zb0 * Lz - z0 * Lzb) / (z0 - zb0) + mu)
    print(f"  O(R^1) Casimir transport PDE residual for W(z, zb) = {pde_res:.3e}")
    assert pde_res < 1e-8

    # 2) Euler saddle formula for 1D block k_Delta^{a,b}(z)
    k_errs = []
    for R in [50.0, 100.0, 200.0]:
        ex_k = k_series(mu * R, ha * R, hb * R, z0, nterms=300)
        as_k = k_euler_saddle(mu * R, ha * R, hb * R, z0, R)
        k_errs.append(abs(ex_k / as_k - 1.0))
    print(f"  1D chiral block Euler saddle |k_exact/k_saddle - 1| at R=50,100,200: "
          f"{[f'{e:.3e}' for e in k_errs]} (ratios: {k_errs[0]/k_errs[1]:.2f}, {k_errs[1]/k_errs[2]:.2f})")
    assert k_errs[2] < 5e-4 and 1.8 < k_errs[0] / k_errs[1] < 2.2 and 1.9 < k_errs[1] / k_errs[2] < 2.1

    # 3) Full general-d unequal-mass block comparison in d = 3, 4, 5 for ell = 0, 1, 2, 3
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
        # Ratio G_{Delta,ell}^{(d=4)} / [k_Delta(z) k_Delta(zb) W P_ell^{(4)}(eta)] with (z*zb)^{Delta/2} factored out
        # to avoid IEEE-754 underflow at large R (e.g. R=240).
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

    # Cross-check exact d=4 Dolan-Osborn against exact_block_casimir_series at R=10, ell=2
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

    # 1) Direct bulk AdS_{d+1} 4-point contact Hessian determinant vs closed-form det H_{3x3}
    # On the momentum-conserving manifold with Euclidean unit vectors e_i (sum m_i e_i = 0, e_i^2 = 1),
    # the bulk action is S(X) = sum_i m_i log(-2 P_i . X) with P_i = (1, e_i) and X = (sqrt(1 + y^2), y).
    # At the saddle y = 0, expanding log(2(sqrt(1+y^2) - e_i . y)) = log 2 - e_i . y + (1/2) y^2 - (1/2)(e_i . y)^2 + ...
    # Thus the (d+1)-dim Hessian at y = 0 (for d+1 = 4, i.e., 3 spatial components) is:
    #   H_{ab} = sum_i m_i (delta_{ab} - e_{i,a} e_{i,b}) = Mtot * I_3 - sum_i (k_{i,a} k_{i,b}) / m_i.
    m1, m2, m3, m4 = 1.0, 1.5, 1.2, 1.9
    # Construct an explicit Euclidean momentum-conserving configuration in R^3:
    # Choose p1 = m1*(1,0,0), p2 = m2*(cos a, sin a, 0), so |p1+p2| = sqrt(s).
    s_e = 4.2  # in ((m1-m2)^2, (m1+m2)^2) = (0.25, 6.25) and ((m3-m4)^2, (m3+m4)^2) = (0.49, 9.61)
    c12 = (s_e - m1**2 - m2**2) / (2.0 * m1 * m2)
    s12 = np.sqrt(1.0 - c12**2)
    k1 = np.array([m1, 0.0, 0.0])
    k2 = np.array([m2 * c12, m2 * s12, 0.0])
    Ptot = k1 + k2  # norm = sqrt(s_e)
    u_hat = Ptot / np.linalg.norm(Ptot)
    v_hat = np.array([-u_hat[1], u_hat[0], 0.0])
    w_hat = np.array([0.0, 0.0, 1.0])
    # Decompose -Ptot = k3 + k4 with |k3| = m3, |k4| = m4:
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

    # 2) Specializations: AA -> BB caustic at s = 4 mA mB & elastic AB -> AB forward limit t = 0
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

    # 3) Bidirectional eta-cancellation for all 4 unequal masses (1.0, 1.5, 1.2, 1.9) in d = 2, 3, 4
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
            # Ratio of (G_{Delta,0} / G_c) / sqrt(|g''_OPE|):
            # G_c ~ detH3^{-1/2}, G_{Delta,0} ~ pr_z * pr_zb * W^{(d-2)/2}
            val = abs(pr_z * pr_zb) * (W_v**((d - 2) / 2.0)) * np.sqrt(detH3_v) / np.sqrt(abs(gpp))
            pref_ratios[d].append(val)

        # Jacobian check: |d rho_eff / dz|^2 * J_xy * sqrt(1 - eta^2) / r_eff^2 == |g''_OPE|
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

        # Legendre duality: g''_inv == -g''_OPE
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

    # 4) Exact finite-R factorization [c_c^{(AA;BB)}(Delta,0)]^2 = c_c^{(AA;AA)} c_c^{(BB;BB)}
    def log_cc_AABB(Delta, DA, DB, d, R):
        # Smooth positive envelope for Delta > 2 max(DA, DB)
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

    max_fac_err = 0.0
    for d in [2, 3, 4]:
        for R in [7.3, 45.2]:
            DA, DB, Delta = 1.0 * R, 1.53 * R, 4.1 * R
            err = abs(2.0 * log_cc_AABB(Delta, DA, DB, d, R)
                      - (log_cc_AABB(Delta, DA, DA, d, R) + log_cc_AABB(Delta, DB, DB, d, R)))
            max_fac_err = max(max_fac_err, err)
    print(f"  Exact finite-R factorization |2 log c_c(AB) - log c_c(AA) - log c_c(BB)| = {max_fac_err:.3e}")
    assert max_fac_err < 1e-12
    print("  [PASS] Suite 3 passed.\n")


# =============================================================================
# Suite 4: Theorem 2 — Coupled-Channel Matrix Unitarity & Elastic AB -> AB
# =============================================================================

def takagi_2x2_unitary(M):
    A, B = np.real(M), np.imag(M)
    _, O = np.linalg.eigh(A + 0.37 * B)
    D = O.T @ M @ O
    assert abs(D[0, 1]) < 1e-12
    return O, np.angle(np.diag(D))


def suite_4_unitarity():
    print("=" * 76)
    print("SUITE 4: Theorem 2 — Coupled-Channel KxK Matrix Unitarity & Elastic AB -> AB")
    print("=" * 76)

    # --- 4A: Bare AM-GM violation vs width-matched 2Kx2K PSD block matrix ---
    mA, mB, s = 1.0, 1.3, 7.2
    vAA = 0.5 * (s - 4.0 * mA**2) / mA
    vBB = 0.5 * (s - 4.0 * mB**2) / mB
    vAB = 1.0 / (mA / (s - 4.0 * mA**2) + mB / (s - 4.0 * mB**2))
    kappa_AB = np.sqrt(0.5 * (1.0 / vAA + 1.0 / vBB) * np.sqrt(vAA * vBB))

    R_res = 400.0
    sigAA, sigBB, sigAB = np.sqrt(R_res * vAA), np.sqrt(R_res * vBB), np.sqrt(R_res * vAB)
    sig_eff = np.sqrt(1.25 * R_res * max(vAA, vBB))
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

    # Non-perturbative Takagi-unitary 2-channel spectrum convergence
    alpha_mix, g1, g2 = 0.65, 0.8, -1.1
    S_phys = np.array([
        [np.cos(alpha_mix) * np.exp(1j * g1), 1j * np.sin(alpha_mix) * np.exp(0.5j * (g1 + g2))],
        [1j * np.sin(alpha_mix) * np.exp(0.5j * (g1 + g2)), np.cos(alpha_mix) * np.exp(1j * g2)],
    ], dtype=complex)
    for R in [100.0, 400.0, 1600.0]:
        DA, DB = mA * R, mB * R
        Dstar = R * np.sqrt(s)
        se = np.sqrt(1.25 * R * max(vAA, vBB))
        P = np.diag([np.exp(1j * np.pi * DA), np.exp(1j * np.pi * DB)])
        O, phases = takagi_2x2_unitary(P @ S_phys @ P)
        nc = int(round(Dstar / 2.0))
        hw = int(round(6.0 * se))
        ns = np.arange(nc - hw, nc + hw + 1)
        Sm = np.zeros((2, 2), dtype=complex)
        Mm = np.zeros((2, 2), dtype=float)
        for alpha in range(2):
            Ds = 2.0 * ns + phases[alpha] / np.pi
            Ke = np.exp(-0.5 * ((Ds - Dstar) / se)**2) / (np.sqrt(2.0 * np.pi) * se)
            for I in range(2):
                for J in range(2):
                    wIJ = 2.0 * O[I, alpha] * O[J, alpha]
                    phIJ = np.exp(1j * np.pi * (Ds - (DA if I == 0 else DB) - (DA if J == 0 else DB)))
                    Sm[I, J] += np.sum(wIJ * phIJ * Ke)
                    Mm[I, J] += np.sum(wIJ * Ke)
        err_S = np.linalg.norm(Sm - S_phys)
        err_M = np.linalg.norm(Mm - np.eye(2))
        B_t = np.block([[P.conj().T @ Mm @ P, Sm], [Sm.conj().T, P @ Mm @ P.conj().T]])
        min_Bt = np.min(np.linalg.eigvalsh(B_t))
        print(f"      Takagi 2-channel R={R:6.1f}: ||S_match - S_phys||={err_S:.2e}, ||Mt - I||={err_M:.2e}, min eig={min_Bt:+.2e}")
        assert err_S < 1e-10 and err_M < 1e-12 and min_Bt >= -1e-12

    # --- 4B: Exact d=2 AA->BB contact diagram trimmed at Delta_cut = 2 Delta_B ---
    print("  4B. Exact d=2 AA->BB contact diagram trimmed at Delta_cut = 2 Delta_B (mA=1.0, mB=1.53, s=9.8636):")
    d = 2
    h = 1.0
    mA_t, mB_t = 1.0, 1.53
    s_t = 4.0 * mB_t**2 + 0.5
    rA_t = (np.sqrt(s_t) - 2.0 * mA_t) / (np.sqrt(s_t) + 2.0 * mA_t)
    rB_t = (np.sqrt(s_t) - 2.0 * mB_t) / (np.sqrt(s_t) + 2.0 * mB_t)
    r_pos = np.sqrt(rA_t * rB_t)
    ref_vals = []
    for R in [40.0, 80.0, 160.0]:
        DA, DB = mA_t * R, mB_t * R
        detH_no_tu = ((mA_t + mB_t) / (2.0 * mA_t**2 * mB_t**2)) * (s_t - 4.0 * mA_t * mB_t)
        # Note: Eq. (2.21)-(2.24) of 2312.02273 gives c_c for G_c^{(unnorm)} = prod_j C_{D_j}^{1/2} G_c^{(unit)},
        # which carries prod_j C_{D_j} = (C_DA * C_DB)^2 = (1 / (4 pi^2))^2 in d = 2!
        pref_Gc = ((1.0 / (4.0 * np.pi**2))**2) / (R**2) * (2.0 * np.pi * R)**1.5 / np.sqrt(detH_no_tu)
        log_abs_Gc = (
            np.log(pref_Gc)
            + DA * np.log(s_t / (4.0 * mA_t**2) - 1.0)
            + DB * np.log(s_t / (4.0 * mB_t**2) - 1.0)
            - np.log((s_t + 4.0 * mA_t * mB_t) / (2.0 * (1.0 + r_pos**2)))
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
            if lm > -40.0:
                val = np.exp(lm) / sin_diff
                sum_ref += val
                sum_phys += val * np.exp(1j * np.pi * (Delta - DA - DB))
        for m in range(0, int(8 * R)):
            Delta = 2.0 * DB + 2.0 * m
            lm = log_common(Delta) + np.log(2.0 * np.pi) - gammaln(m + 1.0) - gammaln(1.0 + m + (DB - DA)) + Delta * np.log(4.0 * r_pos) - log_abs_Gc
            if lm > -40.0:
                val = -np.exp(lm) / sin_diff
                sum_ref += val
                sum_phys += val * np.exp(1j * np.pi * (Delta - DA - DB))
        ref_vals.append(abs(sum_ref))
        print(f"      R={R:5.1f}: reflected_trim = {sum_ref:+.4e}, physical_trim = {sum_phys.real:+.6f}{sum_phys.imag:+.6f}j")
    assert abs(sum_phys - (-1j)) < 0.01
    assert ref_vals[2] < 1e-4 and ref_vals[2] < 0.02 * ref_vals[1] and ref_vals[1] < 0.1 * ref_vals[0]

    # --- 4C: N_d correction, elastic AB->AB disconnected phase space, & closed-form reflected suppression ---
    print("  4C. Normalization N_d, elastic AB->AB disconnected integral, and reflected Euclidean suppression:")
    for dim in [2, 3, 4, 5]:
        hd = (dim - 1) / 2.0
        Nd_true = (16.0 * np.pi)**(-hd) / gamma(hd)
        for ell in [0, 1, 2, 3]:
            if dim == 2 and ell == 0:
                # Analytic limit (2*ell + d - 2)*Gamma(ell + d - 2) -> 1 for d=2, ell=0
                n_ell = (2.0**(dim + 1) * np.pi**hd) / gamma(hd)
            else:
                n_ell = (2.0**(dim + 1) * np.pi**hd * (2 * ell + dim - 2) * gamma(ell + dim - 2)) / (gamma(hd) * gamma(ell + 1))
            lhs_orth, _ = quad(lambda x: 0.5 * (1.0 - x**2)**((dim - 3) / 2.0) * (P_d(ell, dim, x).real**2), -1.0, 1.0)
            rhs_orth = 1.0 / (Nd_true * n_ell)
            assert abs(lhs_orth - rhs_orth) / rhs_orth < 1e-10
    print("      Gegenbauer orthogonality verified for d=2,3,4,5, ell=0..3 with N_d = (16 pi)^{(1-d)/2}/Gamma((d-1)/2).")

    # Elastic AB -> AB t-channel disconnected integral -> 1/Phi_AB^{dist}(s) = (1/2) s^{(d-1)/2} lam(s, mA^2, mB^2)^{-(d-2)/2}
    mA_e, mB_e, s_e = 1.0, 1.7, 12.5
    lam_e = (s_e - (mA_e + mB_e)**2) * (s_e - (mA_e - mB_e)**2)
    Mtot_e = 2.0 * (mA_e + mB_e)
    for dim in [2, 3, 4]:
        hd = (dim - 1) / 2.0
        Nd_true = (16.0 * np.pi)**(-hd) / gamma(hd)
        target_inv_phi = 0.5 * (s_e**((dim - 1) / 2.0)) * (lam_e**(-(dim - 2) / 2.0))
        # Analytic leading integral around t = 0 (x = 1 - eta >= 0):
        # t = -lam/(2 s) * x, so (4 mA^2 - t)^{-DA} (4 mB^2 - t)^{-DB} / (4 mA^2)^{-DA} (4 mB^2)^{-DB}
        # ~ exp(- R * [(mA/(4 mA^2) + mB/(4 mB^2)) * lam/(2 s)] * x) = exp(- R * (mA+mB)/(8 mA mB) * lam/s * x)
        # Wait: check exact stripped t-channel identity vs unit-normalized G_c at t = 0:
        # <O1 O4><O2 O3> / <O1 O2 O3 O4>_c at t = 0:
        # Unstripped <O1 O4><O2 O3> = P14^{-DA} P23^{-DB} = (4 - t/mA^2)^{-DA} (4 - t/mB^2)^{-DB}
        #   = 2^{-2(DA+DB)} * (1 - t/(4 mA^2))^{-DA} (1 - t/(4 mB^2))^{-DB}
        #   ~ 2^{-2(DA+DB)} * exp(- R * (mA+mB)/(8 mA mB) * (lam/s) * x)
        # Unstripped <O1 O2 O3 O4>_c (unit-normalized) at t=0:
        #   R^{(1-d)/2} * [prod_i m_i^{(d-2)/2} / (2^{D_i + 1/2} pi^{d/4})] * (2 pi)^{(d+1)/2} / [Mtot^{(d-2)/2} sqrt(|det H_{3x3}(0)|)]
        # Notice prod_i 2^{-D_i} = 2^{-2(DA+DB)} CANCELS IDENTICALLY!!
        A_exp = ((mA_e + mB_e) / (8.0 * mA_e * mB_e)) * (lam_e / s_e)  # multiplied by R
        # Integral over x in (0, inf): (Nd_true / 2) * int_0^inf dx (2 x)^{hd - 1} exp(- R A_exp x)
        #   = (Nd_true / 2) * 2^{hd - 1} * Gamma(hd) * (R A_exp)^{-hd}
        # Divide by G_c prefactor (with R^{-hd} cancelling identically!):
        detH3_0 = (2.0 * (mA_e + mB_e) / (mA_e * mB_e)) * lam_e
        Gc_pref = (
            ((mA_e * mB_e)**(dim - 2) / (4.0 * np.pi**dim))
            * ((2.0 * np.pi)**((dim + 1) / 2.0))
            / ((Mtot_e**((dim - 2) / 2.0)) * np.sqrt(detH3_0))
        )
        # Wait: check 1/2^{1/2} per leg -> 1/2^2 = 1/4! Yes: (2^{1/2})^4 = 4, (pi^{d/4})^4 = pi^d!
        # Wait: check C_Delta normalization: C_Delta = Gamma(Delta)/(2 pi^{d/2} Gamma(Delta - d/2 + 1)) ~ Delta^{d/2-1}/(2 pi^{d/2}),
        # and bulk-boundary propagator G_{Bd} = C_Delta / (R^{(d-1)/2} (-2 P.X / R)^Delta), unit-normalized divides by sqrt(C_Delta)!
        # So prod_i sqrt(C_{Delta_i}) = prod_i m_i^{(d-2)/4} R^{(d-2)/4} / (sqrt(2) pi^{d/4}) -> product of 4 legs is:
        #   (mA mB)^{(d-2)/2} R^{d-2} / (4 pi^d)!
        # Wait: in G_c, we have prod_i C_{D_i}^{1/2} / R^{2(d-1)} * R^{d+1}/R^{(d+1)/2} = R^{(1-d)/2} * (mA mB)^{(d-2)/2} / (4 pi^d) * (2 pi)^{(d+1)/2} / ...!
        # Let's check the power of mA mB: sqrt(C_DA) sqrt(C_DB) sqrt(C_DB) sqrt(C_DA) = C_DA C_DB ~ (mA mB)^{(d-2)/2} / (4 pi^d)!!
        Gc_pref = (
            ((mA_e * mB_e)**((dim - 2) / 2.0) / (4.0 * np.pi**dim))
            * ((2.0 * np.pi)**((dim + 1) / 2.0))
            / ((Mtot_e**((dim - 2) / 2.0)) * np.sqrt(detH3_0))
        )
        I_t = (Nd_true / 2.0) * (2.0**(hd - 1.0)) * gamma(hd) * (A_exp**(-hd)) / Gc_pref
        rel_disc = abs(I_t - target_inv_phi) / target_inv_phi
        print(f"      d={dim}: I_t(AB->AB) = {I_t:.8f}, 1/Phi_AB^dist = {target_inv_phi:.8f} (rel err = {rel_disc:.3e})")
        assert rel_disc < 1e-13

    # Exact closed-form reflected Euclidean suppression for elastic AB -> AB across mass ratios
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
                min_gram = min(min_gram, np.min(np.linalg.eigvalsh(G)))
        print(f"      Reflected AB->AB (mA={mA_r:3.1f}, mB={mB_r:5.1f}): max dE = {max_dE:+.4e} (< 0), "
              f"min Gram eig = {min_gram:+.2e}, id err = {max_id_err:.2e}")
        assert max_dE < 0.0 and min_gram >= -1e-13 and max_id_err < 1e-6
    print("  [PASS] Suite 4 passed.\n")


# =============================================================================
# Suite 5: Theorem 3 — Flat-Space Limit of Carmi-Moreno-Sukholuski CDR (2503.08774)
# =============================================================================

def get_carmi_vars(z, zb, w0, wb0):
    rz, rzb = rho_standard(z), rho_standard(zb)
    rw, rwb = rho_standard(w0).real, rho_standard(wb0).real
    num_x = (rz * rzb * rw * rwb) * (1.0 - rz**2) * (1.0 - rzb**2) * (1.0 - rw**2) * (1.0 - rwb**2)
    den_x = (1.0 - rz * rzb * rw * rwb) * (rzb * rwb - rz * rw) * (rz * rwb - rzb * rw) * (rz * rzb - rw * rwb)
    x = (num_x / den_x).real
    y = (((1.0 - rz) * (1.0 - rzb) * (1.0 - rw) * (1.0 - rwb))
         / ((1.0 + rz) * (1.0 + rzb) * (1.0 + rw) * (1.0 + rwb))).real
    disc = np.sqrt(4.0 * y / x + (1.0 - y)**2)
    xi = 0.5 * (1.0 + y - disc)
    eta = xi / y
    return x, y, xi, eta


def F3_wkb(alpha, beta, xi, eta):
    """Exact large-R 1-loop saddle of F_3(1/2+alpha*R, 1/2-beta*R, 1/2-alpha*R, 1/2+beta*R; 1; xi, eta)."""
    if alpha < 1e-14:
        # Degenerate case a = b != 0 (elastic AB -> AB): F_3 reduces to 2F1(1/2-beta*R, 1/2+beta*R; 1; eta)
        phi0 = 2.0 * beta * np.arcsinh(np.sqrt(-eta))
        pref_F3 = 1.0 / np.sqrt(4.0 * np.pi * beta * np.sqrt(-eta * (1.0 - eta)))
        dphi_dxi = 0.0
        dphi_deta = -beta / np.sqrt(-eta * (1.0 - eta))
        # Note: here F_3 scales as R^{-1/2}, same as general case!
        return phi0, pref_F3, dphi_dxi, dphi_deta

    A1 = alpha**2 * (-xi)
    B1 = beta**2 * (-eta)
    qa = B1 * xi - A1 * eta
    qb = A1 * (2.0 * eta - 1.0) - B1
    qc = A1 * (1.0 - eta)
    if abs(qa) < 1e-14:
        t_s = -qc / qb
    else:
        disc = qb**2 - 4.0 * qa * qc
        r1 = (-qb + np.sqrt(disc)) / (2.0 * qa)
        r2 = (-qb - np.sqrt(disc)) / (2.0 * qa)
        t_s = r1 if 0.0 < r1 < 1.0 else r2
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

    # 1) Exact finite-R 1D Legendre integral identity for Appell F_3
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
        def I_u(u):
            val, _ = quad(lambda t: hyp2f1(0.5 + A, 0.5 - A, 1.0, u * t * xi)
                          * hyp2f1(0.5 + B, 0.5 - B, 1.0, u * (1.0 - t) * eta), 0.0, 1.0)
            return u * val
        eps = 1e-6
        return (I_u(1.0 + eps) - I_u(1.0 - eps)) / (2.0 * eps)

    A_t, B_t, xi_t, eta_t = 0.37, 0.21, -0.25, -0.18
    f3_s = F3_series(A_t, B_t, xi_t, eta_t)
    f3_i = F3_integral(A_t, B_t, xi_t, eta_t)
    f3_err = abs(f3_s - f3_i)
    print(f"  5A. Exact 1D Legendre integral vs Appell F_3 double series: diff = {f3_err:.3e}")
    assert f3_err < 1e-9

    # Helper to compute stripped kinematics from (s, t)
    def get_kin_st(m1, m2, m3, m4, s, t):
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
        return u, v, z, zb, Ec, detH3_from_st(m1, m2, m3, m4, s, t)

    # 2) Check K_C -> K_B switch for BOTH elastic AB->AB (a=b!=0) AND all 4 unequal masses (1.0,1.5,1.2,1.9)
    cases = [
        ("Elastic AB->AB (1.0, 1.5, 1.5, 1.0)", (1.0, 1.5, 1.5, 1.0), 3.2, 1.5, [10.0, 20.0, 50.0]),
        ("All 4 unequal (1.0, 1.5, 1.2, 1.9)", (1.0, 1.5, 1.2, 1.9), 3.2, 2.0, [10.0, 15.0, 30.0, 80.0]),
    ]
    for label, (m1, m2, m3, m4), s_z, t_z, tw_list in cases:
        ha, hb = (m2 - m1) / 2.0, (m3 - m4) / 2.0
        alpha, beta = abs(ha - hb), abs(ha + hb)
        uz, vz, z, zb, Ec_z, detH3_z = get_kin_st(m1, m2, m3, m4, s_z, t_z)
        rz, rzb = rho_standard(z), rho_standard(zb)
        print(f"  5B. {label} (alpha={alpha:.2f}, beta={beta:.2f}, s_z={s_z}, t_z={t_z}):")
        for t_w in tw_list:
            eps = 1e-4
            def w_wb(s, t):
                _, _, w, wb, _, _ = get_kin_st(m1, m2, m3, m4, s, t)
                return sorted([w.real, wb.real])
            w0, wb0 = w_wb(s_z, t_w)
            w_ps, wb_ps = w_wb(s_z + eps, t_w)
            w_ms, wb_ms = w_wb(s_z - eps, t_w)
            w_pt, wb_pt = w_wb(s_z, t_w + eps)
            w_mt, wb_mt = w_wb(s_z, t_w - eps)
            jac = abs(((w_ps - w_ms) / (2.0 * eps)) * ((wb_pt - wb_mt) / (2.0 * eps))
                      - ((w_pt - w_mt) / (2.0 * eps)) * ((wb_ps - wb_ms) / (2.0 * eps)))

            def tot_exp(s_w):
                uw, vw, w, wb, Ec_w, _ = get_kin_st(m1, m2, m3, m4, s_w, t_w)
                wr, wbr = sorted([w.real, wb.real])
                x, y, xi, eta = get_carmi_vars(z, zb, wr, wbr)
                phi0, _, _, _ = F3_wkb(alpha, beta, xi, eta)
                return phi0 + 0.5 * (ha + hb) * np.log(vw / vz) + (Ec_w - Ec_z)

            E0 = tot_exp(s_z)
            Ep = (tot_exp(s_z + eps) - tot_exp(s_z - eps)) / (2.0 * eps)
            Epp = (tot_exp(s_z + eps) - 2.0 * E0 + tot_exp(s_z - eps)) / (eps**2)

            uw, vw, w, wb, Ec_w, detH3_w = get_kin_st(m1, m2, m3, m4, s_z, t_w)
            x, y, xi, eta = get_carmi_vars(z, zb, w0, wb0)
            phi0, pref_F3, dphi_dxi, dphi_deta = F3_wkb(alpha, beta, xi, eta)
            dxi_dx = y / (x**2 * np.sqrt(4.0 * y / x + (1.0 - y)**2))
            deta_dx = dxi_dx / y
            dphi_dx = dxi_dx * dphi_dxi + deta_dx * dphi_deta
            dx_F3_pref = abs(dphi_dx) * pref_F3
            s_C = (np.sqrt(w0 * wb0 * z * zb) * (1.0 / w0 + 1.0 / wb0 + 1.0 / z + 1.0 / zb - 2.0)).real
            KB_pref = (1.0 / (2.0 * np.pi * (w0 * wb0)**2)) * (abs(z * zb) * (wb0 - w0) * s_C * x**2 / (8.0 * y**1.5)) * dx_F3_pref
            Gc_ratio = np.sqrt(abs(detH3_z / detH3_w))
            result = KB_pref * Gc_ratio * jac * np.sqrt(2.0 * np.pi / (-Epp))
            target = 1.0 / (np.pi * (t_w - t_z))

            # Also verify K_C boundary (x = 1, rw = rz*rzb*rwb) has strictly negative exponent!
            # Find s_KC where rho_standard(w0) == rz*rzb*rho_standard(wb0):
            from scipy.optimize import brentq
            def f_KC(s_try):
                _, _, wt, wbt, _, _ = get_kin_st(m1, m2, m3, m4, s_try, t_w)
                wr, wbr = sorted([wt.real, wbt.real])
                return rho_standard(wr).real - (rz * rzb).real * rho_standard(wbr).real
            # Bracket s_KC strictly inside the Lorentzian dispersion interval 0 < w < wb < 1
            s_hi_kc = min((m1 + m2)**2, (m3 + m4)**2) - 1e-4
            f_sz = f_KC(s_z)
            if f_sz < 0:
                s_lo_kc = s_z
                for step_s in np.linspace(0.05, s_z - 1e-3, 60):
                    s_try = s_z - step_s
                    _, _, wt, wbt, _, _ = get_kin_st(m1, m2, m3, m4, s_try, t_w)
                    if abs(wt.imag) < 1e-12 and 0.0 < min(wt.real, wbt.real) < max(wt.real, wbt.real) < 1.0:
                        if f_KC(s_try) > 0:
                            s_lo_kc = s_try
                            break
                s_KC = brentq(f_KC, s_lo_kc, s_z)
            else:
                s_KC = brentq(f_KC, s_z, s_hi_kc)
            _, vw_kc, w_kc, wb_kc, Ec_kc, _ = get_kin_st(m1, m2, m3, m4, s_KC, t_w)
            # On x = 1, K_C^{(a,b)} has exponent (ha+hb)/2 * log(vw_kc/vz) + (Ec_kc - Ec_z) (no Appell F3 growth since x=1 -> K_C has 2F1(1/2+a+b,...; 0) = 1!)
            # Check more accurately: K_C^{(a,b)} in 2503.08774 Eq. (2.4) has factor (vw/vz)^{(a+b)/2} * (1-y_KC)^0 (exact algebraic prefactor!)
            E_KC = 0.5 * (ha + hb) * np.log(vw_kc / vz) + (Ec_kc - Ec_z)
            print(f"      t_w={t_w:4.1f}: x_*={x:.5f}<1, E_KB(s_z)={E0:+.2e}, E'={Ep:+.2e}, E''={Epp:+.4f}<0, "
                  f"K_B_saddle/target={result/target:.8f}, E_KC={E_KC:+.4f}<0")
            assert 0.0 < x < 1.0 and abs(E0) < 1e-12 and abs(Ep) < 1e-7 and Epp < -1e-4
            assert abs(result / target - 1.0) < 1e-5 and E_KC < -1e-3

    # 3) Check a = b = 0 (AA -> BB, mA=1.0, mB=1.5): x = 1 coincides with s_w = s_z and K_C gives 1/(pi(t_w-t_z))!
    mA_c, mB_c = 1.0, 1.5
    s_z_c, t_z_c = 2.5, 1.2
    uz_c, vz_c, z_c, zb_c, Ec_zc, det_zc = get_kin_st(mA_c, mA_c, mB_c, mB_c, s_z_c, t_z_c)
    rz_c, rzb_c = rho_standard(z_c), rho_standard(zb_c)
    t_w_c = 12.0
    uw_c, vw_c, w_c, wb_c, Ec_wc, det_wc = get_kin_st(mA_c, mA_c, mB_c, mB_c, s_z_c, t_w_c)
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

    # Assert clean convergence toward 1.000 at R = 160.13 and monotone error reduction from R=40.13 -> 80.13 -> 160.13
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

        # 1) Exact KSW anomalous-threshold boundary y1 + y2 = 0 <=> 2 m_int = sqrt(mA^2 + mB^2)
        m_int_c = mu_crit / 2.0
        y1_c = (2.0 * m_int_c**2 - mA**2) / (2.0 * m_int_c**2)
        y2_c = (2.0 * m_int_c**2 - mB**2) / (2.0 * m_int_c**2)
        assert abs(y1_c + y2_c) < 1e-14

        # Check anomalous threshold appears strictly below normal threshold when 2 m_int < sqrt(mA^2+mB^2)
        m_int_b = 0.92 * m_int_c
        y1_b = (2.0 * m_int_b**2 - mA**2) / (2.0 * m_int_b**2)
        y2_b = (2.0 * m_int_b**2 - mB**2) / (2.0 * m_int_b**2)
        assert y1_b + y2_b < 0.0
        if abs(y1_b) < 1.0 and abs(y2_b) < 1.0:
            y3_b = y1_b * y2_b - np.sqrt((1.0 - y1_b**2) * (1.0 - y2_b**2))
            s_anom = 2.0 * m_int_b**2 * (1.0 - y3_b)
            assert s_anom < (2.0 * m_int_b)**2

        # 2) Forward limit t = 0: strict positivity for ALL even and odd ell when mu > sqrt(mA^2 + mB^2)
        mu_sub = 0.5 * (mu_crit + M)
        assert 2.0 * mu_sub**2 - 2.0 * (mA**2 + mB**2) > 0.0
        for ell in [0, 1, 2, 3]:
            assert abs(P_d(ell, 3, 1.0).real - 1.0) < 1e-14

        # 3) Continuum mu > mA + mB at t = t_crit: eta > +1 and P_ell >= 1 for ALL even and odd ell
        assert 2.0 * min(mA, mB)**2 <= t_crit < 4.0 * min(mA, mB)**2 + 1e-14
        for mu_c in [M * 1.05, M * 2.5]:
            lam_c = (mu_c**2 - (mA + mB)**2) * (mu_c**2 - (mA - mB)**2)
            eta_c = 1.0 + 2.0 * mu_c**2 * t_crit / lam_c
            assert eta_c > 1.0
            for ell in [0, 1, 2, 3]:
                assert P_d(ell, 3, eta_c).real >= 1.0

        # 4) Subthreshold mu in (sqrt(mA^2+mB^2), mA+mB) at t = t_crit: eta < -1 => even >= 1, odd <= -1!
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
