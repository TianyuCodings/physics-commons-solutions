#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons problem PC-002058 (Revised):
"Finite-temperature many-body electron localization transition versus smooth experimental crossovers"

Uses only Python stdlib, numpy, and scipy (no network, self-contained).
Runs in ~45-65 seconds and asserts every analytical identity, inequality,
scaling law, counterexample, real-data test, and numerical value reported in SOLUTION.md.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import time
import numpy as np
from scipy import integrate, optimize, sparse, special
from scipy.sparse.linalg import spsolve

t_start = time.time()


# =============================================================================
# Helper: Model-independent logarithmic transport diagnostics
# =============================================================================
def transport_diagnostics(T, ln_sig):
    """Compute w(T), p_eff(T), E_act(T), C(T), Q(T) from ascending T and ln(sigma(T))."""
    beta = 1.0 / T
    order = np.argsort(beta)
    b = beta[order]
    L = ln_sig[order]
    Ts = T[order]
    L1 = np.gradient(L, b, edge_order=2)
    L2 = np.gradient(L1, b, edge_order=2)
    E_act = -L1
    w = b * E_act
    C = -(b ** 2) * L2
    p_eff = np.where(w > 1e-12, 1.0 + C / w, np.nan)
    Q = np.where(w > 1e-12, C / (w ** 2), np.nan)
    inv = np.argsort(Ts)
    return Ts[inv], w[inv], p_eff[inv], E_act[inv], C[inv], Q[inv]


# =============================================================================
# SECTION 1: Bounded-band 2D fermion thermodynamics, mobile hot bubbles
#            (De Roeck et al. 2016), and static 2D avalanche scaling
# =============================================================================
print("=" * 74)
print("SECTION 1: Bounded-Band Thermodynamics, Mobile Hot Bubbles & 2D Avalanches")
print("=" * 74)


def bounded_band_e_s_dimless(T_over_W):
    """Exact e(T)/(nu*W^2) [above ground state] and s(T)/(nu*W) for constant DOS on [-W/2, W/2], mu=0."""
    t = float(T_over_W)

    def fe(x):
        z = x / t
        return 0.0 if z > 40.0 else x / (np.exp(z) + 1.0)

    def fs(x):
        z = x / t
        return 0.0 if z > 40.0 else np.log1p(np.exp(-z)) + z / (np.exp(z) + 1.0)

    e_val, _ = integrate.quad(fe, 0.0, 0.5, epsabs=1e-13, epsrel=1e-13, limit=200)
    s_val, _ = integrate.quad(fs, 0.0, 0.5, epsabs=1e-13, epsrel=1e-13, limit=200)
    return 2.0 * e_val, 2.0 * s_val


# 1A. Bounded-band Sommerfeld low-T limit and high-T saturation
e_001, s_001 = bounded_band_e_s_dimless(0.01)
e_005, s_005 = bounded_band_e_s_dimless(0.05)
e_010, s_010 = bounded_band_e_s_dimless(0.10)
e_500, s_500 = bounded_band_e_s_dimless(5.00)
assert abs(s_001 / ((np.pi ** 2 / 3.0) * 0.01) - 1.0) < 1e-10
assert abs(e_001 / ((np.pi ** 2 / 6.0) * 0.01 ** 2) - 1.0) < 1e-10
assert abs(s_005 / ((np.pi ** 2 / 3.0) * 0.05) - 1.0) < 5e-4
assert abs(s_500 / np.log(2.0) - 1.0) < 1e-3
print(f"1A. Bounded-band s(T)/(nu W): T/W=0.01 -> {s_001:.6f} (Sommerfeld {(np.pi**2/3)*0.01:.6f}); "
      f"T/W=0.05 -> {s_005:.6f}; T/W=0.10 -> {s_010:.6f}; T/W=5.0 -> {s_500:.6f} (ln2={np.log(2):.6f})")

# 1B. Verify bounded-band BAA finite-Tc window delta_xi/W << lambda^2 << 1 (BAA 2006; Issue #6218)
# Flat band channel count K(T) = (T/delta_xi) * tanh(W/(4T)) <= W/(4*delta_xi)
for W_over_dxi, lam, expect_finite in [(10000.0, 0.10, True), (100.0, 0.10, True), (100.0, 0.005, False)]:
    K_need = 1.0 / (lam * np.log(1.0 / lam))
    K_max = W_over_dxi / 4.0
    has_Tc = K_need < K_max
    assert has_Tc == expect_finite
print("1B. Bounded-band BAA existence window verified: finite Tc << T^(el) << W requires delta_xi/W << lambda^2 << 1.")

# 1C. Mobile hot-bubble thermodynamics (De Roeck, Huveneers, Muller, Schiulaz 2016, arXiv:1506.01505):
# Verify exact Sommerfeld Helmholtz free-energy cost, cooling radius, and Sec. IV.B dynamic retardation dS_ret
t_a, tc_a, tb_a = 0.008, 0.012, 0.018
et, st = bounded_band_e_s_dimless(t_a)
ec, sc = bounded_band_e_s_dimless(tc_a)
eb, sb = bounded_band_e_s_dimless(tb_a)
df_num = (eb - et) - t_a * (sb - st)
df_ana = (np.pi ** 2 / 6.0) * (tb_a - t_a) ** 2
rc2_num = (eb - et) / (ec - et)
rc2_ana = (tb_a ** 2 - t_a ** 2) / (tc_a ** 2 - t_a ** 2)
dS_num = rc2_num * sc - sb - (rc2_num - 1.0) * st
dS_ana = (np.pi ** 2 / 3.0) * (tb_a - t_a) * (tb_a - tc_a) / (tc_a + t_a)
assert abs(df_num / df_ana - 1.0) < 1e-9
assert abs(rc2_num / rc2_ana - 1.0) < 1e-9
assert abs(dS_num / dS_ana - 1.0) < 1e-9
print(f"1C. Hot-bubble Sommerfeld identities verified to <1e-9: "
      f"df_rel={abs(df_num/df_ana - 1):.2e}, R_cool^2_rel={abs(rc2_num/rc2_ana - 1):.2e}, "
      f"dS_ret_rel={abs(dS_num/dS_ana - 1):.2e}.")

# 1D. Static quenched-disorder 2D ETH avalanche exponent minimization & two-regime crossover
for s_val, zeta_val, R0_frac in [(0.2, 1.0, 0.3), (0.2, 1.0, 0.5), (0.2, 1.0, 0.8), (0.2, 1.0, 1.4)]:
    R_DH = 1.0 / (np.pi * s_val * zeta_val)
    R0 = R0_frac * R_DH
    res = optimize.minimize_scalar(lambda l: 0.5 * np.pi * s_val * (R0 + l) ** 2 - l / zeta_val,
                                   bounds=(0.0, 5.0 * R_DH), method="bounded", options={"xatol": 1e-13})
    phi_num = min(res.fun, 0.5 * np.pi * s_val * (R0 ** 2))
    l_num = 0.0 if 0.5 * np.pi * s_val * (R0 ** 2) <= res.fun else res.x
    if R0 <= R_DH:
        phi_exact = (R0 - 0.5 * R_DH) / zeta_val
        l_exact = R_DH - R0
    else:
        phi_exact = 0.5 * np.pi * s_val * (R0 ** 2)
        l_exact = 0.0
    assert abs(phi_num - phi_exact) < 1e-11
    assert abs(l_num - l_exact) < 1e-7

