#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002326 (PC-2326), Revision 1:
Quantum-mechanical validity of the quasiclassical statistical photoexcitation model
and excited-state decay pathways of ultracold NaK + NaK collision complexes.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, special

T_START = time.perf_counter()

# =============================================================================
# Physical Constants (CODATA 2018 / SI & Atomic Units)
# =============================================================================
HBAR = 1.054571817e-34       # J s
H_PLANCK = 6.62607015e-34    # J s
C_LIGHT = 2.99792458e8       # m / s
C_CM = 2.99792458e10         # cm / s
EPS0 = 8.8541878128e-12      # F / m
KB = 1.380649e-23            # J / K
E_CHARGE = 1.602176634e-19   # C
A0 = 5.29177210903e-11       # m
EA0 = E_CHARGE * A0          # C m
AMU = 1.66053906660e-27      # kg
AMU_TO_ME = 1822.888486209
BOHR_TO_ANG = 0.529177210903
ANG_TO_BOHR = 1.0 / BOHR_TO_ANG
HARTREE_J = 4.3597447222071e-18
HARTREE_TO_CM1 = 219474.6313632
CM1_TO_HARTREE = 1.0 / HARTREE_TO_CM1
CM1_TO_J = H_PLANCK * C_CM
KB_CM1_PER_K = KB / CM1_TO_J
HARTREE_TO_UK = HARTREE_TO_CM1 / KB_CM1_PER_K * 1e6
H_AU_TO_US = (HBAR / HARTREE_J) * 1e6  # 2.4188843e-11 us per a.u. time
UK_TO_HZ = KB * 1e-6 / H_PLANCK        # 20836.619 Hz / uK


# =============================================================================
# Shared Mathematical Helpers
# =============================================================================
def wigner_3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol via Racah formula for integer angular momenta."""
    if m1 + m2 + m3 != 0:
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    t_min = max(0, j2 - j3 - m1, j1 - j3 + m2)
    t_max = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    if t_min > t_max:
        return 0.0
    tri = (
        math.factorial(j1 + j2 - j3)
        * math.factorial(j1 - j2 + j3)
        * math.factorial(-j1 + j2 + j3)
        / math.factorial(j1 + j2 + j3 + 1)
    )
    fac = (
        math.factorial(j1 + m1)
        * math.factorial(j1 - m1)
        * math.factorial(j2 + m2)
        * math.factorial(j2 - m2)
        * math.factorial(j3 + m3)
        * math.factorial(j3 - m3)
    )
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (
            math.factorial(t)
            * math.factorial(j3 - j2 + t + m1)
            * math.factorial(j3 - j1 + t - m2)
            * math.factorial(j1 + j2 - j3 - t)
            * math.factorial(j1 - t - m1)
            * math.factorial(j2 - t + m2)
        )
        s += ((-1) ** t) / denom
    sign = (-1) ** (j1 - j2 - m3)
    return sign * math.sqrt(tri * fac) * s


def cg_sq(j1, m1, j2, m2, J, M):
    if m1 + m2 != M:
        return 0.0
    return (2 * J + 1) * (wigner_3j(j1, j2, J, m1, m2, -M) ** 2)


def b2_goe(t):
    """Exact Dyson two-level cluster form factor b_2(t) for the GOE (Mehta, Eq. 7.2.46)."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    m1 = (t > 0.0) & (t <= 1.0)
    m2 = t > 1.0
    out[t == 0.0] = 1.0
    out[m1] = 1.0 - 2.0 * t[m1] + t[m1] * np.log(1.0 + 2.0 * t[m1])
    out[m2] = -1.0 + t[m2] * np.log((2.0 * t[m2] + 1.0) / (2.0 * t[m2] - 1.0))
    return out


def var_goe_exact(eta, w_mom2=3.0):
    """Exact relative variance Var(k_I^QM / k_I^QC) for GOE levels and transition-strength moment w_mom2."""
    v1, _ = integrate.quad(
        lambda t: np.exp(-2.0 * np.pi * eta * t) * b2_goe(t),
        0.0,
        1.0,
        epsabs=1e-12,
        epsrel=1e-10,
    )
    v2, _ = integrate.quad(
        lambda t: np.exp(-2.0 * np.pi * eta * t) * b2_goe(t),
        1.0,
        np.inf,
        epsabs=1e-12,
        epsrel=1e-10,
    )
    return w_mom2 / (np.pi * eta) - 2.0 * (v1 + v2)


def unfold_semicircle(evals, N):
    u = np.clip(evals / (2.0 * np.sqrt(N)), -1.0, 1.0)
    return (N / np.pi) * (u * np.sqrt(1.0 - u**2) + np.arcsin(u))


def colbert_miller_dvr(x_min, x_max, N, mass):
    """Exact Colbert-Miller particle-in-a-box sinc-DVR kinetic energy matrix (a.u.)."""
    L = x_max - x_min
    dx = L / (N + 1)
    x = x_min + dx * np.arange(1, N + 1)
    idx = np.arange(N)
    diff = idx[:, None] - idx[None, :]
    T = np.zeros((N, N))
    np.fill_diagonal(T, np.pi**2 / 3.0)
    off = diff != 0
    T[off] = 2.0 * ((-1.0) ** diff[off]) / (diff[off] ** 2)
    T *= 1.0 / (2.0 * mass * dx**2)
    return x, dx, T


def mean_spacing_ratio(evals):
    s = np.diff(evals)
    s = s[s > 1e-10]
    r = np.minimum(s[:-1], s[1:]) / np.maximum(s[:-1], s[1:])
    return float(np.mean(r))


def einstein_A_s(lambda_nm, mu2_ea0sq):
    """Einstein A coefficient (s^-1) = omega^3 / (3 pi eps0 hbar c^3) * mu^2."""
    omega = 2.0 * np.pi * C_LIGHT / (lambda_nm * 1e-9)
    return (omega**3 / (3.0 * np.pi * EPS0 * HBAR * C_LIGHT**3)) * (mu2_ea0sq * EA0**2)


def eigvalsh_3x3_fast(A):
    """Exact closed-form ascending eigenvalues of a 3x3 real symmetric matrix."""
    a00, a11, a22 = A[0, 0], A[1, 1], A[2, 2]
    a01, a02, a12 = A[0, 1], A[0, 2], A[1, 2]
    p1 = a01 * a01 + a02 * a02 + a12 * a12
    if p1 < 1e-30:
        return tuple(sorted((a00, a11, a22)))
    q = (a00 + a11 + a22) / 3.0
    b00, b11, b22 = a00 - q, a11 - q, a22 - q
    p2 = b00 * b00 + b11 * b11 + b22 * b22 + 2.0 * p1
    p = math.sqrt(p2 / 6.0)
    inv_p = 1.0 / p
    c00, c11, c22 = b00 * inv_p, b11 * inv_p, b22 * inv_p
    c01, c02, c12 = a01 * inv_p, a02 * inv_p, a12 * inv_p
    detB = (
        c00 * (c11 * c22 - c12 * c12)
        - c01 * (c01 * c22 - c12 * c02)
        + c02 * (c01 * c12 - c11 * c02)
    )
    r = max(-1.0, min(1.0, 0.5 * detB))
    phi = math.acos(r) / 3.0
    e2 = q + 2.0 * p * math.cos(phi)
    e0 = q + 2.0 * p * math.cos(phi + (2.0 * math.pi / 3.0))
    e1 = 3.0 * q - e0 - e2
    return (e0, e1, e2)


# =============================================================================
# SECTION 1: Selection Rules, Exact GOE+PT Variance, Levy-1/2 Median,
#            Fluctuating Widths, and SOC Sum-Rule Invariance
# =============================================================================
print("=" * 80)
print("SECTION 1: SELECTION RULES & EXACT RMT LINEWIDTH/DOS THEORY")
print("=" * 80)

# 1A. Wigner-Eckart / Clebsch-Gordan partitioning & 3D detailed-balance identity
print("\n[1A] Entrance-state & polarization partitioning (rho_{J_f, M_f} = (2*J_f+1) * rho_{e,0}):")
for J_i, label in [(0, "J_i=0 (bosonic 23Na39K or unpolarized s-wave)"),
                   (1, "J_i=1 (spin-polarized fermionic 23Na40K p-wave)")]:
    print(f"  {label}:")
    for M_i in ([0] if J_i == 0 else [0, 1]):
        for q in (-1, 0, 1):
            M_f = M_i + q
            J_list = list(range(abs(J_i - 1), J_i + 2))
            ps = [cg_sq(J_i, M_i, 1, q, Jf, M_f) for Jf in J_list]
            assert abs(sum(ps) - 1.0) < 1e-12
            rho_acc = sum((2 * Jf + 1) for Jf, p in zip(J_list, ps) if p > 1e-12)
            rho_eff = 1.0 / sum((p**2) / (2 * Jf + 1) for Jf, p in zip(J_list, ps) if p > 1e-12)
            ret_wt = sum(p / (2 * Jf + 1) for Jf, p in zip(J_list, ps))
            p_str = ", ".join(f"J_f={Jf}:{p:.3f}" for Jf, p in zip(J_list, ps))
            print(f"    M_i={M_i:+d}, q={q:+d} -> M_f={M_f:+d}: ({p_str}) | "
                  f"rho_acc/rho0={rho_acc:d}, rho_eff/rho0={rho_eff:.3f}, sum[p_Jf/(2Jf+1)]={ret_wt:.4f}")

# Verify exact 3D Wigner-Eckart sum rule for spontaneous return to all M_i of a J_i multiplet:
for Ji in (0, 1):
    for Jf in range(abs(Ji - 1), Ji + 2):
        for Mf in range(-Jf, Jf + 1):
            s_all = sum((2 * Jf + 1) * (wigner_3j(Jf, 1, Ji, -Mf, Mf - Mi, Mi) ** 2) for Mi in range(-Ji, Ji + 1))
            assert abs(s_all - 1.0) < 1e-14
print("  Exact 3D Wigner-Eckart detailed-balance sum sum_{M_i} (2Jf+1)*(3j)^2 = 1 verified to <1e-14.")

# 1B. Exact GOE+PT variance & median verified against direct GOE matrix diagonalization & Poisson+PT MC
print("\n[1B] Exact GOE+PT theory vs direct GOE matrix diagonalization & Poisson+PT MC:")
rng1 = np.random.default_rng(202601)
N_mat, n_ens = 260, 200
eta_grid = np.array([0.005, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0])
probe_x = np.linspace(-45.0, 45.0, 7)
R_goe_pt = {eta: [] for eta in eta_grid}
R_goe_c = {eta: [] for eta in eta_grid}

for _ in range(n_ens):
    A = rng1.standard_normal((N_mat, N_mat))
    evals, evecs = linalg.eigh((A + A.T) / np.sqrt(2.0), driver="evd")
    x = unfold_semicircle(evals, N_mat)
    w = N_mat * (evecs[0, :] ** 2)
    dx = x[None, :] - probe_x[:, None]
    x_lo = x[0] - probe_x
    x_hi = x[-1] - probe_x
    for eta in eta_grid:
        lor = (eta / (2.0 * np.pi)) / (dx**2 + (eta / 2.0) ** 2)
        tail = 1.0 - (np.arctan(2.0 * x_hi / eta) - np.arctan(2.0 * x_lo / eta)) / np.pi
        R_goe_pt[eta].append(lor @ w + tail)
        R_goe_c[eta].append(lor.sum(axis=1) + tail)

n_pois, L_half = 3000, 250.0
R_pois_pt = {eta: [] for eta in eta_grid}
for _ in range(n_pois):
    n_pts = rng1.poisson(2.0 * L_half)
    xp = rng1.uniform(-L_half, L_half, size=n_pts)
    wp = rng1.standard_normal(n_pts) ** 2
    for eta in eta_grid:
        tail = 1.0 - (2.0 / np.pi) * np.arctan(2.0 * L_half / eta)
        R_pois_pt[eta].append(np.sum(wp * (eta / (2.0 * np.pi)) / (xp**2 + (eta / 2.0) ** 2)) + tail)

levy_const = 1.0 / (np.pi * (special.erfcinv(0.5) ** 2))
print(f"  Exact Levy-1/2 median prefactor for Poisson+PT: c_med = 1/(pi * erfcinv(1/2)^2) = {levy_const:.6f}")
print(f"  {'eta':>6} | {'Var_PT(th)':>10} {'(MC)':>9} | {'Var_C(th)':>9} {'(MC)':>9} | {'Med_GOE':>8} {'Med_Pois':>8} {'1.399eta':>8} | {'P5..P95 (GOE_PT)':>17}")
print("  " + "-" * 102)
for eta in eta_grid:
    arr_pt = np.concatenate(R_goe_pt[eta])
    arr_c = np.concatenate(R_goe_c[eta])
    arr_pp = np.array(R_pois_pt[eta])
    v_pt = var_goe_exact(eta, 3.0)
    v_c = var_goe_exact(eta, 1.0)
    med_g = float(np.median(arr_pt))
    med_p = float(np.median(arr_pp))
    p5, p95 = np.percentile(arr_pt, [5, 95])
    print(f"  {eta:6.3f} | {v_pt:10.4f} {np.var(arr_pt):9.4f} | {v_c:9.5f} {np.var(arr_c):9.5f} | "
          f"{med_g:8.4f} {med_p:8.4f} {levy_const*eta:8.4f} | [{p5:6.3f}, {p95:7.3f}]")
    if 0.5 <= eta <= 5.0:
        assert abs(np.var(arr_c) - v_c) / v_c < 0.12
        assert abs(np.var(arr_pt) - v_pt) / v_pt < 0.15
    if eta <= 0.05:
        assert abs(med_p - levy_const * eta) / (levy_const * eta) < 0.08

# 1C. Large-eta asymptotics check
print("\n[1C] Large-eta asymptotic expansion Var_GOE_PT = 2/(pi*eta) + 1/(pi^2*eta^2):")
for eta in (2.0, 5.0, 10.0, 50.0, 100.0):
    v_ex = var_goe_exact(eta, 3.0)
    v_as = 2.0 / (np.pi * eta) + 1.0 / (np.pi**2 * eta**2)
    vc_ex = var_goe_exact(eta, 1.0)
    vc_as = 1.0 / (np.pi**2 * eta**2)
    rel_pt = (v_as - v_ex) / v_ex
    rel_c = (vc_as - vc_ex) / vc_ex
    print(f"  eta={eta:5.1f}: Var_PT exact={v_ex:.6e}, asym={v_as:.6e} (err={rel_pt:+.2e}) | Var_C exact={vc_ex:.6e}, asym={vc_as:.6e} (err={rel_c:+.2e})")
assert abs((2.0 / (np.pi * 100.0) + 1.0 / (np.pi**2 * 100.0**2)) / var_goe_exact(100.0, 3.0) - 1.0) < 1e-5

# 1D. Fluctuating decay widths Gamma_nu = Gamma_rad + Gamma_diss (chi^2_{N_open})
print("\n[1D] Width-fluctuation variance inflation factor F_w = E[1/Gamma_nu]*E[Gamma_nu] (Gamma_diss/Gamma_rad = 100):")
for N_open in (1, 2, 5, 20, 100, 1000):
    ratio_dr = 100.0
    a = N_open / 2.0
    if N_open <= 50:
        Fw, _ = integrate.quad(
            lambda y: (1.0 + ratio_dr) / (1.0 + ratio_dr * y) * (a**a / special.gamma(a)) * (y ** (a - 1.0)) * np.exp(-a * y),
            0.0,
            np.inf,
            epsabs=1e-12,
            epsrel=1e-10,
        )
    else:
        ys = rng1.gamma(a, 1.0 / a, size=200000)
        Fw = float(np.mean((1.0 + ratio_dr) / (1.0 + ratio_dr * ys)))
    print(f"  N_open={N_open:4d}: F_w = {Fw:.4f}")
