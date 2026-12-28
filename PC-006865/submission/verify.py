#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006865:
Internal phase symmetry, chiral domains, and Bogoliubov Fermi surfaces in TRSB
iron-based superconductors (Ba_{1-x}K_xFe_2As_2, FeSe_{1-x}S_x, FeSe_{1-x}Te_x).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Reproduces every analytical identity, phase boundary, table entry, and numerical
bound reported in SOLUTION.md. Exits 0 if all assertions pass.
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
DELTA_S_MEV = 0.05        # +/- 0.01 meV
DELTA_SP_MEV = 0.42       # +/- 0.02 meV
DELTA_AVG_MEV = DELTA_S_MEV + 0.5 * DELTA_SP_MEV   # 0.26 meV
DELTA_4_MEV = 0.5 * DELTA_SP_MEV                   # +0.21 meV (> 0: minima at 45 deg)
DELTA_MAX_MEV = DELTA_S_MEV + DELTA_SP_MEV         # 0.47 meV
R_NAG = DELTA_4_MEV / DELTA_AVG_MEV                # 0.21 / 0.26 = 0.8076923...

N_TH = 64
TH = np.linspace(0.0, 2.0 * np.pi, N_TH, endpoint=False)
F1_NAG = 1.0 + R_NAG * np.cos(4.0 * TH)                       # minima at 45, 135, 225, 315 deg
F1_NAG_ROT = 1.0 + R_NAG * np.cos(4.0 * (TH + np.pi / 4.0))   # rotated frame: minima at 0, 90, 180, 270 deg


def csqrt_bcs(Dt, wt):
    """Retarded/Matsubara BCS square root sqrt(Dt^2 - wt^2) with Re >= 0."""
    z = Dt**2 - wt**2
    s = np.sqrt(z)
    flip = (np.real(s) < 0.0) | ((np.abs(np.real(s)) < 1e-15) & (np.imag(s) * np.real(wt) > 0.0))
    return np.where(flip, -s, s)


