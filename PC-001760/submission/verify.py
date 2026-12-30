#!/usr/bin/env python3
r"""
Self-contained numerical verification for Physics Commons problem PC-1760:
Selection of space-charge-limited (SCL) and inverse sheaths at emitting electrodes.

Dependencies: Python 3 stdlib + numpy + scipy only (no network calls).
Verifies every analytical identity, bifurcation threshold, benchmark comparison,
and direct 1D-1V Vlasov-Poisson-Exact-Boltzmann-CX PDE simulation reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import erf, erfc, erfcx
from scipy.optimize import root, brentq, minimize_scalar
from scipy.integrate import quad, dblquad, solve_ivp
from scipy.linalg import solve_banded

# Physical constants (SI)
E_Q = 1.602176634e-19
M_E = 9.1093837015e-31
AMU = 1.66053906660e-27
EPS0 = 8.8541878128e-12
MU_H = 1.0 / 1836.15267343
MU_AR = 1.0 / (39.948 * 1836.15267343)
MU_XE = 1.0 / (131.293 * 1836.15267343)
M_AR = 39.948 * AMU


# ==============================================================================
# HELPER FUNCTIONS: EXACT CLOSED-FORM SAGDEEV INTEGRALS
# ==============================================================================
def int_exp_erfc(a):
    r"""Exact \int_0^a e^t erfc(sqrt(t)) dt = erfcx(sqrt(a)) - 1 + 2*sqrt(a/pi)."""
    if a <= 0.0:
        return 0.0
    return erfcx(np.sqrt(a)) - 1.0 + 2.0 * np.sqrt(a / np.pi)


def int_exp_1_plus_erf(a):
    r"""Exact \int_0^a e^t (1 + erf(sqrt(t))) dt = 2*(e^a - 1) - int_exp_erfc(a)."""
    if a <= 0.0:
        return 0.0
    return 2.0 * (np.exp(a) - 1.0) - int_exp_erfc(a)


def int_tr_boltz(u_b, u):
    r"""Exact \int_0^u e^{-t} erf(sqrt(u_b - t)) dt."""
    if u_b <= 0.0 or u <= 0.0:
        return 0.0
    ue = min(u, u_b)
    s1 = u_b - ue
    return (
        erf(np.sqrt(u_b))
        - np.exp(-ue) * erf(np.sqrt(s1))
        - (2.0 / np.sqrt(np.pi)) * np.exp(-u_b) * (np.sqrt(u_b) - np.sqrt(s1))
    )


def int_tr_flat(u_b, u):
    r"""Exact \int_0^u erf(sqrt(u_b - t)) dt (unthermalized pump-dominated limit)."""
    if u_b <= 0.0 or u <= 0.0:
        return 0.0
    ue = min(u, u_b)
    s1 = u_b - ue
    return (
        (u_b - 0.5) * erf(np.sqrt(u_b))
        - (s1 - 0.5) * erf(np.sqrt(s1))
        + (np.sqrt(u_b) * np.exp(-u_b) - np.sqrt(s1) * np.exp(-s1)) / np.sqrt(np.pi)
    )


# ==============================================================================
# MODULE 1: GATE II -- EXACT 1D KINETIC VLASOV-POISSON-BOLTZMANN-CX HOMOCLINIC THEORY
# ==============================================================================
def solve_floating_homoclinic(tau, theta, mu, gamma, mode="boltz"):
    """
    Solve the exact 1D kinetic Vlasov-Poisson SCL double sheath for a floating emitting
    wall and locate the codimension-1 interior homoclinic bifurcation nt0 = nt0_crit
    where V_II(Phi*) = V_II'(Phi*) = 0 at Phi* in (Phi_m, Phi_top).
    mode='boltz': energy-truncated Maxwellian trapped ions (Pi_perp << sqrt(theta))
    mode='flat':  unthermalized pump-dominated trapped ions (Pi_perp >> sqrt(theta))
    """
    sqrt_2pi_mu = np.sqrt(2.0 * np.pi * mu)

    def unpack(Phi_m, beta_m):
        a_m = -Phi_m
        alpha_pe = (1.0 - beta_m * erfcx(np.sqrt(a_m / tau))) / (0.5 * (1.0 + erf(np.sqrt(a_m))))
        dn_pe0 = 0.5 * alpha_pe * (1.0 + erf(np.sqrt(a_m)) + np.exp(-a_m) / np.sqrt(np.pi * a_m))
        dn_ee0 = (beta_m / tau) * (erfcx(np.sqrt(a_m / tau)) - 1.0 / np.sqrt(np.pi * a_m / tau))
        M = 1.0 / np.sqrt(max(dn_pe0 + dn_ee0, 1e-12))
        g_eff = 2.0 * np.sqrt(tau) * beta_m / (alpha_pe * np.exp(Phi_m))
        dPhi_b = tau * np.log(gamma / g_eff) if (g_eff > 0.0 and gamma > g_eff) else 0.0
        Phi_w = Phi_m + dPhi_b
        Phi_top = min(Phi_w, 0.0)
        return alpha_pe, M, g_eff, dPhi_b, Phi_w, Phi_top

    def solve_nt(nt0):
        def res(v):
            Phi_m, beta_m = v
            if Phi_m >= -1e-6 or beta_m <= 1e-9:
                return [1e6, 1e6]
            alpha_pe, M, g_eff, dPhi_b, Phi_w, Phi_top = unpack(Phi_m, beta_m)
            if alpha_pe <= 0.0:
                return [1e6, 1e6]
            a_m = -Phi_m
            r1 = alpha_pe * np.exp(Phi_m) / sqrt_2pi_mu - beta_m * np.sqrt(2.0 * tau / (np.pi * mu)) - M
            I_ip = M**2 * (np.sqrt(1.0 + 2.0 * a_m / M**2) - 1.0)
            I_pe = 0.5 * alpha_pe * np.exp(Phi_m) * int_exp_1_plus_erf(a_m)
            I_ee = beta_m * tau * int_exp_erfc(a_m / tau)
            ub = max(0.0, (Phi_top - Phi_m) / theta)
            I_it = nt0 * theta * (int_tr_boltz(ub, ub) if mode == "boltz" else int_tr_flat(ub, ub))
            return [r1, I_ip + I_it - I_pe - I_ee]

        sol = root(res, [-0.6, 0.5], method="hybr", tol=1e-13)
        if not sol.success:
            sol = root(res, [-1.0, 0.8], method="hybr", tol=1e-13)
        Phi_m, beta_m = sol.x
        alpha_pe, M, g_eff, dPhi_b, Phi_w, Phi_top = unpack(Phi_m, beta_m)
        return dict(
            Phi_m=Phi_m, beta_m=beta_m, alpha_pe=alpha_pe, M=M,
            g_eff=g_eff, dPhi_b=dPhi_b, Phi_w=Phi_w, Phi_top=Phi_top,
        )

    def V_peak(nt0):
        r = solve_nt(nt0)
        Phi_m, Phi_top, beta_m, alpha_pe, M = (
            r["Phi_m"], r["Phi_top"], r["beta_m"], r["alpha_pe"], r["M"]
        )
        ub = max(0.0, (Phi_top - Phi_m) / theta)

        def F_II(Phi):
            a = max(0.0, Phi - Phi_m)
            I_it = nt0 * theta * (
                int_tr_boltz(ub, a / theta) if mode == "boltz" else int_tr_flat(ub, a / theta)
            )
            return (
                M**2 * (np.sqrt(1.0 - 2.0 * Phi_m / M**2) - np.sqrt(1.0 - 2.0 * Phi / M**2))
                + I_it
                - 0.5 * alpha_pe * np.exp(Phi_m) * int_exp_1_plus_erf(a)
                - beta_m * tau * int_exp_erfc(a / tau)
            )

        F0 = F_II(0.0)

        def rho_II(Phi):
            a = max(0.0, Phi - Phi_m)
            if Phi < Phi_top:
                ef = erf(np.sqrt(max(0.0, (Phi_top - Phi) / theta)))
                n_it = nt0 * (np.exp(-a / theta) if mode == "boltz" else 1.0) * ef
            else:
                n_it = 0.0
            return (
                1.0 / np.sqrt(1.0 - 2.0 * Phi / M**2)
                + n_it
                - 0.5 * alpha_pe * np.exp(Phi) * (1.0 + erf(np.sqrt(a)))
                - beta_m * erfcx(np.sqrt(a / tau))
            )

        grid = Phi_m + np.geomspace(1e-7, max(1e-6, Phi_top - Phi_m), 250)
        if rho_II(Phi_m) >= 0.0:
            vals = np.array([F_II(p) - F0 for p in grid])
            im = int(np.argmax(vals))
            return vals[im], grid[im] - Phi_m, rho_II(Phi_m), r
        rhos = np.array([rho_II(p) for p in grid])
        idx = np.where((rhos[:-1] > 0.0) & (rhos[1:] <= 0.0))[0]
        if len(idx) > 0:
            k = int(idx[0])
            Ps = brentq(rho_II, grid[k], grid[k + 1], xtol=1e-13)
            return F_II(Ps) - F0, Ps - Phi_m, rho_II(Phi_m), r
        vals = np.array([F_II(p) - F0 for p in grid])
        im = int(np.argmax(vals))
        return vals[im], grid[im] - Phi_m, rho_II(Phi_m), r

    r0 = solve_nt(0.0)
    rho0 = (
        1.0 / np.sqrt(1.0 - 2.0 * r0["Phi_m"] / r0["M"] ** 2)
        - 0.5 * r0["alpha_pe"] * np.exp(r0["Phi_m"])
        - r0["beta_m"]
    )
    nt_hi = abs(rho0) / max(erf(np.sqrt(max(0.0, (r0["Phi_top"] - r0["Phi_m"]) / theta))), 0.1) * 1.5
    nts = np.linspace(0.0, nt_hi, 40)
    prev = 0.0
    nt_c = None
    for nt in nts[1:]:
        v, _, _, _ = V_peak(nt)
        if v > 0.0:
            nt_c = brentq(lambda x: V_peak(x)[0], prev, nt, xtol=1e-11)
            break
        prev = nt
    assert nt_c is not None, "Failed to bracket floating homoclinic bifurcation"
    _, dPs, rho_m_c, rc = V_peak(nt_c)
    ub = (rc["Phi_top"] - rc["Phi_m"]) / theta
    psis = max(0.0, (rc["Phi_top"] - (rc["Phi_m"] + dPs)) / theta)
    nt_eq_1d = rc["M"] * np.sqrt(np.pi / (2.0 * theta)) * np.exp(ub)
    if mode == "boltz":
        Pi_c = (rc["M"] - nt_c * np.sqrt(2.0 * theta / np.pi) * np.exp(-ub)) / (nt_c * np.exp(-dPs / theta))
        nit_s = nt_c * np.exp(-dPs / theta) * erf(np.sqrt(psis))
    else:
        Pi_c = rc["M"] / nt_c - np.sqrt(2.0 * theta / np.pi) * np.exp(-psis)
        nit_s = nt_c * erf(np.sqrt(psis))
    return dict(
        nt_c=nt_c, nit_s=nit_s, dPs=dPs, rho_m_c=rho_m_c, ub=ub, psis=psis,
        nt_eq_1d=nt_eq_1d, Pi_c=Pi_c, **rc,
    )


def solve_biased_homoclinic(Phi_w, tau, theta, mu, Gamma_emit_p):
    """
    Solve the exact 1D kinetic Vlasov-Poisson SCL double sheath for a negatively biased
    planar cathode (Phi_w = -e*V_b/T_e < 0) with emitted flux Gamma_emit' = Gamma_emit / Gamma_eMSCL.
    Computes exact MSCL limit, Gamma_ep' = Gamma_ep / Gamma_eMSCL, homoclinic nt_c, and
    exact 1D Boltzmann-CX detrapping-to-trapping ratio detr_ratio = nt_c / nt_eq_1D.
    """
    def unpack_biased(Phi_m, beta_m):
        a_m = -Phi_m
        alpha_pe = (1.0 - beta_m * erfcx(np.sqrt(a_m / tau))) / (0.5 * (1.0 + erf(np.sqrt(a_m))))
        dn_pe0 = 0.5 * alpha_pe * (1.0 + erf(np.sqrt(a_m)) + np.exp(-a_m) / np.sqrt(np.pi * a_m))
        dn_ee0 = (beta_m / tau) * (erfcx(np.sqrt(a_m / tau)) - 1.0 / np.sqrt(np.pi * a_m / tau))
        M = 1.0 / np.sqrt(max(dn_pe0 + dn_ee0, 1e-12))
        return alpha_pe, M

    def mscl_res(beta_m):
        alpha_pe, M = unpack_biased(Phi_w, beta_m)
        if alpha_pe <= 0.0:
            return -1e6
        a_w = -Phi_w
        I_ip = M**2 * (np.sqrt(1.0 + 2.0 * a_w / M**2) - 1.0)
        I_pe = 0.5 * alpha_pe * np.exp(Phi_w) * int_exp_1_plus_erf(a_w)
        I_ee = beta_m * tau * int_exp_erfc(a_w / tau)
        return I_ip - I_pe - I_ee

    beta_max = 0.99 / erfcx(np.sqrt(-Phi_w / tau))
    beta_MSCL = brentq(mscl_res, 1e-6, beta_max, xtol=1e-13)
    alpha_MSCL, M_MSCL = unpack_biased(Phi_w, beta_MSCL)
    C_MSCL = beta_MSCL * np.sqrt(2.0 * tau / np.pi) / M_MSCL
    # Ambient upstream electron flux normalized to MSCL flux: Gamma_ep' = [1/sqrt(2*pi*mu)] / [beta_MSCL*sqrt(2*tau/(pi*mu))]
    Gamma_ep_p = 1.0 / (2.0 * beta_MSCL * np.sqrt(tau))

    def solve_Phi_m(nt0):
        def res(Phi_m):
            dPhi_b = Phi_w - Phi_m
            if dPhi_b < 0.0:
                return 1e6
            beta_m = beta_MSCL * Gamma_emit_p * np.exp(-dPhi_b / tau)
            alpha_pe, M = unpack_biased(Phi_m, beta_m)
            if alpha_pe <= 0.0:
                return -1e6
            a_m = -Phi_m
            I_ip = M**2 * (np.sqrt(1.0 + 2.0 * a_m / M**2) - 1.0)
            I_pe = 0.5 * alpha_pe * np.exp(Phi_m) * int_exp_1_plus_erf(a_m)
            I_ee = beta_m * tau * int_exp_erfc(a_m / tau)
            ub = dPhi_b / theta
            I_it = nt0 * theta * int_tr_boltz(ub, ub)
            return I_ip + I_it - I_pe - I_ee

        dPhi_guess = tau * np.log(Gamma_emit_p)
        Phi_m = brentq(res, Phi_w - 4.0 * max(dPhi_guess, 0.05), Phi_w - 1e-10, xtol=1e-13)
        dPhi_b = Phi_w - Phi_m
        beta_m = beta_MSCL * Gamma_emit_p * np.exp(-dPhi_b / tau)
        alpha_pe, M = unpack_biased(Phi_m, beta_m)
        return dict(Phi_m=Phi_m, dPhi_b=dPhi_b, beta_m=beta_m, alpha_pe=alpha_pe, M=M)

    def V_peak(nt0):
        r = solve_Phi_m(nt0)
        Phi_m, beta_m, alpha_pe, M, dPhi_b = (
            r["Phi_m"], r["beta_m"], r["alpha_pe"], r["M"], r["dPhi_b"]
        )
        ub = dPhi_b / theta

        def F_II(Phi):
            a = max(0.0, Phi - Phi_m)
            return (
                M**2 * (np.sqrt(1.0 - 2.0 * Phi_m / M**2) - np.sqrt(1.0 - 2.0 * Phi / M**2))
                + nt0 * theta * int_tr_boltz(ub, a / theta)
                - 0.5 * alpha_pe * np.exp(Phi_m) * int_exp_1_plus_erf(a)
                - beta_m * tau * int_exp_erfc(a / tau)
            )

        F0 = F_II(0.0)

        def rho_II(Phi):
            a = max(0.0, Phi - Phi_m)
            n_it = nt0 * np.exp(-a / theta) * erf(np.sqrt(max(0.0, (Phi_w - Phi) / theta))) if Phi < Phi_w else 0.0
            return (
                1.0 / np.sqrt(1.0 - 2.0 * Phi / M**2)
                + n_it
                - 0.5 * alpha_pe * np.exp(Phi) * (1.0 + erf(np.sqrt(a)))
                - beta_m * erfcx(np.sqrt(a / tau))
            )

        grid = Phi_m + np.geomspace(1e-7, max(1e-6, dPhi_b), 200)
        if rho_II(Phi_m) >= 0.0:
            vals = np.array([F_II(p) - F0 for p in grid])
            im = int(np.argmax(vals))
            return vals[im], grid[im] - Phi_m, r
        rhos = np.array([rho_II(p) for p in grid])
        idx = np.where((rhos[:-1] > 0.0) & (rhos[1:] <= 0.0))[0]
        if len(idx) > 0:
            k = int(idx[0])
            Ps = brentq(rho_II, grid[k], grid[k + 1], xtol=1e-13)
            return F_II(Ps) - F0, Ps - Phi_m, r
        vals = np.array([F_II(p) - F0 for p in grid])
        im = int(np.argmax(vals))
        return vals[im], grid[im] - Phi_m, r

    r0 = solve_Phi_m(0.0)
    rho0 = (
        1.0 / np.sqrt(1.0 - 2.0 * r0["Phi_m"] / r0["M"] ** 2)
        - 0.5 * r0["alpha_pe"] * np.exp(r0["Phi_m"])
        - r0["beta_m"]
    )
    nt_hi = abs(rho0) / max(erf(np.sqrt(r0["dPhi_b"] / theta)), 0.05) * 3.0
    nts = np.linspace(0.0, nt_hi, 40)
    prev = 0.0
    nt_c = None
    for nt in nts[1:]:
        v, _, _ = V_peak(nt)
        if v > 0.0:
            nt_c = brentq(lambda x: V_peak(x)[0], prev, nt, xtol=1e-11)
            break
        prev = nt
    assert nt_c is not None, "Failed to bracket biased homoclinic bifurcation"
    _, dPs, rc = V_peak(nt_c)
    ub = rc["dPhi_b"] / theta
    nt_eq_1d = rc["M"] * np.sqrt(np.pi / (2.0 * theta)) * np.exp(ub)
    detr_ratio = nt_c / nt_eq_1d
    Pi_Boltz = (rc["M"] - nt_c * np.sqrt(2.0 * theta / np.pi) * np.exp(-ub)) / (nt_c * np.exp(-dPs / theta))
    return dict(
        beta_MSCL=beta_MSCL, C_MSCL=C_MSCL, Gamma_ep_p=Gamma_ep_p,
        nt_c=nt_c, nt_eq_1d=nt_eq_1d, dPs=dPs, ub=ub,
        detr_ratio=detr_ratio, Pi_Boltz=Pi_Boltz, **rc,
    )


def run_module_1():
    print("========================================================================")
    print("MODULE 1: GATE II -- EXACT 1D KINETIC VLASOV-POISSON-BOLTZMANN-CX THEORY")
    print("========================================================================")
    # 1a. Verify closed-form Sagdeev integrals against quadrature to 1e-12
    for ub_t, u_t in [(0.5, 0.2), (2.0, 1.3), (5.3, 5.3)]:
        qb, _ = quad(lambda t: np.exp(-t) * erf(np.sqrt(ub_t - t)), 0.0, u_t)
        qf, _ = quad(lambda t: erf(np.sqrt(ub_t - t)), 0.0, u_t)
        assert abs(int_tr_boltz(ub_t, u_t) - qb) < 1e-12
        assert abs(int_tr_flat(ub_t, u_t) - qf) < 1e-12
    print("[PASS] Closed-form Sagdeev integrals (Boltzmann & flat) verified to < 1e-12.")

    # 1b. Verify 3D vs 1D isotropic Boltzmann CX detrapping ratio
    print("\n1b. Exact 3D vs 1D Boltzmann CX detrapping enhancement R_3D / R_1D:")
    for psi in [0.10, 0.50, 1.00, 2.00, 4.00]:
        a = np.sqrt(psi)
        r1d = np.exp(-psi)
        val_extra, _ = dblquad(
            lambda y, x: np.exp(-x**2 - y**2) * (0.5 * np.sqrt(np.pi) * erfcx(y - x)),
            -a, a, lambda x: a, lambda x: a + 7.0,
        )
        r3d = r1d + (2.0 / (erf(a) * np.sqrt(np.pi))) * val_extra
        ratio = r3d / r1d
        assert 1.05 < ratio < 1.70
        print(f"    psi={psi:4.2f}: R_3D / R_1D = {ratio:.4f}")

    # 1c. Floating 1D planar wall (Campanell & Umansky 2016 PRL: H+, tau=0.05, gamma=1.5)
    print("\n1c. Floating 1D planar wall (CU16 PRL: H+, tau=0.05, gamma=1.5) -- Universal Collapse:")
    print(f"    {'theta':>6s} {'ThT':>5s} {'u_b':>6s} {'nt_c':>7s} {'rho_m':>8s} {'nt_eq/nt_c':>11s} {'Pi_B':>7s} {'Pi_F':>7s}")
    for th in [0.005, 0.010, 0.050, 0.100, 0.500]:
        rb = solve_floating_homoclinic(0.05, th, MU_H, 1.5, mode="boltz")
        rf = solve_floating_homoclinic(0.05, th, MU_H, 1.5, mode="flat")
        rat = rb["nt_eq_1d"] / rb["nt_c"]
        assert rat > 1.25 and rb["rho_m_c"] < 0.0, "Floating wall must fail before rho_m=0 and collapse at Pi=0"
        print(
            f"    {th:6.3f} {th/0.05:5.2f} {rb['ub']:6.2f} {rb['nt_c']:7.4f} "
            f"{rb['rho_m_c']:+8.4f} {rat:11.2f} {rb['Pi_c']:7.3f} {rf['Pi_c']:7.3f}"
        )

    # 1d. Kraus & Raitses (2018 PoP) Xe emissive filament (zero free parameters)
    print("\n1d. Kraus & Raitses (2018 PoP) Xe Emissive Filament (zero free parameters):")
    kr_cases = [
        ("Diffuse (0.08 mTorr, g=200)", 7.0, 0.17, 0.05, 200.0, 0.08, 0.01, True),
        ("RF      (1.00 mTorr, g=1.5)", 4.0, 0.17, 0.05, 1.5,   1.00, 0.01, False),
        ("RF      (1.00 mTorr, g=4.0)", 4.0, 0.17, 0.05, 4.0,   1.00, 0.01, False),
    ]
    for name, Te, Tw, Ti, g, p_mTorr, L_m, expect_scl in kr_cases:
        rb = solve_floating_homoclinic(Tw / Te, Ti / Te, MU_XE, g, mode="boltz")
        rf = solve_floating_homoclinic(Tw / Te, Ti / Te, MU_XE, g, mode="flat")
        n0 = p_mTorr * 3.22e19
        lam_cx = 1.0 / (n0 * 90e-20)
        Pi_exp = np.sqrt(2.0 * (Ti / Te) / np.pi) * lam_cx / L_m
        is_scl = Pi_exp > rb["Pi_c"]
        assert is_scl == expect_scl
        print(
            f"    {name}: lam_cx={lam_cx*1e2:5.2f} cm, Pi_B={rb['Pi_c']:.3f}, Pi_F={rf['Pi_c']:.3f}, "
            f"Pi_exp={Pi_exp:.3f} -> {'SCL' if is_scl else 'INVERSE'}"
        )

    # 1e. Pure-1D planar biased cathode warm-neutral stabilization threshold Theta_T_crit^1D
    print("\n1e. Pure-1D Planar Biased Cathode (Pi_perp=0, Te=3 eV, Vb=20 V, Tw=0.2 eV, Ar+):")
    Phi_w_id = -20.0 / 3.0
    tau_id = 0.2 / 3.0
    for Gep in [1.1, 1.2, 1.5, 2.0, 3.0, 4.0]:
        Th_c = brentq(
            lambda ThT: solve_biased_homoclinic(Phi_w_id, tau_id, ThT * tau_id, MU_AR, Gep)["detr_ratio"] - 1.0,
            0.2, 15.0, xtol=1e-5,
        )
        rc = solve_biased_homoclinic(Phi_w_id, tau_id, Th_c * tau_id, MU_AR, Gep)
        assert abs(rc["Gamma_ep_p"] - 0.6100) < 1e-3
        print(
            f"    G_emit'={Gep:4.1f}: Theta_T_crit^1D = {Th_c:6.3f} "
            f"(u_b={rc['ub']:.3f}, nt_c={rc['nt_c']:.3f}, G_ep'={rc['Gamma_ep_p']:.4f})"
        )
    print("[PASS] Module 1 complete.\n")


# ==============================================================================
# MODULE 2: DIRECT 1D-1V NONLINEAR VLASOV-POISSON-EXACT-BOLTZMANN-CX PDE TESTS
# ==============================================================================
def sl_shift_v(f, shift_x):
    Nx, Nv = f.shape
    jv = np.arange(Nv, dtype=np.float64)[None, :]
    v_dep = jv - shift_x[:, None]
    oob = (v_dep < 0.0) | (v_dep > Nv - 1.0)
    vc = np.clip(v_dep, 0.0, Nv - 1.0 - 1e-12)
    j0 = vc.astype(np.int64)
    t = vc - j0
    f_flat = f.ravel()
    row_off = (np.arange(Nx, dtype=np.int64) * Nv)[:, None]
    base = row_off + j0
    y1 = f_flat[base]
    y2 = f_flat[base + 1]
    y0 = f_flat[row_off + np.maximum(j0 - 1, 0)]
    y3 = f_flat[row_off + np.minimum(j0 + 2, Nv - 1)]
    val = y1 + t * (0.5 * (y2 - y0) + t * (y0 - 2.5 * y1 + 2.0 * y2 - 0.5 * y3 + t * (-0.5 * y0 + 1.5 * y1 - 1.5 * y2 + 0.5 * y3)))
    out = np.clip(val, np.minimum(y1, y2), np.maximum(y1, y2))
    return np.where(oob, 0.0, out)


def sl_shift_x(f, shift_v, bc_left=None, reflect_right=False):
    Nx, Nv = f.shape
    ix = np.arange(Nx, dtype=np.float64)[:, None]
    x_dep = ix - shift_v[None, :]
    left_mask = x_dep < 0.0
    right_mask = x_dep > (Nx - 1)
    xc = np.clip(x_dep, 0.0, Nx - 1.0 - 1e-12)
    i0 = xc.astype(np.int64)
    t = xc - i0
    f_flat = f.ravel()
    jv = np.arange(Nv, dtype=np.int64)[None, :]
    base = i0 * Nv + jv
    y1 = f_flat[base]
    y2 = f_flat[base + Nv]
    y0 = f_flat[np.maximum(i0 - 1, 0) * Nv + jv]
    y3 = f_flat[np.minimum(i0 + 2, Nx - 1) * Nv + jv]
    val = y1 + t * (0.5 * (y2 - y0) + t * (y0 - 2.5 * y1 + 2.0 * y2 - 0.5 * y3 + t * (-0.5 * y0 + 1.5 * y1 - 1.5 * y2 + 0.5 * y3)))
    out = np.clip(val, np.minimum(y1, y2), np.maximum(y1, y2))
    if np.any(right_mask):
        if reflect_right:
            xr = np.clip(2.0 * (Nx - 1) - x_dep, 0.0, Nx - 1.0 - 1e-12)
            r0 = xr.astype(np.int64)
            tr = xr - r0
            jv_rev = (Nv - 1) - jv
            b_r = r0 * Nv + jv_rev
            ry1 = f_flat[b_r]
            ry2 = f_flat[b_r + Nv]
            ry0 = f_flat[np.maximum(r0 - 1, 0) * Nv + jv_rev]
            ry3 = f_flat[np.minimum(r0 + 2, Nx - 1) * Nv + jv_rev]
            rval = ry1 + tr * (0.5 * (ry2 - ry0) + tr * (ry0 - 2.5 * ry1 + 2.0 * ry2 - 0.5 * ry3 + tr * (-0.5 * ry0 + 1.5 * ry1 - 1.5 * ry2 + 0.5 * ry3)))
            out = np.where(right_mask, np.clip(rval, np.minimum(ry1, ry2), np.maximum(ry1, ry2)), out)
        else:
            out = np.where(right_mask, 0.0, out)
    if np.any(left_mask):
        out = np.where(left_mask, 0.0 if bc_left is None else bc_left[None, :], out)
    return out


def run_biased_diode_pde(Theta_T, Gamma_emit=1.4, V_bias=6.0, tau=0.15, mu=0.01,
                         L=20.0, Nx=161, Nve=91, Nvi=121, lam_cx=4.0, lam_e=15.0,
                         t_base=200.0, t_run=1050.0, dt=0.15):
    theta = Theta_T * tau
    dx = L / (Nx - 1)
    x = np.linspace(0.0, L, Nx)
    ve = np.linspace(-6.0, 6.0, Nve); dve = ve[1] - ve[0]
    vi = np.linspace(-4.5, 3.0, Nvi); dvi = vi[1] - vi[0]
    sqrt_mu = np.sqrt(mu)

    feM_hot = np.exp(-0.5 * ve**2); feM_hot /= np.sum(feM_hot) * dve
    feM_cold = np.exp(-0.5 * ve**2 / tau); feM_cold /= np.sum(feM_cold) * dve
    fiM = np.exp(-0.5 * vi**2 / theta); fiM /= np.sum(fiM) * dvi

    # Exact 1D Boltzmann CX operator kernel
    K_cx = np.abs(vi[:, None] - vi[None, :]) * dvi
    g_cx = K_cx @ fiM
    assert np.max(np.abs((fiM @ K_cx.T) * fiM - fiM * g_cx)) < 1e-14

    fe_emit_shape = np.where(ve > 0.0, np.exp(-0.5 * ve**2 / tau), 0.0)
    emit_flux_u = np.sum(ve * fe_emit_shape) * dve

    Nint = Nx - 2
    ab = np.zeros((3, Nint))
    ab[0, 1:] = 1.0; ab[1, :] = -2.0; ab[2, :-1] = 1.0

    def solve_poisson(ni, ne):
        rhs = (ne[1:-1] - ni[1:-1]) * (dx**2)
        rhs[-1] -= V_bias
        Phi = np.zeros(Nx)
        Phi[1:-1] = solve_banded((1, 1), ab, rhs, overwrite_ab=False, overwrite_b=True)
        Phi[-1] = V_bias
        E = np.zeros(Nx)
        E[1:-1] = -(Phi[2:] - Phi[:-2]) / (2.0 * dx)
        E[0] = -(Phi[1] - Phi[0]) / dx
        E[-1] = -(Phi[-1] - Phi[-2]) / dx
        return E, Phi

    w_x = np.ones(Nx) * dx; w_x[0] *= 0.5; w_x[-1] *= 0.5
    src_p = 0.5 * (1.0 + np.tanh((x - 7.0) / 1.5))
    src_p /= np.sum(src_p * w_x)

    fe = np.ones((Nx, 1)) * feM_hot[None, :]
    fi = np.ones((Nx, 1)) * fiM[None, :]
    nu_e = 1.0 / lam_e
    cx_fac = dt * sqrt_mu / lam_cx
    shift_ve = ve * dt / dx
    shift_vi = (sqrt_mu * vi) * dt / dx
    hdve = 0.5 * dt / dve
    hdvi = 0.5 * dt * sqrt_mu / dvi

    def record_snap(k, fe, fi, E, Phi):
        im = int(np.argmin(Phi[:int(0.85 * Nx)]))
        low_idx = np.where(Phi < 0.5)[0]
        x_tip = x[low_idx[-1]] if len(low_idx) > 0 else 0.0
        E_tot = 0.5 * vi[None, :] ** 2 + Phi[:, None]
        ni_tr = np.sum(np.where(E_tot < 0.0, fi, 0.0), axis=1) * dvi
        N_tr = float(np.sum(ni_tr * w_x))
        # Exact continuous-cutoff trapped density at x_m (interpolated to exact |v| <= v_b):
        vb_m = np.sqrt(max(0.0, -2.0 * Phi[im]))
        if vb_m > 0.0:
            v_fine = np.linspace(-vb_m, vb_m, 65)
            nitr_m_exact = float(np.trapezoid(np.interp(v_fine, vi, fi[im, :]), v_fine))
        else:
            nitr_m_exact = 0.0
        Ge_net = float(np.sum(ve * fe[Nx // 2, :]) * dve)
        # Incoming accelerated passing-ion beam flux at x_m (excluding slow thermal ions detrapped inside the well):
        # At V_bias=6, upstream passing ions arrive at x_m with v ~ -sqrt(2*V_bias) ~ -3.5; threshold v < -1.5 cleanly separates beam from thermal detrapped tail.
        Gi_beam_m = float(-np.sum(np.where(vi < -1.5, vi * fi[im, :], 0.0)) * dvi)
        return dict(
            t=k * dt, Phi_mid=float(Phi[Nx // 2]), Phi_m=float(Phi[im]),
            x_m=float(x[im]), x_tip=float(x_tip), E_w=float(E[0]),
            nitr_m=nitr_m_exact, N_tr=N_tr, Ge_net=Ge_net, Gi_beam_m=Gi_beam_m,
        )

    def step_loop(fe, fi, G_em, n_steps, rec_steps=()):
        fe_bc = (G_em / emit_flux_u) * fe_emit_shape
        snaps = {}
        # Exact Strang merge: V(dt/2) -> [X - C - V(dt)]^(n-1) -> X - C - V(dt/2)
        ni = np.sum(fi, axis=1) * dvi; ne = np.sum(fe, axis=1) * dve
        E, Phi = solve_poisson(ni, ne)
        fe = sl_shift_v(fe, -E * hdve)
        fi = sl_shift_v(fi, E * hdvi)
        for k in range(1, n_steps + 1):
            fe = sl_shift_x(fe, shift_ve, bc_left=fe_bc, reflect_right=False)
            fi = sl_shift_x(fi, shift_vi, bc_left=None, reflect_right=False)
            ne_n = np.sum(fe, axis=1) * dve
            fe = fe + dt * nu_e * (ne_n[:, None] * np.where((Phi > 1.0)[:, None], feM_hot[None, :], feM_cold[None, :]) - fe)
            fi = np.maximum(0.0, fi + cx_fac * ((fi @ K_cx.T) * fiM[None, :] - fi * g_cx[None, :]))
            Ni_n = np.sum((np.sum(fi, axis=1) * dvi) * w_x)
            dNs = max(0.0, L - Ni_n)
            if dNs > 0.0:
                fi = fi + (dNs * src_p)[:, None] * fiM[None, :]
                fe = fe + (dNs * src_p)[:, None] * feM_hot[None, :]
            ni = np.sum(fi, axis=1) * dvi; ne = np.sum(fe, axis=1) * dve
            E, Phi = solve_poisson(ni, ne)
            if k == n_steps:
                fe = sl_shift_v(fe, -E * hdve)
                fi = sl_shift_v(fi, E * hdvi)
                if k in rec_steps:
                    snaps[k] = record_snap(k, fe, fi, E, Phi)
            elif k in rec_steps:
                fe = sl_shift_v(fe, -E * hdve)
                fi = sl_shift_v(fi, E * hdvi)
                snaps[k] = record_snap(k, fe, fi, E, Phi)
                fe = sl_shift_v(fe, -E * hdve)
                fi = sl_shift_v(fi, E * hdvi)
            else:
                fe = sl_shift_v(fe, -E * (2.0 * hdve))
                fi = sl_shift_v(fi, E * (2.0 * hdvi))
        return fe, fi, snaps

    fe, fi, _ = step_loop(fe, fi, 0.4, int(round(t_base / dt)))
    n_run = int(round(t_run / dt))
    rec = (n_run // 2, n_run)
    fe, fi, snaps = step_loop(fe, fi, Gamma_emit, n_run, rec_steps=rec)
    return snaps[rec[0]], snaps[rec[1]]


def run_floating_boltz_pde(Pi_list=(0.0, 0.5, 1.5, 6.0), tau=0.12, theta=0.03, mu=0.01,
                           g_init=0.6, g_final=2.2, Lhalf=24.0, Nx=141, Nve=81, Nvi=111,
                           lam_cx=8.0, t_equil=160.0, t_run=400.0, dt=0.16):
    dx = Lhalf / (Nx - 1)
    x = np.linspace(0.0, Lhalf, Nx)
    ve = np.linspace(-5.0, 5.0, Nve); dve = ve[1] - ve[0]
    vi = np.linspace(-3.5, 3.5, Nvi); dvi = vi[1] - vi[0]
    sqrt_mu = np.sqrt(mu)

    feM = np.exp(-0.5 * ve**2); feM /= np.sum(feM) * dve
    fiM = np.exp(-0.5 * vi**2 / theta); fiM /= np.sum(fiM) * dvi
    K_cx = np.abs(vi[:, None] - vi[None, :]) * dvi
    g_cx = K_cx @ fiM
    fe_emit = np.where(ve > 0.0, np.exp(-0.5 * ve**2 / tau), 0.0)
    emit_flux_u = np.sum(ve * fe_emit) * dve

    w_x = np.ones(Nx) * dx; w_x[0] *= 0.5; w_x[-1] *= 0.5
    src_p = 0.5 * (1.0 + np.tanh((x - 0.55 * Lhalf) / 1.5))
    src_p /= np.sum(src_p * w_x)
    mask_bulk = x > 0.55 * Lhalf

    def solve_field(ni, ne):
        rho = ni - ne
        seg = 0.5 * (rho[:-1] + rho[1:]) * dx
        E = np.zeros(Nx); E[:-1] = -np.cumsum(seg[::-1])[::-1]
        segE = 0.5 * (E[:-1] + E[1:]) * dx
        Phi = np.zeros(Nx); Phi[:-1] = np.cumsum(segE[::-1])[::-1]
        return E, Phi

    nu_e = 1.0 / 12.0
    cx_fac = dt * sqrt_mu / lam_cx
    shift_ve = ve * dt / dx
    shift_vi = sqrt_mu * vi * dt / dx
    hdve = 0.5 * dt / dve
    hdvi = 0.5 * dt * sqrt_mu / dvi

    def evolve_floating(fe, fi, gc, nu_p, n_steps):
        # Exact Strang merge: V(dt/2) -> [X - C - V(dt)]^(n-1) -> X - C - V(dt/2)
        ni = np.sum(fi, axis=1) * dvi; ne = np.sum(fe, axis=1) * dve
        E, Phi = solve_field(ni, ne)
        fe = sl_shift_v(fe, -E * hdve); fi = sl_shift_v(fi, E * hdvi)
        for k in range(1, n_steps + 1):
            im = int(np.argmin(Phi[:int(0.6 * Nx)]))
            Gep = -np.sum(np.where(ve < 0.0, ve * fe[im, :], 0.0)) * dve
            fe_bc = (gc * Gep / emit_flux_u) * fe_emit
            fe = sl_shift_x(fe, shift_ve, bc_left=fe_bc, reflect_right=True)
            fi = sl_shift_x(fi, shift_vi, bc_left=None, reflect_right=True)
            ne_n = np.sum(fe, axis=1) * dve
            fe = fe + dt * nu_e * (ne_n[:, None] * feM[None, :] - fe)
            fi = np.maximum(0.0, fi + cx_fac * ((fi @ K_cx.T) * fiM[None, :] - fi * g_cx[None, :]))
            if nu_p > 0.0:
                ni_t = np.sum(fi, axis=1) * dvi; ne_t = np.sum(fe, axis=1) * dve
                _, Phi_t = solve_field(ni_t, ne_t)
                isrc = int(0.65 * Nx); im = int(np.argmin(Phi_t[:isrc]))
                if im > 0 and Phi_t[im] < Phi_t[0] - 1e-4:
                    Ptop = min(Phi_t[0], Phi_t[isrc])
                    r_idx = np.where(Phi_t[im:isrc] >= Ptop)[0]
                    ir = im + int(r_idx[0]) if len(r_idx) > 0 else isrc
                    Ei = 0.5 * (vi[None, :] ** 2) + Phi_t[:, None]
                    tmask = (np.arange(Nx)[:, None] <= ir) & (Ei < Ptop)
                    dfp = np.where(tmask, (1.0 - np.exp(-nu_p * dt)) * fi, 0.0)
                    fi = fi - dfp
                    dNp = np.sum((np.sum(dfp, axis=1) * dvi) * w_x)
                    if dNp > 0.0:
                        Neb = np.sum(ne_t[mask_bulk] * w_x[mask_bulk])
                        if Neb > dNp:
                            fe[mask_bulk, :] *= (1.0 - dNp / Neb)
            Ni_n = np.sum((np.sum(fi, axis=1) * dvi) * w_x)
            dNs = max(0.0, Lhalf - Ni_n)
            if dNs > 0.0:
                fi = fi + (dNs * src_p)[:, None] * fiM[None, :]
                fe = fe + (dNs * src_p)[:, None] * feM[None, :]
            ni = np.sum(fi, axis=1) * dvi; ne = np.sum(fe, axis=1) * dve
            E, Phi = solve_field(ni, ne)
            vfac = 1.0 if k == n_steps else 2.0
            fe = sl_shift_v(fe, -E * (vfac * hdve))
            fi = sl_shift_v(fi, E * (vfac * hdvi))
        return fe, fi, E, Phi

    fe0 = np.ones((Nx, 1)) * feM[None, :]
    fi0 = np.ones((Nx, 1)) * fiM[None, :]
    fe0, fi0, _, _ = evolve_floating(fe0, fi0, g_init, 0.0, int(round(t_equil / dt)))

    results = []
    n_run = int(round(t_run / dt))
    for Pi in Pi_list:
        nu_p = Pi * sqrt_mu / lam_cx
        fe, fi, E, Phi = evolve_floating(fe0.copy(), fi0.copy(), g_final, nu_p, n_run)
        ni = np.sum(fi, axis=1) * dvi
        ne = np.sum(fe, axis=1) * dve
        Gi = -np.sum(vi[None, :] * fi, axis=1) * dvi
        isrc = int(0.65 * Nx)
        im = int(np.argmin(Phi[:isrc]))
        Ptop = min(Phi[0], Phi[isrc])
        r_idx = np.where(Phi[im:isrc] >= Ptop)[0]
        ir = im + int(r_idx[0]) if len(r_idx) > 0 else isrc
        q = np.abs(ni - ne) / np.maximum(ni, 1e-12)
        iq = np.where(q[:isrc] > 0.05)[0]
        ise = (int(iq[-1]) + 1) if len(iq) > 0 else 10
        Mse = float(Gi[ise] / max(ni[ise], 1e-12))
        Gi_se = float(Gi[ise])
        ntr_m = float(np.sum(np.where(0.5 * vi**2 + Phi[im] < Ptop, fi[im, :], 0.0)) * dvi)
        results.append(dict(
            Pi=Pi, Phi_w=float(Phi[0]), Phi_m=float(Phi[im]), dip=float(Phi[0] - Phi[im]),
            E_w=float(E[0]), x_m=float(x[im]), x_r=float(x[ir]), M_se=Mse,
            Gi_se=Gi_se, ntr_m=ntr_m,
        ))
    return results


def run_module_2():
    print("========================================================================")
    print("MODULE 2: DIRECT 1D-1V VLASOV-POISSON-EXACT-BOLTZMANN-CX PDE BENCHMARKS")
    print("========================================================================")
    t0 = time.time()
    print("2a. Pure-1D Planar Biased Diode (Pi_perp=0, V_bias=6, tau=0.15, mu=0.01, G_emit=1.4):")
    s_cold_mid, s_cold = run_biased_diode_pde(Theta_T=0.4)
    s_warm_mid, s_warm = run_biased_diode_pde(Theta_T=3.5)

    # Exact 1D Boltzmann-CX trapped density prediction at PDE (Gi_beam_m, Phi_m):
    theta_w = 3.5 * 0.15
    ub_w = abs(s_warm["Phi_m"]) / theta_w
    nitr_th_w = s_warm["Gi_beam_m"] * np.sqrt(np.pi / (2.0 * theta_w)) * np.exp(ub_w) * erf(np.sqrt(ub_w))

    print(f"    Cold (Theta_T=0.4) t={s_cold['t']:6.1f}: Phi_mid={s_cold['Phi_mid']:+6.3f}, x_TIP={s_cold['x_tip']:5.2f}, "
          f"N_tr={s_cold['N_tr']:6.3f}, Ge={s_cold['Ge_net']:.3f} -> GLOBAL AGM/INVERSE COLLAPSE")
    print(f"    Warm (Theta_T=3.5) t={s_warm_mid['t']:6.1f}: Phi_mid={s_warm_mid['Phi_mid']:+6.3f}, x_TIP={s_warm_mid['x_tip']:5.2f}, "
          f"N_tr={s_warm_mid['N_tr']:6.3f}, nitr_m={s_warm_mid['nitr_m']:.3f}")
    print(f"    Warm (Theta_T=3.5) t={s_warm['t']:6.1f}: Phi_mid={s_warm['Phi_mid']:+6.3f}, x_TIP={s_warm['x_tip']:5.2f}, "
          f"N_tr={s_warm['N_tr']:6.3f}, nitr_m={s_warm['nitr_m']:.3f} (1D Boltz theory={nitr_th_w:.3f}) -> STEADY 1D SCL")

    # Strict assertions for Test 2a
    assert s_cold["Phi_mid"] < 0.0 and s_cold["N_tr"] > 15.0 and s_cold["x_tip"] > 12.0, "Cold diode must collapse to AGM/inverse!"
    assert s_warm["Phi_mid"] > 5.8 and s_warm["x_tip"] < 2.0 and s_warm["N_tr"] < 0.3, "Warm diode must remain steady 1D SCL!"
    assert abs(s_warm["N_tr"] - s_warm_mid["N_tr"]) / max(s_warm["N_tr"], 1e-6) < 0.06, "Warm diode must be steady over second half!"
    assert abs(s_warm["nitr_m"] - nitr_th_w) / nitr_th_w < 0.20, "Warm trapped density must match exact 1D Boltzmann formula!"

    print(f"\n2b. Floating 1D-1V Sheath with Lateral Pumping Pi_perp (tau=0.12, th=0.03, mu=0.01, gamma=2.2):")
    fres = run_floating_boltz_pde(Pi_list=(0.0, 0.5, 1.5, 6.0))
    print(f"    {'Pi':>5s} {'Phi_w':>7s} {'Phi_m':>7s} {'x_r':>6s} {'M_se':>6s} {'ntr_m':>7s} {'Gi/Pi':>7s}")
    for r in fres:
        pred = r["Gi_se"] / r["Pi"] if r["Pi"] > 0.0 else np.inf
        print(f"    {r['Pi']:5.2f} {r['Phi_w']:7.3f} {r['Phi_m']:7.3f} {r['x_r']:6.2f} {r['M_se']:6.3f} {r['ntr_m']:7.3f} {pred:7.3f}")

    # Strict assertions for Test 2b
    r0, r05, r15, r60 = fres
    assert r0["x_r"] > 12.0 and r0["M_se"] < 0.15 and r0["Phi_w"] > -0.25, "Pi=0 must collapse to inverse sheath!"
    assert r05["x_r"] > r60["x_r"] + 1.0 and r05["Phi_w"] > r60["Phi_w"] + 0.3, "Pi=0.5 must form extended-TIP SCL!"
    assert r60["x_r"] < 2.6 and r60["Phi_w"] < -0.95 and r60["ntr_m"] < 0.10, "Pi=6.0 must stay thin steady SCL!"
    # Check local pump-dominated scaling ntr_m ~ Gi_se / Pi for Pi=1.5 and 6.0
    for r in (r15, r60):
        assert abs(r["ntr_m"] - r["Gi_se"] / r["Pi"]) / (r["Gi_se"] / r["Pi"]) < 0.25
    print(f"[PASS] Module 2 complete in {time.time() - t0:.1f}s.\n")


# ==============================================================================
# MODULE 3: GATE I -- GLOBAL CURRENT BALANCE & CONSERVED INVENTORY (JC21)
# ==============================================================================
def run_module_3():
    print("========================================================================")
    print("MODULE 3: GATE I -- SURROUNDING BOUNDARIES & GLOBAL BALANCE (JC21 PSST)")
    print("========================================================================")
    # 3a. Partially emitting equipotential wall (JC21 Sec. 3.2: L_emit=9 mm, L_nonemit=391 mm)
    G_inv_wall = 1.0 + 391.0 / 9.0
    assert abs(G_inv_wall - 44.4444) < 1e-3 and 10.0 < G_inv_wall
    print(f"3a. JC21 Sec. 3.2 equipotential wall: Gamma_inv,min = 1 + A_a/A_c = {G_inv_wall:.2f} > Gamma = 10 -> LOCAL SCL FORCED.")

    # 3b. Conserved-inventory 2D bounded cathode (JC21 Sec. 3.3: d=1, Tw=1 eV, Te=4 eV -> tau=0.25)
    tau_jc = 0.25
    K_dl = (1.0 / np.sqrt(tau_jc)) * 0.5881 * np.sqrt(np.pi / 2.0)
    for label, Ra_Rc in [("Area-equivalent R_a/R_c=17.73", 17.73), ("Perimeter ratio A_a/A_c=20.00", 20.0)]:
        G_inv_min = (2.0 / (1.0 + 1.0)) * ((Ra_Rc**2 - 1.0) / (Ra_Rc - 1.0)) * np.sqrt(tau_jc)
        rhos = np.linspace(1.0, Ra_Rc, 1000)
        n_up_rel = (Ra_Rc**2 - 1.0) / ((Ra_Rc**2 - rhos**2) + 2.0 * K_dl * rhos * (rhos - 1.0))
        I_rel = rhos * n_up_rel
        ipk = int(np.argmax(I_rel))
        drop_pct = 100.0 * (1.0 - I_rel[-1] / I_rel[ipk])
        assert 9.0 < G_inv_min < 11.0 and 4.0 < drop_pct < 8.0
        print(
            f"3b. JC21 Sec. 3.3 ({label}): Gamma_inv,min = {G_inv_min:.3f} (sim transition at Gamma > 10); "
            f"I_e peaks at r_v/R_c={rhos[ipk]:.2f} (I_max/I_0={I_rel[ipk]:.2f}) -> {drop_pct:.1f}% turnover at r_v=R_a."
        )
    print("[PASS] Module 3 complete.\n")


# ==============================================================================
# MODULE 4: GATE IIIa -- EXACT RADIAL FLUX-TUBE LOSS-CONE DEPLETION (IDEMA 2026)
# ==============================================================================
def lam_ii_brag_Ar(n_i, Ti_eV=0.08):
    lam_Di = np.sqrt(EPS0 * Ti_eV * E_Q / (n_i * E_Q**2))
    b0 = E_Q**2 / (4.0 * np.pi * EPS0 * 3.0 * Ti_eV * E_Q)
    lnLam = max(2.0, np.log(lam_Di / b0))
    tau_ii = 12.0 * (np.pi**1.5) * (EPS0**2) * np.sqrt(M_AR) * ((Ti_eV * E_Q) ** 1.5) / (n_i * (E_Q**4) * lnLam)
    return np.sqrt(Ti_eV * E_Q / M_AR) * tau_ii


def run_module_4():
    print("========================================================================")
    print("MODULE 4: GATE IIIa -- EXACT FLUX-TUBE LOSS CONE (IDEMA & CAMPANELL 2026)")
    print("========================================================================")
    # 4a. Verify exact analytical solution J_LC = 1 - exp(-2*tau_th) against direct ODE integration
    h_cx_t, h_ii_t, rm_t = 0.20, 0.1843, 1.80
    sol_out = solve_ivp(
        lambda s, F: (h_cx_t + h_ii_t * (rm_t / s) ** 2) * (1.0 - F),
        [1.0, rm_t], [0.0], rtol=1e-12, atol=1e-14,
    )
    F_out_rm = sol_out.y[0, -1]
    sol_in = solve_ivp(
        lambda s, F: -(h_cx_t + h_ii_t * (rm_t / s) ** 2) * (1.0 - F),
        [rm_t, 1.0], [F_out_rm], rtol=1e-12, atol=1e-14,
    )
    J_ode = sol_in.y[0, -1]
    tau_exact = h_cx_t * (rm_t - 1.0) + h_ii_t * rm_t * (rm_t - 1.0)
    J_exact = 1.0 - np.exp(-2.0 * tau_exact)
    assert abs(J_ode - J_exact) < 1e-10
    print(f"[PASS] Radial flux-tube ODE matches J_LC = 1 - exp(-2*tau_th) to {abs(J_ode - J_exact):.2e}.")

    # 4b. Pure-CX exact bounds and Idema Fig. 3 Argon density sweep
    Te, R_cat, T_emit, Ti, lam_cx = 3.0, 1.0e-3, 0.2, 0.08, 5.0e-3
    G_ep = 0.6100
    Th = Ti / T_emit
    H = lam_cx / R_cat
    h_cx = 1.0 / H
    Th_crit_pureCX = 2.0 * np.pi * G_ep**2
    Th_crit_IC26 = 8.0 * np.pi * G_ep**2
    assert abs(Th_crit_pureCX - 2.3380) < 1e-3 and abs(Th_crit_IC26 - 9.3519) < 1e-3
    print(f"4b. Pure-CX steady-branch threshold Theta_T > 2*pi*(G_ep')^2 = {Th_crit_pureCX:.4f} (vs IC26 unbounded {Th_crit_IC26:.4f}).")

    # Verify exact pure-CX full-emission limit formula at Theta_T = 4.0, H = 5.0, d = 2
    Th_test = 4.0
    Ge_max_LC = (1.0 - H * np.log(G_ep * np.sqrt(8.0 * np.pi / Th_test) - 1.0)) ** 2
    rm_test = np.sqrt(Ge_max_LC)
    chk_ratio = G_ep * np.sqrt(8.0 * np.pi / Th_test) / (1.0 + np.exp(-(rm_test - 1.0) / H))
    assert abs(chk_ratio - 1.0) < 1e-12
    print(f"    Pure-CX exact full-emission limit (d=2, H=5, Theta_T=4): Gamma_e,max'^LC = {Ge_max_LC:.4f} (r_full/R_c={rm_test:.4f}).")

    # Sweep N_up at Idema Fig. 3 parameters (Ar, Ti=0.08 eV, Tw=0.2 eV, R_c=1 mm, lam_cx=5 mm)
    v_emit_bar = np.sqrt(2.0 * E_Q * T_emit / (np.pi * M_E))
    print("\n4c. Idema & Campanell (2026) Fig. 3 Argon benchmark vs upstream density N_up:")
    print(f"    {'N_up (m^-3)':>12s} {'lam_ii1(mm)':>12s} {'r_min(Phi=0)':>13s} {'G_emit_fold':>12s} {'G_e_max':>9s}")
    for N_up in [1.0e16, 1.5e16, 2.0e16, 3.0e16, 1.0e17, 1.0e19]:
        Gamma_ep = N_up * np.sqrt(E_Q * Te / (2.0 * np.pi * M_E))
        Ni1 = (Gamma_ep / G_ep) / v_emit_bar
        lii1 = lam_ii_brag_Ar(Ni1, Ti)
        h_ii1 = R_cat / lii1

        def ratio_phi0(ge):
            rm = np.sqrt(ge)
            tcx = h_cx * (rm - 1.0)
            tii = h_ii1 * rm * (rm - 1.0)
            return G_ep * np.sqrt(8.0 * np.pi / Th) * (1.0 - np.exp(-tcx)) / (1.0 - np.exp(-2.0 * (tcx + tii)))

        ge_grid = np.geomspace(1.001, 12.0, 2000)
        rats = np.array([ratio_phi0(g) for g in ge_grid])
        rmin = float(np.min(rats))
        if rmin < 1.0:
            in_win = np.where(rats < 1.0)[0]
            g_lo, g_hi = ge_grid[in_win[0]], ge_grid[in_win[-1]]
            g_hi_ex = brentq(lambda g: ratio_phi0(g) - 1.0, g_hi, min(20.0, g_hi * 1.1))
            m = minimize_scalar(lambda g: g / (ratio_phi0(g) ** Th), bounds=(g_lo, g_hi_ex), method="bounded")
            print(f"    {N_up:12.2e} {lii1*1e3:12.2f} {rmin:13.4f} {m.fun:12.4f} {g_hi_ex:9.4f}")
            if N_up == 1.0e19:
                assert abs(m.fun - 2.7843) < 1e-3 and abs(g_hi_ex - 4.6591) < 1e-3
        else:
            print(f"    {N_up:12.2e} {lii1*1e3:12.2f} {rmin:13.4f} {'NONE':>12s} {'1.0000':>9s}")
            if N_up == 1.0e16:
                assert rmin > 1.20, "At N_up=1e16, Pgain/Ploss > 1.21 everywhere!"

    # Locate exact Coulomb-thermalization density threshold N_up_crit where r_min = 1
    def rmin_of_Nup(logN):
        N_up = 10.0**logN
        Ni1 = (N_up * np.sqrt(E_Q * Te / (2.0 * np.pi * M_E)) / G_ep) / v_emit_bar
        h_ii1 = R_cat / lam_ii_brag_Ar(Ni1, Ti)
        res = minimize_scalar(
            lambda ge: G_ep * np.sqrt(8.0 * np.pi / Th) * (1.0 - np.exp(-h_cx * (np.sqrt(ge) - 1.0)))
            / (1.0 - np.exp(-2.0 * (h_cx * (np.sqrt(ge) - 1.0) + h_ii1 * np.sqrt(ge) * (np.sqrt(ge) - 1.0)))),
            bounds=(1.001, 6.0), method="bounded",
        )
        return res.fun - 1.0

    N_up_crit = 10.0 ** brentq(rmin_of_Nup, 16.0, 16.5, xtol=1e-6)
    print(f"    Exact Coulomb-thermalization threshold opening steady TIP-SCL branch: N_up,crit = {N_up_crit:.3e} m^-3.")
    print("[PASS] Module 4 complete.\n")


# ==============================================================================
# MODULE 5: GATE IIIb -- EXACT SADDLE THEOREM, THREE-BASIN SEPARATRIX & HYSTERESIS (SC25)
# ==============================================================================
def run_module_5():
    print("========================================================================")
    print("MODULE 5: GATE IIIb -- SENGUPTA & CAMPANELL (2025 PoP) EXACT PHASE PLANE")
    print("========================================================================")
    n_emt = 2.29e16
    T_emt, T_e, T_i = 0.5, 2.843, 0.132
    R_ct, R_an = 0.3e-3, 7.5e-3
    L_gap = R_an - R_ct
    alpha = 8.25e5

    cs = np.sqrt(E_Q * T_e / M_AR)
    v_inj = np.sqrt(2.0 * E_Q * T_emt / (np.pi * M_E))
    v_ti_esc = np.sqrt(E_Q * T_i / (2.0 * np.pi * M_AR))
    C_iz = alpha
    C_cx = cs * v_inj / alpha

    D_iz_0 = 0.997
    D_cx_0 = 3.753e-3

    # 5a. Exact closed-form saddle point and hysteresis window
    D_iz_max = L_gap / (-np.log(1.0 - 2.0 * cs / C_iz))
    ratio_q = v_ti_esc / C_cx
    r_v_q = R_ct - D_cx_0 * np.log(1.0 - ratio_q)
    D_iz_min = (R_an - r_v_q) / (-np.log(1.0 - 2.0 * cs / C_iz))

    xi_s = 1.0 + (D_iz_0 / L_gap) * np.log(1.0 - 2.0 * cs / C_iz)
    r_s = R_ct + L_gap * xi_s
    y_s = ((C_cx / v_ti_esc) * (1.0 - np.exp(-L_gap * xi_s / D_cx_0))) ** (T_i / T_emt)

    da1_dxi = -(C_iz / cs) * (L_gap / D_iz_0) * np.exp(-L_gap * (1.0 - xi_s) / D_iz_0)
    da2_dxi = +(C_cx / cs) * (L_gap / D_cx_0) * np.exp(-L_gap * xi_s / D_cx_0)
    da2_dy = -(v_ti_esc / cs) * (T_emt / T_i) * (y_s ** (T_emt / T_i - 1.0))

    J_dim = np.array([
        [y_s * da2_dy, y_s * (da1_dxi + da2_dxi)],
        [(1.0 - xi_s) * da2_dy, (1.0 - xi_s) * da2_dxi - xi_s * da1_dxi],
    ])
    det_J = float(np.linalg.det(J_dim))
    det_formula = -y_s * da2_dy * da1_dxi
    assert abs(det_J - det_formula) < 1e-13 and det_J < 0.0
    evals, evecs = np.linalg.eig(J_dim)
    idx_st = int(np.argmin(evals.real))
    v_st = evecs[:, idx_st].real
    if v_st[1] < 0.0:
        v_st = -v_st
    v_st /= np.linalg.norm(v_st)

    print(f"5a. Exact Saddle (Table I): r_v* = {r_s*1e3:.4f} mm (xi*={xi_s:.6f}), y* = {y_s:.6f}")
    print(f"    det(J_dim) = {det_J:.6f} == -y*(da2/dy)(da1/dxi) (diff={abs(det_J - det_formula):.2e}) < 0 ALWAYS.")
    print(f"    Eigenvalues (cs/L_gap): lambda_u = {evals[1 - idx_st].real:+.4f}, lambda_s = {evals[idx_st].real:+.4f}")
    print(f"    Exact Hysteresis Window (at Delta_cx=3.753 mm): Delta_iz in ({D_iz_min:.4f} m, {D_iz_max:.4f} m).")
    print(f"      -> Fig. 3 (Delta_iz=0.997 m) INSIDE window; Fig. 4 (Delta_iz=2.25 m > {D_iz_max:.4f} m) -> pure AGM.")
    assert D_iz_min < 0.997 < D_iz_max < 2.25

    # 5b. Trace exact stable manifold y_sep(r_v) and corner boundary (LM/TLM lens vs Quench)
    def dimless_rhs(tau_t, s, sign_t=1.0):
        y, xi = np.clip(s[0], 1e-12, 10.0), np.clip(s[1], 0.0, 1.0)
        a1 = (C_iz / cs) * (1.0 - np.exp(-L_gap * (1.0 - xi) / D_iz_0)) - 2.0
        a2 = (C_cx / cs) * (1.0 - np.exp(-L_gap * xi / D_cx_0)) - (v_ti_esc / cs) * (y ** (T_emt / T_i))
        return [sign_t * y * (a1 + a2), sign_t * ((1.0 - xi) * a2 - xi * a1)]

    def trace_sep(sign):
        s0 = [y_s + sign * 1e-5 * v_st[0], xi_s + sign * 1e-5 * v_st[1]]
        def ev(t, s):
            return min(s[0] - 1e-4, 1.0 - s[0], s[1], 1.0 - s[1])
        ev.terminal = True
        return solve_ivp(lambda t, s: dimless_rhs(t, s, -1.0), [0.0, 100.0], s0, events=ev, rtol=1e-11, atol=1e-13, max_step=0.05)

    b_up = trace_sep(+1)
    b_dn = trace_sep(-1)
    xi_sep = np.concatenate([b_dn.y[1][::-1], [xi_s], b_up.y[1]])
    y_sep = np.concatenate([b_dn.y[0][::-1], [y_s], b_up.y[0]])
    r_sep_mm = (R_ct + L_gap * xi_sep) * 1e3

    # Corner boundary bounding LM/TLM lens
    def ev_c(t, s):
        return min(s[0] - 1e-4, 1.0 - s[0], s[1], 1.0 - s[1])
    ev_c.terminal = True
    sol_c = solve_ivp(lambda t, s: dimless_rhs(t, s, -1.0), [0.0, 50.0], [1.0 - 1e-4, 1e-4], events=ev_c, rtol=1e-11, atol=1e-13, max_step=0.05)
    r_lens_max_mm = float(np.max((R_ct + L_gap * sol_c.y[1]) * 1e3))

    def fate(y0, r0_mm):
        xi0 = (r0_mm * 1e-3 - R_ct) / L_gap
        def ev(t, s):
            return min(s[1], 1.0 - s[1], 1.0 - s[0], s[0] - 1e-6)
        ev.terminal = True
        sol = solve_ivp(lambda t, s: dimless_rhs(t, s, +1.0), [0.0, 50.0], [y0, xi0], events=ev, rtol=1e-10, atol=1e-12, max_step=0.05)
        yf, xif = sol.y[0, -1], sol.y[1, -1]
        if xif <= 1e-5:
            return "LM/TLM"
        if xif >= 1.0 - 1e-5:
            return "AGM"
        if yf >= 1.0 - 1e-4:
            return "QUENCH"
        return "OTHER"

    print(f"5b. Three-Basin Partition: Separatrix r_v in [{r_sep_mm[0]:.4f}, {r_sep_mm[-1]:.4f}] mm; LM/TLM lens r_max = {r_lens_max_mm:.4f} mm.")
    for rv_mm, exp_hi in [(0.34, "LM/TLM"), (0.50, "LM/TLM"), (0.80, "QUENCH"), (1.00, "QUENCH")]:
        ys = float(np.interp(rv_mm, r_sep_mm, y_sep))
        f_lo = fate(ys - 0.015, rv_mm)
        f_hi = fate(ys + 0.015, rv_mm)
        assert f_lo == "AGM" and f_hi == exp_hi
        print(f"    r_v={rv_mm:5.2f} mm: y_sep={ys:.4f} | y-0.015 -> {f_lo:6s} | y+0.015 -> {f_hi}")
    assert fate(7.5e15 / n_emt, 0.34) == "LM/TLM"

    # 5c. Pure-CX flux-tube loss-cone shift J_LC(tau_cx) = 1 - exp(-2*(r_v - R_ct)/Delta_cx)
    tau_cx_s = (r_s - R_ct) / D_cx_0
    J_LC_s = 1.0 - np.exp(-2.0 * tau_cx_s)
    y_LC_s = y_s * (J_LC_s ** (-T_i / T_emt))
    y_LC_min = (0.5 / ratio_q) ** (T_i / T_emt)
    assert y_LC_min > 1.14 and y_LC_s > 1.17
    print(f"5c. Pure-CX flux-tube loss cone at Table I: J_LC(r_v*)={J_LC_s:.4f} -> y_LC*={y_LC_s:.4f} (min over all r_v: {y_LC_min:.4f} > 1).")

    # 5d. Finite anode-sheath AGM -> TLM runaway ionization threshold
    for Da_mm in [0.5, 1.0, 2.0]:
        Diz_agm = (Da_mm * 1e-3) / (-np.log(1.0 - 2.0 * cs / C_iz))
        print(f"5d. Finite anode sheath Delta_a={Da_mm:.1f} mm -> AGM breaks down to TLM when Delta_iz < {Diz_agm:.4f} m.")
    print("[PASS] Module 5 complete.\n")


if __name__ == "__main__":
    t_start = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    print(f"========================================================================")
    print(f"ALL PC-1760 VERIFICATION CHECKS PASSED in {time.time() - t_start:.1f}s.")
    print(f"========================================================================")
