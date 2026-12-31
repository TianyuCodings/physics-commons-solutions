#!/usr/bin/env python3
"""
Verification script for PC-004797 (PC-4797):
Physical origin of the compact TeV halos around middle-aged pulsars.

Revision addressing all reviewer points on Physics Commons issue #11798:
  Round 1 (preserved):
    1. Holds observed gamma-ray flux fixed to the published B_ref = 3.0 uG
       reference models (HAWC 2024 / Di Mauro et al. 2019; LHAASO 2021),
       explicitly refitting BOTH halo diffusivity D_halo(B) (preserving angular
       containment) AND efficiency eta_halo(B) (preserving observed flux) at
       B = 1.0, 1.5, and 3.0 uG, and cross-checking with full Blumenthal-Gould
       (1970) band-integrated gamma-ray fluxes.
    2. Explicitly reconciles the flux-fixed old-input check (120%, 94%, 320%;
       S_min = 1.46, none, 8.38 at 1.5 uG), corrects the reversed B-field trend
       (lower B slightly relaxes, rather than tightens, the flux-fixed isotropic
       causal bound), and removes 3 uG / low-B diffusivity-cooling mixing across
       Sections 3, 4, 5, and 6.
    3. Uses exact verified inputs from LHAASO 2021 (arXiv:2106.09396: eta =
       20-40%, 40% two-zone, D = 8.9e27 cm^2/s at 160 TeV, theta_d = 0.91 deg,
       alpha_e = 1.5, E_c = 150 TeV) and HAWC 2024 (ApJ 974, 246: alpha_e =
       0.95 / 1.06, tau_0 = 12 kyr, D_100 = 4.97e27 / 6.82e27 cm^2/s, eta =
       6.6% / 5.1%), as well as exact Tibet ASg 2026 (D_100 = 1.26e28 cm^2/s),
       H.E.S.S. 2023 (fitted at B = 1.0 uG), eROSITA 2024 (B <= 1.4 uG),
       Manconi et al. 2024 (B < 2.0 uG), and VERITAS+XMM 2025 (B <= 1.0 uG).
  Round 2 (cascade-consistent relic bounds & morphology):
    4. Drops the non-conservative local-NLD relic no-go (D(1 TeV) >= 7.6e29) and
       the matching unphysical delta = -1 morphology class (M3b), which dropped
       incoming cascade flux from k' < k and contradicted the conservative
       k-space cascade PDE (3.14e27 cm^2/s, delta = +1/3). Replaces both local
       relic bounds with exact, cascade-consistent theorems for the full
       conservative PDE d_t W + d_{ln k}(c_K v_A k W^{3/2}) = -c_NLLD k v_ti W^2:
       - Theorem B1 (Cascade+NLLD): universal closed-form similarity ceiling
         W(k,t) <= g(s)/(c_NLLD v_ti k t) where 9*g*(g-1)^2 = s (g >= 1, exact
         C_inf = 9^{-1/3} = 3^{-2/3} = 0.480750), valid for all W_0 and all
         L_max <= inf (verified against DOP853 ODE to <1e-11, PDE residual
         1.3e-10, and extreme flat W_0 = 100, 10^4 coupled PDE solves);
       - Theorem B2 (Pure Conservative Cascade, zero NLLD/FG): exact Lax-Oleinik
         rarefaction ceiling W(k,t) <= k^{-2/3}(k_min^{-2/3} - k^{-2/3})^2/(c_K v_A t)^2
         for turbulence supported on k >= k_min = 1/r_max (giving delta_* > +1/3
         everywhere, reconciling SNR L_max = 3.5 pc, and yielding an exact
         W_0-independent lower bound on L_max / resonant E_max).
       Verifies both theorems against exact PDE residuals, 2nd-order MC-MUSCL-RK2
       monotone O(1/N_xi) grid convergence (N_xi = 400, 800, 1600 + Richardson
       extrapolation for U_0 = 1 and 100), and every PDE run in Section 5C, and
       updates Section 6 morphology classes to causal Juttner cascade-consistent
       ceilings (no delta = -1, zero superluminal artifacts).

Uses ONLY Python stdlib, numpy, and scipy; no network access.
"""
import time
import numpy as np
from scipy import integrate, special, optimize

t0_wall = time.time()

# ======================================================================
# Fundamental Physical Constants (CGS)
# ======================================================================
C_LIGHT = 2.99792458e10       # cm s^-1
E_CHARGE = 4.80320425e-10     # statC
M_P = 1.67262192369e-24       # g
K_B = 1.380649e-16            # erg K^-1
KB_EV = 8.617333262e-5        # eV K^-1
M_E_C2_EV = 0.51099895e6      # eV
EV_TO_ERG = 1.602176634e-12   # erg eV^-1
TEV_TO_ERG = 1.602176634      # erg TeV^-1
SIGMA_T = 6.6524587321e-25    # cm^2
PC_TO_CM = 3.0856775815e18    # cm pc^-1
YR_TO_S = 3.15576e7           # s yr^-1
KYR_TO_S = 3.15576e10         # s kyr^-1

# Galactic Kolmogorov CR benchmark (Yuan et al. 2017; Genolini et al. 2019):
# D_ISM(E) = 3.86e28 * (E / 1 GeV)^(1/3) cm^2 s^-1 -> 1.79e30 at 100 TeV
D_ISM_100 = 1.79e30           # cm^2 s^-1 at 100 TeV
c_NLLD = np.sqrt(np.pi / 8.0) # Kulsrud (2005); Evoli et al. (2018)
c_K_PZ = 0.052                # Ptuskin & Zirakashvili (2003) A&A 403, 1

# Standard local ISRF (Delahaye et al. 2010; Abeysekara et al. 2017)
ISRF_STD = [
    ("CMB", 2.725, 0.26),
    ("FIR", 20.0,  0.30),
    ("NIR", 5000.0, 0.30),
]

# Gauss-Legendre quadrature nodes for Blumenthal & Gould (1970) KN kernels
# and generalized Juttner aperture capture integrals
_QG, _WQ_RAW = np.polynomial.legendre.leggauss(48)
_Q = 0.5 * (_QG + 1.0)
_WQ = 0.5 * _WQ_RAW
_QG32, _WQ32_RAW = np.polynomial.legendre.leggauss(32)
_T32 = 0.5 * (_QG32 + 1.0)
_WT32 = 0.5 * _WQ32_RAW
_XG, _WX_RAW = np.polynomial.legendre.leggauss(48)
_X = 20.0 * (_XG + 1.0)
_WX = 20.0 * _WX_RAW
_PLANCK_W = (_X**3 / np.expm1(_X)) * _WX / (np.pi**4 / 15.0)


def r_g_cm(E_TeV, B_uG):
    return (E_TeV * TEV_TO_ERG) / (E_CHARGE * B_uG * 1e-6)


def r_g_pc(E_TeV, B_uG):
    return r_g_cm(E_TeV, B_uG) / PC_TO_CM


def D_Bohm(E_TeV, B_uG):
    return (1.0 / 3.0) * C_LIGHT * r_g_cm(E_TeV, B_uG)


def D_ISM(E_TeV):
    return D_ISM_100 * (E_TeV / 100.0)**(1.0 / 3.0)


def f_kn_graybody(gamma, T_K):
    """Klein-Nishina energy-loss suppression factor for a Planck field at temperature T_K."""
    pref = 4.0 * gamma * (KB_EV * T_K / M_E_C2_EV)
    Gmat = pref * _X[:, None] * _Q[None, :]
    q_row = _Q[None, :]
    kernel = (2.0 * q_row * np.log(q_row)
              + (1.0 + 2.0 * q_row) * (1.0 - q_row)
              + 0.5 * (Gmat**2) * (1.0 - q_row) / (1.0 + Gmat))
    S_mono = 9.0 * np.sum(_WQ[None, :] * (q_row / (1.0 + Gmat)**3) * kernel, axis=1)
    return float(np.sum(_PLANCK_W * S_mono))


def b_cooling_TeV_per_s(E_TeV, B_uG=1.5, isrf=ISRF_STD):
    gamma = (E_TeV * 1e12) / M_E_C2_EV
    u_eff = (B_uG * 1e-6)**2 / (8.0 * np.pi) / EV_TO_ERG
    for _, T_K, u_eV in isrf:
        u_eff += u_eV * f_kn_graybody(gamma, T_K)
    return (4.0 / 3.0) * SIGMA_T * C_LIGHT * (gamma**2) * (u_eff * EV_TO_ERG) / TEV_TO_ERG


def tc_s(E_TeV, B_uG):
    return E_TeV / b_cooling_TeV_per_s(E_TeV, B_uG=B_uG)


def build_cooling_table(B_uG=1.5, E_min=0.03, E_max=1e4, n_pts=240):
    E_grid = np.geomspace(E_min, E_max, n_pts)
    b_grid = np.array([b_cooling_TeV_per_s(E, B_uG=B_uG) for E in E_grid])
    dlnE = np.diff(np.log(E_grid))
    y = E_grid / b_grid
    t_from_top = np.zeros(n_pts)
    t_from_top[:-1] = np.cumsum((0.5 * (y[:-1] + y[1:]) * dlnE)[::-1])[::-1]
    return E_grid, b_grid, t_from_top


def dN_dt_dEgamma_BG70(E_e_TeV, E_g_TeV, isrf=ISRF_STD):
    """Blumenthal & Gould (1970, Eq. 2.48) differential IC emissivity [s^-1 TeV^-1]."""
    if E_g_TeV >= E_e_TeV:
        return 0.0
    gamma = (E_e_TeV * 1e12) / M_E_C2_EV
    E1 = E_g_TeV / E_e_TeV
    rate = 0.0
    for _, T_K, u_eV in isrf:
        kT = KB_EV * T_K
        eps_min = (M_E_C2_EV / (4.0 * gamma)) * (E1 / (1.0 - E1))
        x_min = eps_min / kT
        if x_min > 40.0:
            continue
        x_hi = min(max(x_min + 25.0, 35.0), 80.0)
        x = 0.5 * (x_hi - x_min) * _QG + 0.5 * (x_hi + x_min)
        wx = (x_hi - x_min) * _WQ
        eps = x * kT
        Gamma = 4.0 * eps * gamma / M_E_C2_EV
        q = E1 / (Gamma * (1.0 - E1))
        valid = (q > 1e-12) & (q <= 1.0)
        if not np.any(valid):
            continue
        xv, wv, Gv, qv = x[valid], wx[valid], Gamma[valid], q[valid]
        G_ker = (2.0 * qv * np.log(qv)
                 + (1.0 + 2.0 * qv) * (1.0 - qv)
                 + 0.5 * ((Gv * qv)**2) * (1.0 - qv) / (1.0 + Gv * qv))
        ph_fac = (u_eV / (kT**2)) * (15.0 / np.pi**4) * (xv / np.expm1(xv)) * wv
        rate += np.sum(ph_fac * G_ker)
    return (3.0 * SIGMA_T * C_LIGHT / (4.0 * gamma**2)) * rate * 1e12


# ======================================================================
# SECTION 1: Klein-Nishina Cooling Times & BG70 Sum Rule Verification
# ======================================================================
print("=" * 78)
print("SECTION 1: Klein-Nishina Cooling & BG70 IC Emissivity Sum-Rule Verification")
print("=" * 78)

S_thomson = f_kn_graybody(10.0, 2.725)
assert abs(S_thomson - 1.0) < 1e-5, f"Thomson limit failed: {S_thomson}"
print(f"Thomson limit check S_KN(gamma=10, CMB) = {S_thomson:.8f}")
gam100 = 100e12 / M_E_C2_EV
gam160 = 160e12 / M_E_C2_EV
print(f"S_KN(100 TeV): CMB={f_kn_graybody(gam100, 2.725):.4f}, FIR(20K)={f_kn_graybody(gam100, 20.0):.4f}, NIR(5000K)={f_kn_graybody(gam100, 5000.0):.6f}")
print(f"S_KN(160 TeV): CMB={f_kn_graybody(gam160, 2.725):.4f}, FIR(20K)={f_kn_graybody(gam160, 20.0):.4f}, NIR(5000K)={f_kn_graybody(gam160, 5000.0):.6f}")
print(f"u_B: 1.0 uG -> {(1.0e-6)**2/(8*np.pi)/EV_TO_ERG:.4f}, 1.5 uG -> {(1.5e-6)**2/(8*np.pi)/EV_TO_ERG:.4f}, 3.0 uG -> {(3.0e-6)**2/(8*np.pi)/EV_TO_ERG:.4f} eV/cm^3")

cooling_tables = {}
tc_100 = {}
tc_160 = {}
for B_uG in [1.0, 1.5, 3.0]:
    Et, bt, tt = build_cooling_table(B_uG=B_uG)
    cooling_tables[B_uG] = (Et, bt, tt)
    tc_vals = [E / np.interp(E, Et, bt) / KYR_TO_S for E in [1.0, 10.0, 20.0, 100.0, 160.0]]
    tc_100[B_uG] = tc_vals[3]
    tc_160[B_uG] = tc_vals[4]
    print(f"  B={B_uG:.1f} uG: t_c(1, 10, 20, 100, 160 TeV) = [{tc_vals[0]:.2f}, {tc_vals[1]:.2f}, {tc_vals[2]:.2f}, {tc_vals[3]:.2f}, {tc_vals[4]:.2f}] kyr")

assert abs(tc_100[1.5] - 19.64) < 0.05
assert tc_100[1.5] / tc_100[3.0] > 2.0
assert tc_160[1.0] / tc_160[3.0] > 3.0

for E_chk in [1.0, 20.0, 100.0]:
    b_ic_ref = b_cooling_TeV_per_s(E_chk, B_uG=0.0)
    eg_g = np.geomspace(1e-6 * E_chk, 0.999 * E_chk, 160)
    b_ic_sum = np.trapezoid(eg_g * np.array([dN_dt_dEgamma_BG70(E_chk, eg) for eg in eg_g]), eg_g)
    ratio = b_ic_sum / b_ic_ref
    assert abs(ratio - 1.0) < 0.002, f"BG70 sum rule mismatch at {E_chk} TeV: {ratio}"
    print(f"  BG70 sum rule E_e={E_chk:5.1f} TeV: ratio = {ratio:.6f}")


# ======================================================================
# SECTION 2: Flux-Fixed Isotropic Causal Transport Bounds
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 2: Flux-Fixed Isotropic Causal Transport Bounds (Juttner & Random-Flight)")
print("=" * 78)