assert Fw < 1.005

# 1E. Banded SOC Singlet-Triplet Mixing via Exact Non-Hermitian Feshbach Resolvent:
#     S(E) = -(1/pi) Im <u_S | [E - H_SS + i*Gamma_S/2 - V_ST (E - H_TT + i*Gamma_T/2)^{-1} V_TS]^{-1} | u_S>
#     (i) equal decay widths Gamma_T = Gamma_S -> variance drops by sqrt(rho_S / (rho_S + rho_T))
#     (ii) pure radiative floor (Gamma_T = 0) -> width dilution cancels density increase, eta_rad invariant!
print("\n[1E] Spin-Orbit Singlet-Triplet Mixing via Exact Feshbach Resolvent (rho_S=1, rho_T=3, Gamma_S=2 -> eta_S=2):")
Ns, Nt = 80, 240
rho_S_m, rho_T_m = 1.0, 3.0
Gamma_m = 2.0
W_band = 15.0
probes_so = np.linspace(-12.0, 12.0, 5)
th_unmix = np.sqrt(var_goe_exact(Gamma_m * rho_S_m, 3.0))
th_mix = np.sqrt(var_goe_exact(Gamma_m * (rho_S_m + rho_T_m), 3.0))
E_edge = 0.5 * Ns / rho_S_m
tail_so = 1.0 - (np.arctan(2.0 * (E_edge - probes_so) / Gamma_m) - np.arctan(2.0 * (-E_edge - probes_so) / Gamma_m)) / np.pi
idx_dS = np.arange(Ns)
std_soc_eq = {}
std_soc_rad = {}
for Omega_SO in (0.0, 0.25, 0.75, 2.0, 3.5):
    v_rms = Omega_SO / rho_T_m
    vals_eq, vals_rad = [], []
    for _ in range(110):
        As = rng1.standard_normal((Ns, Ns))
        Es = unfold_semicircle(linalg.eigvalsh((As + As.T) / np.sqrt(2.0), driver="evd"), Ns) / rho_S_m
        At = rng1.standard_normal((Nt, Nt))
        Et = unfold_semicircle(linalg.eigvalsh((At + At.T) / np.sqrt(2.0), driver="evd"), Nt) / rho_T_m
        dE_st = Es[:, None] - Et[None, :]
        Vso = v_rms * np.exp(-0.5 * (dE_st / W_band) ** 2) * rng1.standard_normal((Ns, Nt))
        u_S = rng1.standard_normal(Ns)
        r_eq = np.empty(len(probes_so))
        r_rad = np.empty(len(probes_so))
        for ip, Ep in enumerate(probes_so):
            dEt = Ep - Et
            # Case (i): Gamma_T = Gamma_S = Gamma_m (dissociation-broadened dark triplets)
            denom_eq = dEt * dEt + 0.25 * Gamma_m * Gamma_m
            Sig_eq_re = (Vso * (dEt / denom_eq)[None, :]) @ Vso.T
            Sig_eq_im = (Vso * (-0.5 * Gamma_m / denom_eq)[None, :]) @ Vso.T
            M_eq = -(Sig_eq_re + 1j * Sig_eq_im)
            M_eq[idx_dS, idx_dS] += (Ep - Es) + 0.5j * Gamma_m
            r_eq[ip] = -(1.0 / np.pi) * np.imag(np.dot(u_S, np.linalg.solve(M_eq, u_S)))
            # Case (ii): Gamma_T = 0 (pure radiative floor: exact Feshbach self-energy, tiny regulator avoids exact pole hit)
            Sig_rad = (Vso / (dEt[None, :] + 1e-12 * np.where(dEt >= 0.0, 1.0, -1.0))) @ Vso.T
            M_rad = -Sig_rad.astype(complex)
            M_rad[idx_dS, idx_dS] += (Ep - Es) + 0.5j * Gamma_m
            r_rad[ip] = -(1.0 / np.pi) * np.imag(np.dot(u_S, np.linalg.solve(M_rad, u_S)))
        vals_eq.append(r_eq + tail_so)
        vals_rad.append(r_rad + tail_so)
    arr_eq = np.concatenate(vals_eq)
    arr_rad = np.concatenate(vals_rad)
    std_soc_eq[Omega_SO] = float(arr_eq.std())
    std_soc_rad[Omega_SO] = float(arr_rad.std())
    print(f"  Omega_SO={Omega_SO:4.2f}: [Gamma_T=Gamma_S] mean={arr_eq.mean():.4f}, std={arr_eq.std():.4f} (th {th_unmix:.3f}->{th_mix:.3f}) | "
          f"[Gamma_T=0 rad floor] mean={arr_rad.mean():.4f}, std={arr_rad.std():.4f} (eta_rad invariant -> ~{th_unmix:.3f})")
    assert abs(arr_eq.mean() - 1.0) < 0.08
    assert abs(arr_rad.mean() - 1.0) < 0.08
assert std_soc_eq[3.5] < 0.65 * std_soc_eq[0.0]
assert std_soc_rad[3.5] > 0.85 * th_unmix  # pure radiative-floor dilution preserves eta_rad!


# =============================================================================
# SECTION 2: 1D NaK+NaK Quantum DVR Benchmark (Lax Moments, Airy Reflection,
#            Band-Edge Breakdown, Radiative Bound/Continuum Split & 1D Detailed Balance)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 2: 1D NaK+NaK QUANTUM DVR BENCHMARK & DETAILED-BALANCE CHECK")
print("=" * 80)

mu_red_au = (22.989769 + 39.963998) / 2.0 * AMU_TO_ME
N1 = 440
R_grid, dR, T1 = colbert_miller_dvr(5.5, 26.0, N1, mu_red_au)
De_g = 4534.0 * CM1_TO_HARTREE
Vg_1d = De_g * (np.exp(-2.0 * 0.36 * (R_grid - 10.5)) - 2.0 * np.exp(-0.36 * (R_grid - 10.5)))
Te_1d = 12137.0 * CM1_TO_HARTREE
De_e = 12000.0 * CM1_TO_HARTREE
Ve_1d = Te_1d + De_e * (np.exp(-2.0 * 0.32 * (R_grid - 9.2)) - 2.0 * np.exp(-0.32 * (R_grid - 9.2)))
mu_1d = np.sqrt(4.0 + 12.83 / (1.0 + np.exp(-(R_grid - 9.8) / 0.9)))
dmu_dR = np.gradient(mu_1d, dR)

eg1, psg1 = linalg.eigh(T1 + np.diag(Vg_1d), driver="evd")
ee1, pse1 = linalg.eigh(T1 + np.diag(Ve_1d), driver="evd")
eg1_cm = eg1 * HARTREE_TO_CM1
ee1_cm = ee1 * HARTREE_TO_CM1

# 2A. Exact Lax spectral moment sum rules M0, M1 and non-Condon derivative term
idx_g0 = np.where((eg1_cm > -250.0) & (eg1_cm < -20.0))[0]
i0 = int(idx_g0[-1])
psi_i0 = psg1[:, i0]
d_e_i0 = pse1.T @ (mu_1d * psi_i0)
M0_qm = float(np.sum(d_e_i0**2))
M0_cl = float(np.sum((psi_i0**2) * (mu_1d**2)))
M1_qm = float(np.sum((ee1_cm - eg1_cm[i0]) * (d_e_i0**2)))
dV_cm = (Ve_1d - Vg_1d) * HARTREE_TO_CM1
M1_condon = float(np.sum((psi_i0**2) * (mu_1d**2) * dV_cm))
M1_noncondon = float(np.sum((psi_i0**2) * (dmu_dR**2) / (2.0 * mu_red_au)) * HARTREE_TO_CM1)
assert abs(M0_qm - M0_cl) / M0_cl < 1e-13
assert abs(M1_qm - (M1_condon + M1_noncondon)) / M1_qm < 1e-3
print(f"\n[2A] Exact Lax Moment Sum Rules (entrance state E_i0 = {eg1_cm[i0]:.2f} cm^-1):")
print(f"  M0: QM = {M0_qm:.10f}, Classical = {M0_cl:.10f} (rel diff = {abs(M0_qm-M0_cl)/M0_cl:.2e})")
print(f"  M1: QM = {M1_qm:.2f}, Condon = {M1_condon:.2f}, non-Condon kinetic = {M1_noncondon:.4f} cm^-1*(ea0)^2 "
      f"(ratio = {M1_noncondon/M1_condon:.2e})")

# 2B. Airy reflection width & QM vs Quasiclassical across wavelengths
m_cl_g = Vg_1d < 0.0
dV_cl = dV_cm[m_cl_g]
ca_indices = np.where(m_cl_g)[0]
dV_fine_idx = ca_indices[int(np.argmin(np.abs(dV_cm[m_cl_g] - 9398.5)))]
R_c_1064 = R_grid[dV_fine_idx]
dVg_dR = np.gradient(Vg_1d, dR)[dV_fine_idx]
dVe_dR = np.gradient(Ve_1d, dR)[dV_fine_idx]
slope_diff = abs(dVe_dR - dVg_dR)
E_kin_c = max(0.0 - Vg_1d[dV_fine_idx], 1e-12)
p_c = np.sqrt(2.0 * mu_red_au * E_kin_c)
lam_dB_1064 = 2.0 * np.pi / p_c
DeltaE_Airy_cm = ((slope_diff**2) / (2.0 * mu_red_au)) ** (1.0 / 3.0) * HARTREE_TO_CM1
DeltaE_stat_cm = np.sqrt(2.0 * p_c * slope_diff / mu_red_au) * HARTREE_TO_CM1
print(f"\n[2B] 1064 nm Condon Point Diagnostics (classical gap range [{dV_cl.min():.1f}, {dV_cl.max():.1f}] cm^-1):")
print(f"  R_c = {R_c_1064:.2f} a0, lambda_dB = {lam_dB_1064:.3f} a0, Airy width = {DeltaE_Airy_cm:.1f} cm^-1, Condon-zone width = {DeltaE_stat_cm:.1f} cm^-1")

sigma_env = 100.0
R_fine = np.linspace(5.5, 26.0, 20000)
Vg_f = De_g * (np.exp(-2.0 * 0.36 * (R_fine - 10.5)) - 2.0 * np.exp(-0.36 * (R_fine - 10.5)))
Ve_f = Te_1d + De_e * (np.exp(-2.0 * 0.32 * (R_fine - 9.2)) - 2.0 * np.exp(-0.32 * (R_fine - 9.2)))
dV_f = (Ve_f - Vg_f) * HARTREE_TO_CM1
mu2_f = 4.0 + 12.83 / (1.0 + np.exp(-(R_fine - 9.8) / 0.9))

print(f"  {'hw (cm^-1)':>10} {'Regime':>22} | {'QM_env':>10} {'QC_conv':>10} {'QM/QC_conv':>10} {'In cl. band?':>12}")
ratios_1d = {}
for hw_test, reg_name in [
    (1000.0, "10 um (low-E edge)"),
    (6451.6, "1550 nm (interior)"),
    (9398.5, "1064 nm (peak)"),
    (11200.0, "upper wing"),
    (12400.0, "beyond cl. cutoff"),
]:
    qm_vals, qc_vals = [], []
    for ig in idx_g0:
        d_ig = pse1.T @ (mu_1d * psg1[:, ig])
        dE_ig = ee1_cm - eg1_cm[ig]
        g_kern = np.exp(-0.5 * ((hw_test - dE_ig) / sigma_env) ** 2) / (np.sqrt(2.0 * np.pi) * sigma_env)
        qm_vals.append(np.sum((d_ig**2) * g_kern))
        m_f = Vg_f < eg1[ig]
        w_f = 1.0 / np.sqrt(np.maximum(eg1[ig] - Vg_f[m_f], 1e-14))
        g_f = np.exp(-0.5 * ((hw_test - dV_f[m_f]) / sigma_env) ** 2) / (np.sqrt(2.0 * np.pi) * sigma_env)
        qc_vals.append(np.sum(w_f * mu2_f[m_f] * g_f) / np.sum(w_f))
    qm_mean = float(np.mean(qm_vals))
    qc_conv = float(np.mean(qc_vals))
    m_cl0 = Vg_f < eg1[i0]
    in_band = (hw_test >= dV_f[m_cl0].min()) and (hw_test <= dV_f[m_cl0].max())
    ratio = qm_mean / qc_conv if qc_conv > 0 else np.inf
    ratios_1d[hw_test] = (ratio, in_band, qm_mean)
    print(f"  {hw_test:10.1f} {reg_name:>22} | {qm_mean:10.4e} {qc_conv:10.4e} {ratio:10.4f} {str(in_band):>12}")
assert abs(ratios_1d[9398.5][0] - 1.0) < 0.03
assert abs(ratios_1d[6451.6][0] - 1.0) < 0.03
assert ratios_1d[1000.0][0] > 1.15
assert (not ratios_1d[12400.0][1]) and (ratios_1d[12400.0][2] > 0.0)

# 2C. 1D Quantum Spontaneous Emission & 1D Scalar Detailed-Balance Check
nu_1064 = int(np.argmin(np.abs(ee1_cm - 9398.5)))
A_tot_1064, f_bound_1064, A_back_i0 = [], [], []
for nu in range(nu_1064 - 5, nu_1064 + 6):
    dnf = psg1.T @ (mu_1d * pse1[:, nu])
    dE_c = ee1_cm[nu] - eg1_cm
    m_v = dE_c > 0.0
    om = 2.0 * np.pi * C_CM * dE_c[m_v]
    Af = (om**3 / (3.0 * np.pi * EPS0 * HBAR * C_LIGHT**3)) * (dnf[m_v] ** 2 * EA0**2)
    Ef = eg1_cm[m_v]
    A_tot_1064.append(np.sum(Af))
    f_bound_1064.append(np.sum(Af[Ef < 0.0]) / np.sum(Af))
    A_back_i0.append(Af[i0])

m_cl_e = Ve_1d < (9398.5 * CM1_TO_HARTREE)
w_cl_e = 1.0 / np.sqrt(np.maximum(9398.5 * CM1_TO_HARTREE - Ve_1d[m_cl_e], 1e-12))
dE_em_cl = np.maximum((Ve_1d[m_cl_e] - Vg_1d[m_cl_e]) * HARTREE_TO_CM1, 0.0)
Ef_em_cl = 9398.5 - dE_em_cl
wt_em_cl = w_cl_e * (dE_em_cl**3) * (mu_1d[m_cl_e] ** 2)
f_bound_cl_1064 = float(np.sum(wt_em_cl[Ef_em_cl < 0.0]) / np.sum(wt_em_cl))

dE_win_J = (ee1_cm[nu_1064 + 5] - ee1_cm[nu_1064 - 5]) * CM1_TO_J
rho_1d_exact = 11.0 / dE_win_J
d_win = pse1[:, nu_1064 - 5 : nu_1064 + 6].T @ (mu_1d * psg1[:, i0])
k_I_1d = (np.pi / (3.0 * EPS0 * HBAR * C_LIGHT)) * np.sum(d_win**2 * EA0**2) / dE_win_J
omega_L_1d = 2.0 * np.pi * C_CM * (ee1_cm[nu_1064] - eg1_cm[i0])
A_db_pred = (omega_L_1d**3 / (np.pi**2 * C_LIGHT**2)) * (k_I_1d / rho_1d_exact)
A_db_qm = float(np.mean(A_back_i0))
assert abs(A_db_qm / A_db_pred - 1.0) < 0.02

