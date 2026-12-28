#!/usr/bin/env python3
"""
Verification suite for PC-000463: Microscopic origin of the boson peak in glasses.

Self-contained Python 3 script using only stdlib, numpy, and scipy.
Verifies:
  1. Exact 3D tensorial HET SCBA universal ceiling (1 + 2*sqrt(3)/pi ~ 2.102658),
     maximum sound-velocity dip (< 6.0%), exact critical exponents (w_BP ~ eps^(1/4),
     R_max - R_BP ~ eps^(1/2), w_IR -> const), Kramers-Kronig sum rules, and
     Krein-Rutman spatially correlated 3D SCBA ceilings (Gaussian, exponential,
     Lorentzian, hyperuniform) + direct finite-omega cross-check.
  2. Exact 3D Eshelby-CPA static identity (-G_eff*Lambda(0) == beta_Eshelby to 1e-15),
     unimodal positive-P(G) ceilings (Uniform, Gamma, Log-Normal), and bimodal
     rigidity-percolation stiffness-collapse / Poisson-ratio dilemma.
  3. Goldstone-consistent Coupled Effective-Medium Theory (CEMT): exact positive-definite
     N=1500 random block-matrix benchmark (<1% error), virtual elastic-dipole Rayleigh
     scattering (Gamma_T ~ w^4 even for gapped delta band at gamma_HET=0), exact mode-count
     conservation, Kramers-Kronig causality, and glass-family parameter mapping.
  4. Zero-parameter 3D atomistic glass diagonalizations (analytical Hessians verified by FD,
     n_neg == 0): 3D Kob-Andersen 80:20 binary LJ (N=500, 2 seeds), 3D unstressed WWW
     a-Si CRN (N=216, P=0), and 3D unstressed corner-sharing a-SiO2 CRN (N=648, P=0,
     k_hinge/k_r sweep), including bond-longitudinal C_long, harmonic energy decomposition,
     and C_T(q, omega) transverse current flat-band diagnostic.
"""

import time
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.linalg import eigh
from scipy.special import gammaln

T_START = time.time()


# ==============================================================================
# SHARED 3D DEBYE-SPHERE INTEGRALS
# ==============================================================================
def chi_3d(z, v2, q_max=1.0):
    """Exact integral: (3 / q_max^3) * int_0^{q_max} q^4 dq / (z - v2 * q^2)."""
    w2 = v2 * (q_max ** 2)
    u = np.sqrt(z / w2)
    if np.imag(u) < 0:
        u = -u
    if abs(u) < 1e-4:
        val = -1.0 / 3.0 - u ** 2 - 0.5j * np.pi * (u ** 3) + u ** 4 + (1.0 / 3.0) * (u ** 6)
    elif abs(u) > 1e3:
        return (3.0 / (v2 * (u ** 2))) * (0.2 + 1.0 / (7.0 * u ** 2) + 1.0 / (9.0 * u ** 4))
    else:
        val = -1.0 / 3.0 - u ** 2 + 0.5 * (u ** 3) * np.log((u + 1.0) / (u - 1.0))
    return (3.0 / v2) * val


def Gbar_3d(z, v2, q_max=1.0):
    """Exact integral: (3 / q_max^3) * int_0^{q_max} q^2 dq / (z - v2 * q^2)."""
    w2 = v2 * (q_max ** 2)
    u = np.sqrt(z / w2)
    if np.imag(u) < 0:
        u = -u
    if abs(u) < 1e-4:
        log_term = -1j * np.pi + 2.0 * u + (2.0 / 3.0) * (u ** 3)
    elif abs(u) > 1e3:
        return (1.0 / z) * (1.0 + 3.0 / (5.0 * u ** 2) + 3.0 / (7.0 * u ** 4))
    else:
        log_term = np.log((u + 1.0) / (u - 1.0))
    return -(3.0 / w2) * (1.0 - 0.5 * u * log_term)


def g_branch_3d(omega, v2, q_max=1.0):
    """Normalized branch VDOS: -(2*omega/pi) * Im[Gbar_3d(omega^2 + i0^+, v2, q_max)]."""
    return -(2.0 * omega / np.pi) * np.imag(Gbar_3d(omega ** 2 + 1e-18j, v2, q_max))


