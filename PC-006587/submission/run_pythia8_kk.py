#!/usr/bin/env python3
"""
Direct PYTHIA 8.319 simulation of B -> K anti-K (X) l nu in Belle II's kinematic regions.

Implements:
  1. Exact EvtGen EvtVub (De Fazio-Neubert, DFN) 3D differential generator
     (m_b^KN = 4.66 +- 0.04 GeV, a^KN = 1.3 +- 0.5, alpha_s = 0.22, M_X >= 2 m_pi).
  2. Exclusive B+ -> (pi0, rho0, omega, eta, eta') l+ nu and B0 -> (pi-, rho-) l+ nu
     with Belle II (arXiv:2512.08056) Table I branching fractions & BCL/BSZ/LCSR form factors.
  3. Both Belle II's 3D bin-by-bin hybrid model (arXiv:2512.08056 Eq. 3) AND
     Horak-Kowalewski-Martinov's 2D (P+, P-) Optimal Transport (EMD) hybrid (arXiv:2603.25785).
  4. Direct PYTHIA 8.319 (meMode = 42, matching belle2/basf2 DECAY_BELLE2.DEC)
     fragmentation of Xu0 -> u ubar (B+) and Xu+ -> u dbar (B0) at
     StringFlav:probStoUD = 0.21, 0.217 (Monash), 0.30 (Belle II nominal), 0.39.
  5. Kaon-species breakdown (K+K-, K+-KS, K+-KL, KSKS, KSKL, KLKL, strange-baryon+K)
     and toy Belle II M_X migration diagnostic (pion mass hypothesis + unreconstructed K_L0).

Saves structured JSON output to pythia8_kk_results.json.
Requires: numpy, scipy, pythia8mc (PYTHIA 8).
"""
import json
import os
import time
import multiprocessing as mp
import numpy as np
from scipy import special, optimize, sparse
import pythia8mc

T0 = time.time()

# Physical constants (PDG 2024)
M_BP = 5.27941
M_B0 = 5.27972
M_BAVG = 0.5 * (M_BP + M_B0)
M_PI0 = 0.1349768
M_PIP = 0.13957039
M_KP = 0.493677
M_K0 = 0.497611
M_ETA = 0.547862
M_ETAP = 0.95778
M_RHO = 0.77526
G_RHO = 0.1491
M_OMEGA = 0.78266

# Belle II arXiv:2512.08056 Table I branching fractions (units of 10^-4)
BF_INCL = {'B+': 19.2, 'B0': 17.6}
BF_EXCL = {
    'B+': [('pi0', 0.78), ('rho0', 1.58), ('omega', 1.19), ('eta', 0.35), ('etap', 0.24)],
    'B0': [('pi-', 1.50), ('rho-', 2.94)],
}

# Belle II arXiv:2512.08056 Eq. 3 3D hybrid binning
BINS_EL = np.array([0.0, 0.50, 1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 3.00])
BINS_Q2 = np.array([0.0, 2.50, 5.00, 7.50, 10.0, 12.5, 15.0, 20.0, 25.0])
BINS_MX = np.array([0.0, 1.40, 1.60, 1.80, 2.00, 2.50, 3.00, 3.50])

# Fine MX grid for high-statistics PYTHIA 8 fragmentation (46 points)
MX_GRID = np.array([
    0.985, 0.990, 0.995, 1.000, 1.010, 1.025, 1.050, 1.075, 1.100, 1.125,
    1.150, 1.175, 1.200, 1.225, 1.250, 1.275, 1.300, 1.325, 1.350, 1.375,
    1.400, 1.425, 1.450, 1.475, 1.500, 1.525, 1.550, 1.575, 1.600, 1.625,
    1.650, 1.675, 1.700, 1.750, 1.800, 1.900, 2.000, 2.150, 2.300, 2.500,
    2.750, 3.000, 3.300, 3.700, 4.200, 4.800,
])


# =============================================================================
# 1. EXACT EvtGen EvtVub (DFN) GENERATOR
# =============================================================================
class EvtVubdGamma:
    def __init__(self, alphas=0.22):
        self.alphas = alphas
        self.eps1 = 1e-10
        self.eps2 = 1e-5
        if alphas > 0:
            lne3 = 9.0 / 16.0 - 2.0 * np.pi**2 / 3.0 + 6.0 * np.pi / (4.0 * alphas)
            lne3 = -7.0 / 4.0 - np.sqrt(lne3) if lne3 > 0 else -7.0 / 4.0
            self.eps3 = np.exp(lne3)
        else:
            self.eps3 = 1.0

    def dGdxdzdp_vec(self, x, z, p2):
        xb = 1.0 - x
        p2min = np.maximum(0.0, z - 1.0)
        p2max = xb * (z - xb)
        valid = (x > 0) & (x < 1) & (z > xb) & (z < 1.0 + xb) & (p2 >= p2min) & (p2 <= p2max)
        dG = np.zeros_like(x)
        if not np.any(valid):
            return dG

        m_del = valid & (p2 > self.eps1) & (p2 < self.eps2) & (p2min <= 0.0) & (p2max >= 0.0)
        m_nod = valid & (p2 >= self.eps2)

        if np.any(m_del):
            xd, zd = x[m_del], z[m_del]
            xbd = 1.0 - xd
            mz = 1.0 - zd
            lz = np.where(np.abs(mz) < 1e-12, -1.0, np.log(zd) / mz)
            dl = 4.0 * special.spence(1.0 - mz) + 4.0 * np.pi**2 / 3.0
            lne3 = np.log(self.eps3)
            w1 = -(8.0 * np.log(zd)**2 - 10.0 * np.log(zd) + 2.0 * lz + dl + 5.0) \
                 + (8.0 * np.log(zd) - 7.0) * lne3 - 2.0 * lne3**2
            W1 = 1.0 + w1 * self.alphas / (3.0 * np.pi)
            w45 = np.where(np.abs(mz) < 1e-12, -2.0, 2.0 * np.log(zd) / mz)
            W45 = w45 * self.alphas / (3.0 * np.pi)
            delta_val = 1.0 / (self.eps2 - self.eps1)
            dG[m_del] = 12.0 * delta_val * ((1.0 + xbd - zd) * (zd - xbd) * W1 + xbd * (zd - xbd) * W45)

        if np.any(m_nod):
            xn, zn, pn = x[m_nod], z[m_nod], p2[m_nod]
            xbn = 1.0 - xn
            z2 = zn * zn
            t2 = np.maximum(1.0 - 4.0 * pn / z2, 1e-15)
            t4 = t2 * t2
            t = np.sqrt(t2)
            Lt = np.log((1.0 + t) / (1.0 - t)) / t
            fac = self.alphas / (3.0 * np.pi)

            w1 = (4.0 / pn * (Lt + np.log(pn / z2)) + 1.0 - (8.0 - zn) * (2.0 - zn) / (z2 * t2)
                  + ((2.0 - zn) / (2.0 * zn) + (8.0 - zn) * (2.0 - zn) / (2.0 * z2 * t2)) * Lt)
            w1 += np.where(pn > self.eps3, (8.0 * np.log(zn) - 7.0) / pn - 4.0 * np.log(pn) / pn, 0.0)
            W1 = w1 * fac

            w11 = (32.0 - 8.0 * zn + z2) / (4.0 * zn * t2)
            W2 = (-(zn * t2 / 8.0 + (4.0 - zn) / 4.0 + w11 / 2.0) * Lt + (8.0 - zn) / 4.0 + w11) * fac

            W3 = ((zn * t2 / 16.0 + 5.0 * (4.0 - zn) / 16.0
                   - (64.0 + 56.0 * zn - 7.0 * z2) / (16.0 * zn * t2)
                   + 3.0 * (12.0 - zn) / (16.0 * t4)) * Lt
                  - (8.0 - 3.0 * zn) / 8.0
                  + (32.0 + 22.0 * zn - 3.0 * z2) / (4.0 * zn * t2)
                  - 3.0 * (12.0 - zn) / (8.0 * t4)) * fac

            W4 = (-((8.0 - 3.0 * zn) / (4.0 * zn) - (22.0 - 3.0 * zn) / (2.0 * zn * t2)
                    + 3.0 * (12.0 - zn) / (4.0 * zn * t4)) * Lt
                  - 1.0 - (32.0 - 5.0 * zn) / (2.0 * zn * t2)
                  + 3.0 * (12.0 - zn) / (2.0 * zn * t4)) * fac

            W5 = ((1.0 / (4.0 * zn) - (2.0 - zn) / (2.0 * z2 * t2)
                   + 3.0 * (12.0 - zn) / (4.0 * z2 * t4)) * Lt
                  - (8.0 + zn) / (2.0 * z2 * t2)
                  - 3.0 * (12.0 - zn) / (2.0 * z2 * t4)) * fac

            dG[m_nod] = 12.0 * ((1.0 + xbn - zn) * (zn - xbn - pn) * W1
                                + (1.0 - zn + pn) * W2
                                + (xbn * (zn - xbn) - pn) * (W3 + W4 + W5))

        return np.maximum(dG, 0.0)