lam_ex = 0.05
C_BAA = 1.0
Tc_over_dxi = C_BAA / (lam_ex * np.log(1.0 / lam_ex))
Tcross_over_dxi = (9.0 / (4.0 * np.pi ** 4)) / Tc_over_dxi  # zeta = xi
Rg_at_cross = np.sqrt(Tc_over_dxi / Tcross_over_dxi)
Rp_at_cross = (3.0 / (2.0 * np.pi ** 2)) / Tcross_over_dxi
assert abs(Rg_at_cross - Rp_at_cross) < 1e-11
S_grain = (np.pi ** 2 / 3.0) * Tc_over_dxi
for frac in [0.9, 0.5, 0.1, 0.01]:
    T_dxi = frac * Tc_over_dxi
    Rg = np.sqrt(Tc_over_dxi / T_dxi)
    s_xi2 = (np.pi / 3.0) * T_dxi
    assert abs(np.pi * (Rg ** 2) * s_xi2 - S_grain) < 1e-12
print(f"1D. 2D ETH bottleneck & two-regime crossover (lam={lam_ex}, zeta=xi): Tc/dxi={Tc_over_dxi:.4f}, "
      f"T_cross^av/dxi={Tcross_over_dxi:.5e} (T_cross/Tc={Tcross_over_dxi/Tc_over_dxi:.3e}), "
      f"R_crit(T_cross)/xi={Rg_at_cross:.2f}, S_grain={S_grain:.2f} (T-independent to 1e-12).")

# 1E. Quantitative hierarchy: static avalanches vs mobile hot bubbles vs weak phonon floor
lam_film = 0.10
Tc_dxi_film = 1.0 / (lam_film * np.log(1.0 / lam_film))
sig_Q = 3.8740458e-5  # e^2/h in S
sig_ph_ref = 1.3e-10  # S (reference weak floor ~ 10^-5.47 sigma_Q)
log10_ph_ratio = np.log10(sig_ph_ref / sig_Q)
A_max_av_vs_ph = 2.0 * np.log(np.log(sig_Q / sig_ph_ref))
assert abs(log10_ph_ratio - (-5.4742)) < 1e-3
assert abs(A_max_av_vs_ph - 5.072) < 1e-2

print(f"\n1E. Quantitative comparison (lam={lam_film}, Tc/dxi={Tc_dxi_film:.4f}, "
      f"ref phonon floor log10(sig_ph/sig_Q)={log10_ph_ratio:.2f}):")
print(f"    Static avalanche vs phonon threshold: 2*ln(ln(sig_Q/sig_ph)) = {A_max_av_vs_ph:.2f}")
for label, xi_nm, adis_nm, Tc_K in [
    ("SIT-proximate a:InO (Tc=0.031 K, xi=30 nm, a=3 nm)", 30.0, 3.0, 0.031),
    ("Moderate disorder   (Tc=0.031 K, xi=10 nm, a=3.33 nm)", 10.0, 10.0 / 3.0, 0.031),
    ("Deep a:InO          (Tc=100 K,   xi=5 nm,  a=1 nm)", 5.0, 1.0, 100.0),
]:
    dxi_K = Tc_K / Tc_dxi_film
    Tcross_K = (9.0 / (4.0 * np.pi ** 4)) * (dxi_K ** 2) / Tc_K
    print(f"    {label}: dxi={dxi_K:.4e} K, T_cross^av={Tcross_K:.3e} K")
    for frac in [0.9, 0.7, 0.5]:
        T = frac * Tc_K
        Rc = max(xi_nm * np.sqrt(Tc_K / T), (3.0 / (2.0 * np.pi ** 2)) * xi_nm * (dxi_K / T))
        A_over_a2 = np.pi * (Rc / adis_nm) ** 2
        log10_Lav_over_xi = np.log10(Rc / xi_nm) + 0.5 * A_over_a2 / np.log(10.0)
        log10_Lav_mm = log10_Lav_over_xi + np.log10(xi_nm * 1e-6)
        log10_neg_log10_sig_av = log10_Lav_over_xi - np.log10(np.log(10.0))
        print(f"      T/Tc={frac:.1f}: A/a^2={A_over_a2:6.1f} >> {A_max_av_vs_ph:.2f}, "
              f"log10(L_av/mm)={log10_Lav_mm:7.2f}, log10(-log10(sig_av/sig_Q))={log10_neg_log10_sig_av:7.2f}")
        assert A_over_a2 > A_max_av_vs_ph * 5.0

print("\n    Mobile hot-bubble upper estimates log10(P_hot) [eq] and log10(P_hot * d_h/D_h) [tot]:")
for tb_tc, eta in [(1.0, 1.0), (1.0, 2.0), (1.25, 2.0), (1.50, 2.0)]:
    entries = []
    for frac in [0.9, 0.7, 0.5]:
        psi_eq = (np.pi ** 2 / 6.0) * (eta ** 2) * Tc_dxi_film * ((tb_tc - frac) ** 2 / frac)
        psi_ret = (np.pi ** 2 / 3.0) * (eta ** 2) * Tc_dxi_film * ((tb_tc - frac) * (tb_tc - 1.0) / (1.0 + frac))
        eq_l10 = -psi_eq / np.log(10.0)
        tot_l10 = -(psi_eq + psi_ret) / np.log(10.0)
        entries.append(f"T/Tc={frac:.1f}: eq={eq_l10:6.2f}, tot={tot_l10:6.2f}")
        if tb_tc == 1.0 and eta == 1.0:
            # Verify reviewer's observation: for eta=1, hot-bubble upper estimates lie FAR above phonon floor (-5.47)!
            assert eq_l10 > log10_ph_ratio + 3.5
        if tb_tc == 1.50 and eta == 2.0:
            # Whereas for larger ergodic bubbles (eta=2, Tb=1.5 Tc), tot drops well below -5.47!
            assert tot_l10 < log10_ph_ratio - 3.0
    print(f"      Tb/Tc={tb_tc:.2f}, eta={eta:.0f}: " + " | ".join(entries))
print("    -> Confirms hot-bubble vs phonon hierarchy is sensitive to uncontrolled (eta, Tb/Tc);")
print("       single-exponential hot bubbles asymptotically dominate double-exponential static avalanches.")


# =============================================================================
# SECTION 2: BAA Bethe-Lattice Self-Consistency & Phonon Rounding
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 2: BAA Bethe-Lattice Self-Consistency & Phonon Rounding")
print("=" * 74)


def lyapunov_baa_tree(K_mean, M_over_W, N_pop=40000, n_warmup=30, n_steps=45, seed=100):
    rng = np.random.default_rng(seed)
    M2 = M_over_W ** 2
    k_lo = int(np.floor(K_mean))
    p_hi = K_mean - k_lo
    R = np.zeros(N_pop)
    G = np.full(N_pop, 1e-18)
    lyap_vals = []
    for it in range(n_warmup + n_steps):
        u_deg = rng.uniform(0.0, 1.0, size=N_pop)
        degs = k_lo + (u_deg < p_hi).astype(int)
        tot = int(degs.sum())
        idx = rng.integers(0, N_pop, size=tot)
        eps = rng.uniform(-0.5, 0.5, size=tot)
        rp = eps + R[idx]
        gp = G[idx]
        denom = rp * rp + gp * gp
        dR = -M2 * rp / denom
        dG = M2 * gp / denom
        node_ids = np.repeat(np.arange(N_pop), degs)
        R = np.bincount(node_ids, weights=dR, minlength=N_pop)
        G_new = np.bincount(node_ids, weights=dG, minlength=N_pop)
        g_scale = np.exp(np.mean(np.log(np.maximum(G_new, 1e-300))))
        if it >= n_warmup:
            lyap_vals.append(np.log(g_scale / 1e-18))
        G = G_new * (1e-18 / g_scale)
    return float(np.median(lyap_vals))


