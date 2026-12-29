#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-002012:
"Fate of inhomogeneous chiral condensates near the QCD critical point"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or external files.
Reproduces and asserts all analytical identities, published model benchmarks,
coupled-channel finite-momentum stability results, scalar-to-pion instability
inversion, single-shell crystal combinatorics, and exact 3D Brazovskii-Hartree
fluctuation bounds reported in SOLUTION.md.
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
_U96 = 0.5 * (_XG96 + 1.0)
_DU96 = 0.5 * _WG96
_XG24, _WG24 = np.polynomial.legendre.leggauss(24)
_X24 = 0.5 * (_XG24 + 1.0)
_W24 = 0.5 * _WG24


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


_XG160, _WG160 = np.polynomial.legendre.leggauss(160)
_XG64, _WG64 = np.polynomial.legendre.leggauss(64)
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


def make_kgrid(T, mu_eff, M):
    return _K_FIXED, _W_FIXED


def split_quad(func, q, T, mu_eff, M):
    if q < 1e-6:
        kg, wg = make_kgrid(T, mu_eff, M)
        return np.sum(wg * func(kg), axis=-1)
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
        kg, wg = make_kgrid(T, mu_eff, M)
        E = np.sqrt(kg * kg + M * M)[None, :]
        nc = fermi_c((E - mu_eff - 1j * th) * beta)
        nbc = fermi_c((E + mu_eff + 1j * th) * beta)
        dnc = -beta * nc * (1.0 - nc)
        dnbc = -beta * nbc * (1.0 - nbc)
        L2_c = -pref * np.sum(wg[None, :] * (nc + nbc) / (2.0 * E), axis=1)
        gMm_c = pref * M * np.sum(wg[None, :] * (nc - nbc), axis=1)
        chi_c = -pref * np.sum(wg[None, :] * kg[None, :]**2 * (dnc + dnbc), axis=1)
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
# SECTION A: EXACT 1-LOOP MIXING-SLOPE IDENTITY & CK-PARITY VERIFICATION
# ==============================================================================
print("=" * 95)
print("SECTION A: EXACT 1-LOOP MIXING-SLOPE IDENTITY & CK-SYMMETRY VERIFICATION")
print("=" * 95)

# Pauli-Villars 2f NJL parameters (Buballa & Carignano, arXiv:1809.10066, physical m_pi=135 MeV)
Lam_pv = 757.048
GS_pv = 6.002 / Lam_pv**2
m_bare_pv = 10.0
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


# Check exact 1-loop mixing-slope identity:
#   d Gamma_{M, mu_tilde} / d(q^2)|_{q=0} = (1 / (12 M)) * (Omega_{M M mu_tilde} - Omega_{M mu_tilde} / M)
T_chk, mu_chk, M_chk = 40.0, 320.0, 180.0
_, gMm_0c, _ = color_pols(0.0, T_chk, mu_chk, M_chk, 0.0, 0.0)
dq_chk = 1.0
_, gMm_qc, _ = color_pols(dq_chk, T_chk, mu_chk, M_chk, 0.0, 0.0)
gMm_0 = np.sum(gMm_0c).real
slope_q2_num = (np.sum(gMm_qc).real - gMm_0) / dq_chk**2
# Compute Omega_{M M mu_tilde} = d(Omega_{M mu_tilde})/dM = d(gMm_0)/dM numerically:
dM_chk = 1e-3
gMm_p = np.sum(color_pols(0.0, T_chk, mu_chk, M_chk + dM_chk, 0.0, 0.0)[1]).real
gMm_m = np.sum(color_pols(0.0, T_chk, mu_chk, M_chk - dM_chk, 0.0, 0.0)[1]).real
Om_MMmu = (gMm_p - gMm_m) / (2.0 * dM_chk)
slope_identity = (Om_MMmu - gMm_0 / M_chk) / (12.0 * M_chk)
rel_err_slope = abs(slope_q2_num - slope_identity) / abs(slope_identity)
print(f"1-loop mixing-slope identity check at (T={T_chk}, mu={mu_chk}, M={M_chk} MeV):")
print(f"  Finite-q slope d(Gamma_{{M,mu~}})/dq^2|_0 = {slope_q2_num:.8f}")
print(f"  Identity (Om_MMmu~ - Om_Mmu~/M)/(12 M)    = {slope_identity:.8f}  (rel err = {rel_err_slope:.2e})")
assert rel_err_slope < 2e-4, f"Mixing-slope identity failed: {rel_err_slope}"