def aperture_capture_juttner(r_ap_cm, t_s, D_bar):
    """Cylindrical sky-projected capture fraction for generalized Juttner propagator.

    Uses smooth singularity-removing mappings u = u_ap * t^2 on [0, u_ap] and
    u = u_ap + (v_s * sinh(w))^2 on [u_ap, inf) with Gauss-Legendre quadrature
    (self-converged to <4e-9 and cross-checked against scipy.integrate.quad below).
    """
    ct = C_LIGHT * t_s
    x_ap = r_ap_cm / ct
    if x_ap >= 1.0:
        return 1.0
    kappa = (C_LIGHT**2 * t_s) / (2.0 * D_bar)
    if kappa > 1e6:
        return 1.0 - np.exp(-r_ap_cm**2 / (4.0 * D_bar * t_s))
    k1e = special.k1e(kappa)
    om = np.sqrt(1.0 - x_ap**2)
    s_ap = (x_ap**2) / (om * (1.0 + om))
    u_ap = kappa * s_ap
    if u_ap > 40.0:
        u1 = 40.0 * (_T32**2)
        s1 = u1 / kappa
        return min(1.0, float(np.sum(_WT32 * (80.0 * _T32) * np.sqrt(s1 * (s1 + 2.0)) * np.exp(-u1)) / k1e))
    # Interior sphere r <= r_ap: u = u_ap * t^2 removes sqrt(u) singularity at u = 0
    u1 = u_ap * (_T32**2)
    s1 = u1 / kappa
    i1 = np.sum(_WT32 * (2.0 * u_ap * _T32) * np.sqrt(s1 * (s1 + 2.0)) * np.exp(-u1)) / k1e
    # Exterior shell r > r_ap projected onto cylinder b < r_ap: u = u_ap + (v_s * sinh(w))^2
    # removes sqrt(u - u_ap) singularity and resolves both O(sqrt(u_ap)) boundary layer & tail
    v_s = min(1.0, max(np.sqrt(u_ap), 1e-8))
    w_max = np.arcsinh(7.0 / v_s)
    w = w_max * _Q
    ww = w_max * _WQ
    v = v_s * np.sinh(w)
    dv = v_s * np.cosh(w)
    u2 = u_ap + v**2
    s2 = u2 / kappa
    x2 = np.sqrt(s2 * (s2 + 2.0)) / (1.0 + s2)
    rat = np.minimum(1.0, x_ap / x2)
    fac = (rat**2) / (1.0 + np.sqrt(1.0 - rat**2))
    i2 = np.sum(ww * dv * (2.0 * v) * np.sqrt(s2 * (s2 + 2.0)) * np.exp(-u2) * fac) / k1e
    return float(i1 + i2)


# Verify Juttner normalization, Gauss-Legendre vs quad agreement, and exact ballistic limit
for D_t in [2.18e27, 4.97e27, 2.0e30]:
    t_t = 10.0 * KYR_TO_S
    kap = (C_LIGHT**2 * t_t) / (2.0 * D_t)
    k1e = special.k1e(kap)
    nrm, _ = integrate.quad(lambda u: (1.0 / k1e) * np.sqrt((u / kap) * (u / kap + 2.0)) * np.exp(-u), 0.0, 60.0)
    assert abs(nrm - 1.0) < 1e-10
    # Cross-check vectorized Gauss-Legendre aperture_capture_juttner against adaptive quad
    r_chk = 24.0 * PC_TO_CM
    x_ap_c = r_chk / (C_LIGHT * t_t)
    if x_ap_c < 1.0 and kap <= 1e6:
        s_ap_c = (x_ap_c**2) / (np.sqrt(1.0 - x_ap_c**2) * (1.0 + np.sqrt(1.0 - x_ap_c**2)))
        u_ap_c = kap * s_ap_c
        def _pdf_c(u):
            s = u / kap
            return (1.0 / k1e) * np.sqrt(s * (s + 2.0)) * np.exp(-u)
        def _out_c(u):
            s = u / kap
            x = np.sqrt(s * (s + 2.0)) / (1.0 + s)
            return _pdf_c(u) * (1.0 - np.sqrt(max(0.0, 1.0 - (x_ap_c / x)**2)))
        q_ref = (integrate.quad(_pdf_c, 0.0, min(u_ap_c, 40.0), limit=100)[0]
                 + (0.0 if u_ap_c > 40.0 else integrate.quad(_out_c, u_ap_c, max(u_ap_c + 40.0, 50.0), limit=100)[0]))
        gl_val = aperture_capture_juttner(r_chk, t_t, D_t)
        assert abs(gl_val - q_ref) / max(q_ref, 1e-15) < 1e-7
print("Generalized Juttner normalization (<1e-10) & Gauss-Legendre vs quad (<1e-7) verified across kappa = 71 to 6.50e4.")

r_ap_gem = 250.0 * PC_TO_CM * np.deg2rad(5.5)
t_bg = np.geomspace(1e-3 * KYR_TO_S, 15.0 * KYR_TO_S, 160)
T_ball_num = np.trapezoid([aperture_capture_juttner(r_ap_gem, t, 1e33) for t in t_bg], t_bg)
T_ball_ana = (np.pi / 2.0) * r_ap_gem / C_LIGHT
assert abs(T_ball_num / T_ball_ana - 1.0) < 0.01
print(f"Ballistic aperture limit check: num={T_ball_num/YR_TO_S:.2f} yr vs exact (pi/2)r_ap/c={T_ball_ana/YR_TO_S:.2f} yr")


def random_flight_f_ap(D_val, r_ap_pc=24.0, t_c_kyr=19.64, n_p=30000, seed=101):
    rng = np.random.default_rng(seed)
    t_c = t_c_kyr * KYR_TO_S
    r_ap = r_ap_pc * PC_TO_CM
    nu = (C_LIGHT**2) / (3.0 * D_val)
    T_obs = rng.exponential(scale=t_c, size=n_p)
    if nu * t_c > 300.0:
        b2 = rng.exponential(scale=4.0 * D_val * T_obs)
        return float(np.mean(b2 < r_ap**2))
    pos = np.zeros((n_p, 3))
    t_cur = np.zeros(n_p)
    active = np.ones(n_p, dtype=bool)
    while np.any(active):
        idx = np.where(active)[0]
        v = rng.normal(size=(len(idx), 3))
        v /= np.linalg.norm(v, axis=-1, keepdims=True)
        dt_sc = rng.exponential(scale=1.0 / nu, size=len(idx))
        dt_rem = T_obs[idx] - t_cur[idx]
        step = np.minimum(dt_sc, dt_rem)
        pos[idx] += (C_LIGHT * step)[:, None] * v
        t_cur[idx] += step
        active[idx[dt_rem <= dt_sc]] = False
    return float(np.mean(np.sqrt(pos[:, 0]**2 + pos[:, 1]**2) < r_ap))


print("Microscopic 3D constant-speed random-flight vs Juttner cross-check (r_ap=24 pc, t_c=19.64 kyr):")
t_cg = np.geomspace(1e-4 * tc_100[1.5] * KYR_TO_S, 8.0 * tc_100[1.5] * KYR_TO_S, 90)
for D_chk in [2.18e27, 1.00e30, 1.79e30]:
    f_rf = random_flight_f_ap(D_chk, t_c_kyr=tc_100[1.5], n_p=30000)
    f_jt = float(np.trapezoid(
        [aperture_capture_juttner(24.0 * PC_TO_CM, t, D_chk)
         * np.exp(-t / (tc_100[1.5] * KYR_TO_S)) / (tc_100[1.5] * KYR_TO_S) for t in t_cg],
        t_cg))
    assert abs(f_rf / f_jt - 1.0) < 0.05
    print(f"  D={D_chk:.2e}: Random-Flight={f_rf:.5f}, Juttner={f_jt:.5f}, ratio={f_rf/f_jt:.4f}")


def aperture_integrals(B_uG, d_pc, th_deg, tau_kyr, D_at_Ee, E_e, alpha_e, E_cut, tau0):
    """Return (I_ap, I_tot) proportional to observed IC gamma-ray flux at E_e."""
    Et, bt, tt = cooling_tables[B_uG]
    t_E = np.interp(E_e, Et, tt)
    b_E = np.interp(E_e, Et, bt)
    dlnE = np.diff(np.log(Et))
    yD = Et * ((Et / E_e)**(1.0 / 3.0)) / bt
    I_D_top = np.zeros_like(Et)
    I_D_top[:-1] = np.cumsum((0.5 * (yD[:-1] + yD[1:]) * dlnE)[::-1])[::-1]
    I_D_E = np.interp(E_e, Et, I_D_top)

    dt_max = min(t_E, tau_kyr * KYR_TO_S)
    dt_g = np.geomspace(1e-4 * KYR_TO_S, dt_max * 0.999, 90)
    r_ap = d_pc * PC_TO_CM * np.deg2rad(th_deg)
    w_arr = np.zeros_like(dt_g)
    f_arr = np.zeros_like(dt_g)
    for i, dt in enumerate(dt_g):
        E0 = np.interp(t_E - dt, tt[::-1], Et[::-1])
        b0 = np.interp(E0, Et, bt)
        I_D_0 = np.interp(E0, Et, I_D_top)
        Du = (I_D_E - I_D_0) / dt
        t_inj = tau_kyr - dt / KYR_TO_S
        L_rat = ((1.0 + tau_kyr / tau0) / (1.0 + t_inj / tau0))**2
        w_arr[i] = L_rat * (E0 / E_e)**(-alpha_e) * np.exp(-(E0 - E_e) / E_cut) * (b0 / b_E)
        f_arr[i] = aperture_capture_juttner(r_ap, dt, D_at_Ee * Du)
    return float(np.trapezoid(w_arr * f_arr, dt_g)), float(np.trapezoid(w_arr, dt_g))


def flux_fixed_bound(d_pc, th_deg, tau_kyr, E_e, D_ref_30, eta_ref_30, alpha_e, E_cut, tau0, B_list=(3.0, 1.5, 1.0)):
    """
    Hold observed gamma-ray flux fixed to the B_ref = 3.0 uG reference fit.
    At each B, refit D_halo(B) (preserving aperture containment fraction f_ap)
    and eta_halo(B) (preserving observed aperture flux), then compute flux-fixed
    eta(D_ISM, B) and S_min(B) = D_ISM / D_max(B).
    """
    D_ism_E = D_ISM(E_e)
    I_ap_30, I_tot_30 = aperture_integrals(3.0, d_pc, th_deg, tau_kyr, D_ref_30, E_e, alpha_e, E_cut, tau0)
    f_ap_30 = I_ap_30 / I_tot_30
    res = {}
    for B in B_list:
        if B == 3.0:
            D_fit = D_ref_30
            I_ap_fit = I_ap_30
        else:
            def f_obj(lgD):
                ia, it = aperture_integrals(B, d_pc, th_deg, tau_kyr, 10.0**lgD, E_e, alpha_e, E_cut, tau0)
                return ia / it - f_ap_30
            D_fit = 10.0**optimize.brentq(f_obj, np.log10(1e26), np.log10(D_ref_30 * 2.0))
            I_ap_fit, _ = aperture_integrals(B, d_pc, th_deg, tau_kyr, D_fit, E_e, alpha_e, E_cut, tau0)
        eta_fit = eta_ref_30 * (I_ap_30 / I_ap_fit)
        I_unref, _ = aperture_integrals(B, d_pc, th_deg, tau_kyr, D_ref_30, E_e, alpha_e, E_cut, tau0)
        overpred = I_unref / I_ap_30
        I_ism, _ = aperture_integrals(B, d_pc, th_deg, tau_kyr, D_ism_E, E_e, alpha_e, E_cut, tau0)
        amp_ism = I_ap_fit / I_ism
        eta_ism = eta_ref_30 * (I_ap_30 / I_ism)
        if eta_ism > 1.0:
            lgD_max = optimize.brentq(
                lambda x: eta_ref_30 * I_ap_30 / aperture_integrals(B, d_pc, th_deg, tau_kyr, 10.0**x, E_e, alpha_e, E_cut, tau0)[0] - 1.0,
                np.log10(D_fit), np.log10(D_ism_E))
            D_max = 10.0**lgD_max
            S_min = D_ism_E / D_max
        else:
            D_max = None
            S_min = None
        res[B] = dict(D_halo=D_fit, eta_halo=eta_fit, overpred=overpred, amp=amp_ism,
                      eta_ism=eta_ism, D_max=D_max, S_min=S_min, f_ap_ref=f_ap_30)
    return res


# 2A. Reviewer reconciliation (old inputs, flux held fixed to B_ref = 3.0 uG)
print("\n2A. Reviewer reconciliation (previous inputs, flux fixed to B_ref = 3.0 uG, B = 1.5 uG):")
for lbl, args, exp_eta, exp_smin in [
    ("Geminga (old: a=1.8, tau0=10, D=4.5e27)", (250.0, 5.5,  342.0, 100.0, 4.5e27, 0.066, 1.8, 100.0, 10.0), 1.204, 1.46),
    ("Monogem (old: a=1.8, tau0=10, D=4.5e27)", (288.0, 4.8,  111.0, 100.0, 4.5e27, 0.051, 1.8, 100.0, 10.0), 0.941, None),
    ("J0621   (old: th=0.40, 100TeV, eta=10%)", (1600.0, 0.40, 207.8, 100.0, 4.5e27, 0.100, 1.8, 100.0, 10.0), 3.200, 8.38),
]:
    r = flux_fixed_bound(*args, B_list=(3.0, 1.5))[1.5]
    assert abs(r["eta_ism"] - exp_eta) < 0.01
    if exp_smin is None:
        assert r["S_min"] is None
    else:
        assert abs(r["S_min"] - exp_smin) < 0.05
    s_str = "none" if r["S_min"] is None else f"{r['S_min']:.2f}"
    print(f"  {lbl:42s}: unref_flux={r['overpred']:.2f}x | flux-fixed eta(D_ISM)={100*r['eta_ism']:5.1f}%, S_min={s_str}")

# 2B. Corrected flux-fixed bounds with exact HAWC 2024 & LHAASO 2021 inputs (B_ref = 3.0 uG)
print("\n2B. Corrected flux-fixed isotropic causal bounds (exact HAWC 2024 & LHAASO 2021 inputs; B_ref = 3.0 uG):")
# Primary benchmark set:
# - Geminga: HAWC 2024 Table 1 (alpha_e=0.95, tau0=12 kyr, E_c=100 TeV, D_0=1.07e26 -> D_100=4.97e27, eta=6.6%, th_d=5.5 deg)
# - Monogem: HAWC 2024 Table 1 (alpha_e=1.06, tau0=12 kyr, E_c=100 TeV, D_0=1.47e26 -> D_100=6.82e27, eta=5.1%, th_d=4.8 deg)
# - J0621+3755: LHAASO 2021 (E_e=160 TeV, D_160=8.9e27, th_d=0.91 deg, alpha_e=1.5, E_c=150 TeV, tau0=10 kyr, eta=40% two-zone & 20% lower bound)
corrected_specs = [
    ("Geminga (HAWC24 Tab1: a=0.95, tau0=12)",   250.0, 5.5,  342.0, 100.0, 4.97e27, 0.066, 0.95, 100.0, 12.0),
    ("Monogem (HAWC24 Tab1: a=1.06, tau0=12)",   288.0, 4.8,  110.0, 100.0, 6.82e27, 0.051, 1.06, 100.0, 12.0),
    ("J0621 (LHAASO21 2z: 160TeV, th=0.91, 40%)", 1600.0, 0.91, 207.8, 160.0, 8.90e27, 0.400, 1.50, 150.0, 10.0),
    ("J0621 (LHAASO21 low: 160TeV, th=0.91, 20%)", 1600.0, 0.91, 207.8, 160.0, 8.90e27, 0.200, 1.50, 150.0, 10.0),
]

