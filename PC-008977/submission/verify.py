#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-8977:
Quiet-Sun magnetic energy spectrum at horizontal scales below 10 km.

Uses ONLY Python standard library + numpy + scipy; no network, no external files.
Reproduces all quantitative tables, analytical identities, PDE solutions, MC SDE
checks, published DNS/simulation benchmarks, and discrimination metrics reported
in SOLUTION.md. Exits with code 0 iff all assertions pass.
"""

import json
import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh_tridiagonal, solve_banded, solve_continuous_lyapunov
from scipy.optimize import minimize
from scipy.special import gamma as gamma_fn

t_start = time.time()

# =============================================================================
# Embedded digitized curves extracted from published vector figures:
#   - Warnecke et al. (2023) Nat. Astron. 7, 662 (arXiv:2306.03991, pspec_pap.pdf)
#   - Rempel (2014) ApJ 789, 132 (arXiv:1405.6814, fig03.pdf O2a & fig05.pdf O4a)
# =============================================================================
BENCHMARKS = json.loads(r"""{"warn_R":{"keta":36.701,"knu":1861.55,"k":[36.701,39.923,43.429,47.242,51.39,55.903,60.812,66.151,71.96,78.278,85.152,92.629,100.76,109.61,119.23,129.7,141.09,153.48,166.96,181.62,197.57,214.92,233.79,254.31,276.65,300.94,327.36,356.11,387.37,421.39,458.39,498.64,542.42,590.05,641.86,698.23,759.54,826.23,898.78,977.7,1063.5,1156.9,1258.5,1369.0,1489.2],"Eu":[0.0012835,0.0010986,0.00094954,0.00082571,0.00070319,0.00060877,0.00053188,0.00046461,0.00040637,0.00035787,0.00031738,0.0002833,0.00024792,0.00022297,0.00019715,0.00017775,0.00015884,0.00014273,0.00012721,0.00011293,0.00010023,8.8733e-05,7.7665e-05,6.7579e-05,5.8228e-05,4.9669e-05,4.1742e-05,3.4982e-05,2.8843e-05,2.3433e-05,1.8772e-05,1.4743e-05,1.1455e-05,8.6536e-06,6.4282e-06,4.6705e-06,3.2923e-06,2.2502e-06,1.493e-06,9.527e-07,5.8418e-07,3.4418e-07,1.9294e-07,1.0389e-07,5.3464e-08],"Eb":[0.19581,0.16459,0.13804,0.11426,0.091884,0.074443,0.060377,0.048142,0.038136,0.030182,0.023936,0.018862,0.014531,0.011423,0.0087963,0.0068792,0.0053108,0.0040976,0.0031342,0.0023839,0.0018078,0.0013593,0.0010131,0.00074781,0.00054673,0.00039446,0.00027883,0.00019785,0.00013832,9.4068e-05,6.3568e-05,4.2003e-05,2.7275e-05,1.7267e-05,1.074e-05,6.4833e-06,3.8064e-06,2.1596e-06,1.1799e-06,6.1772e-07,3.0915e-07,1.4692e-07,6.5379e-08,2.75e-08,1.0824e-08]},"warn_L":{"keta":75.995,"knu":700.92,"k":[75.995,79.526,83.222,87.089,91.136,95.371,99.803,104.44,109.29,114.37,119.69,125.25,131.07,137.16,143.53,150.2,157.18,164.49,172.13,180.13,188.5,197.26,206.43,216.02,226.06,236.57,247.56,259.06,271.1,283.7,296.88,310.68,325.12,340.22,356.03,372.58,389.89,408.01,426.97,446.81,467.58,489.3,512.04,535.84,560.74],"Eu":[0.00056576,0.000527,0.00049238,0.00045836,0.00042655,0.00039694,0.00037015,0.00033764,0.00031069,0.00028681,0.00026071,0.00024019,0.00021656,0.00019792,0.00017814,0.00016036,0.0001443,0.00012905,0.00011515,0.0001024,8.9984e-05,7.977e-05,6.9615e-05,6.0656e-05,5.2734e-05,4.5537e-05,3.9136e-05,3.3418e-05,2.8554e-05,2.4053e-05,2.0168e-05,1.6933e-05,1.4038e-05,1.1588e-05,9.4971e-06,7.6802e-06,6.2097e-06,4.9697e-06,3.9368e-06,3.08e-06,2.3829e-06,1.8303e-06,1.3878e-06,1.0429e-06,7.6975e-07],"Eb":[0.23287,0.21417,0.19624,0.17969,0.16345,0.14814,0.13503,0.11924,0.10611,0.094705,0.083037,0.073399,0.063465,0.055492,0.047609,0.040586,0.034679,0.02936,0.024639,0.020601,0.016936,0.014007,0.011372,0.0092212,0.0073973,0.0059064,0.0046518,0.0036463,0.0028438,0.0021807,0.001662,0.0012637,0.00094655,0.00070552,0.00052032,0.00037787,0.00027462,0.00019595,0.00013908,9.6955e-05,6.7026e-05,4.5937e-05,3.0994e-05,2.0786e-05,1.3621e-05]},"rempel_O2a":{"f":[0.16276,0.189,0.21948,0.25487,0.29597,0.3437,0.39913,0.46349,0.53823,0.62502,0.72581,0.84285,0.97877,1.1366,1.3199,1.5327,1.7799,2.0669,2.4002,2.7873,3.2367,3.7587,4.3648,5.0687,5.886,6.8352,7.9374,9.2174,10.704,12.43,14.434,16.762,19.465,22.604,26.249,30.481,35.397,41.105,47.733,55.43,64.369,74.749,86.803,100.8,117.05,135.93,157.85,183.31,212.86,247.19],"Ek":[77354000000.0,86755000000.0,97673000000.0,110350000000.0,125070000000.0,142410000000.0,162970000000.0,186850000000.0,198390000000.0,202480000000.0,198290000000.0,181760000000.0,135530000000.0,115560000000.0,99576000000.0,81779000000.0,55386000000.0,42425000000.0,32233000000.0,23286000000.0,15396000000.0,10790000000.0,6726700000.0,4379400000.0,2956900000.0,1972900000.0,1342000000.0,912620000.0,636420000.0,459610000.0,327980000.0,238450000.0,178030000.0,133990000.0,99822000.0,73535000.0,55686000.0,41694000.0,30519000.0,21822000.0,15298000.0,10151000.0,6417100.0,3795000.0,2002600.0,968260.0,419600.0,179020.0,77953.0,42232.0],"Em":[893890000.0,1014000000.0,1153400000.0,1315400000.0,1503500000.0,1717700000.0,1959000000.0,2239200000.0,2454500000.0,2641400000.0,2692700000.0,2679700000.0,2641000000.0,2633600000.0,2788100000.0,2685000000.0,2503000000.0,2500900000.0,2424400000.0,2258700000.0,2216800000.0,2163500000.0,2059400000.0,1858300000.0,1676600000.0,1498700000.0,1338300000.0,1129400000.0,979980000.0,821190000.0,673420000.0,557660000.0,443510000.0,352880000.0,269470000.0,210690000.0,160020000.0,117320000.0,83920000.0,59732000.0,40606000.0,26620000.0,16491000.0,9662400.0,5060100.0,2446600.0,1082700.0,460420.0,196170.0,99120.0]},"rempel_O4a_t001":{"f":[0.16271,0.18923,0.22007,0.25594,0.29766,0.34617,0.40259,0.46821,0.54452,0.63327,0.73648,0.85652,0.99612,1.1585,1.3473,1.5669,1.8223,2.1193,2.4647,2.8664,3.3336,3.8769,4.5088,5.2437,6.0983,7.0922,8.2482,9.5925,11.156,12.974,15.089,17.548,20.408,23.735,27.603,32.102,37.334,43.419,50.496,58.726,68.298,79.429,92.375,107.43,124.94],"Ek":[10391000000.0,11336000000.0,12435000000.0,13713000000.0,15199000000.0,16287000000.0,16575000000.0,16910000000.0,15942000000.0,14251000000.0,11772000000.0,8923500000.0,6095700000.0,4032300000.0,2679600000.0,1797700000.0,1200000000.0,803600000.0,550300000.0,386020000.0,279060000.0,204870000.0,157820000.0,123440000.0,97633000.0,78243000.0,62785000.0,51131000.0,40812000.0,32266000.0,25591000.0,19978000.0,15262000.0,11681000.0,8606200.0,6155500.0,4168300.0,2703200.0,1628600.0,905890.0,466320.0,224810.0,105690.0,51948.0,33447.0],"Em":[701740000.0,761370000.0,830730000.0,911380000.0,1005200000.0,1083400000.0,1127200000.0,1178200000.0,1174700000.0,1144700000.0,1129900000.0,1120300000.0,1115800000.0,1115600000.0,1081300000.0,1019200000.0,947740000.0,874860000.0,791440000.0,704250000.0,619740000.0,535020000.0,442840000.0,367570000.0,298350000.0,238740000.0,187910000.0,146280000.0,112200000.0,85631000.0,64094000.0,46816000.0,33931000.0,24239000.0,16997000.0,11438000.0,7412400.0,4607500.0,2690200.0,1453500.0,723960.0,329970.0,143660.0,63322.0,34858.0]}}""")

# Physical constants (SI, CODATA)
E_Q  = 1.602176634e-19
M_E  = 9.1093837015e-31
M_P  = 1.67262192369e-27
K_B  = 1.380649e-23
EPS0 = 8.8541878128e-12
MU0  = 4.0 * np.pi * 1e-7
C_K  = 1.5  # Kolmogorov constant for 3D kinetic energy spectrum E_K(k) = C_K eps^(2/3) k^(-5/3)

C_5_3  = np.sqrt(np.pi) * gamma_fn(4.0 / 3.0) / (2.0 * gamma_fn(11.0 / 6.0))
C_11_3 = np.sqrt(np.pi) * gamma_fn(7.0 / 3.0) / (2.0 * gamma_fn(17.0 / 6.0))

def A_aniso(xi):
    return 3.0 * (7.0 * xi + 3.0) / (17.0 * (xi + 1.0)) if np.isfinite(xi) else 21.0 / 17.0

def energy_cgs(f_Mm, E_val):
    """Integrate Rempel-normalized 2D horizontal energy spectrum: int E(f) dk_h = 2*pi*int E(f) df [erg/cm^3]."""
    return 2.0 * np.pi * np.trapezoid(E_val, f_Mm * 1e-8)

# =============================================================================
# SECTION 1: Height-Resolved Quiet-Sun Photospheric Microphysics & Scales
# =============================================================================
print("=" * 78)
print("SECTION 1: QUIET-SUN PHOTOSPHERIC MICROPHYSICS & DISSIPATION SCALES (z=0-500 km)")
print("=" * 78)

# VAL-C Table 12 (Vernazza, Avrett & Loeser 1981) + Khomenko & Collados (2012, arXiv:1112.3374, f1.eps)
# Columns: z_km, T_K, nH_cgs, ne_cgs, rho_cgs, etaO_KC [m^2/s], etaH_KC [m^2/s], etaA_KC [m^2/s]
VALC_KC = [
    (  0.0, 6420.0, 1.166e17, 6.433e13, 2.727e-7, 3.95e3, 5.74e3, 4.25e1),
    (100.0, 5455.0, 5.754e16, 1.066e13, 1.346e-7, 1.03e4, 2.43e4, 2.32e2),
    (200.0, 4990.0, 2.495e16, 3.588e12, 5.838e-8, 1.24e4, 4.29e4, 6.24e2),
    (300.0, 4700.0, 1.008e16, 1.391e12, 2.358e-8, 1.32e4, 6.75e4, 1.49e3),
    (400.0, 4465.0, 3.873e15, 5.483e11, 9.060e-9, 1.34e4, 1.04e5, 3.62e3),
    (500.0, 4170.0, 1.404e15, 2.138e11, 3.285e-9, 1.31e4, 1.59e5, 8.75e3),
]
# Vranjes & Krstic (2013, arXiv:1304.4010, Table 2) neutral-H dynamic viscosity [Pa*s]
T_VK  = np.array([4400.0, 4990.0, 6560.0, 11150.0])
MU_VK = np.array([3.95e-5, 4.20e-5, 5.50e-5, 8.60e-5])

# Extract turbulent cascade rates eps(z) from Rempel (2014) O2a (z=0) and O4a (tau=0.01, z~320 km) at f=20 Mm^-1 (lam=50 km)
f_O2a = np.array(BENCHMARKS["rempel_O2a"]["f"])
Ek_O2a = np.array(BENCHMARKS["rempel_O2a"]["Ek"])
Em_O2a = np.array(BENCHMARKS["rempel_O2a"]["Em"])
f_O4u = np.array(BENCHMARKS["rempel_O4a_t001"]["f"])
Ek_O4u = np.array(BENCHMARKS["rempel_O4a_t001"]["Ek"])
Em_O4u = np.array(BENCHMARKS["rempel_O4a_t001"]["Em"])

rho0_cgs, rho320_cgs = 2.727e-7, 1.90e-8
kh_20 = 2.0 * np.pi * 20.0 * 1e-6  # m^-1
eps_z0   = ((np.interp(20.0, f_O2a, Ek_O2a) / rho0_cgs) * 1e-6 / (C_5_3 * C_K * kh_20**(-5.0 / 3.0)))**1.5
eps_z320 = ((np.interp(20.0, f_O4u, Ek_O4u) / rho320_cgs) * 1e-6 / (C_5_3 * C_K * kh_20**(-5.0 / 3.0)))**1.5
H_eps = -320.0 / np.log(eps_z320 / eps_z0)

L0_m = 1.0e6  # 1 Mm granulation integral scale
sig_in, sig_en = 5.0e-19, 1.0e-19  # m^2 (Khomenko & Collados 2012)

print(f"  Rempel-anchored cascade rate: eps(0 km) = {eps_z0:.1f} m^2/s^3, eps(320 km) = {eps_z320:.1f} m^2/s^3")
print(f"  {"z(km)":>5s} {"etaO(SI)":>9s} {"etaA100":>8s} {"etaA300":>8s} {"nu(SI)":>8s} {"Pm":>9s} {"lam_nu(m)":>9s} {"lam_O(km)":>9s} {"lam100":>7s} {"lam300":>7s} {"Rm_O":>8s}")

phot = []
for z_km, T, nH_cgs, ne_cgs, rho_cgs, etaO_kc, etaH_kc, etaA_kc in VALC_KC:
    n_n, n_e, rho = nH_cgs * 1e6, ne_cgs * 1e6, rho_cgs * 1e3
    nu_in = n_n * np.sqrt(8.0 * K_B * T / (np.pi * 0.5 * M_P)) * sig_in
    nu_en = n_n * np.sqrt(8.0 * K_B * T / (np.pi * M_E)) * sig_en
    T_eV = K_B * T / E_Q
    Lam = 23.4 - 1.15 * np.log10(ne_cgs) + 3.45 * np.log10(T_eV)
    nu_ei = (n_e * E_Q**4 * Lam / (3.0 * M_E**2 * EPS0**2)) * (M_E / (2.0 * np.pi * K_B * T))**1.5
    etaO_ana = M_E * (nu_ei + nu_en) / (E_Q**2 * n_e * MU0)
    # Cross-check analytic vs extracted Khomenko f1.eps Ohmic diffusivity (within 20%)
    assert 0.80 <= etaO_ana / etaO_kc <= 1.10, f"etaO mismatch at z={z_km}: {etaO_ana/etaO_kc}"

    rho_n_frac = 1.0 - (n_e * M_P / rho)
    etaA_per_T2 = (rho_n_frac**2) / ((n_e * M_P * nu_in + n_e * M_E * nu_en) * MU0)
    B_tube_T = etaH_kc * E_Q * n_e * MU0
    etaA_tube_ana = etaA_per_T2 * (B_tube_T**2)
    assert 0.90 <= etaA_tube_ana / etaA_kc <= 1.35, f"etaA mismatch at z={z_km}: {etaA_tube_ana/etaA_kc}"

    etaA_100 = etaA_per_T2 * (100e-4)**2
    etaA_300 = etaA_per_T2 * (300e-4)**2
    etaA_500 = etaA_per_T2 * (500e-4)**2
    etaA_1kG = etaA_per_T2 * (1000e-4)**2
    nu_kin = float(np.interp(T, T_VK, MU_VK)) / rho
    Pm = nu_kin / etaO_kc
    eps_z = eps_z0 * np.exp(-z_km / H_eps)
    u_z = (eps_z * L0_m)**(1.0 / 3.0)

    lam_nu_m = 2.0 * np.pi * (nu_kin**3 / eps_z)**0.25
    lam_O_km = 2.0 * np.pi * (etaO_kc**3 / eps_z)**0.25 / 1e3
    lam_100_km = 2.0 * np.pi * ((etaO_kc + (2.0/3.0)*etaA_100)**3 / eps_z)**0.25 / 1e3
    lam_300_km = 2.0 * np.pi * ((etaO_kc + (2.0/3.0)*etaA_300)**3 / eps_z)**0.25 / 1e3
    lam_500_km = 2.0 * np.pi * ((etaO_kc + (2.0/3.0)*etaA_500)**3 / eps_z)**0.25 / 1e3
    lam_1kG_km = 2.0 * np.pi * ((etaO_kc + (2.0/3.0)*etaA_1kG)**3 / eps_z)**0.25 / 1e3
    Rm_O = u_z * L0_m / etaO_kc
    Re_z = u_z * L0_m / nu_kin

    phot.append(dict(z=z_km, T=T, rho=rho, etaO=etaO_kc, etaA_per_T2=etaA_per_T2,
                     etaA_100=etaA_100, etaA_300=etaA_300, etaA_500=etaA_500,
                     nu=nu_kin, Pm=Pm, eps=eps_z, lam_nu_m=lam_nu_m, lam_O_km=lam_O_km,
                     lam_100_km=lam_100_km, lam_300_km=lam_300_km, lam_500_km=lam_500_km,
                     lam_1kG_km=lam_1kG_km, Rm_O=Rm_O, Re=Re_z))
    print(f"  {z_km:5.0f} {etaO_kc:9.2e} {etaA_100:8.2e} {etaA_300:8.2e} {nu_kin:8.2e} {Pm:9.2e} {lam_nu_m:9.3f} {lam_O_km:9.3f} {lam_100_km:7.3f} {lam_300_km:7.3f} {Rm_O:8.2e}")

print(f"  Ambipolar knee at z=400 km: 100 G -> {phot[4]['lam_100_km']:.3f} km | 500 G -> {phot[4]['lam_500_km']:.3f} km | 1000 G -> {phot[4]['lam_1kG_km']:.3f} km")
assert 0.40 < phot[0]["lam_O_km"] < 0.55
assert phot[0]["lam_O_km"] / 0.025 > 15.0  # >15x larger than Stenflo's 25 m Spitzer estimate
assert 1.0 < phot[4]["lam_100_km"] < 1.4
assert 3.0 < phot[4]["lam_500_km"] < 4.0
assert 8.0 < phot[4]["lam_1kG_km"] < 10.5
assert 5.0 < phot[5]["lam_300_km"] < 7.5
assert 3e-5 < phot[0]["Pm"] < 1e-4

# =============================================================================
# SECTION 2: Exact Coupled Linear MHD Lyapunov Theorem, MC SDE & 2D Projection
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: COUPLED LINEAR MHD LYAPUNOV THEOREM, MC SDE & 2D PROJECTION")
print("=" * 78)

# 2A: Verify exact closed-form Lyapunov covariance vs scipy.linalg.solve_continuous_lyapunov & MC SDE
rng = np.random.default_rng(123)
sde_cases = [
    ("Weak field (S_eta=0.2, k=3 k_eta)",  1.0,   9.0,  0.6),
    ("Intermediate (S_eta=1, k=2 k_eta)",  1.0,   4.0,  2.0),
    ("Photosphere (S_eta=15, k=k_eta)",    1.0,   1.0, 15.0),
    ("Photosphere (S_eta=15, k=5 k_eta)",  1.0,   8.5, 25.0),
    ("Photosphere (S_eta=15, k=40 k_eta)", 1.0, 136.0, 60.0),
]
for label, gam_u, gam_eta, om_A in sde_cases:
    denom = (1.0 + gam_eta / gam_u) * (om_A**2 + gam_eta * gam_u)
    b2_ana = (om_A**2) / denom
    u2_ana = (om_A**2 + gam_eta * (gam_eta + gam_u)) / denom
    rat_ana = (om_A**2) / (om_A**2 + gam_eta * (gam_eta + gam_u))
    assert rat_ana < 1.0

    A_mat = np.array([[-gam_u, -om_A], [om_A, -gam_eta]])
    Qc = np.array([[2.0 * gam_u, 0.0], [0.0, 0.0]])
    Sig = solve_continuous_lyapunov(A_mat, -Qc)
    assert abs(Sig[0, 0] - u2_ana) < 1e-12 and abs(Sig[1, 1] - b2_ana) < 1e-12

    # Independent Crank-Nicolson stochastic time integration
    dt = 0.025 / max(gam_u, gam_eta, om_A)
    n_steps = min(int(14.0 / min(gam_u, gam_eta) / dt), 20000)
    n_ens = 3000
    x = np.zeros((2, n_ens))
    I2 = np.eye(2)
    L_inv = np.linalg.inv(I2 - 0.5 * dt * A_mat)
    R_op  = I2 + 0.5 * dt * A_mat
    noise_amp = np.sqrt(2.0 * gam_u * dt)
    for _ in range(n_steps):
        rhs = R_op @ x
        rhs[0] += noise_amp * rng.standard_normal(n_ens)
        x = L_inv @ rhs
    rat_mc = np.mean(x[1]**2) / np.mean(x[0]**2)
    rel_err = abs(rat_mc - rat_ana) / rat_ana
    print(f"  {label:36s}: b2/u2_MC={rat_mc:.4f}, exact={rat_ana:.4f}, rel_err={rel_err:.4f}")
    assert rel_err < 0.05

# 2B: Verify exact rational identity c_{11/3} / c_{5/3} = 8/11 and anisotropic 2D projection A(xi_B)
assert abs(C_11_3 / C_5_3 - 8.0 / 11.0) < 1e-15
print(f"  Exact Gamma ratio identity: c_{{11/3}}/c_{{5/3}} = {C_11_3/C_5_3:.12f} == 8/11 (err={abs(C_11_3/C_5_3 - 8/11):.2e})")

kh_big = 100.0
th = np.linspace(0.0, np.pi / 2.0 - 1e-6, 15000)
kz = kh_big * np.tan(th)
dkz_dth = kh_big / (np.cos(th)**2)
km = np.sqrt(kh_big**2 + kz**2)
Phi_u = (km**(-5.0 / 3.0)) / (4.0 * np.pi * km**2)
EB_3d_iso = (1.0 / 3.0) * (kh_big**(-11.0 / 3.0))

for nm, xi in [("Vertical (xi=0)", 0.0), ("Isotropic (xi=2)", 2.0), ("Upper phot. (xi=6.25)", 6.25), ("Horizontal (xi=inf)", np.inf)]:
    Bh2, Bz2 = (xi / (1.0 + xi), 1.0 / (1.0 + xi)) if np.isfinite(xi) else (1.0, 0.0)
    EB_2d_num = 2.0 * np.pi * kh_big * 2.0 * np.trapezoid((0.5 * kh_big**2 * Bh2 + kz**2 * Bz2) * Phi_u / (km**4) * dkz_dth, th)
    EB_2d_ana = C_11_3 * A_aniso(xi) * EB_3d_iso
    rel = abs(EB_2d_num - EB_2d_ana) / EB_2d_ana
    print(f"  2D projection {nm:24s}: A(xi)={A_aniso(xi):.5f}, c_{{11/3}}*A={C_11_3*A_aniso(xi):.6f}, rel_err={rel:.2e}")
    assert rel < 1e-13
assert abs(A_aniso(np.inf) / A_aniso(0.0) - 7.0 / 3.0) < 1e-15

# =============================================================================
# SECTION 3: Benchmark Against Warnecke et al. (2023) Low-Pm Kinematic DNS
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: BENCHMARK AGAINST WARNECKE ET AL. (2023) LOW-Pm DNS")
print("=" * 78)

def rms_dex(pred, obs):
    c = np.mean(np.log10(obs) - np.log10(pred))
    return float(np.sqrt(np.mean((np.log10(obs) - np.log10(pred) - c)**2)))

for label, key in [("Right panel (Re=32930, Pm=0.005)", "warn_R"), ("Left panel  (Re=7958,  Pm=0.050)", "warn_L")]:
    d = BENCHMARKS[key]
    k_arr = np.array(d["k"])
    Eu = np.array(d["Eu"])
    Eb = np.array(d["Eb"])
    keta = d["keta"]
    x = k_arr / keta

    e_k3   = rms_dex(k_arr**(-3.0), Eb)
    e_k113 = rms_dex(k_arr**(-11.0 / 3.0), Eb)
    e_gol  = rms_dex(Eu / (k_arr**2), Eb)
    e_kaz  = rms_dex(Eu / (k_arr**(2.0 / 3.0)), Eb)
    res_ft = minimize(lambda p: rms_dex(Eu / (x**2 + np.exp(p[0]) * x**(2.0 / 3.0)), Eb), [0.0], method="Nelder-Mead")
    e_ft = float(res_ft.fun)
    c_tau_opt = float(np.exp(res_ft.x[0]))
    e_ft_061 = rms_dex(Eu / (x**2 + 0.61 * x**(2.0 / 3.0)), Eb)

    print(f"  {label}: k_eta={keta:.2f}, k_nu={d['knu']:.1f}, dynamic range={np.log10(Eb.max()/Eb.min()):.2f} dex")
    print(f"    RMS dex: finite-tau_k(opt c_tau={c_tau_opt:.2f})={e_ft:.4f} [c_tau=0.61: {e_ft_061:.4f}] | Golitsyn={e_gol:.4f} | Kazantsev={e_kaz:.4f} | k^-3={e_k3:.4f} | k^-11/3={e_k113:.4f}")
    assert e_ft < 0.08
    assert e_ft < 0.25 * e_k3 and e_ft < 0.25 * e_k113

# =============================================================================
# SECTION 4: Full-Spectrum Kazantsev-Kraichnan PDE Solver (up to Solar Re=1e10)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: FULL-SPECTRUM KAZANTSEV-KRAICHNAN SOLVER & B0-TANGLING EQUIVALENCE")
print("=" * 78)

def g_over_z2(z):
    out = np.empty_like(z, dtype=float)
    s = z < 1e-2
    zs, zl = z[s], z[~s]
    out[s] = 1.0/3.0 - zs**2/30.0 + zs**4/840.0 - zs**6/45360.0
    out[~s] = (np.sin(zl)/zl - np.cos(zl)) / (zl**2)
    return out

def one_third_minus_g_over_z2(z):
    out = np.empty_like(z, dtype=float)
    s = z < 1e-2
    zs, zl = z[s], z[~s]
    out[s] = zs**2/30.0 - zs**4/840.0 + zs**6/45360.0
    out[~s] = 1.0/3.0 - (np.sin(zl)/zl - np.cos(zl)) / (zl**2)
    return out

def compute_kazantsev_coeffs(Re, r_grid):
    k0 = Re**(-0.75)
    p = 13.0 / 3.0
    k0p = k0**p
    k_min, k_max = 1e-4 * k0, 20.0
    W_fn = lambda k: 3.0 * (k**2) * np.exp(-k) / (k0p + k**p)

    k_ref = np.geomspace(k_min, k_max, 5000)
    W_ref = W_fn(k_ref)
    dI = 0.5 * (W_ref[:-1] + W_ref[1:]) * np.diff(k_ref) / 3.0
    I_tail = np.zeros_like(k_ref)
    I_tail[:-1] = np.cumsum(dI[::-1])[::-1]

    z_split, z_osc = 2.0, 100.0
    z_u = np.linspace(z_split, z_osc, 750)
    gz2_u = g_over_z2(z_u)
    g_u = (z_u**2) * gz2_u

    etaT = np.empty_like(r_grid)
    Q = np.empty_like(r_grid)
    for i, r in enumerate(r_grid):
        k_s, k_o = z_split / r, z_osc / r
        if k_s >= k_max:
            z = k_ref * r
            etaT[i] = np.trapezoid(W_ref * one_third_minus_g_over_z2(z), k_ref)
            Q[i] = 2.0 * np.trapezoid(W_ref * (k_ref**2) * g_over_z2(z), k_ref)
        else:
            if k_s > k_min:
                k_lo = np.geomspace(k_min, k_s, 240)
                W_lo = W_fn(k_lo)
                z_lo = k_lo * r
                eta_lo = np.trapezoid(W_lo * one_third_minus_g_over_z2(z_lo), k_lo)
                Q_lo = 2.0 * np.trapezoid(W_lo * (k_lo**2) * g_over_z2(z_lo), k_lo)
            else:
                eta_lo = Q_lo = 0.0
            k_start = max(k_s, k_min)
            tail_13 = np.interp(np.log(k_start), np.log(k_ref), I_tail)
            k_hi_osc = min(k_o, k_max)
            if k_hi_osc > k_start:
                if k_start == k_s and k_hi_osc == k_o:
                    k_m = z_u / r
                    W_m = W_fn(k_m)
                    T_osc = np.trapezoid(W_m * gz2_u, k_m)
                    Q_osc = (2.0 / (r**2)) * np.trapezoid(W_m * g_u, k_m)
                else:
                    n_m = min(1000, max(120, int(10 * (k_hi_osc - k_start) * r)))
                    k_m = np.linspace(k_start, k_hi_osc, n_m)
                    z_m = k_m * r
                    W_m = W_fn(k_m)
                    gz2_m = g_over_z2(z_m)
                    T_osc = np.trapezoid(W_m * gz2_m, k_m)
                    Q_osc = (2.0 / (r**2)) * np.trapezoid(W_m * (z_m**2) * gz2_m, k_m)
            else:
                T_osc = Q_osc = 0.0
            if k_o < k_max:
                k_t = np.geomspace(max(k_o, k_min), k_max, 400)
                W_t = W_fn(k_t)
                dk = np.diff(k_t); ka, kb = k_t[:-1], k_t[1:]
                sa, sb, ca, cb = np.sin(r*ka), np.sin(r*kb), np.cos(r*ka), np.cos(r*kb)
                def fp(f):
                    fa, fb = f[:-1], f[1:]
                    sl = (fb - fa) / dk
                    return ((fa*ca - fb*cb)/r + sl*(sb - sa)/(r**2)).sum(), ((fb*sb - fa*sa)/r + sl*(cb - ca)/(r**2)).sum()
                Is_t, _ = fp(W_t / k_t**3); _, Ic_t = fp(W_t / k_t**2)
                T_fil = (1.0 / r**2) * (Is_t / r - Ic_t)
                Is_q, _ = fp(W_t / k_t); _, Ic_q = fp(W_t)
                Q_fil = (2.0 / r**2) * (Is_q / r - Ic_q)
            else:
                T_fil = Q_fil = 0.0
            etaT[i] = eta_lo + tail_13 - (T_osc + T_fil)
            Q[i] = Q_lo + Q_osc + Q_fil
    return etaT, Q

def build_kaz_op(r, etaT, Q, eta):
    N = len(r)
    D = etaT + eta
    rh = np.empty(N + 1)
    rh[0] = 0.0; rh[1:N] = 0.5*(r[:-1] + r[1:]); rh[N] = r[-1] + 0.5*(r[-1] - r[-2])
    V = (rh[1:]**5 - rh[:-1]**5) / 5.0
    G = 2.0 * (rh[1:N]**4) * (0.5*(D[:-1] + D[1:])) / np.diff(r)
    Gr = 2.0 * (rh[N]**4) * D[-1] / (rh[N] - r[-1])
    main = np.empty(N)
    main[0] = -G[0]/V[0] + Q[0]
    main[1:-1] = -(G[:-1] + G[1:])/V[1:-1] + Q[1:-1]
    main[-1] = -(G[-1] + Gr)/V[-1] + Q[-1]
    off = G / np.sqrt(V[:-1] * V[1:])
    return main, off, V, G, Gr

def solve_max_eig(r, etaT, Q, eta):
    main, off, V, _, _ = build_kaz_op(r, etaT, Q, eta)
    vals, vecs = eigh_tridiagonal(main, off, select="i", select_range=(len(r)-1, len(r)-1))
    B = vecs[:, 0] / np.sqrt(V)
    return float(vals[0]), B / B[0]

def solve_forced(r, etaT, Q, eta, B0_sq=1.0):
    main, off, V, _, _ = build_kaz_op(r, etaT, Q, eta)
    ab = np.zeros((3, len(r)))
    ab[0, 1:] = off; ab[1, :] = main; ab[2, :-1] = off
    y = solve_banded((1, 1), ab, -np.sqrt(V) * (B0_sq / 3.0) * Q)
    return y / np.sqrt(V)

def spectrum_spline_filon(r, B_corr, k_eval):
    r0_arr = np.concatenate([[0.0], r])
    B0_v = B_corr[0] - (B_corr[1] - B_corr[0]) * (r[0]**2) / (r[1]**2 - r[0]**2)
    B_ext = np.concatenate([[B0_v], B_corr])
    dB = CubicSpline(r0_arr, B_ext, bc_type=((1, 0.0), (1, 0.0)))(r0_arr, 1)
    S = r0_arr * (B_ext + (r0_arr / 3.0) * dB)
    cs_S = CubicSpline(r0_arr, S, bc_type=((2, 0.0), (1, 0.0)))
    c3, c2, c1, c0 = cs_S.c
    ra, rb = r0_arr[:-1], r0_arr[1:]
    h = rb - ra
    gl_x, gl_w = np.polynomial.legendre.leggauss(5)
    gl_u, gl_wu = 0.5*(gl_x + 1.0), 0.5*gl_w
    E = np.empty_like(k_eval)
    for ik, k in enumerate(k_eval):
        small = (k * h) < 0.4
        tot = 0.0
        if np.any(small):
            dx = h[small][:, None] * gl_u[None, :]
            Sv = ((c3[small][:,None]*dx + c2[small][:,None])*dx + c1[small][:,None])*dx + c0[small][:,None]
            tot += np.sum(h[small][:, None] * gl_wu[None, :] * Sv * np.sin(k * (ra[small][:, None] + dx)))
        if np.any(~small):
            m = ~small
            hl = h[m]; a0, a1, a2, a3 = c0[m], c1[m], c2[m], c3[m]
            Sa, Sb = a0, ((a3*hl + a2)*hl + a1)*hl + a0
            dSa, dSb = a1, (3*a3*hl + 2*a2)*hl + a1
            ddSa, ddSb = 2*a2, 6*a3*hl + 2*a2
            sa, sb, ca, cb = np.sin(k*ra[m]), np.sin(k*rb[m]), np.cos(k*ra[m]), np.cos(k*rb[m])
            tot += np.sum((Sa*ca - Sb*cb)/k + (dSb*sb - dSa*sa)/k**2 + (ddSb*cb - ddSa*ca)/k**3 - 6*a3*(sb - sa)/k**4)
        E[ik] = (2.0 * k / np.pi) * tot
    return E

rmc_list = []
for Re_v in [1e3, 1e4, 1e5, 1e6, 1e8, 1e10]:
    l0 = Re_v**0.75
    rg = np.geomspace(max(1e-2, 2e-5 * l0), 30.0 * l0, 650)
    eT, Qv = compute_kazantsev_coeffs(Re_v, rg)
    assert np.all(eT > 0)
    lo, hi = 50.0, 500.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if solve_max_eig(rg, eT, Qv, Re_v / mid)[0] > 0: hi = mid
        else: lo = mid
    rmc = 0.5 * (lo + hi)
    rmc_list.append((Re_v, rmc))
    print(f"  Re = {Re_v:7.0e}: Rm_c = {rmc:6.2f}")

assert 295.0 < rmc_list[-1][1] < 306.0  # Kitchatinov (2026) asymptotic Rm_c ~ 300

# Homogeneous vs inhomogeneous equivalence at solar Re=1e10
Re_sol = 1e10
l0 = Re_sol**0.75
r_m = np.geomspace(2e-5 * l0, 30.0 * l0, 800)
eT_m, Q_m = compute_kazantsev_coeffs(Re_sol, r_m)
lo, hi = 280.0, 320.0
for _ in range(30):
    mid = 0.5 * (lo + hi)
    if solve_max_eig(r_m, eT_m, Q_m, Re_sol / mid)[0] > 0: hi = mid
    else: lo = mid
Rmc_sol = 0.5 * (lo + hi)

eta_95 = Re_sol / (0.95 * Rmc_sol)
ML_95 = solve_forced(r_m, eT_m, Q_m, eta_95, B0_sq=1.0)
_, _, Vm, Gm, Grm = build_kaz_op(r_m, eT_m, Q_m, eta_95)
Mt = ML_95 + 1.0 / 3.0
res_eq = np.empty_like(Mt)
res_eq[0] = (Gm[0]*(Mt[1]-Mt[0]))/Vm[0] + Q_m[0]*Mt[0]
res_eq[1:-1] = (Gm[1:]*(Mt[2:]-Mt[1:-1]) - Gm[:-1]*(Mt[1:-1]-Mt[:-2]))/Vm[1:-1] + Q_m[1:-1]*Mt[1:-1]
res_eq[-1] = (Grm*(1.0/3.0 - Mt[-1]) - Gm[-1]*(Mt[-1]-Mt[-2]))/Vm[-1] + Q_m[-1]*Mt[-1]
rel_equiv = np.max(np.abs(res_eq)) / np.max(np.abs(Q_m * Mt))

_, B_marg = solve_max_eig(r_m, eT_m, Q_m, Re_sol / Rmc_sol)
B_95 = ML_95 / ML_95[0]
keta_m = (Rmc_sol / Re_sol)**0.75
k_ev = np.geomspace(0.1 / l0, 400.0 * keta_m, 200)
Em_marg = spectrum_spline_filon(r_m, B_marg, k_ev)
Em_95   = spectrum_spline_filon(r_m, B_95, k_ev)

p_marg = np.trapezoid(Em_marg, k_ev)
p_95   = np.trapezoid(Em_95, k_ev)
m_cmp  = (k_ev >= 5.0 / l0) & (k_ev <= 100.0 * keta_m) & (Em_marg > 1e-10 * Em_marg.max())
rat_95 = Em_95[m_cmp] / Em_marg[m_cmp]
m_tail = (k_ev >= 10.0 * keta_m) & (k_ev <= 100.0 * keta_m) & (Em_marg > 0)
sl_marg = np.polyfit(np.log10(k_ev[m_tail]), np.log10(Em_marg[m_tail]), 1)[0]
sl_95   = np.polyfit(np.log10(k_ev[m_tail]), np.log10(Em_95[m_tail]), 1)[0]

print(f"  Solar Re=1e10: Rm_c={Rmc_sol:.2f} | K[M_L+B0^2/3] rel_err={rel_equiv:.2e}")
print(f"  Parseval: marg={p_marg:.5f}, tang95={p_95:.5f} | E_tang/E_SSD over [5k0,100k_eta]: [{rat_95.min():.3f}, {rat_95.max():.3f}]")
print(f"  White-noise sub-resistive tail slopes: SSD={sl_marg:.3f}, tang95={sl_95:.3f} (theory -7/3 = {-7/3:.3f})")
assert rel_equiv < 1e-7
assert abs(p_marg - 1.0) < 0.005 and abs(p_95 - 1.0) < 0.005
assert 0.90 < rat_95.min() and rat_95.max() < 1.15
assert abs(sl_marg + 7.0/3.0) < 0.08 and abs(sl_95 + 7.0/3.0) < 0.08

# =============================================================================
# SECTION 5: Sub-10 km Horizontal-Slice Spectrum & Energy Budget (z=0 & z=400 km)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: SUB-10 km HORIZONTAL-SLICE SPECTRUM & ENERGY BUDGET")
print("=" * 78)

def lorentz_2d_spectra(kh_arr, eps, eta, vA, xi_B=2.0, c_tau=0.61):
    th = np.linspace(0.0, np.pi / 2.0 - 1e-5, 220)
    cos_th, tan_th = np.cos(th), np.tan(th)
    w_th = (cos_th**(5.0 / 3.0)) / C_5_3
    phi = np.linspace(0.0, np.pi, 24, endpoint=False)
    cos_phi = np.cos(phi)
    vAh = vA * np.sqrt(xi_B / (1.0 + xi_B)) if np.isfinite(xi_B) else vA
    vAz = vA * np.sqrt(1.0 / (1.0 + xi_B)) if np.isfinite(xi_B) else 0.0
    em_r = np.empty_like(kh_arr)
    ek_r = np.empty_like(kh_arr)
    for i, kh in enumerate(kh_arr):
        kz, km = kh * tan_th, kh / cos_th
        ge = eta * (km**2)
        gu = c_tau * (eps * (km**2))**(1.0 / 3.0)
        kp_p = (kh * vAh * cos_phi[None, :] + kz[:, None] * vAz)**2
        kp_m = (kh * vAh * cos_phi[None, :] - kz[:, None] * vAz)**2
        fac = (1.0 + ge / gu)[:, None]
        gegu = (ge * gu)[:, None]
        gesum = (ge * (ge + gu))[:, None]
        em_avg = 0.5 * ((kp_p / (fac * (kp_p + gegu))).mean(axis=1) + (kp_m / (fac * (kp_m + gegu))).mean(axis=1))
        ek_avg = 0.5 * (((kp_p + gesum) / (fac * (kp_p + gegu))).mean(axis=1) + ((kp_m + gesum) / (fac * (kp_m + gegu))).mean(axis=1))
        em_r[i] = np.trapezoid(w_th * em_avg, th)
        ek_r[i] = np.trapezoid(w_th * ek_avg, th)
    return em_r, ek_r

# 5A: Slope & E_M/E_K diagnostics across 5 photospheric regimes
lams_km = np.array([10.0, 3.0, 1.0, 0.473, 0.2, 0.05, 0.01, 0.002])
kh_diag = 2.0 * np.pi / (lams_km * 1e3)
r0, r4 = phot[0], phot[4]
eta4_100 = r4["etaO"] + (2.0 / 3.0) * r4["etaA_100"]
eta4_500 = r4["etaO"] + (2.0 / 3.0) * r4["etaA_500"]

diag_cases = [
    ("z=0 SSD iso (226G, xi=2)",      r0["eps"], r0["etaO"], 226e-4/np.sqrt(MU0*r0["rho"]), 2.0),
    ("z=0 Tubes vert (226G, xi=0)",   r0["eps"], r0["etaO"], 226e-4/np.sqrt(MU0*r0["rho"]), 0.0),
    ("z=0 Passive B0 (20G, xi=2)",    r0["eps"], r0["etaO"],  20e-4/np.sqrt(MU0*r0["rho"]), 2.0),
    ("z=400 SSD (100G, xi=6.25)",     r4["eps"], eta4_100,    100e-4/np.sqrt(MU0*r4["rho"]), 6.25),
    ("z=400 500G Tube (500G, xi=0)",  r4["eps"], eta4_500,    500e-4/np.sqrt(MU0*r4["rho"]), 0.0),
]
diag_out = {}
for nm, eps_c, eta_c, vA_c, xi_c in diag_cases:
    v_eta = (eps_c * eta_c)**0.25
    S_eta = vA_c / v_eta
    lam_e = 2.0 * np.pi * (eta_c**3 / eps_c)**0.25 / 1e3
    em_r, ek_r = lorentz_2d_spectra(kh_diag, eps_c, eta_c, vA_c, xi_c, c_tau=0.61)
    EM_rel = (kh_diag**(-5.0 / 3.0)) * em_r
    sl_10_1 = float(np.polyfit(np.log10(kh_diag[:3]), np.log10(EM_rel[:3]), 1)[0])
    sl_sub  = float(np.polyfit(np.log10(kh_diag[4:7]), np.log10(EM_rel[4:7]), 1)[0])
    diag_out[nm] = dict(S_eta=S_eta, lam_e=lam_e, em_r=em_r, ek_r=ek_r, sl_10_1=sl_10_1, sl_sub=sl_sub)
    print(f"  {nm:30s}: lam_eta={lam_e:5.3f} km, S_eta={S_eta:5.1f} | sl[10-1km]={sl_10_1:5.2f}, sl[0.2-0.01km]={sl_sub:5.2f} | E_M/E_K(lam_eta)={em_r[3]/ek_r[3]:.2f}")
    assert np.all(em_r / ek_r < 1.0)  # strict sub-equipartition everywhere!

# Check key discrimination ratios:
# 1) Strong-field Joule -3.00 vs weak-field passive -3.36
assert -3.08 < diag_out["z=0 SSD iso (226G, xi=2)"]["sl_sub"] < -2.92
assert -3.45 < diag_out["z=0 Passive B0 (20G, xi=2)"]["sl_sub"] < -3.28
# 2) Passive power deficit at 10 m and 2 m
def_10m = diag_out["z=0 SSD iso (226G, xi=2)"]["em_r"][6] / diag_out["z=0 Passive B0 (20G, xi=2)"]["em_r"][6]
def_2m  = diag_out["z=0 SSD iso (226G, xi=2)"]["em_r"][7] / diag_out["z=0 Passive B0 (20G, xi=2)"]["em_r"][7]
# 3) Upper-photosphere ambipolar suppression at 1 km (100 G SSD vs 500 G tube)
sup_1km = diag_out["z=400 SSD (100G, xi=6.25)"]["em_r"][2] / diag_out["z=400 500G Tube (500G, xi=0)"]["em_r"][2]
print(f"  Discrimination ratios: SSD/Passive power at 10m={def_10m:.2f}x, at 2m={def_2m:.2f}x | z=400km SSD/Tube at 1km={sup_1km:.2f}x")
assert def_10m > 5.5 and def_2m > 12.0 and sup_1km > 3.0

# 5B: Integrated sub-10 km energy fractions at z=0 and z=400 km
f_g0 = np.geomspace(f_O2a.min(), 1e5, 450)
kh_g0 = 2.0 * np.pi * f_g0 * 1e-6
# Exact log-linear interpolation of O2a E_M = E_K crossover
lr = np.log(Em_O2a / Ek_O2a)
idx_cr = int(np.where(lr > 0)[0][0])
t_cr = -lr[idx_cr - 1] / (lr[idx_cr] - lr[idx_cr - 1])
f_cr = float(np.exp((1.0 - t_cr) * np.log(f_O2a[idx_cr - 1]) + t_cr * np.log(f_O2a[idx_cr])))
EK_cr = float(np.exp(np.interp(np.log(f_cr), np.log(f_O2a), np.log(Ek_O2a))))
vA0 = 226e-4 / np.sqrt(MU0 * r0["rho"])
f_eta0 = 1000.0 / r0["lam_O_km"]

em_r_fid, _ = lorentz_2d_spectra(kh_g0, r0["eps"], r0["etaO"], vA0, 2.0, c_tau=0.61)
em_r_ct15, _ = lorentz_2d_spectra(kh_g0, r0["eps"], r0["etaO"], vA0, 2.0, c_tau=1.51)
em_r_3x, _  = lorentz_2d_spectra(kh_g0, 3.0*r0["eps"], r0["etaO"], vA0, 2.0, c_tau=0.61)
em_r_13, _  = lorentz_2d_spectra(kh_g0, r0["eps"]/3.0, r0["etaO"], vA0, 2.0, c_tau=0.61)

models_z0 = [
    ("Rempel O2a ILES (2 km grid)",        np.where(f_g0 <= f_O2a.max(), np.interp(f_g0, f_O2a, Em_O2a), 0.0)),
    ("Lorentz-MHD SSD (fiducial c_t=0.61)", np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), EK_cr*(f_g0/f_cr)**(-5/3)*em_r_fid)),
    ("Lorentz-MHD SSD (c_tau=1.51 check)",  np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), EK_cr*(f_g0/f_cr)**(-5/3)*em_r_ct15)),
    ("Lorentz-MHD SSD (3x eps)",            np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), EK_cr*(f_g0/f_cr)**(-5/3)*em_r_3x)),
    ("Lorentz-MHD SSD (eps/3)",             np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), EK_cr*(f_g0/f_cr)**(-5/3)*em_r_13)),
    ("Lorentz-MHD SSD (-3/2 cascade)",      np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), EK_cr*(f_g0/f_cr)**(-1.5)*em_r_fid)),
    ("Stenflo -5/3 (to 25 m cutoff)",       np.where(f_g0 <= f_cr, np.interp(f_g0, f_O2a, Em_O2a), np.where(f_g0 <= 4e4, EK_cr*(f_g0/f_cr)**(-5/3), 0.0))),
]
print(f"\n  z=0 km energy budget (anchored at O2a E_M=E_K crossover f={f_cr:.2f} Mm^-1, lam={1000/f_cr:.1f} km):")
res_z0 = {}
for nm, arr in models_z0:
    Et = energy_cgs(f_g0, arr)
    E100 = energy_cgs(f_g0[f_g0 >= 10.0], arr[f_g0 >= 10.0])
    E10  = energy_cgs(f_g0[f_g0 >= 100.0], arr[f_g0 >= 100.0])
    Eeta = energy_cgs(f_g0[f_g0 >= f_eta0], arr[f_g0 >= f_eta0])
    Brms = np.sqrt(8.0 * np.pi * Et)
    res_z0[nm] = (Brms, E100/Et, E10/Et, Eeta/Et)
    print(f"    {nm:36s}: Brms={Brms:5.1f} G | F(<100km)={E100/Et:.3f} | F(<10km)={E10/Et:.4f} | F(<lam_eta)={Eeta/Et:.5f}")

assert 220.0 < res_z0["Rempel O2a ILES (2 km grid)"][0] < 232.0
assert 0.006 < res_z0["Rempel O2a ILES (2 km grid)"][2] < 0.010
assert 0.060 < res_z0["Lorentz-MHD SSD (fiducial c_t=0.61)"][2] < 0.075
assert 0.0010 < res_z0["Lorentz-MHD SSD (fiducial c_t=0.61)"][3] < 0.0025
assert res_z0["Lorentz-MHD SSD (fiducial c_t=0.61)"][2] / res_z0["Rempel O2a ILES (2 km grid)"][2] > 7.5

# Upper photosphere z=400 km (anchored at O4a tau=0.01)
f_gu = np.geomspace(f_O4u.min(), 1e5, 400)
kh_gu = 2.0 * np.pi * f_gu * 1e-6
lru = np.log(Em_O4u / Ek_O4u)
idx_cru = int(np.where(lru > 0)[0][0])
t_cru = -lru[idx_cru - 1] / (lru[idx_cru] - lru[idx_cru - 1])
f_cru = float(np.exp((1.0 - t_cru) * np.log(f_O4u[idx_cru - 1]) + t_cru * np.log(f_O4u[idx_cru])))
EK_cru = float(np.exp(np.interp(np.log(f_cru), np.log(f_O4u), np.log(Ek_O4u))))
r4_ssd, _  = lorentz_2d_spectra(kh_gu, r4["eps"], eta4_100, 100e-4/np.sqrt(MU0*r4["rho"]), 6.25, c_tau=0.61)
r4_tube, _ = lorentz_2d_spectra(kh_gu, r4["eps"], eta4_500, 500e-4/np.sqrt(MU0*r4["rho"]), 0.0,  c_tau=0.61)
print(f"\n  z=400 km energy budget (anchored at O4a tau=0.01 crossover f={f_cru:.2f} Mm^-1, lam={1000/f_cru:.1f} km):")
for nm, rr in [("z=400 SSD (100G, lam_eff=1.15 km)", r4_ssd), ("z=400 Tube (500G, lam_eff=3.46 km)", r4_tube)]:
    em = np.where(f_gu <= f_cru, np.interp(f_gu, f_O4u, Em_O4u), EK_cru * (f_gu / f_cru)**(-5/3) * rr)
    Et = energy_cgs(f_gu, em)
    E10 = energy_cgs(f_gu[f_gu >= 100.0], em[f_gu >= 100.0])
    print(f"    {nm:36s}: Brms={np.sqrt(8*np.pi*Et):5.1f} G | F(<10km)={E10/Et:.4f}")

# =============================================================================
# SECTION 6: Eddy-Damped Passive Global-Flux Tangling Baseline (No-SSD Check)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: PASSIVE GLOBAL-FLUX TANGLING BASELINE (EDDY-DAMPED, NO SSD)")
print("=" * 78)
c_t = 0.61
for Rm_v in [1e2, 1e3, 1e4, 3.15e5]:
    xg = np.geomspace(Rm_v**(-0.75), 1e3, 4000)
    integ = (2.0 / 3.0) * C_K * (xg**(1.0 / 3.0)) / ((xg**2 + c_t * xg**(2.0 / 3.0)) * (xg**2 + 2.0 * c_t * xg**(2.0 / 3.0)))
    amp = float(np.trapezoid(integ, xg))
    print(f"  Rm = {Rm_v:8.2e}: <b^2>/B_0^2 = {amp:5.2f} (B_rms/B_0 = {np.sqrt(amp):.2f}) | B_0=3.5G -> {3.5*np.sqrt(amp):.1f} G, B_0=10G -> {10*np.sqrt(amp):.1f} G")
assert 10.0 < amp < 15.0  # O(ln Rm) passive tangling falls ~10-100x short of Hanle energy (100-160 G)

print("\n" + "=" * 78)
print(f"ALL PC-8977 VERIFICATION CHECKS PASSED! Elapsed: {time.time() - t_start:.2f} s")
print("=" * 78)
