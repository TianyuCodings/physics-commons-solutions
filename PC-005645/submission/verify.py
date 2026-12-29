#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-005645 (revision of issue #11813):
Single-chip integration of active modulation, dispersion engineering,
and spectral filtering for frequency-bin qudits.

Reproduces every theoretical identity, published benchmark, and numerical
result in SOLUTION.md using only Python stdlib, numpy, and scipy.
"""

import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import unitary_group


# =============================================================================
# SECTION 1: TRAVELING-WAVE QFP (FAST FFT + ANALYTIC ADJOINT GRADIENT)
# =============================================================================

def qfp_forward_and_grad(x, U_target, sub_indices, ps_indices, N_P, H_harm,
                         lam_F=50.0, M_fft=256):
    """
    Exact multi-stage traveling-wave QFP forward pass + exact Wirtinger adjoint
    gradient on an M_fft-mode open frequency lattice (zero truncation aliasing
    when M_fft >> max modulation sidebands).

    Frequency bin m is stored at FFT index (m % M_fft).
    EOM action in frequency space is exact unitary convolution:
        E = FFT * diag(exp(i * phi(tau))) * IFFT
    where phi(tau) = sum_{h=1}^H delta_h cos(h * tau + alpha_h).
    """
    d = U_target.shape[0]
    M_ps = len(ps_indices)
    N_E = N_P + 1
    tau = np.linspace(0.0, 2.0 * np.pi, M_fft, endpoint=False)

    # Unpack parameters: 2*H_harm*(N_P+1) EOM params + M_ps*N_P pulse-shaper phases
    pos = 0
    d_list, a_list, ps_list = [], [], []
    for _ in range(N_E):
        d_list.append(x[pos:pos + H_harm]); pos += H_harm
        a_list.append(x[pos:pos + H_harm]); pos += H_harm
    for _ in range(N_P):
        ps_list.append(x[pos:pos + M_ps]); pos += M_ps

    sub_fft = np.array([m % M_fft for m in sub_indices], dtype=int)
    ps_fft = np.array([m % M_fft for m in ps_indices], dtype=int)

    # Forward pass propagating only d columns (M_fft x d)
    U_in = np.zeros((M_fft, d), dtype=complex)
    for col, idx in enumerate(sub_fft):
        U_in[idx, col] = 1.0

    U_stages = [U_in]
    u_time_stages = []
    exp_phi_stages = []
    V_stages = []
    P_stages = []

    cur = U_in
    for s in range(N_E):
        phi = np.zeros(M_fft)
        for h in range(H_harm):
            phi += d_list[s][h] * np.cos((h + 1) * tau + a_list[s][h])
        ep = np.exp(1j * phi)
        u_t = np.fft.ifft(cur, axis=0)
        v_f = np.fft.fft(ep[:, None] * u_t, axis=0)
        u_time_stages.append(u_t)
        exp_phi_stages.append(ep)
        V_stages.append(v_f)
        if s < N_P:
            P = np.ones(M_fft, dtype=complex)
            P[ps_fft] = np.exp(1j * ps_list[s])
            P_stages.append(P)
            cur = P[:, None] * v_f
            U_stages.append(cur)

    W = V_stages[-1][sub_fft, :]
    trW = float(np.real(np.trace(W.conj().T @ W)))
    P_W = trW / d
    T_ov = np.trace(U_target.conj().T @ W)
    F_W = float((np.abs(T_ov) ** 2) / (d * trW)) if trW > 1e-15 else 0.0
    loss = lam_F * (1.0 - F_W) + (1.0 - P_W)

    # Adjoint gradient: d(loss) = Re Tr(G_W^dag dW)
    G_P = (2.0 / d) * W
    G_F = (2.0 * T_ov / (d * trW)) * U_target - (2.0 * F_W / trW) * W
    G_W = -lam_F * G_F - G_P

    G_v = np.zeros((M_fft, d), dtype=complex)
    G_v[sub_fft, :] = G_W

    grad_d = [None] * N_E
    grad_a = [None] * N_E
    grad_ps = [None] * N_P

    for s in range(N_E - 1, -1, -1):
        g_t = np.fft.ifft(G_v, axis=0) * M_fft
        dL_dphi = -np.imag(exp_phi_stages[s] * np.sum(g_t.conj() * u_time_stages[s], axis=1))
        gd = np.zeros(H_harm)
        ga = np.zeros(H_harm)
        for h in range(H_harm):
            ang = (h + 1) * tau + a_list[s][h]
            gd[h] = float(np.dot(dL_dphi, np.cos(ang)))
            ga[h] = float(np.dot(dL_dphi, -d_list[s][h] * np.sin(ang)))
        grad_d[s] = gd
        grad_a[s] = ga

        G_u = np.fft.fft(exp_phi_stages[s].conj()[:, None] * (g_t / M_fft), axis=0)

        if s > 0:
            P_prev = P_stages[s - 1]
            V_prev = V_stages[s - 1]
            dL_dps_all = -np.imag(P_prev * np.sum(G_u.conj() * V_prev, axis=1))
            grad_ps[s - 1] = dL_dps_all[ps_fft]
            G_v = P_prev.conj()[:, None] * G_u

    grad = []
    for s in range(N_E):
        grad.append(grad_d[s])
        grad.append(grad_a[s])
    for s in range(N_P):
        grad.append(grad_ps[s])
    return loss, np.concatenate(grad), F_W, P_W, W


def optimize_qfp(U_target, sub_indices, ps_indices, N_P=1, H_harm=2,
                 lam_F=50.0, n_restarts=10, seed=0, M_fft=128):
    rng = np.random.default_rng(seed)
    N_E = N_P + 1
    M_ps = len(ps_indices)
    best_loss = 1e9
    best_x = None

    def fg(x):
        l, g, _, _, _ = qfp_forward_and_grad(
            x, U_target, sub_indices, ps_indices, N_P, H_harm, lam_F=lam_F, M_fft=M_fft
        )
        return l, g

    for _ in range(n_restarts):
        x0 = []
        for _ in range(N_E):
            x0.append(rng.uniform(0.15, 1.4, H_harm))
            x0.append(rng.uniform(-np.pi, np.pi, H_harm))
        for _ in range(N_P):
            x0.append(rng.uniform(-np.pi, np.pi, M_ps))
        x0 = np.concatenate(x0)
        res = minimize(fg, x0, method="L-BFGS-B", jac=True, options={"maxiter": 300, "ftol": 1e-12})
        if res.fun < best_loss:
            best_loss = res.fun
            best_x = res.x

    # High-resolution final evaluation (M_fft=512)
    _, _, F_W, P_W, W = qfp_forward_and_grad(
        best_x, U_target, sub_indices, ps_indices, N_P, H_harm, lam_F=lam_F, M_fft=512
    )
    return F_W, P_W, W, best_x


# =============================================================================
# SECTION 2: DISPERSION-ENGINEERED STAR PHOTONIC MOLECULE (DE-SPM)
# =============================================================================

def build_star_molecule(omegas, weights=None):
    """Exact arrowhead inverse-spectral construction (Theorem 2)."""
    d = len(omegas)
    omegas = np.asarray(omegas, dtype=float)
    if weights is None:
        weights = np.ones(d) / d
    else:
        weights = np.asarray(weights, dtype=float)
        weights = weights / np.sum(weights)
    R = lambda lam: np.sum(weights / (lam - omegas))
    dR = lambda lam: -np.sum(weights / (lam - omegas) ** 2)
    nus = [float(np.sum(weights * omegas))]
    Js = []
    for k in range(d - 1):
        eps = 1e-12 * (omegas[k + 1] - omegas[k])
        root = brentq(R, omegas[k] + eps, omegas[k + 1] - eps, xtol=1e-15, rtol=1e-15)
        nus.append(root)
        Js.append(float(np.sqrt(-1.0 / dR(root))))
    H0 = np.diag(nus)
    for k in range(d - 1):
        H0[0, k + 1] = Js[k]
        H0[k + 1, 0] = Js[k]
    _, Psi = np.linalg.eigh(H0)
    for a in range(d):
        if Psi[0, a] < 0:
            Psi[:, a] *= -1
    return H0, np.array(nus), np.array(Js), Psi


def _cayley_harmonic_score(U, chi):
    """Dimensionless harmonic-weighted off-diagonal Cayley drive score J_harm(chi)."""
    d = U.shape[0]
    W = np.exp(1j * chi) * U
    H1 = -1j * (np.eye(d) + W) @ np.linalg.inv(np.eye(d) - W)
    H1 = 0.5 * (H1 + H1.conj().T)
    score = 0.0
    for h in range(1, d):
        for a in range(d - h):
            score += (h ** 2) * (abs(H1[a + h, a]) ** 2)
    return float(score)


def optimal_cayley_phase(U, gap_tol=1e-9, score_tol=1e-9):
    """
    Universal Pigeonhole global phase chi* guaranteeing ||H||_2 <= gamma_e cot(pi/(2d)),
    with deterministic, global-phase-invariant tie-breaking when multiple eigenphase
    gaps tie for maximum (within gap_tol):
      1. Snap eigenphases within 1e-12 of 2*pi to 0 before sorting.
      2. Collect all gaps within gap_tol of max(gaps).
      3. If multiple gaps tie, minimize the harmonic-weighted off-diagonal drive score
         J_harm(chi) = sum_{h=1}^{d-1} h^2 sum_{a=0}^{d-1-h} |H_1(chi)_{a+h,a}|^2,
         which suppresses higher-harmonic (h >= 2) drives and non-RWA leakage.
      4. If J_harm also ties within score_tol (exact cyclic/permutation symmetries),
         select the smallest canonical chi in [0, 2*pi).
    """
    ev = np.linalg.eigvals(U)
    angs = np.angle(ev) % (2.0 * np.pi)
    angs[angs >= 2.0 * np.pi - 1e-12] = 0.0
    angs = np.sort(angs)
    gaps = np.diff(np.append(angs, angs[0] + 2.0 * np.pi))
    max_gap = float(np.max(gaps))
    tied = np.where(gaps >= max_gap - gap_tol)[0]

    candidates = []
    for k in tied:
        mid = angs[k] + 0.5 * gaps[k]
        chi = float((-mid) % (2.0 * np.pi))
        if chi >= 2.0 * np.pi - 1e-12 or chi < 1e-12:
            chi = 0.0
        candidates.append(chi)

    if len(candidates) == 1:
        return candidates[0]

    scored = [(_cayley_harmonic_score(U, chi), chi) for chi in candidates]
    min_score = min(s for s, _ in scored)
    best_chis = [chi for s, chi in scored if s <= min_score + score_tol]
    return float(min(best_chis))


def inverse_cayley(U, gamma_e_mode, chi=None):
    d = U.shape[0]
    if chi is None:
        chi = optimal_cayley_phase(U)
    W = np.exp(1j * chi) * U
    H = -1j * gamma_e_mode * (np.eye(d) + W) @ np.linalg.inv(np.eye(d) - W)
    H = 0.5 * (H + H.conj().T)
    return H, chi


def map_H_to_controls(H_target, Psi, use_all_couplers=True):
    """Map d x d Hermitian generator H_target to minimum-norm (d_dc, dJ, mod_h)."""
    d = H_target.shape[0]
    M_dc_rows = [Psi[r, :] ** 2 for r in range(d)]
    if use_all_couplers:
        for r in range(1, d):
            M_dc_rows.append(2.0 * Psi[0, :] * Psi[r, :])
    else:
        M_dc_rows.append(2.0 * Psi[0, :] * Psi[1, :])
    M_dc_aug = np.column_stack(M_dc_rows)
    x_dc, _, _, _ = np.linalg.lstsq(M_dc_aug, np.real(np.diag(H_target)), rcond=None)
    d_ring_dc = x_dc[:d]
    dJ_vec = np.zeros(d - 1)
    if use_all_couplers:
        dJ_vec[:] = x_dc[d:]
    else:
        dJ_vec[0] = x_dc[d]

    mod_h = np.zeros((d, d - 1), dtype=complex)
    for h in range(1, d):
        M_h = np.vstack([Psi[:, a + h] * Psi[:, a] for a in range(d - h)])
        rhs_h = np.array([H_target[a + h, a] for a in range(d - h)], dtype=complex)
        c_h, _, _, _ = np.linalg.lstsq(M_h, rhs_h, rcond=None)
        mod_h[:, h - 1] = c_h
    return d_ring_dc, dJ_vec, mod_h


def floquet_scattering(H0_base, d_ring_dc, dJ_vec, mod_h, gamma_e_bus, gamma_i,
                       omegas_in, detuning_in=0.0, N_side=6, probe_bins=None,
                       return_diss=False):
    """Exact steady-state multi-sideband Floquet CMT scattering matrix (no RWA)."""
    d = H0_base.shape[0]
    Dw = omegas_in[1] - omegas_in[0]
    w_ref = omegas_in[0]
    in_bins = list(range(d)) if probe_bins is None else list(probe_bins)
    n_min = min(0, min(in_bins)) - N_side
    n_max = max(d - 1, max(in_bins)) + N_side
    n_list = np.arange(n_min, n_max + 1)
    M = len(n_list)
    idx_map = {int(n): k for k, n in enumerate(n_list)}

    H_static = H0_base.copy() + np.diag(d_ring_dc)
    for r in range(1, d):
        H_static[0, r] += dJ_vec[r - 1]
        H_static[r, 0] += dJ_vec[r - 1]

    Gamma = np.diag([gamma_e_bus] + [0.0] * (d - 1)) + gamma_i * np.eye(d)
    A = np.zeros((M * d, M * d), dtype=complex)
    H_num = mod_h.shape[1]
    for k, n in enumerate(n_list):
        wn = w_ref + n * Dw + detuning_in
        A[k * d:(k + 1) * d, k * d:(k + 1) * d] = Gamma + 1j * (H_static - wn * np.eye(d))
        for h in range(1, H_num + 1):
            C_h = np.diag(mod_h[:, h - 1])
            if (n - h) in idx_map:
                kp = idx_map[n - h]
                A[k * d:(k + 1) * d, kp * d:(kp + 1) * d] += 1j * C_h
            if (n + h) in idx_map:
                kp = idx_map[n + h]
                A[k * d:(k + 1) * d, kp * d:(kp + 1) * d] += 1j * C_h.conj()

    n_in = len(in_bins)
    rhs = np.zeros((M * d, n_in), dtype=complex)
    for j, m in enumerate(in_bins):
        rhs[idx_map[m] * d + 0, j] = np.sqrt(2.0 * gamma_e_bus)
    sol = np.linalg.solve(A, rhs)

    S_full = np.zeros((M, n_in), dtype=complex)
    for j, m in enumerate(in_bins):
        S_full[idx_map[m], j] = 1.0
    for k in range(M):
        S_full[k, :] -= np.sqrt(2.0 * gamma_e_bus) * sol[k * d + 0, :]

    sub_idx = [idx_map[m] for m in range(d)]
    S_sub = S_full[sub_idx, :]
    if return_diss:
        P_diss = 2.0 * gamma_i * np.sum(np.abs(sol) ** 2, axis=0)
        return S_sub, S_full, n_list, P_diss
    return S_sub, S_full, n_list


def synthesize_despm(U_target, H0_base, Psi, gamma_e_mode, gamma_i, omegas,
                     n_iter=18, beta=0.7, N_side_iter=5, use_all_couplers=True,
                     chi=None):
    """Analytic Cayley seed + Iterated-Cayley Bloch-Siegert pre-distortion."""
    d = U_target.shape[0]
    gamma_e_bus = d * gamma_e_mode
    H_goal, chi_star = inverse_cayley(U_target, gamma_e_mode, chi=chi)
    H_cmd = H_goal.copy()
    for _ in range(n_iter):
        d_dc, dJ, mod_h = map_H_to_controls(H_cmd, Psi, use_all_couplers=use_all_couplers)
        S_s, _, _ = floquet_scattering(
            H0_base, d_dc, dJ, mod_h, gamma_e_bus, gamma_i, omegas, N_side=N_side_iter
        )
        u_svd, _, vh_svd = np.linalg.svd(S_s)
        U_real = u_svd @ vh_svd
        g_phase = np.angle(np.trace((np.exp(1j * chi_star) * U_target).conj().T @ U_real))
        U_aligned = np.exp(-1j * g_phase) * U_real
        if np.min(np.abs(1.0 - np.linalg.eigvals(U_aligned))) < 1e-3:
            break
        H_eff = -1j * gamma_e_mode * (np.eye(d) + U_aligned) @ np.linalg.inv(np.eye(d) - U_aligned)
        H_eff = 0.5 * (H_eff + H_eff.conj().T)
        err = H_goal - H_eff
        if np.linalg.norm(err) / (gamma_e_mode + 1e-15) < 1e-7:
            break
        H_cmd = H_cmd + beta * err
    d_dc, dJ, mod_h = map_H_to_controls(H_cmd, Psi, use_all_couplers=use_all_couplers)
    return d_dc, dJ, mod_h, chi_star


def eval_gate(S_sub, S_full, U_target):
    d = U_target.shape[0]
    P_in = float(np.real(np.trace(S_sub.conj().T @ S_sub)) / d)
    P_tot = float(np.real(np.sum(np.abs(S_full) ** 2)) / d)
    L_out = P_tot - P_in
    F_W = float(np.abs(np.trace(U_target.conj().T @ S_sub)) ** 2 / (d * np.real(np.trace(S_sub.conj().T @ S_sub))))
    return F_W, P_in, L_out, 1.0 - P_tot


def peak_eo_shift(d_dc, mod_h):
    ts = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    d, H_num = mod_h.shape
    max_val = 0.0
    for r in range(d):
        sig = np.full_like(ts, d_dc[r])
        for h in range(1, H_num + 1):
            sig += 2.0 * np.real(mod_h[r, h - 1] * np.exp(-1j * h * ts))
        max_val = max(max_val, float(np.max(np.abs(sig))))
    return max_val


def main():
    t0 = time.time()
    nu0_GHz = 193.5e3  # 1550 nm optical carrier

    print("=========================================================================")
    print("VERIFICATION SUITE FOR PC-005645 (REVISION OF ISSUE #11813)")
    print("=========================================================================")

    # -------------------------------------------------------------------------
    # CHECK 0: VERIFY ANALYTIC ADJOINT GRADIENT OF TRAVELING-WAVE QFP
    # -------------------------------------------------------------------------
    rng_g = np.random.default_rng(7)
    U_chk = unitary_group.rvs(3, random_state=rng_g)
    x_chk = rng_g.uniform(-1.0, 1.0, size=2 * 4 + 4)
    l0, g_ana, _, _, _ = qfp_forward_and_grad(x_chk, U_chk, [0, 1, 2], [-1, 0, 1, 2], 1, 2, M_fft=128)
    g_num = np.zeros_like(x_chk)
    eps_fd = 1e-6
    for i in range(len(x_chk)):
        xp = x_chk.copy(); xp[i] += eps_fd
        xm = x_chk.copy(); xm[i] -= eps_fd
        lp = qfp_forward_and_grad(xp, U_chk, [0, 1, 2], [-1, 0, 1, 2], 1, 2, M_fft=128)[0]
        lm = qfp_forward_and_grad(xm, U_chk, [0, 1, 2], [-1, 0, 1, 2], 1, 2, M_fft=128)[0]
        g_num[i] = (lp - lm) / (2.0 * eps_fd)
    grad_err = float(np.max(np.abs(g_ana - g_num)))
    print(f"\n[0] QFP adjoint gradient check: max|g_ana - g_fd| = {grad_err:.2e}")
    assert grad_err < 1e-7

    # -------------------------------------------------------------------------
    # CHECK 1: PUBLISHED TRAVELING-WAVE QFP BENCHMARKS & NUMERICAL SU(3) STUDY
    # -------------------------------------------------------------------------
    print("\n[1] Published Traveling-Wave QFP Benchmarks & Numerical Haar SU(3) Study")
    H2 = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
    w3 = np.exp(2j * np.pi / 3)
    F3 = np.array([[1, 1, 1], [1, w3, w3 ** 2], [1, w3 ** 2, w3]], dtype=complex) / np.sqrt(3)

    # 1a. Lukens & Lougovski (2017) / Lu et al. (PRL 2018) d=2 Hadamard (single-tone, step PS)
    M_step = 256
    ps_step_idx = list(range(1, M_step // 2))
    x_ll = np.concatenate([[0.8169, np.pi / 2, 0.8169, -np.pi / 2], np.full(len(ps_step_idx), np.pi)])
    _, _, F_ll, P_ll, _ = qfp_forward_and_grad(x_ll, H2, [0, 1], ps_step_idx, 1, 1, M_fft=M_step)
    print(f"  Lukens-Lougovski d=2 Hadamard (theta=0.8169, step PS): F_W={F_ll:.6f}, P_W={P_ll:.6f} (lit: 0.9999, 0.9760)")
    assert abs(F_ll - 0.9999) < 2e-4 and abs(P_ll - 0.9760) < 2e-4

    # 1b. Congia et al. (2026) 4-channel silicon waveshaper d=2 Hadamard (H=1)
    F_c2, P_c2, _, _ = optimize_qfp(H2, [0, 1], [-1, 0, 1, 2], N_P=1, H_harm=1, n_restarts=10, seed=1)
    print(f"  Congia 4-ch WS d=2 Hadamard (N_P=1, H=1):              F_W={F_c2:.6f}, P_W={P_c2:.6f} (lit: >0.999, >0.94)")
    assert F_c2 > 0.9999 and P_c2 > 0.97

    # 1c. Congia et al. (2026) add-drop MRR pair insertion loss model T = (1 - Q_L/Q_i)^4
    for ratio in [0.25, 0.27, 0.29]:
        T_ad = (1.0 - ratio) ** 4
        IL_ad = -10.0 * np.log10(T_ad)
        print(f"  Si add-drop MRR pair (Q_L/Q_i={ratio:.2f}): T={T_ad:.4f}, IL={IL_ad:.2f} dB (lit: 5-6 dB)")
    assert 4.9 < -10.0 * np.log10((1.0 - 0.25) ** 4) < 5.1
    assert 5.9 < -10.0 * np.log10((1.0 - 0.29) ** 4) < 6.1

    # 1d. Confined 3-factor C2*D*C1 rank check in SU(3): 3d - 3 = 6 < 8 (distinct from open lattice!)
    def _confined_cdc(p):
        C1 = F3.conj().T @ np.diag(np.exp(1j * p[0:3])) @ F3
        D = np.diag(np.exp(1j * p[3:6]))
        C2 = F3.conj().T @ np.diag(np.exp(1j * p[6:9])) @ F3
        U = C2 @ D @ C1
        return U * np.exp(-1j * np.angle(np.linalg.det(U)) / 3.0)

    p_cdc = np.random.default_rng(0).uniform(-1.0, 1.0, 9)
    U_cdc0 = _confined_cdc(p_cdc)
    J_cdc = []
    for k in range(9):
        dp = np.zeros(9); dp[k] = 1e-6
        dU = (_confined_cdc(p_cdc + dp) - _confined_cdc(p_cdc - dp)) / 2e-6
        X = -1j * (U_cdc0.conj().T @ dU)
        J_cdc.append([X[0, 0].real, X[1, 1].real, X[0, 1].real, X[0, 1].imag,
                      X[0, 2].real, X[0, 2].imag, X[1, 2].real, X[1, 2].imag])
    cdc_rank = int(np.sum(np.linalg.svd(np.array(J_cdc), compute_uv=False) > 1e-8))
    print(f"  Confined 3-factor C2*D*C1 Jacobian rank in SU(3):      rank={cdc_rank} (= 3d-3 = 6 < 8 = dim SU(3))")
    assert cdc_rank == 6

    # 1e. Lu et al. (PRL 2018) d=3 DFT Tritter: M=4 vs M=9 channels
    F_t4, P_t4, _, _ = optimize_qfp(F3, [0, 1, 2], [-1, 0, 1, 2], N_P=1, H_harm=2, n_restarts=12, seed=2)
    F_t9, P_t9, _, _ = optimize_qfp(F3, [0, 1, 2], list(range(-3, 6)), N_P=1, H_harm=2, n_restarts=12, seed=3)
    print(f"  3-elem QFP d=3 Tritter (H=2, M=4 ch, 12 ctrls):        F_W={F_t4:.6f}, P_W={P_t4:.6f}")
    print(f"  3-elem QFP d=3 Tritter (H=2, M=9 ch, 17 ctrls):        F_W={F_t9:.6f}, P_W={P_t9:.6f} (lit: 0.9999, 0.9733)")
    assert F_t9 > 0.9995 and P_t9 > 0.968 and P_t4 < 0.90

    # 1f. Numerical open-lattice Haar-random SU(3) study across depth N_P = 1, 2, 3
    # Using measured silicon losses from Congia et al. (2026): 1.5 dB/EOM, 5.5 dB/WS, with idealized control
    rng_u = np.random.default_rng(2026)
    U_haar3_qfp = [unitary_group.rvs(3, random_state=rng_u) for _ in range(25)]
    il_eom_si = 1.5
    il_ws_si = 5.5
    print("\n  Open-lattice QFP numerical study on 25 Haar-random SU(3) gates")
    print("  (measured Si component losses from Congia et al. 2026: 1.5 dB/EOM, 5.5 dB/WS, idealized control):")
    qfp_depth_stats = {}
    for label, N_P, H_h, ps_idx in [
        ("Congia chip (N_P=1, H=1, M=4)", 1, 1, [-1, 0, 1, 2]),
        ("3-elem (N_P=1, H=2, M=4)",      1, 2, [-1, 0, 1, 2]),
        ("3-elem (N_P=1, H=2, M=9)",      1, 2, list(range(-3, 6))),
        ("5-elem (N_P=2, H=2, M=9)",      2, 2, list(range(-3, 6))),
        ("7-elem (N_P=3, H=2, M=9)",      3, 2, list(range(-3, 6))),
    ]:
        n_ctrl = 2 * H_h * (N_P + 1) + len(ps_idx) * N_P
        Fs, Ps = [], []
        for k, U in enumerate(U_haar3_qfp):
            Fk, Pk, _, _ = optimize_qfp(U, [0, 1, 2], ps_idx, N_P=N_P, H_harm=H_h, n_restarts=8, seed=100 + k)
            Fs.append(Fk); Ps.append(Pk)
        il_hw = (N_P + 1) * il_eom_si + N_P * il_ws_si
        t_net = (10.0 ** (-il_hw / 10.0)) * float(np.median(Ps))
        qfp_depth_stats[label] = (float(np.median(Fs)), float(np.min(Fs)), float(np.median(Ps)), float(np.min(Ps)), il_hw, t_net, n_ctrl)
        print(f"    {label:30s} ({n_ctrl:2d} ctrls) | F med={np.median(Fs):.4f} (min={np.min(Fs):.4f}) | "
              f"P_W med={np.median(Ps):.4f} (min={np.min(Ps):.4f}) | Si IL={il_hw:4.1f} dB -> net T={100*t_net:5.2f}%")

    # Extended open-lattice check (first 10 Haar gates) with higher harmonics/channels: H=3, M=15 (27 controls)
    Fs_h3, Ps_h3 = [], []
    for k, U in enumerate(U_haar3_qfp[:10]):
        Fk, Pk, _, _ = optimize_qfp(U, [0, 1, 2], list(range(-6, 9)), N_P=1, H_harm=3, n_restarts=8, seed=300 + k)
        Fs_h3.append(Fk); Ps_h3.append(Pk)
    il_3e = 2 * il_eom_si + il_ws_si
    t_net_h3 = (10.0 ** (-il_3e / 10.0)) * float(np.median(Ps_h3))
    print(f"    {'3-elem (N_P=1, H=3, M=15, n=10)':30s} (27 ctrls) | F med={np.median(Fs_h3):.4f} (min={np.min(Fs_h3):.4f}) | "
          f"P_W med={np.median(Ps_h3):.4f} (min={np.min(Ps_h3):.4f}) | Si IL={il_3e:4.1f} dB -> net T={100*t_net_h3:5.2f}%")

    # Numerical observations verified across multi-start open-lattice L-BFGS-B runs
    assert qfp_depth_stats["3-elem (N_P=1, H=2, M=9)"][2] < 0.85
    assert float(np.median(Ps_h3)) < 0.90
    assert qfp_depth_stats["5-elem (N_P=2, H=2, M=9)"][2] > 0.985
    assert qfp_depth_stats["5-elem (N_P=2, H=2, M=9)"][0] > 0.9995

    # -------------------------------------------------------------------------
    # CHECK 2: EXACT THEOREMS 2, 3, 4 (ARROWHEAD, CAUCHY RANK, RESIDUE FORMULA)
    # -------------------------------------------------------------------------
    print("\n[2] Exact Theorems 2, 3, 4 Verification for d = 2, 3, 4, 5, 6, 8")
    for d in [2, 3, 4, 5, 6, 8]:
        omegas = np.arange(d, dtype=float) - (d - 1) / 2.0
        H0, nus, Js, Psi = build_star_molecule(omegas)
        evals = np.linalg.eigvalsh(H0)
        assert np.max(np.abs(evals - omegas)) < 1e-13
        assert np.max(np.abs(Psi[0, :] ** 2 - 1.0 / d)) < 1e-13

        if d == 3:
            assert np.allclose(nus, [0.0, -1 / np.sqrt(3), 1 / np.sqrt(3)], atol=1e-14)
            assert np.allclose(Js, [1 / np.sqrt(3), 1 / np.sqrt(3)], atol=1e-14)
        if d == 4:
            assert np.allclose(nus, [0.0, -np.sqrt(5) / 2, 0.0, np.sqrt(5) / 2], atol=1e-14)
            assert np.allclose(Js, [np.sqrt(2 / 5), 3 * np.sqrt(5) / 10, np.sqrt(2 / 5)], atol=1e-14)

        # Lagrange null vector v_a = 1/P'(omega_a)
        v_un = np.array([1.0 / np.prod([omegas[a] - omegas[b] for b in range(d) if b != a]) for a in range(d)])
        v_hat = v_un / np.linalg.norm(v_un)
        M0 = Psi ** 2
        sv0 = np.linalg.svd(M0, compute_uv=False)
        res_null = float(np.linalg.norm(M0 @ v_hat))
        assert res_null < 1e-14 and sv0[-2] > 1e-2 and sv0[-1] < 1e-14

        # Residue theorem: v_un . u^(J_2) = -2 J_2 / (d P(nu_2)) != 0
        u_J2 = 2.0 * Psi[0, :] * Psi[1, :]
        P_nu2 = float(np.prod(nus[1] - omegas))
        err_res = abs(float(np.dot(v_un, u_J2)) - (-2.0 * Js[0] / (d * P_nu2)))
        assert err_res < 1e-14

        # Symmetric coupler scaling vanishes for d >= 3
        u_Jsym = np.array([Psi[:, a] @ (H0 - np.diag(np.diag(H0))) @ Psi[:, a] for a in range(d)])
        sym_dot = abs(float(np.dot(v_un, u_Jsym)))
        if d >= 3:
            assert sym_dot < 1e-13
        else:
            assert sym_dot > 0.5

        # Conditioning comparison: single coupler J_2 vs all (d-1) couplers
        sv_one = np.linalg.svd(np.vstack([M0, u_J2]), compute_uv=False)
        sv_all = np.linalg.svd(np.vstack([M0] + [2.0 * Psi[0, :] * Psi[r, :] for r in range(1, d)]), compute_uv=False)
        assert sv_one[-1] > 1e-2 and sv_all[-1] > 0.5

        # Leaf-only and full-star Cauchy Schur-product full rank (d - h)
        min_leaf_sv = min(
            float(np.linalg.svd(np.vstack([Psi[1:, a + h] * Psi[1:, a] for a in range(d - h)]), compute_uv=False)[-1])
            for h in range(1, d)
        )
        min_all_sv = min(
            float(np.linalg.svd(np.vstack([Psi[:, a + h] * Psi[:, a] for a in range(d - h)]), compute_uv=False)[-1])
            for h in range(1, d)
        )
        assert min_leaf_sv > 1e-3 and min_all_sv > 1e-3
        print(f"  d={d}: ||M0 v_lag||={res_null:.2e}, err_res={err_res:.2e}, "
              f"sv_min(1 cpl)={sv_one[-1]:.4f}, sv_min(d-1 cpl)={sv_all[-1]:.4f}, "
              f"min_sv(leaf)={min_leaf_sv:.4f}, min_sv(all)={min_all_sv:.4f}")

    # Pigeonhole RF-drive bound ||H(chi*)||_2 / gamma_e <= cot(pi/(2d))
    rng_p = np.random.default_rng(99)
    print("\n  Universal Pigeonhole Cayley Drive Bound check (500 Haar-random U per d):")
    for d in [2, 3, 4, 5, 6]:
        bound = 1.0 / np.tan(np.pi / (2.0 * d))
        max_n = 0.0
        for _ in range(500):
            U = unitary_group.rvs(d, random_state=rng_p)
            H, _ = inverse_cayley(U, 1.0)
            max_n = max(max_n, float(np.linalg.norm(H, 2)))
        assert max_n <= bound + 1e-11
        print(f"    d={d}: max ||H(chi*)||_2/gamma_e = {max_n:.4f} <= cot(pi/{2*d}) = {bound:.4f}")

    # -------------------------------------------------------------------------
    # CHECK 3: FULL FLOQUET PASSIVITY, CANONICAL & HAAR SU(3), COUPLER MODES,
    #          DETERMINISTIC TIE-BREAK, BYPASS, FLEX-GRID
    # -------------------------------------------------------------------------
    print("\n[3] Full Non-RWA Floquet Verification: d=3 DE-SPM (modeled TFLN Q_i=2e6, ideal control, Delta_nu=15 GHz, ge=0.75 GHz)")
    d = 3
    Dw15 = 2.0 * np.pi * 15.0
    om15 = (np.arange(d) - 1.0) * Dw15
    H0_3, _, _, Psi_3 = build_star_molecule(om15)
    ge15 = 2.0 * np.pi * 0.75
    gi_tfln = 2.0 * np.pi * (nu0_GHz / (2.0 * 2.0e6))  # 0.048375 GHz

    X3 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], dtype=complex)
    Z3 = np.diag([1.0, np.exp(1j * 0.7), np.exp(1j * 2.1)])
    H01_emb = np.array([[1 / np.sqrt(2), 1 / np.sqrt(2), 0],
                        [1 / np.sqrt(2), -1 / np.sqrt(2), 0],
                        [0, 0, 1]], dtype=complex)

    print("  Canonical d=3 gates (all d-1=2 per-gate DC coupler trims, use_all_couplers=True):")
    for name, U_t in [("DFT Tritter F3", F3), ("Cyclic Shift X3", X3),
                      ("Phase Gate Z3", Z3), ("Embedded H01+I", H01_emb)]:
        d_dc0, dJ0, mh0, _ = synthesize_despm(U_t, H0_3, Psi_3, ge15, 0.0, om15, use_all_couplers=True)
        Ss0, Sf0, _, _ = floquet_scattering(H0_3, d_dc0, dJ0, mh0, 3 * ge15, 0.0, om15, N_side=8, return_diss=True)
        u_err = float(np.max(np.abs(np.sum(np.abs(Sf0) ** 2, axis=0) - 1.0)))
        F0, P0, L0, _ = eval_gate(Ss0, Sf0, U_t)
        assert u_err < 1e-13 and F0 > 0.99999

        d_dc, dJ, mh, _ = synthesize_despm(U_t, H0_3, Psi_3, ge15, gi_tfln, om15, use_all_couplers=True)
        Ss, Sf, _, Pdiss = floquet_scattering(H0_3, d_dc, dJ, mh, 3 * ge15, gi_tfln, om15, N_side=8, return_diss=True)
        b_err = float(np.max(np.abs(np.sum(np.abs(Sf) ** 2, axis=0) + Pdiss - 1.0)))
        F, P_in, L_out, _ = eval_gate(Ss, Sf, U_t)
        pk = peak_eo_shift(d_dc, mh) / (2.0 * np.pi)
        assert b_err < 1e-13 and F > 0.9975 and P_in > 0.81 and L_out < 0.007
        print(f"    {name:16s} | Lossless: F={F0:.7f}, L={L0:.5f}, |S|^2-1={u_err:.1e} | "
              f"TFLN: F={F:.6f}, P_in={P_in:.4f} ({-10*np.log10(P_in):.3f} dB), L={L_out:.5f}, pk={pk:.2f} GHz, bal={b_err:.1e}")

    # 100 Haar-random SU(3) gates: BOTH coupler modes explicitly benchmarked
    print("\n  100 Haar-random SU(3) gates — All (d-1=2) vs. Single (J_2 only) per-gate DC coupler trim:")
    rng_h3 = np.random.default_rng(2026)
    U_haar3_100 = [unitary_group.rvs(3, random_state=rng_h3) for _ in range(100)]
    for mode_lbl, use_all, min_F_req in [
        ("All d-1=2 DC couplers (use_all_couplers=True)",  True,  0.997),
        ("Single J_2 DC coupler (use_all_couplers=False)", False, 0.996),
    ]:
        Fs, Ps, Ls, pks, dJ_maxs = [], [], [], [], []
        for U in U_haar3_100:
            d_dc, dJ, mh, _ = synthesize_despm(U, H0_3, Psi_3, ge15, gi_tfln, om15, use_all_couplers=use_all)
            Ss, Sf, _ = floquet_scattering(H0_3, d_dc, dJ, mh, 3 * ge15, gi_tfln, om15, N_side=7)
            F, P_in, L_out, _ = eval_gate(Ss, Sf, U)
            Fs.append(F); Ps.append(P_in); Ls.append(L_out)
            pks.append(peak_eo_shift(d_dc, mh) / (2.0 * np.pi))
            dJ_maxs.append(float(np.max(np.abs(dJ)) / (2.0 * np.pi)))
        print(f"    {mode_lbl}:")
        print(f"      F med={np.median(Fs):.6f} (min={np.min(Fs):.6f}), "
              f"P_in med={np.median(Ps):.4f} ({-10*np.log10(np.median(Ps)):.3f} dB, min={np.min(Ps):.4f}), "
              f"L med={np.median(Ls):.5f} (max={np.max(Ls):.5f}), "
              f"pk med={np.median(pks):.2f} GHz (max={np.max(pks):.2f} GHz), max|dJ|={np.max(dJ_maxs):.2f} GHz")
        assert np.median(Fs) > 0.999 and np.min(Fs) > min_F_req and np.median(Ps) > 0.85

    # Explicit verification of deterministic Cayley phase tie-break on phase target (0, 120)
    print("\n  Deterministic Cayley Tie-Break Audit on Phase Target (0, 120) deg (three equal 120-deg eigenphase gaps):")
    U_0120 = np.diag([1.0, 1.0, np.exp(1j * np.deg2rad(120))]) @ F3
    eta15 = gi_tfln / ge15
    hs_eq = np.array([-np.sqrt(3.0), 0.0, np.sqrt(3.0)])
    s_rwa_eq = (1j * hs_eq - (1.0 - eta15)) / (1j * hs_eq + (1.0 + eta15))
    s_id_eq = (1j * hs_eq - 1.0) / (1j * hs_eq + 1.0)
    F_rwa_eq = float(abs(np.sum(np.conj(s_id_eq) * s_rwa_eq)) ** 2 / (3.0 * np.sum(np.abs(s_rwa_eq) ** 2)))
    print(f"    Exact RWA lossy fidelity ceiling for 3-equal-gap SU(3) at eta={eta15:.5f}: F_RWA = {F_rwa_eq:.6f}")
    for chi_deg in [50.0, 170.0, 290.0]:
        chi_rad = np.deg2rad(chi_deg)
        j_sc = _cayley_harmonic_score(U_0120, chi_rad)
        ddc_c, dJ_c, mh_c, _ = synthesize_despm(U_0120, H0_3, Psi_3, ge15, gi_tfln, om15, chi=chi_rad)
        Ss_c, Sf_c, _ = floquet_scattering(H0_3, ddc_c, dJ_c, mh_c, 3 * ge15, gi_tfln, om15, N_side=8)
        Fc, Pc, Lc, _ = eval_gate(Ss_c, Sf_c, U_0120)
        pkc = peak_eo_shift(ddc_c, mh_c) / (2.0 * np.pi)
        print(f"    candidate chi={chi_deg:5.1f} deg | J_harm={j_sc:.4f} | F={Fc:.6f}, P_in={Pc:.4f}, L={Lc:.5f}, pk={pkc:.2f} GHz")
    # Verify deterministic selection AND global-phase invariance of H(chi*)
    chi_sel = optimal_cayley_phase(U_0120)
    H_ref, _ = inverse_cayley(U_0120, ge15, chi=chi_sel)
    assert abs(np.rad2deg(chi_sel) - 290.0) < 1e-9
    for gph in [0.0, 0.37, 1.91, 3.85, 5.42]:
        U_rot = np.exp(1j * gph) * U_0120
        H_rot, _ = inverse_cayley(U_rot, ge15)
        assert float(np.max(np.abs(H_rot - H_ref))) < 1e-11
    print(f"    Selected by min J_harm: chi* = {np.rad2deg(chi_sel):.1f} deg (global-phase invariant across 5 random shifts, max|dH| < 1e-11)")

    # Independent mode-mixing & phase sweeps
    print("\n  Independent Mode-Mixing Sweep U(theta) = R_y(theta) (+) 1:")
    for th_deg in [0, 30, 60, 90, 120, 150, 180]:
        th = np.deg2rad(th_deg)
        U_th = np.array([[np.cos(th / 2), -np.sin(th / 2), 0],
                         [np.sin(th / 2), np.cos(th / 2), 0],
                         [0, 0, 1]], dtype=complex)
        d_dc, dJ, mh, _ = synthesize_despm(U_th, H0_3, Psi_3, ge15, gi_tfln, om15)
        Ss, Sf, _ = floquet_scattering(H0_3, d_dc, dJ, mh, 3 * ge15, gi_tfln, om15, N_side=6)
        F, P_in, L_out, _ = eval_gate(Ss, Sf, U_th)
        p10 = abs(Ss[1, 0]) ** 2 / np.sum(np.abs(Ss[:, 0]) ** 2)
        iso2 = abs(Ss[2, 0]) ** 2 + abs(Ss[2, 1]) ** 2 + abs(Ss[0, 2]) ** 2 + abs(Ss[1, 2]) ** 2
        assert abs(p10 - np.sin(th / 2) ** 2) < 0.005 and iso2 < 1e-4 and F > 0.999
        print(f"    theta={th_deg:3d} deg: target={np.sin(th/2)**2:.4f}, got={p10:.4f}, "
              f"bin2 xtalk={iso2:.2e}, F={F:.6f}, P_in={P_in:.4f}, L={L_out:.5f}")

    print("\n  Independent Relative Phase Sweep diag(1, e^{i phi1}, e^{i phi2}) @ F3:")
    for (p1_deg, p2_deg) in [(0, 0), (90, 0), (0, 120), (135, 240), (180, 90)]:
        p1, p2 = np.deg2rad(p1_deg), np.deg2rad(p2_deg)
        U_ph = np.diag([1.0, np.exp(1j * p1), np.exp(1j * p2)]) @ F3
        d_dc, dJ, mh, _ = synthesize_despm(U_ph, H0_3, Psi_3, ge15, gi_tfln, om15)
        Ss, Sf, _ = floquet_scattering(H0_3, d_dc, dJ, mh, 3 * ge15, gi_tfln, om15, N_side=8)
        F, P_in, L_out, _ = eval_gate(Ss, Sf, U_ph)
        r1 = np.rad2deg(np.angle(Ss[1, 0] / Ss[0, 0]) % (2 * np.pi))
        r2 = np.rad2deg(np.angle(Ss[2, 0] / Ss[0, 0]) % (2 * np.pi))
        assert F > 0.9975 and P_in > 0.83 and L_out < 0.005
        print(f"    target=({p1_deg:3d},{p2_deg:3d}) deg -> got=({r1:6.2f},{r2:6.2f}) deg | "
              f"F={F:.6f}, P_in={P_in:.4f} ({-10*np.log10(P_in):.3f} dB), L={L_out:.5f}")

    # Wavelength-selective bypass test while F3 is active
    d_dc_F3, dJ_F3, mh_F3, _ = synthesize_despm(F3, H0_3, Psi_3, ge15, gi_tfln, om15)
    _, S_bp, n_bp = floquet_scattering(
        H0_3, d_dc_F3, dJ_F3, mh_F3, 3 * ge15, gi_tfln, om15, N_side=8, probe_bins=[-3, -2, -1, 3, 4, 5]
    )
    imap_bp = {int(n): k for k, n in enumerate(n_bp)}
    print("\n  Wavelength-Selective Bypass Test (while d=3 Tritter is active):")
    for j, m in enumerate([-3, -2, -1, 3, 4, 5]):
        T_same = float(abs(S_bp[imap_bp[m], j]) ** 2)
        xtalk = float(sum(abs(S_bp[imap_bp[s], j]) ** 2 for s in [0, 1, 2]))
        assert T_same > 0.994 and xtalk < 0.005
        print(f"    bin m={m:+d}: bypass T={T_same:.5f} ({-10*np.log10(T_same):.4f} dB), xtalk={xtalk:.2e}")

    # Flex-grid Golomb-ruler subspace {0, 1, 3} (0, 15, 45 GHz) skipping interior bin m=2 (30 GHz)
    om_fl = np.array([0.0, 1.0, 3.0]) * Dw15
    H0_fl, nus_fl, Js_fl, Psi_fl = build_star_molecule(om_fl)
    H_goal_fl, _ = inverse_cayley(F3, ge15)
    M_dc_fl = np.column_stack([Psi_fl[r, :] ** 2 for r in range(3)] +
                              [2 * Psi_fl[0, :] * Psi_fl[1, :], 2 * Psi_fl[0, :] * Psi_fl[2, :]])
    x_dc_fl, _, _, _ = np.linalg.lstsq(M_dc_fl, np.real(np.diag(H_goal_fl)), rcond=None)
    d_dc_fl, dJ_fl = x_dc_fl[:3], x_dc_fl[3:]
    mh_fl = np.zeros((3, 3), dtype=complex)
    for (a, b, h) in [(0, 1, 1), (1, 2, 2), (0, 2, 3)]:
        v_ab = Psi_fl[:, b] * Psi_fl[:, a]
        mh_fl[:, h - 1] = (H_goal_fl[b, a] / np.dot(v_ab, v_ab)) * v_ab
    n_fl = np.arange(-6, 10)
    M_fl = len(n_fl)
    im_fl = {int(n): k for k, n in enumerate(n_fl)}
    H_st_fl = H0_fl.copy() + np.diag(d_dc_fl)
    H_st_fl[0, 1] += dJ_fl[0]; H_st_fl[1, 0] += dJ_fl[0]
    H_st_fl[0, 2] += dJ_fl[1]; H_st_fl[2, 0] += dJ_fl[1]
    Gam_fl = np.diag([3 * ge15, 0.0, 0.0]) + gi_tfln * np.eye(3)
    A_fl = np.zeros((3 * M_fl, 3 * M_fl), dtype=complex)
    for k, n in enumerate(n_fl):
        A_fl[3 * k:3 * (k + 1), 3 * k:3 * (k + 1)] = Gam_fl + 1j * (H_st_fl - n * Dw15 * np.eye(3))
        for h in range(1, 4):
            Ch = np.diag(mh_fl[:, h - 1])
            if (n - h) in im_fl:
                A_fl[3 * k:3 * (k + 1), 3 * im_fl[n - h]:3 * (im_fl[n - h] + 1)] += 1j * Ch
            if (n + h) in im_fl:
                A_fl[3 * k:3 * (k + 1), 3 * im_fl[n + h]:3 * (im_fl[n + h] + 1)] += 1j * Ch.conj()
    probe_fl = [0, 1, 3, 2]
    rhs_fl = np.zeros((3 * M_fl, 4), dtype=complex)
    for j, m in enumerate(probe_fl):
        rhs_fl[3 * im_fl[m], j] = np.sqrt(6.0 * ge15)
    sol_fl = np.linalg.solve(A_fl, rhs_fl)
    Sf_fl = np.zeros((M_fl, 4), dtype=complex)
    for j, m in enumerate(probe_fl):
        Sf_fl[im_fl[m], j] = 1.0
    for k in range(M_fl):
        Sf_fl[k, :] -= np.sqrt(6.0 * ge15) * sol_fl[3 * k, :]
    Ss_fl = Sf_fl[[im_fl[0], im_fl[1], im_fl[3]], :3]
    F_fl, P_fl, L_fl, _ = eval_gate(Ss_fl, Sf_fl[:, :3], F3)
    T_bin2 = float(abs(Sf_fl[im_fl[2], 3]) ** 2)
    xt_bin2 = float(sum(abs(Sf_fl[im_fl[m], 3]) ** 2 for m in [0, 1, 3]))
    print(f"\n  Flex-grid {{0,1,3}} Open-loop Analytic F3: F={F_fl:.6f}, P_in={P_fl:.4f} ({-10*np.log10(P_fl):.3f} dB), "
          f"L={L_fl:.5f} | skipped interior bin m=2 bypass T={T_bin2:.5f} ({-10*np.log10(T_bin2):.4f} dB), xtalk={xt_bin2:.2e}")
    assert F_fl > 0.997 and P_fl > 0.84 and T_bin2 > 0.997 and xt_bin2 < 1e-3

    # -------------------------------------------------------------------------
    # CHECK 4: FINITE PHOTON-WAVEPACKET BANDWIDTH & EXACT CAUCHY RESIDUE LAW
    # -------------------------------------------------------------------------
    print("\n[4] Finite Photon-Wavepacket Bandwidth & Exact Cauchy-Residue Theorem (d=3 Tritter F3, modeled TFLN Q_i=2e6)")
    gi_GHz = nu0_GHz / (2.0 * 2.0e6)
    h_F3 = np.array([-1.0, 0.0, 1.0])
    s0_F3 = (1j * h_F3 - 1.0) / (1j * h_F3 + 1.0)

    ge_chk, gb_chk = 0.75, 0.057
    u_q, wu_q = np.polynomial.legendre.leggauss(240)
    dw_q = gb_chk * np.tan(0.5 * np.pi * u_q)
    wt_q = 0.5 * wu_q
    S_q = (1j * (h_F3[:, None] * ge_chk - dw_q[None, :]) - (ge_chk - gi_GHz)) / (
        1j * (h_F3[:, None] * ge_chk - dw_q[None, :]) + (ge_chk + gi_GHz)
    )
    S_bar_num = np.sum(wt_q[None, :] * S_q, axis=1)
    S_bar_ana = (1j * h_F3 * ge_chk - (ge_chk - gi_GHz - gb_chk)) / (1j * h_F3 * ge_chk + (ge_chk + gi_GHz + gb_chk))
    res_err_wp = float(np.max(np.abs(S_bar_num - S_bar_ana)))
    tr_S2_num = float(np.sum(wt_q[None, :] * np.abs(S_q) ** 2))
    tr_S2_ana = float(np.sum(1.0 - 4.0 * ge_chk * gi_GHz * (ge_chk + gi_GHz + gb_chk) / (
        (ge_chk + gi_GHz) * ((h_F3 * ge_chk) ** 2 + (ge_chk + gi_GHz + gb_chk) ** 2)
    )))
    assert res_err_wp < 1e-13 and abs(tr_S2_num - tr_S2_ana) < 1e-13
    print(f"  Exact Cauchy-residue Lorentzian overlap check: max|num - ana| = {res_err_wp:.2e}, |tr_num - tr_ana| = {abs(tr_S2_num - tr_S2_ana):.2e}")

    wp_sources = [
        (0.114, "High-Q SiN Q_L=1.7e6"),
        (0.300, "Mod-Q comb Q_L=6.5e5"),
        (0.645, "Congia Si Q_L=3.0e5"),
        (1.290, "Broad Si Q_L=1.5e5"),
    ]
    for shape in ["lorentzian", "gaussian"]:
        print(f"  --- {shape.upper()} wavepacket ---")
        for fwhm, lbl in wp_sources:
            for ge_val in [0.75, 1.50, 3.00]:
                if shape == "lorentzian":
                    gb = 0.5 * fwhm
                    dw = gb * np.tan(0.5 * np.pi * u_q)
                    wt = wt_q
                else:
                    sig = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
                    xg, wg = np.polynomial.hermite.hermgauss(61)
                    dw = np.sqrt(2.0) * sig * xg
                    wt = wg / np.sqrt(np.pi)
                S = (1j * (h_F3[:, None] * ge_val - dw[None, :]) - (ge_val - gi_GHz)) / (
                    1j * (h_F3[:, None] * ge_val - dw[None, :]) + (ge_val + gi_GHz)
                )
                tr_S2 = float(np.sum(wt[None, :] * np.abs(S) ** 2))
                ov0 = np.sum(wt * np.sum(np.conj(s0_F3)[:, None] * S, axis=0))
                F0 = float(abs(ov0) ** 2 / (3.0 * tr_S2))
                tau_m = float(np.mean(2.0 * ge_val / ((h_F3 * ge_val) ** 2 + (ge_val + gi_GHz) ** 2)))
                res_t = minimize_scalar(
                    lambda tau: -(abs(np.sum(wt * np.exp(-1j * tau * dw) * np.sum(np.conj(s0_F3)[:, None] * S, axis=0))) ** 2 / (3.0 * tr_S2)),
                    bracket=(0.0, tau_m, 2.0 * tau_m),
                )
                Fa = float(-res_t.fun)
                Fp = float(np.sum(wt * np.abs(np.sum(np.conj(s0_F3)[:, None] * S, axis=0)) ** 2) / (3.0 * tr_S2))
                print(f"    {lbl:22s} (FWHM={fwhm:5.3f}G), ge={ge_val:4.2f}G: F_coh(0)={F0:.5f} | F_coh(tau*)={Fa:.5f} | F_proc={Fp:.5f} | P={tr_S2/3:.4f}")
                if shape == "gaussian" and fwhm == 0.114 and ge_val == 1.50:
                    var_s2 = float(np.var(1.0 / (1.0 + h_F3 ** 2)))
                    inf_ana = 4.0 * var_s2 * ((gi_GHz / ge_val) ** 2 + (sig / ge_val) ** 2)
                    assert abs((1.0 - Fa) - inf_ana) < 2e-5

    # -------------------------------------------------------------------------
    # CHECK 5: MATERIAL PLATFORM VIABILITY & UNIVERSAL M_mat^{-2/3} SCALING
    # -------------------------------------------------------------------------
    print("\n[5] Material Platform Viability & Universal M_mat = Q_i*(Delta_nu/nu_0) Pareto Optimum (d=3 Tritter, modeled Q_i, ideal control)")
    platforms = [
        ("TFLN SOTA (Q_i=5e6)",      5.0e6),
        ("TFLN EO Ring (Q_i=2e6)",   2.0e6),
        ("Het. Si-TFLN (Q_i=5e5)",   5.0e5),
        ("Passive Si Rib (Q_i=3e5)", 3.0e5),
        ("Doped Si MRM (Q_i=5e4)",   5.0e4),
    ]
    m_mat_check = {}
    for Dw_GHz in [15.0, 25.0, 50.0]:
        Dw_r = 2.0 * np.pi * Dw_GHz
        om_r = (np.arange(3) - 1.0) * Dw_r
        H0_r, _, _, Psi_r = build_star_molecule(om_r)
        print(f"  --- Delta_nu = {Dw_GHz:.0f} GHz ---")
        for name, Qi in platforms:
            gi_g = nu0_GHz / (2.0 * Qi)
            gi_r = 2.0 * np.pi * gi_g
            M_mat = Dw_GHz / (2.0 * gi_g)
            ge_grid = np.geomspace(max(0.15, 1.5 * gi_g), 0.25 * Dw_GHz, 18)
            best = None
            for ge_g in ge_grid:
                ge_r = 2.0 * np.pi * ge_g
                ddc, dJ, mh, _ = synthesize_despm(F3, H0_r, Psi_r, ge_r, gi_r, om_r, n_iter=12, beta=0.7)
                Ss, Sf, _ = floquet_scattering(H0_r, ddc, dJ, mh, 3 * ge_r, gi_r, om_r, N_side=6)
                F, P_in, L_out, P_abs = eval_gate(Ss, Sf, F3)
                pk = peak_eo_shift(ddc, mh) / (2.0 * np.pi)
                if best is None or P_in > best[1]:
                    best = (ge_g, P_in, F, L_out, P_abs, pk)
            ge_o, P_o, F_o, L_o, A_o, pk_o = best
            il_o = -10.0 * np.log10(P_o)
            m_mat_check[(name, Dw_GHz)] = (M_mat, P_o, F_o)
            print(f"    {name:24s} (M_mat={M_mat:6.1f}): ge*={ge_o:5.2f}G | F={F_o:.5f} | "
                  f"P_in={P_o:.4f} ({il_o:5.3f} dB) | L={L_o:.4f} | Abs={A_o:.4f} | pk={pk_o:5.2f}G")

    p_a = m_mat_check[("Het. Si-TFLN (Q_i=5e5)", 15.0)][1]
    p_b = m_mat_check[("Passive Si Rib (Q_i=3e5)", 25.0)][1]
    assert abs(p_a - p_b) < 1e-4, f"M_mat universality check failed: {p_a} vs {p_b}"
    print(f"  Universality check: P_in(Het Si-TFLN, 15G)={p_a:.5f} vs P_in(Passive Si, 25G)={p_b:.5f} (diff={abs(p_a-p_b):.2e})")

    # -------------------------------------------------------------------------
    # CHECK 6: SCALING WITH CONTROLLED BIN COUNT d = 2..6 (LOSS, LEAKAGE, PHASE STABILITY)
    # -------------------------------------------------------------------------
    print("\n[6] Scaling with Controlled Bin Count d = 2..6 (modeled TFLN Q_i=2e6, all d-1 per-gate DC couplers, Delta_nu=25 GHz, ge=1.0 GHz)")
    dnu_dT_TFLN = nu0_GHz * 3.75e-5 / 2.26  # 3.211 GHz/K
    dnu_dT_Si = nu0_GHz * 1.80e-4 / 3.85    # 9.047 GHz/K
    Dw25 = 2.0 * np.pi * 25.0
    ge25 = 2.0 * np.pi * 1.0
    rng_sc = np.random.default_rng(777)

    for d_val in [2, 3, 4, 5, 6]:
        om_d = (np.arange(d_val) - (d_val - 1) / 2.0) * Dw25
        H0_d, _, _, Psi_d = build_star_molecule(om_d)
        idx = np.arange(d_val)
        U_dft = np.exp(2j * np.pi * np.outer(idx, idx) / d_val) / np.sqrt(d_val)
        ddc_d, dJ_d, mh_d, _ = synthesize_despm(U_dft, H0_d, Psi_d, ge25, gi_tfln, om_d, n_iter=18, beta=0.6, use_all_couplers=True)
        Ss_d, Sf_d, _ = floquet_scattering(H0_d, ddc_d, dJ_d, mh_d, d_val * ge25, gi_tfln, om_d, N_side=6)
        F_d, P_d, L_d, _ = eval_gate(Ss_d, Sf_d, U_dft)
        pk_d = peak_eo_shift(ddc_d, mh_d) / (2.0 * np.pi)

        Fs_h, Ps_h, Ls_h, pks_h, dJs_h = [], [], [], [], []
        C_cm_l, C_diff_l, C_rf_l, C_clk_l = [], [], [], []
        fl_th, ana_th, fl_rf, ana_rf = [], [], [], []
        sig_nu_t = 2.0 * np.pi * 0.005  # 5 MHz deterministic perturbation
        sig_ph_t = 0.005                # 5 mrad deterministic RF phase perturbation

        for u_i in range(15):
            Uh = unitary_group.rvs(d_val, random_state=rng_sc)
            ddc_h, dJ_h, mh_h, _ = synthesize_despm(Uh, H0_d, Psi_d, ge25, gi_tfln, om_d, n_iter=15, beta=0.55, use_all_couplers=True)
            Ss_h, Sf_h, _ = floquet_scattering(H0_d, ddc_h, dJ_h, mh_h, d_val * ge25, gi_tfln, om_d, N_side=5)
            Fh, Ph, Lh, _ = eval_gate(Ss_h, Sf_h, Uh)
            Fs_h.append(Fh); Ps_h.append(Ph); Ls_h.append(Lh)
            pks_h.append(peak_eo_shift(ddc_h, mh_h) / (2.0 * np.pi))
            dJs_h.append(float(np.max(np.abs(dJ_h)) / (2.0 * np.pi)))

            H_t, chi = inverse_cayley(Uh, ge25)
            S0 = np.exp(1j * chi) * Uh
            Ac = np.eye(d_val) - S0

            def inf_dH(dH):
                dPhi = -(1.0 / (2.0 * ge25)) * (Ac.conj().T @ dH @ Ac)
                t1 = float(np.real(np.trace(dPhi)) / d_val)
                t2 = float(np.real(np.trace(dPhi @ dPhi)) / d_val)
                return max(0.0, t2 - t1 ** 2)

            C_cm_l.append(inf_dH(ge25 * np.eye(d_val)))
            c_diff = sum(inf_dH(ge25 * np.diag(Psi_d[r, :] ** 2)) for r in range(d_val))
            C_diff_l.append(c_diff)
            c_rf, c_clk = 0.0, 0.0
            for h in range(1, d_val):
                dHh = np.zeros((d_val, d_val), dtype=complex)
                for a in range(d_val - h):
                    dHh[a + h, a] = 1j * H_t[a + h, a]
                    dHh[a, a + h] = -1j * H_t[a, a + h]
                ih = inf_dH(dHh)
                c_rf += ih
                c_clk += (h ** 2) * ih
            C_rf_l.append(c_rf)
            C_clk_l.append(c_clk)

            if u_i < 5:
                ddc0, dJ0, mh0, _ = synthesize_despm(Uh, H0_d, Psi_d, ge25, 0.0, om_d, n_iter=16, beta=0.6, use_all_couplers=True)
                S_nom, _, _ = floquet_scattering(H0_d, ddc0, dJ0, mh0, d_val * ge25, 0.0, om_d, N_side=6)
                tr_nom = float(np.real(np.trace(S_nom.conj().T @ S_nom)))
                sum_th = 0.0
                for r in range(d_val):
                    for sgn in (+1.0, -1.0):
                        dn = np.zeros(d_val); dn[r] = sgn * sig_nu_t
                        Sp, _, _ = floquet_scattering(H0_d, ddc0 + dn, dJ0, mh0, d_val * ge25, 0.0, om_d, N_side=6)
                        Fp_m = float(abs(np.trace(S_nom.conj().T @ Sp)) ** 2 / (tr_nom * np.real(np.trace(Sp.conj().T @ Sp))))
                        sum_th += 0.5 * (1.0 - Fp_m)
                sum_rf = 0.0
                for h_idx in range(d_val - 1):
                    for sgn in (+1.0, -1.0):
                        ph = np.zeros(d_val - 1); ph[h_idx] = sgn * sig_ph_t
                        Sr, _, _ = floquet_scattering(H0_d, ddc0, dJ0, mh0 * np.exp(1j * ph[None, :]), d_val * ge25, 0.0, om_d, N_side=6)
                        Fr_m = float(abs(np.trace(S_nom.conj().T @ Sr)) ** 2 / (tr_nom * np.real(np.trace(Sr.conj().T @ Sr))))
                        sum_rf += 0.5 * (1.0 - Fr_m)
                fl_th.append(sum_th); ana_th.append(c_diff * (sig_nu_t / ge25) ** 2)
                fl_rf.append(sum_rf); ana_rf.append(c_rf * sig_ph_t ** 2)

        C_cm, C_diff, C_rf, C_clk = map(float, [np.mean(C_cm_l), np.mean(C_diff_l), np.mean(C_rf_l), np.mean(C_clk_l)])
        sig_phi_deg = float(np.rad2deg(np.sqrt(1e-3 / C_rf)))
        sig_t_fs = float(1e6 * np.sqrt(1e-3 / C_clk) / (2.0 * np.pi * 25.0))
        if d_val == 2:
            th_str = "1st-order immune (C_diff=0)"
            fl_th_str = f"Floq_2nd={np.mean(fl_th):.2e}"
        else:
            sig_nu_g = 1.0 * np.sqrt(1e-3 / C_diff)
            sig_T_tfln = 1e3 * sig_nu_g / dnu_dT_TFLN
            sig_T_si = 1e3 * sig_nu_g / dnu_dT_Si
            ratio_th = float(np.mean(fl_th) / np.mean(ana_th))
            th_str = f"sig_T(TFLN)={sig_T_tfln:4.1f}mK, Si={sig_T_si:3.1f}mK"
            fl_th_str = f"Floq/Ana(th)={ratio_th:.3f}"
        ratio_rf = float(np.mean(fl_rf) / np.mean(ana_rf))
        print(f"  d={d_val}: DFT F={F_d:.5f} P={P_d:.4f} ({-10*np.log10(P_d):.3f}dB) L={L_d:.4f} pk={pk_d:5.2f}G | "
              f"Haar med F={np.median(Fs_h):.5f} P={np.median(Ps_h):.4f} L={np.median(Ls_h):.4f} pk={np.median(pks_h):5.2f}G max|dJ|={np.max(dJs_h):.2f}G | "
              f"C_cm={C_cm:.3f} C_diff={C_diff:.3f} C_rf={C_rf:.2f} C_clk={C_clk:5.2f} | "
              f"{th_str} | RF={sig_phi_deg:.2f}deg, clk={sig_t_fs:3.0f}fs | {fl_th_str}, Floq/Ana(RF)={ratio_rf:.3f}")
        if d_val == 2:
            assert C_cm < 1e-12 and C_diff < 1e-12
        else:
            assert 0.85 < ratio_th < 1.15, f"ratio_th={ratio_th}"
        assert 0.85 < ratio_rf < 1.15, f"ratio_rf={ratio_rf}"
        assert np.median(Fs_h) > 0.9985 and np.median(Ps_h) > 0.85

    # Geometric planar hub perimeter / FSR limit check
    c_light = 2.99792458e8
    n_g_tfln = 2.26
    L_port = 40e-6  # 40 um per coupling port around hub perimeter
    d_max_15 = np.sqrt(c_light / (n_g_tfln * L_port * 15e9))
    d_max_25 = np.sqrt(c_light / (n_g_tfln * L_port * 25e9))
    print(f"\n[7] Planar Hub Perimeter / FSR Scaling Bound (TFLN n_g=2.26, L_port=40 um):")
    print(f"  d_max^star(15 GHz) ~ {d_max_15:.1f}, d_max^star(25 GHz) ~ {d_max_25:.1f}")
    assert d_max_15 > 10.0 and d_max_25 > 8.0

    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s.")


if __name__ == "__main__":
    main()
