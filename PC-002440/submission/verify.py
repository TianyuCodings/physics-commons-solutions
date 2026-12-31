#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-002440 (PC-2440, Revision 1):
Quantum-gravitational corrections to late-time galaxy distribution power spectra.

Self-contained Python 3 + NumPy + SciPy script (no network access).
Reproduces every analytical identity, numerical ODE/quadrature result, table entry,
observability forecast, and assertion in submission/PC-002440/SOLUTION.md and CHANGES.md.

Key revisions addressed in full:
  1. Consistent dynamical background evolution eps(N), delta(N), H(N), z(N) to the
     exact end of inflation (eps = 1) for Starobinsky R^2, BK18-saturating alpha-attractor
     E-model, and monomial cross-checks, plus intermediate cutoffs (eps = 0.01, 0.10),
     exact super-horizon integral theorem, and full propagation to tables, Fisher bounds,
     and CMB quadrupole.
  2. Rigorous evaluation of the post-inflationary WDW correction kappa*H_pert/V and
     Delta_zeta through oscillatory reheating, matter-like reheating (w=0), super-horizon
     radiation domination (w=1/3), horizon re-entry (c_s k eta ~ 1), and late-time matter
     domination (z=1) in BOTH the Mukhanov-Sasaki (v, Pi_v) basis and the physical
     curvature (zeta, pi_zeta) basis (including exact closed-form rational de Sitter
     solution delta_dS^(zeta) = -3/4), separating O(hbar^0) classical homogeneous
     backreaction from genuine O(hbar*G) quantum-gravitational suppression.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import exp1, expi, gamma as gamma_fn, hankel2, spherical_jn

t_start = time.time()

# ==============================================================================
# MODULE 1: COSMOLOGICAL PARAMETERS, EXACT INFLATIONARY BACKGROUNDS, & DISTANCES
# ==============================================================================
h = 0.6736
H0_km_s_Mpc = 67.36
c_km_s = 299792.458
H0_Mpc = H0_km_s_Mpc / c_km_s           # 2.246888e-4 Mpc^-1
ombh2 = 0.02237
omch2 = 0.1200
Om_b = ombh2 / h**2                     # 0.049302
Om_c = omch2 / h**2                     # 0.264470
Om_m = Om_b + Om_c                      # 0.313772
T_cmb = 2.7255
Theta27 = T_cmb / 2.7
N_eff = 3.046
Om_gamma_h2 = 2.469e-5 * (T_cmb / 2.725)**4
Om_r_h2 = Om_gamma_h2 * (1.0 + 0.2271 * N_eff)
Om_r = Om_r_h2 / h**2                   # 9.212e-5 (check printed value)
Om_L = 1.0 - Om_m - Om_r

ln10_10_As = 3.044
As = math.exp(ln10_10_As) * 1e-10       # 2.098903e-9
ns = 0.9649
k_pivot = 0.05                          # Mpc^-1
z_rec = 1089.92                         # Planck 2018 Table 2 (z_*)

# Fundamental constants (CODATA / PDG, natural units hbar = c = 1)
M_Pl_GeV = 2.435323e18                  # (8 pi G)^{-1/2}
m_P_GeV = math.sqrt(6.0) * M_Pl_GeV     # sqrt(3/(4 pi G)) = 5.965300e18 GeV
kappa_GeV_m2 = 1.0 / (m_P_GeV**2)       # 4 pi G / 3 = 2.810186e-38 GeV^-2
l_P_m = 1.616255e-35                    # m
Mpc_to_m = 3.0856775814913673e22        # m
GeV_to_invm = 1.0 / 1.973269804e-16     # 1 GeV = 5.06773e15 m^-1
H0_GeV = H0_Mpc / (Mpc_to_m * GeV_to_invm)

N_star = 55.0

# Exact single-field Klein-Gordon + Friedmann background solver (M_Pl = 1 units)
# Families:
#   - E-model alpha-attractor (Carrasco, Kallosh & Linde 2015, arXiv:1506.01708):
#       V(phi) = V_0 * (1 - exp(-sqrt(2/(3*alpha)) * phi))^2
#       alpha = 1 gives exact Starobinsky R^2 inflation;
#       alpha = 20.8780 saturates BK18 r_* = 0.03600 at N_* = 55.
#   - Monomial V(phi) = V_0 * phi^p (cross-checks p = 2/3, p = 2).
def solve_bg_model(model="emodel", param=1.0, N_star_target=55.0):
    if model == "emodel":
        alpha_attr = param
        beta = math.sqrt(2.0 / (3.0 * alpha_attr))
        rhs_x = 4.0 * 140.0 / (3.0 * alpha_attr) + 2.0
        x0 = math.log(rhs_x + math.log(rhs_x + 10.0) + 5.0)
        phi_start = x0 / beta
        def V_norm(phi): return (1.0 - math.exp(-beta * phi))**2
        def dlnV(phi):
            ex = math.exp(-beta * phi)
            return 2.0 * beta * ex / (1.0 - ex)
        def ddlnV(phi):
            ex = math.exp(-beta * phi)
            return -2.0 * (beta**2) * ex / ((1.0 - ex)**2)
    elif model == "monomial":
        p_pow = param
        phi_start = math.sqrt(2.0 * p_pow * 140.0)
        def V_norm(phi): return phi**p_pow
        def dlnV(phi): return p_pow / phi
        def ddlnV(phi): return -p_pow / (phi**2)
    else:
        raise ValueError(model)

    phiN_start = -dlnV(phi_start)

    def bg_rhs(N, y):
        phi, phiN = y
        eps = 0.5 * phiN**2
        if eps >= 2.999 or phi <= 1e-12:
            return [phiN, 0.0]
        return [phiN, -(3.0 - eps) * (phiN + dlnV(phi))]

    def ev_eps1(N, y):
        return 0.5 * y[1]**2 - 1.0
    ev_eps1.terminal = True
    ev_eps1.direction = 1

    sol = solve_ivp(bg_rhs, [0.0, 600.0], [phi_start, phiN_start],
                    method='DOP853', rtol=1e-13, atol=1e-15, events=ev_eps1, dense_output=True)
    N_end_raw = sol.t_events[0][0]
    N_piv_raw = N_end_raw - N_star_target
    assert N_piv_raw > 30.0

    phi_p, phiN_p = sol.sol(N_piv_raw)
    eps_p = 0.5 * phiN_p**2
    H2_raw_p = V_norm(phi_p) / (3.0 - eps_p)

    def bg_state(N):
        phi, phiN = sol.sol(N_piv_raw + N)
        eps = 0.5 * phiN**2
        dv = dlnV(phi)
        ddv = ddlnV(phi)
        phiNN = -(3.0 - eps) * (phiN + dv)
        delta = eps - phiNN / phiN
        eps2 = 2.0 * (eps - delta)
        phiNNN = (phiN * phiNN) * (phiN + dv) - (3.0 - eps) * (phiNN + ddv * phiN)
        ratio = phiNN / phiN
        d_ratio_dN = (phiNNN * phiN - phiNN**2) / (phiN**2)
        H_rel = math.sqrt((V_norm(phi) / (3.0 - eps)) / H2_raw_p)
        a_rel = math.exp(N)
        calH = a_rel * H_rel
        zpp_over_z = (calH**2) * ((1.0 - eps) * (1.0 + ratio) + (1.0 + ratio)**2 + d_ratio_dN)
        app_over_a = (calH**2) * (2.0 - eps)
        return {
            "phi": phi, "phiN": phiN, "eps": eps, "delta": delta, "eps2": eps2,
            "H": H_rel, "a": a_rel, "calH": calH,
            "zpp_over_z": zpp_over_z, "app_over_a": app_over_a,
            "ratio": ratio, "d_ratio_dN": d_ratio_dN,
        }
    return bg_state, sol, N_piv_raw, N_end_raw

bg_staro, sol_bg_staro, Npiv_staro, Nend_staro = solve_bg_model("emodel", 1.0, N_star)
al_BK18 = brentq(lambda al: 16.0 * solve_bg_model("emodel", al, N_star)[0](0.0)["eps"] - 0.036, 5.0, 25.0)
bg_BK18, sol_bg_BK18, Npiv_BK18, Nend_BK18 = solve_bg_model("emodel", al_BK18, N_star)
bg_phi23, _, _, _ = solve_bg_model("monomial", 2.0/3.0, N_star)
bg_phi2, _, _, _ = solve_bg_model("monomial", 2.0, N_star)

# Exact pivot observables
st0_staro = bg_staro(0.0)
eps_staro = st0_staro["eps"]                    # 2.27689e-4 (exact Klein-Gordon at N*=55)
delta_staro = st0_staro["delta"]                # -0.017322
r_staro = 16.0 * eps_staro                      # 3.64302e-3
ns_staro = 1.0 - 4.0 * eps_staro + 2.0 * delta_staro  # 0.964445
kappa_H2_staro = (math.pi**2 / 12.0) * r_staro * As   # 6.28887e-12
H_staro_GeV = math.sqrt(kappa_H2_staro) * m_P_GeV     # 1.4959e13 GeV

st0_BK18 = bg_BK18(0.0)
eps_BK18 = st0_BK18["eps"]                      # 2.25000e-3 (exact r=0.036)
delta_BK18 = st0_BK18["delta"]                  # -0.011920
r_BK18 = 16.0 * eps_BK18                        # 0.036000
ns_BK18 = 1.0 - 4.0 * eps_BK18 + 2.0 * delta_BK18     # 0.967160
kappa_H2_BK18 = (math.pi**2 / 12.0) * r_BK18 * As     # 6.21460e-11
H_BK18_GeV = math.sqrt(kappa_H2_BK18) * m_P_GeV       # 4.7026e13 GeV

# Leading-order SR Starobinsky values (for direct reconciliation with previous submission & reviewer check)
eps_staro_SR = 3.0 / (4.0 * N_star**2)          # 2.47934e-4
delta_staro_SR = -1.0 / N_star + 2.0 * eps_staro_SR
kappa_H2_staro_SR = (math.pi**2 / 12.0) * (16.0 * eps_staro_SR) * As
delta_BK18_prev = 0.5 * (ns - 1.0 + 4.0 * eps_BK18)   # -0.01305 (Planck ns=0.9649)

print("=" * 80)
print("MODULE 1: COSMOLOGY, EXACT INFLATIONARY BACKGROUNDS, & CONFORMAL DISTANCES")
print("=" * 80)
print(f"m_P = sqrt(3/(4pi G)) = {m_P_GeV:.5e} GeV, kappa = 1/m_P^2 = {kappa_GeV_m2:.5e} GeV^-2")
print(f"Planck 2018 LCDM: h={h}, Om_b={Om_b:.5f}, Om_c={Om_c:.5f}, Om_m={Om_m:.5f}, Om_r={Om_r:.4e}, Om_L={Om_L:.5f}")
print(f"  As={As:.5e}, ns={ns}, H0={H0_Mpc:.6e} Mpc^-1 = {H0_GeV:.4e} GeV")
print(f"Exact Starobinsky R^2 (E-model alpha=1, N*=55):")
print(f"  eps_*={eps_staro:.5e}, delta_*={delta_staro:+.5f}, r_*={r_staro:.5f}, ns_*={ns_staro:.5f}, "
      f"kappa*H_*^2={kappa_H2_staro:.5e}, H_*={H_staro_GeV:.4e} GeV")
print(f"Exact BK18-saturating E-model (alpha={al_BK18:.4f}, N*=55):")
print(f"  eps_*={eps_BK18:.5e}, delta_*={delta_BK18:+.5f}, r_*={r_BK18:.5f}, ns_*={ns_BK18:.5f}, "
      f"kappa*H_*^2={kappa_H2_BK18:.5e}, H_*={H_BK18_GeV:.4e} GeV")
print(f"Leading-SR Starobinsky reference: eps_*^SR={eps_staro_SR:.5e}, kappa*H_*^2={kappa_H2_staro_SR:.5e}")
assert abs(r_BK18 - 0.036) < 1e-7

# Exact conformal time & comoving distance via a-integration
def eta_of_a(a_val):
    val, _ = quad(lambda a: 1.0 / (H0_Mpc * math.sqrt(Om_r + Om_m * a + Om_L * a**4)),
                  0.0, a_val, epsrel=1e-12, epsabs=1e-15)
    return val

eta_0 = eta_of_a(1.0)
eta_rec = eta_of_a(1.0 / (1.0 + z_rec))
chi_rec = eta_0 - eta_rec
k_IR_hor = 1.0 / eta_0

def E_z(z):
    return math.sqrt(Om_r * (1.0 + z)**4 + Om_m * (1.0 + z)**3 + Om_L)

def chi_z(z):
    return eta_0 - eta_of_a(1.0 / (1.0 + z))

def H_conf_Mpc(z):
    return H0_Mpc * E_z(z) / (1.0 + z)

def Om_m_z(z):
    return Om_m * (1.0 + z)**3 / (E_z(z)**2)

print(f"Conformal times: eta_0 = {eta_0:.2f} Mpc, eta_rec = {eta_rec:.2f} Mpc, "
      f"chi_rec = {chi_rec:.2f} Mpc, k_IR = 1/eta_0 = {k_IR_hor:.5e} Mpc^-1")
assert abs(chi_rec - 13894.1) < 5.0
assert abs(eta_0 - 14174.6) < 5.0

# Exact LCDM linear growth factor D_MD(z) normalized to D=a in matter domination, and f = dlnD/dlna
def compute_growth(z_list):
    def rhs(lna, y):
        a = math.exp(lna)
        H2 = Om_m * a**(-3) + Om_L
        dlnH_dlna = -1.5 * Om_m * a**(-3) / H2
        omm_a = Om_m * a**(-3) / H2
        return [y[1], -(2.0 + dlnH_dlna) * y[1] + 1.5 * omm_a * y[0]]
    sol = solve_ivp(rhs, [math.log(1e-4), 0.0], [1e-4, 1e-4],
                    method='DOP853', rtol=1e-12, atol=1e-15, dense_output=True)
    D0 = sol.sol(0.0)[0]
    D_md, D_norm, f_vals = [], [], []
    for z in z_list:
        D_v, dD_v = sol.sol(-math.log(1.0 + z))
        D_md.append(D_v)
        D_norm.append(D_v / D0)
        f_vals.append(dD_v / D_v)
    return np.array(D_md), np.array(D_norm), np.array(f_vals), D0

