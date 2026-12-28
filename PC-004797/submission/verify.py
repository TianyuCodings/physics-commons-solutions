#!/usr/bin/env python3
"""
Verification script for PC-004797 (PC-4797):
Physical origin of the compact TeV halos around middle-aged pulsars.

Uses ONLY Python stdlib, numpy, and scipy; no network access.
Reproduces every analytical identity, numerical bound, PDE evolution,
3D continuous divergence-free random-field trajectory simulation,
microscopic event-driven random-flight cross-check, and Klein-Nishina
energy-resolved gamma-ray morphology table reported in SOLUTION.md.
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

# Published physical/observational parameters (see Sources in SOLUTION.md)
D_ISM_100 = 1.79e30           # cm^2 s^-1 (Kolmogorov AMS-02 benchmark: D0(1 GeV)=3.86e28, delta=1/3)
D_HALO_100 = 4.50e27          # cm^2 s^-1 (Abeysekara et al. 2017 HAWC)
c_NLLD = np.sqrt(np.pi / 8.0) # Kulsrud (2005); Evoli et al. (2018)
c_K_PZ = 0.052                # Ptuskin & Zirakashvili (2003) A&A 403, 1

# Standard local ISRF (Delahaye et al. 2010; Abeysekara et al. 2017)
ISRF_STD = [
    ("CMB", 2.725, 0.26),
    ("FIR", 20.0,  0.30),
    ("NIR", 5000.0, 0.30),
]

# Precomputed Gauss-Legendre nodes for Blumenthal & Gould (1970) KN cooling & IC kernel
_QG, _WQ_RAW = np.polynomial.legendre.leggauss(48)
_Q = 0.5 * (_QG + 1.0)
_WQ = 0.5 * _WQ_RAW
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
print(f"S_KN(100 TeV): CMB={f_kn_graybody(gam100, 2.725):.4f}, FIR(20K)={f_kn_graybody(gam100, 20.0):.4f}, NIR(5000K)={f_kn_graybody(gam100, 5000.0):.6f}")
print(f"u_B: 1.5 uG -> {(1.5e-6)**2/(8*np.pi)/EV_TO_ERG:.4f} eV/cm^3, 3.0 uG -> {(3.0e-6)**2/(8*np.pi)/EV_TO_ERG:.4f} eV/cm^3")

cooling_tables = {}
for B_uG in [1.0, 1.5, 3.0]:
    Et, bt, tt = build_cooling_table(B_uG=B_uG)
    cooling_tables[B_uG] = (Et, bt, tt)
    tc_vals = [E / np.interp(E, Et, bt) / KYR_TO_S for E in [1.0, 10.0, 20.0, 100.0]]
    print(f"  B={B_uG:.1f} uG: t_c(1, 10, 20, 100 TeV) = [{tc_vals[0]:.2f}, {tc_vals[1]:.2f}, {tc_vals[2]:.2f}, {tc_vals[3]:.2f}] kyr")

tc_100_15 = 100.0 / np.interp(100.0, cooling_tables[1.5][0], cooling_tables[1.5][1]) / KYR_TO_S
tc_100_30 = 100.0 / np.interp(100.0, cooling_tables[3.0][0], cooling_tables[3.0][1]) / KYR_TO_S
assert abs(tc_100_15 - 19.65) < 0.05
assert tc_100_15 / tc_100_30 > 2.0

for E_chk in [1.0, 20.0, 100.0]:
    b_ic_ref = b_cooling_TeV_per_s(E_chk, B_uG=0.0)
    eg_g = np.geomspace(1e-6 * E_chk, 0.999 * E_chk, 160)
    b_ic_sum = np.trapezoid(eg_g * np.array([dN_dt_dEgamma_BG70(E_chk, eg) for eg in eg_g]), eg_g)
    ratio = b_ic_sum / b_ic_ref
    assert abs(ratio - 1.0) < 0.002, f"BG70 sum rule mismatch at {E_chk} TeV: {ratio}"
    print(f"  BG70 sum rule E_e={E_chk:5.1f} TeV: ratio = {ratio:.6f}")


# ======================================================================
# SECTION 2: Isotropic Causal Bounds (Juttner + Event-Driven Random Flight)
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 2: Isotropic Causal Transport Bounds (Juttner & Random-Flight MC)")
print("=" * 78)

def aperture_capture_juttner(r_ap_cm, t_s, D_bar):
    ct = C_LIGHT * t_s
    x_ap = r_ap_cm / ct
    if x_ap >= 1.0:
        return 1.0
    kappa = (C_LIGHT**2 * t_s) / (2.0 * D_bar)
    if kappa > 1e6:
        return 1.0 - np.exp(-r_ap_cm**2 / (4.0 * D_bar * t_s))
    k1e = special.k1e(kappa)
    s_ap = (x_ap**2) / (np.sqrt(1.0 - x_ap**2) * (1.0 + np.sqrt(1.0 - x_ap**2)))
    u_ap = kappa * s_ap

    def pdf_u(u):
        s = u / kappa
        return (1.0 / k1e) * np.sqrt(s * (s + 2.0)) * np.exp(-u)

    def out_i(u):
        s = u / kappa
        x = np.sqrt(s * (s + 2.0)) / (1.0 + s)
        return pdf_u(u) * (1.0 - np.sqrt(max(0.0, 1.0 - (x_ap / x)**2)))

    if u_ap > 40.0:
        return min(1.0, integrate.quad(pdf_u, 0.0, 40.0, limit=100)[0])
    return (integrate.quad(pdf_u, 0.0, u_ap, limit=100)[0]
            + integrate.quad(out_i, u_ap, max(u_ap + 40.0, 50.0), limit=100)[0])

# Verify Juttner normalization and ballistic/diffusive limits
for D_t in [4.5e27, 2.0e30]:
    t_t = 10.0 * KYR_TO_S
    kap = (C_LIGHT**2 * t_t) / (2.0 * D_t)
    k1e = special.k1e(kap)
    nrm, _ = integrate.quad(lambda u: (1.0 / k1e) * np.sqrt((u / kap) * (u / kap + 2.0)) * np.exp(-u), 0.0, 60.0)
    assert abs(nrm - 1.0) < 1e-10
print("Generalized Juttner normalization verified to <1e-10 across kappa = 71 to 3.15e4.")

# Verify ballistic analytical limit T_LOS^ball = (pi/2) * r_ap / c
r_ap_gem = 250.0 * PC_TO_CM * np.deg2rad(5.5)
t_bg = np.geomspace(1e-3 * KYR_TO_S, 15.0 * KYR_TO_S, 160)
T_ball_num = np.trapezoid([aperture_capture_juttner(r_ap_gem, t, 1e33) for t in t_bg], t_bg)
T_ball_ana = (np.pi / 2.0) * r_ap_gem / C_LIGHT
assert abs(T_ball_num / T_ball_ana - 1.0) < 0.01
print(f"Ballistic aperture limit check: num={T_ball_num/YR_TO_S:.2f} yr vs exact (pi/2)r_ap/c={T_ball_ana/YR_TO_S:.2f} yr")

# Microscopic event-driven 3D constant-speed random-flight cross-check (zero Juttner approximation)
def random_flight_f_ap(D_val, r_ap_pc=24.0, t_c_kyr=19.65, n_p=30000, seed=101):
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

print("Microscopic 3D constant-speed random-flight vs Juttner cross-check (r_ap=24 pc, t_c=19.65 kyr):")
t_cg = np.geomspace(1e-4 * tc_100_15 * KYR_TO_S, 8.0 * tc_100_15 * KYR_TO_S, 90)
for D_chk in [4.5e27, 1.0e30, 1.79e30]:
    f_rf = random_flight_f_ap(D_chk, n_p=30000)
    f_jt = float(np.trapezoid([aperture_capture_juttner(24.0 * PC_TO_CM, t, D_chk) * np.exp(-t / (tc_100_15 * KYR_TO_S)) / (tc_100_15 * KYR_TO_S) for t in t_cg], t_cg))
    assert abs(f_rf / f_jt - 1.0) < 0.05
    print(f"  D={D_chk:.2e}: Random-Flight={f_rf:.5f}, Juttner={f_jt:.5f}, ratio={f_rf/f_jt:.4f}")

# Isotropic causal suppression lower bounds across B = 1.0, 1.5, 3.0 uG
def isotropic_causal_bound(B_uG, d_pc, th_deg, tau_kyr, D_ref, eta_ref, E_e=100.0):
    Et, bt, tt = cooling_tables[B_uG]
    t_E = np.interp(E_e, Et, tt)
    b_E = np.interp(E_e, Et, bt)
    dlnE = np.diff(np.log(Et))
    yD = Et * ((Et / 100.0)**(1.0 / 3.0)) / bt
    I_D_top = np.zeros_like(Et)
    I_D_top[:-1] = np.cumsum((0.5 * (yD[:-1] + yD[1:]) * dlnE)[::-1])[::-1]
    I_D_E = np.interp(E_e, Et, I_D_top)

    dt_max = min(t_E, tau_kyr * KYR_TO_S)
    dt_g = np.geomspace(1e-4 * KYR_TO_S, dt_max * 0.999, 90)
    r_ap = d_pc * PC_TO_CM * np.deg2rad(th_deg)
    w_arr = np.zeros_like(dt_g)
    Du_arr = np.zeros_like(dt_g)
    for i, dt in enumerate(dt_g):
        E0 = np.interp(t_E - dt, tt[::-1], Et[::-1])
        b0 = np.interp(E0, Et, bt)
        I_D_0 = np.interp(E0, Et, I_D_top)
        Du_arr[i] = (I_D_E - I_D_0) / dt
        t_inj = tau_kyr - dt / KYR_TO_S
        L_rat = ((1.0 + tau_kyr / 10.0) / (1.0 + t_inj / 10.0))**2
        w_arr[i] = L_rat * (E0 / E_e)**(-1.8) * np.exp(-(E0 - E_e) / 100.0) * (b0 / b_E)

    I_ref = np.trapezoid([w_arr[i] * aperture_capture_juttner(r_ap, dt_g[i], D_ref * Du_arr[i]) for i in range(len(dt_g))], dt_g)

    def amp_fn(D100):
        I_c = np.trapezoid([w_arr[i] * aperture_capture_juttner(r_ap, dt_g[i], D100 * Du_arr[i]) for i in range(len(dt_g))], dt_g)
        return I_ref / I_c

    amp_ism = amp_fn(D_ISM_100)
    logD_max = optimize.brentq(lambda lgD: eta_ref * amp_fn(10.0**lgD) - 1.0, np.log10(D_ref), np.log10(D_ISM_100))
    D_max = 10.0**logD_max
    return amp_ism, eta_ref * amp_ism, D_max, D_ISM_100 / D_max

print("\nIsotropic causal suppression lower bounds (eta <= 100%, E_e = 100 TeV):")
for B_uG in [1.0, 1.5, 3.0]:
    print(f"  B = {B_uG:.1f} uG:")
    for name, d_pc, th_deg, tau_kyr, D_ref, eta_ref in [
        ("Geminga (5.5 deg)", 250.0, 5.5, 342.0, 4.5e27, 0.066),
        ("Monogem (4.8 deg)", 288.0, 4.8, 111.0, 4.5e27, 0.051),
        ("J0621   (0.40 deg)", 1600.0, 0.40, 207.8, 4.5e27, 0.100),
    ]:
        amp, eta_ism, D_max, S_min = isotropic_causal_bound(B_uG, d_pc, th_deg, tau_kyr, D_ref, eta_ref)
        assert eta_ism > 1.0 and S_min > 1.0
        print(f"    {name:18s}: amp={amp:5.2f}x, eta(D_ISM)={100*eta_ism:5.1f}%, D_max={D_max:.2e}, S_min={S_min:5.2f}")


# ======================================================================
# SECTION 3: 3D Anisotropic Geometry, Projection Theorem, Geminga-Monogem
#            3D Separation & Continuous Div-Free Random-B Parallel Bounds
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 3: 3D Anisotropic Projection, Alignment Probability & Finite-L_c Bounds")
print("=" * 78)

# Geminga & Monogem exact 3D Euclidean separation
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

# Parallel cooling length at 100 TeV, B=1.5 uG
z_c_100_pc = np.sqrt(4.0 * D_ISM_100 * tc_100_15 * KYR_TO_S) / PC_TO_CM
lam_par_100_pc = (3.0 * D_ISM_100 / C_LIGHT) / PC_TO_CM
print(f"At D_par = D_ISM (100 TeV, B=1.5 uG): z_c = sqrt(4 D_par t_c) = {z_c_100_pc:.1f} pc, lam_par = {lam_par_100_pc:.1f} pc")
assert z_c_100_pc > 650.0

# Verify 2D sky-plane projection covariance theorem numerically (centered at exact LOS peak)
for phi_deg in [0.0, 5.0, 15.0, 45.0]:
    phi = np.deg2rad(phi_deg)
    t_s = 10.0 * KYR_TO_S
    D_maj = D_HALO_100 * np.cos(phi)**2 + D_ISM_100 * np.sin(phi)**2
    D_min = D_HALO_100
    u0, v0 = 10.0 * PC_TO_CM, 5.0 * PC_TO_CM
    # Exact quadratic peak along s: A*s^2 + 2*B*s + C
    A_q = (np.sin(phi)**2 / D_HALO_100 + np.cos(phi)**2 / D_ISM_100) / (4.0 * t_s)
    B_q = u0 * np.sin(phi) * np.cos(phi) * (1.0 / D_HALO_100 - 1.0 / D_ISM_100) / (4.0 * t_s)
    s_pk = -B_q / A_q
    s_w = 10.0 / np.sqrt(A_q)
    def G3D_los(s_pc):
        s = s_pc * PC_TO_CM
        x = u0 * np.cos(phi) + s * np.sin(phi)
        z = -u0 * np.sin(phi) + s * np.cos(phi)
        # Scale out 1/(4 pi t D) factor to avoid CGS underflow below quad epsabs!
        return np.exp(-(x**2 + v0**2) / (4.0 * D_HALO_100 * t_s) - z**2 / (4.0 * D_ISM_100 * t_s))
    s_pk_pc = s_pk / PC_TO_CM
    s_w_pc = s_w / PC_TO_CM
    num_int_pc, _ = integrate.quad(G3D_los, s_pk_pc - s_w_pc, s_pk_pc + s_w_pc, epsabs=0.0, epsrel=1e-12, limit=150)
    num_v = (num_int_pc * PC_TO_CM) / ((4.0 * np.pi * t_s)**1.5 * D_HALO_100 * np.sqrt(D_ISM_100))
    ana_v = (1.0 / (4.0 * np.pi * t_s * np.sqrt(D_maj * D_min))) * np.exp(-u0**2 / (4.0 * D_maj * t_s) - v0**2 / (4.0 * D_min * t_s))
    assert abs(num_v / ana_v - 1.0) < 1e-10, f"Projection mismatch at phi={phi_deg}: {num_v/ana_v}"
print("2D anisotropic projection identity verified to <1e-10 for phi = 0, 5, 15, 45 deg.")

# Single-cell alignment probability
for R_max in [2.0, 4.0, 9.0]:
    D_perp = D_HALO_100 / np.sqrt(R_max)
    sin2_m = (R_max - 1.0) / (D_ISM_100 / D_perp - 1.0)
    phi_m = np.rad2deg(np.arcsin(np.sqrt(sin2_m)))
    P1 = 1.0 - np.cos(np.deg2rad(phi_m))
    print(f"  Single-cell (S_par=1, R_max={R_max:.0f}): phi_max={phi_m:.2f} deg, P_1={P1:.3e}, P_3={P1**3:.3e}, P_4={P1**4:.3e}")
    if R_max == 4.0:
        assert P1**3 < 1e-8

# Continuous divergence-free random magnetic field trajectory scan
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

def sim_smooth_B(D_par, M_A, phi_deg, L_c_pc, n_p=6000, n_real=4, seed=77):
    rng = np.random.default_rng(seed)
    t_c = tc_100_15 * KYR_TO_S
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

print("\nContinuous div-free random-B parallel suppression scan (Geminga 100 TeV, phi_LOS = 0 deg):")
f_ref, t50_r, t68_r = sim_smooth_B(D_HALO_100, 1.0, 0.0, 1e5, n_p=8000, n_real=2, seed=7)
print(f"  Isotropic slow-diffusion ref (D=4.5e27): f_ap={f_ref:.4f}, th50={t50_r:.2f} deg, th68={t68_r:.2f} deg")
for L_c in [50.0, 100.0]:
    print(f"  L_c = {L_c:.0f} pc:")
    for S_par in [1.0, 5.0, 20.0, 40.0, 80.0]:
        D_p = D_ISM_100 / S_par
        D_eff_p = min(D_p, (1.0 / 3.0) * C_LIGHT * L_c * PC_TO_CM)
        M_A = min(1.0, (D_HALO_100 / D_eff_p)**0.25)
        f_ap, t50, t68 = sim_smooth_B(D_p, M_A, 0.0, L_c, n_p=6000, n_real=4, seed=77)
        amp = f_ref / f_ap
        print(f"    S_par={S_par:4.0f} (M_A={M_A:.3f}): f_ap={f_ap:.4f}, amp={amp:4.2f}x, eta={100*0.066*amp:4.1f}%, th50={t50:.2f}, th68={t68:.2f} deg")
        if L_c == 100.0 and S_par == 1.0:
            assert t68 > 8.0 and amp > 2.4
        if L_c == 50.0 and S_par == 1.0:
            assert t68 > 9.0 and amp > 3.5

# Quick 1 TeV vs 100 TeV aperture-capture ratio check at L_c = 100 pc, phi = 5 deg, S_par = 1
def sim_smooth_B_energy(D_par_100, M_A, phi_deg, L_c_pc, E_e_TeV, n_p=4000, n_real=3, seed=55):
    Et15, bt15, _ = cooling_tables[1.5]
    t_c = min(E_e_TeV / np.interp(E_e_TeV, Et15, bt15), 342.0 * KYR_TO_S)
    D_par = D_par_100 * (E_e_TeV / 100.0)**(1.0 / 3.0)
    L_c_cm = L_c_pc * PC_TO_CM
    lam_par = 3.0 * D_par / C_LIGHT
    D_perp = (M_A**4) * min(D_par, (1.0 / 3.0) * C_LIGHT * L_c_cm)
    nu_scatt = (C_LIGHT**2) / (3.0 * D_par)
    dt_t = min(0.02 * t_c, (0.22 * L_c_cm)**2 / (2.0 * D_par) if L_c_pc < 1e4 else 0.02 * t_c)
    if L_c_pc < 1e4 and lam_par > 0.25 * L_c_cm:
        dt_t = min(dt_t, 0.30 * L_c_cm / C_LIGHT)
    n_steps = int(np.clip(np.ceil(3.0 * t_c / dt_t), 120, 1800))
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

f_iso_1 = sim_smooth_B_energy(D_HALO_100, 1.0, 0.0, 1e5, 1.0, n_p=6000, n_real=2, seed=55)
f_ani_1 = sim_smooth_B_energy(D_ISM_100, 0.2, 5.0, 100.0, 1.0, n_p=6000, n_real=6, seed=55)
f_iso_100 = sim_smooth_B_energy(D_HALO_100, 1.0, 0.0, 1e5, 100.0, n_p=6000, n_real=2, seed=55)
f_ani_100 = sim_smooth_B_energy(D_ISM_100, 0.2, 5.0, 100.0, 100.0, n_p=6000, n_real=6, seed=55)
amp_1 = f_iso_1 / f_ani_1
amp_100 = f_iso_100 / f_ani_100
assert amp_1 > amp_100
print(f"  Multi-energy coherence-escape check (L_c=100 pc, M_A=0.2, phi=5 deg, S_par=1): amp(1 TeV)={amp_1:.2f}x vs amp(100 TeV)={amp_100:.2f}x")


# ======================================================================
# SECTION 4: Bohm-X-Ray Magnetic Field Window & 3D Isotropic Kolmogorov Vise
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 4: Bohm-X-Ray Magnetic Field Vise for 3D Isotropic Kolmogorov Turbulence")
print("=" * 78)

# Exact minimization of Harari, Mollerach & Roulet (2014) 3D isotropic Kolmogorov D/D_B:
# D_HMR / D_B = 4 x + 0.9 + 0.23 x^(-2/3), x = r_g / L_c
x_star = (0.46 / 12.0)**(3.0 / 5.0)
ratio_min = 4.0 * x_star + 0.9 + 0.23 * x_star**(-2.0 / 3.0)
delta_min = (8.0 * x_star + 0.9 + (0.23 / 3.0) * x_star**(-2.0 / 3.0)) / ratio_min
assert abs(delta_min - 1.0) < 1e-12
assert abs(ratio_min - 2.3130) < 1e-3

x_d50 = optimize.brentq(lambda x: (8.0*x + 0.9 + (0.23/3.0)*x**(-2.0/3.0))/(4.0*x + 0.9 + 0.23*x**(-2.0/3.0)) - 0.50, 1e-6, x_star)
ratio_d50 = 4.0 * x_d50 + 0.9 + 0.23 * x_d50**(-2.0 / 3.0)
x_d60 = optimize.brentq(lambda x: (8.0*x + 0.9 + (0.23/3.0)*x**(-2.0/3.0))/(4.0*x + 0.9 + 0.23*x**(-2.0/3.0)) - 0.60, 1e-6, x_star)
ratio_d60 = 4.0 * x_d60 + 0.9 + 0.23 * x_d60**(-2.0 / 3.0)

D_B_100_1uG = D_Bohm(100.0, 1.0)
print(f"D_B(100 TeV, 1 uG) = {D_B_100_1uG:.4e} cm^2/s")
print(f"HMR14 unconditional min: D/D_B >= {ratio_min:.4f} at x_* = {x_star:.5f} (L_c/r_g = {1/x_star:.3f}, analytical delta_eff = {delta_min:.6f})")
print(f"HMR14 with delta_eff <= 0.60: D/D_B >= {ratio_d60:.3f} at L_c/r_g >= {1/x_d60:.2f}")
print(f"HMR14 with delta_eff <= 0.50: D/D_B >= {ratio_d50:.3f} at L_c/r_g >= {1/x_d50:.2f}")

for label, D100_obs, B_xray in [
    ("Tibet ASg (2026) Geminga", 3.82e27, 1.6),
    ("HAWC (2017) Geminga",      4.50e27, 1.6),
    ("HAWC (2024) Joint",        1.05e26 * (1e5)**(1.0 / 3.0), 1.6),
    ("H.E.S.S. (2023) Geminga",  7.60e27, 1.6),
    ("LHAASO J0621+3755",        4.50e27, 1.0),
]:
    B_bohm = D_B_100_1uG / D100_obs
    B_unc = ratio_min * B_bohm
    B_d60 = ratio_d60 * B_bohm
    B_d50 = ratio_d50 * B_bohm
    W_xray = D_Bohm(100.0, B_xray) / D100_obs
    print(f"  {label:25s}: B_Bohm={B_bohm:.2f}, W(B_X)={W_xray:.3f} | B_min(uncond)={B_unc:.2f}, B_min(d<=0.6)={B_d60:.2f}, B_min(d<=0.5)={B_d50:.2f} uG (vs B_X<={B_xray:.1f} uG; {B_d50/B_xray:.2f}x B, {(B_d50/B_xray)**2:.1f}x synch)")
    assert B_d50 > B_xray


# ======================================================================
# SECTION 5: Turbulence Maintenance at t >= 10^5 yr (Sustained, Relic, PDE, SNR)
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 5: Turbulence Maintenance, Relic Bounds, k-Space PDE & SNR Proper Motion")
print("=" * 78)

# 5A. Exact B-invariant NLLD power deficit check
V_3d = (4.0 / 3.0) * np.pi * (25.0 * PC_TO_CM)**3
R_3d = 25.0 * PC_TO_CM
Edot_gem = 3.25e34
v_ti_1e4 = np.sqrt(K_B * 1e4 / M_P)
t_res_100 = min(tc_100_15 * KYR_TO_S, R_3d**2 / (6.0 * D_HALO_100))

def nlld_deficit(B_uG, eta_lnE=0.02, n_i=0.05):
    v_A = (B_uG * 1e-6) / np.sqrt(4.0 * np.pi * M_P * n_i)
    U_B = (B_uG * 1e-6)**2 / (8.0 * np.pi)
    k = 1.0 / r_g_cm(100.0, B_uG)
    W = D_Bohm(100.0, B_uG) / D_HALO_100
    P_nlld = (c_NLLD * k * v_ti_1e4 * W) * (W * U_B * V_3d)
    P_cr = (v_A * t_res_100 / R_3d) * (eta_lnE * Edot_gem)
    return P_nlld / P_cr

def_15 = nlld_deficit(1.5, 0.02)
def_30 = nlld_deficit(3.0, 0.02)
def_closed = (c_NLLD * C_LIGHT**2 * v_ti_1e4 * V_3d * R_3d * np.sqrt(4.0 * np.pi * M_P * 0.05) * (100.0 * TEV_TO_ERG)) / (72.0 * np.pi * E_CHARGE * D_HALO_100**2 * t_res_100 * 0.02 * Edot_gem)
assert abs(def_15 / def_30 - 1.0) < 1e-12
assert abs(def_15 / def_closed - 1.0) < 1e-12
print(f"Sustained 3D NLLD power deficit at 100 TeV (t_res={t_res_100/KYR_TO_S:.2f} kyr, B-invariant!): D_NLLD(eta=2%) = {def_15:.2e}, D_NLLD(eta=100%) = {def_15/50.0:.2e}")

# Also NLD and FG(M_A=1, 0.3) deficits at B=1.5 uG, n_i=0.05
v_A_15 = (1.5e-6) / np.sqrt(4.0 * np.pi * M_P * 0.05)
U_B_15 = (1.5e-6)**2 / (8.0 * np.pi)
k_100 = 1.0 / r_g_cm(100.0, 1.5)
W_100 = D_Bohm(100.0, 1.5) / D_HALO_100
E_w_100 = W_100 * U_B_15 * V_3d
P_cr_02 = (v_A_15 * t_res_100 / R_3d) * (0.02 * Edot_gem)
def_nld = (c_K_PZ * k_100 * v_A_15 * np.sqrt(W_100) * E_w_100) / P_cr_02
def_fg1 = (v_A_15 * np.sqrt(k_100 / (100.0 * PC_TO_CM)) * E_w_100) / P_cr_02
def_fg03 = (v_A_15 * np.sqrt(k_100 / (100.0 * PC_TO_CM)) * 0.09 * E_w_100) / P_cr_02
print(f"Sustained 3D deficits at 100 TeV (B=1.5 uG, eta=2%): NLD={def_nld:.2e}, FG(M=1)={def_fg1:.2e}, FG(M=0.3)={def_fg03:.2e}")
assert def_nld > 5e3 and def_fg1 > 5e3 and def_fg03 > 4e2

# 5B. Exact initial-condition-independent relic self-generated turbulence bounds
print("\nInitial-condition-independent relic turbulence lower bounds:")
for pname, tau_kyr in [("Geminga", 342.0), ("PSR J0622+3749", 207.8), ("Monogem", 111.0), ("PSR J0248+6021", 62.4)]:
    t_s = tau_kyr * KYR_TO_S
    D_nlld_min = (1.0 / 3.0) * c_NLLD * C_LIGHT * v_ti_1e4 * t_s
    D_nld_100 = (c_K_PZ**2 * C_LIGHT * v_A_15**2 * t_s**2) / (12.0 * r_g_cm(100.0, 1.5))
    D_nld_1 = (c_K_PZ**2 * C_LIGHT * v_A_15**2 * t_s**2) / (12.0 * r_g_cm(1.0, 1.5))
    M_crit_100 = np.sqrt((np.sqrt(100.0 * PC_TO_CM * r_g_cm(100.0, 1.5)) / (v_A_15 * t_s)) * np.log(2.0))
    M_crit_1 = np.sqrt((np.sqrt(100.0 * PC_TO_CM * r_g_cm(1.0, 1.5)) / (v_A_15 * t_s)) * np.log(10.0))
    D_1TeV_ref = D_HALO_100 * (0.01)**(1.0 / 3.0)
    print(f"  {pname:15s} ({tau_kyr:5.1f} kyr): D_NLLD>={D_nlld_min:.2e} ({D_nlld_min/D_HALO_100:4.1f}x D100, {D_nlld_min/D_1TeV_ref:4.1f}x D1) | D_NLD(100,1 TeV)>=[{D_nld_100:.2e}, {D_nld_1:.2e}] | M_A,crit(100,1)=[{M_crit_100:.3f}, {M_crit_1:.3f}]")
    if pname == "Geminga":
        assert D_nlld_min > 6.0e28 and D_nld_1 > 7.0e29

# 5C. Conservative k-space cascade PDE solver (Pair-driven vs ML22 1D+protons vs SNR top-down)
def solve_kspace_pde(mode="pair", vol="3D", snr_protons=False, nlld=False, fg=False,
                     eta_pair=0.10, L_max_pc=3.5, W_snr_0=1.0, B_uG=1.5, n_i=0.05):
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

    L_0 = Edot_gem * (1.0 + 342.0 / 10.0)**2
    Eg_n = np.geomspace(1e-3, 1e3, 800)
    norm_e = np.trapezoid((Eg_n**0.2) * np.exp(-Eg_n / 100.0), np.log(Eg_n))
    eta_lnE = eta_pair * (E_k**0.2) * np.exp(-E_k / 100.0) / norm_e

    Ep_n = np.geomspace(1e-3, 1e4, 800)
    norm_p = np.trapezoid((Ep_n**(-0.2)) * np.exp(-Ep_n / 1000.0), np.log(Ep_n))
    f_lnE_p = (E_k**(-0.2)) * np.exp(-E_k / 1000.0) / norm_p
    E_p_tot = 0.2 * 1e51
    t_rel_p = 10.0 * KYR_TO_S

    Et15, bt15, _ = cooling_tables[1.5]
    t_c_k = np.exp(np.interp(np.log(E_k), np.log(Et15), np.log(Et15 / bt15)))
    G_fg = v_A * np.sqrt(k / (100.0 * PC_TO_CM)) * 0.09 if fg else np.zeros_like(k)

    t, t_end, it = 0.0, 342.0 * KYR_TO_S, 0
    while t < t_end and it < 200000:
        it += 1
        Pi = c_K_PZ * v_A * k * (W**1.5)
        dt_cfl = 0.35 * dx / max(np.max(1.5 * c_K_PZ * v_A * k * np.sqrt(W)), 1e-30)
        G_tot = (c_NLLD * k * v_ti_1e4 * W if nlld else 0.0) + G_fg
        dt_diss = 0.25 / max(np.max(G_tot), 1e-30)
        dt = min(dt_cfl, dt_diss, 0.05 * (10.0 * KYR_TO_S + t), t_end - t)

        Pi_l = np.empty_like(Pi)
        Pi_l[0] = 0.0
        Pi_l[1:] = Pi[:-1]
        dPi = (Pi - Pi_l) / dx

        S_cr = 0.0
        if mode == "pair":
            L_t = L_0 / (1.0 + t / (10.0 * KYR_TO_S))**2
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

print("\nConservative k-space cascade PDE evolution to t = 342 kyr (Geminga, B = 1.5 uG):")
for lbl, kw in [
    ("3D pairs ONLY (eta=100%, NO NLLD/FG)",      dict(mode="pair", vol="3D", snr_protons=False, nlld=False, eta_pair=1.00)),
    ("1D pairs ONLY (eta=10%, NO NLLD/FG)",       dict(mode="pair", vol="1D", snr_protons=False, nlld=False, eta_pair=0.10)),
    ("ML22: 1D + PeV SNR protons (NO NLLD/FG)",   dict(mode="pair", vol="1D", snr_protons=True,  nlld=False, eta_pair=0.10)),
    ("ML22 + NLLD ON",                            dict(mode="pair", vol="1D", snr_protons=True,  nlld=True,  eta_pair=0.10)),
    ("3D + PeV SNR protons (NO NLLD/FG)",         dict(mode="pair", vol="3D", snr_protons=True,  nlld=False, eta_pair=0.10)),
    ("SNR top-down cascade (L_max=3.5 pc, noNLLD)", dict(mode="snr", L_max_pc=3.5, W_snr_0=1.0, nlld=False)),
    ("SNR top-down cascade (L_max=3.5 pc, +NLLD)",  dict(mode="snr", L_max_pc=3.5, W_snr_0=1.0, nlld=True)),
]:
    Dv, slp = solve_kspace_pde(**kw)
    print(f"  {lbl:44s}: D(1, 10, 100 TeV)=[{Dv[0]:.2e}, {Dv[1]:.2e}, {Dv[2]:.2e}], delta={slp:+.3f}")
    if "3D pairs ONLY" in lbl:
        assert Dv[2] > 1.5e30
    if "noNLLD" in lbl:
        assert abs(slp - 1.0 / 3.0) < 0.01

# 5D. Proper-motion displacement vs Cioffi, McKee & Bertschinger (1988) SNR radius
def R_SNR_CMB88(t_kyr, n0):
    t_pds = 13.3 * (n0**(-4.0 / 7.0))
    R_pds = 14.0 * (n0**(-3.0 / 7.0))
    if t_kyr < t_pds:
        return R_pds * (t_kyr / t_pds)**0.4
    return R_pds * ((4.0 / 3.0) * (t_kyr / t_pds) - 1.0 / 3.0)**0.3

print("\nProper-motion displacement vs radiative SNR radius (Cioffi et al. 1988, E51=1):")
for pname, tau_kyr, v_T in [("Geminga", 342.0, 211.0), ("Monogem", 111.0, 60.0), ("PSR J0248+6021", 62.4, 500.0)]:
    dx = (v_T * 1e5 * tau_kyr * KYR_TO_S) / PC_TO_CM
    rs = [R_SNR_CMB88(tau_kyr, n0) for n0 in [0.01, 0.05, 0.1, 1.0]]
    n0_crit = optimize.brentq(lambda n: R_SNR_CMB88(tau_kyr, n) - dx, 1e-4, 1e3) if dx > R_SNR_CMB88(tau_kyr, 1e3) else np.inf
    print(f"  {pname:15s}: disp={dx:5.1f} pc | R_SNR(n0=0.01,0.05,0.1,1.0)=[{rs[0]:.1f}, {rs[1]:.1f}, {rs[2]:.1f}, {rs[3]:.1f}] pc | n0_max={n0_crit:.3f} cm^-3")
    if pname == "Geminga":
        assert dx > rs[2] and dx < rs[1]

# 5E. Surviving Hybrid Sub-Alfvenic SNR-Cavity Benchmark
P1_sc_R4 = 1.0 - np.cos(np.arcsin(np.sqrt(3.0 / (D_ISM_100 / (D_HALO_100 / 2.0) - 1.0))))
print("\nSurviving Hybrid Sub-Alfvenic SNR-Cavity Benchmarks (n_i = 0.05 cm^-3):")
for B0, M_A, L_max in [(2.0, 0.50, 10.0), (2.0, 0.45, 15.0), (1.5, 0.48, 12.0)]:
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
    assert W_res < 0.05 and lam_pc < L_max and tau_h > 342.0 and B_syn15 < 1.6 and 3.5e27 < D_perp < 7.6e27
    print(f"  B0={B0:.1f} uG, M_A={M_A:.2f}, L_max={L_max:4.1f} pc: S_par={S_par:4.1f}, D_par={D_par:.2e}, D_perp={D_perp:.2e}, "
          f"k_res/k_min={k_rat:4.1f}, W_res={W_res:.4f}, lam_par={lam_pc:.2f} pc, tau_hydro={tau_h:.0f} kyr, "
          f"B_syn(15deg)={B_syn15:.2f} uG, phi_max(R<=4)={phi_m4:.1f} deg (P1 gain={P1_hyb/P1_sc_R4:.1f}x)")


# ======================================================================
# SECTION 6: Energy-Resolved Klein-Nishina Gamma-Ray Morphology (0.02-100 TeV)
# ======================================================================
print("\n" + "=" * 78)
print("SECTION 6: Klein-Nishina Energy-Resolved Gamma-Ray Morphology (Geminga, 0.02-100 TeV)")
print("=" * 78)

Et15, bt15, tt15 = cooling_tables[1.5]
dlnE_15 = np.diff(np.log(Et15))
Ee_grid = np.geomspace(0.05, 600.0, 48)
Eg_list = [0.02, 0.1, 1.0, 5.0, 20.0, 50.0, 100.0]
# Precompute BG70 IC emissivity matrix (len(Eg_list), len(Ee_grid))
IC_MAT = np.array([[dN_dt_dEgamma_BG70(Ee, Eg) for Ee in Ee_grid] for Eg in Eg_list])

def compute_gamma_morphology(D_func, prop_type="diffusive", R_boundary_pc=None):
    d_cm = 250.0 * PC_TO_CM
    th_deg = np.geomspace(0.05, 15.0, 50)
    b_cm = d_cm * np.deg2rad(th_deg)
    D_t = np.array([D_func(E) for E in Et15])
    yD = Et15 * D_t / bt15
    I_D_top = np.zeros_like(Et15)
    I_D_top[:-1] = np.cumsum((0.5 * (yD[:-1] + yD[1:]) * dlnE_15)[::-1])[::-1]

    N_col = np.zeros((len(Ee_grid), len(b_cm)))
    zg, wz = np.polynomial.legendre.leggauss(12)
    pg, wp = np.polynomial.legendre.leggauss(20)
    psi = 0.25 * np.pi * (pg + 1.0)
    wpsi = 0.25 * np.pi * wp
    n_arr = np.arange(1, 25)
    n_pi = n_arr * np.pi

    for ie, Ee in enumerate(Ee_grid):
        t_E = np.interp(Ee, Et15, tt15)
        b_E = np.interp(Ee, Et15, bt15)
        I_D_E = np.interp(Ee, Et15, I_D_top)
        dt_max = min(t_E, 342.0 * KYR_TO_S)
        dt_g = np.geomspace(1e-3 * KYR_TO_S, dt_max * 0.998, 42)
        col_sum = np.zeros_like(b_cm)
        for it, dt in enumerate(dt_g):
            E0 = np.interp(t_E - dt, tt15[::-1], Et15[::-1])
            b0 = np.interp(E0, Et15, bt15)
            I_D_0 = np.interp(E0, Et15, I_D_top)
            lam2 = max(4.0 * (I_D_E - I_D_0), 1e10)
            Dbar = lam2 / (4.0 * dt)
            t_inj = 342.0 - dt / KYR_TO_S
            w_t = ((1.0 + 342.0 / 10.0) / (1.0 + t_inj / 10.0))**2 * (E0**(-1.8)) * np.exp(-E0 / 100.0) * (b0 / b_E)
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
        c155 = float(np.interp(1.0, th_deg, cn) / max(np.interp(5.5, th_deg, cn), 1e-12))
        out.append((Eg, th68, c13, c155))
    return out

morph_models = [
    ("M1a: 1-Zone Kolmogorov (D100=4.5e27, d=1/3)",  lambda E: 4.5e27 * (E / 100.0)**(1.0 / 3.0), "diffusive", None),
    ("M1b: 2-Zone SNR Cavity (R_SNR=50 pc, d=1/3)",  lambda E: 4.5e27 * (E / 100.0)**(1.0 / 3.0), "diffusive", 50.0),
    ("M2:  Isotropic Causal Juttner (D_ISM, d=1/3)", lambda E: D_ISM_100 * (E / 100.0)**(1.0 / 3.0), "juttner", None),
    ("M3a: Relic NLLD Ceiling (D=6.14e28, d=0)",     lambda E: 6.14e28, "diffusive", None),
    ("M3b: Relic Local NLD (D100=7.58e27, d=-1)",    lambda E: 7.58e27 * (E / 100.0)**(-1.0), "diffusive", None),
    ("M4:  Aniso Single-Cell + YL08 FLRW (L_c=100)", lambda E: (0.2**4) * min(D_ISM_100 * (E / 100.0)**(1.0 / 3.0), (1.0 / 3.0) * C_LIGHT * 100.0 * PC_TO_CM), "diffusive", None),
]

slopes_summary = {}
for mname, Dfn, ptype, Rb in morph_models:
    rows = compute_gamma_morphology(Dfn, ptype, Rb)
    th68_arr = [r[1] for r in rows]
    c13_20 = rows[4][2]
    th68_20 = rows[4][1]
    s_1_20 = np.log(th68_arr[4] / th68_arr[2]) / np.log(20.0)
    s_5_50 = np.log(th68_arr[5] / th68_arr[3]) / np.log(10.0)
    slopes_summary[mname[:3]] = (th68_20, c13_20, s_1_20, s_5_50)
    print(f"  {mname:46s}: th68(0.1,1,20,100 TeV)=[{th68_arr[1]:5.2f}, {th68_arr[2]:5.2f}, {th68_arr[4]:5.2f}, {th68_arr[6]:5.2f}] deg | "
          f"C1/3(20)={c13_20:.3f} | slopes [1-20]={s_1_20:+.3f}, [5-50]={s_5_50:+.3f}")

# Assert clean separation of morphological discriminants across all models
assert slopes_summary["M1a"][2] < -0.15 and slopes_summary["M1b"][2] > -0.08
assert slopes_summary["M2:"][2] > -0.02 and slopes_summary["M2:"][0] > 10.5
assert slopes_summary["M3a"][0] > 10.0 and slopes_summary["M3a"][1] < 0.18
assert slopes_summary["M3b"][3] < -0.28

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t0_wall:.1f} s.")
print("=" * 78)