nu_10um = int(np.argmin(np.abs(ee1_cm - 1000.0)))
A_tot_10um, f_bound_10um = [], []
for nu in range(max(0, nu_10um - 3), min(N1, nu_10um + 4)):
    dnf = psg1.T @ (mu_1d * pse1[:, nu])
    dE_c = ee1_cm[nu] - eg1_cm
    m_v = dE_c > 0.0
    om = 2.0 * np.pi * C_CM * dE_c[m_v]
    Af = (om**3 / (3.0 * np.pi * EPS0 * HBAR * C_LIGHT**3)) * (dnf[m_v] ** 2 * EA0**2)
    Ef = eg1_cm[m_v]
    A_tot_10um.append(np.sum(Af))
    f_bound_10um.append(np.sum(Af[Ef < 0.0]) / np.sum(Af))

print(f"\n[2C] 1D Quantum Spontaneous Emission & 1D Scalar Detailed-Balance Verification:")
print(f"  1064 nm (E_exc={ee1_cm[nu_1064]:.1f} cm^-1): A_tot = {np.mean(A_tot_1064)/1e6:.2f} MHz (tau={1e9/np.mean(A_tot_1064):.1f} ns)")
print(f"    Bound S0 (E_f<0) fraction: QM = {np.mean(f_bound_1064):.3f} vs Classical Reflection = {f_bound_cl_1064:.3f}")
print(f"    Continuum S0 (E_f>=0):     QM = {1.0-np.mean(f_bound_1064):.3f} vs Classical Reflection = {1.0-f_bound_cl_1064:.3f}")
print(f"  10 um (E_exc={ee1_cm[nu_10um]:.1f} cm^-1): A_tot = {np.mean(A_tot_10um)/1e6:.3f} MHz "
      f"(Gamma/2pi = {np.mean(A_tot_10um)/(2*np.pi*1e6):.3f} MHz, ratio to 1064 nm = {np.mean(A_tot_10um)/np.mean(A_tot_1064):.3f}, bound frac = {np.mean(f_bound_10um):.3f})")
print(f"  1D scalar detailed-balance check: QM <A_{{nu->i0}}> = {A_db_qm:.4e} s^-1 vs formula = {A_db_pred:.4e} s^-1 (ratio = {A_db_qm/A_db_pred:.5f})")
print("  (Note: in 3D with M-selection rules and per-M_f DOS rho_{J_f,M_f}, the 3-polarization factor gives 1/(3 pi^2 c^2), verified in 1A & 6D.)")


# =============================================================================
# SECTION 3: 2D Coupled-Surface Quantum DVR with Conical Intersection
#            (Converged 32x30 Grid + Energy-Matched QC + Unconverged 24x22 Audit)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 3: 2D COUPLED-SURFACE QUANTUM DVR WITH CONICAL INTERSECTION (CONVERGED)")
print("=" * 80)

xf = np.linspace(-3.8, 3.8, 150)
yf = np.linspace(-3.6, 3.6, 150)
Xf, Yf = np.meshgrid(xf, yf, indexing="ij")


def run_2d_ci_dvr(chaos_amp, Nx, Ny, mass=1.0, do_eta_scan=True):
    N2 = Nx * Ny
    x2, _, Tx2 = colbert_miller_dvr(-3.8, 3.8, Nx, mass)
    y2, _, Ty2 = colbert_miller_dvr(-3.6, 3.6, Ny, mass)
    X2, Y2 = np.meshgrid(x2, y2, indexing="ij")
    T2D = np.kron(Tx2, np.eye(Ny)) + np.kron(np.eye(Nx), Ty2)

    Vg = (-45.0 + 3.2 * X2**2 + 4.1 * Y2**2 + 0.45 * X2**4 + 0.55 * Y2**4
          + chaos_amp * (1.8 * X2**2 * Y2**2 + 0.75 * X2**3 * Y2 - 0.65 * X2 * Y2**2 + 1.4 * X2 * Y2
                         + 3.5 * np.sin(1.7 * X2 + 1.1 * Y2) * np.cos(1.3 * X2 - 1.9 * Y2)))
    V11 = (10.0 + 18.0 * (X2 - 0.4) ** 2 + 12.0 * (Y2 + 0.2) ** 2 + 0.6 * X2**4 + 0.7 * Y2**4
           + chaos_amp * (2.6 * X2**2 * Y2**2 - 1.1 * X2**2 * Y2 + 1.9 * X2 * Y2 + 5.0 * np.cos(1.9 * X2 + 1.4 * Y2)))
    V22 = (28.0 + 11.0 * (X2 + 0.5) ** 2 + 19.0 * (Y2 - 0.3) ** 2 + 0.7 * X2**4 + 0.5 * Y2**4
           + chaos_amp * (2.3 * X2**2 * Y2**2 + 1.2 * X2 * Y2**2 - 1.7 * X2 * Y2 + 5.0 * np.sin(1.5 * X2 - 2.1 * Y2)))
    V12 = 9.5 * (Y2 + 0.15) + chaos_amp * 2.5 * np.sin(1.3 * X2 + 0.8 * Y2)

    eg2, psg2 = linalg.eigh(T2D + np.diag(Vg.ravel()), driver="evd")
    e_win = 6.0 if mass == 1.0 else 4.0
    idx_g = np.where((eg2 >= -e_win) & (eg2 <= e_win))[0]
    r_g = mean_spacing_ratio(eg2[(eg2 >= -20.0) & (eg2 <= 15.0)])

    He_coup = np.block([[T2D + np.diag(V11.ravel()), np.diag(V12.ravel())],
                        [np.diag(V12.ravel()), T2D + np.diag(V22.ravel())]])
    ee2, pse2 = linalg.eigh(He_coup, driver="evd")
    r_e = mean_spacing_ratio(ee2[(ee2 >= 65.0) & (ee2 <= 125.0)])
    rho_e = float(np.sum((ee2 >= 84.0) & (ee2 <= 104.0)) / 20.0)

    mu1 = (1.0 + 0.2 * np.tanh(0.8 * X2)).ravel()
    mu2 = (0.3 + 0.15 * np.tanh(0.7 * Y2)).ravel()
    amp2 = (pse2[:N2, :].T @ (mu1[:, None] * psg2[:, idx_g]) + pse2[N2:, :].T @ (mu2[:, None] * psg2[:, idx_g])) ** 2

    # Fine-grid 2D adiabatic quasiclassical reference
    Vgf = (-45.0 + 3.2 * Xf**2 + 4.1 * Yf**2 + 0.45 * Xf**4 + 0.55 * Yf**4
           + chaos_amp * (1.8 * Xf**2 * Yf**2 + 0.75 * Xf**3 * Yf - 0.65 * Xf * Yf**2 + 1.4 * Xf * Yf
                          + 3.5 * np.sin(1.7 * Xf + 1.1 * Yf) * np.cos(1.3 * Xf - 1.9 * Yf)))
    V11f = (10.0 + 18.0 * (Xf - 0.4) ** 2 + 12.0 * (Yf + 0.2) ** 2 + 0.6 * Xf**4 + 0.7 * Yf**4
            + chaos_amp * (2.6 * Xf**2 * Yf**2 - 1.1 * Xf**2 * Yf + 1.9 * Xf * Yf + 5.0 * np.cos(1.9 * Xf + 1.4 * Yf)))
    V22f = (28.0 + 11.0 * (Xf + 0.5) ** 2 + 19.0 * (Yf - 0.3) ** 2 + 0.7 * Xf**4 + 0.5 * Yf**4
            + chaos_amp * (2.3 * Xf**2 * Yf**2 + 1.2 * Xf * Yf**2 - 1.7 * Xf * Yf + 5.0 * np.sin(1.5 * Xf - 2.1 * Yf)))
    V12f = 9.5 * (Yf + 0.15) + chaos_amp * 2.5 * np.sin(1.3 * Xf + 0.8 * Yf)
    mu1f = 1.0 + 0.2 * np.tanh(0.8 * Xf)
    mu2f = 0.3 + 0.15 * np.tanh(0.7 * Yf)
    trf, df = V11f + V22f, V11f - V22f
    discf = np.sqrt(df**2 + 4.0 * V12f**2)
    Vlof, Vhif = 0.5 * (trf - discf), 0.5 * (trf + discf)
    thf = 0.5 * np.arctan2(2.0 * V12f, df)
    mlof = -np.sin(thf) * mu1f + np.cos(thf) * mu2f
    mhif = np.cos(thf) * mu1f + np.sin(thf) * mu2f
    assert np.allclose(mlof**2 + mhif**2, mu1f**2 + mu2f**2)

    # Lax moments M0 and M1 (energy-matched to exact eg2[idx_g])
    M0_qm = float(np.mean(np.sum(amp2, axis=0)))
    M0_qc = float(np.mean([np.mean((mu1f**2 + mu2f**2)[Vgf < eg2[ig]]) for ig in idx_g]))
    M1_qm = float(np.mean(np.sum((ee2[:, None] - eg2[idx_g][None, :]) * amp2, axis=0)))
    M1_qc = float(np.mean([np.mean(((mlof**2)*(Vlof - Vgf) + (mhif**2)*(Vhif - Vgf))[Vgf < eg2[ig]]) for ig in idx_g]))

    # Band interior [86, 102] with energy-matched QC
    hw_grid = np.linspace(86.0, 102.0, 17)
    qm_e, qc_m = [], []
    for hw in hw_grid:
        qc_ig = []
        for ig in idx_g:
            mi = Vgf < eg2[ig]
            dlo, dhi = (Vlof - Vgf)[mi], (Vhif - Vgf)[mi]
            wlo, whi = (mlof**2)[mi], (mhif**2)[mi]
            qc_ig.append((np.sum(wlo * (4.0 / (2 * np.pi)) / ((hw - dlo) ** 2 + 4.0))
                          + np.sum(whi * (4.0 / (2 * np.pi)) / ((hw - dhi) ** 2 + 4.0))) / np.sum(mi))
        qc_m.append(float(np.mean(qc_ig)))
        dE_m = ee2[:, None] - eg2[idx_g][None, :] - hw
        qm_e.append(np.mean(np.sum(amp2 * (4.0 / (2 * np.pi)) / (dE_m**2 + 4.0), axis=0)))
    mean_ratio = float(np.mean(np.array(qm_e) / np.array(qc_m)))

    # Wide-band [60, 140] integrated ratio (energy-matched to exact eg2[idx_g])
    hw_wide = np.linspace(60.0, 140.0, 17)
    qmw, qcw = [], []
    for hw in hw_wide:
        qc_ig = []
        for ig in idx_g:
            mi = Vgf < eg2[ig]
            dlo, dhi = (Vlof - Vgf)[mi], (Vhif - Vgf)[mi]
            wlo, whi = (mlof**2)[mi], (mhif**2)[mi]
            qc_ig.append((np.sum(wlo * (4.0 / (2 * np.pi)) / ((hw - dlo) ** 2 + 4.0))
                          + np.sum(whi * (4.0 / (2 * np.pi)) / ((hw - dhi) ** 2 + 4.0))) / np.sum(mi))
        qcw.append(float(np.mean(qc_ig)))
        qmw.append(np.mean(np.sum(amp2 * (4.0 / (2 * np.pi)) / ((ee2[:, None] - eg2[idx_g][None, :] - hw)**2 + 4.0), axis=0)))
    wide_ratio = float(sum(qmw) / sum(qcw))

    eta_rows = []
    if do_eta_scan:
        for eta in (0.1, 0.3, 1.0, 3.0, 8.0):
            Gam = eta / rho_e
            rats = []
            for hw in np.linspace(88.0, 100.0, 9):
                qc_ig = []
                for ig in idx_g:
                    mi = Vgf < eg2[ig]
                    dlo, dhi = (Vlof - Vgf)[mi], (Vhif - Vgf)[mi]
                    wlo, whi = (mlof**2)[mi], (mhif**2)[mi]
                    qc_ig.append((np.sum(wlo * (2.5 / (2 * np.pi)) / ((hw - dlo) ** 2 + 1.25**2))
                                  + np.sum(whi * (2.5 / (2 * np.pi)) / ((hw - dhi) ** 2 + 1.25**2))) / np.sum(mi))
                qc_ref = np.array(qc_ig)
                dE_m = ee2[:, None] - eg2[idx_g][None, :] - hw
                qm_v = np.sum(amp2 * (Gam / (2.0 * np.pi)) / (dE_m**2 + (Gam / 2.0) ** 2), axis=0)
                rats.append(qm_v / qc_ref)
            rats = np.concatenate(rats)
            rn = rats / np.mean(rats)
            th_s = np.sqrt(var_goe_exact(eta, 3.0))
            emp_s = float(np.std(rn))
            eta_rows.append((eta, float(np.mean(rats)), emp_s, th_s, emp_s / th_s, float(np.median(rn))))
    return {
        "N_g": len(idx_g), "r_g": r_g, "r_e": r_e, "rho_e": rho_e,
        "M0_ratio": M0_qm / M0_qc, "M1_ratio": M1_qm / M1_qc,
        "mean_ratio": mean_ratio, "wide_ratio": wide_ratio, "eta_rows": eta_rows,
    }


# Audit of previous under-converged 24x22 grid vs converged 32x30 grid + mass=2 semiclassical limit:
r_old24 = run_2d_ci_dvr(1.35, 24, 22, mass=1.0, do_eta_scan=False)
print(f"\n  [Audit] Previous under-converged 24x22 grid (chaos=1.35): rho_e={r_old24['rho_e']:.3f} (23% basis truncation!), QM/QC={r_old24['mean_ratio']:.4f}")
for label, chaos_amp in [("Weakly chaotic (chaos_amp=0.25, converged 32x30)", 0.25),
                         ("Strongly chaotic (chaos_amp=1.35, converged 32x30)", 1.35)]:
    res = run_2d_ci_dvr(chaos_amp, 32, 30, mass=1.0, do_eta_scan=True)
    assert abs(res["M0_ratio"] - 1.0) < 0.005
    assert abs(res["M1_ratio"] - 1.0) < 0.005
    assert abs(res["wide_ratio"] - 1.0) < 0.015
    assert abs(res["mean_ratio"] - 1.0) < 0.05
    print(f"\n  {label}: N_g={res['N_g']}, <r>_g={res['r_g']:.4f}, <r>_exc={res['r_e']:.4f}, rho_exc={res['rho_e']:.3f}")
    print(f"    M0(QM/QC)={res['M0_ratio']:.4f}, M1(QM/QC)={res['M1_ratio']:.4f}, Wide[60,140](QM/QC)={res['wide_ratio']:.4f}, Band[86,102](QM/QC)={res['mean_ratio']:.4f}")
    print(f"    {'eta':>5} | {'Mean(QM/QC)':>11} {'Std(norm)':>10} {'Th_GOE_PT':>10} {'Emp/Th':>8} {'Med(norm)':>10}")
    for eta, m_r, emp_s, th_s, r_et, med_n in res["eta_rows"]:
        print(f"    {eta:5.2f} | {m_r:11.4f} {emp_s:10.4f} {th_s:10.4f} {r_et:8.3f} {med_n:10.4f}")

r_semi = run_2d_ci_dvr(1.35, 32, 30, mass=2.0, do_eta_scan=False)
print(f"\n  [Semiclassical check] chaos=1.35, mass=2.0 (32x30): N_g={r_semi['N_g']}, rho_e={r_semi['rho_e']:.2f}, Band[86,102] QM/QC={r_semi['mean_ratio']:.4f}")
assert abs(r_semi["mean_ratio"] - 1.0) < 0.02


# =============================================================================
# SECTION 4: Exact 4-Electron Spin Algebra, 6D Na2K2 DIM Structure,
#            Crossing Seams, 6D Phase-Space Integrals, 6D DOS Slope,
#            and EXPLICIT 6D J-Breaking Effect on k_I
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 4: 4-ELECTRON SPIN ALGEBRA, 6D Na2K2 DIM & EXPLICIT 6D J-BREAKING k_I")
print("=" * 80)

sx = np.array([[0, 1], [1, 0]], dtype=complex) / 2.0
sy = np.array([[0, -1j], [1j, 0]], dtype=complex) / 2.0
sz = np.array([[1, 0], [0, -1]], dtype=complex) / 2.0
I2 = np.eye(2, dtype=complex)


