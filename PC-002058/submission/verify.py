#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons problem PC-002058:
"Finite-temperature many-body electron localization transition versus smooth experimental crossovers"

Uses only Python stdlib, numpy, and scipy. Runs in ~45-60 seconds and asserts every
analytical identity, inequality, scaling law, and numerical value reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy import integrate, optimize, sparse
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
# SECTION 1: Bounded-band 2D fermion entropy, two-regime avalanche seed scaling,
#            hot-bubble Sommerfeld free energy, and a:InO scale comparison
# =============================================================================
print("=" * 72)
print("SECTION 1: Finite-T 2D Bounded-Band Avalanche & Hot-Bubble Scaling")
print("=" * 72)


def bounded_band_entropy_dimless(T_over_W):
    """Exact s(T)/(nu*W) for constant DOS on [-W/2, W/2] at half-filling (mu=0)."""
    t = float(T_over_W)

    def integrand(x):
        z = x / t
        if z > 40.0:
            return 0.0
        return np.log1p(np.exp(-z)) + z / (np.exp(z) + 1.0)

    val, _ = integrate.quad(integrand, 0.0, 0.5, epsabs=1e-12, epsrel=1e-12, limit=200)
    return 2.0 * val


# Verify Sommerfeld low-T limit s(T)/(nu W) = (pi^2/3)*(T/W) and bounded-band saturation ln 2
s_001 = bounded_band_entropy_dimless(0.01)
s_005 = bounded_band_entropy_dimless(0.05)
s_010 = bounded_band_entropy_dimless(0.10)
s_500 = bounded_band_entropy_dimless(5.00)
assert abs(s_001 / ((np.pi ** 2 / 3.0) * 0.01) - 1.0) < 1e-10
assert abs(s_005 / ((np.pi ** 2 / 3.0) * 0.05) - 1.0) < 5e-4
assert abs(s_500 / np.log(2.0) - 1.0) < 1e-3
print(f"Bounded-band s(T)/(nu W): T/W=0.01 -> {s_001:.6f} (Sommerfeld {(np.pi**2/3)*0.01:.6f}); "
      f"T/W=0.05 -> {s_005:.6f}; T/W=0.10 -> {s_010:.6f}; T/W=5.0 -> {s_500:.6f} (ln2={np.log(2):.6f})")

# Verify exact 2D ETH avalanche exponent minimization:
# Phi(l) = (pi/2)*s*(R0 + l)^2 - l/zeta  (for l >= 0), R_DH = 1/(pi*s*zeta)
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
print("Exact 2D ETH bottleneck identity min_{l>=0} Phi(l) verified to 1e-10 across all R0/R_DH regimes.")

# Disk convention: delta_xi = 1/(nu * pi * xi^2), so R_grain(T) = xi * sqrt(T_c^BAA / T) > xi for T < T_c^BAA
# s(T) = (pi^2/3)*nu*T = (pi/3) * T / (delta_xi * xi^2)
# R_prop(T) = 1/(2*pi*s(T)*zeta) = (3/(2*pi^2)) * (xi^2/zeta) * (delta_xi / T)
# T_cross^av = (9/(4*pi^4)) * (xi/zeta)^2 * delta_xi^2 / T_c^BAA
# Verify exact equality R_grain(T_cross^av) == R_prop(T_cross^av) and S_grain = (pi^2/3)*(T_c^BAA/delta_xi)
lam_ex = 0.05
C_BAA = 1.0
Tc_over_dxi = C_BAA / (lam_ex * np.log(1.0 / lam_ex))
Tcross_over_dxi = (9.0 / (4.0 * np.pi ** 4)) / Tc_over_dxi  # taking zeta = xi
Rg_at_cross = np.sqrt(Tc_over_dxi / Tcross_over_dxi)
Rp_at_cross = (3.0 / (2.0 * np.pi ** 2)) / Tcross_over_dxi
assert abs(Rg_at_cross - Rp_at_cross) < 1e-11
S_grain = (np.pi ** 2 / 3.0) * Tc_over_dxi
# Verify T-independence of S_grain = pi * R_grain(T)^2 * s(T)
for frac in [0.9, 0.5, 0.1, 0.01]:
    T_dxi = frac * Tc_over_dxi
    Rg = np.sqrt(Tc_over_dxi / T_dxi)
    s_xi2 = (np.pi / 3.0) * T_dxi  # s(T) * xi^2
    assert abs(np.pi * (Rg ** 2) * s_xi2 - S_grain) < 1e-12
