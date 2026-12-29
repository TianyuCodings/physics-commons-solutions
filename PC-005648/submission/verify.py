#!/usr/bin/env python3
"""
Verification suite for PC-005648 (revision of issue #11814):
Long-distance distribution of transverse-spatial-mode quantum states beyond four dimensions.

Reproduces every theorem, numerical table, and physical channel benchmark in SOLUTION.md
using only Python standard library, NumPy, and SciPy (no network access, deterministic seeds).
Includes explicit verification of:
  - Theorem 1d(a): whole-basis Choi restoration & MDL-corrected bounds for trusted complete measurements
    on the declared subspace (and marginal check showing Tr_B(rho_E^arr) = M^T/(d*tau_bar) != I/d).
  - Theorem 1d(b): exact operator reduction and soundness of the partially trusted steering witness
    Engineer2025 Eq. (5) under setting-independent receiver acceptance sum_a E_{a|x} = eta_x Omega_B.
  - Theorem 1d(c): exact trace-preserving SN=1 basis-flagging counterexample with setting-dependent
    receiver loss (N_0 = N_1 = d/2, p_{b|x} = 1/2, S_PT = 2d > B_PT(d, d-1), e.g., 6 > 5.5439 at d=3),
    plus un-postselected raw-probability soundness and setting-independent restoration on the same channel.

Run with: cd /tmp && OMP_NUM_THREADS=1 python3 -W error /workspace/submission/PC-005648/verify.py
"""

import time
import numpy as np
from scipy.fft import fft2, ifft2
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import eval_genlaguerre, gammaln, jv, kn


# ==============================================================================
# HELPER FUNCTIONS: MUBs, WITNESSES, AND SECULAR PRE-COMPENSATION
# ==============================================================================

def dft_matrix(d):
    omega = np.exp(2j * np.pi / d)
    k = np.arange(d)[:, None]
    a = np.arange(d)[None, :]
    return (omega ** (k * a)) / np.sqrt(d)


