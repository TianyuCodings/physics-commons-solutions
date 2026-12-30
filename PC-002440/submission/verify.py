#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-002440 (PC-2440):
Quantum-gravitational corrections to late-time galaxy distribution power spectra.

Self-contained Python 3 + NumPy + SciPy script (no network access).
Reproduces every analytical identity, numerical ODE/quadrature result, table entry,
observability forecast, and assertion in submission/PC-002440/SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import exp1, expi, gamma as gamma_fn, hankel2, spherical_jn

t_start = time.time()

# ==============================================================================
# 1. COSMOLOGICAL PARAMETERS, INFLATIONARY BENCHMARKS, & BACKGROUND DISTANCES
#    Sources:
#    - Planck 2018 VI (Aghanim et al. 2020, arXiv:1807.06209, Table 2:
#      TT,TE,EE+lowE+lensing)
#    - BICEP/Keck BK18 (Ade et al. 2021, arXiv:2110.00483)
#    - Euclid IST:F (Blanchard et al. 2020, arXiv:1910.09273, Tables 2-3)
#    - Maartens et al. 2021 (arXiv:2107.13401, Appendix A.2)
# ==============================================================================
h = 0.6736
H0_km_s_Mpc = 67.36
c_km_s = 299792.458
H0_Mpc = H0_km_s_Mpc / c_km_s           # 2.246888e-4 Mpc^-1
ombh2 = 0.02237
omch2 = 0.1200
Om_b = ombh2 / h**2                     # 0.049302
Om_c = omch2 / h**2                     # 0.264470
Om_m = Om_b + Om_c                      # 0.313772 (pure CDM+baryon flat LCDM; Planck Table 2 with 0.06 eV nu: 0.3153)
T_cmb = 2.7255
Theta27 = T_cmb / 2.7
N_eff = 3.046
Om_gamma_h2 = 2.469e-5 * (T_cmb / 2.725)**4
Om_r_h2 = Om_gamma_h2 * (1.0 + 0.2271 * N_eff)
Om_r = Om_r_h2 / h**2                   # 9.166e-5
Om_L = 1.0 - Om_m - Om_r

ln10_10_As = 3.044
As = math.exp(ln10_10_As) * 1e-10       # 2.098903e-9
ns = 0.9649
k_pivot = 0.05                          # Mpc^-1
z_rec = 1089.92                         # Planck 2018 Table 2 (z_*)

# Fundamental constants (CODATA / PDG natural units hbar = c = 1)
# G = 6.67430e-11 m^3 kg^-1 s^-2, hbar = 1.054571817e-34 J s, c = 2.99792458e8 m/s
# M_Pl = (8 pi G)^{-1/2} = 2.435323e18 GeV; m_P = sqrt(3/(4 pi G)) = sqrt(6) M_Pl = 5.965300e18 GeV
M_Pl_GeV = 2.435323e18
m_P_GeV = math.sqrt(6.0) * M_Pl_GeV     # 5.965300e18 GeV
kappa_GeV_m2 = 1.0 / (m_P_GeV**2)       # 2.810186e-38 GeV^-2
l_P_m = 1.616255e-35                    # m
Mpc_to_m = 3.0856775814913673e22        # m
GeV_to_invm = 1.0 / 1.973269804e-16     # 1 GeV = 5.06773e15 m^-1
H0_GeV = H0_Mpc / (Mpc_to_m * GeV_to_invm)  # ~1.437e-42 GeV

# Inflationary benchmarks
r_BK18 = 0.036                          # 95% CL upper bound (BK18, 2110.00483)
eps_BK18 = r_BK18 / 16.0                # 2.25e-3
delta_BK18 = 0.5 * (ns - 1.0 + 4.0 * eps_BK18)  # -0.01305
kappa_H2_BK18 = (math.pi**2 / 12.0) * r_BK18 * As  # 6.2146e-11
H_BK18_GeV = math.sqrt(kappa_H2_BK18) * m_P_GeV    # 4.7026e13 GeV

N_star = 55.0                           # Starobinsky R^2 benchmark
eps_staro = 3.0 / (4.0 * N_star**2)     # 2.47934e-4
r_staro = 16.0 * eps_staro              # 3.96694e-3
ns_staro = 1.0 - 2.0 / N_star           # 0.96364 (within 0.3 sigma of Planck 2018)
delta_staro = -1.0 / N_star + 2.0 * eps_staro      # -0.017686
kappa_H2_staro = (math.pi**2 / 12.0) * r_staro * As  # 6.8480e-12
H_staro_GeV = math.sqrt(kappa_H2_staro) * m_P_GeV    # 1.5610e13 GeV

print("=" * 78)
print("MODULE 1: COSMOLOGY, INFLATIONARY BENCHMARKS, & CONFORMAL DISTANCES")
print("=" * 78)
print(f"m_P = sqrt(3/(4pi G)) = {m_P_GeV:.5e} GeV, kappa = 1/m_P^2 = {kappa_GeV_m2:.5e} GeV^-2")
print(f"Planck 2018 LCDM: h={h}, Om_b={Om_b:.5f}, Om_c={Om_c:.5f}, Om_m={Om_m:.5f}, Om_r={Om_r:.3e}, Om_L={Om_L:.5f}")
print(f"  As={As:.5e}, ns={ns}, H0={H0_Mpc:.6e} Mpc^-1 = {H0_GeV:.4e} GeV")
print(f"BK18 upper bound (r=0.036): eps={eps_BK18:.5f}, delta={delta_BK18:+.5f}, "
      f"kappa*H_*^2={kappa_H2_BK18:.5e}, H_*={H_BK18_GeV:.4e} GeV")
print(f"Starobinsky R^2 (N*=55):    r={r_staro:.5f}, eps={eps_staro:.5e}, delta={delta_staro:+.5f}, "
      f"ns={ns_staro:.5f}, kappa*H_*^2={kappa_H2_staro:.5e}, H_*={H_staro_GeV:.4e} GeV")

# Exact conformal time & comoving distance via a-integration (zero overflow)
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
    """Conformal Hubble parameter calH(z) = a H(z) = H(z)/(1+z) in Mpc^-1."""
    return H0_Mpc * E_z(z) / (1.0 + z)

def Om_m_z(z):
    return Om_m * (1.0 + z)**3 / (E_z(z)**2)

print(f"Conformal times: eta_0 = {eta_0:.2f} Mpc, eta_rec = {eta_rec:.2f} Mpc, "
      f"chi_rec = {chi_rec:.2f} Mpc, k_IR = 1/eta_0 = {k_IR_hor:.5e} Mpc^-1")
assert abs(chi_rec - 13894.0) < 10.0, "chi_rec should match ~13894 Mpc"
assert abs(eta_0 - 14175.0) < 15.0, "eta_0 should match ~14175 Mpc"

# Exact LCDM linear growth factor D(z) normalized to D(a)=a in matter domination, and f = dlnD/dlna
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
    """Dimensionful conventional primordial curvature power spectrum P_zeta(k) [Mpc^3]."""
    return (2.0 * math.pi**2 / k_Mpc**3) * As * (k_Mpc / k_pivot)**(ns - 1.0)

def P_mm_lin(k_Mpc, z, smooth=False):
    """Linear synchronous-comoving matter power spectrum P_mm^(syn)(k, z) [Mpc^3]."""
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
      f"s={s_EH:.2f} Mpc, k_Silk={k_silk_EH:.4f} Mpc^-1")
print(f"EH98 massless-nu sigma_8(z=0) = {sig8:.4f} (Planck 2018 Table 2 w/ 0.06 eV nu: 0.8111)")
assert abs(T_EH98(1e-6) - 1.0) < 1e-7, "T(k->0) must approach 1"
assert 0.80 < sig8 < 0.85, "sigma_8 sanity check"

# ==============================================================================
# 2. PRIMORDIAL CANONICAL WDW PERTURBATION SOLVER
#    - Exact verification of CK21 (2011.06426) analytical de Sitter solution
#    - Exact Unitary Slow-Roll WDW extension via imaginary-axis contour + scaled N ODEs
#    - Analytical theorem for alpha_SR = 2(eps - delta) = 1 - ns - r/8 and A_SR(eps, delta)
#    - Clock-foliation sensitivity check (c_V in {11/3, 4, 5})
#    - Exact verification of BKK-2 (1611.02932) beta_dS and KTV16 (1609.02830)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: PRIMORDIAL CANONICAL WDW SCHEMES & UNITARY SLOW-ROLL EXTENSION")
print("=" * 78)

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
    h_nu = hankel2(nu, xi)
    h_num1 = hankel2(nu - 1.0, xi)
    return 1j * ((0.5 - nu) / xi + h_num1 / h_nu)

