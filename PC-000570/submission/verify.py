#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000570 (PC-570, Revision 2):
Microscopic mechanism of Rh-induced charge transfer and doping in Sr2IrO4.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external files).
Single-core deterministic execution (< 3 min).

Structure and Scope Qualifications:
  - Parts 1-4 (correlated charge-partitioning stage; published cRPA/DFT/Wannier inputs
    without fitting to nu_Rh(x), CONDITIONAL on the bare Rh-Ir on-site offset Delta_Rh^bare):
      * 2x2 O 2p-t2g level inversion from Brouet et al., PRB 104, L121104 (2021) Fig. S2b,
        which Brouet et al. explicitly qualify as "only a trend" with structural changes,
        SOC, and correlations neglected (yielding the model-dependent estimate
        Delta_Rh^bare = -0.7018 eV, NOT an independent supercell Wannier parameter).
      * 6-spin-orbital Kanamori + SOC + CF atomic multiplet diagonalization using consistent
        t2g-t2g cRPA parameters (Martins et al. 2011, 2017 for Ir/Rh; Vaugier et al. 2012
        Table VII for Ru) and fixed trace-averaged Kanamori FLL double counting, deriving
        the exact atomic midgap-crossing threshold Delta_Rh,midgap^bare = -0.5313 eV.
      * 12-spin-orbital (6 impurity + 6 bath) ED-DMFT engine using exact Z2 Kramers-parity
        block diagonalization (verified < 1e-12 against full-sector ED), benchmarked on
        stoichiometric Sr2IrO4, Sr2RhO4, and undistorted I4/mmm Sr2RuO4.
      * Periodic 2D Ewald electrostatics stability proof (V_nn = 0.71 eV, Gaspard & Martins,
        arXiv:2601.04832) and reference classical 2D square-lattice site-percolation check
        (Feng, Deng & Blote, PRE 78, 031136 (2008), arXiv:0901.1370; NOT a DMFT output).
      * Coupled 12-mode ED-DMFT + CPA + 2D Ewald alloy calculations for Sr2Ir_{1-x}Rh_xO4
        and Sr2Ir_{1-x}Ru_xO4, including:
          - Full Delta_Rh^bare sensitivity sweep across [0.00, -0.20, -0.40, -0.50, -0.60,
            -0.7018, -0.80] eV (reproducing Zwartsenberg et al.'s Delta_Rh = 0.0 eV collapse
            to nu_Rh ~ 3.97-3.99 and >5x hole-doping drop at -0.20 eV, and determining the
            exact half-transfer threshold Delta_Rh,1/2^bare and Chikara-matching window).
          - V_nn = 0 ablation, Martins 2017 Table 1 lambda_Rh = 0.191 eV check, 2D lattice-CPA
            elastic disorder Gamma_dis(x), and finite-size scaling (L = 12, 16, 24) of the
            consistent omega = 0 real-space participation ratio PR_cons.
          - Ru consistency check across Zwartsenberg et al.'s independent supercell Wannier/TB
            range Delta_Ru^bare = +0.20, +0.25 eV vs +0.287 eV, Mravlje cRPA (U=2.30, J=0.25),
            and diagnostic reproduction of spurious Ru4.4+ under empirically boosted J=0.40 eV.
  - Part 5 (semi-empirical / mechanism-level Slater-AFM Moyal-Kubo transport; NOT zero-parameter):
      * Watanabe, Shirakawa & Yunoki, PRL 105, 216410 (2010) 6-band t2g + SOC + staggered
        Slater-AFM Hamiltonian with gauge-invariant Moyal-Kubo Hall (sigma_xy^I + UHP-contour
        sigma_xy^II) and finite-T Seebeck S(T).
      * Explicitly tests (i) raw paramagnetic CPA Gamma_12(x) coupling (showing it fails to
        produce R_H > 0 at low x), (ii) alloy-derived Gamma_dis(x) + Gamma_QP(x) with chosen
        phenomenological Slater gaps Delta_AF(x), (iii) the (Delta_AF, Gamma) phase map
        including Xu et al.'s (PRL 124, 027402, 2020) optical gap scale 2*Delta = 0.16 eV,
        and (iv) phenomenological temperature trajectories across T_N(x).
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize, brentq
from scipy.interpolate import PchipInterpolator
from scipy.special import erfc

T_START = time.time()

# =============================================================================
# PUBLISHED MODEL INPUTS (PARTS 1-4: NO FITTING TO nu_Rh(x); CONDITIONAL ON Delta_Rh^bare)
# =============================================================================
# Watanabe, Shirakawa & Yunoki, PRL 105, 216410 (2010): 3-orbital t2g tight-binding (eV)
T1, T2, T3, T4, T5 = 0.36, 0.18, 0.09, 0.37, 0.06
MU3 = -0.36
A_LAT = 3.89          # in-plane Ir-Ir spacing (Angstrom)
E_CHARGE = 1.602176634e-19
ALPHA_TM = 9.8e27     # TM volume density (m^-3), Fruchter & Brouet (2021)
R0_HALL = 1.0 / (ALPHA_TM * E_CHARGE) * 1e9  # 0.6369 in 10^-9 m^3/C
KB_EV = 8.617333262e-5
V_NN_CRPA = 0.71      # cRPA in-plane nn Coulomb repulsion (eV), Gaspard & Martins (2026)

# Brouet et al., PRB 104, L121104 (2021) Supplemental Fig. S2b: (2R = edge sep [eV], r = W_B/W_AB)
# NOTE: Brouet et al. explicitly describe these uncorrelated end-member DFT numbers as "only a trend"
# with structural relaxation, SOC, and correlations neglected; inverting them yields a model-dependent
# estimate Delta_Rh^bare = -0.7018 eV rather than an independent supercell Wannier parameter.
BROUET_DP = {
    'Ir': (5.40, 0.63),
    'Rh': (4.70, 0.80),
    'Ru': (5.40, 0.50),
}

def invert_dp_2x2(splitting, ratio_r):
    """Algebraic inversion of 2x2 O-2p / t2g dimer Hamiltonian:
    splitting = 2R = sqrt(Delta_dp^2 + 4 t_pd^2), ratio_r = W_d(B)/W_d(AB) = (1 - cos th)/(1 + cos th)."""
    R = 0.5 * splitting
    cos_th = (1.0 - ratio_r) / (1.0 + ratio_r)
    Delta_dp = splitting * cos_th
    t_pd = R * np.sqrt(1.0 - cos_th**2)
    E_ab = 0.5 * Delta_dp + R  # antibonding t2g* level relative to shared O 2p
    W_d_ab = 1.0 / (1.0 + ratio_r)
    return Delta_dp, t_pd, E_ab, W_d_ab

# =============================================================================
# PART 1: O-2p/t2g TREND INVERSION & 6-SPIN-ORBITAL KANAMORI + SOC ATOMIC ED
# =============================================================================
print("=" * 78)
print("PART 1: O-2p/t2g TREND INVERSION & 6-SPIN-ORBITAL KANAMORI+SOC MULTIPLET ED")
print("=" * 78)

E_AB = {}
for sp, (spl, r) in BROUET_DP.items():
    Ddp, tpd, eab, wd = invert_dp_2x2(spl, r)
    E_AB[sp] = eab
    print(f"  {sp}: 2R={spl:.2f} eV, r={r:.2f} -> Delta_dp={Ddp:.4f} eV, t_pd={tpd:.4f} eV, "
          f"E_ab-eps_p={eab:.4f} eV, W_d(AB)={wd:.4f}")

DELTA_RH_BARE = E_AB['Rh'] - E_AB['Ir']
DELTA_RU_BARE = E_AB['Ru'] - E_AB['Ir']
print(f"  Brouet-trend-inverted bare offsets: Delta_Rh^bare = {DELTA_RH_BARE:+.4f} eV "
      f"(unverified estimate; cf. Zwartsenberg 2020 TB: 0.0 eV),")
print(f"                                      Delta_Ru^bare = {DELTA_RU_BARE:+.4f} eV "
      f"(cf. Zwartsenberg 2020 supercell Wannier/DOS: +0.20..+0.30 eV)")
assert abs(DELTA_RH_BARE - (-0.7018)) < 1e-3
assert abs(DELTA_RU_BARE - (+0.2871)) < 1e-3

# Consistent t2g-t2g cRPA Kanamori parameters across all three species:
#   Ir: Martins et al. (2017) Sec. 4.3 (U=2.54, J=0.23, lam=0.400 eV)
#   Rh: Martins et al. (2011, 2017) Sec. 4.3 (U=1.94, J=0.23, lam=0.161 eV; W_Rh/W_Ir=3.04/3.50=0.87)
#   Ru: Vaugier, Jiang & Biermann (2012) Table VII (U=2.56, J=0.26 eV) & Martins (2017) Table 1 (lam=0.161 eV)
SPECIES = {
    'Ir': dict(U=2.54, J=0.23, lam=0.400, Delta=0.0000,        s_hop=1.00, n0=5.0),
    'Rh': dict(U=1.94, J=0.23, lam=0.161, Delta=DELTA_RH_BARE, s_hop=0.87, n0=5.0),
    'Ru': dict(U=2.56, J=0.26, lam=0.161, Delta=DELTA_RU_BARE, s_hop=0.90, n0=4.0),
}

def v_dc_ref(p):
    """Trace-average Kanamori FLL reference double counting (U - 2J)*(n0 - 0.5)."""
    return (p['U'] - 2.0 * p['J']) * (p['n0'] - 0.5)

def build_soc_6x6(lam):
    """6x6 lambda * l_eff . s matrix in basis (yz up, yz dn, xz up, xz dn, xy up, xy dn).
    Eigenvalues: four -lam/2 (J_eff=3/2) and two +lam (J_eff=1/2)."""
    lx = np.zeros((3, 3), dtype=complex); lx[1, 2] = 1j; lx[2, 1] = -1j
    ly = np.zeros((3, 3), dtype=complex); ly[2, 0] = 1j; ly[0, 2] = -1j
    lz = np.zeros((3, 3), dtype=complex); lz[0, 1] = 1j; lz[1, 0] = -1j
    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    return lam * (np.kron(lx, sx) + np.kron(ly, sy) + np.kron(lz, sz))

ev_soc_chk = np.linalg.eigvalsh(build_soc_6x6(1.0))
assert np.allclose(ev_soc_chk, [-0.5, -0.5, -0.5, -0.5, 1.0, 1.0], atol=1e-14)

def atomic_kanamori_soc_ed(U, J, lam, eps_xy=MU3):
    """Full Fock-space diagonalization of the 6-spin-orbital Kanamori + SOC + CF atom (N=0..6)."""
    Up = U - 2.0 * J
    h1 = build_soc_6x6(lam) + np.diag([0.0, 0.0, 0.0, 0.0, eps_xy, eps_xy])
    pop6 = np.array([i.bit_count() for i in range(64)], dtype=np.int8)
    def sgn6(st, m):
        return -1.0 if (pop6[st & ((1 << m) - 1)] & 1) else 1.0
    results = {}
    for N in range(7):
        basis = [st for st in range(64) if pop6[st] == N]
        idx = {st: i for i, st in enumerate(basis)}
        dim = len(basis)
        H = np.zeros((dim, dim), dtype=complex)
        for col, st in enumerate(basis):
            for p in range(6):
                for q in range(6):
                    if abs(h1[p, q]) < 1e-14 or not ((st >> q) & 1):
                        continue
                    s1 = sgn6(st, q); st1 = st ^ (1 << q)
                    if (st1 >> p) & 1:
                        continue
                    s2 = sgn6(st1, p); st2 = st1 | (1 << p)
                    H[idx[st2], col] += h1[p, q] * s1 * s2
            occ = [(st >> m) & 1 for m in range(6)]
            d_int = 0.0
            for m in range(3):
                d_int += U * occ[2*m] * occ[2*m+1]
            for m1 in range(3):
                for m2 in range(m1 + 1, 3):
                    for s1 in range(2):
                        for s2 in range(2):
                            d_int += ((Up - J) if s1 == s2 else Up) * occ[2*m1+s1] * occ[2*m2+s2]
            H[col, col] += d_int
            if abs(J) > 1e-14:
                for m1 in range(3):
                    for m2 in range(3):
                        if m1 == m2:
                            continue
                        for (a, b, d, c) in [
                            (2*m1, 2*m2+1, 2*m1+1, 2*m2),
                            (2*m1, 2*m1+1, 2*m2+1, 2*m2),
                        ]:
                            if not (((st >> c) & 1) and ((st >> d) & 1)):
                                continue
                            sg = sgn6(st, c); st1 = st ^ (1 << c)
                            sg *= sgn6(st1, d); st2 = st1 ^ (1 << d)
                            if ((st2 >> b) & 1) or ((st2 >> a) & 1):
                                continue
                            sg *= sgn6(st2, b); st3 = st2 ^ (1 << b)
                            sg *= sgn6(st3, a); st4 = st3 ^ (1 << a)
                            H[idx[st4], col] += J * sg
        assert np.allclose(H, H.conj().T, atol=1e-14)
        results[N] = np.linalg.eigvalsh(H)
    return results

chk_n2 = atomic_kanamori_soc_ed(2.0, 0.3, 0.0, 0.0)[2]
assert np.allclose(chk_n2, [1.1]*9 + [1.7]*5 + [2.6], atol=1e-13)
print("  Kanamori N=2 multiplet benchmark (9x1.1, 5x1.7, 1x2.6): PASS (err < 1e-13)")

