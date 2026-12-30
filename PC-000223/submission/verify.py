#!/usr/bin/env python3
"""
Standalone verification suite for PC-000223 (Revision Round 2):
Real-time hadron scattering in lattice QCD on quantum hardware.

Addresses Revision Round 1 & Round 2 reviewer requests:
  - Module 1: Relativistic spreading criticality, 3+1D dilution, QSVT & Fourier-LCU IP filters,
              AND 3+1D entangled partial-wave free two-body reference A_{2pi}^{free,PW}[E1, |Z1|]
              (showing A1^2 fails, O(1) O_h dispersion-fit Lebesgue constant, error propagation).
  - Module 2: Exact SU(3) Tree-Givens & W_sm identity, 1-loop 4D lattice Wilson-line self-energy
              (unsmeared 1/a divergence vs uniform 3D spatial stout vs multiscale RG-blocked stout),
              AND exact SU(3) truncated-ball 3D spatial stout smearing + smeared-link Tree-Givens check.
  - Module 3: Non-Abelian SU(2) Pauli-split Trotter vs Qubitization gauge-leakage slopes.
  - Module 4: Exact SU(3) single-plaquette electric-Casimir truncation decay.
  - Module 5: Exact shift-invert ED multi-volume Luescher vs real-time scattering in periodic 1+1D
              Kogut-Susskind Schwinger model (5A: g=0.9 resonance diagnosis; 5B: g=1.2 product packets;
              5C: g=1.2 entangled Phi_CM(R)*psi_rel(r) shell states using the new free two-body
              dispersion/overlap reference + noisy-dispersion error propagation check).
  - Module 6: End-to-end 3+1D physical SU(3) lattice QCD resource budget & asymptotic exponents
              including coherent reversible 3D spatial stout link smearing (uniform primary,
              conditional RG-blocked, and unsmeared baseline) + entangled two-body reference calibration.

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
Run with: python3 -W error verify.py
"""

import math
import time
from itertools import combinations
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import quad
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.linalg import expm, logm
from scipy.optimize import brentq
from scipy.special import ive, jv

HBARC = 197.3269804  # MeV * fm
M_PI = 138.0         # MeV (physical isospin-averaged pion mass)
LAM_QCD = 250.0      # MeV (QCD scale for O(a^2) Symanzik artifacts)
BETA0 = 29.0 / (48.0 * np.pi**2)               # 1-loop SU(3), N_f=2 beta function
BETA1 = (230.0 / 3.0) / ((16.0 * np.pi**2)**2)  # 2-loop SU(3), N_f=2 beta function
LAM_LAT = 15.0       # MeV (Symanzik-improved lattice Lambda scale)


def g2_running_2loop(a_fm: float) -> float:
    """2-loop SU(3) (N_f=2) asymptotic-freedom bare coupling g^2(a)."""
    mu_MeV = HBARC / a_fm
    t = math.log(mu_MeV / LAM_LAT)
    return 1.0 / (2.0 * BETA0 * t + (BETA1 / BETA0) * math.log(2.0 * t))


# =============================================================================
# MODULE 1: Relativistic Spreading Criticality, 3+1D Transverse Dilution,
#           QSVT / Fourier-LCU Filters, and 3+1D Entangled PW Free Reference
# =============================================================================
def verify_module1_kinematics_and_filters():
    print("=" * 72)
    print("MODULE 1: Kinematics, Filters & 3+1D Entangled PW Free Reference")
    print("=" * 72)

    # 1A. Exact relativistic Fourier wavepacket vs quadratic spreading & criticality
    for name, sqrt_s in [("I=2 pi+pi+ (400 MeV)", 400.0), ("I=1 rho(770) (775 MeV)", 775.0)]:
        Ek = 0.5 * sqrt_s
        k0 = math.sqrt(Ek**2 - M_PI**2)
        vg = k0 / Ek
        alpha_par = M_PI**2 / (Ek**3)
        beta3 = -3.0 * (M_PI**2) * k0 / (Ek**5)
        eps_sep = 1e-2 / 6.0
        kappa = math.sqrt(8.0 * math.log(4.0 / eps_sep))
        sig_crit = kappa * alpha_par / (4.0 * vg)
        sig_opt_time = math.sqrt(2.0) * sig_crit
        d0_min = 2.0 * kappa * sig_crit

        for frac in [0.5, 0.99, 1.0]:
            sig_bad = frac * sig_crit
            d_test = np.geomspace(0.5 * sig_bad, 1e4 * sig_bad, 50)
            T_test = d_test / (2.0 * vg)
            sig_T = np.sqrt(sig_bad**2 + (alpha_par * T_test / (2.0 * sig_bad))**2)
            assert np.all(d_test / sig_T < kappa + 1e-12), "Criticality bound violated!"

        sig = max(sig_opt_time, 1.0 / (0.08 * k0))
        d0 = kappa * sig / math.sqrt(1.0 - (sig_crit / sig)**2)
        T_coll = d0 / (2.0 * vg)
        sig_quad = math.sqrt(sig**2 + (alpha_par * T_coll / (2.0 * sig))**2)

        dk_span = 8.0 / sig
        Nk = 2048
        ks = np.linspace(k0 - dk_span, k0 + dk_span, Nk)
        dk = ks[1] - ks[0]
        phi_k = (2.0 * sig**2 / np.pi)**0.25 * np.exp(-sig**2 * (ks - k0)**2)
        Ek_arr = np.sqrt(M_PI**2 + ks**2)
        xs = np.linspace(vg * T_coll - 6.0 * sig_quad, vg * T_coll + 6.0 * sig_quad, 512)
        phase = np.exp(1j * (np.outer(xs, ks) - Ek_arr[None, :] * T_coll))
        psi_x = (phase @ phi_k) * dk / math.sqrt(2.0 * np.pi)
        prob_x = np.abs(psi_x)**2
        norm_x = float(np.trapezoid(prob_x, xs))
        mean_x = float(np.trapezoid(xs * prob_x, xs) / norm_x)
        var_x = float(np.trapezoid(((xs - mean_x)**2) * prob_x, xs) / norm_x)
        sig_exact = math.sqrt(var_x)
        rel_err_sig = abs(sig_exact - sig_quad) / sig_quad
        cubic_param = abs(beta3) * T_coll / (48.0 * sig**3)
        assert abs(norm_x - 1.0) < 1e-6 and rel_err_sig < 1e-3
        print(f"  [{name}] k0={k0:.2f} MeV, vg={vg:.4f}, sig_crit={sig_crit*HBARC:.3f} fm, "
              f"sig_opt={sig_opt_time*HBARC:.3f} fm, d0_min={d0_min*HBARC:.2f} fm")
        print(f"    Exact rel. Fourier vs quad width: {sig_exact*HBARC:.4f} vs {sig_quad*HBARC:.4f} fm "
              f"(rel_err={rel_err_sig:.2e}, cubic_param={cubic_param:.2e})")

    # 1B. Exact 3+1D transverse cross-section dilution optical-theorem integral check
    sig_perp = 3.0 / HBARC
    int_1d, _ = quad(lambda r: 2.0 * np.pi * r * math.exp(-2.0 * (sig_perp**2) * (r**2)), 0.0, np.inf)
    num_val = (4.0 * sig_perp**2 / np.pi) * (int_1d**2)
    ana_val = np.pi / (sig_perp**2)
    rel_dil = abs(num_val - ana_val) / ana_val
    assert rel_dil < 1e-12
    print(f"  [3+1D Transverse Dilution] Optical-theorem integral rel_err={rel_dil:.2e} "
          "-> P_Gauss = sigma_tot / (4*pi*sigma_perp^2)")

    # 1C. Chebyshev QSVT Gaussian filter degree bound
    x_grid = np.linspace(-1.0, 1.0, 4001)
    for gamma, eps_target in [(10.0, 1e-4), (30.0, 1e-6), (80.0, 1e-8)]:
        D_pred = int(math.ceil(math.sqrt(2.0) * gamma * math.sqrt(math.log(4.0 / eps_target))))
        z = 0.25 * gamma**2
        n_max = D_pred // 2 + 1
        theta = np.arccos(x_grid)
        approx = np.full_like(x_grid, float(ive(0, z)))
        for n in range(1, n_max + 1):
            approx += 2.0 * ((-1)**n) * float(ive(n, z)) * np.cos(2 * n * theta)
        exact = np.exp(-0.5 * (gamma * x_grid)**2)
        err = float(np.max(np.abs(approx - exact)))
        assert err < eps_target
        print(f"  [QSVT Gaussian Filter] gamma={gamma:4.1f}, eps={eps_target:.0e}: "
              f"D_pred={D_pred:3d}, max_uniform_err={err:.2e} < {eps_target:.0e} [PASS]")

    # 1D. Poisson-summation Fourier-LCU IP-Qubitization filter
    for tau, lam_H, eps_target in [(1.0, 20.0, 1e-4), (2.0, 50.0, 1e-6), (3.0, 100.0, 1e-8)]:
        t_max = tau * math.sqrt(2.0 * math.log(4.0 / eps_target))
        dt = np.pi / (2.0 * lam_H)
        M = int(math.ceil(t_max / dt))
        B_s = int(math.ceil(math.log2(M + 1)))
        B_tot = 1 + B_s
        ms = np.arange(-M, M + 1, dtype=float)
        ts = ms * dt
        ps = (dt / (math.sqrt(2.0 * np.pi) * tau)) * np.exp(-0.5 * (ts / tau)**2)
        l1_norm = float(np.sum(np.abs(ps)))
        dE = np.concatenate([
            np.linspace(-10.0 / tau, 10.0 / tau, 2001),
            np.linspace(-2.0 * lam_H, 2.0 * lam_H, 2001),
        ])
        approx = np.cos(np.outer(dE, ts)) @ ps
        exact = np.exp(-0.5 * (tau * dE)**2)
        max_err = float(np.max(np.abs(approx - exact)))
        tot_t_bin = (2**B_s - 1) * dt
        assert l1_norm <= 1.0 + 1e-12 and tot_t_bin <= 2.0 * t_max + 2.0 * dt and max_err < eps_target
        print(f"  [Fourier-LCU IP Filter] tau={tau:.1f}, lam_H={lam_H:5.1f}, eps={eps_target:.0e}: "
              f"B={B_tot:2d} bits, l1={l1_norm:.8f}, T_bin/t_max={tot_t_bin/t_max:.2f}, "
              f"max_err={max_err:.2e} < {eps_target:.0e} [PASS]")

    # 1E. 3+1D Entangled Partial-Wave Shell Free Two-Body Overlap & O_h Dispersion Fit (Request 1)
    Ek = 0.5 * 775.0
    k0 = math.sqrt(Ek**2 - M_PI**2)
    vg = k0 / Ek
    sig_cm = 4.0 / HBARC
    sig_r = 4.0 / HBARC
    d0 = 40.0 / HBARC
    T_coll = d0 / (2.0 * vg)
    tau_hr = 2.0 / HBARC

    def compute_3d_pw_free_overlap(E1_fn, Z1_sq_fn, E_filt_fixed=Ek):
        nP, nK, nU = 36, 64, 24
        xP, wP = np.polynomial.legendre.leggauss(nP)
        P_max = 5.0 / sig_cm
        Ps = 0.5 * P_max * (xP + 1.0); dPs = 0.5 * P_max * wP
        xK, wK = np.polynomial.legendre.leggauss(nK)
        k_lo = max(1e-3, k0 - 5.0 / sig_r); k_hi = k0 + 5.0 / sig_r
        Ks = 0.5 * (k_hi - k_lo) * xK + 0.5 * (k_hi + k_lo); dKs = 0.5 * (k_hi - k_lo) * wK
        Us, dUs = np.polynomial.legendre.leggauss(nU)
        P, K, U = np.meshgrid(Ps, Ks, Us, indexing="ij")
        W_q = dPs[:, None, None] * dKs[None, :, None] * dUs[None, None, :]
        q1 = np.sqrt(np.maximum(0.0, 0.25 * P**2 + K**2 + P * K * U))
        q2 = np.sqrt(np.maximum(0.0, 0.25 * P**2 + K**2 - P * K * U))
        E_sum = E1_fn(q1) + E1_fn(q2)
        Z_sq = Z1_sq_fn(q1) * Z1_sq_fn(q2)
        dens = (P**2) * np.exp(-2.0 * (sig_cm**2) * (P**2)) * np.exp(-2.0 * (sig_r**2) * ((K - k0)**2))
        F_sq = np.exp(-(tau_hr**2) * ((E_sum - 2.0 * E_filt_fixed)**2))
        wt0 = W_q * dens * Z_sq
        wt = wt0 * F_sq
        f_filt = float(np.sum(wt) / np.sum(wt0))
        A = complex(np.sum(wt * np.exp(1j * (2.0 * K * d0 - E_sum * (2.0 * T_coll)))) / np.sum(wt))
        return A, f_filt

    def compute_3d_1pi_free_sq(E1_fn, Z1_sq_fn):
        nX, nR = 64, 36
        xX, wX = np.polynomial.legendre.leggauss(nX)
        kx_lo = max(1e-3, k0 - 5.0 / sig_r); kx_hi = k0 + 5.0 / sig_r
        Kxs = 0.5 * (kx_hi - kx_lo) * xX + 0.5 * (kx_hi + kx_lo); dKxs = 0.5 * (kx_hi - kx_lo) * wX
        xR, wR = np.polynomial.legendre.leggauss(nR)
        kr_max = 5.0 / sig_r
        Krs = 0.5 * kr_max * (xR + 1.0); dKrs = 0.5 * kr_max * wR
        KX, KR = np.meshgrid(Kxs, Krs, indexing="ij")
        W_q = dKxs[:, None] * dKrs[None, :]
        Q = np.sqrt(KX**2 + KR**2)
        E1 = E1_fn(Q)
        dens = KR * np.exp(-2.0 * (sig_r**2) * (KX - k0)**2 - 2.0 * (sig_r**2) * (KR**2))
        F_sq = np.exp(-(tau_hr**2) * (E1 - E1_fn(k0))**2)
        wt = W_q * dens * F_sq * Z1_sq_fn(Q)
        A1 = complex(np.sum(wt * np.exp(1j * (KX * d0 - E1 * (2.0 * T_coll)))) / np.sum(wt))
        return A1**2

    E1_ex = lambda q: np.sqrt(M_PI**2 + q**2)
    Z1_sq_ex = lambda q: 1.0 / (2.0 * E1_ex(q))
    A2_pw_free, f_filt_0 = compute_3d_pw_free_overlap(E1_ex, Z1_sq_ex, E_filt_fixed=Ek)
    A1_sq = compute_3d_1pi_free_sq(E1_ex, Z1_sq_ex)
    pw_vs_a1sq_amp = abs(A2_pw_free - A1_sq)
    pw_vs_a1sq_phi = abs(float(np.angle(A2_pw_free / A1_sq)))
    assert pw_vs_a1sq_amp > 0.3 and pw_vs_a1sq_phi > 0.3

    # 4-parameter O_h lattice dispersion fit: E1^2(q) = c0 + c1 q^2 + c2 q^4 + c3 (qx^4+qy^4+qz^4)
    pts_q = np.array([
        [0.0, 0.0, 0.0],
        [0.5 * k0, 0.0, 0.0],
        [1.0 * k0, 0.0, 0.0],
        [k0 / math.sqrt(2.0), k0 / math.sqrt(2.0), 0.0],
    ])
    design_row = lambda qv: np.array([1.0, float(np.dot(qv, qv)), float(np.dot(qv, qv)**2), float(np.sum(qv**4))])
    D_inv = np.linalg.inv(np.array([design_row(q) for q in pts_q]))
    E_pts = np.array([float(E1_ex(np.linalg.norm(q))) for q in pts_q])
    lam_disp = 0.0
    for th in np.linspace(0.0, 0.5 * np.pi, 20):
        for ph in np.linspace(0.0, 0.25 * np.pi, 20):
            for rfac in [0.9, 1.0, 1.1]:
                qv = rfac * k0 * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
                Eq = float(E1_ex(np.linalg.norm(qv)))
                sens = (design_row(qv) @ D_inv) * (E_pts / Eq)
                lam_disp = max(lam_disp, float(np.sum(np.abs(sens))))
    assert 1.0 < lam_disp < 4.0

    # Check O(a^4 q^6) lattice dispersion truncation residual at rho(770) eps=1e-2 (a = 0.0259 fm)
    a_test = 0.0259 / HBARC
    E1_lat_sin = lambda qv: math.sqrt(M_PI**2 + float(np.sum((2.0 / a_test)**2 * np.sin(0.5 * qv * a_test)**2)))
    c_lat = D_inv @ np.array([E1_lat_sin(q)**2 for q in pts_q])
    max_trunc_E = 0.0
    for th in np.linspace(0.0, 0.5 * np.pi, 15):
        for ph in np.linspace(0.0, 0.25 * np.pi, 15):
            for rfac in [0.9, 1.0, 1.1]:
                qv = rfac * k0 * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
                max_trunc_E = max(max_trunc_E, abs(math.sqrt(float(design_row(qv) @ c_lat)) - E1_lat_sin(qv)))
    trunc_phase_err = 4.0 * (61.9 / (2.0 * HBARC)) * max_trunc_E
    assert trunc_phase_err < 1e-5

    rng = np.random.default_rng(202612)
    dE_meas = 1e-4 / (4.0 * T_coll)
    max_dA_E = 0.0
    f_filt_min = f_filt_0
    for _ in range(12):
        noise = rng.uniform(-dE_meas, dE_meas, size=4)
        coeffs = D_inv @ ((E_pts + noise)**2)
        E1_n = lambda q: np.sqrt(np.maximum(1.0, coeffs[0] + coeffs[1] * (q**2) + (coeffs[2] + 0.6 * coeffs[3]) * (q**4)))
        A_n, f_n = compute_3d_pw_free_overlap(E1_n, Z1_sq_ex, E_filt_fixed=Ek)
        f_filt_min = min(f_filt_min, f_n)
        max_dA_E = max(max_dA_E, abs(A_n - A2_pw_free))
    # Exact sharp Cauchy-Schwarz bound for fixed programmed filter center 2*E_filt:
    bound_E = (4.0 * T_coll + (4.0 / math.sqrt(math.e * f_filt_min)) * tau_hr) * lam_disp * dE_meas

    # Check relativistic factorization |Z1(q)|^2 = G(q)/(2*E1(q)) with ln G(q) 4-pt O_h fit (dipole form factor)
    # and 1% |Z1|^2 slope perturbation against exact Cauchy-Schwarz |Z1| bound
    r_s_MeVinv = 0.65 / HBARC
    G_dip = lambda q: (1.0 + (r_s_MeVinv**2) * (q**2) / 12.0)**(-2)
    Z_dip_ex = lambda q: G_dip(q) / (2.0 * E1_ex(q))
    c_logG = D_inv @ np.array([math.log(float(G_dip(np.linalg.norm(q)))) for q in pts_q])
    Z_dip_fit = lambda q: np.exp(c_logG[0] + c_logG[1] * (q**2) + (c_logG[2] + 0.6 * c_logG[3]) * (q**4)) / (2.0 * E1_ex(q))
    A_dip_ex, _ = compute_3d_pw_free_overlap(E1_ex, Z_dip_ex, E_filt_fixed=Ek)
    A_dip_fit, _ = compute_3d_pw_free_overlap(E1_ex, Z_dip_fit, E_filt_fixed=Ek)
    dA_Z_dip = abs(A_dip_fit - A_dip_ex)
    Z1_pert = lambda q: Z1_sq_ex(q) * (1.0 + 0.01 * (q - k0) / k0)
    A_Z_pert, _ = compute_3d_pw_free_overlap(E1_ex, Z1_pert, E_filt_fixed=Ek)
    dA_Z = abs(A_Z_pert - A2_pw_free)
    bound_Z_slope = 2.0 * (0.01 * (5.0 / (sig_r * k0)))
    assert max_dA_E <= bound_E and dA_Z_dip < 1e-5 and dA_Z <= bound_Z_slope and dA_Z < 1e-4
    print(f"  [3+1D Entangled PW Free Ref] |A2_free|={abs(A2_pw_free):.5f} (arg={math.degrees(np.angle(A2_pw_free)):+.2f} deg, f_filt={f_filt_0:.4f}) "
          f"vs |A1^2|={abs(A1_sq):.5f} (arg={math.degrees(np.angle(A1_sq)):+.2f} deg)")
    print(f"    |A2_free - A1^2|={pw_vs_a1sq_amp:.4f}, phase_diff={pw_vs_a1sq_phi:.4f} rad "
          f"({math.degrees(pw_vs_a1sq_phi):.2f} deg) -> A1^2 fails for PW shells [VERIFIED]")
    print(f"    4-pt O_h dispersion fit Lambda_disp={lam_disp:.4f}, O(a^4 q^6) trunc 4T*dE={trunc_phase_err:.2e}; "
          f"noisy E1 max |dA|={max_dA_E:.2e} <= {bound_E:.2e}")
    print(f"    |Z1|^2=G(q)/(2E1) dipole fit |dA|={dA_Z_dip:.2e}; 1% |Z1|^2 slope shift |dA|={dA_Z:.2e} <= {bound_Z_slope:.2e} [PASS]")