def gamma_ck21(xi):
    eta = -xi
    g0_4 = exp1(4j * xi)
    e4atan = np.exp(4j * np.arctan(eta))
    return (eta * (4j * eta**2 + 4 * eta + 1j) * e4atan / (6.0 * (eta**2 + 1.0)**2)
            - 8.0 * eta**4 * g0_4 * np.exp(-4j * (eta - np.arctan(eta))) / (3.0 * (eta**2 + 1.0)**2))

def om1_ck21(xi):
    eta = -xi
    g0_4 = exp1(4j * xi)
    g0_2 = exp1(2j * xi)
    e2atan = np.exp(2j * np.arctan(eta))
    pref = e2atan * eta**2 / (eta + 1j)
    return pref * ((10j + 6 * eta - 3j * eta**2) / (2.0 * (eta - 1j) * (eta + 1j))
                   - 4.0 * g0_4 * np.exp(-4j * eta) / (eta + 1j)
                   - 2.0 * g0_2 * np.exp(-2j * eta) / (eta - 1j))

def A_SR_analytic(eps, delta, c_V=11.0/3.0, tensor=False):
    gam = eps if tensor else (2.0 * eps - delta)
    nu = 1.5 + gam
    c_gam = math.pi * (2.0**(-2.0 - 2.0 * gam)) / (gamma_fn(nu)**2)
    V0 = 1.0 + c_V * eps
    return 1.5 * ((1.0 + gam)**2) * (4.0 + 4.0 * gam - 2.0 * eps) / (c_gam * V0 * (3.0 + 4.0 * gam - 2.0 * eps))

def solve_unitary_sr(eps, delta, N_list, c_V=11.0/3.0, tensor=False):
    gam = eps if tensor else (2.0 * eps - delta)
    nu = 1.5 + gam
    inv_V_pref = 1.0 / (1.0 + c_V * eps)

    # Stage 1: Imaginary-axis backward integration z = 1 - i t, t: 20 -> 0
    # (At T_max=20, exp(-2*20) ~ 4e-18 < machine epsilon, avoiding Hankel underflow.)
    T_max = 20.0
    def rhs_imag(t, Y):
        z = 1.0 - 1j * t
        Ga = Y[0] + 1j * Y[1]
        Om1 = Y[2] + 1j * Y[3]
        Om0 = om0_sr(z, gam)
        om2 = 1.0 - (nu**2 - 0.25) / (z**2)
        inv_V = inv_V_pref * (z**(4.0 + 2.0 * eps))
        dGa = 4.0 * Om0 * Ga + 0.5 * inv_V * (Om0**2 - om2)**2
        dOm1 = 2.0 * Om0 * Om1 - 3.0 * Ga - 1.5 * inv_V * Om0 * (Om0**2 - om2)
        return [dGa.real, dGa.imag, dOm1.real, dOm1.imag]

    sol1 = solve_ivp(rhs_imag, [T_max, 0.0], [0.0, 0.0, 0.0, 0.0],
                     method='DOP853', rtol=1e-13, atol=1e-15)
    Ga_1 = sol1.y[0, -1] + 1j * sol1.y[1, -1]
    Om1_1 = sol1.y[2, -1] + 1j * sol1.y[3, -1]

    # Stage 2: Scaled log-time N = -ln(xi) integration from N = 0 to max(N_list)
    p4 = 4.0 + 4.0 * gam
    p2 = 2.0 + 2.0 * gam
    p1 = 1.0 + 2.0 * eps
    alpha_sr = 2.0 * (gam - eps)  # = 2*(eps - delta) for scalar, 0 for tensor!

    def rhs_N(N, Y):
        gR, gI, wR, wI = Y
        xi = math.exp(-N)
        Om0 = om0_sr(xi, gam)
        Re0, Im0 = Om0.real, Om0.imag
        xi_Re0 = xi * Re0
        xi_Im0 = xi * Im0
        D_R = (xi_Re0**2 - xi_Im0**2) - xi**2 + (nu**2 - 0.25)
        D_I = 2.0 * xi_Re0 * xi_Im0
        Re0_sc = Re0 * math.exp(p2 * N)
        D_I_sc = 2.0 * Re0_sc * xi_Im0
        ex_sr = math.exp(alpha_sr * N)
        xi_ReSGa_ep1 = 0.5 * inv_V_pref * (D_R**2 - D_I**2)
        xi_ImSGa_ep4 = inv_V_pref * D_R * D_I_sc * ex_sr
        xi_ImSOm1_ep2 = -1.5 * inv_V_pref * ex_sr * (xi_Re0 * D_I + xi_Im0 * D_R)
        xi_ReSOm1_ep2 = -1.5 * inv_V_pref * ex_sr * (xi_Re0 * D_R - xi_Im0 * D_I)
        dgR = (p4 + 4.0 * xi_Im0) * gR + (4.0 * Re0_sc * ex_sr) * gI + xi_ImSGa_ep4
        dgI = (p1 + 4.0 * xi_Im0) * gI - (4.0 * Re0_sc * math.exp((p1 - p4 - p2 - 1.0) * N)) * gR - xi_ReSGa_ep1
        dwR = (p2 + 2.0 * xi_Im0) * wR + (2.0 * xi_Re0) * wI - (3.0 * ex_sr) * gI + xi_ImSOm1_ep2
        dwI = (p2 + 2.0 * xi_Im0) * wI - (2.0 * xi_Re0) * wR + (3.0 * math.exp((-p2 - 1.0) * N)) * gR - xi_ReSOm1_ep2
        return [dgR, dgI, dwR, dwI]

    sol2 = solve_ivp(rhs_N, [0.0, max(N_list)], [Ga_1.real, Ga_1.imag, Om1_1.real, Om1_1.imag],
                     t_eval=N_list, method='DOP853', rtol=1e-12, atol=1e-14)
    out = {}
    for idx, N in enumerate(N_list):
        gR, gI, wR, wI = sol2.y[:, idx]
        xi = math.exp(-N)
        Re0_sc = om0_sr(xi, gam).real * math.exp(p2 * N)
        t_om1 = -wR / Re0_sc
        t_ga = -1.5 * gR / (Re0_sc**2)
        out[N] = (t_om1 + t_ga, t_om1, t_ga, 4.0 * t_ga)
    return out, Ga_1, Om1_1

N_eval = [0.0, 5.0, 10.0, 20.0, 40.0, 55.0, 56.0, 60.0]

# Check de Sitter vs exact CK21
res_dS, Ga1_dS, Om1_dS = solve_unitary_sr(0.0, 0.0, N_eval)
err_Ga1 = abs(Ga1_dS - gamma_ck21(1.0)) / abs(gamma_ck21(1.0))
err_Om1 = abs(Om1_dS - om1_ck21(1.0)) / abs(om1_ck21(1.0))
ck21_asymp_60 = 4.0 - 2.0 * np.euler_gamma - 2.0 * math.log(2.0) + 2.0 * 60.0
err_dS_60 = abs(res_dS[60.0][0] - ck21_asymp_60)
print(f"CK21 de Sitter verification: rel_err(Ga, xi=1)={err_Ga1:.2e}, rel_err(Om1, xi=1)={err_Om1:.2e}, "
      f"|delta(N=60) - asymp|={err_dS_60:.2e}")
assert err_Ga1 < 1e-12 and err_Om1 < 1e-12 and err_dS_60 < 1e-10

# Solve Starobinsky, BK18, Tensor, and Blue-tilted cases
res_staro, _, _ = solve_unitary_sr(eps_staro, delta_staro, N_eval, c_V=11.0/3.0)
res_BK18, _, _ = solve_unitary_sr(eps_BK18, delta_BK18, N_eval, c_V=11.0/3.0)
res_staro_T, _, _ = solve_unitary_sr(eps_staro, delta_staro, N_eval, c_V=11.0/3.0, tensor=True)
res_BK18_T, _, _ = solve_unitary_sr(eps_BK18, delta_BK18, N_eval, c_V=11.0/3.0, tensor=True)
res_blue, _, _ = solve_unitary_sr(0.005, 0.02, N_eval, c_V=11.0/3.0)