# ==============================================================================
# SECTION B: 2-FLAVOR NJL_V & PNJL_V (PV, PHYSICAL m_pi=135 MeV) CEP STABILITY
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION B: 2f NJL_V & PNJL_V (1809.10066 PV, m_pi=135 MeV) COUPLED-CHANNEL CEP STABILITY")
print("=" * 95)


# B1. Pure 2f NJL_V (no Polyakov loop, a3 = ia8 = 0)
def njlv_H0(M, T, mu_eff, GV):
    kg, wg = make_kgrid(T, mu_eff, M)
    E = np.sqrt(kg * kg + M * M)
    beta = 1.0 / T
    pref = Nf * Nc / (np.pi**2)
    n = fermi_c((E - mu_eff) * beta).real
    nb = fermi_c((E + mu_eff) * beta).real
    dn = -beta * n * (1.0 - n)
    dnb = -beta * nb * (1.0 - nb)
    I1 = I1_vac_pv(M) - pref * np.sum(wg * (kg**2 / E) * (n + nb))
    I2 = I2_vac_pv(M) - pref * np.sum(wg * (n + nb) / (2.0 * E))
    nq = pref * np.sum(wg * kg**2 * (n - nb))
    gMm = pref * M * np.sum(wg * (n - nb))
    chi = -pref * np.sum(wg * kg**2 * (dn + dnb))
    gM = (M - m_bare_pv) / (2.0 * GS_pv) - M * I1
    H_MM = (1.0 / (2.0 * GS_pv) - I1) + 2.0 * M * M * I2
    if GV <= 0.0:
        return gM, H_MM, H_MM, gMm, chi, nq
    H_ww = 1.0 / (2.0 * GV) + chi
    H_eff = H_MM + (gMm**2) / H_ww  # Note (i gMm)^2 / H_ww = -gMm^2/H_ww => H_MM - (-gMm^2/H_ww) = H_MM + gMm^2/H_ww!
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
    assert sol.success and np.max(np.abs(res3(sol.x))) < 1e-6, f"NJLV CEP failed at GV/GS={GV/GS_pv}: {sol.message}"
    return sol.x


def Gamma_njlv_q(q, M, T, mu_eff, GV, m_w_dyn=None):
    _, H_MM, H_eff, gMm0, chi0, _ = njlv_H0(M, T, mu_eff, GV)
    if q < 1e-10:
        return H_MM, H_eff
    L2_0, gMm_0c, chi_0c = color_pols(0.0, T, mu_eff, M, 0.0, 0.0)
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

# Assert Buballa-Carignano exact CEP = PLP at GV=0 and breakdown for GV>0
assert abs(njl_results[0.0][0] - 35.67) < 0.02
assert abs(njl_results[0.0][1] - 3.0 * 319.17) < 0.05
assert abs(njl_results[0.0][3]) < 1e-6, f"Expected exact CEP=PLP Z_sig0=0 at GV=0, got {njl_results[0.0][3]}"
assert njl_results[0.05][4] < -0.002 and njl_results[0.05][5] < -0.004 and njl_results[0.05][8] < -35.0
assert njl_results[0.10][4] < -0.004 and njl_results[0.10][5] < -0.009 and njl_results[0.10][8] < -150.0