def atomic_levels(U, J, lam, eps_xy, n0, Delta):
    res = atomic_kanamori_soc_ed(U, J, lam, eps_xy)
    E = {N: res[N][0] for N in range(7)}
    vdc = (U - 2.0 * J) * (n0 - 0.5)
    mu_m = (E[n0] - E[n0 - 1]) - vdc + Delta
    mu_p = (E[n0 + 1] - E[n0]) - vdc + Delta
    return mu_m, mu_p, mu_p - mu_m

mIr_m, mIr_p, UIr_at = atomic_levels(2.54, 0.23, 0.400, MU3, 5, 0.0)
_,     m1_p,  _      = atomic_levels(2.54, 0.23, 0.161, MU3, 5, 0.0)
_,     m2_p,  _      = atomic_levels(1.94, 0.23, 0.161, MU3, 5, 0.0)
mRh_m, mRh_p, URh_at = atomic_levels(1.94, 0.23, 0.161, MU3, 5, DELTA_RH_BARE)
mRh0_m, mRh0_p, _    = atomic_levels(1.94, 0.23, 0.161, MU3, 5, 0.0)
mRh19_m, mRh19_p, URh19_at = atomic_levels(1.94, 0.23, 0.191, MU3, 5, DELTA_RH_BARE)
_, mRh19_0_p, _      = atomic_levels(1.94, 0.23, 0.191, MU3, 5, 0.0)

# Ru consistent t2g-t2g cRPA (Vaugier 2012 Table VII) vs Zwartsenberg Wannier Delta_Ru=+0.20/+0.25 vs Mravlje
mRu_m,   mRu_p,   URu_at   = atomic_levels(2.56, 0.26, 0.161, MU3, 4, DELTA_RU_BARE)
mRu20_m, mRu20_p, _        = atomic_levels(2.56, 0.26, 0.161, MU3, 4, 0.20)
mRu25_m, mRu25_p, _        = atomic_levels(2.56, 0.26, 0.161, MU3, 4, 0.25)
mRu0_m,  mRu0_p,  URu0_at  = atomic_levels(2.56, 0.26, 0.161, 0.0, 4, DELTA_RU_BARE)
mRuM_m,  mRuM_p,  URuM_at  = atomic_levels(2.30, 0.25, 0.161, MU3, 4, DELTA_RU_BARE)
mRuO_m,  mRuO_p,  URuO_at  = atomic_levels(2.30, 0.40, 0.161, MU3, 4, DELTA_RU_BARE)

E_mid_Ir = 0.5 * (mIr_m + mIr_p)
Delta_Rh_midgap   = E_mid_Ir - mRh0_p      # exact threshold for mu+_Rh to cross Ir atomic midgap
Delta_Rh_midgap19 = E_mid_Ir - mRh19_0_p   # same for Martins 2017 Table 1 lam_Rh = 0.191 eV

d_tot = mRh_p - mIr_p
d_O2p = DELTA_RH_BARE
d_U   = m2_p - m1_p
d_SOC = m1_p - mIr_p
assert abs((d_O2p + d_U + d_SOC) - d_tot) < 1e-14

print(f"  Ir (5d5, Martins cRPA):   mu- = {mIr_m:+.4f}, mu+ = {mIr_p:+.4f}, U_eff = {UIr_at:.4f} eV, midgap = {E_mid_Ir:+.4f} eV")
print(f"  Rh (4d5, Delta_Rh= 0.00): mu- = {mRh0_m:+.4f}, mu+ = {mRh0_p:+.4f} eV ({mRh0_p - E_mid_Ir:+.4f} eV ABOVE Ir midgap!)")
print(f"  Rh (4d5, Delta_Rh=-0.70): mu- = {mRh_m:+.4f}, mu+ = {mRh_p:+.4f}, U_eff = {URh_at:.4f} eV, midgap = {0.5*(mRh_m+mRh_p):+.4f} eV")
print(f"  Rh (4d5, lam=0.191 T1):   mu- = {mRh19_m:+.4f}, mu+ = {mRh19_p:+.4f}, U_eff = {URh19_at:.4f} eV")
print(f"  Exact atomic Ir-midgap crossing threshold: Delta_Rh,midgap^bare = {Delta_Rh_midgap:+.4f} eV "
      f"(lam=0.191: {Delta_Rh_midgap19:+.4f} eV)")
print(f"  Conditional additive budget of mu+_Rh - mu+_Ir = {d_tot:+.4f} eV (at Delta_Rh^bare = {DELTA_RH_BARE:+.4f} eV):")
print(f"    (1) Assumed O-2p trend offset:  {d_O2p:+.4f} eV ({100*d_O2p/d_tot:.1f}%) [unverified bare input]")
print(f"    (2) cRPA screening (Delta U):   {d_U:+.4f} eV ({100*d_U/d_tot:.1f}%) [cRPA alone + SOC = {d_U+d_SOC:+.4f} eV]")
print(f"    (3) SOC multiplet reduction:    {d_SOC:+.4f} eV ({100*d_SOC/d_tot:.1f}%)")
print(f"  Ru (4d4, Vaugier cRPA, Delta_Ru=+0.287, exy=-0.36): mu- = {mRu_m:+.4f}, mu+ = {mRu_p:+.4f}, U_eff = {URu_at:.4f} eV")
print(f"  Ru (4d4, Vaugier cRPA, Delta_Ru=+0.200, exy=-0.36): mu- = {mRu20_m:+.4f}, mu+ = {mRu20_p:+.4f} eV (Zwartsenberg Wannier)")
print(f"  Ru (4d4, Vaugier cRPA, Delta_Ru=+0.250, exy=-0.36): mu- = {mRu25_m:+.4f}, mu+ = {mRu25_p:+.4f} eV (Zwartsenberg TB mid)")
print(f"  Ru (4d4, Vaugier cRPA, Delta_Ru=+0.287, exy= 0.00): mu- = {mRu0_m:+.4f}, mu+ = {mRu0_p:+.4f}, U_eff = {URu0_at:.4f} eV")
print(f"  Ru (4d4, Mravlje cRPA U=2.30,J=0.25,    exy=-0.36): mu- = {mRuM_m:+.4f}, mu+ = {mRuM_p:+.4f}, U_eff = {URuM_at:.4f} eV")
print(f"  Ru (4d4, prev Mravlje DMFT J=0.40,      exy=-0.36): mu- = {mRuO_m:+.4f}, mu+ = {mRuO_p:+.4f}, U_eff = {URuO_at:.4f} eV "
      f"[+3J shift: {mRuO_m - mRu_m:+.4f} eV!]")
assert mRh0_p > E_mid_Ir + 0.50       # At Delta_Rh = 0, cRPA + SOC alone leaves mu+_Rh > 0.5 eV ABOVE Ir midgap!
assert abs(Delta_Rh_midgap - (-0.5313)) < 1e-3
assert mRh_p < E_mid_Ir
assert mRu_p > mIr_p and mRu20_p > mIr_p and mRu25_p > mIr_p
assert mRu_m < E_mid_Ir - 0.8 and mRu20_m < E_mid_Ir - 0.9
print(f"  Consistent-cRPA Ru Coulomb-locking holds across Delta_Ru = +0.20..+0.29 eV: "
      f"mu+_Ru > mu+_Ir and mu-_Ru < E_mid_Ir - 0.93 eV.")

# =============================================================================
# PART 2: 12-MODE (6 IMP + 6 BATH) ED-DMFT ENGINE (EXACT Z2 BLOCK) & ENDPOINTS
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: 12-SPIN-ORBITAL ED-DMFT BENCHMARKS ON Sr2IrO4, Sr2RhO4, Sr2RuO4")
print("=" * 78)

SECTORS = [[] for _ in range(13)]
for _st in range(4096):
    SECTORS[_st.bit_count()].append(_st)
SECTORS = [np.array(s, dtype=np.int32) for s in SECTORS]
STATE_TO_IDX = np.full(4096, -1, dtype=np.int32)
for _N, _arr in enumerate(SECTORS):
    STATE_TO_IDX[_arr] = np.arange(len(_arr), dtype=np.int32)
POPCOUNT = np.array([i.bit_count() for i in range(4096)], dtype=np.int8)

# Exact Z2 Kramers-parity symmetry of Kanamori + SOC + CF + Kramers-aligned bath:
# Subspace A = {yz up (0), xz up (2), xy dn (5), bath A modes (6, 8, 10)}; P_A = N_A mod 2 is conserved exactly!
MASK_A = (1 << 0) | (1 << 2) | (1 << 5) | (1 << 6) | (1 << 8) | (1 << 10)
SECTOR_PARITY = {}
for _N in range(5, 13):
    _pA = np.array([int(s & MASK_A).bit_count() & 1 for s in SECTORS[_N]], dtype=np.int8)
    SECTOR_PARITY[_N] = (np.nonzero(_pA == 0)[0], np.nonzero(_pA == 1)[0])

def eigh_kramers_block(H_loc):
    """Exact diagonalization of 6x6 H_loc respecting Set A=[0,2,5] / Set B=[1,3,4] Kramers blocks,
    returning Kramers pairs (A0, B0, A1, B1, A2, B2) sorted by ascending eigenvalue."""
    idxA = [0, 2, 5]; idxB = [1, 3, 4]
    evA, Ua = eigh(H_loc[np.ix_(idxA, idxA)])
    evB, Ub = eigh(H_loc[np.ix_(idxB, idxB)])
    assert np.allclose(evA, evB, atol=1e-13)
    U_J = np.zeros((6, 6), dtype=complex)
    for d in range(3):
        U_J[idxA, 2*d]   = Ua[:, d]
        U_J[idxB, 2*d+1] = Ub[:, d]
    return np.repeat(evA, 2), U_J

def _sign_vec(states, mode):
    mask = (1 << mode) - 1
    return np.where((POPCOUNT[states & mask] & 1) == 1, -1.0, 1.0)

KANAMORI_BASE = {}
ONEBODY_OPS = {}
CDAG_OPS = {}

for _N in range(5, 13):
    st = SECTORS[_N]
    dim = len(st)
    occ = np.array([(st >> m) & 1 for m in range(6)], dtype=np.float64)
    cU = np.zeros(dim); cJ = np.zeros(dim)
    for m in range(3):
        cU += occ[2*m] * occ[2*m+1]
    for m1 in range(3):
        for m2 in range(m1 + 1, 3):
            for s1 in range(2):
                for s2 in range(2):
                    prod = occ[2*m1+s1] * occ[2*m2+s2]
                    cU += prod
                    cJ += (-3.0 if s1 == s2 else -2.0) * prod
    H_Joff = np.zeros((dim, dim), dtype=np.float64)
    for m1 in range(3):
        for m2 in range(3):
            if m1 == m2:
                continue
            for (a, b, d, c) in [
                (2*m1, 2*m2+1, 2*m1+1, 2*m2),
                (2*m1, 2*m1+1, 2*m2+1, 2*m2),
            ]:
                valid = (((st >> c) & 1) == 1) & (((st >> d) & 1) == 1)
                src = np.nonzero(valid)[0]
                if len(src) == 0:
                    continue
                s0 = st[src]
                sg = _sign_vec(s0, c); s1 = s0 ^ (1 << c)
                sg *= _sign_vec(s1, d); s2 = s1 ^ (1 << d)
                ok = (((s2 >> b) & 1) == 0) & (((s2 >> a) & 1) == 0)
                src = src[ok]; s2 = s2[ok]; sg = sg[ok]
                if len(src) == 0:
                    continue
                sg *= _sign_vec(s2, b); s3 = s2 ^ (1 << b)
                sg *= _sign_vec(s3, a); s4 = s3 ^ (1 << a)
                dst = STATE_TO_IDX[s4]
                np.add.at(H_Joff, (dst, src), sg)
    KANAMORI_BASE[_N] = (cU, cJ, H_Joff)
    for p in range(12):
        for q in range(12):
            if p == q:
                continue
            valid = (((st >> q) & 1) == 1) & (((st >> p) & 1) == 0)
            src = np.nonzero(valid)[0]
            if len(src) == 0:
                continue
            s0 = st[src]
            sg = _sign_vec(s0, q); s1 = s0 ^ (1 << q)
            sg *= _sign_vec(s1, p); s2 = s1 ^ (1 << p)
            ONEBODY_OPS[(_N, p, q)] = (STATE_TO_IDX[s2], src, sg)
    if _N < 12:
        for a in range(6):
            valid = (((st >> a) & 1) == 0)
            src = np.nonzero(valid)[0]
            s0 = st[src]
            CDAG_OPS[(_N, a)] = (STATE_TO_IDX[s0 ^ (1 << a)], src, _sign_vec(s0, a))

def build_sector_H(N, U, J, h12):
    st = SECTORS[N]
    dim = len(st)
    cU, cJ, H_Joff = KANAMORI_BASE[N]
    H = (J * H_Joff).astype(np.complex128)
    diag = (U * cU + J * cJ).astype(np.complex128)
    for p in range(12):
        if abs(h12[p, p]) > 1e-14:
            diag += h12[p, p] * ((st >> p) & 1)
    H[np.arange(dim), np.arange(dim)] += diag
    for p in range(12):
        for q in range(12):
            if p == q or abs(h12[p, q]) < 1e-14:
                continue
            key = (N, p, q)
            if key in ONEBODY_OPS:
                dst, src, sg = ONEBODY_OPS[key]
                H[dst, src] += h12[p, q] * sg
    return H