z_euclid = [1.0, 1.2, 1.4, 1.65]
D_md_all, D_norm_all, f_all, D0_md = compute_growth([0.0] + z_euclid)
D_md_map = dict(zip([0.0] + z_euclid, D_md_all))
f_map = dict(zip([0.0] + z_euclid, f_all))
print("Linear growth (MD norm D=a at a<<1):")
for z in [0.0] + z_euclid:
    print(f"  z={z:4.2f}: D_MD={D_md_map[z]:.5f}, D(z)/D(0)={D_md_map[z]/D0_md:.5f}, "
          f"f(z)={f_map[z]:.5f}, calH={H_conf_Mpc(z):.5e} Mpc^-1, chi={chi_z(z):.1f} Mpc")

# Eisenstein & Hu (1998, astro-ph/9709112) full baryon+CDM transfer function & smooth no-wiggle T_nw
om0h2 = Om_m * h**2
fb = Om_b / Om_m
fc = Om_c / Om_m
z_eq_EH = 2.50e4 * om0h2 * (Theta27**(-4))
k_eq_EH = 7.46e-2 * om0h2 * (Theta27**(-2))
_b1_d = 0.313 * (om0h2**(-0.419)) * (1.0 + 0.607 * (om0h2**0.674))
_b2_d = 0.238 * (om0h2**0.223)
z_d_EH = 1291.0 * (om0h2**0.251) / (1.0 + 0.659 * (om0h2**0.828)) * (1.0 + _b1_d * (ombh2**_b2_d))
R_d_EH = 31.5 * ombh2 * (Theta27**(-4)) * (1000.0 / z_d_EH)
R_eq_EH = 31.5 * ombh2 * (Theta27**(-4)) * (1000.0 / z_eq_EH)
s_EH = (2.0 / (3.0 * k_eq_EH)) * math.sqrt(6.0 / R_eq_EH) * math.log(
    (math.sqrt(1.0 + R_d_EH) + math.sqrt(R_d_EH + R_eq_EH)) / (1.0 + math.sqrt(R_eq_EH)))
k_silk_EH = 1.6 * (ombh2**0.52) * (om0h2**0.73) * (1.0 + (10.4 * om0h2)**(-0.95))
_a1 = (46.9 * om0h2)**0.670 * (1.0 + (32.1 * om0h2)**(-0.532))
_a2 = (12.0 * om0h2)**0.424 * (1.0 + (45.0 * om0h2)**(-0.582))
alpha_c_EH = (_a1**(-fb)) * (_a2**(-fb**3))
_bb1 = 0.944 / (1.0 + (458.0 * om0h2)**(-0.708))
_bb2 = (0.395 * om0h2)**(-0.0266)
beta_c_EH = 1.0 / (1.0 + _bb1 * (fc**_bb2 - 1.0))
_y_EH = (1.0 + z_eq_EH) / (1.0 + z_d_EH)
_G_y = _y_EH * (-6.0 * math.sqrt(1.0 + _y_EH) + (2.0 + 3.0 * _y_EH) * math.log(
    (math.sqrt(1.0 + _y_EH) + 1.0) / (math.sqrt(1.0 + _y_EH) - 1.0)))
alpha_b_EH = 2.07 * k_eq_EH * s_EH * ((1.0 + R_d_EH)**(-0.75)) * _G_y
beta_node_EH = 8.41 * (om0h2**0.435)
beta_b_EH = 0.5 + fb + (3.0 - 2.0 * fb) * math.sqrt((17.2 * om0h2)**2 + 1.0)

def T_EH98(k_Mpc):
    k = np.asarray(k_Mpc, dtype=float)
    q = k / (13.41 * k_eq_EH)
    def T0_tilde(ac, bc):
        C = 14.2 / ac + 386.0 / (1.0 + 69.9 * (q**1.08))
        L = np.log(math.e + 1.8 * bc * q)
        return L / (L + C * q**2)
    f_cdm = 1.0 / (1.0 + (k * s_EH / 5.4)**4)
    T_c = f_cdm * T0_tilde(1.0, beta_c_EH) + (1.0 - f_cdm) * T0_tilde(alpha_c_EH, beta_c_EH)
    ks = k * s_EH
    s_tilde = s_EH / (1.0 + (beta_node_EH / ks)**3)**(1.0 / 3.0)
    x_s = k * s_tilde
    j0 = np.where(x_s < 1e-6, 1.0 - x_s**2 / 6.0, np.sin(x_s) / x_s)
    T_b = (T0_tilde(1.0, 1.0) / (1.0 + (ks / 5.2)**2)
           + alpha_b_EH / (1.0 + (beta_b_EH / ks)**3) * np.exp(-(k / k_silk_EH)**1.4)) * j0
    res = fb * T_b + fc * T_c
    return float(res) if np.ndim(k_Mpc) == 0 else res

def T_EH98_nw(k_Mpc):
    k = np.asarray(k_Mpc, dtype=float)
    s_nw = 44.5 * math.log(9.83 / om0h2) / math.sqrt(1.0 + 10.0 * (ombh2**0.75))
    alpha_gam = 1.0 - 0.328 * math.log(431.0 * om0h2) * fb + 0.38 * math.log(22.3 * om0h2) * fb**2
    Gamma_eff = Om_m * h * (alpha_gam + (1.0 - alpha_gam) / (1.0 + (0.43 * k * s_nw)**4))
    q = (k / h) * (Theta27**2) / Gamma_eff
    L0 = np.log(2.0 * math.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    res = L0 / (L0 + C0 * q**2)
    return float(res) if np.ndim(k_Mpc) == 0 else res

def P_zeta_0(k_Mpc):
    return (2.0 * math.pi**2 / k_Mpc**3) * As * (k_Mpc / k_pivot)**(ns - 1.0)

def P_mm_lin(k_Mpc, z, smooth=False):
    T_val = T_EH98_nw(k_Mpc) if smooth else T_EH98(k_Mpc)
    M_k = (2.0 / 5.0) * (k_Mpc**2 / (Om_m * H0_Mpc**2)) * T_val * D_md_map[z]
    return (M_k**2) * P_zeta_0(k_Mpc)

R8 = 8.0 / h
def _W_th(x):
    return 3.0 * (math.sin(x) - x * math.cos(x)) / (x**3) if x > 1e-4 else 1.0 - x**2 / 10.0

sig8_sq, _ = quad(lambda lnk: (math.exp(lnk)**3 / (2.0 * math.pi**2)) * P_mm_lin(math.exp(lnk), 0.0)
                  * (_W_th(math.exp(lnk) * R8)**2), math.log(1e-5), math.log(20.0), limit=300)
sig8 = math.sqrt(sig8_sq)
print(f"EH98 scales: z_eq={z_eq_EH:.1f}, k_eq={k_eq_EH:.5f} Mpc^-1, z_d={z_d_EH:.1f}, "
      f"s={s_EH:.2f} Mpc, k_Silk={k_silk_EH:.4f} Mpc^-1, sigma_8(0)={sig8:.4f}")
assert abs(T_EH98(1e-6) - 1.0) < 1e-7 and 0.80 < sig8 < 0.85

# ==============================================================================
# MODULE 2: PRIMORDIAL CANONICAL WDW SCHEMES, RUNNING-EPS(N) UNITARY EXTENSION,
#           AND EXACT CURVATURE ZETA-BASIS THEOREM (ADDRESSES REQUEST 1)
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 2: PRIMORDIAL WDW — RUNNING eps(N) TO eps=1 & EXACT ZETA-BASIS THEOREM")
print("=" * 80)

def om0_sr(xi, gam):
    nu = 1.5 + gam
    if isinstance(xi, (int, float, np.floating)) and xi < 1e-2:
        x2 = 0.5 * xi
        s_p = sum(((-1)**m) * (x2**(2*m)) / (math.factorial(m) * gamma_fn(nu + 1 + m)) for m in range(6))
        s_m = sum(((-1)**m) * (x2**(2*m)) / (math.factorial(m) * gamma_fn(-nu + 1 + m)) for m in range(6))
        s_p1 = sum(((-1)**m) * (x2**(2*m)) / (math.factorial(m) * gamma_fn(nu + m)) for m in range(6))
        s_m1 = sum(((-1)**m) * (x2**(2*m)) / (math.factorial(m) * gamma_fn(-nu + 2 + m)) for m in range(6))
        ep = np.exp(1j * math.pi * nu)
        h_nu_sc = ep * (x2**(2*nu)) * s_p - s_m
        h_num1_sc = ep * (x2**(2*nu - 1.0)) * s_p1 + x2 * s_m1
        im_om0 = (1j * ((0.5 - nu) / xi + h_num1_sc / h_nu_sc)).imag
        re_om0 = (math.sin(math.pi * nu)**2) * (2.0**(-2.0 - 2.0*gam)) * (xi**(2.0 + 2.0*gam)) / (math.pi * (abs(h_nu_sc)**2))
        return re_om0 + 1j * im_om0
    return 1j * ((0.5 - nu) / xi + hankel2(nu - 1.0, xi) / hankel2(nu, xi))

# 2A. Exact CK21 de Sitter verification + constant-(eps,delta) diagnostic (restricted to |alpha_SR*N| << 1!)
def gamma_ck21(xi):
    eta = -xi
    return (eta * (4j * eta**2 + 4 * eta + 1j) * np.exp(4j * np.arctan(eta)) / (6.0 * (eta**2 + 1.0)**2)
            - 8.0 * eta**4 * exp1(4j * xi) * np.exp(-4j * (eta - np.arctan(eta))) / (3.0 * (eta**2 + 1.0)**2))

def om1_ck21(xi):
    eta = -xi
    pref = np.exp(2j * np.arctan(eta)) * eta**2 / (eta + 1j)
    return pref * ((10j + 6 * eta - 3j * eta**2) / (2.0 * (eta - 1j) * (eta + 1j))
                   - 4.0 * exp1(4j * xi) * np.exp(-4j * eta) / (eta + 1j)
                   - 2.0 * exp1(2j * xi) * np.exp(-2j * eta) / (eta - 1j))

def solve_unitary_const_sr(eps, delta, N_list, c_V=11.0/3.0, tensor=False):
    gam = eps if tensor else (2.0 * eps - delta)
    nu = 1.5 + gam
    inv_V_pref = 1.0 / (1.0 + c_V * eps)

    def rhs_imag(t, Y):
        z = 1.0 - 1j * t
        Ga, Om1 = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3]
        Om0 = om0_sr(z, gam)
        om2 = 1.0 - (nu**2 - 0.25) / (z**2)
        inv_V = inv_V_pref * (z**(4.0 + 2.0 * eps))
        dGa = 4.0 * Om0 * Ga + 0.5 * inv_V * (Om0**2 - om2)**2
        dOm1 = 2.0 * Om0 * Om1 - 3.0 * Ga - 1.5 * inv_V * Om0 * (Om0**2 - om2)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]

    sol1 = solve_ivp(rhs_imag, [20.0, 0.0], [0.0, 0.0, 0.0, 0.0], method='DOP853', rtol=1e-13, atol=1e-15)
    Ga_1, Om1_1 = sol1.y[0, -1] + 1j * sol1.y[1, -1], sol1.y[2, -1] + 1j * sol1.y[3, -1]
    p4, p2, p1, alpha_sr = 4.0 + 4.0 * gam, 2.0 + 2.0 * gam, 1.0 + 2.0 * eps, 2.0 * (gam - eps)

    def rhs_N(N, Y):
        gR, gI, wR, wI = Y
        xi = math.exp(-N)
        Om0 = om0_sr(xi, gam)
        Re0, Im0 = Om0.real, Om0.imag
        xi_Re0, xi_Im0 = xi * Re0, xi * Im0
        D_R = (xi_Re0**2 - xi_Im0**2) - xi**2 + (nu**2 - 0.25)
        D_I = 2.0 * xi_Re0 * xi_Im0
        Re0_sc = Re0 * math.exp(p2 * N)
        D_I_sc = 2.0 * Re0_sc * xi_Im0
        ex_sr = math.exp(alpha_sr * N)
        dgR = (p4 + 4.0 * xi_Im0) * gR + (4.0 * Re0_sc * ex_sr) * gI + inv_V_pref * D_R * D_I_sc * ex_sr
        dgI = (p1 + 4.0 * xi_Im0) * gI - (4.0 * Re0_sc * math.exp((p1 - p4 - p2 - 1.0) * N)) * gR - 0.5 * inv_V_pref * (D_R**2 - D_I**2)
        dwR = (p2 + 2.0 * xi_Im0) * wR + (2.0 * xi_Re0) * wI - (3.0 * ex_sr) * gI - 1.5 * inv_V_pref * ex_sr * (xi_Re0 * D_I + xi_Im0 * D_R)
        dwI = (p2 + 2.0 * xi_Im0) * wI - (2.0 * xi_Re0) * wR + (3.0 * math.exp((-p2 - 1.0) * N)) * gR + 1.5 * inv_V_pref * ex_sr * (xi_Re0 * D_R - xi_Im0 * D_I)
        return [dgR, dgI, dwR, dwI]

    sol2 = solve_ivp(rhs_N, [0.0, max(N_list)], [Ga_1.real, Ga_1.imag, Om1_1.real, Om1_1.imag],
                     t_eval=N_list, method='DOP853', rtol=1e-12, atol=1e-14)
    out = {}
    for idx, N in enumerate(N_list):
        gR, gI, wR, wI = sol2.y[:, idx]
        Re0_sc = om0_sr(math.exp(-N), gam).real * math.exp(p2 * N)
        out[N] = (-wR / Re0_sc - 1.5 * gR / (Re0_sc**2), -wR / Re0_sc, -1.5 * gR / (Re0_sc**2))
    return out, Ga_1, Om1_1

res_dS, Ga1_dS, Om1_dS = solve_unitary_const_sr(0.0, 0.0, [0.0, 55.0, 60.0])
err_Ga1 = abs(Ga1_dS - gamma_ck21(1.0)) / abs(gamma_ck21(1.0))
err_Om1 = abs(Om1_dS - om1_ck21(1.0)) / abs(om1_ck21(1.0))
ck21_asymp_60 = 4.0 - 2.0 * np.euler_gamma - 2.0 * math.log(2.0) + 2.0 * 60.0
err_dS_60 = abs(res_dS[60.0][0] - ck21_asymp_60)
print(f"2A. CK21 de Sitter check: err(Ga,1)={err_Ga1:.2e}, err(Om1,1)={err_Om1:.2e}, |del(60)-asymp|={err_dS_60:.2e}")
assert err_Ga1 < 1e-12 and err_Om1 < 1e-12 and err_dS_60 < 1e-10