def generate_dfn_events(N_target, mb=4.66, a=1.30, alphas=0.22, mB=M_BAVG, mx_min=2 * M_PIP, seed=202606587):
    """Exact EvtGen EvtVub.cpp sampling: draw k_plus from Fermi motion, then sample (x, z, p2) at fixed k_plus."""
    rng = np.random.default_rng(seed)
    dg = EvtVubdGamma(alphas)
    dGMax = max(3.0, 0.21344 + 8.905 * alphas)

    xlow, xhigh = -mb, mB - mb
    kp_grid = np.linspace(xlow, xhigh, 20001)
    kp_mid = 0.5 * (kp_grid[:-1] + kp_grid[1:])
    xk = kp_mid / (mB - mb)
    fk = np.where((xk < 1.0) & (kp_mid > -mb), (1.0 - xk)**a * np.exp((1.0 + a) * xk), 0.0)
    cdf = np.cumsum(fk)
    cdf /= cdf[-1]

    kp_all = np.interp(rng.random(N_target), cdf, kp_mid)
    done = np.zeros(N_target, dtype=bool)
    El_out = np.zeros(N_target)
    q2_out = np.zeros(N_target)
    mx_out = np.zeros(N_target)
    while not np.all(done):
        rem = np.where(~done)[0]
        qp = mB - mb - kp_all[rem]
        x = rng.random(len(rem))
        z = rng.uniform(0.0, 2.0, len(rem))
        p2 = 10.0**(-10.0 * rng.random(len(rem)))
        El = x * (mB - qp) / 2.0
        Eh = z * (mB - qp) / 2.0 + qp
        sh = p2 * (mB - qp)**2 + 2.0 * qp * (Eh - qp) + qp**2
        q2 = mB**2 + sh - 2.0 * mB * Eh
        kin_ok = (El > 0.0) & (El < mB / 2.0) & (Eh > 0.0) & (Eh < mB) & (sh > mx_min**2) & (q2 > 0.0)
        idx = np.where(kin_ok)[0]
        if len(idx) == 0:
            continue
        dG = dg.dGdxdzdp_vec(x[idx], z[idx], p2[idx])
        y = (dG / dGMax) * p2[idx]
        acc = rng.random(len(idx)) < y
        ia = idx[acc]
        orig = rem[ia]
        El_out[orig] = El[ia]
        q2_out[orig] = q2[ia]
        mx_out[orig] = np.sqrt(sh[ia])
        done[orig] = True

    return El_out, q2_out, mx_out


# =============================================================================
# 2. EXCLUSIVE B -> (pi, rho, omega, eta, eta') l nu GENERATORS & HYBRID MODELS
# =============================================================================
def sample_B_to_P(N, mB, mP, ff_type, rng):
    q2_max = (mB - mP)**2
    def fp(q2):
        if ff_type == 'pi':
            tp = (mB + mP)**2; tm = (mB - mP)**2; t0 = tp * (1.0 - np.sqrt(1.0 - tm / tp))
            z = (np.sqrt(tp - q2) - np.sqrt(tp - t0)) / (np.sqrt(tp - q2) + np.sqrt(tp - t0))
            return (1.0 / (1.0 - q2 / 5.325**2)) * (0.418 - 0.399 * (z - z**3 / 3.0) - 0.578 * (z**2 - 2.0 * z**3 / 3.0))
        elif ff_type == 'eta':
            return 0.23 / (1.0 - 1.45 * q2 / mB**2 + 0.45 * (q2 / mB**2)**2)
        else:
            return 0.19 / (1.0 - 1.40 * q2 / mB**2 + 0.40 * (q2 / mB**2)**2)
    q2_t = np.linspace(0.0, q2_max * 0.999, 1000)
    lam_t = np.maximum((mB**2 - mP**2 - q2_t)**2 - 4 * mP**2 * q2_t, 0.0)
    w_max = np.max(lam_t**1.5 * fp(q2_t)**2) * 1.05
    q2_l, el_l = [], []
    n_acc = 0
    while n_acc < N:
        batch = max(50000, 3 * (N - n_acc))
        q2 = rng.uniform(0.0, q2_max, batch)
        cth = rng.uniform(-1.0, 1.0, batch)
        lam = np.maximum((mB**2 - mP**2 - q2)**2 - 4 * mP**2 * q2, 0.0)
        w = lam**1.5 * fp(q2)**2 * (1.0 - cth**2)
        acc = rng.random(batch) < (w / w_max)
        q2_a, cth_a = q2[acc], cth[acc]
        q0 = (mB**2 + q2_a - mP**2) / (2.0 * mB)
        pP = np.sqrt(np.maximum(q0**2 - q2_a, 0.0))
        q2_l.append(q2_a); el_l.append(0.5 * (q0 + pP * cth_a))
        n_acc += len(q2_a)
    return np.concatenate(el_l)[:N], np.concatenate(q2_l)[:N], np.full(N, mP)