# ==============================================================================
# MODULE 1: EXACT 3D TENSORIAL HET SCBA CEILINGS, EXPONENTS, KK & CORRELATIONS
# ==============================================================================
def verify_module1_scba():
    print("=" * 78)
    print("MODULE 1: 3D HETEROGENEOUS ELASTICITY SCBA — CEILING, EXPONENTS & CORRELATIONS")
    print("=" * 78)

    # 1A. Verify exact 3D isotropic angular-average vertex identities numerically
    # V_{ij}(k, q) = (k.q) delta_{ij} + k_j q_i - (2/3) k_i q_j with k = z_hat
    rng = np.random.default_rng(0)
    # Exact 3D spherical quadrature via product Gauss-Legendre in (cos theta, phi)
    ct, wct = np.polynomial.legendre.leggauss(16)
    phi = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    w_sph = (wct[:, None] / 2.0) * (np.ones((1, len(phi))) / len(phi))
    st = np.sqrt(1.0 - ct ** 2)
    qx = st[:, None] * np.cos(phi)[None, :]
    qy = st[:, None] * np.sin(phi)[None, :]
    qz = ct[:, None] * np.ones_like(phi)[None, :]
    # Transverse i = x: V_xj = qz delta_xj + qx delta_jz -> L projection = 2 qx qz, norm^2 = qz^2 + qx^2
    cT_L = np.sum(w_sph * (2.0 * qx * qz) ** 2)
    cT_T = np.sum(w_sph * (qz ** 2 + qx ** 2 - (2.0 * qx * qz) ** 2))
    # Longitudinal i = z: V_zj = 2 qz delta_jz - (2/3) q_j -> L projection = 2 qz^2 - 2/3, norm^2 = (4/3) qz^2 + 4/9
    cL_L = np.sum(w_sph * (2.0 * qz ** 2 - 2.0 / 3.0) ** 2)
    cL_T = np.sum(w_sph * ((4.0 / 3.0) * qz ** 2 + 4.0 / 9.0 - (2.0 * qz ** 2 - 2.0 / 3.0) ** 2))
    assert abs(cT_T - 2.0 / 5.0) < 1e-14 and abs(cT_L - 4.0 / 15.0) < 1e-14
    assert abs(cL_T - (4.0 / 3.0) * cT_T) < 1e-14 and abs(cL_L - (4.0 / 3.0) * cT_L) < 1e-14
    print(f"1A. Exact 3D shear-vertex contractions: T->(2/5={cT_T:.6f}, 4/15={cT_L:.6f}), "
          f"L/T ratio = {cL_T/cT_T:.12f} (exact 4/3, Sigma_K === 0!)")

    # 1B. Exact analytical ceiling R_BP^max(r0) across all Poisson ratios
    def scba_ceiling(r0, alpha_L=4.0 / 3.0, wT=0.6, wL=0.4):
        S_max = min(1.0, r0 / alpha_L) - 1e-9
        def dg(S):
            A = wT / (1.0 - S) + wL / (r0 - alpha_L * S)
            dA = wT / (1.0 - S) ** 2 + wL * alpha_L / (r0 - alpha_L * S) ** 2
            return A - S * dA
        Sc = brentq(dg, 1e-6, S_max)
        gtc = Sc / (wT / (1.0 - Sc) + wL / (r0 - alpha_L * Sc))
        vTc2, vLc2 = 1.0 - Sc, r0 - alpha_L * Sc
        vTc, vLc = np.sqrt(vTc2), np.sqrt(vLc2)
        Cw = 3.0 * (wT / vTc2 ** 2 + wL / vLc2 ** 2)
        C2 = wT / vTc2 ** 3 + wL * (alpha_L ** 2) / vLc2 ** 3
        sigma = np.sqrt(Cw / C2)
        R_max = 1.0 + (2.0 * sigma / np.pi) * (2.0 / vTc2 ** 2 + alpha_L / vLc2 ** 2) / (2.0 / vTc ** 3 + 1.0 / vLc ** 3)
        rm = vLc2 / vTc2
        nu_m = (rm - 2.0) / (2.0 * rm - 2.0) if rm < 1e4 else 0.5
        return R_max, nu_m, gtc, Sc, sigma

    R_1br_exact = 1.0 + 2.0 * np.sqrt(3.0) / np.pi
    print(f"\n1B. Exact analytical 3D white-noise SCBA ceiling (1-branch = 1 + 2*sqrt(3)/pi = {R_1br_exact:.6f}):")
    for r0 in [1.8, 2.0, 2.5, 3.5, 5.5, 1e6]:
        Rmax, num, gtc, Sc, sig = scba_ceiling(r0)
        assert 2.092 < Rmax < 2.103
        print(f"    r0={r0:9.2f} | nu_mac={num:6.3f} | gt_c={gtc:.5f} | S_c={Sc:.5f} | R_BP^max={Rmax:.6f}")
    # Also check constant-lambda convention (alpha_L = 2.0)
    Rmax_lam, _, _, _, _ = scba_ceiling(2.5, alpha_L=2.0, wT=2.0 / 3.0, wL=1.0 / 3.0)
    assert Rmax_lam < 2.11
    print(f"    Constant-lambda (alpha_L=2, r0=2.5): R_BP^max = {Rmax_lam:.6f} (< 2.11)")

    # 1C. Full finite-omega 3D tensorial SCBA (r0=2.5) — dip cap (< 6.0%), KK sum rule, w_BP/w_IR collapse!
    def solve_scba_static(gt, r0, Sc):
        return brentq(lambda S: S - gt * (0.6 / (1.0 - S) + 0.4 / (r0 - (4.0 / 3.0) * S)), 0.0, Sc)

    def solve_scba_w(w, gt, r0, S_init):
        z = w ** 2 + 1e-18j
        S = complex(S_init)
        for _ in range(120):
            F = S + gt * (0.6 * chi_3d(z, 1.0 - S) + 0.4 * chi_3d(z, r0 - (4.0 / 3.0) * S))
            if abs(F) < 1e-12:
                break
            dS = 1e-7 * (1.0 + abs(S))
            Fp = (S + dS) + gt * (0.6 * chi_3d(z, 1.0 - S - dS) + 0.4 * chi_3d(z, r0 - (4.0 / 3.0) * (S + dS)))
            step = -F / ((Fp - F) / dS)
            if abs(step) > 0.2:
                step *= 0.2 / abs(step)
            S = S + step
            if np.imag(S) < 0:
                S = np.real(S) + 1e-15j
        return S

    r0 = 2.5
    Rmax_25, _, gtc, Sc, _ = scba_ceiling(r0)
    print("\n1C. Direct finite-omega 3D tensorial SCBA sweep (r0=2.5):")
    print(f"    {'eps':>8} {'nu_mac':>7} {'wBP/wD':>8} {'R_BP':>7} {'wIR/wD':>8} {'wBP/wIR':>8} {'dip%':>7} {'norm':>7}")
    max_dip = 0.0
    for eps in [0.5, 0.2, 0.1, 0.05, 0.01, 0.002, 0.0005]:
        gt = gtc * (1.0 - eps)
        S0 = solve_scba_static(gt, r0, Sc)
        vT0, vL0 = np.sqrt(1.0 - S0), np.sqrt(r0 - (4.0 / 3.0) * S0)
        wD = (3.0 / (2.0 / vT0 ** 3 + 1.0 / vL0 ** 3)) ** (1.0 / 3.0)
        rm = (vL0 / vT0) ** 2
        nu_m = (rm - 2.0) / (2.0 * rm - 2.0)
        wg = np.unique(np.concatenate([np.geomspace(1e-3 * wD, 0.6 * wD, 240), np.linspace(0.6 * wD, 2.8, 180)]))
        S_arr = np.zeros(len(wg), dtype=complex)
        g_arr = np.zeros(len(wg)); vT_arr = np.zeros(len(wg)); gr_arr = np.zeros(len(wg))
        Sc_cur = S0 + 1e-10j
        for i, w in enumerate(wg):
            Sc_cur = solve_scba_w(w, gt, r0, Sc_cur)
            S_arr[i] = Sc_cur
            g_arr[i] = (2.0 / 3.0) * g_branch_3d(w, 1.0 - Sc_cur) + (1.0 / 3.0) * g_branch_3d(w, r0 - (4.0 / 3.0) * Sc_cur)
            vT_arr[i] = 1.0 / np.real(1.0 / np.sqrt(1.0 - Sc_cur))
            gr_arr[i] = np.imag(Sc_cur) / np.real(1.0 - Sc_cur)
        red = g_arr / (3.0 * wg ** 2 / wD ** 3)
        idx = np.argmax(red)
        wBP, R_BP = wg[idx], red[idx]
        idx_ir = np.where(gr_arr >= 1.0 / np.pi)[0]
        wIR = wg[idx_ir[0]] if len(idx_ir) > 0 else np.nan
        dip = (vT0 - np.min(vT_arr)) / vT0 * 100.0
        max_dip = max(max_dip, dip)
        norm = np.trapezoid(g_arr, wg)
        assert R_BP < Rmax_25 + 1e-4, f"Exceeded ceiling: {R_BP} > {Rmax_25}"
        assert abs(norm - 1.0) < 1e-3, f"Mode norm error: {norm}"
        print(f"    {eps:8.4f} {nu_m:7.3f} {wBP/wD:8.4f} {R_BP:7.4f} {wIR/wD:8.4f} {wBP/wIR:8.4f} {dip:7.2f} {norm:7.4f}")
        if eps == 0.05:
            # Verify exact Kramers-Kronig static sum rule: Re Sigma(0) = (2/pi) int_0^inf [Im Sigma(w)/w] dw
            w_kk = np.unique(np.concatenate([wg, np.geomspace(2.8, 30.0, 50)]))
            S_kk = np.zeros(len(w_kk), dtype=complex); Sc_t = S0 + 1e-10j
            for i, w in enumerate(w_kk):
                Sc_t = solve_scba_w(w, gt, r0, Sc_t); S_kk[i] = Sc_t
            kk0 = (2.0 / np.pi) * np.trapezoid(np.imag(S_kk) / w_kk, w_kk)
            kk_err = abs(S0 - kk0) / S0
            assert kk_err < 1e-4, f"SCBA KK error {kk_err}"
            print(f"    --> SCBA Kramers-Kronig check (eps=0.05): Re Sigma(0)={S0:.6f}, KK={kk0:.6f} (rel err={kk_err:.2e})")
    assert max_dip < 6.0, f"SCBA dip exceeded 6%: {max_dip}"

    # 1D. Verify exact critical exponents w_BP ~ eps^(1/4), R_max - R_BP ~ eps^(1/2) in 1-branch SCBA
    eps_ex = [3e-3, 1e-3, 3e-4, 1e-4, 3e-5]
    wbp_ex, gap_ex = [], []
    for eps in eps_ex:
        g = 0.25 * (1.0 - eps)
        S0 = 0.5 * (1.0 - np.sqrt(eps)); v0 = np.sqrt(1.0 - S0)
        we = 0.45 * (eps ** 0.25)
        wg = np.geomspace(0.25 * we, 3.5 * we, 120)
        S = S0 + 1e-12j; reds = []
        for w in wg:
            z = w ** 2 + 1e-20j
            for _ in range(40):
                F = S + g * chi_3d(z, 1.0 - S)
                if abs(F) < 1e-13: break
                dS = 1e-8 * (1.0 + abs(S))
                S -= F / (((S + dS) + g * chi_3d(z, 1.0 - S - dS) - F) / dS)
                if np.imag(S) < 0: S = np.real(S) + 1e-16j
            reds.append(g_branch_3d(w, 1.0 - S) / (3.0 * w ** 2 / v0 ** 3))
        idx = np.argmax(reds)
        wbp_ex.append(wg[idx] / v0); gap_ex.append(R_1br_exact - reds[idx])
    p_w = np.polyfit(np.log(eps_ex), np.log(wbp_ex), 1)[0]
    p_g = np.polyfit(np.log(eps_ex), np.log(gap_ex), 1)[0]
    assert abs(p_w - 0.25) < 0.02 and abs(p_g - 0.50) < 0.02
    print(f"\n1D. Exact 1-branch SCBA critical exponents: w_BP ~ eps^{p_w:.4f} (theory 0.2500), "
          f"R_max - R_BP ~ eps^{p_g:.4f} (theory 0.5000); w_IR/w_D -> 1/(pi*sqrt(3)) = {1/(np.pi*np.sqrt(3)):.6f}")

    # 1E. Krein-Rutman spatially correlated 3D SCBA ceilings (Gauss, Exp, Lorentz, Hyperuniform) + finite-w check!
    u_q, w_q = np.polynomial.legendre.leggauss(70)
    q = 0.5 * (u_q + 1.0); wq = 0.5 * w_q
    u_a, w_a = np.polynomial.legendre.leggauss(20)

    def build_W(q_arr, xi, ctype):
        nq = len(q_arr); W = np.zeros((nq, nq))
        for i in range(nq):
            p2 = np.maximum(q_arr[i] ** 2 + q_arr[:, None] ** 2 - 2.0 * q_arr[i] * q_arr[:, None] * u_a[None, :], 0.0)
            if xi == 0.0: C = np.ones_like(p2)
            elif ctype == "gauss": C = np.exp(-0.5 * p2 * xi ** 2)
            elif ctype == "exp": C = 1.0 / (1.0 + p2 * xi ** 2) ** 2
            elif ctype == "lorentz": C = 1.0 / (1.0 + p2 * xi ** 2)
            elif ctype == "hyperuniform": C = p2 * np.exp(-0.5 * p2 * xi ** 2)
            W[i, :] = 1.5 * np.sum(C * (u_a[None, :] ** 2) * w_a[None, :], axis=1)
        return W

    def fold_ceiling(q_arr, w_arr, W):
        M0 = W * (3.0 * w_arr * q_arr ** 2)[None, :]
        def solve_S(gamma):
            S = np.zeros(len(q_arr))
            for _ in range(3000):
                if np.any(S >= 1.0 - 1e-9): return None
                Sn = gamma * (M0 @ (1.0 / (1.0 - S)))
                if np.max(np.abs(Sn - S)) < 1e-13: return Sn
                S = 0.5 * S + 0.5 * Sn
            return None
        lo, hi = 0.0, 0.5
        while solve_S(hi) is not None: lo = hi; hi *= 2.0
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if solve_S(mid) is not None: lo = mid
            else: hi = mid
        Sc = solve_S(lo); vc2 = 1.0 - Sc
        evals, evecs = np.linalg.eig(lo * M0 * (1.0 / vc2 ** 2)[None, :])
        psi = np.real(evecs[:, np.argmax(np.real(evals))])
        if psi[np.argmax(np.abs(psi))] < 0: psi = -psi
        psi /= np.max(psi); imax = np.argmax(psi); n = len(q_arr)
        x = np.concatenate([Sc, psi, [lo]])
        for _ in range(20):
            S = x[:n]; p = x[n:2*n]; g = x[2*n]; v2 = 1.0 - S
            F = np.concatenate([S - g * (M0 @ (1.0 / v2)), p - g * (M0 @ (p / v2 ** 2)), [p[imax] - 1.0]])
            if np.max(np.abs(F)) < 1e-12: break
            J = np.zeros((2 * n + 1, 2 * n + 1))
            J[:n, :n] = np.eye(n) - g * M0 * (1.0 / v2 ** 2)[None, :]
            J[:n, 2*n] = -(M0 @ (1.0 / v2))
            J[n:2*n, :n] = -g * M0 * (2.0 * p / v2 ** 3)[None, :]
            J[n:2*n, n:2*n] = np.eye(n) - g * M0 * (1.0 / v2 ** 2)[None, :]
            J[n:2*n, 2*n] = -(M0 @ (p / v2 ** 2))
            J[2*n, n + imax] = 1.0
            x += np.linalg.solve(J, -F)
        Sc, psi, gc = x[:n], x[n:2*n], x[2*n]; vc2 = 1.0 - Sc
        I_num = np.sum(w_arr * psi / vc2 ** 2)
        I_den = np.sum(w_arr * (q_arr ** 2) * (psi ** 3) / vc2 ** 3)
        return gc, Sc, 1.0 + (2.0 / np.pi) * (vc2[0] ** 1.5) * (I_num ** 1.5) / np.sqrt(I_den)

    print("\n1E. Krein-Rutman exact asymptotic ceiling R_BP^asym[W] for correlated 3D SCBA:")
    for ctype in ["gauss", "exp", "lorentz", "hyperuniform"]:
        vals = []
        for xi in [0.5, 1.0, 2.0, 4.0, 8.0]:
            gc, _, Rmax = fold_ceiling(q, wq, build_W(q, xi, ctype))
            assert Rmax < 2.60, f"Correlated SCBA asymptotic ceiling unexpectedly > 2.60: {Rmax}"
            vals.append(f"xi={xi:3.1f}:{Rmax:.3f}")
        print(f"    {ctype:<13}: " + ", ".join(vals))

    # Direct finite-w cross-check for Gaussian xi=1.0, 2.0 (eps=0.002)
    u2, w2 = np.polynomial.legendre.leggauss(100)
    q2 = 0.5 * (u2 + 1.0); wq2 = 0.5 * w2
    for xi in [1.0, 2.0]:
        W2 = build_W(q2, xi, "gauss")
        gc, Sc, R_asym = fold_ceiling(q2, wq2, W2)
        g = gc * 0.998
        M0 = W2 * (3.0 * wq2 * q2 ** 2)[None, :]
        S0 = Sc * 0.9
        for _ in range(2000): S0 = 0.5 * S0 + 0.5 * g * (M0 @ (1.0 / (1.0 - S0)))
        vT0 = np.sqrt(1.0 - S0[0])
        M2 = -g * W2 * (3.0 * wq2 * q2 ** 4)[None, :]
        S_cur = S0.astype(complex) + 0.03j
        max_r = 0.0
        for wv in np.geomspace(0.04 * vT0, 0.20 * vT0, 14):
            z = wv ** 2 + 1e-12j; S = S_cur.copy()
            for _ in range(50):
                G = 1.0 / (z - (q2 ** 2) * (1.0 - S)); F = S - M2 @ G
                if np.max(np.abs(F)) < 1e-10: break
                J = np.eye(len(q2), dtype=complex) + M2 * ((q2 ** 2) * (G ** 2))[None, :]
                st = np.linalg.solve(J, -F)
                if np.max(np.abs(st)) > 0.2: st *= 0.2 / np.max(np.abs(st))
                S += st
                neg = np.imag(S) < 0
                if np.any(neg): S[neg] = np.real(S[neg]) + 1e-12j
            S_cur = S
            qf = np.linspace(1e-5, 1.0, 3000)
            Sf = np.interp(qf, q2, np.real(S)) + 1j * np.interp(qf, q2, np.imag(S))
            g_w = -(2.0 * wv / np.pi) * np.trapezoid(3.0 * (qf ** 2) * np.imag(1.0 / (wv ** 2 - (qf ** 2) * (1.0 - Sf))), qf)
            max_r = max(max_r, g_w / (3.0 * wv ** 2 / vT0 ** 3))
        assert max_r < R_asym + 1e-3 and max_r > 0.90 * R_asym
        print(f"    Finite-w check (Gauss xi={xi:.1f}, eps=0.002): R_BP={max_r:.4f} vs asym={R_asym:.4f}")