# Frozen-(eps,delta) diagnostic (reproducing previous submission's 366.683 & 301.787 for transparent comparison)
res_frozen_staro, _, _ = solve_unitary_const_sr(eps_staro_SR, delta_staro_SR, [0.0, 55.0])
res_frozen_BK18, _, _ = solve_unitary_const_sr(eps_BK18, delta_BK18_prev, [0.0, 55.0])
res_blue_const, _, _ = solve_unitary_const_sr(0.005, 0.02, [0.0, 55.0])
print(f"    Restricted constant-(eps,delta) diagnostic (valid ONLY for |eps2*N|<<1, NOT N=55!):")
print(f"      Frozen Starobinsky(SR) N=55: {res_frozen_staro[55.0][0]:.3f}; Frozen BK18 N=55: {res_frozen_BK18[55.0][0]:.3f}; Blue-tilted (0.005,0.02): {res_blue_const[55.0][0]:.3f}")
assert abs(res_frozen_staro[55.0][0] - 366.683) < 0.01 and abs(res_frozen_BK18[55.0][0] - 301.787) < 0.01

# 2B. Exact running-background unitary Faddeev-Popov WDW ODE solver (all the way to eps = 1!)
def solve_wdw_vbasis_exact(bg_state, N_end=55.0, clock="BKK", tensor=False, k_ratio=1.0, N_pre=1.0):
    N_exit = brentq(lambda N: bg_state(N)["calH"] - k_ratio, math.log(k_ratio) - 2.0, math.log(k_ratio) + 2.0)
    st_exit = bg_state(N_exit)
    eps_exit, H_exit = st_exit["eps"], st_exit["H"]

    def get_Z_dlnZ(st):
        if tensor:
            return st["a"], 1.0
        return st["a"] * math.sqrt(st["eps"] / eps_exit), 1.0 + 0.5 * st["eps2"]

    def rhs(N, Y):
        uR, uI, gR, gI, wR, wI = Y
        st = bg_state(N)
        calH, a, eps = st["calH"], st["a"], st["eps"]
        Z, dlnZ = get_Z_dlnZ(st)
        om2_c = (k_ratio / calH)**2 - ((st["app_over_a"] if tensor else st["zpp_over_z"]) / (calH**2))
        f_V = (1.0 - eps / 3.0) if clock == "BKK" else 1.0
        Z2_a2 = 1.0 if tensor else (eps / eps_exit)
        Rc = uR / (Z * Z * calH)
        Ac = (Rc**2) - (uI**2) - om2_c
        Bc = 2.0 * Rc * uI
        duR = 2.0 * (uI + dlnZ) * uR
        duI = -Ac - (1.0 - eps) * uI
        dgR = 4.0 * (uI + dlnZ) * gR + 4.0 * uR * Z2_a2 * gI + 2.0 * uR * uI * Ac * (Z2_a2 / f_V)
        dgI = (4.0 * uI + 1.0 + eps) * gI - 4.0 * (Rc**2) * gR / (uR * Z2_a2) - (Ac**2 - Bc**2) / (2.0 * f_V)
        dwR = 2.0 * (uI + dlnZ) * wR + 2.0 * uR * (wI / (a**2)) - 3.0 * Z2_a2 * gI \
              - (1.5 / f_V) * (uR * Bc / (a * a * calH) + uI * Ac * Z2_a2)
        fac_wI = (1.0 / (Z * calH))**2 / Z2_a2
        dwI = (2.0 * uI + 1.0 + eps) * wI + (-2.0 * uR * wR + 3.0 * gR) * fac_wI \
              + (1.5 / f_V) * (Rc * Ac - uI * Bc) / calH
        return [duR, duI, dgR, dgI, dwR, dwI]

    N_match = N_exit - N_pre
    st_m = bg_state(N_match)
    eps_m = st_m["eps"]
    calH_m = st_m["calH"]
    # Exact slow-roll conformal time -eta_m = 1 / ((1 - eps_m) * calH_m) and instantaneous nu_m
    xi_m = k_ratio / ((1.0 - eps_m) * calH_m)
    zpp_c = (st_m["app_over_a"] if tensor else st_m["zpp_over_z"]) / (calH_m**2)
    nu_m = math.sqrt(0.25 + zpp_c / ((1.0 - eps_m)**2))
    gam_m = nu_m - 1.5
    fV_m = (1.0 - eps_m / 3.0) if clock == "BKK" else 1.0
    inv_V_pref = ((1.0 - eps_m)**4) / fV_m

    def rhs_imag(t, Y):
        z = xi_m - 1j * t
        Ga_b, Om1_b = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3]
        Om0_b = om0_sr(z, gam_m)
        om2_b = 1.0 - (nu_m**2 - 0.25) / (z**2)
        inv_V_b = inv_V_pref * (z**4) * ((z / xi_m)**(2.0 * eps_m / (1.0 - eps_m)))
        dGa = 4.0 * Om0_b * Ga_b + 0.5 * inv_V_b * (Om0_b**2 - om2_b)**2
        dOm1 = 2.0 * Om0_b * Om1_b - 3.0 * Ga_b - 1.5 * inv_V_b * Om0_b * (Om0_b**2 - om2_b)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]

    sol_ic = solve_ivp(rhs_imag, [20.0, 0.0], [0.0, 0.0, 0.0, 0.0], method='DOP853', rtol=1e-12, atol=1e-14)
    Ga_b = sol_ic.y[0, -1] + 1j * sol_ic.y[1, -1]
    Om1_b = sol_ic.y[2, -1] + 1j * sol_ic.y[3, -1]
    Om0_b = om0_sr(xi_m, gam_m)
    Om0_m = k_ratio * Om0_b
    Ga_m = (st_m["H"]**2 / k_ratio) * Ga_b
    Om1_m = (st_m["H"]**2 / (k_ratio**2)) * Om1_b
    Z_m, _ = get_Z_dlnZ(st_m)
    Y0 = [Om0_m.real * Z_m**2, Om0_m.imag / calH_m,
          Ga_m.real * Z_m**4, Ga_m.imag * st_m["a"] / st_m["H"],
          Om1_m.real * Z_m**2, Om1_m.imag * st_m["a"] / st_m["H"]]
    sol = solve_ivp(rhs, [N_match, N_end], Y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True)

    def eval_d(N):
        uR, uI, gR, gI, wR, wI = sol.sol(N)
        t_om1 = -wR / uR
        t_ga = -1.5 * gR / (uR**2)
        d_raw = t_om1 + t_ga
        scale = (k_ratio**3) / (H_exit**2)
        # Excess kurtosis gamma_2 = <v^4>/<v^2>^2 - 3 = -3*kappa*Re(Gamma)/R^2 = 2 * t_ga (in kappa units)
        return d_raw * scale, d_raw, t_om1 * scale, t_ga * scale, 2.0 * t_ga * scale
    return sol, eval_d, N_exit

print("\n2B. Exact Running-Background Unitary WDW (v-basis) up to eps = 1 (N* = 55):")
# Reviewer's leading-rate check for Starobinsky eps_SR(N) = 3/(4*(55-N)^2):
d_rev_01 = 2.0 * N_star**2 * (1.0 / math.sqrt(3.0 / 0.04) - 1.0 / N_star)
d_rev_10 = 2.0 * N_star**2 * (1.0 / math.sqrt(3.0 / 0.40) - 1.0 / N_star)
d_rev_100 = 2.0 * N_star**2 * (1.0 / math.sqrt(3.0 / 4.00) - 1.0 / N_star)
print(f"    Reviewer leading-rate check [2*eps_SR/eps_*]: eps=0.01 -> {d_rev_01:.2f}, eps=0.10 -> {d_rev_10:.2f}, eps=1 -> {d_rev_100:.2f}")
assert abs(d_rev_01 - 588.59) < 0.1 and abs(d_rev_10 - 2099.15) < 0.1

# Run full exact ODEs for all 4 single-field models
N_staro_01 = brentq(lambda N: bg_staro(N)["eps"] - 0.01, 0.0, N_star)
N_staro_10 = brentq(lambda N: bg_staro(N)["eps"] - 0.10, 0.0, N_star)
N_BK18_01 = brentq(lambda N: bg_BK18(N)["eps"] - 0.01, 0.0, N_star)
N_BK18_10 = brentq(lambda N: bg_BK18(N)["eps"] - 0.10, 0.0, N_star)

_, ev_staro_bkk, _ = solve_wdw_vbasis_exact(bg_staro, N_star, clock="BKK", N_pre=1.0)
_, ev_staro_ac, _  = solve_wdw_vbasis_exact(bg_staro, N_star, clock="a",   N_pre=1.0)
_, ev_staro_T, _   = solve_wdw_vbasis_exact(bg_staro, N_star, clock="BKK", tensor=True, N_pre=1.0)
_, ev_staro_Ta, _  = solve_wdw_vbasis_exact(bg_staro, N_star, clock="a",   tensor=True, N_pre=1.0)

_, ev_BK18_bkk, _  = solve_wdw_vbasis_exact(bg_BK18,  N_star, clock="BKK", N_pre=1.0)
_, ev_BK18_ac, _   = solve_wdw_vbasis_exact(bg_BK18,  N_star, clock="a",   N_pre=1.0)
_, ev_BK18_T, _    = solve_wdw_vbasis_exact(bg_BK18,  N_star, clock="BKK", tensor=True, N_pre=1.0)

_, ev_phi23_bkk, _ = solve_wdw_vbasis_exact(bg_phi23, N_star, clock="BKK", N_pre=1.0)
_, ev_phi23_ac, _  = solve_wdw_vbasis_exact(bg_phi23, N_star, clock="a",   N_pre=1.0)
_, ev_phi23_T, _   = solve_wdw_vbasis_exact(bg_phi23, N_star, clock="BKK", tensor=True, N_pre=1.0)
_, ev_phi2_bkk, _  = solve_wdw_vbasis_exact(bg_phi2,  N_star, clock="BKK", N_pre=1.0)
_, ev_phi2_ac, _   = solve_wdw_vbasis_exact(bg_phi2,  N_star, clock="a",   N_pre=1.0)
_, ev_phi2_T, _    = solve_wdw_vbasis_exact(bg_phi2,  N_star, clock="BKK", tensor=True, N_pre=1.0)

# Verify exact super-horizon 2-ODE theorem against full 6-var ODE for Starobinsky (both clocks)!
gam0_st = 2.0 * eps_staro - delta_staro
c_gam0_st = math.pi * (2.0**(-2.0 - 2.0 * gam0_st)) / (gamma_fn(1.5 + gam0_st)**2)
for cl_name, fV_fn, ev_ref in [
    ("BKK", lambda e: 1.0 - e / 3.0, ev_staro_bkk),
    ("a-clock", lambda e: 1.0, ev_staro_ac),
]:
    def rhs_sh(N, y):
        gI, dS = y
        st = bg_staro(N)
        eps, ratio = st["eps"], st["ratio"]
        A_c = (1.0 - eps) * (1.0 + ratio) + st["d_ratio_dN"]
        fV = fV_fn(eps)
        dgI = (1.0 + eps - 4.0 * (1.0 + ratio)) * gI - (A_c**2) / (2.0 * fV)
        ddS = ((eps / eps_staro) / c_gam0_st) * (-3.0 * gI + (1.5 / fV) * (1.0 + ratio) * A_c)
        return [dgI, ddS]
    sol_sh = solve_ivp(rhs_sh, [0.0, N_star], [-1.0/6.0, ev_ref(0.0)[0]], method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True)
    d_sh_end = sol_sh.sol(N_star)[1]
    d_full_end = ev_ref(N_star)[0]
    rel_sh = abs(d_sh_end - d_full_end) / d_full_end
    print(f"    Exact SH theorem check [Starobinsky {cl_name:7s}]: SH={d_sh_end:.2f} vs Full-6ODE={d_full_end:.2f} (rel_diff={100*rel_sh:.3f}%)")
    assert rel_sh < 5e-4

# Collect key scalar & tensor values
c_unit_hor_staro = ev_staro_bkk(0.0)[0]
c_unit_e01_staro = ev_staro_bkk(N_staro_01)[0]
c_unit_e10_staro = ev_staro_bkk(N_staro_10)[0]
c_unit_end_staro = ev_staro_bkk(N_star)[0]
c_unit_end_staro_a = ev_staro_ac(N_star)[0]
kurt_end_staro = ev_staro_bkk(N_star)[4]
c_unit_T_staro = ev_staro_T(N_star)[0]

c_unit_hor_BK18 = ev_BK18_bkk(0.0)[0]
c_unit_e01_BK18 = ev_BK18_bkk(N_BK18_01)[0]
c_unit_e10_BK18 = ev_BK18_bkk(N_BK18_10)[0]
c_unit_end_BK18 = ev_BK18_bkk(N_star)[0]
c_unit_end_BK18_a = ev_BK18_ac(N_star)[0]
kurt_end_BK18 = ev_BK18_bkk(N_star)[4]
c_unit_T_BK18 = ev_BK18_T(N_star)[0]

A_staro_e01 = c_unit_e01_staro * kappa_H2_staro
A_staro_e10 = c_unit_e10_staro * kappa_H2_staro
A_staro_end = c_unit_end_staro * kappa_H2_staro
A_staro_end_a = c_unit_end_staro_a * kappa_H2_staro
A_BK18_e01 = c_unit_e01_BK18 * kappa_H2_BK18
A_BK18_e10 = c_unit_e10_BK18 * kappa_H2_BK18
A_BK18_end = c_unit_end_BK18 * kappa_H2_BK18
A_BK18_end_a = c_unit_end_BK18_a * kappa_H2_BK18

