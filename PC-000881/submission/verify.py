#!/usr/bin/env python3
"""
Verification suite for PC-000881 (Revision Round 2):
Deterministic photon-photon gates mediated by single emitters:
  - Section 0: Exact emitter-count resolution & single-physical-emitter theory:
      (0.1) Exact Multi-Port Factorization Lemma (algebraic + 4-port non-reciprocal RK4)
      (0.2) Theorem 0: Exact closed-form no-go theorem for 1 physical two-level emitter
            in ANY passive, time-independent linear optical network (identical-spectrum
            orthogonal-port qubits): F_CZ < 90.914% (~90.913%),
            F_surv(eta_code>=90%) <= 98.793% < 99%, F_deliv_avg(eta_code>=90%) < 98.914% < 99%;
            plus explicit asymmetric-arm 1-ideal-NS-unit frontier (73.14% unpost, 81.23% at eta=90%)
      (0.3) Explicit 1-Emitter Passive Gate A (1 symmetric 3-level V-emitter + N pol.-deg. cavities):
            exact unitary isomorphism with single-NS-unit diag(1,a,a,b) scattering verified to
            < 1e-15 by RK4, plus asymmetric V-emitter (gamma2 >> gamma1) non-identical-photon hatch
      (0.4) Explicit 1-Emitter Switched Gate B (1 physical TLE + N cavities + 2 active switches):
            exact HOM zero-cross-talk check, finite-DeltaT window convergence, and switch loss
      (0.5) Passive frequency-multiplexed 1 bare TLE escape hatch (70.06% unpost, 87.75% eff)
  - Section 1: Bare Chiral Emitter in the SPECIFIC diag(1, a, a, b) Scattering Circuit —
            Exact Sobolev Theorems 1 & 2 (scoped strictly to M = diag(1, a, a, b), realized by
            1 passive bare symmetric V-emitter [Gate A, N=0], 1 bare TLE + 2 active switches
            [Gate B, N=0], or 2 passive bare TLEs [unmultiplexed dual-arm KLM]; NOT a general
            no-go for arbitrary passive linear networks around 1 bare V-emitter), global optima,
            finite-beta loss, and code-space projection check (eta_code >= 90%).
  - Section 2: Refutation of Duda & Kok (arXiv:2609.26429; 2N TLEs in 2N cavities in unmultiplexed
            passive dual-arm KLM) 60% Gaussian ceiling, plus compensated N=1 resonant cavity
            Gaussian gate (82.49% in Gate A [1 V-emitter + 1 cav], Gate B [1 TLE + 1 cav + 2 sw],
            or 2-emitter KLM [2 TLEs + 2 cav]).
  - Section 3: Exact Wigner-delay refutation of Tian & Chen (arXiv:2312.10719) single-NS-node
            Table I gates (1 TLE + N cavities per NS node -> Gate A / Gate B / 2-emitter KLM).
  - Section 4: Detuned N-cavity polariton & leaky band-edge diag(1, a, a, b) gates
            (86.37% - 92.88% unconditioned full-wavepacket overlap at 100% physical survival;
            requiring 1 passive symmetric V-emitter + N cavities [Gate A], 1 TLE + N cavities
            + 2 active switches [Gate B], or 2 TLEs + 2N cavities [unmultiplexed KLM] —
            explicitly NOT realizable with 1 passive two-level emitter due to Theorem 0)
            + code-space projected (eta_code, F_surv) + Gate B loss budget + N=inf CROW.

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Run with: python3 -W error verify.py
"""

import time
import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.optimize import brentq, minimize
from scipy.signal import hilbert
from scipy.special import eval_hermite, factorial