def solve_baa_tree_curve(K_grid, M_over_W, gamma_func, N_pop=35000, n_iter=120, n_avg=35, seed=77):
    M2 = M_over_W ** 2
    lnG_typ = np.zeros(len(K_grid))
    for ik, K in enumerate(K_grid):
        rng = np.random.default_rng(seed + ik * 37)
        k_lo = int(np.floor(K))
        p_hi = K - k_lo
        gph = gamma_func(K)
        R = np.zeros(N_pop)
        G = np.full(N_pop, max(gph, 1e-12))
        acc = 0.0
        for it in range(n_iter):
            degs = k_lo + (rng.uniform(0.0, 1.0, size=N_pop) < p_hi).astype(int)
            tot = int(degs.sum())
            idx = rng.integers(0, N_pop, size=tot)
            eps = rng.uniform(-0.5, 0.5, size=tot)
            rp = eps + R[idx]
            gp = gph + G[idx]
            denom = rp * rp + gp * gp
            dR = -M2 * rp / denom
            dG = M2 * gp / denom
            node_ids = np.repeat(np.arange(N_pop), degs)
            R = np.bincount(node_ids, weights=dR, minlength=N_pop)
            G = np.bincount(node_ids, weights=dG, minlength=N_pop)
            if it >= n_iter - n_avg:
                acc += np.mean(np.log(np.maximum(gph + G, 1e-300)))
        lnG_typ[ik] = acc / n_avg
    return lnG_typ


M_W = 0.05
Kc_AAT = 1.0 / (4.0 * M_W * np.log(1.0 / (2.0 * M_W)))


def lyap_avg(K, mw):
    return np.mean([lyapunov_baa_tree(K, mw, N_pop=30000, n_warmup=30, n_steps=40, seed=100 + s) for s in range(3)])


Kc_num = optimize.brentq(lambda k: lyap_avg(k, M_W), 2.0, 2.5, xtol=2e-3)
M_W2 = 0.02
Kc_AAT2 = 1.0 / (4.0 * M_W2 * np.log(1.0 / (2.0 * M_W2)))
Kc_num2 = optimize.brentq(lambda k: lyap_avg(k, M_W2), 3.4, 4.6, xtol=4e-3)
assert 1.00 < Kc_num / Kc_AAT < 1.12
assert 1.00 < Kc_num2 / Kc_AAT2 < 1.12
print(f"Critical branching K_c (M/W=0.05): numerical={Kc_num:.4f} vs AAT={Kc_AAT:.4f} (ratio={Kc_num/Kc_AAT:.4f})")
print(f"Critical branching K_c (M/W=0.02): numerical={Kc_num2:.4f} vs AAT={Kc_AAT2:.4f} (ratio={Kc_num2/Kc_AAT2:.4f})")

u_iso = np.array([1.15, 1.20, 1.25, 1.35, 1.50, 1.70, 2.00])
lnG_iso = solve_baa_tree_curve(u_iso * Kc_num, M_W, lambda K: 1e-14, N_pop=35000, n_iter=150, n_avg=35, seed=55)
x_inv_sqrt = 1.0 / np.sqrt(u_iso - 1.0)
c_MF, c_0 = np.polyfit(x_inv_sqrt[:5], -lnG_iso[:5], 1)
fit_res = np.max(np.abs((-lnG_iso[:5]) - (c_0 + c_MF * x_inv_sqrt[:5])))
assert fit_res < 0.20
print(f"Essential singularity above T_c: ln(W/Gamma_typ) = {c_0:.3f} + {c_MF:.3f} / sqrt(T/Tc - 1) "
      f"(max residual on u in [1.15, 1.50]: {fit_res:.3f})")

print("Critical phonon enhancement right at T = T_c:")
enh_list = []
for gph in [1e-10, 1e-8, 1e-6, 1e-4]:
    lg = solve_baa_tree_curve([Kc_num], M_W, lambda K, g=gph: g, N_pop=35000, n_iter=180, n_avg=40, seed=66)[0]
    enh = np.exp(lg) / gph
    enh_list.append(enh)
    print(f"  gamma_ph={gph:.0e}: Gamma_typ(Tc)={np.exp(lg):.3e}, Gamma_typ/gamma_ph={enh:.2f}")
assert enh_list[0] > enh_list[1] > enh_list[2] > enh_list[3] > 2.0

u_grid = np.linspace(0.55, 2.50, 40)
G_fgr_Kc = np.pi * (M_W ** 2) * Kc_num
print("\nPhonon-rounded BAA curves (gamma_ph(T) = g0 * (T/Tc)^3):")
baa_summary = {}
for g0 in [1e-8, 1e-6, 1e-4]:
    lnG_ph = solve_baa_tree_curve(u_grid * Kc_num, M_W, lambda K, g=g0: g * (K / Kc_num) ** 3,
                                  N_pop=35000, n_iter=130, n_avg=35, seed=99)
    Ts, ws, peffs, Eacts, Cs, Qs = transport_diagnostics(u_grid, lnG_ph)
    sl = slice(3, -3)
    iw = np.nanargmax(ws[sl]) + 3
    ic = np.nanargmax(Cs[sl]) + 3
    im = np.nanargmin(Cs[sl]) + 3
    ln_G_mid = 0.5 * (np.log(g0) + np.log(G_fgr_Kc))
    u_mid = float(np.interp(ln_G_mid, lnG_ph, u_grid))
    shift_pred = (c_MF / (-ln_G_mid - c_0)) ** 2
    baa_summary[g0] = (u_mid, shift_pred, ws[iw], Cs[ic], peffs[ic], Qs[ic], Cs[im])
    print(f"  g0={g0:.0e}: T_mid/Tc={u_mid:.3f} (shift={u_mid-1:.3f}, pred={shift_pred:.3f}), "
          f"max w={ws[iw]:.2f} (u={Ts[iw]:.2f}), "
          f"max C={Cs[ic]:+.1f} (p_eff={peffs[ic]:.2f}, Q={Qs[ic]:.3f}, u={Ts[ic]:.2f}), "
          f"min C={Cs[im]:+.1f} (u={Ts[im]:.2f}, -w_max^2/4={-0.25*ws[iw]**2:.1f})")
    assert Cs[ic] > 5.0 and peffs[ic] > 2.5 and Cs[im] < -5.0

for g0 in [1e-8, 1e-6]:
    u_mid, shift_pred = baa_summary[g0][0], baa_summary[g0][1]
    assert abs((u_mid - 1.0) - shift_pred) / shift_pred < 0.25


# =============================================================================
# SECTION 3: Hopping Convexity Theorems, Bounded-Gap Networks & Series Obstruction
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 3: Hopping Theorems, 2D RRN, Bounded-Gap Bounds & Series Obstruction")
print("=" * 74)