def kron4(a, b, c, d):
    return np.kron(np.kron(np.kron(a, b), c), d)


S_ops = []
for atom in range(4):
    ops_a = []
    for pauli in (sx, sy, sz):
        mats = [I2, I2, I2, I2]
        mats[atom] = pauli
        ops_a.append(kron4(*mats))
    S_ops.append(ops_a)

S_tot = [sum(S_ops[a][c] for a in range(4)) for c in range(3)]
S2_tot = sum(S_tot[c] @ S_tot[c] for c in range(3))
Sz_tot = S_tot[2]
_, ec_s = linalg.eigh(S2_tot + 0.137 * Sz_tot)


def get_spin_subspace(S_val, M_val):
    cols = []
    for k in range(16):
        v = ec_s[:, k]
        if abs(np.real(v.conj() @ S2_tot @ v) - S_val * (S_val + 1)) < 1e-8 and abs(np.real(v.conj() @ Sz_tot @ v) - M_val) < 1e-8:
            cols.append(v)
    Q, _ = np.linalg.qr(np.real(np.column_stack(cols)))
    return Q


B_sing = get_spin_subspace(0, 0)
B_trip = get_spin_subspace(1, 1)
assert B_sing.shape == (16, 2) and B_trip.shape == (16, 3)

pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
PAIR_TYPE = {(0, 1): "NaK", (0, 2): "Na2", (0, 3): "NaK", (1, 2): "NaK", (1, 3): "K2", (2, 3): "NaK"}
S2_SING, S2_TRIP = {}, {}
for (i, j) in pairs:
    M16 = np.real(1.5 * np.eye(16, dtype=complex) + 2.0 * sum(S_ops[i][c] @ S_ops[j][c] for c in range(3)))
    S2_SING[(i, j)] = B_sing.T @ M16 @ B_sing
    S2_TRIP[(i, j)] = B_trip.T @ M16 @ B_trip
assert np.allclose(sum(S2_SING.values()), 6.0 * np.eye(2))
assert np.allclose(sum(S2_TRIP.values()), 8.0 * np.eye(3))
print("\n[4A] Exact 4-electron spin algebra verified: dim(S=0)=2 (sum s_ij^2=6I), dim(S=1)=3 (sum s_ij^2=8I).")

m_Na = 22.989769 * AMU_TO_ME
m_K39 = 38.963707 * AMU_TO_ME
mu_NaK_au = m_Na * m_K39 / (m_Na + m_K39)


def morse_alpha(De_cm1, zpe_cm1, mu_au):
    De = De_cm1 * CM1_TO_HARTREE
    zpe = zpe_cm1 * CM1_TO_HARTREE
    we = 4.0 * De * (1.0 - np.sqrt(1.0 - zpe / De))
    return we / np.sqrt(2.0 * De / mu_au)


DIM_SPEC = {
    "NaK_S": (5273.62, 61.9, 3.50 * ANG_TO_BOHR, mu_NaK_au),
    "NaK_T": (207.8, 11.3, 5.45 * ANG_TO_BOHR, mu_NaK_au),
    "Na2_S": (6022.03, 79.4, 3.08 * ANG_TO_BOHR, m_Na / 2.0),
    "Na2_T": (173.0, 12.2, 5.14 * ANG_TO_BOHR, m_Na / 2.0),
    "K2_S": (4450.91, 46.1, 3.92 * ANG_TO_BOHR, m_K39 / 2.0),
    "K2_T": (255.0, 10.5, 5.73 * ANG_TO_BOHR, m_K39 / 2.0),
}
MORSE = {k: (De * CM1_TO_HARTREE, re, morse_alpha(De, zpe, mu)) for k, (De, zpe, re, mu) in DIM_SPEC.items()}
E_ZERO_2NAK = -2.0 * 5273.62 * CM1_TO_HARTREE


def v_morse(r, key):
    De, re, a = MORSE[key]
    u = np.exp(-a * (r - re))
    return De * (u**2 - 2.0 * u)


def dim_energies(c4x3):
    Hs = np.zeros((2, 2))
    Ht = np.zeros((3, 3))
    for (i, j) in pairs:
        d = c4x3[i] - c4x3[j]
        r = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        pt = PAIR_TYPE[(i, j)]
        De_s, re_s, a_s = MORSE[pt + "_S"]
        us = math.exp(-a_s * (r - re_s))
        vs = De_s * (us * us - 2.0 * us)
        De_t, re_t, a_t = MORSE[pt + "_T"]
        ut = math.exp(-a_t * (r - re_t))
        vt = De_t * (ut * ut - 2.0 * ut)
        diff = 0.5 * (vt - vs)
        S2s = S2_SING[(i, j)]
        S2t = S2_TRIP[(i, j)]
        Hs[0, 0] += vs + diff * S2s[0, 0]
        Hs[1, 1] += vs + diff * S2s[1, 1]
        Hs[0, 1] += diff * S2s[0, 1]
        Ht += diff * S2t
        Ht[0, 0] += vs
        Ht[1, 1] += vs
        Ht[2, 2] += vs
    tr = Hs[0, 0] + Hs[1, 1]
    disc = math.sqrt((Hs[0, 0] - Hs[1, 1]) ** 2 + 4.0 * Hs[0, 1] ** 2)
    es0 = 0.5 * (tr - disc) - E_ZERO_2NAK
    es1 = 0.5 * (tr + disc) - E_ZERO_2NAK
    et0, et1, et2 = eigvalsh_3x3_fast(Ht)
    return es0, es1, et0 - E_ZERO_2NAK, et1 - E_ZERO_2NAK, et2 - E_ZERO_2NAK


# Cross-check fast 3x3 eigensolver against scipy.linalg.eigvalsh
_test_c = np.array([[0.0, 0.0, 0.0], [7.1, 0.0, 0.0], [3.5, 6.0, 0.0], [3.2, 2.1, 4.5]])
_fast_e = np.array(dim_energies(_test_c))
_Ht_ref = np.zeros((3, 3))
for (i, j) in pairs:
    r = np.linalg.norm(_test_c[i] - _test_c[j])
    pt = PAIR_TYPE[(i, j)]
    vs, vt = v_morse(r, pt + "_S"), v_morse(r, pt + "_T")
    _Ht_ref += vs * np.eye(3) + 0.5 * (vt - vs) * S2_TRIP[(i, j)]
assert np.allclose(_fast_e[2:], linalg.eigvalsh(_Ht_ref) - E_ZERO_2NAK, atol=1e-13)

print("\n[4B] Exact DIM asymptotic correlations (cm^-1 relative to 2*NaK(X) equilibrium):")
r_nak, r_nakt = 3.50 * ANG_TO_BOHR, 5.45 * ANG_TO_BOHR
r_na2, r_na2t = 3.08 * ANG_TO_BOHR, 5.14 * ANG_TO_BOHR
r_k2, r_k2t = 3.92 * ANG_TO_BOHR, 5.73 * ANG_TO_BOHR
for name, coords in [
    ("NaK(X) + NaK(X)", np.array([[0, 0, 0], [r_nak, 0, 0], [0, 100, 0], [r_nak, 100, 0]])),
    ("Na2(X) + K2(X)", np.array([[0, 0, 0], [0, 100, 0], [r_na2, 0, 0], [r_k2, 100, 0]])),
    ("Na2(X) + K2(a3Su+)", np.array([[0, 0, 0], [0, 100, 0], [r_na2, 0, 0], [r_k2t, 100, 0]])),
    ("NaK(X) + NaK(a3S+)", np.array([[0, 0, 0], [r_nak, 0, 0], [0, 100, 0], [r_nakt, 100, 0]])),
    ("Na2(a3Su+) + K2(X)", np.array([[0, 0, 0], [0, 100, 0], [r_na2t, 0, 0], [r_k2, 100, 0]])),
    ("NaK(a3S+) + NaK(a3S+)", np.array([[0, 0, 0], [r_nakt, 0, 0], [0, 100, 0], [r_nakt, 100, 0]])),
]:
    e5 = np.array(dim_energies(coords)) * HARTREE_TO_CM1
    print(f"  {name:24s}: S0={e5[0]:8.1f}, S1={e5[1]:8.1f} | T1={e5[2]:8.1f}, T2={e5[3]:8.1f}, T3={e5[4]:8.1f}")


def opt_trimer_atom(which, state_idx):
    def obj(p):
        r1, r2, th = p
        if r1 < 3.0 or r2 < 3.0 or th < 0.1 or th > np.pi - 0.1:
            return 1e6
        c = np.zeros((4, 3))
        if which == "Na2K":
            c[1], c[0], c[2], c[3] = [0, 0, 0], [r1, 0, 0], [r2 * np.cos(th), r2 * np.sin(th), 0], [0, 0, 200.0]
        else:
            c[0], c[1], c[3], c[2] = [0, 0, 0], [r1, 0, 0], [r2 * np.cos(th), r2 * np.sin(th), 0], [0, 0, 200.0]
        return dim_energies(c)[state_idx] * HARTREE_TO_CM1

    best = None
    for init in ([7.0, 7.0, 1.0], [7.0, 7.0, 1.7], [6.5, 8.5, 1.1]):
        res = optimize.minimize(obj, init, method="Nelder-Mead")
        if best is None or res.fun < best.fun:
            best = res
    return best


for tr in ("Na2K", "NaK2"):
    r0 = opt_trimer_atom(tr, 0)
    r1 = opt_trimer_atom(tr, 1)
    c = np.zeros((4, 3))
    a1, a2, ath = r0.x
    if tr == "Na2K":
        c[1], c[0], c[2], c[3] = [0, 0, 0], [a1, 0, 0], [a2 * np.cos(ath), a2 * np.sin(ath), 0], [0, 0, 200.0]
    else:
        c[0], c[1], c[3], c[2] = [0, 0, 0], [a1, 0, 0], [a2 * np.cos(ath), a2 * np.sin(ath), 0], [0, 0, 200.0]
    ec = np.array(dim_energies(c)) * HARTREE_TO_CM1
    assert abs(ec[0] - ec[2]) < 1e-6 and abs(ec[1] - ec[3]) < 1e-6
    print(f"  DIM {tr}(1^2A')+Atom: S0=T1={r0.fun:7.1f} cm^-1 | {tr}(2^2A')+Atom: S1=T2={r1.fun:7.1f} cm^-1 (T_e2={r1.fun-r0.fun:.1f} cm^-1)")

# 4C. 6D DIM minima, S0/S1 MECI, and S1/T1 MECX
rng4 = np.random.default_rng(42)


def p2c(p):
    c = np.zeros((4, 3))
    c[1] = [p[0], 0.0, 0.0]
    c[2] = [p[1], p[2], 0.0]
    c[3] = [p[3], p[4], p[5]]
    return c


def r_ok(c):
    for (i, j) in pairs:
        d = c[i] - c[j]
        if d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < 12.25:
            return False
    return True


def opt_6d(func, n_starts=10):
    best = None
    for _ in range(n_starts):
        p0 = np.array([7.3, 3.6, 6.2, 3.6, 2.2, 4.2]) + rng4.normal(0, 1.5, 6)
        p0[0] = max(abs(p0[0]), 5.0)
        res = optimize.minimize(func, p0, method="Nelder-Mead", options={"maxiter": 1200})
        if best is None or res.fun < best.fun:
            best = res
    return best


r_s0 = opt_6d(lambda p: dim_energies(p2c(p))[0] * HARTREE_TO_CM1 if r_ok(p2c(p)) else 1e6, 10)
r_ci = opt_6d(lambda p: (lambda e: 0.5 * (e[0] + e[1]) + 50.0 * (e[1] - e[0]) ** 2)(np.array(dim_energies(p2c(p))) * HARTREE_TO_CM1) if r_ok(p2c(p)) else 1e6, 12)
r_st = opt_6d(lambda p: (lambda e: 0.5 * (e[1] + e[2]) + 50.0 * (e[1] - e[2]) ** 2)(np.array(dim_energies(p2c(p))) * HARTREE_TO_CM1) if r_ok(p2c(p)) else 1e6, 12)
e_ci = np.array(dim_energies(p2c(r_ci.x))) * HARTREE_TO_CM1
e_st = np.array(dim_energies(p2c(r_st.x))) * HARTREE_TO_CM1
print(f"\n[4C] 6D DIM Minima & Crossing Seams:")
print(f"  S0 global minimum (DIM): E = {r_s0.fun:.1f} cm^-1 (ab initio GP9: -4534 cm^-1)")
print(f"  S0/S1 MECI (6D DIM):     E_S0 = {e_ci[0]:.1f}, E_S1 = {e_ci[1]:.1f} cm^-1 (gap={abs(e_ci[1]-e_ci[0]):.2f}), T1={e_ci[2]:.1f} cm^-1")
print(f"  S1/T1 MECX (6D DIM):     E_S1 = {e_st[1]:.1f}, E_T1 = {e_st[2]:.1f} cm^-1 (gap={abs(e_st[1]-e_st[2]):.2f}), S0={e_st[0]:.1f} cm^-1")
assert e_ci[1] < 0.0 and e_st[1] < 1500.0

# 4D. Vectorized 6D Christianen Phase-Space Integral (PRA 100, 032708, Eqs. 27-29 & App. A Eqs. A5-A6)
M_tot = 2.0 * (m_Na + m_K39)
C_Nm_au = ((m_Na * m_K39) ** 6) / (((2.0 * np.pi) ** 9) * (M_tot ** 3) * 4.0)
pref_JM = 0.5 * 8.0 * (np.pi ** 6) * C_Nm_au / math.gamma(3.0)
pref_M = 16.0 * (np.pi ** 6) * C_Nm_au / math.gamma(4.0)
pref_noJM = 16.0 * np.sqrt(2.0) * (np.pi ** 6.5) * C_Nm_au / math.gamma(4.5)


def W_smooth_vec(u, c, w):
    out = np.zeros_like(u)
    out[u >= c + w] = 1.0
    m = (u > c - w) & (u < c + w)
    arg = np.pi * (u[m] - c) / (2.0 * w)
    out[m] = 0.5 + (9.0 / 16.0) * np.sin(arg) + (1.0 / 16.0) * np.sin(3.0 * arg)
    return out


def inv_sqrt_Irot_exact(evI):
    """Exact 1/sqrt(I_rot) from Christianen PRA 100, 032708 Appendix A, Eqs. (A5)-(A6)."""
    I3 = np.maximum(evI[:, 0], 1e-12)
    I2 = np.maximum(evI[:, 1], I3)
    I1 = np.maximum(evI[:, 2], I2)
    nodes, weights = np.polynomial.legendre.leggauss(16)
    alpha = 0.25 * np.pi * (nodes + 1.0)
    w_a = 0.25 * np.pi * weights
    c2 = np.cos(alpha)[None, :] ** 2
    s2 = np.sin(alpha)[None, :] ** 2
    ratio = (I2[:, None] * c2 + I3[:, None] * s2) / I1[:, None]
    f = np.sqrt(np.maximum(1.0 - ratio, 0.0))
    val = np.where(
        f > 1e-7,
        2.0 * np.arctanh(np.minimum(f, 1.0 - 1e-15)) / np.where(f > 1e-7, f, 1.0),
        2.0 + (2.0 / 3.0) * f**2,
    )
    return (4.0 * (val @ w_a)) / (4.0 * np.pi * np.sqrt(I1))