# Verify exact analytical asymptotic derivative d(delta)/dN = A_SR * exp(alpha_SR * N)!
for name, eps_v, del_v, res_v, is_T in [
    ("de Sitter", 0.0, 0.0, res_dS, False),
    ("Starobinsky S", eps_staro, delta_staro, res_staro, False),
    ("BK18 max-r S", eps_BK18, delta_BK18, res_BK18, False),
    ("Starobinsky T", eps_staro, delta_staro, res_staro_T, True),
    ("BK18 max-r T", eps_BK18, delta_BK18, res_BK18_T, True),
    ("Blue-tilted S", 0.005, 0.02, res_blue, False),
]:
    a_sr = 0.0 if is_T else 2.0 * (eps_v - del_v)
    A_an = A_SR_analytic(eps_v, del_v, c_V=11.0/3.0, tensor=is_T)
    # Exact integral from N=55 to N=56:
    inc_num = res_v[56.0][0] - res_v[55.0][0]
    inc_an = A_an if abs(a_sr) < 1e-14 else A_an * (math.exp(a_sr * 56.0) - math.exp(a_sr * 55.0)) / a_sr
    rel_diff = abs(inc_num - inc_an) / abs(inc_an)
    print(f"  {name:14s}: alpha_SR={a_sr:+.5f}, A_SR={A_an:.6f}, delta(N=0)={res_v[0.0][0]:.5f}, "
          f"delta(N=55)={res_v[55.0][0]:8.3f}, kurt(N=55)={res_v[55.0][3]:8.2f}, "
          f"d(delta)/dN rel_err={rel_diff:.2e}")
    assert rel_diff < 1e-6, f"Analytic growth formula mismatch for {name}: {rel_diff}"

# Clock-foliation sensitivity check (Coordinator Check #2): c_V in {11/3, 4, 5}
print("Clock-foliation sensitivity check (c_V in {11/3 [BKK], 4 [a-clock], 5 [conf-clock]}):")
for label, eps_v, del_v in [("Starobinsky", eps_staro, delta_staro), ("BK18 max-r", eps_BK18, delta_BK18)]:
    d55_vals = []
    for cname, cV in [("BKK tangent (11/3)", 11.0/3.0), ("scale-factor (4)", 4.0), ("conformal (5)", 5.0)]:
        r_c, _, _ = solve_unitary_sr(eps_v, del_v, [0.0, 55.0], c_V=cV)
        d55_vals.append(r_c[55.0][0])
    spread_pct = 100.0 * (max(d55_vals) - min(d55_vals)) / d55_vals[0]
    print(f"  {label:11s}: delta(N=55) = [{d55_vals[0]:.4f}, {d55_vals[1]:.4f}, {d55_vals[2]:.4f}] "
          f"(max spread = {spread_pct:.3f}%)")
    assert spread_pct < 0.35

# BKK-2 (1611.02932) & KTV16 (1609.02830) exact coefficients
beta_dS_BKK = (3.0 * math.e**4 * expi(-2.0) + 9.0 * expi(2.0) - math.e**2) / (4.0 * math.e**2)
beta_eps_BKK = -1.98   # Eq. (84) of 1611.02932
beta_gam_BKK = 2.56    # Eq. (85) of 1611.02932
c_BKK_staro = beta_dS_BKK + (beta_eps_BKK + 2.0 * beta_gam_BKK) * eps_staro - beta_gam_BKK * delta_staro
c_BKK_BK18 = beta_dS_BKK + (beta_eps_BKK + 2.0 * beta_gam_BKK) * eps_BK18 - beta_gam_BKK * delta_BK18

# KTV16 (1609.02830, Eq. 108 & 118): c_KTV = 1 - (7/18)*(1 - ns - r/8)*N_k = 1 - (7/9)*(eps - delta)*N_k
c_KTV_staro = 1.0 - (7.0 / 9.0) * (eps_staro - delta_staro) * N_star
c_KTV_BK18 = 1.0 - (7.0 / 9.0) * (eps_BK18 - delta_BK18) * N_star
print(f"BKK-2 exact beta_dS = {beta_dS_BKK:.6f} (published: 0.988)")
print(f"  c_BKK(Starobinsky) = {c_BKK_staro:.5f}, c_BKK(BK18) = {c_BKK_BK18:.5f}")
print(f"KTV16 (N*=55): c_KTV(Starobinsky) = {c_KTV_staro:+.5f}, c_KTV(BK18) = {c_KTV_BK18:+.5f}")
assert abs(beta_dS_BKK - 0.98759004) < 1e-6

# Summary of primordial dimensionless WDW amplitudes A_WDW(k_*) = c_scheme * kappa * H_*^2 at k = k_bar:
c_unit_hor_staro = res_staro[0.0][0]   # exact at xi=1
c_unit_hor_BK18 = res_BK18[0.0][0]
c_unit_end_staro = res_staro[55.0][0]  # at N*=55
c_unit_end_BK18 = res_BK18[55.0][0]
c_CK21_dS_asymp = 4.0 - 2.0 * np.euler_gamma - 2.0 * math.log(2.0)  # 1.459274

# ==============================================================================
# 3. POST-INFLATIONARY DIRECT QUANTUM-GRAVITY SUPPRESSION BOUNDS
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: POST-INFLATIONARY DIRECT QG EVOLUTION SUPPRESSION BOUNDS")
print("=" * 78)
# Friedmann H(z) in GeV for radiation, equality, recombination, Euclid z=1, today z=0
# At T_reh in radiation domination: H_reh = sqrt(pi^2 g_* / 90) * T_reh^2 / M_Pl (g_* = 106.75 SM)
g_star_SM = 106.75
def H_rad_GeV(T_GeV):
    return math.sqrt(math.pi**2 * g_star_SM / 90.0) * (T_GeV**2) / M_Pl_GeV

epochs = [
    ("Inflation (BK18 max r=0.036)", H_BK18_GeV),
    ("Inflation (Starobinsky N*=55)", H_staro_GeV),
    ("Reheating (T_reh=1e12 GeV)", H_rad_GeV(1e12)),
    ("Reheating (T_reh=1e9 GeV)", H_rad_GeV(1e9)),
    ("Equality (z_eq=3400)", H0_GeV * E_z(3400.0)),
    ("Recombination (z*=1089.9)", H0_GeV * E_z(z_rec)),
    ("Euclid bin 1 (z=1.0)", H0_GeV * E_z(1.0)),
    ("Today (z=0.0)", H0_GeV),
]
for label, H_val in epochs:
    kH2 = kappa_GeV_m2 * H_val**2
    rat_staro = (H_val / H_staro_GeV)**2
    rat_BK18 = (H_val / H_BK18_GeV)**2
    print(f"  {label:32s}: H={H_val:.3e} GeV, kappa*H^2={kH2:.3e}, "
          f"(H/H_Staro)^2={rat_staro:.2e}, (H/H_BK18)^2={rat_BK18:.2e}")

# Donoghue 1-loop EFT gravitational potential correction (41/(10 pi)) * l_P^2 * k_phys^2 at k=0.1 Mpc^-1, z=1.0
k_phys_z1 = 0.1 * (1.0 + 1.0) / Mpc_to_m   # m^-1
donoghue_corr = (41.0 / (10.0 * math.pi)) * (l_P_m * k_phys_z1)**2
print(f"Donoghue 1-loop EFT potential shift at k=0.1 Mpc^-1, z=1.0: (41/10pi)(l_P k_phys)^2 = {donoghue_corr:.3e}")
assert kappa_GeV_m2 * (H0_GeV * E_z(1.0))**2 < 1e-120
assert donoghue_corr < 1e-115

# ==============================================================================
# 4. EUCLID SPECTROSCOPIC H-ALPHA GALAXY POWER SPECTRUM WITH GR PROJECTION
#    Sources:
#    - Euclid Collaboration: Blanchard et al. 2020 (1910.09273, Tables 2-3)
#    - Maartens et al. 2021 (2107.13401, Appendix A.2, Model 3 fits)
#    - Jeong, Schmidt & Hirata 2012 (1107.5427, Eqs. 100-102, 105, 109)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: EUCLID H-ALPHA OBSERVED P_gg(k, mu, z) & GR HORIZON EFFECTS")
print("=" * 78)

# Euclid Table 3 bins (1910.09273): (z_min, z_max, z_mean, n_g [h^3 Mpc^-3], V_s [Gpc^3 h^-3], b_1)
euclid_bins = [
    (0.90, 1.10, 1.00, 6.86e-4,  7.94, 1.46),
    (1.10, 1.30, 1.20, 5.58e-4,  9.15, 1.61),
    (1.30, 1.50, 1.40, 4.21e-4, 10.05, 1.75),
    (1.50, 1.80, 1.65, 2.61e-4, 16.22, 1.90),
]

def Q_euclid(z):
    return 0.583 + 2.02 * z - 0.568 * z**2 + 0.0411 * z**3

def be_euclid(z):
    return -7.29 + 0.470 * z + 1.17 * z**2 - 0.290 * z**3