refit_results = {}
for name, d_pc, th_deg, tau_kyr, E_e, D_ref, eta_ref, alpha_e, E_cut, tau0 in corrected_specs:
    res = flux_fixed_bound(d_pc, th_deg, tau_kyr, E_e, D_ref, eta_ref, alpha_e, E_cut, tau0)
    refit_results[name] = res
    print(f"  {name} [E_e={E_e:.0f} TeV, D_ISM={D_ISM(E_e):.2e}, f_ap(3uG)={res[3.0]['f_ap_ref']:.4f}]:")
    for B in [3.0, 1.5, 1.0]:
        r = res[B]
        s_str = "none" if r["S_min"] is None else f"{r['S_min']:5.2f} (D_max={r['D_max']:.2e})"
        print(f"    B={B:.1f} uG: D_halo={r['D_halo']:.2e}, eta_halo={100*r['eta_halo']:4.1f}% (unref={r['overpred']:.2f}x) | "
              f"amp={r['amp']:5.2f}x, eta(D_ISM)={100*r['eta_ism']:5.1f}%, S_min={s_str}")
    # Assert key corrected physical behavior: lowering B RELAXES (not tightens) flux-fixed eta(D_ISM) and S_min!
    assert res[3.0]["eta_ism"] > res[1.5]["eta_ism"] > res[1.0]["eta_ism"] > 1.0
    assert res[3.0]["S_min"] > res[1.5]["S_min"] > res[1.0]["S_min"] > 1.0
    # Refitted halo diffusivity and efficiency both drop at lower B
    assert res[3.0]["D_halo"] > res[1.5]["D_halo"] > res[1.0]["D_halo"]
    assert res[3.0]["eta_halo"] > res[1.5]["eta_halo"] > res[1.0]["eta_halo"]

# Extract refitted Geminga values for consistent use across Sections 3-6
GEM_RES = refit_results["Geminga (HAWC24 Tab1: a=0.95, tau0=12)"]
D_GEM_30, ETA_GEM_30 = GEM_RES[3.0]["D_halo"], GEM_RES[3.0]["eta_halo"]
D_GEM_15, ETA_GEM_15 = GEM_RES[1.5]["D_halo"], GEM_RES[1.5]["eta_halo"]
D_GEM_10, ETA_GEM_10 = GEM_RES[1.0]["D_halo"], GEM_RES[1.0]["eta_halo"]

# LHAASO 2021 two-zone (R0 = 50 pc) vs one-zone verification at 160 TeV, B = 3.0 uG
r_ap_j = 1600.0 * PC_TO_CM * np.deg2rad(0.91)
R0_j = 50.0 * PC_TO_CM
Et30, bt30, tt30 = cooling_tables[3.0]
t_160_30 = np.interp(160.0, Et30, tt30)
b_160_30 = np.interp(160.0, Et30, bt30)
dlnE_30 = np.diff(np.log(Et30))
yD_j = Et30 * ((Et30 / 160.0)**(1.0 / 3.0)) / bt30
ID_j = np.zeros_like(Et30)
ID_j[:-1] = np.cumsum((0.5 * (yD_j[:-1] + yD_j[1:]) * dlnE_30)[::-1])[::-1]
ID_160 = np.interp(160.0, Et30, ID_j)
dt_jg = np.geomspace(1e-4 * KYR_TO_S, min(t_160_30, 207.8 * KYR_TO_S) * 0.999, 80)
n_arr_j = np.arange(1, 30)
n_pi_j = n_arr_j * np.pi
zg_j, wz_j = np.polynomial.legendre.leggauss(20)
bg_j, wb_j = np.polynomial.legendre.leggauss(20)
b_pts = 0.5 * r_ap_j * (bg_j + 1.0)
wb_pts = 0.5 * r_ap_j * wb_j
z_max_b = np.sqrt(R0_j**2 - b_pts**2)
r_pts_j = np.sqrt(b_pts[:, None]**2 + (0.5 * z_max_b[:, None] * (zg_j[None, :] + 1.0))**2)
v1z, v2z = [], []
for dt in dt_jg:
    E0 = np.interp(t_160_30 - dt, tt30[::-1], Et30[::-1])
    b0 = np.interp(E0, Et30, bt30)
    lam2 = 4.0 * 8.9e27 * (ID_160 - np.interp(E0, Et30, ID_j))
    t_inj = 207.8 - dt / KYR_TO_S
    w = ((1.0 + 207.8 / 10.0) / (1.0 + t_inj / 10.0))**2 * (E0 / 160.0)**(-1.5) * np.exp(-(E0 - 160.0) / 150.0) * (b0 / b_160_30)
    f1 = 1.0 - np.exp(-r_ap_j**2 / max(lam2, 1e10))
    if 3.0 * np.sqrt(0.5 * lam2) < R0_j:
        f2 = f1
    else:
        exp_n = np.exp(-0.25 * (n_pi_j**2) * lam2 / (R0_j**2))
        G_rz = np.sum(n_arr_j[None, None, :] * exp_n[None, None, :] * np.sin(n_pi_j[None, None, :] * r_pts_j[:, :, None] / R0_j), axis=-1) / (2.0 * R0_j**2 * r_pts_j)
        f2 = float(np.sum(2.0 * np.pi * b_pts * wb_pts * np.maximum(0.0, z_max_b * np.sum(wz_j[None, :] * G_rz, axis=-1))))
    v1z.append(w * f1)
    v2z.append(w * f2)
ratio_2z_1z = float(np.trapezoid(v2z, dt_jg) / np.trapezoid(v1z, dt_jg))
assert abs(ratio_2z_1z - 1.0) < 0.01
print(f"\nJ0621+3755 two-zone (R_0=50 pc Dirichlet) / one-zone 160 TeV aperture ratio at 3 uG: {ratio_2z_1z:.4f}")


# 2C. Full Blumenthal-Gould (1970) gamma-ray band flux-fixed cross-check
def gamma_band_flux_ap(B_uG, d_pc, th_deg, tau_kyr, D100, alpha_e, E_cut, tau0, Eg_min, Eg_max):
    Et, bt, tt = cooling_tables[B_uG]
    dlnE = np.diff(np.log(Et))
    yD = Et * ((Et / 100.0)**(1.0 / 3.0)) / bt
    I_D_top = np.zeros_like(Et)
    I_D_top[:-1] = np.cumsum((0.5 * (yD[:-1] + yD[1:]) * dlnE)[::-1])[::-1]
    Ee_g = np.geomspace(Eg_min * 1.1, min(E_cut * 8.0, 1500.0), 24)
    Eg_g = np.geomspace(Eg_min, Eg_max, 8)
    r_ap = d_pc * PC_TO_CM * np.deg2rad(th_deg)
    N_ap = np.zeros_like(Ee_g)
    for ie, Ee in enumerate(Ee_g):
        t_E = np.interp(Ee, Et, tt)
        b_E = np.interp(Ee, Et, bt)
        I_D_E = np.interp(Ee, Et, I_D_top)
        dt_max = min(t_E, tau_kyr * KYR_TO_S)
        dt_g = np.geomspace(1e-4 * KYR_TO_S, dt_max * 0.998, 40)
        vals = []
        for dt in dt_g:
            E0 = np.interp(t_E - dt, tt[::-1], Et[::-1])
            b0 = np.interp(E0, Et, bt)
            I_D_0 = np.interp(E0, Et, I_D_top)
            Du = (I_D_E - I_D_0) / dt
            t_inj = tau_kyr - dt / KYR_TO_S
            L_rat = ((1.0 + tau_kyr / tau0) / (1.0 + t_inj / tau0))**2
            w = L_rat * (E0**(-alpha_e)) * np.exp(-E0 / E_cut) * (b0 / b_E)
            vals.append(w * aperture_capture_juttner(r_ap, dt, D100 * Du))
        N_ap[ie] = np.trapezoid(vals, dt_g)
    Phi_Eg = np.array([
        np.trapezoid(N_ap * np.array([dN_dt_dEgamma_BG70(Ee, Eg) for Ee in Ee_g]) * Ee_g, np.log(Ee_g))
        for Eg in Eg_g
    ])
    return float(np.trapezoid(Phi_Eg * Eg_g, Eg_g))


print("\n2C. Full Blumenthal-Gould (1970) gamma-ray band flux-fixed cross-check:")
for lbl, d_pc, th_deg, tau_kyr, D100_30, eta_30, alpha_e, E_cut, tau0, Emin, Emax in [
    ("Geminga (8-40 TeV, 5.5 deg)",   250.0, 5.5,  342.0, 4.97e27, 0.066, 0.95, 100.0, 12.0,  8.0,  40.0),
    ("Monogem (8-40 TeV, 4.8 deg)",   288.0, 4.8,  110.0, 6.82e27, 0.051, 1.06, 100.0, 12.0,  8.0,  40.0),
    ("J0621 (25-160 TeV, 0.91, 40%)", 1600.0, 0.91, 207.8, 8.90e27 * (100.0 / 160.0)**(1.0 / 3.0), 0.400, 1.50, 150.0, 10.0, 25.0, 160.0),
]:
    F_ref_30 = gamma_band_flux_ap(3.0, d_pc, th_deg, tau_kyr, D100_30, alpha_e, E_cut, tau0, Emin, Emax)
    etas_band = {}
    for B in [3.0, 1.5, 1.0]:
        F_ism = gamma_band_flux_ap(B, d_pc, th_deg, tau_kyr, D_ISM_100, alpha_e, E_cut, tau0, Emin, Emax)
        etas_band[B] = eta_30 * (F_ref_30 / F_ism)
    assert etas_band[3.0] > etas_band[1.5] > etas_band[1.0] > 1.0
    print(f"  {lbl:32s}: eta(D_ISM) at B=[3.0, 1.5, 1.0] uG = [{100*etas_band[3.0]:5.1f}%, {100*etas_band[1.5]:5.1f}%, {100*etas_band[1.0]:5.1f}%]")


# ======================================================================
# SECTION 3: 3D Anisotropic Geometry, Projection Theorem & Finite-L_c
#            Self-Consistent at B = 3.0 uG AND Refitted B = 1.5 uG
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 3: 3D Anisotropic Projection, Alignment Probability & Finite-L_c Bounds")
print("=" * 78)

# Exact 3D Euclidean separation of Geminga & Monogem
ra_g = np.deg2rad(15.0 * (6.0 + 33.0 / 60.0 + 54.153 / 3600.0))
dec_g = np.deg2rad(17.0 + 46.0 / 60.0 + 12.91 / 3600.0)
ra_m = np.deg2rad(15.0 * (6.0 + 59.0 / 60.0 + 48.147 / 3600.0))
dec_m = np.deg2rad(14.0 + 14.0 / 60.0 + 21.5 / 3600.0)
u_g = np.array([np.cos(dec_g) * np.cos(ra_g), np.cos(dec_g) * np.sin(ra_g), np.sin(dec_g)])
u_m = np.array([np.cos(dec_m) * np.cos(ra_m), np.cos(dec_m) * np.sin(ra_m), np.sin(dec_m)])
ang_gm = np.rad2deg(np.arccos(np.dot(u_g, u_m)))
dist_gm = np.linalg.norm(250.0 * u_g - 288.0 * u_m)
assert abs(dist_gm - 50.65) < 0.1
print(f"Geminga-Monogem separation: angular = {ang_gm:.3f} deg, 3D Euclidean = {dist_gm:.2f} pc")

lam_par_100_pc = (3.0 * D_ISM_100 / C_LIGHT) / PC_TO_CM
for B_uG in [3.0, 1.5]:
    z_c_pc = np.sqrt(4.0 * D_ISM_100 * tc_100[B_uG] * KYR_TO_S) / PC_TO_CM
    print(f"At D_par = D_ISM (100 TeV, B={B_uG:.1f} uG): z_c = {z_c_pc:.1f} pc, lam_par = {lam_par_100_pc:.1f} pc")

# Verify 2D anisotropic projection identity to <1e-10
for phi_deg in [0.0, 5.0, 15.0, 45.0]:
    phi = np.deg2rad(phi_deg)
    t_s = 10.0 * KYR_TO_S
    D_maj = D_GEM_30 * np.cos(phi)**2 + D_ISM_100 * np.sin(phi)**2
    D_min = D_GEM_30
    u0, v0 = 10.0 * PC_TO_CM, 5.0 * PC_TO_CM
    A_q = (np.sin(phi)**2 / D_GEM_30 + np.cos(phi)**2 / D_ISM_100) / (4.0 * t_s)
    B_q = u0 * np.sin(phi) * np.cos(phi) * (1.0 / D_GEM_30 - 1.0 / D_ISM_100) / (4.0 * t_s)
    s_pk_pc = (-B_q / A_q) / PC_TO_CM
    s_w_pc = (10.0 / np.sqrt(A_q)) / PC_TO_CM

    def G3D_los(s_pc):
        s = s_pc * PC_TO_CM
        x = u0 * np.cos(phi) + s * np.sin(phi)
        z = -u0 * np.sin(phi) + s * np.cos(phi)
        return np.exp(-(x**2 + v0**2) / (4.0 * D_GEM_30 * t_s) - z**2 / (4.0 * D_ISM_100 * t_s))

    num_int_pc, _ = integrate.quad(G3D_los, s_pk_pc - s_w_pc, s_pk_pc + s_w_pc, epsabs=0.0, epsrel=1e-12, limit=150)
    num_v = (num_int_pc * PC_TO_CM) / ((4.0 * np.pi * t_s)**1.5 * D_GEM_30 * np.sqrt(D_ISM_100))
    ana_v = (1.0 / (4.0 * np.pi * t_s * np.sqrt(D_maj * D_min))) * np.exp(-u0**2 / (4.0 * D_maj * t_s) - v0**2 / (4.0 * D_min * t_s))
    assert abs(num_v / ana_v - 1.0) < 1e-10
print("2D anisotropic projection identity verified to <1e-10 for phi = 0, 5, 15, 45 deg.")

# Self-consistent single-cell alignment probability at B = 3.0 uG vs refitted B = 1.5 uG
P1_sc_R4 = {}
for B_uG, Dh in [(3.0, D_GEM_30), (1.5, D_GEM_15)]:
    print(f"  Single-cell alignment (S_par=1, B={B_uG:.1f} uG, D_halo={Dh:.2e}):")
    for R_max in [2.0, 4.0, 9.0]:
        D_perp = Dh / np.sqrt(R_max)
        sin2_m = (R_max - 1.0) / (D_ISM_100 / D_perp - 1.0)
        phi_m = np.rad2deg(np.arcsin(np.sqrt(sin2_m)))
        P1 = 1.0 - np.cos(np.deg2rad(phi_m))
        print(f"    R_max={R_max:.0f}: phi_max={phi_m:.2f} deg, P_1={P1:.3e}, P_3={P1**3:.3e}, P_4={P1**4:.3e}")
        if R_max == 4.0:
            P1_sc_R4[B_uG] = P1
            assert P1**3 < 1e-8
