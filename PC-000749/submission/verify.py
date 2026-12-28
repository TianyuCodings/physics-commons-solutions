#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000749 (PC-749):
"Physical trigger and power threshold of tokamak H-mode"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Verifies all analytical theorems, PDE symmetries, Floquet spectral identities,
converged unified mixed RDW-IDW threshold surfaces, exact rational scaling laws,
parameter-free exponent invariants, Delabie et al. (2026) Table 1 benchmarks,
and ITER/SPARC H-mode access projections.
"""

from fractions import Fraction as F
import time
import numpy as np
from scipy.linalg import lu_factor, lu_solve, eig
from scipy.optimize import brentq


# ==============================================================================
# SHARED PDE SOLVER FOR DE LUCCA ET AL. (PRL 137, 205101 / arXiv:2605.00624)
# EQS. (2)-(6)
# ==============================================================================
def make_metric(theta, chiral=True, c_tor=0.25, xpt_depth=0.55,
                theta_X=-0.5 * np.pi, c_h=0.0):
    """Return radial metric g(theta) = |grad x|^2 > 0 and integrated local shear h(theta)."""
    if chiral:
        g = 1.0 + c_tor * np.cos(theta) - xpt_depth * np.exp(-2.0 * (1.0 - np.cos(theta - theta_X)))
        h = c_h * np.sin(theta - theta_X)
    else:
        g = 1.0 + c_tor * np.cos(theta)
        h = c_h * np.sin(theta)
    return g, h


def solve_ql_ivp(ky, beta_A, beta_nu, beta_mu, Omega_E, sigma_T, sigma_p=1.0,
                 s_hat=2.0, chiral=True, c_h=0.0, N_theta=128, theta_max=6.0 * np.pi,
                 c_tau=1.0, n_steps=320, init_mode='unsheared', th0_fixed=0.0,
                 two_sided=False, check_energy=False):
    """
    Solve De Lucca et al. (2026) Eqs. (2)-(6) on [-theta_max, theta_max] over
    t in [-tau/2, +tau/2] (tau = c_tau / |Omega_E|) using Strang-split exact
    exponential resistive damping + RK4 for the non-dissipative skew-Hermitian part.
    Nyquist mode is zeroed so the spectral derivative is strictly real-preserving.
    """
    dtheta = 2.0 * theta_max / N_theta
    # Symmetric cell-centered grid so theta -> -theta is exact on discrete grid too
    theta = (np.arange(N_theta) - 0.5 * N_theta + 0.5) * dtheta
    g, h = make_metric(theta, chiral=chiral, c_h=c_h)
    g_avg = np.mean(g)
    k_th = 2.0 * np.pi * np.fft.fftfreq(N_theta, d=dtheta)
    if N_theta % 2 == 0:
        k_th[N_theta // 2] = 0.0
    ik_th = 1j * k_th

    w0 = sigma_T * ky * np.sqrt(beta_A)
    inv_bmu = 0.0 if np.isinf(beta_mu) else 1.0 / beta_mu
    inv_bnu = 0.0 if np.isinf(beta_nu) else 1.0 / beta_nu

    def d_dth(arr):
        return np.fft.ifft(ik_th * np.fft.fft(arr))

    def get_K(t):
        th_eff = theta + h - sigma_T * Omega_E * t
        return (ky ** 2) * (1.0 / g + (s_hat ** 2) * (th_eff ** 2) * g), th_eff

    def rhs_nd(t, u1, u2, u3):
        K, _ = get_K(t)
        f_mu = 1.0 + K * inv_bmu
        phi = u2 / K
        A = u3 / f_mu
        dKA = d_dth(K * A)
        return (-1j * w0 * phi - sigma_p * dKA,
                +sigma_p * dKA,
                -1j * w0 * A + sigma_p * d_dth(phi - u1))

    def integrate_seg(t_a, t_b, u1_0, u2_0, u3_0, nst):
        dt = (t_b - t_a) / nst
        ts = np.linspace(t_a, t_b, nst + 1)
        u1, u2, u3 = u1_0.copy(), u2_0.copy(), u3_0.copy()
        pi_t = np.zeros(nst + 1)
        p2_t = np.zeros(nst + 1)
        E_t = np.zeros(nst + 1)
        D_t = np.zeros(nst + 1)
        R_t = np.zeros(nst + 1)
        for idx in range(nst + 1):
            t = ts[idx]
            K, th_eff = get_K(t)
            f_mu = 1.0 + K * inv_bmu
            phi = u2 / K
            A = u3 / f_mu
            pi_t[idx] = np.sum((g / g_avg) * s_hat * th_eff * (np.abs(phi) ** 2 - np.abs(A) ** 2)) * dtheta
            p2_t[idx] = np.sum(np.abs(phi) ** 2) * dtheta
            if check_energy:
                E_t[idx] = 0.5 * np.sum(np.abs(u1) ** 2 + K * np.abs(phi) ** 2 + K * f_mu * np.abs(A) ** 2) * dtheta
                D_t[idx] = w0 * np.sum(np.imag(np.conj(u1) * phi)) * dtheta
                R_t[idx] = inv_bnu * np.sum((K ** 2) * np.abs(A) ** 2) * dtheta
            if idx < nst:
                if inv_bnu > 0.0:
                    Kh, _ = get_K(t + 0.25 * dt)
                    u3 = u3 * np.exp(-0.5 * dt * (Kh * inv_bnu / (1.0 + Kh * inv_bmu)))
                tm = t + 0.5 * dt
                k1 = rhs_nd(t, u1, u2, u3)
                k2 = rhs_nd(tm, u1 + 0.5 * dt * k1[0], u2 + 0.5 * dt * k1[1], u3 + 0.5 * dt * k1[2])
                k3 = rhs_nd(tm, u1 + 0.5 * dt * k2[0], u2 + 0.5 * dt * k2[1], u3 + 0.5 * dt * k2[2])
                k4 = rhs_nd(t + dt, u1 + dt * k3[0], u2 + dt * k3[1], u3 + dt * k3[2])
                u1 = u1 + (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
                u2 = u2 + (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
                u3 = u3 + (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
                if inv_bnu > 0.0:
                    Kh2, _ = get_K(t + 0.75 * dt)
                    u3 = u3 * np.exp(-0.5 * dt * (Kh2 * inv_bnu / (1.0 + Kh2 * inv_bmu)))
        edge = (np.abs(u1[0]) + np.abs(u1[-1]) + np.abs(u2[0]) + np.abs(u2[-1])) / (
            np.max(np.abs(u1)) + np.max(np.abs(u2)) + 1e-30
        )
        return ts, pi_t, p2_t, E_t, D_t, R_t, edge

    tau = c_tau / abs(Omega_E) if Omega_E != 0.0 else 1.0 / 0.3
    if two_sided:
        env = np.exp(-0.5 * ((theta - th0_fixed) / 1.0) ** 2)
        K0, _ = get_K(0.0)
        u1_0 = env.astype(np.complex128)
        u2_0 = (K0 * env).astype(np.complex128)
        u3_0 = np.zeros(N_theta, dtype=np.complex128)
        ts_p, pi_p, p2_p, E_p, D_p, R_p, e_p = integrate_seg(0.0, +0.5 * tau, u1_0, u2_0, u3_0, n_steps // 2)
        ts_m, pi_m, p2_m, E_m, D_m, R_m, e_m = integrate_seg(0.0, -0.5 * tau, u1_0, u2_0, u3_0, n_steps // 2)
        ts = np.concatenate([ts_m[::-1][:-1], ts_p])
        pi_t = np.concatenate([pi_m[::-1][:-1], pi_p])
        p2_t = np.concatenate([p2_m[::-1][:-1], p2_p])
        E_t = np.concatenate([E_m[::-1][:-1], E_p])
        D_t = np.concatenate([D_m[::-1][:-1], D_p])
        R_t = np.concatenate([R_m[::-1][:-1], R_p])
        edge = max(e_p, e_m)
    else:
        t_start = -0.5 * tau
        th0 = sigma_T * Omega_E * t_start if init_mode == 'unsheared' else th0_fixed
        env = np.exp(-0.5 * ((theta - th0) / 1.0) ** 2)
        K0, _ = get_K(t_start)
        u1_0 = env.astype(np.complex128)
        u2_0 = (K0 * env).astype(np.complex128)
        u3_0 = np.zeros(N_theta, dtype=np.complex128)
        ts, pi_t, p2_t, E_t, D_t, R_t, edge = integrate_seg(t_start, +0.5 * tau, u1_0, u2_0, u3_0, n_steps)

    Pi_avg = np.trapezoid(pi_t, ts) / tau
    P2_avg = np.trapezoid(p2_t, ts) / tau
    res = {'Pi': Pi_avg, 'P2': P2_avg, 'Pi_norm': Pi_avg / (P2_avg + 1e-30), 'edge': edge}
    if check_energy:
        D_avg = np.trapezoid(D_t, ts) / tau
        R_avg = np.trapezoid(R_t, ts) / tau
        dE_avg = (E_t[-1] - E_t[0]) / tau
        LHS = -sigma_T * Omega_E * s_hat * g_avg * (ky ** 2) * Pi_avg
        RHS = D_avg - R_avg - dE_avg
        res.update({
            'LHS': LHS, 'RHS': RHS, 'D': D_avg, 'R': R_avg, 'dE': dE_avg,
            'rel_err': abs(LHS - RHS) / (abs(LHS) + abs(RHS) + 1e-30)
        })
    return res


def build_D4_skew(N, dxi):
    """Non-bipartite 4th-order centered skew-symmetric finite-difference matrix (D^T = -D)."""
    D = np.zeros((N, N))
    for i in range(N):
        if i + 1 < N:
            D[i, i + 1] = +8.0 / (12.0 * dxi)
        if i - 1 >= 0:
            D[i, i - 1] = -8.0 / (12.0 * dxi)
        if i + 2 < N:
            D[i, i + 2] = -1.0 / (12.0 * dxi)
        if i - 2 >= 0:
            D[i, i - 2] = +1.0 / (12.0 * dxi)
    assert np.max(np.abs(D + D.T)) < 1e-14
    return D


def floquet_monodromy(ky, beta_A, beta_nu, beta_mu, Omega_E, sigma_T, chiral=True,
                      c_h=0.0, s_hat=2.0, N_xi=32, xi_max=4.0 * np.pi, n_steps=80,
                      compute_stress=False):
    """
    Build Crank-Nicolson monodromy matrix M over one Floquet period T_F = 2*pi/|Omega_E|
    in co-moving coordinate xi = theta - sigma_T * Omega_E * t.
    """
    dxi = 2.0 * xi_max / (N_xi + 1)
    xi = np.linspace(-xi_max + dxi, xi_max - dxi, N_xi)
    D = build_D4_skew(N_xi, dxi)
    w0 = sigma_T * ky * np.sqrt(beta_A)
    inv_bmu = 0.0 if np.isinf(beta_mu) else 1.0 / beta_mu
    inv_bnu = 0.0 if np.isinf(beta_nu) else 1.0 / beta_nu
    T_F = 2.0 * np.pi / abs(Omega_E)
    dt = T_F / n_steps
    I3 = np.eye(3 * N_xi, dtype=np.complex128)
    Z = np.zeros((N_xi, N_xi), dtype=np.complex128)

    def build_A(t):
        theta = xi + sigma_T * Omega_E * t
        g, h = make_metric(theta, chiral=chiral, c_h=c_h)
        K = (ky ** 2) * (1.0 / g + (s_hat ** 2) * ((xi + h) ** 2) * g)
        f_mu = 1.0 + K * inv_bmu
        adv = sigma_T * Omega_E * D
        invK = np.diag(1.0 / K)
        Kmat = np.diag(K)
        invf = np.diag(1.0 / f_mu)
        return np.block([
            [adv, -1j * w0 * invK, -D @ (Kmat @ invf)],
            [Z,   adv,             +D @ (Kmat @ invf)],
            [-D,  +D @ invK,       adv - np.diag((1j * w0 + K * inv_bnu) / f_mu)]
        ])

    M = I3.copy()
    for step in range(n_steps):
        Am = build_A((step + 0.5) * dt)
        M = lu_solve(lu_factor(I3 - 0.5 * dt * Am), (I3 + 0.5 * dt * Am) @ M)

    if not compute_stress:
        return np.linalg.eigvals(M), T_F, None, None

    evals, evecs = eig(M)
    idx = int(np.argmax(np.abs(evals)))
    lam = evals[idx]
    v0 = evecs[:, idx]
    gamma_F = np.log(np.abs(lam)) / T_F

    u = v0.copy()
    pi_num = 0.0
    p2_den = 0.0
    edge_max = 0.0
    th_fine = np.linspace(-np.pi, np.pi, 1000, endpoint=False)
    g_avg = np.mean(make_metric(th_fine, chiral=chiral, c_h=c_h)[0])
    for step in range(n_steps):
        t = step * dt
        uh = u * np.exp(-gamma_F * t)
        u2_v, u3_v = uh[N_xi:2 * N_xi], uh[2 * N_xi:]
        theta = xi + sigma_T * Omega_E * t
        g, h = make_metric(theta, chiral=chiral, c_h=c_h)
        K = (ky ** 2) * (1.0 / g + (s_hat ** 2) * ((xi + h) ** 2) * g)
        f_mu = 1.0 + K * inv_bmu
        phi = u2_v / K
        A = u3_v / f_mu
        pi_num += np.sum((g / g_avg) * s_hat * (xi + h) * (np.abs(phi) ** 2 - np.abs(A) ** 2)) * dxi * dt
        p2_den += np.sum(np.abs(phi) ** 2) * dxi * dt
        edge_max = max(edge_max, (abs(phi[0]) + abs(phi[-1])) / (np.max(np.abs(phi)) + 1e-30))
        Am = build_A((step + 0.5) * dt)
        u = lu_solve(lu_factor(I3 - 0.5 * dt * Am), (I3 + 0.5 * dt * Am) @ u)

    Pi_norm = pi_num / (p2_den + 1e-30)
    return evals, T_F, -sigma_T * Pi_norm, edge_max


def main():
    t_start_all = time.time()
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-000749 (L-H TRANSITION TRIGGER & POWER THRESHOLD)")
    print("=" * 78)

    # ==========================================================================
    # PART 1: THEOREM 1 — EXACT FREE-ENERGY-STRESS CONSERVATION IDENTITY
    # ==========================================================================
    print("\n[PART 1] Theorem 1: Exact Free-Energy-Stress Conservation Identity (chiral g, h)")
    for name, bnu, bmu in [
        ("Pure RDW", 0.07, np.inf),
        ("Mixed", 0.12, 0.12),
        ("Pure IDW (nu=0)", np.inf, 0.07),
    ]:
        errs = []
        for nst in (400, 800, 1600):
            r = solve_ql_ivp(0.25, 10.0, bnu, bmu, 0.3, -1.0, c_h=0.3,
                             N_theta=192, theta_max=8.0 * np.pi, n_steps=nst, check_energy=True)
            errs.append((r['rel_err'], r['LHS'], r['RHS'], r['edge']))
        ratio1 = errs[0][0] / errs[1][0]
        ratio2 = errs[1][0] / errs[2][0]
        print(f"  {name:16s}: LHS={errs[-1][1]:+.6f}, RHS={errs[-1][2]:+.6f}, edge={errs[-1][3]:.1e} "
              f"| rel_err(400/800/1600)={errs[0][0]:.2e}/{errs[1][0]:.2e}/{errs[2][0]:.2e} "
              f"(ratios {ratio1:.2f}, {ratio2:.2f})")
        assert errs[-1][0] < 1.5e-4, f"Conservation failed for {name}"
        assert ratio1 > 3.5 and ratio2 > 3.5, f"Expected O(dt^2) convergence for {name}"
        assert errs[-1][3] < 1e-3, f"Boundary leak for {name}"

    # ==========================================================================
    # PART 2: THEOREM 2 — EXACT CONJUGATION SYMMETRY & MISSING 5TH CONDITION
    # ==========================================================================
    print("\n[PART 2] Theorem 2: Exact Conjugation Symmetry & Missing 5th Condition")
    for name, bnu, bmu in [
        ("Pure RDW", 0.07, np.inf),
        ("Mixed", 0.12, 0.12),
        ("Pure IDW (nu=0)", np.inf, 0.07),
    ]:
        rp = solve_ql_ivp(0.25, 10.0, bnu, bmu, +0.3, -1.0, c_h=0.3, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
        rm = solve_ql_ivp(0.25, 10.0, bnu, bmu, -0.3, +1.0, c_h=0.3, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
        diff = abs(rp['Pi_norm'] - rm['Pi_norm'])
        print(f"  Pi(-1,+0.3) vs Pi(+1,-0.3) [{name:15s}]: {rp['Pi_norm']:+.10f} vs {rm['Pi_norm']:+.10f}, |diff|={diff:.2e}")
        assert diff < 1e-13

    # Verify exact up-down symmetry on symmetric metric (Condition i)
    rsf = solve_ql_ivp(0.25, 10.0, 0.07, np.inf, +0.3, -1.0, chiral=False, c_h=0.3, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
    rsu = solve_ql_ivp(0.25, 10.0, 0.07, np.inf, +0.3, +1.0, chiral=False, c_h=0.3, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
    diff_ud = abs((-(-1.0) * rsf['Pi_norm']) - (-(+1.0) * rsu['Pi_norm']))
    print(f"  Up-down symmetric metric: -sT*Pi(fav)={+rsf['Pi_norm']:+.10f}, -sT*Pi(unf)={-rsu['Pi_norm']:+.10f}, |diff|={diff_ud:.2e}")
    assert diff_ud < 1e-13

    # Radial well asymmetry scan (w_+ = I_+ / (I_+ + I_-), r_om = |Omega_+| / |Omega_-|)
    print("  Radial E_r-well asymmetry scan (ky=0.25, beta_A=10, |Om_+|=0.30, |Om_-|=0.30/r_om):")

    def find_bnu_star(w_plus, r_om, sigma_T, lo, hi):
        Om_p = 0.30
        Om_m = 0.30 / r_om
        def M_val(bnu):
            Sp = -sigma_T * solve_ql_ivp(0.25, 10.0, bnu, np.inf, +Om_p, sigma_T, N_theta=128, theta_max=6.0 * np.pi, n_steps=320)['Pi_norm']
            Sm = +sigma_T * solve_ql_ivp(0.25, 10.0, bnu, np.inf, -Om_m, sigma_T, N_theta=128, theta_max=6.0 * np.pi, n_steps=320)['Pi_norm']
            return w_plus * Sp + (1.0 - w_plus) * Sm
        return brentq(M_val, lo, hi, xtol=1e-4)

    well_cases = [
        ("Symmetric well (w+=0.50, r_om=1.0)",  0.50, 1.0, (0.15, 0.45), (0.15, 0.45)),
        ("Inner-dom well (w+=0.35, r_om=1.0)",  0.35, 1.0, (0.25, 0.60), (0.10, 0.35)),
        ("Outer-dom well (w+=0.65, r_om=1.0)",  0.65, 1.0, (0.10, 0.35), (0.25, 0.60)),
        ("Frei-2026 shear (w+=0.50, r_om=1.6)", 0.50, 1.6, (0.10, 0.30), (0.10, 0.30)),
        ("Frei-2026 + outer I (w+=0.65, 1.6)",  0.65, 1.6, (0.08, 0.25), (0.15, 0.40)),
        ("Outer-dom + shear (w+=0.70, 1.6)",    0.70, 1.6, (0.08, 0.25), (0.18, 0.50)),
        ("Outer layer only (w+=1.00, r_om=1.0)",1.00, 1.0, (0.05, 0.20), (0.70, 1.80)),
    ]
    A_well = {}
    for label, wp, rom, br_f, br_u in well_cases:
        bf = find_bnu_star(wp, rom, -1.0, *br_f)
        bu = find_bnu_star(wp, rom, +1.0, *br_u)
        A_well[label] = bu / bf
        print(f"    {label:38s}: bnu*(fav)={bf:.5f}, bnu*(unf)={bu:.5f}, A_nu={bu / bf:.4f}")
    assert abs(A_well["Symmetric well (w+=0.50, r_om=1.0)"] - 1.0) < 1e-4
    assert A_well["Inner-dom well (w+=0.35, r_om=1.0)"] < 0.6
    assert A_well["Outer-dom well (w+=0.65, r_om=1.0)"] > 1.8
    assert abs(A_well["Inner-dom well (w+=0.35, r_om=1.0)"] * A_well["Outer-dom well (w+=0.65, r_om=1.0)"] - 1.0) < 1e-3

    # ==========================================================================
    # PART 3: THEOREM 3 — EXACT FLOQUET ISOSPECTRALITY & NON-NORMAL STRESS ASYM
    # ==========================================================================
    print("\n[PART 3] Theorem 3: Exact Floquet Isospectrality (4th-order skew FD, chiral g & h)")
    for name, bnu, bmu, ch in [
        ("Pure IDW (nu=0)", np.inf, 0.10, 0.0),
        ("Pure RDW (mu=0)", 0.07, np.inf, 0.0),
        ("Mixed (bnu=bmu)", 0.10, 0.10, 0.0),
        ("Mixed + chiral h", 0.10, 0.10, 0.3),
    ]:
        ef, TF, _, _ = floquet_monodromy(0.25, 10.0, bnu, bmu, 0.3, -1.0, chiral=True, c_h=ch)
        eu, _, _, _ = floquet_monodromy(0.25, 10.0, bnu, bmu, 0.3, +1.0, chiral=True, c_h=ch)
        eu_c = np.conj(eu)
        max_spec_diff = max(np.min(np.abs(lam - eu_c)) for lam in ef)
        gf = np.log(np.max(np.abs(ef))) / TF
        gu = np.log(np.max(np.abs(eu))) / TF
        print(f"  {name:18s}: gam_f={gf:+.6f}, gam_u={gu:+.6f}, |dg|={abs(gf - gu):.2e}, "
              f"max_j|lam_f-conj(lam_u)|={max_spec_diff:.2e}")
        assert abs(gf - gu) < 1e-13
        assert max_spec_diff < 1e-10

    # Dominant Floquet eigenvector stress asymmetry: zero for symmetric metric, nonzero for chiral!
    ef_s, TFs, sf_s, edge_s = floquet_monodromy(0.25, 10.0, 0.05, np.inf, 0.3, -1.0, chiral=False, N_xi=36, n_steps=100, compute_stress=True)
    eu_s, _,   su_s, _      = floquet_monodromy(0.25, 10.0, 0.05, np.inf, 0.3, +1.0, chiral=False, N_xi=36, n_steps=100, compute_stress=True)
    ef_c, TFc, sf_c, edge_c = floquet_monodromy(0.25, 10.0, 0.05, np.inf, 0.3, -1.0, chiral=True,  N_xi=36, n_steps=100, compute_stress=True)
    eu_c, _,   su_c, _      = floquet_monodromy(0.25, 10.0, 0.05, np.inf, 0.3, +1.0, chiral=True,  N_xi=36, n_steps=100, compute_stress=True)
    print(f"  Floquet eigenvector -sT*Pi (bnu=0.05, sym metric):   fav={sf_s:+.6f}, unf={su_s:+.6f}, |diff|={abs(sf_s - su_s):.2e}, edge={edge_s:.1e}")
    print(f"  Floquet eigenvector -sT*Pi (bnu=0.05, chiral LSN):   fav={sf_c:+.6f}, unf={su_c:+.6f}, |diff|={abs(sf_c - su_c):.2e}, edge={edge_c:.1e}")
    assert abs(sf_s - su_s) < 1e-12
    assert abs(sf_c - su_c) > 1e-4

    # ==========================================================================
    # PART 4: THEOREM 4 — COLLISIONLESS IDW INSTABILITY (beta_mu < 1) & nu=0 BREAKING
    # ==========================================================================
    print("\n[PART 4] Theorem 4: Exact Collisionless IDW Instability (beta_mu < 1) & Condition (iv)")
    # Verify exact algebraic identity: (s^2 + 18*a*s - 27*a^2)^2 - 64*a*s^3 == (a - s)*(9*a - s)^3
    for a_val, s_val in [(F(5, 2), F(9, 8)), (F(13, 3), F(7, 4)), (F(11, 10), F(11, 10)), (F(101, 100), F(11, 10))]:
        lhs_id = (s_val ** 2 + 18 * a_val * s_val - 27 * a_val ** 2) ** 2 - 64 * a_val * (s_val ** 3)
        rhs_id = (a_val - s_val) * ((9 * a_val - s_val) ** 3)
        assert lhs_id == rhs_id
    print("  Exact algebraic identity verified: (s^2+18as-27a^2)^2 - 64as^3 == (a-s)(9a-s)^3")

    # Numerical check of cubic f_mu*w^3 - w_* w^2 - k_par^2*(1+K)*w + k_par^2*w_* = 0
    K_loc = 0.125
    w_star = 0.25 * np.sqrt(10.0)
    kps = np.linspace(0.01, 6.0, 600)
    for bmu_test in (0.01, 0.06, 0.50, 0.99, 1.00, 1.50):
        f_mu = 1.0 + K_loc / bmu_test
        gmax = max(np.max(np.imag(np.roots([f_mu, -w_star, -(kp ** 2) * (1.0 + K_loc), (kp ** 2) * w_star]))) for kp in kps)
        print(f"    nu=0 local cubic at beta_mu={bmu_test:4.2f}: max gamma = {gmax:.6f}")
        if bmu_test < 1.0:
            assert gmax > 1e-4
        else:
            assert gmax < 1e-12

    # Two-sided T-symmetric evolution at nu=0
    rts_f = solve_ql_ivp(0.25, 10.0, np.inf, 0.10, +0.3, -1.0, two_sided=True, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
    rts_u = solve_ql_ivp(0.25, 10.0, np.inf, 0.10, +0.3, +1.0, two_sided=True, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
    rts_m = solve_ql_ivp(0.25, 10.0, np.inf, 0.10, -0.3, -1.0, two_sided=True, N_theta=160, theta_max=8.0 * np.pi, n_steps=500)
    d_t1 = abs(rts_f['Pi_norm'] - rts_u['Pi_norm'])
    d_t2 = abs(rts_f['Pi_norm'] - rts_m['Pi_norm'])
    print(f"  Two-sided T-sym (nu=0): Pi(-1,+0.3)={rts_f['Pi_norm']:+.10f}, |Pi(-1,+)-Pi(+1,+)|={d_t1:.2e}, |Pi(-1,+)-Pi(-1,-)|={d_t2:.2e}")
    assert d_t1 < 1e-13 and d_t2 < 1e-13

    # Smooth causal nu -> 0+ limit
    print("  Causal smooth nu -> 0+ limit (w+=0.65, r_om=1.6, beta_mu=0.10, ky=0.25):")
    diffs_lim = []
    for bnu_lim in (0.2, 1.0, 10.0, 100.0, np.inf):
        def M_lim(sT):
            Sp = -sT * solve_ql_ivp(0.25, 10.0, bnu_lim, 0.10, +0.30, sT, N_theta=128, theta_max=6.0 * np.pi, n_steps=320)['Pi_norm']
            Sm = +sT * solve_ql_ivp(0.25, 10.0, bnu_lim, 0.10, -0.30 / 1.6, sT, N_theta=128, theta_max=6.0 * np.pi, n_steps=320)['Pi_norm']
            return 0.65 * Sp + 0.35 * Sm
        mf, mu = M_lim(-1.0), M_lim(+1.0)
        diffs_lim.append(mf - mu)
        print(f"    beta_nu={str(bnu_lim):>6s}: M(fav)={mf:+.6f}, M(unf)={mu:+.6f}, diff={mf - mu:+.6f}")
    assert abs(diffs_lim[-1]) > 0.05 and abs(diffs_lim[-1] - diffs_lim[-2]) < 1e-4

    # ==========================================================================
    # PART 5: UNIFIED MIXED RDW-IDW SURFACE (FAV vs UNFAV) & EXACT L_p MINIMUM
    # ==========================================================================
    print("\n[PART 5] Converged Unified Mixed RDW-IDW Surface (w+=0.70, r_om=1.6, ky=0.25)")

    def well_asym(bnu, bmu, sigma_T, N_theta=128, theta_max=6.0 * np.pi, n_steps=320):
        Sp = -sigma_T * solve_ql_ivp(0.25, 10.0, bnu, bmu, +0.30, sigma_T, N_theta=N_theta, theta_max=theta_max, n_steps=n_steps)['Pi_norm']
        Sm = +sigma_T * solve_ql_ivp(0.25, 10.0, bnu, bmu, -0.30 / 1.6, sigma_T, N_theta=N_theta, theta_max=theta_max, n_steps=n_steps)['Pi_norm']
        return 0.70 * Sp + 0.30 * Sm

    # Grid & timestep convergence at mu_hat = 1
    conv_pts = []
    for Nth, nst, thm in ((128, 320, 6.0 * np.pi), (192, 500, 8.0 * np.pi), (256, 700, 8.0 * np.pi)):
        bf = brentq(lambda b: well_asym(b, b, -1.0, N_theta=Nth, theta_max=thm, n_steps=nst), 0.18, 0.32, xtol=1e-5)
        bu = brentq(lambda b: well_asym(b, b, +1.0, N_theta=Nth, theta_max=thm, n_steps=nst), 0.38, 0.62, xtol=1e-5)
        conv_pts.append((bf, bu))
        print(f"  Convergence (N={Nth:3d}, nst={nst:3d}, thmax={thm / np.pi:.0f}pi): "
              f"b*(fav)={bf:.6f}, b*(unf)={bu:.6f}, A(1)={bu / bf:.5f}")
    assert abs(conv_pts[2][0] - conv_pts[1][0]) / conv_pts[2][0] < 1e-3
    assert abs(conv_pts[2][1] - conv_pts[1][1]) / conv_pts[2][1] < 1e-3

    bnu0_f = brentq(lambda b: well_asym(b, np.inf, -1.0), 0.08, 0.22, xtol=1e-5)
    bmu0_f = brentq(lambda b: well_asym(np.inf, b, -1.0), 0.08, 0.22, xtol=1e-5)
    bnu0_u = brentq(lambda b: well_asym(b, np.inf, +1.0), 0.20, 0.45, xtol=1e-5)
    bmu0_u = brentq(lambda b: well_asym(np.inf, b, +1.0), 0.15, 0.35, xtol=1e-5)
    A_nu = bnu0_u / bnu0_f
    A_mu = bmu0_u / bmu0_f
    print(f"  Pure RDW (mu_hat=0):   bnu*(fav)={bnu0_f:.5f}, bnu*(unf)={bnu0_u:.5f}, A_nu={A_nu:.4f}")
    print(f"  Pure IDW (mu_hat=inf): bmu*(fav)={bmu0_f:.5f}, bmu*(unf)={bmu0_u:.5f}, A_mu={A_mu:.4f}")
    assert A_nu > 1.8 and A_mu > 1.5

    print(f"  {'mu_hat':>7s} | {'bnu_f':>8s} {'bmu_f':>8s} {'p_f':>6s} | {'bnu_u':>8s} {'bmu_u':>8s} {'p_u':>6s} | {'A(mu_hat)':>9s}")
    p_f_list, p_u_list = [], []
    for mh in (0.05, 0.20, 0.50, 1.00, 2.00, 5.00, 20.00):
        # Analytic L_1 estimate for tight bracket: bmu ~ bmu0 + bnu0/mh
        est_f = bmu0_f + bnu0_f / mh
        est_u = bmu0_u + bnu0_u / mh
        bmu_f = brentq(lambda b: well_asym(mh * b, b, -1.0), 0.65 * est_f, 1.25 * est_f, xtol=1e-5)
        bmu_u = brentq(lambda b: well_asym(mh * b, b, +1.0), 0.65 * est_u, 1.25 * est_u, xtol=1e-5)
        bnu_f, bnu_u = mh * bmu_f, mh * bmu_u
        pf = brentq(lambda p: (bnu0_f / bnu_f) ** p + (bmu0_f / bmu_f) ** p - 1.0, 0.2, 10.0)
        pu = brentq(lambda p: (bnu0_u / bnu_u) ** p + (bmu0_u / bmu_u) ** p - 1.0, 0.2, 10.0)
        p_f_list.append(pf)
        p_u_list.append(pu)
        print(f"  {mh:7.2f} | {bnu_f:8.5f} {bmu_f:8.5f} {pf:6.3f} | {bnu_u:8.5f} {bmu_u:8.5f} {pu:6.3f} | {bnu_u / bnu_f:9.4f}")
    assert all(1.05 < p < 1.30 for p in p_f_list) and all(1.05 < p < 1.30 for p in p_u_list)

    # Verify exact closed-form continuous L_p minimum formulas against numerical minimization!
    print("  Closed-form L_p continuous U-curve minimum verification (p=1.16):")
    for label, alpha, delta, a_nu, a_mu in [
        ("Conduction-limited", 21.0 / 20.0, 9.0 / 4.0, 10.0 / 11.0, 4.0 / 11.0),
        ("Sheath-limited",     21.0 / 20.0, 3.0 / 4.0, 10.0 / 11.0, 4.0 / 7.0),
    ]:
        p = 1.16
        rho = (delta * a_mu) / (alpha * a_nu)
        A_s = rho / (1.0 + rho)
        B_s = 1.0 / (1.0 + rho)
        u_s = ((1.0 / A_s) ** (delta / a_nu) * (1.0 / B_s) ** (alpha / a_mu)) ** (1.0 / (p * (alpha + delta)))
        x_s = ((A_s) ** (1.0 / a_nu) * (1.0 / B_s) ** (1.0 / a_mu)) ** (1.0 / (p * (alpha + delta)))
        # Verify numerically: solve u(x) at x_s and check du/dx = 0 via central difference
        def u_of_x(x):
            return brentq(lambda u: (u ** (-a_nu * p)) * (x ** (alpha * a_nu * p))
                          + (u ** (-a_mu * p)) * (x ** (-delta * a_mu * p)) - 1.0, 0.5, 20.0, xtol=1e-14)
        u_num = u_of_x(x_s)
        du_dx = (u_of_x(x_s + 1e-6) - u_of_x(x_s - 1e-6)) / 2e-6
        boost_over_Pnu = u_s / (x_s ** alpha)
        print(f"    {label:20s}: rho={rho:.6f}, P_min/P_cross={u_s:.6f}, n_min/n_cross={x_s:.6f}, "
              f"P_min/P_nu(n_min)={boost_over_Pnu:.4f} | |u-u_num|={abs(u_s - u_num):.2e}, |du/dx|={abs(du_dx):.2e}")
        assert abs(u_s - u_num) < 1e-12 and abs(du_dx) < 1e-9

    # Predict fav -> unfav shift in n_min and P_min under causal A_mu vs De Lucca A_mu=1
    print(f"  Unfav/Fav shift at A_nu={A_nu:.4f}, causal A_mu={A_mu:.4f} (vs De Lucca A_mu=1):")
    print(f"    Conduction: n_min ratio = {A_nu**(-1/3)*A_mu**(5/6):.3f} (causal) vs {A_nu**(-1/3):.3f} (A_mu=1); "
          f"P_min ratio = {A_nu**(3/4)*A_mu**(7/8):.3f} vs {A_nu**(3/4):.3f}")
    print(f"    Sheath:     n_min ratio = {A_nu**(-11/18)*A_mu**(35/36):.3f} (causal) vs {A_nu**(-11/18):.3f} (A_mu=1); "
          f"P_min ratio = {A_nu**(11/24)*A_mu**(49/48):.3f} vs {A_nu**(11/24):.3f}")

    # ==========================================================================
    # PART 6: EXACT RATIONAL SCALINGS, FLUID CLOSURE BOUND & LINEAR INVARIANTS
    # ==========================================================================
    print("\n[PART 6] Exact Rational Derivations, SI Dimensions, Closure Bound & Invariants")
    VARS = ['bnu*', 'bmu*', 'a', 'R', 'B', 'n', 'q', 'M', 'Zeff', 'Z', 'Lam', 'e', 'eps0', 'mu0', 'me', 'mh']
    def vec(**kw):
        return np.array([F(kw.get(v, 0)) for v in VARS], dtype=object)

    # Consistent with De Lucca p. 4 Z^(1/4): c_s = sqrt(Z T_e / m_i), Omega_i = Z e B / m_i => rho_s c_s = T_e / (e B)
    Te_cond = (F(4, 11), vec(q=F(4, 11), e=F(10, 11), B=F(2, 11), me=F(1, 11),
                             Zeff=F(2, 11), Lam=F(2, 11), a=F(-4, 11), n=F(-2, 11), eps0=F(-4, 11)))
    Te_sh = (F(4, 7), vec(q=F(2, 7), e=F(2, 7), B=F(2, 7), M=F(1, 7), mh=F(1, 7),
                          a=F(-4, 7), R=F(-2, 7), n=F(-4, 7), Z=F(-1, 7)))
    v_bnu = vec(mu0=F(1, 2), M=F(1, 2), mh=F(1, 2), eps0=F(2), B=F(-1), q=F(-1),
                R=F(-1), n=F(-1, 2), e=F(-4), me=F(-1, 2), Zeff=F(-1), Lam=F(-1))
    v_bmu = vec(mu0=F(1), n=F(1), M=F(1), mh=F(1), B=F(-2), me=F(-1))

    def solve_P(Te_rule, v_beta, Te_pow, targ):
        pT, vT = Te_rule
        return (vec(**{targ: F(1)}) - (Te_pow * vT + v_beta)) / (Te_pow * pT)

    P_nu = solve_P(Te_cond, v_bnu, F(5, 2), 'bnu*')
    P_mu = solve_P(Te_cond, v_bmu, F(1), 'bmu*')
    P_mu_sh = solve_P(Te_sh, v_bmu, F(1), 'bmu*')

    # Verify De Lucca Eq. (7) and Eq. (8) exactly, and missing q^(-1/2) & bmu*^(7/4) in P_mu'
    assert P_mu_sh[VARS.index('q')] == F(-1, 2)
    assert P_mu_sh[VARS.index('bmu*')] == F(7, 4)
    assert P_mu_sh[VARS.index('Z')] == F(1, 4)

    VARS_IP = ['bnu*', 'bmu*', 'a', 'R', 'B', 'Ip', 'n', 'M', 'Zeff', 'Z', 'Lam', 'e', 'eps0', 'mu0', 'me', 'mh']
    def sub_q(v_q):
        d = {k: x for k, x in zip(VARS, v_q)}
        qv = d.pop('q')
        d['a'] += 2 * qv
        d['B'] += qv
        d['mu0'] -= qv
        d['R'] -= qv
        d['Ip'] = -qv
        return np.array([d.get(k, F(0)) for k in VARS_IP], dtype=object)

    P_nu_ip, P_mu_ip, P_mu_sh_ip = sub_q(P_nu), sub_q(P_mu), sub_q(P_mu_sh)
    idx_n = VARS_IP.index('n')

    def solve_cross(P1, P2):
        dn = P1[idx_n] - P2[idx_n]
        diff = P2 - P1
        diff[idx_n] = F(0)
        nc = diff / dn
        Pc = P1.copy()
        n1 = P1[idx_n]
        Pc[idx_n] = F(0)
        return nc, Pc + n1 * nc

    n_c_cond, P_c_cond = solve_cross(P_nu_ip, P_mu_ip)
    n_c_sh, P_c_sh = solve_cross(P_nu_ip, P_mu_sh_ip)
    P_mu_eq = P_mu_ip.copy()
    P_mu_eq[VARS_IP.index('bnu*')] = P_mu_eq[VARS_IP.index('bmu*')]
    P_mu_eq[VARS_IP.index('bmu*')] = F(0)
    n_DL9, P_DL10 = solve_cross(P_nu_ip, P_mu_eq)

    def fmt_ip(v):
        return ", ".join(f"{k}^{x}" for k, x in zip(VARS_IP, v) if x != 0)

    print("  P_mu' (corrected):       ", fmt_ip(P_mu_sh_ip))
    print("  De Lucca Eq.(9) n_min:   ", fmt_ip(n_DL9))
    print("  Exact Cond n_cross:      ", fmt_ip(n_c_cond))
    print("  Exact Cond P_cross:      ", fmt_ip(P_c_cond))
    print("  Exact Sheath n_cross':   ", fmt_ip(n_c_sh))
    print("  Exact Sheath P_cross':   ", fmt_ip(P_c_sh))

    # Assert exact bnu* sign reversal (De Lucca +1/2 vs Cond -1/3 vs Sheath -11/18)
    assert n_DL9[VARS_IP.index('bnu*')] == F(1, 2)
    assert n_c_cond[VARS_IP.index('bnu*')] == F(-1, 3)
    assert n_c_sh[VARS_IP.index('bnu*')] == F(-11, 18)

    # Exact SI dimensional checks [kg, m, s, A]
    UNITS = {
        'bnu*': [0, 0, 0, 0], 'bmu*': [0, 0, 0, 0], 'M': [0, 0, 0, 0], 'Zeff': [0, 0, 0, 0],
        'Z': [0, 0, 0, 0], 'Lam': [0, 0, 0, 0], 'a': [0, 1, 0, 0], 'R': [0, 1, 0, 0],
        'B': [1, 0, -2, -1], 'Ip': [0, 0, 0, 1], 'n': [0, -3, 0, 0], 'e': [0, 0, 1, 1],
        'eps0': [-1, -3, 4, 2], 'mu0': [1, 1, -2, -2], 'me': [1, 0, 0, 0], 'mh': [1, 0, 0, 0]
    }
    for v_chk, exp_u in [
        (P_nu_ip, [1, 2, -3, 0]), (P_mu_ip, [1, 2, -3, 0]), (P_mu_sh_ip, [1, 2, -3, 0]),
        (n_DL9, [0, -3, 0, 0]), (P_DL10, [1, 2, -3, 0]), (n_c_cond, [0, -3, 0, 0]),
        (P_c_cond, [1, 2, -3, 0]), (n_c_sh, [0, -3, 0, 0]), (P_c_sh, [1, 2, -3, 0]),
    ]:
        got = [sum(v_chk[i] * UNITS[VARS_IP[i]][k] for i in range(len(VARS_IP))) for k in range(4)]
        assert got == [F(x) for x in exp_u]
    print("  All 9 SI dimensional checks: PASS")

    # Cold-ion fluid closure isotope bound: alpha_M = (m - (t + 7*l/2)/5) / (1 + l)
    closures = [
        ("Nonlocal DW",   F(0),     F(2),    F(1),    F(-11, 20)),
        ("Nonlocal RBM",  F(-1, 4), F(1),    F(3, 4), F(-39, 70)),
        ("Isotropic RBM", F(0),     F(1, 2), F(2),    F(-1, 2)),
        ("Gyro-Bohm DW",  F(1, 2),  F(5, 2), F(2),    F(-7, 15)),
    ]
    print("  Cold-ion fluid pure-RDW isotope exponents (conduction-limited SOL):")
    for cname, m, t, l, exp_aM in closures:
        aM = (m - (t + F(7, 2) * l) / F(5)) / (F(1) + l)
        assert aM == exp_aM
        print(f"    {cname:16s}: M^({aM}) = M^({float(aM):+.4f})")

    # Parameter-free universal affine invariants for ANY mixed surface F(beta_nu, beta_mu) = 0
    en_nu, eM_nu, eIp_nu = P_nu_ip[VARS_IP.index('n')], P_nu_ip[VARS_IP.index('M')], P_nu_ip[VARS_IP.index('Ip')]
    en_mc, eM_mc, eIp_mc = P_mu_ip[VARS_IP.index('n')], P_mu_ip[VARS_IP.index('M')], P_mu_ip[VARS_IP.index('Ip')]
    en_ms, eM_ms, eIp_ms = P_mu_sh_ip[VARS_IP.index('n')], P_mu_sh_ip[VARS_IP.index('M')], P_mu_sh_ip[VARS_IP.index('Ip')]

    assert en_nu - F(3, 2) * eM_nu == en_mc - F(3, 2) * eM_mc == F(15, 8)
    assert en_nu - F(36, 29) * eM_nu == en_ms - F(36, 29) * eM_ms == F(201, 116)
    assert en_nu + 3 * eIp_nu == en_mc + 3 * eIp_mc == en_ms + 3 * eIp_ms == F(3, 4)

    obs_cM, err_cM = 1.08 - 1.5 * (-0.975), np.hypot(0.03, 1.5 * 0.032)
    obs_sM, err_sM = 1.08 - (36.0 / 29.0) * (-0.975), np.hypot(0.03, (36.0 / 29.0) * 0.032)
    obs_Ip, err_Ip = 1.22 + 3.0 * 0.233, np.hypot(0.03, 3.0 * 0.019)
    print("  Universal affine exponent invariants (for ANY mixed surface F(beta_nu, beta_mu)=0):")
    print(f"    Conduction (en - 3/2 eM):   exact = 15/8 = {15/8:.4f} vs TC-26(Bt)    = {obs_cM:.3f} +- {err_cM:.3f} ({(obs_cM-15/8)/err_cM:.1f} sigma)")
    print(f"    Sheath     (en - 36/29 eM): exact = 201/116 = {201/116:.4f} vs TC-26(Bt) = {obs_sM:.3f} +- {err_sM:.3f} ({(obs_sM-201/116)/err_sM:.1f} sigma)")
    print(f"    Universal  (en + 3 eIp):    exact = 3/4 = {3/4:.4f} vs TC-26(Bt,Ip) = {obs_Ip:.3f} +- {err_Ip:.3f} ({(obs_Ip-3/4)/err_Ip:.1f} sigma)")

    # ==========================================================================
    # PART 7: DELABIE ET AL. (2026) TABLE 1 BENCHMARK & ITER/SPARC PROJECTIONS
    # ==========================================================================
    print("\n[PART 7] Delabie et al. (2026) Nucl. Fusion 66, 036016 Table 1 Benchmark & ITER/SPARC")
    e_c = 1.602176634e-19
    eps0 = 8.8541878128e-12
    mu0 = 4.0 * np.pi * 1e-7
    me = 9.1093837015e-31
    mh_p = 1.67262192369e-27
    Zeff, Lam = 1.5, 15.0

    # All 15 resolved rows transcribed verbatim from Delabie et al. (2026) Table 1 (p. 4)
    # Columns: (label, R[m], a[m], B_lo[T], B_hi[T], Ip_lo[MA], Ip_hi[MA], M, is_VT, n_exp[1e19], P_exp[MW])
    resolved_rows = [
        ("AUG H",        1.65, 0.50, 2.30, 2.50, 0.80, 1.12, 1.0, False,  4.50, 2.50),
        ("AUG D 0.6",    1.65, 0.50, 2.35, 2.35, 0.60, 0.60, 2.0, False,  2.50, 0.80),
        ("AUG D 0.8",    1.65, 0.50, 1.70, 2.35, 0.80, 0.80, 2.0, False,  3.00, 1.00),
        ("AUG D 1.0",    1.65, 0.50, 2.35, 2.35, 1.00, 1.00, 2.0, False,  3.50, 1.30),
        ("C-Mod D",      0.68, 0.22, 5.30, 7.70, 0.65, 1.40, 2.0, False, 14.00, 1.50),
        ("JET H 1.8HT",  2.96, 0.95, 1.80, 1.80, 1.70, 1.70, 1.0, False,  3.10, 5.00),
        ("JET D 1.8HT",  2.96, 0.95, 1.80, 1.80, 1.70, 1.70, 2.0, False,  2.20, 1.50),
        ("JET D 2.4V5L", 2.96, 0.95, 2.40, 2.40, 2.00, 2.00, 2.0, False,  2.70, 1.75),
        ("JET D 2.4HT",  2.96, 0.95, 2.40, 2.40, 2.00, 2.00, 2.0, False,  2.85, 3.00),
        ("JET T 2.4HT",  2.96, 0.95, 2.40, 2.40, 2.00, 2.00, 3.0, False,  2.20, 1.25),
        ("JET D 2.4VT",  2.96, 0.95, 2.40, 2.40, 2.00, 2.00, 2.0, True,   2.00, 3.00),
        ("JET D 3.0HT",  2.96, 0.95, 3.00, 3.00, 2.50, 2.75, 2.0, False,  3.20, 4.50),
        ("JET DT 3.0HT", 2.96, 0.95, 3.00, 3.00, 2.50, 2.75, 2.5, False,  3.10, 3.00),
        ("JET T 3.0HT",  2.96, 0.95, 3.00, 3.00, 2.50, 2.75, 3.0, False,  2.70, 2.00),
        ("JET D 3.0VT",  2.96, 0.95, 3.00, 3.00, 2.50, 2.50, 2.0, True,   2.30, 5.00),
    ]
    upper_bound_rows = [
        ("JET D 1.3COR",  2.96, 0.95, 1.30, 1.30, 1.25, 1.35, 2.0,  True,  1.70, 2.00),
        ("JET DT/T 1.8HT",2.96, 0.95, 1.80, 1.80, 1.70, 1.70, 2.75, False, 2.00, 1.00),
        ("JET H 1.8COR",  2.96, 0.95, 1.80, 1.80, 1.70, 1.70, 1.0,  True,  1.70, 6.50),
        ("JET D 1.8COR",  2.96, 0.95, 1.80, 1.80, 1.70, 1.70, 2.0,  True,  2.00, 3.00),
        ("JET D 2.4/1.5HT",2.96,0.95, 2.40, 2.40, 1.50, 1.50, 2.0,  False, 2.20, 1.50),
    ]

    def eval_vec(v, R, a, B, Ip_MA, M, D_val):
        vals = {
            'bnu*': D_val ** (10.0 / 11.0), 'bmu*': 1.0, 'a': a, 'R': R, 'B': B,
            'Ip': Ip_MA * 1e6, 'n': 1.0, 'M': M, 'Zeff': Zeff, 'Z': 1.0, 'Lam': Lam,
            'e': e_c, 'eps0': eps0, 'mu0': mu0, 'me': me, 'mh': mh_p
        }
        prod = 1.0
        for name, exp_f in zip(VARS_IP, v):
            if exp_f != 0:
                prod *= vals[name] ** float(exp_f)
        return prod

    def eval_dataset(rows, D_VT=1.93, bound='mid'):
        out = {k: [] for k in ('nDL', 'PDL', 'nWrong', 'PWrong', 'nC', 'PC', 'nS', 'PS', 'nRy')}
        for r in rows:
            _, R, a, Blo, Bhi, Ilo, Ihi, M, is_VT, _, _ = r
            B = 0.5 * (Blo + Bhi) if bound == 'mid' else (Blo if bound == 'lo' else Bhi)
            Ip = 0.5 * (Ilo + Ihi) if bound == 'mid' else (Ilo if bound == 'lo' else Ihi)
            D = D_VT if is_VT else 1.0
            out['nDL'].append(eval_vec(n_DL9, R, a, B, Ip, M, 1.0) / 1e19)
            out['PDL'].append(eval_vec(P_DL10, R, a, B, Ip, M, 1.0) / 1e6)
            out['nWrong'].append(eval_vec(n_DL9, R, a, B, Ip, M, D) / 1e19)
            out['PWrong'].append(eval_vec(P_DL10, R, a, B, Ip, M, D) / 1e6)
            out['nC'].append(eval_vec(n_c_cond, R, a, B, Ip, M, D) / 1e19)
            out['PC'].append(eval_vec(P_c_cond, R, a, B, Ip, M, D) / 1e6)
            out['nS'].append(eval_vec(n_c_sh, R, a, B, Ip, M, D) / 1e19)
            out['PS'].append(eval_vec(P_c_sh, R, a, B, Ip, M, D) / 1e6)
            out['nRy'].append(0.7 * (Ip ** 0.34) * (B ** 0.62) * (a ** (-0.95)) * ((R / a) ** 0.4))
        return {k: np.array(v) for k, v in out.items()}

    def metrics(yt, yp):
        rel = np.sqrt(np.mean(((yt - yp) / yt) ** 2))
        lrm = np.sqrt(np.mean((np.log(yt) - np.log(yp)) ** 2))
        r2 = 1.0 - np.sum((np.log(yt) - np.log(yp)) ** 2) / np.sum((np.log(yt) - np.mean(np.log(yt))) ** 2)
        return rel, lrm, r2

    def opt_c(yt, yp):
        return float(np.exp(np.mean(np.log(yt / yp))))

    n_exp = np.array([r[9] for r in resolved_rows])
    P_exp = np.array([r[10] for r in resolved_rows])

    saved_cal = {}
    for D_VT in (1.93, 1.73):
        d = eval_dataset(resolved_rows, D_VT=D_VT, bound='mid')
        c_nDL, c_PDL = opt_c(n_exp, d['nDL']), opt_c(P_exp, d['PDL'])
        c_nW, c_PW = opt_c(n_exp, d['nWrong']), opt_c(P_exp, d['PWrong'])
        c_nC, c_PC = opt_c(n_exp, d['nC']), opt_c(P_exp, d['PC'])
        c_nS, c_PS = opt_c(n_exp, d['nS']), opt_c(P_exp, d['PS'])
        if D_VT == 1.93:
            saved_cal = {'c_nC': c_nC, 'c_PC': c_PC, 'c_nS': c_nS, 'c_PS': c_PS}
        print(f"\n  --- D_VT = {D_VT:.2f} (15 resolved rows, range midpoints) ---")
        rows_cmp = [
            ("Ryter (2014) Eq.(3) [published]",        d['nRy'],            None),
            ("De Lucca Eqs.(9)-(10) [pub K_n, K_P]",   1.21 * d['nDL'],     0.0213 * d['PDL']),
            ("De Lucca Eqs.(9)-(10) [1-param refit]",  c_nDL * d['nDL'],    c_PDL * d['PDL']),
            ("De Lucca mu_hat=1 w/ D^(+5/11) [1-c]",   c_nW * d['nWrong'],  c_PW * d['PWrong']),
            ("Consistent Cond P_nu=P_mu [1-param]",    c_nC * d['nC'],      c_PC * d['PC']),
            ("Consistent Sheath P_nu=P_mu' [1-param]", c_nS * d['nS'],      c_PS * d['PS']),
        ]
        res_m = {}
        for name, npred, Ppred in rows_cmp:
            rn, ln, r2n = metrics(n_exp, npred)
            if Ppred is not None:
                rP, lP, r2P = metrics(P_exp, Ppred)
                res_m[name] = (ln, r2n, lP, r2P)
                print(f"    {name:40s} | n: logRMSE={ln:.4f} rel={rn:.4f} R2={r2n:.4f} | P: logRMSE={lP:.4f} rel={rP:.4f} R2={r2P:.4f}")
            else:
                res_m[name] = (ln, r2n, None, None)
                print(f"    {name:40s} | n: logRMSE={ln:.4f} rel={rn:.4f} R2={r2n:.4f}")
        assert res_m["Consistent Sheath P_nu=P_mu' [1-param]"][0] < 0.115
        assert res_m["Consistent Sheath P_nu=P_mu' [1-param]"][1] > 0.935
        assert res_m["Consistent Sheath P_nu=P_mu' [1-param]"][2] < res_m["De Lucca Eqs.(9)-(10) [pub K_n, K_P]"][2]
        assert res_m["De Lucca mu_hat=1 w/ D^(+5/11) [1-c]"][0] > 0.22

    # Range endpoint sensitivity check (D_VT = 1.93)
    print("\n  --- Range-endpoint sensitivity (D_VT=1.93) ---")
    for bnd in ('lo', 'mid', 'hi'):
        db = eval_dataset(resolved_rows, D_VT=1.93, bound=bnd)
        _, lDL, r2DL = metrics(n_exp, opt_c(n_exp, db['nDL']) * db['nDL'])
        _, lC, r2C = metrics(n_exp, opt_c(n_exp, db['nC']) * db['nC'])
        _, lS, r2S = metrics(n_exp, opt_c(n_exp, db['nS']) * db['nS'])
        print(f"    bound={bnd:3s}: n_min logRMSE -> DeLucca={lDL:.4f} (R2={r2DL:.4f}), Cond={lC:.4f} (R2={r2C:.4f}), Sheath={lS:.4f} (R2={r2S:.4f})")
        assert lC < lDL and lS < lDL

    # JET HT -> VT paired comparison (exact parameter-free ratios!)
    print("\n  --- JET HT -> VT paired shift (zero fit parameters) ---")
    print(f"    Observed n_min(VT)/n_min(HT): 2.4T = {2.00 / 2.85:.4f}, 3.0T = {2.30 / 3.20:.4f}")
    print(f"    Predicted Sheath D^(-5/9):    D=1.93 -> {1.93**(-5/9):.4f}, D=1.73 -> {1.73**(-5/9):.4f}")
    print(f"    Predicted Cond   D^(-10/33):  D=1.93 -> {1.93**(-10/33):.4f}, D=1.73 -> {1.73**(-10/33):.4f}")
    print(f"    Wrong De Lucca   D^(+5/11):   D=1.93 -> {1.93**(5/11):.4f}, D=1.73 -> {1.73**(5/11):.4f}")
    print(f"    Observed P_min(VT)/P_min(HT): 2.4T = {3.00 / 3.00:.4f}, 3.0T = {5.00 / 4.50:.4f}")
    print(f"    Predicted Sheath D^(+5/12):   D=1.93 -> {1.93**(5/12):.4f}, D=1.73 -> {1.73**(5/12):.4f}")

    # Censored upper-bound rows check
    print("\n  --- Censored Upper-Bound Rows (5 excluded rows of Delabie Table 1, D_VT=1.93) ---")
    dub = eval_dataset(upper_bound_rows, D_VT=1.93, bound='mid')
    for i, r in enumerate(upper_bound_rows):
        print(f"    {r[0]:16s}: obs n<{r[9]:<4.1f} | DL={1.21*dub['nDL'][i]:4.2f}, Cond={saved_cal['c_nC']*dub['nC'][i]:4.2f}, "
              f"Sheath={saved_cal['c_nS']*dub['nS'][i]:4.2f} | obs P<{r[10]:<4.1f} | DL={0.0213*dub['PDL'][i]:4.2f}, "
              f"Cond={saved_cal['c_PC']*dub['PC'][i]:4.2f}, Sheath={saved_cal['c_PS']*dub['PS'][i]:4.2f}")

    # ITER & SPARC consistent projections
    print("\n  --- Consistent ITER & SPARC H-Mode Access Projections (D=1.00 HT vs D=1.93 VT) ---")
    future = [
        ("ITER  DT (D=1.00, HT/AUG-like)", 6.20, 2.00,  5.30,  5.30, 15.0, 15.0, 2.5, False, 0, 0),
        ("ITER  DT (D=1.93, JET-VT-like)", 6.20, 2.00,  5.30,  5.30, 15.0, 15.0, 2.5, True,  0, 0),
        ("ITER  D  (D=1.00, HT/AUG-like)", 6.20, 2.00,  5.30,  5.30, 15.0, 15.0, 2.0, False, 0, 0),
        ("SPARC DT (D=1.00, HT/AUG-like)", 1.85, 0.57, 12.20, 12.20,  8.7,  8.7, 2.5, False, 0, 0),
        ("SPARC DT (D=1.93, JET-VT-like)", 1.85, 0.57, 12.20, 12.20,  8.7,  8.7, 2.5, True,  0, 0),
    ]
    dfut = eval_dataset(future, D_VT=1.93, bound='mid')
    print(f"    {'Scenario':32s} | {'n_DL':>5s} {'n_Cond':>6s} {'n_Sh':>5s} {'n_Ry':>5s} | {'P_DL':>5s} {'P_Cond':>6s} {'P_Sh':>5s}")
    for i, r in enumerate(future):
        print(f"    {r[0]:32s} | {1.21*dfut['nDL'][i]:5.2f} {saved_cal['c_nC']*dfut['nC'][i]:6.2f} "
              f"{saved_cal['c_nS']*dfut['nS'][i]:5.2f} {dfut['nRy'][i]:5.2f} | "
              f"{0.0213*dfut['PDL'][i]:5.1f} {saved_cal['c_PC']*dfut['PC'][i]:6.1f} {saved_cal['c_PS']*dfut['PS'][i]:5.1f}")
    # Assert reproduction of De Lucca et al. (2026) published ITER & SPARC numbers within rounding
    assert abs(1.21 * dfut['nDL'][0] - 5.8) < 0.1 and abs(0.0213 * dfut['PDL'][0] - 43.0) < 0.5
    assert abs(1.21 * dfut['nDL'][3] - 25.8) < 0.3 and abs(0.0213 * dfut['PDL'][3] - 25.7) < 0.5

    elapsed = time.time() - t_start_all
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
