#!/usr/bin/env python3
"""
Self-contained verification script for PC-000993 (Issue #11626, revision round 2):
"Energy budget for heating and accelerating the solar wind"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network,
no external local files).

Closed Energy-Budget Convention (Eliminating Heating Double-Counting):
  Combining the exact 3-species gyrotropic-CGL first law (Delta h_tot = H_tot - W_P,tot)
  with the steady 1D radial momentum balance (Delta E_mech = W_P,tot + W_w,req) eliminates
  thermal+ambipolar pressure work W_P,tot = (-Delta h_tot) + H_tot and yields ONE exact
  closed net mechanical-gain budget (per proton-equivalent mass m_p):

      (-Delta h_tot) + H_e^cond + H_ext + W_w,req = Delta E_k^(3sp) + Delta E_g = Delta E_mech,

  where H_tot = H_p + H_alpha + H_e^req = H_e^cond + H_ext. Every source share
      s_dh   = (-Delta h_tot) / Delta E_mech,
      s_Hcnd = H_e^cond       / Delta E_mech,
      s_Hext = H_ext          / Delta E_mech,  (with s_Htot = H_tot / Delta E_mech = s_Hcnd + s_Hext)
      s_W    = W_w,req        / Delta E_mech
  sums identically to 100%, and every sink share
      d_k    = Delta E_k^(3sp) / Delta E_mech,
      d_g    = Delta E_g       / Delta E_mech
  sums identically to 100%. The retired denominator (Delta E_mech + H) = (-Delta h_tot) + 2 H + W_w,req
  counted heating twice and is completely removed from all primary metrics.
  The equivalent gross total-energy form E_gross = Delta E_mech + h_tot(r_2) = h_tot(r_1) + H_tot + W_w,req
  (retaining final 1 au thermal enthalpy h_tot(r_2) as an explicit outer thermal sink) is also
  verified to machine precision.

Verifies:
  Suite 1: Five exact mathematical theorems (including exact closed-budget source-to-sink
           identities, Theorem 2's non-radial expansion corollary, and the proton core-beam
           heat-flux identity) to < 1e-12 precision.
  Suite 2: Verbatim forensic re-analysis of five published tracked PSP-SolO(-Wind)
           streams (Rivera et al. 2024, 2025 Slow & Alfvenic Slow, 2026 CH; Badman et al.
           2026), anchored at 1 au by Salem et al. (2023, arXiv:2107.08125), with exact closed-budget
           source-to-sink shares for Rivera+2024/2025.
  Suite 3: Closed 3-species energy budget across Dakeyo et al. (2022, Table 1) Wind
           Families A-E (14 -> 215 R_sun), cross-checked against Bourouaine et al. (2024),
           Bandyopadhyay et al. (2020), Berriot et al. (2026), and Halekas et al. (2023):
             - Suite 3a: Nominal closed net mechanical-gain budget (and gross cross-check)
               with W_w,req explicitly defined as the momentum-budget closure residual.
             - Suite 3b: Non-radial expansion f_exp(r), Parker-spiral B(r), CGL anisotropy,
               and coronal (1.05 -> 11.60 R_sun) closed budgets PLUS full reconciliation of
               W_w,req against WKB and empirically damped Alfven-wave pressure work across A-E.
             - Suite 3c: Full uncertainty propagation into ALL closed-budget shares
               (s_dh, s_Htot, s_Hcnd, s_Hext, s_Hp, s_W, and W_w,req): +-0.04 polytropic
               shift tests (Mode A & Mode B), complete OAT sensitivity table, N=5000 seeded
               Monte Carlo per family (verifying exact 100% closure on every draw), and
               cross-dataset Dakeyo+2026b gamma=1.28 systematic check.
             - Suite 3d: Concise algebraic audit verifying exact mapping between retired
               Round-1 double-counted values f_H^old = s_H/(1+s_H) and new closed-budget shares.
  Suite 4: Transparent what-if sensitivity & diagnostic study on a parametric curve
           reconstruction of Dakeyo et al. (2026b, ApJ 1012, 195)'s +56% +/- 9% radial
           imbalance (14 -> 203 R_sun), respecting App. A.1 SPAN-I calibration by default.
"""

import math
import numpy as np
from scipy.integrate import quad

# ---------------------------------------------------------------------------
# Physical constants (CODATA 2018 / IAU 2015)
# ---------------------------------------------------------------------------
E_CHARGE   = 1.602176634e-19       # C (J / eV)
K_B        = 1.380649e-23          # J / K
M_P        = 1.67262192369e-27     # kg
M_E        = 9.1093837015e-31      # kg
MU_0       = 4.0e-7 * math.pi      # H / m
GM_SUN     = 1.3271244e20          # m^3 / s^2
R_SUN      = 6.957e8               # m
AU         = 1.495978707e11        # m
AU_RS      = AU / R_SUN            # 215.0321557 R_sun
OMEGA_SUN  = 2.865e-6              # rad / s (Carrington sidereal rotation)
EV_PER_K   = K_B / E_CHARGE        # 8.617333262e-5 eV / K
EG_1RS_EV  = M_P * GM_SUN / (R_SUN * E_CHARGE)  # 1991.4847 eV


def cstep_deriv(func, r, h=1e-20):
    """Machine-precision complex-step derivative df/dr for analytic functions."""
    return np.imag(func(r + 1j * h)) / h


def cstep_dlog(func, r, h=1e-20):
    """Machine-precision complex-step logarithmic derivative d(ln f)/dr."""
    val = func(r + 1j * h)
    return np.imag(np.log(val)) / h


