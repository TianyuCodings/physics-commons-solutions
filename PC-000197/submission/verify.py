#!/usr/bin/env python3
"""
Verification script for PC-197 (PC-000197), Revision Round 2:
Formation mechanism of loosely bound light nuclei in heavy-ion collisions.

Pure Python 3 + NumPy + SciPy; zero network calls; deterministic.
Verifies all four theoretical pillars, counterexamples, full 78-species canonical
evaluations, and experimental comparisons in SOLUTION.md and CHANGES.md:
  1. Theorem 1A & 1B:
     - Explicit verification of the reversed-Jensen counterexample on MT-III deuteron
       at R0 = 1.0 fm (exact quantum-Boltzmann optimum 0.1981 > old invalid 0.1540).
     - Exact Cauchy-Schwarz certified pure Hilbert-space overlap upper bounds f_rms(R0)
       valid in full 3D L^2(R^3) (and exact 6D Cauchy-Schwarz bounds for both factorized
       and arbitrarily entangled 3-body pnLambda droplets).
     - Exact AM-GM primal-dual certified quantum-Boltzmann upper bounds B_exact(R0, T_ch)
       for |<psi_B|Phi>|^2 <Phi|exp(-(H-E_B)/T_ch)|Phi>, extended to all partial waves l >= 1
       via positivity-preserving heat-kernel domination 0 < K_l <= K_0 (verified explicitly
       against l=1), plus exact variational minimum excitation energy dE_min(R0).
     - Exact Mehler-Wigner trace completeness identity closing the multi-state loophole.
  2. Theorem 2A & 2B:
     - Exact closed-form orthogonal-eigenstate 3->2 pion-catalyzed amplitude I(k, Q)
       with I(k, 0) = 0 identically (verified against direct radial quadrature).
     - Explicit demonstration that partial radial integrals oscillate strongly (square well
       at Q = 1.5 fm^-1: 2.186 inside 2.0 fm, 0.857 inside 5.0 fm, 1.170 inside 8.0 fm,
       0.860 inside 10.0 fm), confirming short-distance localization of partial amplitudes
       does NOT hold.
     - Exact Tan-contact small-source scaling law S_halo(R) = 2 sqrt(pi) gamma R erfcx(2 gamma R)
       and finite-size breakdown condition of Braaten-Ingles-Pickett (2025).
  3. Theorem 3A (Three-Sector Truncation), Full 78-Species Canonical Analysis, 3B & 3C:
     - Theorem 3A (explicitly labeled as the three-sector N(1,0), Y(1,-1), K(0,+1) truncation):
       exact rational Fourier-torus factorization check, binomial partial-sum / single sign-change
       check proving 1 < R3^3sec(V_c) < 3 for all V_c > 0 and all positive (n_N, n_Y, n_K), plus
       explicit non-monotonicity counterexample for arbitrary densities (n_Y >> n_N, n_K).
     - Full 78-species HRG 5-sector (N, Y, K, Xi, Omega) exact (B, S) canonical analysis:
       * Exact reproduction of BOTH reviewer counterexamples where 1 < R3 < 3 fails at
         unphysical densities: V_c*(n_N,n_Y,n_K,n_Xi,n_Om) = (0.01,1,0.01,1,0) -> R3 = 4.2524 > 3
         (pure (Y,Xi) limit -> 9) and (0.01,1,0.01,0,1) -> R3 = 0.5366 < 1 (exact negative
         degree-6 monomial -1/8 x_N x_Y^4 x_Om in Num - Den).
       * Exact small-V_c Taylor expansion showing O(V_c^0) (= 3) and O(V_c^1) slope are
         identically independent of n_Xi, n_Om, with exact closed-form O(V_c^2) shift Delta_c2,
         and exact large-V_c Gaussian susceptibility asymptote 1 + 2 chi_Bq/(V_c det chi) -> 1^+
         (matching full 3D (B,S,Q) identically at O(1/V_c) by isospin symmetry).
       * Full numerical scan across physical freeze-out temperatures T_ch in [140, 175] MeV
         (37 temperatures x 100 V_c in [1e-3, 1e4] fm^3 = 3,700 points) in exact 5-sector 2D (B,S)
         and across T_ch in [140, 175] MeV in full 78-species 3D (B,S,Q), establishing numerically
         that 1 < R3(V_c) < 3 and monotonic decrease hold at physical HRG densities.
     - Quantitative diagnosis of the three 2026 artifacts (ALICE 2604.07949, STAR 2607.28113,
       Andronic et al. 2610.01289) and exact 3D+6D full quantum Wigner evaluation reporting BOTH
       two-body Congleton (Q_L = 1.17 fm^-1) and three-body EFT (Q_L = 2.50 fm^-1) hypertriton
       variants against ALICE pp MB, pp HM, Pb-Pb and STAR isobar benchmarks.
  4. Theorem 4A, 4B, 4C, 4D:
     - 78-species PDG quantum HRG at T_ch = 156.5 MeV (predicting ALICE Nature 2025
       F_res^d = 1 - f_res^2 = 87.37%), exact isentropic PCE (156.5 -> 100 MeV), relativistic
       kinetic ODE from melted initial state T_m = 135 MeV (Tang et al. Dec 2026), and exact
       3-stage N_t*N_p/N_d^2 chronology diagnostic.
"""

from fractions import Fraction
from math import comb, factorial
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq, minimize, root
from scipy.sparse.linalg import eigsh
from scipy.special import erfcx, eval_genlaguerre, gammaln, ive, kn

HC = 197.3269804           # MeV * fm
HC_GEV = 0.1973269804      # GeV * fm
M_P = 938.272088           # MeV
M_N = 939.565420           # MeV
M_NUC = 0.5 * (M_P + M_N)  # 938.918754 MeV
M_LAM = 1115.683           # MeV
M_PI = 138.039             # MeV (isospin avg)
M_D = M_P + M_N - 2.224575          # 1875.6129 MeV
M_T = M_P + 2 * M_N - 8.481798      # 2808.9211 MeV
M_HE3 = 2 * M_P + M_N - 7.718043    # 2808.3916 MeV
M_HE4 = 2 * M_P + 2 * M_N - 28.29566  # 3727.3794 MeV
M_H3L = M_D + M_LAM - 0.148         # 2991.1479 MeV (B_Lambda = 0.148 MeV)
T_CH = 156.5               # MeV (Andronic et al. Nature 2018 / 2604.07564)


# ==============================================================================
# SECTION 1: THEOREM 1A (VALID COMPACT-DROPLET BOUNDS) & 1B (MEHLER-WIGNER)
# ==============================================================================
def solve_radial_ground_state(r, V, mu):
    """Solve s-wave radial Schrodinger equation [-hc^2/(2 mu) d^2/dr^2 + V(r)] u = E u."""
    dr = r[1] - r[0]
    kin = HC**2 / (2.0 * mu)
    diag = kin * 2.0 / dr**2 + V
    off = -kin / dr**2 * np.ones(len(r) - 1)
    evals, evecs = eigh_tridiagonal(diag, off, select="i", select_range=(0, 0))
    u = evecs[:, 0]
    if u[min(20, len(u) - 1)] < 0:
        u = -u
    u = u / np.sqrt(np.sum(u**2) * dr)
    return float(evals[0]), u


def tune_potential_depth(r, shape_fn, mu, B_target, V_lo=1.0, V_hi=300.0):
    """Tune potential depth V0 so s-wave ground-state energy equals -B_target."""
    def f(V0):
        E0, _ = solve_radial_ground_state(r, -V0 * shape_fn(r), mu)
        return E0 + B_target
    V0 = brentq(f, V_lo, V_hi, xtol=1e-7)
    E0, u = solve_radial_ground_state(r, -V0 * shape_fn(r), mu)
    return V0, E0, u


def max_overlap_rms_only(r, u_B, R0):
    """
    Exact Cauchy-Schwarz certified pure-overlap bound in full 3D L^2(R^3):
      f_rms(R0) = sup_{||Phi||=1, <r^2>_Phi <= R0^2} |<psi_B|Phi>|^2
                = inf_{lam >= 0} (1 + lam * R0^2) <psi_B | (1 + lam r^2)^(-1) | psi_B>.
    """
    dr = r[1] - r[0]
    p = (u_B**2) * dr
    p /= np.sum(p)
    r2 = r**2
    if np.sum(p * r2) <= R0**2:
        return 1.0
    def r2_diff(log_lam):
        lam = np.exp(log_lam)
        w = p / (1.0 + lam * r2)**2
        return float(np.sum(w * r2) / np.sum(w) - R0**2)
    ll = brentq(r2_diff, -14.0, 14.0, xtol=1e-10)
    lam = np.exp(ll)
    g1 = float(np.sum(p / (1.0 + lam * r2)))
    g2 = float(np.sum(p / (1.0 + lam * r2)**2))
    f_primal = g1**2 / g2
    f_dual = (1.0 + lam * R0**2) * g1
    assert abs(f_dual - f_primal) / f_dual < 1e-9, f"Overlap duality gap: {f_dual} vs {f_primal}"
    return float(f_dual)


def min_excitation_energy(r, V, mu, E_B, R0):
    """
    Exact variational lower bound on excitation energy in L^2(R^3):
      dE_min(R0) = inf_{||Phi||=1, <r^2>_Phi <= R0^2} (<Phi|H|Phi> - E_B)
                 = sup_{alpha >= 0} [ lambda_0(H - E_B + alpha r^2) - alpha R0^2 ].
    """
    dr = r[1] - r[0]
    kin = HC**2 / (2.0 * mu)
    diag0 = kin * 2.0 / dr**2 + V - E_B
    off = -kin / dr**2 * np.ones(len(r) - 1)
    r2 = r**2
    ev0, ec0 = eigh_tridiagonal(diag0, off, select="i", select_range=(0, 0))
    if np.sum(ec0[:, 0]**2 * r2) <= R0**2:
        return 0.0
    def r_diff(log_a):
        a = np.exp(log_a)
        _, ec = eigh_tridiagonal(diag0 + a * r2, off, select="i", select_range=(0, 0))
        return float(np.sum(ec[:, 0]**2 * r2) - R0**2)
    lo, hi = -12.0, 10.0
    while r_diff(hi) > 0:
        hi += 2.0
    la = brentq(r_diff, lo, hi, xtol=1e-8)
    a = np.exp(la)
    ev, ec = eigh_tridiagonal(diag0 + a * r2, off, select="i", select_range=(0, 0))
    dE_dual = float(ev[0] - a * R0**2)
    phi = ec[:, 0]
    dE_primal = float(phi @ (diag0 * phi) + 2.0 * np.sum(off * phi[:-1] * phi[1:]))
    assert abs(dE_dual - dE_primal) < 1e-4, f"dE_min gap: {dE_dual} vs {dE_primal}"
    return dE_dual


def build_boltzmann_operator(r, V, mu, T=T_CH, ell=0):
    """Build exact discrete radial Boltzmann operator W_l = exp(-(H_l - E_B)/T)."""
    dr = r[1] - r[0]
    kin = HC**2 / (2.0 * mu)
    diag = kin * 2.0 / dr**2 + V + kin * ell * (ell + 1) / (r**2)
    off = -kin / dr**2 * np.ones(len(r) - 1)
    evals, evecs = eigh_tridiagonal(diag, off)
    return evals, evecs


def exact_boltzmann_bound(r, psi, W, evals, evecs, R0, T=T_CH):
    """
    Certify exact global upper bound in L^2(R^3) (zero reversed inequalities!):
      B_exact(R0, T) = sup_{||Phi||=1, <r^2> <= R0^2} |<psi_B|Phi>|^2 <Phi|exp(-(H-E_B)/T)|Phi>
                     = inf_{tau>0, mu>=0} (1/4) [ lambda_max(tau P_B + (1/tau) W - mu r^2) + mu R0^2 ]^2.
    Because -H_0 is a Metzler matrix and the centrifugal barrier U_l >= 0 is nonnegative diagonal,
    Trotter positivity yields 0 < (W_l)_{ij} <= (W_0)_{ij} for all l >= 1, so the l = 0 block
    strictly dominates lambda_max over all of L^2(R^3).
    """
    r2 = r**2
    E_B = float(evals[0])
    if np.sum(psi**2 * r2) <= R0**2:
        return 1.0, 1.0, 1.0, 0.0, 1.0, float(np.sqrt(np.sum(psi**2 * r2))), 1.0, 0.0

    P_B = np.outer(psi, psi)
    cache = {"v0": psi.copy()}

    def eval_L_and_grad(x):
        tau = np.exp(x[0])
        mup = np.exp(x[1])
        A = tau * P_B + (1.0 / tau) * W
        A[np.diag_indices_from(A)] -= mup * r2
        vals, vecs = eigsh(A, k=1, which="LA", v0=cache["v0"], tol=1e-11)
        phi = vecs[:, 0]
        cache["v0"] = phi
        lmax = float(vals[0])
        a = float((psi @ phi)**2)
        b = float(phi @ (W @ phi))
        r2_exp = float(np.sum(phi**2 * r2))
        L = lmax + mup * R0**2
        g_log_tau = tau * (a - b / tau**2)
        g_log_mu = mup * (R0**2 - r2_exp)
        return L, np.array([g_log_tau, g_log_mu]), (a, b, r2_exp, phi, lmax)

    res = minimize(lambda x: eval_L_and_grad(x)[:2], x0=[0.3, -2.5], method="BFGS", jac=True,
                   options={"gtol": 1e-8, "maxiter": 100})
    L_opt, _, (a, b, r2_exp, phi, lmax) = eval_L_and_grad(res.x)
    B_dual = 0.25 * L_opt**2
    B_primal = a * b
    dE_opt = float(np.sum((evecs.T @ phi)**2 * (evals - E_B)))
    jensen_wt = float(np.exp(-dE_opt / T))
    # Verify top eigenvalue sits strictly above continuum essential spectrum (-inf, 0] of A_0(tau, mu)
    assert lmax > 0.0, f"Top eigenvalue not above continuum essential spectrum: {lmax}"
    # Verify Jensen in the CORRECT direction: <Phi|exp(-(H-E_B)/T)|Phi> >= exp(-(<Phi|H|Phi>-E_B)/T)
    assert b >= jensen_wt - 1e-10, f"Jensen check failed: {b} < {jensen_wt}"
    assert abs(B_dual - B_primal) / B_dual < 1e-5, f"AM-GM duality gap: {B_dual} vs {B_primal}"
    assert abs(np.sqrt(r2_exp) - R0) < 1e-3, f"Radius constraint mismatch: {np.sqrt(r2_exp)} vs {R0}"
    tau_opt, mu_opt = float(np.exp(res.x[0])), float(np.exp(res.x[1]))
    return B_dual, a, b, dE_opt, jensen_wt, float(np.sqrt(r2_exp)), tau_opt, mu_opt


def entangled_3b_overlap_bound(r1, p1, r2, p2, R0):
    """
    Exact 6D Cauchy-Schwarz pure-overlap upper bound valid for ARBITRARILY ENTANGLED
    3-body states |Phi^(3)> in L^2(R^6) with <r_1^2> <= R0^2 and <r_2^2> <= R0^2:
      f_ent^(3)(R0) = inf_{nu >= 0, theta in (0,1)} (nu + R0^2) *
                      sum_{i,j} p1_i p2_j / (nu + theta r1_i^2 + (1-theta) r2_j^2).
    """
    R1_2 = r1[:, None]**2
    R2_2 = r2[None, :]**2
    P12 = p1[:, None] * p2[None, :]

    def dual_nu0(z):
        th = 1.0 / (1.0 + np.exp(-z[0]))
        return float(R0**2 * np.sum(P12 / (th * R1_2 + (1.0 - th) * R2_2)))

    def dual_gen(x):
        nu = np.exp(x[0])
        th = 1.0 / (1.0 + np.exp(-x[1]))
        return float((nu + R0**2) * np.sum(P12 / (nu + th * R1_2 + (1.0 - th) * R2_2)))

    r0 = minimize(dual_nu0, [0.0], method="BFGS")
    rg = minimize(dual_gen, [-4.0, r0.x[0]], method="Nelder-Mead",
                  options={"xatol": 1e-7, "fatol": 1e-9})
    return min(float(r0.fun), float(rg.fun))