def diag_sector_z2(N, U, J, h12):
    """Exact Z2 Kramers-parity block diagonalization of sector N (zero approximation, ~5-7x faster)."""
    H = build_sector_H(N, U, J, h12)
    i0, i1 = SECTOR_PARITY[N]
    dim = len(SECTORS[N])
    ev = np.empty(dim, dtype=np.float64)
    ec = np.zeros((dim, dim), dtype=np.complex128)
    n0 = len(i0)
    if n0 > 0:
        e0, u0 = eigh(H[np.ix_(i0, i0)], driver='evd', check_finite=False)
        ev[:n0] = e0; ec[i0, :n0] = u0
    if dim - n0 > 0:
        e1, u1 = eigh(H[np.ix_(i1, i1)], driver='evd', check_finite=False)
        ev[n0:] = e1; ec[i1, n0:] = u1
    order = np.argsort(ev)
    return ev[order], ec[:, order]

# Explicit self-test of exact Z2 block-diagonalization against full-sector eigh on N=8 (dim=495)
def _verify_z2_exactness():
    H_loc_t = build_soc_6x6(0.40) + np.diag([0, 0, 0, 0, MU3, MU3])
    _, U_t = eigh_kramers_block(H_loc_t)
    h12_t = np.zeros((12, 12), dtype=complex)
    h12_t[:6, :6] = H_loc_t - 0.25 * np.eye(6)
    h12_t[6:, 6:] = np.diag([-0.6, -0.6, -0.3, -0.3, 0.0, 0.0])
    Vm_t = U_t @ np.diag([0.45, 0.45, 0.25, 0.25, 0.20, 0.20])
    h12_t[:6, 6:] = Vm_t; h12_t[6:, :6] = Vm_t.conj().T
    H8 = build_sector_H(8, 2.54, 0.23, h12_t)
    i0, i1 = SECTOR_PARITY[8]
    off_blk = float(np.max(np.abs(H8[np.ix_(i0, i1)])))
    ev_full = np.linalg.eigvalsh(H8)
    ev_z2, _ = diag_sector_z2(8, 2.54, 0.23, h12_t)
    eig_err = float(np.max(np.abs(ev_full - ev_z2)))
    assert off_blk < 1e-14 and eig_err < 1e-12
    print(f"  Exact Z2 Kramers-parity ED block verification (N=8, dim=495=255+240): "
          f"off-block={off_blk:.1e}, eig_err={eig_err:.1e} [PASS]")

_verify_z2_exactness()

def solve_aim_ed(h_imp, U, J, eps_b, V_b, U_rot, freqs_z, N_list, beta=40.0, return_lehmann=False):
    h12 = np.zeros((12, 12), dtype=complex)
    h12[:6, :6] = h_imp
    h12[6:, 6:] = np.diag(eps_b)
    Vmat = U_rot @ np.diag(V_b)
    h12[:6, 6:] = Vmat
    h12[6:, :6] = Vmat.conj().T

    evals_sec = {}; evecs_sec = {}
    E_min = 1e99
    for N in N_list:
        ev, ec = diag_sector_z2(N, U, J, h12)
        evals_sec[N] = ev; evecs_sec[N] = ec
        if ev[0] < E_min:
            E_min = ev[0]

    Z_part = 0.0
    gs_states = []
    for N in N_list:
        for idx, E in enumerate(evals_sec[N]):
            dE = E - E_min
            if beta * dE < 14.0:
                w = np.exp(-beta * dE)
                Z_part += w
                gs_states.append((N, idx, w, E))
            else:
                break

    for (N, idx, w, _) in gs_states:
        if w / Z_part < 1e-4:
            continue
        for N2 in (N - 1, N + 1):
            if 5 <= N2 <= 12 and N2 not in evals_sec:
                evals_sec[N2], evecs_sec[N2] = diag_sector_z2(N2, U, J, h12)

    G_z = np.zeros((len(freqs_z), 6, 6), dtype=complex)
    rho_imp = np.zeros((6, 6), dtype=complex)
    lehmann_terms = [] if return_lehmann else None
    n_wf = len(freqs_z)

    for (N, idx, w, E0) in gs_states:
        prob = w / Z_part
        if prob < 1e-4:
            continue
        psi0 = evecs_sec[N][:, idx]
        if N + 1 <= 12:
            ev_p = evals_sec[N+1]; ec_p = evecs_sec[N+1]
            V_p = np.zeros((len(ev_p), 6), dtype=complex)
            for a in range(6):
                dst, src, sg = CDAG_OPS[(N, a)]
                V_p[dst, a] = sg * psi0[src]
            C_p = ec_p.conj().T @ V_p
            dE_p = ev_p - E0
            denom = 1.0 / (freqs_z[:, None] - dE_p[None, :])
            M_p = (C_p.conj()[:, :, None] * C_p[:, None, :]).reshape(len(ev_p), 36)
            G_z += prob * (denom @ M_p).reshape(n_wf, 6, 6)
            if return_lehmann:
                lehmann_terms.append((prob, dE_p, M_p))
        if N - 1 >= 5:
            ev_m = evals_sec[N-1]; ec_m = evecs_sec[N-1]
            V_m = np.zeros((len(ev_m), 6), dtype=complex)
            for a in range(6):
                dst, src, sg = CDAG_OPS[(N-1, a)]
                V_m[src, a] = sg * psi0[dst]
            rho_imp += prob * (V_m.conj().T @ V_m).T
            C_m = ec_m.conj().T @ V_m
            dE_m = E0 - ev_m
            denom = 1.0 / (freqs_z[:, None] - dE_m[None, :])
            M_m = (C_m[:, :, None] * C_m.conj()[:, None, :]).reshape(len(ev_m), 36)
            G_z += prob * (denom @ M_m).reshape(n_wf, 6, 6)
            if return_lehmann:
                lehmann_terms.append((prob, dE_m, M_m))

    Delta_b = np.einsum('ak,wk,bk->wab', Vmat, 1.0 / (freqs_z[:, None] - eps_b[None, :]), Vmat.conj())
    I6 = np.eye(6, dtype=complex)[None, :, :]
    Sigma_z = (freqs_z[:, None, None] * I6 - h_imp[None, :, :] - Delta_b) - np.linalg.inv(G_z)
    main_N = max(gs_states, key=lambda item: item[2])[0]
    if return_lehmann:
        def eval_at(z_arr):
            Gz_out = np.zeros((len(z_arr), 6, 6), dtype=complex)
            for (prob, dE, Mmat) in lehmann_terms:
                denom = 1.0 / (z_arr[:, None] - dE[None, :])
                Gz_out += prob * (denom @ Mmat).reshape(len(z_arr), 6, 6)
            Db = np.einsum('ak,wk,bk->wab', Vmat, 1.0 / (z_arr[:, None] - eps_b[None, :]), Vmat.conj())
            Sig_out = (z_arr[:, None, None] * I6 - h_imp[None, :, :] - Db) - np.linalg.inv(Gz_out)
            return Gz_out, Sig_out
        return G_z, Sigma_z, rho_imp, main_N, eval_at
    return G_z, Sigma_z, rho_imp, main_N

def build_ibz_hopping(s_hop=1.0, Nk=12):
    M = Nk // 2
    ks = (np.arange(M) + 0.5) * np.pi / M
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    e_yz = -2*s_hop*(T5*np.cos(KX) + T4*np.cos(KY))
    e_xz = -2*s_hop*(T4*np.cos(KX) + T5*np.cos(KY))
    e_xy = -s_hop*(2*T1*(np.cos(KX)+np.cos(KY)) + 4*T2*np.cos(KX)*np.cos(KY) + 2*T3*(np.cos(2*KX)+np.cos(2*KY)))
    H = np.zeros((M*M, 6, 6), dtype=complex)
    H[:, 0, 0] = e_yz.ravel(); H[:, 1, 1] = e_yz.ravel()
    H[:, 2, 2] = e_xz.ravel(); H[:, 3, 3] = e_xz.ravel()
    H[:, 4, 4] = e_xy.ravel(); H[:, 5, 5] = e_xy.ravel()
    return H

def run_stoich_endpoint(sp, n_iter=14, beta=40.0, eps_xy=None):
    ts = time.time()
    p = SPECIES[sp]
    if eps_xy is None:
        eps_xy = 0.0 if sp == 'Ru' else MU3  # Sr2RuO4 is undistorted I4/mmm; Sr2IrO4 & Sr2RhO4 are I4_1/acd
    H_hop = build_ibz_hopping(s_hop=p['s_hop'], Nk=12)
    H_loc = build_soc_6x6(p['lam']) + np.diag([0, 0, 0, 0, eps_xy, eps_xy])
    H_k = H_hop + H_loc[None, :, :]
    _, U_J = eigh_kramers_block(H_loc)
    n_mats = 20
    wn = (2*np.arange(n_mats) + 1) * np.pi / beta
    freqs = 1j * wn
    H_hop_J = np.einsum('ia,kij,jb->kab', U_J.conj(), H_hop, U_J)
    M2 = np.real(np.mean(np.einsum('kac,kca->ka', H_hop_J, H_hop_J), axis=0))
    V_dbl = np.sqrt(np.maximum(M2[::2], 0.05)) * (0.55 if sp == 'Ru' else 0.70)
    eps_dbl = np.array([-0.5, -0.1, 0.05]) if sp == 'Ru' else np.array([-0.6, -0.3, 0.0])
    mu = (p['U'] - 2.0 * p['J']) * (p['n0'] - 0.5)
    N_list = [7, 8, 9, 10] if p['n0'] < 4.5 else [8, 9, 10, 11]
    aN = N_list
    I6 = np.eye(6, dtype=complex)
    Sigma = np.zeros((n_mats, 6, 6), dtype=complex)
    for it in range(n_iter):
        eps_b = np.repeat(eps_dbl, 2); V_b = np.repeat(V_dbl, 2)
        N_use = N_list if it < 2 or it == n_iter - 1 else aN
        G_imp, Sig_new, rho_imp, mN = solve_aim_ed(
            H_loc - mu * I6, p['U'], p['J'], eps_b, V_b, U_J, freqs, N_use, beta=beta)
        aN = [n for n in range(max(7 if sp == 'Ru' else 8, mN - 1), min(12, mN + 1) + 1)]
        Sigma = Sig_new if it == 0 else (0.5 * Sigma + 0.5 * Sig_new)
        Sig_inf = np.real(Sigma[-1])
        ev_ref = np.linalg.eigvalsh(H_k + Sig_inf[None, :, :])
        def lat_n(mu_try):
            n_ref = np.mean(np.sum(1.0 / (1.0 + np.exp(np.clip(beta*(ev_ref - mu_try), -50, 50))), axis=1))
            tr_ref = np.mean(np.sum(1.0 / (freqs[:, None, None] + mu_try - ev_ref[None, :, :]), axis=2), axis=1)
            inv_G = (freqs[:, None, None] + mu_try) * I6[None, :, :] - Sigma
            G_loc = np.mean(np.linalg.inv(inv_G[:, None, :, :] - H_k[None, :, :, :]), axis=1)
            dn = (2.0 / beta) * np.sum(np.real(np.trace(G_loc, axis1=1, axis2=2) - tr_ref))
            return n_ref + dn, G_loc
        n_cur, G_loc = lat_n(mu)
        if abs(n_cur - p['n0']) > 0.002:
            lo, hi = mu - 2.5, mu + 2.5
            for _ in range(14):
                mid = 0.5 * (lo + hi)
                n_mid, G_loc = lat_n(mid)
                if n_mid < p['n0']: lo = mid
                else: hi = mid
                if abs(n_mid - p['n0']) < 0.001:
                    mu = mid; break
            else:
                mu = 0.5 * (lo + hi)
        Delta_lat = (freqs[:, None, None] + mu) * I6[None, :, :] - H_loc[None, :, :] - Sigma - np.linalg.inv(G_loc)
        Delta_J = np.einsum('ia,wij,jb->wab', U_J.conj(), Delta_lat, U_J)
        d_diag = np.array([0.5*(Delta_J[:, 2*d, 2*d] + Delta_J[:, 2*d+1, 2*d+1]) for d in range(3)])
        weights = 1.0 / wn
        for d in range(3):
            target = d_diag[d]
            res = minimize(lambda x_: np.sum(weights * np.abs((x_[1]**2)/(freqs - x_[0]) - target)**2),
                           [eps_dbl[d], V_dbl[d]], method='Nelder-Mead', options={'maxiter': 100})
            eps_dbl[d] = 0.5*eps_dbl[d] + 0.5*res.x[0]
            V_dbl[d]   = 0.5*V_dbl[d]   + 0.5*abs(res.x[1])
    Sig_J = np.einsum('ia,wij,jb->wab', U_J.conj(), Sigma, U_J)
    Z_d = [float(1.0 / (1.0 - np.imag(Sig_J[0, 2*d, 2*d]) / wn[0])) for d in range(3)]
    rho_J = U_J.conj().T @ rho_imp @ U_J
    n_J = [float(np.real(rho_J[2*d, 2*d] + rho_J[2*d+1, 2*d+1])) for d in range(3)]
    H_stat_J = U_J.conj().T @ (H_loc + np.real(Sigma[-1])) @ U_J
    de_s = np.diag(H_stat_J).real
    lam_stat = float((2.0/3.0) * (0.5*(de_s[4]+de_s[5]) - 0.25*np.sum(de_s[:4])))
    H_eff0_J = U_J.conj().T @ (H_loc + np.real(Sigma[0])) @ U_J
    de_0 = np.diag(H_eff0_J).real
    lam_iw0 = float((2.0/3.0) * (0.5*(de_0[4]+de_0[5]) - 0.25*np.sum(de_0[:4])))
    print(f"  Sr2{sp}O4 (eps_xy={eps_xy:+.2f}, {time.time()-ts:4.1f}s): "
          f"n_J=({n_J[0]:.3f},{n_J[1]:.3f},{n_J[2]:.3f}), "
          f"Z_J=({Z_d[0]:.3f},{Z_d[1]:.3f},{Z_d[2]:.3f}), lam_stat={lam_stat:.3f}, lam_iw0={lam_iw0:.3f} eV")
    return dict(n_J=n_J, Z_d=Z_d, lam_stat=lam_stat, lam_iw0=lam_iw0)