def dim_energies_batch(c_arr):
    M = c_arr.shape[0]
    Hs = np.zeros((M, 2, 2))
    Ht = np.zeros((M, 3, 3))
    eye2, eye3 = np.eye(2)[None], np.eye(3)[None]
    for (i, j) in pairs:
        r = np.linalg.norm(c_arr[:, i] - c_arr[:, j], axis=1)
        pt = PAIR_TYPE[(i, j)]
        vs = v_morse(r, pt + "_S")[:, None, None]
        vt = v_morse(r, pt + "_T")[:, None, None]
        diff = 0.5 * (vt - vs)
        Hs += vs * eye2 + diff * S2_SING[(i, j)][None]
        Ht += vs * eye3 + diff * S2_TRIP[(i, j)][None]
    tr = Hs[:, 0, 0] + Hs[:, 1, 1]
    disc = np.sqrt(np.maximum(0.0, (Hs[:, 0, 0] - Hs[:, 1, 1]) ** 2 + 4.0 * Hs[:, 0, 1] ** 2))
    es0 = 0.5 * (tr - disc) - E_ZERO_2NAK
    es1 = 0.5 * (tr + disc) - E_ZERO_2NAK
    et = np.linalg.eigvalsh(Ht) - E_ZERO_2NAK
    return es0, es1, et[:, 0]


def geom_factor_batch(R, r1, r2, th1, th2, phi, mu1, mu2, mu_R):
    M = len(R)
    s1, c1 = np.sin(th1), np.cos(th1)
    s2, c2 = np.sin(th2), np.cos(th2)
    sp, cp = np.sin(phi), np.cos(phi)
    I_mat = np.zeros((M, 3, 3))
    I_mat[:, 0, 0] = mu1 * r1**2 * s1**2 + mu2 * r2**2 * s2**2
    I_mat[:, 1, 1] = mu1 * r1**2 * c1**2 + mu2 * r2**2 * (c2**2 + s2**2 * sp**2) + mu_R * R**2
    I_mat[:, 2, 2] = mu1 * r1**2 + mu2 * r2**2 * (c2**2 + s2**2 * cp**2) + mu_R * R**2
    I_mat[:, 0, 1] = I_mat[:, 1, 0] = -(mu1 * r1**2 * c1 * s1 + mu2 * r2**2 * c2 * s2 * cp)
    I_mat[:, 0, 2] = I_mat[:, 2, 0] = -mu2 * r2**2 * c2 * s2 * sp
    I_mat[:, 1, 2] = I_mat[:, 2, 1] = -mu2 * r2**2 * s2**2 * sp * cp
    det_I = np.linalg.det(I_mat)
    ok = det_I > 1e-20
    G = np.zeros(M)
    if not np.any(ok):
        return G, det_I, I_mat
    n_ok = int(np.sum(ok))
    D = np.zeros((n_ok, 3, 6))
    D[:, 0, 5] = mu2 * r2[ok] ** 2 * s2[ok] ** 2
    D[:, 1, 4] = -mu2 * r2[ok] ** 2 * sp[ok]
    D[:, 1, 5] = -mu2 * r2[ok] ** 2 * s2[ok] * c2[ok] * cp[ok]
    D[:, 2, 3] = mu1 * r1[ok] ** 2
    D[:, 2, 4] = mu2 * r2[ok] ** 2 * cp[ok]
    D[:, 2, 5] = -mu2 * r2[ok] ** 2 * s2[ok] * c2[ok] * sp[ok]
    A_raw = np.zeros((n_ok, 6, 6))
    A_raw[:, 0, 0], A_raw[:, 1, 1], A_raw[:, 2, 2] = 0.5 * mu_R, 0.5 * mu1, 0.5 * mu2
    A_raw[:, 3, 3] = 0.5 * mu1 * r1[ok] ** 2
    A_raw[:, 4, 4] = 0.5 * mu2 * r2[ok] ** 2
    A_raw[:, 5, 5] = 0.5 * mu2 * r2[ok] ** 2 * s2[ok] ** 2
    I_inv = np.linalg.inv(I_mat[ok])
    A_mat = A_raw - 0.5 * np.einsum("mij,mik,mkl->mjl", D, I_inv, D)
    det_A = np.linalg.det(A_mat)
    good = det_A > 1e-30
    G_ok = np.zeros(n_ok)
    num = (R[ok] ** 4) * (r1[ok] ** 4) * (r2[ok] ** 4) * (s1[ok] ** 2) * (s2[ok] ** 2)
    G_ok[good] = num[good] / (det_I[ok][good] * np.sqrt(det_A[good]))
    G[ok] = G_ok
    return G, det_I, I_mat


def hyperradius_batch(c_arr):
    masses = np.array([m_Na, m_K39, m_Na, m_K39])
    com = np.sum(c_arr * masses[None, :, None], axis=1) / np.sum(masses)
    d = c_arr - com[:, None, :]
    return np.sqrt(np.sum(masses[None, :] * np.sum(d**2, axis=2), axis=1) / np.sum(masses))


rng_mc = np.random.default_rng(12345)
E_exc_au = 9398.5 * CM1_TO_HARTREE
fK = m_K39 / (m_Na + m_K39)
fNa = m_Na / (m_Na + m_K39)

# Arrangement 1: NaK + NaK (x2 identical pairings)
N_mc1 = 200000
R_s = rng_mc.uniform(4.5, 22.0, N_mc1)
r1_s = rng_mc.uniform(4.5, 13.0, N_mc1)
r2_s = rng_mc.uniform(4.5, 13.0, N_mc1)
th1_s = rng_mc.uniform(0.0, np.pi, N_mc1)
th2_s = rng_mc.uniform(0.0, np.pi, N_mc1)
phi_s = rng_mc.uniform(0.0, 2.0 * np.pi, N_mc1)
vol1 = (22.0 - 4.5) * (13.0 - 4.5) ** 2 * (np.pi**2) * (2.0 * np.pi)

c1 = np.zeros((N_mc1, 4, 3))
v1 = np.stack([r1_s * np.cos(th1_s), r1_s * np.sin(th1_s), np.zeros(N_mc1)], axis=1)
v2 = np.stack([r2_s * np.cos(th2_s), r2_s * np.sin(th2_s) * np.cos(phi_s), r2_s * np.sin(th2_s) * np.sin(phi_s)], axis=1)
c1[:, 0] = np.stack([-0.5 * R_s, np.zeros(N_mc1), np.zeros(N_mc1)], axis=1) + fK * v1
c1[:, 1] = np.stack([-0.5 * R_s, np.zeros(N_mc1), np.zeros(N_mc1)], axis=1) - fNa * v1
c1[:, 2] = np.stack([+0.5 * R_s, np.zeros(N_mc1), np.zeros(N_mc1)], axis=1) + fK * v2
c1[:, 3] = np.stack([+0.5 * R_s, np.zeros(N_mc1), np.zeros(N_mc1)], axis=1) - fNa * v2

r_kk = np.linalg.norm(c1[:, 1] - c1[:, 3], axis=1)
r_nn = np.linalg.norm(c1[:, 0] - c1[:, 2], axis=1)
r_kn1 = np.linalg.norm(c1[:, 1] - c1[:, 0], axis=1)
r_kn2 = np.linalg.norm(c1[:, 3] - c1[:, 2], axis=1)
r_kn3 = np.linalg.norm(c1[:, 1] - c1[:, 2], axis=1)
r_kn4 = np.linalg.norm(c1[:, 3] - c1[:, 0], axis=1)
rmin1 = np.minimum.reduce([r_kk, r_nn, r_kn1, r_kn2, r_kn3, r_kn4])
u1 = 0.5 * (r_kk + r_nn) / (r_kn1 + r_kn2) + 0.5 * (r_kk + r_nn) / (r_kn3 + r_kn4)
u2 = (r_kn4 + r_kn3) / (r_kn1 + r_kn2 + r_kn4 + r_kn3)
w1 = W_smooth_vec(u1, 1.0, 0.25) * W_smooth_vec(u2, 0.5, 1.0 / 16.0)
m1 = (rmin1 >= 3.5) & (w1 > 0.0)

es0_1, es1_1, et1_1 = dim_energies_batch(c1[m1])
G1, detI1, I1 = geom_factor_batch(R_s[m1], r1_s[m1], r2_s[m1], th1_s[m1], th2_s[m1], phi_s[m1], mu_NaK_au, mu_NaK_au, 0.5 * (m_Na + m_K39))
base1 = 2.0 * w1[m1] * G1
b1 = es0_1 < 0.0
term0_1 = np.where(b1, base1 * (es0_1**2), 0.0)
se1_0 = vol1 * np.sqrt(np.sum(term0_1**2)) / N_mc1

# Arrangement 2: Na2 + K2
N_mc2 = 100000
R_s2 = rng_mc.uniform(4.5, 22.0, N_mc2)
r1_s2 = rng_mc.uniform(4.0, 12.5, N_mc2)
r2_s2 = rng_mc.uniform(4.5, 13.0, N_mc2)
th1_s2 = rng_mc.uniform(0.0, np.pi, N_mc2)
th2_s2 = rng_mc.uniform(0.0, np.pi, N_mc2)
phi_s2 = rng_mc.uniform(0.0, 2.0 * np.pi, N_mc2)
vol2 = (22.0 - 4.5) * (12.5 - 4.0) * (13.0 - 4.5) * (np.pi**2) * (2.0 * np.pi)

c2 = np.zeros((N_mc2, 4, 3))
vna = np.stack([r1_s2 * np.cos(th1_s2), r1_s2 * np.sin(th1_s2), np.zeros(N_mc2)], axis=1)
vk = np.stack([r2_s2 * np.cos(th2_s2), r2_s2 * np.sin(th2_s2) * np.cos(phi_s2), r2_s2 * np.sin(th2_s2) * np.sin(phi_s2)], axis=1)
com_na = np.stack([-fK * R_s2, np.zeros(N_mc2), np.zeros(N_mc2)], axis=1)
com_k = np.stack([+fNa * R_s2, np.zeros(N_mc2), np.zeros(N_mc2)], axis=1)
c2[:, 0], c2[:, 2] = com_na + 0.5 * vna, com_na - 0.5 * vna
c2[:, 1], c2[:, 3] = com_k + 0.5 * vk, com_k - 0.5 * vk
r_kn1_2 = np.linalg.norm(c2[:, 1] - c2[:, 0], axis=1)
r_kn2_2 = np.linalg.norm(c2[:, 3] - c2[:, 2], axis=1)
r_kn3_2 = np.linalg.norm(c2[:, 1] - c2[:, 2], axis=1)
r_kn4_2 = np.linalg.norm(c2[:, 3] - c2[:, 0], axis=1)
rmin2 = np.minimum.reduce([r2_s2, r1_s2, r_kn1_2, r_kn2_2, r_kn3_2, r_kn4_2])
u1_2 = 0.5 * (r2_s2 + r1_s2) / (r_kn1_2 + r_kn2_2) + 0.5 * (r2_s2 + r1_s2) / (r_kn3_2 + r_kn4_2)
w2 = 1.0 - W_smooth_vec(u1_2, 1.0, 0.25)
m2 = (rmin2 >= 3.5) & (w2 > 0.0)

es0_2, es1_2, et1_2 = dim_energies_batch(c2[m2])
G2, detI2, I2 = geom_factor_batch(R_s2[m2], r1_s2[m2], r2_s2[m2], th1_s2[m2], th2_s2[m2], phi_s2[m2],
                                  0.5 * m_Na, 0.5 * m_K39, (2.0 * m_Na) * (2.0 * m_K39) / (2.0 * m_Na + 2.0 * m_K39))
base2 = w2[m2] * G2
b2 = es0_2 < 0.0
term0_2 = np.where(b2, base2 * (es0_2**2), 0.0)
se2_0 = vol2 * np.sqrt(np.sum(term0_2**2)) / N_mc2

# Exact I_rot weights for J-broken (M-conserved) and no-JM on BOTH arrangements:
ev1 = np.linalg.eigvalsh(I1[b1])
ev2 = np.linalg.eigvalsh(I2[b2])
inv_sr_Irot1 = inv_sqrt_Irot_exact(ev1)
inv_sr_Irot2 = inv_sqrt_Irot_exact(ev2)

W1_JM = pref_JM * (vol1 / N_mc1) * base1[b1] * ((-es0_1[b1]) ** 2)
W2_JM = pref_JM * (vol2 / N_mc2) * base2[b2] * ((-es0_2[b2]) ** 2)
W1_M = pref_M * (vol1 / N_mc1) * base1[b1] * np.sqrt(detI1[b1]) * inv_sr_Irot1 * ((-es0_1[b1]) ** 3)
W2_M = pref_M * (vol2 / N_mc2) * base2[b2] * np.sqrt(detI2[b2]) * inv_sr_Irot2 * ((-es0_2[b2]) ** 3)
W1_noJM = pref_noJM * (vol1 / N_mc1) * base1[b1] * np.sqrt(detI1[b1]) * ((-es0_1[b1]) ** 3.5)
W2_noJM = pref_noJM * (vol2 / N_mc2) * base2[b2] * np.sqrt(detI2[b2]) * ((-es0_2[b2]) ** 3.5)

rho_dim_0 = float(np.sum(W1_JM) + np.sum(W2_JM))
se_dim_0 = pref_JM * np.sqrt(se1_0**2 + se2_0**2)
rho_dim_M = float(np.sum(W1_M) + np.sum(W2_M))
rho_dim_noJM = float(np.sum(W1_noJM) + np.sum(W2_noJM))

rho_dim_s0e = pref_JM * (vol1 * np.sum(np.where(es0_1 < E_exc_au, base1 * (E_exc_au - es0_1) ** 2, 0.0)) / N_mc1
                         + vol2 * np.sum(np.where(es0_2 < E_exc_au, base2 * (E_exc_au - es0_2) ** 2, 0.0)) / N_mc2)
rho_dim_s1e = pref_JM * (vol1 * np.sum(np.where(es1_1 < E_exc_au, base1 * (E_exc_au - es1_1) ** 2, 0.0)) / N_mc1
                         + vol2 * np.sum(np.where(es1_2 < E_exc_au, base2 * (E_exc_au - es1_2) ** 2, 0.0)) / N_mc2)
rho_dim_t1e = pref_JM * (vol1 * np.sum(np.where(et1_1 < E_exc_au, base1 * (E_exc_au - et1_1) ** 2, 0.0)) / N_mc1
                         + vol2 * np.sum(np.where(et1_2 < E_exc_au, base2 * (E_exc_au - et1_2) ** 2, 0.0)) / N_mc2)
# Also check M-conserved excited S1 DOS on 6D DIM to verify J-breaking effect on rho_S0(0)/rho_S1(E_exc):
e1_ok1, e1_ok2 = es1_1 < E_exc_au, es1_2 < E_exc_au
ev1_e = np.linalg.eigvalsh(I1[e1_ok1])
ev2_e = np.linalg.eigvalsh(I2[e1_ok2])
rho_dim_s1e_M = float(
    pref_M * (vol1 / N_mc1) * np.sum(base1[e1_ok1] * np.sqrt(detI1[e1_ok1]) * inv_sqrt_Irot_exact(ev1_e) * ((E_exc_au - es1_1[e1_ok1]) ** 3))
    + pref_M * (vol2 / N_mc2) * np.sum(base2[e1_ok2] * np.sqrt(detI2[e1_ok2]) * inv_sqrt_Irot_exact(ev2_e) * ((E_exc_au - es1_2[e1_ok2]) ** 3))
)

tau_dim_us = 2.0 * np.pi * rho_dim_0 * H_AU_TO_US
se_tau_us = 2.0 * np.pi * se_dim_0 * H_AU_TO_US
assert 15.0 < tau_dim_us < 21.0

W_JM = np.concatenate([W1_JM, W2_JM])
W_M = np.concatenate([W1_M, W2_M])
W_noJM = np.concatenate([W1_noJM, W2_noJM])
R_all = np.concatenate([R_s[m1][b1], R_s2[m2][b2]])
rh_all = np.concatenate([hyperradius_batch(c1[m1][b1]), hyperradius_batch(c2[m2][b2])])
Vg_all = np.concatenate([es0_1[b1], es0_2[b2]]) * HARTREE_TO_CM1
dV_DIM_all = np.concatenate([es1_1[b1] - es0_1[b1], es1_2[b2] - es0_2[b2]]) * HARTREE_TO_CM1