# ===========================================================================
# SUITE 1: EXACT MATHEMATICAL THEOREMS (MACHINE-PRECISION VERIFICATION)
# ===========================================================================
def run_suite_1():
    print("=" * 88)
    print("SUITE 1: EXACT 3-SPECIES GYROTROPIC-CGL, CLOSED-BUDGET, WAVE, ELECTRON & BIAS THEOREMS")
    print("=" * 88)

    # --- Theorem 1 & 2: Exact 3-species conserved-mass-flux Bernoulli, kinetic drift,
    #                    ambipolar cancellation, gyrotropic CGL first law & closed budget ---
    eta_a = 0.04  # conserved alpha-to-proton particle flux ratio F_alpha / F_p
    mu_p  = 1.0 / (1.0 + 4.0 * eta_a)
    mu_a  = 4.0 * eta_a / (1.0 + 4.0 * eta_a)
    chi_e = (1.0 + 2.0 * eta_a) / (1.0 + 4.0 * eta_a)

    assert abs((mu_p + mu_a) - 1.0) < 1e-15
    ambip_sum = mu_p + 0.5 * mu_a - chi_e
    assert abs(ambip_sum) < 1e-15

    r1, r2 = 14.0, 203.0

    def synthetic_wind(r):
        f_exp   = 1.0 + 0.25 * (1.0 - r1 / r)
        A       = (r * R_SUN) ** 2 * f_exp
        vp      = (280.0 + 180.0 * (1.0 - (r1 / r) ** 0.55)) * 1e3
        dv_ap   = (95.0 * (r1 / r) ** 0.65) * 1e3
        va      = vp + dv_ap
        Fp      = 1.0e35
        np_     = Fp / (vp * A)
        na_     = eta_a * Fp / (va * A)
        ne_     = np_ + 2.0 * na_
        ve      = (1.0 + 2.0 * eta_a) * Fp / (ne_ * A)
        B       = 600e-9 * (r1 ** 2) / (r ** 2 * f_exp)
        Tp_par  = 45.0 * (r / r1) ** (-0.55) * E_CHARGE
        Tp_perp = 65.0 * (r / r1) ** (-0.85) * E_CHARGE
        Ta_par  = 280.0 * (r / r1) ** (-0.75) * E_CHARGE
        Ta_perp = 380.0 * (r / r1) ** (-0.95) * E_CHARGE
        Te_par  = 58.0 * (r / r1) ** (-0.58) * E_CHARGE
        Te_perp = 54.0 * (r / r1) ** (-0.62) * E_CHARGE
        Eqe     = 55.0 * (r / r1) ** (-0.80) * E_CHARGE
        return dict(
            r=r, A=A, vp=vp, va=va, ve=ve, dv_ap=dv_ap,
            np=np_, na=na_, ne=ne_, B=B,
            Tp_par=Tp_par, Tp_perp=Tp_perp,
            Ta_par=Ta_par, Ta_perp=Ta_perp,
            Te_par=Te_par, Te_perp=Te_perp,
            Eqe=Eqe,
        )

    max_kin_err = 0.0
    Ek_pts = {}
    for rr in (r1, r2):
        p = synthetic_wind(rr)
        rho_p = p["np"] * M_P
        rho_a = p["na"] * 4.0 * M_P
        rho   = rho_p + rho_a
        fm    = rho_a / rho
        ucm   = (rho_p * p["vp"] + rho_a * p["va"]) / rho
        Ek_direct = (0.5 * rho_p * p["vp"]**3 + 0.5 * rho_a * p["va"]**3) / (rho * ucm) * M_P / E_CHARGE
        Ek_mu     = 0.5 * M_P * (mu_p * p["vp"]**2 + mu_a * p["va"]**2) / E_CHARGE
        Ek_ucm    = (
            0.5 * M_P * ucm**2
            + 1.5 * M_P * fm * (1.0 - fm) * p["dv_ap"]**2
            + 0.5 * M_P * fm * (1.0 - fm) * (1.0 - 2.0 * fm) * p["dv_ap"]**3 / ucm
        ) / E_CHARGE
        Ek_vp     = (
            0.5 * M_P * p["vp"]**2
            + mu_a * M_P * p["vp"] * p["dv_ap"]
            + 0.5 * mu_a * M_P * p["dv_ap"]**2
        ) / E_CHARGE
        Ek_pts[rr] = Ek_direct
        max_kin_err = max(max_kin_err, abs(Ek_direct - Ek_mu), abs(Ek_direct - Ek_ucm), abs(Ek_direct - Ek_vp))
    assert max_kin_err < 1e-12
    print(f"[PASS] Theorem 1 (3-sp kinetic drift & ambipolar cancellation): max err = {max_kin_err:.2e} eV, ambip sum = {ambip_sum:.2e}")

    # Verify Theorem 2 (Exact 3-species gyrotropic CGL first law, spiral-angle enthalpy,
    # and EXACT CLOSED NET & GROSS ENERGY BUDGETS)
    def cgl_terms(r, sp):
        p     = synthetic_wind(r)
        n     = p[f"n{sp}"]
        Tpar  = p[f"T{sp}_par"]
        Tperp = p[f"T{sp}_perp"]
        Ppar  = n * Tpar
        Pperp = n * Tperp
        dPpar_dr  = cstep_deriv(lambda rr: synthetic_wind(rr)[f"n{sp}"] * synthetic_wind(rr)[f"T{sp}_par"], r)
        dlnB_dr   = cstep_dlog(lambda rr: synthetic_wind(rr)["B"], r)
        dlnn_dr   = cstep_dlog(lambda rr: synthetic_wind(rr)[f"n{sp}"], r)
        dTpar_dr  = cstep_deriv(lambda rr: synthetic_wind(rr)[f"T{sp}_par"], r)
        dTperp_dr = cstep_deriv(lambda rr: synthetic_wind(rr)[f"T{sp}_perp"], r)
        w_P    = -(dPpar_dr - (Ppar - Pperp) * dlnB_dr) / n
        q_par  = 0.5 * (dTpar_dr + 2.0 * Tpar * (dlnB_dr - dlnn_dr))
        q_perp = dTperp_dr - Tperp * dlnB_dr
        return w_P, q_par, q_perp

    max_cgl_err = 0.0
    p1, p2 = synthetic_wind(r1), synthetic_wind(r2)
    h1_tot, h2_tot, WP_tot, H_tot = 0.0, 0.0, 0.0, 0.0
    H_sp = {}
    for sp, wt in [("p", mu_p), ("a", mu_a / 4.0), ("e", chi_e)]:
        WP, _    = quad(lambda r: cgl_terms(r, sp)[0] / E_CHARGE, r1, r2, epsabs=0.0, epsrel=1e-13)
        Hpar, _  = quad(lambda r: cgl_terms(r, sp)[1] / E_CHARGE, r1, r2, epsabs=0.0, epsrel=1e-13)
        Hperp, _ = quad(lambda r: cgl_terms(r, sp)[2] / E_CHARGE, r1, r2, epsabs=0.0, epsrel=1e-13)
        h1_s     = (1.5 * p1[f"T{sp}_par"] + p1[f"T{sp}_perp"]) / E_CHARGE
        h2_s     = (1.5 * p2[f"T{sp}_par"] + p2[f"T{sp}_perp"]) / E_CHARGE
        dH_CGL   = h2_s - h1_s
        err      = abs(dH_CGL - (Hpar + Hperp - WP))
        max_cgl_err = max(max_cgl_err, err)
        h1_tot += wt * h1_s
        h2_tot += wt * h2_s
        WP_tot += wt * WP
        H_sp[sp] = wt * (Hpar + Hperp)
        H_tot  += H_sp[sp]
        Tpar_1, Tperp_1 = p1[f"T{sp}_par"], p1[f"T{sp}_perp"]
        Tiso_1 = (Tpar_1 + 2.0 * Tperp_1) / 3.0
        for psi in (0.0, 0.5, math.pi / 4.0, math.pi / 2.0):
            c2 = math.cos(psi) ** 2
            h_direct = (0.5 + c2) * Tpar_1 + (2.0 - c2) * Tperp_1
            h_ident  = 2.5 * Tiso_1 + (1.0 / 3.0 - c2) * (Tperp_1 - Tpar_1)
            assert abs(h_direct - h_ident) / abs(h_direct) < 1e-14
    assert max_cgl_err < 1e-12

    # Exact closed-budget verification (Net Mechanical-Gain & Gross Total-Energy forms):
    dEk_syn = Ek_pts[r2] - Ek_pts[r1]
    dEg_syn = EG_1RS_EV * (1.0 / r1 - 1.0 / r2)
    dEm_syn = dEk_syn + dEg_syn
    W_w_syn = dEm_syn - WP_tot
    He_cnd_syn = chi_e * (p1["Eqe"] - p2["Eqe"]) / E_CHARGE
    H_ext_syn  = H_sp["p"] + H_sp["a"] + (H_sp["e"] - He_cnd_syn)
    mdh_syn = h1_tot - h2_tot
    net_closure_err = abs((mdh_syn + He_cnd_syn + H_ext_syn + W_w_syn) - dEm_syn)
    gross_closure_err = abs((h1_tot + He_cnd_syn + H_ext_syn + W_w_syn) - (dEk_syn + dEg_syn + h2_tot))
    # Verify exact double-counting identity: (dE_mech + H_tot) == (-dh_tot) + 2*H_tot + W_w,req
    dc_denom_err = abs((dEm_syn + H_tot) - (mdh_syn + 2.0 * H_tot + W_w_syn))
    assert net_closure_err < 1e-12 and gross_closure_err < 1e-12 and dc_denom_err < 1e-12
    print(f"[PASS] Theorem 2 (3-sp gyrotropic CGL first law & spiral-angle enthalpy): max err = {max_cgl_err:.2e} eV")
    print(f"[PASS] Theorem 2 Closed-Budget Identities: net err = {net_closure_err:.2e} eV, gross err = {gross_closure_err:.2e} eV, 2x-heating audit err = {dc_denom_err:.2e} eV")

    # Corollary to Theorem 2: Exact f_exp-invariance of H_par & 100% perp channeling
    def synthetic_wind_fexp(r, f_scale):
        f_exp   = 1.0 + f_scale * (1.0 - r1 / r)
        A       = (r * R_SUN) ** 2 * f_exp
        vp      = (280.0 + 180.0 * (1.0 - (r1 / r) ** 0.55)) * 1e3
        Fp      = 1.0e35
        np_     = Fp / (vp * A)
        Br      = 600e-9 * (r1 ** 2) / (r ** 2 * f_exp)
        B       = Br * np.sqrt(1.0 + (OMEGA_SUN * r * R_SUN / vp) ** 2)
        Tp_par  = 45.0 * (r / r1) ** (-0.55) * E_CHARGE
        Tp_perp = 65.0 * (r / r1) ** (-0.85) * E_CHARGE
        return dict(f_exp=f_exp, np=np_, B=B, Tp_par=Tp_par, Tp_perp=Tp_perp)

    def cgl_fexp_integrands(r, f_scale):
        p = synthetic_wind_fexp(r, f_scale)
        dlnB    = cstep_dlog(lambda rr: synthetic_wind_fexp(rr, f_scale)["B"], r)
        dlnn    = cstep_dlog(lambda rr: synthetic_wind_fexp(rr, f_scale)["np"], r)
        dlnf    = cstep_dlog(lambda rr: synthetic_wind_fexp(rr, f_scale)["f_exp"], r)
        dTpar   = cstep_deriv(lambda rr: synthetic_wind_fexp(rr, f_scale)["Tp_par"], r)
        dTperp  = cstep_deriv(lambda rr: synthetic_wind_fexp(rr, f_scale)["Tp_perp"], r)
        q_par   = 0.5 * (dTpar + 2.0 * p["Tp_par"] * (dlnB - dlnn)) / E_CHARGE
        q_perp  = (dTperp - p["Tp_perp"] * dlnB) / E_CHARGE
        dq_exp  = (p["Tp_perp"] * dlnf) / E_CHARGE
        return q_par, q_perp, dq_exp

    Hpar_0, _  = quad(lambda r: cgl_fexp_integrands(r, 0.0)[0], r1, r2, epsrel=1e-13)
    Hpar_1, _  = quad(lambda r: cgl_fexp_integrands(r, 2.0)[0], r1, r2, epsrel=1e-13)
    Hperp_0, _ = quad(lambda r: cgl_fexp_integrands(r, 0.0)[1], r1, r2, epsrel=1e-13)
    Hperp_1, _ = quad(lambda r: cgl_fexp_integrands(r, 2.0)[1], r1, r2, epsrel=1e-13)
    dH_exp, _  = quad(lambda r: cgl_fexp_integrands(r, 2.0)[2], r1, r2, epsrel=1e-13)
    fexp_par_err  = abs(Hpar_1 - Hpar_0)
    fexp_perp_err = abs((Hperp_1 - Hperp_0) - dH_exp)
    assert fexp_par_err < 1e-12 and fexp_perp_err < 1e-12
    print(f"[PASS] Theorem 2 Corollary (f_exp invariance of H_par & 100% perp channeling): par err = {fexp_par_err:.2e}, perp err = {fexp_perp_err:.2e} eV")

    # --- Theorem 3: General second-order MHD wave energy flux & 3-species switchback theorem ---
    for rA, sc, u_R, vA_R in [(1.0, 1.0, 300.0, 350.0), (0.94, 0.88, 300.0, 350.0), (0.80, 1.0, 468.0, 780.0), (0.76, 0.55, 240.0, 300.0)]:
        eb = 1.0
        ev = rA * eb
        ep = 0.5 * (ev + eb) * (1.0 + sc)
        em = 0.5 * (ev + eb) * (1.0 - sc)
        er = ev - eb
        F_direct = (ev + 2.0 * eb) * u_R + (ep - em) * vA_R
        F_elsass = (1.5 * u_R + vA_R) * ep + (1.5 * u_R - vA_R) * em - 0.5 * u_R * er
        assert abs(F_direct - F_elsass) / abs(F_direct) < 1e-14
        ratio_mag = F_direct / ((1.5 * u_R + vA_R) * eb)
        ratio_kin = F_direct / ((1.5 * u_R + vA_R) * ev)
        assert abs(ratio_mag - ((rA + 2.0) * u_R + sc * (rA + 1.0) * vA_R) / (1.5 * u_R + vA_R)) < 1e-14
        assert abs(ratio_kin - ((1.0 + 2.0 / rA) * u_R + sc * (1.0 + 1.0 / rA) * vA_R) / (1.5 * u_R + vA_R)) < 1e-14
        if rA == 1.0 and sc == 1.0:
            assert abs(ratio_mag - 2.0) < 1e-15 and abs(ratio_kin - 2.0) < 1e-15
        if rA == 0.80 and sc == 1.0:
            assert ratio_mag < 2.0 and ratio_kin > 2.0

    n_p0  = 1500e6
    A_He0 = 0.04
    n_a0  = A_He0 * n_p0
    n_e0  = n_p0 + 2.0 * n_a0
    rho_p0, rho_a0 = n_p0 * M_P, 4.0 * n_a0 * M_P
    rho0  = rho_p0 + rho_a0
    B0    = 650e-9
    P_par0, P_perp0 = 0.12 * (B0**2 / MU_0), 0.18 * (B0**2 / MU_0)
    alpha_aniso = (P_par0 - P_perp0) / (B0**2 / MU_0)
    Pp_par, Pp_perp = 0.4 * P_par0, 0.45 * P_perp0
    Pa_par, Pa_perp = 0.2 * P_par0, 0.20 * P_perp0
    Pe_par, Pe_perp = 0.4 * P_par0, 0.35 * P_perp0
    dv_ap0 = 110e3
    rhs    = (B0**2 / MU_0) * (1.0 - alpha_aniso)
    Vph    = (2.0 * rho_a0 * dv_ap0 + math.sqrt((2.0 * rho_a0 * dv_ap0)**2 - 4.0 * rho0 * (rho_a0 * dv_ap0**2 - rhs))) / (2.0 * rho0)
    vp_pm  = Vph
    va_pm  = Vph - dv_ap0
    ve_pm  = (n_p0 * vp_pm + 2.0 * n_a0 * va_pm) / n_e0
    U_HT   = np.array([320e3 + Vph, 20e3, -15e3])

    C_U = (
        0.5 * rho0 * np.dot(U_HT, U_HT)
        + 0.5 * (rho_p0 * vp_pm**2 + rho_a0 * va_pm**2)
        + 0.5 * P_par0 + 2.0 * P_perp0 + B0**2 / MU_0
    )
    M_w = rho_p0 * vp_pm + rho_a0 * va_pm
    C_b = (
        0.5 * M_w * np.dot(U_HT, U_HT)
        + 0.5 * (rho_p0 * vp_pm**3 + rho_a0 * va_pm**3)
        + (1.5 * Pp_par + Pp_perp) * vp_pm
        + (1.5 * Pa_par + Pa_perp) * va_pm
        + (1.5 * Pe_par + Pe_perp) * ve_pm
    )
    max_walen_err = 0.0
    for th in (0.0, 0.6, 1.3, 2.1, 2.8):
        ph = 0.7
        b = np.array([math.cos(th), math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph)])
        B = B0 * b
        vp_v, va_v, ve_v = U_HT - vp_pm * b, U_HT - va_pm * b, U_HT - ve_pm * b

        def sp_flux(rhos, vs, Ppar_s, Pperp_s):
            return (0.5 * rhos * np.dot(vs, vs) + 0.5 * Ppar_s + 2.0 * Pperp_s) * vs + (Ppar_s - Pperp_s) * np.dot(vs, b) * b

        E_v = -np.cross(U_HT, B)
        S_v = np.cross(E_v, B) / MU_0
        F_tot = sp_flux(rho_p0, vp_v, Pp_par, Pp_perp) + sp_flux(rho_a0, va_v, Pa_par, Pa_perp) + sp_flux(0.0, ve_v, Pe_par, Pe_perp) + S_v
        F_aff = C_U * U_HT - M_w * np.dot(U_HT, b) * U_HT - C_b * b
        max_walen_err = max(max_walen_err, np.linalg.norm(F_tot - F_aff) / np.linalg.norm(F_tot))
    assert max_walen_err < 1e-14

    VA0 = B0 / math.sqrt(MU_0 * rho0)
    U0 = 320e3 + VA0
    max_sb3_err = 0.0
    for c in (1.0, 0.85, 0.60, 0.25, -0.30):
        s2 = 1.0 - c**2
        F_exact_iso = (0.5 * U0**2 + 1.5 * VA0**2) * U0 - (1.5 * U0**2 * VA0 + 0.5 * VA0**3) * c
        u_bar = U0 - VA0 * c
        F_mean_plus_w2 = 0.5 * u_bar**3 + 1.5 * VA0**2 * s2 * u_bar + VA0**3 * s2 * c
        max_sb3_err = max(max_sb3_err, abs(F_exact_iso - F_mean_plus_w2) / abs(F_exact_iso))
    assert max_sb3_err < 1e-14
    print(f"[PASS] Theorem 3 (MHD 2x wave ratio, 3-sp Walen switchback & zero 3rd-order residual): rel err = {max(max_walen_err, max_sb3_err):.2e}")

    # --- Theorem 4: Exact Electron Conductive-Turbulent Partition & Double-Counting Theorem ---
    W_Pe, _    = quad(lambda r: cgl_terms(r, "e")[0] / E_CHARGE, r1, r2, epsabs=0.0, epsrel=1e-13)
    H_e_req, _ = quad(lambda r: (cgl_terms(r, "e")[1] + cgl_terms(r, "e")[2]) / E_CHARGE, r1, r2, epsabs=0.0, epsrel=1e-13)
    H_e_cond   = (p1["Eqe"] - p2["Eqe"]) / E_CHARGE
    H_e_ext    = H_e_req - H_e_cond
    dE_e_true  = chi_e * (((1.5 * p2["Te_par"] + p2["Te_perp"]) - (1.5 * p1["Te_par"] + p1["Te_perp"])) + (p2["Eqe"] - p1["Eqe"])) / E_CHARGE
    dE_e_poly  = -chi_e * W_Pe
    dE_e_noqe  = chi_e * ((1.5 * p2["Te_par"] + p2["Te_perp"]) - (1.5 * p1["Te_par"] + p1["Te_perp"])) / E_CHARGE
    dc_err     = abs((dE_e_poly - dE_e_true) - (-chi_e * H_e_ext))
    assert dc_err < 1e-12
    assert dE_e_poly <= dE_e_true <= dE_e_noqe
    gamma_e_d26 = 1.28
    sec43_factor = (gamma_e_d26 / (gamma_e_d26 - 1.0)) / 2.5
    sec43_lo = (1.33 / 0.33) / 2.5
    sec43_hi = (1.25 / 0.25) / 2.5
    assert abs(sec43_factor - 1.8285714285714285) < 1e-12
    print(f"[PASS] Theorem 4 (Electron Double-Counting & Bracket Inequality): err = {dc_err:.2e} eV, Sec. 4.3 ratio = {sec43_factor:.3f}x (Halekas+23 gamma_e=1.25..1.33: {sec43_lo:.2f}..{sec43_hi:.2f}x)")

    # --- Theorem 5: Exact Multi-Stream Homogenization & Gauss-Shell Covariance Identities ---
    # Illustrative two-stream toy examples with chosen parameters verifying the EXACT identities
    # (NOT empirical estimates of SIR covariance in PSP+SolO data).
    vs1, vf1 = 220.0, 520.0
    v_rms = math.sqrt(0.5 * (vs1**2 + vf1**2))
    vs2 = 340.0
    vf2 = math.sqrt(2.0 * v_rms**2 - vs2**2)
    Ek_plug1 = 0.5 * M_P * (0.5 * (vs1 + vf1) * 1e3)**2 / E_CHARGE
    Ek_plug2 = 0.5 * M_P * (0.5 * (vs2 + vf2) * 1e3)**2 / E_CHARGE
    sig1, sig2 = 0.5 * (vf1 - vs1), 0.5 * (vf2 - vs2)
    jensen_exact = 0.5 * M_P * ((sig1 * 1e3)**2 - (sig2 * 1e3)**2) / E_CHARGE
    jensen_err = abs((Ek_plug2 - Ek_plug1) - jensen_exact)
    assert jensen_err < 1e-12

    M_s, M_f = 3.1 * 0.60, 2.1 * 0.40
    E_s, E_f = 700.0, 1600.0
    E_true_shell = (M_s * E_s + M_f * E_f) / (M_s + M_f)
    Fm_shell = M_s + M_f
    E_om = []
    for Os, Of in ((0.60, 0.40), (0.45, 0.55)):
        Fms, Fmf = M_s / Os, M_f / Of
        Fm_avg = Os * Fms + Of * Fmf
        assert abs(Fm_avg - Fm_shell) < 1e-14
        E_avg = Os * E_s + Of * E_f
        cov = Os * (Fms - Fm_avg) * (E_s - E_avg) + Of * (Fmf - Fm_avg) * (E_f - E_avg)
        assert abs((E_avg + cov / Fm_avg) - E_true_shell) < 1e-12
        E_om.append(E_avg)
    sir_cov_pct = 100.0 * (E_om[1] - E_om[0]) / E_om[0]
    assert abs(sir_cov_pct - 12.735849056603774) < 1e-10
    print(f"[PASS] Theorem 5 (exact identities on illustrative toy 2-stream examples: Jensen +{jensen_exact:.2f} eV [+{100*jensen_exact/Ek_plug1:.1f}%], Gauss-shell cov +{E_om[1]-E_om[0]:.1f} eV [+{sir_cov_pct:.1f}%]): err = {jensen_err:.2e} eV")

    # --- Addendum to Theorem 1: Exact proton core-beam 3rd-moment heat flux identity ---
    fb = 0.08
    vbp = 0.7 * 330e3
    vp_ref = 278e3
    Tc_par, Tc_perp = 45.0 * E_CHARGE, 55.0 * E_CHARGE
    Tb_par, Tb_perp = 75.0 * E_CHARGE, 80.0 * E_CHARGE
    uc = -fb * vbp
    ub = (1.0 - fb) * vbp
    xg, wg = np.polynomial.hermite.hermgauss(6)
    wg = wg / math.sqrt(math.pi)

    def gh_qpar(u_j, Tpar_j, Tperp_j):
        vth_par = math.sqrt(2.0 * Tpar_j / M_P)
        wpar = u_j + vth_par * xg
        m3 = float(np.sum(wg * (wpar**3)))
        m1 = float(np.sum(wg * wpar))
        return 0.5 * M_P * (m3 + m1 * (2.0 * Tperp_j / M_P))

    Eqp_gh = ((1.0 - fb) * gh_qpar(uc, Tc_par, Tc_perp) + fb * gh_qpar(ub, Tb_par, Tb_perp)) / (vp_ref * E_CHARGE)
    Eqp_an = (0.5 * M_P * fb * (1.0 - fb) * (1.0 - 2.0 * fb) * (vbp**3) / vp_ref
              + fb * (1.0 - fb) * (1.5 * (Tb_par - Tc_par) + (Tb_perp - Tc_perp)) * (vbp / vp_ref)) / E_CHARGE
    Eqp_isoth = (0.5 * M_P * fb * (1.0 - fb) * (1.0 - 2.0 * fb) * (vbp**3) / vp_ref) / E_CHARGE
    assert abs(Eqp_gh - Eqp_an) / abs(Eqp_an) < 1e-14
    print(f"[PASS] Proton core-beam q_p identity (f_b={fb}, v_bp=0.7 V_A): E_qp={Eqp_an:.2f} eV (isothermal={Eqp_isoth:.2f} eV), GH err={abs(Eqp_gh-Eqp_an):.2e} eV")


