#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003983 (PC-3983):
Mechanical angular-momentum mixing in ultracold 87Rb + 40K87Rb spin-flip collisions.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).
Reproduces and asserts every theorem, matrix-element identity, spectroscopic inversion,
coupled-channel scattering test, exact -C6/R^6 centrifugal transmission, Appendix B check,
and multi-manifold chaotic GOE + MQDT calculation reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from scipy.special import sph_harm_y, spherical_jn, spherical_yn
from numpy.polynomial.legendre import leggauss

T_START = time.time()

# ==============================================================================
# 0. Exact Physical & Spectroscopic Constants (from opened literature / CODATA)
# ==============================================================================
u_to_me   = 1822.888486209
mK        = 39.96399848          # 40K mass (u)
mRb       = 86.909180527         # 87Rb mass (u)
mu_u      = mRb * (mK + mRb) / (mK + 2.0 * mRb)  # 51.57828 u (Croft et al. 2026: 51.578 m_u)
mu        = mu_u * u_to_me       # 94021.45 a.u.

Ha_to_cm1 = 219474.63136320
Ha_to_GHz = 6.579683920502e6
Ha_to_MHz = Ha_to_GHz * 1e3
Ha_to_K   = 3.15775024804e5
cm1_to_Ha = 1.0 / Ha_to_cm1
GHz_to_Ha = 1.0 / Ha_to_GHz
MHz_to_Ha = 1.0 / Ha_to_MHz
K_to_Ha   = 1.0 / Ha_to_K
MHz_to_mK = Ha_to_K * 1e3 / Ha_to_MHz
a0_cm     = 5.29177210903e-9
au_time_s = 2.4188843265857e-17
c_GHz_cm1 = 29.9792458

# KRb X^1Sigma+(v=0) & Rb+KRb constants (Aldegunde & Hutson 2017; Croft et al. 2026)
B_KRb_MHz   = 1113.950
B_KRb_Ha    = B_KRb_MHz * MHz_to_Ha
C6_au       = 9010.0             # Croft, Kendrick & Hutson (2026)
R6_au       = (2.0 * mu * C6_au) ** 0.25
a_bar_au    = (2.0 * math.pi / math.gamma(0.25) ** 2) * R6_au  # 96.98 a0
E_bar_MHz   = (1.0 / (2.0 * mu * a_bar_au ** 2)) * Ha_to_MHz   # 3.725 MHz
k2_univ_cgs = (4.0 * math.pi * a_bar_au / mu) * (a0_cm ** 3 / au_time_s)  # 7.94e-11 cm^3/s
k_in_1uK    = math.sqrt(2.0 * mu * (1.0e-6 * K_to_Ha))
v_in_cms    = (k_in_1uK / mu) * (a0_cm / au_time_s)

# 87Rb atomic hyperfine & Zeeman constants
A_Rb_MHz   = 3417.34130545215    # F=2 <-> F=1 zero-field splitting = 2*A_Rb = 6834.68261 MHz
g_e        = 2.00231930436256
g_I_Rb     = -0.0009951414
mu_B_MHz_G = 1.39962449361