def sample_B_to_V(N, mB, mV, widthV, rng):
    def hel_amps(q2, mv):
        lam = np.maximum((mB**2 - mv**2 - q2)**2 - 4 * mv**2 * q2, 0.0)
        sqL = np.sqrt(lam)
        V = 0.327 / (1.0 - q2 / 5.325**2)
        A1 = 0.262 / (1.0 - q2 / 5.724**2)
        A2 = 0.223 / (1.0 - q2 / 5.724**2)
        Hp = (mB + mv) * A1 - sqL / (mB + mv) * V
        Hm = (mB + mv) * A1 + sqL / (mB + mv) * V
        H0q2 = ((mB**2 - mv**2 - q2) * (mB + mv) * A1 - lam / (mB + mv) * A2)**2 / (4.0 * mv**2)
        return sqL, Hp, Hm, H0q2
    q2_t = np.linspace(1e-3, (mB - mV)**2 * 0.999, 1000)
    sqL, Hp, Hm, H0q2 = hel_amps(q2_t, mV)
    w_max = np.max(sqL * (4.0 * q2_t * (Hm**2 + Hp**2) + 2.0 * H0q2)) * 1.35
    q2_l, el_l, mx_l = [], [], []
    n_acc = 0
    while n_acc < N:
        batch = max(50000, 4 * (N - n_acc))
        if widthV > 0.01:
            m_min, m_max = 2 * M_PIP + 0.005, 1.375
            t_min = np.arctan((m_min**2 - mV**2) / (mV * widthV))
            t_max = np.arctan((m_max**2 - mV**2) / (mV * widthV))
            mv = np.sqrt(mV**2 + mV * widthV * np.tan(rng.uniform(t_min, t_max, batch)))
        else:
            mv = np.full(batch, mV)
        q2_hi = (mB - mv)**2
        q2 = rng.uniform(0.0, q2_hi)
        cth = rng.uniform(-1.0, 1.0, batch)
        sqL, Hp, Hm, H0q2 = hel_amps(q2, mv)
        w = sqL * ((1.0 + cth)**2 * q2 * Hm**2 + (1.0 - cth)**2 * q2 * Hp**2
                   + 2.0 * (1.0 - cth**2) * H0q2) * (q2_hi / (mB - mV)**2)
        acc = rng.random(batch) < (w / w_max)
        q2_a, cth_a, mv_a = q2[acc], cth[acc], mv[acc]
        q0 = (mB**2 + q2_a - mv_a**2) / (2.0 * mB)
        pV = np.sqrt(np.maximum(q0**2 - q2_a, 0.0))
        q2_l.append(q2_a); el_l.append(0.5 * (q0 + pV * cth_a)); mx_l.append(mv_a)
        n_acc += len(q2_a)
    return np.concatenate(el_l)[:N], np.concatenate(q2_l)[:N], np.concatenate(mx_l)[:N]


def compute_pplus_pminus(mB, q2, mx):
    EX = (mB**2 + mx**2 - q2) / (2.0 * mB)
    pX = np.sqrt(np.maximum(EX**2 - mx**2, 0.0))
    return EX - pX, EX + pX


def compute_ot_hybrid_weights(mB, q2_inc, mx_inc, w_inc, q2_exc, mx_exc, w_exc, bw=0.12):
    """
    Exact 2D (P+, P-) Earth Mover's Distance (W1) optimal transport hybrid weights
    (Horak-Kowalewski-Martinov arXiv:2603.25785 Sec. 5) solved via HiGHS LP.
    Source mu_i (inclusive DFN), target nu_j (exclusive resonances) + zero-cost sink node.
    """
    pp_inc, pm_inc = compute_pplus_pminus(mB, q2_inc, mx_inc)
    pp_exc, pm_exc = compute_pplus_pminus(mB, q2_exc, mx_exc)
    pp_edges = np.arange(0.0, 3.01 + bw, bw)
    pm_edges = np.arange(0.0, 5.31 + bw, bw)
    H_inc, _, _ = np.histogram2d(pp_inc, pm_inc, bins=[pp_edges, pm_edges], weights=w_inc)
    H_exc, _, _ = np.histogram2d(pp_exc, pm_exc, bins=[pp_edges, pm_edges], weights=w_exc)

    pp_c = 0.5 * (pp_edges[:-1] + pp_edges[1:])
    pm_c = 0.5 * (pm_edges[:-1] + pm_edges[1:])
    src_ij = np.argwhere(H_inc > 0)
    tgt_kl = np.argwhere(H_exc > 0)
    ns, nt = len(src_ij), len(tgt_kl)
    mu = H_inc[src_ij[:, 0], src_ij[:, 1]]
    nu = H_exc[tgt_kl[:, 0], tgt_kl[:, 1]]

    # Normalize to total inclusive = 1 for LP numerical stability
    S_tot = np.sum(mu)
    mu_n = mu / S_tot
    nu_n = nu / S_tot
    # Transport variables: T_{a, b} >= 0 for a in [0..ns-1], b in [0..nt-1]
    # Constraint 1 (source capacity): sum_b T_{a, b} <= mu_n[a]  (slack = residual staying in sink!)
    # Constraint 2 (target demand):   sum_a T_{a, b} == nu_n[b]
    src_xy = np.column_stack([pp_c[src_ij[:, 0]], pm_c[src_ij[:, 1]]])
    tgt_xy = np.column_stack([pp_c[tgt_kl[:, 0]], pm_c[tgt_kl[:, 1]]])
    C = np.sqrt(np.sum((src_xy[:, None, :] - tgt_xy[None, :, :])**2, axis=2)).ravel()

    n_var = ns * nt
    # Sparse A_ub (ns x n_var): row a has 1s at [a*nt .. (a+1)*nt - 1]
    row_ub = np.repeat(np.arange(ns), nt)
    col_ub = np.arange(n_var)
    A_ub = sparse.csr_matrix((np.ones(n_var), (row_ub, col_ub)), shape=(ns, n_var))
    # Sparse A_eq (nt x n_var): row b has 1s at [a*nt + b for a in range(ns)]
    row_eq = np.tile(np.arange(nt), ns)
    col_eq = np.arange(n_var)
    A_eq = sparse.csr_matrix((np.ones(n_var), (row_eq, col_eq)), shape=(nt, n_var))

    res = optimize.linprog(C, A_ub=A_ub, b_ub=mu_n, A_eq=A_eq, b_eq=nu_n, bounds=(0, None), method='highs')
    if not res.success:
        raise RuntimeError(f"OT LP failed: {res.message}")
    T = res.x.reshape(ns, nt)
    moved = np.sum(T, axis=1)
    resid_frac = np.clip((mu_n - moved) / mu_n, 0.0, 1.0)

    W_grid = np.ones_like(H_inc)
    W_grid[src_ij[:, 0], src_ij[:, 1]] = resid_frac
    ipp = np.clip(np.searchsorted(pp_edges, pp_inc, side='right') - 1, 0, len(pp_edges) - 2)
    ipm = np.clip(np.searchsorted(pm_edges, pm_inc, side='right') - 1, 0, len(pm_edges) - 2)
    return W_grid[ipp, ipm]