print(f"\n    Summary of Exact Running-eps(N) Unitary v-Basis Results (N* = 55):")
print(f"    {'Model':24s} | {'d(N=0)':>7} | {'d(e=.01)':>8} | {'d(e=.10)':>8} | {'d(e=1,BKK)':>10} | {'d(e=1,a)':>9} | {'I_end':>6} | {'A_WDW(e=1)':>10} | {'d_T(e=1)':>8}")
for mname, bgm, evb, eva, evt in [
    ("Starobinsky R^2 (a=1)", bg_staro, ev_staro_bkk, ev_staro_ac, ev_staro_T),
    (f"BK18 E-mod (a={al_BK18:.2f})", bg_BK18, ev_BK18_bkk, ev_BK18_ac, ev_BK18_T),
    ("Monomial phi^(2/3)", bg_phi23, ev_phi23_bkk, ev_phi23_ac, ev_phi23_T),
    ("Monomial phi^2", bg_phi2, ev_phi2_bkk, ev_phi2_ac, ev_phi2_T),
]:
    e0 = bgm(0.0)["eps"]
    kH2m = (math.pi**2 / 12.0) * (16.0 * e0) * As
    N01 = brentq(lambda N: bgm(N)["eps"] - 0.01, 0.0, N_star)
    N10 = brentq(lambda N: bgm(N)["eps"] - 0.10, 0.0, N_star)
    d0, d01, d10, d1b, d1a = evb(0.0)[0], evb(N01)[0], evb(N10)[0], evb(N_star)[0], eva(N_star)[0]
    dTv = evt(N_star)[0] if evt is not None else float('nan')
    print(f"    {mname:24s} | {d0:7.4f} | {d01:8.2f} | {d10:8.2f} | {d1b:10.2f} | {d1a:9.2f} | {e0*d1b:6.3f} | {kH2m*d1b:10.4e} | {dTv:8.2f}")

# Direct numerical quadrature verification of variance & excess kurtosis for |psi|^2 ~ exp(-R v^2 - (kap/2) Ga_R v^4)
_R_k, _kGa_k = 1.7, 1e-5
_p_k = lambda v: math.exp(-_R_k * v**2 - 0.5 * _kGa_k * v**4)
_Z_k, _ = quad(_p_k, -20.0, 20.0, epsrel=1e-12)
_v2_k = quad(lambda v: (v**2) * _p_k(v), -20.0, 20.0, epsrel=1e-12)[0] / _Z_k
_v4_k = quad(lambda v: (v**4) * _p_k(v), -20.0, 20.0, epsrel=1e-12)[0] / _Z_k
_dv2_k = (_v2_k - 0.5 / _R_k) / (0.5 / _R_k)
_g2_k = _v4_k / (_v2_k**2) - 3.0
assert abs(_dv2_k / (-1.5 * _kGa_k / _R_k**2) - 1.0) < 1e-4
assert abs(_g2_k / (-3.0 * _kGa_k / _R_k**2) - 1.0) < 1e-4

# Matching-point independence check (N_pre = 1.0 vs N_pre = 2.0 on BK18 & phi^2)
_, ev_BK18_n2, _ = solve_wdw_vbasis_exact(bg_BK18, N_star, clock="BKK", N_pre=2.0)
_, ev_phi2_n2, _ = solve_wdw_vbasis_exact(bg_phi2, N_star, clock="BKK", N_pre=2.0)
assert abs(ev_BK18_n2(N_star)[0] - ev_BK18_bkk(N_star)[0]) / ev_BK18_bkk(N_star)[0] < 1e-4
assert abs(ev_phi2_n2(N_star)[0] - ev_phi2_bkk(N_star)[0]) / ev_phi2_bkk(N_star)[0] < 1e-4
assert abs(ev_phi2_n2(0.0)[0] - ev_phi2_bkk(0.0)[0]) < 0.01

print(f"    Clock-foliation spread (BKK vs a-clock):")
for cl_lab, evb_c, eva_c, n01_c, n10_c in [
    ("Starobinsky", ev_staro_bkk, ev_staro_ac, N_staro_01, N_staro_10),
    ("BK18 E-mod ", ev_BK18_bkk,  ev_BK18_ac,  N_BK18_01,  N_BK18_10),
]:
    sp01 = 100.0 * (evb_c(n01_c)[0] - eva_c(n01_c)[0]) / evb_c(n01_c)[0]
    sp10 = 100.0 * (evb_c(n10_c)[0] - eva_c(n10_c)[0]) / evb_c(n10_c)[0]
    sp100 = 100.0 * (evb_c(N_star)[0] - eva_c(N_star)[0]) / evb_c(N_star)[0]
    print(f"      {cl_lab}: eps=0.01 -> {sp01:.2f}%, eps=0.10 -> {sp10:.2f}%, eps=1.00 -> {sp100:.2f}%")
print(f"    Tensor delta_T (Starobinsky): eps=0.01 -> {ev_staro_T(N_staro_01)[0]:.2f}, eps=0.10 -> {ev_staro_T(N_staro_10)[0]:.2f}, eps=1.00 -> {c_unit_T_staro:.2f}")
print(f"    Matching-point check (N_pre=1 vs 2): BK18 d(0)={ev_BK18_bkk(0.0)[0]:.4f}/{ev_BK18_n2(0.0)[0]:.4f}, d(55)={ev_BK18_bkk(N_star)[0]:.2f}/{ev_BK18_n2(N_star)[0]:.2f}; "
      f"phi^2 d(0)={ev_phi2_bkk(0.0)[0]:.4f}/{ev_phi2_n2(0.0)[0]:.4f}, d(55)={ev_phi2_bkk(N_star)[0]:.2f}/{ev_phi2_n2(N_star)[0]:.2f}")
print(f"    Kurtosis/delta_S ratio at eps=1: Staro={kurt_end_staro/c_unit_end_staro:.5f}, BK18={kurt_end_BK18/c_unit_end_BK18:.5f} (exact asymptote = 4)")
print(f"    Physical excess kurtosis gamma_2(k_*, k_bar=k_*): Staro={kurt_end_staro*kappa_H2_staro:.4e}, BK18={kurt_end_BK18*kappa_H2_BK18:.4e}")
print(f"    Approximate r-independence: A_WDW(Staro, r=0.00364) = {A_staro_end:.4e} vs A_WDW(BK18, r=0.0360) = {A_BK18_end:.4e} "
      f"(diff {100*abs(A_BK18_end-A_staro_end)/A_staro_end:.2f}% despite 9.88x change in r!)")
assert abs(kurt_end_staro / c_unit_end_staro - 4.0) < 0.01
assert abs(kurt_end_BK18 / c_unit_end_BK18 - 4.0) < 0.01
assert abs(A_BK18_end - A_staro_end) / A_staro_end < 0.03

# Exact k-dependence check across k/k_* in {0.02, 0.1, 0.5, 1.0, 2.0} at eps = 1
print("\n    Exact k-dependence at eps = 1 (verifying effective slope p_eff ~ 4 - n_s):")
for label, bgm, ns_mod in [("Starobinsky", bg_staro, ns_staro), ("BK18 E-model", bg_BK18, ns_BK18)]:
    vals_k = []
    for kr in [0.02, 0.1, 0.5, 1.0, 2.0]:
        _, ev_k, _ = solve_wdw_vbasis_exact(bgm, N_star, clock="BKK", k_ratio=kr, N_pre=1.0)
        dn, dr, *_ = ev_k(N_star)
        vals_k.append((kr, dn, dr))
    ref_dr = vals_k[3][2]
    p_effs = []
    for kr, dn, dr in vals_k:
        if kr != 1.0:
            pe = -math.log(dr / ref_dr) / math.log(kr)
            p_effs.append(pe)
    print(f"      {label:13s}: 4 - n_s = {4.0 - ns_mod:.5f}; p_eff(k/k_*=0.02, 0.1, 0.5, 2.0) = "
          + ", ".join(f"{p:.5f}" for p in p_effs))
    assert all(abs(p - (4.0 - ns_mod)) < 0.002 for p in p_effs)

# 2C. Exact Curvature zeta-Basis Unitary WDW Theorem (Secular-Free!)
print("\n2C. Exact Physical Curvature (zeta, pi_zeta) Basis Unitary WDW Theorem:")
# Exact elementary rational closed-form de Sitter solution:
#   Ga_z(xi)  = (-5/16 - (3i/4) xi + (1/2) xi^2) / (xi - i)^4
#   Om1_z(xi) = ((39i/32) - (117/32) xi - (39i/8) xi^2 + (15/4) xi^3 + (3i/2) xi^4) / (xi - i)^3
#   delta_dS^(zeta)(xi) = -3/4 IDENTICALLY for all xi in (0, inf)!
def Ga_z_dS(xi):
    return (-5.0/16.0 - 0.75j*xi + 0.5*(xi**2)) / ((xi - 1j)**4)

def Om1_z_dS(xi):
    return (39j/32.0 - (117.0/32.0)*xi - (39j/8.0)*(xi**2) + (15.0/4.0)*(xi**3) + 1.5j*(xi**4)) / ((xi - 1j)**3)

for xi_t in [1e-5, 0.37, 1.0, 5.0, 100.0]:
    Om0 = 1.0 / (xi_t * (xi_t - 1j))
    Ga = Ga_z_dS(xi_t)
    Om1 = Om1_z_dS(xi_t)
    dz_val = -Om1.real / Om0.real - 1.5 * Ga.real / (Om0.real**2)
    assert abs(dz_val + 0.75) < 1e-10, f"Exact rational identity failed at xi={xi_t}: {dz_val}"
# Verify ODE satisfaction numerically at xi = 0.73:
xi_c, dxi = 0.73, 1e-7
Om0_c = 1.0 / (xi_c * (xi_c - 1j))
D_c = (1.0 + 2j*xi_c) / ((xi_c**2) * ((xi_c - 1j)**2))
res_Ga_z = abs((-1j*(Ga_z_dS(xi_c+dxi)-Ga_z_dS(xi_c-dxi))/(2*dxi)) - (4*xi_c**2*Om0_c*Ga_z_dS(xi_c) + 0.5*xi_c**4*D_c**2))
res_Om1_z = abs((-1j*(Om1_z_dS(xi_c+dxi)-Om1_z_dS(xi_c-dxi))/(2*dxi)) - (2*xi_c**2*Om0_c*Om1_z_dS(xi_c) - 3*xi_c**2*Ga_z_dS(xi_c) - 1.5*xi_c**6*Om0_c*D_c))
kurt_z_dS = -3.0 * Ga_z_dS(0.0).real
assert abs(kurt_z_dS - 15.0 / 16.0) < 1e-14
print(f"    Exact rational de Sitter zeta-basis verified: delta_dS^(zeta)(xi) === -3/4 for all xi > 0")
print(f"      ODE residuals at xi=0.73: |res_Ga|={res_Ga_z:.2e}, |res_Om1|={res_Om1_z:.2e}; kurtosis coeff = +15/16 = {kurt_z_dS:+.4f}")
assert res_Ga_z < 1e-8 and res_Om1_z < 1e-8

def solve_sr_zeta(eps, delta, c_V=11.0/3.0, tensor=False):
    gam = eps if tensor else (2.0 * eps - delta)
    nu = 1.5 + gam
    inv_V_pref = 1.0 / (1.0 + c_V * eps)
    def rhs_imag(t, Y):
        z = 1.0 - 1j * t
        Z2 = z**(-2.0 - 2.0 * gam)
        Om0 = Z2 * (om0_sr(z, gam) + 1j * (1.0 + gam) / z)
        D = (Om0**2) / Z2 - Z2
        inv_V = inv_V_pref * (z**(4.0 + 2.0 * eps))
        Ga, Om1 = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3]
        dGa = (4.0 * Om0 / Z2) * Ga + 0.5 * inv_V * (D**2)
        dOm1 = (2.0 * Om0 / Z2) * Om1 - (3.0 / Z2) * Ga - 1.5 * inv_V * (Om0 / Z2) * D
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]
    sol_i = solve_ivp(rhs_imag, [25.0, 0.0], [0.0, 0.0, 0.0, 0.0], method='DOP853', rtol=1e-13, atol=1e-15)
    Ga1, Om11 = sol_i.y[0, -1] + 1j * sol_i.y[1, -1], sol_i.y[2, -1] + 1j * sol_i.y[3, -1]

    def rhs_N(N, Y):
        xi = math.exp(-N)
        Z2 = xi**(-2.0 - 2.0 * gam)
        Om0 = Z2 * (om0_sr(xi, gam) + 1j * (1.0 + gam) / xi)
        D = (Om0**2) / Z2 - Z2
        inv_V = inv_V_pref * (xi**(4.0 + 2.0 * eps))
        Ga, Om1 = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3]
        dGa = (-1j * xi) * ((4.0 * Om0 / Z2) * Ga + 0.5 * inv_V * (D**2))
        dOm1 = (-1j * xi) * ((2.0 * Om0 / Z2) * Om1 - (3.0 / Z2) * Ga - 1.5 * inv_V * (Om0 / Z2) * D)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]
    sol_r = solve_ivp(rhs_N, [0.0, 10.0], [Ga1.real, Ga1.imag, Om11.real, Om11.imag],
                      t_eval=[0.0, 5.0, 10.0], method='DOP853', rtol=1e-12, atol=1e-14)
    vals = []
    for i, N in enumerate([0.0, 5.0, 10.0]):
        xi = math.exp(-N)
        Z2 = xi**(-2.0 - 2.0 * gam)
        Re0 = (Z2 * (om0_sr(xi, gam) + 1j * (1.0 + gam) / xi)).real
        vals.append(-sol_r.y[2, i] / Re0 - 1.5 * sol_r.y[0, i] / (Re0**2))
    return vals

dz_dS_num = solve_sr_zeta(0.0, 0.0)
dz_staro = solve_sr_zeta(eps_staro, delta_staro)
dz_BK18 = solve_sr_zeta(eps_BK18, delta_BK18)
c_zeta_staro = dz_staro[2]
c_zeta_BK18 = dz_BK18[2]
print(f"    Numerical zeta-basis freezing check (N=0, N=5, N=10):")
print(f"      de Sitter  : {dz_dS_num[0]:+.8f}, {dz_dS_num[1]:+.8f}, {dz_dS_num[2]:+.8f}")
print(f"      Starobinsky: {dz_staro[0]:+.8f}, {dz_staro[1]:+.8f}, {dz_staro[2]:+.8f} (frozen shift |N10-N5|={abs(dz_staro[2]-dz_staro[1]):.2e})")
print(f"      BK18 E-mod : {dz_BK18[0]:+.8f}, {dz_BK18[1]:+.8f}, {dz_BK18[2]:+.8f} (frozen shift |N10-N5|={abs(dz_BK18[2]-dz_BK18[1]):.2e})")
assert abs(dz_dS_num[2] + 0.75) < 1e-10
assert abs(dz_staro[2] - dz_staro[1]) < 1e-7 and abs(dz_BK18[2] - dz_BK18[1]) < 1e-7