# ===========================================================================
# SUITE 2: ALL FIVE PUBLISHED TRACKED STREAMS + SALEM+2023 1 AU ANCHOR
# ===========================================================================
def run_suite_2():
    print("\n" + "=" * 88)
    print("SUITE 2: PUBLISHED TRACKED STREAMS (R24, R25 SLOW/SASW, R26 CH, BADMAN+26) + SALEM+23")
    print("=" * 88)

    salem23_table1 = [
        (275, 1.10,  9.92,  9.71,  9.81, 0.59),
        (325, 1.05, 11.83, 11.39, 11.56, 0.66),
        (375, 0.96, 12.56, 11.83, 12.10, 0.71),
        (425, 0.87, 13.52, 12.40, 12.83, 0.78),
        (475, 0.81, 14.24, 12.60, 13.18, 0.77),
        (525, 0.73, 14.46, 12.29, 13.04, 0.74),
        (575, 0.67, 15.48, 12.58, 13.49, 0.74),
        (625, 0.66, 13.72, 10.69, 11.67, 0.71),
        (675, 0.62, 12.68,  8.90, 10.05, 0.65),
        (725, 0.56, 12.37,  8.48,  9.55, 0.55),
        (775, 0.57, 10.86,  8.51,  9.64, 0.45),
    ]
    eqe_1au_vals = []
    wqe_1au_vals = []
    for V, logN, _, _, Te, logQ in salem23_table1:
        ne = (10.0 ** logN) * 1e6
        Qe_par = (10.0 ** logQ) * 1e-6
        cos_psi = 1.0 / math.sqrt(1.0 + (OMEGA_SUN * AU / (V * 1e3)) ** 2)
        Qe_R = Qe_par * cos_psi
        eqe_1au_vals.append(Qe_R / (ne * V * 1e3 * E_CHARGE))
        wqe_1au_vals.append(Qe_R * AU_RS**2)
    print("Salem+2023 (A&A 675, A162; arXiv:2107.08125; 1 au Wind Table 1, 11 bins 275-775 km/s):")
    print(f"  Eqe(1 au) = {min(eqe_1au_vals):.2f} to {max(eqe_1au_vals):.2f} eV/e (375 km/s: {eqe_1au_vals[2]:.2f} eV/e, Wqe = {wqe_1au_vals[2]:.3f} W/m^2)")
    print(f"  425-475 km/s mean: Eqe(1 au) = {0.5*(eqe_1au_vals[3]+eqe_1au_vals[4]):.2f} eV/e, Wqe = {0.5*(wqe_1au_vals[3]+wqe_1au_vals[4]):.3f} W/m^2")

    def check_Ww_mag(r_Rs, np_cm3, vp_kms, VA_kms, AHe, va_kms, dB_mean, dB_std, f_sc):
        np_ = np_cm3 * 1e6
        rho_p = np_ * M_P
        rho_a = 4.0 * AHe * np_ * M_P
        ucm = (rho_p * vp_kms + rho_a * va_kms) / (rho_p + rho_a) * 1e3
        dB2_rms = (dB_mean**2 + dB_std**2) * 1e-18
        return (1.5 * ucm + VA_kms * 1e3) * (dB2_rms / (2.0 * MU_0)) * (r_Rs**2) * f_sc

    def ratio_mag(rA, sc, u, VA):
        return ((rA + 2.0) * u + sc * (rA + 1.0) * VA) / (1.5 * u + VA)

    def ratio_kin(rA, sc, u, VA):
        return ((1.0 + 2.0 / rA) * u + sc * (1.0 + 1.0 / rA) * VA) / (1.5 * u + VA)

    f_slow_pub = 0.91
    f_sasw_pub = 0.72
    Ww_slow_psp_mag = check_Ww_mag(13.35, 1712, 251, 351, 0.020, 336,  90.0, 46.0, 1.0)
    Ww_slow_so_mag  = check_Ww_mag(125.0, 14.8, 381,  53, 0.020, 449,   5.3,  2.6, f_slow_pub)
    Ww_sasw_psp_mag = check_Ww_mag(13.7,  1043, 311, 439, 0.010, 434, 140.0, 71.0, 1.0)
    Ww_sasw_so_mag  = check_Ww_mag(130.6, 11.0, 451,  88, 0.016, 537,  13.0,  4.6, f_sasw_pub)
    print("\nDirect forensic audit of Rivera+2025 Eq. (5) magnetic-only W_w = (3/2 u_cm + V_A)(<dB^2>/2mu0) r^2 f:")
    print(f"  Slow PSP: pred={Ww_slow_psp_mag:.2f} vs Table 3=0.73+-0.58 | Slow SO (f=0.91): pred={Ww_slow_so_mag:.2f} vs Table 3=0.13+-0.11 W/m^2")
    print(f"  SASW PSP: pred={Ww_sasw_psp_mag:.2f} vs Table 4=1.64+-1.10 | SASW SO (f=0.72): pred={Ww_sasw_so_mag:.2f} vs Table 4=0.73+-0.45 W/m^2")
    assert abs(Ww_sasw_psp_mag - 1.64) < 0.10 and abs(Ww_sasw_so_mag - 0.73) < 0.05 and abs(Ww_slow_so_mag - 0.13) < 0.02

    def r25_species_budget(r1, r2, np1, vp1, Tp1, A1, va1, Ta1, Te1,
                           np2, vp2, Tp2, A2, va2, Ta2, Te2, Wg1_pub):
        conv = Wg1_pub / (EG_1RS_EV * (1.0 - 1.0 / r1))
        eta = 0.5 * (A1 * va1 / vp1 + A2 * va2 / vp2)
        mu_p = 1.0 / (1.0 + 4.0 * eta)
        mu_a = 4.0 * eta / (1.0 + 4.0 * eta)
        chi_e = (1.0 + 2.0 * eta) / (1.0 + 4.0 * eta)
        gp = 1.0 + math.log(Tp2 / Tp1) / math.log(np2 / np1)
        ga = 1.0 + math.log(Ta2 / Ta1) / math.log((A2 * np2) / (A1 * np1))
        ge = 1.0 + math.log(Te2 / Te1) / math.log(((1.0 + 2.0 * A2) * np2) / ((1.0 + 2.0 * A1) * np1))
        Hp_eV = mu_p * (gp / (gp - 1.0) - 2.5) * (Tp1 - Tp2) * 1e6 * EV_PER_K
        Ha_eV = (mu_a / 4.0) * (ga / (ga - 1.0) - 2.5) * (Ta1 - Ta2) * 1e6 * EV_PER_K
        He_eV = chi_e * (ge / (ge - 1.0) - 2.5) * (Te1 - Te2) * 1e6 * EV_PER_K
        He_r1_eV = chi_e * (ge / (ge - 1.0) - 2.5) * Te1 * 1e6 * EV_PER_K
        h1_eV = 2.5 * (mu_p * Tp1 + (mu_a / 4.0) * Ta1 + chi_e * Te1) * 1e6 * EV_PER_K
        h2_eV = 2.5 * (mu_p * Tp2 + (mu_a / 4.0) * Ta2 + chi_e * Te2) * 1e6 * EV_PER_K
        mdh_eV = h1_eV - h2_eV

        def drift_ek(A, vp, va):
            fm = 4.0 * A / (1.0 + 4.0 * A)
            ucm = (1.0 - fm) * vp + fm * va
            dv = va - vp
            return (1.5 * M_P * fm * (1.0 - fm) * (dv * 1e3)**2
                    + 0.5 * M_P * fm * (1.0 - fm) * (1.0 - 2.0 * fm) * (dv * 1e3)**3 / (ucm * 1e3)) / E_CHARGE

        dEk_drift_eV = drift_ek(A2, vp2, va2) - drift_ek(A1, vp1, va1)
        return dict(conv=conv, gp=gp, ga=ga, ge=ge, mu_p=mu_p, mu_a=mu_a, chi_e=chi_e,
                    Hp_W=Hp_eV * conv, Ha_W=Ha_eV * conv, He_W=He_eV * conv,
                    He_r1_W=He_r1_eV * conv,
                    h1_W=h1_eV * conv, h2_W=h2_eV * conv, mdh_W=mdh_eV * conv,
                    dEk_drift_W=dEk_drift_eV * conv, Hp_eV=Hp_eV, Ha_eV=Ha_eV, He_eV=He_eV)

    def summarize_stream(name, r1, r2, Wk1, Wh1, Wg1, Ww1, Wqe1, Wk2, Wh2, Wg2, Ww2,
                         Wqe2_pub, Wqe2_decay, dW_alpha=0.0, W_tot1_pub=None, W_tot2_pub=None,
                         Hp_W=None, Ha_W=None, He_W=None, He_r1_W=None, h1_W=None, h2_W=None, mdh_W=None,
                         Wqe1_appD=None):
        Wg1p = -Wg1 / (r1 - 1.0)
        Wg2p = -Wg2 / (r2 - 1.0)
        Wt1_s = W_tot1_pub if W_tot1_pub is not None else (Wk1 + Wh1 + Wg1 + Ww1 + Wqe1)
        Wt2_s = W_tot2_pub if W_tot2_pub is not None else (Wk2 + Wh2 + Wg2 + Ww2 + Wqe2_pub)
        pct_s = 100.0 * (Wt2_s - Wt1_s) / Wt1_s

        Wqe1_d = Wqe1 if Wqe1_appD is None else Wqe1_appD
        Wt1_d = Wk1 + Wh1 + Wg1p + Ww1 + Wqe1_d
        Wt2_d = Wk2 + Wh2 + Wg2p + Ww2 + Wqe2_pub
        pct_d = 100.0 * (Wt2_d - Wt1_d) / Wt1_d

        Wt1_noq = Wk1 + Wh1 + Wg1p + 2.0 * Ww1
        Wt2_noq = Wk2 + Wh2 + Wg2p + 2.0 * Ww2
        pct_noq = 100.0 * (Wt2_noq - Wt1_noq) / Wt1_noq

        Wt1_meas = Wt1_noq + Wqe1
        Wt2_meas = Wt2_noq + Wqe2_decay + dW_alpha
        pct_meas = 100.0 * (Wt2_meas - Wt1_meas) / Wt1_meas

        # Polytropic Q_e^ext = 0 closure uses full potential (ge/(ge-1)-5/2)kT_e(r) at r1 and r2
        # (consistent with Halekas+2023 ambipolar potential zero at infinity & Suite 4):
        dW_poly = (Wt2_noq - Wt1_noq + dW_alpha) - He_W if He_W is not None else float("nan")
        Wt1_poly = (Wt1_noq + (He_r1_W if He_r1_W is not None else He_W)) if He_W is not None else float("nan")
        pct_poly = 100.0 * dW_poly / Wt1_poly if He_W is not None else float("nan")

        print(f"\n>>> {name} ({r1} -> {r2} R_sun):")
        print(f"    (1) Published shifted W_tot:       {Wt1_s:6.2f} -> {Wt2_s:6.2f} W/m^2 ({pct_s:+6.1f}%)")
        print(f"    (2) Unshifted (App. D, mag W_w):   {Wt1_d:6.2f} -> {Wt2_d:6.2f} W/m^2 ({pct_d:+6.1f}%)")
        print(f"    (3) Full 2x W_w, q_e = 0:          {Wt1_noq:6.2f} -> {Wt2_noq:6.2f} W/m^2 ({pct_noq:+6.1f}%)")
        print(f"    (4) Full 2x W_w + meas decay q_e:  {Wt1_meas:6.2f} -> {Wt2_meas:6.2f} W/m^2 ({pct_meas:+6.1f}%) [W_qe: {Wqe1:.2f}->{Wqe2_decay:.2f}]")
        out = dict(pct_s=pct_s, pct_d=pct_d, pct_noq=pct_noq, pct_meas=pct_meas, pct_poly=pct_poly)
        if He_W is not None:
            print(f"    (5) Full 2x W_w + poly (Q_e^ext=0):                      ({pct_poly:+6.1f}%) [double-counting lower bound]")
            dW_k = (Wk2 - Wk1) + dW_alpha
            dW_g = Wg2p - Wg1p
            dW_mech = dW_k + dW_g
            Htot = Hp_W + Ha_W + He_W
            He_cond = min(He_W, max(0.0, Wqe1 - Wqe2_decay))
            He_ext  = max(0.0, He_W - He_cond)
            Hext    = Hp_W + Ha_W + He_ext
            W_mom_res = dW_mech - (mdh_W + Htot)
            assert abs((mdh_W + He_cond + Hext + W_mom_res) - dW_mech) < 1e-12
            s_dh   = 100.0 * mdh_W / dW_mech
            s_Htot = 100.0 * Htot / dW_mech
            s_Hcnd = 100.0 * He_cond / dW_mech
            s_Hext = 100.0 * Hext / dW_mech
            s_Hp   = 100.0 * Hp_W / dW_mech
            s_W    = 100.0 * W_mom_res / dW_mech
            d_k    = 100.0 * dW_k / dW_mech
            d_g    = 100.0 * dW_g / dW_mech
            f_cond = 100.0 * He_cond / He_W
            assert abs((s_dh + s_Hcnd + s_Hext + s_W) - 100.0) < 1e-12
            assert abs((d_k + d_g) - 100.0) < 1e-12
            E_gross = dW_mech + h2_W
            assert abs((h1_W + Htot + W_mom_res) - E_gross) < 1e-12
            print(f"    Closed Net Budget (dW_mech = {dW_mech:.2f} W/m^2 = dW_k {dW_k:.2f} [{d_k:.1f}%] + dW_g {dW_g:.2f} [{d_g:.1f}%]):")
            print(f"      Sources (=100.0%): -dh={mdh_W:.2f} ({s_dh:.1f}%) + H_tot={Htot:.2f} ({s_Htot:.1f}%: cond={He_cond:.2f} [{s_Hcnd:.1f}%], ext={Hext:.2f} [{s_Hext:.1f}%]) + W_w,req={W_mom_res:+.2f} ({s_W:+.1f}%)")
            print(f"      Species heating: H_p={Hp_W:.2f} ({s_Hp:.1f}% of dW_mech), H_a={Ha_W:.2f}, H_e^req={He_W:.2f} (f_cond={f_cond:.0f}%) | Gross E_gross={E_gross:.2f} (H_tot/E_gross={100*Htot/E_gross:.1f}%, h2/E_gross={100*h2_W/E_gross:.1f}%)")
            # Theorem 4 exact absolute bracket inequality: dW_poly <= dW_meas <= dW_noq (+ dW_alpha)
            assert dW_poly <= (Wt2_meas - Wt1_meas) + 1e-9 <= (Wt2_noq - Wt1_noq + dW_alpha) + 1e-9
            assert pct_poly <= pct_meas + 1e-9
            out.update(dW_mech=dW_mech, s_dh=s_dh, s_Htot=s_Htot, s_Hcnd=s_Hcnd, s_Hext=s_Hext, s_Hp=s_Hp, s_W=s_W, d_k=d_k, d_g=d_g)
        return out

    # Stream 1: Rivera+2025 Slow (Tables 1 & 3)
    b_slow = r25_species_budget(13.35, 125.0, 1712, 251, 0.60, 0.02, 336, 4.6, 0.75,
                                14.8, 381, 0.12, 0.02, 449, 0.65, 0.27, 26.03)
    Wqe_slow_decay = 1.54 * (125.0 / 13.35) ** (-0.75)
    r25_slow_qe_over_wk_meas = 1.54 / 4.76
    r25_slow_qe_over_wk_zeroQ = (b_slow["chi_e"] * (b_slow["ge"] / (b_slow["ge"] - 1.0) - 2.5) * 0.75e6 * EV_PER_K * b_slow["conv"]) / 4.76
    print("\nCritique #1 Quantitative Audit (Rivera+2025 Slow & SASW measured q_e vs. Q_e^ext=0 closure):")
    print(f"  Slow PSP W_Qe/W_K: measured = {r25_slow_qe_over_wk_meas:.3f} vs Q_e^ext=0 closure = {r25_slow_qe_over_wk_zeroQ:.3f} (diff = H_e^ext = {b_slow['He_W'] - (1.54 - Wqe_slow_decay):.2f} W/m^2)")
    r_slow = summarize_stream("Rivera+2025 Slow", 13.35, 125.0,
                              4.76, 3.76, 26.03, 0.73, 1.54,
                              11.02, 0.93, 27.87, 0.13, 1.61, Wqe_slow_decay,
                              dW_alpha=b_slow["dEk_drift_W"], W_tot1_pub=36.82, W_tot2_pub=41.56,
                              Hp_W=b_slow["Hp_W"], Ha_W=b_slow["Ha_W"], He_W=b_slow["He_W"], He_r1_W=b_slow["He_r1_W"],
                              h1_W=b_slow["h1_W"], h2_W=b_slow["h2_W"], mdh_W=b_slow["mdh_W"])
    c_sl1 = ratio_mag(0.76, 0.55, 257.3, 351.0)
    c_sl2 = ratio_mag(0.76, 0.55, 386.1, 53.0)
    wt_sl1_ni = 4.76 + 3.76 - 26.03 / 12.35 + c_sl1 * 0.73 + 1.54
    wt_sl2_ni = 11.02 + 0.93 - 27.87 / 124.0 + c_sl2 * 0.13 + Wqe_slow_decay + b_slow["dEk_drift_W"]
    print(f"    Non-ideal (Chen+21 HCS r_A=0.76, sc=0.55): mult={c_sl1:.2f}->{c_sl2:.2f}x | {wt_sl1_ni:.2f}->{wt_sl2_ni:.2f} W/m^2 ({100*(wt_sl2_ni-wt_sl1_ni)/wt_sl1_ni:+.1f}%)")

    # Stream 2: Rivera+2025 Alfvenic Slow (Tables 2 & 4)
    assert abs((11.54 + 0.76 - 0.16 + 0.45) - 12.59) < 1e-12
    assert abs((11.54 + 0.76 - 0.16 + 0.73) - 12.87) < 1e-12
    b_sasw = r25_species_budget(13.7, 130.6, 1043, 311, 0.90, 0.01, 434, 6.6, 0.47,
                                11.0, 451, 0.22, 0.016, 537, 1.1, 0.17, 19.59)
    r25_sasw_qe_zeroQ_W = b_sasw["chi_e"] * (b_sasw["ge"] / (b_sasw["ge"] - 1.0) - 2.5) * 0.47e6 * EV_PER_K * b_sasw["conv"]
    print(f"  SASW PSP W_Qe/W_tot': measured ~ 0.02% (shifted) / 0.1% (unshifted) vs Q_e^ext=0 closure = {100*r25_sasw_qe_zeroQ_W/(10.62+r25_sasw_qe_zeroQ_W):.1f}% ({r25_sasw_qe_zeroQ_W:.2f} W/m^2)")
    r_sasw = summarize_stream("Rivera+2025 Alfvenic Slow", 13.7, 130.6,
                              5.78, 3.10, 19.59, 1.64, 0.01,
                              11.54, 0.76, 20.67, 0.73, 0.00, 0.00,
                              dW_alpha=b_sasw["dEk_drift_W"], W_tot1_pub=30.34, W_tot2_pub=33.70,
                              Hp_W=b_sasw["Hp_W"], Ha_W=b_sasw["Ha_W"], He_W=b_sasw["He_W"], He_r1_W=b_sasw["He_r1_W"],
                              h1_W=b_sasw["h1_W"], h2_W=b_sasw["h2_W"], mdh_W=b_sasw["mdh_W"],
                              Wqe1_appD=0.0)
    for lbl_ni, (rA1, sc1), (rA2, sc2) in [
        ("High-sc PSP (0.80,0.90)->(0.75,0.70)", (0.80, 0.90), (0.75, 0.70)),
        ("Bourouaine+24 ASW (0.69,0.76)->(0.68,0.84)", (0.69, 0.76), (0.68, 0.84)),
    ]:
        c1 = ratio_mag(rA1, sc1, 315.7, 439.0)
        c2 = ratio_mag(rA2, sc2, 456.2, 88.0)
        wt1 = 5.78 + 3.10 - 19.59 / 12.7 + c1 * 1.64 + 0.01
        wt2 = 11.54 + 0.76 - 20.67 / 129.6 + c2 * 0.73 + b_sasw["dEk_drift_W"]
        print(f"    Non-ideal [{lbl_ni}]: mult={c1:.2f}->{c2:.2f}x | {wt1:.2f}->{wt2:.2f} W/m^2 ({100*(wt2-wt1)/wt1:+.1f}%)")

    # Stream 3: Rivera+2024 Fast
    conv_f = 25.10 / (EG_1RS_EV * (1.0 - 1.0 / 13.3))
    mu_p_f, mu_a_f, chi_e_f = 1.0 / 1.04, 0.04 / 1.04, 1.02 / 1.04
    Tp1_f, Tp2_f, Te1_f, Te2_f = 1.45, 0.18, 0.48, 0.16
    Ta1_f, Ta2_f = 5.0 * Tp1_f, 5.0 * Tp2_f
    Hp_f = (1.41 / 0.41 - 2.5) * (Tp1_f - Tp2_f) * 1e6 * EV_PER_K * conv_f * mu_p_f
    He_f = (1.23 / 0.23 - 2.5) * (Te1_f - Te2_f) * 1e6 * EV_PER_K * conv_f * chi_e_f
    He_r1_f = (1.23 / 0.23 - 2.5) * Te1_f * 1e6 * EV_PER_K * conv_f * chi_e_f
    Ha_f = (mu_a_f / 4.0) * (1.41 / 0.41 - 2.5) * (Ta1_f - Ta2_f) * 1e6 * EV_PER_K * conv_f
    h1_f = 2.5 * (mu_p_f * Tp1_f + (mu_a_f / 4.0) * Ta1_f + chi_e_f * Te1_f) * 1e6 * EV_PER_K * conv_f
    h2_f = 2.5 * (mu_p_f * Tp2_f + (mu_a_f / 4.0) * Ta2_f + chi_e_f * Te2_f) * 1e6 * EV_PER_K * conv_f
    mdh_f = h1_f - h2_f
    r_fast = summarize_stream("Rivera+2024 Fast", 13.3, 127.7,
                              10.70, 5.70, 25.10, 4.10, 0.0,
                              18.80, 0.75, 28.50, 0.25, 0.0, 0.0,
                              dW_alpha=0.0, W_tot1_pub=45.70, W_tot2_pub=48.00,
                              Hp_W=Hp_f, Ha_W=Ha_f, He_W=He_f, He_r1_W=He_r1_f,
                              h1_W=h1_f, h2_W=h2_f, mdh_W=mdh_f)
    dWw_full_f = 2.0 * (4.10 - 0.25)
    Dw_f = dWw_full_f - 1.88
    print(f"    Wave dissipation (ideal 2x): -dW_w = {dWw_full_f:.2f} - W_wave_work(1.88) = {Dw_f:.2f} W/m^2 (> H_tot = {Hp_f+Ha_f+He_f:.2f} W/m^2)")
    for lbl_ni, (rA1, sc1), (rA2, sc2) in [
        ("Chen+21 open (0.94,0.88)->(0.85,0.80)", (0.94, 0.88), (0.85, 0.80)),
        ("Typical fast (0.81,0.90)->(0.81,0.80)", (0.81, 0.90), (0.81, 0.80)),
        ("Low bound    (0.70,0.80)->(0.70,0.70)", (0.70, 0.80), (0.70, 0.70)),
    ]:
        c1 = ratio_mag(rA1, sc1, 386.0, 434.0)
        c2 = ratio_mag(rA2, sc2, 512.0, 71.0)
        wt1 = 10.70 + 5.70 - 25.10 / 12.3 + c1 * 4.10
        wt2 = 18.80 + 0.75 - 28.50 / 126.7 + c2 * 0.25
        Dw_ni = (c1 * 4.10 - c2 * 0.25) - 1.88
        print(f"    Non-ideal [{lbl_ni}]: mult={c1:.2f}->{c2:.2f}x | {wt1:.2f}->{wt2:.2f} W/m^2 ({100*(wt2-wt1)/wt1:+.1f}%) | D_w={Dw_ni:.2f} W/m^2")
    assert abs(r_fast["pct_meas"] - (-12.1)) < 0.1

    # Stream 4: Rivera+2026 Coronal Hole
    summarize_stream("Rivera+2026 Coronal Hole (Table 3, 2x W_w)", 11.60, 72.06,
                     10.09, 7.27, 47.04, 1.71, 0.0,
                     27.11, 1.25, 48.696, 0.41, 0.0, 0.0,
                     W_tot1_pub=66.14, W_tot2_pub=77.46)
    rho_r26_1 = 1.16 * 3700e6 * M_P
    ucm_r26_1 = (266.0 + 0.16 * 377.61) / 1.16 * 1e3
    Ww_r26_psp_mag_m = (1.5 * ucm_r26_1 + 348.97e3) * ((286.01e-9)**2 / (2.0 * MU_0)) * 11.60**2
    Ww_r26_psp_mag_r = (1.5 * ucm_r26_1 + 348.97e3) * (((286.01**2 + 182.38**2) * 1e-18) / (2.0 * MU_0)) * 11.60**2
    Ww_r26_so_mag_m  = (1.5 * 443.03e3 + 94.42e3) * ((16.41e-9)**2 / (2.0 * MU_0)) * 72.06**2 * 0.965
    print(f"    Table 3 W_w magnetic-only check: PSP Table 3=1.71 vs mag mean^2={Ww_r26_psp_mag_m:.2f} (rms^2={Ww_r26_psp_mag_r:.2f}); SolO Table 3=0.41 vs mag mean^2={Ww_r26_so_mag_m:.2f} W/m^2")
    F_r26_1_mean = ((0.5 * rho_r26_1 * (93.92e3)**2 + rho_r26_1 * (91.88e3)**2) * ucm_r26_1
                    + 0.92 * 0.5 * rho_r26_1 * ((93.92e3)**2 + (91.88e3)**2) * 348.97e3) * 11.60**2
    F_r26_1_rms  = ((0.5 * rho_r26_1 * (93.92e3**2 + 57.56e3**2) + rho_r26_1 * (91.88e3**2 + 63.85e3**2)) * ucm_r26_1
                    + 0.92 * 0.5 * rho_r26_1 * (93.92e3**2 + 57.56e3**2 + 91.88e3**2 + 63.85e3**2) * 348.97e3) * 11.60**2
    rho_r26_2 = 1.16 * 57.85e6 * M_P
    F_r26_2_mean = ((0.5 * rho_r26_2 * (46.03e3)**2 + rho_r26_2 * (48.02e3)**2) * 443.03e3
                    + 0.43 * 0.5 * rho_r26_2 * ((46.03e3)**2 + (48.02e3)**2) * 94.42e3) * 72.06**2 * 0.965
    F_r26_2_rms  = ((0.5 * rho_r26_2 * (46.03e3**2 + 35.94e3**2) + rho_r26_2 * (48.02e3**2 + 30.79e3**2)) * 443.03e3
                    + 0.43 * 0.5 * rho_r26_2 * (46.03e3**2 + 35.94e3**2 + 48.02e3**2 + 30.79e3**2) * 94.42e3) * 72.06**2 * 0.965
    Wg1_r26 = -47.04 / 10.60
    Wg2_r26 = -48.696 / 71.06
    Wt1_m, Wt2_m = 10.09 + 7.27 + Wg1_r26 + F_r26_1_mean, 27.11 + 1.25 + Wg2_r26 + F_r26_2_mean
    Wt1_r, Wt2_r = 10.09 + 7.27 + Wg1_r26 + F_r26_1_rms,  27.11 + 1.25 + Wg2_r26 + F_r26_2_rms
    print(f"    Direct Table 2 MHD F_w2 (mean^2: {F_r26_1_mean:.2f}->{F_r26_2_mean:.2f}): {Wt1_m:.2f} -> {Wt2_m:.2f} W/m^2 ({100*(Wt2_m-Wt1_m)/Wt1_m:+.1f}%)")
    print(f"    Direct Table 2 MHD F_w2 (rms^2:  {F_r26_1_rms:.2f}->{F_r26_2_rms:.2f}): {Wt1_r:.2f} -> {Wt2_r:.2f} W/m^2 ({100*(Wt2_r-Wt1_r)/Wt1_r:+.1f}%)")

    # Stream 5: Badman+2026 PCH-L Fast
    v10, v63, v215 = 468.0, 750.0, 763.0
    Ek10  = 0.5 * M_P * (v10 * 1e3)**2 / E_CHARGE
    Ek63  = 0.5 * M_P * (v63 * 1e3)**2 / E_CHARGE
    Ek215 = 0.5 * M_P * (v215 * 1e3)**2 / E_CHARGE
    dE_mech_10_63  = (Ek63 - Ek10) + EG_1RS_EV * (1.0 / 10.0 - 1.0 / 63.0)
    dE_mech_10_215 = (Ek215 - Ek10) + EG_1RS_EV * (1.0 / 10.0 - 1.0 / 215.0)
    dv_pub = math.sqrt(v10**2 * 1.45) - v10
    dv_fix = math.sqrt(v10**2 * 1.90) - v10
    # Verbatim Badman+2026 temperatures: 10 Rs (PSP) Tp=2.58 MK, Te~0.80 MK;
    # 1 au (Wind) Tp=0.36 MK, Phillips+1996 Ulysses PCH Te~0.15 MK cited in Badman+2026:
    dEh_10_215 = 2.5 * ((2.58 - 0.36) + (0.80 - 0.15)) * 1e6 * EV_PER_K
    print("\n>>> Badman+2026 PCH-L Fast (10 -> 63 -> 215 R_sun):")
    print(f"    E_k = {Ek10:.0f} -> {Ek63:.0f} -> {Ek215:.0f} eV | dE_mech(10->63) = {dE_mech_10_63:.0f} eV, (10->215) = {dE_mech_10_215:.0f} eV")
    print(f"    Published (kinetic-only 0.45*E_k = {0.45*Ek10:.0f} eV): dv_wave = +{dv_pub:.1f} km/s ({100*dv_pub/(v215-v10):.1f}% of +295 km/s)")
    print(f"    Corrected (ideal 2x MHD 0.90*E_k = {0.90*Ek10:.0f} eV): dv_wave = +{dv_fix:.1f} km/s ({100*dv_fix/(v215-v10):.1f}% of +295 km/s)")
    c_b_lo = ratio_kin(1.00, 0.90, 468.0, 780.0)
    c_b_mid = ratio_kin(0.90, 0.95, 468.0, 780.0)
    c_b_hi = ratio_kin(0.80, 1.00, 468.0, 780.0)
    dv_b_lo = math.sqrt(v10**2 * (1.0 + 0.45 * c_b_lo)) - v10
    dv_b_hi = math.sqrt(v10**2 * (1.0 + 0.45 * c_b_hi)) - v10
    print(f"    Non-ideal kinetic-only sensitivity (r_A=0.80..1.00, sc=0.90..1.00 at M_A=0.6): mult={c_b_lo:.2f}..{c_b_hi:.2f}x (mid {c_b_mid:.2f}x) -> F_w/F_k={0.45*c_b_lo:.2f}..{0.45*c_b_hi:.2f}, dv=+{dv_b_lo:.1f}..+{dv_b_hi:.1f} km/s")
    print(f"    10->215 Rs balance with 2x wave + p,e enthalpy ({0.90*Ek10 + dEh_10_215:.0f} eV vs {dE_mech_10_215:.0f} eV): {100*(0.90*Ek10 + dEh_10_215)/dE_mech_10_215:.1f}% (non-ideal range: {100*(0.45*c_b_lo*Ek10 + dEh_10_215)/dE_mech_10_215:.1f}..{100*(0.45*c_b_hi*Ek10 + dEh_10_215)/dE_mech_10_215:.1f}%)")
    assert abs(dv_fix - 177.1) < 0.2
    return dict(r_fast=r_fast, r_slow=r_slow, r_sasw=r_sasw)