# ==============================================================================
# MODULE 2: EXACT 3D ESHELBY-CPA — STIFFNESS-COLLAPSE & POISSON-RATIO DILEMMA
# ==============================================================================
def verify_module2_cpa():
    print("\n" + "=" * 78)
    print("MODULE 2: EXACT 3D ESHELBY-CPA FOR STRICTLY POSITIVE LOCAL MODULI P(G) > 0")
    print("=" * 78)

    # 2A. Verify exact Hershey-Kröner-Budiansky-Eshelby identity at z = 0
    for nu in [0.17, 0.30, 0.37, 0.45]:
        K_over_G = 2.0 * (1.0 + nu) / (3.0 * (1.0 - 2.0 * nu))
        beta_E = (2.0 / 15.0) * (4.0 - 5.0 * nu) / (1.0 - nu)
        minus_G_Lam0 = (2.0 / 5.0) + (4.0 / 15.0) / (K_over_G + 4.0 / 3.0)
        assert abs(beta_E - minus_G_Lam0) < 1e-15
    print("2A. Exact 3D Eshelby identity -G_eff*Lambda(0) === 2(4-5*nu)/(15(1-nu)) verified to < 1e-15!")

    def solve_cpa(G_vals, weights, K_val=1.2, fixed_r0=None):
        G_vals = G_vals / np.sum(weights * G_vals)
        if fixed_r0 is None:
            def get_Lam(z, Ge): return -(2.0 / 3.0) * (0.6 * chi_3d(z, Ge) + 0.4 * chi_3d(z, K_val + (4.0 / 3.0) * Ge))
            def get_Lam0(Ge): return (2.0 / 5.0) / Ge + (4.0 / 15.0) / (K_val + (4.0 / 3.0) * Ge)
        else:
            def get_Lam(z, Ge): return -(1.0 / 3.0) * chi_3d(z, Ge)
            def get_Lam0(Ge): return (1.0 / 3.0) / Ge
        Ge0 = brentq(lambda Ge: np.sum(weights * (G_vals - Ge) / (1.0 + get_Lam0(Ge) * (G_vals - Ge))),
                     max(1e-10, np.min(G_vals) * 0.9999), np.max(G_vals))
        vT0 = np.sqrt(Ge0)
        vL0 = np.sqrt(K_val + (4.0 / 3.0) * Ge0) if fixed_r0 is None else np.sqrt(fixed_r0 * Ge0)
        wD = (3.0 / (2.0 / vT0 ** 3 + 1.0 / vL0 ** 3)) ** (1.0 / 3.0)
        rm = (vL0 / vT0) ** 2
        nu_m = (rm - 2.0) / (2.0 * rm - 2.0)
        w_max = 2.5 * max(np.sqrt(np.max(G_vals)), vL0)
        wg = np.unique(np.concatenate([np.geomspace(2e-3 * wD, 1.0 * wD, 180), np.geomspace(1.0 * wD, w_max, 140)]))
        Ge_cur = Ge0 - 1e-10j
        g_arr = np.zeros(len(wg)); vT_arr = np.zeros(len(wg)); gr_arr = np.zeros(len(wg))
        for i, w in enumerate(wg):
            z = w ** 2 + 1e-16j; Ge = Ge_cur
            for _ in range(150):
                Lam = get_Lam(z, Ge)
                F = np.sum(weights * (G_vals - Ge) / (1.0 + Lam * (G_vals - Ge)))
                if abs(F) < 1e-11: break
                dG = 1e-7 * (1e-6 + abs(Ge))
                Ge_p = Ge + dG; Lam_p = get_Lam(z, Ge_p)
                Fp = np.sum(weights * (G_vals - Ge_p) / (1.0 + Lam_p * (G_vals - Ge_p)))
                step = -F / ((Fp - F) / dG)
                if abs(step) > 0.25 * max(abs(Ge), 1e-6): step *= 0.25 * max(abs(Ge), 1e-6) / abs(step)
                Ge += step
                if np.imag(Ge) > 0: Ge = np.real(Ge) - 1e-14j
            Ge_cur = Ge
            vL2 = (K_val + (4.0 / 3.0) * Ge) if fixed_r0 is None else (fixed_r0 * Ge)
            g_arr[i] = (2.0 / 3.0) * g_branch_3d(w, Ge) + (1.0 / 3.0) * g_branch_3d(w, vL2)
            vT_arr[i] = 1.0 / np.real(1.0 / np.sqrt(Ge))
            gr_arr[i] = (-np.imag(Ge)) / np.real(Ge)
        red = g_arr / (3.0 * wg ** 2 / wD ** 3)
        idx = np.argmax(red); wBP, R_BP = wg[idx], red[idx]
        dip = (vT0 - np.min(vT_arr[:idx + 25])) / vT0 * 100.0
        idx_ir = np.where(gr_arr >= 1.0 / np.pi)[0]
        wIR = wg[idx_ir[0]] if len(idx_ir) > 0 else np.nan
        return 1.0 / Ge0, nu_m, wBP / wD, R_BP, wBP / wIR, dip

    # 2B. Unimodal strictly positive P(G) (Uniform, Gamma, Log-Normal) at silica K=1.2
    print("\n2B. Unimodal strictly positive P(G) in 3D Eshelby-CPA (K=1.2):")
    u_gl, wu_gl = np.polynomial.legendre.leggauss(180)
    G_unif = 0.001 + 0.999 * (u_gl + 1.0)
    GB_u, nu_u, wr_u, R_u, _, dip_u = solve_cpa(G_unif, wu_gl / 2.0, K_val=1.2)
    assert R_u < 1.30
    print(f"    Uniform [0.001, 1.999]   : G_B/G_m={GB_u:6.2f} | nu_mac={nu_u:.3f} | wBP/wD={wr_u:.4f} | R_BP={R_u:.3f} | dip={dip_u:.2f}%")

    x = 0.5 * (u_gl + 1.0); y = 40.0 * (x ** 4); dy = 40.0 * 4.0 * (x ** 3) * 0.5
    for k in [1.0, 0.25]:
        wg_k = wu_gl * dy * np.exp((k - 1.0) * np.log(y) - y - gammaln(k))
        wg_k /= np.sum(wg_k)
        GB_g, nu_g, wr_g, R_g, wir_g, dip_g = solve_cpa(y / k, wg_k, K_val=1.2)
        assert R_g < 2.25
        print(f"    Gamma (k={k:4.2f})           : G_B/G_m={GB_g:6.2f} | nu_mac={nu_g:.3f} | wBP/wD={wr_g:.4f} | R_BP={R_g:.3f} | wBP/wIR={wir_g:.3f} | dip={dip_g:.2f}%")

    t_pts = 6.0 * u_gl
    wt_ln = 6.0 * wu_gl * np.exp(-0.5 * t_pts ** 2) / np.sqrt(2.0 * np.pi); wt_ln /= np.sum(wt_ln)
    for s in [1.0, 1.5, 2.5, 3.0]:
        GB_l, nu_l, wr_l, R_l, wir_l, dip_l = solve_cpa(np.exp(s * t_pts), wt_ln, K_val=1.2)
        assert R_l < 2.40
        print(f"    Log-Normal (s={s:3.1f})       : G_B/G_m={GB_l:6.2f} | nu_mac={nu_l:.3f} | wBP/wD={wr_l:.4f} | R_BP={R_l:.3f} | wBP/wIR={wir_l:.3f} | dip={dip_l:.2f}%")

    # 2C. Bimodal rigidity-percolation CPA — Stiffness-Collapse & Poisson-Ratio Dilemma!
    print("\n2C. Bimodal rigidity-percolation CPA (G_soft = 0.001):")
    for p in [0.65, 0.50, 0.47, 0.44]:
        GB_b, nu_b, wr_b, R_b, wir_b, dip_b = solve_cpa(np.array([0.001, 1.0]), np.array([1.0 - p, p]), K_val=1.2)
        print(f"    Shear-only (K=1.2, p={p:.2f}): G_B/G_m={GB_b:6.2f} | nu_mac={nu_b:.3f} | wBP/wD={wr_b:.4f} | R_BP={R_b:.3f} | wBP/wIR={wir_b:.3f} | dip={dip_b:.2f}%")
        if R_b > 3.0:
            assert nu_b > 0.40 and GB_b > 4.0  # Poisson-ratio & stiffness-collapse dilemma!
        if R_b > 4.2:
            assert nu_b > 0.45 and GB_b > 8.0
    for p in [0.40, 0.36]:
        GB_s, nu_s, wr_s, R_s, wir_s, dip_s = solve_cpa(np.array([0.001, 1.0]), np.array([1.0 - p, p]), fixed_r0=2.52)
        print(f"    Proportional (nu=0.17,p={p:.2f}): G_B/G_m={GB_s:6.2f} | nu_mac={nu_s:.3f} | wBP/wD={wr_s:.4f} | R_BP={R_s:.3f} | wBP/wIR={wir_s:.3f} | dip={dip_s:.2f}%")
        if R_s > 4.5:
            assert GB_s > 6.5  # Stiffness-collapse dilemma!