def jsh_coeffs(z, b1, Q_val, be_val):
    """Jeong, Schmidt & Hirata (2012, arXiv:1107.5427) Eqs. (101)-(102) & (105)."""
    omm = Om_m_z(z)
    f_val = f_map[z]
    chi = chi_z(z)
    calH = H_conf_Mpc(z)  # a H = H / (1+z)
    # Note (1+z)/(chi H) = 1 / (chi * calH)!
    C_val = 1.5 * omm - (2.0 / (chi * calH)) * (1.0 - Q_val) - 2.0 * Q_val
    A_val = 1.5 * omm * (be_val * (1.0 - 2.0 * f_val / (3.0 * omm)) + 1.0 + 2.0 * f_val / omm
                         + C_val - f_val - 2.0 * Q_val)
    B_val = f_val * (be_val + C_val - 1.0)
    return C_val, A_val, B_val

def P_gg_factor_obs(k_Mpc, mu, z, b1, A_gr, B_gr):
    """Ratio P_gg^obs(k, mu, z) / P_mm^(syn)(k, z) from JSH12 Eq. (105)."""
    x = k_Mpc / H_conf_Mpc(z)
    kaiser = b1 + f_map[z] * mu**2
    return kaiser**2 + 2.0 * kaiser * (A_gr / x**2) + (A_gr**2 / x**4) + (mu**2 * B_gr**2 / x**2)

def P_gg_monopole_factor(k_Mpc, z, b1, A_gr, B_gr):
    """Angle-averaged monopole ratio P_gg^(l=0)(k,z) / P_mm^(syn)(k,z) from JSH12 Eq. (109)."""
    x = k_Mpc / H_conf_Mpc(z)
    f_val = f_map[z]
    kaiser_0 = b1**2 + (2.0 / 3.0) * b1 * f_val + (1.0 / 5.0) * f_val**2
    return kaiser_0 + (2.0 * (b1 + f_val / 3.0) * A_gr + B_gr**2 / 3.0) / x**2 + A_gr**2 / x**4

V_tot_Mpc3 = 0.0
print(f"{'z_bin':>11} | {'b1':>4} | {'Q(z)':>6} | {'be(z)':>7} | {'C(z)':>7} | {'A(z)':>7} | {'B(z)':>7} | {'V [Gpc^3]':>9} | {'k_min':>10}")
bin_meta = {}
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
print(f"Total Euclid H-alpha volume = {V_tot_Mpc3/1e9:.2f} Gpc^3 ({sum(b[4] for b in euclid_bins):.2f} h^-3 Gpc^3)")

# Table of conventional P_gg^(l=0)(k, z=1.0) and linear WDW corrections across scales!
z_ref = 1.0
b1_r, Q_r, be_r, A_r, B_r, _, _, _ = bin_meta[z_ref]
# Primary benchmark amplitudes at k_bar = k_* = 0.05 Mpc^-1 (and also show k_bar = 1/eta_0 ratio = (k_IR_hor/k_pivot)^3)
ir_box_ratio = (k_IR_hor / k_pivot)**3  # 2.808e-9
print(f"\nRatio (k_IR / k_*)^3 = ({k_IR_hor:.4e} / {k_pivot})^3 = {ir_box_ratio:.4e}")

print(f"\nEuclid H-alpha monopole P_gg^(l=0)(k, z=1.0) [Mpc^3] & linear WDW Delta P_gg / P_gg (for k_bar = k_* = 0.05 Mpc^-1):")
print(f"{'k [Mpc^-1]':>10} | {'x=k/calH':>8} | {'P_gg^0 [Mpc^3]':>14} | {'GR/Kais':>8} | {'BKK(BK18)':>11} | {'Unit-hor(BK18)':>14} | {'Unit-N55(Staro)':>15} | {'Unit-N55(BK18)':>14}")
k_table = [2e-4, 5e-4, 1e-3, 3e-3, 1e-2, 5e-2, 1e-1, 1.5e-1]
for kv in k_table:
    Pmm = P_mm_lin(kv, z_ref)
    fac_obs = P_gg_monopole_factor(kv, z_ref, b1_r, A_r, B_r)
    fac_kais = b1_r**2 + (2.0/3.0)*b1_r*f_map[z_ref] + 0.2*f_map[z_ref]**2
    Pgg0 = Pmm * fac_obs
    x_v = kv / H_conf_Mpc(z_ref)
    # Scale factors:
    # BKK-2: c_BKK * kappa H_*^2 * (k_*/k)^(3 + 2 eps)
    # Unitary horizon crossing (xi=1): c_unit_hor * kappa H_*^2 * (k_*/k)^(3 + 2 eps)
    # Unitary end-of-inflation (fixed eta_end, N*=55 at k_*): c_unit_end * kappa H_*^2 * (k_*/k)^(4 - ns)
    # (note: exact N_k = N_* - ln(k/k_*) -> exact scaling (k_*/k)^(4-ns) at leading exponential!)
    d_BKK_BK18 = c_BKK_BK18 * kappa_H2_BK18 * ((k_pivot / kv)**(3.0 + 2.0 * eps_BK18))
    d_Uhor_BK18 = c_unit_hor_BK18 * kappa_H2_BK18 * ((k_pivot / kv)**(3.0 + 2.0 * eps_BK18))
    d_U55_Staro = c_unit_end_staro * kappa_H2_staro * ((k_pivot / kv)**(4.0 - ns_staro))
    d_U55_BK18 = c_unit_end_BK18 * kappa_H2_BK18 * ((k_pivot / kv)**(4.0 - ns))
    print(f"{kv:10.4f} | {x_v:8.3f} | {Pgg0:14.4e} | {fac_obs/fac_kais:8.3f} | {d_BKK_BK18:11.3e} | {d_Uhor_BK18:14.3e} | {d_U55_Staro:15.3e} | {d_U55_BK18:14.3e}")

# Verify asymptotic log slopes of Delta P_gg^(l=0)(k, z=1.0) in the 3 regimes (for pure k^-3 WDW correction):
def dPgg_lin_slope(k_val):
    dk = 1e-4 * k_val
    f1 = P_mm_lin(k_val - dk, z_ref) * P_gg_monopole_factor(k_val - dk, z_ref, b1_r, A_r, B_r) * (k_pivot / (k_val - dk))**3
    f2 = P_mm_lin(k_val + dk, z_ref) * P_gg_monopole_factor(k_val + dk, z_ref, b1_r, A_r, B_r) * (k_pivot / (k_val + dk))**3
    return (math.log(f2) - math.log(f1)) / (math.log(k_val + dk) - math.log(k_val - dk))

sl_ultra = dPgg_lin_slope(1e-5)   # k << calH -> ns - 7 = -6.0351
sl_inter = dPgg_lin_slope(2e-3)   # calH << k << k_eq -> approx ns - 3 = -2.0351
print(f"Asymptotic log-slopes d ln(Delta P_gg^(l=0)) / d ln k (for k^-3 WDW):")
print(f"  k=1e-5 Mpc^-1 (k << calH):        slope = {sl_ultra:.4f} (exact ns - 7 = {ns - 7.0:.4f})")
print(f"  k=2e-3 Mpc^-1 (calH < k < k_eq):  slope = {sl_inter:.4f} (pure super-eq ns - 3 = {ns - 3.0:.4f})")
assert abs(sl_ultra - (ns - 7.0)) < 0.02

# ==============================================================================
# 5. 1-LOOP SPT NONLINEAR MODE-COUPLING SPILLOVER & QUADRATIC BIAS SENSITIVITY
#    - Exact IR-safe 2D Gauss-Legendre integration of Delta P_22 + Delta P_13
#    - Analytic separate-universe theorem C_SU(n) = 2519/2205 - (23/42)n + (1/10)n^2
#    - Both k^-3 and unitary slow-roll k^{-(4-ns)} scalings
#    - Quadratic & tidal bias sensitivity (McDonald & Roy 2009, Lazeyras+2016)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: 1-LOOP SPT NONLINEAR MODE-COUPLING SPILLOVER & BIAS SENSITIVITY")
print("=" * 78)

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

# Verify C_SU_analytic against direct numerical soft limit of 2D kernel on power laws!
_x_gl_t, _w_gl_t = np.polynomial.legendre.leggauss(64)
for n_test in [-2.0, -1.5, 0.0, 1.0]:
    r_t = 1e-3
    s_t = np.sqrt(1.0 + r_t**2 - 2.0 * r_t * _x_gl_t)
    ker22 = ((3.0 * r_t + 7.0 * _x_gl_t - 10.0 * r_t * _x_gl_t**2)**2) / (s_t**4)
    c_num = 0.5 * ((2.0 / 98.0) * np.sum(_w_gl_t * (s_t**n_test) * ker22) + (1.0 / 252.0) * K13_exact(r_t)) / (r_t**2)
    c_an = C_SU_analytic(n_test)
    assert abs(c_num - c_an) < 1e-5, f"C_SU mismatch at n={n_test}: {c_num} vs {c_an}"
print("Verified exact SPT separate-universe kernel C_SU(n) = 2519/2205 - (23/42)n + (1/10)n^2 to < 1e-5!")