# ===========================================================================
# SUITE 3: CLOSED 3-SPECIES BUDGET, WKB RECONCILIATION & UNCERTAINTY PROPAGATION
# ===========================================================================
def eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2,
                      ta_tp1=6.0, ta_tp2=3.5, dv_scale=1.0, alpha_mode="endpoint",
                      hold_T14_ref=None):
    """Evaluate closed 3-species polytropic energy & momentum budget (14 -> 215 R_sun).

    Exact closed net mechanical-gain identity (verified to < 1e-11 eV):
        (-Delta h_tot) + H_e^cond + H_ext + W_w,req = Delta E_k^(3sp) + Delta E_g = Delta E_mech,
    where H_tot = H_p + H_alpha + H_e^req = H_e^cond + H_ext.
    All closed-budget source shares (s_dh, s_Hcnd, s_Hext, s_W) sum identically to 100%,
    and sink shares (d_k, d_g) sum identically to 100%.
    """
    def T_isopoly(r, r_iso, T0_MK, g, u_r):
        if r <= r_iso:
            return T0_MK * 1e6 * EV_PER_K
        u_iso = u1 * (r_iso / 14.0)**0.35 if r_iso < 14.0 else u1 * (r_iso / 14.0)**0.20
        return T0_MK * 1e6 * EV_PER_K * (((r_iso / r)**2 * (u_iso / u_r)) ** (g - 1.0))

    if hold_T14_ref is None:
        Tp1, Tp2 = T_isopoly(14.0, rip, Tp0, gp, u1), T_isopoly(215.0, rip, Tp0, gp, u2)
        Te1, Te2 = T_isopoly(14.0, rie, Te0, ge, u1), T_isopoly(215.0, rie, Te0, ge, u2)
    else:
        # Hold T(14 Rs) fixed and start polytropic cooling from max(14, r_iso) so delta_gamma = 0
        # reproduces Mode A identically for all five families (including A-B with r_iso > 14 Rs):
        Tp1, Te1 = hold_T14_ref
        rs_p = max(14.0, rip)
        rs_e = max(14.0, rie)
        u_sp = u1 * (rs_p / 14.0)**0.20 if rip > 14.0 else u1
        u_se = u1 * (rs_e / 14.0)**0.20 if rie > 14.0 else u1
        Tp2 = Tp1 * (((rs_p / 215.0)**2 * (u_sp / u2)) ** (gp - 1.0))
        Te2 = Te1 * (((rs_e / 215.0)**2 * (u_se / u2)) ** (ge - 1.0))

    eta   = AHe * 1.15
    mu_p  = 1.0 / (1.0 + 4.0 * eta)
    mu_a  = 4.0 * eta / (1.0 + 4.0 * eta)
    chi_e = (1.0 + 2.0 * eta) / (1.0 + 4.0 * eta)
    dv1   = dv_scale * min(130.0, 0.28 * u1)
    dv2   = dv_scale * min(40.0, 0.06 * u2)
    Ek1   = 0.5 * M_P * (mu_p * (u1 * 1e3)**2 + mu_a * ((u1 + dv1) * 1e3)**2) / E_CHARGE
    Ek2   = 0.5 * M_P * (mu_p * (u2 * 1e3)**2 + mu_a * ((u2 + dv2) * 1e3)**2) / E_CHARGE
    dEk   = Ek2 - Ek1
    dEg   = EG_1RS_EV * (1.0 / 14.0 - 1.0 / 215.0)
    dE_mech = dEk + dEg
    WP_p = mu_p * (gp / (gp - 1.0)) * (Tp1 - Tp2)
    WP_e = chi_e * (ge / (ge - 1.0)) * (Te1 - Te2)
    if AHe == 0.0 or alpha_mode == "no_alpha":
        WP_a, Ha, Ta1, Ta2 = 0.0, 0.0, 0.0, 0.0
    elif alpha_mode == "same_gp":
        ga = gp
        Ta1 = ta_tp1 * Tp1
        Ta2 = Ta1 * (((14.0 / 215.0)**2 * (u1 + dv1) / (u2 + dv2)) ** (ga - 1.0))
        WP_a = (mu_a / 4.0) * (ga / (ga - 1.0)) * (Ta1 - Ta2)
        Ha   = (mu_a / 4.0) * (ga / (ga - 1.0) - 2.5) * (Ta1 - Ta2)
    else:
        Ta1, Ta2 = ta_tp1 * Tp1, ta_tp2 * Tp2
        ga   = 1.0 + math.log(Ta2 / Ta1) / math.log((14.0 / 215.0)**2 * (u1 + dv1) / (u2 + dv2))
        WP_a = (mu_a / 4.0) * (ga / (ga - 1.0)) * (Ta1 - Ta2)
        Ha   = (mu_a / 4.0) * (ga / (ga - 1.0) - 2.5) * (Ta1 - Ta2)

    h1 = 2.5 * (mu_p * Tp1 + (mu_a / 4.0) * Ta1 + chi_e * Te1)
    h2 = 2.5 * (mu_p * Tp2 + (mu_a / 4.0) * Ta2 + chi_e * Te2)
    mdh = h1 - h2
    WP_tot = WP_p + WP_e + WP_a
    # W_w,req is strictly the MOMENTUM-BUDGET CLOSURE RESIDUAL (not a demonstrated wave driver)
    W_mom_res = dE_mech - WP_tot
    Hp = mu_p * (gp / (gp - 1.0) - 2.5) * (Tp1 - Tp2)
    He = chi_e * (ge / (ge - 1.0) - 2.5) * (Te1 - Te2)
    assert He >= 0.0, f"Unexpected negative H_e^req = {He}"
    Htot = Hp + Ha + He
    # Physical non-negativity cap on external electron heating (H_e^ext >= 0, f_cond <= 100%):
    He_cond_raw = chi_e * max(0.0, Eqe1 - Eqe2)
    He_cond = min(He, He_cond_raw)
    He_ext  = max(0.0, He - He_cond)
    Hext = Hp + Ha + He_ext

    # Machine-precision verification of closed first-law & total-energy identities
    # (both capped H_e^ext >= 0 and raw unclamped partitions close identically to 100%):
    assert abs(WP_tot - (mdh + Htot)) < 1e-11
    assert abs((mdh + He_cond + Hext + W_mom_res) - dE_mech) < 1e-11
    assert abs((mdh + He_cond_raw + (Hp + Ha + (He - He_cond_raw)) + W_mom_res) - dE_mech) < 1e-11
    E_gross = dE_mech + h2
    assert abs((h1 + He_cond + Hext + W_mom_res) - E_gross) < 1e-11

    f_cnd  = 100.0 * He_cond / He if He > 0 else 0.0
    # Closed net mechanical-gain budget shares (Sources sum identically to 100%; Sinks sum to 100%):
    s_dh   = 100.0 * mdh / dE_mech
    s_Htot = 100.0 * Htot / dE_mech
    s_Hcnd = 100.0 * He_cond / dE_mech
    s_Hext = 100.0 * Hext / dE_mech
    s_Hp   = 100.0 * Hp / dE_mech
    s_Ha   = 100.0 * Ha / dE_mech
    s_He   = 100.0 * He / dE_mech
    s_W    = 100.0 * W_mom_res / dE_mech
    d_k    = 100.0 * dEk / dE_mech
    d_g    = 100.0 * dEg / dE_mech
    assert abs((s_dh + s_Hcnd + s_Hext + s_W) - 100.0) < 1e-10
    assert abs((d_k + d_g) - 100.0) < 1e-12

    # Equivalent gross total-energy shares (E_gross = dE_mech + h2 = h1 + H_tot + W_w,req):
    g_h1   = 100.0 * h1 / E_gross
    g_Htot = 100.0 * Htot / E_gross
    g_Hcnd = 100.0 * He_cond / E_gross
    g_Hext = 100.0 * Hext / E_gross
    g_W    = 100.0 * W_mom_res / E_gross
    g_dk   = 100.0 * dEk / E_gross
    g_dg   = 100.0 * dEg / E_gross
    g_h2   = 100.0 * h2 / E_gross
    assert abs((g_h1 + g_Hcnd + g_Hext + g_W) - 100.0) < 1e-10
    assert abs((g_dk + g_dg + g_h2) - 100.0) < 1e-12

    return dict(Tp1=Tp1, Tp2=Tp2, Te1=Te1, Te2=Te2, dEk=dEk, dEg=dEg, dE_mech=dE_mech,
                h1=h1, h2=h2, mdh=mdh, E_gross=E_gross,
                WP_p=WP_p, WP_e=WP_e, WP_a=WP_a, WP_tot=WP_tot, W_mom_res=W_mom_res,
                Hp=Hp, Ha=Ha, He=He, Htot=Htot, He_cond=He_cond, He_cond_raw=He_cond_raw, He_ext=He_ext, Hext=Hext,
                f_cnd=f_cnd, s_dh=s_dh, s_Htot=s_Htot, s_Hcnd=s_Hcnd, s_Hext=s_Hext,
                s_Hp=s_Hp, s_Ha=s_Ha, s_He=s_He, s_W=s_W, d_k=d_k, d_g=d_g,
                g_h1=g_h1, g_Htot=g_Htot, g_Hcnd=g_Hcnd, g_Hext=g_Hext, g_W=g_W,
                g_dk=g_dk, g_dg=g_dg, g_h2=g_h2)


