#!/usr/bin/env python3
"""
Self-contained verification script for PC-2432:
"Full multiplier eigenmeasure for a passive scalar in 2D turbulence"

Uses Python 3 stdlib + numpy + scipy ONLY (no network, no external files).
Verifies:
  Part A (Exact Mathematical Theorems):
    - Lemma 1: Exact nested-disk compactness bound 0 <= M_n^disk <= 2 vs unbounded ring M_n^ring
    - Theorem 2: Exact Gibbs variational identity & two-sided p-tilted KL truncation sandwich
      on an infinite-memory anti-correlated ARMA(1,1) multiplier process, plus validation of
      the Positive Exponential Collatz-Wielandt Galerkin solver against analytical eigenvalues
    - Theorem 3, Corollary 2.5 & Theorem 4: Finite-k negative-h_min turnover catastrophe,
      uniform-mixing no-go bound, and exact scale-invariant blob counterexample for random A_0
  Part B (Self-Contained 2D NS Inverse-Cascade + Passive-Scalar Pseudospectral DNS):
    - Matches Calascibetta et al. (2025, arXiv:2504.11616) App. A equations (8th-order
      hyperviscosity, linear friction, bi-Laplacian scalar diffusivity, Gaussian forcings)
      on [0, 2*pi]^2 via 2/3-dealiased ETD-AB3 (512^2 spin-up -> 1024^2 production)
    - Compares True Nested Disk A_ell^disk (Eq. 9) vs 16-Point Ring A_ell^ring (App. B):
      structure functions, multiplier universality & right-tail index, ACF/PACF/CMI,
      k=0..4 (and 5) conditional transfer operators (Ulam-Markov + Positive Exponential
      Collatz-Wielandt Galerkin + Gaussian AR(k)), turnover orders p_turn(k),
      supercritical run suppression, exact full-history power iteration Phi_p(m) vs Psi_p(m),
      residual amplitude screening pcorr(X_n, ln A_anc | M_{n-1..n-k}), and 1D/2D eigenmeasure
      collapse across inertial scales.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import time
import numpy as np
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.sparse import csr_matrix


# ============================================================================
# PART A: TRANSFER-OPERATOR SOLVERS & EXACT THEOREM VERIFICATIONS
# ============================================================================

def _smooth_basis(Z, degree=2):
    """Well-conditioned smooth basis on standardized Z of shape (N, k):
    degree=1: linear (exact for Gaussian AR(k));
    degree=2: linear + bounded tanh(Z_j) and pairwise tanh(Z_i/2)*tanh(Z_j/2)."""
    N, k = Z.shape
    feats = [Z]
    if degree >= 2:
        t1 = np.tanh(Z)
        t2 = np.tanh(0.5 * Z)
        quads = [t1]
        for i in range(k):
            for j in range(i, k):
                quads.append(t2[:, i] * t2[:, j])
        feats.append(np.column_stack(quads))
    return np.hstack(feats)


def exponential_galerkin_pf(X_sub, k, p_list, degree=2, reg=1e-5, max_samples=250000, seed=0):
    """Positive Exponential Collatz-Wielandt Galerkin solver for the k-step Markov PF
    operator with strictly positive eigenfunction h(x) = exp(g(x)) > 0:
      E[(exp(p X_0 + g(x') - g(x)) - lambda) * psi_b(x)] = 0.
    X_sub has shape (N, L) ordered large -> small scale (last column is X_0).
    """
    if k == 0:
        X0 = X_sub[:, -1].astype(np.float64)
        out = {}
        for p in p_list:
            lam = float(np.mean(np.exp(p * X0)))
            out[p] = dict(lam=lam, zeta=float(-np.log2(lam)), res_norm=0.0)
        return out

    L = X_sub.shape[1]
    blocks = [X_sub[:, col - k:col + 1][:, ::-1] for col in range(k, L)]
    tuples = np.vstack(blocks).astype(np.float64)
    if tuples.shape[0] > max_samples:
        rng = np.random.default_rng(seed)
        idx = rng.choice(tuples.shape[0], size=max_samples, replace=False)
        tuples = tuples[idx]

    X0 = tuples[:, 0]
    X_prev = tuples[:, 1:]
    X_next = tuples[:, :-1]

    x_mean = float(np.mean(tuples))
    x_std = float(np.std(tuples)) + 1e-12
    Z_prev = (X_prev - x_mean) / x_std
    Z_next = (X_next - x_mean) / x_std

    Phi_prev = _smooth_basis(Z_prev, degree=degree)
    Phi_next = _smooth_basis(Z_next, degree=degree)
    f_mean = np.mean(Phi_prev, axis=0)
    f_std = np.std(Phi_prev, axis=0) + 1e-12
    Psi_prev = (Phi_prev - f_mean) / f_std
    Psi_next = (Phi_next - f_mean) / f_std
    dPsi = Psi_next - Psi_prev
    N, D = Psi_prev.shape

    w = np.zeros(D, dtype=np.float64)
    out = {}
    for p in sorted(p_list):
        for _ in range(35):
            eta = p * X0 + dPsi @ w
            em = float(np.max(eta))
            rs = np.exp(np.clip(eta - em, -700.0, 0.0))
            s_r = float(np.sum(rs))
            q = rs / s_r
            mean_prev = Psi_prev.T @ q
            G = mean_prev + reg * w
            gnorm = float(np.linalg.norm(G))
            if gnorm < 1e-8:
                break
            mean_dpsi = dPsi.T @ q
            J = ((Psi_prev - mean_prev).T * q) @ (dPsi - mean_dpsi) + reg * np.eye(D)
            try:
                dw = np.linalg.solve(J, -G)
            except np.linalg.LinAlgError:
                dw = np.linalg.lstsq(J, -G, rcond=1e-8)[0]
            step = min(1.0, 2.0 / max(float(np.linalg.norm(dw)), 1e-12))
            best_w, best_g = w, gnorm
            for _ in range(10):
                wt = w + step * dw
                et = p * X0 + dPsi @ wt
                emt = float(np.max(et))
                rst = np.exp(np.clip(et - emt, -700.0, 0.0))
                qt = rst / float(np.sum(rst))
                gt = float(np.linalg.norm(Psi_prev.T @ qt + reg * wt))
                if gt < best_g:
                    best_w, best_g = wt, gt
                    break
                step *= 0.5
            w = best_w
            if abs(gnorm - best_g) < 1e-10 and best_g < 1e-5:
                break

        eta = p * X0 + dPsi @ w
        em = float(np.max(eta))
        rs = np.exp(np.clip(eta - em, -700.0, 0.0))
        s_r = float(np.sum(rs))
        q = rs / s_r
        log_lam = em + np.log(s_r / N)
        out[p] = dict(
            lam=float(np.exp(log_lam)),
            zeta=float(-log_lam / np.log(2.0)),
            res_norm=float(np.linalg.norm(Psi_prev.T @ q)),
        )
    return out


def ulam_markov_pf(M_sub, k, p_list, n_bins=None):
    """Exact quantile-binned Ulam-Markov PF matrix eigenvalue for k = 0, 1, 2."""
    if k == 0:
        M0 = M_sub[:, -1].astype(np.float64)
        return {p: dict(lam=float(np.mean(M0 ** p)), zeta=float(-np.log2(np.mean(M0 ** p))))
                for p in p_list}
    B = n_bins if n_bins is not None else {1: 40, 2: 18}.get(k, 8)
    L = M_sub.shape[1]
    tuples = np.vstack([M_sub[:, col - k:col + 1][:, ::-1] for col in range(k, L)]).astype(np.float64)
    edges = np.unique(np.quantile(tuples.ravel(), np.linspace(0.0, 1.0, B + 1)))
    edges[0] -= 1e-12
    edges[-1] += 1e-12
    B = len(edges) - 1
    bins = np.clip(np.digitize(tuples, edges) - 1, 0, B - 1)
    strides = (B ** np.arange(k - 1, -1, -1)).astype(np.int64)
    prev_id = bins[:, 1:] @ strides
    next_id = bins[:, :-1] @ strides
    n_states = B ** k
    counts = np.bincount(prev_id, minlength=n_states).astype(np.float64)
    valid = counts > 0
    inv_c = np.zeros(n_states)
    inv_c[valid] = 1.0 / counts[valid]
    M0 = tuples[:, 0]
    out = {}
    for p in p_list:
        mat = csr_matrix(((M0 ** p) * inv_c[prev_id], (next_id, prev_id)), shape=(n_states, n_states))
        v = np.where(valid, counts / np.sum(counts), 0.0)
        lam = 1.0
        for it in range(300):
            vn = mat @ v
            s = float(np.sum(vn))
            vn /= s
            if it > 10 and abs(s - lam) / max(abs(lam), 1e-15) < 1e-11 and np.max(np.abs(vn - v)) < 1e-9:
                lam = s
                break
            lam, v = s, vn
        out[p] = dict(lam=float(lam), zeta=float(-np.log2(lam)))
    return out


def verify_part_a():
    print("=" * 74)
    print("PART A: EXACT MATHEMATICAL THEOREMS (LEMMAS 1, THEOREMS 1-4, COR. 2.5)")
    print("=" * 74)

    # 1. Lemma 1: Exact nested-disk bound 0 <= M_n^disk <= 2 vs unbounded ring
    N_test = 128
    c = np.fft.fftfreq(N_test) * N_test
    X, Y = np.meshgrid(c, c)
    R2 = X * X + Y * Y
    # Localized bump inside 0 < r <= 8, zero in annulus 8 < r <= 16 (and theta(0)=0)
    theta_spike = ((R2 > 0) & (R2 <= 8 * 8)).astype(np.float64)
    amps_d, counts_d = compute_disk_amplitudes(theta_spike, [16, 8], workers=1)
    m_disk_spike = float(amps_d[1][0, 0] / amps_d[0][0, 0])
    exact_bound = float(np.sqrt(counts_d[0] / counts_d[1]))
    amps_r = compute_ring_amplitudes_fast(theta_spike, [16, 8], K=16)
    # On ring r=16, theta=0 everywhere so A_16^ring(0)=0 while A_8^ring(0) > 0 -> ratio = inf!
    assert abs(m_disk_spike - exact_bound) < 1e-12, "Spike should attain exact discrete disk bound!"
    assert amps_r[0][0, 0] == 0.0 and amps_r[1][0, 0] > 0.4, f"Ring ratio diverges on localized spike! got {amps_r[0][0,0]}, {amps_r[1][0,0]}"
    # Step cliff: theta = 1_{x > 0} -> M_n^disk = 1 along cliff
    theta_cliff = (X > 0).astype(np.float64)
    amps_dc, _ = compute_disk_amplitudes(theta_cliff, [32, 16, 8], workers=1)
    m_cliff = float(amps_dc[2][0, 0] / amps_dc[1][0, 0])
    assert 0.95 < m_cliff < 1.05, f"Cliff multiplier should be ~1, got {m_cliff}"
    print(f"[PASS] Lemma 1 (Disk vs Ring geometry): spike attains exact bound M_disk = {m_disk_spike:.6f} "
          f"(sqrt(|D_16|/|D_8|) = {exact_bound:.6f} -> 2.0 in continuum), while A_16^ring(0) = 0 -> M_ring = inf; "
          f"cliff M_disk = {m_cliff:.4f}.")

    # 2. Theorem 2: Exact Gibbs variational identity & two-sided p-tilted KL truncation sandwich
    # Infinite-memory anti-correlated ARMA(1,1): X_n - phi X_{n-1} = mu(1-phi) + eps_n + theta eps_{n-1}
    mu, phi, theta, sig = -0.25, 0.65, -0.82, 0.24
    S0_exact = (sig ** 2) * ((1.0 + theta) / (1.0 - phi)) ** 2
    c0 = (sig ** 2) * (1.0 + 2.0 * phi * theta + theta ** 2) / (1.0 - phi ** 2)
    c1 = (sig ** 2) * (phi + theta) * (1.0 + phi * theta) / (1.0 - phi ** 2)
    acf = [1.0] + [(phi ** (m - 1)) * c1 / c0 for m in range(1, 10)]
    p_chk = 4.0
    zeta_exact = -(p_chk * mu + 0.5 * (p_chk ** 2) * S0_exact) / np.log(2.0)

    w_grid = np.linspace(0.0, np.pi, 4096)
    z_grid = np.exp(-1j * w_grid)
    H_inf = (1.0 - phi * z_grid) / (1.0 + theta * z_grid)

    print(f"\n[Theorem 2] Infinite-memory ARMA(1,1) exact two-sided p-tilted KL sandwich (p=4, exact zeta_4={zeta_exact:.4f}):")
    for k in range(0, 6):
        if k == 0:
            a_c = np.array([])
            sig_k2 = c0
        else:
            R = np.array([[acf[abs(i - j)] for j in range(k)] for i in range(k)])
            rv = np.array(acf[1:k + 1])
            a_c = np.linalg.solve(R, rv)
            sig_k2 = c0 * (1.0 - float(np.dot(a_c, rv)))
        S0_k = sig_k2 / ((1.0 - float(np.sum(a_c))) ** 2)
        zeta_k = -(p_chk * mu + 0.5 * (p_chk ** 2) * S0_k) / np.log(2.0)
        err = zeta_exact - zeta_k
        lb = (-0.5 * np.log(sig_k2 / (sig ** 2)) + 0.5 * (p_chk ** 2) * (S0_exact - (S0_exact ** 2) / S0_k)) / np.log(2.0)
        denom_k = 1.0 - sum(a_c[j] * (z_grid ** (j + 1)) for j in range(k))
        var_inf_k = float(np.mean((sig_k2 / (np.abs(denom_k) ** 2)) * (np.abs(H_inf) ** 2)))
        ub = (-0.5 * np.log(sig_k2 / (sig ** 2)) + 0.5 * (var_inf_k / (sig ** 2) - 1.0)
              + 0.5 * (p_chk ** 2) * ((S0_k ** 2) / S0_exact - S0_k)) / np.log(2.0)
        assert lb <= err + 1e-10 and err <= ub + 1e-10
        print(f"  k={k}: zeta_4^(k)={zeta_k:.4f} | LB={lb:+.4f} <= (zeta_4 - zeta_4^(k))={err:+.4f} <= UB={ub:+.4f}")

    # Validate Positive Exponential Galerkin solver on simulated ARMA(1,1) trajectories
    rng = np.random.default_rng(7)
    N_tr, L_tr = 150000, 26
    eps = rng.normal(0.0, sig, size=(N_tr, L_tr))
    X_sim = np.zeros((N_tr, L_tr))
    for t in range(1, L_tr):
        X_sim[:, t] = mu * (1.0 - phi) + phi * X_sim[:, t - 1] + eps[:, t] + theta * eps[:, t - 1]
    X_stat = X_sim[:, 19:]
    max_solver_err = 0.0
    for k in [0, 1, 2, 3, 4, 5]:
        eg = exponential_galerkin_pf(X_stat, k=k, p_list=[4.0], degree=1, reg=1e-7, max_samples=150000)
        if k == 0:
            S0_k = c0
        else:
            R = np.array([[acf[abs(i - j)] for j in range(k)] for i in range(k)])
            rv = np.array(acf[1:k + 1])
            a_c = np.linalg.solve(R, rv)
            S0_k = c0 * (1.0 - float(np.dot(a_c, rv))) / ((1.0 - float(np.sum(a_c))) ** 2)
        z_th = -(4.0 * mu + 8.0 * S0_k) / np.log(2.0)
        max_solver_err = max(max_solver_err, abs(eg[4.0]["zeta"] - z_th))
    assert max_solver_err < 0.02, f"ExpGal ARMA validation error too large: {max_solver_err}"
    print(f"[PASS] Theorem 2 & ExpGal solver validated on infinite-memory ARMA(1,1) k=0..5 (max |err| = {max_solver_err:.4f}).")

    # 3. Theorem 3, Corollary 2.5 & Theorem 4: Exact scale-invariant blob counterexample
    ns = np.arange(2, 10)
    for p in [1, 3, 4, 6]:
        S_n = np.array([sum(2.0 ** (-m) * (4.0 ** (-n)) * (2.0 ** ((n - m) * p)) for m in range(n, 60)) for n in ns])
        Phi_n = np.array([sum(2.0 ** (-m) * (4.0 ** (-n)) * (2.0 ** (n * p)) for m in range(n, 60)) for n in ns])
        z_true = -np.polyfit(ns, np.log2(S_n), 1)[0]
        z_phi = -np.polyfit(ns, np.log2(Phi_n), 1)[0]
        assert abs(z_true - 3.0) < 1e-6 and abs(z_phi - (3.0 - p)) < 1e-6
    print("[PASS] Theorems 3, 4 & Corollary 2.5: Exact blob counterexample gives true saturated "
          "zeta_p = 3.0000 for all p > -1 vs dropped-A0 Phi_p exponent = 3 - p (< 0 for p > 3).")


# ============================================================================
# PART B: SELF-CONTAINED 2D NS INVERSE-CASCADE + PASSIVE-SCALAR DNS
# ============================================================================

class PassiveScalar2DDNS:
    def __init__(self, N, k_f_omega, L_theta=1.1, beta=0.085, kappa2=None, seed=42, workers=2, warm_init=True):
        self.N = N
        self.workers = workers
        self.dtype = np.float32
        self.cdtype = np.complex64
        self.rng = np.random.default_rng(seed)

        kx = rfftfreq(N, d=1.0 / N)
        ky = fftfreq(N, d=1.0 / N)
        KX64, KY64 = np.meshgrid(kx, ky)
        K2_64 = KX64 ** 2 + KY64 ** 2
        K_64 = np.sqrt(K2_64)
        nonzero = K2_64 > 0
        inv_K2_64 = np.where(nonzero, 1.0 / np.where(nonzero, K2_64, 1.0), 0.0)

        self.k_max = N / 3.0
        dealias = (K_64 < self.k_max)
        dealias[N // 2, :] = False
        dealias[:, N // 2] = False
        self.dealias = dealias

        self.k_f_omega = k_f_omega
        self.ell_f_omega = np.sqrt(3.0) / k_f_omega
        tau_min_inv = (self.k_max ** 2) ** (1.0 / 3.0)
        self.nu8 = 4.0 * tau_min_inv / ((0.88 * self.k_max) ** 16)
        self.beta = beta
        self.kappa2 = kappa2 if kappa2 is not None else 0.22 / ((0.72 * k_f_omega) ** (10.0 / 3.0))
        self.L_theta = L_theta

        self.D_omega64 = self.nu8 * (K2_64 ** 8) + self.beta
        self.D_theta64 = self.kappa2 * (K2_64 ** 2)

        mult64 = np.full_like(K2_64, 2.0)
        mult64[:, 0] = 1.0
        mult64[:, -1] = 1.0
        self.mult64 = mult64
        self.K64 = K_64
        self.inv_K2_64 = inv_K2_64

        raw_w = np.where(dealias & nonzero, (K2_64 ** 2) * np.exp(-0.5 * K2_64 * (self.ell_f_omega ** 2)), 0.0)
        sigma_w64 = np.sqrt(raw_w / (0.5 * np.sum(mult64 * raw_w * inv_K2_64)))
        raw_t = np.where(dealias & nonzero, np.exp(-0.5 * K2_64 * (self.L_theta ** 2)), 0.0)
        sigma_t64 = np.sqrt(raw_t / (0.5 * np.sum(mult64 * raw_t)))

        self.iKX = (1j * KX64).astype(self.cdtype)
        self.iKY = (1j * KY64).astype(self.cdtype)
        self.iKY_invK2 = (1j * KY64 * inv_K2_64).astype(self.cdtype)
        self.miKX_invK2 = (-1j * KX64 * inv_K2_64).astype(self.cdtype)
        self.sigma_omega = sigma_w64.astype(self.dtype)
        self.sigma_theta = sigma_t64.astype(self.dtype)
        self.dealias_f = dealias.astype(self.dtype)

        self.omega_hat = np.zeros(K2_64.shape, dtype=self.cdtype)
        self.theta_hat = np.zeros(K2_64.shape, dtype=self.cdtype)
        self.t = 0.0
        self._w_mask = sigma_w64 > 1e-10 * np.max(sigma_w64)
        self._t_mask = sigma_t64 > 1e-10 * np.max(sigma_t64)
        self._kx0_pos = np.arange(1, N // 2)
        self._kx0_neg = N - self._kx0_pos
        self._cached_dt = None

        if warm_init:
            K = K_64
            k_fr = max(((3.0 * 6.0 * self.beta) ** 1.5) / np.sqrt(0.85), 1.8)
            k_eff = np.maximum(K, k_fr)
            k_safe = np.maximum(K, 1.0)
            amp_w = np.where(
                dealias & (K >= 1.0) & (K <= 1.2 * k_f_omega),
                np.sqrt((6.0 * (0.85 ** (2.0 / 3.0)) / np.pi) * (k_eff ** (-2.0 / 3.0)))
                * np.exp(-0.5 * (k_fr / np.maximum(K, 0.5)) ** 4),
                0.0,
            )
            amp_t = np.where(
                dealias & (K >= 1.0) & (K <= 0.8 * k_f_omega),
                np.sqrt((0.8 * (0.85 ** (-1.0 / 3.0)) / np.pi) * (k_safe ** (-8.0 / 3.0))),
                0.0,
            )
            self.omega_hat = self._noise_full(amp_w.astype(self.dtype))
            self.theta_hat = self._noise_full(amp_t.astype(self.dtype))

    def _noise_full(self, sigma):
        N = self.N
        re = self.rng.standard_normal(sigma.shape).astype(self.dtype)
        im = self.rng.standard_normal(sigma.shape).astype(self.dtype)
        z = ((re + 1j * im) * np.float32(1.0 / np.sqrt(2.0))).astype(self.cdtype)
        z[0, 0] = 0.0
        z[N // 2, 0] = 0.0
        z[self._kx0_neg, 0] = np.conj(z[self._kx0_pos, 0])
        z[:, -1] = 0.0
        return (sigma * z).astype(self.cdtype)

    def _noise_masked(self, sigma, mask):
        N = self.N
        z = np.zeros(sigma.shape, dtype=self.cdtype)
        nm = int(np.sum(mask))
        re = self.rng.standard_normal(nm).astype(self.dtype)
        im = self.rng.standard_normal(nm).astype(self.dtype)
        z[mask] = ((re + 1j * im) * np.float32(1.0 / np.sqrt(2.0))).astype(self.cdtype) * sigma[mask]
        z[0, 0] = 0.0
        z[N // 2, 0] = 0.0
        z[self._kx0_neg, 0] = np.conj(z[self._kx0_pos, 0])
        z[:, -1] = 0.0
        return z

    def _update_if(self, dt):
        if self._cached_dt == dt:
            return
        self._cached_dt = dt
        self._Ew = np.exp(-self.D_omega64 * dt).astype(self.dtype)
        self._Et = np.exp(-self.D_theta64 * dt).astype(self.dtype)
        self._Ew2 = np.exp(-2.0 * self.D_omega64 * dt).astype(self.dtype)
        self._Et2 = np.exp(-2.0 * self.D_theta64 * dt).astype(self.dtype)
        self._Ew3 = np.exp(-3.0 * self.D_omega64 * dt).astype(self.dtype)
        self._Et3 = np.exp(-3.0 * self.D_theta64 * dt).astype(self.dtype)
        self._sw = (np.sqrt(dt) * np.exp(-0.5 * self.D_omega64 * dt) * self.sigma_omega).astype(self.dtype)
        self._st = (np.sqrt(dt) * np.exp(-0.5 * self.D_theta64 * dt) * self.sigma_theta).astype(self.dtype)

    def _rhs(self):
        N = self.N
        N2 = np.float32(N * N)
        invN2 = np.float32(1.0 / (N * N))
        vx = irfft2(self.iKY_invK2 * self.omega_hat * N2, s=(N, N), workers=self.workers)
        vy = irfft2(self.miKX_invK2 * self.omega_hat * N2, s=(N, N), workers=self.workers)
        omega = irfft2(self.omega_hat * N2, s=(N, N), workers=self.workers)
        theta = irfft2(self.theta_hat * N2, s=(N, N), workers=self.workers)

        fx_w = rfft2(vx * omega, workers=self.workers) * invN2
        fy_w = rfft2(vy * omega, workers=self.workers) * invN2
        nl_w = -(self.iKX * fx_w + self.iKY * fy_w) * self.dealias_f

        fx_t = rfft2(vx * theta, workers=self.workers) * invN2
        fy_t = rfft2(vy * theta, workers=self.workers) * invN2
        nl_t = -(self.iKX * fx_t + self.iKY * fy_t) * self.dealias_f

        vmax = max(float(np.max(np.abs(vx))), float(np.max(np.abs(vy))), 1e-8)
        return nl_w, nl_t, vmax

    def step_etdab3(self, dt, hist=None):
        self._update_if(dt)
        nl_w, nl_t, vmax = self._rhs()
        dt_f = np.float32(dt)
        if hist is None or len(hist) == 0:
            self.omega_hat = (self.omega_hat + dt_f * nl_w) * self._Ew
            self.theta_hat = (self.theta_hat + dt_f * nl_t) * self._Et
            nh = [(nl_w, nl_t)]
        elif len(hist) == 1:
            w1, t1 = hist[0]
            self.omega_hat = (self.omega_hat + np.float32(1.5) * dt_f * nl_w) * self._Ew - np.float32(0.5) * dt_f * w1 * self._Ew2
            self.theta_hat = (self.theta_hat + np.float32(1.5) * dt_f * nl_t) * self._Et - np.float32(0.5) * dt_f * t1 * self._Et2
            nh = [(nl_w, nl_t), hist[0]]
        else:
            w1, t1 = hist[0]
            w2, t2 = hist[1]
            c0, c1, c2 = np.float32(23.0 / 12.0) * dt_f, np.float32(-16.0 / 12.0) * dt_f, np.float32(5.0 / 12.0) * dt_f
            self.omega_hat = (self.omega_hat + c0 * nl_w) * self._Ew + c1 * w1 * self._Ew2 + c2 * w2 * self._Ew3
            self.theta_hat = (self.theta_hat + c0 * nl_t) * self._Et + c1 * t1 * self._Et2 + c2 * t2 * self._Et3
            nh = [(nl_w, nl_t), hist[0]]

        self.omega_hat += self._noise_masked(self._sw, self._w_mask)
        self.theta_hat += self._noise_masked(self._st, self._t_mask)
        self.omega_hat *= self.dealias_f
        self.theta_hat *= self.dealias_f
        self.t += dt
        return nh, vmax

    def spectra(self):
        k_int = np.rint(self.K64).astype(np.int32)
        km = int(self.k_max)
        w2 = np.abs(self.omega_hat.astype(np.complex128)) ** 2
        t2 = np.abs(self.theta_hat.astype(np.complex128)) ** 2
        E_k = np.bincount(k_int.ravel(), weights=(0.5 * self.mult64 * w2 * self.inv_K2_64).ravel(), minlength=km + 2)[1:km + 1]
        T_k = np.bincount(k_int.ravel(), weights=(0.5 * self.mult64 * t2).ravel(), minlength=km + 2)[1:km + 1]
        eps_fr = float(np.sum(self.mult64 * self.beta * w2 * self.inv_K2_64))
        return np.arange(1, km + 1), E_k, T_k, eps_fr

    def theta_phys(self):
        return irfft2(self.theta_hat.astype(np.complex128) * (self.N * self.N), s=(self.N, self.N), workers=self.workers)

    def velocity_phys(self):
        N2 = float(self.N * self.N)
        w64 = self.omega_hat.astype(np.complex128)
        vx = irfft2(self.iKY_invK2.astype(np.complex128) * w64 * N2, s=(self.N, self.N), workers=self.workers)
        vy = irfft2(self.miKX_invK2.astype(np.complex128) * w64 * N2, s=(self.N, self.N), workers=self.workers)
        return vx, vy


def compute_disk_amplitudes(theta, radii_px, workers=2):
    N = theta.shape[0]
    th = np.asarray(theta, dtype=np.float64)
    th_hat = rfft2(th, workers=workers)
    th2_hat = rfft2(th * th, workers=workers)
    c = np.fft.fftfreq(N) * N
    X, Y = np.meshgrid(c, c)
    R2 = X * X + Y * Y
    amps, counts = [], []
    for r in radii_px:
        mask = (R2 <= r * r + 1e-9).astype(np.float64)
        cnt = float(np.sum(mask))
        counts.append(cnt)
        W_hat = rfft2(mask / cnt, workers=workers)
        a2 = irfft2(th2_hat * W_hat, s=(N, N), workers=workers) - 2.0 * th * irfft2(th_hat * W_hat, s=(N, N), workers=workers) + th * th
        np.maximum(a2, 0.0, out=a2)
        amps.append(np.sqrt(a2))
    return amps, counts


def compute_ring_amplitudes_fast(theta, radii_px, K=16):
    th = np.asarray(theta, dtype=np.float64)
    angles = 2.0 * np.pi * np.arange(K) / K
    cos_a, sin_a = np.cos(angles), np.sin(angles)
    amps = []
    for r in radii_px:
        acc = np.zeros_like(th)
        for j in range(K):
            dx, dy = r * cos_a[j], r * sin_a[j]
            x0, y0 = int(np.floor(dx)), int(np.floor(dy))
            fx, fy = dx - x0, dy - y0
            w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
            val = w00 * np.roll(th, (-y0, -x0), axis=(0, 1))
            if w01 > 1e-12:
                val += w01 * np.roll(th, (-y0, -(x0 + 1)), axis=(0, 1))
            if w10 > 1e-12:
                val += w10 * np.roll(th, (-(y0 + 1), -x0), axis=(0, 1))
            if w11 > 1e-12:
                val += w11 * np.roll(th, (-(y0 + 1), -(x0 + 1)), axis=(0, 1))
            diff = val - th
            acc += diff * diff
        amps.append(np.sqrt(acc / K))
    return amps


def verify_part_b():
    print("\n" + "=" * 74)
    print("PART B: 2D NS INVERSE-CASCADE + PASSIVE-SCALAR DNS (512^2 -> 1024^2)")
    print("=" * 74)
    t0 = time.perf_counter()

    # Stage 1: 512^2 spin-up (2000 ETD-AB3 steps ~ 25s)
    N1 = 512
    sim512 = PassiveScalar2DDNS(N=N1, k_f_omega=0.50 * (N1 / 3.0), seed=2026, workers=2, warm_init=True)
    dt1, hist1 = 0.00045, None
    for _ in range(2000):
        hist1, vmax = sim512.step_etdab3(dt1, hist1)
        if vmax * dt1 / (2 * np.pi / N1) > 0.30:
            dt1 *= 0.85
            hist1 = None

    # Stage 2: Upsample to 1024^2 and equilibrate fine scales (750 steps ~ 32s)
    N = 1024
    sim = PassiveScalar2DDNS(N=N, k_f_omega=0.50 * (N / 3.0), seed=2027, workers=2, warm_init=False)
    h1 = N1 // 2
    for attr in ("omega_hat", "theta_hat"):
        src = getattr(sim512, attr)
        dst = np.zeros_like(getattr(sim, attr))
        dst[:h1, :h1] = src[:h1, :h1]
        dst[N - h1 + 1:, :h1] = src[N1 - h1 + 1:, :h1]
        dst *= sim.dealias_f
        setattr(sim, attr, dst)
    sim.t = sim512.t
    del sim512

    dt, hist = 0.00021, None
    for _ in range(750):
        hist, vmax = sim.step_etdab3(dt, hist)
        if vmax * dt / (2 * np.pi / N) > 0.30:
            dt *= 0.85
            hist = None
    print(f"Spin-up complete at t={sim.t:.2f} (wall={time.perf_counter()-t0:.1f}s)")

    # Stage 3: Production (10 snapshots, 90 steps apart ~ 50s -> 655,360 trajectories)
    radii_px = [256, 128, 64, 32, 16, 8, 4]
    ell_vals = np.array(radii_px, dtype=np.float64) * (2.0 * np.pi / N)
    p_eval = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    n_snaps, steps_between, stride = 10, 90, 4
    n_sub = (N // stride) ** 2

    disk_mom = np.zeros((len(p_eval), len(radii_px)))
    ring_mom = np.zeros((len(p_eval), len(radii_px)))
    disk_A = np.empty((n_snaps * n_sub, len(radii_px)), dtype=np.float32)
    ring_A = np.empty((n_snaps * n_sub, len(radii_px)), dtype=np.float32)
    Ek_acc, Tk_acc, eps_fr_acc = None, None, 0.0
    v3_acc = np.zeros(len(radii_px))
    vflat_acc = np.zeros(len(radii_px))

    for s in range(n_snaps):
        for _ in range(steps_between):
            hist, vmax = sim.step_etdab3(dt, hist)
            if vmax * dt / (2 * np.pi / N) > 0.30:
                dt *= 0.85
                hist = None
        ks, Ek, Tk, eps_fr = sim.spectra()
        Ek_acc = Ek if Ek_acc is None else Ek_acc + Ek
        Tk_acc = Tk if Tk_acc is None else Tk_acc + Tk
        eps_fr_acc += eps_fr
        vx, vy = sim.velocity_phys()
        dx_g = 2.0 * np.pi / N
        for idx, r in enumerate(radii_px):
            dvx = np.roll(vx, -r, axis=1) - vx
            dvy = np.roll(vy, -r, axis=0) - vy
            v3_acc[idx] += 0.5 * (float(np.mean(dvx ** 3)) + float(np.mean(dvy ** 3))) / (r * dx_g)
            s2 = 0.5 * (float(np.mean(dvx ** 2)) + float(np.mean(dvy ** 2)))
            s4 = 0.5 * (float(np.mean(dvx ** 4)) + float(np.mean(dvy ** 4)))
            vflat_acc[idx] += s4 / (s2 ** 2)

        theta = sim.theta_phys()
        amps_d, counts_d = compute_disk_amplitudes(theta, radii_px, workers=2)
        amps_r = compute_ring_amplitudes_fast(theta, radii_px, K=16)

        sl = slice(s * n_sub, (s + 1) * n_sub)
        ox = int(sim.rng.integers(0, stride))
        oy = int(sim.rng.integers(0, stride))
        for idx in range(len(radii_px)):
            ad, ar = amps_d[idx], amps_r[idx]
            for ip, p in enumerate(p_eval):
                disk_mom[ip, idx] += float(np.mean(ad ** p))
                ring_mom[ip, idx] += float(np.mean(ar ** p))
            disk_A[sl, idx] = ad[oy::stride, ox::stride].ravel().astype(np.float32)
            ring_A[sl, idx] = ar[oy::stride, ox::stride].ravel().astype(np.float32)

    disk_mom /= n_snaps
    ring_mom /= n_snaps
    Ek_avg, Tk_avg = Ek_acc / n_snaps, Tk_acc / n_snaps
    eps_fr_mean = eps_fr_acc / n_snaps
    v3_acc /= n_snaps
    vflat_acc /= n_snaps

    m_k = (ks >= 5) & (ks <= 105)
    sE = float(np.polyfit(np.log(ks[m_k]), np.log(Ek_avg[m_k] + 1e-30), 1)[0])
    sT = float(np.polyfit(np.log(ks[m_k]), np.log(Tk_avg[m_k] + 1e-30), 1)[0])
    print(f"Production complete ({n_snaps} snaps, {disk_A.shape[0]:,} trajectories, wall={time.perf_counter()-t0:.1f}s)")
    print(f"  E(k) ~ k^{sE:.3f} (K41=-1.667), E_theta(k) ~ k^{sT:.3f}, eps_fr={eps_fr_mean:.3f}")
    print(f"  Inertial V_||^(3)/r (r=64..8px): {np.round(v3_acc[2:6], 3)} (positive inverse flux!)")
    print(f"  Velocity flatness (r=64..8px)  : {np.round(vflat_acc[2:6], 2)} (Gaussian=3.00)")
    assert -2.0 < sE < -1.45, f"Unexpected E(k) slope: {sE}"
    assert np.all(v3_acc[3:6] > 0.2), f"Expected positive inverse energy flux, got {v3_acc[3:6]}"
    assert np.all((vflat_acc[2:6] > 2.6) & (vflat_acc[2:6] < 3.4)), "Velocity should be non-intermittent!"

    # Analyze DISK vs RING at inertial target col=4 (8/16 px, conditioning k=0..4)
    target_col = 4
    results_summary = {}
    for label, A_all, mom in [("DISK", disk_A, disk_mom), ("RING(K=16)", ring_A, ring_mom)]:
        M_all = np.column_stack([A_all[:, j + 1] / np.maximum(A_all[:, j], 1e-30) for j in range(len(radii_px) - 1)]).astype(np.float64)
        X_all = np.log(np.maximum(M_all, 1e-12))

        # Verify Lemma 1 on DNS data
        max_M = float(np.max(M_all[:, target_col]))
        bound_d = float(np.sqrt(counts_d[target_col] / counts_d[target_col + 1]))
        tail = M_all[:, target_col][M_all[:, target_col] >= 1.5]
        alpha_tail = float(len(tail) / np.sum(np.log(tail / 1.5)) + 1.0) if len(tail) >= 30 else np.nan
        if label == "DISK":
            assert max_M <= bound_d + 1e-3, f"Disk bound violated in DNS: {max_M} > {bound_d}"
        else:
            assert max_M > 2.5 and 5.0 < alpha_tail < 14.0, f"Ring tail check failed: max={max_M}, alpha={alpha_tail}"

        # Direct SF exponents (fit over r=128..8px and local at 16->8px)
        log_ell = np.log2(ell_vals[1:target_col + 2])
        zeta_fit = [float(np.polyfit(log_ell, np.log2(mom[ip, 1:target_col + 2]), 1)[0]) for ip in range(len(p_eval))]
        zeta_loc = [float(-np.log2(mom[ip, target_col + 1] / mom[ip, target_col])) for ip in range(len(p_eval))]

        # Per-scale standardized stationary ACF & PACF
        M_sub = M_all[:, :target_col + 1]
        X_sub = X_all[:, :target_col + 1]
        Zm = (M_sub - np.mean(M_sub, axis=0)) / (np.std(M_sub, axis=0) + 1e-30)
        acf_m = [1.0] + [float(np.mean(Zm[:, m:] * Zm[:, :-m])) for m in range(1, target_col + 1)]
        Zx = (X_sub - np.mean(X_sub, axis=0)) / (np.std(X_sub, axis=0) + 1e-30)
        acf_x = [1.0] + [float(np.mean(Zx[:, m:] * Zx[:, :-m])) for m in range(1, target_col + 1)]

        print(f"\n--- {label} (target col=4: 8/16 px) ---")
        print(f"  max(M)={max_M:.3f}, P(M>1)={np.mean(M_all[:, target_col]>1):.4f}, Hill_alpha(M>=1.5)={alpha_tail:.2f}")
        print(f"  Direct SF fit (128->8): {[round(v, 3) for v in zeta_fit]}")
        print(f"  Direct SF loc ( 16->8): {[round(v, 3) for v in zeta_loc]}")
        print(f"  Stationary M ACF(0..4): {[round(v, 4) for v in acf_m]}")

        # Mean-aligned stationary k-step PF exponents for k=0..4 (plus raw k=4 drift comparison & turnover order p_turn)
        z_by_k = {}
        z_raw_by_k = {}
        p_turn_by_k = {}
        p_scan = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0]
        for k in range(0, target_col + 1):
            sub_x = X_sub[:, target_col - k:target_col + 1].copy()
            mu0 = float(np.mean(sub_x[:, -1]))
            for j in range(k):
                sub_x[:, j] += (mu0 - float(np.mean(sub_x[:, j])))
            eg = exponential_galerkin_pf(sub_x, k=k, p_list=p_scan, degree=2, max_samples=220000)
            z_by_k[k] = [eg[p]["zeta"] for p in p_eval]
            z_sc = [eg[p]["zeta"] for p in p_scan]
            imax = int(np.argmax(z_sc))
            p_turn_by_k[k] = p_scan[imax] if imax < len(p_scan) - 1 else float("inf")
            if k <= 2:
                um = ulam_markov_pf(np.exp(sub_x), k=k, p_list=p_eval)
                um_v = [um[p]["zeta"] for p in p_eval]
                diff_p4 = abs(um_v[3] - z_by_k[k][3])
                assert diff_p4 < 0.06, f"Ulam vs ExpGal mismatch at {label} k={k}: {diff_p4}"
                print(f"  k={k}: ExpGal={[round(v,3) for v in z_by_k[k]]} | Ulam={[round(v,3) for v in um_v]} | p_turn={p_turn_by_k[k]}")
            else:
                eg_raw = exponential_galerkin_pf(X_sub[:, target_col - k:target_col + 1], k=k, p_list=p_eval, degree=2, max_samples=220000)
                z_raw_by_k[k] = [eg_raw[p]["zeta"] for p in p_eval]
                raw_v = [round(v, 3) for v in z_raw_by_k[k]]
                print(f"  k={k}: ExpGal(al)={[round(v,3) for v in z_by_k[k]]} | ExpGal(raw)={raw_v} | p_turn={p_turn_by_k[k]}")

        # Exact full-history power iteration from r0=128px (idx=1) for p=4
        A0 = A_all[:, 1].astype(np.float64)
        pos = A0 > 0
        phi4 = np.array([float(np.mean((A_all[pos, 1 + m].astype(np.float64) / A0[pos]) ** 4)) for m in range(5)])
        psi4 = np.array([float(np.mean(A_all[pos, 1 + m].astype(np.float64) ** 4)) for m in range(5)]) / float(np.mean(A0[pos] ** 4))
        C4 = psi4 / phi4
        print(f"  Full-history Power Iter (p=4, r0=128px): C_4(m)=Psi_4/Phi_4 = {np.round(C4, 3)}")

        # Supercritical run suppression P(M_n > 1 | M_{n-1..n-k} > 1)
        mask = np.ones(M_all.shape[0], dtype=bool)
        supp = []
        for k in range(0, target_col + 1):
            if k > 0:
                mask &= (M_all[:, target_col - k] > 1.0)
            supp.append(float(np.mean(M_all[mask, target_col] > 1.0)) if np.sum(mask) >= 20 else np.nan)
        print(f"  Supercritical suppression P(M_n>1 | run_k>1), k=0..4: {[round(v, 4) for v in supp]}")

        # Theorem 4 residual amplitude partial correlation at k=4
        lags = X_sub[:, :target_col]
        ls = (lags - np.mean(lags, axis=0)) / (np.std(lags, axis=0) + 1e-12)
        Bmat = np.hstack([np.ones((len(ls), 1)), ls, ls ** 2])
        y = X_sub[:, target_col]
        a_anc = np.log(np.maximum(A_all[:, 0].astype(np.float64), 1e-12))
        rx = y - Bmat @ np.linalg.lstsq(Bmat, y, rcond=None)[0]
        ra = a_anc - Bmat @ np.linalg.lstsq(Bmat, a_anc, rcond=None)[0]
        pcorr4 = float(np.corrcoef(rx, ra)[0, 1])
        print(f"  Theorem 4 residual amplitude screening at k=4: pcorr(X_n, ln A_0 | M_{{n-1..n-4}}) = {pcorr4:+.4f}")

        # 1D & 2D eigenmeasure collapse (p=4, cols 1..4 relative to col 3)
        e1 = np.linspace(0.0, 2.2, 56)
        e2 = np.linspace(0.2, 1.8, 21)
        h1, h2 = {}, {}
        for col in [1, 2, 3, 4]:
            w = (A_all[:, col + 1].astype(np.float64)) ** 4
            w /= np.sum(w)
            h1[col], _ = np.histogram(M_all[:, col], bins=e1, weights=w, density=True)
            h2[col], _, _ = np.histogram2d(M_all[:, col], M_all[:, col - 1], bins=[e2, e2], weights=w, density=True)
        l1_1d = {c: round(float(np.sum(np.abs(h1[c] - h1[3])) * (e1[1] - e1[0])), 4) for c in [1, 2, 3, 4]}
        l1_2d = {c: round(float(np.sum(np.abs(h2[c] - h2[3])) * ((e2[1] - e2[0]) ** 2)), 4) for c in [1, 2, 3, 4]}
        print(f"  Eigenmeasure collapse (p=4, ref=col 3): 1D L1={l1_1d} | 2D L1={l1_2d}")

        results_summary[label] = dict(acf_m=acf_m, z_by_k=z_by_k, z_raw_by_k=z_raw_by_k,
                                      p_turn_by_k=p_turn_by_k, zeta_fit=zeta_fit, zeta_loc=zeta_loc,
                                      C4=C4, supp=supp, pcorr4=pcorr4, l1_1d=l1_1d, l1_2d=l1_2d)

    # Core structural physics assertions across Disk vs Ring!
    # 1. Disk ACF(1) > +0.20 (positive!) while Ring ACF(1) < 0 (negative!)
    assert results_summary["DISK"]["acf_m"][1] > 0.20, "Disk lag-1 ACF must be strongly positive!"
    assert results_summary["RING(K=16)"]["acf_m"][1] < 0.02 and results_summary["RING(K=16)"]["acf_m"][2] < -0.04, \
        "Ring ACF must be negative and peak in magnitude at lag >= 2!"
    # 2. Disk non-monotonic convergence: k=1 dips sharply below k=0 at p=4, then recovers for k=2,3,4,
    #    yet k=4 still underestimates true local zeta_6!
    zd = results_summary["DISK"]["z_by_k"]
    assert zd[1][3] < zd[0][3] - 0.30, "Disk k=1 must dip sharply below k=0 at p=4!"
    assert zd[4][3] > zd[2][3] > zd[1][3], "Disk must recover monotonically for k=1 -> 2 -> 4!"
    assert zd[4][5] < results_summary["DISK"]["zeta_loc"][5] - 0.05, "Disk k=4 still underestimates true zeta_6!"
    # 3. Ring monotonic convergence from below, with k=0 turning over by p=4, k=3 still well below zeta_6,
    #    and raw k=4 showing significant finite-IR downward bias vs mean-aligned k=4!
    zr = results_summary["RING(K=16)"]["z_by_k"]
    zr_raw = results_summary["RING(K=16)"]["z_raw_by_k"]
    assert zr[0][3] < zr[0][1], "Ring k=0 must turn over by p=4 (reproducing 2504.11616 Fig. 3a)!"
    assert zr[4][3] > zr[3][3] > zr[2][3] > zr[1][3] > zr[0][3], "Ring zeta_4^(k) must increase monotonically with k!"
    assert zr[3][5] < results_summary["RING(K=16)"]["zeta_loc"][5] - 0.15, "Ring k=3 still underestimates true zeta_6!"
    assert zr_raw[4][5] < results_summary["RING(K=16)"]["zeta_loc"][5] - 0.08, "Raw ring k=4 has finite-IR bias at p=6!"
    # 4. Supercritical run suppression decreases monotonically for k >= 1 (Corollary 2.5)!
    assert results_summary["DISK"]["supp"][4] < results_summary["DISK"]["supp"][1] - 0.05
    assert results_summary["RING(K=16)"]["supp"][4] < results_summary["RING(K=16)"]["supp"][1] - 0.03
    # 5. Residual amplitude screening remains significantly negative at k=4 (Theorem 4)!
    assert results_summary["DISK"]["pcorr4"] < -0.04 and results_summary["RING(K=16)"]["pcorr4"] < -0.04
    # 6. Full-history power iteration C_4 = Psi_4/Phi_4 decays below 0.80 by m=4!
    assert results_summary["DISK"]["C4"][-1] < 0.80 and results_summary["RING(K=16)"]["C4"][-1] < 0.60

    print("\n" + "=" * 74)
    print(f"ALL PC-2432 MATHEMATICAL & 2D NS DNS ASSERTIONS PASSED! (Total wall: {time.perf_counter()-t0:.1f}s)")
    print("=" * 74)


if __name__ == "__main__":
    t_start = time.perf_counter()
    verify_part_a()
    verify_part_b()
    print(f"Total script runtime: {time.perf_counter() - t_start:.1f}s")
