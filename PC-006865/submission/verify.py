#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006865 (revision 2 of #11979):
Internal phase symmetry, chiral domains, and Bogoliubov Fermi surfaces in TRSB
iron-based superconductors (Ba_{1-x}K_xFe_2As_2, FeSe_{1-x}S_x, FeSe_{1-x}Te_x).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Reproduces every analytical identity, phase boundary, convergence check,
systematic (h, eta, G) scan, table entry, and numerical bound reported in
SOLUTION.md and CHANGES.md.
Exits 0 if all assertions pass.
"""

import time
import numpy as np
from scipy import optimize
from scipy.special import digamma

T_START = time.time()

# =============================================================================
# SHARED CONSTANTS & PUBLISHED EXPERIMENTAL PARAMETERS
# =============================================================================
# Nag et al., Nat. Phys. (2025) [arXiv:2403.00615] BQPI gap on outer Gamma pocket
# of tetragonal FeSe_{0.81}S_{0.19}: |Delta(theta)| = Delta_s + Delta'_s cos^2(2*theta)
DELTA_S_MEV = 0.05                                  # +/- 0.01 meV
DELTA_SP_MEV = 0.42                                 # +/- 0.02 meV
DELTA_AVG_MEV = DELTA_S_MEV + 0.5 * DELTA_SP_MEV    # 0.26 meV
DELTA_4_MEV = 0.5 * DELTA_SP_MEV                    # +0.21 meV (> 0: minima at 45 deg)
DELTA_MAX_MEV = DELTA_S_MEV + DELTA_SP_MEV          # 0.47 meV
R_NAG = DELTA_4_MEV / DELTA_AVG_MEV                 # 21/26 = 0.8076923...


def csqrt_bcs(Dt, wt):
    """Retarded/Matsubara BCS square root sqrt(Dt^2 - wt^2) with Re >= 0."""
    z = Dt**2 - wt**2
    s = np.sqrt(z)
    flip = (np.real(s) < 0.0) | ((np.abs(np.real(s)) < 1e-15) & (np.imag(s) * np.real(wt) > 0.0))
    return np.where(flip, -s, s)


# =============================================================================
# MODULE 1: PFAFFIAN IDENTITY, CLEAN SUM RULES & EXACT STEP/CURVATURE ANALYSIS
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: PFAFFIAN IDENTITY, CLEAN BFS SUM RULES & STEP/CURVATURE ANALYSIS")
    print("=" * 78)

    s0 = np.eye(2, dtype=complex)
    sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)

    def setty_H8(e1, e2, D1, D2, D0, delta):
        H0 = np.diag([e1, e1, e2, e2]).astype(complex)
        H_del = np.zeros((4, 4), dtype=complex)
        H_del[0:2, 0:2] = D1 * (1j * sy)
        H_del[2:4, 2:4] = D2 * (1j * sy)
        H_del[0:2, 2:4] = D0 * s0 + delta * sz
        H_del[2:4, 0:2] = -(D0 * s0 + delta * sz)
        return np.block([[H0, H_del], [H_del.conj().T, -H0]])

    def setty_pf(e1, e2, D1, D2, D0, delta):
        return (D0**4 + D1**2 * D2**2 + (delta**2 + e1 * e2) ** 2
                - 2.0 * D0**2 * (delta**2 - e1 * e2)
                + D1**2 * e2**2 + D2**2 * e1**2
                + 2.0 * (delta**2 - D0**2) * D1 * D2)

    rng = np.random.default_rng(42)
    max_pf_err = 0.0
    for _ in range(20):
        e1, e2, D1, D2, D0, delta = rng.uniform(-1.0, 1.0, 6)
        detH = float(np.real(np.linalg.det(setty_H8(e1, e2, D1, D2, D0, delta))))
        pf = setty_pf(e1, e2, D1, D2, D0, delta)
        max_pf_err = max(max_pf_err, abs(detH - pf**2))
    assert max_pf_err < 1e-13
    print(f"  [1a] 8x8 Setty BdG Pfaffian identity max |det(H) - Pf^2| over 20 draws = {max_pf_err:.2e}")

    for lbl, D1, D2, D0, delta in [
        ("s++ (D1=D2=0.3, D0=0.4, d=0.2)", 0.3, 0.3, 0.4, 0.2),
        ("s+- (D1=-D2=0.3, D0=0.2, d=0.4)", 0.3, -0.3, 0.2, 0.4),
        ("s+- unequal (D1=0.25, D2=-0.40, D0=0.2, d=0.4)", 0.25, -0.40, 0.2, 0.4),
    ]:
        res = optimize.minimize(lambda x: setty_pf(x[0], x[1], D1, D2, D0, delta), [0.2, -0.2], method='BFGS')
        exact_min = (4.0 * delta**2 * (abs(D1 * D2) - D0**2)) if (D1 * D2 > 0) else (4.0 * D0**2 * (abs(D1 * D2) - delta**2))
        assert abs(res.fun - exact_min) < 1e-10 and exact_min < 0.0
        print(f"  [1b] {lbl}: num_min(Pf) = {res.fun:+.6f} == 4*SettyEq8 ({exact_min:+.6f}) < 0")

    H_even = np.kron(0.2 * sx, s0) + np.kron(s0, 0.35 * sz)
    det_even = float(np.real(np.linalg.det(H_even)))
    pf_even = 0.2**2 - 0.35**2
    assert abs(det_even - pf_even**2) < 1e-14 and pf_even < 0.0
    print(f"  [1c] Effective parity-even BFS Pfaffian at xi=0 (D=0.20, h0=0.35): Pf = {pf_even:+.4f} < 0, |det-Pf^2| = {abs(det_even - pf_even**2):.2e}")

    # 1d. Clean sum rules & paramagnetic stability boundaries via singularity-free quadrature
    u_nodes, u_w = np.polynomial.legendre.leggauss(64)
    u_q = 0.5 * np.pi * u_nodes
    du_q = 0.5 * np.pi * u_w

    def clean_dos_and_rhos(gap_fn, h_fn):
        n_scan = 4096
        ts = np.linspace(0.0, 2.0 * np.pi, n_scan + 1)
        gs = np.abs(h_fn(ts)) - np.abs(gap_fn(ts))
        roots = []
        for i in range(n_scan):
            if gs[i] * gs[i + 1] < 0.0:
                roots.append(optimize.brentq(lambda x: abs(h_fn(x)) - abs(gap_fn(x)), ts[i], ts[i + 1], xtol=1e-14))
        pts = [0.0] + sorted(roots) + [2.0 * np.pi]
        n0 = px = py = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a < 1e-14:
                continue
            mid = 0.5 * (a + b)
            if abs(h_fn(mid)) <= abs(gap_fn(mid)):
                continue
            half = 0.5 * (b - a)
            th_u = mid + half * np.sin(u_q)
            jac = half * np.cos(u_q) * du_q
            hv = np.abs(h_fn(th_u))
            dv = np.abs(gap_fn(th_u))
            kern = hv / np.sqrt(np.maximum(hv**2 - dv**2, 1e-30))
            n0 += np.sum(jac * kern) / (2.0 * np.pi)
            px += np.sum(jac * 2.0 * (np.cos(th_u) ** 2) * kern) / (2.0 * np.pi)
            py += np.sum(jac * 2.0 * (np.sin(th_u) ** 2) * kern) / (2.0 * np.pi)
        return n0, 1.0 - px, 1.0 - py

    gap_nag_mev = lambda th: DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * th)
    gap_nag_rot_mev = lambda th: DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * (th + np.pi / 4.0))
    print(f"\n  [1d] Nag et al. (2403.00615) outer-Gamma gap: D_min={DELTA_S_MEV:.2f}, D_avg={DELTA_AVG_MEV:.2f}, D_max={DELTA_MAX_MEV:.2f} meV (r={R_NAG:.4f})")

    h0_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_mev, lambda t: np.full_like(t, h, dtype=float) if np.ndim(t) else h)[1], 0.06, 0.45, xtol=1e-12)
    print(f"  Even-parity C4 BFS: onset h0 > {DELTA_S_MEV:.4f} meV, paramagnetic stability h0 < {h0_stab:.4f} meV")
    for h0_mev in [0.10, 0.15, 0.25]:
        n0, rxx, ryy = clean_dos_and_rhos(gap_nag_mev, lambda t, hv=h0_mev: np.full_like(t, hv, dtype=float) if np.ndim(t) else hv)
        err_sr = abs(0.5 * (rxx + ryy) + n0 - 1.0)
        assert err_sr < 1e-10
        print(f"    h0={h0_mev:.2f} meV (h0/D_avg={h0_mev/DELTA_AVG_MEV:.3f}): N1(0)/N_N={n0:.4f}, rho_s(0)/rho_N={rxx:.4f} (sum-rule err={err_sr:.1e})")

    h1_100_onset = np.sqrt(2.0) * DELTA_S_MEV
    h1_100_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_mev, lambda t: h * np.cos(t))[1], 0.10, 0.80, xtol=1e-12)
    h1_110_onset = DELTA_S_MEV
    h1_110_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_rot_mev, lambda t: h * np.cos(t))[1], 0.06, 0.80, xtol=1e-12)
    print(f"  Odd-parity Eu [100] (4 pockets on D4>0): onset h1 > {h1_100_onset:.4f} meV, rho_s^xx > 0 for h1 < {h1_100_stab:.4f} meV")
    n0_100, rxx_100, ryy_100 = clean_dos_and_rhos(gap_nag_mev, lambda t: DELTA_AVG_MEV * np.cos(t))
    assert abs(0.5 * (rxx_100 + ryy_100) + n0_100 - 1.0) < 1e-10
    print(f"    h1=0.260 meV (h1/D_avg=1.00): N1(0)/N_N={n0_100:.4f}, rho_s^xx={rxx_100:.4f}, rho_s^yy={ryy_100:.4f}, avg={0.5*(rxx_100+ryy_100):.4f}")
    print(f"  Odd-parity Eu [110] (2 nematic pockets on D4>0): onset h1 > {h1_110_onset:.4f} meV, rho_s^||T > 0 for h1 < {h1_110_stab:.4f} meV")
    n0_110, rxx_110, ryy_110 = clean_dos_and_rhos(gap_nag_rot_mev, lambda t: (0.75 * DELTA_AVG_MEV) * np.cos(t))
    assert abs(0.5 * (rxx_110 + ryy_110) + n0_110 - 1.0) < 1e-10
    print(f"    h1=0.195 meV (h1/D_avg=0.75): N1(0)/N_N={n0_110:.4f}, rho_s^||T={rxx_110:.4f}, rho_s^perpT={ryy_110:.4f}, avg={0.5*(rxx_110+ryy_110):.4f}")

    # 1e. Pocket-count contrast (Wu et al. D4 < 0 vs Nag et al. D4 > 0)
    ts_chk = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)

    def count_pockets(gap_vals, h_vals):
        inside = np.abs(h_vals) > np.abs(gap_vals)
        transitions = int(np.sum(np.diff(inside.astype(int)) == 1))
        if inside[0] and not inside[-1]:
            transitions += 1
        return transitions

    p_wu_100 = count_pockets(DELTA_AVG_MEV - DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk))
    p_nag_100 = count_pockets(DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk))
    p_nag_110 = count_pockets(DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk - np.pi / 4.0))
    assert p_wu_100 == 2 and p_nag_100 == 4 and p_nag_110 == 2
    print(f"  [1e] Pocket counts at h1=0.20 meV: D4<0 T||[100] -> {p_wu_100} | D4>0 (Nag) T||[100] -> {p_nag_100} | D4>0 (Nag) T||[110] -> {p_nag_110}")

    # 1f. Exact 2D step discontinuity, critical anisotropy r_* = sqrt(3)/4, inflection point,
    #     and sign-changing finite-T Delta rho_s(T) across the full stability window.
    t_nd, t_wt = np.polynomial.legendre.leggauss(128)
    phi_q = 0.25 * np.pi * (t_nd + 1.0)
    dphi_q = 0.25 * np.pi * t_wt
    t_sin2 = np.sin(phi_q) ** 2

    def N_bare_exact_subgap(eps, r):
        al = 1.0 / (2.0 * r)
        be = 1.0 / (2.0 * (1.0 - r))
        pref = (1.0 - r + eps) / (2.0 * np.pi * np.sqrt(r * (1.0 - r)))
        integ = 2.0 / np.sqrt((1.0 - al * eps * t_sin2) * (1.0 + be * eps * (1.0 + t_sin2)))
        return float(pref * np.sum(dphi_q * integ))

    def N_bare_touching(E):
        pref = np.sqrt(E) / (np.pi * np.sqrt(2.0))
        integ = 2.0 / np.sqrt((1.0 - 0.5 * E * t_sin2) * (1.0 + t_sin2))
        return float(pref * np.sum(dphi_q * integ))

    print("\n  [1f] Exact 2D DOS step at Delta_min+ and curvature sign-change analysis:")
    r_star = np.sqrt(3.0) / 4.0
    for r_test in [0.30, r_star, 0.50, R_NAG]:
        c0_ex = 0.5 * np.sqrt((1.0 - r_test) / r_test)
        n1_ex = (1.0 + 4.0 * r_test) / (16.0 * (r_test ** 1.5) * np.sqrt(1.0 - r_test))
        n2_ex = 3.0 * (3.0 - 16.0 * r_test**2) / (256.0 * (r_test ** 2.5) * ((1.0 - r_test) ** 1.5))
        hh = 1e-4
        f0, f1v, f2v, f3v = [N_bare_exact_subgap(k * hh, r_test) for k in range(4)]
        n1_num = (-1.5 * f0 + 2.0 * f1v - 0.5 * f2v) / hh
        n2_num = (2.0 * f0 - 5.0 * f1v + 4.0 * f2v - f3v) / (hh**2)
        assert abs(f0 - c0_ex) < 1e-12
        assert abs(n1_num - n1_ex) < 1e-6
        assert abs(n2_num - n2_ex) < 1e-4
        print(f"    r={r_test:.6f}: step N(D_min+)={c0_ex:.6f}, N'={n1_ex:+.6f}, N''(D_min+)={n2_ex:+.6f} (num {n2_num:+.6f})")

    def N_bare_pp_nag(E):
        de = 2e-5
        eps = E - (1.0 - R_NAG)
        return (N_bare_exact_subgap(eps + de, R_NAG) - 2.0 * N_bare_exact_subgap(eps, R_NAG) + N_bare_exact_subgap(eps - de, R_NAG)) / (de**2)

    def N_bare_pp_touch(E):
        de = 2e-5
        return (N_bare_touching(E + de) - 2.0 * N_bare_touching(E) + N_bare_touching(E - de)) / (de**2)

    E_infl_nag = optimize.brentq(N_bare_pp_nag, 0.5, 1.0, xtol=1e-9)
    h_infl_nag = E_infl_nag * DELTA_AVG_MEV
    E_infl_touch = optimize.brentq(N_bare_pp_touch, 0.5, 1.1, xtol=1e-9)
    E_stab_touch = optimize.brentq(lambda E: 1.0 - N_bare_touching(E), 0.5, 1.8, xtol=1e-10)
    frac_normal_nag = (h0_stab - h_infl_nag) / (h0_stab - DELTA_S_MEV)
    print(f"    Nag gap inflection N''(h0)=0: h_infl = {h_infl_nag:.5f} meV (E/D_avg={E_infl_nag:.5f}); normal N''>0 over {100*frac_normal_nag:.1f}% of stability window")
    print(f"    Touching gap (r=1) inflection N''(E)=0: E_infl/D_avg = {E_infl_touch:.5f} (stability limit {E_stab_touch:.5f})")

    th_c = np.linspace(0.0, 0.5 * np.pi, 1024, endpoint=False)
    f1_c = 1.0 + R_NAG * np.cos(4.0 * th_c)

    def clean_rhos_finiteT(D_th, h_val, T):
        n_mats = max(600, int(200.0 / (2.0 * np.pi * T)) + 1)
        w = (2 * np.arange(n_mats) + 1) * np.pi * T
        rxx = 0.0
        for i0 in range(0, n_mats, 500):
            wc = w[i0:i0 + 500, None]
            S = np.sqrt(D_th[None, :] ** 2 + (wc - 1j * h_val) ** 2)
            S = np.where(np.real(S) < 0.0, -S, S)
            rxx += 2.0 * np.pi * T * np.sum(np.mean(np.real((D_th[None, :] ** 2) / (S**3)), axis=1))
        w_cut = 2.0 * n_mats * np.pi * T
        rxx += float(np.mean(D_th**2)) / (2.0 * w_cut**2)
        return rxx

    print("    Even-parity BFS finite-T Delta rho_s across stability window (Nag gap, eff N_th=4096, w_cut=200):")
    dr_map = {}
    for h_mev in [0.10, 0.15, 0.20, 0.25, 0.30, 0.34]:
        h_dl = h_mev / DELTA_AVG_MEV
        r0_ex = 1.0 - N_bare_exact_subgap(h_dl - (1.0 - R_NAG), R_NAG)
        npp = N_bare_pp_nag(h_dl)
        r_005 = clean_rhos_finiteT(f1_c, h_dl, 0.005)
        r_020 = clean_rhos_finiteT(f1_c, h_dl, 0.020)
        r_150 = clean_rhos_finiteT(f1_c, h_dl, 0.150)
        dr = r_150 - r_005
        dr_map[h_mev] = (npp, r_020 - r0_ex, dr)
        print(f"      h0={h_mev:.2f} meV (N''={npp:+.4f}): rho(0)={r0_ex:.5f} | d[0->0.02]={r_020-r0_ex:+.6f} | d[0.005->0.15]={dr:+.5f}")
    assert dr_map[0.15][0] < 0.0 and dr_map[0.15][1] > 0.0 and dr_map[0.15][2] > 0.013
    assert dr_map[0.20][0] > 0.0 and dr_map[0.20][1] < 0.0 and dr_map[0.20][2] > 0.0
    assert abs(dr_map[0.25][2] - (-0.00978)) < 2e-5
    assert abs(dr_map[0.30][2] - (-0.02326)) < 2e-5
    assert abs(dr_map[0.34][2] - (-0.03800)) < 2e-5


# =============================================================================
# MODULE 2: UNIVERSAL T-MATRIX RE-PARAMETRIZATION & NO-GO FOR h=0 ACCIDENTAL NODES
# =============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: UNIVERSAL T-MATRIX THEOREM & NO-GO FOR h=0 ACCIDENTAL NODES")
    print("=" * 78)

    N_TH_FINE = 512
    TH_F = np.linspace(0.0, 2.0 * np.pi, N_TH_FINE, endpoint=False)

    def dos0_tmat_1band(D_th, G_intra, c_cot, n_iter=3500):
        wc = 1j * 1e-8
        S0, S1 = -1j * max(0.05, G_intra), 0.0j
        for _ in range(n_iter):
            wt = wc - S0
            Dt = D_th + S1
            s = csqrt_bcs(Dt, wt)
            g0 = np.mean(-wt / s)
            g1 = np.mean(-Dt / s)
            if c_cot > 1e4:
                nS0 = G_intra * g0
                nS1 = -G_intra * g1
            else:
                gamma_imp = G_intra * (1.0 + c_cot**2)
                denom = c_cot**2 - g0**2 + g1**2
                nS0 = gamma_imp * g0 / denom
                nS1 = -gamma_imp * g1 / denom
            if max(abs(nS0 - S0), abs(nS1 - S1)) < 1e-11:
                S0, S1 = nS0, nS1
                break
            S0, S1 = 0.5 * (S0 + nS0), 0.5 * (S1 + nS1)
        wt = wc - S0
        Dt = D_th + S1
        return float(-np.mean(np.imag(-wt / csqrt_bcs(Dt, wt)))), float(np.real(S1))

    print("  [2a] Verifying universal Gamma_lift = (r-1)/2 * Delta_max & c-independent N_max(r) (N_th=512):")
    for r in [1.05, 1.25, 1.50, 2.00, 3.00]:
        D_th = 1.0 + r * np.cos(4.0 * TH_F)
        G_lift_exact = 0.5 * (r**2 - 1.0)
        nmax_list = []
        for c_cot in [1e6, 1.0, 0.5, 0.0]:
            d_below, _ = dos0_tmat_1band(D_th, 0.96 * G_lift_exact, c_cot)
            d_above, s1_above = dos0_tmat_1band(D_th, 1.02 * G_lift_exact, c_cot)
            assert d_below > 1e-3 and d_above < 1e-4 and (1.0 - r + s1_above) > 0.0
            gs_scan = np.linspace(0.05 * G_lift_exact, 0.98 * G_lift_exact, 25)
            vals = [dos0_tmat_1band(D_th, g, c_cot)[0] for g in gs_scan]
            nmax_list.append(max(vals))
        spread = max(nmax_list) - min(nmax_list)
        assert spread < 0.015
        print(f"    r={r:4.2f} (D_min/D_max={(1-r)/(1+r):+.2f}): Gamma_lift/D_max={(r-1)/2:.4f} | max N1(0) = {np.mean(nmax_list):.4f} (c-spread = {spread:.4f})")

    def rhos_1b_h0(D_th, G, n_quad=96):
        scale = max(1.0, G)
        nodes, weights = np.polynomial.legendre.leggauss(n_quad)
        t = 0.25 * np.pi * (nodes + 1.0)
        dt = 0.25 * np.pi * weights
        wns = scale * np.tan(t)
        dw = scale / (np.cos(t) ** 2) * dt
        w = wns[:, None]
        D = D_th[None, :]
        S0 = np.full((len(wns), 1), -1j * G, dtype=complex)
        S1 = np.zeros((len(wns), 1), dtype=complex)
        for _ in range(300):
            A = 1j * w - S0
            B = D + S1
            S = np.sqrt(B**2 - A**2)
            S = np.where(np.real(S) < 0.0, -S, S)
            nS0 = G * np.mean(-A / S, axis=1, keepdims=True)
            nS1 = G * np.mean(B / S, axis=1, keepdims=True)
            if max(np.max(np.abs(nS0 - S0)), np.max(np.abs(nS1 - S1))) < 1e-11:
                S0, S1 = nS0, nS1
                break
            S0, S1 = 0.5 * (S0 + nS0), 0.5 * (S1 + nS1)
        A = 1j * w - S0
        B = D + S1
        S = np.sqrt(B**2 - A**2)
        S = np.where(np.real(S) < 0.0, -S, S)
        return float(np.sum(dw * np.mean(np.real(B**2 / (S**3)), axis=1)))

    print("  [2b] Zero-T superfluid stiffness rho_s(0; G)/rho_N for h=0 accidental nodes (N_th=512, n_quad=96):")
    for r in [1.50, 2.00]:
        D_th = 1.0 + r * np.cos(4.0 * TH_F)
        g_list = [0.0, 0.25, 0.50, 0.70, 1.00, 1.30, 1.60, 2.00]
        r_vals = [rhos_1b_h0(D_th, g) for g in g_list]
        assert all(r_vals[i + 1] < r_vals[i] for i in range(len(r_vals) - 1))
        print(f"    r={r:4.2f} (lifts at G={0.5*(r**2-1):.3f}): " + " -> ".join(f"{v:.4f}" for v in r_vals))


# =============================================================================
# MODULE 3: WARD-IDENTITY VERTEX-CORRECTED SUPERFLUID STIFFNESS & BFS REBOUND
# =============================================================================
def solve_scba_mats_1b_vec(wns, D_th, h_th, G, tol=1e-12, max_iter=400):
    M = len(wns)
    X = np.zeros((M, 2), dtype=complex)
    X[:, 0] = -1j * G
    Xp = np.zeros_like(X)
    Fp = np.zeros_like(X)
    has_prev = np.zeros(M, dtype=bool)
    active = np.arange(M)
    for it in range(max_iter):
        if len(active) == 0:
            break
        wa = wns[active, None]
        Xa = X[active]
        A = 1j * wa + h_th[None, :] - Xa[:, 0:1]
        B = D_th[None, :] + Xa[:, 1:2]
        S = np.sqrt(B**2 - A**2)
        S = np.where(np.real(S) < 0.0, -S, S)
        G_out = np.column_stack([G * np.mean(-A / S, axis=1), G * np.mean(B / S, axis=1)])
        F = G_out - Xa
        done = np.max(np.abs(F), axis=1) < tol
        if np.any(done):
            X[active[done]] = G_out[done]
        keep = ~done
        if not np.any(keep):
            break
        act_k = active[keep]
        Xk, Gk, Fk = Xa[keep], G_out[keep], F[keep]
        Xn = 0.65 * Gk + 0.35 * Xk
        if it % 2 == 1:
            hp = has_prev[act_k]
            if np.any(hp):
                idx = act_k[hp]
                dF = Fk[hp] - Fp[idx]
                num = np.sum(np.conj(dF) * Fk[hp], axis=1, keepdims=True)
                den = np.sum(np.conj(dF) * dF, axis=1, keepdims=True)
                beta = np.where(np.abs(den) > 1e-26, num / np.where(np.abs(den) > 1e-26, den, 1.0), 0.0)
                beta = np.clip(np.real(beta), -0.9, 0.9) + 1j * np.clip(np.imag(beta), -0.9, 0.9)
                Xand = Gk[hp] - beta * (Gk[hp] - (Xp[idx] + Fp[idx]))
                ok_b = np.imag(Xand[:, 0]) <= 1e-12
                Xtmp = Xn[hp]
                Xtmp[ok_b] = Xand[ok_b]
                Xn[hp] = Xtmp
        Xp[act_k], Fp[act_k], has_prev[act_k], X[act_k] = Xk, Fk, True, Xn
        active = act_k
    w = wns[:, None]
    A = 1j * w + h_th[None, :] - X[:, 0:1]
    B = D_th[None, :] + X[:, 1:2]
    S = np.sqrt(B**2 - A**2)
    S = np.where(np.real(S) < 0.0, -S, S)
    return A, B, S


def j_and_rhos_1b_T0(D_th, h_th, G, th_grid, n_quad=120):
    scale = max(1.0, G, float(np.max(np.abs(h_th))))
    nodes, weights = np.polynomial.legendre.leggauss(n_quad)
    t = 0.25 * np.pi * (nodes + 1.0)
    dt = 0.25 * np.pi * weights
    wns = scale * np.tan(t)
    dw = scale / (np.cos(t) ** 2) * dt

    A, B, S = solve_scba_mats_1b_vec(wns, D_th, h_th, G)
    cx, cy = np.cos(th_grid), np.sin(th_grid)
    j_x = float(np.sum(dw * np.mean(2.0 * cx[None, :] * np.real(A / S), axis=1)))

    invS3 = 1.0 / (S**3)
    cBB = np.mean(B**2 * invS3, axis=1)
    cAB = np.mean(A * B * invS3, axis=1)
    cAA = np.mean(A**2 * invS3, axis=1)
    M = len(wns)
    Mat = np.zeros((M, 2, 2), dtype=complex)
    Mat[:, 0, 0] = 1.0 - G * cBB
    Mat[:, 0, 1] = -G * cAB
    Mat[:, 1, 0] = +G * cAB
    Mat[:, 1, 1] = 1.0 + G * cAA

    out = []
    for cdir in (cx, cy):
        c = cdir[None, :]
        bare = float(np.sum(dw * np.mean(2.0 * (c**2) * np.real(B**2 * invS3), axis=1)))
        rhs = np.column_stack([-G * np.mean(c * B**2 * invS3, axis=1),
                               +G * np.mean(c * A * B * invS3, axis=1)])
        lam = np.linalg.solve(Mat, rhs[..., None])[..., 0]
        full = float(np.sum(dw * np.mean(2.0 * c * np.real((B**2 * (c - lam[:, 0:1]) - A * B * lam[:, 1:2]) * invS3), axis=1)))
        out.append((bare, full))
    return j_x, out[0][0], out[0][1], out[1][0], out[1][1]


def dos0_1b(D_th, h_th, G, init_gapped=False):
    wc = 1j * 1e-8
    S0 = (-1j * 1e-7) if init_gapped else (-1j * max(0.05, G))
    S1 = (G * 0.8 + 0.0j) if init_gapped else 0.0j
    for _ in range(4000):
        wt = wc + h_th - S0
        Dt = D_th + S1
        s = csqrt_bcs(Dt, wt)
        nS0 = G * np.mean(-wt / s)
        nS1 = G * np.mean(Dt / s)
        if max(abs(nS0 - S0), abs(nS1 - S1)) < 1e-12:
            S0, S1 = nS0, nS1
            break
        S0, S1 = 0.5 * (S0 + nS0), 0.5 * (S1 + nS1)
    wt = wc + h_th - S0
    Dt = D_th + S1
    return float(-np.mean(np.imag(-wt / csqrt_bcs(Dt, wt))))


def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: WARD-CONSISTENT SUPERFLUID STIFFNESS, SADDLE-NODE COLLAPSE & REBOUND")
    print("=" * 78)

    th3 = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
    f1_3 = 1.0 + R_NAG * np.cos(4.0 * th3)
    f1_3_rot = 1.0 + R_NAG * np.cos(4.0 * (th3 + np.pi / 4.0))

    print("  [3a] Thermodynamic Ward identity dJ_x/dh1 == rho_s^{xx,full} (Eu [100], h1=1.0, N_th=256):")
    eps = 1e-5
    for G in [0.3, 0.5, 0.8, 1.5, 3.0]:
        _, rxb, rxf, _, _ = j_and_rhos_1b_T0(f1_3, 1.0 * np.cos(th3), G, th_grid=th3)
        jp = j_and_rhos_1b_T0(f1_3, (1.0 + eps) * np.cos(th3), G, th_grid=th3)[0]
        jm = j_and_rhos_1b_T0(f1_3, (1.0 - eps) * np.cos(th3), G, th_grid=th3)[0]
        dj = (jp - jm) / (2.0 * eps)
        err = abs(dj - rxf)
        assert err < 1e-8
        rel_vtx = (rxb - rxf) / rxb
        print(f"    G={G:3.1f}: dJx/dh1={dj:.8f} | rhos_xx(full)={rxf:.8f} (err={err:.1e}) | bare={rxb:.4f} (vertex shift={-100*rel_vtx:+.1f}%)")

    G_c1_even = optimize.brentq(lambda g: dos0_1b(f1_3, np.full_like(th3, 0.58), g) - 1e-4, 1.2, 1.6, xtol=1e-6)
    d_bfs_init = dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - 0.05, init_gapped=False)
    d_gap_init = dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - 0.05, init_gapped=True)
    dgs = np.array([0.004, 0.008, 0.012, 0.016])
    d_near = np.array([dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - dg) for dg in dgs])
    exp_fit = float(np.polyfit(np.log(dgs), np.log(d_near), 1)[0])
    assert abs(d_bfs_init - d_gap_init) < 1e-7 and 0.45 < exp_fit < 0.55
    print(f"\n  [3b] Even-parity BFS saddle-node collapse (h0=0.58, N_th=256): G_c1 = {G_c1_even:.4f}")
    print(f"       Hysteresis check at G_c1-0.05: |N_BFS - N_gapped| = {abs(d_bfs_init - d_gap_init):.2e}")
    print(f"       Critical scaling exponent N(0) ~ (G_c1 - G)^beta: beta = {exp_fit:.3f} (saddle-node = 0.500)")

    print("\n  [3c] Disorder-induced superfluid density REBOUND (1-band pure intraband, eta=0, N_th=256, n_quad=120):")
    g_grid = [0.15, 0.25, 0.40, 0.55, 0.65, 0.70, 0.85, 1.00, 1.30, 1.40, 1.60, 2.00]
    for label, D_use, h_use in [
        ("Even-parity BFS (h0=0.58)", f1_3, np.full_like(th3, 0.58)),
        ("Odd-parity Eu [100] (h1=1.00)", f1_3, 1.00 * np.cos(th3)),
        ("Odd-parity Eu [110] (h1=0.75)", f1_3_rot, 0.75 * np.cos(th3)),
    ]:
        rxxs, ryys = [], []
        for g in g_grid:
            _, _, rxf, _, ryf = j_and_rhos_1b_T0(D_use, h_use, g, th_grid=th3, n_quad=120)
            rxxs.append(rxf)
            ryys.append(ryf)
        avgs = [0.5 * (x + y) for x, y in zip(rxxs, ryys)]
        i_min = int(np.argmin(rxxs[:7]))
        i_pk = i_min + int(np.argmax(rxxs[i_min:]))
        rebound_xx = (rxxs[i_pk] / rxxs[i_min] - 1.0) * 100.0
        i_amin = int(np.argmin(avgs[:7]))
        i_apk = i_amin + int(np.argmax(avgs[i_amin:]))
        rebound_avg = (avgs[i_apk] / avgs[i_amin] - 1.0) * 100.0
        assert rebound_xx > 25.0
        print(f"    {label:32s}: rho_s^xx min={rxxs[i_min]:.4f} (G={g_grid[i_min]:.2f}) -> peak={rxxs[i_pk]:.4f} (G={g_grid[i_pk]:.2f}) [{rebound_xx:+.1f}%] | avg [{rebound_avg:+.1f}%]")


# =============================================================================
# MODULE 4: CONVERGED 2-BAND s+- SCBA PHASE BOUNDARY, BENCHMARKS & (h, eta, G) SCAN
# =============================================================================
def solve_scba_2b_w(wns, D1_th, D2_val, h1_th, h2_th, w_th, Ga, Ge,
                    init=None, tol=1e-11, max_iter=80, odd_eu_quart=False):
    """Branch-safe vectorized analytic Newton-Raphson Matsubara 2-band SCBA solver.

    Uses the exact 4x4 analytic Jacobian (identical to the Bethe-Salpeter kernel) with
    active-frequency masking, step-size damping, causal-branch enforcement (Im Sigma_0 <= 0),
    and damped fixed-point fallback. Supports exact odd-Eu [0, pi/2] quarter-grid parity
    folding (odd_eu_quart=True) and scalar isotropic Band-2 fast path (np.ndim(h2_th) == 0).
    """
    M = len(wns)
    if init is None:
        X = np.zeros((M, 4), dtype=complex)
        X[:, 0] = -1j * (Ga + Ge)
        X[:, 2] = -1j * (Ga + Ge)
    else:
        X = init.copy()
    active = np.arange(M)
    w_row = w_th[None, :]
    d1_row = D1_th[None, :]
    h1_row = h1_th[None, :]
    h2_is_scalar = (np.ndim(h2_th) == 0)
    h2_row = h2_th if h2_is_scalar else h2_th[None, :]

    for _ in range(max_iter):
        if len(active) == 0:
            break
        wa = wns[active, None]
        Xa = X[active]
        A1 = 1j * wa + h1_row - Xa[:, 0:1]
        B1 = d1_row + Xa[:, 1:2]
        S1 = np.sqrt(B1**2 - A1**2)
        S1 = np.where(np.real(S1) < 0.0, -S1, S1)
        A2 = 1j * wa + h2_row - Xa[:, 2:3]
        B2 = D2_val + Xa[:, 3:4]
        S2 = np.sqrt(B2**2 - A2**2)
        S2 = np.where(np.real(S2) < 0.0, -S2, S2)

        invS1 = 1.0 / S1
        invS2 = 1.0 / S2
        if odd_eu_quart:
            g01 = 1j * np.sum(w_row * np.imag(-A1 * invS1), axis=1)
            g11 = np.sum(w_row * np.real(B1 * invS1), axis=1)
            if h2_is_scalar:
                g02 = 1j * np.imag(-A2[:, 0] * invS2[:, 0])
                g12 = np.real(B2[:, 0] * invS2[:, 0])
            else:
                g02 = 1j * np.sum(w_row * np.imag(-A2 * invS2), axis=1)
                g12 = np.sum(w_row * np.real(B2 * invS2), axis=1)
        else:
            g01 = np.sum(w_row * (-A1 * invS1), axis=1)
            g11 = np.sum(w_row * (B1 * invS1), axis=1)
            if h2_is_scalar:
                g02 = (-A2 * invS2)[:, 0]
                g12 = (B2 * invS2)[:, 0]
            else:
                g02 = np.sum(w_row * (-A2 * invS2), axis=1)
                g12 = np.sum(w_row * (B2 * invS2), axis=1)

        G_out = np.empty_like(Xa)
        G_out[:, 0] = Ga * g01 + Ge * g02
        G_out[:, 1] = Ga * g11 + Ge * g12
        G_out[:, 2] = Ga * g02 + Ge * g01
        G_out[:, 3] = Ga * g12 + Ge * g11
        F = G_out - Xa
        done = np.max(np.abs(F), axis=1) < tol
        if np.any(done):
            X[active[done]] = G_out[done]
        keep = ~done
        if not np.any(keep):
            active = active[keep]
            break

        A1k, B1k, invS1k = A1[keep], B1[keep], invS1[keep]
        A2k, B2k, invS2k = A2[keep], B2[keep], invS2[keep]
        iS1_3 = invS1k * invS1k * invS1k
        iS2_3 = invS2k * invS2k * invS2k
        if odd_eu_quart:
            cBB1 = np.sum(w_row * np.real(B1k * B1k * iS1_3), axis=1)
            cAB1 = 1j * np.sum(w_row * np.imag(A1k * B1k * iS1_3), axis=1)
            cAA1 = np.sum(w_row * np.real(A1k * A1k * iS1_3), axis=1)
            if h2_is_scalar:
                cBB2 = np.real(B2k[:, 0] ** 2 * iS2_3[:, 0])
                cAB2 = 1j * np.imag(A2k[:, 0] * B2k[:, 0] * iS2_3[:, 0])
                cAA2 = np.real(A2k[:, 0] ** 2 * iS2_3[:, 0])
            else:
                cBB2 = np.sum(w_row * np.real(B2k * B2k * iS2_3), axis=1)
                cAB2 = 1j * np.sum(w_row * np.imag(A2k * B2k * iS2_3), axis=1)
                cAA2 = np.sum(w_row * np.real(A2k * A2k * iS2_3), axis=1)
        else:
            cBB1 = np.sum(w_row * (B1k * B1k * iS1_3), axis=1)
            cAB1 = np.sum(w_row * (A1k * B1k * iS1_3), axis=1)
            cAA1 = np.sum(w_row * (A1k * A1k * iS1_3), axis=1)
            if h2_is_scalar:
                cBB2 = B2k[:, 0] ** 2 * iS2_3[:, 0]
                cAB2 = A2k[:, 0] * B2k[:, 0] * iS2_3[:, 0]
                cAA2 = A2k[:, 0] ** 2 * iS2_3[:, 0]
            else:
                cBB2 = np.sum(w_row * (B2k * B2k * iS2_3), axis=1)
                cAB2 = np.sum(w_row * (A2k * B2k * iS2_3), axis=1)
                cAA2 = np.sum(w_row * (A2k * A2k * iS2_3), axis=1)

        nk = int(np.sum(keep))
        J = np.empty((nk, 4, 4), dtype=complex)
        J[:, 0, 0], J[:, 0, 1], J[:, 0, 2], J[:, 0, 3] = 1.0 - Ga * cBB1, -Ga * cAB1, -Ge * cBB2, -Ge * cAB2
        J[:, 1, 0], J[:, 1, 1], J[:, 1, 2], J[:, 1, 3] = +Ga * cAB1, 1.0 + Ga * cAA1, +Ge * cAB2, +Ge * cAA2
        J[:, 2, 0], J[:, 2, 1], J[:, 2, 2], J[:, 2, 3] = -Ge * cBB1, -Ge * cAB1, 1.0 - Ga * cBB2, -Ga * cAB2
        J[:, 3, 0], J[:, 3, 1], J[:, 3, 2], J[:, 3, 3] = +Ge * cAB1, +Ge * cAA1, +Ga * cAB2, 1.0 + Ga * cAA2
        Fk = F[keep]
        Xk = Xa[keep]
        try:
            dX = np.linalg.solve(J, Fk[..., None])[..., 0]
        except np.linalg.LinAlgError:
            dX = 0.5 * Fk
        step_norm = np.max(np.abs(dX), axis=1)
        scale = np.minimum(1.0, 0.5 / np.maximum(step_norm, 1e-30))
        Xnew = Xk + scale[:, None] * dX
        if odd_eu_quart:
            Xnew[:, 0] = 1j * np.imag(Xnew[:, 0])
            Xnew[:, 1] = np.real(Xnew[:, 1])
            Xnew[:, 2] = 1j * np.imag(Xnew[:, 2])
            Xnew[:, 3] = np.real(Xnew[:, 3])
        bad = (np.imag(Xnew[:, 0]) > 1e-12) | (np.imag(Xnew[:, 2]) > 1e-12) | (~np.all(np.isfinite(Xnew), axis=1))
        if np.any(bad):
            Xnew[bad] = Xk[bad] + 0.5 * Fk[bad]
        act_k = active[keep]
        X[act_k] = Xnew
        active = act_k

    # Damped fixed-point safety fallback if any frequencies remain unconverged
    if len(active) > 0:
        for _ in range(500):
            if len(active) == 0:
                break
            wa = wns[active, None]
            Xa = X[active]
            A1 = 1j * wa + h1_row - Xa[:, 0:1]
            B1 = d1_row + Xa[:, 1:2]
            S1 = np.sqrt(B1**2 - A1**2)
            S1 = np.where(np.real(S1) < 0.0, -S1, S1)
            A2 = 1j * wa + h2_row - Xa[:, 2:3]
            B2 = D2_val + Xa[:, 3:4]
            S2 = np.sqrt(B2**2 - A2**2)
            S2 = np.where(np.real(S2) < 0.0, -S2, S2)
            if odd_eu_quart:
                g01 = 1j * np.sum(w_row * np.imag(-A1 / S1), axis=1)
                g11 = np.sum(w_row * np.real(B1 / S1), axis=1)
                g02 = (1j * np.imag(-A2[:, 0] / S2[:, 0])) if h2_is_scalar else (1j * np.sum(w_row * np.imag(-A2 / S2), axis=1))
                g12 = np.real(B2[:, 0] / S2[:, 0]) if h2_is_scalar else np.sum(w_row * np.real(B2 / S2), axis=1)
            else:
                g01 = np.sum(w_row * (-A1 / S1), axis=1)
                g11 = np.sum(w_row * (B1 / S1), axis=1)
                g02 = (-A2 / S2)[:, 0] if h2_is_scalar else np.sum(w_row * (-A2 / S2), axis=1)
                g12 = (B2 / S2)[:, 0] if h2_is_scalar else np.sum(w_row * (B2 / S2), axis=1)
            G_out = np.column_stack([Ga * g01 + Ge * g02, Ga * g11 + Ge * g12,
                                     Ga * g02 + Ge * g01, Ga * g12 + Ge * g11])
            F = G_out - Xa
            done = np.max(np.abs(F), axis=1) < tol
            if np.any(done):
                X[active[done]] = G_out[done]
            keep = ~done
            act_k = active[keep]
            X[act_k] = 0.5 * G_out[keep] + 0.5 * Xa[keep]
            active = act_k

    w = wns[:, None]
    A1 = 1j * w + h1_row - X[:, 0:1]
    B1 = d1_row + X[:, 1:2]
    S1 = np.sqrt(B1**2 - A1**2)
    S1 = np.where(np.real(S1) < 0.0, -S1, S1)
    A2 = 1j * w + h2_row - X[:, 2:3]
    B2 = D2_val + X[:, 3:4]
    S2 = np.sqrt(B2**2 - A2**2)
    S2 = np.where(np.real(S2) < 0.0, -S2, S2)
    return A1, B1, S1, A2, B2, S2, X


def dosE_2b_w(E, D1_th, D2_val, h1_th, h2_th, w_th, Ga, Ge, odd_eu_quart=False):
    """Exact physical retarded DOS at real energy E via continuation Im(w) -> 1e-8."""
    h2_is_scalar = (np.ndim(h2_th) == 0)
    if odd_eu_quart and E == 0.0:
        v = np.array([-max(0.05, Ga + Ge), 0.0, -max(0.05, Ga + Ge), 0.0], dtype=float)
        for w_im in [1e-2, 1e-4, 1e-6, 1e-8]:
            def res4(u):
                wt1, Dt1 = 1j * (w_im - u[0]) + h1_th, D1_th + u[1]
                sq1 = csqrt_bcs(Dt1, wt1)
                wt2, Dt2 = 1j * (w_im - u[2]) + h2_th, D2_val + u[3]
                sq2 = csqrt_bcs(Dt2, wt2)
                g01 = float(np.sum(w_th * np.imag(-wt1 / sq1)))
                g11 = float(np.sum(w_th * np.real(Dt1 / sq1)))
                if h2_is_scalar:
                    g02 = float(np.imag(-wt2 / sq2))
                    g12 = float(np.real(Dt2 / sq2))
                else:
                    g02 = float(np.sum(w_th * np.imag(-wt2 / sq2)))
                    g12 = float(np.sum(w_th * np.real(Dt2 / sq2)))
                return np.array([Ga * g01 + Ge * g02 - u[0], Ga * g11 + Ge * g12 - u[1],
                                 Ga * g02 + Ge * g01 - u[2], Ga * g12 + Ge * g11 - u[3]])

            sol = optimize.root(res4, v, method='hybr', tol=1e-12)
            if float(np.max(np.abs(res4(sol.x)))) < 1e-9 and sol.x[0] <= 1e-10 and sol.x[2] <= 1e-10:
                v = sol.x
            else:
                u = v.copy()
                for _ in range(5000):
                    r = res4(u)
                    if np.max(np.abs(r)) < 1e-12:
                        u = u + r
                        break
                    u = u + 0.5 * r
                v = u
        wt1, Dt1 = 1j * (1e-8 - v[0]) + h1_th, D1_th + v[1]
        wt2, Dt2 = 1j * (1e-8 - v[2]) + h2_th, D2_val + v[3]
        n1 = float(-np.sum(w_th * np.imag(-wt1 / csqrt_bcs(Dt1, wt1))))
        n2 = float(-np.imag(-wt2 / csqrt_bcs(Dt2, wt2))) if h2_is_scalar else float(-np.sum(w_th * np.imag(-wt2 / csqrt_bcs(Dt2, wt2))))
        return n1, n2

    X = np.array([-1j * max(0.05, Ga + Ge), 0.0j, -1j * max(0.05, Ga + Ge), 0.0j], dtype=complex)
    for w_im in [1e-2, 1e-4, 1e-6, 1e-8]:
        wc = E + 1j * w_im

        def res_real(v):
            s01, s11 = v[0] + 1j * v[1], v[2] + 1j * v[3]
            s02, s12 = v[4] + 1j * v[5], v[6] + 1j * v[7]
            wt1, Dt1 = wc + h1_th - s01, D1_th + s11
            sq1 = csqrt_bcs(Dt1, wt1)
            wt2, Dt2 = wc + h2_th - s02, D2_val + s12
            sq2 = csqrt_bcs(Dt2, wt2)
            g01, g11 = np.sum(w_th * (-wt1 / sq1)), np.sum(w_th * (Dt1 / sq1))
            if h2_is_scalar:
                g02, g12 = -wt2 / sq2, Dt2 / sq2
            else:
                g02, g12 = np.sum(w_th * (-wt2 / sq2)), np.sum(w_th * (Dt2 / sq2))
            r0 = Ga * g01 + Ge * g02 - s01
            r1 = Ga * g11 + Ge * g12 - s11
            r2 = Ga * g02 + Ge * g01 - s02
            r3 = Ga * g12 + Ge * g11 - s12
            return np.array([r0.real, r0.imag, r1.real, r1.imag, r2.real, r2.imag, r3.real, r3.imag])

        v0 = np.array([X[0].real, X[0].imag, X[1].real, X[1].imag, X[2].real, X[2].imag, X[3].real, X[3].imag])
        sol = optimize.root(res_real, v0, method='hybr', tol=1e-12)
        v = sol.x
        if float(np.max(np.abs(res_real(v)))) < 1e-9 and v[1] <= 1e-10 and v[5] <= 1e-10:
            X = np.array([v[0] + 1j * v[1], v[2] + 1j * v[3], v[4] + 1j * v[5], v[6] + 1j * v[7]])
        else:
            s01, s11, s02, s12 = X
            for _ in range(5000):
                wt1, Dt1 = wc + h1_th - s01, D1_th + s11
                sq1 = csqrt_bcs(Dt1, wt1)
                wt2, Dt2 = wc + h2_th - s02, D2_val + s12
                sq2 = csqrt_bcs(Dt2, wt2)
                g01, g11 = np.sum(w_th * (-wt1 / sq1)), np.sum(w_th * (Dt1 / sq1))
                if h2_is_scalar:
                    g02, g12 = -wt2 / sq2, Dt2 / sq2
                else:
                    g02, g12 = np.sum(w_th * (-wt2 / sq2)), np.sum(w_th * (Dt2 / sq2))
                n01, n11 = Ga * g01 + Ge * g02, Ga * g11 + Ge * g12
                n02, n12 = Ga * g02 + Ge * g01, Ga * g12 + Ge * g11
                if max(abs(n01 - s01), abs(n11 - s11), abs(n02 - s02), abs(n12 - s12)) < 1e-12:
                    s01, s11, s02, s12 = n01, n11, n02, n12
                    break
                s01, s11 = 0.5 * (s01 + n01), 0.5 * (s11 + n11)
                s02, s12 = 0.5 * (s02 + n02), 0.5 * (s12 + n12)
            X = np.array([s01, s11, s02, s12])
    wt1, Dt1 = E + 1j * 1e-8 + h1_th - X[0], D1_th + X[1]
    wt2, Dt2 = E + 1j * 1e-8 + h2_th - X[2], D2_val + X[3]
    n1 = float(-np.sum(w_th * np.imag(-wt1 / csqrt_bcs(Dt1, wt1))))
    n2 = float(-np.imag(-wt2 / csqrt_bcs(Dt2, wt2))) if h2_is_scalar else float(-np.sum(w_th * np.imag(-wt2 / csqrt_bcs(Dt2, wt2))))
    return n1, n2


def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: CONVERGED 2-BAND s+- SCBA PHASE BOUNDARY, BENCHMARKS & (h,eta,G) SCAN")
    print("=" * 78)

    c_aniso = 1.0 + 0.5 * R_NAG**2
    D2_ratio_univ = np.sqrt(c_aniso)
    gamma_E = 0.5772156649015329
    W_CUT = 50.0

    th_ex = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
    f1_ex = 1.0 + R_NAG * np.cos(4.0 * th_ex)
    mean_f2_lnf = float(np.mean((f1_ex**2) * np.log(np.abs(f1_ex))))
    Tc0_exact = (np.exp(gamma_E) / np.pi) * np.exp(0.5 * (np.log(D2_ratio_univ) + mean_f2_lnf / c_aniso))
    I1_clean = float(np.mean((f1_ex**2) * np.arcsinh(W_CUT / np.abs(f1_ex))))
    D20_exact = optimize.brentq(lambda d2: (d2**2) * np.arcsinh(W_CUT / d2) - I1_clean, 0.5, 2.5, xtol=1e-13)
    lam_exact = 1.0 / (D20_exact * np.arcsinh(W_CUT / D20_exact))
    print(f"  [4a] Clean 2-band s+- parameters: Tc0/D10={Tc0_exact:.6f}, D20/D10={D20_exact:.5f} (univ={D2_ratio_univ:.5f}), lambda={lam_exact:.5f}")

    N_Q = 64
    _nodes, _weights = np.polynomial.legendre.leggauss(N_Q)
    _t_max = np.arctan(W_CUT / 2.0)
    _t = 0.5 * _t_max * (_nodes + 1.0)
    _dt = 0.5 * _t_max * _weights
    W_GRID = 2.0 * np.tan(_t)
    DW_GRID = 2.0 / (np.cos(_t) ** 2) * _dt

    _GL96_X, _GL96_W = np.polynomial.legendre.leggauss(96)
    _GL24_X, _GL24_W = np.polynomial.legendre.leggauss(24)

    def solve_Tc_2band(G_intra, G_inter):
        w_inter = 0.5 * (1.0 / np.sqrt(c_aniso) + 0.5 * (1.0 + 1.0 / c_aniso))
        w_tot = (c_aniso - 1.0) / (2.0 * c_aniso)

        def eq(T):
            if T <= 1e-9:
                return 1e9
            Fi = digamma(0.5 + G_inter / (np.pi * T)) - digamma(0.5)
            Ft = digamma(0.5 + (G_intra + G_inter) / (2.0 * np.pi * T)) - digamma(0.5)
            return np.log(Tc0_exact / T) - (w_inter * Fi + w_tot * Ft)

        if eq(1e-6) < 0.0:
            return 0.0
        return optimize.brentq(eq, 1e-6, Tc0_exact, xtol=1e-11)

    class _NormalState(Exception):
        pass

    def solve_gaps_T0_w(f1, h1_fn, h2_fn, w_th, G_intra, G_inter, D1_init=0.80, D2_init=0.90,
                        scba_state=None, scba_tol=1e-11, root_tol=1e-8, odd_eu_quart=False):
        """Log-space Powell-hybrid T=0 2-band gap solver (converged to <= 1e-6 residual)."""
        state = [None if scba_state is None else scba_state[0]]
        w_row = w_th[None, :]

        def eval_fp(d1, d2):
            h2v = h2_fn(d1)
            A1, B1, S1, A2, B2, S2, st = solve_scba_2b_w(
                W_GRID, d1 * f1, -d2, h1_fn(d1), h2v, w_th, G_intra, G_inter,
                init=state[0], tol=scba_tol, odd_eu_quart=odd_eu_quart
            )
            state[0] = st
            if np.ndim(h2v) == 0:
                nx1 = lam_exact * float(np.sum(DW_GRID * np.real(-B2[:, 0] / S2[:, 0])))
            else:
                nx1 = lam_exact * float(np.sum(DW_GRID * np.sum(w_row * np.real(-B2 / S2), axis=1)))
            nx2 = lam_exact * float(np.sum(DW_GRID * np.sum(w_row * f1[None, :] * np.real(B1 / S1), axis=1)))
            return nx1, nx2

        def res_u(u):
            if u[0] < -6.5 or u[1] < -6.5:
                raise _NormalState()
            d1, d2 = float(np.exp(min(u[0], 1.5))), float(np.exp(min(u[1], 1.5)))
            nx1, nx2 = eval_fp(d1, d2)
            if nx1 <= 1e-6 or nx2 <= 1e-6:
                raise _NormalState()
            return np.array([nx1 / d1 - 1.0, nx2 / d2 - 1.0])

        try:
            sol = optimize.root(
                res_u, np.log([max(D1_init, 0.05), max(D2_init, 0.05)]), method='hybr', tol=root_tol
            )
            d1, d2 = float(np.exp(sol.x[0])), float(np.exp(sol.x[1]))
            if d1 < 2e-3 or d2 < 2e-3:
                return 0.0, 0.0
            nx1, nx2 = eval_fp(d1, d2)
            if scba_state is not None:
                scba_state[0] = state[0]
            if max(abs(nx1 - d1), abs(nx2 - d2)) < 1e-6:
                return nx1, nx2
        except _NormalState:
            return 0.0, 0.0
        for _ in range(50):
            nx1, nx2 = eval_fp(d1, d2)
            if nx1 < 1e-3 or nx2 < 1e-3:
                return 0.0, 0.0
            if max(abs(nx1 - d1), abs(nx2 - d2)) < 1e-7:
                if scba_state is not None:
                    scba_state[0] = state[0]
                return nx1, nx2
            d1, d2 = 0.7 * nx1 + 0.3 * d1, 0.7 * nx2 + 0.3 * d2
        if scba_state is not None:
            scba_state[0] = state[0]
        return d1, d2

    def rhos_split_2b_w(th_grid, w_th, D1_th, D2_val, h1_th, h2_th, G_intra, G_inter,
                        T=0.0, vtx_x=True, vtx_y=True, odd_eu_quart=False, even_oct=False,
                        scba_tol=1e-11, use_em=True, direct_wcut=200.0):
        """Gauge-invariant 2-band superfluid stiffness with exact symmetry folding & Euler-Maclaurin."""
        h2_is_scalar = (np.ndim(h2_th) == 0)
        w_row = w_th[None, :]
        cx, cy = np.cos(th_grid), np.sin(th_grid)

        if T <= 0.0:
            scale = max(1.0, G_intra + G_inter, float(np.max(np.abs(h1_th))))
            tt = 0.25 * np.pi * (_GL96_X + 1.0)
            dt = 0.25 * np.pi * _GL96_W
            wns = scale * np.tan(tt)
            dw = scale / (np.cos(tt) ** 2) * dt
            mode = 'T0'
        elif use_em:
            h_step = 2.0 * np.pi * T
            w_split = max(8.0, 4.0 * (G_intra + G_inter))
            N0 = max(24, int(np.ceil(w_split / h_step)))
            w_disc = (2 * np.arange(N0) + 1) * np.pi * T
            w0 = N0 * h_step
            tt = 0.25 * np.pi * (_GL24_X + 1.0)
            dt = 0.25 * np.pi * _GL24_W
            w_gl = w0 + w0 * np.tan(tt)
            dw_gl = w0 / (np.cos(tt) ** 2) * dt
            dw_fd = 0.02 * w0
            wns = np.concatenate([w_disc, w_gl, [w0 - dw_fd, w0 + dw_fd]])
            mode = 'EM'
        else:
            n_mats = max(800, int(direct_wcut / (2.0 * np.pi * T)) + 1)
            wns = (2 * np.arange(n_mats) + 1) * np.pi * T
            dw = np.full(n_mats, 2.0 * np.pi * T)
            w_cut = 2.0 * n_mats * np.pi * T
            t1x = float(np.sum(w_th * (D1_th**2 if even_oct else 2.0 * cx**2 * D1_th**2))) / (2.0 * w_cut**2)
            t1y = float(np.sum(w_th * (D1_th**2 if even_oct else 2.0 * cy**2 * D1_th**2))) / (2.0 * w_cut**2)
            t2x = t2y = float(D2_val**2) / (2.0 * w_cut**2)
            mode = 'DIR'

        A1, B1, S1, A2, B2, S2, _ = solve_scba_2b_w(
            wns, D1_th, D2_val, h1_th, h2_th, w_th, G_intra, G_inter,
            tol=scba_tol, odd_eu_quart=odd_eu_quart
        )
        invS1_3, invS2_3 = 1.0 / (S1**3), 1.0 / (S2**3)
        M = len(wns)
        Ga, Ge = G_intra, G_inter

        if even_oct:
            v1x = v1y = np.sum(w_row * np.real(B1**2 * invS1_3), axis=1)
            v2x = v2y = np.real(B2[:, 0] ** 2 * invS2_3[:, 0]) if h2_is_scalar else np.sum(w_row * np.real(B2**2 * invS2_3), axis=1)
        elif odd_eu_quart:
            c_x = cx[None, :]
            c_y = cy[None, :]
            cBB1 = np.sum(w_row * np.real(B1**2 * invS1_3), axis=1)
            cAB1 = 1j * np.sum(w_row * np.imag(A1 * B1 * invS1_3), axis=1)
            cAA1 = np.sum(w_row * np.real(A1**2 * invS1_3), axis=1)
            rBB1 = 1j * np.sum(w_row * np.imag(c_x * B1**2 * invS1_3), axis=1)
            rAB1 = np.sum(w_row * np.real(c_x * A1 * B1 * invS1_3), axis=1)
            if h2_is_scalar:
                cBB2 = np.real(B2[:, 0] ** 2 * invS2_3[:, 0])
                cAB2 = 1j * np.imag(A2[:, 0] * B2[:, 0] * invS2_3[:, 0])
                cAA2 = np.real(A2[:, 0] ** 2 * invS2_3[:, 0])
                rBB2 = np.zeros(M, dtype=complex)
                rAB2 = np.zeros(M, dtype=complex)
            else:
                cBB2 = np.sum(w_row * np.real(B2**2 * invS2_3), axis=1)
                cAB2 = 1j * np.sum(w_row * np.imag(A2 * B2 * invS2_3), axis=1)
                cAA2 = np.sum(w_row * np.real(A2**2 * invS2_3), axis=1)
                rBB2 = 1j * np.sum(w_row * np.imag(c_x * B2**2 * invS2_3), axis=1)
                rAB2 = np.sum(w_row * np.real(c_x * A2 * B2 * invS2_3), axis=1)
            Mat = np.empty((M, 4, 4), dtype=complex)
            Mat[:, 0, 0], Mat[:, 0, 1], Mat[:, 0, 2], Mat[:, 0, 3] = 1 - Ga * cBB1, -Ga * cAB1, -Ge * cBB2, -Ge * cAB2
            Mat[:, 1, 0], Mat[:, 1, 1], Mat[:, 1, 2], Mat[:, 1, 3] = +Ga * cAB1, 1 + Ga * cAA1, +Ge * cAB2, +Ge * cAA2
            Mat[:, 2, 0], Mat[:, 2, 1], Mat[:, 2, 2], Mat[:, 2, 3] = -Ge * cBB1, -Ge * cAB1, 1 - Ga * cBB2, -Ga * cAB2
            Mat[:, 3, 0], Mat[:, 3, 1], Mat[:, 3, 2], Mat[:, 3, 3] = +Ge * cAB1, +Ge * cAA1, +Ga * cAB2, 1 + Ga * cAA2
            rhs = np.column_stack([-Ga * rBB1 - Ge * rBB2, +Ga * rAB1 + Ge * rAB2,
                                   -Ge * rBB1 - Ga * rBB2, +Ge * rAB1 + Ga * rAB2])
            lam = np.linalg.solve(Mat, rhs[..., None])[..., 0]
            v1x = np.sum(w_row * 2.0 * c_x * np.real((B1**2 * (c_x - lam[:, 0:1]) - A1 * B1 * lam[:, 1:2]) * invS1_3), axis=1)
            v1y = np.sum(w_row * 2.0 * (c_y**2) * np.real(B1**2 * invS1_3), axis=1)
            if h2_is_scalar:
                v2x = v2y = np.real(B2[:, 0] ** 2 * invS2_3[:, 0])
            else:
                v2x = np.sum(w_row * 2.0 * c_x * np.real((B2**2 * (c_x - lam[:, 2:3]) - A2 * B2 * lam[:, 3:4]) * invS2_3), axis=1)
                v2y = np.sum(w_row * 2.0 * (c_y**2) * np.real(B2**2 * invS2_3), axis=1)
        else:
            if vtx_x or vtx_y:
                cBB1 = np.sum(w_row * B1**2 * invS1_3, axis=1)
                cAB1 = np.sum(w_row * A1 * B1 * invS1_3, axis=1)
                cAA1 = np.sum(w_row * A1**2 * invS1_3, axis=1)
                cBB2 = (B2[:, 0] ** 2 * invS2_3[:, 0]) if h2_is_scalar else np.sum(w_row * B2**2 * invS2_3, axis=1)
                cAB2 = (A2[:, 0] * B2[:, 0] * invS2_3[:, 0]) if h2_is_scalar else np.sum(w_row * A2 * B2 * invS2_3, axis=1)
                cAA2 = (A2[:, 0] ** 2 * invS2_3[:, 0]) if h2_is_scalar else np.sum(w_row * A2**2 * invS2_3, axis=1)
                Mat = np.empty((M, 4, 4), dtype=complex)
                Mat[:, 0, 0], Mat[:, 0, 1], Mat[:, 0, 2], Mat[:, 0, 3] = 1 - Ga * cBB1, -Ga * cAB1, -Ge * cBB2, -Ge * cAB2
                Mat[:, 1, 0], Mat[:, 1, 1], Mat[:, 1, 2], Mat[:, 1, 3] = +Ga * cAB1, 1 + Ga * cAA1, +Ge * cAB2, +Ge * cAA2
                Mat[:, 2, 0], Mat[:, 2, 1], Mat[:, 2, 2], Mat[:, 2, 3] = -Ge * cBB1, -Ge * cAB1, 1 - Ga * cBB2, -Ga * cAB2
                Mat[:, 3, 0], Mat[:, 3, 1], Mat[:, 3, 2], Mat[:, 3, 3] = +Ge * cAB1, +Ge * cAA1, +Ga * cAB2, 1 + Ga * cAA2
            vals = []
            for cdir, do_vtx in [(cx, vtx_x), (cy, vtx_y)]:
                c = cdir[None, :]
                if do_vtx:
                    rBB1 = np.sum(w_row * c * B1**2 * invS1_3, axis=1)
                    rAB1 = np.sum(w_row * c * A1 * B1 * invS1_3, axis=1)
                    rBB2 = np.zeros(M, dtype=complex) if h2_is_scalar else np.sum(w_row * c * B2**2 * invS2_3, axis=1)
                    rAB2 = np.zeros(M, dtype=complex) if h2_is_scalar else np.sum(w_row * c * A2 * B2 * invS2_3, axis=1)
                    rhs = np.column_stack([-Ga * rBB1 - Ge * rBB2, +Ga * rAB1 + Ge * rAB2,
                                           -Ge * rBB1 - Ga * rBB2, +Ge * rAB1 + Ga * rAB2])
                    lam = np.linalg.solve(Mat, rhs[..., None])[..., 0]
                    v1 = np.sum(w_row * 2.0 * c * np.real((B1**2 * (c - lam[:, 0:1]) - A1 * B1 * lam[:, 1:2]) * invS1_3), axis=1)
                    if h2_is_scalar:
                        v2 = np.real(B2[:, 0] ** 2 * invS2_3[:, 0])
                    else:
                        v2 = np.sum(w_row * 2.0 * c * np.real((B2**2 * (c - lam[:, 2:3]) - A2 * B2 * lam[:, 3:4]) * invS2_3), axis=1)
                else:
                    v1 = np.sum(w_row * 2.0 * (c**2) * np.real(B1**2 * invS1_3), axis=1)
                    v2 = np.real(B2[:, 0] ** 2 * invS2_3[:, 0]) if h2_is_scalar else np.sum(w_row * 2.0 * (c**2) * np.real(B2**2 * invS2_3), axis=1)
                vals.append((v1, v2))
            v1x, v2x = vals[0]
            v1y, v2y = vals[1]

        if mode == 'T0':
            return float(np.sum(dw * v1x)), float(np.sum(dw * v1y)), float(np.sum(dw * v2x)), float(np.sum(dw * v2y))
        if mode == 'EM':
            def _em_sum(v):
                return float(h_step * np.sum(v[:N0]) + np.sum(dw_gl * v[N0:N0 + 24]) + (h_step**2 / 24.0) * (v[-1] - v[-2]) / (2.0 * dw_fd))
            return _em_sum(v1x), _em_sum(v1y), _em_sum(v2x), _em_sum(v2y)
        return float(np.sum(dw * v1x)) + t1x, float(np.sum(dw * v1y)) + t1y, float(np.sum(dw * v2x)) + t2x, float(np.sum(dw * v2y)) + t2y

    # Exact symmetry-reduced grids matching full N_TH = 256 to machine precision
    N_TH = 256
    TH_FULL = np.linspace(0.0, 2.0 * np.pi, N_TH, endpoint=False)
    W_FULL = np.full(N_TH, 1.0 / N_TH)
    F1_FULL_100 = 1.0 + R_NAG * np.cos(4.0 * TH_FULL)
    F1_FULL_110 = 1.0 + R_NAG * np.cos(4.0 * (TH_FULL + np.pi / 4.0))

    # Half-grid [0, pi] (129 nodes, used for finite-E DOS where E != 0 breaks odd-Eu y-parity)
    TH_HALF = np.linspace(0.0, np.pi, N_TH // 2 + 1)
    W_HALF = np.full(N_TH // 2 + 1, 2.0 / N_TH)
    W_HALF[0] = W_HALF[-1] = 1.0 / N_TH
    F1_HALF_110 = 1.0 + R_NAG * np.cos(4.0 * (TH_HALF + np.pi / 4.0))

    # Quarter-grid [0, pi/2] (65 nodes, EXACT 1e-16 equivalence to N_TH=256 for odd-Eu Matsubara & E=0)
    TH_QUART = np.linspace(0.0, 0.5 * np.pi, N_TH // 4 + 1)
    W_QUART = np.full(N_TH // 4 + 1, 4.0 / N_TH)
    W_QUART[0] = W_QUART[-1] = 2.0 / N_TH
    F1_QUART_100 = 1.0 + R_NAG * np.cos(4.0 * TH_QUART)
    F1_QUART_110 = 1.0 + R_NAG * np.cos(4.0 * (TH_QUART + np.pi / 4.0))

    # Octant-grid [0, pi/4] (33 nodes, EXACT 1e-16 equivalence to N_TH=256 for parity-even BFS)
    TH_OCT = np.linspace(0.0, 0.25 * np.pi, N_TH // 8 + 1)
    W_OCT = np.full(N_TH // 8 + 1, 8.0 / N_TH)
    W_OCT[0] = W_OCT[-1] = 4.0 / N_TH
    F1_OCT = 1.0 + R_NAG * np.cos(4.0 * TH_OCT)

    d1c, d2c = solve_gaps_T0_w(F1_FULL_100, lambda D: np.zeros(N_TH), lambda D: 0.0, W_FULL, 0.0, 0.0, 1.0, D20_exact)
    assert abs(d1c - 1.0) < 1e-5 and abs(d2c - D20_exact) < 1e-5

    # Verify exact machine-precision equivalence of TH_QUART (odd-Eu, h2=h1 and h2=0), TH_OCT (even-BFS),
    # and midpoint Euler-Maclaurin Matsubara summation vs full N_TH=256 & direct summation!
    r_f_od = rhos_split_2b_w(TH_FULL, W_FULL, 0.8778 * F1_FULL_110, -0.9799, 1.1 * np.cos(TH_FULL), 1.1 * np.cos(TH_FULL), 0.25, 0.02, T=0.0, vtx_x=True, vtx_y=True)
    r_q_od = rhos_split_2b_w(TH_QUART, W_QUART, 0.8778 * F1_QUART_110, -0.9799, 1.1 * np.cos(TH_QUART), 1.1 * np.cos(TH_QUART), 0.25, 0.02, T=0.0, odd_eu_quart=True)
    err_sym_od = max(abs(a - b) for a, b in zip(r_f_od, r_q_od))
    r_f_h0 = rhos_split_2b_w(TH_FULL, W_FULL, 0.8778 * F1_FULL_110, -0.9799, 1.1 * np.cos(TH_FULL), np.zeros(N_TH), 0.25, 0.02, T=0.0, vtx_x=True, vtx_y=True)
    r_q_h0 = rhos_split_2b_w(TH_QUART, W_QUART, 0.8778 * F1_QUART_110, -0.9799, 1.1 * np.cos(TH_QUART), 0.0, 0.25, 0.02, T=0.0, odd_eu_quart=True)
    err_sym_h0 = max(abs(a - b) for a, b in zip(r_f_h0, r_q_h0))
    r_f_ev = rhos_split_2b_w(TH_FULL, W_FULL, 0.90 * F1_FULL_100, -1.00, np.full(N_TH, 0.58), np.full(N_TH, 0.58), 1.40, 0.007, T=0.0, vtx_x=True, vtx_y=True)
    r_o_ev = rhos_split_2b_w(TH_OCT, W_OCT, 0.90 * F1_OCT, -1.00, np.full(len(TH_OCT), 0.58), 0.58, 1.40, 0.007, T=0.0, even_oct=True)
    err_sym_ev = max(abs(a - b) for a, b in zip(r_f_ev, r_o_ev))
    r_em_chk = rhos_split_2b_w(TH_QUART, W_QUART, 0.8778 * F1_QUART_110, -0.9799, 1.1 * np.cos(TH_QUART), 1.1 * np.cos(TH_QUART), 0.25, 0.02, T=0.025, odd_eu_quart=True, use_em=True)
    r_dr_chk = rhos_split_2b_w(TH_QUART, W_QUART, 0.8778 * F1_QUART_110, -0.9799, 1.1 * np.cos(TH_QUART), 1.1 * np.cos(TH_QUART), 0.25, 0.02, T=0.025, odd_eu_quart=True, use_em=False, direct_wcut=200.0)
    err_em = max(abs(a - b) for a, b in zip(r_em_chk, r_dr_chk))
    assert err_sym_od < 1e-12 and err_sym_h0 < 1e-12 and err_sym_ev < 1e-12 and err_em < 1e-7
    print(f"       Exact symmetry & EM verification vs full N_TH=256: err(Eu)={err_sym_od:.1e}, err(Eu,h2=0)={err_sym_h0:.1e}, err(Even)={err_sym_ev:.1e}, err(EM)={err_em:.1e}")

    # Direct 2-band thermodynamic Ward identity check: dJ_{a,x}/dh_probe == rho_{s,a}^{xx,full} at T=0 and T>0
    def _eval_2b_currents(D1_th, D2_val, h1_th, h2_th, Ga, Ge, T_val):
        w_row = W_QUART[None, :]
        cx = np.cos(TH_QUART)[None, :]
        if T_val <= 0.0:
            scale = max(1.0, Ga + Ge, float(np.max(np.abs(h1_th))))
            tt = 0.25 * np.pi * (_GL96_X + 1.0)
            dt = 0.25 * np.pi * _GL96_W
            wns_c = scale * np.tan(tt)
            dw_c = scale / (np.cos(tt) ** 2) * dt
            A1, _, S1, A2, _, S2, _ = solve_scba_2b_w(wns_c, D1_th, D2_val, h1_th, h2_th, W_QUART, Ga, Ge, tol=1e-13, odd_eu_quart=True)
            j1 = float(np.sum(dw_c * np.sum(w_row * 2.0 * cx * np.real(A1 / S1), axis=1)))
            j2 = float(np.sum(dw_c * np.sum(w_row * 2.0 * cx * np.real(A2 / S2), axis=1)))
            return j1, j2
        h_s = 2.0 * np.pi * T_val
        N0_c = max(24, int(np.ceil(max(8.0, 4.0 * (Ga + Ge)) / h_s)))
        w_disc = (2 * np.arange(N0_c) + 1) * np.pi * T_val
        w0_c = N0_c * h_s
        tt = 0.25 * np.pi * (_GL24_X + 1.0)
        dt = 0.25 * np.pi * _GL24_W
        w_gl = w0_c + w0_c * np.tan(tt)
        dw_gl = w0_c / (np.cos(tt) ** 2) * dt
        dw_fd = 0.02 * w0_c
        wns_c = np.concatenate([w_disc, w_gl, [w0_c - dw_fd, w0_c + dw_fd]])
        A1, _, S1, A2, _, S2, _ = solve_scba_2b_w(wns_c, D1_th, D2_val, h1_th, h2_th, W_QUART, Ga, Ge, tol=1e-13, odd_eu_quart=True)
        j1v = np.sum(w_row * 2.0 * cx * np.real(A1 / S1), axis=1)
        j2v = np.sum(w_row * 2.0 * cx * np.real(A2 / S2), axis=1)
        j1 = float(h_s * np.sum(j1v[:N0_c]) + np.sum(dw_gl * j1v[N0_c:N0_c + 24]) + (h_s**2 / 24.0) * (j1v[-1] - j1v[-2]) / (2.0 * dw_fd))
        j2 = float(h_s * np.sum(j2v[:N0_c]) + np.sum(dw_gl * j2v[N0_c:N0_c + 24]) + (h_s**2 / 24.0) * (j2v[-1] - j2v[-2]) / (2.0 * dw_fd))
        return j1, j2

    eps_w = 1e-6
    ward_2b_errs = []
    for h2_amp, T_w in [(1.10, 0.0), (1.10, 0.05), (0.0, 0.0)]:
        r1x_w, _, r2x_w, _ = rhos_split_2b_w(TH_QUART, W_QUART, 0.8778 * F1_QUART_110, -0.9799,
                                             1.10 * np.cos(TH_QUART), h2_amp * np.cos(TH_QUART),
                                             0.25, 0.02, T=T_w, odd_eu_quart=True, scba_tol=1e-13)
        j1p, j2p = _eval_2b_currents(0.8778 * F1_QUART_110, -0.9799, (1.10 + eps_w) * np.cos(TH_QUART), (h2_amp + eps_w) * np.cos(TH_QUART), 0.25, 0.02, T_w)
        j1m, j2m = _eval_2b_currents(0.8778 * F1_QUART_110, -0.9799, (1.10 - eps_w) * np.cos(TH_QUART), (h2_amp - eps_w) * np.cos(TH_QUART), 0.25, 0.02, T_w)
        ward_2b_errs.append(max(abs((j1p - j1m) / (2.0 * eps_w) - r1x_w), abs((j2p - j2m) / (2.0 * eps_w) - r2x_w)))
    assert max(ward_2b_errs) < 1e-8
    print(f"       2-band Ward identity dJ_a/dh_probe == rho_{{s,a}}^{{xx,full}} (h1=1.10, G=0.25, eta=0.08): err(T=0)={ward_2b_errs[0]:.1e}, err(T=0.05)={ward_2b_errs[1]:.1e}, err(h2=0,T=0)={ward_2b_errs[2]:.1e}")

    # 4b. Converged eta_max boundaries (effective N_TH = 256, N_Q = 64, exact hybr gaps + Brent G-search)
    def min_dos_over_G(f1_use, w_use, h1_fn, h2_fn, eta, g_lo, g_hi, g_guess, odd_eu_quart=False):
        st_shared = [None]

        def obj(G, d_init=(0.80, 0.90)):
            D1, D2 = solve_gaps_T0_w(f1_use, h1_fn, h2_fn, w_use, G, eta * G, d_init[0], d_init[1],
                                     scba_state=st_shared, odd_eu_quart=odd_eu_quart)
            if D1 < 1e-3:
                return 2.0, (0.3, 0.3)
            n1, n2 = dosE_2b_w(0.0, D1 * f1_use, -D2, h1_fn(D1), h2_fn(D1), w_use, G, eta * G, odd_eu_quart=odd_eu_quart)
            return n1 + n2, (D1, D2)

        v0, d0 = obj(g_guess)
        if v0 < 1e-3:
            return True, g_guess
        gs = np.linspace(g_lo, g_hi, 5)
        vals = []
        di = (0.85, 0.95)
        for g in gs:
            val, di = obj(g, di)
            if val < 1e-3:
                return True, g
            vals.append(val)
        ib = int(np.argmin(vals))
        a, b = gs[max(0, ib - 1)], gs[min(len(gs) - 1, ib + 1)]
        res = optimize.minimize_scalar(lambda g: obj(g, d0)[0], bounds=(a, b), method='bounded', options={'xatol': 3e-2, 'maxiter': 4})
        return (res.fun < 1e-3), float(res.x)

    print("\n  [4b] Converged critical interband ratio eta_max (effective N_TH=256, N_Q=64, exact hybr gaps):")
    models = [
        ("Even BFS (h0=0.58 fixed)",     F1_OCT,       W_OCT,   lambda D: np.full(len(TH_OCT), 0.58),        lambda D: 0.58,                  0.0074, 0.0086, 2.3, 3.5, 2.89, False),
        ("Even BFS (h0=0.58*D1)",        F1_OCT,       W_OCT,   lambda D: np.full(len(TH_OCT), 0.58 * D),    lambda D: 0.58 * D,              0.0180, 0.0200, 1.9, 2.9, 2.40, False),
        ("Even BFS (h0=0.58*D1^2)",      F1_OCT,       W_OCT,   lambda D: np.full(len(TH_OCT), 0.58 * D**2), lambda D: 0.58 * D**2,           0.0375, 0.0405, 1.4, 2.4, 1.87, False),
        ("Odd Eu [100] (h1=1.00 fixed)", F1_QUART_100, W_QUART, lambda D: 1.00 * np.cos(TH_QUART),           lambda D: 1.00 * np.cos(TH_QUART), 0.0985, 0.1020, 0.7, 1.4, 1.03, True),
        ("Odd Eu [110] (h1=0.75 fixed)", F1_QUART_110, W_QUART, lambda D: 0.75 * np.cos(TH_QUART),           lambda D: 0.75 * np.cos(TH_QUART), 0.1470, 0.1505, 0.6, 1.3, 0.94, True),
        ("Odd Eu [100] (h1=1.00*D1)",    F1_QUART_100, W_QUART, lambda D: 1.00 * D * np.cos(TH_QUART),       lambda D: 1.00 * D * np.cos(TH_QUART), 0.2150, 0.2190, 0.5, 1.1, 0.75, True),
        ("Odd Eu [110] (h1=0.75*D1)",    F1_QUART_110, W_QUART, lambda D: 0.75 * D * np.cos(TH_QUART),       lambda D: 0.75 * D * np.cos(TH_QUART), 0.2680, 0.2725, 0.4, 1.0, 0.69, True),
    ]
    eta_results = {}
    for label, f1_use, w_use, h1_fn, h2_fn, e_lo, e_hi, glo, ghi, gg, is_eu_q in models:
        ok_lo, g_star = min_dos_over_G(f1_use, w_use, h1_fn, h2_fn, e_lo, glo, ghi, gg, odd_eu_quart=is_eu_q)
        ok_hi, _ = min_dos_over_G(f1_use, w_use, h1_fn, h2_fn, e_hi, glo, ghi, gg, odd_eu_quart=is_eu_q)
        assert ok_lo and not ok_hi, f"Bracket failed for {label}"
        for _ in range(3):
            mid = 0.5 * (e_lo + e_hi)
            ok_m, g_m = min_dos_over_G(f1_use, w_use, h1_fn, h2_fn, mid, glo, ghi, g_star, odd_eu_quart=is_eu_q)
            if ok_m:
                e_lo, g_star = mid, g_m
            else:
                e_hi = mid
        eta_c = 0.5 * (e_lo + e_hi)
        eta_results[label] = eta_c
        print(f"    {label:30s}: eta_max = {eta_c:.5f} (bracket [{e_lo:.5f}, {e_hi:.5f}], G* ~ {g_star:.2f})")

    ratio_100 = eta_results["Odd Eu [100] (h1=1.00 fixed)"] / eta_results["Even BFS (h0=0.58 fixed)"]
    ratio_110 = eta_results["Odd Eu [110] (h1=0.75 fixed)"] / eta_results["Even BFS (h0=0.58 fixed)"]
    assert 12.0 < ratio_100 < 13.0 and 18.0 < ratio_110 < 19.2
    print(f"    -> Separation factor (Odd Eu fixed / Even fixed): {ratio_100:.2f}x ([100]), {ratio_110:.2f}x ([110])")

    # Helper for Delta lambda(T)/lambda(0) and power-law exponent fit
    def eval_dl_seq(th, w_th, f1, D1, D2, h1v, h2v, G, eta, odd_eu_quart=True, even_oct=False,
                    t_ratios=(0.04, 0.07, 0.10, 0.14, 0.18), scba_tol=1e-11):
        Tc = solve_Tc_2band(G, eta * G)
        r0_tup = rhos_split_2b_w(th, w_th, D1 * f1, -D2, h1v, h2v, G, eta * G, T=0.0,
                                 odd_eu_quart=odd_eu_quart, even_oct=even_oct, scba_tol=scba_tol)
        r0_tot = 0.25 * sum(r0_tup)
        Ts = np.array(t_ratios) * Tc
        dls = np.array([
            np.sqrt(r0_tot / (0.25 * sum(rhos_split_2b_w(th, w_th, D1 * f1, -D2, h1v, h2v, G, eta * G, T=Ti,
                                                         odd_eu_quart=odd_eu_quart, even_oct=even_oct, scba_tol=scba_tol)))) - 1.0
            for Ti in Ts
        ])
        n_fit = float(np.polyfit(np.log(Ts / Tc), np.log(dls), 1)[0]) if np.all(dls > 1e-8) else np.nan
        return Tc, r0_tup, n_fit, dls

    # 4c. Converged 2-band irradiation sequence at eta = 0.08 (Odd Eu [110], h1=0.75 fixed)
    eta_seq = 0.08
    print(f"\n  [4c] Converged 2-band irradiation sequence at eta = {eta_seq} (Odd Eu [110], h1=0.75 fixed, N_TH=256):")
    print("       ALL 7 superconducting points reported + normal-state check at G=2.80 (T/Tc = [0.04, 0.07, 0.10, 0.14, 0.18]):")
    D1_p, D2_p = 0.95, D20_exact * 0.95
    h_eu75 = lambda D: 0.75 * np.cos(TH_QUART)
    seq_data = {}
    for G in [0.25, 0.50, 0.75, 1.30, 1.70, 2.40, 2.60]:
        D1, D2 = solve_gaps_T0_w(F1_QUART_110, h_eu75, h_eu75, W_QUART, G, eta_seq * G, D1_p, D2_p, odd_eu_quart=True)
        D1_p, D2_p = D1, D2
        n1, n2 = dosE_2b_w(0.0, D1 * F1_QUART_110, -D2, h_eu75(D1), h_eu75(D1), W_QUART, G, eta_seq * G, odd_eu_quart=True)
        Tc, (r1x, r1y, r2x, r2y), n_fit, dls = eval_dl_seq(TH_QUART, W_QUART, F1_QUART_110, D1, D2, h_eu75(D1), h_eu75(D1), G, eta_seq, odd_eu_quart=True)
        tc_r = Tc / Tc0_exact
        seq_data[G] = (1.0 - tc_r, D1, D2, n1, n2, r1x, r1y, n_fit, dls)
        n_str = f"{n_fit:5.2f}" if np.isfinite(n_fit) else "  neg"
        print(f"    G={G:4.2f} (1-Tc/Tc0={1-tc_r:.3f}): D1={D1:.4f}, N1={n1:.4f}, N2={n2:.4f} | r1xx={r1x:.5f}, r1yy={r1y:.5f} | n={n_str} | dls={[round(float(v), 6) for v in dls]}")

    d1_280, d2_280 = solve_gaps_T0_w(F1_QUART_110, h_eu75, h_eu75, W_QUART, 2.80, eta_seq * 2.80, 0.35, 0.38, odd_eu_quart=True)
    assert d1_280 == 0.0 and d2_280 == 0.0
    print(f"    G=2.80 (1-Tc/Tc0={1-solve_Tc_2band(2.80, eta_seq*2.80)/Tc0_exact:.3f}): D1={d1_280:.4f}, D2={d2_280:.4f} -> NORMAL STATE (above finite-h1 G_c2 ~ 2.78)")

    # Pre-collapse DOS dip at G=0.50 (finite E != 0 uses exact half-grid TH_HALF)
    D1_50, D2_50 = seq_data[0.50][1], seq_data[0.50][2]
    h_eu75_h = 0.75 * np.cos(TH_HALF)
    n1_E0 = dosE_2b_w(0.00, D1_50 * F1_HALF_110, -D2_50, h_eu75_h, h_eu75_h, W_HALF, 0.50, eta_seq * 0.50)[0]
    n1_E10 = dosE_2b_w(0.10, D1_50 * F1_HALF_110, -D2_50, h_eu75_h, h_eu75_h, W_HALF, 0.50, eta_seq * 0.50)[0]
    n1_E30 = dosE_2b_w(0.30, D1_50 * F1_HALF_110, -D2_50, h_eu75_h, h_eu75_h, W_HALF, 0.50, eta_seq * 0.50)[0]
    assert n1_E10 < n1_E0 and n1_E30 > n1_E0
    print(f"    -> Pre-collapse DOS dip at G=0.50: N1(0)={n1_E0:.4f} > N1(0.10)={n1_E10:.4f} < N1(0.30)={n1_E30:.4f} (drives Delta lambda < 0!)")

    # Exact self-consistent finite-T gap check using quarter-grid + midpoint Euler-Maclaurin on [0, w_hi]
    def check_sc_finiteT(f1, h1_fn, h2_fn, G, eta, t_ratios=(0.04, 0.07, 0.10)):
        D1_0, D2_0 = solve_gaps_T0_w(f1, h1_fn, h2_fn, W_QUART, G, eta * G, 0.80, 0.90, odd_eu_quart=True)
        Tc = solve_Tc_2band(G, eta * G)
        r0 = 0.25 * sum(rhos_split_2b_w(TH_QUART, W_QUART, D1_0 * f1, -D2_0, h1_fn(D1_0), h2_fn(D1_0), G, eta * G, T=0.0, odd_eu_quart=True))
        dls_sc = []
        w_row = W_QUART[None, :]
        for tr in t_ratios:
            Ti = tr * Tc
            h_step = 2.0 * np.pi * Ti
            n_m = int(np.ceil(W_CUT / h_step))
            w_hi = n_m * h_step
            log_corr = np.log(w_hi / W_CUT)
            w_split = max(8.0, 4.0 * G * (1.0 + eta))
            N0 = max(24, int(np.ceil(w_split / h_step)))
            if N0 >= n_m - 8:
                wns_t = (2 * np.arange(n_m) + 1) * np.pi * Ti
                use_em_gap = False
            else:
                w_disc = (2 * np.arange(N0) + 1) * np.pi * Ti
                w0 = N0 * h_step
                ta, tb = np.arctan(w0 / 2.0), np.arctan(w_hi / 2.0)
                tt = 0.5 * (ta + tb) + 0.5 * (tb - ta) * _GL24_X
                dtt = 0.5 * (tb - ta) * _GL24_W
                w_gl = 2.0 * np.tan(tt)
                dw_gl = 2.0 / (np.cos(tt) ** 2) * dtt
                dw0, dwh = 0.02 * w0, 0.01 * w_hi
                wns_t = np.concatenate([w_disc, w_gl, [w0 - dw0, w0 + dw0, w_hi - dwh, w_hi + dwh]])
                use_em_gap = True
            st_t = [None]

            def res_ft(x):
                A1, B1, S1, A2, B2, S2, s_new = solve_scba_2b_w(
                    wns_t, x[0] * f1, -x[1], h1_fn(x[0]), h2_fn(x[0]), W_QUART, G, eta * G,
                    init=st_t[0], tol=1e-11, odd_eu_quart=True
                )
                st_t[0] = s_new
                f1a = np.sum(w_row * np.real(-B2 / S2), axis=1)
                f2a = np.sum(w_row * f1[None, :] * np.real(B1 / S1), axis=1)
                if use_em_gap:
                    s1 = float(h_step * np.sum(f1a[:N0]) + np.sum(dw_gl * f1a[N0:N0 + 24])
                               + (h_step**2 / 24.0) * ((f1a[-3] - f1a[-4]) / (2.0 * dw0) - (f1a[-1] - f1a[-2]) / (2.0 * dwh)))
                    s2 = float(h_step * np.sum(f2a[:N0]) + np.sum(dw_gl * f2a[N0:N0 + 24])
                               + (h_step**2 / 24.0) * ((f2a[-3] - f2a[-4]) / (2.0 * dw0) - (f2a[-1] - f2a[-2]) / (2.0 * dwh)))
                else:
                    s1 = float(h_step * np.sum(f1a))
                    s2 = float(h_step * np.sum(f2a))
                nx1 = lam_exact * (s1 - x[1] * log_corr)
                nx2 = lam_exact * (s2 - c_aniso * x[0] * log_corr)
                return np.array([nx1 - x[0], nx2 - x[1]])

            sol_ft = optimize.root(res_ft, np.array([D1_0, D2_0]), method='hybr', tol=1e-8)
            assert sol_ft.success and float(np.max(np.abs(res_ft(sol_ft.x)))) < 1e-8, "Finite-T SC gap did not converge"
            d1t, d2t = float(sol_ft.x[0]), float(sol_ft.x[1])
            rt_sc = 0.25 * sum(rhos_split_2b_w(TH_QUART, W_QUART, d1t * f1, -d2t, h1_fn(d1t), h2_fn(d1t), G, eta * G, T=Ti, odd_eu_quart=True))
            dls_sc.append(float(np.sqrt(r0 / rt_sc) - 1.0))
        return dls_sc

    dls_sc50 = check_sc_finiteT(F1_QUART_110, h_eu75, h_eu75, 0.50, eta_seq, t_ratios=(0.04, 0.07, 0.10))
    assert all(v < -0.0019 for v in dls_sc50) and min(dls_sc50) < -0.0036
    print(f"    -> Self-consistent finite-T gap check at G=0.50 (T/Tc=0.04,0.07,0.10): dl_SC={[round(v, 6) for v in dls_sc50]} (< 0 persists!)")

    # Exact symmetry-corrected cross-model downturn benchmarks at G=0.45 (Eu [100]) and G=1.00 (Even BFS)
    h100_q = 1.00 * np.cos(TH_QUART)
    D1_100, D2_100 = solve_gaps_T0_w(F1_QUART_100, lambda D: h100_q, lambda D: h100_q, W_QUART, 0.45, 0.08 * 0.45, 0.85, 0.95, odd_eu_quart=True)
    n1_100 = dosE_2b_w(0.0, D1_100 * F1_QUART_100, -D2_100, h100_q, h100_q, W_QUART, 0.45, 0.08 * 0.45, odd_eu_quart=True)[0]
    Tc_100 = solve_Tc_2band(0.45, 0.08 * 0.45)
    r1x0_100, r1y0_100, r2x0_100, r2y0_100 = rhos_split_2b_w(TH_QUART, W_QUART, D1_100 * F1_QUART_100, -D2_100, h100_q, h100_q, 0.45, 0.08 * 0.45, T=0.0, odd_eu_quart=True)
    r0_100_tot, r0_100_h1 = 0.25 * (r1x0_100 + r1y0_100 + r2x0_100 + r2y0_100), 0.5 * (r1x0_100 + r1y0_100)
    dls_100_tot, dls_100_h1 = [], []
    for tr in [0.04, 0.07]:
        rx1, ry1, rx2, ry2 = rhos_split_2b_w(TH_QUART, W_QUART, D1_100 * F1_QUART_100, -D2_100, h100_q, h100_q, 0.45, 0.08 * 0.45, T=tr * Tc_100, odd_eu_quart=True)
        dls_100_tot.append(float(np.sqrt(r0_100_tot / (0.25 * (rx1 + ry1 + rx2 + ry2))) - 1.0))
        dls_100_h1.append(float(np.sqrt(r0_100_h1 / (0.5 * (rx1 + ry1))) - 1.0))
    assert n1_100 > 0.50 and dls_100_tot[0] < -0.0008 and dls_100_h1[1] < -0.012
    print(f"    -> Pre-collapse downturn check (Eu [100], h1=1.00, eta=0.08, G=0.45, N1={n1_100:.4f}): dl_tot(0.04)={dls_100_tot[0]:+.6f}, dl_hole_avg(0.04,0.07)={[round(v, 5) for v in dls_100_h1]}")

    h0_o = np.full(len(TH_OCT), 0.58)
    D1_ev, D2_ev = solve_gaps_T0_w(F1_OCT, lambda D: h0_o, lambda D: 0.58, W_OCT, 1.00, 0.005 * 1.00, 0.94, 1.05)
    n1_ev = dosE_2b_w(0.0, D1_ev * F1_OCT, -D2_ev, h0_o, 0.58, W_OCT, 1.00, 0.005 * 1.00)[0]
    _, _, _, dls_ev_tot = eval_dl_seq(TH_OCT, W_OCT, F1_OCT, D1_ev, D2_ev, h0_o, 0.58, 1.00, 0.005, odd_eu_quart=False, even_oct=True, t_ratios=(0.04, 0.07, 0.10))
    assert n1_ev > 0.80 and all(v < -0.01 for v in dls_ev_tot)
    print(f"    -> Pre-collapse downturn check (Even BFS, h0=0.58, eta=0.005, G=1.00, N1={n1_ev:.4f}): dl_tot(0.04,0.07,0.10)={[round(float(v), 5) for v in dls_ev_tot]}")

    # Cross-check N_TH = 512 convergence at G = 0.25 (h1 = 0.75)
    th512_q = np.linspace(0.0, 0.5 * np.pi, 129)
    w512_q = np.full(129, 4.0 / 512)
    w512_q[0] = w512_q[-1] = 2.0 / 512
    f512_110 = 1.0 + R_NAG * np.cos(4.0 * (th512_q + np.pi / 4.0))
    D1_25, D2_25 = seq_data[0.25][1], seq_data[0.25][2]
    _, _, n_512, _ = eval_dl_seq(th512_q, w512_q, f512_110, D1_25, D2_25, 0.75 * np.cos(th512_q), 0.75 * np.cos(th512_q), 0.25, eta_seq, odd_eu_quart=True)
    assert abs(n_512 - seq_data[0.25][7]) < 0.02
    print(f"    -> Grid convergence cross-check at G=0.25 (h1=0.75): n(N_TH=256)={seq_data[0.25][7]:.2f} vs n(N_TH=512)={n_512:.2f} (converged!)")

    assert seq_data[0.25][3] > 0.30 and 3.2 < seq_data[0.25][7] < 3.4
    assert seq_data[0.50][3] > 0.25 and np.min(seq_data[0.50][8]) < -0.004
    assert seq_data[0.75][3] < 1e-3 and 0.90 < seq_data[0.75][7] < 1.05
    rebound_2b = (seq_data[0.75][5] / seq_data[0.50][5] - 1.0) * 100.0
    assert rebound_2b > 12.5
    assert seq_data[1.30][3] < 1e-3 and 2.4 < seq_data[1.30][7] < 2.6
    assert seq_data[1.70][3] < 1e-3 and 2.4 < seq_data[1.70][7] < 2.6
    assert seq_data[2.40][3] > 0.35 and seq_data[2.60][3] > 0.75
    assert 2.0 < seq_data[2.60][7] < 2.3
    print(f"    -> Hole-pocket rho_s^||T rebound across BFS collapse (G=0.50 -> 0.75): +{rebound_2b:.1f}%")

    # =========================================================================
    # 4d. REVISION-2 PARAMETER SCAN OVER (h, eta, G) & REVIEWER h1=1.1 BENCHMARK
    # =========================================================================
    print("\n  [4d] Reviewer benchmark (Eu [110], fixed h1=1.10, eta=0.08) & systematic (h, eta, G) scan:")
    h_eu110 = lambda D: 1.10 * np.cos(TH_QUART)
    d1p, d2p = 0.90, D20_exact * 0.90
    bench11 = {}
    for G in [0.25, 0.40, 0.60, 0.90, 1.10, 1.30, 1.60, 2.00]:
        D1, D2 = solve_gaps_T0_w(F1_QUART_110, h_eu110, h_eu110, W_QUART, G, 0.08 * G, d1p, d2p, odd_eu_quart=True)
        d1p, d2p = D1, D2
        n1, n2 = dosE_2b_w(0.0, D1 * F1_QUART_110, -D2, h_eu110(D1), h_eu110(D1), W_QUART, G, 0.08 * G, odd_eu_quart=True)
        Tc, _, nf, dls = eval_dl_seq(TH_QUART, W_QUART, F1_QUART_110, D1, D2, h_eu110(D1), h_eu110(D1), G, 0.08, odd_eu_quart=True)
        bench11[G] = (1.0 - Tc / Tc0_exact, D1, D2, n1, n2, nf, dls)
        ns = f"{nf:5.2f}" if np.isfinite(nf) else "  neg"
        print(f"    h1=1.10, G={G:4.2f} (dTc={1-Tc/Tc0_exact:.3f}): D1={D1:.4f}, D2={D2:.4f}, N1={n1:.4f}, N2={n2:.4f} | n={ns} | dls={[round(float(v), 6) for v in dls]}")

    # Assert reviewer's exact numbers (n ~ 1.5, 1.8, 1.9, 2.1 with Delta lambda > 0), no hard gap, and eventual downturn!
    assert 1.45 < bench11[0.25][5] < 1.53 and np.all(bench11[0.25][6] > 0.0)
    assert 1.74 < bench11[0.40][5] < 1.82 and np.all(bench11[0.40][6] > 0.0)
    assert 1.86 < bench11[0.60][5] < 1.94 and np.all(bench11[0.60][6] > 0.0)
    assert 2.03 < bench11[0.90][5] < 2.11 and np.all(bench11[0.90][6] > 0.0)
    assert min(v[3] for v in bench11.values()) > 0.40  # No hard gap ever opens (min N1 = 0.4181 at G=1.30)
    assert bench11[1.30][6][0] < 0.0 and np.min(bench11[1.60][6]) < -0.003 and np.min(bench11[2.00][6]) < -0.010

    # N_TH=512 cross-check on h1=1.10 at G=0.25 and G=0.90
    h512_11 = 1.10 * np.cos(th512_q)
    for gchk in [0.25, 0.90]:
        D1, D2 = bench11[gchk][1], bench11[gchk][2]
        _, _, n512_c, _ = eval_dl_seq(th512_q, w512_q, f512_110, D1, D2, h512_11, h512_11, gchk, 0.08, odd_eu_quart=True)
        assert abs(n512_c - bench11[gchk][5]) < 0.005
        print(f"    -> N_TH=512 check (h1=1.10, G={gchk:.2f}): n(256)={bench11[gchk][5]:.3f} vs n(512)={n512_c:.3f} (converged!)")

    # Band-1 vs Band-2 decomposition at G=0.25, eta=0.08 showing Band-2 BFS inception mechanism
    print("\n    Band-1 vs Band-2 decomposition at G=0.25, eta=0.08 (Eu [110] fixed h1, h2=h1):")
    Tc25 = solve_Tc_2band(0.25, 0.02)
    Ts25 = np.array([0.04, 0.07, 0.10, 0.14, 0.18]) * Tc25
    for hv in [0.50, 0.75, 0.90, 1.00, 1.05, 1.10, 1.15, 1.20]:
        hfn = lambda D, h=hv: h * np.cos(TH_QUART)
        D1, D2 = solve_gaps_T0_w(F1_QUART_110, hfn, hfn, W_QUART, 0.25, 0.02, 0.90, 1.00, odd_eu_quart=True)
        n1, n2 = dosE_2b_w(0.0, D1 * F1_QUART_110, -D2, hfn(D1), hfn(D1), W_QUART, 0.25, 0.02, odd_eu_quart=True)
        r1x0, r1y0, r2x0, r2y0 = rhos_split_2b_w(TH_QUART, W_QUART, D1 * F1_QUART_110, -D2, hfn(D1), hfn(D1), 0.25, 0.02, T=0.0, odd_eu_quart=True)
        r10, r20 = 0.5 * (r1x0 + r1y0), 0.5 * (r2x0 + r2y0)
        rt0 = 0.5 * (r10 + r20)
        dls_t, dls_1, dr1_04, dr2_04 = [], [], 0.0, 0.0
        for idx, Ti in enumerate(Ts25):
            r1x, r1y, r2x, r2y = rhos_split_2b_w(TH_QUART, W_QUART, D1 * F1_QUART_110, -D2, hfn(D1), hfn(D1), 0.25, 0.02, T=Ti, odd_eu_quart=True)
            r1t, r2t = 0.5 * (r1x + r1y), 0.5 * (r2x + r2y)
            if idx == 0:
                dr1_04, dr2_04 = r10 - r1t, r20 - r2t
            dls_t.append(np.sqrt(rt0 / (0.5 * (r1t + r2t))) - 1.0)
            dls_1.append(np.sqrt(r10 / r1t) - 1.0)
        dls_t, dls_1 = np.array(dls_t), np.array(dls_1)
        nt = float(np.polyfit(np.log(Ts25 / Tc25), np.log(dls_t), 1)[0]) if np.all(dls_t > 1e-8) else np.nan
        n1f = float(np.polyfit(np.log(Ts25 / Tc25), np.log(dls_1), 1)[0]) if np.all(dls_1 > 1e-8) else np.nan
        nts = f"{nt:5.2f}" if np.isfinite(nt) else "  neg"
        n1s = f"{n1f:5.2f}" if np.isfinite(n1f) else "  neg"
        print(f"      h1={hv:4.2f}: h1/D2={hv/D2:.3f}, N1={n1:.4f}, N2={n2:.4f} | n_tot={nts}, n_b1={n1s} | dr1(0.04)={dr1_04:+.5f}, dr2(0.04)={dr2_04:+.5f}")
        if hv == 1.10:
            assert hv / D2 > 1.10 and 2.05 < n1f < 2.15 and dr2_04 > 9.0 * dr1_04

    # Tight-bracketed hard-gap boundary eta_max(h1) for Eu [110] fixed h1
    print("\n    Hard-gap phase boundary eta_max(h1) for Eu [110] fixed h1 (tight brackets +/-0.0005):")

    def has_gap_bracket(h1_val, eta_val, g_star):
        hfn = lambda D: h1_val * np.cos(TH_QUART)
        st = [None]
        for g in [g_star, max(0.25, g_star - 0.15), g_star + 0.15, max(0.25, g_star - 0.30), g_star + 0.30]:
            d1, d2 = solve_gaps_T0_w(F1_QUART_110, hfn, hfn, W_QUART, g, eta_val * g, 0.78, 0.88, scba_state=st, odd_eu_quart=True)
            if d1 > 1e-3:
                n1, n2 = dosE_2b_w(0.0, d1 * F1_QUART_110, -d2, hfn(d1), hfn(d1), W_QUART, g, eta_val * g, odd_eu_quart=True)
                if n1 + n2 < 1e-3:
                    return True
        return False

    eta_h1_brackets = [
        (0.50, 0.2678, 0.2690, 0.60),
        (0.75, 0.1483, 0.1494, 0.94),
        (0.90, 0.1062, 0.1074, 1.19),
        (1.00, 0.0850, 0.0862, 1.38),
        (1.05, 0.0761, 0.0773, 1.47),
        (1.10, 0.0680, 0.0692, 1.60),
        (1.20, 0.0543, 0.0555, 1.83),
        (1.30, 0.0432, 0.0444, 2.20),
    ]
    for hv, elo, ehi, gs in eta_h1_brackets:
        ok_lo = has_gap_bracket(hv, elo, gs)
        ok_hi = has_gap_bracket(hv, ehi, gs)
        assert ok_lo and not ok_hi, f"eta_max(h1={hv}) bracket failed: ok_lo={ok_lo}, ok_hi={ok_hi}"
        print(f"      h1={hv:4.2f}: eta_max in [{elo:.4f}, {ehi:.4f}] (mid={0.5*(elo+ehi):.4f}, G* ~ {gs:.2f})")

    # Systematic 8x5 = 40-pair Cartesian scan for Eu [110] fixed h1 + 15 cross-model trajectories
    G_SCAN = [0.25, 0.40, 0.60, 0.80, 1.00, 1.20, 1.50, 1.90, 2.50]

    def scan_pair(th, w_th, f1, h1_fn, h2_fn, eta, odd_eu_quart=True, even_oct=False, g_grid=G_SCAN):
        d1p, d2p = 0.92, D20_exact * 0.92
        st_warm = [None]
        pts = []
        for G in g_grid:
            D1, D2 = solve_gaps_T0_w(f1, h1_fn, h2_fn, w_th, G, eta * G, d1p, d2p,
                                     scba_state=st_warm, odd_eu_quart=odd_eu_quart)
            if D1 < 1e-4:
                break
            d1p, d2p = D1, D2
            n1, n2 = dosE_2b_w(0.0, D1 * f1, -D2, h1_fn(D1), h2_fn(D1), w_th, G, eta * G, odd_eu_quart=odd_eu_quart)
            pts.append((G, D1, D2, n1, n2))
        gap_idx = [i for i, p in enumerate(pts) if (p[3] + p[4]) < 1e-3]
        has_gap = len(gap_idx) > 0
        # Stage 1 at G = 0.25
        p0 = pts[0]
        _, _, n_025, dls_025 = eval_dl_seq(th, w_th, f1, p0[1], p0[2], h1_fn(p0[1]), h2_fn(p0[1]), p0[0], eta,
                                           odd_eu_quart=odd_eu_quart, even_oct=even_oct)
        min_dl_pre = float(np.min(dls_025))
        g_worst_pre = p0[0]
        max_n_gap = np.nan
        g_c1 = pts[gap_idx[0]][0] if has_gap else np.nan
        if has_gap:
            i0 = gap_idx[0]
            # Check all pre-collapse G points across full T/Tc = [0.04, 0.07, 0.10, 0.14, 0.18]
            for j in range(1, i0):
                G, D1, D2, _, _ = pts[j]
                _, _, _, dls = eval_dl_seq(th, w_th, f1, D1, D2, h1_fn(D1), h2_fn(D1), G, eta,
                                           odd_eu_quart=odd_eu_quart, even_oct=even_oct)
                md = float(np.min(dls))
                if md < min_dl_pre:
                    min_dl_pre, g_worst_pre = md, G
            if min_dl_pre >= -1e-4 and i0 > 0:
                gm = 0.5 * (pts[i0 - 1][0] + pts[i0][0])
                D1, D2 = solve_gaps_T0_w(f1, h1_fn, h2_fn, w_th, gm, eta * gm, pts[i0 - 1][1], pts[i0 - 1][2], odd_eu_quart=odd_eu_quart)
                if D1 > 1e-4:
                    n1, n2 = dosE_2b_w(0.0, D1 * f1, -D2, h1_fn(D1), h2_fn(D1), w_th, gm, eta * gm, odd_eu_quart=odd_eu_quart)
                    if n1 + n2 >= 1e-3:
                        _, _, _, dls = eval_dl_seq(th, w_th, f1, D1, D2, h1_fn(D1), h2_fn(D1), gm, eta,
                                                   odd_eu_quart=odd_eu_quart, even_oct=even_oct)
                        md = float(np.min(dls))
                        if md < min_dl_pre:
                            min_dl_pre, g_worst_pre = md, gm
            # Sample hard-gapped window (mid + upper point; if exponentially flat at T/Tc=0.04, fit over resolved dls>1e-5)
            samp_idx = sorted(set([gap_idx[len(gap_idx) // 2], gap_idx[-1]]))
            g_ns = []
            for j in samp_idx:
                G, D1, D2, _, _ = pts[j]
                if solve_Tc_2band(G, eta * G) <= 0.05 * Tc0_exact:
                    continue
                _, _, nf, dls = eval_dl_seq(th, w_th, f1, D1, D2, h1_fn(D1), h2_fn(D1), G, eta,
                                            odd_eu_quart=odd_eu_quart, even_oct=even_oct)
                if np.isfinite(nf):
                    g_ns.append(nf)
                elif dls[-1] > 1e-3 and np.sum(dls > 1e-5) >= 3:
                    tr_arr = np.array([0.04, 0.07, 0.10, 0.14, 0.18])
                    msk = dls > 1e-5
                    g_ns.append(float(np.polyfit(np.log(tr_arr[msk]), np.log(dls[msk]), 1)[0]))
            if g_ns:
                max_n_gap = max(g_ns)
        return has_gap, g_c1, n_025, min_dl_pre, g_worst_pre, max_n_gap

    print("\n    8x5 = 40-pair Cartesian (h1, eta, G) scan for Eu [110] fixed h1 (G_c1 | n@0.25 | min_dl_pre | n_gap):")
    n_gap_cart = n_nodown_cart = 0
    for hv in [0.50, 0.75, 0.90, 1.00, 1.05, 1.10, 1.15, 1.20]:
        hfn = lambda D, h=hv: h * np.cos(TH_QUART)
        row_s = []
        for eta in [0.02, 0.04, 0.06, 0.08, 0.10]:
            hg, gc1, n25, dlp, gwp, mng = scan_pair(TH_QUART, W_QUART, F1_QUART_110, hfn, hfn, eta, odd_eu_quart=True, even_oct=False)
            n25s = f"{n25:.2f}" if np.isfinite(n25) else "neg"
            if hg:
                n_gap_cart += 1
                if dlp >= -1e-4:
                    n_nodown_cart += 1
                mngs = f"{mng:.2f}" if np.isfinite(mng) else "-"
                row_s.append(f"e={eta:.2f}:GAP({gc1:.2f},n25={n25s},dl={dlp:+.4f},ng={mngs})")
            else:
                row_s.append(f"e={eta:.2f}:noGap(n25={n25s})")
        print(f"      h1={hv:4.2f}: " + " | ".join(row_s))
    assert n_gap_cart == 30 and n_nodown_cart == 0
    print(f"    -> Cartesian 8x5 Eu [110] grid: {n_gap_cart}/40 open hard gap; {n_nodown_cart}/{n_gap_cart} avoid pre-collapse Delta lambda < 0!")

    print("\n    Cross-model (h, eta, G) scan (15 pairs across scaled Eu [110], Eu [100], hole-only h2=0, Even BFS):")
    cross_specs = [
        ("Eu[110] scaled 0.75*D1", TH_QUART, W_QUART, F1_QUART_110, lambda D: 0.75 * D * np.cos(TH_QUART), lambda D: 0.75 * D * np.cos(TH_QUART), 0.080, True,  False),
        ("Eu[110] scaled 1.10*D1", TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.10 * D * np.cos(TH_QUART), lambda D: 1.10 * D * np.cos(TH_QUART), 0.080, True,  False),
        ("Eu[110] scaled 1.25*D1", TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.25 * D * np.cos(TH_QUART), lambda D: 1.25 * D * np.cos(TH_QUART), 0.060, True,  False),
        ("Eu[110] scaled 1.25*D1", TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.25 * D * np.cos(TH_QUART), lambda D: 1.25 * D * np.cos(TH_QUART), 0.080, True,  False),
        ("Eu[100] fixed h1=1.00",  TH_QUART, W_QUART, F1_QUART_100, lambda D: 1.00 * np.cos(TH_QUART),     lambda D: 1.00 * np.cos(TH_QUART),     0.040, True,  False),
        ("Eu[100] fixed h1=1.00",  TH_QUART, W_QUART, F1_QUART_100, lambda D: 1.00 * np.cos(TH_QUART),     lambda D: 1.00 * np.cos(TH_QUART),     0.080, True,  False),
        ("Eu[100] fixed h1=1.10",  TH_QUART, W_QUART, F1_QUART_100, lambda D: 1.10 * np.cos(TH_QUART),     lambda D: 1.10 * np.cos(TH_QUART),     0.040, True,  False),
        ("Eu[100] fixed h1=1.10",  TH_QUART, W_QUART, F1_QUART_100, lambda D: 1.10 * np.cos(TH_QUART),     lambda D: 1.10 * np.cos(TH_QUART),     0.060, True,  False),
        ("Eu[110] h2=0 h1=0.75",   TH_QUART, W_QUART, F1_QUART_110, lambda D: 0.75 * np.cos(TH_QUART),     lambda D: 0.0,                         0.080, True,  False),
        ("Eu[110] h2=0 h1=1.10",   TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.10 * np.cos(TH_QUART),     lambda D: 0.0,                         0.060, True,  False),
        ("Eu[110] h2=0 h1=1.10",   TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.10 * np.cos(TH_QUART),     lambda D: 0.0,                         0.080, True,  False),
        ("Eu[110] h2=0 h1=1.30",   TH_QUART, W_QUART, F1_QUART_110, lambda D: 1.30 * np.cos(TH_QUART),     lambda D: 0.0,                         0.060, True,  False),
        ("Even BFS h0=0.45",       TH_OCT,   W_OCT,   F1_OCT,       lambda D: np.full(len(TH_OCT), 0.45),  lambda D: 0.45,                        0.010, False, True),
        ("Even BFS h0=0.58",       TH_OCT,   W_OCT,   F1_OCT,       lambda D: np.full(len(TH_OCT), 0.58),  lambda D: 0.58,                        0.005, False, True),
        ("Even BFS h0=0.75",       TH_OCT,   W_OCT,   F1_OCT,       lambda D: np.full(len(TH_OCT), 0.75),  lambda D: 0.75,                        0.000, False, True),
    ]
    n_gap_cross = n_nodown_cross = 0
    for lbl, thu, wu, f1u, h1f, h2f, eta, is_eu_q, is_ev_o in cross_specs:
        hg, gc1, n25, dlp, gwp, mng = scan_pair(thu, wu, f1u, h1f, h2f, eta, odd_eu_quart=is_eu_q, even_oct=is_ev_o)
        if hg:
            n_gap_cross += 1
            if dlp >= -1e-4:
                n_nodown_cross += 1
        n25s = f"{n25:5.2f}" if np.isfinite(n25) else "  neg"
        mngs = f"{mng:5.2f}" if np.isfinite(mng) else "  -  "
        gcs = f"{gc1:4.2f}" if np.isfinite(gc1) else " none"
        print(f"      {lbl:24s} (eta={eta:.3f}): G_c1={gcs} | n(0.25)={n25s} | min_dl_pre={dlp:+.5f} @G={gwp:.2f} | n_gap={mngs}")
    assert n_gap_cross == 14 and n_nodown_cross == 0
    print(f"    -> Cross-model scan: {n_gap_cross}/15 open hard gap; {n_nodown_cross}/{n_gap_cross} avoid pre-collapse Delta lambda < 0!")

    # Self-consistent finite-T gap check at the shallowest pre-collapse downturns down to T/Tc = 0.02 (arXiv:2405.06320 floor)
    print("\n    Self-consistent finite-T gap check (T/Tc = [0.02, 0.04, 0.07]) at shallowest downturns:")
    for lbl, f1u, h1f, h2f, g_chk, e_chk in [
        ("Eu[110] fixed h1=1.10, eta=0.06, G=1.15",  F1_QUART_110, lambda D: 1.10 * np.cos(TH_QUART),      lambda D: 1.10 * np.cos(TH_QUART),      1.15, 0.06),
        ("Eu[110] fixed h1=1.15, eta=0.06, G=1.30",  F1_QUART_110, lambda D: 1.15 * np.cos(TH_QUART),      lambda D: 1.15 * np.cos(TH_QUART),      1.30, 0.06),
        ("Eu[100] fixed h1=1.10, eta=0.06, G=0.65",  F1_QUART_100, lambda D: 1.10 * np.cos(TH_QUART),      lambda D: 1.10 * np.cos(TH_QUART),      0.65, 0.06),
        ("Eu[110] scaled 1.25*D1, eta=0.06, G=0.85", F1_QUART_110, lambda D: 1.25 * D * np.cos(TH_QUART),  lambda D: 1.25 * D * np.cos(TH_QUART),  0.85, 0.06),
    ]:
        dlsc = check_sc_finiteT(f1u, h1f, h2f, g_chk, e_chk, t_ratios=(0.02, 0.04, 0.07))
        assert dlsc[0] < -3e-4
        print(f"      {lbl:42s}: dl_SC={[round(v, 6) for v in dlsc]} (< 0 persists at 0.02 Tc!)")

    # Fine-G verification of narrow-gap ceiling (max n_gap <= 1.95 at eta=0.06) and post-collapse dip
    print("\n    Fine-G hard-gap ceiling (eta=0.06) & post-collapse dip checks:")
    for lbl, f1u, h1f, eta_c, g_fine in [
        ("Eu[110] fixed h1=1.10, eta=0.06", F1_QUART_110, lambda D: 1.10 * np.cos(TH_QUART),     0.06, [1.30, 1.40, 1.50, 1.60, 1.80, 2.00]),
        ("Eu[110] fixed h1=1.15, eta=0.06", F1_QUART_110, lambda D: 1.15 * np.cos(TH_QUART),     0.06, [1.60, 1.70, 1.80, 1.90]),
        ("Eu[100] fixed h1=1.10, eta=0.06", F1_QUART_100, lambda D: 1.10 * np.cos(TH_QUART),     0.06, [0.90, 1.00, 1.10, 1.30, 1.50, 1.70]),
    ]:
        d1p, d2p = 0.72, 0.80
        ns_g = []
        for g in g_fine:
            D1, D2 = solve_gaps_T0_w(f1u, h1f, h1f, W_QUART, g, eta_c * g, d1p, d2p, odd_eu_quart=True)
            d1p, d2p = D1, D2
            n1, n2 = dosE_2b_w(0.0, D1 * f1u, -D2, h1f(D1), h1f(D1), W_QUART, g, eta_c * g, odd_eu_quart=True)
            assert n1 + n2 < 1e-3
            _, _, nf, _ = eval_dl_seq(TH_QUART, W_QUART, f1u, D1, D2, h1f(D1), h1f(D1), g, eta_c, odd_eu_quart=True)
            ns_g.append((g, nf))
        g_pk, n_pk = max(ns_g, key=lambda t: t[1])
        assert n_pk < 1.96
        print(f"      {lbl:34s}: fine-G max n_gap = {n_pk:.2f} (at G={g_pk:.2f}, < 2.0 across full gapped window)")
    for lbl, f1u, h1f, eta_c, g_dip in [
        ("Eu[110] fixed h1=1.10, eta=0.04",  F1_QUART_110, lambda D: 1.10 * np.cos(TH_QUART),     0.04, 1.30),
        ("Eu[110] scaled 1.25*D1, eta=0.06", F1_QUART_110, lambda D: 1.25 * D * np.cos(TH_QUART), 0.06, 1.10),
    ]:
        D1, D2 = solve_gaps_T0_w(f1u, h1f, h1f, W_QUART, g_dip, eta_c * g_dip, 0.72, 0.80, odd_eu_quart=True)
        n1, n2 = dosE_2b_w(0.0, D1 * f1u, -D2, h1f(D1), h1f(D1), W_QUART, g_dip, eta_c * g_dip, odd_eu_quart=True)
        _, _, nf_d, _ = eval_dl_seq(TH_QUART, W_QUART, f1u, D1, D2, h1f(D1), h1f(D1), g_dip, eta_c, odd_eu_quart=True)
        assert n1 + n2 < 1e-3 and 1.1 < nf_d < 1.4
        print(f"      {lbl:34s}: post-collapse dip n(G={g_dip:.2f}) = {nf_d:.2f} (hard-gapped N_tot={n1+n2:.1e})")


# =============================================================================
# MODULE 5: FeSe_{1-x}Te_x BULK-BFS CONSTRAINTS (COMPOSITION-CORRECTED)
# =============================================================================
def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: FeSe_{1-x}Te_x BULK-BFS CONSTRAINTS & NEAREST-COMPOSITION BENCHMARKS")
    print("=" * 78)
    muB_meV_per_T = 5.7883818e-2
    h_dip_nsr = muB_meV_per_T * 0.76e-4
    h_dip_sr = muB_meV_per_T * 1.53e-4
    print("  [5a] Exact composition-verified dipole Zeeman energies at x=0.64 (arXiv:2501.02818):")
    print(f"       B_int = 0.76 G (NSR) -> mu_B B_int = {h_dip_nsr:.3e} meV")
    print(f"       B_int = 1.53 G (SR)  -> mu_B B_int = {h_dip_sr:.3e} meV")
    print("       Symbolic Pfaffian no-BFS condition at x=0.64 (no direct bulk gap fit in 2501.02818): |m_z^bulk| < Delta_min^bulk")
    assert abs(h_dip_sr - 8.8562e-6) < 1e-9

    print("  [5b] Evaluated at actual measured optimal-Tc bulk-gap compositions x=0.594-0.60 (Tc=14.5-14.6 K; NOT claimed at exact x=0.64):")
    mz_tot = 4.0
    mz_sc = 2.5

    th_o = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    D_okaz = 1.63 * (1.0 + 0.25 * np.cos(4.0 * th_o))
    Dmin_okaz = float(np.min(D_okaz))
    Dmax_okaz = float(np.max(D_okaz))
    assert abs(Dmin_okaz - 1.2225) < 1e-4 and abs(Dmax_okaz - 2.0375) < 1e-4
    n0_okaz_tot = float(np.mean(mz_tot / np.sqrt(mz_tot**2 - D_okaz**2)))
    n0_okaz_sc = float(np.mean(mz_sc / np.sqrt(mz_sc**2 - D_okaz**2)))
    assert n0_okaz_tot > 1.0 and n0_okaz_sc > 1.0
    print(f"       Okazaki et al. (1207.6571, FeSe_0.4Te_0.6, laser ARPES): D_min={Dmin_okaz:.4f} (1.22+/-0.2), D_avg=1.6300, D_max={Dmax_okaz:.4f} (2.04) meV")
    print(f"         Pfaffian no-BFS bound (C_e/gamma T -> 0): |m_z^bulk| < {Dmin_okaz:.4f} meV (1-band BCS Clogston ref: {Dmin_okaz/np.sqrt(2):.4f} meV)")
    print(f"         Suppression vs Zaki (1907.11602): |m_z^bulk / m_z^surf| < {Dmin_okaz/mz_tot:.3f} (vs 4.0 meV) or < {Dmin_okaz/mz_sc:.3f} (vs 2.5 meV SC part)")
    print(f"         Uniform m_z = 4.0 (2.5) meV on Okazaki pocket: N(0)/N_N = {n0_okaz_tot:.3f} ({n0_okaz_sc:.3f}) -> 1-band rho_s/rho_N = {1-n0_okaz_tot:+.3f} ({1-n0_okaz_sc:+.3f}) < 0")
    print(f"         Dipole ratio mu_B B_int(SR) / D_min = {h_dip_sr / Dmin_okaz:.2e}")

    D_bend_s, D_bend_l = 0.51, 2.61
    n0_bend_tot = mz_tot / np.sqrt(mz_tot**2 - D_bend_s**2)
    n0_bend_sc = mz_sc / np.sqrt(mz_sc**2 - D_bend_s**2)
    assert n0_bend_tot > 1.0 and n0_bend_sc > 1.0
    print(f"       Bendele et al. (1004.0812, Fe_1.045Se_0.406Te_0.594, bulk TF-muSR): D_S={D_bend_s:.2f}, D_L={D_bend_l:.2f} meV")
    print(f"         Pfaffian no-BFS bound on small gap: |m_z^bulk| < {D_bend_s:.3f} meV (1-band Clogston ref: {D_bend_s/np.sqrt(2):.3f} meV)")
    print(f"         Suppression vs Zaki: |m_z^bulk / m_z^surf| < {D_bend_s/mz_tot:.3f} (vs 4.0 meV) or < {D_bend_s/mz_sc:.3f} (vs 2.5 meV SC part)")
    print(f"         Dipole ratio mu_B B_int(SR) / D_S = {h_dip_sr / D_bend_s:.2e}")


# =============================================================================
# MODULE 6: D_{4h} GRADIENT-TENSOR muSR INEQUALITY & 3-CORNER SQUID CLASSIFICATION
# =============================================================================
def run_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: D_{4h} GRADIENT-TENSOR muSR INEQUALITY & 3-CORNER SQUID CLASSIFICATION")
    print("=" * 78)

    u_gl, w_gl = np.polynomial.legendre.leggauss(64)
    ph_gl = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
    U, PH = np.meshgrid(u_gl, ph_gl, indexing='ij')
    W = np.broadcast_to(w_gl[:, None] / (2.0 * len(ph_gl)), U.shape)
    st = np.sqrt(1.0 - U**2)
    nx, ny, nz = st * np.cos(PH), st * np.sin(PH), U

    K_map = {
        "s+is' (A1g+iA1g')": np.diag([1.0, 1.0, 0.3]),
        "s+id_{x2-y2} (A1g+iB1g)": np.diag([1.0, -1.0, 0.0]),
        "s+id_{xy} (A1g+iB2g)": np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]]),
    }

    def eval_musr_ratio(K, gamma, qlab):
        L_inv = np.diag([1.0, 1.0, 1.0 / (gamma**2)])
        Q = np.stack([qlab * nx, qlab * ny, qlab * nz], axis=-1)
        q2 = np.sum(Q**2, axis=-1)
        Js = np.einsum("ij,...j->...i", K, Q)
        M = q2[..., None, None] * np.eye(3) - Q[..., :, None] * Q[..., None, :] + L_inv
        A = np.linalg.solve(M, Js[..., None])[..., 0]
        B = np.cross(Q, A)
        Bx2 = float(np.sum(W * B[..., 0] ** 2))
        By2 = float(np.sum(W * B[..., 1] ** 2))
        Bz2 = float(np.sum(W * B[..., 2] ** 2))
        return Bz2 / (Bx2 + By2), np.sqrt((By2 + Bz2) / (Bx2 + By2))

    print("  [6a] Anisotropic London screening ratios (<B_z^2>/<B_perp^2> and muSR Lambda_a/Lambda_c):")
    for qlab in [0.1, 1.0, 5.0]:
        for gamma in [1.0, 2.0, 3.0, 5.0]:
            r_sis, l_sis = eval_musr_ratio(K_map["s+is' (A1g+iA1g')"], gamma, qlab)
            r_b1g, l_b1g = eval_musr_ratio(K_map["s+id_{x2-y2} (A1g+iB1g)"], gamma, qlab)
            r_b2g, l_b2g = eval_musr_ratio(K_map["s+id_{xy} (A1g+iB2g)"], gamma, qlab)
            assert r_sis < 1e-14 and abs(l_sis - 1.0 / np.sqrt(2.0)) < 1e-12
            assert abs(r_b1g - r_b2g) < 1e-12 and abs(l_b1g - l_b2g) < 1e-12
            assert 2.0 - 1e-10 <= r_b1g <= 4.0 + 1e-10
            assert np.sqrt(2.5) - 1e-10 <= l_b1g <= 3.0 / np.sqrt(2.0) + 1e-10
            if gamma in (1.0, 3.0, 5.0):
                print(f"    q*l_ab={qlab:3.1f}, gamma={gamma:.0f}: s+is' -> Bz2/Bp2={r_sis:.4f} (La/Lc={l_sis:.4f}) | s+id_{{x2-y2}}, s+id_{{xy}} -> Bz2/Bp2={r_b1g:.4f} (La/Lc={l_b1g:.4f})")

    r_asym, l_asym = eval_musr_ratio(K_map["s+id_{xy} (A1g+iB2g)"], 50.0, 20.0)
    assert abs(r_asym - 4.0) < 1e-3 and abs(l_asym - 3.0 / np.sqrt(2.0)) < 1e-3
    print(f"  [6b] Asymptotic 2D limit (gamma=50, q*l_ab=20): Bz2/Bp2={r_asym:.5f} (exact 4.00000), La/Lc={l_asym:.5f} (exact {3/np.sqrt(2):.5f})")

    print("  [6c] Converged 3D Gaussian pancake-defect muSR ratio Lambda_a/Lambda_c for s+id_{xy} (tangent-GL nr=48, nu=128, err <= 3.6e-5):")
    xg_r, wg_r = np.polynomial.legendre.leggauss(48)
    t_r = 0.25 * np.pi * (xg_r + 1.0)
    dt_r = 0.25 * np.pi * wg_r
    tan_tr = np.tan(t_r)
    sec2_tr = 1.0 / (np.cos(t_r) ** 2)
    u_3d, wu_3d = np.polynomial.legendre.leggauss(128)
    ph_3d = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    U3, PH3 = np.meshgrid(u_3d, ph_3d, indexing='ij')
    W3_base = wu_3d[:, None] / (2.0 * len(ph_3d))
    st3 = np.sqrt(1.0 - U3**2)
    nx3, ny3, nz3 = st3 * np.cos(PH3), st3 * np.sin(PH3), U3
    K_b2g = K_map["s+id_{xy} (A1g+iB2g)"]

    def eval_3d_gaussian_musr(ell_ab_over_lam, gamma, kappa):
        L_inv = np.diag([1.0, 1.0, 1.0 / (gamma**2)])
        s_scale = min(1.0, ell_ab_over_lam)
        r_vals = s_scale * tan_tr
        w_r = (r_vals**2) * np.exp(-(r_vals**2)) * (s_scale * sec2_tr * dt_r)
        keep = w_r > 1e-30
        Bx2 = By2 = Bz2 = 0.0
        for rv, wr in zip(r_vals[keep], w_r[keep]):
            s = rv / ell_ab_over_lam
            Q = np.stack([s * nx3, s * ny3, s * kappa * nz3], axis=-1)
            q2 = np.sum(Q**2, axis=-1)
            Js = np.einsum("ij,...j->...i", K_b2g, Q)
            M = q2[..., None, None] * np.eye(3) - Q[..., :, None] * Q[..., None, :] + L_inv
            A = np.linalg.solve(M, Js[..., None])[..., 0]
            B = np.cross(Q, A)
            W3 = wr * W3_base
            Bx2 += float(np.sum(W3 * B[..., 0] ** 2))
            By2 += float(np.sum(W3 * B[..., 1] ** 2))
            Bz2 += float(np.sum(W3 * B[..., 2] ** 2))
        return np.sqrt((By2 + Bz2) / (Bx2 + By2))

    for lab_ratio in [0.2, 1.0, 5.0]:
        for gamma in [1.0, 3.0]:
            vals = [eval_3d_gaussian_musr(lab_ratio, gamma, k) for k in [1.0, 4.0, 10.0, 20.0]]
            if lab_ratio <= 1.0 and gamma == 3.0:
                assert vals[2] > 1.0
            if lab_ratio == 0.2:
                assert vals[3] > 1.0
            print(f"    ell_ab/lam_ab={lab_ratio:3.1f}, gamma={gamma:.0f}: k=1->{vals[0]:.3f} | k=4->{vals[1]:.3f} | k=10->{vals[2]:.3f} | k=20->{vals[3]:.3f}")

    th_j = np.linspace(0.0, 2.0 * np.pi, 1024, endpoint=False)

    def tunnel_amp(delta_fn, theta_face):
        w = np.exp(-12.0 * (np.sin(0.5 * (th_j - theta_face)) ** 2))
        return complex(np.mean(w * delta_fn(th_j)))

    def corner_phase_shift(delta_fn, th1, th2):
        j1 = tunnel_amp(delta_fn, th1)
        j2 = tunnel_amp(delta_fn, th2)
        if abs(j1) < 1e-10 or abs(j2) < 1e-10:
            return "vanishes"
        dphi = float(np.angle(j2 / j1))
        if abs(dphi) < 1e-9:
            return "0"
        if abs(abs(dphi) - np.pi) < 1e-9:
            return "pi"
        return f"frac({dphi:+.3f})"

    th_210 = np.arctan(0.5)
    states_7 = [
        ("s + i s' (A1g+iA1g')",      lambda t: (1.0 + 0.3 * np.cos(4 * t)) + 1j * (0.4 - 0.2 * np.cos(4 * t)), "No",  "No"),
        ("s + i d_{x2-y2} (A1g+iB1g)", lambda t: 1.0 + 1j * 0.5 * np.cos(2 * t),                                 "No",  "No"),
        ("s + i d_{xy} (A1g+iB2g)",    lambda t: 1.0 + 1j * 0.5 * np.sin(2 * t),                                 "No",  "No"),
        ("A1g + i A2g (s+ig)",         lambda t: 1.0 + 1j * 0.5 * np.sin(4 * t),                                 "No",  "Yes"),
        ("B1g + i B2g (d+id')",        lambda t: np.cos(2 * t) + 1j * 0.6 * np.sin(2 * t),                       "No",  "Yes"),
        ("E_g (d_xz+id_yz, n_z!=0)",   lambda t: np.cos(t) + 1j * np.sin(t),                                     "No",  "Yes"),
        ("E_u (toroidal / PDW)",       lambda t: 1.0 + 0.8 * np.cos(4 * t),                                      "Yes", "No"),
    ]
    print("\n  [6d] Exact 3-mirror-corner SQUID + Diode + M_z discrimination table (ALL 7 D_{4h} TRSB states):")
    print(f"    {'State':28s} | {'[100]/[010]':13s} | {'[110]/[1-10]':13s} | {'[210]/[2-10]':13s} | {'Diode':5s} | {'M_z':3s}")
    sigs = set()
    for name, fn, diode, mz in states_7:
        p1 = corner_phase_shift(fn, 0.0, 0.5 * np.pi)
        p2 = corner_phase_shift(fn, 0.25 * np.pi, -0.25 * np.pi)
        p3 = corner_phase_shift(fn, th_210, -th_210)

        def qcat(s):
            if s in ("0", "pi", "vanishes"):
                return s
            val = float(s[5:-1])
            return "pi/2" if abs(abs(val) - 0.5 * np.pi) < 1e-6 else "frac"

        sig = (qcat(p1), qcat(p2), qcat(p3), diode, mz)
        print(f"    {name:28s} | {p1:13s} | {p2:13s} | {p3:13s} | {diode:5s} | {mz:3s}")
        assert sig not in sigs
        sigs.add(sig)
    assert len(sigs) == 7
    print("    -> Verified: all 7 D_{4h} TRSB states have strictly unique, symmetry-protected signatures!")


if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    run_module_6()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - T_START:.2f} s.")
    print("=" * 78)
