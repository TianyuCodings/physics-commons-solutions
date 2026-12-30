#!/usr/bin/env python3
"""
Verification script for PC-003733:
Finite-temperature unified hadron-quark crossover (QHC-T) equation of state
for binary neutron-star mergers: thermodynamic consistency diagnostics,
static maximum-mass support limits, and static radial (F-mode) / relativistic
Cowling (l=2 f-mode) oscillation estimates.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Deterministic; reproduces every numerical result in SOLUTION.md and CHANGES.md,
and exits 0 on success.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.optimize import root, brentq, minimize_scalar
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline, PchipInterpolator

# =============================================================================
# FUNDAMENTAL & ASTROPHYSICAL CONSTANTS
# =============================================================================
HBARC = 197.3269804        # MeV fm
M_N = 939.0                # MeV (nucleon bare mass)
M_SIGMA = 500.0            # MeV
M_OMEGA = 782.5            # MeV
M_RHO = 763.0              # MeV
M_PI = 139.57              # MeV
M_E = 0.51099895           # MeV

G_NEWT = 6.67430e-11       # m^3 kg^-1 s^-2
C_LIGHT = 2.99792458e8     # m s^-1
M_SUN = 1.98847e30         # kg
MEV_TO_KG = 1.602176634e-13 / C_LIGHT**2
MEV_FM3_TO_JM3 = 1.602176634e-13 / 1e-45
R_SUN_KM = G_NEWT * M_SUN / C_LIGHT**2 / 1e3
MEV_FM3_TO_KM2 = (G_NEWT / C_LIGHT**4) * MEV_FM3_TO_JM3 * 1e6
KM_INV_TO_KHZ = (C_LIGHT / 1e3) / (2.0 * np.pi * 1e3)
KM_INV_TO_MS_INV = (C_LIGHT / 1e3) / 1e3
# Baryon rest-mass conversion: n_B [fm^-3] * m_N [MeV] -> M_sun / km^3
BARYON_N_TO_MSUN_KM3 = (1e54 * M_N * MEV_TO_KG) / M_SUN

# Gauss-Legendre quadrature nodes on [0, 1]
_GL48_X, _GL48_W = np.polynomial.legendre.leggauss(48)
_U48, _W48 = 0.5 * (_GL48_X + 1.0), 0.5 * _GL48_W

_GL32_X, _GL32_W = np.polynomial.legendre.leggauss(32)
_U32, _W32 = 0.5 * (_GL32_X + 1.0), 0.5 * _GL32_W

_GL24_X, _GL24_W = np.polynomial.legendre.leggauss(24)
_U24, _W24 = 0.5 * (_GL24_X + 1.0), 0.5 * _GL24_W

_GL20_X, _GL20_W = np.polynomial.legendre.leggauss(20)
_U20, _W20 = 0.5 * (_GL20_X + 1.0), 0.5 * _GL20_W


# =============================================================================
# 1. MICROSCOPIC HADRONIC PHASE: NONLINEAR RMF (sigma-omega-rho) + THERMAL PIONS
# =============================================================================

def fermi_zero_T(kF, M):
    """T=0 single-species (spin 2) relativistic Fermi gas in MeV units."""
    if kF <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    EF = np.hypot(kF, M)
    n = kF**3 / (3.0 * np.pi**2)
    if M > 1e-12:
        asinh_x = np.arcsinh(kF / M)
        ns = (M / (2.0 * np.pi**2)) * (kF * EF - M**2 * asinh_x)
        eps = (1.0 / (8.0 * np.pi**2)) * (kF * EF * (2.0 * kF**2 + M**2) - M**4 * asinh_x)
        P = (1.0 / (24.0 * np.pi**2)) * (kF * EF * (2.0 * kF**2 - 3.0 * M**2) + 3.0 * M**4 * asinh_x)
    else:
        ns = 0.0
        eps = kF**4 / (4.0 * np.pi**2)
        P = eps / 3.0
    return n, ns, eps, P


def calibrate_rmf(n0_fm3=0.16, E0_MeV=-16.0, mstar_ratio=0.68, K0_MeV=235.0,
                  S0_MeV=31.5, L_MeV=44.0, zeta=0.038):
    """Analytically calibrate nonlinear RMF couplings to T=0 nuclear saturation."""
    n0 = n0_fm3 * HBARC**3
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0)
    Mstar = mstar_ratio * M_N
    Phi0 = M_N - Mstar
    EF0 = np.hypot(kF0, Mstar)
    mu0 = M_N + E0_MeV
    V0 = mu0 - EF0

    cw2_inv = (n0 - (zeta / 6.0) * V0**3) / V0
    assert cw2_inv > 0.0
    g_w = M_OMEGA / np.sqrt(cw2_inv)

    _, ns1, _, P1 = fermi_zero_T(kF0, Mstar)
    ns0 = 2.0 * ns1
    P_kin0 = 2.0 * P1
    asinh_x = np.arcsinh(kF0 / Mstar)
    dns_dM = (1.0 / np.pi**2) * (kF0 * EF0 - 3.0 * Mstar**2 * asinh_x + 2.0 * Mstar**2 * kF0 / EF0)

    U0 = P_kin0 + 0.5 * cw2_inv * V0**2 + (zeta / 24.0) * V0**4
    Up0 = ns0
    dV_dn = 1.0 / (cw2_inv + 0.5 * zeta * V0**2)
    dmu_dn_target = K0_MeV / (9.0 * n0)
    denom_val = (np.pi**2 / (2.0 * kF0 * EF0) + dV_dn) - dmu_dn_target
    assert denom_val > 0.0
    Upp0 = (Mstar / EF0)**2 / denom_val - dns_dM

    A_mat = np.array([
        [0.5 * Phi0**2, Phi0**3 / 6.0, Phi0**4 / 24.0],
        [Phi0,          0.5 * Phi0**2, Phi0**3 / 6.0],
        [1.0,           Phi0,          0.5 * Phi0**2],
    ])
    a_val, kappa, lam = np.linalg.solve(A_mat, np.array([U0, Up0, Upp0]))
    assert a_val > 0.0
    g_s = M_SIGMA / np.sqrt(a_val)

    S_kin0 = kF0**2 / (6.0 * EF0)
    S_int0 = S0_MeV - S_kin0
    D0 = n0 / (8.0 * S_int0)
    dkF_dn = np.pi**2 / (2.0 * kF0**2)
    dM_dn = -(Mstar / EF0) / (Upp0 + dns_dM)
    dS_kin_dn = (1.0 / 6.0) * ((2.0 * kF0 / EF0) * dkF_dn - (kF0**2 / EF0**3) * (kF0 * dkF_dn + Mstar * dM_dn))
    dS_int_dn_target = L_MeV / (3.0 * n0) - dS_kin_dn
    Dp0 = D0 * (1.0 / n0 - dS_int_dn_target / S_int0)
    Lambda_V = Dp0 / (4.0 * V0 * dV_dn)
    cr2_inv = D0 - 2.0 * Lambda_V * V0**2
    assert cr2_inv > 0.0
    g_r = M_RHO / np.sqrt(cr2_inv)

    return dict(
        g_s=g_s, g_w=g_w, g_r=g_r,
        a_s=a_val, cw2_inv=cw2_inv, cr2_inv=cr2_inv,
        kappa=kappa, lam=lam, zeta=zeta, Lambda_V=Lambda_V,
        n0_fm3=n0_fm3, Phi0=Phi0, V0=V0
    )


def _fermi_safe(x):
    xc = np.clip(x, -45.0, 45.0)
    return np.where(x > 45.0, 0.0, np.where(x < -45.0, 1.0, 1.0 / (np.exp(xc) + 1.0)))


def _fermi_entropy_safe(x):
    ax = np.abs(x)
    ex = np.exp(-np.clip(ax, 0.0, 45.0))
    return np.where(ax > 45.0, 0.0, np.log1p(ex) + ax * ex / (1.0 + ex))


def fermi_gas_T(mu_eff, M, T):
    """Finite-T single-species (spin 2) relativistic Fermi gas with antiparticles."""
    if T < 1e-4:
        kF = np.sqrt(max(mu_eff**2 - M**2, 0.0))
        n, ns, eps, P = fermi_zero_T(kF, M)
        return n, ns, eps, P, 0.0

    kF = np.sqrt(max(mu_eff**2 - M**2, 0.0))
    scale = max(T, 20.0)
    k_split1 = max(0.0, kF - 14.0 * T)
    k_mid = max(kF + 14.0 * T, kF + 20.0 * T)

    ks_list, ws_list = [], []
    if k_split1 > 1.0:
        ks_list.append(k_split1 * _U24)
        ws_list.append(k_split1 * _W24)
    ks_list.append(k_split1 + (k_mid - k_split1) * _U48)
    ws_list.append((k_mid - k_split1) * _W48)
    ks_list.append(k_mid + scale * _U24 / (1.0 - _U24))
    ws_list.append(_W24 * scale / (1.0 - _U24)**2)

    k = np.concatenate(ks_list)
    w = np.concatenate(ws_list)
    E = np.hypot(k, M)
    xm = (E - mu_eff) / T
    xp = (E + mu_eff) / T
    fm = _fermi_safe(xm)
    fp = _fermi_safe(xp)

    pref = 1.0 / np.pi**2
    k2 = k * k
    n = pref * np.sum(w * k2 * (fm - fp))
    ns = pref * M * np.sum(w * (k2 / E) * (fm + fp))
    eps = pref * np.sum(w * k2 * E * (fm + fp))
    P = (pref / 3.0) * np.sum(w * (k2 * k2 / E) * (fm + fp))
    s_vol = pref * np.sum(w * k2 * (_fermi_entropy_safe(xm) + _fermi_entropy_safe(xp)))
    return n, ns, eps, P, s_vol


def pion_gas_T(mu_Q_eff, m_pi_eff, T):
    """Finite-T Bose-Einstein gas of pi+, pi-, pi0 with in-medium effective mass."""
    if T < 1e-4:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    scale = max(T, 30.0)
    k_mid = 10.0 * T
    k = np.concatenate([k_mid * _U24, k_mid + scale * _U24 / (1.0 - _U24)])
    w = np.concatenate([k_mid * _W24, _W24 * scale / (1.0 - _U24)**2])
    E = np.hypot(k, m_pi_eff)
    k2 = k * k
    pref = 1.0 / (2.0 * np.pi**2)

    n_Q = ns_rel = eps = P = s_vol = 0.0
    for q, mu_a in ((+1.0, mu_Q_eff), (-1.0, -mu_Q_eff), (0.0, 0.0)):
        x = (E - mu_a) / T
        xc = np.clip(x, 1e-12, 45.0)
        fB = np.where(x > 45.0, 0.0, 1.0 / np.expm1(xc))
        sB = np.where(x > 45.0, 0.0, xc * fB - np.log(-np.expm1(-xc)))
        n_a = pref * np.sum(w * k2 * fB)
        n_Q += q * n_a
        ns_rel += pref * np.sum(w * (k2 / E) * fB)
        eps += pref * np.sum(w * k2 * E * fB)
        P += (pref / 3.0) * np.sum(w * (k2 * k2 / E) * fB)
        s_vol += pref * np.sum(w * k2 * sB)
    return n_Q, ns_rel, eps, P, s_vol


def _solve_vector_fields(nB, n3, params):
    cw2_inv, cr2_inv = params["cw2_inv"], params["cr2_inv"]
    zeta, LV = params["zeta"], params["Lambda_V"]
    V = nB / cw2_inv
    for _ in range(8):
        V -= (cw2_inv * V + (zeta / 6.0) * V**3 - nB) / (cw2_inv + 0.5 * zeta * V**2)
    for _ in range(25):
        D = cr2_inv + 2.0 * LV * V**2
        b = n3 / D
        f = cw2_inv * V + (zeta / 6.0) * V**3 + 2.0 * LV * b**2 * V - nB
        db_dV = -4.0 * LV * V * b / D
        df = cw2_inv + 0.5 * zeta * V**2 + 2.0 * LV * b**2 + 4.0 * LV * V * b * db_dV
        dV = f / df
        V -= dV
        if abs(dV) < 1e-14 * max(1.0, abs(V)):
            break
    b = n3 / (cr2_inv + 2.0 * LV * V**2)
    return V, b


def solve_hadronic(nB_fm3, T, Ye, params, alpha_pi=0.35, include_pions=True, guess=None):
    """Solve self-consistent finite-(nB, T, Ye) RMF + thermal pion field equations."""
    nB = nB_fm3 * HBARC**3
    nQ_target = nB * Ye
    a_s, kappa, lam = params["a_s"], params["kappa"], params["lam"]
    cw2_inv, cr2_inv = params["cw2_inv"], params["cr2_inv"]
    zeta, LV = params["zeta"], params["Lambda_V"]

    if guess is None:
        Phi_g = min(0.85 * M_N, params["Phi0"] * (nB_fm3 / params["n0_fm3"])**0.55)
        M_g = max(M_N - Phi_g, 80.0)
        kFn_g = (3.0 * np.pi**2 * max(nB * (1.0 - Ye), 1.0))**(1.0 / 3.0)
        kFp_g = (3.0 * np.pi**2 * max(nB * Ye, 1.0))**(1.0 / 3.0)
        x0 = np.array([Phi_g, np.hypot(kFn_g, M_g), np.hypot(kFp_g, M_g)])
    else:
        x0 = np.array(guess[:3], dtype=float)

    def residuals(x):
        Phi, mun_eff, mup_eff = x
        Mstar = M_N - Phi
        if Mstar <= 1.0 or Phi < -50.0:
            return np.array([1e12, 1e12, 1e12])
        nn, nsn, _, _, _ = fermi_gas_T(mun_eff, Mstar, T)
        np_, nsp, _, _, _ = fermi_gas_T(mup_eff, Mstar, T)
        if include_pions and T > 1e-4:
            m_pi_eff = np.sqrt(M_PI**2 + alpha_pi * Phi**2)
            mu_Q_eff = mup_eff - mun_eff
            if abs(mu_Q_eff) >= m_pi_eff - 1e-4:
                return np.array([1e12, 1e12, 1e12])
            nQ_pi, ns_pi_rel, _, _, _ = pion_gas_T(mu_Q_eff, m_pi_eff, T)
        else:
            nQ_pi = ns_pi_rel = 0.0
        r_phi = (a_s * Phi + 0.5 * kappa * Phi**2 + (lam / 6.0) * Phi**3
                 + alpha_pi * Phi * ns_pi_rel - (nsn + nsp)) / max(nB, 1e5)
        r_nB = (nn + np_ - nB) / nB
        r_nQ = (np_ + nQ_pi - nQ_target) / max(nB, 1e5)
        return np.array([r_phi, r_nB, r_nQ])

    sol = root(residuals, x0, method="hybr", tol=1e-13)
    if np.max(np.abs(sol.fun)) > 1e-9:
        sol = root(residuals, x0, method="lm", tol=1e-13)
    if np.max(np.abs(sol.fun)) > 1e-8:
        Phi_g = min(0.85 * M_N, params["Phi0"] * (nB_fm3 / params["n0_fm3"])**0.55)
        M_g = max(M_N - Phi_g, 80.0)
        kFn_g = (3.0 * np.pi**2 * max(nB * (1.0 - Ye), 1.0))**(1.0 / 3.0)
        kFp_g = (3.0 * np.pi**2 * max(nB * Ye, 1.0))**(1.0 / 3.0)
        sol = root(residuals, np.array([Phi_g, np.hypot(kFn_g, M_g), np.hypot(kFp_g, M_g)]), method="hybr", tol=1e-13)
    assert np.max(np.abs(sol.fun)) < 1e-8, f"Hadronic failed at nB={nB_fm3}, T={T}, Ye={Ye}: {sol.fun}"

    Phi, mun_eff, mup_eff = sol.x
    Mstar = M_N - Phi
    nn, nsn, eps_n, P_n, s_n = fermi_gas_T(mun_eff, Mstar, T)
    np_, nsp, eps_p, P_p, s_p = fermi_gas_T(mup_eff, Mstar, T)
    m_pi_eff = np.sqrt(M_PI**2 + alpha_pi * Phi**2)
    mu_Q_eff = mup_eff - mun_eff
    if include_pions and T > 1e-4:
        nQ_pi, ns_pi_rel, eps_pi, P_pi, s_pi = pion_gas_T(mu_Q_eff, m_pi_eff, T)
    else:
        nQ_pi = ns_pi_rel = eps_pi = P_pi = s_pi = 0.0

    n3 = 0.5 * (np_ - nn) + nQ_pi
    V, b = _solve_vector_fields(nB, n3, params)
    mu_B = mun_eff + V - 0.5 * b
    mu_Q = (mup_eff - mun_eff) + b

    U_phi = 0.5 * a_s * Phi**2 + (kappa / 6.0) * Phi**3 + (lam / 24.0) * Phi**4
    Omega_H = (U_phi
               - 0.5 * cw2_inv * V**2 - (zeta / 24.0) * V**4
               - 0.5 * cr2_inv * b**2 - LV * V**2 * b**2
               - P_n - P_p - P_pi)
    P_H = -Omega_H
    s_H = (s_n + s_p + s_pi) / nB
    f_H = (Omega_H + mu_B * nB + mu_Q * nQ_target) / nB
    e_H = f_H + T * s_H
    eps_H = e_H * nB
    eps_direct = (eps_n + eps_p + eps_pi + U_phi
                  + 0.5 * cw2_inv * V**2 + (zeta / 8.0) * V**4
                  + 0.5 * cr2_inv * b**2 + 3.0 * LV * V**2 * b**2)
    return dict(
        f=f_H, e=e_H, P=P_H / HBARC**3, eps=eps_H / HBARC**3, s=s_H,
        mu_B=mu_B, mu_Q=mu_Q, Mstar=Mstar, Phi=Phi, V=V, b=b,
        m_pi_eff=m_pi_eff, mu_Q_eff=mu_Q_eff,
        Y_p=np_ / nB, Y_pi_net=nQ_pi / nB,
        euler_err=abs(eps_H - eps_direct) / max(abs(eps_H), 1.0),
        sol_x=sol.x,
    )


# =============================================================================
# 2. MICROSCOPIC 3-FLAVOR COLOR-SUPERCONDUCTING NJL QUARK PHASE (2SC+s)
# =============================================================================

def njl_params(H_ratio=1.15, GV_ratio=0.65, B0_MeVfm3=0.0):
    """3-flavor NJL parameter set (Lam=631.4 MeV, GS*Lam^2=1.835, K*Lam^5=9.29)."""
    Lam = 631.4
    GS = 1.835 / Lam**2
    K = 9.29 / Lam**5
    return dict(
        Lam=Lam, mu_cur=5.5, md_cur=5.5, ms_cur=135.7,
        GS=GS, K=K, H=H_ratio * GS, GV=GV_ratio * GS,
        B0=B0_MeVfm3 * HBARC**3,
    )


def _vac_int_analytic(Lam, M):
    EL = np.hypot(Lam, M)
    if M > 1e-12:
        asinh_x = np.arcsinh(Lam / M)
        om_vac = -(1.0 / (8.0 * np.pi**2)) * (Lam * EL * (2.0 * Lam**2 + M**2) - M**4 * asinh_x)
        sig_vac = -(M / (2.0 * np.pi**2)) * (Lam * EL - M**2 * asinh_x)
    else:
        om_vac = -Lam**4 / (4.0 * np.pi**2)
        sig_vac = 0.0
    return om_vac, sig_vac


def _unpaired_species_exact(M, m_cur, mu_eff, T, Lam):
    om_vac, sig_vac = _vac_int_analytic(Lam, M)
    pref = 1.0 / np.pi**2
    if T < 1e-4:
        amu = abs(mu_eff)
        sgn = np.sign(mu_eff) if mu_eff != 0.0 else 0.0
        om_mat = sig_mat = n_tot = 0.0
        if amu > M:
            kF = np.sqrt(amu**2 - M**2)
            ku = min(kF, Lam)
            Eu = np.hypot(ku, M)
            n_in = ku**3 / (3.0 * np.pi**2)
            if M > 1e-12:
                asinh_u = np.arcsinh(ku / M)
                eps_in = (1.0 / (8.0 * np.pi**2)) * (ku * Eu * (2.0 * ku**2 + M**2) - M**4 * asinh_u)
                ns_in = (M / (2.0 * np.pi**2)) * (ku * Eu - M**2 * asinh_u)
            else:
                eps_in = ku**4 / (4.0 * np.pi**2)
                ns_in = 0.0
            om_mat += eps_in - amu * n_in
            sig_mat += ns_in
            n_tot += sgn * n_in
        if amu > np.hypot(Lam, m_cur):
            kFc = np.sqrt(amu**2 - m_cur**2)
            k = Lam + (kFc - Lam) * _U20
            w = (kFc - Lam) * _W20
            E = np.hypot(k, m_cur)
            n_tail = pref * np.sum(w * k**2)
            om_mat += pref * np.sum(w * k**2 * E) - amu * n_tail
            n_tot += sgn * n_tail
        return om_vac + om_mat, sig_vac + sig_mat, n_tot, 0.0

    kF = np.sqrt(max(mu_eff**2 - M**2, 0.0))
    if T >= 22.0 or not (10.0 < kF < Lam - 10.0):
        k = Lam * _U32
        w = Lam * _W32
    elif T >= 8.0:
        k = np.concatenate([kF * _U20, kF + (Lam - kF) * _U20])
        w = np.concatenate([kF * _W20, (Lam - kF) * _W20])
    else:
        a1 = max(0.0, kF - 12.0 * T)
        a2 = min(Lam, kF + 12.0 * T)
        pts = sorted(set([0.0, a1, kF, a2, Lam]))
        ks, ws = [], []
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a > 1e-7:
                ks.append(a + (b - a) * _U20)
                ws.append((b - a) * _W20)
        k = np.concatenate(ks)
        w = np.concatenate(ws)

    E = np.hypot(k, M)
    xm = (E - mu_eff) / T
    xp = (E + mu_eff) / T
    axm, axp = np.abs(xm), np.abs(xp)
    exm = np.exp(-np.clip(axm, 0.0, 45.0))
    exp_ = np.exp(-np.clip(axp, 0.0, 45.0))
    l1m = np.maximum(-xm, 0.0) + np.where(axm > 45.0, 0.0, np.log1p(exm))
    l1p = np.maximum(-xp, 0.0) + np.where(axp > 45.0, 0.0, np.log1p(exp_))
    fm = _fermi_safe(xm)
    fp = _fermi_safe(xp)
    sm = np.where(axm > 45.0, 0.0, np.log1p(exm) + axm * exm / (1.0 + exm))
    sp = np.where(axp > 45.0, 0.0, np.log1p(exp_) + axp * exp_ / (1.0 + exp_))
    k2 = k * k
    om_mat = -pref * T * np.sum(w * k2 * (l1m + l1p))
    sig_mat = pref * M * np.sum(w * (k2 / E) * (fm + fp))
    n_in = pref * np.sum(w * k2 * (fm - fp))
    s_in = pref * np.sum(w * k2 * (sm + sp))

    scale = max(T, 40.0)
    kt = Lam + scale * _U20 / (1.0 - _U20)
    wt = _W20 * scale / (1.0 - _U20)**2
    Et = np.hypot(kt, m_cur)
    xmt = (Et - mu_eff) / T
    xpt = (Et + mu_eff) / T
    axmt, axpt = np.abs(xmt), np.abs(xpt)
    exmt = np.exp(-np.clip(axmt, 0.0, 45.0))
    expt = np.exp(-np.clip(axpt, 0.0, 45.0))
    l1mt = np.maximum(-xmt, 0.0) + np.where(axmt > 45.0, 0.0, np.log1p(exmt))
    l1pt = np.maximum(-xpt, 0.0) + np.where(axpt > 45.0, 0.0, np.log1p(expt))
    fmt = _fermi_safe(xmt)
    fpt = _fermi_safe(xpt)
    smt = np.where(axmt > 45.0, 0.0, np.log1p(exmt) + axmt * exmt / (1.0 + exmt))
    spt = np.where(axpt > 45.0, 0.0, np.log1p(expt) + axpt * expt / (1.0 + expt))
    kt2 = kt * kt
    om_tail = -pref * T * np.sum(wt * kt2 * (l1mt + l1pt))
    n_tail = pref * np.sum(wt * kt2 * (fmt - fpt))
    s_tail = pref * np.sum(wt * kt2 * (smt + spt))
    return om_vac + om_mat + om_tail, sig_vac + sig_mat, n_in + n_tail, s_in + s_tail


def _free_tail_species(mu_eff, m_cur, T, Lam):
    pref = 1.0 / np.pi**2
    if T < 1e-4:
        amu = abs(mu_eff)
        if amu <= np.hypot(Lam, m_cur):
            return 0.0, 0.0, 0.0
        kF = np.sqrt(amu**2 - m_cur**2)
        k = Lam + (kF - Lam) * _U20
        w = (kF - Lam) * _W20
        E = np.hypot(k, m_cur)
        return -pref * np.sum(w * k**2 * (amu - E)), np.sign(mu_eff) * pref * np.sum(w * k**2), 0.0
    scale = max(T, 40.0)
    k = Lam + scale * _U20 / (1.0 - _U20)
    w = _W20 * scale / (1.0 - _U20)**2
    E = np.hypot(k, m_cur)
    xm = (E - mu_eff) / T
    xp = (E + mu_eff) / T
    axm, axp = np.abs(xm), np.abs(xp)
    exm = np.exp(-np.clip(axm, 0.0, 45.0))
    exp_ = np.exp(-np.clip(axp, 0.0, 45.0))
    l1m = np.maximum(-xm, 0.0) + np.where(axm > 45.0, 0.0, np.log1p(exm))
    l1p = np.maximum(-xp, 0.0) + np.where(axp > 45.0, 0.0, np.log1p(exp_))
    fm = _fermi_safe(xm)
    fp = _fermi_safe(xp)
    sm = np.where(axm > 45.0, 0.0, np.log1p(exm) + axm * exm / (1.0 + exm))
    sp = np.where(axp > 45.0, 0.0, np.log1p(exp_) + axp * exp_ / (1.0 + exp_))
    k2 = k * k
    return -pref * T * np.sum(w * k2 * (l1m + l1p)), pref * np.sum(w * k2 * (fm - fp)), pref * np.sum(w * k2 * (sm + sp))


def eval_njl_2sc(Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8, T, params):
    """3-flavor 2SC+s mean-field thermodynamic potential and Hellmann-Feynman derivatives."""
    Lam = params["Lam"]
    mu_cur, md_cur, ms_cur = params["mu_cur"], params["md_cur"], params["ms_cur"]
    s3 = 1.0 / np.sqrt(3.0)

    mu_ru = mu_q_eff + (2.0 / 3.0) * mu_Q + s3 * mu_8
    mu_bu = mu_q_eff + (2.0 / 3.0) * mu_Q - 2.0 * s3 * mu_8
    mu_rd = mu_q_eff - (1.0 / 3.0) * mu_Q + s3 * mu_8
    mu_bd = mu_q_eff - (1.0 / 3.0) * mu_Q - 2.0 * s3 * mu_8
    mu_rs = mu_q_eff - (1.0 / 3.0) * mu_Q + s3 * mu_8
    mu_bs = mu_q_eff - (1.0 / 3.0) * mu_Q - 2.0 * s3 * mu_8

    if Delta < 1e-12:
        om_u1, su_1, nu_1, s_u1 = _unpaired_species_exact(Mu, mu_cur, mu_ru, T, Lam)
        om_d1, sd_1, nd_1, s_d1 = _unpaired_species_exact(Md, md_cur, mu_rd, T, Lam)
        Omega_ferm = 2.0 * (om_u1 + om_d1)
        s_vol = 2.0 * (s_u1 + s_d1)
        sig_u, sig_d = 2.0 * su_1, 2.0 * sd_1
        n_u_rg_tot, n_d_rg_tot = 2.0 * nu_1, 2.0 * nd_1
        dOm_dDelta = 0.0
    else:
        mu_bar = 0.5 * (mu_ru + mu_rd)
        M_bar = 0.5 * (Mu + Md)
        kF_bar = np.sqrt(max(mu_bar**2 - M_bar**2, 0.0))
        if 15.0 < kF_bar < Lam - 15.0:
            k = np.concatenate([kF_bar * _U20, kF_bar + (Lam - kF_bar) * _U20])
            wk = np.concatenate([kF_bar * _W20, (Lam - kF_bar) * _W20])
        else:
            k = Lam * _U24
            wk = Lam * _W24
        k2_w = (k * k / (2.0 * np.pi**2)) * wk
        Nk = len(k)

        H = np.zeros((Nk, 4, 4))
        H[:, 0, 0] = Mu - mu_ru
        H[:, 0, 1] = k; H[:, 1, 0] = k
        H[:, 1, 1] = -Mu - mu_ru
        H[:, 2, 2] = Md + mu_rd
        H[:, 2, 3] = k; H[:, 3, 2] = k
        H[:, 3, 3] = -Md + mu_rd
        H[:, 0, 3] = -Delta; H[:, 3, 0] = -Delta
        H[:, 1, 2] = Delta; H[:, 2, 1] = Delta

        evals, evecs = np.linalg.eigh(H)
        al = np.abs(evals)
        if T < 1e-4:
            f_val = 0.5 * al
            df_dl = 0.5 * np.sign(evals)
            s_val = np.zeros_like(al)
        else:
            x = al / T
            ex = np.exp(-np.clip(x, 0.0, 45.0))
            f_val = 0.5 * al + T * np.where(x > 45.0, 0.0, np.log1p(ex))
            df_dl = 0.5 * np.tanh(np.clip(evals / (2.0 * T), -30.0, 30.0))
            s_val = np.where(x > 45.0, 0.0, np.log1p(ex) + x * ex / (1.0 + ex))

        pref_pair = -4.0
        Omega_ferm = pref_pair * np.sum(k2_w[:, None] * f_val)
        s_vol = 4.0 * np.sum(k2_w[:, None] * s_val)

        v2 = evecs * evecs
        w_df = pref_pair * k2_w[:, None] * df_dl
        sig_u = np.sum(w_df * (v2[:, 0, :] - v2[:, 1, :]))
        sig_d = np.sum(w_df * (v2[:, 2, :] - v2[:, 3, :]))
        dOm_dDelta = np.sum(w_df * (2.0 * (evecs[:, 1, :] * evecs[:, 2, :] - evecs[:, 0, :] * evecs[:, 3, :])))
        n_u_rg = np.sum(w_df * (v2[:, 0, :] + v2[:, 1, :]))
        n_d_rg = -np.sum(w_df * (v2[:, 2, :] + v2[:, 3, :]))

        om_tu, n_tu, s_tu = _free_tail_species(mu_ru, mu_cur, T, Lam)
        om_td, n_td, s_td = _free_tail_species(mu_rd, md_cur, T, Lam)
        Omega_ferm += 2.0 * (om_tu + om_td)
        s_vol += 2.0 * (s_tu + s_td)
        n_u_rg_tot = n_u_rg + 2.0 * n_tu
        n_d_rg_tot = n_d_rg + 2.0 * n_td

    om_bu, sig_bu, n_bu, s_bu = _unpaired_species_exact(Mu, mu_cur, mu_bu, T, Lam)
    om_bd, sig_bd, n_bd, s_bd = _unpaired_species_exact(Md, md_cur, mu_bd, T, Lam)
    om_srg, sig_srg, n_srg, s_srg = _unpaired_species_exact(Ms, ms_cur, mu_rs, T, Lam)
    om_sb, sig_sb, n_sb, s_sb = _unpaired_species_exact(Ms, ms_cur, mu_bs, T, Lam)

    Omega_ferm += om_bu + om_bd + 2.0 * om_srg + om_sb
    s_vol += s_bu + s_bd + 2.0 * s_srg + s_sb
    sig_u += sig_bu
    sig_d += sig_bd
    sig_s = 2.0 * sig_srg + sig_sb

    n_u = n_u_rg_tot + n_bu
    n_d = n_d_rg_tot + n_bd
    n_s = 2.0 * n_srg + n_sb
    n_q = n_u + n_d + n_s
    n_Q = (2.0 / 3.0) * n_u - (1.0 / 3.0) * n_d - (1.0 / 3.0) * n_s
    n_8 = s3 * ((n_u_rg_tot + n_d_rg_tot + 2.0 * n_srg) - 2.0 * (n_bu + n_bd + n_sb))

    return dict(
        Omega_ferm=Omega_ferm, sig_u=sig_u, sig_d=sig_d, sig_s=sig_s,
        dOm_dDelta=dOm_dDelta, n_q=n_q, n_Q=n_Q, n_8=n_8, s_vol=s_vol,
        n_u=n_u, n_d=n_d, n_s=n_s
    )


def solve_njl_vacuum(params):
    GS, K = params["GS"], params["K"]
    mu_c, ms_c = params["mu_cur"], params["ms_cur"]
    def res(x):
        Mu, Ms = x
        ev = eval_njl_2sc(Mu, Mu, Ms, 0.0, 0.0, 0.0, 0.0, 0.0, params)
        su, ss = ev["sig_u"], ev["sig_s"]
        return np.array([Mu - (mu_c - 4.0 * GS * su + 2.0 * K * su * ss),
                         Ms - (ms_c - 4.0 * GS * ss + 2.0 * K * su * su)])
    sol = root(res, np.array([335.0, 528.0]), tol=1e-13)
    Mu, Ms = sol.x
    ev = eval_njl_2sc(Mu, Mu, Ms, 0.0, 0.0, 0.0, 0.0, 0.0, params)
    su, ss = ev["sig_u"], ev["sig_s"]
    V_cond = 2.0 * GS * (2.0 * su**2 + ss**2) - 4.0 * K * su * su * ss
    Omega_vac = ev["Omega_ferm"] + V_cond
    d2Om_vac = np.inf
    if params["H"] > 0.0:
        ev_d = eval_njl_2sc(Mu, Mu, Ms, 1.0, 0.0, 0.0, 0.0, 0.0, params)
        d2Om_vac = 1.0 / (2.0 * params["H"]) + ev_d["dOm_dDelta"]
    Lam = params["Lam"]
    k = Lam * _U48; wk = Lam * _W48
    E = np.hypot(k, Mu)
    f_pi = np.sqrt(3.0 * Mu**2 * np.sum(wk * k * k / E**3) / (2.0 * np.pi**2))
    return dict(Mu_vac=Mu, Ms_vac=Ms, su_vac=su, ss_vac=ss, f_pi=f_pi,
                Omega_vac=Omega_vac, d2Om_dD2_vac=d2Om_vac)


def solve_njl_2sc(nB_fm3, T, Ye, params, vac, guess=None, force_unpaired=False):
    """Solve self-consistent finite-(nB, T, Ye) color-neutral 3-flavor 2SC+s NJL equations."""
    nB = nB_fm3 * HBARC**3
    nq_target = 3.0 * nB
    nQ_target = nB * Ye
    GS, K, H, GV = params["GS"], params["K"], params["H"], params["GV"]
    mu_c, md_c, ms_c = params["mu_cur"], params["md_cur"], params["ms_cur"]
    if H <= 0.0:
        force_unpaired = True

    def build_result(Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8, max_res):
        ev = eval_njl_2sc(Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8, T, params)
        su, sd, ss = ev["sig_u"], ev["sig_d"], ev["sig_s"]
        V_diq = (Delta**2 / (4.0 * H)) if (H > 0.0 and Delta > 0.0) else 0.0
        V_cond = 2.0 * GS * (su**2 + sd**2 + ss**2) - 4.0 * K * su * sd * ss + V_diq
        Omega_Q = ev["Omega_ferm"] + V_cond - GV * nq_target**2 - vac["Omega_vac"] + params["B0"]
        P_Q = -Omega_Q
        mu_B = 3.0 * (mu_q_eff + 2.0 * GV * nq_target)
        s_Q = ev["s_vol"] / nB
        f_Q = (Omega_Q + mu_B * nB + mu_Q * nQ_target) / nB
        e_Q = f_Q + T * s_Q
        return dict(
            f=f_Q, e=e_Q, P=P_Q / HBARC**3, eps=e_Q * nB_fm3, s=s_Q,
            mu_B=mu_B, mu_Q=mu_Q, mu_q_eff=mu_q_eff, mu_8=mu_8,
            Mu=Mu, Md=Md, Ms=Ms, Delta=Delta,
            Y_u=ev["n_u"] / nB, Y_d=ev["n_d"] / nB, Y_s=ev["n_s"] / nB,
            sol_x=np.array([Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8]),
            max_res=max_res,
        )

    def solve_unp(x_init):
        def res0(x):
            Mu, Md, Ms, mu_q_eff, mu_Q = x
            if Mu < 0 or Md < 0 or Ms < 0:
                return np.full(5, 1e6)
            ev = eval_njl_2sc(Mu, Md, Ms, 0.0, mu_q_eff, mu_Q, 0.0, T, params)
            su, sd, ss = ev["sig_u"], ev["sig_d"], ev["sig_s"]
            return np.array([
                (Mu - (mu_c - 4.0 * GS * su + 2.0 * K * sd * ss)) / 100.0,
                (Md - (md_c - 4.0 * GS * sd + 2.0 * K * ss * su)) / 100.0,
                (Ms - (ms_c - 4.0 * GS * ss + 2.0 * K * su * sd)) / 100.0,
                (ev["n_q"] - nq_target) / nq_target,
                (ev["n_Q"] - nQ_target) / nq_target,
            ])
        sol = root(res0, x_init, method="hybr", tol=1e-12)
        if np.max(np.abs(sol.fun)) > 1e-8:
            sol = root(res0, x_init, method="lm", tol=1e-12)
        if np.max(np.abs(sol.fun)) > 1e-7:
            return None
        Mu, Md, Ms, mu_q_eff, mu_Q = sol.x
        return build_result(Mu, Md, Ms, 0.0, mu_q_eff, mu_Q, 0.0, float(np.max(np.abs(sol.fun))))

    def solve_pair(x_init):
        def res(x):
            Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8 = x
            if Mu < 0 or Md < 0 or Ms < 0 or abs(Delta) < 1e-5:
                return np.full(7, 1e6)
            ev = eval_njl_2sc(Mu, Md, Ms, abs(Delta), mu_q_eff, mu_Q, mu_8, T, params)
            su, sd, ss = ev["sig_u"], ev["sig_d"], ev["sig_s"]
            return np.array([
                (Mu - (mu_c - 4.0 * GS * su + 2.0 * K * sd * ss)) / 100.0,
                (Md - (md_c - 4.0 * GS * sd + 2.0 * K * ss * su)) / 100.0,
                (Ms - (ms_c - 4.0 * GS * ss + 2.0 * K * su * sd)) / 100.0,
                (1.0 / (2.0 * H) + ev["dOm_dDelta"] / abs(Delta)) * 2.0 * H,
                (ev["n_q"] - nq_target) / nq_target,
                (ev["n_Q"] - nQ_target) / nq_target,
                ev["n_8"] / nq_target,
            ])
        sol = root(res, x_init, method="hybr", tol=1e-12)
        if np.max(np.abs(sol.fun)) > 1e-8:
            sol = root(res, x_init, method="lm", tol=1e-12)
        if np.max(np.abs(sol.fun)) > 1e-7:
            return None
        Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8 = sol.x
        Delta = abs(Delta)
        if Delta < 1e-4:
            return None
        eps_d = 1e-3 * max(Delta, 1.0)
        ev_p = eval_njl_2sc(Mu, Md, Ms, Delta + eps_d, mu_q_eff, mu_Q, mu_8, T, params)
        ev_m = eval_njl_2sc(Mu, Md, Ms, Delta - eps_d, mu_q_eff, mu_Q, mu_8, T, params)
        if 1.0 / (2.0 * H) + (ev_p["dOm_dDelta"] - ev_m["dOm_dDelta"]) / (2.0 * eps_d) < 0:
            return None
        return build_result(Mu, Md, Ms, Delta, mu_q_eff, mu_Q, mu_8, float(np.max(np.abs(sol.fun))))

    kF_g = (np.pi**2 * nB)**(1.0 / 3.0)
    mu_q_g = max(kF_g, 330.0)
    res_pair = None

    if not force_unpaired and guess is not None and guess[3] > 2.0:
        res_pair = solve_pair(guess)
        if res_pair is not None and res_pair["Delta"] > max(40.0, 0.80 * abs(res_pair["mu_Q"])) and T < 75.0:
            return res_pair

    g_unp = (np.array([guess[0], guess[1], guess[2], guess[4], guess[5]]) if guess is not None
             else np.array([60.0, 60.0, 420.0, mu_q_g, -30.0 * (1.0 - 2.0 * Ye)]))
    res_unp = solve_unp(g_unp)
    if res_unp is None:
        for M_g in (250.0, 40.0, 330.0):
            res_unp = solve_unp(np.array([M_g, M_g, max(M_g + 150.0, 380.0), max(mu_q_g, M_g + 60.0), -20.0]))
            if res_unp is not None:
                break
    assert res_unp is not None, f"Unpaired NJL failed at nB={nB_fm3}, T={T}, Ye={Ye}"

    if force_unpaired:
        return res_unp

    if res_pair is None:
        ev0 = eval_njl_2sc(res_unp["Mu"], res_unp["Md"], res_unp["Ms"], 0.05,
                           res_unp["mu_q_eff"], res_unp["mu_Q"], 0.0, T, params)
        d2_0 = 1.0 / (2.0 * H) + ev0["dOm_dDelta"] / 0.05
        if d2_0 < 0.0:
            for D_seed in (130.0, 50.0, 15.0):
                gp = np.array([res_unp["Mu"], res_unp["Md"], res_unp["Ms"], D_seed,
                               res_unp["mu_q_eff"], res_unp["mu_Q"], 0.0])
                res_pair = solve_pair(gp)
                if res_pair is not None:
                    break
        elif T < 85.0:
            gp = np.array([res_unp["Mu"], res_unp["Md"], res_unp["Ms"], 140.0,
                           res_unp["mu_q_eff"], res_unp["mu_Q"], -5.0])
            res_pair = solve_pair(gp)

    if res_pair is not None and res_pair["f"] < res_unp["f"]:
        return res_pair
    return res_unp


# =============================================================================
# 3. LEPTONS, PHOTONS, NEUTRINO TRAPPING & UNIFIED KL-VARIATIONAL QHC EOS
# =============================================================================

def solve_electrons_photons(nB_fm3, T, Ye):
    """Relativistic Fermi-Dirac e+- + thermal photons at (nB, T, Ye)."""
    nB = nB_fm3 * HBARC**3
    ne_target = nB * Ye
    if T < 1e-4:
        kFe = (3.0 * np.pi**2 * max(ne_target, 0.0))**(1.0 / 3.0)
        EFe = np.hypot(kFe, M_E)
        mu_e = EFe
        x = kFe / M_E
        asinh_x = np.arcsinh(x) if x > 0 else 0.0
        eps_e = (1.0 / (8.0 * np.pi**2)) * (kFe * EFe * (2.0 * kFe**2 + M_E**2) - M_E**4 * asinh_x)
        P_e = (1.0 / (24.0 * np.pi**2)) * (kFe * EFe * (2.0 * kFe**2 - 3.0 * M_E**2) + 3.0 * M_E**4 * asinh_x)
        s_e = P_g = eps_g = s_g = 0.0
    else:
        kFe_est = (3.0 * np.pi**2 * max(ne_target, 1.0))**(1.0 / 3.0)
        hi = max(kFe_est * 1.3 + 2.0 * T, 20.0)
        while fermi_gas_T(hi, M_E, T)[0] < ne_target:
            hi *= 2.0
        mu_e = brentq(lambda m: fermi_gas_T(m, M_E, T)[0] - ne_target, 0.0, hi, xtol=1e-11, rtol=1e-12)
        _, _, eps_e, P_e, s_e = fermi_gas_T(mu_e, M_E, T)
        P_g = (np.pi**2 / 45.0) * T**4
        eps_g = 3.0 * P_g
        s_g = (4.0 * np.pi**2 / 45.0) * T**3

    P_lep = P_e + P_g
    eps_lep = eps_e + eps_g
    s_lep = (s_e + s_g) / nB
    f_lep = (eps_lep - T * (s_e + s_g)) / nB
    return dict(f=f_lep, P=P_lep / HBARC**3, eps=eps_lep / HBARC**3, s=s_lep, mu_e=mu_e)


def neutrino_gas_T(mu_nue, T, include_heavy_flavors=True):
    """Massless Fermi-Dirac neutrino gas: nu_e/nubar_e (g=1) + optional nu_{mu,tau}/nubar (mu=0)."""
    n_nue = (mu_nue / (6.0 * np.pi**2)) * (mu_nue**2 + np.pi**2 * T**2)
    P_nue = (1.0 / (24.0 * np.pi**2)) * (mu_nue**4 + 2.0 * np.pi**2 * T**2 * mu_nue**2 + (7.0 * np.pi**4 / 15.0) * T**4)
    s_nue = (1.0 / 6.0) * mu_nue**2 * T + (7.0 * np.pi**2 / 90.0) * T**3
    P_nux = (7.0 * np.pi**2 / 180.0) * T**4 if include_heavy_flavors else 0.0
    s_nux = (7.0 * np.pi**2 / 45.0) * T**3 if include_heavy_flavors else 0.0
    P_tot = P_nue + P_nux
    return dict(n_nue=n_nue, P=P_tot / HBARC**3, eps=3.0 * P_tot / HBARC**3, s_vol=s_nue + s_nux)


class UnifiedQHC:
    """Unified finite-(nB, T, Ye) KL-variational percolation QHC EoS."""

    def __init__(self, p_H=None, p_Q=None, nc_fm3=4.2 * 0.16, Gamma_ln=0.24, Lam0=450.0,
                 alpha_pi=0.35, include_pions=True, force_unpaired=False, pure_hadronic=False):
        self.p_H = p_H if p_H is not None else calibrate_rmf()
        self.p_Q = p_Q if p_Q is not None else njl_params()
        self.vac_Q = solve_njl_vacuum(self.p_Q)
        self.nc_fm3 = nc_fm3
        self.Gamma_ln = Gamma_ln
        self.Lam0 = Lam0
        self.alpha_pi = alpha_pi
        self.include_pions = include_pions
        self.force_unpaired = force_unpaired
        self.pure_hadronic = pure_hadronic

    def eval(self, nB_fm3, T, Ye, guess_H=None, guess_Q=None):
        stH = solve_hadronic(nB_fm3, T, Ye, self.p_H, alpha_pi=self.alpha_pi,
                             include_pions=self.include_pions, guess=guess_H)
        lep = solve_electrons_photons(nB_fm3, T, Ye)

        if self.pure_hadronic:
            f_bar, P_bar, eps_bar, s_bar = stH["f"], stH["P"], stH["eps"], stH["s"]
            mu_B, mu_Q, chi, w0, dP_xover = stH["mu_B"], stH["mu_Q"], 0.0, 0.0, 0.0
            stQ = None
        else:
            xi = np.log(nB_fm3 / self.nc_fm3) / self.Gamma_ln
            xi_p = 1.0 / (nB_fm3 * self.Gamma_ln)
            w0 = 1.0 / (1.0 + np.exp(-np.clip(xi, -50.0, 50.0)))
            stQ = solve_njl_2sc(nB_fm3, T, Ye, self.p_Q, self.vac_Q,
                                guess=guess_Q, force_unpaired=self.force_unpaired)
            fH, fQ = stH["f"], stQ["f"]
            PH, PQ = stH["P"], stQ["P"]
            sH, sQ = stH["s"], stQ["s"]
            muQH, muQQ = stH["mu_Q"], stQ["mu_Q"]

            if np.isinf(self.Lam0):
                chi = w0
                f_bar = (1.0 - w0) * fH + w0 * fQ
                dP_xover = nB_fm3**2 * (w0 * (1.0 - w0) * xi_p) * (fQ - fH)
            else:
                dF = fQ - fH
                arg = xi - dF / self.Lam0
                chi = 1.0 / (1.0 + np.exp(-np.clip(arg, -50.0, 50.0)))
                def l1pe(z):
                    if z > 45.0: return z
                    if z < -45.0: return np.exp(z)
                    return z + np.log1p(np.exp(-z)) if z > 0 else np.log1p(np.exp(z))
                f_bar = fH + self.Lam0 * (l1pe(xi) - l1pe(arg))
                dP_xover = self.Lam0 * (nB_fm3**2 * xi_p) * (w0 - chi)

            P_bar = (1.0 - chi) * PH + chi * PQ + dP_xover
            s_bar = (1.0 - chi) * sH + chi * sQ
            mu_Q = (1.0 - chi) * muQH + chi * muQQ
            eps_bar = (f_bar + T * s_bar) * nB_fm3
            mu_B = f_bar + P_bar / nB_fm3 - Ye * mu_Q

        return dict(
            f=f_bar + lep["f"], P=P_bar + lep["P"], eps=eps_bar + lep["eps"], s=s_bar + lep["s"],
            f_bar=f_bar, P_bar=P_bar, eps_bar=eps_bar, s_bar=s_bar,
            mu_B=mu_B, mu_Q=mu_Q, mu_e=lep["mu_e"],
            chi=chi, w0=w0, dP_xover=dP_xover, H=stH, Q=stQ, lep=lep,
            Ye=Ye, T=T, nB=nB_fm3,
        )

    def solve_beta_eq(self, nB_fm3, T, cache=None, tol=1e-6):
        if cache is None:
            cache = {"H": None, "Q": None, "Ye": 0.05}
        def f_eval(y):
            st = self.eval(nB_fm3, T, y, cache["H"], cache["Q"])
            cache["H"] = st["H"]["sol_x"]
            if st["Q"] is not None:
                cache["Q"] = st["Q"]["sol_x"]
            return st["mu_Q"] + st["mu_e"], st

        y0 = float(np.clip(cache["Ye"], 2e-5, 0.48))
        f0, st0 = f_eval(y0)
        if abs(f0) < tol:
            cache["Ye"] = y0
            return st0
        dy = -f0 / 1200.0
        if abs(dy) < 1e-4:
            dy = np.sign(-f0) * 2e-4 if f0 != 0 else 2e-4
        y1 = float(np.clip(y0 + np.clip(dy, -0.04, 0.04), 1e-5, 0.49))
        if abs(y1 - y0) < 1e-7:
            y1 = float(np.clip(y0 + 1e-4, 1e-5, 0.49))
        f1, st1 = f_eval(y1)
        converged = abs(f1) < tol
        if not converged:
            for _ in range(10):
                if abs(f1 - f0) < 1e-12:
                    break
                step = -f1 * (y1 - y0) / (f1 - f0)
                y2 = float(np.clip(y1 + np.clip(step, -0.06, 0.06), 1e-5, 0.49))
                f2, st2 = f_eval(y2)
                y0, f0, st0 = y1, f1, st1
                y1, f1, st1 = y2, f2, st2
                if abs(f1) < tol or abs(y1 - y0) < 1e-8:
                    converged = abs(f1) < 1e-4
                    break
        if not converged:
            Ye = brentq(lambda y: f_eval(y)[0], 1e-5, 0.49, xtol=1e-8)
            _, st1 = f_eval(Ye)
            y1 = Ye
        cache["Ye"] = y1
        return st1

    def solve_trapped_eq(self, nB_fm3, T, YL, include_heavy_nu=True, cache=None, tol=1e-8):
        if cache is None:
            cache = {"H": None, "Q": None, "Ye": max(0.05, 0.75 * YL)}
        nB = nB_fm3 * HBARC**3

        def f_eval(y):
            st = self.eval(nB_fm3, T, y, cache["H"], cache["Q"])
            cache["H"] = st["H"]["sol_x"]
            if st["Q"] is not None:
                cache["Q"] = st["Q"]["sol_x"]
            mu_nue = st["mu_e"] + st["mu_Q"]
            nu = neutrino_gas_T(mu_nue, T, include_heavy_flavors=include_heavy_nu)
            return y + nu["n_nue"] / nB - YL, st, nu, mu_nue

        y0 = float(np.clip(cache["Ye"], 1e-3, min(0.49, YL + 0.05)))
        f0, st0, nu0, mun0 = f_eval(y0)
        if abs(f0) >= tol:
            y1 = float(np.clip(y0 - np.clip(f0 * 0.7, -0.03, 0.03), 1e-4, 0.49))
            if abs(y1 - y0) < 1e-7:
                y1 = float(np.clip(y0 + 1e-4, 1e-4, 0.49))
            f1, st1, nu1, mun1 = f_eval(y1)
            conv = abs(f1) < tol
            if not conv:
                for _ in range(10):
                    if abs(f1 - f0) < 1e-13:
                        break
                    step = -f1 * (y1 - y0) / (f1 - f0)
                    y2 = float(np.clip(y1 + np.clip(step, -0.05, 0.05), 1e-4, 0.49))
                    f2, st2, nu2, mun2 = f_eval(y2)
                    y0, f0, st0, nu0, mun0 = y1, f1, st1, nu1, mun1
                    y1, f1, st1, nu1, mun1 = y2, f2, st2, nu2, mun2
                    if abs(f1) < tol or abs(y1 - y0) < 1e-9:
                        conv = abs(f1) < 1e-6
                        break
            if not conv:
                Ye = brentq(lambda y: f_eval(y)[0], 1e-4, 0.49, xtol=1e-9)
                _, st1, nu1, mun1 = f_eval(Ye)
                y1 = Ye
            st, nu, mu_nue, Ye = st1, nu1, mun1, y1
        else:
            st, nu, mu_nue, Ye = st0, nu0, mun0, y0

        Y_nue = nu["n_nue"] / nB
        s_nu = nu["s_vol"] / nB
        f_nu = (nu["eps"] * HBARC**3 - T * nu["s_vol"]) / nB
        cache["Ye"] = Ye
        return dict(
            f=st["f"] + f_nu, P=st["P"] + nu["P"], eps=st["eps"] + nu["eps"], s=st["s"] + s_nu,
            mu_B=st["mu_B"], mu_Q=st["mu_Q"], mu_e=st["mu_e"], mu_nue=mu_nue,
            Ye=Ye, Y_nue=Y_nue, YL=YL, chi=st["chi"], w0=st["w0"],
            H=st["H"], Q=st["Q"], T=T, nB=nB_fm3,
        )

    def solve_isentrope_point(self, nB_fm3, s_target, YL=None, T_guess=20.0, cache=None, tol=5e-4):
        if cache is None:
            cache = {"H": None, "Q": None, "Ye": 0.08 if YL is None else 0.75 * YL, "T": T_guess}
        if s_target < 1e-6:
            return self.solve_beta_eq(nB_fm3, 0.0, cache) if YL is None else self.solve_trapped_eq(nB_fm3, 0.0, YL, cache=cache)

        def eval_T(T):
            st = self.solve_beta_eq(nB_fm3, T, cache) if YL is None else self.solve_trapped_eq(nB_fm3, T, YL, cache=cache)
            return st["s"] - s_target, st

        T0 = float(np.clip(cache.get("T", T_guess), 0.2, 130.0))
        f0, st0 = eval_T(T0)
        if abs(f0) < tol:
            cache["T"] = T0
            return st0
        T1 = float(np.clip(T0 - np.clip(f0 * 18.0, -15.0, 15.0), 0.1, 135.0))
        if abs(T1 - T0) < 0.05:
            T1 = T0 + (0.5 if f0 < 0 else -0.5)
        f1, st1 = eval_T(T1)
        conv = abs(f1) < tol
        if not conv:
            for _ in range(10):
                if abs(f1 - f0) < 1e-12:
                    break
                step = -f1 * (T1 - T0) / (f1 - f0)
                T2 = float(np.clip(T1 + np.clip(step, -20.0, 20.0), 0.05, 140.0))
                f2, st2 = eval_T(T2)
                T0, f0, st0 = T1, f1, st1
                T1, f1, st1 = T2, f2, st2
                if abs(f1) < tol:
                    conv = True
                    break
        if not conv:
            lo, hi = (T1, min(140.0, T1 * 1.5 + 10.0)) if f1 < 0 else (max(0.05, T1 * 0.5), T1)
            while eval_T(lo)[0] > 0 and lo > 0.05:
                hi = lo; lo = max(0.05, lo * 0.5)
            while eval_T(hi)[0] < 0 and hi < 140.0:
                lo = hi; hi = min(140.0, hi * 1.5)
            T1 = brentq(lambda t_: eval_T(t_)[0], lo, hi, xtol=1e-4)
            _, st1 = eval_T(T1)
        cache["T"] = T1
        return st1


# =============================================================================
# 4. CRUST, TOV, BARYON MASS, TIDAL LOVE NUMBER & VECTORIZED GR PULSATIONS
# =============================================================================

def attach_crust(n_core, P_core, eps_core):
    n_cc, P_cc, eps_cc = n_core[0], P_core[0], eps_core[0]
    n_drip, P_drip = 2.6e-4, 4.9e-4
    G_in = np.log(P_cc / P_drip) / np.log(n_cc / n_drip)
    K_in = P_cc / n_cc**G_in
    G_out = 4.0 / 3.0
    K_out = P_drip / n_drip**G_out
    m_in = eps_cc / n_cc - P_cc / ((G_in - 1.0) * n_cc)
    eps_drip = n_drip * (m_in + P_drip / ((G_in - 1.0) * n_drip))
    m_out = eps_drip / n_drip - P_drip / ((G_out - 1.0) * n_drip)

    n1 = np.geomspace(1e-11, n_drip, 30, endpoint=False)
    P1 = K_out * n1**G_out
    e1 = n1 * (m_out + P1 / ((G_out - 1.0) * n1))
    n2 = np.geomspace(n_drip, n_cc, 30, endpoint=False)
    P2 = K_in * n2**G_in
    e2 = n2 * (m_in + P2 / ((G_in - 1.0) * n2))
    return (np.concatenate([n1, n2, n_core]),
            np.concatenate([P1, P2, P_core]),
            np.concatenate([e1, e2, eps_core]), G_in)


def solve_tov_tidal(P_c_MeVfm3, logP_arr, logeps_arr, sp_le=None, sp_dle=None, compute_tidal=False):
    logP_min = logP_arr[0]
    P_surf = np.exp(logP_min + 0.5) * MEV_FM3_TO_KM2
    if sp_le is None:
        sp_le = PchipInterpolator(logP_arr, logeps_arr)
    if sp_dle is None:
        sp_dle = sp_le.derivative()

    def eos_eval(P_km2):
        P_mev = P_km2 / MEV_FM3_TO_KM2
        if P_mev <= np.exp(logP_min):
            return 0.0, 1.0
        lp = np.log(P_mev)
        eps_mev = np.exp(float(sp_le(lp)))
        cs2 = (P_mev / eps_mev) / float(sp_dle(lp))
        return eps_mev * MEV_FM3_TO_KM2, max(cs2, 1e-4)

    P0 = P_c_MeVfm3 * MEV_FM3_TO_KM2
    eps0, _ = eos_eval(P0)
    r0 = 1e-4
    m0 = (4.0 * np.pi / 3.0) * eps0 * r0**3
    P_r0 = P0 - (2.0 * np.pi / 3.0) * (eps0 + P0) * (eps0 + 3.0 * P0) * r0**2

    if not compute_tidal:
        def rhs2(r, state):
            m, P = state
            if P <= P_surf:
                return [0.0, 0.0]
            eps, _ = eos_eval(P)
            f = 1.0 - 2.0 * m / r
            dm = 4.0 * np.pi * r * r * eps
            dPhi = (m + 4.0 * np.pi * r**3 * P) / (r * r * f)
            return [dm, -(eps + P) * dPhi]
        def surf2(r, state):
            return state[1] - P_surf
        surf2.terminal = True; surf2.direction = -1
        sol = solve_ivp(rhs2, (r0, 35.0), [m0, P_r0], method="RK45",
                        events=surf2, rtol=1e-9, atol=1e-12, max_step=0.12)
        R_km = sol.t[-1]; M_km = sol.y[0, -1]
        return dict(M=M_km / R_SUN_KM, R=R_km, C=M_km / R_km, k2=np.nan, Lambda=np.nan)

    def rhs(r, state):
        m, P, y = state
        if P <= P_surf:
            return [0.0, 0.0, 0.0]
        eps, cs2 = eos_eval(P)
        f = 1.0 - 2.0 * m / r
        dm = 4.0 * np.pi * r * r * eps
        dPhi = (m + 4.0 * np.pi * r**3 * P) / (r * r * f)
        dP = -(eps + P) * dPhi
        F_r = (1.0 - 4.0 * np.pi * r * r * (eps - P)) / f
        Q_r = (4.0 * np.pi * (5.0 * eps + 9.0 * P + (eps + P) / cs2) - 6.0 / (r * r)) / f - 4.0 * dPhi**2
        return [dm, dP, -(y * y + y * F_r + r * r * Q_r) / r]
    def surf(r, state):
        return state[1] - P_surf
    surf.terminal = True; surf.direction = -1
    sol = solve_ivp(rhs, (r0, 35.0), [m0, P_r0, 2.0], method="RK45",
                    events=surf, rtol=1e-9, atol=1e-12, max_step=0.08)
    R_km = sol.t[-1]; M_km = sol.y[0, -1]; yR = sol.y[2, -1]
    C = M_km / R_km
    num = (8.0 / 5.0) * C**5 * (1.0 - 2.0 * C)**2 * (2.0 + 2.0 * C * (yR - 1.0) - yR)
    den = (2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
           + 4.0 * C**3 * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * C**2 * (1.0 + yR))
           + 3.0 * (1.0 - 2.0 * C)**2 * (2.0 - yR + 2.0 * C * (yR - 1.0)) * np.log(1.0 - 2.0 * C))
    k2 = num / den
    return dict(M=M_km / R_SUN_KM, R=R_km, C=C, k2=k2, Lambda=(2.0 / 3.0) * k2 / C**5)


def solve_tov_profile(P_c_MeVfm3, logP_arr, logeps_arr, logn_arr=None):
    """Integrate TOV background (m, P, Phi, Lam, cs2, baryon mass M_B) using RK45."""
    logP_min = logP_arr[0]
    P_surf = np.exp(logP_min + 0.5) * MEV_FM3_TO_KM2
    sp_le = PchipInterpolator(logP_arr, logeps_arr)
    sp_dle = sp_le.derivative()
    sp_ln = PchipInterpolator(logP_arr, logn_arr) if logn_arr is not None else None

    def eps_km2(P_km2):
        lp = np.log(max(P_km2 / MEV_FM3_TO_KM2, np.exp(logP_min)))
        return np.exp(float(sp_le(lp))) * MEV_FM3_TO_KM2

    P0 = P_c_MeVfm3 * MEV_FM3_TO_KM2
    eps0 = eps_km2(P0)
    r0 = 1e-4
    m0 = (4.0 * np.pi / 3.0) * eps0 * r0**3
    P_r0 = P0 - (2.0 * np.pi / 3.0) * (eps0 + P0) * (eps0 + 3.0 * P0) * r0**2
    Phi0 = (2.0 * np.pi / 3.0) * (eps0 + 3.0 * P0) * r0**2

    def rhs(r, y):
        m, P, Phi = y
        if P <= P_surf:
            return [0.0, 0.0, 0.0]
        eps = eps_km2(P)
        f = 1.0 - 2.0 * m / r
        dm = 4.0 * np.pi * r * r * eps
        dPhi = (m + 4.0 * np.pi * r**3 * P) / (r * r * f)
        return [dm, -(eps + P) * dPhi, dPhi]
    def surf(r, y):
        return y[1] - P_surf
    surf.terminal = True; surf.direction = -1
    sol = solve_ivp(rhs, (r0, 35.0), [m0, P_r0, Phi0], method="RK45",
                    events=surf, rtol=1e-10, atol=1e-13, max_step=0.06, dense_output=True)
    R = sol.t[-1]; M_km = sol.y[0, -1]
    Phi_shift = 0.5 * np.log(1.0 - 2.0 * M_km / R) - sol.y[2, -1]

    r_grid = np.concatenate([
        np.geomspace(r0, 0.05 * R, 50, endpoint=False),
        np.linspace(0.05 * R, 0.98 * R, 260, endpoint=False),
        np.linspace(0.98 * R, R * (1.0 - 1e-6), 70),
    ])
    Y = sol.sol(r_grid)
    m_g = Y[0]
    P_g = np.maximum(Y[1], P_surf)
    Phi_g = Y[2] + Phi_shift
    lp_g = np.log(np.maximum(P_g / MEV_FM3_TO_KM2, np.exp(logP_min)))
    eps_mev_g = np.exp(sp_le(lp_g))
    eps_g = eps_mev_g * MEV_FM3_TO_KM2
    cs2_g = np.maximum((np.exp(lp_g) / eps_mev_g) / sp_dle(lp_g), 1e-4)
    f_g = 1.0 - 2.0 * m_g / r_grid
    Lam_g = -0.5 * np.log(f_g)
    dPhi_g = (m_g + 4.0 * np.pi * r_grid**3 * P_g) / (r_grid * r_grid * f_g)
    dP_g = -(eps_g + P_g) * dPhi_g

    M_B = np.nan
    if sp_ln is not None:
        n_g = np.exp(sp_ln(lp_g))
        M_B = float(np.trapezoid(4.0 * np.pi * r_grid**2 * np.exp(Lam_g) * n_g, r_grid) * BARYON_N_TO_MSUN_KM3)

    return dict(R=R, M_km=M_km, M=M_km / R_SUN_KM, M_B=M_B, C=M_km / R,
                r=r_grid, m=m_g, P=P_g, eps=eps_g, cs2=cs2_g,
                Phi=Phi_g, Lam=Lam_g, dPhi=dPhi_g, dP=dP_g)


def _shoot_radial_vec(omega2_arr, bg):
    """Vectorized Chandrasekhar / Gondek-Haensel-Zdunik GR radial oscillation shooter."""
    w2 = np.atleast_1d(np.asarray(omega2_arr, dtype=float))
    r, P, eps, cs2, Phi, Lam, dPhi, dP = (
        bg["r"], bg["P"], bg["eps"], bg["cs2"], bg["Phi"], bg["Lam"], bg["dPhi"], bg["dP"]
    )
    ep = eps + P; G1P = ep * cs2
    e2L = np.exp(2.0 * Lam); e2LmP = np.exp(2.0 * (Lam - Phi))
    a11 = -3.0 / r + dPhi
    a12 = -1.0 / (r * G1P)
    base21 = -4.0 * dP - 8.0 * np.pi * e2L * ep * P * r + ep * r * dPhi**2
    coeff_w = e2LmP * ep * r
    a22 = -dPhi - 4.0 * np.pi * ep * r * e2L

    xi = np.ones_like(w2)
    dPr = np.full_like(w2, -3.0 * G1P[0])
    nodes = np.zeros(len(w2), dtype=int)
    prev_xi = xi.copy()

    for i in range(len(r) - 1):
        h = r[i + 1] - r[i]
        c21_i = base21[i] + w2 * coeff_w[i]
        c21_ip = base21[i + 1] + w2 * coeff_w[i + 1]
        m21 = 0.5 * (c21_i + c21_ip)
        m11 = 0.5 * (a11[i] + a11[i + 1]); m12 = 0.5 * (a12[i] + a12[i + 1]); m22 = 0.5 * (a22[i] + a22[i + 1])

        k1x = a11[i] * xi + a12[i] * dPr; k1p = c21_i * xi + a22[i] * dPr
        x2 = xi + 0.5 * h * k1x; p2 = dPr + 0.5 * h * k1p
        k2x = m11 * x2 + m12 * p2; k2p = m21 * x2 + m22 * p2
        x3 = xi + 0.5 * h * k2x; p3 = dPr + 0.5 * h * k2p
        k3x = m11 * x3 + m12 * p3; k3p = m21 * x3 + m22 * p3
        x4 = xi + h * k3x; p4 = dPr + h * k3p
        k4x = a11[i + 1] * x4 + a12[i + 1] * p4; k4p = c21_ip * x4 + a22[i + 1] * p4

        xi += (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
        dPr += (h / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
        nodes += (xi * prev_xi < 0.0)
        prev_xi = xi.copy()
    return dPr / G1P[0], nodes


def solve_radial_Fmode(bg, omega2_min=-0.012, omega2_max=0.018, n_scan=55):
    grid = np.linspace(omega2_min, omega2_max, n_scan)
    vals, nds = _shoot_radial_vec(grid, bg)
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] <= 0.0 and nds[i] == 0:
            w2_0 = brentq(lambda w: float(_shoot_radial_vec(w, bg)[0][0]), grid[i], grid[i + 1], xtol=1e-12)
            f_kHz = KM_INV_TO_KHZ * np.sqrt(w2_0) if w2_0 >= 0 else -KM_INV_TO_KHZ * np.sqrt(-w2_0)
            tau_ms = (1.0 / (KM_INV_TO_MS_INV * np.sqrt(-w2_0))) if w2_0 < 0 else np.inf
            return dict(omega2=w2_0, f_kHz=f_kHz, tau_coll_ms=tau_ms)
    raise RuntimeError(f"Fundamental radial mode not bracketed in [{omega2_min}, {omega2_max}]")


def _shoot_cowling_vec(omega2_arr, bg, ell=2):
    """Vectorized Relativistic Cowling approximation shooter."""
    w2 = np.atleast_1d(np.asarray(omega2_arr, dtype=float))
    r, cs2, Phi, Lam, dPhi = bg["r"], bg["cs2"], bg["Phi"], bg["Lam"], bg["dPhi"]
    eL = np.exp(Lam); eLm2P = np.exp(Lam - 2.0 * Phi)
    a11 = -(ell + 1.0) / r + dPhi / cs2
    base12 = (ell * (ell + 1.0) * eL) / r
    coeff_w = -(r * eLm2P) / cs2
    a21 = eL / r
    a22 = -ell / r + 2.0 * dPhi

    V = np.ones_like(w2)
    W = np.full_like(w2, float(ell))
    nodes = np.zeros(len(w2), dtype=int)
    prev_W = W.copy()

    for i in range(len(r) - 1):
        h = r[i + 1] - r[i]
        c12_i = base12[i] + w2 * coeff_w[i]
        c12_ip = base12[i + 1] + w2 * coeff_w[i + 1]
        m12 = 0.5 * (c12_i + c12_ip)
        m11 = 0.5 * (a11[i] + a11[i + 1]); m21 = 0.5 * (a21[i] + a21[i + 1]); m22 = 0.5 * (a22[i] + a22[i + 1])

        k1w = a11[i] * W + c12_i * V; k1v = a21[i] * W + a22[i] * V
        w_2 = W + 0.5 * h * k1w; v_2 = V + 0.5 * h * k1v
        k2w = m11 * w_2 + m12 * v_2; k2v = m21 * w_2 + m22 * v_2
        w_3 = W + 0.5 * h * k2w; v_3 = V + 0.5 * h * k2v
        k3w = m11 * w_3 + m12 * v_3; k3v = m21 * w_3 + m22 * v_3
        w_4 = W + h * k3w; v_4 = V + h * k3v
        k4w = a11[i + 1] * w_4 + c12_ip * v_4; k4v = a21[i + 1] * w_4 + a22[i + 1] * v_4

        W += (h / 6.0) * (k1w + 2.0 * k2w + 2.0 * k3w + k4w)
        V += (h / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        nodes += (W * prev_W < 0.0)
        prev_W = W.copy()
    bc = w2 * np.exp(-2.0 * Phi[-1]) * V - (dPhi[-1] / r[-1]) * np.exp(-Lam[-1]) * W
    return bc, nodes


def solve_cowling_fmode(bg, ell=2, omega2_min=2e-4, omega2_max=0.025, n_scan=55):
    grid = np.linspace(omega2_min, omega2_max, n_scan)
    vals, nds = _shoot_cowling_vec(grid, bg, ell=ell)
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] <= 0.0 and nds[i] == 0:
            w2_f = brentq(lambda w: float(_shoot_cowling_vec(w, bg, ell=ell)[0][0]), grid[i], grid[i + 1], xtol=1e-12)
            return dict(omega2=w2_f, f_kHz=KM_INV_TO_KHZ * np.sqrt(w2_f))
    raise RuntimeError(f"Cowling l={ell} f-mode not bracketed in [{omega2_min}, {omega2_max}]")


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    print("=" * 80)
    print("PC-003733 VERIFICATION SUITE: FINITE-T UNIFIED HADRON-QUARK CROSSOVER EOS")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # SECTION 1: MICROSCOPIC CALIBRATION, MESON CONDENSATES & PION THRESHOLDS
    # -------------------------------------------------------------------------
    p_H = calibrate_rmf(n0_fm3=0.16, E0_MeV=-16.0, mstar_ratio=0.68, K0_MeV=235.0,
                        S0_MeV=31.5, L_MeV=44.0, zeta=0.038)
    p_Q = njl_params(H_ratio=1.15, GV_ratio=0.65, B0_MeVfm3=0.0)
    qhc = UnifiedQHC(p_H=p_H, p_Q=p_Q, nc_fm3=4.2 * 0.16, Gamma_ln=0.24, Lam0=450.0, alpha_pi=0.35)
    qhc_had = UnifiedQHC(p_H=p_H, p_Q=p_Q, pure_hadronic=True, alpha_pi=0.35)
    qhc_rigid = UnifiedQHC(p_H=p_H, p_Q=p_Q, nc_fm3=4.2 * 0.16, Gamma_ln=0.24, Lam0=np.inf, alpha_pi=0.35)
    qhc_unp = UnifiedQHC(p_H=p_H, p_Q=p_Q, nc_fm3=4.2 * 0.16, Gamma_ln=0.24, Lam0=450.0, alpha_pi=0.35, force_unpaired=True)
    qhc_nopi = UnifiedQHC(p_H=p_H, p_Q=p_Q, nc_fm3=4.2 * 0.16, Gamma_ln=0.24, Lam0=450.0, alpha_pi=0.35, include_pions=False)

    print("\n[1] MICROSCOPIC CALIBRATION, VACUUM STABILITY & MESON CONDENSATES")
    print(f"  RMF couplings: g_s={p_H['g_s']:.5f}, g_w={p_H['g_w']:.5f}, g_r={p_H['g_r']:.5f}, "
          f"kappa={p_H['kappa']:.5f} MeV, lam={p_H['lam']:+.6f}, zeta={p_H['zeta']:.4f}, Lambda_V={p_H['Lambda_V']:.5f}")
    assert p_H["lam"] > 0.0, "Quartic scalar coupling must be positive for global stability"

    sat_H = solve_hadronic(0.16, 0.0, 0.5, p_H)
    dn, dY = 1e-4, 1e-3
    K0_chk = 9.0 * (solve_hadronic(0.16 + dn, 0.0, 0.5, p_H)["P"] - solve_hadronic(0.16 - dn, 0.0, 0.5, p_H)["P"]) / (2 * dn)
    S0_chk = (solve_hadronic(0.16, 0.0, 0.5 + dY, p_H)["e"] - 2 * sat_H["e"] + solve_hadronic(0.16, 0.0, 0.5 - dY, p_H)["e"]) / (8 * dY**2)
    def _S(nb):
        return (solve_hadronic(nb, 0.0, 0.5 + dY, p_H)["e"] - 2 * solve_hadronic(nb, 0.0, 0.5, p_H)["e"]
                + solve_hadronic(nb, 0.0, 0.5 - dY, p_H)["e"]) / (8 * dY**2)
    L_chk = 3.0 * 0.16 * (_S(0.16 + dn) - _S(0.16 - dn)) / (2 * dn)
    print(f"  RMF saturation: E0/A={sat_H['e']-M_N:.6f} MeV, P(n0)={sat_H['P']:.2e} MeV/fm^3, "
          f"M*/M={sat_H['Mstar']/M_N:.6f}, K0={K0_chk:.4f} MeV, S0={S0_chk:.4f} MeV, L={L_chk:.4f} MeV")
    assert abs((sat_H["e"] - M_N) + 16.0) < 1e-5 and abs(sat_H["P"]) < 1e-10
    assert abs(K0_chk - 235.0) < 1e-2 and abs(S0_chk - 31.5) < 1e-2 and abs(L_chk - 44.0) < 1e-2

    sat_QHC = qhc.eval(0.16, 0.0, 0.5)
    print(f"  Unified QHC-T at n0 (Ye=0.5, bar): w0={sat_QHC['w0']:.5f}, chi={sat_QHC['chi']:.5f}, "
          f"E0/A={sat_QHC['f_bar']-M_N:.4f} MeV, P_bar={sat_QHC['P_bar']:.4f} MeV/fm^3")

    vac = qhc.vac_Q
    nb_bw = [0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
    fQ_min_0 = min(solve_njl_2sc(nb * 0.16, 0.0, 0.00, p_Q, vac)["f"] for nb in nb_bw)
    fQ_min_05 = min(solve_njl_2sc(nb * 0.16, 0.0, 0.05, p_Q, vac)["f"] for nb in nb_bw)
    print(f"  NJL vacuum: Mu_vac={vac['Mu_vac']:.3f} MeV, Ms_vac={vac['Ms_vac']:.3f} MeV, f_pi={vac['f_pi']:.3f} MeV, "
          f"(-<uu>)^(1/3)={(-vac['su_vac'])**(1/3):.2f} MeV, d2Om/dD2_vac={vac['d2Om_dD2_vac']:.1f} > 0")
    print(f"  Bodmer-Witten check: min f_Q(T=0, Ye=0.00) = {fQ_min_0:.2f} MeV, "
          f"min f_Q(T=0, Ye=0.05) = {fQ_min_05:.2f} MeV > 930.4 MeV (Fe-56 stable)")
    assert vac["d2Om_dD2_vac"] > 0.0 and fQ_min_0 > 930.4 and fQ_min_05 > 930.4

    # Meson condensates & s-wave pi- condensation threshold analysis
    n_pi_bare = brentq(lambda nb: abs(qhc_had.solve_beta_eq(nb, 0.0)["mu_Q"]) - M_PI, 0.16, 0.80, xtol=1e-4)
    n_pi_rho = brentq(lambda nb: abs(qhc_had.solve_beta_eq(nb, 0.0)["H"]["mu_Q_eff"]) - M_PI, 0.16, 1.20, xtol=1e-4)
    max_pi_ratio_slice = 0.0
    print("  Hadronic meson condensates (Phi=g_s*sigma, V=g_w*omega_0, b=g_r*rho_0) & pion sector at Ye=0.10:")
    for nb_n0 in [2.0, 4.0]:
        for T in [0.0, 50.0, 100.0]:
            h = solve_hadronic(nb_n0 * 0.16, T, 0.10, p_H, alpha_pi=0.35, include_pions=True)
            ratio = abs(h["mu_Q_eff"]) / h["m_pi_eff"]
            max_pi_ratio_slice = max(max_pi_ratio_slice, ratio)
            print(f"    nB={nb_n0:.1f}n0 T={T:5.1f}: M*={h['Mstar']:5.1f} Phi={h['Phi']:5.1f} V={h['V']:5.1f} b={h['b']:+6.1f} MeV | "
                  f"m_pi*={h['m_pi_eff']:5.1f} |mu_pi*|={abs(h['mu_Q_eff']):5.1f} (ratio={ratio:.3f}) Ypi={h['Y_pi_net']:+.4f}")
    print(f"  s-wave pi- condensation onset (cold beta-eq): bare m_pi -> {n_pi_bare/0.16:.2f} n0; "
          f"with universal rho repulsion only -> {n_pi_rho/0.16:.2f} n0; "
          f"with rho+sigma (alpha_pi=0.35) -> suppressed (2-4n0, Ye=0.10 slice max |mu_pi*|/m_pi* = {max_pi_ratio_slice:.3f} < 1)")
    assert max_pi_ratio_slice < 0.70

    # -------------------------------------------------------------------------
    # SECTION 2: 3D THERMODYNAMIC CONSISTENCY, STABILITY & CAUSALITY AUDIT
    # -------------------------------------------------------------------------
    t2 = time.time()
    nB_grid = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.0]) * 0.16
    T_grid = np.array([1.0, 15.0, 35.0, 55.0, 75.0, 90.0, 100.0])
    Ye_grid = np.array([0.05, 0.15, 0.30, 0.45])
    Nn, NT, NY = len(nB_grid), len(T_grid), len(Ye_grid)

    P_tab = np.zeros((Nn, NT, NY))
    eps_tab = np.zeros((Nn, NT, NY))
    s_tab = np.zeros((Nn, NT, NY))
    mu_tot_tab = np.zeros((Nn, NT, NY))
    max_eul_grid = 0.0
    max_s_T0 = 0.0
    max_pi_ratio_3d = 0.0
    max_pi_loc_3d = None

    for iY, Ye in enumerate(Ye_grid):
        for iN, nb in enumerate(nB_grid):
            st0_chk = qhc.eval(nb, 0.0, Ye)
            max_s_T0 = max(max_s_T0, abs(st0_chk["s"]))
            r0 = abs(st0_chk["H"]["mu_Q_eff"]) / st0_chk["H"]["m_pi_eff"]
            if r0 > max_pi_ratio_3d:
                max_pi_ratio_3d = r0
                max_pi_loc_3d = (nb / 0.16, 0.0, Ye)
            gH, gQ = st0_chk["H"]["sol_x"], st0_chk["Q"]["sol_x"]
            for iT, T in enumerate(T_grid):
                st = qhc.eval(nb, T, Ye, gH, gQ)
                gH, gQ = st["H"]["sol_x"], st["Q"]["sol_x"]
                P_tab[iN, iT, iY] = st["P"]
                eps_tab[iN, iT, iY] = st["eps"]
                s_tab[iN, iT, iY] = st["s"]
                mu_tot_tab[iN, iT, iY] = st["mu_Q"] + st["mu_e"]
                eul_lhs = st["eps"] + st["P"]
                eul_rhs = (T * st["s"] + st["mu_B"] + (st["mu_Q"] + st["mu_e"]) * Ye) * nb
                max_eul_grid = max(max_eul_grid, abs(eul_lhs - eul_rhs) / eul_lhs)
                rT = abs(st["H"]["mu_Q_eff"]) / st["H"]["m_pi_eff"]
                if rT > max_pi_ratio_3d:
                    max_pi_ratio_3d = rT
                    max_pi_loc_3d = (nb / 0.16, T, Ye)

    dP_dn_tab = np.gradient(P_tab, nB_grid, axis=0)
    dP_dT_tab = np.gradient(P_tab, T_grid, axis=1)
    ds_dT_tab = np.gradient(s_tab, T_grid, axis=1)
    dmu_dY_tab = np.gradient(mu_tot_tab, Ye_grid, axis=2)
    cv_tab = T_grid[None, :, None] * ds_dT_tab
    cs2_ad_tab = (nB_grid[:, None, None] * (dP_dn_tab + (T_grid[None, :, None] / (nB_grid[:, None, None]**2 * cv_tab)) * dP_dT_tab**2)) / (eps_tab + P_tab)

    min_cv, min_dPdn, min_dmuY = float(np.min(cv_tab)), float(np.min(dP_dn_tab)), float(np.min(dmu_dY_tab))
    min_cs2, max_cs2 = float(np.min(cs2_ad_tab)), float(np.max(cs2_ad_tab))

    # Verify NJL paired fast-path never selects a metastable branch across representative 3D points
    fp_pts = [(nb_n0, T_, Ye_) for nb_n0 in (1.0, 2.0, 4.0, 6.0, 8.0)
              for T_ in (0.0, 35.0, 70.0, 74.9) for Ye_ in (0.05, 0.30)]
    fp_bad = 0
    for (nb_n0, T_, Ye_) in fp_pts:
        nb_ = nb_n0 * 0.16
        st_seed = solve_njl_2sc(nb_, max(0.0, T_ - 5.0), Ye_, p_Q, vac)
        st_fp = solve_njl_2sc(nb_, T_, Ye_, p_Q, vac, guess=st_seed["sol_x"])
        st_unp_chk = solve_njl_2sc(nb_, T_, Ye_, p_Q, vac, force_unpaired=True)
        if st_fp["f"] > st_unp_chk["f"] + 1e-6:
            fp_bad += 1
    assert fp_bad == 0, f"NJL fast-path picked metastable branch on {fp_bad} points"

    # High-precision central-difference Maxwell relations & fine-step stability/causality on 12 diverse 3D points
    max_eul_m = max_M1 = max_M2 = max_M3 = 0.0
    fine_stab_records = []
    maxwell_pts = [
        (0.5, 20.0, 0.10), (1.0, 30.0, 0.10), (1.5, 50.0, 0.25), (2.0, 40.0, 0.15),
        (3.0, 60.0, 0.10), (3.5, 50.0, 0.10), (4.0, 70.0, 0.08), (4.0, 98.0, 0.10),
        (4.5, 60.0, 0.30), (6.0, 80.0, 0.15), (7.0, 95.0, 0.25), (8.0, 100.0, 0.45),
    ]
    for (nb_n0, T, Ye) in maxwell_pts:
        nb = nb_n0 * 0.16
        st = qhc.eval(nb, T, Ye)
        gH, gQ = st["H"]["sol_x"], st["Q"]["sol_x"]
        dn_, dT_, dY_ = 2e-4 * nb, 2e-3 * T, 2e-4
        snp = qhc.eval(nb + dn_, T, Ye, gH, gQ); snm = qhc.eval(nb - dn_, T, Ye, gH, gQ)
        sTp = qhc.eval(nb, T + dT_, Ye, gH, gQ); sTm = qhc.eval(nb, T - dT_, Ye, gH, gQ)
        sYp = qhc.eval(nb, T, Ye + dY_, gH, gQ); sYm = qhc.eval(nb, T, Ye - dY_, gH, gQ)
        dP_dn = (snp["P"] - snm["P"]) / (2 * dn_)
        dP_dT = (sTp["P"] - sTm["P"]) / (2 * dT_); ds_dn = (snp["s"] - snm["s"]) / (2 * dn_)
        cv_pt = T * (sTp["s"] - sTm["s"]) / (2 * dT_)
        m1 = abs(dP_dT + nb**2 * ds_dn) / max(abs(dP_dT), nb**2 * abs(ds_dn), 0.1)
        ds_dY = (sYp["s"] - sYm["s"]) / (2 * dY_)
        dmu_dT = ((sTp["mu_Q"] + sTp["mu_e"]) - (sTm["mu_Q"] + sTm["mu_e"])) / (2 * dT_)
        m2 = abs(ds_dY + dmu_dT) / max(abs(ds_dY), abs(dmu_dT), 0.5)
        dP_dY = (sYp["P"] - sYm["P"]) / (2 * dY_)
        dmu_dn = ((snp["mu_Q"] + snp["mu_e"]) - (snm["mu_Q"] + snm["mu_e"])) / (2 * dn_)
        m3 = abs(dP_dY - nb**2 * dmu_dn) / max(abs(dP_dY), nb**2 * abs(dmu_dn), 1.0)
        dmu_dY_pt = ((sYp["mu_Q"] + sYp["mu_e"]) - (sYm["mu_Q"] + sYm["mu_e"])) / (2 * dY_)
        cs2_pt = nb * (dP_dn + (T / (nb**2 * cv_pt)) * dP_dT**2) / (st["eps"] + st["P"])
        fine_stab_records.append(dict(nb=nb, nb_n0=nb_n0, T=T, Ye=Ye, dPdn=dP_dn, cv=cv_pt, dmuY=dmu_dY_pt, cs2=cs2_pt))
        eul = abs((st["eps"] + st["P"]) - (T * st["s"] + st["mu_B"] + (st["mu_Q"] + st["mu_e"]) * Ye) * nb) / (st["eps"] + st["P"])
        max_eul_m = max(max_eul_m, eul); max_M1 = max(max_M1, m1); max_M2 = max(max_M2, m2); max_M3 = max(max_M3, m3)

    # Targeted fine-step central-difference probes at low-density boundary (incl. 0.08 fm^-3, 1 MeV, Ye=0.05) and stiff core
    boundary_probe_pts = [
        (0.5, 1.0, 0.05), (0.5, 1.0, 0.10), (0.5, 1.0, 0.15), (0.5, 1.0, 0.30), (0.5, 1.0, 0.45),
        (0.5, 0.0, 0.10), (4.0, 1.0, 0.30), (4.0, 0.0, 0.30),
    ]
    probe_08_1_005 = None
    for (nb_n0, T, Ye) in boundary_probe_pts:
        nb = nb_n0 * 0.16
        st = qhc.eval(nb, T, Ye)
        gH, gQ = st["H"]["sol_x"], st["Q"]["sol_x"]
        dn_, dY_ = 2e-4 * nb, 2e-4
        snp = qhc.eval(nb + dn_, T, Ye, gH, gQ); snm = qhc.eval(nb - dn_, T, Ye, gH, gQ)
        sYp = qhc.eval(nb, T, Ye + dY_, gH, gQ); sYm = qhc.eval(nb, T, Ye - dY_, gH, gQ)
        dP_dn = (snp["P"] - snm["P"]) / (2 * dn_)
        dmu_dY_pt = ((sYp["mu_Q"] + sYp["mu_e"]) - (sYm["mu_Q"] + sYm["mu_e"])) / (2 * dY_)
        if T > 0.1:
            dT_ = 2e-3 * T
            sTp = qhc.eval(nb, T + dT_, Ye, gH, gQ); sTm = qhc.eval(nb, T - dT_, Ye, gH, gQ)
            dP_dT = (sTp["P"] - sTm["P"]) / (2 * dT_)
            cv_pt = T * (sTp["s"] - sTm["s"]) / (2 * dT_)
            cs2_pt = nb * (dP_dn + (T / (nb**2 * cv_pt)) * dP_dT**2) / (st["eps"] + st["P"])
        else:
            cv_pt = 0.0
            cs2_pt = nb * dP_dn / (st["eps"] + st["P"])
        rec = dict(nb=nb, nb_n0=nb_n0, T=T, Ye=Ye, dPdn=dP_dn, cv=cv_pt, dmuY=dmu_dY_pt, cs2=cs2_pt)
        fine_stab_records.append(rec)
        if abs(nb - 0.08) < 1e-9 and abs(T - 1.0) < 1e-9 and abs(Ye - 0.05) < 1e-9:
            probe_08_1_005 = rec

    min_dPdn_fine_rec = min(fine_stab_records, key=lambda r: r["dPdn"])
    min_dPdn_fine_Tpos = min([r for r in fine_stab_records if r["T"] > 0.0], key=lambda r: r["dPdn"])
    min_cv_fine_rec = min([r for r in fine_stab_records if r["T"] > 0.0], key=lambda r: r["cv"])
    min_dmuY_fine_rec = min(fine_stab_records, key=lambda r: r["dmuY"])
    min_cs2_fine_rec = min(fine_stab_records, key=lambda r: r["cs2"])
    max_cs2_fine_rec = max(fine_stab_records, key=lambda r: r["cs2"])
    max_cs2_fine_Tpos = max([r for r in fine_stab_records if r["T"] > 0.0], key=lambda r: r["cs2"])

    # All three Maxwell relations in neutrino-trapped (nB, T, YL) ensemble across 3 diverse points
    max_m1_trap = max_m2_trap = max_m3_trap = 0.0
    trap_pts = [(2.0, 40.0, 0.30), (3.5, 50.0, 0.30), (5.0, 60.0, 0.15)]
    for (nb_n0_t, T_t, YL_t) in trap_pts:
        nb_t = nb_n0_t * 0.16
        dn_t, dT_t, dYL_t = 2e-4 * nb_t, 2e-3 * T_t, 2e-4
        t_np = qhc.solve_trapped_eq(nb_t + dn_t, T_t, YL_t); t_nm = qhc.solve_trapped_eq(nb_t - dn_t, T_t, YL_t)
        t_Tp = qhc.solve_trapped_eq(nb_t, T_t + dT_t, YL_t); t_Tm = qhc.solve_trapped_eq(nb_t, T_t - dT_t, YL_t)
        t_Lp = qhc.solve_trapped_eq(nb_t, T_t, YL_t + dYL_t); t_Lm = qhc.solve_trapped_eq(nb_t, T_t, YL_t - dYL_t)
        dP_dT_t = (t_Tp["P"] - t_Tm["P"]) / (2 * dT_t)
        ds_dn_t = (t_np["s"] - t_nm["s"]) / (2 * dn_t)
        m1_t = abs(dP_dT_t + nb_t**2 * ds_dn_t) / max(abs(dP_dT_t), nb_t**2 * abs(ds_dn_t), 0.1)
        ds_dL_t = (t_Lp["s"] - t_Lm["s"]) / (2 * dYL_t)
        dmu_dT_t = (t_Tp["mu_nue"] - t_Tm["mu_nue"]) / (2 * dT_t)
        m2_t = abs(ds_dL_t + dmu_dT_t) / max(abs(ds_dL_t), abs(dmu_dT_t), 0.5)
        dP_dL_t = (t_Lp["P"] - t_Lm["P"]) / (2 * dYL_t)
        dmu_dn_t = (t_np["mu_nue"] - t_nm["mu_nue"]) / (2 * dn_t)
        m3_t = abs(dP_dL_t - nb_t**2 * dmu_dn_t) / max(abs(dP_dL_t), nb_t**2 * abs(dmu_dn_t), 1.0)
        max_m1_trap = max(max_m1_trap, m1_t)
        max_m2_trap = max(max_m2_trap, m2_t)
        max_m3_trap = max(max_m3_trap, m3_t)

    print(f"\n[2] 3D THERMODYNAMIC AUDIT ({Nn*NT*NY} grid pts + {len(fine_stab_records)} fine-step pts in {time.time()-t2:.1f} s)")
    print(f"  Third Law check: max |s(T=0)| = {max_s_T0:.2e}")
    print(f"  Sampled 3D pion bound (384 sampled pts incl. T=0): max |mu_pi*|/m_pi* = {max_pi_ratio_3d:.4f} < 1 "
          f"at (nB={max_pi_loc_3d[0]:.1f}n0, T={max_pi_loc_3d[1]:.1f}, Ye={max_pi_loc_3d[2]:.2f})")
    print(f"  NJL paired fast-path global-minimum audit: {len(fp_pts)} pts checked, {fp_bad} metastable returns")
    print(f"  Coarse-grid np.gradient stability (336 finite-T grid pts; boundary uses one-sided dn=0.08 fm^-3): "
          f"min(c_v) = {min_cv:.5f} > 0, min(dP/dnB) = {min_dPdn:.2f} MeV > 0, min(dmu/dYe) = {min_dmuY:.1f} MeV > 0")
    print(f"  Coarse-grid np.gradient causality (336 finite-T grid pts): cs2_ad in [{min_cs2:.5f}, {max_cs2:.5f}] in (0, 1)")
    print(f"  Fine central-diff check at (0.08 fm^-3, 1.0 MeV, Ye=0.05) [dn=2e-4*nB]: "
          f"dP/dnB = {probe_08_1_005['dPdn']:.4f} MeV ({probe_08_1_005['dPdn']:.2f} MeV, well below 25.05 MeV coarse min), "
          f"c_v = {probe_08_1_005['cv']:.5f}, dmu/dYe = {probe_08_1_005['dmuY']:.2f} MeV, cs2_ad = {probe_08_1_005['cs2']:.6f}")
    print(f"  Fine central-diff sampled probes ({len(fine_stab_records)} pts): "
          f"min(dP/dnB) = {min_dPdn_fine_rec['dPdn']:.4f} MeV at ({min_dPdn_fine_rec['nb']:.2f} fm^-3, T={min_dPdn_fine_rec['T']:.1f}, Ye={min_dPdn_fine_rec['Ye']:.2f}) "
          f"[{min_dPdn_fine_Tpos['dPdn']:.4f} MeV at T={min_dPdn_fine_Tpos['T']:.1f}, Ye={min_dPdn_fine_Tpos['Ye']:.2f}]; "
          f"min(c_v, T>0) = {min_cv_fine_rec['cv']:.5f} at ({min_cv_fine_rec['nb_n0']:.1f}n0, T={min_cv_fine_rec['T']:.1f}, Ye={min_cv_fine_rec['Ye']:.2f}); "
          f"min(dmu/dYe) = {min_dmuY_fine_rec['dmuY']:.2f} MeV at ({min_dmuY_fine_rec['nb']:.2f} fm^-3, T={min_dmuY_fine_rec['T']:.1f}, Ye={min_dmuY_fine_rec['Ye']:.2f}); "
          f"cs2_ad in [{min_cs2_fine_rec['cs2']:.6f}, {max_cs2_fine_rec['cs2']:.5f}] "
          f"(T>0 max {max_cs2_fine_Tpos['cs2']:.5f} at {max_cs2_fine_Tpos['nb_n0']:.1f}n0, T={max_cs2_fine_Tpos['T']:.1f}, Ye={max_cs2_fine_Tpos['Ye']:.2f})")
    print("  Note: Stability and causality checks apply strictly to these sampled diagnostics (and barotropic tables), not as a global proof.")
    print(f"  Euler identity: max err (336 pts) = {max_eul_grid:.2e}, (12 Maxwell pts) = {max_eul_m:.2e}")
    print(f"  Maxwell (nB,T,Ye, 12 pts): max M1 = {max_M1:.2e}, M2 = {max_M2:.2e}, M3 = {max_M3:.2e}")
    print(f"  Maxwell (trapped nB,T,YL, 3 pts): max M1_trap = {max_m1_trap:.2e}, M2_trap = {max_m2_trap:.2e}, M3_trap = {max_m3_trap:.2e}")
    assert max_s_T0 == 0.0 and max_pi_ratio_3d < 0.90
    assert min_cv > 0 and min_dPdn > 0 and min_dmuY > 0 and 0 < min_cs2 and max_cs2 < 1.0
    assert probe_08_1_005 is not None and abs(probe_08_1_005["dPdn"] - 8.2625) < 0.01
    assert (min_dPdn_fine_rec["dPdn"] > 0.0 and min_cv_fine_rec["cv"] > 0.0 and min_dmuY_fine_rec["dmuY"] > 0.0
            and 0.0 < min_cs2_fine_rec["cs2"] and max_cs2_fine_rec["cs2"] < 1.0)
    assert max_eul_grid < 1e-8 and max_eul_m < 1e-12 and max(max_M1, max_M2, max_M3) < 5e-5
    assert max(max_m1_trap, max_m2_trap, max_m3_trap) < 5e-5

    # -------------------------------------------------------------------------
    # SECTION 3: MICROPHYSICS OF THERMAL EXCITATIONS & NEUTRINO TRAPPING
    # -------------------------------------------------------------------------
    print("\n[3A] 3D MICROSCOPIC EFFECTIVE THERMAL INDEX Gamma_th(nB, T, Ye=0.10)")
    for nb_n0 in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0]:
        nb = nb_n0 * 0.16
        st0 = qhc.eval(nb, 0.0, 0.10)
        vals = []
        for T in [20.0, 40.0, 60.0, 80.0, 100.0]:
            st = qhc.eval(nb, T, 0.10, st0["H"]["sol_x"], st0["Q"]["sol_x"])
            Gth = 1.0 + (st["P"] - st0["P"]) / (st["eps"] - st0["eps"])
            vals.append(f"T={T:3.0f}:{Gth:.3f}(chi={st['chi']:.2f},D={st['Q']['Delta']:3.0f})")
        print(f"  nB={nb_n0:3.1f}n0 (chi0={st0['chi']:.2f}, D0={st0['Q']['Delta']:5.1f}, M*0={st0['H']['Mstar']:5.1f}): " + " | ".join(vals))

    print("\n[3B] BCS DIQUARK MELTING Tc, SPECIFIC-HEAT JUMP & QUARK PAULI UNBLOCKING (Ye=0.10)")
    # Widened bracket at 2.0 n0: (60.0, 85.0) so upper bound is strictly in the unpaired phase (Delta=0)
    for nb_n0, (tlo, thi) in [(2.0, (60.0, 85.0)), (4.0, (82.0, 95.0)), (6.0, (88.0, 102.0))]:
        nb = nb_n0 * 0.16
        D0 = qhc.eval(nb, 0.0, 0.10)["Q"]["Delta"]
        D_lo = solve_njl_2sc(nb, tlo, 0.10, p_Q, vac)["Delta"]
        D_hi = solve_njl_2sc(nb, thi, 0.10, p_Q, vac)["Delta"]
        assert D_lo > 1.0 and D_hi == 0.0, f"Invalid Tc bracket [{tlo}, {thi}] at {nb_n0}n0: D_lo={D_lo}, D_hi={D_hi}"
        lo, hi = tlo, thi
        for _ in range(25):
            tm = 0.5 * (lo + hi)
            if solve_njl_2sc(nb, tm, 0.10, p_Q, vac)["Delta"] > 1e-2:
                lo = tm
            else:
                hi = tm
        Tc = 0.5 * (lo + hi)
        dTc = 0.25
        cvQ_m = (Tc - 0.1) * (solve_njl_2sc(nb, Tc - 0.1, 0.10, p_Q, vac)["s"] - solve_njl_2sc(nb, Tc - 0.1 - dTc, 0.10, p_Q, vac)["s"]) / dTc
        cvQ_p = (Tc + 0.2) * (solve_njl_2sc(nb, Tc + 0.2 + dTc, 0.10, p_Q, vac)["s"] - solve_njl_2sc(nb, Tc + 0.2, 0.10, p_Q, vac)["s"]) / dTc
        assert solve_njl_2sc(nb, Tc - 0.1, 0.10, p_Q, vac)["Delta"] > 0.0
        assert solve_njl_2sc(nb, Tc + 0.2, 0.10, p_Q, vac)["Delta"] == 0.0
        print(f"  nB={nb_n0:.1f}n0: Delta(0)={D0:.2f} MeV, Tc={Tc:.2f} MeV, Tc/Delta(0)={Tc/D0:.4f}, "
              f"cvQ(Tc-)={cvQ_m:.3f}, cvQ(Tc+)={cvQ_p:.3f}, jump={(cvQ_m-cvQ_p)/cvQ_p:+.3f}")
        assert cvQ_m > cvQ_p > 0.0

    nb4 = 4.0 * 0.16
    print("  Thermal evolution at nB=4.0 n0, Ye=0.10:")
    for T in [0.0, 30.0, 60.0, 80.0, 90.0, 100.0]:
        st = qhc.eval(nb4, T, 0.10)
        print(f"    T={T:5.1f} MeV: Mu={st['Q']['Mu']:5.2f}, Ms={st['Q']['Ms']:5.1f}, Delta={st['Q']['Delta']:6.2f}, "
              f"Ys={st['Q']['Y_s']:.3f}, M*={st['H']['Mstar']:5.1f}, Ypi={st['H']['Y_pi_net']:+.4f}, chi={st['chi']:.4f}")

    print("\n[3C] SECOND-LAW THERMAL DECONFINEMENT SHIFT n_{1/2}(T) (chi=0.50, Ye=0.10)")
    n_half_vals = {}
    for T in [0.0, 30.0, 50.0, 70.0, 85.0, 100.0]:
        n_half = brentq(lambda nb: qhc.eval(nb, T, 0.10)["chi"] - 0.50, 0.20, 1.30, xtol=1e-5)
        n_half_vals[T] = n_half / 0.16
        print(f"  T={T:5.1f} MeV: n_{{1/2}} = {n_half/0.16:.3f} n0 ({n_half:.4f} fm^-3), w0(n_{{1/2}})={qhc.eval(n_half, T, 0.10)['w0']:.3f}")
    assert n_half_vals[100.0] < n_half_vals[0.0] - 0.40

    print("\n[3D] MICROPHYSICAL ABLATION AT nB=4.0 n0, Ye=0.10 (T=60 & 85 MeV)")
    for T in [60.0, 85.0]:
        print(f"  --- T = {T:.0f} MeV ---")
        for label, mod in [("Full QHC-T (Lam0=450, 2SC, pions)", qhc),
                           ("Rigid percolation (Lam0=inf)", qhc_rigid),
                           ("Unpaired NJL (H=0, Delta=0)", qhc_unp),
                           ("No thermal pions", qhc_nopi),
                           ("Pure hadronic RMF+pions", qhc_had)]:
            s0 = mod.eval(nb4, 0.0, 0.10)
            sT = mod.eval(nb4, T, 0.10)
            Pth, eth = sT["P"] - s0["P"], sT["eps"] - s0["eps"]
            print(f"    {label:35s} | Pth={Pth:+7.2f} eth={eth:6.2f} Gth={1.0+Pth/eth:.3f} s={sT['s']:.3f} chi={sT['chi']:.3f}")

    print("\n[3E] NEUTRINO-TRAPPED (YL=0.15, 0.30) vs NEUTRINO-FREE BETA-EQ AT T=50 MeV")
    for nb_n0 in [1.0, 2.0, 3.5, 5.0]:
        nb = nb_n0 * 0.16
        sb = qhc.solve_beta_eq(nb, 50.0); sb0 = qhc.solve_beta_eq(nb, 0.0)
        s15 = qhc.solve_trapped_eq(nb, 50.0, 0.15); s15_0 = qhc.solve_trapped_eq(nb, 0.0, 0.15)
        s30 = qhc.solve_trapped_eq(nb, 50.0, 0.30); s30_0 = qhc.solve_trapped_eq(nb, 0.0, 0.30)
        Gb = 1.0 + (sb["P"] - sb0["P"]) / (sb["eps"] - sb0["eps"])
        G15 = 1.0 + (s15["P"] - s15_0["P"]) / (s15["eps"] - s15_0["eps"])
        G30 = 1.0 + (s30["P"] - s30_0["P"]) / (s30["eps"] - s30_0["eps"])
        print(f"  nB={nb_n0:3.1f}n0 | beta-eq: Ye={sb['Ye']:.3f} P={sb['P']:5.1f} D={sb['Q']['Delta']:5.1f} Gth={Gb:.3f} | "
              f"YL=0.15: Ye={s15['Ye']:.3f} Ynu={s15['Y_nue']:.3f} P={s15['P']:5.1f} D={s15['Q']['Delta']:5.1f} Gth={G15:.3f} | "
              f"YL=0.30: Ye={s30['Ye']:.3f} Ynu={s30['Y_nue']:.3f} P={s30['P']:5.1f} D={s30['Q']['Delta']:5.1f} Gth={G30:.3f}")

    # -------------------------------------------------------------------------
    # SECTION 4: GR PULSATIONS, COLD PULSARS & STATIC HOT-SEQUENCE COMPARISONS
    # -------------------------------------------------------------------------
    print("\n[4A] ANALYTIC VERIFICATION OF RELATIVISTIC COWLING l=2 SOLVER (NEWTONIAN LIMIT)")
    R_t, M_t = 10.0, 1e-3
    r_t = np.concatenate([np.geomspace(1e-4, 0.5, 50, endpoint=False), np.linspace(0.5, R_t, 260)])
    eps_t = 3.0 * M_t / (4.0 * np.pi * R_t**3)
    m_t = (4.0 * np.pi / 3.0) * eps_t * r_t**3
    P_t = 0.5 * (4.0 * np.pi / 3.0) * eps_t**2 * (R_t**2 - r_t**2) + 1e-15
    dPhi_t = (M_t / R_t**3) * r_t
    Phi_t = 0.5 * (M_t / R_t**3) * (r_t**2 - 3.0 * R_t**2)
    Lam_t = -0.5 * np.log(1.0 - 2.0 * m_t / r_t)
    bg_newt = dict(R=R_t, M_km=M_t, r=r_t, m=m_t, P=P_t, eps=np.full_like(r_t, eps_t),
                   cs2=np.full_like(r_t, 1e8), Phi=Phi_t, Lam=Lam_t, dPhi=dPhi_t, dP=-eps_t * dPhi_t)
    w2_exact = 2.0 * M_t / R_t**3
    res_newt = solve_cowling_fmode(bg_newt, ell=2, omega2_min=0.1 * w2_exact, omega2_max=3.0 * w2_exact)
    rel_newt = abs(res_newt["omega2"] - w2_exact) / w2_exact
    print(f"  Uniform incompressible sphere (C=1e-4): omega2_num={res_newt['omega2']:.6e}, analytic={w2_exact:.6e}, rel_err={rel_newt:.2e}")
    assert rel_newt < 1e-3

    t4 = time.time()
    n_core = np.concatenate([np.linspace(0.08, 0.24, 9, endpoint=False), np.linspace(0.24, 1.44, 30)])

    def env_taper(nb):
        return 0.5 * (1.0 + np.tanh((nb - 0.115) / 0.030))

    def T_shock_profile(nb):
        x = nb / 0.16
        return (65.0 * np.exp(-0.5 * ((x - 2.5) / 1.4)**2)
                + 42.0 / (1.0 + np.exp(-(x - 3.5) / 0.8))) * env_taper(nb)

    # Exact continuous peak of the shock-heated temperature profile
    res_sh_pk = minimize_scalar(lambda x_: -T_shock_profile(x_ * 0.16), bounds=(1.0, 6.0), method="bounded")
    x_shock_pk = float(res_sh_pk.x)
    T_shock_pk = float(-res_sh_pk.fun)

    def build_barotropic_eos(model, mode="cold", s_val=0.0, YL=None, n_grid=None):
        ng = n_core if n_grid is None else n_grid
        cache = {"H": None, "Q": None, "Ye": 0.04 if YL is None else 0.75 * YL, "T": 10.0}
        P_c = np.zeros_like(ng); eps_c = np.zeros_like(ng)
        T_c = np.zeros_like(ng); s_c = np.zeros_like(ng)
        Ye_c = np.zeros_like(ng); chi_c = np.zeros_like(ng)
        max_eul = 0.0
        for i, nb in enumerate(ng):
            if mode == "cold":
                st = model.solve_beta_eq(nb, 0.0, cache) if YL is None else model.solve_trapped_eq(nb, 0.0, YL, cache=cache)
            elif mode == "isentrope":
                s_loc = s_val * env_taper(nb)
                if i >= 2:
                    dT = (T_c[i - 1] - T_c[i - 2]) * (nb - ng[i - 1]) / (ng[i - 1] - ng[i - 2])
                    cache["T"] = float(np.clip(T_c[i - 1] + dT, 0.2, 130.0))
                st = model.solve_isentrope_point(nb, s_loc, YL=YL, T_guess=cache["T"], cache=cache, tol=5e-4)
            elif mode == "shock":
                T_loc = T_shock_profile(nb)
                st = model.solve_beta_eq(nb, T_loc, cache) if YL is None else model.solve_trapped_eq(nb, T_loc, YL, cache=cache)
            P_c[i], eps_c[i], T_c[i], s_c[i], Ye_c[i], chi_c[i] = st["P"], st["eps"], st["T"], st["s"], st["Ye"], st["chi"]
            if YL is not None:
                eul_lhs = st["eps"] + st["P"]
                eul_rhs = (st["T"] * st["s"] + st["mu_B"] + st["mu_nue"] * YL) * nb
                max_eul = max(max_eul, abs(eul_lhs - eul_rhs) / eul_lhs)
        n_all, P_all, eps_all, G_in = attach_crust(ng, P_c, eps_c)
        cs2_c = np.gradient(P_c, ng) / np.gradient(eps_c, ng)
        assert np.all(np.diff(P_c) > 0.0), f"Non-monotonic P in mode={mode}, s={s_val}, YL={YL}"
        assert np.all((cs2_c > 0.0) & (cs2_c < 1.0)), f"Causality violated in mode={mode}, s={s_val}, YL={YL}"
        return dict(n=n_all, P=P_all, eps=eps_all, n_core=ng, P_core=P_c, eps_core=eps_c,
                    T_core=T_c, s_core=s_c, Ye_core=Ye_c, chi_core=chi_c, G_in=G_in,
                    cs2_core=cs2_c, max_eul=max_eul)

    def build_hybrid_A(eos_cold_ref, eos_micro, Gamma_th):
        eps_th = np.maximum(eos_micro["eps_core"] - eos_cold_ref["eps_core"], 0.0)
        P_hyb = eos_cold_ref["P_core"] + (Gamma_th - 1.0) * eps_th
        eps_hyb = eos_cold_ref["eps_core"] + eps_th
        cs2_h = np.gradient(P_hyb, eos_cold_ref["n_core"]) / np.gradient(eps_hyb, eos_cold_ref["n_core"])
        assert np.all(np.diff(P_hyb) > 0.0) and np.all((cs2_h > 0.0) & (cs2_h < 1.0))
        n_all, P_all, eps_all, _ = attach_crust(eos_cold_ref["n_core"], P_hyb, eps_hyb)
        return dict(n=n_all, P=P_all, eps=eps_all, n_core=eos_cold_ref["n_core"], P_core=P_hyb, eps_core=eps_hyb)

    def build_hybrid_B(eos_cold_ref, eos_micro, Gamma_th, n_cal_fm3=0.16):
        idx_cal = np.argmin(np.abs(eos_cold_ref["n_core"] - n_cal_fm3))
        eps_th_cal = max(eos_micro["eps_core"][idx_cal] - eos_cold_ref["eps_core"][idx_cal], 0.0)
        K_th = eps_th_cal / (eos_cold_ref["n_core"][idx_cal]**Gamma_th * env_taper(eos_cold_ref["n_core"][idx_cal]))
        eps_th = K_th * (eos_cold_ref["n_core"]**Gamma_th) * env_taper(eos_cold_ref["n_core"])
        P_hyb = eos_cold_ref["P_core"] + (Gamma_th - 1.0) * eps_th
        eps_hyb = eos_cold_ref["eps_core"] + eps_th
        cs2_h = np.gradient(P_hyb, eos_cold_ref["n_core"]) / np.gradient(eps_hyb, eos_cold_ref["n_core"])
        assert np.all(np.diff(P_hyb) > 0.0) and np.all((cs2_h > 0.0) & (cs2_h < 1.0))
        n_all, P_all, eps_all, _ = attach_crust(eos_cold_ref["n_core"], P_hyb, eps_hyb)
        return dict(n=n_all, P=P_all, eps=eps_all, n_core=eos_cold_ref["n_core"], P_core=P_hyb, eps_core=eps_hyb)

    def analyze_sequence(eos, target_masses=(1.4, 1.8, 2.0, 2.15), compute_modes=True, compute_tidal_at=(1.4,)):
        logP, logeps, logn = np.log(eos["P"]), np.log(eos["eps"]), np.log(eos["n"])
        sp_le = PchipInterpolator(logP, logeps); sp_dle = sp_le.derivative()
        sp_Pn = PchipInterpolator(eos["n_core"], eos["P_core"])
        nc_grid = np.linspace(0.22, 1.38, 24)
        Ms = np.array([solve_tov_tidal(float(sp_Pn(nc_)), logP, logeps, sp_le, sp_dle, False)["M"] for nc_ in nc_grid])
        im = int(np.argmax(Ms))
        sp_M = CubicSpline(nc_grid, Ms)
        nc_max = brentq(sp_M.derivative(), nc_grid[max(0, im - 1)], nc_grid[min(len(nc_grid) - 1, im + 1)], xtol=1e-6)
        bg_max = solve_tov_profile(float(sp_Pn(nc_max)), logP, logeps, logn)
        Mmax, MBmax, Rmax, Cmax = bg_max["M"], bg_max["M_B"], bg_max["R"], bg_max["C"]

        mode_at_max = mode_unstable = None
        if compute_modes:
            mode_at_max = solve_radial_Fmode(bg_max, omega2_min=-0.005, omega2_max=0.005, n_scan=40)
            nc_unst = min(1.40, 1.15 * nc_max)
            bg_u = solve_tov_profile(float(sp_Pn(nc_unst)), logP, logeps, logn)
            mode_unstable = solve_radial_Fmode(bg_u, omega2_min=-0.012, omega2_max=0.002, n_scan=45)
            mode_unstable["M"] = bg_u["M"]
            mode_unstable["M_B"] = bg_u["M_B"]
            mode_unstable["R"] = bg_u["R"]
            mode_unstable["nc_n0"] = nc_unst / 0.16

        stars = {}
        for Mt in target_masses:
            if Mt >= Mmax - 1e-3 or Mt <= Ms[0]:
                continue
            i_s = np.where((nc_grid <= nc_max) & (Ms <= Mt))[0]
            if len(i_s) == 0:
                continue
            i0 = i_s[-1]
            nc_hi = nc_max if (i0 + 1 >= len(nc_grid) or nc_grid[i0 + 1] > nc_max) else nc_grid[i0 + 1]
            nc_star = brentq(lambda x: solve_tov_tidal(float(sp_Pn(x)), logP, logeps, sp_le, sp_dle, False)["M"] - Mt,
                             nc_grid[i0], nc_hi, xtol=1e-5)
            r_s = solve_tov_tidal(float(sp_Pn(nc_star)), logP, logeps, sp_le, sp_dle, compute_tidal=(Mt in compute_tidal_at))
            bg = solve_tov_profile(float(sp_Pn(nc_star)), logP, logeps, logn)
            entry = dict(M=bg["M"], M_B=bg["M_B"], R=bg["R"], C=bg["C"], Lambda=r_s["Lambda"], nc_n0=nc_star / 0.16)
            if compute_modes:
                fm = solve_radial_Fmode(bg, omega2_min=-0.002, omega2_max=0.018, n_scan=50)
                l2 = solve_cowling_fmode(bg, ell=2, omega2_min=2e-4, omega2_max=0.025, n_scan=50)
                entry["f_F_kHz"] = fm["f_kHz"]
                entry["f_l2_kHz"] = l2["f_kHz"]
            stars[Mt] = entry
        return dict(Mmax=Mmax, MBmax=MBmax, Rmax=Rmax, Cmax=Cmax, nc_max_n0=nc_max / 0.16,
                    mode_at_max=mode_at_max, mode_unstable=mode_unstable, stars=stars)

    eos_cold = build_barotropic_eos(qhc, "cold")
    eos_cold_nu = build_barotropic_eos(qhc, "cold", YL=0.30)
    eos_had_cold = build_barotropic_eos(qhc_had, "cold")
    eos_s1 = build_barotropic_eos(qhc, "isentrope", s_val=1.0)
    eos_s2 = build_barotropic_eos(qhc, "isentrope", s_val=2.0)
    eos_s3 = build_barotropic_eos(qhc, "isentrope", s_val=3.0)
    eos_s2_nu = build_barotropic_eos(qhc, "isentrope", s_val=2.0, YL=0.30)
    eos_shock = build_barotropic_eos(qhc, "shock")
    eos_unp_cold = build_barotropic_eos(qhc_unp, "cold")
    eos_unp_s2 = build_barotropic_eos(qhc_unp, "isentrope", s_val=2.0)
    eos_rig_cold = build_barotropic_eos(qhc_rigid, "cold")
    eos_rig_s2 = build_barotropic_eos(qhc_rigid, "isentrope", s_val=2.0)

    cs2_cold = eos_cold["cs2_core"]
    ipk = int(np.argmax(cs2_cold))
    cs2_cold_nu = eos_cold_nu["cs2_core"]
    ipk_nu = int(np.argmax(cs2_cold_nu))
    res_cold = analyze_sequence(eos_cold, target_masses=(1.4, 1.8, 2.0, 2.15))
    res_cold_nu = analyze_sequence(eos_cold_nu, target_masses=(1.4, 1.8, 2.0, 2.15))
    res_had = analyze_sequence(eos_had_cold, target_masses=(1.4,), compute_modes=False)

    # Direct grid convergence verification on cold QHC-T (N_core=39 vs 69)
    n_core_69 = np.concatenate([np.linspace(0.08, 0.24, 15, endpoint=False), np.linspace(0.24, 1.44, 54)])
    eos_cold_69 = build_barotropic_eos(qhc, "cold", n_grid=n_core_69)
    res_cold_69 = analyze_sequence(eos_cold_69, target_masses=(1.4, 2.0), compute_tidal_at=(1.4,))
    dM_conv = abs(res_cold["Mmax"] - res_cold_69["Mmax"])
    dR14_conv = abs(res_cold["stars"][1.4]["R"] - res_cold_69["stars"][1.4]["R"])
    dLam14_conv = abs(res_cold["stars"][1.4]["Lambda"] - res_cold_69["stars"][1.4]["Lambda"])
    dfF_conv = 1e3 * abs(res_cold["stars"][2.0]["f_F_kHz"] - res_cold_69["stars"][2.0]["f_F_kHz"])
    dfl2_conv = 1e3 * abs(res_cold["stars"][2.0]["f_l2_kHz"] - res_cold_69["stars"][2.0]["f_l2_kHz"])

    print(f"\n[4B] COLD PULSAR BASELINES (tables built in {time.time()-t4:.1f} s)")
    print(f"  Cold beta-eq cs2 peak: {cs2_cold[ipk]:.3f} at nB = {eos_cold['n_core'][ipk]/0.16:.2f} n0 (causal < 1, > 1/3)")
    print(f"  Pure RMF (T=0, beta-eq): Mmax={res_had['Mmax']:.4f} Msun (MBmax={res_had['MBmax']:.4f}, R={res_had['Rmax']:.2f} km), "
          f"R1.4={res_had['stars'][1.4]['R']:.2f} km, Lam1.4={res_had['stars'][1.4]['Lambda']:.1f}")
    print(f"  QHC-T    (T=0, beta-eq): Mmax={res_cold['Mmax']:.4f} Msun (MBmax={res_cold['MBmax']:.4f}, R={res_cold['Rmax']:.2f} km, nc={res_cold['nc_max_n0']:.2f} n0), "
          f"R1.4={res_cold['stars'][1.4]['R']:.2f} km, Lam1.4={res_cold['stars'][1.4]['Lambda']:.1f}")
    print(f"  Turning-point check (beta-eq): omega0^2(nc_max) = {res_cold['mode_at_max']['omega2']:+.2e} km^-2; "
          f"unstable 1.15 nc_max model (M={res_cold['mode_unstable']['M']:.3f} Msun, nc={res_cold['mode_unstable']['nc_n0']:.2f} n0): "
          f"linear radial growth tau = {res_cold['mode_unstable']['tau_coll_ms']:.3f} ms")
    for Mt, st in res_cold["stars"].items():
        print(f"    M={Mt:.2f} Msun (MB={st['M_B']:.4f}): R={st['R']:.2f} km, nc={st['nc_n0']:.2f} n0, "
              f"f_F={st['f_F_kHz']:.3f} kHz, f_l2={st['f_l2_kHz']:.3f} kHz")

    print(f"  Cold trapped (T=0, YL=0.30): max|s|={np.max(np.abs(eos_cold_nu['s_core'])):.2e}, "
          f"max_Euler={eos_cold_nu['max_eul']:.2e}, G_in={eos_cold_nu['G_in']:.4f}, "
          f"cs2_pk={cs2_cold_nu[ipk_nu]:.3f} at {eos_cold_nu['n_core'][ipk_nu]/0.16:.2f} n0")
    print(f"  QHC-T (T=0, YL=0.30):    Mmax={res_cold_nu['Mmax']:.4f} Msun (MBmax={res_cold_nu['MBmax']:.4f}, R={res_cold_nu['Rmax']:.2f} km, nc={res_cold_nu['nc_max_n0']:.2f} n0), "
          f"R1.4={res_cold_nu['stars'][1.4]['R']:.2f} km, Lam1.4={res_cold_nu['stars'][1.4]['Lambda']:.1f}, "
          f"omega0^2(nc_max)={res_cold_nu['mode_at_max']['omega2']:+.2e} km^-2")
    for Mt in (2.0, 2.15):
        st = res_cold_nu["stars"][Mt]
        print(f"    M={Mt:.2f} Msun (MB={st['M_B']:.4f}): R={st['R']:.2f} km, nc={st['nc_n0']:.2f} n0, "
              f"f_F={st['f_F_kHz']:.3f} kHz, f_l2={st['f_l2_kHz']:.3f} kHz")
    print(f"  Grid convergence (N_core=39 vs 69, cold beta-eq): dMmax={dM_conv:.2e} Msun, dR1.4={dR14_conv:.2e} km, "
          f"dLam1.4={dLam14_conv:.3f}, dfF(2.0)={dfF_conv:.2f} Hz, dfl2(2.0)={dfl2_conv:.2f} Hz")

    assert res_cold["Mmax"] >= 2.05 and 11.5 <= res_cold["stars"][1.4]["R"] <= 13.0 and 250.0 <= res_cold["stars"][1.4]["Lambda"] <= 650.0
    assert abs(res_cold["mode_at_max"]["omega2"]) < 1e-5 and cs2_cold[ipk] > 1.0 / 3.0 and cs2_cold[ipk] < 1.0
    assert np.max(np.abs(eos_cold_nu["s_core"])) == 0.0 and eos_cold_nu["max_eul"] < 1e-8
    assert abs(res_cold_nu["mode_at_max"]["omega2"]) < 1e-5
    assert dM_conv < 2e-5 and dR14_conv < 5e-4 and dfF_conv < 1.0 and dfl2_conv < 0.5

    # Trapped baseline diagnostic: cold composition + degenerate neutrino energy vs true thermal energy
    print("\n[4C] STATIC HOT SEQUENCES & LINEAR RADIAL/COWLING MODE ESTIMATES vs COLD QHC + CONSTANT Gamma_th (PROTOCOLS A & B)")
    print("  Note: All f_F and f_l2 values below are static non-rotating radial and Cowling mode estimates computed with profile dP/deps;")
    print("        they do not by themselves establish a post-merger gravitational-wave spectrum.")
    print(f"  Shock-heated profile continuous peak: T_max = {T_shock_pk:.2f} MeV at nB = {x_shock_pk:.2f} n0 "
          f"(grid peak on n_core: {np.max(eos_shock['T_core']):.2f} MeV at {n_core[int(np.argmax(eos_shock['T_core']))]/0.16:.2f} n0)")

    # Diagnostic comparing profile derivative dP/deps vs fluid-element adiabatic cs2_ad on varying-entropy & matched-hybrid profiles
    cs2_ad_shock = np.zeros_like(n_core)
    gH_sh = gQ_sh = None
    for idx_s, nb_s in enumerate(n_core):
        T_s = float(eos_shock["T_core"][idx_s])
        Ye_s = float(eos_shock["Ye_core"][idx_s])
        st_s = qhc.eval(nb_s, T_s, Ye_s, gH_sh, gQ_sh)
        gH_sh, gQ_sh = st_s["H"]["sol_x"], st_s["Q"]["sol_x"]
        dn_s = 2e-4 * nb_s; dT_s = max(2e-3 * T_s, 1e-3)
        snp_s = qhc.eval(nb_s + dn_s, T_s, Ye_s, gH_sh, gQ_sh)
        snm_s = qhc.eval(nb_s - dn_s, T_s, Ye_s, gH_sh, gQ_sh)
        sTp_s = qhc.eval(nb_s, T_s + dT_s, Ye_s, gH_sh, gQ_sh)
        sTm_s = qhc.eval(nb_s, T_s - dT_s, Ye_s, gH_sh, gQ_sh)
        dPdn_s = (snp_s["P"] - snm_s["P"]) / (2 * dn_s)
        dPdT_s = (sTp_s["P"] - sTm_s["P"]) / (2 * dT_s)
        cv_s = T_s * (sTp_s["s"] - sTm_s["s"]) / (2 * dT_s)
        cs2_ad_shock[idx_s] = nb_s * (dPdn_s + (T_s / (nb_s**2 * cv_s)) * dPdT_s**2) / (st_s["eps"] + st_s["P"])
    idx_diff_sh = int(np.argmax(np.abs(eos_shock["cs2_core"] - cs2_ad_shock)))
    max_diff_sh_micro = float(abs(eos_shock["cs2_core"][idx_diff_sh] - cs2_ad_shock[idx_diff_sh]))
    dPc_dn = np.gradient(eos_cold["P_core"], n_core)
    eth_sh = np.maximum(eos_shock["eps_core"] - eos_cold["eps_core"], 0.0)
    Ph_sh175 = eos_cold["P_core"] + 0.75 * eth_sh
    eh_sh175 = eos_cold["eps_core"] + eth_sh
    cs2_prof_sh175 = np.gradient(Ph_sh175, n_core) / np.gradient(eh_sh175, n_core)
    cs2_ad_sh175 = (n_core * dPc_dn + 1.75 * 0.75 * eth_sh) / (eh_sh175 + Ph_sh175)
    max_diff_sh_hyb175 = float(np.max(np.abs(cs2_prof_sh175 - cs2_ad_sh175)))
    eth_s3 = np.maximum(eos_s3["eps_core"] - eos_cold["eps_core"], 0.0)
    s3_hyb_diffs = []
    for Gth_d in (1.50, 1.75, 2.00):
        Ph_d = eos_cold["P_core"] + (Gth_d - 1.0) * eth_s3
        eh_d = eos_cold["eps_core"] + eth_s3
        cs2_p_d = np.gradient(Ph_d, n_core) / np.gradient(eh_d, n_core)
        cs2_a_d = (n_core * dPc_dn + Gth_d * (Gth_d - 1.0) * eth_s3) / (eh_d + Ph_d)
        s3_hyb_diffs.append(float(np.max(np.abs(cs2_p_d - cs2_a_d))))
    print("  Profile dP/deps vs fluid-element adiabatic cs2_ad diagnostic:")
    print(f"    Shock-heated micro (varying s, Ye): max |cs2_prof - cs2_ad| = {max_diff_sh_micro:.4f} "
          f"at {n_core[idx_diff_sh]/0.16:.2f} n0 (prof={eos_shock['cs2_core'][idx_diff_sh]:.4f} vs ad={cs2_ad_shock[idx_diff_sh]:.4f})")
    print(f"    Shock-heated ProtA Gth=1.75 hybrid: max |cs2_prof - cs2_ad| = {max_diff_sh_hyb175:.4f}")
    print(f"    s=3.0 ProtA hybrids (Gth=1.50, 1.75, 2.00): max |cs2_prof - cs2_ad| = "
          f"{s3_hyb_diffs[0]:.4f}, {s3_hyb_diffs[1]:.4f}, {s3_hyb_diffs[2]:.4f}")

    print("  Trapped YL=0.30 (s=2.0) baseline separation diagnostic (cold YL=0.30 vs cold beta-eq):")
    for nb_t in (2.0, 3.0, 4.0):
        idx = int(np.argmin(np.abs(n_core - nb_t * 0.16)))
        de_old = eos_s2_nu["eps_core"][idx] - eos_cold["eps_core"][idx]
        de_true = eos_s2_nu["eps_core"][idx] - eos_cold_nu["eps_core"][idx]
        de_comp = eos_cold_nu["eps_core"][idx] - eos_cold["eps_core"][idx]
        Gth_tr = 1.0 + (eos_s2_nu["P_core"][idx] - eos_cold_nu["P_core"][idx]) / de_true
        print(f"    nB={n_core[idx]/0.16:.2f}n0: eps_th(vs cold YL=0.30)={de_true:5.2f}, cold_comp+nu_offset={de_comp:5.2f} "
              f"({100.0*de_comp/de_old:.1f}% of naive beta-eq diff {de_old:5.2f} MeV/fm^3), true Gth={Gth_tr:.3f}")

    shock_label = f"Shock-heated (T_max={T_shock_pk:.1f} MeV at {x_shock_pk:.2f} n0)"
    scenarios = [
        ("Isentrope s=1.0 (beta-eq)", eos_s1, eos_cold, res_cold, "beta"),
        ("Isentrope s=2.0 (beta-eq)", eos_s2, eos_cold, res_cold, "beta"),
        ("Isentrope s=3.0 (beta-eq)", eos_s3, eos_cold, res_cold, "beta"),
        ("Isentrope s=2.0 (trapped YL=0.30)", eos_s2_nu, eos_cold_nu, res_cold_nu, "trapped"),
        (shock_label, eos_shock, eos_cold, res_cold, "beta"),
    ]

    summary_rows = {}
    hybrid_A_rows = {}
    protA_records = []
    protB_records = []
    max_w0_micro = max(abs(res_cold["mode_at_max"]["omega2"]), abs(res_cold_nu["mode_at_max"]["omega2"]))
    max_w0_hyb = 0.0

    for name, eos_m, eos_ref, res_ref, ens in scenarios:
        i2 = int(np.argmin(np.abs(eos_m["n_core"] - 0.32)))
        i4 = int(np.argmin(np.abs(eos_m["n_core"] - 0.64)))
        ref_tag = "dM_cold_beta" if ens == "beta" else "dM_cold_YL30"
        print(f"\n  --- {name} | T(2n0)={eos_m['T_core'][i2]:.1f}, T(4n0)={eos_m['T_core'][i4]:.1f}, T_max={np.max(eos_m['T_core']):.1f} MeV ---")
        need_220 = ("s=3.0" in name) or ("Shock-heated" in name)
        t_masses_m = (1.8, 2.0, 2.15, 2.20) if need_220 else (1.8, 2.0, 2.15)
        rm = analyze_sequence(eos_m, target_masses=t_masses_m, compute_tidal_at=())
        assert abs(rm["mode_at_max"]["omega2"]) < 1e-5, f"Turning point failed for {name}"
        max_w0_micro = max(max_w0_micro, abs(rm["mode_at_max"]["omega2"]))
        s20, s215 = rm["stars"][2.0], rm["stars"][2.15]
        mu_m = rm["mode_unstable"]
        extra_beta = (f", dM_cold_beta={rm['Mmax']-res_cold['Mmax']:+.4f}" if ens == "trapped" else "")
        print(f"    MICROSCOPIC    | Mmax={rm['Mmax']:.4f} ({ref_tag}={rm['Mmax']-res_ref['Mmax']:+.4f}{extra_beta}, "
              f"MBmax={rm['MBmax']:.4f}, dMB_ref={rm['MBmax']-res_ref['MBmax']:+.4f}, "
              f"R={rm['Rmax']:.2f}, nc={rm['nc_max_n0']:.2f}n0, w0_max={rm['mode_at_max']['omega2']:+.1e}, "
              f"tau_unst={mu_m['tau_coll_ms']:.3f}ms at M_unst={mu_m['M']:.3f}Msun)")
        print(f"                   | M=2.0: R={s20['R']:.2f} fF={s20['f_F_kHz']:.3f} fl2={s20['f_l2_kHz']:.3f} kHz | "
              f"M=2.15: R={s215['R']:.2f} fF={s215['f_F_kHz']:.3f} fl2={s215['f_l2_kHz']:.3f} kHz")
        summary_rows[name] = rm
        hybrid_A_rows[name] = {}
        for Gth in [1.50, 1.75, 2.00]:
            ehA = build_hybrid_A(eos_ref, eos_m, Gth)
            rA = analyze_sequence(ehA, target_masses=t_masses_m, compute_tidal_at=())
            assert abs(rA["mode_at_max"]["omega2"]) < 1e-5
            max_w0_hyb = max(max_w0_hyb, abs(rA["mode_at_max"]["omega2"]))
            hybrid_A_rows[name][Gth] = rA
            a20, a215 = rA["stars"][2.0], rA["stars"][2.15]
            mu_a = rA["mode_unstable"]
            dM = rm["Mmax"] - rA["Mmax"]
            dMB = rm["MBmax"] - rA["MBmax"]
            df20 = 1e3 * (s20["f_l2_kHz"] - a20["f_l2_kHz"]); dfF20 = 1e3 * (s20["f_F_kHz"] - a20["f_F_kHz"])
            df215 = 1e3 * (s215["f_l2_kHz"] - a215["f_l2_kHz"]); dfF215 = 1e3 * (s215["f_F_kHz"] - a215["f_F_kHz"])
            protA_records.append(dict(name=name, ens=ens, Gth=Gth, dM=dM, dMB=dMB,
                                      df20=df20, dfF20=dfF20, df215=df215, dfF215=dfF215))
            print(f"    ProtA Gth={Gth:.2f} | Mmax={rA['Mmax']:.4f} (dM={dM:+.4f}, MB={rA['MBmax']:.4f}, dMB={dMB:+.4f}, "
                  f"R={rA['Rmax']:.2f}, tau_unst={mu_a['tau_coll_ms']:.3f}ms at M_unst={mu_a['M']:.3f}Msun)")
            print(f"                   | M=2.0: R={a20['R']:.2f} fF={a20['f_F_kHz']:.3f}({dfF20:+.0f}Hz) fl2={a20['f_l2_kHz']:.3f}({df20:+.0f}Hz) | "
                  f"M=2.15: fF={a215['f_F_kHz']:.3f}({dfF215:+.0f}Hz) fl2={a215['f_l2_kHz']:.3f}({df215:+.0f}Hz)")
        if "s=2.0 (beta-eq)" in name:
            for Gth in [1.50, 1.75, 2.00]:
                ehB = build_hybrid_B(eos_ref, eos_m, Gth)
                rB = analyze_sequence(ehB, target_masses=(1.8, 2.0, 2.15), compute_tidal_at=())
                b20, b215 = rB["stars"][2.0], rB["stars"][2.15]
                dM_B = rm["Mmax"] - rB["Mmax"]
                dfF20_B = 1e3 * (s20["f_F_kHz"] - b20["f_F_kHz"]); df20_B = 1e3 * (s20["f_l2_kHz"] - b20["f_l2_kHz"])
                dfF215_B = 1e3 * (s215["f_F_kHz"] - b215["f_F_kHz"]); df215_B = 1e3 * (s215["f_l2_kHz"] - b215["f_l2_kHz"])
                protB_records.append(dict(Gth=Gth, dM=dM_B, df20=df20_B, dfF20=dfF20_B, df215=df215_B, dfF215=dfF215_B))
                print(f"    ProtB Gth={Gth:.2f} | Mmax={rB['Mmax']:.4f} (dM={dM_B:+.4f}, MB={rB['MBmax']:.4f}) | "
                      f"M=2.0: R={b20['R']:.2f} fF={b20['f_F_kHz']:.3f}({dfF20_B:+.0f}Hz) fl2={b20['f_l2_kHz']:.3f}({df20_B:+.0f}Hz) | "
                      f"M=2.15: fF={b215['f_F_kHz']:.3f}({dfF215_B:+.0f}Hz) fl2={b215['f_l2_kHz']:.3f}({df215_B:+.0f}Hz)")

    # Programmatic signed-range summaries across all subsets
    def summarize_subset(label, recs):
        dMs = [r["dM"] for r in recs]
        dfl2s = [r["df20"] for r in recs] + [r["df215"] for r in recs]
        dfFs = [r["dfF20"] for r in recs] + [r["dfF215"] for r in recs]
        print(f"  {label:56s} | dM=[{min(dMs):+.4f}, {max(dMs):+.4f}] Msun | "
              f"df_l2=[{min(dfl2s):+.0f}, {max(dfl2s):+.0f}] Hz | df_F=[{min(dfFs):+.0f}, {max(dfFs):+.0f}] Hz")
        return dMs, dfl2s, dfFs

    print("\n  === SIGNED-RANGE SUMMARY OF STATIC RADIAL (F) & COWLING (l=2) MODE ESTIMATES AT M = 2.00-2.15 Msun (MICRO - HYB) ===")
    dM_all, dfl2_all, dfF_all = summarize_subset("All 5 regimes, Prot A, Gth in {1.50, 1.75, 2.00}", protA_records)
    summarize_subset("All 4 neutrino-free regimes, Prot A, Gth in {1.50..2.00}", [r for r in protA_records if r["ens"] == "beta"])
    summarize_subset("Hot neutrino-free (s=2,3,shock), Prot A, Gth in {1.5..2}", [r for r in protA_records if r["ens"] == "beta" and "s=1.0" not in r["name"]])
    summarize_subset("Hot neutrino-free (s=2,3,shock), Prot A, Gth=1.75 only", [r for r in protA_records if r["ens"] == "beta" and "s=1.0" not in r["name"] and abs(r["Gth"] - 1.75) < 1e-6])
    summarize_subset("All 5 regimes, Prot A, Gth=1.75 only", [r for r in protA_records if abs(r["Gth"] - 1.75) < 1e-6])
    summarize_subset("Trapped s=2.0 (YL=0.30, cold YL=0.30 base), Gth=1.5..2.0", [r for r in protA_records if r["ens"] == "trapped"])
    summarize_subset("s=2.0 (beta-eq), Prot B, Gth in {1.50, 1.75, 2.00}", protB_records)
    print(f"  Turning-point max |omega0^2(nc_max)|: {max_w0_micro:.2e} km^-2 (7 micro sequences), "
          f"{max_w0_hyb:.2e} km^-2 (15 ProtA hybrids) [all < 1e-5]")

    # Assertions on universal signs and thermal destabilization
    assert summary_rows["Isentrope s=1.0 (beta-eq)"]["Mmax"] < res_cold["Mmax"]
    assert summary_rows["Isentrope s=2.0 (beta-eq)"]["Mmax"] < summary_rows["Isentrope s=1.0 (beta-eq)"]["Mmax"]
    assert summary_rows["Isentrope s=3.0 (beta-eq)"]["Mmax"] < summary_rows["Isentrope s=2.0 (beta-eq)"]["Mmax"]
    assert summary_rows["Isentrope s=2.0 (trapped YL=0.30)"]["Mmax"] < res_cold_nu["Mmax"]
    assert summary_rows["Isentrope s=2.0 (trapped YL=0.30)"]["Mmax"] > summary_rows["Isentrope s=2.0 (beta-eq)"]["Mmax"]
    assert all(x < 0.0 for x in dM_all), "Microscopic Mmax must lie below every constant-Gth hybrid baseline"
    assert all(x < 0.0 for x in dfF_all), "Microscopic radial F-mode must lie below every constant-Gth hybrid baseline"
    assert all(r["df20"] > 0.0 and r["df215"] > 0.0 for r in protA_records if r["Gth"] >= 1.74), "f_l2 must be higher for Gth>=1.75"
    assert any(r["df20"] < 0.0 for r in protA_records if abs(r["Gth"] - 1.50) < 1e-6), "f_l2 changes sign at Gth=1.50"

    print("\n[4D] APPLES-TO-APPLES THERMAL ABLATION (s=2.0 vs s=0.0 FOR EACH MODEL VARIANT)")
    for lbl, e0, e2 in [("Full QHC-T (2SC, Lam0=450)", eos_cold, eos_s2),
                        ("Rigid Percolation (Lam0=inf)", eos_rig_cold, eos_rig_s2),
                        ("Unpaired NJL (H=0, Delta=0)", eos_unp_cold, eos_unp_s2)]:
        r0 = analyze_sequence(e0, target_masses=(2.0,), compute_tidal_at=())
        r2 = analyze_sequence(e2, target_masses=(2.0,), compute_tidal_at=())
        print(f"  {lbl:30s} | Mmax: {r0['Mmax']:.4f} -> {r2['Mmax']:.4f} (dM_th={r2['Mmax']-r0['Mmax']:+.4f} Msun, "
              f"dMB_th={r2['MBmax']-r0['MBmax']:+.4f} Msun) | M=2.0: dfF_th={1e3*(r2['stars'][2.0]['f_F_kHz']-r0['stars'][2.0]['f_F_kHz']):+.0f} Hz, "
              f"dfl2_th={1e3*(r2['stars'][2.0]['f_l2_kHz']-r0['stars'][2.0]['f_l2_kHz']):+.0f} Hz")

    print("\n[4E] STATIC SUPPORT AT M = 2.20 Msun & UNSTABLE-BRANCH LINEAR RADIAL GROWTH TIMES (s=3.0 & SHOCK-HEATED)")
    unst_targets = [
        ("Isentrope s=3.0 (beta-eq)", 2.1507, 0.1509),
        (shock_label, 2.1620, 0.1388),
    ]
    for scen_key, expected_M_unst, expected_tau_ms in unst_targets:
        print(f"  Scenario: {scen_key}")
        rm = summary_rows[scen_key]
        mu = rm["mode_unstable"]
        assert 2.20 not in rm["stars"] and rm["Mmax"] < 2.20, f"Microscopic QHC-T must lack static support at 2.20 Msun ({scen_key})"
        assert mu["M"] < rm["Mmax"] and mu["omega2"] < 0.0
        assert abs(mu["M"] - expected_M_unst) < 2e-3 and abs(mu["tau_coll_ms"] - expected_tau_ms) < 2e-3
        print(f"    Static support at M = 2.20 Msun:")
        print(f"      Microscopic QHC-T  | Mmax={rm['Mmax']:.4f} < 2.20 Msun -> NO STATIC HYDROSTATIC SUPPORT AT 2.20 Msun")
        for Gth in [1.50, 1.75, 2.00]:
            rA = hybrid_A_rows[scen_key][Gth]
            assert rA["Mmax"] > 2.20 and 2.20 in rA["stars"] and rA["stars"][2.20]["f_F_kHz"] > 0.0
            st22 = rA["stars"][2.20]
            print(f"      Cold+Gth={Gth:.2f} (A) | Mmax={rA['Mmax']:.4f} > 2.20 Msun -> STATICALLY SUPPORTED AT 2.20 Msun "
                  f"(R={st22['R']:.2f} km, static radial f_F={st22['f_F_kHz']:.3f} kHz, Cowling f_l2={st22['f_l2_kHz']:.3f} kHz)")
        print(f"    Unstable-branch linear radial growth time (microscopic, nc = 1.15 nc_max = {mu['nc_n0']:.2f} n0):")
        print(f"      M_unst = {mu['M']:.3f} Msun ({mu['M']:.4f} Msun, MB={mu['M_B']:.4f} Msun, R={mu['R']:.2f} km), "
              f"omega0^2 = {mu['omega2']:+.2e} km^-2, linear growth time tau = {mu['tau_coll_ms']:.3f} ms ({mu['tau_coll_ms']:.4f} ms)")

    print("\n" + "=" * 80)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.1f} s")
    print("=" * 80)


if __name__ == "__main__":
    main()