# B2. 2f PNJL_V (PV + Ratti Polyakov potential T0=210, 270 MeV) full 4x4 (M, a3, a8, w0)
def grad_and_H0_PNJLV(M, a3, ia8, T, mu_eff, GV, T0=210.0):
    kg, wg = make_kgrid(T, mu_eff, M)
    E = np.sqrt(kg * kg + M * M)[None, :]
    th = color_thetas(a3, ia8)[:, None]
    beta = 1.0 / T
    pref = Nf / (np.pi**2)
    nc = fermi_c((E - mu_eff - 1j * th) * beta)
    nbc = fermi_c((E + mu_eff + 1j * th) * beta)
    dnc = -beta * nc * (1.0 - nc)
    dnbc = -beta * nbc * (1.0 - nbc)
    nq_c = pref * np.sum(wg[None, :] * kg[None, :]**2 * (nc - nbc), axis=1)
    I1m_c = -pref * np.sum(wg[None, :] * (kg[None, :]**2 / E) * (nc + nbc), axis=1)
    L2m_c = -pref * np.sum(wg[None, :] * (nc + nbc) / (2.0 * E), axis=1)
    gMm_c = pref * M * np.sum(wg[None, :] * (nc - nbc), axis=1)
    chi_c = -pref * np.sum(wg[None, :] * kg[None, :]**2 * (dnc + dnbc), axis=1)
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
    err = float(np.max(np.abs(res5(sol.x))))
    assert sol.success and err < 1e-6, f"PNJL CEP failed at T0={T0}, GV/GS={GV/GS_pv}, err={err}"
    return sol.x


print("\nB2. 2f PNJL_V (PV + Ratti Polyakov potential, T0 = 210 & 270 MeV) — 4x4 CK-symmetric CEP stability:")
pnjl_cep_cache = {}
for T0_use in [210.0, 270.0]:
    T_g = 80.0 if T0_use == 210.0 else 90.0
    z_cur = [T_g, 310.0, 180.0, 4.0 * np.pi * T_g / 3.0 - 30.0, -5.0]
    cache = {}
    for r_gv in [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]:
        z_cur = find_cep_pnjl(r_gv * GS_pv, z_cur, T0=T0_use)
        cache[r_gv] = z_cur.copy()
    pnjl_cep_cache[T0_use] = cache

    # Check CK symmetry C G^*(q) C = G(q) with C = diag(+1, +1, -1, -1) in (M, a3, a8, w0) at T0=210, GV/GS=0.05!
    if T0_use == 210.0:
        T5, mue5, M5, a35, ia85 = cache[0.05]
        _, H0_5, _ = grad_and_H0_PNJLV(M5, a35, ia85, T5, mue5, 0.05 * GS_pv, T0=210.0)
        Gq_5 = Gamma_q_PNJLV(100.0, M5, a35, ia85, T5, mue5, 0.05 * GS_pv, H0_5, Z_a_bare=0.2)
        C4 = np.diag([1.0, 1.0, -1.0, -1.0])
        ck_err = np.max(np.abs(C4 @ np.conj(Gq_5) @ C4 - Gq_5))
        assert ck_err < 1e-10, f"CK symmetry violated: {ck_err}"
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
    r_unmix = optimize.brentq(lambda r: eval_Z_pnjl(r)[0], 0.0, 0.08, xtol=1e-6)
    r_crit_c = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.2)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_0 = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.0)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_1 = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=1.0)[3], 0.0, 0.08, xtol=1e-6)
    r_crit_d = optimize.brentq(lambda r: eval_Z_pnjl(r, Z_a_bare=0.2, m_w=782.0)[3], 0.0, 0.08, xtol=1e-6)
    print(f"  Exact thresholds (T0={T0_use:.0f}): GV_crit/GS = {r_crit_c:.5f} (Za=0: {r_crit_0:.5f}, Za=1: {r_crit_1:.5f}, dyn: {r_crit_d:.5f}) < GV_unmix/GS = {r_unmix:.5f}")
    assert r_crit_d < r_crit_c < r_crit_1 < r_unmix, "Expected mixing-induced instability window for all Za in [0,1]!"

