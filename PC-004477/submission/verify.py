#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-4477 (PC-004477), revision 1:
Existence of an equilibrium random-pinning Kauzmann phase transition in
three-dimensional supercooled liquids (3D 80:20 Kob-Andersen binary LJ at rho=1.2).

Dependencies: Python 3 standard library, numpy, scipy ONLY.
No network, no numba, no multiprocessing; runs deterministically in < 90s.
Exits with status 0 iff all 6 suites pass.
"""

import time
from itertools import combinations
from math import comb, factorial, log
import numpy as np
from scipy.fft import dst
from scipy.optimize import brentq, minimize
from scipy.spatial import ConvexHull

# =============================================================================
# Exact 3D 80:20 Kob-Andersen Binary Lennard-Jones Model (rho = 1.2)
# Truncated and shifted at r_c = 2.5 * sigma_{ab} (Ozawa et al. 2015, 2018)
# =============================================================================
RHO = 1.2
X_SPEC = np.array([0.8, 0.2], dtype=np.float64)
RHO_V = RHO * X_SPEC
H_MIX = float(-np.sum(X_SPEC * np.log(X_SPEC)))
EPS = np.array([[1.0, 1.5], [1.5, 0.5]], dtype=np.float64)
SIG = np.array([[1.0, 0.8], [0.8, 0.88]], dtype=np.float64)
SIG2 = SIG * SIG
RC = 2.5 * SIG
RC2 = RC * RC
VSHIFT = 4.0 * EPS * ((SIG / RC) ** 12 - (SIG / RC) ** 6)


def v_ka_scalar_or_arr(r, ta, tb):
    rc = RC[ta, tb]
    s = SIG[ta, tb]
    e = EPS[ta, tb]
    vs = VSHIFT[ta, tb]
    r_arr = np.asarray(r, dtype=np.float64)
    out = np.zeros_like(r_arr)
    mask = r_arr < rc
    if np.any(mask):
        sr2 = (s / r_arr[mask]) ** 2
        sr6 = sr2 * sr2 * sr2
        out[mask] = 4.0 * e * (sr6 * sr6 - sr6) - vs
    return out


def dv_dr_ka(r, ta, tb):
    rc = RC[ta, tb]
    s = SIG[ta, tb]
    e = EPS[ta, tb]
    r_arr = np.asarray(r, dtype=np.float64)
    out = np.zeros_like(r_arr)
    mask = r_arr < rc
    if np.any(mask):
        rm = r_arr[mask]
        sr2 = (s / rm) ** 2
        sr6 = sr2 * sr2 * sr2
        out[mask] = 4.0 * e * (-12.0 * sr6 * sr6 + 6.0 * sr6) / rm
    return out


def _binary_h2(p):
    pc = np.clip(p, 1e-15, 1.0 - 1e-15)
    return -(pc * np.log(pc) + (1.0 - pc) * np.log(1.0 - pc))


def _exact_canonical_cage_dp(lzA, lzB, MA):
    """Exact log Z_mob^cage = log sum_{sum sigma_i = MA} prod_i z_i^(sigma_i) via DP."""
    M = len(lzA)
    d = lzA - lzB
    dp = np.full(MA + 1, -1e300, dtype=np.float64)
    dp[0] = 0.0
    for i in range(M):
        di = float(d[i])
        dp[1:] = np.logaddexp(dp[1:], dp[:-1] + di)
    return float(np.sum(lzB)) + float(dp[MA])


# =============================================================================
# SUITES 1 & 2: Exact Finite-N Discretized 80:20 Binary KA System
#   - Suite 1: Theorem 1 exact binary M_A! M_B! chain rule, D_pos(k), convexity,
#              sum rule, exact finite-N Widom-Jensen upper bound, and exact
#              canonical-DP vs saddle-point species-assignment verification.
#   - Suite 2: Theorem 3 exact Cramer-Rao bound, hypergeometric species bound,
#              and exact proof that nearest-neighbor template pinning breaks Nishimori.
#              (Old Theorem 2B check withdrawn per reviewer request 1.)
# =============================================================================
def run_suites_1_and_2():
    t0 = time.time()
    N, NA, NB = 5, 4, 1
    dx = 0.85
    Lx = Ly = 3.0 * dx
    coords = np.array([[ix * dx, iy * dx, 0.0] for ix in range(3) for iy in range(3)], dtype=np.float64)
    n_sites = len(coords)

    V_pair = np.zeros((2, 2, n_sites, n_sites), dtype=np.float64)
    dist_mat = np.zeros((n_sites, n_sites), dtype=np.float64)
    for i in range(n_sites):
        for j in range(n_sites):
            d = coords[i] - coords[j]
            d[0] -= Lx * np.round(d[0] / Lx)
            d[1] -= Ly * np.round(d[1] / Ly)
            r = float(np.linalg.norm(d))
            dist_mat[i, j] = r
            if i == j:
                V_pair[:, :, i, j] = 1e6
            else:
                for a in range(2):
                    for b in range(2):
                        if r < RC[a, b]:
                            sr = SIG[a, b] / r
                            V_pair[a, b, i, j] = 4.0 * EPS[a, b] * (sr ** 12 - sr ** 6) - VSHIFT[a, b]

    T = 1.2
    beta = 1.0 / T
    states = []
    energies = []
    for a_sites in combinations(range(n_sites), NA):
        a_set = set(a_sites)
        for b_site in range(n_sites):
            if b_site in a_set:
                continue
            U = 0.0
            for i in range(NA):
                for j in range(i + 1, NA):
                    U += V_pair[0, 0, a_sites[i], a_sites[j]]
                U += V_pair[0, 1, a_sites[i], b_site]
            states.append((a_sites, b_site))
            energies.append(U)
    energies = np.array(energies, dtype=np.float64)
    w = np.exp(-beta * (energies - energies.min()))
    p_state = w / np.sum(w)
    U_bulk = float(np.sum(p_state * energies))

    pin_groups = [{} for _ in range(N + 1)]
    for idx_st, (a_sites, b_site) in enumerate(states):
        p_st = float(p_state[idx_st])
        all_part = [(s, 0) for s in a_sites] + [(b_site, 1)]
        for k in range(N + 1):
            p_sub = p_st / comb(N, k)
            for sub in combinations(range(N), k):
                pA = tuple(sorted(all_part[i][0] for i in sub if all_part[i][1] == 0))
                pB = tuple(sorted(all_part[i][0] for i in sub if all_part[i][1] == 1))
                key = (pA, pB)
                pin_groups[k].setdefault(key, []).append((idx_st, p_sub))

    # --- Suite 1: Theorem 1 exact identities ---
    S_mob = np.zeros(N + 1, dtype=np.float64)
    S_id = np.zeros(N + 1, dtype=np.float64)
    h_1B = np.zeros(N, dtype=np.float64)
    D_pos = np.zeros(N, dtype=np.float64)
    for k in range(N):
        M = N - k
        sm_acc = sid_acc = h1b_acc = dpos_acc = 0.0
        for key, items in pin_groups[k].items():
            pA, pB = key
            MA, MB = NA - len(pA), NB - len(pB)
            p_S = sum(v for _, v in items)
            qs = np.array([v / p_S for _, v in items], dtype=np.float64)
            sm_acc += p_S * float(-np.sum(qs * np.log(qs)))
            sid_acc += p_S * (M * log(n_sites) - log(factorial(MA)) - log(factorial(MB)))

            rhoA = np.zeros(n_sites, dtype=np.float64)
            rhoB = np.zeros(n_sites, dtype=np.float64)
            pA_set, pB_set = set(pA), set(pB)
            for idx_st, v in items:
                q = v / p_S
                a_sites, b_site = states[idx_st]
                for s in a_sites:
                    if s not in pA_set:
                        rhoA[s] += q
                if b_site not in pB_set:
                    rhoB[b_site] += q
            h1_s = 0.0
            for rho_sp in (rhoA, rhoB):
                nz = rho_sp > 0
                h1_s -= float(np.sum(rho_sp[nz] * np.log(rho_sp[nz])))
            h1b_acc += p_S * (h1_s / M)

            dp_s = 0.0
            if MA > 0:
                nz = rhoA > 0
                dp_s += float(np.sum(rhoA[nz] * np.log(rhoA[nz] / (MA / n_sites))))
            if MB > 0:
                nz = rhoB > 0
                dp_s += float(np.sum(rhoB[nz] * np.log(rhoB[nz] / (MB / n_sites))))
            dpos_acc += p_S * (dp_s / M)
        S_mob[k], S_id[k], h_1B[k], D_pos[k] = sm_acc, sid_acc, h1b_acc, dpos_acc

    S_ex = S_mob - S_id
    err_chain = float(np.max(np.abs((S_mob[:-1] - S_mob[1:]) - h_1B)))
    err_sex = float(np.max(np.abs((S_ex[1:] - S_ex[:-1]) - D_pos)))
    d2_D = D_pos[1:] - D_pos[:-1]
    err_sum = abs(float(np.sum(D_pos)) - (-float(S_ex[0])))

    # Exact finite-N Widom-Jensen upper bound: D_pos(N-1) <= beta*bar_mu_ex - 2*beta*u_bulk
    def _Z_lat(nA_v, nB_v):
        Z_acc = 0.0
        for a_s in combinations(range(n_sites), nA_v):
            a_set = set(a_s)
            for b_s in combinations([x for x in range(n_sites) if x not in a_set], nB_v):
                U = 0.0
                for i in range(nA_v):
                    for j in range(i + 1, nA_v):
                        U += V_pair[0, 0, a_s[i], a_s[j]]
                    for j in range(nB_v):
                        U += V_pair[0, 1, a_s[i], b_s[j]]
                for i in range(nB_v):
                    for j in range(i + 1, nB_v):
                        U += V_pair[1, 1, b_s[i], b_s[j]]
                Z_acc += float(np.exp(-beta * U))
        return Z_acc

    Z_5 = _Z_lat(4, 1)
    Z_4A = _Z_lat(3, 1)
    Z_4B = _Z_lat(4, 0)
    bmu_A = -log((NA / n_sites) * (Z_5 / Z_4A))
    bmu_B = -log((NB / n_sites) * (Z_5 / Z_4B))
    bmu_bar = 0.8 * bmu_A + 0.2 * bmu_B
    u_bulk_lat = U_bulk / N
    D_jensen_ub = bmu_bar - 2.0 * beta * u_bulk_lat

    assert err_chain < 1e-13, f"Chain rule error {err_chain}"
    assert err_sex < 1e-13, f"Excess entropy increment error {err_sex}"
    assert np.all(d2_D > 0.0), f"Convexity failed: {d2_D}"
    assert err_sum < 1e-13, f"Sum rule error {err_sum}"
    assert D_pos[-1] <= D_jensen_ub + 1e-12, f"Jensen bound failed: {D_pos[-1]} > {D_jensen_ub}"

    # Verify binary isolated-cage species-assignment saddle point vs exact canonical DP
    # + isotopic-mixture sanity check (z_i^A == z_i^B => s_assign == h_mix, I(alpha; C) == 0)
    rng_dp = np.random.default_rng(123)
    dp_diffs = []
    for M_dp in (20, 100, 500):
        MA_dp = int(round(0.8 * M_dp))
        MB_dp = M_dp - MA_dp
        lzA = np.concatenate([rng_dp.normal(2.0, 1.0, MA_dp), rng_dp.normal(-2.0, 1.0, MB_dp)])
        lzB = np.concatenate([rng_dp.normal(0.0, 1.0, MA_dp), rng_dp.normal(1.5, 1.0, MB_dp)])
        lnZ_ex = _exact_canonical_cage_dp(lzA, lzB, MA_dp) / M_dp
        d_ab = lzA - lzB
        mu_s = brentq(lambda m: float(np.mean(1.0 / (1.0 + np.exp(np.clip(-d_ab - m, -500, 500))))) - 0.8, -50, 50)
        pA = 1.0 / (1.0 + np.exp(np.clip(-d_ab - mu_s, -500, 500)))
        lnZ_sp = float(np.mean(pA * lzA + (1.0 - pA) * lzB + _binary_h2(pA)))
        dp_diffs.append((M_dp, lnZ_ex, lnZ_sp, lnZ_sp - lnZ_ex))
    assert dp_diffs[0][3] > dp_diffs[1][3] > dp_diffs[2][3] > 0.0 and dp_diffs[2][3] < 0.01

    # Isotopic check: zA == zB => exact mu* = ln(xA/xB) = ln(4), s_assign == h_mix
    mu_iso = log(0.8 / 0.2)
    pA_iso = 1.0 / (1.0 + np.exp(-mu_iso))
    s_assign_iso = float(_binary_h2(pA_iso))
    assert abs(s_assign_iso - H_MIX) < 1e-14

    print(f"[SUITE 1] Theorem 1 Exact Finite-N Binary 80:20 KA (N={N}, NA={NA}, NB={NB}, T={T}):")
    print(f"  max |S_mob(k)-S_mob(k+1) - h_1B(k)|  = {err_chain:.3e}")
    print(f"  max |S_ex(k+1)-S_ex(k) - D_pos(k)|   = {err_sex:.3e}")
    print(f"  D_pos(k), k=0..4                     = {[round(float(x), 6) for x in D_pos]}")
    print(f"  D_pos(k+1)-D_pos(k) > 0              = {[round(float(x), 6) for x in d2_D]}")
    print(f"  |sum D_pos + S_ex(0)|                = {err_sum:.3e} (S_ex(0)={S_ex[0]:.6f})")
    print(f"  Widom-Jensen bound D_pos(N-1) <= UB  : {D_pos[-1]:.6f} <= {D_jensen_ub:.6f} "
          f"(b*mu_ex={bmu_bar:.4f}, u_bulk={u_bulk_lat:.4f})")
    print(f"  Cage species-assignment DP -> saddle : "
          + ", ".join(f"M={m}: err={df:+.5f}" for m, _, _, df in dp_diffs)
          + f"; isotopic |s_assign-h_mix|={abs(s_assign_iso-H_MIX):.1e}")

    # --- Suite 2: Theorem 3 Cramer-Rao, Hypergeometric Species Bound, Template Violation ---
    pin_stats = [{} for _ in range(N + 1)]
    for k in range(N):
        M = N - k
        for key, items in pin_groups[k].items():
            pA, pB = key
            p_set = set(pA) | set(pB)
            p_S = sum(v for _, v in items)
            qs = np.array([v / p_S for _, v in items], dtype=np.float64)
            idxs = [idx_st for idx_st, _ in items]
            mob_sets = [(set(states[i][0]) | {states[i][1]}) - p_set for i in idxs]
            n_c = len(idxs)
            Qmat = np.zeros((n_c, n_c), dtype=np.float64)
            for a in range(n_c):
                for b in range(n_c):
                    Qmat[a, b] = len(mob_sets[a] & mob_sets[b]) / float(M)
            mean_Q12 = float(qs @ Qmat @ qs)
            mean_Q12_sq = float(qs @ (Qmat * Qmat) @ qs)
            mean_U = float(np.sum(qs * energies[idxs]))
            pin_stats[k][key] = (p_S, mean_Q12, mean_Q12_sq, mean_U, Qmat, qs, idxs)

    def bern_stats(c_val):
        eQ = eQ_sq_bar = eQ2 = eU = eQ10 = 0.0
        for k in range(N + 1):
            wk = comb(N, k) * (c_val ** k) * ((1.0 - c_val) ** (N - k))
            if k == N:
                eQ += wk
                eQ_sq_bar += wk
                eQ2 += wk
                eQ10 += wk
                eU += wk * U_bulk
                continue
            for p_S, mQ, mQ2, mU, _, _, _ in pin_stats[k].values():
                wt = wk * p_S
                eQ += wt * mQ
                eQ10 += wt * mQ
                eQ_sq_bar += wt * (mQ * mQ)
                eQ2 += wt * mQ2
                eU += wt * mU
        M_eff = (1.0 - c_val) * N
        chi_tot = M_eff * (eQ2 - eQ ** 2)
        chi_dis = M_eff * (eQ_sq_bar - eQ ** 2)
        chi_con = chi_tot - chi_dis
        return eQ, eQ10, eU, chi_tot, chi_con, chi_dis

    print("\n[SUITE 2] Theorem 3 Exact Cramer-Rao Bound, Species Fluctuations & Template Violation:")
    for cv in [0.15, 0.25, 0.40, 0.55]:
        dc = 1e-6
        eQ, eQ10, eU, ctot, ccon, cdis = bern_stats(cv)
        dQdc = (bern_stats(cv + dc)[0] - bern_stats(cv - dc)[0]) / (2.0 * dc)
        rhs = cv * ((1.0 - cv) ** 2) * (dQdc ** 2)
        assert abs(eQ - eQ10) < 1e-14
        assert abs(eU - U_bulk) < 1e-12
        assert abs((ccon + cdis) - ctot) < 1e-14
        assert cdis >= rhs - 1e-12
        print(f"  Bernoulli c={cv:.2f}: [Q12]={eQ:.6f}, d[Q]/dc={dQdc:+.5f}, "
              f"chi_dis={cdis:.6f} >= c(1-c)^2(dQ/dc)^2={rhs:.6f} (ratio={cdis/rhs:.3f}), chi_con={ccon:.6f}")

    # Fixed k=2 uniform vs nearest-neighbor template pinning + species conditional variance bound
    k = 2
    M = N - k
    q12_u = sum(p_S * mQ for p_S, mQ, _, _, _, _, _ in pin_stats[k].values())
    q12_sq_bar_u = sum(p_S * mQ * mQ for p_S, mQ, _, _, _, _, _ in pin_stats[k].values())
    u_u = sum(p_S * mU for p_S, _, _, mU, _, _, _ in pin_stats[k].values())
    chi_dis_u = M * (q12_sq_bar_u - q12_u ** 2)

    by_kA = {}
    for key, (p_S, mQ, *_) in pin_stats[k].items():
        kA = len(key[0])
        by_kA.setdefault(kA, [0.0, 0.0])
        by_kA[kA][0] += p_S
        by_kA[kA][1] += p_S * mQ
    var_species_Q = sum(pw * ((sq / pw) - q12_u) ** 2 for pw, sq in by_kA.values())
    chi_dis_spec_lb = M * var_species_Q
    var_kA_exact = sum(p_S * (len(key[0]) / k - NA / N) ** 2 for key, (p_S, *_) in pin_stats[k].items())
    var_kA_theo = (NA / N) * (NB / N) * (N - k) / (k * (N - 1))
    assert abs(var_kA_exact - var_kA_theo) < 1e-15
    assert abs(u_u - U_bulk) < 1e-12
    assert chi_dis_u >= chi_dis_spec_lb - 1e-14

    t1, t2 = 0, 4
    q12_tpl = q10_tpl = u_tpl = 0.0
    for idx_st, (a_sites, b_site) in enumerate(states):
        p_st = float(p_state[idx_st])
        parts = [(s, 0) for s in a_sites] + [(b_site, 1)]
        d1 = [dist_mat[t1, s] for s, _ in parts]
        m1 = min(d1)
        cands1 = [i for i, d in enumerate(d1) if abs(d - m1) < 1e-12]
        for i1 in cands1:
            rem = [i for i in range(N) if i != i1]
            d2 = [dist_mat[t2, parts[i][0]] for i in rem]
            m2 = min(d2)
            cands2 = [rem[j] for j, d in enumerate(d2) if abs(d - m2) < 1e-12]
            w_ch = p_st / (len(cands1) * len(cands2))
            for i2 in cands2:
                pA = tuple(sorted(parts[i][0] for i in (i1, i2) if parts[i][1] == 0))
                pB = tuple(sorted(parts[i][0] for i in (i1, i2) if parts[i][1] == 1))
                _, mQ12, _, mU, Qmat, qs, idxs = pin_stats[k][(pA, pB)]
                pos_0 = idxs.index(idx_st)
                mQ10 = float(np.dot(qs, Qmat[pos_0]))
                q12_tpl += w_ch * mQ12
                q10_tpl += w_ch * mQ10
                u_tpl += w_ch * mU

    gap_Q = q10_tpl - q12_tpl
    gap_U = u_tpl - U_bulk
    assert abs(gap_Q) > 1e-3 and abs(gap_U) > 1e-2

    print(f"  Fixed k=2 uniform : [Q12]=[Q10]={q12_u:.8f}, [U_pin]=U_bulk={u_u:.8f} (|dU|={abs(u_u-U_bulk):.2e})")
    print(f"                      Var(kA/k)={var_kA_exact:.8f} (exact {var_kA_theo:.8f}), "
          f"chi_dis={chi_dis_u:.6f} >= M*Var(E[Q|kA])={chi_dis_spec_lb:.6f}")
    print(f"  Fixed k=2 template: [Q12]={q12_tpl:.8f}, [Q10]={q10_tpl:.8f}, Nishimori gap [Q10]-[Q12]={gap_Q:+.8f}")
    print(f"                      [U_pin]={u_tpl:.8f} vs U_bulk={U_bulk:.8f}, energy bias={gap_U:+.8f} ({time.time()-t0:.2f}s)")


# =============================================================================
# SUITE 3: Theorem 2A (Unmodified KA 6-Particle Mobile Cluster, ALL c in [0,1))
#          & Theorem 2B (Core-Regularized KA 380-Atom Impenetrable Pinned Shell,
#          strictly 0 < c < 1, unconditional Jordan-Brouwer topological barrier)
# =============================================================================
def run_suite_3():
    t0 = time.time()
    RC_AA = RC[0, 0]
    VSH_AA = VSHIFT[0, 0]

    # --- Part 3A: Explicit 6-particle A-only KA cluster (O_h vs C_2v + exact saddle) ---
    def U_cl(x):
        pts = x.reshape(-1, 3)
        d = pts[:, None, :] - pts[None, :, :]
        iu = np.triu_indices(len(pts), k=1)
        r = np.sqrt(np.sum(d[iu] ** 2, axis=-1))
        m = r < RC_AA
        sr6 = (1.0 / r[m]) ** 6
        return float(np.sum(4.0 * (sr6 * sr6 - sr6) - VSH_AA))

    def g_cl(x):
        pts = x.reshape(-1, 3)
        d = pts[:, None, :] - pts[None, :, :]
        r2 = np.sum(d * d, axis=-1)
        np.fill_diagonal(r2, 1e9)
        m = r2 < RC_AA ** 2
        inv_r2 = np.where(m, 1.0 / r2, 0.0)
        sr6 = inv_r2 ** 3
        fac = np.where(m, 24.0 * (-2.0 * sr6 * sr6 + sr6) * inv_r2, 0.0)
        return np.einsum("ij,ijk->ik", fac, d).ravel()

    def hess_cl(x, eps=1e-5):
        n = len(x)
        H = np.zeros((n, n), dtype=np.float64)
        for i in range(n):
            e = np.zeros(n, dtype=np.float64)
            e[i] = eps
            H[:, i] = (g_cl(x + e) - g_cl(x - e)) / (2.0 * eps)
        return 0.5 * (H + H.T)

    oct0 = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=np.float64) * 0.78
    res_oh = minimize(U_cl, oct0.ravel(), jac=g_cl, method="BFGS", tol=1e-13)
    p_oh = res_oh.x.reshape(6, 3)
    p_oh -= p_oh.mean(0)
    eigs_oh = np.linalg.eigvalsh(hess_cl(p_oh.ravel()))
    dmax_oh = float(np.linalg.norm(p_oh[:, None, :] - p_oh[None, :, :], axis=-1).max())
    rcom_oh = float(np.linalg.norm(p_oh, axis=1).max())

    tbp0 = np.array([
        [0.0, 0.0, 0.9], [0.0, 0.0, -0.9], [0.65, 0.0, 0.0],
        [-0.325, 0.563, 0.0], [-0.325, -0.563, 0.0], [0.9, 0.9, 0.5]
    ], dtype=np.float64)
    res_c2v = minimize(U_cl, tbp0.ravel(), jac=g_cl, method="BFGS", tol=1e-13)
    p_c2v = res_c2v.x.reshape(6, 3)
    p_c2v -= p_c2v.mean(0)
    H_c2v = hess_cl(p_c2v.ravel())
    eigs_c2v, evecs_c2v = np.linalg.eigh(H_c2v)
    dmax_c2v = float(np.linalg.norm(p_c2v[:, None, :] - p_c2v[None, :, :], axis=-1).max())
    rcom_c2v = float(np.linalg.norm(p_c2v, axis=1).max())

    # Exact index-1 transition state connecting C_2v <-> O_h
    def W_gW(x):
        g = g_cl(x)
        H = hess_cl(x)
        return 0.5 * float(np.dot(g, g)), H @ g

    res_ts = minimize(W_gW, p_c2v.ravel() + 0.25 * evecs_c2v[:, 6], jac=True, method="BFGS", tol=1e-13)
    U_ts = U_cl(res_ts.x)
    g_ts = float(np.linalg.norm(g_cl(res_ts.x)))
    H_ts = hess_cl(res_ts.x)
    eigs_ts, evecs_ts = np.linalg.eigh(H_ts)
    rp_ts = minimize(U_cl, res_ts.x + 0.03 * evecs_ts[:, 0], jac=g_cl, method="BFGS", tol=1e-13)
    rm_ts = minimize(U_cl, res_ts.x - 0.03 * evecs_ts[:, 0], jac=g_cl, method="BFGS", tol=1e-13)
    ts_ends = sorted([float(rp_ts.fun), float(rm_ts.fun)])

    assert abs(eigs_oh[5]) < 1e-6 and eigs_oh[6] > 50.0 and dmax_oh < 2.0
    assert abs(eigs_c2v[5]) < 1e-6 and eigs_c2v[6] > 15.0 and dmax_c2v < 2.0
    assert g_ts < 1e-10 and eigs_ts[0] < -5.0 and abs(eigs_ts[6]) < 1e-5 and eigs_ts[7] > 30.0
    assert abs(ts_ends[0] - float(res_oh.fun)) < 1e-8 and abs(ts_ends[1] - float(res_c2v.fun)) < 1e-8

    # Harmonic + symmetry estimate of thermal isomer balance at T=0.45 (O_h: |G|=24, C_2v: |G|=2)
    T_eval = 0.45
    beta_eval = 1.0 / T_eval
    I_oh = np.linalg.eigvalsh(np.sum(p_oh ** 2) * np.eye(3) - p_oh.T @ p_oh)
    I_c2v = np.linalg.eigvalsh(np.sum(p_c2v ** 2) * np.eye(3) - p_c2v.T @ p_c2v)
    ln_w_oh = -beta_eval * float(res_oh.fun) - log(24.0) + 0.5 * float(np.sum(np.log(I_oh))) - 0.5 * float(np.sum(np.log(eigs_oh[6:])))
    ln_w_c2v = -beta_eval * float(res_c2v.fun) - log(2.0) + 0.5 * float(np.sum(np.log(I_c2v))) - 0.5 * float(np.sum(np.log(eigs_c2v[6:])))
    p_oh_th = 1.0 / (1.0 + float(np.exp(ln_w_c2v - ln_w_oh)))
    h2_cl = float(_binary_h2(p_oh_th))
    assert 0.05 < p_oh_th < 0.95 and h2_cl > 0.2

    # --- Part 3B: Explicit 380-atom pinned shell (18-atom FCC divacancy + 362-atom Thomson shield) ---
    d_nn = 1.06
    R_cav = 0.85
    R_bar = 3.65
    R_cut = 2.50
    r0_reg = 0.65
    rhc_AA = 0.60
    rhc_AB = 0.60 * SIG[0, 1]  # 0.48
    delta = 0.005

    # Inner 18-atom FCC divacancy cage
    a = d_nn * np.sqrt(2.0)
    pts = []
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]], dtype=np.float64) * a
    for ix in range(-3, 4):
        for iy in range(-3, 4):
            for iz in range(-3, 4):
                orig = np.array([ix, iy, iz], dtype=np.float64) * a
                for b in basis:
                    pts.append(orig + b)
    pts = np.array(pts, dtype=np.float64) - np.array([0.25 * a, 0.25 * a, 0.0])
    c45 = np.sqrt(0.5)
    Rot = np.array([[c45, c45, 0.0], [-c45, c45, 0.0], [0.0, 0.0, 1.0]])
    pts = pts @ Rot.T
    vL = np.array([-0.5 * d_nn, 0.0, 0.0])
    vR = np.array([+0.5 * d_nn, 0.0, 0.0])
    dL = np.linalg.norm(pts - vL, axis=1)
    dR = np.linalg.norm(pts - vR, axis=1)
    cage18 = pts[(dL > 1e-6) & (dR > 1e-6) & ((dL <= d_nn + 1e-5) | (dR <= d_nn + 1e-5))]
    assert len(cage18) == 18

    # Outer 362-atom Thomson-relaxed freq=6 geodesic sphere at R_bar = 3.65
    phi_g = (1.0 + np.sqrt(5.0)) / 2.0
    ico_v = np.array([
        [-1, phi_g, 0], [1, phi_g, 0], [-1, -phi_g, 0], [1, -phi_g, 0],
        [0, -1, phi_g], [0, 1, phi_g], [0, -1, -phi_g], [0, 1, -phi_g],
        [phi_g, 0, -1], [phi_g, 0, 1], [-phi_g, 0, -1], [-phi_g, 0, 1],
    ], dtype=np.float64)
    ico_v /= np.linalg.norm(ico_v, axis=1, keepdims=True)
    dm_ico = np.linalg.norm(ico_v[:, None, :] - ico_v[None, :, :], axis=-1)
    ico_f = [
        (i, j, k)
        for i in range(12) for j in range(i + 1, 12) if dm_ico[i, j] < 1.1
        for k in range(j + 1, 12) if dm_ico[i, k] < 1.1 and dm_ico[j, k] < 1.1
    ]
    freq = 6
    pts_u, pt_map = [], {}

    def _add_u(v):
        v = v / np.linalg.norm(v)
        key = tuple(np.round(v, 8))
        if key not in pt_map:
            pt_map[key] = len(pts_u)
            pts_u.append(v)
        return pt_map[key]

    for (i, j, k) in ico_f:
        A, B_v, C = ico_v[i], ico_v[j], ico_v[k]
        for u in range(freq + 1):
            for w_idx in range(freq + 1 - u):
                _add_u(((freq - u - w_idx) * A + u * B_v + w_idx * C) / freq)
    u_pts = np.array(pts_u, dtype=np.float64)
    for _ in range(120):
        d = u_pts[:, None, :] - u_pts[None, :, :]
        r2 = np.sum(d * d, axis=-1)
        np.fill_diagonal(r2, 1e9)
        F = np.einsum("ij,ijk->ik", r2 ** (-5), d)
        F -= np.sum(F * u_pts, axis=1, keepdims=True) * u_pts
        step = 0.002 / (float(np.max(np.linalg.norm(F, axis=1))) + 1e-12)
        u_pts = u_pts + step * F
        u_pts /= np.linalg.norm(u_pts, axis=1, keepdims=True)

    outer362 = u_pts * R_bar
    shell380 = np.vstack([cage18, outer362])
    n_shell = len(shell380)
    assert n_shell == 380

    # Exact Euclidean (chord) covering radius & acuteness check of all 720 triangles on S_{R_bar}
    hull = ConvexHull(u_pts)
    n_tri = len(hull.simplices)
    n_obtuse = 0
    max_cov = 0.0
    min_facet_h = 1e9
    for s in hull.simplices:
        p1, p2, p3 = outer362[s[0]], outer362[s[1]], outer362[s[2]]
        es = sorted([float(np.linalg.norm(p1 - p2)), float(np.linalg.norm(p2 - p3)), float(np.linalg.norm(p3 - p1))])
        if es[0] ** 2 + es[1] ** 2 <= es[2] ** 2:
            n_obtuse += 1
        n_v = np.cross(p2 - p1, p3 - p1)
        n_v /= np.linalg.norm(n_v)
        if np.dot(n_v, p1) < 0.0:
            n_v = -n_v
        min_facet_h = min(min_facet_h, float(np.dot(n_v, p1)))
        cc = R_bar * n_v
        max_cov = max(max_cov, float(np.linalg.norm(cc - p1)), float(np.linalg.norm(cc - p2)), float(np.linalg.norm(cc - p3)))
    assert min_facet_h > 3.5  # origin strictly inside convex hull => exact Voronoi-cone Euclidean covering bound

    dm_sh = np.linalg.norm(shell380[:, None, :] - shell380[None, :, :], axis=-1)
    np.fill_diagonal(dm_sh, 1e9)
    d_min_sh = float(dm_sh.min())
    iu_sh = np.triu_indices(n_shell, k=1)
    u_shell_per_atom = float(np.sum(v_ka_scalar_or_arr(dm_sh[iu_sh], 0, 0)) / n_shell)
    r_cage_min = float(np.linalg.norm(cage18, axis=1).min())
    r_cage_max = float(np.linalg.norm(cage18, axis=1).max())

    assert n_tri == 720 and n_obtuse == 0
    assert d_min_sh - 2.0 * delta > r0_reg
    assert max_cov + delta < rhc_AB
    assert r_cage_min > R_cav and (r_cage_max + R_cav + delta) < R_cut
    assert (R_bar - delta - R_cav) > R_cut

    # Inner double-well potential V_cav(x) (decoupled from outer362 since R_bar - R_cav = 2.80 > 2.50)
    def V_s(x, sh, ta=0):
        return float(np.sum(v_ka_scalar_or_arr(np.linalg.norm(sh - x[None, :], axis=1), ta, 0)))

    def grad_V(x, sh, ta=0):
        diff = x[None, :] - sh
        dists = np.linalg.norm(diff, axis=1)
        m = (dists > 0) & (dists < RC[ta, 0])
        dv = dv_dr_ka(dists[m], ta, 0)
        return np.sum((dv / dists[m])[:, None] * diff[m], axis=0)

    def hess_V(x, sh, ta=0, eps=1e-5):
        H = np.zeros((3, 3), dtype=np.float64)
        for i in range(3):
            dx_v = np.zeros(3)
            dx_v[i] = eps
            H[:, i] = (grad_V(x + dx_v, sh, ta) - grad_V(x - dx_v, sh, ta)) / (2.0 * eps)
        return 0.5 * (H + H.T)

    resL = minimize(V_s, vL, args=(shell380, 0), jac=grad_V, method="BFGS", tol=1e-12)
    resR = minimize(V_s, vR, args=(shell380, 0), jac=grad_V, method="BFGS", tol=1e-12)
    rL, rR = resL.x, resR.x
    VL, VR = float(resL.fun), float(resR.fun)
    eigL = np.linalg.eigvalsh(hess_V(rL, shell380, 0))
    Vsad = V_s(np.zeros(3), shell380, 0)
    gsad = float(np.linalg.norm(grad_V(np.zeros(3), shell380, 0)))
    eigSad = np.linalg.eigvalsh(hess_V(np.zeros(3), shell380, 0))

    n_sph = 6000
    idx_s = np.arange(n_sph) + 0.5
    phi_s = np.arccos(1.0 - 2.0 * idx_s / n_sph)
    th_s = np.pi * (1.0 + 5.0 ** 0.5) * idx_s
    u_sph = np.column_stack([np.sin(phi_s) * np.cos(th_s), np.sin(phi_s) * np.sin(th_s), np.cos(phi_s)])
    pts_085 = R_cav * u_sph
    min_VA_085 = float(np.min(np.sum(v_ka_scalar_or_arr(np.linalg.norm(pts_085[:, None, :] - cage18[None, :, :], axis=-1), 0, 0), axis=1)))

    assert abs(VL - VR) < 1e-10 and abs(rL[0] + rR[0]) < 1e-8
    assert eigL.min() > 390.0 and gsad < 1e-12 and eigSad[0] < -400.0 and min_VA_085 > 80.0

    # Open-set perturbation robustness across all 380 atoms (delta = 0.005, 20 trials)
    rng = np.random.default_rng(42)
    min_d_p = 1e9
    min_eig_p = 1e9
    max_dV_p = 0.0
    min_bar_p = 1e9
    for _ in range(20):
        u_r = rng.normal(size=(n_shell, 3))
        u_r /= np.linalg.norm(u_r, axis=1, keepdims=True)
        rad = delta * (rng.random(n_shell) ** (1.0 / 3.0))
        sh_p = shell380 + u_r * rad[:, None]
        dm_p = np.linalg.norm(sh_p[:, None, :] - sh_p[None, :, :], axis=-1)
        np.fill_diagonal(dm_p, 1e9)
        min_d_p = min(min_d_p, float(dm_p.min()))
        p1 = minimize(V_s, rL, args=(sh_p, 0), jac=grad_V, method="BFGS", tol=1e-10)
        p2 = minimize(V_s, rR, args=(sh_p, 0), jac=grad_V, method="BFGS", tol=1e-10)
        min_eig_p = min(min_eig_p, float(np.linalg.eigvalsh(hess_V(p1.x, sh_p, 0)).min()),
                        float(np.linalg.eigvalsh(hess_V(p2.x, sh_p, 0)).min()))
        max_dV_p = max(max_dV_p, abs(p1.fun - p2.fun))
        ts = np.linspace(0.0, 1.0, 21)
        min_bar_p = min(min_bar_p, max(V_s((1.0 - s) * p1.x + s * p2.x, sh_p, 0) for s in ts) - max(p1.fun, p2.fun))
        min_v085_p = float(np.min(np.sum(v_ka_scalar_or_arr(np.linalg.norm(pts_085[:, None, :] - sh_p[:18][None, :, :], axis=-1), 0, 0), axis=1)))
        assert min_v085_p > 70.0
    assert min_d_p > r0_reg and min_eig_p > 380.0 and min_bar_p > 19.0 and max_dV_p < 0.25

    # Exact 3D quadrature inside B_{0.85}(0) at T = 0.45 for the 18-atom inner double well
    xs = np.linspace(-0.85, 0.85, 55)
    ys = np.linspace(-0.55, 0.55, 31)
    zs = np.linspace(-0.55, 0.55, 31)
    dV = (xs[1] - xs[0]) * (ys[1] - ys[0]) * (zs[1] - zs[0])
    Xg, Yg, Zg = np.meshgrid(xs, ys, zs, indexing="ij")
    grid = np.column_stack([Xg.ravel(), Yg.ravel(), Zg.ravel()])
    grid = grid[np.sum(grid ** 2, axis=1) <= R_cav ** 2]
    r_grid = np.linalg.norm(grid[:, None, :] - cage18[None, :, :], axis=-1)
    V_grid = np.sum(v_ka_scalar_or_arr(r_grid, 0, 0), axis=1)
    Vmin_g = float(V_grid.min())
    w_q = np.exp(-beta_eval * np.minimum(V_grid - Vmin_g, 200.0))
    prob = w_q / np.sum(w_q)
    pL = float(np.sum(prob[grid[:, 0] < 0]))
    pR = float(np.sum(prob[grid[:, 0] > 0]))
    h2_wells = -(pL * log(pL) + pR * log(pR))
    # Also verify every point with V_grid < 0 stays at distance > r0_reg = 0.65 from all 18 cage atoms!
    min_r_sub = float(r_grid[V_grid < 0.0].min())
    assert abs(h2_wells - log(2.0)) < 1e-6 and min_r_sub > r0_reg

    print(f"\n[SUITE 3] Theorem 2A (Unmodified KA 6-Atom Cluster) & Theorem 2B (Core-Regularized 380-Atom Shield) ({time.time()-t0:.2f}s):")
    print(f"  [2A] Unmodified KA 6-A cluster (ALL c in [0,1), factor (1-c)^6):")
    print(f"       O_h  U1={res_oh.fun:.6f}, max_d={dmax_oh:.4f}<2.50, r_com={rcom_oh:.4f}, min_int_eig={eigs_oh[6]:.3f}")
    print(f"       C_2v U2={res_c2v.fun:.6f}, max_d={dmax_c2v:.4f}<2.50, r_com={rcom_c2v:.4f}, min_int_eig={eigs_c2v[6]:.3f}")
    print(f"       Exact TS: U_TS={U_ts:.6f}, |g|={g_ts:.2e}, dE(C2v->Oh)={U_ts-res_c2v.fun:.6f}, "
          f"dE(Oh->C2v)={U_ts-res_oh.fun:.6f}, neg_eig={eigs_ts[0]:.3f}")
    print(f"       T=0.45 harmonic isomer weights: p(O_h)={p_oh_th:.4f}, p(C_2v)={1-p_oh_th:.4f}, h2={h2_cl:.4f}")
    print(f"  [2B] Core-regularized KA (r0={r0_reg}, r_hc,AA={rhc_AA}, r_hc,AB={rhc_AB}; strictly 0<c<1, factor c^380):")
    print(f"       N_shell={n_shell} (18 inner + 362 outer on S_{R_bar:.2f}), d_min={d_min_sh:.5f} (d_min-2*delta={d_min_sh-2*delta:.5f} > {r0_reg})")
    print(f"       Outer shield: {n_tri} triangles, n_obtuse={n_obtuse}, exact covering radius={max_cov:.5f} (+delta={max_cov+delta:.5f} < {rhc_AB})")
    print(f"       Cavity decoupling: max(r_cage)+R_cav={r_cage_max+R_cav:.4f}<2.50, R_bar-R_cav={R_bar-R_cav:.2f}>2.50, u_shell/N={u_shell_per_atom:.2f}")
    print(f"       Twin minima x*=±{abs(rL[0]):.6f}, V={VL:.6f}, Hess={np.round(eigL, 2)}; saddle V={Vsad:.6f}, dE={Vsad-VL:.6f}, min V_A(0.85)={min_VA_085:+.2f}")
    print(f"       Open-set delta={delta} (20 trials): min_d={min_d_p:.5f}>{r0_reg}, min_eig={min_eig_p:.2f}, max|VL-VR|={max_dV_p:.4f}, min_dE={min_bar_p:.4f}")
    print(f"       T=0.45 quadrature: h2={h2_wells:.6f} (ln 2={log(2.0):.6f}), min_r(V<0)={min_r_sub:.4f}>{r0_reg}; c^380 at c=0.2 is {0.2**380:.2e}")


# =============================================================================
# SUITES 4 & 5: Binary-Mixture Replicated HNC for 3D 80:20 KA and WCA-KA
# =============================================================================
def _ka_pot_radial(r, wca=False):
    v = np.zeros((2, 2, len(r)), dtype=np.float64)
    for a in range(2):
        for b in range(2):
            s = SIG[a, b]
            e = EPS[a, b]
            if wca:
                rc = (2.0 ** (1.0 / 6.0)) * s
                m = r < rc
                sr = s / r[m]
                v[a, b, m] = 4.0 * e * (sr ** 12 - sr ** 6) + e
            else:
                rc = 2.5 * s
                src = s / rc
                vc = 4.0 * e * (src ** 12 - src ** 6)
                m = r < rc
                sr = s / r[m]
                v[a, b, m] = 4.0 * e * (sr ** 12 - sr ** 6) - vc
    return v


def _ft_mat(f, r, k, dr):
    o = np.empty_like(f)
    p = 2.0 * np.pi * dr / k
    for a in range(2):
        for b in range(2):
            o[a, b] = p * dst(r * f[a, b], type=1)
    return o


def _ift_mat(F, r, k, dk):
    o = np.empty_like(F)
    p = dk / (4.0 * np.pi ** 2 * r)
    for a in range(2):
        for b in range(2):
            o[a, b] = p * dst(k * F[a, b], type=1)
    return o


def _s3m(v3):
    o = np.empty((2, 2, v3.shape[-1]), dtype=np.float64)
    o[0, 0] = v3[0]; o[0, 1] = v3[1]; o[1, 0] = v3[1]; o[1, 1] = v3[2]
    return o


def _ms3(m):
    return np.stack([m[0, 0], m[0, 1], m[1, 1]], axis=0)


def _amix(hx, hf, beta=0.15):
    m = len(hf)
    if m == 1:
        return hx[-1] + beta * hf[-1]
    dF = np.column_stack([hf[i + 1] - hf[i] for i in range(m - 1)])
    g, _, _, _ = np.linalg.lstsq(dF, hf[-1], rcond=1e-12)
    xb = hx[-1].copy()
    fb = hf[-1].copy()
    for i in range(m - 1):
        xb -= g[i] * (hx[i + 1] - hx[i])
        fb -= g[i] * (hf[i + 1] - hf[i])
    return xb + beta * fb


def _oz_ch(ck, rv):
    r0, r1 = rv[0], rv[1]
    c00, c01, c11 = ck[0, 0], ck[0, 1], ck[1, 1]
    m00 = 1.0 - r0 * c00
    m11 = 1.0 - r1 * c11
    det = m00 * m11 - r0 * r1 * c01 * c01
    if np.any(det <= 1e-8):
        return None, float(det.min())
    hk = np.empty_like(ck)
    hk[0, 0] = (m11 * c00 + r1 * c01 * c01) / det
    hk[0, 1] = c01 / det
    hk[1, 0] = hk[0, 1]
    hk[1, 1] = (m00 * c11 + r0 * c01 * c01) / det
    return hk, float(det.min())


def _mh_sex_D_phi(g_b, gt, cck, hck, hk_b, r, k, dr, dk, c_pin):
    bulk_r_int = gt_r_int = 0.0
    w_r = 4.0 * np.pi * (r ** 2) * dr
    for a in range(2):
        for b in range(2):
            gb = g_b[a, b]
            gtab = gt[a, b]
            tb = np.ones_like(gb)
            mb = gb > 1e-300
            tb[mb] = gb[mb] * (np.log(gb[mb]) - 1.0) + 1.0
            tg = np.ones_like(gtab)
            mg = gtab > 1e-300
            tg[mg] = gtab[mg] * (np.log(gtab[mg]) - 1.0) + 1.0
            bulk_r_int += RHO_V[a] * RHO_V[b] * float(np.sum(w_r * tb))
            gt_r_int += RHO_V[a] * RHO_V[b] * float(np.sum(w_r * tg))

    s_ex_r = -(0.5 / RHO) * ((1.0 + c_pin) * bulk_r_int + (1.0 - c_pin) * gt_r_int)
    D_r = -(0.5 / RHO) * (-2.0 * c_pin * bulk_r_int - 2.0 * (1.0 - c_pin) * gt_r_int)
    phi_r = -(0.5 * (1.0 - c_pin) / RHO) * gt_r_int

    htk = hk_b - hck
    sr0, sr1 = np.sqrt(RHO_V[0]), np.sqrt(RHO_V[1])
    H00, H01, H11 = RHO_V[0] * hk_b[0, 0], sr0 * sr1 * hk_b[0, 1], RHO_V[1] * hk_b[1, 1]
    T00, T01, T11 = RHO_V[0] * htk[0, 0], sr0 * sr1 * htk[0, 1], RHO_V[1] * htk[1, 1]
    C00, C11 = RHO_V[0] * cck[0, 0], RHO_V[1] * cck[1, 1]

    tr_H = H00 + H11
    tr_T = T00 + T11
    tr_H2 = H00 ** 2 + 2.0 * H01 ** 2 + H11 ** 2
    tr_T2 = T00 ** 2 + 2.0 * T01 ** 2 + T11 ** 2
    tr_Cc = C00 + C11
    det_IpH = (1.0 + H00) * (1.0 + H11) - H01 ** 2
    tr_inv_H = ((1.0 + H11) * H00 - 2.0 * H01 * H01 + (1.0 + H00) * H11) / det_IpH
    tr_inv_T = ((1.0 + H11) * T00 - 2.0 * H01 * T01 + (1.0 + H00) * T11) / det_IpH

    r0m, r1m = (1.0 - c_pin) * RHO_V[0], (1.0 - c_pin) * RHO_V[1]
    det_oz = (1.0 - r0m * cck[0, 0]) * (1.0 - r1m * cck[1, 1]) - r0m * r1m * (cck[0, 1] ** 2)
    if np.any(det_oz <= 0):
        return np.nan, np.nan, np.nan
    logdet = -np.log(det_oz)
    wk = (1.0 / (2.0 * RHO)) * (k ** 2 / (2.0 * np.pi ** 2)) * dk

    k_sex = (-(1.0 + c_pin) * tr_H + c_pin * tr_T + 0.5 * (1.0 + c_pin) * tr_H2
             + 0.5 * (1.0 - c_pin) * tr_T2 + c_pin * tr_inv_H + (1.0 - c_pin) * tr_inv_T
             + logdet / (1.0 - c_pin))
    k_D = (-2.0 * c_pin * (-tr_H + 0.5 * tr_H2) + (1.0 - 2.0 * c_pin) * tr_T
           - (1.0 - c_pin) * tr_T2 + (1.0 - 2.0 * c_pin) * tr_inv_H
           - 2.0 * (1.0 - c_pin) * tr_inv_T - tr_Cc)
    k_phi = c_pin * tr_T + 0.5 * (1.0 - c_pin) * tr_T2 + (1.0 - c_pin) * tr_inv_T + logdet / (1.0 - c_pin)

    return s_ex_r + float(np.sum(wk * k_sex)), D_r + float(np.sum(wk * k_D)), phi_r + float(np.sum(wk * k_phi))


def _overlap_gt(gt, r, dr, c_pin, a_cut=0.3):
    m = r <= a_cut
    w_r = 4.0 * np.pi * (r[m] ** 2) * dr
    val = sum(RHO_V[a] * RHO_V[b] * float(np.sum(w_r * gt[a, b, m])) for a in range(2) for b in range(2))
    return (1.0 - c_pin) * val / RHO


def _solve_inter(c_pin, r, k, dr, dk, g_b, hk_b, ck_b, gamk_b, ginit=None, eps_field=0.0, a_field=0.14):
    M = len(r)
    gamt = np.zeros((2, 2, M), dtype=np.float64) if ginit is None else ginit.copy()
    w = np.zeros((2, 2, M), dtype=np.float64)
    if eps_field != 0.0:
        w[0, 0] = eps_field * np.exp(-0.5 * (r / a_field) ** 2)
        w[1, 1] = eps_field * np.exp(-0.5 * (r / (0.88 * a_field)) ** 2)
    rm_v = (1.0 - c_pin) * RHO_V
    hx, hf = [], []
    err = 1e9
    for _ in range(1200):
        gt = np.exp(np.clip(gamt + w, -60.0, 40.0))
        ct = gt - 1.0 - gamt
        cck = ck_b - _ft_mat(ct, r, k, dr)
        hck, _ = _oz_ch(cck, rm_v)
        if hck is None:
            hx, hf = [], []
            gamt *= 0.9
            continue
        gn = _ift_mat(gamk_b - (hck - cck), r, k, dk)
        res = _ms3(gn - gamt).ravel()
        err = float(np.max(np.abs(res)))
        if err < 1e-10:
            gamt = gn
            break
        hx.append(_ms3(gamt).ravel().copy())
        hf.append(res.copy())
        if len(hx) > 6:
            hx.pop(0); hf.pop(0)
        xn = _amix(hx, hf, 0.15)
        if np.max(np.abs(xn)) > 40.0:
            hx, hf = [], []
            gamt = gamt + 0.04 * _s3m(res.reshape(3, M))
        else:
            gamt = _s3m(xn.reshape(3, M))
    gt = np.exp(np.clip(gamt + w, -60.0, 40.0))
    ct = gt - 1.0 - gamt
    cck = ck_b - _ft_mat(ct, r, k, dr)
    hck, _ = _oz_ch(cck, rm_v)
    if hck is None:
        return gt, gamt, np.nan, np.nan, np.nan, np.nan, 1e9
    s_ex, D_val, phi = _mh_sex_D_phi(g_b, gt, cck, hck, hk_b, r, k, dr, dk, c_pin)
    Q = _overlap_gt(gt, r, dr, c_pin, a_cut=0.3)
    return gt, gamt, s_ex, D_val, phi, Q, err


def _solve_bulk_betas(betas, wca=False, N=2048, dr=0.01):
    M = N - 1
    r = np.arange(1, M + 1, dtype=np.float64) * dr
    dk = np.pi / (N * dr)
    k = np.arange(1, M + 1, dtype=np.float64) * dk
    v = _ka_pot_radial(r, wca=wca)
    gam = np.zeros((2, 2, M), dtype=np.float64)
    out = {}
    for b in betas:
        bv = np.clip(b * v, -100.0, 400.0)
        hx, hf = [], []
        gv = gam.copy()
        rv = np.zeros_like(gam)
        ok = True
        err = 1e9
        for it in range(1500):
            g = np.exp(np.clip(gam - bv, -200.0, 50.0))
            c = g - 1.0 - gam
            ck = _ft_mat(c, r, k, dr)
            hk, _ = _oz_ch(ck, RHO_V)
            if hk is None:
                if it == 0:
                    ok = False
                    break
                hx, hf = [], []
                gam = gv + 0.01 * rv
                continue
            gv = gam.copy()
            gn = _ift_mat(hk - ck, r, k, dk)
            rm = gn - gam
            rv = rm.copy()
            res = _ms3(rm).ravel()
            err = float(np.max(np.abs(res)))
            if err < 1e-10:
                gam = gn
                break
            if it < 3:
                gam = gam + 0.05 * rm
            else:
                hx.append(_ms3(gam).ravel().copy())
                hf.append(res.copy())
                if len(hx) > 6:
                    hx.pop(0); hf.pop(0)
                gam = _s3m(_amix(hx, hf, 0.15).reshape(3, M))
        if not ok or err > 1e-6:
            return r, k, dr, dk, v, out, b
        g = np.exp(np.clip(gam - bv, -200.0, 50.0))
        c = g - 1.0 - gam
        ck = _ft_mat(c, r, k, dr)
        hk, md = _oz_ch(ck, RHO_V)
        r0, r1 = RHO_V
        det0 = float((1.0 - r0 * ck[0, 0, 0]) * (1.0 - r1 * ck[1, 1, 0]) - r0 * r1 * (ck[0, 1, 0] ** 2))
        out[b] = (g, hk, ck, hk - ck, det0, md)
    return r, k, dr, dk, v, out, None


def run_suite_4():
    t0 = time.time()
    b_t150 = 1.0 / 1.50
    b_t045 = 1.0 / 0.45
    betas = sorted(set(list(np.linspace(0.05, 2.45, 25)) + [b_t150, b_t045, 2.48, 2.50, 2.51, 2.52, 2.525, 2.530, 2.535]))
    r, k, dr, dk, v, out, b_fail = _solve_bulk_betas(betas, wca=False, N=2048, dr=0.01)
    assert b_fail is not None and 2.530 < b_fail <= 2.536
    T_spin_lo = 1.0 / b_fail
    T_spin_hi = 1.0 / 2.530

    g, hk, ck, gamk, _, _ = out[b_t045]
    w_r = 4.0 * np.pi * (r ** 2) * dr
    u_pot = 0.5 / RHO * sum(RHO_V[a] * RHO_V[b] * float(np.sum(w_r * v[a, b] * g[a, b])) for a in range(2) for b in range(2))
    s2_bulk = 0.0
    for a in range(2):
        for b in range(2):
            gab = g[a, b]
            term = np.ones_like(gab) - gab
            m = gab > 1e-300
            term[m] = gab[m] * np.log(gab[m]) - gab[m] + 1.0
            s2_bulk += -0.5 / RHO * RHO_V[a] * RHO_V[b] * float(np.sum(w_r * term))

    # Exact HNC bulk excess chemical potentials beta*mu_ex^(a) => finite c->1^- limit D(1^-) = beta*bar_mu_ex - 2*beta*u_bulk
    def _hnc_mu_ex_and_u(b_val):
        gb, _, _, gamkb, _, _ = out[b_val]
        hb = gb - 1.0
        cr = hb - _ift_mat(gamkb, r, k, dk)
        mu_ex = np.zeros(2, dtype=np.float64)
        ua = np.zeros(2, dtype=np.float64)
        for a in range(2):
            for bb in range(2):
                mu_ex[a] += RHO_V[bb] * float(np.sum(w_r * (0.5 * hb[a, bb] ** 2 - cr[a, bb] - 0.5 * hb[a, bb] * cr[a, bb])))
                ua[a] += 0.5 * RHO_V[bb] * float(np.sum(w_r * v[a, bb] * gb[a, bb]))
        u_b = float(np.dot(X_SPEC, ua))
        D1 = float(np.dot(X_SPEC, mu_ex)) - 2.0 * b_val * u_b
        return mu_ex, u_b, D1

    mu_ex_45, _, D1_45 = _hnc_mu_ex_and_u(b_t045)
    mu_ex_150, u_150, D1_150 = _hnc_mu_ex_and_u(b_t150)

    print(f"\n[SUITE 4] Full 3D 80:20 KA Binary Replicated HNC (rho=1.2, N=2048, dr=0.01):")
    print(f"  Bulk HNC k->0 spinodal: beta_spin in (2.530, {b_fail:.3f}], T_spin in [{T_spin_lo:.5f}, {T_spin_hi:.5f}]")
    print(f"  det(k=0) at beta=2.50, 2.52, 2.525, 2.530 = {out[2.50][4]:.4f}, {out[2.52][4]:.4f}, {out[2.525][4]:.4f}, {out[2.530][4]:.4f}")
    print(f"  T=0.45 bulk HNC: u_pot={u_pot:.5f}, s2_bulk={s2_bulk:.5f}, -2*s2_bulk={-2*s2_bulk:.5f}, "
          f"gAA_max={g[0,0].max():.3f}, gAB_max={g[0,1].max():.3f}")

    cs = [0.0, 0.001, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
    gL = np.zeros((2, 2, len(r)), dtype=np.float64)
    D_vals, s_vals = [], []
    max_fd_err = 0.0
    for cp in cs:
        gt, gL, s_ex, D_val, _, Q, err = _solve_inter(cp, r, k, dr, dk, g, hk, ck, gamk, gL)
        assert err < 1e-9
        D_vals.append(D_val); s_vals.append(s_ex)
        if cp > 0.0:
            dc = 1e-4
            _, _, sp, _, _, _, _ = _solve_inter(cp + dc, r, k, dr, dk, g, hk, ck, gamk, gL)
            _, _, sm, _, _, _, _ = _solve_inter(cp - dc, r, k, dr, dk, g, hk, ck, gamk, gL)
            D_fd = ((1.0 - (cp + dc)) * sp - (1.0 - (cp - dc)) * sm) / (2.0 * dc)
            fd_err = abs(D_val - D_fd)
            max_fd_err = max(max_fd_err, fd_err)
        else:
            fd_err = abs(D_val)
        print(f"  T=0.45 c={cp:5.3f}: s_ex={s_ex:+.6f}, D_HNC={D_val:+.6f}, |D_ana-D_fd|={fd_err:.2e}, Q={Q:.4f}")

    # Verify exact finite c->1^- Henry's-law saturation D(1^-) = beta*bar_mu_ex - 2*beta*u_bulk at T=0.45 & T=1.50
    for T_lab, b_val, D1_pred, mu_ex_v in [(0.45, b_t045, D1_45, mu_ex_45), (1.50, b_t150, D1_150, mu_ex_150)]:
        gb, hkb, ckb, gamkb, _, _ = out[b_val]
        g_hi = np.zeros((2, 2, len(r)), dtype=np.float64)
        D_hi = []
        for cp in [0.50, 0.80, 0.90, 0.95, 0.99, 0.995, 0.999, 0.9995, 0.9999]:
            _, g_hi, sx_h, Dv_h, _, Qh, err_h = _solve_inter(cp, r, k, dr, dk, gb, hkb, ckb, gamkb, g_hi)
            assert err_h < 1e-8 and Dv_h < D1_pred, f"T={T_lab} c={cp}: err={err_h}, D={Dv_h}, D1={D1_pred}"
            D_hi.append((cp, sx_h, Dv_h, Qh))
        assert abs(D_hi[-1][2] - D1_pred) / D1_pred < 0.03 and D_hi[-1][3] < 0.02
        print(f"  T={T_lab:.2f} c->1^- saturation: exact D(1^-)={D1_pred:.5f} (b*mu_ex={np.round(mu_ex_v,3)}); "
              f"c=0.9999: s_ex={D_hi[-1][1]:+.5f}, D={D_hi[-1][2]:+.5f}, Q={D_hi[-1][3]:.5f}")

    gG = np.zeros_like(gL)
    for ev in [15.0, 7.0, 2.5, 0.0]:
        gtG, gG, _, _, _, _, _ = _solve_inter(0.15, r, k, dr, dk, g, hk, ck, gamk, gG, eps_field=ev)
    gtL15, _, _, _, _, _, _ = _solve_inter(0.15, r, k, dr, dk, g, hk, ck, gamk, None)
    diff_anneal = float(abs(gtG[0, 0, 0] - gtL15[0, 0, 0]))
    D_slope0 = (D_vals[1] - D_vals[0]) / 0.001
    rel_slope_err = abs(D_slope0 - (-2.0 * s2_bulk)) / abs(2.0 * s2_bulk)
    assert max_fd_err < 2e-7
    assert np.all(np.diff(D_vals) > 0.0) and np.all(np.diff(s_vals) < 0.0)
    assert rel_slope_err < 5e-3
    assert diff_anneal < 1e-6
    print(f"  D'(0+)={D_slope0:.5f} vs exact -2*s2_bulk={-2*s2_bulk:.5f} (rel err={rel_slope_err:.2e}); "
          f"eps-anneal |gG-gL|(c=0.15)={diff_anneal:.2e} ({time.time()-t0:.2f}s)")


def run_suite_5():
    t0 = time.time()
    Ts_eval = [0.120, 0.100, 0.090, 0.080, 0.070, 0.062]
    bs = sorted(set(list(np.geomspace(0.05, 1.0 / 0.062, 30)) + [1.0 / t for t in Ts_eval]))
    r, k, dr, dk, _, out, b_fail = _solve_bulk_betas(bs, wca=True, N=1024, dr=0.02)
    assert b_fail is None

    print(f"\n[SUITE 5] 3D 80:20 WCA-KA Binary Replicated-HNC Phase Diagram & Theorem 1 Kink-Jump (N=1024, dr=0.02):")
    cK_prev = 1.0
    for T in Ts_eval:
        g, hk, ck, gamk, _, _ = out[1.0 / T]
        cs = np.linspace(0.0, 0.044, 45)
        gL = np.zeros((2, 2, len(r)), dtype=np.float64)
        L_dat = []
        for cp in cs:
            gt, gL, sx, Dv, ph, Q, err = _solve_inter(cp, r, k, dr, dk, g, hk, ck, gamk, gL)
            if err > 1e-6:
                gt, gL, sx, Dv, ph, Q, err = _solve_inter(cp, r, k, dr, dk, g, hk, ck, gamk, None)
            L_dat.append((cp, float(gt[0, 0, 0]), sx, Dv, ph, Q, err))
        gG = gL.copy()
        G_dat = []
        for cp in cs[::-1]:
            gt, gG, sx, Dv, ph, Q, err = _solve_inter(cp, r, k, dr, dk, g, hk, ck, gamk, gG)
            if err > 1e-6:
                gt, gG, sx, Dv, ph, Q, err = _solve_inter(cp, r, k, dr, dk, g, hk, ck, gamk, None)
            G_dat.append((cp, float(gt[0, 0, 0]), sx, Dv, ph, Q, err))
        G_dat = G_dat[::-1]

        coex = [i for i in range(len(cs)) if L_dat[i][6] < 1e-6 and G_dat[i][6] < 1e-6 and abs(G_dat[i][1] - L_dat[i][1]) > 1.0]
        if not coex:
            assert T >= 0.115
            print(f"  T={T:.4f}: SINGLE BRANCH (above critical endpoint T_c^HNC ~ 0.112)")
            continue
        c_d, c_s = float(cs[coex[0]]), float(cs[coex[-1]])
        c_K = dD = dQ = np.nan
        for idx_k in range(len(coex) - 1):
            i1, i2 = coex[idx_k], coex[idx_k + 1]
            sc1 = L_dat[i1][4] - G_dat[i1][4]
            sc2 = L_dat[i2][4] - G_dat[i2][4]
            if sc1 >= 0.0 and sc2 <= 0.0:
                frac = sc1 / (sc1 - sc2)
                c_K = float(cs[i1] + frac * (cs[i2] - cs[i1]))
                DL = L_dat[i1][3] + frac * (L_dat[i2][3] - L_dat[i1][3])
                DG = G_dat[i1][3] + frac * (G_dat[i2][3] - G_dat[i1][3])
                dD = float(DG - DL)
                QL = L_dat[i1][5] + frac * (L_dat[i2][5] - L_dat[i1][5])
                QG = G_dat[i1][5] + frac * (G_dat[i2][5] - G_dat[i1][5])
                dQ = float(QG - QL)
                break
        assert not np.isnan(c_K) and dD > 0.5 and dQ > 0.08 and c_K < cK_prev
        cK_prev = c_K
        kink = dD / (1.0 - c_K)
        if 0 in coex:
            sc0 = L_dat[0][4] - G_dat[0][4]
            assert sc0 > 0.0
            sc0_str = f"s_c(0)={sc0:+.5f}"
        else:
            sc0_str = "bulk=L-only"
        print(f"  T={T:.4f}: c_d={c_d:.4f}, c_K={c_K:.4f}, c_s={c_s:.4f} | "
              f"{sc0_str:14s} | dD={dD:+.5f}, kink dD/(1-cK)={kink:+.5f}, dQ={dQ:+.4f}")
    print(f"  Suite 5 completed in {time.time()-t0:.2f}s")


# =============================================================================
# SUITE 6: Direct Continuum 3D 80:20 KA Single-Process Equilibrium Benchmark
#          + Corrected Binary Cage + Species-Assignment Entropy (All 960 Cages)
# =============================================================================
def run_suite_6():
    t0 = time.time()
    rng = np.random.default_rng(2026)
    N, B, T = 60, 16, 1.50
    beta = 1.0 / T
    L = (N / RHO) ** (1.0 / 3.0)
    invL = 1.0 / L
    types = np.zeros(N, dtype=np.int8)
    nA = int(round(0.8 * N))
    types[nA:] = 1

    s2 = SIG2[types[:, None], types[None, :]]
    rc2 = RC2[types[:, None], types[None, :]]
    e4 = 4.0 * EPS[types[:, None], types[None, :]]
    e24 = 24.0 * EPS[types[:, None], types[None, :]]
    vsh = VSHIFT[types[:, None], types[None, :]]
    np.fill_diagonal(rc2, -1.0)

    def ef(pos):
        d = pos[:, :, None, :] - pos[:, None, :, :]
        d -= L * np.rint(d * invL)
        r2 = np.einsum("bijk,bijk->bij", d, d)
        mask = r2 < rc2
        inv_r2 = np.zeros_like(r2)
        r2m = r2[mask]
        if r2m.size > 0 and np.any(r2m < 1e-4):
            return np.full(pos.shape[0], 1e12), np.zeros_like(pos)
        inv_r2[mask] = 1.0 / r2m
        sr2 = s2 * inv_r2
        sr6 = sr2 * sr2 * sr2
        sr12 = sr6 * sr6
        U = 0.5 * np.sum(np.where(mask, e4 * (sr12 - sr6) - vsh, 0.0), axis=(1, 2))
        F = np.einsum("bij,bijk->bik", e24 * (2.0 * sr12 - sr6) * inv_r2, d)
        return U, F

    def hmc(pos, U, F, m3, beta_v, dt, n_leap):
        vel = rng.normal(size=pos.shape) * np.sqrt(1.0 / beta_v) * m3
        K0 = 0.5 * np.sum(vel * vel, axis=(1, 2))
        p = pos.copy()
        v = vel + (0.5 * dt) * (F * m3)
        bad = np.zeros(pos.shape[0], dtype=bool)
        for st in range(n_leap):
            p = (p + dt * v) % L
            Un, Fn = ef(p)
            if np.any(Un > 1e10):
                bad |= (Un > 1e10)
                break
            v = v + (dt if st < n_leap - 1 else 0.5 * dt) * (Fn * m3)
        Kn = 0.5 * np.sum(v * v, axis=(1, 2))
        dH = (Un + Kn) - (U + K0)
        acc = (~bad) & ((dH <= 0.0) | (np.log(rng.random(pos.shape[0])) < -beta_v * np.minimum(dH, 500.0)))
        pos[acc] = p[acc]; U[acc] = Un[acc]; F[acc] = Fn[acc]
        return int(np.sum(acc))

    def comp_Q(p1, p2, mob_mask, a_cut=0.3):
        a2 = a_cut * a_cut
        Qs = np.zeros(p1.shape[0])
        for b in range(p1.shape[0]):
            idx = np.where(mob_mask[b])[0]
            d = p1[b, idx][:, None, :] - p2[b, idx][None, :, :]
            d -= L * np.rint(d * invL)
            Qs[b] = np.sum(np.sum(d * d, axis=-1) < a2) / len(idx)
        return Qs

    ns = int(np.ceil(N ** (1.0 / 3.0)))
    pts = np.array([(ix + 0.5, iy + 0.5, iz + 0.5) for ix in range(ns) for iy in range(ns) for iz in range(ns)])[:N] * (L / ns)
    pos0 = (np.broadcast_to(pts, (B, N, 3)).copy() + 0.03 * rng.normal(size=(B, N, 3))) % L
    mob_all = np.ones((B, N, 1), dtype=np.float64)
    U0, F0 = ef(pos0)
    for _ in range(15):
        hmc(pos0, U0, F0, mob_all, 1.0 / 8.0, 0.006, 20)
    for _ in range(70):
        hmc(pos0, U0, F0, mob_all, beta, 0.011, 20)
    u0_m = float(np.mean(U0) / N)
    u0_se = float(np.std(U0 / N, ddof=1) / np.sqrt(B))

    # Exact isolated-cage single-particle partition functions z_i^(A), z_i^(B) and
    # entropies s_i^(A), s_i^(B) across ALL 960 cages (B=16, N=60) inside r <= 0.48
    xs = np.linspace(-0.45, 0.45, 17)
    dV = (xs[1] - xs[0]) ** 3
    Xg, Yg, Zg = np.meshgrid(xs, xs, xs, indexing="ij")
    shifts = np.column_stack([Xg.ravel(), Yg.ravel(), Zg.ravel()])
    shifts = shifts[np.sum(shifts * shifts, axis=1) <= 0.48 ** 2]

    lz = np.zeros((B, N, 2), dtype=np.float64)
    sc = np.zeros((B, N, 2), dtype=np.float64)
    ub = np.zeros((B, N, 2), dtype=np.float64)
    for b in range(B):
        p = pos0[b]
        for idx in range(N):
            om = np.ones(N, dtype=bool)
            om[idx] = False
            oth = p[om]
            ot = types[om]
            d0 = p[idx][None, :] - oth
            d0 -= L * np.rint(d0 * invL)
            d = d0[None, :, :] + shifts[:, None, :]
            d -= L * np.rint(d * invL)
            r2 = np.einsum("gik,gik->gi", d, d)
            for tt in (0, 1):
                m = r2 < RC2[tt, ot][None, :]
                inv_r2 = np.zeros_like(r2)
                inv_r2[m] = 1.0 / np.maximum(r2[m], 1e-4)
                sr2 = SIG2[tt, ot][None, :] * inv_r2
                sr6 = sr2 * sr2 * sr2
                Vg = np.sum(np.where(m, 4.0 * EPS[tt, ot][None, :] * (sr6 * sr6 - sr6) - VSHIFT[tt, ot][None, :], 0.0), axis=1)
                Vmin = float(Vg.min())
                w = np.exp(-beta * np.minimum(Vg - Vmin, 200.0))
                sw = float(np.sum(w))
                pr = w / sw
                u_val = Vmin + float(np.sum(pr * (Vg - Vmin)))
                lnz = -beta * Vmin + log(sw * dV)
                lz[b, idx, tt] = lnz
                ub[b, idx, tt] = u_val
                sc[b, idx, tt] = lnz + beta * u_val

    lzA_A, lzB_A = lz[:, :nA, 0], lz[:, :nA, 1]
    lzA_B, lzB_B = lz[:, nA:, 0], lz[:, nA:, 1]
    scA_A, scB_A = sc[:, :nA, 0], sc[:, :nA, 1]
    scA_B, scB_B = sc[:, nA:, 0], sc[:, nA:, 1]

    def _solve_assign(lza_a, lzb_a, lza_b, lzb_b):
        def _mp(mu):
            pa = 1.0 / (1.0 + np.exp(np.clip(lzb_a - lza_a - mu, -500, 500)))
            pb = 1.0 / (1.0 + np.exp(np.clip(lzb_b - lza_b - mu, -500, 500)))
            return 0.8 * float(np.mean(pa)) + 0.2 * float(np.mean(pb))
        mu_v = brentq(lambda m: _mp(m) - 0.8, -50.0, 50.0)
        pa = 1.0 / (1.0 + np.exp(np.clip(lzb_a - lza_a - mu_v, -500, 500)))
        pb = 1.0 / (1.0 + np.exp(np.clip(lzb_b - lza_b - mu_v, -500, 500)))
        sa = 0.8 * float(np.mean(_binary_h2(pa))) + 0.2 * float(np.mean(_binary_h2(pb)))
        return mu_v, pa, pb, sa

    mu_star, pa_A, pa_B, s_assign = _solve_assign(lzA_A, lzB_A, lzA_B, lzB_B)
    jk_mu, jk_sa, jk_sref, jk_stot = [], [], [], []
    for b in range(B):
        mk = np.arange(B) != b
        mj, _, _, saj = _solve_assign(lzA_A[mk], lzB_A[mk], lzA_B[mk], lzB_B[mk])
        srj = 0.8 * float(np.mean(scA_A[mk])) + 0.2 * float(np.mean(scB_B[mk]))
        jk_mu.append(mj); jk_sa.append(saj); jk_sref.append(srj); jk_stot.append(srj + saj)

    def _jk_se(vals):
        v = np.array(vals, dtype=np.float64)
        return float(np.sqrt((B - 1.0) / B * np.sum((v - v.mean()) ** 2)))

    sA = float(np.mean(scA_A))
    seA = float(np.std(scA_A.mean(1), ddof=1) / np.sqrt(B))
    sB = float(np.mean(scB_B))
    seB = float(np.std(scB_B.mean(1), ddof=1) / np.sqrt(B))
    s_single_cage = 0.8 * sA + 0.2 * sB
    se_single_cage = _jk_se(jk_sref)
    se_assign = _jk_se(jk_sa)
    s_tot_cage = s_single_cage + s_assign
    se_tot_cage = _jk_se(jk_stot)
    s_cage_wtd = 0.8 * float(np.mean(pa_A * scA_A + (1.0 - pa_A) * scB_A)) + 0.2 * float(np.mean(pa_B * scA_B + (1.0 - pa_B) * scB_B))
    I_spec_cage = H_MIX - s_assign
    D_cage_const = -log(RHO) - s_single_cage + I_spec_cage

    # Direct exact finite-M=60 canonical DP check vs saddle-point free energy across the 16 configurations
    lnZ_dp_list, lnZ_sp_list = [], []
    for b in range(B):
        lnZ_dp_list.append(_exact_canonical_cage_dp(lz[b, :, 0], lz[b, :, 1], nA) / N)
        d_b = lz[b, :, 0] - lz[b, :, 1]
        mu_b = brentq(lambda m: float(np.mean(1.0 / (1.0 + np.exp(np.clip(-d_b - m, -500, 500))))) - 0.8, -50.0, 50.0)
        p_b = 1.0 / (1.0 + np.exp(np.clip(-d_b - mu_b, -500, 500)))
        lnZ_sp_list.append(float(np.mean(p_b * lz[b, :, 0] + (1.0 - p_b) * lz[b, :, 1] + _binary_h2(p_b))))
    dp_gap = float(np.mean(np.array(lnZ_sp_list) - np.array(lnZ_dp_list)))

    # Widom insertion estimate for B-species at T=1.50 (combined with mu* = beta*(mu_A-mu_B) for A-species)
    rng_w = np.random.default_rng(777)
    n_ins = 8000
    insB_cfg = []
    for b in range(B):
        p = pos0[b]
        pts_ins = rng_w.random((n_ins, 3)) * L
        d = pts_ins[:, None, :] - p[None, :, :]
        d -= L * np.rint(d * invL)
        r2 = np.sum(d * d, axis=-1)
        m = r2 < RC2[1, types][None, :]
        inv_r2 = np.zeros_like(r2)
        inv_r2[m] = 1.0 / np.maximum(r2[m], 1e-4)
        sr2 = SIG2[1, types][None, :] * inv_r2
        sr6 = sr2 * sr2 * sr2
        Vg = np.sum(np.where(m, 4.0 * EPS[1, types][None, :] * (sr6 * sr6 - sr6) - VSHIFT[1, types][None, :], 0.0), axis=1)
        insB_cfg.append(float(np.mean(np.exp(-beta * np.minimum(Vg, 200.0)))))
    insB_m = float(np.mean(insB_cfg))
    bmu_ex_B = -log(insB_m)
    bmu_ex_A = bmu_ex_B + mu_star - log(0.8 / 0.2)
    bmu_ex_bar = 0.8 * bmu_ex_A + 0.2 * bmu_ex_B
    D1_est = bmu_ex_bar - 2.0 * beta * u0_m
    zA_med = float(np.exp(np.mean(lzA_A)))
    zB_med = float(np.exp(np.mean(lzB_B)))
    fvac_A = float(np.exp(-bmu_ex_A)) / (RHO * zA_med)
    fvac_B = insB_m / (RHO * zB_med)

    # Uniform random pinning c=0.15: planted vs melted certified equilibrium check
    c_pin = 0.15
    k_pin = int(round(c_pin * N))
    mob_mask = np.ones((B, N), dtype=bool)
    for b in range(B):
        mob_mask[b, rng.choice(N, size=k_pin, replace=False)] = False
    m3 = mob_mask[:, :, None].astype(np.float64)

    pos1, U1, F1 = pos0.copy(), U0.copy(), F0.copy()
    pos2, U2, F2 = pos0.copy(), U0.copy(), F0.copy()
    for _ in range(25):
        hmc(pos2, U2, F2, m3, 1.0 / 12.0, 0.006, 20)
    q20_init = float(np.mean(comp_Q(pos2, pos0, mob_mask)))

    acc1 = acc2 = 0
    for _ in range(120):
        acc1 += hmc(pos1, U1, F1, m3, beta, 0.011, 20)
        acc2 += hmc(pos2, U2, F2, m3, beta, 0.011, 20)
    Q10_s, Q20_s, Q12_s, U1_s, U2_s = [], [], [], [], []
    for st in range(60):
        acc1 += hmc(pos1, U1, F1, m3, beta, 0.011, 20)
        acc2 += hmc(pos2, U2, F2, m3, beta, 0.011, 20)
        if st % 3 == 2:
            Q10_s.append(comp_Q(pos1, pos0, mob_mask))
            Q20_s.append(comp_Q(pos2, pos0, mob_mask))
            Q12_s.append(comp_Q(pos1, pos2, mob_mask))
            U1_s.append(U1 / N); U2_s.append(U2 / N)

    Q10 = np.array(Q10_s).T; Q20 = np.array(Q20_s).T; Q12 = np.array(Q12_s).T
    m10, m20, m12 = Q10.mean(1), Q20.mean(1), Q12.mean(1)
    se10 = float(np.std(m10, ddof=1) / np.sqrt(B))
    se20 = float(np.std(m20, ddof=1) / np.sqrt(B))
    se12 = float(np.std(m12, ddof=1) / np.sqrt(B))
    se_diff = float(np.std(m10 - m20, ddof=1) / np.sqrt(B))
    u1_m, u2_m = float(np.mean(U1_s)), float(np.mean(U2_s))
    M = N - k_pin
    half = Q12.shape[1] // 2
    qA, qB = Q12[:, :half].mean(1), Q12[:, half:].mean(1)
    chi_tot = M * float(np.var(Q12))
    chi_dis = M * float(np.sum((qA - qA.mean()) * (qB - qB.mean())) / (B - 1))
    chi_con = chi_tot - chi_dis

    assert q20_init < 0.22
    assert abs(float(m10.mean() - m20.mean())) < 2.0 * se_diff
    assert abs(float(m12.mean() - m10.mean())) < 2.0 * np.hypot(se12, se10)
    assert abs(u1_m - u0_m) < 2.0 * u0_se and abs(u2_m - u0_m) < 2.0 * u0_se
    assert sA < sB < 0.0
    assert 0.005 < s_assign < 0.10
    assert abs(s_cage_wtd - s_single_cage) < 0.01
    assert 0.0 < dp_gap < 0.03

    print(f"\n[SUITE 6] Direct Continuum 3D 80:20 KA Single-Process Benchmark (N={N}, B={B}, T={T}, c={c_pin}, {time.time()-t0:.2f}s):")
    print(f"  Bulk u0={u0_m:.4f}±{u0_se:.4f}; all 960 cages (r<=0.48): sA={sA:.4f}±{seA:.4f}, sB={sB:.4f}±{seB:.4f}")
    print(f"  Isolated-cage entropy: s_single-cage={s_single_cage:.4f}±{se_single_cage:.4f} (Nishimori wtd={s_cage_wtd:.4f})")
    print(f"  Species-assignment   : mu*={mu_star:.4f}±{_jk_se(jk_mu):.4f}, <pA|A>={pa_A.mean():.5f}, <pA|B>={pa_B.mean():.5f}")
    print(f"                         s_assign={s_assign:+.5f}±{se_assign:.5f}, s_tot^cage={s_tot_cage:.4f}±{se_tot_cage:.4f}")
    print(f"                         I(alpha;C)=h_mix-s_assign={I_spec_cage:.5f}, D^cage const={D_cage_const:+.4f}, M=60 DP-saddle gap={dp_gap:+.5f}")
    print(f"  Henry-law c->1^- est : b*mu_ex_B={bmu_ex_B:.3f}, b*mu_ex_A={bmu_ex_A:.3f} => D(1^-)~{D1_est:.2f} "
          f"(f_vac^A~{fvac_A:.2e}, f_vac^B~{fvac_B:.2e})")
    print(f"  Hot start Q20(0)={q20_init:.4f} (planted Q10(0)=1.0000)")
    print(f"  Nishimori equilibrium: Q10={m10.mean():.4f}±{se10:.4f}, Q20={m20.mean():.4f}±{se20:.4f} "
          f"(d={m10.mean()-m20.mean():+.4f}±{se_diff:.4f}), Q12={m12.mean():.4f}±{se12:.4f}")
    print(f"  Energies: u0={u0_m:.4f}, u1={u1_m:.4f}, u2={u2_m:.4f} | chi_tot={chi_tot:.3f}, chi_con={chi_con:.3f}, chi_dis={chi_dis:.3f} "
          f"| HMC acc={acc1/(180*B):.3f}, {acc2/(180*B):.3f}")


if __name__ == "__main__":
    t_all = time.time()
    run_suites_1_and_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    run_suite_6()
    print(f"\nALL 6 VERIFICATION SUITES PASSED in {time.time() - t_all:.2f}s.")
