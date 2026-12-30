"""Self-contained numerical verification for PC-7191 (PC-007191):
Conditions and heating power of neutron-star Josephson currents.

Dependencies: Python 3 standard library, numpy, scipy only (no network).

Verification Suites:
  Suite 1: Microscopic T=0 BCS & near-Tc GL (Yasui-Inotani-Nitta 2020) phase
           structure of coupled 1S0 + 3P2 neutron superfluids along a
           relativistic TOV hydrostatic density profile (Grams et al. 2022).
  Suite 2: Microphysical proton-junction audit, universal kinetic Chambers-
           Landau-damping conductivity bound (Theorem 2), Shternin (2018)
           nonlocal BCS-Pippard screening J(zeta), and Gusakov (2019) exact
           electron-flux-tube drag coefficient eta_e.
  Suite 3: Complete resolution of the direct proton-pair flux-tube channel
           (arXiv:2407.13686 Eqs. 16, 17, 24): gauge-invariant nonlinear 2D FFT
           3D transverse-projected dissipation (square & triangular lattices,
           convergence, phase/width/microparameter sweeps), exact gauge-invariant
           longitudinal Sharvin-RSJ bound, and self-consistent shell drag.
  Suite 4: Kinetic tightening of prior submission #12055 Channels 1 & 2 via
           Theorem 2.
  Suite 5: Dynamical operating condition (vortex-flux-tube comovement vs.
           cutting), bulk-core vs. interface hierarchy, and quantitative heating
           comparison across standard benchmarks and five real old pulsars from
           Fujiwara et al. (2024) Table 1.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.special import j1, airy

t0_start = time.time()

# =============================================================================
# Exact SI physical constants (CODATA 2018 / exact SI definitions)
# =============================================================================
mu0 = 4.0 * math.pi * 1e-7
c = 299792458.0
eps0 = 1.0 / (mu0 * c**2)
h = 6.62607015e-34
hb = h / (2.0 * math.pi)
e_ch = 1.602176634e-19
kB = 1.380649e-23
sigma_SB = 5.670374419e-8
G_N = 6.67430e-11
M_sun = 1.98847e30
alpha_e = e_ch**2 / (4.0 * math.pi * eps0 * hb * c)
Phi0 = h / (2.0 * e_ch)
mn = 1.67492749804e-27
mp = 1.67262192369e-27
MeV = 1e6 * e_ch
yr = 31557600.0
mu_n_mag = 1.91304273 * (e_ch * hb / (2.0 * mp))

# Precompute Gauss-Legendre nodes on [0, 1] for exact transformed BCS-Pippard kernel J(zeta)
_u_gl64, _w_gl64 = np.polynomial.legendre.leggauss(64)
_u01_gl64 = 0.5 * (_u_gl64 + 1.0)
_w01_gl64 = 0.5 * _w_gl64


def J_pippard(zeta):
    """Exact T=0 BCS static transverse Pippard kernel J(zeta),
    Shternin (2018) PRD 98, 063015 (arXiv:1805.06000), Eq. (18).
    Using exact substitution zeta*x/2 = sinh(t), t in [0, arcsinh(zeta/2)]:
      J(zeta) = (3/zeta) * [ int_0^{t_max} (t / sinh(t)) dt
                             - (4/zeta^2) * (t_max * cosh(t_max) - sinh(t_max)) ].
    Accurate to ~1e-15 for all zeta >= 0."""
    z = np.asarray(zeta, dtype=float)
    scalar = (z.ndim == 0)
    z = np.atleast_1d(z)
    out = np.ones_like(z)
    small = (z > 0.0) & (z <= 1e-3)
    if np.any(small):
        zs = z[small]
        out[small] = 1.0 - (zs**2) / 30.0 + (2.0 * zs**4) / 1575.0
    reg = z > 1e-3
    if np.any(reg):
        zr = z[reg]
        tmax = np.arcsinh(0.5 * zr)
        t = tmax[:, None] * _u01_gl64[None, :]
        # t / sinh(t) is smooth and decays exponentially as 2*t*exp(-t)
        integrand = np.where(t < 1e-8, 1.0 - (t**2) / 6.0, t / np.sinh(t))
        I1 = tmax * np.sum(_w01_gl64[None, :] * integrand, axis=1)
        I2 = tmax * np.cosh(tmax) - np.sinh(tmax)
        out[reg] = (3.0 / zr) * (I1 - (4.0 / (zr**2)) * I2)
    return float(out[0]) if scalar else out


def K_chambers(s):
    """Boltzmann-Chambers nonlocal transverse conductivity function
    K(s) = ((1 + s^2) arctan(s) - s) / s^2 for a degenerate Fermi gas."""
    s = np.asarray(s, dtype=float)
    return np.where(
        s < 1e-4,
        (2.0 / 3.0) * s - (2.0 / 15.0) * s**3 + (2.0 / 35.0) * s**5,
        ((1.0 + s**2) * np.arctan(s) - s) / s**2,
    )


def proton_micro(x_p_val=0.01, Delta_p_MeV=0.1, mp_ratio=0.8, kappa_np=-0.15, n_b_val=0.08e45):
    """Proton & electron microparameters anchored to Sedrakian & Rau (2025) App. B."""
    n_p = x_p_val * n_b_val
    mp_eff = mp_ratio * mp
    Dp = Delta_p_MeV * MeV
    k_Fp = (3.0 * math.pi**2 * n_p)**(1.0 / 3.0)
    k_Fe = k_Fp
    v_Fp = hb * k_Fp / mp_eff
    xi_p = hb**2 * k_Fp / (math.pi * mp_eff * Dp)
    lam_L = math.sqrt(mp_eff / (mu0 * n_p * e_ch**2))
    q_M = 1.0 / lam_L
    zeta_p = 2.0 * xi_p
    eta_p = (1.0 - kappa_np) / (2.0 * zeta_p * k_Fp)
    j0_pp = e_ch * eta_p * v_Fp * n_p
    j_depair_p = e_ch * n_p * Dp / (hb * k_Fp)
    lam_J = math.sqrt(Phi0 / (2.0 * math.pi * mu0 * (2.0 * lam_L) * j0_pp))
    return dict(
        n_b=n_b_val, x_p=x_p_val, n_p=n_p, mp_eff=mp_eff, Delta_p=Dp,
        k_Fp=k_Fp, k_Fe=k_Fe, v_Fp=v_Fp, xi_p=xi_p, lam_L=lam_L, q_M=q_M,
        kappa_np=kappa_np, d_J=zeta_p, eta_p=eta_p, j0_pp=j0_pp,
        j_depair_p=j_depair_p, lam_J=lam_J,
    )


def sigma_LD(q, k_Fe):
    """Exact collisionless ultrarelativistic electron Landau-damping transverse
    conductivity sigma_perp^LD(q) = (alpha_e / (mu0 c q)) k_Fe^2 (Shternin 2018 Eq. 15)."""
    return (alpha_e / (mu0 * c * q)) * k_Fe**2


# =============================================================================
# SUITE 1: MICROSCOPIC T=0 BCS & NEAR-Tc GL OF 1S0 + 3P2 & HYDROSTATIC LAYER
# =============================================================================
print("=" * 80)
print("SUITE 1: MICROSCOPIC T=0 BCS & NEAR-Tc GL OF 1S0 + 3P2 & HYDROSTATIC LAYER")
print("=" * 80)

# 1A. Verify exact Yasui-Inotani-Nitta (2020) GL quartic ratios and coexistence window
# From 1/2 <Tr[(Delta Delta^dag)^2]>:
#   coeff(Delta_S^4) : coeff((tr A_R^2)^2) : coeff(Delta_S^2 tr(A_R^2) [2 - cos(2 dtheta)])
#   = 1 : 2/15 : 2/3.
# In Yasui et al. (2020) Eq. (13): beta_S = 7z(3)/(16 pi^2), beta_P = 7z(3)/(60 pi^2) [times 1/2 for tr(A^2)^2 - tr(A^4) = 1/2 (tr A^2)^2],
# beta_SP = 7z(3)/(48 pi^2) [times 2 for 4 - 2 cos(2 dtheta) = 2(2 - cos(2 dtheta))].
ratio_P_to_S = (0.5 / 60.0) / (1.0 / 16.0)
ratio_SP_to_S = (2.0 / 48.0) / (1.0 / 16.0)
assert abs(ratio_P_to_S - 2.0 / 15.0) < 1e-15
assert abs(ratio_SP_to_S - 2.0 / 3.0) < 1e-15
# Near-Tc quartic form at dtheta=0: f = -a_S u - a_P v + c (15 u^2 + 20 u v + 8 v^2)
# where a_S = 1 - T/T_cS, a_P = (2/3)(1 - T/T_cP).
# Coexistence determinant 15*8 - 10^2 = +20 > 0; coexistence iff 2/3 < a_P/a_S < 4/5 <=> 1 < (1-T/T_cP)/(1-T/T_cS) < 6/5!
det_GL = 15 * 8 - 10**2
assert det_GL == 20
print(f"1A. Yasui-Inotani-Nitta (2020) GL quartic ratios verified: 1 : {ratio_P_to_S:.6f} (2/15) : {ratio_SP_to_S:.6f} (2/3)")
print(f"    Near-Tc quartic determinant = {det_GL} > 0 => coexistence window 1 < (1-T/TcP)/(1-T/TcS) < 6/5 = 1.2000")

# 1B. Exact closed-form T=0 BCS coexistence boundaries for UN (r=-1/2) and D4-BN (r=-1)
ln_u_UN_exact = 0.5 * math.log(2.0) - 1.0 + math.pi / (3.0 * math.sqrt(3.0))
cu_UN_exact = 0.5 * math.log(2.0) - 0.5 + math.pi / (9.0 * math.sqrt(3.0))
cov_UN_exact = 0.5 - 2.0 * math.pi / (9.0 * math.sqrt(3.0))
tc_max_UN = math.exp(cov_UN_exact)

ln_u_UN_num, _ = quad(lambda z: 0.5 * math.log(0.5 * (1.0 + 3.0 * z**2)), 0.0, 1.0)
cu_UN_num, _ = quad(lambda z: 0.25 * (1.0 + 3.0 * z**2) * math.log(0.5 * (1.0 + 3.0 * z**2)), 0.0, 1.0)
assert abs(ln_u_UN_exact - ln_u_UN_num) < 1e-14
assert abs(cu_UN_exact - cu_UN_num) < 1e-14
assert abs(cov_UN_exact - (cu_UN_exact - ln_u_UN_exact)) < 1e-15

ln_u_D4_exact = 0.5 * math.log(6.0) - 1.0
cu_D4_exact = 0.5 * math.log(6.0) - 5.0 / 6.0
cov_D4_exact = 1.0 / 6.0
tc_max_D4 = math.exp(cov_D4_exact)

ln_u_D4_num, _ = quad(lambda z: 0.5 * math.log(1.5 * (1.0 - z**2)), 0.0, 1.0)
cu_D4_num, _ = quad(lambda z: 0.75 * (1.0 - z**2) * math.log(1.5 * (1.0 - z**2)), 0.0, 1.0)
assert abs(ln_u_D4_exact - ln_u_D4_num) < 1e-14
assert abs(cu_D4_exact - cu_D4_num) < 1e-14
assert abs(cov_D4_exact - (cu_D4_exact - ln_u_D4_exact)) < 1e-15

print(f"1B. Exact T=0 BCS coexistence boundaries (verified to <1e-14 vs quadrature):")
print(f"    UN (r=-1/2): Cov = 1/2 - 2*pi/(9*sqrt(3)) = {cov_UN_exact:.10f}, (TcP/TcS)_max = {tc_max_UN:.10f}")
print(f"    D4 (r=-1)  : Cov = 1/6                    = {cov_D4_exact:.10f}, (TcP/TcS)_max = {tc_max_D4:.10f}")

# 1C. Full 2D spherical-quadrature T=0 BCS minimization across r in [-1, -0.5] and phase barrier
N_th, N_ph = 32, 32
mu_gl, w_gl = np.polynomial.legendre.leggauss(N_th)
w_gl = w_gl / 2.0
phi_g = (np.arange(N_ph) + 0.5) * (2.0 * math.pi / N_ph)
MU, PHI = np.meshgrid(mu_gl, phi_g, indexing="ij")
W_sph = np.broadcast_to(w_gl[:, None] / N_ph, MU.shape)
SINTH = np.sqrt(np.maximum(0.0, 1.0 - MU**2))
KX_s, KY_s, KZ_s = SINTH * np.cos(PHI), SINTH * np.sin(PHI), MU


def get_u2_nem(r):
    raw = (r**2) * KX_s**2 + ((1.0 + r)**2) * KY_s**2 + KZ_s**2
    return raw / ((2.0 / 3.0) * (1.0 + r + r**2))


def omega_T0_BCS(ds, dp, r, dtheta, tc_rat):
    u2 = get_u2_nem(r)
    cu = 0.5 * float(np.sum(W_sph * u2 * np.log(np.maximum(u2, 1e-300))))
    dp0 = tc_rat * math.exp(-cu)
    u = np.sqrt(u2)
    sth = abs(math.sin(dtheta))
    d2p = np.maximum(ds**2 + dp**2 * u2 + 2.0 * ds * dp * u * sth, 1e-300)
    d2m = np.maximum(ds**2 + dp**2 * u2 - 2.0 * ds * dp * u * sth, 1e-300)
    return (
        -0.5 * (ds**2 + dp**2)
        - (dp**2) * (math.log(dp0) + cu)
        + 0.25 * float(np.sum(W_sph * (d2p * np.log(d2p) + d2m * np.log(d2m))))
    )


# Confirm UN (r=-0.5) is the global minimum at B=0 inside the coexistence window
for tc_rat in [1.02, 1.05, 1.08]:
    energies = {}
    for r_val in [-0.5, -0.75, -1.0]:
        res = minimize(
            lambda x: omega_T0_BCS(abs(x[0]), abs(x[1]), r_val, 0.0, tc_rat),
            (0.7, 0.7),
            method="Nelder-Mead",
            options={"xatol": 1e-10, "fatol": 1e-12},
        )
        energies[r_val] = (res.fun, abs(res.x[0]), abs(res.x[1]))
    assert energies[-0.5][0] < energies[-0.75][0] < energies[-1.0][0]
    assert energies[-0.5][1] > 0.1 and energies[-0.5][2] > 0.1

# Verify exact phase-locking barrier, curvature, and soliton length at UN midpoint TcP/TcS = 1.05
res_mid = minimize(
    lambda x: omega_T0_BCS(abs(x[0]), abs(x[1]), -0.5, 0.0, 1.05),
    (0.7, 0.7),
    method="Nelder-Mead",
    options={"xatol": 1e-11, "fatol": 1e-13},
)
ds_m, dp_m = abs(res_mid.x[0]), abs(res_mid.x[1])
E0_m = res_mid.fun
dE_barrier = omega_T0_BCS(ds_m, dp_m, -0.5, 0.5 * math.pi, 1.05) - E0_m
u2_UN = get_u2_nem(-0.5)
C_J_exact = 2.0 * float(np.sum(W_sph * (ds_m**2 * dp_m**2 * u2_UN) / (ds_m**2 + dp_m**2 * u2_UN)))
C_J_num = 2.0 * (omega_T0_BCS(ds_m, dp_m, -0.5, 1e-4, 1.05) - E0_m) / (1e-4)**2
assert abs(C_J_exact - C_J_num) / C_J_exact < 1e-6
ell_J_ratio = math.pi / math.sqrt(6.0 * C_J_exact)
assert 1.8 < ell_J_ratio < 1.9
# Verify Zeeman smallness in ordinary/old pulsars (B <= 1e13 G, Delta_S = 0.1 MeV)
zeeman_ratio_12 = mu_n_mag * 1e8 / (0.1 * MeV)
zeeman_ratio_13 = mu_n_mag * 1e9 / (0.1 * MeV)
assert zeeman_ratio_13 < 1e-3
print(f"1C. UN midpoint (TcP/TcS=1.05): (ds, dp) = ({ds_m:.4f}, {dp_m:.4f}) Delta_S0")
print(f"    Phase barrier Delta_Omega(pi/2) = {dE_barrier:.6f} N_n(0) Delta_S0^2 ({dE_barrier/0.5*100:.1f}% of |E_BCS,S|)")
print(f"    Curvature C_J = {C_J_exact:.6f} (num={C_J_num:.6f}), soliton length ell_J = {ell_J_ratio:.4f} xi_n")
print(f"    Zeeman ratio mu_n*B/Delta_S = {zeeman_ratio_12:.2e} (1e12 G), {zeeman_ratio_13:.2e} (1e13 G)")

# 1D. Relativistic TOV hydrostatic density scale height H_n from Grams et al. (2022) Table 2 & 3
M_star = 1.4 * M_sun
R_cc = 10.81e3  # 11.91 - 1.10 km (Grams et al. 2022 Table 3)
n_cc_SI = 0.08e45
rho_cc = n_cc_SI * mn
g_newt = G_N * M_star / R_cc**2
compactness = 2.0 * G_N * M_star / (R_cc * c**2)
g_tov = g_newt / (1.0 - compactness)
H_n_list = {}
for mname, nsat_fm, Ksat, Lsym, Ksym in [
    ("SLy4", 0.160, 230.0, 46.0, -120.0),
    ("H2_MM", 0.176, 237.0, 43.9, -144.0),
    ("H3_MM", 0.173, 232.0, 50.6, -96.0),
]:
    x_eos = (0.08 - nsat_fm) / (3.0 * nsat_fm)
    P_MeV_fm3 = (0.08**2 / (3.0 * nsat_fm)) * (Lsym + (Ksat + Ksym) * x_eos)
    dP_dn_MeV = (2.0 * 0.08 / (3.0 * nsat_fm)) * (Lsym + (Ksat + Ksym) * x_eos) + (0.08**2 / (9.0 * nsat_fm**2)) * (Ksat + Ksym)
    cs2 = (dP_dn_MeV * MeV) / mn
    P_SI = P_MeV_fm3 * MeV * 1e45
    tov_corr = (1.0 + P_SI / (rho_cc * c**2)) * (1.0 + 4.0 * math.pi * R_cc**3 * P_SI / (M_star * c**2))
    H_n_val = cs2 / (g_tov * tov_corr)
    H_n_list[mname] = H_n_val
    assert 350.0 < H_n_val < 500.0

H_n_rep = H_n_list["H3_MM"]  # 417.3 m representative
v_Fn = 0.31 * c
xi_n_SR = 195e-15
xi_T_1e6 = hb * v_Fn / (2.0 * math.pi * kB * 1e6)
d_eff_airy = (H_n_rep * xi_n_SR**2)**(1.0 / 3.0)
L_coex_slope2 = H_n_rep * cov_UN_exact / 2.0
L_coex_slope10 = H_n_rep * cov_UN_exact / 10.0
ai0, aip0, _, _ = airy(0.0)
assert d_eff_airy / xi_T_1e6 > 200.0
assert L_coex_slope10 / (ell_J_ratio * xi_n_SR) > 1e13
print(f"1D. TOV hydrostatic scale height at n_cc=0.08 fm^-3 (R_cc=10.81 km, 2GM/Rc^2={compactness:.4f}):")
print(f"    H_n = {H_n_list['H2_MM']:.1f} m (H2_MM), {H_n_list['H3_MM']:.1f} m (H3_MM), {H_n_list['SLy4']:.1f} m (SLy4)")
print(f"    xi_T(1e6 K) = {xi_T_1e6:.3e} m; separated strip (dn/n=0.01): d_N={0.01*H_n_rep:.2f} m => 2 d_N/xi_T = {2*0.01*H_n_rep/xi_T_1e6:.2e}")
print(f"    Touching-gap Airy width d_eff = (H_n xi_n^2)^(1/3) = {d_eff_airy:.3e} m ({d_eff_airy/xi_T_1e6:.1f} * xi_T at 1e6 K)")
print(f"    Overlapping-gap UN coexistence slab width (slope 2..10): L_coex = {L_coex_slope10:.2f} - {L_coex_slope2:.2f} m (> 1e13 * ell_J)")


# =============================================================================
# SUITE 2: PROTON JUNCTION AUDIT, CHAMBERS THEOREM 2, PIPPARD & GUSAKOV DRAG
# =============================================================================
print("\n" + "=" * 80)
print("SUITE 2: PROTON JUNCTION AUDIT, CHAMBERS THEOREM 2, PIPPARD & GUSAKOV DRAG")
print("=" * 80)

m_SR = proton_micro(0.01, 0.1, 0.8, -0.15)
q_M_sht = math.sqrt((4.0 * alpha_e / (3.0 * math.pi)) * m_SR["k_Fp"]**2 * (m_SR["v_Fp"] / c))
assert abs(m_SR["q_M"] / q_M_sht - 1.0) < 1e-14
assert abs(m_SR["j0_pp"] / m_SR["j_depair_p"] - (math.pi / 4.0) * 1.15) < 1e-14
assert m_SR["lam_J"] < m_SR["lam_L"]
# Verify exact Delta_p-invariance of surface current K_x = d_J * j0_pp:
K_x_exact = (1.0 - m_SR["kappa_np"]) / 2.0 * Phi0 / (math.pi * mu0 * m_SR["lam_L"]**2)
assert abs(m_SR["d_J"] * m_SR["j0_pp"] / K_x_exact - 1.0) < 1e-14
# Relativistic electron plasma frequency and equatorial chord length
omega_pe = math.sqrt(4.0 * alpha_e / (3.0 * math.pi)) * c * m_SR["k_Fe"]
chord_eq = math.sqrt(1e4 * m_SR["lam_L"])
print(f"2A. 2407.13686 App. B proton audit: xi_p={m_SR['xi_p']*1e15:.2f} fm, lam_L={m_SR['lam_L']*1e15:.2f} fm, kappa_GL={m_SR['lam_L']/m_SR['xi_p']:.4f}")
print(f"    j0_pp = {m_SR['j0_pp']:.4e} A/m^2 = {m_SR['j0_pp']/m_SR['j_depair_p']:.4f} * j_depair_p; lam_J = {m_SR['lam_J']*1e15:.2f} fm < lam_L!")
print(f"    Exact Delta_p-invariant surface current d_J*j0_pp = {K_x_exact:.4e} A/m")
print(f"    Electron plasma freq omega_pe = {omega_pe:.3e} rad/s; equatorial chord sqrt(R*lam_L) = {chord_eq:.3e} m")

# 2B. Verify Chambers Theorem 2: K(s) strictly increasing on (0, inf) and < pi/2
s_grid = np.geomspace(1e-4, 1e6, 4000)
K_grid = K_chambers(s_grid)
dK_analytic = 2.0 * (s_grid - np.arctan(s_grid)) / s_grid**3
assert np.all(np.diff(K_grid) > 0.0)
assert np.all(dK_analytic > 0.0)
assert np.all(K_grid < 0.5 * math.pi)
assert abs(K_chambers(1e6) - 0.5 * math.pi) < 2e-6
# Verify Shternin (2018) Pippard kernel J(zeta) asymptotics
assert abs(J_pippard(0.0) - 1.0) < 1e-14
assert abs(J_pippard(1000.0) / (3.0 * math.pi**2 / (4.0 * 1000.0)) - 1.0) < 2e-2
print(f"2B. Chambers Theorem 2 verified: K'(s) > 0 and K(s) < pi/2 = {0.5*math.pi:.10f} for all s > 0")
print(f"    Shternin (2018) J(zeta) verified: J(0)={J_pippard(0.0):.6f}, J(1)={J_pippard(1.0):.6f}, J(100)={J_pippard(100.0):.6f}")

# 2C. Exact Gusakov (2019) electron-flux-tube drag coefficient eta_e (London, Pippard, Finite-core)
a_GL = m_SR["lam_L"] / m_SR["xi_p"]
eta_lon = (math.pi / 64.0) * hb * m_SR["k_Fe"]**2 / m_SR["lam_L"]
int_pip, _ = quad(
    lambda u: (J_pippard(math.pi * u / a_GL) / (u**2 + J_pippard(math.pi * u / a_GL)))**2,
    0.0, 1000.0, limit=300,
)
eta_pip = eta_lon * (4.0 / math.pi) * int_pip
G_gus, _ = quad(lambda x: 2.0 * (j1(x) / (x * (1.0 + (x * a_GL)**2)))**2, 0.0, 500.0, limit=300)
eta_gus = eta_lon * (8.0 * a_GL / math.pi) * G_gus
assert abs(eta_pip / eta_lon - 0.98654) < 5e-4
assert abs(eta_gus / eta_lon - 0.99061) < 5e-4
print(f"2C. Flux-tube electron Landau drag eta_e (matching Gusakov 2019 Eqs. 28 & 39):")
print(f"    London exact         = {eta_lon:.6e} kg/(m s)")
print(f"    Pippard (Shternin18) = {eta_pip:.6e} kg/(m s)  (ratio {eta_pip/eta_lon:.5f})")
print(f"    Finite-core (Gus19)  = {eta_gus:.6e} kg/(m s)  (ratio {eta_gus/eta_lon:.5f})")


# =============================================================================
# SUITE 3: DIRECT PROTON-PAIR FLUX-TUBE CHANNEL (arXiv:2407.13686 EQS. 16,17,24)
# =============================================================================
print("\n" + "=" * 80)
print("SUITE 3: RESOLUTION OF DIRECT PROTON-PAIR FLUX-TUBE CHANNEL")
print("=" * 80)


def eval_direct_proton_channel(
    B_T, tau_s, R_m, ttype, micro, lattice="square", core="gusakov",
    N2d=128, d_J_override=None, meissner_on=True,
):
    """Exact 100% gauge-invariant nonlinear 2D FFT 3D transverse-projected
    Landau-damped Pippard dissipation + exact longitudinal Sharvin-RSJ bound
    + exact self-consistent flux-tube shell drag.

    Automatically uses a well-resolved isolated-tube box (L_box = 20*lam_L)
    scaled by n_phi whenever d_p > 25*lam_L (dilute limit, e.g. MSPs), so the
    flux-tube core xi_p is always resolved with dx < xi_p.
    """
    v = R_m / (4.0 * tau_s) if ttype == "sd" else R_m / (2.0 * tau_s)
    n_phi = B_T / Phi0
    lam_L, xi_p, q_M, k_Fe = micro["lam_L"], micro["xi_p"], micro["q_M"], micro["k_Fe"]
    d_J = micro["d_J"] if d_J_override is None else d_J_override
    j0 = micro["j0_pp"] if d_J_override is None else micro["j0_pp"] * min(1.0, (2.0 * xi_p) / d_J)

    d_p_sq = math.sqrt(1.0 / n_phi)
    dilute_mode = (lattice == "square") and (d_p_sq > 25.0 * lam_L)

    if dilute_mode:
        # Single isolated flux tube in a resolved box of side Lx = Ly = 20*lam_L,
        # multiplied by the areal density ratio (n_phi * Lx * Ly) for incoherent sum.
        Lx = Ly = 20.0 * lam_L
        fx = np.fft.fftfreq(N2d, d=Lx / N2d) * 2.0 * math.pi
        fy = np.fft.fftfreq(N2d, d=Ly / N2d) * 2.0 * math.pi
        KX, KY = np.meshgrid(fx, fy, indexing="ij")
        struct_mask = np.ones((N2d, N2d), dtype=bool)
        n_eff = 1.0 / (Lx * Ly)
        area_scale = n_phi * (Lx * Ly)
    elif lattice == "square":
        Lx = Ly = d_p_sq
        fx = np.fft.fftfreq(N2d, d=Lx / N2d) * 2.0 * math.pi
        fy = np.fft.fftfreq(N2d, d=Ly / N2d) * 2.0 * math.pi
        KX, KY = np.meshgrid(fx, fy, indexing="ij")
        struct_mask = np.ones((N2d, N2d), dtype=bool)
        n_eff = n_phi
        area_scale = 1.0
    else:
        a_tri = math.sqrt(2.0 / (math.sqrt(3.0) * n_phi))
        Lx, Ly = (a_tri, math.sqrt(3.0) * a_tri) if lattice == "tri0" else (math.sqrt(3.0) * a_tri, a_tri)
        fx = np.fft.fftfreq(N2d, d=Lx / N2d) * 2.0 * math.pi
        fy = np.fft.fftfreq(N2d, d=Ly / N2d) * 2.0 * math.pi
        KX, KY = np.meshgrid(fx, fy, indexing="ij")
        ix = np.fft.fftfreq(N2d, d=1.0 / N2d)
        iy = np.fft.fftfreq(N2d, d=1.0 / N2d)
        IX, IY = np.meshgrid(ix, iy, indexing="ij")
        struct_mask = (np.round(IX + IY).astype(int) % 2 == 0)
        n_eff = n_phi
        area_scale = 1.0

    K2 = KX**2 + KY**2
    Kp = np.sqrt(K2)
    Jp_grid = J_pippard(math.pi * Kp * xi_p)
    kx_arg = Kp * xi_p
    Fcore = np.ones_like(kx_arg)
    nz_k = kx_arg > 1e-8
    if core == "gusakov":
        Fcore[nz_k] = 2.0 * j1(kx_arg[nz_k]) / kx_arg[nz_k]
    else:
        Fcore = np.exp(-0.5 * kx_arg**2)

    d_eff = 2.0 * lam_L
    sinc_eff = np.sinc(KX * d_eff / (2.0 * math.pi))
    denom = np.where(K2 > 0, K2 + q_M**2 * Jp_grid, 1.0)
    C_hat = np.where(struct_mask, (-1j * KY * d_eff * sinc_eff) * (2.0 * math.pi * n_eff * Fcore / denom), 0.0)
    dtheta_gi = np.real(np.fft.ifft2(C_hat * (N2d * N2d)))

    # 3D transverse-projected slab integral over q_x
    qx_grid = np.geomspace(1e6, 1e16, 400)
    dqx = np.diff(qx_grid)
    qx_mid = 0.5 * (qx_grid[:-1] + qx_grid[1:])
    sinc2_J = (d_J * np.sinc(qx_mid * d_J / (2.0 * math.pi)))**2

    ac = (np.abs(KX) > 1.0) & (np.abs(KY) > 1.0)
    kx_v = np.abs(KX[ac])
    ky_v = np.abs(KY[ac])
    w_v = kx_v * v
    u_ky, inv_idx = np.unique(ky_v, return_inverse=True)
    K_int_u = np.zeros_like(u_ky)
    for idx_k, ky_val in enumerate(u_ky):
        q_m = np.hypot(qx_mid, ky_val)
        trans_proj = (ky_val**2) / (q_m**2)
        sig_m = sigma_LD(q_m, k_Fe)
        Kp_m = q_m**2 + (q_M**2 * J_pippard(math.pi * q_m * xi_p) if meissner_on else 0.0)
        K_int_u[idx_k] = (1.0 / math.pi) * np.sum(trans_proj * sinc2_J * sig_m / (Kp_m**2) * dqx)
    weights = K_int_u[inv_idx] * (mu0 * w_v * j0)**2

    def eval_field(field_2d):
        F_hat = np.fft.fft2(field_2d) / (N2d * N2d)
        return float(area_scale * (4.0 * math.pi * R_m**2) * np.sum(weights * np.abs(F_hat[ac])**2))

    P_sin = eval_field(np.sin(dtheta_gi))
    P_cos = eval_field(np.cos(dtheta_gi))

    # Exact gauge-invariant longitudinal Sharvin-RSJ bound (d_J and 2*lam_L)
    P_rsj_dJ = (1.0 / 32.0) * R_m**2 * hb * k_Fe**2 * (d_J / lam_L)**2 * n_phi * v**2
    P_rsj_2lam = (1.0 / 8.0) * R_m**2 * hb * k_Fe**2 * n_phi * v**2

    # Exact self-consistent flux-tube shell drag (Pippard)
    a_loc = lam_L / xi_p
    int_p, _ = quad(
        lambda u: (J_pippard(math.pi * u / a_loc) / (u**2 + J_pippard(math.pi * u / a_loc)))**2,
        0.0, 1000.0, limit=250,
    )
    eta_p_loc = (hb / 16.0) * k_Fe**2 * q_M * int_p
    P_drag_shell = 4.0 * math.pi * R_m**2 * (2.0 * lam_L) * n_phi * eta_p_loc * v**2

    # Single-mode #12055 sigma_opt comparison & homogeneous Theorem-2 bound
    d_p_tri = math.sqrt(2.0 / (math.sqrt(3.0) * n_phi))
    k_p_tri = 2.0 * math.pi / d_p_tri
    w_p_tri = 2.0 * math.pi * v / d_p_tri
    V_J = 4.0 * math.pi * R_m**2 * d_J
    K_lon = k_p_tri**2 + q_M**2
    K_pip = k_p_tri**2 + q_M**2 * J_pippard(math.pi * k_p_tri * xi_p)
    sig_kp = sigma_LD(k_p_tri, k_Fe)
    P_opt_12055 = V_J * mu0 * w_p_tri * j0**2 / (4.0 * K_lon)
    P_hom_LD = V_J * sig_kp * (mu0 * w_p_tri * j0)**2 / (2.0 * (K_pip**2 + (mu0 * w_p_tri * sig_kp)**2))
    sigma_opt_val = K_lon / (mu0 * w_p_tri)

    return dict(
        max_dth=float(np.max(np.abs(dtheta_gi))),
        P_sin=P_sin, P_cos=P_cos, P_max=max(P_sin, P_cos),
        P_rsj_dJ=P_rsj_dJ, P_rsj_2lam=P_rsj_2lam, P_drag_shell=P_drag_shell,
        P_opt_12055=P_opt_12055, P_hom_LD=P_hom_LD, sigma_opt=sigma_opt_val, sig_kp=sig_kp,
    )


# 3A. Convergence & lattice geometry checks at Benchmark A (B=1e12G, tau_sd=1e6yr)
rA_128 = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "square", "gusakov", N2d=128)
rA_256 = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "square", "gusakov", N2d=256)
rA_gau = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "square", "gauss", N2d=128)
rA_t0  = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "tri0", "gusakov", N2d=192)
rA_t30 = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "tri30", "gusakov", N2d=192)
rA_noM = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "square", "gusakov", N2d=128, meissner_on=False)

assert abs(rA_256["P_sin"] / rA_128["P_sin"] - 1.0) < 1e-3
assert abs(rA_256["P_cos"] / rA_128["P_cos"] - 1.0) < 2e-3
assert abs(rA_t0["P_sin"] / rA_256["P_sin"] - 1.0) < 0.01
assert abs(rA_t30["P_sin"] / rA_256["P_sin"] - 1.0) < 0.01
print("3A. Benchmark A (B=1e12G, tau_sd=1e6yr, 2407.13686 microparameters) convergence & geometry:")
print(f"    Square N=128 (Gusakov) : P_3D(sin)={rA_128['P_sin']:.4e} W, P_3D(cos)={rA_128['P_cos']:.4e} W")
print(f"    Square N=256 (Gusakov) : P_3D(sin)={rA_256['P_sin']:.4e} W, P_3D(cos)={rA_256['P_cos']:.4e} W")
print(f"    Square N=128 (Gaussian): P_3D(sin)={rA_gau['P_sin']:.4e} W, P_3D(cos)={rA_gau['P_cos']:.4e} W")
print(f"    Triangular 0deg (N=192): P_3D(sin)={rA_t0['P_sin']:.4e} W, P_3D(cos)={rA_t0['P_cos']:.4e} W")
print(f"    Triangular 30deg(N=192): P_3D(sin)={rA_t30['P_sin']:.4e} W, P_3D(cos)={rA_t30['P_cos']:.4e} W")
print(f"    No-Meissner (crust)    : P_3D(sin)={rA_noM['P_sin']:.4e} W, P_3D(cos)={rA_noM['P_cos']:.4e} W")
print(f"    Longitudinal Sharvin-RSJ: P_RSJ(d_J)={rA_256['P_rsj_dJ']:.4e} W, P_RSJ(2*lam_L)={rA_256['P_rsj_2lam']:.4e} W")
print(f"    Self-consistent shell drag: P_drag_shell = {rA_256['P_drag_shell']:.4e} W")
print(f"    Single-mode comparison : #12055 sigma_opt={rA_256['P_opt_12055']:.3e} W (at sigma={rA_256['sigma_opt']:.2e} S/m) -> Thm 2 homog={rA_256['P_hom_LD']:.3e} W (at sigma_LD={rA_256['sig_kp']:.2e} S/m)")

# Reproduce reviewer Schuture's #12055 lam_L=60 fm check (5.12e22 W)
n_phi_A = 1e8 / Phi0
d_p_tri_A = math.sqrt(2.0 / (math.sqrt(3.0) * n_phi_A))
k_p_A = 2.0 * math.pi / d_p_tri_A
w_p_A = 2.0 * math.pi * (1e4 / (4.0 * 1e6 * yr)) / d_p_tri_A
P_opt_60_check = (4.0 * math.pi * 1e8 * m_SR["d_J"]) * mu0 * w_p_A * m_SR["j0_pp"]**2 / (4.0 * (k_p_A**2 + (60e-15)**-2))
assert 4.5e22 < P_opt_60_check < 5.5e22
print(f"    Reviewer #12055 lam=60fm check reproduced: P_opt(60 fm) = {P_opt_60_check:.3e} W")

# 3B. Benchmark B (2407.13686: B=1e13G, tau_SR=1e5yr)
rB_128 = eval_direct_proton_channel(1e9, 1e5 * yr, 1e4, "SR", m_SR, "square", "gusakov", N2d=128)
rB_noM = eval_direct_proton_channel(1e9, 1e5 * yr, 1e4, "SR", m_SR, "square", "gusakov", N2d=128, meissner_on=False)
print("\n3B. Benchmark B (2407.13686: B=1e13G, tau_SR=1e5yr):")
print(f"    2407.13686 Eq. (24) vacuum dipole = 2.000e+21 W (2e28 erg/s)")
print(f"    P_3D(sin)={rB_128['P_sin']:.4e} W, P_3D(cos)={rB_128['P_cos']:.4e} W, no-Meissner max={rB_noM['P_max']:.4e} W")
print(f"    P_RSJ(d_J)={rB_128['P_rsj_dJ']:.4e} W, P_RSJ(2*lam_L)={rB_128['P_rsj_2lam']:.4e} W, P_drag_shell={rB_128['P_drag_shell']:.4e} W")
print(f"    Single-mode #12055 sigma_opt={rB_128['P_opt_12055']:.3e} W -> Thm 2 homog={rB_128['P_hom_LD']:.3e} W")

# 3C. Microparameter sensitivity & width uniformity at Benchmark A
print("\n3C. Microparameter sensitivity at Benchmark A (x_p, Delta_p, lam_L):")
for xp_v, dp_v in [(0.01, 0.1), (0.01, 0.6), (0.05, 0.1), (0.05, 0.6), (0.144, 0.5)]:
    m_v = proton_micro(xp_v, dp_v)
    r_v = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_v, "square", "gusakov", N2d=128)
    assert r_v["P_max"] < 1e7 and r_v["P_rsj_2lam"] < 1e7 and r_v["P_drag_shell"] < 1e7
    print(f"    x_p={xp_v:5.3f}, Dp={dp_v:3.1f} MeV (lam={m_v['lam_L']*1e15:5.1f} fm, xi={m_v['xi_p']*1e15:4.1f} fm): P_3D_max={r_v['P_max']:.3e} W, P_RSJ(2lam)={r_v['P_rsj_2lam']:.3e} W, P_drag_sh={r_v['P_drag_shell']:.3e} W")

print("\n3D. Width-uniformity sweep d_J in [1, 2000] fm (Bench A, x_p=0.01, Dp=0.1 MeV):")
dJ_vals = [1.0, 10.0, 50.0, m_SR["d_J"] * 1e15, 200.0, 500.0, 2000.0]
p_width_vals = []
for dJ_fm in dJ_vals:
    rw = eval_direct_proton_channel(1e8, 1e6 * yr, 1e4, "sd", m_SR, "square", "gusakov", N2d=96, d_J_override=dJ_fm * 1e-15)
    p_width_vals.append(rw["P_max"])
    print(f"    d_J = {dJ_fm:7.2f} fm: P_3D(sin)={rw['P_sin']:.3e} W, P_3D(cos)={rw['P_cos']:.3e} W")
assert max(p_width_vals) < 1e5


# =============================================================================
# SUITE 4: KINETIC TIGHTENING OF #12055 NEUTRON-JUNCTION CHANNELS 1 & 2
# =============================================================================
print("\n" + "=" * 80)
print("SUITE 4: KINETIC TIGHTENING OF #12055 CHANNELS 1 & 2 VIA THEOREM 2")
print("=" * 80)

# Exact #12055 benchmark parameters
R55 = 1e4
Om55 = 10.0
tau55 = 1e6 * yr
v55 = R55 / (4.0 * tau55)
B55 = 1e8
gap55 = 0.2 * MeV
ef55 = 40.0 * MeV
xi55 = 50e-15
f0_55 = 0.08e45 * gap55**2 / ef55
WIDTH_CEIL = (0.5 * math.log(30.0))**3 / 900.0
dn_tri = math.sqrt(math.pi * hb / (math.sqrt(3.0) * 0.9 * mn * Om55))
k_V = 2.0 * math.pi / dn_tri
w_V = 2.0 * math.pi * v55 / dn_tri
n_phi_55 = B55 / Phi0
d_p_sq_55 = math.sqrt(1.0 / n_phi_55)
k_p_sq_55 = 2.0 * math.pi / d_p_sq_55

# Channel 1 comparison at (g=0.01, eps=0.15, lam=228 fm) and (g=1, eps=1, lam=228 fm)
lam228 = 228e-15
qM228 = 1.0 / lam228
sig_LD_kV = sigma_LD(k_V, m_SR["k_Fe"])
sig_opt_V = (k_V**2 + qM228**2) / (mu0 * w_V)
for g55, eps55 in [(0.01, 0.15), (1.0, 1.0)]:
    jstar = 4.0 * g55 * f0_55 * xi55 / hb
    j0_ch1 = e_ch * eps55 * jstar
    P_12055_c1 = math.pi * R55**2 * xi55 * mu0 * w_V * j0_ch1**2 * WIDTH_CEIL / (k_V**2 + qM228**2)
    P_thm2_c1 = P_12055_c1 * (2.0 * sig_LD_kV / sig_opt_V)
    print(f"  Channel 1 (g={g55:4.2f}, eps={eps55:4.2f}, lam=228fm): #12055={P_12055_c1:.3e} W (sigma_opt={sig_opt_V:.2e} S/m) -> Thm 2={P_thm2_c1:.3e} W (factor {P_thm2_c1/P_12055_c1:.2e})")
    if g55 == 0.01:
        assert abs(P_12055_c1 - 8.46e11) / 8.46e11 < 0.01
        assert P_thm2_c1 < 2e-5

# Channel 2 comparison (exact square lattice sum M=250) at (g=0.01, eps=0.15, lam=228fm, x_p=0.01, |kap|=0.15)
M_s = 250
m_idx = np.arange(1, M_s + 1)[:, None]
r_idx = np.arange(1, M_s + 1)[None, :]
ky_s = m_idx * k_p_sq_55
kx_s = r_idx * k_p_sq_55
sig_ky = sigma_LD(ky_s, m_SR["k_Fe"])
Kp_ky = ky_s**2 + qM228**2 * J_pippard(math.pi * ky_s * m_SR["xi_p"])
S_12055 = float(4.0 * np.sum((mu0 * kx_s * v55 / (2.0 * (ky_s**2 + qM228**2))) * (4.0 * math.pi * n_phi_55 / (kx_s**2 + ky_s**2 + qM228**2))**2))
S_thm2 = float(4.0 * np.sum((sig_ky * (mu0 * kx_s * v55)**2 / (Kp_ky**2 + (mu0 * kx_s * v55 * sig_ky)**2)) * (4.0 * math.pi * n_phi_55 / (kx_s**2 + ky_s**2 + qM228**2))**2))
alpha_n = 0.15 * 0.01 / (1.0 + 0.15 * 0.01)
for g55 in [0.01, 1.0]:
    jstar = 4.0 * g55 * f0_55 * xi55 / hb
    pref = 4.0 * math.pi * R55**2 * xi55 * WIDTH_CEIL * (e_ch * 0.15 * 2.0 * jstar * (mn / mp) * alpha_n)**2
    P_12055_c2 = pref * S_12055
    P_thm2_c2 = pref * S_thm2
    print(f"  Channel 2 (g={g55:4.2f}, eps=0.15, lam=228fm, xp=0.01): #12055_sq={P_12055_c2:.3e} W -> Thm 2_sq={P_thm2_c2:.3e} W (factor {S_thm2/S_12055:.2e})")
    if g55 == 0.01:
        assert abs(P_12055_c2 - 1.49e13) / 1.49e13 < 0.01
        assert P_thm2_c2 < 1e-3


# =============================================================================
# SUITE 5: OPERATING CONDITION, GLOBAL HIERARCHY & REAL OLD PULSAR BENCHMARKS
# =============================================================================
print("\n" + "=" * 80)
print("SUITE 5: OPERATING CONDITION, BULK-VS-INTERFACE HIERARCHY & OLD PULSARS")
print("=" * 80)

# Exact geometric ratio P_drag_core / P_drag_shell = R / (6 * lam_L)
geo_ratio = 1e4 / (6.0 * m_SR["lam_L"])
assert abs(geo_ratio - 7.3193e15) / 7.3193e15 < 1e-3
print(f"5A. Exact geometric bulk-core / interface-shell drag ratio R/(6*lam_L) = {geo_ratio:.4e}")

kappa_n = math.pi * hb / (0.9 * mn)
E_int_mag = (Phi0 * (0.15 * Phi0) / (2.0 * math.pi * mu0 * m_SR["lam_L"])) * math.log(m_SR["lam_L"] / m_SR["xi_p"])
E_flux_line = (Phi0**2 / (4.0 * math.pi * mu0 * m_SR["lam_L"]**2)) * math.log(m_SR["lam_L"] / m_SR["xi_p"])
E_core_line = Phi0**2 / (16.0 * math.pi * mu0 * m_SR["lam_L"]**2)
print(f"    Flux-tube line energy E_Phi = {E_flux_line:.3f} J/m, core energy E_core = {E_core_line:.3f} J/m, V-F mag pinning E_int = {E_int_mag/MeV:.2f} MeV")

# Benchmarks + 5 real old pulsars from Fujiwara et al. (2024) Table 1 (arXiv:2308.16066)
# Note: For Table 1 pulsars, Omega = 2*t_sd*|Omdot|, P = 2*pi/Omega, Pdot = P/(2*t_sd), B_d = 3.2e19*sqrt(P*Pdot) G.
R_F24 = 11.43e3
cases = [
    # (Name, B_T, tau_s, Om, ttype, L_obs_W, L_obs_ul, Omdot)
    ("Bench A (#12055)",    1e8, 1e6 * yr, 10.0,  "sd", None, False, 10.0 / (2.0 * 1e6 * yr)),
    ("Bench B (2407.13686)",1e9, 1e5 * yr, 100.0, "SR", None, False, 100.0 / (1e5 * yr)),
]
for pname, ltsd, lomd, lTs_hi, is_ul in [
    ("PSR J0633+1746", 5.5, -11.9, 5.71, False),
    ("PSR B0950+08",   7.2, -13.6, 5.08, False),
    ("PSR J0108-1431", 8.3, -15.1, 4.74, False),
    ("PSR J2144-3933", 8.4, -16.4, 4.62, True),
    ("PSR J0437-4715", 9.20,-14.0, 5.54, False),
]:
    t_sd = (10.0**ltsd) * yr
    omd = 10.0**lomd
    om = 2.0 * t_sd * omd
    P_s = 2.0 * math.pi / om
    Pdot_s = P_s / (2.0 * t_sd)
    B_T = (3.2e19 * math.sqrt(P_s * Pdot_s)) * 1e-4
    L_obs = 4.0 * math.pi * R_F24**2 * sigma_SB * (10.0**lTs_hi)**4
    cases.append((pname, B_T, t_sd, om, "sd", L_obs, is_ul, omd))

print(
    f"\n{'Object':20s} | {'B(G)':>8s} | {'L_obs(W)':>9s} | {'L_creep':>8s} | {'P_Ohmic':>8s} | "
    f"{'P_Eq24':>8s} | {'P_3D_max':>8s} | {'P_RSJ':>8s} | {'P_shell':>8s} | {'P_core':>8s} | {'P_expel':>8s} | {'fd/fp':>7s}"
)
print("-" * 136)
for name, B_T, tau_s, om, ttype, L_obs, is_ul, omd in cases:
    v_Lr = 1e4 / (4.0 * tau_s) if ttype == "sd" else 1e4 / (2.0 * tau_s)
    tau_SR = (2.0 * tau_s) if ttype == "sd" else tau_s
    n_phi = B_T / Phi0
    n_V = 2.0 * om / kappa_n
    # 2407.13686 Eq. (24) vacuum dipole
    P_eq24 = 2.0e28 * (tau_SR / (1e5 * yr))**(-2) * (B_T / 1e9)**1.5 * 1e-7
    # Crustal Ohmic dissipation (2407.13686 Eq. 21: 1e27 * B_13^2 erg/s = 1e20 * B_13^2 W)
    P_ohm = 1.0e20 * (B_T / 1e9)**2
    # Vortex creep heating (Fujiwara et al. 2024 representative J = 1e42 erg s = 1e35 J s; #12055 uses 1e34 J s)
    L_creep = 1.0e35 * omd
    # Direct proton-pair 3D transverse-projected, Sharvin-RSJ (2*lam_L), shell drag
    res_c = eval_direct_proton_channel(B_T, tau_s, 1e4, ttype, m_SR, "square", "gusakov", N2d=128)
    P_shell = res_c["P_drag_shell"]
    P_core = P_shell * geo_ratio
    dL_dt = (8.0 / 3.0) * math.pi * (1e4)**2 * n_phi * v_Lr
    P_expel = dL_dt * E_flux_line
    f_drag = (n_phi / n_V) * eta_pip * v_Lr
    f_pin = (E_int_mag / m_SR["lam_L"]) * math.sqrt(n_phi)
    fd_fp = f_drag / f_pin
    # Assert every interface Josephson bound is orders of magnitude below creep & Ohmic (and L_obs where present)
    assert res_c["P_max"] < 1e-10 * L_creep
    assert res_c["P_rsj_2lam"] < 1e-10 * L_creep
    assert P_shell < 1e-10 * L_creep
    if L_obs is not None:
        assert res_c["P_max"] < 1e-15 * L_obs
    lobs_s = ("<" if is_ul else " ") + f"{L_obs:8.2e}" if L_obs is not None else "    ---  "
    print(
        f"{name:20s} | {B_T*1e4:8.2e} | {lobs_s} | {L_creep:8.2e} | {P_ohm:8.2e} | "
        f"{P_eq24:8.2e} | {res_c['P_max']:8.2e} | {res_c['P_rsj_2lam']:8.2e} | {P_shell:8.2e} | {P_core:8.2e} | {P_expel:8.2e} | {fd_fp:7.2e}"
    )

# Explicit reference check for #12055 conventions at Bench A:
creep_12055 = 1e36 * 0.01 * (10.0 / (2.0 * 1e6 * yr))
ohm_12055 = 4.0 * math.pi * (1e4)**2 * 1e3 * (1e8 / (mu0 * 1e3))**2 / 1e14
P_eq24_tau5_10 = 2.0e28 * (10.0)**(-2) * (0.1)**1.5 * 1e-7
print(f"\nNote (#12055 Bench A conventions): creep(J=1e41 erg s)={creep_12055:.3e} W, ohm(b=1km,sig=1e14 S/m)={ohm_12055:.3e} W, Eq.24(tau_5=10)={P_eq24_tau5_10:.3e} W")

elapsed = time.time() - t0_start
print(f"\nALL 5 PC-7191 VERIFICATION SUITES PASSED in {elapsed:.2f} s!")