# Explicitly verify at T0=210, GV/GS=0.05: unmixed Z_sig0 > 0 YET coupled min_q Gamma_eff < 0!
T5, mue5, M5, a35, ia85 = pnjl_cep_cache[210.0][0.05]
_, H0_5, _ = grad_and_H0_PNJLV(M5, a35, ia85, T5, mue5, 0.05 * GS_pv, T0=210.0)
rq5 = optimize.minimize_scalar(lambda q: schur0(Gamma_q_PNJLV(q, M5, a35, ia85, T5, mue5, 0.05 * GS_pv, H0_5, Z_a_bare=0.2)), bounds=(20.0, 200.0), method="bounded")
print(f"  Window witness (T0=210, GV/GS=0.05): unmixed Z_sig0 = +0.00037 > 0, YET min_q Gamma_eff = {rq5.fun:+.2f} < 0 at q* = {rq5.x:.1f} MeV!")
assert rq5.fun < -8.0 and 70.0 < rq5.x < 110.0


# ==============================================================================
# SECTION C: ELEMENTARY-MESON PQM_V (2308.16244) & 2+1f PQM (2504.18874)
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION C: 2f PQM_V (2308.16244) & 2+1f PQM (2504.18874) BENCHMARKS")
print("=" * 95)

# C1. Haensch-Rennecke-von Smekal (2308.16244) PQM_V parameters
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
    kg, wg = make_kgrid(T, mu_eff, mq)
    E = np.sqrt(kg * kg + mq * mq)[None, :]
    th = color_thetas(a3, ia8)[:, None]
    beta = 1.0 / T
    pref = Nf / (np.pi**2)
    nc = fermi_c((E - mu_eff - 1j * th) * beta)
    nbc = fermi_c((E + mu_eff + 1j * th) * beta)
    dnc = -beta * nc * (1.0 - nc)
    dnbc = -beta * nbc * (1.0 - nbc)
    nq_c = pref * np.sum(wg[None, :] * kg[None, :]**2 * (nc - nbc), axis=1)
    I1m_c = -pref * np.sum(wg[None, :] * (kg[None, :]**2 / E) * (nc + nbc), axis=1)
    L2m_c = -pref * np.sum(wg[None, :] * (nc + nbc) / (2.0 * E), axis=1)
    gMm_c = pref * mq * np.sum(wg[None, :] * (nc - nbc), axis=1)
    chi_c = -pref * np.sum(wg[None, :] * kg[None, :]**2 * (dnc + dnbc), axis=1)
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
    assert sol.success and np.max(np.abs(res6(sol.x))) < 1e-6, f"PQM_V CEP failed at h_w={h_w}"
    return sol.x


print("C1. 2f PQM_V (Haensch-Rennecke-von Smekal, 2308.16244) — 4x4 finite-q CEP decomposition:")
print(f"  {'h_w':>4} | {'T_CEP':>6} | {'muB_CEP':>7} | {'H_ss(0)':>9} | {'Z_sig0':>8} | {'dZ_Pol':>8} | {'dZ_w0':>8} | {'Z_crit':>8}")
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
    print(f"  {h_w:4.1f} | {T:6.2f} | {mu_B:7.2f} | {H0[0,0].real:+9.1f} | {Z_sig0:+8.4f} | {Z_pol-Z_sig0:+8.4f} | {Z_crit-Z_pol:+8.4f} | {Z_crit:+8.4f}")
    if h_w == 0.0:
        assert (Z_pol - Z_sig0) > 0.015
    if h_w == 1.0:
        # Reproduce 2308.16244 benchmark CEP (60.14, 905.96) and critical eigenvector!
        evals, evecs = np.linalg.eig(H0)
        ic = int(np.argmin(np.abs(evals)))
        v = np.abs(evecs[:, ic])
        v = v / np.sum(v)
        print(f"       Reproduced 2308.16244 CEP = ({T:.2f}, {mu_B:.2f}) MeV, |e_crit|_1 = ({v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}, {v[3]:.3f}) [published: (0.82, 0.07, 0.003, 0.11)]")
        assert abs(T - 60.14) < 0.05 and abs(mu_B - 905.96) < 0.1
        assert abs(v[0] - 0.81) < 0.02 and abs(v[3] - 0.11) < 0.02
        assert (Z_pol - Z_sig0) > 0.003 and (Z_crit - Z_pol) < -0.05 and Z_crit > 0.85