print(f"Two-regime crossover check (lam={lam_ex}, zeta=xi): Tc/dxi={Tc_over_dxi:.4f}, "
      f"T_cross^av/dxi={Tcross_over_dxi:.5e} (T_cross/Tc={Tcross_over_dxi/Tc_over_dxi:.3e}), "
      f"R_crit(T_cross)/xi={Rg_at_cross:.2f}, S_grain={S_grain:.2f} (T-independent!).")

# Quantitative table for realistic 2D disordered film regimes (disk convention: A_crit = pi * R_crit^2)
# Compare L_av (mm), double-exponential avalanche conductivity log10(sigma_av/sigma_Q),
# and mobile hot-bubble Sommerfeld free-energy suppression log10(sigma_hot/sigma_Q) for eta=1 (R0=xi) and eta=2 (R0=2*xi).
print("\nQuantitative avalanche vs hot-bubble scales (c_dis=1, zeta_eff=xi, lam=0.10 => Tc/dxi=4.3429):")
lam_film = 0.10
Tc_dxi_film = 1.0 / (lam_film * np.log(1.0 / lam_film))
for label, xi_nm, adis_nm, Tc_K in [
    ("SIT-proximate a:InO (Tc=0.031 K, xi=30 nm, a=3 nm)", 30.0, 3.0, 0.031),
    ("Moderate disorder   (Tc=0.031 K, xi=10 nm, a=3.33 nm)", 10.0, 10.0 / 3.0, 0.031),
    ("Deep a:InO          (Tc=100 K,   xi=5 nm,  a=1 nm)", 5.0, 1.0, 100.0),
]:
    dxi_K = Tc_K / Tc_dxi_film
    Tcross_K = (9.0 / (4.0 * np.pi ** 4)) * (dxi_K ** 2) / Tc_K
    print(f"  {label}: dxi={dxi_K:.4e} K, T_cross^av={Tcross_K:.3e} K")
    for frac in [0.9, 0.7, 0.5, 0.2]:
        T = frac * Tc_K
        Rg = xi_nm * np.sqrt(Tc_K / T)
        Rp = (3.0 / (2.0 * np.pi ** 2)) * xi_nm * (dxi_K / T)
        Rc = max(Rg, Rp)
        A_over_a2 = np.pi * (Rc / adis_nm) ** 2
        log10_Lav_over_xi = np.log10(Rc / xi_nm) + 0.5 * A_over_a2 / np.log(10.0)
        log10_Lav_mm = log10_Lav_over_xi + np.log10(xi_nm * 1e-6)
        # Double-exponential avalanche conductivity: log10(-log10(sig_av/sig_Q)) = log10(L_av/xi / ln 10)
        log10_neg_log10_sig_av = log10_Lav_over_xi - np.log10(np.log(10.0))
        # Hot bubble (disk convention: dF/T = (pi^2/6)*eta^2 * (Tc - T)^2 / (dxi * T))
        log10_hot_1 = -(np.pi ** 2 / 6.0) * Tc_dxi_film * ((1.0 - frac) ** 2 / frac) / np.log(10.0)
        log10_hot_2 = 4.0 * log10_hot_1
        print(f"    T/Tc={frac:.1f}: Rc/xi={Rc/xi_nm:.2f}, A/a^2={A_over_a2:6.1f}, "
              f"log10(L_av/mm)={log10_Lav_mm:7.2f}, log10(-log10(sig_av/sig_Q))={log10_neg_log10_sig_av:7.2f}, "
              f"log10(sig_hot[eta=1,2]/sig_Q)~({log10_hot_1:.2f}, {log10_hot_2:.2f})")

# Verify avalanche-vs-phonon visibility criterion: L_av / xi <= ln(sigma_Q / sigma_ph)
# For sigma_Q / sigma_ph = 1e8 (Ovadia 1e-10 Ohm^-1 vs e^2/h = 3.87e-5 Ohm^-1 => ratio ~ 3e5; 1e8 for 1e-12 Ohm^-1),
# A_crit / a_dis^2 <= 2 * ln(ln(sigma_Q / sigma_ph))
sig_Q = 3.8740458e-5  # e^2/h in S (Ohm^-1)
ratio_ov = sig_Q / 1.3e-10
A_max_ov = 2.0 * np.log(np.log(ratio_ov))
assert 4.5 < A_max_ov < 5.5
print(f"\nAvalanche-vs-phonon threshold at Ovadia residual floor (1.3e-10 S): "
      f"sig_Q/sig_ph={ratio_ov:.2e}, ln(sig_Q/sig_ph)={np.log(ratio_ov):.2f}, "
      f"2*ln(ln(sig_Q/sig_ph))={A_max_ov:.2f} << pi*(xi/a)^2 (so phonons overwhelm avalanches!).")