def S_wigner_3d(u, r, dr, a_r, b_k):
    """
    Exact 3D full quantum Wigner integral (NO smoothness approximation):
      S(a_r, b_k) = int d^3r d^3k/(2pi)^3 exp(-a_r r^2 - b_k k^2) W_phi(r, k)
    for any normalized s-wave radial wavefunction u(r) = sqrt(4 pi) r phi(r).
    """
    X = r[:, None]
    Y = r[None, :]
    denom = 1.0 - a_r * b_k
    if abs(denom) < 1e-10:
        K = 2.0 * X * Y * np.exp(-0.5 * a_r * (X**2 + Y**2))
        return float((4.0 * np.pi * b_k)**(-1.5) * (4.0 * np.pi) * (u @ (K @ u)) * dr * dr)
    K1 = np.exp(-(X - Y)**2 / (4.0 * b_k) - 0.25 * a_r * (X + Y)**2)
    K2 = np.exp(-(X + Y)**2 / (4.0 * b_k) - 0.25 * a_r * (X - Y)**2)
    pref = 1.0 / (2.0 * np.sqrt(np.pi * b_k) * denom)
    return float(pref * (u @ ((K1 - K2) @ u)) * dr * dr)


def S_wigner_6d(u, rho, dr, a_r, b_k):
    """
    Exact 6D full quantum Wigner integral (NO smoothness approximation):
      S_6(a_r, b_k) = int d^6eta d^6kappa/(2pi)^6 exp(-a_r eta^2 - b_k kappa^2) W_6(eta, kappa)
    for any normalized 6D hyperspherical s-wave radial wavefunction u(rho) = pi^(3/2) rho^(5/2) phi(rho).
    """
    X = rho[:, None]
    Y = rho[None, :]
    beta_p = 0.25 / b_k - 0.25 * a_r
    z_abs = 2.0 * abs(beta_p) * X * Y
    if beta_p >= 0:
        expo = np.exp(-(X - Y)**2 / (4.0 * b_k) - 0.25 * a_r * (X + Y)**2)
    else:
        expo = np.exp(-(X + Y)**2 / (4.0 * b_k) - 0.25 * a_r * (X - Y)**2)
    K = np.sqrt(X * Y) * expo * ive(2, z_abs)
    pref = 1.0 / (32.0 * b_k**3 * beta_p**2)
    return float(pref * (u @ (K @ u)) * dr * dr)


def run_section_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1A (VALID COMPACT-DROPLET BOUNDS) & 1B (MEHLER-WIGNER)")
    print("=" * 78)

    # 1A.1 Deuteron models (mu_d = m_N / 2), exact Dirichlet boundary u(0)=0 -> r_j = j * dr
    mu_d = 0.5 * M_NUC
    N_d = 600
    dr_d = 24.0 / N_d
    r_d = np.arange(1, N_d + 1) * dr_d

    V_mt3 = 1438.72 * np.exp(-3.11 * r_d) / r_d - 626.885 * np.exp(-1.55 * r_d) / r_d
    V0_dsw, E_dsw, u_dsw = tune_potential_depth(r_d, lambda x: (x <= 2.24).astype(float),
                                                mu_d, 2.224575, 10.0, 100.0)
    V_dsw = -V0_dsw * (r_d <= 2.24).astype(float)
    a_h, b_h = 0.2316, 1.38
    g_h = b_h - a_h
    V_hul = -(HC**2 / (2.0 * mu_d)) * (b_h**2 - a_h**2) * np.exp(-g_h * r_d) / (1.0 - np.exp(-g_h * r_d))

    # Build exact W_0 operators and also verify 3D partial-wave domination (l=1 vs l=0) on MT-III
    ev_mt3, ec_mt3 = build_boltzmann_operator(r_d, V_mt3, mu_d, T_CH, ell=0)
    E_mt3 = float(ev_mt3[0])
    psi_mt3 = ec_mt3[:, 0].copy()
    if psi_mt3[20] < 0:
        psi_mt3 = -psi_mt3
    u_mt3 = psi_mt3 / np.sqrt(dr_d)
    W_mt3_0 = (ec_mt3 * np.exp(-(ev_mt3 - E_mt3) / T_CH)[None, :]) @ ec_mt3.T

    ev_mt3_1, ec_mt3_1 = build_boltzmann_operator(r_d, V_mt3, mu_d, T_CH, ell=1)
    W_mt3_1 = (ec_mt3_1 * np.exp(-(ev_mt3_1 - E_mt3) / T_CH)[None, :]) @ ec_mt3_1.T
    assert np.all(W_mt3_0 >= -1e-14) and np.all(W_mt3_1 >= -1e-14)
    assert np.all(W_mt3_1 <= W_mt3_0 + 1e-12), "Centrifugal heat-kernel domination failed"

    rm_mt3 = 0.5 * float(np.sqrt(np.sum((psi_mt3**2) * (r_d**2))))
    rm_dsw = 0.5 * float(np.sqrt(np.sum((u_dsw**2) * (r_d**2)) * dr_d))
    E_hul, u_hul = solve_radial_ground_state(r_d, V_hul, mu_d)
    rm_hul = 0.5 * float(np.sqrt(np.sum((u_hul**2) * (r_d**2)) * dr_d))
    assert abs(-E_hul - HC**2 * a_h**2 / (2.0 * mu_d)) < 0.02

    print(f"\n[1A-Deuteron] Exact eigenstates at T_ch = {T_CH:.1f} MeV:")
    print(f"  MT-III (rep. core): B_d = {-E_mt3:.4f} MeV, r_m = {rm_mt3:.3f} fm, r_np_rms = {2*rm_mt3:.3f} fm")
    print(f"  Square-Well (2.24): B_d = {-E_dsw:.4f} MeV, r_m = {rm_dsw:.3f} fm, V0 = {V0_dsw:.2f} MeV")
    print(f"  Hulthen (no core) : B_d = {-E_hul:.4f} MeV, r_m = {rm_hul:.3f} fm")
    print("  Entrywise heat-kernel domination check 0 <= (W_{l=1})_{ij} <= (W_{l=0})_{ij}: PASSED")

    deut_bounds = {}
    print("\n  Model            R0(fm)  f_box   f_rms(ov)  B_exact(qB)  ov_opt  <W>_opt  e^(-dE/T)  dE_min(MeV)")
    for name, V in [("MT-III (core)", V_mt3), ("Square-Well", V_dsw), ("Hulthen", V_hul)]:
        ev, ec = build_boltzmann_operator(r_d, V, mu_d, T_CH, ell=0)
        E_B = float(ev[0])
        psi = ec[:, 0].copy()
        if psi[20] < 0:
            psi = -psi
        u_B = psi / np.sqrt(dr_d)
        W = (ec * np.exp(-(ev - E_B) / T_CH)[None, :]) @ ec.T
        for R0 in [1.0, 1.5, 2.0]:
            f_box = float(np.sum(psi[r_d <= R0]**2))
            f_rms = max_overlap_rms_only(r_d, u_B, R0)
            B_ex, ov, w_opt, dE_opt, jw, r_opt, tau_opt, mu_opt = exact_boltzmann_bound(
                r_d, psi, W, ev, ec, R0, T_CH
            )
            dE_min = min_excitation_energy(r_d, V, mu_d, E_B, R0)
            deut_bounds[(name, R0)] = (f_rms, B_ex, dE_min, ov, w_opt, jw, dE_opt)
            if name == "MT-III (core)" and R0 == 1.0:
                A0 = tau_opt * np.outer(psi, psi) + (1.0 / tau_opt) * W_mt3_0
                A0[np.diag_indices_from(A0)] -= mu_opt * r_d**2
                A1 = (1.0 / tau_opt) * W_mt3_1
                A1[np.diag_indices_from(A1)] -= mu_opt * r_d**2
                l0 = float(eigsh(A0, k=1, which="LA", tol=1e-10)[0][0])
                l1 = float(eigsh(A1, k=1, which="LA", tol=1e-10)[0][0])
                assert l0 > l1, f"l=1 block exceeded l=0: {l1} >= {l0}"
            print(f"  {name:15s}  {R0:5.1f}  {f_box:6.4f}    {f_rms:6.4f}       {B_ex:6.4f}  {ov:6.4f}   {w_opt:6.4f}     {jw:6.4f}      {dE_min:6.2f}")

    f_mt3_10, B_mt3_10, dE_min_mt3_10, ov_10, w_10, jw_10, dE_opt_10 = deut_bounds[("MT-III (core)", 1.0)]
    assert 0.19 < B_mt3_10 < 0.20, f"Expected MT-III B_exact ~ 0.198, got {B_mt3_10}"
    assert abs(f_mt3_10 - 0.3018) < 0.001
    assert dE_min_mt3_10 > 80.0
    print("\n  [Reversed-Jensen Countercheck on MT-III d at R0 = 1.0 fm]:")
    print(f"    Optimal compact state achieves |<psi_d|Phi>|^2 <Phi|e^(-(H-E_d)/T)|Phi> = {B_mt3_10:.4f} (> old invalid 0.1540)")
    print(f"    with overlap = {ov_10:.4f}, true <e^(-(H-E_d)/T)> = {w_10:.4f} > Jensen lower bound e^(-{dE_opt_10:.2f}/156.5) = {jw_10:.4f}.")
    print(f"    Pure Hilbert-space overlap bound (Hamiltonian-independent): f_rms(1.0 fm) = {f_mt3_10:.4f}; min energy cost dE_min = {dE_min_mt3_10:.2f} MeV (> 2x 40 MeV).")

    # 1A.2 Hypertriton d-Lambda models
    mu_dL = (M_D * M_LAM) / (M_D + M_LAM)
    N_h = 600
    dr_h = 60.0 / N_h
    r_h = np.arange(1, N_h + 1) * dr_h

    B_L_nom = 0.148
    V0_sw, _, u_sw = tune_potential_depth(r_h, lambda x: (x <= 2.5).astype(float), mu_dL, B_L_nom, 5.0, 80.0)
    V_sw = -V0_sw * (r_h <= 2.5).astype(float)
    rrms_sw = float(np.sqrt(np.sum((u_sw**2) * (r_h**2)) * dr_h))

    V0_ws, _, u_ws = tune_potential_depth(r_h, lambda x: 1.0 / (1.0 + np.exp((x - 2.5) / 0.5)), mu_dL, B_L_nom, 5.0, 80.0)
    V_ws = -V0_ws / (1.0 + np.exp((r_h - 2.5) / 0.5))
    rrms_ws = float(np.sqrt(np.sum((u_ws**2) * (r_h**2)) * dr_h))

    V0_ge, _, u_ge = tune_potential_depth(r_h, lambda x: np.exp(-(x / 2.0)**2), mu_dL, B_L_nom, 5.0, 80.0)
    V_ge = -V0_ge * np.exp(-(r_h / 2.0)**2)
    rrms_ge = float(np.sqrt(np.sum((u_ge**2) * (r_h**2)) * dr_h))

    print(f"\n[1A-Hypertriton d-Lambda] Exact eigenstates at B_Lambda = {B_L_nom:.3f} MeV, T_ch = {T_CH:.1f} MeV:")
    print(f"  Square-Well (c=2.5 fm) : V0 = {V0_sw:.2f} MeV, r_dL_rms = {rrms_sw:.2f} fm")
    print(f"  Woods-Saxon (2.5, 0.5) : V0 = {V0_ws:.2f} MeV, r_dL_rms = {rrms_ws:.2f} fm")
    print(f"  Gaussian EFT (r_g=2.0) : V0 = {V0_ge:.2f} MeV, r_dL_rms = {rrms_ge:.2f} fm")

    p1_mt3 = psi_mt3**2
    hyp_bounds = {}
    print("\n  Model            R0(fm)  f_box   f_rms(ov)  B_exact(qB)  dE_min  f_fact^(3)  f_ent^(3)  B_fact^(3)")
    for name, V in [("SW (c=2.5 fm)", V_sw), ("WS (2.5, 0.5)", V_ws), ("Gauss (rg=2.0)", V_ge)]:
        ev, ec = build_boltzmann_operator(r_h, V, mu_dL, T_CH, ell=0)
        E_B = float(ev[0])
        psi = ec[:, 0].copy()
        if psi[20] < 0:
            psi = -psi
        u_B = psi / np.sqrt(dr_h)
        p2 = psi**2
        W = (ec * np.exp(-(ev - E_B) / T_CH)[None, :]) @ ec.T
        for R0 in [1.0, 1.5, 2.0]:
            f_box = float(np.sum(psi[r_h <= R0]**2))
            f_rms = max_overlap_rms_only(r_h, u_B, R0)
            B_ex, _, _, _, _, _, _, _ = exact_boltzmann_bound(r_h, psi, W, ev, ec, R0, T_CH)
            dE_min = min_excitation_energy(r_h, V, mu_dL, E_B, R0)
            f3_fact = deut_bounds[("MT-III (core)", R0)][0] * f_rms
            B3_fact = deut_bounds[("MT-III (core)", R0)][1] * B_ex
            f3_ent = entangled_3b_overlap_bound(r_d, p1_mt3, r_h, p2, R0)
            assert f3_ent >= f3_fact - 1e-6
            hyp_bounds[(name, R0)] = (f_rms, B_ex, dE_min, f3_fact, f3_ent, B3_fact)
            print(f"  {name:15s}  {R0:5.1f}  {f_box:6.4f}    {f_rms:6.4f}       {B_ex:6.4f}  {dE_min:6.2f}      {f3_fact:6.4f}     {f3_ent:6.4f}      {B3_fact:6.4f}")

    print("\n  B_Lambda sensitivity (SW c=2.5 fm, paired with MT-III d for factorized 3-body):")
    for BL in [0.105, 0.148, 0.163, 0.200]:
        V0_s, _, _ = tune_potential_depth(r_h, lambda x: (x <= 2.5).astype(float), mu_dL, BL, 5.0, 80.0)
        V_s = -V0_s * (r_h <= 2.5).astype(float)
        ev, ec = build_boltzmann_operator(r_h, V_s, mu_dL, T_CH, ell=0)
        E_s = float(ev[0])
        psi = ec[:, 0].copy()
        if psi[20] < 0:
            psi = -psi
        u_s = psi / np.sqrt(dr_h)
        W_s = (ec * np.exp(-(ev - E_s) / T_CH)[None, :]) @ ec.T
        rrms_s = float(np.sqrt(np.sum(psi**2 * r_h**2)))
        f10 = max_overlap_rms_only(r_h, u_s, 1.0)
        b10 = exact_boltzmann_bound(r_h, psi, W_s, ev, ec, 1.0, T_CH)[0]
        f15 = max_overlap_rms_only(r_h, u_s, 1.5)
        b15 = exact_boltzmann_bound(r_h, psi, W_s, ev, ec, 1.5, T_CH)[0]
        f3_10 = deut_bounds[("MT-III (core)", 1.0)][0] * f10
        B3_10 = deut_bounds[("MT-III (core)", 1.0)][1] * b10
        f3_15 = deut_bounds[("MT-III (core)", 1.5)][0] * f15
        B3_15 = deut_bounds[("MT-III (core)", 1.5)][1] * b15
        print(f"    B_L={BL*1e3:5.1f} keV (r_dL={rrms_s:5.2f} fm): R0=1.0 -> f_dL={f10:.4f}, B_dL={b10:.4f} (f3={f3_10:.4f}, B3={B3_10:.4f}); "
              f"R0=1.5 -> f_dL={f15:.4f}, B_dL={b15:.4f} (f3={f3_15:.4f}, B3={B3_15:.4f})")

    assert deut_bounds[("MT-III (core)", 1.0)][0] < 0.31
    assert deut_bounds[("MT-III (core)", 1.0)][1] < 0.20
    assert hyp_bounds[("SW (c=2.5 fm)", 1.0)][4] < 0.075
    assert hyp_bounds[("SW (c=2.5 fm)", 1.0)][5] < 0.017

    # 1B. Exact Mehler-Wigner Trace Completeness Identity
    print(f"\n[1B-Mehler-Wigner Trace Identity] H_trap = p^2/(2 mu) + T/(4 R^2) r^2 at T = {T_CH:.1f} MeV:")
    b_g = 3.2
    u_g = np.sqrt(4.0 / (np.sqrt(np.pi) * b_g**3)) * r_d * np.exp(-r_d**2 / (2 * b_g**2))
    u_g /= np.sqrt(np.sum(u_g**2) * dr_d)

    print("  State     R(fm)     x     n=0 term   Sum_n(exact)  Mehler-Wigner  rel_err   Wigner_cl(x->0)")
    for label, u_st in [("Gauss d", u_g), ("MT-III d", u_mt3)]:
        for R in [0.8, 1.0, 1.5, 3.0, 5.0]:
            hw = HC * np.sqrt(T_CH / (2.0 * mu_d * R**2))
            x = hw / (2.0 * T_CH)
            a_ho = HC / np.sqrt(mu_d * hw)
            aM = np.tanh(x) / x
            total = 0.0
            n0 = 0.0
            y = (r_d / a_ho)**2
            for n in range(180):
                En = (2 * n + 1.5) * hw
                if En / T_CH > 55.0:
                    break
                ln_norm = 0.5 * (np.log(2.0) + gammaln(n + 1) - 3.0 * np.log(a_ho) - gammaln(n + 1.5))
                un = r_d * np.exp(ln_norm - 0.5 * y) * eval_genlaguerre(n, 0.5, y)
                ov = float(np.sum(un * u_st) * dr_d)
                term = np.exp(-En / T_CH) * ov**2
                if n == 0:
                    n0 = term
                total += term
            a_r = 1.0 / (4.0 * R**2)
            b_k = HC**2 / (2.0 * mu_d * T_CH)
            mehler = (1.0 / np.cosh(x))**3 * S_wigner_3d(u_st, r_d, dr_d, aM * a_r, aM * b_k)
            wig_cl = S_wigner_3d(u_st, r_d, dr_d, a_r, b_k)
            rel_err = abs(total - mehler) / mehler
            assert rel_err < 1e-4, f"Mehler identity error {rel_err} too large"
            print(f"  {label:8s}  {R:5.1f}  {x:6.4f}   {n0:8.5f}      {total:8.5f}       {mehler:8.5f}  {rel_err:7.1e}         {wig_cl:8.5f}")