def compute_1loop_wdw(k_Mpc, z, power_p=3.0, smooth=False, k_ir=1e-5, k_uv=10.0, include_bias=None):
    """Exact IR-safe 1-loop SPT (+ optional 1-loop Eulerian bias) linearized in
    Delta P_lin(q) = A_WDW * (k_pivot / q)^power_p * P_lin(q).
    Returns: (P1loop/Plin, dP1loop_mm/dPlin, dP1loop_mm/Plin, extra_bias_dict)
    """
    P_k = P_mm_lin(k_Mpc, z, smooth=smooth)
    f_k = (k_pivot / k_Mpc)**power_p
    x_gl, w_gl = np.polynomial.legendre.leggauss(64)
    u_min = math.log(k_ir / k_Mpc)
    u_max = math.log(k_uv / k_Mpc)
    u_split = math.log(0.5)
    tot_std = 0.0
    tot_wdw = 0.0
    # Optional 1-loop bias integrals (McDonald & Roy 2009, 0902.0991, Eq. 24):
    # Delta P_b2d(k)   = int d^3q/(2pi)^3 F_2(q, k-q) [f(q)+f(p)] P(q) P(p)         (coeff: 2 b1 b2)
    # Delta P_bs2d(k)  = int d^3q/(2pi)^3 F_2(q, k-q) S_2(q, k-q) [f(q)+f(p)] P P   (coeff: 2 b1 b_{s2})
    # Delta P_b22(k)   = int d^3q/(2pi)^3 [f(q)+f(p)] P(q) P(p)  (- k->0 white noise, coeff: 1/2 b2^2)
    # Delta P_b2s2(k)  = int d^3q/(2pi)^3 S_2(q, k-q) [f(q)+f(p)] P P (- k->0 WN,     coeff: b2 b_{s2})
    # Delta P_bs22(k)  = int d^3q/(2pi)^3 S_2(q, k-q)^2 [f(q)+f(p)] P P (- k->0 WN,   coeff: 1/2 b_{s2}^2)
    tot_b2d_wdw = 0.0
    tot_bs2d_wdw = 0.0
    tot_b22_wdw = 0.0
    tot_b2s2_wdw = 0.0
    tot_bs22_wdw = 0.0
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
                I22_std, I22_wdw = 0.0, 0.0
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
                    # F2(q, k-q) = (3 r + 7 x - 10 r x^2) / (14 r s^2)
                    # S2(q, k-q) = (q.(k-q))^2 / (q^2 |k-q|^2) - 1/3 = ((x - r)/s)^2 - 1/3
                    # Measure: 2 * (2 pi k^3 r^3 du dx / (8 pi^3)) = (k^3 / (2 pi^2)) r^3 du dx (factor 2 for q < |k-q|!)
                    F2_val = (3.0 * r + 7.0 * xs - 10.0 * r * xs**2) / (14.0 * r * s**2)
                    S2_val = ((xs - r) / s)**2 - 1.0 / 3.0
                    pref_b = (k_Mpc**3 / (2.0 * math.pi**2)) * (r**3) * Pq
                    tot_b2d_wdw += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * F2_val))
                    tot_bs2d_wdw += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * F2_val * S2_val))
                    tot_b22_wdw += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp)))
                    tot_b2s2_wdw += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * S2_val))
                    tot_bs22_wdw += wu * pref_b * float(np.sum(wxs * Pp * (fq + fp) * (S2_val**2)))
            tot_std += wu * (I22_std + I13_std)
            tot_wdw += wu * (I22_wdw + I13_wdw)

    extra = None
    if include_bias is not None:
        b1_v, b2_v, bs2_v = include_bias
        # Subtract exact k=0 white-noise integral int d^3q/(2pi)^3 2 f(q) P(q)^2 from tot_b22_wdw:
        wn_b22, _ = quad(lambda lnq: (math.exp(lnq)**3 / (2.0 * math.pi**2)) * 2.0
                         * ((k_pivot / math.exp(lnq))**power_p) * (P_mm_lin(math.exp(lnq), z, smooth=smooth)**2),
                         math.log(k_ir), math.log(k_uv), limit=200)
        dP_b22_sub = tot_b22_wdw - wn_b22
        dP_b2s2_sub = tot_b2s2_wdw - (2.0 / 3.0) * wn_b22
        dP_bs22_sub = tot_bs22_wdw - (4.0 / 9.0) * wn_b22
        # McDonald & Roy (2009, 0902.0991) Eq. (24) with delta_g = b1 delta + (1/2) b2 delta^2 + (1/2) b_s2 s^2:
        dP_gg_lin = (b1_v**2) * f_k * P_k
        dP_gg_mm1l = (b1_v**2) * tot_wdw
        dP_gg_b2d = 2.0 * b1_v * b2_v * tot_b2d_wdw
        dP_gg_bs2d = 2.0 * b1_v * bs2_v * tot_bs2d_wdw
        dP_gg_quad_kdep = (0.5 * (b2_v**2) * tot_b22_wdw
                           + b2_v * bs2_v * tot_b2s2_wdw
                           + 0.5 * (bs2_v**2) * tot_bs22_wdw)
        dP_gg_quad_sub = (0.5 * (b2_v**2) * dP_b22_sub
                          + b2_v * bs2_v * dP_b2s2_sub
                          + 0.5 * (bs2_v**2) * dP_bs22_sub)
        dP_wn_const = (0.5 * (b2_v**2) + (2.0 / 3.0) * b2_v * bs2_v + (2.0 / 9.0) * (bs2_v**2)) * wn_b22
        extra = {
            "mm_1l_over_lin": dP_gg_mm1l / dP_gg_lin,
            "b2d_over_lin": dP_gg_b2d / dP_gg_lin,
            "bs2d_over_lin": dP_gg_bs2d / dP_gg_lin,
            "quad_kdep_over_lin": dP_gg_quad_kdep / dP_gg_lin,
            "quad_sub_over_lin": dP_gg_quad_sub / dP_gg_lin,
            "tot_kdep_over_lin": (dP_gg_mm1l + dP_gg_b2d + dP_gg_bs2d + dP_gg_quad_kdep) / dP_gg_lin,
            "tot_sub_over_lin": (dP_gg_mm1l + dP_gg_b2d + dP_gg_bs2d + dP_gg_quad_sub) / dP_gg_lin,
            "dP_wn_const": dP_wn_const,
        }
    return tot_std / P_k, tot_wdw / (f_k * P_k), tot_wdw / P_k, extra

# Compare BAO vs Smooth No-Wiggle vs Analytic Separate-Universe Formula at z=1.0 for BOTH p=3 and p=4-ns!
print(f"1-Loop SPT spillover at z = 1.0 (unit A_WDW = 1 at k_bar = 0.05 Mpc^-1):")
print(f"{'k [Mpc^-1]':>10} | {'P1l/Plin':>9} | {'dP1l/dPlin(p=3)':>15} | {'dP1l/dPlin(4-ns)':>16} | {'dP1l/Plin(NW)':>13} | {'C_SU*dSigL^2':>12}")
for kv in [0.003, 0.01, 0.03, 0.05, 0.08, 0.10, 0.15, 0.20]:
    r_std, r_p3, dp_p3, _ = compute_1loop_wdw(kv, 1.0, power_p=3.0, smooth=False)
    _, r_sr, dp_sr, _ = compute_1loop_wdw(kv, 1.0, power_p=4.0 - ns, smooth=False)
    _, r_nw, dp_nw, _ = compute_1loop_wdw(kv, 1.0, power_p=3.0, smooth=True)
    dk = 1e-4 * kv
    n_eff = (math.log(P_mm_lin(kv + dk, 1.0, smooth=True)) - math.log(P_mm_lin(kv - dk, 1.0, smooth=True))) / (math.log(kv + dk) - math.log(kv - dk))
    dSigL2, _ = quad(lambda lnq: (math.exp(lnq)**3 / (2.0 * math.pi**2)) * P_mm_lin(math.exp(lnq), 1.0, smooth=True)
                     * (k_pivot / math.exp(lnq))**3, math.log(1e-5), math.log(0.5 * kv), limit=200)
    su_pred = C_SU_analytic(n_eff) * dSigL2
    print(f"{kv:10.4f} | {r_std:+9.4f} | {r_p3:+15.4f} | {r_sr:+16.4f} | {dp_nw:+13.5f} | {su_pred:+12.5f}")
    if kv >= 0.05:
        assert abs(dp_nw - su_pred) / abs(dp_nw) < 0.04, f"SU theorem mismatch at k={kv}"

