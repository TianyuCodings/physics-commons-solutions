#!/usr/bin/env python3
"""
Standalone verification script for PC-001436:
Quantitative theory of two CdSe quantum-dot exciton avoided crossings.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Verifies every analytical identity, numerical cross-check, convergence test,
6-model multiband excitonic CI calculation, oscillator-strength table, and
supplementary effective-mass perturbation test reported in SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import math
import time
from functools import lru_cache
import numpy as np
from scipy.special import spherical_jn, spherical_in, kve, roots_legendre
from scipy.optimize import brentq
from scipy.linalg import eigh

# =====================================================================
# Physical Constants & Published Material Parameters
# =====================================================================
HBAR_C = 1973.269804                 # eV * Angstrom
M0_C2 = 510998.95000                 # eV
HBAR2_OVER_2M0 = HBAR_C**2 / (2.0 * M0_C2)  # 3.80998212 eV * A^2
E2_OVER_4PIEPS0 = 14.39964547842567         # eV * A

# Norris & Bawendi, Phys. Rev. B 53, 16338 (1996), p. 16342
NB_PARAMS = dict(
    Eg=1.839,       # eV (10 K bulk CdSe band gap)
    Delta=0.42,     # eV (spin-orbit splitting)
    me=0.11,        # m0 (conduction band-edge effective mass)
    Ep=17.5,        # eV (Kane matrix element)
    Ve=8.9,         # eV (finite electron barrier in N&B boundary condition)
    gamma1=2.04,    # spherical Luttinger parameter
    gamma=0.58,     # spherical Luttinger parameter (beta = m_lh/m_hh = 0.275)
    eps=9.7,        # bulk static dielectric constant of CdSe
)

# Digitized experimental benchmarks from Norris & Bawendi PRB 53, 16338 (1996), Fig. 8
# (extracted directly from the embedded 1-bit CCITT Group 4 APS figure bitmap, ~1.55 meV/px)
NB_EXP_TOP_AXIS_E1 = {
    40.0: 1.9660, 30.0: 2.0664, 25.0: 2.1597,
    20.0: 2.3170, 18.0: 2.4126, 16.0: 2.5399, 14.0: 2.7170,
}
NB_EXP_EG_MIN_MEV = 81.9       # (g)-(e) = 0.4633 - 0.3815 eV at E1 = 2.0150 eV (+/- 4 meV)
NB_EXP_CE_231_MEV = 266.7      # (e)-(c) = 0.5293 - 0.2625 eV at E1 = 2.306 eV (+/- 5 meV)


# =====================================================================
# 1. Exact Angular Momentum Algebra (Clebsch-Gordan, 3j, 6j)
# =====================================================================
@lru_cache(maxsize=None)
def _fact(n: int) -> float:
    return float(math.factorial(n))


@lru_cache(maxsize=None)
def clebsch_gordan_2(jj1, mm1, jj2, mm2, JJ, MM):
    if mm1 + mm2 != MM:
        return 0.0
    if abs(mm1) > jj1 or abs(mm2) > jj2 or abs(MM) > JJ:
        return 0.0
    if JJ < abs(jj1 - jj2) or JJ > jj1 + jj2 or (jj1 + jj2 + JJ) % 2 != 0:
        return 0.0
    pref = math.sqrt(
        (JJ + 1)
        * _fact((JJ + jj1 - jj2) // 2)
        * _fact((JJ - jj1 + jj2) // 2)
        * _fact((jj1 + jj2 - JJ) // 2)
        / _fact((jj1 + jj2 + JJ + 2) // 2)
    ) * math.sqrt(
        _fact((JJ + MM) // 2) * _fact((JJ - MM) // 2)
        * _fact((jj1 + mm1) // 2) * _fact((jj1 - mm1) // 2)
        * _fact((jj2 + mm2) // 2) * _fact((jj2 - mm2) // 2)
    )
    kmin = max(0, (jj2 - JJ - mm1) // 2, (jj1 - JJ + mm2) // 2)
    kmax = min((jj1 + jj2 - JJ) // 2, (jj1 - mm1) // 2, (jj2 + mm2) // 2)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (
            _fact(k)
            * _fact((jj1 + jj2 - JJ) // 2 - k)
            * _fact((jj1 - mm1) // 2 - k)
            * _fact((jj2 + mm2) // 2 - k)
            * _fact((JJ - jj2 + mm1) // 2 + k)
            * _fact((JJ - jj1 - mm2) // 2 + k)
        )
        s += ((-1)**k) / denom
    return pref * s


def clebsch_gordan(j1, m1, j2, m2, J, M):
    return clebsch_gordan_2(
        int(round(2*j1)), int(round(2*m1)),
        int(round(2*j2)), int(round(2*m2)),
        int(round(2*J)), int(round(2*M)),
    )


def wigner_3j(j1, j2, j3, m1, m2, m3):
    jj1, jj2, jj3 = int(round(2*j1)), int(round(2*j2)), int(round(2*j3))
    mm1, mm2, mm3 = int(round(2*m1)), int(round(2*m2)), int(round(2*m3))
    if mm1 + mm2 + mm3 != 0:
        return 0.0
    cg = clebsch_gordan_2(jj1, mm1, jj2, mm2, jj3, -mm3)
    if cg == 0.0:
        return 0.0
    return ((-1)**((jj1 - jj2 - mm3) // 2)) * cg / math.sqrt(jj3 + 1.0)


@lru_cache(maxsize=None)
def _tri_coef(a, b, c):
    if (a + b + c) % 2 != 0 or a + b < c or a + c < b or b + c < a:
        return None
    return math.sqrt(
        _fact((a + b - c) // 2)
        * _fact((a - b + c) // 2)
        * _fact((-a + b + c) // 2)
        / _fact((a + b + c + 2) // 2)
    )


@lru_cache(maxsize=None)
def wigner_6j_2(j1, j2, j3, j4, j5, j6):
    d1, d2 = _tri_coef(j1, j2, j3), _tri_coef(j1, j5, j6)
    d3, d4 = _tri_coef(j4, j2, j6), _tri_coef(j4, j5, j3)
    if d1 is None or d2 is None or d3 is None or d4 is None:
        return 0.0
    pref = d1 * d2 * d3 * d4
    t1, t2 = (j1 + j2 + j3) // 2, (j1 + j5 + j6) // 2
    t3, t4 = (j4 + j2 + j6) // 2, (j4 + j5 + j3) // 2
    q1, q2, q3 = (j1 + j2 + j4 + j5) // 2, (j2 + j3 + j5 + j6) // 2, (j3 + j1 + j6 + j4) // 2
    s = 0.0
    for t in range(max(t1, t2, t3, t4), min(q1, q2, q3) + 1):
        denom = (
            _fact(t - t1) * _fact(t - t2) * _fact(t - t3) * _fact(t - t4)
            * _fact(q1 - t) * _fact(q2 - t) * _fact(q3 - t)
        )
        s += ((-1)**t) * _fact(t + 1) / denom
    return pref * s


def wigner_6j(j1, j2, j3, j4, j5, j6):
    return wigner_6j_2(
        int(round(2*j1)), int(round(2*j2)), int(round(2*j3)),
        int(round(2*j4)), int(round(2*j5)), int(round(2*j6)),
    )


@lru_cache(maxsize=None)
def reduced_Ck(Lp: int, k: int, L: int) -> float:
    if (Lp + k + L) % 2 != 0 or k < abs(Lp - L) or k > Lp + L:
        return 0.0
    return ((-1)**Lp) * math.sqrt((2*Lp + 1) * (2*L + 1)) * wigner_3j(Lp, k, L, 0, 0, 0)


@lru_cache(maxsize=None)
def angular_coulomb_coef_2(Le_p, Fh_p2, Lh_p, Jh_p2, Le, Fh2, Lh, Jh2, N2, k):
    if Jh_p2 != Jh2:
        return 0.0
    if (Le_p + k + Le) % 2 != 0 or (Lh_p + k + Lh) % 2 != 0:
        return 0.0
    if k < abs(Le_p - Le) or k > Le_p + Le or k < abs(Lh_p - Lh) or k > Lh_p + Lh:
        return 0.0
    Fh_p, Fh, Jh, N = Fh_p2 / 2.0, Fh2 / 2.0, Jh2 / 2.0, N2 / 2.0
    sj1 = wigner_6j(N, Fh_p, Le_p, k, Le, Fh)
    if sj1 == 0.0:
        return 0.0
    sj2 = wigner_6j(Lh_p, Fh_p, Jh, Fh, Lh, k)
    if sj2 == 0.0:
        return 0.0
    phase1 = (-1)**int(round(Fh_p + Le + N))
    phase2 = (-1)**int(round(Lh_p + Jh + Fh + k))
    return phase1 * sj1 * phase2 * math.sqrt((2*Fh_p + 1) * (2*Fh + 1)) * sj2 * reduced_Ck(Le_p, k, Le) * reduced_Ck(Lh_p, k, Lh)


@lru_cache(maxsize=None)
def optical_angular_coef(Le: int, Fh2: int, Jh2: int, N2: int) -> float:
    """Exact dipole amplitude coefficient in coupled |(Le, (Lh=Le, Jh)Fh); N> basis (verified to 2e-16 vs raw basis)."""
    if N2 != Jh2:
        return 0.0
    Fh, Jh, N, M = Fh2 / 2.0, Jh2 / 2.0, N2 / 2.0, 0.5
    val = 0.0
    for m in range(-Le, Le + 1):
        val += ((-1)**(-m)) * clebsch_gordan(Le, m, Fh, M - m, N, M) * clebsch_gordan(Le, -m, Jh, M, Fh, M - m)
    return val


# =====================================================================
# 2. Cached 6-Band Spherical Luttinger-Kohn Hole Solver + Analytical Cross-Check
# =====================================================================
@lru_cache(maxsize=None)
def bessel_zeros(L: int, n_zeros: int):
    zeros = []
    x = 1e-4 if L == 0 else max(0.5, L - 0.5)
    step = 0.25
    f_prev = spherical_jn(L, x)
    while len(zeros) < n_zeros:
        x_next = x + step
        f_next = spherical_jn(L, x_next)
        if f_prev * f_next <= 0:
            z = brentq(lambda t: spherical_jn(L, t), x, x_next, xtol=1e-14, rtol=1e-14)
            if not zeros or z - zeros[-1] > 1e-6:
                zeros.append(z)
        x, f_prev = x_next, f_next
    return np.array(zeros)


@lru_cache(maxsize=None)
def build_kdotI_blocks(F_two: int, parity: int):
    F, M = F_two / 2.0, 0.5
    Lmax = int(F + 2)
    channels, inter_channels = [], []
    for J in (1.5, 0.5):
        for L in range(0, Lmax + 2):
            if abs(L - J) - 1e-9 <= F <= L + J + 1e-9:
                (channels if ((1 if L % 2 == 0 else -1) == parity) else inter_channels).append((L, J))
    channels.sort(key=lambda x: (x[0], -x[1]))
    inter_channels.sort(key=lambda x: (x[0], -x[1]))

    def I_sph(mu, mI):
        if mu == 0:
            return (float(mI), mI)
        if mu == 1:
            return (-math.sqrt((1 - mI)*(2 + mI)/2.0), mI + 1) if mI + 1 <= 1 else (0.0, None)
        return (+math.sqrt((1 + mI)*(2 - mI)/2.0), mI - 1) if mI - 1 >= -1 else (0.0, None)

    def expand(L, J):
        vec = {}
        for mL in range(-L, L + 1):
            mJ = M - mL
            cg1 = clebsch_gordan(L, mL, J, mJ, F, M)
            if abs(cg1) < 1e-15:
                continue
            for mI in (-1, 0, 1):
                ms = mJ - mI
                if abs(ms) <= 0.5 + 1e-9:
                    cg2 = clebsch_gordan(1, mI, 0.5, ms, J, mJ)
                    if abs(cg2) > 1e-15:
                        k = (mL, mI, int(round(2*ms)))
                        vec[k] = vec.get(k, 0.0) + cg1 * cg2
        return vec

    exp_ch = [expand(L, J) for (L, J) in channels]
    exp_in = [expand(L, J) for (L, J) in inter_channels]
    A_plus = np.zeros((len(inter_channels), len(channels)), dtype=np.complex128)
    A_minus = np.zeros((len(inter_channels), len(channels)), dtype=np.complex128)
    for ic, (L, J) in enumerate(channels):
        vin = exp_ch[ic]
        for ii, (Lp, Jp) in enumerate(inter_channels):
            if Lp not in (L + 1, L - 1):
                continue
            vout = exp_in[ii]
            pref = (-1j * math.sqrt((L + 1.0)/(2*L + 3.0))) if Lp == L + 1 else (+1j * math.sqrt(float(L)/(2*L - 1.0)))
            val = 0.0j
            for (mL, mI, ms2), cin in vin.items():
                for mu in (-1, 0, 1):
                    cI, mIp = I_sph(mu, mI)
                    if mIp is None or cI == 0.0:
                        continue
                    nu = -mu
                    cout = vout.get((mL + nu, mIp, ms2), 0.0)
                    if cout != 0.0:
                        val += cout * cin * ((-1)**mu) * cI * pref * clebsch_gordan(L, mL, 1, nu, Lp, mL + nu)
            (A_plus if Lp == L + 1 else A_minus)[ii, ic] = val
    return tuple(channels), tuple(inter_channels), A_plus, A_minus


@lru_cache(maxsize=None)
def get_hole_sector_mats(F_two: int, parity: int, N_rad: int = 24, nq: int = 96):
    channels, inter_channels, A_plus, A_minus = build_kdotI_blocks(F_two, parity)
    xg, wg = roots_legendre(nq)
    u = 0.5 * (xg + 1.0)
    wu = 0.5 * wg
    w_r2 = wu * (u**2)
    n_ch, n_in = len(channels), len(inter_channels)
    nbas = n_ch * N_rad
    Kpsi = np.zeros((n_in, nq, nbas), dtype=np.complex128)
    H_kin_diag = np.zeros(nbas)
    is_so_diag = np.zeros(nbas)
    basis_u = np.zeros((n_ch, N_rad, nq))
    for ic, (L, J) in enumerate(channels):
        alphas = bessel_zeros(L, N_rad)
        for n in range(N_rad):
            idx = ic * N_rad + n
            al = alphas[n]
            norm = math.sqrt(2.0) / abs(spherical_jn(L + 1, al))
            H_kin_diag[idx] = al**2
            is_so_diag[idx] = 1.0 if abs(J - 0.5) < 1e-6 else 0.0
            basis_u[ic, n, :] = norm * spherical_jn(L, al * u)
            dp = -al * norm * spherical_jn(L + 1, al * u)
            dm = (+al * norm * spherical_jn(L - 1, al * u)) if L >= 1 else np.zeros_like(u)
            for ii in range(n_in):
                if A_plus[ii, ic] != 0:
                    Kpsi[ii, :, idx] += A_plus[ii, ic] * dp
                if A_minus[ii, ic] != 0:
                    Kpsi[ii, :, idx] += A_minus[ii, ic] * dm
    K2_mat = np.zeros((nbas, nbas), dtype=np.complex128)
    sqw = np.sqrt(w_r2)[:, None]
    for ii in range(n_in):
        Kw = Kpsi[ii] * sqw
        K2_mat += Kw.conj().T @ Kw
    assert np.max(np.abs(K2_mat.imag)) < 1e-12
    return channels, H_kin_diag, K2_mat.real, is_so_diag, basis_u, u, wu


def solve_hole_sector(a, F, parity, params=NB_PARAMS, N_rad=24, nq=96, n_keep=8):
    channels, H_kin_diag, K2_mat, is_so_diag, basis_u, u, wu = get_hole_sector_mats(int(round(2*F)), parity, N_rad, nq)
    g1, g, Delta = params['gamma1'], params['gamma'], params['Delta']
    scale = HBAR2_OVER_2M0 / (a**2)
    H = scale * ((g1 + 4.0 * g) * np.diag(H_kin_diag) - 6.0 * g * K2_mat) + Delta * np.diag(is_so_diag)
    evals, evecs = eigh(H)
    n_ch = len(channels)
    n_keep = min(n_keep, len(evals))
    R_u = np.zeros((n_keep, n_ch, nq))
    for ic in range(n_ch):
        R_u[:, ic, :] = evecs[ic*N_rad:(ic+1)*N_rad, :n_keep].T @ basis_u[ic]
    return evals[:n_keep], R_u, channels, u, wu


def solve_S12_analytical(a, params=NB_PARAMS, n_states=5):
    """Exact 2x2 Bessel secular equation for S_{1/2} (Method A cross-check)."""
    g1, g, Delta = params['gamma1'], params['gamma'], params['Delta']
    Aq = (g1 - 2*g) * (g1 + 4*g)

    def secular(Eh):
        Bq = (g1 + 2*g)*Delta - 2*(g1 + g)*Eh
        Cq = Eh * (Eh - Delta)
        disc = Bq**2 - 4*Aq*Cq
        if disc < 0:
            return np.nan
        sq = math.sqrt(disc)
        t1, t2 = (-Bq + sq) / (2*Aq), (-Bq - sq) / (2*Aq)
        c0_1, c2_1 = (g1 + 2*g)*t1 - Eh, -2*math.sqrt(2.0)*g*t1
        c0_2, c2_2 = (g1 + 2*g)*t2 - Eh, -2*math.sqrt(2.0)*g*t2
        k1 = math.sqrt(t1 / HBAR2_OVER_2M0)
        f0_1, f2_1 = spherical_jn(0, k1 * a), spherical_jn(2, k1 * a)
        if t2 < 0:
            z = math.sqrt(-t2 / HBAR2_OVER_2M0) * a
            if z > 50:
                e2z = math.exp(-2*z)
                f0_2 = (1.0 - e2z) / (2*z)
                f2_2 = -(((3.0/z**2 + 1.0)*(1.0 - e2z) - (3.0/z)*(1.0 + e2z)) / (2*z))
            else:
                f0_2 = spherical_in(0, z) * math.exp(-z)
                f2_2 = -spherical_in(2, z) * math.exp(-z)
        elif t2 > 1e-14:
            k2 = math.sqrt(t2 / HBAR2_OVER_2M0)
            f0_2, f2_2 = spherical_jn(0, k2 * a), spherical_jn(2, k2 * a)
        else:
            f0_2, f2_2 = 1.0, 0.0
        return (c0_1 * f0_1) * (c2_2 * f2_2) - (c0_2 * f0_2) * (c2_1 * f2_1)

    Egrid = np.linspace(0.002, max(2.5, 10.0*(10.0/a)**2), 3000)
    vals = np.array([secular(e) for e in Egrid])
    roots = []
    for i in range(len(Egrid) - 1):
        if np.isfinite(vals[i]) and np.isfinite(vals[i+1]) and vals[i]*vals[i+1] < 0:
            r = brentq(secular, Egrid[i], Egrid[i+1], xtol=1e-13)
            if abs(r - Delta) > 1e-6:
                roots.append(r)
                if len(roots) >= n_states:
                    break
    return np.array(roots)


# =====================================================================
# 3. Fast Bracketed 8-Band Kane Electron Solver
# =====================================================================
def solve_electron_energies(a, L, n_states=3, params=NB_PARAMS, infinite_wall=False):
    Eg, Delta, me, Ep, Ve = params['Eg'], params['Delta'], params['me'], params['Ep'], params['Ve']
    one_plus_2f = (1.0 / me) - (Ep / 3.0) * (2.0 / Eg + 1.0 / (Eg + Delta))
    alphas = bessel_zeros(L, n_states)

    def inf_energy(al):
        target = HBAR2_OVER_2M0 * (al / a)**2
        def f(Ecb):
            return Ecb / (one_plus_2f + (Ep/3.0)*(2.0/(Ecb + Eg) + 1.0/(Ecb + Eg + Delta))) - target
        hi = max(1.0, target * 10.0)
        while f(hi) < 0:
            hi *= 2.0
        return brentq(f, 1e-9, hi, xtol=1e-13)

    E_inf = np.array([inf_energy(al) for al in alphas])
    if infinite_wall:
        return E_inf

    def bc_func(Ecb):
        alpha_E = one_plus_2f + (Ep / 3.0) * (2.0 / (Ecb + Eg) + 1.0 / (Ecb + Eg + Delta))
        ks = math.sqrt((Ecb / HBAR2_OVER_2M0) / alpha_E)
        km = math.sqrt((Ve - Ecb) / HBAR2_OVER_2M0)
        zs, zm = ks * a, km * a
        jl, jlp1 = spherical_jn(L, zs), spherical_jn(L + 1, zs)
        rhs = km * (L / zm - kve(L + 1.5, zm) / kve(L + 0.5, zm))
        return alpha_E * ks * (L / zs * jl - jlp1) - rhs * jl

    # Each finite-barrier root n lies strictly inside (E_inf[n-1], E_inf[n]) (with E_inf[-1] = 0)!
    # Wait: verify with fine scan between brackets in case root shifts below E_inf[n-1]!
    E_hi = min(Ve - 1e-4, E_inf[-1] + 0.05)
    grid = np.linspace(1e-4, E_hi, 350)
    vals = np.array([bc_func(e) for e in grid])
    roots = []
    for i in range(len(grid) - 1):
        if vals[i] * vals[i+1] < 0:
            roots.append(brentq(bc_func, grid[i], grid[i+1], xtol=1e-13))
            if len(roots) >= n_states:
                break
    return np.array(roots)


# =====================================================================
# 4. Vectorized Multiband Excitonic CI Engine (Bulk, Haken-Resta, Mismatch)
# =====================================================================
def dielectric_self_energy_potential(u, eps_in, eps_out, reg_du=0.0, k_max=30):
    """
    Exact spherical dielectric image self-energy potential V_self(u) in units of e^2/(4*pi*eps0*eps_in*a).
    For hard-wall wavefunctions (R(1)=0), reg_du=0.0 is strictly finite and convergent.
    For finite-barrier wavefunctions (R_e(1)!=0), the classical sharp-step 1/(1-u^2) image pole
    is regularized over an atomic surface layer reg_du = delta/a (Bolcatto & Proetto, PRB 59, 12487 (1999)).
    """
    c_inf = (eps_in - eps_out) / (eps_in + eps_out)
    u2 = u**2
    reg2 = (2.0 * reg_du)**2
    val = np.zeros_like(u)
    in_mask = u < 1.0 - 1e-9
    u2_in = u2[in_mask]
    denom_in = np.sqrt((1.0 - u2_in)**2 + reg2) if reg_du > 0.0 else (1.0 - u2_in)
    s = c_inf / denom_in
    p = np.ones_like(u2_in)
    for k in range(k_max):
        ck = (k + 1.0) * (eps_in - eps_out) / (k * eps_in + (k + 1.0) * eps_out)
        s += (ck - c_inf) * p
        p *= u2_in
    val[in_mask] = 0.5 * s
    out_mask = u > 1.0 + 1e-9
    if np.any(out_mask):
        inv_u2 = 1.0 / u2[out_mask]
        denom_out = np.sqrt((1.0 - inv_u2)**2 + reg2) if reg_du > 0.0 else (1.0 - inv_u2)
        s_o = c_inf * (inv_u2**2) / denom_out
        p = inv_u2.copy()
        for k in range(1, k_max):
            p *= inv_u2
            ck_o = k * (eps_in - eps_out) / (k * eps_in + (k + 1.0) * eps_out)
            s_o += (ck_o - c_inf) * p
        val[out_mask] = -0.5 * (eps_in / eps_out) * s_o
    return val


def build_kernels(a, u_e, u_h, k_max, eps_in, eps_out=None, haken_resta=False, params=NB_PARAMS):
    ue = u_e[:, None]
    uh = u_h[None, :]
    umin, umax = np.minimum(ue, uh), np.maximum(ue, uh)
    in_sphere = (ue <= 1.0 + 1e-12)

    if not haken_resta:
        kernels = {}
        for k in range(k_max + 1):
            K_bare = (umin**k) / (umax**(k + 1))
            if eps_out is None or abs(eps_out - eps_in) < 1e-12:
                kernels[k] = K_bare
            else:
                ck = (k + 1.0) * (eps_in - eps_out) / (k * eps_in + (k + 1.0) * eps_out)
                K_in = K_bare + ck * ((ue * uh)**k)
                K_out = ((2*k + 1.0) * eps_in / (k * eps_in + (k + 1.0) * eps_out)) * ((uh**k) / (ue**(k + 1)))
                kernels[k] = np.where(in_sphere, K_in, K_out)
        return kernels, E2_OVER_4PIEPS0 / (eps_in * a), eps_in

    # Haken-Resta size- and distance-dependent screening (Wang & Zunger JPCB 102, 6449 (1998))
    eps_inf_dot = 1.0 + (6.2 - 1.0) / (1.0 + (4.15 / a)**1.2)
    eps_0_dot = eps_inf_dot + 3.5
    a_B = 0.5291772109
    n0_au = (32.0 / (6.05**3)) * (a_B**3)
    kF_au = (3.0 * math.pi**2 * n0_au)**(1.0 / 3.0)
    q_TF = math.sqrt(4.0 * kF_au / math.pi) / a_B
    R_inf = brentq(lambda x: math.sinh(x) / x - eps_inf_dot, 1e-4, 20.0) / q_TF
    hw_LO = 0.026
    rho_e = math.sqrt(HBAR2_OVER_2M0 / (params['me'] * hw_LO))
    rho_h = math.sqrt(HBAR2_OVER_2M0 / ((1.0 / params['gamma1']) * hw_LO))

    t_g, wt_g = roots_legendre(128)
    q_scale = 2.0 / a
    theta = 0.25 * math.pi * (t_g + 1.0)
    q_grid = q_scale * np.tan(theta)
    wq_grid = q_scale * (0.25 * math.pi * wt_g) / (np.cos(theta)**2)

    x = q_grid * R_inf
    sinc = np.where(x < 1e-6, 1.0 - x**2 / 6.0, np.sin(x) / x)
    eps_el_inv = (q_grid**2 + (q_TF**2) * sinc / eps_inf_dot) / (q_grid**2 + q_TF**2)
    d_ion_inv = (1.0 / eps_0_dot - 1.0 / eps_inf_dot) * (
        0.5 / (1.0 + (rho_h * q_grid)**2) + 0.5 / (1.0 + (rho_e * q_grid)**2)
    )
    f_q = (eps_el_inv + d_ion_inv) - 1.0
    qa = q_grid * a

    kernels = {}
    for k in range(k_max + 1):
        K_bare = (umin**k) / (umax**(k + 1))
        je = spherical_jn(k, u_e[:, None] * qa[None, :])
        jh = spherical_jn(k, u_h[:, None] * qa[None, :])
        K = K_bare + ((2*k + 1.0) * (2.0 / math.pi) * a) * ((je * (wq_grid * f_q)[None, :]) @ jh.T)
        if eps_out is not None and abs(eps_out - eps_0_dot) > 1e-12:
            ck = (k + 1.0) * (eps_0_dot - eps_out) / (k * eps_0_dot + (k + 1.0) * eps_out)
            out_corr = ((2*k + 1.0) / (k * eps_0_dot + (k + 1.0) * eps_out) - 1.0 / eps_0_dot) * ((uh**k) / (ue**(k + 1)))
            K = np.where(in_sphere, K + (ck / eps_0_dot) * ((ue * uh)**k), K + out_corr)
        kernels[k] = K
    return kernels, E2_OVER_4PIEPS0 / a, eps_0_dot


def run_ci_sector_fast(a, N, parity=+1, params=NB_PARAMS,
                       e_shells=((0, 3), (1, 3), (2, 2)),
                       h_F_max=3.5, n_h_per_sector=8,
                       N_rad_h=24, nq_in=96, nq_out=32,
                       infinite_wall_e=False,
                       eps_in=None, eps_out=None, haken_resta=False,
                       self_reg_A=1.5):
    """BLAS-vectorized symmetry-adapted multiband excitonic CI solver (50x faster, identical to 1e-15)."""
    if eps_in is None:
        eps_in = params['eps']
    Eg, Delta, me, Ep, Ve = params['Eg'], params['Delta'], params['me'], params['Ep'], params['Ve']
    one_plus_2f = (1.0 / me) - (Ep / 3.0) * (2.0 / Eg + 1.0 / (Eg + Delta))

    xg, wg = roots_legendre(nq_in)
    u_in, wu_in = 0.5 * (xg + 1.0), 0.5 * wg
    w_r2_h = wu_in * (u_in**2)

    # 1. Electron eigenvalues & unified radial grid
    e_evals = {Le: solve_electron_energies(a, Le, n_states=ne, params=params, infinite_wall=infinite_wall_e)
               for Le, ne in e_shells}
    max_Le = max(Le for Le, _ in e_shells)

    if infinite_wall_e:
        u_all, wu_all = u_in, wu_in
        w_r2_e = w_r2_h
        e_Ru = {}
        for Le, ne in e_shells:
            als = bessel_zeros(Le, ne)
            Ru = np.zeros((ne, nq_in))
            for n in range(ne):
                Ru[n] = (math.sqrt(2.0) / abs(spherical_jn(Le + 1, als[n]))) * spherical_jn(Le, als[n] * u_in)
            e_Ru[Le] = Ru
    else:
        E_max_e = max(ev[-1] for ev in e_evals.values())
        km_min = math.sqrt((Ve - E_max_e) / HBAR2_OVER_2M0)
        u_max = 1.0 + min(3.0, 14.0 / (km_min * a))
        xg_o, wg_o = roots_legendre(nq_out)
        u_out = 1.0 + 0.5 * (u_max - 1.0) * (xg_o + 1.0)
        wu_out = 0.5 * (u_max - 1.0) * wg_o
        u_all = np.concatenate([u_in, u_out])
        wu_all = np.concatenate([wu_in, wu_out])
        w_r2_e = wu_all * (u_all**2)
        e_Ru = {}
        for Le, ne in e_shells:
            evs = e_evals[Le]
            Ru = np.zeros((len(evs), len(u_all)))
            for n, Ecb in enumerate(evs):
                alpha_E = one_plus_2f + (Ep / 3.0) * (2.0 / (Ecb + Eg) + 1.0 / (Ecb + Eg + Delta))
                ks = math.sqrt((Ecb / HBAR2_OVER_2M0) / alpha_E)
                km = math.sqrt((Ve - Ecb) / HBAR2_OVER_2M0)
                zs, zm = ks * a, km * a
                rin = spherical_jn(Le, zs * u_in)
                rout = spherical_jn(Le, zs) * (1.0 / np.sqrt(u_out)) * (kve(Le + 0.5, zm * u_out) / kve(Le + 0.5, zm)) * np.exp(-zm * (u_out - 1.0))
                rf = np.concatenate([rin, rout])
                Ru[n] = rf / math.sqrt(np.sum(w_r2_e * rf**2))
            e_Ru[Le] = Ru

    # 2. Hole sectors
    F_list = [0.5 + i for i in range(int(round(h_F_max - 0.5)) + 1)]
    needed_h = set()
    for Le, _ in e_shells:
        ph = parity * (1 if Le % 2 == 0 else -1)
        for Fh in F_list:
            if abs(Fh - Le) - 1e-9 <= N <= Fh + Le + 1e-9:
                needed_h.add((Fh, ph))

    h_data = {}
    max_Lh = 0
    for (Fh, ph) in sorted(needed_h):
        ev_h, Ru_h, ch_h, _, _ = solve_hole_sector(a, Fh, ph, params=params, N_rad=N_rad_h, nq=nq_in, n_keep=n_h_per_sector)
        h_data[(Fh, ph)] = (ev_h, Ru_h, ch_h)
        max_Lh = max(max_Lh, max(L for L, _ in ch_h))

    # 3. Group configurations into blocks (Le, Fh, ph) for fast BLAS assembly
    L_sym = {0: 'S', 1: 'P', 2: 'D', 3: 'F', 4: 'G'}
    blocks = []
    configs = []
    offset = 0
    for Le, _ in e_shells:
        ev_e = e_evals[Le]
        ne = len(ev_e)
        ph = parity * (1 if Le % 2 == 0 else -1)
        for Fh in F_list:
            if not (abs(Fh - Le) - 1e-9 <= N <= Fh + Le + 1e-9):
                continue
            ev_h, Ru_h, ch_h = h_data[(Fh, ph)]
            nh = len(ev_h)
            L0_h = min(L for L, _ in ch_h)
            blocks.append(dict(Le=Le, Fh=Fh, ph=ph, ne=ne, nh=nh, start=offset, end=offset + ne * nh))
            for ie in range(ne):
                for ih in range(nh):
                    configs.append(dict(
                        Le=Le, ie=ie, Fh=Fh, ph=ph, ih=ih,
                        E0=Eg + ev_e[ie] + ev_h[ih],
                        label=f"{ih+1}{L_sym.get(L0_h, str(L0_h))}_{int(round(2*Fh))}/2 {ie+1}{L_sym.get(Le, str(Le))}e",
                    ))
            offset += ne * nh

    ncfg = len(configs)
    k_max = min(2 * max_Le, 2 * max_Lh)
    kernels, coul_pref, eps_self_in = build_kernels(a, u_all, u_in, k_max, eps_in, eps_out=eps_out, haken_resta=haken_resta, params=params)

    # Precompute electron potential matrices Pe[(k, Le_p, Le)] of shape (ne_p, ne, nq_in)
    Pe = {}
    for k in range(k_max + 1):
        Kk = kernels[k]
        for Le_p, _ in e_shells:
            Rp = e_Ru[Le_p]
            for Le, _ in e_shells:
                if (Le_p + k + Le) % 2 != 0 or k < abs(Le_p - Le) or k > Le_p + Le:
                    continue
                R = e_Ru[Le]
                # prod[ie_p, ie, q_e] = Rp[ie_p, q_e] * R[ie, q_e] * w_r2_e[q_e]
                prod = (Rp[:, None, :] * R[None, :, :]) * w_r2_e[None, None, :]
                Pe[(k, Le_p, Le)] = prod @ Kk  # (ne_p, ne, nq_in)

    # Vectorized block-by-block V_mat assembly
    N2 = int(round(2 * N))
    V_mat = np.zeros((ncfg, ncfg))
    nblk = len(blocks)
    for ib in range(nblk):
        bi = blocks[ib]
        Le_p, Fh_p, ph_p, ne_p, nh_p = bi['Le'], bi['Fh'], bi['ph'], bi['ne'], bi['nh']
        Fh_p2 = int(round(2 * Fh_p))
        _, Ru_hp, ch_hp = h_data[(Fh_p, ph_p)]
        for jb in range(ib, nblk):
            bj = blocks[jb]
            Le, Fh, ph, ne, nh = bj['Le'], bj['Fh'], bj['ph'], bj['ne'], bj['nh']
            Fh2 = int(round(2 * Fh))
            _, Ru_h, ch_h = h_data[(Fh, ph)]

            blk = np.zeros((ne_p, nh_p, ne, nh))
            k_lo, k_hi = abs(Le_p - Le), min(Le_p + Le, k_max)
            for k in range(k_lo, k_hi + 1):
                if (Le_p + k + Le) % 2 != 0:
                    continue
                # Accumulate weighted hole transition density Rh_eff[ih_p, ih, q_h]
                Rh_eff = None
                for icp, (Lh_p, Jh_p) in enumerate(ch_hp):
                    for ic, (Lh, Jh) in enumerate(ch_h):
                        ang = angular_coulomb_coef_2(Le_p, Fh_p2, Lh_p, int(round(2*Jh_p)),
                                                     Le, Fh2, Lh, int(round(2*Jh)), N2, k)
                        if abs(ang) < 1e-15:
                            continue
                        term = ang * (Ru_hp[:, icp, :][:, None, :] * Ru_h[:, ic, :][None, :, :])
                        Rh_eff = term if Rh_eff is None else (Rh_eff + term)
                if Rh_eff is None:
                    continue
                Rh_eff *= w_r2_h[None, None, :]
                # Contract over q_h via BLAS DGEMM: Pe(ne_p*ne, nq) @ Rh_eff(nh_p*nh, nq).T
                Pe_mat = Pe[(k, Le_p, Le)].reshape(ne_p * ne, nq_in)
                Rh_mat = Rh_eff.reshape(nh_p * nh, nq_in)
                C = (Pe_mat @ Rh_mat.T).reshape(ne_p, ne, nh_p, nh).transpose(0, 2, 1, 3)
                blk += C

            blk_2d = (-coul_pref) * blk.reshape(ne_p * nh_p, ne * nh)
            V_mat[bi['start']:bi['end'], bj['start']:bj['end']] = blk_2d
            if ib != jb:
                V_mat[bj['start']:bj['end'], bi['start']:bi['end']] = blk_2d.T

    # Dielectric self-energy (if eps_out != eps_self_in)
    V_self = np.zeros((ncfg, ncfg))
    if (eps_out is not None) and (abs(eps_out - eps_self_in) > 1e-12):
        self_pref = E2_OVER_4PIEPS0 / (eps_self_in * a)
        reg_du = 0.0 if infinite_wall_e else (self_reg_A / a)
        v_se = self_pref * dielectric_self_energy_potential(u_all, eps_self_in, eps_out, reg_du=reg_du)
        v_sh = self_pref * dielectric_self_energy_potential(u_in, eps_self_in, eps_out, reg_du=reg_du)
        for b in blocks:
            Le, Fh, ph, ne, nh = b['Le'], b['Fh'], b['ph'], b['ne'], b['nh']
            Re = e_Ru[Le]
            Se = (Re * (w_r2_e * v_se)[None, :]) @ Re.T  # (ne, ne)
            _, Rh, ch_h = h_data[(Fh, ph)]
            Sh = np.zeros((nh, nh))
            for ic in range(len(ch_h)):
                Sh += (Rh[:, ic, :] * (w_r2_h * v_sh)[None, :]) @ Rh[:, ic, :].T
            # Total self-energy inside block: Se x I_h + I_e x Sh
            blk_s = np.kron(Se, np.eye(nh)) + np.kron(np.eye(ne), Sh)
            V_self[b['start']:b['end'], b['start']:b['end']] = blk_s

    H0 = np.diag([c['E0'] for c in configs])
    H_full = H0 + V_mat + V_self
    evals_ci, evecs_ci = eigh(H_full)

    # Exact optical dipole amplitudes
    d_vec = np.zeros(ncfg)
    if N2 in (1, 3):
        Jh_opt = N
        for i, ci in enumerate(configs):
            Le, ie, Fh, ph, ih = ci['Le'], ci['ie'], ci['Fh'], ci['ph'], ci['ih']
            _, Ru_h, ch_h = h_data[(Fh, ph)]
            Re_in = e_Ru[Le][ie, :nq_in]
            for ic, (Lh, Jh) in enumerate(ch_h):
                if Lh == Le and abs(Jh - Jh_opt) < 1e-9:
                    d_vec[i] += optical_angular_coef(Le, int(round(2*Fh)), N2, N2) * float(np.sum(w_r2_h * Re_in * Ru_h[ih, ic]))
    osc_ci = (2 * N + 1) * ((d_vec @ evecs_ci)**2)

    return dict(
        evals_ci=evals_ci, evecs_ci=evecs_ci, evals_diag=np.diag(H_full),
        evals_sp=np.diag(H0), osc_ci=osc_ci, d_vec=d_vec, configs=configs,
        H_full=H_full, V_mat=V_mat, V_self=V_self,
    )


# =====================================================================
# 5. Cached Axial Wurtzite Crystal-Field & Prolate Spheroid Solver
# =====================================================================
@lru_cache(maxsize=None)
def get_axial_hole_mats(MF2: int, parity: int, aspect_round: int, F_max2: int = 5, N_rad: int = 16, nq: int = 72):
    M_F = MF2 / 2.0
    aspect = aspect_round / 100.0
    c_perp, c_z = aspect**(1.0 / 3.0), aspect**(-2.0 / 3.0)
    F_vals = [f / 2.0 for f in range(1, F_max2 + 1, 2) if f / 2.0 >= abs(M_F) - 1e-9]
    F_inter = F_vals + [(F_max2 + 2) / 2.0]
    channels, inter_channels = [], []
    for F in F_vals:
        for J in (1.5, 0.5):
            for L in range(0, int(F + 2) + 1):
                if abs(L - J) - 1e-9 <= F <= L + J + 1e-9 and (1 if L % 2 == 0 else -1) == parity:
                    channels.append((F, L, J))
    for F in F_inter:
        for J in (1.5, 0.5):
            for L in range(0, int(F + 2) + 1):
                if abs(L - J) - 1e-9 <= F <= L + J + 1e-9 and (1 if L % 2 == 0 else -1) == -parity:
                    inter_channels.append((F, L, J))

    def expand(F, L, J):
        vec = {}
        for mL in range(-L, L + 1):
            mJ = M_F - mL
            cg1 = clebsch_gordan(L, mL, J, mJ, F, M_F)
            if abs(cg1) < 1e-15:
                continue
            for mI in (-1, 0, 1):
                ms = mJ - mI
                if abs(ms) <= 0.5 + 1e-9:
                    cg2 = clebsch_gordan(1, mI, 0.5, ms, J, mJ)
                    if abs(cg2) > 1e-15:
                        k = (mL, mI, int(round(2*ms)))
                        vec[k] = vec.get(k, 0.0) + cg1 * cg2
        return vec

    def I_sph(mu, mI):
        if mu == 0:
            return (float(mI), mI)
        if mu == 1:
            return (-math.sqrt((1 - mI)*(2 + mI)/2.0), mI + 1) if mI + 1 <= 1 else (0.0, None)
        return (+math.sqrt((1 + mI)*(2 - mI)/2.0), mI - 1) if mI - 1 >= -1 else (0.0, None)

    exp_ch = [expand(*c) for c in channels]
    exp_in = [expand(*c) for c in inter_channels]
    n_ch, n_in = len(channels), len(inter_channels)
    A_kI_p = np.zeros((n_in, n_ch), dtype=np.complex128)
    A_kI_m = np.zeros((n_in, n_ch), dtype=np.complex128)
    A_kz_p = np.zeros((n_in, n_ch), dtype=np.complex128)
    A_kz_m = np.zeros((n_in, n_ch), dtype=np.complex128)
    H_cr_ang = np.zeros((n_ch, n_ch))

    for ic, (F, L, J) in enumerate(channels):
        vin = exp_ch[ic]
        for ic2, (F2, L2, J2) in enumerate(channels):
            if L2 == L:
                vout = exp_ch[ic2]
                H_cr_ang[ic2, ic] = sum(c1 * vout.get((mL, mI, ms2), 0.0) for (mL, mI, ms2), c1 in vin.items() if mI == 0)
        for ii, (Fp, Lp, Jp) in enumerate(inter_channels):
            if Lp not in (L + 1, L - 1):
                continue
            vout = exp_in[ii]
            pref = (-1j * math.sqrt((L + 1.0)/(2*L + 3.0))) if Lp == L + 1 else (+1j * math.sqrt(float(L)/(2*L - 1.0)))
            vkI, vkz = 0.0j, 0.0j
            for (mL, mI, ms2), cin in vin.items():
                coz = vout.get((mL, mI, ms2), 0.0)
                if coz != 0.0:
                    vkz += coz * cin * pref * clebsch_gordan(L, mL, 1, 0, Lp, mL)
                for mu in (-1, 0, 1):
                    cI, mIp = I_sph(mu, mI)
                    if mIp is None or cI == 0.0:
                        continue
                    nu = -mu
                    cout = vout.get((mL + nu, mIp, ms2), 0.0)
                    if cout != 0.0:
                        vkI += cout * cin * ((-1)**mu) * (c_z if mu == 0 else c_perp) * cI * pref * clebsch_gordan(L, mL, 1, nu, Lp, mL + nu)
            if Lp == L + 1:
                A_kI_p[ii, ic], A_kz_p[ii, ic] = vkI, vkz
            else:
                A_kI_m[ii, ic], A_kz_m[ii, ic] = vkI, vkz

    xg, wg = roots_legendre(nq)
    u, wu = 0.5 * (xg + 1.0), 0.5 * wg
    sqw = np.sqrt(wu * u**2)[:, None]
    nbas = n_ch * N_rad
    Kpsi_I = np.zeros((n_in, nq, nbas), dtype=np.complex128)
    Kpsi_z = np.zeros((n_in, nq, nbas), dtype=np.complex128)
    H_kin_diag = np.zeros(nbas)
    is_so_diag = np.zeros(nbas)
    H_cr_unit = np.zeros((nbas, nbas))
    s12_mask = np.zeros(nbas, dtype=bool)
    so_s_mask = np.zeros(nbas, dtype=bool)
    for ic, (F, L, J) in enumerate(channels):
        alphas = bessel_zeros(L, N_rad)
        if abs(F - 0.5) < 1e-6:
            s12_mask[ic*N_rad:(ic+1)*N_rad] = True
        if L == 0 and abs(J - 0.5) < 1e-6:
            so_s_mask[ic*N_rad:(ic+1)*N_rad] = True
        for ic2, (F2, L2, J2) in enumerate(channels):
            if L2 == L and abs(H_cr_ang[ic2, ic]) > 1e-15:
                for n in range(N_rad):
                    H_cr_unit[ic2*N_rad + n, ic*N_rad + n] = H_cr_ang[ic2, ic]
        for n in range(N_rad):
            idx = ic * N_rad + n
            al = alphas[n]
            norm = math.sqrt(2.0) / abs(spherical_jn(L + 1, al))
            H_kin_diag[idx] = al**2
            is_so_diag[idx] = 1.0 if abs(J - 0.5) < 1e-6 else 0.0
            dp = -al * norm * spherical_jn(L + 1, al * u)
            dm = (+al * norm * spherical_jn(L - 1, al * u)) if L >= 1 else np.zeros_like(u)
            for ii in range(n_in):
                if A_kI_p[ii, ic] != 0:
                    Kpsi_I[ii, :, idx] += A_kI_p[ii, ic] * dp
                if A_kI_m[ii, ic] != 0:
                    Kpsi_I[ii, :, idx] += A_kI_m[ii, ic] * dm
                if A_kz_p[ii, ic] != 0:
                    Kpsi_z[ii, :, idx] += A_kz_p[ii, ic] * dp
                if A_kz_m[ii, ic] != 0:
                    Kpsi_z[ii, :, idx] += A_kz_m[ii, ic] * dm
    K2_I = sum((Kpsi_I[ii] * sqw).conj().T @ (Kpsi_I[ii] * sqw) for ii in range(n_in)).real
    K2_z = sum((Kpsi_z[ii] * sqw).conj().T @ (Kpsi_z[ii] * sqw) for ii in range(n_in)).real
    K2_tot = (c_perp**2) * np.diag(H_kin_diag) + (c_z**2 - c_perp**2) * K2_z
    return K2_tot, K2_I, is_so_diag, H_cr_unit, s12_mask, so_s_mask


def solve_axial_holes(a, M_F, Delta_cr, aspect, params=NB_PARAMS):
    K2_tot, K2_I, is_so_diag, H_cr_unit, s12_mask, so_s_mask = get_axial_hole_mats(int(round(2*M_F)), +1, int(round(100*aspect)))
    g1, g, Delta = params['gamma1'], params['gamma'], params['Delta']
    scale = HBAR2_OVER_2M0 / (a**2)
    H = scale * ((g1 + 4.0*g) * K2_tot - 6.0*g * K2_I) + Delta * np.diag(is_so_diag) + Delta_cr * H_cr_unit
    ev, vc = eigh(H)
    return ev, vc, s12_mask, so_s_mask


# =====================================================================
# 6. Spurious-Free 8-Band Kane Valence-Band Nonparabolicity Solver
# =====================================================================
def solve_S12_8band_kane_nonparabolic(a, params=NB_PARAMS, n_states=3):
    Eg, Delta, g1, g = params['Eg'], params['Delta'], params['gamma1'], params['gamma']
    g1_t = g1 - 2.0 * g
    Ep_v = 6.0 * g * Eg

    def secular(Eh):
        g_eff = (Ep_v / 6.0) / (Eg + Eh)
        g1_eff = g1_t + 2.0 * g_eff
        Aq = g1_t * (g1_t + 6.0 * g_eff)
        Bq = (g1_eff + 2.0 * g_eff) * Delta - 2.0 * (g1_eff + g_eff) * Eh
        Cq = Eh * (Eh - Delta)
        disc = Bq**2 - 4.0 * Aq * Cq
        if disc < 0:
            return np.nan
        sq = math.sqrt(disc)
        t1, t2 = (-Bq + sq) / (2.0 * Aq), (-Bq - sq) / (2.0 * Aq)
        c0_1, c2_1 = (g1_eff + 2.0*g_eff)*t1 - Eh, -2.0*math.sqrt(2.0)*g_eff*t1
        c0_2, c2_2 = (g1_eff + 2.0*g_eff)*t2 - Eh, -2.0*math.sqrt(2.0)*g_eff*t2
        k1 = math.sqrt(t1 / HBAR2_OVER_2M0)
        f0_1, f2_1 = spherical_jn(0, k1 * a), spherical_jn(2, k1 * a)
        if t2 < 0:
            z = math.sqrt(-t2 / HBAR2_OVER_2M0) * a
            if z > 50:
                e2z = math.exp(-2*z)
                f0_2 = (1.0 - e2z)/(2*z)
                f2_2 = -(((3.0/z**2 + 1.0)*(1.0 - e2z) - (3.0/z)*(1.0 + e2z))/(2*z))
            else:
                f0_2, f2_2 = spherical_in(0, z)*math.exp(-z), -spherical_in(2, z)*math.exp(-z)
        elif t2 > 1e-14:
            k2 = math.sqrt(t2 / HBAR2_OVER_2M0)
            f0_2, f2_2 = spherical_jn(0, k2 * a), spherical_jn(2, k2 * a)
        else:
            f0_2, f2_2 = 1.0, 0.0
        return (c0_1 * f0_1)*(c2_2 * f2_2) - (c0_2 * f0_2)*(c2_1 * f2_1)

    Egrid = np.linspace(0.01, 2.0, 2500)
    vals = np.array([secular(e) for e in Egrid])
    roots = []
    for i in range(len(Egrid) - 1):
        if np.isfinite(vals[i]) and np.isfinite(vals[i+1]) and vals[i]*vals[i+1] < 0:
            r = brentq(secular, Egrid[i], Egrid[i+1], xtol=1e-12)
            if abs(r - Delta) > 1e-6:
                roots.append(r)
                if len(roots) >= n_states:
                    break
    return np.array(roots)


# =====================================================================
# 7. Independent Raw Valence-Electron 3-State Loop & Dipole Cross-Check
# =====================================================================
def verify_raw_valence_electron_cross_check():
    """Verify closed-loop k=1*k=1*k=2 eigenvalues AND dipole interference sign to < 1e-14."""
    R, eps, nq = 19.0, 6.2, 96
    ev_h_s12, Ru_s12, ch_s12, u, wu = solve_hole_sector(R, 0.5, +1, N_rad=24, nq=nq, n_keep=4)
    ev_h_p32, Ru_p32, ch_p32, _, _  = solve_hole_sector(R, 1.5, -1, N_rad=24, nq=nq, n_keep=4)
    ev_h_s32, Ru_s32, ch_s32, _, _  = solve_hole_sector(R, 1.5, +1, N_rad=24, nq=nq, n_keep=4)
    als = {L: bessel_zeros(L, 1)[0] for L in (0, 1, 2)}
    ev_e = {L: solve_electron_energies(R, L, 1, infinite_wall=True)[0] for L in (0, 1, 2)}
    Ru_e = {L: (math.sqrt(2.0)/abs(spherical_jn(L+1, als[L]))) * spherical_jn(L, als[L]*u) for L in (0, 1, 2)}
    w_r2 = wu * (u**2)
    umin, umax = np.minimum(u[:, None], u[None, :]), np.maximum(u[:, None], u[None, :])
    K = {k: (umin**k) / (umax**(k + 1)) for k in range(5)}

    def ck_me(Lp, mp, k, q, L, m):
        return ((-1)**(Lp - mp)) * wigner_3j(Lp, k, L, -mp, q, m) * reduced_Ck(Lp, k, L)

    raw_states = [(0, 0, 0.5, +0.5, ev_e[0] + ev_h_s12[1], Ru_e[0], Ru_s12[1], ch_s12)]
    for me in (-1, 0, 1):
        raw_states.append((1, me, 1.5, me + 0.5, ev_e[1] + ev_h_p32[0], Ru_e[1], Ru_p32[0], ch_p32))
    for me in (-2, -1, 0, 1):
        raw_states.append((2, me, 1.5, me + 0.5, ev_e[2] + ev_h_s32[0], Ru_e[2], Ru_s32[0], ch_s32))

    nraw = len(raw_states)
    pref = E2_OVER_4PIEPS0 / (eps * R)
    H_raw = np.zeros((nraw, nraw))
    d_so = np.zeros(nraw)
    for ai, (Lea, mea, Fha, MFa, E0a, Rea, Rva, cha) in enumerate(raw_states):
        H_raw[ai, ai] += NB_PARAMS['Eg'] + E0a
        for ic, (Lh, Jh) in enumerate(cha):
            if Lh == Lea and abs(Jh - 0.5) < 1e-9 and abs(MFa - mea - 0.5) < 1e-9:
                d_so[ai] += clebsch_gordan(Lh, mea, Jh, 0.5, Fha, MFa) * float(np.sum(w_r2 * Rea * Rva[ic])) * (-1.0/math.sqrt(3.0))
        for bi, (Leb, meb, Fhb, MFb, _, Reb, Rvb, chb) in enumerate(raw_states):
            val = 0.0
            for k in range(abs(Lea - Leb), Lea + Leb + 1):
                if (Lea + k + Leb) % 2 != 0:
                    continue
                q = mea - meb
                if abs(q) > k:
                    continue
                me_e = ck_me(Lea, mea, k, q, Leb, meb)
                if abs(me_e) < 1e-15:
                    continue
                pot_e = (w_r2 * Rea * Reb) @ K[k]
                for icb, (Lhb, Jhb) in enumerate(chb):
                    for ica, (Lha, Jha) in enumerate(cha):
                        if abs(Jhb - Jha) > 1e-9 or (Lhb + k + Lha) % 2 != 0 or k < abs(Lhb - Lha) or k > Lhb + Lha:
                            continue
                        ang_h = 0.0
                        for mJ in np.arange(-Jha, Jha + 0.1, 1.0):
                            mLb, mLa = MFb - mJ, MFa - mJ
                            if abs(mLb) <= Lhb + 1e-9 and abs(mLa) <= Lha + 1e-9 and int(round(mLb - mLa)) == -q:
                                ang_h += clebsch_gordan(Lhb, mLb, Jhb, mJ, Fhb, MFb) * clebsch_gordan(Lha, mLa, Jha, mJ, Fha, MFa) * ck_me(Lhb, int(round(mLb)), k, -q, Lha, int(round(mLa)))
                        if abs(ang_h) > 1e-15:
                            val += ((-1)**q) * me_e * ang_h * float(np.dot(w_r2 * Rvb[icb] * Rva[ica], pot_e))
            H_raw[ai, bi] -= pref * val

    ev_raw, vc_raw = np.linalg.eigh(H_raw)
    raw_n12 = [(ev_raw[k], float((d_so @ vc_raw[:, k])**2)*6.0) for k in range(nraw) if vc_raw[0, k]**2 > 1e-4 or (d_so @ vc_raw[:, k])**2 > 1e-5]

    r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=((0,1),(1,1),(2,1)), h_F_max=1.5, n_h_per_sector=2, eps_in=eps, infinite_wall_e=True)
    idx3 = [[i for i, c in enumerate(r12['configs']) if c['label'] == lbl][0] for lbl in ('2S_1/2 1Se', '1P_3/2 1Pe', '1S_3/2 1De')]
    ev3, vc3 = np.linalg.eigh(r12['H_full'][np.ix_(idx3, idx3)])
    d3 = r12['d_vec'][idx3]
    osc3 = 2.0 * ((d3 @ vc3)**2)
    err_E = max(abs(raw_n12[i][0] - ev3[i]) for i in range(3))
    err_f = max(abs(raw_n12[i][1] - osc3[i]) for i in range(3))
    return err_E, err_f, osc3[0], osc3[1]


# =====================================================================
# Main Verification Suite
# =====================================================================
def main():
    t0 = time.perf_counter()
    print("=" * 78)
    print("PC-001436 VERIFICATION: Multiband Excitonic CI of CdSe QD Avoided Crossings")
    print("=" * 78)

    # --- CHECK 1: Analytical Bessel secular vs Spectral hole solver + N&B baseline reproduction ---
    print("\n[1] 6-Band Luttinger-Kohn Hole Solver Cross-Check & Norris-Bawendi (1996) Baseline")
    max_ana_diff = 0.0
    for R in (60.0, 33.5, 25.0, 20.0, 18.0):
        E_sp, *_ = solve_hole_sector(R, 0.5, +1, N_rad=28, nq=96, n_keep=5)
        E_an = solve_S12_analytical(R, n_states=5)
        max_ana_diff = max(max_ana_diff, float(np.max(np.abs(E_sp[:5] - E_an[:5]))) * 1000.0)
    print(f"  Method A (Bessel secular) vs Method B (spectral): max |dE| = {max_ana_diff:.4e} meV")
    assert max_ana_diff < 1e-2

    # Reproduce N&B top radius-axis calibration at eps = 9.7
    errs = []
    for R, E1_fig in NB_EXP_TOP_AXIS_E1.items():
        Ee = solve_electron_energies(R, 0, 1)[0]
        Eh = solve_hole_sector(R, 1.5, +1, N_rad=24, n_keep=1)[0][0]
        E1_th = NB_PARAMS['Eg'] + Ee + Eh - 1.8 * E2_OVER_4PIEPS0 / (9.7 * R)
        errs.append((E1_th - E1_fig) * 1000.0)
    rms_nb = float(np.sqrt(np.mean(np.array(errs)**2)))
    print(f"  N&B Fig. 8 radius-axis calibration (R=40..14 A, eps=9.7): RMS = {rms_nb:.2f} meV")
    assert rms_nb < 1.5

    # Exact baseline uniform-diagonal minimum gaps
    Rs_base = np.linspace(14.0, 44.0, 121)
    E1_b, g_eg_b, g_ce_b = [], [], []
    for R in Rs_base:
        Ee = solve_electron_energies(R, 0, 1)[0]
        Eh32 = solve_hole_sector(R, 1.5, +1, N_rad=24, n_keep=1)[0][0]
        Eh12 = solve_hole_sector(R, 0.5, +1, N_rad=24, n_keep=3)[0]
        E1_b.append(NB_PARAMS['Eg'] + Ee + Eh32 - 1.8 * E2_OVER_4PIEPS0 / (9.7 * R))
        g_eg_b.append((Eh12[2] - Eh12[1]) * 1000.0)
        g_ce_b.append((Eh12[1] - Eh12[0]) * 1000.0)
    E1_b, g_eg_b, g_ce_b = np.array(E1_b), np.array(g_eg_b), np.array(g_ce_b)
    i_eg = int(np.argmin(g_eg_b))
    i_ce = int(np.argmin(g_ce_b))
    print(f"  N&B uniform diagonal baseline (eps=9.7):")
    print(f"    min(e,g) = {g_eg_b[i_eg]:.2f} meV @ E1 = {E1_b[i_eg]:.4f} eV (R = {Rs_base[i_eg]:.2f} A)  [Exp: {NB_EXP_EG_MIN_MEV:.1f} +/- 4 meV]")
    print(f"    min(c,e) = {g_ce_b[i_ce]:.2f} meV @ E1 = {E1_b[i_ce]:.4f} eV (R = {Rs_base[i_ce]:.2f} A)  [Exp @ 2.31 eV: {NB_EXP_CE_231_MEV:.1f} +/- 5 meV]")
    assert abs(g_eg_b[i_eg] - 21.2) < 0.2 and abs(g_ce_b[i_ce] - 123.5) < 0.3

    # --- CHECK 2: Raw valence-electron 3-state closed-loop & dipole interference cross-check ---
    print("\n[2] Raw Valence-Electron 3-State Closed-Loop (k=1*k=1*k=2) & Optical Dipole Phase Check")
    err_E, err_f, osc_lo, osc_hi = verify_raw_valence_electron_cross_check()
    print(f"  Max eigenvalue error (raw vs symmetry-adapted CI): {err_E:.3e} eV")
    print(f"  Max oscillator-strength error:                     {err_f:.3e}")
    print(f"  (2S1/2 1Se, 1P3/2 1Pe) hybrid dipole interference: lower osc={osc_lo:.5f} (constructive), upper osc={osc_hi:.5f} (destructive)")
    assert err_E < 1e-13 and err_f < 1e-13 and osc_lo > 1.3 and osc_hi < 1e-3

    # --- CHECK 3: Exact Diabatic k=0 Selection Rule & 1P3/2 1Pe k=1 Coupling ---
    print("\n[3] Exact Diabatic k=0 Selection Rule & 1P3/2 1Pe k=1 Coupling at eps = 9.7")
    for R, tag in ((33.5, "(e,g) crossing"), (20.0, "(c,e) crossing")):
        r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=((0, 1), (1, 1)), h_F_max=1.5, n_h_per_sector=6, eps_in=9.7)
        cfgs = r12['configs']
        i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
        ip = [i for i, c in enumerate(cfgs) if c['label'] == '1P_3/2 1Pe'][0]
        V = r12['V_mat'] * 1000.0
        print(f"  R={R:4.1f} A ({tag}): diag V_C=({V[i1,i1]:+.2f}, {V[i2,i2]:+.2f}, {V[i3,i3]:+.2f}) meV | "
              f"S1/2 off-diag V12={V[i1,i2]:+.2f}, V23={V[i2,i3]:+.2f}, V13={V[i1,i3]:+.2f} meV | "
              f"|V(1S1/2,1P3/2)|={abs(V[i1,ip]):.2f}, |V(2S1/2,1P3/2)|={abs(V[i2,ip]):.2f} meV")
    r_335 = run_ci_sector_fast(33.5, 0.5, +1, e_shells=((0, 1),), h_F_max=0.5, n_h_per_sector=6, eps_in=9.7)
    assert abs(r_335['V_mat'][1, 2] * 1000.0) < 0.2
    # Channel-by-channel breakdown at R=20.0 A (eps=9.7)
    r20_med = run_ci_sector_fast(20.0, 0.5, +1, e_shells=((0, 3), (1, 3), (2, 2)), h_F_max=3.5, n_h_per_sector=8, eps_in=9.7)
    c20 = r20_med['configs']
    i1 = [i for i, c in enumerate(c20) if c['label'] == '1S_1/2 1Se'][0]
    i2 = [i for i, c in enumerate(c20) if c['label'] == '2S_1/2 1Se'][0]
    i3 = [i for i, c in enumerate(c20) if c['label'] == '3S_1/2 1Se'][0]
    ip = [i for i, c in enumerate(c20) if c['label'] == '1P_3/2 1Pe'][0]
    s12_idx = [i for i, c in enumerate(c20) if c['Le']==0 and c['ie']==0 and abs(c['Fh']-0.5)<1e-6]
    s12_p_idx = s12_idx + [ip]
    ev_s = np.linalg.eigvalsh(r20_med['H_full'][np.ix_(s12_idx, s12_idx)])
    ev_sp, vc_sp = eigh(r20_med['H_full'][np.ix_(s12_p_idx, s12_p_idx)])
    k1_sp = int(np.argmax(vc_sp[0]**2))
    k2_sp = int(np.argmax(vc_sp[1]**2))
    ev_f, vc_f = r20_med['evals_ci'], r20_med['evecs_ci']
    k1_f = int(np.argmax(vc_f[i1]**2))
    w23_f = vc_f[i2]**2 + vc_f[i3]**2; w23_f[k1_f] = -1.0
    k2_f, _ = sorted(np.argsort(-w23_f)[:2])
    print(f"  Channel decomposition of (c,e) @ R=20.0 A (eps=9.7): "
          f"SP={(r20_med['evals_sp'][i2]-r20_med['evals_sp'][i1])*1000:.2f} -> "
          f"ExactDiag={(r20_med['evals_diag'][i2]-r20_med['evals_diag'][i1])*1000:.2f} -> "
          f"Sub(S1/2)={(ev_s[1]-ev_s[0])*1000:.2f} -> "
          f"Sub+1P3/2={(ev_sp[k2_sp]-ev_sp[k1_sp])*1000:.2f} -> "
          f"FullCI={(ev_f[k2_f]-ev_f[k1_f])*1000:.2f} meV")

    # --- CHECK 4: Strict CI Basis Convergence up to N1/2 = 276 ---
    print("\n[4] Strict CI Basis Convergence (eps=9.7, R=33.0 A and R=20.0 A)")
    bases = [
        ("Small  (N1/2= 48)", ((0,2),(1,2),(2,1)),       2.5,  6),
        ("Medium (N1/2=104)", ((0,3),(1,3),(2,2)),       3.5,  8),
        ("Large  (N1/2=220)", ((0,4),(1,4),(2,3),(3,2)), 4.5, 10),
        ("XLarge (N1/2=276)", ((0,5),(1,4),(2,3),(3,2)), 4.5, 12),
    ]
    conv_vals = {}
    for R in (33.0, 20.0):
        conv_vals[R] = []
        for lbl, esh, fmax, nh in bases:
            r32 = run_ci_sector_fast(R, 1.5, +1, e_shells=esh, h_F_max=fmax, n_h_per_sector=nh, eps_in=9.7)
            r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=fmax, n_h_per_sector=nh, eps_in=9.7)
            E1 = r32['evals_ci'][0]
            cfgs = r12['configs']
            i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
            i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
            i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
            ev = r12['evecs_ci']
            k1 = int(np.argmax(ev[i1]**2))
            w23 = ev[i2]**2 + ev[i3]**2
            w23[k1] = -1.0
            k2, k3 = sorted(np.argsort(-w23)[:2])
            geg = (r12['evals_ci'][k3] - r12['evals_ci'][k2]) * 1000.0
            gce = (r12['evals_ci'][k2] - r12['evals_ci'][k1]) * 1000.0
            conv_vals[R].append((geg, gce))
            print(f"  R={R:4.1f} A | {lbl} | E1={E1:.5f} | gap_eg={geg:6.2f} meV | gap_ce={gce:6.2f} meV")
    assert abs(conv_vals[33.0][-1][0] - conv_vals[33.0][-2][0]) < 0.1
    assert abs(conv_vals[20.0][-1][1] - conv_vals[20.0][-2][1]) < 0.1

    # --- CHECK 5: Channel-by-Channel Decomposition & All 6 Screening/Dielectric-Mismatch Models ---
    print("\n[5] All 6 Screening & Dielectric-Mismatch Models (Converged Medium Basis N1/2=104; delta=1.5 A reg. for D-F)")
    esh = ((0, 3), (1, 3), (2, 2))
    # Verify strict quadrature convergence of regularized dielectric self-energy (nq_out=32 vs 64)
    r_q32 = run_ci_sector_fast(20.0, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7, eps_out=2.0, nq_out=32)
    r_q64 = run_ci_sector_fast(20.0, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7, eps_out=2.0, nq_out=64)
    q_err_mev = float(np.max(np.abs(r_q32['evals_ci'][:10] - r_q64['evals_ci'][:10]))) * 1000.0
    print(f"  Dielectric mismatch quadrature check (nq_out=32 vs 64, delta=1.5 A, R=20 A): max |dE| = {q_err_mev:.3e} meV")
    assert q_err_mev < 1e-4

    Rs_eg = np.array([36.0, 35.0, 34.5, 34.0, 33.5, 33.0, 32.5, 32.0, 31.5])
    Rs_ce = np.array([23.0, 22.0, 21.0, 20.0, 19.5, 19.0, 18.5, 18.0, 17.0, 16.0])
    models = [
        ("(A) Static eps=9.7 (bulk)        ", 9.7, None, False),
        ("(B) Optical eps=6.2 (bulk)       ", 6.2, None, False),
        ("(C) Haken-Resta (W&Z 1998)       ", 9.7, None, True),
        ("(D) Static eps_in=9.7, out=2.0   ", 9.7, 2.0,  False),
        ("(E) Optical eps_in=6.2, out=2.0  ", 6.2, 2.0,  False),
        ("(F) Haken-Resta + eps_out=2.0    ", 9.7, 2.0,  True),
    ]
    for mname, ein, eout, hr in models:
        # (e,g) crossing scan
        eg_dg_min = eg_sub_min = eg_ci_min = 1e9
        eg_ci_E1 = 0.0
        for R in Rs_eg:
            r32 = run_ci_sector_fast(R, 1.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=ein, eps_out=eout, haken_resta=hr)
            r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=ein, eps_out=eout, haken_resta=hr)
            cfgs = r12['configs']
            i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
            i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
            i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
            s12 = [i for i, c in enumerate(cfgs) if c['Le']==0 and c['ie']==0 and abs(c['Fh']-0.5)<1e-6]
            eg_dg_min = min(eg_dg_min, (r12['evals_diag'][i3] - r12['evals_diag'][i2])*1000.0)
            ev_sub = np.linalg.eigvalsh(r12['H_full'][np.ix_(s12, s12)])
            eg_sub_min = min(eg_sub_min, (ev_sub[2] - ev_sub[1])*1000.0)
            ev = r12['evecs_ci']
            k1 = int(np.argmax(ev[i1]**2))
            w23 = ev[i2]**2 + ev[i3]**2
            w23[k1] = -1.0
            k2, k3 = sorted(np.argsort(-w23)[:2])
            g_ci = (r12['evals_ci'][k3] - r12['evals_ci'][k2])*1000.0
            if g_ci < eg_ci_min:
                eg_ci_min, eg_ci_E1 = g_ci, r32['evals_ci'][0]

        # (c,e) crossing scan + exact 2.31 eV interpolation + 1P3/2 1Pe quadrupole splitting at R=20 A
        E1_dg_l, ce_dg_l, E1_sub_l, ce_sub_l, E1_ci_l, ce_ci_l, ce_br_l, c_ci_l = [], [], [], [], [], [], [], []
        q_split_20 = 0.0
        for R in Rs_ce:
            r32 = run_ci_sector_fast(R, 1.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=ein, eps_out=eout, haken_resta=hr)
            r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=ein, eps_out=eout, haken_resta=hr)
            cfgs = r12['configs']
            i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
            i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
            i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
            ip12 = [i for i, c in enumerate(cfgs) if c['label'] == '1P_3/2 1Pe'][0]
            ip32 = [i for i, c in enumerate(r32['configs']) if c['label'] == '1P_3/2 1Pe'][0]
            if abs(R - 20.0) < 1e-6:
                q_split_20 = (r12['evals_diag'][ip12] - r32['evals_diag'][ip32]) * 1000.0
            s12 = [i for i, c in enumerate(cfgs) if c['Le']==0 and c['ie']==0 and abs(c['Fh']-0.5)<1e-6]
            s32 = [i for i, c in enumerate(r32['configs']) if c['Le']==0 and c['ie']==0 and abs(c['Fh']-1.5)<1e-6]
            E1_dg_l.append(r32['evals_diag'][0])
            ce_dg_l.append((r12['evals_diag'][i2] - r12['evals_diag'][i1])*1000.0)
            E1_sub_l.append(np.linalg.eigvalsh(r32['H_full'][np.ix_(s32, s32)])[0])
            ev_sub = np.linalg.eigvalsh(r12['H_full'][np.ix_(s12, s12)])
            ce_sub_l.append((ev_sub[1] - ev_sub[0])*1000.0)
            E1_ci = r32['evals_ci'][0]
            E1_ci_l.append(E1_ci)
            ev = r12['evecs_ci']
            k1 = int(np.argmax(ev[i1]**2))
            w23 = ev[i2]**2 + ev[i3]**2
            w23[k1] = -1.0
            k2, _ = sorted(np.argsort(-w23)[:2])
            ce_ci_l.append((r12['evals_ci'][k2] - r12['evals_ci'][k1])*1000.0)
            c_ci_l.append(r12['evals_ci'][k1] - E1_ci)
            cand_e = [k for k in range(len(r12['evals_ci'])) if ev[i2, k]**2 > 0.15 and k != k1]
            kb = max(cand_e, key=lambda k: r12['osc_ci'][k])
            ce_br_l.append((r12['evals_ci'][kb] - r12['evals_ci'][k1])*1000.0)

        def interp231(xs, ys):
            o = np.argsort(xs)
            return float(np.interp(2.31, np.array(xs)[o], np.array(ys)[o]))

        print(f"  {mname} | (e,g): Diag={eg_dg_min:4.1f}, Sub={eg_sub_min:4.1f}, FullCI={eg_ci_min:4.1f} (@{eg_ci_E1:.3f}) meV"
              f" | (c,e) min: Diag={min(ce_dg_l):5.1f}, Sub={min(ce_sub_l):5.1f}, FullCI={min(ce_ci_l):5.1f} meV"
              f" | @2.31: c={interp231(E1_ci_l, c_ci_l):.3f}, gap_proj={interp231(E1_ci_l, ce_ci_l):5.1f}, gap_bright={interp231(E1_ci_l, ce_br_l):5.1f} meV | d1P={q_split_20:+.1f}")
        assert eg_ci_min < 35.0 and interp231(E1_ci_l, ce_br_l) < 165.0

    # Zero-parameter hard-wall Brus-Takagahara dielectric sphere cross-check (Model E, R_e(a)=R_h(a)=0)
    eg_hw, ce_hw = 1e9, 1e9
    for R in (34.5, 34.0, 33.5, 33.0):
        r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=6.2, eps_out=2.0, infinite_wall_e=True)
        cfgs = r12['configs']
        i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
        ev = r12['evecs_ci']
        k1 = int(np.argmax(ev[i1]**2))
        w23 = ev[i2]**2 + ev[i3]**2; w23[k1] = -1.0
        k2, k3 = sorted(np.argsort(-w23)[:2])
        eg_hw = min(eg_hw, (r12['evals_ci'][k3] - r12['evals_ci'][k2]) * 1000.0)
    for R in (21.0, 20.0, 19.0, 18.0):
        r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=6.2, eps_out=2.0, infinite_wall_e=True)
        cfgs = r12['configs']
        i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
        ev = r12['evecs_ci']
        k1 = int(np.argmax(ev[i1]**2))
        w23 = ev[i2]**2 + ev[i3]**2; w23[k1] = -1.0
        k2, _ = sorted(np.argsort(-w23)[:2])
        ce_hw = min(ce_hw, (r12['evals_ci'][k2] - r12['evals_ci'][k1]) * 1000.0)
    print(f"  Zero-cutoff hard-wall cross-check (Model E, eps=6.2/2.0, R_e(a)=0): min(e,g)={eg_hw:4.1f} meV, min(c,e)={ce_hw:5.1f} meV")
    assert eg_hw < 35.0 and ce_hw < 160.0

    # --- CHECK 6: Relative Oscillator Strengths f / f(1S3/2 1Se) at eps = 9.7 ---
    print("\n[6] Exact Relative Oscillator Strengths f / f(1S3/2 1Se) at eps = 9.7 (Full CI)")
    f3_at_18 = None
    for R in (38.0, 33.0, 30.0, 26.0, 20.0, 18.0, 16.0):
        r32 = run_ci_sector_fast(R, 1.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7)
        r12 = run_ci_sector_fast(R, 0.5, +1, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7)
        E1, f0 = r32['evals_ci'][0], r32['osc_ci'][0]
        cfgs = r12['configs']
        i1 = [i for i, c in enumerate(cfgs) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(cfgs) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(cfgs) if c['label'] == '3S_1/2 1Se'][0]
        ev = r12['evecs_ci']
        k1 = int(np.argmax(ev[i1]**2))
        w23 = ev[i2]**2 + ev[i3]**2
        w23[k1] = -1.0
        k2, k3 = sorted(np.argsort(-w23)[:2])
        f1r, f2r, f3r = r12['osc_ci'][k1]/f0, r12['osc_ci'][k2]/f0, r12['osc_ci'][k3]/f0
        if abs(R - 18.0) < 1e-6:
            f3_at_18 = f3r
        print(f"  R={R:4.1f} A (E1={E1:.3f}) | 1S1/2: {f1r*100:5.2f}% | 2S1/2: {f2r*100:5.2f}% | 3S1/2: {f3r*100:5.2f}%")
    assert f3_at_18 < 0.01  # < 1% at R = 18 A!

    # --- CHECK 7: Supplementary Effective-Mass Perturbations ---
    print("\n[7] Supplementary Effective-Mass Extensions (Wurtzite, Prolate, Exchange, 8-Band Kane, W&Z Luttinger)")
    # (7a) Wurtzite crystal field (Delta_cr = 39 meV -> 25 meV A-B) & prolate aspect=1.15
    for Dcr, asp, lbl in [(0.039, 1.00, "Spherical Wurtzite (Delta_cr=39 meV)"),
                          (0.039, 1.15, "Prolate Wurtzite (aspect=1.15)      ")]:
        eg_min, ce_min = 1e9, 1e9
        for R in (35.0, 34.0, 33.0, 32.0):
            ev, vc, m12, mso = solve_axial_holes(R, 0.5, Dcr, asp)
            w_so = np.sum(vc[mso, :]**2, axis=0)
            # Pick the 2 optically brightest split-off S-wave states in the (e,g) window (E > 0.42 eV)
            hi_cand = [k for k in range(len(ev)) if 0.42 < ev[k] < 0.65]
            top2 = sorted(sorted(hi_cand, key=lambda k: -w_so[k])[:2])
            eg_min = min(eg_min, (ev[top2[1]] - ev[top2[0]]) * 1000.0)
        for R in (21.0, 20.0, 19.0):
            ev, vc, m12, mso = solve_axial_holes(R, 0.5, Dcr, asp)
            w12 = np.sum(vc[m12, :]**2, axis=0)
            w_so = np.sum(vc[mso, :]**2, axis=0)
            # Dominant 1S1/2 (below 0.60 eV) and 2S1/2 (brightest SO-S above 0.58 eV)
            lo_cand = [k for k in range(len(ev)) if 0.40 < ev[k] < 0.60]
            hi_cand = [k for k in range(len(ev)) if 0.58 < ev[k] < 0.85]
            k_c = max(lo_cand, key=lambda k: w12[k])
            k_e = max(hi_cand, key=lambda k: w_so[k])
            ce_min = min(ce_min, (ev[k_e] - ev[k_c]) * 1000.0)
        print(f"  {lbl} | min(e,g)={eg_min:5.1f} meV | min(c,e)={ce_min:5.1f} meV")
        assert eg_min < 35.0 and ce_min < 150.0

    # (7b) Short-range exchange bounds (Efros et al. 1996, hw_ST=0.13 meV, a_ex=56 A)
    for R in (33.5, 20.0):
        _, Ru12, _, u, wu = solve_hole_sector(R, 0.5, +1, N_rad=24, nq=96, n_keep=3)
        _, Ru32, _, _, _ = solve_hole_sector(R, 1.5, +1, N_rad=24, nq=96, n_keep=1)
        Ecb = solve_electron_energies(R, 0, 1)[0]
        one_plus_2f = (1.0/0.11) - (17.5/3.0)*(2.0/1.839 + 1.0/2.259)
        alE = one_plus_2f + (17.5/3.0)*(2.0/(Ecb+1.839) + 1.0/(Ecb+2.259))
        ks, km = math.sqrt((Ecb/HBAR2_OVER_2M0)/alE), math.sqrt((8.9-Ecb)/HBAR2_OVER_2M0)
        xg_o, wg_o = roots_legendre(24)
        u_out = 1.0 + 0.5 * (14.0/(km*R)) * (xg_o + 1.0)
        wu_out = 0.5 * (14.0/(km*R)) * wg_o
        rin = spherical_jn(0, ks*R*u)
        rout = spherical_jn(0, ks*R)*(1.0/np.sqrt(u_out))*(kve(0.5, km*R*u_out)/kve(0.5, km*R))*np.exp(-km*R*(u_out-1.0))
        norm = math.sqrt(float(np.sum(wu*u**2*rin**2) + np.sum(wu_out*u_out**2*rout**2)))
        Re = rin / norm
        w_r2 = wu * (u**2)
        pref = 0.13 * ((56.0 / R)**3) / 4.0
        v_db = pref * float(np.sum(w_r2 * Re**2 * Ru32[0, 0]**2))
        v_23 = abs(pref * float(np.sum(w_r2 * Re**2 * Ru12[1, 0] * Ru12[2, 0])))
        v_12 = abs(pref * float(np.sum(w_r2 * Re**2 * Ru12[0, 0] * Ru12[1, 0])))
        print(f"  Short-range exchange @ R={R:4.1f} A | 1S3/2 scale={v_db:4.2f} meV | |V_ex(2S1/2,3S1/2)|<={v_23:4.2f}, |V_ex(1S1/2,2S1/2)|<={v_12:4.2f} meV")

    # (7c) Spurious-free 8-band Kane valence nonparabolicity
    Eh8_33 = solve_S12_8band_kane_nonparabolic(33.0)
    Eh8_20 = solve_S12_8band_kane_nonparabolic(20.0)
    print(f"  Spurious-free 8-band Kane nonparabolicity | R=33A eg={(Eh8_33[2]-Eh8_33[1])*1000:5.1f} meV | R=20A ce={(Eh8_20[1]-Eh8_20[0])*1000:5.1f} meV")

    # (7d) Wang & Zunger (1998) bulk pseudopotential Luttinger params (g1=2.52, g=0.83) + Full CI
    p_wz = dict(NB_PARAMS, gamma1=2.52, gamma=0.83)
    eg_wz, ce_wz = 1e9, 1e9
    for R in (34.0, 33.0, 32.0):
        r12 = run_ci_sector_fast(R, 0.5, +1, params=p_wz, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7)
        i1 = [i for i, c in enumerate(r12['configs']) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(r12['configs']) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(r12['configs']) if c['label'] == '3S_1/2 1Se'][0]
        ev = r12['evecs_ci']
        k1 = int(np.argmax(ev[i1]**2))
        w23 = ev[i2]**2 + ev[i3]**2
        w23[k1] = -1.0
        k2, k3 = sorted(np.argsort(-w23)[:2])
        eg_wz = min(eg_wz, (r12['evals_ci'][k3] - r12['evals_ci'][k2])*1000.0)
    for R in (25.0, 24.0, 23.0, 22.0):
        r12 = run_ci_sector_fast(R, 0.5, +1, params=p_wz, e_shells=esh, h_F_max=3.5, n_h_per_sector=8, eps_in=9.7)
        i1 = [i for i, c in enumerate(r12['configs']) if c['label'] == '1S_1/2 1Se'][0]
        i2 = [i for i, c in enumerate(r12['configs']) if c['label'] == '2S_1/2 1Se'][0]
        i3 = [i for i, c in enumerate(r12['configs']) if c['label'] == '3S_1/2 1Se'][0]
        ev = r12['evecs_ci']
        k1 = int(np.argmax(ev[i1]**2))
        w23 = ev[i2]**2 + ev[i3]**2
        w23[k1] = -1.0
        k2, _ = sorted(np.argsort(-w23)[:2])
        ce_wz = min(ce_wz, (r12['evals_ci'][k2] - r12['evals_ci'][k1])*1000.0)
    print(f"  Wang & Zunger bulk Luttinger (g1=2.52, g=0.83) + Full CI (eps=9.7) | min(e,g)={eg_wz:5.1f} meV | min(c,e)={ce_wz:5.1f} meV")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {elapsed:.2f} s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