# Full running-background zeta-basis verification all the way to eps = 1 (N = 55)
def verify_running_zeta_to_end(bg_state, N_end=55.0, N_pre=0.5):
    eps0 = bg_state(0.0)["eps"]
    st_m = bg_state(-N_pre)
    eps_m, calH_m = st_m["eps"], st_m["calH"]
    xi_m = 1.0 / ((1.0 - eps_m) * calH_m)
    gam_Z = (1.0 + st_m["ratio"]) / (1.0 - eps_m) - 1.0
    inv_V_pref = ((1.0 - eps_m)**4) / (1.0 - eps_m / 3.0)
    def rhs_i(t, Y):
        z = xi_m - 1j * t
        Z2 = z**(-2.0 - 2.0 * gam_Z)
        Om0 = Z2 * (om0_sr(z, gam_Z) + 1j * (1.0 + gam_Z) / z)
        D = (Om0**2) / Z2 - Z2
        inv_V = inv_V_pref * (z**4) * ((z / xi_m)**(2.0 * eps_m / (1.0 - eps_m)))
        Ga, Om1 = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3]
        dGa = (4.0 * Om0 / Z2) * Ga + 0.5 * inv_V * (D**2)
        dOm1 = (2.0 * Om0 / Z2) * Om1 - (3.0 / Z2) * Ga - 1.5 * inv_V * (Om0 / Z2) * D
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]
    sol_i = solve_ivp(rhs_i, [25.0, 0.0], [0.0]*4, method='DOP853', rtol=1e-13, atol=1e-15)
    Ga_b, Om1_b = sol_i.y[0, -1] + 1j * sol_i.y[1, -1], sol_i.y[2, -1] + 1j * sol_i.y[3, -1]
    Z2_b_m = xi_m**(-2.0 - 2.0 * gam_Z)
    Om0_b = Z2_b_m * (om0_sr(xi_m, gam_Z) + 1j * (1.0 + gam_Z) / xi_m)
    lam2 = ((st_m["a"]**2) * (eps_m / eps0)) / Z2_b_m
    Y0 = [(lam2 * Om0_b).real, (lam2 * Om0_b).imag,
          ((lam2**2) * st_m["H"]**2 * Ga_b).real, ((lam2**2) * st_m["H"]**2 * Ga_b).imag,
          (lam2 * st_m["H"]**2 * Om1_b).real, (lam2 * st_m["H"]**2 * Om1_b).imag]
    def rhs_N(N, Y):
        Om0, Ga, Om1 = Y[0] + 1j * Y[1], Y[2] + 1j * Y[3], Y[4] + 1j * Y[5]
        st = bg_state(N)
        calH, a, eps = st["calH"], st["a"], st["eps"]
        Z2 = (a**2) * (eps / eps0)
        V_eff = (a**2) * (calH**2) * (1.0 - eps / 3.0)
        D = (Om0**2) / Z2 - Z2
        dOm0 = (-1j / calH) * D
        dGa  = (-1j / calH) * ((4.0 * Om0 / Z2) * Ga + (0.5 / V_eff) * (D**2))
        dOm1 = (-1j / calH) * ((2.0 * Om0 / Z2) * Om1 - (3.0 / Z2) * Ga - (1.5 / (V_eff * Z2)) * Om0 * D)
        return [dOm0.real, dOm0.imag, dGa.real, dGa.imag, dOm1.real, dOm1.imag]
    sol = solve_ivp(rhs_N, [-N_pre, N_end], Y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True)
    y5, y55 = sol.sol(5.0), sol.sol(N_end)
    d5 = -y5[4] / y5[0] - 1.5 * y5[2] / (y5[0]**2)
    d55 = -y55[4] / y55[0] - 1.5 * y55[2] / (y55[0]**2)
    return d5, d55

dz_run_st = verify_running_zeta_to_end(bg_staro, N_star)
dz_run_bk = verify_running_zeta_to_end(bg_BK18, N_star)
print(f"    Full running-eps(N) zeta-basis to eps=1 (N=5 vs N=55):")
print(f"      Starobinsky: {dz_run_st[0]:+.6f} -> {dz_run_st[1]:+.6f} (|d55-d5|={abs(dz_run_st[1]-dz_run_st[0]):.2e})")
print(f"      BK18 E-mod : {dz_run_bk[0]:+.6f} -> {dz_run_bk[1]:+.6f} (|d55-d5|={abs(dz_run_bk[1]-dz_run_bk[0]):.2e})")
assert abs(dz_run_st[1] - dz_run_st[0]) < 1e-7 and abs(dz_run_bk[1] - dz_run_bk[0]) < 1e-7

# 2D. BKK-2 (1611.02932) & KTV16 (1609.02830) coefficients on the exact pivot benchmarks
beta_dS_BKK = (3.0 * math.e**4 * expi(-2.0) + 9.0 * expi(2.0) - math.e**2) / (4.0 * math.e**2)
beta_eps_BKK, beta_gam_BKK = -1.98, 2.56
c_BKK_staro = beta_dS_BKK + (beta_eps_BKK + 2.0 * beta_gam_BKK) * eps_staro - beta_gam_BKK * delta_staro
c_BKK_BK18  = beta_dS_BKK + (beta_eps_BKK + 2.0 * beta_gam_BKK) * eps_BK18  - beta_gam_BKK * delta_BK18
c_KTV_staro = 1.0 - (7.0 / 9.0) * (eps_staro - delta_staro) * N_star
c_KTV_BK18  = 1.0 - (7.0 / 9.0) * (eps_BK18 - delta_BK18) * N_star
print(f"\n2D. BKK-2 & KTV16 comparison schemes:")
print(f"    BKK-2: beta_dS={beta_dS_BKK:.6f}, c_BKK(Staro)={c_BKK_staro:.5f}, c_BKK(BK18)={c_BKK_BK18:.5f}")
print(f"    KTV16: c_KTV(Staro, N*=55)={c_KTV_staro:+.5f}, c_KTV(BK18, N*=55)={c_KTV_BK18:+.5f}")
assert abs(beta_dS_BKK - 0.98759004) < 1e-6

# ==============================================================================
# MODULE 3: POST-INFLATIONARY SQUEEZED-STATE WDW EVOLUTION (ADDRESSES REQUEST 2)
#           Reheating (oscillatory & w=0), Radiation Domination (w=1/3, super-H
#           and horizon re-entry), Late-Time MD, & Classical vs O(hbar G) Split
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 3: POST-INFLATIONARY WDW THROUGH REHEATING, RADIATION DOMINATION, & z=1")
print("=" * 80)

# 3A. Exact Starobinsky post-inflationary inflaton oscillations (cosmic time t, M = 1)
beta_st = math.sqrt(2.0 / 3.0)
phi_e, phiN_e = sol_bg_staro.sol(Nend_staro)
V_e = 0.75 * (1.0 - math.exp(-beta_st * phi_e))**2
H_e = math.sqrt(V_e / 2.0)
phidot_e = H_e * phiN_e

def osc_rhs(t, y):
    phi, phidot, N_ef = y
    ex = math.exp(-beta_st * phi)
    V = 0.75 * (1.0 - ex)**2
    Vp = 1.5 * beta_st * (1.0 - ex) * ex
    H = math.sqrt((0.5 * phidot**2 + V) / 3.0)
    return [phidot, -3.0 * H * phidot - Vp, H]

sol_osc = solve_ivp(osc_rhs, [0.0, 25.0], [phi_e, phidot_e, 0.0], method='DOP853', rtol=1e-12, atol=1e-14, max_step=0.02)
t_osc = sol_osc.t
phi_osc, phidot_osc, N_osc = sol_osc.y
n_phi_zeros = int(np.sum(np.diff(np.sign(phi_osc)) != 0))
n_phidot_zeros = int(np.sum(np.diff(np.sign(phidot_osc)) != 0))
mask_osc = t_osc >= 10.0
K_osc = 0.5 * phidot_osc[mask_osc]**2
V_osc = 0.75 * (1.0 - np.exp(-beta_st * phi_osc[mask_osc]))**2
w_osc_avg = float(np.mean((K_osc - V_osc) / (K_osc + V_osc)))
print(f"3A. Exact Starobinsky post-inflationary oscillations (t in [0, 25 M^-1], Delta N = {N_osc[-1]:.3f}):")
print(f"    phi=0 crossings (V_BKK=0, eps=3): {n_phi_zeros}; phidot=0 crossings (z=0, eps=0): {n_phidot_zeros}; <w>={w_osc_avg:+.4f}")
assert n_phi_zeros >= 6 and n_phidot_zeros >= 6 and abs(w_osc_avg) < 0.1

# 3B. Exact Matter-like Reheating (w=0) in BOTH v-basis and zeta-basis
def verify_md_reheating(om=1e-4, S_sq=1e8, eta_max=100.0):
    A_amp = 3.0 * math.sqrt(S_sq / 2.0) / (om**2)
    B_amp = 1.0 / (2.0 * A_amp * om)
    def Omv0_md(eta):
        x = om * eta
        x2 = x * x
        u1 = (x**2) * (1.0/3.0 - x2/30.0 + (x2**2)/840.0 - (x2**3)/45360.0 + (x2**4)/3991680.0)
        u1p = om * x * (2.0/3.0 - 2.0*x2/15.0 + (x2**2)/140.0 - (x2**3)/5670.0 + (x2**4)/399168.0)
        u2 = -1.0/x - 0.5*x + (x**3)/8.0 - (x**5)/144.0 + (x**7)/5760.0
        u2p = om * (1.0/(x**2) - 0.5 + 3.0*(x**2)/8.0 - 5.0*(x**4)/144.0 + 7.0*(x**6)/5760.0)
        return -1j * (A_amp * u1p + 1j * B_amp * u2p) / (A_amp * u1 + 1j * B_amp * u2)
    def Omz0_md(eta):
        x = om * eta
        x2 = x * x
        z1 = 1.0/3.0 - x2/30.0 + (x2**2)/840.0 - (x2**3)/45360.0 + (x2**4)/3991680.0
        z1p = om * x * (-1.0/15.0 + x2/210.0 - (x2**2)/7560.0 + (x2**3)/498960.0)
        z2 = -1.0/(x**3) - 0.5/x + x/8.0 - (x**3)/144.0 + (x**5)/5760.0
        z2p = om * (3.0/(x**4) + 0.5/(x**2) + 1.0/8.0 - x2/48.0 + (x2**2)/1152.0)
        return -1j * (eta**4) * (A_amp * z1p + 1j * B_amp * z2p) / (A_amp * z1 + 1j * B_amp * z2)

    u_max = math.log(eta_max)
    def rhs_v(u, Y):
        eta = math.exp(u)
        y0, y1, y2, y3 = Y
        Om0 = Omv0_md(eta)
        R, I = Om0.real, Om0.imag
        V = 4.0 * eta**2
        A = R**2 - I**2 - (om**2 - 2.0 / eta**2)
        B = 2.0 * R * I
        Ga_R, Ga_I = y0 / ((eta**8) * S_sq), y1 / (eta**5)
        Om1_R, Om1_I = y2 / (eta**4), y3 / (eta**5)
        return [8.0*y0 + eta*((eta**8)*S_sq)*(4.0*(R*Ga_I + I*Ga_R) + A*B/V),
                5.0*y1 + eta*(eta**5)*(-4.0*(R*Ga_R - I*Ga_I) - (A**2 - B**2)/(2.0*V)),
                4.0*y2 + eta*(eta**4)*(2.0*(R*Om1_I + I*Om1_R) - 3.0*Ga_I - (1.5/V)*(R*B + I*A)),
                5.0*y3 + eta*(eta**5)*(-2.0*(R*Om1_R - I*Om1_I) + 3.0*Ga_R + (1.5/V)*(R*A - I*B))]

    def rhs_z(u, Y):
        eta = math.exp(u)
        Z2, V, sc = eta**4, 4.0 * eta**2, om**4
        Om0 = Omz0_md(eta)
        Ga, Om1 = (Y[0] + 1j*Y[1])*sc, (Y[2] + 1j*Y[3])*sc
        D = (Om0**2)/Z2 - (om**2)*Z2
        dGa = (-1j*eta)*((4.0*Om0/Z2)*Ga + (0.5/V)*D**2)/sc
        dOm1 = (-1j*eta)*((2.0*Om0/Z2)*Om1 - (3.0/Z2)*Ga - (1.5/V)*(Om0/Z2)*D)/sc
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]

    sol_v = solve_ivp(rhs_v, [0.0, u_max], [0.0]*4, method='DOP853', rtol=1e-10, atol=1e-12, dense_output=True)
    sol_z = solve_ivp(rhs_z, [0.0, u_max], [0.0]*4, method='DOP853', rtol=1e-10, atol=1e-13, dense_output=True)
    norm = S_sq / 2.0
    # Check asymptotic rate at eta = 50: d(dv)/dN -> -1.00000 (multiplying (1/(2 c_s^2))*<zeta^2>)
    u1, du = math.log(50.0), 1e-4
    eta1, eta2 = 50.0, math.exp(u1 + du)
    Om1, Om2 = Omv0_md(eta1), Omv0_md(eta2)
    y1, y2 = sol_v.sol(u1), sol_v.sol(u1 + du)
    dv1 = (-(y1[2]/eta1**4)/Om1.real - 1.5*(y1[0]/(eta1**8*S_sq))/Om1.real**2)/norm
    dv2 = (-(y2[2]/eta2**4)/Om2.real - 1.5*(y2[0]/(eta2**8*S_sq))/Om2.real**2)/norm
    rate_md_v = (dv2 - dv1) / (2.0 * du)
    # Check zeta-basis asymptote at eta = 100 (om*eta = 0.01): exact = +(9/140)*(om*eta)^4!
    Omz_f = Omz0_md(100.0)
    gRz, _, wRz, _ = sol_z.sol(u_max) * (om**4)
    dz_f = (-wRz/Omz_f.real - 1.5*gRz/Omz_f.real**2) / norm
    dz_an = (9.0 / 140.0) * ((om * 100.0)**4)
    print(f"3B. Matter-like reheating (w=0) verification:")
    print(f"    v-basis: d(kappa*delta_v)/dN / [(1/2cs^2)<zeta^2>] at eta=50 = {rate_md_v:+.6f} (exact EOS theorem: -1.000000)")
    print(f"    z-basis: delta_z / [(1/2cs^2)<zeta^2>] at om*eta=0.01 = {dz_f:+.5e} (exact (9/140)(om*eta)^4 = {dz_an:+.5e})")
    assert abs(rate_md_v + 1.0) < 2e-4
    assert abs(dz_f - dz_an) / dz_an < 1e-3

verify_md_reheating()