# =============================================================================
# 3. PARALLEL PYTHIA 8.319 STRING FRAGMENTATION WORKER
# =============================================================================
def _pythia_worker(args):
    gamma_s, btype, n_per_pt, seed_offset = args
    pid = 9900001 if btype == 'B+' else 9900002

    p = pythia8mc.Pythia('', False)
    p.readString('ProcessLevel:all = off')
    p.readString('Print:quiet = on')
    p.readString('Random:setSeed = on')
    p.readString(f'Random:seed = {int(gamma_s * 10000) + seed_offset}')
    p.readString('130:mayDecay = off')   # K_L0 stable
    p.readString('310:mayDecay = off')   # K_S0 stable
    p.readString('321:mayDecay = off')   # K+- stable
    p.readString('9900001:new = Xu0 void 1 0 0 1.5 0.0 0.0 0.0 0.0')
    p.readString('9900001:addChannel = 1 1.0 42 2 -2')
    p.readString('9900002:new = Xu+ Xu- 1 3 0 1.5 0.0 0.0 0.0 0.0')
    p.readString('9900002:addChannel = 1 1.0 42 2 -1')
    p.readString(f'StringFlav:probStoUD = {gamma_s}')
    p.init()

    ng = len(MX_GRID)
    out = {
        'p_anyK': np.zeros(ng),
        'p_KK': np.zeros(ng),
        'p_baryK': np.zeros(ng),
        'p_vetoK': np.zeros(ng),
        'p_KpKm': np.zeros(ng),
        'p_KpmKS': np.zeros(ng),
        'p_KpmKL': np.zeros(ng),
        'p_KSKS': np.zeros(ng),
        'p_KSKL': np.zeros(ng),
        'p_KLKL': np.zeros(ng),
        'p_multiK': np.zeros(ng),
        # Reconstructed MX downward migration toy check (pion-mass hyp for K+-, dropped KL0):
        # fraction of events with reco_MX < 1.7 GeV for (a) no-K events (sanity=0 for MX>1.7),
        # (b) unvetoed KLKL events, (c) K-containing events where K+- fail PID (all K+- given m_pi, KL dropped)
        'p_mig17_KLKL': np.zeros(ng),
        'p_mig17_unvetoK': np.zeros(ng),
        'mean_dMX_unvetoK': np.zeros(ng),
    }

    for idx, mx in enumerate(MX_GRID):
        n_ok = 0
        c_anyK = c_KK = c_baryK = c_vetoK = 0
        c_KpKm = c_KpmKS = c_KpmKL = c_KSKS = c_KSKL = c_KLKL = c_multiK = 0
        c_mig_KLKL = n_KLKL_den = 0
        c_mig_unv = n_unv_den = 0
        sum_dMX = 0.0

        for _ in range(n_per_pt):
            p.event.reset()
            p.event.append(pid, 1, 0, 0, 0.0, 0.0, 0.0, float(mx), float(mx))
            if not p.next():
                continue
            n_ok += 1
            n_Kpm = 0; n_KS = 0; n_KL = 0; n_sbary = 0
            # Track reconstructed 4-momentum under Belle II ROE rules (drop KL0; pion mass for K+-)
            E_rec = px_rec = py_rec = pz_rec = 0.0
            for pt in p.event:
                if not pt.isFinal():
                    continue
                aid = abs(pt.id())
                if aid == 321:
                    n_Kpm += 1
                    p3sq = pt.px()**2 + pt.py()**2 + pt.pz()**2
                    E_rec += np.sqrt(p3sq + M_PIP**2)
                    px_rec += pt.px(); py_rec += pt.py(); pz_rec += pt.pz()
                elif aid == 310:
                    n_KS += 1
                    E_rec += pt.e(); px_rec += pt.px(); py_rec += pt.py(); pz_rec += pt.pz()
                elif aid == 130:
                    n_KL += 1
                    # KL0 unreconstructed -> omitted from ROE
                else:
                    if aid in (3122, 3112, 3212, 3222, 3312, 3322, 3334):
                        n_sbary += 1
                    E_rec += pt.e(); px_rec += pt.px(); py_rec += pt.py(); pz_rec += pt.pz()

            n_Ktot = n_Kpm + n_KS + n_KL
            if n_Ktot > 0:
                c_anyK += 1
                if n_Kpm + n_KS > 0:
                    c_vetoK += 1
                if n_Ktot == 1 and n_sbary >= 1:
                    c_baryK += 1
                elif n_Ktot == 2:
                    c_KK += 1
                    if n_Kpm == 2: c_KpKm += 1
                    elif n_Kpm == 1 and n_KS == 1: c_KpmKS += 1
                    elif n_Kpm == 1 and n_KL == 1: c_KpmKL += 1
                    elif n_KS == 2: c_KSKS += 1
                    elif n_KS == 1 and n_KL == 1: c_KSKL += 1
                    elif n_KL == 2: c_KLKL += 1
                elif n_Ktot >= 3:
                    c_KK += 1
                    c_multiK += 1

                m2_rec = max(0.0, E_rec**2 - px_rec**2 - py_rec**2 - pz_rec**2)
                m_rec = np.sqrt(m2_rec)
                sum_dMX += (mx - m_rec)
                n_unv_den += 1
                if m_rec < 1.7:
                    c_mig_unv += 1
                if n_KL == 2 and n_Kpm == 0 and n_KS == 0:
                    n_KLKL_den += 1
                    if m_rec < 1.7:
                        c_mig_KLKL += 1

        if n_ok > 0:
            out['p_anyK'][idx] = c_anyK / n_ok
            out['p_KK'][idx] = c_KK / n_ok
            out['p_baryK'][idx] = c_baryK / n_ok
            out['p_vetoK'][idx] = c_vetoK / n_ok
            out['p_KpKm'][idx] = c_KpKm / n_ok
            out['p_KpmKS'][idx] = c_KpmKS / n_ok
            out['p_KpmKL'][idx] = c_KpmKL / n_ok
            out['p_KSKS'][idx] = c_KSKS / n_ok
            out['p_KSKL'][idx] = c_KSKL / n_ok
            out['p_KLKL'][idx] = c_KLKL / n_ok
            out['p_multiK'][idx] = c_multiK / n_ok
            out['p_mig17_KLKL'][idx] = c_mig_KLKL / n_KLKL_den if n_KLKL_den > 0 else 0.0
            out['p_mig17_unvetoK'][idx] = c_mig_unv / n_unv_den if n_unv_den > 0 else 0.0
            out['mean_dMX_unvetoK'][idx] = sum_dMX / n_unv_den if n_unv_den > 0 else 0.0

    return (gamma_s, btype, {k: v.tolist() for k, v in out.items()})


