#!/usr/bin/env python3
"""
Verification suite for PC-000312: Origin of the thermodynamic arrow of time.

Independently verifies Theorems 1, 2, and 3 (scale-gauge transformation law and
constraint-surface focusing, N-body Janus-surface three-regime phase diagram and
dilute gravithermal collapse obstruction, and exact Bianchi I/IX relativistic
contact measure and Weyl-curvature smoothness-redshift anti-alignment).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import minimize_scalar
from scipy.special import gammaln


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# THEOREM 1: Scale-Gauge Transformation Law & Constraint-Surface Focusing
# =============================================================================
def verify_theorem_1() -> None:
    section("THEOREM 1: Scale-Gauge Transformation Law & Constraint-Surface Focusing")

    # -------------------------------------------------------------------------
    # 1a. Direct non-constant lambda(x) horizontality test in full symplectic space
    #     Flat FLRW + 1 scalar (d = 1): coords (v, p_v, phi, p_phi), omega = dp_v^dv + dp_phi^dphi
    #     H = -(3/4) v p_v^2 + (1/(2v)) p_phi^2 + v (V(phi) + Lam) = 0
    #     D = v d/dv + p_phi d/dp_phi (L_D omega = omega, L_D H = H).
    #     On H = 0, fix transversal H_hub = -p_v/2 = H_* (constant p_v = -2 H_*).
    #     Then p_phi(v, phi) = v * sqrt(6 H_*^2 - 2 V(phi) - 2 Lam).
    #     Compare section sigma_1: v = 1 vs non-constant section sigma_2: v = lam(phi)
    #     directly via 4D pullback of alpha = iota_D Omega_GHS (NO horizontality assumed!).
    # -------------------------------------------------------------------------
    m_mass = 1.0
    Lam = 0.2
    H_star = 1.5

    def V(phi):
        return 0.5 * m_mass**2 * phi**2 + Lam

    def dV(phi):
        return m_mass**2 * phi

    # On the 2D reduced symplectic manifold Q_symp parametrized by (v, phi) on p_v = -2 H_*:
    # Pull back omega = dp_v^dv + dp_phi^dphi to {H = 0, p_v = -2 H_*}:
    # Since dp_v = 0 on this transversal, omega_red = d(p_phi(v, phi)) ^ dphi = (dp_phi/dv) dv ^ dphi!
    # Wait: compute BOTH directly by 2x2 wedge product of tangent vectors in R^4 = (v, p_v, phi, p_phi)!
    def symp_embed(v, phi):
        pi_phi = math.sqrt(6.0 * H_star**2 - 2.0 * V(phi))
        return np.array([v, -2.0 * H_star, phi, v * pi_phi])

    def omega_4d(u, w):
        # omega = dp_v ^ dv + dp_phi ^ dphi
        return (u[1] * w[0] - u[0] * w[1]) + (u[3] * w[2] - u[2] * w[3])

    # Non-constant gauge shift lam(phi) with nontrivial derivative d(lam)/dphi != 0
    def lam_1d(phi):
        return 1.3 + 0.4 * math.sin(2.0 * phi) + 0.15 * phi**2

    max_err_1a = 0.0
    for phi0 in [-1.2, -0.5, 0.0, 0.7, 1.4]:
        eps = 1e-7
        # Compute sigma_1^* (iota_D omega_red)(d/dphi) and sigma_2^* (iota_D omega_red)(d/dphi)
        # directly in R^4 using numerical tangent pushforwards!
        # At any point (v, phi), D = (v, 0, 0, p_phi) in R^4.
        p1 = symp_embed(1.0, phi0)
        D1 = np.array([p1[0], 0.0, 0.0, p1[3]])
        ds1 = (symp_embed(1.0, phi0 + eps) - symp_embed(1.0, phi0 - eps)) / (2.0 * eps)
        mu1 = omega_4d(D1, ds1)

        v2 = lam_1d(phi0)
        p2 = symp_embed(v2, phi0)
        D2 = np.array([p2[0], 0.0, 0.0, p2[3]])
        ds2 = (symp_embed(lam_1d(phi0 + eps), phi0 + eps) -
               symp_embed(lam_1d(phi0 - eps), phi0 - eps)) / (2.0 * eps)
        mu2 = omega_4d(D2, ds2)

        rel_err = abs(mu2 / mu1 - v2**1) / v2
        max_err_1a = max(max_err_1a, rel_err)

    print(f"[1a] Non-constant gauge shift FLRW (d=1): max rel err |mu_2/mu_1 - lam^1| = {max_err_1a:.3e}")
    assert max_err_1a < 1e-9

    # 1a (ii): Bianchi I + 1 scalar (d = 3) with non-constant lambda(phi, px, py) in full 8D symplectic space
    # Coordinates (v, p_v, phi, x, y, P_phi, P_x, P_y), D = v d/dv + P_phi d/dP_phi + P_x d/dP_x + P_y d/dP_y
    # On transversal p_v = -2 H_*, H = 0: P_a = v * pi_a, pi_phi = sqrt(6 H_*^2 - 2 V(phi) - pi_x^2 - pi_y^2).
    # Compute full 6x6 antisymmetric form Omega_GHS = (1/3!) omega_red^3 contracted with D on 5 tangent vectors
    # of the non-constant section v = lam(phi, x, y, pi_x, pi_y)!
    def lam_b1(z):
        phi, x, y, px, py = z
        return 1.2 + 0.25 * math.cos(phi) + 0.1 * x - 0.15 * y + 0.2 * px * py

    def embed_b1(v, z):
        phi, x, y, px, py = z
        pphi = math.sqrt(6.0 * H_star**2 - 2.0 * V(phi) - px**2 - py**2)
        # Return (v, p_v, phi, x, y, P_phi, P_x, P_y)
        return np.array([v, -2.0 * H_star, phi, x, y, v * pphi, v * px, v * py])

    def omega_8d_mat():
        # Symplectic matrix J for (v, p_v, phi, x, y, P_phi, P_x, P_y)
        # omega = dp_v^dv + dP_phi^dphi + dP_x^dx + dP_y^dy
        J = np.zeros((8, 8))
        pairs = [(1, 0), (5, 2), (6, 3), (7, 4)]
        for a, b in pairs:
            J[a, b] = 1.0
            J[b, a] = -1.0
        return J

    J8 = omega_8d_mat()

    def pfaffian_6x6(A):
        # Exact Pfaffian of a 6x6 skew-symmetric matrix A (15 terms)
        return (
            A[0, 1] * (A[2, 3] * A[4, 5] - A[2, 4] * A[3, 5] + A[2, 5] * A[3, 4])
            - A[0, 2] * (A[1, 3] * A[4, 5] - A[1, 4] * A[3, 5] + A[1, 5] * A[3, 4])
            + A[0, 3] * (A[1, 2] * A[4, 5] - A[1, 4] * A[2, 5] + A[1, 5] * A[2, 4])
            - A[0, 4] * (A[1, 2] * A[3, 5] - A[1, 3] * A[2, 5] + A[1, 5] * A[2, 3])
            + A[0, 5] * (A[1, 2] * A[3, 4] - A[1, 3] * A[2, 4] + A[1, 4] * A[2, 3])
        )

    def eval_iotaD_Omega_b1(z, use_lam=False):
        eps = 1e-6
        v0 = lam_b1(z) if use_lam else 1.0
        p0 = embed_b1(v0, z)
        D_vec = np.array([p0[0], 0.0, 0.0, 0.0, 0.0, p0[5], p0[6], p0[7]])
        vecs = [D_vec]
        for k in range(5):
            dz = np.zeros(5)
            dz[k] = eps
            vp = lam_b1(z + dz) if use_lam else 1.0
            vm = lam_b1(z - dz) if use_lam else 1.0
            vecs.append((embed_b1(vp, z + dz) - embed_b1(vm, z - dz)) / (2.0 * eps))
        Vmat = np.column_stack(vecs)  # 8 x 6
        A = Vmat.T @ J8 @ Vmat  # 6 x 6 skew-symmetric
        return pfaffian_6x6(A)

    z_test = np.array([0.4, 0.2, -0.3, 0.6, -0.4])
    mu_b1_1 = eval_iotaD_Omega_b1(z_test, use_lam=False)
    mu_b1_2 = eval_iotaD_Omega_b1(z_test, use_lam=True)
    lam_val = lam_b1(z_test)
    err_b1_gauge = abs(mu_b1_2 / mu_b1_1 - lam_val**3) / (lam_val**3)
    print(f"[1a] Non-constant gauge shift Bianchi I (d=3): mu_2/mu_1 = {mu_b1_2/mu_b1_1:.10f}, "
          f"lam^3 = {lam_val**3:.10f}, rel err = {err_b1_gauge:.3e}")
    assert err_b1_gauge < 1e-8

    # -------------------------------------------------------------------------
    # 1b. Constraint-surface focusing exponent d vs unconstrained (d+1) and (d+a)
    # -------------------------------------------------------------------------
    H1, H2 = 2.0, 1.0

    # (i) FLRW + 1 scalar (d = 1, a = 1)
    def flow_flrw1(phi0):
        pi0 = math.sqrt(6.0 * H1**2 - 2.0 * V(phi0))
        def rhs(t, y):
            phi, pi, H, N = y
            return [pi, -3.0 * H * pi - dV(phi), -0.5 * pi**2, H]
        def ev(t, y):
            return y[2] - H2
        ev.terminal = True
        ev.direction = -1
        sol = solve_ivp(rhs, [0, 50], [phi0, pi0, H1, 0.0], events=ev, rtol=1e-12, atol=1e-14)
        return sol.y_events[0][0]

    phi0 = 0.5
    eps = 1e-6
    y0 = flow_flrw1(phi0)
    yp = flow_flrw1(phi0 + eps)
    ym = flow_flrw1(phi0 - eps)
    jac1 = abs((yp[0] - ym[0]) / (2.0 * eps))
    pi0 = math.sqrt(6.0 * H1**2 - 2.0 * V(phi0))
    ratio_flrw1 = jac1 * abs(y0[1]) / pi0
    pred_flrw1 = math.exp(-3.0 * 1.0 * y0[3])
    err_flrw1 = abs(ratio_flrw1 - pred_flrw1) / pred_flrw1
    print(f"[1b] FLRW+1 scalar (d=1, a=1): ratio={ratio_flrw1:.10f}, exp(-3d*dN)={pred_flrw1:.10f}, "
          f"rel_err={err_flrw1:.2e} (d+1 would give {math.exp(-6*y0[3]):.6f})")
    assert err_flrw1 < 1e-8

    # (ii) FLRW + 2 scalars (d = 2, a = 1), V = 0.5 m1^2 phi1^2 + 0.5 m2^2 phi2^2 + Lam
    m1, m2 = 1.0, 1.3
    def V2(p1, p2):
        return 0.5 * m1**2 * p1**2 + 0.5 * m2**2 * p2**2 + Lam

    def flow_flrw2(z):
        p1, p2, pi2 = z
        pi1 = math.sqrt(6.0 * H1**2 - 2.0 * V2(p1, p2) - pi2**2)
        def rhs(t, y):
            q1, q2, v1, v2, H, N = y
            return [v1, v2, -3 * H * v1 - m1**2 * q1, -3 * H * v2 - m2**2 * q2, -0.5 * (v1**2 + v2**2), H]
        def ev(t, y):
            return y[4] - H2
        ev.terminal = True
        ev.direction = -1
        sol = solve_ivp(rhs, [0, 50], [p1, p2, pi1, pi2, H1, 0.0], events=ev, rtol=1e-12, atol=1e-14)
        yf = sol.y_events[0][0]
        return np.array([yf[0], yf[1], yf[3]]), yf[2], yf[5]

    z2_0 = np.array([0.4, -0.3, 0.5])
    zf2, pi1f2, dN2 = flow_flrw2(z2_0)
    pi10_2 = math.sqrt(6.0 * H1**2 - 2.0 * V2(z2_0[0], z2_0[1]) - z2_0[2]**2)
    J2 = np.zeros((3, 3))
    for k in range(3):
        dz = np.zeros(3); dz[k] = 1e-6
        zp, _, _ = flow_flrw2(z2_0 + dz)
        zm, _, _ = flow_flrw2(z2_0 - dz)
        J2[:, k] = (zp - zm) / 2e-6
    rho0_2 = (pi10_2**2 + z2_0[2]**2) / pi10_2
    rhof_2 = (pi1f2**2 + zf2[2]**2) / abs(pi1f2)
    ratio_flrw2 = abs(np.linalg.det(J2)) * rhof_2 / rho0_2
    pred_flrw2 = math.exp(-3.0 * 2.0 * dN2)
    err_flrw2 = abs(ratio_flrw2 - pred_flrw2) / pred_flrw2
    print(f"[1b] FLRW+2 scalars (d=2, a=1): ratio={ratio_flrw2:.10f}, exp(-3d*dN)={pred_flrw2:.10f}, "
          f"rel_err={err_flrw2:.2e}")
    assert err_flrw2 < 1e-8

    # (iii) Bianchi I + 1 scalar (d = 3, a = 1)
    def flow_b1(z):
        phi, px, py = z
        pphi = math.sqrt(6.0 * H1**2 - 2.0 * V(phi) - px**2 - py**2)
        def rhs(t, y):
            q, vq, vx, vy, H, N = y
            return [vq, -3*H*vq - dV(q), -3*H*vx, -3*H*vy, -0.5*(vq**2 + vx**2 + vy**2), H]
        def ev(t, y):
            return y[4] - H2
        ev.terminal = True
        ev.direction = -1
        sol = solve_ivp(rhs, [0, 50], [phi, pphi, px, py, H1, 0.0], events=ev, rtol=1e-12, atol=1e-14)
        yf = sol.y_events[0][0]
        return np.array([yf[0], yf[2], yf[3]]), yf[1], yf[5]

    zb0 = np.array([0.4, 0.7, -0.5])
    zbf, pphif_b, dNb = flow_b1(zb0)
    pphi0_b = math.sqrt(6.0 * H1**2 - 2.0 * V(zb0[0]) - zb0[1]**2 - zb0[2]**2)
    Jb = np.zeros((3, 3))
    for k in range(3):
        dz = np.zeros(3); dz[k] = 1e-6
        zp, _, _ = flow_b1(zb0 + dz)
        zm, _, _ = flow_b1(zb0 - dz)
        Jb[:, k] = (zp - zm) / 2e-6
    rho0_b = (pphi0_b**2 + zb0[1]**2 + zb0[2]**2) / pphi0_b
    rhof_b = (pphif_b**2 + zbf[1]**2 + zbf[2]**2) / abs(pphif_b)
    ratio_b1 = abs(np.linalg.det(Jb)) * rhof_b / rho0_b
    pred_b1 = math.exp(-3.0 * 3.0 * dNb)
    err_b1 = abs(ratio_b1 - pred_b1) / pred_b1
    print(f"[1b] Bianchi I+1 scalar (d=3, a=1): ratio={ratio_b1:.10f}, exp(-9*dN)={pred_b1:.10f}, "
          f"rel_err={err_b1:.2e} (d+1=4 would give {math.exp(-12*dNb):.6f})")
    assert err_b1 < 1e-8

    # (iv) Degree a = -2 Kepler/N-body contact model (d = 1, a = -2):
    #      H^c = (1/8) S^2 + (1/2) P^2 - C(th) = 0, R(H^c) = S/4.
    def C_kep(th):
        return 1.0 + 0.3 * math.cos(th)

    def dC_kep(th):
        return -0.3 * math.sin(th)

    def flow_kep(th0, S1=0.0, S2=1.0):
        P0 = math.sqrt(2.0 * C_kep(th0) - 0.25 * S1**2)
        def rhs(tau, y):
            th, P, S, u = y
            return [P, dC_kep(th) - 0.25 * S * P, P**2, 0.25 * S]
        def ev(tau, y):
            return y[2] - S2
        ev.terminal = True
        ev.direction = 1
        sol = solve_ivp(rhs, [0, 20], [th0, P0, S1, 0.0], events=ev, rtol=1e-13, atol=1e-14)
        return sol.y_events[0][0]

    th0 = 0.7
    yk0 = flow_kep(th0)
    ykp = flow_kep(th0 + eps)
    ykm = flow_kep(th0 - eps)
    jack = abs((ykp[0] - ykm[0]) / (2.0 * eps))
    Pk0 = math.sqrt(2.0 * C_kep(th0))
    ratio_kep = jack * yk0[1] / Pk0
    pred_kep_d = math.exp(-1.0 * yk0[3])
    pred_kep_d1 = math.exp(-2.0 * yk0[3])
    pred_kep_da = math.exp(+1.0 * yk0[3])
    err_kep = abs(ratio_kep - pred_kep_d) / pred_kep_d
    print(f"[1b] Kepler/N-body analog (d=1, a=-2): ratio={ratio_kep:.10f}, exp(-d*du)={pred_kep_d:.10f}, "
          f"rel_err={err_kep:.2e} (d+1={pred_kep_d1:.6f}, d+a={pred_kep_da:.6f})")
    assert err_kep < 1e-9
    assert abs(ratio_kep - pred_kep_d1) / ratio_kep > 0.05
    assert abs(ratio_kep - pred_kep_da) / ratio_kep > 0.10

    # -------------------------------------------------------------------------
    # 1c. N-body 1-parameter scale-gauge family G_theta: r ||p||^theta = 1
    #     Verify on H=0, p_r=0 that (2 r C)^{d/2} = (2C)^{d (1-theta)/(2-theta)}
    # -------------------------------------------------------------------------
    N_test = 3
    d_sphere = 3 * N_test - 1
    C_val = 7.25
    for theta in [-1.0, 0.0, 0.5, 1.0, 1.5]:
        # Solve r * (sqrt(2 C / r))^theta = 1 => r = (2C)^(-theta / (2 - theta))
        r_theta = (2.0 * C_val) ** (-theta / (2.0 - theta))
        p_norm = math.sqrt(2.0 * C_val / r_theta)
        assert abs(r_theta * (p_norm ** theta) - 1.0) < 1e-14
        P_shape = r_theta * p_norm
        weight_direct = P_shape ** d_sphere
        weight_formula = (2.0 * C_val) ** (d_sphere * (1.0 - theta) / (2.0 - theta))
        assert abs(weight_direct - weight_formula) / weight_formula < 1e-13
    print(f"[1c] N-body 1-parameter gauge family G_theta (theta in [-1, 1.5]): exact identity verified to <1e-13")


# =============================================================================
# THEOREM 2: N-Body Janus-Surface Three-Regime Phase Diagram & Collapse
# =============================================================================
def sample_truncated_williamson(rng, size, eps):
    """Exact inverse-CDF sampling from the Williamson distribution truncated to [eps, 2]."""
    F_min = eps**3 - (9.0 / 16.0) * eps**4 + (1.0 / 32.0) * eps**6
    U = F_min + (1.0 - F_min) * rng.random(size=size)
    u = np.clip(U ** (1.0 / 3.0), eps, 2.0)
    for _ in range(8):
        Fu = u**3 - (9.0 / 16.0) * u**4 + (1.0 / 32.0) * u**6
        fu = 3.0 * u**2 - (9.0 / 4.0) * u**3 + (3.0 / 16.0) * u**5
        u = np.clip(u - (Fu - U) / np.maximum(fu, 1e-15), eps, 2.0)
    return u


def run_indep_williamson_mcmc(N, eps, n_steps=90000, seed=11):
    """Exact Metropolis-Hastings on Gryb's independent-pair truncated Williamson surrogate."""
    rng = np.random.default_rng(seed)
    n_pairs = N * (N - 1) // 2
    beta_exp = 0.5 * (3 * N - 1)
    C_0 = n_pairs * 1.2
    u = sample_truncated_williamson(rng, n_pairs, eps)
    S_inv = float(np.sum(1.0 / u))

    def log_fW(v):
        return math.log(3.0 * v**2 - 2.25 * v**3 + (3.0 / 16.0) * v**5)

    vals = []
    for step in range(n_steps):
        a = int(rng.integers(n_pairs))
        ua = float(u[a])
        if step % 2 == 0:
            unew = float(sample_truncated_williamson(rng, 1, eps)[0])
            S_new = S_inv - 1.0 / ua + 1.0 / unew
            if math.log(rng.random()) < beta_exp * math.log(S_new / S_inv):
                u[a] = unew
                S_inv = S_new
        else:
            unew = ua * math.exp(rng.normal(scale=0.6))
            if eps <= unew <= 2.0:
                S_new = S_inv - 1.0 / ua + 1.0 / unew
                log_acc = (log_fW(unew) - log_fW(ua)) + math.log(unew / ua) + beta_exp * math.log(S_new / S_inv)
                if math.log(rng.random()) < log_acc:
                    u[a] = unew
                    S_inv = S_new
        if step >= n_steps // 2 and step % 40 == 0:
            vals.append(S_inv / C_0)
    return float(np.mean(vals)), float(np.median(vals)), float(np.max(vals))