# 3C. Exact Radiation Domination (w=1/3, c_s^2=1/3) from super-horizon through horizon re-entry
def verify_rd_evolution(om=1e-3, S_sq=1e8, eta_max_factor=2.0):
    A_amp = math.sqrt(S_sq / 2.0) / om
    B_amp = 1.0 / math.sqrt(2.0 * S_sq)
    def Omv0_rd(eta):
        s, c = math.sin(om * eta), math.cos(om * eta)
        return -1j * (A_amp * om * c + 1j * B_amp * om * s) / (A_amp * s - 1j * B_amp * c)
    def Omz0_rd(eta):
        return (eta**2) * (Omv0_rd(eta) + 1j / eta)

    u_max = math.log(eta_max_factor / om)
    def rhs_v(u, Y):
        eta = math.exp(u)
        Om0 = Omv0_rd(eta)
        Ga, Om1 = Y[0] + 1j*Y[1], Y[2] + 1j*Y[3]
        D = Om0**2 - om**2
        dGa = (-1j*eta)*(4.0*Om0*Ga + 0.5*D**2)
        dOm1 = (-1j*eta)*(2.0*Om0*Om1 - 3.0*Ga - 1.5*Om0*D)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]
    def rhs_z(u, Y):
        eta = math.exp(u)
        Om0 = Omz0_rd(eta)
        Ga, Om1 = Y[0] + 1j*Y[1], Y[2] + 1j*Y[3]
        D = (Om0**2)/(eta**2) - (om**2)*(eta**2)
        dGa = (-1j*eta)*((4.0*Om0/eta**2)*Ga + 0.5*D**2)
        dOm1 = (-1j*eta)*((2.0*Om0/eta**2)*Om1 - (3.0/eta**2)*Ga - 1.5*(Om0/eta**2)*D)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]

    sol_v = solve_ivp(rhs_v, [0.0, u_max], [0.0]*4, method='DOP853', rtol=1e-11, atol=1e-22, dense_output=True)
    sol_z = solve_ivp(rhs_z, [0.0, u_max], [0.0]*4, method='DOP853', rtol=1e-11, atol=1e-22, dense_output=True)
    norm = S_sq / 2.0  # outputs multiply 2 * <zeta_k^2> = (4 pi^2 / k^3) P_zeta * k_bar^3!

    print(f"3C. Radiation domination (w=1/3, c_s^2=1/3, om=c_s*k={om:.0e}; values multiply 2*<zeta_k^2>):")
    for eta_v in [2.0, 10.0, 50.0, 100.0, 1000.0, 2000.0]:
        u = math.log(eta_v)
        Omv, Omz = Omv0_rd(eta_v), Omz0_rd(eta_v)
        Hv_n = (abs(Omv)**2 + om**2) / (4.0 * Omv.real) / norm
        Hz_n = (abs(Omz)**2 / (eta_v**2) + (om**2)*(eta_v**2)) / (4.0 * Omz.real) / norm
        gRv, _, wRv, _ = sol_v.sol(u)
        gRz, _, wRz, _ = sol_z.sol(u)
        dv_n = (-wRv/Omv.real - 1.5*gRv/Omv.real**2) / norm
        dz_n = (-wRz/Omz.real - 1.5*gRz/Omz.real**2) / norm
        print(f"    eta={eta_v:6.1f} (om*eta={om*eta_v:6.3f}): <Hv>/V={Hv_n:.4e}, <Hz>/V={Hz_n:.4e}, "
              f"del_v={dv_n:+.5e}, del_z={dz_n:+.5e}")
        if eta_v in [2.0, 10.0]:
            # Exact Heisenberg Kerr formula: del_v/norm = -3*(1 - 1/eta)!
            assert abs(dv_n - (-3.0*(1.0 - 1.0/eta_v))) < 1e-3
        if eta_v in [10.0, 50.0]:
            # Exact super-horizon zeta-basis formula: del_z/norm = +(2/5)*(om*eta)^4!
            assert abs(dz_n - 0.4*((om*eta_v)**4)) / (0.4*((om*eta_v)**4)) < 1e-3

verify_rd_evolution()

# 3D. Complete quantitative post-inflationary energy & suppression budget for k_* = 0.05 Mpc^-1 (at k_bar = k_*)
T0_GeV = T_cmb * 8.617333262e-14
g_s0 = 2.0 + (7.0/8.0) * 2.0 * N_eff * (4.0/11.0)
g_star_SM = 106.75
def a_of_T_rad(T_GeV, g_s=106.75):
    return (g_s0 / g_s)**(1.0/3.0) * (T0_GeV / T_GeV)
def H_rad_GeV(T_GeV, g_e=106.75):
    return math.sqrt(math.pi**2 * g_e / 90.0) * (T_GeV**2) / M_Pl_GeV
def calH_from_aH(a_val, H_GeV):
    return a_val * H_GeV * (Mpc_to_m * GeV_to_invm)

z_entry_kstar = brentq(lambda z: H_conf_Mpc(z) - k_pivot, 1e3, 1e7)
zeta2_kstar = 2.0 * math.pi**2 * As  # 4.14307e-8
Delta_RD_v_asymp = -6.0 * zeta2_kstar  # -12 pi^2 As = -2.4858e-7!
# Exact Newtonian classical perturbation energy ratio |H_k^MD|/(2 E_bg) at z=1.0, k=k_*=0.05 Mpc^-1 (at k_bar=k_*):
Pmm_z1_kstar = P_mm_lin(k_pivot, 1.0)
omm_z1, f_z1, calH_z1 = Om_m_z(1.0), f_map[1.0], H_conf_Mpc(1.0)
H_cl_MD_z1 = 0.25 * omm_z1 * abs(1.5 * omm_z1 - f_z1**2) * ((calH_z1 / k_pivot)**2) * (Pmm_z1_kstar * (k_pivot**3))
Pmm_z0_kstar = P_mm_lin(k_pivot, 0.0)
omm_z0, f_z0, calH_z0 = Om_m_z(0.0), f_map[0.0], H_conf_Mpc(0.0)
H_cl_MD_z0 = 0.25 * omm_z0 * abs(1.5 * omm_z0 - f_z0**2) * ((calH_z0 / k_pivot)**2) * (Pmm_z0_kstar * (k_pivot**3))

print(f"\n3D. Complete Post-Inflationary Budget for k = k_bar = k_* = 0.05 Mpc^-1 (z_entry = {z_entry_kstar:.1f}):")
print(f"    Super-horizon RD v-basis saturating shift: -12 pi^2 As = {Delta_RD_v_asymp:+.4e}")
x_reh12 = k_pivot / calH_from_aH(a_of_T_rad(1e12, g_star_SM), H_rad_GeV(1e12, g_star_SM))
print(f"    Super-horizon RD zeta-basis shift at T_reh=1e12 GeV: (4/45)*(k_*/calH)^4*<zeta^2> = {(4.0/45.0)*(x_reh12**4)*zeta2_kstar:.3e}")
print(f"    Exact classical Newtonian MD backreaction |H_k^MD|/(2 E_bg): z=1.0 -> {H_cl_MD_z1:.3e}, z=0.0 -> {H_cl_MD_z0:.3e}")
post_epochs = [
    ("Reheating (T=1e12 GeV, RD)", a_of_T_rad(1e12, g_star_SM), H_rad_GeV(1e12, g_star_SM), 2.0, 1.0/3.0),
    ("Reheating (T=1e9 GeV, RD)",  a_of_T_rad(1e9,  g_star_SM), H_rad_GeV(1e9,  g_star_SM), 2.0, 1.0/3.0),
    ("EW scale (T=100 GeV, RD)",   a_of_T_rad(100., g_star_SM), H_rad_GeV(100., g_star_SM), 2.0, 1.0/3.0),
    ("BBN (T=1 MeV, RD)",          a_of_T_rad(1e-3, 10.75),     H_rad_GeV(1e-3, 10.75),     2.0, 1.0/3.0),
    ("Horizon entry (k_*=calH)",   1.0/(1.0+z_entry_kstar),     H0_GeV*E_z(z_entry_kstar),  2.0, 1.0/3.0),
    ("Equality (z=3400)",          1.0/3401.0,                  H0_GeV*E_z(3400.0),         1.75, 1.0/6.0),
    ("Recombination (z=1089.9)",   1.0/(1.0+z_rec),             H0_GeV*E_z(z_rec),          1.62, 0.1),
    ("Euclid bin 1 (z=1.0)",       0.5,                         H0_GeV*E_z(1.0),            1.05, 0.0),
    ("Today (z=0.0)",              1.0,                         H0_GeV,                     0.47, 0.0),
]
print(f"    {'Epoch':26s} | {'k_*/calH':>9} | {'(k/cH)^4':>9} | {'k*H^2':>9} | {'ZP ratio':>9} | {'QG env':>9} | {'<Hz>/V':>9} | {'<Hv>/V':>9}")
for lab, av, Hv, eps_e, cs2_e in post_epochs:
    cH = calH_from_aH(av, Hv)
    x = k_pivot / cH
    kH2 = kappa_GeV_m2 * (Hv**2)
    # Exact zero-point ratio (1/2 hbar k)/(2 E_bg) = (1/2) kappa hbar H^2 (k_bar/k)^3 (k/calH)^4 (at k=k_bar=k_*)
    zp_ratio = 0.5 * kH2 * (x**4)
    # Conservative O(hbar G) upper envelope: max((1/2) kappa hbar H^2 (k_bar/k)^3, (1/2 hbar k)/(2 E_bg))
    qg_env = 0.5 * kH2 * max(1.0, x**4)
    if x < 1.0:
        Hz_V = (eps_e / 6.0) * (x**2) * zeta2_kstar
        Hv_V = (eps_e / (6.0 * cs2_e)) * zeta2_kstar
    else:
        if "Euclid" in lab:
            Hz_V = H_cl_MD_z1
        elif "Today" in lab:
            Hz_V = H_cl_MD_z0
        else:
            Hz_V = zeta2_kstar
        Hv_V = Hz_V
    print(f"    {lab:26s} | {x:9.2e} | {x**4:9.2e} | {kH2:9.2e} | {zp_ratio:9.2e} | {qg_env:9.2e} | {Hz_V:9.2e} | {Hv_V:9.2e}")

# Mode occupation number n_k = E_cl / (hbar k) = (E_cl/(2 E_bg)) / (2 * zp_ratio) and Moyal suppression n_k^-2
zp_entry = 0.5 * kappa_GeV_m2 * ((H0_GeV * E_z(z_entry_kstar))**2) * ((k_pivot / H_conf_Mpc(z_entry_kstar))**4)
zp_z1_kstar = 0.5 * kappa_GeV_m2 * ((H0_GeV * E_z(1.0))**2) * ((k_pivot / calH_z1)**4)
nk_entry = zeta2_kstar / (2.0 * zp_entry)
nk_z1 = H_cl_MD_z1 / (2.0 * zp_z1_kstar)
print(f"    Mode occupation & Moyal shift n_k^-2 (k=k_bar=k_*): entry n_k={nk_entry:.2e} (n_k^-2={nk_entry**(-2):.2e}); "
      f"z=1.0 n_k={nk_z1:.2e} (n_k^-2={nk_z1**(-2):.2e})")
assert nk_entry**(-2) < 1e-200 and nk_z1**(-2) < 1e-210

# Donoghue 1-loop EFT gravitational potential shift & QG vac at k = 0.1 Mpc^-1, z = 1.0 (at k_bar = k_* = 0.05)
k_phys_z1 = 0.1 * (1.0 + 1.0) / Mpc_to_m
donoghue_corr = (41.0 / (10.0 * math.pi)) * (l_P_m * k_phys_z1)**2
qg_vac_z1_k01 = 0.5 * kappa_GeV_m2 * ((H0_GeV * E_z(1.0))**2) * ((k_pivot / 0.1)**3) * ((0.1 / calH_z1)**4)
print(f"    At k=0.1 Mpc^-1, z=1.0 (k_bar=k_*): QG vacuum (1/2)kappa*hbar*H^2*(k_bar/k)^3*(k/calH)^4 = {qg_vac_z1_k01:.3e}; Donoghue 1-loop EFT (r=1/k_phys) = {donoghue_corr:.3e}")
assert qg_vac_z1_k01 < 1e-110 and donoghue_corr < 1e-115

# ==============================================================================
# MODULE 4: EUCLID SPECTROSCOPIC H-ALPHA GALAXY POWER SPECTRUM & GR PROJECTION
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 4: EUCLID H-ALPHA OBSERVED P_gg(k, mu, z) & UPDATED WDW TABLE")
print("=" * 80)

euclid_bins = [
    (0.90, 1.10, 1.00, 6.86e-4,  7.94, 1.46),
    (1.10, 1.30, 1.20, 5.58e-4,  9.15, 1.61),
    (1.30, 1.50, 1.40, 4.21e-4, 10.05, 1.75),
    (1.50, 1.80, 1.65, 2.61e-4, 16.22, 1.90),
]
def Q_euclid(z): return 0.583 + 2.02 * z - 0.568 * z**2 + 0.0411 * z**3
def be_euclid(z): return -7.29 + 0.470 * z + 1.17 * z**2 - 0.290 * z**3

def jsh_coeffs(z, b1, Q_val, be_val):
    omm, f_val, chi, calH = Om_m_z(z), f_map[z], chi_z(z), H_conf_Mpc(z)
    C_val = 1.5 * omm - (2.0 / (chi * calH)) * (1.0 - Q_val) - 2.0 * Q_val
    A_val = 1.5 * omm * (be_val * (1.0 - 2.0 * f_val / (3.0 * omm)) + 1.0 + 2.0 * f_val / omm + C_val - f_val - 2.0 * Q_val)
    B_val = f_val * (be_val + C_val - 1.0)
    return C_val, A_val, B_val

def P_gg_monopole_factor(k_Mpc, z, b1, A_gr, B_gr):
    x, f_val = k_Mpc / H_conf_Mpc(z), f_map[z]
    return (b1**2 + (2.0/3.0)*b1*f_val + 0.2*f_val**2) + (2.0*(b1 + f_val/3.0)*A_gr + B_gr**2/3.0)/x**2 + A_gr**2/x**4

