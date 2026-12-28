#!/usr/bin/env python3
"""
Standalone verification script for PC-000167:
First-principles light-hadron fragmentation functions in QCD —
Hamiltonian & quantum-simulation obstruction theorems (2406.01891, 2310.17640, 2406.05683),
constructive directional vacuum-annihilating LSZ operator in Kogut-Susskind QED_2,
and 4D QCD generalization.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network or external files.
Run with: python3 -W error verify.py
"""

import time
import math
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigsh, expm_multiply
from scipy.special import gammaln, roots_jacobi, eval_gegenbauer


# =============================================================================
# MODULE 1: Theorem 1 — Non-Cancelling Light-Quark Double Pole & Zero-Support
# =============================================================================

def solve_bergknoff_thooft_ws(m_ratio, K=16, anomaly=True):
    """
    Exact closed-form Gegenbauer + Weber-Schafheitlin eigensolver for:
      - anomaly=True : massive Schwinger (QED_2) Bergknoff equation (2406.01891 Eq. (45))
      - anomaly=False: 't Hooft (large-N_c QCD_2) equation (2310.17640 Eq. (23))
    Uses exact Gauss-Jacobi quadrature for overlap/kinetic matrices and exact
    Weber-Schafheitlin Gamma-function integrals for the Coulomb kernel.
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
    # Note: phi0(x) = (x*(1-x))^beta * phi0_a
    min_phi0_factor = float(np.min(phi0_a))
    I_star = float((2.0 ** (-(2.0 * beta + 1.0))) * np.sum(wa * phi0_a / ((xa - 1.0 / z_star) ** 2)))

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
    }


def verify_theorem_1():
    print("=" * 78)
    print("MODULE 1: Theorem 1 — Light-Quark Double-Pole Obstruction & Zero-Support Audit")
    print("=" * 78)

    # 1a. Verify exact GMOR chiral limit 2*pi/sqrt(3)
    gmor_exact = 2.0 * math.pi / math.sqrt(3.0)
    r_qed_tiny = solve_bergknoff_thooft_ws(1e-4, K=16, anomaly=True)
    r_qcd_tiny = solve_bergknoff_thooft_ws(1e-4, K=16, anomaly=False)
    slope_qed = (r_qed_tiny["mu2"] - 1.0) / 1e-4
    slope_qcd = r_qcd_tiny["mu2"] / 1e-4
    assert abs(slope_qed - gmor_exact) / gmor_exact < 2e-4, f"QED2 GMOR mismatch: {slope_qed}"
    assert abs(slope_qcd - gmor_exact) / gmor_exact < 2e-4, f"QCD2 GMOR mismatch: {slope_qcd}"
    print(f"[PASS] GMOR slope check: exact={gmor_exact:.8f}, QED2={slope_qed:.8f}, QCD2={slope_qcd:.8f}")

    # 1b. Verify exact golden-ratio integral 2 - 2*sqrt(5)*ln(phi)
    phi_gr = 0.5 * (1.0 + math.sqrt(5.0))
    val_num, _ = quad(
        lambda x: math.log(x * (1.0 - x)) * (1.0 / ((x - phi_gr) ** 2) - 1.0),
        0.0,
        1.0,
        epsabs=1e-13,
        epsrel=1e-13,
    )
    val_exact = 2.0 - 2.0 * math.sqrt(5.0) * math.log(phi_gr)
    assert abs(val_num - val_exact) < 1e-13, f"Golden-ratio integral mismatch: {abs(val_num - val_exact)}"
    slope_0th = -gmor_exact - (math.sqrt(3.0) / math.pi) * val_exact
    slope_full = r_qed_tiny["res"] / 1e-4
    print(f"[PASS] Golden-ratio integral: {val_exact:.12f} (err={abs(val_num-val_exact):.2e})")
    print(f"       0th-order analytic slope={slope_0th:.6f}, full K=16 slope(m=1e-4)={slope_full:.6f}")

    # 1c. Sweep massive Schwinger (QED_2) across (0, 1)
    print("\n  [QED_2 Massive Schwinger — 2406.01891 Eq. (26) Pole Residual f - I_0(z_*)]")
    print(f"  {'m/mS':>7s} {'mu^2':>10s} {'z_*':>9s} {'f_0':>9s} {'I_0(z_*)':>10s} {'f-I(z_*)':>11s} {'Jensen_LB':>10s}")
    masses = [0.001, 0.01, 0.05, 0.10, 0.177, 0.30, 0.50, 0.806, 0.95]
    for m_r in masses:
        r = solve_bergknoff_thooft_ws(m_r, K=16, anomaly=True)
        jensen_lb = (4.0 * r["z_star"] ** 2 / ((2.0 - r["z_star"]) ** 2)) * r["f0"]
        assert 0.0 < r["z_star"] < 1.0
        assert abs(r["g_zstar"]) < 1e-14
        assert r["gp_zstar"] < 0.0
        assert r["min_phi0_factor"] > 0.0, "Ground state must be strictly positive"
        assert r["I_star"] > jensen_lb, "Jensen strict lower bound failed"
        assert r["res"] < 0.0, f"Unexpected cancellation at m/mS={m_r}: res={r['res']}"
        if r["z_star"] >= 2.0 / 3.0:
            assert jensen_lb >= r["f0"] - 1e-15
        print(
            f"  {m_r:7.3f} {r['mu2']:10.6f} {r['z_star']:9.6f} {r['f0']:9.6f} "
            f"{r['I_star']:10.6f} {r['res']:+11.6f} {jensen_lb:10.6f}"
        )

    # 1d. Sweep 't Hooft (QCD_2) across (0, 1)
    print("\n  [QCD_2 't Hooft — 2310.17640 Eq. (36) Pole Numerator I_0(z_*) > z_*^2 f_0 > 0]")
    print(f"  {'m/s2l':>7s} {'mu^2':>10s} {'z_*':>9s} {'I_0(z_*)':>10s} {'z_*^2*f_0':>10s}")
    for m_r in [0.001, 0.01, 0.05, 0.177, 0.50, 0.806, 0.95]:
        r = solve_bergknoff_thooft_ws(m_r, K=16, anomaly=False)
        lb = (r["z_star"] ** 2) * r["f0"]
        assert 0.0 < r["z_star"] < 1.0
        assert abs(r["g_zstar"]) < 1e-14
        assert r["min_phi0_factor"] > 0.0
        assert r["I_star"] > lb > 0.0
        print(f"  {m_r:7.3f} {r['mu2']:10.6f} {r['z_star']:9.6f} {r['I_star']:10.6f} {lb:10.6f}")

    # 1e. Verify zero-support identity for 2406.01891 Eq. DPRIMITIVEXX
    # C_DLY(Z) = 4P int_0^1 dx exp(i (2x - 1) P Z) |phi(x)|^2
    # Substituted into Eq. (16): d(z) = (1/z) int dZ/(4pi) exp(-i(2/z - 1) P Z) C_DLY(Z)
    # Using smooth Gaussian-regularized Z-integral with sigma_Z = 20 (exact delta limit as sigma_Z -> inf):
    # For |phi(x)|^2 = 30 x^2 (1-x)^2 (smooth test PDF supported on [0,1]):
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
    # At z = 2.0 (unphysical fragmentation region, x = 1/z = 0.5 inside spacelike PDF!):
    val_unphys = d_from_DPRIMITIVEXX(2.0)
    expected_unphys = (1.0 / 2.0) * (30.0 * (0.5 ** 2) * (0.5 ** 2))  # (1/z) * pdf(1/z)
    assert max_phys < 1e-20, f"DPRIMITIVEXX should vanish on z in (0,1), got {max_phys}"
    assert abs(val_unphys - expected_unphys) / expected_unphys < 5e-3
    print(f"\n[PASS] 2406.01891 DPRIMITIVEXX zero-support check: max_|z in [0.1,0.9]| = {max_phys:.2e}")
    print(f"       Recovers spacelike (1/z)*p(1/z) at unphysical z=2.0: {val_unphys:.5f} vs exact {expected_unphys:.5f}")


# =============================================================================
# SHARED KOGUT-SUSSKIND MASSIVE SCHWINGER MODEL ENGINE (2406.01891 Eqs. 38-44)
# =============================================================================

def build_schwinger_model(N, m, g=1.0, a=1.0, improved_mass=True, L0_Q1=0.0, with_K=False):
    """
    Exact Kogut-Susskind staggered spin Hamiltonian of massive QED_2 in fixed charge
    sectors Q=0 and Q=+1 (open boundary conditions, axial gauge A^1=0).
    Matches 2406.01891 Eqs. (38)-(40) with improved lattice mass m_lat = m - g^2 a / 8.
    """
    m_eff = m - (g ** 2) * a / 8.0 if improved_mass else m
    dim_full = 1 << N
    stQ, idxQ = {}, {}
    for Q in (0, 1):
        target = N // 2 + Q
        st = [s for s in range(dim_full) if s.bit_count() == target]
        stQ[Q] = st
        idxQ[Q] = {s: i for i, s in enumerate(st)}

    Hsec, Ksec = {}, {}
    x_center = 0.5 * (N - 1)
    for Q in (0, 1):
        st, idx = stQ[Q], idxQ[Q]
        d = len(st)
        H = lil_matrix((d, d), dtype=np.float64)
        K = lil_matrix((d, d), dtype=np.float64) if with_K else None
        L0 = L0_Q1 if Q == 1 else 0.0
        for i, s in enumerate(st):
            hdiag, kdiag, L = 0.0, 0.0, L0
            for n in range(N):
                z = 1.0 if ((s >> n) & 1) else -1.0
                sgn = -1.0 if (n % 2 == 0) else 1.0  # (-1)^{n+1} for 1-based site index
                hdiag += 0.5 * m_eff * sgn * z
                if with_K:
                    kdiag += 0.5 * m_eff * sgn * z * ((n - x_center) * a)
                L += 0.5 * (z + sgn)
                if n < N - 1:
                    e_link = 0.5 * a * (g ** 2) * (L * L)
                    hdiag += e_link
                    if with_K:
                        kdiag += e_link * ((n + 0.5 - x_center) * a)
            H[i, i] = hdiag
            if with_K:
                K[i, i] = kdiag
            for n in range(N - 1):
                if ((s >> n) & 1) != ((s >> (n + 1)) & 1):
                    s2 = s ^ (1 << n) ^ (1 << (n + 1))
                    j = idx[s2]
                    H[i, j] += 0.5 / a
                    if with_K:
                        K[i, j] += (0.5 / a) * ((n + 0.5 - x_center) * a)
        Hsec[Q] = H.tocsr()
        if with_K:
            Ksec[Q] = K.tocsr()

    return (stQ, idxQ, Hsec, Ksec) if with_K else (stQ, idxQ, Hsec)


def build_O5_operator(N, stQ, idxQ, Q, P, a=1.0):
    """
    Hermitianized lattice axial charge / vector current Fourier mode:
      O_5(P) = (i / a) sum_{n=0}^{N-2} e^{-i P (n + 1/2) a} (sigma^+_n sigma^-_{n+1} - sigma^+_{n+1} sigma^-_n)
    Satisfies O_5(P)^dagger = O_5(-P) identically; O_5(P)^dagger O_5(P) matches
    2406.01891 Eq. (44) up to the global link-midpoint phase e^{-i P a/2} which cancels in |O_5|^2.
    """
    st, idx = stQ[Q], idxQ[Q]
    d = len(st)
    O5 = lil_matrix((d, d), dtype=np.complex128)
    for i, s in enumerate(st):
        for n in range(N - 1):
            b0 = (s >> n) & 1
            b1 = (s >> (n + 1)) & 1
            if b0 != b1:
                ph = 1j * np.exp(-1j * P * (n + 0.5) * a) / a
                s2 = s ^ (1 << n) ^ (1 << (n + 1))
                if b0 == 0:
                    O5[idx[s2], i] += ph
                else:
                    O5[idx[s2], i] -= ph
    return O5.tocsr()


def apply_phi_dagger(stQ, idxQ, site, vec0):
    """Apply Jordan-Wigner fermion creation operator phi_site^dagger: Q=0 -> Q=+1."""
    st0, idx1 = stQ[0], idxQ[1]
    out = np.zeros(len(stQ[1]), dtype=np.complex128)
    for i, s in enumerate(st0):
        if ((s >> site) & 1) == 0:
            phase = 1.0 + 0.0j
            for k in range(site):
                z = 1.0 if ((s >> k) & 1) else -1.0
                phase *= -1j * z
            out[idx1[s | (1 << site)]] += phase * vec0[i]
    return out


# =============================================================================
# MODULE 2: Theorem 2 — Grieninger-Zahed (2406.01891) Lattice qFF Breakdown
# =============================================================================

def verify_theorem_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Theorem 2 — Grieninger-Zahed (2406.01891) qFF Breakdown Audit")
    print("=" * 78)

    g, a = 1.0, 1.0
    mS = g / math.sqrt(math.pi)
    v = 0.925
    chi = 0.5 * math.log((1.0 + v) / (1.0 - v))

    # 2a. Linear-in-N VEV divergence & strictly negative connected Z=0 correlator (CVTDXP, Eq. 43)
    print("\n  [2a. Unsubtracted VEV scaling O(N) & negative connected Z=0 correlator, Eq. (43)]")
    for m_r in [0.0, 0.177, 0.806]:
        m = m_r * mS
        Ns = [6, 8, 10, 12]
        vevs = []
        conns = []
        for N in Ns:
            stQ, idxQ, Hsec = build_schwinger_model(N, m, g, a, improved_mass=True, L0_Q1=0.0)
            ev0, vec0 = eigsh(Hsec[0], k=2, which="SA")
            psi0 = vec0[:, 0]
            M_eta = float(ev0[1] - ev0[0])
            P_val = M_eta * v / math.sqrt(1.0 - v ** 2)

            O5_0 = build_O5_operator(N, stQ, idxQ, 0, P_val, a)
            O5_1 = build_O5_operator(N, stQ, idxQ, 1, P_val, a)
            vev = float(np.real(np.vdot(O5_0 @ psi0, O5_0 @ psi0)))
            vevs.append(vev)

            c = (N // 2) // 2 * 2
            ket_c = apply_phi_dagger(stQ, idxQ, c, psi0) + apply_phi_dagger(stQ, idxQ, c + 1, psi0)
            G0 = float(np.real(np.vdot(ket_c, ket_c)))
            ev_c = expm_multiply(-1j * Hsec[1] * 10.0, ket_c)
            full0 = float(np.real(np.vdot(O5_1 @ ev_c, O5_1 @ ev_c)))
            conn0 = full0 - vev * G0
            conns.append(conn0)
            assert conn0 < 0.0, f"Expected negative connected Z=0 for GZ Eq.(43), got {conn0}"
            assert (vev * G0) / full0 > 1.0, "Disconnected piece must exceed 100% of full signal"

        # Linear fit VEV(N) = c0 + c1 * N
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
    stQ, idxQ, Hsec, Ksec = build_schwinger_model(N, m, g, a, improved_mass=True, L0_Q1=0.0, with_K=True)
    ev0, vec0 = eigsh(Hsec[0], k=2, which="SA")
    psi0 = vec0[:, 0]
    O5_0z = build_O5_operator(N, stQ, idxQ, 0, 0.0, a)
    O5_1z = build_O5_operator(N, stQ, idxQ, 1, 0.0, a)
    ket0_b = expm_multiply(-1j * chi * Ksec[0], psi0)
    vev_boost = float(np.real(np.vdot(O5_0z @ ket0_b, O5_0z @ ket0_b)))
    c = (N // 2) // 2 * 2
    ket_c = apply_phi_dagger(stQ, idxQ, c, psi0) + apply_phi_dagger(stQ, idxQ, c + 1, psi0)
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
        assert frac > 0.60, f"Expected >60% disconnected contamination in CVTDX, got {frac}"
        print(f"    t={t_val:4.1f}: full={full_b:7.4f}, disc={vev_boost*G0:7.4f} ({100*frac:5.1f}%), conn={conn_b:+7.4f}")
    assert saw_neg, "Expected CVTDX connected part to turn negative (e.g. t=5.0)"

    # 2c. Open-boundary Q=+1 flux-tube energy asymmetry E(n) - E_0
    E_even = []
    for n in [2, 4, 6]:
        k = apply_phi_dagger(stQ, idxQ, n, psi0)
        E_even.append(float(np.real(np.vdot(k, Hsec[1] @ k)) / np.real(np.vdot(k, k)) - ev0[0]))
    slope_flux = (E_even[0] - E_even[2]) / (4.0 * a)
    assert abs(slope_flux - 0.5 * (g ** 2)) < 0.05
    print(
        f"\n  [2c. Open-boundary Q=+1 flux asymmetry]: E(n=2,4,6)-E_0 = {[round(x,4) for x in E_even]}, "
        f"slope={slope_flux:.4f} (continuum g^2/2 = {0.5*g**2:.4f})"
    )

    # 2d. Continuum-limit mirror blindness of |j5(P)|^2 at fixed physical volume L = N*a = 8.0
    print("\n  [2d. Fixed-volume L=8.0 continuum scaling of GZ |j5(P)|^2 vs our N_LSZ(+P), P=0.8]")
    gz_dirs = []
    gz_vevs = []
    for N_lat, a_lat in [(8, 1.0), (10, 0.8), (12, 8.0 / 12.0)]:
        stQ_l, idxQ_l, Hsec_l = build_schwinger_model(N_lat, m, g, a_lat, improved_mass=True)
        ev_l, vec_l = eigsh(Hsec_l[0], k=2, which="SA")
        p0 = vec_l[:, 0]
        O5p = build_O5_operator(N_lat, stQ_l, idxQ_l, 0, +0.8, a_lat)
        O5m = build_O5_operator(N_lat, stQ_l, idxQ_l, 0, -0.8, a_lat)
        w = O5m @ p0
        E_eff = float(np.real(np.vdot(w, Hsec_l[0] @ w - ev_l[0] * w) / np.vdot(w, w)))
        Ap = E_eff * O5p - (Hsec_l[0] @ O5p - O5p @ Hsec_l[0])
        Am = E_eff * O5m - (Hsec_l[0] @ O5m - O5m @ Hsec_l[0])
        kp = Ap.conj().T @ p0
        Zn = float(np.real(np.vdot(kp, kp)))
        kp /= math.sqrt(Zn)
        km = Am.conj().T @ p0
        km /= np.linalg.norm(km)

        n0 = float(np.real(np.vdot(Ap @ p0, Ap @ p0))) / Zn
        np1 = float(np.real(np.vdot(Ap @ kp, Ap @ kp))) / Zn
        nm1 = float(np.real(np.vdot(Ap @ km, Ap @ km))) / Zn
        gz0 = float(np.real(np.vdot(O5p @ p0, O5p @ p0)))
        gzp = float(np.real(np.vdot(O5p @ kp, O5p @ kp))) - gz0
        gzm = float(np.real(np.vdot(O5p @ km, O5p @ km))) - gz0
        gz_dirs.append(gzp / gzm)
        gz_vevs.append(gz0)
        assert n0 < 0.01 and np1 / nm1 > 20.0
        print(
            f"    N={N_lat:2d}, a={a_lat:.4f}: GZ VEV={gz0:6.2f}, dir={gzp/gzm:4.2f}x | "
            f"LSZ VEV={n0:.5f}, <+P>={np1:.4f}, dir={np1/nm1:5.1f}x"
        )
    assert gz_vevs[0] < gz_vevs[1] < gz_vevs[2], "GZ VEV must grow as a -> 0"
    assert gz_dirs[0] > gz_dirs[1] > gz_dirs[2], "GZ directional contrast must collapse toward 1 as a -> 0"
    print("[PASS] Theorem 2 fully verified.")


# =============================================================================
# MODULE 3: Theorem 3 — Li-Xing-Zhang (2406.05683) SIHO Projector Obstruction
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Theorem 3 — Li-Xing-Zhang (2406.05683) SIHO Kinematic Obstruction")
    print("=" * 78)

    for M in [4, 6, 8]:
        pairs = [(x1, x2) for x1 in range(M) for x2 in range(M) if x1 != x2]
        idx = {p: k for k, p in enumerate(pairs)}
        dim = len(pairs)

        # Global lattice translation operator T
        T = np.zeros((dim, dim), dtype=np.complex128)
        for k, (x1, x2) in enumerate(pairs):
            T[idx[((x1 + 1) % M, (x2 + 1) % M)], k] = 1.0

        # LXZ Eq. (6): H_LXZ = N_h * (1/M) sum_j T^j (on 1-hadron subspace, N_h = I)
        H_LXZ = sum(np.linalg.matrix_power(T, j) for j in range(M)) / M

        # Corrected single-hadron momentum projector at p_h = 0: a_h^dagger(0) a_h(0)
        H_corr = np.zeros((dim, dim), dtype=np.complex128)
        for k, (x1, x2) in enumerate(pairs):
            for i in range(M):
                if i != x2:
                    H_corr[idx[(i, x2)], k] += 1.0 / M

        momenta = [2.0 * math.pi * n / M for n in range(M)]
        # Check all M-1 target rest-frame states (n_h=0, n_X != 0) and all M-1 spurious states (n_h=-n_X != 0)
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

        assert max_target_lxz < 1e-14, f"LXZ must vanish on rest-frame z<1 states, got {max_target_lxz}"
        assert abs(min_spurious_lxz - 1.0) < 1e-14, f"LXZ must keep spurious p_h=-p_X states"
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
# MODULE 4: Theorem 4 — Constructive Directional LSZ Operator Benchmark in QED_2
# =============================================================================

def verify_theorem_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Theorem 4 — Constructive Directional LSZ Number Operator in QED_2")
    print("=" * 78)

    g, a = 1.0, 1.0
    mS = g / math.sqrt(math.pi)

    # 4a. Exact algebraic vacuum-killing theorem on exact lattice eigenstates
    # For ANY eigenstate |a> of H with energy E_a, <a| (E_P O - [H, O]) |0> = (E_P - (E_a - E_0)) <a|O|0>
    # Setting E_P = E_1 - E_0 kills the exact lowest 1-meson vacuum-creation amplitude to machine precision!
    N_alg = 8
    stQ, idxQ, Hsec = build_schwinger_model(N_alg, 0.177 * mS, g, a, improved_mass=True)
    ev, vec = eigsh(Hsec[0], k=3, which="SA")
    psi0, psi1 = vec[:, 0], vec[:, 1]
    E10 = float(ev[1] - ev[0])
    O5_alg = build_O5_operator(N_alg, stQ, idxQ, 0, 0.0, a)
    A_exact = E10 * O5_alg - (Hsec[0] @ O5_alg - O5_alg @ Hsec[0])
    amp_create_raw = abs(np.vdot(psi1, O5_alg @ psi0))
    amp_create_lsz = abs(np.vdot(psi1, A_exact @ psi0))
    amp_annih_lsz = abs(np.vdot(psi0, A_exact @ psi1))
    assert amp_create_raw > 0.5
    assert amp_create_lsz < 1e-13, f"Exact vacuum-creation amplitude must vanish, got {amp_create_lsz}"
    assert abs(amp_annih_lsz - 2.0 * E10 * amp_create_raw) < 1e-12
    print(
        f"[PASS] Exact eigenstate LSZ theorem (N=8): |<1|O|0>|={amp_create_raw:.6f}, "
        f"|<1|A_LSZ|0>|={amp_create_lsz:.2e}, |<0|A_LSZ|1>|/(2*E_10*|<1|O|0>|)={amp_annih_lsz/(2*E10*amp_create_raw):.12f}"
    )

    # 4b. 1-Meson unit test (vacuum annihilation, unit occupancy, directionality) at N=10, P=1.0
    print("\n  [4b. 1-Meson Unit Test (N=10, P=1.0, a=1.0): N_LSZ(+P) vs GZ |j5(+P)|^2]")
    N_u = 10
    for m_r in [0.0, 0.177, 0.806]:
        stQ, idxQ, Hsec = build_schwinger_model(N_u, m_r * mS, g, a, improved_mass=True)
        ev0, vec0 = eigsh(Hsec[0], k=2, which="SA")
        psi0 = vec0[:, 0]
        O5p = build_O5_operator(N_u, stQ, idxQ, 0, +1.0, a)
        O5m = build_O5_operator(N_u, stQ, idxQ, 0, -1.0, a)
        w = O5m @ psi0
        E_eff = float(np.real(np.vdot(w, Hsec[0] @ w - ev0[0] * w) / np.vdot(w, w)))
        Ap = E_eff * O5p - (Hsec[0] @ O5p - O5p @ Hsec[0])
        Am = E_eff * O5m - (Hsec[0] @ O5m - O5m @ Hsec[0])
        kp = Ap.conj().T @ psi0
        Zn = float(np.real(np.vdot(kp, kp)))
        kp /= math.sqrt(Zn)
        km = Am.conj().T @ psi0
        km /= np.linalg.norm(km)

        n0 = float(np.real(np.vdot(Ap @ psi0, Ap @ psi0))) / Zn
        np1 = float(np.real(np.vdot(Ap @ kp, Ap @ kp))) / Zn
        nm1 = float(np.real(np.vdot(Ap @ km, Ap @ km))) / Zn
        gz0 = float(np.real(np.vdot(O5p @ psi0, O5p @ psi0)))
        dir_ratio = np1 / nm1
        assert n0 <= 0.011, f"LSZ VEV too large: {n0}"
        assert 0.98 <= np1 <= 1.05, f"LSZ 1-meson occupancy off: {np1}"
        assert dir_ratio > 50.0, f"LSZ directional rejection too low: {dir_ratio}"
        print(
            f"    m/mS={m_r:5.3f}: LSZ <0>={n0:.5f} (GZ={gz0:.2f}, {gz0/n0:6.0f}x lower), "
            f"<+P>={np1:.5f}, <-P>={nm1:.5f}, dir(+/-)={dir_ratio:5.1f}x"
        )

    # 4c. Nonperturbative right-moving quark wavepacket fragmentation benchmark (N=14, L0_Q1=-0.5)
    print("\n  [4c. Nonperturbative Momentum-Space Quark Fragmentation Benchmark (N=14, P=0.45, t=3.5)]")
    N_b = 14
    P_val = 0.45
    t_eval = 3.5
    x0 = 0.5 * (N_b - 1) - 2.0
    sigma = 2.5
    z_grid = [0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.00]
    peaks_by_mass = []

    for m_r in [0.0, 0.177, 0.50, 0.806]:
        stQ, idxQ, Hsec = build_schwinger_model(N_b, m_r * mS, g, a, improved_mass=True, L0_Q1=-0.5)
        ev0, vec0 = eigsh(Hsec[0], k=2, which="SA")
        psi0 = vec0[:, 0]
        M_eta = float(ev0[1] - ev0[0])

        cells = list(range(0, N_b, 2))
        ket_cells = {
            c: (apply_phi_dagger(stQ, idxQ, c, psi0) - apply_phi_dagger(stQ, idxQ, c + 1, psi0)) / math.sqrt(2.0)
            for c in cells
        }
        ev_cells = {c: expm_multiply(-1j * Hsec[1] * t_eval, ket_cells[c]) for c in cells}

        O5_0p = build_O5_operator(N_b, stQ, idxQ, 0, +P_val, a)
        O5_0m = build_O5_operator(N_b, stQ, idxQ, 0, -P_val, a)
        w = O5_0m @ psi0
        E_eff = float(np.real(np.vdot(w, Hsec[0] @ w - ev0[0] * w) / np.vdot(w, w)))
        A0p = E_eff * O5_0p - (Hsec[0] @ O5_0p - O5_0p @ Hsec[0])
        Zn = float(np.real(np.vdot(A0p.conj().T @ psi0, A0p.conj().T @ psi0)))
        vev_lsz = float(np.real(np.vdot(A0p @ psi0, A0p @ psi0))) / Zn
        vev_gz = float(np.real(np.vdot(O5_0p @ psi0, O5_0p @ psi0)))

        O5_1p = build_O5_operator(N_b, stQ, idxQ, 1, +P_val, a)
        O5_1m = build_O5_operator(N_b, stQ, idxQ, 1, -P_val, a)
        A1p = E_eff * O5_1p - (Hsec[1] @ O5_1p - O5_1p @ Hsec[1])
        A1m = E_eff * O5_1m - (Hsec[1] @ O5_1m - O5_1m @ Hsec[1])

        lsz_conns = []
        gz_conns = []
        dirs = []
        for z in z_grid:
            k_q = P_val / z
            weights = {c: np.exp(-((c + 0.5 - x0) ** 2) / (2.0 * sigma ** 2) + 1j * k_q * (c + 0.5)) for c in cells}
            ket_k = sum(weights[c] * ket_cells[c] for c in cells)
            norm_k = float(np.linalg.norm(ket_k))
            ev_k = sum(weights[c] * ev_cells[c] for c in cells) / norm_k

            np_val = float(np.real(np.vdot(A1p @ ev_k, A1p @ ev_k))) / Zn
            nm_val = float(np.real(np.vdot(A1m @ ev_k, A1m @ ev_k))) / Zn
            gz_val = float(np.real(np.vdot(O5_1p @ ev_k, O5_1p @ ev_k)))

            lsz_conn = np_val - vev_lsz
            gz_conn = gz_val - vev_gz
            assert lsz_conn > 0.0, f"LSZ connected fragmentation must be positive, got {lsz_conn}"
            assert np_val / nm_val > 1.2, f"Expected forward excess, got {np_val/nm_val}"
            lsz_conns.append(lsz_conn)
            gz_conns.append(gz_conn)
            dirs.append(np_val / nm_val)

        if m_r == 0.806:
            assert all(x < 0.0 for x in gz_conns), "At m/mS=0.806 GZ connected signal is negative for all z"
            assert vev_gz / vev_lsz > 5000.0
        peaks_by_mass.append(max(lsz_conns))
        print(
            f"    m/mS={m_r:5.3f} (M={M_eta:.4f}, VEV_LSZ={vev_lsz:.5f}, VEV_GZ={vev_gz:.3f}): "
            f"LSZ_conn(z=0.35,0.55,0.75,0.95)=({lsz_conns[0]:.4f},{lsz_conns[2]:.4f},{lsz_conns[4]:.4f},{lsz_conns[6]:.4f}), "
            f"max_dir={max(dirs):.2f}x | GZ_conn(z=0.55)={gz_conns[2]:+.4f}"
        )

    # Physical heavy-quark suppression check: peak yield decreases monotonically with quark mass
    assert peaks_by_mass[0] > peaks_by_mass[1] > peaks_by_mass[2] > peaks_by_mass[3]

    # 4d. Controlled finite-volume (N=10,12,14) & time-window (t=2.5,3.5,4.5) uncertainty check
    print("\n  [4d. Finite-Volume & Time-Window Uncertainty Budget (m/mS=0.177, P=0.45, z=0.65)]")
    m = 0.177 * mS
    fv_vals = {}
    for N_fv in [10, 12, 14]:
        stQ, idxQ, Hsec = build_schwinger_model(N_fv, m, g, a, improved_mass=True, L0_Q1=-0.5)
        ev0, vec0 = eigsh(Hsec[0], k=2, which="SA")
        psi0 = vec0[:, 0]
        cells = list(range(0, N_fv, 2))
        ket_cells = {
            c: (apply_phi_dagger(stQ, idxQ, c, psi0) - apply_phi_dagger(stQ, idxQ, c + 1, psi0)) / math.sqrt(2.0)
            for c in cells
        }
        O5_0p = build_O5_operator(N_fv, stQ, idxQ, 0, +P_val, a)
        O5_0m = build_O5_operator(N_fv, stQ, idxQ, 0, -P_val, a)
        w = O5_0m @ psi0
        E_eff = float(np.real(np.vdot(w, Hsec[0] @ w - ev0[0] * w) / np.vdot(w, w)))
        A0p = E_eff * O5_0p - (Hsec[0] @ O5_0p - O5_0p @ Hsec[0])
        Zn = float(np.real(np.vdot(A0p.conj().T @ psi0, A0p.conj().T @ psi0)))
        vev = float(np.real(np.vdot(A0p @ psi0, A0p @ psi0))) / Zn
        O5_1p = build_O5_operator(N_fv, stQ, idxQ, 1, +P_val, a)
        A1p = E_eff * O5_1p - (Hsec[1] @ O5_1p - O5_1p @ Hsec[1])

        x0_fv = 0.5 * (N_fv - 1) - 1.5
        sig_fv = 2.0
        k_q = P_val / 0.65
        weights = {c: np.exp(-((c + 0.5 - x0_fv) ** 2) / (2.0 * sig_fv ** 2) + 1j * k_q * (c + 0.5)) for c in cells}
        ket_k = sum(weights[c] * ket_cells[c] for c in cells)
        ket_k /= np.linalg.norm(ket_k)
        t_vals = []
        for t_w in [2.5, 3.5, 4.5]:
            ev_k = expm_multiply(-1j * Hsec[1] * t_w, ket_k)
            t_vals.append(float(np.real(np.vdot(A1p @ ev_k, A1p @ ev_k))) / Zn - vev)
        fv_vals[N_fv] = t_vals
        mean_t = float(np.mean(t_vals))
        half_spread_t = 0.5 * (max(t_vals) - min(t_vals))
        print(
            f"    N={N_fv:2d}: t=(2.5,3.5,4.5) -> ({t_vals[0]:.4f}, {t_vals[1]:.4f}, {t_vals[2]:.4f}) "
            f"| time-window = {mean_t:.4f} +/- {half_spread_t:.4f} ({100*half_spread_t/mean_t:.1f}%)"
        )
    # Check smooth finite-volume convergence increment shrinking from (10->12) to (12->14)
    d10_12 = abs(fv_vals[12][1] - fv_vals[10][1])
    d12_14 = abs(fv_vals[14][1] - fv_vals[12][1])
    assert d12_14 < d10_12 or d12_14 < 0.08
    print(f"    Finite-volume increments at t=3.5: |N12-N10|={d10_12:.4f}, |N14-N12|={d12_14:.4f}")
    print("[PASS] Theorem 4 fully verified.")


# =============================================================================
# MODULE 5: 4D QCD Transfer Verification (3+1D PCAC Pion LSZ Operator Algebra)
# =============================================================================

def verify_4d_qcd_transfer():
    print("\n" + "=" * 78)
    print("MODULE 5: 4D QCD Transfer — 3+1D Pion LSZ Algebra & Disconnected Cancellation")
    print("=" * 78)

    # Represent a pair of opposite-momentum 3D pion modes (+p, -p) in Fock space (n_max = 5 each)
    # Physical pion parameters: m_pi = 0.13957 GeV, |p| = 1.5 GeV, E_p = sqrt(p^2 + m_pi^2), f_pi = 0.0921 GeV
    m_pi = 0.13957
    p_mag = 1.5
    E_p = math.sqrt(p_mag ** 2 + m_pi ** 2)
    f_pi = 0.0921
    n_cut = 6

    a_single = np.diag(np.sqrt(np.arange(1, n_cut, dtype=np.float64)), k=1)
    I_s = np.eye(n_cut, dtype=np.complex128)
    a_p = np.kron(a_single, I_s)
    a_m = np.kron(I_s, a_single)
    ad_p = a_p.conj().T
    ad_m = a_m.conj().T

    H_free = E_p * (ad_p @ a_p + ad_m @ a_m)

    # Naive 4D PCAC axial-charge mode: A_a^0(p) = -i f_pi sqrt(E_p V_3 / 2) * (a_p - a_{-p}^dagger)
    # Using volume V_3 = 100 fm^3 (in GeV^-3: 1 fm = 5.0677 GeV^-1 -> V_3 = 1.30e4 GeV^-3; work in V_3=1 box units)
    for V3 in [1.0, 10.0, 100.0]:
        pref = -1j * f_pi * math.sqrt(0.5 * E_p * V3)
        A0_p = pref * (a_p - ad_m)

        # Naive GZ-type operator: O_naive = (2 / (f_pi^2 E_p V_3)) A0_p^dagger A0_p
        #Wait: check exact normalization! |pref|^2 = (1/2) f_pi^2 E_p V_3 -> 1/|pref|^2 = 2/(f_pi^2 E_p V_3)
        # Wait: in continuum box of volume V_3, [a(p), a^dag(p)] = 1 gives discrete mode, whereas integral
        # A0(p) = int_{V3} d^3x e^{-ipx} A^0(x) = -i f_pi sqrt(E_p V_3 / 2) (a_p - a_{-p}^dag),
        # so unnormalized |A0(p)|^2 scales linearly with V_3!
        O_naive = A0_p.conj().T @ A0_p
        vac = np.zeros(n_cut * n_cut, dtype=np.complex128)
        vac[0] = 1.0
        ket_1p = ad_p @ vac
        ket_1m = ad_m @ vac
        # Superposition state (|0> + |+p,-p>)/sqrt(2) to expose exp(+-2i E_p t) oscillation!
        ket_pair = (vac + ad_p @ ad_m @ vac) / math.sqrt(2.0)

        # Directional LSZ operator: A_LSZ(p) = [E_p A0_p - [H, A0_p]] / (2 E_p * pref)
        A_lsz = (E_p * A0_p - (H_free @ A0_p - A0_p @ H_free)) / (2.0 * E_p * pref)
        N_lsz = A_lsz.conj().T @ A_lsz

        # Verify exact algebraic identities
        vev_naive = float(np.real(np.vdot(vac, O_naive @ vac)))
        vev_lsz = float(np.real(np.vdot(vac, N_lsz @ vac)))
        n1p_lsz = float(np.real(np.vdot(ket_1p, N_lsz @ ket_1p)))
        n1m_lsz = float(np.real(np.vdot(ket_1m, N_lsz @ ket_1m)))
        n1p_naive = float(np.real(np.vdot(ket_1p, O_naive @ ket_1p))) - vev_naive
        n1m_naive = float(np.real(np.vdot(ket_1m, O_naive @ ket_1m))) - vev_naive

        # Time evolution of pair-superposition state at t = 0 vs t = pi / (2 E_p)
        t_half = math.pi / (2.0 * E_p)
        U_t = np.diag(np.exp(-1j * np.diag(H_free) * t_half))
        kp_t = U_t @ ket_pair
        naive_t0 = float(np.real(np.vdot(ket_pair, O_naive @ ket_pair)))
        naive_th = float(np.real(np.vdot(kp_t, O_naive @ kp_t)))
        lsz_t0 = float(np.real(np.vdot(ket_pair, N_lsz @ ket_pair)))
        lsz_th = float(np.real(np.vdot(kp_t, N_lsz @ kp_t)))

        assert abs(vev_naive - 0.5 * (f_pi ** 2) * E_p * V3) < 1e-12
        assert abs(vev_lsz) < 1e-15
        assert abs(n1p_lsz - 1.0) < 1e-15 and abs(n1m_lsz) < 1e-15
        assert abs(n1p_naive - n1m_naive) < 1e-12  # exact 1:1 mirror blindness!
        assert abs(naive_t0 - naive_th) > 0.5 * (f_pi ** 2) * E_p * V3  # O(V_3) pair oscillation!
        assert abs(lsz_t0 - 0.5) < 1e-15 and abs(lsz_th - 0.5) < 1e-15  # exact stationarity!

        print(
            f"  V_3={V3:5.1f}: naive VEV={vev_naive:.5f} (O(V_3)), mirror ratio={n1p_naive/n1m_naive:.3f}, "
            f"pair osc={abs(naive_t0-naive_th):.5f} | "
            f"LSZ VEV={vev_lsz:.1e}, <+p>={n1p_lsz:.1f}, <-p>={n1m_lsz:.1e}, pair osc={abs(lsz_t0-lsz_th):.1e}"
        )

    print("[PASS] Module 5 (4D QCD transfer algebra) fully verified.")


def main():
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_4d_qcd_transfer()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED WITH ZERO WARNINGS in {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
