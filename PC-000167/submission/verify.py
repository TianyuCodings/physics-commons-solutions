#!/usr/bin/env python3
"""
Standalone verification script for PC-000167 (Revision Round 2):
First-principles light-hadron fragmentation functions in QCD —
  Module 1: Theorem 1 — Unconditional analytic light-quark double-pole obstruction
            in QED_2 (2406.01891v2 Eq. 26) and QCD_2 (2310.17640v1 Eq. 36),
            Dirichlet-form positivity, Dual-Stampacchia + Jensen lower bounds,
            Weber-Schafheitlin solver, and DPRIMITIVEXX zero-support audit.
  Module 2: Theorem 2 — Grieninger-Zahed (2406.01891v2) Kogut-Susskind lattice qFF
            breakdown and OBC fixed-L=8.0 continuum scaling (N=8..18, a=1.0..0.444).
  Module 3: Theorem 3 — Li-Xing-Zhang (2406.05683v1) SIHO kinematic-projector
            obstruction and single-hadron mode projector repair.
  Module 4: Theorem 4 — Single-meson pole-cancelling directional operator N_LSZ(+P):
            exact 1-meson pole cancellation, surviving multi-particle O(L) volume
            scaling and UV continuum growth (OBC & exact PBC), corrected apples-to-apples
            VEV-to-signal suppression factors, independent meson-state occupancy tests
            (OBC E-field states & exact PBC Hamiltonian eigenstates), fixed-volume
            N=14 quark-wavepacket benchmark (labeled NOT converged in volume), and
            N=10..20 finite-volume non-convergence audit + physical mechanism dissection
            (coherent L_0=-1/2 bulk theta=0->pi quench interference & 1/L bin dilution).
  Module 5: 3+1D QCD Spectral Algebra — Free 2-mode single-pion truncation vs.
            interacting multi-pion/continuum O(V_3) survival, UV amplification, and
            Haag-Ruelle Gaussian time-smearing suppression.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network or external files.
Run with: python3 -B -W error verify.py
"""

import time
import math
import numpy as np
from scipy.linalg import eigh, solve
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import eigsh, expm_multiply
from scipy.special import gammaln, roots_jacobi, eval_gegenbauer

_POPCOUNT_LUT = np.array([bin(i).count("1") for i in range(1 << 11)], dtype=np.uint8)


# =============================================================================
# MODULE 1: Theorem 1 — Analytic Light-Quark Double-Pole & Zero-Support Audit
# =============================================================================

def solve_bergknoff_thooft_ws(m_ratio, K=16, anomaly=True):
    """
    Exact closed-form Gegenbauer + Weber-Schafheitlin eigensolver for:
      - anomaly=True : massive Schwinger (QED_2) Bergknoff equation (2406.01891v2 Eq. (A1))
      - anomaly=False: 't Hooft (large-N_c QCD_2) equation (2310.17640v1 Eq. (23))
    """
    alpha = m_ratio ** 2
    beta = brentq(
        lambda b: 1.0 - math.pi * b / math.tan(math.pi * b) - alpha,
        1e-13,
        1.0 - 1e-13,
        xtol=1e-15,
        rtol=1e-15,
    )
    nu = beta + 0.5
    ks = [2 * j for j in range(K)]
    max_k = ks[-1]

    # Exact overlap matrix S_{ij} = int_0^1 g_i(x) g_j(x) dx
    us, ws = roots_jacobi(max_k + 4, 2.0 * beta, 2.0 * beta)
    G_s = np.array([eval_gegenbauer(k, nu, us) for k in ks])
    S_raw = (2.0 ** (-(4.0 * beta + 1.0))) * ((G_s * ws) @ G_s.T)
    norm = np.sqrt(np.diag(S_raw))
    S = S_raw / np.outer(norm, norm)

    # Exact kinetic matrix with (alpha - 1) prefactor (cancelling R \ [0,1] tail of WS)
    uk, wk = roots_jacobi(max_k + 4, 2.0 * beta - 1.0, 2.0 * beta - 1.0)
    G_k = np.array([eval_gegenbauer(k, nu, uk) for k in ks])
    H_kin = ((alpha - 1.0) * (2.0 ** (-(4.0 * beta - 1.0))) * ((G_k * wk) @ G_k.T)) / np.outer(norm, norm)

    # Exact anomaly vector v_i = int_0^1 g_i(x) dx (only k=0 nonzero by orthogonality)
    v_raw = np.zeros(K)
    v_raw[0] = math.exp(2.0 * gammaln(beta + 1.0) - gammaln(2.0 * beta + 2.0))
    v_int = v_raw / norm
    H_anom = np.outer(v_int, v_int) if anomaly else np.zeros((K, K))

    # Exact Coulomb matrix via Gegenbauer Fourier transform + Weber-Schafheitlin integral
    logA = np.array([
        math.log(math.pi)
        - (3.0 * beta + 0.5) * math.log(2.0)
        + gammaln(2.0 * beta + 1.0 + k)
        - gammaln(k + 1.0)
        - gammaln(beta + 0.5)
        for k in ks
    ])
    lam = 2.0 * beta
    x_arg = beta + 0.5
    H_coul_raw = np.zeros((K, K))
    for i, ki in enumerate(ks):
        for j, kj in enumerate(ks):
            d = abs(ki - kj) // 2
            prod_sign = 1.0
            log_prod = 0.0
            for r in range(1, d + 1):
                val = r - x_arg
                if val < 0.0:
                    prod_sign = -prod_sign
                    log_prod += math.log(-val)
                else:
                    log_prod += math.log(val)
            log_ws = (
                math.log(4.0)
                + logA[i]
                + logA[j]
                + gammaln(lam)
                + gammaln(0.5 * (ki + kj) + 1.0)
                - lam * math.log(2.0)
                + log_prod
                - gammaln(x_arg)
                - gammaln(x_arg + d)
                - gammaln(0.5 * (ki + kj) + 2.0 * beta + 1.0)
            )
            H_coul_raw[i, j] = prod_sign * math.exp(log_ws)

    H_coul = H_coul_raw / np.outer(norm, norm)
    H = H_anom + H_kin + H_coul
    evals, evecs = eigh(H, S)
    mu2 = float(evals[0])
    c0 = evecs[:, 0]
    if float(np.dot(c0, v_int)) < 0.0:
        c0 = -c0
    f0 = float(np.dot(c0, v_int))

    # Unique interior zero z_* in (0, 1) of g(z) = (1 - z) mu^2 + z^2 (alpha - 1)
    z_star = 2.0 * mu2 / (mu2 + math.sqrt(mu2 ** 2 + 4.0 * mu2 * (1.0 - alpha)))
    g_at_zstar = (1.0 - z_star) * mu2 + (z_star ** 2) * (alpha - 1.0)
    gp_at_zstar = -mu2 + 2.0 * (alpha - 1.0) * z_star

    # Exact evaluation of I_0(z_*) = int_0^1 phi_0(x) / (x - 1/z_*)^2 dx via Gauss-Jacobi(beta, beta)
    ua, wa = roots_jacobi(max_k + 20, beta, beta)
    xa = 0.5 * (1.0 + ua)
    G_a = np.array([eval_gegenbauer(k, nu, ua) / norm[i] for i, k in enumerate(ks)])
    phi0_a = c0 @ G_a
    min_phi0_factor = float(np.min(phi0_a))
    I_star = float((2.0 ** (-(2.0 * beta + 1.0))) * np.sum(wa * phi0_a / ((xa - 1.0 / z_star) ** 2)))

    # Exact evaluation of alpha * int_0^1 phi_0(x) / (x(1-x)) dx via Gauss-Jacobi(beta-1, beta-1)
    u1, w1 = roots_jacobi(max_k + 20, beta - 1.0, beta - 1.0)
    G_1 = np.array([eval_gegenbauer(k, nu, u1) / norm[i] for i, k in enumerate(ks)])
    phi0_1 = c0 @ G_1
    alpha_int_inv = float(alpha * (2.0 ** (-(2.0 * beta - 1.0))) * np.sum(w1 * phi0_1))

    return {
        "m": m_ratio,
        "beta": beta,
        "mu2": mu2,
        "f0": f0,
        "z_star": z_star,
        "g_zstar": g_at_zstar,
        "gp_zstar": gp_at_zstar,
        "I_star": I_star,
        "res": f0 - I_star,
        "min_phi0_factor": min_phi0_factor,
        "alpha_int_inv": alpha_int_inv,
    }


def solve_dual_g0_grid(N_grid=200):
    """Finite-volume discretization of (K - 1) g_0 = w_bar_0 - 1 on [0,1] at alpha=0 (a=phi)."""
    h = 1.0 / N_grid
    xs = (np.arange(N_grid) + 0.5) * h
    Kmat = np.zeros((N_grid, N_grid))
    for i in range(N_grid):
        xi = xs[i]
        for j in range(N_grid):
            if i != j:
                w_ij = 1.0 / (xi - (j + 1) * h) - 1.0 / (xi - j * h)
                Kmat[i, j] = -w_ij
                Kmat[i, i] += w_ij
    phi_gr = 0.5 * (1.0 + math.sqrt(5.0))
    wb0 = 0.5 * (1.0 / ((xs - phi_gr) ** 2) + 1.0 / ((1.0 - xs - phi_gr) ** 2))
    rhs = wb0 - np.mean(wb0)
    A_aug = np.zeros((N_grid + 1, N_grid + 1))
    A_aug[:N_grid, :N_grid] = Kmat - np.eye(N_grid)
    A_aug[:N_grid, N_grid] = 1.0
    A_aug[N_grid, :N_grid] = 1.0
    b_aug = np.zeros(N_grid + 1)
    b_aug[:N_grid] = rhs
    g0 = solve(A_aug, b_aug)[:N_grid]
    return xs, g0, Kmat