assert P1_sc_R4[1.5] < P1_sc_R4[3.0]


def make_smooth_B(L_c_pc, n_modes=18, seed=123, phi_los_deg=0.0):
    rng = np.random.default_rng(seed)
    L_c_cm = L_c_pc * PC_TO_CM
    k_mag = rng.uniform(0.6, 1.8, size=n_modes) * (np.pi / (2.0 * L_c_cm))
    k_hat = rng.normal(size=(n_modes, 3))
    k_hat /= np.linalg.norm(k_hat, axis=-1, keepdims=True)
    k_vec = k_mag[:, None] * k_hat
    pol = np.cross(k_hat, rng.normal(size=(n_modes, 3)))
    pol /= np.linalg.norm(pol, axis=-1, keepdims=True)
    phase = rng.uniform(0.0, 2.0 * np.pi, size=n_modes)
    amp = np.ones(n_modes) / np.sqrt(n_modes)
    B0_raw = np.sum(amp[:, None] * pol * np.cos(phase)[:, None], axis=0)
    b0_raw = B0_raw / np.linalg.norm(B0_raw)
    phi = np.deg2rad(phi_los_deg)
    b_targ = np.array([np.sin(phi), 0.0, np.cos(phi)])
    v = np.cross(b0_raw, b_targ)
    s_v = np.linalg.norm(v)
    c_v = np.dot(b0_raw, b_targ)
    if s_v < 1e-10:
        R = np.eye(3) if c_v > 0 else -np.eye(3)
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + vx + (vx @ vx) * ((1.0 - c_v) / (s_v**2))
    return k_vec @ R.T, pol @ R.T, phase, amp


def eval_B(pos, k_rot, pol_rot, phase, amp):
    c_arg = np.cos(pos @ k_rot.T + phase[None, :]) * amp[None, :]
    B = c_arg @ pol_rot
    return B / np.maximum(np.linalg.norm(B, axis=-1, keepdims=True), 1e-15)