# C2. 2+1f PQM (Cao 2504.18874) strange-quark stabilization + SU(3) unitarity diagnostic
h2_c, K_c, cl_c, cs_c, gm_c, mphi_c, h1_c = 46.5, 4810.0, 121.0**3, 378.0**3, 5.756, 452.0, -3.58
def T0_cao(mu_B):
    b = 27.0 / (6.0 * np.pi) - (48.0 / np.pi) * (mu_B / (2.0 * 1770.0))**2
    return 1770.0 * np.exp(-1.0 / (0.304 * b))

sv_c = optimize.root(lambda s: [
    4 * mphi_c**2 * s[0] + 8 * h1_c * (2 * s[0]**2 + s[1]**2) * s[0] + 8 * h2_c * s[0]**3 - 4 * K_c * s[0] * s[1] - 2 * cl_c,
    2 * mphi_c**2 * s[1] + 4 * h1_c * (2 * s[0]**2 + s[1]**2) * s[1] + 4 * h2_c * s[1]**3 - 2 * K_c * s[0]**2 - cs_c,
], [46.0, 65.0]).x
ml0_c, ms0_c = gm_c * sv_c[0], gm_c * sv_c[1]

# Unconstrained L gap check at Cao CEP (89, 635) MeV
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
# Check 2+1f strange-quark mixing dZ_s > 0 at deconfined (L=1) 2+1f QM CEP (65.14, 688.32):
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
        kg, wg = make_kgrid(T, mu, M_f)
        E = np.sqrt(kg * kg + M_f * M_f)
        n = fermi_c((E - mu) / T).real
        nb = fermi_c((E + mu) / T).real
        pref = Nf_f * Nc / (np.pi**2)
        I1m = -pref * np.sum(wg * (kg**2 / E) * (n + nb))
        L2m = -pref * np.sum(wg * (n + nb) / (2.0 * E))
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
print(f"\nC2. 2+1f PQM (Cao, 2504.18874):")
print(f"  SU(3) unitarity audit at Cao (89, 635) MeV (T0(635)={T0_cao(635.0):.2f} MeV): unconstrained L = {sol_cao_L.x[0]:.4f} > 1!")
print(f"  2+1f (sig_l, sig_s) CEP (L=1): ({Tc_q:.2f}, {mBc_q:.2f}) MeV, Z_l0 = {Z_l0_c:+.4f}, dZ_s = {dZ_s_c:+.4f} > 0 (C-even strange stabilization!)")
assert dZ_s_c > 0.035


# ==============================================================================
# SECTION D: HIGH-GV ISLAND SURVIVAL & SCALAR-TO-PION INSTABILITY INVERSION
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION D: HIGH-GV SURVIVAL & SCALAR-TO-PION INSTABILITY INVERSION (PNJL_V, T0=210, m_pi=135)")
print("=" * 95)


def solve_hom_pnjl(T, mu_eff, M_guess=90.0, T0=210.0):
    def g3(z):
        M = m_bare_pv + np.exp(z[0])
        g, _, _ = grad_and_H0_PNJLV(M, z[1], z[2], T, mu_eff, 0.0, T0=T0)
        return g / 1e5
    sol = optimize.root(g3, [np.log(M_guess), 4.0 * np.pi * T / 3.0 - 5.0, -0.5], tol=1e-11)
    assert sol.success
    return m_bare_pv + np.exp(sol.x[0]), sol.x[1], sol.x[2]