def run_true_sphere_mcmc(N, eps, n_steps=100000, seed=42, init="uniform"):
    """
    Exact detailed-balance Metropolis-Hastings for Gryb's I=1 contact measure on S^{3N-1}.
    Uses exact Gaussian representation: X ~ N(0, I_{3N}) => X/||X|| ~ Unif(S^{3N-1}),
    so target density pi(X) proportional to exp(-||X||^2/2) * C(X/||X||)^{(3N-1)/2} * 1_{min r_ij >= r_c}
    with fixed symmetric multi-scale single-particle Gaussian steps (O(N) per step).
    """
    rng = np.random.default_rng(seed)
    R_N = math.sqrt(5.0 / (3.0 * N))
    r_c = eps * R_N
    beta_exp = 0.5 * (3 * N - 1)
    C_unif = 0.5 * math.sqrt(3.0 / math.pi) * (N ** 2.5)

    if init == "uniform":
        while True:
            x = rng.normal(size=(N, 3))
            norm2 = float(np.sum(x * x))
            norm = math.sqrt(norm2)
            diff = x[:, None, :] - x[None, :, :]
            dist = np.sqrt(np.sum(diff * diff, axis=-1))
            np.fill_diagonal(dist, np.inf)
            if float(np.min(dist)) / norm >= r_c:
                break
    else:
        while True:
            x = rng.normal(size=(N, 3))
            s_core = eps * math.sqrt(5.0) * 1.6
            octa = np.array([
                [1, 0, 0], [-1, 0, 0], [0, 1, 0],
                [0, -1, 0], [0, 0, 1], [0, 0, -1]
            ], dtype=float) * s_core
            x[:6] = octa
            norm2 = float(np.sum(x * x))
            norm = math.sqrt(norm2)
            diff = x[:, None, :] - x[None, :, :]
            dist = np.sqrt(np.sum(diff * diff, axis=-1))
            np.fill_diagonal(dist, np.inf)
            if float(np.min(dist)) / norm >= r_c:
                break

    inv_d = 1.0 / dist
    sum_inv = 0.5 * float(np.sum(inv_d))
    logp = -0.5 * norm2 + beta_exp * math.log(norm * sum_inv)

    base_scale = eps * math.sqrt(5.0)
    scales = np.clip(np.array([0.4 * base_scale, 2.0 * base_scale, 10.0 * base_scale, 0.05, 0.25, 1.0]), 1e-7, 2.0)
    idxs = rng.integers(0, N, size=n_steps)
    sc_idx = rng.integers(0, len(scales), size=n_steps)
    dxs = rng.normal(size=(n_steps, 3)) * scales[sc_idx, None]
    u_rand = np.log(rng.random(size=n_steps))

    acc = 0
    vals = []
    for step in range(n_steps):
        i = int(idxs[step])
        xi_old = x[i]
        xi_new = xi_old + dxs[step]
        norm2_new = norm2 - float(np.dot(xi_old, xi_old)) + float(np.dot(xi_new, xi_new))
        norm_new = math.sqrt(norm2_new)
        d_new = np.linalg.norm(x - xi_new, axis=1)
        d_new[i] = np.inf
        if float(np.min(d_new)) < r_c * norm_new:
            continue
        if norm_new > norm:
            old_row = dist[i].copy()
            dist[i, :] = np.inf
            dist[:, i] = np.inf
            min_other = float(np.min(dist))
            dist[i, :] = old_row
            dist[:, i] = old_row
            if min_other < r_c * norm_new:
                continue
        inv_new = 1.0 / d_new
        sum_inv_new = sum_inv - float(np.sum(inv_d[i])) + float(np.sum(inv_new))
        logp_new = -0.5 * norm2_new + beta_exp * math.log(norm_new * sum_inv_new)
        if u_rand[step] < logp_new - logp:
            x[i] = xi_new
            norm2 = norm2_new
            norm = norm_new
            dist[i, :] = d_new
            dist[:, i] = d_new
            inv_d[i, :] = inv_new
            inv_d[:, i] = inv_new
            sum_inv = sum_inv_new
            logp = logp_new
            acc += 1
        if step >= n_steps // 2 and step % 40 == 0:
            vals.append((norm * sum_inv) / C_unif)

    # Connected component size of tight cluster (edges < 5 r_c)
    d_norm = dist / norm
    adj = d_norm < 5.0 * r_c
    visited = np.zeros(N, dtype=bool)
    max_comp = 0
    for start in range(N):
        if not visited[start]:
            stack = [start]
            visited[start] = True
            sz = 0
            while stack:
                u = stack.pop()
                sz += 1
                for v in np.where(adj[u])[0]:
                    if not visited[v]:
                        visited[v] = True
                        stack.append(int(v))
            max_comp = max(max_comp, sz)
    return acc / n_steps, float(np.mean(vals)), float(np.median(vals)), float(np.max(vals)), max_comp


