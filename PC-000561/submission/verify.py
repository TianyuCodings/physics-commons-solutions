#!/usr/bin/env python3
"""
Self-contained numerical & algebraic verification script for Physics Commons PC-000561 (PC-561):
"The low-temperature correlated 5f state of delta-plutonium"

Dependencies: Python 3 standard library + numpy ONLY (no scipy, no numba, no network, no external files).
Runtime: ~15-25 seconds on a standard CPU.
Exits with code 0 if and only if ALL exact analytical identities, benchmarks, and quantitative claims pass.
"""
import itertools
import math
import time
import numpy as np

# ==============================================================================
# Physical Constants (CODATA 2018)
# ==============================================================================
NA = 6.02214076e23                         # mol^-1
MUB_ERG_G = 9.2740100783e-21               # erg / G
EV_TO_ERG = 1.602176634e-12                # erg / eV
KB_ERG_K = 1.380649e-16                    # erg / K
KB_EV_K = 8.617333262e-5                   # eV / K
MUB_EV_T = 5.7883818060e-5                 # eV / T
R_GAS = 8.314462618                        # J / (mol K)
NA_MUB2_EV = NA * (MUB_ERG_G ** 2) / EV_TO_ERG     # 3.2327727e-5 cm^3 eV / mol
NA_MUB_CGS = NA * MUB_ERG_G                        # 5584.9397 emu / (mol * mu_B)
GAMMA_PREF = (math.pi ** 2 / 3.0) * R_GAS * KB_EV_K * 1e3  # 2.35723 mJ/(mol K^2) per eV^-1
# Free-electron chi/gamma in [cm^3/mol] / [mJ/(mol K^2)]:
CHI_OVER_GAMMA_FREE = (3.0 * (MUB_ERG_G ** 2) / (math.pi ** 2 * (KB_ERG_K ** 2))) * 1e4  # 1.37114e-5

L_VAL = 3
N_ORB = 14