# ---------------------------------------------------------------------------
# Common helper: full two-qubit Haar average CZ gate fidelity & code efficiency
# ---------------------------------------------------------------------------
def F_cz_haar(a, b):
    """Exact full 2-qubit Haar average of |<psi| U_CZ^dag diag(1, a, a, b) |psi>|^2."""
    return float((abs(1.0 + 2.0 * a - b) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)


def eta_code_diag(a, b):
    """Exact code-space efficiency Tr(M^dag M)/4 for M = diag(1, a, a, b)."""
    return float((1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 4.0)


def build_H1_H2_general(H0, kap):
    M = H0.shape[0]
    H1 = H0.astype(complex).copy()
    H1[M - 1, M - 1] -= 0.5j * kap
    pairs = []
    idx_map = {}
    for i in range(M):
        for j in range(i, M):
            if i == 0 and j == 0:
                continue
            idx_map[(i, j)] = len(pairs)
            pairs.append((i, j))
    D2 = len(pairs)
    H2 = np.zeros((D2, D2), dtype=complex)
    for col, (i, j) in enumerate(pairs):
        terms_1 = [(np.sqrt(2.0), i, i)] if i == j else [(1.0, i, j), (1.0, j, i)]
        for amp1, q, rem in terms_1:
            for p in range(M):
                h_pq = H1[p, q]
                if abs(h_pq) == 0.0:
                    continue
                if p == 0 and rem == 0:
                    continue
                aa, bb = (p, rem) if p <= rem else (rem, p)
                H2[idx_map[(aa, bb)], col] += h_pq * amp1 * (np.sqrt(2.0) if aa == bb else 1.0)
    Adag = np.zeros((D2, M), dtype=complex)
    for k in range(M):
        aa, bb = (k, M - 1) if k <= M - 1 else (M - 1, k)
        if (aa, bb) in idx_map:
            Adag[idx_map[(aa, bb)], k] = np.sqrt(2.0) if aa == bb else 1.0
    return H1, H2, Adag, Adag.T


# ---------------------------------------------------------------------------
# SECTION 0: Single-Physical-Emitter Architectures & Universal Passive 1-TLE No-Go
# ---------------------------------------------------------------------------
def verify_section_0_single_emitter():
    print("=" * 78)
    print("SECTION 0: Single-Physical-Emitter Theory & Passive 1-TLE No-Go (Theorem 0)")
    print("=" * 78)
    t0 = time.time()
    rng = np.random.default_rng(2026)

    # 0.1 Exact Multi-Port Factorization Lemma (algebraic + 4-port non-reciprocal 2-photon RK4)
    for M_ports, N_cav in [(4, 2), (6, 3)]:
        D = N_cav + 1
        A_r = rng.normal(size=(D, D)) + 1j * rng.normal(size=(D, D))
        H0 = 0.5 * (A_r + A_r.conj().T)
        W = rng.normal(size=(M_ports, D)) + 1j * rng.normal(size=(M_ports, D))
        H1 = H0 - 0.5j * (W.conj().T @ W)
        max_s_err, max_opt_err, max_rec_err = 0.0, 0.0, 0.0
        for om in rng.uniform(-5.0, 5.0, size=50):
            G = np.linalg.inv(om * np.eye(D) - H1)
            S1 = np.eye(M_ports) - 1j * (W @ G @ W.conj().T)
            s_in = (G @ W.conj().T)[0, :]
            s_out = (W @ G)[:, 0]
            seff2 = -2.0 * np.imag(G[0, 0])
            max_s_err = max(max_s_err, float(np.max(np.abs(S1.conj().T @ S1 - np.eye(M_ports)))))
            max_opt_err = max(max_opt_err, abs(float(np.sum(np.abs(s_in) ** 2)) - seff2),
                              abs(float(np.sum(np.abs(s_out) ** 2)) - seff2))
            max_rec_err = max(max_rec_err, float(np.max(np.abs(s_out - S1 @ np.conj(s_in)))))
        assert max_s_err < 1e-12 and max_opt_err < 1e-12 and max_rec_err < 1e-12
    print("[0.1a] Multi-Port Factorization Lemma (M=4,6 non-reciprocal networks, 1 TLE): "
          "unitarity/optical/factorization err < 1e-12.")

    # End-to-end 4-port non-reciprocal N=1 cavity + 1 TLE: RK4 vs rank-1 Lippmann-Schwinger
    rng_rk = np.random.default_rng(99)
    M_p, D_p = 4, 2
    H0_p = np.array([[0.4, 1.0], [1.0, -0.2]], dtype=complex)
    W_p = 0.6 * (rng_rk.normal(size=(M_p, D_p)) + 1j * rng_rk.normal(size=(M_p, D_p)))
    H1_p = H0_p - 0.5j * (W_p.conj().T @ W_p)
    pairs2_p = [(0, 1), (1, 1)]
    idx2_p = {p: k for k, p in enumerate(pairs2_p)}
    H2_p = np.zeros((2, 2), dtype=complex)
    for col, (i, j) in enumerate(pairs2_p):
        terms = [(np.sqrt(2.0), i, i)] if i == j else [(1.0, i, j), (1.0, j, i)]
        for amp, q, rem in terms:
            for p in range(D_p):
                if p == 0 and rem == 0:
                    continue
                aa, bb = (p, rem) if p <= rem else (rem, p)
                H2_p[idx2_p[(aa, bb)], col] += H1_p[p, q] * amp * (np.sqrt(2.0) if aa == bb else 1.0)
    Cdag_p = np.zeros((M_p, 2, D_p), dtype=complex)
    Cop_p = np.zeros((M_p, D_p, 2), dtype=complex)
    for m in range(M_p):
        for d in range(D_p):
            for k in range(D_p):
                if d == 0 and k == 0:
                    continue
                aa, bb = (d, k) if d <= k else (k, d)
                fac = np.sqrt(2.0) if aa == bb else 1.0
                Cdag_p[m, idx2_p[(aa, bb)], k] += np.conj(W_p[m, d]) * fac
                Cop_p[m, k, idx2_p[(aa, bb)]] += W_p[m, d] * fac

    Nt_p, T_p = 1600, 44.0
    dt_p = T_p / Nt_p
    t_full = (np.arange(2 * Nt_p) - Nt_p) * (0.5 * dt_p)
    f_all = np.exp(-0.5 * (t_full / 1.8) ** 2).astype(complex)
    f_all /= np.sqrt(np.sum(np.abs(f_all[::2]) ** 2) * dt_p)
    h_all = (np.exp(-0.5 * ((t_full - 1.0) / 2.0) ** 2) * np.exp(0.2j * t_full)).astype(complex)
    h_all /= np.sqrt(np.sum(np.abs(h_all[::2]) ** 2) * dt_p)
    f_t, fm_t = f_all[::2], f_all[1::2]
    h_t, hm_t = h_all[::2], h_all[1::2]

    M1_p, M2_p = -1j * H1_p, -1j * H2_p
    phi1_p = np.zeros((4, Nt_p, D_p), dtype=complex)
    phi1_m = np.zeros((4, Nt_p, D_p), dtype=complex)
    for k in range(4):
        src = -1j * np.conj(W_p[k, :])
        y1 = np.zeros(D_p, dtype=complex)
        for n in range(Nt_p - 1):
            k1 = M1_p @ y1 + f_t[n] * src
            k2 = M1_p @ (y1 + 0.5 * dt_p * k1) + fm_t[n] * src
            k3 = M1_p @ (y1 + 0.5 * dt_p * k2) + fm_t[n] * src
            k4 = M1_p @ (y1 + dt_p * k3) + f_t[n + 1] * src
            y1_next = y1 + (dt_p / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            phi1_m[k, n] = 0.5 * (y1 + y1_next) + (dt_p / 8.0) * (k1 - k4)
            y1 = y1_next
            phi1_p[k, n + 1] = y1

    Lbar_rk4 = np.zeros((4, 4), dtype=complex)
    for l in range(4):
        for k in range(4):
            out_lk = (f_t if l == k else 0.0) - 1j * (phi1_p[k] @ W_p[l, :])
            Lbar_rk4[l, k] = np.sum(np.conj(h_t) * out_lk) * dt_p

    qvec_p = np.zeros((4, Nt_p, D_p), dtype=complex)
    for l in range(4):
        qv = np.zeros(D_p, dtype=complex)
        MT_p = 1j * H1_p.T
        hc_p, hmc_p = np.conj(h_t), np.conj(hm_t)
        wl_p = 1j * W_p[l, :]
        for n in range(Nt_p - 1, 0, -1):
            k1 = -(MT_p @ qv + hc_p[n] * wl_p)
            k2 = -(MT_p @ (qv + 0.5 * dt_p * k1) + hmc_p[n - 1] * wl_p)
            k3 = -(MT_p @ (qv + 0.5 * dt_p * k2) + hmc_p[n - 1] * wl_p)
            k4 = -(MT_p @ (qv + dt_p * k3) + hc_p[n - 1] * wl_p)
            qv = qv + (dt_p / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            qvec_p[l, n - 1] = qv

    pairs_comp = [(0, 2), (0, 3), (1, 2), (1, 3)]
    M_rk4 = np.zeros((4, 4), dtype=complex)
    for c, (k1, k2) in enumerate(pairs_comp):
        psi2 = np.zeros((Nt_p, 2), dtype=complex)
        y2 = np.zeros(2, dtype=complex)
        for n in range(Nt_p - 1):
            s0 = -1j * f_t[n] * (Cdag_p[k1] @ phi1_p[k2, n] + Cdag_p[k2] @ phi1_p[k1, n])
            sm = -1j * fm_t[n] * (Cdag_p[k1] @ phi1_m[k2, n] + Cdag_p[k2] @ phi1_m[k1, n])
            s1 = -1j * f_t[n + 1] * (Cdag_p[k1] @ phi1_p[k2, n + 1] + Cdag_p[k2] @ phi1_p[k1, n + 1])
            kk1 = M2_p @ y2 + s0
            kk2 = M2_p @ (y2 + 0.5 * dt_p * kk1) + sm
            kk3 = M2_p @ (y2 + 0.5 * dt_p * kk2) + sm
            kk4 = M2_p @ (y2 + dt_p * kk3) + s1
            y2 = y2 + (dt_p / 6.0) * (kk1 + 2.0 * kk2 + 2.0 * kk3 + kk4)
            psi2[n + 1] = y2
        for r, (l1, l2) in enumerate(pairs_comp):
            lin_part = Lbar_rk4[l1, k1] * Lbar_rk4[l2, k2] + Lbar_rk4[l1, k2] * Lbar_rk4[l2, k1]
            d_l1 = -1j * (psi2 @ Cop_p[l1].T) - (
                -1j * (phi1_p[k1] @ W_p[l1, :])[:, None] * phi1_p[k2]
                - 1j * (phi1_p[k2] @ W_p[l1, :])[:, None] * phi1_p[k1]
            )
            d_l2 = -1j * (psi2 @ Cop_p[l2].T) - (
                -1j * (phi1_p[k1] @ W_p[l2, :])[:, None] * phi1_p[k2]
                - 1j * (phi1_p[k2] @ W_p[l2, :])[:, None] * phi1_p[k1]
            )
            nl_part = np.sum(np.conj(h_t) * (np.sum(qvec_p[l2] * d_l1, axis=1) + np.sum(qvec_p[l1] * d_l2, axis=1))) * dt_p
            M_rk4[r, c] = lin_part + nl_part

    dw_p = 2.0 * np.pi / T_p
    w_p = np.fft.fftshift(2.0 * np.pi * np.fft.fftfreq(Nt_p, d=dt_p))
    f_w = np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(f_t))) * (Nt_p * dt_p / np.sqrt(2.0 * np.pi))
    h_w = np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(h_t))) * (Nt_p * dt_p / np.sqrt(2.0 * np.pi))
    vals_p, vecs_p = np.linalg.eig(H1_p)
    R_p = vecs_p[0, :] * np.linalg.inv(vecs_p)[:, 0]
    E_p = 2.0 * w_p[0] + np.arange(2 * Nt_p - 1) * dw_p
    G2_p = -np.sum((R_p[:, None, None] * R_p[None, :, None]) / (E_p[None, None, :] - vals_p[:, None, None] - vals_p[None, :, None]), axis=(0, 1))
    K_p = (1j / (2.0 * np.pi)) * (-1.0 / G2_p)
    S1_pw = np.zeros((Nt_p, 4, 4), dtype=complex)
    sin_pw = np.zeros((Nt_p, 4), dtype=complex)
    sout_pw = np.zeros((Nt_p, 4), dtype=complex)
    I_dp = np.eye(D_p, dtype=complex)
    for iw, om in enumerate(w_p):
        G = np.linalg.inv(om * I_dp - H1_p)
        S1_pw[iw] = np.eye(4) - 1j * (W_p @ G @ W_p.conj().T)
        sin_pw[iw] = (G @ W_p.conj().T)[0, :]
        sout_pw[iw] = (W_p @ G)[:, 0]
    Lbar_freq = np.einsum("w,wlk,w->lk", np.conj(h_w), S1_pw, f_w) * dw_p
    M_freq = np.zeros((4, 4), dtype=complex)
    for c, (k1, k2) in enumerate(pairs_comp):
        A_c = np.convolve(sin_pw[:, k1] * f_w, sin_pw[:, k2] * f_w, mode="full") * dw_p
        for r, (l1, l2) in enumerate(pairs_comp):
            B_r = np.convolve(sout_pw[:, l1] * np.conj(h_w), sout_pw[:, l2] * np.conj(h_w), mode="full") * dw_p
            M_freq[r, c] = Lbar_freq[l1, k1] * Lbar_freq[l2, k2] + Lbar_freq[l1, k2] * Lbar_freq[l2, k1] + 2.0 * np.sum(K_p * A_c * B_r) * dw_p
    err_4p = float(np.max(np.abs(M_rk4 - M_freq)))
    assert err_4p < 1e-7, f"4-port RK4 vs factorized mismatch: {err_4p}"
    print(f"[0.1b] 4-port non-reciprocal N=1 cavity + 1 TLE (RK4 vs rank-1 factorized): max |M_err| = {err_4p:.2e}.")

    # 0.2 Theorem 0: Exact closed-form passive 1-TLE no-go proof (60 random freq-dependent M=5 networks)
    Nw_0 = 24
    sym_pairs = [(i, j) for i in range(Nw_0) for j in range(i, Nw_0)]
    Dsym = len(sym_pairs)
    U_cz = np.diag([1.0, 1.0, 1.0, -1.0])
    c_p = np.exp(-1j * np.pi / 6.0) / np.sqrt(3.0)
    c_m = np.exp(+1j * np.pi / 6.0) / np.sqrt(3.0)
    e_p = np.exp(+1j * np.pi / 3.0)
    e_m = np.exp(-1j * np.pi / 3.0)
    assert abs(c_p + c_m - 1.0) < 1e-15
    assert abs(c_p * e_p + c_m * e_m - 1.0) < 1e-15
    assert abs(c_p * e_p ** 2 + c_m * e_m ** 2) < 1e-15
    assert abs(abs(c_p) + abs(c_m) - 2.0 / np.sqrt(3.0)) < 1e-15

    def rand_U(n):
        Z = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        Q, R = np.linalg.qr(Z)
        return Q * (np.diag(R) / np.abs(np.diag(R)))

    max_id0, max_tr_lin0, max_vf2, max_tr_ee0 = 0.0, 0.0, 0.0, 0.0
    for _ in range(60):
        Mp = 5
        U_in = np.array([rand_U(Mp) for _ in range(Nw_0)])
        U_out = np.array([rand_U(Mp) for _ in range(Nw_0)])
        t_e = np.exp(1j * rng.uniform(0, 2 * np.pi, size=Nw_0))
        f_v = rng.normal(size=Nw_0) + 1j * rng.normal(size=Nw_0)
        f_v /= np.sqrt(np.sum(np.abs(f_v) ** 2))
        h_v = rng.normal(size=Nw_0) + 1j * rng.normal(size=Nw_0)
        h_v /= np.sqrt(np.sum(np.abs(h_v) ** 2))
        Q_s, _ = np.linalg.qr(rng.normal(size=(Dsym, 6)) + 1j * rng.normal(size=(Dsym, 6)))
        ph_s = np.exp(1j * rng.uniform(0, 2 * np.pi, size=Dsym))

        def apply_Se2(vec):
            v1 = ph_s * vec
            return v1 - 2.0 * Q_s @ (Q_s.conj().T @ v1)

        u_e, v_e = U_in[:, 0, :4], U_out[:, :4, 0]
        V_in = np.zeros((Dsym, 4), dtype=complex)
        V_out = np.zeros((Dsym, 4), dtype=complex)
        for col, (k1, k2) in enumerate(pairs_comp):
            for r, (i, j) in enumerate(sym_pairs):
                if i == j:
                    V_in[r, col] = np.sqrt(2.0) * u_e[i, k1] * u_e[i, k2] * f_v[i] * f_v[i]
                    V_out[r, col] = np.sqrt(2.0) * np.conj(v_e[i, k1] * v_e[i, k2]) * h_v[i] * h_v[i]
                else:
                    V_in[r, col] = (u_e[i, k1] * u_e[j, k2] + u_e[j, k1] * u_e[i, k2]) * f_v[i] * f_v[j]
                    V_out[r, col] = (np.conj(v_e[i, k1] * v_e[j, k2]) + np.conj(v_e[j, k1] * v_e[i, k2])) * h_v[i] * h_v[j]
        Se2_lin = np.array([t_e[i] * t_e[j] for (i, j) in sym_pairs])
        M_ee_lin = V_out.conj().T @ (Se2_lin[:, None] * V_in)
        M_ee_nl = V_out.conj().T @ np.column_stack([apply_Se2(V_in[:, c]) for c in range(4)])

        def M_lin_a(alpha):
            Lb = np.zeros((4, 4), dtype=complex)
            for iw in range(Nw_0):
                Dm = np.eye(Mp, dtype=complex)
                Dm[0, 0] = alpha * t_e[iw]
                Lb += np.conj(h_v[iw]) * f_v[iw] * (U_out[iw] @ Dm @ U_in[iw])[:4, :4]
            Mat = np.zeros((4, 4), dtype=complex)
            for r, (l1, l2) in enumerate(pairs_comp):
                for c, (k1, k2) in enumerate(pairs_comp):
                    Mat[r, c] = Lb[l1, k1] * Lb[l2, k2] + Lb[l1, k2] * Lb[l2, k1]
            return Mat

        M_ex = M_lin_a(1.0) - M_ee_lin + M_ee_nl
        M_dc = c_p * M_lin_a(e_p) + c_m * M_lin_a(e_m) + M_ee_nl
        max_id0 = max(max_id0, float(np.max(np.abs(M_ex - M_dc))))
        max_tr_lin0 = max(max_tr_lin0, abs(np.trace(U_cz @ M_lin_a(e_p))), abs(np.trace(U_cz @ M_lin_a(e_m))))
        max_vf2 = max(max_vf2, float(np.sum(np.abs(V_in) ** 2)), float(np.sum(np.abs(V_out) ** 2)))
        max_tr_ee0 = max(max_tr_ee0, abs(np.trace(U_cz @ M_ee_nl)))

    tr_ub = 4.0 * np.sqrt(2.0 / 3.0) + 0.5
    Fu_ub = (179.0 + 16.0 * np.sqrt(6.0)) / 240.0
    Fr90_ub = (tr_ub ** 2 + 3.6) / 18.0
    Favg90_ub = 1.0 - 0.72 + (tr_ub ** 2) / 20.0
    assert max_id0 < 1e-14 and max_tr_lin0 <= 2.0 * np.sqrt(2.0) + 1e-12
    assert max_vf2 <= 0.5 + 1e-12 and max_tr_ee0 <= 0.5 + 1e-12
    assert Fu_ub < 0.91 and Fr90_ub < 0.99 and Favg90_ub < 0.99
    print(f"[0.2a] Theorem 0 (ANY passive network + 1 physical TLE, 60 random freq-dep M=5): id err={max_id0:.2e}")
    print(f"       Exact closed-form bounds: |Tr(U_CZ^dag M)| <= {tr_ub:.6f}, F_unpost <= {Fu_ub:.6f},")
    print(f"       F_surv=F_deliv_ratio(eta_code>=0.90) <= {Fr90_ub:.6f} < 0.99, F_deliv_avg(eta_code>=0.90) <= {Favg90_ub:.6f} < 0.99.")

    # Explicit asymmetric-arm 1-ideal-NS-unit frontier (1 passive TLE + arbitrary passive linear optics)
    def F_asym_arm(phi1, phid, chi):
        aa = 0.5 * (np.exp(1j * phi1) + np.exp(1j * phid))
        bb = 0.5 * (np.exp(1j * (2.0 * phi1 + chi)) + np.exp(2j * phid))
        Fu = F_cz_haar(aa, bb)
        eta = eta_code_diag(aa, bb)
        return Fu, Fu / eta, eta

    res_aa = minimize(lambda p: -F_asym_arm(*p)[0], [0.56, 1.35, 2.36], method="Nelder-Mead", options={"xatol": 1e-12, "fatol": 1e-14})
    Fu_aa, Fr_aa, eta_aa = F_asym_arm(*res_aa.x)
    res_aa90 = minimize(
        lambda p: -F_asym_arm(*p)[1],
        res_aa.x,
        method="SLSQP",
        constraints={"type": "ineq", "fun": lambda p: F_asym_arm(*p)[2] - 0.90},
        options={"ftol": 1e-12, "maxiter": 400},
    )
    Fu_aa90, Fr_aa90, eta_aa90 = F_asym_arm(*res_aa90.x)
    assert abs(Fu_aa - 0.73142871) < 1e-6 and abs(Fr_aa90 - 0.81228) < 2e-3 and eta_aa90 >= 0.90 - 1e-7
    print(f"[0.2b] 1 ideal 1-mode NS unit + passive linear optics frontier (asymmetric-arm): "
          f"max F_unpost={Fu_aa:.6f} (eta_code={eta_aa:.5f}), F_surv(eta_code=0.90)={Fr_aa90:.6f} (eta_code={eta_aa90:.6f}).")

    # 0.3 Explicit 1-Emitter Passive Gate A: 1 symmetric 3-level V-emitter in N pol.-deg. cavities (diag(1,a,a,b))
    def check_V_iso(H0, kap):
        M = H0.shape[0]
        H1, H2_B, Adag_B, Aop_B = build_H1_H2_general(H0, kap)
        pairs_V = [(i, j) for i in range(M) for j in range(M) if not (i == 0 and j == 0)]
        idx_V = {p: k for k, p in enumerate(pairs_V)}
        D2_V = len(pairs_V)
        H2_V = np.zeros((D2_V, D2_V), dtype=complex)
        for col, (i, j) in enumerate(pairs_V):
            for p in range(M):
                if abs(H1[p, i]) > 0 and not (p == 0 and j == 0):
                    H2_V[idx_V[(p, j)], col] += H1[p, i]
            for q in range(M):
                if abs(H1[q, j]) > 0 and not (i == 0 and q == 0):
                    H2_V[idx_V[(i, q)], col] += H1[q, j]
        Adag_VH = np.zeros((D2_V, M), dtype=complex)
        Adag_VV = np.zeros((D2_V, M), dtype=complex)
        for k in range(M):
            if (M - 1, k) in idx_V:
                Adag_VH[idx_V[(M - 1, k)], k] = 1.0
            if (k, M - 1) in idx_V:
                Adag_VV[idx_V[(k, M - 1)], k] = 1.0
        Aop_VH, Aop_VV = Adag_VH.T, Adag_VV.T

        Nt_v, T_v = 600, 20.0
        dt_v = T_v / Nt_v
        tv = (np.arange(Nt_v) - Nt_v // 2) * dt_v
        fv = (np.exp(-0.5 * ((tv + 0.3) / 1.4) ** 2) * (1.0 + 0.4j * tv)).astype(complex)
        fv /= np.sqrt(np.sum(np.abs(fv) ** 2) * dt_v)
        hv = (np.exp(-0.5 * ((tv - 1.2) / 1.6) ** 2) * np.exp(-0.3j * tv)).astype(complex)
        hv /= np.sqrt(np.sum(np.abs(hv) ** 2) * dt_v)
        sk = np.sqrt(kap)
        ec = np.zeros(M, dtype=complex)
        ec[-1] = 1.0
        M1v, M2Bv, M2Vv = -1j * H1, -1j * H2_B, -1j * H2_V
        phi1 = np.zeros((Nt_v, M), dtype=complex)
        psi2B = np.zeros((Nt_v, H2_B.shape[0]), dtype=complex)
        psi2V = np.zeros((Nt_v, D2_V), dtype=complex)
        y1, y2B, y2V = np.zeros(M, dtype=complex), np.zeros(H2_B.shape[0], dtype=complex), np.zeros(D2_V, dtype=complex)
        for n in range(Nt_v - 1):
            f0, f1 = fv[n], fv[n + 1]
            fm = 0.5 * (f0 + f1)

            def rhs(a1, a2B, a2V, fval):
                return (
                    M1v @ a1 - sk * fval * ec,
                    M2Bv @ a2B - sk * np.sqrt(2.0) * fval * (Adag_B @ a1),
                    M2Vv @ a2V - sk * fval * (Adag_VH @ a1 + Adag_VV @ a1),
                )

            k1 = rhs(y1, y2B, y2V, f0)
            k2 = rhs(y1 + 0.5 * dt_v * k1[0], y2B + 0.5 * dt_v * k1[1], y2V + 0.5 * dt_v * k1[2], fm)
            k3 = rhs(y1 + 0.5 * dt_v * k2[0], y2B + 0.5 * dt_v * k2[1], y2V + 0.5 * dt_v * k2[2], fm)
            k4 = rhs(y1 + dt_v * k3[0], y2B + dt_v * k3[1], y2V + dt_v * k3[2], f1)
            y1 = y1 + (dt_v / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            y2B = y2B + (dt_v / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            y2V = y2V + (dt_v / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            phi1[n + 1], psi2B[n + 1], psi2V[n + 1] = y1, y2B, y2V

        qvec = np.zeros((Nt_v, M), dtype=complex)
        qv = np.zeros(M, dtype=complex)
        MTv = M1v.T
        hcv = np.conj(hv)
        for n in range(Nt_v - 1, 0, -1):
            h0, h1 = hcv[n], hcv[n - 1]
            hm = 0.5 * (h0 + h1)
            k1 = MTv @ qv + h0 * ec
            k2 = MTv @ (qv + 0.5 * dt_v * k1) + hm * ec
            k3 = MTv @ (qv + 0.5 * dt_v * k2) + hm * ec
            k4 = MTv @ (qv + dt_v * k3) + h1 * ec
            qv = qv + (dt_v / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            qvec[n - 1] = qv

        a_v = np.sum(hcv * (fv + sk * phi1[:, -1])) * dt_v
        dB = sk * (psi2B @ Aop_B.T) - np.sqrt(2.0) * sk * phi1[:, -1:] * phi1
        bB = a_v ** 2 + np.sqrt(2.0 * kap) * np.sum(hcv * np.sum(qvec * dB, axis=1)) * dt_v
        dVH = sk * (psi2V @ Aop_VH.T) - sk * phi1[:, -1:] * phi1
        dVV = sk * (psi2V @ Aop_VV.T) - sk * phi1[:, -1:] * phi1
        bV = a_v ** 2 + sk * np.sum(hcv * np.sum(qvec * (dVH + dVV), axis=1)) * dt_v
        return abs(bB - bV)

    iso_tests = [
        ("Bare V-emitter (N=0)", np.array([[0.0]]), 1.0),
        ("N=1 detuned cavity", np.array([[0.72, 1.0], [1.0, 0.0]]), 1.25),
        ("N=2 general Fano", np.array([[-0.5412, 1.0, -0.2898], [1.0, -0.4005, 0.5425], [-0.2898, 0.5425, 0.0]]), 0.8442),
        ("N=3 detuned chain", np.array([[0.4081, 1.0, 0.0, 0.0], [1.0, -0.2758, 0.6952, 0.0],
                                        [0.0, 0.6952, 0.0015, 0.9064], [0.0, 0.0, 0.9064, 0.0]]), 1.9432),
    ]
    max_iso_err = 0.0
    for nm, H0_i, kap_i in iso_tests:
        err_i = check_V_iso(H0_i, kap_i)
        max_iso_err = max(max_iso_err, err_i)
        assert err_i < 1e-14, f"V-emitter isomorphism failed on {nm}: {err_i}"
    print(f"[0.3a] Explicit 1-Emitter Passive Gate A (1 symmetric 3-level V-emitter + N=0..3 cavities, diag(1,a,a,b)): "
          f"exact RK4 isomorphism max |b_V - b_2lvl| = {max_iso_err:.2e}.")

    # Asymmetric bare V-emitter (gamma2 >> gamma1) escape hatch: exact collision check + scaling
    def collision_V_asym(g2, tau2, N_c=500, T_c=14.0):
        g1 = 1.0
        dt_c = T_c / N_c
        tc = (np.arange(N_c) - N_c // 2) * dt_c
        f1 = np.where(tc <= 0.0, np.sqrt(g1) * np.exp(0.5 * g1 * tc), 0.0).astype(complex)
        f1 /= np.sqrt(np.sum(np.abs(f1) ** 2) * dt_c)
        f2 = np.exp(-0.5 * (tc / tau2) ** 2).astype(complex)
        f2 /= np.sqrt(np.sum(np.abs(f2) ** 2) * dt_c)
        f1b, f2b = f1 * np.sqrt(dt_c), f2 * np.sqrt(dt_c)
        def ix(a, h, v): return a * 4 + h * 2 + v
        Gc = np.zeros((12, 12), dtype=complex)
        g1d, g2d = np.sqrt(g1 * dt_c), np.sqrt(g2 * dt_c)
        for v in [0, 1]:
            Gc[ix(0, 1, v), ix(1, 0, v)] += g1d; Gc[ix(1, 0, v), ix(0, 1, v)] -= g1d
        for h in [0, 1]:
            Gc[ix(0, h, 1), ix(2, h, 0)] += g2d; Gc[ix(2, h, 0), ix(0, h, 1)] -= g2d
        Uc = expm(Gc)
        B1 = Uc[np.ix_([ix(0, 1, 0), ix(1, 0, 0)], [ix(0, 1, 0), ix(1, 0, 0)])]
        B2 = Uc[np.ix_([ix(0, 0, 1), ix(2, 0, 0)], [ix(0, 0, 1), ix(2, 0, 0)])]
        B12 = Uc[np.ix_([ix(0, 1, 1), ix(1, 0, 1), ix(2, 1, 0)], [ix(0, 1, 1), ix(1, 0, 1), ix(2, 1, 0)])]
        c1, c2 = 0.0j, 0.0j
        f1o, f2o = np.zeros(N_c, dtype=complex), np.zeros(N_c, dtype=complex)
        psi_o = np.zeros((N_c, N_c), dtype=complex)
        hp, vp, ha2, va1 = np.zeros(N_c, dtype=complex), np.zeros(N_c, dtype=complex), np.zeros(N_c, dtype=complex), np.zeros(N_c, dtype=complex)
        a1i, a2i = 0.0j, 0.0j
        for n in range(N_c):
            o1 = B1 @ np.array([f1b[n], c1]); f1o[n], c1 = o1[0], o1[1]
            o2 = B2 @ np.array([f2b[n], c2]); f2o[n], c2 = o2[0], o2[1]
            if n > 0:
                oB = B2 @ np.vstack([hp[:n] * f2b[n], ha2[:n]]); psi_o[:n, n], ha2[:n] = oB[0], oB[1]
                oC = B1 @ np.vstack([vp[:n] * f1b[n], va1[:n]]); psi_o[n, :n], va1[:n] = oC[0], oC[1]
            oD = B1 @ np.array([f1b[n], a1i]); oE = B2 @ np.array([f2b[n], a2i])
            oF = B12 @ np.array([f1b[n] * f2b[n], a1i * f2b[n], a2i * f1b[n]])
            psi_o[n, n], va1[n], ha2[n] = oF[0], oF[1], oF[2]
            hp[n], a1i = oD[0], oD[1]; vp[n], a2i = oE[0], oE[1]
        b_c = float(np.real(np.sum(np.conj(np.outer(f1o, f2o)) * psi_o)))
        return b_c, F_cz_haar(1.0, b_c)

    b_col20, F_col20 = collision_V_asym(20.0, 0.25)
    assert F_col20 > 0.85
    asym_res = {}
    for g2 in [10.0, 100.0, 2000.0]:
        best_a = (0.0, 0.0, 0.0)
        for tau2 in np.geomspace(1.0 / g2, 1.5, 60):
            Lg = max(16.0 * tau2, 24.0 / g2)
            Ng = 1024
            dtg = Lg / Ng
            tg = (np.arange(Ng) - Ng // 2) * dtg
            wg = 2.0 * np.pi * np.fft.fftfreq(Ng, d=dtg)
            c1sq = np.exp(-np.abs(tg))
            f2g = np.exp(-0.5 * (tg / tau2) ** 2)
            f2g /= np.sqrt(np.sum(f2g ** 2) * dtg)
            c2g = np.fft.ifft((-np.sqrt(g2) / (0.5 * g2 + 1j * wg)) * np.fft.fft(f2g)).real
            b_d = 1.0 - 0.5 * (1.0 + g2) * float(np.sum(c1sq * (c2g ** 2)) * dtg)
            F_d = F_cz_haar(1.0, b_d)
            if F_d > best_a[0]:
                best_a = (F_d, b_d, tau2)
        asym_res[g2] = best_a
    assert asym_res[2000.0][0] > 0.99
    print(f"[0.3b] Passive asymmetric bare 3-level V-emitter escape hatch (non-identical bandwidths): "
          f"collision g2/g1=20 -> F={F_col20:.5f}; analytic g2/g1=100 -> F={asym_res[100.0][0]:.5f}, "
          f"g2/g1=2000 -> F={asym_res[2000.0][0]:.5f} (bw ratio ~{1.0/asym_res[2000.0][2]:.1f}x).")

    # 0.4 Explicit 1-Emitter Switched Gate B (1 physical TLE + 2 active optical switches): exact HOM & DeltaT
    U_bs = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2.0)
    hom_ud = U_bs[0, 0] * U_bs[1, 1] + U_bs[0, 1] * U_bs[1, 0]
    assert abs(hom_ud) < 1e-15

    N_o, L_o = 512, 48.0
    dt_o = L_o / N_o
    t_o = (np.arange(N_o) - N_o // 2) * dt_o
    w_o = 2.0 * np.pi * np.fft.fftfreq(N_o, d=dt_o)
    Lc_o, LcT_o = -1.0 / (0.5 + 1j * w_o), -1.0 / (0.5 - 1j * w_o)
    Lq_o, LqT_o = 1.0 / (0.5 - 1j * w_o), 1.0 / (0.5 + 1j * w_o)
    c0_o = (np.sqrt(3.0) / 2.0) / np.cosh(0.5 * t_o)
    f0_o = -(np.fft.ifft(1j * w_o * np.fft.fft(c0_o)) + 0.5 * c0_o).real
    g0_o = (f0_o + c0_o).real

    def obj_bare_g(x):
        fr, gr = x[:N_o].astype(complex), x[N_o:].astype(complex)
        nf, ng = np.sqrt(np.sum(np.abs(fr) ** 2) * dt_o), np.sqrt(np.sum(np.abs(gr) ** 2) * dt_o)
        f, g = fr / nf, gr / ng
        fh, gh = np.fft.fft(f), np.fft.fft(g)
        c, q = np.fft.ifft(Lc_o * fh), np.fft.ifft(Lq_o * gh)
        fo = f + c
        a = np.sum(g * fo) * dt_o
        b = a ** 2 + 2.0 * np.sum(c * (q ** 2) * f) * dt_o
        z = 1.0 + 2.0 * a - b
        F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
        da = (np.conj(z) + np.conj(a)) / 10.0
        db = (-np.conj(z) + np.conj(b)) / 20.0
        eff = da + 2.0 * a * db
        Gf = eff * (g + np.fft.ifft(LcT_o * gh)) + db * 2.0 * (np.fft.ifft(LcT_o * np.fft.fft((q ** 2) * f)) + c * (q ** 2))
        Gg = eff * fo + db * 2.0 * np.fft.ifft(LqT_o * np.fft.fft(2.0 * c * q * f))
        gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
        gf_r = (gf - np.real(np.sum(np.conj(gf) * f) * dt_o) * f) * (dt_o / nf)
        gg_r = (gg - np.real(np.sum(np.conj(gg) * g) * dt_o) * g) * (dt_o / ng)
        return -F, -np.concatenate([gf_r.real, gg_r.real])

    res_b = minimize(obj_bare_g, np.concatenate([f0_o, g0_o]), jac=True, method="L-BFGS-B",
                     options={"maxiter": 1500, "ftol": 1e-15, "gtol": 1e-11})
    f_opt = res_b.x[:N_o]
    f_opt /= np.sqrt(np.sum(f_opt ** 2) * dt_o)
    h_opt = res_b.x[N_o:]
    h_opt /= np.sqrt(np.sum(h_opt ** 2) * dt_o)
    F_inf = float(-res_b.fun)
    t_f = float(np.sum(t_o * f_opt ** 2) * dt_o)
    t_h = float(np.sum(t_o * h_opt ** 2) * dt_o)
    print(f"[0.4] Explicit 1-Emitter Switched Gate B (1 bare TLE + 2 active switches; HOM |1_u,1_d|={abs(hom_ud):.1e}):")
    for dT in [10.0, 16.0, 20.0, 24.0]:
        Win = (np.abs(t_o - t_f) <= 0.5 * dT).astype(float)
        Wout = (np.abs(t_o - t_h) <= 0.5 * dT).astype(float)
        fw, hw = Win * f_opt, Wout * h_opt
        cw = np.fft.ifft(Lc_o * np.fft.fft(fw)).real
        qw = np.fft.ifft(Lq_o * np.fft.fft(hw)).real
        f1w = fw + cw
        a_w = float(np.sum(hw * f1w) * dt_o)
        b_w = float(a_w ** 2 + 2.0 * np.sum(cw * (qw ** 2) * fw) * dt_o)
        eta1 = float(np.sum((Wout * f1w) ** 2) * dt_o)
        q_w2f1 = np.fft.ifft(Lq_o * np.fft.fft((Wout ** 2) * f1w)).real
        IW = np.fft.ifft((1.0 / (1.0 - 1j * w_o)) * np.fft.fft(Wout ** 2)).real
        eta2 = float(eta1 ** 2 - 4.0 * np.sum((Wout ** 2) * f1w * (cw ** 2) * q_w2f1) * dt_o + 2.0 * np.sum((Wout ** 2) * (cw ** 4) * IW) * dt_o)
        eta_bar = (1.0 + 2.0 * eta1 + eta2) / 4.0
        F_w = F_cz_haar(a_w, b_w)
        if dT == 24.0:
            assert abs(F_inf - F_w) < 2e-5 and eta_bar > 0.99998
        print(f"      DeltaT={dT:4.1f}/gamma: F_CZ={F_w:.6f} (loss={F_inf-F_w:.2e}), eta1={eta1:.6f}, eta2={eta2:.6f}, eta_bar={eta_bar:.6f}")

    Win_s = 0.5 * (np.tanh((12.0 - np.abs(t_o - t_f)) / 0.5) + 1.0)
    Wout_s = 0.5 * (np.tanh((12.0 - np.abs(t_o - t_h)) / 0.5) + 1.0)
    fw_s, hw_s = Win_s * f_opt, Wout_s * h_opt
    cw_s = np.fft.ifft(Lc_o * np.fft.fft(fw_s)).real
    qw_s = np.fft.ifft(Lq_o * np.fft.fft(hw_s)).real
    a_ws = float(np.sum(hw_s * (fw_s + cw_s)) * dt_o)
    b_ws = float(a_ws ** 2 + 2.0 * np.sum(cw_s * (qw_s ** 2) * fw_s) * dt_o)
    F_ws = F_cz_haar(a_ws, b_ws)
    assert abs(F_inf - F_ws) < 2e-5
    print(f"      Smooth switch (DeltaT=24/gamma, tau_r=0.5/gamma): F_CZ={F_ws:.6f} (loss={F_inf-F_ws:.2e}).")

    # 0.5 Passive frequency-multiplexed 1 bare TLE escape hatch (disjoint spectra w > 0, w < 0)
    N_fm, W_fm = 512, 24.0
    dw_fm = W_fm / N_fm
    w_fm = (np.arange(N_fm) - N_fm // 2 + 0.5) * dw_fm
    pos, neg = w_fm > 0, w_fm < 0
    t_fm = (w_fm - 0.5j) / (w_fm + 0.5j)
    se_fm = 1.0 / (w_fm + 0.5j)
    E_fm = 2.0 * w_fm[0] + np.arange(2 * N_fm - 1) * dw_fm
    K_fm = (1j / (2.0 * np.pi)) * (E_fm + 1j)
    M2_fm, M4_fm = 2 * N_fm, 4 * N_fm
    Nh_fm = N_fm // 2

    def conv_fm(u, v):
        return np.fft.ifft(np.fft.fft(u, n=M2_fm) * np.fft.fft(v, n=M2_fm))[: 2 * N_fm - 1] * dw_fm

    def corr_fm(C, u):
        return np.fft.ifft(np.fft.fft(C, n=M4_fm) * np.fft.fft(u[::-1], n=M4_fm))[N_fm - 1 : 2 * N_fm - 1] * (dw_fm ** 2)

    def eval_fm(x):
        f1v = np.zeros(N_fm, dtype=complex); f1v[pos] = x[0:Nh_fm] + 1j * x[Nh_fm:2*Nh_fm]
        f2v = np.zeros(N_fm, dtype=complex); f2v[neg] = x[2*Nh_fm:3*Nh_fm] + 1j * x[3*Nh_fm:4*Nh_fm]
        g1v = np.zeros(N_fm, dtype=complex); g1v[pos] = x[4*Nh_fm:5*Nh_fm] + 1j * x[5*Nh_fm:6*Nh_fm]
        g2v = np.zeros(N_fm, dtype=complex); g2v[neg] = x[6*Nh_fm:7*Nh_fm] + 1j * x[7*Nh_fm:8*Nh_fm]
        nf1, nf2 = np.sqrt(np.sum(np.abs(f1v)**2)*dw_fm), np.sqrt(np.sum(np.abs(f2v)**2)*dw_fm)
        ng1, ng2 = np.sqrt(np.sum(np.abs(g1v)**2)*dw_fm), np.sqrt(np.sum(np.abs(g2v)**2)*dw_fm)
        f1n, f2n, g1n, g2n = f1v/nf1, f2v/nf2, g1v/ng1, g2v/ng2
        a1 = np.sum(g1n * t_fm * f1n) * dw_fm
        a2 = np.sum(g2n * t_fm * f2n) * dw_fm
        sf1, sf2, sg1, sg2 = se_fm*f1n, se_fm*f2n, se_fm*g1n, se_fm*g2n
        A, B = conv_fm(sf1, sf2), conv_fm(sg1, sg2)
        b = a1 * a2 + 2.0 * np.sum(K_fm * A * B) * dw_fm
        z = 1.0 + a1 + a2 - b
        F = float((abs(z)**2 + 1.0 + abs(a1)**2 + abs(a2)**2 + abs(b)**2) / 20.0)
        d1, d2, db = (np.conj(z) + np.conj(a1))/20.0, (np.conj(z) + np.conj(a2))/20.0, (-np.conj(z) + np.conj(b))/20.0
        e1, e2 = d1 + a2*db, d2 + a1*db
        Gf1 = e1*(g1n*t_fm*dw_fm) + db*(2.0*se_fm*corr_fm(K_fm*B, sf2))
        Gf2 = e2*(g2n*t_fm*dw_fm) + db*(2.0*se_fm*corr_fm(K_fm*B, sf1))
        Gg1 = e1*(f1n*t_fm*dw_fm) + db*(2.0*se_fm*corr_fm(K_fm*A, sg2))
        Gg2 = e2*(f2n*t_fm*dw_fm) + db*(2.0*se_fm*corr_fm(K_fm*A, sg1))
        def pr(G, u, nu, msk):
            g = 2.0 * np.conj(G)
            return ((g - np.real(np.sum(np.conj(g)*u))*(u*dw_fm)) / nu)[msk]
        pf1, pf2, pg1, pg2 = pr(Gf1, f1n, nf1, pos), pr(Gf2, f2n, nf2, neg), pr(Gg1, g1n, ng1, pos), pr(Gg2, g2n, ng2, neg)
        grad = np.concatenate([pf1.real, pf1.imag, pf2.real, pf2.imag, pg1.real, pg1.imag, pg2.real, pg2.imag])
        return -F, -grad, (F, a1, a2, b, f1n, f2n)

    rng_fm = np.random.default_rng(1)
    f1_0 = np.exp(-0.5 * ((w_fm[pos] - 0.5) / 0.5) ** 2) * (1.0 + 0.05j * rng_fm.normal(size=Nh_fm))
    f2_0 = np.exp(-0.5 * ((w_fm[neg] + 0.5) / 0.5) ** 2) * (1.0 + 0.05j * rng_fm.normal(size=Nh_fm))
    g1_0, g2_0 = np.conj(t_fm[pos] * f1_0), np.conj(t_fm[neg] * f2_0)
    x0_fm = np.concatenate([f1_0.real, f1_0.imag, f2_0.real, f2_0.imag, g1_0.real, g1_0.imag, g2_0.real, g2_0.imag])
    res_fm = minimize(lambda x: eval_fm(x)[:2], x0_fm, jac=True, method="L-BFGS-B", options={"maxiter": 600, "ftol": 1e-14})
    _, _, (F_fm, a1_fm, a2_fm, b_fm, f1_opt, f2_opt) = eval_fm(res_fm.x)
    psi_in_fm = (np.outer(f1_opt, f2_opt) + np.outer(f2_opt, f1_opt)) / np.sqrt(2.0)
    A_sym_fm = np.sqrt(2.0) * np.convolve(se_fm * f1_opt, se_fm * f2_opt, mode="full") * dw_fm
    idx_fm = np.arange(N_fm)[:, None] + np.arange(N_fm)[None, :]
    psi_out_fm = np.outer(t_fm, t_fm) * psi_in_fm + np.outer(se_fm, se_fm) * K_fm[idx_fm] * A_sym_fm[idx_fm]
    norm2_fm = float(np.sum(np.abs(psi_out_fm) ** 2) * (dw_fm ** 2))
    mask_sp = np.outer(pos, neg) | np.outer(neg, pos)
    eta2_fm = float(np.sum(np.abs(psi_out_fm[mask_sp]) ** 2) * (dw_fm ** 2))
    eta_bar_fm = (3.0 + eta2_fm) / 4.0
    assert abs(norm2_fm - 1.0) < 1e-3 and abs(F_fm - 0.700612) < 5e-4
    print(f"[0.5] Passive frequency-multiplexed 1 bare TLE (disjoint w>0, w<0): F_unpost={F_fm:.6f}, "
          f"eta2_split={eta2_fm:.5f}, eta_bar={eta_bar_fm:.5f}, F_ratio={F_fm/eta_bar_fm:.6f} (norm2={norm2_fm:.5f}).")
    print(f"      Section 0 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 1: Bare Chiral Emitter in the SPECIFIC diag(1, a, a, b) Circuit
# (Applies ONLY to circuits realizing M = diag(1, a, a, b) with a bare chiral
#  NS scattering kernel: 1 passive symmetric 3-level V-emitter [Gate A, N=0],
#  1 bare TLE + 2 active switches [Gate B, N=0], or 2 passive bare TLEs
#  [unmultiplexed dual-arm KLM]. NOT a general no-go for arbitrary passive
#  linear optical networks around 1 bare V-emitter.)
# ---------------------------------------------------------------------------
def verify_section_1_bare_emitter():
    print("=" * 78)
    print("SECTION 1: Bare Chiral Emitter in Specific diag(1,a,a,b) Circuit (Thms 1 & 2)")
    print("=" * 78)
    t0 = time.time()

    K4 = 1.5
    K6 = 256.0 / (27.0 * np.pi ** 2)
    sK6 = np.sqrt(K6)

    N = 2048
    L = 56.0
    dt = L / N
    t = (np.arange(N) - N // 2) * dt
    w = 2.0 * np.pi * np.fft.fftfreq(N, d=dt)

    Lc = -1.0 / (0.5 + 1j * w)
    Lq = 1.0 / (0.5 - 1j * w)
    S1 = (1j * w - 0.5) / (1j * w + 0.5)

    def H1_inner(u, v):
        uh, vh = np.fft.fft(u), np.fft.fft(v)
        return np.sum(np.conj(uh) * vh * (w ** 2 + 0.25)) * dt / N

    def Hm1_norm(g):
        gh = np.fft.fft(g)
        return float(np.sqrt(np.sum(np.abs(gh) ** 2 / (w ** 2 + 0.25)) * dt / N))

    c_sol = (np.sqrt(3.0) / 2.0) / np.cosh(0.5 * t)
    cp_sol = np.fft.ifft(1j * w * np.fft.fft(c_sol))
    f_sol = -(cp_sol + 0.5 * c_sol)
    f1_sol = f_sol + c_sol
    h_sol = f1_sol.copy()
    q_sol = np.fft.ifft(Lq * np.fft.fft(np.conj(h_sol)))
    a_sol = np.sum(np.conj(h_sol) * f1_sol) * dt
    b_sol = a_sol ** 2 + 2.0 * np.sum(c_sol * (q_sol ** 2) * f_sol) * dt
    F_sol = F_cz_haar(a_sol, b_sol)
    eta_sol = eta_code_diag(a_sol, b_sol)
    assert abs(a_sol - 1.0) < 1e-10 and abs(b_sol - (-0.5)) < 1e-10 and abs(F_sol - 31.0 / 40.0) < 1e-10
    print(f"[1.1] Sech soliton [diag(1,a,a,b)]: a={a_sol.real:.10f}, b={b_sol.real:.10f}, "
          f"F_CZ={F_sol:.10f} (=31/40=0.775), eta_code={eta_sol:.4f}, F_surv={F_sol/eta_sol:.5f}")

    rng = np.random.default_rng(1234)
    max_id_err, max_g_ratio, max_perp_ratio, max_db_ratio = 0.0, 0.0, 0.0, 0.0
    for trial in range(100):
        def rand_pulse():
            p = np.zeros(N, dtype=complex)
            for _ in range(5):
                p += (rng.normal() + 1j * rng.normal()) * np.exp(
                    -0.5 * ((t - rng.uniform(-3.0, 3.0)) / rng.uniform(0.6, 2.5)) ** 2
                    + 1j * rng.uniform(-2.0, 2.0) * t
                )
            return p / np.sqrt(np.sum(np.abs(p) ** 2) * dt)

        f = f_sol if trial == 0 else rand_pulse()
        h = rand_pulse()
        c = np.fft.ifft(Lc * np.fft.fft(f))
        q = np.fft.ifft(Lq * np.fft.fft(np.conj(h)))
        f1 = np.fft.ifft(S1 * np.fft.fft(f))
        a_dir = np.sum(np.conj(h) * f1) * dt
        a_H1 = H1_inner(np.conj(q), c)
        b_1 = a_dir ** 2 + 2.0 * np.sum(c * (q ** 2) * f) * dt
        b_2 = a_dir ** 2 - 2.0 * np.sum((c ** 2) * q * np.conj(h)) * dt
        max_id_err = max(max_id_err, abs(a_dir - a_H1), abs(b_1 - b_2), abs(H1_inner(c, c) - 1.0))

        ww = q - a_dir * np.conj(c)
        s_val = float(np.sqrt(max(0.0, H1_inner(ww, ww).real)))
        r = np.abs(c)
        A_val = float(H1_inner(r, r).real)
        dr = float(np.sum(r ** 4) * dt)
        b0 = 1.0 + 2.0 * np.sum(c * (np.conj(c) ** 2) * f) * dt
        y_val = float(b0.imag)
        assert dr <= 1.5 * A_val ** 2 + 1e-9
        assert y_val ** 2 <= 4.0 * max(0.0, 1.0 - A_val) * min(K6 * A_val ** 3, A_val * dr) + 1e-9

        g_fn = 4.0 * (r ** 2) * f
        proj = np.sum(g_fn * np.conj(c)) * dt
        max_id_err = max(max_id_err, abs(proj - 2.0 * (b0 - 1.0)))

        g_norm = Hm1_norm(g_fn)
        perp_norm = float(np.sqrt(max(0.0, g_norm ** 2 - 4.0 * (dr ** 2 + y_val ** 2))))
        u1_bnd = np.sqrt((16.0 / 9.0) * min(K6 * A_val ** 3, A_val * dr) + (32.0 / 9.0) * np.sqrt(K4) * (dr ** 1.5))
        u2_bnd = (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A_val)) * min(sK6 * A_val, np.sqrt(dr))
        g_bnd = min(4.0 * sK6 * A_val, u1_bnd + u2_bnd)
        perp_bnd = float(np.sqrt(max(0.0, g_bnd ** 2 - 4.0 * (dr ** 2 + y_val ** 2))))

        max_g_ratio = max(max_g_ratio, g_norm / (g_bnd + 1e-15))
        if perp_bnd > 1e-9:
            max_perp_ratio = max(max_perp_ratio, perp_norm / perp_bnd)
        R1_bnd = abs(a_dir) * s_val * perp_bnd + 2.0 * sK6 * A_val * (s_val ** 2)
        db = b_1 - (a_dir ** 2) * b0
        max_db_ratio = max(max_db_ratio, abs(db) / (R1_bnd + 1e-15))

    assert max_id_err < 1e-11 and max_g_ratio <= 1.0 + 1e-9 and max_perp_ratio <= 1.0 + 1e-9 and max_db_ratio <= 1.0 + 1e-9
    print(f"[1.2] 100 random complex pulses: max_id_err={max_id_err:.2e}, max(||g||/bnd)={max_g_ratio:.5f}, "
          f"max(||P_perp g||/bnd)={max_perp_ratio:.5f}, max(|db|/R1)={max_db_ratio:.5f}")

    c1_ub = 12.0 + 8.0 / (np.pi ** 2) + 8.0 / np.pi
    drs_c2 = np.linspace(0.0, 2.0 / 3.0, 2000)
    c2_ub = float(np.max(
        12.0 - 6.0 * drs_c2 + 2.0 * drs_c2 ** 2 + drs_c2 ** 2 / (1.0 - drs_c2)
        + 2.0 * np.minimum(drs_c2, 4.0 / np.pi ** 2)
        + 3.0 * np.sqrt(3.0) * np.minimum(np.sqrt(drs_c2), 2.0 / np.pi)
    ))
    c3a_ub = 8.0 + 2.0 * 0.88 + 2.0 * (0.88 ** 2) + 8.0 / np.pi ** 2 + 6.0 * np.sqrt(3.0) / np.pi
    t0_tan = 0.20
    g0_tan = np.sqrt(t0_tan) * (2.0 - t0_tan) ** 1.5
    gp0_tan = np.sqrt(2.0 - t0_tan) * (1.0 - 2.0 * t0_tan) / np.sqrt(t0_tan)
    ts_grid = np.linspace(0.0, 1.0, 500)
    c3b_ub = 0.0
    for uv in np.linspace(np.sqrt(0.88 / 1.5), 0.86, 400):
        dr_u = 1.5 * uv ** 2
        y_u = 2.0 * np.sqrt(K6 * uv ** 3 * (1.0 - uv))
        vals = (8.0 + 2.0 * dr_u + 2.0 * dr_u ** 2 + 2.0 * y_u ** 2
                - 4.0 * ts_grid * (dr_u * (3.0 - ts_grid) - (2.0 - ts_grid))
                + 4.0 * y_u * (g0_tan + gp0_tan * (ts_grid - t0_tan)))
        c3b_ub = max(c3b_ub, float(np.max(vals)))
    us_c3c = np.linspace(0.85, 1.0, 2000)
    c3c_vals = 8.0 + 3.0 * us_c3c ** 2 + 4.5 * us_c3c ** 4 + (2.0 + 8.0 / (4.5 * us_c3c ** 2 - 2.0)) * 4.0 * K6 * (us_c3c ** 3) * (1.0 - us_c3c)
    c3c_ub = float(np.max(c3c_vals))
    assert c1_ub < 15.5 and c2_ub < 15.5 and c3a_ub < 15.5 and c3b_ub < 15.5 and abs(c3c_ub - 15.5) < 1e-12
    assert float(np.max(c3c_vals[:-1])) < 15.5
    print(f"[1.3] Theorem 1 [diag(1,a,a,b) bare emitter, |a|=1] algebraic cases (all <= 15.5 => F_CZ <= 31/40 = 0.775): "
          f"C1={c1_ub:.4f}, C2={c2_ub:.4f}, C3a={c3a_ub:.4f}, C3b={c3b_ub:.4f}, C3c={c3c_ub:.6f} (strict <15.5 for u<1)")

    def circle_intersections(c1, r1, c2, r2):
        d = abs(c2 - c1)
        if d < 1e-13 or d > r1 + r2 + 1e-12 or d < abs(r1 - r2) - 1e-12:
            return []
        aa = (r1 ** 2 - r2 ** 2 + d ** 2) / (2.0 * d)
        hh = np.sqrt(max(0.0, r1 ** 2 - aa ** 2))
        uu = (c2 - c1) / d
        p0 = c1 + aa * uu
        return [p0 + 1j * hh * uu, p0 - 1j * hh * uu]

    def exact_max_3disks(z, c1, R1, c2, R2):
        ww = z / 2.0
        disks = [(0.0 + 0j, 1.0), (c1, R1), (c2, R2)]
        cands = []
        for cc, RR in disks:
            dd = cc - ww
            cands.append(cc + RR * (dd / abs(dd) if abs(dd) > 1e-13 else 1.0))
        for i in range(3):
            for j in range(i + 1, 3):
                cands.extend(circle_intersections(disks[i][0], disks[i][1], disks[j][0], disks[j][1]))
        best = 0.0
        for bb in cands:
            if abs(bb) <= 1.0 + 1e-9 and abs(bb - c1) <= R1 + 1e-9 and abs(bb - c2) <= R2 + 1e-9:
                val = abs(z - bb) ** 2 + abs(bb) ** 2
                if val > best:
                    best = val
        return best

    def box_ub_5d(box, real_only=False):
        r0, r1, p0, p1, A0, A1, d0, d1, y0, y1 = box
        d1 = min(d1, 1.5 * A1 ** 2)
        if d0 > d1 + 1e-12:
            return -1.0
        A0 = max(A0, np.sqrt(2.0 * d0 / 3.0))
        if A0 > A1 + 1e-12:
            return -1.0
        ym_hi = 0.0 if real_only else 2.0 * np.sqrt(max(0.0, 1.0 - A0) * min(K6 * A1 ** 3, A1 * d1))
        y0 = max(y0, -ym_hi)
        y1 = min(y1, ym_hi)
        if y0 > y1 + 1e-12:
            return -1.0

        c_hi = np.cos(p0)
        z_hi = np.sqrt(max(0.0, 1.0 + 4.0 * r1 ** 2 + 4.0 * (r1 if c_hi >= 0 else r0) * c_hi))
        triv = ((z_hi + 1.0) ** 2 + 2.0 + 2.0 * r1 ** 2) / 20.0
        if triv < 0.925:
            return triv

        s_hi = np.sqrt(max(0.0, 1.0 - r0 ** 2))
        y_abs_lo = 0.0 if (y0 <= 0.0 <= y1) else min(abs(y0), abs(y1))
        u1_hi = np.sqrt((16.0 / 9.0) * min(K6 * A1 ** 3, A1 * d1) + (32.0 / 9.0) * np.sqrt(1.5) * (d1 ** 1.5))
        u2_hi = 0.0 if real_only else (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A0)) * min(sK6 * A1, np.sqrt(d1))
        g_hi = min(4.0 * sK6 * A1, u1_hi + u2_hi)
        perp_hi = np.sqrt(max(0.0, g_hi ** 2 - 4.0 * (d0 ** 2 + y_abs_lo ** 2)))
        R1_hi = r1 * s_hi * perp_hi + 2.0 * sK6 * A1 * (s_hi ** 2)
        R2_hi = 2.0 * sK6 * np.sqrt(A1)

        rm, pm, dm, ym = 0.5 * (r0 + r1), 0.5 * (p0 + p1), 0.5 * (d0 + d1), 0.5 * (y0 + y1)
        a_m = rm * np.exp(-1j * pm)
        z_m = 1.0 + 2.0 * a_m
        b0_m = (1.0 - dm) + 1j * ym
        c1_m = (a_m ** 2) * b0_m
        c2_m = a_m ** 2

        eps_a = 0.5 * (r1 - r0) + r1 * 0.5 * (p1 - p0)
        eps_z = 2.0 * eps_a
        eps_a2 = (r1 + rm) * 0.5 * (r1 - r0) + (r1 ** 2) * (p1 - p0)
        eps_b0 = np.hypot(0.5 * (d1 - d0), 0.5 * (y1 - y0))
        eps_c1 = eps_a2 * abs(b0_m) + (r1 ** 2) * eps_b0

        val_m = exact_max_3disks(z_m, c1_m, R1_hi + eps_c1, c2_m, R2_hi + eps_a2)
        val_hi = val_m + 2.0 * eps_z * (abs(z_m) + 1.0) + eps_z ** 2
        return (val_hi + 1.0 + 2.0 * (r1 ** 2)) / 20.0

    def certify_threshold(thresh, real_only=False, max_nodes=120000):
        init = (
            (0.0, 1.0, 0.0, np.pi, 1.0, 1.0, 0.0, 1.5, 0.0, 0.0)
            if real_only
            else (0.0, 1.0, 0.0, np.pi, 0.0, 1.0, 0.0, 1.5, -2.0 / np.pi, 2.0 / np.pi)
        )
        stack = [init]
        nodes = 0
        while stack and nodes < max_nodes:
            box = stack.pop()
            nodes += 1
            r0, r1, p0, p1, A0, A1, d0, d1, y0, y1 = box
            d1 = min(d1, 1.5 * A1 ** 2)
            if d0 > d1 + 1e-12:
                continue
            A0 = max(A0, np.sqrt(2.0 * d0 / 3.0))
            if A0 > A1 + 1e-12:
                continue
            ym_hi = 0.0 if real_only else 2.0 * np.sqrt(max(0.0, 1.0 - A0) * min(K6 * A1 ** 3, A1 * d1))
            y0 = max(y0, -ym_hi)
            y1 = min(y1, ym_hi)
            if y0 > y1 + 1e-12:
                continue
            box = (r0, r1, p0, p1, A0, A1, d0, d1, y0, y1)
            ub = box_ub_5d(box, real_only)
            if ub <= thresh:
                continue
            s_hi = np.sqrt(max(0.0, 1.0 - r0 ** 2))
            s_lo = np.sqrt(max(0.0, 1.0 - r1 ** 2))
            slacks = [
                (2.5 * (s_hi - s_lo) + 2.0 * (r1 - r0), 0),
                (2.5 * r1 * (p1 - p0), 1),
                (0.0 if real_only else 2.8 * (np.sqrt(max(0.0, 1.0 - A0)) - np.sqrt(max(0.0, 1.0 - A1))) + 2.0 * (A1 - A0), 2),
                (1.8 * (d1 - d0), 3),
                (0.0 if real_only else 1.5 * (y1 - y0), 4),
            ]
            _, dim = max(slacks)
            b1, b2 = list(box), list(box)
            mid = 0.5 * (box[2 * dim] + box[2 * dim + 1])
            b1[2 * dim + 1] = mid
            b2[2 * dim] = mid
            stack.append(tuple(b1))
            stack.append(tuple(b2))
        return len(stack) == 0, nodes

    ok_real, nodes_real = certify_threshold(0.929, real_only=True)
    ok_cplx, nodes_cplx = certify_threshold(0.980, real_only=False)
    assert ok_real and ok_cplx

    def eval_thm2_pt(r_a, phi, A_v, frac_dr, frac_y):
        s_v = np.sqrt(max(0.0, 1.0 - r_a ** 2))
        a_v = r_a * np.exp(-1j * phi)
        z_v = 1.0 + 2.0 * a_v
        dr_v = frac_dr * 1.5 * (A_v ** 2)
        ym_v = 2.0 * np.sqrt(max(0.0, 1.0 - A_v) * min(K6 * A_v ** 3, A_v * dr_v))
        y_v = frac_y * ym_v
        u1_v = np.sqrt((16.0 / 9.0) * min(K6 * A_v ** 3, A_v * dr_v) + (32.0 / 9.0) * np.sqrt(1.5) * (dr_v ** 1.5))
        u2_v = (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A_v)) * min(sK6 * A_v, np.sqrt(dr_v))
        g_v = min(4.0 * sK6 * A_v, u1_v + u2_v)
        p_v = np.sqrt(max(0.0, g_v ** 2 - 4.0 * (dr_v ** 2 + y_v ** 2)))
        R1_v = r_a * s_v * p_v + 2.0 * sK6 * A_v * (s_v ** 2)
        R2_v = 2.0 * sK6 * np.sqrt(A_v)
        b0_v = (1.0 - dr_v) + 1j * y_v
        return (exact_max_3disks(z_v, (a_v ** 2) * b0_v, R1_v, a_v ** 2, R2_v) + 1.0 + 2.0 * r_a ** 2) / 20.0

    r_real = minimize(lambda x: -eval_thm2_pt(np.clip(x[0], 0, 1), 0.0, 1.0, 1.0, 0.0), [0.926], method="Nelder-Mead", options={"xatol": 1e-9})
    r_cplx = minimize(lambda x: -eval_thm2_pt(np.clip(x[0], 0, 1), 0.0, np.clip(x[1], 0, 1), 1.0, 0.0),
                      [0.965, 0.971], method="Nelder-Mead", options={"xatol": 1e-9})
    F_thm2_real_cont, F_thm2_cplx_cont = float(-r_real.fun), float(-r_cplx.fun)
    assert F_thm2_real_cont < 0.929 and F_thm2_cplx_cont < 0.980
    print("[1.4] Theorem 2 [STRICTLY for diag(1,a,a,b) bare chiral emitter circuit] CERTIFIED by 5D interval B&B:")
    print(f"      Real (f, h)   : F_CZ <= 0.929 PROVED ({nodes_real} boxes; bound peak = {F_thm2_real_cont:.6f})")
    print(f"      Complex (f, h): F_CZ <= 0.980 < 0.99 PROVED ({nodes_cplx} boxes; bound peak = {F_thm2_cplx_cont:.6f})")
    print("      Applies to: Gate A (1 passive bare V-emitter), Gate B (1 bare TLE + 2 switches), 2-emitter KLM.")

    N_o, L_o = 512, 48.0
    dt_o = L_o / N_o
    t_o = (np.arange(N_o) - N_o // 2) * dt_o
    w_o = 2.0 * np.pi * np.fft.fftfreq(N_o, d=dt_o)
    Lc_o, LcT_o = -1.0 / (0.5 + 1j * w_o), -1.0 / (0.5 - 1j * w_o)
    Lq_o, LqT_o = 1.0 / (0.5 - 1j * w_o), 1.0 / (0.5 + 1j * w_o)
    c0_o = (np.sqrt(3.0) / 2.0) / np.cosh(0.5 * t_o)
    f0_o = -(np.fft.ifft(1j * w_o * np.fft.fft(c0_o)) + 0.5 * c0_o).real
    g0_o = (f0_o + c0_o).real

    def opt_bare_beta(beta):
        def obj(x):
            fr, gr = x[:N_o].astype(complex), x[N_o:].astype(complex)
            nf, ng = np.sqrt(np.sum(np.abs(fr) ** 2) * dt_o), np.sqrt(np.sum(np.abs(gr) ** 2) * dt_o)
            f, g = fr / nf, gr / ng
            fh, gh = np.fft.fft(f), np.fft.fft(g)
            c, q = np.fft.ifft(Lc_o * fh), np.fft.ifft(Lq_o * gh)
            f_out = f + beta * c
            a = np.sum(g * f_out) * dt_o
            b = a ** 2 + 2.0 * (beta ** 2) * np.sum(c * (q ** 2) * f) * dt_o
            z = 1.0 + 2.0 * a - b
            F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
            d_da = (np.conj(z) + np.conj(a)) / 10.0
            d_db = (-np.conj(z) + np.conj(b)) / 20.0
            eff = d_da + 2.0 * a * d_db
            Gf = eff * (g + beta * np.fft.ifft(LcT_o * gh)) + d_db * 2.0 * (beta ** 2) * (
                np.fft.ifft(LcT_o * np.fft.fft((q ** 2) * f)) + c * (q ** 2)
            )
            Gg = eff * f_out + d_db * 2.0 * (beta ** 2) * np.fft.ifft(LqT_o * np.fft.fft(2.0 * c * q * f))
            gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
            gf_r = (gf - np.real(np.sum(np.conj(gf) * f) * dt_o) * f) * (dt_o / nf)
            gg_r = (gg - np.real(np.sum(np.conj(gg) * g) * dt_o) * g) * (dt_o / ng)
            return -F, -np.concatenate([gf_r.real, gg_r.real]), (F, a, b, f, g, c, q, f_out)

        res = minimize(lambda x: obj(x)[:2], np.concatenate([f0_o, g0_o]), jac=True, method="L-BFGS-B",
                       options={"maxiter": 1500, "ftol": 1e-15, "gtol": 1e-11})
        _, _, (F, a, b, f, g, c, q, f_out) = obj(res.x)
        I2 = float(np.sum(np.abs(c) ** 2) * dt_o)
        eta1 = 1.0 - beta * (1.0 - beta) * I2
        q_fout = np.fft.ifft(Lq_o * np.fft.fft(np.conj(f_out)))
        eta2 = float(
            eta1 ** 2
            - 4.0 * (beta ** 2) * np.real(np.sum(np.conj(f_out) * (c ** 2) * q_fout) * dt_o)
            + 2.0 * (beta ** 4) * np.sum(np.abs(c) ** 4) * dt_o
        )
        eta_bar = (1.0 + 2.0 * eta1 + eta2) / 4.0
        return F, a, b, eta1, eta2, eta_bar, f, g

    F_opt, a_opt, b_opt, e1_1, e2_1, _, f_opt, g_opt = opt_bare_beta(1.0)
    eta_code_opt = eta_code_diag(a_opt, b_opt)
    assert abs(F_opt - 0.83106241) < 1e-5 and abs(e1_1 - 1.0) < 1e-10 and abs(e2_1 - 1.0) < 1e-10
    spec_diff = float(np.sqrt(np.sum((np.abs(np.fft.fft(g_opt)) - np.abs(np.fft.fft(f_opt))) ** 2) * dt_o / N_o))
    assert spec_diff < 1e-10
    print(f"[1.5] Bare emitter diag(1,a,a,b) global max (f,h): F_CZ={F_opt:.8f}, a={a_opt.real:.6f}, b={b_opt.real:.6f}, "
          f"eta_code={eta_code_opt:.5f} (<0.90), |||h|-|f|||_2={spec_diff:.2e}")

    print("[1.6] Bare emitter diag(1,a,a,b) finite-beta loss curve (Gate A / Gate B / 2-emitter KLM):")
    for beta in [1.00, 0.99, 0.98, 0.95, 0.90]:
        Fb, _, _, e1, e2, eb, *_ = opt_bare_beta(beta)
        if beta < 1.0:
            assert e2 > e1
        print(f"      beta={beta:.2f}: F_unpost={Fb:.6f}, F_deliv_ratio(eta_phys)={Fb/eb:.6f}, eta1={e1:.5f}, eta2={e2:.5f}, eta_phys={eb:.5f}")

    def eval_gauss_delay(p):
        sig, Ld = p
        if sig < 0.1 or sig > 10.0:
            return 1.0
        fg = np.exp(-0.5 * (t_o / sig) ** 2)
        fg /= np.sqrt(np.sum(fg ** 2) * dt_o)
        fh = np.fft.fft(fg)
        hg = -np.fft.ifft(np.exp(-1j * w_o * Ld) * fh)
        cg = np.fft.ifft(Lc_o * fh)
        qg = np.fft.ifft(Lq_o * np.fft.fft(np.conj(hg)))
        ag = np.sum(np.conj(hg) * (fg + cg)) * dt_o
        bg = ag ** 2 + 2.0 * np.sum(cg * (qg ** 2) * fg) * dt_o
        return -F_cz_haar(ag, bg)

    res_gd = minimize(eval_gauss_delay, [1.8, 2.1], method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-11})
    F_gd = float(-res_gd.fun)
    assert abs(F_gd - 0.801670) < 2e-4
    print(f"[1.7] Bare emitter diag(1,a,a,b) Gaussian + simple delay: F_CZ={F_gd:.6f} (sig_t={res_gd.x[0]:.4f}/gamma, L={res_gd.x[1]:.4f}/gamma)")

    M_hg, s_hg = 20, 1.6
    u_hg = t_o / s_hg
    basis_hg = np.array(
        [eval_hermite(m, u_hg) * np.exp(-0.5 * u_hg ** 2) / np.sqrt((2 ** m) * factorial(m) * np.sqrt(np.pi) * s_hg) for m in range(M_hg)]
    )

    def eval_arb_delay(x):
        Ld = x[0]
        f_v = x[1:] @ basis_hg
        nf = np.sqrt(np.sum(f_v ** 2) * dt_o)
        if nf < 1e-12:
            return 1.0
        f_v = f_v / nf
        fh = np.fft.fft(f_v)
        hg = -np.fft.ifft(np.exp(-1j * w_o * Ld) * fh)
        cg = np.fft.ifft(Lc_o * fh)
        qg = np.fft.ifft(Lq_o * np.fft.fft(np.conj(hg)))
        ag = np.sum(np.conj(hg) * (f_v + cg)) * dt_o
        bg = ag ** 2 + 2.0 * np.sum(cg * (qg ** 2) * f_v) * dt_o
        return -F_cz_haar(ag, bg)

    x_hg0 = np.zeros(1 + M_hg)
    x_hg0[0], x_hg0[1] = 2.03, 1.0
    res_ad = minimize(eval_arb_delay, x_hg0, method="BFGS", options={"gtol": 1e-7, "maxiter": 300})
    F_ad = float(-res_ad.fun)
    assert abs(F_ad - 0.805541) < 3e-4
    print(f"[1.8] Bare emitter diag(1,a,a,b) arbitrary pulse + simple delay: F_CZ={F_ad:.6f} (L={res_ad.x[0]:.4f}/gamma)")

    # [1.9] Constrained code-space efficiency check (eta_code >= 0.90) for bare emitter in diag(1,a,a,b)
    N_c9, L_c9 = 256, 36.0
    dt_c9 = L_c9 / N_c9
    t_c9 = (np.arange(N_c9) - N_c9 // 2) * dt_c9
    w_c9 = 2.0 * np.pi * np.fft.fftfreq(N_c9, d=dt_c9)
    Lc_c9, LcT_c9 = -1.0 / (0.5 + 1j * w_c9), -1.0 / (0.5 - 1j * w_c9)
    Lq_c9, LqT_c9 = 1.0 / (0.5 - 1j * w_c9), 1.0 / (0.5 + 1j * w_c9)

    def obj_c9(x, pen_w=5000.0, eta_t=0.9002):
        fr = x[:N_c9] + 1j * x[N_c9 : 2 * N_c9]
        gr = x[2 * N_c9 : 3 * N_c9] + 1j * x[3 * N_c9 :]
        nf, ng = np.sqrt(np.sum(np.abs(fr) ** 2) * dt_c9), np.sqrt(np.sum(np.abs(gr) ** 2) * dt_c9)
        f, g = fr / nf, gr / ng
        fh, gh = np.fft.fft(f), np.fft.fft(g)
        c, q = np.fft.ifft(Lc_c9 * fh), np.fft.ifft(Lq_c9 * gh)
        fo = f + c
        a = np.sum(g * fo) * dt_c9
        b = a ** 2 + 2.0 * np.sum(c * (q ** 2) * f) * dt_c9
        z = 1.0 + 2.0 * a - b
        F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
        eta = eta_code_diag(a, b)
        Fs = F / eta
        viol = max(0.0, eta_t - eta)
        J = Fs - pen_w * (viol ** 2)
        dJ_dF = 1.0 / eta
        dJ_deta = -F / (eta ** 2) + 2.0 * pen_w * viol
        da = dJ_dF * (np.conj(z) + np.conj(a)) / 10.0 + dJ_deta * (np.conj(a) / 2.0)
        db = dJ_dF * (-np.conj(z) + np.conj(b)) / 20.0 + dJ_deta * (np.conj(b) / 4.0)
        eff = da + 2.0 * a * db
        Gf = eff * (g + np.fft.ifft(LcT_c9 * gh)) + db * 2.0 * (np.fft.ifft(LcT_c9 * np.fft.fft((q ** 2) * f)) + c * (q ** 2))
        Gg = eff * fo + db * 2.0 * np.fft.ifft(LqT_c9 * np.fft.fft(2.0 * c * q * f))
        gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
        gf_r = (gf - np.real(np.sum(np.conj(gf) * f) * dt_c9) * f) * (dt_c9 / nf)
        gg_r = (gg - np.real(np.sum(np.conj(gg) * g) * dt_c9) * g) * (dt_c9 / ng)
        return -J, -np.concatenate([gf_r.real, gf_r.imag, gg_r.real, gg_r.imag]), (F, eta, Fs, a, b)

    rng_c9 = np.random.default_rng(7)
    f_in9 = np.exp(-0.5 * (t_c9 / 6.0) ** 2)
    g_in9 = 1j * f_in9
    x0_c9 = np.concatenate([
        f_in9.real, 0.05 * rng_c9.normal(size=N_c9) * np.exp(-0.5 * (t_c9 / 3.0) ** 2),
        g_in9.real, g_in9.imag + 0.05 * rng_c9.normal(size=N_c9) * np.exp(-0.5 * (t_c9 / 3.0) ** 2),
    ])
    res_c9 = minimize(lambda x: obj_c9(x, 5000.0, 0.9003)[:2], x0_c9, jac=True, method="L-BFGS-B", options={"maxiter": 600})
    _, _, (F_c9, eta_c9, Fs_c9, a_c9, b_c9) = obj_c9(res_c9.x, 5000.0, 0.9003)
    assert eta_c9 >= 0.9000 and abs(Fs_c9 - 0.8343) < 0.005
    print(f"[1.9] Bare emitter diag(1,a,a,b) constrained to eta_code>=0.90 (complex f,h): "
          f"F_surv={Fs_c9:.6f} (F_CZ={F_c9:.6f}, eta_code={eta_c9:.5f}).")
    print(f"      Section 1 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 2: Exact Refutation of Duda & Kok (arXiv:2609.26429; 2N emitters)
# ---------------------------------------------------------------------------
def G2_1cav(E, Delta, kappa, g=1.0):
    S = Delta - 0.5j * kappa
    P = -0.5j * kappa * Delta - g ** 2
    return -((E + 1j * kappa) * (E - S) - 2.0 * g ** 2) / ((E - S) * (E ** 2 - 2.0 * S * E + 4.0 * P))


def verify_section_2_duda_kok():
    print("=" * 78)
    print("SECTION 2: Refutation of Duda & Kok (arXiv:2609.26429, 2N emitters) 60% Ceiling")
    print("=" * 78)
    t0 = time.time()

    rng = np.random.default_rng(7)
    for _ in range(50):
        I1 = rng.normal() + 1j * rng.normal()
        I2 = rng.normal() + 1j * rng.normal()
        J2 = I1 ** 2 + 0.5j * I2
        F_dk_eq13 = float(
            (0.75 + 0.5 * (I1 + np.conj(I1)).real + 2.0 * abs(I1) ** 2 + abs(I1 ** 2 - I1 + 0.5j * I2 - 0.5) ** 2) / 10.0
        )
        assert abs(F_dk_eq13 - F_cz_haar(I1, J2)) < 1e-14

    phis = np.linspace(0.0, 2.0 * np.pi, 1001)
    F_lin_curve = np.array([F_cz_haar(np.exp(1j * ph), np.exp(2j * ph)) for ph in phis])
    assert np.max(np.abs(F_lin_curve - (0.5 - 0.1 * np.cos(2.0 * phis)))) < 1e-14
    assert abs(np.max(F_lin_curve) - 0.60) < 1e-12
    print("[2.1] Exact algebraic identity verified: DK Eq.(13) == Haar F_CZ; linear limit 0.5 - 0.1 cos(2 phi) <= 0.60")

    print("[2.2] Exact stage-by-stage scattering at Duda & Kok Fig. 6 crosses (unmultiplexed KLM: 2N TLEs, 2N cavities):")
    crosses = [(1, 0.81), (2, 1.71), (5, 4.44), (8, 7.14)]
    for N_cav, g in crosses:
        Gamma, sigma_fwhm = 1.0, 0.05
        Delta0 = g / np.sqrt(2.0)
        sig_p = sigma_fwhm / np.sqrt(8.0 * np.log(2.0))

        def f_amp(om):
            return ((4.0 * np.log(2.0) / (np.pi * sigma_fwhm ** 2)) ** 0.25) * np.exp(
                -2.0 * np.log(2.0) * ((om - Delta0) / sigma_fwhm) ** 2
            )

        def t1_se1(om):
            D = om * (om + 0.5j * Gamma) - g ** 2
            return (om * (om - 0.5j * Gamma) - g ** 2) / D, np.sqrt(Gamma) * g / D

        w1 = np.linspace(Delta0 - 8.0 * sig_p, Delta0 + 8.0 * sig_p, 401)
        t1_w, _ = t1_se1(w1)
        I1 = np.sum((f_amp(w1) ** 2) * (t1_w ** N_cav)) * (w1[1] - w1[0])

        NE = 81
        E_arr = np.linspace(2.0 * Delta0 - 7.0 * np.sqrt(2.0) * sig_p, 2.0 * Delta0 + 7.0 * np.sqrt(2.0) * sig_p, NE)
        dE = E_arr[1] - E_arr[0]
        u_max = max(12.0, 2.5 * g + 6.0)
        Nu = 1601
        s_grid = np.linspace(-1.0, 1.0, Nu)
        ds = s_grid[1] - s_grid[0]
        alpha = 4.5
        u = u_max * np.sinh(alpha * s_grid) / np.sinh(alpha)
        du_w = u_max * alpha * np.cosh(alpha * s_grid) / np.sinh(alpha) * ds
        du_w[0] *= 0.5
        du_w[-1] *= 0.5

        J2, norm2 = 0.0j, 0.0
        for k, E in enumerate(E_arr):
            wE = dE * (0.5 if (k == 0 or k == NE - 1) else 1.0)
            p1, p2 = 0.5 * E + u, 0.5 * E - u
            tp1, sp1 = t1_se1(p1)
            tp2, sp2 = t1_se1(p2)
            T_E, phi_E = tp1 * tp2, sp1 * sp2
            c_E = (1j / (2.0 * np.pi)) * (-1.0 / G2_1cav(E, 0.0, Gamma, g))
            psi0 = f_amp(p1) * f_amp(p2)
            psi = psi0.copy()
            for _ in range(N_cav):
                psi = T_E * psi + c_E * phi_E * np.sum(phi_E * psi * du_w)
            J2 += wE * np.sum(np.conj(psi0) * psi * du_w)
            norm2 += wE * np.sum(np.abs(psi) ** 2 * du_w)

        F_dk = F_cz_haar(I1, J2)
        F_lin = F_cz_haar(I1, I1 ** 2)
        dphi_nl = float(np.angle(J2 / (I1 ** 2)) / np.pi)
        g_pred = 1.0 / (np.sqrt(2.0) * np.tan(np.pi / (4.0 * N_cav)))
        assert abs(norm2 - 1.0) < 1e-4 and F_dk < F_lin < 0.60
        print(f"      N={N_cav} (2N={2*N_cav:2d} TLEs, 2N cav), g/Gamma={g:4.2f} (lin pred {g_pred:5.3f}): "
              f"I1={I1.real:+.4f}{I1.imag:+.4f}i, dphi_NL={dphi_nl:+.4f}pi | F_DK={F_dk:.5f} < F_lin={F_lin:.5f}")

    N_f, W_f = 1024, 32.0
    dw_f = W_f / N_f
    w_f = (np.arange(N_f) - N_f // 2) * dw_f
    kap = 3.0
    D_f = w_f * (w_f + 0.5j * kap) - 1.0
    t_f = (w_f * (w_f - 0.5j * kap) - 1.0) / D_f
    se_f = np.sqrt(kap) / D_f
    E_f = 2.0 * w_f[0] + np.arange(2 * N_f - 1) * dw_f
    K_f = (1j / (2.0 * np.pi)) * (-1.0 / G2_1cav(E_f, 0.0, kap, 1.0))

    def eval_N1_gauss(p):
        sig_w, Ld = p
        if sig_w < 0.05 or sig_w > 3.0:
            return 1.0
        fg = np.exp(-0.5 * (w_f / sig_w) ** 2)
        fg /= np.sqrt(np.sum(fg ** 2) * dw_f)
        gw = np.exp(-1j * w_f * Ld) * fg
        a = np.sum(gw * t_f * fg) * dw_f
        A = np.fft.ifft(np.fft.fft(se_f * fg, n=2 * N_f) ** 2)[: 2 * N_f - 1] * dw_f
        B = np.fft.ifft(np.fft.fft(se_f * gw, n=2 * N_f) ** 2)[: 2 * N_f - 1] * dw_f
        b = a ** 2 + np.sum(K_f * A * B) * dw_f
        return -F_cz_haar(a, b)

    res_n1g = minimize(eval_N1_gauss, [0.80, 2.44], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-10})
    F_n1g = float(-res_n1g.fun)
    assert F_n1g > 0.824
    print(f"[2.3] Compensated N=1 resonant cavity (kappa/g=3.0) + Gaussian + passive delay: F_CZ={F_n1g:.6f} "
          f"(sig_w={res_n1g.x[0]:.4f}g, L={res_n1g.x[1]:.4f}/g;")
    print("      realized by 1 passive V-emitter + 1 cav [Gate A], 1 TLE + 1 cav + 2 active sw [Gate B], or 2 TLEs + 2 cav [KLM]).")
    print(f"      Section 2 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 3: Exact Refutation of Tian & Chen (arXiv:2312.10719)
# ---------------------------------------------------------------------------
def verify_section_3_tian_chen():
    print("=" * 78)
    print("SECTION 3: Refutation of Tian & Chen (arXiv:2312.10719) Table I Single-NS-Node Gates")
    print("=" * 78)
    t0 = time.time()

    tian_cases = [
        (1, 1.97, [], 0.942, 0.895),
        (2, 3.62, [1.52], 0.985, 0.970),
        (3, 5.47, [1.33, 2.05], 0.995, 0.988),
        (4, 7.43, [1.34, 1.62, 2.60], 0.998, 0.991),
    ]
    phis = np.linspace(0.0, 2.0 * np.pi, 360, endpoint=False)

    print("      (Full CZ gate from their NS node requires Gate A [1 passive V-emitter + N cav],")
    print("       Gate B [1 TLE + N cav + 2 active switches], or unmultiplexed KLM [2 TLEs + 2N cav]):")
    for N_cav, kap, Js, F1_pub, F2_pub in tian_cases:
        M = N_cav + 1
        H0 = np.zeros((M, M), dtype=float)
        H0[0, 1] = H0[1, 0] = 1.0
        for k, J in enumerate(Js):
            H0[k + 1, k + 2] = H0[k + 2, k + 1] = J
        H1, H2, Adag, Aop = build_H1_H2_general(H0, kap)
        D2 = H2.shape[0]

        P1 = solve_continuous_lyapunov(1j * H1.conj().T, -np.eye(M, dtype=complex))
        tau1_lyap = float(2.0 * np.real(P1[0, 0]))

        vals, vecs = np.linalg.eig(H1)
        R = vecs[0, :] * np.linalg.inv(vecs)[:, 0]
        Nw, W = 384, 36.0
        dw = W / Nw
        w = (np.arange(Nw) - Nw // 2) * dw
        I_m = np.eye(M, dtype=complex)
        rhs = np.zeros((Nw, M, 1), dtype=complex)
        rhs[:, -1, 0] = 1.0
        sol = np.linalg.solve(w[:, None, None] * I_m - H1[None, :, :], rhs)[:, :, 0]
        t_w = 1.0 - 1j * kap * sol[:, -1]
        se = np.sqrt(kap) * sol[:, 0]
        f_w = np.conj(se) / np.sqrt(2.0 * np.pi)
        f_w /= np.sqrt(np.sum(np.abs(f_w) ** 2) * dw)
        E_conv = 2.0 * w[0] + np.arange(2 * Nw - 1) * dw
        G2 = -np.sum((R[:, None, None] * R[None, :, None]) / (E_conv[None, None, :] - vals[:, None, None] - vals[None, :, None]), axis=(0, 1))
        sf = se * f_w
        A_conv = np.convolve(sf, sf, mode="full") * dw
        idx = np.arange(Nw)[:, None] + np.arange(Nw)[None, :]
        psi_out = np.outer(t_w * f_w, t_w * f_w) + (1j / (2.0 * np.pi)) * np.outer(se, se) * (-1.0 / G2[idx]) * A_conv[idx]
        psi_in = np.outer(f_w, f_w)
        n2 = float(np.sum(np.abs(psi_out) ** 2) * (dw ** 2))
        tau2 = float(
            np.imag(np.sum(np.conj(psi_out) * np.gradient(psi_out, dw, axis=0)) * (dw ** 2))
            - np.imag(np.sum(np.conj(psi_in) * np.gradient(psi_in, dw, axis=0)) * (dw ** 2))
        )
        assert abs(n2 - 1.0) < 1e-4

        T_half, dt = 12.0, 0.005
        n_half = int(round(T_half / dt))
        Nt = 2 * n_half + 1
        U1 = expm(-1j * H1 * dt)
        psi_dec = np.zeros((n_half + 1, M), dtype=complex)
        psi_dec[0, 0] = 1.0
        for k in range(n_half):
            psi_dec[k + 1] = U1 @ psi_dec[k]
        sk = np.sqrt(kap)
        g_dec = sk * psi_dec[:, -1]
        f_in = np.zeros(Nt, dtype=complex)
        f_in[: n_half + 1] = np.conj(g_dec[::-1])
        f_in /= np.sqrt(np.sum(np.abs(f_in) ** 2) * dt)

        M1, M2 = -1j * H1, -1j * H2
        e_cav = np.zeros(M, dtype=complex)
        e_cav[-1] = 1.0
        phi1 = np.zeros((Nt, M), dtype=complex)
        psi2 = np.zeros((Nt, D2), dtype=complex)
        y1, y2 = np.zeros(M, dtype=complex), np.zeros(D2, dtype=complex)
        for n in range(Nt - 1):
            f0, f1 = f_in[n], f_in[n + 1]
            fm = 0.5 * (f0 + f1)
            k1_1, k1_2 = M1 @ y1 - sk * f0 * e_cav, M2 @ y2 - sk * np.sqrt(2.0) * f0 * (Adag @ y1)
            y1a, y2a = y1 + 0.5 * dt * k1_1, y2 + 0.5 * dt * k1_2
            k2_1, k2_2 = M1 @ y1a - sk * fm * e_cav, M2 @ y2a - sk * np.sqrt(2.0) * fm * (Adag @ y1a)
            y1b, y2b = y1 + 0.5 * dt * k2_1, y2 + 0.5 * dt * k2_2
            k3_1, k3_2 = M1 @ y1b - sk * fm * e_cav, M2 @ y2b - sk * np.sqrt(2.0) * fm * (Adag @ y1b)
            y1c, y2c = y1 + dt * k3_1, y2 + dt * k3_2
            k4_1, k4_2 = M1 @ y1c - sk * f1 * e_cav, M2 @ y2c - sk * np.sqrt(2.0) * f1 * (Adag @ y1c)
            y1 = y1 + (dt / 6.0) * (k1_1 + 2.0 * k2_1 + 2.0 * k3_1 + k4_1)
            y2 = y2 + (dt / 6.0) * (k1_2 + 2.0 * k2_2 + 2.0 * k3_2 + k4_2)
            phi1[n + 1], psi2[n + 1] = y1, y2

        f_out = f_in + sk * phi1[:, -1]
        tau1_dwell = float(np.sum(np.sum(np.abs(phi1) ** 2, axis=1)) * dt)
        assert abs(tau1_lyap - tau1_dwell) < 1e-3

        qvec0 = np.zeros((Nt, M), dtype=complex)
        qv = np.zeros(M, dtype=complex)
        MT = M1.T
        hc = np.conj(f_in)
        for n in range(Nt - 1, 0, -1):
            h0, h1 = hc[n], hc[n - 1]
            hm = 0.5 * (h0 + h1)
            k1 = MT @ qv + h0 * e_cav
            k2 = MT @ (qv + 0.5 * dt * k1) + hm * e_cav
            k3 = MT @ (qv + 0.5 * dt * k2) + hm * e_cav
            k4 = MT @ (qv + dt * k3) + h1 * e_cav
            qv = qv + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            qvec0[n - 1] = qv

        delta = sk * (psi2 @ Aop.T) - np.sqrt(2.0) * sk * phi1[:, -1:] * phi1
        shifts = range(0, 1201, 10)
        Ts = np.array([s * dt for s in shifts])
        O1s = np.zeros(len(Ts), dtype=complex)
        O2s = np.zeros(len(Ts), dtype=complex)
        for idx_T, sh in enumerate(shifts):
            if sh == 0:
                hT, qT = f_in, qvec0
            else:
                hT = np.zeros(Nt, dtype=complex); hT[sh:] = f_in[:-sh]
                qT = np.zeros((Nt, M), dtype=complex); qT[sh:] = qvec0[:-sh]
            aT = np.sum(np.conj(hT) * f_out) * dt
            bT = aT ** 2 + np.sqrt(2.0 * kap) * np.sum(np.conj(hT) * np.sum(qT * delta, axis=1)) * dt
            O1s[idx_T], O2s[idx_T] = aT, bT

        i1, i2 = int(np.argmax(np.abs(O1s))), int(np.argmax(np.abs(O2s)))
        F1_ind, F2_ind = float(abs(O1s[i1])), float(abs(O2s[i2]))
        T1, T2 = float(Ts[i1]), float(Ts[i2])

        best_F_common, best_T_common = 0.0, 0.0
        for idx_T in range(len(Ts)):
            a_p = O1s[idx_T] * np.exp(-1j * phis)
            b_p = O2s[idx_T] * np.exp(-2j * phis)
            Fs = (np.abs(1.0 + 2.0 * a_p - b_p) ** 2 + 1.0 + 2.0 * np.abs(a_p) ** 2 + np.abs(b_p) ** 2) / 20.0
            mF = float(np.max(Fs))
            if mF > best_F_common:
                best_F_common, best_T_common = mF, float(Ts[idx_T])

        assert abs(F1_ind - F1_pub) < 0.004 and abs(F2_ind - F2_pub) < 0.003
        assert 0.90 < (T1 - T2) < 1.25 and 0.95 < (tau1_lyap - tau2) < 1.15 and best_F_common < 0.795
        print(f"  N={N_cav}: tau1={tau1_lyap:.4f}, tau2={tau2:.4f} (gap {tau1_lyap-tau2:.4f}) | "
              f"indep |O1({T1:.2f})|={F1_ind:.4f} [pub {F1_pub}], |O2({T2:.2f})|={F2_ind:.4f} [pub {F2_pub}] | "
              f"cross |O2(T1)|={abs(O2s[i1]):.4f}, |O1(T2)|={abs(O1s[i2]):.4f} | COMMON-T F_CZ={best_F_common:.5f} (T={best_T_common:.2f})")

    print(f"      Section 3 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 4: Detuned N-Cavity Polariton & Leaky Band-Edge diag(1,a,a,b) Gates
# (Requires Gate A [1 passive symmetric 3-level V-emitter + N pol.-deg. cav],
#  Gate B [1 TLE + N cav + 2 active switches], or dual-arm KLM [2 TLEs + 2N cav].
#  Explicitly NOT realizable with 1 passive two-level emitter due to Theorem 0!)
# ---------------------------------------------------------------------------
def opt_and_rk4_verify_network(H0, kap, N=512, W=14.0, sub=6, seed=42):
    M = H0.shape[0]
    H1, H2, Adag, Aop = build_H1_H2_general(H0, kap)
    vals, vecs = np.linalg.eig(H1)
    R = vecs[0, :] * np.linalg.inv(vecs)[:, 0]

    dw = W / N
    w = (np.arange(N) - N // 2) * dw
    I_m = np.eye(M, dtype=complex)
    rhs = np.zeros((N, M, 1), dtype=complex)
    rhs[:, -1, 0] = 1.0
    sol = np.linalg.solve(w[:, None, None] * I_m - H1[None, :, :], rhs)[:, :, 0]
    t_w = 1.0 - 1j * kap * sol[:, -1]
    se = np.sqrt(kap) * sol[:, 0]
    assert np.max(np.abs(t_w * np.conj(se) - se)) < 1e-11

    E_conv = 2.0 * w[0] + np.arange(2 * N - 1) * dw
    G2 = -np.sum((R[:, None, None] * R[None, :, None]) / (E_conv[None, None, :] - vals[:, None, None] - vals[None, :, None]), axis=(0, 1))
    K_E = (1j / (2.0 * np.pi)) * (-1.0 / G2)
    M2, M4 = 2 * N, 4 * N

    def lin_conv(u, v):
        return np.fft.ifft(np.fft.fft(u, n=M2) * np.fft.fft(v, n=M2))[: 2 * N - 1] * dw

    def lin_corr(C, u):
        return np.fft.ifft(np.fft.fft(C, n=M4) * np.fft.fft(u[::-1], n=M4))[N - 1 : 2 * N - 1] * (dw ** 2)

    def eval_fg(x):
        fr = x[:N] + 1j * x[N : 2 * N]
        gr = x[2 * N : 3 * N] + 1j * x[3 * N : 4 * N]
        nf, ng = np.sqrt(np.sum(np.abs(fr) ** 2) * dw), np.sqrt(np.sum(np.abs(gr) ** 2) * dw)
        f, gw = fr / nf, gr / ng
        a = np.sum(gw * t_w * f) * dw
        sf, sg = se * f, se * gw
        A, B = lin_conv(sf, sf), lin_conv(sg, sg)
        b = a ** 2 + np.sum(K_E * A * B) * dw
        z = 1.0 + 2.0 * a - b
        F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
        dF_da = (np.conj(z) + np.conj(a)) / 10.0
        dF_db = (-np.conj(z) + np.conj(b)) / 20.0
        eff = dF_da + 2.0 * a * dF_db
        Gf = eff * (gw * t_w * dw) + dF_db * (2.0 * se * lin_corr(K_E * B, sf))
        Gg = eff * (f * t_w * dw) + dF_db * (2.0 * se * lin_corr(K_E * A, sg))
        gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
        gf_r = (gf - np.real(np.sum(np.conj(gf) * f)) * (f * dw)) / nf
        gg_r = (gg - np.real(np.sum(np.conj(gg) * gw)) * (gw * dw)) / ng
        return -F, -np.concatenate([gf_r.real, gf_r.imag, gg_r.real, gg_r.imag]), (F, a, b, f, gw)

    rng = np.random.default_rng(seed)
    seeds = [sorted(vals, key=lambda v: -np.real(v))[0], sorted(vals, key=lambda v: -np.imag(v))[0]]
    best = (0.0, None)
    for v_s in seeds:
        f0 = np.exp(-0.5 * ((w - np.real(v_s)) / max(0.35 * (-2.0 * np.imag(v_s)), 0.2)) ** 2) * np.exp(0.03j * rng.normal(size=N))
        g0 = np.conj(t_w * f0)
        res = minimize(lambda x: eval_fg(x)[:2], np.concatenate([f0.real, f0.imag, g0.real, g0.imag]),
                       jac=True, method="L-BFGS-B", options={"maxiter": 900, "ftol": 1e-14, "gtol": 1e-9})
        _, _, info = eval_fg(res.x)
        if info[0] > best[0]:
            best = (info[0], info)

    F_freq, a_f, b_f, f, gw = best[1]
    spec_diff = float(np.sqrt(np.sum((np.abs(gw) - np.abs(f)) ** 2) * dw))
    A_opt = lin_conv(se * f, se * f)
    b_disp = 1.0 + np.sum(K_E * (np.abs(A_opt) ** 2)) * dw
    F_disp = F_cz_haar(1.0, b_disp)

    dt = 2.0 * np.pi / (N * dw)
    ft = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(f))) * (dw / np.sqrt(2.0 * np.pi))
    ht = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(np.conj(gw)))) * (dw / np.sqrt(2.0 * np.pi))
    sh = N // 2 - int(np.argmax(np.abs(ft)))
    ft, ht = np.roll(ft, sh), np.roll(ht, sh)
    ttail = float(max(np.max(np.abs(ft[:8])), np.max(np.abs(ft[-8:])), np.max(np.abs(ht[:8])), np.max(np.abs(ht[-8:]))) * np.sqrt(dt))

    Nf = N * sub
    N2 = 2 * Nf
    dtf = dt / sub

    def upsample(u, M_up):
        uh = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(u)))
        pad = np.zeros(M_up, dtype=complex)
        pad[(M_up - N) // 2 : (M_up + N) // 2] = uh
        return np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(pad))) * (M_up / N)

    f2, h2 = upsample(ft, N2), upsample(ht, N2)
    ff, fm_arr = f2[::2], f2[1::2]
    hf, hm_arr = h2[::2], h2[1::2]
    D2 = H2.shape[0]
    M1, M2_m = -1j * H1, -1j * H2
    sk = np.sqrt(kap)
    e_cav = np.zeros(M, dtype=complex)
    e_cav[-1] = 1.0
    phi1 = np.zeros((Nf, M), dtype=complex)
    psi2 = np.zeros((Nf, D2), dtype=complex)
    y1, y2 = np.zeros(M, dtype=complex), np.zeros(D2, dtype=complex)
    for n in range(Nf - 1):
        f0_v, fm_v, f1_v = ff[n], fm_arr[n], ff[n + 1]
        k1_1, k1_2 = M1 @ y1 - sk * f0_v * e_cav, M2_m @ y2 - sk * np.sqrt(2.0) * f0_v * (Adag @ y1)
        y1a, y2a = y1 + 0.5 * dtf * k1_1, y2 + 0.5 * dtf * k1_2
        k2_1, k2_2 = M1 @ y1a - sk * fm_v * e_cav, M2_m @ y2a - sk * np.sqrt(2.0) * fm_v * (Adag @ y1a)
        y1b, y2b = y1 + 0.5 * dtf * k2_1, y2 + 0.5 * dtf * k2_2
        k3_1, k3_2 = M1 @ y1b - sk * fm_v * e_cav, M2_m @ y2b - sk * np.sqrt(2.0) * fm_v * (Adag @ y1b)
        y1c, y2c = y1 + dtf * k3_1, y2 + dtf * k3_2
        k4_1, k4_2 = M1 @ y1c - sk * f1_v * e_cav, M2_m @ y2c - sk * np.sqrt(2.0) * f1_v * (Adag @ y1c)
        y1 = y1 + (dtf / 6.0) * (k1_1 + 2.0 * k2_1 + 2.0 * k3_1 + k4_1)
        y2 = y2 + (dtf / 6.0) * (k1_2 + 2.0 * k2_2 + 2.0 * k3_2 + k4_2)
        phi1[n + 1], psi2[n + 1] = y1, y2

    f_out = ff + sk * phi1[:, -1]
    a_td = np.sum(np.conj(hf) * f_out) * dtf
    qvec = np.zeros((Nf, M), dtype=complex)
    qv = np.zeros(M, dtype=complex)
    MT = M1.T
    hc, hmc = np.conj(hf), np.conj(hm_arr)
    for n in range(Nf - 1, 0, -1):
        h0_v, hm_v, h1_v = hc[n], hmc[n - 1], hc[n - 1]
        k1 = MT @ qv + h0_v * e_cav
        k2 = MT @ (qv + 0.5 * dtf * k1) + hm_v * e_cav
        k3 = MT @ (qv + 0.5 * dtf * k2) + hm_v * e_cav
        k4 = MT @ (qv + dtf * k3) + h1_v * e_cav
        qv = qv + (dtf / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        qvec[n - 1] = qv

    delta = sk * (psi2 @ Aop.T) - np.sqrt(2.0) * sk * phi1[:, -1:] * phi1
    b_td = a_td ** 2 + np.sqrt(2.0 * kap) * np.sum(hc * np.sum(qvec * delta, axis=1)) * dtf
    F_td = F_cz_haar(a_td, b_td)
    pop_end = float(np.linalg.norm(phi1[-1]) ** 2 + np.linalg.norm(psi2[-1]) ** 2)
    return F_freq, F_td, F_disp, a_f, b_f, spec_diff, ttail, pop_end


def verify_section_4_detuned_cavities():
    print("=" * 78)
    print("SECTION 4: Detuned N-Cavity Polariton & Leaky Band-Edge diag(1,a,a,b) Gates")
    print("=" * 78)
    t0 = time.time()

    Es = np.linspace(-5.0, 5.0, 100)
    for Delta, kap in [(0.0, 0.4), (0.72, 1.25), (-0.8, 0.7)]:
        H1 = np.array([[Delta, 1.0], [1.0, -0.5j * kap]], dtype=complex)
        vals, vecs = np.linalg.eig(H1)
        R = vecs[0, :] * np.linalg.inv(vecs)[:, 0]
        G2_eig = -np.sum((R[:, None, None] * R[None, :, None]) / (Es[None, None, :] - vals[:, None, None] - vals[None, :, None]), axis=(0, 1))
        assert float(np.max(np.abs(G2_1cav(Es, Delta, kap, 1.0) - G2_eig))) < 1e-13
    print("[4.1] Exact closed-form G2(E) for detuned N=1 emitter-cavity verified to < 1e-13.")

    def chain_H0(De, Dc, Js):
        M = len(Js) + 2
        H0 = np.zeros((M, M), dtype=float)
        H0[0, 0] = De
        H0[0, 1] = H0[1, 0] = 1.0
        for k, d in enumerate(Dc):
            H0[k + 1, k + 1] = d
        for k, J in enumerate(Js):
            H0[k + 1, k + 2] = H0[k + 2, k + 1] = J
        return H0

    configs = [
        ("N=1 resonant (kap=0.40)", np.array([[0.0, 1.0], [1.0, 0.0]]), 0.40, 20.0, 0.8636, 1e-5),
        ("N=1 detuned (De=0.72, kap=1.25)", np.array([[0.72, 1.0], [1.0, 0.0]]), 1.25, 24.0, 0.8689, 1e-5),
        ("N=2 detuned chain", chain_H0(0.3677, [-0.3374], [0.8301]), 1.5555, 16.0, 0.9020, 2e-5),
        ("N=2 general Fano", np.array([[-0.5412, 1.0, -0.2898], [1.0, -0.4005, 0.5425], [-0.2898, 0.5425, 0.0]]), 0.8442, 10.0, 0.9140, 2e-5),
        ("N=3 detuned chain", chain_H0(0.4081, [-0.2758, 0.0015], [0.6952, 0.9064]), 1.9432, 14.0, 0.9200, 2e-5),
        ("N=4 detuned chain", chain_H0(0.4524, [-0.2792, 0.0019, -0.0009], [0.6979, 0.7583, 1.1460]), 3.0386, 14.0, 0.9275, 2e-5),
        ("N=5 detuned chain", chain_H0(0.3483, [-0.2757, 0.0020, -0.0010, 0.0009], [0.6712, 0.7002, 0.8084, 1.3311]), 3.7207, 14.0, 0.9285, 2e-5),
    ]
    print("[4.2] Independent frequency-space vs 4th-order RK4 verification")
    print("      Architectures: Gate A (1 passive 3-level V-emitter + N pol.-deg. cav) |")
    print("                     Gate B (1 TLE + N cav + 2 active switches) | KLM (2 TLEs + 2N cav).")
    print("      (NOT realizable with 1 passive two-level emitter, which Theorem 0 caps at < 90.914%.)")
    n5_ab = None
    for name, H0, kap, W_use, F_min, diff_tol in configs:
        F_f, F_t, F_d, a_f, b_f, sdiff, tt, pop = opt_and_rk4_verify_network(H0, kap, N=512, W=W_use, sub=6)
        assert F_t > F_min and abs(F_f - F_t) < diff_tol and sdiff < 1e-5 and pop < 5e-5
        eta_c = eta_code_diag(a_f, b_f)
        F_surv_c = F_f / eta_c
        if name.startswith("N=5"):
            n5_ab = (a_f, b_f)
        print(f"      {name:32s}: F_freq={F_f:.6f}, F_RK4={F_t:.6f} (diff={abs(F_f-F_t):.1e}) | "
              f"F_disp={F_d:.5f}, eta_code={eta_c:.5f}, F_surv={F_surv_c:.5f}, |||h|-|f|||_2={sdiff:.1e}")

    a5, b5 = n5_ab
    print("[4.3] Switched Gate B (1 TLE + 5 detuned cavities + 2 active switches) switch & delay loss budget:")
    for eta_sw, eta_del in [(1.00, 1.00), (0.99, 0.99), (0.98, 0.99), (0.95, 0.98)]:
        m0 = eta_del
        m1 = eta_del * eta_sw * a5
        m2 = eta_del * (eta_sw ** 2) * b5
        Fu = float((abs(m0 + 2.0 * m1 - m2) ** 2 + m0 ** 2 + 2.0 * abs(m1) ** 2 + abs(m2) ** 2) / 20.0)
        eta_tot = (eta_del ** 2) * (1.0 + 2.0 * (eta_sw ** 2) + (eta_sw ** 4)) / 4.0
        print(f"      eta_sw={eta_sw:.2f}/sw, eta_del={eta_del:.2f}: F_unpost={Fu:.6f}, eta_phys={eta_tot:.5f}, F_ratio(eta_phys)={Fu/eta_tot:.6f}")

    # Exact N = infinity semi-infinite CROW bound-state trapping check
    De, Dc1, J = 0.45, -0.28, 0.72
    Nc = 192
    dw = 4.0 * J / Nc
    w = -2.0 * J + (np.arange(Nc) + 0.5) * dw
    vg = np.sqrt(np.maximum(0.0, 4.0 * J ** 2 - w ** 2))
    eik = (w + 1j * vg) / (2.0 * J)
    Sigma = 0.5 * w - 0.5j * vg
    D = (w - De) * (w - Dc1 - Sigma) - 1.0
    t_w = -(eik ** 2) * np.conj(D) / D
    se = 1j * np.sqrt(vg) * eik / D
    rho_c = (np.abs(se) ** 2) / (2.0 * np.pi)

    def G00_inv_out(om):
        sig_o = 0.5 * (om - np.sign(om) * np.sqrt(om ** 2 - 4.0 * J ** 2))
        return (om - De) - 1.0 / (om - Dc1 - sig_o)

    bound_states = []
    for side in [-1.0, 1.0]:
        dists = np.concatenate([[1e-8, 1e-6], np.geomspace(1e-4, 20.0, 300)])
        oms = side * (2.0 * J + dists)
        vals_o = np.array([G00_inv_out(om) for om in oms])
        for k in range(len(oms) - 1):
            if vals_o[k] * vals_o[k + 1] < 0.0:
                ob = brentq(G00_inv_out, min(oms[k], oms[k + 1]), max(oms[k], oms[k + 1]), xtol=1e-12)
                if abs(G00_inv_out(ob)) < 1e-6:
                    eps = 1e-6
                    Zb = 1.0 / ((G00_inv_out(ob + eps) - G00_inv_out(ob - eps)) / (2.0 * eps))
                    if 0.0 < Zb <= 1.001:
                        bound_states.append((ob, Zb))

    E_conv = 2.0 * w[0] + np.arange(2 * Nc - 1) * dw
    rho_cc = np.convolve(rho_c, rho_c, mode="full") * dw
    r_pad = np.zeros(8 * Nc, dtype=float)
    r_pad[: 2 * Nc - 1] = rho_cc
    G2_crow = 1j * np.pi * hilbert(r_pad)[: 2 * Nc - 1]

    def G00_eval(z):
        sq = np.sqrt(z - 2.0 * J) * np.sqrt(z + 2.0 * J)
        Sig = 0.5 * (z - sq)
        return (z - Dc1 - Sig) / ((z - De) * (z - Dc1 - Sig) - 1.0)

    for ob, Zb in bound_states:
        z = E_conv - ob + 1e-9j
        G00_c = G00_eval(z)
        for ob2, Zb2 in bound_states:
            G00_c = G00_c - Zb2 / (z - ob2)
        G2_crow = G2_crow - 2.0 * Zb * G00_c
    for ob1, Zb1 in bound_states:
        for ob2, Zb2 in bound_states:
            G2_crow = G2_crow - (Zb1 * Zb2) / (E_conv - ob1 - ob2 + 1e-9j)

    f_test = np.exp(-0.5 * ((w - 0.8) / 0.25) ** 2)
    f_test /= np.sqrt(np.sum(np.abs(f_test) ** 2) * dw)
    sf = se * f_test
    A_c = np.convolve(sf, sf, mode="full") * dw
    idx_c = np.arange(Nc)[:, None] + np.arange(Nc)[None, :]
    psi_crow = np.outer(t_w * f_test, t_w * f_test) + (1j / (2.0 * np.pi)) * np.outer(se, se) * (-1.0 / G2_crow[idx_c]) * A_c[idx_c]
    surv_crow = float(np.sum(np.abs(psi_crow) ** 2) * (dw ** 2))
    assert len(bound_states) == 2 and surv_crow < 0.96
    print(f"[4.4] Exact N=inf CROW (De=0.45, Dc1=-0.28, J=0.72): {len(bound_states)} discrete bound states, "
          f"propagating 2-photon survival = {surv_crow:.5f} (< 1 due to bound-state trapping).")
    print(f"      Section 4 passed in {time.time() - t0:.2f}s.\n")


if __name__ == "__main__":
    t_all = time.time()
    verify_section_0_single_emitter()
    verify_section_1_bare_emitter()
    verify_section_2_duda_kok()
    verify_section_3_tian_chen()
    verify_section_4_detuned_cavities()
    print("=" * 78)
    print(f"ALL PC-000881 VERIFICATION ASSERTIONS PASSED (exit 0) in {time.time() - t_all:.2f}s.")
    print("=" * 78)