# 3A. Theorem 1: Exact Legendre Mott-to-ES crossover
def S_legendre_mott_es(beta):
    def obj(lnE):
        E = np.exp(lnE)
        NE = E - np.log1p(E)
        return 1.0 / np.sqrt(NE) + beta * E

    res = optimize.minimize_scalar(obj, bounds=(-12.0, 12.0), method="bounded")
    return res.fun


T_leg = np.geomspace(1e-3, 1e2, 200)
S_leg = np.array([S_legendre_mott_es(1.0 / t) for t in T_leg])
Ts_l, w_l, p_l, E_l, C_l, Q_l = transport_diagnostics(T_leg, -S_leg)
sl = slice(3, -3)
assert np.max(p_l[sl]) <= 0.5005 and np.max(C_l[sl]) < 0.0 and np.max(Q_l[sl]) < 0.0
print(f"3A. Theorem 1 (Legendre 2D Mott->ES, 5 decades T): "
      f"p_eff in [{np.min(p_l[sl]):.4f}, {np.max(p_l[sl]):.4f}], "
      f"max C={np.max(C_l[sl]):.5f} < 0, max Q={np.max(Q_l[sl]):.5f} < 0.")

# 3B. Theorem 2: Parallel multi-channel hopping with power-law prefactors (m_max=1)
T_par = np.geomspace(0.02, 2.0, 300)
m_max = 1.0
sig_par = (1.0 * (T_par ** (-1.0)) * np.exp(-(2.0 / T_par) ** (1.0 / 3.0))
           + 5.0 * (T_par ** (-0.5)) * np.exp(-(3.0 / T_par) ** 0.5)
           + 500.0 * np.exp(-1.5 / T_par))
Ts_p, w_p, p_p, E_p, C_p, Q_p = transport_diagnostics(T_par, np.log(sig_par))
assert np.max(C_p[sl]) <= m_max + 1e-6
assert np.max(p_p[sl] - (1.0 + m_max / w_p[sl])) <= 1e-6
assert np.max(Q_p[sl] - m_max / (w_p[sl] ** 2)) <= 1e-6
# Also verify global secant convexity of L_tilde(beta) = ln(sigma * T^{m_max})
b_par_asc = 1.0 / T_par[::-1]
Lt_par_asc = np.log(sig_par[::-1] * (T_par[::-1] ** m_max))
sec_par = -(Lt_par_asc[1:] - Lt_par_asc[:-1]) / (b_par_asc[1:] - b_par_asc[:-1])
assert np.max(np.diff(sec_par)) <= 1e-10
print(f"3B. Theorem 2 (Parallel Mott+ES+Arrhenius, m_max=1): "
      f"max C={np.max(C_p[sl]):.4f} <= 1.0, max(p_eff - 1 - 1/w)={np.max(p_p[sl]-1-1/w_p[sl]):.4f} <= 0, "
      f"global secant convexity verified (max Delta E_tilde = {np.max(np.diff(sec_par)):.2e} <= 0).")


# 3C. Homogeneous 2D Miller-Abrahams Random Resistor Networks
def solve_2d_miller_abrahams(L_box, N_sites, xi, T_grid, dos_type, Delta_C=0.4,
                             cutoff_r=7.0, n_real=6, seed=2025):
    rng = np.random.default_rng(seed)
    ln_G_all = np.zeros((n_real, len(T_grid)))
    for r in range(n_real):
        pts = rng.uniform(0.0, L_box, size=(N_sites, 2))
        if dos_type == "const":
            eps = rng.uniform(-1.0, 1.0, size=N_sites)
        elif dos_type == "coulomb_gap":
            eps_list = []
            while len(eps_list) < N_sites:
                cand = rng.uniform(-1.0, 1.0, size=N_sites * 2)
                prob = np.abs(cand) / (np.abs(cand) + Delta_C)
                eps_list.extend(cand[rng.uniform(0.0, 1.0, size=len(cand)) < prob].tolist())
            eps = np.array(eps_list[:N_sites])
        elif dos_type == "hard_gap":
            eps = rng.uniform(0.25, 1.0, size=N_sites) * rng.choice([-1.0, 1.0], size=N_sites)
        dx = pts[:, 0:1] - pts[:, 0:1].T
        dy = pts[:, 1:2] - pts[:, 1:2].T
        dist = np.sqrt(dx * dx + dy * dy)
        i_idx, j_idx = np.where((dist < cutoff_r * xi) & (dist > 0.0))
        mask = i_idx < j_idx
        i_idx, j_idx = i_idx[mask], j_idx[mask]
        rij = dist[i_idx, j_idx]
        eij = 0.5 * (np.abs(eps[i_idx]) + np.abs(eps[j_idx]) + np.abs(eps[i_idx] - eps[j_idx]))
        left = np.where(pts[:, 0] < 0.08 * L_box)[0]
        right = np.where(pts[:, 0] > 0.92 * L_box)[0]
        interior = np.setdiff1d(np.arange(N_sites), np.union1d(left, right))
        is_left = np.zeros(N_sites, dtype=bool)
        is_left[left] = True
        for it, T in enumerate(T_grid):
            ex = -2.0 * rij / xi - eij / T
            ex_shift = np.max(ex)
            g_edge = np.exp(np.maximum(ex - ex_shift, -700.0))
            rows = np.concatenate([i_idx, j_idx, i_idx, j_idx])
            cols = np.concatenate([j_idx, i_idx, i_idx, j_idx])
            vals = np.concatenate([-g_edge, -g_edge, g_edge, g_edge])
            Lap = sparse.csc_matrix((vals, (rows, cols)), shape=(N_sites, N_sites))
            A = Lap[interior, :][:, interior]
            zero_mask = A.diagonal() == 0.0
            if np.any(zero_mask):
                A = A + sparse.diags(zero_mask.astype(float), format="csc")
            rhs = -Lap[interior, :][:, left].sum(axis=1).A1
            V = np.zeros(N_sites)
            V[left] = 1.0
            V[interior] = spsolve(A, rhs)
            m1 = is_left[i_idx] & (~is_left[j_idx])
            m2 = is_left[j_idx] & (~is_left[i_idx])
            I_tot = np.sum(g_edge[m1] * (1.0 - V[j_idx[m1]])) + np.sum(g_edge[m2] * (1.0 - V[i_idx[m2]]))
            ln_G_all[r, it] = ex_shift + np.log(max(I_tot, 1e-300))
    return np.mean(ln_G_all, axis=0)


T_rrn = np.geomspace(0.012, 0.5, 24)
print("3C. Homogeneous 2D Miller-Abrahams Random Resistor Networks (N=550, 6 realizations):")
for dtype in ["const", "coulomb_gap", "hard_gap"]:
    lnG_r = solve_2d_miller_abrahams(25.0, 550, 1.2, T_rrn, dtype, Delta_C=0.4, cutoff_r=7.0, n_real=6, seed=2025)
    Ts_r, w_r, p_r, E_r, C_r, Q_r = transport_diagnostics(T_rrn, lnG_r)
    sl_r = slice(2, -2)
    assert np.max(p_r[sl_r]) < 1.0 and np.max(C_r[sl_r]) < 0.0 and np.max(Q_r[sl_r]) < 0.0
    print(f"    2D RRN ({dtype:11s}): w in [{np.min(w_r[sl_r]):.2f}, {np.max(w_r[sl_r]):.2f}], "
          f"p_eff in [{np.min(p_r[sl_r]):.3f}, {np.max(p_r[sl_r]):.3f}], "
          f"max C={np.max(C_r[sl_r]):.3f}, max Q={np.max(Q_r[sl_r]):.4f}")