print(f"\n[4D] 6D Christianen Phase-Space Integral on Na2K2 DIM PES (R <= 22 a0, exact App. A Eqs. A5-A6 I_rot):")
print(f"  J=0, E=0: rho_S0 = {rho_dim_0/HARTREE_TO_UK:.4f} uK^-1 -> tau_RRKM = {tau_dim_us:.2f} +/- {se_tau_us:.2f} us (Man et al. 2022: 18.5 us)")
print(f"  DOS enhancement under J-breaking: M-cons = {rho_dim_M/rho_dim_0:.0f}x (GP9: 17258x), no-JM = {rho_dim_noJM/rho_dim_0:.2e}x (GP9: 4.13e7x)")
print(f"  At E_exc = 9398.5 cm^-1: rho_S0(E_exc)/rho_S0(0) = {rho_dim_s0e/rho_dim_0:.1f}x, "
      f"rho_S1_DIM/rho_S0(0) = {rho_dim_s1e/rho_dim_0:.2f}x, rho_T1_DIM/rho_S0(0) = {rho_dim_t1e/rho_dim_0:.1f}x (per spin)")
print(f"  J-breaking effect on ground/excited DOS ratio [rho_S0(0)/rho_S1(E_exc)]_M / [...]_JM = {(rho_dim_M/rho_dim_s1e_M)/(rho_dim_0/rho_dim_s1e):.3f}x (decreases under J-breaking!)")
print(f"  Geometry shifts (both arrangements combined):")
for gname, garr in [("<R> (a0)", R_all), ("<rho_hyp> (a0)", rh_all), ("<Vg> (cm^-1)", Vg_all)]:
    v0 = float(np.sum(W_JM * garr) / np.sum(W_JM))
    v1 = float(np.sum(W_M * garr) / np.sum(W_M))
    v2 = float(np.sum(W_noJM * garr) / np.sum(W_noJM))
    print(f"    {gname:15s}: J-cons={v0:8.2f} -> M-cons={v1:8.2f} ({(v1-v0)/abs(v0)*100:+5.1f}%), no-JM={v2:8.2f} ({(v2-v0)/abs(v0)*100:+5.1f}%)")

# 4E. Actual 6D DIM S0 DOS logarithmic slope d ln(rho) / d ln(E - E_min)
print(f"\n[4E] 6D DIM S0 DOS Logarithmic Slope alpha(E) = d ln(rho_S0)/d ln(E - E_min) [E_min = {r_s0.fun:.1f} cm^-1]:")
Es_slope = [-2000.0, -1000.0, 0.0, 2000.0, 4500.0, 9398.5]
rhos_slope = []
for E_cm in Es_slope:
    E_au = E_cm * CM1_TO_HARTREE
    r1e = pref_JM * (vol1 / N_mc1) * np.sum(np.where(es0_1 < E_au, base1 * (E_au - es0_1) ** 2, 0.0))
    r2e = pref_JM * (vol2 / N_mc2) * np.sum(np.where(es0_2 < E_au, base2 * (E_au - es0_2) ** 2, 0.0))
    rhos_slope.append((r1e + r2e) / HARTREE_TO_UK)
for idx_s, E_cm in enumerate(Es_slope):
    dE_s = E_cm - r_s0.fun
    sl_txt = ""
    if idx_s > 0:
        sl = np.log(rhos_slope[idx_s] / rhos_slope[idx_s - 1]) / np.log(dE_s / (Es_slope[idx_s - 1] - r_s0.fun))
        sl_txt = f" | local slope = {sl:.2f}"
    print(f"  E = {E_cm:+7.1f} cm^-1 (dE = {dE_s:7.1f}): rho_S0(J=0) = {rhos_slope[idx_s]:9.4g} uK^-1{sl_txt}")

# 4F. EXPLICIT 6D Monte Carlo calculation of k_I(J-broken) / k_I(J-conserved) at 1064 nm & 1550 nm
print(f"\n[4F] Explicit 6D Monte Carlo Calculation of J-Breaking Shift on k_I (sigma_smooth = 300 cm^-1):")
mu2_const = np.ones_like(R_all)
mu2_chr = 4.0 + 12.83 / (1.0 + np.exp(-(R_all - 9.8) / 0.9))
mu2_steep = 3.0 + 30.0 / (1.0 + np.exp(-(R_all - 10.0) / 0.6))
Ve_rad_1 = 12137.0 + 12000.0 * (np.exp(-2.0 * 0.32 * (R_all - 9.2)) - 2.0 * np.exp(-0.32 * (R_all - 9.2)))
Ve_rad_2 = 12137.0 + 9500.0 * (np.exp(-2.0 * 0.34 * (R_all - 8.6)) - 2.0 * np.exp(-0.34 * (R_all - 8.6)))
Ve_rad_3 = 12137.0 + 7500.0 * (np.exp(-2.0 * 0.36 * (R_all - 8.5)) - 2.0 * np.exp(-0.36 * (R_all - 8.5)))

jb_models = [
    ("1. Raw 6D DIM (S1-S0), const TDM",           [dV_DIM_all], mu2_const),
    ("2. Raw 6D DIM (S1-S0), Christianen TDM(R)",  [dV_DIM_all], mu2_chr),
    ("3. 6D scaled well (12137+1.91*Vg), const",   [12137.0 + 1.91 * Vg_all], mu2_const),
    ("4. 6D scaled well (12137+1.91*Vg), Chr TDM", [12137.0 + 1.91 * Vg_all], mu2_chr),
    ("5. 6D 3-state (S1+S2+S3)-Vg_DIM, Chr TDM",   [Ve_rad_1 - Vg_all, Ve_rad_2 - Vg_all, Ve_rad_3 - Vg_all], mu2_chr),
    ("6. 6D 3-state (S1+S2+S3)-Vg_DIM, steep TDM", [Ve_rad_1 - Vg_all, Ve_rad_2 - Vg_all, Ve_rad_3 - Vg_all], mu2_steep),
    ("7. 6D single-S1 radial-Vg_DIM, Chr TDM",     [Ve_rad_1 - Vg_all], mu2_chr),
    ("8. 6D single-S1 radial-Vg_DIM, steep TDM",   [Ve_rad_1 - Vg_all], mu2_steep),
]
sigma_jb = 300.0
for wl_txt, hw in [("1064 nm (9398.5 cm^-1)", 9398.5), ("1550 nm (6451.6 cm^-1)", 6451.6)]:
    print(f"  Wavelength = {wl_txt}:")
    print(f"    {'6D Model':44s} | {'kI(M)/kI(JM)':>12} {'shift%':>8} | {'kI(noJM)/kI(JM)':>15} {'shift%':>8}")
    for mname, dV_list, mu2 in jb_models:
        kern = sum(np.exp(-0.5 * ((dV - hw) / sigma_jb) ** 2) for dV in dV_list)
        obs = mu2 * kern
        k_JM = float(np.sum(W_JM * obs) / np.sum(W_JM))
        k_M = float(np.sum(W_M * obs) / np.sum(W_M))
        k_noJM = float(np.sum(W_noJM * obs) / np.sum(W_noJM))
        rM, rN = k_M / k_JM, k_noJM / k_JM
        print(f"    {mname:44s} | {rM:12.4f} {(rM-1)*100:+7.1f}% | {rN:15.4f} {(rN-1)*100:+7.1f}%")
        if hw == 9398.5:
            assert 0.5 < rM < 1.25  # order-tens-of-percent shift, never order-of-magnitude!


# =============================================================================
# SECTION 5: Calibrated Excited-State DOS Sensitivity, Discrete-Line RMT Error,
#            Wavelength Crossover, Rabi Saturation, & Experimental Benchmarks
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 5: EXCITED DOS SENSITIVITY, WAVELENGTH CROSSOVER & BENCHMARKS")
print("=" * 80)

# 5A. Einstein-A NIST cross-check & Na2K2** spontaneous emission rates
A_K4p = einstein_A_s(768.0, 8.415)
print(f"\n[5A] Einstein-A Cross-Check on K(4p -> 4s): lambda=768 nm, mu^2=8.415 (ea0)^2 -> "
      f"A={A_K4p/1e6:.2f} MHz, tau={1e9/A_K4p:.2f} ns, Gamma/2pi={A_K4p/(2*np.pi*1e6):.2f} MHz (NIST: 26.4-26.7 ns)")
assert abs(1e9 / A_K4p - 26.55) < 0.25

Gamma_rad_lo = einstein_A_s(1250.0, 4.0)    # 4.15 MHz
Gamma_rad_nom = einstein_A_s(1064.0, 8.4)   # 14.13 MHz
Gamma_rad_hi = einstein_A_s(1000.0, 17.0)   # 34.44 MHz
print(f"  Na2K2** pure-singlet radiative rate range:")
print(f"    Low  (1250 nm,  4.0 (ea0)^2): A = {Gamma_rad_lo/1e6:5.2f} MHz (tau={1e9/Gamma_rad_lo:5.1f} ns, G/2pi={Gamma_rad_lo/(2*np.pi*1e6):.2f} MHz)")
print(f"    Nom  (1064 nm,  8.4 (ea0)^2): A = {Gamma_rad_nom/1e6:5.2f} MHz (tau={1e9/Gamma_rad_nom:5.1f} ns, G/2pi={Gamma_rad_nom/(2*np.pi*1e6):.2f} MHz)")
print(f"    High (1000 nm, 17.0 (ea0)^2): A = {Gamma_rad_hi/1e6:5.2f} MHz (tau={1e9/Gamma_rad_hi:5.1f} ns, G/2pi={Gamma_rad_hi/(2*np.pi*1e6):.2f} MHz)")

# 5B. Calibrated 6D excited-state DOS & overlap parameter eta across offsets, alpha, and Gamma_rad
rho_S0_J0_0 = 0.124   # uK^-1 (Christianen PRA 2019 GP9)
rho_S0_J1_0 = 0.372   # uK^-1
De_S0 = 4534.0        # cm^-1


def rho_scaled_uK(DeltaE_cm1, J_factor=3.0, alpha=4.2):
    return 0.0 if DeltaE_cm1 <= 0.0 else rho_S0_J0_0 * J_factor * ((DeltaE_cm1 / De_S0) ** alpha)


print("\n[5B] Calibrated 6D Excited-State DOS & Overlap Parameter eta_rad (J_f=1, alpha=4.2 [3.5..4.8]):")
print("  Note: Conservative nominal offsets (+137, +3500, +5500 cm^-1; Fig. 1 C2h cut minima are +1100, +4000, +5800) vs Fig. 3 onset-bounded (+137, +2600, +3000):")
for wl_name, hw, gam_rad_MHz in [("1064 nm", 9398.5, Gamma_rad_nom / (2 * np.pi * 1e6)),
                                  ("1550 nm", 6451.6, 1.30),
                                  ("10 um",   1000.0, 0.22)]:
    print(f"  {wl_name} (hw={hw:.1f} cm^-1, nominal Gamma_rad/2pi={gam_rad_MHz:.2f} MHz):")
    for st_name, Vmin in [("S1 (+137)", 137.0), ("S2 (+3500 nom)", 3500.0), ("S2 (+2600 Fig3)", 2600.0),
                          ("S3 (+5500 nom)", 5500.0), ("S3 (+3000 Fig3)", 3000.0)]:
        dE = hw - Vmin
        if dE <= 0.0:
            print(f"    {st_name:16s}: CLOSED")
            continue
        r_nom = rho_scaled_uK(dE, 3.0, 4.2)
        r_lo, r_hi = sorted([rho_scaled_uK(dE, 3.0, 3.5), rho_scaled_uK(dE, 3.0, 4.8)])
        d_kHz = UK_TO_HZ / (r_nom * 1e3)
        eta_nom = (gam_rad_MHz * 1e3) / d_kHz
        eta_lo = (gam_rad_MHz * 1e3) / (UK_TO_HZ / (r_lo * 1e3))
        eta_hi = (gam_rad_MHz * 1e3) / (UK_TO_HZ / (r_hi * 1e3))
        print(f"    {st_name:16s}: rho={r_nom:8.4g} [{r_lo:.3g}..{r_hi:.3g}] uK^-1, d/h={d_kHz:9.3g} kHz, "
              f"eta_rad={eta_nom:8.3g} [{eta_lo:.2g}..{eta_hi:.2g}]")

# Discrete-line RMT Std(R) at 1064 nm across full (Gamma_rad, rho_S_exc) and dissociation ranges:
print("\n  1064 nm CI-mixed total singlet discrete-line Std(R) across radiative-floor & broadened regimes:")
for label, rS_val, G_s in [
    ("Nominal radiative floor (Gamma_rad=14.13 MHz, rho_S=8.79)",    8.79,  Gamma_rad_nom),
    ("Min width, nominal DOS (Gamma_rad=4.15 MHz, rho_S=8.79)",      8.79,  Gamma_rad_lo),
    ("Min width, conservative S1-only (Gamma_rad=4.15, rho_S=4.53)", 4.53,  Gamma_rad_lo),
    ("High width, Fig.3 a=4.2 (Gamma_rad=34.4 MHz, rho_S=11.09)",    11.09, Gamma_rad_hi),
    ("Max width, Fig.3 a=4.8 (Gamma_rad=34.4 MHz, rho_S=16.01)",     16.01, Gamma_rad_hi),
    ("Scenario 5 broadened (Gamma/2pi=65 MHz, rho_S=8.79)",          8.79,  2 * np.pi * 65.1e6),
    ("Scenario 3 broadened (Gamma/2pi=1.45 GHz, rho_S=8.79)",        8.79,  2 * np.pi * 1449e6),
]:
    eta_v = (G_s / (2.0 * np.pi)) / (UK_TO_HZ / rS_val)
    std_v = np.sqrt(var_goe_exact(eta_v, 3.0)) if eta_v < 200 else np.sqrt(2.0 / (np.pi * eta_v) + 1.0 / (np.pi**2 * eta_v**2))
    print(f"    {label:62s}: eta={eta_v:9.1f}, Std(R)={std_v*100:5.2f}%")

# 5C. Single-line Rabi saturation check (including min Gamma_rad=4.15 MHz) & Experimental benchmarks
print("\n[5C] Linear-Response Rabi Saturation Check (I = 10 kW/cm^2) & Experimental Benchmarks:")
I_typ = 1e4  # W/cm^2
for label, kI, dh_Hz, Gam_Hz in [
    ("1064 nm (min rad, low DOS)", 452.0, UK_TO_HZ / 4.53, Gamma_rad_lo / (2 * np.pi)),
    ("1064 nm (min rad 4.15 MHz)", 452.0, UK_TO_HZ / 8.79, Gamma_rad_lo / (2 * np.pi)),
    ("1064 nm (nom rad 14.1 MHz)", 452.0, UK_TO_HZ / 8.79, Gamma_rad_nom / (2 * np.pi)),
    ("1064 nm (dissoc 1 GHz)",     452.0, UK_TO_HZ / 8.79, 1.0e9),
    ("1550 nm (radiative floor)",   89.2, 13.9e3, 1.30e6),
    ("10 um   (radiative floor)",  0.016, 59.5e6, 0.22e6),
]:
    Om_rms = 2.0 * np.sqrt(kI * I_typ * dh_Hz)
    s_sat = 2.0 * (Om_rms**2) / ((2.0 * np.pi * Gam_Hz) ** 2)
    print(f"  {label:27s}: Omega_rms/2pi={Om_rms/(2*np.pi*1e3):6.2f} kHz, eta={Gam_Hz/dh_Hz:8.3g}, "
          f"s_sat={s_sat:9.2e}, I_Rabi={I_typ/s_sat:9.2e} W/cm^2")