def verify_theorem_2() -> None:
    section("THEOREM 2: N-Body Janus-Surface Phase Diagram & Dilute Gravithermal Collapse")
    rng = np.random.default_rng(2026)

    # -------------------------------------------------------------------------
    # 2a. Uncutoff binary-collision divergence threshold p_exp >= 3 (d >= 6 for theta=0)
    #     Near binary collision (r_12 = delta -> 0), local integral is int_eps^0.2 delta^{2 - p_exp} d(delta)
    # -------------------------------------------------------------------------
    for label, d in [("S^5 (N=2)", 5), ("S^8 (N=3)", 8), ("Shape space S (N=4)", 5), ("Shape space S (N=5)", 8)]:
        p_exp = 0.5 * d
        I_1 = quad(lambda r: r ** (2.0 - p_exp), 1e-4, 0.2)[0]
        I_2 = quad(lambda r: r ** (2.0 - p_exp), 1e-6, 0.2)[0]
        if p_exp < 3.0:
            # Convergent: I_2 / I_1 -> 1
            assert abs(I_2 - I_1) / I_2 < 0.05
            status = "CONVERGENT"
        else:
            # Divergent as eps^{-(p_exp - 3)}: ratio should match 100^{p_exp - 3}
            expected_ratio = 100.0 ** (p_exp - 3.0)
            assert abs((I_2 / I_1) / expected_ratio - 1.0) < 0.05
            status = f"DIVERGENT (ratio={I_2/I_1:.1f} vs {expected_ratio:.1f})"
        print(f"[2a] {label:22s} (d={d}, p_exp={p_exp:.1f}): {status}")

    # -------------------------------------------------------------------------
    # 2b. Exact rearrangement packing bound eps < eps_pack(N) = 2/sqrt(N^{2/3}-1)
    #     and universal complexity ceiling C(q) <= C_ceil(N, eps) = 3 N (N^{2/3}-1)/(2 eps R_N)
    # -------------------------------------------------------------------------
    for N in [10, 20, 50, 100]:
        eps_pack = 2.0 / math.sqrt(N ** (2.0 / 3.0) - 1.0)
        R_N = math.sqrt(5.0 / (3.0 * N))
        # Generate random configurations + tightly packed cubic-lattice core-halo configurations
        for trial in range(30):
            if trial < 15:
                q = rng.normal(size=(N, 3))
            else:
                # Tight cubic lattice centered at origin
                side = int(math.ceil(N ** (1.0 / 3.0)))
                grid = np.array([[i, j, k] for i in range(side) for j in range(side) for k in range(side)], dtype=float)
                grid = grid[:N] - np.mean(grid[:N], axis=0)
                q = grid + rng.normal(scale=0.05, size=(N, 3))
            q /= np.linalg.norm(q)
            diff = q[:, None, :] - q[None, :, :]
            dist = np.sqrt(np.sum(diff * diff, axis=-1))
            np.fill_diagonal(dist, np.inf)
            r_min = float(np.min(dist))
            eps_obs = r_min / R_N
            C_obs = 0.5 * float(np.sum(1.0 / dist))
            C_ceil = 3.0 * N * (N ** (2.0 / 3.0) - 1.0) / (2.0 * r_min)
            assert eps_obs < eps_pack, f"Packing bound violated at N={N}!"
            assert C_obs <= C_ceil * (1.0 + 1e-12), f"Complexity ceiling violated at N={N}!"
    # Check Gryb's window eps = N^{-p} for p in (0, 1/3):
    for p in [0.1, 0.2, 0.3]:
        # N^{-2p} >= 4 / (N^{2/3} - 1) <=> N^{2/3 - 2p} >= 4 + N^{-2p}; taking 5.0 ensures strict violation
        N_empty = int(math.ceil(5.0 ** (1.0 / (2.0 / 3.0 - 2.0 * p)))) + 10
        eps_g = N_empty ** (-p)
        eps_p = 2.0 / math.sqrt(N_empty ** (2.0 / 3.0) - 1.0)
        assert eps_g > eps_p
    print("[2b] Exact rearrangement packing bound eps_pack(N) & universal shell ceiling C_ceil verified across N=10..100")

    # -------------------------------------------------------------------------
    # 2c. Non-asymptotic collapse proof audit + Bartlett-Wishart c_rot(N) check
    # -------------------------------------------------------------------------
    amgm = 1.5 ** 1.5
    for N in [5, 8, 20, 50]:
        log_ub = (
            -1.5 * math.log(2.0)
            + (gammaln((3 * N - 3) / 2.0) - gammaln((3 * N - 6) / 2.0))
            + sum(gammaln((N - j - 1) / 2.0) - gammaln((N - j) / 2.0) for j in [1, 2, 3])
        )
        bartlett_ub = math.exp(log_ub)
        c_rot_lb = amgm / bartlett_ub
        # Independent Wishart Monte Carlo verification
        Z = rng.normal(size=(20000, N - 1, 3))
        S = np.einsum("nij,nik->njk", Z, Z)
        trS = np.trace(S, axis1=1, axis2=2)
        I_hat = np.eye(3)[None, :, :] - S / trS[:, None, None]
        detI = np.linalg.det(I_hat)
        assert np.all(detI <= 8.0 / 27.0 + 1e-12)
        mc_val = float(np.mean(detI ** (-0.5)))
        assert amgm <= mc_val * 1.01 and mc_val <= bartlett_ub * 1.01
        if N in (8, 50):
            print(f"[2c] Shape space N={N:2d}: AM-GM={amgm:.4f} <= MC E[det(I)^(-1/2)]={mc_val:.4f} "
                  f"<= Bartlett UB={bartlett_ub:.4f} (rigorous c_rot >= {c_rot_lb:.4f})")

    # Audit explicit sequential core-halo construction at N=20, phi=1e-5 <= 2^{-15}
    N_aud = 20
    alpha_aud = 0.2
    k_aud = int(math.floor(alpha_aud * N_aud))
    m_aud = N_aud - k_aud
    phi_aud = 1e-5
    eps_aud = (phi_aud / N_aud) ** (1.0 / 3.0)
    R_aud = math.sqrt(5.0 / (3.0 * N_aud))
    rc_aud = eps_aud * R_aud
    a_aud = 4.0 * (k_aud ** (1.0 / 3.0)) * rc_aud
    C_unif_aud = 0.5 * math.sqrt(3.0 / math.pi) * (N_aud ** 2.5)
    c3_aud = (math.sqrt(math.pi) / (32.0 * math.sqrt(3.0))) * ((k_aud / N_aud) ** (2.0 / 3.0)) * (k_aud / N_aud - 1.0 / N_aud)

    for _ in range(150):
        pts = []
        while len(pts) < k_aud:
            u = rng.normal(size=3); u /= np.linalg.norm(u)
            p = u * (a_aud * (rng.random() ** (1.0 / 3.0)))
            if all(np.linalg.norm(p - q) >= 2.0 * rc_aud for q in pts):
                pts.append(p)
        for _pair in range(m_aud // 2):
            while True:
                u = rng.normal(size=3); u /= np.linalg.norm(u)
                rad = R_aud * (((5.0 / 8.0) ** 3 + ((7.0 / 8.0) ** 3 - (5.0 / 8.0) ** 3) * rng.random()) ** (1.0 / 3.0))
                p1 = u * rad
                if all(np.linalg.norm(p1 - q) >= 2.0 * rc_aud for q in pts):
                    break
            pts.append(p1)
            while True:
                u = rng.normal(size=3); u /= np.linalg.norm(u)
                p2 = -p1 + u * ((R_aud / 8.0) * (rng.random() ** (1.0 / 3.0)))
                if all(np.linalg.norm(p2 - q) >= 2.0 * rc_aud for q in pts):
                    break
            pts.append(p2)
        X = np.array(pts)
        Y = X - np.mean(X, axis=0, keepdims=True)
        normY2 = float(np.sum(Y * Y))
        assert 5.0 / 48.0 <= normY2 <= 5.0 / 3.0
        qhat = Y / math.sqrt(normY2)
        diff = qhat[:, None, :] - qhat[None, :, :]
        dist = np.sqrt(np.sum(diff * diff, axis=-1))
        np.fill_diagonal(dist, np.inf)
        assert float(np.min(dist)) >= rc_aud
        C_val = 0.5 * float(np.sum(1.0 / dist))
        assert C_val >= c3_aud * (phi_aud ** (-1.0 / 3.0)) * C_unif_aud

    # Evaluate the exact rigorous non-asymptotic log probability bound for theta in {-1, 0, 0.5, 0.9}
    c_gauss = (5.0 * math.sqrt(5.0) / (3.0 * math.sqrt(2.0 * math.pi))) * math.exp(-2.5)
    c1 = (7.0 / 8.0) * c_gauss
    c2 = (7.0 / 8.0) * (2.0 ** (-9)) * c_gauss
    delta = 0.1
    for theta in [-1.0, 0.0, 0.5, 0.9]:
        beta = 3.0 * (1.0 - theta) / (2.0 - theta)
        alpha = 0.5 * min(0.5, (1.0 / 3.0 - delta) * beta)
        gamma_rate = (1.0 / 3.0 - delta) * beta - alpha
        N_big = 10000
        k_big = int(math.floor(alpha * N_big))
        m_big = N_big - k_big
        d_s = 3 * N_big - 7
        p_exp = d_s * (1.0 - theta) / (2.0 - theta)
        c3_b = (math.sqrt(math.pi) / (32.0 * math.sqrt(3.0))) * ((k_big / N_big) ** (2.0 / 3.0)) * (k_big / N_big - 1.0 / N_big)
        K_const = (
            (p_exp / N_big) * math.log(1.0 / c3_b)
            - (k_big / N_big) * math.log(64.0 * c1 * (k_big / N_big))
            - (m_big / N_big) * math.log(c2)
        )
        # Test well inside the dilute regime ln(phi^{-1}) = 2 * K_const / gamma_rate + 50
        ln_phi_inv = 2.0 * K_const / gamma_rate + 50.0
        ln_bound = (
            p_exp * math.log(1.0 / c3_b)
            - ((1.0 / 3.0 - delta) * p_exp - k_big) * ln_phi_inv
            - k_big * math.log(64.0 * c1 * (k_big / N_big))
            - m_big * math.log(c2)
        )
        print(f"[2c] Rigorous bound theta={theta:+.1f} (beta={beta:.3f}): gamma={gamma_rate:.4f}, "
              f"K={K_const:.2f}, at ln(1/phi)={ln_phi_inv:.1f} => ln P <= {ln_bound:.1f}")
        assert ln_bound < -1e5, f"Collapse bound failed for theta={theta}"
    print("[2c] Non-asymptotic sequential construction (150 draws) & rigorous collapse bounds verified for theta in [-1, 0.9]")

    # -------------------------------------------------------------------------
    # 2d. Saddle-point first-order transition & exact S^{3N-1} MCMC vs Gryb's surrogate
    # -------------------------------------------------------------------------
    c_geom = math.log(4.0 * math.pi / 3.0) + 1.5 * math.log(5.0 / (2.0 * math.pi * math.e))

    def f_saddle(alpha, phi, beta=1.5, c_pack=1.5):
        eta = c_pack * ((alpha * phi) ** (1.0 / 3.0))
        if alpha <= 1e-12 or alpha >= 0.95 or eta >= 1.0:
            return 0.0
        C_ratio = (1.0 - alpha) ** 2 + 2.0 * alpha * (1.0 - alpha) + (alpha ** 2) / eta
        H_bin = -alpha * math.log(alpha) - (1.0 - alpha) * math.log(1.0 - alpha)
        S_tot = H_bin + alpha * (c_geom + 3.0 * math.log(eta)) - 1.5 * (1.0 - alpha) * math.log(1.0 - alpha)
        return beta * math.log(C_ratio) + S_tot

    lo, hi = -20.0, -1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        res = minimize_scalar(lambda a: -f_saddle(a, 10.0 ** mid), bounds=(1e-4, 0.8), method="bounded")
        if -res.fun > 0.0:
            lo = mid
        else:
            hi = mid
    phi_c = 10.0 ** (0.5 * (lo + hi))
    res_c = minimize_scalar(lambda a: -f_saddle(a, phi_c), bounds=(1e-4, 0.8), method="bounded")
    print(f"[2d] Saddle-point first-order collapse transition (c_pack=1.5): phi_c = {phi_c:.3e}, jump alpha* = {res_c.x:.4f}")
    assert 1e-6 < phi_c < 1e-4 and 0.15 < res_c.x < 0.22

    # Sweep eps at N=20 on true S^{3N-1} (including Gryb's exact eps = 20^{-1/2} = 0.2236)
    print("[2d] Exact S^{3N-1} MCMC sweep at N=20 (Gryb's I=1 measure):")
    means_n20 = {}
    for eps in [20.0 ** (-0.5), 0.05, 0.01, 1e-3, 1e-4]:
        acc, cmean, cmed, cmax, kcomp = run_true_sphere_mcmc(N=20, eps=eps, n_steps=80000, seed=42)
        means_n20[eps] = cmean
        print(f"     eps={eps:.4f} (phi={20*eps**3:.2e}): acc={acc:.3f}, mean C/C_unif={cmean:.3f}, "
              f"med={cmed:.3f}, max={cmax:.3f}, max_cluster(<5rc)={kcomp}")
    assert means_n20[20.0 ** (-0.5)] < 1.25  # smooth ONLY in non-dilute jammed regime
    assert means_n20[1e-3] > 3.5             # strong collapse in dilute regime (>4x uniform)
    assert means_n20[1e-4] > 20.0

    # Head-to-head comparison at N=30, eps=0.005 (phi = 3.75e-6) and eps=0.002 (phi = 2.4e-7):
    # True S^{3N-1} MCMC (uniform start AND core start) vs Gryb's independent-pair Williamson MCMC
    print("[2d] Head-to-head comparison at N=30 (True S^{3N-1} vs Gryb independent-pair Williamson):")
    for eps in [0.005, 0.002]:
        phi = 30.0 * eps**3
        iw_mean, iw_med, _ = run_indep_williamson_mcmc(N=30, eps=eps, n_steps=90000, seed=11)
        _, s_mean_u, s_med_u, _, comp_u = run_true_sphere_mcmc(N=30, eps=eps, n_steps=120000, seed=11, init="uniform")
        _, s_mean_c, s_med_c, _, comp_c = run_true_sphere_mcmc(N=30, eps=eps, n_steps=120000, seed=11, init="core")
        print(f"     eps={eps:.4f} (phi={phi:.2e}): Indep-Williamson mean={iw_mean:.3f} | "
              f"True S^{{89}} unif-start mean={s_mean_u:.3f} (cluster={comp_u}) | "
              f"core-start mean={s_mean_c:.3f} (cluster={comp_c})")
        assert s_mean_c > 2.0 * iw_mean
        assert comp_c >= 4
        if eps == 0.005:
            # Even from uniform random start, true S^{89} spontaneously nucleates a multi-particle core
            assert s_mean_u > 2.0 * iw_mean and comp_u >= 4


# =============================================================================
# THEOREM 3: Bianchi I/IX Contact Measure & Smoothness-Redshift Anti-Alignment
# =============================================================================
def verify_theorem_3() -> None:
    section("THEOREM 3: Bianchi I/IX Contact Measure & Smoothness-Redshift Anti-Alignment")
    rng = np.random.default_rng(312)

    # -------------------------------------------------------------------------
    # 3a. Exact conditional kinetic-shear law P(u|phi) = 1/(2 sqrt(1-u)),
    #     Hoffmann-Sloan Bianchi IX quiescence cap (1 - sqrt(3)/2) & sharp triangle (1/4),
    #     and exact monomial marginal shear laws P_q(s) and E_q[s] = 10q / (3(5q+2))
    # -------------------------------------------------------------------------
    eu_num = quad(lambda u: u / (2.0 * math.sqrt(1.0 - u)), 0.0, 1.0)[0]
    assert abs(eu_num - 2.0 / 3.0) < 1e-12
    p_cap_num = quad(lambda u: 1.0 / (2.0 * math.sqrt(1.0 - u)), 0.0, 0.25)[0]
    p_cap_exact = 1.0 - math.sqrt(3.0) / 2.0
    assert abs(p_cap_num - p_cap_exact) < 1e-13

    # Exact sharp Bianchi IX quiescence triangle from Hoffmann-Sloan (2405.21008 eq. 978-980, 1167)
    def M_alpha(a):
        return max(
            (2.0 / math.sqrt(3.0)) * math.sin(a) + 2.0 * math.cos(a),
            (2.0 / math.sqrt(3.0)) * math.sin(a) - 2.0 * math.cos(a),
            -(1.0 / math.sqrt(3.0)) * math.sin(a) + math.cos(a),
            -(1.0 / math.sqrt(3.0)) * math.sin(a) - math.cos(a),
            -(4.0 / math.sqrt(3.0)) * math.sin(a),
            (2.0 / math.sqrt(3.0)) * math.sin(a),
        )

    def sharp_integrand(a):
        umax = min(1.0, (2.0 / (math.sqrt(3.0) * M_alpha(a))) ** 2)
        return (1.0 - math.sqrt(1.0 - umax)) / (2.0 * math.pi)

    p_sharp_num = quad(sharp_integrand, 0.0, 2.0 * math.pi, epsabs=1e-13, epsrel=1e-13)[0]
    print(f"[3a] Universal E[u|phi] = {eu_num:.12f} (exact 2/3)")
    print(f"[3a] Bianchi IX quiescence: uniform cap sin(gamma)<1/2 = {p_cap_num:.12f} (exact 1-sqrt(3)/2={p_cap_exact:.12f})")
    print(f"[3a] Bianchi IX quiescence: sharp triangle (p_i > 0)   = {p_sharp_num:.12f} (exact 1/4 = 0.25)")
    assert abs(p_sharp_num - 0.25) < 1e-12

    # Verify monomial marginal shear laws P_q(s) for q in {1, 2, 4, 6} by direct quadrature + MC
    for q in [1.0, 2.0, 4.0, 6.0]:
        def P_unnorm(s):
            phimax = (1.0 - s) ** (1.0 / q)
            return quad(lambda phi: (1.0 - phi**q) / math.sqrt(max(1e-30, 1.0 - s - phi**q)),
                        0.0, phimax, epsabs=1e-11, epsrel=1e-11)[0]

        Z_num = quad(P_unnorm, 0.0, 1.0, epsabs=1e-10, epsrel=1e-10)[0]
        def P_ana(s):
            return ((3.0 * q + 2.0) / (6.0 * q**2)) * ((1.0 - s) ** (1.0 / q - 0.5)) * (q + 2.0 * s)

        max_pdf_err = max(abs(P_unnorm(s) / Z_num - P_ana(s)) for s in [0.15, 0.5, 0.85])
        Es_num = quad(lambda s: s * P_ana(s), 0.0, 1.0, epsabs=1e-11, epsrel=1e-11)[0]
        Es_exact = 10.0 * q / (3.0 * (5.0 * q + 2.0))
        assert max_pdf_err < 1e-10
        assert abs(Es_num - Es_exact) < 1e-12
        print(f"[3a] Monomial V ~ |phi|^{q:.0f}: max |P_num - P_ana| = {max_pdf_err:.2e}, "
              f"E[s] = {Es_num:.10f} (exact {Es_exact:.10f})")

    # Direct 3D Monte Carlo check of Bianchi I contact measure for V = 0.5 m^2 phi^2 + Lambda
    # Sample (phi, p_x, p_y) uniformly in the compact ellipsoid p_x^2 + p_y^2 + m^2 phi^2 <= 2 E_0
    # and reweight by (2 K(phi)) / sqrt(2 K(phi) - p_x^2 - p_y^2).
    H_s = 2.0
    Lam_s = 0.3
    E0 = 3.0 * H_s**2 - Lam_s
    f_lam = 1.0 - Lam_s / (3.0 * H_s**2)
    # Sample cleanly by exact change of variables: phi = sqrt(2 E0) * r * cos(th), p_sigma = sqrt(2 E0) * r * sin(th)
    # Even better: exact importance sampling using (phi, u, psi) where phi ~ Unif[-phi_max, phi_max], v = sqrt(1-u) ~ Unif[0, 1]!
    # Since mu^c = (2 K(phi))^{3/2} dv dpsi dphi, weighting by (K(phi)/E0)^{3/2} has bounded weight in [0, 1] (ESS > 60%)!
    n_mc = 200000
    phi_mc = rng.uniform(-1.0, 1.0, size=n_mc)  # normalized phi / phi_max
    v_mc = rng.uniform(0.0, 1.0, size=n_mc)     # v = sqrt(1 - u)
    psi_mc = rng.uniform(0.0, 2.0 * math.pi, size=n_mc)
    K_rel = 1.0 - phi_mc**2
    w_mc = K_rel ** 1.5
    w_mc /= np.sum(w_mc)
    u_mc = 1.0 - v_mc**2
    s_mc = K_rel * u_mc
    Sig2_mc = f_lam * s_mc
    Sig_mc = np.sqrt(Sig2_mc)
    C2_H4_mc = 48.0 * Sig2_mc * (1.0 + 2.0 * Sig_mc * np.cos(3.0 * psi_mc) + Sig2_mc)

    Es_mc = float(np.sum(w_mc * s_mc))
    EC2_mc = float(np.sum(w_mc * C2_H4_mc))
    EC2_exact = (8.0 / 3.0) * f_lam * (10.0 + 7.0 * f_lam)
    print(f"[3a] Bianchi I quadratic MC (200k): E[s]={Es_mc:.5f} (exact {5/9:.5f}), "
          f"E[C^2/H^4]={EC2_mc:.4f} (exact {EC2_exact:.4f})")
    assert abs(Es_mc - 5.0 / 9.0) < 0.005
    assert abs(EC2_mc - EC2_exact) / EC2_exact < 0.01

    # -------------------------------------------------------------------------
    # 3b. Full 4D Bianchi I Weyl tensor C_{abcd} C^{abcd} verification & ODE anti-alignment
    # -------------------------------------------------------------------------
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    max_weyl_err = 0.0
    for _ in range(10):
        H = rng.uniform(0.5, 3.0)
        px, py = rng.normal(scale=0.5 * H, size=2)
        pphi = rng.normal(scale=0.5 * H)
        s = np.array([
            px / math.sqrt(6.0) + py / math.sqrt(2.0),
            px / math.sqrt(6.0) - py / math.sqrt(2.0),
            -2.0 * px / math.sqrt(6.0),
        ])
        Hdot = -0.5 * (px**2 + py**2 + pphi**2)
        Hi = H + s
        Hid = Hdot - 3.0 * H * s
        # Full 4x4x4x4 Riemann tensor in orthonormal tetrad
        R = np.zeros((4, 4, 4, 4))
        for i in range(1, 4):
            val = -(Hid[i - 1] + Hi[i - 1] ** 2)
            R[0, i, 0, i] = val
            R[i, 0, i, 0] = val
            R[0, i, i, 0] = -val
            R[i, 0, 0, i] = -val
        for i in range(1, 4):
            for j in range(1, 4):
                if i != j:
                    val = Hi[i - 1] * Hi[j - 1]
                    R[i, j, i, j] = val
                    R[i, j, j, i] = -val
        Ric = np.einsum("ac,abcd->bd", eta, R)
        # Check isotropic spatial Ricci: R_11 = R_22 = R_33 = Hdot + 3 H^2
        assert np.max(np.abs(np.diag(Ric)[1:] - (Hdot + 3.0 * H**2))) < 1e-13
        Rsc = float(np.einsum("ab,ab->", eta, Ric))
        C = np.zeros((4, 4, 4, 4))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        C[a, b, c, d] = (
                            R[a, b, c, d]
                            - 0.5 * (eta[a, c] * Ric[b, d] - eta[a, d] * Ric[b, c]
                                     - eta[b, c] * Ric[a, d] + eta[b, d] * Ric[a, c])
                            + (Rsc / 6.0) * (eta[a, c] * eta[b, d] - eta[a, d] * eta[b, c])
                        )
        C_up = np.einsum("ae,bf,cg,dh,efgh->abcd", eta, eta, eta, eta, C)
        C2_full = float(np.einsum("abcd,abcd->", C, C_up))
        p_sig = math.hypot(px, py)
        psi = math.atan2(py, px)
        Sig = p_sig / (math.sqrt(6.0) * H)
        C2_formula = 48.0 * (H**4) * (Sig**2) * (1.0 + 2.0 * Sig * math.cos(3.0 * psi) + Sig**2)
        max_weyl_err = max(max_weyl_err, abs(C2_full - C2_formula) / max(1.0, C2_full))
    print(f"[3b] Full 4D Weyl tensor C_abcd C^abcd vs 48 H^4 Sigma^2 (1 + 2 Sigma cos 3psi + Sigma^2): "
          f"max rel err = {max_weyl_err:.2e}")
    assert max_weyl_err < 1e-13

    # Integrate Bianchi I + 0.5 m^2 phi^2 + Lambda backward toward Big Bang & forward toward de Sitter
    m_bi = 0.5
    Lam_bi = 0.75  # H_dS = sqrt(Lam/3) = 0.5
    H_dS = math.sqrt(Lam_bi / 3.0)
    H0 = 1.5
    phi0 = 0.6
    px0, py0 = 1.2, -0.8
    pphi0 = math.sqrt(6.0 * H0**2 - m_bi**2 * phi0**2 - 2.0 * Lam_bi - px0**2 - py0**2)

    def rhs_bi(t, y):
        phi, pphi, px, py, H, N = y
        return [pphi, -3 * H * pphi - m_bi**2 * phi, -3 * H * px, -3 * H * py,
                -0.5 * (pphi**2 + px**2 + py**2), H]

    y_init = [phi0, pphi0, px0, py0, H0, 0.0]
    sol_fwd = solve_ivp(rhs_bi, [0.0, 16.0], y_init, rtol=1e-12, atol=1e-16)
    # Integrate backward toward Big Bang until H reaches 50 (stop before singularity)
    def ev_bb(t, y):
        return y[4] - 50.0
    ev_bb.terminal = True
    sol_bwd = solve_ivp(rhs_bi, [0.0, -5.0], y_init, events=ev_bb, rtol=1e-12, atol=1e-16)

    def diag_state(y):
        phi, pphi, px, py, H, N = y
        p_sig = math.hypot(px, py)
        psi = math.atan2(py, px)
        Sig2 = (p_sig**2) / (6.0 * H**2)
        Sig = math.sqrt(Sig2)
        C2 = 48.0 * (H**4) * Sig2 * (1.0 + 2.0 * Sig * math.cos(3.0 * psi) + Sig2)
        # Compute exact Kretschmann scalar K_R = R_{abcd} R^{abcd} = 4 sum_i (H_i' + H_i^2)^2 + 4 sum_{i<j} (H_i H_j)^2
        s_vec = np.array([
            px / math.sqrt(6.0) + py / math.sqrt(2.0),
            px / math.sqrt(6.0) - py / math.sqrt(2.0),
            -2.0 * px / math.sqrt(6.0),
        ])
        Hdot = -0.5 * (pphi**2 + px**2 + py**2)
        Hi = H + s_vec
        Hid = Hdot - 3.0 * H * s_vec
        K_R = 4.0 * float(np.sum((Hid + Hi**2) ** 2)) + 4.0 * (
            (Hi[0] * Hi[1]) ** 2 + (Hi[1] * Hi[2]) ** 2 + (Hi[2] * Hi[0]) ** 2
        )
        return H, N, Sig2, C2, C2 / (H**4), C2 / K_R

    H_bb, N_bb, Sig2_bb, C2_bb, C2H4_bb, C2K_bb = diag_state(sol_bwd.y[:, -1])
    H_ds, N_ds, Sig2_ds, C2_ds, C2H4_ds, C2K_ds = diag_state(sol_fwd.y[:, -1])
    # Exact shear conservation check: p_sigma(t) * exp(3 N(t)) = const!
    psig_0 = math.hypot(px0, py0)
    psig_ds = math.hypot(sol_fwd.y[2, -1], sol_fwd.y[3, -1])
    shear_decay_err = abs(psig_ds * math.exp(3.0 * N_ds) - psig_0) / psig_0
    print(f"[3b] Bianchi I ODE anti-alignment (H_dS={H_dS:.2f}):")
    print(f"     Near Big Bang  (H={H_bb:5.1f}): Sigma^2={Sig2_bb:.4f}, C^2/H^4={C2H4_bb:.3f}, C^2/K_R={C2K_bb:.4f}, C^2={C2_bb:.3e}")
    print(f"     Near de Sitter (H={H_ds:5.4f}, dN={N_ds:.2f}): Sigma^2={Sig2_ds:.3e}, C^2/H^4={C2H4_ds:.3e}, C^2/K_R={C2K_ds:.3e}")
    print(f"     Exact shear conservation |p_sigma*e^(3N) - p_sigma0|/p_sigma0 = {shear_decay_err:.2e}")
    assert shear_decay_err < 1e-6
    assert Sig2_bb > 0.1 and C2H4_bb > 1.0 and C2K_bb > 0.05 and C2_bb > 1e6
    assert abs(H_ds - H_dS) < 1e-3 and Sig2_ds < 1e-18 and C2H4_ds < 1e-16 and C2K_ds < 1e-16


def main() -> None:
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL THEOREMS 1, 2, AND 3 VERIFIED SUCCESSFULLY in {elapsed:.2f}s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