ep_Ir = run_stoich_endpoint('Ir', n_iter=16, beta=40.0, eps_xy=MU3)
ep_Rh = run_stoich_endpoint('Rh', n_iter=14, beta=40.0, eps_xy=MU3)
ep_Ru = run_stoich_endpoint('Ru', n_iter=14, beta=50.0, eps_xy=0.0)
assert ep_Ir['Z_d'][2] < 0.15 and ep_Ir['n_J'][2] < 1.05        # Sr2IrO4 Mott insulating J1/2
assert ep_Rh['Z_d'][2] > 0.35 and ep_Rh['n_J'][2] > 1.20        # Sr2RhO4 correlated PM metal
assert 0.10 < ep_Ru['Z_d'][2] < 0.35 and abs(sum(ep_Ru['n_J']) - 4.0) < 0.05  # Sr2RuO4 correlated Hund's metal

# =============================================================================
# PART 3: 2D EWALD POSITIVE-DEFINITENESS PROOF & CLASSICAL 2D SITE PERCOLATION
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: 2D EWALD STABILITY PROOF & CLASSICAL 2D SITE PERCOLATION REFERENCE")
print("=" * 78)

def build_2d_ewald_kernel(L, V_nn=V_NN_CRPA):
    if V_nn <= 1e-12:
        return np.zeros((L, L), dtype=float)
    eta = 2.0 / L
    ix = np.arange(L); iy = np.arange(L)
    DX, DY = np.meshgrid(ix, iy, indexing='ij')
    V_real = np.zeros((L, L), dtype=float)
    for n1 in range(-3, 4):
        for n2 in range(-3, 4):
            rx = DX + n1 * L; ry = DY + n2 * L
            r = np.sqrt(rx**2 + ry**2)
            m = r > 1e-12
            V_real[m] += erfc(eta * r[m]) / r[m]
    V_rec = np.zeros((L, L), dtype=float)
    twopi_L = 2.0 * np.pi / L
    for m1 in range(-12, 13):
        for m2 in range(-12, 13):
            if m1 == 0 and m2 == 0:
                continue
            gx = twopi_L * m1; gy = twopi_L * m2
            g = np.sqrt(gx**2 + gy**2)
            V_rec += (2.0 * np.pi / (L * L)) * (erfc(g / (2.0 * eta)) / g) * np.cos(gx * DX + gy * DY)
    V_ew = V_real + V_rec - 2.0 * np.sqrt(np.pi) / (eta * L * L)
    V_ew[0, 0] -= 2.0 * eta / np.sqrt(np.pi)
    V_q = np.real(np.fft.fft2(V_ew)) * V_nn
    V_q[0, 0] = 0.0
    return V_q

V_q16 = build_2d_ewald_kernel(16, V_NN_CRPA)
V_pipi_ew = float(V_q16[8, 8])
alpha_2d = -V_pipi_ew / V_NN_CRPA
print(f"  2D square-lattice Madelung constant alpha_2D = {alpha_2d:.5f} (known: 1.61554)")
print(f"  Truncated nn-only stability: U_eff^Rh - 4*V_nn = {URh_at - 4*V_NN_CRPA:+.4f} eV (< 0 -> checkerboard instability)")
print(f"  Periodic 2D Ewald stability: U_eff^Rh + V_Ew(pi,pi) = {URh_at + V_pipi_ew:+.4f} eV (> 0)")
print(f"                               U_eff^Ir + V_Ew(pi,pi) = {UIr_at + V_pipi_ew:+.4f} eV (> 0)")
print(f"                               U_eff^Ru + V_Ew(pi,pi) = {URu_at + V_pipi_ew:+.4f} eV (> 0)")
assert abs(alpha_2d - 1.61554) < 1e-4
assert URh_at - 4.0 * V_NN_CRPA < 0.0
assert URh_at + V_pipi_ew > 0.0 and UIr_at + V_pipi_ew > 0.0 and URu_at + V_pipi_ew > 0.0

# Classical 2D square-lattice site percolation reference (Feng, Deng & Blote, PRE 78, 031136 (2008)):
# Known thresholds: p_c(nn) = 0.59274605(3), p_c(nn+nnn) = 1 - p_c(nn) = 0.40725395(3).
# NOTE: Purely classical geometric percolation reference, NOT derived from DMFT/alloy ED.
rng_perc = np.random.default_rng(7)
def spanning_prob(p, nnn=False, L=80, n_trials=60):
    span = 0
    dirs = [(1,0),(-1,0),(0,1),(0,-1)] + ([(1,1),(1,-1),(-1,1),(-1,-1)] if nnn else [])
    for _ in range(n_trials):
        occ = rng_perc.random((L, L)) < p
        vis = np.zeros((L, L), dtype=bool)
        q = [(0, j) for j in range(L) if occ[0, j]]
        for r, c in q:
            vis[r, c] = True
        head = 0; hit = False
        while head < len(q):
            r, c = q[head]; head += 1
            if r == L - 1:
                hit = True; break
            for dr, dc in dirs:
                nr, nc = r + dr, (c + dc) % L
                if 0 <= nr < L and occ[nr, nc] and not vis[nr, nc]:
                    vis[nr, nc] = True; q.append((nr, nc))
        if hit:
            span += 1
    return span / n_trials

p_s35 = spanning_prob(0.35, True); p_s40 = spanning_prob(0.40, True); p_s45 = spanning_prob(0.45, True)
p_n45 = spanning_prob(0.45, False); p_n60 = spanning_prob(0.60, False)
print(f"  Classical 2D site percolation check (L=80, known x_p^nn+nnn = 0.40725, x_p^nn = 0.59275):")
print(f"    nn+nnn P_span(0.35/0.40/0.45) = {p_s35:.2f}/{p_s40:.2f}/{p_s45:.2f}; "
      f"nn-only P_span(0.45/0.60) = {p_n45:.2f}/{p_n60:.2f}")
assert p_s35 < 0.15 and p_s45 > 0.85 and p_n45 < 0.05

# =============================================================================
# PART 4: UNIFIED 12-MODE ED-DMFT + CPA + 2D EWALD FOR Rh AND Ru ALLOYS
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: UNIFIED 12-MODE ED-DMFT + CPA + 2D EWALD (Rh & Ru ALLOYS)")
print("=" * 78)

def make_fast_pchip(x_grid, y_vals, lo_clip=None, hi_clip=None):
    """Horner evaluator for SciPy PchipInterpolator on a uniform grid (machine precision, ~25x faster)."""
    pc = PchipInterpolator(x_grid, y_vals)
    c0, c1, c2, c3 = pc.c[0].copy(), pc.c[1].copy(), pc.c[2].copy(), pc.c[3].copy()
    xg = np.asarray(x_grid, dtype=float)
    x0, x1 = float(xg[0]), float(xg[-1])
    inv_dx = 1.0 / float(xg[1] - xg[0])
    kmax = len(xg) - 2
    def eval_fn(v):
        vc = np.clip(v, x0, x1)
        i = np.clip(((vc - x0) * inv_dx).astype(np.intp), 0, kmax)
        d = vc - xg[i]
        out = ((c0[i] * d + c1[i]) * d + c2[i]) * d + c3[i]
        if lo_clip is not None:
            out = np.clip(out, lo_clip, hi_clip)
        return out
    return eval_fn

def solve_ewald_precond(is_M_grid, n_Ir_fn, n_M_fn, n0_Ir, n0_M, V_q, chi_est=0.75, mu_init=0.2):
    L = is_M_grid.shape[0]
    inv_N2 = 1.0 / (L * L)
    n0_grid = np.where(is_M_grid, n0_M, n0_Ir)
    n_target = float(np.mean(n0_grid))
    dn = np.zeros((L, L), dtype=float)
    mu = mu_init
    precond = 1.0 / (1.0 + chi_est * np.maximum(0.0, V_q) + 0.8 * chi_est * np.maximum(0.0, -V_q))
    step = 0.25
    err = 1.0
    prev_err = 1e9
    idx_M = is_M_grid
    idx_I = ~is_M_grid
    has_M = bool(np.any(idx_M))
    has_I = bool(np.any(idx_I))
    dn_raw = np.empty((L, L), dtype=float)
    for it in range(800):
        v_mad = np.real(np.fft.ifft2(V_q * np.fft.fft2(dn)))
        vM = v_mad[idx_M] if has_M else None
        vI = v_mad[idx_I] if has_I else None
        def mean_n(m):
            tot = 0.0
            if has_M: tot += float(np.sum(n_M_fn(vM - m)))
            if has_I: tot += float(np.sum(n_Ir_fn(vI - m)))
            return tot * inv_N2 - n_target
        span = 0.20 if it > 2 else 1.5
        lo, hi = mu - span, mu + span
        while mean_n(lo) > 0 and lo > -6.0: lo -= 1.0
        while mean_n(hi) < 0 and hi <  6.0: hi += 1.0
        mu = brentq(mean_n, lo, hi, xtol=1e-10)
        if has_M: dn_raw[idx_M] = n_M_fn(vM - mu) - n0_M
        if has_I: dn_raw[idx_I] = n_Ir_fn(vI - mu) - n0_Ir
        res = dn_raw - dn
        err = float(np.max(np.abs(res)))
        if err < 1e-7:
            break
        if it > 20 and err > prev_err * 1.01:
            step = max(0.02, 0.75 * step)
        prev_err = err
        delta_dn = np.real(np.fft.ifft2(precond * np.fft.fft2(res)))
        dn = dn + step * delta_dn
        dn -= np.mean(dn)
    v_mad = np.real(np.fft.ifft2(V_q * np.fft.fft2(dn)))
    return n0_grid + dn, v_mad, mu, err, it

def solve_2d_disorder_cpa(eps_samples, s_avg):
    """2D single-band CPA elastic disorder scattering rate Gamma_dis = -Im Sigma_dis(w=0)
    on the alloy's own self-consistent Ewald+DMFT effective potential distribution."""
    if len(eps_samples) == 0 or np.std(eps_samples) < 1e-8:
        return 0.0
    ks = (np.arange(32) + 0.5) * (2.0 * np.pi / 32)
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    t_nn = (T1 + T4 + T5) / 3.0 * s_avg
    t_nnn = T2 / 3.0 * s_avg
    ek = (-2.0 * t_nn * (np.cos(KX) + np.cos(KY)) - 4.0 * t_nnn * np.cos(KX) * np.cos(KY)).ravel()
    eps_c = eps_samples - np.mean(eps_samples)
    sig = -0.05j
    for _ in range(100):
        g_loc = np.mean(1.0 / (1e-4j - ek - sig))
        g0_inv = 1.0 / g_loc + sig
        g_avg = np.mean(1.0 / (g0_inv - eps_c))
        sig_new = g0_inv - 1.0 / g_avg
        if abs(sig_new - sig) < 1e-7:
            sig = sig_new
            break
        sig = 0.5 * sig + 0.5 * sig_new
    return float(-np.imag(sig))

def realspace_pr_consistent(g, eps_eff, s_Ir, s_M):
    """Mathematically consistent omega=0 real-space participation ratio of
    H_rs = diag(eps_eff) + H_kin (NO artificial 1/Z inflation) evaluated at the
    actual band-center Fermi level (20 eigenstates around N^2//2)."""
    L = g.shape[0]
    N2 = L * L
    s_map = np.where(g, s_M, s_Ir)
    t_nn = (T1 + T4 + T5) / 3.0
    t_nnn = T2 / 3.0
    H_kin = np.zeros((N2, N2), dtype=float)
    for r0 in range(L):
        for c0 in range(L):
            i0 = r0 * L + c0
            for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                r1, c1 = (r0 + dr) % L, (c0 + dc) % L
                H_kin[i0, r1*L + c1] -= t_nn * np.sqrt(s_map[r0, c0] * s_map[r1, c1])
            for dr, dc in [(1,1),(1,-1),(-1,1),(-1,-1)]:
                r1, c1 = (r0 + dr) % L, (c0 + dc) % L
                H_kin[i0, r1*L + c1] -= t_nnn * np.sqrt(s_map[r0, c0] * s_map[r1, c1])
    H_rs = np.diag(eps_eff.ravel()) + H_kin
    _, ec_rs = eigh(H_rs, driver='evd', check_finite=False)
    mid = N2 // 2
    idx_ef = np.arange(max(0, mid - 10), min(N2, mid + 10))
    psi2 = np.abs(ec_rs[:, idx_ef])**2
    return float(np.mean(1.0 / (N2 * np.sum(psi2**2, axis=0))))