# ==============================================================================
# SECTION 2: THEOREM 2 (ORTHOGONAL 3->2 AMPLITUDE & TAN-CONTACT DUALITY)
# ==============================================================================
def I_zero_range_analytic(k_vec, Q_vec, gamma):
    """Exact closed-form orthogonal amplitude <psi_B | e^{i Q.r} | psi_k^(+)> for Bethe-Peierls."""
    k = np.linalg.norm(k_vec)
    Q = np.linalg.norm(Q_vec)
    kpQ2 = np.sum((k_vec + Q_vec)**2)
    pref = np.sqrt(8.0 * np.pi * gamma)
    term1 = 1.0 / (gamma**2 + kpQ2)
    if Q < 1e-12:
        term2 = 1.0 / ((gamma + 1j * k) * (gamma - 1j * k))
    else:
        term2 = (1.0 / ((gamma + 1j * k) * Q)) * np.arctan(Q / (gamma - 1j * k))
    return pref * (term1 - term2)


def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 (ORTHOGONAL 3->2 AMPLITUDE & TAN-CONTACT DUALITY)")
    print("=" * 78)

    gamma = 0.068  # fm^-1 (hypertriton B_Lambda ~ 0.148 MeV, r_rms = 1/(sqrt(2)*gamma) = 10.40 fm)

    k_vec = np.array([0.0, 0.0, 0.30])
    I_zeroQ = I_zero_range_analytic(k_vec, np.zeros(3), gamma)
    assert abs(I_zeroQ) < 1e-14, f"Orthogonality failed: {I_zeroQ}"

    Q_vec = np.array([1.0, 0.0, 0.0])
    I_ana = I_zero_range_analytic(k_vec, Q_vec, gamma)
    k_mag = np.linalg.norm(k_vec)
    Q_mag = np.linalg.norm(Q_vec)
    kpQ = np.linalg.norm(k_vec + Q_vec)
    r_q = np.linspace(0.0, 220.0, 80001)
    pref_r = np.sqrt(gamma / (2.0 * np.pi)) * 4.0 * np.pi
    integrand_zr = pref_r * np.exp(-gamma * r_q) * (
        r_q * np.sinc(kpQ * r_q / np.pi)
        - (1.0 / (gamma + 1j * k_mag)) * np.exp(1j * k_mag * r_q) * np.sinc(Q_mag * r_q / np.pi)
    )
    I_num = np.trapezoid(integrand_zr, r_q)
    rel_err_zr = abs(I_num - I_ana) / abs(I_ana)
    assert rel_err_zr < 1e-6, f"Zero-range quadrature mismatch: {rel_err_zr}"
    print(f"\n[2A-Zero-Range Bethe-Peierls] gamma = {gamma:.3f} fm^-1 (r_dL_rms = {1/(np.sqrt(2)*gamma):.2f} fm):")
    print(f"  Exact orthogonality check |I(k=0.30, Q=0)| = {abs(I_zeroQ):.2e}")
    print(f"  Closed-form vs radial quadrature (k=0.30, Q=1.0 fm^-1): |I_ana|={abs(I_ana):.5f}, |I_num|={abs(I_num):.5f}, rel_err={rel_err_zr:.2e}")

    mu_dL = (M_D * M_LAM) / (M_D + M_LAM)
    r_sw = np.linspace(0.005, 140.0, 28000)
    dr_sw = r_sw[1] - r_sw[0]
    c_sw = 2.5
    Kb = brentq(lambda K: K * np.cos(K * c_sw) + gamma * np.sin(K * c_sw),
                0.5 * np.pi / c_sw + 1e-4, np.pi / c_sw - 1e-4)
    V0_exact = (HC**2 / (2.0 * mu_dL)) * (Kb**2 + gamma**2)
    u_b = np.where(r_sw <= c_sw, np.sin(Kb * r_sw), np.sin(Kb * c_sw) * np.exp(-gamma * (r_sw - c_sw)))
    u_b /= np.sqrt(np.sum(u_b**2) * dr_sw)

    K_in = np.sqrt(k_mag**2 + Kb**2 + gamma**2)
    delta0 = np.arctan((k_mag / K_in) * np.tan(K_in * c_sw)) - k_mag * c_sw
    amp_in = np.sin(k_mag * c_sw + delta0) / np.sin(K_in * c_sw)
    u_sc = np.where(r_sw <= c_sw, amp_in * np.sin(K_in * r_sw), np.sin(k_mag * r_sw + delta0))
    sw_orth = abs(np.sum(u_b * u_sc) * dr_sw)
    assert sw_orth < 1e-4, f"SW orthogonality failed: {sw_orth}"
    print(f"\n[2A-Finite-Range SW (c={c_sw} fm, V0={V0_exact:.2f} MeV)] Exact s-wave orthogonality |<u_b|u_k>| = {sw_orth:.2e}")

    print("\n  Oscillatory partial radial amplitudes |I(r <= r_max) / I(inf)| (k = 0.30 fm^-1, k perp Q):")
    print("  Q (fm^-1)   Mode              r<1.5 fm   r<2.0 fm   r<3.0 fm   r<5.0 fm   r<8.0 fm   r<10.0 fm")
    for Qm in [1.0, 1.5]:
        kpQ_m = np.sqrt(k_mag**2 + Qm**2)
        ig_zr = pref_r * np.exp(-gamma * r_q) * (
            r_q * np.sinc(kpQ_m * r_q / np.pi)
            - (1.0 / (gamma + 1j * k_mag)) * np.exp(1j * k_mag * r_q) * np.sinc(Qm * r_q / np.pi)
        )
        Itot_zr = I_zero_range_analytic(np.array([0, 0, k_mag]), np.array([Qm, 0, 0]), gamma)
        rcuts = [1.5, 2.0, 3.0, 5.0, 8.0, 10.0]
        fracs_zr = [abs(np.trapezoid(ig_zr[r_q <= rc], r_q[r_q <= rc])) / abs(Itot_zr) for rc in rcuts]
        print(f"    {Qm:4.1f}      Zero-range (all)   {fracs_zr[0]:6.3f}     {fracs_zr[1]:6.3f}     {fracs_zr[2]:6.3f}     {fracs_zr[3]:6.3f}     {fracs_zr[4]:6.3f}      {fracs_zr[5]:6.3f}")

        j0 = np.sin(Qm * r_sw) / (Qm * r_sw)
        ig_sw = u_b * j0 * u_sc
        Itot_sw = np.sum(ig_sw) * dr_sw
        fracs_sw = [abs(np.sum(ig_sw[r_sw <= rc]) * dr_sw) / abs(Itot_sw) for rc in rcuts]
        print(f"    {Qm:4.1f}      SW c=2.5 (s->s)    {fracs_sw[0]:6.3f}     {fracs_sw[1]:6.3f}     {fracs_sw[2]:6.3f}     {fracs_sw[3]:6.3f}     {fracs_sw[4]:6.3f}      {fracs_sw[5]:6.3f}")
        if Qm == 1.5:
            assert abs(fracs_sw[1] - 2.186) < 0.01 and abs(fracs_sw[3] - 0.857) < 0.01
    print("  NOTE: Square-well partial amplitude at Q = 1.5 fm^-1 swings 2.186 (r<2 fm) -> 0.857 (r<5 fm) ->")
    print("        1.170 (r<8 fm) -> 0.860 (r<10 fm), confirming the radial integral is oscillatory, NOT localized inside 2 fm.")

    r_rms_halo = 1.0 / (np.sqrt(2.0) * gamma)
    C_mol = 8.0 * np.pi * gamma
    print(f"\n[2B-Tan-Contact Duality & Small-Source Scaling] gamma={gamma:.3f} fm^-1, C_mol=8*pi*gamma={C_mol:.3f} fm^-1:")
    print("  R(fm)   S_halo(R)   S_contact(2*sqrt(pi)*g*R)   S_Gauss(same r_rms)   Enhancement(halo/Gauss)")
    for R in [0.8, 1.3, 2.0, 3.0, 5.0]:
        S_halo = 2.0 * np.sqrt(np.pi) * gamma * R * erfcx(2.0 * gamma * R)
        S_lin = 2.0 * np.sqrt(np.pi) * gamma * R
        S_gauss = (1.0 + r_rms_halo**2 / (6.0 * R**2))**(-1.5)
        B2_over_contact = (1.5 * np.pi**1.5 * S_halo) / (3.0 * np.pi / 8.0 * C_mol * R)
        assert abs(B2_over_contact - erfcx(2.0 * gamma * R)) < 1e-12
        print(f"  {R:4.1f}     {S_halo:7.4f}               {S_lin:7.4f}               {S_gauss:8.5f}             {S_halo/S_gauss:6.1f}x")