# Check IR-convergence for BOTH p=3 and p=4-ns at k=0.10 Mpc^-1, z=1.0
print("\nIR-cutoff convergence check at k = 0.10 Mpc^-1, z = 1.0:")
for p_val, plab in [(3.0, "p = 3 (ns-1 > -1)"), (4.0 - ns, "p = 4-ns (2ns-2 > -1)")]:
    vals = [compute_1loop_wdw(0.10, 1.0, power_p=p_val, k_ir=kir)[1] for kir in [1e-4, 1e-5, 1e-6]]
    rel_change = abs(vals[2] - vals[1]) / abs(vals[2])
    print(f"  {plab:24s}: k_ir=1e-4 -> {vals[0]:+.5f}, 1e-5 -> {vals[1]:+.5f}, 1e-6 -> {vals[2]:+.5f} (shift 1e-5..1e-6: {100*rel_change:.3f}%)")
    assert rel_change < 0.002

# Find crossover scale k_cross(z) where |dP_1loop_mm| = |dP_lin_mm| for p=3 across redshifts z = 0, 1.0, 1.2, 1.4, 1.65
print("\nCrossover scale k_cross(z) where Delta P_1loop_mm = Delta P_lin_mm (smooth NW & full BAO, p=3):")
for zv in [0.0, 1.0, 1.2, 1.4, 1.65]:
    # Bisection on smooth NW (monotonic!) and BAO
    lo, hi = 0.02, 0.12
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if compute_1loop_wdw(mid, zv, power_p=3.0, smooth=True)[1] < 1.0:
            lo = mid
        else:
            hi = mid
    kc_nw = 0.5 * (lo + hi)
    lo, hi = 0.02, 0.12
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if compute_1loop_wdw(mid, zv, power_p=3.0, smooth=False)[1] < 1.0:
            lo = mid
        else:
            hi = mid
    kc_bao = 0.5 * (lo + hi)
    print(f"  z={zv:4.2f} (D_MD={D_md_map[zv]:.4f}): k_cross(NW) = {kc_nw:.4f} Mpc^-1, k_cross(BAO) = {kc_bao:.4f} Mpc^-1")

# Quadratic & tidal bias sensitivity check (Lazeyras et al. 2016, 1511.01096 Sec. 5 Eq. 19 + co-evolution b_s2 = -4/7 (b1-1))
print("\nQuadratic & tidal 1-loop bias sensitivity (Lazeyras+16 b2(b1) & co-evolution b_s2 = -4/7(b1-1)):")
for zv, b1_v in [(1.0, 1.46), (1.65, 1.90)]:
    b2_v = 0.412 - 2.143 * b1_v + 0.929 * b1_v**2 + 0.008 * b1_v**3
    bs2_v = -(4.0 / 7.0) * (b1_v - 1.0)
    print(f"  Euclid z={zv:.2f}: b1={b1_v:.2f}, b2={b2_v:+.3f}, b_s2={bs2_v:+.3f}")
    for kv in [0.05, 0.10, 0.15]:
        _, _, _, ex = compute_1loop_wdw(kv, zv, power_p=3.0, smooth=False, include_bias=(b1_v, b2_v, bs2_v))
        print(f"    k={kv:.2f} Mpc^-1: mm_1l={ex['mm_1l_over_lin']:+6.2f}, b2d={ex['b2d_over_lin']:+6.2f}, "
              f"bs2d={ex['bs2d_over_lin']:+5.2f}, quad(kdep/sub)={ex['quad_kdep_over_lin']:+5.2f}/{ex['quad_sub_over_lin']:+6.2f} "
              f"=> tot(kdep/sub)={ex['tot_kdep_over_lin']:+6.2f}/{ex['tot_sub_over_lin']:+6.2f} "
              f"(dP_WN={ex['dP_wn_const']:.2e})")

# ==============================================================================
# 6. OBSERVABILITY: MULTI-TRACER COSMIC-VARIANCE NO-GO, 3D FISHER BOUNDS,
#    & CORRECTION OF BKK-2 / CKM23 CMB QUADRUPOLE ESTIMATE
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 6: MULTI-TRACER NO-GO PROOF, 3D FISHER FORECASTS, & CMB CORRECTION")
print("=" * 78)

# 6A. Numerical verification of Seljak (2009, 0807.1770) multi-tracer Fisher matrix!
# Consider two tracers with biases b_a=2.0, b_b=1.0, exact correlation r_ab=1,
# covariance C = [[b_a^2 P + N_a, b_a b_b P], [b_a b_b P, b_b^2 P + N_b]] for a single Fourier mode!
# Parameter 1: universal primordial WDW amplitude A_WDW: P -> P * (1 + A_WDW * g_k)
#   dC/dA = g_k * P * [[b_a^2, b_a b_b], [b_a b_b, b_b^2]]
# Parameter 2: local f_NL: b_i -> b_i + Delta_b_i * f_NL, with Delta_b_i = (b_i - 1) * c_k
# Compute F = (1/2) Tr[C^{-1} (dC/dtheta) C^{-1} (dC/dtheta)] as shot noise N_a, N_b -> 0!
def single_mode_fisher_2tracer(P_m, b_a, b_b, n_bar):
    # Exact analytic 2x2 determinant (avoids catastrophic cancellation of b_a^2 b_b^2 P_m^2 at n_bar*P_m >> 1):
    Na = 1.0 / n_bar
    Nb = 1.0 / n_bar
    det = Na * Nb + P_m * (b_a**2 * Nb + b_b**2 * Na)
    Cinv = np.array([[b_b**2 * P_m + Nb, -b_a * b_b * P_m],
                     [-b_a * b_b * P_m, b_a**2 * P_m + Na]]) / det
    # Universal primordial WDW shift (unit g_k = 1):
    dC_wdw = P_m * np.array([[b_a**2, b_a * b_b], [b_a * b_b, b_b**2]])
    F_wdw = 0.5 * np.trace(Cinv @ dC_wdw @ Cinv @ dC_wdw)
    # Local f_NL shift (unit c_k = 1, db_a = b_a - 1, db_b = b_b - 1):
    dba, dbb = b_a - 1.0, b_b - 1.0
    dC_fnl = P_m * np.array([[2*b_a*dba, dba*b_b + b_a*dbb], [dba*b_b + b_a*dbb, 2*b_b*dbb]])
    F_fnl = 0.5 * np.trace(Cinv @ dC_fnl @ Cinv @ dC_fnl)
    return 1.0 / math.sqrt(F_wdw), 1.0 / math.sqrt(F_fnl)

print("Seljak (2009) 2-tracer single-mode error test (b_a=2, b_b=1, P_m=1e4, r_ab=1):")
for nbar in [1e-4, 1e-2, 1.0, 1e4]:
    s_wdw, s_fnl = single_mode_fisher_2tracer(1e4, 2.0, 1.0, nbar)
    print(f"  n*P_m = {nbar*1e4:8.1e}: sigma_2tr(A_WDW) = {s_wdw:.6f} (CV floor sqrt(2)={math.sqrt(2):.6f}), "
          f"sigma_2tr(f_NL) = {s_fnl:.6e} (-> 0!)")
s_wdw_inf, s_fnl_inf = single_mode_fisher_2tracer(1e4, 2.0, 1.0, 1e6)
assert abs(s_wdw_inf - math.sqrt(2.0)) < 1e-6, "2-tracer WDW error MUST hit sqrt(2) CV floor!"
assert s_fnl_inf < 1e-4, "2-tracer f_NL error MUST vanish as shot noise -> 0!"

# 6B. Exact 3D Anisotropic Galaxy Survey Fisher Forecasts for A_WDW (at k_bar = k_* = 0.05 Mpc^-1)!
# F_{AA} = sum_bins V_bin / (8 pi^2) int_{k_min}^{k_max} k^2 dk int_{-1}^{1} dmu [ (d ln P_tot / dA)^2 ]
# where P_tot = P_gg^obs(k, mu, z) + 1/n_g, and d P_tot / dA = (k_*/k)^p * P_gg^obs(k, mu, z)
# Note: factor is V / (4 pi^2) * (1/2) int_{-1}^1 dmu = V / (8 pi^2) because k and -k are identical modes!
# Check: (1/2) * int d^3k/(2pi)^3 = (1/2) * (2 pi / (8 pi^3)) int k^2 dk int_{-1}^1 dmu = 1 / (8 pi^2) int k^2 dk int_{-1}^1 dmu!
# Wait: check standard Tegmark (1997) Eq. (5) / Euclid IST:F (1910.09273):
# F = (V / (8 pi^2)) int k^2 dk int_{-1}^1 dmu [ (n P / (1 + n P)) * (d ln P / d theta) ]^2!
# Wait: verify with 1 mode: int_{shell} d^3k/(2pi)^3 * V = N_modes (real independent modes = N_complex),
# variance of P_hat is 2 P^2 / N_modes => F = (1/2) * (N_modes) * (d ln P)^2 = (1/2) * V/(2pi)^3 * 2pi int k^2 dk dmu = V/(8 pi^2) int k^2 dk dmu!
# EXACT! (For isotropic integrand, int_{-1}^1 dmu = 2 => V / (4 pi^2) int k^2 dk (d ln P)^2, matching Seljak Eq. (266):
# Seljak had (Delta b / b)^2 -> d ln P = 2 Delta b / b -> (V / (4 pi^2)) * 4 (Delta b / b)^2 = (V / pi^2) int (Delta b / b)^2 k^2 dk!! EXACT MATCH!!)