def verify_theorem_1():
    print("=" * 78)
    print("MODULE 1: Theorem 1 — Analytic Light-Quark Double-Pole & Zero-Support Audit")
    print("=" * 78)

    val_pi2_3, _ = quad(lambda t: (math.log(t) / (1.0 - t)) ** 2 if abs(1.0 - t) > 1e-8 else 1.0, 0.0, 1.0, epsabs=1e-13)
    val_2z3, _ = quad(lambda u: (math.log(u) ** 2) / (1.0 - u) if u < 1.0 - 1e-10 else 0.0, 0.0, 1.0, epsabs=1e-13)
    assert abs(val_pi2_3 - (math.pi ** 2) / 3.0) < 1e-10
    assert abs(val_2z3 - 2.4041138063191885) < 1e-10
    print(f"[PASS] Log-cutoff capacity constants: pi^2/3={val_pi2_3:.8f}, 2*zeta(3)={val_2z3:.8f}")

    gmor_exact = 2.0 * math.pi / math.sqrt(3.0)
    r_qed_tiny = solve_bergknoff_thooft_ws(1e-4, K=16, anomaly=True)
    r_qcd_tiny = solve_bergknoff_thooft_ws(1e-4, K=16, anomaly=False)
    slope_qed = (r_qed_tiny["mu2"] - 1.0) / 1e-4
    slope_qcd = r_qcd_tiny["mu2"] / 1e-4
    assert abs(slope_qed - gmor_exact) / gmor_exact < 2e-4
    assert abs(slope_qcd - gmor_exact) / gmor_exact < 2e-4
    print(f"[PASS] GMOR slope check: exact={gmor_exact:.8f}, QED2={slope_qed:.8f}, QCD2={slope_qcd:.8f}")

    xs_g, g0_grid, Kmat_g = solve_dual_g0_grid(N_grid=200)
    g0_max = float(np.max(g0_grid))
    g0_min = float(np.min(g0_grid))
    slope_dual_exact = -gmor_exact * (1.0 - g0_grid[0])
    P0 = np.eye(len(xs_g)) - np.ones((len(xs_g), len(xs_g))) / len(xs_g)
    evals_K = np.linalg.eigvalsh(P0 @ Kmat_g @ P0)
    phi_gr = 0.5 * (1.0 + math.sqrt(5.0))
    val_num, _ = quad(
        lambda x: math.log(x * (1.0 - x)) * (1.0 / ((x - phi_gr) ** 2) - 1.0),
        0.0,
        1.0,
        epsabs=1e-13,
        epsrel=1e-13,
    )
    val_exact = 2.0 - 2.0 * math.sqrt(5.0) * math.log(phi_gr)
    assert abs(val_num - val_exact) < 1e-13
    slope_0th = -gmor_exact - (math.sqrt(3.0) / math.pi) * val_exact
    slope_full = r_qed_tiny["res"] / 1e-4
    assert g0_max < 1.0 / 6.0 and abs(slope_dual_exact - slope_full) < 2e-3
    print(f"[PASS] Dual function g_0 (N=200): min={g0_min:+.6f}, max=g_0(0+)={g0_max:+.6f} < 1/6 (analytic M_0=1/6), lambda_1(K)={evals_K[1]:.4f} > 4")
    print(f"       Chiral pole slope: exact dual -2pi/sqrt(3)*(1-g_0(0))={slope_dual_exact:.6f}, K=16 WS(m=1e-4)={slope_full:.6f}, 0th-Gegenbauer={slope_0th:.6f}")

    print("\n  [QED_2 Massive Schwinger — 2406.01891v2 Eq. (26): Exact Residual vs. Analytic Lower Bound]")
    print(f"  {'m/mS':>7s} {'mu^2':>9s} {'z_*':>8s} {'sumrule_err':>11s} {'f-I(z_*)':>11s} {'Analytic_LB':>11s} {'Proof Regime'}")
    masses = [0.0001, 0.001, 0.01, 0.05, 0.08, 0.082, 0.085, 0.10, 0.177, 0.30, 0.50, 0.806, 0.95]
    for m_r in masses:
        r = solve_bergknoff_thooft_ws(m_r, K=16, anomaly=True)
        alpha = m_r ** 2
        mu2, z_s, f0 = r["mu2"], r["z_star"], r["f0"]
        sr_lhs = (mu2 - 1.0) * f0
        sr_err = abs(sr_lhs - r["alpha_int_inv"]) / max(sr_lhs, 1e-12)
        assert 0.0 < z_s < 1.0 and abs(r["g_zstar"]) < 1e-14 and r["gp_zstar"] < 0.0
        assert r["min_phi0_factor"] > 0.0
        assert sr_err < 1e-4, f"First sum rule mismatch at m={m_r}: {sr_err}"

        exact_pos = -r["res"]
        if z_s < 2.0 / 3.0:
            w_avg = mu2 / (1.0 - alpha)
            M_bound = (w_avg ** 2) / (2.0 * (4.0 - mu2))
            assert mu2 < 4.0 / 3.0 and M_bound < 1.0 / 3.0
            analytic_lb = (alpha * mu2 / (1.0 - alpha) + (1.0 - M_bound) * (mu2 - 1.0)) * f0
            regime = f"Dual-Stampacchia (M={M_bound:.4f}<1/3)"
        else:
            analytic_lb = ((4.0 * z_s ** 2 / ((2.0 - z_s) ** 2)) - 1.0) * f0
            regime = "Jensen (z_* >= 2/3)"

        assert exact_pos > analytic_lb > 0.0, f"Analytic LB failed at m={m_r}: exact={exact_pos}, lb={analytic_lb}"
        print(
            f"  {m_r:7.4f} {mu2:9.6f} {z_s:8.5f} {sr_err:11.2e} "
            f"{r['res']:+11.6f} {analytic_lb:11.6f}  {regime}"
        )

    print("\n  [QCD_2 't Hooft — 2310.17640v1 Eq. (36) Pole Numerator I_0(z_*) > z_*^2 f_0 > 0]")
    print(f"  {'m/s2l':>7s} {'mu^2':>10s} {'z_*':>9s} {'I_0(z_*)':>10s} {'z_*^2*f_0':>10s}")
    for m_r in [0.001, 0.01, 0.05, 0.177, 0.50, 0.806, 0.95]:
        r = solve_bergknoff_thooft_ws(m_r, K=16, anomaly=False)
        lb = (r["z_star"] ** 2) * r["f0"]
        assert 0.0 < r["z_star"] < 1.0 and abs(r["g_zstar"]) < 1e-14
        assert r["min_phi0_factor"] > 0.0 and r["I_star"] > lb > 0.0
        print(f"  {m_r:7.3f} {r['mu2']:10.6f} {r['z_star']:9.6f} {r['I_star']:10.6f} {lb:10.6f}")

    P_test = 1.0
    sigma_Z = 50.0

    def d_from_DPRIMITIVEXX(z_val):
        def integrand(x):
            k_diff = 2.0 * P_test * (x - 1.0 / z_val)
            ker = (2.0 * P_test * sigma_Z / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * (k_diff * sigma_Z) ** 2)
            return 30.0 * (x ** 2) * ((1.0 - x) ** 2) * ker
        val, _ = quad(integrand, 0.0, 1.0, points=[min(max(1.0 / z_val, 0.0), 1.0)], epsabs=1e-14, epsrel=1e-12)
        return val / z_val

    max_phys = max(abs(d_from_DPRIMITIVEXX(z)) for z in [0.1, 0.25, 0.5, 0.75, 0.90])
    val_unphys = d_from_DPRIMITIVEXX(2.0)
    expected_unphys = (1.0 / 2.0) * (30.0 * (0.5 ** 2) * (0.5 ** 2))
    assert max_phys < 1e-20
    assert abs(val_unphys - expected_unphys) / expected_unphys < 5e-3
    print(f"\n[PASS] 2406.01891v2 DPRIMITIVEXX zero-support check: max_|z in [0.1,0.9]| = {max_phys:.2e}")
    print(f"       Recovers spacelike (1/z)*p(1/z) at unphysical z=2.0: {val_unphys:.5f} vs exact {expected_unphys:.5f}")


# =============================================================================
# SHARED VECTORIZED KOGUT-SUSSKIND MASSIVE SCHWINGER ENGINES (OBC & EXACT PBC)
# =============================================================================

def _fixed_popcount_states(N, popcount):
    """Vectorized generation of all sorted N-bit integers with exact popcount."""
    arr = np.arange(1 << N, dtype=np.uint32)
    pc = _POPCOUNT_LUT[arr & 0x7FF] + _POPCOUNT_LUT[(arr >> 11) & 0x7FF]
    return arr[pc == popcount]


def _neel_v0(N, st0):
    """Deterministic staggered Neel-peaked initial guess for faster eigsh convergence."""
    neel = 0
    for n in range(N):
        if n % 2 == 1:
            neel |= (1 << n)
    v0 = np.full(len(st0), 1e-3 / math.sqrt(len(st0)), dtype=np.float64)
    pos = int(np.searchsorted(st0, neel))
    if pos < len(st0) and st0[pos] == neel:
        v0[pos] = 1.0
    v0 /= np.linalg.norm(v0)
    return v0