# 3D. Theorem 3a: Thomson/Rayleigh-Tellegen + Bhatia-Davis bounded-gap bound on 16x16 Arrhenius grid
L_g = 16
N_g = L_g * L_g
edges_u, edges_v = [], []
for y in range(L_g):
    for x in range(L_g - 1):
        edges_u.append(y * L_g + x)
        edges_v.append(y * L_g + x + 1)
for y in range(L_g - 1):
    for x in range(L_g):
        edges_u.append(y * L_g + x)
        edges_v.append((y + 1) * L_g + x)
eu, ev = np.array(edges_u), np.array(edges_v)
left_g = np.array([y * L_g for y in range(L_g)])
right_g = np.array([y * L_g + L_g - 1 for y in range(L_g)])
int_g = np.setdiff1d(np.arange(N_g), np.union1d(left_g, right_g))
rng_g = np.random.default_rng(19)
E_grid = rng_g.uniform(0.2, 2.0, size=len(eu))
E_max_grid = float(np.max(E_grid))
b_grid = np.linspace(0.2, 8.0, 120)
ln_sg, E_ex_g, vE_g = np.zeros(len(b_grid)), np.zeros(len(b_grid)), np.zeros(len(b_grid))
for it, b in enumerate(b_grid):
    ex = -b * E_grid
    ex_m = np.max(ex)
    g = np.exp(np.maximum(ex - ex_m, -700.0))
    rows = np.concatenate([eu, ev, eu, ev])
    cols = np.concatenate([ev, eu, eu, ev])
    vals = np.concatenate([-g, -g, g, g])
    Lap = sparse.csc_matrix((vals, (rows, cols)), shape=(N_g, N_g))
    V = np.zeros(N_g)
    V[left_g] = 1.0
    V[int_g] = spsolve(Lap[int_g, :][:, int_g], -Lap[int_g, :][:, left_g].sum(axis=1).A1)
    P_e = g * (V[eu] - V[ev]) ** 2
    P_tot = np.sum(P_e)
    ln_sg[it] = ex_m + np.log(P_tot)
    w_e = P_e / P_tot
    mu_E = np.sum(w_e * E_grid)
    E_ex_g[it] = mu_E
    vE_g[it] = np.sum(w_e * (E_grid - mu_E) ** 2)
L1_g = np.gradient(ln_sg, b_grid, edge_order=2)
L2_g = -np.gradient(E_ex_g, b_grid, edge_order=2)
C_g = -(b_grid ** 2) * L2_g
C_var_g = (b_grid ** 2) * vE_g
C_bd_g = (b_grid ** 2) * E_ex_g * (E_max_grid - E_ex_g)
Q_g = C_g / ((b_grid * E_ex_g) ** 2)
sl_g = slice(3, -3)
assert np.max(np.abs(-L1_g[sl_g] - E_ex_g[sl_g])) < 1e-4
assert np.max(C_g[sl_g] - C_var_g[sl_g]) < 1e-4
assert np.max(C_g[sl_g] - C_bd_g[sl_g]) < 1e-4
assert np.max(E_ex_g[sl_g] * (1.0 + Q_g[sl_g])) <= E_max_grid + 1e-4
print(f"3D. Theorem 3a (16x16 2D Arrhenius grid, E_max={E_max_grid:.3f}): "
      f"max|E_fd-E_Joule|={np.max(np.abs(-L1_g[sl_g]-E_ex_g[sl_g])):.2e}, "
      f"max(C - b^2 Var)={np.max(C_g[sl_g]-C_var_g[sl_g]):+.2e} <= 0, "
      f"max E_act*(1+Q)={np.max(E_ex_g[sl_g]*(1+Q_g[sl_g])):.3f} <= E_max, max C={np.max(C_g[sl_g]):+.3f}.")

# 3E. Theorem 3b: Two-element series metal+Arrhenius R(beta) = R1 + B2*exp(E2*beta)
R1_imp, B2_imp, E2_imp = 1.0, 1e-6, 5.0
b_imp = np.linspace(0.5, 5.5, 500)
ln_s_imp = -np.log(R1_imp + B2_imp * np.exp(E2_imp * b_imp))
y_imp = -np.log(1.0 / R1_imp) - ln_s_imp
L1_i = np.gradient(ln_s_imp, b_imp, edge_order=2)
L2_i = np.gradient(L1_i, b_imp, edge_order=2)
Q_i = -L2_i / (L1_i ** 2)
Q_exact_i = 1.0 / (np.exp(y_imp) - 1.0)
E_imp_exact = E2_imp * (1.0 - np.exp(-y_imp))
mask_i = (y_imp > 0.5) & (y_imp < 12.0)
assert np.max(np.abs(Q_i[mask_i] - Q_exact_i[mask_i]) / Q_exact_i[mask_i]) < 5e-3
# Exact midpoint check (y = ln 2): C_mid = (E2*beta_mid)^2 / 4 >> 1!
b_mid_imp = np.log(R1_imp / B2_imp) / E2_imp
C_mid_imp = 0.25 * (E2_imp * b_mid_imp) ** 2
p_mid_imp = 1.0 + 0.5 * E2_imp * b_mid_imp
assert C_mid_imp > 40.0
# Exact Bhatia-Davis saturation E_act * (1 + Q_ser) == E2 everywhere
assert np.max(np.abs(E_imp_exact[mask_i] * (1.0 + Q_exact_i[mask_i]) - E2_imp)) < 1e-12
ratio_E_exact_1to6 = (1.0 - 1e-6) / (1.0 - 1e-1)
assert abs(ratio_E_exact_1to6 - 1.111110) < 1e-6 and ratio_E_exact_1to6 < 10.0 / 9.0
for Q1_test in [0.05, 0.25, 0.5, 0.99, 1.0]:
    q2_g = np.linspace(1e-4, 0.999, 120)[:, None]
    r_g = np.linspace(0.0, 3.0, 120)[None, :]
    Q_tot_g = (1.0 - q2_g) * (Q1_test - q2_g * (1.0 - r_g) ** 2) / ((1.0 - q2_g + q2_g * r_g) ** 2)
    assert np.max(Q_tot_g - Q1_test) <= 1e-12
print(f"3E. Theorem 3b (2-elem series R1+B2*e^(E2*b)): midpoint (y=ln2) has C_mid=(E2/T)^2/4={C_mid_imp:.2f} >> 1 "
      f"(p_eff={p_mid_imp:.2f}); saturates E_act*(1+Q)=E2 identically; Q_ser(y)=1/(e^y-1); 1->6 dec ratio={ratio_E_exact_1to6:.6f}.")

# 3F. Theorem 4 (Series-Arrhenius Obstruction / Counterexample — addressing Reviewer Request 1!)
# (i) Exact Bessel identity for mu=1: exp(B*x/(1-x)) = exp(-B) * [1 + int_0^inf sqrt(B/t) e^{-t} I1(2 sqrt(Bt)) e^{tx} dt]
B_obs = 4.45


def integrand_mu1(t, x, B):
    if t <= 0.0:
        return B
    z = 2.0 * np.sqrt(B * t)
    ex = -(1.0 - x) * t + z
    if ex < -700.0:
        return 0.0
    return np.sqrt(B / t) * np.exp(ex) * special.ive(1, z)