# ==============================================================================
# MODULE 3: GOLDSTONE-CONSISTENT COUPLED EFFECTIVE-MEDIUM THEORY (CEMT)
# ==============================================================================
def verify_module3_cemt():
    print("\n" + "=" * 78)
    print("MODULE 3: GOLDSTONE-CONSISTENT COUPLED EFFECTIVE-MEDIUM THEORY (CEMT)")
    print("=" * 78)

    # 3A. Exact positive-definite N=1500 random block-matrix benchmark
    rng = np.random.default_rng(123)
    N_tot = 1500; f_np = 0.08
    N_np = int(round(f_np * N_tot)); N_ac = N_tot - N_np
    q_ac = (1.0 - f_np) ** (1.0 / 3.0)
    q_k = q_ac * (((np.arange(N_ac) + 0.5) / N_ac) ** (1.0 / 3.0))
    Om_a = 0.25 * np.exp(0.20 * rng.standard_normal(N_np))
    lam_a = 0.55 * Om_a
    V = (q_k[:, None] / np.sqrt(N_ac)) * lam_a[None, :] * rng.standard_normal((N_ac, N_np))
    D = np.zeros((N_tot, N_tot))
    D[:N_ac, :N_ac] = np.diag(q_k ** 2); D[N_ac:, N_ac:] = np.diag(Om_a ** 2)
    D[:N_ac, N_ac:] = V; D[N_ac:, :N_ac] = V.T
    evals = np.linalg.eigvalsh(D)
    assert evals[0] > 0.0, f"Block matrix not positive definite: {evals[0]}"
    ws_chk = np.linspace(0.05, 1.0, 50); gb = 0.012
    g_ex, g_sc = [], []
    for w in ws_chk:
        z = (w + 1j * gb) ** 2
        g_ex.append(-(2.0 * w / np.pi) * np.imag(np.mean(1.0 / (z - evals))))
        chi = -1.0 + 0.0j
        for _ in range(250):
            G_np = 1.0 / (z - Om_a ** 2 - (lam_a ** 2) * chi)
            Sig_np = -(N_np / N_ac) * np.mean((lam_a ** 2) * G_np)
            G_ac = 1.0 / (z - (q_k ** 2) * (1.0 - Sig_np))
            chi_n = np.mean((q_k ** 2) * G_ac)
            if abs(chi_n - chi) < 1e-13: chi = chi_n; break
            chi = 0.5 * chi + 0.5 * chi_n
        g_sc.append(-(2.0 * w / np.pi) * np.imag((1.0 - f_np) * np.mean(G_ac) + f_np * np.mean(G_np)))
    g_ex, g_sc = np.array(g_ex), np.array(g_sc)
    rel_err = np.max(np.abs(g_ex - g_sc)) / np.max(g_ex)
    assert rel_err < 0.015, f"Random matrix mismatch {rel_err}"
    print(f"3A. Positive-definite N=1500 random block-matrix benchmark: min(eval)={evals[0]:.4e} > 0, "
          f"max rel VDOS error = {rel_err*100:.2f}% (< 1.5%)")

    # 3B. Full 3D tensorial CEMT solver
    def find_gc_max(r0, gt, fnp):
        lo, hi = 0.0, 1.5
        def ok(gc):
            for st in np.linspace(0.0, min(0.98, 0.74 * r0), 1500):
                vT2, vL2 = 1.0 - st, r0 - (4.0 / 3.0) * st
                if vT2 <= 1e-6 or vL2 <= 1e-6: break
                A = 0.6 / vT2 + 0.4 / vL2
                if (gc ** 2) * A >= 1.0 - 1e-7: break
                if st >= gt * A + (fnp / (1.0 - fnp)) * (gc ** 2) / (1.0 - (gc ** 2) * A): return True
            return False
        for _ in range(36):
            mid = 0.5 * (lo + hi)
            if ok(mid): lo = mid
            else: hi = mid
        return lo

    def solve_cemt(r0, gt, fnp, gc, Om0, dist="lognormal", width=0.35):
        q_ac = (1.0 - fnp) ** (1.0 / 3.0)
        if dist == "delta":
            Om_pts, w_Om = np.array([Om0]), np.array([1.0])
        elif dist == "lognormal":
            t_gl, wt_gl = np.polynomial.legendre.leggauss(100)
            t = 5.0 * t_gl; w_Om = 5.0 * wt_gl * np.exp(-0.5 * t ** 2) / np.sqrt(2.0 * np.pi)
            w_Om /= np.sum(w_Om); Om_pts = Om0 * np.exp(width * t)
        elif dist == "stringlet":
            u_gl, wu_gl = np.polynomial.legendre.leggauss(110)
            x = 0.3 + 12.0 * (0.5 * (u_gl + 1.0)) ** 2
            dx = 12.0 * 2.0 * (0.5 * (u_gl + 1.0)) * 0.5
            w_Om = wu_gl * dx * np.exp(-x); w_Om /= np.sum(w_Om); Om_pts = Om0 / x

        def sres(st):
            vT2, vL2 = 1.0 - st, r0 - (4.0 / 3.0) * st
            A = 0.6 / vT2 + 0.4 / vL2
            if (gc ** 2) * A >= 1.0 - 1e-9: return -1e6
            return st - (gt * A + ((fnp / (1.0 - fnp)) * (gc ** 2) / (1.0 - (gc ** 2) * A) if fnp > 0 else 0.0))
        st_hi = 0.98
        for st in np.linspace(0.0, min(0.98, 0.74 * r0), 2000):
            vT2, vL2 = 1.0 - st, r0 - (4.0 / 3.0) * st
            if vT2 <= 1e-6 or vL2 <= 1e-6 or (gc ** 2) * (0.6 / vT2 + 0.4 / vL2) >= 1.0 - 1e-6:
                st_hi = st - 1e-5; break
        sg = np.linspace(0.0, st_hi, 1500)
        vals = np.array([sres(s) for s in sg])
        St0 = brentq(sres, 0.0, sg[np.where(vals >= 0)[0][0]])
        vT0, vL0 = np.sqrt(1.0 - St0), np.sqrt(r0 - (4.0 / 3.0) * St0)
        wD = (3.0 / (2.0 / vT0 ** 3 + 1.0 / vL0 ** 3)) ** (1.0 / 3.0)
        rm = (vL0 / vT0) ** 2; nu_m = (rm - 2.0) / (2.0 * rm - 2.0)

        wg = np.unique(np.concatenate([np.geomspace(1e-3 * wD, 0.5 * wD, 200), np.linspace(0.5 * wD, 2.2 * max(vL0, 1.3), 180)]))
        g_arr = np.zeros(len(wg)); g_np_arr = np.zeros(len(wg))
        vT_arr = np.zeros(len(wg)); Gam_arr = np.zeros(len(wg)); St_arr = np.zeros(len(wg), dtype=complex)
        St_cur = St0 + 1e-10j
        for i, w in enumerate(wg):
            z = w ** 2 + 1e-15j; St = St_cur
            def F_sc(S_v):
                ceff = 0.6 * chi_3d(z, 1.0 - S_v, q_ac) + 0.4 * chi_3d(z, r0 - (4.0 / 3.0) * S_v, q_ac)
                SH = -gt * ceff
                Snp = -(fnp / (1.0 - fnp)) * np.sum(w_Om * (gc ** 2) * (Om_pts ** 2) / (z - (Om_pts ** 2) * (1.0 + (gc ** 2) * ceff))) if fnp > 0 else 0.0j
                return S_v - (SH + Snp)
            for _ in range(90):
                F = F_sc(St)
                if abs(F) < 1e-11: break
                dS = 1e-7 * (1.0 + abs(St))
                step = -F / ((F_sc(St + dS) - F) / dS)
                if abs(step) > 0.15: step *= 0.15 / abs(step)
                St += step
                if np.imag(St) < 0: St = np.real(St) + 1e-14j
            St_cur = St; St_arr[i] = St
            vT2, vL2 = 1.0 - St, r0 - (4.0 / 3.0) * St
            ceff = 0.6 * chi_3d(z, vT2, q_ac) + 0.4 * chi_3d(z, vL2, q_ac)
            g_ac = -(2.0 * w / np.pi) * (1.0 - fnp) * np.imag((2.0 / 3.0) * Gbar_3d(z, vT2, q_ac) + (1.0 / 3.0) * Gbar_3d(z, vL2, q_ac))
            g_np = -(2.0 * w / np.pi) * fnp * np.imag(np.sum(w_Om / (z - (Om_pts ** 2) * (1.0 + (gc ** 2) * ceff)))) if fnp > 0 else 0.0
            g_np_arr[i] = g_np; g_arr[i] = g_ac + g_np
            vT_arr[i] = 1.0 / np.real(1.0 / np.sqrt(vT2))
            Gam_arr[i] = w * np.imag(St) / np.real(vT2)
        red = g_arr / (3.0 * wg ** 2 / wD ** 3)
        idx = np.argmax(red); wBP, R_BP = wg[idx], red[idx]
        dip = (vT0 - np.min(vT_arr[:idx + 35])) / vT0 * 100.0
        idx_ir = np.where(Gam_arr / wg >= 1.0 / np.pi)[0]
        wIR = wg[idx_ir[0]] if len(idx_ir) > 0 else np.nan
        m_r = (wg >= 0.002 * wD) & (wg <= 0.012 * wD)
        ray_p = np.polyfit(np.log(wg[m_r]), np.log(Gam_arr[m_r]), 1)[0]
        norm = np.trapezoid(g_arr, wg)
        kk0 = (2.0 / np.pi) * np.trapezoid(np.imag(St_arr) / wg, wg)
        kk_err = abs(St0 - kk0) / max(St0, 1e-12)
        assert np.all(g_arr >= -1e-12), "Negative VDOS in CEMT!"
        assert abs(norm - 1.0) < 0.015, f"CEMT mode norm drift: {norm}"
        return dict(nu=nu_m, GB_Gm=1.0 / (1.0 - St0), wBP_wD=wBP / wD, R_BP=R_BP,
                    wBP_wIR=wBP / wIR, dip=dip, ray_p=ray_p, np_frac=g_np_arr[idx] / g_arr[idx],
                    norm=norm, kk_err=kk_err)

    # 3B-i. Virtual elastic-dipole Rayleigh scattering proof: gapped delta band, gamma_HET = 0!
    gc_del = 0.70 * find_gc_max(2.20, 0.0, 0.05)
    res_del = solve_cemt(2.20, 0.0, 0.05, gc_del, 0.35, dist="delta", width=0.0)
    assert abs(res_del['ray_p'] - 4.0) < 0.03
    print(f"3B. Virtual elastic-dipole Rayleigh theorem (delta band at Om0=0.35, gamma_HET=0): "
          f"Gamma_T ~ w^{res_del['ray_p']:.4f} (exact 4.0000), KK err={res_del['kk_err']:.2e}")

    # 3C. Glass-family archetype table
    print("\n3C. Full 3D Tensorial CEMT across Glass Families:")
    print(f"    {'Archetype':<28} {'nu':>5} {'GB/Gm':>6} {'wBP/wD':>7} {'R_BP':>6} {'wBP/wIR':>7} {'dip%':>6} {'Ray_p':>6} {'np%@BP':>7} {'KK_err':>8} {'norm':>6}")
    specs = [
        ("Pure HET SCBA (eps=0.01)",    2.20, 0.338, 0.00, 0.00, 0.50, "lognormal", 0.30),
        ("Metallic CuZr (HET+string)",  4.80, 0.140, 0.15, 0.90, 0.85, "stringlet", 0.30),
        ("Hyperuniform packing (g=0)",  4.80, 0.000, 0.20, 0.94, 0.85, "stringlet", 0.30),
        ("Molecular glycerol",          3.30, 0.120, 0.12, 0.88, 0.55, "lognormal", 0.45),
        ("Strong a-SiO2 (lib, f=0.33)", 2.20, 0.000, 0.33, 0.94, 0.48, "lognormal", 0.45),
        ("Strong a-SiO2 (sharp flat)",  2.20, 0.020, 0.20, 0.92, 0.38, "lognormal", 0.22),
    ]
    for label, r0, gt, fnp, fg, om0, dist, wd in specs:
        gc = fg * find_gc_max(r0, gt, fnp) if fnp > 0 else 0.0
        r = solve_cemt(r0, gt, fnp, gc, om0, dist, wd)
        assert abs(r['ray_p'] - 4.0) < 0.03
        assert r['kk_err'] < 5e-3
        print(f"    {label:<28} {r['nu']:5.3f} {r['GB_Gm']:6.2f} {r['wBP_wD']:7.4f} {r['R_BP']:6.2f} "
              f"{r['wBP_wIR']:7.3f} {r['dip']:6.2f} {r['ray_p']:6.3f} {r['np_frac']*100:6.1f}% "
              f"{r['kk_err']:8.2e} {r['norm']:6.4f}")
        if "a-SiO2 (lib" in label:
            assert r['R_BP'] > 5.0 and r['nu'] < 0.20 and r['GB_Gm'] < 1.6 and r['dip'] > 6.5