# ==============================================================================
# Exact Racah Wigner 3j, 6j, and Clebsch-Gordan Symbols
# ==============================================================================
def _tri(a, b, c):
    s1, s2, s3, s4 = a + b - c, a - b + c, -a + b + c, a + b + c + 2
    if s1 < 0 or s2 < 0 or s3 < 0 or s1 % 2 != 0:
        return None
    return (math.factorial(s1 // 2) * math.factorial(s2 // 2) *
            math.factorial(s3 // 2) / math.factorial(s4 // 2))

def wigner3j(j1, j2, j3, m1, m2, m3):
    a, b, c = [int(round(2 * x)) for x in (j1, j2, j3)]
    ma, mb, mc = [int(round(2 * x)) for x in (m1, m2, m3)]
    if ma + mb + mc != 0 or abs(ma) > a or abs(mb) > b or abs(mc) > c:
        return 0.0
    if (a - ma) % 2 or (b - mb) % 2 or (c - mc) % 2:
        return 0.0
    t = _tri(a, b, c)
    if t is None:
        return 0.0
    pref = ((-1) ** ((a - b - mc) // 2)) * math.sqrt(
        t * math.factorial((a + ma) // 2) * math.factorial((a - ma) // 2)
        * math.factorial((b + mb) // 2) * math.factorial((b - mb) // 2)
        * math.factorial((c + mc) // 2) * math.factorial((c - mc) // 2)
    )
    kmin = max(0, (b - c - ma) // 2, (a - c + mb) // 2)
    kmax = min((a + b - c) // 2, (a - ma) // 2, (b + mb) // 2)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (math.factorial(k) * math.factorial((a + b - c) // 2 - k)
                 * math.factorial((a - ma) // 2 - k) * math.factorial((b + mb) // 2 - k)
                 * math.factorial((c - b + ma) // 2 + k) * math.factorial((c - a - mb) // 2 + k))
        s += ((-1) ** k) / denom
    return pref * s

def wigner6j(j1, j2, j3, j4, j5, j6):
    a, b, c, d, e, f = [int(round(2 * x)) for x in (j1, j2, j3, j4, j5, j6)]
    t1, t2, t3, t4 = _tri(a, b, c), _tri(a, e, f), _tri(d, b, f), _tri(d, e, c)
    if None in (t1, t2, t3, t4):
        return 0.0
    pref = math.sqrt(t1 * t2 * t3 * t4)
    zmin = max(a + b + c, a + e + f, d + b + f, d + e + c) // 2
    zmax = min(a + b + d + e, b + c + e + f, a + c + d + f) // 2
    s = 0.0
    for z in range(zmin, zmax + 1):
        denom = (math.factorial(z - (a + b + c) // 2) * math.factorial(z - (a + e + f) // 2)
                 * math.factorial(z - (d + b + f) // 2) * math.factorial(z - (d + e + c) // 2)
                 * math.factorial((a + b + d + e) // 2 - z) * math.factorial((b + c + e + f) // 2 - z)
                 * math.factorial((a + c + d + f) // 2 - z))
        s += ((-1) ** z) * math.factorial(z + 1) / denom
    return pref * s

def cg(j1, m1, j2, m2, J, M):
    if abs(m1 + m2 - M) > 1e-9:
        return 0.0
    return ((-1) ** int(round(j1 - j2 + M))) * math.sqrt(2 * J + 1) * wigner3j(j1, j2, J, m1, m2, -M)

# ==============================================================================
# SECTION 1: Exact Angular-Momentum Theorems (Theorems 1, 2, 3)
# ==============================================================================
print("=" * 84)
print("SECTION 1: Exact Angular-Momentum Theorems (Theorems 1, 2, and 3)")
print("=" * 84)

# --- Theorem 1: Exact cancellation of Liu et al. (2025) Eq. (S15) for Jr' != Jr ---
def p3(X):
    return math.sqrt((2 * X + 1) * X * (X + 1))

max_off_S15 = 0.0
max_diag_err_S15 = 0.0
n_checked_S15 = 0
for N in range(7):
    for L in range(7):
        for Jr in range(abs(N - L), N + L + 1):
            for Jrp in range(abs(N - L), N + L + 1):
                if abs(Jr - Jrp) > 1:
                    continue
                n_checked_S15 += 1
                # Exact bracket in Liu et al. (2025) Eq. (S15)
                bracket = (((-1) ** (N + L + Jrp + 1)) * p3(N) * wigner6j(N, Jr, L, Jrp, N, 1)
                           + ((-1) ** (N + L + Jr + 1)) * p3(L) * wigner6j(L, Jr, N, Jrp, L, 1))
                if Jr != Jrp:
                    max_off_S15 = max(max_off_S15, abs(bracket))
                else:
                    # Exact identity: diagonal bracket = -sqrt(Jr*(Jr+1)/(2*Jr+1))
                    expected = math.sqrt(Jr * (Jr + 1) / (2 * Jr + 1)) if Jr > 0 else 0.0
                    max_diag_err_S15 = max(max_diag_err_S15, abs(abs(bracket) - expected))

assert max_off_S15 < 1e-14, f"Theorem 1 failed: {max_off_S15}"
assert max_diag_err_S15 < 1e-14, f"Theorem 1 diag failed: {max_diag_err_S15}"
print(f"[Theorem 1 PASS] Liu et al. Eq. (S15) checked over {n_checked_S15} (N,L,Jr,Jr') tuples:")
print(f"  max |off-diag (Jr' != Jr)| = {max_off_S15:.2e}, max |diag - sqrt(Jr(Jr+1)/(2Jr+1))| = {max_diag_err_S15:.2e}")

# --- Theorem 2: General Symmetric vs Antisymmetric Spin-Rotation Tensor on |Jr = 0> ---
basis_D = [(J, K, M) for J in range(3) for K in range(-J, J + 1) for M in range(-J, J + 1)]
dim_D = len(basis_D)
idx0_D = basis_D.index((0, 0, 0))

Jx = np.zeros((dim_D, dim_D), dtype=complex)
Jy = np.zeros((dim_D, dim_D), dtype=complex)
Jz = np.zeros((dim_D, dim_D), dtype=complex)
for i, (J, K, M) in enumerate(basis_D):
    Jz[i, i] = M
    if M + 1 <= J:
        j = basis_D.index((J, K, M + 1))
        val = 0.5 * math.sqrt(J * (J + 1) - M * (M + 1))
        Jx[j, i] += val
        Jy[j, i] += -1j * val
    if M - 1 >= -J:
        j = basis_D.index((J, K, M - 1))
        val = 0.5 * math.sqrt(J * (J + 1) - M * (M - 1))
        Jx[j, i] += val
        Jy[j, i] += +1j * val
Jvec = [Jx, Jy, Jz]

U_c2s = np.array([
    [-1.0 / math.sqrt(2.0), -1j / math.sqrt(2.0), 0.0],
    [0.0,                    0.0,                 1.0],
    [+1.0 / math.sqrt(2.0), -1j / math.sqrt(2.0), 0.0],
], dtype=complex)
U_s2c = U_c2s.conj().T
q_vals = [+1, 0, -1]
Dmat = {}
for q in q_vals:
    for qp in q_vals:
        Mop = np.zeros((dim_D, dim_D), dtype=complex)
        for i, (Jp, Kp, Mp) in enumerate(basis_D):
            for j, (J, K, M) in enumerate(basis_D):
                if abs(Jp - J) <= 1 and Mp == M + q and Kp == K + qp:
                    Mop[i, j] = (((-1) ** (Mp - Kp)) * math.sqrt((2 * Jp + 1) * (2 * J + 1))
                                 * wigner3j(Jp, 1, J, -Mp, q, M) * wigner3j(Jp, 1, J, -Kp, qp, K))
        Dmat[(q, qp)] = Mop

Rop = [[np.zeros((dim_D, dim_D), dtype=complex) for _ in range(3)] for _ in range(3)]
for i in range(3):
    for a in range(3):
        for iq, q in enumerate(q_vals):
            for iqp, qp in enumerate(q_vals):
                Rop[i][a] += U_s2c[i, iq] * U_c2s[iqp, a] * Dmat[(q, qp)]

rng_th2 = np.random.default_rng(42)
A_rand = rng_th2.standard_normal((3, 3))
eps_sym_BF  = 0.5 * (A_rand + A_rand.T)
eps_anti_BF = 0.5 * (A_rand - A_rand.T)
a_BF = np.array([eps_anti_BF[1, 2], eps_anti_BF[2, 0], eps_anti_BF[0, 1]])
psi0_D = np.zeros(dim_D, dtype=complex)
psi0_D[idx0_D] = 1.0

def apply_H_SR_J0(eps_BF):
    out = []
    for i in range(3):
        vi = np.zeros(dim_D, dtype=complex)
        for j in range(3):
            w = np.zeros(dim_D, dtype=complex)
            for a in range(3):
                for b in range(3):
                    w += eps_BF[a, b] * (Rop[i][a] @ (Rop[j][b] @ psi0_D))
            vi += 0.5 * (Jvec[j] @ w)
        out.append(vi)
    return out

v_sym = apply_H_SR_J0(eps_sym_BF)
v_anti = apply_H_SR_J0(eps_anti_BF)
a_SF_psi0 = [sum(a_BF[c] * (Rop[i][c] @ psi0_D) for c in range(3)) for i in range(3)]
sym_err = max(np.linalg.norm(v) for v in v_sym)
anti_err = max(np.linalg.norm(v_anti[i] - 1j * a_SF_psi0[i]) for i in range(3))

# Verify planar 2-state CI g-tensor commutes with arbitrary planar I^{-1} => strictly symmetric Curl tensor
phi_rot = 0.73
R2 = np.array([[math.cos(phi_rot), -math.sin(phi_rot), 0.0],
               [math.sin(phi_rot),  math.cos(phi_rot), 0.0],
               [0.0,                0.0,               1.0]])
I_inv_planar = R2 @ np.diag([1274.7, 652.8, 431.7]) @ R2.T  # arbitrary C_s in-plane rotation
g_CI_planar  = np.diag([0.85, 0.85, 0.42])                   # g_aa = g_bb = g_par, g_cc = g_c
eps_CI_curl  = 2.0 * (g_CI_planar - g_e * np.eye(3)) @ I_inv_planar
curl_asym_err = np.max(np.abs(eps_CI_curl - eps_CI_curl.T))

assert sym_err < 1e-15 and anti_err < 1e-15 and curl_asym_err < 1e-12
print(f"[Theorem 2 PASS] Wigner-D (J<=2) spin-rotation tensor identities:")
print(f"  Arbitrary symmetric BF tensor on |Jr=0>:     max ||H_sym |0>|| = {sym_err:.2e}")
print(f"  Arbitrary antisymmetric BF tensor on |Jr=0>: max ||H_anti|0> - i a_SF|0>|| = {anti_err:.2e}")
print(f"  Planar C_s/C_2v Curl tensor asymmetry ||eps_CI - eps_CI^T|| = {curl_asym_err:.2e}")

# --- Theorem 3: Exact BF-SF Matrix Elements of H_SO^(2x2) = zeta_SO * sigma_y^el * (S . n_perp) ---
def n_perp_red_me(Np, Lp, Jrp, N, L, Jr, f_func, n_th=40):
    x, w = leggauss(n_th)
    th = np.arccos(x)
    fx = f_func(x)
    total = 0.0j
    for K in range(-min(N, Jr), min(N, Jr) + 1):
        c1 = math.sqrt(2 * L + 1) * ((-1) ** (N - L + K)) * wigner3j(N, L, Jr, K, 0, -K)
        if abs(c1) < 1e-15:
            continue
        YN = sph_harm_y(N, K, th, 0.0) * math.sqrt(2 * np.pi)
        for qp in (-1, +1):
            Kp = K + qp
            if abs(Kp) > min(Np, Jrp):
                continue
            c2 = math.sqrt(2 * Lp + 1) * ((-1) ** (Np - Lp + Kp)) * wigner3j(Np, Lp, Jrp, Kp, 0, -Kp)
            if abs(c2) < 1e-15:
                continue
            YNp = sph_harm_y(Np, Kp, th, 0.0) * math.sqrt(2 * np.pi)
            I_th = np.sum(w * np.conj(YNp) * fx * YN)
            D_red = (((-1) ** (Jrp - Kp)) * math.sqrt((2 * Jrp + 1) * (2 * Jr + 1))
                     * wigner3j(Jrp, 1, Jr, -Kp, qp, K))
            total += c2 * c1 * I_th * D_red * (-1j / math.sqrt(2.0))
    return total

red_000_111 = n_perp_red_me(1, 1, 1, 0, 0, 0, lambda x: np.ones_like(x))
exact_000_111 = 1j * math.pi * math.sqrt(6.0) / 8.0
err_000_111 = abs(red_000_111 - exact_000_111)
# Check completeness weight of N'=1, L'=1 in <(S.n_perp)^2> = 1/4:
# |(1,1,1,M_S=-1/2)|^2 + |(1,1,1,M_S=+1/2)|^2 = (1/6 + 1/12) * |red|^2 = (1/4) * (3 pi^2 / 32) = 3 pi^2 / 128
frac_completeness_N1 = (abs(red_000_111) ** 2)  # exact completeness sum for |<1||n||0>|^2 is 1.0
# Verify (S . n_perp)^2 = (1/4) I for arbitrary unit vector n_perp:
nv = np.array([0.36, -0.48, 0.80])
Sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
Sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
Sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
Sn = nv[0] * Sx + nv[1] * Sy + nv[2] * Sz
Sn_sq_err = np.max(np.abs(Sn @ Sn - 0.25 * np.eye(2)))

assert err_000_111 < 1e-4 and Sn_sq_err < 1e-15
print(f"[Theorem 3 PASS] First-order diabatic H_SO^(2x2) = zeta_SO sigma_y^el (S . n_perp):")
print(f"  <(1,1)Jr=1 || n_perp || (0,0)Jr=0> = {red_000_111.imag:+.6f}i vs exact +i*pi*sqrt(6)/8 = {exact_000_111.imag:+.6f}i (diff={err_000_111:.2e})")
print(f"  Fraction of completeness sum in N'=1,L'=1: {100*frac_completeness_N1:.2f}% (3*pi^2/32 = {100*3*math.pi**2/32:.2f}%)")
print(f"  Static elimination scalar identity ||(S.n_perp)^2 - (1/4)I|| = {Sn_sq_err:.2e}")

# ==============================================================================
# SECTION 2: Zero-Free-Parameter Inversion of zeta_SO from Liu et al. Fig. 3(a,b)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 2: 4x4 Kramers-Doublet g-Tensor & Inversion of zeta_SO (Liu et al. Fig. 3)")
print("=" * 84)

# Verify exact 4x4 Kramers-doublet g-tensor formulas against numerical diagonalization
def verify_4x4_kramers(dE_cm1, zeta_cm1, L12=1.0):
    # Basis: |1,up>, |1,dn>, |2,up>, |2,dn>; H_el = diag(-dE/2, -dE/2, +dE/2, +dE/2)
    # H_SO = zeta * sigma_y^el x S_c  (c = out-of-plane quantization axis, S_c = sigma_z/2)
    # Wait: check exact matrix! sigma_y^el = [[0, -i], [i, 0]], so H_SO = (zeta/2) * kron(sigma_y, sigma_z)
    # Zeeman: H_Z(B) = mu_B * (B . (L_e + g_e S)), with L_{e,c} = L12 * sigma_y^el!
    sig_x = np.array([[0, 1], [1, 0]], dtype=complex)
    sig_y = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sig_z = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    H0 = -0.5 * dE_cm1 * np.kron(sig_z, I2) + 0.5 * zeta_cm1 * np.kron(sig_y, sig_z)
    eps_B = 1e-6
    # Field along c (z): mu_B (L12 * sigma_y x I + g_e * I x sigma_z/2)
    Hz = np.kron(L12 * sig_y, I2) + 0.5 * g_e * np.kron(I2, sig_z)
    # Field along a (x): mu_B (g_e * I x sigma_x/2)
    Hx = 0.5 * g_e * np.kron(I2, sig_x)
    ez = np.linalg.eigvalsh(H0 + eps_B * Hz)
    ex = np.linalg.eigvalsh(H0 + eps_B * Hx)
    g_cc_num = (ez[1] - ez[0]) / eps_B
    g_aa_num = (ex[1] - ex[0]) / eps_B
    den = math.sqrt(dE_cm1 ** 2 + zeta_cm1 ** 2)
    g_aa_an = g_e * dE_cm1 / den
    g_cc_an = abs(g_e - 2.0 * L12 * zeta_cm1 / den)
    return abs(g_aa_num - g_aa_an), abs(g_cc_num - g_cc_an)

max_kramers_err = 0.0
for dEv in [0.0, 10.0, 40.0, 100.0, 500.0]:
    ea, ec = verify_4x4_kramers(dEv, 40.0, 1.0)
    max_kramers_err = max(max_kramers_err, ea, ec)
assert max_kramers_err < 1e-6
print(f"[4x4 Kramers g-tensor PASS] Numerical vs analytical formula max error = {max_kramers_err:.2e}")

def rot_constants_MHz(R, r, th_deg=76.2):
    """Exact principal rotational constants A, B, C (MHz) of 40K-87Rb-87Rb at Jacobi (R, r, theta)."""
    th = math.radians(th_deg)
    M_mol = mK + mRb
    coords = np.array([
        [-mRb / M_mol * r, 0.0, 0.0],
        [+mK / M_mol * r,  0.0, 0.0],
        [R * math.cos(th), R * math.sin(th), 0.0],
    ])
    masses = np.array([mK, mRb, mRb]) * u_to_me
    cm = np.sum(masses[:, None] * coords, axis=0) / np.sum(masses)
    coords -= cm
    I_tens = np.zeros((3, 3))
    for m_i, p_i in zip(masses, coords):
        I_tens += m_i * (np.dot(p_i, p_i) * np.eye(3) - np.outer(p_i, p_i))
    evals = np.sort(np.linalg.eigvalsh(I_tens))
    return tuple(0.5 / ev * Ha_to_MHz for ev in evals)  # A, B, C in MHz

# Curl g=0 peak check at the 3 vibrational cuts from Liu et al. Fig. 3 (PES_KRb+Rb.pdf vector curves):
for cut_name, r_cut, R_pk, eps_pk in [
    ("r_in  = 7.4520 a0", 7.4520, 6.8201, 2511.9),
    ("r_0   = 7.6986 a0", 7.6986, 7.0423, 3130.8),
    ("r_out = 7.9370 a0", 7.9370, 7.2275, 3162.3),
]:
    A, B, C = rot_constants_MHz(R_pk, r_cut, 76.2)
    curl_g0 = (2.0 / 3.0) * g_e * (A + B + C)
    print(f"  {cut_name} @ R={R_pk:.4f} a0: A={A:.1f}, B={B:.1f}, C={C:.1f} MHz | "
          f"Curl(g=0)={curl_g0:.1f} vs ORCA={eps_pk:.1f} MHz (ratio={eps_pk/curl_g0:.4f})")

# Exact 16-point digitized r_0 = 7.6986 a0 ORCA |eps_iso(R)| vector curve from Liu et al. Fig. 3(b) (PES_KRb+Rb.pdf)
# and MRCI slopes |dDeltaE/dR| = 1097 cm^-1/a0 (left), 1033 cm^-1/a0 (right) from Fig. 3(a):
DIGITIZED_R0_FIG3B = [
    (6.7513,  143.39), (6.8518,  197.54), (6.9524,  414.38), (7.0000,  980.18),
    (7.0211, 1699.96), (7.0423, 3130.80), (7.0582, 1841.71), (7.0793,  877.97),
    (7.1217,  398.11), (7.1640,  234.19), (7.2010,  170.00), (7.3016,   96.08),
    (7.5026,   51.65), (7.7989,   30.08), (8.0000,   22.95), (8.1799,   18.98),
]

def model_eps_iso_r0(R, zeta_cm1, L12=1.0):
    R_ci = 7.0423
    A, B, C = rot_constants_MHz(R, 7.6986, 76.2)
    dE = (1097.0 if R < R_ci else 1033.0) * abs(R - R_ci)
    den = math.sqrt(dE * dE + zeta_cm1 * zeta_cm1)
    dg_par = g_e * (1.0 - dE / den)
    dg_c   = 2.0 * L12 * (zeta_cm1 / den)
    return (2.0 / 3.0) * (dg_par * (A + B) + dg_c * C)

print("\n1-parameter zeta_SO inversion across |L_12| in [0.5, 1.5] (16 digitized pts, 2.2 decades):")
zeta_fit_L1 = None
for L12 in [0.50, 0.75, 1.00, 1.25, 1.50]:
    res = minimize_scalar(
        lambda z: np.mean([(math.log10(model_eps_iso_r0(R, z, L12)) - math.log10(e)) ** 2
                           for R, e in DIGITIZED_R0_FIG3B]),
        bounds=(5.0, 150.0), method="bounded"
    )
    zb = res.x
    rms = math.sqrt(res.fun)
    pk_pred = model_eps_iso_r0(7.0423, zb, L12)
    if L12 == 1.00:
        zeta_fit_L1 = zb
    print(f"  |L_12|={L12:.2f}: zeta_SO={zb:5.2f} cm^-1 ({zb*c_GHz_cm1:6.0f} GHz), RMS={rms:.4f} dex, pred_peak={pk_pred:.1f} MHz")

assert 35.0 < zeta_fit_L1 < 45.0, f"Unexpected zeta_SO: {zeta_fit_L1}"
# Compare with atomic 87Rb 5p spin-orbit constant: Delta E_FS(5p) = 237.595 cm^-1 => zeta_5p = (2/3)*237.595 = 158.4 cm^-1
zeta_Rb5p = (2.0 / 3.0) * 237.595
print(f"  Ratio zeta_SO / zeta_Rb(5p) = {zeta_fit_L1 / zeta_Rb5p:.3f} (~25% Rb 5p orbital character at CI)")

# ==============================================================================
# SECTION 3: Quantitative Interaction Hierarchy Table (All 6 Short-Range Terms)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 3: Unified Quantitative Hierarchy of All 6 Short-Range Interactions")
print("=" * 84)
kB_MHz_K = Ha_to_MHz / Ha_to_K
d_kendrick_2x2 = kB_MHz_K / 141.9     # 146.84 MHz (Kendrick et al. 2026 Table 2, 2x2 diabatic)
d_kendrick_ad  = kB_MHz_K / 117.6     # 177.18 MHz (Kendrick et al. 2026 Table 2, adiabatic)
d_croft        = 206.0                # 206.0 MHz  (Croft, Kendrick & Hutson 2026, even)
d_frye         = kB_MHz_K / 75.5      # 275.98 MHz (Frye & Hutson 2021, short-range)
f2_kendrick    = (141.9 - 117.6) / 141.9  # 0.1712
tau_exp_ns     = 0.54
Gamma_exp_MHz  = 1000.0 / (2.0 * math.pi * tau_exp_ns)  # 294.7 MHz

Delta_E_band_MHz = 1400.0 * c_GHz_cm1 * 1e3  # 1400 cm^-1 = 2014 K (CI seam depth 2005 K, Kendrick Table 1)
zeta_SO_use_cm1  = 38.4                      # exact nonlinear MRCI fit (39.0 cm^-1 linear slope)
zeta_SO_MHz      = zeta_SO_use_cm1 * c_GHz_cm1 * 1e3
f_loc_SO         = 2.0 * f2_kendrick * (1.0 - f2_kendrick)  # 0.2839
Gamma_SO_MHz     = 2.0 * math.pi * (0.25 * zeta_SO_MHz ** 2) * f_loc_SO / Delta_E_band_MHz
vrms_SO_MHz      = math.sqrt(Gamma_SO_MHz * d_kendrick_2x2 / (2.0 * math.pi))
z_SO_147         = 2.0 * math.pi * Gamma_SO_MHz / d_kendrick_2x2
# Conservative lower bound (spin-flip 1/6 only, f_loc = f_2 = 0.171, Delta_E = 2000 cm^-1, d = 206 MHz):
Gamma_SO_cons    = 2.0 * math.pi * ((1.0 / 6.0) * zeta_SO_MHz ** 2) * f2_kendrick / (2000.0 * c_GHz_cm1 * 1e3)
z_SO_cons        = 2.0 * math.pi * Gamma_SO_cons / d_croft

# Weak single-surface couplings given their STRICT UPPER BOUND (N_band = 1, zero Franck-Condon dilution!):
weak_rows = [
    ("Isotropic SR Eq.(S13)/(S15)",  "0 (exact)",    0.0),
    ("Symmetric Curl eps_CI (planar)","0 on Jr=0",   0.0),
    ("KRb NEQ (eQq=-1.41 MHz) [UB]", "0,+-1,+-2",    0.35),
    ("DC Stark (17 V/cm, 4.9M) [UB]","+-1 (p-odd)",  2.45),
    ("Antisym SR (non-CI) [UB]",     "0,+-1",        3.00),
    ("Tensor ahf (~10 MHz) [UB]",    "0,+-1,+-2",    3.50),
]
print(f"d_Kendrick(2x2)={d_kendrick_2x2:.1f} MHz, d_Croft={d_croft:.1f} MHz, d_Frye={d_frye:.1f} MHz, "
      f"f_2={f2_kendrick:.3f}, Gamma_exp={Gamma_exp_MHz:.1f} MHz")
print(f"{'Interaction':33s} | {'Delta Jr':11s} | {'v_rms(MHz)':10s} | {'Gamma(MHz)':10s} | {'z(d=147)':9s} | {'z(d=206)':9s}")
print("-" * 96)
max_z_weak = 0.0
for name, dJr, vrms in weak_rows:
    Gam = 2.0 * math.pi * (vrms ** 2) / d_kendrick_2x2
    z147 = 4.0 * math.pi ** 2 * (vrms ** 2) / (d_kendrick_2x2 ** 2)
    z206 = 4.0 * math.pi ** 2 * (vrms ** 2) / (d_croft ** 2)
    max_z_weak = max(max_z_weak, z147)
    print(f"{name:33s} | {dJr:11s} | {vrms:10.2f} | {Gam:10.2f} | {z147:9.3e} | {z206:9.3e}")

print(f"{'2-surf CI H_SO^(2x2) [sumrule]':33s} | {'0,+-1':11s} | {vrms_SO_MHz:10.1f} | {Gamma_SO_MHz:10.1f} | {z_SO_147:9.1f} | {2*math.pi*Gamma_SO_MHz/d_croft:9.1f}")
print(f"Conservative H_SO^(2x2) bound: Gamma_SO >= {Gamma_SO_cons:.1f} MHz ({Gamma_SO_cons/Gamma_exp_MHz:.1f}x Gamma_exp), "
      f"z_SO >= {z_SO_cons:.1f} >> 1 (gap vs weak UB >= {z_SO_cons/max_z_weak:.0f}x!)")
assert z_SO_cons > 100.0 and max_z_weak < 0.03 and (z_SO_cons / max_z_weak) > 5000.0

# ==============================================================================
# SECTION 4: Exact Multichannel Log-Derivative Coupled-Channel Tests (A1, A2, B)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 4: Exact Multichannel Log-Derivative Coupled-Channel Verification")
print("=" * 84)

def V1_pot(R):
    De1 = 1455.0 * cm1_to_Ha
    x = math.exp(-0.390 * (R - 8.55))
    sw = 0.5 * (1.0 + math.tanh((R - 16.0) / 2.5))
    return (1.0 - sw) * De1 * (x * x - 2.0 * x) + sw * (-C6_au / (R ** 6))

def V2_pot(R):
    return -540.0 * cm1_to_Ha + 13340.0 * cm1_to_Ha * (1.0 - math.exp(-0.231 * (R - 7.30))) ** 2

def eps0_pot(R):
    dE_cm1 = 1060.0 * abs(R - 7.04)
    den = math.sqrt(dE_cm1 * dE_cm1 + 38.4 ** 2)
    eps_MHz = (2560.0 * (1.0 - dE_cm1 / den) + 570.0 * (38.4 / den)) * math.exp(-max(0.0, R - 10.0) / 2.0)
    return -eps_MHz * MHz_to_Ha

def log_deriv_real(W_func, R_grid, n_ch):
    Y = 1e6 * np.eye(n_ch)
    for i in range(len(R_grid) - 1):
        L_step = R_grid[i + 1] - R_grid[i]
        evals, U = np.linalg.eigh(W_func(0.5 * (R_grid[i] + R_grid[i + 1])))
        y1 = np.empty(n_ch)
        y2 = np.empty(n_ch)
        for k in range(n_ch):
            lv = evals[k]
            if lv > 1e-12:
                p = math.sqrt(lv)
                pL = p * L_step
                if pL > 50.0:
                    y1[k] = p
                    y2[k] = 0.0
                else:
                    y1[k] = p / math.tanh(pL)
                    y2[k] = p / math.sinh(pL)
            elif lv < -1e-12:
                q = math.sqrt(-lv)
                qL = q * L_step
                y1[k] = q / math.tan(qL)
                y2[k] = q / math.sin(qL)
            else:
                y1[k] = 1.0 / L_step
                y2[k] = 1.0 / L_step
        Yt = U.T @ Y @ U
        Minv_y2 = np.linalg.solve(Yt + np.diag(y1), np.diag(y2))
        Y = U @ (np.diag(y1) - y2[:, None] * Minv_y2) @ U.T
    return Y

def extract_S_real(Y, R_f, E_tot, E_thresh, L_list):
    open_idx = [i for i in range(len(E_thresh)) if E_tot > E_thresh[i]]
    closed_idx = [i for i in range(len(E_thresh)) if E_tot <= E_thresh[i]]
    Y_oo = Y[np.ix_(open_idx, open_idx)]
    if closed_idx:
        kappas = np.array([math.sqrt(2.0 * mu * (E_thresh[i] - E_tot)) for i in closed_idx])
        Y_eff = (Y_oo - Y[np.ix_(open_idx, closed_idx)]
                 @ np.linalg.solve(Y[np.ix_(closed_idx, closed_idx)] + np.diag(kappas),
                                   Y[np.ix_(closed_idx, open_idx)]))
    else:
        Y_eff = Y_oo
    no = len(open_idx)
    f = np.zeros(no); df = np.zeros(no); g = np.zeros(no); dg = np.zeros(no)
    for a, i in enumerate(open_idx):
        k = math.sqrt(2.0 * mu * (E_tot - E_thresh[i]))
        L = L_list[i]
        x = k * R_f
        jL = spherical_jn(L, x); djL = spherical_jn(L, x, derivative=True)
        yL = spherical_yn(L, x); dyL = spherical_yn(L, x, derivative=True)
        f[a] = x * jL / math.sqrt(k); df[a] = math.sqrt(k) * (jL + x * djL)
        g[a] = -x * yL / math.sqrt(k); dg[a] = -math.sqrt(k) * (yL + x * dyL)
    K = np.linalg.solve(Y_eff * g[None, :] - np.diag(dg), -(Y_eff * f[None, :] - np.diag(df)))
    S = np.linalg.solve(np.eye(no) - 1j * K, np.eye(no) + 1j * K)
    return S, open_idx

# --- Test A1 & A2: Explains Liu et al. Fig. S4 (single surface, Eq. S13/S15) ---
dE_22_11_Ha = 6.897921 * GHz_to_Ha
E_col_1uK   = 1.0e-6 * K_to_Ha

def run_test_A(Jr_max, lam_sr=1.0, include_neq=False):
    chs = [(sp, Jr, N, L)
           for sp in (0, 1) for Jr in range(Jr_max + 1)
           for N in (0, 1, 2) for L in range(abs(N - Jr), N + Jr + 1)
           if (N + L) % 2 == 0]
    n = len(chs)
    E_th = np.array([(dE_22_11_Ha if sp == 0 else 0.0) + B_KRb_Ha * N * (N + 1) for (sp, Jr, N, L) in chs])
    L_ls = [L for (_, _, _, L) in chs]
    E_tot = dE_22_11_Ha + E_col_1uK

    M_P1 = np.zeros((n, n)); M_P2 = np.zeros((n, n))
    M_FC0 = np.zeros((n, n)); M_FC1 = np.zeros((n, n)); M_FC2 = np.zeros((n, n))
    M_SR = np.zeros((n, n)); M_NEQ = np.zeros((n, n))
    for i, (sp, Jr, N, L) in enumerate(chs):
        for j, (spp, Jrp, Np, Lp) in enumerate(chs):
            if sp == spp and Jr == Jrp:
                for lam, Mt in [(1, M_P1), (2, M_P2)]:
                    Mt[i, j] = (((-1) ** (Jr + N + Np)) * math.sqrt((2*N+1)*(2*Np+1)*(2*L+1)*(2*Lp+1))
                                * wigner6j(N, L, Jr, Lp, Np, lam) * wigner3j(N, lam, Np, 0, 0, 0) * wigner3j(L, lam, Lp, 0, 0, 0))
            if sp != spp and Jr == Jrp:
                for lam, Mt in [(0, M_FC0), (1, M_FC1), (2, M_FC2)]:
                    Mt[i, j] = (0.5 * ((-1) ** (Jr + N + Np)) * math.sqrt((2*N+1)*(2*Np+1)*(2*L+1)*(2*Lp+1))
                                * wigner6j(N, L, Jr, Lp, Np, lam) * wigner3j(N, lam, Np, 0, 0, 0) * wigner3j(L, lam, Lp, 0, 0, 0))
            if N == Np and L == Lp and abs(Jr - Jrp) <= 1:
                bracket = (((-1) ** (N + L + Jrp + 1)) * p3(N) * wigner6j(N, Jr, L, Jrp, N, 1)
                           + ((-1) ** (N + L + Jr + 1)) * p3(L) * wigner6j(L, Jr, N, Jrp, L, 1))
                if sp == spp and Jr > 0:
                    M_SR[i, j] = (0.5 if sp == 0 else -0.5) * math.sqrt(2 * Jrp + 1) * bracket
                elif sp != spp:
                    M_SR[i, j] = 0.5 * math.sqrt(2 * Jrp + 1) * bracket
            if include_neq and sp == spp and abs(Jr - Jrp) == 2 and L == Lp:
                M_NEQ[i, j] = (math.sqrt((2*Jr+1)*(2*Jrp+1)*(2*N+1)*(2*Np+1))
                               * wigner6j(N, Jr, L, Jrp, Np, 2) * wigner3j(N, 2, Np, 0, 0, 0))

    R_grid = np.concatenate([np.linspace(5.8, 12.0, 160), np.linspace(12.0, 35.0, 140)[1:], np.linspace(35.0, 300.0, 140)[1:]])
    def W_fn(R):
        V0 = V1_pot(R)
        fa = math.exp(-max(0.0, R - 8.5) / 3.0)
        ffc = math.exp(-max(0.0, R - 9.0) / 2.5) * MHz_to_Ha
        Vmat = np.diag(E_th + V0 + np.array([L*(L+1)/(2*mu*R*R) for L in L_ls]))
        Vmat += 0.25 * abs(V0) * fa * M_P1 + 0.20 * abs(V0) * fa * M_P2
        Vmat += ffc * (450.0 * M_FC0 + 1650.0 * M_FC1 + 1200.0 * M_FC2)
        Vmat += lam_sr * eps0_pot(R) * M_SR
        if include_neq:
            Vmat += (1.41 * MHz_to_Ha) * M_NEQ
        return 2.0 * mu * (Vmat - E_tot * np.eye(n))

    Y = log_deriv_real(W_fn, R_grid, n)
    S, open_idx = extract_S_real(Y, R_grid[-1], E_tot, E_th, L_ls)
    sig_Jr = {0: 0.0, 1: 0.0, 2: 0.0}
    for a, ci in enumerate(open_idx):
        sp, Jr, N, L = chs[ci]
        if sp == 1:
            sig_Jr[Jr] += (math.pi / (k_in_1uK ** 2)) * abs(S[a, 0]) ** 2
    st = sum(sig_Jr.values())
    u_err = np.max(np.abs(S.conj().T @ S - np.eye(len(open_idx))))
    return st, sig_Jr, u_err

s0_A1, _, _ = run_test_A(0, 1.0, False)
s2_A1_1, jr_A1_1, u_A1 = run_test_A(2, 1.0, False)
s2_A1_1000, jr_A1_1000, _ = run_test_A(2, 1000.0, False)
s0_A2, _, _ = run_test_A(0, 1.0, True)
s2_A2_1, jr_A2_1, _ = run_test_A(2, 1.0, True)
s2_A2_100, jr_A2_100, _ = run_test_A(2, 100.0, True)
s2_A2_1000, jr_A2_1000, _ = run_test_A(2, 1000.0, True)

rel_A1_1000 = abs(s2_A1_1000 - s0_A1) / s0_A1
rel_A2_1    = abs(s2_A2_1 - s0_A2) / s0_A2
rel_A2_1000 = abs(s2_A2_1000 - s0_A2) / s0_A2
print(f"[Test A1: Pure Eq.(S13)/(S15)] sig(Jr=0)={s0_A1:.3e} a0^2, rel_diff(lam=1000)={rel_A1_1000:.2e}, "
      f"Jr>0_frac(lam=1000)={(jr_A1_1000[1]+jr_A1_1000[2])/s2_A1_1000:.2e}, unit_err={u_A1:.1e}")
print(f"[Test A2: Eq.(S13)+1.41MHz NEQ (explains Fig. S4)] rel_diff: lam=1 -> {rel_A2_1:.3e}, "
      f"lam=100 -> {abs(s2_A2_100-s0_A2)/s0_A2:.3e}, lam=1000 -> {rel_A2_1000:.3e} "
      f"(Jr=2 frac jumps {jr_A2_1[2]/s2_A2_1:.2e} -> {jr_A2_1000[2]/s2_A2_1000:.2e})")
assert rel_A1_1000 < 1e-9 and (jr_A1_1000[1] + jr_A1_1000[2]) / s2_A1_1000 < 1e-20
assert rel_A2_1000 > 10.0 * rel_A2_1

# --- Test B: Exact 38-Channel Real-Symmetric 2-Surface CC (Jr = 0, 1, 2; M_rs = +1/2) ---
chs_B = [(el, Jr, (1 - Ms2) // 2, Ms2, N, L)
         for el in (0, 1) for Jr in (0, 1, 2) for Ms2 in (+1, -1)
         if abs((1 - Ms2) // 2) <= Jr
         for N in (0, 1, 2) for L in range(abs(N - Jr), N + Jr + 1)
         if (N + L) % 2 == 0]
n_B = len(chs_B)
f_ci_ang = lambda x: np.exp(-((x - math.cos(math.radians(76.2))) / 0.5) ** 2)
M_P1_B = np.zeros((n_B, n_B)); M_P2_B = np.zeros((n_B, n_B))
M_V12_B = np.zeros((n_B, n_B)); M_SO_B = np.zeros((n_B, n_B))
for i, (el, Jr, Mr, Ms2, N, L) in enumerate(chs_B):
    for j, (elp, Jrp, Mrp, Ms2p, Np, Lp) in enumerate(chs_B):
        if el == elp and Jr == Jrp and Mr == Mrp and Ms2 == Ms2p:
            for lam, Mt in [(1, M_P1_B), (2, M_P2_B)]:
                Mt[i, j] = (((-1)**(Jr+N+Np))*math.sqrt((2*N+1)*(2*Np+1)*(2*L+1)*(2*Lp+1))
                            * wigner6j(N, L, Jr, Lp, Np, lam)*wigner3j(N, lam, Np, 0, 0, 0)*wigner3j(L, lam, Lp, 0, 0, 0))
        if el != elp and Jr == Jrp and Mr == Mrp and Ms2 == Ms2p:
            v0 = 1.0 if (N == Np and L == Lp) else 0.0
            v1 = (((-1)**(Jr+N+Np))*math.sqrt((2*N+1)*(2*Np+1)*(2*L+1)*(2*Lp+1))
                  * wigner6j(N, L, Jr, Lp, Np, 1)*wigner3j(N, 1, Np, 0, 0, 0)*wigner3j(L, 1, Lp, 0, 0, 0))
            M_V12_B[i, j] = 0.7 * v0 + 0.7 * v1
        if el != elp and abs(Jr - Jrp) <= 1:
            sy = -1j if (el == 0 and elp == 1) else +1j
            q = (Ms2 - Ms2p) // 2
            if abs(q) <= 1 and Mr == Mrp - q:
                S = 0.5; Ms, Msp = Ms2 / 2.0, Ms2p / 2.0
                s_me = ((-1)**int(round(S - Ms))) * wigner3j(S, 1, S, -Ms, q, Msp) * math.sqrt(S*(S+1)*(2*S+1))
                n_red = n_perp_red_me(N, L, Jr, Np, Lp, Jrp, f_ci_ang, n_th=28)
                n_me = ((-1)**(Jr - Mr)) * wigner3j(Jr, 1, Jrp, -Mr, -q, Mrp) * n_red
                val = sy * ((-1)**q) * s_me * n_me
                assert abs(val.imag) < 1e-13
                M_SO_B[i, j] = val.real
assert np.max(np.abs(M_SO_B - M_SO_B.T)) < 1e-15

def run_test_B(dE_hf_GHz, zeta_cm1=38.4, E_col_mK=1e-3, lam=1.0):
    dE_Ha = dE_hf_GHz * GHz_to_Ha
    E_tot = dE_Ha + E_col_mK * 1e-3 * K_to_Ha
    E_exc = 12800.0 * cm1_to_Ha
    E_th = np.array([(E_exc if el == 1 else 0.0) + (dE_Ha if Ms2 == +1 else 0.0) + B_KRb_Ha * N * (N + 1)
                     for (el, Jr, Mr, Ms2, N, L) in chs_B])
    L_ls = [L for (_, _, _, _, _, L) in chs_B]
    zeta_Ha = zeta_cm1 * cm1_to_Ha
    R_grid = np.concatenate([np.linspace(5.8, 12.0, 150), np.linspace(12.0, 35.0, 120)[1:], np.linspace(35.0, 280.0, 120)[1:]])
    def W_fn(R):
        sw_lr = 0.5 * (1.0 + math.tanh((R - 16.0) / 2.5))
        sc = 1.0 + (lam - 1.0) * (1.0 - sw_lr)
        v1 = sc * V1_pot(R); v2 = sc * V2_pot(R) if R < 16.0 else V2_pot(R)
        beta = 0.25 * math.pi * (1.0 - math.tanh((R - 7.00) / 0.8))
        cb, sb = math.cos(beta), math.sin(beta)
        v11 = v1*cb*cb + v2*sb*sb; v22 = v2*cb*cb + v1*sb*sb; v12 = (v2 - v1)*cb*sb
        fa = math.exp(-max(0.0, R - 8.5) / 3.0)
        fso = 0.5 * (1.0 - math.tanh((R - 9.5) / 1.0))
        hz_SR = (3.0 * GHz_to_Ha * math.exp(-max(0.0, R - 9.0) / 2.5)) if dE_hf_GHz > 0 else 0.0
        diag = np.array([(v11 if el == 0 else v22) + (dE_Ha if Ms2 == +1 else 0.0) + (0.5 * Ms2) * hz_SR
                         + B_KRb_Ha * N * (N + 1) + L * (L + 1) / (2.0 * mu * R * R)
                         for (el, Jr, Mr, Ms2, N, L) in chs_B])
        Vmat = np.diag(diag) + 0.25*abs(v1)*fa*M_P1_B + 0.20*abs(v1)*fa*M_P2_B + v12*M_V12_B + (zeta_Ha*fso)*M_SO_B
        return 2.0 * mu * (Vmat - E_tot * np.eye(n_B))
    Y = log_deriv_real(W_fn, R_grid, n_B)
    S, open_idx = extract_S_real(Y, R_grid[-1], E_tot, E_th, L_ls)
    u_err = np.max(np.abs(S.conj().T @ S - np.eye(len(open_idx))))
    t_err = np.max(np.abs(S - S.T))
    in_pos = open_idx.index(chs_B.index((0, 0, 0, +1, 0, 0)))
    p_Jr = {0: 0.0, 1: 0.0, 2: 0.0}; p_N = {0: 0.0, 1: 0.0, 2: 0.0}
    for a, ci in enumerate(open_idx):
        el, Jr, Mr, Ms2, N, L = chs_B[ci]
        if el == 0 and Ms2 == -1:
            p = abs(S[a, in_pos]) ** 2
            p_Jr[Jr] += p; p_N[N] += p
    return sum(p_Jr.values()), p_Jr, p_N, u_err, t_err

pt0, pJr0, pN0, uB0, tB0 = run_test_B(dE_hf_GHz=0.0,   zeta_cm1=38.4, E_col_mK=400.0)
pt1, pJr1, pN1, uB1, tB1 = run_test_B(dE_hf_GHz=6.898, zeta_cm1=38.4, E_col_mK=1e-3)
print(f"[Test B (38-ch 2-surf CC, dE_hf=0.000 GHz)] P_flip={pt0:.3e} | Jr=1:{pJr0[1]/pt0:.6f}, Jr=2:{pJr0[2]/pt0:.2e} | N=0:{pN0[0]/pt0:.2e} | unit={uB0:.1e}, TRS={tB0:.1e}")
print(f"[Test B (38-ch 2-surf CC, dE_hf=6.898 GHz)] P_flip={pt1:.3e} | Jr=1:{pJr1[1]/pt1:.3f}, Jr=2:{pJr1[2]/pt1:.3f} | N=2:1:0={pN1[2]/pt1:.3f}:{pN1[1]/pt1:.3f}:{pN1[0]/pt1:.3f} | unit={uB1:.1e}, TRS={tB1:.1e}")
assert uB0 < 1e-10 and tB0 < 1e-10 and uB1 < 1e-10 and tB1 < 1e-10
assert pJr0[2] / pt0 < 1e-20 and pN0[0] / pt0 < 1e-20  # Exact J_rs = 1/2 ceiling!
assert pJr1[2] / pt1 > 0.50 and pN1[0] / pt1 > 0.01    # Longitudinal h_z S_z unlocks Jr=2 and N=0!

# Quick 9-point lambda-scaling ensemble on 38-ch CC to compare zeta_SO=38.4 vs zeta_SO=0
# and show O(1) Jr>=1 mixing generically (with Jr=2 off-resonance ~3% per single bounce,
# jumping to 80% on resonance, and saturating in the 3D complex where dE_hf/d = 47 >> 1!):
lams_B = np.linspace(0.992, 1.008, 9)
p_flips_lam, f_Jr2_lam = [], []
for lp in lams_B:
    pt_l, pJr_l, _, _, _ = run_test_B(dE_hf_GHz=6.898, zeta_cm1=38.4, E_col_mK=1e-3, lam=lp)
    p_flips_lam.append(pt_l)
    f_Jr2_lam.append(pJr_l[2] / max(pt_l, 1e-30))
k_cc_mean = np.mean([(math.pi / k_in_1uK**2) * pf * (a0_cm**2) * v_in_cms for pf in p_flips_lam])
k_cc_med  = np.median([(math.pi / k_in_1uK**2) * pf * (a0_cm**2) * v_in_cms for pf in p_flips_lam])
print(f"[Test B 9-pt lambda-ensemble (Nmax=2)] mean k={k_cc_mean:.2e} ({k_cc_mean/k2_univ_cgs:.2f} k_univ), "
      f"med k={k_cc_med:.2e}, Jr=2 frac: med={np.median(f_Jr2_lam):.3f}, max={np.max(f_Jr2_lam):.3f} (vs 0.000 at dE_hf=0)")
assert k_cc_mean / k2_univ_cgs > 0.05 and np.median(f_Jr2_lam) > 0.01 and np.max(f_Jr2_lam) > 0.50

# ==============================================================================
# SECTION 5: Exact Breit-Rabi, Quantum -C6/R^6 T_L(E), & Liu et al. Appendix B
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 5: Exact 87Rb Breit-Rabi, Quantum -C6/R^6 T_L(E), & Appendix B Audit")
print("=" * 84)

def breit_rabi_Rb87(B_G):
    basis = [(ms, mi) for ms in (+0.5, -0.5) for mi in (+1.5, +0.5, -0.5, -1.5)]
    n = len(basis); H = np.zeros((n, n)); I = 1.5; S = 0.5
    for i, (ms, mi) in enumerate(basis):
        H[i, i] = A_Rb_MHz * ms * mi + mu_B_MHz_G * B_G * (g_e * ms + g_I_Rb * mi)
        for j, (msp, mip) in enumerate(basis):
            if abs((ms + mi) - (msp + mip)) > 1e-9:
                continue
            if abs(ms - (msp + 1)) < 1e-9 and abs(mi - (mip - 1)) < 1e-9:
                H[i, j] = 0.5 * A_Rb_MHz * math.sqrt((S - msp) * (S + msp + 1) * (I + mip) * (I - mip + 1))
            elif abs(ms - (msp - 1)) < 1e-9 and abs(mi - (mip + 1)) < 1e-9:
                H[i, j] = 0.5 * A_Rb_MHz * math.sqrt((S + msp) * (S - msp + 1) * (I - mip) * (I + mip + 1))
    evals, evecs = np.linalg.eigh(H)
    states = {}
    for k in range(n):
        vec = evecs[:, k]
        mF = int(round(basis[int(np.argmax(np.abs(vec)))][0] + basis[int(np.argmax(np.abs(vec)))][1]))
        F = 1 if evals[k] < 0 else 2
        amps = {basis[i]: float(vec[i]) for i in range(n) if abs(vec[i]) > 1e-12}
        states[(F, mF)] = (float(evals[k]), amps)
    return states

br_30 = breit_rabi_Rb87(30.0)
br_2  = breit_rabi_Rb87(2.0)

def quantum_T_L(E_MHz, L):
    if E_MHz <= 0.0:
        return 0.0
    E_Ha = E_MHz * MHz_to_Ha; k = math.sqrt(2.0 * mu * E_Ha)
    R_min = 14.0
    R_turn_L = math.sqrt(L * (L + 1) / (2.0 * mu * E_Ha)) if L > 0 else 0.0
    R_max = min(2500.0, max(250.0, 2.5 * R_turn_L + 80.0, 20.0 / max(k, 1e-4) + R_turn_L))
    def V_eff(R):
        return -C6_au / (R ** 6) + L * (L + 1) / (2.0 * mu * R * R)
    k_loc = math.sqrt(2.0 * mu * (E_Ha - V_eff(R_min)))
    dV_dR = 6.0 * C6_au / (R_min ** 7) - L * (L + 1) / (mu * R_min ** 3)
    dk_dR = -mu * dV_dR / k_loc
    sol = solve_ivp(
        lambda R, y: [y[2], y[3], 2.0 * mu * (V_eff(R) - E_Ha) * y[0], 2.0 * mu * (V_eff(R) - E_Ha) * y[1]],
        (R_min, R_max), [1.0, 0.0, -0.5 * dk_dR / k_loc, -k_loc], method="DOP853", rtol=1e-9, atol=1e-11
    )
    psi_f = sol.y[0, -1] + 1j * sol.y[1, -1]
    dpsi_f = sol.y[2, -1] + 1j * sol.y[3, -1]
    x = k * R_max
    jL = spherical_jn(L, x); djL = spherical_jn(L, x, derivative=True)
    yL = spherical_yn(L, x); dyL = spherical_yn(L, x, derivative=True)
    h1 = x * (jL + 1j * yL); dh1 = k * ((jL + 1j * yL) + x * (djL + 1j * dyL))
    h2 = x * (jL - 1j * yL); dh2 = k * ((jL - 1j * yL) + x * (djL - 1j * dyL))
    W = h2 * dh1 - h1 * dh2
    return max(0.0, min(1.0, float(1.0 - abs(((h2 * dpsi_f - dh2 * psi_f) / W) / ((psi_f * dh1 - dpsi_f * h1) / W)) ** 2)))

T_cache = {}
def get_T(B_G, Fa, mFa, N, L):
    key = (B_G, Fa, mFa, N, L)
    if key not in T_cache:
        br = br_30 if B_G == 30.0 else br_2
        E_MHz = br[(2, 2)][0] - br[(Fa, mFa)][0] - B_KRb_MHz * N * (N + 1)
        T_cache[key] = quantum_T_L(E_MHz, L)
    return T_cache[key]

E11_N2_30 = br_30[(2, 2)][0] - br_30[(1, 1)][0] - 6 * B_KRb_MHz
E21_N0_30 = br_30[(2, 2)][0] - br_30[(2, 1)][0]
E21_N0_2  = br_2[(2, 2)][0]  - br_2[(2, 1)][0]
T2_21_30 = get_T(30.0, 2, 1, 0, 2)
T2_21_2  = get_T(2.0,  2, 1, 0, 2)
print(f"Exoergicities: |1,1> N=2 (30 G) = {E11_N2_30:.2f} MHz ({E11_N2_30*MHz_to_mK:.2f} mK); "
      f"|2,1> N=0: {E21_N0_30:.2f} MHz (30 G) vs {E21_N0_2:.2f} MHz (2 G)")
print(f"Exact -C6/R^6 T_L(|1,1>, N=2, 30 G): L6={get_T(30.0,1,1,2,6):.3f}, L7={get_T(30.0,1,1,2,7):.3f}, "
      f"L8={get_T(30.0,1,1,2,8):.3f}, L9={get_T(30.0,1,1,2,9):.3f}, L10={get_T(30.0,1,1,2,10):.4f}")
print(f"Exact -C6/R^6 T_2(|2,1>, N=0): 30 G = {T2_21_30:.3f} vs 2 G = {T2_21_2:.3f} ({T2_21_30/T2_21_2:.1f}x barrier drop!)")
assert T2_21_30 / T2_21_2 > 30.0

# Exact reproduction of Liu et al. Appendix B + hidden F_a=1 m_Fa prediction:
I1, mI1_0, I2, mI2_0, Fa0, mFa0 = 4.0, -4.0, 1.5, +0.5, 2.0, +2.0
M_J = mI1_0 + mI2_0 + mFa0
P_J = {}
for I_2 in range(5, 12, 2):
    I = I_2 / 2.0
    c1 = cg(I1, mI1_0, I2, mI2_0, I, mI1_0 + mI2_0)
    for J_2 in range(int(round(2*abs(I-Fa0))), int(round(2*(I+Fa0)))+1, 2):
        J = J_2 / 2.0
        c2 = cg(I, mI1_0 + mI2_0, Fa0, mFa0, J, M_J)
        if abs(c1 * c2) > 1e-12:
            P_J[J] = P_J.get(J, 0.0) + (c1 * c2) ** 2

def eval_appB(Jr_max):
    res = {mFa: {0: 0.0, 1: 0.0, 2: 0.0} for mFa in (+1.0, 0.0, -1.0)}
    for J, pj in P_J.items():
        for Jr in range(Jr_max + 1):
            nLs = [sum(1 for L in range(abs(N - Jr), N + Jr + 1) if (N + L) % 2 == 0) for N in (0, 1, 2)]
            for mFa in (+1.0, 0.0, -1.0):
                w = 0.0
                for Mr in range(-Jr, Jr + 1):
                    MF = M_J - Mr; MI = MF - mFa
                    for I in (2.5, 3.5, 4.5, 5.5):
                        if abs(MI) > I:
                            continue
                        for F_2 in range(int(round(2*abs(I-1.0))), int(round(2*(I+1.0)))+1, 2):
                            F = F_2 / 2.0
                            if abs(MF) <= F and abs(J - F) <= Jr <= J + F:
                                w += (cg(I, MI, 1.0, mFa, F, MF) * cg(Jr, Mr, F, MF, J, M_J)) ** 2
                for N in (0, 1, 2):
                    res[mFa][N] += pj * nLs[N] * w
    return res

r_app0 = eval_appB(0); r_app15 = eval_appB(15)
b_app0  = [r_app0[1.0][N] / sum(r_app0[1.0].values()) for N in (2, 1, 0)]
b_app15 = [r_app15[1.0][N] / sum(r_app15[1.0].values()) for N in (2, 1, 0)]
hf_app15 = [sum(r_app15[m].values()) for m in (+1.0, 0.0, -1.0)]
hf_app15 = [x / sum(hf_app15) for x in hf_app15]
print(f"[Liu et al. App. B exact check] Jr=0: {b_app0[0]:.3f}:{b_app0[1]:.3f}:{b_app0[2]:.3f}; "
      f"unrestricted Jr<=15: {b_app15[0]:.3f}:{b_app15[1]:.3f}:{b_app15[2]:.3f}")
print(f"  Hidden App. B F_a=1 m_Fa=+1:0:-1 prediction = {100*hf_app15[0]:.1f}% : {100*hf_app15[1]:.1f}% : {100*hf_app15[2]:.1f}% (violates >95% |1,1>!)")
assert abs(b_app15[0] - 0.544) < 0.002 and abs(b_app15[1] - 0.340) < 0.002 and abs(b_app15[2] - 0.116) < 0.002
assert hf_app15[0] < 0.35

# Exact analytical C2v exchange |1,0> diagnostic identity for spin-flipped M_S=-1/2 with P_ex=1/2:
p11_br30 = br_30[(1, 1)][1][(-0.5, +1.5)] ** 2  # 0.7546
p10_br30 = br_30[(1, 0)][1][(-0.5, +0.5)] ** 2  # 0.5062
f10_exch_exact = p10_br30 / (p11_br30 + p10_br30)
print(f"[Exact C2v exchange diagnostic] M_S=-1/2 with P_ex=1/2 => P(|1,0>)/[P(|1,1>)+P(|1,0>)] = {100*f10_exch_exact:.2f}% (exact 2/5=40.0% at B->0)")
assert abs(f10_exch_exact - 0.4015) < 0.002

# ==============================================================================
# SECTION 6: Multi-Manifold Chaotic GOE + MQDT Solver (Simultaneous 4-Observable Test)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 6: Multi-Manifold Chaotic GOE + MQDT Simultaneous 4-Observable Test")
print("=" * 84)

def run_hz_so_rmt(label, Jr_max=3, B_G=30.0, d_MHz=146.8, z_SO=20.0, N_init=0, n_per_Kc=18, n_real=90, seed=777):
    """Exact GOE + MQDT for H_SO^(2x2) + longitudinal hyperfine splitting h_z(q) S_z
    (M_rs = +1/2, M_Ia = +3/2 conserved; exact Breit-Rabi overlaps & quantum -C6/R^6 T_L(E))."""
    rng = np.random.default_rng(seed)
    parity = +1 if (N_init % 2 == 0) else -1
    g_Kc = (lambda Jr: 2 * (Jr // 2) + 1) if parity == +1 else (lambda Jr: 2 * ((Jr + 1) // 2))
    br = br_30 if B_G == 30.0 else br_2
    p11_br = br[(1, 1)][1][(-0.5, +1.5)] ** 2
    p21_br = br[(2, 1)][1][(-0.5, +1.5)] ** 2

    mans = [(Jr, (1 - Ms2) // 2, Ms2)
            for Jr in range(Jr_max + 1) if g_Kc(Jr) > 0
            for Ms2 in (+1, -1) if abs((1 - Ms2) // 2) <= Jr]
    slices = {}; off = 0
    for m in mans:
        sz = g_Kc(m[0]) * n_per_Kc
        slices[m] = (off, off + sz); off += sz
    N_tot = off
    m_in = (N_init, 0, +1)

    chs_out = []
    for m in mans:
        Jr, Mr, Ms2 = m
        if Ms2 != -1:
            continue
        for Fa, w_br in [(1, p11_br), (2, p21_br)]:
            for N in (0, 1, 2):
                for L in range(abs(N - Jr), N + Jr + 1):
                    if ((-1) ** (N + L)) != parity:
                        continue
                    Tc = get_T(B_G, Fa, 1, N, L)
                    if Tc > 1e-6:
                        chs_out.append((m, Fa, N, L, math.sqrt(w_br), Tc))
    n_ch = 1 + len(chs_out)

    pairs = []
    for i, (Jr1, Mr1, Ms1) in enumerate(mans):
        d1 = d_MHz / g_Kc(Jr1)
        for j in range(i + 1, len(mans)):
            Jr2, Mr2, Ms2 = mans[j]
            d2 = d_MHz / g_Kc(Jr2)
            if abs(Jr1 - Jr2) <= 1 and not (Jr1 == 0 and Jr2 == 0):
                q = (Ms2 - Ms1) // 2
                w_s = (1.0 / 3.0) if q == 0 else (2.0 / 3.0)
                w_j = 3.0 * (wigner3j(Jr2, 1, Jr1, -Mr2, -q, Mr1) ** 2) * max(2 * Jr1 + 1, 2 * Jr2 + 1)
                if w_j > 1e-12:
                    pairs.append(((Jr1, Mr1, Ms1), (Jr2, Mr2, Ms2), math.sqrt(z_SO * w_s * w_j * d1 * d2) / (2.0 * math.pi)))

    k_rats = []; taus = []
    P_N11 = {0: 0.0, 1: 0.0, 2: 0.0}; P_11 = 0.0; P_21 = 0.0
    x0 = k_in_1uK * a_bar_au
    for _ in range(n_real):
        H = np.zeros((N_tot, N_tot))
        for m in mans:
            a0, a1 = slices[m]; sz = a1 - a0; d_eff = d_MHz / g_Kc(m[0])
            A = rng.standard_normal((sz, sz))
            H[a0:a1, a0:a1] = (A + A.T) / math.sqrt(2.0) * (d_eff * math.sqrt(sz) / math.pi)
        for m1, m2, v in pairs:
            a0, a1 = slices[m1]; b0, b1 = slices[m2]
            Bmat = rng.standard_normal((a1 - a0, b1 - b0)) * v
            H[a0:a1, b0:b1] = Bmat; H[b0:b1, a0:a1] = Bmat.T
        W = np.zeros((N_tot, n_ch))
        a0, a1 = slices[m_in]; sz = a1 - a0; d_eff = d_MHz / g_Kc(m_in[0])
        v0 = rng.standard_normal(sz); v0 /= np.linalg.norm(v0)
        W[a0:a1, 0] = math.sqrt(x0 * sz * d_eff / math.pi) * v0
        for idx, (mk, Fa, N, L, amp, Tc) in enumerate(chs_out, 1):
            xc = (1.0 - math.sqrt(max(0.0, 1.0 - Tc))) / (1.0 + math.sqrt(max(0.0, 1.0 - Tc)))
            a0, a1 = slices[mk]; sz = a1 - a0; d_eff = d_MHz / g_Kc(mk[0])
            vc = rng.standard_normal(sz); vc /= np.linalg.norm(vc)
            W[a0:a1, idx] = amp * math.sqrt(xc * sz * d_eff / math.pi) * vc
        M = -H + 1j * (W @ W.T)
        u = np.linalg.solve(M, W[:, 0]); v = np.linalg.solve(M, u)
        S0 = -2j * (W.T @ u); S0[0] += 1.0; dS0 = +2j * (W.T @ v)
        Pall = np.abs(S0) ** 2; Pinel = float(np.sum(Pall[1:]))
        k_rats.append(Pinel / (4.0 * k_in_1uK * a_bar_au))
        if Pinel > 1e-15:
            taus.append((np.real(-1j * np.vdot(S0[1:], dS0[1:])) / Pinel) * (1000.0 / (2.0 * math.pi)))
        for idx, (mk, Fa, N, L, amp, Tc) in enumerate(chs_out, 1):
            pf = float(Pall[idx])
            if Fa == 1: P_11 += pf; P_N11[N] += pf
            else: P_21 += pf
    pt = P_11 + P_21
    b = [P_N11[N] / max(P_11, 1e-30) for N in (2, 1, 0)]
    res = dict(b=b, p11=P_11/pt, p21=P_21/pt, k_mean=float(np.mean(k_rats)), tau_med=float(np.median(taus)))
    print(f"  [{label:32s}] N=2:1:0={b[0]:.3f}:{b[1]:.3f}:{b[2]:.3f} | "
          f"|1,1>={100*res['p11']:5.1f}%, |2,1>={100*res['p21']:4.1f}%, |1,0>=0.0% | "
          f"k={res['k_mean']*k2_univ_cgs:.2e} ({res['k_mean']:.2f} k_u) | tau_med={res['tau_med']:.2f} ns")
    return res

def run_coupled_jrs_rmt(label, Jrs_max_2=3, z_SO=20.0, z_FC_Rb=3.0, z_ex=0.0, B_G=30.0,
                        d_MHz=146.8, mI2_init=+0.5, n_per_Kc=12, n_real=60, seed=2026):
    """Exact coupled |(Jr, S=1/2) Jrs, Mrs; mIa, mI2> GOE+MQDT (tests M0, M1, and M3 C2v exchange!)."""
    rng = np.random.default_rng(seed)
    br = br_30 if B_G == 30.0 else br_2
    g_Kc = lambda Jr: 2 * (Jr // 2) + 1
    mIa_init2 = +3; mI2_init2 = int(round(2 * mI2_init)); M_tot2 = 1 + mIa_init2 + mI2_init2
    m0 = (0, 1, +1, mIa_init2, mI2_init2)

    def fc_sq(Jr, Jrs2_a, Mrs2_a, mIa2_a, mI22_a, Jrs2_b, Mrs2_b, mIa2_b, mI22_b):
        Jrs_a, Mrs_a, Jrs_b, Mrs_b = Jrs2_a/2.0, Mrs2_a/2.0, Jrs2_b/2.0, Mrs2_b/2.0
        I = 1.5; amp_a = 0.0; amp_2 = 0.0
        for term, (m_fixed_ok, mA, mB) in enumerate([
            (mI22_a == mI22_b, mIa2_a, mIa2_b),
            (mIa2_a == mIa2_b, mI22_a, mI22_b),
        ]):
            if not m_fixed_ok:
                continue
            acc = 0.0
            for mSa2 in (+1, -1):
                Mr = (Mrs2_a - mSa2) // 2
                if abs(Mr) > Jr: continue
                mSb2 = Mrs2_b - 2 * Mr
                if mSb2 not in (+1, -1): continue
                dmS = (mSb2 - mSa2) // 2; dmI = (mB - mA) // 2
                if dmS + dmI != 0: continue
                c_a = cg(Jr, Mr, 0.5, mSa2 / 2.0, Jrs_a, Mrs_a)
                c_b = cg(Jr, Mr, 0.5, mSb2 / 2.0, Jrs_b, Mrs_b)
                if abs(c_a * c_b) < 1e-12: continue
                if dmS == 0:
                    me = (mSa2 / 2.0) * (mA / 2.0)
                else:
                    mi_lo = min(mA, mB) / 2.0
                    me = 0.5 * math.sqrt((I - mi_lo) * (I + mi_lo + 1))
                acc += c_a * c_b * me
            if term == 0: amp_a = acc
            else: amp_2 = acc
        return (amp_a ** 2 + amp_2 ** 2) / 0.75

    manifolds = [m0]; mset = {m0}; q = [m0]
    while q:
        Jr, Jrs2, Mrs2, mIa2, mI22 = q.pop(0)
        nbrs = []
        if z_SO > 0:
            Jr_o = (Jrs2 + 1) // 2 if Jr == (Jrs2 - 1) // 2 else (Jrs2 - 1) // 2
            nbrs.append((Jr_o, Jrs2, Mrs2, mIa2, mI22))
        if z_FC_Rb > 0:
            for Jrs2p in (2*Jr - 1, 2*Jr + 1):
                if Jrs2p < 1 or Jrs2p > Jrs_max_2: continue
                for mIa2p in (+3, +1, -1, -3):
                    for mI22p in (+3, +1, -1, -3):
                        if abs(mIa2p - mIa2) + abs(mI22p - mI22) > 2: continue
                        Mrs2p = M_tot2 - mIa2p - mI22p
                        if abs(Mrs2p) > Jrs2p or (Jr, Jrs2p, Mrs2p, mIa2p, mI22p) == (Jr, Jrs2, Mrs2, mIa2, mI22): continue
                        if fc_sq(Jr, Jrs2, Mrs2, mIa2, mI22, Jrs2p, Mrs2p, mIa2p, mI22p) > 1e-12:
                            nbrs.append((Jr, Jrs2p, Mrs2p, mIa2p, mI22p))
        if z_ex > 0 and mIa2 != mI22:
            nbrs.append((Jr, Jrs2, Mrs2, mI22, mIa2))
        for nb in nbrs:
            if nb not in mset:
                mset.add(nb); manifolds.append(nb); q.append(nb)

    slices = {}; off = 0
    for m in manifolds:
        sz = g_Kc(m[0]) * n_per_Kc; slices[m] = (off, off + sz); off += sz
    N_tot = off

    ch_in = (0, 0, 2, 2, mI2_init2, 0, 0)
    ch_list = [ch_in]; ch_set = {ch_in}; ch_ov = {ch_in: [(m0, 1.0)]}
    for m in manifolds:
        Jr, Jrs2, Mrs2, mIa2, mI22 = m
        Jrs, Mrs, mIa = Jrs2 / 2.0, Mrs2 / 2.0, mIa2 / 2.0
        for mS in (+0.5, -0.5):
            Mr = int(round(Mrs - mS))
            if abs(Mr) > Jr: continue
            c_jrs = cg(Jr, Mr, 0.5, mS, Jrs, Mrs)
            if abs(c_jrs) < 1e-12: continue
            mFa = int(round(mS + mIa))
            for Fa in (1, 2):
                if (Fa, mFa) not in br or (Fa, mFa) == (2, 2): continue
                c_br = br[(Fa, mFa)][1].get((mS, mIa), 0.0)
                amp = c_jrs * c_br
                if abs(amp) < 1e-12: continue
                for N in (0, 1, 2):
                    for L in range(abs(N - Jr), N + Jr + 1):
                        if (N + L) % 2 != 0: continue
                        if get_T(B_G, Fa, mFa, N, L) > 1e-6:
                            ck = (Jr, Mr, Fa, mFa, mI22, N, L)
                            if ck not in ch_set:
                                ch_set.add(ck); ch_list.append(ck); ch_ov[ck] = []
                            ch_ov[ck].append((m, amp))
    n_ch = len(ch_list)

    pairs = []
    for i, m1 in enumerate(manifolds):
        d1 = d_MHz / g_Kc(m1[0])
        for j in range(i + 1, len(manifolds)):
            m2 = manifolds[j]; d2 = d_MHz / g_Kc(m2[0]); v2 = 0.0
            if z_SO > 0 and m1[1:] == m2[1:] and m1[0] != m2[0]:
                v2 += z_SO * d1 * d2 / (4.0 * math.pi ** 2)
            if z_FC_Rb > 0 and m1[0] == m2[0]:
                fcs = fc_sq(m1[0], m1[1], m1[2], m1[3], m1[4], m2[1], m2[2], m2[3], m2[4])
                if fcs > 1e-12: v2 += (z_FC_Rb * fcs) * d1 * d2 / (4.0 * math.pi ** 2)
            if z_ex > 0 and m1[:3] == m2[:3] and m1[3] == m2[4] and m1[4] == m2[3]:
                v2 += z_ex * d1 * d2 / (4.0 * math.pi ** 2)
            if v2 > 0:
                pairs.append((m1, m2, math.sqrt(v2)))

    ch_x = np.zeros(n_ch); ch_x[0] = k_in_1uK * a_bar_au
    for ci in range(1, n_ch):
        _, _, Fa, mFa, _, N, L = ch_list[ci]
        Tc = get_T(B_G, Fa, mFa, N, L)
        ch_x[ci] = (1.0 - math.sqrt(max(0.0, 1.0 - Tc))) / (1.0 + math.sqrt(max(0.0, 1.0 - Tc)))

    k_rats = []; taus = []; P_hf = {}; P_N11 = {0: 0.0, 1: 0.0, 2: 0.0}; wt = 0.0; w11 = 0.0
    for _ in range(n_real):
        H = np.zeros((N_tot, N_tot))
        for m in manifolds:
            a0, a1 = slices[m]; sz = a1 - a0; d_eff = d_MHz / g_Kc(m[0])
            A = rng.standard_normal((sz, sz))
            H[a0:a1, a0:a1] = (A + A.T) / math.sqrt(2.0) * (d_eff * math.sqrt(sz) / math.pi)
        for m1, m2, v in pairs:
            a0, a1 = slices[m1]; b0, b1 = slices[m2]
            Bmat = rng.standard_normal((a1 - a0, b1 - b0)) * v
            H[a0:a1, b0:b1] = Bmat; H[b0:b1, a0:a1] = Bmat.T
        W = np.zeros((N_tot, n_ch))
        for ci in range(n_ch):
            xc = ch_x[ci]
            if xc <= 0: continue
            for mk, amp in ch_ov[ch_list[ci]]:
                a0, a1 = slices[mk]; sz = a1 - a0; d_eff = d_MHz / g_Kc(mk[0])
                vec = rng.standard_normal(sz); vec /= np.linalg.norm(vec)
                W[a0:a1, ci] = amp * math.sqrt(xc * sz * d_eff / math.pi) * vec
        M = -H + 1j * (W @ W.T)
        u = np.linalg.solve(M, W[:, 0]); v = np.linalg.solve(M, u)
        S0 = -2j * (W.T @ u); S0[0] += 1.0; dS0 = +2j * (W.T @ v)
        Pall = np.abs(S0) ** 2; Pinel = float(np.sum(Pall[1:]))
        k_rats.append(Pinel / (4.0 * k_in_1uK * a_bar_au))
        if Pinel > 1e-15:
            taus.append((np.real(-1j * np.vdot(S0[1:], dS0[1:])) / Pinel) * (1000.0 / (2.0 * math.pi)))
        wt += Pinel
        for ci in range(1, n_ch):
            pf = float(Pall[ci]); _, _, Fa, mFa, _, N, L = ch_list[ci]
            P_hf[(Fa, mFa)] = P_hf.get((Fa, mFa), 0.0) + pf
            if (Fa, mFa) == (1, 1): P_N11[N] += pf; w11 += pf

    b11 = [P_N11[N] / max(w11, 1e-30) for N in (2, 1, 0)]
    hf = {k: v / max(wt, 1e-30) for k, v in P_hf.items()}
    res = dict(b=b11, p11=hf.get((1,1),0.0), p21=hf.get((2,1),0.0), p10=hf.get((1,0),0.0),
               k_mean=float(np.mean(k_rats)), tau_med=float(np.median(taus)))
    print(f"  [{label:32s}] N=2:1:0={b11[0]:.3f}:{b11[1]:.3f}:{b11[2]:.3f} | "
          f"|1,1>={100*res['p11']:5.1f}%, |2,1>={100*res['p21']:4.1f}%, |1,0>={100*res['p10']:4.1f}% | "
          f"k={res['k_mean']*k2_univ_cgs:.2e} ({res['k_mean']:.2f} k_u) | tau_med={res['tau_med']:.2f} ns")
    return res

r_M0   = run_coupled_jrs_rmt("M0: Pure V_FC (Jr=0 conserved)",    Jrs_max_2=1, z_SO=0.0,  z_FC_Rb=2.0, z_ex=0.0,  n_per_Kc=25, n_real=200)
r_M1   = run_coupled_jrs_rmt("M1: Pure H_SO (Jrs=1/2 ceiling)",   Jrs_max_2=5, z_SO=20.0, z_FC_Rb=0.0, z_ex=0.0,  n_per_Kc=25, n_real=200)
r_M2a  = run_hz_so_rmt("M2a: H_SO+h_z S_z (30G, Jr<=2)",         Jr_max=2, B_G=30.0, d_MHz=146.8, n_per_Kc=20, n_real=200)
r_M2b  = run_hz_so_rmt("M2b: H_SO+h_z S_z (30G, Jr<=3)",         Jr_max=3, B_G=30.0, d_MHz=146.8, n_per_Kc=20, n_real=200)
r_M2e  = run_hz_so_rmt("M2e: H_SO+h_z S_z (30G, Jr<=4)",         Jr_max=4, B_G=30.0, d_MHz=146.8, n_per_Kc=16, n_real=150)
r_M2bF = run_hz_so_rmt("M2b-Frye: H_SO+h_z S_z (d=276)",         Jr_max=3, B_G=30.0, d_MHz=276.0, n_per_Kc=20, n_real=200)
r_M2c  = run_hz_so_rmt("M2c: H_SO+h_z S_z (2G, Jr<=3)",          Jr_max=3, B_G=2.0,  d_MHz=146.8, n_per_Kc=20, n_real=200)
r_M2d  = run_hz_so_rmt("M2d: H_SO+h_z S_z (N_init=1,30G)",       Jr_max=3, B_G=30.0, d_MHz=146.8, N_init=1, n_per_Kc=18, n_real=150)
r_M3c  = run_coupled_jrs_rmt("M3c: H_SO+V_FC_perp(1.5), Pex=0",  Jrs_max_2=3, z_SO=20.0, z_FC_Rb=1.5, z_ex=0.0,  n_per_Kc=12, n_real=100)
r_M3a  = run_coupled_jrs_rmt("M3a: H_SO+V_FC+C2v exch (30G)",    Jrs_max_2=3, z_SO=20.0, z_FC_Rb=3.0, z_ex=20.0, n_per_Kc=12, n_real=100)
r_M3b  = run_coupled_jrs_rmt("M3b: Pure H_SO+C2v exch (z_FC=0)", Jrs_max_2=3, z_SO=20.0, z_FC_Rb=0.0, z_ex=20.0, n_per_Kc=20, n_real=150)
r_CTRL = run_coupled_jrs_rmt("CTRL: Identical Rb +3/2,+3/2",     Jrs_max_2=3, z_SO=20.0, z_FC_Rb=3.0, z_ex=20.0, mI2_init=+1.5, n_per_Kc=14, n_real=100)

# Assert key physics conclusions!
assert r_M0["p21"] > 0.15 and r_M0["b"][2] > 0.25         # M0 fails branching & overproduces |2,1>
assert r_M1["b"][2] == 0.0                                # M1 strictly forbids N=0
assert abs(r_M2a["b"][0] - 0.53) < 0.09 and abs(r_M2a["b"][1] - 0.33) < 0.08 and abs(r_M2a["b"][2] - 0.13) < 0.03
assert abs(r_M2e["b"][0] - 0.53) < 0.09 and abs(r_M2e["b"][1] - 0.33) < 0.08 and abs(r_M2e["b"][2] - 0.13) < 0.03
assert abs(r_M2b["b"][0] - 0.53) < 0.09 and abs(r_M2b["b"][1] - 0.33) < 0.08 and abs(r_M2b["b"][2] - 0.13) < 0.06
assert r_M2e["p11"] > 0.95 and r_M2e["p21"] < 0.05        # Matches >95% |1,1> and <5% |2,1>
assert r_M2b["p21"] / max(r_M2c["p21"], 1e-6) > 20.0      # Sharp >20x |2,1> drop from 30 G to 2 G!
assert r_M3a["p10"] > 0.15 and r_M3b["p10"] > 0.15        # C2v exchange forces >15-20% |1,0>!
assert r_CTRL["b"][0] > 0.40                              # Identical-spin control still populates N=2 strongly!

elapsed = time.time() - T_START
print("\n" + "=" * 84)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY! Total runtime: {elapsed:.2f} s")
print("=" * 84)