max_rel_mu1 = 0.0
for x_v in [0.10, 0.30, 0.50, 0.70, 0.85]:
    exact = np.exp(B_obs * x_v / (1.0 - x_v))
    val, _ = integrate.quad(integrand_mu1, 0.0, np.inf, args=(x_v, B_obs), limit=200, epsrel=1e-12)
    lhs = np.exp(-B_obs) * (1.0 + val)
    rel = abs(lhs - exact) / exact
    max_rel_mu1 = max(max_rel_mu1, rel)
    assert rel < 1e-12

# (ii) Generalized Wright identity for mu=1/2: exp(B/sqrt(1-x)) = 1 + int_0^inf rho_{1/2}(t) e^{tx} dt
B_half = 3.0
ks_w = np.arange(1, 250)
log_fg_w = special.gammaln(ks_w + 1.0) + special.gammaln(0.5 * ks_w)


def integrand_muhalf_u(u, x, B):
    if u <= 1e-15:
        return 2.0 * B / np.sqrt(np.pi)
    t = u * u
    lt = ks_w * np.log(B) + (ks_w - 1.0) * np.log(u) - log_fg_w - (1.0 - x) * t
    m = np.max(lt)
    if m < -700.0:
        return 0.0
    return 2.0 * np.exp(m) * np.sum(np.exp(lt - m))


max_rel_muhalf = 0.0
for x_v in [0.10, 0.30, 0.50, 0.70, 0.85]:
    exact = np.exp(B_half / np.sqrt(1.0 - x_v))
    val, _ = integrate.quad(integrand_muhalf_u, 0.0, 25.0, args=(x_v, B_half), limit=200, epsrel=1e-11)
    lhs = 1.0 + val
    rel = abs(lhs - exact) / exact
    max_rel_muhalf = max(max_rel_muhalf, rel)
    assert rel < 1e-11

# (iii) Explicit 60-element smooth (C^infty) finite series truncation on T/Tc in [1.39, 10.0] (x in [0.10, 0.72])
t_max_tr = 180.0
u_gl, w_gl = np.polynomial.legendre.leggauss(60)
t_nodes = 0.5 * t_max_tr * (u_gl + 1.0)
w_nodes = 0.5 * t_max_tr * w_gl
z_nodes = 2.0 * np.sqrt(B_obs * t_nodes)
R_weights = np.exp(-B_obs) * w_nodes * np.sqrt(B_obs / t_nodes) * np.exp(-t_nodes + z_nodes) * special.ive(1, z_nodes)
R_metal = np.exp(-B_obs)
assert np.all(R_weights > 0.0)

x_tr = np.linspace(0.10, 0.72, 200)
R_ex = np.exp(B_obs * x_tr / (1.0 - x_tr))
E_ex = B_obs / (1.0 - x_tr) ** 2
C_ex = 2.0 * B_obs * (x_tr ** 2) / (1.0 - x_tr) ** 3
w_ex = x_tr * E_ex
p_ex = 1.0 + C_ex / w_ex
Q_ex = C_ex / (w_ex ** 2)

terms_tr = R_weights[None, :] * np.exp(x_tr[:, None] * t_nodes[None, :])
R_tr = R_metal + np.sum(terms_tr, axis=1)
E_tr = np.sum(terms_tr * t_nodes[None, :], axis=1) / R_tr
C_tr = (x_tr ** 2) * (np.sum(terms_tr * (t_nodes[None, :] ** 2), axis=1) / R_tr - E_tr ** 2)
w_tr = x_tr * E_tr
p_tr = 1.0 + C_tr / w_tr
Q_tr = C_tr / (w_tr ** 2)

err_R = np.max(np.abs(R_tr / R_ex - 1.0))
err_C = np.max(np.abs(C_tr / C_ex - 1.0))
err_p = np.max(np.abs(p_tr / p_ex - 1.0))
err_Q = np.max(np.abs(Q_tr / Q_ex - 1.0))
assert err_R < 1e-5 and err_C < 2e-4 and err_p < 2e-4 and err_Q < 2e-4
assert np.max(E_tr * (1.0 + Q_tr)) <= t_max_tr + 1e-10
t_saddle = B_obs / (1.0 - 0.72) ** 2
y_tr_end = B_obs * 0.72 / (1.0 - 0.72)
assert abs(t_saddle - ((y_tr_end + B_obs) ** 2) / B_obs) < 1e-12
assert abs((-t_saddle + 2.0 * np.sqrt(B_obs * t_saddle) - B_obs) - (-(y_tr_end ** 2) / B_obs)) < 1e-12
w_at_saddle = R_weights[np.argmin(np.abs(t_nodes - t_saddle))]
print(f"3F. Theorem 4 (Exact Series-Arrhenius Obstruction):")
print(f"    Bessel identity (mu=1, B={B_obs}): max rel err = {max_rel_mu1:.2e} across x in [0.10, 0.85].")
print(f"    Wright identity (mu=1/2, B={B_half}): max rel err = {max_rel_muhalf:.2e} across x in [0.10, 0.85].")
print(f"    60-elem smooth truncation (E_max={t_max_tr:.0f} Tc) on T/Tc in [1.39, 10.0] (y<={y_tr_end:.2f}):")
print(f"      max rel errs: R={err_R:.2e}, C={err_C:.2e}, p_eff={err_p:.2e}, Q={err_Q:.2e};")
print(f"      at x=0.72: C={C_tr[-1]:.1f}, p_eff={p_tr[-1]:.2f}, Q={Q_tr[-1]:.4f} "
      f"(vs 2-elem Q_ser={1/(R_tr[-1]-1):.2e}); Bhatia-Davis max E*(1+Q)={np.max(E_tr*(1+Q_tr)):.2f} <= {t_max_tr:.0f};")
print(f"      saddle prefactor cost at t*=(y+B)^2/B={t_saddle:.1f}: R_j(t*)/R_hi={w_at_saddle:.2e} (min weight={np.min(R_weights):.2e}).")

# (iv) Verify that 60-element smooth series + parallel Mott floor reproduces the ENTIRE biphasic dipole too!
T_dip = np.linspace(0.75, 4.0, 500)  # in units of Tc = 1
x_dip = 1.0 / T_dip
# Exact VF + parallel Mott floor (floor at 10^-5 at T = 1.35 Tc)
sig_vf_dip = np.where(T_dip > 1.0 + 1e-4, np.exp(-B_obs / np.maximum(T_dip - 1.0, 1e-4)), 0.0)
sig_mott_dip = 1e-5 * np.exp((30.0 / 1.35) ** (1.0 / 3.0) - (30.0 / T_dip) ** (1.0 / 3.0))
# Truncated 60-elem series (valid on x <= 0.72, i.e., T >= 1.39; below 1.35 Mott floor dominates!)
# Use t_max = 260, N = 80 so it stays exact down to x = 0.78 (T = 1.28) well below floor crossover (~1.38)
u_g2, w_g2 = np.polynomial.legendre.leggauss(80)
t_n2 = 0.5 * 260.0 * (u_g2 + 1.0)
w_n2 = 0.5 * 260.0 * w_g2
z_n2 = 2.0 * np.sqrt(B_obs * t_n2)
R_w2 = np.exp(-B_obs) * w_n2 * np.sqrt(B_obs / t_n2) * np.exp(-t_n2 + z_n2) * special.ive(1, z_n2)
# Compute log(R_tr2) stably using logsumexp
log_terms_2 = np.log(R_w2)[None, :] + x_dip[:, None] * t_n2[None, :]
log_terms_all = np.column_stack([np.full(len(T_dip), -B_obs), log_terms_2])
m_lt = np.max(log_terms_all, axis=1)
ln_R_tr2 = m_lt + np.log(np.sum(np.exp(log_terms_all - m_lt[:, None]), axis=1))
sig_tr_dip = np.exp(-ln_R_tr2)