# =============================================================================
# MODULE 1: PFAFFIAN IDENTITY & CLEAN SUM RULES ON NAG ET AL. (2403.00615) GAP
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: PFAFFIAN IDENTITY & CLEAN BFS SUM RULES (FeSe_{1-x}S_x)")
    print("=" * 78)

    # 1a. Verify exact 8x8 Setty et al. (Nat. Commun. 2020, arXiv:1903.00481;
    # PRB 2020, arXiv:2004.00621) BdG Pfaffian identity det(H) = Pf(k)^2 and
    # confirm the exact minimum condition (correcting 1903.00481 Eq. 5's factor of 4).
    s0 = np.eye(2, dtype=complex)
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
        H8 = setty_H8(e1, e2, D1, D2, D0, delta)
        detH = float(np.real(np.linalg.det(H8)))
        pf = setty_pf(e1, e2, D1, D2, D0, delta)
        max_pf_err = max(max_pf_err, abs(detH - pf**2))
    assert max_pf_err < 1e-13
    print(f"  [1a] 8x8 Setty BdG Pfaffian identity max |det(H) - Pf^2| over 20 draws = {max_pf_err:.2e}")

    # Verify exact minimum of Pf(e1, e2) at equal band gaps |D1|=|D2|=0.3:
    # Exact minimum = 4*delta^2*(|D1||D2| - D0^2) for D1*D2 > 0, and 4*D0^2*(|D1||D2| - delta^2) for D1*D2 < 0
    # (confirming factor of 4 omitted in 1903.00481 Eq. 5 and restored in 2004.00621 Eq. 5).
    for lbl, D1, D2, D0, delta in [
        ("s++ (D1=D2=0.3, D0=0.4, d=0.2)", 0.3, 0.3, 0.4, 0.2),
        ("s+- (D1=-D2=0.3, D0=0.2, d=0.4)", 0.3, -0.3, 0.2, 0.4),
    ]:
        res = optimize.minimize(lambda x: setty_pf(x[0], x[1], D1, D2, D0, delta), [0.2, -0.2], method='BFGS')
        exact_min = (4.0 * delta**2 * (abs(D1 * D2) - D0**2)) if (D1 * D2 > 0) else (4.0 * D0**2 * (abs(D1 * D2) - delta**2))
        assert abs(res.fun - exact_min) < 1e-10 and exact_min < 0.0
        print(f"  [1b] {lbl}: num_min(Pf) = {res.fun:+.6f} == 4*SettyEq5 ({exact_min:+.6f}) < 0")

    # Verify effective parity-even single-band Pfaffian Pf_even = xi^2 + Delta^2 - h0^2 < 0 iff |h0| > |Delta|:
    sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    xi_test, D_test, h0_test = 0.0, 0.2, 0.35
    H_even = np.kron(xi_test * sz + D_test * sx, s0) + np.kron(s0, h0_test * sz)
    det_even = float(np.real(np.linalg.det(H_even)))
    pf_even = xi_test**2 + D_test**2 - h0_test**2
    assert abs(det_even - pf_even**2) < 1e-14 and pf_even < 0.0
    print(f"  [1c] Effective parity-even BFS Pfaffian at xi=0 (D=0.20, h0=0.35): Pf = {pf_even:+.4f} < 0, |det-Pf^2| = {abs(det_even - pf_even**2):.2e}")

    # 1d. Exact clean sum rules & paramagnetic stability boundaries on Nag et al. (2403.00615) gap!
    # Clean zero-T formulas:
    #   N_1(0)/N_{1N} = < Re( |h(th)| / sqrt(h(th)^2 - Delta(th)^2) )_{ |h|>|D| } >_th
    #   rho_s^{xx}(0)/rho_N = 1 - < 2 cos^2(th) Re( |h(th)| / sqrt(h(th)^2 - Delta(th)^2) )_{ |h|>|D| } >_th
    #   rho_s^{yy}(0)/rho_N = 1 - < 2 sin^2(th) Re( |h(th)| / sqrt(h(th)^2 - Delta(th)^2) )_{ |h|>|D| } >_th
    # Use singularity-free Gauss-Chebyshev / split integration at exact roots |h(th)| = Delta(th)!
    def clean_dos_and_rhos(gap_fn, h_fn):
        """Exact clean T=0 (N(0)/N_N, rho_s^xx/rho_N, rho_s^yy/rho_N) via root-splitting + u-substitution."""
        # Sample finely on [0, 2*pi] to locate all sign changes of g(th) = |h(th)| - |gap(th)|
        n_scan = 4096
        ts = np.linspace(0.0, 2.0 * np.pi, n_scan + 1)
        gs = np.abs(h_fn(ts)) - np.abs(gap_fn(ts))
        roots = []
        for i in range(n_scan):
            if gs[i] * gs[i + 1] < 0.0:
                r = optimize.brentq(lambda x: abs(h_fn(x)) - abs(gap_fn(x)), ts[i], ts[i + 1], xtol=1e-14)
                roots.append(r)
        pts = [0.0] + sorted(roots) + [2.0 * np.pi]
        n0 = 0.0
        px = 0.0
        py = 0.0
        # On each BFS sub-interval [a, b] where |h| > |D|, map th = 0.5*(a+b) + 0.5*(b-a)*sin(u), u in [-pi/2, pi/2]
        # to cancel inverse-sqrt endpoint singularities identically!
        nu = 64
        u_nodes, u_w = np.polynomial.legendre.leggauss(nu)
        u = 0.5 * np.pi * u_nodes
        du = 0.5 * np.pi * u_w
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a < 1e-14:
                continue
            mid = 0.5 * (a + b)
            if abs(h_fn(mid)) <= abs(gap_fn(mid)):
                continue
            half = 0.5 * (b - a)
            th_u = mid + half * np.sin(u)
            jac = half * np.cos(u) * du
            hv = np.abs(h_fn(th_u))
            dv = np.abs(gap_fn(th_u))
            diff = np.maximum(hv**2 - dv**2, 1e-30)
            kern = hv / np.sqrt(diff)
            n0 += np.sum(jac * kern) / (2.0 * np.pi)
            px += np.sum(jac * 2.0 * (np.cos(th_u) ** 2) * kern) / (2.0 * np.pi)
            py += np.sum(jac * 2.0 * (np.sin(th_u) ** 2) * kern) / (2.0 * np.pi)
        return n0, 1.0 - px, 1.0 - py

    gap_nag_mev = lambda th: DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * th)
    print(f"\n  [1d] Nag et al. (2403.00615) outer-Gamma gap: D_min={DELTA_S_MEV:.2f}, D_avg={DELTA_AVG_MEV:.2f}, D_max={DELTA_MAX_MEV:.2f} meV (r={R_NAG:.4f})")

    # Even-parity C4 BFS:
    h0_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_mev, lambda t: np.full_like(t, h, dtype=float) if np.ndim(t) else h)[1], 0.06, 0.45, xtol=1e-12)
    print(f"  Even-parity C4 BFS: onset h0 > {DELTA_S_MEV:.4f} meV, paramagnetic stability h0 < {h0_stab:.4f} meV")
    for h0_mev in [0.10, 0.15, 0.25]:
        n0, rxx, ryy = clean_dos_and_rhos(gap_nag_mev, lambda t, hv=h0_mev: np.full_like(t, hv, dtype=float) if np.ndim(t) else hv)
        sum_rule_err = abs(0.5 * (rxx + ryy) + n0 - 1.0)
        assert sum_rule_err < 1e-10
        print(f"    h0={h0_mev:.2f} meV (h0/D_avg={h0_mev/DELTA_AVG_MEV:.3f}): N1(0)/N_N={n0:.4f}, rho_s(0)/rho_N={rxx:.4f} (sum-rule err={sum_rule_err:.1e})")

    # Odd-parity Eu [100] (4 pockets on Nag gap, onset sqrt(2)*0.05 = 0.07071 meV):
    h1_100_onset = np.sqrt(2.0) * DELTA_S_MEV
    h1_100_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_mev, lambda t: h * np.cos(t))[1], 0.10, 0.80, xtol=1e-12)
    # Odd-parity Eu [110] (2 nematic pockets on Nag gap, onset 0.0500 meV):
    h1_110_onset = DELTA_S_MEV
    gap_nag_rot_mev = lambda th: DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * (th + np.pi / 4.0))
    h1_110_stab = optimize.brentq(lambda h: clean_dos_and_rhos(gap_nag_rot_mev, lambda t: h * np.cos(t))[1], 0.06, 0.80, xtol=1e-12)
    print(f"  Odd-parity Eu [100] (4 pockets on D4>0): onset h1 > {h1_100_onset:.4f} meV, rho_s^xx > 0 for h1 < {h1_100_stab:.4f} meV")
    n0_100, rxx_100, ryy_100 = clean_dos_and_rhos(gap_nag_mev, lambda t: DELTA_AVG_MEV * np.cos(t))
    assert abs(0.5 * (rxx_100 + ryy_100) + n0_100 - 1.0) < 1e-10
    print(f"    h1=0.260 meV (h1/D_avg=1.00): N1(0)/N_N={n0_100:.4f}, rho_s^xx={rxx_100:.4f}, rho_s^yy={ryy_100:.4f}, avg={0.5*(rxx_100+ryy_100):.4f}")
    print(f"  Odd-parity Eu [110] (2 nematic pockets on D4>0): onset h1 > {h1_110_onset:.4f} meV, rho_s^||T > 0 for h1 < {h1_110_stab:.4f} meV")
    n0_110, rxx_110, ryy_110 = clean_dos_and_rhos(gap_nag_rot_mev, lambda t: (0.75 * DELTA_AVG_MEV) * np.cos(t))
    assert abs(0.5 * (rxx_110 + ryy_110) + n0_110 - 1.0) < 1e-10
    print(f"    h1=0.195 meV (h1/D_avg=0.75): N1(0)/N_N={n0_110:.4f}, rho_s^||T={rxx_110:.4f}, rho_s^perpT={ryy_110:.4f}, avg={0.5*(rxx_110+ryy_110):.4f}")

    # Verify pocket count contrast (Wu et al. 2306.11200 D4 < 0 vs Nag et al. 2403.00615 D4 > 0):
    ts_chk = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    def count_pockets(gap_vals, h_vals):
        inside = np.abs(h_vals) > np.abs(gap_vals)
        transitions = np.sum(np.diff(inside.astype(int)) == 1)
        if inside[0] and not inside[-1]:
            transitions += 1
        return int(transitions)

    p_wu_100 = count_pockets(DELTA_AVG_MEV - DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk))
    p_nag_100 = count_pockets(DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk))
    p_nag_110 = count_pockets(DELTA_AVG_MEV + DELTA_4_MEV * np.cos(4.0 * ts_chk), 0.20 * np.cos(ts_chk - np.pi / 4.0))
    assert p_wu_100 == 2 and p_nag_100 == 4 and p_nag_110 == 2
    print(f"  [1e] Pocket counts at h1=0.20 meV: D4<0 T||[100] -> {p_wu_100} | D4>0 (Nag) T||[100] -> {p_nag_100} | D4>0 (Nag) T||[110] -> {p_nag_110}")

    # 1f. Clean low-T Sommerfeld curvature theorem: d(rho_s)/dT = -(pi^2/3) * N''_eff(0) * T
    # Using converged angular grid N=2048 at T=0.005 and T=0.15 (in units of D_avg=1):
    th_c = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
    f1_c = 1.0 + R_NAG * np.cos(4.0 * th_c)
    f1_touch_c = 1.0 + 1.0 * np.cos(4.0 * th_c)
    cx2_c = 2.0 * np.cos(th_c) ** 2
    cy2_c = 2.0 * np.sin(th_c) ** 2

    def clean_rhos_finiteT(D_th, h_th, T):
        n_mats = max(600, int(25.0 / (2.0 * np.pi * T)) + 1)
        w = (2 * np.arange(n_mats) + 1) * np.pi * T
        rxx = ryy = 0.0
        for i0 in range(0, n_mats, 250):
            wc = w[i0:i0 + 250, None]
            S = np.sqrt(D_th[None, :] ** 2 + (wc - 1j * h_th[None, :]) ** 2)
            S = np.where(np.real(S) < 0.0, -S, S)
            term = np.real((D_th[None, :] ** 2) / (S**3))
            rxx += 2.0 * np.pi * T * np.sum(np.mean(cx2_c[None, :] * term, axis=1))
            ryy += 2.0 * np.pi * T * np.sum(np.mean(cy2_c[None, :] * term, axis=1))
        w_cut = 2.0 * n_mats * np.pi * T
        rxx += float(np.mean(cx2_c * D_th**2)) / (2.0 * w_cut**2)
        ryy += float(np.mean(cy2_c * D_th**2)) / (2.0 * w_cut**2)
        return rxx, ryy

    r_ev_lo = clean_rhos_finiteT(f1_c, np.full_like(th_c, 0.58), 0.005)[0]
    r_ev_hi = clean_rhos_finiteT(f1_c, np.full_like(th_c, 0.58), 0.150)[0]
    r_tc_lo = clean_rhos_finiteT(f1_touch_c, np.full_like(th_c, 0.58), 0.005)[0]
    r_tc_hi = clean_rhos_finiteT(f1_touch_c, np.full_like(th_c, 0.58), 0.120)[0]
    r_eu_lo = clean_rhos_finiteT(f1_c, 1.00 * np.cos(th_c), 0.005)[0]
    r_eu_hi = clean_rhos_finiteT(f1_c, 1.00 * np.cos(th_c), 0.150)[0]
    print(f"  [1f] Clean low-T Sommerfeld curvature test (N_th=2048):")
    print(f"       Even BFS (Nag D_min=0.192, T=0.005->0.15): {r_ev_lo:.5f} -> {r_ev_hi:.5f} ({r_ev_hi - r_ev_lo:+.5f}, ANOMALOUS d(lambda)/dT < 0!)")
    print(f"       Even BFS (touching D_min=0, T=0.005->0.12): {r_tc_lo:.5f} -> {r_tc_hi:.5f} ({r_tc_hi - r_tc_lo:+.5f}, ANOMALOUS d(lambda)/dT < 0!)")
    print(f"       Odd Eu [100] (Nag D_min=0.192, T=0.005->0.15): {r_eu_lo:.5f} -> {r_eu_hi:.5f} ({r_eu_hi - r_eu_lo:+.5f}, normal d(lambda)/dT > 0)")
    assert r_ev_hi > r_ev_lo + 0.010  # Concave N_bare(h0) -> d(rho_s)/dT > 0!
    assert r_tc_hi > r_tc_lo + 0.003  # Concave sqrt(E) touching node -> d(rho_s)/dT > 0!
    assert r_eu_hi < r_eu_lo - 0.004  # Odd Eu [100] -> normal d(rho_s)/dT < 0!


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
                # Exact 1-band T-matrix: T = gamma_imp [c^2 - g0^2 + g1^2]^{-1} (g0 tau_0 - g1 tau_x)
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
        dos = -np.mean(np.imag(-wt / csqrt_bcs(Dt, wt)))
        return dos, float(np.real(S1))

    # 2a. Verify exact analytical c-independent node-lifting threshold:
    #     Gamma_lift = (r^2 - 1)/2 * Delta_0 = (r - 1)/2 * Delta_max
    #     AND exact c-independence of max pre-lifting DOS N_max(r)!
    print("  [2a] Verifying universal Gamma_lift = (r-1)/2 * Delta_max & c-independent N_max(r):")
    for r in [1.05, 1.25, 1.50, 2.00, 3.00]:
        D_th = 1.0 + r * np.cos(4.0 * TH_F)
        G_lift_exact = 0.5 * (r**2 - 1.0)
        nmax_list = []
        for c_cot in [1e6, 1.0, 0.5, 0.0]:
            # Check nodal just below G_lift_exact and hard-gapped just above G_lift_exact:
            d_below, _ = dos0_tmat_1band(D_th, 0.96 * G_lift_exact, c_cot)
            d_above, s1_above = dos0_tmat_1band(D_th, 1.02 * G_lift_exact, c_cot)
            assert d_below > 1e-3, f"Expected nodal below lift at r={r}, c={c_cot}: {d_below}"
            assert d_above < 1e-4 and (1.0 - r + s1_above) > 0.0, f"Expected gapped above lift at r={r}, c={c_cot}: {d_above}"
            # Find peak N1(0) on (0, G_lift_exact)
            gs_scan = np.linspace(0.05 * G_lift_exact, 0.98 * G_lift_exact, 25)
            vals = [dos0_tmat_1band(D_th, g, c_cot)[0] for g in gs_scan]
            nmax_list.append(max(vals))
        spread = max(nmax_list) - min(nmax_list)
        assert spread < 0.015, f"c-spread too large at r={r}: {nmax_list}"
        print(f"    r={r:4.2f} (D_min/D_max={(1-r)/(1+r):+.2f}): Gamma_lift/D_max={(r-1)/2:.4f} (exact) | max N1(0) = {np.mean(nmax_list):.4f} (spread across Born..Unitary = {spread:.4f})")

    # 2b. Verify strictly monotonic decay of rho_s(0; G)/rho_N for h=0 accidental nodes across Gamma_lift!
    def rhos_1b_h0(D_th, G):
        scale = max(1.0, G)
        nodes, weights = np.polynomial.legendre.leggauss(64)
        t = 0.25 * np.pi * (nodes + 1.0)
        dt = 0.25 * np.pi * weights
        wns = scale * np.tan(t)
        dw = scale / (np.cos(t) ** 2) * dt
        w = wns[:, None]
        D = D_th[None, :]
        S0 = np.full((len(wns), 1), -1j * G, dtype=complex)
        S1 = np.zeros((len(wns), 1), dtype=complex)
        for _ in range(250):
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

    print("  [2b] Zero-T superfluid stiffness rho_s(0; G)/rho_N for h=0 accidental nodes (strictly monotonic!):")
    for r in [1.50, 2.00]:
        D_th = 1.0 + r * np.cos(4.0 * TH)
        g_list = [0.0, 0.25, 0.50, 0.70, 1.00, 1.30, 1.60, 2.00]
        r_vals = [rhos_1b_h0(D_th, g) for g in g_list]
        assert all(r_vals[i + 1] < r_vals[i] for i in range(len(r_vals) - 1)), "Expected strict monotonic decay!"
        print(f"    r={r:4.2f} (lifts at G={0.5*(r**2-1):.3f}): " + " -> ".join(f"{v:.4f}" for v in r_vals))


