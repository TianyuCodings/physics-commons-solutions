#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-005235 (PC-5235, Issue #11948, Revision Round 2):
3D trigonal phonon-Hall-viscosity map (F_xzyz = -3.94 to +2.45 vs. 14.7x isotropic benchmark at r=2.41, eta_E1E1=0),
Dhakal 2D two-error audit, and model-dependent constriction bounds in alpha-RuCl3.

Builds on prior Physics Commons Issue #11561 ([PC-455]).
Dependencies: Python 3 stdlib + numpy + scipy only (no network calls).
Reproduces every analytical identity, numerical integral, group-theory decomposition,
full 3D trigonal (C14 != 0, c13) phase map, 2D BEM / model-dependent inhomogeneous FEM
constriction bound, and Xing et al. kinetic mean-free-path check in SOLUTION.md, README.md, and CHANGES.md.
"""

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, brentq
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt

t0_total = time.time()

# =============================================================================
# PHYSICAL CONSTANTS & PUBLISHED alpha-RuCl3 PARAMETERS
# =============================================================================
eV = 1.602176634e-19         # J
hbar = 1.054571817e-34       # J s
kB = 1.380649e-23            # J/K
N_A = 6.02214076e23          # mol^-1
zeta3 = 1.2020569031595942

# Thermal conductance quantum K_0/T = pi*k_B^2/(6*hbar) = pi^2*k_B^2/(3*h)
kappa_Q_2D = np.pi * kB**2 / (6.0 * hbar)   # 9.46431e-13 W/K^2
kappa_HQ_2D = 0.5 * kappa_Q_2D              # 4.73216e-13 W/K^2

# Lattice & mass density (Dhakal et al., arXiv:2407.00660 App. C; Kasahara 2018 d=5.72 A)
a_lat = 6.0577e-10                          # m
c_lat = 5.7389e-10                          # m (interlayer spacing d)
V_cell = (np.sqrt(3.0) / 2.0) * a_lat**2 * c_lat
M_RuCl3 = (101.07 + 3.0 * 35.453) * 1e-3    # kg/mol
rho = 2.0 * M_RuCl3 / (N_A * V_cell)        # 3777.2 kg/m^3
rlu = 4.0 * np.pi / (np.sqrt(3.0) * a_lat)  # 1.1977e10 m^-1

kappa_HQ_3D = kappa_HQ_2D / c_lat           # 0.8246 mW/(K^2 m)
kappa_HQ_3D_Kas = kappa_HQ_2D / 5.72e-10    # 0.8273 mW/(K^2 m)

# Acoustic specific heat & mean sound velocity (Bruin et al., arXiv:2104.12184 SM p. 20)
V_mol = M_RuCl3 / rho
C_mol_T3 = 1.22e-3                          # J/(mol K^4)
C_vol_T3 = C_mol_T3 / V_mol                 # 22.22 J/(m^3 K^4)
v_ph_Bruin = 1700.0                         # m/s

# Dhakal et al. (2407.00660v5 Sec. III.B) acoustic velocities
c_ZA = (6.6e-3 * eV) / (hbar * rlu)         # 837.2 m/s
c_TA = (11.7e-3 * eV) / (hbar * rlu)        # 1484.2 m/s
c_LA = (28.2e-3 * eV) / (hbar * rlu)        # 3577.2 m/s
r_Dhak = c_LA / c_TA                        # 2.4103

# Shragai et al. (Nature 2026, arXiv:2510.06443) measured Hall viscosity eta_xzyz (B_z != 0 geometries!):
#   - B || c at 12 T, T = 2 K (inside zigzag AFM phase): 3.0e-5 Pa s
#   - B tilted 55 deg from c toward b at T = 2 K (peak just above Bc = 8.5 T): ~1.3e-5 Pa s
eta_Shragai_Bc = 3.0e-5                     # Pa s (B || c, 12 T, 2 K)
eta_Shragai_55 = 1.3e-5                     # Pa s (55 deg from c toward b, peak above Bc=8.5 T, 2 K)

print("=======================================================================")
print("VERIFICATION SUITE FOR PC-005235 (Issue #11948, Revision Round 2)")
print("=======================================================================")
print("Fundamental scales:")
print(f"  rho                 = {rho:.2f} kg/m^3")
print(f"  kappa_HQ_2D / T     = {kappa_HQ_2D:.6e} W/K^2")
print(f"  kappa_HQ_3D / T     = {kappa_HQ_3D*1e3:.4f} mW/(K^2 m) [d=5.7389 A], {kappa_HQ_3D_Kas*1e3:.4f} [d=5.72 A]")
print(f"  C_ph / T^3          = {C_vol_T3:.2f} J/(m^3 K^4)  (Bruin SM: 1.22 mJ mol^-1 K^-4)")
print(f"  Dhakal speeds       = ({c_ZA:.1f}, {c_TA:.1f}, {c_LA:.1f}) m/s, c_LA/c_TA = {r_Dhak:.4f}")
print(f"  Shragai eta_xzyz    = {eta_Shragai_Bc:.1e} Pa s (B||c, 12 T, 2 K); {eta_Shragai_55:.1e} Pa s (55 deg from c, 2 K peak)")


# =============================================================================
# SHARED QIN-ZHOU-SHI (PRB 86, 104305, 2012; arXiv:1111.1322) KERNELS
# =============================================================================
def c2_fast(u):
    """Vectorized exact bosonic weight c_2(n_B(u)) = int_u^inf x^2 e^-x/(1-e^-x)^2 dx (<1e-12 abs err)."""
    u = np.asarray(u, dtype=float)
    out = np.zeros_like(u)
    m0 = u <= 0.25
    if np.any(m0):
        u0 = u[m0]; u2 = u0 * u0
        out[m0] = (np.pi**2 / 3.0) - u0 * (
            1.0 - u2 / 36.0 + (u2**2) / 1200.0 - (u2**3) / 42336.0
            + (u2**4) / 1555200.0 - (u2**5) / 58544640.0
        )
    m1 = (u > 0.25) & (u <= 1.2)
    if np.any(m1):
        u1 = u[m1]
        ms = np.arange(1, 130, dtype=float)[:, None]
        e = np.exp(-ms * u1[None, :])
        out[m1] = np.sum(e * (u1[None, :]**2 + 2.0 * u1[None, :] / ms + 2.0 / (ms * ms)), axis=0)
    m2 = (u > 1.2) & (u <= 45.0)
    if np.any(m2):
        u2v = u[m2]
        ms = np.arange(1, 32, dtype=float)[:, None]
        e = np.exp(-ms * u2v[None, :])
        out[m2] = np.sum(e * (u2v[None, :]**2 + 2.0 * u2v[None, :] / ms + 2.0 / (ms * ms)), axis=0)
    return out


# Validate c2_fast against scipy.integrate.quad
_u_chk = np.array([1e-6, 0.05, 0.249, 0.251, 0.8, 1.21, 5.0, 20.0])
_c2_ref = np.array([quad(lambda x: x**2 * np.exp(-x) / (1.0 - np.exp(-x))**2, ui, np.inf, epsabs=1e-14, epsrel=1e-13)[0] for ui in _u_chk])
assert np.max(np.abs(c2_fast(_u_chk) - _c2_ref)) < 1e-12


def solve_qzs_gen(D, G):
    """Exact symplectic diagonalization of Qin-Zhou-Shi Eq. (8) via Hermitian similarity transform."""
    n = D.shape[0]
    ev, U = np.linalg.eigh(D)
    Ds = U @ np.diag(np.sqrt(ev)) @ U.T
    Dis = U @ np.diag(1.0 / np.sqrt(ev)) @ U.T
    Hs = np.zeros((2 * n, 2 * n), dtype=complex)
    Hs[:n, n:] = 1j * Ds
    Hs[n:, :n] = -1j * Ds
    Hs[n:, n:] = 1j * G
    w, phi = np.linalg.eigh(Hs)
    psi = np.vstack([Dis @ phi[:n, :], phi[n:, :]])
    bar_psi = np.hstack([(Ds @ phi[:n, :]).conj().T, phi[n:, :].conj().T])
    return w, psi, bar_psi


def omega_z_qzs(k, D_fn, G_fn, eps_rel=1e-6):
    """Exact sum-over-states evaluation of Qin-Zhou-Shi Eq. (11) Berry curvature Omega_z."""
    kn = np.linalg.norm(k)
    eps = eps_rel * kn
    D0 = D_fn(k)
    n = D0.shape[0]
    w, psi, bar_psi = solve_qzs_gen(D0, G_fn(k))

    def Ht(kv):
        H = np.zeros((2 * n, 2 * n), dtype=complex)
        H[:n, n:] = 1j * np.eye(n)
        H[n:, :n] = -1j * D_fn(kv)
        H[n:, n:] = 1j * G_fn(kv)
        return H

    dx = np.zeros_like(k); dx[0] = eps
    dy = np.zeros_like(k); dy[1] = eps
    dHx = (Ht(k + dx) - Ht(k - dx)) / (2.0 * eps)
    dHy = (Ht(k + dy) - Ht(k - dy)) / (2.0 * eps)
    Vx = bar_psi @ dHx @ psi
    Vy = bar_psi @ dHy @ psi
    Om = np.zeros(2 * n)
    for i in range(2 * n):
        s = 0.0
        for j in range(2 * n):
            if j == i:
                continue
            s += np.imag(Vx[i, j] * Vy[j, i] - Vy[i, j] * Vx[j, i]) / (w[i] - w[j])**2
        Om[i] = -s
    return w, Om


# =============================================================================
# SECTION 1: PHYSICAL SIGN BENCHMARK + EXACT 3D ISOTROPIC THEOREM + QZS EQ. (49)
# (Isotropic closed form & magnetization-current cancellation also in Issue #11561;
#  QZS Eq. (49) algebra correction is new here.)
# =============================================================================
print("\n-----------------------------------------------------------------------")
print("SECTION 1: 3D ISOTROPIC BENCHMARK (r=2.41, eta_E1E1=0) & QZS EQ. (49)")
print("-----------------------------------------------------------------------")

# 1a. Verify physical sign on constant Lorentz force G_xy = +omega_c > 0 (deflection -> -y => kappa_xy > 0)
D_lor = lambda k: (1.0 + np.dot(k, k)) * np.eye(2) + 3.0 * np.outer(k, k)
G_lor = lambda k: np.array([[0.0, 1e-4], [-1e-4, 0.0]])
w_l, Om_l = omega_z_qzs(np.array([0.2, 0.0]), D_lor, G_lor, eps_rel=1e-6)
kxy_lor_integrand = -np.dot(c2_fast(w_l[2:]), Om_l[2:])
assert kxy_lor_integrand > 0, "Sign convention check failed for positive Lorentz force!"
print(f"  [PASS] Positive Lorentz-force sign check: Om_T={Om_l[2]:+.4e}, Om_L={Om_l[3]:+.4e}, -sum(c2*Om)={kxy_lor_integrand:+.4e} > 0")

# 1b. Verify QZS Eqs. (47)-(48) to 10^-8 AND verify corrected QZS Eq. (49) + F_iso^tot(r)
r_test = 2.41
D_iso_r = lambda k: np.dot(k, k) * np.eye(3) + (r_test**2 - 1.0) * np.outer(k, k)

eta_xzyz_t = np.zeros((3, 3, 3, 3))
for (i, j) in [(0, 2), (2, 0)]:
    for (ki, li) in [(1, 2), (2, 1)]:
        eta_xzyz_t[i, j, ki, li] = +1.0
        eta_xzyz_t[ki, li, i, j] = -1.0

eta_E1E1_t = np.zeros((3, 3, 3, 3))
for (ki, li) in [(0, 1), (1, 0)]:
    eta_E1E1_t[0, 0, ki, li] = +1.0; eta_E1E1_t[ki, li, 0, 0] = -1.0
    eta_E1E1_t[1, 1, ki, li] = -1.0; eta_E1E1_t[ki, li, 1, 1] = +1.0

eta_A1A2_t = np.zeros((3, 3, 3, 3))
eta_A1A2_t[0, 0, 2, 2] = +1.0; eta_A1A2_t[2, 2, 0, 0] = -1.0
eta_A1A2_t[1, 1, 2, 2] = +1.0; eta_A1A2_t[2, 2, 1, 1] = -1.0

def G_from_shragai(T_eta, eta_val):
    return lambda k: -eta_val * np.einsum('aibj,i,j->ab', T_eta, k, k)

def G_qzs_fn(g1, g2, eta_val):
    def f(k):
        k2 = np.dot(k, k)
        v = eta_val * (-g1 * k * k[2] + (g1 + 2.0 * g2) * k2 * np.array([0.0, 0.0, 1.0]))
        return np.array([[0.0, v[2], -v[1]], [-v[2], 0.0, v[0]], [v[1], -v[0], 0.0]])
    return f

k_chk = np.array([0.37, 0.51, 0.77])
kn_chk = np.linalg.norm(k_chk)
w_q, Om_q = omega_z_qzs(k_chk, D_iso_r, G_qzs_fn(1.0, 0.7, 1e-4), eps_rel=1e-6)
g1_qzs = (1.0 + 1.4) * 1e-4 * (1.0 + 3.0 * r_test**2) / (2.0 * r_test * (r_test**2 - 1.0))
g2_qzs = g1_qzs * r_test * (3.0 + r_test**2) / (2.0 * (1.0 + 3.0 * r_test**2))
OmL_qzs = -g1_qzs * (kn_chk**2 + k_chk[2]**2) / kn_chk**3
OmTsum_qzs = 2.0 * g2_qzs * (kn_chk**2 + k_chk[2]**2) / kn_chk**3
assert abs(Om_q[5] - OmL_qzs) / abs(OmL_qzs) < 1e-7
assert abs((Om_q[3] + Om_q[4]) - OmTsum_qzs) / abs(OmTsum_qzs) < 1e-7
print(f"  [PASS] QZS Eqs. (47)-(48) verified at generic k: rel_err(L)={abs(Om_q[5]-OmL_qzs)/abs(OmL_qzs):.2e}, rel_err(T++T-)={abs(Om_q[3]+Om_q[4]-OmTsum_qzs)/abs(OmTsum_qzs):.2e}")

k1_p, k1_w = np.polynomial.legendre.leggauss(16); k1_p = 2.5 * (k1_p + 1.0); k1_w *= 2.5
k2_p, k2_w = np.polynomial.legendre.leggauss(16); k2_p = 5.0 + 15.0 * (k2_p + 1.0); k2_w *= 15.0
k_pts = np.concatenate([k1_p, k2_p]); k_wts = np.concatenate([k1_w, k2_w])
mu_pts, mu_wts = np.polynomial.legendre.leggauss(12)

def brute_force_3d_iso(G_fn, eta_val):
    tot = 0.0
    for kv, wk in zip(k_pts, k_wts):
        for mu, wmu in zip(mu_pts, mu_wts):
            kvec = kv * np.array([np.sqrt(1.0 - mu * mu), 0.0, mu])
            w, Om = omega_z_qzs(kvec, D_iso_r, G_fn, eps_rel=1e-6)
            tot += wk * wmu * (2.0 * np.pi) * (kv**2) * (-(1.0 / (2.0 * np.pi)**3)) * np.dot(c2_fast(w[3:]), Om[3:])
    return tot / eta_val

eta_small = 1e-5
Cph_iso = (2.0 * np.pi**2 / 15.0) * (2.0 + 1.0 / r_test**3)
F_berry_an = (2.0 / 15.0) * (r_test**4 + r_test**3 + 4.0 * r_test**2 + r_test + 1.0) / ((r_test + 1.0) * (2.0 * r_test**3 + 1.0))
F_mono_an = -(1.0 / 15.0) * (r_test**3) / (2.0 * r_test**3 + 1.0)
F_tot_an = (1.0 / 15.0) * (r_test**4 + r_test**3 + 8.0 * r_test**2 + 2.0 * r_test + 2.0) / ((r_test + 1.0) * (2.0 * r_test**3 + 1.0))
assert abs(F_berry_an + F_mono_an - F_tot_an) < 1e-15

# Verify equivalence with Issue #11561 inverted ratio r_inv = v_T / v_L = 1 / r
r_inv = 1.0 / r_test
R_iso_11561 = (1.0 / 15.0) * (1.0 + r_inv + 8.0 * r_inv**2 + 2.0 * r_inv**3 + 2.0 * r_inv**4) / ((1.0 + r_inv) * (2.0 + r_inv**3))
assert abs(F_tot_an - R_iso_11561) < 1e-15

bf_xzyz = brute_force_3d_iso(G_from_shragai(eta_xzyz_t, eta_small), eta_small) / Cph_iso
bf_E1E1 = brute_force_3d_iso(G_from_shragai(eta_E1E1_t, eta_small), eta_small) / Cph_iso
bf_A1A2 = brute_force_3d_iso(G_from_shragai(eta_A1A2_t, eta_small), eta_small) / Cph_iso
bf_qzs  = brute_force_3d_iso(G_qzs_fn(1.0, 0.7, eta_small), eta_small)

qzs_corrected = (4.0 * np.pi**2 / 45.0) * (0.7 - 0.5 * (1.0 + 1.4) * (r_test**4 + r_test**3 + 4.0 * r_test**2 + r_test + 1.0) / (r_test**3 * (r_test + 1.0)))
qzs_printed   = (4.0 * np.pi**2 / 45.0) * (0.7 - 0.5 * (1.0 + 1.4) * (4.0 * r_test**3 + r_test**2 + r_test + 1.0) / (r_test**3 * (r_test**2 + r_test + 1.0)))

assert abs(bf_xzyz - F_tot_an) / F_tot_an < 1e-8
assert abs(bf_E1E1 - 2.0 * F_tot_an) / (2.0 * F_tot_an) < 1e-8
assert abs(bf_A1A2) < 1e-12
assert abs(bf_qzs - qzs_corrected) / abs(qzs_corrected) < 1e-8

print(f"  [PASS] 3D isotropic benchmark at r={r_test} with eta_E1E1=0 (matches #11561 R_iso(1/r) to {abs(F_tot_an-R_iso_11561):.1e}; NOT real trigonal alpha-RuCl3):")
print(f"         F_iso^Berry(2.41) = {F_berry_an:+.8f},  F_iso^mono(2.41) = {F_mono_an:+.8f}")
print(f"         F_iso^tot(2.41)   = {F_tot_an:+.8f}  (1/F = {1.0/F_tot_an:.2f}x below single-mode F=1; isotropic benchmark only at r=2.41, eta_E1E1=0)")
print(f"         Brute-force xzyz  = {bf_xzyz:+.8f}  (rel_err = {abs(bf_xzyz - F_tot_an)/F_tot_an:.2e})")
print(f"         Brute-force E1E1  = {bf_E1E1:+.8f}  (= 2*F_iso^tot, rel_err = {abs(bf_E1E1 - 2*F_tot_an)/(2*F_tot_an):.2e})")
print(f"         Brute-force A1A2  = {bf_A1A2:+.2e}  (exact 0)")
print(f"         Bounds (1<=r<inf) : 1/30 = {1/30:.6f} < F_iso^tot(r) <= 7/45 = {7/45:.6f}")
print(f"  [PASS] Qin-Zhou-Shi Eq. (49) correction (g1=1.0, g2=0.7, r=2.41):")
print(f"         Brute-force QZS   = {bf_qzs:+.10f}")
print(f"         Corrected Eq.(49) = {qzs_corrected:+.10f}  (rel_err = {abs(bf_qzs-qzs_corrected)/abs(qzs_corrected):.2e})")
print(f"         Printed Eq.(49)   = {qzs_printed:+.10f}  (WRONG SIGN & MAGNITUDE)")


# =============================================================================
# SECTION 2: TWO-ERROR AUDIT & NON-PERTURBATIVE 2D CORRECTION OF DHAKAL (2407.00660)
# =============================================================================
print("\n-----------------------------------------------------------------------")
print("SECTION 2: TWO-ERROR AUDIT OF DHAKAL ET AL. (2407.00660v5) 11 T MODEL")
print("-----------------------------------------------------------------------")

# Fig. 8(a) at B = 11 T (B || a), in kg/(m s) = Pa s (note inverted y-axis in Fig. 8a!)
e_xzxy, e_xxxy, e_xyyy, e_xxyz, e_yzyy = -4.0e-4, +2.2e-4, +2.9e-4, +2.8e-4, +4.8e-4
T_dhak = np.zeros((3, 3, 3, 3))
def set_dhak(a, b, c, d, val):
    for (i, j) in [(a, b), (b, a)]:
        for (ki, li) in [(c, d), (d, c)]:
            T_dhak[i, j, ki, li] = +val
            T_dhak[ki, li, i, j] = -val
set_dhak(0, 2, 0, 1, e_xzxy)
set_dhak(0, 0, 0, 1, e_xxxy)
set_dhak(0, 1, 1, 1, e_xyyy)
set_dhak(0, 0, 1, 2, e_xxyz)
set_dhak(1, 2, 1, 1, e_yzyy)

def D_dhak_2d(kv):
    qx, qy = kv[0], kv[1]; q2 = qx * qx + qy * qy
    D = np.zeros((3, 3))
    D[:2, :2] = c_TA**2 * q2 * np.eye(2) + (c_LA**2 - c_TA**2) * np.outer([qx, qy], [qx, qy])
    D[2, 2] = c_ZA**2 * q2
    return D

def G_dhak_2d(kv):
    return (2.0 / rho) * np.einsum('abcd,b,d->ac', T_dhak, kv, kv)

def dhakal_broken_omega(qx, qy, eps_rel=1e-6):
    """Dhakal Eqs. (18) & (21): rotating bare-polarization basis (no W^-1 dW) & no A^2/(2m)."""
    q0 = np.hypot(qx, qy); eps = eps_rel * q0
    def get_gH(x, y):
        q = np.hypot(x, y)
        E = np.column_stack([[0, 0, 1], 1j * np.array([-y, x, 0]) / q, 1j * np.array([x, y, 0]) / q])
        G_q = G_dhak_2d(np.array([x, y, 0.0]))
        w0 = np.array([c_ZA * q, c_TA * q, c_LA * q])
        Gp = E.conj().T @ G_q @ E
        bN = np.zeros((3, 3), dtype=complex)
        for i in range(3):
            for j in range(3):
                if i != j:
                    bN[i, j] = Gp[i, j] / (2.0 * np.sqrt(w0[i] * w0[j]))
        Lam = np.diag(w0)
        H = np.zeros((6, 6), dtype=complex)
        H[:3, :3] = Lam + 0.5j * (Lam @ bN + bN @ Lam)
        H[:3, 3:] = 0.5j * (Lam @ bN - bN @ Lam)
        H[3:, :3] = -0.5j * (Lam @ bN - bN @ Lam)
        H[3:, 3:] = Lam - 0.5j * (Lam @ bN + bN @ Lam)
        g = np.diag([1.0, 1.0, 1.0, -1.0, -1.0, -1.0])
        return g @ H, g

    gH, g = get_gH(qx, qy)
    vals, R = np.linalg.eig(gH)
    idx = np.argsort(vals.real); vals = vals[idx].real; R = R[:, idx]
    for i in range(6):
        R[:, i] /= np.sqrt(abs(np.vdot(R[:, i], g @ R[:, i]).real))
    L = np.diag(np.sign(vals)) @ R.conj().T @ g
    gHx = (get_gH(qx + eps, qy)[0] - get_gH(qx - eps, qy)[0]) / (2.0 * eps)
    gHy = (get_gH(qx, qy + eps)[0] - get_gH(qx, qy - eps)[0]) / (2.0 * eps)
    Vx = L @ gHx @ R; Vy = L @ gHy @ R
    Om = np.zeros(6)
    for i in range(6):
        s = 0.0
        for j in range(6):
            if j == i: continue
            s += np.imag(Vx[i, j] * Vy[j, i] - Vy[i, j] * Vx[j, i]) / (vals[i] - vals[j])**2
        Om[i] = -s
    return vals[3:], Om[3:]

def canonical_fixed_omega(qx, qy, include_diamag=True, eps_rel=1e-6):
    """Canonical (u,p) in FIXED Cartesian basis (includes W^-1 dW), with/without A^2/(2m)."""
    q0 = np.hypot(qx, qy); eps = eps_rel * q0; w0 = c_TA * q0
    def get_K(x, y):
        D = D_dhak_2d(np.array([x, y, 0.0]))
        G = G_dhak_2d(np.array([x, y, 0.0]))
        H_mat = np.zeros((6, 6), dtype=complex)
        H_mat[:3, :3] = D / w0 - ((0.25 / w0) * (G @ G) if include_diamag else 0.0)
        H_mat[:3, 3:] = -0.5 * G
        H_mat[3:, :3] = +0.5 * G
        H_mat[3:, 3:] = w0 * np.eye(3)
        J = np.zeros((6, 6), dtype=complex)
        J[:3, 3:] = 1j * np.eye(3); J[3:, :3] = -1j * np.eye(3)
        return J @ H_mat, H_mat, J
    K, H_mat, J = get_K(qx, qy)
    evH, UH = np.linalg.eigh(H_mat)
    Hs = UH @ np.diag(np.sqrt(evH)) @ UH.conj().T
    His = UH @ np.diag(1.0 / np.sqrt(evH)) @ UH.conj().T
    w, phi = np.linalg.eigh(Hs @ J @ Hs)
    R = His @ phi @ np.diag(np.sqrt(np.abs(w)))
    L = np.diag(np.sign(w)) @ R.conj().T @ J
    Kx = (get_K(qx + eps, qy)[0] - get_K(qx - eps, qy)[0]) / (2.0 * eps)
    Ky = (get_K(qx, qy + eps)[0] - get_K(qx, qy - eps)[0]) / (2.0 * eps)
    Vx = L @ Kx @ R; Vy = L @ Ky @ R
    Om = np.zeros(6)
    for i in range(6):
        s = 0.0
        for j in range(6):
            if j == i: continue
            s += np.imag(Vx[i, j] * Vy[j, i] - Vy[i, j] * Vx[j, i]) / (w[i] - w[j])**2
        Om[i] = -s
    return w[3:], Om[3:]

# 2a. Separate Error 1 (omitted W^-1 dW) and Error 2 (omitted A^2/(2m)) in strictly perturbative regime q = 1e-3 rlu
q_pert = 1e-3 * rlu
ths_64 = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
dth_64 = 2.0 * np.pi / 64
int_broken = np.zeros(3); int_nodiam = np.zeros(3); int_exact = np.zeros(3); int_qzs = np.zeros(3)
for th in ths_64:
    qx, qy = q_pert * np.cos(th), q_pert * np.sin(th)
    int_broken += dhakal_broken_omega(qx, qy)[1] * dth_64
    int_nodiam += canonical_fixed_omega(qx, qy, include_diamag=False)[1] * dth_64
    int_exact  += canonical_fixed_omega(qx, qy, include_diamag=True)[1] * dth_64
    int_qzs    += omega_z_qzs(np.array([qx, qy, 0.0]), D_dhak_2d, G_dhak_2d)[1][3:] * dth_64

assert np.allclose(int_exact, int_qzs, rtol=1e-7)
g_avg_dhak = (e_xxxy + e_xyyy) / rho
Om_TA_an = 2.0 * np.pi * (g_avg_dhak / q_pert) * (c_LA**2 + 3.0 * c_TA**2) / (2.0 * c_TA * (c_LA**2 - c_TA**2))
Om_LA_an = -2.0 * np.pi * (g_avg_dhak / q_pert) * (3.0 * c_LA**2 + c_TA**2) / (2.0 * c_LA * (c_LA**2 - c_TA**2))
assert abs(int_exact[1] - Om_TA_an) / abs(Om_TA_an) < 1e-5
assert abs(int_exact[2] - Om_LA_an) / abs(Om_LA_an) < 1e-5

ratio_err1 = int_broken[0] / int_nodiam[0]
ratio_err2 = int_nodiam[0] / int_exact[0]
ratio_tot  = int_broken[0] / int_exact[0]
print("  [PASS] Two-error audit at q = 1e-3 rlu (canonical+diamag == QZS to <1e-7):")
print(f"         Dhakal published (no W^-1 dW, no A^2): int Om dth = [{int_broken[0]:+.4e}, {int_broken[1]:+.4e}, {int_broken[2]:+.4e}]")
print(f"         Fix Error 1 only (+W^-1 dW,   no A^2): int Om dth = [{int_nodiam[0]:+.4e}, {int_nodiam[1]:+.4e}, {int_nodiam[2]:+.4e}]")
print(f"         Exact physical   (+W^-1 dW,   +A^2):   int Om dth = [{int_exact[0]:+.4e}, {int_exact[1]:+.4e}, {int_exact[2]:+.4e}]")
print(f"         Analytic O(eta^1) TA, LA prediction:              = [      0    , {Om_TA_an:+.4e}, {Om_LA_an:+.4e}]")
print(f"         ZA O(eta^3) inflation: Error 1 = {ratio_err1:.2f}x, Error 2 = {ratio_err2:.2f}x, Combined = {ratio_tot:.2f}x")

# 2b. Exact NON-PERTURBATIVE 2D thermal integration over q in (0, 0.5 rlu)
q_edges = np.array([0.0, 0.002, 0.01, 0.03, 0.08, 0.2, 0.5]) * rlu
th_p, th_w = np.polynomial.legendre.leggauss(14)
th_p = 0.25 * np.pi * (th_p + 1.0); th_w = np.pi * th_w
gl_x, gl_w = np.polynomial.legendre.leggauss(8)
q_nodes = np.concatenate([0.5 * (b - a) * gl_x + 0.5 * (b + a) for a, b in zip(q_edges[:-1], q_edges[1:])])
q_wts   = np.concatenate([0.5 * (b - a) * gl_w for a, b in zip(q_edges[:-1], q_edges[1:])])

W_2d = np.zeros((len(q_nodes), len(th_p), 3))
Om_2d = np.zeros((len(q_nodes), len(th_p), 3))
for iq, qv in enumerate(q_nodes):
    for it, th in enumerate(th_p):
        w, Om = omega_z_qzs(np.array([qv * np.cos(th), qv * np.sin(th), 0.0]), D_dhak_2d, G_dhak_2d)
        W_2d[iq, it, :] = w[3:]
        Om_2d[iq, it, :] = Om[3:]

c_dhak_broken_1K = -2.00655 * sum((kB / (hbar * c))**3 * (int_broken[i] / q_pert) for i, c in enumerate([c_ZA, c_TA, c_LA]))
print("\n  Exact NON-PERTURBATIVE 2D kappa_xy^ph / (T kappa_Q) for Dhakal 11 T (B || a):")
print("    T(K) |   ZA band  |   TA band  |   LA band  | EXACT TOTAL | Analytic O(eta^1) | Dhakal broken O(eta^3)")
for T in [1.5, 2.0, 3.0, 5.0, 8.0, 10.0]:
    c2v = c2_fast(hbar * W_2d / (kB * T))
    bk = -(3.0 / (2.0 * np.pi**3)) * np.einsum('q,t,qtb,qtb->b', q_nodes * q_wts, th_w, c2v, Om_2d)
    k_lin = -(9.0 * zeta3 / np.pi**2) * (kB * T / hbar) * g_avg_dhak * (1.0 / c_TA**2 + 1.0 / c_LA**2)
    k_br = c_dhak_broken_1K * T**3
    assert np.sum(bk) < 0, f"Exact 2D total should be negative at T={T} K!"
    print(f"   {T:4.1f}  | {bk[0]:+10.5f} | {bk[1]:+10.5f} | {bk[2]:+10.5f} | {np.sum(bk):+11.5f} | {k_lin:+17.5f} | {k_br:+12.5f}")


# =============================================================================
# SECTION 3: EXACT GROUP THEORY (S_6, D_{3d}, C_{2h}) & FULL 3D TRIGONAL (C14 != 0, c13) KUBO
# =============================================================================
print("\n-----------------------------------------------------------------------")
print("SECTION 3: S_6/D_3d GROUP THEORY & FULL 3D TRIGONAL (C14, c13) KUBO")
print("-----------------------------------------------------------------------")

# 3a. Frobenius-orthonormal 15-dimensional Hall viscosity tensor space
voigt_pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
basis_15 = []
for A in range(6):
    for B in range(A + 1, 6):
        T_ten = np.zeros((3, 3, 3, 3))
        i, j = voigt_pairs[A]; ki, li = voigt_pairs[B]
        for (a, b) in set([(i, j), (j, i)]):
            for (c, d) in set([(ki, li), (li, ki)]):
                T_ten[a, b, c, d] = +1.0; T_ten[c, d, a, b] = -1.0
        T_ten /= np.linalg.norm(T_ten)
        basis_15.append(T_ten)

c120, s120 = -0.5, np.sqrt(3.0) / 2.0
R_C3z = np.array([[c120, -s120, 0.0], [s120, c120, 0.0], [0.0, 0.0, 1.0]])
R_C2y = np.diag([-1.0, 1.0, -1.0])

def rep_mat_15(R):
    M = np.zeros((15, 15))
    for col, T_ten in enumerate(basis_15):
        Tp = np.einsum('ia,jb,kc,ld,abcd->ijkl', R, R, R, R, T_ten)
        for row, Tr in enumerate(basis_15):
            M[row, col] = np.sum(Tr * Tp)
    return M

M_C3 = rep_mat_15(R_C3z)
M_C2y = rep_mat_15(R_C2y)
assert np.allclose(M_C3.T @ M_C3, np.eye(15), atol=1e-13)
P_Ag = (np.eye(15) + M_C3 + M_C3 @ M_C3) / 3.0
P_Eg = np.eye(15) - P_Ag
P_A2g = P_Ag @ (np.eye(15) - M_C2y) / 2.0
P_A1g = P_Ag @ (np.eye(15) + M_C2y) / 2.0

dim_Ag = int(round(np.trace(P_Ag)))
dim_Eg = int(round(np.trace(P_Eg)))
dim_A2g = int(round(np.trace(P_A2g)))
dim_A1g = int(round(np.trace(P_A1g)))
dim_2pmp = int(round(np.sum(np.linalg.eigvalsh(M_C2y) < 0)))
dim_2m   = int(round(np.sum(np.linalg.eigvalsh(M_C2y) > 0)))
assert (dim_Ag, dim_Eg, dim_A2g, dim_A1g, dim_2pmp, dim_2m) == (5, 10, 3, 2, 8, 7)
print(f"  [PASS] Exact 15D Hall viscosity decomposition: S_6 = {dim_Ag} A_g + {dim_Eg} E_g;")
print(f"         D_3d split of S_6 A_g = {dim_A2g} A_2g (B_z & B_a^3-3B_aB_b^2) + {dim_A1g} A_1g (3B_a^2B_b-B_b^3);")
print(f"         MPG 2'/m' (B||a) allows {dim_2pmp} (incl. eta_xzyz at O(B_a^3)), MPG 2/m (B||b) allows {dim_2m} (forbids eta_xzyz).")

# 3b. Trigonal Christoffel tensor & verification that all 10 E_g tensors give ZERO O(eta^1) 3D k_xy even for C14 != 0
def build_trig_C_tensor(c11, c12, c13, c14, c33, c44):
    c66 = 0.5 * (c11 - c12)
    V = np.array([
        [c11, c12, c13,  c14,   0,   0],
        [c12, c11, c13, -c14,   0,   0],
        [c13, c13, c33,    0,   0,   0],
        [c14,-c14,   0,  c44,   0,   0],
        [  0,   0,   0,    0, c44, c14],
        [  0,   0,   0,    0, c14, c66]
    ], dtype=float)
    assert np.all(np.linalg.eigvalsh(V) > 0), "Trigonal elastic tensor violates Voigt stability!"
    vmap = {(0,0):0, (1,1):1, (2,2):2, (1,2):3, (2,1):3, (0,2):4, (2,0):4, (0,1):5, (1,0):5}
    C = np.zeros((3, 3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    C[i, j, k, l] = V[vmap[(i, j)], vmap[(k, l)]]
    return C

def D_trig_batch(k, c11, c12, c13, c14, c33, c44):
    c66 = 0.5 * (c11 - c12)
    kx, ky, kz = k[..., 0], k[..., 1], k[..., 2]
    D = np.zeros(k.shape[:-1] + (3, 3), dtype=float)
    D[..., 0, 0] = c11 * kx * kx + c66 * ky * ky + c44 * kz * kz + 2.0 * c14 * ky * kz
    D[..., 1, 1] = c66 * kx * kx + c11 * ky * ky + c44 * kz * kz - 2.0 * c14 * ky * kz
    D[..., 2, 2] = c44 * (kx * kx + ky * ky) + c33 * kz * kz
    D[..., 0, 1] = D[..., 1, 0] = (c11 - c66) * kx * ky + 2.0 * c14 * kx * kz
    D[..., 0, 2] = D[..., 2, 0] = (c13 + c44) * kx * kz + 2.0 * c14 * kx * ky
    D[..., 1, 2] = D[..., 2, 1] = (c13 + c44) * ky * kz + c14 * (kx * kx - ky * ky)
    return D

def dD_trig_dkxy(k, c11, c12, c13, c14, c33, c44):
    c66 = 0.5 * (c11 - c12)
    kx, ky, kz = k[..., 0], k[..., 1], k[..., 2]
    dDx = np.zeros(k.shape[:-1] + (3, 3), dtype=float)
    dDy = np.zeros(k.shape[:-1] + (3, 3), dtype=float)
    dDx[..., 0, 0] = 2.0 * c11 * kx
    dDx[..., 1, 1] = 2.0 * c66 * kx
    dDx[..., 2, 2] = 2.0 * c44 * kx
    dDx[..., 0, 1] = dDx[..., 1, 0] = (c11 - c66) * ky + 2.0 * c14 * kz
    dDx[..., 0, 2] = dDx[..., 2, 0] = (c13 + c44) * kz + 2.0 * c14 * ky
    dDx[..., 1, 2] = dDx[..., 2, 1] = 2.0 * c14 * kx
    dDy[..., 0, 0] = 2.0 * c66 * ky + 2.0 * c14 * kz
    dDy[..., 1, 1] = 2.0 * c11 * ky - 2.0 * c14 * kz
    dDy[..., 2, 2] = 2.0 * c44 * ky
    dDy[..., 0, 1] = dDy[..., 1, 0] = (c11 - c66) * kx
    dDy[..., 0, 2] = dDy[..., 2, 0] = 2.0 * c14 * kx
    dDy[..., 1, 2] = dDy[..., 2, 1] = (c13 + c44) * kz - 2.0 * c14 * ky
    return dDx, dDy

def omega_z_trig_batch(k, p_n, eta_dim, mode='xzyz'):
    """Exact vectorized QZS Eq. (11) Berry curvature using analytical derivatives dH/dkx, dH/dky."""
    c11, c12, c13, c14, c33, c44 = p_n
    D = D_trig_batch(k, c11, c12, c13, c14, c33, c44)
    dDx, dDy = dD_trig_dkxy(k, c11, c12, c13, c14, c33, c44)
    kx, ky, kz = k[..., 0], k[..., 1], k[..., 2]
    G = np.zeros(k.shape[:-1] + (3, 3), dtype=float)
    dGx = np.zeros_like(G); dGy = np.zeros_like(G)
    if mode == 'xzyz':
        G[..., 0, 1] = -eta_dim * kz * kz; G[..., 1, 0] = +eta_dim * kz * kz
        G[..., 0, 2] = -eta_dim * ky * kz; G[..., 2, 0] = +eta_dim * ky * kz
        G[..., 1, 2] = +eta_dim * kx * kz; G[..., 2, 1] = -eta_dim * kx * kz
        dGx[..., 1, 2] = +eta_dim * kz; dGx[..., 2, 1] = -eta_dim * kz
        dGy[..., 0, 2] = -eta_dim * kz; dGy[..., 2, 0] = +eta_dim * kz
    else:
        G[..., 0, 1] = -eta_dim * (kx * kx + ky * ky); G[..., 1, 0] = +eta_dim * (kx * kx + ky * ky)
        dGx[..., 0, 1] = -2.0 * eta_dim * kx; dGx[..., 1, 0] = +2.0 * eta_dim * kx
        dGy[..., 0, 1] = -2.0 * eta_dim * ky; dGy[..., 1, 0] = +2.0 * eta_dim * ky
    ev, U = np.linalg.eigh(D)
    sq = np.sqrt(ev); isq = 1.0 / sq
    Ut = U.swapaxes(-1, -2)
    Ds = (U * sq[..., None, :]) @ Ut
    Dis = (U * isq[..., None, :]) @ Ut
    Hs = np.zeros(k.shape[:-1] + (6, 6), dtype=complex)
    Hs[..., :3, 3:] = 1j * Ds; Hs[..., 3:, :3] = -1j * Ds; Hs[..., 3:, 3:] = 1j * G
    w, phi = np.linalg.eigh(Hs)
    phi_u = phi[..., :3, :]; phi_p = phi[..., 3:, :]
    psi_u = Dis @ phi_u
    bar_p = phi_p.conj().swapaxes(-1, -2)
    Mx = -1j * (dDx @ psi_u) + 1j * (dGx @ phi_p)
    My = -1j * (dDy @ psi_u) + 1j * (dGy @ phi_p)
    Vx = bar_p @ Mx
    Vy = bar_p @ My
    w_pos = w[..., 3:]
    dw = w_pos[..., :, None] - w[..., None, :]
    Vx_p = Vx[..., 3:, :]; Vy_p = Vy[..., 3:, :]
    Vx_t = Vx.swapaxes(-1, -2)[..., 3:, :]; Vy_t = Vy.swapaxes(-1, -2)[..., 3:, :]
    num = np.imag(Vx_p * Vy_t - Vy_p * Vx_t)
    mask = np.abs(dw) > 0
    inv_dw2 = np.where(mask, 1.0 / np.where(mask, dw * dw, 1.0), 0.0)
    for r_idx in range(3):
        inv_dw2[..., r_idx, r_idx + 3] = 0.0
    Om = -np.sum(num * inv_dw2, axis=-1)
    return w_pos, Om

c11_l, c12_l, c13_l, c33_l, c44_l = 76.5/5.44, 29.3/5.44, 5.0/5.44, 20.0/5.44, 1.0
c66_l = 0.5 * (c11_l - c12_l)
c14_test = 0.2 * np.sqrt(c44_l * c66_l)
C_trig_test = build_trig_C_tensor(c11_l, c12_l, c13_l, c14_test, c33_l, c44_l)
D_trig_test = lambda q: np.einsum('aibj,i,j->ab', C_trig_test, q, q)

# Verify D_trig_batch matches tensor contraction and check exact 1/12th wedge & C14 -> -C14 symmetries
k0 = np.array([0.51, 0.37, 0.77])
assert np.max(np.abs(D_trig_batch(k0, c11_l, c12_l, c13_l, c14_test, c33_l, c44_l) - D_trig_test(k0))) < 1e-13
k_sym_set = np.stack([k0, np.array([-k0[0], k0[1], k0[2]]), -k0, R_C3z @ k0])
_, Om_sym = omega_z_trig_batch(k_sym_set, (c11_l, c12_l, c13_l, c14_test, c33_l, c44_l), 1e-4)
sym_wedge_err = np.max(np.abs(Om_sym - Om_sym[0:1]))
_, Om_neg = omega_z_trig_batch(np.array([[-k0[0], -k0[1], k0[2]]]), (c11_l, c12_l, c13_l, -c14_test, c33_l, c44_l), 1e-4)
c14_even_err = np.max(np.abs(Om_neg[0] - Om_sym[0]))
assert sym_wedge_err < 1e-13 and c14_even_err < 1e-13
print(f"  [PASS] Trigonal Christoffel & 1/12th wedge symmetries (M_x, P, C_3z): err={sym_wedge_err:.2e}; C14->-C14 evenness err={c14_even_err:.2e}")

ev_Eg, U_Eg = np.linalg.eigh(P_Eg)
Eg_vecs = U_Eg[:, ev_Eg > 0.5]
k_orb = [k0, R_C3z @ k0, R_C3z @ R_C3z @ k0]
max_Eg_err = 0.0
for idx in range(10):
    T_eg = sum(Eg_vecs[m, idx] * basis_15[m] for m in range(15))
    G_eg = lambda q, T=T_eg: -1e-6 * np.einsum('aibj,i,j->ab', T, q, q)
    s_om = sum(omega_z_qzs(kv, D_trig_test, G_eg, eps_rel=1e-6)[1][3:] for kv in k_orb)
    max_Eg_err = max(max_Eg_err, np.max(np.abs(s_om)) / 1e-6)
assert max_Eg_err < 1e-6
print(f"  [PASS] All 10 linear-in-B_ab (E_g) tensors give ZERO O(eta^1) 3D k_xy (C14!=0): max C3-orbit residual = {max_Eg_err:.2e}")

# 3c. c-axis QBT log slope/decade, Berry flux (+2pi hex vs -pi trigonal central cone), & analytical satellite angle
p_leb_hex_n = (c11_l, c12_l, c13_l, 0.0, c33_l, c44_l)
p_leb_trg_n = (c11_l, c12_l, c13_l, c14_test, c33_l, c44_l)
alpha_eff_leb = 0.5 * (c11_l - c66_l - (c13_l + 1.0)**2 / (c33_l - 1.0))

I_log_vals = []
for ev_eta in [1e-3, 1e-4]:
    th_s = np.sqrt(ev_eta / alpha_eff_leb)
    pts = sorted(list(set([0.0, 0.3 * th_s, th_s, 3.0 * th_s, 10.0 * th_s, 0.3, 0.65, 0.6926, 0.74, 1.1, np.pi / 2.0])))
    def _fhex(th, e=ev_eta):
        w, Om = omega_z_trig_batch(np.array([[np.sin(th), 0.0, np.cos(th)]]), p_leb_hex_n, e)
        return float(-np.dot(c2_fast(w[0]), Om[0]) * np.sin(th))
    val = sum(quad(_fhex, a, b, epsabs=1e-10, epsrel=1e-6, limit=100)[0] for a, b in zip(pts[:-1], pts[1:]))
    I_log_vals.append(val / ev_eta)
log_slope_num = -(I_log_vals[1] - I_log_vals[0])
log_slope_an  = (np.exp(-1.0) / (1.0 - np.exp(-1.0))**2) * np.log(10.0)
assert abs(log_slope_num - log_slope_an) / log_slope_an < 1e-3

th_s4 = np.sqrt(1e-4 / alpha_eff_leb)
pts_f = [0.0, 0.3 * th_s4, th_s4, 3.0 * th_s4, 10.0 * th_s4, 0.1]
flux_hex = 2.0 * np.pi * sum(quad(lambda th: float(omega_z_trig_batch(np.array([[np.sin(th), 0.0, np.cos(th)]]), p_leb_hex_n, 1e-4)[1][0, 0] * np.sin(th)),
                                  a, b, epsrel=1e-6)[0] for a, b in zip(pts_f[:-1], pts_f[1:]))
th_sc = 1e-4 / (2.0 * c14_test)
pts_c = [0.0, th_sc, 5.0 * th_sc, 20.0 * th_sc, 0.03]
flux_trig_cent = 2.0 * np.pi * sum(quad(lambda th: float(omega_z_trig_batch(np.array([[np.sin(th), 0.0, np.cos(th)]]), p_leb_trg_n, 1e-4)[1][0, 0] * np.sin(th)),
                                        a, b, epsrel=1e-6)[0] for a, b in zip(pts_c[:-1], pts_c[1:]))
assert abs(flux_hex - 2.0 * np.pi) / (2.0 * np.pi) < 5e-3
assert abs(flux_trig_cent + np.pi) / np.pi < 1e-2
print(f"  [PASS] c-axis QBT log slope/decade: numeric = {log_slope_num:.5f} vs exact (-c_2'(1) ln 10) = {log_slope_an:.5f}")
print(f"  [PASS] c-axis Berry flux: hex (C14=0) = {flux_hex:+.5f} (+2pi={2*np.pi:+.5f}); trigonal central Dirac (C14!=0) = {flux_trig_cent:+.5f} (-pi={-np.pi:+.5f})")

# 3d. Full 3D trigonal (C14 != 0, c13) Kubo integrator (exact k-by-k with C^inf partition of unity!)
def bump_chi(d, R):
    t = (d - 0.35 * R) / (0.65 * R)
    out = np.ones_like(d)
    m1 = (t > 0.0) & (t < 1.0)
    tm = t[m1]
    e1 = np.exp(-1.0 / tm); e2 = np.exp(-1.0 / (1.0 - tm))
    out[m1] = e2 / (e1 + e2)
    out[t >= 1.0] = 0.0
    return out

def build_composite_gl(knots, n_per_seg):
    knots = sorted(list(set(knots)))
    clean = [knots[0]]
    for x in knots[1:]:
        if x - clean[-1] > 1e-4:
            clean.append(x)
        else:
            clean[-1] = knots[-1] if x == knots[-1] else (clean[-1] if clean[-1] == knots[0] else 0.5 * (clean[-1] + x))
    clean[0] = knots[0]; clean[-1] = knots[-1]
    gx, gw = np.polynomial.legendre.leggauss(n_per_seg)
    xs, ws = [], []
    for a, b in zip(clean[:-1], clean[1:]):
        xs.append(0.5 * (b - a) * gx + 0.5 * (b + a))
        ws.append(0.5 * (b - a) * gw)
    return np.concatenate(xs), np.concatenate(ws)

_CONE_CACHE = {}

def find_degeneracies_wedge(p_n):
    """Automatically locate all acoustic band-touching axes (TA1-TA2 and TA2-LA) in the 1/12th wedge."""
    key = tuple(round(float(x), 10) for x in p_n)
    if key in _CONE_CACHE:
        return _CONE_CACHE[key]
    c11, c12, c13, c14, c33, c44 = p_n
    n_th, n_ph = 181, 121
    ths = np.linspace(0.0, np.pi / 2.0, n_th)
    phs = np.linspace(np.pi / 6.0, np.pi / 2.0, n_ph)
    TH, PH = np.meshgrid(ths, phs, indexing='ij')
    K = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=-1)
    ev = np.linalg.eigvalsh(D_trig_batch(K, c11, c12, c13, c14, c33, c44))
    # Fine 1D scan along both mirror planes phi = pi/6 and pi/2 (catches closely spaced mirror cones)
    t_mir = np.linspace(0.0, np.pi / 2.0, 901)
    ev_mirs = {}
    for ph_val in (np.pi / 6.0, np.pi / 2.0):
        Km = np.stack([np.sin(t_mir) * np.cos(ph_val), np.sin(t_mir) * np.sin(ph_val), np.cos(t_mir)], axis=-1)
        ev_mirs[ph_val] = np.linalg.eigvalsh(D_trig_batch(Km, c11, c12, c13, c14, c33, c44))

    cones = []
    for bidx in (0, 1):  # bidx=0: TA1-TA2 (g10), bidx=1: TA2-LA (g21)
        gap = np.sqrt(ev[..., bidx + 1]) - np.sqrt(ev[..., bidx])
        seeds = [(0.0, np.pi / 2.0)] if bidx == 0 else []
        # 2D local minima (skip i=0 since c-axis theta=0 is already seeded explicitly for TA1-TA2)
        for i in range(1, n_th):
            for j in range(n_ph):
                g0 = gap[i, j]
                if g0 > 0.22:
                    continue
                if g0 <= np.min(gap[max(0, i - 1):min(n_th, i + 2), max(0, j - 1):min(n_ph, j + 2)]) + 1e-12:
                    seeds.append((ths[i], phs[j]))
        # Fine 1D minima along mirror planes phi = pi/6 and phi = pi/2
        for ph_val in (np.pi / 6.0, np.pi / 2.0):
            g_line = np.sqrt(ev_mirs[ph_val][:, bidx + 1]) - np.sqrt(ev_mirs[ph_val][:, bidx])
            for i in range(1, len(t_mir) - 1):
                if g_line[i] < 0.22 and g_line[i] <= g_line[i - 1] and g_line[i] <= g_line[i + 1]:
                    seeds.append((t_mir[i], ph_val))

        def gap_uv(uv, b=bidx):
            u, v = uv; r2 = u * u + v * v
            if r2 >= 1.0:
                return 10.0 + r2
            e = np.linalg.eigvalsh(D_trig_batch(np.array([u, v, np.sqrt(1.0 - r2)]), c11, c12, c13, c14, c33, c44))
            return float(np.sqrt(e[b + 1]) - np.sqrt(e[b]))

        for th_s, ph_s in seeds:
            u0 = np.sin(th_s) * np.cos(ph_s); v0 = np.sin(th_s) * np.sin(ph_s)
            step = 0.004
            init_simp = np.array([[u0, v0], [u0 + step, v0], [u0, v0 + step]])
            res = minimize(gap_uv, [u0, v0], method='Nelder-Mead',
                           options={'initial_simplex': init_simp, 'xatol': 1e-12, 'fatol': 1e-12, 'maxiter': 800})
            if res.fun < 1e-6:
                u, v = res.x
                th_c = np.arcsin(min(1.0, np.hypot(u, v)))
                ph_c = np.arctan2(v, u)
                if th_c < 1e-7:
                    th_c, ph_c = 0.0, np.pi / 2.0
                else:
                    ph_c = ((ph_c + np.pi / 6.0) % (2.0 * np.pi / 3.0)) - np.pi / 6.0
                    if ph_c < np.pi / 6.0 - 1e-9:
                        ph_c = np.pi / 3.0 - ph_c
                    if ph_c > np.pi / 2.0 + 1e-9:
                        ph_c = np.pi - ph_c
                kc = np.array([np.sin(th_c) * np.cos(ph_c), np.sin(th_c) * np.sin(ph_c), np.cos(th_c)])
                if not any(np.linalg.norm(kc - c[2]) < 1e-4 for c in cones):
                    mult = 1.0 if th_c < 1e-6 else (3.0 if (abs(ph_c - np.pi / 6.0) < 1e-4 or abs(ph_c - np.pi / 2.0) < 1e-4) else 6.0)
                    if abs(th_c - np.pi / 2.0) < 1e-5:
                        mult *= 0.5
                    cones.append((th_c, ph_c, kc, mult, res.fun))
    _CONE_CACHE[key] = cones
    return cones

def true_alpha_eff_dl(c11, c12, c13, c33, c44):
    """Dimensionless c-axis QBT splitting stiffness alpha_eff / v_44."""
    c66 = 0.5 * (c11 - c12)
    return 0.5 * (c11 / c44 - c66 / c44 - (c13 / c44 + 1.0)**2 / (c33 / c44 - 1.0))

def compute_3d_hex_kxy(c_SI_hex, T, eta_val, mode='xzyz'):
    """Exact 3D hexagonal (C14 = 0) anisotropic Kubo integral."""
    c11, c12, c13, c33, c44 = c_SI_hex
    v44 = np.sqrt(c44 / rho)
    eta_dim = (eta_val / rho) * (kB * T / (hbar * v44**2))
    p_n = (c11 / c44, c12 / c44, c13 / c44, 0.0, c33 / c44, 1.0)
    alpha_eff = true_alpha_eff_dl(c11, c12, c13, c33, c44)

    ths_s = np.linspace(1e-3, np.pi / 2.0 - 1e-4, 600)
    ev_s = np.linalg.eigvalsh(D_trig_batch(np.stack([np.sin(ths_s), np.zeros_like(ths_s), np.cos(ths_s)], axis=-1), *p_n))
    gaps = np.sqrt(ev_s[:, 1]) - np.sqrt(ev_s[:, 0])
    cr = []
    for i in range(1, len(ths_s) - 1):
        if gaps[i] < gaps[i - 1] and gaps[i] < gaps[i + 1] and gaps[i] < 0.05:
            res = minimize(lambda t: float(np.sqrt(np.linalg.eigvalsh(D_trig_batch(np.array([np.sin(t[0]), 0.0, np.cos(t[0])]), *p_n))[1]) -
                                           np.sqrt(np.linalg.eigvalsh(D_trig_batch(np.array([np.sin(t[0]), 0.0, np.cos(t[0])]), *p_n))[0])),
                           [ths_s[i]], method='Nelder-Mead', options={'xatol': 1e-11})
            if res.fun < 1e-6:
                cr.append(float(res.x[0]))

    I_C, _ = quad(lambda th: np.sin(th) * np.sum(np.linalg.eigvalsh(D_trig_batch(np.array([np.sin(th), 0.0, np.cos(th)]), *p_n))**(-1.5)), 0.0, np.pi / 2.0)
    C_ph_m = (kB**4 * T**3 / (hbar**3 * v44**3)) * (1.0 / (2.0 * np.pi**2)) * (4.0 * np.pi**4 / 15.0) * I_C

    k1, wk1 = np.polynomial.legendre.leggauss(8); k1 = 2.0 * (k1 + 1.0); wk1 *= 2.0
    k2, wk2 = np.polynomial.legendre.leggauss(8); k2 = 4.0 + 10.0 * (k2 + 1.0); wk2 *= 10.0
    kp = np.concatenate([k1, k2]); kw = np.concatenate([wk1, wk2])

    tot_dim = 0.0
    for kv, wk in zip(kp, kw):
        th_star = np.sqrt(eta_dim * kv / max(abs(alpha_eff), 0.05)) if mode == 'xzyz' else 0.05
        knots = [0.0, np.pi / 2.0]
        if mode == 'xzyz':
            for mult in [0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0]:
                if mult * th_star < np.pi / 2.0:
                    knots.append(mult * th_star)
        for tc in cr:
            for off in [-0.08, -0.02, -0.005, -0.001, -2e-4, 0.0, 2e-4, 0.001, 0.005, 0.02, 0.08]:
                t = tc + off
                if 0.0 < t < np.pi / 2.0:
                    knots.append(t)
        ths, wths = build_composite_gl(knots, 10)
        kv_b = kv * np.stack([np.sin(ths), np.zeros_like(ths), np.cos(ths)], axis=-1)
        w_b, Om_b = omega_z_trig_batch(kv_b, p_n, eta_dim, mode=mode)
        ang = np.sum(wths * (-np.sum(c2_fast(w_b) * Om_b, axis=-1) * np.sin(ths)))
        tot_dim += wk * (kv**2) * (1.0 / (2.0 * np.pi**2)) * ang

    kxy_phys = (kB**3 * T**2 / (hbar**2 * v44)) * tot_dim
    kxy_shr = (eta_val / rho) * C_ph_m
    return kxy_phys, kxy_phys / kxy_shr, C_ph_m / T**3, cr

_TRIG_VAL_CACHE = {}

def compute_3d_trig_kxy(c_SI_hex, C14_GPa, T, eta_val, mode='xzyz',
                        n_k=12, n_seg_th=8, n_seg_ph=6, n_u_cone=24, n_psi_cone=24, n_psi_off=96, r_max_cap=0.14):
    """Exact k-by-k 3D trigonal (C14 != 0) Kubo integral via C^inf partition of unity on 1/12th wedge."""
    vkey = (tuple(round(float(x), 3) for x in c_SI_hex), round(float(C14_GPa), 6), round(float(T), 4),
            round(float(eta_val), 12), mode, n_k, n_seg_th, n_seg_ph, n_u_cone, n_psi_cone, n_psi_off, round(float(r_max_cap), 4))
    if vkey in _TRIG_VAL_CACHE:
        return _TRIG_VAL_CACHE[vkey]
    if abs(C14_GPa) < 1e-12:
        kxy, Feff, C3, _ = compute_3d_hex_kxy(c_SI_hex, T, eta_val, mode=mode)
        _TRIG_VAL_CACHE[vkey] = (kxy, Feff, C3, [])
        return _TRIG_VAL_CACHE[vkey]

    c11, c12, c13, c33, c44 = c_SI_hex
    c14 = C14_GPa * 1e9
    v44 = np.sqrt(c44 / rho)
    eta_dim = (eta_val / rho) * (kB * T / (hbar * v44**2))
    p_n = (c11 / c44, c12 / c44, c13 / c44, c14 / c44, c33 / c44, 1.0)
    build_trig_C_tensor(*p_n)  # asserts positive definiteness

    gl_t, gl_wt = np.polynomial.legendre.leggauss(24)
    ths_c = 0.25 * np.pi * (gl_t + 1.0); wths_c = 0.25 * np.pi * gl_wt
    phs_c = np.pi / 6.0 + (np.arange(16) + 0.5) * (np.pi / 3.0 / 16); dph_c = (np.pi / 3.0) / 16
    THc, PHc = np.meshgrid(ths_c, phs_c, indexing='ij')
    Nc = np.stack([np.sin(THc) * np.cos(PHc), np.sin(THc) * np.sin(PHc), np.cos(THc)], axis=-1)
    ev_c = np.linalg.eigvalsh(D_trig_batch(Nc, *p_n))
    I_C_hemi = 6.0 * np.sum((wths_c * np.sin(ths_c))[:, None] * np.sum(ev_c**(-1.5), axis=-1)) * dph_c
    C_ph_m = (kB**4 * T**3 / (hbar**3 * v44**3)) * (1.0 / (4.0 * np.pi**3)) * (4.0 * np.pi**4 / 15.0) * I_C_hemi

    cones = find_degeneracies_wedge(p_n)
    all_c = []
    for (_, _, kc, _, _) in cones:
        orb = []
        for m in range(3):
            v = np.linalg.matrix_power(R_C3z, m) @ kc
            for vv in [v, np.array([-v[0], v[1], v[2]])]:
                if not any(np.linalg.norm(vv - o) < 1e-4 for o in orb):
                    orb.append(vv)
        all_c.extend(orb)
    all_c = np.array(all_c)
    all_c_both = np.vstack([all_c, -all_c])
    fR = []
    for (_, _, kc, _, _) in cones:
        dists = np.arccos(np.clip(all_c_both @ kc, -1.0, 1.0))
        other = dists[dists > 1e-4]
        fR.append(min(r_max_cap, 0.44 * (np.min(other) if len(other) else np.pi / 2.0)))
    cR = []
    for i, (_, _, kc, _, _) in enumerate(cones):
        orb = []
        for m in range(3):
            v = np.linalg.matrix_power(R_C3z, m) @ kc
            for vv in [v, np.array([-v[0], v[1], v[2]])]:
                if not any(np.linalg.norm(vv - o) < 1e-4 for o in orb):
                    orb.append(vv)
        cR.extend([fR[i]] * len(orb))
    cR = np.array(cR)

    thk = [0.0, np.pi / 2.0]; phk = [np.pi / 6.0, np.pi / 2.0]
    for i, (tc, pc, _, _, _) in enumerate(cones):
        for off in [-fR[i], 0.0, fR[i]]:
            if 0.0 < tc + off < np.pi / 2.0:
                thk.append(tc + off)
        if tc > 0.05:
            dp = min(0.25, fR[i] / np.sin(tc))
            for off in [-dp, 0.0, dp]:
                if np.pi / 6.0 < pc + off < np.pi / 2.0:
                    phk.append(pc + off)
    ths, wths = build_composite_gl(thk, n_seg_th)
    phs, wphs = build_composite_gl(phk, n_seg_ph)
    TH, PH = np.meshgrid(ths, phs, indexing='ij')
    Nbg = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=-1).reshape(-1, 3)
    dists = np.arccos(np.clip(Nbg @ all_c.T, -1.0, 1.0))
    dists_a = np.arccos(np.clip(Nbg @ (-all_c.T), -1.0, 1.0))
    chi = np.zeros(len(Nbg))
    for ic in range(len(all_c)):
        chi += bump_chi(dists[:, ic], cR[ic])
        if all_c[ic, 2] < np.sin(cR[ic]) + 0.05:
            chi += bump_chi(dists_a[:, ic], cR[ic])
    wmask = (1.0 - chi).reshape(len(ths), len(phs))
    act = (1.0 - chi) > 1e-14
    Nbg_act = Nbg[act]
    w2d = (((wths * np.sin(ths))[:, None] * wphs[None, :]) * wmask).ravel()[act]

    gl_u, gl_wu = np.polynomial.legendre.leggauss(n_u_cone)
    psi_cache = {}
    for npsi in (n_psi_cone, n_psi_off):
        ps = (np.arange(npsi) + 0.5) * (2.0 * np.pi / npsi)
        psi_cache[npsi] = (np.cos(ps)[None, :], np.sin(ps)[None, :], 2.0 * np.pi / npsi)

    k1, wk1 = np.polynomial.legendre.leggauss(n_k // 2); k1 = 2.0 * (k1 + 1.0); wk1 *= 2.0
    k2, wk2 = np.polynomial.legendre.leggauss(n_k // 2); k2 = 4.0 + 10.0 * (k2 + 1.0); wk2 *= 10.0
    kp = np.concatenate([k1, k2]); kw = np.concatenate([wk1, wk2])

    tot_dim = 0.0
    for kv, wk in zip(kp, kw):
        tot_cones = 0.0
        for i, (tc, pc, kc, mult, _) in enumerate(cones):
            npsi = n_psi_cone if tc < 1e-4 else n_psi_off
            cpsi, spsi, dpsi = psi_cache[npsi]
            Rc = fR[i]
            e1 = np.cross([0.0, 0.0, 1.0], kc)
            e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0.0, 0.0])
            e2 = np.cross(kc, e1)
            r_sc = max(1e-7, min(0.05 * Rc, 1.5 * eta_dim * kv))
            umax = np.arcsinh(Rc / r_sc)
            us = 0.5 * umax * (gl_u + 1.0); wus = 0.5 * umax * gl_wu
            rs = r_sc * np.sinh(us); drs = r_sc * np.cosh(us) * wus
            chis = bump_chi(rs, Rc)
            n_hat = (np.cos(rs)[:, None, None] * kc[None, None, :]
                     + (np.sin(rs)[:, None] * cpsi)[..., None] * e1[None, None, :]
                     + (np.sin(rs)[:, None] * spsi)[..., None] * e2[None, None, :])
            wb, Omb = omega_z_trig_batch(kv * n_hat.reshape(-1, 3), p_n, eta_dim, mode=mode)
            fb = -np.sum(c2_fast(wb) * Omb, axis=-1).reshape(n_u_cone, npsi)
            tot_cones += mult * np.sum((chis * np.sin(rs) * drs)[:, None] * fb) * dpsi
        wbg, Ombg = omega_z_trig_batch(kv * Nbg_act, p_n, eta_dim, mode=mode)
        fbg = -np.sum(c2_fast(wbg) * Ombg, axis=-1)
        bg_w = np.sum(w2d * fbg)
        tot_dim += wk * (kv**2) / (2.0 * np.pi)**3 * 2.0 * (tot_cones + 6.0 * bg_w)

    kxy_phys = (kB**3 * T**2 / (hbar**2 * v44)) * tot_dim
    kxy_shr = (eta_val / rho) * C_ph_m
    res_tuple = (kxy_phys, kxy_phys / kxy_shr, C_ph_m / T**3, cones)
    _TRIG_VAL_CACHE[vkey] = res_tuple
    return res_tuple

# Measured velocity inputs (neither Lebert IXS nor Hauspurg ultrasound measures c13 or C14!)
lebert_base   = (rho * 4500**2, rho * (4500**2 - 2 * 2500**2), rho * 2300**2, rho * 1200**2)  # c11, c12, c33, c44
hauspurg_base = (rho * 3150**2, rho * (3150**2 - 2 * 2450**2), rho * 2900**2, rho * 1350**2)

# Verify analytical satellite Dirac cone angle tan(th_sat) = 4 |C14| / |c11 - c66 - (c13+c44)^2/(c33-c44)|
for name, (c11, c12, c33, c44), c14_s in [("Lebert_IXS", lebert_base, 0.5), ("Hauspurg_US", hauspurg_base, 0.2)]:
    c13 = 0.25 * c33
    ae_dl = true_alpha_eff_dl(c11, c12, c13, c33, c44)
    p_s = (c11 / c44, c12 / c44, c13 / c44, c14_s * 1e9 / c44, c33 / c44, 1.0)
    cs = find_degeneracies_wedge(p_s)
    th_sat_num = min(np.degrees(c[0]) for c in cs if c[0] > 1e-4)
    th_sat_an = np.degrees(np.arctan(2.0 * (c14_s * 1e9 / c44) / abs(ae_dl)))
    assert abs(th_sat_num - th_sat_an) < 0.2
    print(f"  [PASS] Satellite cone angle ({name}, C14={c14_s} GPa, c13=0.25 c33): analytic={th_sat_an:.2f} deg vs exact={th_sat_num:.2f} deg")

# Grid & partition-radius convergence check at the two reviewer benchmarks (c13 = 0.25 c33 assumed, T = 2 K)
leb_025 = (lebert_base[0], lebert_base[1], 0.25 * lebert_base[2], lebert_base[2], lebert_base[3])
hau_025 = (hauspurg_base[0], hauspurg_base[1], 0.25 * hauspurg_base[2], hauspurg_base[2], hauspurg_base[3])

_, F_l0, _, _ = compute_3d_hex_kxy(leb_025, 2.0, eta_Shragai_Bc)
_, F_l5_std, _, _ = compute_3d_trig_kxy(leb_025, 5.0, 2.0, eta_Shragai_Bc)
_, F_l5_fin, _, _ = compute_3d_trig_kxy(leb_025, 5.0, 2.0, eta_Shragai_Bc, n_k=14, n_seg_th=12, n_seg_ph=10, n_u_cone=30, n_psi_cone=28, n_psi_off=144, r_max_cap=0.08)
_, F_h0, _, _ = compute_3d_hex_kxy(hau_025, 2.0, eta_Shragai_Bc)
_, F_h1_std, _, _ = compute_3d_trig_kxy(hau_025, 1.0, 2.0, eta_Shragai_Bc)
_, F_h1_fin, _, _ = compute_3d_trig_kxy(hau_025, 1.0, 2.0, eta_Shragai_Bc, n_k=14, n_seg_th=12, n_seg_ph=10, n_u_cone=30, n_psi_cone=28, n_psi_off=144, r_max_cap=0.08)
_, F_h5_std, _, _ = compute_3d_trig_kxy(hau_025, 5.0, 2.0, eta_Shragai_Bc)
_, F_h5_fin, _, _ = compute_3d_trig_kxy(hau_025, 5.0, 2.0, eta_Shragai_Bc, n_k=14, n_seg_th=12, n_seg_ph=10, n_u_cone=30, n_psi_cone=28, n_psi_off=144, r_max_cap=0.08)
_, F_h7_std, _, _ = compute_3d_trig_kxy(hau_025, 7.0, 2.0, eta_Shragai_Bc)
_, F_h7_fin, _, _ = compute_3d_trig_kxy(hau_025, 7.0, 2.0, eta_Shragai_Bc, n_k=14, n_seg_th=12, n_seg_ph=10, n_u_cone=30, n_psi_cone=28, n_psi_off=144, r_max_cap=0.08)

assert F_l0 < -3.9 and F_l5_fin > 1.15 and abs(F_l5_std - F_l5_fin) / abs(F_l5_fin) < 5e-3
assert F_h0 < -1.7 and F_h1_fin > 1.45 and abs(F_h1_std - F_h1_fin) / abs(F_h1_fin) < 5e-3
assert F_h5_fin > 2.40 and abs(F_h5_std - F_h5_fin) / abs(F_h5_fin) < 5e-3
assert F_h7_fin > 2.30 and abs(F_h7_std - F_h7_fin) / abs(F_h7_fin) < 5e-3
print("\n  [PASS] Trigonal benchmark & convergence checks (assumed c13 = 0.25 c33, T = 2 K, B||c eta = 3.0e-5 Pa s):")
print(f"         Lebert   C14=0 -> {F_l0:+.4f}, C14=5 GPa -> {F_l5_std:+.4f} (fine/rcap=0.08: {F_l5_fin:+.4f}, rel_diff={abs(F_l5_std-F_l5_fin)/abs(F_l5_fin):.2e})")
print(f"         Hauspurg C14=0 -> {F_h0:+.4f}, C14=1 GPa -> {F_h1_std:+.4f} (fine/rcap=0.08: {F_h1_fin:+.4f}, rel_diff={abs(F_h1_std-F_h1_fin)/abs(F_h1_fin):.2e})")
print(f"         Hauspurg C14=5 GPa -> {F_h5_std:+.4f} (fine/rcap=0.08: {F_h5_fin:+.4f}, rel_diff={abs(F_h5_std-F_h5_fin)/abs(F_h5_fin):.2e}); "
      f"C14=7 GPa (incl. TA2-LA cones) -> {F_h7_std:+.4f} (fine/rcap=0.08: {F_h7_fin:+.4f}, rel_diff={abs(F_h7_std-F_h7_fin)/abs(F_h7_fin):.2e})")

# Full 2D (C14, c13) sign phase map for BOTH Lebert IXS and Hauspurg US (T = 2 K, B||c eta = 3.0e-5 Pa s)
for name, (c11, c12, c33, c44), c13_fracs, c14_grid in [
    ("Lebert_IXS",  lebert_base,   [0.00, 0.15, 0.25, 0.40, 0.50, 0.65], [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 7.0]),
    ("Hauspurg_US", hauspurg_base, [0.00, 0.15, 0.25, 0.35, 0.45, 0.60], [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 7.0]),
]:
    c66 = 0.5 * (c11 - c12)
    c14_max = np.sqrt(c44 * c66) / 1e9
    c13_max = np.sqrt((c11 - c66) * c33) / 1e9
    c13_star = (np.sqrt((c11 - c66) * (c33 - c44)) - c44) / 1e9
    print(f"\n  2D (C14, c13) trigonal sign map — {name} (T=2 K, B||c eta_xzyz=3.0e-5 Pa s):")
    print(f"    c11={c11/1e9:.2f}, c12={c12/1e9:.2f}, c66={c66/1e9:.2f}, c33={c33/1e9:.2f}, c44={c44/1e9:.2f} GPa")
    print(f"    Voigt stability: |C14| < {c14_max:.2f} GPa, |c13| < {c13_max:.2f} GPa; multicritical c13* (alpha_eff=0) = {c13_star:.2f} GPa ({c13_star/(c33/1e9):.3f} c33)")
    hdr = "    c13/c33 (GPa) | alpha_eff/v44 | " + " | ".join(f"C14={c:3.1f}" for c in c14_grid) + " | C14^(0) (GPa) | hex ring"
    print(hdr)
    for frac in c13_fracs:
        c13 = frac * c33
        cp = (c11, c12, c13, c33, c44)
        ae_dl = true_alpha_eff_dl(c11, c12, c13, c33, c44)
        _, F0, _, cr = compute_3d_hex_kxy(cp, 2.0, eta_Shragai_Bc)
        vals = [F0]
        for c14 in c14_grid[1:]:
            _, Fv, _, _ = compute_3d_trig_kxy(cp, c14, 2.0, eta_Shragai_Bc)
            vals.append(Fv)
        c14_z_str = "N/A"
        for idx_g in range(len(c14_grid) - 1):
            if vals[idx_g] < 0 and vals[idx_g + 1] > 0:
                c14_z = brentq(lambda x: compute_3d_trig_kxy(cp, x, 2.0, eta_Shragai_Bc)[1],
                               c14_grid[idx_g], c14_grid[idx_g + 1], xtol=1.5e-2)
                c14_z_str = f"{c14_z:5.2f}"
                break
        ring_str = f"{np.degrees(cr[0]):5.1f} deg" if cr else "none"
        print(f"    {frac:4.2f} ({c13/1e9:5.2f}) | {ae_dl:+13.4f} | " + " | ".join(f"{v:+7.2f}" for v in vals) + f" | {c14_z_str:>13s} | {ring_str}")

# Out-of-plane / tilted-field (B_z != 0) magnitude summary across C14, T = 2, 5, 10 K (assumed c13 = 0.25 c33)
print("\n  Out-of-plane / tilted-field (B_z != 0) 3D trigonal Kubo estimates (assumed c13 = 0.25 c33):")
F_2K_Bc_all = []
for name, cp, c14s in [
    ("Lebert_IXS",  leb_025, [0.0, 1.0, 3.0, 5.0, 7.0]),
    ("Hauspurg_US", hau_025, [0.0, 0.5, 1.0, 3.0, 5.0]),
]:
    print(f"    Dataset: {name} (c13 = {cp[2]/1e9:.2f} GPa assumed)")
    for T, eta_v, lbl in [
        (2.0, eta_Shragai_Bc, "B||c 12 T (3.0e-5)"),
        (2.0, eta_Shragai_55, "55 deg pk (1.3e-5)"),
        (5.0, eta_Shragai_Bc, "B||c 12 T (3.0e-5)"),
        (10.0, eta_Shragai_Bc, "B||c 12 T (3.0e-5)"),
    ]:
        print(f"      T={T:4.1f} K, {lbl}:")
        for c14 in c14s:
            kxy, Feff, C3, _ = compute_3d_trig_kxy(cp, c14, T, eta_v, mode='xzyz')
            if T == 2.0 and eta_v == eta_Shragai_Bc:
                F_2K_Bc_all.append(Feff)
            print(f"        C14={c14:3.1f} GPa: F_xzyz={Feff:+7.4f}, kxy/T={kxy/T*1e3:+.5f} mW/(K^2 m) ({kxy/(T*kappa_HQ_3D)*100:+.3f}% k_HQ), C_ph/T^3={C3:.2f}")
    # Also check E1E1 at C14 = 0 and C14 = 5 GPa (T = 5 K, equal scale 3.0e-5 Pa s)
    for c14_e in [0.0, 5.0]:
        kxy_e1, Fe1, _, _ = compute_3d_trig_kxy(cp, c14_e, 5.0, eta_Shragai_Bc, mode='E1E1')
        print(f"      E1E1 T= 5.0 K, C14={c14_e:3.1f} GPa (eta=3.0e-5): F_E1E1={Fe1:+.4f}, kxy/T={kxy_e1/5.0*1e3:+.5f} mW/(K^2 m) ({kxy_e1/(5.0*kappa_HQ_3D)*100:+.4f}% k_HQ)")

F_2K_min, F_2K_max = min(F_2K_Bc_all), max(F_2K_Bc_all)
assert F_2K_min < -3.93 and F_2K_max > 2.40
print(f"\n  [PASS] Trigonal range at B||c, 2 K, c13 = 0.25 c33 (both velocity sets): F_xzyz in [{F_2K_min:+.2f}, {F_2K_max:+.2f}]")
print("         Takes either sign depending on (C14, c13), and away from the sign change has |F_xzyz| > 1")
print("         (larger in magnitude than the single-mode estimate F = 1; contrasts with the 14.7x isotropic benchmark).")


# =============================================================================
# SECTION 4: 2D CONSTRICTION TRANSPORT (HALASZ BEM + INHOMOGENEOUS Q1 FEM)
# =============================================================================
print("\n-----------------------------------------------------------------------")
print("SECTION 4: 2D CONSTRICTION TRANSPORT — BEM & MODEL-DEPENDENT BULK BOUNDS")
print("-----------------------------------------------------------------------")

def build_clover_boundary(D=1.0, rho_c=0.1, n_seg_base=180):
    L = D / 2.0; h = 0.5 * rho_c * D
    if rho_c >= 0.99:
        verts = [(-L, -L), (L, -L), (L, L), (-L, L)]
    else:
        w = min(0.02 * D, 0.25 * h)
        verts = []
        for (sx, sy) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            phi_c = np.arctan2(sy, sx)
            u_rad = np.array([np.cos(phi_c), np.sin(phi_c)])
            u_tan = np.array([-np.sin(phi_c), np.cos(phi_c)])
            def ray_sq(off):
                pt0 = off * u_tan
                ts = [(L - pt0[ax]) / u_rad[ax] if u_rad[ax] > 0 else (-L - pt0[ax]) / u_rad[ax] for ax in [0, 1]]
                return tuple(min(ts) * u_rad + pt0)
            verts.extend([ray_sq(-w), tuple(h * u_rad - 0.5 * w * u_tan), tuple(h * u_rad + 0.5 * w * u_tan), ray_sq(+w)])
    V = np.array(verts); nV = len(V)
    perim = sum(np.linalg.norm(V[(i + 1) % nV] - V[i]) for i in range(nV))
    pts = []
    for i in range(nV):
        p0, p1 = V[i], V[(i + 1) % nV]; elen = np.linalg.norm(p1 - p0)
        ns = max(4 if elen < 0.08 * D else 14, int(np.ceil(n_seg_base * elen / perim)))
        for k in range(ns):
            pts.append((1.0 - k / ns) * p0 + (k / ns) * p1)
    return np.array(pts)

def solve_bem_hybrid(pts, ell, kappa_xx=1.0, kappa_edge=1e-3, kappa_xy_bulk=0.0, D=1.0):
    N = len(pts); r0 = pts; r1 = np.roll(pts, -1, axis=0)
    dr = r1 - r0; d = np.linalg.norm(dr, axis=1); R = 0.5 * (r0 + r1)
    G = np.zeros((N, N)); dG = np.zeros((N, N))
    t_hat = dr / d[:, None]
    for j in range(N):
        a = r0 - R[j]; b = r1 - R[j]
        cross = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        dot = a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1]
        dG[j, :] = np.arctan2(cross, dot) / (2.0 * np.pi); dG[j, j] = -0.5
        s0 = np.sum(a * t_hat, axis=1); s1 = s0 + d
        hp = np.abs(a[:, 0] * t_hat[:, 1] - a[:, 1] * t_hat[:, 0])
        r0s = np.sum(a**2, axis=1); r1s = np.sum(b**2, axis=1)
        m = np.arange(N) != j
        G[j, m] = (0.5 * (s1[m] * np.log(np.maximum(r1s[m], 1e-30)) - s0[m] * np.log(np.maximum(r0s[m], 1e-30)))
                   - d[m] + hp[m] * (np.arctan2(s1[m], hp[m]) - np.arctan2(s0[m], hp[m]))) / (2.0 * np.pi)
        G[j, j] = (d[j] / (2.0 * np.pi)) * (np.log(d[j] / 2.0) - 1.0)
    Dmat = np.zeros((N, N))
    for j in range(N):
        jm, jp = (j - 1) % N, (j + 1) % N
        Dmat[j, j] = 1.0 / (d[j] + d[jm]) - 1.0 / (d[j] + d[jp])
        Dmat[j, jp] = +1.0 / (d[j] + d[jp]); Dmat[j, jm] = -1.0 / (d[j] + d[jm])
    L = D / 2.0
    is_h = (R[:, 0] < -L + 1e-6) & (np.abs(R[:, 1]) < 0.35 * D)
    is_b = (R[:, 0] > +L - 1e-6) & (np.abs(R[:, 1]) < 0.35 * D)
    pf = 1.0 / np.sum(d[is_h])
    A = np.zeros((3 * N, 3 * N)); rhs = np.zeros(3 * N)
    A[0:N, 0:N] = dG; A[0:N, 2 * N:3 * N] = -G
    A[N:2 * N, 0:N] = -np.eye(N); A[N:2 * N, N:2 * N] = np.eye(N) + ell * Dmat
    for j in range(N):
        row = 2 * N + j
        if is_b[j]:
            A[row, j] = 1.0
        else:
            A[row, 2 * N + j] = kappa_xx
            A[row, 0:N] += kappa_xy_bulk * Dmat[j, :]
            A[row, N:2 * N] += kappa_edge * Dmat[j, :]
            rhs[row] = pf if is_h[j] else 0.0
    sol = np.linalg.solve(A, rhs)
    T_b = sol[0:N]
    iA = np.argmin(R[:, 0]**2 + (R[:, 1] - L)**2)
    iB = np.argmin(R[:, 0]**2 + (R[:, 1] + L)**2)
    return T_b[iA], T_b[iB]

def bem_Lambda(pts, ell, k_edge=1e-3, k_bulk=0.0):
    TAp, TBp = solve_bem_hybrid(pts, +ell, 1.0, +k_edge, +k_bulk)
    TAm, TBm = solve_bem_hybrid(pts, -ell, 1.0, -k_edge, -k_bulk)
    return -0.5 * ((TAp - TBp) - (TAm - TBm))

lam0 = 1e-3 / (1.0 + 1e-6)
pts_map = {rc: build_clover_boundary(1.0, rc, 180) for rc in [1.0, 0.117, 0.093, 0.046]}

print("  4a. Halasz 2D BEM chiral-edge enhancement theta(ell/D, rho):")
for el in [0.05, 0.20, 0.50, 1.00, 2.00]:
    th_vals = {rc: bem_Lambda(pts_map[rc], el, 1e-3, 0.0) / lam0 for rc in [1.0, 0.117, 0.093, 0.046]}
    print(f"      ell/D={el:4.2f}: rho=1.000 -> {th_vals[1.0]:6.3f}, rho=0.117 -> {th_vals[0.117]:6.3f}, "
          f"rho=0.093 -> {th_vals[0.093]:6.3f} ({th_vals[0.093]/th_vals[1.0]:5.1f}x), rho=0.046 -> {th_vals[0.046]:6.3f}")

for (rc, el) in [(1.0, 0.20), (0.093, 0.20), (0.093, 1.00)]:
    L_hyb = bem_Lambda(pts_map[rc], el, 1e-3, 5e-4)
    L_e   = bem_Lambda(pts_map[rc], el, 1e-3, 0.0)
    L_b   = bem_Lambda(pts_map[rc], 0.0, 0.0, 5e-4)
    rel = abs(L_hyb - (L_e + L_b)) / abs(L_hyb)
    assert rel < 1e-3
    print(f"  [PASS] Hybrid superposition (rho={rc:.3f}, ell/D={el:.2f}): rel_err = {rel:.2e} (O(theta_H^2))")

def solve_fem_clover(M, rho_c, kxx_fn, kyy_fn, kxy_fn, D=1.0):
    L = D / 2.0; dx = D / M
    xs = np.linspace(-L, L, M + 1); ys = np.linspace(-L, L, M + 1)
    xc = 0.5 * (xs[:-1] + xs[1:]); yc = 0.5 * (ys[:-1] + ys[1:])
    XX, YY = np.meshgrid(xc, yc, indexing='ij')
    if rho_c >= 0.99:
        active = np.ones((M, M), dtype=bool)
    else:
        h = 0.5 * rho_c * D; ws = max(1.5 * dx, min(0.03 * D, 0.3 * h))
        r_el = np.hypot(XX, YY)
        d1 = np.abs(XX - YY) / np.sqrt(2.0); d2 = np.abs(XX + YY) / np.sqrt(2.0)
        active = ~((r_el > h) & ((d1 < ws) | (d2 < ws)))
    used = np.zeros((M + 1, M + 1), dtype=bool)
    used[:-1, :-1] |= active; used[1:, :-1] |= active; used[:-1, 1:] |= active; used[1:, 1:] |= active
    nid = -np.ones((M + 1, M + 1), dtype=int)
    coords = np.argwhere(used)
    for k, (i, j) in enumerate(coords): nid[i, j] = k
    nn = len(coords)
    gp = [-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)]
    xi_n = [-1, 1, 1, -1]; eta_n = [-1, -1, 1, 1]
    Sxx = np.zeros((4, 4)); Syy = np.zeros((4, 4)); Sxy = np.zeros((4, 4))
    for xi in gp:
        for eta in gp:
            dNx = np.array([0.25 * xi_n[a] * (1 + eta_n[a] * eta) for a in range(4)]) * (2.0 / dx)
            dNy = np.array([0.25 * eta_n[a] * (1 + xi_n[a] * xi) for a in range(4)]) * (2.0 / dx)
            wj = (dx / 2.0)**2
            Sxx += wj * np.outer(dNx, dNx); Syy += wj * np.outer(dNy, dNy)
            Sxy += wj * (np.outer(dNx, dNy) - np.outer(dNy, dNx))
    Kxx = kxx_fn(XX, YY, active, dx); Kyy = kyy_fn(XX, YY, active, dx); Kxy = kxy_fn(XX, YY, active, dx)
    ei, ej = np.where(active)
    eln = np.stack([nid[ei, ej], nid[ei + 1, ej], nid[ei + 1, ej + 1], nid[ei, ej + 1]], axis=1)
    rows = np.repeat(eln, 4, axis=1).ravel(); cols = np.tile(eln, (1, 4)).ravel()

    def run(sgn):
        vals = (Kxx[ei, ej][:, None, None] * Sxx[None, :, :]
                + Kyy[ei, ej][:, None, None] * Syy[None, :, :]
                + (sgn * Kxy[ei, ej])[:, None, None] * Sxy[None, :, :]).ravel()
        A = csr_matrix((vals, (rows, cols)), shape=(nn, nn)).tolil()
        rhs = np.zeros(nn)
        hn = [nid[0, j] for j in range(M + 1) if nid[0, j] >= 0 and abs(ys[j]) <= 0.35 * D + 1e-12]
        wh = np.ones(len(hn)); wh[0] = 0.5; wh[-1] = 0.5; wh /= np.sum(wh)
        for n, w in zip(hn, wh): rhs[n] += w
        bn = [nid[M, j] for j in range(M + 1) if nid[M, j] >= 0 and abs(ys[j]) <= 0.35 * D + 1e-12]
        for n in bn: A.rows[n] = [n]; A.data[n] = [1.0]; rhs[n] = 0.0
        T_sol = spsolve(A.tocsr(), rhs)
        mid = M // 2
        return T_sol[nid[mid, M]], T_sol[nid[mid, 0]]
    TAp, TBp = run(+1.0); TAm, TBm = run(-1.0)
    return -0.5 * ((TAp - TBp) - (TAm - TBm))

def solve_bar_aniso_fem(Mx, My, Lx, Ly, rho_c, kxx0, kyy0, kxy0):
    dx = Lx / Mx; dy = Ly / My
    xs = np.linspace(-Lx/2, Lx/2, Mx + 1); ys = np.linspace(-Ly/2, Ly/2, My + 1)
    xc = 0.5 * (xs[:-1] + xs[1:]); yc = 0.5 * (ys[:-1] + ys[1:])
    XX, YY = np.meshgrid(xc, yc, indexing='ij')
    active = np.ones((Mx, My), dtype=bool) if rho_c >= 0.99 else ~((np.abs(XX) < max(1.5*dx, 0.03*Ly)) & (np.abs(YY) > 0.5*rho_c*Ly))
    used = np.zeros((Mx + 1, My + 1), dtype=bool)
    used[:-1, :-1] |= active; used[1:, :-1] |= active; used[:-1, 1:] |= active; used[1:, 1:] |= active
    nid = -np.ones((Mx + 1, My + 1), dtype=int)
    coords = np.argwhere(used)
    for k, (i, j) in enumerate(coords): nid[i, j] = k
    nn = len(coords)
    gp = [-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)]
    xi_n = [-1, 1, 1, -1]; eta_n = [-1, -1, 1, 1]
    Sxx = np.zeros((4, 4)); Syy = np.zeros((4, 4)); Sxy = np.zeros((4, 4))
    for xi in gp:
        for eta in gp:
            dNx = np.array([0.25 * xi_n[a] * (1 + eta_n[a] * eta) for a in range(4)]) * (2.0 / dx)
            dNy = np.array([0.25 * eta_n[a] * (1 + xi_n[a] * xi) for a in range(4)]) * (2.0 / dy)
            wj = (dx / 2.0) * (dy / 2.0)
            Sxx += wj * np.outer(dNx, dNx); Syy += wj * np.outer(dNy, dNy)
            Sxy += wj * (np.outer(dNx, dNy) - np.outer(dNy, dNx))
    ei, ej = np.where(active)
    eln = np.stack([nid[ei, ej], nid[ei + 1, ej], nid[ei + 1, ej + 1], nid[ei, ej + 1]], axis=1)
    rows = np.repeat(eln, 4, axis=1).ravel(); cols = np.tile(eln, (1, 4)).ravel()
    def run(sgn):
        Kel = kxx0 * Sxx + kyy0 * Syy + (sgn * kxy0) * Sxy
        vals = np.broadcast_to(Kel, (len(ei), 4, 4)).ravel()
        A = csr_matrix((vals, (rows, cols)), shape=(nn, nn)).tolil()
        rhs = np.zeros(nn); rhs[nid[0, My // 2]] = 1.0
        nb = nid[Mx, My // 2]; A.rows[nb] = [nb]; A.data[nb] = [1.0]; rhs[nb] = 0.0
        T_sol = spsolve(A.tocsr(), rhs)
        return T_sol[nid[Mx // 4, My]], T_sol[nid[Mx // 4, 0]]
    TAp, TBp = run(+1.0); TAm, TBm = run(-1.0)
    return abs(0.5 * ((TAp - TBp) - (TAm - TBm)))

print("\n  4b. Exact Kurumaji Anisotropy + Constriction Invariance (homogeneous local-diffusive 2D PDE, 3:1 bar):")
for (kx0, ky0) in [(1.0, 1.0), (1.0, 0.5), (1.0, 2.0), (1.5, 0.4)]:
    lex = 1e-3 / (kx0 * ky0 + 1e-6)
    r1 = solve_bar_aniso_fem(96, 32, 3.0, 1.0, 1.0, kx0, ky0, 1e-3) / lex
    r2 = solve_bar_aniso_fem(96, 32, 3.0, 1.0, 0.25, kx0, ky0, 1e-3) / lex
    assert abs(r1 - 1.0) < 1e-3 and abs(r2 - 1.0) < 1e-3
    print(f"      [PASS] (kxx={kx0:.1f}, kyy={ky0:.1f}): rho=1.0 -> {r1:.6f}, rho=0.25 -> {r2:.6f}")

const_f = lambda val: (lambda X, Y, act, dx: np.full_like(X, val))
def make_casimir(ell_D):
    def f(X, Y, act, dx):
        pad = np.pad(act, 1, mode='constant', constant_values=False)
        dw = distance_transform_edt(pad)[1:-1, 1:-1] * dx
        return 1.0 / (1.0 + ell_D / np.maximum(2.0 * dw, dx))
    return f

print("\n  4c. Model-dependent Casimir/Knudsen bound (local Matthiessen wall-distance model, constant k_xy, chosen ell_ph, D = 1.0 mm):")
for ell_um in [10.0, 15.0, 50.0]:
    kf = make_casimir(ell_um / 1000.0)
    Lp  = solve_fem_clover(120, 1.0, kf, kf, const_f(1e-3))
    L3  = solve_fem_clover(120, 0.117, kf, kf, const_f(1e-3))
    L2a = solve_fem_clover(120, 0.093, kf, kf, const_f(1e-3))
    L2b = solve_fem_clover(120, 0.046, kf, kf, const_f(1e-3))
    print(f"      ell_ph={ell_um:4.1f} um: Enh(rho=0.117)={L3/Lp:.3f}x, Enh(rho=0.093)={L2a/Lp:.3f}x, Enh(rho=0.046)={L2b/Lp:.3f}x")

def make_fib_damage(w_fib_D, r_dmg, rho_c):
    def f(X, Y, act, dx):
        if rho_c >= 0.99:
            return np.ones_like(X)
        h = 0.5 * rho_c; ws = max(1.5 * dx, min(0.03, 0.3 * h))
        r_el = np.hypot(X, Y)
        d1 = np.abs(X - Y) / np.sqrt(2.0); d2 = np.abs(X + Y) / np.sqrt(2.0)
        in_slit = (r_el > h) & ((d1 < ws) | (d2 < ws))
        ds = distance_transform_edt(~in_slit) * dx
        k = np.ones_like(X); k[ds < w_fib_D] = r_dmg
        return k
    return f

print("\n  4d. Model-dependent static FIB sidewall damage layer (chosen w_FIB, r_dmg; T-independent boost):")
for (w_um, r_d) in [(10.0, 0.5), (10.0, 0.2), (20.0, 0.5)]:
    La = solve_fem_clover(120, 0.093, make_fib_damage(w_um/1000.0, r_d, 0.093), make_fib_damage(w_um/1000.0, r_d, 0.093), const_f(1e-3))
    Lb = solve_fem_clover(120, 0.046, make_fib_damage(w_um/1000.0, r_d, 0.046), make_fib_damage(w_um/1000.0, r_d, 0.046), const_f(1e-3))
    print(f"      w_FIB={w_um:4.1f} um, r_dmg={r_d:.1f}: Enh(rho=0.093)={La/1e-3:.3f}x, Enh(rho=0.046)={Lb/1e-3:.3f}x")

ell_H_shr = np.sqrt((eta_Shragai_Bc / (rho * 1350.0)) * 15e-6)
ell_H_dhak = np.sqrt((4.8e-4 / (rho * 1350.0)) * 50e-6)
assert (ell_H_shr / 50e-6)**2 < 1e-7
print("\n  4e. Hydrodynamic Gurzhi Hall viscous-length estimate (chosen eta_H, ell_ph, v_s = 1350 m/s):")
print(f"      Shragai scale (3.0e-5 Pa s, l_ph=15 um): ell_H = {ell_H_shr*1e9:.2f} nm, (ell_H/50 um)^2 = {(ell_H_shr/50e-6)**2:.2e}")
print(f"      Dhakal max    (4.8e-4 Pa s, l_ph=50 um): ell_H = {ell_H_dhak*1e9:.2f} nm, (ell_H/50 um)^2 = {(ell_H_dhak/50e-6)**2:.2e}")
print("  [NOTE] Bounds 4b-4e depend on chosen ell_ph, FIB damage widths, and 2D diffusive/hydrodynamic models;")
print("         they disfavour those tested bulk-phonon mechanisms, but are NOT model-independent and do NOT by themselves require a chiral edge carrier.")


# =============================================================================
# SECTION 5: XING ET AL. (2410.18342) MEAN-FREE-PATH AUDIT & BENCHMARK CONTRAST
# =============================================================================
print("\n-----------------------------------------------------------------------")
print("SECTION 5: XING ET AL. (2410.18342) MEAN-FREE-PATH AUDIT & BENCHMARK")
print("-----------------------------------------------------------------------")
C_ph_5K = C_vol_T3 * 5.0**3
ell_ph_xing = 3.0 * 8.0 / (C_ph_5K * v_ph_Bruin)
ell_ph_xing_rms = 3.0 * 8.0 / (C_ph_5K * 2500.0)
ell_ph_xing_za = 3.0 * 8.0 / (C_ph_5K * 1200.0)
assert ell_ph_xing < 1e-5
print("  [PASS] Xing et al. (T=5.0 K, kxx=8 W/(K m)):")
print(f"         ell_ph = {ell_ph_xing*1e6:.2f} um (v=1700 m/s), {ell_ph_xing_rms*1e6:.2f} um (v=2500), {ell_ph_xing_za*1e6:.2f} um (v=1200) << L ~ 1000 um")
print("         Questions Xing et al.'s ballistic-regime reading (ell_ph ~ L); does NOT replace their edge-phonon")
print("         decoupling mechanism or newly resolve the narrowing (compatible with Ye et al. in diffusive phonon regime).")

ell_1p8 = 0.55e-3
print("  Ye-Halasz ell(T) = ell(1.8 K)*(1.8/T)^5 from Sample 3 (rho=0.117, D=1 mm, peak at 1.8 K):")
for Tv in [1.5, 1.8, 2.0, 3.0, 5.0]:
    print(f"         T={Tv:3.1f} K => ell = {ell_1p8*(1.8/Tv)**5*1e3:.4f} mm")

print("\n  Benchmark contrast (out-of-plane / tilted B_z != 0 only, Bruin C_ph/T^3 = 22.22):")
print("  Single-mode estimate (F=1) vs. 3D Isotropic Benchmark (r=2.41, eta_E1E1=0; NOT real trigonal alpha-RuCl3,")
print(f"  where 3D trigonal runs at B||c, 2 K, c13=0.25 c33 give F_xzyz in [{F_2K_min:+.2f}, {F_2K_max:+.2f}]):")
for lbl, eta_v in [("B||c 12 T (3.0e-5 Pa s)", eta_Shragai_Bc), ("55 deg peak (1.3e-5 Pa s)", eta_Shragai_55)]:
    print(f"    {lbl}:")
    for Tv in [2.0, 5.0, 10.0]:
        k_cl_T = (eta_v / rho) * (C_vol_T3 * Tv**3) / Tv
        k_iso_T = F_tot_an * k_cl_T
        print(f"      T={Tv:4.1f} K: single-mode (F=1) = {k_cl_T*1e3:.5f} mW/(K^2 m) ({k_cl_T/kappa_HQ_3D*100:.3f}% k_HQ), "
              f"iso benchmark (r=2.41, eta_E1E1=0) = {k_iso_T*1e3:.5f} mW/(K^2 m) ({k_iso_T/kappa_HQ_3D*100:.4f}% k_HQ)")

elapsed = time.time() - t0_total
print("\n=======================================================================")
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f} s (exit code 0).")
print("=======================================================================")
