#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-2504:
"Mechanism for widespread saturation of Planckian dissipation timescales in metals"

Verifies with strict assertions:
  1. Theorem 1: Exact finite-N quantum many-body Mori-Zwanzig / BKM variational
     identity and anti-saturation lower bound tau_tr >= theta_JQ^2 / Gamma_Q^mem
     (plus conjugate-ensemble entropy-production sign reversal).
  2. Theorem 2: Exact KMS + Kramers-Kronig universal floor
     tau_tr^* >= (7*zeta(3)/pi^3) * tau_Pl = 0.2713772572 * tau_Pl
     (alpha_tr^* <= pi^3/(7*zeta(3)) = 3.6849071667), exact additive
     decomposition tau_tr^* = floor + Delta_tau_noise, exact Lorentzian and
     completely-monotone closed forms, quadratic bottleneck collapse, and
     exact multi-band interband remainder theorem.
  3. Theorem 3: Exact Hardy-Littlewood Bathtub two-sided brackets for
     tau_F, tau_opt, tau_tr, and tau_tr^* across Lorentzian, Gaussian,
     boxcar, and stretched-exponential DC-peaked noise spectra, plus exact
     Drude DC-peaked threshold alpha_Drude <= 2*sqrt(3) = 3.4641016151 and
     explicit elastic-impurity / zero-point-noise violation counterexample.
  4. Theorem 4: Exact conformal SYK_q lattice metal via Barnes' first lemma
     (DC-peaked iff q >= 4, exact closed forms for tau_tr and tau_F, and
     simultaneous exact saturation of all three universal floors at q = 4)
     and exact causal 2D Marginal Fermi Liquid Kubo bubble (exact closed-form
     self-energy, bare rate M_2(0)/(g*T) = 2*pi^2/(7*zeta(3)) = 2.3458847616,
     strong-coupling saturation across L/T, and audit against published
     experimental benchmarks).