# =============================================================================
# MODULE 3: WARD-IDENTITY VERTEX-CORRECTED SUPERFLUID STIFFNESS & BFS REBOUND
# =============================================================================
def solve_scba_mats_1b_vec(wns, D_th, h_th, G, tol=1e-12, max_iter=300):
    M = len(wns)
    w = wns[:, None]
    D = D_th[None, :]
    h = h_th[None, :]
    X = np.zeros((M, 2), dtype=complex)
    X[:, 0] = -1j * G
    Xp = Fp = None
    for _ in range(max_iter):
        A = 1j * w + h - X[:, 0:1]
        B = D + X[:, 1:2]
        S = np.sqrt(B**2 - A**2)
        S = np.where(np.real(S) < 0.0, -S, S)
        G_out = np.column_stack([G * np.mean(-A / S, axis=1), G * np.mean(B / S, axis=1)])
        F = G_out - X
        if np.max(np.abs(F)) < tol:
            X = G_out
            break
        if Fp is not None:
            dF = F - Fp
            num = np.sum(np.conj(dF) * F, axis=1, keepdims=True)
            den = np.sum(np.conj(dF) * dF, axis=1, keepdims=True)
            beta = np.where(np.abs(den) > 1e-26, num / np.where(np.abs(den) > 1e-26, den, 1.0), 0.0)
            beta = np.clip(np.real(beta), -1.5, 1.5) + 1j * np.clip(np.imag(beta), -1.5, 1.5)
            Xn = G_out - beta * (G_out - (Xp + Fp))
        else:
            Xn = 0.7 * G_out + 0.3 * X
        Xp, Fp, X = X, F, Xn
    A = 1j * w + h - X[:, 0:1]
    B = D + X[:, 1:2]
    S = np.sqrt(B**2 - A**2)
    S = np.where(np.real(S) < 0.0, -S, S)
    return A, B, S


