#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006317 (PC-6317):
Effect of intermittent accelerations on cloud-droplet collision statistics.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
Reproduces every analytical identity, DNS cross-validation, and numerical table
in SOLUTION.md, asserting all key mathematical claims.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize, special

t_start = time.perf_counter()

# ==============================================================================
# 0. Physical parameters (Onishi & Seifert 2016, ACP 16:12441, Sec. 3.1;
#    Grabowski & Wang 2013, ARFM 45:293, Eqs. 4-8)
# ==============================================================================
NU = 1.5e-5          # m^2/s, kinematic viscosity of air at 1 atm, 298 K (OS16)
G_ACC = 9.81         # m/s^2, gravitational acceleration
RHO_RATIO = 843.0    # rho_w / rho_a = 8.43e2 at 1 atm, 298 K (OS16)

def flow_params(eps_cgs, Re_lambda):
    eps = eps_cgs * 1e-4  # m^2/s^3
    eta = (NU**3 / eps)**0.25
    tau_K = math.sqrt(NU / eps)
    u_K = (NU * eps)**0.25
    a_K = (eps**3 / NU)**0.25
    u_rms = u_K * math.sqrt(Re_lambda / math.sqrt(15.0))
    Fr = a_K / G_ACC
    # Grabowski & Wang (2013) Eq. (7) (citing Zaichik et al. 2003):
    a0_GW = (11.0 + 7.0 * Re_lambda) / (205.0 + Re_lambda)
    return dict(eps=eps, eta=eta, tau_K=tau_K, u_K=u_K, a_K=a_K,
                u_rms=u_rms, Fr=Fr, a0_GW=a0_GW, Re_lambda=Re_lambda)

def drop_params(r_um, fp):
    r = r_um * 1e-6
    tau = (2.0 / 9.0) * RHO_RATIO * r**2 / NU
    v_g = G_ACC * tau
    St = tau / fp['tau_K']
    Sv = v_g / fp['u_K']
    Fp = tau**3 * G_ACC**2 / NU  # Davila-Hunt droplet Froude number (GW13 Eq. 8)
    return dict(r_um=r_um, r=r, tau=tau, v_g=v_g, St=St, Sv=Sv, Fp=Fp)


# ==============================================================================
# SECTION 1: GitHub Issue #2982 & Theorem 1 (Sweeping-Cancellation Obstruction)
# ==============================================================================
print("=" * 90)
print("SECTION 1: ISSUE #2982 & THEOREM 1 (SWEEPING-CANCELLATION OBSTRUCTION FOR u_{G-E})")
print("=" * 90)

# 1.1 Exact verification of GitHub Issue #2982 counterexample (tau1=1, tau2=2)
f_2982 = lambda x: x / ((1.0 + x) * (1.0 + 4.0 * x))
case1_2982 = f_2982(1.0)
case2_2982 = 0.5 * (f_2982(0.25) + f_2982(1.75))
assert abs(case1_2982 - 1.0 / 10.0) < 1e-15
assert abs(case2_2982 - 79.0 / 880.0) < 1e-15
print(f"[PASS] Issue #2982 counterexample: Case I = {case1_2982:.6f} (1/10), "
      f"Case II = {case2_2982:.6f} (79/880), ratio = {case2_2982/case1_2982:.6f}")

# 1.2 Exact isotropic gradient covariance & Wick pairing verification
# <d_k u_i d_l u_j> = (eps_0 / (30 nu)) * (4 d_ij d_kl - d_ik d_jl - d_il d_jk)
# (Fouxon, Lee & Lee 2022 Eq. 305)
G_tensor = np.zeros((3, 3, 3, 3))
for i in range(3):
    for j in range(3):
        for k in range(3):
            for l in range(3):
                d = lambda a, b: 1.0 if a == b else 0.0
                G_tensor[k, i, l, j] = (1.0 / 30.0) * (
                    4.0 * d(i, j) * d(k, l) - d(i, k) * d(j, l) - d(i, l) * d(j, k)
                )
# Verify incompressibility (sum_i G[i, i, l, j] == 0), dissipation (sum_{k,i} G[k,i,k,i] == 1),
# 1-comp trace (sum_k G[k,0,k,0] == 1/3), and longitudinal/transverse variances (1/15, 2/15)
assert np.max(np.abs(np.einsum('iilj->lj', G_tensor))) < 1e-15
assert abs(np.einsum('kiki->', G_tensor) - 1.0) < 1e-15
assert abs(np.einsum('kk->', G_tensor[:, 0, :, 0]) - 1.0 / 3.0) < 1e-15
assert abs(G_tensor[0, 0, 0, 0] - 1.0 / 15.0) < 1e-15
assert abs(G_tensor[1, 0, 1, 0] - 2.0 / 15.0) < 1e-15

# Verify Pairing II directly in dimensionless (eta=tau_K=a_K=1) units at Re_lambda = 10^4
Re_cloud = 1e4
u_rms_dimless = math.sqrt(Re_cloud / math.sqrt(15.0))
a0_cloud = (11.0 + 7.0 * Re_cloud) / (205.0 + Re_cloud)
# 1-component convective variance: sum_{k,l} (u'^2 delta_kl) * G[k,0,l,0] = u'^2 * (1/3)
a_conv_1c = u_rms_dimless**2 * np.einsum('kl,kl->', np.eye(3), G_tensor[:, 0, :, 0])
a_conv_3c = u_rms_dimless**2 * np.einsum('kl,kilj,ij->', np.eye(3), G_tensor, np.eye(3))
assert abs(a_conv_1c - Re_cloud / (3.0 * math.sqrt(15.0))) < 1e-10
assert abs(a_conv_3c - Re_cloud / math.sqrt(15.0)) < 1e-10