V_tot_Mpc3 = 0.0
bin_meta = {}
print(f"{'z_bin':>11} | {'b1':>4} | {'Q(z)':>6} | {'be(z)':>7} | {'C(z)':>7} | {'A(z)':>7} | {'B(z)':>7} | {'V [Gpc^3]':>9} | {'k_min':>10}")
for zmin, zmax, zm, ng_h3, Vs_h3, b1 in euclid_bins:
    Qv, bev = Q_euclid(zm), be_euclid(zm)
    Cv, Av, Bv = jsh_coeffs(zm, b1, Qv, bev)
    Vs_Gpc3 = Vs_h3 / (h**3)
    Vs_Mpc3 = Vs_Gpc3 * 1e9
    V_tot_Mpc3 += Vs_Mpc3
    k_min_bin = 2.0 * math.pi / (Vs_Mpc3**(1.0 / 3.0))
    ng_Mpc3 = ng_h3 * (h**3)
    bin_meta[zm] = (b1, Qv, bev, Av, Bv, Vs_Mpc3, ng_Mpc3, k_min_bin)
    print(f"[{zmin:.2f},{zmax:.2f}] | {b1:4.2f} | {Qv:6.3f} | {bev:+7.3f} | {Cv:+7.3f} | {Av:+7.3f} | {Bv:+7.3f} | {Vs_Gpc3:9.2f} | {k_min_bin:.4e}")
print(f"Total Euclid H-alpha volume = {V_tot_Mpc3/1e9:.2f} Gpc^3")

z_ref = 1.0
b1_r, Q_r, be_r, A_r, B_r, _, _, _ = bin_meta[z_ref]
ir_box_ratio = (k_IR_hor / k_pivot)**3
print(f"Ratio (k_IR / k_*)^3 = {ir_box_ratio:.4e}")

print(f"\nEuclid H-alpha monopole P_gg^(l=0)(k, z=1.0) & linear WDW Delta P_gg / P_gg (k_bar = k_* = 0.05 Mpc^-1):")
print(f"{'k':>7} | {'P_gg^0':>10} | {'GR/K':>6} | {'BKK(BK18)':>10} | {'Zeta(BK18)':>11} | {'U-e.01(St)':>10} | {'U-e.1(St)':>10} | {'U-e1(St)':>10} | {'U-e1(BK18)':>10}")
for kv in [2e-4, 5e-4, 1e-3, 3e-3, 1e-2, 5e-2, 1e-1]:
    Pmm = P_mm_lin(kv, z_ref)
    fac_obs = P_gg_monopole_factor(kv, z_ref, b1_r, A_r, B_r)
    fac_kais = b1_r**2 + (2.0/3.0)*b1_r*f_map[z_ref] + 0.2*f_map[z_ref]**2
    Pgg0 = Pmm * fac_obs
    d_BKK = c_BKK_BK18 * kappa_H2_BK18 * ((k_pivot / kv)**(3.0 + 2.0 * eps_BK18))
    d_Zeta = c_zeta_BK18 * kappa_H2_BK18 * ((k_pivot / kv)**(3.0 + 2.0 * eps_BK18))
    d_e01 = A_staro_e01 * ((k_pivot / kv)**(4.0 - ns_staro))
    d_e10 = A_staro_e10 * ((k_pivot / kv)**(4.0 - ns_staro))
    d_e1_st = A_staro_end * ((k_pivot / kv)**(4.0 - ns_staro))
    d_e1_bk = A_BK18_end * ((k_pivot / kv)**(4.0 - ns_BK18))
    print(f"{kv:7.4f} | {Pgg0:10.3e} | {fac_obs/fac_kais:6.3f} | {d_BKK:+10.3e} | {d_Zeta:+11.3e} | {d_e01:+10.3e} | {d_e10:+10.3e} | {d_e1_st:+10.3e} | {d_e1_bk:+10.3e}")

# Perturbative breakdown wavenumber k_pert where Delta_zeta = 1 at k_bar = k_* for eps=1:
k_pert_staro = k_pivot * (A_staro_end**(1.0 / (4.0 - ns_staro)))
k_pert_BK18 = k_pivot * (A_BK18_end**(1.0 / (4.0 - ns_BK18)))
print(f"Perturbative breakdown scale (Delta_zeta = 1 at k_bar = k_*): Staro k_pert = {k_pert_staro:.3e} Mpc^-1, BK18 k_pert = {k_pert_BK18:.3e} Mpc^-1")

# Asymptotic log-slope check
def dPgg_lin_slope(k_val):
    dk = 1e-4 * k_val
    f1 = P_mm_lin(k_val - dk, z_ref) * P_gg_monopole_factor(k_val - dk, z_ref, b1_r, A_r, B_r) * (k_pivot / (k_val - dk))**3
    f2 = P_mm_lin(k_val + dk, z_ref) * P_gg_monopole_factor(k_val + dk, z_ref, b1_r, A_r, B_r) * (k_pivot / (k_val + dk))**3
    return (math.log(f2) - math.log(f1)) / (math.log(k_val + dk) - math.log(k_val - dk))

sl_ultra = dPgg_lin_slope(1e-5)
print(f"Asymptotic ultra-large slope (k=1e-5, p=3): {sl_ultra:.4f} (exact ns-7 = {ns - 7.0:.4f})")
assert abs(sl_ultra - (ns - 7.0)) < 0.02

# ==============================================================================
# MODULE 5: 1-LOOP SPT NONLINEAR MODE-COUPLING SPILLOVER & BIAS SENSITIVITY
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 5: 1-LOOP SPT NONLINEAR MODE-COUPLING SPILLOVER & BIAS SENSITIVITY")
print("=" * 80)

def K13_exact(r):
    if r < 1e-2:
        return -168.0 + (928.0/5.0)*r**2 - (4512.0/35.0)*r**4 + (416.0/21.0)*r**6
    if r > 20.0:
        return -488.0/5.0 + 96.0/(5.0*r**2) - 160.0/(21.0*r**4)
    if abs(r - 1.0) < 1e-12:
        return -88.0
    return (12.0/r**2 - 158.0 + 100.0*r**2 - 42.0*r**4
            + (3.0/r**3)*((r**2 - 1.0)**3)*(7.0*r**2 + 2.0)*math.log(abs((1.0 + r)/(1.0 - r))))

def C_SU_analytic(n_eff):
    return 2519.0 / 2205.0 - (23.0 / 42.0) * n_eff + 0.1 * (n_eff**2)

_x_gl_t, _w_gl_t = np.polynomial.legendre.leggauss(64)
for n_test in [-2.0, -1.5, 0.0, 1.0]:
    r_t = 1e-3
    s_t = np.sqrt(1.0 + r_t**2 - 2.0 * r_t * _x_gl_t)
    ker22 = ((3.0 * r_t + 7.0 * _x_gl_t - 10.0 * r_t * _x_gl_t**2)**2) / (s_t**4)
    c_num = 0.5 * ((2.0 / 98.0) * np.sum(_w_gl_t * (s_t**n_test) * ker22) + (1.0 / 252.0) * K13_exact(r_t)) / (r_t**2)
    assert abs(c_num - C_SU_analytic(n_test)) < 1e-5
print("Verified exact separate-universe kernel C_SU(n) = 2519/2205 - (23/42)n + (1/10)n^2 to < 1e-5.")

def compute_1loop_wdw(k_Mpc, z, power_p=3.0, smooth=False, k_ir=1e-5, k_uv=10.0, include_bias=None):
    P_k = P_mm_lin(k_Mpc, z, smooth=smooth)
    f_k = (k_pivot / k_Mpc)**power_p
    x_gl, w_gl = np.polynomial.legendre.leggauss(64)
    u_min, u_max, u_split = math.log(k_ir / k_Mpc), math.log(k_uv / k_Mpc), math.log(0.5)
    tot_std = tot_wdw = 0.0
    tot_b2d = tot_bs2d = tot_b22 = tot_b2s2 = tot_bs22 = 0.0
    for ua, ub, n_u in [(u_min, u_split, 110), (u_split, u_max, 110)]:
        t_gl, wt_gl = np.polynomial.legendre.leggauss(n_u)
        u_arr = 0.5 * (ub - ua) * t_gl + 0.5 * (ub + ua)
        wu_arr = 0.5 * (ub - ua) * wt_gl
        for u, wu in zip(u_arr, wu_arr):
            r = math.exp(u)
            q = k_Mpc * r
            Pq = P_mm_lin(q, z, smooth=smooth)
            fq = (k_pivot / q)**power_p
            I13_std = (k_Mpc**3 / (252.0 * 4.0 * math.pi**2)) * r * P_k * Pq * K13_exact(r)
            I13_wdw = I13_std * (f_k + fq)
            x_max = 1.0 if r <= 0.5 else 1.0 / (2.0 * r)
            if x_max <= -1.0:
                I22_std = I22_wdw = 0.0
            else:
                xs = 0.5 * (x_max + 1.0) * x_gl + 0.5 * (x_max - 1.0)
                wxs = 0.5 * (x_max + 1.0) * w_gl
                s = np.sqrt(1.0 + r**2 - 2.0 * r * xs)
                p_mag = k_Mpc * s
                Pp = P_mm_lin(p_mag, z, smooth=smooth)
                fp = (k_pivot / p_mag)**power_p
                ker = ((3.0 * r + 7.0 * xs - 10.0 * r * xs**2)**2) / (s**4)
                pref22 = 2.0 * (k_Mpc**3 / (98.0 * 4.0 * math.pi**2)) * r * Pq
                I22_std = pref22 * float(np.sum(wxs * Pp * ker))
                I22_wdw = pref22 * float(np.sum(wxs * Pp * (fq + fp) * ker))
                if include_bias is not None:
                    F2_val = (3.0 * r + 7.0 * xs - 10.0 * r * xs**2) / (14.0 * r * s**2)
                    S2_val = ((xs - r) / s)**2 - 1.0 / 3.0
                    pref_b = (k_Mpc**3 / (2.0 * math.pi**2)) * (r**3) * Pq
                    tot_b2d  += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * F2_val))
                    tot_bs2d += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * F2_val * S2_val))
                    tot_b22  += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp)))
                    tot_b2s2 += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * S2_val))
                    tot_bs22 += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * (S2_val**2)))
            tot_std += wu * (I22_std + I13_std)
            tot_wdw += wu * (I22_wdw + I13_wdw)
    extra = None
    if include_bias is not None:
        b1_v, b2_v, bs2_v = include_bias
        wn_b22, _ = quad(lambda lnq: (math.exp(lnq)**3 / (2.0 * math.pi**2)) * 2.0
                         * ((k_pivot / math.exp(lnq))**power_p) * (P_mm_lin(math.exp(lnq), z, smooth=smooth)**2),
                         math.log(k_ir), math.log(k_uv), limit=200)
        dP_gg_lin = (b1_v**2) * f_k * P_k
        dP_gg_mm1l = (b1_v**2) * tot_wdw
        dP_gg_b2d = 2.0 * b1_v * b2_v * tot_b2d
        dP_gg_bs2d = 2.0 * b1_v * bs2_v * tot_bs2d
        dP_gg_quad = 0.5*(b2_v**2)*tot_b22 + b2_v*bs2_v*tot_b2s2 + 0.5*(bs2_v**2)*tot_bs22
        dP_wn = (0.5*(b2_v**2) + (2.0/3.0)*b2_v*bs2_v + (2.0/9.0)*(bs2_v**2)) * wn_b22
        extra = {
            "mm_1l_over_lin": dP_gg_mm1l / dP_gg_lin,
            "b2d_over_lin": dP_gg_b2d / dP_gg_lin,
            "bs2d_over_lin": dP_gg_bs2d / dP_gg_lin,
            "quad_kdep_over_lin": dP_gg_quad / dP_gg_lin,
            "tot_kdep_over_lin": (dP_gg_mm1l + dP_gg_b2d + dP_gg_bs2d + dP_gg_quad) / dP_gg_lin,
            "tot_sub_over_lin": (dP_gg_mm1l + dP_gg_b2d + dP_gg_bs2d + dP_gg_quad - dP_wn) / dP_gg_lin,
            "dP_wn_const": dP_wn,
        }
    return tot_std / P_k, tot_wdw / (f_k * P_k), tot_wdw / P_k, extra

print(f"{'k [Mpc^-1]':>10} | {'P1l/Plin':>9} | {'dP1l/dPlin(p=3)':>15} | {'dP1l/dPlin(4-ns)':>16} | {'dP1l/Plin(NW)':>13} | {'C_SU*dSigL^2':>12}")
for kv in [0.01, 0.05, 0.10, 0.15, 0.20]:
    r_std, r_p3, _, _ = compute_1loop_wdw(kv, 1.0, power_p=3.0, smooth=False)
    _, r_sr, _, _ = compute_1loop_wdw(kv, 1.0, power_p=4.0 - ns, smooth=False)
    _, _, dp_nw, _ = compute_1loop_wdw(kv, 1.0, power_p=3.0, smooth=True)
    dk = 1e-4 * kv
    n_eff = (math.log(P_mm_lin(kv + dk, 1.0, smooth=True)) - math.log(P_mm_lin(kv - dk, 1.0, smooth=True))) / (math.log(kv + dk) - math.log(kv - dk))
    dSigL2, _ = quad(lambda lnq: (math.exp(lnq)**3 / (2.0 * math.pi**2)) * P_mm_lin(math.exp(lnq), 1.0, smooth=True)
                     * (k_pivot / math.exp(lnq))**3, math.log(1e-5), math.log(0.5 * kv), limit=200)
    su_pred = C_SU_analytic(n_eff) * dSigL2
    print(f"{kv:10.4f} | {r_std:+9.4f} | {r_p3:+15.4f} | {r_sr:+16.4f} | {dp_nw:+13.5f} | {su_pred:+12.5f}")
    if kv >= 0.05:
        assert abs(dp_nw - su_pred) / abs(dp_nw) < 0.04

# IR-cutoff convergence check
for p_val, plab in [(3.0, "p = 3"), (4.0 - ns, "p = 4-ns")]:
    v1 = compute_1loop_wdw(0.10, 1.0, power_p=p_val, k_ir=1e-5)[1]
    v2 = compute_1loop_wdw(0.10, 1.0, power_p=p_val, k_ir=1e-6)[1]
    rel_c = abs(v2 - v1) / abs(v2)
    print(f"IR convergence ({plab:8s}, k=0.10, z=1): 1e-5->{v1:+.4f}, 1e-6->{v2:+.4f} (shift={100*rel_c:.3f}%)")
    assert rel_c < 0.002

# Crossover scale k_cross(z) for z in {0.0, 1.0, 1.65}
for zv in [0.0, 1.0, 1.65]:
    lo, hi = 0.02, 0.10
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if compute_1loop_wdw(mid, zv, power_p=3.0, smooth=False)[1] < 1.0:
            lo = mid
        else:
            hi = mid
    print(f"Crossover scale (BAO, p=3) z={zv:4.2f}: k_cross = {0.5*(lo+hi):.4f} Mpc^-1")