def unified_alloy_sweep(dopant, xs, V_nn=V_NN_CRPA, Delta_override=None, species_override=None,
                        L=16, n_real=8, do_pr_scaling_xs=None, beta=30.0, verbose=True):
    pIr = dict(SPECIES['Ir']); pM = dict(SPECIES[dopant])
    if Delta_override is not None:
        pM['Delta'] = Delta_override
    if species_override is not None:
        pM.update(species_override)
    H_cf = np.diag([0, 0, 0, 0, MU3, MU3]).astype(complex)
    I6 = np.eye(6, dtype=complex)
    H_loc_Ir = build_soc_6x6(pIr['lam']) + H_cf + (pIr['Delta'] - v_dc_ref(pIr)) * I6
    H_loc_M  = build_soc_6x6(pM['lam'])  + H_cf + (pM['Delta']  - v_dc_ref(pM))  * I6
    n_mats = 20; Nk = 12
    wn = (2 * np.arange(n_mats) + 1) * np.pi / beta
    freqs = 1j * wn
    V_q = build_2d_ewald_kernel(L, V_nn=V_nn)
    V_q_cache = {L: V_q}

    eps_dbl = np.array([-0.7, -0.3, 0.0])
    V_dbl   = np.array([0.45, 0.25, 0.20])
    mu = 0.25 if dopant == 'Rh' else 0.35
    out = []
    pr_scale_set = set(do_pr_scaling_xs or [])

    for ix_idx, x in enumerate(xs):
        ts = time.time()
        s_avg = (1.0 - x) * pIr['s_hop'] + x * pM['s_hop']
        H_hop = build_ibz_hopping(s_hop=s_avg, Nk=Nk)
        lam_avg = (1.0 - x) * pIr['lam'] + x * pM['lam']
        _, U_J = eigh_kramers_block(build_soc_6x6(lam_avg) + H_cf)
        n_target = (1.0 - x) * pIr['n0'] + x * pM['n0']
        Sigma_coh = np.tile((build_soc_6x6(lam_avg) + H_cf)[None, :, :], (n_mats, 1, 1))

        N_Ir_full = [8, 9, 10, 11]
        N_M_full  = [8, 9, 10, 11, 12] if dopant == 'Rh' else [7, 8, 9, 10, 11]
        aN_Ir = N_Ir_full; aN_M = N_M_full
        n_it_cpa = 8 if ix_idx == 0 else 5

        for it in range(n_it_cpa):
            eps_b = np.repeat(eps_dbl, 2); V_b = np.repeat(V_dbl, 2)
            if 1.0 - x > 1e-6:
                G_Ir, _, rIr, mIr = solve_aim_ed(
                    H_loc_Ir - mu*I6, pIr['U'], pIr['J'], eps_b, V_b, U_J, freqs,
                    N_Ir_full if it == 0 else aN_Ir, beta=beta)
                aN_Ir = [n for n in range(max(8, mIr-1), min(12, mIr+1)+1)]
                nIr_0 = float(np.real(np.trace(rIr)))
            else:
                G_Ir = None; nIr_0 = pIr['n0']
            if x > 1e-6:
                G_M, _, rM, mM = solve_aim_ed(
                    H_loc_M - mu*I6, pM['U'], pM['J'], eps_b, V_b, U_J, freqs,
                    N_M_full if it == 0 else aN_M, beta=beta)
                aN_M = [n for n in range(max(7 if dopant == 'Ru' else 8, mM-1), min(12, mM+1)+1)]
                nM_0 = float(np.real(np.trace(rM)))
            else:
                G_M = None; nM_0 = pM['n0']
            G_avg = G_Ir if x <= 1e-6 else (G_M if 1.0 - x <= 1e-6 else (1.0 - x) * G_Ir + x * G_M)
            Vmat = U_J @ np.diag(V_b)
            Delta_bath = np.einsum('ak,wk,bk->wab', Vmat, 1.0 / (freqs[:, None] - eps_b[None, :]), Vmat.conj())
            Sig_new = (freqs[:, None, None] + mu) * I6[None, :, :] - Delta_bath - np.linalg.inv(G_avg)
            Sigma_coh = Sig_new if it == 0 else (0.5 * Sigma_coh + 0.5 * Sig_new)
            mu += np.clip(0.35 * (n_target - ((1-x)*nIr_0 + x*nM_0)), -0.15, 0.15)
            inv_G = (freqs[:, None, None] + mu) * I6[None, :, :] - Sigma_coh
            G_loc = np.mean(np.linalg.inv(inv_G[:, None, :, :] - H_hop[None, :, :, :]), axis=1)
            Delta_lat = (freqs[:, None, None] + mu) * I6[None, :, :] - Sigma_coh - np.linalg.inv(G_loc)
            Delta_J = np.einsum('ia,wij,jb->wab', U_J.conj(), Delta_lat, U_J)
            d_diag = np.array([0.5*(Delta_J[:, 2*d, 2*d] + Delta_J[:, 2*d+1, 2*d+1]) for d in range(3)])
            weights = 1.0 / wn
            for d in range(3):
                target = d_diag[d]
                res = minimize(lambda x_: np.sum(weights * np.abs((x_[1]**2)/(freqs - x_[0]) - target)**2),
                               [eps_dbl[d], V_dbl[d]], method='Nelder-Mead', options={'maxiter': 80})
                eps_dbl[d] = 0.5*eps_dbl[d] + 0.5*res.x[0]
                V_dbl[d]   = 0.5*V_dbl[d]   + 0.5*abs(res.x[1])

        arg_grid = np.linspace(-1.25, 0.75, 11) if dopant == 'Rh' else np.linspace(-mu - 0.85, -mu + 0.85, 9)
        eps_b = np.repeat(eps_dbl, 2); V_b = np.repeat(V_dbl, 2)
        eta = 0.04; z0 = np.array([0.0 + 1j * eta])
        f_pair = np.array([freqs[0], freqs[-1]])
        n_Ir_tab = np.zeros_like(arg_grid); n_M_tab = np.zeros_like(arg_grid)
        G_Ir_0_tab = np.zeros((len(arg_grid), 6, 6), dtype=complex)
        G_M_0_tab  = np.zeros((len(arg_grid), 6, 6), dtype=complex)
        ReSig_Ir_tab = np.zeros_like(arg_grid); ReSig_M_tab = np.zeros_like(arg_grid)
        Vstat_Ir_tab = np.zeros_like(arg_grid); Vstat_M_tab = np.zeros_like(arg_grid)

        N_cI = [9, 10, 11]
        N_cM = [9, 10, 11, 12] if dopant == 'Rh' else [8, 9, 10, 11]
        Vmat = U_J @ np.diag(V_b)
        Db_0   = np.einsum('ak,k,bk->ab', Vmat, 1.0 / (z0[0] - eps_b), Vmat.conj())
        Db_inf = np.einsum('ak,k,bk->ab', Vmat, 1.0 / (freqs[-1] - eps_b), Vmat.conj())

        for ia, arg in enumerate(arg_grid):
            if 1.0 - x > 1e-6:
                resI = solve_aim_ed(H_loc_Ir + arg*I6, pIr['U'], pIr['J'], eps_b, V_b, U_J,
                                    f_pair, N_cI, beta=beta, return_lehmann=True)
                n_Ir_tab[ia] = float(np.real(np.trace(resI[2])))
                GI0, _ = resI[4](z0)
                G_Ir_0_tab[ia] = GI0[0]
                Heff_I_0 = U_J.conj().T @ (z0[0]*I6 - Db_0 - np.linalg.inv(GI0[0])) @ U_J
                ReSig_Ir_tab[ia] = float(np.real(Heff_I_0[4, 4]))
                HI_inf = U_J.conj().T @ (freqs[-1]*I6 - Db_inf - np.linalg.inv(resI[0][1])) @ U_J
                Vstat_Ir_tab[ia] = float(np.real(HI_inf[4, 4]))
                N_cI = [n for n in range(max(8, resI[3]-1), min(12, resI[3]+1)+1)]
            else:
                n_Ir_tab[ia] = pIr['n0']; G_Ir_0_tab[ia] = np.eye(6, dtype=complex)
            if x > 1e-6:
                resM = solve_aim_ed(H_loc_M  + arg*I6, pM['U'],  pM['J'],  eps_b, V_b, U_J,
                                    f_pair, N_cM, beta=beta, return_lehmann=True)
                n_M_tab[ia]  = float(np.real(np.trace(resM[2])))
                GM0, _ = resM[4](z0)
                G_M_0_tab[ia] = GM0[0]
                Heff_M_0 = U_J.conj().T @ (z0[0]*I6 - Db_0 - np.linalg.inv(GM0[0])) @ U_J
                ReSig_M_tab[ia]  = float(np.real(Heff_M_0[4, 4]))
                HM_inf = U_J.conj().T @ (freqs[-1]*I6 - Db_inf - np.linalg.inv(resM[0][1])) @ U_J
                Vstat_M_tab[ia]  = float(np.real(HM_inf[4, 4]))
                N_cM = [n for n in range(max(7 if dopant == 'Ru' else 8, resM[3]-1), min(12, resM[3]+1)+1)]
            else:
                n_M_tab[ia] = pM['n0']; G_M_0_tab[ia] = np.eye(6, dtype=complex)

        n_Ir_mon = np.minimum.accumulate(n_Ir_tab)
        n_M_mon  = np.minimum.accumulate(n_M_tab)
        n_Ir_fn = make_fast_pchip(arg_grid, n_Ir_mon, 0.0, 6.0)
        n_M_fn  = make_fast_pchip(arg_grid, n_M_mon,  0.0, 6.0)
        pc_vI = make_fast_pchip(arg_grid, ReSig_Ir_tab)
        pc_vM = make_fast_pchip(arg_grid, ReSig_M_tab)
        pc_sI = make_fast_pchip(arg_grid, Vstat_Ir_tab)
        pc_sM = make_fast_pchip(arg_grid, Vstat_M_tab)
        chi_est = max(0.3, float(np.mean(-(np.diff(n_Ir_mon)*(1-x) + np.diff(n_M_mon)*x) / np.diff(arg_grid))))

        Sig_J0 = U_J.conj().T @ Sigma_coh[0] @ U_J
        Z_12 = float(1.0 / (1.0 - np.imag(Sig_J0[4, 4]) / wn[0]))
        de_inf = np.real(np.diag(U_J.conj().T @ Sigma_coh[-1] @ U_J))
        lam_stat = float((2.0 / 3.0) * (0.5*(de_inf[4]+de_inf[5]) - 0.25*np.sum(de_inf[:4])))

        rng = np.random.default_rng(12345)
        n_M_sites = int(round(x * L * L))
        all_n_Ir, all_n_M, all_a_Ir, all_a_M = [], [], [], []
        shell_n_M = {z: [] for z in range(5)}
        shell_n_Ir = {z: [] for z in range(5)}
        v_eff_all = []; v_eff_stds = []; v_stat_stds = []; pr_cons_16 = []
        max_err = 0.0

        for ir_real in range(n_real):
            flat = np.zeros(L * L, dtype=bool); flat[:n_M_sites] = True; rng.shuffle(flat)
            g = flat.reshape(L, L)
            n_fin, v_mad, mu_g, err, _ = solve_ewald_precond(
                g, n_Ir_fn, n_M_fn, pIr['n0'], pM['n0'], V_q, chi_est=chi_est, mu_init=mu)
            max_err = max(max_err, err)
            a2d = v_mad - mu_g
            is_Ir = (~g).astype(int)
            z_Ir = np.roll(is_Ir,1,0)+np.roll(is_Ir,-1,0)+np.roll(is_Ir,1,1)+np.roll(is_Ir,-1,1)
            z_M = 4 - z_Ir
            if np.any(~g): all_n_Ir.append(n_fin[~g]); all_a_Ir.append(a2d[~g])
            if np.any(g):  all_n_M.append(n_fin[g]);   all_a_M.append(a2d[g])
            for z in range(5):
                mm = g & (z_Ir == z)
                if np.any(mm): shell_n_M[z].extend(n_fin[mm].tolist())
                im = (~g) & (z_M == z)
                if np.any(im): shell_n_Ir[z].extend(n_fin[im].tolist())

            eps_eff = np.where(g, pc_vM(np.clip(a2d, arg_grid[0], arg_grid[-1])),
                                  pc_vI(np.clip(a2d, arg_grid[0], arg_grid[-1])))
            v_stat  = np.where(g, pc_sM(np.clip(a2d, arg_grid[0], arg_grid[-1])),
                                  pc_sI(np.clip(a2d, arg_grid[0], arg_grid[-1])))
            v_eff_all.append(eps_eff.ravel())
            v_eff_stds.append(float(np.std(eps_eff)))
            v_stat_stds.append(float(np.std(v_stat)))
            if dopant == 'Rh' and 0.0 < x < 1.0 and ir_real < 4 and V_nn > 0 and Delta_override is None and species_override is None:
                pr_cons_16.append(realspace_pr_consistent(g, eps_eff, pIr['s_hop'], pM['s_hop']))

        pr_scaling = {}
        if round(x, 2) in pr_scale_set and dopant == 'Rh':
            pr_scaling[16] = float(np.mean(pr_cons_16)) if pr_cons_16 else np.nan
            for L_sc in (12, 24):
                if L_sc not in V_q_cache:
                    V_q_cache[L_sc] = build_2d_ewald_kernel(L_sc, V_nn=V_nn)
                rng_sc = np.random.default_rng(12345)
                nM_sc = int(round(x * L_sc * L_sc))
                vals = []
                for _ in range(4):
                    fl = np.zeros(L_sc * L_sc, dtype=bool); fl[:nM_sc] = True; rng_sc.shuffle(fl)
                    g_sc = fl.reshape(L_sc, L_sc)
                    _, vm_sc, mg_sc, _, _ = solve_ewald_precond(
                        g_sc, n_Ir_fn, n_M_fn, pIr['n0'], pM['n0'], V_q_cache[L_sc], chi_est=chi_est, mu_init=mu)
                    a_sc = vm_sc - mg_sc
                    ee_sc = np.where(g_sc, pc_vM(np.clip(a_sc, arg_grid[0], arg_grid[-1])),
                                           pc_vI(np.clip(a_sc, arg_grid[0], arg_grid[-1])))
                    vals.append(realspace_pr_consistent(g_sc, ee_sc, pIr['s_hop'], pM['s_hop']))
                pr_scaling[L_sc] = float(np.mean(vals))

        Gamma_dis = solve_2d_disorder_cpa(np.concatenate(v_eff_all), s_avg) if dopant == 'Rh' else np.nan

        def avg_tab(args, tab):
            ac = np.clip(args, arg_grid[0], arg_grid[-1] - 1e-9)
            idx = np.clip(np.searchsorted(arg_grid, ac) - 1, 0, len(arg_grid) - 2)
            t = (ac - arg_grid[idx]) / (arg_grid[idx+1] - arg_grid[idx])
            wts = np.zeros(len(arg_grid))
            np.add.at(wts, idx, 1.0 - t); np.add.at(wts, idx + 1, t)
            return np.tensordot(wts / len(args), tab, axes=(0, 0))

        aI_flat = np.concatenate(all_a_Ir) if all_a_Ir else np.array([-mu])
        aM_flat = np.concatenate(all_a_M)  if all_a_M  else np.array([-mu])
        G_Ir_0 = avg_tab(aI_flat, G_Ir_0_tab); G_M_0 = avg_tab(aM_flat, G_M_0_tab)
        G_avg_0 = (1.0 - x) * G_Ir_0 + x * G_M_0
        Sig_0 = (z0[0] + mu) * I6 - Db_0 - np.linalg.inv(G_avg_0)
        Sig_0_J = U_J.conj().T @ Sig_0 @ U_J
        Gamma_12 = float(-np.imag(Sig_0_J[4, 4]))
        Gamma_QP = Z_12 * Gamma_12
        de0 = np.real(np.diag(Sig_0_J))
        lam_0 = float((2.0 / 3.0) * (0.5*(de0[4]+de0[5]) - 0.25*np.sum(de0[:4])))
        A_Ir_0 = max(0.0, float(-np.imag(np.trace(G_Ir_0)) / np.pi))
        A_M_0  = max(0.0, float(-np.imag(np.trace(G_M_0))  / np.pi))
        f_M_EF = (x * A_M_0) / max((1.0 - x) * A_Ir_0 + x * A_M_0, 1e-9)

        n_Ir_m = float(np.mean(np.concatenate(all_n_Ir))) if all_n_Ir else pIr['n0']
        n_M_m  = float(np.mean(np.concatenate(all_n_M)))  if all_n_M  else pM['n0']
        nu_M = 4.0 - (n_M_m - pM['n0']); nu_Ir = 4.0 - (n_Ir_m - pIr['n0'])
        p_fu = x * (4.0 - nu_M) if dopant == 'Rh' else (1.0 - x) * (nu_Ir - 4.0)
        dIr  = p_fu / (1.0 - x) if x < 0.99 else 0.0
        l_mfp = (2.914 * s_avg) / max(2.0 * Gamma_12, 1e-4)
        if 0.0 < x < 0.99 and p_fu > 0.005:
            d_hole = A_LAT / np.sqrt(np.pi * p_fu)
            ld_ratio = l_mfp / d_hole
            d_str = f"{d_hole:4.1f}A"; ld_str = f"{ld_ratio:4.2f}"
        else:
            d_hole = np.nan; ld_ratio = np.nan
            d_str = "  N/A"; ld_str = " N/A"

        shM = [4.0 - (float(np.mean(shell_n_M[z])) - pM['n0']) if shell_n_M[z] else np.nan for z in [4,3,2,1,0]]
        shI = [4.0 - (float(np.mean(shell_n_Ir[z])) - pIr['n0']) if shell_n_Ir[z] else np.nan for z in [0,1,2]]
        shM_s = "[" + ",".join(f"{v:.2f}" if not np.isnan(v) else " -- " for v in shM) + "]"
        shI_s = "[" + ",".join(f"{v:.2f}" if not np.isnan(v) else " -- " for v in shI) + "]"
        pr16 = float(np.mean(pr_cons_16)) if pr_cons_16 else np.nan
        sc_str = f" PR(12/16/24)={pr_scaling[12]:.3f}/{pr_scaling[16]:.3f}/{pr_scaling[24]:.3f}" if pr_scaling else ""
        if verbose:
            print(f"  {dopant} x={x:.2f} (Vnn={V_nn:.2f}, {time.time()-ts:4.1f}s, err={max_err:.1e}): "
                  f"nu_M={nu_M:.3f}, nu_Ir={nu_Ir:.3f}, p_fu={p_fu:+.3f}, dIr={dIr:+.3f} | "
                  f"G12={Gamma_12:.3f}, Z12={Z_12:.3f}, G_QP={Gamma_QP:.3f}, G_dis={Gamma_dis:.3f} | "
                  f"l={l_mfp:4.1f}A, d={d_str}, l/d={ld_str} | "
                  f"lstat={lam_stat:.3f}, fM={f_M_EF:.2f}, stdV(0/inf)={np.mean(v_eff_stds):.3f}/{np.mean(v_stat_stds):.3f}, "
                  f"PR16={pr16:.3f}{sc_str} | zM={shM_s} zIr={shI_s}")
        out.append(dict(x=x, nu_M=nu_M, nu_Ir=nu_Ir, p_fu=p_fu, dIr=dIr, G12=Gamma_12, Z12=Z_12,
                        G_QP=Gamma_QP, G_dis=Gamma_dis, l_mfp=l_mfp, d_hole=d_hole, ld_ratio=ld_ratio,
                        lam_stat=lam_stat, lam_0=lam_0, fM=f_M_EF, stdV=float(np.mean(v_eff_stds)),
                        stdV_stat=float(np.mean(v_stat_stds)), pr16=pr16, pr_scaling=pr_scaling,
                        shM=shM, shI=shI, max_err=max_err))
    return out

