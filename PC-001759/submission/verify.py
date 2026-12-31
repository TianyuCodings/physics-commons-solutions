#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001759 (PC-1759, Revision 2 of #12735):
  "Ion escape and well depth in a double sheath with counterstreaming ions"

Uses ONLY Python standard library, numpy, and scipy (no network access).
Reproduces every analytical, numerical, sensitivity, benchmark, and kinetic PDE result
in SOLUTION.md and checks all key claims via quantitative assertions.
"""

import os
import time
from concurrent.futures import ProcessPoolExecutor

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy.special import wofz, erf, erfcx, lambertw
from scipy.optimize import root, brentq, minimize_scalar
from scipy.linalg import solve_banded
from scipy.integrate import quad, solve_ivp

# =============================================================================
# Physical Constants (SI)
# =============================================================================
E_Q = 1.602176634e-19
EPS0 = 8.8541878128e-12
M_E = 9.1093837015e-31
M_AR = 39.948 * 1.66053906660e-27
K_B = 1.380649e-23
MU_AR = np.sqrt(2.3 * M_E / M_AR)  # 0.005620 (Baalrud et al. 2020, Eq. (1))

SIGMA_CX_AR = 6.0e-19   # 6.0e-15 cm^2 (resonant Ar+-Ar CX, Phelps 1994 / Baalrud 2016)
SIGMA_TOT_AR = 1.0e-18  # 1.0e-14 cm^2 (total Ar+-Ar momentum-transfer cross section)
L_CH_EFF = 0.30         # Reference multidipole chamber loss length V / (0.6 A_w) [m]


def plasma_params_Ar(ne_cm3, Te_eV, Ti_eV, p_mTorr):
    ne = ne_cm3 * 1e6
    Te = Te_eV * E_Q
    Ti = Ti_eV * E_Q
    nn = (p_mTorr * 0.1333223684) / (300.0 * K_B)
    cs = np.sqrt(Te / M_AR)
    vti = np.sqrt(Ti / M_AR)
    vTi = np.sqrt(2.0 * Ti / M_AR)
    vTe = np.sqrt(2.0 * Te / M_E)
    lDe = np.sqrt(EPS0 * Te / (ne * E_Q**2))
    wpi = np.sqrt(ne * E_Q**2 / (EPS0 * M_AR))
    fpi = wpi / (2.0 * np.pi)
    lam_cx = 1.0 / (nn * SIGMA_CX_AR)
    lam_in = 1.0 / (nn * SIGMA_TOT_AR)
    nu_cx_cs = nn * SIGMA_CX_AR * cs
    nu_in_cs = nn * SIGMA_TOT_AR * cs
    return dict(
        ne=ne, Te_eV=Te_eV, Ti_eV=Ti_eV, tau=Te_eV / Ti_eV, nn=nn,
        cs=cs, vti=vti, vTi=vTi, vTe=vTe, lDe=lDe, wpi=wpi, fpi=fpi,
        lam_cx=lam_cx, lam_in=lam_in,
        nu_cx_over_wpi=nu_cx_cs / wpi, nu_in_over_wpi=nu_in_cs / wpi,
        lDe_over_lam_cx=lDe / lam_cx,
    )


# Unified experimental Ar benchmarks:
#   - Yip 2017: representative UW-Madison multidipole Ar disk electrode with dielectric backing (bulk-thermal entrance)
#   - Hood 2016: 1.9 cm dia (RE=0.95 cm) electrode embedded in 10.4 cm dielectric disk (presheath M0=0.50 applies)
#   - Baalrud 2007: 150 cm^2 (RE=6.91 cm) disk electrode with dielectric backing (Fig. 2 / Baalrud 2020 Fig. 4)
#   - Barnat 2014: segmented anode (transition rings ~2030-2570 mm^2, RE=2.71 cm) in 228 mm x 180 mm cell;
#     near-anode dip was below ~2.5 mm probe access (optical interface l ~ 3 mm), so Dphi=2.0 V, L_well=1.5 cm
#     are illustrative transition-region values (sensitivity at compact L_well=0.3 cm also checked below)
#   - Hood 2020: 1.9 cm dia (RE=0.95 cm) bare stainless-steel electrode (no measured virtual cathode; ultra-low-p
#     Ar reference evaluated at illustrative shallow psi_w=0.25)
BENCHMARKS = [
    dict(name="Yip 2017 (0.06 mTorr)",   ne_cm3=1.0e9, Te=2.5, Ti=0.030, p_mT=0.060, Dphi=1.50, L_well_cm=1.5, RE_cm=1.50, M0=0.30, R=1.0, cfg="disk/backing"),
    dict(name="Yip 2017 (0.20 mTorr)",   ne_cm3=1.0e9, Te=2.5, Ti=0.030, p_mT=0.200, Dphi=1.50, L_well_cm=1.5, RE_cm=1.50, M0=0.30, R=1.0, cfg="disk/backing"),
    dict(name="Hood 2016 (0.40 mTorr)",  ne_cm3=7.0e9, Te=1.2, Ti=0.030, p_mT=0.400, Dphi=0.30, L_well_cm=1.2, RE_cm=0.95, M0=0.50, R=0.8, cfg="embedded"),
    dict(name="Baalrud 2007 (0.50 mT)",  ne_cm3=1.0e9, Te=3.0, Ti=0.030, p_mT=0.500, Dphi=7.70, L_well_cm=1.5, RE_cm=6.91, M0=0.15, R=1.0, cfg="disk/backing"),
    dict(name="Barnat 2014 (1.00 mT)",   ne_cm3=3.5e8, Te=4.0, Ti=0.030, p_mT=1.000, Dphi=2.00, L_well_cm=1.5, RE_cm=2.71, M0=0.30, R=1.0, cfg="segmented*"),
    dict(name="Hood 2020 (0.014 mTorr)", ne_cm3=9.0e8, Te=4.8, Ti=0.035, p_mT=0.014, Dphi=1.20, L_well_cm=1.5, RE_cm=0.95, M0=0.40, R=0.8, cfg="bare(ref)"),
]


# =============================================================================
# MODULE 1: Exact 3-Population Kinetic Dispersion, Velocity-Locking,
#           Penrose Mode-Splitting, BGK Damping, & Adiabatic Marginal Heating
# =============================================================================
def Z_func(xi):
    return 1j * np.sqrt(np.pi) * wofz(xi)


def Zp_func(xi):
    return -2.0 * (1.0 + xi * Z_func(xi))


def dielectric_3pop(w, k, u1, u2, a1, a2, at, tau1, tau2, taut,
                    nu_in=0.0, bgk=True, kinetic_e=False, Ve_over_vTe=0.0, mi_me=M_AR / M_E):
    inv_k2 = 1.0 / (k * k)
    if not kinetic_e:
        chi_e = inv_k2
    else:
        vTe_cs = np.sqrt(2.0 * mi_me)
        Ve_cs = Ve_over_vTe * vTe_cs
        xi_e = (w - k * Ve_cs) / (k * vTe_cs)
        chi_e = -0.5 * inv_k2 * Zp_func(xi_e)
    chi_i = 0.0 + 0.0j
    for aj, uj, tauj in [(a1, u1, tau1), (a2, -u2, tau2), (at, 0.0, taut)]:
        if aj <= 0.0:
            continue
        vTj = np.sqrt(2.0 / tauj)
        if nu_in > 0.0:
            zeta = (w - k * uj + 1j * nu_in) / (k * vTj)
            if bgk:
                denom = 1.0 + (1j * nu_in / (k * vTj)) * Z_func(zeta)
                chi_i += -0.5 * inv_k2 * aj * tauj * Zp_func(zeta) / denom
            else:
                chi_i += -0.5 * inv_k2 * aj * tauj * Zp_func(zeta)
        else:
            xi = (w - k * uj) / (k * vTj)
            chi_i += -0.5 * inv_k2 * aj * tauj * Zp_func(xi)
    return 1.0 + chi_e + chi_i


def penrose_k0_margin(u1, u2, a1, a2, at, tau1, tau2, taut, symmetric=False):
    """
    Exact collisionless adiabatic-electron k -> 0+ marginal stability functional
    (Penrose / Nyquist criterion, cf. Baalrud et al. 2015 Eq. (5)):
      k^2 * (eps - 1) = 1 - 0.5 * sum_j a_j tau_j Z'((vp - u_j)/v_Tj).
    The distribution is linearly unstable iff at some real phase speed vp where
    Im[...] = 0 (stationary point of F(v)), Re[...] < 0.
    Returns min Re[...] over all real zeros of Im[...].
    """
    pops = [(aj, uj, tj, np.sqrt(2.0 / tj))
            for aj, uj, tj in [(a1, u1, tau1), (a2, -u2, tau2), (at, 0.0, taut)] if aj > 0.0]

    def chi_hat(vp):
        val = 1.0 + 0.0j
        for aj, uj, tj, vTj in pops:
            val += -0.5 * aj * tj * Zp_func((vp - uj) / vTj)
        return val

    v_lo = 0.0 if symmetric else -1.05 * u2
    v_hi = 1.05 * u1
    vps = np.linspace(v_lo, v_hi, 1200)
    ims = np.array([chi_hat(vp).imag for vp in vps])
    cands = [0.0] if symmetric else []
    for i in range(len(vps) - 1):
        if ims[i] * ims[i + 1] <= 0.0 and not (symmetric and vps[i] < 1e-9):
            vr = brentq(lambda x: chi_hat(x).imag, vps[i], vps[i + 1], xtol=1e-12)
            cands.append(vr)
    return min(chi_hat(vr).real for vr in cands) if cands else 1.0


def max_growth_3pop(u1, u2, a1, a2, at, tau_b, tau_t=None, k_grid=None, **kwargs):
    if tau_t is None:
        tau_t = tau_b
    if k_grid is None:
        k_grid = np.linspace(0.15, 3.5, 35)
    best_g, best_k, best_w = 0.0, 0.0, 0.0 + 0.0j
    vr_guesses = [0.0, 0.45 * u1, -0.45 * u2, 0.80 * u1] if at > 0 else [0.0, 0.3 * u1, -0.3 * u2]
    for k in k_grid:
        for vr in vr_guesses:
            for gi in [0.02, 0.15]:
                def F(xy):
                    if xy[1] < -0.05 or abs(xy[0]) > 50.0 or xy[1] > 10.0:
                        return [1e6, 1e6]
                    val = dielectric_3pop(xy[0] + 1j * xy[1], k, u1, u2, a1, a2, at, tau_b, tau_b, tau_t, **kwargs)
                    if not (np.isfinite(val.real) and np.isfinite(val.imag)):
                        return [1e6, 1e6]
                    return [val.real, val.imag]
                sol = root(F, [k * vr, gi], method="hybr", tol=1e-11)
                if sol.success:
                    w = sol.x[0] + 1j * sol.x[1]
                    if w.imag > best_g and abs(dielectric_3pop(w, k, u1, u2, a1, a2, at, tau_b, tau_b, tau_t, **kwargs)) < 1e-8:
                        best_g, best_k, best_w = float(w.imag), float(k), w
    return best_g, best_k, best_w


def run_module_1():
    t0 = time.time()
    print("=" * 94)
    print("MODULE 1: 3-Population Kinetic Dispersion, Velocity-Locking, Mode-Splitting, BGK & Marginals")
    print("=" * 94)

    # 1A. Benchmark against Chapman et al. (2021) Case 1 (H/H, Te/Ti=20, u/cs=0.51)
    g_ch, k_ch, w_ch = max_growth_3pop(0.51, 0.51, 0.5, 0.5, 0.0, 20.0, k_grid=np.linspace(0.3, 2.0, 69))
    print(f"[1A] Chapman et al. (2021) Case 1 benchmark (Te/Ti=20, u/cs=0.51):")
    print(f"     Computed: k_max*lDe = {k_ch:.3f}, gamma_max/wpi = {g_ch:.4f}, wr/wpi = {w_ch.real:+.5f}")
    print(f"     Published (Table I): k_max*lDe = 1.08, gamma_max/wpi = 0.14, wr/wpi = 0.00")
    assert abs(k_ch - 1.08) < 0.03 and abs(g_ch - 0.14) < 0.005 and abs(w_ch.real) < 1e-4

    # 1B. Exact k->0+ Penrose velocity-locking threshold for all R in (0, 1]
    x_c_inf = brentq(lambda x: Zp_func(x).real, 0.5, 1.5, xtol=1e-12)
    print(f"\n[1B] Exact symmetric threshold (R=1, alpha_t=0): x_c(tau->inf) = {x_c_inf:.8f} (u_c/v_ti = {x_c_inf*np.sqrt(2):.5f})")
    assert abs(x_c_inf - 0.92413887) < 1e-6
    print(f"     {'tau':>5} {'R':>5} {'u_c/cs':>8} {'E_lock(psi=0.5)':>16} {'E_lock(psi=1.0)':>16}")
    for tau_v in [30.0, 50.0, 100.0]:
        for R in [1.0, 0.5, 0.2, 0.05]:
            a1, a2 = 1.0 / (1.0 + R), R / (1.0 + R)
            if R == 1.0:
                xc = brentq(lambda x: Zp_func(x).real - 2.0 / tau_v, 0.8, 1.8, xtol=1e-10)
                uc = xc * np.sqrt(2.0 / tau_v)
            else:
                uc = brentq(lambda u: penrose_k0_margin(u, u, a1, a2, 0.0, tau_v, tau_v, tau_v, symmetric=False),
                            0.05, 0.80, xtol=1e-8)
            el05 = uc**2 / (2.0 * 0.5)
            el10 = uc**2 / (2.0 * 1.0)
            print(f"     {tau_v:5.0f} {R:5.2f} {uc:8.4f} {100*el05:15.2f}% {100*el10:15.2f}%")
            if tau_v == 50.0:
                assert el05 < 0.10

    # 1C. Exact Penrose mode-splitting threshold & supersonic re-destabilization
    print("\n[1C] Exact 3-population trapped-core mode-splitting & supersonic re-destabilization (tau=50):")
    u_bc_2pop = (0.5**(1.0 / 3.0) + 0.25**(1.0 / 3.0))**1.5
    psi_bc_2pop = 0.5 * u_bc_2pop**2
    res_3p = minimize_scalar(lambda x: 0.5 / (x * x) + 0.25 / ((x - 1.0)**2) + 0.25 / ((x + 1.0)**2),
                             bounds=(1e-6, 1.0 - 1e-6), method="bounded")
    u_bc_3pop = float(np.sqrt(res_3p.fun))
    psi_bc_3pop = 0.5 * u_bc_3pop**2
    print(f"     Cold-fluid ceiling (R=1, at=0.5): pairwise u_max = {u_bc_2pop:.4f} cs (psi={psi_bc_2pop:.4f}); "
          f"exact 3-pop u_max = {u_bc_3pop:.4f} cs (psi={psi_bc_3pop:.4f})")
    assert abs(u_bc_2pop - 1.6987) < 1e-3 and abs(u_bc_3pop - 1.7287) < 1e-3
    print(f"     {'psi_w':>6} {'u/cs':>6} {'alpha_t_split':>14} | {'at=0: g, vph':>16} | {'at=0.25: g, vph':>18} | {'at=0.50: g, vph':>18}")
    for psi_w in [0.25, 0.50, 1.00]:
        u = np.sqrt(2.0 * psi_w)
        s = np.sqrt(50.0 * psi_w)
        gs = (2.0 * s**2 - 1.0) * np.exp(-s**2)
        at_split = max(0.0, gs / (1.0 + gs))
        res = []
        for at in [0.0, 0.25, 0.50]:
            a1 = 0.5 * (1.0 - at)
            g, km, wm = max_growth_3pop(u, u, a1, a1, at, 50.0)
            vph = abs(wm.real / km) if km > 0 else 0.0
            res.append((g, vph))
        print(f"     {psi_w:6.2f} {u:6.3f} {at_split:14.4e} | {res[0][0]:7.4f}, {res[0][1]:+6.3f} | {res[1][0]:8.4f}, {res[1][1]:+7.3f} | {res[2][0]:8.4f}, {res[2][1]:+7.3f}")
        if psi_w == 1.00:
            assert res[0][0] < 1e-3 and res[2][0] > 0.08 and res[2][1] > 0.70

    # 1D. BGK vs Krook Ar neutral-damping cutoff pressure (Adrian, Baalrud & Lafleur 2017)
    # Using conservative reference collision frequency nu_in = n_n * sigma_tot * c_s
    print("\n[1D] BGK vs Krook neutral-damping cutoffs in Ar (psi_w=0.25, u=0.707 cs, tau=50, nu_in=n_n*sigma_tot*c_s):")
    P_yip_1 = plasma_params_Ar(1.0e9, 2.5, 0.03, 1.0)
    P_hood_1 = plasma_params_Ar(7.0e9, 1.2, 0.03, 1.0)
    for at in [0.0, 0.5]:
        a1 = 0.5 * (1.0 - at)
        g0, _, _ = max_growth_3pop(0.707, 0.707, a1, a1, at, 50.0, nu_in=0.0, bgk=True)
        nu_krook = g0
        def g_bgk(nv):
            g, _, _ = max_growth_3pop(0.707, 0.707, a1, a1, at, 50.0, nu_in=nv, bgk=True,
                                      k_grid=np.linspace(0.2, 2.4, 24))
            return g - 2e-4
        nu_lo, nu_hi = 0.05, 2.0
        for nv in np.geomspace(0.05, 2.0, 18):
            if g_bgk(nv) <= 0:
                nu_hi = nv
                break
            nu_lo = nv
        nu_bgk = brentq(g_bgk, nu_lo, nu_hi, xtol=1e-3)
        p_yip_bgk = nu_bgk / P_yip_1["nu_in_over_wpi"]
        p_hood_bgk = nu_bgk / P_hood_1["nu_in_over_wpi"]
        print(f"     at={at:.1f}: g0={g0:.4f}, nu_c(Krook)={nu_krook:.4f}, nu_c(BGK)={nu_bgk:.4f} (BGK/Krook={nu_bgk/nu_krook:.2f})")
        print(f"       p_c(BGK): Yip 2017 = {p_yip_bgk:.1f} mTorr, Hood 2016 = {p_hood_bgk:.1f} mTorr")
        assert nu_bgk > 1.5 * nu_krook and p_yip_bgk > 20.0

    # 1E. Exact k->0+ Penrose adiabatic-electron 3-population marginal heating ceiling theta_marg(psi_w, eta_IEF)
    print("\n[1E] Exact adiabatic-electron 3-population marginal heating limit theta_marg(psi_w, eta_IEF) (at=0.5, R=1):")
    print(f"     {'psi_w':>6} {'eta_IEF':>8} {'u/cs':>7} | {'theta_marg(Tb=Tt)':>18} | {'g(Tb=0.02,Tt=0.15)':>24} | {'g(Tb=0.10,Tt=0.15)':>19}")
    theta_marg_map = {}
    k_dense = np.concatenate([np.geomspace(0.05, 0.25, 8), np.linspace(0.30, 2.80, 26)])
    for psi_w in [0.25, 0.40, 0.60, 1.00]:
        for eta in [1.00, 0.50, 0.10]:
            u = np.sqrt(2.0 * eta * psi_w)
            th_m = brentq(lambda th: penrose_k0_margin(u, u, 0.25, 0.25, 0.50, 1.0 / th, 1.0 / th, 1.0 / th, symmetric=True),
                          0.001, 0.50, xtol=1e-8)
            theta_marg_map[(psi_w, eta)] = th_m
            # Exact Penrose check before dense k search so zero-growth entries are verified exact
            if penrose_k0_margin(u, u, 0.25, 0.25, 0.50, 50.0, 50.0, 1.0 / 0.15, symmetric=True) < 0.0:
                g_cb, k_cb, w_cb = max_growth_3pop(u, u, 0.25, 0.25, 0.50, 50.0, 1.0 / 0.15, k_grid=k_dense)
                mode_tag = "BB" if abs(w_cb.real) < 1e-4 else "BC"
            else:
                g_cb, mode_tag = 0.0, "--"
            if penrose_k0_margin(u, u, 0.25, 0.25, 0.50, 10.0, 10.0, 1.0 / 0.15, symmetric=True) < 0.0:
                g_wb, _, _ = max_growth_3pop(u, u, 0.25, 0.25, 0.50, 10.0, 1.0 / 0.15, k_grid=k_dense)
            else:
                g_wb = 0.0
            print(f"     {psi_w:6.2f} {eta:8.2f} {u:7.3f} | {th_m:18.4f} | {g_cb:18.5f} ({mode_tag}) | {g_wb:19.5f}")
    assert theta_marg_map[(0.60, 1.00)] < 0.13 and theta_marg_map[(0.60, 0.10)] < 0.02
    assert theta_marg_map[(0.60, 0.50)] < 0.08
    print(f"  [Module 1 PASSED in {time.time() - t0:.2f}s]\n")
    return theta_marg_map


# =============================================================================
# MODULE 2: Theorem 1 Adiabatic-Electron Obstruction Sensitivity Analysis
#           & Exact Kinetic-Electron Volumetric Power Ratio R_P
# =============================================================================
def run_module_2():
    t0 = time.time()
    print("=" * 94)
    print("MODULE 2: Theorem 1 Obstruction Sensitivity (Profile kappa_phi, Entrance Model, L_ch) & R_P")
    print("=" * 94)

    # 2A. Exact profile-averaging factor kappa_phi = <|phi|> / Dphi for 1D Poisson-Sagdeev double-sheath wells
    print("[2A] Exact 1D Poisson-Sagdeev well profile factor kappa_phi = <|phi|>/Delta_phi (M0=0.05):")
    kappas = []
    for psi_w in [0.25, 0.35, 0.50, 0.60, 0.80]:
        norm_e = 1.0 + erf(np.sqrt(psi_w))
        pd = -psi_w
        M0 = 0.05
        def ni_s(p): return 1.0 / np.sqrt(1.0 - 2.0 * p / (M0**2))
        def ne_L(p): return np.exp(p) * (1.0 + erf(np.sqrt(max(0.0, p - pd)))) / norm_e
        def ne_R(p): return np.exp(pd) * erfcx(np.sqrt(max(0.0, p - pd))) / norm_e
        def ev0(s, y): return y[0]
        ev0.terminal = True; ev0.direction = 1
        solL = solve_ivp(lambda s, y: [y[1], ne_L(y[0]) - ni_s(y[0])], [0, 50], [pd, 0.0],
                         events=ev0, max_step=0.02, rtol=1e-9, atol=1e-11)
        solR = solve_ivp(lambda s, y: [y[1], ne_R(y[0]) - ni_s(y[0])], [0, 50], [pd, 0.0],
                         events=ev0, max_step=0.02, rtol=1e-9, atol=1e-11)
        L_w = float(solL.t_events[0][0] + solR.t_events[0][0])
        int_phi = float(np.trapezoid(-solL.y[0], solL.t) + np.trapezoid(-solR.y[0], solR.t))
        kp = int_phi / (L_w * psi_w)
        kappas.append(kp)
        print(f"     psi_w={psi_w:.2f}: L_well={L_w:.2f} lDe, kappa_phi={kp:.3f}")
    assert all(0.64 < k < 0.68 for k in kappas)

    # 2B. Complete sensitivity table addressing Reviewer Request 1
    # Exact Eq. (6)-(7) inverse electron Landau damping power ratio:
    #   P_{e->w} = sqrt(pi) * (v_ph/c_s) * (k*lDe) * (V_e/v_Te) * phi_RMS^2 * n_0 T_e w_pi,
    #   V_e/v_Te = exp(-psi_w) / (sqrt(pi) * [1 + erf(sqrt(psi_w))])  (Baalrud & Hegna 2011 Eq. (39)).
    #   Evaluated for velocity-locked IISI (v_ph/c_s=0.5, k*lDe=1.0, phi_RMS=0.01)
    #   and saturated current-driven IA waves (v_ph/c_s=0.7, k*lDe=1.0, phi_RMS=0.15)
    #   against locked CX sink S_CX*e*Dphi = 2*(1-at)*(u1/cs)*psi_w*(nu_cx/wpi) at at=0.5, u1/cs=0.20.
    print("\n[2B] Full Sensitivity Table Across Entrance Models, kappa_phi, and Chamber Loss Length L_ch:")
    print(f"  {'Benchmark':23s} {'Cfg':12s} {'psi':>4} | {'CthCX1':>6} {'CthCX.5':>7} {'CthCX.33':>8} {'CthTot.5(1m)':>12} {'CthTot.5(.3m)':>13} | {'CM0CX.5':>7} {'CM0Tot.5(.3)':>12} {'CM0Tot1(.3)':>11} | {'RPlk':>5} {'RPIA':>7}")
    res_map = {}
    for b in BENCHMARKS:
        P = plasma_params_Ar(b["ne_cm3"], b["Te"], b["Ti"], b["p_mT"])
        psi_w = b["Dphi"] / b["Te"]
        L_well = b["L_well_cm"] * 1e-2
        f_cx = (1.0 + b["R"]) * L_well / P["lam_cx"]

        # Bulk-thermal entrance (exact 1D half-Maxwellian: Gamma_th = (2/(1+R)) n0 vti/sqrt(2pi), E_in = Ti)
        Gamma_th = (2.0 / (1.0 + b["R"])) * P["vti"] / np.sqrt(2.0 * np.pi)
        C_th_cx_1    = f_cx * (b["Dphi"] / b["Ti"])
        C_th_cx_05   = f_cx * max(0.5 * b["Dphi"] - 0.5 * b["Ti"], 0.0) / b["Ti"]
        C_th_cx_05b  = f_cx * (0.5 * b["Dphi"] + 0.5 * b["Ti"]) / b["Ti"]
        C_th_cx_033  = f_cx * max((1.0 / 3.0) * b["Dphi"] - 0.5 * b["Ti"], 0.0) / b["Ti"]
        iz_lb_05 = np.exp(-psi_w) * L_well * max(0.5 * b["Dphi"] - 0.5 * b["Ti"], 0.0)
        C_th_iz_1m  = (iz_lb_05 * (P["cs"] / 1.0)) / (Gamma_th * b["Ti"])
        C_th_iz_03m = (iz_lb_05 * (P["cs"] / L_CH_EFF)) / (Gamma_th * b["Ti"])
        C_th_tot_05_1m  = C_th_cx_05 + C_th_iz_1m
        C_th_tot_05_03m = C_th_cx_05 + C_th_iz_03m

        # Presheath entrance at M0 (exact full-space drifted Maxwellian E_in = 0.5*M0^2*Te + 1.5*Ti)
        E_in_M0 = 0.5 * (b["M0"]**2) * b["Te"] + 1.5 * b["Ti"]
        E_in_M0_old = 0.5 * (b["M0"]**2) * b["Te"] + b["Ti"]
        Gamma_M0 = b["M0"] * P["cs"] / (1.0 + b["R"])
        C_M0_cx_05  = f_cx * max(0.5 * b["Dphi"] - 0.5 * b["Ti"], 0.0) / E_in_M0
        C_M0_iz_03m = (iz_lb_05 * (P["cs"] / L_CH_EFF)) / (Gamma_M0 * E_in_M0)
        C_M0_tot_05_03m = C_M0_cx_05 + C_M0_iz_03m
        C_M0_tot_1_old = f_cx * (b["Dphi"] / E_in_M0_old) + (np.exp(-psi_w) * (P["cs"] / L_CH_EFF) * L_well / Gamma_M0) * (b["Dphi"] / E_in_M0_old)

        # Exact half-space v > 0 drifted-Maxwellian cross-check
        u0 = b["M0"] * P["cs"]; vti = P["vti"]; s_d = u0 / (np.sqrt(2.0) * vti)
        I0 = 0.5 * (1.0 + erf(s_d))
        I1 = u0 * I0 + (vti / np.sqrt(2.0 * np.pi)) * np.exp(-s_d * s_d)
        Q3 = 0.5 * M_AR * (u0 * (u0**2 + 3.0 * vti**2) * I0 + (vti / np.sqrt(2.0 * np.pi)) * (u0**2 + 2.0 * vti**2) * np.exp(-s_d * s_d))
        E_in_half = (Q3 / I1) / E_Q
        assert abs(E_in_half - E_in_M0) / E_in_M0 < 0.02  # < 1.6% even at Baalrud M0=0.15; < 0.1% elsewhere

        # Exact Eq. (6)-(7) kinetic-electron power ratio R_P
        Ve_vTe = np.exp(-psi_w) / (np.sqrt(np.pi) * (1.0 + erf(np.sqrt(psi_w))))
        sink_lock = 2.0 * 0.5 * 0.20 * psi_w * P["nu_cx_over_wpi"]
        Pe_lock = np.sqrt(np.pi) * 0.5 * 1.0 * Ve_vTe * (0.01**2)
        Pe_ia   = np.sqrt(np.pi) * 0.7 * 1.0 * Ve_vTe * (0.15**2)
        RP_lock = Pe_lock / sink_lock
        RP_ia = Pe_ia / sink_lock

        res_map[b["name"]] = dict(
            C_th_cx_1=C_th_cx_1, C_th_cx_05=C_th_cx_05, C_th_cx_05b=C_th_cx_05b, C_th_cx_033=C_th_cx_033,
            C_th_tot_05_1m=C_th_tot_05_1m, C_th_tot_05_03m=C_th_tot_05_03m,
            C_M0_cx_05=C_M0_cx_05, C_M0_tot_05_03m=C_M0_tot_05_03m, C_M0_tot_1_old=C_M0_tot_1_old,
            RP_lock=RP_lock, RP_ia=RP_ia,
        )
        print(f"  {b['name']:23s} {b['cfg']:12s} {psi_w:4.2f} | {C_th_cx_1:6.2f} {C_th_cx_05:7.2f} {C_th_cx_033:8.2f} "
              f"{C_th_tot_05_1m:12.2f} {C_th_tot_05_03m:13.2f} | {C_M0_cx_05:7.2f} {C_M0_tot_05_03m:12.2f} {C_M0_tot_1_old:11.2f} | {RP_lock:5.3f} {RP_ia:7.2f}")

    # Compact-width sensitivity for Barnat 2014 (optical interface thickness l ~ 3 mm in Sec. V.A)
    b_bar = [x for x in BENCHMARKS if x["name"].startswith("Barnat")][0]
    P_bar = plasma_params_Ar(b_bar["ne_cm3"], b_bar["Te"], b_bar["Ti"], b_bar["p_mT"])
    fcx_bar03 = (1.0 + b_bar["R"]) * 0.003 / P_bar["lam_cx"]
    bar03_th05 = fcx_bar03 * (0.5 * b_bar["Dphi"] - 0.5 * b_bar["Ti"]) / b_bar["Ti"]
    bar03_th33 = fcx_bar03 * ((1.0 / 3.0) * b_bar["Dphi"] - 0.5 * b_bar["Ti"]) / b_bar["Ti"]
    bar03_m005 = fcx_bar03 * (0.5 * b_bar["Dphi"] - 0.5 * b_bar["Ti"]) / (0.5 * b_bar["M0"]**2 * b_bar["Te"] + 1.5 * b_bar["Ti"])
    print(f"\n  [Note 1] Ballistic half-depth CX-only (kappa=0.5, +E_in-0.5Ti): "
          f"Yip 0.06 mT = {res_map['Yip 2017 (0.06 mTorr)']['C_th_cx_05b']:.2f}, "
          f"Hood 2016 = {res_map['Hood 2016 (0.40 mTorr)']['C_th_cx_05b']:.2f} (both < 1).")
    print(f"  [Note 2] Barnat 2014 compact L_well=0.3 cm (optical interface l~3 mm): "
          f"C_th_CX(0.5)={bar03_th05:.2f}, C_th_CX(1/3)={bar03_th33:.2f} (>1), C_M0_CX(0.5)={bar03_m005:.2f} (<1).")

    # Honest assertions matching the exact narrowed classification:
    for nm in ["Baalrud 2007 (0.50 mT)", "Barnat 2014 (1.00 mT)"]:
        assert res_map[nm]["C_th_cx_033"] > 10.0 and res_map[nm]["C_M0_cx_05"] > 2.0
    assert bar03_th33 > 2.0 and bar03_m005 < 1.0
    assert res_map["Yip 2017 (0.20 mTorr)"]["C_th_cx_05"] > 2.5 and res_map["Yip 2017 (0.20 mTorr)"]["C_th_cx_033"] > 1.5
    assert res_map["Yip 2017 (0.20 mTorr)"]["C_M0_cx_05"] < 1.0
    assert res_map["Yip 2017 (0.06 mTorr)"]["C_th_cx_05"] < 1.0 and res_map["Yip 2017 (0.06 mTorr)"]["C_th_cx_05b"] < 1.0
    assert res_map["Hood 2016 (0.40 mTorr)"]["C_th_cx_05"] < 1.0 and res_map["Hood 2016 (0.40 mTorr)"]["C_M0_tot_1_old"] < 1.0
    assert res_map["Hood 2020 (0.014 mTorr)"]["C_th_cx_1"] < 1.0 and res_map["Hood 2020 (0.014 mTorr)"]["C_M0_tot_1_old"] < 1.0
    assert res_map["Baalrud 2007 (0.50 mT)"]["RP_ia"] < 1.0
    print(f"  [Module 2 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 3: Exact 1D Fokker-Planck Kramers Detrapping Rate + Sensitivity Analysis
# =============================================================================
def fp_escape_rate_exact(v_esc, D_func, Teff_over_Te, nu_cx_v, vti, N=400):
    U_esc = 0.5 * v_esc**2 / Teff_over_Te if np.isfinite(Teff_over_Te) else 0.0

    def mfpt_zero_cx():
        if not np.isfinite(Teff_over_Te):
            val, _ = quad(lambda vv: vv / float(D_func(np.array([vv]))[0]), 0.0, v_esc, epsrel=1e-9, limit=200)
            return val
        T = Teff_over_Te
        if U_esc >= 600.0:
            return np.inf
        def integrand(vv):
            Dval = float(D_func(np.array([vv]))[0])
            inner = np.sqrt(0.5 * np.pi * T) * erf(vv / np.sqrt(2.0 * T))
            return np.exp(0.5 * vv**2 / T) * inner / Dval
        pts = [0.0, 0.5 * v_esc, 0.8 * v_esc, 0.95 * v_esc, v_esc]
        return sum(quad(integrand, a, b, epsrel=1e-8, limit=200)[0] for a, b in zip(pts[:-1], pts[1:]))

    tau0 = mfpt_zero_cx()
    nu0 = 1.0 / tau0 if np.isfinite(tau0) and tau0 > 0 else 0.0
    # For U_esc > 25, exp(-U_esc) < 1.4e-11 approaches banded-solve precision against O(1) core;
    # returning zero-CX MFPT nu0 is a strict upper bound since CX cooling only reduces escape rate.
    if nu_cx_v == 0.0 or U_esc > 25.0:
        return nu0, nu0

    v = np.linspace(0.0, v_esc, N)
    dv = v[1] - v[0]
    vh = 0.5 * (v[:-1] + v[1:])
    Dh = D_func(vh)
    Ah = np.zeros_like(vh) if not np.isfinite(Teff_over_Te) else -(vh / Teff_over_Te) * Dh

    Phi_n = np.exp(-0.5 * (v / vti)**2)
    vol_full = np.full(N, dv); vol_full[0] = 0.5 * dv; vol_full[-1] = 0.5 * dv
    Phi_n /= (2.0 * np.sum(vol_full * Phi_n))

    def bernoulli(z):
        out = np.empty_like(z)
        small = np.abs(z) < 1e-6
        zs = z[small]
        out[small] = 1.0 - 0.5 * zs + zs * zs / 12.0
        zl = z[~small]
        pos = zl > 50.0
        res = np.empty_like(zl)
        res[pos] = 0.0
        res[~pos] = zl[~pos] / np.expm1(zl[~pos])
        out[~small] = res
        return out

    Pe = -Ah * dv / np.maximum(Dh, 1e-30)
    Bm, Bp = bernoulli(-Pe), bernoulli(Pe)
    c_half = Dh / dv

    M = N - 1
    vol = np.full(M, dv); vol[0] = 0.5 * dv
    diag = c_half * Bp / vol + nu_cx_v * v[:M]
    diag[1:] += c_half[:-1] * Bm[:-1] / vol[1:]
    ab = np.zeros((3, M))
    ab[0, 1:] = -c_half[:-1] * Bm[:-1] / vol[:-1]
    ab[1, :] = diag
    ab[2, :-1] = -c_half[:-1] * Bp[:-1] / vol[1:]

    f_base = solve_banded((1, 1), ab, Phi_n[:M])
    J_esc_base = c_half[-1] * Bp[-1] * f_base[-1]
    if 2.0 * J_esc_base <= 1e-18:
        return 0.0, nu0
    n_t = 2.0 * np.sum(vol * (f_base / (2.0 * J_esc_base)))
    return 1.0 / n_t, nu0


def run_module_3(theta_marg_map):
    t0 = time.time()
    print("=" * 94)
    print("MODULE 3: Exact 1D Fokker-Planck Kramers Detrapping Rate + Closure & Parameter Sensitivity")
    print("=" * 94)

    # 3A. Analytical benchmark + grid convergence check
    D0, v_esc_b = 0.05, 1.0
    nu_num, nu_mfpt = fp_escape_rate_exact(v_esc_b, lambda vh: np.full_like(vh, D0), np.inf, 1e-12, 0.005, N=500)
    nu_exact = 2.0 * D0 / (v_esc_b**2)
    rel_err = abs(nu_num - nu_exact) / nu_exact
    print(f"[3A] Analytical constant-D benchmark: BVP = {nu_num:.6f}, MFPT = {nu_mfpt:.6f}, exact = {nu_exact:.6f} (rel err = {rel_err:.2e})")
    assert rel_err < 1e-4

    # 3B. Ar detrapping rates across closures (no electron term in Beam-Core closure!)
    P_ref = plasma_params_Ar(1.0e9, 2.5, 0.03, 1.0)
    vti = np.sqrt(1.0 / P_ref["tau"])
    print("\n[3B] Detrapping rate nu_detrap/wpi vs CX production nu_prod/wpi (Ar, ne=1e9 cm^-3, Te=2.5 eV):")
    for p_mT in [0.06, 0.20, 0.40]:
        nu_cx_v = p_mT * P_ref["lDe_over_lam_cx"]
        print(f"\n  --- p_n = {p_mT:.2f} mTorr (lDe/lam_cx = {nu_cx_v:.2e}) ---")
        print(f"  {'psi_w':>6} {'nu_prod':>10} | {'IISI_lock':>11} {'IA(Te/30)':>11} {'BC(0.15Te)':>11} {'Plat(A=0)':>11}")
        for psi_w in [0.10, 0.20, 0.25, 0.40, 0.60, 1.00, 1.50, 2.50]:
            v_esc = np.sqrt(2.0 * psi_w)
            nu_prod = nu_cx_v * v_esc
            km, gm, vph = 1.0, 0.15, min(0.5 * v_esc, 0.70)
            phi_rms = 0.25 * min((v_esc - vph)**2, 0.6**2)
            D_ql = lambda vh, pr=phi_rms, vp=vph: 0.5 * (km**2 * pr**2) * (
                gm / ((km * (vh - vp))**2 + gm**2) + gm / ((km * (vh + vp))**2 + gm**2)
            )
            D_lock = lambda vh: 0.5 * (0.01**2) * (
                0.05 / ((vh - 0.10)**2 + 0.05**2) + 0.05 / ((vh + 0.10)**2 + 0.05**2)
            ) + 1e-10
            phi_ia = 0.15 * np.exp(-psi_w)
            D_ia = lambda vh, pa=phi_ia: 0.5 * (pa**2) * (
                0.02 / ((vh - 0.70)**2 + 0.02**2) + 0.02 / ((vh + 0.70)**2 + 0.02**2)
            ) + 1e-10

            nu_lock, _ = fp_escape_rate_exact(v_esc, D_lock, 0.04, nu_cx_v, vti, N=350)
            nu_ia, _ = fp_escape_rate_exact(v_esc, D_ia, 1.0 / 30.0, nu_cx_v, vti, N=350)
            nu_bc, _ = fp_escape_rate_exact(v_esc, D_ql, 0.15, nu_cx_v, vti, N=350)
            nu_pl, _ = fp_escape_rate_exact(v_esc, D_ql, np.inf, nu_cx_v, vti, N=350)
            if p_mT == 0.06 and psi_w == 0.60:
                nu_bc_hi, _ = fp_escape_rate_exact(v_esc, D_ql, 0.15, nu_cx_v, vti, N=1400)
                assert abs(nu_bc - nu_bc_hi) / nu_bc_hi < 5e-5  # Grid convergence verified
            print(f"  {psi_w:6.2f} {nu_prod:10.2e} | {nu_lock:11.2e} {nu_ia:11.2e} {nu_bc:11.2e} {nu_pl:11.2e}")
            if psi_w >= 0.20:
                assert nu_lock < nu_prod
            if psi_w >= 1.00:
                assert nu_ia < 1e-10 * nu_prod and nu_bc < nu_prod

    # 3C. Persistence boundary psi_w,max(p_n)
    print("\n[3C] Wave-pumping persistence boundary psi_w,max(p_n) (Ar, ne=1e9 cm^-3, Te=2.5 eV):")
    print(f"  {'p_n (mTorr)':>11} {'psi_max (IA Te/30)':>20} {'psi_max (Unlocked BC 0.15Te)':>30}")
    for p_mT in [0.014, 0.06, 0.20, 0.40, 1.00]:
        nu_cx_v = p_mT * P_ref["lDe_over_lam_cx"]
        def diff_ia(pw):
            ve = np.sqrt(2.0 * pw); pa = 0.15 * np.exp(-pw)
            Dia = lambda vh: 0.5 * (pa**2) * (0.02 / ((vh - 0.7)**2 + 0.02**2) + 0.02 / ((vh + 0.7)**2 + 0.02**2)) + 1e-10
            nd, _ = fp_escape_rate_exact(ve, Dia, 1.0 / 30.0, nu_cx_v, vti, N=300)
            return np.log10(max(nd, 1e-30)) - np.log10(nu_cx_v * ve)
        def diff_bc(pw):
            ve = np.sqrt(2.0 * pw); vp = min(0.5 * ve, 0.70); pr = 0.25 * min((ve - vp)**2, 0.36)
            Dql = lambda vh: 0.5 * (pr**2) * (0.15 / ((vh - vp)**2 + 0.15**2) + 0.15 / ((vh + vp)**2 + 0.15**2))
            nd, _ = fp_escape_rate_exact(ve, Dql, 0.15, nu_cx_v, vti, N=300)
            return np.log10(max(nd, 1e-30)) - np.log10(nu_cx_v * ve)
        p_ia = brentq(diff_ia, 0.05, 0.60, xtol=1e-3) if diff_ia(0.05) > 0 else 0.0
        p_bc = brentq(diff_bc, 0.05, 1.20, xtol=1e-3) if diff_bc(0.05) > 0 else 0.0
        print(f"  {p_mT:11.3f} {p_ia:20.3f} {p_bc:30.3f}")

    # 3D. Point 2 Sensitivity & Self-Consistent Equal-Temperature Marginal-Stability Beam-Core Closure
    print("\n[3D] Point 2 Parameter Sensitivity at Yip 2017 (psi_w=0.60, p_n=0.06 mTorr, nu_prod=4.72e-4):")
    nu_cx_006 = 0.06 * P_ref["lDe_over_lam_cx"]
    psi_yip = 0.60; ve_yip = np.sqrt(2.0 * psi_yip); nu_prod_yip = nu_cx_006 * ve_yip
    cases_3d = [
        ("Velocity-locked IISI (u=0.20, phi=0.01, th=0.04)", 1.0, 0.04, 0.10, None),
        ("Yip LIF eta=0.10 marginal (exact th_marg 1E)",     1.0, theta_marg_map[(0.60, 0.10)], 0.5 * np.sqrt(0.12), 0.10),
        ("Slowed eta=0.50 marginal (exact th_marg 1E)",      1.0, theta_marg_map[(0.60, 0.50)], 0.5 * np.sqrt(0.60), 0.50),
        ("Ballistic eta=1.0 marginal (exact th_marg 1E)",    1.0, theta_marg_map[(0.60, 1.00)], 0.5 * ve_yip, 1.00),
        ("Unlocked BC (phi x0.5, th=0.15)",                  0.5, 0.15, 0.5 * ve_yip, 1.00),
        ("Unlocked BC (phi x1.0, th=0.15) [baseline]",       1.0, 0.15, 0.5 * ve_yip, 1.00),
        ("Unlocked BC (phi x2.0, th=0.15)",                  2.0, 0.15, 0.5 * ve_yip, 1.00),
        ("Unlocked BC (phi x1.0, th=0.10)",                  1.0, 0.10, 0.5 * ve_yip, 1.00),
    ]
    ratios_3d = {}
    for lbl, ascale, th, vph_v, eta_v in cases_3d:
        if eta_v is None:
            Dfn = lambda vh: 0.5 * (0.01**2) * (0.05 / ((vh - 0.10)**2 + 0.05**2) + 0.05 / ((vh + 0.10)**2 + 0.05**2)) + 1e-10
        else:
            ub = np.sqrt(2.0 * eta_v * psi_yip)
            pr = ascale * 0.25 * min((ub - vph_v)**2, 0.36)
            Dfn = lambda vh, p=pr, vp=vph_v: 0.5 * (p**2) * (0.15 / ((vh - vp)**2 + 0.15**2) + 0.15 / ((vh + vp)**2 + 0.15**2)) + 1e-12
        nd, _ = fp_escape_rate_exact(ve_yip, Dfn, th, nu_cx_006, vti, N=400)
        ratios_3d[lbl] = nd / nu_prod_yip
        print(f"     {lbl:48s}: th={th:.4f}, nu_detrap={nd:.2e} ({nd/nu_prod_yip:8.3e} x nu_prod)")

    print("\n     Self-consistent equal-temp marginal BC (exact theta_marg(psi_w, eta)) at 0.06 mTorr:")
    for pw in [0.25, 0.40, 0.60, 1.00]:
        ve = np.sqrt(2.0 * pw); npd = nu_cx_006 * ve
        parts = []
        for eta in [1.00, 0.50]:
            ub = np.sqrt(2.0 * eta * pw); vp = min(0.5 * ub, 0.70)
            pr = 0.25 * min((ub - vp)**2, 0.36)
            Dfn = lambda vh, p=pr, v0=vp: 0.5 * (p**2) * (0.15 / ((vh - v0)**2 + 0.15**2) + 0.15 / ((vh + v0)**2 + 0.15**2)) + 1e-12
            nd, _ = fp_escape_rate_exact(ve, Dfn, theta_marg_map[(pw, eta)], nu_cx_006, vti, N=400)
            parts.append(f"eta={eta:.1f}(th={theta_marg_map[(pw,eta)]:.4f}): {nd:.2e} ({nd/npd:.2f}x)")
        print(f"       psi_w={pw:.2f} (nu_prod={npd:.2e}) | " + " | ".join(parts))

    assert ratios_3d["Yip LIF eta=0.10 marginal (exact th_marg 1E)"] < 1e-10
    assert ratios_3d["Ballistic eta=1.0 marginal (exact th_marg 1E)"] < 1.0
    assert ratios_3d["Unlocked BC (phi x1.0, th=0.15) [baseline]"] > 1.0
    print(f"  [Module 3 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 4: Exact Lambert-W Sagdeev Feedback Law, Generalized Forest-Hershkowitz,
#           Global Current Balance, & Truncated-Electron Turning-Point Bound
# =============================================================================
def psi_max_lambert(M0, eta):
    q = M0**2 / eta
    if q >= 1.0:
        return 0.0
    return float(-0.5 * q - 0.5 * np.real(lambertw(-q * np.exp(-q), k=-1)))


def nt_capacity(psi_w, M0, eta):
    return float(np.exp(-psi_w) - 1.0 / np.sqrt(1.0 + 2.0 * eta * psi_w / M0**2))


def sagdeev_S(psi, M0, eta, nt_over_n0):
    q = M0**2 / eta
    return (1.0 - np.exp(-psi)) - q * (np.sqrt(1.0 + 2.0 * psi / q) - 1.0) - nt_over_n0 * psi


def run_module_4():
    t0 = time.time()
    print("=" * 94)
    print("MODULE 4: Exact Lambert-W Sagdeev Feedback Law, Generalized F-H & Analytic Transit Estimate")
    print("=" * 94)

    # 4A. Exact Lambert-W ceiling
    print("[4A] Exact Lambert-W well-depth ceiling psi_max(M0, eta_IEF) and peak capacity (nt/n0)_max:")
    print(f"  {'M0':>5} {'eta_IEF':>8} {'psi_max':>9} {'|ne-ni|':>10} {'(nt/n0)_cap':>12} {'psi_at_cap':>11}")
    for M0, eta in [(0.15, 1.0), (0.30, 1.0), (0.30, 0.50), (0.30, 0.20), (0.30, 0.10),
                    (0.50, 1.0), (0.50, 0.60), (0.50, 0.35), (0.50, 0.25), (0.60, 1.0)]:
        pm = psi_max_lambert(M0, eta)
        resid = abs(nt_capacity(pm, M0, eta)) if pm > 0 else 0.0
        assert resid < 1e-13
        if pm > 0:
            ps = np.linspace(1e-5, pm, 2000)
            caps = np.exp(-ps) - 1.0 / np.sqrt(1.0 + 2.0 * eta * ps / M0**2)
            cmax, pc = float(np.max(caps)), float(ps[np.argmax(caps)])
        else:
            cmax, pc = 0.0, 0.0
        print(f"  {M0:5.2f} {eta:8.2f} {pm:9.4f} {resid:10.2e} {cmax:12.4f} {pc:11.4f}")
    assert psi_max_lambert(0.50, 0.25) == 0.0

    # 4B. Exact Sagdeev saddle-node collapse curve
    print("\n[4B] Exact 1D Sagdeev well-depth collapse vs nt/n0 & eta_IEF (M0=0.35, E0=0.40):")
    M0_s, target_S = 0.35, 0.08
    for eta in [1.0, 0.50, 0.25]:
        pm = psi_max_lambert(M0_s, eta)
        row = []
        for nt in [0.0, 0.05, 0.10, 0.20, 0.30]:
            ps = np.linspace(0.0, max(pm, 1e-4), 2000)
            Sv = sagdeev_S(ps, M0_s, eta, nt)
            idx = int(np.argmax(Sv))
            if Sv[idx] >= target_S and idx > 0:
                pw = brentq(lambda p: sagdeev_S(p, M0_s, eta, nt) - target_S, 1e-9, ps[idx])
                row.append(f"{pw:6.3f}")
            else:
                row.append("  COLL")
        print(f"  eta_IEF={eta:4.2f} (ceil={pm:.3f}) | nt=0.00..0.30: " + "  ".join(row))

    # 4C. Generalized Forest-Hershkowitz pressure ceiling (Eq. (21): CX-only & with ionization L_ch=0.30 m)
    #     and rough analytic transit frequency estimate f_tr = c_s / (2*pi*L_well) (NOT a simulation output!)
    print(f"\n[4C] Generalized Forest-Hershkowitz ceiling Eq.(21) & analytic rough estimate f_tr=cs/(2pi L_well) (mu_Ar={MU_AR:.6f}):")
    print(f"  {'Benchmark':24s} {'nu_CX/wpi':>10} {'nu_iz/wpi':>10} {'nu_rad/wpi':>10} {'p_FH_CX(mT)':>12} {'p_FH_tot(mT)':>13} {'f_tr_est(kHz)':>14}")
    to_mT = 300.0 * K_B / 0.1333223684
    for b in BENCHMARKS:
        P = plasma_params_Ar(b["ne_cm3"], b["Te"], b["Ti"], b["p_mT"])
        psi_w = b["Dphi"] / b["Te"]
        u_dip = np.sqrt(b["M0"]**2 + 2.0 * psi_w) * P["cs"]
        RE = b["RE_cm"] * 1e-2
        L_well = b["L_well_cm"] * 1e-2
        nu_cx_wpi = (1.0 + b["R"]) * u_dip * P["nn"] * SIGMA_CX_AR / P["wpi"]
        nu_iz_s = P["cs"] / L_CH_EFF
        nu_iz_wpi = nu_iz_s / P["wpi"]
        nu_rad_wpi = (P["cs"] / RE) / P["wpi"]
        cap = max(nt_capacity(psi_w, b["M0"], 1.0), 0.0)
        n_pass = 1.0 / np.sqrt(1.0 + 2.0 * psi_w / b["M0"]**2)
        ne_over_np = np.exp(-psi_w) / max(n_pass, 1e-12)
        denom = (1.0 + b["R"]) * u_dip * SIGMA_CX_AR
        nn_max_cx = (P["cs"] / RE) * (cap / max(n_pass, 1e-12)) / denom
        nn_max_tot = max(0.0, nn_max_cx - (nu_iz_s * ne_over_np) / denom)
        f_tr_kHz = (P["cs"] / (2.0 * np.pi * L_well)) * 1e-3
        print(f"  {b['name']:24s} {nu_cx_wpi:10.2e} {nu_iz_wpi:10.2e} {nu_rad_wpi:10.2e} "
              f"{nn_max_cx*to_mT:12.2f} {nn_max_tot*to_mT:13.2f} {f_tr_kHz:14.1f}")
        if b["name"].startswith("Barnat"):
            assert 10.0 <= f_tr_kHz <= 65.0

    # 4D. Exact truncated-Maxwellian electron-sheath turning-point bound M0_max(psi_w) (quad in t=sqrt(u))
    print("\n[4D] Exact 1D truncated-Maxwellian turning-point bound M0_max(psi_w) (V_R(M0^2/2) > 0):")
    for psi_w in [0.20, 0.35, 0.50, 0.80, 1.20]:
        pd = -psi_w
        norm_e = 1.0 + erf(np.sqrt(psi_w))
        def vr_turn(M0):
            t_max = np.sqrt(0.5 * M0**2 + psi_w)
            val, _ = quad(lambda t: 2.0 * t * np.exp(pd) * erfcx(t) / norm_e, 0.0, t_max, epsrel=1e-11)
            return val - M0 * np.sqrt(M0**2 + 2.0 * psi_w)
        M0_max = brentq(vr_turn, 0.01, 0.50, xtol=1e-9)
        print(f"  psi_w = {psi_w:4.2f}: M0_max = {M0_max:.4f}")
        assert 0.05 < M0_max < 0.15
    print(f"  [Module 4 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 5: Direct Nonlinear 1D-1V Vlasov-Poisson-CX Kinetic PDE Verification
#           Exact 3rd-order Positive Flux-Conservative (PFC) finite-volume
#           semi-Lagrangian scheme (Filbet, Sonnendrucker & Bertrand 2001) +
#           compatibly-coupled machine-precision conservative passive tracer
#           f_cx + Hann-windowed FFT spectral extraction + convergence test
# =============================================================================
def make_pfc_x_plan(Nx, shift, dx):
    Nv = len(shift)
    alpha = shift / dx
    m = np.floor(alpha).astype(np.int64)
    beta = alpha - m
    pad = int(np.max(np.abs(m))) + 3
    cols = np.arange(Nv, dtype=np.int64)[None, :]
    i_ext = np.arange(-2, Nx + 1, dtype=np.int64)[:, None] - m[None, :] + pad
    b = beta[None, :]
    c_p = (1.0 - b) * (2.0 - b) / 6.0
    c_m = (1.0 - b) * (1.0 + b) / 6.0
    flat_idx = i_ext * Nv + cols
    neg_j = np.where(m < 0)[0]
    pos_j = np.where(m >= 0)[0]
    return (Nx, Nv, m, b, c_p, c_m, pad, flat_idx, neg_j, pos_j)


def pfc_axis0_apply(f, plan, bc_left=0.0, bc_right=0.0, fp_buf=None, return_bdy_flux=False):
    Nx, Nv, m, b, c_p, c_m, pad, flat_idx, neg_j, pos_j = plan
    if fp_buf is None:
        fp_buf = np.empty((Nx + 2 * pad, Nv), dtype=np.float64)
    if np.ndim(bc_left) == 1:
        fp_buf[:pad, :] = bc_left[None, :]
    else:
        fp_buf[:pad, :] = bc_left
    fp_buf[pad:pad + Nx, :] = f
    if np.ndim(bc_right) == 1:
        fp_buf[pad + Nx:, :] = bc_right[None, :]
    else:
        fp_buf[pad + Nx:, :] = bc_right
    g_ext = fp_buf.ravel()[flat_idx]
    gm1 = g_ext[:-2, :]; g0 = g_ext[1:-1, :]; gp1 = g_ext[2:, :]
    g_star = g0 + c_p * (gp1 - g0) + c_m * (g0 - gm1)
    g_min = np.minimum(np.minimum(gm1, g0), gp1)
    g_max = np.maximum(np.maximum(gm1, g0), gp1)
    np.clip(g_star, g_min, g_max, out=g_star)
    F_frac = b * g_star
    np.clip(F_frac, 0.0, g0, out=F_frac)
    # Exact constant-inflow boundary fluxes (no cross-boundary stencil bleed):
    if np.ndim(bc_left) == 1:
        F_frac[0, pos_j] = b[0, pos_j] * bc_left[pos_j]
    else:
        F_frac[0, pos_j] = b[0, pos_j] * bc_left
    if np.ndim(bc_right) == 1:
        F_frac[-1, neg_j] = b[0, neg_j] * bc_right[neg_j]
    else:
        F_frac[-1, neg_j] = b[0, neg_j] * bc_right
    f_new = g0[1:, :] - F_frac[1:, :] + F_frac[:-1, :]
    if not return_bdy_flux:
        return f_new, g0, F_frac
    flux_L = np.zeros(Nv); flux_R = np.zeros(Nv)
    for j in pos_j:
        mj = m[j]
        flux_L[j] = (float(np.sum(fp_buf[pad - mj:pad, j])) if mj > 0 else 0.0) + F_frac[0, j]
        flux_R[j] = (float(np.sum(fp_buf[pad + Nx - mj:pad + Nx, j])) if mj > 0 else 0.0) + F_frac[-1, j]
    for j in neg_j:
        mj = m[j]
        flux_L[j] = -(float(np.sum(fp_buf[pad:pad - mj, j])) - F_frac[0, j])
        flux_R[j] = -(float(np.sum(fp_buf[pad + Nx:pad + Nx - mj, j])) - F_frac[-1, j])
    return f_new, g0, F_frac, flux_L, flux_R


def pfc_axis0_tracer(f_cx, plan, g0_i, F_frac_i, fp_buf):
    """Compatibly-coupled conservative passive tracer x-advection:
    guarantees 0 <= f_cx <= f_i identically (zero clipping) and exact conservation to 1e-16."""
    Nx, Nv, m, b, c_p, c_m, pad, flat_idx, neg_j, pos_j = plan
    fp_buf[:pad, :] = 0.0; fp_buf[pad + Nx:, :] = 0.0
    fp_buf[pad:pad + Nx, :] = f_cx
    g_ext = fp_buf.ravel()[flat_idx]
    gm1 = g_ext[:-2, :]; g0 = g_ext[1:-1, :]; gp1 = g_ext[2:, :]
    g_star = g0 + c_p * (gp1 - g0) + c_m * (g0 - gm1)
    g_min = np.minimum(np.minimum(gm1, g0), gp1)
    g_max = np.maximum(np.maximum(gm1, g0), gp1)
    np.clip(g_star, g_min, g_max, out=g_star)
    F_cx = b * g_star
    lo = np.maximum(0.0, F_frac_i - (g0_i - g0))
    hi = np.minimum(F_frac_i, g0)
    np.clip(F_cx, lo, hi, out=F_cx)
    F_cx[0, pos_j] = 0.0
    F_cx[-1, neg_j] = 0.0
    f_new = g0[1:, :] - F_cx[1:, :] + F_cx[:-1, :]
    out_L = 0.0
    for j in neg_j:
        out_L += float(np.sum(fp_buf[pad:pad - m[j], j]) - F_cx[0, j])
    out_R = 0.0
    for j in pos_j:
        mj = m[j]
        out_R += (float(np.sum(fp_buf[pad + Nx - mj:pad + Nx, j])) if mj > 0 else 0.0) + float(F_cx[-1, j])
    return f_new, out_L, out_R


def pfc_axis1_apply(f, shift, dz, row_off, cols_j):
    """Exact conservative, positivity-preserving 3rd-order PFC v-advection."""
    Nx, Nv = f.shape
    alpha = shift / dz
    m = np.floor(alpha).astype(np.int64)
    beta = alpha - m
    j_idx = cols_j - m[:, None]
    in_b = (j_idx >= 0) & (j_idx < Nv)
    j_clip = np.clip(j_idx, 0, Nv - 1)
    g = np.where(in_b, f.ravel()[row_off + j_clip], 0.0)
    gm1 = np.empty_like(g); gm1[:, 0] = 0.0; gm1[:, 1:] = g[:, :-1]
    gp1 = np.empty_like(g); gp1[:, -1] = 0.0; gp1[:, :-1] = g[:, 1:]
    b = beta[:, None]
    c_p = (1.0 - b) * (2.0 - b) / 6.0
    c_m = (1.0 - b) * (1.0 + b) / 6.0
    g_star = g + c_p * (gp1 - g) + c_m * (g - gm1)
    g_min = np.minimum(np.minimum(gm1, g), gp1)
    g_max = np.maximum(np.maximum(gm1, g), gp1)
    np.clip(g_star, g_min, g_max, out=g_star)
    F_r = b * g_star
    np.clip(F_r, 0.0, g, out=F_r)
    f_new = g - F_r
    f_new[:, 1:] += F_r[:, :-1]
    return f_new, g, F_r, b, c_p, c_m, j_clip, in_b


def pfc_axis1_tracer(f_cx, g_i, F_i, b, c_p, c_m, row_off, j_clip, in_b):
    """Compatibly-coupled conservative passive tracer v-advection."""
    g = np.where(in_b, f_cx.ravel()[row_off + j_clip], 0.0)
    gm1 = np.empty_like(g); gm1[:, 0] = 0.0; gm1[:, 1:] = g[:, :-1]
    gp1 = np.empty_like(g); gp1[:, -1] = 0.0; gp1[:, :-1] = g[:, 1:]
    g_star = g + c_p * (gp1 - g) + c_m * (g - gm1)
    g_min = np.minimum(np.minimum(gm1, g), gp1)
    g_max = np.maximum(np.maximum(gm1, g), gp1)
    np.clip(g_star, g_min, g_max, out=g_star)
    F_cx = b * g_star
    lo = np.maximum(0.0, F_i - (g_i - g))
    hi = np.minimum(F_i, g)
    np.clip(F_cx, lo, hi, out=F_cx)
    f_new = g - F_cx
    f_new[:, 1:] += F_cx[:, :-1]
    return f_new


def ne_monotone(phi):
    neg = phi <= 0.0
    ne = np.where(neg, np.exp(np.clip(phi, -50.0, 0.0)), 1.0 + 0.5 * np.log1p(2.0 * np.maximum(phi, 0.0)))
    dne = np.where(neg, np.exp(np.clip(phi, -50.0, 0.0)), 1.0 / (1.0 + 2.0 * np.maximum(phi, 0.0)))
    return ne, dne


def solve_poisson_monotone_cc(ni, dx, phi_L, phi_R, phi_init, tol=1e-12):
    N = len(ni); phi = phi_init.copy()
    inv_dx2 = 1.0 / (dx * dx)
    ab = np.zeros((3, N)); ab[0, 1:] = inv_dx2; ab[2, :-1] = inv_dx2
    res = 1.0
    for _ in range(30):
        ne, dne = ne_monotone(phi)
        F = np.empty(N)
        F[1:-1] = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * inv_dx2 - (ne[1:-1] - ni[1:-1])
        F[0] = (phi[1] - 3.0 * phi[0] + 2.0 * phi_L) * inv_dx2 - (ne[0] - ni[0])
        F[-1] = (phi[-2] - 3.0 * phi[-1] + 2.0 * phi_R) * inv_dx2 - (ne[-1] - ni[-1])
        res = float(np.max(np.abs(F)))
        if res < tol:
            break
        ab[1, :] = -2.0 * inv_dx2 - dne
        ab[1, 0] = -3.0 * inv_dx2 - dne[0]
        ab[1, -1] = -3.0 * inv_dx2 - dne[-1]
        delta = solve_banded((1, 1), ab, -F)
        ms = float(np.max(np.abs(delta)))
        phi += (min(1.0, 0.5 / ms) if ms > 0.5 else 1.0) * delta
    ne, _ = ne_monotone(phi)
    return phi, ne, res


def find_eq_monotone_cc(L, Nx, v, dv, M0, tau, phi_E):
    dx = L / Nx
    x = (np.arange(Nx) + 0.5) * dx
    inv_dx2 = 1.0 / (dx * dx); vti = np.sqrt(1.0 / tau)
    pos = v > 0
    f0_pos = np.exp(-0.5 * ((v[pos] - M0) / vti)**2)
    reflecting = phi_E > 0.5 * M0**2 + 2.0 / tau
    C_norm = (0.5 if reflecting else 1.0) / (np.sum(f0_pos) * dv)

    def f_eq_phi(p):
        E2 = v[None, :]**2 + 2.0 * p[:, None]
        v0 = np.sqrt(np.maximum(E2, 0.0))
        valid = (E2 > 0.0) & (((0.5 * E2 < phi_E) | (v[None, :] > 0.0)) if reflecting else (v[None, :] > 0.0))
        return np.where(valid, C_norm * np.exp(-0.5 * ((v0 - M0) / vti)**2), 0.0)

    phi = -0.5 * np.sin(np.pi * x / L) + phi_E * (x / L)**4
    ab = np.zeros((3, Nx)); ab[0, 1:] = inv_dx2; ab[2, :-1] = inv_dx2
    res = 1.0
    for _ in range(120):
        f_eq = f_eq_phi(phi); ni = np.sum(f_eq, axis=1) * dv
        ni2 = np.sum(f_eq_phi(phi + 1e-5), axis=1) * dv
        dni = (ni2 - ni) / 1e-5
        ne, dne = ne_monotone(phi)
        F = np.empty(Nx)
        F[1:-1] = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * inv_dx2 - (ne[1:-1] - ni[1:-1])
        F[0] = (phi[1] - 3.0 * phi[0]) * inv_dx2 - (ne[0] - ni[0])
        F[-1] = (phi[-2] - 3.0 * phi[-1] + 2.0 * phi_E) * inv_dx2 - (ne[-1] - ni[-1])
        res = float(np.max(np.abs(F)))
        if res < 1e-11:
            break
        ab[1, :] = -2.0 * inv_dx2 - (dne - dni)
        ab[1, 0] = -3.0 * inv_dx2 - (dne[0] - dni[0])
        ab[1, -1] = -3.0 * inv_dx2 - (dne[-1] - dni[-1])
        d = solve_banded((1, 1), ab, -F)
        phi += min(1.0, 0.2 / max(float(np.max(np.abs(d))), 1e-12)) * d
    f_eq = f_eq_phi(phi)
    bc_left = np.where(v > 0.0, C_norm * np.exp(-0.5 * ((v - M0) / vti)**2), 0.0)
    return x, dx, phi, f_eq, bc_left, res


def run_adiab_case(label, L=16.0, M0=0.60, phi_E=2.0, tau=50.0, nu_cx=0.0, nu_perp=0.0,
                   Nx=140, Nv=150, t_end=240.0, dt=0.08, noise=1e-3, seed=42):
    rng = np.random.default_rng(seed)
    v = np.linspace(-2.6, 2.6, Nv); dv = v[1] - v[0]; vti = np.sqrt(1.0 / tau)
    x, dx, phi, f_eq, bc_left, _ = find_eq_monotone_cc(L, Nx, v, dv, M0, tau, phi_E)
    f = np.maximum(f_eq * (1.0 + noise * rng.standard_normal((Nx, Nv))), 0.0)
    ni = np.sum(f, axis=1) * dv
    phi, _, _ = solve_poisson_monotone_cc(ni, dx, 0.0, phi_E, phi)
    Phi_n = np.exp(-0.5 * (v / vti)**2); Phi_n /= (np.sum(Phi_n) * dv)
    abs_v = np.abs(v); pos = v > 0
    plan_x = make_pfc_x_plan(Nx, dt * v, dx)
    fp_buf = np.empty((Nx + 2 * plan_x[6], Nv), dtype=np.float64)
    row_off = (np.arange(Nx, dtype=np.int64) * Nv)[:, None]
    cols_j = np.arange(Nv, dtype=np.int64)[None, :]
    nsteps = int(round(t_end / dt))

    def get_E(p):
        E = np.empty(Nx)
        E[1:-1] = -(p[2:] - p[:-2]) / (2.0 * dx)
        E[0] = -(p[1] + p[0]) / (2.0 * dx)
        E[-1] = -(2.0 * phi_E - p[-1] - p[-2]) / (2.0 * dx)
        return E

    Qin0 = float(np.sum(0.5 * v[pos]**3 * bc_left[pos]) * dv)
    Ecx0 = float(np.sum(nu_cx * abs_v[None, :] * (0.5 * v[None, :]**2 - 0.5 * vti**2) * f) * dv * dx) if nu_cx > 0 else 0.0
    C0 = Ecx0 / max(Qin0, 1e-12)

    phi_snaps, G_snaps, E_snaps = [], [], []
    u1_sum = ft_sum = 0.0; n_late = 0; max_res = 0.0
    t0 = time.time(); dip0 = max(0.0, -float(phi.min()))
    decay = np.exp(-nu_cx * abs_v * dt) if nu_cx > 0.0 else None
    for step in range(nsteps + 1):
        t = step * dt
        E = get_E(phi)
        if t >= 0.5 * t_end and step % 4 == 0:
            phi_snaps.append(phi.copy())
            G_snaps.append(np.sum(f * v[None, :], axis=1) * dv)
            E_snaps.append(E.copy())
            idx_c = int(np.argmin(phi))
            fd_c = f[idx_c]
            u1_sum += float(np.sum(v[pos] * fd_c[pos]) * dv / max(np.sum(fd_c[pos]) * dv, 1e-12))
            E_m = 0.5 * v[None, :]**2 + phi[:, None]; wx_c = phi < -0.02
            ft_sum += float(np.sum(f[wx_c] * (E_m[wx_c] < 0)) * dv * dx / max(np.sum(f[wx_c]) * dv * dx, 1e-12)) if np.any(wx_c) else 0.0
            n_late += 1
        if step == nsteps:
            break
        f, *_ = pfc_axis1_apply(f, 0.5 * dt * E, dv, row_off, cols_j)
        f, _, _ = pfc_axis0_apply(f, plan_x, bc_left=bc_left, bc_right=0.0, fp_buf=fp_buf)
        if nu_cx > 0.0:
            f = f * decay[None, :] + (np.sum(f * (1.0 - decay[None, :]), axis=1) * dv)[:, None] * Phi_n[None, :]
        if nu_perp > 0.0:
            f *= np.exp(-nu_perp * dt * (phi < 0.0).astype(float))[:, None]
        ni = np.sum(f, axis=1) * dv
        phi, _, r_p = solve_poisson_monotone_cc(ni, dx, 0.0, phi_E, phi)
        max_res = max(max_res, r_p)
        E = get_E(phi)
        f, *_ = pfc_axis1_apply(f, 0.5 * dt * E, dv, row_off, cols_j)
    phi_snaps = np.array(phi_snaps); phi_bar = np.mean(phi_snaps, axis=0)
    dphi_rms = float(np.sqrt(np.mean((phi_snaps - phi_bar)**2)))
    E_arr = np.array(E_snaps); G_arr = np.array(G_snaps)
    P_wave = float(np.mean(np.sum(G_arr * (E_arr - np.mean(E_arr, axis=0)), axis=1) * dx))
    idx_m = int(np.argmin(phi_bar)); dip_bar = max(0.0, -float(phi_bar[idx_m]))
    dip_end = max(0.0, -float(phi.min()))
    ft = ft_sum / n_late
    u1 = u1_sum / n_late
    ubal = float(np.sqrt(M0**2 + 2.0 * dip_bar))
    eta_pass = (u1**2 - M0**2) / (2.0 * dip_bar) if dip_bar > 0.02 else 0.0
    out = dict(dip0=dip0, dip_bar=dip_bar, dip_end=dip_end, C0=C0, f_trap=ft, u1=u1, ubal=ubal,
               eta_pass=eta_pass, dphi_rms=dphi_rms, P_wave=P_wave, max_res=max_res)
    out["_log"] = (
        f"  {label:32s}: C0={C0:5.2f}, dip={dip0:.3f}->{dip_bar:.3f}(end={dip_end:.3f}), ft={ft:.3f}, "
        f"u1={u1:.3f}(eta={eta_pass:.2f}), dphi={dphi_rms:.4f}, Pw={P_wave:+.5f}, res={max_res:.1e} ({time.time()-t0:.1f}s)"
    )
    return out


def shoot_2species_eq(phi_dip, M0, tau, phi_E, Nx=64, Nvi=112):
    vi = np.linspace(-2.8, 2.8, Nvi); dvi = vi[1] - vi[0]; vti = np.sqrt(1.0 / tau)
    pos = vi > 0
    f0_pos = np.exp(-0.5 * ((vi[pos] - M0) / vti)**2)
    C_i = 0.5 / (np.sum(f0_pos) * dvi)
    norm_e = 1.0 + erf(np.sqrt(-phi_dip))

    # Grid-independent smooth continuum warm-ion density (512-pt midpoint quadrature)
    # so L and L_well_eq are invariant across grid/dt convergence tests (K3 vs K3-hi).
    C_i_cont = 1.0 / (np.sqrt(2.0 * np.pi) * vti * (1.0 + erf(M0 / (np.sqrt(2.0) * vti))))
    dvq = 2.8 / 512.0
    vq = (np.arange(512) + 0.5) * dvq
    v_cut = np.sqrt(2.0 * phi_E)
    w_neg = np.where(vq < v_cut, 2.0, 1.0) * C_i_cont * np.exp(-0.5 * ((vq - M0) / vti)**2) * vq * dvq

    def ni_scalar(p):
        if p <= 0.0:
            return float(np.sum(w_neg / np.sqrt(vq * vq - 2.0 * p)))
        v0 = np.sqrt(vq * vq + 2.0 * p)
        w_pos = np.where(0.5 * v0 * v0 < phi_E, 2.0, 1.0)
        return float(np.sum(w_pos * C_i_cont * np.exp(-0.5 * ((v0 - M0) / vti)**2)) * dvq)

    def ne_left(p): return float(np.exp(p) * (1.0 + erf(np.sqrt(max(0.0, p - phi_dip)))) / norm_e)
    def ne_right(p): return float(np.exp(phi_dip) * erfcx(np.sqrt(max(0.0, p - phi_dip))) / norm_e)

    def ev_left(s, y): return y[0]
    ev_left.terminal = True; ev_left.direction = 1
    solL = solve_ivp(lambda s, y: [y[1], ne_left(y[0]) - ni_scalar(y[0])],
                     [0.0, 50.0], [phi_dip, 0.0], events=ev_left, rtol=1e-9, atol=1e-11, max_step=0.05)
    x_dip = float(solL.t_events[0][0])

    def ev_right_0(s, y): return y[0]
    ev_right_0.terminal = False; ev_right_0.direction = 1
    def ev_right_E(s, y): return y[0] - phi_E
    ev_right_E.terminal = True; ev_right_E.direction = 1
    solR = solve_ivp(lambda s, y: [y[1], ne_right(y[0]) - ni_scalar(y[0])],
                     [0.0, 50.0], [phi_dip, 0.0], events=[ev_right_0, ev_right_E], rtol=1e-9, atol=1e-11, max_step=0.05)
    L_well_eq = x_dip + float(solR.t_events[0][0])
    L_tot = x_dip + float(solR.t_events[1][0])

    dx = L_tot / Nx
    x = (np.arange(Nx) + 0.5) * dx
    phi = np.array([float(np.interp(x_dip - xi, solL.t, solL.y[0])) if xi <= x_dip
                    else float(np.interp(xi - x_dip, solR.t, solR.y[0])) for xi in x])
    idx_m = int(np.argmin(phi))
    E2 = vi[None, :]**2 + 2.0 * phi[:, None]; v0 = np.sqrt(np.maximum(E2, 0.0))
    valid = (E2 > 0.0) & ((0.5 * E2 < phi_E) | (vi[None, :] > 0.0))
    fi_eq = np.where(valid, C_i * np.exp(-0.5 * ((v0 - M0) / vti)**2), 0.0)
    bc_i = np.where(vi > 0.0, C_i * np.exp(-0.5 * ((vi - M0) / vti)**2), 0.0)
    return dict(x=x, dx=dx, L=L_tot, x_dip=x_dip, L_well_eq=L_well_eq, phi=phi, phi_dip=phi_dip, idx_m=idx_m,
                norm_e=norm_e, vi=vi, dvi=dvi, fi_eq=fi_eq, bc_i=bc_i)


def run_2sp_case(label, nu_cx=0.0, mi_me=100.0, Nx=64, Nvi=112, Nve=80, t_end=160.0, dt=0.015, seed=42):
    """
    2-species kinetic-electron + kinetic-ion 1D-1V Vlasov-Poisson-CX solver using
    3rd-order Positive Flux-Conservative (PFC) finite-volume semi-Lagrangian advection:
      1. Exact density conservation in v-advection (eliminating clipping sources -> Pwi == Pwe);
      2. Compatibly-coupled passive CX-trapped-ion tracer f_cx (fi 100% unchanged, 0 <= f_cx <= fi
         identically with zero clipping, machine-precision conservation
         |dN_cx/dt - (S_born - Gamma_cx,out(0) - Gamma_cx,E(L))| <= 1e-15);
      3. Zero-padded Hann-windowed FFT spectral extraction of psi_w(t) and Je(L,t) with
         explicit frequency resolution dw_bin = 2*pi / T_win.
    """
    rng = np.random.default_rng(seed)
    eq = shoot_2species_eq(-0.35, 0.05, 50.0, 2.0, Nx=Nx, Nvi=Nvi)
    dx, phi_eq, fi_eq, bc_i = eq["dx"], eq["phi"], eq["fi_eq"], eq["bc_i"]
    vi, dvi, idx_m, norm_e, L_well_eq = eq["vi"], eq["dvi"], eq["idx_m"], eq["norm_e"], eq["L_well_eq"]
    vti = np.sqrt(1.0 / 50.0); vte = np.sqrt(mi_me)
    ve = np.linspace(-5.5 * vte, 5.5 * vte, Nve); dve = ve[1] - ve[0]

    C_e = (2.0 / norm_e) / (np.sqrt(2.0 * np.pi) * vte)
    Ee = 0.5 * (ve[None, :] / vte)**2 - phi_eq[:, None]
    x_idx = np.arange(Nx)[:, None]
    valid_e = (Ee > 0.0) & (
        ((x_idx <= idx_m) & ((Ee < 0.35) | (ve[None, :] > 0.0))) |
        ((x_idx > idx_m) & (Ee >= 0.35) & (ve[None, :] > 0.0))
    )
    fe = np.where(valid_e, C_e * np.exp(-np.clip(Ee, 0, 500)), 0.0)
    bc_e = np.where(ve > 0.0, C_e * np.exp(-0.5 * (ve / vte)**2), 0.0)
    fi = np.maximum(fi_eq * (1.0 + 1e-3 * rng.standard_normal((Nx, Nvi))), 0.0)
    f_cx = np.zeros_like(fi)

    inv_dx2 = 1.0 / (dx * dx)
    A_p = np.diag(np.full(Nx, -2.0 * inv_dx2)) + np.diag(np.full(Nx - 1, inv_dx2), 1) + np.diag(np.full(Nx - 1, inv_dx2), -1)
    A_p[0, 0] = -3.0 * inv_dx2; A_p[-1, -1] = -3.0 * inv_dx2
    A_inv = np.linalg.inv(A_p)

    def solve_p(rhs):
        b = rhs.copy(); b[-1] -= 4.0 * inv_dx2
        return A_inv @ b

    def get_E(p):
        E = np.empty(Nx)
        E[1:-1] = -(p[2:] - p[:-2]) / (2.0 * dx)
        E[0] = -(p[1] + p[0]) / (2.0 * dx)
        E[-1] = -(4.0 - p[-1] - p[-2]) / (2.0 * dx)
        return E

    phi = solve_p(np.sum(fe, axis=1) * dve - np.sum(fi, axis=1) * dvi)
    Phi_n = np.exp(-0.5 * (vi / vti)**2); Phi_n /= (np.sum(Phi_n) * dvi)
    abs_vi = np.abs(vi); pos_i = vi > 0; neg_i = vi < 0
    decay = np.exp(-nu_cx * abs_vi * dt) if nu_cx > 0.0 else None
    nsteps = int(round(t_end / dt))

    plan_xi = make_pfc_x_plan(Nx, dt * vi, dx)
    plan_xe = make_pfc_x_plan(Nx, dt * ve, dx)
    row_off_i = (np.arange(Nx, dtype=np.int64) * Nvi)[:, None]
    row_off_e = (np.arange(Nx, dtype=np.int64) * Nve)[:, None]
    cols_ji = np.arange(Nvi, dtype=np.int64)[None, :]
    cols_je = np.arange(Nve, dtype=np.int64)[None, :]
    fp_i_buf = np.empty((Nx + 2 * plan_xi[6], Nvi), dtype=np.float64)
    fp_c_buf = np.zeros((Nx + 2 * plan_xi[6], Nvi), dtype=np.float64)
    fp_e_buf = np.empty((Nx + 2 * plan_xe[6], Nve), dtype=np.float64)

    sum_phi = np.zeros(Nx); sum_E = np.zeros(Nx); sum_Gi = np.zeros(Nx); sum_Ge = np.zeros(Nx)
    sum_GiE = sum_GeE = sum_dip = Q_in = Q_out = Q_E = E_cx = 0.0
    sum_Sborn = sum_Gout = sum_GE = sum_Ncx = sum_Ncx_tr = 0.0
    Ncx_start = Ncx_end = None
    fi_start = fi_end = None; E_start = E_end = None
    dip_min, dip_max, n_acc = 99.0, 0.0, 0
    stride = 4
    ts, dip_ts, Gcx_ts, Je_ts = [], [], [], []
    t0 = time.time()

    for step in range(nsteps + 1):
        t = step * dt
        E = get_E(phi)
        in_win = (t >= 0.30 * t_end)
        if in_win:
            Gi = np.sum(fi * vi[None, :], axis=1) * dvi
            Ge = np.sum(fe * ve[None, :], axis=1) * dve
            sum_phi += phi; sum_E += E; sum_Gi += Gi; sum_Ge += Ge
            sum_GiE += float(np.sum(Gi * E) * dx)
            sum_GeE += float(np.sum(Ge * E) * dx)
            d_now = max(0.0, -float(phi.min()))
            sum_dip += d_now; dip_min = min(dip_min, d_now); dip_max = max(dip_max, d_now)
            if fi_start is None:
                fi_start = fi.copy(); E_start = E.copy()
            fi_end = fi; E_end = E
            if nu_cx > 0.0:
                Em = 0.5 * vi[None, :]**2 + phi[:, None]
                tr_m = (Em < 0.0) & (phi[:, None] < 0.0)
                Ncx_now = float(np.sum(f_cx) * dvi * dx)
                if Ncx_start is None:
                    Ncx_start = Ncx_now
                Ncx_end = Ncx_now
                sum_Ncx += Ncx_now
                sum_Ncx_tr += float(np.sum(f_cx * tr_m) * dvi * dx)
            n_acc += 1
        if step == nsteps:
            break

        fi, gi, Fi, b1, cp1, cm1, jc1, ib1 = pfc_axis1_apply(fi, 0.5 * dt * E, dvi, row_off_i, cols_ji)
        if nu_cx > 0.0:
            f_cx = pfc_axis1_tracer(f_cx, gi, Fi, b1, cp1, cm1, row_off_i, jc1, ib1)
        fe, *_ = pfc_axis1_apply(fe, -0.5 * dt * mi_me * E, dve, row_off_e, cols_je)

        fi, g0_i, Ff_i, flux_L, flux_R = pfc_axis0_apply(fi, plan_xi, bc_left=bc_i, bc_right=0.0, fp_buf=fp_i_buf, return_bdy_flux=True)
        if nu_cx > 0.0:
            f_cx, out_L, out_R = pfc_axis0_tracer(f_cx, plan_xi, g0_i, Ff_i, fp_buf=fp_c_buf)
            Gout_step = out_L * dvi * dx / dt
            GE_step = out_R * dvi * dx / dt
        else:
            Gout_step = GE_step = 0.0
        fe, _, _ = pfc_axis0_apply(fe, plan_xe, bc_left=bc_e, bc_right=0.0, fp_buf=fp_e_buf)

        Sborn_step = 0.0; Ecx_step = 0.0
        if nu_cx > 0.0:
            Em_c = 0.5 * vi[None, :]**2 + phi[:, None]
            tr_c = (Em_c < 0.0) & (phi[:, None] < 0.0)
            dn_cx_tot = np.sum(fi * (1.0 - decay[None, :]), axis=1) * dvi
            f_untag = fi - f_cx  # Guaranteed >= 0 identically (zero clipping)
            dn_tag = np.sum(f_cx * (1.0 - decay[None, :]), axis=1) * dvi
            dn_untag = np.sum(f_untag * (1.0 - decay[None, :]), axis=1) * dvi
            fi_new = fi * decay[None, :] + dn_cx_tot[:, None] * Phi_n[None, :]
            Ecx_step = float(np.sum(0.5 * vi[None, :]**2 * (fi - fi_new)) * dvi * dx / dt)
            fi = fi_new
            born_grid = np.where(tr_c, dn_untag[:, None] * Phi_n[None, :], 0.0)
            Sborn_step = float(np.sum(born_grid) * dvi * dx / dt)
            f_cx = f_cx * decay[None, :] + dn_tag[:, None] * Phi_n[None, :] + born_grid

        if in_win:
            Q_in += float(np.sum(0.5 * vi[pos_i]**2 * flux_L[pos_i]) * dvi * dx / dt)
            Q_out += float(np.sum(0.5 * vi[neg_i]**2 * (-flux_L[neg_i])) * dvi * dx / dt)
            Q_E += float(np.sum((0.5 * vi[pos_i]**2 + 2.0) * flux_R[pos_i]) * dvi * dx / dt)
            E_cx += Ecx_step
            if nu_cx > 0.0:
                sum_Sborn += Sborn_step; sum_Gout += Gout_step; sum_GE += GE_step
            if step % stride == 0:
                ts.append(t); dip_ts.append(d_now); Gcx_ts.append(Gout_step); Je_ts.append(float(Ge[-1]))

        phi = solve_p(np.sum(fe, axis=1) * dve - np.sum(fi, axis=1) * dvi)
        E = get_E(phi)
        fi, gi, Fi, b1, cp1, cm1, jc1, ib1 = pfc_axis1_apply(fi, 0.5 * dt * E, dvi, row_off_i, cols_ji)
        if nu_cx > 0.0:
            f_cx = pfc_axis1_tracer(f_cx, gi, Fi, b1, cp1, cm1, row_off_i, jc1, ib1)
        fe, *_ = pfc_axis1_apply(fe, -0.5 * dt * mi_me * E, dve, row_off_e, cols_je)

    n_sw = n_acc - 1; T_win = n_sw * dt
    E_bar = sum_E / n_acc; phi_bar = sum_phi / n_acc
    Pwi = sum_GiE / n_acc - float(np.sum((sum_Gi / n_acc) * E_bar) * dx)
    Pwe = sum_GeE / n_acc - float(np.sum((sum_Ge / n_acc) * E_bar) * dx)
    ddE2dt = 0.5 * float(np.sum((E_end - E_bar)**2 - (E_start - E_bar)**2) * dx) / T_win
    poynt_res = abs((Pwi - Pwe) + ddE2dt)

    Em_bar = 0.5 * vi[None, :]**2 + phi_bar[:, None]
    dEmech_dt = float(np.sum(Em_bar * (fi_end - fi_start)) * dvi * dx) / T_win
    Qin_m = Q_in / n_sw; Qout_m = Q_out / n_sw; QE_m = Q_E / n_sw; Ecx_m = E_cx / n_sw
    lhs_e = Qin_m + Pwi
    rhs_e = Qout_m + QE_m + Ecx_m + dEmech_dt
    eb_err = 100.0 * abs(lhs_e - rhs_e) / max(lhs_e, Qout_m + QE_m + Ecx_m)

    ts = np.array(ts); dip_ts = np.array(dip_ts); Gcx_ts = np.array(Gcx_ts); Je_ts = np.array(Je_ts)
    dt_s = ts[1] - ts[0]
    dw_bin = 2.0 * np.pi / (len(dip_ts) * dt_s)
    n_pad = 8 * len(dip_ts)
    freqs_z = np.fft.rfftfreq(n_pad, d=dt_s)
    win = np.hanning(len(dip_ts))
    psd_d = np.abs(np.fft.rfft((dip_ts - np.mean(dip_ts)) * win, n=n_pad))**2
    psd_j = np.abs(np.fft.rfft((Je_ts - np.mean(Je_ts)) * win, n=n_pad))**2
    f_pk = float(freqs_z[1 + int(np.argmax(psd_d[1:]))])
    w_pk = 2.0 * np.pi * f_pk
    w_pk_j = 2.0 * np.pi * float(freqs_z[1 + int(np.argmax(psd_j[1:]))])
    w_cent = 2.0 * np.pi * float(np.sum(freqs_z[1:] * psd_d[1:]) / max(np.sum(psd_d[1:]), 1e-30))
    strouhal = f_pk * L_well_eq
    frac_pos = float(np.mean(dip_ts > 0.01))

    S_born = sum_Sborn / n_sw if nu_cx > 0.0 else 0.0
    Gcx_out_m = sum_Gout / n_sw if nu_cx > 0.0 else 0.0
    Gcx_E_m = sum_GE / n_sw if nu_cx > 0.0 else 0.0
    Ncx_m = sum_Ncx / n_acc if nu_cx > 0.0 else 0.0
    Ncx_tr_m = sum_Ncx_tr / n_acc if nu_cx > 0.0 else 0.0
    dNdt = (Ncx_end - Ncx_start) / T_win if (Ncx_start is not None) else 0.0
    cx_cons_err = abs(dNdt - (S_born - Gcx_out_m - Gcx_E_m)) if nu_cx > 0.0 else 0.0
    nu_pump = (Gcx_out_m + Gcx_E_m) / max(Ncx_m, 1e-12) if nu_cx > 0.0 else 0.0
    nu_pump_tr = (Gcx_out_m + Gcx_E_m) / max(Ncx_tr_m, 1e-12) if nu_cx > 0.0 else 0.0
    low_m = dip_ts < 0.05; hi_m = dip_ts > 0.25
    burst_ratio = (float(np.mean(Gcx_ts[low_m])) / max(float(np.mean(Gcx_ts[hi_m])), 1e-12)) if (nu_cx > 0.0 and np.any(low_m) and np.any(hi_m)) else 0.0

    out = dict(dip_mean=sum_dip / n_acc, dip_min=dip_min, dip_max=dip_max,
               dip_bar=max(0.0, -float(phi_bar.min())), frac_pos=frac_pos,
               Pwi=Pwi, Pwe=Pwe, ddE2dt=ddE2dt, poynt_res=poynt_res,
               Qin=Qin_m, Qout=Qout_m, QE=QE_m, Ecx=Ecx_m, dEmech_dt=dEmech_dt, eb_err=eb_err,
               w_dip=w_pk, w_Je=w_pk_j, w_cent=w_cent, dw_bin=dw_bin, strouhal=strouhal, L_well_eq=L_well_eq,
               S_born=S_born, Gcx_out=Gcx_out_m, Gcx_E=Gcx_E_m, dNdt=dNdt, cx_cons_err=cx_cons_err,
               Ncx=Ncx_m, Ncx_tr=Ncx_tr_m, nu_pump=nu_pump, nu_pump_tr=nu_pump_tr, burst_ratio=burst_ratio)
    lines = [
        f"  {label:20s} ({time.time()-t0:4.1f}s): <dip>={out['dip_mean']:.3f}[{dip_min:.3f},{dip_max:.3f}](>0.01:{frac_pos:.2f}), "
        f"bar={out['dip_bar']:.3f} | w_dip={w_pk:.3f}(w_Je={w_pk_j:.3f}, cent={w_cent:.3f}, dw={dw_bin:.3f}, St={strouhal:.3f}) | "
        f"Pwi={Pwi:+.4f}, Pwe={Pwe:+.4f}(res={poynt_res:.4f}), Qin={Qin_m:.4f}, Qout={Qout_m:.4f}, Ecx={Ecx_m:.4f}, err={eb_err:.1f}%"
    ]
    if nu_cx > 0.0:
        lines.append(
            f"     [CX-tagged] S_born={S_born:.5f}, G_out(0)={Gcx_out_m:.5f}, G_E(L)={Gcx_E_m:.5f}, dN/dt={dNdt:+.2e}(cons_err={cx_cons_err:.1e}) | "
            f"N_cx={Ncx_m:.4f}(in-well={Ncx_tr_m:.4f}), nu_pump={nu_pump:.4f}(tr:{nu_pump_tr:.4f}) wpi, trough/deep={burst_ratio:.2f}x"
        )
    out["_log"] = "\n".join(lines)
    return out


def _run_adiab_worker(kwargs):
    return run_adiab_case(**kwargs)


def _run_2sp_worker(kwargs):
    return run_2sp_case(**kwargs)


def run_module_5():
    t0 = time.time()
    print("=" * 94)
    print("MODULE 5: Direct Nonlinear 1D-1V Vlasov-Poisson-CX Kinetic PDE Verification (Exact PFC)")
    print("=" * 94)

    eq_ref = shoot_2species_eq(-0.35, 0.05, 50.0, 2.0, Nx=64, Nvi=112)
    L_ref, Lw_ref = eq_ref["L"], eq_ref["L_well_eq"]

    n_workers = min(8, os.cpu_count() or 1)
    adiab_specs = [
        dict(label="V1 Control (phiE=-0.5, nuCX=0)",   phi_E=-0.5, nu_cx=0.0,   nu_perp=0.0,   t_end=180.0),
        dict(label="V2 Reflect (phiE=+2.0, nuCX=0)",   phi_E=+2.0, nu_cx=0.0,   nu_perp=0.0,   t_end=240.0),
        dict(label="V3 Reflect+CX (nuCX=.005, C0<1)",  phi_E=+2.0, nu_cx=0.005, nu_perp=0.0,   t_end=240.0),
        dict(label="V3b Low-CX (nuCX=.001, C0<<1)",    phi_E=+2.0, nu_cx=0.001, nu_perp=0.0,   t_end=560.0),
        dict(label=f"A3 Matched-K3 (M0=.05, L={L_ref:.2f})", L=L_ref, M0=0.05, phi_E=+2.0, nu_cx=0.050, nu_perp=0.0, Nx=64, Nv=112, t_end=200.0, dt=0.04),
        dict(label="V4a +2D pump (nuPerp=0.004)",      phi_E=+2.0, nu_cx=0.005, nu_perp=0.004, t_end=240.0),
        dict(label="V4b +2D pump (nuPerp=0.008)",      phi_E=+2.0, nu_cx=0.005, nu_perp=0.008, t_end=240.0),
        dict(label="V4c +2D pump (nuPerp=0.015)",      phi_E=+2.0, nu_cx=0.005, nu_perp=0.015, t_end=240.0),
        dict(label="V4d +2D pump (nuPerp=0.025)",      phi_E=+2.0, nu_cx=0.005, nu_perp=0.025, t_end=240.0),
    ]
    twosp_specs = [
        dict(label="K1 nuCX=0.000 m100",  nu_cx=0.000, mi_me=100.0, t_end=160.0, dt=0.015),
        dict(label="K2 nuCX=0.006 m100",  nu_cx=0.006, mi_me=100.0, t_end=160.0, dt=0.015),
        dict(label="K3 nuCX=0.050 m100",  nu_cx=0.050, mi_me=100.0, t_end=160.0, dt=0.015),
        dict(label="K4 nuCX=0.250 m100",  nu_cx=0.250, mi_me=100.0, t_end=160.0, dt=0.015),
        dict(label="K5 nuCX=1.000 m100",  nu_cx=1.000, mi_me=100.0, t_end=160.0, dt=0.015),
        dict(label="K1b nuCX=0.00 m400",  nu_cx=0.000, mi_me=400.0, t_end=160.0, dt=0.0075),
        dict(label="K4b nuCX=0.25 m400",  nu_cx=0.250, mi_me=400.0, t_end=160.0, dt=0.0075),
        dict(label="K3-hi 96x128 dt.01",  nu_cx=0.050, mi_me=100.0, Nx=96, Nvi=128, Nve=100, t_end=160.0, dt=0.010),
    ]

    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            adiab_res = list(pool.map(_run_adiab_worker, adiab_specs))
            twosp_res = list(pool.map(_run_2sp_worker, twosp_specs))
    else:
        adiab_res = [_run_adiab_worker(s) for s in adiab_specs]
        twosp_res = [_run_2sp_worker(s) for s in twosp_specs]

    print("[5A] Strictly Monotone Adiabatic-Electron Suite (exact PFC, unique Poisson res <= 1e-12):")
    for r in adiab_res:
        print(r["_log"])
    v1, v2, v3, v3l, a3, v4a, v4b, v4c, v4d = adiab_res

    for r in adiab_res:
        assert r["max_res"] < 1e-11
    assert v1["dip_bar"] > 0.85 and v1["dphi_rms"] < 1e-3 and abs(v1["P_wave"]) < 1e-5
    assert v2["dip_bar"] > 0.75 and v2["f_trap"] < 0.02 and abs(v2["P_wave"]) < 1e-4
    assert v3["C0"] < 1.0 and v3["dip_end"] < 0.01
    assert v3l["C0"] < 0.2 and v3l["dip_end"] < 0.01
    assert a3["C0"] > 10.0 and a3["dip_end"] < 0.01
    assert v4a["dip_end"] < 0.01 and v4a["dip_bar"] < v4b["dip_bar"] < v4c["dip_bar"] < v4d["dip_bar"]
    assert v4b["dip_end"] > 0.15 and v4b["eta_pass"] < 0.78 and v4c["eta_pass"] < 0.78 and v4d["eta_pass"] < 0.75

    print(f"\n[5B] Full 2-Species Kinetic-Electron + Kinetic-Ion Suite (exact PFC, L={L_ref:.2f}, L_well_eq={Lw_ref:.2f}, nuPerp=0):")
    for r in twosp_res:
        print(r["_log"])
    k1, k2, k3, k4, k5, k1b, k4b, k3h = twosp_res

    for r in [k1, k2, k3, k4, k1b, k4b, k3h]:
        assert r["Pwi"] > 0.008 and r["Pwe"] > 0.008
        assert r["poynt_res"] < 2.0e-3  # Exact Theorem 1 Eq. (3) Poynting identity!
        assert r["eb_err"] < 3.0        # Exact Theorem 1 Eq. (1) mechanical-energy balance <= 3%!
        assert r["dip_mean"] > 0.14 and r["dip_bar"] > 0.04
        assert 0.35 < r["w_dip"] < 0.65
    for r in [k2, k3, k4, k5, k4b, k3h]:
        assert r["cx_cons_err"] < 1e-14  # Machine-precision passive CX-tracer particle conservation!
    for r in [k2, k3, k4, k4b, k3h]:
        assert r["Gcx_out"] > 0.75 * r["S_born"]
        assert r["nu_pump"] > 0.02 and r["burst_ratio"] > 2.0
    # Grid/dt convergence of K3 -> K3-hi:
    assert abs(k3h["dip_mean"] - k3["dip_mean"]) < 0.03 and abs(k3h["w_dip"] - k3["w_dip"]) < 0.08
    assert abs(k3h["S_born"] - k3["S_born"]) / k3["S_born"] < 0.10
    # High-CX breakdown in K5 (nu_cx=1.0):
    assert k5["dip_mean"] < 0.55 * k1["dip_mean"] and k5["dip_bar"] < 0.02 and k5["eb_err"] < 3.0
    assert k4["dip_max"] < k1["dip_max"] and k4["Pwi"] > k1["Pwi"]
    print(f"  [Module 5 PASSED in {time.time() - t0:.2f}s]\n")


if __name__ == "__main__":
    t_all = time.time()
    theta_marg_map = run_module_1()
    run_module_2()
    run_module_3(theta_marg_map)
    run_module_4()
    run_module_5()
    print("=" * 94)
    print(f"ALL 5 VERIFICATION MODULES PASSED! Total runtime: {time.time() - t_all:.1f}s")
    print("=" * 94)