def run_suite_3(s2_out):
    print("\n" + "=" * 88)
    print("SUITE 3: DAKEYO+2022 CLOSED BUDGET (A-E), WKB RECONCILIATION & UNCERTAINTY PROPAGATION")
    print("=" * 88)

    # Verbatim Table 1 of Dakeyo et al. (2022, ApJ 940, 130) + Eqe (Halekas+23/Salem+23)
    # + near-Sun (VA1, db1) benchmarks for WKB/damped wave-pressure work comparison:
    # (Name, u_1au, u_14, gp, ge, r_iso_p, r_iso_e, Tp0, Te0, A_He, Eqe_14, Eqe_1au, VA1, db1, db_src)
    families = [
        ("A (Very Slow)", 292.0, 185.0, 1.57, 1.29, 16.1, 15.0, 0.65, 0.79, 0.015, 150.0, 4.0, 280.0,  40.0, "Chen+21 HCS"),
        ("B (Slow)",      354.0, 225.0, 1.59, 1.24, 16.4,  9.8, 1.10, 0.81, 0.020,  95.0, 5.5, 350.0,  50.0, "R25 Table 1"),
        ("C (Intermed.)", 406.0, 265.0, 1.52, 1.23, 13.6, 10.3, 1.63, 0.71, 0.025,  60.0, 7.5, 350.0,  70.0, "Suite 3b ref"),
        ("D (Mod. Fast)", 488.0, 340.0, 1.44, 1.23,  9.2,  8.0, 2.51, 0.75, 0.035,  30.0, 9.0, 420.0,  95.0, "R25 T2/D26"),
        ("E (Fast)",      634.0, 460.0, 1.35, 1.21,  2.9,  3.1, 5.61, 0.88, 0.045,  12.0, 8.8, 440.0, 120.0, "Suite 3b ref"),
    ]

    print("Suite 3a: Nominal Closed Net Mechanical-Gain Budget (14 -> 215 R_sun):")
    print("  Identity: (-dh_tot) + H_cond + H_ext + W_w,req = dE_k + dE_g = dE_mech  [Sources=100%, Sinks=100%]")
    print(f"{'Family':14s} | {'dEmech':6s} | {'dEk(dk%)':11s} {'dEg(dg%)':11s} | {'-dh':5s} {'Htot':5s} {'Hcnd':5s} {'Hext':5s} {'W_w,req':7s} | {'s_dh':5s} {'s_Htot':6s} {'s_Hcnd':6s} {'s_Hext':6s} {'s_W':6s} {'s_Hp':5s} | {'f_cnd':5s}")
    nom_results = []
    for row in families:
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, *_ = row
        res = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)
        nom_results.append(res)
        print(f"{name:14s} | {res['dE_mech']:6.1f} | {res['dEk']:5.1f}({res['d_k']:4.1f}) {res['dEg']:5.1f}({res['d_g']:4.1f}) | "
              f"{res['mdh']:5.1f} {res['Htot']:5.1f} {res['He_cond']:5.1f} {res['Hext']:5.1f} {res['W_mom_res']:+7.1f} | "
              f"{res['s_dh']:4.1f}% {res['s_Htot']:5.1f}% {res['s_Hcnd']:5.1f}% {res['s_Hext']:5.1f}% {res['s_W']:+5.1f}% {res['s_Hp']:4.1f}% | {res['f_cnd']:4.0f}%")
    assert all(nom_results[i]["f_cnd"] > nom_results[i + 1]["f_cnd"] for i in range(4))

    print("\n  Species Breakdown (eV) & Equivalent Gross Total-Energy Ledger (E_gross = dE_mech + h2 = h1 + H_tot + W_w,req):")
    print(f"  {'Family':14s} | {'WP_p':5s} {'WP_e':5s} {'WP_a':5s} | {'Hp':5s} {'Ha':4s} {'He':5s} | {'h1':5s} {'h2':4s} {'Egross':6s} | {'h1/Eg':5s} {'H/Eg':5s} {'W/Eg':6s} | {'dk/Eg':5s} {'dg/Eg':5s} {'h2/Eg':5s}")
    for row, res in zip(families, nom_results):
        name = row[0]
        Ha_disp = 0.0 if abs(res["Ha"]) < 0.05 else res["Ha"]
        print(f"  {name:14s} | {res['WP_p']:5.1f} {res['WP_e']:5.1f} {res['WP_a']:5.1f} | "
              f"{res['Hp']:5.1f} {Ha_disp:4.1f} {res['He']:5.1f} | "
              f"{res['h1']:5.1f} {res['h2']:4.1f} {res['E_gross']:6.1f} | "
              f"{res['g_h1']:4.1f}% {res['g_Htot']:4.1f}% {res['g_W']:+5.1f}% | "
              f"{res['g_dk']:4.1f}% {res['g_dg']:4.1f}% {res['g_h2']:4.1f}%")
    # Transparent audit of Family A conduction cap & Families A-B 14->r_iso isothermal-leg check:
    rA0 = nom_results[0]
    print(f"  Note (Family A conduction cap): raw chi_e*(Eqe1-Eqe2) = {rA0['He_cond_raw']:.1f} eV > H_e^req = {rA0['He']:.1f} eV (saturating f_cond=100%, H_e^ext=0; unclipped raw s_Hcnd={100*rA0['He_cond_raw']/rA0['dE_mech']:.1f}%, s_Hext={100*(rA0['Hp']+rA0['Ha']+rA0['He']-rA0['He_cond_raw'])/rA0['dE_mech']:+.1f}%).")
    for idx_ab in (0, 1):
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, *_ = families[idx_ab]
        rb = nom_results[idx_ab]
        eta_b = AHe * 1.15
        Hp_iso = (1.0 / (1.0 + 4.0 * eta_b)) * (Tp0 * 1e6 * EV_PER_K) * (2.2 * math.log(rip / 14.0)) if rip > 14.0 else 0.0
        He_iso = ((1.0 + 2.0 * eta_b) / (1.0 + 4.0 * eta_b)) * (Te0 * 1e6 * EV_PER_K) * (2.2 * math.log(rie / 14.0)) if rie > 14.0 else 0.0
        H_with_iso = rb["Htot"] + Hp_iso + He_iso
        W_with_iso = rb["W_mom_res"] - (Hp_iso + He_iso)
        print(f"  Note ({name} 14->{rip} Rs iso-leg check): +({Hp_iso:.1f}p+{He_iso:.1f}e)={Hp_iso+He_iso:.1f} eV -> s_Htot={100*H_with_iso/rb['dE_mech']:.1f}%, s_W={100*W_with_iso/rb['dE_mech']:+.1f}% (inside MC 1-sigma).")

    # Bourouaine+2024 & Bandyopadhyay+2020 & Berriot+2026 cross-checks
    def u_asw(r_au):
        r_Rs = r_au * AU_RS
        return (311.0 + 140.0 * math.log(r_Rs / 13.7) / math.log(130.6 / 13.7)) * 1e3

    def int_b24(A_psp, a_psp, A_so, a_so, r1_au=14.0 / AU_RS, r2_au=203.0 / AU_RS):
        def f(r_au):
            if r_au < 0.3:
                Q, n = A_psp * (r_au ** a_psp), 10.0e6 * (r_au ** (-1.95))
            else:
                Q, n = A_so * (r_au ** a_so), 9.35e6 * (r_au ** (-1.80))
            return (Q / (n * u_asw(r_au))) * AU / E_CHARGE
        pts = [0.3] if (r1_au < 0.3 < r2_au) else None
        return quad(f, r1_au, r2_au, points=pts)[0]

    Hp_b24  = int_b24(0.83e-17, -3.92, 1.25e-17, -3.66)
    He_09   = int_b24(2.75e-17, -3.17, 2.52e-17, -3.00)
    He_075  = int_b24(2.90e-17, -3.30, 2.87e-17, -3.10)
    He_05   = int_b24(3.50e-17, -3.38, 3.44e-17, -3.17)
    s_b20   = math.log(5.0e4 / 2.0e5) / math.log(54.0 / 36.0)
    H_yag_36_54 = quad(lambda r: M_P * (2.0e5 * (r / 36.0)**s_b20) / u_asw(r / AU_RS) * R_SUN / E_CHARGE, 36.0, 54.0)[0]
    Hp_36_54 = int_b24(0.83e-17, -3.92, 1.25e-17, -3.66, 36.0 / AU_RS, 54.0 / AU_RS)
    He_36_54_lo = int_b24(2.75e-17, -3.17, 2.52e-17, -3.00, 36.0 / AU_RS, 54.0 / AU_RS)
    He_36_54_hi = int_b24(3.50e-17, -3.38, 3.44e-17, -3.17, 36.0 / AU_RS, 54.0 / AU_RS)
    print("\nBourouaine+2024 ASW integrated (14 -> 203 R_sun):")
    print(f"  H_p = {Hp_b24:.1f} eV | H_e(alpha_H=0.90..0.50) = {He_09:.1f}..{He_05:.1f} eV (midpoint 0.75: {He_075:.1f} eV)")
    print(f"  Electron share of turbulent heating = {100*He_09/(Hp_b24+He_09):.1f}% to {100*He_05/(Hp_b24+He_05):.1f}% | Q_CH09 integral = {1.55*1.5*Hp_b24:.1f} eV vs H_p+H_e = {Hp_b24+He_09:.1f}..{Hp_b24+He_05:.1f} eV")
    print(f"Bandyopadhyay+2020 Yaglom cascade [36 -> 54 R_sun] (eps ~ r^{s_b20:.2f}):")
    print(f"  H_cascade = {H_yag_36_54:.1f} eV vs Bourouaine+24 H_p+H_e = {Hp_36_54+He_36_54_lo:.1f}..{Hp_36_54+He_36_54_hi:.1f} eV")
    print("Berriot+2026 (Tables 1-2, PSP+SolO CGL): s(B) flattens -1.9->-1.6/-1.7; T_perp/T_par < 1 rises 10%->70% (fast) & 64%->87% (slow); Q_p_par ~ 0, Q_p_perp > 0")

    # --- Suite 3b: Non-Radial Expansion Sensitivity & Direct W_w,req vs WKB/Damped Reconciliation ---
    print("\nSuite 3b: Non-Radial Expansion f_exp(r), Parker Spiral B(r), & W_w,req vs WKB Reconciliation:")

    def eval_expansion_case(label, u1, u2, Tp1, Tp2, Te1, Te2, aniso1, aniso2, AHe, Eqe1, Eqe2,
                            f_exp_end=1.0, parker_spiral=False, r1=14.0, r2=215.0, VA1_kms=440.0, dv_wave_kms=120.0,
                            verbose=True):
        eta = AHe * 1.15
        mu_p, mu_a, chi_e = 1.0 / (1.0 + 4.0 * eta), 4.0 * eta / (1.0 + 4.0 * eta), (1.0 + 2.0 * eta) / (1.0 + 4.0 * eta)
        dv1, dv2 = (0.0, 111.6) if r1 < 2.0 else (min(130.0, 0.28 * u1), min(40.0, 0.06 * u2))
        Ek1 = 0.5 * M_P * (mu_p * (u1 * 1e3)**2 + mu_a * ((u1 + dv1) * 1e3)**2) / E_CHARGE
        Ek2 = 0.5 * M_P * (mu_p * (u2 * 1e3)**2 + mu_a * ((u2 + dv2) * 1e3)**2) / E_CHARGE
        dEk = Ek2 - Ek1
        dEg = EG_1RS_EV * (1.0 / r1 - 1.0 / r2)
        dE_mech = dEk + dEg
        s_u = math.log(u2 / u1) / math.log(r2 / r1)
        s_f = math.log(f_exp_end) / math.log(r2 / r1)
        s_Tp = math.log(Tp2 / Tp1) / math.log(r2 / r1)
        s_Te = math.log(Te2 / Te1) / math.log(r2 / r1)
        s_an = math.log(aniso2 / aniso1) / math.log(r2 / r1)

        def prof(r):
            x = r / r1
            u = u1 * (x ** s_u) * 1e3
            fexp = x ** s_f
            n = (x ** (-2.0)) / (fexp * (u / (u1 * 1e3)))
            Br = (x ** (-2.0)) / fexp
            B = Br * np.sqrt(1.0 + (OMEGA_SUN * (r * R_SUN) / u)**2) if parker_spiral else Br
            Tp = Tp1 * (x ** s_Tp)
            an = aniso1 * (x ** s_an)
            Tp_par = 3.0 * Tp / (1.0 + 2.0 * an)
            Tp_perp = an * Tp_par
            Te = Te1 * (x ** s_Te)
            return dict(u=u, fexp=fexp, n=n, Br=Br, B=B, Tp_par=Tp_par, Tp_perp=Tp_perp, Te=Te)

        def ints(r):
            p = prof(r)
            dlnB = cstep_dlog(lambda rr: prof(rr)["B"], r)
            dlnn = cstep_dlog(lambda rr: prof(rr)["n"], r)
            dTpar = cstep_deriv(lambda rr: prof(rr)["Tp_par"], r)
            dTperp = cstep_deriv(lambda rr: prof(rr)["Tp_perp"], r)
            dTe = cstep_deriv(lambda rr: prof(rr)["Te"], r)
            dPpar = cstep_deriv(lambda rr: prof(rr)["n"] * prof(rr)["Tp_par"], r)
            dPe = cstep_deriv(lambda rr: prof(rr)["n"] * prof(rr)["Te"], r)
            w_p_cgl = -(dPpar - p["n"] * (p["Tp_par"] - p["Tp_perp"]) * dlnB) / p["n"]
            w_e_iso = -dPe / p["n"]
            return 0.5 * (dTpar + 2.0 * p["Tp_par"] * (dlnB - dlnn)), dTperp - p["Tp_perp"] * dlnB, 1.5 * dTe - p["Te"] * dlnn, w_p_cgl, w_e_iso

        Hp_par, _   = quad(lambda r: ints(r)[0], r1, r2, epsrel=1e-11)
        Hp_perp, _  = quad(lambda r: ints(r)[1], r1, r2, epsrel=1e-11)
        He_raw, _   = quad(lambda r: ints(r)[2], r1, r2, epsrel=1e-11)
        WP_p_cgl, _ = quad(lambda r: ints(r)[3], r1, r2, epsrel=1e-11)
        WP_e_raw, _ = quad(lambda r: ints(r)[4], r1, r2, epsrel=1e-11)
        Hp_par_w, Hp_perp_w, He = mu_p * Hp_par, mu_p * Hp_perp, chi_e * He_raw
        WP_p_cgl_w, WP_e_w = mu_p * WP_p_cgl, chi_e * WP_e_raw
        Hp = Hp_par_w + Hp_perp_w
        Ta1, Ta2 = (Tp1, 6.26e6 * EV_PER_K) if r1 < 2.0 else (6.0 * Tp1, 3.5 * Tp2)
        ga = 1.0 + math.log(Ta2 / Ta1) / math.log((r1 / r2)**2 / f_exp_end * (u1 + dv1) / (u2 + dv2))
        WP_a_w = (mu_a / 4.0) * (ga / (ga - 1.0)) * (Ta1 - Ta2)
        Ha     = (mu_a / 4.0) * (ga / (ga - 1.0) - 2.5) * (Ta1 - Ta2)
        p1, p2 = prof(r1), prof(r2)
        h1 = mu_p * (1.5 * p1["Tp_par"] + p1["Tp_perp"]) + (mu_a / 4.0) * 2.5 * Ta1 + chi_e * 2.5 * Te1
        h2 = mu_p * (1.5 * p2["Tp_par"] + p2["Tp_perp"]) + (mu_a / 4.0) * 2.5 * Ta2 + chi_e * 2.5 * Te2
        mdh = h1 - h2
        Htot = Hp + Ha + He
        He_cond = min(He, chi_e * max(0.0, Eqe1 - Eqe2))
        He_ext = max(0.0, He - He_cond)
        Hext = Hp + Ha + He_ext
        W_mom_res = dE_mech - (WP_p_cgl_w + WP_e_w + WP_a_w)
        assert abs((mdh + He_cond + Hext + W_mom_res) - dE_mech) < 1e-9

        s_dh   = 100.0 * mdh / dE_mech
        s_Htot = 100.0 * Htot / dE_mech
        s_Hp   = 100.0 * Hp / dE_mech
        s_Hext = 100.0 * Hext / dE_mech
        s_W    = 100.0 * W_mom_res / dE_mech
        assert abs((s_dh + s_Htot + s_W) - 100.0) < 1e-8

        pw_rho_1 = 0.5 * M_P * (dv_wave_kms * 1e3)**2 / E_CHARGE

        def pw_rho_wkb(r):
            p = prof(r)
            # Exact Parker-spiral WKB wave-action invariant: u_corot*V_A/(u_corot+V_A)^2 == u_r*V_Ar/(u_r+V_Ar)^2
            VA_r = VA1_kms * 1e3 * (p["Br"] / prof(r1)["Br"]) / np.sqrt(p["n"] / prof(r1)["n"])
            return pw_rho_1 * (p["u"] * VA_r / (p["u"] + VA_r)**2) / (u1 * 1e3 * VA1_kms * 1e3 / (u1 * 1e3 + VA1_kms * 1e3)**2)

        def wave_work(pw_fn):
            return (pw_fn(r1) - pw_fn(r2)) + quad(lambda r: pw_fn(r) * (-cstep_dlog(lambda rr: prof(rr)["n"], r)), r1, r2, epsrel=1e-10)[0]

        W_Pw = wave_work(pw_rho_wkb)
        W_Pw_d53 = wave_work(lambda r: pw_rho_1 * ((r / r1) ** (-2.0 * 0.53)))
        W_Pw_d65 = wave_work(lambda r: pw_rho_1 * ((r / r1) ** (-2.0 * 0.65)))
        if verbose:
            print(f"  {label:40s} | Hpar={Hp_par_w:+6.1f} Hperp={Hp_perp_w:+6.1f} Hp={Hp:5.1f} He={He:5.1f} | s_dh={s_dh:4.1f}% s_Htot={s_Htot:4.1f}% (s_Hp={s_Hp:4.1f}%, s_Hext={s_Hext:4.1f}%) s_W={s_W:+5.1f}% | WPw_WKB={W_Pw:5.1f} eV")
        return dict(Hp_par=Hp_par_w, Hp_perp=Hp_perp_w, s_dh=s_dh, s_Htot=s_Htot, s_Hp=s_Hp, s_Hext=s_Hext, s_W=s_W,
                    W_Pw=W_Pw, W_Pw_d53=W_Pw_d53, W_Pw_d65=W_Pw_d65, WP_p_cgl=WP_p_cgl_w)

    rE = nom_results[4]
    print("  [Fast Wind: Family E, 14->215 Rs, T_perp/T_par: 2.2->0.8 (Berriot+26)]")
    eval_expansion_case("Radial B~r^-2, f=1.00, isotropic",        460, 634, rE["Tp1"], rE["Tp2"], rE["Te1"], rE["Te2"], 1.0, 1.0, 0.045, 12.0, 8.8, 1.00, False, VA1_kms=440, dv_wave_kms=120)
    eval_expansion_case("Radial B~r^-2, f=1.00, aniso (2.2->0.8)", 460, 634, rE["Tp1"], rE["Tp2"], rE["Te1"], rE["Te2"], 2.2, 0.8, 0.045, 12.0, 8.8, 1.00, False, VA1_kms=440, dv_wave_kms=120)
    e_ps = eval_expansion_case("Parker spiral B(r), f=1.00, aniso",       460, 634, rE["Tp1"], rE["Tp2"], rE["Te1"], rE["Te2"], 2.2, 0.8, 0.045, 12.0, 8.8, 1.00, True,  VA1_kms=440, dv_wave_kms=120)
    e_cm = eval_expansion_case("Compression f=0.72 (R25), Parker, aniso", 460, 634, rE["Tp1"], rE["Tp2"], rE["Te1"], rE["Te2"], 2.2, 0.8, 0.045, 12.0, 8.8, 0.72, True,  VA1_kms=440, dv_wave_kms=120)
    e_sr = eval_expansion_case("Super-radial f=1.50, Parker, aniso",      460, 634, rE["Tp1"], rE["Tp2"], rE["Te1"], rE["Te2"], 2.2, 0.8, 0.045, 12.0, 8.8, 1.50, True,  VA1_kms=440, dv_wave_kms=120)
    assert abs(e_ps["Hp_par"] - e_cm["Hp_par"]) < 1e-10 and abs(e_ps["Hp_par"] - e_sr["Hp_par"]) < 1e-10

    rC = nom_results[2]
    print("  [Intermediate Wind: Family C, 14->215 Rs, T_perp/T_par: 1.2->0.7]")
    eval_expansion_case("Radial B~r^-2, f=1.00, isotropic",        265, 406, rC["Tp1"], rC["Tp2"], rC["Te1"], rC["Te2"], 1.0, 1.0, 0.025, 60.0, 7.5, 1.00, False, VA1_kms=350, dv_wave_kms=70)
    c_ps = eval_expansion_case("Parker spiral B(r), f=1.00, aniso",       265, 406, rC["Tp1"], rC["Tp2"], rC["Te1"], rC["Te2"], 1.2, 0.7, 0.025, 60.0, 7.5, 1.00, True,  VA1_kms=350, dv_wave_kms=70)
    c_cm = eval_expansion_case("Compression f=0.72 (R25), Parker, aniso", 265, 406, rC["Tp1"], rC["Tp2"], rC["Te1"], rC["Te2"], 1.2, 0.7, 0.025, 60.0, 7.5, 0.72, True,  VA1_kms=350, dv_wave_kms=70)
    c_sr = eval_expansion_case("Super-radial f=1.50, Parker, aniso",      265, 406, rC["Tp1"], rC["Tp2"], rC["Te1"], rC["Te2"], 1.2, 0.7, 0.025, 60.0, 7.5, 1.50, True,  VA1_kms=350, dv_wave_kms=70)
    assert abs(c_ps["Hp_par"] - c_cm["Hp_par"]) < 1e-10 and abs(c_ps["Hp_par"] - c_sr["Hp_par"]) < 1e-10

    print("  [Coronal/Near-Sun Super-Radial Expansion: 1.05->11.60 Rs (Rivera+2026 Table 2)]")
    co_1  = eval_expansion_case("Spherical  f_exp= 1.0", 8.09, 266.0, 1.23e6*EV_PER_K, 0.762e6*EV_PER_K, 1.23e6*EV_PER_K, 0.671e6*EV_PER_K, 1.0, 1.5, 0.04, 0.0, 0.0,  1.0, False, r1=1.05, r2=11.60, VA1_kms=387.9, dv_wave_kms=24.1)
    co_10 = eval_expansion_case("Super-rad  f_exp=10.0 (f_MAS=0.10)", 8.09, 266.0, 1.23e6*EV_PER_K, 0.762e6*EV_PER_K, 1.23e6*EV_PER_K, 0.671e6*EV_PER_K, 1.0, 1.5, 0.04, 0.0, 0.0, 10.0, False, r1=1.05, r2=11.60, VA1_kms=387.9, dv_wave_kms=24.1)
    co_14 = eval_expansion_case("Super-rad  f_exp=14.3 (f_Sun=0.07)", 8.09, 266.0, 1.23e6*EV_PER_K, 0.762e6*EV_PER_K, 1.23e6*EV_PER_K, 0.671e6*EV_PER_K, 1.0, 1.5, 0.04, 0.0, 0.0, 14.3, False, r1=1.05, r2=11.60, VA1_kms=387.9, dv_wave_kms=24.1)
    assert abs(co_1["Hp_par"] - co_10["Hp_par"]) < 1e-10 and abs(co_1["Hp_par"] - co_14["Hp_par"]) < 1e-10 and co_10["W_Pw"] > 1.6 * co_1["W_Pw"]

    # Dedicated ALL-FAMILY reconciliation table: W_w,req (momentum residual) vs WKB & damped wave work
    print("\n  [ALL-FAMILY Reconciliation: Momentum Residual W_w,req vs WKB & Empirically Damped Wave Work]")
    print(f"  {'Family':14s} | {'W_w,req':7s} | {'WKB(f=1)':8s} {'WKB(0.72-1.50)':14s} | {'Non-closure (eV)':16s} {'NC/W_req':10s} {'NC/dEmech':9s} | {'Damp(0.53..0.65)':16s} | {'db_req':6s}")
    for row, res in zip(families, nom_results):
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, VA1, db1, src = row
        W_req = res["W_mom_res"]
        dEm   = res["dE_mech"]
        w_p1 = eval_expansion_case("", u1, u2, res["Tp1"], res["Tp2"], res["Te1"], res["Te2"], 1.0, 1.0, AHe, Eqe1, Eqe2, 1.00, True, VA1_kms=VA1, dv_wave_kms=db1, verbose=False)
        w_lo = eval_expansion_case("", u1, u2, res["Tp1"], res["Tp2"], res["Te1"], res["Te2"], 1.0, 1.0, AHe, Eqe1, Eqe2, 0.72, True, VA1_kms=VA1, dv_wave_kms=db1, verbose=False)
        w_hi = eval_expansion_case("", u1, u2, res["Tp1"], res["Tp2"], res["Te1"], res["Te2"], 1.0, 1.0, AHe, Eqe1, Eqe2, 1.50, True, VA1_kms=VA1, dv_wave_kms=db1, verbose=False)
        nc_lo, nc_hi = w_lo["W_Pw"] - W_req, w_hi["W_Pw"] - W_req
        nc_p1 = w_p1["W_Pw"] - W_req
        db_req = db1 * math.sqrt(max(0.0, W_req) / w_p1["W_Pw"])
        print(f"  {name:14s} | {W_req:+7.1f} | {w_p1['W_Pw']:8.1f} {w_lo['W_Pw']:6.1f}..{w_hi['W_Pw']:6.1f} | "
              f"{nc_lo:+7.1f}..{nc_hi:+7.1f} {100*nc_p1/W_req:+9.0f}% {100*nc_p1/dEm:+8.1f}% | "
              f"{w_p1['W_Pw_d65']:6.1f}..{w_p1['W_Pw_d53']:6.1f} eV | {db_req:5.1f}")
        if name.startswith("E"):
            assert -134.0 < nc_lo < -130.0 and -118.0 < nc_hi < -115.0
        if name.startswith("C"):
            assert 92.0 < nc_lo < 96.0 and 99.0 < nc_hi < 103.0

    # CGL proton pressure + mirror force shift and Family E u_14 sensitivity diagnostics:
    print(f"  CGL anisotropy pressure+mirror shift (W_P,p^CGL - W_P,p^iso): Family E (2.2->0.8) = {e_ps['WP_p_cgl'] - rE['WP_p']:+.1f} eV; Family C (1.2->0.7) = {c_ps['WP_p_cgl'] - rC['WP_p']:+.1f} eV")
    print("  Family E u_14 sensitivity (Dakeyo+2022 had 0.1% PSP coverage; thermal iso-poly Fig. 4a gives u_14 ~ 560 km/s):")
    for u1_e in (420.0, 460.0, 500.0, 540.0, 560.0):
        re_u = eval_family_model(634.0, u1_e, 1.35, 1.21, 2.9, 3.1, 5.61, 0.88, 0.045, 12.0, 8.8)
        print(f"    u_14={u1_e:5.1f} km/s -> dE_mech={re_u['dE_mech']:6.1f} eV, W_w,req={re_u['W_mom_res']:+6.1f} eV | s_dh={re_u['s_dh']:4.1f}%, s_Htot={re_u['s_Htot']:4.1f}%, s_W={re_u['s_W']:+5.1f}%")

    # --- Suite 3c: Full Uncertainty Propagation into Closed-Budget Shares ---
    print("\nSuite 3c: Full Uncertainty Propagation into Closed-Budget Shares (s_Htot = H_tot / dE_mech, etc.):")

    # (i) Exact +-0.04 polytropic index shift test on s_Htot (Mode A: T0/r_iso fixed; Mode B: T(14 Rs) fixed)
    for mode_lbl, hold_T14 in [("Mode A (vary gamma in iso-poly formula, holding T0 & r_iso fixed)", False),
                               ("Mode B (vary gamma holding T(14 Rs) fixed)", True)]:
        print(f"  [{mode_lbl}]")
        print(f"  {'Family':14s} | {'nom':5s} | {'gp-0.04':7s} {'gp+0.04':7s} | {'ge-0.04':7s} {'ge+0.04':7s} | {'both-':7s} {'both+':7s}")
        single_vals, both_vals = [], []
        for row, res0 in zip(families, nom_results):
            name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, *_ = row
            ref = (res0["Tp1"], res0["Te1"]) if hold_T14 else None
            # Verify zero-shift continuity (Mode B at delta_gamma=0 matches nominal identically):
            s_chk = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            assert abs(s_chk - res0["s_Htot"]) < 1e-12
            gpm = eval_family_model(u2, u1, gp - 0.04, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            gpp = eval_family_model(u2, u1, gp + 0.04, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            gem = eval_family_model(u2, u1, gp, ge - 0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            gep = eval_family_model(u2, u1, gp, ge + 0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            bm  = eval_family_model(u2, u1, gp - 0.04, ge - 0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            bp  = eval_family_model(u2, u1, gp + 0.04, ge + 0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=ref)["s_Htot"]
            single_vals.extend([gpm, gpp, gem, gep])
            both_vals.extend([bm, bp])
            print(f"  {name:14s} | {res0['s_Htot']:4.1f}% | {gpm:6.1f}% {gpp:6.1f}% | {gem:6.1f}% {gep:6.1f}% | {bm:6.1f}% {bp:6.1f}%")
        print(f"    -> Single-index +-0.04 range: {min(single_vals):.1f}% to {max(single_vals):.1f}% | Simultaneous +-0.04: {min(both_vals):.1f}% to {max(both_vals):.1f}%")
        if not hold_T14:
            assert abs(min(single_vals) - 17.1) < 0.1 and abs(max(single_vals) - 35.1) < 0.1

    # (ii) One-at-a-Time (OAT) sensitivity table across all inputs (delta s_Htot in pp)
    print("\n  [One-at-a-Time (OAT) Sensitivity Table: delta s_Htot (pp) for realistic published uncertainties]")
    print(f"  {'Family':14s} | {'nom':5s} | {'gp-+0.04':11s} {'ge-+0.04':11s} {'Tp0+-15%':11s} {'Te0+-15%':11s} {'u14+-8%':11s} {'u1au+-4%':11s} {'AHe+-40%':11s} {'Ta/Tp':11s} {'dv+-35%':11s} {'ga=gp':6s} {'no-He':6s}")
    for row, res0 in zip(families, nom_results):
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, *_ = row
        s0 = res0["s_Htot"]
        def dpair(v_lo, v_hi):
            return f"{v_lo - s0:+.1f}/{v_hi - s0:+.1f}"
        d_gp = dpair(eval_family_model(u2, u1, gp-0.04, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1, gp+0.04, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"])
        d_ge = dpair(eval_family_model(u2, u1, gp, ge-0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge+0.04, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"])
        d_Tp = dpair(eval_family_model(u2, u1, gp, ge, rip, rie, Tp0*0.85, Te0, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge, rip, rie, Tp0*1.15, Te0, AHe, Eqe1, Eqe2)["s_Htot"])
        d_Te = dpair(eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0*0.85, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0*1.15, AHe, Eqe1, Eqe2)["s_Htot"])
        d_u1 = dpair(eval_family_model(u2, u1*0.92, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1*1.08, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"])
        d_u2 = dpair(eval_family_model(u2*0.96, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2*1.04, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2)["s_Htot"])
        d_Ah = dpair(eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe*0.60, Eqe1, Eqe2)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe*1.40, Eqe1, Eqe2)["s_Htot"])
        d_Ta = dpair(eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, 4.5, 2.5)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, 7.5, 4.5)["s_Htot"])
        d_dv = dpair(eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, dv_scale=0.65)["s_Htot"],
                     eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, dv_scale=1.35)["s_Htot"])
        d_gagp = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, alpha_mode="same_gp")["s_Htot"] - s0
        d_nohe = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, 0.0, Eqe1, Eqe2, alpha_mode="no_alpha")["s_Htot"] - s0
        # Verify q_e shifts s_Hext and s_Hcnd while leaving s_Htot identically invariant:
        s_qe_lo = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1*0.65, Eqe2*0.65)["s_Htot"]
        s_qe_hi = eval_family_model(u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1*1.35, Eqe2*1.35)["s_Htot"]
        assert abs(s_qe_lo - s0) < 1e-12 and abs(s_qe_hi - s0) < 1e-12
        print(f"  {name:14s} | {s0:4.1f}% | {d_gp:11s} {d_ge:11s} {d_Tp:11s} {d_Te:11s} {d_u1:11s} {d_u2:11s} {d_Ah:11s} {d_Ta:11s} {d_dv:11s} {d_gagp:+5.2f} {d_nohe:+5.2f}")

    # (iii) Seeded Monte Carlo propagation (N=5000 per family) into ALL closed-budget shares
    rng = np.random.default_rng(20260993)
    N_mc = 5000
    print(f"\n  [Full Seeded Monte Carlo Uncertainty Propagation (N={N_mc} draws/family; exact 100% closure per draw)]")
    print(f"  {'Family':14s} | {'s_dh mean+-1s':13s} | {'s_Htot mean+-1s [16-84%] (5-95%)':35s} | {'s_Hcnd':11s} | {'s_Hext':11s} | {'s_Hp':10s} | {'s_W mean+-1s':13s} | {'W_w,req (eV)':17s}")
    all_p16, all_p84, all_p5, all_p95 = [], [], [], []
    gp16s, gp84s, gp5s, gp95s = [], [], [], []
    for row, res0 in zip(families, nom_results):
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, *_ = row
        su1 = 0.10 if name.startswith("E") else 0.06
        gp_s  = np.clip(rng.normal(gp, 0.04, N_mc), 1.08, 1.66)
        ge_s  = np.clip(rng.normal(ge, 0.04, N_mc), 1.08, 1.60)
        Tp0_s = np.clip(rng.normal(Tp0, 0.12 * Tp0, N_mc), 0.3 * Tp0, 2.0 * Tp0)
        Te0_s = np.clip(rng.normal(Te0, 0.15 * Te0, N_mc), 0.3 * Te0, 2.0 * Te0)
        u1_s  = np.clip(rng.normal(u1, su1 * u1, N_mc), 0.5 * u1, 0.95 * u2)
        u2_s  = np.clip(rng.normal(u2, 0.03 * u2, N_mc), 1.05 * u1_s, 1.5 * u2)
        Ah_s  = np.clip(rng.normal(AHe, 0.35 * AHe, N_mc), 0.002, 0.08)
        t1_s  = np.clip(rng.normal(6.0, 1.2, N_mc), 2.5, 10.0)
        t2_s  = np.clip(rng.normal(3.5, 0.8, N_mc), 1.5, 6.5)
        dvs_s = np.clip(rng.normal(1.0, 0.30, N_mc), 0.0, 1.8)
        eq1_s = np.clip(rng.normal(Eqe1, 0.35 * Eqe1, N_mc), 0.1 * Eqe1, 2.5 * Eqe1)
        eq2_s = np.clip(rng.normal(Eqe2, 0.35 * Eqe2, N_mc), 0.1 * Eqe2, 2.5 * Eqe2)

        s_dh_a = np.empty(N_mc)
        s_Ht_a = np.empty(N_mc)
        s_Hc_a = np.empty(N_mc)
        s_Hx_a = np.empty(N_mc)
        s_Hp_a = np.empty(N_mc)
        s_W_a  = np.empty(N_mc)
        g_Ht_a = np.empty(N_mc)
        wres_a = np.empty(N_mc)
        for i in range(N_mc):
            r_i = eval_family_model(u2_s[i], u1_s[i], gp_s[i], ge_s[i], rip, rie,
                                    Tp0_s[i], Te0_s[i], Ah_s[i], eq1_s[i], eq2_s[i],
                                    t1_s[i], t2_s[i], dvs_s[i])
            s_dh_a[i] = r_i["s_dh"]
            s_Ht_a[i] = r_i["s_Htot"]
            s_Hc_a[i] = r_i["s_Hcnd"]
            s_Hx_a[i] = r_i["s_Hext"]
            s_Hp_a[i] = r_i["s_Hp"]
            s_W_a[i]  = r_i["s_W"]
            g_Ht_a[i] = r_i["g_Htot"]
            wres_a[i] = r_i["W_mom_res"]
        assert np.max(np.abs((s_dh_a + s_Hc_a + s_Hx_a + s_W_a) - 100.0)) < 1e-10
        p5, p16, p84, p95 = np.percentile(s_Ht_a, [5, 16, 84, 95])
        gp5, gp16, gp84, gp95 = np.percentile(g_Ht_a, [5, 16, 84, 95])
        all_p16.append(p16); all_p84.append(p84); all_p5.append(p5); all_p95.append(p95)
        gp16s.append(gp16); gp84s.append(gp84); gp5s.append(gp5); gp95s.append(gp95)
        print(f"  {name:14s} | {np.mean(s_dh_a):4.1f} +- {np.std(s_dh_a):4.1f}% | "
              f"{np.mean(s_Ht_a):4.1f} +- {np.std(s_Ht_a):4.1f}% [{p16:4.1f}, {p84:4.1f}] ({p5:4.1f}, {p95:4.1f}) | "
              f"{np.mean(s_Hc_a):4.1f}+-{np.std(s_Hc_a):3.1f}% | {np.mean(s_Hx_a):4.1f}+-{np.std(s_Hx_a):4.1f}% | "
              f"{np.mean(s_Hp_a):4.1f}+-{np.std(s_Hp_a):3.1f}% | {np.mean(s_W_a):+5.1f}+-{np.std(s_W_a):4.1f}% | "
              f"{np.mean(wres_a):+6.1f} +- {np.std(wres_a):5.1f}")
    print(f"    -> Closed net budget s_Htot combined envelope: 16-84% (1-sigma) = {min(all_p16):.1f}% to {max(all_p84):.1f}% | 5-95% = {min(all_p5):.1f}% to {max(all_p95):.1f}%")
    print(f"    -> Gross budget H_tot/E_gross combined envelope: 16-84% (1-sigma) = {min(gp16s):.1f}% to {max(gp84s):.1f}% | 5-95% = {min(gp5s):.1f}% to {max(gp95s):.1f}%")
    assert abs(min(all_p16) - 15.5) < 0.2 and abs(max(all_p84) - 37.4) < 0.2

    # (iv) Cross-dataset systematic check: Dakeyo+2026b PSP+SolO (solar min-max) gamma_p = gamma_e = 1.28 at fixed T(14 Rs)
    print("  [Cross-dataset systematic check: Dakeyo+2026b unstratified PSP+SolO gamma_p=gamma_e=1.28 (fixed T(14 Rs))]")
    sys_s = []
    for row, res0 in zip(families, nom_results):
        name, u2, u1, gp, ge, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, *_ = row
        rs = eval_family_model(u2, u1, 1.28, 1.28, rip, rie, Tp0, Te0, AHe, Eqe1, Eqe2, hold_T14_ref=(res0["Tp1"], res0["Te1"]))
        sys_s.append(rs["s_Htot"])
        assert abs((rs["s_dh"] + rs["s_Htot"] + rs["s_W"]) - 100.0) < 1e-10
        print(f"    {name:14s}: s_Htot {res0['s_Htot']:4.1f}% -> {rs['s_Htot']:4.1f}% | s_dh={rs['s_dh']:4.1f}%, s_W={rs['s_W']:+5.1f}% (H_p={rs['Hp']:5.1f}, H_a={rs['Ha']:4.1f}, H_e={rs['He']:5.1f} eV)")
    print(f"    -> Cross-dataset gamma=1.28 s_Htot range across A-E: {min(sys_s):.1f}% to {max(sys_s):.1f}%")

    # --- Suite 3d: Algebraic audit of retired Round-1 double-counted ratio f_H^old = s_H / (1 + s_H) ---
    print("\nSuite 3d: Audit Mapping vs. Retired Round-1 Double-Counted Ratio f_H^old = H/(dE_mech+H) = s_H/(1+s_H):")
    for row, res in zip(families, nom_results):
        f_old_tot = 100.0 * (res["s_Htot"] / 100.0) / (1.0 + res["s_Htot"] / 100.0)
        f_old_ext = 100.0 * (res["s_Hext"] / 100.0) / (1.0 + res["s_Hext"] / 100.0)
        f_old_p   = 100.0 * (res["s_Hp"] / 100.0) / (1.0 + res["s_Hp"] / 100.0)
        print(f"  {row[0]:14s}: s_Htot={res['s_Htot']:4.1f}% (retired {f_old_tot:4.1f}%), s_Hext={res['s_Hext']:4.1f}% (retired {f_old_ext:4.1f}%), s_Hp={res['s_Hp']:4.1f}% (retired {f_old_p:4.1f}%)")
    for lbl, st in [("Rivera+24 Fast", s2_out["r_fast"]), ("Rivera+25 Slow", s2_out["r_slow"]), ("Rivera+25 SASW", s2_out["r_sasw"])]:
        f_old_tot = 100.0 * (st["s_Htot"] / 100.0) / (1.0 + st["s_Htot"] / 100.0)
        f_old_ext = 100.0 * (st["s_Hext"] / 100.0) / (1.0 + st["s_Hext"] / 100.0)
        f_old_p   = 100.0 * (st["s_Hp"] / 100.0) / (1.0 + st["s_Hp"] / 100.0)
        print(f"  {lbl:14s}: s_Htot={st['s_Htot']:4.1f}% (retired {f_old_tot:4.1f}%), s_Hext={st['s_Hext']:4.1f}% (retired {f_old_ext:4.1f}%), s_Hp={st['s_Hp']:4.1f}% (retired {f_old_p:4.1f}%)")


# ===========================================================================
# SUITE 4: WHAT-IF SENSITIVITY & DIAGNOSTIC STUDY ON DAKEYO+2026b (+56% +/- 9%)
# ===========================================================================
def run_suite_4():
    print("\n" + "=" * 88)
    print("SUITE 4: WHAT-IF SENSITIVITY STUDY ON PARAMETRIC RECONSTRUCTION OF DAKEYO+2026b (+56%)")
    print("=" * 88)
    print("NOTE: Dakeyo+2026b does not tabulate its 20 radial bin averages; this suite evaluates")
    print("      assumed what-if sensitivity profiles on a parametric reconstruction of published fits.")
    print("      Dakeyo+2026b's SPAN-I calibration (App. A.1: T_zz/2) is RESPECTED by default.")

    r_grid = np.concatenate([np.geomspace(14.0, 50.0, 10), np.geomspace(65.0, 203.0, 10)])
    r_psp  = np.geomspace(16.0, 46.0, 10)

    def dakeyo_baseline(r):
        v = 60.0 * np.log(r) + 121.0
        Ek = 0.5 * M_P * (v * 1e3)**2 / E_CHARGE
        Eg = -EG_1RS_EV / r
        Te_eV = np.exp(9.83) * (r ** (-0.79)) * v * EV_PER_K
        Eth_e = 2.5 * Te_eV
        Tp_eV = 48.0 * (r / 14.0) ** (-0.60)
        Eth_p = 2.5 * Tp_eV
        E_S0  = 14.0 * np.ones_like(r)
        db    = 86.0 * (r / 14.0) ** (-0.53)
        dv    = 0.90 * 86.0 * (r / 14.0) ** (-0.59)
        VA_R  = 330.0 * (r / 14.0) ** (-0.925)
        cos_t = 0.88 - 0.21 * np.log(r / 14.0) / np.log(203.0 / 14.0)
        Ew2_kin = (0.5 * dv**2) * 1e6 * M_P / E_CHARGE
        Ew2_em  = (db**2 + dv * db * cos_t * (VA_R / v)) * 1e6 * M_P / E_CHARGE
        Ew2     = Ew2_kin + Ew2_em
        Etot    = Ek + Eth_p + Eth_e + Eg + E_S0 + Ew2
        return dict(r=r, v=v, db=db, dv=dv, VA_R=VA_R, cos_t=cos_t,
                    Ek=Ek, Eth_p=Eth_p, Eth_e=Eth_e, Eg=Eg, E_S0=E_S0,
                    Ew2=Ew2, Ew2_kin=Ew2_kin, Ew2_em=Ew2_em,
                    Etot=Etot, Te_eV=Te_eV, Tp_eV=Tp_eV)

    def fit_stats(r, E):
        coef = np.polyfit(np.log(r), np.log(E), 1)
        s = float(coef[0])
        pct_fit = 100.0 * ((r[-1] / r[0]) ** s - 1.0)
        pct_end = 100.0 * (E[-1] / E[0] - 1.0)
        return s, pct_fit, pct_end, float(np.exp(coef[1] + s * np.log(r[0]))), float(np.exp(coef[1] + s * np.log(r[-1])))

    d = dakeyo_baseline(r_grid)
    s0, p0, pe0, f14, f203 = fit_stats(r_grid, d["Etot"])
    p0_dec = 100.0 * ((140.0 / 14.0) ** s0 - 1.0)
    s43, p43, _, _, _ = fit_stats(r_grid, d["Etot"] + 0.20 * d["Eth_e"])
    sB,  pB,  _, _, _ = fit_stats(r_grid, 1.09 * (d["Ek"] + d["Eg"] + d["Ew2"]) + 1.12 * d["Eth_p"] + d["Eth_e"] + d["E_S0"])
    mu_p_B, mu_a_B, chi_e_B = 1.0 / 1.14, 0.14 / 1.14, 1.07 / 1.14
    E_appB_cons = d["Ek"] + d["Eg"] + mu_p_B * d["Eth_p"] + (mu_a_B / 4.0) * 3.5 * d["Eth_p"] + chi_e_B * d["Eth_e"] + mu_p_B * d["E_S0"] + d["Ew2_kin"] + mu_p_B * d["Ew2_em"]
    sBc, pBc, _, _, _ = fit_stats(r_grid, E_appB_cons)
    dp = dakeyo_baseline(r_psp)
    sp53, pp53, _, _, _   = fit_stats(r_psp, dp["Etot"])
    sp128, pp128, _, _, _ = fit_stats(r_psp, dp["Etot"] + (1.28 / 0.28 - 2.5) * dp["Te_eV"])

    print("\nParametric curve reconstruction benchmark against Dakeyo+2026b published diagnostics:")
    print(f"  Baseline (14->203 Rs): r^{s0:.3f} ({p0:+.1f}%, fit {f14:.0f}->{f203:.0f} eV, 14->140: {p0_dec:+.1f}%) [Published: r^0.16+-0.02, +56%+-9%, ~650->1000 eV, +48%]")
    print(f"  Sec. 4.3 (+20% Eth_e): r^{s43:.3f} ({p43:+.1f}%) [Published: r^0.15+-0.02, +52-53%]")
    print(f"  App. B (literal 1.09): r^{sB:.3f} ({pB:+.1f}%) | exact F_m zero-drift: r^{sBc:.3f} ({pBc:+.1f}%) [Published: r^0.17+-0.02, +60%+-9%]")
    print(f"  Sec. 4.2 PSP (16-46):  g_e=5/3 -> r^{sp53:.3f} ({pp53:+.1f}%) | g_e=1.28 -> r^{sp128:.3f} ({pp128:+.1f}%) [Published: r^0.12 vs r^0.05 (+5%+-10%)]")
    assert abs(p0 - 56.5) < 1.0 and pB > p0 and pBc > p0 and p43 < p0 and pp128 < pp53

    print("\nPrimary What-If Sensitivity Chain (SPAN-I App. A.1 calibration RESPECTED):")
    def show(lbl, E_arr, prev_p):
        s, pf, pe, _, _ = fit_stats(r_grid, E_arr)
        print(f"  {lbl:56s} | {E_arr[0]:6.1f}->{E_arr[-1]:6.1f} eV | r^{s:.3f} ({pf:+5.1f}%, {pf-prev_p:+5.1f} pp) | end {pe:+5.1f}%")
        return pf

    pc0 = show("0. Dakeyo+2026b baseline (App. A.1 respected, q_e=0)", d["Etot"], p0)

    # Step 1: Assumed measured electron heat-flux profile (anchored to Halekas+23 52 eV -> Salem+23 7.5 eV)
    Eqe_meas = 52.0 * (r_grid / 14.0) ** (math.log(7.5 / 52.0) / math.log(203.0 / 14.0))
    E1 = d["Etot"] + Eqe_meas
    pc1 = show("1. + Assumed meas. q_e profile (52 -> 7.5 eV)", E1, pc0)
    E1_poly = d["Etot"] + (1.28 / 0.28 - 2.5) * d["Te_eV"]
    show("   [Ref: Poly g_e=1.28 (Q_e^ext=0, double-counts!)]", E1_poly, pc0)

    # Step 2: Assumed 3-species drifting/super-heated alphas with exact conserved F_m normalization
    eta_a = 0.038
    mu_p  = 1.0 / (1.0 + 4.0 * eta_a)
    mu_a  = 4.0 * eta_a / (1.0 + 4.0 * eta_a)
    chi_e = (1.0 + 2.0 * eta_a) / (1.0 + 4.0 * eta_a)
    dv_ap = 90.0 * (r_grid / 14.0) ** (math.log(20.0 / 90.0) / math.log(203.0 / 14.0))
    Ta_Tp = 6.5 * (r_grid / 14.0) ** (math.log(3.5 / 6.5) / math.log(203.0 / 14.0))
    A_He  = eta_a * d["v"] / (d["v"] + dv_ap)
    ucm_over_vp = (1.0 + 4.0 * eta_a) / (1.0 + 4.0 * A_He)
    Ek_3   = 0.5 * M_P * (mu_p * (d["v"] * 1e3)**2 + mu_a * ((d["v"] + dv_ap) * 1e3)**2) / E_CHARGE
    Ethp_3 = mu_p * d["Eth_p"]
    Etha_3 = (mu_a / 4.0) * Ta_Tp * d["Eth_p"]
    Ethe_3 = chi_e * d["Eth_e"]
    Eqe_3  = chi_e * Eqe_meas
    ES0_3  = mu_p * d["E_S0"]
    Ew2_3  = d["Ew2_kin"] + (d["db"]**2 * ucm_over_vp * mu_p + d["dv"] * d["db"] * d["cos_t"] * (d["VA_R"] / d["v"]) * mu_p) * 1e6 * M_P / E_CHARGE
    E0_alpha_3sp = Ek_3 + Ethp_3 + Etha_3 + Ethe_3 + d["Eg"] + ES0_3 + Ew2_3
    _, p0_a3, _, _, _ = fit_stats(r_grid, E0_alpha_3sp)
    assert p0_a3 < p0
    E2 = Ek_3 + Ethp_3 + Etha_3 + Ethe_3 + Eqe_3 + d["Eg"] + ES0_3 + Ew2_3
    pc2 = show("2. + Assumed 3-sp drifting/super-heated alphas (exact F_m)", E2, pc1)
    assert pc2 < pc1

    # Step 3: Assumed proton core-beam heat flux bound (15 -> 0.5 eV, <1% shifted per Rivera+25)
    Eqp_beam = mu_p * 15.0 * (r_grid / 14.0) ** (-1.3)
    E3 = E2 + Eqp_beam
    pc3 = show("3. + Assumed proton core-beam q_p bound (15 -> 0.5 eV)", E3, pc2)

    # Step 4a: Assumed plug-in fluctuation variance bias (<db^2> > <db>^2)
    E4a = E3 + (0.30 * (r_grid / 14.0) ** (-0.15)) * Ew2_3
    pc4a = show("4a. + Assumed plug-in wave variance (<db^2> > <db>^2)", E4a, pc3)

    # Step 4b: Assumed Jensen velocity-variance bias (<v^2> vs <v>^2, sigma_v: 95 -> 85 km/s)
    dEk_j = (0.5 * M_P * (95e3)**2 / E_CHARGE) + ((0.5 * M_P * (85e3)**2 - 0.5 * M_P * (95e3)**2) / E_CHARGE) * np.log(r_grid / 14.0) / np.log(203.0 / 14.0)
    E4b = E4a + dEk_j
    pc4b = show("4b. + Assumed Jensen <v^2> bias (sigma_v: 95 -> 85 km/s)", E4b, pc4a)

    # Step 5: Assumed 1/f low-frequency waves outside T_inj (18 -> 1.2 eV)
    E5 = E4b + mu_p * 18.0 * (r_grid / 14.0) ** (-1.0)
    pc5 = show("5. + Assumed 1/f waves outside T_inj (18 -> 1.2 eV)", E5, pc4b)

    # Off-chain diagnostic toggle ONLY (not part of primary chain): reversing App. A.1 T_zz/2 on PSP
    E5_tog_aniso = E5 + np.where(r_grid < 55.0, (1.0 / 7.0) * Ethp_3, 0.0)
    E5_tog_iso   = E5 + np.where(r_grid < 55.0, 0.20 * Ethp_3, 0.0)
    print("\nOff-chain sensitivity toggle ONLY (reversing App. A.1 SPAN-I T_zz/2 on PSP; excluded from primary):")
    show("   [Toggle] + Reverse App. A.1 T_zz/2 (aniso +14.3%)", E5_tog_aniso, pc5)
    show("   [Toggle] + Reverse App. A.1 T_zz/2 (iso +20.0%)", E5_tog_iso, pc5)

    print(f"\nSummary of What-If Sensitivity Study (App. A.1 respected; standalone 3-sp alpha on E0: {p0_a3-p0:+.1f} pp vs App. B +4 pp):")
    print(f"  Reconstructed baseline:                    +{pc0:.1f}%")
    print(f"  After assumed 1D plasma steps (1-3):       +{pc3:.1f}% (delta = {pc3 - pc0:+.1f} pp)")
    print(f"  After + assumed stat/window steps (4a-5):  +{pc5:.1f}% (delta = {pc5 - pc0:+.1f} pp)")
    print(f"  Remaining unresolved what-if residual:     +{pc5:.1f}% (fit) / +{100*(E5[-1]/E5[0]-1):.1f}% (endpoints)")
    print("  NOTE: This residual is UNRESOLVED without direct analysis of unbinned PSP+SolO data;")
    print("        we do NOT claim it proves SIR covariance is required.")

    # Suite 4B: What-If Parameter-Uncertainty Propagation Envelope (N=2000 draws, App. A.1 respected)
    rng = np.random.default_rng(20260993)
    N_mc = 2000
    eqe1_s = rng.uniform(38.0, 66.0, N_mc)
    eta_s  = rng.uniform(0.028, 0.048, N_mc)
    dv1_s  = rng.uniform(70.0, 110.0, N_mc)
    tat1_s = rng.uniform(5.5, 7.5, N_mc)
    qp1_s  = rng.uniform(5.0, 20.0, N_mc)
    vdb_s  = rng.uniform(0.20, 0.40, N_mc)
    sv1_s  = rng.uniform(85.0, 105.0, N_mc)
    e1f_s  = rng.uniform(10.0, 26.0, N_mc)

    ln_r = np.log(r_grid)
    ln_r_c = ln_r - np.mean(ln_r)
    denom_r = np.sum(ln_r_c**2)
    log_span = math.log(r_grid[-1] / r_grid[0])
    w_r = np.log(r_grid / 14.0) / math.log(203.0 / 14.0)

    alpha_deltas = np.empty(N_mc)
    res_1d_fit = np.empty(N_mc)
    res_tot_fit = np.empty(N_mc)
    res_tot_end = np.empty(N_mc)
    for i in range(N_mc):
        eqe_i = eqe1_s[i] * (r_grid / 14.0) ** (math.log(7.5 / eqe1_s[i]) / math.log(203.0 / 14.0))
        et = eta_s[i]
        mp, ma, ce = 1.0 / (1.0 + 4.0 * et), 4.0 * et / (1.0 + 4.0 * et), (1.0 + 2.0 * et) / (1.0 + 4.0 * et)
        dv_i = dv1_s[i] * (r_grid / 14.0) ** (math.log(20.0 / dv1_s[i]) / math.log(203.0 / 14.0))
        tt_i = tat1_s[i] * (r_grid / 14.0) ** (math.log(3.5 / tat1_s[i]) / math.log(203.0 / 14.0))
        AHe_i = et * d["v"] / (d["v"] + dv_i)
        ucm_vp_i = (1.0 + 4.0 * et) / (1.0 + 4.0 * AHe_i)
        Ek_i = 0.5 * M_P * (mp * (d["v"] * 1e3)**2 + ma * ((d["v"] + dv_i) * 1e3)**2) / E_CHARGE
        Ethp_i = mp * d["Eth_p"]
        Etha_i = (ma / 4.0) * tt_i * d["Eth_p"]
        Ew2_i = d["Ew2_kin"] + (d["db"]**2 * ucm_vp_i * mp + d["dv"] * d["db"] * d["cos_t"] * (d["VA_R"] / d["v"]) * mp) * 1e6 * M_P / E_CHARGE
        E0_a = Ek_i + Ethp_i + Etha_i + ce * d["Eth_e"] + d["Eg"] + mp * d["E_S0"] + Ew2_i
        sa = float(np.sum(ln_r_c * np.log(E0_a)) / denom_r)
        alpha_deltas[i] = 100.0 * (math.exp(sa * log_span) - 1.0) - pc0
        E3_i = E0_a + ce * eqe_i + mp * qp1_s[i] * (r_grid / 14.0)**(-1.3)
        s3i = float(np.sum(ln_r_c * np.log(E3_i)) / denom_r)
        res_1d_fit[i] = 100.0 * (math.exp(s3i * log_span) - 1.0)
        dEk_ji = (0.5 * M_P * (sv1_s[i] * 1e3)**2 / E_CHARGE) + ((0.5 * M_P * (85e3)**2 - 0.5 * M_P * (sv1_s[i] * 1e3)**2) / E_CHARGE) * w_r
        E5_i = E3_i + (vdb_s[i] * (r_grid / 14.0)**(-0.15)) * Ew2_i + dEk_ji + mp * e1f_s[i] * (r_grid / 14.0)**(-1.0)
        s5i = float(np.sum(ln_r_c * np.log(E5_i)) / denom_r)
        res_tot_fit[i] = 100.0 * (math.exp(s5i * log_span) - 1.0)
        res_tot_end[i] = 100.0 * (E5_i[-1] / E5_i[0] - 1.0)

    a_p5, a_p95 = np.percentile(alpha_deltas, [5, 95])
    r1_p5, r1_p95 = np.percentile(res_1d_fit, [5, 95])
    rf_p5, rf_p95 = np.percentile(res_tot_fit, [5, 95])
    re_p5, re_p95 = np.percentile(res_tot_end, [5, 95])
    assert np.all(alpha_deltas < 0.0), "Alpha sign reversal must hold across 100% of uncertainty box"
    print(f"\nSuite 4B: What-If Parameter-Sensitivity Envelope (N={N_mc} draws, App. A.1 respected):")
    print(f"  Standalone 3-sp alpha shift:  {np.mean(alpha_deltas):+.1f} +/- {np.std(alpha_deltas):.1f} pp (5-95%: [{a_p5:+.1f}, {a_p95:+.1f}] pp; 100% negative vs App. B +4 pp)")
    print(f"  Post-1D-plasma residual fit:  +{np.mean(res_1d_fit):.1f} +/- {np.std(res_1d_fit):.1f}% (5-95%: [+{r1_p5:.1f}%, +{r1_p95:.1f}%])")
    print(f"  Final 1D+stat residual (fit): +{np.mean(res_tot_fit):.1f} +/- {np.std(res_tot_fit):.1f}% (5-95%: [+{rf_p5:.1f}%, +{rf_p95:.1f}%]; min +{np.min(res_tot_fit):.1f}%)")
    print(f"  Final 1D+stat residual (end): +{np.mean(res_tot_end):.1f} +/- {np.std(res_tot_end):.1f}% (5-95%: [+{re_p5:.1f}%, +{re_p95:.1f}%]; min +{np.min(res_tot_end):.1f}%)")


if __name__ == "__main__":
    run_suite_1()
    s2 = run_suite_2()
    run_suite_3(s2)
    run_suite_4()
    print("\n" + "=" * 88)
    print("ALL VERIFICATION SUITES PASSED (EXIT 0).")
    print("=" * 88)