# ==============================================================================
# Exact Angular Momentum, Wigner 3j, Gaunt, and 14-Orbital Operators
# ==============================================================================
def wigner3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol for integer angular momenta."""
    if m1 + m2 + m3 != 0:
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    f = math.factorial
    num = f(j1 + j2 - j3) * f(j1 - j2 + j3) * f(-j1 + j2 + j3)
    den = f(j1 + j2 + j3 + 1)
    pref = math.sqrt(num / den) * math.sqrt(
        f(j1 + m1) * f(j1 - m1) * f(j2 + m2) * f(j2 - m2) * f(j3 + m3) * f(j3 - m3)
    )
    kmin = max(0, j2 - j3 - m1, j1 - j3 + m2)
    kmax = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = 0.0
    for k in range(kmin, kmax + 1):
        term = (
            f(k)
            * f(j1 + j2 - j3 - k)
            * f(j1 - m1 - k)
            * f(j2 + m2 - k)
            * f(j3 - j2 + m1 + k)
            * f(j3 - j1 - m2 + k)
        )
        s += ((-1) ** k) / term
    return ((-1) ** (j1 - j2 - m3)) * pref * s


def gaunt_ck(l, m1, m2, k):
    """Gaunt coefficient c^k(l, m1; l, m2) = sqrt(4pi/(2k+1)) <l m1| Y_{k,m1-m2} |l m2>."""
    q = m1 - m2
    if abs(q) > k:
        return 0.0
    return (
        ((-1) ** m1)
        * (2 * l + 1)
        * wigner3j(l, k, l, 0, 0, 0)
        * wigner3j(l, k, l, -m1, q, m2)
    )


def sp_m_s(idx):
    return (idx // 2) - L_VAL, (-0.5 if (idx % 2 == 0) else 0.5)


def sp_idx(m, s):
    return (m + L_VAL) * 2 + (0 if s < 0 else 1)


def popcount_below(mask, orb):
    return (mask & ((1 << orb) - 1)).bit_count()


def build_one_body():
    lz = np.zeros((N_ORB, N_ORB))
    lp = np.zeros((N_ORB, N_ORB))
    lm = np.zeros((N_ORB, N_ORB))
    sz = np.zeros((N_ORB, N_ORB))
    sp = np.zeros((N_ORB, N_ORB))
    sm = np.zeros((N_ORB, N_ORB))
    tz = np.zeros((N_ORB, N_ORB))
    V4 = np.zeros((N_ORB, N_ORB))
    V6 = np.zeros((N_ORB, N_ORB))
    c4 = math.sqrt(5.0 / 14.0)
    c6 = -math.sqrt(7.0 / 2.0)

    for i in range(N_ORB):
        m, s = sp_m_s(i)
        lz[i, i] = m
        sz[i, i] = s
        if m < L_VAL:
            lp[sp_idx(m + 1, s), i] = math.sqrt(L_VAL * (L_VAL + 1) - m * (m + 1))
        if m > -L_VAL:
            lm[sp_idx(m - 1, s), i] = math.sqrt(L_VAL * (L_VAL + 1) - m * (m - 1))
        if s < 0:
            sp[sp_idx(m, 0.5), i] = 1.0
        else:
            sm[sp_idx(m, -0.5), i] = 1.0

    ls = lz @ sz + 0.5 * (lp @ sm + lm @ sp)
    for j in range(N_ORB):
        m2, s2 = sp_m_s(j)
        for i in range(N_ORB):
            m1, s1 = sp_m_s(i)
            # Magnetic dipole operator t = s - 3 rhat(rhat.s)
            val = 0.0
            if s1 == s2 and m1 == m2:
                val += -2.0 * gaunt_ck(L_VAL, m1, m2, 2) * s2
            if s1 == 0.5 and s2 == -0.5 and m1 - m2 == -1:
                val += -math.sqrt(1.5) * gaunt_ck(L_VAL, m1, m2, 2)
            if s1 == -0.5 and s2 == 0.5 and m1 - m2 == +1:
                val += +math.sqrt(1.5) * gaunt_ck(L_VAL, m1, m2, 2)
            tz[i, j] = val
            # Cubic O_h crystal-field operators V4, V6
            if s1 == s2:
                q = m1 - m2
                if q == 0:
                    V4[i, j] = gaunt_ck(L_VAL, m1, m2, 4)
                    V6[i, j] = gaunt_ck(L_VAL, m1, m2, 6)
                elif abs(q) == 4:
                    V4[i, j] = c4 * gaunt_ck(L_VAL, m1, m2, 4)
                    V6[i, j] = c6 * gaunt_ck(L_VAL, m1, m2, 6)

    return {"lz": lz, "lp": lp, "lm": lm, "sz": sz, "sp": sp, "sm": sm, "ls": ls, "tz": tz, "V4": V4, "V6": V6}


def build_coulomb_tensors():
    U = {}
    for k in (2, 4, 6):
        arr = np.zeros((7, 7, 7, 7))
        for m1 in range(-3, 4):
            for m2 in range(-3, 4):
                for m3 in range(-3, 4):
                    m4 = m1 + m2 - m3
                    if -3 <= m4 <= 3:
                        arr[m1 + 3, m2 + 3, m3 + 3, m4 + 3] = (
                            gaunt_ck(3, m1, m3, k) * gaunt_ck(3, m4, m2, k)
                        )
        U[k] = arr
    return U


def build_3d_5f_dipole():
    """Exact 3d -> 5f electric dipole transition operators for M4 (3d_{3/2}) and M5 (3d_{5/2})."""
    nc = 10
    lc_z = np.zeros((nc, nc)); lc_p = np.zeros((nc, nc)); lc_m = np.zeros((nc, nc))
    sc_z = np.zeros((nc, nc)); sc_p = np.zeros((nc, nc)); sc_m = np.zeros((nc, nc))
    def c_ms(i): return (i // 2) - 2, (-0.5 if i % 2 == 0 else 0.5)
    def c_idx(m, s): return (m + 2) * 2 + (0 if s < 0 else 1)
    for i in range(nc):
        m, s = c_ms(i)
        lc_z[i, i] = m; sc_z[i, i] = s
        if m < 2: lc_p[c_idx(m+1, s), i] = math.sqrt(6 - m*(m+1))
        if m > -2: lc_m[c_idx(m-1, s), i] = math.sqrt(6 - m*(m-1))
        if s < 0: sc_p[c_idx(m, 0.5), i] = 1.0
        else: sc_m[c_idx(m, -0.5), i] = 1.0
    ls_c = lc_z @ sc_z + 0.5 * (lc_p @ sc_m + lc_m @ sc_p)
    _, Uc = np.linalg.eigh(ls_c)
    U_M4 = Uc[:, :4]
    U_M5 = Uc[:, 4:]
    D = {}
    for q in (-1, 0, +1):
        mat = np.zeros((14, 10))
        for fi in range(14):
            mf, sf = sp_m_s(fi)
            for ci in range(10):
                mc, sc = c_ms(ci)
                if sf == sc and mf - mc == q:
                    mat[fi, ci] = ((-1) ** mf) * wigner3j(3, 1, 2, 0, 0, 0) * wigner3j(3, 1, 2, -mf, q, mc)
        D[q] = mat
    iso_1h = sum(np.sum(np.abs(D[q][0, :]) ** 2) for q in (-1, 0, +1))
    M4_p = D[+1] @ U_M4 @ U_M4.T @ D[+1].T
    M4_m = D[-1] @ U_M4 @ U_M4.T @ D[-1].T
    M5_p = D[+1] @ U_M5 @ U_M5.T @ D[+1].T
    M5_m = D[-1] @ U_M5 @ U_M5.T @ D[-1].T
    M4_tot = sum(D[q] @ U_M4 @ U_M4.T @ D[q].T for q in (-1, 0, +1)) / 3.0
    M5_tot = sum(D[q] @ U_M5 @ U_M5.T @ D[q].T for q in (-1, 0, +1)) / 3.0
    return M4_p, M4_m, M5_p, M5_m, M4_tot, M5_tot, iso_1h


def build_pair_maps(U):
    pair_maps = {}
    for k in (2, 4, 6):
        Uk = U[k]
        pm = {}
        for i3 in range(N_ORB):
            m3, s3 = sp_m_s(i3)
            for i4 in range(i3 + 1, N_ORB):
                m4, s4 = sp_m_s(i4)
                tr = []
                for i1 in range(N_ORB):
                    m1, s1 = sp_m_s(i1)
                    for i2 in range(i1 + 1, N_ORB):
                        m2, s2 = sp_m_s(i2)
                        if m1 + m2 != m3 + m4:
                            continue
                        v = 0.0
                        if s1 == s3 and s2 == s4:
                            v += Uk[m1 + 3, m2 + 3, m3 + 3, m4 + 3]
                        if s1 == s4 and s2 == s3:
                            v -= Uk[m1 + 3, m2 + 3, m4 + 3, m3 + 3]
                        if abs(v) > 1e-14:
                            tr.append((i1, i2, v))
                if tr:
                    pm[(i3, i4)] = tr
        pair_maps[k] = pm
    return pair_maps


class SectorBlocks:
    """Exact M_J-block matrices (H2, H4, H6, Hls, Lz, Sz, Tz) for 5f^n (M_J >= 0 plus optional full check)."""

    def __init__(self, n_elec, ob, pair_maps, only_nonneg=True):
        self.n = n_elec
        self.only_nonneg = only_nonneg
        self.blocks = {}
        mj_masks = {}
        for comb in itertools.combinations(range(N_ORB), n_elec):
            mask = 0
            two_mj = 0
            for orb in comb:
                mask |= 1 << orb
                m, s = sp_m_s(orb)
                two_mj += int(round(2 * (m + s)))
            if only_nonneg and two_mj < 0:
                continue
            mj_masks.setdefault(two_mj, []).append(mask)

        nz_1b = {
            name: [(i, j, ob[name][i, j]) for i in range(N_ORB) for j in range(N_ORB) if abs(ob[name][i, j]) > 1e-14]
            for name in ("ls", "lz", "sz", "tz")
        }

        for two_mj, masks in sorted(mj_masks.items()):
            dim = len(masks)
            m2i = {m: idx for idx, m in enumerate(masks)}
            blk = {
                "masks": masks,
                "dim": dim,
                "H2": np.zeros((dim, dim)),
                "H4": np.zeros((dim, dim)),
                "H6": np.zeros((dim, dim)),
                "Hls": np.zeros((dim, dim)),
                "Lz": np.zeros((dim, dim)),
                "Sz": np.zeros((dim, dim)),
                "Tz": np.zeros((dim, dim)),
            }
            for name, key in (("ls", "Hls"), ("lz", "Lz"), ("sz", "Sz"), ("tz", "Tz")):
                mat = blk[key]
                for col, mask in enumerate(masks):
                    for i, j, v in nz_1b[name]:
                        if not (mask & (1 << j)):
                            continue
                        sj = -1.0 if (popcount_below(mask, j) & 1) else 1.0
                        mt = mask ^ (1 << j)
                        if mt & (1 << i):
                            continue
                        si = -1.0 if (popcount_below(mt, i) & 1) else 1.0
                        row = m2i.get(mt | (1 << i))
                        if row is not None:
                            mat[row, col] += v * sj * si
            for k, key in ((2, "H2"), (4, "H4"), (6, "H6")):
                mat = blk[key]
                pm = pair_maps[k]
                for col, mask in enumerate(masks):
                    occ = [b for b in range(N_ORB) if (mask & (1 << b))]
                    no = len(occ)
                    for a in range(no):
                        i3 = occ[a]
                        for b in range(a + 1, no):
                            i4 = occ[b]
                            tr = pm.get((i3, i4))
                            if not tr:
                                continue
                            s3 = -1.0 if (popcount_below(mask, i3) & 1) else 1.0
                            m1t = mask ^ (1 << i3)
                            s4 = -1.0 if (popcount_below(m1t, i4) & 1) else 1.0
                            m2t = m1t ^ (1 << i4)
                            sann = s3 * s4
                            for i1, i2, v in tr:
                                if (m2t & (1 << i1)) or (m2t & (1 << i2)):
                                    continue
                                s2 = -1.0 if (popcount_below(m2t, i2) & 1) else 1.0
                                m3t = m2t | (1 << i2)
                                s1 = -1.0 if (popcount_below(m3t, i1) & 1) else 1.0
                                row = m2i.get(m3t | (1 << i1))
                                if row is not None:
                                    mat[row, col] += v * sann * s2 * s1
            self.blocks[two_mj] = blk

    def solve(self, F2, F4, F6, zeta, max_two_mj_scan=None):
        """Exact full-spectrum M_J-block diagonalization exploiting exact time-reversal E(-MJ)=E(+MJ)."""
        block_res = {}
        E0 = float("inf")
        for two_mj, blk in self.blocks.items():
            if max_two_mj_scan is not None and abs(two_mj) > max_two_mj_scan:
                continue
            H = F2 * blk["H2"] + F4 * blk["H4"] + F6 * blk["H6"] + zeta * blk["Hls"]
            evals, evecs = np.linalg.eigh(H)
            block_res[two_mj] = (evals, evecs)
            if evals[0] < E0:
                E0 = evals[0]

        gs_states = []  # (two_mj, idx, weight: 2 if only_nonneg and two_mj>0 else 1)
        E1 = float("inf")
        for two_mj, (evals, evecs) in block_res.items():
            w_tr = 2 if (self.only_nonneg and two_mj > 0) else 1
            for i, e in enumerate(evals):
                de = e - E0
                if de < 1e-8:
                    gs_states.append((two_mj, i, w_tr))
                elif de < E1:
                    E1 = de

        deg = sum(w for _, _, w in gs_states)
        J_val = 0.5 * (deg - 1)
        max_two_mj = max(abs(t) for t, _, _ in gs_states)
        assert abs(max_two_mj - round(2 * J_val)) < 1e-9

        ls_sum = 0.0
        vv_M, vv_L, vv_S, vv_T, vv_M_first = 0.0, 0.0, 0.0, 0.0, 0.0
        max_state_obs = None

        for two_mj, i0, w_tr in gs_states:
            blk = self.blocks[two_mj]
            evals, evecs = block_res[two_mj]
            v0 = evecs[:, i0]
            ls_sum += w_tr * float(v0 @ (blk["Hls"] @ v0))

            Mz_v0 = (blk["Lz"] + 2.0 * blk["Sz"]) @ v0
            Lz_v0 = blk["Lz"] @ v0
            Sz_v0 = blk["Sz"] @ v0
            Tz_v0 = blk["Tz"] @ v0

            if two_mj == max_two_mj:
                max_state_obs = (
                    float(v0 @ Lz_v0),
                    float(v0 @ Sz_v0),
                    float(v0 @ Tz_v0),
                    float(v0 @ Mz_v0),
                )

            de = evals - E0
            exc = de > 1e-8
            if np.any(exc):
                V_exc = evecs[:, exc]
                de_exc = de[exc]
                m_proj = V_exc.T @ Mz_v0
                l_proj = V_exc.T @ Lz_v0
                s_proj = V_exc.T @ (2.0 * Sz_v0)
                t_proj = V_exc.T @ Tz_v0
                inv_de = 1.0 / de_exc
                vv_M += w_tr * float(np.sum((m_proj ** 2) * inv_de))
                vv_L += w_tr * float(np.sum((l_proj * m_proj) * inv_de))
                vv_S += w_tr * float(np.sum((s_proj * m_proj) * inv_de))
                vv_T += w_tr * float(np.sum((t_proj * m_proj) * inv_de))
                fmask = np.abs(de_exc - E1) < 1e-6
                vv_M_first += w_tr * float(np.sum((m_proj[fmask] ** 2) * inv_de[fmask]))

        ls_avg = ls_sum / deg
        nh = 14 - self.n
        B_val = 0.6 - (4.0 / 15.0) * ls_avg / nh

        lz_m, sz_m, tz_m, mz_m = max_state_obs
        if J_val > 1e-6:
            g_J = mz_m / J_val
            mu_eff = abs(g_J) * math.sqrt(J_val * (J_val + 1.0))
            C2 = lz_m / mz_m
            tz_over_sz_intra = tz_m / sz_m if abs(sz_m) > 1e-12 else 0.0
        else:
            g_J, mu_eff, C2, tz_over_sz_intra = 0.0, 0.0, 0.0, 0.0

        vv_M /= deg; vv_L /= deg; vv_S /= deg; vv_T /= deg; vv_M_first /= deg
        chi_VV = 2.0 * NA_MUB2_EV * vv_M * 1e4
        chi_VV_first = 2.0 * NA_MUB2_EV * vv_M_first * 1e4
        ratio_muL_muS_VV = vv_L / vv_S if abs(vv_S) > 1e-14 else float("nan")
        tz_over_sz_vv = vv_T / (0.5 * vv_S) if abs(vv_S) > 1e-14 else 0.0

        return {
            "n": self.n, "J": J_val, "deg": deg, "E1_eV": E1, "ls": ls_avg,
            "B": B_val, "g_J": g_J, "mu_eff": mu_eff, "C2": C2,
            "tz_over_sz_intra": tz_over_sz_intra,
            "chi_VV": chi_VV, "chi_VV_first": chi_VV_first,
            "ratio_muL_muS_VV": ratio_muL_muS_VV,
            "tz_over_sz_vv": tz_over_sz_vv,
            "seff_over_s_vv": 1.0 + 3.0 * tz_over_sz_vv,
        }


def compute_1rdm_in_block(masks, vec):
    m2i = {m: idx for idx, m in enumerate(masks)}
    rho = np.zeros((N_ORB, N_ORB))
    for col, mask in enumerate(masks):
        vc = vec[col]
        if abs(vc) < 1e-16:
            continue
        for j in range(N_ORB):
            if not (mask & (1 << j)):
                continue
            sj = -1.0 if (popcount_below(mask, j) & 1) else 1.0
            mt = mask ^ (1 << j)
            for i in range(N_ORB):
                if mt & (1 << i):
                    continue
                si = -1.0 if (popcount_below(mt, i) & 1) else 1.0
                row = m2i.get(mt | (1 << i))
                if row is not None:
                    rho[i, j] += vec[row] * vc * sj * si
    return rho


# ==============================================================================
# Verification Sections
# ==============================================================================
def verify_section_0_benchmarks(ob, U, pair_maps, sec):
    print("=" * 84)
    print("SECTION 0: MACHINE-PRECISION BENCHMARKS (f^2, 3d->5f DIPOLE, LS/jj LIMITS)")
    print("=" * 84)

    # 0.1 Exact Condon-Shortley f^2 Coulomb term energies
    masks2 = [sum(1 << o for o in c) for c in itertools.combinations(range(N_ORB), 2)]
    m2i2 = {m: i for i, m in enumerate(masks2)}
    dim2 = len(masks2)
    def build_2b(k):
        M = np.zeros((dim2, dim2))
        pm = pair_maps[k]
        for col, mask in enumerate(masks2):
            occ = [b for b in range(N_ORB) if (mask & (1 << b))]
            i3, i4 = occ[0], occ[1]
            tr = pm.get((i3, i4))
            if not tr: continue
            s3 = -1.0 if (popcount_below(mask, i3) & 1) else 1.0
            m1t = mask ^ (1 << i3)
            s4 = -1.0 if (popcount_below(m1t, i4) & 1) else 1.0
            m2t = m1t ^ (1 << i4)
            for i1, i2, v in tr:
                s2 = -1.0 if (popcount_below(m2t, i2) & 1) else 1.0
                m3t = m2t | (1 << i2)
                s1 = -1.0 if (popcount_below(m3t, i1) & 1) else 1.0
                M[m2i2[m3t | (1 << i1)], col] += v * s3 * s4 * s2 * s1
        return M
    def build_1b_f2(M1):
        M = np.zeros((dim2, dim2))
        nz = [(i, j, M1[i, j]) for i in range(N_ORB) for j in range(N_ORB) if abs(M1[i, j]) > 1e-14]
        for col, mask in enumerate(masks2):
            for i, j, v in nz:
                if not (mask & (1 << j)): continue
                sj = -1.0 if (popcount_below(mask, j) & 1) else 1.0
                mt = mask ^ (1 << j)
                if mt & (1 << i): continue
                si = -1.0 if (popcount_below(mt, i) & 1) else 1.0
                M[m2i2[mt | (1 << i)], col] += v * sj * si
        return M
    H2, H4, H6 = build_2b(2), build_2b(4), build_2b(6)
    Lz2, Lp2, Lm2 = build_1b_f2(ob["lz"]), build_1b_f2(ob["lp"]), build_1b_f2(ob["lm"])
    Sz2, Sp2, Sm2 = build_1b_f2(ob["sz"]), build_1b_f2(ob["sp"]), build_1b_f2(ob["sm"])
    L2 = Lz2 @ Lz2 + 0.5 * (Lp2 @ Lm2 + Lm2 @ Lp2)
    S2 = Sz2 @ Sz2 + 0.5 * (Sp2 @ Sm2 + Sm2 @ Sp2)
    _, V2 = np.linalg.eigh(100.0 * H2 + 10.0 * H4 + H6 + 0.01 * L2 + 0.001 * S2)
    expected_f2 = {
        (1, 0): (60.0, 198.0, 1716.0),
        (1, 2): (19.0, -99.0, 715.0),
        (1, 4): (-30.0, 97.0, 78.0),
        (1, 6): (25.0, 9.0, 1.0),
        (3, 1): (45.0, 33.0, -1287.0),
        (3, 3): (-10.0, -33.0, -286.0),
        (3, 5): (-25.0, -51.0, -13.0),
    }
    max_f2_err = 0.0
    for i in range(dim2):
        v = V2[:, i]
        L = round(0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * float(v @ L2 @ v))))
        S = round(0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * float(v @ S2 @ v))))
        c2, c4, c6 = float(v @ H2 @ v) * 225.0, float(v @ H4 @ v) * 1089.0, float(v @ H6 @ v) * 7361.64
        e2, e4, e6 = expected_f2[(2 * S + 1, L)]
        max_f2_err = max(max_f2_err, abs(c2 - e2), abs(c4 - e4), abs(c6 - e6))
    assert max_f2_err < 1e-10, f"f^2 Condon-Shortley mismatch: {max_f2_err}"
    print(f"  [PASS] Condon-Shortley f^2 all 7 LS terms (21 coefficients): max err = {max_f2_err:.2e}")

    # 0.2 Direct 3d -> 5f electric-dipole Carra-Thole check on 5f^1
    M4_p, M4_m, M5_p, M5_m, M4_tot, M5_tot, iso_1h = build_3d_5f_dipole()
    _, Uls = np.linalg.eigh(ob["ls"] + 1e-3 * (ob["lz"] + ob["sz"]))
    v_52 = Uls[:, 5]  # |j=5/2, m_j=+5/2>
    rho1 = np.outer(v_52, v_52)
    hole1 = np.eye(N_ORB) - rho1
    dI4 = float(np.trace(hole1 @ (M4_m - M4_p)))
    dI5 = float(np.trace(hole1 @ (M5_m - M5_p)))
    Itot = float(np.trace(hole1 @ (M4_tot + M5_tot)))
    lz1 = float(v_52 @ ob["lz"] @ v_52)
    sz1 = float(v_52 @ ob["sz"] @ v_52)
    tz1 = float(v_52 @ ob["tz"] @ v_52)
    err_L1 = abs(13.0 * (dI5 + dI4) / Itot - lz1)
    err_S1 = abs(6.5 * (dI5 - 1.5 * dI4) / Itot - (sz1 + 3.0 * tz1))
    assert err_L1 < 1e-14 and err_S1 < 1e-14 and abs(tz1 / sz1 - 1.6) < 1e-14
    print(f"  [PASS] 5f^1 Carra-Thole Baker Eqs.(2)-(3) direct 3d->5f dipole check: err_L={err_L1:.2e}, err_S={err_S1:.2e}, Tz/Sz={tz1/sz1:.6f}")

    # 0.3 Exact LS & jj limit checks for 5f^4, 5f^5, 5f^6
    ls_ref = {
        4: (4.0, 0.6 + (4.0/15.0)*3.5/10.0, 0.6, 1.25, 14.0/15.0),
        5: (2.5, 0.6 + (4.0/15.0)*3.0/9.0, 2.0/7.0, 0.70, 10.0/7.0),
        6: (0.0, 0.6 + (4.0/15.0)*2.0/8.0, 0.0, 1.0/6.0, 4.0),
    }
    for n in (4, 5, 6):
        r = sec[n].solve(10.0, 6.6, 4.8, 1e-4)
        J_r, B_r, g_r, E1_r, M2_r = ls_ref[n]
        me2 = r["chi_VV"] * 1e-4 * r["E1_eV"] / (2.0 * NA_MUB2_EV)
        assert abs(r["J"] - J_r) < 1e-9
        assert abs(r["B"] - B_r) < 1e-4
        assert abs(r["g_J"] - g_r) < 1e-4
        assert abs(r["E1_eV"] / 1e-4 - E1_r) < 5e-4
        assert abs(me2 - M2_r) < 5e-3
        assert abs(r["ratio_muL_muS_VV"] + 0.5) < 1e-12
        if n == 6:
            assert abs(r["tz_over_sz_vv"] + 1.0 / 6.0) < 1e-4
    print("  [PASS] Exact LS-coupling limits (5f^4, 5f^5, 5f^6): J, B, g_J, E1/zeta, |<M>|^2, muL/muS_VV=-1/2, 5f^6 Tz/Sz_VV=-1/6")

    jj_ref = {
        4: (4.0, 0.6 + (4.0/15.0)*8.0/10.0, 6.0/7.0, -0.5),
        5: (2.5, 0.6 + (4.0/15.0)*10.0/9.0, 6.0/7.0, -0.5),
        6: (0.0, 1.0, 0.0, -0.5),
    }
    for n in (4, 5, 6):
        r = sec[n].solve(1e-4, 1e-4, 1e-4, 0.30)
        J_r, B_r, g_r, tzs_r = jj_ref[n]
        assert abs(r["J"] - J_r) < 1e-9
        assert abs(r["B"] - B_r) < 1e-5
        assert abs(r["g_J"] - g_r) < 1e-4
        assert abs(r["ratio_muL_muS_VV"] + 0.5) < 1e-12
        assert abs(r["tz_over_sz_vv"] - tzs_r) < 1e-5
        if n == 5:
            me2 = r["chi_VV"] * 1e-4 * r["E1_eV"] / (2.0 * NA_MUB2_EV)
            assert abs(me2 - 20.0 / 21.0) < 1e-4
        if n == 6:
            me2 = r["chi_VV"] * 1e-4 * r["E1_eV"] / (2.0 * NA_MUB2_EV)
            assert abs(me2 - 8.0 / 7.0) < 1e-4
    print("  [PASS] Exact jj-coupling limits (5f^4, 5f^5, 5f^6): B=(0.8133, 0.8963, 1.0000), |<M>|^2=(20/21, 8/7), Tz/Sz_VV=-1/2 EXACT")

    # 0.4 Verify full-block vs ground-block fast-scan equivalence on Cowan 80% Pu
    for n, cap in ((4, 8), (5, 5), (6, 0)):
        r_full = sec[n].solve(6.97, 4.69, 3.43, 0.30, max_two_mj_scan=None)
        r_fast = sec[n].solve(6.97, 4.69, 3.43, 0.30, max_two_mj_scan=cap)
        for key in ("B", "g_J", "chi_VV", "E1_eV", "tz_over_sz_vv", "ratio_muL_muS_VV"):
            assert abs(r_full[key] - r_fast[key]) < 1e-13
    print("  [PASS] Full-M_J vs restricted-M_J fast-scan exact equivalence (<1e-13) verified for 5f^4, 5f^5, 5f^6")


def verify_section_1_theorem1(sec):
    print("\n" + "=" * 84)
    print("SECTION 1 (THEOREM 1): FULL-MULTIPLET SIMPLEX TRIANGULATION & VOLUME/ELASTICITY LINK")
    print("=" * 84)

    param_sets = [
        ("Tutchton 70% Cowan (z=0.28)", 6.10, 4.10, 3.00, 0.280),
        ("Tutchton 70% Cowan (z=0.29)", 6.10, 4.10, 3.00, 0.290),
        ("Tutchton 70% Cowan (z=0.30)", 6.10, 4.10, 3.00, 0.300),
        ("Carnall Pu3+ (1989)",         6.034, 4.588, 3.348, 0.2778),
        ("Cowan 80% Pu (z=0.30)",       6.97, 4.69, 3.43, 0.300),
        ("Kolorenc J=0.7 (z=0.31)",     8.10, 5.40, 4.00, 0.310),
        ("Cowan 100% Pu (z=0.30)",      8.71, 5.86, 4.29, 0.300),
        ("Am3+ Carnall (5f6 bench)",    6.42, 4.92, 3.54, 0.3205),
    ]
    atom = {}
    caps = {4: 8, 5: 5, 6: 0}
    for name, F2, F4, F6, zeta in param_sets:
        atom[name] = {}
        sectors = [6] if "Am3+" in name else [4, 5, 6]
        for n in sectors:
            r = sec[n].solve(F2, F4, F6, zeta, max_two_mj_scan=caps[n])
            atom[name][n] = r
            assert abs(r["ratio_muL_muS_VV"] + 0.5) < 1e-12

    print("\n  Published atomic parameter sets:")
    for name, F2, F4, F6, zeta in param_sets:
        if "Am3+" in name:
            r6 = atom[name][6]
            # Rescale to experimental Am3+:LaCl3 E1 = 2720 cm^-1 = 0.3372 eV
            chi_am_expE1 = r6["chi_VV"] * (r6["E1_eV"] / 0.3372)
            print(f"  {name:<30}: 5f^6 B={r6['B']:.4f}, E1={r6['E1_eV']:.3f} eV, chi_VV={r6['chi_VV']:.2f} (at E1=0.337eV: {chi_am_expE1:.2f}) x10^-4 (vs Am metal 8.3)")
            assert 4.4 < r6["chi_VV"] < 4.6 and 4.9 < chi_am_expE1 < 5.1
        else:
            a = atom[name]
            print(f"  {name:<30}: B=({a[4]['B']:.4f},{a[5]['B']:.4f},{a[6]['B']:.4f}), "
                  f"g5={a[5]['g_J']:.4f}, chi_VV=({a[4]['chi_VV']:.2f},{a[5]['chi_VV']:.2f},{a[6]['chi_VV']:.2f}) x10^-4")

    # Published weight distributions evaluated on Cowan 80% (z=0.30) and Tutchton 70% (z=0.29) and Carnall
    published_weights = [
        ("Janoschek 2015 DMFT",     (0.121, 0.667, 0.212)),
        ("Shim 2007 DMFT",          (0.075, 0.621, 0.304)),
        ("Huang & Lu 2020 DMFT",    (0.150, 0.715, 0.135)),
        ("van der Laan 2010 CHPES", (0.057, 0.665, 0.278)),
        ("Booth 2012 PNAS RXES",    (0.170, 0.380, 0.450)),
        ("Booth 2014 / Jan. RXES",  (0.080, 0.460, 0.460)),
        ("Tobin 2024/2026 pure 5f5",(0.000, 1.000, 0.000)),
        ("Pure 5f6 (J=0)",          (0.000, 0.000, 1.000)),
    ]
    for pname in ("Tutchton 70% Cowan (z=0.29)", "Cowan 80% Pu (z=0.30)", "Carnall Pu3+ (1989)"):
        a = atom[pname]
        print(f"\n  Weight-distribution audit [{pname}]:")
        print(f"    {'Model':<26} {'n_f':>5} {'B(M45)':>7} {'chi_VV':>7} {'+INS':>7} {'miss':>7} {'mu_bare':>7} {'f4_wt%':>7}")
        for mname, (w4, w5, w6) in published_weights:
            nf = 4.0*w4 + 5.0*w5 + 6.0*w6
            ls_avg = w4*a[4]["ls"] + w5*a[5]["ls"] + w6*a[6]["ls"]
            B_mix = 0.6 - (4.0/15.0) * ls_avg / (14.0 - nf)
            chi_vv = w4*a[4]["chi_VV"] + w5*a[5]["chi_VV"] + w6*a[6]["chi_VV"]
            tot5f = chi_vv + 0.8
            miss = 5.3 - tot5f
            mu2 = w4*(a[4]["mu_eff"]**2) + w5*(a[5]["mu_eff"]**2)
            f4_pct = (100.0 * w4*(a[4]["mu_eff"]**2) / mu2) if mu2 > 1e-12 else 0.0
            print(f"    {mname:<26} {nf:5.2f} {B_mix:7.4f} {chi_vv:7.2f} {tot5f:7.2f} {miss:+7.2f} {math.sqrt(mu2):7.3f} {f4_pct:6.1f}%")

    # Full 48-point atomic rectangle sweep: kappa in [0.65, 1.00] (8), zeta in [0.270, 0.325] (6)
    kappas = np.linspace(0.65, 1.00, 8)
    zetas = np.linspace(0.270, 0.325, 6)
    mins = {n: {k: 1e9 for k in ("B", "g_J", "mu_eff", "chi_VV", "E1", "tz_vv")} for n in (4, 5, 6)}
    maxs = {n: {k: -1e9 for k in ("B", "g_J", "mu_eff", "chi_VV", "E1", "tz_vv")} for n in (4, 5, 6)}

    # Check strict monotonicity (anti-correlation): dB/dkappa < 0 and d(chi_VV)/dkappa > 0
    grid_res = {}
    for ik, kap in enumerate(kappas):
        F2, F4, F6 = 8.71*kap, 5.86*kap, 4.29*kap
        for iz, z in enumerate(zetas):
            r = {n: sec[n].solve(F2, F4, F6, z, max_two_mj_scan=caps[n]) for n in (4, 5, 6)}
            grid_res[(ik, iz)] = r
            for n in (4, 5, 6):
                for key, rk in [("B","B"), ("g_J","g_J"), ("mu_eff","mu_eff"), ("chi_VV","chi_VV"), ("E1","E1_eV"), ("tz_vv","tz_over_sz_vv")]:
                    mins[n][key] = min(mins[n][key], r[n][rk])
                    maxs[n][key] = max(maxs[n][key], r[n][rk])

    for iz in range(len(zetas)):
        for ik in range(len(kappas) - 1):
            for n in (4, 5, 6):
                assert grid_res[(ik + 1, iz)][n]["B"] < grid_res[(ik, iz)][n]["B"], "B not decreasing with kappa!"
                assert grid_res[(ik + 1, iz)][n]["chi_VV"] > grid_res[(ik, iz)][n]["chi_VV"], "chi_VV not increasing with kappa!"
            assert grid_res[(ik + 1, iz)][5]["g_J"] < grid_res[(ik, iz)][5]["g_J"], "g_J(5f5) not decreasing with kappa!"
    print("\n  [PASS] Exact anti-correlation proved across all 48 (kappa, zeta) points: dB/dkappa < 0, d(chi_VV)/dkappa > 0, dg_J(5f5)/dkappa < 0")

    print("\n  Global bounds across full Pu atomic rectangle (kappa in [0.65, 1.00], zeta in [0.270, 0.325] eV):")
    for n in (4, 5, 6):
        print(f"    5f^{n}: B in [{mins[n]['B']:.4f}, {maxs[n]['B']:.4f}], g_J in [{mins[n]['g_J']:.4f}, {maxs[n]['g_J']:.4f}], "
              f"E1 in [{mins[n]['E1']:.3f}, {maxs[n]['E1']:.3f}] eV, chi_VV in [{mins[n]['chi_VV']:.2f}, {maxs[n]['chi_VV']:.2f}] x10^-4, "
              f"Tz/Sz_VV in [{mins[n]['tz_vv']:.3f}, {maxs[n]['tz_vv']:.3f}]")

    # Simplex feasibility across 4 constraint scenarios:
    # Constraint: chi_Bulk in [5.0, 5.5] = chi_VV + chi_INS (0.8 +/- 0.3) + chi_spd
    # Standard chi_spd in [0.4, 1.0] (Th metal = 0.9) => chi_VV in [3.2, 4.6] x10^-4
    # Generous chi_spd in [0.4, 1.5] => chi_VV in [2.7, 4.6] x10^-4
    scenarios_simplex = [
        ("N4,5 B in [0.79,0.83] (Delta=0), kap<=0.85, chi_spd<=1.0",       0.79, 0.83, 0.000, 0.851, 3.2, 4.6),
        ("N4,5 B in [0.79,0.83] (Delta=0.015), kap<=0.85, chi_spd<=1.0",   0.79, 0.83, 0.015, 0.851, 3.2, 4.6),
        ("M4,5 B in [0.82,0.86] (Baker), kap<=0.85, chi_spd<=1.0",         0.82, 0.86, 0.000, 0.851, 3.2, 4.6),
        ("N4,5 B in [0.79,0.83] (Delta=0), kap<=1.00, chi_spd<=1.0",       0.79, 0.83, 0.000, 1.001, 3.2, 4.6),
        ("N4,5 B in [0.79,0.83] (Delta=0.015), kap<=0.85, chi_spd<=1.5",   0.79, 0.83, 0.015, 0.851, 2.7, 4.6),
    ]
    print("\n  Simplex feasibility lower bounds on w6 (0.01 grid on w4<=0.30, w6<=1.00):")
    w4_grid = np.linspace(0.0, 0.30, 31)
    for label, blo, bhi, delta_ex, kap_max, cvlo, cvhi in scenarios_simplex:
        w6_min, w6_max, nf_min, nf_max, count = 1.0, 0.0, 7.0, 3.0, 0
        for ik, kap in enumerate(kappas):
            if kap > kap_max:
                continue
            for iz, z in enumerate(zetas):
                r = grid_res[(ik, iz)]
                for w4 in w4_grid:
                    w6_arr = np.linspace(0.0, 1.0 - w4, int(round((1.0 - w4) * 100)) + 1)
                    w5_arr = 1.0 - w4 - w6_arr
                    nf = 4.0*w4 + 5.0*w5_arr + 6.0*w6_arr
                    ls_avg = w4*r[4]["ls"] + w5_arr*r[5]["ls"] + w6_arr*r[6]["ls"]
                    B_obs = 0.6 - (4.0/15.0) * ls_avg / (14.0 - nf) - delta_ex
                    cv = w4*r[4]["chi_VV"] + w5_arr*r[5]["chi_VV"] + w6_arr*r[6]["chi_VV"]
                    ok = (B_obs >= blo) & (B_obs <= bhi) & (cv >= cvlo) & (cv <= cvhi)
                    if np.any(ok):
                        count += int(np.sum(ok))
                        w6_min = min(w6_min, float(w6_arr[ok].min()))
                        w6_max = max(w6_max, float(w6_arr[ok].max()))
                        nf_min = min(nf_min, float(nf[ok].min()))
                        nf_max = max(nf_max, float(nf[ok].max()))
        print(f"    {label:<60}: w6 in [{w6_min:.2f}, {w6_max:.2f}], n_f in [{nf_min:.2f}, {nf_max:.2f}] ({count} pts)")
        if "kap<=0.85, chi_spd<=1.0" in label and "Delta=0)" in label:
            assert w6_min >= 0.17
        if "M4,5" in label:
            assert w6_min >= 0.17
        if "Delta=0.015), kap<=0.85, chi_spd<=1.0" in label:
            assert w6_min >= 0.17

    # Pure 5f^5 ceiling assertion
    assert maxs[5]["chi_VV"] < 2.52
    print(f"  [PASS] Pure 5f^5 global ceiling: chi_VV(5f^5) <= {maxs[5]['chi_VV']:.2f} x10^-4 -> chi_VV + chi_INS <= {maxs[5]['chi_VV']+0.8:.2f} x10^-4 (< 5.3)")

    # Quantitative Volume & Compressibility Softening Check
    V_alpha, V_delta, V_Am = 20.0, 24.9, 29.3
    f_loc_vol = (V_delta - V_alpha) / (V_Am - V_alpha)
    dV = 4.5        # A^3 between 5f^5 and 5f^6
    w6_ref = 0.30
    E_vf = 0.084    # eV (Janoschek E_sf)
    # 1 eV/A^3 = 160.2176634 GPa
    dinvK = ((dV ** 2) / V_delta) * (w6_ref * (1.0 - w6_ref) / E_vf) / 160.2176634
    K_bare = 55.0   # GPa
    K_eff = 1.0 / (1.0 / K_bare + dinvK)
    S_Rln4 = R_GAS * math.log(4.0)
    TS_600K_meV = (600.0 * S_Rln4 / (NA * 1.602176634e-19)) * 1e3  # meV / Pu
    print(f"\n  Volume & Elasticity Quantitative Consistency:")
    print(f"    Volume interpolation f_loc = (V_delta - V_alpha)/(V_Am - V_alpha) = {f_loc_vol:.3f}")
    print(f"    Valence-fluctuation compressibility softening (w6=0.30, dV=4.5 A^3, E_vf=84 meV): "
          f"Delta(1/K)={dinvK:.4f} GPa^-1 -> K_eff={K_eff:.1f} GPa (exp 30-38 GPa)")
    print(f"    Electronic entropy stabilization at 600 K: T*R*ln(4) = {TS_600K_meV:.1f} meV/Pu (vs alpha-delta Delta_H ~ 20-40 meV/Pu)")
    assert 28.0 < K_eff < 38.0 and 65.0 < TS_600K_meV < 75.0
    return atom


def verify_section_2_theorem2(sec, ob, pair_maps, atom):
    print("\n" + "=" * 84)
    print("SECTION 2 (THEOREM 2): UNIVERSAL VAN VLECK SIGN-REVERSAL & jj-LIMIT M4 SELECTION RULE")
    print("=" * 84)

    # 2.1 Direct many-body 1-RDM 3d->5f dipole verification on field-perturbed 5f^6 (B=55 T)
    M4_p, M4_m, M5_p, M5_m, M4_tot, M5_tot, _ = build_3d_5f_dipole()
    blk6 = sec[6].blocks[0]
    F2, F4, F6, zeta = 6.97, 4.69, 3.43, 0.300
    B_T = 55.0
    H = F2*blk6["H2"] + F4*blk6["H4"] + F6*blk6["H6"] + zeta*blk6["Hls"] + MUB_EV_T * B_T * (blk6["Lz"] + 2.0*blk6["Sz"])
    _, evecs = np.linalg.eigh(H)
    v0 = evecs[:, 0]
    rho = compute_1rdm_in_block(blk6["masks"], v0)
    hole = np.eye(N_ORB) - rho
    nh = float(np.trace(hole))
    I4 = float(np.trace(hole @ M4_tot))
    I5 = float(np.trace(hole @ M5_tot))
    Itot = I4 + I5
    B_dir = I5 / Itot
    dI4 = float(np.trace(hole @ (M4_m - M4_p)))
    dI5 = float(np.trace(hole @ (M5_m - M5_p)))
    lz = float(np.trace(rho @ ob["lz"]))
    sz = float(np.trace(rho @ ob["sz"]))
    tz = float(np.trace(rho @ ob["tz"]))
    ls = float(np.trace(rho @ ob["ls"]))
    B_sr = 0.6 - (4.0 / 15.0) * ls / nh
    L_xmcd = nh * (dI5 + dI4) / Itot
    Seff_xmcd = 0.5 * nh * (dI5 - 1.5 * dI4) / Itot
    assert abs(B_dir - B_sr) < 1e-14
    assert abs((-lz) / (-2.0 * sz) + 0.5) < 1e-8
    assert abs(L_xmcd - lz) < 1e-14
    assert abs(Seff_xmcd - (sz + 3.0 * tz)) < 1e-14
    print(f"  [PASS] Exact field-perturbed 5f^6 (B=55 T) direct 1-RDM 3d->5f dipole check:")
    print(f"         B_direct={B_dir:.8f} (err={abs(B_dir-B_sr):.1e}), mu_L={-lz:+.6f}, mu_S={-2*sz:+.6f} (ratio={(-lz)/(-2*sz):.8f})")
    print(f"         Tz/Sz={tz/sz:+.6f}, 1+3(Tz/Sz)={1+3*tz/sz:+.6f}, Baker Eq.(2) err={abs(L_xmcd-lz):.1e}, Eq.(3) err={abs(Seff_xmcd-(sz+3*tz)):.1e}")
    print(f"         dI_M4/Itot={100*dI4/Itot:+.4f}%, dI_M5/Itot={100*dI5/Itot:+.4f}%, |M5/M4|={abs(dI5/dI4):.3f}")

    # 2.2 Exact O_h cubic CEF (A4, A6) check on 5f^5 (mod-8 block km=5, dim=502)
    masks_5 = []
    for comb in itertools.combinations(range(N_ORB), 5):
        mask = 0; two_mj = 0
        for orb in comb:
            mask |= 1 << orb
            m, s = sp_m_s(orb)
            two_mj += int(round(2 * (m + s)))
        if (two_mj % 8) == 5:
            masks_5.append(mask)
    dim = len(masks_5)
    m2i = {m: i for i, m in enumerate(masks_5)}
    H0 = np.zeros((dim, dim)); V4 = np.zeros((dim, dim)); V6 = np.zeros((dim, dim))
    Lz = np.zeros((dim, dim)); Sz = np.zeros((dim, dim))
    for M1, target, sc in [(ob["ls"], H0, zeta), (ob["V4"], V4, 1.0), (ob["V6"], V6, 1.0), (ob["lz"], Lz, 1.0), (ob["sz"], Sz, 1.0)]:
        nz = [(i, j, M1[i, j]) for i in range(N_ORB) for j in range(N_ORB) if abs(M1[i, j]) > 1e-14]
        for col, mask in enumerate(masks_5):
            for i, j, v in nz:
                if not (mask & (1 << j)): continue
                sj = -1.0 if (popcount_below(mask, j) & 1) else 1.0
                mt = mask ^ (1 << j)
                if mt & (1 << i): continue
                si = -1.0 if (popcount_below(mt, i) & 1) else 1.0
                row = m2i.get(mt | (1 << i))
                if row is not None:
                    target[row, col] += sc * v * sj * si
    for k, Fk in ((2, F2), (4, F4), (6, F6)):
        pm = pair_maps[k]
        for col, mask in enumerate(masks_5):
            occ = [b for b in range(N_ORB) if (mask & (1 << b))]
            for a_i in range(len(occ)):
                i3 = occ[a_i]
                for b_i in range(a_i + 1, len(occ)):
                    i4 = occ[b_i]
                    tr = pm.get((i3, i4))
                    if not tr: continue
                    s3 = -1.0 if (popcount_below(mask, i3) & 1) else 1.0
                    m1t = mask ^ (1 << i3)
                    s4 = -1.0 if (popcount_below(m1t, i4) & 1) else 1.0
                    m2t = m1t ^ (1 << i4)
                    for i1, i2, v in tr:
                        if (m2t & (1 << i1)) or (m2t & (1 << i2)): continue
                        s2 = -1.0 if (popcount_below(m2t, i2) & 1) else 1.0
                        m3t = m2t | (1 << i2)
                        s1 = -1.0 if (popcount_below(m3t, i1) & 1) else 1.0
                        row = m2i.get(m3t | (1 << i1))
                        if row is not None:
                            H0[row, col] += Fk * v * s3 * s4 * s2 * s1
    Mz = Lz + 2.0 * Sz

    cef_results = []
    for A4 in (-0.05, -0.15, -0.30):
        for A6 in (-0.15, -0.05, 0.0, +0.05, +0.15):
            ev, ec = np.linalg.eigh(H0 + A4 * V4 + A6 * V6)
            v0 = ec[:, 0]
            g_eff = 2.0 * abs(float(v0 @ (Mz @ v0)))
            dcef_meV = (ev[1] - ev[0]) * 1e3
            de = ev - ev[0]
            m_inter = de >= 0.25
            Ve = ec[:, m_inter]
            invd = 1.0 / de[m_inter]
            mp = Ve.T @ (Mz @ v0); lp = Ve.T @ (Lz @ v0); sp = Ve.T @ ((2.0 * Sz) @ v0)
            r_inter = float(np.sum(lp * mp * invd)) / float(np.sum(sp * mp * invd))
            # Intra-multiplet Gamma_7 <-> Gamma_8 Van Vleck
            m_intra = (de > 1e-7) & (de < 0.25)
            mp_in = ec[:, m_intra].T @ (Mz @ v0)
            chi_g7g8 = 2.0 * NA_MUB2_EV * float(np.sum((mp_in ** 2) / de[m_intra])) * 1e4
            cef_results.append((A4, A6, dcef_meV, g_eff, r_inter, chi_g7g8))

    r_vals = [x[4] for x in cef_results]
    g_vals = [x[3] for x in cef_results]
    r_a60 = [x[4] for x in cef_results if x[1] == 0.0]
    assert all(-0.52 < r < -0.45 for r in r_vals)
    assert all(abs(r + 0.5) < 0.01 for r in r_a60)
    assert min(g_vals) > 0.49
    print(f"  [PASS] 5f^5 O_h cubic CEF (15 (A4,A6) combos): muL/muS_VV in [{min(r_vals):.4f}, {max(r_vals):.4f}] "
          f"(A6=0: [{min(r_a60):.4f}, {max(r_a60):.4f}]), |g_G7| in [{min(g_vals):.4f}, {max(g_vals):.4f}]")

    # 2.3 Quantitative XMCD & Polarized Neutron Form Factor C2_eff Table
    a = atom["Cowan 80% Pu (z=0.30)"]
    C2_5 = a[5]["C2"]
    tzs_5i, tzs_4v, tzs_5v, tzs_6v = a[5]["tz_over_sz_intra"], a[4]["tz_over_sz_vv"], a[5]["tz_over_sz_vv"], a[6]["tz_over_sz_vv"]
    scenarios = [
        ("S1: All 5f^5 intramultiplet (chi=4.5e-4)",    4.5, 0.0, 0.0, 0.0, 8.9),
        ("S2: Pure 5f^5 (INS 0.8 + VV5 1.75)",          0.8, 0.0, a[5]["chi_VV"], 0.0, 9.0),
        ("S3: DMFT (INS 0.8 + 0.121/0.667/0.212)",      0.8, 0.121*a[4]["chi_VV"], 0.667*a[5]["chi_VV"], 0.212*a[6]["chi_VV"], 8.91),
        ("S4: RXES (INS 0.8 + 0.08/0.46/0.46)",         0.8, 0.08*a[4]["chi_VV"], 0.46*a[5]["chi_VV"], 0.46*a[6]["chi_VV"], 8.62),
        ("S5: Pure 5f^6 Van Vleck (chi=5.02e-4)",       0.0, 0.0, 0.0, a[6]["chi_VV"], 8.0),
    ]
    for BT in (6.0, 55.0):
        print(f"\n  XMCD & C2_eff Predictions at B = {BT:.0f} T (Cowan 80% Pu, z=0.30):")
        print(f"    {'Scenario':<44} {'mu_5f':>7} {'mu_L':>8} {'mu_S':>8} {'mu_Seff':>8} {'dM4%':>7} {'dM5%':>7} {'C2_eff':>7}")
        for sname, ci, cv4, cv5, cv6, nh_s in scenarios:
            ct = ci + cv4 + cv5 + cv6
            fac = (BT * 1e4 / NA_MUB_CGS) * 1e-4
            mu_t = ct * fac
            mu_L = (C2_5 * ci - (cv4 + cv5 + cv6)) * fac
            mu_S = ((1.0 - C2_5) * ci + 2.0 * (cv4 + cv5 + cv6)) * fac
            mu_Seff = (
                (1.0 - C2_5) * (1.0 + 3.0 * tzs_5i) * ci
                + 2.0 * (1.0 + 3.0 * tzs_4v) * cv4
                + 2.0 * (1.0 + 3.0 * tzs_5v) * cv5
                + 2.0 * (1.0 + 3.0 * tzs_6v) * cv6
            ) * fac
            dM4p = 100.0 * (0.4 / nh_s) * (-mu_L + mu_Seff)
            dM5p = 100.0 * (0.2 / nh_s) * (-3.0 * mu_L - 2.0 * mu_Seff)
            c2e = mu_L / mu_t
            print(f"    {sname:<44} {mu_t:7.4f} {mu_L:+8.4f} {mu_S:+8.4f} {mu_Seff:+8.4f} {dM4p:+7.3f} {dM5p:+7.3f} {c2e:+7.2f}")
            if BT == 6.0 and sname.startswith("S3"):
                assert abs(dM4p) < 0.01  # >10x below Baker's 0.1% noise!
            if BT == 55.0 and sname.startswith("S4"):
                assert dM4p < 0 and dM5p > 0  # opposite-sign M4 vs M5!
    return cef_results


def verify_section_3_theorem3(atom, cef_results):
    print("\n" + "=" * 84)
    print("SECTION 3 (THEOREM 3): IMPURITY WILSON-RATIO & CUBIC-CEF CATCH-22 BOUNDS ON DMFT")
    print("=" * 84)

    # 3.1 Janoschek (2015) INS KK + FDT internal consistency
    E_sf, Gam, T_ins = 0.084, 0.0284, 293.0
    kBT = KB_EV_K * T_ins
    w0 = math.sqrt(E_sf ** 2 + Gam ** 2)
    w = np.linspace(1e-5, 0.500, 50000)
    coth_f = 1.0 / np.tanh(w / (2.0 * kBT))
    for label, y in [
        ("Janoschek Eq.(1) raw (<=250 meV)", (w * Gam / ((w - E_sf)**2 + Gam**2)) * (w <= 0.250)),
        ("Causal DHO (w0=88.7, G=28.4, <=250 meV)", ((2*w*Gam) / ((w**2 - w0**2)**2 + (2*w*Gam)**2)) * (w <= 0.250)),
        ("Causal DHO (<=500 meV)", (2*w*Gam) / ((w**2 - w0**2)**2 + (2*w*Gam)**2)),
    ]:
        kk = (2.0 / math.pi) * np.trapezoid(y / w, w)
        chi_pp = y * (0.8e-4 / kk)
        mu2 = (3.0 / (math.pi * NA_MUB2_EV)) * np.trapezoid(chi_pp * coth_f, w)
        mu2_20 = (3.0 / (math.pi * NA_MUB2_EV)) * np.trapezoid(chi_pp[w <= 0.020] * coth_f[w <= 0.020], w[w <= 0.020])
        print(f"  INS FDT check [{label:<42}]: mu_fl={math.sqrt(mu2):.3f} uB (exp 0.6+/-0.2), <20meV={mu2_20:.4f} uB^2")
        assert 0.50 < math.sqrt(mu2) < 0.70 and mu2_20 < 0.025

    # 3.2 Model-independent Wilson ratio R_W & gamma_max bounds from chi_INS(0)=0.8(3) x10^-4
    a = atom["Cowan 80% Pu (z=0.30)"]
    g5 = a[5]["g_J"]
    meff_5 = a[5]["mu_eff"]
    meff_G7 = (5.0 / 3.0) * g5 * math.sqrt(0.75)
    meff_G8 = math.sqrt(65.0 / 12.0) * g5
    meff_mix = math.sqrt((0.121 * a[4]["mu_eff"]**2 + 0.667 * meff_5**2) / (0.121 + 0.667))

    print(f"\n  Model-independent impurity bounds from chi_INS(0) = 0.8(3) x10^-4 (g_J={g5:.4f}):")
    print(f"    {'Multiplet':<22} {'N':>2} {'mu_eff':>6} {'R_W(42.3)':>9} {'R_W(64)':>8} {'g_max(0.8)':>10} {'g_max(1.1)':>10} {'g_Kondo(0.8)':>12}")
    for label, N, meff in [
        ("5f^5 J=5/2 (unsplit)", 6, meff_5),
        ("DMFT f4/f5 mix",       6, meff_mix),
        ("5f^5 Gamma_8 quartet", 4, meff_G8),
        ("5f^5 Gamma_7 doublet", 2, meff_G7),
    ]:
        rw_k = N / (N - 1.0)
        rw42 = (3.0 / meff**2) * (0.8e-4 / (CHI_OVER_GAMMA_FREE * 42.3))
        rw64 = (3.0 / meff**2) * (0.8e-4 / (CHI_OVER_GAMMA_FREE * 64.0))
        gm08 = (3.0 / meff**2) * (0.8e-4 / CHI_OVER_GAMMA_FREE)
        gm11 = (3.0 / meff**2) * (1.1e-4 / CHI_OVER_GAMMA_FREE)
        gk08 = gm08 / rw_k
        print(f"    {label:<22} {N:2d} {meff:6.3f} {rw42:9.3f} {rw64:8.3f} {gm08:10.1f} {gm11:10.1f} {gk08:12.1f}")
        if N == 6:
            assert rw42 < 0.30 and gm08 < 11.0
        if N == 4:
            assert rw42 < 0.45 and gm08 < 18.0
        if N == 2:
            assert 40.0 < gm08 < 48.0 and 20.0 < gk08 < 24.0

    # 3.3 Exact Cubic-CEF Catch-22: Gamma_7 <-> Gamma_8 intra-multiplet Van Vleck
    # Analytical: |<Gamma_8|J_z|Gamma_7>|^2 = 20/9 -> chi_VV(G7-G8) = w5 * (40/9) * NA_MUB2_EV * g_J^2 / Delta_CEF
    # Compare against exact O_h ED at A4=-0.05, A6=0 (small CEF limit -> Delta_CEF = 1.41 meV):
    a4_small = [x for x in cef_results if abs(x[0] + 0.05) < 1e-9 and abs(x[1]) < 1e-9][0]
    dcef_eV = a4_small[2] * 1e-3
    chi_analytic = (40.0 / 9.0) * NA_MUB2_EV * (g5 ** 2) / dcef_eV * 1e4
    chi_ed = a4_small[5]
    rel_diff = abs(chi_ed - chi_analytic) / chi_analytic
    assert rel_diff < 0.05, f"Gamma_7-Gamma_8 analytic vs ED mismatch: {rel_diff}"
    # Minimum Delta_CEF so chi_VV(G7-G8) <= chi_INS(0) = 0.8e-4 (and +1sigma 1.1e-4)
    dcef_min_w1 = (40.0 / 9.0) * NA_MUB2_EV * (g5 ** 2) / 0.8e-4 * 1e3      # meV (w5=1.0)
    dcef_min_w66 = 0.667 * dcef_min_w1                                      # meV (w5=0.667)
    dcef_min_w66_1sig = 0.667 * (40.0 / 9.0) * NA_MUB2_EV * (g5 ** 2) / 1.1e-4 * 1e3
    print(f"\n  [PASS] Exact Cubic-CEF Catch-22 (Gamma_7 <-> Gamma_8, |<G8|Jz|G7>|^2 = 20/9):")
    print(f"         ED vs analytic at Delta_CEF={a4_small[2]:.2f} meV: ED={chi_ed:.2f} vs analytic={chi_analytic:.2f} x10^-4 (J-mixing diff {100*rel_diff:.1f}%)")
    print(f"         Required Delta_CEF >= {dcef_min_w1:.0f} meV (w5=1), >= {dcef_min_w66:.0f} meV (w5=0.67), >= {dcef_min_w66_1sig:.0f} meV (w5=0.67, +1sigma INS)")
    assert dcef_min_w66 > 200.0


def verify_section_4_theorem4(atom, cef_results):
    print("\n" + "=" * 84)
    print("SECTION 4 (THEOREM 4): AUDIT OF WARTENBE (2022) PSEUDOGAP & HARRISON (2019) MODELS")
    print("=" * 84)

    a = atom["Cowan 80% Pu (z=0.30)"]
    g5 = a[5]["g_J"]
    g_LS = 2.0 / 7.0

    # 4.1 Verify Wartenbe Fig. 3(c) axis scaling & exact moment enhancement factors
    chi_wart_40 = 0.25 * (g_LS ** 2) * NA_MUB2_EV * 40.0 * 1e6  # 26.39 x10^-6 emu/mol at D=40 eV^-1
    assert abs(chi_wart_40 - 26.390) < 0.01
    mu2_w = 0.25 * (g_LS ** 2)
    mu2_G7_LS = ((5.0 / 6.0) * g_LS) ** 2
    mu2_G7_IC = ((5.0 / 6.0) * g5) ** 2
    mu2_G7_lo = ((5.0 / 6.0) * 0.3593) ** 2   # global min over kappa in [0.65,1.00], zeta in [0.270,0.325]
    mu2_G7_hi = ((5.0 / 6.0) * 0.5310) ** 2   # global max over same rectangle
    mu2_G8_IC = (65.0 / 36.0) * (g5 ** 2)
    mu2_J52_IC = (35.0 / 12.0) * (g5 ** 2)

    r_LS = mu2_G7_LS / mu2_w
    r_G7 = mu2_G7_IC / mu2_w
    r_G7_lo, r_G7_hi = mu2_G7_lo / mu2_w, mu2_G7_hi / mu2_w
    r_G8 = mu2_G8_IC / mu2_w
    r_J52 = mu2_J52_IC / mu2_w
    assert abs(r_LS - 25.0 / 9.0) < 1e-12
    print(f"  [PASS] Wartenbe Fig. 3(c) right-axis check: D=40 eV^-1 -> chi = {chi_wart_40:.2f} x10^-6 emu/mol")
    print(f"  Exact <mu_z^2> enhancement factors relative to Wartenbe (g=2/7, J=1/2; <mu_z^2>={mu2_w:.5f} uB^2):")
    print(f"    Gamma_7 (pure LS, g=2/7):     {r_LS:5.2f}x (exact 25/9)")
    print(f"    Gamma_7 (IC, g=0.4355):       {r_G7:5.2f}x (full Pu IC rectangle: {r_G7_lo:.2f}x - {r_G7_hi:.2f}x)")
    print(f"    Gamma_7 (IC + O_h J-mixing):  {min((x[3]/g_LS)**2 for x in cef_results):.2f}x - {max((x[3]/g_LS)**2 for x in cef_results):.2f}x (A6=0: {min((x[3]/g_LS)**2 for x in cef_results if x[1]==0):.2f}x - {max((x[3]/g_LS)**2 for x in cef_results if x[1]==0):.2f}x)")
    print(f"    Gamma_8 (IC, g=0.4355):       {r_G8:5.2f}x")
    print(f"    Unsplit J=5/2 (IC, g=0.4355): {r_J52:5.2f}x")

    # Direct evaluation on Wartenbe Fig. 3(c) published D(T) downturns (Delta_D = 16 eV^-1 for 7% Ga, 26 eV^-1 for 2% Ga)
    print("\n  Direct evaluation on Wartenbe Fig. 3(c) published Delta_D (vs exp Delta_chi ~ 18 x10^-6 emu/mol):")
    for sample, dD in [("7% Ga (Delta_D=16 eV^-1)", 16.0), ("2% Ga (Delta_D=26 eV^-1)", 26.0)]:
        dc_w = NA_MUB2_EV * mu2_w * dD * 1e6
        dc_g7 = NA_MUB2_EV * mu2_G7_IC * dD * 1e6
        dc_g8 = NA_MUB2_EV * mu2_G8_IC * dD * 1e6
        dc_j52 = NA_MUB2_EV * mu2_J52_IC * dD * 1e6
        print(f"    {sample:<26}: Wartenbe={dc_w:5.1f}, IC Gamma_7={dc_g7:5.1f} ({dc_g7/18.0:.1f}x exp), "
              f"IC Gamma_8={dc_g8:5.1f}, IC J=5/2={dc_j52:5.1f} x10^-6 emu/mol")
        assert dc_g7 > 65.0

    # 4.2 Strictly truncated S_max = R ln 4 (int D_el deps = 2) pseudogap reconstruction + exact Wick FDT INS
    eps = np.linspace(-0.060, 0.060, 2401)
    E_p, sig, sig0 = 0.0170, 0.0052, 0.0065
    g_peaks = np.exp(-0.5 * ((eps - E_p) / sig) ** 2) + np.exp(-0.5 * ((eps + E_p) / sig) ** 2)
    g_mid = np.exp(-0.5 * (eps / sig0) ** 2)
    M_mat = np.array([[2.0 * math.exp(-0.5 * (E_p / sig) ** 2), 1.0], [np.trapezoid(g_peaks, eps), np.trapezoid(g_mid, eps)]])
    A_g, A_0 = np.linalg.solve(M_mat, np.array([18.0, 2.0]))
    D_el = A_g * g_peaks + A_0 * g_mid
    assert np.all(D_el >= 0) and abs(np.trapezoid(D_el, eps) - 2.0) < 1e-12

    T_arr = np.linspace(1.0, 300.0, 300)
    Cel_T = np.zeros_like(T_arr); D_T = np.zeros_like(T_arr); S_T = np.zeros_like(T_arr)
    for i, T in enumerate(T_arr):
        x = eps / (KB_EV_K * T)
        ex = np.where(np.abs(x) < 300, 0.25 / (np.cosh(0.5 * np.clip(x, -300, 300)) ** 2), 0.0)
        Cel_T[i] = (R_GAS / T) * np.trapezoid(D_el * (x ** 2) * ex, eps) * 1e3
        D_T[i] = np.trapezoid(D_el * ex / (KB_EV_K * T), eps)
        f = 1.0 / (1.0 + np.exp(np.clip(x, -300, 300)))
        fc = np.clip(f, 1e-15, 1.0 - 1e-15)
        ent = np.where((f > 1e-15) & (f < 1.0 - 1e-15), -(fc * np.log(fc) + (1.0 - fc) * np.log(1.0 - fc)), 0.0)
        S_T[i] = R_GAS * np.trapezoid(D_el * ent, eps)
    ic, id_ = int(np.argmax(Cel_T)), int(np.argmax(D_T))
    dc_trunc_G7 = NA_MUB2_EV * mu2_G7_IC * (D_T[id_] - D_T[0]) * 1e6
    print(f"\n  Strictly R ln 4-truncated pseudogap (int D_el deps = 2.000, ZERO high-E tail):")
    print(f"    gamma={Cel_T[0]:.1f}, peak C_el/T={Cel_T[ic]:.1f} mJ/mol K^2 at {T_arr[ic]:.0f} K, S(300K)={S_T[-1]:.2f} J/mol K ({100*S_T[-1]/(R_GAS*math.log(4)):.1f}% R ln 4)")
    print(f"    D(0)={D_T[0]:.1f} -> D(T*={T_arr[id_]:.0f}K)={D_T[id_]:.1f} eV^-1 (Delta_D={D_T[id_]-D_T[0]:.1f}) -> IC Gamma_7 Delta_chi={dc_trunc_G7:.1f} x10^-6 ({dc_trunc_G7/18.0:.1f}x exp)")
    assert dc_trunc_G7 > 45.0

    # Exact Wick-normalized local INS dynamic susceptibility chi''_PG(omega)
    rho_s = 0.5 * D_el
    w_ins = np.linspace(0.0005, 0.120, 480)
    exact_ff_sum = 1.5 * mu2_G7_IC  # (1/2) * mu_eff(Gamma_7)^2
    for T_ins in (10.0, 293.0):
        kBT = KB_EV_K * T_ins
        chi_pp = np.zeros_like(w_ins)
        for iw, wv in enumerate(w_ins):
            Ds = np.interp(eps + wv, eps, rho_s, left=0.0, right=0.0)
            f1 = 1.0 / (1.0 + np.exp(np.clip(eps / kBT, -300, 300)))
            f2 = 1.0 / (1.0 + np.exp(np.clip((eps + wv) / kBT, -300, 300)))
            chi_pp[iw] = 2.0 * math.pi * NA_MUB2_EV * mu2_G7_IC * np.trapezoid(rho_s * Ds * (f1 - f2), eps)
        chi_loc0 = (2.0 / math.pi) * np.trapezoid(chi_pp / w_ins, w_ins)
        coth_f = 1.0 / np.tanh(w_ins / (2.0 * kBT))
        mu2_tot = (3.0 / (math.pi * NA_MUB2_EV)) * np.trapezoid(chi_pp * coth_f, w_ins)
        mu2_20 = (3.0 / (math.pi * NA_MUB2_EV)) * np.trapezoid(chi_pp[w_ins <= 0.020] * coth_f[w_ins <= 0.020], w_ins[w_ins <= 0.020])
        mu2_60 = (3.0 / (math.pi * NA_MUB2_EV)) * np.trapezoid(chi_pp[w_ins <= 0.060] * coth_f[w_ins <= 0.060], w_ins[w_ins <= 0.060])
        ipk = int(np.argmax(chi_pp))
        rel_err = abs(mu2_tot - exact_ff_sum) / exact_ff_sum
        assert rel_err < 0.025 and 0.030 < w_ins[ipk] < 0.038 and mu2_60 / mu2_tot > 0.99
        print(f"    [PASS] INS chi''_PG (T={T_ins:5.1f} K): peak={w_ins[ipk]*1e3:.1f} meV, chi_loc(0)={chi_loc0*1e4:.3f}e-4, "
              f"mu_fl^2={mu2_tot:.4f} (exact FF={exact_ff_sum:.4f}, err={100*rel_err:.2f}%), <=20meV:{100*mu2_20/mu2_tot:.1f}%, <=60meV:{100*mu2_60/mu2_tot:.1f}%")

    # Minimum required non-magnetic entropy fraction or AFM F0^a to match Delta_chi <= 18e-6
    f_nonmag_2ga = 1.0 - 18.0 / (NA_MUB2_EV * mu2_G7_IC * 26.0 * 1e6)
    f_nonmag_trunc = 1.0 - 18.0 / dc_trunc_G7
    F0a_2ga = (NA_MUB2_EV * mu2_G7_IC * 26.0 * 1e6) / 18.0 - 1.0
    print(f"    Required suppression for IC Gamma_7: non-magnetic fraction >= {100*f_nonmag_trunc:.0f}% (truncated) to {100*f_nonmag_2ga:.0f}% (2% Ga), or AFM F0^a >= {F0a_2ga:.1f}")
    assert f_nonmag_2ga > 0.80 and f_nonmag_trunc > 0.60

    # 4.3 Harrison (2019) Nat. Commun. 10, 3159 excited-state Curie-Schottky susceptibility check
    print("\n  Harrison (2019) excited-state thermal susceptibility check (E1*=23 meV, mu1*=1.4-1.7 uB):")
    Ts = np.linspace(10.0, 500.0, 491)
    for mu1, g1 in ((1.4, 2), (1.4, 4), (1.7, 2), (1.7, 4)):
        p1 = g1 * np.exp(-0.023 / (KB_EV_K * Ts)) / (1.0 + g1 * np.exp(-0.023 / (KB_EV_K * Ts)))
        chi_H = p1 * (NA_MUB2_EV * (mu1 ** 2) / (3.0 * KB_EV_K * Ts)) * 1e6
        ip = int(np.argmax(chi_H))
        print(f"    mu1*={mu1:.1f} uB, g1={g1}: peak Delta_chi={chi_H[ip]:6.1f} x10^-6 emu/mol at {Ts[ip]:.0f} K ({chi_H[ip]/18.0:.0f}x exp bump)")
        assert chi_H[ip] > 400.0


def main():
    t0 = time.time()
    ob = build_one_body()
    U = build_coulomb_tensors()
    pair_maps = build_pair_maps(U)
    sec = {n: SectorBlocks(n, ob, pair_maps, only_nonneg=True) for n in (4, 5, 6)}
    print(f"Initialized exact 14-orbital M_J>=0 multiplet blocks (5f^4, 5f^5, 5f^6) in {time.time() - t0:.2f}s")

    verify_section_0_benchmarks(ob, U, pair_maps, sec)
    atom = verify_section_1_theorem1(sec)
    cef_results = verify_section_2_theorem2(sec, ob, pair_maps, atom)
    verify_section_3_theorem3(atom, cef_results)
    verify_section_4_theorem4(atom, cef_results)

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL PC-000561 VERIFICATION CHECKS PASSED (elapsed: {elapsed:.2f}s)")
    print("=" * 84)


if __name__ == "__main__":
    main()