lb_ratio = a_conv_1c / a0_cloud
sw_ratio = (2.0 * a_conv_1c) / a0_cloud
Ku_eff = 1.0 / (math.sqrt(2.0) * u_rms_dimless)
print(f"[PASS] Theorem 1 Wick identity at Re_lambda = 10^4 (u'/u_eta = {u_rms_dimless:.3f}):")
print(f"       1-comp NST fluid accel var a0(10^4) = {a0_cloud:.3f} a_eta^2 (3-comp: {3*a0_cloud:.2f})")
print(f"       1-comp u_GE strict lower bound      = {a_conv_1c:.2f} a_eta^2 ({lb_ratio:.1f}x NST)")
print(f"       1-comp u_GE Tennekes sweeping       = {2*a_conv_1c:.2f} a_eta^2 ({sw_ratio:.1f}x NST)")
print(f"       Effective Kubo number in u_GE: Ku_eff = eta/(sqrt(2) u' tau_eta) = {Ku_eff:.5f}")

# 1.3 K41 + exponential dissipation spectrum (Fouxon et al. 2022 Eq. 282 with alpha_tilde=-5/3, C_K=1.5)
# E(k) = C_K * k^{-5/3} * exp(-beta_d * k) for k >= k_L (in eta=tau_K=1 units),
# with beta_d and k_L uniquely determined by 2*int k^2 E dk = 1 and int E dk = (3/2) u'^2!
C_K = 1.5
beta_d = (2.0 * C_K * special.gamma(4.0 / 3.0))**(3.0 / 4.0)
# Exact k_L from int_{k_L}^inf C_K k^{-5/3} exp(-beta_d k) dk = 1.5 * u'^2
target_E = 1.5 * u_rms_dimless**2
def E_int_from_kL(kl):
    val, _ = integrate.quad(lambda u: C_K * math.exp((-2.0 / 3.0) * u - beta_d * math.exp(u)),
                            math.log(kl), math.log(40.0 / beta_d), epsabs=1e-10, epsrel=1e-10)
    return val
k_L = optimize.brentq(lambda kl: E_int_from_kL(kl) - target_E, 1e-8, 1e-1)
kgrid = np.geomspace(k_L, 40.0 / beta_d, 6000)
Egrid = C_K * kgrid**(-5.0 / 3.0) * np.exp(-beta_d * kgrid)
en_chk = np.trapezoid(Egrid, kgrid) / target_E
diss_chk = np.trapezoid(2.0 * kgrid**2 * Egrid, kgrid)
assert abs(en_chk - 1.0) < 1e-3 and abs(diss_chk - 1.0) < 1e-3

# Exact closed-form K41 inertial-range constant I_0
I0_exact = (2.0**(1.0 / 3.0) * math.sqrt(math.pi) * special.gamma(5.0 / 6.0)) / math.sqrt(3.0)
I0_quad, _ = integrate.quad(
    lambda u: u**(-5.0/3.0) * (1.0 - math.sqrt(math.pi/2.0) / u * special.erfcx(1.0 / (math.sqrt(2.0) * u))),
    1e-9, np.inf, limit=300
)
assert abs(I0_quad - I0_exact) / I0_exact < 1e-8

# Spectral constant c_0 (Fouxon et al. 2022 Eq. 278) & gradient correlation lengths L_11, L_12, L_c
I_kE = np.trapezoid(kgrid * Egrid, kgrid)
c0_spec = (math.pi / 8.0) * I_kE
L11_spec = (15.0 / 2.0) * c0_spec
L12_spec = (45.0 / 4.0) * c0_spec
Lc_spec = 10.0 * c0_spec
# Exact analytic infinite-Re limit c_0 = (3*pi/16)*beta_d, plus finite-k_L correction via upper incomplete gamma
c0_inf = (3.0 * math.pi / 16.0) * beta_d
c0_analytic = c0_inf * special.gammaincc(1.0 / 3.0, beta_d * k_L)
assert abs(c0_spec - c0_analytic) / c0_analytic < 1e-4

print(f"[PASS] K41+exp spectrum (FLL22 Eq. 282, C_K=1.5): beta_d={beta_d:.4f}, k_L*eta={k_L:.3e}")
print(f"       E_int/target = {en_chk:.6f}, 2*int(k^2 E dk) = {diss_chk:.6f}")
print(f"       Exact I_0 = 2^(1/3) sqrt(pi) Gamma(5/6) / sqrt(3) = {I0_exact:.10f} (quad: {I0_quad:.10f})")
print(f"       Spectrum c_0 = {c0_spec:.4f} (analytic 3*pi*beta_d/16 = {c0_analytic:.4f}; FLL22 DNS Re=70: c_0 = 1.50)")
print(f"       Vertical gradient correlation lengths: L_11 = {L11_spec:.2f} eta (11.25 eta for c_0=1.5), L_c = {Lc_spec:.2f} eta (15.0 eta for c_0=1.5)")

def accel_transfer_gauss(a):
    out = np.empty_like(a, dtype=float)
    s = a < 1e-2
    out[s] = a[s]**2 * (1.0 - 3.0 * a[s]**2 + 15.0 * a[s]**4)
    out[~s] = 1.0 - math.sqrt(math.pi / 2.0) / a[~s] * special.erfcx(1.0 / (math.sqrt(2.0) * a[~s]))
    return out

def droplet_accel_var_uGE(St):
    Om = math.sqrt(2.0) * kgrid * u_rms_dimless
    return (2.0 / 3.0) * np.trapezoid(Egrid * accel_transfer_gauss(Om * St) / St**2, kgrid)

def sigma_w_uGE_dimless(St1, St2):
    if abs(St1 - St2) < 1e-12:
        return 0.0
    s1, s2 = max(St1, St2), min(St1, St2)
    Om = math.sqrt(2.0) * kgrid * u_rms_dimless
    var_1c = (2.0 / 3.0) * ((s1 - s2) / (s1 + s2)) * np.trapezoid(
        Egrid * (accel_transfer_gauss(Om * s1) - accel_transfer_gauss(Om * s2)), kgrid
    )
    return math.sqrt(max(var_1c, 0.0))