# =============================================================================
# MODULE 2: SU(3) Tree-Givens, Spatial Wilson-Line Linear Divergence Audit,
#           and Coherent Truncated-Ball 3D Spatial Stout Link Smearing
# =============================================================================
def verify_module2_su3_tree_givens_and_stout():
    print("\n" + "=" * 72)
    print("MODULE 2: SU(3) Tree-Givens, Wilson-Line Divergence & 3D Stout Smearing")
    print("=" * 72)
    rng = np.random.default_rng(2026)

    def rand_su3():
        Z = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) / math.sqrt(2.0)
        Q, R = np.linalg.qr(Z)
        Q = Q * (np.diag(R) / np.abs(np.diag(R)))
        Q /= np.linalg.det(Q)**(1.0 / 3.0)
        return Q

    U01, U12 = rand_su3(), rand_su3()
    V0, V1, V2 = rand_su3(), rand_su3(), rand_su3()

    I2 = sp.eye(2, format="csc", dtype=complex)
    Z2 = sp.csc_matrix([[1, 0], [0, -1]], dtype=complex)
    sm = sp.csc_matrix([[0, 1], [0, 0]], dtype=complex)

    def ferm_a_sparse(idx, n_modes):
        M = Z2 if idx > 0 else sm
        for k in range(1, n_modes):
            op = Z2 if k < idx else (sm if k == idx else I2)
            M = sp.kron(M, op, format="csc")
        return M

    # 2A. 3-site, 9-mode, 512-dim exact Tree-Givens operator identity
    u = [[ferm_a_sparse(3 * s + c, 9).toarray() for c in range(3)] for s in range(3)]
    udag = [[u[s][c].conj().T for c in range(3)] for s in range(3)]

    def build_tree_unitary(L01, L12, t1, t2):
        K01 = sum(udag[0][i] @ u[1][j] * L01[i, j] - udag[1][j] @ u[0][i] * L01[i, j].conj()
                  for i in range(3) for j in range(3))
        K12 = sum(udag[1][i] @ u[2][j] * L12[i, j] - udag[2][j] @ u[1][i] * L12[i, j].conj()
                  for i in range(3) for j in range(3))
        return expm(t2 * K12) @ expm(t1 * K01)

    t1, t2 = 0.63, 0.47
    Utree = build_tree_unitary(U01, U12, t1, t2)
    c0, c1, c2 = math.cos(t1), -math.sin(t1) * math.cos(t2), math.sin(t1) * math.sin(t2)
    W02 = U01 @ U12

    op_err = 0.0
    u_tilde = []
    for i in range(3):
        lhs = Utree @ u[0][i] @ Utree.conj().T
        rhs = (c0 * u[0][i]
               + c1 * sum(U01[i, j] * u[1][j] for j in range(3))
               + c2 * sum(W02[i, j] * u[2][j] for j in range(3)))
        op_err = max(op_err, float(np.linalg.norm(lhs - rhs)))
        u_tilde.append(lhs)

    I512 = np.eye(512, dtype=complex)
    ac_err, uni_err = 0.0, 0.0
    for i in range(3):
        gi = u_tilde[i] + u_tilde[i].conj().T
        uni_err = max(uni_err, float(np.linalg.norm(gi @ gi - I512)))
        for j in range(3):
            ac = u_tilde[i] @ u_tilde[j].conj().T + u_tilde[j].conj().T @ u_tilde[i]
            ac_err = max(ac_err, float(np.linalg.norm(ac - (1.0 if i == j else 0.0) * I512)))

    G_ferm = np.eye(512, dtype=complex)
    for s, Vs in enumerate([V0, V1, V2]):
        Hs = 1j * logm(Vs)
        gen = sum(udag[s][i] @ u[s][j] * Hs[i, j] for i in range(3) for j in range(3))
        G_ferm = expm(1j * gen) @ G_ferm
    U01_p = V0 @ U01 @ V1.conj().T
    U12_p = V1 @ U12 @ V2.conj().T
    Utree_p = build_tree_unitary(U01_p, U12_p, t1, t2)
    gauge_inv_err = float(np.linalg.norm(G_ferm.conj().T @ Utree @ G_ferm - Utree_p))
    cov_err = max(float(np.linalg.norm(G_ferm @ (Utree_p @ u[0][i] @ Utree_p.conj().T) @ G_ferm.conj().T
                                       - sum(V0[i, j] * u_tilde[j] for j in range(3))))
                  for i in range(3))
    assert op_err < 1e-13 and ac_err < 1e-13 and uni_err < 1e-13 and gauge_inv_err < 1e-13 and cov_err < 1e-13
    print(f"  2A. Tree-Givens (512-dim): op_err={op_err:.2e}, ac_err={ac_err:.2e}, "
          f"uni_err={uni_err:.2e}, gauge_inv={gauge_inv_err:.2e} (cov={cov_err:.2e})")

    # 2B. Disjoint-ball parallel factorization W_sm (4096-dim)
    U23 = rand_su3()
    us = [[ferm_a_sparse(3 * s + c, 12) for c in range(3)] for s in range(4)]
    uds = [[us[s][c].conj().T for c in range(3)] for s in range(4)]
    K01s = sum(uds[0][i] @ us[1][j] * U01[i, j] - uds[1][j] @ us[0][i] * U01[i, j].conj()
               for i in range(3) for j in range(3))
    K23s = sum(uds[2][i] @ us[3][j] * U23[i, j] - uds[3][j] @ us[2][i] * U23[i, j].conj()
               for i in range(3) for j in range(3))
    comm_balls = float(spla.norm(K01s @ K23s - K23s @ K01s))
    u6 = [[ferm_a_sparse(3 * s + c, 6).toarray() for c in range(3)] for s in range(2)]
    ud6 = [[u6[s][c].conj().T for c in range(3)] for s in range(2)]
    K01_6 = sum(ud6[0][i] @ u6[1][j] * U01[i, j] - ud6[1][j] @ u6[0][i] * U01[i, j].conj()
                for i in range(3) for j in range(3))
    K23_6 = sum(ud6[0][i] @ u6[1][j] * U23[i, j] - ud6[1][j] @ u6[0][i] * U23[i, j].conj()
                for i in range(3) for j in range(3))
    U01_6, U23_6 = expm(0.55 * K01_6), expm(0.72 * K23_6)
    O0 = sum(uds[0][c] @ us[0][c] for c in range(3))
    O2 = sum(uds[2][c] @ us[2][c] for c in range(3))
    psi = rng.normal(size=4096) + 1j * rng.normal(size=4096)
    psi /= np.linalg.norm(psi)
    apply_kron = lambda A, B, v: (A @ v.reshape(64, 64) @ B.T).reshape(-1)
    I64 = np.eye(64, dtype=complex)
    c0_w, c2_w = 0.6 + 0.2j, -0.4 + 0.5j
    lhs = apply_kron(U01_6, U23_6, (c0_w * O0 + c2_w * O2) @ apply_kron(U01_6.conj().T, U23_6.conj().T, psi))
    rhs = (c0_w * apply_kron(U01_6, I64, O0 @ apply_kron(U01_6.conj().T, I64, psi))
           + c2_w * apply_kron(I64, U23_6, O2 @ apply_kron(I64, U23_6.conj().T, psi)))
    fact_err = float(np.linalg.norm(lhs - rhs))
    assert comm_balls < 1e-14 and fact_err < 1e-14
    print(f"  2B. Disjoint-ball W_sm (4096-dim): ||[K01, K23]||={comm_balls:.2e}, fact_err={fact_err:.2e}")

    # 2C. Exact 1-loop 4D lattice spatial Wilson-line self-energy (Request 2: arXiv:1609.08102 Eq. (11)):
    #     Compare (i) unsmeared thin links (diverging as c_lin/a), (ii) uniform 3D spatial stout smearing
    #     at fixed physical radius r_link = 0.25 fm (converging to exact 3D Wilson-flow limit sqrt(pi/(32 t_fl))),
    #     and (iii) multiscale RG-blocked stout smearing (log k_0(l) steps per dyadic octave).
    r_s = 0.65
    r_link = 0.25
    t_fl = (r_link**2) / 6.0
    rho_st = 0.1
    C_F = 4.0 / 3.0
    cont_3dflow = math.sqrt(np.pi / (32.0 * t_fl))  # fm^-1

    def integrate_wl_2d(H2_fn, a_fm, r_ref, continuous_time=False, dyadic_split=False):
        """Exact Duffy-transformed (y = x*t, dy = x dt) Gauss-Legendre quadrature cancelling 1/sqrt(x^2+y^2)."""
        def seg(x0, x1, nx, nt):
            ux, wx = np.polynomial.legendre.leggauss(nx)
            ut, wt = np.polynomial.legendre.leggauss(nt)
            x = 0.5 * (x1 - x0) * ux + 0.5 * (x1 + x0)
            dx = 0.5 * (x1 - x0) * wx
            t = 0.5 * (ut + 1.0)
            dt = 0.5 * wt
            X, T = np.meshgrid(x, t, indexing="ij")
            Y = X * T
            K2 = 4.0 * (np.sin(0.5 * X)**2 + np.sin(0.5 * Y)**2)
            denom = (2.0 * np.sqrt(K2)) if continuous_time else np.sqrt(K2 * (K2 + 4.0))
            return float(np.sum((dx[:, None] * dt[None, :]) * H2_fn(X, Y) * X / denom))
        if dyadic_split:
            edges = [0.0]
            e = min(0.5 * np.pi, 0.25 * a_fm / r_ref)
            while e < np.pi:
                edges.append(e)
                e *= 2.0
            edges.append(np.pi)
            val = sum(2.0 * seg(edges[i], edges[i + 1], 48, 32) for i in range(len(edges) - 1))
        else:
            xs = min(np.pi, 20.0 * a_fm / r_ref)
            if xs < np.pi:
                val = 2.0 * (seg(0.0, xs, 96, 48) + seg(xs, np.pi, 96, 48))
            else:
                val = 2.0 * seg(0.0, np.pi, 128, 64)
        return (2.0 / np.pi) * val

    c_lin_unsm = integrate_wl_2d(lambda x, y: np.ones_like(x), 0.1, 0.1)
    c_lin_ks = integrate_wl_2d(lambda x, y: np.ones_like(x), 0.1, 0.1, continuous_time=True)
    # Exact 3D Watson value: 2*pi*W_3 = 1.58795577 (matching Eichten-Hill 2.1173 * alpha_s / a for C_F = 4/3)
    assert abs(c_lin_unsm - 1.58795577) < 1e-6
    print(f"  2C. 1-Loop Spatial Wilson-Line Self-Energy (1609.08102 Eq. 11; 4D c_lin={c_lin_unsm:.4f} [KS cont-time={c_lin_ks:.4f}] vs pi/2={np.pi/2:.4f}):")
    print(f"      Exact 3D spatial Wilson-flow continuum limit (r_link={r_link} fm): dm/(alpha_s C_F) = {cont_3dflow:.4f} fm^-1")
    for a_fm in [0.08, 0.0259, 0.0082, 0.002]:
        g2 = g2_running_2loop(a_fm)
        alp_s = g2 / (4.0 * np.pi)
        n_st = int(round(t_fl / (rho_st * a_fm**2)))
        H2_st = lambda x, y, ns=n_st: (1.0 - 4.0 * rho_st * (np.sin(0.5 * x)**2 + np.sin(0.5 * y)**2))**(2 * ns)
        c_st = integrate_wl_2d(H2_st, a_fm, r_link)
        c_st_ks = integrate_wl_2d(H2_st, a_fm, r_link, continuous_time=True)
        dm_unsm = c_lin_unsm / a_fm
        dm_st = c_st / a_fm
        dm_st_ks = c_st_ks / a_fm
        supp_unsm = math.exp(-dm_unsm * alp_s * C_F * r_s)
        supp_st = math.exp(-dm_st * alp_s * C_F * r_s)
        assert abs(dm_st - cont_3dflow) / cont_3dflow < 2e-3
        if a_fm <= 0.0021:
            assert abs(dm_st - cont_3dflow) / cont_3dflow < 5e-5
            assert abs(dm_st_ks - cont_3dflow) / cont_3dflow < 5e-5
        print(f"      a={a_fm:.4f} fm (n_st={n_st:5d}): unsmeared dm/(a_s C_F)={dm_unsm:7.2f} fm^-1 (exp(-dm r_s)={supp_unsm:.2e}) | "
              f"3D stout 4D={dm_st:.4f} / KS={dm_st_ks:.4f} fm^-1 (exp(-dm r_s)={supp_st:.3f})")

    # Dyadic Multiscale RG-Blocked Stout convergence at exact powers a = r_link / 2^L
    rho_rg = 1.0 / 12.0
    dm_rg_vals = []
    for L_rg in [2, 4, 6, 8]:
        a_d = r_link / (2**L_rg)
        def H2_rg(x, y):
            out = np.ones_like(x)
            for ell in range(L_rg):
                s = 2**ell
                kl = int(math.ceil(((L_rg - ell) * math.log(2.0)) / (2.0 * math.log(1.0 / (1.0 - 2.0 * rho_rg)))))
                out *= (1.0 - 4.0 * rho_rg * (np.sin(0.5 * s * x)**2 + np.sin(0.5 * s * y)**2))**(2 * kl)
            return out
        dm_rg = integrate_wl_2d(H2_rg, a_d, r_link, dyadic_split=True) / a_d
        dm_rg_vals.append(dm_rg)
    assert abs(dm_rg_vals[-1] - dm_rg_vals[-2]) / dm_rg_vals[-1] < 1e-3
    print(f"      Multiscale RG-blocked stout (a = r_link/2^L, L=2,4,6,8): "
          f"dm/(a_s C_F) = {', '.join(f'{v:.4f}' for v in dm_rg_vals)} fm^-1 [O(a^0) CONVERGED]")

    # 2D. Exact SU(3) Truncated-Ball 3D Spatial Stout Smearing + Smeared-Link Tree-Givens Identity
    L3 = 4
    U0 = np.empty((L3, L3, L3, 3, 3, 3), dtype=complex)
    G_tr = np.empty((L3, L3, L3, 3, 3), dtype=complex)
    for x in range(L3):
        for y in range(L3):
            for z in range(L3):
                G_tr[x, y, z] = rand_su3()
                for mu in range(3):
                    U0[x, y, z, mu] = rand_su3()

    def gauge_transform_3d(U, G):
        Up = np.empty_like(U)
        for x in range(L3):
            for y in range(L3):
                for z in range(L3):
                    for mu in range(3):
                        nx, ny, nz = (x + (mu == 0)) % L3, (y + (mu == 1)) % L3, (z + (mu == 2)) % L3
                        Up[x, y, z, mu] = G[x, y, z] @ U[x, y, z, mu] @ G[nx, ny, nz].conj().T
        return Up

    def stout_step_3d(U, rho=0.1, active_mask=None):
        Un = U.copy()
        for x in range(L3):
            for y in range(L3):
                for z in range(L3):
                    for mu in range(3):
                        if active_mask is not None and not active_mask[x, y, z, mu]:
                            continue
                        C = np.zeros((3, 3), dtype=complex)
                        for nu in range(3):
                            if nu == mu:
                                continue
                            x_nu = ((x + (nu == 0)) % L3, (y + (nu == 1)) % L3, (z + (nu == 2)) % L3)
                            x_mu = ((x + (mu == 0)) % L3, (y + (mu == 1)) % L3, (z + (mu == 2)) % L3)
                            C += rho * (U[x, y, z, nu] @ U[x_nu[0], x_nu[1], x_nu[2], mu]
                                        @ U[x_mu[0], x_mu[1], x_mu[2], nu].conj().T)
                            xm = ((x - (nu == 0)) % L3, (y - (nu == 1)) % L3, (z - (nu == 2)) % L3)
                            xm_mu = ((xm[0] + (mu == 0)) % L3, (xm[1] + (mu == 1)) % L3, (xm[2] + (mu == 2)) % L3)
                            C += rho * (U[xm[0], xm[1], xm[2], nu].conj().T @ U[xm[0], xm[1], xm[2], mu]
                                        @ U[xm_mu[0], xm_mu[1], xm_mu[2], nu])
                        Om = C @ U[x, y, z, mu].conj().T
                        Q = 0.5j * (Om.conj().T - Om) - (1j / 6.0) * np.trace(Om.conj().T - Om) * np.eye(3)
                        Un[x, y, z, mu] = expm(1j * Q) @ U[x, y, z, mu]
        return Un

    mask_D = np.zeros((L3, L3, L3, 3), dtype=bool)
    mask_D[1:3, 1:3, 1:3, :] = True  # Frozen exterior links at U^(0)!
    U_sm = U0.copy()
    U_sm_g = gauge_transform_3d(U0, G_tr)
    for _ in range(5):
        U_sm = stout_step_3d(U_sm, rho=0.1, active_mask=mask_D)
        U_sm_g = stout_step_3d(U_sm_g, rho=0.1, active_mask=mask_D)
    stout_cov_err = float(np.max(np.abs(U_sm_g - gauge_transform_3d(U_sm, G_tr))))
    stout_uni_err = max(float(np.linalg.norm(U_sm[x, y, z, mu] @ U_sm[x, y, z, mu].conj().T - np.eye(3)))
                        for x in range(L3) for y in range(L3) for z in range(L3) for mu in range(3))
    stout_det_err = max(abs(np.linalg.det(U_sm[x, y, z, mu]) - 1.0)
                        for x in range(L3) for y in range(L3) for z in range(L3) for mu in range(3))
    # Plug two adjacent truncated-ball stout-smeared links into Tree-Givens & verify exact local SU(3) invariance!
    L01_s, L12_s = U_sm[1, 1, 1, 0], U_sm[2, 1, 1, 0]
    L01_sg, L12_sg = U_sm_g[1, 1, 1, 0], U_sm_g[2, 1, 1, 0]
    G_f_s = np.eye(512, dtype=complex)
    for s, Vs in enumerate([G_tr[1, 1, 1], G_tr[2, 1, 1], G_tr[3, 1, 1]]):
        Hs = 1j * logm(Vs)
        gen = sum(udag[s][i] @ u[s][j] * Hs[i, j] for i in range(3) for j in range(3))
        G_f_s = expm(1j * gen) @ G_f_s
    Ut_s = build_tree_unitary(L01_s, L12_s, t1, t2)
    Ut_sg = build_tree_unitary(L01_sg, L12_sg, t1, t2)
    tree_stout_ginv = float(np.linalg.norm(G_f_s.conj().T @ Ut_s @ G_f_s - Ut_sg))
    assert stout_cov_err < 1e-13 and stout_uni_err < 1e-13 and stout_det_err < 1e-13 and tree_stout_ginv < 1e-13
    print(f"  2D. Truncated-ball 3D SU(3) stout (5 steps on 2^3 inside 4^3, frozen exterior):")
    print(f"      gauge_cov={stout_cov_err:.2e}, unitarity={stout_uni_err:.2e}, det=1 err={stout_det_err:.2e}, "
          f"stout-Tree-Givens gauge_inv={tree_stout_ginv:.2e} [PASS]")