"""

import numpy as np
from scipy import integrate, linalg, optimize, special


def T_func(a):
    """Exact integral T(a) = int_0^a (tanh(x)/x) dx."""
    if a <= 0.0:
        return 0.0
    val, _ = integrate.quad(lambda x: np.tanh(x) / x if x > 1e-12 else 1.0, 0.0, a, limit=300)
    return val


def gd_func(a):
    """Gudermannian function gd(a) = int_0^a sech(x) dx = 2*arctan(tanh(a/2))."""
    return 2.0 * np.arctan(np.tanh(0.5 * a))


def verify_theorem_1():
    print("=" * 72)
    print("1. THEOREM 1: VARIATIONAL OBSTRUCTION & EXACT QUANTUM MORI-ZWANZIG")
    print("=" * 72)

    # 1A. Conjugate-ensemble sign reversal check
    W, E_field, J_curr, T_temp = 2.5, 1.3, 0.8, 1.0
    taus = np.array([0.3, 1.0, 5.0, 20.0])
    sdot_E = (W * E_field**2 / T_temp) * taus
    sdot_J = (J_curr**2 / (W * T_temp)) / taus
    assert np.all(np.diff(sdot_E) > 0), "Fixed-E entropy production must increase with tau_tr"
    assert np.all(np.diff(sdot_J) < 0), "Fixed-J entropy production must decrease with tau_tr"
    print("  [PASS] Conjugate-ensemble sign reversal: d(sdot_E)/d(tau_tr) > 0, d(sdot_J)/d(tau_tr) < 0.")

    # 1B. Exact finite-N time-reversal-invariant quantum many-body Mori-Zwanzig identity
    rng = np.random.default_rng(42)
    N = 12
    M_rand = rng.standard_normal((N, N))
    H = 0.5 * (M_rand + M_rand.T)  # Real symmetric (T-invariant)
    E, _ = linalg.eigh(H)
    beta = 1.7
    p = np.exp(-beta * (E - E[0]))
    p /= np.sum(p)

    dE = E[None, :] - E[:, None]  # dE[n, m] = E_m - E_n
    safe_dE = np.where(np.abs(dE) < 1e-12, 1.0, beta * dE)
    W_bkm = np.where(np.abs(dE) < 1e-12, p[:, None], (p[:, None] - p[None, :]) / safe_dE)
    L_diag = (-dE).ravel()
    sqrtW = np.sqrt(W_bkm).ravel()

    def to_vec(A):
        return sqrtW * A.ravel()

    def rand_t_odd():
        R = rng.standard_normal((N, N))
        return 1j * (R - R.T)

    J = rand_t_odd()
    # Construct a slow T-odd operator Q1 overlapping J (suppressed off-diagonal energy matrix elements)
    Q1 = 0.6 * J + rand_t_odd() / (1.0 + 20.0 * dE**2)
    Q2 = rand_t_odd()
    ops = [J, Q1, Q2]

    V_S = np.column_stack([to_vec(op) for op in ops])
    # Verify exact vanishing of frequency matrix Omega_ab = (Q_a, i*L Q_b)_beta = 0 by T-symmetry
    Omega = V_S.conj().T @ ((1j * L_diag)[:, None] * V_S)
    assert np.max(np.abs(Omega)) < 1e-13, f"Non-zero Omega: {np.max(np.abs(Omega))}"

    chi_complex = V_S.conj().T @ V_S
    assert np.max(np.abs(np.imag(chi_complex))) < 1e-13
    chi = np.real(chi_complex)
    assert np.min(linalg.eigvalsh(chi)) > 0

    P_mat = V_S @ linalg.inv(chi) @ V_S.conj().T
    Q_mat = np.eye(N * N) - P_mat
    QLQ = Q_mat @ np.diag(L_diag) @ Q_mat
    Q_dot_V = Q_mat @ ((1j * L_diag)[:, None] * V_S)

    j_v = to_vec(J)
    for eta in [0.05, 0.2, 1.0]:
        sigma_exact = beta * np.real(np.vdot(j_v, (eta / (L_diag**2 + eta**2)) * j_v))
        res_Q = linalg.inv(eta * np.eye(N * N) + 1j * QLQ)
        M_full = Q_dot_V.conj().T @ res_Q @ Q_dot_V
        assert np.max(np.abs(np.imag(M_full))) < 1e-11
        M_eta = np.real(M_full)
        assert np.min(linalg.eigvalsh(M_eta)) >= -1e-12

        A_mat = eta * chi + M_eta
        Sigma_MZ = beta * chi @ linalg.inv(A_mat) @ chi
        sigma_mz = Sigma_MZ[0, 0]
        rel_err = abs(sigma_exact - sigma_mz) / sigma_exact
        assert rel_err < 1e-12, f"MZ mismatch: {rel_err}"

        tau_exact = sigma_exact / (beta * chi[0, 0])
        theta_JQ1_sq = chi[0, 1]**2 / (chi[0, 0] * chi[1, 1])
        tau_lb_Q1 = theta_JQ1_sq / (A_mat[1, 1] / chi[1, 1])
        tau_lb_J = 1.0 / (A_mat[0, 0] / chi[0, 0])
        assert tau_exact >= tau_lb_Q1 - 1e-12
        assert tau_exact >= tau_lb_J - 1e-12
        print(
            f"  eta={eta:4.2f}: sigma_exact={sigma_exact:.10f}, rel_err={rel_err:.2e}, "
            f"tau_tr={tau_exact:.5f} >= lb(Q1)={tau_lb_Q1:.5f}, lb(J)={tau_lb_J:.5f}"
        )

    # 1C. Demonstrate bottleneck dominance: tune slow operator decay rate -> 0
    eps_list = [1.0, 0.1, 0.01]
    taus_bottleneck = []
    for eps in eps_list:
        # 2x2 positive-definite memory matrix M = [[1.0, 0.0], [0.0, eps]] with overlap theta^2 = 0.5
        chi2 = np.array([[1.0, np.sqrt(0.5)], [np.sqrt(0.5), 1.0]])
        M2 = np.array([[1.0, 0.0], [0.0, eps]])
        tau_2 = (chi2 @ linalg.inv(M2) @ chi2)[0, 0] / chi2[0, 0]
        lb_2 = 0.5 / eps
        assert tau_2 >= lb_2 - 1e-12
        taus_bottleneck.append(tau_2)
    assert taus_bottleneck[-1] > 50.0
    print(f"  [PASS] Slow-mode bottleneck dominance: eps={eps_list} -> tau_tr={[round(float(x), 3) for x in taus_bottleneck]}.")


def verify_theorem_2_and_3():
    print("\n" + "=" * 72)
    print("2. THEOREMS 2 & 3: EXACT KMS + KRAMERS-KRONIG FLOORS & BATHTUB BRACKETS")
    print("=" * 72)

    # Universal constants
    I_kk, _ = integrate.quad(lambda x: (1.0 - np.tanh(x) / x) / x**2 if x > 1e-8 else 1.0 / 3.0, 0.0, np.inf, limit=400)
    I_exact = 7.0 * special.zeta(3) / np.pi**2
    assert abs(I_kk - I_exact) < 1e-12
    tau_star_floor = I_exact / np.pi
    alpha_star_ceil = 1.0 / tau_star_floor

    # Also verify exact IBP identity int_0^inf sinh(x)/(x*cosh^3(x)) dx = 7*zeta(3)/pi^2
    I_mfl, _ = integrate.quad(lambda x: np.sinh(x) / (x * np.cosh(x)**3) if x > 1e-8 else 1.0, 0.0, 50.0, limit=300)
    assert abs(I_mfl - I_exact) < 1e-12

    x_half = optimize.brentq(lambda x: np.tanh(x) / x - 0.5, 0.1, 10.0, xtol=1e-14)
    w_opt_ceil = 2.0 * x_half
    tau_opt_floor = 1.0 / w_opt_ceil

    x_34 = optimize.brentq(lambda x: np.tanh(x) / x - 2.0 / 3.0, 0.1, 10.0, xtol=1e-14)
    w_opt_34 = 2.0 * x_34
    tau_opt_34 = 1.0 / w_opt_34

    print(f"  tau_tr^* floor  = 7*zeta(3)/pi^3 = {tau_star_floor:.10f} * tau_Pl")
    print(f"  alpha_tr^* ceil = pi^3/(7*zeta(3))= {alpha_star_ceil:.10f}")
    print(f"  tau_opt floor   = 1/(2*x_1/2*)   = {tau_opt_floor:.10f} * tau_Pl (w_1/2 ceil = {w_opt_ceil:.10f} T)")
    print(f"  tau_opt (3/4)   = 1/(2*x_3/4)    = {tau_opt_34:.10f} * tau_Pl (w_3/4 thr  = {w_opt_34:.10f} T)")
    print(f"  tau_F floor     = 1/2            = 0.5000000000 * tau_Pl")

    # Verify T(a) asymptotic formula T(a) ~ ln(4*exp(gamma_E)*a/pi)
    for a in [5.0, 10.0, 50.0]:
        Ta = T_func(a)
        asymp = np.log(4.0 * np.exp(np.euler_gamma) * a / np.pi)
        assert abs(Ta - asymp) < 1e-4
    print(f"  [PASS] T(50) = {T_func(50.0):.8f} vs ln(4*e^gamma*50/pi) = {np.log(4*np.exp(np.euler_gamma)*50/np.pi):.8f}")

    # Exact Lorentzian noise C_hat(w)/C_hat(0) = 1/(1+(w/G)^2): check exact closed forms and all bounds
    print("\n  Lorentzian noise table (in units of tau_Pl = hbar/(k_B T)):")
    print(f"  {'bG':>7} | {'tau_C':>7} | {'tau_tr':>7} | {'tau_tr*':>7} | {'tau_opt':>7} | {'tau_F':>7} | {'a_tr':>6} | {'a_tr*':>6} | {'1+lam':>6}")
    for bG in [0.1, 0.5, 1.0, 2.0, np.pi, 2.0 * np.pi, 10.0, 50.0, 100.0, 1000.0]:
        tau_C = 1.0 / bG
        w_half_C = bG  # half-width of Lorentzian
        # Exact closed-form digamma formula for alpha_tr = 1/tau_tr
        alpha_tr_exact = (4.0 / np.pi) * (special.digamma(0.5 + bG / (2.0 * np.pi)) - special.digamma(0.5))
        tau_tr = 1.0 / alpha_tr_exact
        # Check against direct numerical integral
        sig_int, _ = integrate.quad(
            lambda w: (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) / (1.0 + (w / bG)**2),
            0.0, np.inf, limit=400
        )
        assert abs(alpha_tr_exact - (2.0 / np.pi) * sig_int) < 1e-9

        # Exact closed-form Delta_tau_noise = alpha_tr / bG^2
        d_tau_exact = alpha_tr_exact / bG**2
        d_tau_num, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) / (w**2 + bG**2),
            0.0, np.inf, limit=400
        )
        assert abs(d_tau_exact - d_tau_num) < 1e-9
        tau_star = tau_star_floor + d_tau_exact
        alpha_star = 1.0 / tau_star

        # Optical half-width
        w_opt = optimize.brentq(
            lambda w: (np.tanh(0.5 * w) / (0.5 * w)) / (1.0 + (w / bG)**2) - 0.5,
            1e-6, 10.0, xtol=1e-13
        )
        tau_opt = 1.0 / w_opt

        # Wightman tau_F
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi) * (1.0 / np.cosh(0.5 * w)) / (1.0 + (w / bG)**2),
            0.0, 80.0, limit=400
        )
        tau_F = 0.5 / F0

        # Verify ALL strict inequalities & two-sided Bathtub brackets!
        assert tau_C <= tau_tr <= tau_F
        assert tau_star >= tau_star_floor - 1e-12
        assert tau_star <= tau_star_floor + tau_C + 1e-12  # since tau_C^KK = 1/bG = tau_C
        # Curvature bound: 1 - C_hat/C_hat0 <= (w/bG)^2 => d_tau <= (4/pi)*(T(bG/2) + 0.5)/bG^2
        d_tau_cur_ub = (4.0 / np.pi) * (T_func(0.5 * bG) + 0.5) / bG**2
        assert d_tau_exact <= d_tau_cur_ub + 1e-12
        # Bathtub brackets for tau_F
        tau_F_lb = np.pi / (4.0 * gd_func(np.pi / (4.0 * tau_C)))
        tau_F_ub = np.pi / (2.0 * gd_func(0.5 * w_half_C))
        assert tau_F_lb - 1e-10 <= tau_F <= tau_F_ub + 1e-10
        # Bathtub brackets for alpha_tr = 1/tau_tr
        alpha_tr_lb = (2.0 / np.pi) * T_func(0.5 * w_half_C)
        alpha_tr_ub = (4.0 / np.pi) * T_func(np.pi / (4.0 * tau_C))
        assert alpha_tr_lb - 1e-10 <= alpha_tr_exact <= alpha_tr_ub + 1e-10
        # Two-sided bracket for tau_opt (theta = 3/4 -> w_{3/4}^C = bG / sqrt(3))
        w_34_C = bG / np.sqrt(3.0)
        tau_opt_ub = max(1.0 / w_34_C, tau_opt_34)
        assert tau_opt_floor - 1e-10 <= tau_opt <= tau_opt_ub + 1e-10

        print(
            f"  {bG:7.2f} | {tau_C:7.4f} | {tau_tr:7.4f} | {tau_star:7.4f} | {tau_opt:7.4f} | "
            f"{tau_F:7.4f} | {alpha_tr_exact:6.3f} | {alpha_star:6.3f} | {tau_star/tau_tr:6.3f}"
        )

    # Test non-Lorentzian DC-peaked noise shapes (Gaussian, stretched exp, boxcar)
    print("\n  Testing Bathtub & KK two-sided brackets on non-Lorentzian DC-peaked spectra:")
    test_shapes = {
        "Gaussian (G=5)": (lambda w: np.exp(-0.5 * (w / 5.0)**2), 5.0 * np.sqrt(2.0 * np.log(2.0))),
        "Gaussian (G=20)": (lambda w: np.exp(-0.5 * (w / 20.0)**2), 20.0 * np.sqrt(2.0 * np.log(2.0))),
        "Sech (G=10)": (lambda w: 1.0 / np.cosh(w / 10.0), 10.0 * np.arccosh(2.0)),
        "Boxcar (L=10)": (lambda w: 1.0 if w <= 10.0 else 0.0, 10.0),
    }
    for name, (cfunc, w_half_C) in test_shapes.items():
        C0_int, _ = integrate.quad(cfunc, 0.0, 200.0, limit=300)
        tau_C = 0.5 * np.pi / C0_int
        sig_int, _ = integrate.quad(
            lambda w: (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) * cfunc(w),
            0.0, 200.0, limit=300
        )
        alpha_tr = (2.0 / np.pi) * sig_int
        tau_tr = 1.0 / alpha_tr
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi) * cfunc(w) / np.cosh(0.5 * w),
            0.0, 80.0, limit=300
        )
        tau_F = 0.5 / F0
        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (1.0 - (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) * cfunc(w)) / w**2,
            1e-5, 200.0, limit=400
        )
        tau_star += 2.0 / (np.pi * 200.0)
        # Check all bounds!
        tau_F_lb = np.pi / (4.0 * gd_func(np.pi / (4.0 * tau_C)))
        tau_F_ub = np.pi / (2.0 * gd_func(0.5 * w_half_C))
        alpha_tr_lb = (2.0 / np.pi) * T_func(0.5 * w_half_C)
        alpha_tr_ub = (4.0 / np.pi) * T_func(np.pi / (4.0 * tau_C))
        assert tau_F_lb - 1e-7 <= tau_F <= tau_F_ub + 1e-7
        assert alpha_tr_lb - 1e-7 <= alpha_tr <= alpha_tr_ub + 1e-7
        assert tau_star >= tau_star_floor - 1e-6
        print(
            f"  [PASS] {name:18s}: tau_F={tau_F:.4f} in [{tau_F_lb:.4f}, {tau_F_ub:.4f}], "
            f"a_tr={alpha_tr:.3f} in [{alpha_tr_lb:.3f}, {alpha_tr_ub:.3f}], tau_tr*={tau_star:.4f} >= {tau_star_floor:.4f}"
        )

    # Exact Drude DC-peaked threshold alpha_Drude <= 2*sqrt(3)
    alpha_drude_crit = 2.0 * np.sqrt(3.0)
    xs = np.linspace(1e-3, 30.0, 20000)
    ratio_drude = (xs / np.tanh(xs) - 1.0) / xs**2
    # Check strictly decreasing and bounded above by 1/3 (exact Mittag-Leffler limit)
    assert np.all(np.diff(ratio_drude) < 0)
    assert abs(ratio_drude[0] - (1.0 / 3.0 - xs[0]**2 / 45.0)) < 1e-9
    # Verify below threshold is DC-peaked, above threshold (elastic impurity counterexample!) violates it
    for a_ok in [0.7, 1.2, 2.8, alpha_drude_crit]:
        c_drude = (xs / np.tanh(xs)) / (1.0 + (2.0 * xs / a_ok)**2)
        assert np.max(c_drude) <= 1.0 + 1e-10
    c_imp = (xs / np.tanh(xs)) / (1.0 + (2.0 * xs / 10.0)**2)  # elastic impurity alpha = 10 > 2*sqrt(3)
    assert np.max(c_imp) > 1.5, "Impurity Drude alpha=10 must violate DC-peaked noise"
    print(
        f"  [PASS] Sharp Drude DC-peaked threshold: alpha <= 2*sqrt(3) = {alpha_drude_crit:.6f}; "
        f"elastic impurity (alpha=10) has max(C_hat/C_hat0) = {np.max(c_imp):.3f} > 1."
    )

    # Multi-band interband remainder verification (Lorentzian intraband + interband Lorentzian at Omega_cut = 50 T)
    Om_cut = 50.0
    bG_intra = 20.0
    # Add interband peak centered at w_ib = 80 T with width 10 T and weight W_ib = 2.0 * W_intra
    def sig_intra(w):
        return (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) / (1.0 + (w / bG_intra)**2)

    def sig_inter(w):
        # Strictly zero below Om_cut = 50 T (gapped interband onset)
        if w <= Om_cut:
            return 0.0
        return 0.5 * ((w - Om_cut) / 10.0)**2 / (1.0 + ((w - 80.0) / 10.0)**2) * np.exp(-((w - 80.0) / 40.0)**2)

    def sig_total(w):
        return sig_intra(w) + sig_inter(w)

    tau_star_tot, _ = integrate.quad(lambda w: (2.0 / np.pi) * (1.0 - sig_total(w)) / w**2, 1e-5, 400.0, limit=400)
    tau_star_tot += 2.0 / (np.pi * 400.0)
    tau_inter, _ = integrate.quad(lambda w: (2.0 / np.pi) * sig_total(w) / w**2, Om_cut, 400.0, limit=400)
    W_inter, _ = integrate.quad(lambda w: (2.0 / np.pi) * sig_total(w), Om_cut, 400.0, limit=400)
    tail_pos, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * (np.tanh(0.5 * w) / (0.5 * w)) / w**2, Om_cut, np.inf, limit=200
    )
    assert tau_inter <= W_inter / Om_cut**2 + 1e-12
    assert tau_star_tot + tau_inter >= tau_star_floor + tail_pos - 1e-6
    assert tau_star_tot >= tau_star_floor - W_inter / Om_cut**2 - 1e-6
    # Verify exponentially suppressed interband shift to tau_F^{-1} = beta*F_J(0)/sigma_1(0)
    d_inv_tauF_inter, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * (0.5 * w / np.sinh(0.5 * w)) * sig_total(w), Om_cut, 400.0, limit=400
    )
    d_inv_tauF_ub = (0.5 * Om_cut / np.sinh(0.5 * Om_cut)) * W_inter
    assert d_inv_tauF_inter <= d_inv_tauF_ub + 1e-15
    assert d_inv_tauF_ub < 1e-6
    # Physical SI dielectric estimate for cuprate/metal at T=100 K (eps_inf = 6, rho = 100 uOhm cm)
    eps0 = 8.8541878128e-12
    hbar = 1.054571817e-34
    kB = 1.380649e-23
    tau_Pl_100K = hbar / (kB * 100.0)
    tau_inter_SI = eps0 * (6.0 - 1.0) * 1.0e-6
    ratio_inter = tau_inter_SI / tau_Pl_100K
    assert ratio_inter < 1e-3
    print(
        f"  [PASS] Multi-band remainder theorem: tau_tr^*_tot={tau_star_tot:.5f}, tau_inter={tau_inter:.5f} "
        f"<= W_inter/Om_cut^2={W_inter/Om_cut**2:.5f}; SI metal (100 K): tau_inter/tau_Pl = {ratio_inter:.2e}."
    )


def verify_theorem_4():
    print("\n" + "=" * 72)
    print("3. THEOREM 4: EXACT CONFORMAL SYK_q & CAUSAL 2D MARGINAL FERMI LIQUID")
    print("=" * 72)

    tau_star_floor = 7.0 * special.zeta(3) / np.pi**3
    x_half = optimize.brentq(lambda x: np.tanh(x) / x - 0.5, 0.1, 10.0, xtol=1e-14)
    tau_opt_floor = 1.0 / (2.0 * x_half)

    # 3A. Exact conformal SYK_q lattice metal (Barnes' first lemma)
    def log_abs_gamma_sq(z):
        return 2.0 * np.real(special.loggamma(z))

    def syk_sigma1(w, Delta):
        if w < 1e-8:
            return 1.0
        u = w / (2.0 * np.pi)
        val = 0.5 * w + np.log(-np.expm1(-w)) - np.log(w) + log_abs_gamma_sq(2.0 * Delta + 1j * u) - 2.0 * special.gammaln(2.0 * Delta)
        return 0.0 if val < -700 else np.exp(val)

    def syk_chat(w, Delta):
        if w < 1e-8:
            return 1.0
        u = w / (2.0 * np.pi)
        val = 0.5 * w + np.log1p(np.exp(-w)) - np.log(2.0) + log_abs_gamma_sq(2.0 * Delta + 1j * u) - 2.0 * special.gammaln(2.0 * Delta)
        return 0.0 if val < -700 else np.exp(val)

    # Verify Barnes' first lemma numerically at Delta=1/4, w=2.0
    u_test = 2.0 / (2.0 * np.pi)
    num_barnes, _ = integrate.quad(
        lambda x: np.abs(special.gamma(0.25 + 1j * x))**2 * np.abs(special.gamma(0.25 + 1j * (x + u_test)))**2,
        -25.0, 25.0, limit=300
    )
    exact_barnes = 2.0 * np.pi * special.gamma(0.5)**2 * np.abs(special.gamma(0.5 + 1j * u_test))**2 / special.gamma(1.0)
    assert abs(num_barnes - exact_barnes) / exact_barnes < 1e-8

    print("  Exact Conformal SYK_q Lattice Metal (Delta = 1/q):")
    print(f"  {'Delta':>6} | {'q':>4} | {'DC-pk':>6} | {'tau_tr':>8} | {'tau_tr*':>8} | {'alpha*':>7} | {'tau_opt':>8} | {'tau_F':>8}")
    ws_scan = np.linspace(0.0, 40.0, 800)
    for Delta in [0.05, 0.1, 0.125, 1.0 / 6.0, 0.2, 0.25, 1.0 / 3.0]:
        q = 1.0 / Delta
        cmax = max(syk_chat(w, Delta) for w in ws_scan)
        dc_pk = cmax <= 1.0 + 1e-10
        assert dc_pk == (Delta <= 0.25 + 1e-12), f"DC-pk failed at Delta={Delta}"

        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (1.0 - syk_sigma1(w, Delta)) / w**2 if w > 1e-7 else 0.0,
            0.0, np.inf, limit=400
        )
        w_opt = optimize.brentq(lambda w: syk_sigma1(w, Delta) - 0.5, 1e-5, 100.0, xtol=1e-12)
        tau_opt = 1.0 / w_opt
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi) * np.exp(log_abs_gamma_sq(2.0 * Delta + 1j * w / (2.0 * np.pi)) - 2.0 * special.gammaln(2.0 * Delta)),
            0.0, 120.0, limit=400
        )
        tau_F = 0.5 / F0
        tau_F_exact = special.gamma(2.0 * Delta) / (2.0 * np.sqrt(np.pi) * special.gamma(2.0 * Delta + 0.5))
        assert abs(tau_F - tau_F_exact) < 1e-8

        if Delta < 0.25:
            sig_int, _ = integrate.quad(lambda w: syk_sigma1(w, Delta), 0.0, np.inf, limit=400)
            tau_tr = np.pi / (2.0 * sig_int)
            tau_tr_exact = 0.5 / np.tan(2.0 * np.pi * Delta)
            assert abs(tau_tr - tau_tr_exact) < 1e-7, f"tau_tr mismatch at Delta={Delta}: {tau_tr} vs {tau_tr_exact}"
            ttr_str = f"{tau_tr:8.5f}"
        else:
            ttr_str = "0 (log)" if abs(Delta - 0.25) < 1e-12 else "0 (UV)"

        if abs(Delta - 0.25) < 1e-12:
            # Verify EXACT simultaneous saturation of ALL THREE universal floors by SYK_4!
            assert abs(tau_star - tau_star_floor) < 1e-9
            assert abs(tau_opt - tau_opt_floor) < 1e-9
            assert abs(tau_F - 0.5) < 1e-9
        elif Delta < 0.25:
            assert tau_star > tau_star_floor
            assert tau_opt > tau_opt_floor
            assert tau_F > 0.5
        else:
            assert tau_star < tau_star_floor
            assert tau_opt < tau_opt_floor
            assert tau_F < 0.5

        print(
            f"  {Delta:6.4f} | {q:4.1f} | {'YES' if dc_pk else 'NO':>6} | {ttr_str:>8} | "
            f"{tau_star:8.5f} | {1.0/tau_star:7.4f} | {tau_opt:8.5f} | {tau_F:8.5f}"
        )
    print("  [PASS] SYK_4 (Delta=1/4) simultaneously saturates tau_tr^*, tau_opt, and tau_F floors!")

    # 3B. Exact Causal 2D Marginal Fermi Liquid (Planckian boson bath chi''(Om) = tanh(beta*Om/2))
    # Verify exact boson-bath identity: int_0^inf (1+cosh(E))/(cosh(Om)+cosh(E)) dOm = E*coth(E/2)
    for E_t in [0.0, 1.0, 5.0]:
        lhs, _ = integrate.quad(lambda Om: (1.0 + np.cosh(E_t)) / (np.cosh(Om) + np.cosh(E_t)), 0.0, 50.0, limit=200)
        rhs = 2.0 if E_t == 0.0 else E_t / np.tanh(0.5 * E_t)
        assert abs(lhs - rhs) < 1e-10

    def mfl_sigma_R(E, g, L):
        t1 = L / (E + 1j * L)
        t2 = -(L**2 * E / (np.pi * (E**2 + L**2))) * (
            special.digamma(1.0 + L / (2.0 * np.pi)) - special.digamma(1.0 - 1j * E / (2.0 * np.pi))
        )
        return g * (t1 + t2)

    # Verify causal Im Sigma^R(E) and exact -d(Re Sigma^R)/dE|_0 = g*[-1/L + (1/pi)*(digamma(1+L/(2*pi)) + gamma_E)]
    for E_t in [0.0, 1.5, 10.0]:
        s = mfl_sigma_R(E_t, 1.0, 100.0)
        im_ex = -(100.0**2 / (E_t**2 + 100.0**2)) * (1.0 if E_t == 0.0 else 0.5 * E_t / np.tanh(0.5 * E_t))
        assert abs(np.imag(s) - im_ex) < 1e-12
    dE_chk = 1e-6
    lam_num_chk = -(np.real(mfl_sigma_R(dE_chk, 1.0, 100.0)) - np.real(mfl_sigma_R(-dE_chk, 1.0, 100.0))) / (2.0 * dE_chk)
    lam_an_chk = -1.0 / 100.0 + (1.0 / np.pi) * (special.digamma(1.0 + 100.0 / (2.0 * np.pi)) + np.euler_gamma)
    assert abs(lam_num_chk - lam_an_chk) < 1e-9, f"MFL Re Sigma^R slope mismatch: {lam_num_chk} vs {lam_an_chk}"

    def mfl_sigma1(w, g, L):
        def integrand(u):
            s1 = mfl_sigma_R(u - 0.5 * w, g, L)
            s2 = mfl_sigma_R(u + 0.5 * w, g, L)
            Gsum = -np.imag(s1) - np.imag(s2)
            dRe = w - np.real(s2) + np.real(s1)
            m = max(abs(u), 0.5 * w)
            dt = np.exp(abs(u) - m) + np.exp(-abs(u) - m) + np.exp(0.5 * w - m) + np.exp(-0.5 * w - m)
            wt = -np.expm1(-w) / (w * np.exp(m - 0.5 * w) * dt) if w > 1e-8 else 0.5 / (np.cosh(u) + 1.0)
            return 2.0 * wt * Gsum / (dRe**2 + Gsum**2)

        val, _ = integrate.quad(integrand, 0.0, 0.5 * w + 25.0, points=[0.5 * w] if w > 0.1 else None, limit=200)
        return val

    # Exact M_2(0)/(g*T) = 2*pi^2/(7*zeta(3)) in L/T -> inf limit
    M2_exact = 2.0 * np.pi**2 / (7.0 * special.zeta(3))
    sig0_lim = mfl_sigma1(0.0, 1.0, 1e5)
    assert abs(1.0 / sig0_lim - M2_exact) / M2_exact < 1e-5

    print(f"\n  Causal 2D MFL (L/T = 100; M_2(0)/(g*T) -> 2*pi^2/(7*zeta(3)) = {M2_exact:.6f}):")
    print(f"  {'g':>6} | {'1+lam_qp':>8} | {'tau_tr':>7} | {'tau_tr*':>7} | {'alpha*':>6} | {'tau_opt':>7} | {'tau_F':>7} | {'1+lam_opt':>9}")
    L_val = 100.0
    for g in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]:
        lam_qp = 1.0 + g * (-1.0 / L_val + (1.0 / np.pi) * (special.digamma(1.0 + L_val / (2.0 * np.pi)) + np.euler_gamma))
        sig0 = mfl_sigma1(0.0, g, L_val)
        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (1.0 - mfl_sigma1(w, g, L_val) / sig0) / w**2,
            1e-4, 300.0, limit=120, epsrel=1e-3
        )
        tau_star += 2.0 / (np.pi * 300.0)
        w_opt = optimize.brentq(lambda w: mfl_sigma1(w, g, L_val) / sig0 - 0.5, 1e-4, 40.0, xtol=1e-4)
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi) * (1.0 if w < 1e-6 else 0.5 * w / np.sinh(0.5 * w)) * (mfl_sigma1(w, g, L_val) / sig0),
            0.0, 35.0, limit=120, epsrel=1e-3
        )
        tau_F = 0.5 / F0
        tau_tr = sig0
        assert tau_star > tau_star_floor
        assert 1.0 / w_opt > tau_opt_floor
        assert tau_F > 0.5
        print(
            f"  {g:6.2f} | {lam_qp:8.3f} | {tau_tr:7.4f} | {tau_star:7.4f} | {1.0/tau_star:6.3f} | "
            f"{1.0/w_opt:7.4f} | {tau_F:7.4f} | {tau_star/tau_tr:9.4f}"
        )

    # Strong-coupling (g -> inf) MFL alpha_qp across realistic L/T
    print("\n  Strong-coupling (g -> inf) MFL renormalized Planckian coefficient alpha_qp(L/T):")
    for L_ratio in [50.0, 100.0, 500.0, 2000.0]:
        lam_over_g = -1.0 / L_ratio + (1.0 / np.pi) * (special.digamma(1.0 + L_ratio / (2.0 * np.pi)) + np.euler_gamma)
        alpha_qp = M2_exact / lam_over_g
        assert 1.0 < alpha_qp < 3.0
        print(f"    L/T = {L_ratio:6.1f}: alpha_qp(g->inf) = {alpha_qp:.4f} (below ceiling {1.0/tau_star_floor:.4f})")

    # Audit against published experimental benchmarks
    alpha_ceil = 1.0 / tau_star_floor
    alpha_drude_crit = 2.0 * np.sqrt(3.0)
    expt_ranges = {
        "Bruin et al. (2013) correlated (Sr3Ru2O7, CeCoIn5, Bi2212)": (0.7, 1.1),
        "Bruin et al. (2013) conventional metals (Cu, Au, Al, Pb, Nb)": (0.7, 2.8),
        "Legros et al. (2019) overdoped cuprates (Bi2201, LSCO, Nd-LSCO)": (0.7, 1.2),
        "Grissonnanche et al. (2021) Nd-LSCO ADMR (1.2 +/- 0.4)": (0.8, 1.6),
    }
    print("\n  Experimental benchmark audit:")
    for label, (lo, hi) in expt_ranges.items():
        assert hi < alpha_drude_crit < alpha_ceil
        print(f"    [PASS] {label}: alpha in [{lo:.1f}, {hi:.1f}] < 2*sqrt(3)={alpha_drude_crit:.3f} < pi^3/(7*zeta(3))={alpha_ceil:.3f}")


if __name__ == "__main__":
    verify_theorem_1()
    verify_theorem_2_and_3()
    verify_theorem_4()
    print("\nALL VERIFICATIONS PASSED (EXIT 0).")