def wootters_fields_mubs(d):
    """Return all d+1 Wootters-Fields MUBs for odd prime d as list of (d, d) unitaries."""
    omega = np.exp(2j * np.pi / d)
    mubs = [np.eye(d, dtype=complex)]
    k = np.arange(d)[:, None]
    a = np.arange(d)[None, :]
    for r in range(d):
        U = (omega ** (a * k + r * k * (k - 1) // 2)) / np.sqrt(d)
        mubs.append(U)
    for i in range(len(mubs)):
        assert np.allclose(mubs[i].conj().T @ mubs[i], np.eye(d), atol=1e-12)
        for j in range(i + 1, len(mubs)):
            assert np.allclose(np.abs(mubs[i].conj().T @ mubs[j]) ** 2, 1.0 / d, atol=1e-12)
    return mubs


def helmert_matrix(d):
    """Helmert unitary whose first d-1 columns span |+>^perp and last column is |+>."""
    H = np.zeros((d, d), dtype=complex)
    for t in range(1, d):
        v = np.zeros(d, dtype=complex)
        v[:t] = 1.0
        v[t] = -t
        H[:, t - 1] = v / np.sqrt(t * (t + 1))
    H[:, d - 1] = np.ones(d, dtype=complex) / np.sqrt(d)
    assert np.allclose(H.conj().T @ H, np.eye(d), atol=1e-12)
    return H


def pt_steering_bound(d, n):
    """Designolle et al. (PRL 126, 200404, 2021) / Engineer et al. (PRR 7, 033233, 2025) Eq. (5) bound."""
    return 2.0 * np.sqrt(n) * (d + np.sqrt(d)) / (np.sqrt(n) + 1.0)


def bavaresco_ft_score(C0, C1):
    """
    Engineer et al. (PRR 7, 033233, 2025) Eq. (4) Bavaresco FT channel witness:
      W = sum_a (C_{a,a|0} + d C_{a,a|1}) - sum_{a!=a',a!=b,b!=b',b'!=a', a-a'-b+b'=0 mod d} sqrt(C_{a',b'|0} C_{a,b|0}).
    Bound for SN(Lambda) <= n (for any normalized bipartite state / postselected Choi state) is W <= d * (n + 1).
    """
    d = C0.shape[0]
    pen = 0.0
    for a in range(d):
        for ap in range(d):
            if ap == a:
                continue
            for b in range(d):
                if b == a:
                    continue
                bp = (b - a + ap) % d
                if bp != b and bp != ap:
                    pen += np.sqrt(max(0.0, C0[ap, bp]) * max(0.0, C0[a, b]))
    val = float(np.trace(C0) + d * np.trace(C1) - pen)
    return val, float(pen)


def eval_cptn_witnesses(K_list, mubs, m):
    """
    Evaluate raw, per-input normalized (C_ind), and whole-basis Choi-normalized (C_choi)
    channel witnesses for an arbitrary CPTN channel E(rho) = sum_mu K_mu rho K_mu^dag
    measured by trusted complete projective MUB measurements on the declared d-dim subspace.
    """
    d = mubs[0].shape[0]
    M = sum(K.conj().T @ K for K in K_list)
    ev = np.linalg.eigvalsh(M)
    assert ev[0] > -1e-12 and ev[-1] <= 1.0 + 1e-10, f"Not CPTN: M evals = {ev}"
    tau_min = float(ev[0])
    tau_max = float(ev[-1])
    tau_bar = float(np.real(np.trace(M)) / d)
    kappa = tau_max / max(tau_min, 1e-300)

    C_raw = np.zeros((m, d, d))
    p_arr = np.zeros((m, d))
    for x in range(m):
        U = mubs[x]
        for K in K_list:
            KU = K @ U
            p_arr[x] += np.sum(np.abs(KU) ** 2, axis=0)
            C_raw[x] += np.abs(U.conj().T @ KU) ** 2

    # Verify whole-basis sum invariance: sum_{a,b} C_raw[x, a, b] = d * tau_bar for every basis x
    for x in range(m):
        assert np.isclose(np.sum(C_raw[x]), d * tau_bar, rtol=1e-10, atol=1e-12)

    C_ind = C_raw / p_arr[:, None, :]
    C_choi = C_raw / tau_bar

    mor_ind = float(sum(np.trace(C_ind[x]) for x in range(m)))
    mor_choi = float(sum(np.trace(C_choi[x]) for x in range(m)))
    pt_ind = float(np.trace(C_ind[0]) + np.trace(C_ind[1]))
    pt_choi = float(np.trace(C_choi[0]) + np.trace(C_choi[1]))
    bav_ind, pen_ind = bavaresco_ft_score(C_ind[0], C_ind[1])
    bav_choi, pen_choi = bavaresco_ft_score(C_choi[0], C_choi[1])

    return {
        "kappa": kappa, "tau_min": tau_min, "tau_max": tau_max, "tau_bar": tau_bar,
        "mor_ind": mor_ind, "mor_choi": mor_choi,
        "pt_ind": pt_ind, "pt_choi": pt_choi,
        "bav_ind": bav_ind, "bav_choi": bav_choi,
        "pen_ind": pen_ind, "pen_choi": pen_choi,
        "C_ind": C_ind, "C_choi": C_choi, "M": M,
    }


def solve_secular_mu(taus, gamma=1.0):
    """
    Solve the exact secular equation of Theorem 3:
      sum_{j=1}^d (gamma * tau_j) / (mu_* + (d - 2 + gamma) * tau_j) = 1.
    Returns (mu_*, alpha_opt, b0_max_star).
    """
    taus = np.asarray(taus, dtype=float)
    d = len(taus)
    c = d - 2.0 + gamma
    if d * gamma <= c or np.min(taus) <= 0.0:
        return 0.0, np.ones(d) / np.sqrt(d), 0.0
    hi = (d * gamma - c) * float(np.max(taus)) * 1.1 + 1e-12
    mu_star = float(brentq(lambda mu: float(np.sum(gamma * taus / (mu + c * taus))) - 1.0,
                           0.0, hi, xtol=1e-14, rtol=1e-14))
    alpha = np.sqrt(taus) / (mu_star + c * taus)
    alpha = alpha / np.linalg.norm(alpha)
    b0_max = mu_star / (d ** 2 - d - 1.0)
    return mu_star, alpha, b0_max


def b0_max_alpha_lambda(taus, alpha, lam, gamma=1.0):
    """Exact maximum uniform remote background rate b0 per mode for F(rho_arr, Phi(lam)) > 1 - min(lam)^2."""
    taus = np.asarray(taus, dtype=float)
    d = len(taus)
    alpha = np.asarray(alpha, dtype=float)
    alpha = alpha / np.linalg.norm(alpha)
    lam = np.asarray(lam, dtype=float)
    lam = lam / np.linalg.norm(lam)
    lmin2 = float(np.min(lam) ** 2)
    P_sig = float(np.sum(alpha ** 2 * taus))
    num_sig = (gamma * float(np.sum(lam * alpha * np.sqrt(taus))) ** 2
               + (1.0 - gamma) * float(np.sum(lam ** 2 * alpha ** 2 * taus)))
    num = num_sig - (1.0 - lmin2) * P_sig
    den = d * (1.0 - lmin2) - float(np.sum(lam ** 2 * alpha ** 2))
    return num / den


def s1_fidelity(taus, gamma=1.0):
    """Postselected process fidelity for uniform input & standard MUB witness (S1)."""
    taus = np.asarray(taus, dtype=float)
    d = len(taus)
    return float((gamma * (np.sum(np.sqrt(taus)) ** 2) / np.sum(taus) + (1.0 - gamma)) / d)


# ==============================================================================
# PART 1: THEOREM 1 — CPTN POSTSELECTION LOOPHOLE, SCOPE OF RESTORATION & STEERING
# ==============================================================================

def verify_part1():
    print("=" * 82)
    print("PART 1: THEOREM 1 — PER-INPUT POSTSELECTION LOOPHOLE & SCOPED CHOI RESTORATION")
    print("=" * 82)
    rng = np.random.default_rng(202601)

    # 1a. Single-Kraus immunity (Proposition 1a) — trusted MUBs AND general POVMs (with p_{a|x} > 0)
    max_single_kraus_ratio = 0.0
    for d in [3, 5, 7]:
        mubs = wootters_fields_mubs(d)
        for k in range(1, d):
            for _ in range(15):
                A = rng.normal(size=(d, k)) + 1j * rng.normal(size=(d, k))
                B = rng.normal(size=(d, k)) + 1j * rng.normal(size=(d, k))
                K = A @ B.conj().T
                K /= np.linalg.norm(K, ord=2)
                m = 3
                res = eval_cptn_witnesses([K], mubs, m)
                for x in range(m):
                    tr_x = float(np.trace(res["C_ind"][x]))
                    assert tr_x <= k + 1e-10, f"Single-Kraus trace {tr_x} > {k}"
                    max_single_kraus_ratio = max(max_single_kraus_ratio, tr_x / k)
                assert res["mor_ind"] <= d + (m - 1) * k + 1e-10
                assert res["bav_ind"] <= d * (k + 1) + 1e-10
                assert res["pt_ind"] <= pt_steering_bound(d, k) + 1e-10
    # Also test Proposition 1a for arbitrary setting-dependent uncharacterized POVMs {E_{a|x}} (p_{a|x} > 0)
    rng_1a = np.random.default_rng(202611)
    max_gen_povm_ratio = 0.0
    for d in [3, 5]:
        mubs = [np.eye(d, dtype=complex), dft_matrix(d)]
        d_phys = d + 2
        for k in range(1, d):
            for _ in range(10):
                A = rng_1a.normal(size=(d_phys, k)) + 1j * rng_1a.normal(size=(d_phys, k))
                B = rng_1a.normal(size=(d, k)) + 1j * rng_1a.normal(size=(d, k))
                K = A @ B.conj().T
                K /= np.linalg.norm(K, ord=2)
                s_pt_ind = 0.0
                for x in range(2):
                    # Setting-dependent sub-normalized POVM {E_{a|x}} with sum_a E_{a|x} = Omega_x <= I
                    G_list = [
                        (X := rng_1a.normal(size=(d_phys, 2)) + 1j * rng_1a.normal(size=(d_phys, 2))) @ X.conj().T
                        for _ in range(d)
                    ]
                    Om_x = sum(G_list)
                    Om_x_norm = float(np.linalg.eigvalsh(Om_x)[-1])
                    E_x = [G / Om_x_norm for G in G_list]
                    Om_x = Om_x / Om_x_norm
                    tr_x = 0.0
                    for a in range(d):
                        ea = mubs[x][:, a]
                        v = K @ ea
                        p_ax = float(np.real(np.vdot(v, Om_x @ v)))
                        assert p_ax > 1e-12
                        c_raw = float(np.real(np.vdot(v, E_x[a] @ v)))
                        tr_x += c_raw / p_ax
                    assert tr_x <= k + 1e-10
                    max_gen_povm_ratio = max(max_gen_povm_ratio, tr_x / k)
                    s_pt_ind += tr_x
                assert s_pt_ind <= pt_steering_bound(d, k) + 1e-10
    print(f"[Prop. 1a] Single-Kraus immunity verified: trusted MUBs max Tr(C_x)/k = {max_single_kraus_ratio:.6f} <= 1.0; "
          f"general POVMs max = {max_gen_povm_ratio:.6f} <= 1.0")

    # 1b. Exact closed-form 2-level MDL entanglement-breaking (SN=1) violation of Engineer2025 Eq. (4)
    def bav_eb_closed_form(d, kappa):
        num = (d - 1) ** 2 * (2.0 * np.sqrt((kappa * d + d - 1.0) * (d - 1.0)) + (d - 2.0) * (d - 1.0))
        den = d * (kappa + d - 1.0)
        return d ** 2 - d + 2.0 - num / den

    print("\n[Thm. 1b] Closed-form 2-level MDL entanglement-breaking (TRUE SN = 1) vs Engineer2025 Eq. (4):")
    print(f"  {'d':>3s} {'kappa':>7s} {'MDL(dB)':>7s} | {'W_Bav(ind)':>10s} {'False K':>7s} | {'W_Bav(Choi)':>11s} {'n=1 bnd':>8s} | {'MDL-corr LHS':>12s} {'MDL-corr RHS':>12s}")
    for d in [3, 5, 6, 7, 131]:
        F = dft_matrix(d)
        mubs_2 = [np.eye(d, dtype=complex), F]
        kappas = [5.0, 10.0, 100.0, 1000.0] if d in [5, 6, 7, 131] else [10.0, 20.0, 1000.0]
        for kappa in kappas:
            w_cf = bav_eb_closed_form(d, kappa)
            k_false = max(1, int(np.ceil(w_cf / d - 1e-12)) - 1)
            if d <= 10:
                eps = 1.0 / kappa
                K_list = [np.outer(mubs_2[0][:, 0], F[:, d - 1].conj())] + [
                    np.sqrt(eps) * np.outer(F[:, a], F[:, a].conj()) for a in range(d - 1)
                ]
                res = eval_cptn_witnesses(K_list, mubs_2, 2)
                assert abs(res["bav_ind"] - w_cf) < 1e-11
                assert res["bav_choi"] <= 2 * d + 1e-10
                # Verify Theorem 1d(a) MDL-corrected sound Bavaresco inequality
                lhs_corr = float(np.trace(res["C_ind"][0]) + d * np.trace(res["C_ind"][1]) - res["kappa"] * res["pen_ind"])
                rhs_corr = (res["tau_bar"] / res["tau_min"]) * 2 * d
                assert lhs_corr <= rhs_corr + 1e-10
                # Verify marginal Tr_B(rho_E^arr) = M^T / (d * tau_bar) != I/d when kappa > 1 (excludes CPTP-marginal witnesses like Li2026)
                rho_arr_A = res["M"].T / (d * res["tau_bar"])
                assert np.linalg.norm(rho_arr_A - np.eye(d) / d) > 1e-2
                print(f"  {d:3d} {kappa:7.1f} {10*np.log10(kappa):7.2f} | {res['bav_ind']:10.4f} {k_false:7d} | "
                      f"{res['bav_choi']:11.4f} {2*d:8d} | {lhs_corr:12.4f} {rhs_corr:12.4f}")
            else:
                print(f"  {d:3d} {kappa:7.1f} {10*np.log10(kappa):7.2f} | {w_cf:10.4f} {k_false:7d} | "
                      f"{'<= 262':>11s} {2*d:8d} | {'sound':>12s} {'sound':>12s}")

    # Key assertions for Theorem 1b
    assert bav_eb_closed_form(5, 5.0) > 10.0          # d=5, 7 dB MDL -> false K>=2 from SN=1
    assert bav_eb_closed_form(5, 1000.0) > 20.0       # d=5, 30 dB MDL -> false K>=4 from SN=1
    assert bav_eb_closed_form(6, 1000.0) > 30.0       # d=6, 30 dB MDL -> false K>=5 from SN=1
    assert bav_eb_closed_form(7, 100.0) > 35.0        # d=7, 20 dB MDL -> false K>=5 from SN=1
    assert bav_eb_closed_form(131, 10.0) > 131 * 5    # d=131, 10 dB MDL -> false K>=5 from SN=1
    assert bav_eb_closed_form(131, 100.0) > 131 * 46  # d=131, 20 dB MDL -> false K>=46 from SN=1

    # 1c. Helmert-flag EB (SN=1) violation of Morelli Eq. (7) for all odd primes d=3,5,7
    print("\n[Thm. 1c-i] Helmert-flag EB (TRUE SN = 1) violation of Morelli Eq. (7) (m=3 and m=d+1):")
    for d in [3, 5, 7]:
        mubs = wootters_fields_mubs(d)
        H = helmert_matrix(d)
        for m in [3, d + 1]:
            S_ops = [np.zeros((d, d), dtype=complex) for _ in range(d)]
            for x in range(m):
                Z = np.abs(H.conj().T @ mubs[x]) < 1e-12
                for b in range(d):
                    t = int(np.argmax(~Z[:, b]))
                    vb = mubs[x][:, b:b + 1]
                    S_ops[t] += vb @ vb.conj().T
            u_list = [np.linalg.eigh(S)[1][:, -1] for S in S_ops]
            lim = sum(float(np.linalg.eigh(S)[0][-1]) for S in S_ops)
            if m == 3:
                assert abs(lim - (d + 2.0 + 1.0 / np.sqrt(d))) < 1e-12
            eps = 1e-2 if d == 7 else 1e-3
            K_list = [np.sqrt(eps ** t) * np.outer(u_list[t], H[:, t].conj()) for t in range(d)]
            res = eval_cptn_witnesses(K_list, mubs, m)
            bnd = d + (m - 1)
            assert res["mor_ind"] > bnd + 0.3
            assert res["mor_choi"] <= bnd + 1e-10
            assert res["tau_min"] > 0.5 * (eps ** (d - 1))
            assert res["mor_ind"] <= (res["tau_bar"] / res["tau_min"]) * bnd + 1e-9
            print(f"  d={d}, m={m:2d}: limit={lim:.6f}, finite(eps={eps:.0e}) Mor_ind={res['mor_ind']:.6f} > bnd={bnd} "
                  f"| Mor_Choi={res['mor_choi']:.6f} <= {bnd} (SOUND)")

    # 1c-ii. Orthogonal 2-projector rank-(d-1) (TRUE SN <= d-1) falsely certifying FULL K = d on all d+1 MUBs
    print("\n[Thm. 1c-ii] Orthogonal 2-projector rank-(d-1) (TRUE SN <= d-1) falsely certifying FULL K = d:")
    for d, eps in [(3, 0.20), (3, 0.10), (5, 0.20), (5, 0.10), (7, 0.05)]:
        mubs = wootters_fields_mubs(d)
        v1 = mubs[1][:, 0]
        v2 = (mubs[0][:, 0] - mubs[0][:, 1]) / np.sqrt(2.0)
        assert abs(np.vdot(v1, v2)) < 1e-12
        P1 = np.eye(d, dtype=complex) - np.outer(v1, v1.conj())
        P2 = np.eye(d, dtype=complex) - np.outer(v2, v2.conj())
        K_list = [P1 / np.sqrt(1.0 + eps), np.sqrt(eps / (1.0 + eps)) * P2]
        res = eval_cptn_witnesses(K_list, mubs, d + 1)
        bnd_full = d ** 2  # d + d*(d-1) = d^2
        assert res["mor_ind"] > bnd_full + 1e-4
        assert abs(res["mor_choi"] - bnd_full) < 1e-10
        print(f"  d={d} (SN<={d-1}), eps={eps:4.2f} (kappa={res['kappa']:5.1f}, {10*np.log10(res['kappa']):4.1f} dB): "
              f"Mor_{d+1}(ind)={res['mor_ind']:.5f} > {bnd_full} (FALSE FULL K={d}!) | Mor_{d+1}(Choi)={res['mor_choi']:.5f} (SOUND)")

    # 1d(c). Reviewer's exact counterexample: CPTP SN=1 basis-flagging channel + setting-dependent-loss receiver
    print("\n[Thm. 1d(c)] Setting-dependent-loss counterexample on PT steering Eq. (5) (CPTP, SN=1, kappa=1):")
    print(f"  {'d':>3s} | {'N_0=N_1':>7s} {'p_b|x':>5s} | {'S_PT(wb)':>8s} {'B_PT(d-1)':>9s} {'False K':>7s} | "
          f"{'S_PT(raw)':>9s} {'S_PT(Om_B)':>10s} {'B_PT(1)':>7s} | {'eta_min(1)':>10s} {'eta_min(d-1)':>12s}")
    for d in [3, 5, 6, 7]:
        F = dft_matrix(d)
        mubs = [np.eye(d, dtype=complex), F]
        # CPTP SN=1 measure-and-prepare flag channel on C^d -> C^d x C^2_flag:
        # K_{y,k} = (1/sqrt(2)) (|e_{k|y}> x |y>) <e_{k|y}|
        K_flag = []
        for y in range(2):
            flag = np.zeros(2, dtype=complex)
            flag[y] = 1.0
            for k in range(d):
                ek = mubs[y][:, k]
                K_yk = (1.0 / np.sqrt(2.0)) * np.outer(np.kron(ek, flag), ek.conj())
                assert np.linalg.matrix_rank(K_yk) == 1
                K_flag.append(K_yk)
        assert np.allclose(sum(K.conj().T @ K for K in K_flag), np.eye(d), atol=1e-13)  # exact CPTP

        # Uncharacterized receiver with setting-dependent loss:
        # E_{a|x} = |e_{a|x}><e_{a|x}| x |x><x|, E_{empty|x} = I_d x |1-x><1-x|
        E_dep = []
        Om_dep = []
        for x in range(2):
            fp = np.zeros((2, 2), dtype=complex)
            fp[x, x] = 1.0
            Ex = [np.kron(np.outer(mubs[x][:, a], mubs[x][:, a].conj()), fp) for a in range(d)]
            E_dep.append(Ex)
            Om_x = sum(Ex)
            Om_dep.append(Om_x)
            # Check M_x = Lambda^dag(Omega_x) = (1/2) I_d identically for both x!
            Mx = sum(K.conj().T @ Om_x @ K for K in K_flag)
            assert np.allclose(Mx, 0.5 * np.eye(d), atol=1e-13)
        assert not np.allclose(Om_dep[0], Om_dep[1])

        C_raw = np.zeros((2, d, d))
        for x in range(2):
            for b in range(d):
                eb = mubs[x][:, b]
                rho_out = sum(K @ np.outer(eb, eb.conj()) @ K.conj().T for K in K_flag)
                for a in range(d):
                    C_raw[x, a, b] = float(np.real(np.trace(rho_out @ E_dep[x][a])))
        N0, N1 = float(np.sum(C_raw[0])), float(np.sum(C_raw[1]))
        p_arr = np.sum(C_raw, axis=1)
        assert np.isclose(N0, d / 2.0, atol=1e-13) and np.isclose(N1, d / 2.0, atol=1e-13)
        assert np.allclose(p_arr, 0.5, atol=1e-13)

        C_wb = np.array([d * C_raw[x] / np.sum(C_raw[x]) for x in range(2)])
        C_ind = C_raw / p_arr[:, None, :]
        assert np.allclose(C_wb, np.array([np.eye(d), np.eye(d)]), atol=1e-13)
        assert np.allclose(C_ind, C_wb, atol=1e-13)

        s_wb = float(np.trace(C_wb[0]) + np.trace(C_wb[1]))
        s_raw = float(np.trace(C_raw[0]) + np.trace(C_raw[1]))
        bnd_dm1 = pt_steering_bound(d, d - 1)
        bnd_1 = pt_steering_bound(d, 1)
        assert np.isclose(s_wb, 2.0 * d, atol=1e-12) and s_wb > bnd_dm1
        assert np.isclose(s_raw, float(d), atol=1e-12) and s_raw <= bnd_1

        # Contrast on the EXACT SAME channel under setting-independent receiver acceptance Omega_B
        # Tested for both Omega_B = I_d x I_2 and Omega_B = I_d x |0><0|
        s_wb_om_vals = []
        for fp_fixed in [np.eye(2, dtype=complex), np.array([[1.0, 0.0], [0.0, 0.0]], dtype=complex)]:
            C_raw_fix = np.zeros((2, d, d))
            for x in range(2):
                Ex_fix = [np.kron(np.outer(mubs[x][:, a], mubs[x][:, a].conj()), fp_fixed) for a in range(d)]
                for b in range(d):
                    eb = mubs[x][:, b]
                    rho_out = sum(K @ np.outer(eb, eb.conj()) @ K.conj().T for K in K_flag)
                    for a in range(d):
                        C_raw_fix[x, a, b] = float(np.real(np.trace(rho_out @ Ex_fix[a])))
            C_wb_fix = np.array([d * C_raw_fix[x] / np.sum(C_raw_fix[x]) for x in range(2)])
            s_fix = float(np.trace(C_wb_fix[0]) + np.trace(C_wb_fix[1]))
            assert np.isclose(s_fix, d + 1.0, atol=1e-12) and s_fix <= bnd_1
            s_wb_om_vals.append(s_fix)

        print(f"  {d:3d} | {N0:7.2f} {0.5:5.2f} | {s_wb:8.4f} {bnd_dm1:9.4f} {d:7d} | "
              f"{s_raw:9.4f} {s_wb_om_vals[0]:10.4f} {bnd_1:7.4f} | {bnd_1/(2*d):10.4f} {bnd_dm1/(2*d):12.4f}")

    # 1d(b). Soundness & exact operator reduction for PT Eq. (5) under sum_a E_{a|x} = eta_x Omega_B
    print("\n[Thm. 1d(b)] PT steering Eq. (5) soundness under setting-independent sum_a E_{a|x} = eta_x Omega_B:")
    rng_1d = np.random.default_rng(202614)
    for d in [3, 5, 6]:
        F = dft_matrix(d)
        mubs = [np.eye(d, dtype=complex), F]
        d_phys = 2 * d
        etas = [1.0, 0.37]  # distinct scalar per-basis efficiencies cancel identically!
        for n in [1, 2, d - 1]:
            if n == 2 and d == 3:
                continue  # covered by d - 1 = 2
            max_wb_ratio = 0.0
            max_ind_ratio = 0.0
            max_choi_err = 0.0
            n_trials = 12
            for trial in range(n_trials):
                # Random CPTN channel with SN <= n (d + 3 Kraus operators so M_eff is full-rank with strong MDL)
                K_raw = []
                for _ in range(d + 3):
                    A = rng_1d.normal(size=(d_phys, n)) + 1j * rng_1d.normal(size=(d_phys, n))
                    B = rng_1d.normal(size=(d, n)) + 1j * rng_1d.normal(size=(d, n))
                    scale = 10.0 ** rng_1d.uniform(-1.5, 0.0)
                    K_raw.append(scale * (A @ B.conj().T))
                M0 = sum(K.conj().T @ K for K in K_raw)
                norm = np.sqrt(float(np.linalg.eigvalsh(M0)[-1]))
                K_list = [K / norm for K in K_raw]

                # Setting-independent acceptance operator Omega_B (half rank-deficient, half full-rank)
                r_om = d_phys - 2 if (trial % 2 == 0) else d_phys
                U_om, _ = np.linalg.qr(rng_1d.normal(size=(d_phys, d_phys)) + 1j * rng_1d.normal(size=(d_phys, d_phys)))
                evals_om = np.zeros(d_phys)
                evals_om[:r_om] = 10.0 ** rng_1d.uniform(-1.5, 0.0, size=r_om)
                Omega_B = (U_om * evals_om) @ U_om.conj().T
                Omega_B = 0.5 * (Omega_B + Omega_B.conj().T)
                Omega_sqrt = (U_om * np.sqrt(evals_om)) @ U_om.conj().T
                pinv_sqrt_ev = np.where(evals_om > 1e-12, 1.0 / np.sqrt(np.maximum(evals_om, 1e-30)), 0.0)
                Omega_pinv_sqrt = (U_om * pinv_sqrt_ev) @ U_om.conj().T
                Pi_supp = (U_om * (evals_om > 1e-12).astype(float)) @ U_om.conj().T

                # Build random uncharacterized POVMs {E_{a|x}} with sum_a E_{a|x} = eta_x * Omega_B
                E_ops, E_tilde = [], []
                for x in range(2):
                    G_list = [
                        (X := rng_1d.normal(size=(d_phys, 2)) + 1j * rng_1d.normal(size=(d_phys, 2))) @ X.conj().T
                        for _ in range(d)
                    ]
                    S = sum(G_list)
                    evS, US = np.linalg.eigh(S)
                    S_inv_sqrt = (US * (1.0 / np.sqrt(evS))) @ US.conj().T
                    F_list = [S_inv_sqrt @ G @ S_inv_sqrt for G in G_list]
                    Ex = [etas[x] * (Omega_sqrt @ Fa @ Omega_sqrt) for Fa in F_list]
                    assert np.allclose(sum(Ex), etas[x] * Omega_B, atol=1e-11)
                    Et = [(1.0 / etas[x]) * (Omega_pinv_sqrt @ Ea @ Omega_pinv_sqrt) for Ea in Ex]
                    assert np.allclose(sum(Et), Pi_supp, atol=1e-10)
                    E_ops.append(Ex)
                    E_tilde.append(Et)

                M_eff = sum(K.conj().T @ Omega_B @ K for K in K_list)
                ev_eff = np.linalg.eigvalsh(M_eff)
                tau_min_eff = float(ev_eff[0])
                tau_bar_eff = float(np.real(np.trace(M_eff)) / d)
                assert tau_min_eff > 1e-10

                # Effective postselected Choi state rho_tilde on C^d x C^{d_phys}
                rho_tilde = np.zeros((d * d_phys, d * d_phys), dtype=complex)
                for K in K_list:
                    K_tilde = Omega_sqrt @ K
                    vec = (K_tilde.T).reshape(-1) / np.sqrt(d)
                    rho_tilde += np.outer(vec, vec.conj())
                rho_tilde /= tau_bar_eff
                assert np.isclose(np.real(np.trace(rho_tilde)), 1.0, atol=1e-11)
                R4 = rho_tilde.reshape(d, d_phys, d, d_phys)

                C_raw = np.zeros((2, d, d))
                C_choi_ref = np.zeros((2, d, d))
                for x in range(2):
                    for b in range(d):
                        eb = mubs[x][:, b]
                        rho_out = sum(K @ np.outer(eb, eb.conj()) @ K.conj().T for K in K_list)
                        red_B = np.einsum("i,j,iajb->ab", eb, eb.conj(), R4)
                        for a in range(d):
                            C_raw[x, a, b] = float(np.real(np.trace(rho_out @ E_ops[x][a])))
                            C_choi_ref[x, a, b] = d * float(np.real(np.trace(red_B @ E_tilde[x][a])))
                    assert np.isclose(np.sum(C_raw[x]), etas[x] * d * tau_bar_eff, rtol=1e-10)

                C_wb = np.array([d * C_raw[x] / np.sum(C_raw[x]) for x in range(2)])
                max_choi_err = max(max_choi_err, float(np.max(np.abs(C_wb - C_choi_ref))))
                assert max_choi_err < 1e-10

                p_arr = np.sum(C_raw, axis=1)
                C_ind = C_raw / p_arr[:, None, :]
                bnd = pt_steering_bound(d, n)
                rho_loss_eff = tau_bar_eff / tau_min_eff
                corr_bnd = min(2.0 * d, rho_loss_eff * bnd)
                s_wb = float(np.trace(C_wb[0]) + np.trace(C_wb[1]))
                s_ind = float(np.trace(C_ind[0]) + np.trace(C_ind[1]))
                assert s_wb <= bnd + 1e-10
                assert s_ind <= corr_bnd + 1e-10
                max_wb_ratio = max(max_wb_ratio, s_wb / bnd)
                max_ind_ratio = max(max_ind_ratio, s_ind / corr_bnd)
            print(f"  d={d}, n={n} ({n_trials} trials, rank-def Omega_B & eta_1/eta_0=0.37): "
                  f"max Choi err={max_choi_err:.2e} | max S_wb/B_PT={max_wb_ratio:.4f}<=1 | max S_ind/corr={max_ind_ratio:.4f}<=1")

    # Tightness at n=1 under setting-independent sum_a E_{a|x} = eta_x Omega_B
    for d in [3, 5, 6]:
        F = dft_matrix(d)
        e0, f0 = np.eye(d, dtype=complex)[:, 0], F[:, 0]
        ev, vec = np.linalg.eigh(np.outer(e0, e0.conj()) + np.outer(f0, f0.conj()))
        psi = vec[:, -1]
        s_wb_tight = d * (abs(np.vdot(psi, e0)) ** 2 + abs(np.vdot(psi, f0)) ** 2)
        assert np.isclose(s_wb_tight, pt_steering_bound(d, 1), atol=1e-12)
    print("  [Thm. 1d(b) tightness] SN=1 channel with setting-independent Omega_B saturates B_PT(d,1) = d+sqrt(d) identically (d=3,5,6).")


# ==============================================================================
# PART 2: THEOREMS 2 & 3 — MDL CEILINGS & GLOBAL OPTIMALITY OF SECULAR PRE-COMP
# ==============================================================================

def verify_part2():
    print("\n" + "=" * 82)
    print("PART 2: THEOREMS 2 & 3 — MDL CEILINGS, GLOBAL OPTIMALITY & VALENCIA 2020 BENCHMARK")
    print("=" * 82)

    # 2a. Theorem 2: Exact noiseless/dephasing S1 critical MDL ceiling kappa_c(d, r, gamma)
    def kappa_crit_s1(d, r, gamma=1.0):
        c = 1.0 + (d - 2.0) / gamma
        A = r * (c - r)
        B = -2.0 * r * (d - r)
        C = (d - r) * (c - (d - r))
        if C <= 0.0:
            return np.inf
        disc = B ** 2 - 4.0 * A * C
        u_crit = (-B - np.sqrt(disc)) / (2.0 * A)
        return 1.0 / (u_crit ** 2)

    kap_5_2 = kappa_crit_s1(5, 2, 1.0)
    kap_5_2_exact = (20.0 + 8.0 * np.sqrt(6.0)) / 3.0
    assert abs(kap_5_2 - kap_5_2_exact) < 1e-12
    assert abs(s1_fidelity([1, 1, 1, 1 / kap_5_2, 1 / kap_5_2]) - 0.8) < 1e-12
    assert np.isinf(kappa_crit_s1(5, 1, 1.0))
    print("[Thm. 2] Exact critical S1 MDL ceilings kappa_c(d, r, gamma):")
    for d, r, g in [(5, 2, 1.0), (5, 2, 0.95), (5, 1, 0.95), (6, 2, 1.0), (6, 3, 1.0), (7, 2, 1.0)]:
        kc = kappa_crit_s1(d, r, g)
        taus_c = [1.0] * (d - r) + [1.0 / kc] * r
        assert abs(s1_fidelity(taus_c, g) - (d - 1.0) / d) < 1e-11
        print(f"  d={d}, r={r}, gamma={g:.2f}: kappa_c = {kc:8.4f} ({10*np.log10(kc):6.3f} dB)")

    # 2b. Theorem 3: Verify algebraic proof inequality Phi_k(t) < 1 on 200 random (d, tau, gamma) instances
    rng = np.random.default_rng(202602)
    worst_phi = 0.0
    for _ in range(200):
        d = int(rng.choice([3, 4, 5, 6, 7]))
        taus = 10.0 ** rng.uniform(-4.0, 0.0, size=d)
        gmin = (d - 2.0) / (d - 1.0)
        gamma = float(rng.uniform(gmin + 0.02, 1.0))
        mu_s, _, b_s = solve_secular_mu(taus, gamma)
        c1 = d ** 2 - d - 1.0
        q0 = d ** 2 * (d - 1.0) * (d - 2.0 + gamma)
        q0_plus_q1 = ((d ** 2 - 1.0) * (d - 1.0) ** 2 - c1
                      + (1.0 - gamma) * ((d - 1.0) ** 2 * c1 - d ** 2 * (d - 1.0) + 1.0))
        assert q0 > 0.0 and q0_plus_q1 > 0.0
        for k in range(d):
            for t in [0.0, 0.25, 0.7, 0.95, 0.999]:
                val = 0.0
                for j in range(d):
                    if j != k:
                        val += (gamma * taus[j] * t) / ((d - (2.0 - gamma) * t) * taus[j] + (d ** 2 - (d + 1.0) * t) * b_s)
                    else:
                        val += (gamma * taus[k] * (d - (d - 1.0) * t)) / (
                            (gamma * d + (d - 2.0 - gamma * (d - 1.0)) * t) * taus[k] + (d * (d - 1.0) - t) * b_s
                        )
                assert val < 1.0, f"Phi_k(t) >= 1: {val}"
                worst_phi = max(worst_phi, val)
    print(f"\n[Thm. 3] Algebraic vertex dominance Phi_k(t) < 1 verified over 200 random (d,tau,gamma) (max = {worst_phi:.9f})")

    # 2c. Strategy comparison & global joint numerical check for d=5
    print("\n[Thm. 3] Exact strategy hierarchy (d=5, gamma=1.0) & joint (alpha, lambda) global optimum check:")
    print(f"  {'Profile':22s} | {'S1':>9s} {'S2(tilt)':>9s} {'S3(Bob)':>9s} {'S4_inv':>9s} {'S4_sec':>9s} | {'JointOpt':>9s} {'S4sec/S2':>8s} {'S4sec/inv':>9s}")
    profiles = [
        ("3+2 (5 dB)",  [1, 1, 1, 10 ** (-0.5), 10 ** (-0.5)]),
        ("3+2 (10 dB)", [1, 1, 1, 0.1, 0.1]),
        ("3+2 (12 dB)", [1, 1, 1, 10 ** (-1.2), 10 ** (-1.2)]),
        ("3+2 (20 dB)", [1, 1, 1, 0.01, 0.01]),
        ("4+1 (20 dB)", [1, 1, 1, 1, 0.01]),
        ("4+1 (40 dB)", [1, 1, 1, 1, 1e-4]),
    ]
    d = 5
    a_unif = np.ones(d) / np.sqrt(d)
    l_mes = np.ones(d) / np.sqrt(d)
    for name, ts_raw in profiles:
        ts = np.array(ts_raw, dtype=float)
        t_min, t_bar = float(np.min(ts)), float(np.mean(ts))
        t_harm = 1.0 / float(np.mean(1.0 / ts))
        b_s1 = b0_max_alpha_lambda(ts, a_unif, l_mes)
        b_s2 = t_min / (d ** 2 - 1.0 - d * (t_min / t_bar))
        b_s3 = t_min / (d ** 2 - d - 1.0)
        b_s4inv = t_harm / (d ** 2 - d - 1.0)
        mu_s, a_s, b_s4sec = solve_secular_mu(ts)
        assert b_s2 < b_s3 < b_s4inv < b_s4sec
        best_j = b_s4sec
        for _ in range(8):
            z0 = rng.normal(scale=0.5, size=2 * d)
            r = minimize(lambda z: -b0_max_alpha_lambda(ts, np.exp(z[:d]), np.exp(z[d:])),
                         z0, method="Nelder-Mead", options={"maxiter": 4000})
            best_j = max(best_j, float(-r.fun))
        assert best_j <= b_s4sec * (1.0 + 1e-6)
        print(f"  {name:22s} | {b_s1:+9.6f} {b_s2:9.6f} {b_s3:9.6f} {b_s4inv:9.6f} {b_s4sec:9.6f} | "
              f"{best_j:9.6f} {b_s4sec/b_s2:7.2f}x {b_s4sec/b_s4inv:8.3f}x")

    # 2d. Direct experimental grounding on Herrera Valencia et al. (Nat. Phys. 16, 1112, 2020) Table 1
    print("\n[Thm. 3 Experimental Benchmark] Herrera Valencia et al. (Nat. Phys. 2020) Table 1 7x7 GRIN MMF TM:")
    T_val = np.array([
        [ 4.46 - 0.47j,  0.54 + 0.56j, -0.61 - 0.98j,  0.25 + 0.55j, -0.29 + 0.90j,  0.62 + 0.30j, -1.54 + 1.75j],
        [-1.24 - 0.08j,  0.63 + 0.93j, -0.01 - 2.16j, -0.49 - 0.88j,  0.39 + 0.67j, -1.36 + 0.35j, -1.35 - 1.17j],
        [ 1.25 - 0.07j, -0.63 - 0.95j,  0.58 - 0.28j, -0.50 + 0.23j,  0.18 - 0.21j, -0.66 + 1.45j, -0.23 - 2.00j],
        [ 0.18 - 0.79j,  1.96 - 0.30j, -0.57 - 0.01j,  0.45 - 1.08j, -2.05 - 0.13j,  0.44 - 0.85j, -0.64 + 0.53j],
        [-0.52 + 1.13j, -1.74 - 1.29j, -0.68 - 0.74j, -0.17 - 1.89j, -0.72 - 0.31j, -0.47 + 0.84j, -2.40 + 0.09j],
        [ 0.56 - 1.24j,  0.95 + 0.46j,  0.52 - 1.96j, -0.12 - 0.44j,  0.24 - 0.85j,  1.81 - 0.99j,  1.94 + 0.51j],
        [-0.26 + 0.64j,  1.22 - 0.73j,  0.10 + 0.25j, -1.05 - 1.37j,  1.80 + 0.80j,  0.53 + 0.34j, -0.78 - 0.90j],
    ], dtype=complex)
    sv = np.linalg.svd(T_val, compute_uv=False)
    taus_v = (sv / sv[0]) ** 2
    print(f"  Normalized tau_1..7 = {np.round(taus_v, 4)}, kappa_7 = {taus_v[0]/taus_v[-1]:.2f} ({10*np.log10(taus_v[0]/taus_v[-1]):.2f} dB)")
    for d_sub in [5, 6, 7]:
        ts = taus_v[:d_sub]
        f1 = s1_fidelity(ts)
        t_min, t_bar, t_harm = float(ts[-1]), float(np.mean(ts)), 1.0 / float(np.mean(1.0 / ts))
        b_s1 = b0_max_alpha_lambda(ts, np.ones(d_sub), np.ones(d_sub))
        b_s2 = t_min / (d_sub ** 2 - 1.0 - d_sub * (t_min / t_bar))
        b_s3 = t_min / (d_sub ** 2 - d_sub - 1.0)
        b_s4inv = t_harm / (d_sub ** 2 - d_sub - 1.0)
        _, _, b_s4sec = solve_secular_mu(ts)
        if d_sub == 7:
            assert f1 < 6.0 / 7.0 and b_s1 < 0.0
        assert b_s4sec / b_s2 > 2.0
        print(f"  d={d_sub} (kap={10*np.log10(ts[0]/ts[-1]):5.2f} dB, F_S1={f1:.4f}): "
              f"S1={b_s1:+.5f}, S2={b_s2:.5f}, S3={b_s3:.5f}, S4inv={b_s4inv:.5f}, S4sec={b_s4sec:.5f} "
              f"(S4sec/S2={b_s4sec/b_s2:.2f}x, S4sec/inv={b_s4sec/b_s4inv:.2f}x)")


# ==============================================================================
# PART 3: FREE-SPACE LINKS (DIFFRACTION, VIENNA 3 KM, BACHMANN 2.5 KM TURBULENCE)
# ==============================================================================

def slepian_eigenvalues(c, l_max=6, n_quad=64):
    x, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * (x + 1.0)
    wu = 0.5 * w
    sw = np.sqrt(wu)
    U, V = np.meshgrid(u, u, indexing="ij")
    SW = np.outer(sw, sw)
    modes = []
    for la in range(l_max + 1):
        K = c * np.sqrt(U * V) * jv(la, c * U * V) * SW
        taus = np.sort(np.linalg.eigvalsh(K) ** 2)[::-1]
        for p in range(4):
            if taus[p] > 1e-12:
                if la == 0:
                    modes.append((float(taus[p]), p, 0))
                else:
                    modes.append((float(taus[p]), p, la))
                    modes.append((float(taus[p]), p, -la))
    modes.sort(key=lambda t: -t[0])
    return modes


def lg_tx_rx_transmittance(p, l, c, alpha_w, n_quad=80):
    la = abs(l)
    x, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * (x + 1.0)
    wu = 0.5 * w
    xi = 2.0 * (u / alpha_w) ** 2
    norm = (2.0 / alpha_w) * np.sqrt(np.exp(gammaln(p + 1) - gammaln(p + la + 1)))
    psi_tx = norm * (np.sqrt(xi) ** la) * eval_genlaguerre(p, la, xi) * np.exp(-0.5 * xi)
    p_tx = float(np.sum(wu * u * (psi_tx ** 2)))
    Jmat = jv(la, c * np.outer(u, u))
    psi_rx = c * (Jmat @ (wu * u * psi_tx))
    p_rx = float(np.sum(wu * u * (psi_rx ** 2)))
    return p_rx, p_tx


def lg_rx_annular(p, l, w_L, R_r, R_obsc=0.0):
    la = abs(l)
    x_min = 2.0 * (R_obsc / w_L) ** 2
    x_max = 2.0 * (R_r / w_L) ** 2
    t, wt = np.polynomial.legendre.leggauss(100)
    x = 0.5 * (x_max - x_min) * t + 0.5 * (x_max + x_min)
    wx = 0.5 * (x_max - x_min) * wt
    norm = np.exp(gammaln(p + 1) - gammaln(p + la + 1))
    return float(np.sum(wx * norm * (x ** la) * (eval_genlaguerre(p, la, x) ** 2) * np.exp(-x)))


def verify_part3_diffraction():
    print("\n" + "=" * 82)
    print("PART 3A: FREE-SPACE CIRCULAR-APERTURE SLEPIAN VS LG DIFFRACTION & VIENNA 3 KM LINK")
    print("=" * 82)
    prx_chk, ptx_chk = lg_tx_rx_transmittance(0, 0, 20.0, 0.30)
    assert abs(ptx_chk - 1.0) < 1e-6 and abs(prx_chk - 1.0) < 1e-6

    print(f"  {'c':>5s} {'N_S':>6s} | {'Slepian d=5 (min, kap dB, F_S1, mu*)':>42s} | {'Opt OAM d=5 (w/Rs, min, kap dB, F_S1, mu*)':>46s} | {'gain':>6s}")
    for c in [2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
        ts_s = np.array([m[0] for m in slepian_eigenvalues(c, 5)[:5]])
        mu_s, _, _ = solve_secular_mu(ts_s)
        res_o = minimize_scalar(
            lambda aw: -solve_secular_mu([lg_tx_rx_transmittance(0, l, c, aw)[0] for l in [0, 1, -1, 2, -2]])[0],
            bounds=(0.15, 1.2), method="bounded"
        )
        aw = float(res_o.x)
        ts_o = np.array([lg_tx_rx_transmittance(0, l, c, aw)[0] for l in [0, 1, -1, 2, -2]])
        mu_o, _, _ = solve_secular_mu(ts_o)
        assert mu_s >= mu_o - 1e-9
        print(f"  {c:5.1f} {(c/2)**2:6.2f} | min={ts_s[-1]:.4f} kap={10*np.log10(ts_s[0]/ts_s[-1]):5.2f}dB "
              f"F={s1_fidelity(ts_s):.4f} mu*={mu_s:.4f} | w={aw:.2f} min={np.min(ts_o):.4f} "
              f"kap={10*np.log10(np.max(ts_o)/np.min(ts_o)):5.2f}dB F={s1_fidelity(ts_o):.4f} mu*={mu_o:.4f} | {mu_s/mu_o:5.2f}x")

    print("\n  Exact vacuum S1 critical Fresnel parameters c_crit & min equal-aperture D (L = 1 km):")
    c_slep_dict, c_oam_dict = {}, {}
    for d, l_set in [(5, [-2, -1, 0, 1, 2]), (6, [-3, -2, -1, 1, 2, 3]), (7, [-3, -2, -1, 0, 1, 2, 3])]:
        c_s = float(brentq(lambda c: s1_fidelity([m[0] for m in slepian_eigenvalues(c, 5)[:d]]) - (d - 1.0) / d, 1.0, 15.0))
        def best_oam_F(c):
            r = minimize_scalar(lambda aw: -s1_fidelity([lg_tx_rx_transmittance(0, l, c, aw)[0] for l in l_set]),
                                bounds=(0.15, 1.2), method="bounded")
            return float(-r.fun)
        c_o = float(brentq(lambda c: best_oam_F(c) - (d - 1.0) / d, 1.0, 20.0))
        c_slep_dict[d] = c_s
        c_oam_dict[d] = c_o
        modes_c = [(m[1], m[2]) for m in slepian_eigenvalues(c_s, 5)[:d]]
        D810_s = np.sqrt(2.0 * c_s * 810e-9 * 1000.0 / np.pi) * 100.0
        D810_o = np.sqrt(2.0 * c_o * 810e-9 * 1000.0 / np.pi) * 100.0
        D1550_s = np.sqrt(2.0 * c_s * 1550e-9 * 1000.0 / np.pi) * 100.0
        D1550_o = np.sqrt(2.0 * c_o * 1550e-9 * 1000.0 / np.pi) * 100.0
        print(f"    d={d}: Slepian c_crit={c_s:.4f} (N_S={(c_s/2)**2:.3f}, modes={modes_c}) vs "
              f"Pure-OAM c_crit={c_o:.4f} (N_S={(c_o/2)**2:.3f}, +{(c_o/c_s - 1)*100:.1f}% c, +{((c_o/c_s)**2 - 1)*100:.1f}% A_s*A_r)")
        print(f"         1 km min D (810 nm): {D810_s:.2f} vs {D810_o:.2f} cm | (1550 nm): {D1550_s:.2f} vs {D1550_o:.2f} cm")
    assert c_oam_dict[6] / c_slep_dict[6] > 1.23

    c_bach = np.pi * 0.20 * 0.25 / (2.0 * 1550e-9 * 2500.0)
    modes_b = slepian_eigenvalues(c_bach, l_max=15, n_quad=100)
    n_open = sum(1 for m in modes_b if m[0] > 0.5)
    assert 80 <= n_open <= 95
    print(f"\n  Bachmann2023 vacuum check: c = {c_bach:.4f}, N_S = {(c_bach/2)**2:.2f}, open modes (tau>0.5) = {n_open}")

    R_pm, R_sm = 18.5, 1.2
    print("\n  Krenn2015 Vienna 3 km Newtonian telescope (R_PM=18.5 cm, R_SM=1.2 cm) d=5 (l=-2..2):")
    for w_eff in [8.5, 13.0, 15.0, 18.0]:
        ts = np.array([lg_rx_annular(0, l, w_eff, R_pm, R_sm) for l in [0, 1, -1, 2, -2]])
        mu_s, _, b_s4sec = solve_secular_mu(ts)
        b_s4inv = (1.0 / float(np.mean(1.0 / ts))) / 19.0
        kap_dB = 10.0 * np.log10(np.max(ts) / np.min(ts))
        print(f"    w_eff={w_eff:4.1f} cm: tau(0,+-1,+-2)=[{ts[0]:.4f},{ts[1]:.4f},{ts[3]:.4f}], "
              f"kap={kap_dB:4.2f} dB, F_S1={s1_fidelity(ts):.4f}, b0_S4sec={b_s4sec:.5f} (+{(b_s4sec/b_s4inv - 1)*100:.1f}% vs S4inv)")


def verify_part3_turbulence():
    print("\n" + "=" * 82)
    print("PART 3B: DYNAMIC MULTI-SCREEN KOLMOGOROV TURBULENCE (BACHMANN 2023 2.5 KM LINK)")
    print("=" * 82)
    t_start = time.time()
    N, W = 192, 0.72
    dx = W / N
    df = 1.0 / W
    x = (np.arange(N) - N / 2) * dx
    X, Y = np.meshgrid(x, x, indexing="xy")
    x1, y1 = X[0, :], Y[:, 0]
    fx = np.fft.fftfreq(N, d=dx)
    FX, FY = np.meshgrid(fx, fx, indexing="xy")
    F2 = FX ** 2 + FY ** 2
    F_abs = np.sqrt(F2)
    R = np.sqrt(X ** 2 + Y ** 2)
    Phi = np.arctan2(Y, X)
    sponge = np.exp(-((R / (0.44 * W)) ** 16))

    def gen_screen(r0_step, rng, n_sub=4):
        with np.errstate(divide="ignore"):
            psd = 0.023 * (r0_step ** (-5.0 / 3.0)) * (F_abs ** (-11.0 / 3.0))
        psd[0, 0] = 0.0
        cn = (rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))) * np.sqrt(psd) * df * (N * N)
        sfx, sfy, sc = [], [], []
        for p in range(1, n_sub + 1):
            df_p = df / (3 ** p)
            for ix in (-1, 0, 1):
                for iy in (-1, 0, 1):
                    if ix == 0 and iy == 0:
                        continue
                    fxp, fyp = ix * df_p, iy * df_p
                    psdp = 0.023 * (r0_step ** (-5.0 / 3.0)) * (np.hypot(fxp, fyp) ** (-11.0 / 3.0))
                    sfx.append(fxp)
                    sfy.append(fyp)
                    sc.append((rng.normal() + 1j * rng.normal()) * np.sqrt(psdp) * df_p)
        return cn, np.array(sfx), np.array(sfy), np.array(sc)

    def eval_screen(sd, sx=0.0):
        cn, sfx, sfy, sc = sd
        if sx != 0.0:
            phi_hi = np.real(ifft2(cn * np.exp(-2j * np.pi * FX * sx)))
        else:
            phi_hi = np.real(ifft2(cn))
        c_sh = sc * np.exp(-2j * np.pi * sfx * sx)
        ex = np.exp(2j * np.pi * np.outer(sfx, x1))
        ey = np.exp(2j * np.pi * np.outer(sfy, y1))
        return phi_hi + np.real((ey.T * c_sh) @ ex)

    rng_sf = np.random.default_rng(1)
    r0_sf = 0.015
    v_tc_sf = (6.88 ** (-3.0 / 5.0)) * r0_sf
    dphi_vtc = 0.0
    for _ in range(40):
        sd = gen_screen(r0_sf, rng_sf, n_sub=4)
        p0 = eval_screen(sd, 0.0)
        p1 = eval_screen(sd, v_tc_sf)
        dphi_vtc += float(np.mean((p1 - p0) ** 2))
    dphi_vtc /= 40.0
    assert 0.70 < dphi_vtc < 1.20
    print(f"  Kolmogorov screen check (N={N}, W={W}m, dx={dx*1e3:.2f}mm): D_phi(v*t_c={v_tc_sf*1e3:.2f}mm) = {dphi_vtc:.3f} (theory 1.000)")

    L = 2500.0
    lam = 1550e-9
    R_s, R_r = 0.10, 0.125
    mask_s = R <= R_s
    mask_r = R <= R_r
    modes_src = []
    for order in range(13):
        for l in range(-order, order + 1, 2):
            p = (order - abs(l)) // 2
            la = abs(l)
            xi = 2.0 * (R / 0.022) ** 2
            norm = np.sqrt(2.0 * np.exp(gammaln(p + 1) - gammaln(p + la + 1)) / np.pi) / 0.022
            modes_src.append(norm * (np.sqrt(xi) ** la) * eval_genlaguerre(p, la, xi) * np.exp(-0.5 * xi + 1j * l * Phi) * mask_s)
    M_src = np.array(modes_src).reshape(len(modes_src), -1).T
    Q_src, _ = np.linalg.qr(M_src, mode="reduced")
    src_basis = Q_src.T.reshape(len(modes_src), N, N)

    w0_lg = 0.0297
    lg5_tx = []
    for l in [0, 1, -1, 2, -2]:
        la = abs(l)
        xi = 2.0 * (R / w0_lg) ** 2
        f = np.sqrt(2.0 * np.exp(-gammaln(la + 1)) / np.pi) / w0_lg * (np.sqrt(xi) ** la) * np.exp(-0.5 * xi + 1j * l * Phi) * mask_s
        lg5_tx.append(f / np.linalg.norm(f))
    lg5_tx = np.array(lg5_tx)
    H_full = np.exp(-1j * np.pi * lam * L * F2)
    lg5_vac_rx = ifft2(fft2(lg5_tx) * H_full) * mask_r
    for j in range(5):
        lg5_vac_rx[j] /= np.linalg.norm(lg5_vac_rx[j])
    pw_tx = mask_s.astype(complex) / np.linalg.norm(mask_s)

    def propagate_batch(fields, screens_t, H_step, H_half):
        psi = ifft2(fft2(fields, workers=4) * H_half, workers=4)
        n_sc = len(screens_t)
        for j in range(n_sc):
            psi *= np.exp(1j * screens_t[j]) * sponge
            H = H_step if j < n_sc - 1 else H_half
            psi = ifft2(fft2(psi, workers=4) * H, workers=4)
        return psi

    t_grid = np.array([0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 5.0])
    nt = len(t_grid)

    def crossing(y, thr):
        for i in range(len(y) - 1):
            if y[i] >= thr and y[i + 1] < thr:
                return float(t_grid[i] + (t_grid[i + 1] - t_grid[i]) * (y[i] - thr) / (y[i] - y[i + 1]))
        return np.nan

    for r0, n_sc, n_real, seed, tau0_pub, delta0_pub in [
        (0.033, 7, 8, 42, 0.988, 0.901),
        (0.015, 15, 8, 43, 0.954, 0.586),
    ]:
        t0 = time.time()
        V_mean, V_std = 3.0, 1.0
        t_c = (6.88 ** (-3.0 / 5.0)) * r0 / V_mean
        dz = L / n_sc
        r0_step = r0 * (n_sc ** (3.0 / 5.0))
        H_step = np.exp(-1j * np.pi * lam * dz * F2)
        H_half = np.exp(-1j * np.pi * lam * (dz / 2.0) * F2)
        rng = np.random.default_rng(seed)

        P0 = np.zeros(nt)
        P_sub5 = np.zeros(nt)
        delta0 = 0.0
        P_lg0 = 0.0
        F5_u = np.zeros(nt)
        F5_t = np.zeros(nt)
        F6_u = np.zeros(nt)
        F6_t = np.zeros(nt)
        F_ao_u = np.zeros(nt)
        F_ao_t = np.zeros(nt)
        num5_u_all = np.zeros((n_real, nt))
        num5_t_all = np.zeros((n_real, nt))
        den5_all = np.zeros((n_real, nt))
        taus_acc = np.zeros(6)

        for ireal in range(n_real):
            sc_data = [gen_screen(r0_step, rng, n_sub=4) for _ in range(n_sc)]
            vx = rng.normal(V_mean, V_std, size=n_sc)
            sc0 = [eval_screen(sd, 0.0) for sd in sc_data]
            rx_fields = propagate_batch(src_basis, sc0, H_step, H_half) * mask_r
            TM = rx_fields[:, mask_r].T
            U_svd, svals, Vh_svd = np.linalg.svd(TM, full_matrices=False)
            taus_acc += svals[:6] ** 2
            v_svd = np.tensordot(Vh_svd[:6, :].conj(), src_basis, axes=(1, 0))
            U_ref = U_svd[:, :6]
            test_fields = np.concatenate([v_svd, lg5_tx, pw_tx[None, :, :]], axis=0)

            sc_u = [eval_screen(gen_screen(r0_step, rng, n_sub=4), 0.0) for _ in range(n_sc)]
            delta0 += float(np.sum(np.abs((propagate_batch(v_svd[:1], sc_u, H_step, H_half) * mask_r)[0]) ** 2))

            for it, tn in enumerate(t_grid):
                t_sec = tn * t_c
                sc_t = sc0 if it == 0 else [eval_screen(sc_data[j], vx[j] * t_sec) for j in range(n_sc)]
                out = propagate_batch(test_fields, sc_t, H_step, H_half) * mask_r
                out_svd = out[:6, mask_r]
                out_lg = out[6:11]
                out_pw = out[11]
                M6 = U_ref.conj().T @ out_svd.T
                M5 = M6[:5, :5]
                P0[it] += float(np.sum(np.abs(out_svd[0]) ** 2))
                fn5 = float(np.sum(np.abs(M5) ** 2))
                fn6 = float(np.sum(np.abs(M6) ** 2))
                P_sub5[it] += fn5 / 5.0
                n5u = float(np.abs(np.trace(M5)) ** 2)
                n5t = float(np.sum(np.abs(np.diag(M5))) ** 2)
                num5_u_all[ireal, it] = n5u
                num5_t_all[ireal, it] = n5t
                den5_all[ireal, it] = 5.0 * fn5
                F5_u[it] += n5u / (5.0 * fn5)
                F5_t[it] += n5t / (5.0 * fn5)
                F6_u[it] += float(np.abs(np.trace(M6)) ** 2) / (6.0 * fn6)
                F6_t[it] += float(np.sum(np.abs(np.diag(M6))) ** 2) / (6.0 * fn6)
                if it == 0:
                    P_lg0 += float(np.sum(np.abs(out_lg[0]) ** 2))
                M_ao = np.tensordot(lg5_vac_rx.conj(), out_lg * np.exp(-1j * np.angle(out_pw))[None, :, :], axes=([1, 2], [1, 2]))
                fn_ao = float(np.sum(np.abs(M_ao) ** 2))
                F_ao_u[it] += float(np.abs(np.trace(M_ao)) ** 2) / (5.0 * fn_ao)
                F_ao_t[it] += float(np.sum(np.abs(np.diag(M_ao))) ** 2) / (5.0 * fn_ao)

        F5_int_u = np.ones(nt)
        F5_int_t = np.ones(nt)
        for it in range(1, nt):
            ts_w = t_grid[:it + 1]
            iu = np.trapezoid(num5_u_all[:, :it + 1], ts_w, axis=1) / np.trapezoid(den5_all[:, :it + 1], ts_w, axis=1)
            itr = np.trapezoid(num5_t_all[:, :it + 1], ts_w, axis=1) / np.trapezoid(den5_all[:, :it + 1], ts_w, axis=1)
            F5_int_u[it] = float(np.mean(iu))
            F5_int_t[it] = float(np.mean(itr))

        P0 /= n_real
        P_sub5 /= n_real
        delta0 /= n_real
        P_lg0 /= n_real
        taus_acc /= n_real
        F5_u /= n_real
        F5_t /= n_real
        F6_u /= n_real
        F6_t /= n_real
        F_ao_u /= n_real
        F_ao_t /= n_real

        t5_u = crossing(F5_u, 0.80)
        t5_t = crossing(F5_t, 0.80)
        t5_iu = crossing(F5_int_u, 0.80)
        t5_it = crossing(F5_int_t, 0.80)
        t6_u = crossing(F6_u, 5.0 / 6.0)
        t6_t = crossing(F6_t, 5.0 / 6.0)

        assert abs(taus_acc[0] - tau0_pub) < 0.025
        assert abs(delta0 - delta0_pub) < 0.08
        assert F_ao_u[0] < 0.45 and F_ao_t[0] < 0.45
        assert 1.0 < t5_u < t5_t < 2.5
        assert P_sub5[7] < 0.50 < P0[7]

        print(f"\n  [r0 = {r0*1e3:.0f} mm, N_sc={n_sc}, t_c={t_c*1e3:.2f} ms, {n_real} real, {time.time()-t0:.1f}s]")
        print(f"    Validation vs Bachmann2023: tau_0 = {taus_acc[0]:.4f} (pub {tau0_pub:.3f}), delta_0 = {delta0:.4f} (pub {delta0_pub:.3f})")
        print(f"    Top-6 SVD taus = {np.round(taus_acc, 4)} | AO-LG5(t=0): untr={F_ao_u[0]:.4f}, trk={F_ao_t[0]:.4f} (FAILS K=5!)")
        print(f"    K=5 inst hold: untr={t5_u:.2f} t_c ({t5_u*t_c*1e3:.2f} ms), trk={t5_t:.2f} t_c ({t5_t*t_c*1e3:.2f} ms)")
        print(f"    K=6 inst hold: untr={t6_u:.2f} t_c ({t6_u*t_c*1e3:.2f} ms), trk={t6_t:.2f} t_c ({t6_t*t_c*1e3:.2f} ms)")
        int_t_str = f"{t5_it:.2f} t_c ({t5_it*t_c*1e3:.2f} ms, f_SLM>={1/(t5_it*t_c):.0f} Hz)" if np.isfinite(t5_it) else f">5.0 t_c (F_int(5t_c)={F5_int_t[-1]:.4f})"
        print(f"    K=5 INT  hold: untr={t5_iu:.2f} t_c ({t5_iu*t_c*1e3:.2f} ms, f_SLM>={1/(t5_iu*t_c):.0f} Hz), trk={int_t_str}")
        print(f"    {'t/tc':>5s} | {'P0_tot':>6s} {'P_sub5':>6s} | {'F5_untr':>7s} {'F5_trk':>7s} | {'Int5_u':>7s} {'Int5_t':>7s}")
        for it in [0, 2, 4, 6, 7, 9, 10]:
            print(f"    {t_grid[it]:5.2f} | {P0[it]:6.4f} {P_sub5[it]:6.4f} | {F5_u[it]:7.4f} {F5_t[it]:7.4f} | {F5_int_u[it]:7.4f} {F5_int_t[it]:7.4f}")
    print(f"  Turbulence section completed in {time.time() - t_start:.1f}s.")


# ==============================================================================
# PART 4: KILOMETRE-SCALE OPTICAL FIBERS (GRIN MMF + GUE MDL + OAM FIBERS)
# ==============================================================================

def grin_beta_power_law(g, lam, alpha=2.0, a=25e-6, n1=1.444, NA=0.22):
    k = 2.0 * np.pi / lam
    V = k * a * NA
    Delta = (NA ** 2) / (2.0 * n1 ** 2)
    if alpha == 2.0:
        B = 2.0 * g / V
    else:
        B = ((4.0 * (alpha + 2.0) / alpha) * (g ** 2) / (2.0 * V ** 2)) ** (alpha / (alpha + 2.0))
    return n1 * k * np.sqrt(1.0 - 2.0 * Delta * B)


def mstm_f_proc(groups, L, lam0, fwhm_lam, alpha=2.0, a=25e-6, n1=1.444, NA=0.22, n_lam=401):
    sigma = fwhm_lam / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    lams = np.linspace(lam0 - 4.5 * sigma, lam0 + 4.5 * sigma, n_lam)
    w = np.exp(-0.5 * ((lams - lam0) / sigma) ** 2)
    w /= np.sum(w)
    d = len(groups)
    phases = np.zeros((n_lam, d))
    for j, g in enumerate(groups):
        b = grin_beta_power_law(g, lams, alpha, a, n1, NA)
        b0 = grin_beta_power_law(g, lam0, alpha, a, n1, NA)
        phases[:, j] = (b - b0) * L
    E = np.exp(-1j * phases)
    Gamma = (E.T * w) @ E.conj()
    return float(np.real(np.sum(Gamma)) / (d ** 2))


def step_index_lp_beta(l_abs, m_ord, lam, a=9.5e-6, n2=1.444, dn=5e-3):
    n1 = n2 + dn
    k = 2.0 * np.pi / lam
    V = k * a * np.sqrt(n1 ** 2 - n2 ** 2)
    def char_eq(u):
        w = np.sqrt(np.maximum(V ** 2 - u ** 2, 1e-30))
        return u * jv(l_abs + 1, u) * kn(l_abs, w) - w * jv(l_abs, u) * kn(l_abs + 1, w)
    us = np.linspace(1e-4, V - 1e-4, 2000)
    vals = char_eq(us)
    roots = []
    for i in range(len(us) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            roots.append(float(brentq(char_eq, us[i], us[i + 1], xtol=1e-13)))
    u_root = roots[m_ord - 1]
    beta = float(np.sqrt((k * n1) ** 2 - (u_root / a) ** 2))
    return beta, u_root, float(V)


def verify_part4_fibers():
    print("\n" + "=" * 82)
    print("PART 4: KILOMETRE-SCALE OPTICAL FIBERS (GRIN MMF + HO-KAHN GUE MDL + OAM FIBERS)")
    print("=" * 82)
    c0 = 299792458.0

    # 4A. GRIN MMF (Thorlabs M116L / Engineer2025 Table I: a=25um, n1=1.444, NA=0.22)
    print("[4A] GRIN MMF MSTM (Engineer2025 Table I parameters) scaled to L = 1 km:")
    g150 = []
    g_idx = 1
    while len(g150) < 150:
        g150.extend([g_idx] * g_idx)
        g_idx += 1
    g150 = g150[:150]
    F_2m = mstm_f_proc(g150, 2.0, 810e-9, 3.0e-9, alpha=2.0)
    F_5m = mstm_f_proc(g150, 5.0, 810e-9, 3.0e-9, alpha=2.0)
    assert F_2m > 0.80 and 0.45 < F_5m < 0.55
    print(f"  Short-fiber check (d=150, 810nm, FWHM=3nm): F_proc(2m) = {F_2m:.4f}, F_proc(5m) = {F_5m:.4f}")

    subspaces = [
        ("Inter-group d=5 (g=1,2,3: 1+2+2)", [1, 2, 2, 3, 3]),
        ("Inter-group d=6 (g=1,2,3: 1+2+3)", [1, 2, 2, 3, 3, 3]),
        ("Inter-group d=7 (g=1..4: 1+2+3+1)", [1, 2, 2, 3, 3, 3, 4]),
    ]
    dl = 1e-12
    for lam0, lam_lbl in [(810e-9, "810 nm"), (1550e-9, "1550 nm")]:
        for alpha, a_lbl in [(2.0, "alpha=2.00"), (1.98, "alpha=1.98")]:
            print(f"  [{lam_lbl}, {a_lbl}, L=1 km]")
            for name, grps in subspaces:
                d = len(grps)
                thr = (d - 1.0) / d
                db = [(grin_beta_power_law(g, lam0 + dl, alpha) - grin_beta_power_law(g, lam0 - dl, alpha)) / (2.0 * dl)
                      for g in sorted(set(grps))]
                taus_g = [-(lam0 ** 2 / (2.0 * np.pi * c0)) * v * 1000.0 for v in db]
                dgd_ps = (max(taus_g) - min(taus_g)) * 1e12
                fwhm_max = float(brentq(lambda fw: mstm_f_proc(grps, 1000.0, lam0, fw, alpha=alpha) - thr,
                                        1e-15, 50e-9, xtol=1e-15))
                dnu_ghz = (c0 * fwhm_max / (lam0 ** 2)) * 1e-9
                print(f"    {name:34s}: max DGD={dgd_ps:6.2f} ps/km | FWHM_max={fwhm_max*1e9:7.4f} nm ({dnu_ghz:6.2f} GHz)")
    assert abs(mstm_f_proc([5, 5, 5, 5, 5], 1000.0, 1550e-9, 10.0e-9, alpha=1.98) - 1.0) < 1e-12

    # 4B. Ho & Kahn (2011) Strong-Coupling Zero-Trace GUE MDL Outage
    print("\n[4B] Ho & Kahn (2011) Zero-Trace GUE Strong-Coupling MDL Certification Outage:")
    rng_g = np.random.default_rng(2026)
    DB_PER_NP = 10.0 / np.log(10.0)

    def sample_gue(D, n_samp):
        eigs = np.zeros((n_samp, D))
        norm_fac = np.sqrt((D ** 2 - 1.0) / D)
        for k in range(n_samp):
            A = rng_g.normal(size=(D, D)) + 1j * rng_g.normal(size=(D, D))
            H = (A + A.conj().T) / 2.0
            H -= np.trace(H) / D * np.eye(D)
            eigs[k] = np.linalg.eigvalsh(H) / norm_fac
        return eigs

    e2 = sample_gue(2, 4000)
    assert abs(float(np.mean(e2 ** 2)) - 1.0) < 0.03

    for D in [5, 6]:
        eigs = sample_gue(D, 4000)
        print(f"  [D = {D} modes] {'xi_dB':>5s} {'sig_dB':>6s} {'E[kap]':>7s} | {'P_S1(0)':>8s} | {'med S2':>8s} {'med S3':>8s} {'med S4i':>8s} {'med S4s':>8s} | {'S4s/S2':>7s} {'S4s/S4i':>7s}")
        p_s1_prev = 1.01
        for xi_dB in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
            xi = xi_dB / DB_PER_NP
            sig_mdl = xi * np.sqrt(1.0 + (xi ** 2) / 12.0)
            g_mat = sig_mdl * eigs
            taus_m = np.exp(g_mat)
            kap_dB = DB_PER_NP * (g_mat[:, -1] - g_mat[:, 0])
            F_s1 = (np.sum(np.sqrt(taus_m), axis=1) ** 2) / (D * np.sum(taus_m, axis=1))
            p_s1 = float(np.mean(F_s1 > (D - 1.0) / D))
            assert p_s1 <= p_s1_prev + 1e-9
            p_s1_prev = p_s1
            t_min = taus_m[:, 0]
            t_bar = np.mean(taus_m, axis=1)
            t_harm = 1.0 / np.mean(1.0 / taus_m, axis=1)
            m2 = float(np.median(t_min / (D ** 2 - 1.0 - D * (t_min / t_bar))))
            m3 = float(np.median(t_min / (D ** 2 - D - 1.0)))
            m4i = float(np.median(t_harm / (D ** 2 - D - 1.0)))
            m4s = float(np.median([solve_secular_mu(taus_m[k])[2] for k in range(800)]))
            assert m2 < m3 < m4i < m4s
            if D == 5 and xi_dB == 3.0:
                assert p_s1 > 0.99
            if D == 5 and xi_dB == 6.0:
                assert p_s1 < 0.05 and m4s / m2 > 5.0
            print(f"            {xi_dB:5.1f} {sig_mdl*DB_PER_NP:6.2f} {float(np.mean(kap_dB)):6.2f}dB | {p_s1*100:7.2f}% | "
                  f"{m2:8.5f} {m3:8.5f} {m4i:8.5f} {m4s:8.5f} | {m4s/m2:6.2f}x {m4s/m4i:6.2f}x")

    # 4C-i. Cao et al. (Optica 7, 232, 2020) 1 km step-index few-mode fiber
    print("\n[4C-i] Cao et al. (Optica 7, 232, 2020) 1 km Step-Index Few-Mode Fiber (a=9.5um, dn=5e-3, 1550nm):")
    lam0 = 1550e-9
    cao_modes = [("LP01 (l=0)", 0, 1), ("LP11 (l=+-1)", 1, 1), ("LP21 (l=+-2)", 2, 1), ("LP02 (p=1,l=0)", 0, 2)]
    tau_cao, neff_cao = {}, {}
    for name, la, mo in cao_modes:
        b0, u0, V0 = step_index_lp_beta(la, mo, lam0)
        bp, _, _ = step_index_lp_beta(la, mo, lam0 + dl)
        bm, _, _ = step_index_lp_beta(la, mo, lam0 - dl)
        tau_km = -(lam0 ** 2 / (2.0 * np.pi * c0)) * ((bp - bm) / (2.0 * dl)) * 1000.0
        tau_cao[name] = tau_km
        neff_cao[name] = b0 / (2.0 * np.pi / lam0)
    dgd_01_11 = (tau_cao["LP11 (l=+-1)"] - tau_cao["LP01 (l=0)"]) * 1e9
    dgd_01_21 = (tau_cao["LP21 (l=+-2)"] - tau_cao["LP01 (l=0)"]) * 1e9
    dgd_11_21 = (tau_cao["LP21 (l=+-2)"] - tau_cao["LP11 (l=+-1)"]) * 1e9
    assert abs(dgd_01_11 - 2.4) < 0.15
    fwhm_cao = 0.5e-9
    sig_w = (2.0 * np.pi * c0 * fwhm_cao / lam0 ** 2) / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    dt_max_unif = np.sqrt(-2.0 * np.log(0.75)) / sig_w
    dt_max_single = np.sqrt(-2.0 * np.log(7.0 / 12.0)) / sig_w
    therm_ratio = (neff_cao["LP01 (l=0)"] - neff_cao["LP21 (l=+-2)"]) / (neff_cao["LP01 (l=0)"] - neff_cao["LP11 (l=+-1)"])
    print(f"  Validation: DGD(0, +-1) = {dgd_01_11:.3f} ns/km (measured 2.4 ns/km)")
    print(f"  d=5 extension: DGD(0, +-2) = {dgd_01_21:.3f} ns/km, DGD(+-1, +-2) = {dgd_11_21:.3f} ns/km")
    print(f"  0.5 nm WDM delay precision: dt_max(all-pair) = {dt_max_unif*1e12:.2f} ps ({dt_max_unif*c0*1e3:.2f} mm), "
          f"dt_max(|l|=2 arm) = {dt_max_single*1e12:.2f} ps ({dt_max_single*c0*1e3:.2f} mm)")
    print(f"  Thermal phase sensitivity ratio Delta n_eff(0,+-2)/Delta n_eff(0,+-1) = {therm_ratio:.2f}x")

    # 4C-ii. Cozzolino et al. (PRA 11, 064058, 2019) 1.2 km air-core OAM fiber
    print("\n[4C-ii] Cozzolino et al. (PRA 11, 064058, 2019) 1.2 km Air-Core OAM Fiber (Table I measured ERs):")
    er_dB = {5: 17.8, 6: 18.4, 7: 18.7}
    eps_m = {l: 10.0 ** (-er / 10.0) for l, er in er_dB.items()}
    tau_link = 10.0 ** (-1.07)
    for d_sub, modes_l in [(5, [5, 5, 6, 6, 7]), (6, [5, 5, 6, 6, 7, 7])]:
        surv = np.array([1.0 - eps_m[l] for l in modes_l])
        F_xtalk = float(np.mean(np.sqrt(surv)) ** 2)
        s1 = float(np.sum(surv))
        s2 = float(np.sum(np.sqrt(surv)) ** 2)
        F_comb = (s1 + 0.975 * (s2 - s1)) / (d_sub ** 2)
        thr = (d_sub - 1.0) / d_sub
        b0_max = d_sub * tau_link * (F_comb - thr) / (d_sub ** 2 - d_sub - 1.0)
        snr_min = tau_link / (d_sub * b0_max)
        assert F_comb > thr + 0.12
        print(f"  Fixed-pol d={d_sub}: F_xtalk={F_xtalk:.4f}, F_comb(V=0.975)={F_comb:.4f} (thr {thr:.4f}, +{(F_comb-thr)*100:.2f} pp) "
              f"| at 10.7 dB loss: b0_max={b0_max:.5f}/mode/win (SNR_min={snr_min:.2f})")


def main():
    t0 = time.time()
    verify_part1()
    verify_part2()
    verify_part3_diffraction()
    verify_part3_turbulence()
    verify_part4_fibers()
    print("\n" + "=" * 82)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {time.time() - t0:.1f} SECONDS.")
    print("=" * 82)


if __name__ == "__main__":
    main()