# =============================================================================
# MODULE 3: Non-Abelian SU(2) Gauge-Leakage Bound (Pauli-Split vs Qubitization)
# =============================================================================
def verify_module3_gauge_leakage():
    print("\n" + "=" * 72)
    print("MODULE 3: Non-Abelian SU(2) Pauli-Split Trotter vs Qubitization Leakage")
    print("=" * 72)
    sx = np.array([[0, 1], [1, 0]], dtype=complex) / 2.0
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex) / 2.0
    sz = np.array([[1, 0], [0, -1]], dtype=complex) / 2.0
    Ts = [sx, sy, sz]
    eps = np.array([[0, 1], [-1, 0]], dtype=complex)

    dim_L = 5
    L_gen = [np.zeros((dim_L, dim_L), dtype=complex) for _ in range(3)]
    R_gen = [np.zeros((dim_L, dim_L), dtype=complex) for _ in range(3)]
    for c in range(3):
        L_gen[c][1:, 1:] = np.kron(-Ts[c].T, np.eye(2))
        R_gen[c][1:, 1:] = np.kron(np.eye(2), Ts[c])

    U_link = [[np.zeros((dim_L, dim_L), dtype=complex) for _ in range(2)] for _ in range(2)]
    for a in range(2):
        for b in range(2):
            U_link[a][b][1 + 2 * a + b, 0] = 1.0 / math.sqrt(2.0)
            for ap in range(2):
                for bp in range(2):
                    U_link[a][b][0, 1 + 2 * ap + bp] = eps[a, ap] * eps[b, bp] / math.sqrt(2.0)

    I2 = np.eye(2, dtype=complex); Z2 = np.diag([1.0, -1.0]); sm = np.array([[0, 1], [0, 0]], dtype=complex)

    def fop(idx):
        ops = [Z2] * idx + [sm] + [I2] * (3 - idx)
        M = ops[0]
        for o in ops[1:]:
            M = np.kron(M, o)
        return M

    c1, c2 = [fop(0), fop(1)], [fop(2), fop(3)]
    c1d, c2d = [x.conj().T for x in c1], [x.conj().T for x in c2]
    I_L, I_F = np.eye(dim_L, dtype=complex), np.eye(16, dtype=complex)
    rho1 = [sum(Ts[c][a, b] * (c1d[a] @ c1[b]) for a in range(2) for b in range(2)) for c in range(3)]
    rho2 = [sum(Ts[c][a, b] * (c2d[a] @ c2[b]) for a in range(2) for b in range(2)) for c in range(3)]

    H_terms = []
    for a in range(2):
        for b in range(2):
            t = np.kron(U_link[a][b], c1d[a] @ c2[b])
            H_terms.append(t + t.conj().T)
    H_hop = sum(H_terms)

    G_all = ([np.kron(L_gen[c], I_F) + np.kron(I_L, rho1[c]) for c in range(3)]
             + [np.kron(R_gen[c], I_F) + np.kron(I_L, rho2[c]) for c in range(3)])
    comm_tot = max(float(np.linalg.norm(g @ H_hop - H_hop @ g)) for g in G_all)
    comm_piece = max(float(np.linalg.norm(g @ H_terms[0] - H_terms[0] @ g)) for g in G_all)
    assert comm_tot < 1e-14 and comm_piece > 1.0

    C2_L = sum(g @ g for g in L_gen)
    H_E = 0.8 * np.kron(C2_L, I_F)
    H_M = 0.5 * np.kron(I_L, c1d[0] @ c1[0] + c1d[1] @ c1[1] - c2d[0] @ c2[0] - c2d[1] @ c2[1])
    H_tot = H_E + H_M + 0.5 * H_hop
    G2_op = sum(g @ g for g in G_all)
    gevals, gevecs = np.linalg.eigh(G2_op)
    phys_idx = np.where(np.abs(gevals) < 1e-10)[0]
    P_phys = gevecs[:, phys_idx] @ gevecs[:, phys_idx].conj().T
    P_perp = np.eye(80, dtype=complex) - P_phys

    psi_phys = np.zeros(80, dtype=complex)
    for k in phys_idx:
        if np.linalg.norm(H_hop @ gevecs[:, k]) > 0.1:
            psi_phys += (1.0 + 0.3j * k) * gevecs[:, k]
    psi_phys /= np.linalg.norm(psi_phys)
    assert np.linalg.norm(P_perp @ psi_phys) < 1e-14

    T = 4.0
    leak_exact = float(np.linalg.norm(P_perp @ (expm(-1j * H_tot * T) @ psi_phys)))
    assert leak_exact < 1e-14

    dts, l1s, l2s = [], [], []
    for r in [20, 40, 80, 160]:
        dt = T / r
        dts.append(dt)
        Ug = expm(-1j * (H_E + H_M) * dt / 2) @ expm(-1j * 0.5 * H_hop * dt) @ expm(-1j * (H_E + H_M) * dt / 2)
        lg = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Ug, r) @ psi_phys)))
        assert lg < 1e-13

        Us1 = (expm(-1j * 0.5 * H_terms[0] * dt) @ expm(-1j * 0.5 * H_terms[1] * dt)
               @ expm(-1j * (H_E + H_M) * dt)
               @ expm(-1j * 0.5 * H_terms[2] * dt) @ expm(-1j * 0.5 * H_terms[3] * dt))
        l1 = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Us1, r) @ psi_phys)))

        pieces = [0.5 * H_terms[0], 0.5 * H_terms[1], H_E + H_M, 0.5 * H_terms[2], 0.5 * H_terms[3]]
        Us2 = np.eye(80, dtype=complex)
        for P in pieces:
            Us2 = expm(-1j * P * dt / 2) @ Us2
        for P in reversed(pieces):
            Us2 = expm(-1j * P * dt / 2) @ Us2
        l2 = float(np.linalg.norm(P_perp @ (np.linalg.matrix_power(Us2, r) @ psi_phys)))
        l1s.append(l1); l2s.append(l2)
        print(f"  r={r:3d} (dt={dt:.4f}): exact/Qub={leak_exact:.2e}, grouped={lg:.2e}, "
              f"split_1st={l1:.3e}, split_2nd={l2:.3e}")

    slope1 = float(np.polyfit(np.log(dts), np.log(l1s), 1)[0])
    slope2 = float(np.polyfit(np.log(dts), np.log(l2s), 1)[0])
    assert 0.95 < slope1 < 1.05 and 1.95 < slope2 < 2.05
    print(f"  Fitted gauge-leakage slopes vs dt: 1st-order={slope1:.3f} (theory 1.0), "
          f"2nd-order={slope2:.3f} (theory 2.0) [PASS]")