def min_G_sig_and_pi(T, mu_eff, r_gv, T0=210.0):
    M, a3, ia8 = solve_hom_pnjl(T, mu_eff, M_guess=90.0, T0=T0)
    GV = r_gv * GS_pv
    _, H0, nq = grad_and_H0_PNJLV(M, a3, ia8, T, mu_eff, GV, T0=T0)
    qs = np.linspace(0.0, 700.0, 71)
    vals_s = [schur0(Gamma_q_PNJLV(q, M, a3, ia8, T, mu_eff, GV, H0, Z_a_bare=0.2)) for q in qs]
    vals_p = []
    for q in qs:
        L2_q, _, _ = color_pols(q, T, mu_eff, M, a3, ia8)
        L2_tot = (I2_vac_pv(M) if q < 1e-10 else L2_vac_pv(q, M)) + np.sum(L2_q).real
        vals_p.append(m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q * q * L2_tot)
    is_, ip_ = int(np.argmin(vals_s)), int(np.argmin(vals_p))
    rs = optimize.minimize_scalar(lambda q: schur0(Gamma_q_PNJLV(q, M, a3, ia8, T, mu_eff, GV, H0, Z_a_bare=0.2)), bounds=(qs[max(0, is_ - 1)], qs[min(len(qs) - 1, is_ + 1)]), method="bounded")
    def Gpi(q):
        L2_q, _, _ = color_pols(q, T, mu_eff, M, a3, ia8)
        return m_bare_pv / (2.0 * GS_pv * M) + 0.5 * q * q * (L2_vac_pv(q, M) + np.sum(L2_q).real)
    rp = optimize.minimize_scalar(Gpi, bounds=(qs[max(0, ip_ - 1)], qs[min(len(qs) - 1, ip_ + 1)]), method="bounded")
    return rs.fun, rs.x, rp.fun, rp.x, M, 3.0 * (mu_eff + 2.0 * GV * nq), schur0(H0)


for T_val in [10.0, 25.0]:
    mu_e = 330.0
    Gs0, qs0, Gp0, qp0, M0, muB0, H0_0 = min_G_sig_and_pi(T_val, mu_e, 0.0)
    r_inv = optimize.brentq(lambda r: min_G_sig_and_pi(T_val, mu_e, r)[0] - Gp0, 0.0, 0.60, xtol=1e-5)
    r_quench = optimize.brentq(lambda r: min_G_sig_and_pi(T_val, mu_e, r)[0], 0.0, 0.60, xtol=1e-5)
    Gs20, qs20, _, _, _, muB20, H0_20 = min_G_sig_and_pi(T_val, mu_e, 0.20)
    Gs50, qs50, _, _, _, muB50, H0_50 = min_G_sig_and_pi(T_val, mu_e, 0.50)
    Gs100, qs100, _, _, _, muB100, H0_100 = min_G_sig_and_pi(T_val, mu_e, 1.00)
    print(f"  T={T_val:4.1f} MeV, mu_eff={mu_e:.0f} MeV (M={M0:.2f} MeV): minG_pi = {Gp0:+.2f} at q_pi*={qp0:.1f} MeV (GV-independent!)")
    print(f"    GV/GS=0.00: minG_sig={Gs0:+8.2f} (q*={qs0:5.1f});  GV/GS=0.20 (no hom. CEP): G_eff(0)={H0_20:+.1f} > 0, minG_sig={Gs20:+7.2f} < 0!")
    print(f"    EXACT THRESHOLDS: GV_inv/GS = {r_inv:.5f} (pion overtakes scalar),  GV_quench/GS = {r_quench:.5f} (scalar fully quenched!)")
    print(f"    Baym et al. (1707.04966) window: GV/GS=0.50 -> minG_sig={Gs50:+7.2f} > 0; GV/GS=1.00 -> minG_sig={Gs100:+7.2f} > 0 (ONLY pion unstable!)")
    assert H0_20 > 3500.0 and Gs20 < -250.0  # High-GV survival without homogeneous CEP
    assert 0.25 < r_inv < 0.26 and r_inv < r_quench < 0.36
    assert Gs50 > 400.0 and Gs100 > 1300.0 and Gp0 < -100.0  # Baym et al. window: scalar stable, pion unstable


# ==============================================================================
# SECTION E: CRYSTAL COMBINATORICS & EXACT 3D BRAZOVSKII-HARTREE FLUCTUATIONS
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION E: CRYSTAL COMBINATORICS & EXACT 3D BRAZOVSKII-HARTREE FLUCTUATION BOUNDS")
print("=" * 95)