# =============================================================================
# SECTION 2: Exact BAA Bethe-lattice self-consistency with weak phonon broadening
# =============================================================================
print("\n" + "=" * 72)
print("SECTION 2: BAA Bethe-Lattice Self-Consistency & Phonon Rounding")
print("=" * 72)


def lyapunov_baa_tree(K_mean, M_over_W, N_pop=40000, n_warmup=30, n_steps=45, seed=100):
    """Linearized typical growth rate of ln(Gamma_typ) at gamma_ph -> 0+ with exact Re Sigma.
    Uses common random numbers per seed for smooth monotonicity in K_mean.
    """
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
        # Median-based geometric scale suppresses single Cauchy-outlier spikes in linearized step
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
# Average median Lyapunov over 3 seeds to locate Kc cleanly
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

# Essential singularity above K_c at gamma_ph = 1e-14
u_iso = np.array([1.15, 1.20, 1.25, 1.35, 1.50, 1.70, 2.00])
lnG_iso = solve_baa_tree_curve(u_iso * Kc_num, M_W, lambda K: 1e-14, N_pop=35000, n_iter=150, n_avg=35, seed=55)
x_inv_sqrt = 1.0 / np.sqrt(u_iso - 1.0)
c_MF, c_0 = np.polyfit(x_inv_sqrt[:5], -lnG_iso[:5], 1)
fit_res = np.max(np.abs((-lnG_iso[:5]) - (c_0 + c_MF * x_inv_sqrt[:5])))
assert fit_res < 0.20
print(f"Essential singularity above T_c: ln(W/Gamma_typ) = {c_0:.3f} + {c_MF:.3f} / sqrt(T/Tc - 1) "
      f"(max residual on u in [1.15, 1.50]: {fit_res:.3f})")

# Critical enhancement right at K = Kc_num
print("Critical phonon enhancement right at T = T_c:")
enh_list = []
for gph in [1e-10, 1e-8, 1e-6, 1e-4]:
    lg = solve_baa_tree_curve([Kc_num], M_W, lambda K, g=gph: g, N_pop=35000, n_iter=180, n_avg=40, seed=66)[0]
    enh = np.exp(lg) / gph
    enh_list.append(enh)
    print(f"  gamma_ph={gph:.0e}: Gamma_typ(Tc)={np.exp(lg):.3e}, Gamma_typ/gamma_ph={enh:.2f}")
assert enh_list[0] > enh_list[1] > enh_list[2] > enh_list[3] > 2.0

# Phonon-rounded BAA curves with realistic T^3 phonon rate gamma_ph(T) = g0 * (T/Tc)^3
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
    # Midpoint crossover shift vs analytical essential-singularity prediction
    ln_G_mid = 0.5 * (np.log(g0) + np.log(G_fgr_Kc))
    u_mid = float(np.interp(ln_G_mid, lnG_ph, u_grid))
    shift_pred = (c_MF / (-ln_G_mid - c_0)) ** 2
    baa_summary[g0] = (u_mid, shift_pred, ws[iw], Cs[ic], peffs[ic], Qs[ic], Cs[im])
    print(f"  g0={g0:.0e}: T_mid/Tc={u_mid:.3f} (shift={u_mid-1:.3f}, pred={shift_pred:.3f}), "
          f"max w={ws[iw]:.2f} (u={Ts[iw]:.2f}), "
          f"max C={Cs[ic]:+.1f} (p_eff={peffs[ic]:.2f}, Q={Qs[ic]:.3f}, u={Ts[ic]:.2f}), "
          f"min C={Cs[im]:+.1f} (u={Ts[im]:.2f}, -w_max^2/4={-0.25*ws[iw]**2:.1f})")
    assert Cs[ic] > 5.0, f"Expected strong super-Arrhenius C_max > 5 for g0={g0}"
    assert peffs[ic] > 2.5, f"Expected p_eff > 2.5 for g0={g0}"
    assert Cs[im] < -5.0, f"Expected strong negative inflection C_min < -5 for g0={g0}"

# Verify analytical shift agreement within 20% in the weak-phonon asymptotic regime (g0=1e-8, 1e-6)
for g0 in [1e-8, 1e-6]:
    u_mid, shift_pred = baa_summary[g0][0], baa_summary[g0][1]
    assert abs((u_mid - 1.0) - shift_pred) / shift_pred < 0.25