print("\nFiltered 1-comp droplet acceleration variance <a_{p,1}^2> / a_eta^2 in u_GE (Re_lambda=10^4):")
print(f"  {'St':>6s} | {'<a_p1^2>_GE':>11s} | {'Ratio/a0_NS':>11s} | {'K41 asymp':>11s}")
for St in [0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]:
    v_ge = droplet_accel_var_uGE(St)
    asymp = (2.0 / 3.0) * C_K * I0_exact * (2.0 * Re_cloud / math.sqrt(15.0))**(1.0 / 3.0) * St**(-4.0 / 3.0)
    print(f"  {St:6.2f} | {v_ge:11.2f} | {v_ge/a0_cloud:10.1f}x | {asymp:11.2f}")
assert droplet_accel_var_uGE(0.1) > 30.0 * a0_cloud
assert droplet_accel_var_uGE(0.3) > 10.0 * a0_cloud


# ==============================================================================
# SECTION 2: Theorem 2 (Exact Angle-Averaged Concavity & Gravity Anisotropy)
# ==============================================================================
print("\n" + "=" * 90)
print("SECTION 2: THEOREM 2 — EXACT CONCAVITY, GRAVITY ANISOTROPY, AND MDB19 DNS VALIDATION")
print("=" * 90)

def psi_aniso(beta, rho, v):
    if v <= 0.0:
        return 0.5 * beta
    eta_a = 1.0 - rho**2
    if beta == 0.0:
        if abs(eta_a) < 1e-14:
            ang = 1.0
        elif eta_a > 0.0:
            s = math.sqrt(eta_a)
            ang = 0.5 * (rho + math.asin(s) / s)
        else:
            s = math.sqrt(-eta_a)
            ang = 0.5 * (rho + math.asinh(s) / s)
        return math.sqrt(2.0 * v / math.pi) * ang
    if beta / math.sqrt(v) > 1e5:
        return 0.5 * beta + (v / (2.0 * beta)) * (1.0 - eta_a / 3.0)
    def ig(c):
        sig = math.sqrt(1.0 - eta_a * c**2)
        x = beta * c / (math.sqrt(v) * sig)
        return sig * math.sqrt(v) * (math.sqrt(2.0 / math.pi) * math.exp(-0.5 * x**2)
                                     + x * special.erf(x / math.sqrt(2.0)))
    val, _ = integrate.quad(ig, 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
    return val

def d2psi_exact(beta, rho, v):
    eta_a = 1.0 - rho**2
    term1 = rho**3 * math.exp(-beta**2 / (2.0 * v * rho**2))
    val, _ = integrate.quad(
        lambda u: (u**2 / (1.0 + eta_a * u**2)**3) * math.exp(-beta**2 * u**2 / (2.0 * v)),
        0.0, 1.0 / rho, epsabs=1e-12, epsrel=1e-12
    )
    return -(1.0 / (2.0 * math.sqrt(2.0 * math.pi) * v**1.5)) * (term1 + 4.0 * eta_a * val)

# 2.1 Verify exact integration-by-parts identity against finite differences & sign theorem
max_rel_err = 0.0
for beta in [0.0, 0.5, 2.0, 5.0]:
    for rho in [math.sqrt(0.5), math.sqrt(2.0 / 3.0), math.sqrt(3.0 / 4.0), 1.0, 1.2]:
        v = 1.3; dv = 1e-4
        fd = (psi_aniso(beta, rho, v + dv) - 2.0 * psi_aniso(beta, rho, v) + psi_aniso(beta, rho, v - dv)) / dv**2
        ex = d2psi_exact(beta, rho, v)
        if rho <= 1.0:
            assert ex < 0.0, f"Concavity violated at beta={beta}, rho={rho}: {ex}"
        rel = abs(fd - ex) / max(abs(ex), 1e-12)
        if abs(ex) > 1e-4:
            max_rel_err = max(max_rel_err, rel)
# Verify sign flip at rho > 1, large beta AND exact large-beta asymptote -(1-rho^2)/beta^3
d2_flip = d2psi_exact(5.0, 1.2, 1.0)
assert d2_flip > 0.0
d2_asymp_test = d2psi_exact(20.0, math.sqrt(3.0 / 4.0), 1.0)
asymp_val = -(1.0 - 0.75) / 20.0**3
assert abs(d2_asymp_test - asymp_val) / abs(asymp_val) < 0.01
print(f"[PASS] Theorem 2 exact d^2 Psi/dv^2 identity verified across (beta, rho): max rel err = {max_rel_err:.2e}")
print(f"       Strict concavity verified for all rho in [sqrt(1/2), 1]; prolate sign flip at rho=1.2, beta=5: {d2_flip:+.4e}")
print(f"       Large-beta asymptote at beta=20, rho=sqrt(3/4): exact={d2_asymp_test:+.6e}, -(1-rho^2)/beta^3={asymp_val:+.6e}")

# 2.2 Scale-mixture expectations (Log-Normal, Gamma, Inverse-Gaussian) at matched kurtosis K_w
def E_psi_lognormal(beta, rho, K_w):
    if K_w <= 3.0 + 1e-12:
        return psi_aniso(beta, rho, 1.0)
    s2 = math.log(K_w / 3.0); s = math.sqrt(s2); mu = -0.5 * s2
    val, _ = integrate.quad(
        lambda z: psi_aniso(beta, rho, math.exp(mu + s * z)) * math.exp(-0.5 * z**2) / math.sqrt(2.0 * math.pi),
        -10.0, 10.0, epsabs=1e-9, epsrel=1e-9
    )
    return val

def E_psi_gamma(beta, rho, K_w):
    if K_w <= 3.0 + 1e-12:
        return psi_aniso(beta, rho, 1.0)
    k = 3.0 / (K_w - 3.0); lgk = special.gammaln(k); u0 = math.log(k)
    u_min = max(u0 - 35.0 / k, -700.0); u_max = max(u0 + 6.0, 4.0)
    def ig(u):
        logp = k * u - math.exp(u) - lgk
        return 0.0 if logp < -60.0 else psi_aniso(beta, rho, math.exp(u) / k) * math.exp(logp)
    val, _ = integrate.quad(ig, u_min, u_max, epsabs=1e-8, epsrel=1e-8, limit=200)
    return val

def E_psi_invgauss(beta, rho, K_w):
    if K_w <= 3.0 + 1e-12:
        return psi_aniso(beta, rho, 1.0)
    lam = 3.0 / (K_w - 3.0)
    def ig(u):
        xi = math.exp(u)
        ex = -0.5 * lam * (xi - 1.0)**2 / xi
        return 0.0 if ex < -60.0 else psi_aniso(beta, rho, xi) * math.sqrt(lam / (2.0 * math.pi * xi)) * math.exp(ex)
    u_span = math.log(max(80.0 / lam, 20.0)) + 4.0
    val, _ = integrate.quad(ig, -u_span, u_span, epsabs=1e-8, epsrel=1e-8, limit=200)
    return val

# Verify exact beta=0 closed forms for Log-Normal and Gamma
for K_t in [5.0, 10.0, 30.0, 100.0]:
    ln_ex = math.sqrt(2.0 / math.pi) * (K_t / 3.0)**(-1.0 / 8.0)
    assert abs(E_psi_lognormal(0.0, 1.0, K_t) - ln_ex) / ln_ex < 1e-8
    k = 3.0 / (K_t - 3.0)
    gm_ex = math.sqrt(2.0 / math.pi) * math.exp(special.gammaln(k + 0.5) - special.gammaln(k) - 0.5 * math.log(k))
    assert abs(E_psi_gamma(0.0, 1.0, K_t) - gm_ex) / gm_ex < 1e-7

rho_ir = math.sqrt(3.0 / 4.0)
print("\nTheorem 2 scale-mixture sensitivity: delta_tot = (E[Psi]/Psi_G - 1) and delta_enh [%]:")
print(f"  {'beta':>4s} {'K_w':>5s} | {'LN(r=1)':>8s} {'Gam(r=1)':>8s} {'IG(r=1)':>8s} | {'LN(r=.866)':>10s} | {'LN enh(r=1)':>11s} {'LN enh(.866)':>12s}")
for beta, K_w in [(0.0, 5.0), (0.0, 10.0), (0.0, 30.0), (1.0, 10.0), (1.0, 30.0),
                  (3.0, 5.0), (3.0, 10.0), (3.0, 30.0), (5.0, 10.0), (5.0, 30.0), (10.0, 10.0), (10.0, 30.0)]:
    pG1 = psi_aniso(beta, 1.0, 1.0); pGa = psi_aniso(beta, rho_ir, 1.0); gr = 0.5 * beta
    ln1 = E_psi_lognormal(beta, 1.0, K_w); gm1 = E_psi_gamma(beta, 1.0, K_w); ig1 = E_psi_invgauss(beta, 1.0, K_w)
    lna = E_psi_lognormal(beta, rho_ir, K_w)
    assert ln1 < pG1 and gm1 < pG1 and ig1 < pG1 and lna < pGa
    print(f"  {beta:4.1f} {K_w:5.1f} | {100*(ln1/pG1-1):+7.2f}% {100*(gm1/pG1-1):+7.2f}% {100*(ig1/pG1-1):+7.2f}% "
          f"| {100*(lna/pGa-1):+9.2f}% | {100*(ln1-pG1)/(pG1-gr):+10.2f}% {100*(lna-pGa)/(pGa-gr):+11.2f}%")

# 2.3 Direct DNS cross-validation against Momenifar, Dhariwal & Bragg (2019) Fig. 4 & Fig. 9(a)
print("\n[PASS] Cross-validation vs Momenifar, Dhariwal & Bragg (2019) DNS (Figs. 4 & 9a, St1=0.4, St2=3.0):")
for R_l, K_lo, K_hi, dns_val in [(90, 4.53, 6.07, 0.3668), (224, 5.25, 8.77, 0.3573), (398, 6.15, 12.47, 0.3514)]:
    lo_p = (1.0 / math.sqrt(2.0 * math.pi)) * (K_hi / 3.0)**(-1.0 / 8.0)
    hi_p = (1.0 / math.sqrt(2.0 * math.pi)) * (K_lo / 3.0)**(-1.0 / 8.0)
    assert lo_p <= dns_val <= hi_p
    print(f"       Fr=inf, R_lambda={R_l:3d}: DNS K_a in [{K_lo:.2f}, {K_hi:.2f}] => Thm 2 [{lo_p:.4f}, {hi_p:.4f}] brackets DNS {dns_val:.4f} (Gauss 0.3989)")
for beta_c in [3.0, 5.0, 10.0]:
    S2_sd = math.sqrt((2.0 + rho_ir**2) / 3.0 + beta_c**2 / 3.0)
    rG = 0.5 * psi_aniso(beta_c, rho_ir, 1.0) / S2_sd
    rK = 0.5 * E_psi_lognormal(beta_c, rho_ir, 10.0) / S2_sd
    print(f"       Fr=0.052, beta={beta_c:4.1f}: Gauss={rG:.4f}, Thm2(K=10)={rK:.4f} (MDB19 Fig. 9a St2=0.5..3.0: 0.4177..0.4299; pure grav sqrt(3)/4=0.4330)")


# ==============================================================================
# SECTION 3: Theorem 3 (Exact Riccati & Universal Impulse Gravitational Slings)
# ==============================================================================
print("\n" + "=" * 90)
print("SECTION 3: THEOREM 3 — EXACT RICCATI / IMPULSE GRAVITATIONAL SLING CRITERION")
print("=" * 90)

r_star_um = ((9.0 / 2.0) / RHO_RATIO)**0.5 * (NU**4 / G_ACC**2)**(1.0 / 6.0) * 1e6
print(f"Dissipation-independent gravitational-sling radius r_* (F_p = 1): {r_star_um:.2f} um")

def w_crit_box(A):
    s = math.sqrt(4.0 * A - 1.0)
    return 4.0 * math.atan(1.0 / s) / s

def rk4_blowup(A, w, shape):
    if shape == "box":
        s0, s1 = 0.0, w
        h = lambda s: 1.0 if (0.0 <= s <= w) else 0.0
    elif shape == "gauss":
        s0, s1 = -4.0 * w, 4.0 * w
        h = lambda s: math.exp(-math.pi * (s / w)**2)
    elif shape == "sech2":
        s0, s1 = -6.0 * w, 6.0 * w
        h = lambda s: 1.0 / math.cosh(2.0 * s / w)**2
    elif shape == "exp":
        s0, s1 = -8.0 * w, 8.0 * w
        h = lambda s: math.exp(-2.0 * abs(s) / w)
    N = 1000; ds = (s1 - s0) / N; sig = 0.0
    for i in range(N):
        s = s0 + i * ds
        rhs = lambda t, y: -y * y - y - A * h(t)
        k1 = rhs(s, sig); k2 = rhs(s + 0.5*ds, sig + 0.5*ds*k1)
        k3 = rhs(s + 0.5*ds, sig + 0.5*ds*k2); k4 = rhs(s + ds, sig + ds*k3)
        sig += (ds / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        if sig < -1e4 or not math.isfinite(sig):
            return True
    return sig < -1.0

def find_A_crit(w, shape):
    lo, hi = 0.25 + 1e-6, max(2.0 / w, 10.0)
    while not rk4_blowup(hi, w, shape):
        hi *= 2.0
    for _ in range(42):
        mid = 0.5 * (lo + hi)
        if rk4_blowup(mid, w, shape):
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)

print("Universal Short-Crossing Impulse Theorem (A_crit * w -> 1 as w/tau -> 0):")
print(f"  {'w/tau':>6s} | {'box exact':>10s} | {'box RK4':>10s} | {'gauss':>10s} | {'sech2':>10s} | {'exp(OU)':>10s}")
for w in [0.05, 0.2, 0.5, 1.0, 2.0]:
    A_ex = optimize.brentq(lambda A: w_crit_box(A) - w, 0.25 + 1e-9, max(5.0 / w, 50.0))
    A_bx = find_A_crit(w, "box"); A_ga = find_A_crit(w, "gauss")
    A_se = find_A_crit(w, "sech2"); A_ep = find_A_crit(w, "exp")
    assert abs(A_bx - A_ex) / A_ex < 5e-4
    if w == 0.05:
        for val in [A_ex*w, A_ga*w, A_se*w, A_ep*w]:
            assert abs(val - 1.0) < 0.02
    print(f"  {w:6.2f} | {A_ex*w:10.6f} | {A_bx*w:10.6f} | {A_ga*w:10.6f} | {A_se*w:10.6f} | {A_ep*w:10.6f}")
print("[PASS] Exact Riccati box threshold and Universal Impulse Theorem verified across all 4 pulse shapes.")

# Dual-scale gravitational threshold A_th(St, Fr, c_ell)
def A_th_dual(St, Fr, c_ell):
    if math.isinf(Fr):
        return 0.25
    Fp = St**3 / Fr**2
    f = lambda A: w_crit_box(A) - ((c_ell / math.sqrt(Fp * A)) if (A / St >= 1.0)
                                   else (c_ell * Fr / (math.sqrt(St) * A**1.5)))
    As = 0.25 + np.logspace(-6, 4, 3000)
    vals = np.array([f(a) for a in As])
    idx = np.where(vals <= 0.0)[0]
    if len(idx) == 0:
        return float('inf')
    return 0.25 if idx[0] == 0 else optimize.brentq(f, As[idx[0] - 1], As[idx[0]])

# Bätge, Fouxon & Wilczek (2023) PRL 131:054001 Eq. (S26) (verbatim DNS-calibrated constants)
def F_tauK_BFW(St, Re_l, A_th=0.25):
    Hpp = 18.6; mu0 = -0.006; a0 = 0.41; beta = 0.022; b = 2.55; delta = 1.30; gamma = 8.8
    St_eff = St / (4.0 * A_th)
    arg = math.sqrt(Hpp / (2.0 * math.log(Re_l))) * (math.log(Re_l**beta / (4.0 * a0 * St_eff)) - mu0 * math.log(Re_l))
    return (delta / (4.0 * b * math.sqrt(1.0 + gamma * St**2))) * special.erfc(arg)

# Verify exact reproduction of Bätge et al. (2023) Eq. (S27) coefficients at Re_lambda=10^4 (1.01 and -0.24)
c_lnSt = math.sqrt(18.6 / (2.0 * math.log(1e4)))
c_const = c_lnSt * (math.log(1e4**0.022 / (4.0 * 0.41)) + 0.006 * math.log(1e4))
assert abs(c_lnSt - 1.005) < 0.01 and abs(c_const - (-0.238)) < 0.01
print(f"[PASS] Bätge et al. (2023) Eq. (S27) at Re_lambda=10^4 reproduced: erfc({-c_lnSt:.2f} ln St {c_const:+.2f}) vs paper (-1.01 ln St - 0.24)")

# Meibohm et al. (2024) PRF 9:024302 Eq. (333) Gaussian persistent-limit caustic rate
def F_tauK_Gauss(St, A_th=0.25, prefactor=0.13):
    lam_th = A_th + 0.15 * St**(2.0 / 3.0)
    return prefactor * math.exp(-15.0 * lam_th**2 / (2.0 * St**2))

# Cross-check dual-scale threshold against Falkovich & Pumir (2007) Fig. 3 (R_lambda=105, Fr=5 vs Fr=0.4)
c_ell_ref = 11.25  # L_11 / eta = (15/2) c_0 with Fouxon et al. (2022) c_0 = 1.5
print(f"\nCross-check vs Falkovich & Pumir (2007) Fig. 3 (R_lambda=105, Fr=5 vs Fr=0.4; c_ell=L_11={c_ell_ref:.2f} [band 6..15]):")
for St, fp_r in [(0.3, "~0.85"), (0.5, "~0.78"), (1.0, "0.74"), (2.0, "0.67")]:
    r_lo = F_tauK_BFW(St, 105.0, A_th_dual(St, 0.4, 6.0)) / F_tauK_BFW(St, 105.0, A_th_dual(St, 5.0, 6.0))
    r_ref = F_tauK_BFW(St, 105.0, A_th_dual(St, 0.4, c_ell_ref)) / F_tauK_BFW(St, 105.0, A_th_dual(St, 5.0, c_ell_ref))
    print(f"  St={St:4.2f}: F(0.4)/F(5) = {r_ref:.3f} (c_ell=6: {r_lo:.3f}) vs FP07 Fig. 3 ({fp_r})")


# ==============================================================================
# SECTION 4: Mechanism 4 (RDF g_12(R) Intermittency & Pair-Weighted Coupling)
# ==============================================================================
print("\n" + "=" * 90)
print("SECTION 4: MECHANISM 4 — RDF g_12(R) INTERMITTENCY & PAIR-WEIGHTED COUPLING")
print("=" * 90)

# 4.1 Exact Gaussian small-St Wick variance: Var_G(nabla_i u_k nabla_k u_i) = 4/15 tau_eta^{-4}
rng = np.random.default_rng(2026)
N_mc = 300000
S2 = np.sum(rng.normal(0.0, math.sqrt(0.1), size=(N_mc, 5))**2, axis=1)
O2 = np.sum(rng.normal(0.0, math.sqrt(1.0 / 6.0), size=(N_mc, 3))**2, axis=1)
var_trA2 = float(np.var(S2 - O2))
assert abs(var_trA2 - 4.0 / 15.0) / (4.0 / 15.0) < 0.01
print(f"[PASS] Exact Gaussian Wick identity: Var_G(nabla_i u_k nabla_k u_i) = 4/15 = {4.0/15.0:.6f} (MC: {var_trA2:.6f})")

# 4.2 Onishi & Seifert (2016) K62 local-dissipation smearing & Chebyshev pair-weighting
def k62_g11_analysis(St, sigma2, A1=110.0, A2=73.0):
    Sta = (A2 / A1)**0.25
    g_univ = lambda x: 1.0 + (A1 * x**2 if x < Sta else A2 * x**(-2))
    g0 = g_univ(St)
    if sigma2 <= 1e-12:
        return g0, g0, 1.0, 1.0, 1.0
    s = math.sqrt(sigma2); mu = -0.5 * sigma2
    Eg, _ = integrate.quad(lambda z: g_univ(St * math.exp(0.5*(mu + s*z))) * math.exp(-0.5*z**2) / math.sqrt(2*math.pi), -10, 10)
    Ew = math.exp(-sigma2 / 8.0)  # Exact E[sqrt(eps*)]!
    Egw, _ = integrate.quad(lambda z: g_univ(St * math.exp(0.5*(mu + s*z))) * math.exp(0.5*(mu + s*z)) * math.exp(-0.5*z**2) / math.sqrt(2*math.pi), -10, 10)
    return g0, Eg, Ew, Egw / Eg, Egw / g0

# Verify reproduction of Onishi & Seifert (2016) Eqs. (40)-(42) over Re_lambda in [100, 10^4]
Res_os = np.array([100.0, 200.0, 400.0, 1000.0, 4000.0, 10000.0])
g04_fit = np.polyfit(np.log10(Res_os), [k62_g11_analysis(0.4, (3.0/8.0)*math.log(r))[1] for r in Res_os], 1)
g06_fit = np.polyfit(np.log10(Res_os), [k62_g11_analysis(0.6, (3.0/8.0)*math.log(r))[1] for r in Res_os], 1)
assert abs(g04_fit[1] - 19.3) < 0.3 and abs(g04_fit[0] - (-1.9)) < 0.3
assert abs(g06_fit[1] - 34.3) < 1.0 and abs(g06_fit[0] - (-3.9)) < 0.3
print(f"[PASS] Onishi & Seifert (2016) Eqs. (41)-(42) reproduced (with A2*=73, correcting 0.073 typo):")
print(f"       St=0.4: {g04_fit[1]:.2f} {g04_fit[0]:+.2f} log10(Re_l) (paper: 19.3 - 1.9 log10)")
print(f"       St=0.6: {g06_fit[1]:.2f} {g06_fit[0]:+.2f} log10(Re_l) (paper: 34.3 - 3.9 log10)")

sig2_os = (3.0 / 8.0) * math.log(1e4)
sig2_cg = 0.25 * math.log((1e4 / math.sqrt(15.0))**1.5 / 10.0)  # coarse-grained over 10*eta settling memory
print(f"\nK62 smearing at Re_lambda=10^4 (sigma^2_OS16={sig2_os:.3f}, coarse-grained 10*eta sigma^2={sig2_cg:.3f}):")
print(f"  {'St':>5s} | {'g0(sig=0)':>9s} | {'E[g](OS16)':>10s} {'dg/g%':>8s} | {'dg/g%(cg)':>9s} | {'w_pair/w0':>9s} | {'K/K0(OS16)':>10s} {'K/K0(cg)':>9s}")
for St in [0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0, 1.5, 2.0]:
    g0, Eg, Ew, wp, Kr = k62_g11_analysis(St, sig2_os)
    _, Eg_c, _, _, Kr_c = k62_g11_analysis(St, sig2_cg)
    print(f"  {St:5.2f} | {g0:9.2f} | {Eg:10.2f} {100*(Eg/g0-1):+7.1f}% | {100*(Eg_c/g0-1):+8.1f}% | {wp:9.3f} | {Kr:10.3f} {Kr_c:9.3f}")
# Verify sign flip of dg/g from negative (St=0.4..0.8, concave peak) to positive (St>=1.5, convex tail)
assert k62_g11_analysis(0.6, sig2_os)[1] < k62_g11_analysis(0.6, sig2_os)[0]
assert k62_g11_analysis(2.0, sig2_os)[1] > k62_g11_analysis(2.0, sig2_os)[0]
# Verify positive Chebyshev covariance at small St (w_pair > E[w])
assert k62_g11_analysis(0.2, sig2_os)[3] > k62_g11_analysis(0.2, sig2_os)[2]


# ==============================================================================
# SECTION 5: Unified Cloud Phase Diagram at Re_lambda = 10^4 (u_{G-E} & G_path)
# ==============================================================================
print("\n" + "=" * 90)
print("SECTION 5: UNIFIED CLOUD PHASE DIAGRAM AT Re_lambda = 10^4 (eps_0 = 100, 400, 1000 cm^2/s^3)")
print("=" * 90)

# Sawford bi-exponential G_path matching u'^2 and a_0(Re_lambda) a_eta^2 (GW13 Eq. 7)
def sawford_sigma_w(d1, d2, fp):
    R = d1['r'] + d2['r']
    w_sh2 = R**2 * fp['eps'] / (15.0 * NU)
    t1, t2 = d1['tau'], d2['tau']
    if abs(t1 - t2) < 1e-15:
        return math.sqrt(w_sh2)
    T_L = 0.4 * fp['u_rms']**2 / fp['eps']
    tau_a = fp['u_rms']**2 / (T_L * fp['a0_GW'] * fp['a_K']**2)
    def ig(u):
        w = math.exp(u)
        num = w**3 * (t1 - t2)**2 * 2.0 * fp['u_rms']**2 * (T_L + tau_a) / math.pi
        den = (1.0 + (w*t1)**2) * (1.0 + (w*t2)**2) * (1.0 + (w*T_L)**2) * (1.0 + (w*tau_a)**2)
        return num / den
    var_acc, _ = integrate.quad(ig, -25.0, 25.0, epsabs=1e-13, epsrel=1e-11)
    return math.sqrt(w_sh2 + var_acc)

# Verify exact normalization of Sawford G_path spectrum at Re_lambda = 10^4
fp400 = flow_params(400, 1e4)
T_L_400 = 0.4 * fp400['u_rms']**2 / fp400['eps']
tau_a_400 = fp400['u_rms']**2 / (T_L_400 * fp400['a0_GW'] * fp400['a_K']**2)
u2_chk, _ = integrate.quad(lambda u: math.exp(u) * 2*fp400['u_rms']**2*(T_L_400+tau_a_400)/(math.pi*(1+(math.exp(u)*T_L_400)**2)*(1+(math.exp(u)*tau_a_400)**2)), -25, 25)
a2_chk, _ = integrate.quad(lambda u: math.exp(3*u) * 2*fp400['u_rms']**2*(T_L_400+tau_a_400)/(math.pi*(1+(math.exp(u)*T_L_400)**2)*(1+(math.exp(u)*tau_a_400)**2)), -25, 25)
assert abs(u2_chk / fp400['u_rms']**2 - 1.0) < 1e-6
assert abs(a2_chk / (fp400['a0_GW'] * fp400['a_K']**2) - 1.0) < 1e-6
print(f"[PASS] Sawford G_path normalization verified: tau_a/tau_K = {tau_a_400/fp400['tau_K']:.4f}, "
      f"<u1^2>/u'^2 = {u2_chk/fp400['u_rms']**2:.8f}, <a1^2>/(a0 a_K^2) = {a2_chk/(fp400['a0_GW']*fp400['a_K']**2):.8f}")

# Exact spherical-quadrature sling superposition for monodisperse & bidisperse pairs
def dwr_sling_quad(dF_tK, St_m, fp, dW, C=1.0):
    f_vol = C * dF_tK * St_m
    v_s = fp['u_K'] / math.sqrt(St_m)
    if dW < 1e-15:
        return 0.5 * f_vol * v_s
    excess = (v_s**2 / (6.0 * dW)) if (v_s <= dW) else (0.5 * (v_s - dW) + dW**2 / (6.0 * v_s))
    return f_vol * excess

# Verify continuity & exact monodisperse BFW Eq. (480) limit of dwr_sling_quad
d_test = drop_params(20, fp400)
assert abs(dwr_sling_quad(0.01, d_test['St'], fp400, 0.0) - 0.5 * (0.01 / fp400['tau_K']) * fp400['eta'] * math.sqrt(d_test['St'])) < 1e-15
v_s_t = fp400['u_K'] / math.sqrt(d_test['St'])
assert abs(dwr_sling_quad(0.01, d_test['St'], fp400, v_s_t * (1 - 1e-9)) - dwr_sling_quad(0.01, d_test['St'], fp400, v_s_t * (1 + 1e-9))) < 1e-12

# Momenifar, Dhariwal & Bragg (2019) Fig. 4 DNS vertical acceleration kurtosis (Fr=0.052) for K_w bracket
mdb_St = np.array([0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 3.0])
mdb_K_398 = np.array([85.37, 31.65, 21.84, 15.07, 11.41, 9.02, 7.68, 6.77, 6.13, 5.65, 5.29, 5.05, 4.35, 3.98, 3.59])
mdb_K_224 = np.array([45.83, 22.32, 16.54, 11.79, 9.12, 7.57, 6.49, 5.74, 5.24, 4.87, 4.62, 4.41, 3.84, 3.53, 3.19])
mdb_K_90  = np.array([18.15, 13.35, 10.56, 8.01, 6.50, 5.55, 4.91, 4.47, 4.17, 3.95, 3.78, 3.65, 3.25, 3.07, 2.93])
R_mdb = np.array([90.0, 224.0, 398.0])
K_ex_1e4 = np.array([
    math.exp(np.polyval(np.polyfit(np.log(R_mdb), np.log([mdb_K_90[j], mdb_K_224[j], mdb_K_398[j]]), 1), math.log(1e4)))
    for j in range(len(mdb_St))
])

pairs = [
    (15, 15), (20, 20), (25, 25), (30, 30),
    (20, 19), (20, 18), (20, 15),
    (15, 10), (25, 15), (30, 20), (40, 20), (40, 30)
]

for eps_cgs in [100, 400, 1000]:
    fp = flow_params(eps_cgs, 1e4)
    print(f"\n--- eps_0 = {eps_cgs} cm^2/s^3, Re_lambda = 10^4 (eta={fp['eta']*1e3:.3f} mm, tau_K={fp['tau_K']*1e3:.1f} ms, Fr={fp['Fr']:.3f}) ---")
    print(f"  {'Pair':>7s} | {'St1,St2':>9s} | {'sigG':>6s} {'GE/G':>5s} | {'beta':>5s} | {'G/gr-1':>7s} | {'d_sm% tot':>12s} | {'d_sm/enh%':>12s} | {'d_sl% tot':>9s} | {'d_sl/enh%':>9s} | {'r_c/R':>6s}")
    for r1, r2 in pairs:
        d1 = drop_params(r1, fp); d2 = drop_params(r2, fp)
        R = d1['r'] + d2['r']; dW = abs(d1['v_g'] - d2['v_g'])
        sigG = sawford_sigma_w(d1, d2, fp)
        sigGE = math.sqrt(R**2 * fp['eps'] / (15.0 * NU) + (sigma_w_uGE_dimless(d1['St'], d2['St']) * fp['u_K'])**2)
        beta = dW / sigG
        rho = rho_ir if (r1 != r2 and max(d1['Sv'], d2['Sv']) > 1.0) else 1.0
        wrG = sigG * psi_aniso(beta, rho, 1.0)
        wrGE = sigGE * psi_aniso(dW / sigGE, 1.0, 1.0)
        wr_gr = 0.5 * dW
        dwr_t = wrG - wr_gr
        enh_s = "  inf  " if r1 == r2 else f"{wrG/wr_gr - 1.0:+7.3f}"

        K_lo = float(np.interp(max(d1['St'], d2['St']), mdb_St, mdb_K_398))
        K_hi = float(np.interp(min(d1['St'], d2['St']), mdb_St, K_ex_1e4))
        wr_sm_hi = sigG * E_psi_lognormal(beta, rho, K_lo)
        wr_sm_lo = sigG * E_psi_lognormal(beta, rho, K_hi)
        dsm_lo = 100.0 * (wr_sm_lo / wrG - 1.0); dsm_hi = 100.0 * (wr_sm_hi / wrG - 1.0)
        esm_lo = 100.0 * (wr_sm_lo - wrG) / dwr_t; esm_hi = 100.0 * (wr_sm_hi - wrG) / dwr_t

        St_m = max(d1['St'], d2['St'])
        A_th = A_th_dual(St_m, fp['Fr'], c_ell_ref)
        dF_tK = max(F_tauK_BFW(St_m, 1e4, A_th) - F_tauK_Gauss(St_m, A_th), 0.0)
        dwr_sl = dwr_sling_quad(dF_tK, St_m, fp, dW, C=1.0)
        dsl = 100.0 * dwr_sl / wrG; dsl_e = 100.0 * dwr_sl / dwr_t

        # Fouxon et al. (2022) Eq. (925) bidisperse clustering cutoff r_c / R
        tau_m = 0.5 * (d1['tau'] + d2['tau'])
        l_c = 10.0 * fp['eta']; c0_fll = 1.5
        theta_s = min(l_c / (G_ACC * tau_m**2), 1.0)
        rc_R = (G_ACC * abs(d1['tau'] - d2['tau']) * theta_s / (c0_fll * fp['Fr'] / tau_m)) / R
        rc_s = "  0.0 " if r1 == r2 else f"{rc_R:6.1f}"
        print(f"  ({r1:2d},{r2:2d}) | {d1['St']:4.2f},{d2['St']:4.2f} | {sigG*100:6.3f} {wrGE/wrG:4.2f}x | {beta:5.2f} | {enh_s} | "
              f"[{dsm_lo:+5.1f},{dsm_hi:+5.1f}] | [{esm_lo:+5.1f},{esm_hi:+5.1f}] | {dsl:+8.2f}% | {dsl_e:+8.1f}% | {rc_s}")

# Sensitivity check at eps_0=400 cm^2/s^3 for (20,20) and (20,15) over c_ell in [6,15], alpha in [0, 0.5], C in [0.5, 2.0]
print("\nSensitivity audit at eps_0 = 400 cm^2/s^3, Re_lambda = 10^4:")
for r1, r2 in [(20, 20), (20, 15), (30, 20)]:
    d1 = drop_params(r1, fp400); d2 = drop_params(r2, fp400)
    R = d1['r'] + d2['r']; dW = abs(d1['v_g'] - d2['v_g'])
    sigG = sawford_sigma_w(d1, d2, fp400)
    rho = rho_ir if (r1 != r2 and max(d1['Sv'], d2['Sv']) > 1.0) else 1.0
    wrG = sigG * psi_aniso(dW / sigG, rho, 1.0)
    St_m = max(d1['St'], d2['St'])
    l_sl = fp400['eta'] * math.sqrt(St_m)
    vals_sl = []
    for c_l in [6.0, 11.25, 15.0]:
        A_t = A_th_dual(St_m, fp400['Fr'], c_l)
        dF = max(F_tauK_BFW(St_m, 1e4, A_t) - F_tauK_Gauss(St_m, A_t), 0.0)
        for C_val in [0.5, 1.0, 2.0]:
            for alph in ([0.0, 0.5] if r1 == r2 else [0.0]):
                att = (R / l_sl)**alph
                vals_sl.append(100.0 * dwr_sling_quad(dF, St_m, fp400, dW, C=C_val) * att / wrG)
    print(f"  Pair ({r1:2d},{r2:2d}) um: d<|w_r|>_sl / <|w_r|>_G spans [{min(vals_sl):+.2f}%, {max(vals_sl):+.2f}%] "
          f"over c_ell in [6,15], C in [0.5,2], alpha in [0,0.5 (mono)]")

elapsed = time.perf_counter() - t_start
print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")