# =============================================================================
# MODULE 4: Exact SU(3) Electric-Casimir Truncation Decay & 1/g Scaling
# =============================================================================
def verify_module4_su3_truncation():
    print("\n" + "=" * 72)
    print("MODULE 4: Exact SU(3) Single-Plaquette Electric-Casimir Truncation Bounds")
    print("=" * 72)

    def build_su3_plaq(Lmax, g):
        states = [(p, q) for p in range(Lmax + 1) for q in range(Lmax + 1)]
        idx = {s: i for i, s in enumerate(states)}
        n = len(states)
        H = np.zeros((n, n), dtype=float)
        for (p, q), i in idx.items():
            C2 = (p * p + q * q + p * q + 3 * p + 3 * q) / 3.0
            H[i, i] = 2.0 * (g**2) * C2
            for nxt in [(p + 1, q), (p - 1, q + 1), (p, q - 1), (p, q + 1), (p + 1, q - 1), (p - 1, q)]:
                if nxt in idx:
                    H[idx[nxt], i] -= 1.0 / (2.0 * g**2)
        return H, states, idx

    Lref = 16
    T = 5.0
    lam_needed = {}
    for g in [0.7, 0.8, 1.0, 1.4, 2.0]:
        Href, sref, iref = build_su3_plaq(Lref, g)
        ev_r, vv_r = np.linalg.eigh(Href)
        p0_r = np.zeros(len(sref), dtype=complex)
        p0_r[iref[(0, 0)]] = 1.0
        pT_r = vv_r @ (np.exp(-1j * ev_r * T) * (vv_r.T @ p0_r))
        errs = {}
        for L in range(1, 14):
            HL, sL, iL = build_su3_plaq(L, g)
            ev, vv = np.linalg.eigh(HL)
            p0 = np.zeros(len(sL), dtype=complex); p0[iL[(0, 0)]] = 1.0
            pT = vv @ (np.exp(-1j * ev * T) * (vv.T @ p0))
            emb = np.zeros(len(sref), dtype=complex)
            for s, ii in iL.items():
                emb[iref[s]] = pT[ii]
            errs[L] = float(np.linalg.norm(emb - pT_r))
        L_e6 = min(L for L, e in errs.items() if e < 1e-6)
        L_e12 = min(L for L, e in errs.items() if e < 1e-12)
        lam_needed[g] = (L_e6, L_e12)
        print(f"  g={g:.1f} (beta={6/g**2:5.2f}): E0={ev_r[0]:+.5f}, err(L=4)={errs[4]:.2e}, "
              f"err(L=8)={errs[8]:.2e}, err(L=12)={errs[12]:.2e} | L(1e-6)={L_e6}, L(1e-12)={L_e12}")
    assert lam_needed[1.0][1] <= 8 and lam_needed[0.8][1] <= 10
    assert lam_needed[0.7][0] >= lam_needed[1.0][0] >= lam_needed[2.0][0]
    print("  Verified super-exponential SU(3) electric-Casimir decay & weak-coupling 1/g growth [PASS]")


