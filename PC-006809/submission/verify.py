#!/usr/bin/env python3
"""
Independent computational verification script for PC-006809 (Revision Round 2):
"Dose-efficient atomic-resolution electron microscopy of one cryogenic macromolecule"

Verifies:
  1. Published benchmark reproductions:
     - Relativistic electron kinematics & interaction constant sigma_E at 300 keV and 100 keV
     - International Tables Vol. C Cromer-Mann -> Mott-Bethe atomic scattering amplitudes
       and Peet-Henderson-Russo (2019) ratio sigma_el,C(100 keV)/sigma_el,C(300 keV) = 2.01
     - Grant & Grigorieff (2015) critical exposure N_c(f) = 0.245 f^-1.665 + 2.81 e-/A^2
     - Rosenthal & Henderson (2003) FSC_1/2 = 0.143 <=> SNR_3D = 1/3, C_ref = 0.500
     - Koppell et al. (2022) single-lossy-phase limit xi_QL = 4*eta/(1-eta)^2
     - Wildfeuer (2026) universal uniform multi-pass ceiling h(x_opt) = 0.6476 at x_opt = 1.5936
  2. Mathematical theorem checks on exact finite-dimensional density matrices & Kraus channels:
     - Theorem 1: Multi-parameter Loewner QFIM bound F_Q <= 4 diag(eta_j m_bar_j / (1-eta_j)^2)
       for 1-pass, multi-pass adaptive combs, and 2-electron entangled probes
     - Theorem 2: Cauchy-Schwarz spatially adaptive exposure bound (local vs. global budget)
     - Theorem 3: Recorded-inelastic harmonic-mean theorem H_w(k) vs. unconstrained Hermitian
       gauge minimization AND 2-electron entangled test confirming additivity under beta = 0
     - Theorem 3b: Zero phase-amplitude QFI cross-term & direct inelastic-amplitude upper bound
     - Exact finite-dimensional brute-force density-matrix verification of the multi-pass
       physical momentum-aperture recurrence (2D 6x6 lattice, exact SLD QFI to < 1e-7)
     - Exact multi-parameter SLD non-commutativity ([L_a, L_b] != 0 on full-rank rho_m(0)),
       vanishing Uhlmann curvature, arbitrary single-copy rank-1 POVM optimization on M=8 ring,
       and exact 2D 6x6 brute-force verification of diagonal multi-parameter CFIM for
       inversion-symmetric radial Fourier filters T(|p|)
  3. Physical cryo-EM inelastic scattering models:
     - Separate calibrated Extended-Drude + Bethe-ridge ELFs for vitreous ice and protein
     - Independent Lenz (1954) atomic incoherent-scattering kernel with exact fractional
       differences against Extended-Drude ELF across d = 1.0..3.0 A at 300 keV and 100 keV
  4. Passive multi-pass recorded-inelastic single-frequency SLD QFI vs. strictly k-independent
     simultaneous broadband readouts & physical intracavity aperture audit:
     - Single-frequency SLD QFI (individually optimal m and fixed m=58)
     - Analytical L^1 upper bound on any single-channel pure Fourier phase plate
     - Orientation-independent (|k|-tuned) step ZPC + post-cavity aperture
     - Strictly k-independent (fixed m, fixed optics, diagonal multi-parameter CFIM)
       step ZPC + aperture and lossless continuous radial phase plate chi(|p|)
     - Exact 2D physical intracavity momentum apertures (disk |p|<=0.70k, wide disk,
       isotropic disk+ring, 1-k 3-window, 1-k QND p mod k) and cumulative energy-loss slit
  5. Full 3D atomic-resolution single-copy exclusion bounds for BOTH Extended-Drude ELF AND
     Lenz (1954) kernels across all geometries (30 nm & 20 nm flat slabs under isotropic tilt,
     20 nm +-60 deg slab ignoring missing wedge, 20 nm spherical droplet, 100 keV, bare protein),
     plus exact threshold ice thicknesses t_*(ELF) and t_*(Lenz) where SNR_3D = 1/3
  6. Single carbon atom oracle bounds (ELF & Lenz) & 3D structural mutual information capacity
  7. Critical optical-depth boundary tau_max(d, B) (ELF & Lenz) & 100 keV vs 300 keV reversal

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""
import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar

t0_wall = time.time()

# =============================================================================
# 0. Fundamental Physical Constants (CODATA 2018)
# =============================================================================
M_E_C2_EV = 510998.950          # Electron rest energy [eV]
HC_EV_A = 12398.41984           # h*c [eV * A]
HBAR_C_EV_A = HC_EV_A / (2.0 * np.pi)
A0_A = 0.5291772109             # Bohr radius [A]
RY_EV = 13.60569312             # Rydberg energy [eV]
HBAR2_OVER_2ME = RY_EV * A0_A**2  # 3.809982 eV * A^2
N_A = 6.02214076e23             # Avogadro constant [mol^-1]
H2_OVER_2PI_ME_E = 47.87801     # h^2 / (2*pi*m_0*e) [V * A^2]


def beam_params(E_keV: float) -> dict:
    E_eV = E_keV * 1e3
    gamma = 1.0 + E_eV / M_E_C2_EV
    beta = np.sqrt(1.0 - 1.0 / gamma**2)
    pc_eV = np.sqrt(E_eV * (E_eV + 2.0 * M_E_C2_EV))
    lam_A = HC_EV_A / pc_eV
    k0 = 2.0 * np.pi / lam_A
    sigma_E_A = 2.0 * np.pi * (gamma * M_E_C2_EV) * lam_A / (HC_EV_A**2)  # rad / (V * A)
    hbar_v = HBAR_C_EV_A * beta
    m0v2 = M_E_C2_EV * beta**2
    return dict(
        E_keV=E_keV, gamma=gamma, beta=beta, lam_A=lam_A, k0=k0,
        sigma_E_A=sigma_E_A, sigma_E_nm=sigma_E_A * 10.0,
        hbar_v=hbar_v, m0v2=m0v2,
    )


# =============================================================================
# 1. Exact Published Benchmarks & Limiting Cases
# =============================================================================
print("=" * 95)
print("PART 1: PUBLISHED BENCHMARKS & RELATIVISTIC ATOMIC SCATTERING VERIFICATION")
print("=" * 95)

bp300 = beam_params(300.0)
bp100 = beam_params(100.0)
print(f"300 keV: gamma={bp300['gamma']:.6f}, beta={bp300['beta']:.6f}, "
      f"lambda={bp300['lam_A']:.6f} A, sigma_E={bp300['sigma_E_nm']*1e3:.4f}e-3 rad/(V*nm), "
      f"hbar*v={bp300['hbar_v']:.2f} eV*A")
print(f"100 keV: gamma={bp100['gamma']:.6f}, beta={bp100['beta']:.6f}, "
      f"lambda={bp100['lam_A']:.6f} A, sigma_E={bp100['sigma_E_nm']*1e3:.4f}e-3 rad/(V*nm), "
      f"hbar*v={bp100['hbar_v']:.2f} eV*A")
assert abs(bp300['sigma_E_nm'] - 6.526e-3) < 2e-5
assert abs(bp100['sigma_E_nm'] - 9.244e-3) < 2e-5

# Wildfeuer (2026, arXiv:2608.25534) universal ceiling h(x) = x^2 / (exp(x) - 1)
res_wf = minimize_scalar(lambda x: -(x**2) / np.expm1(x), bounds=(0.1, 5.0), method="bounded")
x_opt_wf = res_wf.x
h_opt_wf = -res_wf.fun
print(f"Wildfeuer (2026) universal uniform multi-pass ceiling: x_opt = {x_opt_wf:.6f}, h(x_opt) = {h_opt_wf:.6f}")
assert abs(x_opt_wf - 1.593624) < 1e-4
assert abs(h_opt_wf - 0.647610) < 1e-4

# Rosenthal & Henderson (2003) FSC_1/2 = SNR / (SNR + 2) & C_ref = sqrt(SNR / (1 + SNR))
for snr_v, fsc_exp, cref_exp in [(1.0 / 3.0, 1.0 / 7.0, 0.5), (2.0, 0.5, np.sqrt(2.0 / 3.0))]:
    fsc_v = snr_v / (snr_v + 2.0)
    cref_v = np.sqrt(snr_v / (1.0 + snr_v))
    assert abs(fsc_v - fsc_exp) < 1e-12
    assert abs(cref_v - cref_exp) < 1e-12
    assert abs(cref_v - np.sqrt(2.0 * fsc_v / (1.0 + fsc_v))) < 1e-12
print("Rosenthal-Henderson (2003) identities verified: FSC_1/2=0.1429 <=> SNR_3D=0.3333, C_ref=0.5000.")

# Grant & Grigorieff (2015, eLife 4:e06980) critical exposure at 300 keV:
def D_c_GG2015(d_A: float, E_keV: float = 300.0) -> float:
    Dc_300 = 0.245 * (d_A ** 1.665) + 2.81
    if E_keV == 300.0:
        return Dc_300
    if E_keV == 100.0:
        return Dc_300 / 1.57  # Peet, Henderson, Russo (2019) measured 1.57x damage ratio
    raise ValueError(f"Unsupported E_keV={E_keV}")

print("Grant & Grigorieff (2015) 300 keV critical exposure N_c(d): "
      + ", ".join(f"d={d:.1f}A -> {D_c_GG2015(d):.2f} e-/A^2" for d in [3.0, 2.5, 2.0, 1.5]))

# International Tables for Crystallography Vol. C Cromer-Mann coefficients (Table 6.1.1.4)
CROMER_MANN = {
    'C': (6, [2.31000, 1.02000, 1.58860, 0.865000], [20.8439, 10.2075, 0.568700, 51.6512]),
    'N': (7, [12.2126, 3.13220, 2.01250, 1.166300], [0.00570, 9.89330, 28.99750, 0.58260]),
    'O': (8, [3.04850, 2.28680, 1.54630, 0.867000], [13.2771, 5.70110, 0.323900, 32.9089]),
    'H': (1, [0.489918, 0.262003, 0.196767, 0.049879], [20.6593, 7.74039, 49.5519, 2.20159]),
}


def fe_mott_bethe(elem: str, k_Ainv):
    """Non-relativistic Born electron scattering amplitude f_e^(0)(k) [A], k = 4*pi*s."""
    _, a, b = CROMER_MANN[elem]
    k = np.asarray(k_Ainv, dtype=float)
    s2 = (k / (4.0 * np.pi)) ** 2
    num = np.zeros_like(s2, dtype=float)
    for ai, bi in zip(a, b):
        x = bi * s2
        ratio = np.where(s2 > 1e-12, -np.expm1(-x) / np.where(s2 > 1e-12, s2, 1.0), bi)
        num += ai * ratio
    return num / (8.0 * np.pi**2 * A0_A)


k_check = np.geomspace(1e-4, 40.0, 2000)
sig_el = {}
for E, bp in [(300.0, bp300), (100.0, bp100)]:
    for el in ['C', 'N', 'O', 'H']:
        phi_k = bp['gamma'] * bp['lam_A'] * fe_mott_bethe(el, k_check)
        sig_el[(E, el)] = np.trapezoid((phi_k**2) * k_check / (2.0 * np.pi), k_check)

sig_H_exact_300 = (7.0 / (12.0 * np.pi)) * (bp300['gamma'] * bp300['lam_A']) ** 2
assert abs(sig_el[(300.0, 'H')] / sig_H_exact_300 - 1.0) < 0.015
ratio_100_300_C = sig_el[(100.0, 'C')] / sig_el[(300.0, 'C')]
print(f"Mott-Bethe Carbon: f_e(0)={fe_mott_bethe('C', 0.0):.3f} A, "
      f"sigma_el,C(300 keV)={sig_el[(300.0, 'C')]*1e3:.3f}e-3 A^2, "
      f"sigma_el,C(100 keV)={sig_el[(100.0, 'C')]*1e3:.3f}e-3 A^2, "
      f"ratio 100/300 = {ratio_100_300_C:.4f} (Peet et al. 2019 measured: 2.01)")
assert abs(ratio_100_300_C - 2.01) < 0.01

# Empirical protein (H50 C30 N9 O10, rho=1.35 g/cm^3, M_unit=696.8 Da, 49 heavy atoms) & vitreous ice (rho=0.93 g/cm^3)
RHO_PROT = 1.35
RHO_ICE = 0.93
N_UNIT = RHO_PROT / 696.8 * N_A * 1e-24
PROT_DENS = {'H': 50 * N_UNIT, 'C': 30 * N_UNIT, 'N': 9 * N_UNIT, 'O': 10 * N_UNIT}
N_HEAVY = sum(PROT_DENS[el] for el in ['C', 'N', 'O'])
N_H2O = RHO_ICE / 18.015 * N_A * 1e-24
V0_PROT = sum(PROT_DENS[el] * H2_OVER_2PI_ME_E * fe_mott_bethe(el, 0.0) for el in ['H', 'C', 'N', 'O'])
V0_ICE = N_H2O * H2_OVER_2PI_ME_E * (fe_mott_bethe('O', 0.0) + 2.0 * fe_mott_bethe('H', 0.0))
M_BENCH_DA = 1.0e5  # 100 kDa globular protein
V_PROT_A3 = (M_BENCH_DA / (RHO_PROT * N_A)) * 1e24
D_PROT_A = (6.0 * V_PROT_A3 / np.pi) ** (1.0 / 3.0)
D_PROT_NM = D_PROT_A / 10.0
print(f"100 kDa protein (rho=1.35 g/cm^3): V_p={V_PROT_A3:.0f} A^3, D_p={D_PROT_NM:.2f} nm, "
      f"n_heavy={N_HEAVY:.5f} /A^3 ({1.0/N_HEAVY:.2f} A^3/heavy atom), "
      f"IASA V0_prot={V0_PROT:.2f} V, V0_ice={V0_ICE:.2f} V")


# =============================================================================
# 2. Exact Finite-Dimensional Verification of Theorems 1-3b, Aperture Recurrence,
#    Multi-Parameter SLD Incompatibility, & Radial-Filter CFIM Diagonality
# =============================================================================
print("\n" + "=" * 95)
print("PART 2: EXACT FINITE-DIMENSIONAL THEOREMS, APERTURE RECURRENCE & SLD INCOMPATIBILITY")
print("=" * 95)
rng = np.random.default_rng(2026)


def exact_sld_qfim(rho: np.ndarray, drho_list: list, tol: float = 1e-12) -> np.ndarray:
    vals, vecs = np.linalg.eigh(rho)
    vals = np.maximum(vals, 0.0)
    K = len(drho_list)
    F = np.zeros((K, K), dtype=float)
    D_eig = [vecs.conj().T @ d @ vecs for d in drho_list]
    denom = vals[:, None] + vals[None, :]
    mask = denom > tol
    for a in range(K):
        for b in range(a, K):
            num = np.real(D_eig[a] * D_eig[b].T)
            val = 2.0 * np.sum(np.where(mask, num / np.where(mask, denom, 1.0), 0.0))
            F[a, b] = F[b, a] = val
    return F


# --- Theorem 1a: Multi-parameter adaptive multi-pass comb (K=3 pixels + reference) ---
etas_t1 = np.array([0.85, 0.90, 0.95])
K_t1 = len(etas_t1)
dim_s = K_t1 + 1
for m_p in [1, 4, 8]:
    phis_t1 = rng.uniform(0, 2 * np.pi, size=K_t1)
    Us = [np.linalg.qr(rng.normal(size=(dim_s, dim_s)) + 1j * rng.normal(size=(dim_s, dim_s)))[0]
          for _ in range(m_p)]
    psi_in = rng.normal(size=dim_s) + 1j * rng.normal(size=dim_s)
    psi_in /= np.linalg.norm(psi_in)

    def evolve_comb(ph):
        psi = psi_in.copy()
        m_bar = np.zeros(K_t1)
        p_lost = []
        for r_step in range(m_p):
            for j in range(K_t1):
                pl = (1.0 - etas_t1[j]) * np.abs(psi[j + 1]) ** 2
                m_bar[j] += pl
                p_lost.append(pl)
            psi_n = psi.copy()
            for j in range(K_t1):
                psi_n[j + 1] *= np.sqrt(etas_t1[j]) * np.exp(1j * ph[j])
            psi = Us[r_step] @ psi_n
        return psi, np.array(p_lost), m_bar

    _, p0_l, m_bar_t1 = evolve_comb(phis_t1)
    dim_tot = dim_s + len(p0_l)

    def rho_comb(ph):
        ps, pl, _ = evolve_comb(ph)
        rho = np.zeros((dim_tot, dim_tot), dtype=complex)
        rho[:dim_s, :dim_s] = np.outer(ps, ps.conj())
        for idx, val in enumerate(pl):
            rho[dim_s + idx, dim_s + idx] = val
        return rho

    eps = 1e-6
    drhos = [(rho_comb(phis_t1 + eps * np.eye(K_t1)[j]) - rho_comb(phis_t1 - eps * np.eye(K_t1)[j])) / (2 * eps)
             for j in range(K_t1)]
    F_t1 = exact_sld_qfim(rho_comb(phis_t1), drhos)
    D_t1 = np.diag(4.0 * etas_t1 / (1.0 - etas_t1) ** 2 * m_bar_t1)
    min_eig = np.linalg.eigvalsh(D_t1 - F_t1).min()
    assert min_eig > -1e-7
    print(f"Theorem 1 ({m_p}-pass adaptive comb, K=3): min eig(D - F_Q) = {min_eig:.4e} >= 0  [PASS]")

# --- Theorem 1b: 2-particle entangled state across K=2 lossy pixels + lossless ref ---
etas_2p = np.array([0.85, 0.92])
phis_2p = np.array([0.7, 1.3])
for stat_label, psi2 in [
    ("2-particle symmetric NOON-like", np.array([1, 0, 0, 0, 1, 0, 0, 0, 1], dtype=complex) / np.sqrt(3.0)),
    ("2-fermion antisymmetric", np.array([0, 1, 1, -1, 0, 1, -1, -1, 0], dtype=complex) / np.sqrt(6.0)),
]:
    def kraus_1p(ph):
        K0 = np.zeros((5, 3), dtype=complex)
        K0[0, 0] = 1.0
        K0[1, 1] = np.sqrt(etas_2p[0]) * np.exp(1j * ph[0])
        K0[2, 2] = np.sqrt(etas_2p[1]) * np.exp(1j * ph[1])
        K1 = np.zeros((5, 3), dtype=complex); K1[3, 1] = np.sqrt(1.0 - etas_2p[0])
        K2 = np.zeros((5, 3), dtype=complex); K2[4, 2] = np.sqrt(1.0 - etas_2p[1])
        return [K0, K1, K2]

    def rho_2p(ph):
        Ks = kraus_1p(ph)
        rho = np.zeros((25, 25), dtype=complex)
        for Ka in Ks:
            for Kb in Ks:
                v = np.kron(Ka, Kb) @ psi2
                rho += np.outer(v, v.conj())
        return rho

    eps = 1e-6
    dr2 = [(rho_2p(phis_2p + eps * np.eye(2)[j]) - rho_2p(phis_2p - eps * np.eye(2)[j])) / (2 * eps) for j in range(2)]
    F_2p = exact_sld_qfim(rho_2p(phis_2p), dr2)
    P1 = np.diag([0.0, 1.0, 0.0]); P2 = np.diag([0.0, 0.0, 1.0]); I3 = np.eye(3)
    n1_exp = np.real(psi2.conj() @ (np.kron(P1, I3) + np.kron(I3, P1)) @ psi2)
    n2_exp = np.real(psi2.conj() @ (np.kron(P2, I3) + np.kron(I3, P2)) @ psi2)
    mbar_2p = np.array([(1.0 - etas_2p[0]) * n1_exp, (1.0 - etas_2p[1]) * n2_exp])
    D_2p = np.diag(4.0 * etas_2p / (1.0 - etas_2p) ** 2 * mbar_2p)
    me_2p = np.linalg.eigvalsh(D_2p - F_2p).min()
    assert me_2p > -1e-7
    print(f"Theorem 1 ({stat_label}): min eig(D - F_Q) = {me_2p:.4e} >= 0  [PASS]")

# --- Theorem 2: Cauchy-Schwarz spatial adaptivity gain for a spherical 100 kDa protein in 20 nm ice ---
R_p = D_PROT_NM / 2.0
r_grid = np.linspace(0.0, R_p, 1000)
t_p_r = 2.0 * np.sqrt(np.maximum(R_p**2 - r_grid**2, 0.0))
t_ice_r = 20.0 - t_p_r
tau_r = t_p_r / 150.0 + t_ice_r / 300.0
eta_r = np.exp(-tau_r)
g_r = (1.0 - eta_r) / np.sqrt(eta_r)
area_w = 2.0 * np.pi * r_grid / (np.pi * R_p**2)
G_adapt_interior = np.trapezoid(area_w * g_r**2, r_grid) / (np.trapezoid(area_w * g_r, r_grid) ** 2)
print(f"Theorem 2 (Cauchy-Schwarz global-budget adaptivity inside 100 kDa sphere in 20 nm ice): "
      f"G_adapt = {G_adapt_interior:.5f} (+{(G_adapt_interior - 1.0)*100:.2f}%; 1.000x under local cap)")
assert G_adapt_interior < 1.01

# --- Theorem 3: Exact harmonic-mean optimality vs constrained nullspace Hermitian opt + 2-electron test ---
M8 = 8
k8 = 2
eta8 = 0.85
gam8 = 1.0 - eta8
q8 = np.arange(M8)
q8s = np.where(q8 <= M8 // 2, q8, q8 - M8)
w8 = 1.0 / (q8s**2 + 0.3**2)
w8 = gam8 * w8 / np.sum(w8)
H_w8 = np.sum(2.0 * w8 * np.roll(w8, -k8) / np.maximum(w8 + np.roll(w8, -k8), 1e-30))
alpha_bar_exact = 0.5 * (1.0 - H_w8) / H_w8

x8 = np.arange(M8)
g8 = np.cos(2.0 * np.pi * k8 * x8 / M8)
K0_8 = np.sqrt(eta8) * np.eye(M8, dtype=complex)
Kq_8 = [np.sqrt(w8[q]) * np.diag(np.exp(-1j * 2 * np.pi * q * x8 / M8)) for q in range(M8)]
dK0_8 = 1j * np.diag(g8) @ K0_8
dKq_8 = [1j * np.diag(g8) @ Kq_8[q] for q in range(M8)]

NK8 = M8 + 1
K_all_8 = [np.vstack([K0_8, np.zeros((M8, M8), dtype=complex)])] + [
    np.vstack([np.zeros((M8, M8), dtype=complex), Kq_8[q]]) for q in range(M8)
]
dK_all_8 = [np.vstack([dK0_8, np.zeros((M8, M8), dtype=complex)])] + [
    np.vstack([np.zeros((M8, M8), dtype=complex), dKq_8[q]]) for q in range(M8)
]

E_herm_8 = []
for a in range(NK8):
    E = np.zeros((NK8, NK8), dtype=complex)
    E[a, a] = 1.0
    E_herm_8.append(E)
for a in range(NK8):
    for b in range(a + 1, NK8):
        Er = np.zeros((NK8, NK8), dtype=complex)
        Er[a, b] = Er[b, a] = 1.0
        E_herm_8.append(Er)
        Ei = np.zeros((NK8, NK8), dtype=complex)
        Ei[a, b] = 1j
        Ei[b, a] = -1j
        E_herm_8.append(Ei)
n_h8 = len(E_herm_8)
assert n_h8 == NK8 * NK8


def vec_to_H8(u):
    return np.tensordot(u, E_herm_8, axes=(0, 0))


def eval_ab_full(H_mat):
    td = [dK_all_8[mu] - 1j * sum(H_mat[mu, nu] * K_all_8[nu] for nu in range(NK8)) for mu in range(NK8)]
    beta = 1j * sum(td[mu].conj().T @ K_all_8[mu] for mu in range(NK8))
    alpha = sum(td[mu].conj().T @ td[mu] for mu in range(NK8))
    return np.real(np.diag(alpha)), beta


H_ana = np.zeros((NK8, NK8), dtype=complex)
for q in range(M8):
    qp = (q + k8) % M8
    cq = (1.0 / H_w8) * np.sqrt(w8[q] * w8[qp]) / (w8[q] + w8[qp])
    H_ana[1 + qp, 1 + q] += cq
    H_ana[1 + q, 1 + qp] += cq

a_ana, b_ana = eval_ab_full(H_ana)
assert np.linalg.norm(b_ana) < 1e-13
assert abs(np.mean(a_ana) - alpha_bar_exact) < 1e-13

beta0_8 = 1j * sum(dK_all_8[mu].conj().T @ K_all_8[mu] for mu in range(NK8))
b_vec_8 = -np.concatenate([np.real(beta0_8).ravel(), np.imag(beta0_8).ravel()])
A_lin_8 = np.zeros((2 * M8 * M8, n_h8), dtype=float)
T0_8 = np.concatenate([dK_all_8[mu].ravel() for mu in range(NK8)])
MT_8 = np.zeros((len(T0_8), n_h8), dtype=complex)
for j, Ej in enumerate(E_herm_8):
    L_j = [-1j * sum(Ej[mu, nu] * K_all_8[nu] for nu in range(NK8)) for mu in range(NK8)]
    Bj = 1j * sum(L_j[mu].conj().T @ K_all_8[mu] for mu in range(NK8))
    A_lin_8[:, j] = np.concatenate([np.real(Bj).ravel(), np.imag(Bj).ravel()])
    MT_8[:, j] = np.concatenate([L_j[mu].ravel() for mu in range(NK8)])

U_s, s_s, Vt_s = np.linalg.svd(A_lin_8, full_matrices=True)
rank_8 = int(np.sum(s_s > 1e-12))
V_null_8 = Vt_s[rank_8:].T
u_part_8, _, _, _ = np.linalg.lstsq(A_lin_8, b_vec_8, rcond=None)
assert np.linalg.norm(A_lin_8 @ u_part_8 - b_vec_8) < 1e-13
assert np.linalg.norm(A_lin_8 @ V_null_8) < 1e-13


def obj_grad_null(z):
    u = u_part_8 + V_null_8 @ z
    T = T0_8 + MT_8 @ u
    val = float(np.sum(np.abs(T) ** 2)) / M8
    grad_u = (2.0 / M8) * np.real(MT_8.conj().T @ T)
    return val, V_null_8.T @ grad_u


z0_8 = rng.normal(scale=0.5, size=V_null_8.shape[1])
res_h = minimize(obj_grad_null, z0_8, method='L-BFGS-B', jac=True,
                 options={'ftol': 0.0, 'gtol': 1e-12, 'maxiter': 2000})
assert res_h.success
u_opt_8 = u_part_8 + V_null_8 @ res_h.x
H_opt_8 = vec_to_H8(u_opt_8)
a_opt, b_opt = eval_ab_full(H_opt_8)
assert np.linalg.norm(b_opt) < 1e-13
assert np.mean(a_opt) >= alpha_bar_exact - 1e-11
assert abs(np.mean(a_opt) - alpha_bar_exact) < 1e-10
assert np.max(np.abs(H_opt_8[0, 1:])) < 1e-7
print(f"Theorem 3 (M=8 lattice, k=2): H_ana ||beta||={np.linalg.norm(b_ana):.2e}, "
      f"mean(alpha)={np.mean(a_ana):.6f} == exact {alpha_bar_exact:.6f} "
      f"(nullspace L-BFGS-B: {np.mean(a_opt):.6f}, ||beta||={np.linalg.norm(b_opt):.2e}, "
      f"diff={np.mean(a_opt)-alpha_bar_exact:+.2e})  [PASS]")

# 2-electron entangled test on M=4 ring for Theorem 3
M4 = 4
k4 = 2
q4s = np.array([0, 1, -2, -1])
w4 = 1.0 / (q4s**2 + 0.3**2)
w4 = gam8 * w4 / np.sum(w4)
H_w4 = np.sum(2.0 * w4 * np.roll(w4, -k4) / (w4 + np.roll(w4, -k4)))
F_bound_2e = 4.0 * 2.0 * (1.0 - H_w4) / H_w4
psi2_r = np.zeros(M4 * M4, dtype=complex)
for x1 in [0, 2]:
    for x2 in [0, 2]:
        psi2_r[x1 * M4 + x2] = 0.5 / np.sqrt(2.0)
for x1 in [1, 3]:
    for x2 in [1, 3]:
        psi2_r[x1 * M4 + x2] = 0.5 / np.sqrt(2.0)
assert abs(np.linalg.norm(psi2_r) - 1.0) < 1e-12
g4 = np.cos(np.pi * np.arange(M4))


def rho_rec_2e(th):
    Uth = np.diag(np.exp(1j * th * g4))
    K0 = np.sqrt(eta8) * Uth
    Kqs = [np.sqrt(w4[q]) * np.diag(np.exp(-1j * 2 * np.pi * q * np.arange(M4) / M4)) @ Uth for q in range(M4)]
    blocks = []
    v = np.kron(K0, K0) @ psi2_r
    blocks.append(np.outer(v, v.conj()))
    for pair in [(0, 1), (1, 0)]:
        b = np.zeros((16, 16), dtype=complex)
        for Kq in Kqs:
            v = (np.kron(K0, Kq) if pair == (0, 1) else np.kron(Kq, K0)) @ psi2_r
            b += np.outer(v, v.conj())
        blocks.append(b)
    b = np.zeros((16, 16), dtype=complex)
    for Kq1 in Kqs:
        for Kq2 in Kqs:
            v = np.kron(Kq1, Kq2) @ psi2_r
            b += np.outer(v, v.conj())
    blocks.append(b)
    return blocks


b0 = rho_rec_2e(0.0)
bp_b = rho_rec_2e(1e-6)
bm_b = rho_rec_2e(-1e-6)
F_2e_rec = sum(exact_sld_qfim(b0[i], [(bp_b[i] - bm_b[i]) / 2e-6])[0, 0] for i in range(4))
assert F_2e_rec <= F_bound_2e + 1e-8
print(f"Theorem 3 (2-electron entangled probe on M=4 ring): exact F_Q = {F_2e_rec:.4f} <= bound {F_bound_2e:.4f}  [PASS]")

# --- Theorem 3b: Zero phase-amplitude QFI cross-term verification ---
def qfi_phase_amp(eta0, c_phi, c_gam):
    psi0 = np.array([np.sqrt(0.5), np.sqrt(0.5)], dtype=complex)
    def rho(th):
        gam = (1.0 - eta0) + c_gam * th
        et = 1.0 - gam
        ph = c_phi * th
        v0 = np.array([psi0[0], np.sqrt(et) * np.exp(1j * ph) * psi0[1], 0.0], dtype=complex)
        v1 = np.array([0.0, 0.0, np.sqrt(gam) * np.exp(1j * ph) * psi0[1]], dtype=complex)
        return np.outer(v0, v0.conj()) + np.outer(v1, v1.conj())
    eps = 1e-6
    return exact_sld_qfim(rho(0.0), [(rho(eps) - rho(-eps)) / (2 * eps)])[0, 0]

F_ph = qfi_phase_amp(0.9, 1.0, 0.0)
F_am = qfi_phase_amp(0.9, 0.0, 1.0)
F_bo = qfi_phase_amp(0.9, 1.0, 1.0)
assert abs(F_bo - (F_ph + F_am)) < 1e-9
print(f"Theorem 3b (phase-amplitude orthogonality): F(phase)={F_ph:.6f}, F(amp)={F_am:.6f}, "
      f"F(both)={F_bo:.6f}, diff={abs(F_bo - F_ph - F_am):.2e}  [PASS]")

# --- Exact finite-dimensional brute-force check of physical momentum-aperture recurrence (2D 6x6 lattice) ---
Nx_t, Ny_t, dk_t = 6, 6, 2
N2_t = Nx_t * Ny_t
qx_t = np.where(np.arange(Nx_t) <= Nx_t // 2, np.arange(Nx_t), np.arange(Nx_t) - Nx_t)
qy_t = np.where(np.arange(Ny_t) <= Ny_t // 2, np.arange(Ny_t), np.arange(Ny_t) - Ny_t)
QX_t, QY_t = np.meshgrid(qx_t, qy_t, indexing='ij')
QR_t = np.sqrt(QX_t**2 + QY_t**2)
p_in_t = 1.0 / (QX_t**2 + QY_t**2 + 0.5**2)
p_in_t /= np.sum(p_in_t)
p1_t = gam8 * p_in_t
p1_t[0, 0] += eta8
idx_t = [(ix, iy) for ix in range(Nx_t) for iy in range(Ny_t)]
F2_t = np.array([[np.exp(-1j * 2.0 * np.pi * (px * x / Nx_t + py * y / Ny_t)) / np.sqrt(N2_t)
                  for (x, y) in idx_t] for (px, py) in idx_t], dtype=complex)

for ap_name, mask_t in [
    ("disk |p|<=1", (QX_t**2 + QY_t**2) <= 1),
    ("3-window (0,+-k)", ((QX_t == 0) & (QY_t == 0)) | ((QX_t == 2) & (QY_t == 0)) | ((QX_t == -2) & (QY_t == 0))),
    ("passive (full)", np.ones((Nx_t, Ny_t), dtype=bool)),
]:
    Pi_t = np.diag(mask_t.ravel().astype(complex))
    def evolve_2d_bf(phi, m_p=4):
        U_pos = np.diag([np.exp(1j * phi * np.cos(2.0 * np.pi * dk_t * x / Nx_t)) for (x, y) in idx_t])
        U_mom = F2_t @ U_pos @ F2_t.conj().T
        rho = np.zeros((N2_t, N2_t), dtype=complex); rho[0, 0] = 1.0
        for _ in range(m_p):
            rho_u = U_mom @ rho @ U_mom.conj().T
            rho_k = np.zeros((N2_t, N2_t), dtype=complex)
            for qxi in range(Nx_t):
                for qyi in range(Ny_t):
                    w = p1_t[qxi, qyi]
                    if w > 0:
                        perm = [((px + qxi) % Nx_t) * Ny_t + ((py + qyi) % Ny_t) for (px, py) in idx_t]
                        rho_k += w * rho_u[np.ix_(perm, perm)]
            rho = Pi_t @ rho_k @ Pi_t
        return rho

    eps = 1e-6
    r0_t = evolve_2d_bf(0.0); rp_t = evolve_2d_bf(eps); rm_t = evolve_2d_bf(-eps)
    F_bf_t = exact_sld_qfim(r0_t, [(rp_t - rm_t) / (2 * eps)])[0, 0]

    p1_t_fft = np.fft.fft2(p1_t)
    lam_t = np.zeros((Nx_t, Ny_t)); lam_t[0, 0] = 1.0
    c_t = np.zeros((Nx_t, Ny_t))
    mf_t = mask_t.astype(float); mp_t = mf_t * np.roll(mf_t, -dk_t, axis=0)
    for _ in range(4):
        lam_pre = np.real(np.fft.ifft2(np.fft.fft2(lam_t) * p1_t_fft))
        c_pre = np.real(np.fft.ifft2(np.fft.fft2(c_t + lam_t - np.roll(lam_t, -dk_t, axis=0)) * p1_t_fft))
        lam_t = mf_t * lam_pre
        c_t = mp_t * c_pre
    den_t = lam_t + np.roll(lam_t, -dk_t, axis=0)
    F_rec_t = float(np.sum(np.where(den_t > 1e-15, (c_t**2) / np.where(den_t > 1e-15, den_t, 1.0), 0.0)))
    assert abs(F_bf_t - F_rec_t) < 1e-7
print("Physical momentum-aperture recurrence (2D 6x6 brute-force SLD QFI, disk/3-win/passive): diff < 1e-7  [PASS]")

# --- NEW (Request 2): Exact multi-parameter SLD non-commutativity & single-copy POVM incompatibility (M=8 ring) ---
m_inc = 10
p1_inc = 0.15 / (q8s**2 + 0.4**2); p1_inc = 0.15 * p1_inc / np.sum(p1_inc); p1_inc[0] += 0.85
Pm_inc = np.real(np.fft.ifft(np.fft.fft(p1_inc)**m_inc)); Pm_inc /= np.sum(Pm_inc)
rho_inc = np.diag(Pm_inc.astype(complex))
assert Pm_inc.min() > 1e-3  # strictly full-rank
F8_inc = np.array([[np.exp(-1j * 2.0 * np.pi * p * x / M8) / np.sqrt(M8) for x in x8] for p in range(M8)])
modes_inc = []
for km in [1, 2, 3, 4]:
    for kind in (["cos", "sin"] if km < 4 else ["cos"]):
        gm = np.cos(2.0 * np.pi * km * x8 / M8) if kind == "cos" else np.sin(2.0 * np.pi * km * x8 / M8)
        Gm = F8_inc @ np.diag(gm) @ F8_inc.conj().T
        dr = 1j * m_inc * (Gm @ rho_inc - rho_inc @ Gm)
        Lm = 2.0 * dr / (Pm_inc[:, None] + Pm_inc[None, :])
        assert np.linalg.norm(0.5 * (rho_inc @ Lm + Lm @ rho_inc) - dr) < 1e-12
        modes_inc.append((f"{kind}(k={km})", Lm, dr))

comm_11 = np.linalg.norm(modes_inc[0][1] @ modes_inc[1][1] - modes_inc[1][1] @ modes_inc[0][1])
comm_12 = np.linalg.norm(modes_inc[0][1] @ modes_inc[2][1] - modes_inc[2][1] @ modes_inc[0][1])
max_uhlmann = max(abs(np.imag(np.trace(rho_inc @ modes_inc[i][1] @ modes_inc[j][1])))
                  for i in range(len(modes_inc)) for j in range(i + 1, len(modes_inc)))
assert comm_11 > 50.0 and comm_12 > 100.0 and max_uhlmann < 1e-13

FQs_inc = np.array([np.real(np.trace(rho_inc @ Lm @ Lm)) for _, Lm, _ in modes_inc])
drhos_inc = [dr for _, _, dr in modes_inc]

def eval_and_grad_povm(Z_flat, mode_indices, K_out):
    N = M8
    wt = 1.0 / len(mode_indices)
    W = (Z_flat[:N * K_out] + 1j * Z_flat[N * K_out:]).reshape(N, K_out)
    S = W @ W.conj().T
    evals, evecs = np.linalg.eigh(S)
    inv_sqrt = evecs @ np.diag(1.0 / np.sqrt(evals)) @ evecs.conj().T
    Wo = inv_sqrt @ W
    rho_Wo = rho_inc @ Wo
    p = np.real(np.sum(Wo.conj() * rho_Wo, axis=0))
    p_safe = np.maximum(p, 1e-15)
    G = np.zeros_like(Wo)
    ratios = []
    for idx in mode_indices:
        D = drhos_inc[idx]
        D_Wo = D @ Wo
        dp = np.real(np.sum(Wo.conj() * D_Wo, axis=0))
        Fcl = float(np.sum((dp**2) / p_safe))
        ratios.append(Fcl / FQs_inc[idx])
        c1 = (wt / FQs_inc[idx]) * (2.0 * dp / p_safe)
        c2 = -(wt / FQs_inc[idx]) * ((dp / p_safe) ** 2)
        G += D_Wo * c1[None, :] + rho_Wo * c2[None, :]
    obj = float(np.mean(ratios))
    A_h = 0.5 * (W @ G.conj().T + G @ W.conj().T)
    A_eig = evecs.conj().T @ A_h @ evecs
    s_vals = np.sqrt(evals)
    L_mat = -1.0 / (s_vals[:, None] * s_vals[None, :] * (s_vals[:, None] + s_vals[None, :]))
    B = evecs @ (A_eig * L_mat) @ evecs.conj().T
    grad_W_star = inv_sqrt @ G + 2.0 * (B @ W)
    grad_flat = np.concatenate([2.0 * np.real(grad_W_star).ravel(), 2.0 * np.imag(grad_W_star).ravel()])
    return -obj, -grad_flat, np.array(ratios)

rng_povm = np.random.default_rng(123)
povm_scores = {}
for lab, idxs, kout in [
    ("1-mode cos(k=1)", [0], 8),
    ("2-mode cos+sin(k=1)", [0, 1], 16),
    ("2-mode cos(k=1)+cos(k=2)", [0, 2], 16),
    ("All 7 modes", list(range(7)), 32),
]:
    best_r = 0.0
    for _ in range(5):
        z0 = rng_povm.normal(size=2 * M8 * kout)
        res_p = minimize(lambda z: eval_and_grad_povm(z, idxs, kout)[:2], z0, jac=True, method='L-BFGS-B',
                         options={'maxiter': 600, 'ftol': 1e-12, 'gtol': 1e-9})
        _, _, r_v = eval_and_grad_povm(res_p.x, idxs, kout)
        best_r = max(best_r, float(np.mean(r_v)))
    povm_scores[lab] = best_r

assert abs(povm_scores["1-mode cos(k=1)"] - 1.0) < 1e-4
assert povm_scores["2-mode cos+sin(k=1)"] < 0.96
assert povm_scores["2-mode cos(k=1)+cos(k=2)"] < 0.95
assert povm_scores["All 7 modes"] < 0.74
print(f"SLD incompatibility (M=8 full-rank passive state, min P_m={Pm_inc.min():.4f}): "
      f"||[L_cos1,L_sin1]||_F={comm_11:.2f}, ||[L_cos1,L_cos2]||_F={comm_12:.2f}, "
      f"max Uhlmann={max_uhlmann:.2e}")
print(f"  Best arbitrary single-copy POVM mean(F_cl/F_Q): 1-mode={povm_scores['1-mode cos(k=1)']:.4f}, "
      f"cos+sin(k=1)={povm_scores['2-mode cos+sin(k=1)']:.4f}, "
      f"cos(k=1,2)={povm_scores['2-mode cos(k=1)+cos(k=2)']:.4f}, "
      f"all-7={povm_scores['All 7 modes']:.4f} < 1  [PASS]")

# --- NEW (Request 2): Exact 2D 6x6 brute-force verification of diagonal multi-parameter CFIM for radial T(|p|) ---
Pm_6bf = np.real(np.fft.ifft2(np.fft.fft2(p1_t)**6)); Pm_6bf /= np.sum(Pm_6bf)
A_6bf = np.where(QR_t <= 2.5, 1.0, 0.4)
chi_6bf = -0.8 * QR_t
T_6bf = (A_6bf * np.exp(1j * chi_6bf)).ravel()
rho_6bf = np.diag(Pm_6bf.ravel().astype(complex))
P0_6bf = np.real(np.diag(F2_t.conj().T @ np.diag(T_6bf) @ rho_6bf @ np.diag(T_6bf.conj()) @ F2_t))
k_list_6 = [((1, 0), 'cos'), ((1, 0), 'sin'), ((2, 0), 'cos'), ((2, 0), 'sin'),
            ((0, 1), 'cos'), ((0, 1), 'sin'), ((1, 1), 'cos'), ((1, 1), 'sin')]
dP_6 = []
for (kx, ky), kind in k_list_6:
    g6 = np.array([np.cos(2.0 * np.pi * (kx * x / Nx_t + ky * y / Ny_t)) if kind == 'cos'
                   else np.sin(2.0 * np.pi * (kx * x / Nx_t + ky * y / Ny_t)) for (x, y) in idx_t])
    Gm6 = F2_t @ np.diag(g6) @ F2_t.conj().T
    dr6 = 1j * 6.0 * (Gm6 @ rho_6bf - rho_6bf @ Gm6)
    dP_6.append(np.real(np.diag(F2_t.conj().T @ np.diag(T_6bf) @ dr6 @ np.diag(T_6bf.conj()) @ F2_t)))
CFIM_6 = np.array([[float(np.sum(dP_6[a] * dP_6[b] / P0_6bf)) for b in range(8)] for a in range(8)])
max_dP_abs = max(abs(float(np.sum(dP_6[a]))) for a in range(8))
max_off_6 = float(np.max(np.abs(CFIM_6 - np.diag(np.diag(CFIM_6)))))
B_6f = float(np.sum((A_6bf**2) * Pm_6bf))
max_cfim_err = 0.0
for a, ((kx, ky), _) in enumerate(k_list_6):
    Ap = np.roll(np.roll(A_6bf, -kx, axis=0), -ky, axis=1)
    chip = np.roll(np.roll(chi_6bf, -kx, axis=0), -ky, axis=1)
    Pmp = np.roll(np.roll(Pm_6bf, -kx, axis=0), -ky, axis=1)
    W6 = float(np.sum(A_6bf * Ap * np.sin(chi_6bf - chip) * (Pm_6bf - Pmp)))
    max_cfim_err = max(max_cfim_err, abs(CFIM_6[a, a] - 0.5 * (6.0**2) * (W6**2) / B_6f))
assert max_dP_abs < 1e-13 and max_off_6 < 1e-12 and max_cfim_err < 1e-12
print(f"Radial-filter multi-parameter CFIM (2D 6x6 brute-force, 8 modes): "
      f"max off-diag={max_off_6:.2e}, max|dP_abs|={max_dP_abs:.2e}, formula err={max_cfim_err:.2e}  [PASS]")


# =============================================================================
# 3. Physical Cryo-EM Inelastic Scattering Models (Ice & Protein ELF + Lenz 1954)
# =============================================================================
print("\n" + "=" * 95)
print("PART 3: CALIBRATED EXTENDED-DRUDE ELF & LENZ (1954) INELASTIC DECOHERENCE KERNELS")
print("=" * 95)

N_E_ICE = 10.0 * N_H2O
N_E_PROT = sum(PROT_DENS[el] * CROMER_MANN[el][0] for el in ['H', 'C', 'N', 'O'])
HW_P_ICE = np.sqrt(16.0 * np.pi * (RY_EV**2) * (A0_A**3) * N_E_ICE)
HW_P_PROT = np.sqrt(16.0 * np.pi * (RY_EV**2) * (A0_A**3) * N_E_PROT)

ICE_OSC = [
    (0.06,  13.5,   5.0,   7.5),
    (0.42,  21.4,  12.0,   7.5),
    (0.22,  34.0,  22.0,   7.5),
    (0.10,  75.0,  55.0,  12.6),
    (0.20, 620.0, 350.0, 532.0),  # O K-shell (2/10 electrons)
]
PROT_OSC = [
    (0.05,         14.0,   6.0,   7.0),
    (0.38,         23.0,  14.0,   7.0),
    (0.21,         37.0,  24.0,   7.0),
    (0.097,        80.0,  60.0,  12.0),
    (60.0 / 373.0, 340.0, 200.0, 285.0),  # C K-shell
    (18.0 / 373.0, 470.0, 260.0, 400.0),  # N K-shell
    (20.0 / 373.0, 620.0, 350.0, 532.0),  # O K-shell
]
assert abs(sum(x[0] for x in ICE_OSC) - 1.0) < 1e-12
assert abs(sum(x[0] for x in PROT_OSC) - 1.0) < 1e-3


def elf_drude(q_Ainv, w_eV, osc, hw_p):
    recoil = HBAR2_OVER_2ME * (q_Ainv**2)
    val = np.zeros_like(q_Ainv + w_eV, dtype=float)
    for f_j, E0, G, Eth in osc:
        Ej = E0 + recoil
        mask = w_eV >= Eth
        denom = (w_eV**2 - Ej**2) ** 2 + (G * w_eV) ** 2
        val += np.where(mask, (f_j * hw_p**2) * (G * w_eV) / denom, 0.0)
    return val


W_GRID = np.geomspace(7.0, 5000.0, 140)
DW_GRID = np.gradient(W_GRID)


def compute_elf_kernel(E_keV: float, osc, hw_p: float, k_vals: np.ndarray, label: str):
    bp = beam_params(E_keV)
    prefac = 1.0 / (np.pi**2 * A0_A * bp['m0v2'])
    q_rad = np.geomspace(1e-4, 40.0, 360)

    mu_tot = 0.0
    mu_core = 0.0
    E_num = 0.0
    for iw, w in enumerate(W_GRID):
        qz = w / bp['hbar_v']
        qt = np.sqrt(q_rad**2 + qz**2)
        dens = prefac * elf_drude(qt, w, osc, hw_p) / (qt**2)
        mw = np.trapezoid(2.0 * np.pi * q_rad * dens, q_rad) * DW_GRID[iw]
        mu_tot += mw
        E_num += w * mw
        if w >= 285.0:
            mu_core += mw
    imfp_nm = (1.0 / mu_tot) / 10.0

    q_int = np.geomspace(1e-4, 30.0, 180)
    phi_int = np.linspace(0.0, np.pi, 61)
    Q, PHI = np.meshgrid(q_int, phi_int, indexing='ij')

    def w_tot_fn(q_arr):
        res = np.zeros_like(q_arr, dtype=float)
        for iw, w in enumerate(W_GRID):
            qz = w / bp['hbar_v']
            qt = np.sqrt(q_arr**2 + qz**2)
            res += prefac * elf_drude(qt, w, osc, hw_p) / (qt**2) * DW_GRID[iw]
        return res

    fH_er = np.zeros(len(k_vals))
    fH_ei = np.zeros(len(k_vals))
    wt1 = w_tot_fn(Q)
    for ik, k in enumerate(k_vals):
        if k == 0.0:
            fH_er[ik] = fH_ei[ik] = 1.0
            continue
        Qp = np.sqrt(Q**2 + k**2 + 2.0 * Q * k * np.cos(PHI))
        H_er = 0.0
        for iw, w in enumerate(W_GRID):
            qz = w / bp['hbar_v']
            qt1 = np.sqrt(Q**2 + qz**2)
            qt2 = np.sqrt(Qp**2 + qz**2)
            w1 = prefac * elf_drude(qt1, w, osc, hw_p) / (qt1**2)
            w2 = prefac * elf_drude(qt2, w, osc, hw_p) / (qt2**2)
            hm = 2.0 * w1 * w2 / np.maximum(w1 + w2, 1e-300)
            H_er += np.trapezoid(q_int * (2.0 * np.trapezoid(hm, phi_int, axis=1)), q_int) * DW_GRID[iw]
        fH_er[ik] = H_er / mu_tot

        wt2 = w_tot_fn(Qp)
        hm_t = 2.0 * wt1 * wt2 / np.maximum(wt1 + wt2, 1e-300)
        fH_ei[ik] = np.trapezoid(q_int * (2.0 * np.trapezoid(hm_t, phi_int, axis=1)), q_int) / mu_tot

        assert 0.0 < fH_er[ik] <= fH_ei[ik] + 1e-6 <= 1.0 + 1e-6

    print(f"[{label:12s} @ {E_keV:3.0f} keV] IMFP={imfp_nm:5.1f} nm, <dE>={E_num/mu_tot:4.1f} eV, "
          f"core(>285eV)={100*mu_core/mu_tot:4.2f}%")
    return imfp_nm, mu_tot, fH_er, fH_ei, w_tot_fn


def compute_lenz_kernel(E_keV: float, k_vals: np.ndarray, a_lenz: float = 0.47, E_eff: float = 21.4):
    bp = beam_params(E_keV)
    qE = E_eff / bp['hbar_v']
    q_rad = np.geomspace(1e-4, 40.0, 400)
    w_lenz_fn = lambda q: (1.0 - 1.0 / (1.0 + (q * a_lenz) ** 2) ** 2) / (q**2 + qE**2) ** 2
    norm_lenz = np.trapezoid(2.0 * np.pi * q_rad * w_lenz_fn(q_rad), q_rad)
    q_int = np.geomspace(1e-4, 30.0, 180)
    phi_int = np.linspace(0.0, np.pi, 61)
    Q_m, PHI_m = np.meshgrid(q_int, phi_int, indexing='ij')
    wl1 = w_lenz_fn(Q_m) / norm_lenz
    fH = np.zeros(len(k_vals))
    for ik, k in enumerate(k_vals):
        if k == 0.0:
            fH[ik] = 1.0
            continue
        Qp = np.sqrt(Q_m**2 + k**2 + 2.0 * Q_m * k * np.cos(PHI_m))
        wl2 = w_lenz_fn(Qp) / norm_lenz
        hm_l = 2.0 * wl1 * wl2 / np.maximum(wl1 + wl2, 1e-300)
        fH[ik] = np.trapezoid(q_int * (2.0 * np.trapezoid(hm_l, phi_int, axis=1)), q_int)
    return fH


K_GRID = np.array([
    0.0, 0.1, 0.25, 0.5, 0.8, 1.2, 1.6,
    2.0 * np.pi / 3.0,   # idx 7: d = 3.0 A
    2.0 * np.pi / 2.5,   # idx 8: d = 2.5 A
    2.0 * np.pi / 2.0,   # idx 9: d = 2.0 A
    2.0 * np.pi / 1.5,   # idx 10: d = 1.5 A
    2.0 * np.pi / 1.0,   # idx 11: d = 1.0 A
])
assert np.all(np.diff(K_GRID) > 0)
IDX_D = {3.0: 7, 2.5: 8, 2.0: 9, 1.5: 10, 1.0: 11}

imfp_i300, mu_i300, fH_er_i300, fH_ei_i300, w_i300 = compute_elf_kernel(300.0, ICE_OSC, HW_P_ICE, K_GRID, "Vitreous Ice")
imfp_p300, mu_p300, fH_er_p300, fH_ei_p300, w_p300 = compute_elf_kernel(300.0, PROT_OSC, HW_P_PROT, K_GRID, "Protein")
imfp_i100, mu_i100, fH_er_i100, fH_ei_i100, w_i100 = compute_elf_kernel(100.0, ICE_OSC, HW_P_ICE, K_GRID, "Vitreous Ice")
imfp_p100, mu_p100, fH_er_p100, fH_ei_p100, w_p100 = compute_elf_kernel(100.0, PROT_OSC, HW_P_PROT, K_GRID, "Protein")
fH_lenz_300 = compute_lenz_kernel(300.0, K_GRID)
fH_lenz_100 = compute_lenz_kernel(100.0, K_GRID)

print("\nHarmonic-mean decoherence fraction f_H(k) = H_w(k)/gamma at 300 keV (with exact Lenz vs ELF deviations):")
print(f"  {'d(A)':>4} {'k(A^-1)':>7} | {'Ice Er':>7} {'Prot Er':>7} {'Ice Ei':>7} {'Lenz':>7} | "
      f"{'(L-I)/I':>8} {'(L-P)/P':>8} {'I/L':>6} {'P/L':>6} | {'Gain(Prot)':>10}")
for d in [3.0, 2.5, 2.0, 1.5, 1.0]:
    idx = IDX_D[d]
    k = K_GRID[idx]
    fi, fp, fei, fl = fH_er_i300[idx], fH_er_p300[idx], fH_ei_i300[idx], fH_lenz_300[idx]
    print(f"  {d:4.1f} {k:7.3f} | {fi:7.4f} {fp:7.4f} {fei:7.4f} {fl:7.4f} | "
          f"{100*(fl-fi)/fi:+7.1f}% {100*(fl-fp)/fp:+7.1f}% {fi/fl:6.3f} {fp/fl:6.3f} | {1.0/fp:9.2f}x")
assert abs((fH_lenz_300[IDX_D[3.0]] - fH_er_i300[IDX_D[3.0]]) / fH_er_i300[IDX_D[3.0]] - (-0.142)) < 0.002
assert abs((fH_lenz_300[IDX_D[3.0]] - fH_er_p300[IDX_D[3.0]]) / fH_er_p300[IDX_D[3.0]] - (-0.219)) < 0.002
assert abs((fH_lenz_300[IDX_D[2.5]] - fH_er_i300[IDX_D[2.5]]) / fH_er_i300[IDX_D[2.5]] - (-0.158)) < 0.002
assert abs((fH_lenz_300[IDX_D[2.5]] - fH_er_p300[IDX_D[2.5]]) / fH_er_p300[IDX_D[2.5]] - (-0.244)) < 0.002
assert abs((fH_lenz_300[IDX_D[2.0]] - fH_er_i300[IDX_D[2.0]]) / fH_er_i300[IDX_D[2.0]] - (-0.170)) < 0.002
assert abs((fH_lenz_300[IDX_D[2.0]] - fH_er_p300[IDX_D[2.0]]) / fH_er_p300[IDX_D[2.0]] - (-0.272)) < 0.002
assert abs((fH_lenz_300[IDX_D[1.5]] - fH_er_i300[IDX_D[1.5]]) / fH_er_i300[IDX_D[1.5]] - (-0.160)) < 0.002
assert abs((fH_lenz_300[IDX_D[1.5]] - fH_er_p300[IDX_D[1.5]]) / fH_er_p300[IDX_D[1.5]] - (-0.292)) < 0.002
assert abs((fH_lenz_300[IDX_D[1.0]] - fH_er_i300[IDX_D[1.0]]) / fH_er_i300[IDX_D[1.0]] - (-0.068)) < 0.002
assert abs((fH_lenz_300[IDX_D[1.0]] - fH_er_p300[IDX_D[1.0]]) / fH_er_p300[IDX_D[1.0]] - (-0.281)) < 0.002


# =============================================================================
# 4. Passive Multi-Pass Single-Frequency QFI, Strictly k-Independent Readouts,
#    & Exact Physical Intracavity Aperture Audit
# =============================================================================
print("\n" + "=" * 95)
print("PART 4: PASSIVE SINGLE-FREQUENCY QFI, STRICTLY k-INDEPENDENT READOUTS & APERTURE AUDIT")
print("=" * 95)
TAU_20_NORMAL = D_PROT_NM / 150.0 + (20.0 - D_PROT_NM) / 300.0
ETA_20_NORMAL = np.exp(-TAU_20_NORMAL)
GAM_20_NORMAL = 1.0 - ETA_20_NORMAL
FRAC_P_20 = (D_PROT_NM / 150.0) / TAU_20_NORMAL
FRAC_I_20 = 1.0 - FRAC_P_20


def build_2d_inelastic_pmf(frac_p, frac_i, w_p_fn, mu_p, w_i_fn, mu_i, Ngrid=256, qmax=12.0):
    dq = 2.0 * qmax / Ngrid
    q1d = (np.arange(Ngrid) - Ngrid // 2) * dq
    QX, QY = np.meshgrid(q1d, q1d, indexing='ij')
    QR = np.sqrt(QX**2 + QY**2)
    w_comp = lambda q: frac_p * (w_p_fn(q) / mu_p) + frac_i * (w_i_fn(q) / mu_i)
    p_in = w_comp(QR) * (dq**2)
    r_cell = dq / np.sqrt(np.pi)
    q_sub = np.geomspace(1e-5, r_cell, 200)
    p_in[Ngrid // 2, Ngrid // 2] = np.trapezoid(2.0 * np.pi * q_sub * w_comp(q_sub), q_sub)
    p_in /= np.sum(p_in)
    return p_in, QX, QY, QR, dq


p_in_20, QX_20, QY_20, QR_20, dq_20 = build_2d_inelastic_pmf(
    FRAC_P_20, FRAC_I_20, w_p300, mu_p300, w_i300, mu_i300
)
NGRID = 256
M_kopp_20 = ETA_20_NORMAL / GAM_20_NORMAL
ms_grid = np.arange(1, 300)
M_wildf_20 = np.max((ms_grid**2) * (ETA_20_NORMAL**ms_grid) / (1.0 - ETA_20_NORMAL**ms_grid)) * GAM_20_NORMAL
m_wildf_opt = int(ms_grid[np.argmax((ms_grid**2) * (ETA_20_NORMAL**ms_grid) / (1.0 - ETA_20_NORMAL**ms_grid))])
print(f"Normal incidence (20 nm ice + 6.17 nm protein, 300 keV): tau={TAU_20_NORMAL:.4f}, "
      f"eta={ETA_20_NORMAL:.4f}, 1-eta={GAM_20_NORMAL:.4f}")
print(f"  Ideal ZPC M = {ETA_20_NORMAL:.3f} | Wildfeuer MP (m={m_wildf_opt}) M = {M_wildf_20:.2f} "
      f"({M_wildf_20/M_kopp_20:.3f} of Koppell) | Koppell QL M = {M_kopp_20:.2f}")

p1_pass = GAM_20_NORMAL * p_in_20
p1_pass[NGRID // 2, NGRID // 2] += ETA_20_NORMAL
p1_pass_fft = np.fft.fft2(np.fft.ifftshift(p1_pass))


def eval_physical_aperture_2d(mask_centered: np.ndarray, dk: int, m_max: int, include_ejected: bool = False):
    mask_f = mask_centered.astype(float)
    mask_pair = mask_f * np.roll(mask_f, -dk, axis=0)
    bar_f = (~mask_centered).astype(float)
    bar_pair = bar_f * np.roll(bar_f, -dk, axis=0)

    lam = np.zeros((NGRID, NGRID), dtype=float)
    lam[NGRID // 2, NGRID // 2] = 1.0
    c = np.zeros((NGRID, NGRID), dtype=float)
    N_pass = 0.0
    F_ej_cum = 0.0
    best_M, best_m = 0.0, 0

    for m in range(1, m_max + 1):
        S_prev = float(np.sum(lam))
        N_pass += S_prev
        if S_prev < 1e-12:
            break
        lam_pre = np.maximum(np.real(np.fft.ifft2(np.fft.fft2(lam) * p1_pass_fft)), 0.0)
        src = c + lam - np.roll(lam, -dk, axis=0)
        c_pre = np.real(np.fft.ifft2(np.fft.fft2(src) * p1_pass_fft))

        lam = mask_f * lam_pre
        c = mask_pair * c_pre
        den = lam + np.roll(lam, -dk, axis=0)
        F_surv = float(np.sum(np.where(den > 1e-30, (c**2) / np.where(den > 1e-30, den, 1.0), 0.0)))
        if include_ejected:
            lam_ej = bar_f * lam_pre
            c_ej = bar_pair * c_pre
            den_e = lam_ej + np.roll(lam_ej, -dk, axis=0)
            F_ej_cum += float(np.sum(np.where(den_e > 1e-30, (c_ej**2) / np.where(den_e > 1e-30, den_e, 1.0), 0.0)))
            F_tot = F_surv + F_ej_cum
        else:
            F_tot = F_surv
        Mv = F_tot / (2.0 * N_pass)
        if Mv > best_M:
            best_M, best_m = Mv, m
    return best_M, best_m


print("\nPassive recorded-inelastic multi-pass single-frequency SLD QFI vs. phase-plate ceilings & |k|-tuned ZPC:")
print(f"  {'d(A)':>4} | {'Kopp':>5} | {'|k|-tuned ZPC':>18} | {'L1-PP ceil':>15} | "
      f"{'Single-k SLD QFI':>20} | {'Rec-UB(Ei)':>10} | {'Rec-UB(Er)':>10} | {'UB/Kopp':>7}")
passive_M_20 = {}
dks_20 = {}
for d in [3.0, 2.5, 2.0, 1.5]:
    idx = IDX_D[d]
    k = K_GRID[idx]
    dk = int(round(k / dq_20))
    dks_20[d] = dk
    k_eff = dk * dq_20
    fH_er_c = FRAC_I_20 * fH_er_i300[idx] + FRAC_P_20 * fH_er_p300[idx]
    fH_ei_c = FRAC_I_20 * fH_ei_i300[idx] + FRAC_P_20 * fH_ei_p300[idx]
    M_ub_er = (1.0 - fH_er_c * GAM_20_NORMAL) / (fH_er_c * GAM_20_NORMAL)
    M_ub_ei = (1.0 - fH_ei_c * GAM_20_NORMAL) / (fH_ei_c * GAM_20_NORMAL)

    best_p, best_mp = 0.0, 1
    best_zpc, best_mz = 0.0, 1
    best_l1, best_ml1 = 0.0, 1
    s_pp = (QR_20 <= 0.65 * k_eff).astype(float)
    ap_post = (QR_20 <= 1.70 * k_eff).astype(float)
    sp_pp = np.roll(s_pp, -dk, axis=0); sm_pp = np.roll(s_pp, dk, axis=0)
    app_post = np.roll(ap_post, -dk, axis=0); apm_post = np.roll(ap_post, dk, axis=0)
    w_zpc = ap_post * 0.5 * (app_post * (s_pp - sp_pp) + apm_post * (s_pp - sm_pp))

    for m in range(1, 180):
        pm = np.maximum(np.real(np.fft.ifft2(p1_pass_fft**m)), 0.0)
        pm /= np.sum(pm)
        pm_s = np.roll(pm, -dk, axis=0)
        H_pm = float(np.sum(2.0 * pm * pm_s / np.maximum(pm + pm_s, 1e-300)))
        Mv = m * (1.0 - H_pm)
        if Mv > best_p:
            best_p, best_mp = Mv, m
        W_l1 = float(np.sum(np.abs(pm - pm_s)))
        M_l1 = 0.25 * m * (W_l1**2)
        if M_l1 > best_l1:
            best_l1, best_ml1 = M_l1, m
        if m <= 80:
            pm_c = np.fft.fftshift(pm)
            B_z = float(np.sum(pm_c * ap_post))
            W_z = float(np.sum(pm_c * w_zpc))
            Mz = m * (W_z**2) / max(B_z, 1e-30)
            if Mz > best_zpc:
                best_zpc, best_mz = Mz, m

    passive_M_20[d] = (best_p, best_mp)
    assert best_zpc > M_kopp_20
    assert best_zpc < best_l1 < best_p < M_ub_ei < M_ub_er
    print(f"  {d:4.1f} | {M_kopp_20:5.2f} | {best_zpc:5.2f} (m={best_mz:2d},{best_zpc/M_kopp_20:4.2f}x) | "
          f"{best_l1:5.2f} (m={best_ml1:3d}) | {best_p:6.2f} (m={best_mp:3d}, {best_p/M_kopp_20:4.2f}x) | "
          f"{M_ub_ei:10.2f} | {M_ub_er:10.2f} | {M_ub_er/M_kopp_20:6.2f}x")

# Fixed-m=58 single-frequency SLD QFI across d = 6.0..1.5 A, plus STRICTLY k-independent broadband readouts
ds_bb = [6.0, 4.0, 3.0, 2.5, 2.0, 1.5]
dks_bb = {d: int(round((2.0 * np.pi / d) / dq_20)) for d in ds_bb}

def eval_radial_bb(chi_grid, A_grid, pm_c, m_val):
    B = float(np.sum((A_grid**2) * pm_c))
    out = {}
    for d, dk in dks_bb.items():
        chip = np.roll(chi_grid, -dk, axis=0); Ap = np.roll(A_grid, -dk, axis=0)
        pmp = np.roll(pm_c, -dk, axis=0)
        W = float(np.sum(A_grid * Ap * np.sin(chi_grid - chip) * (pm_c - pmp)))
        out[d] = 0.25 * m_val * (W**2) / max(B, 1e-30)
    return out

pm_58 = np.maximum(np.real(np.fft.ifft2(p1_pass_fft**58)), 0.0); pm_58 /= np.sum(pm_58)
sld_m58 = {d: 58.0 * (1.0 - float(np.sum(2.0 * pm_58 * np.roll(pm_58, -dk, axis=0) /
                                         np.maximum(pm_58 + np.roll(pm_58, -dk, axis=0), 1e-300))))
           for d, dk in dks_bb.items()}

# Strictly k-independent readout 1: fixed step ZPC + fixed post-cavity aperture (m=32, p_pp=1.5 A^-1, p_ap=5.0 A^-1)
pm_32 = np.maximum(np.real(np.fft.ifft2(p1_pass_fft**32)), 0.0); pm_32 /= np.sum(pm_32)
pm_32_c = np.fft.fftshift(pm_32)
bb_step = eval_radial_bb((QR_20 <= 1.5).astype(float) * (np.pi / 2.0), (QR_20 <= 5.0).astype(float), pm_32_c, 32)

# Strictly k-independent readout 2: fixed lossless continuous radial phase plate chi(|p|) (A=1, no aperture, m=44)
pm_44 = np.maximum(np.real(np.fft.ifft2(p1_pass_fft**44)), 0.0); pm_44 /= np.sum(pm_44)
pm_44_c = np.fft.fftshift(pm_44)
nbins_r = 48; r_edges = np.linspace(0.0, 9.6, nbins_r)
bidx_r = np.clip(np.digitize(QR_20, r_edges) - 1, 0, nbins_r - 1)

def obj_grad_rad_bb(ch_v):
    chi = ch_v[bidx_r]
    tot = 0.0; gt = np.zeros(nbins_r)
    for d_w, w_w in [(3.0, 0.35), (2.5, 0.25), (2.0, 0.25), (1.5, 0.15)]:
        dk = dks_bb[d_w]
        chip = np.roll(chi, -dk, axis=0); pmp = np.roll(pm_44_c, -dk, axis=0)
        diff_p = pm_44_c - pmp
        sd = np.sin(chi - chip); cd = np.cos(chi - chip)
        W = float(np.sum(sd * diff_p))
        tot += w_w * 0.25 * 44.0 * (W**2)
        term_c = cd * diff_p
        dW_dchi = term_c - np.roll(term_c, dk, axis=0)
        gt += w_w * np.bincount(bidx_r.ravel(), weights=(0.5 * 44.0 * W * dW_dchi).ravel(), minlength=nbins_r)
    return -tot, -gt

res_rad_bb = minimize(obj_grad_rad_bb, -0.7 * r_edges, jac=True, method='L-BFGS-B')
assert res_rad_bb.success
chi_rad44_grid = res_rad_bb.x[bidx_r]
bb_rad44 = eval_radial_bb(chi_rad44_grid, np.ones_like(QR_20), pm_44_c, 44)
for d in [3.0, 2.5, 2.0, 1.5]:
    assert bb_step[d] >= M_kopp_20 and bb_rad44[d] > bb_step[d]
    assert bb_rad44[d] < passive_M_20[d][0]

# Non-overfitting & isotropy audit: unseen intermediate wavelengths (2.75, 2.25, 1.75 A) & 45-deg diagonal
unseen_vals = {}
for d_u in [2.75, 2.25, 1.75]:
    ku = 2.0 * np.pi / d_u
    dku = int(round(ku / dq_20))
    dkd = int(round(ku / (np.sqrt(2.0) * dq_20)))
    W_ax = float(np.sum(np.sin(chi_rad44_grid - np.roll(chi_rad44_grid, -dku, axis=0)) * (pm_44_c - np.roll(pm_44_c, -dku, axis=0))))
    W_dg = float(np.sum(np.sin(chi_rad44_grid - np.roll(np.roll(chi_rad44_grid, -dkd, axis=0), -dkd, axis=1))
                        * (pm_44_c - np.roll(np.roll(pm_44_c, -dkd, axis=0), -dkd, axis=1))))
    M_ax, M_dg = 0.25 * 44.0 * W_ax**2, 0.25 * 44.0 * W_dg**2
    assert M_ax > M_kopp_20 and M_dg > M_kopp_20 and abs(M_ax - M_dg) / M_ax < 0.03
    unseen_vals[d_u] = (M_ax, M_dg)

print("\nStrictly k-independent simultaneous broadband readouts (ONE fixed m, ONE fixed isotropic optic, diagonal CFIM):")
print(f"  {'Readout / Benchmark':44s} | {'6.0A':>6} {'4.0A':>6} | {'3.0A':>11} {'2.5A':>11} {'2.0A':>11} {'1.5A':>11}")
for lab, dmap in [
    ("Fixed-m=58 single-k SLD QFI (not 1-e- POVM)", sld_m58),
    ("Fixed step ZPC+ap (m=32,p=1.5,ap=5.0 A^-1)", bb_step),
    ("Fixed lossless radial chi(|p|) (m=44, A=1)", bb_rad44),
]:
    print(f"  {lab:44s} | {dmap[6.0]:6.2f} {dmap[4.0]:6.2f} | "
          + " ".join(f"{dmap[d]:5.2f}({dmap[d]/M_kopp_20:4.2f}x)" for d in [3.0, 2.5, 2.0, 1.5]))
print("  Unseen intermediate & 45-deg isotropy check (rad44, axis/diag): "
      + ", ".join(f"d={du:.2f}A -> {unseen_vals[du][0]:.2f}/{unseen_vals[du][1]:.2f}" for du in [2.75, 2.25, 1.75])
      + " (all > Koppell, <3% anisotropy)  [PASS]")

print("\nPhysical intracavity momentum-aperture audit (acting on TOTAL transverse momentum p after every pass):")
print(f"  {'d(A)':>4} | {'PassSLD':>7} | {'Disk |p|<=0.70k':>15} | {'Wide Disk 2.2k':>14} | "
      f"{'Disk+Ring (iso)':>17} | {'3-Win 0,+-k (1k)':>18} | {'QND p mod k (1k)':>18}")
for d in [3.0, 2.5, 2.0, 1.5]:
    idx = IDX_D[d]
    k = K_GRID[idx]
    dk = dks_20[d]
    k_eff = dk * dq_20
    M_pass_d, _ = passive_M_20[d]

    M_d07, _ = eval_physical_aperture_2d(QR_20 <= 0.70 * k, dk, m_max=70)
    assert M_d07 < 0.10

    M_dw, m_dw = eval_physical_aperture_2d(QR_20 <= 2.20 * k, dk, m_max=130)
    assert M_dw < M_pass_d

    best_dr = (0.0, 0)
    for r1f in [0.35, 0.45]:
        mask_dr = (QR_20 <= 0.45 * k) | (np.abs(QR_20 - k) <= r1f * k)
        M_v, m_v = eval_physical_aperture_2d(mask_dr, dk, m_max=100)
        if M_v > best_dr[0]:
            best_dr = (M_v, m_v)
    assert best_dr[0] < M_pass_d

    R_p = np.sqrt((QX_20 - k_eff)**2 + QY_20**2)
    R_m = np.sqrt((QX_20 + k_eff)**2 + QY_20**2)
    mask_3w = (QR_20 <= 0.45 * k_eff) | (R_p <= 0.45 * k_eff) | (R_m <= 0.45 * k_eff)
    M_3w, m_3w = eval_physical_aperture_2d(mask_3w, dk, m_max=120)

    ix0 = NGRID // 2
    u_lo = ix0 - dk // 2
    n_max = 5
    p_stack = np.zeros((2 * n_max + 1, dk, NGRID))
    for n in range(-n_max, n_max + 1):
        for iu in range(dk):
            ix_q = u_lo + iu + n * dk
            if 0 <= ix_q < NGRID:
                p_stack[n + n_max, iu, :] = p1_pass[ix_q, :]
    r0_qnd = p_stack[n_max] / np.maximum(np.sum(p_stack, axis=0), 1e-300)
    keep_qnd = r0_qnd >= 0.70
    p_n = np.array([float(np.sum(p_stack[n + n_max][keep_qnd])) for n in range(-n_max, n_max + 1)])
    s_qnd = float(np.sum(p_n))
    gam_ej_qnd = 1.0 - s_qnd
    p_cond_1d = p_n / s_qnd
    L_q = 256
    ker_q = np.zeros(L_q)
    for n in range(-n_max, n_max + 1):
        ker_q[n % L_q] = p_cond_1d[n + n_max]
    ker_fft_q = np.fft.fft(ker_q)
    M_qnd, m_qnd = 0.0, 0
    for m_q in range(10, 220, 2):
        pm_q = np.maximum(np.real(np.fft.ifft(ker_fft_q**m_q)), 0.0)
        pm_q /= np.sum(pm_q)
        pm_qs = np.roll(pm_q, -1)
        H_q = float(np.sum(2.0 * pm_q * pm_qs / np.maximum(pm_q + pm_qs, 1e-300)))
        Mv_q = (m_q**2) * (s_qnd**m_q) * (1.0 - H_q) * gam_ej_qnd / (1.0 - s_qnd**m_q)
        if Mv_q > M_qnd:
            M_qnd, m_qnd = Mv_q, m_q

    print(f"  {d:4.1f} | {M_pass_d:7.2f} | {M_d07:15.4f} | {M_dw:6.2f} (m={m_dw:3d}) | "
          f"{best_dr[0]:6.2f} (m={best_dr[1]:2d}, <Pass) | {M_3w:6.2f} (m={m_3w:2d}, 0.45k) | "
          f"{M_qnd:6.2f} (m={m_qnd:3d}, {M_qnd/M_kopp_20:4.2f}x)")

# Commensurate-grid check of wavevector-agnostic intracavity cumulative energy-loss filter (Delta E_tot <= E_cut)
dE_f = 10.0
nE_f = 31
Ng_e = 128; qm_e = 12.0; dq_e = 2.0 * qm_e / Ng_e
q1_e = (np.arange(Ng_e) - Ng_e // 2) * dq_e
QXe, QYe = np.meshgrid(q1_e, q1_e, indexing='ij')
QRe = np.sqrt(QXe**2 + QYe**2)
r_ce = dq_e / np.sqrt(np.pi); q_se = np.geomspace(1e-5, r_ce, 120)
prefac300 = 1.0 / (np.pi**2 * A0_A * bp300['m0v2'])
p_in_3d = np.zeros((nE_f, Ng_e, Ng_e), dtype=float)
for b in range(1, nE_f):
    elo = max(7.0, (b - 0.5) * dE_f); ehi = (b + 0.5) * dE_f
    if ehi <= 7.0:
        continue
    ws_b = np.linspace(elo, ehi, 6)
    wt_b = np.full(len(ws_b), (ehi - elo) / (len(ws_b) - 1)); wt_b[0] *= 0.5; wt_b[-1] *= 0.5
    def wb_fn(q_arr):
        res = np.zeros_like(q_arr, dtype=float)
        for wv, wtv in zip(ws_b, wt_b):
            qz = wv / bp300['hbar_v']; qt = np.sqrt(q_arr**2 + qz**2)
            wi = prefac300 * elf_drude(qt, wv, ICE_OSC, HW_P_ICE) / (qt**2)
            wp = prefac300 * elf_drude(qt, wv, PROT_OSC, HW_P_PROT) / (qt**2)
            res += (FRAC_P_20 * wp / mu_p300 + FRAC_I_20 * wi / mu_i300) * wtv
        return res
    gb = wb_fn(QRe) * (dq_e**2)
    gb[Ng_e // 2, Ng_e // 2] = np.trapezoid(2.0 * np.pi * q_se * wb_fn(q_se), q_se)
    p_in_3d[b] = gb
p1_3d_e = np.zeros((nE_f, Ng_e, Ng_e), dtype=float)
p1_3d_e[0, Ng_e // 2, Ng_e // 2] = ETA_20_NORMAL
p1_3d_e[1:] = GAM_20_NORMAL * p_in_3d[1:]
p1_eqfft = np.fft.fft2(np.fft.ifftshift(p1_3d_e, axes=(1, 2)), axes=(1, 2))
w_comp_e = lambda q: FRAC_P_20 * (w_p300(q) / mu_p300) + FRAC_I_20 * (w_i300(q) / mu_i300)
p_in_tot_e = w_comp_e(QRe) * (dq_e**2)
p_in_tot_e[Ng_e // 2, Ng_e // 2] = np.trapezoid(2.0 * np.pi * q_se * w_comp_e(q_se), q_se)
p_in_tot_e /= np.sum(p_in_tot_e)
p1_e_pass = GAM_20_NORMAL * p_in_tot_e
p1_e_pass[Ng_e // 2, Ng_e // 2] += ETA_20_NORMAL
p1_e_pass_fft = np.fft.fft2(np.fft.ifftshift(p1_e_pass))
dk_3e = int(round(K_GRID[IDX_D[3.0]] / dq_e))
dk_2e = int(round(K_GRID[IDX_D[2.0]] / dq_e))
pass_e3 = max(m_e * (1.0 - float(np.sum(2.0 * pm * np.roll(pm, -dk_3e, axis=0) / np.maximum(pm + np.roll(pm, -dk_3e, axis=0), 1e-300))))
              for m_e in range(40, 75) for pm in [np.maximum(np.real(np.fft.ifft2(p1_e_pass_fft**m_e)), 0.0)])
pass_e2 = max(m_e * (1.0 - float(np.sum(2.0 * pm * np.roll(pm, -dk_2e, axis=0) / np.maximum(pm + np.roll(pm, -dk_2e, axis=0), 1e-300))))
              for m_e in range(70, 105) for pm in [np.maximum(np.real(np.fft.ifft2(p1_e_pass_fft**m_e)), 0.0)])
print("\nWavevector-agnostic intracavity cumulative energy-loss slit (Delta E_tot <= E_cut, commutes with U_phi for all k;")
print(f"  same-grid passive ref: d=3.0A M={pass_e3:.2f}, d=2.0A M={pass_e2:.2f}):")
for E_cut in [5.0, 80.0, 200.0, 300.0]:
    bc = int(round(E_cut / dE_f))
    Pf = np.zeros((bc + 1, Ng_e, Ng_e), dtype=complex); Pf[0] = 1.0
    Np_e = 0.0; best_e3 = (0.0, 0); best_e2 = (0.0, 0)
    for m_e in range(1, 95):
        Sp = float(np.sum(np.real(Pf[:, 0, 0])))
        Np_e += Sp
        if Sp < 1e-8:
            break
        Pn = np.zeros_like(Pf)
        for b in range(bc + 1):
            acc = np.zeros((Ng_e, Ng_e), dtype=complex)
            for j in range(b + 1):
                acc += Pf[b - j] * p1_eqfft[j]
            Pn[b] = acc
        Pf = Pn
        if m_e % 2 == 0 or m_e <= 24:
            Pi_m = np.maximum(np.real(np.fft.ifft2(np.sum(Pf, axis=0))), 0.0)
            Sm = float(np.sum(Pi_m))
            for dk_v, b_ref in [(dk_3e, '3'), (dk_2e, '2')]:
                Ps = np.roll(Pi_m, -dk_v, axis=0)
                Hv = float(np.sum(2.0 * Pi_m * Ps / np.maximum(Pi_m + Ps, 1e-300)))
                Mv = (m_e**2) * (Sm - Hv) / Np_e
                if b_ref == '3' and Mv > best_e3[0]: best_e3 = (Mv, m_e)
                if b_ref == '2' and Mv > best_e2[0]: best_e2 = (Mv, m_e)
    print(f"  E_cut = {E_cut:5.0f} eV: d=3.0A M={best_e3[0]:5.2f} (m={best_e3[1]:2d}), d=2.0A M={best_e2[0]:5.2f} (m={best_e2[1]:2d})")
    if E_cut == 5.0:
        assert abs(best_e3[0] - M_wildf_20) < 0.05
    assert best_e3[0] <= pass_e3 + 0.1 and best_e2[0] <= pass_e2 + 0.1


# =============================================================================
# 5. Full 3D Atomic-Resolution Single-Copy Bounds (BOTH Extended-Drude ELF & Lenz)
# =============================================================================
print("\n" + "=" * 95)
print("PART 5: SINGLE-COPY 3D ATOMIC-RESOLUTION BOUNDS (EXTENDED-DRUDE ELF & LENZ 1954 KERNELS)")
print("=" * 95)


def prot_scattering_density(E_keV: float, k: float, B_fac: float) -> float:
    bp = beam_params(E_keV)
    d_A = 2.0 * np.pi / k
    dw_pow = np.exp(-B_fac / (2.0 * d_A**2))
    return sum(PROT_DENS[el] * (bp['gamma'] * bp['lam_A'] * fe_mott_bethe(el, k)) ** 2
               for el in ['H', 'C', 'N', 'O']) * dw_pow


def evaluate_3d_scenario(label: str, E_keV: float, t_prot_nm: float, t_slab_nm: float,
                         geometry: str, lam_p: float, lam_i: float):
    fHi_arr = fH_er_i300 if E_keV == 300.0 else fH_er_i100
    fHp_arr = fH_er_p300 if E_keV == 300.0 else fH_er_p100
    fHi_ei_arr = fH_ei_i300 if E_keV == 300.0 else fH_ei_i100
    fHp_ei_arr = fH_ei_p300 if E_keV == 300.0 else fH_ei_p100
    fHl_arr = fH_lenz_300 if E_keV == 300.0 else fH_lenz_100

    if geometry == 'flat_slab_iso':
        u = np.linspace(1e-4, 1.0, 1000)
        tau_u = t_prot_nm / lam_p + np.maximum(t_slab_nm / u - t_prot_nm, 0.0) / lam_i
        norm_fn = lambda arr: np.trapezoid(arr, u)
    elif geometry == 'flat_slab_60':
        th = np.linspace(0.0, np.radians(60.0), 500)
        tau_u = t_prot_nm / lam_p + np.maximum(t_slab_nm / np.cos(th) - t_prot_nm, 0.0) / lam_i
        norm_fn = lambda arr: np.trapezoid(arr, th) / np.radians(60.0)
    elif geometry in ('sphere', 'bare'):
        t_ice = 0.0 if geometry == 'bare' else max(t_slab_nm - t_prot_nm, 0.0)
        tau_u = np.array([t_prot_nm / lam_p + t_ice / lam_i])
        norm_fn = lambda arr: float(arr[0])
    else:
        raise ValueError(geometry)

    eta_u = np.exp(-tau_u)
    gam_u = 1.0 - eta_u
    fp_u = (t_prot_nm / lam_p) / tau_u
    fi_u = 1.0 - fp_u

    sigma_in_avg_A2 = 1.0 / (N_HEAVY * lam_p * 10.0)
    M_zpc = norm_fn(eta_u)
    M_kopp = norm_fn(eta_u / gam_u)
    ms = np.arange(1, 400)[:, None]
    M_wf_u = np.max((ms**2) * (eta_u[None, :] ** ms) / np.maximum(1.0 - eta_u[None, :] ** ms, 1e-30), axis=0) * gam_u
    M_wildf = norm_fn(M_wf_u)

    print(f"\n--- {label} (tau_0={np.min(tau_u):.4f}, M_ZPC={M_zpc:.3f}, M_Wildf={M_wildf:.2f}, M_Kopp={M_kopp:.2f}) ---")
    res_map = {}
    for B_fac in [0.0, 10.0]:
        print(f"  [B = {B_fac:2.0f} A^2]: {'d(A)':>4} {'D_c':>5} | {'ZPC':>7} {'Wildf':>7} {'Kopp':>7} | "
              f"{'M_ELF':>6} {'Tot-ELF':>7} {'FSC_E':>5} | {'M_Lenz':>6} {'Tot-Lnz':>7} {'FSC_L':>5}")
        for d in [3.0, 2.5, 2.0, 1.5]:
            idx = IDX_D[d]
            k = K_GRID[idx]
            Dc = D_c_GG2015(d, E_keV)
            S_dens = prot_scattering_density(E_keV, k, B_fac)
            base = 2.0 * d * Dc * S_dens
            H_er_u = (fp_u * fHp_arr[idx] + fi_u * fHi_arr[idx]) * gam_u
            H_l_u = fHl_arr[idx] * gam_u
            M_rec_er = norm_fn((1.0 - H_er_u) / H_er_u)
            M_rec_l = norm_fn((1.0 - H_l_u) / H_l_u)

            snr_zpc = base * M_zpc
            snr_wf = base * M_wildf
            snr_kop = base * M_kopp
            snr_amp = 0.25 * (2.0 * d * Dc * N_HEAVY * (sigma_in_avg_A2**2) * np.exp(-B_fac / (2.0 * d**2))) * M_kopp
            snr_tot_e = base * M_rec_er + snr_amp
            snr_tot_l = base * M_rec_l + snr_amp
            fsc_e = snr_tot_e / (snr_tot_e + 2.0)
            fsc_l = snr_tot_l / (snr_tot_l + 2.0)
            res_map[(B_fac, d)] = (snr_tot_e, snr_tot_l)
            flag = " [L>1/3]" if (snr_tot_l >= 1.0 / 3.0 and snr_tot_e < 1.0 / 3.0) else ""
            print(f"            {d:4.1f} {Dc:5.2f} | {snr_zpc:7.4f} {snr_wf:7.4f} {snr_kop:7.4f} | "
                  f"{M_rec_er:6.2f} {snr_tot_e:7.4f} {fsc_e:5.3f} | {M_rec_l:6.2f} {snr_tot_l:7.4f} {fsc_l:5.3f}{flag}")
    return res_map


r_30iso = evaluate_3d_scenario("30 nm flat ice slab + 10 nm protein (Koppell/Peet std, 300 keV, iso tilt)",
                               300.0, 10.0, 30.0, 'flat_slab_iso', 150.0, 300.0)
r_20iso = evaluate_3d_scenario("20 nm flat ice slab + 100 kDa protein (Juffmann thin, 300 keV, iso tilt)",
                               300.0, D_PROT_NM, 20.0, 'flat_slab_iso', 150.0, 300.0)
r_20_60 = evaluate_3d_scenario("20 nm flat ice slab + 100 kDa protein (300 keV, +-60 deg tilt, ignores missing wedge)",
                               300.0, D_PROT_NM, 20.0, 'flat_slab_60', 150.0, 300.0)
r_20sph = evaluate_3d_scenario("20 nm spherical ice droplet + 100 kDa protein (300 keV, zero 1/cos penalty)",
                               300.0, D_PROT_NM, 20.0, 'sphere', 150.0, 300.0)
r_20_100 = evaluate_3d_scenario("20 nm flat ice slab + 100 kDa protein (100 keV, Peet et al. 1.57x scaling, iso tilt)",
                                100.0, D_PROT_NM, 20.0, 'flat_slab_iso', 150.0 / 1.57, 300.0 / 1.57)
r_bare = evaluate_3d_scenario("IDEALIZED ZERO-ICE: bare 100 kDa protein (D_p=6.17 nm, 300 keV)",
                              300.0, D_PROT_NM, D_PROT_NM, 'bare', 150.0, 300.0)

# Key assertions on Request 3 exclusions
assert r_20iso[(0.0, 3.0)][0] < 1.0 / 3.0 and r_20iso[(0.0, 3.0)][1] < 1.0 / 3.0  # Both exclude 20 nm iso slab
assert r_20_60[(0.0, 3.0)][0] < 1.0 / 3.0 and r_20_60[(0.0, 3.0)][1] > 1.0 / 3.0  # Lenz lifts +-60 B=0 above 1/3
assert r_20sph[(0.0, 3.0)][0] < 1.0 / 3.0 and r_20sph[(0.0, 3.0)][1] > 1.0 / 3.0  # Lenz lifts sphere B=0 above 1/3
assert r_20_60[(10.0, 3.0)][1] < 1.0 / 3.0 and r_20sph[(10.0, 3.0)][1] < 1.0 / 3.0  # Both exclude B=10
assert r_20_60[(0.0, 2.5)][1] < 1.0 / 3.0 and r_20sph[(0.0, 2.5)][1] < 1.0 / 3.0    # Both exclude d<=2.5A even B=0

print("\nThreshold ice thickness t_* (nm) where Tot-UB = 1/3 (FSC_1/2 = 0.143) for 100 kDa protein at 300 keV:")
sigma_in_avg_300 = 1.0 / (N_HEAVY * 150.0 * 10.0)
for geom in ['flat_slab_iso', 'flat_slab_60', 'sphere']:
    for B_fac in [0.0, 10.0]:
        for d in [3.0, 2.0]:
            idx = IDX_D[d]; k = K_GRID[idx]; Dc = D_c_GG2015(d, 300.0)
            base = 2.0 * d * Dc * prot_scattering_density(300.0, k, B_fac)
            def snr_at_t(t_nm, use_lenz):
                if geom == 'flat_slab_iso':
                    u = np.linspace(1e-4, 1.0, 1000)
                    tau_u = D_PROT_NM / 150.0 + np.maximum(t_nm / u - D_PROT_NM, 0.0) / 300.0
                    norm_fn = lambda arr: np.trapezoid(arr, u)
                elif geom == 'flat_slab_60':
                    th = np.linspace(0.0, np.radians(60.0), 500)
                    tau_u = D_PROT_NM / 150.0 + np.maximum(t_nm / np.cos(th) - D_PROT_NM, 0.0) / 300.0
                    norm_fn = lambda arr: np.trapezoid(arr, th) / np.radians(60.0)
                else:
                    tau_u = np.array([D_PROT_NM / 150.0 + max(t_nm - D_PROT_NM, 0.0) / 300.0])
                    norm_fn = lambda arr: float(arr[0])
                eta_u = np.exp(-tau_u); gam_u = 1.0 - eta_u
                fp_u = (D_PROT_NM / 150.0) / tau_u
                H_u = (fH_lenz_300[idx] if use_lenz else (fp_u * fH_er_p300[idx] + (1.0 - fp_u) * fH_er_i300[idx])) * gam_u
                M_rec = norm_fn((1.0 - H_u) / H_u)
                M_kop = norm_fn(eta_u / gam_u)
                snr_amp = 0.25 * (2.0 * d * Dc * N_HEAVY * (sigma_in_avg_300**2) * np.exp(-B_fac / (2.0 * d**2))) * M_kop
                return base * M_rec + snr_amp
            out_s = []
            t_pair = []
            for ul in [False, True]:
                s0 = snr_at_t(D_PROT_NM, ul)
                if s0 < 1.0 / 3.0:
                    out_s.append(f"<bare ({s0:.3f})")
                    t_pair.append(None)
                else:
                    t_star = brentq(lambda t: snr_at_t(t, ul) - 1.0 / 3.0, D_PROT_NM, 100.0)
                    out_s.append(f"{t_star:5.2f} nm")
                    t_pair.append(t_star)
            if B_fac == 0.0 and d == 3.0:
                if geom == 'flat_slab_iso':
                    assert abs(t_pair[0] - 8.57) < 0.02 and abs(t_pair[1] - 11.62) < 0.02
                elif geom == 'flat_slab_60':
                    assert abs(t_pair[0] - 15.62) < 0.02 and abs(t_pair[1] - 20.51) < 0.02
                elif geom == 'sphere':
                    assert abs(t_pair[0] - 19.08) < 0.02 and abs(t_pair[1] - 24.97) < 0.02
            print(f"  geom={geom:13s} B={B_fac:2.0f} d={d:.1f}A | t_*(ELF)={out_s[0]:>14s} | t_*(Lenz)={out_s[1]:>14s}")


# =============================================================================
# 6. Metric 2 & 3 (Single Carbon Atom 3D Presence & Localization) + Metric 4 (Bits/Heavy Atom)
# =============================================================================
print("\n" + "=" * 95)
print("PART 6: SINGLE CARBON ATOM ORACLE BOUNDS (ELF & LENZ) & MUTUAL INFORMATION CAPACITY")
print("=" * 95)

k_fine = np.geomspace(1e-3, 10.0, 500)
fHi_fine = np.interp(k_fine, K_GRID, fH_er_i300)
fHp_fine = np.interp(k_fine, K_GRID, fH_er_p300)
fHl_fine = np.interp(k_fine, K_GRID, fH_lenz_300)
fHi_fine = np.where(k_fine <= K_GRID[-1], fHi_fine, fH_er_i300[-1] * (K_GRID[-1] / k_fine) ** 2)
fHp_fine = np.where(k_fine <= K_GRID[-1], fHp_fine, fH_er_p300[-1] * (K_GRID[-1] / k_fine) ** 2)
fHl_fine = np.where(k_fine <= K_GRID[-1], fHl_fine, fH_lenz_300[-1] * (K_GRID[-1] / k_fine) ** 2)

Dc_3A = D_c_GG2015(3.0, 300.0)
for sc_name, t_p, t_sl, is_slab in [
    ("30 nm flat ice slab (iso tilt)", 10.0, 30.0, True),
    ("20 nm flat ice slab (iso tilt)", D_PROT_NM, 20.0, True),
    ("Bare 100 kDa protein (zero ice)", D_PROT_NM, D_PROT_NM, False),
]:
    if is_slab:
        u = np.linspace(1e-4, 1.0, 400)
        tau_u = t_p / 150.0 + np.maximum(t_sl / u - t_p, 0.0) / 300.0
        eta_u = np.exp(-tau_u); gam_u = 1.0 - eta_u
        fp_u = (t_p / 150.0) / tau_u
        Mz_k = np.full_like(k_fine, np.trapezoid(eta_u, u))
        ms_s = np.arange(1, 400)[:, None]
        Mwf_u = np.max((ms_s**2) * (eta_u[None, :] ** ms_s) / np.maximum(1.0 - eta_u[None, :] ** ms_s, 1e-30), axis=0) * gam_u
        Mwf_k = np.full_like(k_fine, np.trapezoid(Mwf_u, u))
        Mk_k = np.full_like(k_fine, np.trapezoid(eta_u / gam_u, u))
        Hu_k = (fp_u[:, None] * fHp_fine[None, :] + (1.0 - fp_u[:, None]) * fHi_fine[None, :]) * gam_u[:, None]
        Mr_k = np.trapezoid((1.0 - Hu_k) / Hu_k, u, axis=0)
        Hl_k = fHl_fine[None, :] * gam_u[:, None]
        Ml_k = np.trapezoid((1.0 - Hl_k) / Hl_k, u, axis=0)
    else:
        tau_b = t_p / 150.0
        eb = np.exp(-tau_b); gb = 1.0 - eb
        Mz_k = np.full_like(k_fine, eb)
        ms_s = np.arange(1, 400)
        Mwf_k = np.full_like(k_fine, np.max((ms_s**2) * (eb**ms_s) / (1.0 - eb**ms_s)) * gb)
        Mk_k = np.full_like(k_fine, eb / gb)
        Hb_k = fHp_fine * gb
        Mr_k = (1.0 - Hb_k) / Hb_k
        Hlb_k = fHl_fine * gb
        Ml_k = (1.0 - Hlb_k) / Hlb_k

    print(f"\n--- Single C atom (oracle other atoms), 300 keV, D_c={Dc_3A:.2f} e-/A^2: {sc_name} ---")
    for B_fac, kmax_lab, kmax in [(0.0, "B=0, d>=2A", 2 * np.pi / 2.0), (10.0, "B=10, all k", 10.0)]:
        mask = k_fine <= kmax
        kk = k_fine[mask]
        phiC = bp300['gamma'] * bp300['lam_A'] * fe_mott_bethe('C', kk) * np.exp(-B_fac * (kk / (4 * np.pi)) ** 2)
        for p_lab, Mv in [("ZPC         ", Mz_k[mask]), ("Wildf MP    ", Mwf_k[mask]),
                          ("Koppell QL  ", Mk_k[mask]), ("Rec-UB(ELF) ", Mr_k[mask]),
                          ("Rec-UB(Lenz)", Ml_k[mask])]:
            snr2_p = 4.0 * Dc_3A * np.trapezoid((phiC**2) * Mv * kk / (2.0 * np.pi), kk)
            Fq_x_3d = (2.0 / 3.0) * 4.0 * Dc_3A * np.trapezoid(0.5 * (kk**2) * (phiC**2) * Mv * kk / (2.0 * np.pi), kk)
            sig_3d = np.sqrt(3.0 / Fq_x_3d)
            print(f"  [{kmax_lab:11s}] {p_lab}: SNR_1atom = {np.sqrt(snr2_p):5.2f} (SNR^2={snr2_p:5.2f}) | "
                  f"3D loc QCRB sig_x = {1/np.sqrt(Fq_x_3d):5.2f} A, sig_3D = {sig_3d:5.2f} A")

print("\n--- Metric 4: Total 3D Structural Mutual Information Capacity I_atom(d) [bits/heavy atom] ---")
for d_cut in [3.0, 2.0]:
    k_mi = np.linspace(0.1, 2.0 * np.pi / d_cut, 300)
    dk_mi = k_mi[1] - k_mi[0]
    for sc_name, t_p, t_sl, is_slab, B_fac in [
        ("30 nm flat slab (iso, B=10)", 10.0, 30.0, True, 10.0),
        ("20 nm flat slab (iso, B=10)", D_PROT_NM, 20.0, True, 10.0),
        ("20 nm flat slab (iso, B=0)",  D_PROT_NM, 20.0, True, 0.0),
        ("Bare 100 kDa (zero ice, B=10)", D_PROT_NM, D_PROT_NM, False, 10.0),
        ("Bare 100 kDa (zero ice, B=0)",  D_PROT_NM, D_PROT_NM, False, 0.0),
    ]:
        I_z = I_k = I_r = 0.0
        for kk in k_mi:
            dd = 2.0 * np.pi / kk
            Dc = D_c_GG2015(dd, 300.0)
            base = 2.0 * dd * Dc * prot_scattering_density(300.0, kk, B_fac)
            fHi = np.interp(kk, K_GRID, fH_er_i300)
            fHp = np.interp(kk, K_GRID, fH_er_p300)
            if is_slab:
                u = np.linspace(1e-3, 1.0, 200)
                tau_u = t_p / 150.0 + np.maximum(t_sl / u - t_p, 0.0) / 300.0
                eta_u = np.exp(-tau_u); gam_u = 1.0 - eta_u
                fp_u = (t_p / 150.0) / tau_u
                Hu = (fp_u * fHp + (1.0 - fp_u) * fHi) * gam_u
                Mz = np.trapezoid(eta_u, u)
                Mk = np.trapezoid(eta_u / gam_u, u)
                Mr = np.trapezoid((1.0 - Hu) / Hu, u)
            else:
                tau_b = t_p / 150.0
                eb = np.exp(-tau_b); gb = 1.0 - eb
                Hb = fHp * gb
                Mz = eb; Mk = eb / gb; Mr = (1.0 - Hb) / Hb
            dof_atom = (kk**2 * dk_mi / (2.0 * np.pi**2)) / N_HEAVY
            I_z += dof_atom * 0.5 * np.log2(1.0 + base * Mz)
            I_k += dof_atom * 0.5 * np.log2(1.0 + base * Mk)
            I_r += dof_atom * 0.5 * np.log2(1.0 + base * Mr)
        print(f"  [d>={d_cut:.1f} A, {sc_name:30s}] ZPC={I_z:.3f}, Koppell={I_k:.3f}, Rec-UB(ELF)={I_r:.3f} bits/heavy atom")


# =============================================================================
# 7. Exact Critical Optical-Depth Boundary tau_max(d, B) (ELF & Lenz) & Energy Reversal
# =============================================================================
print("\n" + "=" * 95)
print("PART 7: CRITICAL OPTICAL-DEPTH BOUNDARY tau_max(d, B) (ELF & LENZ) & 100/300 keV REVERSAL")
print("=" * 95)
for targ_label, snr_t in [("FSC_1/2 = 0.143 (SNR_3D = 1/3)", 1.0 / 3.0), ("FSC_1/2 = 0.500 (SNR_3D = 2.0)", 2.0)]:
    print(f"\nTarget: {targ_label} (300 keV, bare-protein f_H)")
    print(f"  {'d(A)':>4} {'B':>4} | {'tau_Kopp':>9} {'t_K(nm)':>7} | {'tau_ELF':>9} {'t_E(nm)':>7} | {'tau_Lenz':>9} {'t_L(nm)':>7}")
    for d in [3.0, 2.5, 2.0, 1.5]:
        idx = IDX_D[d]
        k = K_GRID[idx]
        Dc = D_c_GG2015(d, 300.0)
        fHp = fH_er_p300[idx]
        fHl = fH_lenz_300[idx]
        for B in [0.0, 10.0]:
            base = 2.0 * d * Dc * prot_scattering_density(300.0, k, B)
            gam_k = 1.0 / (1.0 + snr_t / base)
            tau_k = -np.log(1.0 - gam_k)
            gam_r = min(0.999, 1.0 / (fHp * (1.0 + snr_t / base)))
            tau_r = -np.log(1.0 - gam_r)
            gam_l = min(0.999, 1.0 / (fHl * (1.0 + snr_t / base)))
            tau_l = -np.log(1.0 - gam_l)
            print(f"  {d:4.1f} {B:4.0f} | {tau_k:9.5f} {tau_k*150:7.2f} | {tau_r:9.5f} {tau_r*150:7.2f} | {tau_l:9.5f} {tau_l*150:7.2f}")

r_el = ratio_100_300_C
r_dmg = 1.57
tau_20_100 = TAU_20_NORMAL * r_dmg
zpc_ratio_100_300 = (r_el / r_dmg) * (np.exp(-tau_20_100) / np.exp(-TAU_20_NORMAL))
kop_ratio_100_300 = (r_el / r_dmg) * ((np.exp(-tau_20_100) / (1 - np.exp(-tau_20_100))) /
                                      (np.exp(-TAU_20_NORMAL) / (1 - np.exp(-TAU_20_NORMAL))))
fH_c_300 = FRAC_I_20 * fH_er_i300[IDX_D[3.0]] + FRAC_P_20 * fH_er_p300[IDX_D[3.0]]
fH_c_100 = FRAC_I_20 * fH_er_i100[IDX_D[3.0]] + FRAC_P_20 * fH_er_p100[IDX_D[3.0]]
H300 = fH_c_300 * (1.0 - np.exp(-TAU_20_NORMAL))
H100 = fH_c_100 * (1.0 - np.exp(-tau_20_100))
rec_ratio_100_300 = (r_el / r_dmg) * (((1.0 - H100) / H100) / ((1.0 - H300) / H300))
H300_l = fH_lenz_300[IDX_D[3.0]] * (1.0 - np.exp(-TAU_20_NORMAL))
H100_l = fH_lenz_100[IDX_D[3.0]] * (1.0 - np.exp(-tau_20_100))
rec_ratio_lenz = (r_el / r_dmg) * (((1.0 - H100_l) / H100_l) / ((1.0 - H300_l) / H300_l))
print("\nEnergy-optimum reversal (20 nm ice + 100 kDa protein, Peet et al. 100/300 ratios 2.01 / 1.57):")
print(f"  Conventional ZPC:             SNR(100 keV) / SNR(300 keV) = {zpc_ratio_100_300:.3f} (+{(zpc_ratio_100_300-1)*100:.1f}% at 100 keV; Peet et al. ~+25%)")
print(f"  Koppell QL:                   SNR(100 keV) / SNR(300 keV) = {kop_ratio_100_300:.3f} ({(kop_ratio_100_300-1)*100:+.1f}% -> 300 keV WINS by {1/kop_ratio_100_300:.2f}x!)")
print(f"  Recorded-Inelastic QL (ELF):  SNR(100 keV) / SNR(300 keV) = {rec_ratio_100_300:.3f} ({(rec_ratio_100_300-1)*100:+.1f}% -> 300 keV WINS by {1/rec_ratio_100_300:.2f}x!)")
print(f"  Recorded-Inelastic QL (Lenz): SNR(100 keV) / SNR(300 keV) = {rec_ratio_lenz:.3f} ({(rec_ratio_lenz-1)*100:+.1f}% -> 300 keV WINS by {1/rec_ratio_lenz:.2f}x!)")
assert zpc_ratio_100_300 > 1.15
assert kop_ratio_100_300 < 0.85
assert rec_ratio_100_300 < 0.80
assert rec_ratio_lenz < 0.80

print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t0_wall:.2f}s.")