I_s_J0 = 1.0 / (452.0 * 5.96e-6)
I_s_J1 = 1.0 / (452.0 * 18.0e-6)
cao_w = np.array([0.90, 0.71, 2.5, 0.04, 0.15, 0.29, 1.3, 2.1, 1.0])
eta_cao_lo, eta_cao_hi = float(cao_w.min() / (29.979 / 1.0)), float(cao_w.max() / (29.979 / 4.0))
print(f"  NaK+NaK RRKM saturation intensities (1064 nm): I_s(J=0) = {I_s_J0:.1f} W/cm^2, I_s(J=1) = {I_s_J1:.1f} W/cm^2")
print(f"  Cao et al. (PRL 2024, NaK+K 1558/1583 nm): d/h = 7.49-29.98 GHz, Gamma/2pi = 0.04-2.50 GHz -> eta = {eta_cao_lo:.4f}..{eta_cao_hi:.3f} << 1")
assert eta_cao_hi < 0.4


# =============================================================================
# SECTION 6: Open-Channel Counts, Spin-Orbit Scrambling Sensitivity,
#            Conditional 3-Reservoir Master-Equation Branching, &
#            Full-Range 3D Detailed-Balance Recovery Bound
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 6: OPEN CHANNELS, CONDITIONAL BRANCHING & FULL-RANGE RECOVERY BOUND")
print("=" * 80)

mNa_kg, mK_kg = 22.989769 * AMU, 38.963707 * AMU


def B_rot_cm1(mu_kg, r_ang):
    return HBAR**2 / (2.0 * mu_kg * (r_ang * 1e-10) ** 2) / CM1_TO_J


DIMERS = {
    "NaK_X": (5273.62, 124.0, B_rot_cm1(mNa_kg * mK_kg / (mNa_kg + mK_kg), 3.50), False),
    "NaK_a": (207.8,   22.9,  B_rot_cm1(mNa_kg * mK_kg / (mNa_kg + mK_kg), 5.45), False),
    "Na2_X": (6022.03, 159.1, B_rot_cm1(mNa_kg / 2.0, 3.08), True),
    "Na2_a": (173.0,   24.8,  B_rot_cm1(mNa_kg / 2.0, 5.14), True),
    "K2_X":  (4450.91, 92.4,  B_rot_cm1(mK_kg / 2.0,  3.92), True),
    "K2_a":  (255.0,   21.2,  B_rot_cm1(mK_kg / 2.0,  5.73), True),
}


def dimer_levels(key, E_max):
    De, we, Be, _ = DIMERS[key]
    wexe = we**2 / (4.0 * De)
    zpe = 0.5 * we - 0.25 * wexe
    D0 = De - zpe
    E_cap = min(D0, E_max)
    Es, js = [], []
    v = 0
    while True:
        Ev = we * (v + 0.5) - wexe * (v + 0.5) ** 2 - zpe
        if v > 0 and Ev <= (we * (v - 0.5) - wexe * (v - 0.5) ** 2 - zpe):
            break
        if Ev > E_cap:
            break
        Bv = Be * max(0.3, 1.0 - 0.5 * (Ev / D0))
        jm = int(np.floor((-1.0 + np.sqrt(1.0 + 4.0 * max(E_cap - Ev, 0.0) / Bv)) / 2.0))
        jv = np.arange(0, jm + 1)
        Evj = Ev + Bv * jv * (jv + 1)
        ok = Evj <= E_cap
        Es.append(Evj[ok])
        js.append(jv[ok])
        v += 1
    return (np.concatenate(Es), np.concatenate(js)) if Es else (np.array([]), np.array([]))


def count_dimer_dimer(key1, key2, E_avail, C6_au, mu_kg, N_mech=1, identical=False):
    E1, j1 = dimer_levels(key1, E_avail)
    E2, j2 = dimer_levels(key2, E_avail)
    C6_SI = C6_au * HARTREE_J * (A0**6)
    coeff_L2 = (2.0 * mu_kg / HBAR**2) * ((1.5 * np.sqrt(3.0) * np.sqrt(C6_SI) * CM1_TO_J) ** (2.0 / 3.0))
    sym = (0.5 if DIMERS[key1][3] else 1.0) * (0.5 if DIMERS[key2][3] else 1.0) * (0.5 if identical else 1.0)

    def compress(Ea, ja, dE=40.0, dj=10):
        if len(Ea) < 800:
            return Ea, ja.astype(float), np.ones(len(Ea))
        keys = np.floor(Ea / dE).astype(int) * 10000 + np.floor(ja / dj).astype(int)
        _, inv = np.unique(keys, return_inverse=True)
        cnt = np.bincount(inv).astype(float)
        return np.bincount(inv, weights=Ea) / cnt, np.bincount(inv, weights=ja) / cnt, cnt

    e1, j1c, w1 = compress(E1, j1)
    e2, j2c, w2 = compress(E2, j2)
    Ek_mat = E_avail - (e1[:, None] + e2[None, :])
    m = Ek_mat > 0.0
    if not np.any(m):
        return 0.0
    Ek = Ek_mat[m]
    J1 = np.broadcast_to(j1c[:, None], Ek_mat.shape)[m]
    J2 = np.broadcast_to(j2c[None, :], Ek_mat.shape)[m]
    W = (w1[:, None] * w2[None, :])[m]
    L_max = np.floor((-1.0 + np.sqrt(1.0 + 4.0 * coeff_L2 * (Ek ** (2.0 / 3.0)))) / 2.0)
    n_j12 = np.maximum(0.0, np.minimum(J1 + J2, L_max) - np.abs(J1 - J2) + 1.0)
    return sym * float(np.sum(W * 0.5 * (2 * N_mech + 1) * n_j12))


def trimer_ABC(masses_kg, coords_ang):
    r = np.array(coords_ang) * 1e-10
    com = np.sum(masses_kg[:, None] * r, axis=0) / np.sum(masses_kg)
    r = r - com
    I = sum(m * (np.dot(ri, ri) * np.eye(3) - np.outer(ri, ri)) for m, ri in zip(masses_kg, r))
    return HBAR**2 / (2.0 * np.sort(linalg.eigvalsh(I))) / CM1_TO_J


ABC_Na2K = trimer_ABC(np.array([mNa_kg, mNa_kg, mK_kg]), [[0, 0, 0], [3.9, 0, 0], [1.95, np.sqrt(3.7**2 - 1.95**2), 0]])
th_k2 = np.radians(58.79)
ABC_NaK2 = trimer_ABC(np.array([mNa_kg, mK_kg, mK_kg]),
                      [[0, 0, 0], [7.06 * BOHR_TO_ANG, 0, 0],
                       [8.41 * BOHR_TO_ANG * np.cos(th_k2), 8.41 * BOHR_TO_ANG * np.sin(th_k2), 0]])


def count_trimer_atom(ABC, vib_freqs, E_avail, E_tr_diss, C6_au, mu_kg, N_mech=1, sigma=2):
    A, B, C = ABC
    B_bar = np.sqrt(B * C)
    C6_SI = C6_au * HARTREE_J * (A0**6)
    coeff_L2 = (2.0 * mu_kg / HBAR**2) * ((1.5 * np.sqrt(3.0) * np.sqrt(C6_SI) * CM1_TO_J) ** (2.0 / 3.0))
    dE_b = 5.0
    n_b = int(np.ceil(E_avail / dE_b)) + 1
    vh = np.zeros(n_b)
    vh[0] = 1.0
    for w in vib_freqs:
        st = max(1, int(round(w / dE_b)))
        for k in range(st, n_b):
            vh[k] += vh[k - st]
    rE, rj = [], []
    for j in range(400):
        E0 = B_bar * j * (j + 1)
        if E0 > E_avail:
            break
        Km = min(j, int(np.floor(np.sqrt(max(E_avail - E0, 0.0) / max(A - B_bar, 1e-6)))))
        Ks = np.arange(-Km, Km + 1)
        rE.append(E0 + (A - B_bar) * Ks**2)
        rj.append(np.full_like(Ks, j))
    rot_E, rot_j = np.concatenate(rE), np.concatenate(rj)
    dEc = 25.0
    nc = int(np.ceil(E_avail / dEc))
    vc = np.zeros(nc)
    for k in range(n_b):
        vc[min(int(k * dE_b / dEc), nc - 1)] += vh[k]
    Nb, Nt_c = 0.0, 0.0
    fac = (2 * N_mech + 1) / (2.0 * sigma)
    for iv in range(nc):
        if vc[iv] == 0:
            continue
        Ev = (iv + 0.5) * dEc
        E_rem = E_avail - Ev
        if E_rem <= 0:
            continue
        m = rot_E < E_rem
        if not np.any(m):
            continue
        Er, jr = rot_E[m], rot_j[m]
        L_max = (-1.0 + np.sqrt(1.0 + 4.0 * coeff_L2 * ((E_rem - Er) ** (2.0 / 3.0)))) / 2.0
        ok = jr <= (L_max + N_mech)
        Nt_c += vc[iv] * np.sum(ok) * fac
        Nb += vc[iv] * np.sum(ok & ((Ev + Er) <= E_tr_diss)) * fac
    return Nb, Nt_c


E_exc = 9398.5
mu_NaK_NaK = (mNa_kg + mK_kg) / 2.0
mu_Na2_K2 = (2 * mNa_kg) * (2 * mK_kg) / (2 * mNa_kg + 2 * mK_kg)
mu_Na2K_K = (2 * mNa_kg + mK_kg) * mK_kg / (2 * mNa_kg + 2 * mK_kg)
mu_NaK2_Na = (mNa_kg + 2 * mK_kg) * mNa_kg / (2 * mNa_kg + 2 * mK_kg)
vib_NaK2, vib_Na2K, ANHAR = (95.0, 65.0, 43.0), (112.0, 77.0, 51.0), 2.0

N_E1_b, _ = count_trimer_atom(ABC_Na2K, vib_Na2K, E_exc - 3200.0, 4481.0 - 3200.0, 8000.0, mu_Na2K_K, 1, 2)
N_E2_b, _ = count_trimer_atom(ABC_NaK2, vib_NaK2, E_exc - 4114.0, 5212.0 - 4114.0, 8000.0, mu_NaK2_Na, 1, 2)
N_E3_b, _ = count_trimer_atom(ABC_NaK2, vib_NaK2, E_exc - 8712.0, 686.5, 8000.0, mu_NaK2_Na, 1, 2)
N_S1_bound = ANHAR * (N_E1_b + N_E2_b + N_E3_b)

N_T5 = sum(count_dimer_dimer("Na2_X", "K2_a", E_exc - 4236.0, 8000.0, mu_Na2_K2, Nm, False) for Nm in (0, 1, 2))
N_T6 = sum(count_dimer_dimer("NaK_X", "NaK_a", E_exc - 5015.5, 8000.0, mu_NaK_NaK, Nm, False) for Nm in (0, 1, 2))
N_T7 = sum(count_dimer_dimer("Na2_a", "K2_X", E_exc - 5858.0, 8000.0, mu_Na2_K2, Nm, False) for Nm in (0, 1, 2))
N_T_dim = N_T5 + N_T6 + N_T7

N_T1_raw, _ = count_trimer_atom(ABC_Na2K, vib_Na2K, E_exc - 2611.0, 4481.0 - 2611.0, 8000.0, mu_Na2K_K, 1, 2)
N_T2_raw, _ = count_trimer_atom(ABC_NaK2, vib_NaK2, E_exc - 3262.0, 5212.0 - 3262.0, 8000.0, mu_NaK2_Na, 1, 2)
N_T1_b, N_T2_b = 3.0 * ANHAR * N_T1_raw, 3.0 * ANHAR * N_T2_raw
N_T3_b, N_T4_b = 3.0 * ANHAR * N_E1_b, 3.0 * ANHAR * N_E2_b
N_T_tri = N_T1_b + N_T2_b + N_T3_b + N_T4_b

N_G1 = count_dimer_dimer("NaK_X", "NaK_X", E_exc, 8500.0, mu_NaK_NaK, 1, True)
N_G2 = count_dimer_dimer("Na2_X", "K2_X", E_exc - 76.0, 8500.0, mu_Na2_K2, 1, False)
N_G3, N_G4 = N_T1_b / 3.0, N_T2_b / 3.0
N_S0_tot = N_G1 + N_G2 + N_G3 + N_G4

def rho_S_exc_model(alpha, V1, V2, V3, Jfac=3.0):
    return (rho_scaled_uK(E_exc - V1, Jfac, alpha)
            + rho_scaled_uK(E_exc - V2, Jfac, alpha)
            + rho_scaled_uK(E_exc - V3, Jfac, alpha))

rho_S_lo_uK = rho_S_exc_model(3.5, 137.0, 99999.0, 99999.0)   # 4.53 uK^-1 (conservative S1-only, alpha=3.5)
rho_S_nom_uK = rho_S_exc_model(4.2, 137.0, 3500.0, 5500.0)    # 8.79 uK^-1 (nominal C2h cut, alpha=4.2)
rho_S_fig3_uK = rho_S_exc_model(4.2, 137.0, 2600.0, 3000.0)   # 11.09 uK^-1 (Fig. 3 onset-bounded, alpha=4.2)
rho_S_hi_uK = rho_S_exc_model(4.8, 137.0, 2600.0, 3000.0)     # 16.01 uK^-1 (Fig. 3 onset-bounded, alpha=4.8)
rho_T_nom_uK = 4.5 * rho_S_nom_uK
rho_S0_exc_uK = rho_scaled_uK(E_exc + 4534.0, 3.0, 4.2)
tau1_S = rho_S_nom_uK / UK_TO_HZ

N_rad_eff_nom = tau1_S * Gamma_rad_nom
N_rad_eff_min = (rho_S_lo_uK / UK_TO_HZ) * Gamma_rad_lo
N_rad_eff_max = (rho_S_hi_uK / UK_TO_HZ) * Gamma_rad_hi
print(f"\n[6A] Open Quantum Channel Counts (Rovibrational + Centrifugal Capture, J_f=1, E_exc=9398.5 cm^-1) vs Effective Radiative Count:")
print(f"  rho_S_exc(J_f=1) range: nominal={rho_S_nom_uK:.2f} uK^-1 [S1-only a=3.5: {rho_S_lo_uK:.2f} .. Fig.3 a=4.8: {rho_S_hi_uK:.2f}]")
print(f"  N_rad^eff = 2*pi*hbar*rho_S*Gamma_rad = {N_rad_eff_nom:.2e} (full Gamma_rad x rho_S range: {N_rad_eff_min:.2e}..{N_rad_eff_max:.2e})")
print(f"  Singlet S=0 bound trimer+atom (E1+E2+E3):      N_S1 = {N_S1_bound:.2e} ({N_S1_bound/N_rad_eff_nom:.0f}x nom N_rad^eff)")
print(f"  Triplet S=1 dimers (T5={N_T5:.2e}, T6={N_T6:.2e}, T7={N_T7:.2e}): N_Tdim = {N_T_dim:.2e} ({N_T_dim/N_rad_eff_nom:.0f}x)")
print(f"  Triplet S=1 bound trimers (T1..T4):            N_Ttri = {N_T_tri:.2e} ({N_T_tri/N_rad_eff_nom:.0f}x)")
print(f"  Ground S0 hot channels (G1={N_G1:.2e}, G2={N_G2:.2e}, G3+G4={N_G3+N_G4:.2e}): N_S0 = {N_S0_tot:.2e}")
print(f"  S0 statistical branching (given IC to S0): NaK+NaK={N_G1/N_S0_tot:.3f}, Na2+K2={N_G2/N_S0_tot:.3f}, trimers={(N_G3+N_G4)/N_S0_tot:.3f}")