# =============================================================================
# MODULE 5: Exact-Diagonalization Multi-Volume Luescher vs Real-Time Scattering
#           in Periodic 1+1D Schwinger Model (Product & Entangled Phi(R)psi(r))
# =============================================================================
def build_periodic_schwinger(N_cell, a, m, g, L0_max=1):
    N = 2 * N_cell
    combos = list(combinations(range(N), N // 2))
    configs = [sum(1 << p for p in c) for c in combos]
    b2i = {m_val: i for i, m_val in enumerate(configs)}
    l0_vals = list(range(-L0_max, L0_max + 1))
    n_l0 = len(l0_vals)
    dim = len(configs) * n_l0
    rows, cols, data = [], [], []
    diag = np.zeros(dim, dtype=float)
    w = 1.0 / (2.0 * a)
    J = 0.5 * (g**2) * a
    jw_bnd = (-1.0) ** (N // 2 - 1)
    for fi, mask in enumerate(configs):
        Qs = [((mask >> n) & 1) - (n & 1) for n in range(N)]
        mass_E = m * sum((1 - 2 * (n & 1)) * Qs[n] for n in range(N))
        pref = []
        s = 0
        for n in range(N):
            s += Qs[n]
            pref.append(s)
        for li, l0 in enumerate(l0_vals):
            idx = fi * n_l0 + li
            diag[idx] = mass_E + J * sum((l0 + pref[n])**2 for n in range(N))
            for n in range(N - 1):
                if ((mask >> n) & 1) != ((mask >> (n + 1)) & 1):
                    nmask = mask ^ (1 << n) ^ (1 << (n + 1))
                    rows.append(b2i[nmask] * n_l0 + li); cols.append(idx); data.append(w)
            bl = (mask >> (N - 1)) & 1; bf = mask & 1
            if bl == 0 and bf == 1 and li + 1 < n_l0:
                nmask = mask ^ (1 << (N - 1)) ^ 1
                rows.append(b2i[nmask] * n_l0 + (li + 1)); cols.append(idx); data.append(w * jw_bnd)
            elif bl == 1 and bf == 0 and li - 1 >= 0:
                nmask = mask ^ (1 << (N - 1)) ^ 1
                rows.append(b2i[nmask] * n_l0 + (li - 1)); cols.append(idx); data.append(w * jw_bnd)
    H = sp.csr_matrix((data, (rows, cols)), shape=(dim, dim)) + sp.diags(diag, format="csr")
    return H, configs, b2i, l0_vals


def build_current_ops(N, configs, b2i, l0_vals):
    n_l0 = len(l0_vals)
    dim = len(configs) * n_l0
    jw_bnd = (-1.0) ** (N // 2 - 1)
    ops = []
    for n in range(N):
        rows, cols, data = [], [], []
        for fi, mask in enumerate(configs):
            if n < N - 1:
                b0 = (mask >> n) & 1; b1 = (mask >> (n + 1)) & 1
                if b0 != b1:
                    nmask = mask ^ (1 << n) ^ (1 << (n + 1))
                    nfi = b2i[nmask]
                    val = 1j if b0 == 0 else -1j
                    for li in range(n_l0):
                        rows.append(nfi * n_l0 + li); cols.append(fi * n_l0 + li); data.append(val)
            else:
                bl = (mask >> (N - 1)) & 1; bf = mask & 1
                if bl == 0 and bf == 1:
                    nmask = mask ^ (1 << (N - 1)) ^ 1; nfi = b2i[nmask]
                    for li in range(n_l0 - 1):
                        rows.append(nfi * n_l0 + li + 1); cols.append(fi * n_l0 + li); data.append(1j * jw_bnd)
                elif bl == 1 and bf == 0:
                    nmask = mask ^ (1 << (N - 1)) ^ 1; nfi = b2i[nmask]
                    for li in range(1, n_l0):
                        rows.append(nfi * n_l0 + li - 1); cols.append(fi * n_l0 + li); data.append(-1j * jw_bnd)
        ops.append(sp.csc_matrix((data, (rows, cols)), shape=(dim, dim), dtype=complex))
    return ops


def apply_gaussian_filter(H, psi, E_target, tau, E_min, E_max, eps=1e-10):
    c = 0.5 * (E_max + E_min)
    hw = 0.5 * (E_max - E_min) * 1.02
    x0 = (E_target - c) / hw
    sig = tau * hw
    D = max(40, int(math.ceil(2.2 * sig * math.sqrt(2.0 * math.log(10.0 / eps)))) + 15)
    M = max(256, 2 * D + 16)
    theta = np.pi * (np.arange(M) + 0.5) / M
    fx = np.exp(-0.5 * (sig * (np.cos(theta) - x0))**2)
    coeffs = (2.0 / M) * (np.cos(np.outer(np.arange(D + 1), theta)) @ fx)
    coeffs[0] *= 0.5
    nz = np.where(np.abs(coeffs) > eps * 1e-2)[0]
    D_eff = int(nz[-1]) if len(nz) else 1

    def Hs(v):
        return (H @ v - c * v) / hw

    T0 = psi.copy()
    out = coeffs[0] * T0
    if D_eff >= 1:
        T1 = Hs(T0)
        out = out + coeffs[1] * T1
    for k in range(2, D_eff + 1):
        T2 = 2.0 * Hs(T1) - T0
        out = out + coeffs[k] * T2
        T0, T1 = T1, T2
    return out, D_eff


def _setup_schwinger_system(N, m, g, L0_max=1):
    H, configs, b2i, l0_vals = build_periodic_schwinger(N // 2, 1.0, m, g, L0_max=L0_max)
    J_ops = build_current_ops(N, configs, b2i, l0_vals)
    E_max = float(spla.eigsh(H, k=1, which="LA", tol=1e-4, return_eigenvectors=False)[0]) + 1e-2
    ev_low, vec_low = spla.eigsh(H, k=N + 1, which="SA", tol=1e-11)
    ord_i = np.argsort(ev_low)
    ev_low = ev_low[ord_i]; vec_low = vec_low[:, ord_i]
    E0 = float(ev_low[0])
    vac = vec_low[:, 0].astype(complex)

    k_vals = [2.0 * np.pi * q / N for q in range(N // 2 + 1)]
    E1_k = []
    for k in k_vals:
        psi_k = sum(np.exp(1j * k * n) * (J_ops[n] @ vac) for n in range(N))
        psi_k /= np.linalg.norm(psi_k)
        ovs = np.abs(vec_low[:, 1:].conj().T @ psi_k)**2
        E1_k.append(float(ev_low[int(np.argmax(ovs)) + 1] - E0))
    M_cos = np.array([[math.cos(r * k) for r in range(len(k_vals))] for k in k_vals])
    c_disp = np.linalg.solve(M_cos, E1_k)
    E1_f = lambda k: sum(c_disp[r] * math.cos(r * k) for r in range(len(c_disp)))
    vg_f = lambda k: sum(-r * c_disp[r] * math.sin(r * k) for r in range(len(c_disp)))

    # Also measure single-meson overlap |Z1(k)| for all N lattice momenta (used by entangled free reference!)
    Jv = [J_ops[n] @ vac for n in range(N)]
    Z1_abs = np.zeros(N)
    for j in range(N):
        k = 2.0 * np.pi * j / N
        v_k = sum(np.exp(1j * k * n) * Jv[n] for n in range(N)) / math.sqrt(N)
        Z1_abs[j] = math.sqrt(float(np.sum(np.abs(vec_low[:, 1:].conj().T @ v_k)**2)))

    ks_grid = np.linspace(0.001, np.pi - 0.001, 2000)
    k_peak = float(ks_grid[np.argmax([E1_f(float(x)) for x in ks_grid])])
    return H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak, Z1_abs, Jv


def _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, q_targets):
    probes = {}
    for tag, q_op, tgt in q_targets:
        if q_op not in probes:
            k = 2.0 * np.pi * q_op / N
            Jk = sum(np.exp(1j * k * n) * J_ops[n] for n in range(N))
            Jmk = sum(np.exp(-1j * k * n) * J_ops[n] for n in range(N))
            v = Jk @ (Jmk @ vac)
            v = v - np.vdot(vac, v) * vac
            v /= np.linalg.norm(v)
            probes[q_op] = v

    tgts = [(2.0 * E1_f(2.0 * np.pi * q_op / N) if tgt is None else tgt) for (_, q_op, tgt) in q_targets]
    H_csc = H.tocsc()
    if N <= 12:
        mid = 0.5 * (min(tgts) + max(tgts))
        ev_all, vec_all = spla.eigsh(H_csc, k=min(80, H.shape[0] - 2), sigma=E0 + mid, which="LM")
        pools = [(ev_all, vec_all)]
    else:
        lo_sig = min(tgts) + 0.14
        hi_sig = max(tgts) - 0.12
        ev1, vc1 = spla.eigsh(H_csc, k=48, sigma=E0 + lo_sig, which="LM")
        ev2, vc2 = spla.eigsh(H_csc, k=48, sigma=E0 + hi_sig, which="LM")
        pools = [(ev1, vc1), (ev2, vc2)]

    results = {}
    for (tag, q_op, tgt), t_dE in zip(q_targets, tgts):
        v = probes[q_op]
        best_ov = -1.0
        best_entry = None
        for ev_s, vec_s in pools:
            ovs = np.abs(vec_s.conj().T @ v)**2
            if tgt is not None:
                cands = [i for i in range(len(ev_s)) if abs((ev_s[i] - E0) - tgt) < 0.015 and ovs[i] > 0.02]
                if not cands:
                    continue
                idx = max(cands, key=lambda i: ovs[i])
            else:
                cands = [i for i in range(len(ev_s)) if abs((ev_s[i] - E0) - t_dE) < 0.22]
                if not cands:
                    continue
                idx = max(cands, key=lambda i: ovs[i])
            if ovs[idx] > best_ov:
                best_ov = float(ovs[idx])
                best_entry = (float(ev_s[idx]), vec_s[:, idx])
        E_eig, evec = best_entry
        E2 = E_eig - E0
        res = float(np.linalg.norm(H @ evec - E_eig * evec))
        k_star = float(brentq(lambda kk: 2.0 * E1_f(kk) - E2, 0.001, k_peak))
        raw = -0.5 * k_star * N
        d_prin = ((raw + 0.5 * np.pi) % np.pi) - 0.5 * np.pi
        results[tag] = (E2, k_star, d_prin, res, best_ov, evec, v)
    return results


def cheb_expm_multiply(H, psi, dt, E_min, E_max, tol=1e-13):
    c = 0.5 * (E_max + E_min)
    hw = 0.5 * (E_max - E_min) * 1.01
    tau = hw * dt
    inv_hw = 1.0 / hw
    T0 = psi.copy()
    T1 = (H @ T0 - c * T0) * inv_hw
    out = float(jv(0, tau)) * T0 + (-2j * float(jv(1, tau))) * T1
    k = 2
    max_k = int(math.ceil(abs(tau) + 60 + 6.0 * (abs(tau)**(1.0 / 3.0))))
    phase_pow = -1.0 + 0.0j
    while k <= max_k:
        jk = float(jv(k, tau))
        if k > abs(tau) and abs(jk) < tol * 0.1:
            break
        T2 = 2.0 * ((H @ T1 - c * T1) * inv_hw) - T0
        out = out + (2.0 * phase_pow * jk) * T2
        T0, T1 = T1, T2
        phase_pow *= -1j
        k += 1
    return np.exp(-1j * c * dt) * out


def _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr, filt_eps=1e-8):
    k0 = 2.0 * np.pi * q_t / N
    vg = vg_f(k0)
    dt_tot = d0 / vg

    def wp_coeff(x0, km):
        c = np.array([np.exp(-((((n - x0 + N / 2) % N) - N / 2)**2) / (4.0 * sig**2) + 1j * km * n)
                      for n in range(N)], dtype=complex)
        return c / np.linalg.norm(c)

    c1_in = wp_coeff(-d0 / 2.0, +k0); c1_out = wp_coeff(+d0 / 2.0, +k0)
    v1_in = sum(c1_in[n] * (J_ops[n] @ vac) for n in range(N))
    v1_out = sum(c1_out[n] * (J_ops[n] @ vac) for n in range(N))
    V1_f, _ = apply_gaussian_filter(H, np.column_stack([v1_in, v1_out]), E0 + E1_f(k0),
                                    tau=tau_hr, E_min=E0, E_max=E_max, eps=filt_eps)
    p1_in = V1_f[:, 0] / np.linalg.norm(V1_f[:, 0])
    p1_out = V1_f[:, 1] / np.linalg.norm(V1_f[:, 1])

    c2_in = wp_coeff(+d0 / 2.0, -k0); c2_out = wp_coeff(-d0 / 2.0, -k0)
    v2_in = sum(c2_in[n] * (J_ops[n] @ p1_in) for n in range(N))
    v2_out = sum(c2_out[n] * (J_ops[n] @ p1_out) for n in range(N))
    V2_f, _ = apply_gaussian_filter(H, np.column_stack([v2_in, v2_out]), E0 + 2.0 * E1_f(k0),
                                    tau=tau_hr, E_min=E0, E_max=E_max, eps=filt_eps)
    p2_in = V2_f[:, 0] / np.linalg.norm(V2_f[:, 0])
    p2_out = V2_f[:, 1] / np.linalg.norm(V2_f[:, 1])

    V_ev = cheb_expm_multiply(H, np.column_stack([p1_in, p2_in]), dt_tot, E0, E_max)
    A0 = np.exp(-1j * E0 * dt_tot)
    A1 = complex(np.vdot(p1_out, V_ev[:, 0]))
    A2 = complex(np.vdot(p2_out, V_ev[:, 1]))
    S_hat = (A2 * A0) / (A1**2)
    return S_hat, 0.5 * float(np.angle(S_hat)), dt_tot, vg


def _build_entangled_shell_1d(N, k0, sig_cm, sig_r, d0, incoming=True):
    """Smooth periodic-image entangled state Phi_CM(R) * psi_rel^{in/out}(r) with sigma_CM = sigma_r."""
    sgn = -1.0 if incoming else +1.0
    C = np.zeros((N, N), dtype=complex)
    coords = np.arange(N) - N / 2.0
    for m1 in (-1, 0, 1):
        for m2 in (-1, 0, 1):
            X1 = coords[:, None] + m1 * N
            X2 = coords[None, :] + m2 * N
            R = 0.5 * (X1 + X2)
            r = X1 - X2
            phi_cm = np.exp(-(R**2) / (4.0 * sig_cm**2))
            term_pos = np.exp(-((r - d0)**2) / (4.0 * sig_r**2)) * np.exp(1j * sgn * k0 * r)
            term_neg = np.exp(-((r + d0)**2) / (4.0 * sig_r**2)) * np.exp(-1j * sgn * k0 * r)
            C += phi_cm * (term_pos + term_neg)
    return C / np.linalg.norm(C)


def verify_module5_schwinger_scattering():
    print("\n" + "=" * 72)
    print("MODULE 5: 1+1D Periodic Schwinger Exact-ED Luescher vs Product & Entangled RT")
    print("=" * 72)

    # 5A. Original coupling (m=0.5, g=0.9)
    print("\n--- 5A. Original Coupling (m=0.5, g=0.9): Exact Shift-Invert ED (N=10,12,14) ---")
    pts_09 = []
    sys_cache = {}
    for N in [10, 12, 14]:
        sys_cache[N] = _setup_schwinger_system(N, 0.5, 0.9, L0_max=1)
        H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak, _, _ = sys_cache[N]
        if N == 14:
            vac_ov = max(abs(complex(np.vdot(vac, J_ops[n] @ vac))) for n in range(N))
            assert vac_ov < 1e-13
            print(f"  N=14 (dim={H.shape[0]}): E0={E0:.6f}, M_V={E1_f(0.0):.6f}, |<vac|J_n|vac>|={vac_ov:.2e}")
        qs = [1, 2, 3] if N in (10, 12) else [1, 2, 3, 4]
        q_targets = [(str(q), q, None) for q in qs]
        if N in (10, 14):
            q_targets.append(("res", 2 if N == 14 else 1, 3.433))
        batch = _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, q_targets)
        for tag, q_op, tgt in q_targets:
            E2, ks, dp, res, ov, evec, v_raw = batch[tag]
            assert res < 1e-11
            pts_09.append((ks, dp, E2, N, tag, res, ov))
            if N == 14 and tag in ("1", "2", "3"):
                vf_old, _ = apply_gaussian_filter(H, v_raw, E0 + 2.0 * E1_f(2.0 * np.pi * q_op / N),
                                                  tau=7.0, E_min=E0, E_max=E_max)
                vf_old /= np.linalg.norm(vf_old)
                w_dom = abs(complex(np.vdot(evec, vf_old)))**2
                print(f"    N=14 q={tag} exact ED: E2={E2:.6f} (res={res:.1e}, dom_wt_in_tau7={w_dom*100:.1f}%), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")
            elif tag == "res":
                print(f"    N={N} resonance : E2={E2:.6f} (res={res:.1e}, ov={ov:.3f}), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")

    sys_cache[16] = _setup_schwinger_system(16, 0.5, 0.9, L0_max=1)
    pts_09.sort()
    ks_09, ds_09 = [0.0], [-0.5 * np.pi]
    for ks, dp, E2, N, tag, res, ov in pts_09:
        if abs(ks - ks_09[-1]) < 1e-4:
            continue
        d_u = (dp - np.pi) if (ks < 0.736 and dp > 0.0) else dp
        ks_09.append(ks); ds_09.append(d_u)
    pchip_09 = PchipInterpolator(np.array(ks_09), np.array(ds_09))

    for N, q_list, sig, d0, tau_hr in [(14, [2, 3], 1.6, 6.0, 2.5), (16, [3], 1.8, 7.0, 2.5)]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, _, _, _ = sys_cache[N]
        for q_t in q_list:
            k0 = 2.0 * np.pi * q_t / N
            S_hat, d_RT, dt_tot, vg = _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr)
            sig_eff = math.sqrt(sig**2 + 0.5 * (vg**2) * (tau_hr**2))
            ks_g = np.linspace(max(0.01, k0 - 1.2), min(ks_09[-1], k0 + 1.2), 1201)
            wk = np.exp(-4.0 * (sig_eff**2) * (ks_g - k0)**2)
            wk /= np.trapezoid(wk, ks_g)
            S_L = complex(np.trapezoid(wk * np.exp(2j * pchip_09(ks_g)), ks_g))
            d_Lavg = 0.5 * float(np.angle(S_L))
            diff = abs(d_RT - d_Lavg)
            status = "PASS" if diff < 0.05 else "WITHDRAWN (>0.05 rad, resonance-straddling)"
            print(f"    N={N} q={q_t}: d_RT={math.degrees(d_RT):+6.2f} deg (|S|={abs(S_hat):.4f}) vs "
                  f"d_Lavg={math.degrees(d_Lavg):+6.2f} deg | diff={diff:.4f} rad [{status}]")
            if not (N == 14 and q_t == 2):
                assert diff < 0.05

    # 5B. Clean Resonance-Free Elastic Benchmark (m=0.5, g=1.2) — Product Packets
    print("\n--- 5B. Resonance-Free Benchmark (m=0.5, g=1.2): Exact ED & Product Packets ---")
    pts_12 = []
    cache_12 = {}
    for N in [10, 12, 14]:
        cache_12[N] = _setup_schwinger_system(N, 0.5, 1.2, L0_max=1)
        H, J_ops, E0, E_max, vac, E1_f, vg_f, k_peak, _, _ = cache_12[N]
        qs = [1, 2, 3] if N == 10 else [1, 2, 3, 4]
        batch = _exact_two_meson_batch(H, J_ops, vac, E0, E1_f, k_peak, N, [(str(q), q, None) for q in qs])
        for q in qs:
            E2, ks, dp, res, ov, _, _ = batch[str(q)]
            assert res < 1e-11 and ov > 0.45
            if ks > 2.2 and dp > 0.0:
                dp -= np.pi
            pts_12.append((ks, dp, E2, N, q, res, ov))
            if N == 14:
                print(f"    N=14 q={q} exact ED: E2={E2:.6f} (res={res:.1e}, ov={ov:.3f}), "
                      f"k*={ks:.5f}, delta_L={math.degrees(dp):+6.2f} deg")
    pts_12.sort()
    ks_12 = np.array([0.0] + [p[0] for p in pts_12])
    ds_12 = np.array([0.5 * np.pi] + [p[1] for p in pts_12])
    pchip_12 = PchipInterpolator(ks_12, ds_12)
    cs_12 = CubicSpline(ks_12, ds_12)

    cache_12[16] = _setup_schwinger_system(16, 0.5, 1.2, L0_max=1)
    d_rt_12_N16 = {}
    for N, q_list, sig, d0, tau_hr in [(14, [2, 3], 1.6, 6.0, 2.5), (16, [2, 3, 4], 1.8, 7.0, 2.5)]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, _, _, _ = cache_12[N]
        for q_t in q_list:
            k0 = 2.0 * np.pi * q_t / N
            S_hat, d_RT, dt_tot, vg = _run_rt_scattering(H, J_ops, vac, E0, E_max, E1_f, vg_f, N, q_t, sig, d0, tau_hr)
            sig_eff = math.sqrt(sig**2 + 0.5 * (vg**2) * (tau_hr**2))
            ks_g = np.linspace(max(0.01, k0 - 1.2), min(float(ks_12[-1]), k0 + 1.2), 1201)
            wk = np.exp(-4.0 * (sig_eff**2) * (ks_g - k0)**2)
            wk /= np.trapezoid(wk, ks_g)
            d_Lp = 0.5 * float(np.angle(np.trapezoid(wk * np.exp(2j * pchip_12(ks_g)), ks_g)))
            d_Lc = 0.5 * float(np.angle(np.trapezoid(wk * np.exp(2j * cs_12(ks_g)), ks_g)))
            diff_p = abs(d_RT - d_Lp)
            assert diff_p < 0.05 and abs(d_RT - d_Lc) < 0.05
            print(f"    Product N={N} q={q_t}: d_RT={math.degrees(d_RT):+6.2f} deg (|S|={abs(S_hat):.4f}) vs "
                  f"L_pchip={math.degrees(d_Lp):+6.2f} / L_cubic={math.degrees(d_Lc):+6.2f} | diff={diff_p:.4f} rad [PASS]")
            if N == 16:
                d_rt_12_N16[q_t] = d_RT
    assert d_rt_12_N16[2] > 0.0 and d_rt_12_N16[3] < 0.0 and d_rt_12_N16[4] < d_rt_12_N16[3]

    # 5C. Entangled Phi_CM(R) * psi_rel(r) Shell States + Free Two-Body Dispersion Reference (Request 1!)
    print("\n--- 5C. Entangled Phi_CM(R)*psi_rel(r) Shell States + Free Two-Body Reference (g=1.2) ---")
    rng_n = np.random.default_rng(11419)
    d_ent_N16 = {}
    for N, q_list, sig_cm, sig_r, d0, tau_hr in [(14, [2, 3], 2.0, 2.0, 6.0, 2.5), (16, [2, 3, 4], 2.2, 2.2, 7.0, 2.5)]:
        H, J_ops, E0, E_max, vac, E1_f, vg_f, _, Z1_abs, Jv = cache_12[N]
        k_grid = np.array([2.0 * np.pi * j / N for j in range(N)])
        k_signed = np.where(k_grid > np.pi, k_grid - 2.0 * np.pi, k_grid)
        E1_lat = np.array([E1_f(float(k)) for k in k_signed])
        E_sum = E1_lat[:, None] + E1_lat[None, :]
        Z_prod = Z1_abs[:, None] * Z1_abs[None, :]
        K1, K2 = np.meshgrid(k_signed, k_signed, indexing="ij")
        Krel = 0.5 * np.abs(K1 - K2)
        valid = (Krel > 0.01) & (Krel < float(ks_12[-1]))

        for q_t in q_list:
            k0 = 2.0 * np.pi * q_t / N
            vg = vg_f(k0)
            dt_tot = d0 / vg
            C_in = _build_entangled_shell_1d(N, k0, sig_cm, sig_r, d0, incoming=True)
            C_out = _build_entangled_shell_1d(N, k0, sig_cm, sig_r, d0, incoming=False)
            sv = np.linalg.svd(C_in, compute_uv=False)
            p_sv = sv**2
            S_ent = float(-np.sum(p_sv[p_sv > 1e-15] * np.log(p_sv[p_sv > 1e-15])))
            purity = float(np.sum(p_sv**2))
            assert S_ent > 1.0 and purity < 0.45

            v2i = np.zeros_like(vac); v2o = np.zeros_like(vac)
            for n1 in range(N):
                v2i += J_ops[n1] @ sum(C_in[n1, n2] * Jv[n2] for n2 in range(N))
                v2o += J_ops[n1] @ sum(C_out[n1, n2] * Jv[n2] for n2 in range(N))
            V2f, _ = apply_gaussian_filter(H, np.column_stack([v2i, v2o]), E0 + 2.0 * E1_f(k0),
                                           tau=tau_hr, E_min=E0, E_max=E_max, eps=1e-8)
            p2i = V2f[:, 0] / np.linalg.norm(V2f[:, 0])
            p2o = V2f[:, 1] / np.linalg.norm(V2f[:, 1])
            A0 = np.exp(-1j * E0 * dt_tot)
            A2 = complex(np.vdot(p2o, cheb_expm_multiply(H, p2i, dt_tot, E0, E_max)))

            E_filt_fixed = E1_f(k0)
            F_filt = np.exp(-0.5 * (tau_hr**2) * (E_sum - 2.0 * E_filt_fixed)**2)
            W0_in = Z_prod * (np.fft.fft2(C_in) / N)
            W0_out = Z_prod * (np.fft.fft2(C_out) / N)
            W_in = F_filt * W0_in
            W_out = F_filt * W0_out
            f_filt_0 = float(min((np.linalg.norm(W_in)**2) / (np.linalg.norm(W0_in)**2),
                                 (np.linalg.norm(W_out)**2) / (np.linalg.norm(W0_out)**2)))
            A2_free = complex(np.sum(np.conj(W_out) * W_in * np.exp(-1j * E_sum * dt_tot))
                              / (np.linalg.norm(W_out) * np.linalg.norm(W_in)))
            S_hat_ent = A2 / (A0 * A2_free)
            d_RT_ent = 0.5 * float(np.angle(S_hat_ent))

            # Exact wavepacket-averaged Luescher S-matrix prediction using the exact complex free weight
            wt_cplx = np.conj(W_out) * W_in * np.exp(-1j * E_sum * dt_tot)
            d_L_ent = 0.5 * float(np.angle(np.sum(wt_cplx[valid] * np.exp(2j * pchip_12(Krel[valid]))) / np.sum(wt_cplx[valid])))
            diff_ent = abs(d_RT_ent - d_L_ent)
            assert diff_ent < 0.05

            # Propagate noisy dispersion error dE_max = 1e-3 / (2*dt_tot) at fixed programmed filter center 2*E_filt_fixed
            dE_max = 1e-3 / (2.0 * dt_tot)
            noise_E = rng_n.uniform(-dE_max, dE_max, size=N)
            E_sum_n = (E1_lat + noise_E)[:, None] + (E1_lat + noise_E)[None, :]
            F_n = np.exp(-0.5 * (tau_hr**2) * (E_sum_n - 2.0 * E_filt_fixed)**2)
            W_in_n = F_n * W0_in
            W_out_n = F_n * W0_out
            f_filt_n = float(min((np.linalg.norm(W_in_n)**2) / (np.linalg.norm(W0_in)**2),
                                 (np.linalg.norm(W_out_n)**2) / (np.linalg.norm(W0_out)**2)))
            f_filt_min = min(f_filt_0, f_filt_n)
            A2_free_n = complex(np.sum(np.conj(W_out_n) * W_in_n * np.exp(-1j * E_sum_n * dt_tot))
                                / (np.linalg.norm(W_out_n) * np.linalg.norm(W_in_n)))
            dA_free_err = abs(A2_free_n - A2_free)
            bound_5c = (2.0 * dt_tot + (4.0 / math.sqrt(math.e * f_filt_min)) * tau_hr) * dE_max
            assert dA_free_err <= bound_5c

            print(f"    Entangled N={N} q={q_t} (S_ent={S_ent:.3f}, pur={purity:.3f}, f_filt={f_filt_0:.3f}): "
                  f"d_RT={math.degrees(d_RT_ent):+6.2f} deg (|S|={abs(S_hat_ent):.4f}) vs "
                  f"Luescher={math.degrees(d_L_ent):+6.2f} deg | diff={diff_ent:.4f} rad, noisy_dA={dA_free_err:.2e} <= {bound_5c:.2e} [PASS]")
            if N == 16:
                d_ent_N16[q_t] = d_RT_ent
    assert d_ent_N16[2] > 0.0 and d_ent_N16[3] < 0.0 and d_ent_N16[4] < d_ent_N16[3]
    print("  Verified entangled Phi_CM(R)*psi_rel(r) estimator across sign reversal on N=14,16 [PASS]")


# =============================================================================
# MODULE 6: Unified End-to-End 3+1D Physical SU(3) Lattice QCD Resource Budget
#           (Coherent 3D Spatial Stout Link Smearing + Entangled Ref Calibration)
# =============================================================================
def solve_qcd_instance(sqrt_s_MeV, delta_rad, width_MeV, ell, identical, eps_tot,
                       richardson=False, r_s_fm=0.65, r_link_fm=0.25, rho_st=0.1,
                       f_1pi=0.5, Z_sm=1.0, lam_disp=3.2):
    Ek = 0.5 * sqrt_s_MeV
    k0 = math.sqrt(Ek**2 - M_PI**2)
    vg = k0 / Ek
    alpha_par = M_PI**2 / (Ek**3)
    alpha_perp = 1.0 / Ek
    id_fac = 2.0 if identical else 1.0
    P_PW = math.sin(delta_rad)**2
    sigma_tot_MeV2 = id_fac * 4.0 * np.pi * (2 * ell + 1) * P_PW / (k0**2)
    sigma_tot_fm2 = sigma_tot_MeV2 * (HBARC**2)

    eps_i = eps_tot / 6.0  # 6 error sources: lat, FV, sep, HR, trunc, alg(readout+ref)
    # 1. O(a^2) Symanzik lattice spacing
    scale2 = max(LAM_QCD**2 + k0**2, (k0**2) / 3.0)
    a_MeVinv = math.sqrt(2.0 * eps_i / scale2)
    a_fm = a_MeVinv * HBARC
    g2 = g2_running_2loop(a_fm)
    g = math.sqrt(g2)
    alpha_s = g2 / (4.0 * np.pi)

    # 2. G-parity 3-pion gap & outer Fourier-LCU filter window t_max
    Delta_HR = math.sqrt(9.0 * M_PI**2 + k0**2) - Ek
    tau_HR = math.sqrt(2.0 * math.log(4.0 / eps_i)) / Delta_HR
    t_max = tau_HR * math.sqrt(2.0 * math.log(4.0 / eps_i))

    # 3. Wavepacket widths & separation
    kappa = math.sqrt(8.0 * math.log(4.0 / eps_i))
    sig_crit = kappa * alpha_par / (4.0 * vg)
    dk_phys = min(k0, width_MeV / vg)
    if not richardson:
        sig_res = 1.0 / (dk_phys * math.sqrt(8.0 * eps_i))
        rich_mult = 1.0
    else:
        sig_res = (3.0 / (64.0 * eps_i))**0.25 / dk_phys
        rich_mult = 1.0 + 2.0**1.5

    sig_par = max(math.sqrt(2.0) * sig_crit, sig_res)
    d0_sep = max(kappa * sig_par / math.sqrt(1.0 - (sig_crit / sig_par)**2),
                 (1.0 / M_PI) * math.log(4.0 / eps_i))
    d0 = d0_sep + 2.0 * vg * t_max
    T_coll = d0 / (2.0 * vg)
    sig_par_T = math.sqrt(sig_par**2 + (alpha_par * T_coll / (2.0 * sig_par))**2)
    sig_perp = max(math.sqrt(alpha_perp * T_coll / 2.0), 0.5 * sig_res)
    sig_perp_T = math.sqrt(sig_perp**2 + (alpha_perp * T_coll / (2.0 * sig_perp))**2)

    # 4. Cubic box L
    L_coll = 0.5 * d0 * (1.0 + 1.0 / vg) + 0.5 * kappa * sig_par_T
    L_virt = (1.0 / M_PI) * math.log(4.0 / eps_i)
    L_filt_clear = d0 + 2.0 * vg * t_max + kappa * sig_par_T
    L_PW_MeVinv = max(2.0 * d0, L_coll, L_virt, L_filt_clear)
    L_G_MeVinv = max(L_PW_MeVinv, d0 + kappa * sig_perp_T)
    L_PW_fm = L_PW_MeVinv * HBARC
    N_PW = int(math.ceil(L_PW_fm / a_fm))
    V_PW = N_PW**3
    L_G_fm = L_G_MeVinv * HBARC
    N_G = int(math.ceil(L_G_fm / a_fm))
    V_G = N_G**3

    # 5. Truncation cutoffs
    T_lat = (2.0 * T_coll) / a_MeVinv
    T_lat_tot = (2.0 * T_coll + 2.0 * t_max) / a_MeVinv
    chi_l = 12.0 / g2 + 6.0
    Lam_prov = int(math.ceil(math.e * chi_l * T_lat_tot + math.log(3.0 * V_PW * chi_l * T_lat_tot / eps_i)))
    F_sc = 1.0 + math.log(3.0 * V_PW * T_lat_tot / (g2 * eps_i))
    aE_tot = a_MeVinv * (2.0 * Ek)
    Lam_sc = int(math.ceil((4.0 / g) * math.sqrt(F_sc + aE_tot) + 2.0 * (F_sc + aE_tot)))
    Q_prov = int(math.ceil(math.log2(Lam_prov + 1)))
    Q_sc = int(math.ceil(math.log2(Lam_sc + 1)))

    # 6. Evolution & outer Fourier-LCU filter cost per readout call
    cB, c_hop = 2.0, 18.0
    lam_int_dens = 9.0 * cB / g2 + c_hop
    lam_E_sc_dens = 1.5 * g2 * (Lam_sc**2 + 2.0 * Lam_sc)
    lam_E_prov_dens = 1.5 * g2 * (Lam_prov**2 + 2.0 * Lam_prov)
    T_q_sc = 1.5e4 * (math.log2(V_PW) + Q_sc**2)
    T_q_prov = 1.5e4 * (math.log2(V_PW) + Q_prov**2)
    Q_ev_PW = 0.5 * math.e * V_PW * lam_int_dens * T_lat + math.log(2.0 / eps_i)
    Q_ev_G = 0.5 * math.e * V_G * lam_int_dens * T_lat + math.log(2.0 / eps_i)
    C_ev_PW_sc = Q_ev_PW * T_q_sc
    C_ev_PW_prov = Q_ev_PW * T_q_prov
    C_ev_G_sc = Q_ev_G * T_q_sc
    C_ev_G_prov = Q_ev_G * T_q_prov

    lam_H_sc = (V_PW / a_MeVinv) * (lam_int_dens + lam_E_sc_dens)
    lam_H_prov = (V_PW / a_MeVinv) * (lam_int_dens + lam_E_prov_dens)
    B_sc = 1 + int(math.ceil(math.log2(2.0 * lam_H_sc * t_max / np.pi + 1.0)))
    B_prov = 1 + int(math.ceil(math.log2(2.0 * lam_H_prov * t_max / np.pi + 1.0)))
    t_max_lat = t_max / a_MeVinv
    Q_filt1_PW_sc = 0.5 * math.e * V_PW * lam_int_dens * (2.0 * t_max_lat) + B_sc * math.log(2.0 * B_sc / eps_i)
    Q_filt1_PW_prov = 0.5 * math.e * V_PW * lam_int_dens * (2.0 * t_max_lat) + B_prov * math.log(2.0 * B_prov / eps_i)
    Q_filt1_G_sc = 0.5 * math.e * V_G * lam_int_dens * (2.0 * t_max_lat) + B_sc * math.log(2.0 * B_sc / eps_i)
    Q_filt1_G_prov = 0.5 * math.e * V_G * lam_int_dens * (2.0 * t_max_lat) + B_prov * math.log(2.0 * B_prov / eps_i)
    R_filt = int(math.ceil((0.25 * np.pi) / f_1pi))

    # 7. Static AA rounds & COHERENT REVERSIBLE 3D SPATIAL STOUT LINK SMEARING AT FIXED PHYSICAL RADIUS r_link (Request 2!)
    sig_par_fm = sig_par * HBARC
    sig_perp_fm = sig_perp * HBARC
    d0_fm = d0 * HBARC
    c_lm = math.sqrt(3.0 * np.pi) if ell == 1 else math.sqrt(4.0 * np.pi)
    R_static_G = 0.25 * np.pi * (144.0 * ((8.0 * np.pi)**1.5) * (sig_par_fm * sig_perp_fm**2) / (Z_sm * r_s_fm**3))
    R_static_PW = 0.25 * np.pi * (144.0 * (8.0 * np.pi) * c_lm * (d0_fm * sig_par_fm**2) / (Z_sm * r_s_fm**3))

    R_cut_fm = 0.5 * r_s_fm + 2.0 * r_link_fm
    # Verify strict disjointness of the two truncated stout smearing balls across wavepacket support (d0 - kappa*sig/2 > 2*R_cut):
    assert (d0 - 0.5 * kappa * sig_par) * HBARC > 2.0 * R_cut_fm
    n_st = max(1, int(math.ceil((r_link_fm**2) / (6.0 * rho_st * a_fm**2))))
    V_cone = max(1.0, (4.0 / 3.0) * np.pi * ((R_cut_fm / a_fm)**3))
    V_ball_s = max(1.0, (4.0 / 3.0) * np.pi * ((r_s_fm / (2.0 * a_fm))**3))
    # Propagate Cayley-Hamilton fixed-point precision into state/Gauss-law error <= eps_i across all V_ball_s links & AA rounds:
    R_st_max = max(R_static_PW, R_static_G)
    b_grp = max(16, int(math.ceil(math.log2(16.0 * n_st * (4.0 * V_ball_s) * (2 * R_filt + 1) * (2.0 * R_st_max) / eps_i))))
    C_stout_1link = 4.0e3 * (b_grp**2)  # 4 staples (8 matmuls) + Omega + Cayley-Hamilton exp(iQ)*U
    n_peb_layers = 2 * int(math.ceil(math.sqrt(n_st)))
    anc_unif = n_peb_layers * (3.0 * V_cone) * (18.0 * b_grp)
    C_basis_sc = 2.0 * (3.0 * V_cone) * (18.0 * 50.0 * Q_sc**2)
    C_basis_prov = 2.0 * (3.0 * V_cone) * (18.0 * 50.0 * Q_prov**2)
    C_givens_ball = 2.0 * V_ball_s * (200.0 * b_grp)
    # 2 balls per AA round (one per pion under barrel-shift routing), Bennett d=2 checkpointing (4x)
    C_2ball_unif_sc = 2.0 * (4.0 * n_st * (3.0 * V_cone) * C_stout_1link + C_basis_sc + C_givens_ball)
    C_2ball_unif_prov = 2.0 * (4.0 * n_st * (3.0 * V_cone) * C_stout_1link + C_basis_prov + C_givens_ball)

    # Conditional Multiscale RG-Blocked Stout Smearing (O(a^-3 log a) per ball)
    rho_rg = 1.0 / 12.0
    L_RG = max(1, int(math.ceil(math.log2(max(2.0, r_link_fm / a_fm)))))
    rg_k_list = [int(math.ceil(((L_RG - l) * math.log(2.0)) / (2.0 * math.log(1.0 / (1.0 - 2.0 * rho_rg)))))
                 for l in range(L_RG)]
    rg_weighted_steps = sum(rg_k_list[l] / (8.0**l) for l in range(L_RG))
    rg_total_depth = sum(rg_k_list)
    b_grp_rg = max(16, int(math.ceil(math.log2(16.0 * rg_total_depth * (4.0 * V_ball_s) * (2 * R_filt + 1) * (2.0 * R_st_max) / eps_i))))
    anc_rg = 2.0 * int(math.ceil(math.sqrt(max(1.0, rg_weighted_steps)))) * (3.0 * V_cone) * (18.0 * b_grp_rg)
    C_2ball_rg_sc = 2.0 * (4.0 * rg_weighted_steps * (3.0 * V_cone) * (4.0e3 * b_grp_rg**2) + C_basis_sc + C_givens_ball)
    C_2ball_rg_prov = 2.0 * (4.0 * rg_weighted_steps * (3.0 * V_cone) * (4.0e3 * b_grp_rg**2) + C_basis_prov + C_givens_ball)

    # Barrel shift routing per AA round
    C_bshift_PW_sc = 4.0 * 4.0 * (24.0 * Q_sc * V_PW + 6.0 * V_PW) * (3.0 * math.log2(N_PW))
    C_bshift_PW_prov = 4.0 * 4.0 * (24.0 * Q_prov * V_PW + 6.0 * V_PW) * (3.0 * math.log2(N_PW))
    C_bshift_G_sc = 4.0 * 4.0 * (24.0 * Q_sc * V_G + 6.0 * V_G) * (3.0 * math.log2(N_G))
    C_bshift_G_prov = 4.0 * 4.0 * (24.0 * Q_prov * V_G + 6.0 * V_G) * (3.0 * math.log2(N_G))

    C_st_round_PW_unif_sc = C_bshift_PW_sc + C_2ball_unif_sc
    C_st_round_PW_unif_prov = C_bshift_PW_prov + C_2ball_unif_prov
    C_st_round_G_unif_sc = C_bshift_G_sc + C_2ball_unif_sc
    C_st_round_PW_rg_sc = C_bshift_PW_sc + C_2ball_rg_sc
    C_st_round_PW_rg_prov = C_bshift_PW_prov + C_2ball_rg_prov
    C_st_round_G_rg_sc = C_bshift_G_sc + C_2ball_rg_sc

    # 8. Unsmeared thin-link optimal radius r_eff(a) = min(r_s, 1 / delta_m_unsm(a)) (exact Watson c_lin = 1.5880)
    dm_unsm = 1.5880 * alpha_s * (4.0 / 3.0) / a_fm
    r_eff_unsm = min(r_s_fm, 1.0 / dm_unsm)
    R_static_PW_unsm = R_static_PW * ((r_s_fm / r_eff_unsm)**6)
    V_ball_unsm = max(1.0, (4.0 / 3.0) * np.pi * ((r_eff_unsm / (2.0 * a_fm))**3))
    C_2ball_unsm_sc = 2.0 * V_ball_unsm * (1.5e3 * Q_sc**2) * 20.0
    C_st_round_PW_unsm_sc = C_bshift_PW_sc + C_2ball_unsm_sc

    # Two-pion preparation per readout call
    C_prep_filt_PW_sc = 2.0 * (2 * R_filt) * Q_filt1_PW_sc * T_q_sc
    C_prep_filt_PW_prov = 2.0 * (2 * R_filt) * Q_filt1_PW_prov * T_q_prov
    C_prep_filt_G_sc = 2.0 * (2 * R_filt) * Q_filt1_G_sc * T_q_sc

    C_prep_stat_PW_unif_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_unif_sc)
    C_prep_stat_PW_unif_prov = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_unif_prov)
    C_prep_PW_unif_sc = C_prep_stat_PW_unif_sc + C_prep_filt_PW_sc
    C_prep_PW_unif_prov = C_prep_stat_PW_unif_prov + C_prep_filt_PW_prov
    C_prep_G_unif_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G * C_st_round_G_unif_sc) + C_prep_filt_G_sc
    C_prep_PW_rg_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_rg_sc) + C_prep_filt_PW_sc
    C_prep_PW_rg_prov = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW * C_st_round_PW_rg_prov) + C_prep_filt_PW_prov
    C_prep_G_rg_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G * C_st_round_G_rg_sc) + C_prep_filt_G_sc
    C_prep_PW_unsm_sc = 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW_unsm * C_st_round_PW_unsm_sc) + C_prep_filt_PW_sc

    # 9. Readout IQAE multipliers (explicit budget split: eps_2pi = eps_i/2, eps_0 = eps_i/6, eps_ref = eps_i/3)
    eps_2pi = 0.5 * eps_i
    eps_0 = eps_i / 6.0
    eps_ref_E = eps_i / 6.0
    eps_ref_Z = eps_i / 12.0
    eps_ref_FV = eps_i / 12.0

    P_Gauss = min(1.0, sigma_tot_MeV2 / (4.0 * np.pi * sig_perp**2))
    M_QAE_PW = (np.pi / (eps_2pi * math.sqrt(P_PW))) * math.log(200.0)
    M_QAE_G = (np.pi / (eps_2pi * math.sqrt(P_Gauss))) * math.log(200.0)
    M_Had_G = (1.0 / ((eps_2pi**2) * P_Gauss)) * math.log(200.0)
    M_QAE_0 = (np.pi / eps_0) * math.log(200.0)

    f_PW = 4.0 * rich_mult * M_QAE_PW
    f_GQ = 4.0 * rich_mult * M_QAE_G
    f_GH = 4.0 * rich_mult * M_Had_G
    f_0 = 4.0 * rich_mult * M_QAE_0  # 2 (Re/Im) * 2 (Grover A, A^dag)

    # 10. Entangled Two-Body Free Reference Calibration (Request 1: K_disp = 4 O_h momenta)
    # Calibrated at longer Richardson time t_ref = sqrt(2)*2*T_coll when richardson=True and shared across both widths.
    K_disp = 4
    t_ref_mult = math.sqrt(2.0) if richardson else 1.0
    R_filt_1pi = int(math.ceil((0.25 * np.pi) / math.sqrt(f_1pi)))
    M_disp_E = (np.pi * 4.0 * lam_disp / eps_ref_E) * math.log(200.0 * K_disp)
    M_disp_Z = (np.pi * 4.0 * lam_disp / eps_ref_Z) * math.log(200.0 * K_disp)
    M_unwrap = (np.pi / (np.pi / 8.0)) * math.log(200.0 * K_disp) * 2.0

    # (10a) Dedicated single-pion calibration box L_1 (Luescher FV shift <= eps_ref_FV; includes A_0(L_1) vacuum subtraction!)
    L1_MeVinv = max((1.0 / M_PI) * math.log(16.0 * M_PI * (t_ref_mult * T_coll) / eps_ref_FV), 4.0 * np.pi / k0)
    L1_fm = min(L_PW_fm, L1_MeVinv * HBARC)
    N1 = int(math.ceil(L1_fm / a_fm))
    V1 = N1**3
    Q_ev_1 = 0.5 * math.e * V1 * lam_int_dens * (t_ref_mult * T_lat) + math.log(2.0 / eps_i)
    T_q1_sc = 1.5e4 * (math.log2(max(V1, 2)) + Q_sc**2)
    T_q1_prov = 1.5e4 * (math.log2(max(V1, 2)) + Q_prov**2)
    C_ev_1_sc = Q_ev_1 * T_q1_sc
    C_ev_1_prov = Q_ev_1 * T_q1_prov
    R_static_1pi_L1 = 0.25 * np.pi * (12.0 * ((L1_fm / r_s_fm)**1.5) / math.sqrt(Z_sm))
    R_static_1pi_L1_unsm = R_static_1pi_L1 * ((r_s_fm / r_eff_unsm)**3)
    C_bshift_1_sc = 4.0 * 4.0 * (24.0 * Q_sc * V1 + 6.0 * V1) * (3.0 * math.log2(max(N1, 2)))
    C_bshift_1_prov = 4.0 * 4.0 * (24.0 * Q_prov * V1 + 6.0 * V1) * (3.0 * math.log2(max(N1, 2)))
    Q_f1_L1_sc = 0.5 * math.e * V1 * lam_int_dens * (2.0 * t_max_lat) + B_sc * math.log(2.0 * B_sc / eps_i)
    Q_f1_L1_prov = 0.5 * math.e * V1 * lam_int_dens * (2.0 * t_max_lat) + B_prov * math.log(2.0 * B_prov / eps_i)

    C_1pi_L1_unif_sc = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1 * (0.5 * C_bshift_1_sc + 0.5 * C_2ball_unif_sc))
                        + 2.0 * (2 * R_filt_1pi) * Q_f1_L1_sc * T_q1_sc)
    C_1pi_L1_unif_prov = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1 * (0.5 * C_bshift_1_prov + 0.5 * C_2ball_unif_prov))
                          + 2.0 * (2 * R_filt_1pi) * Q_f1_L1_prov * T_q1_prov)
    C_1pi_L1_rg_sc = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1 * (0.5 * C_bshift_1_sc + 0.5 * C_2ball_rg_sc))
                      + 2.0 * (2 * R_filt_1pi) * Q_f1_L1_sc * T_q1_sc)
    C_1pi_L1_rg_prov = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1 * (0.5 * C_bshift_1_prov + 0.5 * C_2ball_rg_prov))
                        + 2.0 * (2 * R_filt_1pi) * Q_f1_L1_prov * T_q1_prov)
    C_1pi_L1_unsm_sc = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1_unsm * (0.5 * C_bshift_1_sc + 0.5 * C_2ball_unsm_sc))
                        + 2.0 * (2 * R_filt_1pi) * Q_f1_L1_sc * T_q1_sc)

    # Full Grover 2x factor (4*M_disp_E + 2*M_unwrap for Re/Im & A/A^dag, 2*M_disp_Z) + vacuum phase A_0(L_1) on box L_1
    f_ref_E = 4.0 * M_disp_E + 2.0 * M_unwrap
    f_ref_Z = 2.0 * M_disp_Z
    T_ref_L1_unif_sc = K_disp * f_ref_E * (C_ev_1_sc + C_1pi_L1_unif_sc) + f_ref_E * C_ev_1_sc + K_disp * f_ref_Z * C_1pi_L1_unif_sc
    T_ref_L1_unif_prov = K_disp * f_ref_E * (C_ev_1_prov + C_1pi_L1_unif_prov) + f_ref_E * C_ev_1_prov + K_disp * f_ref_Z * C_1pi_L1_unif_prov
    T_ref_L1_rg_sc = K_disp * f_ref_E * (C_ev_1_sc + C_1pi_L1_rg_sc) + f_ref_E * C_ev_1_sc + K_disp * f_ref_Z * C_1pi_L1_rg_sc
    T_ref_L1_rg_prov = K_disp * f_ref_E * (C_ev_1_prov + C_1pi_L1_rg_prov) + f_ref_E * C_ev_1_prov + K_disp * f_ref_Z * C_1pi_L1_rg_prov
    T_ref_L1_unsm_sc = K_disp * f_ref_E * (C_ev_1_sc + C_1pi_L1_unsm_sc) + f_ref_E * C_ev_1_sc + K_disp * f_ref_Z * C_1pi_L1_unsm_sc

    # (10b) Ultra-conservative same-box L^3 calibration (zero FV mismatch; A_0(L) already measured in primary run!)
    R_static_1pi_same = 0.25 * np.pi * (12.0 * ((L_PW_fm / r_s_fm)**1.5) / math.sqrt(Z_sm))
    C_ev_same_ref_sc = (0.5 * math.e * V_PW * lam_int_dens * (t_ref_mult * T_lat) + math.log(2.0 / eps_i)) * T_q_sc
    C_ev_same_ref_prov = (0.5 * math.e * V_PW * lam_int_dens * (t_ref_mult * T_lat) + math.log(2.0 / eps_i)) * T_q_prov
    C_1pi_same_unif_sc = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_same * (0.5 * C_bshift_PW_sc + 0.5 * C_2ball_unif_sc))
                          + 2.0 * (2 * R_filt_1pi) * Q_filt1_PW_sc * T_q_sc)
    C_1pi_same_unif_prov = (2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_same * (0.5 * C_bshift_PW_prov + 0.5 * C_2ball_unif_prov))
                            + 2.0 * (2 * R_filt_1pi) * Q_filt1_PW_prov * T_q_prov)
    T_ref_same_unif_sc = K_disp * f_ref_E * (C_ev_same_ref_sc + C_1pi_same_unif_sc) + K_disp * f_ref_Z * C_1pi_same_unif_sc
    T_ref_same_unif_prov = K_disp * f_ref_E * (C_ev_same_ref_prov + C_1pi_same_unif_prov) + K_disp * f_ref_Z * C_1pi_same_unif_prov

    # 11. Logical qubits (including stout checkpointing ancillas) + Cross-encoding comparison
    qubits_sys_sc = 24 * Q_sc * V_PW + 6 * V_PW
    qubits_sys_prov = 24 * Q_prov * V_PW + 6 * V_PW
    qubits_sc = qubits_sys_sc + anc_unif
    qubits_prov = qubits_sys_prov + anc_unif
    qubits_orb = 54 * Q_sc * V_PW + 6 * V_PW + anc_unif
    n_A_ax = int(math.ceil(math.log2(64.0 * max(aE_tot, 10.0) * (V_PW**(4.0 / 3.0)) / (np.pi**2 * eps_i))))
    qubits_axial = 16 * n_A_ax * V_PW + 24 * V_PW + anc_unif

    # 12. Vacuum-oracle query counts (incl. A_0(L), A_0(L_1), and L_1 ref calibration)
    N_Uvac_ref_L1 = K_disp * (f_ref_E + f_ref_Z) * 2.0 * (2 * R_filt_1pi + 1) * (2.0 * R_static_1pi_L1) + f_ref_E
    N_Uvac_PW = f_PW * 2.0 * (2 * R_filt + 1) * (2.0 * R_static_PW) + f_0 + N_Uvac_ref_L1
    N_Uvac_GQ = f_GQ * 2.0 * (2 * R_filt + 1) * (2.0 * R_static_G) + f_0 + N_Uvac_ref_L1

    # Totals (dedicated L_1-box ref calibration is standard; same-box also reported!)
    T_ev_PW_sc = f_PW * C_ev_PW_sc + f_0 * C_ev_PW_sc
    T_ev_GQ_sc = f_GQ * C_ev_G_sc + f_0 * C_ev_G_sc
    T_ev_GH_sc = f_GH * C_ev_G_sc + f_0 * C_ev_G_sc

    T_tot_PW_unif_sc = f_PW * (C_ev_PW_sc + C_prep_PW_unif_sc) + f_0 * C_ev_PW_sc + T_ref_L1_unif_sc
    T_tot_PW_unif_prov = f_PW * (C_ev_PW_prov + C_prep_PW_unif_prov) + f_0 * C_ev_PW_prov + T_ref_L1_unif_prov
    T_tot_PW_unif_same_sc = f_PW * (C_ev_PW_sc + C_prep_PW_unif_sc) + f_0 * C_ev_PW_sc + T_ref_same_unif_sc
    T_tot_PW_rg_sc = f_PW * (C_ev_PW_sc + C_prep_PW_rg_sc) + f_0 * C_ev_PW_sc + T_ref_L1_rg_sc
    T_tot_PW_rg_prov = f_PW * (C_ev_PW_prov + C_prep_PW_rg_prov) + f_0 * C_ev_PW_prov + T_ref_L1_rg_prov
    T_tot_PW_unsm_sc = f_PW * (C_ev_PW_sc + C_prep_PW_unsm_sc) + f_0 * C_ev_PW_sc + T_ref_L1_unsm_sc
    T_tot_GQ_unif_sc = f_GQ * (C_ev_G_sc + C_prep_G_unif_sc) + f_0 * C_ev_G_sc + T_ref_L1_unif_sc
    T_tot_GQ_rg_sc = f_GQ * (C_ev_G_sc + C_prep_G_rg_sc) + f_0 * C_ev_G_sc + T_ref_L1_rg_sc
    T_tot_GH_unif_sc = f_GH * (C_ev_G_sc + C_prep_G_unif_sc) + f_0 * C_ev_G_sc + T_ref_L1_unif_sc

    return {
        "a_fm": a_fm, "g2": g2, "L_fm": L_PW_fm, "N_lat": N_PW, "V": V_PW, "L1_fm": L1_fm,
        "twoT_fm": 2.0 * T_coll * HBARC, "t_max_fm": t_max * HBARC,
        "n_st": n_st, "b_grp": b_grp, "Q_sc": Q_sc, "Q_prov": Q_prov, "B_sc": B_sc, "B_prov": B_prov,
        "qubits_sc": qubits_sc, "qubits_prov": qubits_prov, "qubits_orb": qubits_orb,
        "qubits_axial": qubits_axial, "n_A_ax": n_A_ax, "anc_unif": anc_unif, "anc_frac": anc_unif / qubits_sys_sc,
        "stout_vs_bsh": C_2ball_unif_sc / C_bshift_PW_sc, "rg_vs_bsh": C_2ball_rg_sc / C_bshift_PW_sc,
        "ref_L1_frac": T_ref_L1_unif_sc / T_tot_PW_unif_sc, "ref_same_frac": T_ref_same_unif_sc / T_tot_PW_unif_same_sc,
        "T_ev_PW_sc": T_ev_PW_sc, "T_ev_GQ_sc": T_ev_GQ_sc, "T_ev_GH_sc": T_ev_GH_sc,
        "T_tot_PW_unif_sc": T_tot_PW_unif_sc, "T_tot_PW_unif_prov": T_tot_PW_unif_prov,
        "T_tot_PW_unif_same_sc": T_tot_PW_unif_same_sc,
        "T_tot_PW_rg_sc": T_tot_PW_rg_sc, "T_tot_PW_rg_prov": T_tot_PW_rg_prov,
        "T_tot_PW_unsm_sc": T_tot_PW_unsm_sc,
        "T_tot_GQ_unif_sc": T_tot_GQ_unif_sc, "T_tot_GQ_rg_sc": T_tot_GQ_rg_sc,
        "T_tot_GH_unif_sc": T_tot_GH_unif_sc,
        "T_ref_L1_unif_sc": T_ref_L1_unif_sc, "T_ref_same_unif_sc": T_ref_same_unif_sc,
        "ratio_PW_sc": C_prep_PW_unif_sc / C_ev_PW_sc,
        "ratio_G_sc": C_prep_G_unif_sc / C_ev_G_sc,
        "N_Uvac_PW": N_Uvac_PW, "N_Uvac_GQ": N_Uvac_GQ,
    }