def sim_smooth_B(D_par, M_A, phi_deg, L_c_pc, t_c_kyr, n_p=6000, n_real=4, seed=77):
    rng = np.random.default_rng(seed)
    t_c = t_c_kyr * KYR_TO_S
    L_c_cm = L_c_pc * PC_TO_CM
    lam_par = 3.0 * D_par / C_LIGHT
    D_perp = (M_A**4) * min(D_par, (1.0 / 3.0) * C_LIGHT * L_c_cm)
    nu_scatt = (C_LIGHT**2) / (3.0 * D_par)
    dt_t = min(0.015 * t_c, (0.20 * L_c_cm)**2 / (2.0 * D_par) if L_c_pc < 1e4 else 0.015 * t_c)
    if L_c_pc < 1e4 and lam_par > 0.25 * L_c_cm:
        dt_t = min(dt_t, 0.30 * L_c_cm / C_LIGHT)
    n_steps = int(np.clip(np.ceil(3.0 * t_c / dt_t), 120, 600))
    dt = (3.0 * t_c) / n_steps
    p_scatt = 1.0 - np.exp(-nu_scatt * dt)
    diff_mode = (nu_scatt * dt) > 0.5
    sig_par = np.sqrt(2.0 * D_par * dt)
    sig_perp = np.sqrt(2.0 * D_perp * dt)
    d_cm = 250.0 * PC_TO_CM
    th_ap = np.deg2rad(5.5)
    edges_deg = np.linspace(0.0, 15.0, 31)
    edges_rad = np.deg2rad(edges_deg)
    n_per = n_p // n_real
    stride = max(1, n_steps // 80)
    phi_r = np.deg2rad(phi_deg)
    b0c = np.array([np.sin(phi_r), 0.0, np.cos(phi_r)])

    f_aps, th50s, th68s = [], [], []
    for ir in range(n_real):
        fp = make_smooth_B(L_c_pc, n_modes=18, seed=seed + 97 * ir, phi_los_deg=phi_deg) if L_c_pc < 1e4 else None
        pos = np.zeros((n_per, 3))
        mu = rng.uniform(-1.0, 1.0, size=n_per)
        tot_w, ap_w = 0.0, 0.0
        hist_acc = np.zeros(len(edges_deg) - 1)
        for st in range(n_steps):
            b_loc = np.broadcast_to(b0c, (n_per, 3)) if fp is None else eval_B(pos, *fp)
            if diff_mode:
                ds_par = np.clip(rng.normal(0.0, sig_par, size=n_per), -C_LIGHT * dt, C_LIGHT * dt)
            else:
                ds_par = C_LIGHT * mu * dt
                sc = rng.random(n_per) < p_scatt
                if np.any(sc):
                    mu[sc] = rng.uniform(-1.0, 1.0, size=np.sum(sc))
            b_mid = b_loc if fp is None else eval_B(pos + 0.5 * ds_par[:, None] * b_loc, *fp)
            ref = np.zeros_like(b_mid)
            mz = np.abs(b_mid[:, 2]) < 0.9
            ref[mz, 2] = 1.0
            ref[~mz, 0] = 1.0
            e1 = np.cross(b_mid, ref)
            e1 /= np.linalg.norm(e1, axis=-1, keepdims=True)
            e2 = np.cross(b_mid, e1)
            pos += (ds_par[:, None] * b_mid
                    + rng.normal(0.0, sig_perp, size=n_per)[:, None] * e1
                    + rng.normal(0.0, sig_perp, size=n_per)[:, None] * e2)
            t_now = (st + 0.5) * dt
            wt = np.exp(-t_now / t_c)
            th = np.sqrt(pos[:, 0]**2 + pos[:, 1]**2) / d_cm
            tot_w += wt * n_per
            ap_w += wt * np.sum(th < th_ap)
            if (st + 1) % stride == 0 or st < 20:
                h, _ = np.histogram(th, bins=edges_rad)
                hist_acc += wt * h * (1.0 if st < 20 else stride)
        f_aps.append(ap_w / tot_w)
        cn = np.cumsum(hist_acc) / max(np.sum(hist_acc), 1e-30)
        th50s.append(np.interp(0.50, cn, edges_deg[1:]))
        th68s.append(np.interp(0.68, cn, edges_deg[1:]))
    return float(np.mean(f_aps)), float(np.mean(th50s)), float(np.mean(th68s))


print("\nContinuous div-free random-B parallel suppression scan (Geminga 100 TeV, phi_LOS = 0 deg, self-consistent D_halo(B) & eta_halo(B)):")
for B_uG, Dh, eh in [(3.0, D_GEM_30, ETA_GEM_30), (1.5, D_GEM_15, ETA_GEM_15)]:
    tc_k = tc_100[B_uG]
    f_ref, t50_r, t68_r = sim_smooth_B(Dh, 1.0, 0.0, 1e5, tc_k, n_p=8000, n_real=2, seed=7)
    print(f"  B = {B_uG:.1f} uG (t_c={tc_k:.2f} kyr, D_halo={Dh:.2e}, eta_halo={100*eh:.1f}%): iso ref f_ap={f_ref:.4f}, th50={t50_r:.2f}, th68={t68_r:.2f} deg")
    for L_c in [50.0, 100.0]:
        print(f"    L_c = {L_c:.0f} pc:")
        for S_par in [1.0, 10.0, 20.0, 40.0, 80.0]:
            D_p = D_ISM_100 / S_par
            D_eff_p = min(D_p, (1.0 / 3.0) * C_LIGHT * L_c * PC_TO_CM)
            M_A = min(1.0, (Dh / D_eff_p)**0.25)
            f_ap, t50, t68 = sim_smooth_B(D_p, M_A, 0.0, L_c, tc_k, n_p=6000, n_real=4, seed=77)
            amp = f_ref / f_ap
            print(f"      S_par={S_par:3.0f} (M_A={M_A:.3f}): f_ap={f_ap:.4f}, amp={amp:4.2f}x, eta={100*eh*amp:4.1f}%, th50={t50:.2f}, th68={t68:.2f} deg")
            if L_c == 100.0 and S_par == 1.0:
                assert t68 > 7.3 and amp > 2.8
            if L_c == 50.0 and S_par == 1.0:
                assert t68 > 8.8 and amp > 3.8

# Self-consistent multi-energy coherence-escape check (B = 1.5 uG, refitted D_halo = 2.18e27)
def sim_smooth_B_energy(D_par_100, M_A, phi_deg, L_c_pc, E_e_TeV, B_uG=1.5, n_p=5000, n_real=4, seed=55):
    Et, bt, _ = cooling_tables[B_uG]
    t_c = min(E_e_TeV / np.interp(E_e_TeV, Et, bt), 342.0 * KYR_TO_S)
    D_par = D_par_100 * (E_e_TeV / 100.0)**(1.0 / 3.0)
    L_c_cm = L_c_pc * PC_TO_CM
    lam_par = 3.0 * D_par / C_LIGHT
    D_perp = (M_A**4) * min(D_par, (1.0 / 3.0) * C_LIGHT * L_c_cm)
    nu_scatt = (C_LIGHT**2) / (3.0 * D_par)
    dt_t = min(0.02 * t_c, (0.22 * L_c_cm)**2 / (2.0 * D_par) if L_c_pc < 1e4 else 0.02 * t_c)
    if L_c_pc < 1e4 and lam_par > 0.25 * L_c_cm:
        dt_t = min(dt_t, 0.30 * L_c_cm / C_LIGHT)
    n_steps = int(np.clip(np.ceil(3.0 * t_c / dt_t), 120, 1600))
    dt = (3.0 * t_c) / n_steps
    p_scatt = 1.0 - np.exp(-nu_scatt * dt)
    diff_mode = (nu_scatt * dt) > 0.5
    sig_par = np.sqrt(2.0 * D_par * dt)
    sig_perp = np.sqrt(2.0 * D_perp * dt)
    d_cm = 250.0 * PC_TO_CM
    th_ap = np.deg2rad(5.5)
    rng = np.random.default_rng(seed)
    n_per = n_p // n_real
    phi_r = np.deg2rad(phi_deg)
    b0c = np.array([np.sin(phi_r), 0.0, np.cos(phi_r)])
    f_aps = []
    for ir in range(n_real):
        fp = make_smooth_B(L_c_pc, n_modes=16, seed=seed + 71 * ir, phi_los_deg=phi_deg) if L_c_pc < 1e4 else None
        pos = np.zeros((n_per, 3))
        mu = rng.uniform(-1.0, 1.0, size=n_per)
        tot_w, ap_w = 0.0, 0.0
        for st in range(n_steps):
            b_loc = np.broadcast_to(b0c, (n_per, 3)) if fp is None else eval_B(pos, *fp)
            if diff_mode:
                ds_par = np.clip(rng.normal(0.0, sig_par, size=n_per), -C_LIGHT * dt, C_LIGHT * dt)
            else:
                ds_par = C_LIGHT * mu * dt
                sc = rng.random(n_per) < p_scatt
                if np.any(sc):
                    mu[sc] = rng.uniform(-1.0, 1.0, size=np.sum(sc))
            b_mid = b_loc if fp is None else eval_B(pos + 0.5 * ds_par[:, None] * b_loc, *fp)
            ref = np.zeros_like(b_mid)
            mz = np.abs(b_mid[:, 2]) < 0.9
            ref[mz, 2] = 1.0
            ref[~mz, 0] = 1.0
            e1 = np.cross(b_mid, ref)
            e1 /= np.linalg.norm(e1, axis=-1, keepdims=True)
            e2 = np.cross(b_mid, e1)
            pos += (ds_par[:, None] * b_mid
                    + rng.normal(0.0, sig_perp, size=n_per)[:, None] * e1
                    + rng.normal(0.0, sig_perp, size=n_per)[:, None] * e2)
            wt = np.exp(-((st + 0.5) * dt) / t_c)
            th = np.sqrt(pos[:, 0]**2 + pos[:, 1]**2) / d_cm
            tot_w += wt * n_per
            ap_w += wt * np.sum(th < th_ap)
        f_aps.append(ap_w / tot_w)
    return float(np.mean(f_aps))


M_A_15 = (D_GEM_15 / D_ISM_100)**0.25
f_iso_1 = sim_smooth_B_energy(D_GEM_15, 1.0, 0.0, 1e5, 1.0, B_uG=1.5, n_p=6000, n_real=2, seed=55)
f_ani_1 = sim_smooth_B_energy(D_ISM_100, M_A_15, 5.0, 100.0, 1.0, B_uG=1.5, n_p=6000, n_real=6, seed=55)
f_iso_100 = sim_smooth_B_energy(D_GEM_15, 1.0, 0.0, 1e5, 100.0, B_uG=1.5, n_p=6000, n_real=2, seed=55)
f_ani_100 = sim_smooth_B_energy(D_ISM_100, M_A_15, 5.0, 100.0, 100.0, B_uG=1.5, n_p=6000, n_real=6, seed=55)
amp_1 = f_iso_1 / f_ani_1
amp_100 = f_iso_100 / f_ani_100
assert amp_1 > amp_100
print(f"  Multi-energy coherence-escape check (B=1.5 uG, L_c=100 pc, M_A={M_A_15:.3f}, phi=5 deg, S_par=1): amp(1 TeV)={amp_1:.2f}x vs amp(100 TeV)={amp_100:.2f}x")


# ======================================================================
# SECTION 4: Self-Consistent Bohm-X-Ray Magnetic Field Vise
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 4: Self-Consistent Bohm-X-Ray Magnetic Field Vise (3D Isotropic Kolmogorov)")
print("=" * 78)

# Exact minimization of Harari, Mollerach & Roulet (2014) 3D isotropic Kolmogorov D/D_B:
# D_HMR / D_B = 4 x + 0.9 + 0.23 x^(-2/3), x = r_g / L_c
x_star = (0.46 / 12.0)**(3.0 / 5.0)
ratio_min = 4.0 * x_star + 0.9 + 0.23 * x_star**(-2.0 / 3.0)
delta_min = (8.0 * x_star + 0.9 + (0.23 / 3.0) * x_star**(-2.0 / 3.0)) / ratio_min
assert abs(delta_min - 1.0) < 1e-12
assert abs(ratio_min - 2.3130) < 1e-3

x_d50 = optimize.brentq(lambda x: (8.0 * x + 0.9 + (0.23 / 3.0) * x**(-2.0 / 3.0)) / (4.0 * x + 0.9 + 0.23 * x**(-2.0 / 3.0)) - 0.50, 1e-6, x_star)
ratio_d50 = 4.0 * x_d50 + 0.9 + 0.23 * x_d50**(-2.0 / 3.0)
x_d60 = optimize.brentq(lambda x: (8.0 * x + 0.9 + (0.23 / 3.0) * x**(-2.0 / 3.0)) / (4.0 * x + 0.9 + 0.23 * x**(-2.0 / 3.0)) - 0.60, 1e-6, x_star)
ratio_d60 = 4.0 * x_d60 + 0.9 + 0.23 * x_d60**(-2.0 / 3.0)

print(f"D_B(100 TeV, 1 uG) = {D_Bohm(100.0, 1.0):.4e} cm^2/s | D_B(160 TeV, 1 uG) = {D_Bohm(160.0, 1.0):.4e} cm^2/s")
print(f"HMR14 unconditional min: D/D_B >= {ratio_min:.4f} at x_* = {x_star:.5f} (L_c/r_g = {1/x_star:.3f}, analytical delta_eff = {delta_min:.6f})")
print(f"HMR14 with delta_eff <= 0.60: D/D_B >= {ratio_d60:.3f} at L_c/r_g >= {1/x_d60:.2f}")
print(f"HMR14 with delta_eff <= 0.50: D/D_B >= {ratio_d50:.3f} at L_c/r_g >= {1/x_d50:.2f}")

# Solve self-consistently: r_min * D_B(E, B_rms) = D_obs(B_fit) * t_c(E, B_fit) / t_c(E, B_rms)
# Uses verified published D_obs and B_fit from each paper (fixing Tibet ASg 2026 -> 1.26e28,
# LHAASO 2021 -> 8.9e27 at 160 TeV, H.E.S.S. 2023 -> B_fit = 1.0 uG, eROSITA Geminga <= 1.4 uG,
# VERITAS+XMM 2025 J0621 <= 1.0 uG).
sec4_datasets = [
    ("HAWC (2017) Geminga",           100.0, 4.50e27, 3.0, 1.4, True),
    ("HAWC (2024) Geminga Tab1",      100.0, 4.97e27, 3.0, 1.4, True),
    ("HAWC (2024) Geminga Tab5",      100.0, 4.40e27, 3.0, 1.4, True),
    ("HAWC (2024) Joint",             100.0, 1.05e26 * (1e5)**(1.0 / 3.0), 3.0, 1.4, True),
    ("HAWC (2024) Monogem Tab1",      100.0, 6.82e27, 3.0, 4.0, False),
    ("H.E.S.S. (2023) Geminga d=0.3", 100.0, 4.60e27, 1.0, 1.4, True),
    ("H.E.S.S. (2023) Geminga d=1.0", 100.0, 7.60e27, 1.0, 1.4, True),
    ("Tibet ASg (2026) Geminga",      100.0, 1.26e28, 3.0, 1.4, True),
    ("LHAASO (2021) J0621 (160TeV)",  160.0, 8.90e27, 3.0, 1.0, True),
]
for label, E, D_bf, B_fit, B_X, expect_d50_exceed in sec4_datasets:
    tc_bf = tc_s(E, B_fit)
    D_at_BX = D_bf * (tc_bf / tc_s(E, B_X))
    W_at_BX = D_Bohm(E, B_X) / D_at_BX
    def solve_Bmin(r_min):
        return optimize.brentq(lambda B: r_min * D_Bohm(E, B) - D_bf * (tc_bf / tc_s(E, B)), 0.05, 50.0)
    B_bohm = solve_Bmin(1.0)
    B_unc = solve_Bmin(ratio_min)
    B_d60 = solve_Bmin(ratio_d60)
    B_d50 = solve_Bmin(ratio_d50)
    print(f"  {label:30s} (B_fit={B_fit:.1f}, B_X<={B_X:.1f}): D(B_X)={D_at_BX:.2e}, W(B_X)={W_at_BX:.3f} | "
          f"B_min: Bohm={B_bohm:.2f}, uncond={B_unc:.2f}, d<=0.6={B_d60:.2f}, d<=0.5={B_d50:.2f} uG "
          f"({B_d50/B_X:.2f}x B_X, {(B_d50/B_X)**2:.1f}x synch)")
    if expect_d50_exceed:
        assert B_d50 > B_X
    else:
        assert B_d50 < B_X
    if label in ("HAWC (2017) Geminga", "HAWC (2024) Geminga Tab1", "LHAASO (2021) J0621 (160TeV)"):
        assert W_at_BX > 1.0 and B_bohm > B_X


# ======================================================================
# SECTION 5: Turbulence Maintenance at t >= 10^5 yr (Self-Consistent)
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 5: Turbulence Maintenance, Relic Bounds, k-Space PDE & SNR Proper Motion")
print("=" * 78)

# 5A. Sustained 3D power deficits: exact algebraic B-invariance at fixed D_obs,
#     plus self-consistent evaluations at B = 3.0 uG (D_halo = 4.97e27) and B = 1.5 uG (D_halo = 2.18e27)
R_3d = 25.0 * PC_TO_CM
V_3d = (4.0 / 3.0) * np.pi * R_3d**3
Edot_gem = 3.25e34
v_ti_1e4 = np.sqrt(K_B * 1e4 / M_P)


def sustained_deficits(B_uG, D_obs, eta_lnE=0.02, n_i=0.05):
    t_res = min(tc_100[B_uG] * KYR_TO_S, R_3d**2 / (6.0 * D_obs))
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    U_B = (B_uG * 1e-6)**2 / (8.0 * np.pi)
    k = 1.0 / r_g_cm(100.0, B_uG)
    W = D_Bohm(100.0, B_uG) / D_obs
    E_w = W * U_B * V_3d
    P_cr = (v_A * t_res / R_3d) * (eta_lnE * Edot_gem)
    d_nlld = (c_NLLD * k * v_ti_1e4 * W * E_w) / P_cr
    d_nld = (c_K_PZ * k * v_A * np.sqrt(W) * E_w) / P_cr
    d_fg1 = (v_A * np.sqrt(k / (100.0 * PC_TO_CM)) * E_w) / P_cr
    d_fg03 = d_fg1 * 0.09
    return t_res, W, d_nlld, d_nld, d_fg1, d_fg03


# Verify exact algebraic B-invariance of D_NLLD at fixed (D_obs, t_res)
t_res_fix = R_3d**2 / (6.0 * D_GEM_30)
_, _, nlld_fix_30, _, _, _ = sustained_deficits(3.0, D_GEM_30, 0.02)
_, _, nlld_fix_15, _, _, _ = sustained_deficits(1.5, D_GEM_30, 0.02)
nlld_closed = (c_NLLD * C_LIGHT**2 * v_ti_1e4 * V_3d * R_3d * np.sqrt(4.0 * np.pi * M_P * 0.05) * (100.0 * TEV_TO_ERG)) / (72.0 * np.pi * E_CHARGE * D_GEM_30**2 * t_res_fix * 0.02 * Edot_gem)
assert abs(nlld_fix_30 / nlld_fix_15 - 1.0) < 1e-12
assert abs(nlld_fix_30 / nlld_closed - 1.0) < 1e-12
print(f"Exact B-invariance of D_NLLD at fixed D_obs=4.97e27 verified to <1e-12: D_NLLD(eta=2%) = {nlld_closed:.2e}")

print("Self-consistent sustained 3D power deficits at 100 TeV (eta_lnE = 2%, n_i = 0.05 cm^-3):")
for B_uG, Dh in [(3.0, D_GEM_30), (1.5, D_GEM_15)]:
    t_res, W_req, d_nlld, d_nld, d_fg1, d_fg03 = sustained_deficits(B_uG, Dh, 0.02)
    print(f"  B={B_uG:.1f} uG (D_halo={Dh:.2e}, t_res={t_res/KYR_TO_S:5.2f} kyr, W={W_req:.3f}): "
          f"NLLD={d_nlld:.2e} (eta=100%: {d_nlld/50:.2e}), NLD={d_nld:.2e}, FG(1)={d_fg1:.2e}, FG(0.3)={d_fg03:.2e}")
    assert d_nlld > 3e4 and d_nld > 1e4 and d_fg1 > 5e3 and d_fg03 > 4e2

# 5B. Exact Cascade-Consistent Relic Turbulence Bounds (Theorems B1, B2 & B3)
#     Replaces non-conservative local-NLD bound with exact PDE comparison bounds
#     for d_t W + d_{ln k}(c_K v_A k W^{3/2}) = -c_NLLD k v_ti W^2 - G_FG W.
print("\n5B. Cascade-consistent initial-condition-independent relic bounds (Theorems B1, B2 & B3):")

# Exact closed-form algebraic solution for Cascade + NLLD similarity supersolution (Theorem B1):
#   s * dg/ds = [g*(1 - g) + 0.5*sqrt(s)*g^{3/2}] / [1 + 1.5*sqrt(s*g)],  g(0) = 1
# Integrating characteristics in Lax-Oleinik variables yields the EXACT cubic identity:
#   9 * g(s) * (g(s) - 1)^2 = s  (g >= 1),
# with exact small-s series g = 1 + (1/3)*s^{1/2} - (1/18)*s + ... and exact large-s asymptotic
#   g(s) = 9^{-1/3} * s^{1/3} + 2/3 + 3^{-4/3} * s^{-1/3} + ...  (C_inf = 9^{-1/3} = 0.48074986).
def g_univ(s):
    """Exact cancellation-free root g(s) >= 1 of 9 * g * (g - 1)^2 = s."""
    s_arr = np.atleast_1d(np.asarray(s, dtype=float))
    y = np.empty_like(s_arr)
    m = s_arr <= (4.0 / 3.0)
    if np.any(m):
        # 1 - 1.5*s = cos(3*a) => sin(1.5*a) = sqrt(0.75*s), y = 2*cos(pi/3 - a) = cos(a) + sqrt(3)*sin(a)
        a = (2.0 / 3.0) * np.arcsin(np.sqrt(np.clip(0.75 * s_arr[m], 0.0, 1.0)))
        y[m] = np.cos(a) + np.sqrt(3.0) * np.sin(a)
    if np.any(~m):
        y[~m] = 2.0 * np.cosh(np.arccosh(1.5 * s_arr[~m] - 1.0) / 3.0)
    g = (y + 2.0) / 3.0
    return float(g[0]) if np.ndim(s) == 0 else g


# Cross-check exact closed-form cubic root against numerical ODE integration across 22 decades
_S0_G = 1e-12


def _rhs_g_univ(ln_s, y):
    s = np.exp(ln_s)
    g = y[0]
    sq = np.sqrt(s * g)
    return [(g * (1.0 - g) + 0.5 * g * sq) / (1.0 + 1.5 * sq)]


_SOL_G_UNIV = integrate.solve_ivp(
    _rhs_g_univ, [np.log(_S0_G), np.log(1e12)], [1.0 + np.sqrt(_S0_G) / 3.0 - _S0_G / 18.0],
    dense_output=True, rtol=1e-12, atol=1e-14, method="DOP853",
)
_s_chk = np.geomspace(1e-10, 1e12, 45)
_g_alg = g_univ(_s_chk)
_g_ode = _SOL_G_UNIV.sol(np.log(_s_chk))[0]
_max_ode_diff = float(np.max(np.abs(_g_alg - _g_ode) / _g_alg))
assert _max_ode_diff < 1e-11, f"Algebraic vs ODE mismatch: {_max_ode_diff}"
C_inf_exact = 9.0**(-1.0 / 3.0)
C_inf_s24 = g_univ(1e24) / (1e24)**(1.0 / 3.0)
assert abs(C_inf_s24 - C_inf_exact) < 1e-7
assert abs(g_univ(1e12) - (C_inf_exact * (1e12)**(1.0 / 3.0) + 2.0 / 3.0)) < 1e-4
print(f"  Universal Cascade+NLLD similarity cubic 9*g*(g-1)^2 = s verified vs DOP853 ODE (<{_max_ode_diff:.1e}):")
print(f"    Exact C_inf = 9^(-1/3) = 3^(-2/3) = {C_inf_exact:.6f} (g(s) = 9^(-1/3)*s^(1/3) + 2/3 + O(s^(-1/3)))")


def D_thm_B1_casc_nlld(E_TeV, t_kyr, B_uG, n_i=0.05):
    """Exact cascade-consistent NLLD relic lower bound (valid for any W_0 <= inf, any L_max <= inf)."""
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    t_s = t_kyr * KYR_TO_S
    D_loc = (1.0 / 3.0) * c_NLLD * C_LIGHT * v_ti_1e4 * t_s
    s = ((c_K_PZ * v_A)**2 * t_s) / (c_NLLD * v_ti_1e4 * r_g_cm(E_TeV, B_uG))
    return D_loc / g_univ(s)


def D_thm_B2_pure_casc(E_TeV, t_kyr, r_max_cm, B_uG, n_i=0.05):
    """Exact Lax-Oleinik pure conservative cascade lower bound (zero NLLD/FG, W_0 <= inf on k >= 1/r_max)."""
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    t_s = t_kyr * KYR_TO_S
    rg = r_g_cm(E_TeV, B_uG)
    eps = rg / r_max_cm
    if eps >= 1.0:
        return np.inf
    return (C_LIGHT * (c_K_PZ * v_A * t_s)**2 / (3.0 * r_max_cm)) * (eps**(1.0 / 3.0)) / ((1.0 - eps**(2.0 / 3.0))**2)


# Direct PDE residual checks for BOTH exact analytical supersolutions W_sup (Thm B1) and W_* (Thm B2)
v_A_15 = (1.5e-6) / np.sqrt(4.0 * np.pi * M_P * 0.05)
t_chk = 342.0 * KYR_TO_S
k_chk = 1.0 / r_g_cm(10.0, 1.5)
k_min_chk = 1.0 / r_g_cm(300.0, 1.5)
eps_fd = 1e-6


def _W_B1(k_v, t_v):
    z = c_NLLD * v_ti_1e4 * k_v * t_v
    s = ((c_K_PZ * v_A_15)**2 / (c_NLLD * v_ti_1e4)) * k_v * t_v
    return g_univ(s) / z


def _W_B2(k_v, t_v):
    return (k_v**(-2.0 / 3.0)) * ((k_min_chk**(-2.0 / 3.0) - k_v**(-2.0 / 3.0))**2) / ((c_K_PZ * v_A_15 * t_v)**2)


dW_dt_B1 = (_W_B1(k_chk, t_chk * (1 + eps_fd)) - _W_B1(k_chk, t_chk * (1 - eps_fd))) / (2 * eps_fd * t_chk)
Pi_B1_p = c_K_PZ * v_A_15 * (k_chk * (1 + eps_fd)) * _W_B1(k_chk * (1 + eps_fd), t_chk)**1.5
Pi_B1_m = c_K_PZ * v_A_15 * (k_chk * (1 - eps_fd)) * _W_B1(k_chk * (1 - eps_fd), t_chk)**1.5
dPi_dlnk_B1 = (Pi_B1_p - Pi_B1_m) / (2 * eps_fd)
nlld_B1 = c_NLLD * k_chk * v_ti_1e4 * _W_B1(k_chk, t_chk)**2
res_B1 = abs(dW_dt_B1 + dPi_dlnk_B1 + nlld_B1) / abs(dW_dt_B1)
assert res_B1 < 1e-8, f"Thm B1 PDE residual failed: {res_B1}"

dW_dt_B2 = (_W_B2(k_chk, t_chk * (1 + eps_fd)) - _W_B2(k_chk, t_chk * (1 - eps_fd))) / (2 * eps_fd * t_chk)
Pi_B2_p = c_K_PZ * v_A_15 * (k_chk * (1 + eps_fd)) * _W_B2(k_chk * (1 + eps_fd), t_chk)**1.5
Pi_B2_m = c_K_PZ * v_A_15 * (k_chk * (1 - eps_fd)) * _W_B2(k_chk * (1 - eps_fd), t_chk)**1.5
dPi_dlnk_B2 = (Pi_B2_p - Pi_B2_m) / (2 * eps_fd)
res_B2 = abs(dW_dt_B2 + dPi_dlnk_B2) / abs(dW_dt_B2)
assert res_B2 < 1e-8, f"Thm B2 PDE residual failed: {res_B2}"
print(f"  Exact PDE residuals verified: Thm B1 (casc+NLLD) = {res_B1:.2e}, Thm B2 (pure casc) = {res_B2:.2e}")

# 2nd-order MC-MUSCL-RK2 convergence of d_t u + d_xi(u^{3/2}) = 0 on xi in [0,1] to exact Lax-Oleinik ceiling (2*xi/(3t))^2
_muscl_conv = {}
for N_m in [200, 400, 800]:
    dxi_m = 1.0 / N_m
    xi_m = (np.arange(N_m) + 0.5) * dxi_m
    u_m = np.full(N_m, 100.0)
    up_m = np.empty(N_m + 2)
    FR_m = np.empty(N_m)
    FL_m = np.empty(N_m)
    FL_m[0] = 0.0
    inv_dxi_m = 1.0 / dxi_m
    t_m = 0.0

    def _rhs_muscl(ua):
        up_m[1:-1] = ua
        up_m[0] = -ua[0]
        up_m[-1] = 2.0 * ua[-1] - ua[-2]
        dl = ua - up_m[:-2]
        dr = up_m[2:] - ua
        ad = np.abs(dl)
        ar = np.abs(dr)
        sl = np.where(dl * dr > 0.0, np.copysign(np.minimum(0.5 * (ad + ar), 2.0 * np.minimum(ad, ar)), dl), 0.0)
        uR = np.maximum(0.0, ua + 0.5 * sl)
        FR_m[:] = uR * np.sqrt(uR)
        FL_m[1:] = FR_m[:-1]
        return -(FR_m - FL_m) * inv_dxi_m

    while t_m < 1.0:
        dt_m = min(0.4 * dxi_m / max(1.5 * np.sqrt(float(np.max(u_m))), 1e-12), 1.0 - t_m)
        u1_m = np.maximum(0.0, u_m + dt_m * _rhs_muscl(u_m))
        u_m = np.maximum(0.0, 0.5 * (u_m + u1_m + dt_m * _rhs_muscl(u1_m)))
        t_m += dt_m
    u_star_m = (2.0 * xi_m / 3.0)**2
    _muscl_conv[N_m] = float(u_star_m[int(0.9 * N_m)] / u_m[int(0.9 * N_m)])
# Assert exact O(1/N) monotone convergence (from discontinuous Riemann jump at xi = 0)
err_200, err_400, err_800 = 1.0 - _muscl_conv[200], 1.0 - _muscl_conv[400], 1.0 - _muscl_conv[800]
assert 0.0 < err_800 < 0.001 and abs(err_400 / err_800 - 2.0) < 0.02 and abs(err_200 / err_400 - 2.0) < 0.02
print(f"  2nd-order MC-MUSCL-RK2 O(1/N) convergence to Lax-Oleinik ceiling (xi=0.9, N=200,400,800): "
      f"u_*/u_num = [{_muscl_conv[200]:.5f}, {_muscl_conv[400]:.5f}, {_muscl_conv[800]:.5f}]")

# Extreme-W0 (W0 = 100 and 1e4, L_max = 50 pc) coupled cascade+NLLD PDE check against universal Thm B1 ceiling
# Uses 2nd-order MUSCL-RK2 on u = k^(2/3)*W (exact on Kolmogorov spectra) + exact NLLD Strang splitting
k_min_t1 = 2.0 * np.pi / (50.0 * PC_TO_CM)
k_max_t1 = 1.0 / r_g_cm(0.5, 1.5)
N_t1 = 200
x_e1 = np.linspace(np.log(k_min_t1), np.log(k_max_t1), N_t1 + 1)
dx_1 = x_e1[1] - x_e1[0]
k_1 = np.exp(0.5 * (x_e1[:-1] + x_e1[1:]))
E_1 = (E_CHARGE * 1.5e-6 / k_1) / TEV_TO_ERG
k23_1 = k_1**(2.0 / 3.0)
for W0_ext in [100.0, 1e4]:
    W_1 = np.full(N_t1, W0_ext)
    up_1 = np.empty(N_t1 + 2)
    PiR_1 = np.empty(N_t1)
    PiL_1 = np.empty(N_t1)
    PiL_1[0] = 0.0

    def _adv_b1(Wa):
        ua = k23_1 * Wa
        up_1[1:-1] = ua
        up_1[0] = 0.0
        up_1[-1] = ua[-1]
        dl = ua - up_1[:-2]
        dr = up_1[2:] - ua
        ad = np.abs(dl)
        ar = np.abs(dr)
        sl = np.where(dl * dr > 0.0, np.copysign(np.minimum(0.5 * (ad + ar), 2.0 * np.minimum(ad, ar)), dl), 0.0)
        uR = np.maximum(0.0, ua + 0.5 * sl)
        PiR_1[:] = c_K_PZ * v_A_15 * uR * np.sqrt(uR)
        PiL_1[1:] = PiR_1[:-1]
        return -(PiR_1 - PiL_1) / dx_1

    t_1 = 0.0
    while t_1 < t_chk:
        cfl_1 = float(np.max(1.5 * c_K_PZ * v_A_15 * k_1 * np.sqrt(W_1)))
        nlld_1 = float(np.max(c_NLLD * k_1 * v_ti_1e4 * W_1))
        dt_1 = min(0.4 * dx_1 / max(cfl_1, 1e-30), max(0.03 * t_1, 0.2 / max(nlld_1, 1e-30)), t_chk - t_1)
        W_1 = W_1 / (1.0 + 0.5 * dt_1 * c_NLLD * k_1 * v_ti_1e4 * W_1)
        W_1a = np.maximum(0.0, W_1 + dt_1 * _adv_b1(W_1))
        W_1 = np.maximum(0.0, 0.5 * (W_1 + W_1a + dt_1 * _adv_b1(W_1a)))
        W_1 = W_1 / (1.0 + 0.5 * dt_1 * c_NLLD * k_1 * v_ti_1e4 * W_1)
        t_1 += dt_1
    D_pde_t1 = D_Bohm(E_1, 1.5) / np.maximum(W_1, 1e-30)
    ratios_B1_pde = []
    for E_t in [1.0, 10.0, 100.0]:
        d_num = np.exp(np.interp(np.log(E_t), np.log(E_1[::-1]), np.log(D_pde_t1[::-1])))
        d_b1 = D_thm_B1_casc_nlld(E_t, 342.0, 1.5)
        assert d_num >= d_b1 and abs(d_num / d_b1 - 1.0) < 0.003
        ratios_B1_pde.append(d_num / d_b1)
    print(f"  Coupled cascade+NLLD extreme flat W0={W0_ext:7.1f} (L_max=50 pc) vs Thm B1 at [1,10,100] TeV: "
          f"D_PDE/D_B1 = [{ratios_B1_pde[0]:.5f}, {ratios_B1_pde[1]:.5f}, {ratios_B1_pde[2]:.5f}]")

# Compare against both B=3.0 uG published D(E_ref) and B=1.5 uG refitted D(E_ref)
D_J0621_160_30 = 8.90e27
D_J0621_160_15 = refit_results["J0621 (LHAASO21 2z: 160TeV, th=0.91, 40%)"][1.5]["D_halo"]
D_MONO_100_30 = refit_results["Monogem (HAWC24 Tab1: a=1.06, tau0=12)"][3.0]["D_halo"]
D_MONO_100_15 = refit_results["Monogem (HAWC24 Tab1: a=1.06, tau0=12)"][1.5]["D_halo"]
D_J0248_160_30 = 2.00e28  # LHAASO 2024 (arXiv:2410.04425): 2.0e28 at 160 TeV, 3 uG
D_J0248_160_15 = D_J0248_160_30 * (tc_160[3.0] / tc_160[1.5])

pulsar_relic_specs = [
    ("Geminga",        342.0, 100.0, D_GEM_30,       D_GEM_15),
    ("PSR J0622+3749", 207.8, 160.0, D_J0621_160_30, D_J0621_160_15),
    ("Monogem",        110.0, 100.0, D_MONO_100_30,  D_MONO_100_15),
    ("PSR J0248+6021",  62.4, 160.0, D_J0248_160_30, D_J0248_160_15),
]

print("\n  Theorem B1 (Cascade + NLLD, any W_0 <= inf, any L_max <= inf, n_i = 0.05 cm^-3):")
for pname, tau_kyr, E_ref, D30, D15 in pulsar_relic_specs:
    t_s = tau_kyr * KYR_TO_S
    D_loc = (1.0 / 3.0) * c_NLLD * C_LIGHT * v_ti_1e4 * t_s
    d15_1, d15_ref = D_thm_B1_casc_nlld(1.0, tau_kyr, 1.5), D_thm_B1_casc_nlld(E_ref, tau_kyr, 1.5)
    d30_1, d30_ref = D_thm_B1_casc_nlld(1.0, tau_kyr, 3.0), D_thm_B1_casc_nlld(E_ref, tau_kyr, 3.0)
    slp15 = np.log(d15_ref / d15_1) / np.log(E_ref)
    slp30 = np.log(d30_ref / d30_1) / np.log(E_ref)
    print(f"    {pname:15s} ({tau_kyr:5.1f} kyr, E={E_ref:3.0f} TeV; zero-transfer D_loc={D_loc:.2e}):")
    print(f"      B=1.5 uG: D_B1(1, {E_ref:3.0f} TeV)>=[{d15_1:.2e}, {d15_ref:.2e}] ({d15_ref/D15:4.1f}x D1.5uG), delta={slp15:+.3f}")
    print(f"      B=3.0 uG: D_B1(1, {E_ref:3.0f} TeV)>=[{d30_1:.2e}, {d30_ref:.2e}] ({d30_ref/D30:4.1f}x D3.0uG), delta={slp30:+.3f}")
    if pname == "Geminga":
        assert d15_ref > 5.0e28 and d30_ref > 3.9e28 and d15_1 > 2.4e28

print("\n  Theorem B2 (Pure Conservative Cascade, zero NLLD/FG, W_0 <= inf on k >= k_min = 1/r_max):")
# Explicit contrast with dropped local-NLD approximation at 1 TeV for L_max = 3.5 pc
D_loc_nld_dropped_1 = (c_K_PZ**2 * C_LIGHT * v_A_15**2 * t_chk**2) / (12.0 * r_g_cm(1.0, 1.5))
r_max_35 = 3.5 * PC_TO_CM / (2.0 * np.pi)
D_B2_35 = [D_thm_B2_pure_casc(E, 342.0, r_max_35, 1.5) for E in [1.0, 10.0, 100.0]]
print(f"    Local-NLD (DROPPED) vs Thm B2 at Geminga L_max=3.5 pc (B=1.5 uG): 1 TeV drops {D_loc_nld_dropped_1/D_B2_35[0]:.0f}x "
      f"({D_loc_nld_dropped_1:.2e} -> {D_B2_35[0]:.2e}), D_B2(1,10,100)=[{D_B2_35[0]:.2e}, {D_B2_35[1]:.2e}, {D_B2_35[2]:.2e}]")
assert D_B2_35[0] < 3.14e27 and D_B2_35[2] < 1.46e28

print("    Minimum outer scale r_max (L_max = 2pi*r_max) & resonant E_max required for D_B2(E_ref, t) <= D_halo:")
for pname, tau_kyr, E_ref, D30, D15 in pulsar_relic_specs:
    res_b2_line = []
    for B_uG, Dh in [(1.5, D15), (3.0, D30)]:
        rg_e = r_g_cm(E_ref, B_uG)
        r_min_cm = optimize.brentq(lambda r: D_thm_B2_pure_casc(E_ref, tau_kyr, r, B_uG) - Dh, rg_e * 1.0001, 1e4 * PC_TO_CM)
        L_min_pc = 2.0 * np.pi * r_min_cm / PC_TO_CM
        E_max_min = E_ref * (r_min_cm / rg_e)
        res_b2_line.append((r_min_cm / PC_TO_CM, L_min_pc, E_max_min))
    print(f"      {pname:15s}: B=1.5 uG -> L_max>={res_b2_line[0][1]:4.2f} pc (E_max>={res_b2_line[0][2]:6.1f} TeV) | "
          f"B=3.0 uG -> L_max>={res_b2_line[1][1]:4.2f} pc (E_max>={res_b2_line[1][2]:6.1f} TeV)")
    if pname == "Geminga":
        assert res_b2_line[0][1] > 4.6 and res_b2_line[1][1] > 5.0
        assert res_b2_line[0][2] > 1000.0 and res_b2_line[1][2] > 2200.0

print("    Geminga Thm B2 cascade bounds across outer scales (342 kyr, no NLLD/FG):")
for B_uG, Dh in [(1.5, D_GEM_15), (3.0, D_GEM_30)]:
    print(f"      B = {B_uG:.1f} uG (D_halo = {Dh:.2e}):")
    for lbl, r_cm in [
        ("Self E_max = 150 TeV", r_g_cm(150.0, B_uG)),
        ("Self E_max = 300 TeV", r_g_cm(300.0, B_uG)),
        ("Self E_max = 500 TeV", r_g_cm(500.0, B_uG)),
        ("Self E_max = 1 PeV",   r_g_cm(1000.0, B_uG)),
        ("SNR L_max = 3.5 pc",   3.5 * PC_TO_CM / (2.0 * np.pi)),
        ("SNR L_max = 10.0 pc",  10.0 * PC_TO_CM / (2.0 * np.pi)),
    ]:
        dv = [D_thm_B2_pure_casc(E, 342.0, r_cm, B_uG) for E in [1.0, 10.0, 100.0]]
        slp_b2 = np.log(dv[2] / dv[0]) / np.log(100.0)
        assert slp_b2 > 1.0 / 3.0
        print(f"        {lbl:22s}: D_B2(1,10,100)=[{dv[0]:.2e}, {dv[1]:.2e}, {dv[2]:.2e}] ({dv[2]/Dh:6.2f}x D_halo), delta={slp_b2:+.3f}")

print("  Theorem B3 (Farmer-Goldreich critical M_A at B = 1.5 uG, n_i = 0.05 cm^-3):")
for pname, tau_kyr, E_ref, D30, D15 in pulsar_relic_specs:
    t_s = tau_kyr * KYR_TO_S
    D100_15 = D15 * (100.0 / E_ref)**(1.0 / 3.0)
    W_req_100 = min(1.0, D_Bohm(100.0, 1.5) / D100_15)
    W_req_1 = min(1.0, D_Bohm(1.0, 1.5) / (D100_15 * (0.01)**(1.0 / 3.0)))
    M_crit_100 = np.sqrt((np.sqrt(100.0 * PC_TO_CM * r_g_cm(100.0, 1.5)) / (v_A_15 * t_s)) * max(np.log(1.0 / max(W_req_100, 1e-4)), np.log(2.0)))
    M_crit_1 = np.sqrt((np.sqrt(100.0 * PC_TO_CM * r_g_cm(1.0, 1.5)) / (v_A_15 * t_s)) * np.log(1.0 / W_req_1))
    print(f"    {pname:15s} ({tau_kyr:5.1f} kyr): M_A,crit(100, 1 TeV) = [{M_crit_100:.3f}, {M_crit_1:.3f}]")


# 5C. Conservative k-space cascade PDE solver (updated to HAWC 2024 alpha_e = 0.95, tau_0 = 12 kyr)
def solve_relic_self_xi(E_max_TeV=300.0, U0=1.0, B_uG=1.5, n_i=0.05, N_xi=1600):
    """Exact uniform-xi 2nd-order MC-MUSCL-RK2 solver for pure conservative decaying cascade on k >= 1/r_g(E_max)."""
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    k_out = 1.0 / r_g_cm(E_max_TeV, B_uG)
    k_max = 1.0 / r_g_cm(0.5, B_uG)
    xi_tot = 1.5 * (k_out**(-2.0 / 3.0))
    xi_max = 1.5 * (k_out**(-2.0 / 3.0) - k_max**(-2.0 / 3.0))
    dxi = xi_max / N_xi
    xi = (np.arange(N_xi) + 0.5) * dxi
    k = (k_out**(-2.0 / 3.0) - (2.0 / 3.0) * xi)**(-1.5)
    E_k = (E_CHARGE * B_uG * 1e-6 / k) / TEV_TO_ERG
    W_bg = D_Bohm(E_k, B_uG) / (D_ISM_100 * (E_k / 100.0)**(1.0 / 3.0))
    u_bg = (k**(2.0 / 3.0)) * W_bg
    u = np.maximum(u_bg, np.full(N_xi, U0 / xi_tot))
    up = np.empty(N_xi + 2)
    FR = np.empty(N_xi)
    FL = np.empty(N_xi)
    FL[0] = 0.0
    coef = c_K_PZ * v_A
    inv_dxi = 1.0 / dxi
    cfl_num = 0.4 * dxi / (1.5 * coef)

    def _rhs(ua):
        up[1:-1] = ua
        up[0] = -ua[0]
        up[-1] = 2.0 * ua[-1] - ua[-2]
        dl = ua - up[:-2]
        dr = up[2:] - ua
        ad = np.abs(dl)
        ar = np.abs(dr)
        sl = np.where(dl * dr > 0.0, np.copysign(np.minimum(0.5 * (ad + ar), 2.0 * np.minimum(ad, ar)), dl), 0.0)
        uR = np.maximum(0.0, ua + 0.5 * sl)
        FR[:] = coef * uR * np.sqrt(uR)
        FL[1:] = FR[:-1]
        return -(FR - FL) * inv_dxi

    t, t_end = 0.0, 342.0 * KYR_TO_S
    while t < t_end:
        dt = min(cfl_num / max(np.sqrt(float(np.max(u))), 1e-30), t_end - t)
        u1 = np.maximum(u_bg, u + dt * _rhs(u))
        u = np.maximum(u_bg, 0.5 * (u + u1 + dt * _rhs(u1)))
        t += dt
    W = (k**(-2.0 / 3.0)) * u
    D_f = D_Bohm(E_k, B_uG) / W
    Dv = [np.exp(np.interp(np.log(E), np.log(E_k[::-1]), np.log(D_f[::-1]))) for E in [1.0, 10.0, 100.0]]
    slp = np.log(Dv[2] / Dv[0]) / np.log(100.0)
    return Dv, slp


def solve_kspace_pde(mode="pair", vol="3D", snr_protons=False, nlld=False, fg=False,
                     eta_pair=0.10, alpha_e=0.95, tau0_kyr=12.0, L_max_pc=3.5, W_snr_0=1.0, B_uG=1.5, n_i=0.05):
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    U_B = (B_uG * 1e-6)**2 / (8.0 * np.pi)
    R_cm = 25.0 * PC_TO_CM
    V_cm3 = (4.0 / 3.0) * np.pi * R_cm**3 if vol == "3D" else np.pi * (5.0 * PC_TO_CM)**2 * (50.0 * PC_TO_CM)

    k_min = 2.0 * np.pi / (50.0 * PC_TO_CM)
    k_max = 1.0 / r_g_cm(0.02, B_uG)
    x = np.linspace(np.log(k_min), np.log(k_max), 140)
    dx = x[1] - x[0]
    k = np.exp(x)
    E_k = (E_CHARGE * B_uG * 1e-6 / k) / TEV_TO_ERG
    W_bg = D_Bohm(E_k, B_uG) / (D_ISM_100 * (E_k / 100.0)**(1.0 / 3.0))
    W = W_bg.copy()

    if mode == "snr":
        k_out = 2.0 * np.pi / (L_max_pc * PC_TO_CM)
        kolm = np.where(k >= k_out, (k / k_out)**(-2.0 / 3.0), np.exp(-((np.log(k_out) - x) / 0.2)**2))
        kolm /= np.sum(kolm * dx)
        W = np.maximum(W_bg, W_snr_0 * kolm)

    L_0 = Edot_gem * (1.0 + 342.0 / tau0_kyr)**2
    Eg_n = np.geomspace(1e-3, 1e3, 800)
    norm_e = np.trapezoid((Eg_n**(2.0 - alpha_e)) * np.exp(-Eg_n / 100.0), np.log(Eg_n))
    eta_lnE = eta_pair * (E_k**(2.0 - alpha_e)) * np.exp(-E_k / 100.0) / norm_e

    Ep_n = np.geomspace(1e-3, 1e4, 800)
    norm_p = np.trapezoid((Ep_n**(-0.2)) * np.exp(-Ep_n / 1000.0), np.log(Ep_n))
    f_lnE_p = (E_k**(-0.2)) * np.exp(-E_k / 1000.0) / norm_p
    E_p_tot = 0.2 * 1e51
    t_rel_p = 10.0 * KYR_TO_S

    Et, bt, _ = cooling_tables[B_uG]
    t_c_k = np.exp(np.interp(np.log(E_k), np.log(Et), np.log(Et / bt)))
    G_fg = v_A * np.sqrt(k / (100.0 * PC_TO_CM)) * 0.09 if fg else np.zeros_like(k)

    t, t_end, it = 0.0, 342.0 * KYR_TO_S, 0
    while t < t_end and it < 200000:
        it += 1
        Pi = c_K_PZ * v_A * k * (W**1.5)
        dt_cfl = 0.35 * dx / max(np.max(1.5 * c_K_PZ * v_A * k * np.sqrt(W)), 1e-30)
        G_tot = (c_NLLD * k * v_ti_1e4 * W if nlld else 0.0) + G_fg
        dt_diss = 0.25 / max(np.max(G_tot), 1e-30)
        dt = min(dt_cfl, dt_diss, 0.05 * (tau0_kyr * KYR_TO_S + t), t_end - t)

        Pi_l = np.empty_like(Pi)
        Pi_l[0] = 0.0
        Pi_l[1:] = Pi[:-1]
        dPi = (Pi - Pi_l) / dx

        S_cr = 0.0
        if mode == "pair":
            L_t = L_0 / (1.0 + t / (tau0_kyr * KYR_TO_S))**2
            D_k = D_Bohm(E_k, B_uG) / np.maximum(W, 1e-12)
            t_diff = R_cm**2 / (6.0 * D_k)
            t_res = np.minimum(t_c_k, np.minimum(t_diff, max(t, 1.0 * KYR_TO_S)))
            S_cr = (v_A * t_res / R_cm) * (eta_lnE * L_t) / (U_B * V_cm3)
            if snr_protons and t < 3.0 * t_rel_p:
                L_p = (E_p_tot / t_rel_p) * np.exp(-t / t_rel_p)
                t_res_p = np.minimum(t_diff, max(t, 0.5 * KYR_TO_S))
                S_cr += (v_A * t_res_p / R_cm) * (f_lnE_p * L_p) / (U_B * V_cm3)

        W = np.minimum(1.0, np.maximum(W_bg, (W + dt * (S_cr - dPi)) / (1.0 + dt * G_tot)))
        t += dt

    D_f = D_Bohm(E_k, B_uG) / W
    Dv = [np.exp(np.interp(np.log(E), np.log(E_k[::-1]), np.log(D_f[::-1]))) for E in [1.0, 10.0, 100.0]]
    slp = np.log(Dv[2] / Dv[0]) / np.log(100.0)
    return Dv, slp


print("\n5C. Conservative k-space cascade PDE evolution to t = 342 kyr (Geminga, HAWC24 a=0.95, tau0=12 kyr, B=1.5 uG):")
D_B1_gem_15 = [D_thm_B1_casc_nlld(E, 342.0, 1.5) for E in [1.0, 10.0, 100.0]]
for lbl, kind, kw, check_b2_rmax in [
    ("3D pairs ONLY (eta=100%, NO NLLD/FG)",         "k",  dict(mode="pair", vol="3D", snr_protons=False, nlld=False, eta_pair=1.00), None),
    ("1D pairs ONLY (eta=10%, NO NLLD/FG)",          "k",  dict(mode="pair", vol="1D", snr_protons=False, nlld=False, eta_pair=0.10), None),
    ("ML22: 1D + PeV SNR protons (NO NLLD/FG)",      "k",  dict(mode="pair", vol="1D", snr_protons=True,  nlld=False, eta_pair=0.10), None),
    ("ML22 + NLLD ON",                               "k",  dict(mode="pair", vol="1D", snr_protons=True,  nlld=True,  eta_pair=0.10), None),
    ("3D + PeV SNR protons (NO NLLD/FG)",            "k",  dict(mode="pair", vol="3D", snr_protons=True,  nlld=False, eta_pair=0.10), None),
    ("Self relic E_max=300 TeV (U0=1, xi-MUSCL)",    "xi", dict(E_max_TeV=300.0, U0=1.0, B_uG=1.5, N_xi=1600), r_g_cm(300.0, 1.5)),
    ("Self relic E_max=500 TeV (U0=1, xi-MUSCL)",    "xi", dict(E_max_TeV=500.0, U0=1.0, B_uG=1.5, N_xi=1600), r_g_cm(500.0, 1.5)),
    ("SNR top-down cascade (L_max=3.5 pc, noNLLD)",  "k",  dict(mode="snr", L_max_pc=3.5, W_snr_0=1.0, nlld=False), 3.5 * PC_TO_CM / (2.0 * np.pi)),
    ("SNR top-down cascade (L_max=3.5 pc, +NLLD)",   "k",  dict(mode="snr", L_max_pc=3.5, W_snr_0=1.0, nlld=True),  3.5 * PC_TO_CM / (2.0 * np.pi)),
    ("SNR top-down cascade (L_max=10.0 pc, noNLLD)", "k",  dict(mode="snr", L_max_pc=10.0, W_snr_0=1.0, nlld=False), 10.0 * PC_TO_CM / (2.0 * np.pi)),
    ("SNR top-down cascade (L_max=10.0 pc, +NLLD)",  "k",  dict(mode="snr", L_max_pc=10.0, W_snr_0=1.0, nlld=True),  10.0 * PC_TO_CM / (2.0 * np.pi)),
]:
    Dv, slp = solve_relic_self_xi(**kw) if kind == "xi" else solve_kspace_pde(**kw)
    print(f"  {lbl:47s}: D(1, 10, 100 TeV)=[{Dv[0]:.2e}, {Dv[1]:.2e}, {Dv[2]:.2e}], delta={slp:+.3f}")
    if "3D pairs ONLY" in lbl:
        assert Dv[2] > 1.4e30
    if "SNR top-down" in lbl and "noNLLD" in lbl:
        assert abs(slp - 1.0 / 3.0) < 0.01
    # Strict consistency check with cascade-consistent Theorem B1 (every +NLLD run)
    if kw.get("nlld", False):
        for i_e in range(3):
            assert Dv[i_e] >= D_B1_gem_15[i_e], f"Thm B1 violated by {lbl}: {Dv[i_e]} < {D_B1_gem_15[i_e]}"
    # Strict consistency check with cascade-consistent Theorem B2 (every decaying cascade run)
    if check_b2_rmax is not None:
        tol = 0.999 if kind == "xi" else 1.0  # <0.08% O(1/N_xi) boundary discretization precision at N_xi=1600
        for i_e, E_v in enumerate([1.0, 10.0, 100.0]):
            d_b2 = D_thm_B2_pure_casc(E_v, 342.0, check_b2_rmax, 1.5)
            assert Dv[i_e] >= tol * d_b2, f"Thm B2 violated by {lbl} at {E_v} TeV: {Dv[i_e]} < {d_b2}"
        if not kw.get("nlld", False):
            assert slp >= 0.32  # Forward cascade always produces positive slope >= ~1/3 (never delta = -1)
# Explicit monotone O(1/N_xi) grid-convergence & Richardson extrapolation check for E_max=300 TeV (U0=1 & extreme U0=100)
d_b2_300_100 = D_thm_B2_pure_casc(100.0, 342.0, r_g_cm(300.0, 1.5), 1.5)
for U0_chk in [1.0, 100.0]:
    d400 = solve_relic_self_xi(300.0, U0_chk, 1.5, N_xi=400)[0][2]
    d800 = solve_relic_self_xi(300.0, U0_chk, 1.5, N_xi=800)[0][2]
    d1600 = solve_relic_self_xi(300.0, U0_chk, 1.5, N_xi=1600)[0][2]
    d_rich = 2.0 * d1600 - d800
    assert d400 < d800 < d1600 < d_b2_300_100 * 1.0001
    assert abs((d_b2_300_100 - d800) / (d_b2_300_100 - d1600) - 2.0) < 0.03
    assert abs(d_rich / d_b2_300_100 - 1.0) < 1e-4
    print(f"  Thm B2 grid-convergence (E_max=300 TeV, U0={U0_chk:5.1f}, N=400,800,1600): "
          f"D(100)=[{d400:.4e}, {d800:.4e}, {d1600:.4e}] -> Richardson={d_rich:.4e} (exact D_B2={d_b2_300_100:.4e})")
print("  All PDE runs strictly satisfy cascade-consistent Theorems B1 (all +NLLD runs) & B2 (all decaying cascades).")


# 5D. Proper-motion displacement vs Cioffi, McKee & Bertschinger (1988) SNR radius
def R_SNR_CMB88(t_kyr, n0):
    t_pds = 13.3 * (n0**(-4.0 / 7.0))
    R_pds = 14.0 * (n0**(-3.0 / 7.0))
    if t_kyr < t_pds:
        return R_pds * (t_kyr / t_pds)**0.4
    return R_pds * ((4.0 / 3.0) * (t_kyr / t_pds) - 1.0 / 3.0)**0.3


print("\nProper-motion displacement vs radiative SNR radius (Cioffi et al. 1988, E51=1):")
for pname, tau_kyr, v_T in [("Geminga", 342.0, 211.0), ("Monogem", 110.0, 60.0), ("PSR J0248+6021", 62.4, 500.0)]:
    dx = (v_T * 1e5 * tau_kyr * KYR_TO_S) / PC_TO_CM
    rs = [R_SNR_CMB88(tau_kyr, n0) for n0 in [0.01, 0.05, 0.1, 1.0]]
    n0_crit = optimize.brentq(lambda n: R_SNR_CMB88(tau_kyr, n) - dx, 1e-4, 1e3) if dx > R_SNR_CMB88(tau_kyr, 1e3) else np.inf
    print(f"  {pname:15s}: disp={dx:5.1f} pc | R_SNR(n0=0.01,0.05,0.1,1.0)=[{rs[0]:.1f}, {rs[1]:.1f}, {rs[2]:.1f}, {rs[3]:.1f}] pc | n0_max={n0_crit:.3f} cm^-3")
    if pname == "Geminga":
        assert dx > rs[2] and dx < rs[1]

# 5E. Surviving Hybrid Sub-Alfvenic SNR-Cavity Benchmarks (spanning refitted low-B HAWC ~2.2e27 to HESS/Tibet ~6e27)
print("\nSurviving Hybrid Sub-Alfvenic SNR-Cavity Benchmarks (n_i = 0.05 cm^-3, compared to B=1.5 uG single-cell P_1):")
for B0, M_A, L_max in [(1.5, 0.34, 8.0), (1.5, 0.38, 10.0), (1.5, 0.42, 12.0), (2.0, 0.40, 12.0)]:
    rg = r_g_cm(100.0, B0)
    k_rat = (L_max * PC_TO_CM) / (2.0 * np.pi * rg)
    W_out = (2.0 / 3.0) * M_A**2
    W_res = W_out * k_rat**(-2.0 / 3.0)
    D_par = D_Bohm(100.0, B0) / W_res
    D_perp = (M_A**4) * D_par
    S_par = D_ISM_100 / D_par
    lam_pc = (3.0 * D_par / C_LIGHT) / PC_TO_CM
    v_A = (B0 * 1e-6) / np.sqrt(4.0 * np.pi * M_P * 0.05)
    tau_h = (L_max * PC_TO_CM) / (M_A * v_A) / KYR_TO_S
    B_syn15 = B0 * np.sqrt(np.sin(np.deg2rad(15.0))**2 + 0.5 * M_A**2)
    phi_m4 = np.rad2deg(np.arcsin(np.sqrt(min(1.0, 3.0 / (D_par / D_perp - 1.0)))))
    P1_hyb = 1.0 - np.cos(np.deg2rad(phi_m4))
    assert W_res < 0.05 and lam_pc < L_max and tau_h > 342.0 and B_syn15 < 1.4 and 2.0e27 < D_perp < 6.5e27
    # Hybrid sub-Alfvenic cavity clears BOTH Theorem B2 (L_max > 5.11 pc) AND Theorem B1 (D_par > 3x D_B1 even with full NLLD!)
    assert L_max > 5.11 and D_par > 3.0 * D_thm_B1_casc_nlld(100.0, 342.0, B0)
    print(f"  B0={B0:.1f} uG, M_A={M_A:.2f}, L_max={L_max:4.1f} pc: S_par={S_par:4.1f}, D_par={D_par:.2e}, D_perp={D_perp:.2e}, "
          f"k_res/k_min={k_rat:4.1f}, W_res={W_res:.4f}, lam_par={lam_pc:.2f} pc, tau_hydro={tau_h:.0f} kyr, "
          f"B_syn(15deg)={B_syn15:.2f} uG, phi_max(R<=4)={phi_m4:.1f} deg (P1 gain={P1_hyb/P1_sc_R4[1.5]:.1f}x)")


# ======================================================================
# SECTION 6: Self-Consistent Klein-Nishina Gamma-Ray Morphology (0.02-100 TeV)
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 6: Self-Consistent Klein-Nishina Gamma-Ray Morphology (Geminga, 0.02-100 TeV)")
print("=" * 78)

Ee_grid = np.geomspace(0.05, 600.0, 48)
Eg_list = [0.02, 0.1, 1.0, 5.0, 20.0, 50.0, 100.0]
IC_MAT = np.array([[dN_dt_dEgamma_BG70(Ee, Eg) for Ee in Ee_grid] for Eg in Eg_list])


def compute_gamma_morphology(D_func, B_uG=1.5, alpha_e=0.95, tau0_kyr=12.0, prop_type="diffusive", R_boundary_pc=None):
    Et, bt, tt = cooling_tables[B_uG]
    dlnE = np.diff(np.log(Et))
    d_cm = 250.0 * PC_TO_CM
    th_deg = np.geomspace(0.05, 15.0, 50)
    b_cm = d_cm * np.deg2rad(th_deg)
    D_t = np.array([D_func(E) for E in Et])
    yD = Et * D_t / bt
    I_D_top = np.zeros_like(Et)
    I_D_top[:-1] = np.cumsum((0.5 * (yD[:-1] + yD[1:]) * dlnE)[::-1])[::-1]

    N_col = np.zeros((len(Ee_grid), len(b_cm)))
    zg, wz = np.polynomial.legendre.leggauss(12)
    pg, wp = np.polynomial.legendre.leggauss(20)
    psi = 0.25 * np.pi * (pg + 1.0)
    wpsi = 0.25 * np.pi * wp
    n_arr = np.arange(1, 25)
    n_pi = n_arr * np.pi

    for ie, Ee in enumerate(Ee_grid):
        t_E = np.interp(Ee, Et, tt)
        b_E = np.interp(Ee, Et, bt)
        I_D_E = np.interp(Ee, Et, I_D_top)
        dt_max = min(t_E, 342.0 * KYR_TO_S)
        dt_g = np.geomspace(1e-3 * KYR_TO_S, dt_max * 0.998, 42)
        col_sum = np.zeros_like(b_cm)
        for it, dt in enumerate(dt_g):
            E0 = np.interp(t_E - dt, tt[::-1], Et[::-1])
            b0 = np.interp(E0, Et, bt)
            I_D_0 = np.interp(E0, Et, I_D_top)
            lam2 = max(4.0 * (I_D_E - I_D_0), 1e10)
            Dbar = lam2 / (4.0 * dt)
            t_inj = 342.0 - dt / KYR_TO_S
            w_t = ((1.0 + 342.0 / tau0_kyr) / (1.0 + t_inj / tau0_kyr))**2 * (E0**(-alpha_e)) * np.exp(-E0 / 100.0) * (b0 / b_E)
            wdt = 0.5 * ((dt_g[1] - dt_g[0]) if it == 0 else ((dt_g[-1] - dt_g[-2]) if it == len(dt_g) - 1 else (dt_g[it + 1] - dt_g[it - 1])))

            if prop_type == "diffusive":
                if R_boundary_pc is not None and 3.0 * np.sqrt(0.5 * lam2) >= R_boundary_pc * PC_TO_CM:
                    R_b = R_boundary_pc * PC_TO_CM
                    prof_2d = np.zeros_like(b_cm)
                    exp_n = np.exp(-0.25 * (n_pi**2) * lam2 / (R_b**2))
                    m_in = b_cm < R_b
                    if np.any(m_in):
                        b_in = b_cm[m_in]
                        z_max = np.sqrt(R_b**2 - b_in**2)
                        z_pts = 0.5 * z_max[:, None] * (zg[None, :] + 1.0)
                        r_pts = np.sqrt(b_in[:, None]**2 + z_pts**2)
                        G_rz = np.sum(n_arr[None, None, :] * exp_n[None, None, :] * np.sin(n_pi[None, None, :] * r_pts[:, :, None] / R_b), axis=-1) / (2.0 * R_b**2 * r_pts)
                        prof_2d[m_in] = np.maximum(0.0, z_max * np.sum(wz[None, :] * G_rz, axis=-1))
                else:
                    prof_2d = (1.0 / (np.pi * lam2)) * np.exp(-b_cm**2 / lam2)
            else:
                ct = C_LIGHT * dt
                kappa = (C_LIGHT**2 * dt) / (2.0 * Dbar)
                if kappa > 1e5:
                    prof_2d = (1.0 / (np.pi * lam2)) * np.exp(-b_cm**2 / lam2)
                else:
                    k1e = special.k1e(kappa)
                    prof_2d = np.zeros_like(b_cm)
                    mask = b_cm < 0.9999 * ct
                    if np.any(mask):
                        bm = b_cm[mask]
                        z_max = np.sqrt(ct**2 - bm**2)
                        z_pts = z_max[:, None] * np.sin(psi[None, :])
                        dz_dp = z_max[:, None] * np.cos(psi[None, :])
                        omx2 = np.maximum(1.0 - (bm[:, None]**2 + z_pts**2) / (ct**2), 1e-20)
                        expo = -kappa * (1.0 / np.sqrt(omx2) - 1.0)
                        G_v = (1.0 / (4.0 * np.pi * ct**3)) * (kappa / k1e) * np.exp(np.maximum(expo, -700.0)) / (omx2**2)
                        prof_2d[mask] = 2.0 * np.sum(wpsi[None, :] * dz_dp * G_v, axis=-1)
            col_sum += w_t * wdt * prof_2d
        N_col[ie] = col_sum

    out = []
    for ig, Eg in enumerate(Eg_list):
        I_th = np.trapezoid(N_col * (IC_MAT[ig] * Ee_grid)[:, None], np.log(Ee_grid), axis=0)
        cum = np.zeros_like(th_deg)
        cum[0] = np.pi * th_deg[0]**2 * I_th[0]
        for j in range(1, len(th_deg)):
            cum[j] = cum[j - 1] + np.pi * (th_deg[j]**2 - th_deg[j - 1]**2) * 0.5 * (I_th[j] + I_th[j - 1])
        cn = cum / max(cum[-1], 1e-300)
        th68 = float(np.interp(0.68, cn, th_deg))
        c13 = float(np.interp(1.0, th_deg, cn) / max(np.interp(3.0, th_deg, cn), 1e-12))
        out.append((Eg, th68, c13))
    return out


# Evaluate self-consistently at B = 1.5 uG (refitted D_halo = 2.18e27) and B = 3.0 uG (D_halo = 4.97e27)
# For M4, use L_c = 50 pc (matching Geminga-Monogem 50.65 pc separation), where YL08 FLRW
# saturation D_par = c L_c / 3 sets in at E_sat = 63.9 TeV; M_A is matched to D_halo at 100 TeV.
# Unphysical local-NLD delta = -1 class is DROPPED; M3a and M3b use the exact cascade-consistent
# relic ceilings (Theorem B1: Cascade+NLLD; Theorem B2: Finite-E_max = 300 TeV pure cascade).
D_sat_50 = (1.0 / 3.0) * C_LIGHT * 50.0 * PC_TO_CM
for B_uG, Dh in [(1.5, D_GEM_15), (3.0, D_GEM_30)]:
    print(f"\n  B = {B_uG:.1f} uG (self-consistent D_halo={Dh:.2e}, HAWC24 alpha_e=0.95, tau_0=12 kyr):")
    M_A_50 = (Dh / D_sat_50)**0.25
    r_max_300 = r_g_cm(300.0, B_uG)
    morph_models = [
        (f"M1a: 1-Zone Kolm (D100={Dh:.2e}, d=1/3)",       lambda E, d=Dh: d * (E / 100.0)**(1.0 / 3.0), "diffusive", None),
        ("M1b: 2-Zone SNR Cavity (R_SNR=50 pc, d=1/3)",      lambda E, d=Dh: d * (E / 100.0)**(1.0 / 3.0), "diffusive", 50.0),
        ("M2:  Isotropic Causal Juttner (D_ISM, d=1/3)",     lambda E: D_ISM_100 * (E / 100.0)**(1.0 / 3.0), "juttner", None),
        ("M3a: Relic Cascade+NLLD Ceiling (Thm B1)",         lambda E, b=B_uG: min(D_ISM(E), D_thm_B1_casc_nlld(E, 342.0, b)), "juttner", None),
        ("M3b: Relic Cascade E_max=300 TeV (Thm B2)",        lambda E, b=B_uG, rm=r_max_300: min(D_ISM(E), D_thm_B2_pure_casc(E, 342.0, rm, b)), "juttner", None),
        ("M4:  Aniso Single-Cell + YL08 (L_c=50 pc)",        lambda E, m=M_A_50: (m**4) * min(D_ISM_100 * (E / 100.0)**(1.0 / 3.0), D_sat_50), "diffusive", None),
    ]
    slopes_summary = {}
    for mname, Dfn, ptype, Rb in morph_models:
        rows = compute_gamma_morphology(Dfn, B_uG=B_uG, prop_type=ptype, R_boundary_pc=Rb)
        th68_arr = [r[1] for r in rows]
        c13_20 = rows[4][2]
        th68_20 = rows[4][1]
        s_1_20 = np.log(th68_arr[4] / th68_arr[2]) / np.log(20.0)
        s_5_50 = np.log(th68_arr[5] / th68_arr[3]) / np.log(10.0)
        slopes_summary[mname[:3]] = (th68_20, c13_20, s_1_20, s_5_50, th68_arr[6])
        print(f"    {mname:46s}: th68(0.1,1,20,100)=[{th68_arr[1]:5.2f}, {th68_arr[2]:5.2f}, {th68_arr[4]:5.2f}, {th68_arr[6]:5.2f}] deg | "
              f"C1/3(20)={c13_20:.3f} | s[1-20]={s_1_20:+.3f}, s[5-50]={s_5_50:+.3f}")

    assert slopes_summary["M1a"][2] < -0.18 and slopes_summary["M1b"][2] > -0.12
    assert slopes_summary["M2:"][2] > -0.02 and slopes_summary["M2:"][0] > 10.5
    assert slopes_summary["M3a"][0] > 9.0 and slopes_summary["M3a"][1] < 0.19
    # Cascade-consistent finite-E_max relic (causal Juttner) stays grossly oversized (>9 deg) & flat (opposite to dropped local-NLD);
    # at X-ray-allowed B = 1.5 uG it strictly re-expands from 20 -> 100 TeV (9.23 -> 9.65 deg)
    assert slopes_summary["M3b"][0] > 9.0 and slopes_summary["M3b"][4] > 9.5 and slopes_summary["M3b"][3] > -0.03
    if B_uG == 1.5:
        assert slopes_summary["M3b"][4] > slopes_summary["M3b"][0]
    assert slopes_summary["M4:"][3] < slopes_summary["M1a"][3]

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t0_wall:.1f} s.")
print("=" * 78)