def fisher_survey_1param_and_marg(bins_cfg, k_max=0.10, power_p=3.0, use_global_kmin=False, cvl=False):
    """Compute both 1-parameter and marginalized (over A_s, n_s, and per-bin b_1) Fisher sigma(A_WDW)
    for Delta_zeta(k) = A_WDW * (k_pivot / k)^power_p.
    """
    n_bins = len(bins_cfg)
    # Parameters: [A_WDW, ln(A_s), n_s, b_1^{(0)}, ..., b_1^{(n_bins-1)}]
    n_par = 3 + n_bins
    F_mat = np.zeros((n_par, n_par))
    mu_gl, wmu_gl = np.polynomial.legendre.leggauss(32)
    V_all = sum(b[1] for b in bins_cfg)
    kmin_glob = 2.0 * math.pi / (V_all**(1.0 / 3.0))

    for bi, (zm, Vs_Mpc3, ng_Mpc3, b1, Av, Bv) in enumerate(bins_cfg):
        k_min = kmin_glob if use_global_kmin else (2.0 * math.pi / (Vs_Mpc3**(1.0 / 3.0)))
        # Integrate in u = ln k with 160 Gauss-Legendre points
        t_gl, wt_gl = np.polynomial.legendre.leggauss(160)
        ua, ub = math.log(k_min), math.log(k_max)
        u_arr = 0.5 * (ub - ua) * t_gl + 0.5 * (ub + ua)
        wu_arr = 0.5 * (ub - ua) * wt_gl
        f_z = f_map[zm]
        calH = H_conf_Mpc(zm)
        for u, wu in zip(u_arr, wu_arr):
            kv = math.exp(u)
            Pmm = P_mm_lin(kv, zm)
            x = kv / calH
            kaiser = b1 + f_z * mu_gl**2
            fac = kaiser**2 + 2.0 * kaiser * (Av / x**2) + (Av**2 / x**4) + (mu_gl**2 * Bv**2 / x**2)
            Pgg = Pmm * fac
            # Weight w(k, mu) = [Pgg / (Pgg + 1/ng)]^2 (or 1 for CVL)
            w_sn = np.ones_like(Pgg) if cvl else (Pgg / (Pgg + 1.0 / ng_Mpc3))**2
            # Derivatives of ln Pgg w.r.t. [A_WDW, ln A_s, n_s, b1_bi]
            d_A = np.full_like(mu_gl, (k_pivot / kv)**power_p)
            d_lnAs = np.ones_like(mu_gl)
            d_ns = np.full_like(mu_gl, math.log(kv / k_pivot))
            # d ln Pgg / d b1 = (2 kaiser + 2 Av / x^2) / fac
            d_b1 = (2.0 * kaiser + 2.0 * Av / x**2) / fac
            derivs = [d_A, d_lnAs, d_ns, d_b1]
            idxs = [0, 1, 2, 3 + bi]
            pref = (Vs_Mpc3 / (8.0 * math.pi**2)) * (kv**3) * wu  # k^2 dk = k^3 du
            for a_i, ia in enumerate(idxs):
                for b_i, ib in enumerate(idxs):
                    F_mat[ia, ib] += pref * float(np.sum(wmu_gl * w_sn * derivs[a_i] * derivs[b_i]))

    sig_1p = 1.0 / math.sqrt(F_mat[0, 0])
    cov = np.linalg.inv(F_mat)
    sig_marg = math.sqrt(cov[0, 0])
    return sig_1p, sig_marg, kmin_glob

euclid_fisher_cfg = [(zm, bin_meta[zm][5], bin_meta[zm][6], bin_meta[zm][0], bin_meta[zm][3], bin_meta[zm][4])
                     for zm in z_euclid]

# Idealized full-sky CVL survey z in [0, 3]: V_CVL = (4 pi / 3) * chi(z=3)^3
chi_z3 = chi_z(3.0)
V_CVL_Mpc3 = (4.0 * math.pi / 3.0) * (chi_z3**3)
cvl_cfg = [(1.0, V_CVL_Mpc3, 1e10, 1.5, 0.0, 0.0)]  # shot-noise-free CVL volume bound!

sig_euc_bin_1p, sig_euc_bin_marg, kmin_euc_glob = fisher_survey_1param_and_marg(euclid_fisher_cfg, k_max=0.10, power_p=3.0, use_global_kmin=False)
sig_euc_glb_1p, sig_euc_glb_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, k_max=0.10, power_p=3.0, use_global_kmin=True)
sig_euc_sr_1p, sig_euc_sr_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, k_max=0.10, power_p=4.0-ns, use_global_kmin=False)
sig_euc_glb_sr_1p, sig_euc_glb_sr_marg, _ = fisher_survey_1param_and_marg(euclid_fisher_cfg, k_max=0.10, power_p=4.0-ns, use_global_kmin=True)
sig_cvl_1p, sig_cvl_marg, kmin_cvl = fisher_survey_1param_and_marg(cvl_cfg, k_max=0.10, power_p=3.0, use_global_kmin=True, cvl=True)
sig_cvl_sr_1p, sig_cvl_sr_marg, _ = fisher_survey_1param_and_marg(cvl_cfg, k_max=0.10, power_p=4.0-ns, use_global_kmin=True, cvl=True)

# Analytic check for CVL 1-param Fisher (p=3):
# F_AA = (V / (4 pi^2)) int_{k_min}^{k_max} k^2 (k_*/k)^6 dk = (V k_*^6 / (4 pi^2)) * (1/3) * (k_min^{-3} - k_max^{-3})
# With k_min = 2 pi / V^{1/3} => V * k_min^{-3} = V^2 / (8 pi^3)! Wait: k_min = 2 pi / L => L^3 k_min^{-3} = L^6 / (8 pi^3)?
# NO! V = L^3, k_min^{-3} = L^3 / (8 pi^3) => V k_min^{-3} = V^2 / (8 pi^3)! Wait check dimensions:
# [V] = L^3, [k_min^{-3}] = L^3, [k_*^6] = L^{-6} => dimensionless!!
# Wait: for a cubic box V=L^3, k_min = 2 pi / L => V * k_min^{-3} = L^6/(8 pi^3) = (L / (2 pi))^3 * L^3?!
# Wait: k_min^3 * V = (2 pi)^3 = 8 pi^3 => V * k_min^{-3} = V^2 / (8 pi^3) is WRONG!
# CHECK: V = L^3, k_min = 2 pi / L => k_min^3 = 8 pi^3 / L^3 = 8 pi^3 / V => V / k_min^3 = V^2 / (8 pi^3)!!
# And multiplying by k_*^6 gives (V k_*^3)^2 / (8 pi^3) = (k_* / k_min)^6 * (8 pi^3)!
# Wait: simplify! F_AA = (V k_min^3 / (12 pi^2)) * (k_* / k_min)^6 = (2 pi / 3) * (k_* / k_min)^6!!
# CHECK THAT FORMULA!!
F_cvl_an = (V_CVL_Mpc3 * k_pivot**6 / (12.0 * math.pi**2)) * (kmin_cvl**(-3) - 0.10**(-3))
sig_cvl_an = 1.0 / math.sqrt(F_cvl_an)
assert abs(sig_cvl_1p - sig_cvl_an) / sig_cvl_an < 1e-4, "CVL analytic Fisher mismatch!"

print(f"\n3D Galaxy Survey 1-sigma Fisher Sensitivity on A_WDW (defined at k_* = 0.05 Mpc^-1):")
print(f"  Euclid H-alpha (per-bin k_min, p=3):    sigma_1p = {sig_euc_bin_1p:.4e}, sigma_marg = {sig_euc_bin_marg:.4e}")
print(f"  Euclid H-alpha (global k_min={kmin_euc_glob:.4e}, p=3): sigma_1p = {sig_euc_glb_1p:.4e}, sigma_marg = {sig_euc_glb_marg:.4e}")
print(f"  Euclid H-alpha (per-bin k_min, p=4-ns): sigma_1p = {sig_euc_sr_1p:.4e}, sigma_marg = {sig_euc_sr_marg:.4e}")
print(f"  Euclid H-alpha (global k_min,  p=4-ns): sigma_1p = {sig_euc_glb_sr_1p:.4e}, sigma_marg = {sig_euc_glb_sr_marg:.4e}")
print(f"  Full-sky CVL z<3 (V={V_CVL_Mpc3/1e9:.1f} Gpc^3, k_min={kmin_cvl:.4e}, p=3): "
      f"sigma_1p = {sig_cvl_1p:.4e} (analytic {sig_cvl_an:.4e}), sigma_marg = {sig_cvl_marg:.4e}")