# 6B. Spin-orbit ISC rate & scrambling parameter Omega_SO across rho_T/rho_S in [3, 30] and rho_S in [4.53, 16.01]
print("\n[6B] Spin-Orbit ISC Rate & Scrambling Parameter Omega_SO (DeltaE_band=5000 cm^-1, rho_T/rho_S in [3, 30], rho_S in [4.53, 16.01]):")
for H_so in (1.6, 5.0, 16.33, 25.0):
    G_isc = 4.0 * (np.pi**2) * C_CM * (H_so**2) / 5000.0
    Om_nom = np.sqrt(G_isc * (4.5 * rho_S_nom_uK / UK_TO_HZ) / (4.0 * np.pi**2))
    Om_lo = np.sqrt(G_isc * (3.0 * rho_S_lo_uK / UK_TO_HZ) / (4.0 * np.pi**2))
    Om_hi = np.sqrt(G_isc * (30.0 * rho_S_hi_uK / UK_TO_HZ) / (4.0 * np.pi**2))
    print(f"  |H_SO|={H_so:5.2f} cm^-1 -> Gamma_ISC={G_isc:.2e} s^-1 (tau={1e12/G_isc:6.1f} ps), "
          f"Gamma_ISC/Gamma_rad_nom={G_isc/Gamma_rad_nom:7.1f}, Omega_SO={Om_nom:6.1f} [range {Om_lo:5.1f}..{Om_hi:7.1f}]")
    assert Om_lo > 95.0

# 6C. Coupled 3-Reservoir Master Equation: Exact rho_T/rho_S0 Invariance + Full Conditional Scenario Sensitivity
def solve_master(gr, N_S_eff, gisc, gic, N_Td_eff, N_Tt_eff, N_S0_eff, rho_S_uK, rho_T_uK, rho_S0_uK):
    tS, tT, t0 = rho_S_uK / UK_TO_HZ, rho_T_uK / UK_TO_HZ, rho_S0_uK / UK_TO_HZ
    gsd = N_S_eff / tS
    gtd, gtt = N_Td_eff / tT, N_Tt_eff / tT
    gs0 = N_S0_eff / t0
    gisc_r = gisc * (rho_S_uK / rho_T_uK)
    gic_r = gic * (rho_S_uK / rho_S0_uK)
    K = np.array([
        [-(gr + gsd + gisc + gic), gisc_r, gic_r],
        [gisc, -(gtd + gtt + gisc_r), 0.0],
        [gic, 0.0, -(gs0 + gic_r)],
    ])
    TS, TT, T0 = linalg.solve(-K, np.array([1.0, 0.0, 0.0]))
    B = np.array([gr * TS, gsd * TS, gtd * TT, gtt * TT, gs0 * T0])
    assert abs(np.sum(B) - 1.0) < 1e-12
    return B, TS + TT


B_ref, _ = solve_master(Gamma_rad_nom, 0.05 * N_S1_bound, 5.92e9, 1e9, N_T_dim, N_T_tri, N_S0_tot, rho_S_nom_uK, rho_T_nom_uK, rho_S0_exc_uK)
B_alt, _ = solve_master(Gamma_rad_nom, 0.05 * N_S1_bound, 5.92e9, 1e9, N_T_dim, N_T_tri, N_S0_tot, rho_S_nom_uK, 20.0 * rho_T_nom_uK, 50.0 * rho_S0_exc_uK)
assert np.max(np.abs(B_ref - B_alt)) < 1e-14
print(f"\n[6C] Exact rho_T & rho_S0 Algebraic Invariance of Branching Fractions Verified: max diff = {np.max(np.abs(B_ref-B_alt)):.2e}")
print("  Conditional Scenario Estimates (B_rad range swept over Gamma_rad in [4.15,34.4] MHz & rho_S in [4.53,16.01] uK^-1; tau over rho_T/rho_S in [3,30]):")
print(f"  {'Scenario':50s} | {'B_rad(nom) [min..max]':>21} | {'B_S1tr':>6} {'B_Tdim':>6} {'B_Ttri':>6} {'B_S0ic':>6} | {'tau_nom [rT/rS=3..30] ns':>25}")
print("  " + "-" * 133)
scenarios = [
    ("1. Barrierless nominal (fS=fT=1, H=16.3, IC=1e10)",   1.0,  6.31e10, 1.0e10, 1.0),
    ("2. Barrierless weak IC (fS=fT=1, H=16.3, IC=1e8)",    1.0,  6.31e10, 1.0e8,  1.0),
    ("3. Barriered S1 (fS=0.05, fT=1, H=5.0, IC=1e9)",      0.05, 5.92e9,  1.0e9,  1.0),
    ("4. High barriers (fS=fT=0.01, H=5.0, IC=1e8)",        0.01, 5.92e9,  1.0e8,  0.01),
    ("5. Extreme suppression (fS=fT=1e-3, H=1.6, IC=1e7)",  1e-3, 6.06e8,  1.0e7,  1e-3),
    ("6. Deeply trapped (fS=fT=1e-5, H=1.6, IC=1e6)",       1e-5, 6.06e8,  1.0e6,  1e-5),
    ("7. Fully blocked dissoc+IC (fS=fT=0, IC=0)",          0.0,  6.06e8,  0.0,    0.0),
]
scen_taus = []
for name, fS, gisc, gic, fT in scenarios:
    B, tau_e = solve_master(Gamma_rad_nom, fS * N_S1_bound, gisc, gic, fT * N_T_dim, fT * N_T_tri, N_S0_tot,
                            rho_S_nom_uK, rho_T_nom_uK, rho_S0_exc_uK)
    scen_taus.append((name, tau_e))
    brs = []
    for gr in (Gamma_rad_lo, Gamma_rad_nom, Gamma_rad_hi):
        for rS in (rho_S_lo_uK, rho_S_nom_uK, rho_S_fig3_uK, rho_S_hi_uK):
            Bv, _ = solve_master(gr, fS * N_S1_bound, gisc, gic, fT * N_T_dim, fT * N_T_tri, N_S0_tot, rS, 4.5 * rS, rho_S0_exc_uK)
            brs.append(Bv[0])
    _, t3 = solve_master(Gamma_rad_nom, fS * N_S1_bound, gisc, gic, fT * N_T_dim, fT * N_T_tri, N_S0_tot, rho_S_nom_uK, 3.0 * rho_S_nom_uK, rho_S0_exc_uK)
    _, t30 = solve_master(Gamma_rad_nom, fS * N_S1_bound, gisc, gic, fT * N_T_dim, fT * N_T_tri, N_S0_tot, rho_S_nom_uK, 30.0 * rho_S_nom_uK, rho_S0_exc_uK)
    t3_ns, t30_ns = t3 * 1e9, t30 * 1e9
    t_rng_str = f"[{t3_ns:5.3f}..{t30_ns:5.3f}]" if t30_ns < 1.0 else f"[{t3_ns:6.2f}..{t30_ns:7.2f}]"
    print(f"  {name:50s} | {B[0]:6.4f} [{min(brs):.4f}..{max(brs):.4f}] | {B[1]:6.3f} {B[2]:6.3f} {B[3]:6.3f} {B[4]:6.3f} | "
          f"{tau_e*1e9:7.3f} {t_rng_str:>17s}")

# Master-equation algebraic threshold for B_rad < 0.03: N_nonrad^eff > (97/3) * N_rad^eff
thresh_fac = 97.0 / 3.0
print(f"  Master-equation threshold for B_rad < 0.03: N_nonrad^eff > (97/3)*N_rad^eff = {thresh_fac*N_rad_eff_nom:.2e} "
      f"(range {thresh_fac*N_rad_eff_min:.2e}..{thresh_fac*N_rad_eff_max:.2e}; assuming fast ISC N_ISC^eff >> N_nonrad^eff, "
      f"f_T > {thresh_fac*N_rad_eff_nom/(N_T_dim+N_T_tri):.2e} nom, or > {thresh_fac*N_rad_eff_max/(N_T_dim+N_T_tri):.2e} worst-case).")

# 6D. Model-Dependent 3D Detailed-Balance Recovery Probability P_rec over FULL Input Parameter Ranges
print(f"\n[6D] Model-Dependent 3D Wigner-Eckart Detailed-Balance Recovery Probability P_rec (U_trap = 10 uK):")
omega_1064 = 2.0 * np.pi * C_LIGHT / 1064e-9
N_trap_J0 = rho_S0_J0_0 * 10.0  # 1.24
N_trap_J1 = rho_S0_J1_0 * 10.0  # 3.72 (number of J_i=1 multiplets; sum over M_i is inside A_nu_i)

# Verify exact cancellation of spin-orbit dilution factor f_sing = rho_S/(rho_S+rho_T) at radiative floor:
for rTrS in (0.0, 3.0, 4.5, 30.0):
    f_sing = 1.0 / (1.0 + rTrS)
    r_tot_E = (rho_S_nom_uK / f_sing) / (KB * 1e-6)
    A_mix = (omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * ((452.0 * 1e-4) / r_tot_E)
    G_mix = f_sing * Gamma_rad_nom
    assert abs((A_mix / G_mix) / (((omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * ((452.0 * 1e-4) / (rho_S_nom_uK / (KB * 1e-6)))) / Gamma_rad_nom) - 1.0) < 1e-14
print("  Verified to <1e-14: at the pure radiative floor (Gamma_T=0), spin-orbit dilution rho_S/(rho_S+rho_T) cancels identically in A_{nu->i}/Gamma_rad.")

prec_cases = [
    ("1. Nominal (alpha=4.2, nom [137,3500,5500], G_rad=14.13 MHz, kI=452)",   4.2, 137.0, 3500.0, 5500.0, Gamma_rad_nom, 452.0),
    ("2. Fig.3 onset DOS (alpha=4.2, [137,2600,3000], G_rad=14.13, kI=452)",   4.2, 137.0, 2600.0, 3000.0, Gamma_rad_nom, 452.0),
    ("3. Min width, nom DOS (alpha=4.2, [137,3500,5500], G_rad=4.15, kI=452)", 4.2, 137.0, 3500.0, 5500.0, Gamma_rad_lo,  452.0),
    ("4. Min width, low-alpha S1-3 (a=3.5, [137,3500,5500], G_rad=4.15)",      3.5, 137.0, 3500.0, 5500.0, Gamma_rad_lo,  452.0),
    ("5. Worst stated corner (a=3.5, S1-only +137, G_rad=4.15, kI=452)",       3.5, 137.0, 99999., 99999., Gamma_rad_lo,  452.0),
    ("6. Stress test (a=3.5, S1=+1100 1D cut, G_rad=4.15, +50% kI=678)",       3.5, 1100., 99999., 99999., Gamma_rad_lo,  678.0),
    ("7. High DOS & width (a=4.8, Fig.3 [137,2600,3000], G_rad=34.4, kI=452)", 4.8, 137.0, 2600.0, 3000.0, Gamma_rad_hi,  452.0),
]
print(f"  {'Input Regime (Radiative-Only Floor: Gamma_tot = Gamma_rad)':72s} | {'rho_S(J=1)':>10} | {'P_rec(J=0)':>10} | {'P_rec(J=1,max)':>14}")
print("  " + "-" * 116)
P_rec_worst_stated_J1 = 0.0
P_rec_stress_J1 = 0.0
for label, al, v1, v2, v3, gr, kI in prec_cases:
    rS_J1 = rho_S_exc_model(al, v1, v2, v3, Jfac=3.0)
    r0_E = (rS_J1 / 3.0) / (KB * 1e-6)
    kI_SI = kI * 1e-4
    # Exact 3D Wigner-Eckart:
    # J_i=0 -> J_f=1 only: sum p_Jf/(2Jf+1) = 1/3
    # J_i=1 worst polarization (M_i=+-1, q=-+1): sum p_Jf/(2Jf+1) = 8/15 = 0.5333
    A_J0 = (omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * (kI_SI / r0_E) * (1.0 / 3.0)
    A_J1_max = (omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * (kI_SI / r0_E) * (8.0 / 15.0)
    P_J0 = (N_trap_J0 * A_J0) / gr
    P_J1 = (N_trap_J1 * A_J1_max) / gr
    if label.startswith("5."):
        P_rec_worst_stated_J1 = P_J1
    if label.startswith("6."):
        P_rec_stress_J1 = P_J1
    print(f"  {label:72s} | {rS_J1:10.2f} | {P_J0:10.2e} | {P_J1:14.2e}")

# Realistic non-radiative-broadened recovery probabilities (Scenarios 1-6, nominal DOS & kI=452, J_i=1 max pol):
r0_E_nom = (rho_S_nom_uK / 3.0) / (KB * 1e-6)
A_J1_nom = (omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * ((452.0 * 1e-4) / r0_E_nom) * (8.0 / 15.0)
print(f"\n  Non-radiative-broadened P_rec (J_i=1 max pol, nominal DOS, P_rec = B_rad * P_rec^rad):")
for idx_sc in range(6):
    name, fS, gisc, gic, fT = scenarios[idx_sc]
    B_sc, tau_sc = solve_master(Gamma_rad_nom, fS * N_S1_bound, gisc, gic, fT * N_T_dim, fT * N_T_tri, N_S0_tot,
                                rho_S_nom_uK, rho_T_nom_uK, rho_S0_exc_uK)
    # Exact residence-time formula: P_rec = N_trap * A_J1_nom * T_S = B_rad * (N_trap * A_J1_nom / Gamma_rad_nom)
    P_sc = B_sc[0] * (N_trap_J1 * A_J1_nom / Gamma_rad_nom)
    print(f"    {name:50s}: B_rad={B_sc[0]:.4f} -> P_rec(J_i=1) = {P_sc:.2e}")

P_int_S0 = 1.0 / N_S0_tot
# GOE Porter-Thomas elastic enhancement (W=2 at eta>>1) on exact entrance state + coherent Rayleigh (Optical Theorem) floor:
P_rayleigh_im = (HBAR * omega_1064**3 / (6.0 * np.pi * C_LIGHT**2)) * (452.0 * 1e-4)
A_J0_nom = (omega_1064**3 / (3.0 * np.pi**2 * C_LIGHT**2)) * ((452.0 * 1e-4) / r0_E_nom) * (1.0 / 3.0)
eta_rad_nom_exact = HBAR * Gamma_rad_nom * (3.0 * r0_E_nom)
assert abs(P_rayleigh_im / (A_J0_nom / Gamma_rad_nom) - 0.5 * np.pi * eta_rad_nom_exact) / (0.5 * np.pi * eta_rad_nom_exact) < 1e-12
# J_i=1 (M_i=+-1, q=-+1) elastic fraction of multiplet return = [sum p_Jf^2/(2Jf+1)] / [sum p_Jf/(2Jf+1)] = (1/5)/(8/15) = 3/8 -> W=2 adds +3/8 to N_trap_J1
P_rec_worst_J1_W2 = P_rec_worst_stated_J1 * ((N_trap_J1 + 0.375) / N_trap_J1)
print(f"  GOE elastic enhancement (W=2, eta>>1) on worst stated corner: P_rec(J_i=1,max,W=2) = {P_rec_worst_J1_W2:.2e} (< 5e-10)")
print(f"  Coherent elastic Rayleigh (Optical Theorem floor, Im alpha only): sigma_Ray^Im/sigma_abs = {P_rayleigh_im:.2e} (exact (pi/2)*eta_rad * A_J0/G_rad verified to <1e-12)")
print(f"  Indirect S0 IC internal rovibrational-ground-state fraction (13,520 K recoil -> 0% trapped): 1/N_S0 = {P_int_S0:.3e}")
assert P_rec_worst_stated_J1 < 5e-10 and P_rec_worst_J1_W2 < 5e-10 and P_rec_stress_J1 < 1e-9 and P_int_S0 < 1e-10

print("\n" + "=" * 80)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.perf_counter() - T_START:.2f} s.")
print("=" * 80)