def main():
    print("=" * 80)
    print("DIRECT PYTHIA 8.319 + EXACT BELLE II DFN / HYBRID SIMULATION")
    print("=" * 80)

    # 1. Generate high-statistics nominal DFN sample (N = 1,000,000)
    N_DFN = 1000000
    print(f"Generating N = {N_DFN:,} EvtVub DFN events (m_b^KN = 4.66, a^KN = 1.30, alpha_s = 0.22)...")
    El_dfn, q2_dfn, mx_dfn = generate_dfn_events(N_DFN, mb=4.66, a=1.30, alphas=0.22, mB=M_BAVG, mx_min=2 * M_PIP, seed=202606587)
    dfn_moments = {
        'MX2': float(np.mean(mx_dfn**2)),
        'MX4': float(np.mean(mx_dfn**4)),
        'q2': float(np.mean(q2_dfn)),
        'El': float(np.mean(El_dfn)),
        'acc_fit1': float(np.mean(El_dfn > 1.0)),
        'acc_fit2': float(np.mean((El_dfn > 1.0) & (mx_dfn < 1.7))),
        'acc_fit3': float(np.mean((El_dfn > 1.0) & (mx_dfn < 1.7) & (q2_dfn > 8.0))),
    }
    print(f"  DFN Moments: <MX^2>={dfn_moments['MX2']:.3f} (ref 2.83), <MX^4>={dfn_moments['MX4']:.2f} (ref 12.15), "
          f"<q2>={dfn_moments['q2']:.3f} (ref 6.66), <El>={dfn_moments['El']:.3f} (ref 1.62)")
    print(f"  DFN Acceptances: Fit1={100*dfn_moments['acc_fit1']:.2f}% (ref 87%), "
          f"Fit2={100*dfn_moments['acc_fit2']:.2f}% (ref 57%), Fit3={100*dfn_moments['acc_fit3']:.2f}% (ref 31%)")

    # 2. Generate exclusive resonant samples and compute BOTH Bin-by-Bin AND OT hybrid weights
    rng = np.random.default_rng(202606588)
    excl_data = {}
    hyb_weights = {}
    ot_weights = {}
    hyb_moments = {}

    for btype, mB in [('B+', M_BP), ('B0', M_B0)]:
        bf_inc = BF_INCL[btype]
        els, q2s, mxs, wts = [], [], [], []
        for mode, bf in BF_EXCL[btype]:
            Nm = int(300000 * bf / bf_inc)
            if mode in ('pi0', 'pi-'):
                e, q, m = sample_B_to_P(Nm, mB, M_PI0 if mode == 'pi0' else M_PIP, 'pi', rng)
            elif mode == 'eta':
                e, q, m = sample_B_to_P(Nm, mB, M_ETA, 'eta', rng)
            elif mode == 'etap':
                e, q, m = sample_B_to_P(Nm, mB, M_ETAP, 'etap', rng)
            elif mode in ('rho0', 'rho-'):
                e, q, m = sample_B_to_V(Nm, mB, M_RHO, G_RHO, rng)
            elif mode == 'omega':
                e, q, m = sample_B_to_V(Nm, mB, M_OMEGA, 0.0085, rng)
            els.append(e); q2s.append(q); mxs.append(m)
            wts.append(np.full(Nm, bf / Nm))
        e_ex, q_ex, m_ex, w_ex = np.concatenate(els), np.concatenate(q2s), np.concatenate(mxs), np.concatenate(wts)
        excl_data[btype] = (e_ex, q_ex, m_ex, w_ex)

        w_dfn_unit = np.full(N_DFN, bf_inc / N_DFN)
        # 3D Belle II bin-by-bin hybrid (events outside bin edges get weight 1.0, matching Horak conventional.py)
        H_inc, _ = np.histogramdd(np.column_stack([El_dfn, q2_dfn, mx_dfn]), bins=[BINS_EL, BINS_Q2, BINS_MX], weights=w_dfn_unit)
        H_exc, _ = np.histogramdd(np.column_stack([e_ex, q_ex, m_ex]), bins=[BINS_EL, BINS_Q2, BINS_MX], weights=w_ex)
        with np.errstate(divide='ignore', invalid='ignore'):
            W_bin = np.where(H_inc > 0, np.clip((H_inc - H_exc) / H_inc, 0.0, 10.0), 0.0)
        ie = np.digitize(El_dfn, BINS_EL) - 1
        iq = np.digitize(q2_dfn, BINS_Q2) - 1
        im = np.digitize(mx_dfn, BINS_MX) - 1
        in_b = (ie >= 0) & (ie < len(BINS_EL) - 1) & (iq >= 0) & (iq < len(BINS_Q2) - 1) & (im >= 0) & (im < len(BINS_MX) - 1)
        w_b_arr = np.ones(N_DFN)
        w_b_arr[in_b] = W_bin[ie[in_b], iq[in_b], im[in_b]]
        hyb_weights[btype] = w_dfn_unit * w_b_arr

        # 2D (P+, P-) Optimal Transport (EMD) hybrid
        w_ot_arr = compute_ot_hybrid_weights(mB, q2_dfn, mx_dfn, w_dfn_unit, q_ex, m_ex, w_ex, bw=0.12)
        ot_weights[btype] = w_dfn_unit * w_ot_arr

        for hname, w_nr in [('BinByBin', hyb_weights[btype]), ('OT', ot_weights[btype])]:
            el_h = np.concatenate([El_dfn, e_ex]); q2_h = np.concatenate([q2_dfn, q_ex]); mx_h = np.concatenate([mx_dfn, m_ex])
            wt_h = np.concatenate([w_nr, w_ex])
            hyb_moments[f"{btype}_{hname}"] = {
                'sum_bf': float(np.sum(wt_h)),
                'MX2': float(np.average(mx_h**2, weights=wt_h)),
                'q2': float(np.average(q2_h, weights=wt_h)),
                'El': float(np.average(el_h, weights=wt_h)),
                'acc_fit1': float(np.sum(wt_h[el_h > 1.0]) / np.sum(wt_h)),
                'acc_fit2': float(np.sum(wt_h[(el_h > 1.0) & (mx_h < 1.7)]) / np.sum(wt_h)),
                'acc_fit3': float(np.sum(wt_h[(el_h > 1.0) & (mx_h < 1.7) & (q2_h > 8.0)]) / np.sum(wt_h)),
            }
            hm = hyb_moments[f"{btype}_{hname}"]
            print(f"  {btype} {hname:8s}: sumBF={hm['sum_bf']:.2f}, <MX^2>={hm['MX2']:.2f}, <q2>={hm['q2']:.2f}, <El>={hm['El']:.2f} | "
                  f"Acc: F1={100*hm['acc_fit1']:.1f}%, F2={100*hm['acc_fit2']:.1f}%, F3={100*hm['acc_fit3']:.1f}%")

    # 3. Run high-statistics PYTHIA 8 fragmentation (or reuse existing grid with --reuse-grid)
    import sys
    GAMMA_LIST = [0.21, 0.217, 0.30, 0.39]
    N_PER_PT = 20000
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pythia8_kk_results.json')
    if '--reuse-grid' in sys.argv and os.path.exists(out_path):
        print(f"\nReusing existing 7.36M-string PYTHIA 8.319 grid from {out_path}...")
        with open(out_path) as f:
            pythia_grid = json.load(f)['pythia_grid']
    else:
        jobs = []
        for i, gs in enumerate(GAMMA_LIST):
            for j, btype in enumerate(('B+', 'B0')):
                jobs.append((gs, btype, N_PER_PT, 100000 + 1000 * i + 100 * j))

        print(f"\nRunning PYTHIA 8.319 ({len(jobs)} workers, {N_PER_PT:,} strings/point x {len(MX_GRID)} MX points = {len(jobs)*N_PER_PT*len(MX_GRID):,} strings)...")
        with mp.Pool(processes=8) as pool:
            pythia_raw = pool.map(_pythia_worker, jobs)

        pythia_grid = {}
        for gs, btype, d in pythia_raw:
            pythia_grid.setdefault(f"{gs:.3f}", {})[btype] = d
        print(f"  PYTHIA 8 grid completed in {time.time() - T0:.1f} s.")

    # 4. Evaluate kaon fractions across all models, regions, charges, and gamma_s
    region_summary = {}
    species_summary = {}
    mx_bin_summary = {}
    migration_summary = {}

    for gs in GAMMA_LIST:
        gkey = f"{gs:.3f}"
        region_summary[gkey] = {}
        species_summary[gkey] = {}

        for model_name in ('RawDFN', 'BinByBin', 'OT'):
            # Compute B+, B0, and Isospin-averaged (using Belle II Table I B+/B0 weights: 19.2 vs 17.6, equal B+/B0 prod.)
            reg_out = {}
            for btype in ('B+', 'B0'):
                g = pythia_grid[gkey][btype]
                p_anyK = np.interp(mx_dfn, MX_GRID, g['p_anyK'], left=0.0, right=g['p_anyK'][-1])
                p_KK = np.interp(mx_dfn, MX_GRID, g['p_KK'], left=0.0, right=g['p_KK'][-1])
                p_baryK = np.interp(mx_dfn, MX_GRID, g['p_baryK'], left=0.0, right=g['p_baryK'][-1])
                p_vetoK = np.interp(mx_dfn, MX_GRID, g['p_vetoK'], left=0.0, right=g['p_vetoK'][-1])

                e_ex, q_ex, m_ex, w_ex = excl_data[btype]
                if model_name == 'RawDFN':
                    el_a, q2_a, mx_a = El_dfn, q2_dfn, mx_dfn
                    wt_a = np.full(N_DFN, BF_INCL[btype] / N_DFN)
                    pa, pk, pb, pv = p_anyK, p_KK, p_baryK, p_vetoK
                else:
                    w_nr = hyb_weights[btype] if model_name == 'BinByBin' else ot_weights[btype]
                    el_a = np.concatenate([El_dfn, e_ex]); q2_a = np.concatenate([q2_dfn, q_ex]); mx_a = np.concatenate([mx_dfn, m_ex])
                    wt_a = np.concatenate([w_nr, w_ex])
                    z_ex = np.zeros_like(w_ex)
                    pa = np.concatenate([p_anyK, z_ex]); pk = np.concatenate([p_KK, z_ex])
                    pb = np.concatenate([p_baryK, z_ex]); pv = np.concatenate([p_vetoK, z_ex])

                masks = {
                    'Full': np.ones(len(el_a), dtype=bool),
                    'Fit1': el_a > 1.0,
                    'Fit2': (el_a > 1.0) & (mx_a < 1.7),
                    'Fit3': (el_a > 1.0) & (mx_a < 1.7) & (q2_a > 8.0),
                    'Fit2_open': (el_a > 1.0) & (mx_a >= 1.0) & (mx_a < 1.7),
                    'MX_gt_1p7': (el_a > 1.0) & (mx_a >= 1.7),
                    's_1_2': (el_a > 1.0) & (mx_a >= 1.0) & (mx_a < np.sqrt(2.0)),
                    's_2_3': (el_a > 1.0) & (mx_a >= np.sqrt(2.0)) & (mx_a < np.sqrt(3.0)),
                    's_lt_3': (el_a > 1.0) & (mx_a < np.sqrt(3.0)),
                }
                reg_out[btype] = {}
                for rk, msk in masks.items():
                    w_sum = float(np.sum(wt_a[msk]))
                    reg_out[btype][rk] = {
                        'w_sum': w_sum,
                        'anyK': float(np.sum(wt_a[msk] * pa[msk]) / w_sum),
                        'KK': float(np.sum(wt_a[msk] * pk[msk]) / w_sum),
                        'baryK': float(np.sum(wt_a[msk] * pb[msk]) / w_sum),
                        'vetoK': float(np.sum(wt_a[msk] * pv[msk]) / w_sum),
                        'B_anyK_1e4': float(np.sum(wt_a[msk] * pa[msk])),
                    }
            # Isospin-averaged (50% B+, 50% B0 weighted by actual partial widths!)
            reg_out['Avg'] = {}
            for rk in reg_out['B+']:
                wp, w0 = reg_out['B+'][rk]['w_sum'], reg_out['B0'][rk]['w_sum']
                wtot = wp + w0
                reg_out['Avg'][rk] = {
                    'anyK': (wp * reg_out['B+'][rk]['anyK'] + w0 * reg_out['B0'][rk]['anyK']) / wtot,
                    'KK': (wp * reg_out['B+'][rk]['KK'] + w0 * reg_out['B0'][rk]['KK']) / wtot,
                    'baryK': (wp * reg_out['B+'][rk]['baryK'] + w0 * reg_out['B0'][rk]['baryK']) / wtot,
                    'vetoK': (wp * reg_out['B+'][rk]['vetoK'] + w0 * reg_out['B0'][rk]['vetoK']) / wtot,
                    'B_anyK_1e4': 0.5 * (reg_out['B+'][rk]['B_anyK_1e4'] + reg_out['B0'][rk]['B_anyK_1e4']),
                }
            region_summary[gkey][model_name] = reg_out

        # Kaon species breakdown in near-threshold [1.0, 1.4] GeV and [1.4, 1.7] GeV and Fit 1 (for Belle II nominal 0.30 & Monash)
        for btype in ('B+', 'B0'):
            g = pythia_grid[gkey][btype]
            species_summary[gkey][btype] = {}
            for wname, mlo, mhi in [('1.0_1.3', 1.0, 1.3), ('1.0_1.4', 1.0, 1.4), ('1.4_1.7', 1.4, 1.7), ('1.7_3.5', 1.7, 3.5)]:
                msk = (El_dfn > 1.0) & (mx_dfn >= mlo) & (mx_dfn < mhi)
                mx_sub = mx_dfn[msk]
                sp = {}
                for sk in ('p_anyK', 'p_KK', 'p_baryK', 'p_vetoK', 'p_KpKm', 'p_KpmKS', 'p_KpmKL', 'p_KSKS', 'p_KSKL', 'p_KLKL', 'p_multiK'):
                    sp[sk] = float(np.mean(np.interp(mx_sub, MX_GRID, g[sk], left=0.0, right=g[sk][-1])))
                species_summary[gkey][btype][wname] = sp

        # Convolve PYTHIA 8 nonresonant P_K(MX) directly on Belle 2107.13855 MX^2 bins & fine windows
        mx_bin_summary[gkey] = {}
        for wname, mlo, mhi in [
            ('M_0.99_1.20', 0.9874, 1.20), ('M_1.20_1.50', 1.20, 1.50), ('M_1.50_1.73', 1.50, np.sqrt(3.0)),
            ('s_1_2', 1.0, np.sqrt(2.0)), ('s_2_2.89', np.sqrt(2.0), 1.70), ('s_2_3', np.sqrt(2.0), np.sqrt(3.0)),
            ('s_3_4', np.sqrt(3.0), 2.0), ('s_4_14', 2.0, np.sqrt(14.0)),
        ]:
            # DFN-weighted average of PYTHIA P_K(MX) inside each window (for pure nonres uqbar strings)
            msk = (El_dfn > 1.0) & (mx_dfn >= mlo) & (mx_dfn < mhi)
            mx_sub = mx_dfn[msk]
            vals = {}
            for btype in ('B+', 'B0'):
                g = pythia_grid[gkey][btype]
                vals[btype] = float(np.mean(np.interp(mx_sub, MX_GRID, g['p_anyK'], left=0.0, right=g['p_anyK'][-1])))
            vals['Avg'] = 0.5 * (vals['B+'] + vals['B0'])
            mx_bin_summary[gkey][wname] = vals

        # Toy MX downward migration diagnostic for MX_gen > 1.7 GeV (gamma_s = 0.30)
        if abs(gs - 0.30) < 1e-4:
            for btype in ('B+', 'B0'):
                g = pythia_grid[gkey][btype]
                msk = (El_dfn > 1.0) & (mx_dfn >= 1.7) & (mx_dfn < 2.5)
                mx_s = mx_dfn[msk]
                migration_summary[btype] = {
                    'frac_mig17_if_unvetoK_1p7_2p5': float(np.mean(np.interp(mx_s, MX_GRID, g['p_mig17_unvetoK']))),
                    'frac_mig17_if_KLKL_1p7_2p5': float(np.mean(np.interp(mx_s, MX_GRID, g['p_mig17_KLKL']))),
                    'mean_dMX_unvetoK_1p7_2p5': float(np.mean(np.interp(mx_s, MX_GRID, g['mean_dMX_unvetoK']))),
                }

    # 5. DFN parameter sensitivity at gamma_s = 0.30 (Belle II m_b^KN = 4.66 +- 0.04, a^KN = 1.3 +- 0.5)
    dfn_sens = {}
    for sname, mb_v, a_v in [('mb_lo', 4.62, 1.30), ('mb_hi', 4.70, 1.30), ('a_lo', 4.66, 0.80), ('a_hi', 4.66, 1.80)]:
        el_s, q2_s, mx_s = generate_dfn_events(200000, mb=mb_v, a=a_v, alphas=0.22, mB=M_BAVG, mx_min=2 * M_PIP, seed=777)
        g_p = pythia_grid['0.300']['B+']['p_anyK']
        g_0 = pythia_grid['0.300']['B0']['p_anyK']
        p_avg = 0.5 * (np.interp(mx_s, MX_GRID, g_p, left=0.0, right=g_p[-1])
                       + np.interp(mx_s, MX_GRID, g_0, left=0.0, right=g_0[-1]))
        f1 = el_s > 1.0; f2 = f1 & (mx_s < 1.7); f3 = f2 & (q2_s > 8.0)
        dfn_sens[sname] = {
            'mb': mb_v, 'a': a_v,
            'RawDFN_Full': float(np.mean(p_avg)),
            'RawDFN_Fit1': float(np.mean(p_avg[f1])),
            'RawDFN_Fit2': float(np.mean(p_avg[f2])),
            'RawDFN_Fit3': float(np.mean(p_avg[f3])),
        }

    # Print comprehensive summary tables
    print("\n" + "=" * 80)
    print("SUMMARY: ISOSPIN-AVERAGED PYTHIA 8 K Kbar(X) FRACTIONS BY REGION & HYBRID MODEL")
    print("=" * 80)
    for model_name in ('RawDFN', 'BinByBin', 'OT'):
        print(f"\n--- Model: {model_name} ---")
        print(f"{'gamma_s':>8s} | {'Full PS':>8s} {'B(1e-4)':>8s} | {'Fit 1':>8s} {'(veto)':>8s} | {'Fit 2':>8s} {'(veto)':>8s} | {'Fit 3':>8s} {'(veto)':>8s} | {'MX>1.7':>8s}")
        for gs in GAMMA_LIST:
            r = region_summary[f"{gs:.3f}"][model_name]['Avg']
            print(f"{gs:8.3f} | {100*r['Full']['anyK']:7.2f}% {r['Full']['B_anyK_1e4']:8.3f} | "
                  f"{100*r['Fit1']['anyK']:7.2f}% {100*r['Fit1']['vetoK']:7.2f}% | "
                  f"{100*r['Fit2']['anyK']:7.2f}% {100*r['Fit2']['vetoK']:7.2f}% | "
                  f"{100*r['Fit3']['anyK']:7.2f}% {100*r['Fit3']['vetoK']:7.2f}% | "
                  f"{100*r['MX_gt_1p7']['anyK']:7.2f}%")

    print("\n--- Pure kaon-veto acceptance-only variation (eta_V = 100%, gamma_s = 0.30 +- 0.09) ---")
    for model_name in ('RawDFN', 'BinByBin', 'OT'):
        r21 = region_summary['0.210'][model_name]['Avg']
        r30 = region_summary['0.300'][model_name]['Avg']
        r39 = region_summary['0.390'][model_name]['Avg']
        vals = []
        for rk in ('Fit1', 'Fit2', 'Fit3'):
            # Relative change in survival probability (1 - f_vetoK)
            s_lo = 1.0 - r39[rk]['vetoK']
            s_nom = 1.0 - r30[rk]['vetoK']
            s_hi = 1.0 - r21[rk]['vetoK']
            rel = 0.5 * (s_hi - s_lo) / s_nom
            vals.append(f"{rk}={100*rel:.2f}%")
        print(f"  {model_name:10s} max pure-veto syst (eta_V=1.0): {', '.join(vals)}  (Belle II Table VII: Fit1=1.7%, Fit2=2.1%, Fit3=2.1%)")

    print("\n--- Differential PYTHIA 8 nonresonant u qbar kaon fractions vs MX window ---")
    print(f"{'Window':<14s} | {'gs=0.21':>8s} | {'gs=0.217':>8s} | {'gs=0.30':>8s} | {'gs=0.39':>8s}")
    for wn in ('M_0.99_1.20', 'M_1.20_1.50', 'M_1.50_1.73', 's_1_2', 's_2_2.89', 's_2_3', 's_3_4', 's_4_14'):
        print(f"{wn:<14s} | {100*mx_bin_summary['0.210'][wn]['Avg']:7.2f}% | "
              f"{100*mx_bin_summary['0.217'][wn]['Avg']:7.2f}% | "
              f"{100*mx_bin_summary['0.300'][wn]['Avg']:7.2f}% | "
              f"{100*mx_bin_summary['0.390'][wn]['Avg']:7.2f}%")

    print("\n--- Kaon species breakdown at gamma_s = 0.30 (B+ vs B0 near threshold [1.0, 1.3] GeV) ---")
    for btype in ('B+', 'B0'):
        sp = species_summary['0.300'][btype]['1.0_1.3']
        tot = sp['p_anyK']
        print(f"  {btype} [1.0,1.3] GeV (total={100*tot:.2f}%): K+K-={100*sp['p_KpKm']/tot:.1f}%, "
              f"K+-KS={100*sp['p_KpmKS']/tot:.1f}%, K+-KL={100*sp['p_KpmKL']/tot:.1f}%, "
              f"K0K0bar(KSKS+KSKL+KLKL)={100*(sp['p_KSKS']+sp['p_KSKL']+sp['p_KLKL'])/tot:.1f}%")

    print("\n--- Toy MX downward migration diagnostic (MX_gen in [1.7, 2.5] GeV, gamma_s = 0.30) ---")
    for btype, md in migration_summary.items():
        print(f"  {btype}: mean dMX(unveto K) = {md['mean_dMX_unvetoK_1p7_2p5']:.3f} GeV, "
              f"P(MX_reco<1.7 | unveto K) = {100*md['frac_mig17_if_unvetoK_1p7_2p5']:.1f}%, "
              f"P(MX_reco<1.7 | KLKL) = {100*md['frac_mig17_if_KLKL_1p7_2p5']:.1f}%")

    print("\n--- DFN parameter sensitivity at gamma_s = 0.30 (Raw DFN) ---")
    for k, v in dfn_sens.items():
        print(f"  {k:6s} (mb={v['mb']}, a={v['a']}): Full={100*v['RawDFN_Full']:.2f}%, "
              f"Fit1={100*v['RawDFN_Fit1']:.2f}%, Fit2={100*v['RawDFN_Fit2']:.2f}%, Fit3={100*v['RawDFN_Fit3']:.2f}%")

    out_json = {
        'pythia_version': '8.319.0',
        'n_dfn': N_DFN,
        'n_pythia_per_pt': N_PER_PT,
        'mx_grid': MX_GRID.tolist(),
        'dfn_moments': dfn_moments,
        'hyb_moments': hyb_moments,
        'pythia_grid': pythia_grid,
        'region_summary': region_summary,
        'species_summary': species_summary,
        'mx_bin_summary': mx_bin_summary,
        'migration_summary': migration_summary,
        'dfn_sensitivity': dfn_sens,
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pythia8_kk_results.json')
    with open(out_path, 'w') as f:
        json.dump(out_json, f, indent=2)
    print(f"\nSaved {out_path} ({os.path.getsize(out_path)/1024:.1f} KB). Total elapsed: {time.time() - T0:.1f} s")


if __name__ == '__main__':
    main()