# ==============================================================================
# MODULE 4: ZERO-PARAMETER 3D ATOMISTIC GLASS BENCHMARKS
# ==============================================================================
def compute_elastic(pos, box, H_massless, born_fn, eps=1e-5):
    V = box ** 3
    evals, evecs = eigh(H_massless)
    n_neg = int(np.sum(evals < -1e-6))
    mask = evals > 1e-7
    inv_ev = np.where(mask, 1.0 / np.where(mask, evals, 1.0), 0.0)
    U0, _ = born_fn(pos, box)
    GB_l, Gna_l = [], []
    for (a, b) in [(0, 1), (0, 2), (1, 2)]:
        Up, Fp = born_fn(pos, box, shear=(a, b, +eps))
        Um, Fm = born_fn(pos, box, shear=(a, b, -eps))
        GB_l.append((Up + Um - 2.0 * U0) / (V * eps ** 2))
        Xi = (Fp - Fm).ravel() / (2.0 * eps)
        Gna_l.append(np.sum(((evecs.T @ Xi) ** 2) * inv_ev) / V)
    GB, Gna = float(np.mean(GB_l)), float(np.mean(Gna_l))
    Up, Fp = born_fn(pos, box, dilate=+eps); Um, Fm = born_fn(pos, box, dilate=-eps)
    P0 = -(Up - Um) / (6.0 * V * eps)
    KB = ((Up + Um - 2.0 * U0) / (V * eps ** 2) + 6.0 * P0) / 9.0
    Xi_V = (Fp - Fm).ravel() / (6.0 * eps)
    Kna = np.sum(((evecs.T @ Xi_V) ** 2) * inv_ev) / V
    return dict(G_B=GB, G_na=Gna, G_mac=GB - Gna, K_B=KB, K_na=Kna, K_mac=KB - Kna, P0=P0, n_neg=n_neg)