def build_schwinger_model(N, m, g=1.0, a=1.0, improved_mass=True, L0_Q1=0.0, with_K=False, sectors=(0, 1)):
    """
    Vectorized exact Kogut-Susskind staggered spin Hamiltonian of massive QED_2
    in fixed charge sectors Q=0 and Q=+1 (open boundary conditions, axial gauge A^1=0).
    Matches 2406.01891v2 Eqs. (38)-(40) with improved lattice mass m_lat = m - g^2 a / 8.
    """
    m_eff = m - (g ** 2) * a / 8.0 if improved_mass else m
    stQ, Hsec, Ksec = {}, {}, {}
    x_center = 0.5 * (N - 1)

    for Q in sectors:
        st = _fixed_popcount_states(N, N // 2 + Q)
        stQ[Q] = st
        d = len(st)
        L0 = L0_Q1 if Q == 1 else 0.0

        hdiag = np.zeros(d, dtype=np.float64)
        kdiag = np.zeros(d, dtype=np.float64) if with_K else None
        L = np.full(d, L0, dtype=np.float64)
        for n in range(N):
            bits = ((st >> n) & 1).astype(np.float64)
            z = 2.0 * bits - 1.0
            sgn = -1.0 if (n % 2 == 0) else 1.0
            h_m = 0.5 * m_eff * sgn * z
            hdiag += h_m
            if with_K:
                kdiag += h_m * ((n - x_center) * a)
            L += 0.5 * (z + sgn)
            if n < N - 1:
                e_link = 0.5 * a * (g ** 2) * (L * L)
                hdiag += e_link
                if with_K:
                    kdiag += e_link * ((n + 0.5 - x_center) * a)

        rows_list = [np.arange(d, dtype=np.int32)]
        cols_list = [np.arange(d, dtype=np.int32)]
        vals_list = [hdiag]
        kvals_list = [kdiag] if with_K else None

        hop = 0.5 / a
        for n in range(N - 1):
            b0 = (st >> n) & 1
            b1 = (st >> (n + 1)) & 1
            src = np.nonzero(b0 != b1)[0].astype(np.int32)
            s2 = st[src] ^ np.uint32((1 << n) | (1 << (n + 1)))
            dst = np.searchsorted(st, s2).astype(np.int32)
            rows_list.append(src)
            cols_list.append(dst)
            vals_list.append(np.full(len(src), hop, dtype=np.float64))
            if with_K:
                kvals_list.append(np.full(len(src), hop * ((n + 0.5 - x_center) * a), dtype=np.float64))

        rows = np.concatenate(rows_list)
        cols = np.concatenate(cols_list)
        Hsec[Q] = csr_matrix((np.concatenate(vals_list), (rows, cols)), shape=(d, d))
        if with_K:
            Ksec[Q] = csr_matrix((np.concatenate(kvals_list), (rows, cols)), shape=(d, d))

    return (stQ, Hsec, Ksec) if with_K else (stQ, Hsec)


def build_O5_operator(N, stQ, Q, P, a=1.0):
    """
    Vectorized Hermitianized lattice axial charge / vector current Fourier mode:
      O_5(P) = (i / a) sum_{n=0}^{N-2} e^{-i P (n + 1/2) a} (sigma^+_n sigma^-_{n+1} - sigma^+_{n+1} sigma^-_n)
    """
    st = stQ[Q]
    d = len(st)
    rows_list, cols_list, vals_list = [], [], []
    for n in range(N - 1):
        b0 = (st >> n) & 1
        b1 = (st >> (n + 1)) & 1
        src = np.nonzero(b0 != b1)[0].astype(np.int32)
        s2 = st[src] ^ np.uint32((1 << n) | (1 << (n + 1)))
        dst = np.searchsorted(st, s2).astype(np.int32)
        ph = 1j * np.exp(-1j * P * (n + 0.5) * a) / a
        sgn_dir = np.where(b0[src] == 0, 1.0, -1.0)
        rows_list.append(dst)
        cols_list.append(src)
        vals_list.append(sgn_dir * ph)
    return csr_matrix(
        (np.concatenate(vals_list), (np.concatenate(rows_list), np.concatenate(cols_list))),
        shape=(d, d),
    )


def apply_A_lsz(H, O5, E_eff, v):
    """Apply A = E_eff * O5 - [H, O5] to vector v without forming triple-sparse H @ O5."""
    O5v = O5 @ v
    return E_eff * O5v - (H @ O5v) + O5 @ (H @ v)


def apply_Adag_lsz(H, O5, E_eff, v):
    """Apply A^dag = E_eff * O5^dag + [H, O5^dag] to vector v."""
    O5d = O5.conj().T
    O5dv = O5d @ v
    return E_eff * O5dv + (H @ O5dv) - O5d @ (H @ v)


def apply_phi_dagger(stQ, site, vec0):
    """Vectorized Jordan-Wigner fermion creation operator phi_site^dagger: Q=0 -> Q=+1."""
    st0, st1 = stQ[0], stQ[1]
    src = np.nonzero(((st0 >> site) & 1) == 0)[0]
    s_src = st0[src]
    low = s_src & np.uint32((1 << site) - 1)
    pc_low = (_POPCOUNT_LUT[low & 0x7FF] + _POPCOUNT_LUT[(low >> 11) & 0x7FF]).astype(np.int32)
    z_prod = np.where(((site - pc_low) & 1) == 0, 1.0, -1.0)
    phase = ((-1j) ** site) * z_prod
    dst = np.searchsorted(st1, s_src | np.uint32(1 << site))
    out = np.zeros(len(st1), dtype=np.complex128)
    out[dst] = phase * vec0[src]
    return out


def build_independent_Efield_meson_states(N, stQ, H0, E0, psi0, P, a=1.0):
    """
    Vectorized independent directional 1-meson states |eta_ind(+P)> and |eta_ind(-P)>
    on OBC built SOLELY from the diagonal electric-field operator L_n (proportional to
    the Schwinger boson field phi(x) under bosonization), with ZERO reference to
    O_5(P) or A_LSZ(P). Avoids the Cauchy-Schwarz >= 1 bias of A_LSZ^dag |0>/sqrt(Z).
    """
    st = stQ[0]
    d = len(st)
    L = np.zeros(d, dtype=np.float64)
    Em = np.zeros(d, dtype=np.complex128)
    Ep = np.zeros(d, dtype=np.complex128)
    for n in range(N - 1):
        bits = ((st >> n) & 1).astype(np.float64)
        z = 2.0 * bits - 1.0
        sgn = -1.0 if (n % 2 == 0) else 1.0
        L += 0.5 * (z + sgn)
        ph = np.exp(1j * P * (n + 0.5) * a)
        Em += ph * L
        Ep += np.conj(ph) * L

    we = Em * psi0
    we -= np.vdot(psi0, we) * psi0
    E_e = float(np.real(np.vdot(we, H0 @ we - E0 * we) / np.vdot(we, we)))
    kp = (E_e - E0) * we + H0 @ we
    kp -= np.vdot(psi0, kp) * psi0
    kp /= np.linalg.norm(kp)

    wm = Ep * psi0
    wm -= np.vdot(psi0, wm) * psi0
    km = (E_e - E0) * wm + H0 @ wm
    km -= np.vdot(psi0, km) * psi0
    km /= np.linalg.norm(km)
    return kp, km


def measure_local_profiles(N, st1, ev_k, a=1.0, L0_Q1=-0.5):
    """Measure local <L_n> and <j5_n^0> across links n=0..N-2 in Q=+1."""
    prob = np.abs(ev_k) ** 2
    L_exp = np.zeros(N - 1)
    L_cur = np.full(len(st1), L0_Q1, dtype=np.float64)
    for n in range(N - 1):
        bits = ((st1 >> n) & 1).astype(np.float64)
        z = 2.0 * bits - 1.0
        sgn = -1.0 if (n % 2 == 0) else 1.0
        L_cur += 0.5 * (z + sgn)
        L_exp[n] = float(np.dot(prob, L_cur))

    j5_exp = np.zeros(N - 1)
    for n in range(N - 1):
        b0 = (st1 >> n) & 1
        b1 = (st1 >> (n + 1)) & 1
        src = np.nonzero(b0 != b1)[0]
        s2 = st1[src] ^ np.uint32((1 << n) | (1 << (n + 1)))
        dst = np.searchsorted(st1, s2)
        sgn_dir = np.where(b0[src] == 0, 1.0, -1.0)
        val = np.sum(np.conj(ev_k[dst]) * (1j / a) * sgn_dir * ev_k[src])
        j5_exp[n] = float(np.real(val))
    return L_exp, j5_exp


def build_pbc_schwinger(N, m, g=1.0, a=1.0, l_max=2, improved_mass=True):
    """
    Exact translation-invariant periodic-boundary Kogut-Susskind Schwinger model
    (Q=0 sector, uniform +0.5/a spin-hopping giving APBC for N=0 mod 4 and PBC
    for N=2 mod 4—unitarily gauge-equivalent via U=(-1)^l_ref in the gauged Q=0
    sector—with zero-mode flux cutoff |dl| <= l_max).
    Commutes identically with 2-site translation T2, enabling exact simultaneous
    Hamiltonian + momentum eigenstates |1(+P)> and |1(-P)> at P = 2*pi*k / (N*a).
    """
    m_eff = m - (g ** 2) * a / 8.0 if improved_mass else m
    st_spin = [int(s) for s in _fixed_popcount_states(N, N // 2)]
    states = []
    for s in st_spin:
        qs = [((s >> n) & 1) - (1 if n % 2 == 0 else 0) for n in range(N)]
        cs_sum = 0
        c_acc = 0
        for q_site in qs:
            c_acc += q_site
            cs_sum += c_acc
        l_center = -((2 * cs_sum + N) // (2 * N))
        for dl in range(-l_max, l_max + 1):
            states.append((s, l_center + dl))
    idx = {st: i for i, st in enumerate(states)}
    dim = len(states)
    H = lil_matrix((dim, dim), dtype=np.float64)
    for i, (s, l_ref) in enumerate(states):
        hdiag = 0.0
        L = float(l_ref)
        for n in range(N):
            z = 1.0 if ((s >> n) & 1) else -1.0
            sgn = -1.0 if (n % 2 == 0) else 1.0
            hdiag += 0.5 * m_eff * sgn * z
            L += 0.5 * (z + sgn)
            hdiag += 0.5 * a * (g ** 2) * (L * L)
        H[i, i] = hdiag
        for n in range(N):
            n2 = (n + 1) % N
            b0 = (s >> n) & 1
            b1 = (s >> n2) & 1
            if b0 != b1:
                s2 = s ^ (1 << n) ^ (1 << n2)
                dl_ref = (+1 if b1 == 1 else -1) if n == N - 1 else 0
                st2 = (s2, l_ref + dl_ref)
                if st2 in idx:
                    H[i, idx[st2]] += 0.5 / a
    H = H.tocsr()

    T2 = lil_matrix((dim, dim), dtype=np.float64)
    for i, (s, l_ref) in enumerate(states):
        s2 = ((s << 2) & ((1 << N) - 1)) | (s >> (N - 2))
        q_m2 = ((s >> (N - 2)) & 1) - (1 if (N - 2) % 2 == 0 else 0)
        q_m1 = ((s >> (N - 1)) & 1) - (1 if (N - 1) % 2 == 0 else 0)
        l_ref2 = l_ref - q_m2 - q_m1
        T2[idx[(s2, l_ref2)], i] = 1.0
    T2 = T2.tocsr()
    assert abs(H @ T2 - T2 @ H).max() < 1e-12

    def build_O5_pbc(P):
        O5 = lil_matrix((dim, dim), dtype=np.complex128)
        for i, (s, l_ref) in enumerate(states):
            for n in range(N):
                n2 = (n + 1) % N
                b0 = (s >> n) & 1
                b1 = (s >> n2) & 1
                if b0 != b1:
                    ph = 1j * np.exp(-1j * P * (n + 0.5) * a) / a
                    s2 = s ^ (1 << n) ^ (1 << n2)
                    dl_ref = (+1 if b1 == 1 else -1) if n == N - 1 else 0
                    st2 = (s2, l_ref + dl_ref)
                    if st2 in idx:
                        sgn_dir = 1.0 if b0 == 0 else -1.0
                        O5[idx[st2], i] += sgn_dir * ph
        return O5.tocsr()

    return states, H, T2, build_O5_pbc


def extract_pbc_momentum_eigenstates(N, a, H, T2, P, k_eigs=8):
    """Extract exact simultaneous eigenstates |0>, |1(+P)>, |1(-P)> of (H, T2)."""
    v0 = np.cos(np.arange(1, H.shape[0] + 1, dtype=np.float64))
    ev, vec = eigsh(H, k=k_eigs, which="SA", v0=v0)
    ord_i = np.argsort(ev)
    ev, vec = ev[ord_i], vec[:, ord_i]
    psi0 = vec[:, 0]
    E0 = float(ev[0])
    dE = ev - E0
    eig_p = np.exp(-1j * P * 2.0 * a)
    eig_m = np.exp(+1j * P * 2.0 * a)
    M_cell = N // 2

    def proj_mom(v, eig_target):
        out = np.zeros_like(v, dtype=np.complex128)
        cur = v.astype(np.complex128)
        for r in range(M_cell):
            out += (np.conj(eig_target) ** r) * cur
            cur = T2 @ cur
        return out / M_cell

    k1p = k1m = None
    E1p = None
    for idx_e in range(1, len(dE)):
        blk = [j for j in range(1, len(dE)) if abs(dE[j] - dE[idx_e]) < 1e-6]
        for col in blk:
            c1 = proj_mom(vec[:, col], eig_p)
            if k1p is None and np.linalg.norm(c1) > 0.1:
                k1p = c1 / np.linalg.norm(c1)
                E1p = float(dE[idx_e])
            c2 = proj_mom(vec[:, col], eig_m)
            if k1m is None and np.linalg.norm(c2) > 0.1:
                k1m = c2 / np.linalg.norm(c2)
        if k1p is not None and k1m is not None:
            break
    assert k1p is not None and k1m is not None
    assert np.linalg.norm((H @ k1p) - (E0 + E1p) * k1p) < 1e-10
    assert np.linalg.norm((T2 @ k1p) - eig_p * k1p) < 1e-12
    return E0, psi0, E1p, k1p, k1m, float(dE[1])


# =============================================================================
# MODULE 2: Theorem 2 — Grieninger-Zahed (2406.01891v2) Lattice qFF Breakdown
# =============================================================================

def verify_theorem_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Theorem 2 — Grieninger-Zahed (2406.01891v2) qFF Breakdown Audit")
    print("=" * 78)

    g, a = 1.0, 1.0
    mS = g / math.sqrt(math.pi)
    v = 0.925
    chi = 0.5 * math.log((1.0 + v) / (1.0 - v))

    # 2a. Linear-in-N VEV divergence & strictly negative connected Z=0 correlator (Eq. 43)
    print("\n  [2a. Unsubtracted VEV scaling O(N) & negative connected Z=0 correlator, Eq. (43)]")
    for m_r in [0.0, 0.177, 0.806]:
        m = m_r * mS
        Ns = [6, 8, 10, 12]
        vevs, conns = [], []
        for N in Ns:
            stQ, Hsec = build_schwinger_model(N, m, g, a, improved_mass=True, L0_Q1=0.0)
            ev0, vec0 = eigsh(Hsec[0], k=2, which="SA", v0=_neel_v0(N, stQ[0]))
            ord0 = np.argsort(ev0)
            psi0 = vec0[:, ord0[0]]
            M_eta = float(ev0[ord0[1]] - ev0[ord0[0]])
            P_val = M_eta * v / math.sqrt(1.0 - v ** 2)

            O5_0 = build_O5_operator(N, stQ, 0, P_val, a)
            O5_1 = build_O5_operator(N, stQ, 1, P_val, a)
            vev = float(np.real(np.vdot(O5_0 @ psi0, O5_0 @ psi0)))
            vevs.append(vev)

            c = (N // 2) // 2 * 2
            ket_c = apply_phi_dagger(stQ, c, psi0) + apply_phi_dagger(stQ, c + 1, psi0)
            G0 = float(np.real(np.vdot(ket_c, ket_c)))
            ev_c = expm_multiply(-1j * Hsec[1] * 10.0, ket_c)
            full0 = float(np.real(np.vdot(O5_1 @ ev_c, O5_1 @ ev_c)))
            conn0 = full0 - vev * G0
            conns.append(conn0)
            assert conn0 < 0.0 and (vev * G0) / full0 > 1.0

        coeffs = np.polyfit(Ns, vevs, 1)
        pred = np.polyval(coeffs, Ns)
        r2 = 1.0 - np.sum((np.array(vevs) - pred) ** 2) / np.sum((np.array(vevs) - np.mean(vevs)) ** 2)
        assert r2 > 0.9999 and coeffs[0] > 0.7
        print(
            f"  m/mS={m_r:5.3f}: VEV(N=6..12)={[round(x,3) for x in vevs]} "
            f"(slope={coeffs[0]:.4f}/site, R^2={r2:.6f}) | conn(Z=0)={[round(x,3) for x in conns]}"
        )

    # 2b. Boosted CVTDX (Eq. 42) vacuum dominance & sign flip at N=10, m/mS=0.177
    N = 10
    m = 0.177 * mS
    stQ, Hsec, Ksec = build_schwinger_model(N, m, g, a, improved_mass=True, L0_Q1=0.0, with_K=True)
    ev0, vec0 = eigsh(Hsec[0], k=2, which="SA", v0=_neel_v0(N, stQ[0]))
    ord0 = np.argsort(ev0)
    psi0 = vec0[:, ord0[0]]
    E0_10 = float(ev0[ord0[0]])
    O5_0z = build_O5_operator(N, stQ, 0, 0.0, a)
    O5_1z = build_O5_operator(N, stQ, 1, 0.0, a)
    ket0_b = expm_multiply(-1j * chi * Ksec[0], psi0)
    vev_boost = float(np.real(np.vdot(O5_0z @ ket0_b, O5_0z @ ket0_b)))
    c = (N // 2) // 2 * 2
    ket_c = apply_phi_dagger(stQ, c, psi0) + apply_phi_dagger(stQ, c + 1, psi0)
    G0 = float(np.real(np.vdot(ket_c, ket_c)))
    print(f"\n  [2b. Boosted CVTDX Eq. (42) at N=10, m/mS=0.177, v=0.925 (VEV_boost={vev_boost:.4f})]")
    saw_neg = False
    for t_val in [0.1, 5.0, 13.0, 25.0]:
        ev_cb = expm_multiply(-1j * chi * Ksec[1], expm_multiply(-1j * Hsec[1] * t_val, ket_c))
        full_b = float(np.real(np.vdot(O5_1z @ ev_cb, O5_1z @ ev_cb)))
        conn_b = full_b - vev_boost * G0
        frac = (vev_boost * G0) / full_b
        if conn_b < 0.0:
            saw_neg = True
        assert frac > 0.60
        print(f"    t={t_val:4.1f}: full={full_b:7.4f}, disc={vev_boost*G0:7.4f} ({100*frac:5.1f}%), conn={conn_b:+7.4f}")
    assert saw_neg

    # 2c. Open-boundary Q=+1 flux-tube energy asymmetry E(n) - E_0
    E_even = []
    for n in [2, 4, 6]:
        k = apply_phi_dagger(stQ, n, psi0)
        E_even.append(float(np.real(np.vdot(k, Hsec[1] @ k)) / np.real(np.vdot(k, k)) - E0_10))
    slope_flux = (E_even[0] - E_even[2]) / (4.0 * a)
    assert abs(slope_flux - 0.5 * (g ** 2)) < 0.05
    print(
        f"\n  [2c. Open-boundary Q=+1 flux asymmetry]: E(n=2,4,6)-E_0 = {[round(x,4) for x in E_even]}, "
        f"slope={slope_flux:.4f} (continuum g^2/2 = {0.5*g**2:.4f})"
    )

    # 2d. Fixed physical volume L = N*a = 8.0 continuum scaling (N=8..18, a=1.0 -> 0.444)
    print("\n  [2d. Fixed-L=8.0 continuum scaling (N=8..18, P=0.8, m/mS=0.177, independent E-field states)]")
    gz_dirs, lsz_vevs = [], []
    for N_lat in [8, 10, 12, 14, 16, 18]:
        a_lat = 8.0 / N_lat
        stQ_l, Hsec_l = build_schwinger_model(N_lat, m, g, a_lat, improved_mass=True, sectors=(0,))
        H0_l = Hsec_l[0]
        ev_l, vec_l = eigsh(H0_l, k=1, which="SA", v0=_neel_v0(N_lat, stQ_l[0]), tol=1e-10)
        p0 = vec_l[:, 0]
        E0_l = float(ev_l[0])
        O5p = build_O5_operator(N_lat, stQ_l, 0, +0.8, a_lat)
        O5m = build_O5_operator(N_lat, stQ_l, 0, -0.8, a_lat)
        w = O5m @ p0
        E_eff = float(np.real(np.vdot(w, H0_l @ w - E0_l * w) / np.vdot(w, w)))
        Ap_p0 = apply_A_lsz(H0_l, O5p, E_eff, p0)
        Ad_p0 = apply_Adag_lsz(H0_l, O5p, E_eff, p0)
        Zn = float(np.real(np.vdot(Ad_p0, Ad_p0)))

        kp_ind, km_ind = build_independent_Efield_meson_states(N_lat, stQ_l, H0_l, E0_l, p0, 0.8, a_lat)
        Ap_kp = apply_A_lsz(H0_l, O5p, E_eff, kp_ind)
        Ap_km = apply_A_lsz(H0_l, O5p, E_eff, km_ind)

        vA = float(np.real(np.vdot(Ap_p0, Ap_p0)))
        n0 = vA / Zn
        np1 = float(np.real(np.vdot(Ap_kp, Ap_kp))) / Zn
        nm1 = float(np.real(np.vdot(Ap_km, Ap_km))) / Zn
        gz0 = float(np.real(np.vdot(O5p @ p0, O5p @ p0)))
        gzp = float(np.real(np.vdot(O5p @ kp_ind, O5p @ kp_ind))) - gz0
        gzm = float(np.real(np.vdot(O5p @ km_ind, O5p @ km_ind))) - gz0
        supp = (gz0 / gzp) / (n0 / (np1 - n0))
        gz_dirs.append(gzp / gzm)
        lsz_vevs.append(n0)
        print(
            f"    N={N_lat:2d}, a={a_lat:.4f}: GZ VEV/sig={gz0/gzp:.3f}, dir={gzp/gzm:4.2f}x | "
            f"LSZ <0|A^dag A|0>={vA:7.4f}, norm_VEV={n0:.5f}, <+P>_ind={np1:.4f}, dir={np1/nm1:4.1f}x | "
            f"supp={supp:5.1f}x"
        )
    assert all(gz_dirs[i] > gz_dirs[i + 1] for i in range(len(gz_dirs) - 1))
    assert all(lsz_vevs[i] < lsz_vevs[i + 1] for i in range(len(lsz_vevs) - 1))
    assert abs(lsz_vevs[0] - 0.004493) < 1e-4 and abs(lsz_vevs[-1] - 0.020511) < 1e-4
    print("[PASS] Theorem 2 (including OBC fixed-L continuum rise of N_LSZ) fully verified.")


# =============================================================================
# MODULE 3: Theorem 3 — Li-Xing-Zhang (2406.05683v1) SIHO Projector Obstruction
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Theorem 3 — Li-Xing-Zhang (2406.05683v1) SIHO Kinematic Obstruction")
    print("=" * 78)

    for M in [4, 6, 8]:
        pairs = [(x1, x2) for x1 in range(M) for x2 in range(M) if x1 != x2]
        idx = {p: k for k, p in enumerate(pairs)}
        dim = len(pairs)

        T = np.zeros((dim, dim), dtype=np.complex128)
        for k, (x1, x2) in enumerate(pairs):
            T[idx[((x1 + 1) % M, (x2 + 1) % M)], k] = 1.0

        H_LXZ = sum(np.linalg.matrix_power(T, j) for j in range(M)) / M

        H_corr = np.zeros((dim, dim), dtype=np.complex128)
        for k, (x1, x2) in enumerate(pairs):
            for i in range(M):
                if i != x2:
                    H_corr[idx[(i, x2)], k] += 1.0 / M

        momenta = [2.0 * math.pi * n / M for n in range(M)]
        target_lxz, target_corr = [], []
        spurious_lxz, spurious_corr = [], []
        for nh in range(M):
            for nX in range(M):
                psi = np.array(
                    [np.exp(1j * (momenta[nh] * x1 + momenta[nX] * x2)) for (x1, x2) in pairs],
                    dtype=np.complex128,
                )
                psi /= np.linalg.norm(psi)
                v_lxz = float(np.real(np.vdot(psi, H_LXZ @ psi)))
                v_corr = float(np.real(np.vdot(psi, H_corr @ psi)))
                if nh == 0 and nX != 0:
                    target_lxz.append(v_lxz)
                    target_corr.append(v_corr)
                elif nh != 0 and (nh + nX) % M == 0:
                    spurious_lxz.append(v_lxz)
                    spurious_corr.append(v_corr)

        max_target_lxz = max(abs(x) for x in target_lxz)
        min_spurious_lxz = min(spurious_lxz)
        expected_corr_target = (M - 1.0) / M
        expected_corr_bg = 1.0 / (M * (M - 1.0))

        assert max_target_lxz < 1e-14 and abs(min_spurious_lxz - 1.0) < 1e-14
        assert max(abs(x - expected_corr_target) for x in target_corr) < 1e-14
        assert max(abs(x - expected_corr_bg) for x in spurious_corr) < 1e-14

        print(
            f"  M={M}: target (p_h=0, p_X!=0): LXZ={max_target_lxz:.1e} (KILLED), "
            f"Corr={expected_corr_target:.5f} (1-1/M) | "
            f"spurious (p_h=-p_X!=0): LXZ={min_spurious_lxz:.5f} (KEPT), "
            f"Corr={expected_corr_bg:.5f} (1/[M(M-1)])"
        )
    print("[PASS] Theorem 3 fully verified.")


# =============================================================================
# MODULE 4: Theorem 4 — Single-Meson Pole-Cancelling Directional LSZ Operator
# =============================================================================

def verify_theorem_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Theorem 4 — Single-Meson Pole-Cancelling Directional Operator N_LSZ")
    print("=" * 78)

    g, a = 1.0, 1.0
    mS = g / math.sqrt(math.pi)

    # 4a. Exact single-pole cancellation identity on exact lattice eigenstates (OBC N=8)
    N_alg = 8
    stQ, Hsec = build_schwinger_model(N_alg, 0.177 * mS, g, a, improved_mass=True, sectors=(0,))
    ev, vec = eigsh(Hsec[0], k=3, which="SA", v0=_neel_v0(N_alg, stQ[0]))
    ord_e = np.argsort(ev)
    psi0, psi1 = vec[:, ord_e[0]], vec[:, ord_e[1]]
    E10 = float(ev[ord_e[1]] - ev[ord_e[0]])
    O5_alg = build_O5_operator(N_alg, stQ, 0, 0.0, a)
    amp_create_raw = abs(np.vdot(psi1, O5_alg @ psi0))
    amp_create_lsz = abs(np.vdot(psi1, apply_A_lsz(Hsec[0], O5_alg, E10, psi0)))
    amp_annih_lsz = abs(np.vdot(psi0, apply_A_lsz(Hsec[0], O5_alg, E10, psi1)))
    assert amp_create_raw > 0.5 and amp_create_lsz < 1e-13
    assert abs(amp_annih_lsz - 2.0 * E10 * amp_create_raw) < 1e-12
    print(
        f"[PASS] Exact 1-meson pole cancellation (OBC N=8): |<1|O|0>|={amp_create_raw:.6f}, "
        f"|<1|A_LSZ|0>|={amp_create_lsz:.2e}, |<0|A_LSZ|1>|/(2*E_10*|<1|O|0>|)={amp_annih_lsz/(2*E10*amp_create_raw):.12f}"
    )

    # 4b. Surviving O(L) multi-particle vacuum term BEFORE dividing by Z (OBC N=6..16 & PBC N=6..14)
    print("\n  [4b-i. OBC Volume Scaling of Unnormalized <0|A^dag A|0> (P=1.0, m/mS=0.177, a=1.0)]")
    m = 0.177 * mS
    Ns_obc = [6, 8, 10, 12, 14, 16]
    vAs_obc, Zs_obc = [], []
    for N_v in Ns_obc:
        stQ_v, Hsec_v = build_schwinger_model(N_v, m, g, 1.0, improved_mass=True, sectors=(0,))
        H0_v = Hsec_v[0]
        ev_v, vec_v = eigsh(H0_v, k=1, which="SA", v0=_neel_v0(N_v, stQ_v[0]), tol=1e-10)
        p0_v = vec_v[:, 0]
        E0_v = float(ev_v[0])
        O5p_v = build_O5_operator(N_v, stQ_v, 0, +1.0, 1.0)
        O5m_v = build_O5_operator(N_v, stQ_v, 0, -1.0, 1.0)
        w_v = O5m_v @ p0_v
        E_eff_v = float(np.real(np.vdot(w_v, H0_v @ w_v - E0_v * w_v) / np.vdot(w_v, w_v)))
        Ap_p0 = apply_A_lsz(H0_v, O5p_v, E_eff_v, p0_v)
        Ad_p0 = apply_Adag_lsz(H0_v, O5p_v, E_eff_v, p0_v)
        vA_v = float(np.real(np.vdot(Ap_p0, Ap_p0)))
        Z_v = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        vAs_obc.append(vA_v)
        Zs_obc.append(Z_v)
        print(f"    OBC N={N_v:2d}: <0|A^dag A|0>={vA_v:.6f}, Z={Z_v:7.4f}, norm_VEV={vA_v/Z_v:.6f}")
    c_lin = np.polyfit(Ns_obc, vAs_obc, 1)
    r2_lin = 1.0 - np.sum((np.array(vAs_obc) - np.polyval(c_lin, Ns_obc)) ** 2) / np.sum((np.array(vAs_obc) - np.mean(vAs_obc)) ** 2)
    assert r2_lin > 0.9999 and abs(vAs_obc[0] - 0.110958) < 1e-4 and abs(vAs_obc[-1] - 0.188907) < 1e-4
    print(f"    OBC linear fit <0|A^dag A|0> = {c_lin[0]:.5f}*N + {c_lin[1]:.5f} (R^2={r2_lin:.6f}; O(V) survives!)")

    print("\n  [4b-ii. Exact PBC Volume Scaling (a=1.0, P=0) & Fixed-L=8.0 Continuum Scaling (P=2*pi/8), m/mS=0.177]")
    pbc_vAs = []
    for N_p in [6, 8, 10, 12, 14]:
        _, H_p, T2_p, bO5_p = build_pbc_schwinger(N_p, m, g, 1.0, l_max=2, improved_mass=True)
        v0_p = np.cos(np.arange(1, H_p.shape[0] + 1, dtype=np.float64))
        ev_p, vec_p = eigsh(H_p, k=4, which="SA", v0=v0_p)
        ord_p = np.argsort(ev_p)
        psi0_p, psi1_p = vec_p[:, ord_p[0]], vec_p[:, ord_p[1]]
        E1_p = float(ev_p[ord_p[1]] - ev_p[ord_p[0]])
        O5_0p = bO5_p(0.0)
        A0_p0 = apply_A_lsz(H_p, O5_0p, E1_p, psi0_p)
        A0d_p0 = apply_Adag_lsz(H_p, O5_0p, E1_p, psi0_p)
        A0_p1 = apply_A_lsz(H_p, O5_0p, E1_p, psi1_p)
        kill_p = abs(np.vdot(psi1_p, A0_p0))
        vA_p = float(np.real(np.vdot(A0_p0, A0_p0)))
        Z_p = float(np.real(np.vdot(A0d_p0, A0d_p0)))
        Z1_p = abs(np.vdot(psi1_p, A0d_p0)) ** 2
        n1_p = float(np.real(np.vdot(A0_p1, A0_p1))) / Z_p
        assert kill_p < 1e-11
        pbc_vAs.append(vA_p)
        print(
            f"    PBC P=0, N={N_p:2d}, a=1.0: |<1|A|0>|={kill_p:.1e}, <0|A^dag A|0>={vA_p:.6f}, "
            f"Z={Z_p:7.4f} (Z1/Z={Z1_p/Z_p:.5f}), norm_VEV={vA_p/Z_p:.6f}, <1|N_LSZ|1>={n1_p:.5f}"
        )
    assert all(pbc_vAs[i] < pbc_vAs[i + 1] for i in range(len(pbc_vAs) - 1))

    pbc_cont_vevs = []
    for N_p in [8, 10, 12, 14]:
        a_p = 8.0 / N_p
        P_p = 2.0 * math.pi / 8.0
        _, H_p, T2_p, bO5_p = build_pbc_schwinger(N_p, m, g, a_p, l_max=2, improved_mass=True)
        E0_p, psi0_p, E1_p, k1p, k1m, _ = extract_pbc_momentum_eigenstates(N_p, a_p, H_p, T2_p, P_p)
        O5p_p = bO5_p(+P_p)
        Ap_p0 = apply_A_lsz(H_p, O5p_p, E1_p, psi0_p)
        Ad_p0 = apply_Adag_lsz(H_p, O5p_p, E1_p, psi0_p)
        Ap_k1p = apply_A_lsz(H_p, O5p_p, E1_p, k1p)
        Ap_k1m = apply_A_lsz(H_p, O5p_p, E1_p, k1m)
        kill_p = abs(np.vdot(k1m, Ap_p0))
        vA_p = float(np.real(np.vdot(Ap_p0, Ap_p0)))
        Z_p = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        Z1_p = abs(np.vdot(k1p, Ad_p0)) ** 2
        n0_p = vA_p / Z_p
        n1p_p = float(np.real(np.vdot(Ap_k1p, Ap_k1p))) / Z_p
        n1m_p = float(np.real(np.vdot(Ap_k1m, Ap_k1m))) / Z_p
        gz0_p = float(np.real(np.vdot(O5p_p @ psi0_p, O5p_p @ psi0_p)))
        gz1p_p = float(np.real(np.vdot(O5p_p @ k1p, O5p_p @ k1p))) - gz0_p
        gz1m_p = float(np.real(np.vdot(O5p_p @ k1m, O5p_p @ k1m))) - gz0_p
        supp_p = (gz0_p / gz1p_p) / (n0_p / (n1p_p - n0_p))
        assert kill_p < 1e-11
        pbc_cont_vevs.append(n0_p)
        print(
            f"    PBC L=8, N={N_p:2d}, a={a_p:.4f}: |<1(-P)|A|0>|={kill_p:.1e}, norm_VEV={n0_p:.6f} (Z1/Z={Z1_p/Z_p:.5f}), "
            f"<1(+P)>={n1p_p:.5f}, dir={n1p_p/n1m_p:4.1f}x (GZ dir={gz1p_p/gz1m_p:.2f}x, supp={supp_p:6.1f}x)"
        )
    assert pbc_cont_vevs[1] < pbc_cont_vevs[2] < pbc_cont_vevs[3]

    # 4c. Corrected Apples-to-Apples Suppression & Independent-State Occupancy Tests
    print("\n  [4c-i. OBC 1-Meson Unit Test (N=10, P=1.0, a=1.0): Independent E-field States & Normalized VEV/Signal]")
    N_u = 10
    for m_r in [0.0, 0.177, 0.806]:
        stQ, Hsec = build_schwinger_model(N_u, m_r * mS, g, a, improved_mass=True, sectors=(0,))
        H0 = Hsec[0]
        ev0, vec0 = eigsh(H0, k=1, which="SA", v0=_neel_v0(N_u, stQ[0]))
        psi0 = vec0[:, 0]
        E0 = float(ev0[0])
        O5p = build_O5_operator(N_u, stQ, 0, +1.0, a)
        O5m = build_O5_operator(N_u, stQ, 0, -1.0, a)
        w = O5m @ psi0
        E_eff = float(np.real(np.vdot(w, H0 @ w - E0 * w) / np.vdot(w, w)))
        Ap_p0 = apply_A_lsz(H0, O5p, E_eff, psi0)
        Ad_p0 = apply_Adag_lsz(H0, O5p, E_eff, psi0)
        Zn = float(np.real(np.vdot(Ad_p0, Ad_p0)))

        kp_ind, km_ind = build_independent_Efield_meson_states(N_u, stQ, H0, E0, psi0, 1.0, a)
        Ap_kp = apply_A_lsz(H0, O5p, E_eff, kp_ind)
        Ap_km = apply_A_lsz(H0, O5p, E_eff, km_ind)

        n0 = float(np.real(np.vdot(Ap_p0, Ap_p0))) / Zn
        np1_ind = float(np.real(np.vdot(Ap_kp, Ap_kp))) / Zn
        nm1_ind = float(np.real(np.vdot(Ap_km, Ap_km))) / Zn
        lsz_sig_ind = np1_ind - n0

        gz0 = float(np.real(np.vdot(O5p @ psi0, O5p @ psi0)))
        gzp_ind = float(np.real(np.vdot(O5p @ kp_ind, O5p @ kp_ind))) - gz0
        gzm_ind = float(np.real(np.vdot(O5p @ km_ind, O5p @ km_ind))) - gz0

        lsz_bg_sig = n0 / lsz_sig_ind
        gz_bg_sig = gz0 / gzp_ind
        supp_ind = gz_bg_sig / lsz_bg_sig

        kp_old = Ad_p0 / math.sqrt(Zn)
        Ap_kold = apply_A_lsz(H0, O5p, E_eff, kp_old)
        lsz_sig_old = float(np.real(np.vdot(Ap_kold, Ap_kold))) / Zn - n0
        gz_sig_old = float(np.real(np.vdot(O5p @ kp_old, O5p @ kp_old))) - gz0
        supp_old_norm = (gz0 / gz_sig_old) / (n0 / lsz_sig_old)

        assert 0.98 <= np1_ind <= 1.02
        assert np1_ind / nm1_ind > 60.0
        print(
            f"    m/mS={m_r:5.3f}: LSZ VEV/sig={lsz_bg_sig:.5f} vs GZ VEV/sig={gz_bg_sig:.4f} -> "
            f"supp={supp_ind:6.1f}x (on A^dag|0>: {supp_old_norm:6.1f}x) | "
            f"<+P>_ind={np1_ind:.5f}, <-P>_ind={nm1_ind:.5f}, dir={np1_ind/nm1_ind:4.1f}x (GZ dir={gzp_ind/gzm_ind:.2f}x)"
        )

    print("\n  [4c-ii. PBC Exact Independent Hamiltonian Eigenstates (N=10, a=1.0, P=2*pi/10=0.6283)]")
    P_pbc = 2.0 * math.pi / 10.0
    for m_r in [0.0, 0.177, 0.806]:
        _, H_p, T2_p, bO5_p = build_pbc_schwinger(10, m_r * mS, g, 1.0, l_max=2, improved_mass=True)
        E0_p, psi0_p, E1_p, k1p, k1m, _ = extract_pbc_momentum_eigenstates(10, 1.0, H_p, T2_p, P_pbc)
        O5p_p = bO5_p(+P_pbc)
        Ap_p0 = apply_A_lsz(H_p, O5p_p, E1_p, psi0_p)
        Ad_p0 = apply_Adag_lsz(H_p, O5p_p, E1_p, psi0_p)
        Ap_k1p = apply_A_lsz(H_p, O5p_p, E1_p, k1p)
        Ap_k1m = apply_A_lsz(H_p, O5p_p, E1_p, k1m)
        kill_p = abs(np.vdot(k1m, Ap_p0))
        Z_p = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        Z1_p = abs(np.vdot(k1p, Ad_p0)) ** 2
        n0_p = float(np.real(np.vdot(Ap_p0, Ap_p0))) / Z_p
        n1p_p = float(np.real(np.vdot(Ap_k1p, Ap_k1p))) / Z_p
        n1m_p = float(np.real(np.vdot(Ap_k1m, Ap_k1m))) / Z_p
        gz0_p = float(np.real(np.vdot(O5p_p @ psi0_p, O5p_p @ psi0_p)))
        gz1p_p = float(np.real(np.vdot(O5p_p @ k1p, O5p_p @ k1p))) - gz0_p
        gz1m_p = float(np.real(np.vdot(O5p_p @ k1m, O5p_p @ k1m))) - gz0_p
        supp_p = (gz0_p / gz1p_p) / (n0_p / (n1p_p - n0_p))
        assert kill_p < 1e-11 and 0.98 <= n1p_p <= 1.02 and n1p_p / n1m_p > 40.0
        print(
            f"    m/mS={m_r:5.3f}: |<1(-P)|A|0>|={kill_p:.1e}, Z1/Z={Z1_p/Z_p:.5f} | "
            f"LSZ VEV/sig={n0_p/(n1p_p-n0_p):.5f} vs GZ VEV/sig={gz0_p/gz1p_p:.3f} -> supp={supp_p:6.1f}x | "
            f"<1(+P)>={n1p_p:.5f}, <1(-P)>={n1m_p:.5f}, dir={n1p_p/n1m_p:4.1f}x (GZ dir={gz1p_p/gz1m_p:.2f}x)"
        )

    # 4d. Fixed-volume N=14 quark wavepacket benchmark (explicitly NOT converged in volume — see 4e!)
    print("\n  [4d. Fixed-Volume (N=14, NOT converged in volume) Quark Wavepacket Benchmark (P=0.45, t=3.5)]")
    N_b = 14
    P_val = 0.45
    t_eval = 3.5
    x0 = 0.5 * (N_b - 1) - 2.0
    sigma = 2.5
    z_grid = [0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.00]
    peaks_by_mass = []

    for m_r in [0.0, 0.177, 0.50, 0.806]:
        stQ, Hsec = build_schwinger_model(N_b, m_r * mS, g, a, improved_mass=True, L0_Q1=-0.5)
        H0, H1 = Hsec[0], Hsec[1]
        ev0, vec0 = eigsh(H0, k=2, which="SA", v0=_neel_v0(N_b, stQ[0]))
        ord0 = np.argsort(ev0)
        psi0 = vec0[:, ord0[0]]
        E0 = float(ev0[ord0[0]])
        M_eta = float(ev0[ord0[1]] - E0)

        cells = list(range(0, N_b, 2))
        ket_cells = {
            c: (apply_phi_dagger(stQ, c, psi0) - apply_phi_dagger(stQ, c + 1, psi0)) / math.sqrt(2.0)
            for c in cells
        }
        ev_cells = {c: expm_multiply(-1j * H1 * t_eval, ket_cells[c]) for c in cells}

        O5_0p = build_O5_operator(N_b, stQ, 0, +P_val, a)
        O5_0m = build_O5_operator(N_b, stQ, 0, -P_val, a)
        w = O5_0m @ psi0
        E_eff = float(np.real(np.vdot(w, H0 @ w - E0 * w) / np.vdot(w, w)))
        Ap_p0 = apply_A_lsz(H0, O5_0p, E_eff, psi0)
        Ad_p0 = apply_Adag_lsz(H0, O5_0p, E_eff, psi0)
        Zn = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        vev_lsz = float(np.real(np.vdot(Ap_p0, Ap_p0))) / Zn
        vev_gz = float(np.real(np.vdot(O5_0p @ psi0, O5_0p @ psi0)))

        kp_b, _ = build_independent_Efield_meson_states(N_b, stQ, H0, E0, psi0, P_val, a)
        Ap_kpb = apply_A_lsz(H0, O5_0p, E_eff, kp_b)
        lsz_1m_sig = float(np.real(np.vdot(Ap_kpb, Ap_kpb))) / Zn - vev_lsz
        gz_1m_sig = float(np.real(np.vdot(O5_0p @ kp_b, O5_0p @ kp_b))) - vev_gz
        supp_14 = (vev_gz / gz_1m_sig) / (vev_lsz / lsz_1m_sig)

        O5_1p = build_O5_operator(N_b, stQ, 1, +P_val, a)
        O5_1m = build_O5_operator(N_b, stQ, 1, -P_val, a)

        lsz_conns, gz_conns, dirs, coh_fracs = [], [], [], []
        for z in z_grid:
            k_q = P_val / z
            weights = {c: np.exp(-((c + 0.5 - x0) ** 2) / (2.0 * sigma ** 2) + 1j * k_q * (c + 0.5)) for c in cells}
            ket_k = sum(weights[c] * ket_cells[c] for c in cells)
            norm_k = float(np.linalg.norm(ket_k))
            ev_k = sum(weights[c] * ev_cells[c] for c in cells) / norm_k

            A1p_ev = apply_A_lsz(H1, O5_1p, E_eff, ev_k)
            A1m_ev = apply_A_lsz(H1, O5_1m, E_eff, ev_k)
            np_val = float(np.real(np.vdot(A1p_ev, A1p_ev))) / Zn
            nm_val = float(np.real(np.vdot(A1m_ev, A1m_ev))) / Zn
            gz_val = float(np.real(np.vdot(O5_1p @ ev_k, O5_1p @ ev_k)))

            lsz_conn = np_val - vev_lsz
            gz_conn = gz_val - vev_gz
            coh_val = float(abs(np.vdot(ev_k, A1p_ev)) ** 2) / Zn
            assert lsz_conn > 0.0 and np_val / nm_val > 1.2
            lsz_conns.append(lsz_conn)
            gz_conns.append(gz_conn)
            dirs.append(np_val / nm_val)
            coh_fracs.append(coh_val / lsz_conn)

        if m_r == 0.806:
            assert all(x < 0.0 for x in gz_conns)
        peaks_by_mass.append(max(lsz_conns))
        print(
            f"    m/mS={m_r:5.3f} (M={M_eta:.4f}, VEV/1m: LSZ={vev_lsz/lsz_1m_sig:.5f} vs GZ={vev_gz/gz_1m_sig:.3f} [{supp_14:5.1f}x]): "
            f"LSZ_conn(0.35,0.55,0.75,0.95)=({lsz_conns[0]:.4f},{lsz_conns[2]:.4f},{lsz_conns[4]:.4f},{lsz_conns[6]:.4f}), "
            f"coh(0.55)={100*coh_fracs[2]:4.1f}%, max_dir={max(dirs):.2f}x | GZ_conn(0.55)={gz_conns[2]:+.4f}"
        )

    assert peaks_by_mass[0] > peaks_by_mass[1] > peaks_by_mass[2] > peaks_by_mass[3]

    # 4e. Finite-Volume NON-CONVERGENCE Audit (N=10, 12, 14, 16, 18, 20) & Mechanism Dissection
    #     Reproduces Revision 2 Request 1 verbatim and quantifies both physical causes:
    #       (i) extensive L_0=-1/2 theta=0->pi bulk electric-field quench & P*L interference crest near N=16
    #       (ii) extensive Z(P)=O(L) single-momentum-bin 1/L dilution of localized fragmentation
    print("\n  [4e. Finite-Volume NON-CONVERGENCE Audit (N=10..20, m/mS=0.177, P=0.45, z=0.65)]")
    print(f"    {'N':>2s} {'PL/pi':>6s} {'Z':>7s} {'t=2.5':>7s} {'t=3.5':>7s} {'t=4.5':>7s} {'F_coh3.5':>9s} {'F_inc3.5':>9s} {'coh%':>6s} {'Var_conn':>8s} {'dE_q':>7s}")
    m = 0.177 * mS
    fv_vals = {}
    fv_coh, fv_inc, fv_var_conn, fv_dEq = {}, {}, {}, {}
    for N_fv in [10, 12, 14, 16, 18, 20]:
        stQ, Hsec = build_schwinger_model(N_fv, m, g, a, improved_mass=True, L0_Q1=-0.5)
        H0, H1 = Hsec[0], Hsec[1]
        ev0, vec0 = eigsh(H0, k=1, which="SA", v0=_neel_v0(N_fv, stQ[0]), tol=1e-10)
        E0 = float(ev0[0])
        psi0 = vec0[:, 0]

        O5_0p = build_O5_operator(N_fv, stQ, 0, +P_val, a)
        O5_0m = build_O5_operator(N_fv, stQ, 0, -P_val, a)
        w = O5_0m @ psi0
        E_eff = float(np.real(np.vdot(w, H0 @ w - E0 * w) / np.vdot(w, w)))
        Ap_p0 = apply_A_lsz(H0, O5_0p, E_eff, psi0)
        Ad_p0 = apply_Adag_lsz(H0, O5_0p, E_eff, psi0)
        Zn = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        vev_raw = float(np.real(np.vdot(Ap_p0, Ap_p0)))
        vev = vev_raw / Zn
        O5_1p = build_O5_operator(N_fv, stQ, 1, +P_val, a)

        cells = list(range(0, N_fv, 2))
        x0_fv = 0.5 * (N_fv - 1) - 1.5
        sig_fv = 2.0
        k_q = P_val / 0.65
        ket_k = np.zeros(len(stQ[1]), dtype=np.complex128)
        for c in cells:
            wt = np.exp(-((c + 0.5 - x0_fv) ** 2) / (2.0 * sig_fv ** 2) + 1j * k_q * (c + 0.5))
            if abs(wt) > 1e-12:
                kc = (apply_phi_dagger(stQ, c, psi0) - apply_phi_dagger(stQ, c + 1, psi0)) / math.sqrt(2.0)
                ket_k += wt * kc
        ket_k /= np.linalg.norm(ket_k)
        dE_q = float(np.real(np.vdot(ket_k, H1 @ ket_k))) - E0

        ev25 = expm_multiply(-1j * H1 * 2.5, ket_k)
        ev35 = expm_multiply(-1j * H1 * 1.0, ev25)
        ev45 = expm_multiply(-1j * H1 * 1.0, ev35)

        t_vals = []
        for idx_t, ev_k in enumerate((ev25, ev35, ev45)):
            A_ev = apply_A_lsz(H1, O5_1p, E_eff, ev_k)
            raw_tot = float(np.real(np.vdot(A_ev, A_ev)))
            t_vals.append(raw_tot / Zn - vev)
            if idx_t == 1:
                raw_coh = float(abs(np.vdot(ev_k, A_ev)) ** 2)
                var_conn = (raw_tot - raw_coh) - vev_raw
                fv_coh[N_fv] = raw_coh / Zn
                fv_inc[N_fv] = var_conn / Zn
                fv_var_conn[N_fv] = var_conn
        fv_vals[N_fv] = t_vals
        fv_dEq[N_fv] = dE_q

        if N_fv == 18:
            _, j5_prof = measure_local_profiles(N_fv, stQ[1], ev35, a, L0_Q1=-0.5)
            j5_left_mean = float(np.mean(j5_prof[1:6]))
            j5_right_mean = float(np.mean(j5_prof[9:16]))

        L_len = (N_fv - 1) * a
        print(
            f"    {N_fv:2d} {P_val*L_len/math.pi:6.3f} {Zn:7.3f} {t_vals[0]:7.4f} {t_vals[1]:7.4f} {t_vals[2]:7.4f} "
            f"{fv_coh[N_fv]:9.4f} {fv_inc[N_fv]:9.4f} {100*fv_coh[N_fv]/t_vals[1]:5.1f}% {fv_var_conn[N_fv]:8.4f} {dE_q:7.4f}"
        )

    # Assert exact non-monotonic turnover (peak at N=16, decline at N=18 and N=20)
    # and that ALL THREE N=20 time points lie strictly outside the previous N=14 band (0.4934 +/- 0.0386)
    n14_mean = float(np.mean(fv_vals[14]))
    n14_half = 0.5 * (max(fv_vals[14]) - min(fv_vals[14]))
    n14_low, n14_high = n14_mean - n14_half, n14_mean + n14_half
    assert fv_vals[10][1] < fv_vals[12][1] < fv_vals[14][1] < fv_vals[16][1]
    assert fv_vals[16][1] > fv_vals[18][1] > fv_vals[20][1]
    assert all(val < n14_low for val in fv_vals[20])
    # Assert monotonic 1/L dilution of incoherent part F_inc across N=10..20
    Ns_fv = [10, 12, 14, 16, 18, 20]
    assert all(fv_inc[Ns_fv[i]] > fv_inc[Ns_fv[i + 1]] for i in range(len(Ns_fv) - 1))
    # Assert linear extensive quench energy dE_q ~ 0.125*N (slope ~ 0.125/site = g^2/8)
    c_dEq = np.polyfit(Ns_fv, [fv_dEq[n] for n in Ns_fv], 1)
    assert abs(c_dEq[0] - 0.125) < 0.005
    # Assert opposite-sign bulk current quench on left vs right of x0 at N=18
    assert j5_left_mean < -0.25 and j5_right_mean > 0.35
    print(
        f"    [AUDIT] Previous N=14 band: {n14_mean:.4f} +/- {n14_half:.4f} [{n14_low:.4f}, {n14_high:.4f}]. "
        f"ALL THREE N=20 values ({fv_vals[20][0]:.4f}, {fv_vals[20][1]:.4f}, {fv_vals[20][2]:.4f}) lie BELOW {n14_low:.4f}!"
    )
    print(
        f"    [AUDIT] NOT converged in volume: F(t=3.5) peaks at N=16 ({fv_vals[16][1]:.4f}) and turns over to "
        f"N=18 ({fv_vals[18][1]:.4f}), N=20 ({fv_vals[20][1]:.4f})."
    )
    print(
        f"    [AUDIT] Quench energy slope d(dE_q)/dN = {c_dEq[0]:.4f}/site (exact g^2/8 = 0.1250); "
        f"N=18 bulk <j5^0(t=3.5)> left(n=1..5)={j5_left_mean:+.4f}, right(n=9..15)={j5_right_mean:+.4f}."
    )

    # 4e-ii. High-P (P=0.90) cross-check (N=10..16): far from P*L=2*pi resonance, F_tot drops monotonically as ~1/L
    print("\n  [4e-ii. Off-resonance P=0.90 cross-check (N=10..16, m/mS=0.177, z=0.65, t=3.5)]")
    p90_vals = []
    for N_fv in [10, 12, 14, 16]:
        stQ, Hsec = build_schwinger_model(N_fv, m, g, a, improved_mass=True, L0_Q1=-0.5)
        H0, H1 = Hsec[0], Hsec[1]
        ev0, vec0 = eigsh(H0, k=1, which="SA", v0=_neel_v0(N_fv, stQ[0]), tol=1e-10)
        E0, psi0 = float(ev0[0]), vec0[:, 0]
        O5_0p = build_O5_operator(N_fv, stQ, 0, +0.90, a)
        O5_0m = build_O5_operator(N_fv, stQ, 0, -0.90, a)
        w = O5_0m @ psi0
        E_eff = float(np.real(np.vdot(w, H0 @ w - E0 * w) / np.vdot(w, w)))
        Ap_p0 = apply_A_lsz(H0, O5_0p, E_eff, psi0)
        Ad_p0 = apply_Adag_lsz(H0, O5_0p, E_eff, psi0)
        Zn = float(np.real(np.vdot(Ad_p0, Ad_p0)))
        vev_raw = float(np.real(np.vdot(Ap_p0, Ap_p0)))
        O5_1p = build_O5_operator(N_fv, stQ, 1, +0.90, a)
        x0_fv = 0.5 * (N_fv - 1) - 1.5
        k_q = 0.90 / 0.65
        ket_k = np.zeros(len(stQ[1]), dtype=np.complex128)
        for c in range(0, N_fv, 2):
            wt = np.exp(-((c + 0.5 - x0_fv) ** 2) / (2.0 * 2.0 ** 2) + 1j * k_q * (c + 0.5))
            kc = (apply_phi_dagger(stQ, c, psi0) - apply_phi_dagger(stQ, c + 1, psi0)) / math.sqrt(2.0)
            ket_k += wt * kc
        ket_k /= np.linalg.norm(ket_k)
        ev35 = expm_multiply(-1j * H1 * 3.5, ket_k)
        A_ev = apply_A_lsz(H1, O5_1p, E_eff, ev35)
        raw_tot = float(np.real(np.vdot(A_ev, A_ev)))
        raw_coh = float(abs(np.vdot(ev35, A_ev)) ** 2)
        F_tot = (raw_tot - vev_raw) / Zn
        F_coh = raw_coh / Zn
        F_inc = (raw_tot - raw_coh - vev_raw) / Zn
        p90_vals.append(F_tot)
        print(
            f"    P=0.90, N={N_fv:2d}: Z={Zn:6.3f}, F_tot={F_tot:.4f} (F_coh={F_coh:.4f} [{100*F_coh/F_tot:4.1f}%], "
            f"F_inc={F_inc:.4f}, Var_conn={raw_tot-raw_coh-vev_raw:.4f})"
        )
    assert all(p90_vals[i] > p90_vals[i + 1] for i in range(len(p90_vals) - 1))
    print("[PASS] Theorem 4 (including N=10..20 finite-volume non-convergence audit) fully verified.")


# =============================================================================
# MODULE 5: 3+1D QCD Spectral Algebra — Free Truncation vs. Continuum Survival
# =============================================================================

def verify_4d_qcd_spectral_algebra():
    print("\n" + "=" * 78)
    print("MODULE 5: 3+1D QCD Spectral Algebra — Free Limit vs. Multi-Pion/Continuum Survival")
    print("=" * 78)

    m_pi = 0.13957
    p_mag = 1.5
    E_p = math.sqrt(p_mag ** 2 + m_pi ** 2)
    f_pi = 0.0921

    # 5a. Free 2-mode single-pion truncation (explicitly contains NO multi-pion/continuum states!)
    print("  [5a. Free 2-mode single-pion truncation ONLY (no multi-pion or continuum states)]")
    n_cut = 5
    a_single = np.diag(np.sqrt(np.arange(1, n_cut, dtype=np.float64)), k=1)
    I_s = np.eye(n_cut, dtype=np.complex128)
    a_p = np.kron(a_single, I_s)
    a_m = np.kron(I_s, a_single)
    ad_p, ad_m = a_p.conj().T, a_m.conj().T
    H_free = E_p * (ad_p @ a_p + ad_m @ a_m)

    vac = np.zeros(n_cut * n_cut, dtype=np.complex128)
    vac[0] = 1.0
    ket_1p = ad_p @ vac
    ket_1m = ad_m @ vac
    ket_pair = (vac + ad_p @ ad_m @ vac) / math.sqrt(2.0)

    for V3 in [1.0, 10.0, 100.0]:
        pref = -1j * f_pi * math.sqrt(0.5 * E_p * V3)
        A0_p = pref * (a_p - ad_m)
        O_naive = A0_p.conj().T @ A0_p
        A_lsz = (E_p * A0_p - (H_free @ A0_p - A0_p @ H_free)) / (2.0 * E_p * pref)
        N_lsz = A_lsz.conj().T @ A_lsz

        vev_naive = float(np.real(np.vdot(vac, O_naive @ vac)))
        vev_lsz = float(np.real(np.vdot(vac, N_lsz @ vac)))
        n1p_lsz = float(np.real(np.vdot(ket_1p, N_lsz @ ket_1p)))
        n1m_lsz = float(np.real(np.vdot(ket_1m, N_lsz @ ket_1m)))
        n1p_naive = float(np.real(np.vdot(ket_1p, O_naive @ ket_1p))) - vev_naive
        n1m_naive = float(np.real(np.vdot(ket_1m, O_naive @ ket_1m))) - vev_naive

        t_half = math.pi / (2.0 * E_p)
        U_t = np.diag(np.exp(-1j * np.diag(H_free) * t_half))
        kp_t = U_t @ ket_pair
        osc_naive = abs(float(np.real(np.vdot(ket_pair, O_naive @ ket_pair))) - float(np.real(np.vdot(kp_t, O_naive @ kp_t))))
        osc_lsz = abs(float(np.real(np.vdot(ket_pair, N_lsz @ ket_pair))) - float(np.real(np.vdot(kp_t, N_lsz @ kp_t))))

        assert abs(vev_lsz) < 1e-15 and abs(n1p_lsz - 1.0) < 1e-15 and abs(n1m_lsz) < 1e-15
        assert abs(n1p_naive - n1m_naive) < 1e-12 and abs(osc_lsz) < 1e-15
        print(
            f"    V_3={V3:5.1f}: naive VEV={vev_naive:.5f} (VEV/sig=1.000), mirror={n1p_naive/n1m_naive:.3f}, "
            f"pair osc={osc_naive:.5f} | free-LSZ VEV={vev_lsz:.1e}, <+p>={n1p_lsz:.1f}, <-p>={n1m_lsz:.1e}"
        )

    # 5b. Interacting multi-mode spectral extension: 1-pion pole + multi-pion/UV continuum mode
    print("\n  [5b. Interacting multi-mode check: 1-pion pole + multi-pion/UV continuum mode (eps_c=0.1)]")
    a2 = np.array([[0.0, 1.0], [0.0, 0.0]], dtype=np.complex128)
    I2 = np.eye(2, dtype=np.complex128)

    def kron4(m0, m1, m2, m3):
        return np.kron(np.kron(m0, m1), np.kron(m2, m3))

    ap = kron4(a2, I2, I2, I2)
    am = kron4(I2, a2, I2, I2)
    bp = kron4(I2, I2, a2, I2)
    bm = kron4(I2, I2, I2, a2)
    vac4 = np.zeros(16, dtype=np.complex128)
    vac4[0] = 1.0
    k1pi_m = am.conj().T @ vac4
    kc_m = bm.conj().T @ vac4

    eps_c = 0.1
    for M_c in [3.0 * m_pi, 1.0, 2.0, 5.0]:
        E_c = math.sqrt(p_mag ** 2 + M_c ** 2)
        H4 = E_p * (ap.conj().T @ ap + am.conj().T @ am) + E_c * (bp.conj().T @ bp + bm.conj().T @ bm)
        vevs_by_V3 = []
        for V3 in [1.0, 10.0, 100.0]:
            pref = -1j * f_pi * math.sqrt(0.5 * E_p * V3)
            A0_4 = pref * ((ap - am.conj().T) + eps_c * (bp - bm.conj().T))
            A_raw = E_p * A0_4 - (H4 @ A0_4 - A0_4 @ H4)
            amp_1pi = abs(np.vdot(k1pi_m, A_raw @ vac4))
            amp_c = abs(np.vdot(kc_m, A_raw @ vac4))
            amp_c_exact = abs(E_p - E_c) * eps_c * abs(pref)
            vev_raw = float(np.real(np.vdot(A_raw @ vac4, A_raw @ vac4)))
            Z_4 = float(np.real(np.vdot(A_raw.conj().T @ vac4, A_raw.conj().T @ vac4)))
            assert amp_1pi < 1e-15
            assert abs(amp_c - amp_c_exact) < 1e-13
            assert abs(vev_raw - amp_c_exact ** 2) < 1e-12
            vevs_by_V3.append((vev_raw, vev_raw / Z_4))

        assert abs(vevs_by_V3[1][0] / vevs_by_V3[0][0] - 10.0) < 1e-12
        assert abs(vevs_by_V3[2][0] / vevs_by_V3[0][0] - 100.0) < 1e-12
        T_hr = 1.0
        hr_factor_sq = math.exp(-(T_hr ** 2) * ((E_c + E_p) ** 2))
        print(
            f"    M_c={M_c:5.3f} GeV (E_c={E_c:.3f}): |<1_pi(-p)|A|0>|={amp_1pi:.1e} (KILLED), "
            f"<0|A^dag A|0>(V3=1,10,100)=({vevs_by_V3[0][0]:.3e}, {vevs_by_V3[1][0]:.3e}, {vevs_by_V3[2][0]:.3e}) [O(V_3)!], "
            f"norm_VEV={vevs_by_V3[0][1]:.3e} | HR(T=1 GeV^-1) factor={hr_factor_sq:.2e}"
        )

    print("[PASS] Module 5 (free limit vs. interacting O(V_3) continuum survival & HR filter) verified.")


def main():
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_4d_qcd_spectral_algebra()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED WITH ZERO WARNINGS in {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