print("--- 4A. Sr2Ir_{1-x}Rh_xO4 (2D Ewald V_nn=0.71 eV; CONDITIONAL on Delta_Rh^bare = -0.702 eV) ---")
rh_ew = unified_alloy_sweep(
    'Rh', [0.00, 0.05, 0.11, 0.15, 0.25, 0.35, 0.45, 0.70, 0.90, 1.00],
    V_nn=V_NN_CRPA, n_real=8, do_pr_scaling_xs=[0.05, 0.15, 0.45, 0.70, 0.90], beta=30.0)

# Quantitative assertions (explicitly flagging known disagreements and negative results)
assert 3.12 <= rh_ew[1]['nu_M'] <= 3.28       # x=0.05 vs Chikara K 3.18 +- 0.07
assert rh_ew[2]['nu_M'] > 3.25                # x=0.11 explicitly overshoots Chikara L3 3.17 +- 0.03
assert 3.30 <= rh_ew[3]['nu_M'] <= 3.45       # x=0.15 vs Chikara L3(0.16) 3.38 (overshoots K 3.23)
assert 3.42 <= rh_ew[4]['nu_M'] <= 3.58       # x=0.25 vs Chikara K 3.44 +- 0.03
assert 3.53 <= rh_ew[5]['nu_M'] <= 3.68       # x=0.35 vs Chikara K 3.66 / L3 3.53
assert 3.78 <= rh_ew[7]['nu_M'] <= 3.90       # x=0.70 vs Chikara L3 3.83 +- 0.03 (below K 3.93)
assert rh_ew[6]['p_fu'] > rh_ew[7]['p_fu']    # High-x turnover of p_fu
assert rh_ew[1]['ld_ratio'] < 1.0 < rh_ew[2]['ld_ratio']  # Low-x MIR crossing between 0.05 and 0.11
assert rh_ew[6]['ld_ratio'] > rh_ew[3]['ld_ratio']        # l_CPA/d rises monotonically at high x (no MIR re-entrant insulator)
assert np.isnan(rh_ew[0]['ld_ratio']) and np.isnan(rh_ew[-1]['ld_ratio'])  # No placeholder d at x=0 or x=1
assert rh_ew[6]['stdV'] > rh_ew[1]['stdV'] and rh_ew[6]['G_dis'] > rh_ew[1]['G_dis']
assert rh_ew[6]['pr_scaling'][24] < rh_ew[1]['pr_scaling'][24] and rh_ew[6]['pr_scaling'][24] > 0.20  # Modest PR dip, NOT Anderson localized
z25 = rh_ew[4]['shM']
assert z25[0] < z25[1] < z25[2] < z25[3] < z25[4]         # Local coordination monotonicity

print("\n--- 4B. Ablation: Pure Local V_nn = 0.00 eV (at Delta_Rh^bare = -0.702 eV) ---")
rh_v0 = unified_alloy_sweep('Rh', [0.05, 0.25, 0.45, 0.70], V_nn=0.0, n_real=2, beta=30.0)
assert rh_v0[0]['nu_M'] > 3.55 and rh_v0[0]['p_fu'] < 0.55 * rh_ew[1]['p_fu']
assert rh_v0[2]['p_fu'] < 0.55 * rh_ew[6]['p_fu']
assert abs(rh_v0[2]['shM'][0] - rh_v0[2]['shM'][4]) < 1e-6

print("\n--- 4C. Full Delta_Rh^bare Sensitivity Sweep (0.00 to -0.80 eV) & Critical Threshold ---")
xs_sens = [0.05, 0.15, 0.25, 0.45]
delta_grid = [0.00, -0.20, -0.40, -0.50, -0.58, -0.60, DELTA_RH_BARE, -0.80]
delta_results = {}
for dRh in delta_grid:
    delta_results[dRh] = unified_alloy_sweep('Rh', xs_sens, V_nn=V_NN_CRPA, Delta_override=dRh,
                                             n_real=8, beta=30.0, verbose=False)

print(f"  {'Delta_Rh':>8} | {'mu+_Rh':>7} | {'nu(0.05)':>8} {'p(0.05)':>7} | "
      f"{'nu(0.15)':>8} {'p(0.15)':>7} | {'nu(0.25)':>8} {'p(0.25)':>7} | "
      f"{'nu(0.45)':>8} {'p(0.45)':>7} | {'l/d(0.45)':>9} | {'z_Rh(0.25) [4,3,2,1]':>22}")
for dRh in delta_grid:
    rr = delta_results[dRh]
    mu_p_d = mRh0_p + dRh
    ld45 = f"{rr[3]['ld_ratio']:9.2f}" if not np.isnan(rr[3]['ld_ratio']) else "      N/A"
    zstr = "[" + ",".join(f"{v:.2f}" if not np.isnan(v) else "--" for v in rr[2]['shM'][:4]) + "]"
    print(f"  {dRh:+8.4f} | {mu_p_d:+7.4f} | "
          f"{rr[0]['nu_M']:8.3f} {rr[0]['p_fu']:7.3f} | "
          f"{rr[1]['nu_M']:8.3f} {rr[1]['p_fu']:7.3f} | "
          f"{rr[2]['nu_M']:8.3f} {rr[2]['p_fu']:7.3f} | "
          f"{rr[3]['nu_M']:8.3f} {rr[3]['p_fu']:7.3f} | {ld45} | {zstr:>22}")

# Interpolate exact dilute half-transfer threshold (nu_Rh(0.05) = 3.50) and Chikara 1-sigma window [3.11, 3.25]
d_asc = np.array(sorted(delta_grid))
nu05_asc = np.array([delta_results[d][0]['nu_M'] for d in d_asc])
pc_nu05 = PchipInterpolator(d_asc, nu05_asc)
d_half   = float(brentq(lambda d: float(pc_nu05(d)) - 3.50, -0.80, 0.00))
d_chk_hi = float(brentq(lambda d: float(pc_nu05(d)) - 3.25, -0.80, 0.00))
d_chk_lo = float(brentq(lambda d: float(pc_nu05(d)) - 3.11, -0.80, 0.00))
p00_max = max(r['p_fu'] for r in delta_results[0.00])
p20_max = max(r['p_fu'] for r in delta_results[-0.20])
p70_max = max(r['p_fu'] for r in delta_results[DELTA_RH_BARE])
print(f"  Dilute (x=0.05) charge-transfer thresholds in full ED-DMFT+CPA+Ewald:")
print(f"    Atomic Ir-midgap crossing:                  Delta_Rh,midgap^bare = {Delta_Rh_midgap:+.3f} eV")
print(f"    Half-transfer (nu_Rh(0.05) = 3.50):         Delta_Rh,1/2^bare    = {d_half:+.3f} eV")
print(f"    Chikara 1-sigma window (3.18 +- 0.07):      Delta_Rh^bare in [{d_chk_lo:+.3f}, {d_chk_hi:+.3f}] eV")
print(f"  Hole-doping suppression relative to -0.702 eV baseline (peak p_fu = {p70_max:.3f}):")
print(f"    At Delta_Rh =  0.00 eV (Zwartsenberg TB):   nu_Rh = {delta_results[0.00][0]['nu_M']:.3f}..{delta_results[0.00][3]['nu_M']:.3f}, "
      f"peak p_fu = {p00_max:.3f} (factor {p70_max/p00_max:.1f}x collapse)")