print(f"  Full-sky CVL z<3 (p=4-ns):              sigma_1p = {sig_cvl_sr_1p:.4e}, sigma_marg = {sig_cvl_sr_marg:.4e}")

# Implied 2-sigma upper bounds on the IR box scale k_bar_max = k_* * (2 sigma_marg / (c_scheme * kappa * H_*^2))^(1/3)
# (using p=3 Fisher sigma for BKK-2 & Unitary horizon crossing, and p=4-ns Fisher sigma for Unitary N*=55!)
print("\nImplied 2-sigma upper bounds on fiducial IR scale k_bar_max [Mpc^-1] (and minimum box L_min = 1/k_bar_max [Mpc]):")
for survey_name, sig_p3, sig_sr in [
    ("Euclid H-alpha (per-bin marg)", sig_euc_bin_marg, sig_euc_sr_marg),
    ("Euclid H-alpha (global marg)", sig_euc_glb_marg, sig_euc_glb_sr_marg),
    ("Full-sky CVL z<3 (marg)", sig_cvl_marg, sig_cvl_sr_marg),
]:
    print(f"  -- {survey_name} --")
    for mod_name, amp, sig_use in [
        ("BKK-2 (BK18 r=0.036, p=3)", c_BKK_BK18 * kappa_H2_BK18, sig_p3),
        ("BKK-2 (Starobinsky, p=3)", c_BKK_staro * kappa_H2_staro, sig_p3),
        ("Unitary hor. (BK18, p=3)", c_unit_hor_BK18 * kappa_H2_BK18, sig_p3),
        ("Unitary N*=55 (BK18, p=4-ns)", c_unit_end_BK18 * kappa_H2_BK18, sig_sr),
        ("Unitary N*=55 (Staro, p=4-ns)", c_unit_end_staro * kappa_H2_staro, sig_sr),
    ]:
        kbar_max = k_pivot * ((2.0 * sig_use / amp)**(1.0 / 3.0))
        snr_at_kstar = amp / sig_use
        print(f"     {mod_name:30s}: A(k_*)={amp:.3e}, SNR(k_bar=k_*)={snr_at_kstar:.3e}, "
              f"k_bar_max(2sig)={kbar_max:.3f} Mpc^-1 (L_min={1.0/kbar_max:.3f} Mpc)")

# 6C. Exact Sachs-Wolfe CMB Quadrupole Check & Correction of BKK-2 (1611.02932) & CKM23 (2306.14948)
print("\nCMB Sachs-Wolfe Multipole Verification & Correction of BKK-2 Eq. (120) / CKM23 Eq. (115)-(116):")
for l in [2, 3, 4, 5]:
    il0 = 1.0 / (2.0 * l * (l + 1))
    ilm3_num, _ = quad(lambda x: spherical_jn(l, x)**2 / (x**4), 1e-7, 500.0, limit=500)
    ilm3_an = 3.0 * math.pi / ((2*l - 3) * (2*l - 1) * (2*l + 1) * (2*l + 3) * (2*l + 5))
    assert abs(ilm3_num - ilm3_an) / ilm3_an < 1e-5, f"I_l(-3) mismatch at l={l}"
    if l == 2:
        ratio_l2_sw = ilm3_an / il0  # = 4 pi / 105 = 0.11967972...
# Also exact ratio for tilted p = 4 - ns with tilted baseline P_zeta ~ k^(ns - 1):
# I_2(ns - 4) / I_2(ns - 1) = [int x^(ns - 5) j_2^2(x) dx] / [int x^(ns - 2) j_2^2(x) dx]
I2_sr_num, _ = quad(lambda x: spherical_jn(2, x)**2 * (x**(ns - 5.0)), 1e-7, 500.0, limit=500)
I2_sr_den, _ = quad(lambda x: spherical_jn(2, x)**2 * (x**(ns - 2.0)), 1e-7, 500.0, limit=500)
ratio_l2_sr = I2_sr_num / I2_sr_den
print(f"Exact Sachs-Wolfe ratio I_2(-3)/I_2(0) = 4*pi/105 = {ratio_l2_sw:.8f} (BKK-2/CKM23: 0.12)")
print(f"Tilted Sachs-Wolfe ratio I_2(ns-4)/I_2(ns-1) = {ratio_l2_sr:.8f} (with ns={ns})")
err_factor = (chi_rec / 700.0)**3
dc2_pub = ratio_l2_sw * 1.7e-10 * (0.05 * 700.0)**3
dc2_fix_oldr = ratio_l2_sw * 1.7e-10 * (0.05 * chi_rec)**3
dc2_fix_BKK_BK18 = ratio_l2_sw * c_BKK_BK18 * kappa_H2_BK18 * (0.05 * chi_rec)**3
dc2_fix_U55_BK18_p3 = ratio_l2_sw * c_unit_end_BK18 * kappa_H2_BK18 * (0.05 * chi_rec)**3
dc2_fix_U55_BK18_sr = ratio_l2_sr * c_unit_end_BK18 * kappa_H2_BK18 * ((0.05 * chi_rec)**(4.0 - ns))
dc2_fix_U55_Staro_sr = ratio_l2_sr * c_unit_end_staro * kappa_H2_staro * ((0.05 * chi_rec)**(4.0 - ns))
dc2_hor_U55_BK18_sr = ratio_l2_sr * c_unit_end_BK18 * kappa_H2_BK18 * ((k_IR_hor / 0.05)**3) * ((0.05 * chi_rec)**(4.0 - ns))
cv_l2 = math.sqrt(2.0 / 5.0)
print(f"Distance-cubed error factor (chi_rec / 700 Mpc)^3 = ({chi_rec:.1f}/700)^3 = {err_factor:.1f}")
print(f"  Published BKK-2/CKM23 (D=700 Mpc, kH2=1.7e-10, c=1, k_bar=k_*):     dC2/C2 = {dc2_pub:.3e} (pub: 8.8e-7)")
print(f"  Corrected D=13894 Mpc (same kH2=1.7e-10, c=1, k_bar=k_*):           dC2/C2 = {dc2_fix_oldr:.3e}")
print(f"  Corrected D + BK18 + BKK-2 (k_bar=k_*, p=3):                        dC2/C2 = {dc2_fix_BKK_BK18:.3e}")
print(f"  Corrected D + BK18 + Unitary N*=55 (k_bar=k_*, p=3):                dC2/C2 = {dc2_fix_U55_BK18_p3:.3e}")
print(f"  Corrected D + BK18 + Unitary N*=55 (k_bar=k_*, exact p=4-ns):       dC2/C2 = {dc2_fix_U55_BK18_sr:.3e} (vs CV={cv_l2:.3f}!)")
print(f"  Corrected D + Starobinsky + Unitary N*=55 (k_bar=k_*, p=4-ns):      dC2/C2 = {dc2_fix_U55_Staro_sr:.3e}")
print(f"  Physical IR cutoff k_bar=1/eta_0 + BK18 + Unitary N*=55 (p=4-ns):   dC2/C2 = {dc2_hor_U55_BK18_sr:.3e}")
# CMB quadrupole CV limit on k_bar (requiring dC2/C2 < 2 * CV_2 = 1.265):
for mname, amp, r_sw, p_exp in [
    ("BKK-2 (BK18, p=3)", c_BKK_BK18 * kappa_H2_BK18, ratio_l2_sw, 3.0),
    ("Unitary N*=55 (BK18, p=4-ns)", c_unit_end_BK18 * kappa_H2_BK18, ratio_l2_sr, 4.0 - ns),
    ("Unitary N*=55 (Staro, p=4-ns)", c_unit_end_staro * kappa_H2_staro, ratio_l2_sr, 4.0 - ns),
]:
    # dC2/C2 = r_sw * amp * (k_bar / k_*)^3 * (k_* * chi_rec)^p_exp < 2 * cv_l2
    kbar_cmb = k_pivot * (2.0 * cv_l2 / (r_sw * amp * ((k_pivot * chi_rec)**p_exp)))**(1.0 / 3.0)
    print(f"  CMB quadrupole (2*CV) k_bar_max [{mname:30s}]: {kbar_cmb:.4f} Mpc^-1 (L_min={1.0/kbar_cmb:.2f} Mpc)")

print(f"\nALL ASSERTIONS PASSED CLEANLY in {time.time() - t_start:.2f} s.")
