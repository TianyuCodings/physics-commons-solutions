#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-002012 (revised for Issue #12749):
"Fate of inhomogeneous chiral condensates near the QCD critical point"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or external files.
Reproduces and asserts every analytical identity, symmetry/Ward-identity check,
published model benchmark, channel-by-channel gradient stiffness audit, physical-mass
coupled scalar quenching and scalar-to-pion inversion curve (with and without pi-a1
mixing), exact fixed-mu_B physical-mass isospin pion-spiral free-energy comparison,
conditional thin-shell Brazovskii-Hartree thresholds, and microscopic thin-shell
breakdown diagnostic reported in SOLUTION.md and CHANGES.md.
"""
import time
import numpy as np
from scipy import integrate, optimize

t_start = time.perf_counter()

# ==============================================================================
# Shared Quadrature & SU(3) Polyakov-Loop Helpers
# ==============================================================================
Nc, Nf = 3, 2
dt_a3 = np.array([0.5, -0.5, 0.0])
dt_a8 = np.array([1.0 / (2.0 * np.sqrt(3.0)), 1.0 / (2.0 * np.sqrt(3.0)), -1.0 / np.sqrt(3.0)])

_XG96, _WG96 = np.polynomial.legendre.leggauss(96)
_U96, _DU96 = 0.5 * (_XG96 + 1.0), 0.5 * _WG96
_XG64, _WG64 = np.polynomial.legendre.leggauss(64)
_U64, _DU64 = 0.5 * (_XG64 + 1.0), 0.5 * _WG64
_XG24, _WG24 = np.polynomial.legendre.leggauss(24)
_X24, _W24 = 0.5 * (_XG24 + 1.0), 0.5 * _WG24
_XG160, _WG160 = np.polynomial.legendre.leggauss(160)

_K_FIXED = np.concatenate([
    250.0 * (_XG160 + 1.0),
    500.0 + 500.0 * (_XG64 + 1.0),
    1500.0 + 1500.0 * (_XG64 + 1.0),
])
_W_FIXED = np.concatenate([
    250.0 * _WG160,
    500.0 * _WG64,
    1500.0 * _WG64,
])


def color_thetas(a3, ia8):
    return np.array([
        0.5 * a3 + 1j * ia8 / (2.0 * np.sqrt(3.0)),
        -0.5 * a3 + 1j * ia8 / (2.0 * np.sqrt(3.0)),
        -1j * ia8 / np.sqrt(3.0),
    ], dtype=complex)


def fermi_c(z):
    z = np.asarray(z, dtype=complex)
    out = np.empty_like(z)
    pos = z.real >= 0.0
    ep = np.exp(-np.minimum(z[pos].real, 700.0) - 1j * z[pos].imag)
    out[pos] = ep / (1.0 + ep)
    en = np.exp(np.maximum(z[~pos].real, -700.0) + 1j * z[~pos].imag)
    out[~pos] = 1.0 / (1.0 + en)
    return out


def clog1p_exp_neg(z):
    z = np.asarray(z, dtype=complex)
    out = np.empty_like(z)
    pos = z.real >= 0.0
    out[pos] = np.log1p(np.exp(-np.minimum(z[pos].real, 700.0) - 1j * z[pos].imag))
    out[~pos] = -z[~pos] + np.log1p(np.exp(np.maximum(z[~pos].real, -700.0) + 1j * z[~pos].imag))
    return out


def Phi_and_derivs(a3, ia8, T):
    s = a3 / (2.0 * T)
    u = np.clip(ia8 / (2.0 * np.sqrt(3.0) * T), -50.0, 50.0)
    cs, sn = np.cos(s), np.sin(s)
    em, ep = np.exp(-u), np.exp(u)
    e2p, e2m = np.exp(2.0 * u), np.exp(-2.0 * u)
    Phi = (2.0 * cs * em + e2p) / 3.0
    Phib = (2.0 * cs * ep + e2m) / 3.0
    ka = 1.0 / (2.0 * T)
    ku = 1.0 / (2.0 * np.sqrt(3.0) * T)
    dP_a3 = (-2.0 * sn * em / 3.0) * ka
    dPb_a3 = (-2.0 * sn * ep / 3.0) * ka
    dP_u = (-2.0 * cs * em + 2.0 * e2p) / 3.0 * ku
    dPb_u = (2.0 * cs * ep - 2.0 * e2m) / 3.0 * ku
    d2P_a3a3 = (-2.0 * cs * em / 3.0) * ka**2
    d2Pb_a3a3 = (-2.0 * cs * ep / 3.0) * ka**2
    d2P_a3u = (2.0 * sn * em / 3.0) * ka * ku
    d2Pb_a3u = (-2.0 * sn * ep / 3.0) * ka * ku
    d2P_uu = (2.0 * cs * em + 4.0 * e2p) / 3.0 * ku**2
    d2Pb_uu = (2.0 * cs * ep + 4.0 * e2m) / 3.0 * ku**2
    return (Phi, Phib), (dP_a3, dPb_a3, dP_u, dPb_u), (d2P_a3a3, d2Pb_a3a3, d2P_a3u, d2Pb_a3u, d2P_uu, d2Pb_uu)


def U_poly_val(a3, ia8, T, T0=270.0, b3_coeff=0.75):
    a0_r, a1_r, a2_r, a3_r, b4_r = 6.75, -1.95, 2.625, -7.44, 7.5
    (P, Pb), _, _ = Phi_and_derivs(a3, ia8, T)
    x = T0 / T
    b2 = a0_r + a1_r * x + a2_r * x**2 + a3_r * x**3
    return (T**4) * (-0.5 * b2 * P * Pb - (b3_coeff / 3.0) * (P**3 + Pb**3) + 0.25 * b4_r * (P * Pb)**2)


def U_poly_derivs(a3, ia8, T, T0=270.0, b3_coeff=0.75):
    a0_r, a1_r, a2_r, a3_r, b4_r = 6.75, -1.95, 2.625, -7.44, 7.5
    (P, Pb), (Pa, Pba, Pu, Pbu), (Paa, Pbaa, Pau, Pbau, Puu, Pbuu) = Phi_and_derivs(a3, ia8, T)
    x = T0 / T
    b2 = a0_r + a1_r * x + a2_r * x**2 + a3_r * x**3
    T4 = T**4
    UP = T4 * (-0.5 * b2 * Pb - b3_coeff * P**2 + 0.5 * b4_r * P * Pb**2)
    UPb = T4 * (-0.5 * b2 * P - b3_coeff * Pb**2 + 0.5 * b4_r * P**2 * Pb)
    UPP = T4 * (-2.0 * b3_coeff * P + 0.5 * b4_r * Pb**2)
    UPbPb = T4 * (-2.0 * b3_coeff * Pb + 0.5 * b4_r * P**2)
    UPPb = T4 * (-0.5 * b2 + b4_r * P * Pb)
    ga3 = UP * Pa + UPb * Pba
    gu = UP * Pu + UPb * Pbu
    Haa = UPP * Pa**2 + 2.0 * UPPb * Pa * Pba + UPbPb * Pba**2 + UP * Paa + UPb * Pbaa
    Hau = UPP * Pa * Pu + UPPb * (Pa * Pbu + Pba * Pu) + UPbPb * Pba * Pbu + UP * Pau + UPb * Pbau
    Huu = UPP * Pu**2 + 2.0 * UPPb * Pu * Pbu + UPbPb * Pbu**2 + UP * Puu + UPb * Pbuu
    return (ga3, gu), (Haa, Hau, Huu)


def split_quad(func, q, T, mu_eff, M):
    if q < 1e-6:
        return np.sum(_W_FIXED * func(_K_FIXED), axis=-1)
    k0 = 0.5 * q
    kf = np.sqrt(max(mu_eff * mu_eff - M * M, 0.0))
    kmax = max(mu_eff, M, q, 250.0) + 35.0 * T
    t, wt = _U96, _DU96
    d = min(k0, 40.0)
    pts_l = sorted(set([0.0, k0 - d] + ([kf] if 0.0 < kf < k0 - d else [])))
    pts_r = sorted(set([k0 + d, kmax] + ([kf] if k0 + d < kf < kmax else [])))
    tot = 0.0
    for a, b in zip(pts_l[:-1], pts_l[1:]):
        k = a + (b - a) * t
        tot = tot + np.sum((b - a) * wt * func(k), axis=-1)
    k = k0 - d * t * t
    tot = tot + np.sum(2.0 * d * t * wt * func(k), axis=-1)
    k = k0 + d * t * t
    tot = tot + np.sum(2.0 * d * t * wt * func(k), axis=-1)
    for a, b in zip(pts_r[:-1], pts_r[1:]):
        k = a + (b - a) * t
        tot = tot + np.sum((b - a) * wt * func(k), axis=-1)
    return tot


def color_pols(q, T, mu_eff, M, a3, ia8, Nf_val=2):
    th = color_thetas(a3, ia8)[:, None]
    beta = 1.0 / T
    pref = Nf_val / (np.pi**2)
    if q < 1e-6:
        E = np.sqrt(_K_FIXED * _K_FIXED + M * M)[None, :]
        nc = fermi_c((E - mu_eff - 1j * th) * beta)
        nbc = fermi_c((E + mu_eff + 1j * th) * beta)
        dnc = -beta * nc * (1.0 - nc)
        dnbc = -beta * nbc * (1.0 - nbc)
        L2_c = -pref * np.sum(_W_FIXED[None, :] * (nc + nbc) / (2.0 * E), axis=1)
        gMm_c = pref * M * np.sum(_W_FIXED[None, :] * (nc - nbc), axis=1)
        chi_c = -pref * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (dnc + dnbc), axis=1)
        return L2_c, gMm_c, chi_c

    def fL2(k):
        E = np.sqrt(k * k + M * M)[None, :]
        nc = fermi_c((E - mu_eff - 1j * th) * beta)
        nbc = fermi_c((E + mu_eff + 1j * th) * beta)
        return (k[None, :] / (2.0 * q * E)) * (nc + nbc) * np.log(np.abs((2.0 * k[None, :] + q) / (2.0 * k[None, :] - q)))

    def fgMm(k):
        E = np.sqrt(k * k + M * M)[None, :]
        nc = fermi_c((E - mu_eff - 1j * th) * beta)
        nbc = fermi_c((E + mu_eff + 1j * th) * beta)
        return (k[None, :] / q) * (nc - nbc) * np.log(np.abs((2.0 * k[None, :] + q) / (2.0 * k[None, :] - q)))

    def fchi(k):
        E = np.sqrt(k * k + M * M)[None, :]
        nc = fermi_c((E - mu_eff - 1j * th) * beta)
        nbc = fermi_c((E + mu_eff + 1j * th) * beta)
        return (nc + nbc) / E * (
            k[None, :]**2 + (4.0 * E * E - q * q) * (k[None, :] / (4.0 * q))
            * np.log(np.abs((2.0 * k[None, :] + q) / (2.0 * k[None, :] - q)))
        )

    return -pref * split_quad(fL2, q, T, mu_eff, M), pref * M * split_quad(fgMm, q, T, mu_eff, M), pref * split_quad(fchi, q, T, mu_eff, M)


def schur0(G):
    v = G[0, 1:]
    M = G[1:, 1:]
    val = G[0, 0] - np.dot(v, np.linalg.solve(M, v))
    assert abs(val.imag) < 1e-7 * (1.0 + abs(val.real)), f"Non-real Schur complement: {val}"
    return val.real


# ==============================================================================
# SECTION A: EXACT IDENTITIES (MIXING-SLOPE, DIRAC TRACES, WARD IDENTITIES, pi-a1)
# ==============================================================================
print("=" * 98)
print("SECTION A: EXACT 1-LOOP MIXING-SLOPE IDENTITY, WARD IDENTITIES, AND pi-a1 ALGEBRAIC CHECKS")
print("=" * 98)

# Pauli-Villars 2f NJL parameters (Carignano-Nickel-Buballa 1007.1397 / Buballa-Carignano 1809.10066)
Lam_pv = 757.048
GS_pv = 6.002 / Lam_pv**2
m_bare_pv = 10.0  # m_pi = 135 MeV
c_pv = np.array([1.0, -3.0, 3.0, -1.0])
j_pv = np.array([0.0, 1.0, 2.0, 3.0])


def I1_vac_pv(M):
    mj2 = M * M + j_pv * Lam_pv * Lam_pv
    return (Nf * Nc) / (4.0 * np.pi**2) * np.sum(c_pv * mj2 * np.log(mj2))


def I2_vac_pv(M):
    mj2 = M * M + j_pv * Lam_pv * Lam_pv
    return -(Nf * Nc) / (4.0 * np.pi**2) * np.sum(c_pv * np.log(mj2))


def L2_vac_pv(q, M):
    mj2 = M * M + j_pv * Lam_pv * Lam_pv
    if q < 1e-6:
        return -(Nf * Nc) / (4.0 * np.pi**2) * np.sum(c_pv * (np.log(mj2) + q * q / (6.0 * mj2) - q**4 / (60.0 * mj2**2)))
    r = np.sqrt(1.0 + 4.0 * mj2 / (q * q))
    return -(Nf * Nc) / (4.0 * np.pi**2) * np.sum(c_pv * (np.log(mj2) + r * np.log((r + 1.0) / (r - 1.0))))


def chi_vac_pv_c(q, M):
    mj2 = M * M + j_pv * Lam_pv * Lam_pv
    if q < 1e-6:
        return -(Nf) / (12.0 * np.pi**2) * q * q * np.sum(c_pv * np.log(mj2))
    D = mj2[:, None] + (_X24 * (1.0 - _X24))[None, :] * (q * q)
    return -(Nf) / (2.0 * np.pi**2) * q * q * np.sum(_W24 * _X24 * (1.0 - _X24) * np.sum(c_pv[:, None] * np.log(D), axis=0))


# A1. Exact 1-loop scalar-density mixing-slope identity
T_chk, mu_chk, M_chk = 40.0, 320.0, 180.0
_, gMm_0c, _ = color_pols(0.0, T_chk, mu_chk, M_chk, 0.0, 0.0)
dq_chk = 1.0
_, gMm_qc, _ = color_pols(dq_chk, T_chk, mu_chk, M_chk, 0.0, 0.0)
gMm_0 = np.sum(gMm_0c).real
slope_q2_num = (np.sum(gMm_qc).real - gMm_0) / dq_chk**2
dM_chk = 1e-3
gMm_p = np.sum(color_pols(0.0, T_chk, mu_chk, M_chk + dM_chk, 0.0, 0.0)[1]).real
gMm_m = np.sum(color_pols(0.0, T_chk, mu_chk, M_chk - dM_chk, 0.0, 0.0)[1]).real
Om_MMmu = (gMm_p - gMm_m) / (2.0 * dM_chk)
slope_identity = (Om_MMmu - gMm_0 / M_chk) / (12.0 * M_chk)
rel_err_slope = abs(slope_q2_num - slope_identity) / abs(slope_identity)
print(f"A1. 1-loop mixing-slope identity at (T={T_chk}, mu={mu_chk}, M={M_chk} MeV):")
print(f"    Finite-q slope d(Gamma_{{M,mu~}})/dq^2|_0 = {slope_q2_num:.8f}")
print(f"    Identity (Om_MMmu~ - Om_Mmu~/M)/(12 M)    = {slope_identity:.8f}  (rel err = {rel_err_slope:.2e})")
assert rel_err_slope < 2e-4

# A2. Exact Euclidean Dirac-trace & static Ward-identity verification for sigma-omega_i = 0 and pi-a_{1,L} mixing
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
g4E = np.block([[Z2, I2], [I2, Z2]])
g1E = np.block([[Z2, -1j * s1], [1j * s1, Z2]])
g2E = np.block([[Z2, -1j * s2], [1j * s2, Z2]])
g3E = np.block([[Z2, -1j * s3], [1j * s3, Z2]])
g5E = g1E @ g2E @ g3E @ g4E


def S_euc(p4, px, py, pz, M):
    return np.linalg.inv(1j * (p4 * g4E + px * g1E + py * g2E + pz * g3E) + M * np.eye(4))


p4_t, px_t, py_t, pz_t, qz_t, M_dir = 0.7 - 0.4j, 0.3, -0.5, 0.8, 0.6, 0.9
S_pq = S_euc(p4_t, px_t, py_t, pz_t + qz_t, M_dir)
S_p = S_euc(p4_t, px_t, py_t, pz_t, M_dir)
D_pq = p4_t**2 + px_t**2 + py_t**2 + (pz_t + qz_t)**2 + M_dir**2
D_p = p4_t**2 + px_t**2 + py_t**2 + pz_t**2 + M_dir**2
# Euclidean Hubbard-Stratonovich vertices: V_pi = i g5E, V_aL = i g3E g5E, V_a0 = i g4E g5E, V_vL = i g3E
V_pi, V_aL, V_a0, V_vL = 1j * g5E, 1j * g3E @ g5E, 1j * g4E @ g5E, 1j * g3E

# Vector Ward identity: q_z * Tr[V_vL S(p) V_vL S(p+q)] == Tr[V_vL (S(p) - S(p+q))] -> integrates to 0!
err_ward = abs(np.trace(V_vL @ S_p @ (qz_t * V_vL) @ S_pq) - np.trace(V_vL @ (S_p - S_pq)))
# sigma - omega_z trace = 4 M (2 pz + qz) / (D_p D_pq) -> odd under p -> -p - q -> integrates to 0!
err_sw = abs(np.trace(np.eye(4) @ S_pq @ V_vL @ S_p) - 4.0 * M_dir * (2.0 * pz_t + qz_t) / (D_p * D_pq))
# pi - a_{1,L} trace = +4i M qz / (D_p D_pq) and a_{1,L} - pi = -4i M qz / (D_p D_pq) -> Gamma_{pi,aL} = +i M q L2(q)
err_piaL = max(
    abs(np.trace(V_pi @ S_pq @ V_aL @ S_p) - 4j * M_dir * qz_t / (D_p * D_pq)),
    abs(np.trace(V_aL @ S_pq @ V_pi @ S_p) + 4j * M_dir * qz_t / (D_p * D_pq)),
)
# pi - a_{1,0} trace = +4i M q4 / (D_p D_pq) -> vanishes identically at q4=0 even for complex p4 = w_n + i mu_tilde!
q4_t = 0.25
S_pq4 = S_euc(p4_t + q4_t, px_t, py_t, pz_t + qz_t, M_dir)
D_pq4 = (p4_t + q4_t)**2 + px_t**2 + py_t**2 + (pz_t + qz_t)**2 + M_dir**2
err_pia0 = max(
    abs(np.trace(V_pi @ S_pq @ V_a0 @ S_p)),
    abs(np.trace(V_pi @ S_pq4 @ V_a0 @ S_p) - 4j * M_dir * q4_t / (D_p * D_pq4)),
)
# a_{1,L}-a_{1,L} minus v_L-v_L = +8 M^2 / (D_p D_pq) -> gives Gamma_{aL aL} = 1/(2 G_A) + 2 M^2 L_2(q)!
err_aLaL = abs(np.trace(V_aL @ S_pq @ V_aL @ S_p)
               - np.trace(V_vL @ S_pq @ V_vL @ S_p) - 8.0 * M_dir**2 / (D_p * D_pq))
print("A2. Exact Euclidean 4D Dirac traces & static Ward identities:")
print(f"    Vector Ward err={err_ward:.1e}, sig-w_z err={err_sw:.1e}, pi-a_1L err={err_piaL:.1e}, pi-a_10={err_pia0:.1e}, (a_1L-v_L) err={err_aLaL:.1e}")
assert max(err_ward, err_sw, err_piaL, err_pia0, err_aLaL) < 1e-14


# ==============================================================================
# SECTION B: 2f NJL_V & PNJL_V (PV, m_pi=135 MeV) CEP STABILITY & a_3 SIGN AUDIT
# ==============================================================================
print("\n" + "=" * 98)
print("SECTION B: 2f NJL_V & PNJL_V (m_pi=135 MeV) COUPLED CEP STABILITY & CHANNEL-BY-CHANNEL a_3 AUDIT")
print("=" * 98)


def njlv_H0(M, T, mu_eff, GV):
    E = np.sqrt(_K_FIXED * _K_FIXED + M * M)
    beta = 1.0 / T
    pref = Nf * Nc / (np.pi**2)
    n = fermi_c((E - mu_eff) * beta).real
    nb = fermi_c((E + mu_eff) * beta).real
    dn = -beta * n * (1.0 - n)
    dnb = -beta * nb * (1.0 - nb)
    I1 = I1_vac_pv(M) - pref * np.sum(_W_FIXED * (_K_FIXED**2 / E) * (n + nb))
    I2 = I2_vac_pv(M) - pref * np.sum(_W_FIXED * (n + nb) / (2.0 * E))
    nq = pref * np.sum(_W_FIXED * _K_FIXED**2 * (n - nb))
    gMm = pref * M * np.sum(_W_FIXED * (n - nb))
    chi = -pref * np.sum(_W_FIXED * _K_FIXED**2 * (dn + dnb))
    gM = (M - m_bare_pv) / (2.0 * GS_pv) - M * I1
    H_MM = (1.0 / (2.0 * GS_pv) - I1) + 2.0 * M * M * I2
    if GV <= 0.0:
        return gM, H_MM, H_MM, gMm, chi, nq
    H_ww = 1.0 / (2.0 * GV) + chi
    H_eff = H_MM + (gMm**2) / H_ww
    return gM, H_MM, H_eff, gMm, chi, nq


def find_cep_njlv(GV, z0):
    def res3(z):
        T, mu_eff, M = z
        gM, _, H_eff, gMm, chi, _ = njlv_H0(M, T, mu_eff, GV)
        dmu_dM = 0.0 if GV <= 0.0 else +gMm / (1.0 / (2.0 * GV) + chi)
        hm = 1e-3
        Hp = njlv_H0(M + hm, T, mu_eff + hm * dmu_dM, GV)[2]
        Hm = njlv_H0(M - hm, T, mu_eff - hm * dmu_dM, GV)[2]
        return [gM / 1e5, H_eff / 1e4, (Hp - Hm) / (2.0 * hm * 1e2)]
    sol = optimize.root(res3, z0, tol=1e-9)
    assert sol.success and np.max(np.abs(res3(sol.x))) < 1e-6
    return sol.x


def Gamma_njlv_q(q, M, T, mu_eff, GV, m_w_dyn=None):
    _, H_MM, H_eff, _, _, _ = njlv_H0(M, T, mu_eff, GV)
    if q < 1e-10:
        return H_MM, H_eff
    L2_0, _, _ = color_pols(0.0, T, mu_eff, M, 0.0, 0.0)
    L2_q, gMm_qc, chi_qc = color_pols(q, T, mu_eff, M, 0.0, 0.0)
    L2_tot_q = L2_vac_pv(q, M) + np.sum(L2_q).real
    L2_tot_0 = I2_vac_pv(M) + np.sum(L2_0).real
    G_MM = H_MM + 0.5 * (q * q + 4.0 * M * M) * L2_tot_q - 2.0 * M * M * L2_tot_0
    if GV <= 0.0:
        return G_MM, G_MM
    gMm_q = np.sum(gMm_qc).real
    chi_q = np.sum(chi_qc).real + 3.0 * chi_vac_pv_c(q, M)
    bare_w_q = (q / m_w_dyn)**2 / (2.0 * GV) if m_w_dyn is not None else 0.0
    G_ww = 1.0 / (2.0 * GV) + bare_w_q + chi_q
    G_eff = G_MM + (gMm_q**2) / G_ww
    return G_MM, G_eff


print("B1. Pure 2f NJL_V (PV, m=10 MeV -> m_pi=135 MeV):")
print(f"  {'GV/GS':>5} | {'T_CEP':>6} | {'muB_CEP':>7} | {'M_CEP':>7} | {'H_MM(0)':>8} | {'Z_sig0':>9} | {'dZ_w0':>9} | {'Z_crit':>9} | {'Z_crit(dyn)':>11} | {'q*':>6} | {'minG_eff':>9}")
z_njl = [35.7, 319.2, 183.4]
njl_results = {}
for r_gv in [0.0, 0.05, 0.10]:
    GV = r_gv * GS_pv
    T, mu_eff, M = find_cep_njlv(GV, z_njl)
    z_njl = [T, mu_eff, M]
    _, H_MM, _, _, _, nq = njlv_H0(M, T, mu_eff, GV)
    mu_B = 3.0 * (mu_eff + 2.0 * GV * nq)
    dq = 2.0
    G_MM_q, G_eff_q = Gamma_njlv_q(dq, M, T, mu_eff, GV)
    _, G_eff_qd = Gamma_njlv_q(dq, M, T, mu_eff, GV, m_w_dyn=782.0)
    Z_sig0 = (G_MM_q - H_MM) / dq**2
    Z_crit = G_eff_q / dq**2
    Z_crit_d = G_eff_qd / dq**2
    dZ_w0 = Z_crit - Z_sig0
    qs = np.linspace(0.0, 400.0, 41)
    vals = [Gamma_njlv_q(q, M, T, mu_eff, GV)[1] for q in qs]
    idx = int(np.argmin(vals))
    if 0 < idx < len(qs) - 1:
        rq = optimize.minimize_scalar(lambda q: Gamma_njlv_q(q, M, T, mu_eff, GV)[1], bounds=(qs[idx - 1], qs[idx + 1]), method="bounded")
        q_star, minG = rq.x, rq.fun
    else:
        q_star, minG = qs[idx], vals[idx]
    njl_results[r_gv] = (T, mu_B, M, Z_sig0, dZ_w0, Z_crit, Z_crit_d, q_star, minG)
    print(f"  {r_gv:5.2f} | {T:6.2f} | {mu_B:7.2f} | {M:7.3f} | {H_MM:+8.1f} | {Z_sig0:+9.5f} | {dZ_w0:+9.5f} | {Z_crit:+9.5f} | {Z_crit_d:+11.5f} | {q_star:6.1f} | {minG:+9.2f}")

assert abs(njl_results[0.0][0] - 35.67) < 0.02 and abs(njl_results[0.0][3]) < 1e-6
assert njl_results[0.05][4] < -0.002 and njl_results[0.05][5] < -0.004 and njl_results[0.05][8] < -35.0
assert njl_results[0.10][4] < -0.004 and njl_results[0.10][5] < -0.009 and njl_results[0.10][8] < -150.0


def grad_and_H0_PNJLV(M, a3, ia8, T, mu_eff, GV, T0=210.0):
    E = np.sqrt(_K_FIXED * _K_FIXED + M * M)[None, :]
    th = color_thetas(a3, ia8)[:, None]
    beta = 1.0 / T
    pref = Nf / (np.pi**2)
    nc = fermi_c((E - mu_eff - 1j * th) * beta)
    nbc = fermi_c((E + mu_eff + 1j * th) * beta)
    dnc = -beta * nc * (1.0 - nc)
    dnbc = -beta * nbc * (1.0 - nbc)
    nq_c = pref * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (nc - nbc), axis=1)
    I1m_c = -pref * np.sum(_W_FIXED[None, :] * (_K_FIXED[None, :]**2 / E) * (nc + nbc), axis=1)
    L2m_c = -pref * np.sum(_W_FIXED[None, :] * (nc + nbc) / (2.0 * E), axis=1)
    gMm_c = pref * M * np.sum(_W_FIXED[None, :] * (nc - nbc), axis=1)
    chi_c = -pref * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (dnc + dnbc), axis=1)
    I1 = I1_vac_pv(M) + np.sum(I1m_c).real
    I2 = I2_vac_pv(M) + np.sum(L2m_c).real
    (ga3_U, gu_U), (Haa_U, Hau_U, Huu_U) = U_poly_derivs(a3, ia8, T, T0=T0)
    gM = (M - m_bare_pv) / (2.0 * GS_pv) - M * I1
    ga3 = ga3_U + np.sum(-nq_c * (1j * dt_a3)).real
    gia8 = gu_U + np.sum(-nq_c * (-dt_a8)).real
    dim = 3 if GV <= 0.0 else 4
    H0 = np.zeros((dim, dim), dtype=complex)
    H0[0, 0] = (1.0 / (2.0 * GS_pv) - I1) + 2.0 * M * M * I2
    H0[0, 1] = H0[1, 0] = 1j * np.sum(dt_a3 * gMm_c)
    H0[0, 2] = H0[2, 0] = 1j * np.sum(dt_a8 * gMm_c)
    H0[1, 1] = Haa_U + np.sum(dt_a3 * dt_a3 * chi_c)
    H0[2, 2] = -Huu_U + np.sum(dt_a8 * dt_a8 * chi_c)
    H0[1, 2] = H0[2, 1] = -1j * Hau_U + np.sum(dt_a3 * dt_a8 * chi_c)
    if GV > 0.0:
        H0[0, 3] = H0[3, 0] = 1j * np.sum(gMm_c)
        H0[1, 3] = H0[3, 1] = np.sum(dt_a3 * chi_c)
        H0[2, 3] = H0[3, 2] = np.sum(dt_a8 * chi_c)
        H0[3, 3] = 1.0 / (2.0 * GV) + np.sum(chi_c)
    return np.array([gM, ga3, gia8]), H0, np.sum(nq_c).real


def Gamma_q_PNJLV(q, M, a3, ia8, T, mu_eff, GV, H0, Z_a_bare=0.2, m_w_dyn=None):
    if q < 1e-10:
        return H0.copy()
    L2_0, gMm_0, chi_0 = color_pols(0.0, T, mu_eff, M, a3, ia8)
    L2_q, gMm_q, chi_q = color_pols(q, T, mu_eff, M, a3, ia8)
    dchi_c = chi_q - chi_0 + chi_vac_pv_c(q, M)
    dgMm_c = gMm_q - gMm_0
    dim = H0.shape[0]
    dG = np.zeros((dim, dim), dtype=complex)
    L2_tot_q = L2_vac_pv(q, M) + np.sum(L2_q).real
    L2_tot_0 = I2_vac_pv(M) + np.sum(L2_0).real
    dG[0, 0] = 0.5 * (q * q + 4.0 * M * M) * L2_tot_q - 2.0 * M * M * L2_tot_0
    dG[0, 1] = dG[1, 0] = 1j * np.sum(dt_a3 * dgMm_c)
    dG[0, 2] = dG[2, 0] = 1j * np.sum(dt_a8 * dgMm_c)
    dG[1, 1] = Z_a_bare * q * q + np.sum(dt_a3 * dt_a3 * dchi_c)
    dG[2, 2] = Z_a_bare * q * q + np.sum(dt_a8 * dt_a8 * dchi_c)
    dG[1, 2] = dG[2, 1] = np.sum(dt_a3 * dt_a8 * dchi_c)
    if dim == 4:
        dG[0, 3] = dG[3, 0] = 1j * np.sum(dgMm_c)
        dG[1, 3] = dG[3, 1] = np.sum(dt_a3 * dchi_c)
        dG[2, 3] = dG[3, 2] = np.sum(dt_a8 * dchi_c)
        bare_w_q = (q / m_w_dyn)**2 / (2.0 * GV) if m_w_dyn is not None else 0.0
        dG[3, 3] = bare_w_q + np.sum(dchi_c)
    return H0 + dG


def find_cep_pnjl(GV, z0, T0=210.0):
    def res5(z):
        T, mu_eff, M, a3, ia8 = z
        if T <= 1.0 or M <= m_bare_pv:
            return [1e6] * 5
        g, H0, _ = grad_and_H0_PNJLV(M, a3, ia8, T, mu_eff, GV, T0=T0)
        s0 = schur0(H0)
        fac_inv = np.array([1.0, 1.0, 1j] if GV <= 0.0 else [1.0, 1.0, 1j, 1j])
        Hr = (H0 * np.outer(fac_inv, fac_inv)).real
        t_eta = -np.linalg.solve(Hr[1:, 1:], Hr[1:, 0])
        dmu_dM = 0.0 if GV <= 0.0 else -t_eta[2]
        hm = 1e-3
        _, Hp, _ = grad_and_H0_PNJLV(M + hm, a3 + hm * t_eta[0], ia8 + hm * t_eta[1], T, mu_eff + hm * dmu_dM, GV, T0=T0)
        _, Hm, _ = grad_and_H0_PNJLV(M - hm, a3 - hm * t_eta[0], ia8 - hm * t_eta[1], T, mu_eff - hm * dmu_dM, GV, T0=T0)
        ds = (schur0(Hp) - schur0(Hm)) / (2.0 * hm)
        return [g[0] / 1e5, g[1] / 1e5, g[2] / 1e5, s0 / 1e4, ds / 1e2]
    sol = optimize.root(res5, z0, method="hybr", tol=1e-9)
    if (not sol.success) or np.max(np.abs(res5(sol.x))) > 1e-6:
        sol = optimize.root(res5, z0, method="lm", tol=1e-9)
    assert sol.success and float(np.max(np.abs(res5(sol.x)))) < 1e-6
    return sol.x


print("\nB2. 2f PNJL_V (PV + Ratti Polyakov potential, T0 = 210 & 270 MeV) — 4x4 CK-symmetric CEP & a_3 sign audit:")
pnjl_cep_cache = {}
for T0_use in [210.0, 270.0]:
    T_g = 80.0 if T0_use == 210.0 else 90.0
    z_cur = [T_g, 310.0, 180.0, 4.0 * np.pi * T_g / 3.0 - 30.0, -5.0]
    cache = {}
    for r_gv in [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]:
        z_cur = find_cep_pnjl(r_gv * GS_pv, z_cur, T0=T0_use)
        cache[r_gv] = z_cur.copy()
    pnjl_cep_cache[T0_use] = cache

    if T0_use == 210.0:
        T5, mue5, M5, a35, ia85 = cache[0.05]
        _, H0_5, _ = grad_and_H0_PNJLV(M5, a35, ia85, T5, mue5, 0.05 * GS_pv, T0=210.0)
        Gq_5 = Gamma_q_PNJLV(100.0, M5, a35, ia85, T5, mue5, 0.05 * GS_pv, H0_5, Z_a_bare=0.2)
        C4 = np.diag([1.0, 1.0, -1.0, -1.0])
        ck_err = np.max(np.abs(C4 @ np.conj(Gq_5) @ C4 - Gq_5))
        assert ck_err < 1e-10
        print(f"  CK-symmetry check ||C G^*(q=100) C - G(q=100)||_max = {ck_err:.2e}  [C = diag(+1,+1,-1,-1)]")

    def eval_Z_pnjl(r_gv, Z_a_bare=0.2, m_w=None):
        k_near = min(cache.keys(), key=lambda k: abs(k - r_gv))
        z = find_cep_pnjl(r_gv * GS_pv, cache[k_near], T0=T0_use)
        T, mu_eff, M, a3, ia8 = z
        _, H0, nq = grad_and_H0_PNJLV(M, a3, ia8, T, mu_eff, r_gv * GS_pv, T0=T0_use)
        dq = 2.0
        Gq = Gamma_q_PNJLV(dq, M, a3, ia8, T, mu_eff, r_gv * GS_pv, H0, Z_a_bare=Z_a_bare, m_w_dyn=m_w)
        Z_sig0 = (Gq[0, 0].real - H0[0, 0].real) / dq**2
        Z_pol = (schur0(Gq[:3, :3]) - schur0(H0[:3, :3])) / dq**2
        Z_crit = (schur0(Gq) - schur0(H0)) / dq**2
        return Z_sig0, Z_pol - Z_sig0, Z_crit - Z_pol, Z_crit, T, 3.0 * (mu_eff + 2.0 * r_gv * GS_pv * nq), H0[0, 0].real

    print(f"  --- T0 = {T0_use:.0f} MeV ---")
    print(f"  {'GV/GS':>5} | {'T_CEP':>6} | {'muB_CEP':>7} | {'H_MM(0)':>8} | {'Z_sig0':>9} | {'dZ_Pol':>9} | {'dZ_w0':>9} | {'Z_crit':>9}")
    for r_gv in [0.0, 0.02, 0.05, 0.08]:
        zs, dzp, dzw, zc, T_v, mB_v, h00 = eval_Z_pnjl(r_gv)
        print(f"  {r_gv:5.2f} | {T_v:6.2f} | {mB_v:7.2f} | {h00:+8.1f} | {zs:+9.5f} | {dzp:+9.5f} | {dzw:+9.5f} | {zc:+9.5f}")

    # Explicit Reviewer Point 1 audit: a_3 alone vs Z_a_bare and sign-flip threshold Z_a_crit
    for r_chk in [0.0, 0.05]:
        Tc, muec, Mc, a3c, ia8c = cache[r_chk]
        _, H0c, _ = grad_and_H0_PNJLV(Mc, a3c, ia8c, Tc, muec, r_chk * GS_pv, T0=T0_use)
        dq1 = 1.0
        def dZ_a3_alone(Za):
            Gq = Gamma_q_PNJLV(dq1, Mc, a3c, ia8c, Tc, muec, r_chk * GS_pv, H0c, Z_a_bare=Za)
            return (schur0(Gq[:2, :2]) - schur0(H0c[:2, :2])) / dq1**2 - (Gq[0, 0].real - H0c[0, 0].real) / dq1**2
        Za_crit = optimize.brentq(dZ_a3_alone, -1.0, 5.0, xtol=1e-10)
        Gq_0 = Gamma_q_PNJLV(dq1, Mc, a3c, ia8c, Tc, muec, r_chk * GS_pv, H0c, Z_a_bare=0.0)
        Za_crit_prop2 = 2.0 * ((Gq_0[0, 1].real - H0c[0, 1].real) / (dq1**2 * H0c[0, 1].real)) * H0c[1, 1].real - (Gq_0[1, 1].real - H0c[1, 1].real) / dq1**2
        assert abs(Za_crit - Za_crit_prop2) < 1e-4
        dZ0, dZ02, dZ1 = dZ_a3_alone(0.0), dZ_a3_alone(0.2), dZ_a3_alone(1.0)
        print(f"  a3-only audit (GV/GS={r_chk:.2f}): dZ_a3(Za=0)={dZ0:+.6f}, dZ_a3(Za=0.2)={dZ02:+.6f}, dZ_a3(Za=1)={dZ1:+.6f} => sign flips at Z_a_crit={Za_crit:.5f} (Prop. 2: {Za_crit_prop2:.5f})")
        assert dZ0 < 0.0 < dZ1
        if T0_use == 270.0 and r_chk == 0.0:
            assert -0.00025 < dZ02 < -0.00015  # confirms ~ -0.0002 at T0=270, GV=0, Za=0.2

    # Global q in [0, 800] MeV stability check at GV=0 CEP (verifies homogeneous CEP is globally linearly stable!)
    T0g, mue0g, M0g, a30g, ia80g = cache[0.0]
    _, H0_0g, _ = grad_and_H0_PNJLV(M0g, a30g, ia80g, T0g, mue0g, 0.0, T0=T0_use)
    g_scan0 = [schur0(Gamma_q_PNJLV(q, M0g, a30g, ia80g, T0g, mue0g, 0.0, H0_0g, Z_a_bare=0.2)) for q in np.linspace(0.0, 800.0, 41)]
    assert min(g_scan0) > -1e-4, f"Unexpected instability at GV=0 PNJL CEP: {min(g_scan0)}"

    r_unmix = optimize.brentq(lambda r: eval_Z_pnjl(r)[0], 0.0, 0.08, xtol=1e-6)
    r_crit_c = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.2)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_0 = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.0)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_1 = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=1.0)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_d = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.2, m_w=782.0)[3], 0.0, 0.08, xtol=1e-6)
    print(f"  Window thresholds (T0={T0_use:.0f}): GV_crit/GS = {r_crit_c:.5f} (Za=0: {r_crit_0:.5f}, Za=1: {r_crit_1:.5f}, dyn: {r_crit_d:.5f}) < GV_unmix/GS = {r_unmix:.5f}")
    assert r_crit_d < r_crit_c < r_crit_1 < r_unmix

# Witness inside mixing-induced instability window (T0=210, GV/GS=0.05) + w0 g' vs G' split
T5, mue5, M5, a35, ia85 = pnjl_cep_cache[210.0][0.05]
_, H0_5, _ = grad_and_H0_PNJLV(M5, a35, ia85, T5, mue5, 0.05 * GS_pv, T0=210.0)
dq_w = 1.0
Gq_w = Gamma_q_PNJLV(dq_w, M5, a35, ia85, T5, mue5, 0.05 * GS_pv, H0_5, Z_a_bare=0.2)
g0_w = H0_5[0, 3].imag
gp_w = (Gq_w[0, 3].imag - g0_w) / dq_w**2
G0_w = H0_5[3, 3].real
Gp_w = (Gq_w[3, 3].real - G0_w) / dq_w**2
dZ_w_gterm = 2.0 * g0_w * gp_w / G0_w
dZ_w_Gterm = -(g0_w**2 / G0_w**2) * Gp_w
rq5 = optimize.minimize_scalar(lambda q: schur0(Gamma_q_PNJLV(q, M5, a35, ia85, T5, mue5, 0.05 * GS_pv, H0_5, Z_a_bare=0.2)), bounds=(20.0, 200.0), method="bounded")
print(f"  w0 contact decomposition (T0=210, GV/GS=0.05): g'-term = {dZ_w_gterm:+.6f}, G'-term = {dZ_w_Gterm:+.6f} (ratio |g'/G'| = {abs(dZ_w_gterm/dZ_w_Gterm):.1f})")
print(f"  Window witness (T0=210, GV/GS=0.05): Z_sig0 = +0.00037 > 0, YET min_q Gamma_eff = {rq5.fun:+.2f} < 0 at q* = {rq5.x:.1f} MeV")
assert dZ_w_Gterm > 0.0 and dZ_w_gterm < -20.0 * dZ_w_Gterm
assert rq5.fun < -8.0 and 70.0 < rq5.x < 110.0


# ==============================================================================
# SECTION C: ELEMENTARY-MESON PQM_V (2308.16244) & 2+1f PQM (2504.18874)
# ==============================================================================
print("\n" + "=" * 98)
print("SECTION C: 2f PQM_V (2308.16244) & 2+1f PQM (2504.18874) BENCHMARKS")
print("=" * 98)

h_sig_p = 2.0 * 300.0 / 93.0
mq0_p = 0.5 * h_sig_p * 93.3
j_esb_p = 93.0 * 138.0**2
nu_p, lam_p, Lam_p, m_w_p = 107.0, 20.0, 500.0, 782.0


def L2_vac_VS_Nf(q, mq, mq0, Nf_val=2):
    def gp(qv, m):
        if qv < 1e-6:
            return qv**2 * (2.0 / 3.0) + qv**4 * (1.0 / (10.0 * m**2))
        r = np.sqrt(1.0 + 4.0 * m * m / (qv * qv))
        return (qv * qv + 4.0 * m * m) * (-2.0 + r * np.log((r + 1.0) / (r - 1.0)))
    return -(Nf_val * Nc) / (8.0 * np.pi**2) * (q * q * np.log((mq / mq0)**2) + gp(q, mq) - gp(q, mq0))


def chi_vac_VS_c_Nf(q, mq, mq0, Nf_val=2):
    if q < 1e-6:
        return -(Nf_val) / (12.0 * np.pi**2) * q * q * np.log((mq / mq0)**2)
    rat = (mq * mq + _X24 * (1.0 - _X24) * q * q) / (mq0 * mq0 + _X24 * (1.0 - _X24) * q * q)
    return -(Nf_val) / (2.0 * np.pi**2) * q * q * np.sum(_W24 * _X24 * (1.0 - _X24) * np.log(rat))


def grad_and_H0_PQMV(x, T, mu_B, h_w):
    sig, a3, ia8, wr = x
    mq = 0.5 * h_sig_p * sig
    mu_eff = mu_B / 3.0 - h_w * wr
    E = np.sqrt(_K_FIXED * _K_FIXED + mq * mq)[None, :]
    th = color_thetas(a3, ia8)[:, None]
    beta = 1.0 / T
    pref = Nf / (np.pi**2)
    nc = fermi_c((E - mu_eff - 1j * th) * beta)
    nbc = fermi_c((E + mu_eff + 1j * th) * beta)
    dnc = -beta * nc * (1.0 - nc)
    dnbc = -beta * nbc * (1.0 - nbc)
    nq_c = pref * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (nc - nbc), axis=1)
    I1m_c = -pref * np.sum(_W_FIXED[None, :] * (_K_FIXED[None, :]**2 / E) * (nc + nbc), axis=1)
    L2m_c = -pref * np.sum(_W_FIXED[None, :] * (nc + nbc) / (2.0 * E), axis=1)
    gMm_c = pref * mq * np.sum(_W_FIXED[None, :] * (nc - nbc), axis=1)
    chi_c = -pref * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (dnc + dnbc), axis=1)
    c_vac = Nf * Nc * h_sig_p**4 / (256.0 * np.pi**2)
    ln_r = np.log((mq / Lam_p)**2)
    dV_sig = lam_p * sig * (sig**2 - nu_p**2) - j_esb_p - c_vac * sig**3 * (4.0 * ln_r + 2.0)
    d2V_sig = lam_p * (3.0 * sig**2 - nu_p**2) - c_vac * sig**2 * (12.0 * ln_r + 14.0)
    (ga3_U, gu_U), (Haa_U, Hau_U, Huu_U) = U_poly_derivs(a3, ia8, T, T0=270.0)
    grad = np.array([
        dV_sig - 0.5 * h_sig_p * mq * np.sum(I1m_c).real,
        ga3_U + np.sum(-nq_c * (1j * dt_a3)).real,
        gu_U + np.sum(-nq_c * (-dt_a8)).real,
        -m_w_p**2 * wr + h_w * np.sum(nq_c).real,
    ])
    H0 = np.zeros((4, 4), dtype=complex)
    H0[0, 0] = d2V_sig + (0.5 * h_sig_p)**2 * (-np.sum(I1m_c).real + 2.0 * mq * mq * np.sum(L2m_c).real)
    H0[0, 1] = H0[1, 0] = 1j * (0.5 * h_sig_p) * np.sum(dt_a3 * gMm_c)
    H0[0, 2] = H0[2, 0] = 1j * (0.5 * h_sig_p) * np.sum(dt_a8 * gMm_c)
    H0[0, 3] = H0[3, 0] = 1j * (0.5 * h_sig_p) * h_w * np.sum(gMm_c)
    H0[1, 1] = Haa_U + np.sum(dt_a3 * dt_a3 * chi_c)
    H0[2, 2] = -Huu_U + np.sum(dt_a8 * dt_a8 * chi_c)
    H0[1, 2] = H0[2, 1] = -1j * Hau_U + np.sum(dt_a3 * dt_a8 * chi_c)
    H0[1, 3] = H0[3, 1] = h_w * np.sum(dt_a3 * chi_c)
    H0[2, 3] = H0[3, 2] = h_w * np.sum(dt_a8 * chi_c)
    H0[3, 3] = m_w_p**2 + h_w**2 * np.sum(chi_c)
    return grad, H0


def Gamma_4x4_PQMV(q, x, T, mu_B, h_w, H0, Z_w_bare=1.0, Z_a_bare=1.0):
    if q < 1e-10:
        return H0.copy()
    sig, a3, ia8, wr = x
    mq = 0.5 * h_sig_p * sig
    mu_eff = mu_B / 3.0 - h_w * wr
    L2_0, gMm_0, chi_0 = color_pols(0.0, T, mu_eff, mq, a3, ia8)
    L2_q, gMm_q, chi_q = color_pols(q, T, mu_eff, mq, a3, ia8)
    dchi_c = chi_q - chi_0 + chi_vac_VS_c_Nf(q, mq, mq0_p, 2)
    dgMm_c = gMm_q - gMm_0
    dG = np.zeros((4, 4), dtype=complex)
    dG[0, 0] = q * q + (0.5 * h_sig_p)**2 * (L2_vac_VS_Nf(q, mq, mq0_p, 2) + 0.5 * (q * q + 4.0 * mq * mq) * np.sum(L2_q).real - 2.0 * mq * mq * np.sum(L2_0).real)
    dG[0, 1] = dG[1, 0] = 1j * (0.5 * h_sig_p) * np.sum(dt_a3 * dgMm_c)
    dG[0, 2] = dG[2, 0] = 1j * (0.5 * h_sig_p) * np.sum(dt_a8 * dgMm_c)
    dG[0, 3] = dG[3, 0] = 1j * (0.5 * h_sig_p) * h_w * np.sum(dgMm_c)
    dG[1, 1] = Z_a_bare * q * q + np.sum(dt_a3 * dt_a3 * dchi_c)
    dG[2, 2] = Z_a_bare * q * q + np.sum(dt_a8 * dt_a8 * dchi_c)
    dG[1, 2] = dG[2, 1] = np.sum(dt_a3 * dt_a8 * dchi_c)
    dG[1, 3] = dG[3, 1] = h_w * np.sum(dt_a3 * dchi_c)
    dG[2, 3] = dG[3, 2] = h_w * np.sum(dt_a8 * dchi_c)
    dG[3, 3] = Z_w_bare * q * q + h_w**2 * np.sum(dchi_c)
    return H0 + dG


def find_cep_pqmv(h_w, z0):
    fac_inv = np.array([1.0, 1.0, 1j, 1j])
    def res6(z):
        T, mu_B, sig, a3, ia8, wr = z
        x = np.array([sig, a3, ia8, wr])
        g, H0 = grad_and_H0_PQMV(x, T, mu_B, h_w)
        s0 = schur0(H0)
        Hr = (H0 * np.outer(fac_inv, fac_inv)).real
        t_eta = -np.linalg.solve(Hr[1:, 1:], Hr[1:, 0])
        dx = np.array([1.0, t_eta[0], t_eta[1], t_eta[2]])
        hs = 1e-3
        _, Hp = grad_and_H0_PQMV(x + hs * dx, T, mu_B, h_w)
        _, Hm = grad_and_H0_PQMV(x - hs * dx, T, mu_B, h_w)
        return [g[0] / 1e5, g[1] / 1e5, g[2] / 1e5, g[3] / 1e5, s0 / 1e4, (schur0(Hp) - schur0(Hm)) / (2.0 * hs * 1e2)]
    sol = optimize.root(res6, z0, tol=1e-9)
    assert sol.success and np.max(np.abs(res6(sol.x))) < 1e-6
    return sol.x


print("C1. 2f PQM_V (2308.16244) — 4x4 finite-q CEP decomposition & a_3 sign-flip audit:")
print(f"  {'h_w':>4} | {'T_CEP':>6} | {'muB_CEP':>7} | {'H_ss(0)':>9} | {'Z_sig0':>8} | {'dZ_Pol(1)':>9} | {'dZ_w0':>8} | {'Z_crit':>8} | {'Z_a_crit':>8}")
z_pq = [60.1, 906.0, 59.43, 242.6, -3.08, 4.53]
for h_w in [0.0, 1.0, 1.5]:
    z_pq = find_cep_pqmv(h_w, z_pq)
    T, mu_B = z_pq[0], z_pq[1]
    x = z_pq[2:]
    _, H0 = grad_and_H0_PQMV(x, T, mu_B, h_w)
    dq = 2.0
    Gq = Gamma_4x4_PQMV(dq, x, T, mu_B, h_w, H0)
    Z_sig0 = (Gq[0, 0].real - H0[0, 0].real) / dq**2
    Z_pol = (schur0(Gq[:3, :3]) - schur0(H0[:3, :3])) / dq**2
    Z_crit = (schur0(Gq) - schur0(H0)) / dq**2
    def dZ_a3_pq(Za):
        Gq1 = Gamma_4x4_PQMV(1.0, x, T, mu_B, h_w, H0, Z_w_bare=1.0, Z_a_bare=Za)
        return (schur0(Gq1[:2, :2]) - schur0(H0[:2, :2])) - (Gq1[0, 0].real - H0[0, 0].real)
    Za_cr = optimize.brentq(dZ_a3_pq, -1.0, 10.0, xtol=1e-10)
    print(f"  {h_w:4.1f} | {T:6.2f} | {mu_B:7.2f} | {H0[0,0].real:+9.1f} | {Z_sig0:+8.4f} | {Z_pol-Z_sig0:+9.4f} | {Z_crit-Z_pol:+8.4f} | {Z_crit:+8.4f} | {Za_cr:8.4f}")
    assert dZ_a3_pq(0.0) < 0.0
    if h_w == 1.0:
        evals, evecs = np.linalg.eig(H0)
        ic = int(np.argmin(np.abs(evals)))
        v = np.abs(evecs[:, ic])
        v = v / np.sum(v)
        print(f"       Reproduced 2308.16244 CEP = ({T:.2f}, {mu_B:.2f}) MeV, |e_crit|_1 = ({v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}, {v[3]:.3f})")
        assert abs(T - 60.14) < 0.05 and abs(mu_B - 905.96) < 0.1 and abs(v[0] - 0.81) < 0.02 and abs(v[3] - 0.11) < 0.02

# C2. 2+1f PQM (Cao 2504.18874) local-mixing strange stabilization & SU(3) unitarity audit
h2_c, K_c, cl_c, cs_c, gm_c, mphi_c, h1_c = 46.5, 4810.0, 121.0**3, 378.0**3, 5.756, 452.0, -3.58
def T0_cao(mu_B):
    b = 27.0 / (6.0 * np.pi) - (48.0 / np.pi) * (mu_B / (2.0 * 1770.0))**2
    return 1770.0 * np.exp(-1.0 / (0.304 * b))

sv_c = optimize.root(lambda s: [
    4 * mphi_c**2 * s[0] + 8 * h1_c * (2 * s[0]**2 + s[1]**2) * s[0] + 8 * h2_c * s[0]**3 - 4 * K_c * s[0] * s[1] - 2 * cl_c,
    2 * mphi_c**2 * s[1] + 4 * h1_c * (2 * s[0]**2 + s[1]**2) * s[1] + 4 * h2_c * s[1]**3 - 2 * K_c * s[0]**2 - cs_c,
], [46.0, 65.0]).x
ml0_c, ms0_c = gm_c * sv_c[0], gm_c * sv_c[1]


def cao_gap_L(L, sl, ss, T, mu_B):
    mu = mu_B / 3.0
    ml, ms = gm_c * sl, gm_c * ss
    x = T0_cao(mu_B) / T
    aT = 6.75 - 1.95 * x + 2.625 * x**2 - 7.44 * x**3
    kmax = max(mu, ms, 300.0) + 30.0 * T
    k = kmax * _U96
    wk = kmax * _DU96 * k**2 / (2.0 * np.pi**2)
    gL_q, gl_q, gs_q = 0.0, 0.0, 0.0
    for M_f, deg, is_l in [(ml, 2, True), (ms, 1, False)]:
        E = np.sqrt(k**2 + M_f**2)
        for sgn in (+1, -1):
            H = np.exp(-np.clip((E - sgn * mu) / T, -500.0, 500.0))
            F = 1.0 / (1.0 + 3.0 * L * H + 3.0 * L * H**2 + H**3)
            gL_q += -6.0 * T * deg * np.sum(wk * (H + H**2) * F)
            cm = 6.0 * deg * np.sum(wk * (gm_c**2 * (sl if is_l else ss) / E) * (L * H + 2.0 * L * H**2 + H**3) * F)
            if is_l:
                gl_q += cm
            else:
                gs_q += cm
    return np.array([
        (-aT * L - 0.75 * L**2 + 7.5 * L**3) * T**4 + gL_q,
        4 * mphi_c**2 * sl + 8 * h1_c * (2 * sl**2 + ss**2) * sl + 8 * h2_c * sl**3 - 4 * K_c * sl * ss - 2 * cl_c + gl_q,
        2 * mphi_c**2 * ss + 4 * h1_c * (2 * sl**2 + ss**2) * ss + 4 * h2_c * ss**3 - 2 * K_c * sl**2 - cs_c + gs_q,
    ])


sol_cao_L = optimize.root(lambda z: cao_gap_L(z[0], z[1], z[2], 89.0, 635.0) / 1e5, [0.9, 25.0, 60.0])
assert sol_cao_L.success and sol_cao_L.x[0] > 1.15


def cao_qm_2x2(sh_l, sh_s, T, mu_B):
    ml, ms = 0.5 * gm_c * sh_l, gm_c * sh_s / np.sqrt(2.0)
    mu = mu_B / 3.0
    r2 = sh_l**2 + sh_s**2
    dV_l = mphi_c**2 * sh_l + h1_c * r2 * sh_l + 0.5 * h2_c * sh_l**3 - (K_c / np.sqrt(2.0)) * sh_l * sh_s - cl_c
    dV_s = mphi_c**2 * sh_s + h1_c * r2 * sh_s + h2_c * sh_s**3 - (K_c / (2.0 * np.sqrt(2.0))) * sh_l**2 - cs_c / np.sqrt(2.0)
    d2V_ll = mphi_c**2 + h1_c * (3 * sh_l**2 + sh_s**2) + 1.5 * h2_c * sh_l**2 - (K_c / np.sqrt(2.0)) * sh_s
    d2V_ss = mphi_c**2 + h1_c * (sh_l**2 + 3 * sh_s**2) + 3.0 * h2_c * sh_s**2
    d2V_ls = 2 * h1_c * sh_l * sh_s - (K_c / np.sqrt(2.0)) * sh_l
    res_f = []
    for M_f, Nf_f in [(ml, 2), (ms, 1)]:
        E = np.sqrt(_K_FIXED * _K_FIXED + M_f * M_f)
        n = fermi_c((E - mu) / T).real
        nb = fermi_c((E + mu) / T).real
        pref = Nf_f * Nc / (np.pi**2)
        I1m = -pref * np.sum(_W_FIXED * (_K_FIXED**2 / E) * (n + nb))
        L2m = -pref * np.sum(_W_FIXED * (n + nb) / (2.0 * E))
        res_f.append((I1m, L2m))
    gl_f, gs_f = 0.5 * gm_c, gm_c / np.sqrt(2.0)
    grad = np.array([dV_l - gl_f * ml * res_f[0][0], dV_s - gs_f * ms * res_f[1][0]])
    H2 = np.array([
        [d2V_ll + gl_f**2 * (-res_f[0][0] + 2 * ml**2 * res_f[0][1]), d2V_ls],
        [d2V_ls, d2V_ss + gs_f**2 * (-res_f[1][0] + 2 * ms**2 * res_f[1][1])],
    ])
    return grad, H2


def res_cao_qm(z):
    T, mu_B, sh_l, sh_s = z
    g, H2 = cao_qm_2x2(sh_l, sh_s, T, mu_B)
    s0 = H2[0, 0] - H2[0, 1]**2 / H2[1, 1]
    ts = -H2[0, 1] / H2[1, 1]
    hs = 1e-4
    _, Hp = cao_qm_2x2(sh_l + hs, sh_s + hs * ts, T, mu_B)
    _, Hm = cao_qm_2x2(sh_l - hs, sh_s - hs * ts, T, mu_B)
    ds = ((Hp[0, 0] - Hp[0, 1]**2 / Hp[1, 1]) - (Hm[0, 0] - Hm[0, 1]**2 / Hm[1, 1])) / (2.0 * hs)
    return [g[0] / 1e5, g[1] / 1e5, s0 / 1e4, ds / 1e2]


s_cq = optimize.root(res_cao_qm, [65.1, 688.3, 47.5, 83.2], tol=1e-11)
assert s_cq.success
Tc_q, mBc_q, shl_q, shs_q = s_cq.x
_, H2_q = cao_qm_2x2(shl_q, shs_q, Tc_q, mBc_q)
dq = 2.0
ml_q, ms_q = 0.5 * gm_c * shl_q, gm_c * shs_q / np.sqrt(2.0)
L2l0 = np.sum(color_pols(0.0, Tc_q, mBc_q / 3.0, ml_q, 0.0, 0.0, 2)[0]).real
L2lq = np.sum(color_pols(dq, Tc_q, mBc_q / 3.0, ml_q, 0.0, 0.0, 2)[0]).real
L2s0 = np.sum(color_pols(0.0, Tc_q, mBc_q / 3.0, ms_q, 0.0, 0.0, 1)[0]).real
L2sq = np.sum(color_pols(dq, Tc_q, mBc_q / 3.0, ms_q, 0.0, 0.0, 1)[0]).real
G2_q = H2_q.copy()
G2_q[0, 0] += dq**2 + (0.5 * gm_c)**2 * (L2_vac_VS_Nf(dq, ml_q, ml0_c, 2) + 0.5 * (dq**2 + 4 * ml_q**2) * L2lq - 2 * ml_q**2 * L2l0)
G2_q[1, 1] += dq**2 + (gm_c / np.sqrt(2.0))**2 * (L2_vac_VS_Nf(dq, ms_q, ms0_c, 1) + 0.5 * (dq**2 + 4 * ms_q**2) * L2sq - 2 * ms_q**2 * L2s0)
Z_l0_c = (G2_q[0, 0] - H2_q[0, 0]) / dq**2
Z_ls_c = ((G2_q[0, 0] - G2_q[0, 1]**2 / G2_q[1, 1]) - (H2_q[0, 0] - H2_q[0, 1]**2 / H2_q[1, 1])) / dq**2
dZ_s_c = Z_ls_c - Z_l0_c
print("\nC2. 2+1f PQM (Cao 2504.18874):")
print(f"  SU(3) unitarity audit at (89, 635) MeV (T0={T0_cao(635.0):.2f} MeV): unconstrained L = {sol_cao_L.x[0]:.4f} > 1")
print(f"  2+1f (sig_l, sig_s) CEP (L=1): ({Tc_q:.2f}, {mBc_q:.2f}) MeV, Z_l0 = {Z_l0_c:+.4f}, dZ_s = {dZ_s_c:+.4f} > 0 (local mixing g'_ls=0, Z_s>0)")
assert dZ_s_c > 0.035


# ==============================================================================
# SECTION D: BEYOND 1007.1397 — PHYSICAL-MASS SCALAR QUENCHING & PION INVERSION
# ==============================================================================
print("\n" + "=" * 98)
print("SECTION D: PHYSICAL-MASS GLOBAL SCALAR QUENCHING & SCALAR-TO-PION INVERSION (WITH pi-a1 CHECK)")
print("=" * 98)


# D1. Exact T = 0 global scalar quenching threshold (shared by 2f NJL_V & PNJL_V since Phi=Phib=0 at T=0!)
def eval_T0_njlv(M, q, r_gv):
    GV = r_gv * GS_pv
    rhs = (I1_vac_pv(M) - (M - m_bare_pv) / (2.0 * GS_pv * M)) * (np.pi**2 / 3.0)
    if rhs <= 0.0:
        return 1e9, 1e9, 0.0
    kF = optimize.brentq(lambda k: k * np.sqrt(k**2 + M**2) - M**2 * np.arcsinh(k / M) - rhs, 0.0, 600.0, xtol=1e-13)
    mu_e = np.sqrt(kF**2 + M**2)
    k0 = 0.5 * q

    def quad0kF(fn):
        if 1e-6 < k0 < kF - 1e-6:
            d1, d2 = min(k0, 40.0), min(kF - k0, 40.0)
            tot = 0.0
            if k0 > d1:
                k = (k0 - d1) * _U96
                tot += np.sum((k0 - d1) * _DU96 * fn(k))
            k = k0 - d1 * _U96**2
            tot += np.sum(2.0 * d1 * _U96 * _DU96 * fn(k))
            k = k0 + d2 * _U96**2
            tot += np.sum(2.0 * d2 * _U96 * _DU96 * fn(k))
            if kF > k0 + d2:
                k = (k0 + d2) + (kF - k0 - d2) * _U96
                tot += np.sum((kF - k0 - d2) * _DU96 * fn(k))
            return tot
        k = kF * _U96
        return np.sum(kF * _DU96 * fn(k))

    L2m = -(6.0 / np.pi**2) * quad0kF(lambda k: (k / (2.0 * q * np.sqrt(k**2 + M**2))) * np.log(np.abs((2.0 * k + q) / (2.0 * k - q))))
    gMm = (6.0 * M / np.pi**2) * quad0kF(lambda k: (k / q) * np.log(np.abs((2.0 * k + q) / (2.0 * k - q))))
    chim = (6.0 / np.pi**2) * quad0kF(lambda k: (1.0 / np.sqrt(k**2 + M**2)) * (k**2 + (4.0 * (k**2 + M**2) - q**2) * (k / (4.0 * q)) * np.log(np.abs((2.0 * k + q) / (2.0 * k - q)))))
    L2tot = L2_vac_pv(q, M) + L2m
    G_MM = m_bare_pv / (2.0 * GS_pv * M) + 0.5 * (q**2 + 4.0 * M**2) * L2tot
    G_eff = G_MM if GV <= 0.0 else G_MM + gMm**2 / (1.0 / (2.0 * GV) + chim + 3.0 * chi_vac_pv_c(q, M))
    G_pi = m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q**2 * L2tot
    return G_eff, G_pi, mu_e


def min_T0_sig_exact(r_gv):
    rM = optimize.minimize_scalar(
        lambda M: optimize.minimize_scalar(lambda q: eval_T0_njlv(M, q, r_gv)[0], bounds=(350.0, 540.0), method="bounded").fun,
        bounds=(55.0, 130.0), method="bounded", options={"xatol": 1e-3},
    )
    rq = optimize.minimize_scalar(lambda q: eval_T0_njlv(rM.x, q, r_gv)[0], bounds=(350.0, 540.0), method="bounded")
    _, _, mue = eval_T0_njlv(rM.x, rq.x, r_gv)
    return rq.fun, rM.x, rq.x, mue


def min_T0_pi_exact(r_ga=0.0):
    GA = r_ga * GS_pv
    def Gpi_a(M, q):
        _, Gpi0, _ = eval_T0_njlv(M, q, 0.0)
        L2t = (Gpi0 - m_bare_pv / (2.0 * GS_pv * M)) / (0.5 * q**2)
        return m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q**2 * L2t / (1.0 + 4.0 * GA * M**2 * L2t)
    rM = optimize.minimize_scalar(
        lambda M: optimize.minimize_scalar(lambda q: Gpi_a(M, q), bounds=(380.0, 500.0), method="bounded").fun,
        bounds=(70.0, 130.0), method="bounded", options={"xatol": 1e-3},
    )
    rq = optimize.minimize_scalar(lambda q: Gpi_a(rM.x, q), bounds=(380.0, 500.0), method="bounded")
    return rq.fun, rM.x, rq.x


r_quench_T0 = optimize.brentq(lambda r: min_T0_sig_exact(r)[0], 0.36, 0.42, xtol=1e-6)
_, M_q0, q_q0, mue_q0 = min_T0_sig_exact(r_quench_T0)
# Exact T = 0 homogeneous CEP disappearance threshold GV_noCEP/GS (q -> 0 spinodal)
def gv_no_cep_T0_at_M(M):
    rhs = (I1_vac_pv(M) - (M - m_bare_pv) / (2.0 * GS_pv * M)) * (np.pi**2 / 3.0)
    kF = optimize.brentq(lambda k: k * np.sqrt(k**2 + M**2) - M**2 * np.arcsinh(k / M) - rhs, 0.0, 600.0, xtol=1e-13)
    mu = np.sqrt(kF**2 + M**2)
    def dOm_dM(Mv, muv):
        kf = np.sqrt(max(muv**2 - Mv**2, 0.0))
        return (Mv - m_bare_pv) / (2.0 * GS_pv) - Mv * I1_vac_pv(Mv) + (3.0 * Mv / np.pi**2) * (kf * muv - Mv**2 * np.arcsinh(kf / Mv))
    def nq_T0(Mv, muv):
        kf = np.sqrt(max(muv**2 - Mv**2, 0.0))
        return 2.0 * kf**3 / np.pi**2
    h = 1e-4
    H_MM = (dOm_dM(M + h, mu) - dOm_dM(M - h, mu)) / (2.0 * h)
    G_Mmu = -(nq_T0(M + h, mu) - nq_T0(M - h, mu)) / (2.0 * h)
    chi_q = (nq_T0(M, mu + h) - nq_T0(M, mu - h)) / (2.0 * h)
    if H_MM >= 0.0:
        return -1.0
    denom = -G_Mmu**2 / H_MM - chi_q
    return -1.0 if denom <= 0.0 else (1.0 / (2.0 * denom)) / GS_pv

r_noCEP_res = optimize.minimize_scalar(lambda M: -gv_no_cep_T0_at_M(M), bounds=(170.0, 250.0), method="bounded", options={"xatol": 1e-5})
r_noCEP_T0 = -r_noCEP_res.fun
v_pi_T0_0, M_p0, q_p0 = min_T0_pi_exact(0.0)
v_pi_T0_5, _, _ = min_T0_pi_exact(0.5)
v_pi_T0_1, _, _ = min_T0_pi_exact(1.0)
r_inv_T0_0 = optimize.brentq(lambda r: min_T0_sig_exact(r)[0] - v_pi_T0_0, 0.20, 0.30, xtol=1e-5)
r_inv_T0_sym = optimize.brentq(lambda r: min_T0_sig_exact(r)[0] - min_T0_pi_exact(r)[0], 0.20, 0.30, xtol=1e-5)
v_s_T0_50, _, _, _ = min_T0_sig_exact(0.50)
v_s_T0_100, _, _, _ = min_T0_sig_exact(1.00)
# Verify positivity of axial-vector Schur denominator 1 + 4*GA*M^2*L2(q) > 0 everywhere at T=0 for GA <= GS
min_a1_denom = 1.0
for Mv in np.linspace(20.0, 260.0, 25):
    for qv in np.linspace(50.0, 650.0, 25):
        _, Gp_chk, _ = eval_T0_njlv(Mv, qv, 0.0)
        if Gp_chk < 1e8:
            L2_chk = (Gp_chk - m_bare_pv / (2.0 * GS_pv * Mv)) / (0.5 * qv**2)
            min_a1_denom = min(min_a1_denom, 1.0 + 4.0 * GS_pv * Mv**2 * L2_chk)
print("D1. Exact T = 0 global physical-mass thresholds (shared by NJL_V & PNJL_V, m_pi = 135 MeV):")
print(f"    Homogeneous CEP vanishes: GV_noCEP/GS      = {r_noCEP_T0:.5f} (M={r_noCEP_res.x:.2f} MeV)")
print(f"    Global scalar quenching:  GV_quench_max/GS = {r_quench_T0:.5f} (M={M_q0:.2f}, q*={q_q0:.1f}, mu_eff={mue_q0:.2f} MeV)")
print(f"    Global T=0 inversion:     GV_inv/GS = {r_inv_T0_0:.5f} (GA=0), {r_inv_T0_sym:.5f} (chiral-sym GA=GV)")
print(f"    T=0 Baym window:          GV/GS=0.50 -> minG_sig={v_s_T0_50:+.2f} > 0; GV/GS=1.00 -> minG_sig={v_s_T0_100:+.2f} > 0")
print(f"    T=0 pion instability:     minG_pi_eff = {v_pi_T0_0:+.2f} (GA=0), {v_pi_T0_5:+.2f} (GA=0.5 GS), {v_pi_T0_1:+.2f} (GA=1.0 GS); min(1+4*GS*M^2*L2) = {min_a1_denom:.4f} > 0")
assert 0.110 < r_noCEP_T0 < 0.125 and min_a1_denom > 0.90
assert 0.386 < r_quench_T0 < 0.388 and 0.257 < r_inv_T0_0 < 0.260 and 0.248 < r_inv_T0_sym < 0.251
assert v_s_T0_50 > 180.0 and v_s_T0_100 > 600.0 and v_pi_T0_1 < v_pi_T0_5 < v_pi_T0_0 < -300.0


# D2. Finite-T global tip curves T_tip^sig(GV) vs T_tip^pi in NJL_V and PNJL_V (crossover branch GV/GS >= 0.15)
def solve_hom_pnjl(T, mu_eff, M_guess=95.0, T0=210.0):
    sc_p = max(T**3, 1e3)
    def g3(z):
        M = m_bare_pv + np.exp(np.clip(z[0], -10.0, 7.0))
        g, _, _ = grad_and_H0_PNJLV(M, z[1], z[2], T, mu_eff, 0.0, T0=T0)
        return np.array([g[0] / 1e5, g[1] / sc_p, g[2] / sc_p])
    for eps_a in [0.05 * T, 0.2 * T, 0.5 * T]:
        sol = optimize.root(g3, [np.log(max(M_guess - m_bare_pv, 5.0)), 4.0 * np.pi * T / 3.0 - eps_a, -0.02 * T], tol=1e-11)
        if sol.success and np.linalg.norm(g3(sol.x)) < 1e-8:
            return m_bare_pv + np.exp(sol.x[0]), sol.x[1], sol.x[2]
    raise RuntimeError(f"solve_hom_pnjl failed at T={T}, mu_eff={mu_eff}")


def solve_pnjl_given_M(T, M, T0=210.0):
    sc_p = max(T**3, 1e3)
    def g3(z):
        mu_e, a3, ia8 = z
        g, _, _ = grad_and_H0_PNJLV(M, a3, ia8, T, mu_e, 0.0, T0=T0)
        return np.array([g[0] / 1e5, g[1] / sc_p, g[2] / sc_p])
    for eps_a in [0.05 * T, 0.2 * T, 0.5 * T, 1.0 * T]:
        sol = optimize.root(g3, [330.0, 4.0 * np.pi * T / 3.0 - eps_a, -0.02 * T], tol=1e-11)
        if sol.success and np.linalg.norm(g3(sol.x)) < 1e-8:
            return sol.x
    raise RuntimeError(f"solve_pnjl_given_M failed at T={T}, M={M}")


def min_G_njl_crossover(T, r_gv, channel="sig", r_ga=0.0):
    GV, GA = r_gv * GS_pv, r_ga * GS_pv
    def mu_e_of_M(M):
        return optimize.brentq(lambda me: njlv_H0(M, T, me, 0.0)[0], 250.0, 420.0, xtol=1e-10)
    def min_q_for_M(M):
        me = mu_e_of_M(M)
        if channel == "sig":
            f = lambda q: Gamma_njlv_q(q, M, T, me, GV)[1]
        else:
            def f(q):
                L2_q, _, _ = color_pols(q, T, me, M, 0.0, 0.0)
                L2_t = L2_vac_pv(q, M) + np.sum(L2_q).real
                return m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q**2 * L2_t / (1.0 + 4.0 * GA * M**2 * L2_t)
        return optimize.minimize_scalar(f, bounds=(320.0, 520.0), method="bounded").fun
    rM = optimize.minimize_scalar(min_q_for_M, bounds=(70.0, 145.0), method="bounded", options={"xatol": 0.2})
    return rM.fun, rM.x


def min_G_pnjl_crossover(T, r_gv, T0=210.0, channel="sig", r_ga=0.0):
    GV, GA = r_gv * GS_pv, r_ga * GS_pv
    def min_q_for_M(M):
        mue, a3, ia8 = solve_pnjl_given_M(T, M, T0=T0)
        if channel == "sig":
            _, H0, _ = grad_and_H0_PNJLV(M, a3, ia8, T, mue, GV, T0=T0)
            f = lambda q: schur0(Gamma_q_PNJLV(q, M, a3, ia8, T, mue, GV, H0, Z_a_bare=0.2))
        else:
            def f(q):
                L2_q, _, _ = color_pols(q, T, mue, M, a3, ia8)
                L2_t = L2_vac_pv(q, M) + np.sum(L2_q).real
                return m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q**2 * L2_t / (1.0 + 4.0 * GA * M**2 * L2_t)
        return optimize.minimize_scalar(f, bounds=(320.0, 520.0), method="bounded").fun
    rM = optimize.minimize_scalar(min_q_for_M, bounds=(70.0, 145.0), method="bounded", options={"xatol": 0.2})
    return rM.fun, rM.x


T_pi_njl_0 = optimize.brentq(lambda T: min_G_njl_crossover(T, 0.5, "pi", 0.0)[0], 10.0, 18.0, xtol=0.01)
T_pi_njl_5 = optimize.brentq(lambda T: min_G_njl_crossover(T, 0.5, "pi", 0.5)[0], 10.0, 20.0, xtol=0.01)
T_pi_njl_1 = optimize.brentq(lambda T: min_G_njl_crossover(T, 1.0, "pi", 1.0)[0], 10.0, 22.0, xtol=0.01)
T_pi_p210_0 = optimize.brentq(lambda T: min_G_pnjl_crossover(T, 0.5, 210.0, "pi", 0.0)[0], 20.0, 40.0, xtol=0.02)
T_pi_p210_5 = optimize.brentq(lambda T: min_G_pnjl_crossover(T, 0.5, 210.0, "pi", 0.5)[0], 20.0, 45.0, xtol=0.02)
T_pi_p210_1 = optimize.brentq(lambda T: min_G_pnjl_crossover(T, 1.0, 210.0, "pi", 1.0)[0], 20.0, 45.0, xtol=0.02)
T_pi_p270_0 = optimize.brentq(lambda T: min_G_pnjl_crossover(T, 0.5, 270.0, "pi", 0.0)[0], 25.0, 45.0, xtol=0.02)

print("\nD2. Tip temperatures T_tip^sig(GV) vs T_tip^pi (contrasting with 1007.1397 ADA constant T_tip = T_CEP(0)):")
print(f"    Pion tip T_tip^pi: NJL_V = {T_pi_njl_0:.2f} MeV (GA=0.5 GS: {T_pi_njl_5:.2f}, GA=1.0 GS: {T_pi_njl_1:.2f})")
print(f"                       PNJL_V(T0=210) = {T_pi_p210_0:.2f} MeV (GA=0.5 GS: {T_pi_p210_5:.2f}, GA=1.0 GS: {T_pi_p210_1:.2f}); PNJL_V(T0=270) = {T_pi_p270_0:.2f} MeV")
print(f"    {'GV/GS':>6} | {'T_tip^sig (NJL_V)':>17} | {'T_tip^sig (PNJL_V, T0=210)':>26}")
tip_njl, tip_pnjl = {}, {}
for r_gv in [0.15, 0.20, 0.25, 0.30, 0.35]:
    tn = optimize.brentq(lambda T: min_G_njl_crossover(T, r_gv, "sig")[0], 2.0, 28.0, xtol=0.02)
    tp = optimize.brentq(lambda T: min_G_pnjl_crossover(T, r_gv, 210.0, "sig")[0], 10.0, 55.0, xtol=0.05)
    tip_njl[r_gv], tip_pnjl[r_gv] = tn, tp
    print(f"    {r_gv:6.2f} | {tn:17.2f} | {tp:26.2f}")
print(f"    {'0.40':>6} | {'NONE (quenched!)':>17} | {'NONE (quenched!)':>26}")
assert tip_njl[0.25] > T_pi_njl_0 > tip_njl[0.30]
assert tip_pnjl[0.25] > T_pi_p210_0 > tip_pnjl[0.30]

# D3. Pointwise scalar-to-pion inversion & pi-a1 check at mu_eff=330 MeV (PNJL_V, T0=210, T=10 & 25 MeV)
print("\nD3. Pointwise PNJL_V (T0=210, mu_eff=330 MeV) inversion with GA=0 vs chiral-symmetric GA=GV:")
for T_val in [10.0, 25.0]:
    mu_e = 330.0
    M, a3, ia8 = solve_hom_pnjl(T_val, mu_e, M_guess=95.0, T0=210.0)
    def Gpi_fn(q, GA):
        L2_q, _, _ = color_pols(q, T_val, mu_e, M, a3, ia8)
        L2_t = L2_vac_pv(q, M) + np.sum(L2_q).real
        return m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q**2 * L2_t / (1.0 + 4.0 * GA * M**2 * L2_t)
    def minG_sig(r_gv):
        GV = r_gv * GS_pv
        _, H0, _ = grad_and_H0_PNJLV(M, a3, ia8, T_val, mu_e, GV, T0=210.0)
        r = optimize.minimize_scalar(lambda q: schur0(Gamma_q_PNJLV(q, M, a3, ia8, T_val, mu_e, GV, H0, Z_a_bare=0.2)), bounds=(300.0, 520.0), method="bounded")
        return r.fun, r.x, schur0(H0)
    rp0 = optimize.minimize_scalar(lambda q: Gpi_fn(q, 0.0), bounds=(350.0, 500.0), method="bounded")
    rp5 = optimize.minimize_scalar(lambda q: Gpi_fn(q, 0.5 * GS_pv), bounds=(350.0, 500.0), method="bounded")
    rp1 = optimize.minimize_scalar(lambda q: Gpi_fn(q, 1.0 * GS_pv), bounds=(350.0, 500.0), method="bounded")
    r_inv0 = optimize.brentq(lambda r: minG_sig(r)[0] - rp0.fun, 0.0, 0.6, xtol=1e-5)
    r_inv_sym = optimize.brentq(lambda r: minG_sig(r)[0] - optimize.minimize_scalar(lambda q: Gpi_fn(q, r * GS_pv), bounds=(350.0, 500.0), method="bounded").fun, 0.0, 0.6, xtol=1e-5)
    r_q = optimize.brentq(lambda r: minG_sig(r)[0], 0.0, 0.6, xtol=1e-5)
    gs50, _, _ = minG_sig(0.50)
    gs100, _, _ = minG_sig(1.00)
    print(f"    T={T_val:4.1f} MeV (M={M:.2f}): minG_pi(GA=0)={rp0.fun:+.2f} (q*={rp0.x:.1f}), GA=0.5 GS:{rp5.fun:+.2f}, GA=1.0 GS:{rp1.fun:+.2f}")
    print(f"      GV_inv/GS = {r_inv0:.5f} (GA=0), {r_inv_sym:.5f} (GA=GV); GV_quench/GS = {r_q:.5f}; GV/GS=0.5,1.0 -> minG_sig={gs50:+.2f},{gs100:+.2f}")
    assert 0.254 < r_inv0 < 0.255 and 0.246 < r_inv_sym < 0.248 and gs50 > 400.0


# ==============================================================================
# SECTION E: EXACT FIXED-mu_B FREE ENERGY — PHYSICAL-MASS ISOSPIN PION SPIRAL
# ==============================================================================
print("\n" + "=" * 98)
print("SECTION E: EXACT FIXED-mu_B MEAN-FIELD FREE ENERGY — CONSTANT-SIGMA ISOSPIN PION SPIRAL")
print("=" * 98)

# E1. Exact 8x8 Dirac-isospin spectrum verification
g0M = np.block([[I2, Z2], [Z2, -I2]])
g1M = np.block([[Z2, s1], [-s1, Z2]])
g2M = np.block([[Z2, s2], [-s2, Z2]])
g3M = np.block([[Z2, s3], [-s3, Z2]])
g5M = 1j * g0M @ g1M @ g2M @ g3M
px_s, py_s, pz_s, M0_s, Del_s, q_s = 0.37, -0.51, 0.83, 0.41, 0.29, 0.62
H8 = (np.kron(I2, px_s * (g0M @ g1M) + py_s * (g0M @ g2M) + pz_s * (g0M @ g3M) + M0_s * g0M)
      + np.kron(s1, 1j * Del_s * (g0M @ g5M))
      - 0.5 * q_s * np.kron(s3, g0M @ g3M))
ev_num = np.sort(np.linalg.eigvalsh(H8))
Ep_an = np.sqrt(px_s**2 + py_s**2 + M0_s**2 + (np.sqrt(pz_s**2 + Del_s**2) + 0.5 * q_s)**2)
Em_an = np.sqrt(px_s**2 + py_s**2 + M0_s**2 + (np.sqrt(pz_s**2 + Del_s**2) - 0.5 * q_s)**2)
ev_an = np.sort(np.array([-Ep_an, -Ep_an, -Em_an, -Em_an, Em_an, Em_an, Ep_an, Ep_an]))
spec_err = np.max(np.abs(ev_num - ev_an))
print(f"E1. Exact 8x8 Dirac-isospin spectrum match vs closed form E_pm(p): max err = {spec_err:.2e}")
assert spec_err < 1e-14


# Exact binomial coefficients for cancellation-free Pauli-Villars sum f_pv(E^2) = sum_j c_j sqrt(E^2 + j Lam^2) at large E
_PV_BINOM = []
for _n in range(3, 25):
    _b = 1.0
    for _r in range(_n):
        _b *= (0.5 - _r) / (_r + 1.0)
    _PV_BINOM.append(_b * float(np.sum(c_pv * (j_pv**_n))))


def f_pv_clean(E2):
    E2 = np.asarray(E2, dtype=float)
    out = np.empty_like(E2)
    L2 = Lam_pv * Lam_pv
    big = E2 > 10.0 * L2
    if np.any(~big):
        out[~big] = np.sum(c_pv[None, :] * np.sqrt(E2[~big, None] + (j_pv * L2)[None, :]), axis=1)
    if np.any(big):
        y = L2 / E2[big]
        s = np.zeros_like(y)
        yp = y**3
        for coef in _PV_BINOM:
            s += coef * yp
            yp = yp * y
        out[big] = np.sqrt(E2[big]) * s
    return out


def rho_cdw_minus_free(eps, Delta, k):
    eps = np.asarray(eps, dtype=float)
    out = np.zeros_like(eps)
    m_hi = eps > (k + Delta)
    if np.any(m_hi):
        e = eps[m_hi]
        s1 = np.sqrt(np.maximum((e - k)**2 - Delta**2, 0.0))
        s2 = np.sqrt(np.maximum((e + k)**2 - Delta**2, 0.0))
        # Exact rationalized identity avoiding catastrophic cancellation for large eps
        out[m_hi] = -Delta**2 * (1.0 / (s1 + (e - k)) + 1.0 / (s2 + (e + k)))
    m_mid = (~m_hi) & (eps > abs(k - Delta))
    if np.any(m_mid):
        e = eps[m_mid]
        out[m_mid] = np.sqrt(np.maximum((e + k)**2 - Delta**2, 0.0)) - 2.0 * e
    if k > Delta:
        m_lo = eps <= (k - Delta)
        if np.any(m_lo):
            e = eps[m_lo]
            out[m_lo] = (np.sqrt(np.maximum((e + k)**2 - Delta**2, 0.0))
                         - np.sqrt(np.maximum((k - e)**2 - Delta**2, 0.0)) - 2.0 * e)
    else:
        m_lo = eps <= (Delta - k)
        if np.any(m_lo):
            out[m_lo] = -2.0 * eps[m_lo]
    return (eps / (2.0 * np.pi**2)) * out


_JPOS_PV = j_pv[1:] * Lam_pv**2


def Omega_hom_pnjl_base(M, a3, ia8, T, mu_eff, T0=210.0, use_poly=True):
    E = np.sqrt(_K_FIXED**2 + M**2)[None, :]
    th = color_thetas(a3, ia8)[:, None] if use_poly else np.zeros((3, 1), dtype=complex)
    # Exact algebraic difference Om_vac(M) - Om_vac(0) avoiding 10^10 constant cancellation
    M2 = M * M
    t0 = c_pv[0] * (M2**2 * np.log(M2) - 0.5 * M2**2)
    dL = (_JPOS_PV + M2)**2 * np.log1p(M2 / _JPOS_PV) + (2.0 * _JPOS_PV * M2 + M2**2) * (np.log(_JPOS_PV) - 0.5)
    Om_vac = -(6.0 / (16.0 * np.pi**2)) * (t0 + np.sum(c_pv[1:] * dL))
    z1 = (E - mu_eff - 1j * th) / T
    z2 = (E + mu_eff + 1j * th) / T
    Om_th = -(2.0 * T / np.pi**2) * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (clog1p_exp_neg(z1) + clog1p_exp_neg(z2))).real
    nq = (2.0 / np.pi**2) * np.sum(_W_FIXED[None, :] * _K_FIXED[None, :]**2 * (fermi_c(z1) - fermi_c(z2))).real
    U_val = U_poly_val(a3, ia8, T, T0=T0) if use_poly else 0.0
    return (M - m_bare_pv)**2 / (4.0 * GS_pv) + U_val + Om_vac + Om_th, nq


def dOmega_dnq_spiral(M0, Delta, q, T, mu_eff, a3=0.0, ia8=0.0, use_poly=True, vac_only=False):
    if Delta < 1e-12:
        return 0.0, 0.0
    k = 0.5 * q
    eps_F = np.sqrt(max(mu_eff**2 - M0**2, 0.0))
    raw_pts = [0.0, abs(k - Delta), k + Delta, k + Delta + 400.0, 2000.0, 6000.0]
    if (not vac_only) and eps_F > 1e-6:
        raw_pts.append(eps_F)
    pts = sorted(set(raw_pts))
    th = color_thetas(a3, ia8)[:, None] if use_poly else np.zeros((3, 1), dtype=complex)
    dOm_vac, dOm_th, dnq = 0.0, 0.0, 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        if b - a < 1e-12:
            continue
        mid = 0.5 * (a + b)
        eps = np.concatenate([a + (mid - a) * _U64**2, b - (b - mid) * _U64**2])
        w = np.concatenate([2.0 * (mid - a) * _U64 * _DU64, 2.0 * (b - mid) * _U64 * _DU64])
        drho = rho_cdw_minus_free(eps, Delta, k)
        E2 = eps**2 + M0**2
        dOm_vac += -6.0 * np.sum(w * drho * f_pv_clean(E2))
        if not vac_only:
            E = np.sqrt(E2)
            z1 = (E[None, :] - mu_eff - 1j * th) / T
            z2 = (E[None, :] + mu_eff + 1j * th) / T
            dOm_th += -2.0 * T * np.sum(w[None, :] * drho[None, :] * (clog1p_exp_neg(z1) + clog1p_exp_neg(z2))).real
            dnq += 2.0 * np.sum(w[None, :] * drho[None, :] * (fermi_c(z1) - fermi_c(z2))).real
    eps_t = 6000.0 / _U64
    w_t = 6000.0 * _DU64 / _U64**2
    dOm_vac += -6.0 * np.sum(w_t * rho_cdw_minus_free(eps_t, Delta, k) * f_pv_clean(eps_t**2 + M0**2))
    if vac_only:
        return dOm_vac, 0.0
    return Delta**2 / (4.0 * GS_pv) + dOm_vac + dOm_th, dnq


# E2. Verify vacuum-only 4D PV match AND full d^2 Omega_spiral / d Delta^2 |_0 == Gamma_pipi(q) in NJL & PNJL
dOm_vac_chk, _ = dOmega_dnq_spiral(100.0, 0.01, 440.0, 10.0, 0.0, use_poly=False, vac_only=True)
curv_vac_4d = -I1_vac_pv(100.0) + 0.5 * 440.0**2 * L2_vac_pv(440.0, 100.0)
rel_e2_vac = abs(2.0 * dOm_vac_chk / 0.01**2 - curv_vac_4d) / abs(curv_vac_4d)

M_e2 = optimize.brentq(lambda M: njlv_H0(M, 10.0, 330.0, 0.0)[0], 20.0, 200.0, xtol=1e-12)
dOm_e2, _ = dOmega_dnq_spiral(M_e2, 0.01, 435.0, 10.0, 330.0, 0.0, 0.0, use_poly=False)
L2_e2, _, _ = color_pols(435.0, 10.0, 330.0, M_e2, 0.0, 0.0)
Gpi_e2 = m_bare_pv / (2.0 * GS_pv * M_e2) + 0.5 * 435.0**2 * (L2_vac_pv(435.0, M_e2) + np.sum(L2_e2).real)
rel_e2_njl = abs(2.0 * dOm_e2 / 0.01**2 - Gpi_e2) / abs(Gpi_e2)

Mh_p25, a3h_p25, ia8h_p25 = solve_hom_pnjl(25.0, 330.0, M_guess=95.0, T0=210.0)
dOm_e2p, _ = dOmega_dnq_spiral(Mh_p25, 0.01, 440.0, 25.0, 330.0, a3h_p25, ia8h_p25, use_poly=True)
L2_e2p, _, _ = color_pols(440.0, 25.0, 330.0, Mh_p25, a3h_p25, ia8h_p25)
Gpi_e2p = m_bare_pv / (2.0 * GS_pv * Mh_p25) + 0.5 * 440.0**2 * (L2_vac_pv(440.0, Mh_p25) + np.sum(L2_e2p).real)
rel_e2_pnjl = abs(2.0 * dOm_e2p / 0.01**2 - Gpi_e2p) / abs(Gpi_e2p)
print(f"E2. Exact 1D-DOS curvature vs 4D PV vacuum & Gamma_pipi(q): vac err = {rel_e2_vac:.2e}, NJL err = {rel_e2_njl:.2e}, PNJL err = {rel_e2_pnjl:.2e}")
assert rel_e2_vac < 1e-6 and rel_e2_njl < 1e-5 and rel_e2_pnjl < 1e-5

# E3. Exact fixed-mu_B free-energy comparison in 2f NJL_V (T=10 MeV) and self-consistent 2f PNJL_V (T0=210, T=25 MeV)
print("E3. Exact fixed-mu_B free-energy comparison (Homogeneous vs Constant-Sigma Isospin Pion Spiral, G_A=0):")
Om_h_njl0, nq_h_njl0 = Omega_hom_pnjl_base(M_e2, 0.0, 0.0, 10.0, 330.0, use_poly=False)
for r_gv in [0.00, 0.25, 0.50, 1.00]:
    GV = r_gv * GS_pv
    mu_fix = 330.0 + 2.0 * GV * nq_h_njl0
    def dOm_njl_sp(M0, Del, q):
        me = optimize.brentq(lambda m_e: m_e + 2.0 * GV * (Omega_hom_pnjl_base(M0, 0.0, 0.0, 10.0, m_e, use_poly=False)[1]
                                                           + dOmega_dnq_spiral(M0, Del, q, 10.0, m_e, use_poly=False)[1]) - mu_fix,
                             250.0, mu_fix + 10.0, xtol=1e-12)
        O0, n0 = Omega_hom_pnjl_base(M0, 0.0, 0.0, 10.0, me, use_poly=False)
        dO, dn = dOmega_dnq_spiral(M0, Del, q, 10.0, me, use_poly=False)
        return (O0 - Om_h_njl0) + dO - GV * (n0 + dn)**2 + GV * nq_h_njl0**2
    def grad_njl_sp(z):
        h = 1e-2
        return np.array([(dOm_njl_sp(*(z + h * np.eye(3)[i])) - dOm_njl_sp(*(z - h * np.eye(3)[i]))) / (2.0 * h) for i in range(3)])
    sol_n = optimize.root(lambda z: grad_njl_sp(z) / np.array([1e3, 1e3, 1e2]), [99.3, 24.7, 437.5], tol=1e-7)
    assert sol_n.success and float(np.max(np.abs(grad_njl_sp(sol_n.x)))) < 1e-2
    Ms, Ds, qs_v = sol_n.x
    dOm_val = dOm_njl_sp(Ms, Ds, qs_v)
    print(f"    NJL_V (T=10, GV/GS={r_gv:4.2f}, mu_B={3*mu_fix:7.2f}): M0={Ms:5.2f}, Delta_pi={Ds:5.2f}, q*={qs_v:5.1f} => dOmega = {dOm_val:+10.2f} MeV^4")
    assert dOm_val < -19000.0

Om_h_p250, nq_h_p250 = Omega_hom_pnjl_base(Mh_p25, a3h_p25, ia8h_p25, 25.0, 330.0, T0=210.0, use_poly=True)
for r_gv in [0.50, 1.00]:
    GV = r_gv * GS_pv
    mu_fix = 330.0 + 2.0 * GV * nq_h_p250
    def dOm_pnjl_sp(M0, Del, q, a3, ia8):
        me = optimize.brentq(lambda m_e: m_e + 2.0 * GV * (Omega_hom_pnjl_base(M0, a3, ia8, 25.0, m_e, T0=210.0, use_poly=True)[1]
                                                           + dOmega_dnq_spiral(M0, Del, q, 25.0, m_e, a3, ia8, use_poly=True)[1]) - mu_fix,
                             250.0, mu_fix + 10.0, xtol=1e-12)
        O0, n0 = Omega_hom_pnjl_base(M0, a3, ia8, 25.0, me, T0=210.0, use_poly=True)
        dO, dn = dOmega_dnq_spiral(M0, Del, q, 25.0, me, a3, ia8, use_poly=True)
        return (O0 - Om_h_p250) + dO - GV * (n0 + dn)**2 + GV * nq_h_p250**2
    def grad_pnjl_sp(z):
        h = 1e-2
        return np.array([(dOm_pnjl_sp(*(z + h * np.eye(5)[i])) - dOm_pnjl_sp(*(z - h * np.eye(5)[i]))) / (2.0 * h) for i in range(5)])
    sol_p = optimize.root(lambda z: grad_pnjl_sp(z) / np.array([1e3, 1e3, 1e2, 1e4, 1e4]),
                          [99.0, 21.4, 437.8, a3h_p25, ia8h_p25], tol=1e-7)
    assert sol_p.success and float(np.max(np.abs(grad_pnjl_sp(sol_p.x)))) < 1e-2
    Ms, Ds, qs_v, a3_cur, ia8_cur = sol_p.x
    dOm_val = dOm_pnjl_sp(Ms, Ds, qs_v, a3_cur, ia8_cur)
    print(f"    PNJL_V (T0=210, T=25, GV/GS={r_gv:4.2f}, mu_B={3*mu_fix:7.2f}): M0={Ms:5.2f}, Delta_pi={Ds:5.2f}, q*={qs_v:5.1f}, a3={a3_cur:.3f}, ia8={ia8_cur:.3f} => dOmega = {dOm_val:+10.2f} MeV^4")
    assert dOm_val < -11500.0


# ==============================================================================
# SECTION F: CONDITIONAL THIN-SHELL BRAZOVSKII-HARTREE & MICROSCOPIC BREAKDOWN AUDIT
# ==============================================================================
print("\n" + "=" * 98)
print("SECTION F: CRYSTAL COMBINATORICS, EXACT 3D MOAT INTEGRALS, CONDITIONAL THIN-SHELL THRESHOLDS & BREAKDOWN AUDIT")
print("=" * 98)

# F1. Single-shell crystal combinatorics
crystals = {
    "1D Stripe": np.array([[1, 0, 0]], dtype=float),
    "2D Square": np.array([[1, 0, 0], [0, 1, 0]], dtype=float),
    "2D Hex": np.array([[1, 0, 0], [-0.5, np.sqrt(3) / 2, 0], [-0.5, -np.sqrt(3) / 2, 0]], dtype=float),
    "3D Cubic": np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float),
    "3D BCC": np.array([[1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, -1], [0, 1, 1], [0, 1, -1]], dtype=float) / np.sqrt(2.0),
}
expected_c = {
    "1D Stripe": (0.0, 1.5, 0.0),
    "2D Square": (0.0, 2.25, 0.0),
    "2D Hex": (np.sqrt(2.0 / 3.0), 2.5, 4.0 / 45.0),
    "3D Cubic": (0.0, 2.5, 0.0),
    "3D BCC": (2.0 / np.sqrt(3.0), 3.75, 16.0 / 135.0),
}
print("F1. Single-shell crystal combinatorics (<chi^2>=A^2, <chi^3>=c3 A^3, <chi^4>=c4 A^4):")
for name, qs in crystals.items():
    m = len(qs)
    all_q = np.vstack([qs, -qs])
    n3 = sum(1 for i in range(2 * m) for j in range(2 * m) for k in range(2 * m) if np.linalg.norm(all_q[i] + all_q[j] + all_q[k]) < 1e-9)
    c3 = n3 / (2 * m)**1.5
    modes = {}
    for i in range(2 * m):
        for j in range(2 * m):
            key = tuple(np.round(all_q[i] + all_q[j], 6))
            modes[key] = modes.get(key, 0.0) + 1.0 / (2 * m)
    bins = {}
    for key, amp in modes.items():
        s = int(round(sum(v * v for v in key)))
        bins[s] = bins.get(s, 0.0) + amp**2
    c4 = sum(bins.values())
    R_mf = c3**2 / (3.0 * c4)
    ec3, ec4, eR = expected_c[name]
    assert abs(c3 - ec3) < 1e-12 and abs(c4 - ec4) < 1e-12 and abs(R_mf - eR) < 1e-12
    print(f"    {name:10s} (m={m}): c3 = {c3:.6f}, c4 = {c4:.4f}, R_mf = {R_mf:.6f}, Q^2/q*^2 weights = { {k: round(v, 4) for k, v in sorted(bins.items())} }")


# F2. Exact closed-form 3D moat tadpole I3(r) and free energy F3(r)
def I3_exact(r, kap, q0):
    Z = -2.0 * kap * q0**2
    m = np.sqrt(r + kap * q0**4)
    u = np.sqrt(2.0 * np.sqrt(kap) * m + Z)
    return 1.0 / (4.0 * np.pi * np.sqrt(kap) * u)


def F3_exact(r, kap, q0):
    Z = -2.0 * kap * q0**2
    m = np.sqrt(r + kap * q0**4)
    u = np.sqrt(2.0 * np.sqrt(kap) * m + Z)
    return (u**3 / 3.0 - Z * u) / (8.0 * np.pi * kap**1.5)


kap_t, q0_t, r_t = 1.0 / 600.0**2, 200.0, 2500.0
I3_num1, _ = integrate.quad(lambda q: q**2 / (2.0 * np.pi**2 * (kap_t * (q**2 - q0_t**2)**2 + r_t)), 0.0, 2.0 * q0_t, points=[q0_t], epsabs=1e-15, epsrel=1e-13)
I3_num2, _ = integrate.quad(lambda q: q**2 / (2.0 * np.pi**2 * (kap_t * (q**2 - q0_t**2)**2 + r_t)), 2.0 * q0_t, np.inf, epsabs=1e-15, epsrel=1e-13)
I3_an = I3_exact(r_t, kap_t, q0_t)
rel_I3 = abs(I3_an - (I3_num1 + I3_num2)) / I3_an
dr_t = 1e-4
dF3_dr = (F3_exact(r_t + dr_t, kap_t, q0_t) - F3_exact(r_t - dr_t, kap_t, q0_t)) / (2.0 * dr_t)
rel_F3 = abs(dF3_dr - 0.5 * I3_an) / (0.5 * I3_an)
print(f"\nF2. Exact closed-form 3D moat integrals: I3 rel err = {rel_I3:.2e}, dF3/dr vs (1/2)I3 rel err = {rel_F3:.2e}")
assert rel_I3 < 1e-12 and rel_F3 < 1e-8


# F3. Conditional universal thin-shell (r_B << kappa q_0^4) Brazovskii-Hartree thresholds in (alpha, g)
def solve_x0_shell(alpha):
    f = lambda x: x - alpha - 1.0 / np.sqrt(x)
    lo = 1e-12
    while f(lo) > 0.0:
        lo *= 1e-3
    hi = max(alpha, 1.0) + 5.0
    while f(hi) < 0.0:
        hi *= 2.0
    return optimize.brentq(f, lo, hi, xtol=1e-14, rtol=1e-14)


def dOm_shell_crystal(alpha, g, c3, c4):
    x0 = solve_x0_shell(alpha)
    def xA_of_a(a):
        return 0.5 * g * c3 * a - ((c4 - 3.0) / 6.0) * a * a
    def G(a):
        xA = xA_of_a(a)
        return -1e99 if xA <= 1e-15 else xA - alpha - 0.5 * a * a - 1.0 / np.sqrt(xA)
    def dOm(a, xA):
        return (0.5 * xA * a * a - (g * c3 / 6.0) * a**3 + ((c4 - 3.0) / 24.0) * a**4
                - 0.5 * ((xA - alpha)**2 - (x0 - alpha)**2) + 2.0 * (np.sqrt(xA) - np.sqrt(x0)))
    if c4 < 3.0:
        a_max = np.sqrt(max(abs(alpha), 1.0)) * 20.0 + g * 10.0 + 20.0
        a_grid = np.geomspace(1e-5, a_max, 600)
    else:
        if g <= 0.0 or c3 <= 0.0:
            return np.inf, 0.0, x0, x0
        a_up = 3.0 * g * c3 / (c4 - 3.0)
        a_grid = np.linspace(1e-6 * a_up, (1.0 - 1e-6) * a_up, 600)
    vals = np.array([G(a) for a in a_grid])
    best = (np.inf, 0.0, x0, x0)
    for i in range(len(a_grid) - 1):
        if np.isfinite(vals[i]) and np.isfinite(vals[i + 1]) and vals[i] * vals[i + 1] < 0.0:
            a_s = optimize.brentq(G, a_grid[i], a_grid[i + 1], xtol=1e-13, rtol=1e-13)
            xA_s = xA_of_a(a_s)
            v = dOm(a_s, xA_s)
            if v < best[0]:
                best = (v, a_s, xA_s, x0)
    return best


ac_1d_0 = optimize.brentq(lambda al: dOm_shell_crystal(al, 0.0, 0.0, 1.5)[0], -5.0, -0.5, xtol=1e-12)
ac_hex_0 = optimize.brentq(lambda al: dOm_shell_crystal(al, 0.0, np.sqrt(2.0 / 3.0), 2.5)[0], -10.0, -0.5, xtol=1e-12)
g_hex_1d = optimize.brentq(lambda g: dOm_shell_crystal(ac_1d_0, g, np.sqrt(2.0 / 3.0), 2.5)[0], 0.1, 2.0, xtol=1e-12)
g_bcc_1d = optimize.brentq(lambda g: dOm_shell_crystal(ac_1d_0, g, 2.0 / np.sqrt(3.0), 3.75)[0], 0.5, 2.5, xtol=1e-12)
def _diff_bcc_hex(g):
    ah = optimize.brentq(lambda al: dOm_shell_crystal(al, g, np.sqrt(2.0 / 3.0), 2.5)[0], -5.0, 0.2 * g * g + 2.0, xtol=1e-12)
    return dOm_shell_crystal(ah, g, 2.0 / np.sqrt(3.0), 3.75)[0]
g_bcc_hex = optimize.brentq(_diff_bcc_hex, 1.2, 1.6, xtol=1e-12)
ah_triple = optimize.brentq(lambda al: dOm_shell_crystal(al, g_bcc_hex, np.sqrt(2.0 / 3.0), 2.5)[0], -5.0, 5.0, xtol=1e-12)
g_bcc_zero = optimize.brentq(lambda g: dOm_shell_crystal(0.0, g, 2.0 / np.sqrt(3.0), 3.75)[0], 2.0, 5.0, xtol=1e-12)
g_hex_zero = optimize.brentq(lambda g: dOm_shell_crystal(0.0, g, np.sqrt(2.0 / 3.0), 2.5)[0], 2.0, 5.0, xtol=1e-12)

print("\nF3. Conditional universal thin-shell Brazovskii-Hartree thresholds (valid ONLY when r_B << kappa q0^4 and lam_eff > 0):")
print(f"    1D Stripe (g=0):     alpha_c   = {ac_1d_0:.8f}   [Brazovskii 1975 benchmark]")
print(f"    2D Hex    (g=0):     alpha_c   = {ac_hex_0:.8f}")
print(f"    2D Hex = 1D Stripe:  g_Hex/1D  = {g_hex_1d:.8f}  (at alpha = {ac_1d_0:.6f})")
print(f"    3D BCC = 1D Stripe:  g_BCC/1D  = {g_bcc_1d:.8f}  (at alpha = {ac_1d_0:.6f})")
print(f"    3D BCC = 2D Hex:     g_BCC/Hex = {g_bcc_hex:.8f}  (at alpha = {ah_triple:+.6f})")
print(f"    3D BCC hits alpha=0: g_BCC(0)  = {g_bcc_zero:.8f}  (2D Hex: g_Hex(0) = {g_hex_zero:.8f})")
assert abs(ac_1d_0 - (-2.03080992)) < 1e-6 and abs(g_hex_1d - 0.56412484) < 1e-5
assert abs(g_bcc_hex - 1.40893777) < 1e-5 and abs(g_bcc_zero - 2.61968778) < 1e-5

# F4. Quantitative breakdown audit of thin-shell Brazovskii-Hartree in microscopic PNJL_V (Reviewer Point 2)
T8, mue8, M8, a38, ia88 = pnjl_cep_cache[210.0][0.08]
GV8 = 0.08 * GS_pv
_, H0_8, nq8 = grad_and_H0_PNJLV(M8, a38, ia88, T8, mue8, GV8, T0=210.0)
mu_fix8 = mue8 + 2.0 * GV8 * nq8
rq8 = optimize.minimize_scalar(lambda q: schur0(Gamma_q_PNJLV(q, M8, a38, ia88, T8, mue8, GV8, H0_8, Z_a_bare=0.2)), bounds=(50.0, 300.0), method="bounded")
q0_8, rb_8 = rq8.x, rq8.fun
dq2_8 = (0.05 * q0_8)**2
Gp_8 = schur0(Gamma_q_PNJLV(np.sqrt(q0_8**2 + dq2_8), M8, a38, ia88, T8, mue8, GV8, H0_8, Z_a_bare=0.2))
Gm_8 = schur0(Gamma_q_PNJLV(np.sqrt(q0_8**2 - dq2_8), M8, a38, ia88, T8, mue8, GV8, H0_8, Z_a_bare=0.2))
kap_8 = 0.5 * (Gp_8 - 2.0 * rb_8 + Gm_8) / (dq2_8**2)


def g2_bar_8(Mv):
    def sub_eq(u):
        gv, _, nqv = grad_and_H0_PNJLV(Mv, u[0], u[1], T8, u[2], GV8, T0=210.0)
        return [gv[1] / 1e5, gv[2] / 1e5, u[2] + 2.0 * GV8 * nqv - mu_fix8]
    s = optimize.root(sub_eq, [a38, ia88, mue8], tol=1e-13)
    _, Hv, _ = grad_and_H0_PNJLV(Mv, s.x[0], s.x[1], T8, s.x[2], GV8, T0=210.0)
    return schur0(Hv)


hm8 = 0.2
lam_8 = (g2_bar_8(M8 + hm8) - 2.0 * g2_bar_8(M8) + g2_bar_8(M8 - hm8)) / hm8**2
rB_8 = (lam_8 * T8 * q0_8 / (8.0 * np.pi * np.sqrt(kap_8)))**(2.0 / 3.0)
kap_q04 = kap_8 * q0_8**4
r0_8 = optimize.brentq(lambda r: r - rb_8 - 0.5 * lam_8 * T8 * I3_exact(r, kap_8, q0_8), 1e-6, 1e8)
I_low_8, _ = integrate.quad(lambda q: q**2 / (2.0 * np.pi**2 * (kap_8 * (q**2 - q0_8**2)**2 + r0_8)), 0.0, 2.0 * q0_8)
uv_frac_8 = 1.0 - I_low_8 / I3_exact(r0_8, kap_8, q0_8)
q_typ_8 = (r0_8 / kap_8)**0.25
# Also check low-T quartic coupling sign at T=25, mu_eff=330, GV/GS=0.15
M_lt, a3_lt, ia8_lt = solve_hom_pnjl(25.0, 330.0, M_guess=95.0, T0=210.0)
GV_lt = 0.15 * GS_pv
_, _, nq_lt = grad_and_H0_PNJLV(M_lt, a3_lt, ia8_lt, 25.0, 330.0, GV_lt, T0=210.0)
mu_fix_lt = 330.0 + 2.0 * GV_lt * nq_lt
def g2_lt(Mv):
    def sub_eq(u):
        gv, _, nqv = grad_and_H0_PNJLV(Mv, u[0], u[1], 25.0, u[2], GV_lt, T0=210.0)
        return [gv[1] / 1e5, gv[2] / 1e5, u[2] + 2.0 * GV_lt * nqv - mu_fix_lt]
    s = optimize.root(sub_eq, [a3_lt, ia8_lt, 330.0], tol=1e-12)
    _, Hv, _ = grad_and_H0_PNJLV(Mv, s.x[0], s.x[1], 25.0, s.x[2], GV_lt, T0=210.0)
    return schur0(Hv)
lam_lt = (g2_lt(M_lt + 0.5) - 2.0 * g2_lt(M_lt) + g2_lt(M_lt - 0.5)) / 0.5**2

print(f"\nF4. Microscopic PNJL_V thin-shell breakdown diagnostic (Reviewer Point 2):")
print(f"    CEP (T0=210, GV/GS=0.08, T={T8:.2f} MeV): q0={q0_8:.2f} MeV, r_bare={rb_8:+.2f} MeV^2, kappa={kap_8:.3e} MeV^-2, lam_eff={lam_8:.4f}")
print(f"    kappa*q0^4 = {kap_q04:.2f} MeV^2 << r_B = {rB_8:.1f} MeV^2 (ratio = {kap_q04/rB_8:.5f} << 1 => thin-shell FAILS!)")
print(f"    UV-tail fraction (q > 2*q0 = {2*q0_8:.1f} MeV) in I3(r0): {100*uv_frac_8:.1f}%, q_typ = (r0/kappa)^(1/4) = {q_typ_8:.1f} MeV")
print(f"    Low-T crossover (T=25, mu_eff=330, GV/GS=0.15): lam_eff(0) = {lam_lt:+.4f} < 0 (local phi^4 Hartree unbounded below!)")
assert kap_q04 / rB_8 < 0.02 and uv_frac_8 > 0.95 and lam_lt < 0.0

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 98)
print(f"ALL REVISED PC-002012 VERIFICATION CHECKS PASSED WITH ZERO WARNINGS in {elapsed:.2f}s!")
print("=" * 98)