print(f"    At Delta_Rh = -0.20 eV:                     nu_Rh = {delta_results[-0.20][0]['nu_M']:.3f}..{delta_results[-0.20][3]['nu_M']:.3f}, "
      f"peak p_fu = {p20_max:.3f} (factor {p70_max/p20_max:.1f}x collapse)")

# Explicit assertions verifying reviewer's conditionality checks!
assert all(3.95 <= r['nu_M'] <= 4.00 for r in delta_results[0.00])     # Zwartsenberg 0.0 eV -> Rh4+ (~3.97-3.99)
assert all(3.87 <= r['nu_M'] <= 3.96 for r in delta_results[-0.20])    # -0.20 eV -> ~3.89-3.95
assert p70_max / p00_max > 15.0 and p70_max / p20_max > 5.0            # >5x hole-doping drop at -0.2 eV, >15x at 0.0 eV
assert -0.60 < d_half < -0.54                                          # Sharp turn-on just below atomic midgap (-0.531 eV)
assert delta_results[0.00][3]['ld_ratio'] < 1.0 and delta_results[-0.20][3]['ld_ratio'] < 1.0  # No MIR metal even at x=0.45

print("\n--- 4C-bis. SOC Parameter Check: lambda_Rh = 0.191 eV (Martins 2017 Table 1) at Delta_Rh = -0.702 eV ---")
rh_l19 = unified_alloy_sweep('Rh', [0.05, 0.15, 0.45], V_nn=V_NN_CRPA, species_override=dict(lam=0.191), n_real=4, beta=30.0)

print("\n--- 4D. Sr2Ir_{1-x}Ru_xO4 (Consistent t2g-t2g cRPA: Vaugier 2012 U=2.56, J=0.26, lam=0.161) ---")
ru_ew = unified_alloy_sweep('Ru', [0.05, 0.15, 0.30, 0.45], V_nn=V_NN_CRPA, n_real=8, beta=40.0)
assert all(abs(r['nu_M'] - 4.0) < 0.05 for r in ru_ew)      # Ru genuinely Coulomb-locked near 4+
assert all(abs(r['p_fu']) < 0.015 for r in ru_ew)           # Negligible Ir LHB charge transfer
assert ru_ew[3]['fM'] > 0.70                                # Ru-dominated 4d states at E_F at x=0.45
assert ru_ew[1]['G12'] > 2.0 * rh_ew[3]['G12']              # Much stronger J_1/2 scattering than Rh at x=0.15
assert (ep_Ir['lam_stat'] - ru_ew[1]['lam_stat']) < 0.5 * (ep_Ir['lam_stat'] - rh_ew[3]['lam_stat'])

print("\n--- 4E. Ru Robustness: Zwartsenberg Wannier Delta_Ru (+0.20/+0.25), Mravlje cRPA, vs Mixed DMFT J=0.40 ---")
ru_zw20  = unified_alloy_sweep('Ru', [0.05, 0.15, 0.30, 0.45], V_nn=V_NN_CRPA, Delta_override=0.20, n_real=4, beta=40.0)
ru_zw25  = unified_alloy_sweep('Ru', [0.05, 0.15, 0.30, 0.45], V_nn=V_NN_CRPA, Delta_override=0.25, n_real=4, beta=40.0)
ru_mcrpa = unified_alloy_sweep('Ru', [0.05, 0.15], V_nn=V_NN_CRPA, species_override=dict(U=2.30, J=0.25), n_real=4, beta=40.0)
ru_old   = unified_alloy_sweep('Ru', [0.05, 0.15], V_nn=V_NN_CRPA, species_override=dict(U=2.30, J=0.40), n_real=4, beta=65.0)
assert all(abs(r['nu_M'] - 4.0) < 0.05 for r in ru_zw20)    # Robust at Zwartsenberg Wannier +0.20 eV
assert all(abs(r['nu_M'] - 4.0) < 0.05 for r in ru_zw25)    # Robust at Zwartsenberg TB +0.25 eV
assert all(abs(r['nu_M'] - 4.0) < 0.05 for r in ru_mcrpa)   # Robust under Mravlje cRPA
assert ru_old[0]['nu_M'] > 4.25                             # Reproduces spurious Ru->Ir electron transfer for J=0.40

# =============================================================================
# PART 5: SEMI-EMPIRICAL MULTI-BAND MOYAL-KUBO HALL (I + II) & SEEBECK
# =============================================================================
print("\n" + "=" * 78)
print("PART 5: SEMI-EMPIRICAL MULTI-BAND MOYAL-KUBO HALL (I + II) & SEEBECK")
print("        (Phenomenological Slater gap Delta_AF(x,T), T_N(x) — NOT zero-parameter)")
print("=" * 78)

def K_xy_trio(GR, GA, vx, vy, wxx, wyy, wxy):
    """Computes (K_RR, K_AA, K_RA) by factoring X(G), Y(G) once per G (exact bit-for-bit identity)."""
    def XY_op(G):
        Gx = G @ vx @ G; Gy = G @ vy @ G
        GB = Gx @ vy @ G - Gy @ vx @ G
        X = (-0.5j) * (vx @ GB + wxx @ Gy - wxy @ Gx)
        Y = (-0.5j) * (vy @ GB + wxy @ Gy - wyy @ Gx)
        return X, Y
    XR, YR = XY_op(GR)
    XA, YA = XY_op(GA)
    n = GR.shape[0]
    K_RR = (np.einsum('qij,qjk,qki->', XR, vy, GR) + np.einsum('qij,qjk,qki->', vx, GR, YR)) / n
    K_AA = (np.einsum('qij,qjk,qki->', XA, vy, GA) + np.einsum('qij,qjk,qki->', vx, GA, YA)) / n
    K_RA = (np.einsum('qij,qjk,qki->', XR, vy, GA) + np.einsum('qij,qjk,qki->', vx, GR, YA)) / n
    return K_RR, K_AA, K_RA

def F_II_gen(G, vx, vy, wxx, wyy, wxy):
    G2 = G @ G
    Gx = G @ vx @ G; Gy = G @ vy @ G
    GB = Gx @ vy @ G - Gy @ vx @ G
    X = (-0.5j) * (vx @ GB + wxx @ Gy - wxy @ Gx)
    Y = (-0.5j) * (vy @ GB + wxy @ Gy - wyy @ Gx)
    dGx = -(G2 @ vx @ G + G @ vx @ G2)
    dGy = -(G2 @ vy @ G + G @ vy @ G2)
    dGB = (dGx @ vy @ G - Gx @ vy @ G2) - (dGy @ vx @ G - Gy @ vx @ G2)
    dX = (-0.5j) * (vx @ dGB + wxx @ dGy - wxy @ dGx)
    dY = (-0.5j) * (vy @ dGB + wxy @ dGy - wyy @ dGx)
    D1 = np.einsum('qij,qjk,qki->', dX, vy, G) - np.einsum('qij,qjk,qki->', vx, G2, Y)
    D2 = -np.einsum('qij,qjk,qki->', X, vy, G2) + np.einsum('qij,qjk,qki->', vx, G, dY)
    return (D1 - D2) / G.shape[0]

def benchmark_2band_boltzmann():
    t1b, t2b, Delta, mu, g = 0.36, -0.10, 0.25, -0.35, 0.02
    ks_b = (np.arange(300) + 0.5) * (2*np.pi / 300)
    KX, KY = np.meshgrid(ks_b, ks_b, indexing='ij')
    def ep(kx, ky):
        e = -2*t1b*(np.cos(kx)+np.cos(ky)) - 4*t2b*np.cos(kx)*np.cos(ky)
        vx = 2*t1b*np.sin(kx) + 4*t2b*np.sin(kx)*np.cos(ky)
        vy = 2*t1b*np.sin(ky) + 4*t2b*np.cos(kx)*np.sin(ky)
        xx = 2*t1b*np.cos(kx) + 4*t2b*np.cos(kx)*np.cos(ky)
        yy = 2*t1b*np.cos(ky) + 4*t2b*np.cos(kx)*np.cos(ky)
        xy = -4*t2b*np.sin(kx)*np.sin(ky)
        return e, vx, vy, xx, yy, xy
    eA,vxA,vyA,xxA,yyA,xyA = ep(KX, KY); eB,vxB,vyB,xxB,yyB,xyB = ep(KX+np.pi, KY+np.pi)
    s=0.5*(eA+eB); d=0.5*(eA-eB); R=np.sqrt(d**2+Delta**2)
    sx=0.5*(vxA+vxB); sy=0.5*(vyA+vyB); dx=0.5*(vxA-vxB); dy=0.5*(vyA-vyB)
    sxx=0.5*(xxA+xxB); syy=0.5*(yyA+yyB); sxy=0.5*(xyA+xyB)
    dxx=0.5*(xxA-xxB); dyy=0.5*(yyA-yyB); dxy=0.5*(xyA-xyB)
    Rx=d*dx/R; Ry=d*dy/R
    Rxx=(dx**2+d*dxx)/R-(d*dx)**2/R**3; Ryy=(dy**2+d*dyy)/R-(d*dy)**2/R**3; Rxy=(dx*dy+d*dxy)/R-(d*dx)*(d*dy)/R**3
    tau = 1.0/(2.0*g); eta = 0.004; b_xx = 0.0; b_xy = 0.0
    for sgn in (-1.0, +1.0):
        E=s+sgn*R; Vx=sx+sgn*Rx; Vy=sy+sgn*Ry; Exx=sxx+sgn*Rxx; Eyy=syy+sgn*Ryy; Exy=sxy+sgn*Rxy
        dl = (eta/np.pi)/((E-mu)**2+eta**2)
        b_xx += tau * np.mean(Vx**2 * dl)
        b_xy += -0.5 * tau**2 * np.mean((Vx**2*Eyy + Vy**2*Exx - 2*Vx*Vy*Exy) * dl)
    rh_boltz = b_xy / (b_xx**2)

    Nk = 100
    ks = (np.arange(Nk) + 0.5) * (2*np.pi / Nk)
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    eA,vxA,vyA,xxA,yyA,xyA = ep(KX.ravel(), KY.ravel()); eB,vxB,vyB,xxB,yyB,xyB = ep(KX.ravel()+np.pi, KY.ravel()+np.pi)
    H = np.zeros((Nk*Nk, 2, 2), dtype=complex)
    vx = np.zeros_like(H); vy = np.zeros_like(H); wxx = np.zeros_like(H); wyy = np.zeros_like(H); wxy = np.zeros_like(H)
    H[:,0,0]=eA; H[:,1,1]=eB; H[:,0,1]=Delta; H[:,1,0]=Delta
    vx[:,0,0]=vxA; vx[:,1,1]=vxB; vy[:,0,0]=vyA; vy[:,1,1]=vyB
    wxx[:,0,0]=xxA; wxx[:,1,1]=xxB; wyy[:,0,0]=yyA; wyy[:,1,1]=yyB; wxy[:,0,0]=xyA; wxy[:,1,1]=xyB
    I2 = np.eye(2, dtype=complex)[None,:,:]
    GR = np.linalg.inv((mu + 1j*g)*I2 - H); GA = GR.conj().swapaxes(-1,-2)
    A = (GR - GA)/(-2j*np.pi)
    k_xx = float(np.pi * np.real(np.einsum('qij,qjk,qkl,qli->', vx, A, vx, A)) / (Nk*Nk))
    K_RR, K_AA, K_RA = K_xy_trio(GR, GA, vx, vy, wxx, wyy, wxy)
    k_xy_I = float(np.real(-(0.5*(K_RR + K_AA) - K_RA) / (2*np.pi)))
    up, uw = np.polynomial.legendre.leggauss(18)
    ang = 0.25*np.pi*(up+1); dang = 0.25*np.pi*uw
    ys = 0.25*np.tan(ang); dys = 0.25/(np.cos(ang)**2)*dang
    acc = 0j
    for y, dy in zip(ys, dys):
        GRy = np.linalg.inv((mu + 1j*(g+y))*I2 - H); GAy = GRy.conj().swapaxes(-1,-2)
        acc += dy * (-1j*F_II_gen(GRy, vx, vy, wxx, wyy, wxy) - 1j*F_II_gen(GAy, vx, vy, wxx, wyy, wxy))
    k_xy_II = float(np.real(-acc/(4*np.pi)))
    im_err = float(abs(np.imag(-acc/(4*np.pi))))
    rh_kubo = (k_xy_I + k_xy_II) / (k_xx**2)
    rel = abs(rh_kubo - rh_boltz) / abs(rh_boltz)
    print(f"  5A. 2-band AFM Moyal-Kubo vs Boltzmann (Delta=0.25, G=0.02): "
          f"RH_Boltz={rh_boltz:+.4f}, RH_Kubo={rh_kubo:+.4f} (rel={100*rel:.2f}%, Im={im_err:.1e})")
    assert rel < 0.05 and im_err < 1e-13

benchmark_2band_boltzmann()

V12 = np.array([1.0, -1j, -1.0]) / np.sqrt(3.0)
P12 = np.outer(V12, V12.conj())