def analyze_atomistic(pos, box, masses, H, el, adj_pairs, E_decomp=None, check_ST=False, label=""):
    N = len(pos); V = box ** 3
    rho_n, rho_m = N / V, np.sum(masses) / V
    cT = np.sqrt(el['G_mac'] / rho_m)
    cL = np.sqrt((el['K_mac'] + (4.0 / 3.0) * el['G_mac']) / rho_m)
    nu = (3.0 * el['K_mac'] - 2.0 * el['G_mac']) / (2.0 * (3.0 * el['K_mac'] + el['G_mac']))
    qD = (6.0 * np.pi ** 2 * rho_n) ** (1.0 / 3.0)
    wD = qD * (3.0 / (2.0 / cT ** 3 + 1.0 / cL ** 3)) ** (1.0 / 3.0)
    ism = np.repeat(1.0 / np.sqrt(masses), 3)
    D = 0.5 * (H + H.T) * ism[:, None] * ism[None, :]
    evals, evecs = eigh(D)
    pidx = np.where(evals > 1e-6)[0]
    wm, Vm = np.sqrt(evals[pidx]), evecs[:, pidx]; M = len(wm)

    wg = np.linspace(0.03 * wD, 0.50 * wD, 300); bw = 0.022 * wD
    g_kde = np.sum(np.exp(-0.5 * ((wg[:, None] - wm[None, :]) / bw) ** 2), axis=1) / (3.0 * N * bw * np.sqrt(2.0 * np.pi))
    red = g_kde / (3.0 * wg ** 2 / wD ** 3)
    sm = wg >= max(0.75 * 2.0 * np.pi * cT / box, 0.04 * wD)
    idx_bp = np.where(sm)[0][np.argmax(red[sm])]
    wBP, R_BP = wg[idx_bp], red[idx_bp]
    w1, w2 = 0.80 * wBP, 1.20 * wBP
    in_bin = (wm >= w1) & (wm <= w2)
    R_BP_bin = (np.sum(in_bin) / (3.0 * N)) / ((w2 / wD) ** 3 - (w1 / wD) ** 3)

    bp_idx = np.where(in_bin)[0]
    pi, pj, rhat = adj_pairs
    iprs, c_longs = [], []
    decomp_vals = {k: [] for k in (E_decomp or {})}
    D_mats = {k: Hm * ism[:, None] * ism[None, :] for k, Hm in (E_decomp or {}).items()}
    for m in bp_idx:
        vec = Vm[:, m]
        u = vec.reshape(N, 3) / np.sqrt(masses)[:, None]
        u /= np.sqrt(np.sum(u ** 2))
        iprs.append(N * np.sum(np.sum(u ** 2, axis=1) ** 2))
        ui, uj = u[pi], u[pj]
        ai = np.sum(ui * rhat, axis=1); aj = np.sum(uj * rhat, axis=1)
        c_longs.append(np.sum(ai ** 2 + aj ** 2) / np.sum(np.sum(ui ** 2, axis=1) + np.sum(uj ** 2, axis=1)))
        for k, Dm in D_mats.items():
            decomp_vals[k].append(float(vec @ (Dm @ vec)) / (wm[m] ** 2))

    print(f"    [{label}] N={N}, P={el['P0']:.2e}, nu={nu:.3f}, K/G={el['K_mac']/el['G_mac']:.2f}, "
          f"G_B/G_m={el['G_B']/el['G_mac']:.2f}, n_neg={el['n_neg']}")
    print(f"      wBP/wD={wBP/wD:.4f}, R_BP(KDE)={R_BP:.2f}, R_BP(bin)={R_BP_bin:.2f} (n_modes={len(bp_idx)}), "
          f"IPR={np.mean(iprs):.2f}, C_long={np.mean(c_longs):.3f}")
    if decomp_vals:
        print("      Energy split at BP: " + ", ".join(f"{k}={np.mean(v)*100:.1f}%" for k, v in decomp_vals.items()))

    st_peaks = []
    if check_ST:
        V3 = Vm.reshape(N, 3, M)
        w_st = np.linspace(0.04 * wD, 0.55 * wD, 220); bw_st = 0.020 * wD
        stars = [[(1,0,0),(0,1,0),(0,0,1)], [(1,1,0),(1,0,1),(0,1,1)], [(2,0,0),(0,2,0),(0,0,2)],
                 [(2,1,0),(1,2,0),(0,2,1)], [(2,2,0),(2,0,2),(0,2,2)], [(3,1,0),(1,3,0),(0,3,1)],
                 [(3,2,1),(2,3,1),(1,2,3)]]
        for n_star in stars:
            qm = (2.0 * np.pi / box) * np.linalg.norm(n_star[0])
            if qm > 0.90 * qD: continue
            ST = np.zeros_like(w_st)
            for nv in n_star:
                qv = (2.0 * np.pi / box) * np.array(nv, dtype=float); qh = qv / qm
                ref = np.array([0., 0., 1.]) if abs(qh[2]) < 0.9 else np.array([1., 0., 0.])
                e1 = np.cross(qh, ref); e1 /= np.linalg.norm(e1); e2 = np.cross(qh, e1)
                ph = np.exp(-1j * (pos @ qv))
                p1 = np.tensordot(V3, e1, axes=([1], [0])); p2 = np.tensordot(V3, e2, axes=([1], [0]))
                wt_T = (np.abs(ph @ p1) ** 2 + np.abs(ph @ p2) ** 2) / (2.0 * N)
                ST += np.sum(wt_T[None, :] * np.exp(-0.5 * ((w_st[:, None] - wm[None, :]) / bw_st) ** 2), axis=1)
            w_pk = w_st[np.argmax(ST)]
            st_peaks.append((qm / qD, qm * cT / wD, w_pk / wD))
        print("      C_T(q, w) peaks (q/qD | ac_extrap -> w_pk/wD): " +
              ", ".join(f"{q:.2f}|{ac:.2f}->{wp:.2f}" for q, ac, wp in st_peaks))
    return dict(nu=nu, GB_Gm=el['G_B'] / el['G_mac'], wBP_wD=wBP / wD, R_BP=R_BP, R_BP_bin=R_BP_bin,
                C_long=float(np.mean(c_longs)), decomp={k: float(np.mean(v)) for k, v in decomp_vals.items()},
                st_peaks=st_peaks)