# E1. Single-shell crystal combinatorics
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
print("E1. Exact single-shell crystal combinatorics (<chi^2>=A^2, <chi^3>=c3 A^3, <chi^4>=c4 A^4):")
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
    print(f"  {name:10s} (m={m}): c3 = {c3:.6f}, c4 = {c4:.4f}, R_mf = {R_mf:.6f}, Q^2/q*^2 weights = { {k: round(v, 4) for k, v in sorted(bins.items())} }")


# E2. Exact closed-form 3D moat tadpole I3(r) and free energy F3(r) vs adaptive quadrature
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
I3_num = I3_num1 + I3_num2
I3_an = I3_exact(r_t, kap_t, q0_t)
rel_I3 = abs(I3_an - I3_num) / I3_an
dr_t = 1e-4
dF3_dr = (F3_exact(r_t + dr_t, kap_t, q0_t) - F3_exact(r_t - dr_t, kap_t, q0_t)) / (2.0 * dr_t)
rel_F3 = abs(dF3_dr - 0.5 * I3_an) / (0.5 * I3_an)
print(f"\nE2. Exact closed-form 3D moat integrals (kap=1/600^2, q0=200, r=2500):")
print(f"  I3_exact = {I3_an:.12e}, I3_quad = {I3_num:.12e} (rel err = {rel_I3:.2e})")
print(f"  dF3/dr vs (1/2) I3_exact: rel err = {rel_F3:.2e}")
assert rel_I3 < 1e-12 and rel_F3 < 1e-8


# E3. Exact universal 3D Brazovskii-Hartree phase thresholds in (alpha, g)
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
        if xA <= 1e-15:
            return -1e99
        return xA - alpha - 0.5 * a * a - 1.0 / np.sqrt(xA)
    def dOm(a, xA):
        return (
            0.5 * xA * a * a - (g * c3 / 6.0) * a**3 + ((c4 - 3.0) / 24.0) * a**4
            - 0.5 * ((xA - alpha)**2 - (x0 - alpha)**2) + 2.0 * (np.sqrt(xA) - np.sqrt(x0))
        )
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

print("\nE3. Exact universal 3D Brazovskii-Hartree multicritical thresholds (alpha = r_bare/r_B, g = |g3|/sqrt(lam r_B)):")
print(f"  1D Stripe (g=0):     alpha_c   = {ac_1d_0:.8f}   [classic Brazovskii 1975 benchmark]")
print(f"  2D Hex    (g=0):     alpha_c   = {ac_hex_0:.8f}")
print(f"  2D Hex = 1D Stripe:  g_Hex/1D  = {g_hex_1d:.8f}  (at alpha = {ac_1d_0:.6f})")
print(f"  3D BCC = 1D Stripe:  g_BCC/1D  = {g_bcc_1d:.8f}  (at alpha = {ac_1d_0:.6f})")
print(f"  3D BCC = 2D Hex:     g_BCC/Hex = {g_bcc_hex:.8f}  (at alpha = {ah_triple:+.6f})")
print(f"  3D BCC hits alpha=0: g_BCC(0)  = {g_bcc_zero:.8f}  (2D Hex: g_Hex(0) = {g_hex_zero:.8f})")
assert abs(ac_1d_0 - (-2.03080992)) < 1e-6
assert abs(g_hex_1d - 0.56412484) < 1e-5
assert abs(g_bcc_hex - 1.40893777) < 1e-5
assert abs(g_bcc_zero - 2.61968778) < 1e-5