def verify_module6_qcd_resources():
    print("\n" + "=" * 72)
    print("MODULE 6: End-to-End 3+1D Physical SU(3) QCD Resource Budget & Exponents")
    print("=" * 72)

    # 6A. Audit of naive global Chebyshev-QSVT-inside-AA construction
    print("\n--- 6A. Audit of Naive Global Chebyshev-QSVT-Inside-AA [rho(770), Richardson] ---")
    r_s_fm = 0.65
    for eps in [1e-1, 1e-2, 1e-3]:
        eps_i = eps / 6.0
        Ek = 0.5 * 775.0; k0 = math.sqrt(Ek**2 - M_PI**2); vg = k0 / Ek
        a_MeVinv = math.sqrt(2.0 * eps_i / max(LAM_QCD**2 + k0**2, k0**2 / 3.0))
        a_fm = a_MeVinv * HBARC; g2 = g2_running_2loop(a_fm)
        kappa = math.sqrt(8.0 * math.log(4.0 / eps_i))
        sig_crit = kappa * (M_PI**2 / Ek**3) / (4.0 * vg)
        sig_res = (3.0 / (64.0 * eps_i))**0.25 / min(k0, 149.0 / vg)
        sig_par = max(math.sqrt(2.0) * sig_crit, sig_res)
        d0_old = max(kappa * sig_par / math.sqrt(1.0 - (sig_crit / sig_par)**2), (1.0 / M_PI) * math.log(4.0 / eps_i))
        T_old = d0_old / (2.0 * vg)
        sig_perp = max(math.sqrt((1.0 / Ek) * T_old / 2.0), 0.5 * sig_res)
        tau_HR = math.sqrt(2.0 * math.log(4.0 / eps_i)) / (math.sqrt(9.0 * M_PI**2 + k0**2) - Ek)
        R_AA_unit = (sig_par * HBARC) * ((sig_perp * HBARC)**2) / (r_s_fm**3)
        ratio_no_HE = R_AA_unit * (math.sqrt(2.0) * tau_HR * math.sqrt(math.log(4.0 / eps_i))) / (0.5 * math.e * 2.0 * T_old)
        L_old = max(2.0 * d0_old, 0.5 * d0_old * (1.0 + 1.0 / vg) + 0.5 * kappa * math.sqrt(sig_par**2 + ((M_PI**2 / Ek**3) * T_old / (2 * sig_par))**2))
        V_old = int(math.ceil(L_old * HBARC / a_fm))**3
        T_lat_old = (2.0 * T_old) / a_MeVinv
        chi_l = 12.0 / g2 + 6.0
        Lam_prov_old = int(math.ceil(math.e * chi_l * T_lat_old + math.log(3.0 * V_old * chi_l * T_lat_old / eps_i)))
        F_sc_old = 1.0 + math.log(3.0 * V_old * T_lat_old / (g2 * eps_i))
        Lam_sc_old = int(math.ceil((4.0 / math.sqrt(g2)) * math.sqrt(F_sc_old + a_MeVinv * 775.0) + 2.0 * (F_sc_old + a_MeVinv * 775.0)))
        lam_int_d = 18.0 / g2 + 18.0
        he_fac_sc = (lam_int_d + 1.5 * g2 * (Lam_sc_old**2 + 2.0 * Lam_sc_old)) / lam_int_d
        he_fac_prov = (lam_int_d + 1.5 * g2 * (Lam_prov_old**2 + 2.0 * Lam_prov_old)) / lam_int_d
        print(f"  eps={eps:.0e}: naive prep/ev (no H_E)={ratio_no_HE:5.1f}x | H_E penalty: sc={he_fac_sc:5.1f}x, prov={he_fac_prov:.2e}x")
    assert ratio_no_HE > 40.0 and he_fac_prov > 1e9

    # 6B. Full End-to-End Resource Table (Uniform 3D Stout Primary + RG-Blocked + Unsmeared + Entangled Ref!)
    benchmarks = [
        ("I=2 pi+pi+ (400 MeV)", 400.0, math.radians(-5.5), 400.0, 0, True),
        ("I=1 rho(770) (775 MeV)", 775.0, math.radians(90.0), 149.0, 1, True),
    ]
    for name, sqs, d_rad, wid, ell, ident in benchmarks:
        print(f"\n--- 6B. {name} (End-to-End: 3D Stout Prep + Evolution + Entangled Ref + Readout) ---")
        for rich in [False, True]:
            tag = "1-step Richardson O(sig_k^4)" if rich else "Bare O(sig_k^2)"
            print(f"  [{tag}]")
            for eps in [1e-1, 1e-2, 1e-3]:
                r = solve_qcd_instance(sqs, d_rad, wid, ell, ident, eps, richardson=rich)
                print(f"    eps={eps:.0e}: a={r['a_fm']:.4f} fm (n_st={r['n_st']:4d}), L={r['L_fm']:5.1f} fm "
                      f"(N={r['N_lat']:5d}, L1={r['L1_fm']:4.1f} fm), 2T={r['twoT_fm']:5.1f} fm, Q={r['Q_sc']}/{r['Q_prov']}, "
                      f"Qub(sc)={r['qubits_sc']:.2e} (anc={r['anc_frac']:.1e})")
                print(f"             T_ev(PW)={r['T_ev_PW_sc']:.2e} | T_PW_unif(sc/prov)={r['T_tot_PW_unif_sc']:.2e}/{r['T_tot_PW_unif_prov']:.2e} "
                      f"(same-box={r['T_tot_PW_unif_same_sc']:.2e}, ref_L1={r['ref_L1_frac']*100:.2f}%, st/bsh={r['stout_vs_bsh']:.2e})")
                print(f"             T_PW_RG(sc)={r['T_tot_PW_rg_sc']:.2e} | T_PW_unsm(sc)={r['T_tot_PW_unsm_sc']:.2e} | "
                      f"T_GQ_unif(sc)={r['T_tot_GQ_unif_sc']:.2e} | N_Uvac(PW)={r['N_Uvac_PW']:.2e}")

    r_cmp = solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, 1e-2, richardson=True)
    print(f"\n  Cross-Encoding Logical Qubit Comparison [rho(770), eps=1e-2, Richardson, N={r_cmp['N_lat']}]:")
    print(f"    KS irrep (semiclassical Q={r_cmp['Q_sc']} + stout anc) : {r_cmp['qubits_sc']:.2e} (anc={r_cmp['anc_unif']:.2e})")
    print(f"    KS irrep (provable Q={r_cmp['Q_prov']} + stout anc)      : {r_cmp['qubits_prov']:.2e}")
    print(f"    Orbifold QCD (54*Q*V+6V + stout anc)        : {r_cmp['qubits_orb']:.2e}")
    print(f"    Axial-gauge field basis (n_A={r_cmp['n_A_ax']} + anc)    : {r_cmp['qubits_axial']:.2e}")

    # 6C. Crossover & Asymptotic Continuum Scaling Exponents
    print("\n--- 6C. Uniform 3D Stout vs Barrel-Shift Crossover [rho(770), Richardson] ---")
    for p in [2, 4, 6, 8, 12, 16]:
        rc = solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, 10.0**(-p), richardson=True)
        print(f"  eps=1e-{p:02d}: stout/bshift={rc['stout_vs_bsh']:.3e}, rg/bshift={rc['rg_vs_bsh']:.3e}, anc/sys={rc['anc_frac']:.3e}")

    for label, eps_arr, is_asymp in [
        ("Intermediate [1e-5, 1e-8]", np.array([1e-5, 1e-6, 1e-7, 1e-8]), False),
        ("True Asymptotic [1e-13, 1e-16]", np.array([1e-13, 1e-14, 1e-15, 1e-16]), True),
    ]:
        rb = [solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, float(e), False) for e in eps_arr]
        rr = [solve_qcd_instance(775.0, math.radians(90.0), 149.0, 1, True, float(e), True) for e in eps_arr]
        fe = lambda lst, k: float(-np.polyfit(np.log(eps_arr), np.log(np.array([float(x[k]) for x in lst])), 1)[0])

        e_Qb, e_Qr = fe(rb, "qubits_sc"), fe(rr, "qubits_sc")
        e_anc = fe(rr, "anc_unif")
        e_ev_GH, e_ev_GQ, e_ev_PW = fe(rb, "T_ev_GH_sc"), fe(rb, "T_ev_GQ_sc"), fe(rb, "T_ev_PW_sc")
        e_ev_RGQ, e_ev_RPW = fe(rr, "T_ev_GQ_sc"), fe(rr, "T_ev_PW_sc")
        e_u_GH, e_u_GQ, e_u_PW = fe(rb, "T_tot_GH_unif_sc"), fe(rb, "T_tot_GQ_unif_sc"), fe(rb, "T_tot_PW_unif_sc")
        e_u_RGQ = fe(rr, "T_tot_GQ_unif_sc")
        e_u_RPW_sc, e_u_RPW_pr = fe(rr, "T_tot_PW_unif_sc"), fe(rr, "T_tot_PW_unif_prov")
        e_u_RPW_same = fe(rr, "T_tot_PW_unif_same_sc")
        e_rg_RPW_sc, e_rg_RPW_pr = fe(rr, "T_tot_PW_rg_sc"), fe(rr, "T_tot_PW_rg_prov")
        e_rg_RGQ = fe(rr, "T_tot_GQ_rg_sc")
        e_unsm_RPW, e_unsm_BPW = fe(rr, "T_tot_PW_unsm_sc"), fe(rb, "T_tot_PW_unsm_sc")
        e_ref_L1, e_ref_same = fe(rr, "T_ref_L1_unif_sc"), fe(rr, "T_ref_same_unif_sc")
        e_Uv_PW, e_Uv_GQ = fe(rr, "N_Uvac_PW"), fe(rr, "N_Uvac_GQ")

        print(f"\n--- Fitted Exponents: {label} ---")
        print(f"  Logical Qubits (bare / Rich. / stout anc)    : {e_Qb:.3f} (3.00) / {e_Qr:.3f} (2.25) / {e_anc:.3f} (2.00)")
        print(f"  Evol+Readout ONLY [G+H, G+Q, PW, RGQ, RPW]   : {e_ev_GH:.3f}, {e_ev_GQ:.3f}, {e_ev_PW:.3f}, {e_ev_RGQ:.3f}, {e_ev_RPW:.3f}")
        print(f"  END-TO-END Primary Uniform 3D Stout [Bare]   : G+Had={e_u_GH:.3f} (7.50), G+IQAE={e_u_GQ:.3f} (6.00), PW+IQAE={e_u_PW:.3f} (5.50)")
        print(f"  END-TO-END Primary Uniform 3D Stout [Rich.]  : G+IQAE={e_u_RGQ:.3f} (4.50), PW(sc/prov)={e_u_RPW_sc:.3f}/{e_u_RPW_pr:.3f} (4.25), PW_samebox={e_u_RPW_same:.3f} (4.25)")
        print(f"  END-TO-END Cond. RG-Blocked Stout [Rich.]    : G+IQAE={e_rg_RGQ:.3f} (4.25), PW(sc/prov)={e_rg_RPW_sc:.3f}/{e_rg_RPW_pr:.3f} (4.00)")
        print(f"  END-TO-END Unsmeared Baseline [Rich. / Bare] : PW Rich={e_unsm_RPW:.3f} (7.00), PW Bare={e_unsm_BPW:.3f} (8.50)")
        print(f"  Entangled Ref Calibration [L1-box / same-L]  : {e_ref_L1:.3f} (3.50) / {e_ref_same:.3f} (4.00)")
        print(f"  Vacuum Oracle Calls [Rich PW / Rich G+IQAE]  : {e_Uv_PW:.3f} (1.75) / {e_Uv_GQ:.3f} (2.00)")

        if is_asymp:
            assert 2.95 < e_Qb < 3.20 and 2.20 < e_Qr < 2.40 and 1.95 < e_anc < 2.15
            assert 7.45 < e_u_GH < 7.75 and 5.95 < e_u_GQ < 6.25 and 5.45 < e_u_PW < 5.75
            assert 4.45 < e_u_RGQ < 4.70 and 4.20 < e_u_RPW_sc < 4.45 and 4.20 < e_u_RPW_pr < 4.45
            assert 3.95 < e_rg_RPW_sc < 4.20 and 3.95 < e_rg_RPW_pr < 4.20
            assert 6.75 < e_unsm_RPW < 7.15 and 8.25 < e_unsm_BPW < 8.65
            assert 3.45 < e_ref_L1 < 3.70 and 3.95 < e_ref_same < 4.20
            assert 1.70 < e_Uv_PW < 1.90 and 1.95 < e_Uv_GQ < 2.15
    print("\n  All primary uniform-stout, RG-blocked, unsmeared, and entangled-ref exponents verified [PASS]")


def main():
    t0 = time.time()
    verify_module1_kinematics_and_filters()
    verify_module2_su3_tree_givens_and_stout()
    verify_module3_gauge_leakage()
    verify_module4_su3_truncation()
    verify_module5_schwinger_scattering()
    verify_module6_qcd_resources()
    print("\n" + "=" * 72)
    print(f"ALL 6 VERIFICATION MODULES PASSED in {time.time() - t0:.2f} s")
    print("=" * 72)


if __name__ == "__main__":
    main()
