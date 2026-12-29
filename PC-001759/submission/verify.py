#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001759 (PC-1759):
  "Ion escape and well depth in a double sheath with counterstreaming ions"

Uses ONLY Python standard library, numpy, and scipy (no network access).
Reproduces every analytical, numerical, benchmark, and kinetic PDE result in SOLUTION.md
and checks all key claims via quantitative assertions.
"""

import time
import numpy as np
from scipy.special import wofz, erf, erfcx, lambertw
from scipy.optimize import root, brentq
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
MU_AR = np.sqrt(2.3 * M_E / M_AR)  # 0.005620 (Baalrud et al. 2020, Eq. (eq:Vp_es))

SIGMA_CX_AR = 6.0e-19   # 6.0e-15 cm^2 (resonant Ar+-Ar CX, Phelps 1994 / Baalrud 2016)
SIGMA_TOT_AR = 1.0e-18  # 1.0e-14 cm^2 (total Ar+-Ar momentum-transfer cross section)
L_CH_EFF = 0.30         # Effective multidipole chamber loss length V / (0.6 A_w) [m]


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


# Unified experimental Ar benchmarks sourced directly from opened primary papers:
BENCHMARKS = [
    dict(name="Yip 2017 (0.06 mTorr)",   ne_cm3=1.0e9, Te=2.5, Ti=0.030, p_mT=0.060, Dphi=1.50, L_well_cm=1.5, RE_cm=1.50, M0=0.30, R=1.0),
    dict(name="Yip 2017 (0.20 mTorr)",   ne_cm3=1.0e9, Te=2.5, Ti=0.030, p_mT=0.200, Dphi=1.50, L_well_cm=1.5, RE_cm=1.50, M0=0.30, R=1.0),
    dict(name="Hood 2016 (0.40 mTorr)",  ne_cm3=7.0e9, Te=1.2, Ti=0.030, p_mT=0.400, Dphi=0.30, L_well_cm=1.2, RE_cm=0.95, M0=0.50, R=0.8),
    dict(name="Baalrud 2007 (0.50 mT)",  ne_cm3=1.0e9, Te=3.0, Ti=0.030, p_mT=0.500, Dphi=7.70, L_well_cm=1.5, RE_cm=6.91, M0=0.15, R=1.0),
    dict(name="Barnat 2014 (1.00 mT)",   ne_cm3=3.5e8, Te=4.0, Ti=0.030, p_mT=1.000, Dphi=2.00, L_well_cm=1.5, RE_cm=2.71, M0=0.30, R=1.0),
    dict(name="Hood 2020 (0.014 mTorr)", ne_cm3=9.0e8, Te=4.8, Ti=0.035, p_mT=0.014, Dphi=1.20, L_well_cm=1.5, RE_cm=2.50, M0=0.40, R=0.8),
]


# =============================================================================
# MODULE 1: Exact 3-Population Kinetic Dispersion, Velocity-Locking,
#           Penrose Mode-Splitting, Supersonic Re-Destabilization, BGK Damping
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


def max_growth_3pop(u1, u2, a1, a2, at, tau, k_grid=None, **kwargs):
    if k_grid is None:
        k_grid = np.linspace(0.15, 3.5, 35)
    best_g, best_k, best_w = 0.0, 0.0, 0.0 + 0.0j
    vr_guesses = [0.0, 0.5 * u1, -0.5 * u2, 0.85 * u1] if at > 0 else [0.0, 0.3 * u1, -0.3 * u2]
    for k in k_grid:
        for vr in vr_guesses:
            for gi in [0.04, 0.20]:
                def F(xy):
                    if xy[1] < -0.05 or abs(xy[0]) > 50.0 or xy[1] > 10.0:
                        return [1e6, 1e6]
                    val = dielectric_3pop(xy[0] + 1j * xy[1], k, u1, u2, a1, a2, at, tau, tau, tau, **kwargs)
                    if not (np.isfinite(val.real) and np.isfinite(val.imag)):
                        return [1e6, 1e6]
                    return [val.real, val.imag]
                sol = root(F, [k * vr, gi], method="hybr", tol=1e-11)
                if sol.success:
                    w = sol.x[0] + 1j * sol.x[1]
                    if w.imag > best_g and abs(dielectric_3pop(w, k, u1, u2, a1, a2, at, tau, tau, tau, **kwargs)) < 1e-8:
                        best_g, best_k, best_w = float(w.imag), float(k), w
    return best_g, best_k, best_w


def run_module_1():
    t0 = time.time()
    print("=" * 88)
    print("MODULE 1: 3-Population Kinetic Dispersion, Velocity-Locking, Mode-Splitting & BGK Damping")
    print("=" * 88)

    # 1A. Benchmark against Chapman et al. (2021) Case 1 (H/H, Te/Ti=20, u/cs=0.51)
    g_ch, k_ch, w_ch = max_growth_3pop(0.51, 0.51, 0.5, 0.5, 0.0, 20.0, k_grid=np.linspace(0.3, 2.0, 69))
    print(f"[1A] Chapman et al. (2021) Case 1 benchmark (Te/Ti=20, u/cs=0.51):")
    print(f"     Computed: k_max*lDe = {k_ch:.3f}, gamma_max/wpi = {g_ch:.4f}, wr/wpi = {w_ch.real:+.5f}")
    print(f"     Published (Table I): k_max*lDe = 1.08, gamma_max/wpi = 0.14, wr/wpi = 0.00")
    assert abs(k_ch - 1.08) < 0.03 and abs(g_ch - 0.14) < 0.005 and abs(w_ch.real) < 1e-4

    # 1B. Exact symmetric marginal threshold Z'(x_c) = 2/tau & Yip et al. (2017) velocity-locking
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
                def f_marg(u):
                    g, _, _ = max_growth_3pop(u, u, a1, a2, 0.0, tau_v, k_grid=np.geomspace(0.08, 3.0, 20))
                    return g - 2e-4
                us = np.linspace(0.10, 0.90, 33)
                u_lo, u_hi = 0.10, 0.90
                for uv in us:
                    if f_marg(uv) > 0:
                        u_hi = uv
                        break
                    u_lo = uv
                uc = brentq(f_marg, u_lo, u_hi, xtol=1e-3)
            el05 = uc**2 / (2.0 * 0.5)
            el10 = uc**2 / (2.0 * 1.0)
            print(f"     {tau_v:5.0f} {R:5.2f} {uc:8.4f} {100*el05:15.2f}% {100*el10:15.2f}%")
            if tau_v == 50.0:
                assert el05 < 0.10  # Quantitative match to Yip et al. (2017) "<10% ballistic energy"

    # 1C. Exact Penrose mode-splitting threshold & supersonic re-destabilization
    print("\n[1C] Exact 3-population trapped-core mode-splitting & supersonic re-destabilization (tau=50):")
    u_bc_max = (0.5**(1.0 / 3.0) + 0.25**(1.0 / 3.0))**1.5
    psi_bc_max = 0.5 * u_bc_max**2
    print(f"     Cold-fluid beam-core supersonic ceiling (R=1, alpha_t=0.5): u_max = {u_bc_max:.4f} cs (psi_w,max = {psi_bc_max:.4f})")
    assert abs(u_bc_max - 1.6987) < 1e-3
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
            # Supersonic well: stable at alpha_t=0, re-destabilized with vph > 0 at alpha_t=0.5!
            assert res[0][0] < 1e-3 and res[2][0] > 0.08 and res[2][1] > 0.70

    # 1D. BGK vs Krook Ar neutral-damping cutoff pressure (Adrian, Baalrud & Lafleur 2017)
    print("\n[1D] BGK vs Krook neutral-damping cutoffs in Ar (psi_w=0.25, u=0.707 cs, tau=50):")
    P_yip_1 = plasma_params_Ar(1.0e9, 2.5, 0.03, 1.0)
    P_hood_1 = plasma_params_Ar(7.0e9, 1.2, 0.03, 1.0)
    for at in [0.0, 0.5]:
        a1 = 0.5 * (1.0 - at)
        g0, _, _ = max_growth_3pop(0.707, 0.707, a1, a1, at, 50.0, nu_in=0.0, bgk=True)
        nu_krook = g0
        def g_bgk(nv):
            g, _, _ = max_growth_3pop(0.707, 0.707, a1, a1, at, 50.0, nu_in=nv, bgk=True,
                                      k_grid=np.linspace(0.2, 2.4, 20))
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
    print(f"  [Module 1 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 2: Theorem 1 Adiabatic-Electron Obstruction & Kinetic-Electron Power R_P
# =============================================================================
def run_module_2():
    t0 = time.time()
    print("=" * 88)
    print("MODULE 2: Theorem 1 Adiabatic-Electron Pumping Obstruction & Kinetic-Electron Power R_P")
    print("=" * 88)
    print(f"  {'Benchmark':24s} {'psi_w':>5} {'lcx(cm)':>7} {'C_th(CX)':>9} {'C_th(tot)':>10} {'C_M0(tot)':>10} {'R_P(lock)':>10} {'R_P(IA)':>9}")
    c_obs_map = {}
    rp_map = {}
    for b in BENCHMARKS:
        P = plasma_params_Ar(b["ne_cm3"], b["Te"], b["Ti"], b["p_mT"])
        psi_w = b["Dphi"] / b["Te"]
        L_well = b["L_well_cm"] * 1e-2
        # (a) Exact 1D bulk-thermal entrance: Gamma_in = n0*v_ti/sqrt(2*pi), E_in = Ti
        C_th_cx = ((1.0 + b["R"]) * L_well / P["lam_cx"]) * (b["Dphi"] / b["Ti"])
        Gamma_th_over_n0 = P["vti"] / np.sqrt(2.0 * np.pi)
        C_th_iz = (np.exp(-psi_w) * (P["cs"] / L_CH_EFF) * L_well / Gamma_th_over_n0) * (b["Dphi"] / b["Ti"])
        C_th_tot = C_th_cx + C_th_iz
        # (b) Subsonic presheath entrance at Mach M0: Gamma_in = n0*M0*cs/(1+R), E_in = 0.5*M0^2*Te + Ti
        E_in_M0 = 0.5 * (b["M0"]**2) * b["Te"] + b["Ti"]
        C_M0_cx = ((1.0 + b["R"]) * L_well / P["lam_cx"]) * (b["Dphi"] / E_in_M0)
        Gamma_M0_over_n0 = b["M0"] * P["cs"] / (1.0 + b["R"])
        C_M0_iz = (np.exp(-psi_w) * (P["cs"] / L_CH_EFF) * L_well / Gamma_M0_over_n0) * (b["Dphi"] / E_in_M0)
        C_M0_tot = C_M0_cx + C_M0_iz
        # Volumetric kinetic-electron wave power ratio R_P = P_{e->w} / (S_CX * e*Dphi_well)
        Ve_vTe = np.exp(-psi_w) / (2.0 * np.sqrt(np.pi))
        sink_lock = 2.0 * 0.5 * 0.20 * psi_w * P["nu_cx_over_wpi"]
        Pe_lock = 0.5 * np.sqrt(np.pi) * 0.5 * Ve_vTe * 1.0 * (0.01**2)
        Pe_ia = np.sqrt(np.pi) * 0.5 * Ve_vTe * (1.0 / 36.0)
        RP_lock = Pe_lock / sink_lock
        RP_ia = Pe_ia / sink_lock
        c_obs_map[b["name"]] = (C_th_cx, C_th_tot, C_M0_tot)
        rp_map[b["name"]] = (RP_lock, RP_ia)
        print(f"  {b['name']:24s} {psi_w:5.2f} {P['lam_cx']*1e2:7.2f} {C_th_cx:9.2f} {C_th_tot:10.2f} {C_M0_tot:10.2f} {RP_lock:10.3f} {RP_ia:9.2f}")

    # Assertions: Theorem 1 blocks pure-adiabatic pumping in moderate/deep wells (C_obs > 1),
    # and kinetic-electron wave power fails in deep wells (Baalrud 2007: R_P < 1 even at IA sat!).
    assert c_obs_map["Yip 2017 (0.06 mTorr)"][0] > 1.5
    assert c_obs_map["Yip 2017 (0.20 mTorr)"][0] > 5.0 and c_obs_map["Yip 2017 (0.20 mTorr)"][2] > 2.0
    assert c_obs_map["Hood 2016 (0.40 mTorr)"][0] > 1.5
    assert c_obs_map["Baalrud 2007 (0.50 mT)"][0] > 50.0 and c_obs_map["Baalrud 2007 (0.50 mT)"][2] > 30.0
    assert rp_map["Baalrud 2007 (0.50 mT)"][1] < 1.0
    assert rp_map["Yip 2017 (0.06 mTorr)"][0] < 0.20 and rp_map["Yip 2017 (0.20 mTorr)"][0] < 0.05
    print(f"  [Module 2 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 3: Exact 1D Fokker-Planck Kramers Detrapping Rate vs Trapping Production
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


def run_module_3():
    t0 = time.time()
    print("=" * 88)
    print("MODULE 3: Exact 1D Fokker-Planck Kramers Detrapping Rate vs. CX Trapping Production")
    print("=" * 88)

    # 3A. Benchmark against exact analytical constant-D zero-friction rate nu = 2*D / v_esc^2
    D0, v_esc_b = 0.05, 1.0
    nu_num, nu_mfpt = fp_escape_rate_exact(v_esc_b, lambda vh: np.full_like(vh, D0), np.inf, 1e-12, 0.005, N=500)
    nu_exact = 2.0 * D0 / (v_esc_b**2)
    rel_err = abs(nu_num - nu_exact) / nu_exact
    print(f"[3A] Analytical constant-D benchmark: BVP = {nu_num:.6f}, MFPT = {nu_mfpt:.6f}, exact = {nu_exact:.6f} (rel err = {rel_err:.2e})")
    assert rel_err < 1e-4

    # 3B. Ar rates (ne=1e9 cm^-3, Te=2.5 eV, Ti=0.03 eV -> tau=83.3)
    P_ref = plasma_params_Ar(1.0e9, 2.5, 0.03, 1.0)
    vti = np.sqrt(1.0 / P_ref["tau"])
    print("\n[3B] Detrapping rate nu_detrap/wpi vs CX production rate nu_prod/wpi (Ar, ne=1e9 cm^-3, Te=2.5 eV):")
    for p_mT in [0.06, 0.20, 0.40]:
        nu_cx_v = p_mT * P_ref["lDe_over_lam_cx"]
        print(f"\n  --- p_n = {p_mT:.2f} mTorr (lDe/lam_cx = {nu_cx_v:.2e}) ---")
        print(f"  {'psi_w':>6} {'nu_prod':>10} | {'IISI_lock':>11} {'IA(Te/30)':>11} {'Beam-Core':>11} {'Plat(A=0)':>11}")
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
            print(f"  {psi_w:6.2f} {nu_prod:10.2e} | {nu_lock:11.2e} {nu_ia:11.2e} {nu_bc:11.2e} {nu_pl:11.2e}")
            if psi_w >= 0.20:
                assert nu_lock < nu_prod  # Velocity-locked IISI NEVER pumps at p >= 0.06 mTorr
            if psi_w >= 1.00:
                assert nu_ia < 1e-10 * nu_prod and nu_bc < nu_prod  # Deep wells fail exponentially

    # 3C. Exact persistence boundary psi_w,max(p_n) where nu_detrap(psi_w) = nu_prod(psi_w)
    print("\n[3C] Wave-pumping persistence boundary psi_w,max(p_n) (Ar, ne=1e9 cm^-3, Te=2.5 eV):")
    print(f"  {'p_n (mTorr)':>11} {'psi_max (IA Te/30)':>20} {'psi_max (Beam-Core 0.15Te)':>28}")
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
        print(f"  {p_mT:11.3f} {p_ia:20.3f} {p_bc:28.3f}")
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
    print("=" * 88)
    print("MODULE 4: Exact Lambert-W Sagdeev Feedback Law, Generalized F-H & Global Current Balance")
    print("=" * 88)

    # 4A. Verify exact Lambert-W root identity n_e(psi_max) - n_{i,pass}(psi_max) == 0 to < 1e-14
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
    assert psi_max_lambert(0.50, 0.25) == 0.0  # Exact nonexistence criterion eta_IEF <= M0^2

    # 4B. Exact Sagdeev saddle-node collapse curve (M0=0.35, E0=0.40 -> 0.5*E0^2 = 0.08)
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

    # 4C. Generalized Forest-Hershkowitz pressure ceiling & ion-transit frequency across benchmarks
    print(f"\n[4C] Generalized Forest-Hershkowitz pressure ceiling & transit frequency (mu_Ar = {MU_AR:.6f}):")
    print(f"  {'Benchmark':24s} {'nu_CX/wpi':>10} {'nu_iz/wpi':>10} {'nu_rad/wpi':>10} {'p_max_FH(mT)':>13} {'f_tr(kHz)':>10}")
    for b in BENCHMARKS:
        P = plasma_params_Ar(b["ne_cm3"], b["Te"], b["Ti"], b["p_mT"])
        psi_w = b["Dphi"] / b["Te"]
        u_dip = np.sqrt(b["M0"]**2 + 2.0 * psi_w) * P["cs"]
        RE = b["RE_cm"] * 1e-2
        L_well = b["L_well_cm"] * 1e-2
        nu_cx_wpi = (1.0 + b["R"]) * u_dip * P["nn"] * SIGMA_CX_AR / P["wpi"]
        nu_iz_wpi = (P["cs"] / L_CH_EFF) / P["wpi"]
        nu_rad_wpi = (P["cs"] / RE) / P["wpi"]
        cap = max(nt_capacity(psi_w, b["M0"], 1.0), 0.0)
        n_pass = 1.0 / np.sqrt(1.0 + 2.0 * psi_w / b["M0"]**2)
        nn_max = (P["cs"] / (RE * (1.0 + b["R"]) * u_dip * SIGMA_CX_AR)) * (cap / max(n_pass, 1e-6))
        p_max_mT = nn_max * 300.0 * K_B / 0.1333223684
        f_tr_kHz = (P["cs"] / (2.0 * np.pi * L_well)) * 1e-3
        print(f"  {b['name']:24s} {nu_cx_wpi:10.2e} {nu_iz_wpi:10.2e} {nu_rad_wpi:10.2e} {p_max_mT:13.2f} {f_tr_kHz:10.1f}")
        if b["name"].startswith("Barnat"):
            assert 10.0 <= f_tr_kHz <= 50.0  # Direct match to Barnat et al. (2014) 10-50 kHz Ar band!

    # 4D. Exact truncated-Maxwellian electron-sheath turning-point existence bound M0_max(psi_w)
    print("\n[4D] Exact 1D truncated-Maxwellian turning-point bound M0_max(psi_w) (V_R(M0^2/2) > 0):")
    for psi_w in [0.20, 0.35, 0.50, 0.80, 1.20]:
        pd = -psi_w
        norm_e = 1.0 + erf(np.sqrt(psi_w))
        def vr_turn(M0):
            u = np.linspace(0.0, 0.5 * M0**2 + psi_w, 400)
            neR = np.exp(pd) * erfcx(np.sqrt(u)) / norm_e
            return float(np.trapezoid(neR, u) - M0 * np.sqrt(M0**2 + 2.0 * psi_w))
        M0_max = brentq(vr_turn, 0.01, 0.50, xtol=1e-6)
        print(f"  psi_w = {psi_w:4.2f}: M0_max = {M0_max:.4f} (free-electrode bulk thermal entrance required!)")
        assert 0.05 < M0_max < 0.15
    print(f"  [Module 4 PASSED in {time.time() - t0:.2f}s]\n")


# =============================================================================
# MODULE 5: Direct Nonlinear 1D-1V Vlasov-Poisson-CX Kinetic PDE Verification
# =============================================================================
def interp1d_cubic_uniform(f, shift, dx, bc_left=None, bc_right=0.0, axis=0):
    if axis == 1:
        return interp1d_cubic_uniform(f.T, shift, dx, bc_left=bc_left, bc_right=bc_right, axis=0).T
    N, M = f.shape
    idx_f = np.arange(N, dtype=np.float64)[:, None] - (shift[None, :] / dx)
    i0 = np.floor(idx_f).astype(np.int64)
    t = idx_f - i0
    w_m1 = -t * (t - 1.0) * (t - 2.0) / 6.0
    w_0  =  (t + 1.0) * (t - 1.0) * (t - 2.0) / 2.0
    w_p1 = -(t + 1.0) * t * (t - 2.0) / 2.0
    w_p2 =  (t + 1.0) * t * (t - 1.0) / 6.0
    cols = np.arange(M)[None, :]
    im1 = np.clip(i0 - 1, 0, N - 1)
    i0c = np.clip(i0,     0, N - 1)
    ip1 = np.clip(i0 + 1, 0, N - 1)
    ip2 = np.clip(i0 + 2, 0, N - 1)
    val = w_m1 * f[im1, cols] + w_0 * f[i0c, cols] + w_p1 * f[ip1, cols] + w_p2 * f[ip2, cols]
    left_mask = idx_f < 0.0
    right_mask = idx_f > (N - 1.0)
    if np.any(left_mask):
        if bc_left is None:
            val[left_mask] = 0.0
        elif np.ndim(bc_left) == 1:
            val = np.where(left_mask, bc_left[None, :], val)
        else:
            val[left_mask] = bc_left
    if np.any(right_mask):
        if np.ndim(bc_right) == 1:
            val = np.where(right_mask, bc_right[None, :], val)
        else:
            val[right_mask] = bc_right
    return np.maximum(val, 0.0)


def ne_monotone(phi):
    neg = phi <= 0.0
    ne = np.where(neg, np.exp(np.clip(phi, -50.0, 0.0)), 1.0 + 0.5 * np.log1p(2.0 * np.maximum(phi, 0.0)))
    dne = np.where(neg, np.exp(np.clip(phi, -50.0, 0.0)), 1.0 / (1.0 + 2.0 * np.maximum(phi, 0.0)))
    return ne, dne


def solve_poisson_monotone(ni, dx, phi_L, phi_R, phi_init, tol=1e-12):
    N = len(ni); phi = phi_init.copy(); phi[0] = phi_L; phi[-1] = phi_R
    inv_dx2 = 1.0 / (dx * dx)
    ab = np.zeros((3, N - 2)); ab[0, 1:] = inv_dx2; ab[2, :-1] = inv_dx2
    res = 1.0
    for _ in range(30):
        ne, dne = ne_monotone(phi)
        F = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * inv_dx2 - (ne[1:-1] - ni[1:-1])
        res = float(np.max(np.abs(F)))
        if res < tol:
            break
        ab[1, :] = -2.0 * inv_dx2 - dne[1:-1]
        delta = solve_banded((1, 1), ab, -F)
        ms = float(np.max(np.abs(delta)))
        phi[1:-1] += (min(1.0, 0.5 / ms) if ms > 0.5 else 1.0) * delta
    ne, _ = ne_monotone(phi)
    return phi, ne, res


def find_eq_monotone(L, Nx, v, dv, M0, tau, phi_E):
    x = np.linspace(0.0, L, Nx); dx = x[1] - x[0]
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
    phi[0] = 0.0; phi[-1] = phi_E
    ab = np.zeros((3, Nx - 2)); ab[0, 1:] = inv_dx2; ab[2, :-1] = inv_dx2
    res = 1.0
    for _ in range(120):
        f_eq = f_eq_phi(phi); ni = np.sum(f_eq, axis=1) * dv
        ni2 = np.sum(f_eq_phi(phi + 1e-5), axis=1) * dv
        dni = (ni2 - ni) / 1e-5
        ne, dne = ne_monotone(phi)
        F = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * inv_dx2 - (ne[1:-1] - ni[1:-1])
        res = float(np.max(np.abs(F)))
        if res < 1e-11:
            break
        ab[1, :] = -2.0 * inv_dx2 - (dne[1:-1] - dni[1:-1])
        d = solve_banded((1, 1), ab, -F)
        phi[1:-1] += min(1.0, 0.2 / max(np.max(np.abs(d)), 1e-12)) * d
    f_eq = f_eq_phi(phi)
    bc_left = np.where(v > 0.0, C_norm * np.exp(-0.5 * ((v - M0) / vti)**2), 0.0)
    return x, dx, phi, f_eq, bc_left, res


def run_adiab_case(label, L=16.0, M0=0.60, phi_E=2.0, tau=50.0, nu_cx=0.0, nu_perp=0.0,
                   Nx=140, Nv=150, t_end=250.0, dt=0.08, noise=1e-3, seed=42):
    rng = np.random.default_rng(seed)
    v = np.linspace(-2.6, 2.6, Nv); dv = v[1] - v[0]; vti = np.sqrt(1.0 / tau)
    x, dx, phi, f_eq, bc_left, resF = find_eq_monotone(L, Nx, v, dv, M0, tau, phi_E)
    f = np.maximum(f_eq * (1.0 + noise * rng.standard_normal((Nx, Nv))), 0.0)
    ni = np.sum(f, axis=1) * dv
    phi, _, _ = solve_poisson_monotone(ni, dx, 0.0, phi_E, phi)
    Phi_n = np.exp(-0.5 * (v / vti)**2); Phi_n /= (np.sum(Phi_n) * dv)
    abs_v = np.abs(v); pos = v > 0; neg = v < 0
    w_t = np.ones(Nx); w_t[0] = 0.5; w_t[-1] = 0.5
    nsteps = int(round(t_end / dt))
    phi_snaps, G_snaps, E_snaps = [], [], []
    Q_in = Q_out = E_cx = u1_sum = ft_sum = 0.0; n_late = 0; max_res = 0.0
    t0 = time.time(); dip0 = -min(0.0, float(phi.min()))
    for step in range(nsteps + 1):
        t = step * dt
        E = np.empty(Nx)
        E[1:-1] = -(phi[2:] - phi[:-2]) / (2.0 * dx)
        E[0] = -(phi[1] - phi[0]) / dx; E[-1] = -(phi[-1] - phi[-2]) / dx
        if t >= 0.5 * t_end and step % 4 == 0:
            phi_snaps.append(phi.copy())
            G_snaps.append(np.sum(f * v[None, :], axis=1) * dv)
            E_snaps.append(E.copy())
            Q_in += float(np.sum(0.5 * v[pos]**3 * f[0, pos]) * dv)
            Q_out += float(np.sum(0.5 * np.abs(v[neg])**3 * f[0, neg]) * dv)
            if nu_cx > 0.0:
                E_cx += float(np.sum(w_t[:, None] * nu_cx * abs_v[None, :] * (0.5 * v[None, :]**2 - 0.5 * vti**2) * f) * dv * dx)
            idx_c = int(np.argmin(phi))
            fd_c = f[idx_c]
            u1_sum += float(np.sum(v[pos] * fd_c[pos]) * dv / max(np.sum(fd_c[pos]) * dv, 1e-12))
            E_m = 0.5 * v[None, :]**2 + phi[:, None]; wx_c = phi < -0.02
            ft_sum += float(np.sum(f[wx_c] * (E_m[wx_c] < 0)) * dv * dx / max(np.sum(f[wx_c]) * dv * dx, 1e-12)) if np.any(wx_c) else 0.0
            n_late += 1
        if step == nsteps:
            break
        f = interp1d_cubic_uniform(f, 0.5 * dt * E, dv, bc_left=0.0, bc_right=0.0, axis=1)
        f = interp1d_cubic_uniform(f, dt * v, dx, bc_left=bc_left, bc_right=0.0, axis=0)
        if nu_cx > 0.0:
            decay = np.exp(-nu_cx * abs_v * dt)
            f = f * decay[None, :] + (np.sum(f * (1.0 - decay[None, :]), axis=1) * dv)[:, None] * Phi_n[None, :]
        if nu_perp > 0.0:
            f *= np.exp(-nu_perp * dt * (phi < 0.0).astype(float))[:, None]
        ni = np.sum(f, axis=1) * dv
        phi, _, r_p = solve_poisson_monotone(ni, dx, 0.0, phi_E, phi)
        max_res = max(max_res, r_p)
        E[1:-1] = -(phi[2:] - phi[:-2]) / (2.0 * dx)
        E[0] = -(phi[1] - phi[0]) / dx; E[-1] = -(phi[-1] - phi[-2]) / dx
        f = interp1d_cubic_uniform(f, 0.5 * dt * E, dv, bc_left=0.0, bc_right=0.0, axis=1)
    phi_snaps = np.array(phi_snaps); phi_bar = np.mean(phi_snaps, axis=0)
    dphi_rms = float(np.sqrt(np.mean((phi_snaps - phi_bar)**2)))
    E_arr = np.array(E_snaps); G_arr = np.array(G_snaps)
    P_wave = float(np.mean(np.sum(w_t[None, :] * G_arr * (E_arr - np.mean(E_arr, axis=0)), axis=1) * dx))
    idx_m = int(np.argmin(phi_bar)); dip_bar = -min(0.0, float(phi_bar[idx_m]))
    ft = ft_sum / n_late
    u1 = u1_sum / n_late
    ubal = float(np.sqrt(M0**2 + 2.0 * dip_bar))
    eta_pass = (u1**2 - M0**2) / (2.0 * dip_bar) if dip_bar > 0.02 else 0.0
    out = dict(dip0=dip0, dip_bar=dip_bar, f_trap=ft, u1=u1, ubal=ubal, eta_pass=eta_pass, dphi_rms=dphi_rms,
               P_wave=P_wave, Qin=Q_in / n_late, Qout=Q_out / n_late, Ecx=E_cx / n_late, max_res=max_res)
    print(f"  {label:32s}: dip={dip0:.3f}->{dip_bar:.3f}, ft={ft:.3f}, u1={u1:.3f}(bal={ubal:.3f}, eta={eta_pass:.2f}), "
          f"dphi={dphi_rms:.4f}, Pw={P_wave:+.5f}, res={max_res:.1e} ({time.time()-t0:.1f}s)")
    return out


def shoot_2species_eq(phi_dip, M0, tau, phi_E, Nx=64, Nvi=80):
    vi = np.linspace(-2.8, 2.8, Nvi); dvi = vi[1] - vi[0]; vti = np.sqrt(1.0 / tau)
    pos = vi > 0
    f0_pos = np.exp(-0.5 * ((vi[pos] - M0) / vti)**2)
    C_i = 0.5 / (np.sum(f0_pos) * dvi)
    norm_e = 1.0 + erf(np.sqrt(-phi_dip))

    def ni_scalar(p):
        E2 = vi**2 + 2.0 * p; v0 = np.sqrt(np.maximum(E2, 0.0))
        valid = (E2 > 0.0) & ((0.5 * E2 < phi_E) | (vi > 0.0))
        return float(np.sum(np.where(valid, C_i * np.exp(-0.5 * ((v0 - M0) / vti)**2), 0.0)) * dvi)

    def ne_left(p): return float(np.exp(p) * (1.0 + erf(np.sqrt(max(0.0, p - phi_dip)))) / norm_e)
    def ne_right(p): return float(np.exp(phi_dip) * erfcx(np.sqrt(max(0.0, p - phi_dip))) / norm_e)

    def ev_left(s, y): return y[0]
    ev_left.terminal = True; ev_left.direction = 1
    solL = solve_ivp(lambda s, y: [y[1], ne_left(y[0]) - ni_scalar(y[0])],
                     [0.0, 50.0], [phi_dip, 0.0], events=ev_left, rtol=1e-9, atol=1e-11, max_step=0.05)
    x_dip = float(solL.t_events[0][0])

    def ev_right(s, y): return y[0] - phi_E
    ev_right.terminal = True; ev_right.direction = 1
    solR = solve_ivp(lambda s, y: [y[1], ne_right(y[0]) - ni_scalar(y[0])],
                     [0.0, 50.0], [phi_dip, 0.0], events=ev_right, rtol=1e-9, atol=1e-11, max_step=0.05)
    L_tot = x_dip + float(solR.t_events[0][0])

    x = np.linspace(0.0, L_tot, Nx); dx = x[1] - x[0]
    phi = np.array([float(np.interp(x_dip - xi, solL.t, solL.y[0])) if xi <= x_dip
                    else float(np.interp(xi - x_dip, solR.t, solR.y[0])) for xi in x])
    phi[0] = 0.0; phi[-1] = phi_E
    idx_m = int(np.argmin(phi))
    E2 = vi[None, :]**2 + 2.0 * phi[:, None]; v0 = np.sqrt(np.maximum(E2, 0.0))
    valid = (E2 > 0.0) & ((0.5 * E2 < phi_E) | (vi[None, :] > 0.0))
    fi_eq = np.where(valid, C_i * np.exp(-0.5 * ((v0 - M0) / vti)**2), 0.0)
    bc_i = np.where(vi > 0.0, C_i * np.exp(-0.5 * ((vi - M0) / vti)**2), 0.0)
    return dict(x=x, dx=dx, L=L_tot, x_dip=x_dip, phi=phi, phi_dip=phi_dip, idx_m=idx_m,
                norm_e=norm_e, vi=vi, dvi=dvi, fi_eq=fi_eq, bc_i=bc_i)


def run_2sp_case(label, nu_cx=0.0, mi_me=100.0, Nx=64, Nvi=80, Nve=80, t_end=130.0, dt=0.015, seed=42):
    rng = np.random.default_rng(seed)
    eq = shoot_2species_eq(-0.35, 0.05, 50.0, 2.0, Nx=Nx, Nvi=Nvi)
    x, dx, phi, fi_eq, bc_i = eq["x"], eq["dx"], eq["phi"].copy(), eq["fi_eq"], eq["bc_i"]
    vi, dvi, idx_m, norm_e = eq["vi"], eq["dvi"], eq["idx_m"], eq["norm_e"]
    vti = np.sqrt(1.0 / 50.0); vte = np.sqrt(mi_me)
    ve = np.linspace(-5.5 * vte, 5.5 * vte, Nve); dve = ve[1] - ve[0]

    C_e = (2.0 / norm_e) / (np.sqrt(2.0 * np.pi) * vte)
    Ee = 0.5 * (ve[None, :] / vte)**2 - phi[:, None]
    x_idx = np.arange(Nx)[:, None]
    valid_e = (Ee > 0.0) & (
        ((x_idx <= idx_m) & ((Ee < 0.35) | (ve[None, :] > 0.0))) |
        ((x_idx > idx_m) & (Ee >= 0.35) & (ve[None, :] > 0.0))
    )
    fe_eq = np.where(valid_e, C_e * np.exp(-np.clip(Ee, 0, 500)), 0.0)
    bc_e = np.where(ve > 0.0, C_e * np.exp(-0.5 * (ve / vte)**2), 0.0)

    fi = np.maximum(fi_eq * (1.0 + 1e-3 * rng.standard_normal((Nx, Nvi))), 0.0)
    fe = fe_eq.copy()
    inv_dx2 = 1.0 / (dx * dx)
    ab = np.zeros((3, Nx - 2)); ab[0, 1:] = inv_dx2; ab[1, :] = -2.0 * inv_dx2; ab[2, :-1] = inv_dx2

    def solve_p(rhs):
        b = rhs[1:-1].copy(); b[-1] -= 2.0 * inv_dx2
        p = np.empty(Nx); p[0] = 0.0; p[-1] = 2.0
        p[1:-1] = solve_banded((1, 1), ab, b)
        return p

    phi = solve_p(np.sum(fe, axis=1) * dve - np.sum(fi, axis=1) * dvi)
    Phi_n = np.exp(-0.5 * (vi / vti)**2); Phi_n /= (np.sum(Phi_n) * dvi)
    abs_vi = np.abs(vi); pos_i = vi > 0; neg_i = vi < 0
    w_t = np.ones(Nx); w_t[0] = 0.5; w_t[-1] = 0.5
    nsteps = int(round(t_end / dt))
    sum_phi = np.zeros(Nx); sum_E = np.zeros(Nx); sum_Gi = np.zeros(Nx); sum_Ge = np.zeros(Nx)
    sum_GiE = sum_GeE = sum_dip = Q_in = Q_out = E_cx = 0.0
    dip_min, dip_max, n_acc = 99.0, 0.0, 0
    t0 = time.time()
    for step in range(nsteps + 1):
        t = step * dt
        E = np.empty(Nx)
        E[1:-1] = -(phi[2:] - phi[:-2]) / (2.0 * dx)
        E[0] = -(phi[1] - phi[0]) / dx; E[-1] = -(phi[-1] - phi[-2]) / dx
        if t >= 0.30 * t_end:
            Gi = np.sum(fi * vi[None, :], axis=1) * dvi
            Ge = np.sum(fe * ve[None, :], axis=1) * dve
            sum_phi += phi; sum_E += E; sum_Gi += Gi; sum_Ge += Ge
            sum_GiE += float(np.sum(w_t * Gi * E) * dx)
            sum_GeE += float(np.sum(w_t * Ge * E) * dx)
            d_now = -min(0.0, float(phi.min()))
            sum_dip += d_now; dip_min = min(dip_min, d_now); dip_max = max(dip_max, d_now)
            Q_in += float(np.sum(0.5 * vi[pos_i]**3 * fi[0, pos_i]) * dvi)
            Q_out += float(np.sum(0.5 * np.abs(vi[neg_i])**3 * fi[0, neg_i]) * dvi)
            if nu_cx > 0.0:
                E_cx += float(np.sum(w_t[:, None] * nu_cx * abs_vi[None, :] * (0.5 * vi[None, :]**2 - 0.5 * vti**2) * fi) * dvi * dx)
            n_acc += 1
        if step == nsteps:
            break
        fi = interp1d_cubic_uniform(fi,  0.5 * dt * E, dvi, bc_left=0.0, bc_right=0.0, axis=1)
        fe = interp1d_cubic_uniform(fe, -0.5 * dt * mi_me * E, dve, bc_left=0.0, bc_right=0.0, axis=1)
        fi = interp1d_cubic_uniform(fi, dt * vi, dx, bc_left=bc_i, bc_right=0.0, axis=0)
        fe = interp1d_cubic_uniform(fe, dt * ve, dx, bc_left=bc_e, bc_right=0.0, axis=0)
        if nu_cx > 0.0:
            decay = np.exp(-nu_cx * abs_vi * dt)
            dn_cx = np.sum(fi * (1.0 - decay[None, :]), axis=1) * dvi
            fi = fi * decay[None, :] + dn_cx[:, None] * Phi_n[None, :]
        phi = solve_p(np.sum(fe, axis=1) * dve - np.sum(fi, axis=1) * dvi)
        E[1:-1] = -(phi[2:] - phi[:-2]) / (2.0 * dx)
        E[0] = -(phi[1] - phi[0]) / dx; E[-1] = -(phi[-1] - phi[-2]) / dx
        fi = interp1d_cubic_uniform(fi,  0.5 * dt * E, dvi, bc_left=0.0, bc_right=0.0, axis=1)
        fe = interp1d_cubic_uniform(fe, -0.5 * dt * mi_me * E, dve, bc_left=0.0, bc_right=0.0, axis=1)

    E_bar = sum_E / n_acc; phi_bar = sum_phi / n_acc
    Pwi = sum_GiE / n_acc - float(np.sum(w_t * (sum_Gi / n_acc) * E_bar) * dx)
    Pwe = sum_GeE / n_acc - float(np.sum(w_t * (sum_Ge / n_acc) * E_bar) * dx)
    out = dict(dip_mean=sum_dip / n_acc, dip_min=dip_min, dip_max=dip_max,
               dip_bar=-min(0.0, float(phi_bar.min())), Pwi=Pwi, Pwe=Pwe,
               Qin=Q_in / n_acc, Qout=Q_out / n_acc, Ecx=E_cx / n_acc)
    print(f"  {label:20s} ({time.time()-t0:4.1f}s): <dip>={out['dip_mean']:.3f} [{dip_min:.3f},{dip_max:.3f}], "
          f"dip(bar)={out['dip_bar']:.3f}, Pwi={Pwi:+.5f}, Pwe={Pwe:+.5f}, Qin={out['Qin']:.4f}, Qout={out['Qout']:.4f}, Ecx={out['Ecx']:.4f}")
    return out


def run_module_5():
    t0 = time.time()
    print("=" * 88)
    print("MODULE 5: Direct Nonlinear 1D-1V Vlasov-Poisson-CX Kinetic PDE Verification")
    print("=" * 88)

    print("[5A] Strictly Monotone Adiabatic-Electron Suite (unique Poisson solution, max_res <= 1e-12):")
    v1 = run_adiab_case("V1 Control (phiE=-0.5, nuCX=0)",   phi_E=-0.5, nu_cx=0.0,   nu_perp=0.0,   t_end=180.0)
    v2 = run_adiab_case("V2 Reflect (phiE=+2.0, nuCX=0)",   phi_E=+2.0, nu_cx=0.0,   nu_perp=0.0,   t_end=240.0)
    v3 = run_adiab_case("V3 Reflect+CX (nuCX=.005, 1D)",    phi_E=+2.0, nu_cx=0.005, nu_perp=0.0,   t_end=240.0)
    v4a = run_adiab_case("V4a +2D pump (nuPerp=0.004)",     phi_E=+2.0, nu_cx=0.005, nu_perp=0.004, t_end=240.0)
    v4b = run_adiab_case("V4b +2D pump (nuPerp=0.008)",     phi_E=+2.0, nu_cx=0.005, nu_perp=0.008, t_end=240.0)
    v4c = run_adiab_case("V4c +2D pump (nuPerp=0.015)",     phi_E=+2.0, nu_cx=0.005, nu_perp=0.015, t_end=240.0)
    v4d = run_adiab_case("V4d +2D pump (nuPerp=0.025)",     phi_E=+2.0, nu_cx=0.005, nu_perp=0.025, t_end=240.0)

    # Quantitative assertions for 5A:
    for r in [v1, v2, v3, v4a, v4b, v4c, v4d]:
        assert r["max_res"] < 1e-11
    assert v1["dip_bar"] > 0.75 and v1["dphi_rms"] < 1e-3 and abs(v1["P_wave"]) < 1e-5
    assert v2["dip_bar"] > 0.70 and v2["f_trap"] < 0.02 and abs(v2["P_wave"]) < 1e-4
    assert v3["dip_bar"] < 0.01  # Complete 1D adiabatic collapse despite active waves!
    assert v3["dip_bar"] < v4a["dip_bar"] < v4b["dip_bar"] < v4c["dip_bar"] < v4d["dip_bar"]
    assert v4b["eta_pass"] < 0.75 and v4c["eta_pass"] < 0.78 and v4d["eta_pass"] < 0.65  # Strong time-averaged IEF slowing vs ballistic (eta~1)!

    print("\n[5B] Full 2-Species Kinetic-Electron + Kinetic-Ion Suite (mi/me=100, exact shooting eq, nuPerp=0):")
    k1 = run_2sp_case("K1 2Sp nuCX=0.000", nu_cx=0.000, t_end=130.0, dt=0.015)
    k2 = run_2sp_case("K2 2Sp nuCX=0.006", nu_cx=0.006, t_end=130.0, dt=0.015)
    k3 = run_2sp_case("K3 2Sp nuCX=0.050", nu_cx=0.050, t_end=130.0, dt=0.015)
    k4 = run_2sp_case("K4 2Sp nuCX=0.250", nu_cx=0.250, t_end=130.0, dt=0.015)

    # Quantitative assertions for 5B:
    for r in [k1, k2, k3, k4]:
        assert r["Pwi"] > 0.008 and r["Pwe"] > 0.004  # Positive electron-to-ion wave power!
        assert r["dip_mean"] > 0.14 and r["dip_bar"] > 0.04  # Breathing well persists at nuPerp=0!
        # Global mechanical-energy conservation: Q_in + P_wave_i ~ Q_out + E_cx (within 25% finite-window/grid)
        lhs = r["Qin"] + r["Pwi"]
        rhs = r["Qout"] + r["Ecx"]
        assert abs(lhs - rhs) / max(lhs, rhs) < 0.25
    assert k4["dip_max"] < k1["dip_max"] and k4["Pwi"] > k1["Pwi"]  # High CX shallows breathing peak & boosts electron power draw!
    print(f"  [Module 5 PASSED in {time.time() - t0:.2f}s]\n")


if __name__ == "__main__":
    t_all = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    print("=" * 88)
    print(f"ALL 5 VERIFICATION MODULES PASSED! Total runtime: {time.time() - t_all:.1f}s")
    print("=" * 88)