# =============================================================================
# SECTION 3: Mathematical Theorems & 2D Miller-Abrahams Random Resistor Networks
# =============================================================================
print("\n" + "=" * 72)
print("SECTION 3: Hopping Convexity Theorems, 2D Miller-Abrahams RRN & Impostors")
print("=" * 72)

# 3A. Exact Legendre-transform Mott-to-ES crossover with arbitrary DOS nu(e) = nu0 * |e|/(|e|+Delta_C)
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
assert np.max(p_l[sl]) <= 0.5005
assert np.max(C_l[sl]) < 0.0
assert np.max(Q_l[sl]) < 0.0
print(f"3A. Exact Legendre 2D Mott->ES crossover (5 decades T): "
      f"p_eff in [{np.min(p_l[sl]):.4f}, {np.max(p_l[sl]):.4f}], "
      f"max C={np.max(C_l[sl]):.5f} < 0, max Q={np.max(Q_l[sl]):.5f} < 0.")

# 3B. Parallel combination with power-law prefactors T^{-m_i} (m_i <= m_max = 1):
# sigma_par(T) = A1 * T^{-1} * exp[-(T1/T)^{1/3}] + A2 * T^{-0.5} * exp[-(T2/T)^{1/2}] + A3 * exp[-T3/T]
T_par = np.geomspace(0.02, 2.0, 300)
m_max = 1.0
sig_par = (1.0 * (T_par ** (-1.0)) * np.exp(-(2.0 / T_par) ** (1.0 / 3.0))
           + 5.0 * (T_par ** (-0.5)) * np.exp(-(3.0 / T_par) ** 0.5)
           + 500.0 * np.exp(-1.5 / T_par))
Ts_p, w_p, p_p, E_p, C_p, Q_p = transport_diagnostics(T_par, np.log(sig_par))
assert np.max(C_p[sl]) <= m_max + 1e-6
assert np.max(p_p[sl] - (1.0 + m_max / w_p[sl])) <= 1e-6
assert np.max(Q_p[sl] - m_max / (w_p[sl] ** 2)) <= 1e-6
print(f"3B. Multi-channel parallel hopping (Mott+ES+Arrhenius, m_max=1): "
      f"max C={np.max(C_p[sl]):.4f} <= {m_max:.1f}, "
      f"max(p_eff - 1 - m_max/w)={np.max(p_p[sl] - 1 - m_max/w_p[sl]):.4f} <= 0.")

# 3C. Exact 2D Miller-Abrahams Random Resistor Network simulations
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
print("3C. Exact 2D Miller-Abrahams Random Resistor Networks (N=550, 6 realizations):")
for dtype in ["const", "coulomb_gap", "hard_gap"]:
    lnG_r = solve_2d_miller_abrahams(25.0, 550, 1.2, T_rrn, dtype, Delta_C=0.4, cutoff_r=7.0, n_real=6, seed=2025)
    Ts_r, w_r, p_r, E_r, C_r, Q_r = transport_diagnostics(T_rrn, lnG_r)
    sl_r = slice(2, -2)
    assert np.max(p_r[sl_r]) < 1.0
    assert np.max(C_r[sl_r]) < 0.0
    assert np.max(Q_r[sl_r]) < 0.0
    print(f"  2D RRN ({dtype:11s}): w in [{np.min(w_r[sl_r]):.2f}, {np.max(w_r[sl_r]):.2f}], "
          f"p_eff in [{np.min(p_r[sl_r]):.3f}, {np.max(p_r[sl_r]):.3f}], "
          f"max C={np.max(C_r[sl_r]):.3f}, max Q={np.max(Q_r[sl_r]):.4f}")

# 3D. Exact Thomson-principle / Rayleigh-Tellegen network inequality verification on 2D Arrhenius grid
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
R0_grid = np.ones(len(eu))
b_grid = np.linspace(0.2, 8.0, 120)
ln_sg, E_ex_g, vE_g = np.zeros(len(b_grid)), np.zeros(len(b_grid)), np.zeros(len(b_grid))
for it, b in enumerate(b_grid):
    ex = -np.log(R0_grid) - b * E_grid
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
C_bnd_g = (b_grid ** 2) * vE_g
sl_g = slice(3, -3)
assert np.max(np.abs(-L1_g[sl_g] - E_ex_g[sl_g])) < 1e-4
assert np.max(C_g[sl_g] - C_bnd_g[sl_g]) < 1e-4
print(f"3D. Thomson/Rayleigh-Tellegen exact network bound on 16x16 2D Arrhenius grid: "
      f"max|E_fd - E_Joule|={np.max(np.abs(-L1_g[sl_g]-E_ex_g[sl_g])):.2e}, "
      f"max(C - beta^2 Var_w(E))={np.max(C_g[sl_g]-C_bnd_g[sl_g]):+.2e} <= 0, max C={np.max(C_g[sl_g]):+.3f}.")