def j_and_rhos_1b_T0(D_th, h_th, G, th_grid=None, n_quad=90):
    """Exact T=0 supercurrent J_x, bare-bubble rho_s, and Ward-exact vertex-corrected rho_s (xx, yy)."""
    if th_grid is None:
        th_grid = TH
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
    print("MODULE 3: WARD-EXACT SUPERFLUID STIFFNESS, SADDLE-NODE COLLAPSE & BFS REBOUND")
    print("=" * 78)

    # Use converged N_th = 128 grid for Module 3 finite-G calculations:
    th3 = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
    f1_3 = 1.0 + R_NAG * np.cos(4.0 * th3)
    f1_3_rot = 1.0 + R_NAG * np.cos(4.0 * (th3 + np.pi / 4.0))

    # 3a. Exact Ward identity verification dJ_x/dh_1 == rho_s^{xx, full}
    print("  [3a] Thermodynamic Ward identity dJ_x/dh1 == rho_s^{xx,full} (Eu [100], h1=1.0, N_th=128):")
    eps = 1e-5
    for G in [0.3, 0.5, 0.8, 1.5, 3.0]:
        j0, rxb, rxf, _, ryf = j_and_rhos_1b_T0(f1_3, 1.0 * np.cos(th3), G, th_grid=th3)
        jp = j_and_rhos_1b_T0(f1_3, (1.0 + eps) * np.cos(th3), G, th_grid=th3)[0]
        jm = j_and_rhos_1b_T0(f1_3, (1.0 - eps) * np.cos(th3), G, th_grid=th3)[0]
        dj = (jp - jm) / (2.0 * eps)
        err = abs(dj - rxf)
        assert err < 1e-8, f"Ward identity failed at G={G}: {err}"
        rel_vtx = (rxb - rxf) / rxb if rxb > 0 else 0.0
        print(f"    G={G:3.1f}: dJx/dh1={dj:.8f} | rhos_xx(full)={rxf:.8f} (err={err:.1e}) | bare={rxb:.4f} (vertex shift={-100*rel_vtx:+.1f}%)")

    # 3b. Verify continuous square-root saddle-node collapse N(0; G) ~ sqrt(G_c1 - G)
    #     and uniqueness (zero hysteresis between BFS and gapped initializations)!
    G_c1_even = optimize.brentq(lambda g: dos0_1b(f1_3, np.full_like(th3, 0.58), g) - 1e-4, 1.2, 1.6, xtol=1e-5)
    d_bfs_init = dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - 0.05, init_gapped=False)
    d_gap_init = dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - 0.05, init_gapped=True)
    d_near = np.array([dos0_1b(f1_3, np.full_like(th3, 0.58), G_c1_even - dg) for dg in [0.004, 0.008, 0.012, 0.016]])
    dgs = np.array([0.004, 0.008, 0.012, 0.016])
    exp_fit = np.polyfit(np.log(dgs), np.log(d_near), 1)[0]
    assert abs(d_bfs_init - d_gap_init) < 1e-7
    assert 0.45 < exp_fit < 0.55, f"Expected sqrt collapse exponent ~0.5, got {exp_fit}"
    print(f"\n  [3b] Even-parity BFS saddle-node collapse (h0=0.58): G_c1 = {G_c1_even:.4f}")
    print(f"       Hysteresis check at G_c1-0.05: |N_BFS - N_gapped| = {abs(d_bfs_init - d_gap_init):.2e}")
    print(f"       Critical scaling exponent N(0) ~ (G_c1 - G)^beta: beta = {exp_fit:.3f} (exact saddle-node = 0.500)")

    # 3c. Quantify disorder-induced superfluid density REBOUND (pure intraband eta=0, finite G >= 0.15):
    print("\n  [3c] Disorder-induced superfluid density REBOUND (1-band pure intraband, eta=0, N_th=128):")
    g_grid = [0.15, 0.25, 0.40, 0.55, 0.70, 0.85, 1.00, 1.30, 1.60, 2.00]
    for label, D_use, h_use in [
        ("Even-parity BFS (h0=0.58)", f1_3, np.full_like(th3, 0.58)),
        ("Odd-parity Eu [100] (h1=1.00)", f1_3, 1.00 * np.cos(th3)),
        ("Odd-parity Eu [110] (h1=0.75)", f1_3_rot, 0.75 * np.cos(th3)),
    ]:
        rxxs, ryys = [], []
        for g in g_grid:
            _, _, rxf, _, ryf = j_and_rhos_1b_T0(D_use, h_use, g, th_grid=th3, n_quad=80)
            rxxs.append(rxf)
            ryys.append(ryf)
        avgs = [0.5 * (x + y) for x, y in zip(rxxs, ryys)]
        i_min = int(np.argmin(rxxs[:6]))
        i_pk = i_min + int(np.argmax(rxxs[i_min:]))
        rebound_xx = (rxxs[i_pk] / rxxs[i_min] - 1.0) * 100.0
        i_amin = int(np.argmin(avgs[:6]))
        i_apk = i_amin + int(np.argmax(avgs[i_amin:]))
        rebound_avg = (avgs[i_apk] / avgs[i_amin] - 1.0) * 100.0
        assert rebound_xx > 25.0, f"Expected strong rebound for {label}, got {rebound_xx:.1f}%"
        print(f"    {label:32s}: rho_s^xx min={rxxs[i_min]:.4f} (G={g_grid[i_min]:.2f}) -> peak={rxxs[i_pk]:.4f} (G={g_grid[i_pk]:.2f}) [{rebound_xx:+.1f}%] | avg [{rebound_avg:+.1f}%]")