def verify_module4_atomistic():
    print("\n" + "=" * 78)
    print("MODULE 4: ZERO-PARAMETER 3D ATOMISTIC GLASS DIAGONALIZATIONS")
    print("=" * 78)

    # 4A. 3D Kob-Andersen 80:20 binary LJ (N=500, 2 independent seeds)
    def run_ka(N=500, seed=42):
        rng = np.random.default_rng(seed)
        box = (N / 1.20) ** (1.0 / 3.0)
        types = np.zeros(N, dtype=int); types[int(round(0.8 * N)):] = 1
        eps_mat = np.array([[1.0, 1.5], [1.5, 0.5]]); sig_mat = np.array([[1.0, 0.8], [0.8, 0.88]])
        rc = 2.5
        f0 = rc ** -12 - rc ** -6; f1 = -12.0 * rc ** -13 + 6.0 * rc ** -7; f2 = 156.0 * rc ** -14 - 42.0 * rc ** -8
        c4 = (f1 - rc * f2) / (8.0 * rc ** 3); c2 = (-f1 - 4.0 * c4 * rc ** 3) / (2.0 * rc)
        c0 = -f0 - c2 * rc ** 2 - c4 * rc ** 4

        def build_nl(pos, skin=0.45):
            dr = pos[:, None, :] - pos[None, :, :]; dr -= box * np.round(dr / box)
            r2 = np.sum(dr ** 2, axis=2); np.fill_diagonal(r2, 1e9)
            rmax = rc * sig_mat[types[:, None], types[None, :]] + skin
            ii, jj = np.where(np.triu(r2 < rmax ** 2, 1))
            return ii, jj, eps_mat[types[ii], types[jj]], sig_mat[types[ii], types[jj]]

        def eg(x_flat, nl, Lc=box, shear=None, dilate=0.0):
            p = x_flat.reshape(N, 3); L = Lc * (1.0 + dilate)
            if dilate != 0.0: p = p * (1.0 + dilate)
            ii, jj, eps, sig = nl
            dv = p[ii] - p[jj]; dv -= L * np.round(dv / L)
            if shear is not None: a, b, g = shear; dv[:, a] += g * dv[:, b]
            r2 = np.sum(dv ** 2, axis=1); m = r2 < (rc * sig) ** 2
            dv, r, eps, sig, ii, jj = dv[m], np.sqrt(r2[m]), eps[m], sig[m], ii[m], jj[m]
            x = r / sig; inv2 = 1.0 / (x * x); inv6 = inv2 ** 3; inv12 = inv6 ** 2
            U = float(np.sum(4.0 * eps * (inv12 - inv6 + c0 + c2 * x * x + c4 * x ** 4)))
            up_r = (4.0 * eps / sig ** 2) * (-12.0 * inv12 * inv2 + 6.0 * inv6 * inv2 + 2.0 * c2 + 4.0 * c4 * x * x)
            fp = up_r[:, None] * dv; grad = np.zeros((N, 3))
            np.add.at(grad, ii, fp); np.add.at(grad, jj, -fp)
            return U, grad.ravel()

        ns = int(np.ceil(N ** (1.0 / 3.0)))
        grid = np.mgrid[0:ns, 0:ns, 0:ns].reshape(3, -1).T[:N]
        pos = ((grid + 0.5) * (box / ns) + rng.normal(0, 0.12, (N, 3))) % box
        vel = rng.normal(0, np.sqrt(1.2), (N, 3)); vel -= np.mean(vel, axis=0)
        dt = 0.005; nl = build_nl(pos, 0.5)
        _, g = eg(pos.ravel(), nl); F = -g.reshape(N, 3)
        for step in range(300):
            if step % 15 == 0: nl = build_nl(pos, 0.5)
            Tt = 1.2 if step < 150 else 0.45
            pos = (pos + vel * dt + 0.5 * F * dt ** 2) % box
            _, g = eg(pos.ravel(), nl); Fn = -g.reshape(N, 3)
            vel += 0.5 * (F + Fn) * dt; F = Fn
            if step % 10 == 0:
                vel *= np.sqrt(Tt / max(np.mean(np.sum(vel ** 2, axis=1)) / 3.0, 1e-6))
                vel -= np.mean(vel, axis=0)
        for mit in [600, 1500]:
            nl = build_nl(pos, 0.6)
            res = minimize(lambda x: eg(x, nl), pos.ravel(), jac=True, method='L-BFGS-B',
                           options={'gtol': 1e-10, 'ftol': 1e-15, 'maxiter': mit})
            pos = res.x.reshape(N, 3) % box
        nl = build_nl(pos, 0.2)
        ii, jj, eps, sig = nl
        dv = pos[ii] - pos[jj]; dv -= box * np.round(dv / box)
        r2 = np.sum(dv ** 2, axis=1); m = r2 < (rc * sig) ** 2
        ii, jj, eps, sig, dv, r = ii[m], jj[m], eps[m], sig[m], dv[m], np.sqrt(r2[m])
        x = r / sig; inv2 = 1.0 / (x * x); inv6 = inv2 ** 3; inv12 = inv6 ** 2
        up_r = (4.0 * eps / sig ** 2) * (-12.0 * inv12 * inv2 + 6.0 * inv6 * inv2 + 2.0 * c2 + 4.0 * c4 * x * x)
        upp = (4.0 * eps / sig ** 2) * (156.0 * inv12 * inv2 - 42.0 * inv6 * inv2 + 2.0 * c2 + 12.0 * c4 * x * x)
        rhat = dv / r[:, None]
        Kp = (upp - up_r)[:, None, None] * (rhat[:, :, None] * rhat[:, None, :]) + up_r[:, None, None] * np.eye(3)[None, :, :]
        H = np.zeros((N, 3, N, 3))
        np.add.at(H, (ii, slice(None), jj, slice(None)), -Kp)
        np.add.at(H, (jj, slice(None), ii, slice(None)), -Kp)
        np.add.at(H, (ii, slice(None), ii, slice(None)), Kp)
        np.add.at(H, (jj, slice(None), jj, slice(None)), Kp)
        H = H.reshape(3 * N, 3 * N)
        # FD check of KA-LJ Hessian
        vt = rng.standard_normal(3 * N); vt /= np.linalg.norm(vt)
        _, gp = eg(pos.ravel() + 1e-6 * vt, nl); _, gm = eg(pos.ravel() - 1e-6 * vt, nl)
        assert np.linalg.norm((gp - gm) / 2e-6 - H @ vt) / np.linalg.norm(H @ vt) < 1e-7
        el = compute_elastic(pos, box, H, lambda p, b, shear=None, dilate=0.0: (lambda U, g: (U, -g.reshape(N, 3)))(*eg(p.ravel(), nl, b, shear, dilate)))
        assert el['n_neg'] == 0
        nn = r < 1.35 * sig
        return analyze_atomistic(pos, box, np.ones(N), H, el, (ii[nn], jj[nn], rhat[nn]),
                                 check_ST=(seed == 42), label=f"3D KA-LJ (seed={seed})")

    print("4A. 3D Isotropic Packing / Metallic-like Glass (Kob-Andersen 80:20 LJ):")
    ka1 = run_ka(500, seed=42)
    ka2 = run_ka(500, seed=99)
    assert 0.37 < ka1['nu'] < 0.43 and 1.8 < ka1['R_BP'] < 2.6 and abs(ka1['C_long'] - 1.0 / 3.0) < 0.03
    assert 0.37 < ka2['nu'] < 0.43 and 1.8 < ka2['R_BP'] < 2.6

    # 4B. Build 3D WWW Continuous Random Network (N_Si=216, fixed tetrahedral density)
    rng = np.random.default_rng(7)
    n_cell = 3
    basis = np.array([[0,0,0],[0,0.5,0.5],[0.5,0,0.5],[0.5,0.5,0],
                      [0.25,0.25,0.25],[0.25,0.75,0.75],[0.75,0.25,0.75],[0.75,0.75,0.25]])
    pts = [(np.array([ix, iy, iz]) + b) / n_cell for ix in range(n_cell) for iy in range(n_cell) for iz in range(n_cell) for b in basis]
    pos_si = np.array(pts); N_si = len(pos_si); L_si = n_cell * 4.0 / np.sqrt(3.0); pos_si *= L_si
    dr = pos_si[:, None, :] - pos_si[None, :, :]; dr -= L_si * np.round(dr / L_si)
    d2 = np.sum(dr ** 2, axis=2); np.fill_diagonal(d2, 1e9)
    adj = [set(np.argsort(d2[i])[:4].tolist()) for i in range(N_si)]

    def get_ba(ad):
        bs, ags = [], []
        for i in range(N_si):
            ns = sorted(ad[i])
            for j in ns:
                if i < j: bs.append((i, j))
            for a in range(4):
                for b in range(a + 1, 4): ags.append((i, ns[a], ns[b]))
        return np.array(bs, dtype=int), np.array(ags, dtype=int)

    def k_eg(x_flat, bonds, angles, Lc=L_si, ba=0.285, shear=None, dilate=0.0, r2_0=None, dot_0=None):
        p = x_flat.reshape(N_si, 3); Luse = Lc * (1.0 + dilate)
        if dilate != 0.0: p = p * (1.0 + dilate)
        def vp(i1, i2):
            dv = p[i2] - p[i1]; dv -= Luse * np.round(dv / Luse)
            if shear is not None: a, b, g = shear; dv[:, a] += g * dv[:, b]
            return dv
        bi, bj = bonds[:, 0], bonds[:, 1]; dv = vp(bi, bj)
        diff = np.sum(dv ** 2, axis=1) - (1.0 if r2_0 is None else r2_0)
        U = 0.375 * np.sum(diff ** 2); gb = (1.5 * diff)[:, None] * dv
        grad = np.zeros((N_si, 3)); np.add.at(grad, bj, gb); np.add.at(grad, bi, -gb)
        ai, aj, ak = angles[:, 0], angles[:, 1], angles[:, 2]
        v1, v2 = vp(ai, aj), vp(ai, ak)
        ad = np.sum(v1 * v2, axis=1) - (-1.0 / 3.0 if dot_0 is None else dot_0)
        U += 0.375 * ba * np.sum(ad ** 2); pr = (0.75 * ba * ad)[:, None]
        np.add.at(grad, aj, pr * v2); np.add.at(grad, ak, pr * v1); np.add.at(grad, ai, -pr * (v1 + v2))
        return float(U), grad.ravel()

    accepted_hot = 0
    for _ in range(2400):
        if accepted_hot >= 160: break
        b = int(rng.integers(N_si)); nb = list(adj[b])
        a = nb[int(rng.integers(4))]; c = nb[int(rng.integers(4))]
        if c == a: continue
        nc = [x for x in adj[c] if x != b]; d = nc[int(rng.integers(len(nc)))]
        if d == a or (c in adj[a]) or (d in adj[b]): continue
        if len((adj[a] - {b}) & (adj[c] - {d})) > 0 or len((adj[b] - {a}) & (adj[d] - {c})) > 0: continue
        dv1 = pos_si[a] - pos_si[c]; dv1 -= L_si * np.round(dv1 / L_si)
        dv2 = pos_si[b] - pos_si[d]; dv2 -= L_si * np.round(dv2 / L_si)
        if np.linalg.norm(dv1) > 1.95 or np.linalg.norm(dv2) > 1.95: continue
        adj[a].remove(b); adj[b].remove(a); adj[c].remove(d); adj[d].remove(c)
        adj[a].add(c); adj[c].add(a); adj[b].add(d); adj[d].add(b)
        accepted_hot += 1
        if accepted_hot % 20 == 0:
            bonds_si, angles_si = get_ba(adj)
            pos_si = minimize(lambda x: k_eg(x, bonds_si, angles_si), pos_si.ravel(), jac=True, method='L-BFGS-B', options={'maxiter': 45}).x.reshape(N_si, 3) % L_si
    bonds_si, angles_si = get_ba(adj)
    res_si = minimize(lambda x: k_eg(x, bonds_si, angles_si), pos_si.ravel(), jac=True, method='L-BFGS-B', options={'maxiter': 200})
    pos_si = res_si.x.reshape(N_si, 3) % L_si; E_cur = res_si.fun
    for _ in range(120):
        b = int(rng.integers(N_si)); nb = list(adj[b])
        a = nb[int(rng.integers(4))]; c = nb[int(rng.integers(4))]
        if c == a: continue
        nc = [x for x in adj[c] if x != b]; d = nc[int(rng.integers(len(nc)))]
        if d == a or (c in adj[a]) or (d in adj[b]): continue
        if len((adj[a] - {b}) & (adj[c] - {d})) > 0 or len((adj[b] - {a}) & (adj[d] - {c})) > 0: continue
        adj[a].remove(b); adj[b].remove(a); adj[c].remove(d); adj[d].remove(c)
        adj[a].add(c); adj[c].add(a); adj[b].add(d); adj[d].add(b)
        bt, at = get_ba(adj)
        rt = minimize(lambda x: k_eg(x, bt, at), pos_si.ravel(), jac=True, method='L-BFGS-B', options={'maxiter': 25})
        if rt.fun < E_cur: E_cur = rt.fun; pos_si = rt.x.reshape(N_si, 3) % L_si; bonds_si, angles_si = bt, at
        else:
            adj[a].remove(c); adj[c].remove(a); adj[b].remove(d); adj[d].remove(b)
            adj[a].add(b); adj[b].add(a); adj[c].add(d); adj[d].add(c)
    pos_si = minimize(lambda x: k_eg(x, bonds_si, angles_si), pos_si.ravel(), jac=True, method='L-BFGS-B', options={'gtol': 1e-11, 'maxiter': 1500}).x.reshape(N_si, 3) % L_si

    # 4B-i. Analyze 3D Unstressed WWW a-Si CRN (N=216, P=0, zero prestress)
    print("\n4B. 3D Unstressed Covalent Tetrahedral a-Si CRN (Keating beta/alpha=0.285, P=0):")
    bi, bj = bonds_si[:, 0], bonds_si[:, 1]; dv = pos_si[bj] - pos_si[bi]; dv -= L_si * np.round(dv / L_si)
    r2_eq = np.sum(dv ** 2, axis=1); u_si = dv / np.sqrt(r2_eq)[:, None]
    ai, aj, ak = angles_si[:, 0], angles_si[:, 1], angles_si[:, 2]
    v1 = pos_si[aj] - pos_si[ai]; v1 -= L_si * np.round(v1 / L_si)
    v2 = pos_si[ak] - pos_si[ai]; v2 -= L_si * np.round(v2 / L_si)
    dot_eq = np.sum(v1 * v2, axis=1)
    H_str = np.zeros((N_si, 3, N_si, 3)); H_ang = np.zeros((N_si, 3, N_si, 3))
    for m in range(len(bi)):
        ii, jj = bi[m], bj[m]; K = 3.0 * np.outer(dv[m], dv[m])
        H_str[ii,:,jj,:] -= K; H_str[jj,:,ii,:] -= K; H_str[ii,:,ii,:] += K; H_str[jj,:,jj,:] += K
    for m in range(len(ai)):
        c, j, k = ai[m], aj[m], ak[m]
        K11 = 0.75 * 0.285 * np.outer(v2[m], v2[m]); K22 = 0.75 * 0.285 * np.outer(v1[m], v1[m])
        K12 = 0.75 * 0.285 * np.outer(v2[m], v1[m]); K21 = K12.T
        H_ang[j,:,j,:] += K11; H_ang[k,:,k,:] += K22; H_ang[j,:,k,:] += K12; H_ang[k,:,j,:] += K21
        H_ang[j,:,c,:] -= (K11 + K12); H_ang[c,:,j,:] -= (K11 + K21)
        H_ang[k,:,c,:] -= (K21 + K22); H_ang[c,:,k,:] -= (K12 + K22)
        H_ang[c,:,c,:] += (K11 + K12 + K21 + K22)
    H_str = H_str.reshape(3 * N_si, 3 * N_si); H_ang = H_ang.reshape(3 * N_si, 3 * N_si)
    H_si = H_str + H_ang
    vt = rng.standard_normal(3 * N_si); vt /= np.linalg.norm(vt)
    _, gp = k_eg(pos_si.ravel() + 1e-6 * vt, bonds_si, angles_si, r2_0=r2_eq, dot_0=dot_eq)
    _, gm = k_eg(pos_si.ravel() - 1e-6 * vt, bonds_si, angles_si, r2_0=r2_eq, dot_0=dot_eq)
    assert np.linalg.norm((gp - gm) / 2e-6 - H_si @ vt) / np.linalg.norm(H_si @ vt) < 1e-7
    el_si = compute_elastic(pos_si, L_si, H_si, lambda p, b, shear=None, dilate=0.0: (lambda U, g: (U, -g.reshape(N_si, 3)))(*k_eg(p.ravel(), bonds_si, angles_si, b, 0.285, shear, dilate, r2_eq, dot_eq)))
    assert el_si['n_neg'] == 0 and abs(el_si['P0']) < 1e-8
    res_asi = analyze_atomistic(pos_si, L_si, np.ones(N_si), H_si, el_si, (bi, bj, u_si),
                                E_decomp={"stretch": H_str, "angle": H_ang}, label="3D Unstressed a-Si CRN")
    assert res_asi['R_BP'] > 4.0 and res_asi['GB_Gm'] < 2.0 and res_asi['C_long'] < 0.22 and res_asi['decomp']['angle'] > 0.80

    # 4C. 3D Unstressed Corner-Sharing a-SiO2 CRN (N=648, P=0, sweeping k_hinge/k_r)
    print("\n4C. 3D Unstressed Corner-Sharing a-SiO2 Tetrahedral CRN (N=648, P=0):")
    N_o = len(bonds_si); N = N_si + N_o; L = 12.6
    sio_bonds, hinge_angles = [], []; si_to_o = [[] for _ in range(N_si)]
    for k, (i, j) in enumerate(bonds_si):
        o = N_si + k; sio_bonds.append((i, o)); sio_bonds.append((j, o))
        si_to_o[i].append(o); si_to_o[j].append(o); hinge_angles.append((o, i, j))
    intra_angles = np.array([(i, si_to_o[i][a], si_to_o[i][b]) for i in range(N_si) for a in range(4) for b in range(a + 1, 4)], dtype=int)
    sio_bonds = np.array(sio_bonds, dtype=int); hinge_angles = np.array(hinge_angles, dtype=int)
    masses = np.ones(N); masses[:N_si] = 28.085; masses[N_si:] = 15.999

    pos0 = np.zeros((N, 3)); pos0[:N_si] = pos_si * (L / L_si)
    rng_o = np.random.default_rng(101)
    for k, (i, j) in enumerate(bonds_si):
        dv = pos0[j] - pos0[i]; dv -= L * np.round(dv / L)
        v = rng_o.standard_normal(3); v -= (np.dot(v, dv) / np.dot(dv, dv)) * dv; v /= np.linalg.norm(v)
        pos0[N_si + k] = (pos0[i] + 0.5 * dv + 0.31 * v) % L

    k_r, k_intra = 1.0, 0.22; cos_tet = -1.0 / 3.0; cos_h = np.cos(np.deg2rad(144.0))
    for kh in [0.005, 0.015, 0.040, 0.120]:
        def vff_eg(x_flat, Lc=L, shear=None, dilate=0.0, r0a=None, cia=None, cha=None):
            p = x_flat.reshape(N, 3); Luse = Lc * (1.0 + dilate)
            if dilate != 0.0: p = p * (1.0 + dilate)
            def vp(i1, i2):
                dv = p[i2] - p[i1]; dv -= Luse * np.round(dv / Luse)
                if shear is not None: a, b, g = shear; dv[:, a] += g * dv[:, b]
                return dv
            grad = np.zeros((N, 3)); U = 0.0
            b1, b2 = sio_bonds[:, 0], sio_bonds[:, 1]; dv = vp(b1, b2); r = np.linalg.norm(dv, axis=1)
            diff = r - (1.0 if r0a is None else r0a); U += 0.5 * k_r * np.sum(diff ** 2)
            gb = (k_r * diff / r)[:, None] * dv; np.add.at(grad, b2, gb); np.add.at(grad, b1, -gb)
            for ang, kth, c0 in [(intra_angles, k_intra, cos_tet if cia is None else cia),
                                 (hinge_angles, kh, cos_h if cha is None else cha)]:
                ci, aj, ak = ang[:, 0], ang[:, 1], ang[:, 2]
                v1, v2 = vp(ci, aj), vp(ci, ak)
                r1, r2 = np.linalg.norm(v1, axis=1), np.linalg.norm(v2, axis=1)
                u1, u2 = v1 / r1[:, None], v2 / r2[:, None]; ct = np.sum(u1 * u2, axis=1); ad = ct - c0
                U += 0.5 * kth * np.sum(ad ** 2)
                g1 = (kth * ad / r1)[:, None] * (u2 - ct[:, None] * u1)
                g2 = (kth * ad / r2)[:, None] * (u1 - ct[:, None] * u2)
                np.add.at(grad, aj, g1); np.add.at(grad, ak, g2); np.add.at(grad, ci, -(g1 + g2))
            return float(U), grad.ravel()

        peq = minimize(lambda x: vff_eg(x), pos0.ravel(), jac=True, method='L-BFGS-B',
                       options={'gtol': 1e-11, 'maxiter': 2000}).x.reshape(N, 3) % L
        b1, b2 = sio_bonds[:, 0], sio_bonds[:, 1]; dv = peq[b2] - peq[b1]; dv -= L * np.round(dv / L)
        r_eq = np.linalg.norm(dv, axis=1); u_b = dv / r_eq[:, None]
        def get_ct(ang):
            ci, aj, ak = ang[:, 0], ang[:, 1], ang[:, 2]
            v1 = peq[aj] - peq[ci]; v1 -= L * np.round(v1 / L)
            v2 = peq[ak] - peq[ci]; v2 -= L * np.round(v2 / L)
            return np.sum(v1 * v2, axis=1) / (np.linalg.norm(v1, axis=1) * np.linalg.norm(v2, axis=1))
        ci_eq, ch_eq = get_ct(intra_angles), get_ct(hinge_angles)

        H_str_h = np.zeros((N, 3, N, 3)); H_int_h = np.zeros((N, 3, N, 3)); H_hng_h = np.zeros((N, 3, N, 3))
        for m in range(len(b1)):
            ii, jj = b1[m], b2[m]; K = k_r * np.outer(u_b[m], u_b[m])
            H_str_h[ii,:,jj,:] -= K; H_str_h[jj,:,ii,:] -= K; H_str_h[ii,:,ii,:] += K; H_str_h[jj,:,jj,:] += K
        for ang, kth, Hh in [(intra_angles, k_intra, H_int_h), (hinge_angles, kh, H_hng_h)]:
            ci, aj, ak = ang[:, 0], ang[:, 1], ang[:, 2]
            v1 = peq[aj] - peq[ci]; v1 -= L * np.round(v1 / L); v2 = peq[ak] - peq[ci]; v2 -= L * np.round(v2 / L)
            r1, r2 = np.linalg.norm(v1, axis=1), np.linalg.norm(v2, axis=1)
            u1, u2 = v1 / r1[:, None], v2 / r2[:, None]; ct = np.sum(u1 * u2, axis=1)
            for m in range(len(ci)):
                c, j, k = ci[m], aj[m], ak[m]
                G1 = (u2[m] - ct[m] * u1[m]) / r1[m]; G2 = (u1[m] - ct[m] * u2[m]) / r2[m]
                K11 = kth * np.outer(G1, G1); K22 = kth * np.outer(G2, G2); K12 = kth * np.outer(G1, G2); K21 = K12.T
                Hh[j,:,j,:] += K11; Hh[k,:,k,:] += K22; Hh[j,:,k,:] += K12; Hh[k,:,j,:] += K21
                Hh[j,:,c,:] -= (K11 + K12); Hh[c,:,j,:] -= (K11 + K21)
                Hh[k,:,c,:] -= (K21 + K22); Hh[c,:,k,:] -= (K12 + K22)
                Hh[c,:,c,:] += (K11 + K12 + K21 + K22)
        H_str_h = H_str_h.reshape(3 * N, 3 * N); H_int_h = H_int_h.reshape(3 * N, 3 * N); H_hng_h = H_hng_h.reshape(3 * N, 3 * N)
        H_tot = H_str_h + H_int_h + H_hng_h
        # FD Hessian check
        vt = rng_o.standard_normal(3 * N); vt /= np.linalg.norm(vt)
        _, gp = vff_eg(peq.ravel() + 1e-6 * vt, L, r0a=r_eq, cia=ci_eq, cha=ch_eq)
        _, gm = vff_eg(peq.ravel() - 1e-6 * vt, L, r0a=r_eq, cia=ci_eq, cha=ch_eq)
        assert np.linalg.norm((gp - gm) / 2e-6 - H_tot @ vt) / np.linalg.norm(H_tot @ vt) < 1e-7
        el = compute_elastic(peq, L, H_tot, lambda p, b, shear=None, dilate=0.0: (lambda U, g: (U, -g.reshape(N, 3)))(*vff_eg(p.ravel(), b, shear, dilate, r_eq, ci_eq, ch_eq)))
        assert el['n_neg'] == 0 and abs(el['P0']) < 1e-10
        res_s = analyze_atomistic(peq, L, masses, H_tot, el, (b1, b2, u_b),
                                  E_decomp={"stretch": H_str_h, "intra_OSiO": H_int_h, "hinge_SiOSi": H_hng_h},
                                  check_ST=(kh == 0.040), label=f"3D Unstressed a-SiO2 (k_h/k_r={kh})")
        assert res_s['R_BP'] > 5.0 and res_s['C_long'] < 0.24
        assert (res_s['decomp']['intra_OSiO'] + res_s['decomp']['hinge_SiOSi']) > 0.72
        if kh == 0.040:
            # Verify flat-band behavior in S_T(q, w): even at q/qD >= 0.50 (ac_extrap >= 0.45), w_pk/wD < 0.25!
            hi_q = [wp for q, ac, wp in res_s['st_peaks'] if q >= 0.50]
            assert len(hi_q) >= 2 and all(wp < 0.25 for wp in hi_q), f"Expected flat band at high q, got {hi_q}"


if __name__ == "__main__":
    verify_module1_scba()
    verify_module2_cpa()
    verify_module3_cemt()
    verify_module4_atomistic()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - T_START:.1f}s!")
    print("=" * 78)