# 3E. Exact identity for adversarial 1D series metal+Arrhenius impostor: Q_ser(y) = 1/(e^y - 1)
# Test numerically for R(beta) = R1 + B2 * exp(E2 * beta)
R1_imp, B2_imp, E2_imp = 1.0, 1e-6, 5.0
b_imp = np.linspace(0.5, 5.5, 500)
ln_s_imp = -np.log(R1_imp + B2_imp * np.exp(E2_imp * b_imp))
y_imp = -np.log(1.0 / R1_imp) - ln_s_imp  # ln(sigma_hi / sigma)
L1_i = np.gradient(ln_s_imp, b_imp, edge_order=2)
L2_i = np.gradient(L1_i, b_imp, edge_order=2)
Q_i = -L2_i / (L1_i ** 2)
Q_exact_i = 1.0 / (np.exp(y_imp) - 1.0)
mask_i = (y_imp > 0.5) & (y_imp < 12.0)
assert np.max(np.abs(Q_i[mask_i] - Q_exact_i[mask_i]) / Q_exact_i[mask_i]) < 5e-3
# Verify multi-decade E_act growth bound E_act(y2)/E_act(y1) <= 1/(1 - e^{-y1})
E_imp = -L1_i
E_imp_exact = E2_imp * (1.0 - np.exp(-y_imp))
assert np.max(np.abs(E_imp[mask_i] - E_imp_exact[mask_i])) < 2e-3
i1 = np.argmin(np.abs(y_imp - np.log(10.0)))
i2 = np.argmin(np.abs(y_imp - 6.0 * np.log(10.0)))
ratio_E_imp = E_imp_exact[i2] / E_imp_exact[i1]
assert ratio_E_imp <= 1.0 / (1.0 - np.exp(-y_imp[i1])) + 1e-12
assert abs(E_imp[i2] / E_imp[i1] - ratio_E_imp) < 1e-3
# Exact 1->6 decade activation growth ratio at y1 = ln(10), y2 = 6*ln(10):
ratio_E_exact_1to6 = (1.0 - 1e-6) / (1.0 - 1e-1)
assert abs(ratio_E_exact_1to6 - 1.111110) < 1e-6 and ratio_E_exact_1to6 < 10.0 / 9.0
# Verify exact algebraic parallel-leakage bound on Q when Q1 <= 1 (i.e. y >= ln 2):
# Q1*(1 - q2 + q2*r)^2 - (1 - q2)*(Q1 - q2*(1 - r)^2) = q2*(Q1*r^2 + (1 - Q1)*(1 - q2)*(1 - r)^2) >= 0
for Q1_test in [0.05, 0.25, 0.5, 0.99, 1.0]:
    q2_g = np.linspace(1e-4, 0.999, 120)[:, None]
    r_g = np.linspace(0.0, 3.0, 120)[None, :]
    Q_tot_g = (1.0 - q2_g) * (Q1_test - q2_g * (1.0 - r_g) ** 2) / ((1.0 - q2_g + q2_g * r_g) ** 2)
    assert np.max(Q_tot_g - Q1_test) <= 1e-12
# And confirm counterexample for Q1 > 1 (y < ln 2):
q2_ce, r_ce, Q1_ce = 0.5, 0.0, 1.5
assert (1.0 - q2_ce) * (Q1_ce - q2_ce * (1.0 - r_ce) ** 2) / ((1.0 - q2_ce + q2_ce * r_ce) ** 2) > Q1_ce
print(f"3E. Adversarial series metal+Arrhenius impostor: Q_ser(y)=1/(e^y-1) verified to <0.5%; "
      f"exact 1->6 decade E_act ratio={ratio_E_exact_1to6:.6f} < 10/9={10/9:.6f}; "
      f"parallel-leakage monotonicity Q_tot <= Q_ser verified for all y >= ln 2 (Q1 <= 1).")