# Nonlinear bias sensitivity at z=1.0 and z=1.65
for zv, b1_v in [(1.0, 1.46), (1.65, 1.90)]:
    b2_v = 0.412 - 2.143 * b1_v + 0.929 * b1_v**2 + 0.008 * b1_v**3
    bs2_v = -(4.0 / 7.0) * (b1_v - 1.0)
    _, _, _, ex = compute_1loop_wdw(0.10, zv, power_p=3.0, smooth=False, include_bias=(b1_v, b2_v, bs2_v))
    print(f"1-loop bias sensitivity z={zv:.2f}, k=0.10: mm={ex['mm_1l_over_lin']:+.2f}, b2d={ex['b2d_over_lin']:+.2f}, "
          f"bs2d={ex['bs2d_over_lin']:+.2f}, tot(kdep/sub)={ex['tot_kdep_over_lin']:+.2f}/{ex['tot_sub_over_lin']:+.2f} (dP_WN={ex['dP_wn_const']:.2e})")

# ==============================================================================
# MODULE 6: MULTI-TRACER NO-GO PROOF, UPDATED 3D FISHER BOUNDS, & CMB QUADRUPOLE
# ==============================================================================
print("\n" + "=" * 80)
print("MODULE 6: MULTI-TRACER NO-GO, UPDATED 3D FISHER BOUNDS, & CMB QUADRUPOLE")
print("=" * 80)

def single_mode_fisher_2tracer(P_m, b_a, b_b, n_bar):
    Na = Nb = 1.0 / n_bar
    det = Na * Nb + P_m * (b_a**2 * Nb + b_b**2 * Na)
    Cinv = np.array([[b_b**2 * P_m + Nb, -b_a * b_b * P_m],
                     [-b_a * b_b * P_m, b_a**2 * P_m + Na]]) / det
    dC_wdw = P_m * np.array([[b_a**2, b_a * b_b], [b_a * b_b, b_b**2]])
    F_wdw = 0.5 * np.trace(Cinv @ dC_wdw @ Cinv @ dC_wdw)
    dba, dbb = b_a - 1.0, b_b - 1.0
    dC_fnl = P_m * np.array([[2*b_a*dba, dba*b_b + b_a*dbb], [dba*b_b + b_a*dbb, 2*b_b*dbb]])
    F_fnl = 0.5 * np.trace(Cinv @ dC_fnl @ Cinv @ dC_fnl)
    return 1.0 / math.sqrt(F_wdw), 1.0 / math.sqrt(F_fnl)

s_wdw_inf, s_fnl_inf = single_mode_fisher_2tracer(1e4, 2.0, 1.0, 1e6)
print(f"Seljak 2-tracer no-go (n*P_m=1e10): sigma_2tr(A_WDW)={s_wdw_inf:.6f} (CV floor sqrt(2)={math.sqrt(2):.6f}), sigma_2tr(f_NL)={s_fnl_inf:.3e}")
assert abs(s_wdw_inf - math.sqrt(2.0)) < 1e-6 and s_fnl_inf < 1e-4

def fisher_survey_1param_and_marg(bins_cfg, k_max=0.10, power_p=3.0, use_global_kmin=False, cvl=False):
    n_bins = len(bins_cfg)
    F_mat = np.zeros((3 + n_bins, 3 + n_bins))
    mu_gl, wmu_gl = np.polynomial.legendre.leggauss(32)
    V_all = sum(b[1] for b in bins_cfg)
    kmin_glob = 2.0 * math.pi / (V_all**(1.0 / 3.0))
    for bi, (zm, Vs_Mpc3, ng_Mpc3, b1, Av, Bv) in enumerate(bins_cfg):
        k_min = kmin_glob if use_global_kmin else (2.0 * math.pi / (Vs_Mpc3**(1.0 / 3.0)))
        t_gl, wt_gl = np.polynomial.legendre.leggauss(160)
        ua, ub = math.log(k_min), math.log(k_max)
        u_arr = 0.5 * (ub - ua) * t_gl + 0.5 * (ub + ua)
        wu_arr = 0.5 * (ub - ua) * wt_gl
        f_z, calH = f_map[zm], H_conf_Mpc(zm)
        for u, wu in zip(u_arr, wu_arr):
            kv = math.exp(u)
            Pmm = P_mm_lin(kv, zm)
            x = kv / calH
            kaiser = b1 + f_z * mu_gl**2
            fac = kaiser**2 + 2.0 * kaiser * (Av / x**2) + (Av**2 / x**4) + (mu_gl**2 * Bv**2 / x**2)
            Pgg = Pmm * fac
            w_sn = np.ones_like(Pgg) if cvl else (Pgg / (Pgg + 1.0 / ng_Mpc3))**2
            derivs = [np.full_like(mu_gl, (k_pivot / kv)**power_p), np.ones_like(mu_gl),
                      np.full_like(mu_gl, math.log(kv / k_pivot)), (2.0 * kaiser + 2.0 * Av / x**2) / fac]
            idxs = [0, 1, 2, 3 + bi]
            pref = (Vs_Mpc3 / (8.0 * math.pi**2)) * (kv**3) * wu
            for a_i, ia in enumerate(idxs):
                for b_i, ib in enumerate(idxs):
                    F_mat[ia, ib] += pref * float(np.sum(wmu_gl * w_sn * derivs[a_i] * derivs[b_i]))
    cov = np.linalg.inv(F_mat)
    return 1.0 / math.sqrt(F_mat[0, 0]), math.sqrt(cov[0, 0]), kmin_glob

euclid_fisher_cfg = [(zm, bin_meta[zm][5], bin_meta[zm][6], bin_meta[zm][0], bin_meta[zm][3], bin_meta[zm][4])
                     for zm in z_euclid]
V_CVL_Mpc3 = (4.0 * math.pi / 3.0) * (chi_z(3.0)**3)
cvl_cfg = [(1.0, V_CVL_Mpc3, 1e10, 1.5, 0.0, 0.0)]

sig_euc_bin_1p, sig_euc_bin_marg, kmin_euc_glob = fisher_survey_1param_and_marg(euclid_fisher_cfg, power_p=3.0, use_global_kmin=False)
sig_euc_glb_1p, sig_euc_glb_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, power_p=3.0, use_global_kmin=True)
sig_euc_sr_1p, sig_euc_sr_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, power_p=4.0-ns, use_global_kmin=False)
sig_euc_glb_sr_1p, sig_euc_glb_sr_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, power_p=4.0-ns, use_global_kmin=True)
sig_cvl_1p, sig_cvl_marg, kmin_cvl = fisher_survey_1param_and_marg(cvl_cfg, power_p=3.0, use_global_kmin=True, cvl=True)
sig_cvl_sr_1p, sig_cvl_sr_marg, _ = fisher_survey_1param_and_marg(cvl_cfg, power_p=4.0-ns, use_global_kmin=True, cvl=True)

F_cvl_an = (V_CVL_Mpc3 * k_pivot**6 / (12.0 * math.pi**2)) * (kmin_cvl**(-3) - 0.10**(-3))
sig_cvl_an = 1.0 / math.sqrt(F_cvl_an)
assert abs(sig_cvl_1p - sig_cvl_an) / sig_cvl_an < 1e-4

print(f"\n3D Fisher 1-sigma sensitivity on A_WDW (k_*=0.05, k_max=0.10 Mpc^-1):")
print(f"  Euclid per-bin  (p=3 / p=4-ns): sigma_marg = {sig_euc_bin_marg:.4e} / {sig_euc_sr_marg:.4e}")
print(f"  Euclid global   (p=3 / p=4-ns): sigma_marg = {sig_euc_glb_marg:.4e} / {sig_euc_glb_sr_marg:.4e} (k_min={kmin_euc_glob:.4e})")
print(f"  CVL z<3 (1159 Gpc^3, p=3/4-ns): sigma_marg = {sig_cvl_marg:.4e} / {sig_cvl_sr_marg:.4e} (analytic 1p p=3: {sig_cvl_an:.4e})")

# Updated Fisher SNR & 2-sigma k_bar_max bounds across ALL schemes (including eps=0.01, 0.10, 1.0 & zeta-basis!)
print("\nUpdated 2-sigma upper bounds on fiducial IR box scale k_bar_max [Mpc^-1] (L_min = 1/k_bar_max [Mpc]):")
schemes_fisher = [
    ("BKK-2 (BK18, p=3)",                    abs(c_BKK_BK18) * kappa_H2_BK18,      "p3"),
    ("BKK-2 (Starobinsky, p=3)",             abs(c_BKK_staro) * kappa_H2_staro,    "p3"),
    ("Unitary zeta-basis (BK18, p=3)",       abs(c_zeta_BK18) * kappa_H2_BK18,     "p3"),
    ("Unitary zeta-basis (Staro, p=3)",      abs(c_zeta_staro) * kappa_H2_staro,   "p3"),
    ("Unitary v hor. xi=1 (BK18, p=3)",      c_unit_hor_BK18 * kappa_H2_BK18,      "p3"),
    ("Unitary v eps=0.01 (Staro, p=4-ns)",   A_staro_e01,                          "sr"),
    ("Unitary v eps=0.10 (Staro, p=4-ns)",   A_staro_e10,                          "sr"),
    ("Unitary v eps=1 BKK (Staro, p=4-ns)",  A_staro_end,                          "sr"),
    ("Unitary v eps=1 a-cl (Staro, p=4-ns)", A_staro_end_a,                        "sr"),
    ("Unitary v eps=1 BKK (BK18, p=4-ns)",   A_BK18_end,                           "sr"),
    ("Unitary v eps=1 a-cl (BK18, p=4-ns)",  A_BK18_end_a,                         "sr"),
]
for sname, sp3, ssr in [
    ("Euclid per-bin marg", sig_euc_bin_marg, sig_euc_sr_marg),
    ("Euclid global marg",  sig_euc_glb_marg, sig_euc_glb_sr_marg),
    ("Full-sky CVL z<3",    sig_cvl_marg,     sig_cvl_sr_marg),
]:
    print(f"  -- {sname} --")
    for mname, amp, ptag in schemes_fisher:
        s_use = sp3 if ptag == "p3" else ssr
        kbar_max = k_pivot * ((2.0 * s_use / amp)**(1.0 / 3.0))
        snr_kstar = amp / s_use
        print(f"     {mname:37s}: |A|={amp:.3e}, SNR(k_* )={snr_kstar:.3e}, k_bar_max={kbar_max:.4f} Mpc^-1 (L_min={1.0/kbar_max:.2f} Mpc)")

# CMB Sachs-Wolfe quadrupole verification & UPDATED bounds
for l in [2, 3, 4, 5]:
    ilm3_num, _ = quad(lambda x: spherical_jn(l, x)**2 / (x**4), 1e-7, 500.0, limit=500)
    ilm3_an = 3.0 * math.pi / ((2*l - 3) * (2*l - 1) * (2*l + 1) * (2*l + 3) * (2*l + 5))
    assert abs(ilm3_num - ilm3_an) / ilm3_an < 1e-5
ratio_l2_sw = 4.0 * math.pi / 105.0
I2_sr_num, _ = quad(lambda x: spherical_jn(2, x)**2 * (x**(ns - 5.0)), 1e-7, 500.0, limit=500)
I2_sr_den, _ = quad(lambda x: spherical_jn(2, x)**2 * (x**(ns - 2.0)), 1e-7, 500.0, limit=500)
ratio_l2_sr = I2_sr_num / I2_sr_den
cv_l2 = math.sqrt(2.0 / 5.0)
err_factor = (chi_rec / 700.0)**3

print(f"\nCMB Sachs-Wolfe Quadrupole (chi_rec = {chi_rec:.2f} Mpc, distance-cubed correction = {err_factor:.1f}x, CV_2 = {cv_l2:.4f}):")
print(f"  I_2(-3)/I_2(0) = 4pi/105 = {ratio_l2_sw:.8f}; tilted I_2(ns-4)/I_2(ns-1) = {ratio_l2_sr:.8f}")
dc2_pub = ratio_l2_sw * 1.7e-10 * (k_pivot * 700.0)**3
dc2_fix_oldr = ratio_l2_sw * 1.7e-10 * (k_pivot * chi_rec)**3
print(f"  Published BKK-2/CKM23 (700 Mpc, kH2=1.7e-10):   dC2/C2 = {dc2_pub:.3e} -> Corrected (13894 Mpc): {dc2_fix_oldr:.3e}")

cmb_cases = [
    ("BKK-2 (BK18, p=3)",                   +c_BKK_BK18 * kappa_H2_BK18,     ratio_l2_sw, 3.0),
    ("Unitary zeta-basis (BK18, p=3)",      +c_zeta_BK18 * kappa_H2_BK18,    ratio_l2_sw, 3.0),
    ("Unitary zeta-basis (Staro, p=3)",     +c_zeta_staro * kappa_H2_staro,  ratio_l2_sw, 3.0),
    ("Unitary v eps=0.01 (Staro, p=4-ns)",  +A_staro_e01,                    ratio_l2_sr, 4.0 - ns),
    ("Unitary v eps=0.10 (Staro, p=4-ns)",  +A_staro_e10,                    ratio_l2_sr, 4.0 - ns),
    ("Unitary v eps=1 BKK (Staro, p=4-ns)", +A_staro_end,                    ratio_l2_sr, 4.0 - ns),
    ("Unitary v eps=1 a-cl (Staro, p=4-ns)",+A_staro_end_a,                  ratio_l2_sr, 4.0 - ns),
    ("Unitary v eps=1 BKK (BK18, p=4-ns)",  +A_BK18_end,                     ratio_l2_sr, 4.0 - ns),
    ("Unitary v eps=1 a-cl (BK18, p=4-ns)", +A_BK18_end_a,                   ratio_l2_sr, 4.0 - ns),
]
for mname, amp, r_sw, p_exp in cmb_cases:
    dc2_kstar = r_sw * amp * ((k_pivot * chi_rec)**p_exp)
    dc2_hor = dc2_kstar * ir_box_ratio
    kbar_2cv = k_pivot * (2.0 * cv_l2 / abs(dc2_kstar))**(1.0 / 3.0)
    print(f"  {mname:37s}: dC2/C2(k_*)={dc2_kstar:+10.3e}, dC2/C2(1/eta_0)={dc2_hor:+10.3e}, "
          f"k_bar_max(2CV)={kbar_2cv:.4f} Mpc^-1 (L_min={1.0/kbar_2cv:.2f} Mpc)")

print(f"\nALL ASSERTIONS PASSED CLEANLY in {time.time() - t_start:.2f} s.")