_, _, _, _, C_dip_vf, _ = transport_diagnostics(T_dip, np.log(sig_vf_dip + sig_mott_dip))
_, _, _, _, C_dip_tr, _ = transport_diagnostics(T_dip, np.log(sig_tr_dip + sig_mott_dip))
sl_d = slice(5, -5)
rel_cmax = abs(np.max(C_dip_tr[sl_d]) / np.max(C_dip_vf[sl_d]) - 1.0)
rel_cmin = abs(np.min(C_dip_tr[sl_d]) / np.min(C_dip_vf[sl_d]) - 1.0)
assert rel_cmax < 2e-3 and rel_cmin < 2e-3
print(f"    80-elem smooth series + Mott floor vs exact VF + Mott floor dipole:")
print(f"      C_max: VF={np.max(C_dip_vf[sl_d]):+.2f}, smooth-series={np.max(C_dip_tr[sl_d]):+.2f} (rel={rel_cmax:.2e});")
print(f"      C_min: VF={np.min(C_dip_vf[sl_d]):+.2f}, smooth-series={np.min(C_dip_tr[sl_d]):+.2f} (rel={rel_cmin:.2e}).")


# =============================================================================
# SECTION 4: Real-Data Audit of Ovadia et al. (2015) a:InO S1aHiR
#            + Clearly Labeled Synthetic Parametric Illustration
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 4: Ovadia et al. (2015) S1aHiR Real-Data Audit & Illustration")
print("=" * 74)

# 4A. Measured points extracted from vector graphics of Ovadia et al. (2015), arXiv:1406.7510
# Fig. 3(b) [and cross-checked independently against Fig. 2 to <1e-4 K and <0.002 decades]:
# First 6 points: binned continuous 2-terminal sweep (T in [0.11, 0.295] K);
# Last 7 points: all 7 discrete DC I-V scan points (T in [0.035, 0.100] K).
T_075 = np.array([
    0.29486, 0.25003, 0.19989, 0.16000, 0.13004, 0.10999,
    0.09999, 0.06009, 0.05007, 0.04400, 0.04011, 0.03800, 0.03496,
])
lg_075 = np.array([
    -4.5727, -4.5972, -4.6501, -4.7358, -4.8583, -5.0044,
    -5.1090, -6.5632, -7.7066, -8.7702, -9.8490, -10.3150, -11.2664,
])
ln_075 = lg_075 * np.log(10.0)
b_075 = 1.0 / T_075

# High-field Efros-Shklovskii control (B = 12 T, same sample S1aHiR, Fig. 3(b)):
T_12 = np.array([
    0.29492, 0.24990, 0.20002, 0.16006,
    0.09999, 0.05986, 0.04498, 0.04000, 0.03496, 0.02998,
])
lg_12 = np.array([
    -6.2857, -6.5563, -6.9716, -7.4280,
    -8.4703, -9.8425, -10.7551, -11.2427, -11.8577, -12.3733,
])
ln_12 = lg_12 * np.log(10.0)


def secant_convexity_mc(T_pts, ln_pts, i1, i2, i3, m_max=1.0, dT=0.001, dln=0.15, n_mc=50000, seed=7):
    """Fit-free global secant-convexity test for Theorems 1 & 2 (m_max=1).
    Convexity of L_tilde(beta) = ln(sigma * T^{m_max}) requires Delta_E_tilde = E23 - E12 <= 0.
    """
    rng = np.random.default_rng(seed)

    def calc(t1, t2, t3, l1, l2, l3):
        b1, b2, b3 = 1.0 / t1, 1.0 / t2, 1.0 / t3
        lt1, lt2, lt3 = l1 + m_max * np.log(t1), l2 + m_max * np.log(t2), l3 + m_max * np.log(t3)
        e12 = -(lt2 - lt1) / (b2 - b1)
        e23 = -(lt3 - lt2) / (b3 - b2)
        return e12, e23, e23 - e12

    e12, e23, diff = calc(T_pts[i1], T_pts[i2], T_pts[i3], ln_pts[i1], ln_pts[i2], ln_pts[i3])
    t1m = T_pts[i1] + rng.normal(0.0, dT, n_mc)
    t2m = T_pts[i2] + rng.normal(0.0, dT, n_mc)
    t3m = T_pts[i3] + rng.normal(0.0, dT, n_mc)
    l1m = ln_pts[i1] + rng.normal(0.0, dln, n_mc)
    l2m = ln_pts[i2] + rng.normal(0.0, dln, n_mc)
    l3m = ln_pts[i3] + rng.normal(0.0, dln, n_mc)
    _, _, dm = calc(t1m, t2m, t3m, l1m, l2m, l3m)
    sd = float(np.std(dm))
    return float(e12), float(e23), float(diff), sd, float(diff / sd)


print("4A. Fit-free global secant-convexity test on MEASURED S1aHiR points (Theorems 1 & 2, m_max=1):")
for dT_u, dln_u in [(0.0005, 0.05), (0.0010, 0.15)]:
    print(f"    Uncertainty model: dT={dT_u*1e3:.1f} mK, d(ln sigma)={dln_u:.2f}")
    e12, e23, d_w, s_w, z_w = secant_convexity_mc(T_075, ln_075, 0, 6, 10, 1.0, dT_u, dln_u)
    e12i, e23i, d_iv, s_iv, z_iv = secant_convexity_mc(T_075, ln_075, 6, 7, 10, 1.0, dT_u, dln_u)
    e12l, e23l, d_lo, s_lo, z_lo = secant_convexity_mc(T_075, ln_075, 7, 9, 12, 1.0, dT_u, dln_u)
    print(f"      B=0.75 T [0.295->0.100->0.040 K]: E12={e12:.3f}, E23={e23:.3f}, Delta={d_w:+.3f}+/-{s_w:.3f} K ({z_w:+.1f} sigma)")
    print(f"      B=0.75 T [0.100->0.060->0.040 K]: E12={e12i:.3f}, E23={e23i:.3f}, Delta={d_iv:+.3f}+/-{s_iv:.3f} K ({z_iv:+.1f} sigma)")
    print(f"      B=0.75 T [0.060->0.044->0.035 K]: E12={e12l:.3f}, E23={e23l:.3f}, Delta={d_lo:+.3f}+/-{s_lo:.3f} K ({z_lo:+.1f} sigma)")
    assert z_w > 7.0 and z_iv > 3.0 and abs(z_lo) < 2.0

e12c, e23c, d_c, s_c, z_c = secant_convexity_mc(T_12, ln_12, 0, 4, 7, 1.0, 0.001, 0.15)
assert z_c < -7.0
print(f"    Control B=12 T [0.295->0.100->0.040 K, dT=1 mK, dln=0.15]: "
      f"E12={e12c:.3f}, E23={e23c:.3f}, Delta={d_c:+.3f}+/-{s_c:.3f} K ({z_c:+.1f} sigma, PASSES Thm 1-2).")