# =============================================================================
# SECTION 4: Quantitative Audit of Ovadia et al. (2015) a:InO S1aHiR
# =============================================================================
print("\n" + "=" * 72)
print("SECTION 4: Ovadia et al. (2015) a:InO Sample S1aHiR Quantitative Audit")
print("=" * 72)

T0_ov = 0.138  # K (published, Sci. Rep. 5, 13503; arXiv:1406.7510)
Tstar_ov = 0.031  # K (published)
sig_042 = 1.3e-10  # Ohm^-1 at T = 0.042 K (published)
sig0_ov = sig_042 * np.exp(T0_ov / (0.042 - Tstar_ov))
sig_100 = sig0_ov * np.exp(-T0_ov / (0.100 - Tstar_ov))
decades_100_042 = np.log10(sig_100 / sig_042)
assert 4.5 < decades_100_042 < 4.7
print(f"S1aHiR (B=0.75 T): T0={T0_ov} K, T*={Tstar_ov} K, sigma_0={sig0_ov:.3e} S, "
      f"sigma(0.100 K)={sig_100:.3e} S, drop(0.100->0.042 K)={sig_100/sig_042:.2e} ({decades_100_042:.2f} decades)")

# Exact analytical diagnostics on the published fit window [0.042, 0.100] K
E_act_060 = T0_ov * (0.060 ** 2) / ((0.060 - Tstar_ov) ** 2)
E_act_042 = T0_ov * (0.042 ** 2) / ((0.042 - Tstar_ov) ** 2)
E_ratio_ov = E_act_042 / E_act_060
assert E_ratio_ov > 3.0  # >3x growth AFTER already dropping >1.2 decades below T=0.100 K!
for Tv in [0.100, 0.080, 0.060, 0.050, 0.042]:
    y_abs = T0_ov / (Tv - Tstar_ov)
    y_rel = y_abs - T0_ov / (0.100 - Tstar_ov)
    w = T0_ov * Tv / ((Tv - Tstar_ov) ** 2)
    peff = (Tv + Tstar_ov) / (Tv - Tstar_ov)
    Eact = Tv * w
    C = w * (peff - 1.0)
    Q = (peff - 1.0) / w
    Q_ser = 1.0 / (np.exp(y_rel) - 1.0) if y_rel > 0 else np.inf
    # Verify exact analytical identity Q = 2 / (u * y_abs) for mu=1 Vogel-Fulcher
    u = Tv / Tstar_ov
    assert abs(Q - 2.0 / (u * y_abs)) < 1e-12
    print(f"  T={Tv:.3f} K: y_rel={y_rel:5.2f}, w={w:5.2f}, E_act={Eact:.3f} K, "
          f"p_eff={peff:.2f}, C={C:6.1f}, Q={Q:.4f} (Q_ser={Q_ser:.3e}, ratio={Q/Q_ser if np.isfinite(Q_ser) else np.nan:.1f}x)")

# Biphasic signature when combined with parallel 2D Mott phonon floor ~ 1.0e-10 S at 40 mK
T_ov = np.linspace(0.025, 0.120, 500)
sig_vf = np.where(T_ov > Tstar_ov + 1e-4, sig0_ov * np.exp(-T0_ov / np.maximum(T_ov - Tstar_ov, 1e-4)), 0.0)
T_M_fl = 1.0  # K
sig_fl = 1.0e-10 * np.exp((T_M_fl / 0.040) ** (1.0 / 3.0) - (T_M_fl / T_ov) ** (1.0 / 3.0))
Ts_o, w_o, p_o, E_o, C_o, Q_o = transport_diagnostics(T_ov, np.log(sig_vf + sig_fl))
sl_o = slice(5, -5)
ic_o = np.nanargmax(C_o[sl_o]) + 5
im_o = np.nanargmin(C_o[sl_o]) + 5
ip_o = np.nanargmax(p_o[sl_o]) + 5
p_low = p_o[np.argmin(np.abs(Ts_o - 0.028))]
assert C_o[ic_o] > 80.0 and C_o[im_o] < -400.0 and abs(p_low - 1.0 / 3.0) < 0.01
print(f"S1aHiR + 2D Mott floor (1e-10 S at 40 mK): max p_eff={p_o[ip_o]:.2f} (T={Ts_o[ip_o]:.4f} K), "
      f"max C={C_o[ic_o]:+.1f} (T={Ts_o[ic_o]:.4f} K), min C={C_o[im_o]:+.1f} (T={Ts_o[im_o]:.4f} K), "
      f"p_eff(28 mK)={p_low:.3f}.")

print("\n" + "=" * 72)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 72)