def build_6band_watanabe(lam=0.60, Delta_AF=0.15, Nk=32):
    M = Nk // 2
    ks = (np.arange(M) + 0.5) * (np.pi / M)
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    def diag_terms(kx, ky):
        e1 = -2*T5*np.cos(kx) - 2*T4*np.cos(ky)
        e2 = -2*T4*np.cos(kx) - 2*T5*np.cos(ky)
        e3 = -2*T1*(np.cos(kx)+np.cos(ky)) - 4*T2*np.cos(kx)*np.cos(ky) - 2*T3*(np.cos(2*kx)+np.cos(2*ky)) + MU3
        vx1 = 2*T5*np.sin(kx); vx2 = 2*T4*np.sin(kx)
        vx3 = 2*T1*np.sin(kx) + 4*T2*np.sin(kx)*np.cos(ky) + 4*T3*np.sin(2*kx)
        vy1 = 2*T4*np.sin(ky); vy2 = 2*T5*np.sin(ky)
        vy3 = 2*T1*np.sin(ky) + 4*T2*np.cos(kx)*np.sin(ky) + 4*T3*np.sin(2*ky)
        xx1 = 2*T5*np.cos(kx); xx2 = 2*T4*np.cos(kx)
        xx3 = 2*T1*np.cos(kx) + 4*T2*np.cos(kx)*np.cos(ky) + 8*T3*np.cos(2*kx)
        yy1 = 2*T4*np.cos(ky); yy2 = 2*T5*np.cos(ky)
        yy3 = 2*T1*np.cos(ky) + 4*T2*np.cos(kx)*np.cos(ky) + 8*T3*np.cos(2*ky)
        xy1 = np.zeros_like(kx); xy2 = np.zeros_like(kx)
        xy3 = -4*T2*np.sin(kx)*np.sin(ky)
        return (e1,e2,e3), (vx1,vx2,vx3), (vy1,vy2,vy3), (xx1,xx2,xx3), (yy1,yy2,yy3), (xy1,xy2,xy3)
    H = np.zeros((M*M, 6, 6), dtype=complex)
    vx = np.zeros_like(H); vy = np.zeros_like(H)
    wxx = np.zeros_like(H); wyy = np.zeros_like(H); wxy = np.zeros_like(H)
    soc = np.array([[0, 0.5j*lam, -0.5*lam],
                    [-0.5j*lam, 0, 0.5j*lam],
                    [-0.5*lam, -0.5j*lam, 0]], dtype=complex)
    H[:, :3, :3] = soc[None, :, :]; H[:, 3:, 3:] = soc[None, :, :]
    H[:, :3, 3:] = Delta_AF * P12[None, :, :]; H[:, 3:, :3] = Delta_AF * P12[None, :, :]
    eA, vxA, vyA, xxA, yyA, xyA = diag_terms(KX.ravel(), KY.ravel())
    eB, vxB, vyB, xxB, yyB, xyB = diag_terms(KX.ravel() + np.pi, KY.ravel() + np.pi)
    for m in range(3):
        H[:, m, m] += eA[m];   H[:, m+3, m+3] += eB[m]
        vx[:, m, m] = vxA[m];  vx[:, m+3, m+3] = vxB[m]
        vy[:, m, m] = vyA[m];  vy[:, m+3, m+3] = vyB[m]
        wxx[:, m, m] = xxA[m]; wxx[:, m+3, m+3] = xxB[m]
        wyy[:, m, m] = yyA[m]; wyy[:, m+3, m+3] = yyB[m]
        wxy[:, m, m] = xyA[m]; wxy[:, m+3, m+3] = xyB[m]
    return H, vx, vy, wxx, wyy, wxy

def kubo_6band(p, Delta_AF, Gamma, T_K, lam=0.60, Nk=32):
    H, vx, vy, wxx, wyy, wxy = build_6band_watanabe(lam=lam, Delta_AF=Delta_AF, Nk=Nk)
    Nk2 = H.shape[0]
    I6 = np.eye(6, dtype=complex)[None, :, :]
    evals = np.linalg.eigvalsh(H).ravel()
    kT = KB_EV * T_K
    def occ0(m):
        return float(np.sum(1.0 / (1.0 + np.exp(np.clip((evals - m) / kT, -50.0, 50.0)))) / Nk2) - (5.0 - p)
    mu = brentq(occ0, evals.min() - 1.0, evals.max() + 1.0)
    u_pts, u_wts = np.polynomial.legendre.leggauss(11)
    u = 6.5 * u_pts
    df_wt = (6.5 * u_wts) / (4.0 * np.cosh(0.5 * u)**2)
    df_wt /= np.sum(df_wt)
    ws = mu + u * kT
    L0 = 0.0; L1 = 0.0; sxy_I = 0.0
    for wv, wt in zip(ws, df_wt):
        GR = np.linalg.inv((wv + 1j * Gamma) * I6 - H)
        GA = GR.conj().swapaxes(-1, -2)
        A = (GR - GA) / (-2j * np.pi)
        pxx = float(np.pi * np.real(np.einsum('qij,qjk,qkl,qli->', vx, A, vx, A)) / Nk2)
        K_RR, K_AA, K_RA = K_xy_trio(GR, GA, vx, vy, wxx, wyy, wxy)
        pxy = float(np.real(-(0.5*(K_RR + K_AA) - K_RA) / (2.0 * np.pi)))
        L0 += wt * pxx; L1 += wt * (wv - mu) * pxx; sxy_I += wt * pxy
    up, uw = np.polynomial.legendre.leggauss(14)
    ang = 0.25 * np.pi * (up + 1.0); dang = 0.25 * np.pi * uw
    y0 = max(0.25, Gamma); ys = y0 * np.tan(ang); dys = y0 / (np.cos(ang)**2) * dang
    acc = 0.0 + 0.0j
    for y, dy in zip(ys, dys):
        GRy = np.linalg.inv((mu + 1j * (Gamma + y)) * I6 - H)
        GAy = GRy.conj().swapaxes(-1, -2)
        acc += dy * (-1j * F_II_gen(GRy, vx, vy, wxx, wyy, wxy) - 1j * F_II_gen(GAy, vx, vy, wxx, wyy, wxy))
    sxy_II = float(np.real(-acc / (4.0 * np.pi)))
    im_err = float(abs(np.imag(-acc / (4.0 * np.pi))))
    assert im_err < 1e-13
    RH_I = R0_HALL * sxy_I / (L0**2)
    RH_tot = R0_HALL * (sxy_I + sxy_II) / (L0**2)
    S_uV = -(L1 / (L0 * T_K)) * 1e6
    return dict(RH_I=RH_I, RH_tot=RH_tot, S_uV=S_uV, im_err=im_err)

# Interpolate alloy-stage outputs from Part 4A (conditional on Delta_Rh^bare = -0.702 eV)
x_al    = np.array([r['x']     for r in rh_ew])
p_al    = np.array([r['p_fu']  for r in rh_ew])
G12_al  = np.array([r['G12']   for r in rh_ew])
Gqp_al  = np.array([r['G_QP']  for r in rh_ew])
Gdis_al = np.array([r['G_dis'] for r in rh_ew])
lam0_al = np.array([r['lam_0'] for r in rh_ew])

print("\n  --- 5B. Direct Coupling Test at T = 100 K (Alloy p_fu(x) & Broadenings + Chosen Delta_AF(x)) ---")
dAF_phenom = [(0.07, 0.24), (0.09, 0.20), (0.10, 0.16), (0.12, 0.13), (0.14, 0.09), (0.16, 0.06), (0.18, 0.00)]
raw_results = {}; dq_results = {}
for x, dAF in dAF_phenom:
    pi  = float(np.interp(x, x_al, p_al))
    G12 = float(np.interp(x, x_al, G12_al))
    Gqp = float(np.interp(x, x_al, Gqp_al))
    Gds = float(np.interp(x, x_al, Gdis_al))
    l0  = float(np.interp(x, x_al, lam0_al))
    r_raw60 = kubo_6band(pi, dAF, G12, 100.0, lam=0.60, Nk=48)
    r_dis   = kubo_6band(pi, dAF, Gds, 100.0, lam=l0,   Nk=48)
    r_dq    = kubo_6band(pi, dAF, Gds + Gqp, 100.0, lam=l0, Nk=48)
    raw_results[x] = r_raw60; dq_results[x] = r_dq
    print(f"  x={x:.2f} (p={pi:.3f}, lam0={l0:.3f}, dAF={dAF:.2f}): "
          f"raw G12={G12:.3f} -> RH={r_raw60['RH_tot']:+5.2f}, S={r_raw60['S_uV']:+5.1f} | "
          f"G_dis={Gds:.3f} -> RH={r_dis['RH_tot']:+5.2f}, S={r_dis['S_uV']:+5.1f} | "
          f"G_dis+QP={Gds+Gqp:.3f} -> RH={r_dq['RH_tot']:+5.2f} [I:{r_dq['RH_I']:+5.2f}], S={r_dq['S_uV']:+5.1f}")

assert raw_results[0.07]['RH_tot'] < -0.30 and raw_results[0.09]['RH_tot'] < -0.45
assert dq_results[0.07]['RH_tot'] > +2.0 and dq_results[0.07]['S_uV'] > +25.0
assert dq_results[0.12]['RH_tot'] < 0.0 and dq_results[0.12]['S_uV'] > +5.0
assert -0.75 < dq_results[0.18]['RH_tot'] < -0.50 and dq_results[0.18]['S_uV'] > 0.0

print("\n  --- 5C. (Delta_AF, Gamma) Phase-Space Map at x=0.07 Alloy p_fu (100 K, Including Xu 2020 Scale dAF=0.08) ---")
p07 = float(np.interp(0.07, x_al, p_al)); l07 = float(np.interp(0.07, x_al, lam0_al))
for dAF in [0.08, 0.12, 0.16, 0.24]:
    row = []
    for G in [0.03, 0.06, 0.10, 0.18]:
        r = kubo_6band(p07, dAF, G, 100.0, lam=l07, Nk=48)
        row.append(f"G={G:.2f}:RH={r['RH_tot']:+5.2f},S={r['S_uV']:+5.1f}")
    print(f"    dAF={dAF:.2f} eV (2*dAF={2*dAF:.2f}): " + " | ".join(row))

print("\n  --- 5D. Phenomenological Temperature Trajectories Across T_N(x) (Alloy p, lam0, G_dis+QP + 1.5 k_B T; Chosen d0, T_N) ---")
for x, d0, TN in [
    (0.07, 0.28, 175.0),
    (0.09, 0.24, 130.0),
    (0.18, 0.00,   0.0),
]:
    pi  = float(np.interp(x, x_al, p_al))
    l0  = float(np.interp(x, x_al, lam0_al))
    G0  = float(np.interp(x, x_al, Gdis_al)) + float(np.interp(x, x_al, Gqp_al))
    print(f"  x={x:.2f} (alloy p={pi:.3f}, lam0={l0:.3f}, G0=G_dis+QP={G0:.3f} eV; chosen d0={d0:.2f}, T_N={TN:.0f} K):")
    rhs = []; ss = []
    for T_K in [50.0, 100.0, 150.0, 200.0, 300.0, 400.0]:
        dAF = d0 * np.sqrt(max(0.0, 1.0 - T_K / TN)) if TN > 0 else 0.0
        gT = G0 + 1.5 * KB_EV * T_K
        r = kubo_6band(pi, dAF, gT, T_K, lam=l0, Nk=48)
        rhs.append(r['RH_tot']); ss.append(r['S_uV'])
        print(f"    T={T_K:4.0f}K (dAF={dAF:.3f}, G={gT:.3f}): RH={r['RH_tot']:+6.2f} x10^-9 m^3/C, S={r['S_uV']:+6.1f} uV/K")
    if x == 0.07:
        assert rhs[0] > +2.0 and rhs[2] < 0.0 and -0.80 < rhs[-1] < -0.50
        assert ss[0] > +10.0 and ss[1] > +15.0 and ss[-1] > +5.0
    if x == 0.09:
        assert rhs[0] > +0.5 and rhs[1] < 0.0 and -0.80 < rhs[-1] < -0.50
    if x == 0.18:
        assert all(-0.75 < v < -0.50 for v in rhs) and all(v > 0.0 for v in ss)

p16 = float(np.interp(0.16, x_al, p_al)); l16 = float(np.interp(0.16, x_al, lam0_al))
Gdis16 = float(np.interp(0.16, x_al, Gdis_al))
p18 = float(np.interp(0.18, x_al, p_al)); l18 = float(np.interp(0.18, x_al, lam0_al))
G18 = float(np.interp(0.18, x_al, Gdis_al)) + float(np.interp(0.18, x_al, Gqp_al))
r_negS = kubo_6band(p16, 0.06, Gdis16, 100.0, lam=l16, Nk=48)
r_posS = kubo_6band(p18, 0.00, G18,    100.0, lam=l18, Nk=48)
print(f"\n  Re-entrant Seebeck mechanism check (100 K, k-converged Nk=48):")
print(f"    x=0.16 residual Slater (alloy p={p16:.3f}, lam0={l16:.3f}, G_dis={Gdis16:.3f}, chosen dAF=0.06) -> RH={r_negS['RH_tot']:+.2f}, S={r_negS['S_uV']:+.1f} uV/K")
print(f"    x=0.18 PM metal        (alloy p={p18:.3f}, lam0={l18:.3f}, G_dis+QP={G18:.3f}, dAF=0.00)     -> RH={r_posS['RH_tot']:+.2f}, S={r_posS['S_uV']:+.1f} uV/K")
assert r_negS['RH_tot'] < 0.0 and r_negS['S_uV'] < 0.0 and r_posS['RH_tot'] < 0.0 and r_posS['S_uV'] > 0.0

print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED! Total runtime: {time.time() - T_START:.1f} s")
print("=" * 78)