# ==============================================================================
# SECTION 3: THEOREM 3A (THREE-SECTOR TRUNCATION), FULL 78-SPECIES CANONICAL
#            (B,S) & (B,S,Q) ANALYSIS, 2026 CLASH DIAGNOSIS, AND FULL WIGNER
# ==============================================================================
def build_pdg_hrg_table():
    """78-species PDG light-flavor hadron & resonance table (u, d, s; M <= 2.4 GeV)."""
    mesons = [
        ("pi",       138.04, 1, (+1, 0, -1),  0, 1.0,  0.0),
        ("K",        495.65, 1, (+1, 0),     +1, 0.0,  1.0),
        ("eta",      547.86, 1, (0,),         0, 1.6,  0.0),
        ("rho",      775.26, 3, (+1, 0, -1),  0, 2.0,  0.0),
        ("omega",    782.66, 3, (0,),         0, 2.9,  0.0),
        ("K*",       893.80, 3, (+1, 0),     +1, 1.0,  1.0),
        ("eta'",     957.78, 1, (0,),         0, 2.7,  0.0),
        ("f0(980)",  990.00, 1, (0,),         0, 2.0,  0.0),
        ("a0(980)",  980.00, 1, (+1, 0, -1),  0, 2.0,  0.0),
        ("phi",     1019.46, 3, (0,),         0, 0.45, 1.66),
        ("h1",      1166.00, 3, (0,),         0, 3.0,  0.0),
        ("b1",      1229.50, 3, (+1, 0, -1),  0, 4.0,  0.0),
        ("a1",      1230.00, 3, (+1, 0, -1),  0, 3.0,  0.0),
        ("f2",      1275.50, 5, (0,),         0, 2.1,  0.0),
        ("f1",      1281.90, 3, (0,),         0, 3.2,  0.0),
        ("K1(1270)",1253.0,  3, (+1, 0),     +1, 2.0,  1.0),
        ("a2",      1318.20, 5, (+1, 0, -1),  0, 3.0,  0.0),
        ("K1(1400)",1403.0,  3, (+1, 0),     +1, 2.0,  1.0),
        ("K*(1410)",1414.0,  3, (+1, 0),     +1, 1.8,  1.0),
        ("K2*(1430)",1427.3, 5, (+1, 0),     +1, 1.6,  1.0),
        ("rho(1450)",1465.0, 3, (+1, 0, -1),  0, 3.5,  0.0),
        ("f2'(1525)",1517.4, 5, (0,),         0, 0.2,  1.8),
        ("rho3(1690)",1688.8,7, (+1, 0, -1),  0, 3.5,  0.0),
    ]
    baryons = [
        ("N",        938.92, 2, (+1, 0),         0, 0.0,  1.0,  0.0),
        ("Lambda",  1115.68, 2, (0,),           -1, 0.0,  0.0,  1.0),
        ("Sigma",   1193.15, 2, (+1, 0, -1),    -1, 0.0,  0.0,  1.0 / 3.0),
        ("Delta",   1232.00, 4, (+2, +1, 0, -1), 0, 1.0,  1.0,  0.0),
        ("Xi",      1318.28, 2, (0, -1),        -2, 0.0,  0.0,  0.0),
        ("Sigma*",  1384.57, 4, (+1, 0, -1),    -1, 1.0,  0.0,  0.91),
        ("Lam1405", 1405.10, 2, (0,),           -1, 1.0,  0.0,  1.0 / 3.0),
        ("N1440",   1440.00, 2, (+1, 0),         0, 1.35, 1.0,  0.0),
        ("Lam1520", 1519.50, 4, (0,),           -1, 1.1,  0.45, 0.25),
        ("N1520",   1515.00, 4, (+1, 0),         0, 1.40, 1.0,  0.0),
        ("Xi1530",  1533.40, 4, (0, -1),        -2, 1.0,  0.0,  0.0),
        ("N1535",   1530.00, 2, (+1, 0),         0, 1.45, 1.0,  0.0),
        ("Del1600", 1570.00, 4, (+2, +1, 0, -1), 0, 1.8,  1.0,  0.0),
        ("Lam1600", 1600.00, 2, (0,),           -1, 1.0,  0.35, 0.35),
        ("Del1620", 1610.00, 2, (+2, +1, 0, -1), 0, 1.7,  1.0,  0.0),
        ("N1650",   1650.00, 2, (+1, 0),         0, 1.5,  1.0,  0.0),
        ("Sig1660", 1660.00, 2, (+1, 0, -1),    -1, 1.2,  0.2,  0.4),
        ("Lam1670", 1674.00, 2, (0,),           -1, 1.2,  0.25, 0.45),
        ("Omega",   1672.45, 4, (-1,),          -3, 0.0,  0.0,  0.0),
        ("Sig1670", 1675.00, 4, (+1, 0, -1),    -1, 1.3,  0.1,  0.4),
        ("N1675",   1675.00, 6, (+1, 0),         0, 1.6,  1.0,  0.0),
        ("N1680",   1685.00, 6, (+1, 0),         0, 1.5,  1.0,  0.0),
        ("Lam1690", 1690.00, 4, (0,),           -1, 1.3,  0.25, 0.35),
        ("N1700",   1720.00, 4, (+1, 0),         0, 1.8,  1.0,  0.0),
        ("Del1700", 1710.00, 4, (+2, +1, 0, -1), 0, 1.85, 1.0,  0.0),
        ("N1710",   1710.00, 2, (+1, 0),         0, 1.7,  0.85, 0.15),
        ("N1720",   1720.00, 4, (+1, 0),         0, 1.8,  0.90, 0.10),
        ("Sig1750", 1750.00, 2, (+1, 0, -1),    -1, 1.5,  0.25, 0.35),
        ("Sig1775", 1775.00, 6, (+1, 0, -1),    -1, 1.4,  0.40, 0.30),
        ("Lam1800", 1800.00, 2, (0,),           -1, 1.6,  0.30, 0.35),
        ("Lam1810", 1810.00, 2, (0,),           -1, 1.6,  0.35, 0.35),
        ("Lam1820", 1820.00, 6, (0,),           -1, 1.3,  0.60, 0.25),
        ("Xi1820",  1823.00, 4, (0, -1),        -2, 1.2,  0.0,  0.0),
        ("Lam1830", 1830.00, 6, (0,),           -1, 1.5,  0.10, 0.45),
        ("N1875",   1875.00, 4, (+1, 0),         0, 2.0,  0.90, 0.10),
        ("N1880",   1880.00, 2, (+1, 0),         0, 2.0,  0.85, 0.15),
        ("N1895",   1895.00, 2, (+1, 0),         0, 2.0,  0.80, 0.20),
        ("Lam1890", 1890.00, 4, (0,),           -1, 1.5,  0.30, 0.40),
        ("N1900",   1920.00, 4, (+1, 0),         0, 2.0,  0.85, 0.15),
        ("Del1900", 1860.00, 2, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Del1905", 1880.00, 6, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Del1910", 1900.00, 2, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Sig1915", 1915.00, 6, (+1, 0, -1),    -1, 1.6,  0.10, 0.45),
        ("Del1920", 1920.00, 4, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Del1930", 1950.00, 6, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Del1950", 1930.00, 8, (+2, +1, 0, -1), 0, 2.0,  1.0,  0.0),
        ("Xi1950",  1950.00, 4, (0, -1),        -2, 1.5,  0.0,  0.0),
        ("N1990",   1990.00, 8, (+1, 0),         0, 2.0,  0.90, 0.10),
        ("Sig2030", 2030.00, 8, (+1, 0, -1),    -1, 1.8,  0.20, 0.40),
        ("Lam2100", 2100.00, 8, (0,),           -1, 1.8,  0.30, 0.40),
        ("Lam2110", 2110.00, 6, (0,),           -1, 1.8,  0.20, 0.45),
        ("N2190",   2180.00, 8, (+1, 0),         0, 2.2,  0.95, 0.05),
        ("Omega2250",2252.0, 4, (-1,),          -3, 1.0,  0.0,  0.0),
        ("N2220",   2250.00,10, (+1, 0),         0, 2.3,  0.95, 0.05),
        ("Del2420", 2420.00,12, (+2, +1, 0, -1), 0, 2.5,  1.0,  0.0),
    ]
    assert len(mesons) + len(baryons) == 78
    # Exhaustive check: ALL charged (B, S) sectors in the 78-species light-flavor HRG
    # belong to exactly five sectors: N(1,0), Y(1,-1), K(0,+1), Xi(1,-2), Omega(1,-3).
    assert all(S in (0, +1) for _, _, _, _, S, _, _ in mesons)
    assert all(S in (0, -1, -2, -3) for _, _, _, _, S, _, _, _ in baryons)
    return mesons, baryons


def thermal_density_quantum(m, g, T, mu=0.0, stat=0, Kmax=20):
    """Exact relativistic quantum single-particle density n(T, mu) [fm^-3] and entropy s(T, mu) [fm^-3]."""
    if stat == 0 or (m - mu) / T > 12.0:
        x = m / T
        n = float(g * m**2 * T / (2.0 * np.pi**2 * HC**3) * kn(2, x) * np.exp(mu / T))
        s = float(n * (x * kn(3, x) / kn(2, x) - mu / T))
        return n, s
    n = 0.0
    s = 0.0
    pref = g * m**2 * T / (2.0 * np.pi**2 * HC**3)
    for k in range(1, Kmax + 1):
        z = k * m / T
        arg = z - k * mu / T
        if arg > 60.0:
            break
        sgn = 1.0 if stat == -1 else ((-1.0)**(k - 1))
        ek = np.exp(k * mu / T)
        k2 = kn(2, z)
        k3 = kn(3, z)
        n += sgn * (pref / k) * k2 * ek
        s += sgn * (pref / k) * ((m / T) * k3 - (mu / T) * k2) * ek
    return float(n), float(s)


def thermal_density(m, g, T, mu=0.0):
    """Exact relativistic Boltzmann single-particle density n(T, mu) in fm^-3."""
    x = m / T
    return float(g * m**2 * T / (2.0 * np.pi**2 * HC**3) * kn(2, x) * np.exp(mu / T))


def hrgs_5sec_densities(T, mesons, baryons):
    """Return all 5 charged (B,S) sector densities (n_N, n_Y, n_K, n_Xi, n_Om) [fm^-3] at temperature T."""
    nN = sum(thermal_density(m, gs * len(q), T) for _, m, gs, q, S, _, _, _ in baryons if S == 0)
    nY = sum(thermal_density(m, gs * len(q), T) for _, m, gs, q, S, _, _, _ in baryons if S == -1)
    nXi = sum(thermal_density(m, gs * len(q), T) for _, m, gs, q, S, _, _, _ in baryons if S == -2)
    nOm = sum(thermal_density(m, gs * len(q), T) for _, m, gs, q, S, _, _, _ in baryons if S == -3)
    nK = sum(thermal_density(m, gs * len(q), T) for _, m, gs, q, S, _, _ in mesons if S == +1)
    return nN, nY, nK, nXi, nOm


def canonical_2D_Z_3sec(B, S, xN, xY, xK):
    """Exact 3-sector truncation (N, Y, K) 2D (B, S) canonical partition function (exponentially scaled)."""
    q = -S
    m_max = max(35, int(10 * np.sqrt(max(1.0, xY + xK + xN))) + abs(B) + abs(q) + 15)
    m = np.arange(-m_max, m_max + 1)
    val = np.sum(ive(np.abs(B - m), 2.0 * xN) * ive(np.abs(m), 2.0 * xY) * ive(np.abs(m - q), 2.0 * xK))
    return float(val)


def canonical_2D_S3_3sec(xN, xY, xK):
    return (canonical_2D_Z_3sec(3, -1, xN, xY, xK) * canonical_2D_Z_3sec(1, 0, xN, xY, xK)) / (
            canonical_2D_Z_3sec(1, -1, xN, xY, xK) * canonical_2D_Z_3sec(3, 0, xN, xY, xK))


def canonical_2D_Z_5sec_bessel(B, S, xN, xY, xK, xXi, xOm):
    """Exact full 5-sector (N, Y, K, Xi, Omega) 2D (B, S) partition function via Bessel summation (exp-scaled)."""
    q = -S
    mXi_max = max(4, int(5.5 * np.sqrt(max(0.2, xXi)) + 4))
    mOm_max = max(3, int(5.5 * np.sqrt(max(0.2, xOm)) + 3))
    mY_max = max(14, int(7.5 * np.sqrt(max(0.5, xY + xK + xN)) + abs(B) + abs(q) + 8))
    mY = np.arange(-mY_max, mY_max + 1)
    iY = ive(np.abs(mY), 2.0 * xY)
    tot = 0.0
    for mXi in range(-mXi_max, mXi_max + 1):
        iXi = ive(abs(mXi), 2.0 * xXi)
        if iXi < 1e-18:
            continue
        for mOm in range(-mOm_max, mOm_max + 1):
            iOm = ive(abs(mOm), 2.0 * xOm)
            if iXi * iOm < 1e-18:
                continue
            tot += iXi * iOm * float(np.sum(
                iY * ive(np.abs(B - mY - mXi - mOm), 2.0 * xN)
                   * ive(np.abs(mY + 2 * mXi + 3 * mOm - q), 2.0 * xK)
            ))
    return float(tot)


def canonical_2D_Z_5sec_fourier(B, S, xN, xY, xK, xXi, xOm, Ng=64):
    """Exact full 5-sector (N, Y, K, Xi, Omega) 2D (B, S) partition function via 2D Fourier/window projection.
    Windowing uses ONLY xN and xK (guaranteed tail < exp(-48) < 1e-21 for any xY, xXi, xOm >= 0),
    falling back automatically to the full torus [-pi, pi)^2 whenever xN or xK is not large."""
    q = -S
    L_th = min(np.pi, 11.0 / np.sqrt(2.0 * xN)) if xN > 6.5 else np.pi
    L_ph = min(np.pi, 11.0 / np.sqrt(2.0 * xK)) if xK > 6.5 else np.pi
    th = np.linspace(-L_th, L_th, Ng, endpoint=False)
    ph = np.linspace(-L_ph, L_ph, Ng, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    expo = (2.0 * xN * (np.cos(TH) - 1.0)
            + 2.0 * xY * (np.cos(TH + PH) - 1.0)
            + 2.0 * xK * (np.cos(PH) - 1.0)
            + 2.0 * xXi * (np.cos(TH + 2.0 * PH) - 1.0)
            + 2.0 * xOm * (np.cos(TH + 3.0 * PH) - 1.0))
    W = np.exp(expo)
    return float(np.sum(W * np.cos(B * TH + q * PH)) * (L_th / np.pi) * (L_ph / np.pi) / (Ng * Ng))


def canonical_2D_S3_5sec(xN, xY, xK, xXi, xOm):
    """Exact full 5-sector (N, Y, K, Xi, Omega) S3^CSM / S3^GC (Bessel at small x, Fourier/window at larger x)."""
    if xN + xY + xK + xXi + xOm < 0.8:
        return (canonical_2D_Z_5sec_bessel(3, -1, xN, xY, xK, xXi, xOm)
                * canonical_2D_Z_5sec_bessel(1, 0, xN, xY, xK, xXi, xOm)) / (
                canonical_2D_Z_5sec_bessel(1, -1, xN, xY, xK, xXi, xOm)
                * canonical_2D_Z_5sec_bessel(3, 0, xN, xY, xK, xXi, xOm))
    L_th = min(np.pi, 11.0 / np.sqrt(2.0 * xN)) if xN > 6.5 else np.pi
    L_ph = min(np.pi, 11.0 / np.sqrt(2.0 * xK)) if xK > 6.5 else np.pi
    Ng = 64 if (L_th == np.pi or L_ph == np.pi) else 48
    th = np.linspace(-L_th, L_th, Ng, endpoint=False)
    ph = np.linspace(-L_ph, L_ph, Ng, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    W = np.exp(2.0 * xN * (np.cos(TH) - 1.0)
               + 2.0 * xY * (np.cos(TH + PH) - 1.0)
               + 2.0 * xK * (np.cos(PH) - 1.0)
               + 2.0 * xXi * (np.cos(TH + 2.0 * PH) - 1.0)
               + 2.0 * xOm * (np.cos(TH + 3.0 * PH) - 1.0))
    return (float(np.sum(W * np.cos(3.0 * TH + PH))) * float(np.sum(W * np.cos(TH)))) / (
            float(np.sum(W * np.cos(TH + PH))) * float(np.sum(W * np.cos(3.0 * TH))))


def verify_theorem_3A_upper_bound_proof():
    """
    Self-check the exact algebraic ingredients of the analytic proof in the
    THREE-SECTOR TRUNCATION (N(1,0), Y(1,-1), K(0,+1) only) that
    3 Z(1,-1) Z(3,0) - Z(3,-1) Z(1,0) > 0 for ALL xN, xY, xK > 0:
      1. Exact rational Fourier-torus factorization identity up to total degree 8.
      2. Exact single sign-change and nonnegative partial sums S_R(A, C) >= 0 for A, C < 30.
    """
    def F_abc(A, B, C, m, n):
        tot = 0
        for r in range(-B, B + 1, 2):
            kA, kB, kC = A + m - r, B + r, C + n - r
            if kA % 2 == 0 and kB % 2 == 0 and kC % 2 == 0:
                kA //= 2; kB //= 2; kC //= 2
                if 0 <= kA <= A and 0 <= kB <= B and 0 <= kC <= C:
                    tot += comb(A, kA) * comb(B, kB) * comb(C, kC)
        return tot

    def poly_Z(B, q, D=8):
        res = {}
        for m in range(-D, D + 1):
            nuN, nuY, nuK = abs(B - m), abs(m), abs(m - q)
            if nuN + nuY + nuK > D:
                continue
            for rN in range(0, (D - nuN - nuY - nuK) // 2 + 1):
                i = nuN + 2 * rN
                cN = Fraction(1, factorial(rN) * factorial(nuN + rN))
                for rY in range(0, (D - i - nuY - nuK) // 2 + 1):
                    j = nuY + 2 * rY
                    cY = Fraction(1, factorial(rY) * factorial(nuY + rY))
                    for rK in range(0, (D - i - j - nuK) // 2 + 1):
                        k = nuK + 2 * rK
                        cK = Fraction(1, factorial(rK) * factorial(nuK + rK))
                        res[(i, j, k)] = res.get((i, j, k), Fraction(0)) + cN * cY * cK
        return res

    def poly_mul(P, Q, D=8):
        out = {}
        for (i1, j1, k1), v1 in P.items():
            for (i2, j2, k2), v2 in Q.items():
                if i1 + i2 + j1 + j2 + k1 + k2 <= D:
                    key = (i1 + i2, j1 + j2, k1 + k2)
                    out[key] = out.get(key, Fraction(0)) + v1 * v2
        return out

    D = 8
    P1 = poly_mul(poly_Z(1, 1, D), poly_Z(3, 0, D), D)
    P2 = poly_mul(poly_Z(3, 1, D), poly_Z(1, 0, D), D)
    for A in range(D + 1):
        for B in range(D + 1 - A):
            for C in range(D + 1 - A - B):
                f1 = Fraction(F_abc(A, B, C, 4, 1) * F_abc(A, B, C, -2, 1),
                              factorial(A) * factorial(B) * factorial(C))
                f2 = Fraction(F_abc(A, B, C, 4, 1) * F_abc(A, B, C, 2, 1),
                              factorial(A) * factorial(B) * factorial(C))
                assert P1.get((A, B, C), Fraction(0)) == f1
                assert P2.get((A, B, C), Fraction(0)) == f2
                assert 3 * f1 - f2 >= 0

    for A in range(30):
        for C in range(30):
            if (A + C) % 2 != 1 or A + C < 3:
                continue
            r0 = 0 if A % 2 == 0 else 1
            S = 0
            seen_neg = False
            for r in range(r0, A + C + 5, 2):
                def trm(m, rr):
                    kA, kC = A + m - rr, C + 1 - rr
                    if kA % 2 == 0 and kC % 2 == 0:
                        kA //= 2; kC //= 2
                        if 0 <= kA <= A and 0 <= kC <= C:
                            return comb(A, kA) * comb(C, kC)
                    return 0
                tm = trm(-2, 0) if r == 0 else trm(-2, r) + trm(-2, -r)
                tp = trm(2, 0) if r == 0 else trm(2, r) + trm(2, -r)
                d_r = 3 * tm - tp
                if d_r < 0:
                    seen_neg = True
                else:
                    assert not (d_r > 0 and seen_neg)
                S += d_r
                assert S >= 0


def verify_5sec_exact_polynomial_identities():
    """
    Exact rational polynomial verification (up to degree 6) of the 5-sector (N,Y,K,Xi,Omega)
    products Num = Z(3,-1)Z(1,0) and Den = Z(1,-1)Z(3,0):
      1. Degree 5 (O(V_c)): exact cancellation of Xi term in Num - 3*Den == 0.
      2. Degree 6 (O(V_c^2)): exact negative monomial -1/8 * xN * xY^4 * xOm in Num - Den
         (explaining Omega-driven violation of R3 > 1) and exact Delta_c2 formula.
    """
    def poly_Z5(B, q, D=5):
        res = {}
        for mY in range(-D, D + 1):
            for mXi in range(-D, D + 1):
                for mOm in range(-D, D + 1):
                    mN = B - mY - mXi - mOm
                    mK = mY + 2 * mXi + 3 * mOm - q
                    aN, aY, aK, aXi, aOm = abs(mN), abs(mY), abs(mK), abs(mXi), abs(mOm)
                    d0 = aN + aY + aK + aXi + aOm
                    if d0 > D:
                        continue
                    rem = (D - d0) // 2
                    for rN in range(rem + 1):
                        cN = Fraction(1, factorial(rN) * factorial(aN + rN))
                        for rY in range(rem - rN + 1):
                            cY = Fraction(1, factorial(rY) * factorial(aY + rY))
                            for rK in range(rem - rN - rY + 1):
                                cK = Fraction(1, factorial(rK) * factorial(aK + rK))
                                for rXi in range(rem - rN - rY - rK + 1):
                                    cXi = Fraction(1, factorial(rXi) * factorial(aXi + rXi))
                                    for rOm in range(rem - rN - rY - rK - rXi + 1):
                                        cOm = Fraction(1, factorial(rOm) * factorial(aOm + rOm))
                                        key = (aN + 2 * rN, aY + 2 * rY, aK + 2 * rK, aXi + 2 * rXi, aOm + 2 * rOm)
                                        res[key] = res.get(key, Fraction(0)) + cN * cY * cK * cXi * cOm
        return res

    def poly_mul5(P, Q, D=6):
        out = {}
        for k1, v1 in P.items():
            d1 = sum(k1)
            for k2, v2 in Q.items():
                if d1 + sum(k2) <= D:
                    key = tuple(a + b for a, b in zip(k1, k2))
                    out[key] = out.get(key, Fraction(0)) + v1 * v2
        return out

    Num = poly_mul5(poly_Z5(3, 1, 5), poly_Z5(1, 0, 5), 6)
    Den = poly_mul5(poly_Z5(1, 1, 5), poly_Z5(3, 0, 5), 6)

    # Leading degree 4
    assert Num[(3, 1, 0, 0, 0)] == Fraction(1, 2) and Den[(3, 1, 0, 0, 0)] == Fraction(1, 6)
    # Degree 5: ONLY Xi/Om term is N^3 K Xi, and it cancels identically in Num - 3 Den!
    deg5_ms = [k for k in set(Num) | set(Den) if sum(k) == 5 and (k[3] > 0 or k[4] > 0)]
    assert deg5_ms == [(3, 0, 1, 1, 0)]
    assert Num[(3, 0, 1, 1, 0)] == Fraction(1, 2) and Den[(3, 0, 1, 1, 0)] == Fraction(1, 6)
    assert Num[(3, 0, 1, 1, 0)] - 3 * Den[(3, 0, 1, 1, 0)] == 0
    # Degree 6: exact Omega-driven negative monomial in Num - Den
    assert Num[(1, 4, 0, 0, 1)] == Fraction(1, 24) and Den[(1, 4, 0, 0, 1)] == Fraction(1, 6)
    assert Num[(1, 4, 0, 0, 1)] - Den[(1, 4, 0, 0, 1)] == Fraction(-1, 8)
    # Verify exact Num - 3 Den coefficients at degree 6 for Delta_c2
    expected_num_minus_3den_deg6 = {
        (1, 4, 0, 0, 1): Fraction(-11, 24),
        (2, 1, 2, 1, 0): Fraction(-1, 1),
        (2, 2, 0, 1, 1): Fraction(-1, 2),
        (2, 3, 0, 1, 0): Fraction(-1, 3),
        (3, 0, 0, 2, 1): Fraction(0, 1),
        (3, 0, 2, 0, 1): Fraction(0, 1),
        (3, 1, 0, 0, 2): Fraction(0, 1),
        (3, 1, 0, 2, 0): Fraction(0, 1),
        (4, 0, 0, 1, 1): Fraction(-1, 3),
        (4, 1, 0, 1, 0): Fraction(-1, 3),
    }
    deg6_ms = {k: Num.get(k, Fraction(0)) - 3 * Den.get(k, Fraction(0))
               for k in set(Num) | set(Den) if sum(k) == 6 and (k[3] > 0 or k[4] > 0)}
    assert deg6_ms == expected_num_minus_3den_deg6


def canonical_3D_BSQ_ratio(Vc, T, mesons, baryons):
    """Exact full 78-species 3D (B, S, Q) canonical partition function via 3D Fourier projection."""
    sectors = {}
    for _, m, gs, charges, S_val, _, _ in mesons:
        for q in charges:
            n1 = thermal_density(m, gs, T)
            if S_val == 0 and q == 0:
                continue
            key = (0, S_val, q)
            sectors[key] = sectors.get(key, 0.0) + n1
            if S_val != 0:
                key_a = (0, -S_val, -q)
                sectors[key_a] = sectors.get(key_a, 0.0) + n1
    for _, m, gs, charges, S_val, _, _, _ in baryons:
        for q in charges:
            n1 = thermal_density(m, gs, T)
            key = (1, S_val, q)
            sectors[key] = sectors.get(key, 0.0) + n1
            key_a = (-1, -S_val, -q)
            sectors[key_a] = sectors.get(key_a, 0.0) + n1

    pairs = []
    seen = set()
    for (b, s, q), val in sectors.items():
        if (b, s, q) in seen:
            continue
        seen.add((b, s, q))
        seen.add((-b, -s, -q))
        pairs.append((b, s, q, val))

    N_phi = 32 if Vc < 50 else (48 if Vc < 300 else 64)
    phi = np.linspace(0.0, 2.0 * np.pi, N_phi, endpoint=False)
    pB, pS, pQ = np.meshgrid(phi, phi, phi, indexing="ij")
    exponent = np.zeros_like(pB)
    max_exp = 0.0
    for b, s, q, val in pairs:
        coeff = 2.0 * Vc * val
        exponent += coeff * np.cos(b * pB + s * pS + q * pQ)
        max_exp += coeff
    W = np.exp(exponent - max_exp)

    def Z_proj(B, S, Q):
        return float(np.mean(W * np.cos(B * pB + S * pS + Q * pQ)))

    Z_3LH = Z_proj(3, -1, 1)
    Z_p = Z_proj(1, 0, 1)
    Z_Lam = Z_proj(1, -1, 0)
    Z_3He = Z_proj(3, 0, 2)
    Z_t = Z_proj(3, 0, 1)
    Z_d = Z_proj(2, 0, 1)
    Z_0 = Z_proj(0, 0, 0)
    return (Z_3LH * Z_p) / (Z_Lam * Z_3He), (Z_t * Z_p) / (Z_d**2), Z_d / Z_p, Z_3LH / Z_Lam, Z_p / Z_0


def canonical_3D_BSQ_lim0(T, baryons):
    """Exact V_c -> 0+ limit of full 78-species 3D (B, S, Q) S3^CSM / S3^GC."""
    b_sec = {}
    for _, m, gs, charges, S_val, _, _, _ in baryons:
        for q in charges:
            key = (S_val, q)
            b_sec[key] = b_sec.get(key, 0.0) + thermal_density(m, gs, T)
    c3_302 = sum(b_sec.get((0, q1), 0.0) * b_sec.get((0, q2), 0.0) * b_sec.get((0, 2 - q1 - q2), 0.0)
                 for q1 in [-1, 0, 1, 2] for q2 in [-1, 0, 1, 2]) / 6.0
    c3_3m11 = sum(b_sec.get((0, q1), 0.0) * b_sec.get((0, q2), 0.0) * b_sec.get((-1, 1 - q1 - q2), 0.0)
                  for q1 in [-1, 0, 1, 2] for q2 in [-1, 0, 1, 2]) / 2.0
    return float((c3_3m11 * b_sec[(0, 1)]) / (b_sec[(-1, 0)] * c3_302))


def solve_6d_hyperspherical(B_target, rm_target, rho_max=20.0, N=600):
    """Exact 6D hyperspherical Schrodinger ground state tuned to exact B_3 and AV18+UIX r_M."""
    rho = np.linspace(rho_max / N, rho_max, N)
    dr = rho[1] - rho[0]
    kin = HC**2 / (2.0 * M_NUC)
    diag_kin = kin * (2.0 / dr**2 + 15.0 / (4.0 * rho**2))
    off = -kin / dr**2 * np.ones(N - 1)

    def res(params):
        V0, r0 = params
        if V0 <= 0 or r0 <= 0.3 or r0 > 10.0:
            return [1e6, 1e6]
        ev, ec = eigh_tridiagonal(diag_kin - V0 * np.exp(-(rho / r0)**2), off, select="i", select_range=(0, 0))
        u = ec[:, 0]
        P = u**2 / (np.sum(u**2) * dr)
        rm = np.sqrt(np.sum(P * rho**2) * dr / 3.0)
        return [ev[0] + B_target, rm - rm_target]

    sol = root(res, [75.0, 2.7], method="hybr")
    V0, r0 = sol.x
    ev, ec = eigh_tridiagonal(diag_kin - V0 * np.exp(-(rho / r0)**2), off, select="i", select_range=(0, 0))
    u = ec[:, 0]
    if u[20] < 0:
        u = -u
    u /= np.sqrt(np.sum(u**2) * dr)
    rm = float(np.sqrt(np.sum(u**2 * rho**2) * dr / 3.0))
    return rho, dr, u, float(-ev[0]), rm, float(V0), float(r0)


def congleton_u(Q, a, r):
    """Overflow-free exact Fourier-transformed Congleton radial wavefunction u(r) = sqrt(4 pi) r phi(r)."""
    u1 = a / Q - 0.5 * Q * r
    u2 = a / Q + 0.5 * Q * r
    t1 = np.empty_like(r)
    m_pos = u1 >= 0
    t1[m_pos] = np.exp(-0.25 * Q**2 * r[m_pos]**2) * erfcx(u1[m_pos])
    t1[~m_pos] = 2.0 * np.exp((a / Q)**2 - a * r[~m_pos]) - np.exp(-0.25 * Q**2 * r[~m_pos]**2) * erfcx(-u1[~m_pos])
    t2 = np.exp(-0.25 * Q**2 * r**2) * erfcx(u2)
    u = t1 - t2
    u /= np.sqrt(np.sum(u**2) * (r[1] - r[0]))
    return u


def S_hulthen_smooth(R, a=0.2316, b=1.38):
    pref = 2.0 * np.sqrt(np.pi) * R * (a * b * (a + b)) / (a - b)**2
    return float(pref * (erfcx(2 * a * R) - 2.0 * erfcx((a + b) * R) + erfcx(2 * b * R)))


def run_section_3(mesons, baryons):
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3A (3-SECTOR TRUNCATION), FULL 78-SPECIES CSM & 2026 CLASH")
    print("=" * 78)

    # 3A.1 Three-sector canonical truncation theorem (N, Y, K only)
    verify_theorem_3A_upper_bound_proof()
    nN_ch, nY_ch, nK_ch, nXi_ch, nOm_ch = hrgs_5sec_densities(T_CH, mesons, baryons)
    print("\n[3A.1-Theorem 3A (Three-Sector Truncation: N(1,0), Y(1,-1), K(0,+1) Only)]:")
    print("  Exact rational Fourier-torus factorization (deg <= 8) & Abel partial-sum checks: PASSED")
    r_lo = canonical_2D_S3_3sec(0.04642 * 1e-3, 0.04642 * 10.0, 0.04642 * 1e-3)
    r_hi = canonical_2D_S3_3sec(21.54 * 1e-3, 21.54 * 10.0, 21.54 * 1e-3)
    assert 1.0 < r_lo < r_hi < 3.0
    print("  [3-sector non-monotonicity counterexample (n_N, n_Y, n_K) = (1e-3, 10, 1e-3)]:")
    print(f"    V_c = 0.04642 -> R3 = {r_lo:.6f}  <  V_c = 21.54 -> R3 = {r_hi:.6f} (strictly in (1, 3), non-monotonic)")

    # 3A.2 Full 78-species 5-sector (N, Y, K, Xi, Omega) exact (B, S) analysis & reviewer counterexamples
    verify_5sec_exact_polynomial_identities()
    print("\n[3A.2-Full 78-Species 5-Sector Canonical (B,S) Analysis (Including Xi(1,-2) & Omega(1,-3))]:")
    print("  Exact 5-sector degree-6 rational checks (O(V_c) Xi cancellation & -1/8 xN xY^4 xOm term): PASSED")

    # Reproduce BOTH reviewer counterexamples via independent 2D Fourier AND exact Bessel summation!
    ce_xi = (0.01, 1.0, 0.01, 1.0, 0.0)
    ce_om = (0.01, 1.0, 0.01, 0.0, 1.0)
    r_xi_F = (canonical_2D_Z_5sec_fourier(3, -1, *ce_xi, Ng=128) * canonical_2D_Z_5sec_fourier(1, 0, *ce_xi, Ng=128)) / (
              canonical_2D_Z_5sec_fourier(1, -1, *ce_xi, Ng=128) * canonical_2D_Z_5sec_fourier(3, 0, *ce_xi, Ng=128))
    r_xi_B = (canonical_2D_Z_5sec_bessel(3, -1, *ce_xi) * canonical_2D_Z_5sec_bessel(1, 0, *ce_xi)) / (
              canonical_2D_Z_5sec_bessel(1, -1, *ce_xi) * canonical_2D_Z_5sec_bessel(3, 0, *ce_xi))
    r_om_F = (canonical_2D_Z_5sec_fourier(3, -1, *ce_om, Ng=128) * canonical_2D_Z_5sec_fourier(1, 0, *ce_om, Ng=128)) / (
              canonical_2D_Z_5sec_fourier(1, -1, *ce_om, Ng=128) * canonical_2D_Z_5sec_fourier(3, 0, *ce_om, Ng=128))
    r_om_B = (canonical_2D_Z_5sec_bessel(3, -1, *ce_om) * canonical_2D_Z_5sec_bessel(1, 0, *ce_om)) / (
              canonical_2D_Z_5sec_bessel(1, -1, *ce_om) * canonical_2D_Z_5sec_bessel(3, 0, *ce_om))
    assert abs(r_xi_F - r_xi_B) < 1e-11 and abs(r_xi_F - 4.2524293) < 1e-5 and r_xi_F > 3.0
    assert abs(r_om_F - r_om_B) < 1e-12 and abs(r_om_F - 0.5365650) < 1e-5 and r_om_F < 1.0
    # Pure (Y, Xi) limit check -> 9 as x -> 0+
    x_p = 0.01
    r_pure_yxi = (ive(5, 2*x_p)*ive(2, 2*x_p)/(ive(1, 2*x_p)*ive(6, 2*x_p))) * (ive(2, 2*x_p)*ive(1, 2*x_p)/(ive(0, 2*x_p)*ive(3, 2*x_p)))
    assert abs(r_pure_yxi - 9.0) < 1e-3
    print("  [Counterexamples showing 1 < R3 < 3 FAILS for arbitrary positive (n_N,n_Y,n_K,n_Xi,n_Om)]:")
    print(f"    V_c*(n_N,n_Y,n_K,n_Xi,n_Om) = (0.01,1,0.01,1,0) -> R3 = {r_xi_F:.6f} (> 3; Fourier-Bessel diff {abs(r_xi_F-r_xi_B):.1e})")
    print(f"      (Pure (Y,Xi) limit x_N=x_K=x_Om=0, x_Y=x_Xi=0.01 -> R3 = {r_pure_yxi:.6f} -> 9 as x -> 0+)")
    print(f"    V_c*(n_N,n_Y,n_K,n_Xi,n_Om) = (0.01,1,0.01,0,1) -> R3 = {r_om_F:.6f} (< 1; Fourier-Bessel diff {abs(r_om_F-r_om_B):.1e})")

    # Exact small-Vc O(Vc^2) and large-Vc O(1/Vc) analytical checks at T_ch = 156.5 MeV
    Vc_tiny = 1e-4
    r3_tiny = canonical_2D_S3_3sec(Vc_tiny * nN_ch, Vc_tiny * nY_ch, Vc_tiny * nK_ch)
    r5_tiny = canonical_2D_S3_5sec(Vc_tiny * nN_ch, Vc_tiny * nY_ch, Vc_tiny * nK_ch, Vc_tiny * nXi_ch, Vc_tiny * nOm_ch)
    s3_lin = 3.0 - nK_ch * (2.0 * nN_ch / nY_ch + 3.0 * nY_ch / nN_ch) * Vc_tiny
    dc2_ana = (2.0 * nN_ch * nK_ch**2 * nXi_ch / nY_ch**2
               - 3.0 * nK_ch**2 * nXi_ch / nN_ch
               - 2.0 * nN_ch * nXi_ch
               - 2.0 * nY_ch**2 * nXi_ch / nN_ch
               - 2.0 * nN_ch * nXi_ch * nOm_ch / nY_ch
               - 3.0 * nY_ch * nXi_ch * nOm_ch / nN_ch
               - (11.0 / 4.0) * nY_ch**3 * nOm_ch / nN_ch**2)
    dc2_num = (r5_tiny - r3_tiny) / (Vc_tiny**2)
    assert abs(r3_tiny - s3_lin) < 1e-9 and abs(r5_tiny - s3_lin) < 1e-9
    assert abs(dc2_num - dc2_ana) / abs(dc2_ana) < 1e-4

    def c1_2d(nN, nY, nK, nXi, nOm):
        chi = np.array([[2.0 * (nN + nY + nXi + nOm), 2.0 * (nY + 2.0 * nXi + 3.0 * nOm)],
                        [2.0 * (nY + 2.0 * nXi + 3.0 * nOm), 2.0 * (nK + nY + 4.0 * nXi + 9.0 * nOm)]])
        return float(2.0 * chi[0, 1] / np.linalg.det(chi))

    c1_3s = c1_2d(nN_ch, nY_ch, nK_ch, 0.0, 0.0)
    c1_5s = c1_2d(nN_ch, nY_ch, nK_ch, nXi_ch, nOm_ch)

    chi3 = np.zeros((3, 3))
    for _, m, gs, charges, S_val, _, _ in mesons:
        for q in charges:
            n1 = thermal_density(m, gs, T_CH) * (2.0 if S_val != 0 else 1.0)
            v = np.array([0.0, float(S_val), float(q)])
            chi3 += n1 * np.outer(v, v)
    for _, m, gs, charges, S_val, _, _, _ in baryons:
        for q in charges:
            n1 = 2.0 * thermal_density(m, gs, T_CH)
            v = np.array([1.0, float(S_val), float(q)])
            chi3 += n1 * np.outer(v, v)
    chi3_inv = np.linalg.inv(chi3)
    def qf3(vec):
        v = np.array(vec, dtype=float)
        return float(v @ (chi3_inv @ v))
    c1_3d = -0.5 * (qf3([3, -1, 1]) + qf3([1, 0, 1]) - qf3([1, -1, 0]) - qf3([3, 0, 2]))
    assert abs(c1_3d - c1_5s) < 1e-12, f"Isospin large-Vc identity failed: {c1_3d} vs {c1_5s}"

    print(f"  Physical 78-species HRG densities at T_ch = {T_CH:.1f} MeV (fm^-3):")
    print(f"    n_N = {nN_ch:.5f}, n_Y = {nY_ch:.5f}, n_K = {nK_ch:.5f}, n_Xi = {nXi_ch:.6f} ({nXi_ch/nY_ch:.4f} n_Y), n_Om = {nOm_ch:.7f} ({nOm_ch/nY_ch:.5f} n_Y)")
    print(f"  Small-V_c asymptote (V_c = 1e-4 fm^3): R3_3sec = {r3_tiny:.8f}, R3_5sec = {r5_tiny:.8f} (analytic O(V_c) = {s3_lin:.8f})")
    print(f"    Exact O(V_c^2) multi-strange shift: Delta_c2(analytic) = {dc2_ana:.6e}, numerical = {dc2_num:.6e} fm^-6")
    print(f"  Large-V_c 1/V_c coeff (T_ch=156.5 MeV): 3-sec = {c1_3s:.4f}, full 5-sec = {c1_5s:.4f}, full 3D(B,S,Q) = {c1_3d:.4f} fm^3 (exact isospin match!)")

    # Cross-check exact Bessel vs Fourier/window for 5-sector at T_ch = 156.5 MeV
    max_fb_err = 0.0
    for Vc_chk in [10.0, 25.0, 100.0]:
        args = (Vc_chk * nN_ch, Vc_chk * nY_ch, Vc_chk * nK_ch, Vc_chk * nXi_ch, Vc_chk * nOm_ch)
        rb = (canonical_2D_Z_5sec_bessel(3, -1, *args) * canonical_2D_Z_5sec_bessel(1, 0, *args)) / (
              canonical_2D_Z_5sec_bessel(1, -1, *args) * canonical_2D_Z_5sec_bessel(3, 0, *args))
        rf = canonical_2D_S3_5sec(*args)
        max_fb_err = max(max_fb_err, abs(rb - rf))
    assert max_fb_err < 1e-12
    print(f"  Bessel vs 2D-Fourier cross-check on 5-sector HRG (V_c = 10, 25, 100 fm^3): max diff = {max_fb_err:.2e}")

    # Dense numerical scan across physical freeze-out temperatures T_ch in [140, 175] MeV x V_c in [1e-3, 1e4] fm^3
    T_scan = sorted(set(list(np.arange(140.0, 175.5, 1.0)) + [156.5]))
    Vc_scan = np.geomspace(1e-3, 1e4, 100)
    g_min = (1e9, 0.0, 0.0)
    g_max = (-1e9, 0.0, 0.0)
    max_abs_sh = (0.0, 0.0, 0.0, 0.0, 0.0)
    max_rel_sh = (0.0, 0.0, 0.0)
    min_sh = 1e9
    all_mono = True
    for T in T_scan:
        nN, nY, nK, nXi, nOm = hrgs_5sec_densities(T, mesons, baryons)
        r5s = [canonical_2D_S3_5sec(v * nN, v * nY, v * nK, v * nXi, v * nOm) for v in Vc_scan]
        r3s = [canonical_2D_S3_3sec(v * nN, v * nY, v * nK) for v in Vc_scan]
        assert all(1.0 < r < 3.0 for r in r5s)
        mono = all(r5s[i] > r5s[i + 1] - 1e-11 for i in range(len(r5s) - 1))
        all_mono = all_mono and mono
        for v, r5, r3 in zip(Vc_scan, r5s, r3s):
            if r5 < g_min[0]:
                g_min = (r5, T, v)
            if r5 > g_max[0]:
                g_max = (r5, T, v)
            d = r5 - r3
            min_sh = min(min_sh, d)
            if abs(d) > abs(max_abs_sh[0]):
                max_abs_sh = (d, T, v, r3, r5)
            rd = d / r3
            if abs(rd) > abs(max_rel_sh[0]):
                max_rel_sh = (rd, T, v)
    assert all_mono and min_sh > 0.0 and g_min[0] > 1.0 and g_max[0] < 3.0
    print(f"\n  [Full 78-Species Numerical Scan: 37 temps T_ch in [140, 175] MeV x 100 V_c in [1e-3, 1e4] fm^3 (3700 pts)]:")
    print(f"    Global min R3_5sec = {g_min[0]:.6f} (at T={g_min[1]:.1f} MeV, V_c={g_min[2]:.0f} fm^3; strictly > 1)")
    print(f"    Global max R3_5sec = {g_max[0]:.7f} (at T={g_max[1]:.1f} MeV, V_c={g_max[2]:.3f} fm^3; strictly < 3)")
    print(f"    Monotonically decreasing in V_c for ALL T in [140, 175] MeV: {all_mono}")
    print(f"    Xi+Omega shift (R3_5sec - R3_3sec) strictly > 0 everywhere (min = {min_sh:+.2e}):")
    print(f"      Max abs shift = {max_abs_sh[0]:+.5f} at T={max_abs_sh[1]:.1f} MeV, V_c={max_abs_sh[2]:.2f} fm^3 ({max_abs_sh[3]:.5f} -> {max_abs_sh[4]:.5f})")
    print(f"      Max rel shift = {100*max_rel_sh[0]:+.2f}% at T={max_rel_sh[1]:.1f} MeV, V_c={max_rel_sh[2]:.2f} fm^3")

    # Full 78-species benchmark table at T_ch = 156.5 MeV: 3-sector vs full 5-sector vs full 3D (B,S,Q)
    print("\n  Physical HRG canonical ratios at T_ch = 156.5 MeV (3-sector vs full 5-sector vs full 3D BSQ):")
    print("  System       V_c(fm^3)  S3_3sec   S3_5sec  (Xi+Om)   S3_3D(BSQ)  (NtNp/Nd2)_3D  (d/p)_3D  (3LH/L)_3D")
    prev_3s = prev_5s = prev_3d = 3.0
    for label, Vc in [("Small-Vc", 0.5), ("Very-sm", 5.0), ("pp MB", 17.7), ("Iso 40-80", 77.2),
                      ("pp HM", 79.2), ("Iso 0-10", 710.0), ("PbPb 0-10", 4539.6)]:
        s3_3s = canonical_2D_S3_3sec(Vc * nN_ch, Vc * nY_ch, Vc * nK_ch)
        s3_5s = canonical_2D_S3_5sec(Vc * nN_ch, Vc * nY_ch, Vc * nK_ch, Vc * nXi_ch, Vc * nOm_ch)
        assert 1.0 < s3_3s < s3_5s < 3.0 and s3_3s < prev_3s and s3_5s < prev_5s
        prev_3s, prev_5s = s3_3s, s3_5s
        if Vc <= 1000.0:
            s3_3d, nt_3d, dp_3d, hl_3d, _ = canonical_3D_BSQ_ratio(Vc, T_CH, mesons, baryons)
            assert 1.0 < s3_3d < prev_3d + 1e-6
            prev_3d = s3_3d
            print(f"  {label:10s}  {Vc:8.1f}    {s3_3s:7.5f}   {s3_5s:7.5f}  {s3_5s-s3_3s:+7.5f}    {s3_3d:7.5f}       {nt_3d:7.5f}   {dp_3d:7.5f}     {hl_3d:7.5f}")
        else:
            s3_3d_as = np.exp(-0.5 / Vc * (qf3([3, -1, 1]) + qf3([1, 0, 1]) - qf3([1, -1, 0]) - qf3([3, 0, 2])))
            nt_3d_as = np.exp(-0.5 / Vc * (qf3([3, 0, 1]) + qf3([1, 0, 1]) - 2 * qf3([2, 0, 1])))
            dp_3d_as = np.exp(-0.5 / Vc * (qf3([2, 0, 1]) - qf3([1, 0, 1])))
            hl_3d_as = np.exp(-0.5 / Vc * (qf3([3, -1, 1]) - qf3([1, -1, 0])))
            assert 1.0 < s3_3d_as < prev_3d
            print(f"  {label:10s}  {Vc:8.1f}    {s3_3s:7.5f}   {s3_5s:7.5f}  {s3_5s-s3_3s:+7.5f}    {s3_3d_as:7.5f}       {nt_3d_as:7.5f}   {dp_3d_as:7.5f}     {hl_3d_as:7.5f}")

    # Full 78-species 3D (B,S,Q) temperature scan
    print("\n  Full 78-species 3D (B,S,Q) scan across T_ch in [140, 175] MeV (exact V_c -> 0+ limit & finite V_c):")
    print("  T_ch(MeV)  R3_3D(0+)   V_c=0.5   V_c=5.0  V_c=17.7  V_c=79.2  V_c=500.0  Monotone?")
    for T in [140.0, 150.0, 156.5, 165.0, 175.0]:
        lim0 = canonical_3D_BSQ_lim0(T, baryons)
        vals = [canonical_3D_BSQ_ratio(v, T, mesons, baryons)[0] for v in [0.5, 5.0, 17.7, 79.2, 500.0]]
        mono = lim0 > vals[0] > vals[1] > vals[2] > vals[3] > vals[4] > 1.0
        assert mono and lim0 < 3.0
        print(f"    {T:5.1f}     {lim0:7.5f}   {vals[0]:7.5f}   {vals[1]:7.5f}   {vals[2]:7.5f}   {vals[3]:7.5f}    {vals[4]:7.5f}     {mono}")

    # 3B. Quantitative Diagnosis of All Three 2026 Artifacts
    print("\n[3B-Diagnosis of the 2026 Three-Way Clash]")
    T0, T1, M_t, q_t = 0.0806, 0.0830, 67.3, 3.33
    print("  (i) ALICE 2604.07949 (R_2604) vs Sun-Ko-Donigus (R_SKD) vs true femtoscopic R_inv (2505.01061):")
    print("      System       <dNch/deta>  R_inv(fm)  R_2604(fm)  R_2604/R_inv  R_SKD(fm)  R_SKD/R_inv")
    for name, mult in [("pp MB", 6.9), ("p-Pb 0-40%", 29.0), ("pp HM", 30.8),
                       ("Iso 0-10%", 276.0), ("PbPb 0-10%", 1765.0)]:
        R_inv = 0.428 * mult**(1.0 / 3.0) - 0.05
        R_2604 = 0.40 + 0.62 * mult**0.38
        TK = T0 + T1 * (1.0 + (q_t - 1.0) * mult / M_t)**(-1.0 / (q_t - 1.0))
        R_skd = ((3.0 * 0.0223 * mult) / (4.0 * 4.0e-3 * (M_NUC / 1e3 * TK)**1.5))**(1.0 / 3.0) * HC_GEV
        print(f"      {name:11s}     {mult:6.1f}      {R_inv:5.2f}       {R_2604:5.2f}          {R_2604/R_inv:4.2f}      {R_skd:5.2f}         {R_skd/R_inv:4.2f}")
    print(f"      Un-inflating ALICE Gaussian r_dL = 9.54 fm -> {9.54/2.25:.2f} fm (by 2.25) / {9.54/(2.68/1.29):.2f} fm (at pp HM)")
    print("      Compare STAR 2607.28113 free Gaussian fit: 4.69 (+0.56/-0.44) fm (4.2 sigma tension with B_Lambda)!")

    r_mu = np.linspace(1e-3, 70.0, 12000)
    dr_mu = r_mu[1] - r_mu[0]
    u_h_mu = np.exp(-0.2316 * r_mu) - np.exp(-1.38 * r_mu)
    P_d_mu = u_h_mu**2 / (np.sum(u_h_mu**2) * dr_mu)
    u_c_mu = congleton_u(1.17, 0.068, r_mu)
    P_c_mu = u_c_mu**2 / (np.sum(u_c_mu**2) * dr_mu)

    print("\n  (ii) Andronic et al. 2610.01289 exact Muller spatial factor S_i^Muller(V_{dy=1}) vs full 5-sector CSM double-counting:")
    print("       System       V(fm^3)  R_V(fm)  S_d^Muller  S_3LH^Muller  (3LH/L)_GC*S_Muller  (3LH/L)_CSM5*S_Muller")
    h3l_L_GC_smat = 4.2e-6
    for name, mult in [("pp MB", 6.9), ("pp HM", 30.8), ("PbPb 30-50%", 415.0), ("PbPb 0-10%", 1765.0)]:
        V = 2.572 * mult
        RV = (3.0 * V / (4.0 * np.pi))**(1.0 / 3.0)
        w = np.where(r_mu < 2.0 * RV, 1.0 - 0.75 * (r_mu / RV) + 0.0625 * (r_mu / RV)**3, 0.0)
        Sd_M = float(np.sum(P_d_mu * w) * dr_mu)
        Sc_M = float(np.sum(P_c_mu * w) * dr_mu)
        S3LH_M = Sd_M * Sc_M
        csm_hl = canonical_2D_Z_5sec_fourier(3, -1, V * nN_ch, V * nY_ch, V * nK_ch, V * nXi_ch, V * nOm_ch) / (
                 canonical_2D_Z_5sec_fourier(1, -1, V * nN_ch, V * nY_ch, V * nK_ch, V * nXi_ch, V * nOm_ch))
        print(f"       {name:11s}  {V:6.1f}   {RV:5.2f}      {Sd_M:6.4f}        {S3LH_M:6.4f}             {h3l_L_GC_smat*S3LH_M:8.2e}               {h3l_L_GC_smat*csm_hl*S3LH_M:8.2e}")

    # 3C. Full Quantum Wigner Evaluation (Both 2-Body Congleton and 3-Body EFT Variants!)
    print("\n[3C-Exact 3D+6D Full Quantum Wigner Evaluation (Both 2-Body Congleton & 3-Body EFT)]")
    N_d3 = 600
    dr_d = 24.0 / N_d3
    r_d = np.arange(1, N_d3 + 1) * dr_d
    mu_d = 0.5 * M_NUC
    V_mt3 = 1438.72 * np.exp(-3.11 * r_d) / r_d - 626.885 * np.exp(-1.55 * r_d) / r_d
    _, u_mt3 = solve_radial_ground_state(r_d, V_mt3, mu_d)

    rho_he, dr_he, u_he, B_he, rm_he, V0_he, r0_he = solve_6d_hyperspherical(7.718, 1.715, 20.0, 450)
    rho_t, dr_t, u_t, B_t, rm_t, V0_t, r0_t = solve_6d_hyperspherical(8.482, 1.683, 20.0, 450)
    print(f"  Exact 6D 3He eigenstate (AV18+UIX match): B={B_he:.3f} MeV, r_M={rm_he:.4f} fm (V0={V0_he:.2f} MeV, rho0={r0_he:.3f} fm)")
    print(f"  Exact 6D 3H  eigenstate (AV18+UIX match): B={B_t:.3f} MeV, r_M={rm_t:.4f} fm (V0={V0_t:.2f} MeV, rho0={r0_t:.3f} fm)")

    b_g3 = 3.2
    u_g3 = np.sqrt(4.0 / (np.sqrt(np.pi) * b_g3**3)) * r_d * np.exp(-r_d**2 / (2 * b_g3**2))
    u_g3 /= np.sqrt(np.sum(u_g3**2) * dr_d)
    ar3, bk3 = 1.0 / (4 * 1.5**2), HC**2 / (2 * mu_d * 140.0)
    err3 = abs(S_wigner_3d(u_g3, r_d, dr_d, ar3, bk3) - (1 + b_g3**2 * ar3)**(-1.5) * (1 + bk3 / b_g3**2)**(-1.5))
    b_g6 = 1.715
    u_g6 = np.sqrt(2.0 / b_g6**6) * rho_he**(2.5) * np.exp(-rho_he**2 / (2 * b_g6**2))
    u_g6 /= np.sqrt(np.sum(u_g6**2) * dr_he)
    ar6, bk6 = 1.0 / (2 * 1.5**2), HC**2 / (2 * M_NUC * 130.0)
    err6 = abs(S_wigner_6d(u_g6, rho_he, dr_he, ar6, bk6) - (1 + b_g6**2 * ar6)**(-3.0) * (1 + bk6 / b_g6**2)**(-3.0))
    assert err3 < 1e-6 and err6 < 1e-10
    print(f"  Full quantum Wigner kernel self-checks vs analytic Gaussians: 3D err={err3:.2e}, 6D err={err6:.2e}")

    r_c = np.linspace(0.03, 60.0, 550)
    dr_c = r_c[1] - r_c[0]
    u_c_2b = congleton_u(1.17, 0.068, r_c)
    u_c_eft = congleton_u(2.50, 0.068, r_c)
    rrms_2b = float(np.sqrt(np.sum(u_c_2b**2 * r_c**2) * dr_c))
    rrms_eft = float(np.sqrt(np.sum(u_c_eft**2 * r_c**2) * dr_c))
    print(f"  Congleton 2-body (1.17, 0.068): r_dL_rms = {rrms_2b:.2f} fm, P(r<3fm) = {np.sum(u_c_2b[r_c<3]**2)*dr_c:.3f}")
    print(f"  Congleton 3b-EFT (2.50, 0.068): r_dL_rms = {rrms_eft:.2f} fm, P(r<3fm) = {np.sum(u_c_eft[r_c<3]**2)*dr_c:.3f}")

    mu_dL = (M_D * M_LAM) / (M_D + M_LAM)
    pref_nt = 2.0 / (3.0 * np.sqrt(3.0))
    lam_S3 = 0.73

    print("\n  System         mult  R_inv  T_K |  S3_cons(2b) S3_cons(EFT) S3_STAR_mix S3_Gauss | NtNp/Nd2_cons STAR_HulG Gauss_GG")
    pred_table = {}
    for name, mult in [("pp MB", 6.9), ("pp HM", 30.8), ("Iso 40-80%", 30.0), ("Iso 20-40%", 107.0),
                       ("Iso 10-20%", 188.0), ("Iso 0-10%", 276.0), ("PbPb 30-50%", 415.0),
                       ("PbPb 10-30%", 966.0), ("PbPb 0-10%", 1765.0)]:
        R = 0.428 * mult**(1.0 / 3.0) - 0.05
        TK_MeV = 1e3 * (T0 + T1 * (1.0 + (q_t - 1.0) * mult / M_t)**(-1.0 / (q_t - 1.0)))
        bk_d = HC**2 / (2.0 * mu_d * TK_MeV)
        bk_6 = HC**2 / (2.0 * M_NUC * TK_MeV)
        bk_dL = HC**2 / (2.0 * mu_dL * TK_MeV)
        Sd_mt3 = S_wigner_3d(u_mt3, r_d, dr_d, 1.0 / (4.0 * R**2), bk_d)
        St_6d = S_wigner_6d(u_t, rho_t, dr_t, 1.0 / (2.0 * R**2), bk_6)
        She_6d = S_wigner_6d(u_he, rho_he, dr_he, 1.0 / (2.0 * R**2), bk_6)
        Sc_2b = S_wigner_3d(u_c_2b, r_c, dr_c, 1.0 / (3.0 * R**2), bk_dL)
        Sc_eft = S_wigner_3d(u_c_eft, r_c, dr_c, 1.0 / (3.0 * R**2), bk_dL)

        s3_2b = lam_S3 * (Sd_mt3 * Sc_2b) / She_6d
        s3_eft = lam_S3 * (Sd_mt3 * Sc_eft) / She_6d
        nt_cons = pref_nt * St_6d / (Sd_mt3**2)

        Sd_hul_bel = S_hulthen_smooth(R, 0.20, 1.56)
        Sd_G_bel = (1.0 + 3.5**2 / (4.0 * R**2))**(-1.5)
        St_G_star = (1.0 + 1.77**2 / (2.0 * R**2))**(-3.0)
        She_G_star = (1.0 + 1.97**2 / (2.0 * R**2))**(-3.0)
        Sc_eft_sm = float(np.sum(u_c_eft**2 * np.exp(-r_c**2 / (3.0 * R**2))) * dr_c)
        Spn_bel = (1.0 + 1.52**2 / (2.0 * R**2))**(-1.5)
        S3LH_G = Spn_bel * (1.0 + (9.8 * 2.0 / 3.0)**2 / (2.0 * R**2))**(-1.5)
        s3_star_mix = lam_S3 * (Spn_bel * Sc_eft_sm) / She_G_star
        s3_gauss = lam_S3 * S3LH_G / She_G_star
        nt_star_hg = pref_nt * St_G_star / (Sd_hul_bel**2)
        nt_gg = pref_nt * St_G_star / (Sd_G_bel**2)

        pred_table[name] = (s3_2b, s3_eft, s3_star_mix, s3_gauss, nt_cons, nt_star_hg, nt_gg)
        print(f"  {name:12s} {mult:6.1f}  {R:5.2f} {TK_MeV:4.0f} |       {s3_2b:6.3f}       {s3_eft:6.3f}      {s3_star_mix:6.3f}   {s3_gauss:6.3f} |        {nt_cons:6.3f}    {nt_star_hg:6.3f}   {nt_gg:6.3f}")

    s3_ppMB_val = (2.1e-8 / 2.4e-7) / (0.1807 / 0.2750)
    s3_ppMB_err = s3_ppMB_val * np.sqrt((0.72 / 2.1)**2 + (0.50 / 2.4)**2 + (0.0102 / 0.1807)**2 + (0.0188 / 0.2750)**2)
    s3_ppHM_val = (2.4e-7 / (23.3e-7 * 30.8 / 31.5)) / 0.730
    s3_ppHM_err = s3_ppHM_val * np.sqrt((0.58 / 2.4)**2 + (3.16 / 23.3)**2 + (0.070 / 0.730)**2)
    s3_PbPb276_val, s3_PbPb276_err = 0.57, 0.17
    nt_ppHM_val = (25e-7 * 0.80) / (19.33e-4)**2
    nt_ppHM_err = nt_ppHM_val * np.sqrt((4.47 / 25)**2 + (0.051 / 0.80)**2 + (2 * 1.25 / 19.33)**2)

    sig_mb_2b = abs(s3_ppMB_val - pred_table["pp MB"][0]) / s3_ppMB_err
    sig_mb_eft = abs(s3_ppMB_val - pred_table["pp MB"][1]) / s3_ppMB_err
    sig_hm_2b = abs(s3_ppHM_val - pred_table["pp HM"][0]) / s3_ppHM_err
    sig_hm_eft = abs(s3_ppHM_val - pred_table["pp HM"][1]) / s3_ppHM_err
    sig_pb_2b = abs(s3_PbPb276_val - pred_table["PbPb 0-10%"][0]) / s3_PbPb276_err
    sig_pb_eft = abs(s3_PbPb276_val - pred_table["PbPb 0-10%"][1]) / s3_PbPb276_err
    sig_nt_hm = abs(nt_ppHM_val - pred_table["pp HM"][4]) / nt_ppHM_err

    print("\n  Verbatim ALICE benchmark values (propagated stat+syst) -- showing BOTH 2b Congleton & 3b EFT:")
    print(f"    ALICE pp MB  S3        = {s3_ppMB_val:.3f} +/- {s3_ppMB_err:.3f}  | Cons(2b)={pred_table['pp MB'][0]:.3f} ({sig_mb_2b:.2f} sigma), Cons(EFT)={pred_table['pp MB'][1]:.3f} ({sig_mb_eft:.2f} sigma), STAR_mix={pred_table['pp MB'][2]:.3f} ({abs(s3_ppMB_val-pred_table['pp MB'][2])/s3_ppMB_err:.1f} sigma)")
    print(f"    ALICE pp HM  S3        = {s3_ppHM_val:.3f} +/- {s3_ppHM_err:.3f}  | Cons(2b)={pred_table['pp HM'][0]:.3f} ({sig_hm_2b:.2f} sigma), Cons(EFT)={pred_table['pp HM'][1]:.3f} ({sig_hm_eft:.2f} sigma), STAR_mix={pred_table['pp HM'][2]:.3f} ({abs(s3_ppHM_val-pred_table['pp HM'][2])/s3_ppHM_err:.1f} sigma)")
    print(f"    ALICE PbPb   S3 (2.76) = {s3_PbPb276_val:.3f} +/- {s3_PbPb276_err:.3f}  | Cons(2b)={pred_table['PbPb 0-10%'][0]:.3f} ({sig_pb_2b:.2f} sigma), Cons(EFT)={pred_table['PbPb 0-10%'][1]:.3f} ({sig_pb_eft:.2f} sigma)")
    print(f"    ALICE pp HM  NtNp/Nd^2 = {nt_ppHM_val:.3f} +/- {nt_ppHM_err:.3f}  | Cons    ={pred_table['pp HM'][4]:.3f} ({sig_nt_hm:.2f} sigma), STAR_HulG={pred_table['pp HM'][5]:.3f}, Gauss_GG={pred_table['pp HM'][6]:.3f}")

    s3_seq = [pred_table[k][0] for k in ["pp MB", "Iso 40-80%", "pp HM", "Iso 20-40%", "Iso 10-20%", "Iso 0-10%", "PbPb 30-50%", "PbPb 10-30%", "PbPb 0-10%"]]
    assert all(s3_seq[i] < s3_seq[i + 1] for i in range(len(s3_seq) - 1))
    assert 2.0 < sig_mb_eft < 2.6 and 2.0 < sig_hm_eft < 2.6
    assert pred_table["pp MB"][2] > 0.80

    R_pb = 0.428 * 1765.0**(1.0 / 3.0) - 0.05
    Sd_pb = S_wigner_3d(u_mt3, r_d, dr_d, 1.0 / (4.0 * R_pb**2), HC**2 / (2.0 * mu_d * 100.0))
    She_pb = S_wigner_6d(u_he, rho_he, dr_he, 1.0 / (2.0 * R_pb**2), HC**2 / (2.0 * M_NUC * 100.0))
    Sc_pb_2b = S_wigner_3d(u_c_2b, r_c, dr_c, 1.0 / (3.0 * R_pb**2), HC**2 / (2.0 * mu_dL * 100.0))
    Sc_pb_eft = S_wigner_3d(u_c_eft, r_c, dr_c, 1.0 / (3.0 * R_pb**2), HC**2 / (2.0 * mu_dL * 100.0))
    return {"Sd_pb": Sd_pb, "She_pb": She_pb, "S3LH_pb_2b": Sd_pb * Sc_pb_2b, "S3LH_pb_eft": Sd_pb * Sc_pb_eft}


# ==============================================================================
# SECTION 4: THEOREM 4 (78-SPECIES HRG + PCE + KINETIC ODE + 3-STAGE CHRONOLOGY)
# ==============================================================================
def run_section_4(mesons, baryons, wigner_pb):
    print("\n" + "=" * 78)
    print("SECTION 4: THEOREM 4 (PDG HRG + ISENTROPIC PCE + KINETIC ODE + 3-STAGE RATIO)")
    print("=" * 78)

    def hrg_totals(T, mu_pi=0.0, mu_N=0.0, mu_K=0.0, mu_Lam=0.0):
        n_pi_tot = n_N_tot = n_N_prim = n_K_tot = n_Lam_tot = s_tot = n_pi_free = 0.0
        for name, m, gs, charges, S_val, npi_d, nK_d in mesons:
            deg = gs * len(charges) * (2 if S_val != 0 else 1)
            mu_eff = npi_d * mu_pi + nK_d * mu_K
            n_i, s_i = thermal_density_quantum(m, deg, T, mu_eff, stat=-1)
            n_pi_tot += npi_d * n_i
            n_K_tot += nK_d * n_i
            s_tot += s_i
            if name == "pi":
                n_pi_free = n_i

        for name, m, gs, charges, S_val, npi_d, dec_N, dec_L in baryons:
            deg = gs * len(charges) * 2
            if S_val == 0:
                mu_eff = mu_N + npi_d * mu_pi
            elif S_val == -1:
                mu_eff = mu_Lam + npi_d * mu_pi
            else:
                mu_eff = mu_Lam + abs(S_val + 1) * mu_K + npi_d * mu_pi
            n_i, s_i = thermal_density_quantum(m, deg, T, mu_eff, stat=+1)
            n_pi_tot += npi_d * n_i
            n_N_tot += dec_N * n_i
            n_Lam_tot += dec_L * n_i
            s_tot += s_i
            if name == "N":
                n_N_prim = n_i

        return {
            "n_pi_tot": n_pi_tot, "n_pi_free": n_pi_free,
            "n_N_tot": n_N_tot, "n_N_prim": n_N_prim,
            "n_K_tot": n_K_tot, "n_Lam_tot": n_Lam_tot,
            "s_tot": s_tot
        }

    ch = hrg_totals(T_CH, 0.0, 0.0, 0.0, 0.0)
    f_res = ch["n_N_prim"] / ch["n_N_tot"]
    F_res_d = 1.0 - f_res**2
    n_p_tot_ch = ch["n_N_tot"] / 4.0
    n_p_prim_ch = ch["n_N_prim"] / 4.0
    n_d_ch = thermal_density(M_D, 3, T_CH, 0.0)
    n_t_ch = thermal_density(M_T, 2, T_CH, 0.0)
    n_he3_ch = thermal_density(M_HE3, 2, T_CH, 0.0)
    n_he4_ch = thermal_density(M_HE4, 1, T_CH, 0.0)

    d_p_shm = n_d_ch / n_p_tot_ch
    he3_p_shm = n_he3_ch / n_p_tot_ch
    he4_p_shm = n_he4_ch / n_p_tot_ch
    NtNp_Nd2_stage1 = (n_t_ch * n_p_tot_ch) / (n_d_ch**2)
    NtNp_Nd2_prim = (n_t_ch * n_p_prim_ch) / (n_d_ch**2)

    print(f"\n[4A-PDG 78-Species HRG at T_ch = {T_CH:.1f} MeV]:")
    print(f"  Primordial nucleon fraction f_res = n_p^prim / n_p^tot = {f_res:.4f}")
    print(f"  Exact resonance-fed deuteron fraction F_res^d = 1 - f_res^2 = {100*F_res_d:.2f}% (ALICE Nature 2025: 88.9 +/- 6.3%, {abs(100*F_res_d - 88.9)/6.3:.2f} sigma)")
    print(f"  SHM grand-canonical ratios: d/p = {d_p_shm:.4e}, 3He/p = {he3_p_shm:.4e}, 4He/p = {he4_p_shm:.4e}")
    print(f"  Exact SHM N_t*N_p/N_d^2 (Stage 1, total p) = {NtNp_Nd2_stage1:.4f} (primordial only = {NtNp_Nd2_prim:.4f}, ratio = 1/f_res = {1/f_res:.3f})")
    assert abs(100 * F_res_d - 88.9) < 6.3

    ratios_ch = (ch["n_pi_tot"] / ch["s_tot"], ch["n_N_tot"] / ch["s_tot"],
                 ch["n_K_tot"] / ch["s_tot"], ch["n_Lam_tot"] / ch["s_tot"])

    def solve_pce_at_T(T, guess=(40.0, 150.0, 40.0, 150.0)):
        def eqs(mus):
            res = hrg_totals(T, mus[0], mus[1], mus[2], mus[3])
            s = res["s_tot"]
            return [res["n_pi_tot"] / s - ratios_ch[0],
                    res["n_N_tot"] / s - ratios_ch[1],
                    res["n_K_tot"] / s - ratios_ch[2],
                    res["n_Lam_tot"] / s - ratios_ch[3]]
        sol = root(eqs, guess, method="hybr", tol=1e-11)
        assert sol.success, f"PCE failed at T={T}: {sol.message}"
        return sol.x, hrg_totals(T, *sol.x)

    T_grid = np.linspace(T_CH, 100.0, 58)
    pce_mus = []
    pce_data = []
    g_cur = np.array([0.0, 0.0, 0.0, 0.0])
    for T in T_grid:
        g_cur, res = solve_pce_at_T(T, g_cur)
        pce_mus.append(g_cur.copy())
        pce_data.append(res)
    pce_mus = np.array(pce_mus)

    print("\n[4B-Exact Isentropic PCE Evolution (T = 156.5 -> 100.0 MeV)]:")
    print("  T(MeV)  V/V_ch  mu_pi  mu_N   f_free  (d/p)/SHM  (3He/p)/SHM  (4He/p)/SHM  (NtNp/Nd2)_PCE")
    for idx in [0, 11, 21, 36, 46, 57]:
        T = T_grid[idx]
        mu_pi, mu_N, _, _ = pce_mus[idx]
        res = pce_data[idx]
        V_rel = ch["s_tot"] / res["s_tot"]
        f_free = res["n_N_prim"] / res["n_N_tot"]
        n_p_tot = res["n_N_tot"] / 4.0
        n_d_pce = thermal_density(M_D, 3, T, 2.0 * mu_N)
        n_t_pce = thermal_density(M_T, 2, T, 3.0 * mu_N)
        n_he3_pce = thermal_density(M_HE3, 2, T, 3.0 * mu_N)
        n_he4_pce = thermal_density(M_HE4, 1, T, 4.0 * mu_N)
        print(f"  {T:6.1f}  {V_rel:6.2f}  {mu_pi:5.1f}  {mu_N:5.1f}  {f_free:6.4f}     {(n_d_pce/n_p_tot)/d_p_shm:6.3f}        {(n_he3_pce/n_p_tot)/he3_p_shm:6.3f}        {(n_he4_pce/n_p_tot)/he4_p_shm:6.3f}          {(n_t_pce*n_p_tot)/(n_d_pce**2):6.3f}")

    T_kf = T_grid[-1]
    mu_N_kf = pce_mus[-1, 1]
    res_kf = pce_data[-1]
    f_free_kf = res_kf["n_N_prim"] / res_kf["n_N_tot"]
    n_p_tot_kf = res_kf["n_N_tot"] / 4.0
    n_d_kf = thermal_density(M_D, 3, T_kf, 2.0 * mu_N_kf)
    n_t_kf = thermal_density(M_T, 2, T_kf, 3.0 * mu_N_kf)
    NtNp_Nd2_stage2 = (n_t_kf * n_p_tot_kf) / (n_d_kf**2)
    NtNp_Nd2_stage3_box = NtNp_Nd2_stage2 * f_free_kf
    NtNp_Nd2_stage3_cyl = NtNp_Nd2_stage3_box * (4.0 / 3.0)

    M_DEL, GAM0, F_D = 1232.0, 117.0, 0.72

    def q_cm_piN(sqrts):
        s = sqrts**2
        lam = (s - (M_NUC + M_PI)**2) * (s - (M_NUC - M_PI)**2)
        return np.sqrt(np.maximum(0.0, lam)) / (2.0 * sqrts)

    q_del = q_cm_piN(M_DEL)

    def sigma_pid_break_mb(sqrts):
        q = q_cm_piN(sqrts)
        if q <= 1e-6:
            return 0.0
        R_bw = 1.0 / 200.0
        Gam = GAM0 * (q / q_del)**3 * (M_DEL / sqrts) * (1.0 + (R_bw * q_del)**2) / (1.0 + (R_bw * q)**2)
        s = sqrts**2
        sig_piN_fm2 = (2.0 / 3.0) * (8.0 * np.pi * (HC / q)**2) * (M_DEL * Gam)**2 / ((s - M_DEL**2)**2 + (M_DEL * Gam)**2)
        return float(2.0 * F_D * sig_piN_fm2 * 10.0)

    sig_peak = sigma_pid_break_mb(M_DEL)

    def thermal_avg_sigma_v_fm2(T):
        p = np.linspace(1.0, 1600.0, 400)
        E_pi = np.sqrt(p**2 + M_PI**2)
        v_pi = p / E_pi
        sqrts = np.sqrt(M_NUC**2 + M_PI**2 + 2.0 * M_NUC * E_pi)
        sigs = np.array([sigma_pid_break_mb(sq) for sq in sqrts])
        wt = (p**2) * np.exp(-E_pi / T)
        return float(np.sum(wt * sigs * v_pi) / np.sum(wt) / 10.0)

    tau_ch, tau_kf = 7.8, 16.5
    V_rel_grid = np.array([ch["s_tot"] / d["s_tot"] for d in pce_data])
    alpha_V = np.log(V_rel_grid[-1]) / np.log(tau_kf / tau_ch)
    tau_grid = tau_ch * (V_rel_grid**(1.0 / alpha_V))

    Gamma_grid = np.array([pce_data[i]["n_pi_free"] * thermal_avg_sigma_v_fm2(T_grid[i]) for i in range(len(T_grid))])
    Rd_pce_rel = np.array([
        (thermal_density(M_D, 3, T_grid[i], 2.0 * pce_mus[i, 1]) / (pce_data[i]["n_N_tot"] / 4.0)) / d_p_shm
        for i in range(len(T_grid))
    ])

    tau_m = float(np.interp(135.0, T_grid[::-1], tau_grid[::-1]))
    tau_fine = np.linspace(tau_m, tau_kf, 500)
    N_eq_PbPb = float(np.trapezoid(np.interp(tau_fine, tau_grid, Gamma_grid), tau_fine))

    def ode_rhs(tau, y):
        G = float(np.interp(tau, tau_grid, Gamma_grid))
        Req = float(np.interp(tau, tau_grid, Rd_pce_rel))
        return [-G * (y[0] - Req)]

    Rd_final_melted = float(solve_ivp(ode_rhs, [tau_m, tau_kf], [0.0], rtol=1e-9, atol=1e-11).y[0, -1])
    Rd_final_shm_ic = float(solve_ivp(ode_rhs, [tau_m, tau_kf], [1.0], rtol=1e-9, atol=1e-11).y[0, -1])

    def dp_of_T(T_val):
        d_hrg = hrg_totals(T_val, 0.0, 0.0, 0.0, 0.0)
        return thermal_density(M_D, 3, T_val, 0.0) / (d_hrg["n_N_tot"] / 4.0)

    T_app_pt = brentq(lambda Tv: dp_of_T(Tv) - Rd_final_melted * d_p_shm, 140.0, 180.0)
    Rd_wigner_pb = Rd_final_melted * wigner_pb["Sd_pb"]
    T_app_wigner = brentq(lambda Tv: dp_of_T(Tv) - Rd_wigner_pb * d_p_shm, 140.0, 180.0)
    rhe3_pce_kf = (thermal_density(M_HE3, 2, T_kf, 3.0 * mu_N_kf) / n_p_tot_kf) / he3_p_shm
    mu_Lam_kf = pce_mus[-1, 3]
    h3l_L_shm = thermal_density(M_H3L, 2, T_CH, 0.0) / (ch["n_Lam_tot"] / 2.0)
    rh3l_pce_kf = (thermal_density(M_H3L, 2, T_kf, 2.0 * mu_N_kf + mu_Lam_kf) / (res_kf["n_Lam_tot"] / 2.0)) / h3l_L_shm
    R_he3_wigner_pb = rhe3_pce_kf * wigner_pb["She_pb"]
    R_h3l_wigner_pb_2b = rh3l_pce_kf * wigner_pb["S3LH_pb_2b"]
    R_h3l_wigner_pb_eft = rh3l_pce_kf * wigner_pb["S3LH_pb_eft"]
    N_eq_ppHM = N_eq_PbPb * (1.95 / (tau_kf - tau_m))

    sv_135 = thermal_avg_sigma_v_fm2(135.0) * 10.0
    sv_100 = thermal_avg_sigma_v_fm2(100.0) * 10.0
    print("\n[4C-Relativistic Kinetic Regeneration from Melted State T_m = 135 MeV (Tang et al. 2612.37108)]:")
    print(f"  Delta(1232) impulse breakup cross section (F_d = {F_D}): peak = {sig_peak:.1f} mb")
    print(f"  Thermal-averaged <sigma v>: {sv_135:.1f} mb*c (T=135 MeV), {sv_100:.1f} mb*c (T=100 MeV)")
    print(f"  Pb-Pb 0-10% hadronic window: tau_m(135 MeV) = {tau_m:.2f} fm/c -> tau_kf(100 MeV) = {tau_kf:.2f} fm/c (Delta_tau = {tau_kf-tau_m:.2f} fm/c)")
    print(f"  Optical depth N_eq(Pb-Pb) = {N_eq_PbPb:.2f} => memory erasure 1 - exp(-N_eq) = {100*(1-np.exp(-N_eq_PbPb)):.1f}% (exp(-N_eq) = {np.exp(-N_eq_PbPb):.4f})")
    print(f"  Point-like PCE kinetic ODE (R_d(T_m)=0  ): R_d(T_kf)/SHM = {Rd_final_melted:.4f} (T_app^pt = {T_app_pt:.1f} MeV)")
    print(f"  Point-like PCE kinetic ODE (R_d(T_m)=1.0): R_d(T_kf)/SHM = {Rd_final_shm_ic:.4f} (only {100*abs(Rd_final_shm_ic-Rd_final_melted)/Rd_final_shm_ic:.1f}% IC memory)")
    print(f"  Exact point-like PCE ratio (3LH/L)_PCE/SHM at T_kf = 100 MeV (2*mu_N + mu_Lam): {rh3l_pce_kf:.3f}")
    print(f"  Unified Wigner-dressed Pb-Pb 0-10% (R_inv = 5.12 fm, T = 100 MeV):")
    print(f"    d/p         : {Rd_final_melted:.3f} * {wigner_pb['Sd_pb']:.4f} = {Rd_wigner_pb:.4f} x SHM  => T_app = {T_app_wigner:.1f} MeV (ALICE T_nuclei = 159 +/- 5 MeV, T_ch = 156.5 MeV)")
    print(f"    3He/p       : {rhe3_pce_kf:.3f} * {wigner_pb['She_pb']:.4f} = {R_he3_wigner_pb:.4f} x SHM")
    print(f"    3LH/L (2b)  : {rh3l_pce_kf:.3f} * {wigner_pb['S3LH_pb_2b']:.4f} = {R_h3l_wigner_pb_2b:.4f} x SHM (factor {1/R_h3l_wigner_pb_2b:.2f}x below SHM)")
    print(f"    3LH/L (EFT) : {rh3l_pce_kf:.3f} * {wigner_pb['S3LH_pb_eft']:.4f} = {R_h3l_wigner_pb_eft:.4f} x SHM (factor {1/R_h3l_wigner_pb_eft:.2f}x below SHM)")
    print(f"  HM pp hadronic window (Delta_tau = 1.95 fm/c): N_eq(pp HM) = {N_eq_ppHM:.2f} (O(1), finite-size Wigner dominates)")

    print("\n[4D-Exact 3-Stage N_t*N_p/N_d^2 Chronology Diagnostic]:")
    print(f"  Stage 1 (SHM at T_ch = 156.5 MeV, f_free = {f_res:.3f}): N_t*N_p/N_d^2 = {NtNp_Nd2_stage1:.3f} (STAR Thermal-FIST: 0.862-0.895, chi2/NDF = 374.3/4)")
    print(f"  Stage 2 (PCE at T_kf = 100.0 MeV, pre-Delta decay, f_free = {f_free_kf:.3f}): N_t*N_p/N_d^2 = {NtNp_Nd2_stage2:.3f} (still excluded)")
    print(f"  Stage 3 (post-Delta-decay final formation, f_free -> 1, locked to F_res^d = {100*F_res_d:.1f}%):")
    print(f"           Uniform box asymptote = {NtNp_Nd2_stage3_box:.3f}; 2D boost-invariant cylinder = {NtNp_Nd2_stage3_cyl:.3f} (exact 2/(3*sqrt(3)) = {2/(3*np.sqrt(3)):.4f})")
    assert 154.0 < T_app_wigner < 162.0
    assert N_eq_PbPb > 3.0
    assert NtNp_Nd2_stage1 > 0.85 and NtNp_Nd2_stage2 > 0.60 and NtNp_Nd2_stage3_cyl < 0.45


def main():
    t0 = time.time()
    mesons, baryons = build_pdg_hrg_table()
    run_section_1()
    run_section_2()
    wigner_pb = run_section_3(mesons, baryons)
    run_section_4(mesons, baryons, wigner_pb)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