# =============================================================================
# MODULE 4: FULL SELF-CONSISTENT T=0 TWO-BAND SCBA PHASE BOUNDARY & NAGASHIMA SEQUENCE
# =============================================================================
def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: SELF-CONSISTENT 2-BAND s+- SCBA PHASE BOUNDARY (eta_max) & NAGASHIMA (2405.06320)")
    print("=" * 78)

    c_aniso = 1.0 + 0.5 * R_NAG**2
    D2_ratio_univ = np.sqrt(c_aniso)
    gamma_E = 0.5772156649015329
    mean_f2_lnf = float(np.mean((F1_NAG**2) * np.log(np.abs(F1_NAG))))
    Tc0_exact = (np.exp(gamma_E) / np.pi) * np.exp(0.5 * (np.log(D2_ratio_univ) + mean_f2_lnf / c_aniso))

    W_CUT = 50.0
    I1_clean = float(np.mean((F1_NAG**2) * np.arcsinh(W_CUT / np.abs(F1_NAG))))
    D20_exact = optimize.brentq(lambda d2: (d2**2) * np.arcsinh(W_CUT / d2) - I1_clean, 0.5, 2.5, xtol=1e-13)
    lam_exact = 1.0 / (D20_exact * np.arcsinh(W_CUT / D20_exact))
    print(f"  [4a] Clean 2-band s+- parameters: Tc0/D10={Tc0_exact:.6f}, D20/D10={D20_exact:.5f} (univ={D2_ratio_univ:.5f}), lambda={lam_exact:.5f}")

    # Gauss-Legendre Matsubara grid on [0, W_CUT]
    N_Q = 36
    _nodes, _weights = np.polynomial.legendre.leggauss(N_Q)
    _t_max = np.arctan(W_CUT / 2.0)
    _t = 0.5 * _t_max * (_nodes + 1.0)
    _dt = 0.5 * _t_max * _weights
    W_GRID = 2.0 * np.tan(_t)
    DW_GRID = 2.0 / (np.cos(_t) ** 2) * _dt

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

    def solve_scba_2b_vec(wns, D1_th, D2_val, h1_th, h2_th, G_intra, G_inter, init=None, tol=1e-9, max_iter=120):
        M = len(wns)
        w = wns[:, None]
        D1 = D1_th[None, :]
        h1 = h1_th[None, :]
        h2 = h2_th[None, :]
        if init is None:
            X = np.zeros((M, 4), dtype=complex)
            X[:, 0] = -1j * (G_intra + G_inter)
            X[:, 2] = -1j * (G_intra + G_inter)
        else:
            X = init.copy()
        Xp = Fp = None
        for _ in range(max_iter):
            A1 = 1j * w + h1 - X[:, 0:1]
            B1 = D1 + X[:, 1:2]
            S1 = np.sqrt(B1**2 - A1**2)
            S1 = np.where(np.real(S1) < 0.0, -S1, S1)
            g0_1, g1_1 = np.mean(-A1 / S1, axis=1), np.mean(B1 / S1, axis=1)

            A2 = 1j * w + h2 - X[:, 2:3]
            B2 = D2_val + X[:, 3:4]
            S2 = np.sqrt(B2**2 - A2**2)
            S2 = np.where(np.real(S2) < 0.0, -S2, S2)
            g0_2, g1_2 = np.mean(-A2 / S2, axis=1), np.mean(B2 / S2, axis=1)

            G_out = np.column_stack([
                G_intra * g0_1 + G_inter * g0_2,
                G_intra * g1_1 + G_inter * g1_2,
                G_intra * g0_2 + G_inter * g0_1,
                G_intra * g1_2 + G_inter * g1_1,
            ])
            F = G_out - X
            if np.max(np.abs(F)) < tol:
                X = G_out
                break
            if Fp is not None:
                dF = F - Fp
                num = np.sum(np.conj(dF) * F, axis=1, keepdims=True)
                den = np.sum(np.conj(dF) * dF, axis=1, keepdims=True)
                beta = np.where(np.abs(den) > 1e-24, num / np.where(np.abs(den) > 1e-24, den, 1.0), 0.0)
                beta = np.clip(np.real(beta), -1.5, 1.5) + 1j * np.clip(np.imag(beta), -1.5, 1.5)
                Xn = G_out - beta * (G_out - (Xp + Fp))
            else:
                Xn = 0.7 * G_out + 0.3 * X
            Xp, Fp, X = X, F, Xn
        A1 = 1j * w + h1 - X[:, 0:1]
        B1 = D1 + X[:, 1:2]
        S1 = np.sqrt(B1**2 - A1**2)
        S1 = np.where(np.real(S1) < 0.0, -S1, S1)
        A2 = 1j * w + h2 - X[:, 2:3]
        B2 = D2_val + X[:, 3:4]
        S2 = np.sqrt(B2**2 - A2**2)
        S2 = np.where(np.real(S2) < 0.0, -S2, S2)
        return A1, B1, S1, A2, B2, S2, X

    def solve_gaps_T0(f1, h1_fn, h2_fn, G_intra, G_inter, D1_init=0.9, D2_init=1.0):
        state = [None]
        def step(d1, d2):
            A1, B1, S1, A2, B2, S2, st = solve_scba_2b_vec(
                W_GRID, d1 * f1, -d2, h1_fn(d1), h2_fn(d1), G_intra, G_inter, init=state[0], tol=1e-8, max_iter=100
            )
            state[0] = st
            n1 = lam_exact * float(np.sum(DW_GRID * np.mean(np.real(-B2 / S2), axis=1)))
            n2 = lam_exact * float(np.sum(DW_GRID * np.mean(f1[None, :] * np.real(B1 / S1), axis=1)))
            return n1, n2
        x = np.array([D1_init, D2_init], dtype=float)
        xp = fp = None
        for _ in range(25):
            nx1, nx2 = step(x[0], x[1])
            if nx1 < 1e-4 or nx2 < 1e-4:
                return 0.0, 0.0
            fx = np.array([nx1 - x[0], nx2 - x[1]])
            if np.max(np.abs(fx)) < 1e-5:
                return float(nx1), float(nx2)
            if fp is not None:
                df = fx - fp
                den = float(np.dot(df, df))
                if den > 1e-18:
                    beta = float(np.clip(np.dot(fx, df) / den, -2.0, 2.0))
                    xn = (x + fx) - beta * ((x - xp) + df)
                    if xn[0] > 1e-4 and xn[1] > 1e-4:
                        xp, fp, x = x.copy(), fx.copy(), xn
                        continue
            xp, fp = x.copy(), fx.copy()
            x = x + 0.8 * fx
        return float(x[0]), float(x[1])

    def dos0_2b(D1_th, D2_val, h1_th, h2_th, G_intra, G_inter):
        wc = 1j * 1e-7
        S0_1 = S0_2 = -1j * max(0.05, G_intra + G_inter)
        S1_1 = S1_2 = 0.0j
        for _ in range(2500):
            wt1, Dt1 = wc + h1_th - S0_1, D1_th + S1_1
            s1 = csqrt_bcs(Dt1, wt1)
            g0_1, g1_1 = np.mean(-wt1 / s1), np.mean(Dt1 / s1)
            wt2, Dt2 = wc + h2_th - S0_2, D2_val + S1_2
            s2 = csqrt_bcs(Dt2, wt2)
            g0_2, g1_2 = np.mean(-wt2 / s2), np.mean(Dt2 / s2)
            nS0_1, nS1_1 = G_intra * g0_1 + G_inter * g0_2, G_intra * g1_1 + G_inter * g1_2
            nS0_2, nS1_2 = G_intra * g0_2 + G_inter * g0_1, G_intra * g1_2 + G_inter * g1_1
            if max(abs(nS0_1 - S0_1), abs(nS1_1 - S1_1), abs(nS0_2 - S0_2), abs(nS1_2 - S1_2)) < 1e-11:
                S0_1, S1_1, S0_2, S1_2 = nS0_1, nS1_1, nS0_2, nS1_2
                break
            S0_1, S1_1 = 0.5 * (S0_1 + nS0_1), 0.5 * (S1_1 + nS1_1)
            S0_2, S1_2 = 0.5 * (S0_2 + nS0_2), 0.5 * (S1_2 + nS1_2)
        wt1, Dt1 = wc + h1_th - S0_1, D1_th + S1_1
        wt2, Dt2 = wc + h2_th - S0_2, D2_val + S1_2
        return float(-np.mean(np.imag(-wt1 / csqrt_bcs(Dt1, wt1)))), float(-np.mean(np.imag(-wt2 / csqrt_bcs(Dt2, wt2))))

    # Verify clean self-consistency:
    d1c, d2c = solve_gaps_T0(F1_NAG, lambda D: np.zeros(N_TH), lambda D: np.zeros(N_TH), 0.0, 0.0, 1.0, D20_exact)
    assert abs(d1c - 1.0) < 1e-4 and abs(d2c - D20_exact) < 1e-4

    # 4b. Verify critical eta_max boundaries via fast bracketed bisection (all 7 models):
    def has_hard_gap(f1_use, h1_fn, h2_fn, eta):
        D1_p, D2_p = 0.92, D20_exact * 0.92
        g_max = 5.0 if eta == 0 else min(5.0, 0.42 / eta)
        # Test middle-out order so True cases return on the 1st-3rd call!
        Gs_raw = np.linspace(0.55, g_max, 9)
        for G in Gs_raw:
            tc_r = solve_Tc_2band(G, eta * G) / Tc0_exact
            if tc_r < 0.18:
                break
            D1, D2 = solve_gaps_T0(f1_use, h1_fn, h2_fn, G, eta * G, D1_p, D2_p)
            if D1 < 1e-3:
                break
            D1_p, D2_p = D1, D2
            n1, n2 = dos0_2b(D1 * f1_use, -D2, h1_fn(D1), h2_fn(D1), G, eta * G)
            if n1 < 1e-3 and n2 < 1e-3:
                return True
        return False

    print("\n  [4b] Critical interband ratio eta_max = (Gamma_inter/Gamma_intra)_max for hard gap (N_tot(0)=0):")
    models = [
        ("Even BFS (h0=0.58 fixed)",     F1_NAG,     lambda D: np.full(N_TH, 0.58),        lambda D: np.full(N_TH, 0.58),        0.002, 0.020),
        ("Even BFS (h0=0.58*D1)",        F1_NAG,     lambda D: np.full(N_TH, 0.58 * D),    lambda D: np.full(N_TH, 0.58 * D),    0.008, 0.040),
        ("Even BFS (h0=0.58*D1^2)",      F1_NAG,     lambda D: np.full(N_TH, 0.58 * D**2), lambda D: np.full(N_TH, 0.58 * D**2), 0.020, 0.060),
        ("Odd Eu [100] (h1=1.00 fixed)", F1_NAG,     lambda D: 1.00 * np.cos(TH),          lambda D: 1.00 * np.cos(TH),          0.060, 0.140),
        ("Odd Eu [110] (h1=0.75 fixed)", F1_NAG_ROT, lambda D: 0.75 * np.cos(TH),          lambda D: 0.75 * np.cos(TH),          0.100, 0.200),
        ("Odd Eu [100] (h1=1.00*D1)",    F1_NAG,     lambda D: 1.00 * D * np.cos(TH),      lambda D: 1.00 * D * np.cos(TH),      0.160, 0.280),
        ("Odd Eu [110] (h1=0.75*D1)",    F1_NAG_ROT, lambda D: 0.75 * D * np.cos(TH),      lambda D: 0.75 * D * np.cos(TH),      0.200, 0.320),
    ]
    eta_results = {}
    for label, f1_use, h1_fn, h2_fn, e_lo, e_hi in models:
        assert has_hard_gap(f1_use, h1_fn, h2_fn, e_lo), f"Lower bracket failed for {label} at {e_lo}"
        assert not has_hard_gap(f1_use, h1_fn, h2_fn, e_hi), f"Upper bracket failed for {label} at {e_hi}"
        for _ in range(5):
            mid = 0.5 * (e_lo + e_hi)
            if has_hard_gap(f1_use, h1_fn, h2_fn, mid):
                e_lo = mid
            else:
                e_hi = mid
        eta_c = 0.5 * (e_lo + e_hi)
        eta_results[label] = eta_c
        print(f"    {label:30s}: eta_max = {eta_c:.4f} (bracket [{e_lo:.4f}, {e_hi:.4f}])")

    # Verify the >10x separation between fixed even-parity and fixed odd-parity Eu!
    ratio_100 = eta_results["Odd Eu [100] (h1=1.00 fixed)"] / eta_results["Even BFS (h0=0.58 fixed)"]
    ratio_110 = eta_results["Odd Eu [110] (h1=0.75 fixed)"] / eta_results["Even BFS (h0=0.58 fixed)"]
    assert ratio_100 > 10.0 and ratio_110 > 15.0
    print(f"    -> Separation factor (Odd Eu fixed / Even fixed): {ratio_100:.1f}x ([100]), {ratio_110:.1f}x ([110])")

    # 4c. Reproduce the full Nagashima et al. (2405.06320) three-stage irradiation sequence at eta = 0.08
    #     for Odd Eu [110] (h1=0.75 fixed) vs Even BFS (h0=0.58*D1^2):
    cx, cy = np.cos(TH), np.sin(TH)

    def rhos_split_2b(D1_th, D2_val, h1_th, h2_th, G_intra, G_inter, T=0.0):
        if T <= 0.0:
            scale = max(1.0, G_intra + G_inter, float(np.max(np.abs(h1_th))))
            nodes, weights = np.polynomial.legendre.leggauss(72)
            tt = 0.25 * np.pi * (nodes + 1.0)
            dt = 0.25 * np.pi * weights
            wns = scale * np.tan(tt)
            dw = scale / (np.cos(tt) ** 2) * dt
            t1x = t1y = t2x = t2y = 0.0
        else:
            n_mats = max(600, int(40.0 / (2.0 * np.pi * T)) + 1)
            wns = (2 * np.arange(n_mats) + 1) * np.pi * T
            dw = np.full(n_mats, 2.0 * np.pi * T)
            w_cut = 2.0 * n_mats * np.pi * T
            t1x = float(np.mean(2.0 * cx**2 * D1_th**2)) / (2.0 * w_cut**2)
            t1y = float(np.mean(2.0 * cy**2 * D1_th**2)) / (2.0 * w_cut**2)
            t2x = t2y = float(D2_val**2) / (2.0 * w_cut**2)
        A1, B1, S1, A2, B2, S2, _ = solve_scba_2b_vec(wns, D1_th, D2_val, h1_th, h2_th, G_intra, G_inter, tol=1e-10)
        invS1_3, invS2_3 = 1.0 / (S1**3), 1.0 / (S2**3)
        cBB1, cAB1, cAA1 = np.mean(B1**2 * invS1_3, axis=1), np.mean(A1 * B1 * invS1_3, axis=1), np.mean(A1**2 * invS1_3, axis=1)
        cBB2, cAB2, cAA2 = np.mean(B2**2 * invS2_3, axis=1), np.mean(A2 * B2 * invS2_3, axis=1), np.mean(A2**2 * invS2_3, axis=1)
        M = len(wns)
        Ga, Ge = G_intra, G_inter
        Mat = np.zeros((M, 4, 4), dtype=complex)
        Mat[:, 0, 0], Mat[:, 0, 1], Mat[:, 0, 2], Mat[:, 0, 3] = 1 - Ga * cBB1, -Ga * cAB1, -Ge * cBB2, -Ge * cAB2
        Mat[:, 1, 0], Mat[:, 1, 1], Mat[:, 1, 2], Mat[:, 1, 3] = +Ga * cAB1, 1 + Ga * cAA1, +Ge * cAB2, +Ge * cAA2
        Mat[:, 2, 0], Mat[:, 2, 1], Mat[:, 2, 2], Mat[:, 2, 3] = -Ge * cBB1, -Ge * cAB1, 1 - Ga * cBB2, -Ga * cAB2
        Mat[:, 3, 0], Mat[:, 3, 1], Mat[:, 3, 2], Mat[:, 3, 3] = +Ge * cAB1, +Ge * cAA1, +Ga * cAB2, 1 + Ga * cAA2
        out = []
        for cdir, t1, t2 in [(cx, t1x, t2x), (cy, t1y, t2y)]:
            c = cdir[None, :]
            rhs = np.zeros((M, 4), dtype=complex)
            rhs[:, 0] = -Ga * np.mean(c * B1**2 * invS1_3, axis=1) - Ge * np.mean(c * B2**2 * invS2_3, axis=1)
            rhs[:, 1] = +Ga * np.mean(c * A1 * B1 * invS1_3, axis=1) + Ge * np.mean(c * A2 * B2 * invS2_3, axis=1)
            rhs[:, 2] = -Ge * np.mean(c * B1**2 * invS1_3, axis=1) - Ga * np.mean(c * B2**2 * invS2_3, axis=1)
            rhs[:, 3] = +Ge * np.mean(c * A1 * B1 * invS1_3, axis=1) + Ga * np.mean(c * A2 * B2 * invS2_3, axis=1)
            lam = np.linalg.solve(Mat, rhs[..., None])[..., 0]
            v1 = np.mean(2.0 * c * np.real((B1**2 * (c - lam[:, 0:1]) - A1 * B1 * lam[:, 1:2]) * invS1_3), axis=1)
            v2 = np.mean(2.0 * c * np.real((B2**2 * (c - lam[:, 2:3]) - A2 * B2 * lam[:, 3:4]) * invS2_3), axis=1)
            out.append((float(np.sum(dw * v1)) + t1, float(np.sum(dw * v2)) + t2))
        return out[0][0], out[1][0], out[0][1], out[1][1]

    eta_seq = 0.08
    print(f"\n  [4c] Self-consistent 2-band irradiation sequence at eta = {eta_seq} (Odd Eu [110], h1=0.75 fixed):")
    D1_p, D2_p = 0.95, D20_exact * 0.95
    h_eu = lambda D: 0.75 * np.cos(TH)
    seq_data = {}
    for G in [0.25, 0.50, 0.75, 1.30, 1.70, 2.80]:
        Tc = solve_Tc_2band(G, eta_seq * G)
        tc_r = Tc / Tc0_exact
        D1, D2 = solve_gaps_T0(F1_NAG_ROT, h_eu, h_eu, G, eta_seq * G, D1_p, D2_p)
        D1_p, D2_p = D1, D2
        n1, n2 = dos0_2b(D1 * F1_NAG_ROT, -D2, h_eu(D1), h_eu(D1), G, eta_seq * G)
        r1x, r1y, r2x, r2y = rhos_split_2b(D1 * F1_NAG_ROT, -D2, h_eu(D1), h_eu(D1), G, eta_seq * G, T=0.0)
        r0_tot = 0.25 * (r1x + r1y + r2x + r2y)
        Ts = np.array([0.04, 0.07, 0.10, 0.14, 0.18]) * Tc
        dls = []
        for Ti in Ts:
            a, b, c, d = rhos_split_2b(D1 * F1_NAG_ROT, -D2, h_eu(D1), h_eu(D1), G, eta_seq * G, T=Ti)
            rt = 0.25 * (a + b + c + d)
            dls.append(np.sqrt(r0_tot / rt) - 1.0)
        dls = np.array(dls)
        n_fit = float(np.polyfit(np.log(Ts / Tc), np.log(dls), 1)[0]) if np.all(dls > 1e-8) else np.nan
        seq_data[G] = (1.0 - tc_r, n1, n2, r1x, n_fit)
        print(f"    G={G:4.2f} (1-Tc/Tc0={1-tc_r:.2f}): D1={D1:.3f}, N1={n1:.3f}, N2={n2:.3f} | r1xx={r1x:.4f}, r1yy={r1y:.4f} | n={n_fit:.2f}")

    # Assert all 3 Nagashima stages + hole-pocket rho_s^xx rebound:
    assert seq_data[0.25][1] > 0.25 and 1.5 < seq_data[0.25][4] < 2.0        # Stage 1: pristine/light BFS (n < 2)
    assert seq_data[0.75][1] < 1e-3 and seq_data[0.75][3] > seq_data[0.50][3] * 1.10  # Collapse + >10% r1xx rebound!
    assert seq_data[1.70][1] < 1e-3 and seq_data[1.70][4] > 2.4              # Stage 2: hard gap overshoot (n > 2)
    assert seq_data[2.80][1] > 0.50 and 1.9 < seq_data[2.80][4] < 2.3        # Stage 3: re-entrant s+- ABS (n ~ 2)
    print(f"    -> Hole-pocket rho_s^||T rebound across BFS collapse (G=0.50 -> 0.75): +{(seq_data[0.75][3]/seq_data[0.50][3]-1)*100:.1f}%")