# 3-point local quadratic uncertainty check on discrete I-V points (confirming no resolved biphasic reversal)
rng_loc = np.random.default_rng(42)
print("\n    3-point local finite-difference curvature on low-T I-V points (dT=0.5 mK, dln=0.05):")
for idx_pt in [7, 8, 9, 10, 11]:
    b3 = b_075[idx_pt - 1:idx_pt + 2]
    L3 = ln_075[idx_pt - 1:idx_pt + 2]
    h1, h2 = b3[1] - b3[0], b3[2] - b3[1]
    L2 = 2.0 * ((L3[2] - L3[1]) / h2 - (L3[1] - L3[0]) / h1) / (h1 + h2)
    C_loc = -(b3[1] ** 2) * L2
    T3_mc = T_075[idx_pt - 1:idx_pt + 2][None, :] + rng_loc.normal(0.0, 0.0005, (20000, 3))
    b3_mc = 1.0 / T3_mc
    L3_mc = L3[None, :] + rng_loc.normal(0.0, 0.05, (20000, 3))
    h1m, h2m = b3_mc[:, 1] - b3_mc[:, 0], b3_mc[:, 2] - b3_mc[:, 1]
    L2m = 2.0 * ((L3_mc[:, 2] - L3_mc[:, 1]) / h2m - (L3_mc[:, 1] - L3_mc[:, 0]) / h1m) / (h1m + h2m)
    Cm = -(b3_mc[:, 1] ** 2) * L2m
    C_med = float(np.median(Cm))
    C_iqr = float(0.5 * (np.percentile(Cm, 84.13) - np.percentile(Cm, 15.87)))
    print(f"      T={T_075[idx_pt]:.4f} K: C_loc={C_loc:+7.1f} (MC median={C_med:+7.1f}, 68% half-width={C_iqr:6.1f})")
    if idx_pt >= 9:
        # At 44, 40, 38 mK, uncertainty is comparable to or exceeds |C_loc|: no resolved dipole!
        assert C_iqr > 0.5 * abs(C_loc)

# Head-to-head fits on ALL 13 measured B=0.75 T points (6.7 decades, 0.035-0.295 K)
print("\n    Head-to-head fits across ALL 13 measured S1aHiR B=0.75 T points (0.035-0.295 K, 6.7 decades):")
models = [
    ("2D Mott VRH (2p)", lambda T, a, TM: a - (TM / T) ** (1.0 / 3.0), [-5.0, 10.0], ([-np.inf, 0], [np.inf, np.inf])),
    ("Efros-Shklovskii VRH (2p)", lambda T, a, TES: a - (TES / T) ** 0.5, [-5.0, 10.0], ([-np.inf, 0], [np.inf, np.inf])),
    ("Single Arrhenius (2p)", lambda T, a, Ea: a - Ea / T, [-8.0, 0.6], ([-np.inf, 0], [np.inf, np.inf])),
    ("Vogel-Fulcher (3p, all 13 pts)", lambda T, a, T0, Ts: a - T0 / (T - Ts), [-9.5, 0.2, 0.02], ([-np.inf, 0, 0], [np.inf, 5, 0.034])),
    ("2-elem Series R1+R2*e^(E2/T) (3p)", lambda T, r1, r2, e2: -np.log(np.exp(r1) + np.exp(r2 + e2 / T)), [10.5, 0.5, 0.9], ([-np.inf, -np.inf, 0], [np.inf, np.inf, 10])),
    ("2-elem Series R1*e^(E1/T)+R2*e^(E2/T) (4p)", lambda T, r1, e1, r2, e2: -np.log(np.exp(r1 + e1 / T) + np.exp(r2 + e2 / T)), [10.0, 0.1, 0.0, 0.9], ([-np.inf, 0, -np.inf, 0], [np.inf, 5, np.inf, 10])),
]
rms_map = {}
for name, fn, p0, bnds in models:
    popt, _ = optimize.curve_fit(fn, T_075, ln_075, p0=p0, bounds=bnds, maxfev=50000)
    res_dec = (ln_075 - fn(T_075, *popt)) / np.log(10.0)
    rms_d = float(np.sqrt(np.mean(res_dec ** 2)))
    max_d = float(np.max(np.abs(res_dec)))
    rms_map[name] = (rms_d, max_d, popt)
    print(f"      {name:44s}: RMS={rms_d:.4f} dec, max={max_d:.4f} dec")

# Verify smooth 2-element series models beat 3p Vogel-Fulcher across all 13 points!
assert rms_map["2-elem Series R1+R2*e^(E2/T) (3p)"][0] < rms_map["Vogel-Fulcher (3p, all 13 pts)"][0]
assert rms_map["2-elem Series R1*e^(E1/T)+R2*e^(E2/T) (4p)"][0] < 0.06
p_s3 = rms_map["2-elem Series R1+R2*e^(E2/T) (3p)"][2]
p_s4 = rms_map["2-elem Series R1*e^(E1/T)+R2*e^(E2/T) (4p)"][2]
print(f"      3p series params: R1={np.exp(p_s3[0]):.2e} Ohm, R2={np.exp(p_s3[1]):.3f} Ohm, E2={p_s3[2]:.4f} K")
print(f"      4p series params: R1={np.exp(p_s4[0]):.2e} Ohm (E1={p_s4[1]:.4f} K), R2={np.exp(p_s4[2]):.3f} Ohm (E2={p_s4[3]:.4f} K)")

# 4B. SYNTHETIC / PARAMETRIC ILLUSTRATION ONLY (using Ovadia Eq. 2 parameters + hypothetical Mott floor)
print("\n4B. SYNTHETIC parametric illustration (NOT an experimental test of S1aHiR):")
T0_syn, Tstar_syn = 0.138, 0.031
sig0_syn = 1.3e-10 * np.exp(T0_syn / (0.042 - Tstar_syn))
T_syn = np.linspace(0.025, 0.120, 500)
sig_vf_syn = np.where(T_syn > Tstar_syn + 1e-4, sig0_syn * np.exp(-T0_syn / np.maximum(T_syn - Tstar_syn, 1e-4)), 0.0)
sig_fl_syn = 1.0e-10 * np.exp((1.0 / 0.040) ** (1.0 / 3.0) - (1.0 / T_syn) ** (1.0 / 3.0))
Ts_s, w_s, p_s, E_s, C_s, Q_s = transport_diagnostics(T_syn, np.log(sig_vf_syn + sig_fl_syn))
sl_s = slice(5, -5)
ic_s = np.nanargmax(C_s[sl_s]) + 5
im_s = np.nanargmin(C_s[sl_s]) + 5
ip_s = np.nanargmax(p_s[sl_s]) + 5
p_low_s = p_s[np.argmin(np.abs(Ts_s - 0.028))]
assert C_s[ic_s] > 80.0 and C_s[im_s] < -400.0 and abs(p_low_s - 1.0 / 3.0) < 0.01
print(f"    Synthetic Eq.2 (T0={T0_syn} K, T*={Tstar_syn} K, sig0={sig0_syn:.2e} S) + hypothetical 2D Mott floor (1e-10 S at 40 mK):")
print(f"      max p_eff={p_s[ip_s]:.2f} (T={Ts_s[ip_s]:.4f} K), max C={C_s[ic_s]:+.1f} (T={Ts_s[ic_s]:.4f} K), "
      f"min C={C_s[im_s]:+.1f} (T={Ts_s[im_s]:.4f} K), p_eff(28 mK)={p_low_s:.3f}.")

print("\n" + "=" * 74)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 74)