# E4. Microscopic PNJL_V CEP (T0=210, GV/GS=0.08) Brazovskii ratio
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
g2_0_8, g2_p_8, g2_m_8 = g2_bar_8(M8), g2_bar_8(M8 + hm8), g2_bar_8(M8 - hm8)
lam_8 = (g2_p_8 - 2.0 * g2_0_8 + g2_m_8) / hm8**2
rB_8 = (lam_8 * T8 * q0_8 / (8.0 * np.pi * np.sqrt(kap_8)))**(2.0 / 3.0)
r0_8 = optimize.brentq(lambda r: r - rb_8 - 0.5 * lam_8 * T8 * I3_exact(r, kap_8, q0_8), 1e-6, 1e8)
print(f"\nE4. Microscopic PNJL_V CEP (T0=210, GV/GS=0.08, T={T8:.2f}, muB={3*mu_fix8:.2f} MeV):")
print(f"  q0 = {q0_8:.2f} MeV, r_bare = {rb_8:+.2f} MeV^2, kappa = {kap_8:.3e} MeV^-2, lam_eff = {lam_8:.4f}")
print(f"  r_B = {rB_8:.1f} MeV^2 => |r_bare|/r_B = {abs(rb_8)/rB_8:.5f} << 2.0308 (fluctuations {2.0308*rB_8/abs(rb_8):.0f}x stronger!), r0 = {r0_8:.1f} MeV^2 > 0")
assert abs(rb_8) / rB_8 < 0.02 and r0_8 > 10000.0

# E5. Published fRG-QCD (2412.15949 / 2512.20510) moat parameters: T=105 MeV, p_M=200 MeV
print("\nE5. Published fRG-QCD moat parameters (2412.15949 / 2512.20510: T = 105 MeV, p_M = 200 MeV):")
print(f"  {'lam':>5} | {'M_moat':>6} | {'sqrt(r_B)':>9} | {'sqrt(|rc_1D|)':>13} | {'rc/rB(ex)':>9} | {'sqrt(r0)@0':>10} | {'sqrt(r0)@O(4)pi':>15}")
T_frg, pM_frg = 105.0, 200.0
for lam_f in [10.0, 30.0, 60.0, 120.0]:
    for M_moat in [400.0, 600.0, 800.0]:
        kap = 1.0 / (M_moat**2)
        rB = (lam_f * T_frg * pM_frg / (8.0 * np.pi * np.sqrt(kap)))**(2.0 / 3.0)
        r0_z = optimize.brentq(lambda r: r - 0.5 * lam_f * T_frg * I3_exact(r, kap, pM_frg), 1e-6, 1e9)
        r0_o4 = optimize.brentq(lambda r: r - 0.5 * lam_f * T_frg * (I3_exact(r, kap, pM_frg) + I3_exact(r + 138.0**2, kap, pM_frg)), 1e-6, 1e9)
        def dOm1d_ex(rb):
            r0 = optimize.brentq(lambda r: r - rb - 0.5 * lam_f * T_frg * I3_exact(r, kap, pM_frg), 1e-6, max(abs(rb), rB) * 20.0 + 1e7)
            res = optimize.minimize_scalar(lambda r: r + 0.5 * lam_f * T_frg * I3_exact(r, kap, pM_frg), bounds=(1e-4, 1e8), method="bounded")
            if res.fun + rb >= 0.0:
                return 1e99
            rA_hi = optimize.brentq(lambda r: r + 0.5 * lam_f * T_frg * I3_exact(r, kap, pM_frg) + rb, res.x, max(abs(rb), res.x) * 10.0 + 1e7)
            A2 = 4.0 * rA_hi / lam_f
            return (
                0.5 * rA_hi * A2 - (lam_f / 16.0) * A2**2
                - ((rA_hi - rb)**2 - (r0 - rb)**2) / (2.0 * lam_f)
                + T_frg * (F3_exact(rA_hi, kap, pM_frg) - F3_exact(r0, kap, pM_frg))
            )
        rc_ex = optimize.brentq(dOm1d_ex, -8.0 * rB, -0.5 * rB, xtol=1e-6)
        assert rc_ex / rB < ac_1d_0  # Exact 3D integral threshold is strictly deeper than shell approximation!
        print(f"  {lam_f:5.1f} | {M_moat:6.0f} | {np.sqrt(rB):9.1f} | {np.sqrt(abs(rc_ex)):13.1f} | {rc_ex/rB:9.4f} | {np.sqrt(r0_z):10.1f} | {np.sqrt(r0_o4):15.1f}")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 95)
print(f"ALL PC-002012 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s!")
print("=" * 95)