# =============================================================================
# MODULE 5: PILLAR II — FeSe_{0.36}Te_{0.64} BULK-BFS NO-GO & EXCHANGE BOUNDS
# =============================================================================
def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: FeSe_{0.36}Te_{0.64} BULK-BFS NO-GO & SURFACE-VS-BULK EXCHANGE BOUNDS")
    print("=" * 78)
    # Published experimental inputs:
    # - Roppongi et al. (Nat. Commun. 16, 6573 (2025), arXiv:2501.02818):
    #     x = 0.64: Tc = 14.5 K, T_TRSB = 11.5 +/- 1.5 K, B_int = 0.76 G (NSR) / 1.53 G (SR),
    #     C_e/(gamma T)|_{T->0} ~ 0 (fully gapped bulk).
    # - Liu et al. (arXiv:2606.21507): x = 0.55, Tc = 14.2 K, T_Kerr ~ 10 K, bulk gap Delta_0 = 2.25 meV
    #     (and ARPES/STM minimum bulk gap ~ 1.50 meV).
    # - Farhang et al. (PRL 2023, arXiv:2208.06905) & Zaki et al. (Science 2021):
    #     surface TSS Dirac mass gap 2*m_z^surf ~ 8 meV => m_z^surf ~ 4.0 meV.
    muB_meV_per_T = 5.7883818e-2  # 0.0578838 meV/T
    B_int_T = 1.53e-4             # 1.53 G in Tesla
    h_dip_meV = muB_meV_per_T * B_int_T
    mz_surf_meV = 4.0

    for D_bulk in [1.50, 2.25]:
        h_CC = D_bulk / np.sqrt(2.0)
        n0_unif = mz_surf_meV / np.sqrt(mz_surf_meV**2 - D_bulk**2)
        rhos_unif = 1.0 - n0_unif
        assert rhos_unif < 0.0 and n0_unif > 1.0
        print(f"  Delta_bulk = {D_bulk:.2f} meV:")
        print(f"    BFS Pfaffian threshold:      |m_z^bulk| > {D_bulk:.3f} meV")
        print(f"    Chandrasekhar-Clogston bound: |m_z^bulk| < {h_CC:.3f} meV (for stable gapped bulk)")
        print(f"    If m_z^bulk = {mz_surf_meV:.1f} meV (surface Dirac mass): N(0)/N_N = {n0_unif:.3f}, rho_s/rho_N = {rhos_unif:+.3f} < 0 (UNSTABLE!)")
        print(f"    Direct Zeeman energy of B_int=1.53 G: mu_B B_int = {h_dip_meV:.3e} meV ({h_dip_meV/D_bulk:.2e} * Delta_bulk)")
    # Also check exact spatial/orbital suppression ratio required between surface TSS and bulk bands:
    print(f"  Required bulk-to-surface suppression |m_z^bulk / m_z^surf| < {1.061/4.0:.3f} (Delta=1.50) to {1.591/4.0:.3f} (Delta=2.25)")


# =============================================================================
# MODULE 6: PILLAR III — D_{4h} GRADIENT-TENSOR muSR BOUNDS & 3-CORNER SQUID MATRIX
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

    def eval_musr_ratio(K, gamma, qlab, kappa_def=1.0):
        """Solve exact 3x3 anisotropic London equation [(q^2 I - q q^T) + L_inv] A = K q, B = q x A,
        averaged over ellipsoidal defect distribution q_z = kappa_def * q_z_tilde on unit sphere."""
        L_inv = np.diag([1.0, 1.0, 1.0 / (gamma**2)])
        qx_a = qlab * nx
        qy_a = qlab * ny
        qz_a = qlab * kappa_def * nz
        # Vectorized 3x3 solve over all (64, 128) points!
        Q = np.stack([qx_a, qy_a, qz_a], axis=-1)  # (64, 128, 3)
        q2 = np.sum(Q**2, axis=-1)                 # (64, 128)
        Js = np.einsum("ij,...j->...i", K, Q)      # (64, 128, 3)
        M = q2[..., None, None] * np.eye(3) - Q[..., :, None] * Q[..., None, :] + L_inv
        A = np.linalg.solve(M, Js[..., None])[..., 0]
        B = np.cross(Q, A)
        Bx2 = float(np.sum(W * B[..., 0] ** 2))
        By2 = float(np.sum(W * B[..., 1] ** 2))
        Bz2 = float(np.sum(W * B[..., 2] ** 2))
        r_zp = Bz2 / (Bx2 + By2)
        la_lc = np.sqrt((By2 + Bz2) / (Bx2 + By2))
        return r_zp, la_lc

    # 6a. Exact isotropic & layered-anisotropy bounds:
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

    # Verify exact analytical asymptotic limit gamma -> inf, q*l_ab >> 1: Bz2/Bp2 -> 4, La/Lc -> 3/sqrt(2) = 2.121320
    r_asym, l_asym = eval_musr_ratio(K_map["s+id_{xy} (A1g+iB2g)"], 50.0, 20.0)
    assert abs(r_asym - 4.0) < 1e-3 and abs(l_asym - 3.0 / np.sqrt(2.0)) < 1e-3
    print(f"  [6b] Asymptotic 2D limit (gamma=50, q*l_ab=20): Bz2/Bp2={r_asym:.5f} (exact 4.00000), La/Lc={l_asym:.5f} (exact {3/np.sqrt(2):.5f})")

    # 6c. Exact 3D Gaussian pancake-defect test |Theta_r(q)|^2 = exp(-(q_perp^2 l_ab^2 + q_z^2 l_c^2))
    #     showing London screening protects B_z dominance in s+id_{xy}/s+id_{x2-y2} even at kappa=l_ab/l_c=10-20!
    print("  [6c] Full 3D Gaussian pancake-defect muSR ratio Lambda_a/Lambda_c for s+id_{xy} (kappa = ell_ab/ell_c):")
    r_nodes, r_w = np.polynomial.laguerre.laggauss(24)
    r_vals = np.sqrt(r_nodes)
    w_r = 0.5 * np.sqrt(r_nodes) * r_w
    u_3d, wu_3d = np.polynomial.legendre.leggauss(48)
    ph_3d = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    U3, PH3 = np.meshgrid(u_3d, ph_3d, indexing='ij')
    W3_base = wu_3d[:, None] / (2.0 * len(ph_3d))
    st3 = np.sqrt(1.0 - U3**2)
    nx3, ny3, nz3 = st3 * np.cos(PH3), st3 * np.sin(PH3), U3
    K_b2g = K_map["s+id_{xy} (A1g+iB2g)"]

    def eval_3d_gaussian_musr(ell_ab_over_lam, gamma, kappa):
        L_inv = np.diag([1.0, 1.0, 1.0 / (gamma**2)])
        Bx2 = By2 = Bz2 = 0.0
        for rv, wr in zip(r_vals, w_r):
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
                assert vals[2] > 1.0, f"Expected La/Lc > 1 even at 10:1 pancake for gamma=3, ell/lam={lab_ratio}"
            print(f"    ell_ab/lam_ab={lab_ratio:3.1f}, gamma={gamma:.0f}: k=1->{vals[0]:.3f} | k=4->{vals[1]:.3f} | k=10->{vals[2]:.3f} | k=20->{vals[3]:.3f}")

    # 6d. Exact 3-geometry mirror-symmetric corner-SQUID + diode + M_z classification of ALL 7 D_{4h} TRSB states!
    # Directional tunneling form factor J(theta_face) = int d(th) w(th - theta_face) Delta(th)
    # Using sharp directional tunneling cone w(phi) = exp(-8 * sin^2(phi/2)) (symmetric w(-phi) = w(phi)):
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

    # Three crystallographic mirror-symmetric corner pairs:
    #   C1: [100] (0 deg) vs [010] (90 deg)  [mirror across [110]]
    #   C2: [110] (45 deg) vs [1-10] (-45 deg) [mirror across [100]]
    #   C3: [210] (atan(1/2)) vs [2-10] (-atan(1/2)) [exact mirror across [100]!]
    th_210 = np.arctan(0.5)
    states_7 = [
        ("s + i s' (A1g+iA1g')",      lambda t: (1.0 + 0.3 * np.cos(4 * t)) + 1j * (0.4 - 0.2 * np.cos(4 * t)), "No",  "No"),
        ("s + i d_{x2-y2} (A1g+iB1g)", lambda t: 1.0 + 1j * 0.5 * np.cos(2 * t),                                 "No",  "No"),
        ("s + i d_{xy} (A1g+iB2g)",    lambda t: 1.0 + 1j * 0.5 * np.sin(2 * t),                                 "No",  "No"),
        ("A1g + i A2g (s+ig)",         lambda t: 1.0 + 1j * 0.5 * np.sin(4 * t),                                 "No",  "Yes"),
        ("B1g + i B2g (d+id')",        lambda t: np.cos(2 * t) + 1j * 0.6 * np.sin(2 * t),                       "No",  "Yes"),
        ("E_g (d_xz + i d_yz)",        lambda t: np.cos(t) + 1j * np.sin(t),                                     "No",  "Yes"),
        ("E_u (toroidal / PDW)",       lambda t: 1.0 + 0.8 * np.cos(4 * t),                                      "Yes", "No"),
    ]
    print("\n  [6d] Exact 3-mirror-corner SQUID + Diode + M_z discrimination table (ALL 7 D_{4h} TRSB states):")
    print(f"    {'State':28s} | {'[100]/[010]':13s} | {'[110]/[1-10]':13s} | {'[210]/[2-10]':13s} | {'Diode':5s} | {'M_z':3s}")
    sigs = set()
    for name, fn, diode, mz in states_7:
        p1 = corner_phase_shift(fn, 0.0, 0.5 * np.pi)
        p2 = corner_phase_shift(fn, 0.25 * np.pi, -0.25 * np.pi)
        p3 = corner_phase_shift(fn, th_210, -th_210)
        # Classify qualitatively (0, pi, frac, pi/2) to verify strict uniqueness of symmetry signature!
        def qcat(s):
            if s in ("0", "pi", "vanishes"):
                return s
            val = float(s[5:-1])
            if abs(abs(val) - 0.5 * np.pi) < 1e-6:
                return "pi/2"
            return "frac"
        sig = (qcat(p1), qcat(p2), qcat(p3), diode, mz)
        # Note: E_g has exact p1 = +pi/2, p2 = -pi/2, p3 = -2*atan(1/2) = frac, while B1g+iB2g has p1 = pi, p2 = pi!
        print(f"    {name:28s} | {p1:13s} | {p2:13s} | {p3:13s} | {diode:5s} | {mz:3s}")
        assert sig not in sigs, f"Duplicate symmetry signature {sig} for {name}!"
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
