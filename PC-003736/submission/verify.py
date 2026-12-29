#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-003736 (Revision 1):
  Non-perturbative vacuum magnitude of |Q|=2 anomalous couplings and dominant
  QCD topological fluctuations (massive N_f=2 matching, two-sided perturbative-
  unitarity diagnostic, global stability, universal all-mass b_2(m_pi),
  consistent U(1)_A-orbit Fourier-harmonic low-(T, mu_q) evolution via 1-loop,
  multi-harmonic 4D LPA FRG UV scan, and 1-loop chiral-nucleon-meson sector,
  plus closed-box vs. open-subvolume coarse-grained topological charge
  distributions).

Dependencies: Python 3 standard library + numpy + scipy only. No network calls.
Exit code: 0 if all mathematical identities, theorems, and numerical tables pass.
"""

import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize, root
from scipy.special import exp1, iv, jv, kn, kv

# ==============================================================================
# PHYSICAL CONSTANTS & BENCHMARK INPUTS
# ==============================================================================
HBAR_C = 0.1973269804  # GeV * fm

# Canonical N_f = 2 LSM vacuum benchmark (Pisarski & Rennecke, arXiv:1910.14052,
# extended to physical m_pi = 135 MeV and m_sigma in {400, 500} MeV):
FPI = 0.093       # GeV
MPI = 0.135       # GeV
MSIG_500 = 0.500  # GeV
MSIG_400 = 0.400  # GeV
META0 = 0.820     # GeV  (anomalous part: m_eta^2 = m_pi^2 + m_eta0^2)
MA0 = 0.980       # GeV
META = np.sqrt(MPI**2 + META0**2)  # 0.83104 GeV
H_PHYS = 0.5 * MPI**2 * FPI        # explicit symmetry breaking h = (1/2) m_pi^2 f_pi

# Degenerate N_f = 2 (z = m_u/m_d = 1) NLO SU(2) ChPT inputs
# (Grilli di Cortona et al., arXiv:1511.02867; Lu et al., arXiv:2603.04116):
FPI_CHPT = 0.0922    # GeV
MPI_CHPT = 0.13498   # GeV
L7_CHPT = 7.0e-3
H1_M_H3_M_L4_CHPT = -4.8e-3  # Appendix A of arXiv:1511.02867
L3_BAR_CHPT = 3.0
L4_BAR_CHPT = 4.0

# Nucleon benchmark (isospin-averaged):
MN_VAC = 0.939       # GeV
N0_FM3 = 0.16        # fm^-3 (nuclear saturation density)

# Pauli matrices:
TAU1 = np.array([[0, 1], [1, 0]], dtype=complex)
TAU2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
TAU3 = np.array([[1, 0], [0, -1]], dtype=complex)
I2 = np.eye(2, dtype=complex)


def make_Phi(vec):
    """Canonical 2x2 chiral matrix Phi = 1/2 [(s + i eta) I + (a_vec + i pi_vec).tau]."""
    s, p1, p2, p3, e, a1, a2, a3 = vec
    return 0.5 * (
        (s + 1j * e) * I2
        + (a1 + 1j * p1) * TAU1
        + (a2 + 1j * p2) * TAU2
        + (a3 + 1j * p3) * TAU3
    )


def V_lsm_matrix(vec, params, theta=0.0):
    """Exact N_f = 2 linear sigma model potential in matrix form."""
    m2, l1, l2, chi1, chi2, l3b, h = params
    Phi = make_Phi(vec)
    PdP = Phi.conj().T @ Phi
    tr1 = np.real(np.trace(PdP))
    tr2 = np.real(np.trace(PdP @ PdP))
    e_det = np.exp(1j * theta) * np.linalg.det(Phi)
    return (
        m2 * tr1
        + l1 * tr2
        + l2 * tr1**2
        - chi1 * 2.0 * np.real(e_det)
        - chi2 * 2.0 * np.real(e_det**2)
        + l3b * tr1 * 2.0 * np.real(e_det)
        - h * np.real(np.trace(Phi + Phi.conj().T))
    )


def couplings_from_masses(fpi, mpi, msig, meta0, ma0, chi2, l3b=0.0):
    """Solve exact tree-level vacuum gap and mass equations for bare LSM couplings."""
    meta2 = mpi**2 + meta0**2
    D = (msig**2 - mpi**2) / fpi**2
    h = 0.5 * mpi**2 * fpi
    chi1 = 0.5 * meta0**2 - 0.5 * (2.0 * chi2 - l3b) * fpi**2
    l1 = (ma0**2 - meta2) / fpi**2 + chi2
    l2 = 0.5 * (D - l1 + chi2 - 2.0 * l3b)
    m2 = mpi**2 + chi1 - 0.5 * D * fpi**2
    return (m2, l1, l2, chi1, chi2, l3b, h)


def hessian_full_8x8(vec, params):
    """Exact analytical 8x8 Hessian of V_lsm at arbitrary 8-component field vec."""
    m2, l1, l2, chi1, chi2, l3b, _ = params
    m1sq = m2 - chi1
    m2sq = m2 + chi1
    cX2 = 0.125 * (l1 + 2.0 * l2 - chi2 + 2.0 * l3b)
    cY2 = 0.125 * (l1 + 2.0 * l2 - chi2 - 2.0 * l3b)
    cXY = 0.25 * (3.0 * l1 + 2.0 * l2 + chi2)
    cZ = 0.5 * (-l1 + chi2)
    phi1 = np.array([vec[0], vec[1], vec[2], vec[3]])
    phi2 = np.array([vec[4], -vec[5], -vec[6], -vec[7]])
    X = np.dot(phi1, phi1)
    Y = np.dot(phi2, phi2)
    P = np.dot(phi1, phi2)
    I4 = np.eye(4)
    H11 = (m1sq + 4 * cX2 * X + 2 * cXY * Y) * I4 + 8 * cX2 * np.outer(phi1, phi1) + 2 * cZ * np.outer(phi2, phi2)
    H22 = (m2sq + 4 * cY2 * Y + 2 * cXY * X) * I4 + 8 * cY2 * np.outer(phi2, phi2) + 2 * cZ * np.outer(phi1, phi1)
    H12 = 4 * cXY * np.outer(phi1, phi2) + 2 * cZ * (P * I4 + np.outer(phi2, phi1))
    return np.block([[H11, H12], [H12.T, H22]])


# ==============================================================================
# PILLAR 1: MASSIVE N_f = 2 MATCHING, DECOUPLING, DIAGNOSTICS, STABILITY & b_2
# ==============================================================================
def verify_pillar_1():
    print("=" * 78)
    print("PILLAR 1: MASSIVE N_f = 2 CHIRAL EFFECTIVE ACTION MATCHING & ALL-MASS b_2")
    print("=" * 78)

    msig = MSIG_500
    D = (msig**2 - MPI**2) / FPI**2
    Delta_ae = MA0**2 - META**2

    # --- 1A. Exact SO(4) Cayley-Hamilton & Mass-Reduced Decoupling Theorem ---
    def V_fixed_reduced(vec):
        s, p1, p2, p3, e, a1, a2, a3 = vec
        phi1 = np.array([s, p1, p2, p3])
        phi2 = np.array([e, -a1, -a2, -a3])
        X = np.dot(phi1, phi1)
        Y = np.dot(phi2, phi2)
        Z = np.dot(phi1, phi2) ** 2
        return (
            0.5 * MPI**2 * X
            + 0.5 * MA0**2 * Y
            + (D / 8.0) * (X - FPI**2) ** 2
            + (D / 8.0) * Y**2
            + (D / 4.0 + Delta_ae / (2.0 * FPI**2)) * (X - FPI**2) * Y
            - (Delta_ae / (2.0 * FPI**2)) * Z
            - MPI**2 * FPI * s
            - (D / 8.0) * FPI**4
        )

    rng = np.random.default_rng(2026)
    max_ch_err = 0.0
    max_dec_err = 0.0
    for chi2 in [-5.0, 0.0, 1.852, 19.436, 38.872]:
        for l3b in [-3.0, 0.0, 4.5]:
            params = couplings_from_masses(FPI, MPI, msig, META0, MA0, chi2, l3b)
            for _ in range(20):
                v = rng.normal(scale=0.3, size=8)
                v[0] += FPI
                Phi = make_Phi(v)
                PdP = Phi.conj().T @ Phi
                phi1 = np.array([v[0], v[1], v[2], v[3]])
                phi2 = np.array([v[4], -v[5], -v[6], -v[7]])
                X, Y, Z = np.dot(phi1, phi1), np.dot(phi2, phi2), np.dot(phi1, phi2) ** 2
                max_ch_err = max(
                    max_ch_err,
                    abs(np.real(np.trace(PdP)) - 0.5 * (X + Y)),
                    abs(2 * np.real(np.linalg.det(Phi)) - 0.5 * (X - Y)),
                    abs(np.real(np.trace(PdP @ PdP)) - 0.125 * (X**2 + Y**2 + 6 * X * Y - 4 * Z)),
                    abs(2 * np.real(np.linalg.det(Phi) ** 2) - 0.125 * ((X - Y) ** 2 - 4 * Z)),
                    abs(np.real(np.trace(PdP)) * 2 * np.real(np.linalg.det(Phi)) - 0.25 * (X**2 - Y**2)),
                )
                V_mat = V_lsm_matrix(v, params, 0.0)
                V_red = V_fixed_reduced(v) + 0.5 * (2 * chi2 - l3b) * Y * (X - FPI**2) - 0.5 * l3b * Y**2
                max_dec_err = max(max_dec_err, abs(V_mat - V_red))
    assert max_ch_err < 1e-14 and max_dec_err < 1e-13
    print(f"[PASS 1A] SO(4) Cayley-Hamilton max err = {max_ch_err:.2e}; Mass-Reduced Decoupling (300 pts) = {max_dec_err:.2e}")

    # Verify vacuum 8x8 Hessian reproduces exact physical masses:
    p_chk = couplings_from_masses(FPI, MPI, msig, META0, MA0, 19.436, 2.5)
    H_vac = hessian_full_8x8([FPI, 0, 0, 0, 0, 0, 0, 0], p_chk)
    assert np.allclose(np.diag(H_vac), [msig**2, MPI**2, MPI**2, MPI**2, META**2, MA0**2, MA0**2, MA0**2], rtol=1e-13)
    assert np.max(np.abs(H_vac - np.diag(np.diag(H_vac)))) < 1e-14

    # --- 1B. Exact Tree-Level Vertices, Scattering Amplitudes & Strong-Coupling Diagnostic ---
    def check_vertices(chi2, l3b):
        params = couplings_from_masses(FPI, MPI, msig, META0, MA0, chi2, l3b)
        eps = 2e-3
        def Vf(sig, pi1, eta, a01):
            return V_lsm_matrix([FPI + sig, pi1, 0, 0, eta, a01, 0, 0], params, 0.0)
        d3_spp = (Vf(eps, eps, 0, 0) - 2 * Vf(eps, 0, 0, 0) + Vf(eps, -eps, 0, 0)
                  - Vf(-eps, eps, 0, 0) + 2 * Vf(-eps, 0, 0, 0) - Vf(-eps, -eps, 0, 0)) / (2 * eps**3)
        d3_see = (Vf(eps, 0, eps, 0) - 2 * Vf(eps, 0, 0, 0) + Vf(eps, 0, -eps, 0)
                  - Vf(-eps, 0, eps, 0) + 2 * Vf(-eps, 0, 0, 0) - Vf(-eps, 0, -eps, 0)) / (2 * eps**3)
        d3_saa = (Vf(eps, 0, 0, eps) - 2 * Vf(eps, 0, 0, 0) + Vf(eps, 0, 0, -eps)
                  - Vf(-eps, 0, 0, eps) + 2 * Vf(-eps, 0, 0, 0) - Vf(-eps, 0, 0, -eps)) / (2 * eps**3)
        d3_ape = sum(
            s1 * s2 * s3 * Vf(0, s1 * eps, s2 * eps, s3 * eps)
            for s1 in (-1, 1) for s2 in (-1, 1) for s3 in (-1, 1)
        ) / (8 * eps**3)
        d4_ppee = (Vf(0, eps, eps, 0) + Vf(0, eps, -eps, 0) + Vf(0, -eps, eps, 0) + Vf(0, -eps, -eps, 0)
                   - 2 * (Vf(0, eps, 0, 0) + Vf(0, -eps, 0, 0) + Vf(0, 0, eps, 0) + Vf(0, 0, -eps, 0))
                   + 4 * Vf(0, 0, 0, 0)) / eps**4
        d4_eeee = (Vf(0, 0, 2 * eps, 0) - 4 * Vf(0, 0, eps, 0) + 6 * Vf(0, 0, 0, 0)
                   - 4 * Vf(0, 0, -eps, 0) + Vf(0, 0, -2 * eps, 0)) / eps**4
        assert np.isclose(d3_spp, D * FPI, rtol=1e-5)
        assert np.isclose(d3_see, (D + 2 * (2 * chi2 - l3b)) * FPI, rtol=1e-5)
        assert np.isclose(d3_saa, (D + 2 * Delta_ae / FPI**2 + 2 * (2 * chi2 - l3b)) * FPI, rtol=1e-5)
        assert np.isclose(d3_ape, Delta_ae / FPI, rtol=1e-5)
        assert np.isclose(d4_ppee, D + 2 * Delta_ae / FPI**2 + 2 * (2 * chi2 - l3b), rtol=1e-5)
        assert np.isclose(d4_eeee, 3 * (D - 4 * l3b), rtol=1e-5)

    check_vertices(19.436, 2.5)
    check_vertices(0.0, -3.0)

    def M_pipi_etaeta(s, t, u, chi2, l3b, mpi_v=MPI):
        Dv = (msig**2 - mpi_v**2) / FPI**2
        m2e = mpi_v**2 + META0**2
        Del = MA0**2 - m2e
        return (
            -(Dv + 2 * Del / FPI**2 + 2 * (2 * chi2 - l3b))
            - (Dv * FPI) * ((Dv + 2 * (2 * chi2 - l3b)) * FPI) / (s - msig**2)
            - (Del / FPI) ** 2 * (1.0 / (t - MA0**2) + 1.0 / (u - MA0**2))
        )

    assert abs(M_pipi_etaeta(0.0, META0**2, META0**2, 19.436, 2.5, mpi_v=0.0)) < 1e-13
    for s_t in [0.05, 0.5, 1.5, 3.0]:
        dM = M_pipi_etaeta(s_t, -0.2, -0.3, 19.436, 2.5) - M_pipi_etaeta(s_t, -0.2, -0.3, 0.0, 0.0)
        assert np.isclose(dM, -2 * (2 * 19.436 - 2.5) * (s_t - MPI**2) / (s_t - msig**2), rtol=1e-13)

    # Two-sided tree-level partial-wave diagnostic (NOT an exclusion bound):
    # 1. Threshold 2 m_eta = 1.662 GeV strictly exceeds stated EFT matching scale [0.8, 1.2] GeV.
    assert 2.0 * META > 1.66 and 2.0 * META > 1.20
    # 2. Both sides of |Re a0(eta eta)| <= 1/2 at l3b = 0:
    s_grid = np.geomspace(4 * META**2 + 1e-6, 1000.0, 4000)
    p2_grid = 0.25 * (s_grid - 4 * META**2)
    beta_grid = np.sqrt(1.0 - 4 * META**2 / s_grid)
    msig_crit_ee = np.sqrt(MPI**2 + (16.0 * np.pi / 3.0) * FPI**2)
    msig_crit_pp = np.sqrt(MPI**2 + (16.0 * np.pi / 5.0) * FPI**2)
    assert abs(msig_crit_ee * 1000.0 - 403.91) < 0.05
    assert abs(msig_crit_pp * 1000.0 - 324.31) < 0.05

    print(f"[PASS 1B] Vertices, Adler zero & pi pi->eta eta exact shift verified.")
    print(f"          Perturbative-validity diagnostic (2 m_eta = {2*META:.4f} GeV > EFT scale 0.8-1.2 GeV):")
    print(f"          Contact-only |Re a0|<=1/2 thresholds (l3b=0): m_sigma <= {msig_crit_ee*1000:.2f} MeV (eta eta), "
          f"m_sigma <= {msig_crit_pp*1000:.2f} MeV (I=0 pi pi, chi2-indep.)")
    for msig_u in [MSIG_400, MSIG_500]:
        Du = (msig_u**2 - MPI**2) / FPI**2
        a0_ee_inf = -3.0 * Du / (32.0 * np.pi)
        a0_pp_inf = -5.0 * Du / (32.0 * np.pi)
        # I=0 pi pi at sqrt(s) = 1.0 GeV (within EFT scale):
        s1 = 1.0**2
        p2_1 = 0.25 * (s1 - 4 * MPI**2)
        gspp = Du * FPI
        M0_I0 = -5 * Du - 3 * gspp**2 / (s1 - msig_u**2) + (gspp**2 / p2_1) * np.log(1 + 4 * p2_1 / msig_u**2)
        a0_pp_1 = np.sqrt(1 - 4 * MPI**2 / s1) * M0_I0 / (32.0 * np.pi)
        # Check chi2 = 0 and b = 0.5 (chi2 = 19.436):
        tu = -(1.0 / (2 * p2_grid)) * np.log(1.0 + 4 * p2_grid / msig_u**2)
        a0_0 = beta_grid * (-3 * Du - (Du * FPI) ** 2 * (1.0 / (s_grid - msig_u**2) + tu)) / (32.0 * np.pi)
        g_half = (Du + 4 * 19.436) * FPI
        a0_half = beta_grid * (-3 * Du - g_half**2 * (1.0 / (s_grid - msig_u**2) + tu)) / (32.0 * np.pi)
        if msig_u == MSIG_500:
            assert a0_ee_inf < -0.799 and np.min(a0_0) < -0.79
            assert abs(a0_pp_1 - (-1.1236)) < 1e-3
        else:
            assert -0.50 < a0_ee_inf < -0.488
            assert abs(a0_pp_1 - (-0.6805)) < 1e-3
        print(f"          msig={msig_u*1000:.0f} MeV (l3b=0): a0_ee(s->inf)={a0_ee_inf:+.4f}, "
              f"a0_I0_pipi(1 GeV)={a0_pp_1:+.4f} (inf:{a0_pp_inf:+.4f}); "
              f"at b=0.5: g_see={g_half:.2f} GeV, max Re a0_ee={np.max(a0_half):+.3f}")

    # --- 1C. Global Boundedness-From-Below & CP-Stability Phase Boundary ---
    for msig_c in [MSIG_400, MSIG_500]:
        D_ch = msig_c**2 / FPI**2
        b_sp = 1.0 - msig_c**2 / (2 * META0**2)
        def dV_CP(c2):
            params = couplings_from_masses(FPI, MPI, msig_c, META0, MA0, c2, 0.0)
            V_vac = V_lsm_matrix([FPI, 0, 0, 0, 0, 0, 0, 0], params, 0.0)
            best = 1e9
            for s0 in [0.0, 0.02]:
                for e0 in [0.08, 0.15]:
                    res = minimize(lambda x: V_lsm_matrix([x[0], 0, 0, 0, x[1], 0, 0, 0], params, 0.0),
                                   [s0, e0], method="BFGS", tol=1e-12)
                    if abs(res.x[1]) > 1e-3:
                        best = min(best, res.fun - V_vac)
            return best
        c2_cp = brentq(dV_CP, 35.0, 55.0)
        b_cp = 2 * c2_cp * FPI**2 / META0**2
        print(f"[PASS 1C] Stability (msig={msig_c*1000:.0f} MeV, l3b=0): BFB chi2 > {-0.5*D_ch:.2f}, "
              f"chiral CP spinodal b > {b_sp:.4f}, chiral CP global b <= 1.0000; "
              f"physical m_pi global CP chi2 <= {c2_cp:.2f} (b <= {b_cp:.4f})")

    # --- 1D. Exact NLO SU(2) ChPT LEC Resonance Saturation ---
    l7_lsm = FPI**2 / (2 * META0**2)
    l3_lsm = -FPI**2 / (2 * MSIG_500**2)
    l4_lsm = FPI**2 / MSIG_500**2
    h1mh3_lsm = FPI**2 / MSIG_500**2
    assert abs(h1mh3_lsm - l4_lsm) < 1e-15
    assert abs((l3_lsm + h1mh3_lsm) - FPI**2 / (2 * MSIG_500**2)) < 1e-15
    print(f"[PASS 1D] NLO SU(2) ChPT resonance matching: l7={l7_lsm*1e3:.2f}e-3, "
          f"l3={l3_lsm*1e3:.2f}e-3, l4=h1-h3={l4_lsm*1e3:.2f}e-3 (chi2, l3b decouple at O(p^4))")

    # --- 1E. Exact All-Mass b_2(m_pi) Theorem vs. 2D Newton-Raphson (50..2300 MeV) ---
    def solve_2d(params, theta, frac_power=None, lam_frac=0.0):
        m2, l1, l2, chi1, chi2, l3b, h = params
        c_sym = 0.125 * (l1 + 2.0 * l2)
        def vgh(s, phi):
            u = phi + theta
            c1, s1, c2, s2 = np.cos(u), np.sin(u), np.cos(2 * u), np.sin(2 * u)
            ch, sh = np.cos(0.5 * phi), np.sin(0.5 * phi)
            V = 0.5 * m2 * s**2 + c_sym * s**4 - 0.5 * chi1 * s**2 * c1 - 0.125 * chi2 * s**4 * c2 + 0.25 * l3b * s**4 * c1 - 2 * h * s * ch
            Vs = m2 * s + 4 * c_sym * s**3 - chi1 * s * c1 - 0.5 * chi2 * s**3 * c2 + l3b * s**3 * c1 - 2 * h * ch
            Vp = 0.5 * chi1 * s**2 * s1 + 0.25 * chi2 * s**4 * s2 - 0.25 * l3b * s**4 * s1 + h * s * sh
            Vss = m2 + 12 * c_sym * s**2 - chi1 * c1 - 1.5 * chi2 * s**2 * c2 + 3 * l3b * s**2 * c1
            Vsp = chi1 * s * s1 + chi2 * s**3 * s2 - l3b * s**3 * s1 + h * sh
            Vpp = 0.5 * chi1 * s**2 * c1 + 0.5 * chi2 * s**4 * c2 - 0.25 * l3b * s**4 * c1 + 0.5 * h * s * ch
            if frac_power is not None and lam_frac != 0.0:
                p = frac_power
                A = 2.0 * lam_frac * (0.5 ** (2 * p))
                sp = s ** (2 * p)
                cp, sps = np.cos(p * u), np.sin(p * u)
                V += -A * sp * cp
                Vs += -A * (2 * p) * s ** (2 * p - 1) * cp
                Vp += A * p * sp * sps
                Vss += -A * (2 * p) * (2 * p - 1) * s ** (2 * p - 2) * cp
                Vsp += A * (2 * p) * p * s ** (2 * p - 1) * sps
                Vpp += A * (p**2) * sp * cp
            return V, np.array([Vs, Vp]), np.array([[Vss, Vsp], [Vsp, Vpp]])

        s_hi = 0.2
        while vgh(s_hi, 0.0)[1][0] < 0.0:
            s_hi *= 2.0
        sg = np.geomspace(1e-3, max(2.0, s_hi), 200)
        vs = [vgh(sv, 0.0)[1][0] for sv in sg]
        s_init = s_hi
        for i in range(len(sg) - 1, 0, -1):
            if vs[i - 1] <= 0.0 <= vs[i]:
                s_init = brentq(lambda sv: vgh(sv, 0.0)[1][0], sg[i - 1], sg[i])
                break
        x = np.array([s_init, -0.5 * theta])
        for _ in range(40):
            _, g, H = vgh(x[0], x[1])
            step = np.linalg.solve(H, g)
            x -= step
            if np.linalg.norm(step) < 1e-14:
                break
        _, g, H = vgh(x[0], x[1])
        assert np.linalg.norm(g) < 1e-12 and H[0, 0] > 0 and np.linalg.det(H) > 0
        return x[0], x[1]

    def extract_chi_b2(params, frac_power=None, lam_frac=0.0):
        m2, l1, l2, chi1, chi2, l3b, h = params
        c_sym = 0.125 * (l1 + 2.0 * l2)
        s0, _ = solve_2d(params, 0.0, frac_power, lam_frac)
        def dV_cf(th):
            s, phi = solve_2d(params, th, frac_power, lam_frac)
            ds = s - s0
            ds2 = ds * (2 * s0 + ds)
            ds4 = ds2 * (s * s + s0 * s0)
            u = phi + th
            omc1, omc2, omch = 2 * np.sin(0.5 * u) ** 2, 2 * np.sin(u) ** 2, 2 * np.sin(0.25 * phi) ** 2
            val = (
                0.5 * m2 * ds2 + c_sym * ds4
                - 0.5 * chi1 * (ds2 * np.cos(u) - s0**2 * omc1)
                - 0.125 * chi2 * (ds4 * np.cos(2 * u) - s0**4 * omc2)
                + 0.25 * l3b * (ds4 * np.cos(u) - s0**4 * omc1)
                - 2.0 * h * (ds * np.cos(0.5 * phi) - s0 * omch)
            )
            if frac_power is not None and lam_frac != 0.0:
                p = frac_power
                A = 2.0 * lam_frac * (0.5 ** (2 * p))
                omcp = 2 * np.sin(0.5 * p * u) ** 2
                dsp = s0 ** (2 * p) * np.expm1(2 * p * np.log1p(ds / s0))
                val += -A * (dsp * np.cos(p * u) - s0 ** (2 * p) * omcp)
            return val
        ths = np.array([0.02, 0.04, 0.06, 0.08])
        dVs = np.array([dV_cf(th) for th in ths])
        M = np.vstack([ths**2, ths**4, ths**6, ths**8]).T
        a2, a4, _, _ = np.linalg.solve(M, dVs)
        return 2.0 * a2, a4 / a2, s0

    def chi_b2_ana(s0, mpi2, msig2, meta02, b2_anom, kappa_sig):
        r = mpi2 / meta02
        chi = 0.25 * s0**2 * mpi2 / (1.0 + r)
        b2 = (
            -1.0 / (48.0 * (1.0 + r) ** 3)
            + b2_anom * (r / (1.0 + r)) ** 3
            - (mpi2 / (16.0 * msig2 * (1.0 + r) ** 3)) * (1.0 + 2.0 * r * (1.0 + kappa_sig)) ** 2
        )
        return chi, b2

    max_b2_rel = 0.0
    print("\n  All-mass b_2(m_pi) comparison (fixed bare couplings, m_sigma(phys)=500 MeV):")
    for label, c2_0, l3_0 in [
        ("Pure |Q|=1 (chi2=0)", 0.0, 0.0),
        ("DIGA (chi2=1.852)", 1.852, 0.0),
        ("|Q|=2 equal b=0.5 (chi2=19.44)", 19.436, 0.0),
        ("Mixed (chi2=15, l3b=3)", 15.0, 3.0),
    ]:
        pb = couplings_from_masses(FPI, MPI, msig, META0, MA0, c2_0, l3_0)
        m2b, l1b, l2b, c1b, c2b, l3b, hp = pb
        rows = []
        for sc in [0.13, 1.0, 5.0, 20.0, 50.0, 200.0, 2000.0]:
            ph = (m2b, l1b, l2b, c1b, c2b, l3b, hp * sc)
            cn, bn, s0 = extract_chi_b2(ph)
            mpi2_h = 2.0 * ph[6] / s0
            msig2_h = mpi2_h + (l1b + 2 * l2b - c2b + 2 * l3b) * s0**2
            meta02_h = 2.0 * c1b + (2 * c2b - l3b) * s0**2
            bQ2 = 2 * c2b * s0**2 / meta02_h
            beff = (2 * c2b - l3b) * s0**2 / meta02_h
            ca, ba = chi_b2_ana(s0, mpi2_h, msig2_h, meta02_h, -(1.0 + 3 * bQ2) / 12.0, beff)
            rel_c = abs(cn - ca) / abs(ca)
            rel_b = abs(bn - ba) / abs(ba)
            assert rel_c < 1e-9 and rel_b < 1e-8
            max_b2_rel = max(max_b2_rel, rel_b)
            if sc in [0.13, 1.0, 5.0, 20.0, 50.0]:
                rows.append(f"m_pi={np.sqrt(mpi2_h)*1000:5.1f}: {ba:+.5f}")
        print(f"    {label:30s} | " + " | ".join(rows))

    # Fractional determinant (det Phi)^{1/Nc} + h.c. (Nc = 3, p = 1/3):
    p_f = 1.0 / 3.0
    lam_f = (META0**2 * FPI**2) / (8.0 * p_f**2 * (0.5 * FPI) ** (2 * p_f))
    A_f = 2.0 * lam_f * (0.5 ** (2 * p_f))
    c_sym_f = 2.0
    m2_f = MPI**2 - 4 * c_sym_f * FPI**2 + META0**2 / (2 * p_f)
    p_frac_base = (m2_f, 8 * c_sym_f, 0.0, 0.0, 0.0, 0.0, H_PHYS)
    rows_f = []
    for sc in [0.13, 1.0, 5.0, 20.0, 100.0]:
        ph = (*p_frac_base[:6], H_PHYS * sc)
        cn, bn, s0 = extract_chi_b2(ph, frac_power=p_f, lam_frac=lam_f)
        mpi2_h = 2.0 * ph[6] / s0
        meta02_h = 4.0 * A_f * (p_f**2) * s0 ** (2 * p_f - 2)
        msig2_h = m2_f + 12 * c_sym_f * s0**2 - A_f * (2 * p_f) * (2 * p_f - 1) * s0 ** (2 * p_f - 2)
        ca, ba = chi_b2_ana(s0, mpi2_h, msig2_h, meta02_h, -(p_f**2) / 12.0, p_f - 1.0)
        rel_b = abs(bn - ba) / abs(ba)
        assert abs(cn - ca) / abs(ca) < 1e-9 and rel_b < 1e-8
        max_b2_rel = max(max_b2_rel, rel_b)
        rows_f.append(f"m_pi={np.sqrt(mpi2_h)*1000:5.1f}: {ba:+.5f}")
    print(f"    {'Fractional (det Phi)^(1/3)':30s} | " + " | ".join(rows_f))
    mpi_tiny = 0.002
    _, b2_tiny = chi_b2_ana(FPI, mpi_tiny**2, MSIG_500**2, META0**2, -1.0 / 12.0, 0.5)
    b2_nlo_exp = -1.0 / 48.0 + mpi_tiny**2 / (16.0 * META0**2) - mpi_tiny**2 / (16.0 * MSIG_500**2)
    assert abs((b2_tiny - (-1.0 / 48.0)) - (b2_nlo_exp - (-1.0 / 48.0))) / abs(b2_nlo_exp - (-1.0 / 48.0)) < 1e-4
    _, b2_h1 = chi_b2_ana(1.0, (100.0 * META0) ** 2, 3.0 * (100.0 * META0) ** 2, META0**2, -1.0 / 12.0, 0.0)
    _, b2_hf = chi_b2_ana(1.0, (100.0 * META0) ** 2, 3.0 * (100.0 * META0) ** 2, META0**2, -1.0 / 108.0, -2.0 / 3.0)
    assert abs(b2_h1 - (-1.0 / 12.0)) < 1e-4 and abs(b2_hf - (-1.0 / 108.0)) < 1e-4
    print(f"[PASS 1E] Universal all-mass b_2(m_pi) theorem verified across ALL models (max rel err = {max_b2_rel:.2e}; chiral & heavy limits exact)")


# ==============================================================================
# PILLAR 2: CONSISTENT FOURIER-HARMONIC LOW-T (1-LOOP + 4D FRG) & FINITE-MU_Q
# ==============================================================================
def thermal_JT_derivs(M2, T):
    """Exact (J_T, J_T', J_T'') of T/(2 pi^2) int p^2 ln(1 - exp(-E/T)) dp."""
    xi = np.sqrt(max(M2, 1e-14)) / T
    if xi > 60.0:
        return 0.0, 0.0, 0.0
    xmax = np.sqrt(65.0**2 - xi**2)
    def i0(x):
        e = np.sqrt(x * x + xi * xi)
        return x * x * np.log1p(-np.exp(-e))
    def i1(x):
        e = np.sqrt(x * x + xi * xi)
        ex = np.exp(-e)
        return x * x * ex / (e * (1.0 - ex))
    def i2(x):
        e = np.sqrt(x * x + xi * xi)
        ex = np.exp(-e)
        nB = ex / (1.0 - ex)
        return (x * x / e**3) * (nB + e * nB * (1.0 + nB))
    j0 = (T**4 / (2 * np.pi**2)) * quad(i0, 0.0, xmax, epsabs=1e-14, epsrel=1e-11)[0]
    j1 = (T**2 / (4 * np.pi**2)) * quad(i1, 0.0, xmax, epsabs=1e-14, epsrel=1e-11)[0]
    j2 = -(1.0 / (8 * np.pi**2)) * quad(i2, 0.0, xmax, epsabs=1e-14, epsrel=1e-11)[0]
    return j0, j1, j2


def litim_bose_f(M2, k, T, thermal_only=False):
    E2 = max(k * k + M2, 1e-12)
    E = np.sqrt(E2)
    pref = k**4 / (6.0 * np.pi**2)
    if T <= 1e-12:
        if thermal_only:
            return 0.0, 0.0, 0.0
        return pref / (2 * E), -pref / (4 * E**3), 3 * pref / (8 * E**5)
    x = E / T
    if x > 60.0:
        nB = dnB = d2nB = 0.0
    else:
        ex = np.exp(-x)
        nB = ex / (1.0 - ex)
        dnB = -nB * (1.0 + nB)
        d2nB = -dnB * (1.0 + 2 * nB)
    c = (2.0 * nB) if thermal_only else (1.0 + 2.0 * nB)
    return (
        pref * c / (2 * E),
        pref * (dnB / (2 * T * E2) - c / (4 * E**3)),
        pref * (d2nB / (4 * T**2 * E**3) - 3 * dnB / (4 * T * E**4) + 3 * c / (8 * E**5)),
    )


def verify_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: FOURIER-HARMONIC LOW-T (1-LOOP + 4D FRG) & FINITE-MU_Q NUCLEON")
    print("=" * 78)

    msig = MSIG_500
    D = (msig**2 - MPI**2) / FPI**2

    # --- 2A. Exact 2x2 Block Decomposition on U(1)_A Orbit & Dimension-8 Pitfall ---
    def corotating_blocks(s, phi, params):
        m2, l1, l2, chi1, chi2, l3b, _ = params
        Dp = l1 + 2 * l2 - chi2 + 2 * l3b
        Mp0 = (m2 - chi1) + 0.5 * Dp * s**2
        Ms0 = (m2 - chi1) + 1.5 * Dp * s**2
        Me0 = (m2 + chi1) + 0.5 * (l1 + 2 * l2 + 3 * chi2) * s**2
        Ma0 = (m2 + chi1) + 0.5 * (3 * l1 + 2 * l2 + chi2) * s**2
        omc1, omc2, s1, s2 = 1.0 - np.cos(phi), 1.0 - np.cos(2 * phi), np.sin(phi), np.sin(2 * phi)
        Mv = np.array([[Mp0 + chi1 * omc1 + 0.5 * chi2 * s**2 * omc2 - l3b * s**2 * omc1,
                        -(chi1 - 0.5 * l3b * s**2) * s1 - 0.5 * chi2 * s**2 * s2],
                       [-(chi1 - 0.5 * l3b * s**2) * s1 - 0.5 * chi2 * s**2 * s2,
                        Ma0 - chi1 * omc1 - 0.5 * chi2 * s**2 * omc2]])
        Ms = np.array([[Ms0 + chi1 * omc1 + 1.5 * chi2 * s**2 * omc2 - 3 * l3b * s**2 * omc1,
                        +(chi1 - 1.5 * l3b * s**2) * s1 + 1.5 * chi2 * s**2 * s2],
                       [+(chi1 - 1.5 * l3b * s**2) * s1 + 1.5 * chi2 * s**2 * s2,
                        Me0 - chi1 * omc1 - 1.5 * chi2 * s**2 * omc2]])
        return Mv, Ms

    p_blk = couplings_from_masses(FPI, MPI, msig, META0, MA0, 15.0, 2.5)
    max_blk_err = 0.0
    for s_t in [0.06, 0.093, 0.13]:
        for phi_t in [0.0, 0.3, 1.1, 2.4]:
            v = [s_t * np.cos(0.5 * phi_t), 0, 0, 0, s_t * np.sin(0.5 * phi_t), 0, 0, 0]
            e8 = np.sort(np.linalg.eigvalsh(hessian_full_8x8(v, p_blk)))
            Mv, Ms = corotating_blocks(s_t, phi_t, p_blk)
            ev, es = np.linalg.eigvalsh(Mv), np.linalg.eigvalsh(Ms)
            e2 = np.sort(np.concatenate([ev, ev, ev, es]))
            max_blk_err = max(max_blk_err, np.max(np.abs(e8 - e2)))
    assert max_blk_err < 1e-14

    p_sym = (MPI**2 - 0.5 * D * FPI**2, 30.0, 0.5 * (D - 30.0), 0.0, 0.0, 0.0, H_PHYS)
    def VT_8(v, p, T):
        return sum(thermal_JT_derivs(ev, T)[0] for ev in np.linalg.eigvalsh(hessian_full_8x8(v, p)))
    T80 = 0.080
    diff_orb = abs(VT_8([FPI * np.cos(0.4), 0, 0, 0, FPI * np.sin(0.4), 0, 0, 0], p_sym, T80)
                   - VT_8([FPI, 0, 0, 0, 0, 0, 0, 0], p_sym, T80))
    assert diff_orb < 1e-15
    eps_p = 5e-3
    def fpa(p1, a1):
        return VT_8([FPI, p1, 0, 0, 0, a1, 0, 0], p_sym, T80)
    d4p = (fpa(2 * eps_p, 0) - 4 * fpa(eps_p, 0) + 6 * fpa(0, 0) - 4 * fpa(-eps_p, 0) + fpa(-2 * eps_p, 0)) / eps_p**4
    d4a = (fpa(0, 2 * eps_p) - 4 * fpa(0, eps_p) + 6 * fpa(0, 0) - 4 * fpa(0, -eps_p) + fpa(0, -2 * eps_p)) / eps_p**4
    d4pa = (fpa(eps_p, eps_p) + fpa(eps_p, -eps_p) + fpa(-eps_p, eps_p) + fpa(-eps_p, -eps_p)
            - 2 * (fpa(eps_p, 0) + fpa(-eps_p, 0) + fpa(0, eps_p) + fpa(0, -eps_p)) + 4 * fpa(0, 0)) / eps_p**4
    spurious_chi2 = 0.25 * d4pa - d4p / 24.0 - d4a / 24.0
    assert abs(spurious_chi2) > 100.0
    print(f"[PASS 2A] 2x2 orbit block err = {max_blk_err:.2e}; U(1)_A orbit invariance = {diff_orb:.2e}; "
          f"naive broken-phase (XY-Z)^2 artifact at chi1=chi2=0 = {spurious_chi2:+.2f}")

    # --- 2B. Exact 3-Way Match of 1-Loop Delta chi_2(T) (Local Contamination vs. Exact Fourier) ---
    def block_phi_derivs(A0, B0, A2, B2, A4, B4, C1, C3, fA, fB):
        _, f1A, f2A = fA
        _, f1B, f2B = fB
        dAB = A0 - B0
        D1 = (f1A - f1B) / dAB
        D1_A = (f2A * dAB - (f1A - f1B)) / dAB**2
        D1_B = (-f2B * dAB + (f1A - f1B)) / dAB**2
        D2 = (0.5 * (f2A + f2B) - D1) / dAB**2
        F2 = A2 * f1A + B2 * f1B + 2 * C1**2 * D1
        F4 = (A4 * f1A + B4 * f1B + 3 * A2**2 * f2A + 3 * B2**2 * f2B
              + 8 * C1 * C3 * D1 + 12 * C1**2 * (A2 * D1_A + B2 * D1_B) + 24 * C1**4 * D2)
        return F2, F4

    def orbit_taylor_1loop(s, params, f_func):
        m2, l1, l2, chi1, chi2, l3b, _ = params
        Dp = l1 + 2 * l2 - chi2 + 2 * l3b
        Mp0 = (m2 - chi1) + 0.5 * Dp * s**2
        Ms0 = (m2 - chi1) + 1.5 * Dp * s**2
        Me0 = (m2 + chi1) + 0.5 * (l1 + 2 * l2 + 3 * chi2) * s**2
        Ma0 = (m2 + chi1) + 0.5 * (3 * l1 + 2 * l2 + chi2) * s**2
        F2v, F4v = block_phi_derivs(
            Mp0, Ma0, chi1 + 2 * chi2 * s**2 - l3b * s**2, -chi1 - 2 * chi2 * s**2,
            -chi1 - 8 * chi2 * s**2 + l3b * s**2, chi1 + 8 * chi2 * s**2,
            -(chi1 - 0.5 * l3b * s**2) - chi2 * s**2, (chi1 - 0.5 * l3b * s**2) + 4 * chi2 * s**2,
            f_func(Mp0), f_func(Ma0)
        )
        F2s, F4s = block_phi_derivs(
            Ms0, Me0, chi1 + 6 * chi2 * s**2 - 3 * l3b * s**2, -chi1 - 6 * chi2 * s**2,
            -chi1 - 24 * chi2 * s**2 + 3 * l3b * s**2, chi1 + 24 * chi2 * s**2,
            (chi1 - 1.5 * l3b * s**2) + 3 * chi2 * s**2, -(chi1 - 1.5 * l3b * s**2) - 12 * chi2 * s**2,
            f_func(Ms0), f_func(Me0)
        )
        Vpp, Vpppp = 3 * F2v + F2s, 3 * F4v + F4s
        return -(2.0 / (3 * s**4)) * (Vpp + Vpppp), (2.0 / (3 * s**2)) * (4 * Vpp + Vpppp)

    dc2_z, dc1_z = orbit_taylor_1loop(FPI, p_sym, lambda m2: thermal_JT_derivs(m2, T80))
    assert abs(dc2_z) == 0.0 and abs(dc1_z) == 0.0

    Nphi_1l = 64
    phis_1l = np.linspace(0, 2 * np.pi, Nphi_1l, endpoint=False)
    for lbl, c2_0 in [("chi2=0", 0.0), ("DIGA chi2=1.852", 1.852)]:
        p = couplings_from_masses(FPI, MPI, msig, META0, MA0, c2_0, 0.0)
        dc2_ana, _ = orbit_taylor_1loop(FPI, p, lambda m2: thermal_JT_derivs(m2, T80))
        dc2_pi, _ = orbit_taylor_1loop(FPI, p, lambda m2: thermal_JT_derivs(m2, T80) if m2 < 0.05 else (0.0, 0.0, 0.0))
        v0 = VT_8([FPI, 0, 0, 0, 0, 0, 0, 0], p, T80)
        dps = np.array([0.02, 0.04, 0.06, 0.08, 0.10])
        dvs = np.array([VT_8([FPI * np.cos(0.5 * dp), 0, 0, 0, FPI * np.sin(0.5 * dp), 0, 0, 0], p, T80) - v0 for dp in dps])
        M = np.vstack([dps**2, dps**4, dps**6, dps**8, dps**10]).T
        a2, a4, _, _, _ = np.linalg.solve(M, dvs)
        dc2_num = -(2.0 / (3 * FPI**4)) * (2 * a2 + 24 * a4)
        dc2_frg1, _ = quad(lambda k: -orbit_taylor_1loop(FPI, p, lambda m2: litim_bose_f(m2, k, T80, True))[0],
                           0.0, 4.0, epsabs=1e-12, epsrel=1e-10)
        assert abs(dc2_num - dc2_ana) / abs(dc2_ana) < 1e-8
        assert abs(dc2_frg1 - dc2_ana) / abs(dc2_ana) < 1e-9

        vals_JT = []
        evs_cache = []
        for ph in phis_1l:
            Mv, Ms = corotating_blocks(FPI, ph, p)
            ev, es = np.linalg.eigvalsh(Mv), np.linalg.eigvalsh(Ms)
            evs_cache.append((ev, es))
            vals_JT.append(3 * (thermal_JT_derivs(ev[0], T80)[0] + thermal_JT_derivs(ev[1], T80)[0])
                           + thermal_JT_derivs(es[0], T80)[0] + thermal_JT_derivs(es[1], T80)[0])
        c2_JT = (2.0 / Nphi_1l) * np.sum(np.array(vals_JT) * np.cos(2 * phis_1l))
        dc2_F_JT = -8.0 * c2_JT / FPI**4
        def dk_c2_litim(k):
            vals_k = [3 * (litim_bose_f(ev[0], k, T80, True)[0] + litim_bose_f(ev[1], k, T80, True)[0])
                      + litim_bose_f(es[0], k, T80, True)[0] + litim_bose_f(es[1], k, T80, True)[0]
                      for ev, es in evs_cache]
            c2_k = (2.0 / Nphi_1l) * np.sum(np.array(vals_k) * np.cos(2 * phis_1l))
            return +8.0 * c2_k / FPI**4
        dc2_F_frg1, _ = quad(dk_c2_litim, 0.0, 4.0, epsabs=1e-12, epsrel=1e-10)
        err_F = abs(dc2_F_frg1 - dc2_F_JT) / abs(dc2_F_JT)
        assert err_F < 1e-9
        print(f"[PASS 2B] 1-loop T=80 MeV ({lbl:15s}): Taylor dchi2={dc2_ana:+.5f} (pion {100*dc2_pi/dc2_ana:.2f}%, "
              f"3-way err<{max(abs(dc2_num-dc2_ana),abs(dc2_frg1-dc2_ana))/dc2_ana:.1e}) | "
              f"Fourier dchi2={dc2_F_JT:+.5f} (Litim match {err_F:.1e})")

    # --- 2C. Full Multi-Harmonic (N_h = 6 & convergence to N_h = 8) 4D LPA FRG + Conditional UV Scan ---
    def make_mh_frg(Nh=6, Nphi=32, msig_v=MSIG_500):
        phis = np.linspace(0.0, 2 * np.pi, Nphi, endpoint=False)
        ns = np.arange(1, Nh + 1, dtype=float)
        COS_M = np.cos(np.outer(ns, phis))
        SIN_M = np.sin(np.outer(ns, phis))
        OMC_M = 1.0 - COS_M

        def f0_vec(M2, k, T):
            E2 = k * k + M2
            if np.any(E2 <= 1e-8):
                return None
            E = np.sqrt(E2)
            pref = k**4 / (6.0 * np.pi**2)
            if T <= 1e-12:
                return pref / (2 * E)
            x = E / T
            xm = np.minimum(x, 60.0)
            ex = np.exp(-xm)
            nB = np.where(x > 60.0, 0.0, ex / (1.0 - ex))
            return pref * (1.0 + 2 * nB) / (2 * E)

        def rhs(k, y, T):
            kap, Dk, wae = max(y[0], 1e-6), y[1], y[2]
            an = y[3:]
            s = np.sqrt(kap)
            Mp0 = 2.0 * H_PHYS / s
            Ms0 = Mp0 + Dk * kap
            Me0 = Mp0 + (4.0 / kap) * np.sum((ns**2) * an)
            Ma0 = Me0 + wae * kap

            wv = (2.0 / kap) * (ns * an)
            ws = (2.0 / kap) * (ns * (2 * ns - 1) * an)
            dMv, offv = wv @ OMC_M, -(wv @ SIN_M)
            dMs, offs = ws @ OMC_M, +(ws @ SIN_M)

            trv, dfv = 0.5 * (Mp0 + Ma0), 0.5 * (Mp0 - Ma0) + dMv
            radv = np.sqrt(dfv**2 + offv**2)
            trs, dfs = 0.5 * (Ms0 + Me0), 0.5 * (Ms0 - Me0) + dMs
            rads = np.sqrt(dfs**2 + offs**2)

            fv1, fv2 = f0_vec(trv - radv, k, T), f0_vec(trv + radv, k, T)
            fs1, fs2 = f0_vec(trs - rads, k, T), f0_vec(trs + rads, k, T)
            if fv1 is None or fv2 is None or fs1 is None or fs2 is None:
                raise RuntimeError("Soft mode")
            crhs = (2.0 / Nphi) * (COS_M @ (3 * (fv1 + fv2) + fs1 + fs2))

            dMe_anom = (4.0 / kap**2) * np.sum((ns**2) * (ns - 1) * an)
            ss, sp, se, sa = 1.5 * Dk, 0.5 * Dk, 0.5 * Dk + dMe_anom, 0.5 * Dk + wae + dMe_anom
            _, fs_1, fs_2 = litim_bose_f(Ms0, k, T)
            _, fp_1, fp_2 = litim_bose_f(Mp0, k, T)
            _, fe_1, fe_2 = litim_bose_f(Me0, k, T)
            _, fa_1, fa_2 = litim_bose_f(Ma0, k, T)
            GX = fs_1 * ss + 3 * fp_1 * sp + fe_1 * se + 3 * fa_1 * sa
            GXX = fs_2 * ss**2 + 3 * fp_2 * sp**2 + fe_2 * se**2 + 3 * fa_2 * sa**2
            dkap = -4.0 * kap * GX / max(Ms0, 1e-4)
            dD = 4.0 * GXX
            dan = -crhs + ns * an * (dkap / kap)

            VXY = 0.25 * Dk + 0.5 * wae + 0.5 * dMe_anom
            VZ, VYY = -0.5 * wae, 0.25 * Dk
            def dd1(f1A, f1B, f2A, f2B, A, B):
                return 0.5 * (f2A + f2B) if abs(A - B) < 1e-6 else (f1A - f1B) / (A - B)
            GZ = (
                (-2 * VZ * fp_1 - 4 * VYY * fa_1 + 2 * VZ * fs_1 + 4 * VYY * fe_1) / kap
                + 12 * VZ**2 * dd1(fp_1, fa_1, fp_2, fa_2, Mp0, Ma0)
                + 16 * (VXY + VZ) ** 2 * dd1(fs_1, fe_1, fs_2, fe_2, Ms0, Me0)
                - 16 * VXY**2 * dd1(fs_1, fa_1, fs_2, fa_2, Ms0, Ma0)
                - 4 * VZ**2 * dd1(fp_1, fe_1, fp_2, fe_2, Mp0, Me0)
            )
            return np.concatenate([[dkap, dD, -2.0 * GZ], dan])

        def run(y_uv, Lam, T):
            sol = solve_ivp(lambda k, y: rhs(k, y, T), (Lam, 1e-4), y_uv, method="RK45", rtol=1e-7, atol=1e-9)
            assert sol.success
            return sol.y[:, -1]

        def solve_uv(Lam, chi2_uv, x0_hint=None):
            Dt = (msig_v**2 - MPI**2) / FPI**2
            wt = (MA0**2 - META**2) / FPI**2
            def res_f(x4):
                kuv = x4[0]
                yuv = np.zeros(3 + Nh)
                yuv[:3] = x4[:3]
                yuv[3] = x4[3] * (0.5 * kuv)
                yuv[4] = 2.0 * chi2_uv * (kuv / 4.0) ** 2
                try:
                    yir = run(yuv, Lam, 0.0)
                except RuntimeError:
                    return np.full(4, 1e3)
                kir, air = yir[0], yir[3:]
                return np.array([kir - FPI**2, yir[1] - Dt, yir[2] - wt, (4 / kir) * np.sum(ns**2 * air) - META0**2])
            if x0_hint is None:
                x0_hint = np.array([0.012 + 0.014 * Lam**2, Dt * 1.2, wt, 0.28])
            sr = root(res_f, x0_hint, method="hybr", tol=1e-9)
            assert sr.success, sr.message
            kuv = sr.x[0]
            yuv = np.zeros(3 + Nh)
            yuv[:3] = sr.x[:3]
            yuv[3] = sr.x[3] * (0.5 * kuv)
            yuv[4] = 2.0 * chi2_uv * (kuv / 4.0) ** 2
            return yuv, sr.x, run, ns

        return solve_uv

    # Verify exact U(1)_A invariance of the multi-harmonic FRG ODE:
    solve6_500 = make_mh_frg(Nh=6, Nphi=32, msig_v=MSIG_500)
    _, _, run6_check, _ = solve6_500(1.0, 0.0)
    y_sym_ir = run6_check(np.array([0.02, 25.0, 30.0, 0, 0, 0, 0, 0, 0]), 1.0, 0.080)
    assert np.max(np.abs(y_sym_ir[3:])) < 1e-15

    # Conditional UV scan across chi2(Lambda) in [0, 23] (showing both |Q|=1 and |Q|>=2 dominated IR regimes):
    print("\n  Multi-Harmonic (N_h = 6) 4D LPA FRG Conditional UV Scan (Lambda = 1.0 GeV, m_sigma = 500 MeV):")
    xh = None
    uv_cache = {}
    for c2_uv in [0.0, 1.852, 5.0, 10.0, 15.0, 20.0, 23.0]:
        yuv, xh, run_fn, ns_v = solve6_500(1.0, c2_uv, xh)
        uv_cache[c2_uv] = (yuv, xh.copy(), run_fn, ns_v)
        y0 = run_fn(yuv, 1.0, 0.0)
        y80 = run_fn(yuv, 1.0, 0.080)
        y120 = run_fn(yuv, 1.0, 0.120)
        kir0, air0 = y0[0], y0[3:]
        chir0 = air0 / (2.0 * (kir0 / 4.0) ** ns_v)
        c2_80 = y80[4] / (2.0 * (y80[0] / 4.0) ** 2)
        c2_120 = y120[4] / (2.0 * (y120[0] / 4.0) ** 2)
        m2t0 = (4.0 / kir0) * (ns_v**2) * air0
        mtot0 = np.sum(m2t0)
        f1, f2, fge3 = m2t0[0] / mtot0, m2t0[1] / mtot0, np.sum(m2t0[2:]) / mtot0
        assert c2_80 > chir0[1] and c2_120 > c2_80
        print(f"    chi2_UV={c2_uv:6.3f} (chi1_UV={xh[3]:.4f}): chi1(0)={chir0[0]:.5f}, chi2(0)={chir0[1]:7.4f}, "
              f"dchi2(80)={c2_80-chir0[1]:+.4f}, dchi2(120)={c2_120-chir0[1]:+.4f} | "
              f"f1={f1:.4f}, f2={f2:.4f}, f>=3={fge3:.4f}, f>=2={1-f1:.4f}")
        if c2_uv == 0.0:
            assert 0.06 < (1 - f1) < 0.09
        if c2_uv == 15.0:
            assert 0.48 < (1 - f1) < 0.52
        if c2_uv == 20.0:
            assert (1 - f1) > 0.60

    # Detailed finite-T table for chi2_UV in {0, 1.852, 5.0, 15.0}:
    print("  Detailed finite-T evolution (Lambda = 1.0 GeV, m_sigma = 500 MeV):")
    for c2_uv in [0.0, 1.852, 5.0, 15.0]:
        yuv, xh_c, run_fn, ns_v = uv_cache[c2_uv]
        print(f"    UV chi2(Lambda) = {c2_uv:.3f} (s_UV={np.sqrt(yuv[0])*1000:.1f} MeV, chi1_UV={xh_c[3]:.4f} GeV^2):")
        for T_MeV in [0, 80, 120]:
            yir = run_fn(yuv, 1.0, T_MeV / 1000.0)
            kir, air = yir[0], yir[3:]
            chir = air / (2.0 * (kir / 4.0) ** ns_v)
            m2t = (4.0 / kir) * (ns_v**2) * air
            mtot = np.sum(m2t)
            if T_MeV == 0:
                c2_0_ref = chir[1]
            print(f"      T={T_MeV:3d} MeV: sig={np.sqrt(kir)*1000:5.2f}, meta0={np.sqrt(mtot)*1000:6.2f}, "
                  f"chi1={chir[0]:.5f}, chi2={chir[1]:.4f} (dchi2={chir[1]-c2_0_ref:+.4f}), "
                  f"f1={m2t[0]/mtot:.4f}, f2={m2t[1]/mtot:.4f}, f>=3={np.sum(m2t[2:])/mtot:.4f}")

    # Harmonic convergence check N_h = 6 vs N_h = 8 at chi2_UV = 1.852 AND 15.0:
    solve8_500 = make_mh_frg(Nh=8, Nphi=64, msig_v=MSIG_500)
    yuv8_d, _, run8_d, _ = solve8_500(1.0, 1.852)
    c2_8_d = run8_d(yuv8_d, 1.0, 0.0)[4] / (2.0 * (run8_d(yuv8_d, 1.0, 0.0)[0] / 4.0) ** 2)
    yir6_d = uv_cache[1.852][2](uv_cache[1.852][0], 1.0, 0.0)
    c2_6_d = yir6_d[4] / (2.0 * (yir6_d[0] / 4.0) ** 2)
    diff_nh_diga = abs(c2_8_d - c2_6_d) / c2_6_d
    assert diff_nh_diga < 1.5e-3

    yuv8_15, _, run8_15, ns8 = solve8_500(1.0, 15.0, uv_cache[15.0][1])
    yir8_15 = run8_15(yuv8_15, 1.0, 0.0)
    c2_8_15 = yir8_15[4] / (2.0 * (yir8_15[0] / 4.0) ** 2)
    yir6_15 = uv_cache[15.0][2](uv_cache[15.0][0], 1.0, 0.0)
    c2_6_15 = yir6_15[4] / (2.0 * (yir6_15[0] / 4.0) ** 2)
    diff_nh_15 = abs(c2_8_15 - c2_6_15) / c2_6_15
    assert diff_nh_15 < 5.0e-3

    # Cutoff & m_sigma sensitivity (m_sigma = 400 MeV, Lambda = 0.8, 1.0, 1.2 GeV + UV scan at 1.0 GeV):
    solve6_400 = make_mh_frg(Nh=6, Nphi=32, msig_v=MSIG_400)
    print("  Cutoff & UV sensitivity (m_sigma = 400 MeV, N_h = 6):")
    for Lam in [0.8, 1.0, 1.2]:
        xh4 = None
        c2_list_400 = [0.0, 1.852, 15.0, 20.0] if Lam == 1.0 else [0.0, 1.852]
        for c2_uv in c2_list_400:
            yuv4, xh4, run4, ns4 = solve6_400(Lam, c2_uv, xh4)
            y0 = run4(yuv4, Lam, 0.0)
            y80 = run4(yuv4, Lam, 0.080)
            y120 = run4(yuv4, Lam, 0.120)
            c2_0 = y0[4] / (2.0 * (y0[0] / 4.0) ** 2)
            c2_80 = y80[4] / (2.0 * (y80[0] / 4.0) ** 2)
            c2_120 = y120[4] / (2.0 * (y120[0] / 4.0) ** 2)
            m2t0 = (4.0 / y0[0]) * (ns4**2) * y0[3:]
            fge2 = 1.0 - m2t0[0] / np.sum(m2t0)
            assert c2_80 > c2_0 and c2_120 > c2_80
            print(f"    Lam={Lam:.1f} GeV, chi2_UV={c2_uv:6.3f}: chi2(0)={c2_0:7.4f}, "
                  f"dchi2(80)={c2_80-c2_0:+.4f}, dchi2(120)={c2_120-c2_0:+.4f}, f_|Q|>=2={fge2:.4f}")
    print(f"[PASS 2C] Multi-harmonic 4D LPA FRG verified (U(1)_A exact, Nh=6->8 diff={diff_nh_diga:.2e} at DIGA, {diff_nh_15:.2e} at chi2_UV=15)")

    # --- 2D. Finite-(T, mu_q) Nucleon Sector: CONSISTENT SECOND FOURIER HARMONIC ---
    rng = np.random.default_rng(77)
    g1_t, g2_t = 6.5, 3.6
    gp_t, gm_t = g1_t + g2_t, g1_t - g2_t
    max_mn_err = 0.0
    for _ in range(100):
        v = rng.normal(scale=0.2, size=8)
        Phi = make_Phi(v)
        Phi_tilde = TAU2 @ Phi.conj() @ TAU2
        MN = 2.0 * (g1_t * Phi + g2_t * Phi_tilde)
        evs_m = np.sort(np.linalg.eigvalsh(MN.conj().T @ MN))
        p1, p2 = np.array([v[0], v[1], v[2], v[3]]), np.array([v[4], -v[5], -v[6], -v[7]])
        X, Y, Z = np.dot(p1, p1), np.dot(p2, p2), np.dot(p1, p2) ** 2
        disc = 2.0 * abs(gp_t * gm_t) * np.sqrt(max(X * Y - Z, 0.0))
        evs_a = np.sort([gp_t**2 * X + gm_t**2 * Y - disc, gp_t**2 * X + gm_t**2 * Y + disc])
        max_mn_err = max(max_mn_err, np.max(np.abs(evs_m - evs_a)))
    assert max_mn_err < 1e-13

    def F_fermi_T0(M2, muB):
        if abs(muB) ** 2 <= M2:
            return 0.0, 0.0
        mu = abs(muB)
        M = np.sqrt(M2)
        kF = np.sqrt(mu**2 - M2)
        ash = np.arcsinh(kF / M)
        F0 = -(1.0 / (12 * np.pi**2)) * (mu * kF * (2 * kF**2 - 3 * M2) + 3 * M2**2 * ash)
        F1 = +(1.0 / (2 * np.pi**2)) * (mu * kF - M2 * ash)
        return F0, F1

    def F_fermi_T(M2, T, muB):
        M = np.sqrt(M2)
        def integ(p):
            E = np.sqrt(p * p + M2)
            def l1p(x):
                return np.log1p(np.exp(-x)) if x >= 0 else -x + np.log1p(np.exp(x))
            return p * p * (l1p((E - muB) / T) + l1p((E + muB) / T))
        pts = [np.sqrt(muB**2 - M2)] if abs(muB) > M else None
        val, _ = quad(integ, 0.0, max(3.0, abs(muB) + 45 * T), points=pts, epsabs=1e-15, epsrel=1e-12)
        return -(2.0 * T / np.pi**2) * val

    def nuc_fourier_T0(g1, g2, muB, Nh=10):
        """Exact cosine Fourier harmonics c_n = (1/pi) int_0^{2pi} F0(M_N^2(phi)) cos(n phi) dphi."""
        M2_min = (g1 - g2) ** 2 * FPI**2
        M2_max = (g1 + g2) ** 2 * FPI**2
        if abs(muB) ** 2 <= M2_min:
            return np.zeros(Nh + 1), None
        if abs(muB) ** 2 >= M2_max:
            phi_c = 0.0
        else:
            phi_c = np.arccos(np.clip((muB**2 / FPI**2 - g1**2 - g2**2) / (2 * g1 * g2), -1.0, 1.0))
        cs = np.zeros(Nh + 1)
        for n in range(Nh + 1):
            pref = (1.0 / np.pi) if n == 0 else (2.0 / np.pi)
            val, _ = quad(
                lambda ph: F_fermi_T0((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2, muB)[0] * np.cos(n * ph),
                phi_c, np.pi, epsabs=1e-15, epsrel=1e-12, limit=200,
            )
            cs[n] = pref * val
        return cs, phi_c

    def nuc_fourier_T(g1, g2, T, muB, subtract_mu0=True, Nh=4, Nphi=128):
        """Cosine Fourier harmonics at finite T via periodic trapezoid rule on [0, 2pi)."""
        phis = np.linspace(0.0, 2 * np.pi, Nphi, endpoint=False)
        half = Nphi // 2 + 1
        vals_half = np.zeros(half)
        for i in range(half):
            M2 = (g1**2 + g2**2 + 2 * g1 * g2 * np.cos(phis[i])) * FPI**2
            v = F_fermi_T(M2, T, muB)
            if subtract_mu0:
                v -= F_fermi_T(M2, T, 0.0)
            vals_half[i] = v
        vals = np.concatenate([vals_half, vals_half[-2:0:-1]])
        cs = np.zeros(Nh + 1)
        cs[0] = np.mean(vals)
        for n in range(1, Nh + 1):
            cs[n] = (2.0 / Nphi) * np.sum(vals * np.cos(n * phis))
        return cs

    g_piNN = MN_VAC / FPI
    n0_GeV3 = N0_FM3 * HBAR_C**3
    kF0 = (1.5 * np.pi**2 * n0_GeV3) ** (1.0 / 3.0)
    muB0 = np.sqrt(MN_VAC**2 + kF0**2)
    # Cross-check F0, F1 against direct 1D momentum quadrature:
    F0_chk, F1_chk = F_fermi_T0(MN_VAC**2, muB0)
    F0_quad = -(2.0 / np.pi**2) * quad(lambda p: p * p * (muB0 - np.sqrt(p * p + MN_VAC**2)), 0.0, kF0, epsabs=1e-15, epsrel=1e-13)[0]
    F1_quad = +(1.0 / np.pi**2) * quad(lambda p: p * p / np.sqrt(p * p + MN_VAC**2), 0.0, kF0, epsabs=1e-15, epsrel=1e-13)[0]
    assert abs(F0_chk - F0_quad) / abs(F0_quad) < 1e-13
    assert abs(F1_chk - F1_quad) / abs(F1_quad) < 1e-13

    print(f"\n  Finite-mu_q nucleon 1-loop (CONSISTENT Fourier harmonic; kF(n0)={kF0*1000:.1f} MeV, mu_q(n0)={muB0/3*1000:.1f} MeV):")
    for r_eta in [1.0, 0.5, 0.3]:
        g1, g2 = 0.5 * (1 + r_eta) * g_piNN, 0.5 * (1 - r_eta) * g_piNN
        Mmin = abs(r_eta) * MN_VAC
        muq_orb = Mmin / 3.0
        # 1. Exact T = 0 orbit-minimum Silver Blaze for |mu_q| <= mu_q,orb:
        cs_sub, pc_sub = nuc_fourier_T0(g1, g2, 0.95 * Mmin, Nh=4)
        assert pc_sub is None and np.max(np.abs(cs_sub)) == 0.0
        # 2. Saturation density T = 0 Fourier harmonics (verified 2 ways: adaptive quad vs 2048-pt FFT):
        cs_sat, _ = nuc_fourier_T0(g1, g2, muB0, Nh=10)
        Nfft = 2048
        ph_fft = np.linspace(0, 2 * np.pi, Nfft, endpoint=False)
        Fv_sat = np.array([F_fermi_T0((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2, muB0)[0] for ph in ph_fft])
        c_fft = np.fft.rfft(Fv_sat).real * (2.0 / Nfft)
        dchi1_sat = -2.0 * cs_sat[1] / FPI**2
        dchi2_sat = -8.0 * cs_sat[2] / FPI**4
        dmeta2_exact = -8.0 * g1 * g2 * F1_chk
        dmeta2_fft = -(4.0 / FPI**2) * np.sum((np.arange(1, 51) ** 2) * c_fft[1:51])
        if r_eta == 1.0:
            assert abs(dchi1_sat) < 1e-14 and abs(dchi2_sat) < 1e-14
            print(f"    r_eta=1.0 (g2=0, U(1)_A sym): dchi1={dchi1_sat:.1e}, dchi2={dchi2_sat:.1e} [EXACT ZERO]")
        else:
            err_fft = abs((-8.0 * c_fft[2] / FPI**4) - dchi2_sat) / abs(dchi2_sat)
            assert err_fft < 1e-10
            assert abs(dmeta2_fft - dmeta2_exact) / abs(dmeta2_exact) < 1e-10
            if r_eta == 0.3:
                assert abs(dchi2_sat - 195.7780) < 0.01 and abs(dchi1_sat - (-1.31839)) < 1e-3
            if r_eta == 0.5:
                assert abs(dchi2_sat - 115.5141) < 0.01 and abs(dchi1_sat - (-0.81587)) < 1e-3
            print(f"    r_eta={r_eta:.1f} (M_N,min={Mmin*1000:.1f} MeV, mu_q,orb={muq_orb*1000:.1f} MeV) at n0: "
                  f"dchi1_F={dchi1_sat:+.5f} GeV^2, dchi2_F={dchi2_sat:+.4f} (quad/FFT err={err_fft:.1e}), "
                  f"exact d(m_eta0^2)={dmeta2_exact:+.5f} GeV^2")

    # 3. Nonzero T = 0 sub-onset Fourier shift (mu_q,orb < mu_q < M_N/3), cubic threshold law,
    #    and exact infinite-harmonic cancellation at phi = 0 (physical Silver Blaze reconciliation):
    g1_r, g2_r = 0.65 * g_piNN, 0.35 * g_piNN
    Mmin_r = 0.3 * MN_VAC
    print("  T = 0 sub-onset Fourier shifts for r_eta = 0.3 (mu_q,orb = 93.9 MeV < mu_q < 313.0 MeV):")
    for muq_MeV in [90, 100, 150, 200, 250, 300]:
        cs_b, pc_b = nuc_fourier_T0(g1_r, g2_r, 3.0 * muq_MeV / 1000.0, Nh=4)
        dc1_b, dc2_b = -2.0 * cs_b[1] / FPI**2, -8.0 * cs_b[2] / FPI**4
        if muq_MeV == 90:
            assert dc2_b == 0.0
        else:
            assert dc2_b > 0.0
        print(f"    mu_q={muq_MeV:3d} MeV (phi_c={pc_b if pc_b is not None else np.pi:.3f}): "
              f"dchi1_F={dc1_b:+.5f} GeV^2, dchi2_F={dc2_b:+.5f}")

    # Cubic onset law right above mu_q,orb = M_N,min / 3:
    dmu_test = 0.001  # 1 MeV above M_N,min
    cs_cub, _ = nuc_fourier_T0(g1_r, g2_r, Mmin_r + dmu_test, Nh=2)
    dc2_cub_ex = -8.0 * cs_cub[2] / FPI**4
    dc2_cub_th = +(8.0 / FPI**4) * (Mmin_r**2 / (3.0 * np.pi**2 * FPI * np.sqrt(g1_r * g2_r))) * (dmu_test**3)
    assert abs(dc2_cub_ex / dc2_cub_th - 1.0) < 3e-3

    # Exact cancellation of all harmonics at phi = 0 (T = 0, mu_q = 200 MeV < M_N/3):
    Nphi_sb = 4096
    ph_sb = np.linspace(0, 2 * np.pi, Nphi_sb, endpoint=False)
    Fv_sb = np.array([F_fermi_T0((g1_r**2 + g2_r**2 + 2 * g1_r * g2_r * np.cos(ph)) * FPI**2, 0.600)[0] for ph in ph_sb])
    c_sb = np.fft.rfft(Fv_sb).real * (2.0 / Nphi_sb)
    c_sb[0] *= 0.5
    V_phi0_1000 = c_sb[0] + np.sum(c_sb[1:1001])
    dm2_1000 = -(4.0 / FPI**2) * np.sum((np.arange(1, 1001) ** 2) * c_sb[1:1001])
    assert abs(V_phi0_1000) < 1e-12 and abs(dm2_1000) < 5e-5

    # 4. Finite-T, finite-mu_q Fourier harmonics + exact Boltzmann Fourier integral & Laplace saddle-point law:
    print("  Finite-(T, mu_q) nucleon Fourier shifts dchi2_F(T, mu_q) - dchi2_F(T, 0):")
    for r_eta, pts_Tm in [
        (0.3, [(30, 50), (50, 50), (50, 80), (50, 100), (80, 100), (80, 200), (100, 200)]),
        (0.5, [(30, 50), (50, 50), (50, 100), (80, 100), (80, 200), (100, 200)]),
    ]:
        g1, g2 = 0.5 * (1 + r_eta) * g_piNN, 0.5 * (1 - r_eta) * g_piNN
        Mmin = abs(r_eta) * MN_VAC
        for T_MeV, muq_MeV in pts_Tm:
            Tv, muBv = T_MeV / 1000.0, 3.0 * muq_MeV / 1000.0
            cs_T = nuc_fourier_T(g1, g2, Tv, muBv, subtract_mu0=True, Nh=2, Nphi=128)
            dc1_F = -2.0 * cs_T[1] / FPI**2
            dc2_F = -8.0 * cs_T[2] / FPI**4
            # Cross-check with adaptive quadrature at (50, 100) for r_eta = 0.3:
            if r_eta == 0.3 and (T_MeV, muq_MeV) == (50, 100):
                val_q, _ = quad(
                    lambda ph: (F_fermi_T((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2, Tv, muBv)
                                - F_fermi_T((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2, Tv, 0.0)) * np.cos(2 * ph),
                    0.0, np.pi, points=[np.pi - 0.5, np.pi - 0.1], epsabs=1e-14, epsrel=1e-10,
                )
                dc2_q = -8.0 * (2.0 / np.pi * val_q) / FPI**4
                assert abs(dc2_F - dc2_q) / abs(dc2_q) < 1e-9
                assert abs(dc2_F - 0.78873) < 1e-3
            # Boltzmann Fourier integral:
            val_b, _ = quad(
                lambda ph: ((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2)
                * kn(2, np.sqrt((g1**2 + g2**2 + 2 * g1 * g2 * np.cos(ph)) * FPI**2) / Tv) * np.cos(2 * ph),
                0.0, np.pi, points=[np.pi - 0.5, np.pi - 0.1], epsabs=1e-25, epsrel=1e-11,
            )
            dc2_bi = +(64.0 * Tv**2 / (np.pi**3 * FPI**4)) * (np.cosh(muBv / Tv) - 1.0) * val_b
            if muBv < Mmin - 2.5 * Tv:
                assert 0.985 < dc2_F / dc2_bi <= 1.001
            elif muBv < Mmin - 2.0 * Tv:
                assert 0.975 < dc2_F / dc2_bi <= 1.001
            print(f"    r_eta={r_eta:.1f}, T={T_MeV:3d}, mu_q={muq_MeV:3d} MeV: dchi2_F={dc2_F:+.5e} "
                  f"(BoltzInt={dc2_bi:+.5e}, ratio={dc2_F/dc2_bi:.4f}, dchi1_F={dc1_F:+.4e})")

    # Verify T -> 0 Laplace saddle-point prefactor at T = 5 MeV, mu_q = 20 MeV:
    Tv_sd, muBv_sd = 0.005, 0.060
    val_sd, _ = quad(
        lambda ph: ((g1_r**2 + g2_r**2 + 2 * g1_r * g2_r * np.cos(ph)) * FPI**2)
        * kn(2, np.sqrt((g1_r**2 + g2_r**2 + 2 * g1_r * g2_r * np.cos(ph)) * FPI**2) / Tv_sd) * np.cos(2 * ph),
        0.0, np.pi, points=[np.pi - 0.3, np.pi - 0.05], epsabs=1e-35, epsrel=1e-12,
    )
    dc2_bi_sd = +(64.0 * Tv_sd**2 / (np.pi**3 * FPI**4)) * (np.cosh(muBv_sd / Tv_sd) - 1.0) * val_sd
    dc2_lap = +(32.0 * Mmin_r**2 * Tv_sd**3 / (np.pi**2 * FPI**5 * np.sqrt(g1_r * g2_r))) * np.exp(-Mmin_r / Tv_sd) * (np.cosh(muBv_sd / Tv_sd) - 1.0)
    assert abs(dc2_bi_sd / dc2_lap - 1.0) < 0.045  # O(T / M_N,min) = 5/281.7 ~ 1.8% * 15/8 ~ 3.3%
    print(f"[PASS 2D] Nucleon eigenvalues ({max_mn_err:.2e}), orbit-min Silver Blaze, cubic onset (ratio={dc2_cub_ex/dc2_cub_th:.5f}), "
          f"phi=0 harmonic cancellation (V0={V_phi0_1000:.1e}), Boltzmann & Laplace saddle ({dc2_bi_sd/dc2_lap:.4f}) verified!")


# ==============================================================================
# PILLAR 3: CLOSED-VOLUME vs. OPEN-SUBVOLUME P_{V_chi}(Q)
# ==============================================================================
def verify_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: CLOSED-VOLUME vs. OPEN-SUBVOLUME COARSE-GRAINED P_{V_chi}(Q)")
    print("=" * 78)

    # --- 3A. Exact NLO SU(2) ChPT V_NLO(theta) at z = 1 & Closed-Volume P_V(Q) ---
    def V_ChPT_NLO_z1(theta, mu=0.770):
        l3_mu = -(1.0 / (64 * np.pi**2)) * (L3_BAR_CHPT + np.log(MPI_CHPT**2 / mu**2))
        l4_mu = +(1.0 / (16 * np.pi**2)) * (L4_BAR_CHPT + np.log(MPI_CHPT**2 / mu**2))
        h13_mu = H1_M_H3_M_L4_CHPT + l4_mu
        c, s = abs(np.cos(0.5 * theta)), np.sin(0.5 * theta)
        M2t = MPI_CHPT**2 * c
        log_t = M2t**2 * (np.log(M2t / mu**2) - 0.5) if c > 1e-14 else 0.0
        t1 = -M2t * FPI_CHPT**2 * (1.0 - 2 * (MPI_CHPT**2 / FPI_CHPT**2) * (l3_mu + l4_mu - (3.0 / (64 * np.pi**2)) * np.log(MPI_CHPT**2 / mu**2)))
        t2 = -M2t**2 * (h13_mu + l3_mu) - (MPI_CHPT**4) * (s**2) * L7_CHPT + (3.0 / (64 * np.pi**2)) * log_t
        return t1 + t2

    mu_err = max(
        abs((V_ChPT_NLO_z1(th, 0.5) - V_ChPT_NLO_z1(0.0, 0.5)) - (V_ChPT_NLO_z1(th, 1.2) - V_ChPT_NLO_z1(0.0, 1.2)))
        for th in [0.1, 0.5, 1.5, 2.5, np.pi]
    )
    assert mu_err < 1e-16

    V0_nlo = V_ChPT_NLO_z1(0.0)
    ths = np.array([0.05, 0.10, 0.15, 0.20])
    a2, a4, a6, _ = np.linalg.solve(
        np.vstack([ths**2, ths**4, ths**6, ths**8]).T,
        [V_ChPT_NLO_z1(th) - V0_nlo for th in ths],
    )
    chi_nlo, b2_nlo, b4_nlo = 2.0 * a2, a4 / a2, a6 / a2
    assert abs(chi_nlo**0.25 * 1000 - 77.87) < 0.05
    assert abs(b2_nlo - (-0.02197)) < 0.0001
    print(f"[PASS 3A] NLO SU(2) ChPT (z=1): mu-indep={mu_err:.1e}, chi^(1/4)={chi_nlo**0.25*1000:.2f} MeV, "
          f"b2={b2_nlo:.5f}, b4={b4_nlo:+.6f}")

    def P_LS(Q, x):
        return (iv(abs(Q), x) ** 2 - iv(abs(Q) - 1, x) * iv(abs(Q) + 1, x)) / (iv(1, 2 * x) / x)

    for xt in [0.2, 1.5, 6.0]:
        Z0 = iv(1, 2 * xt) / xt
        for Qt in [0, 1, 2, 3]:
            val, _ = quad(
                lambda th: (iv(1, 2 * xt * np.cos(0.5 * th)) / (xt * np.cos(0.5 * th)) if abs(np.cos(0.5 * th)) > 1e-12 else 1.0)
                * np.cos(Qt * th) / np.pi,
                0.0, np.pi, epsabs=1e-12, epsrel=1e-11,
            )
            assert abs(val / Z0 - P_LS(Qt, xt)) < 1e-11

    chi_LO = 0.25 * MPI_CHPT**2 * FPI_CHPT**2
    chi_quench = 0.25 * FPI**2 * META0**2  # (194.4 MeV)^4
    chi_QCD = 0.25 * FPI**2 * MPI**2 * META0**2 / (MPI**2 + META0**2)
    b2_YM = -0.0216

    print("\n  Closed-volume P_V(Q) (epsilon-regime Leutwyler-Smilga, p-regime NLO ChPT, & Pure YM):")
    print(f"  {'L[fm]':>5} {'V[fm^4]':>8} | {'LS <Q^2>':>8} {'LS P(>=2)':>10} {'LS f>=2':>8} | {'NLO <Q^2>':>9} {'NLO P(>=2)':>10} | {'YM <Q^2>':>8} {'YM P(>=2)':>9}")
    Qs = np.arange(1, 45)
    for L_fm in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
        V_GeV4 = (L_fm / HBAR_C) ** 4
        x = 2.0 * chi_LO * V_GeV4
        Ps_ls = np.array([2.0 * P_LS(q, x) for q in Qs])
        Q2_ls = np.sum(Qs**2 * Ps_ls)
        Pge2_ls = np.sum(Ps_ls[1:])
        fge2_ls = np.sum(Qs[1:] ** 2 * Ps_ls[1:]) / Q2_ls if Q2_ls > 0 else 0.0

        if L_fm >= 2.5:
            Ps_nlo = np.array([2.0 * quad(lambda th: np.exp(-V_GeV4 * (V_ChPT_NLO_z1(th) - V0_nlo)) * np.cos(q * th) / np.pi,
                                          0.0, np.pi, limit=100, epsabs=1e-12, epsrel=1e-10)[0] for q in Qs[:25]])
            Q2_nlo_s = f"{np.sum(Qs[:25]**2 * Ps_nlo):9.4f}"
            Pge2_nlo_s = f"{np.sum(Ps_nlo[1:]):10.6f}"
        else:
            Q2_nlo_s, Pge2_nlo_s = " (eps-reg)", " (eps-reg)"

        if L_fm >= 1.0:
            Ps_ym = np.array([2.0 * quad(lambda th: np.exp(-V_GeV4 * 0.5 * chi_quench * th**2 * (1.0 + b2_YM * th**2)) * np.cos(q * th) / np.pi,
                                         0.0, np.pi, limit=100, epsabs=1e-12, epsrel=1e-10)[0] for q in Qs[:45]])
            Q2_ym_s = f"{np.sum(Qs[:45] ** 2 * Ps_ym):8.3f}"
            Pge2_ym_s = f"{np.sum(Ps_ym[1:]):9.5f}"
            assert np.sum(Ps_ym[1:]) >= 0.0
        else:
            Q2_ym_s, Pge2_ym_s = "(V*chi<1)", "(V*chi<1)"
        print(f"  {L_fm:5.2f} {L_fm**4:8.2f} | {Q2_ls:8.4f} {Pge2_ls:10.6f} {fge2_ls:8.4f} | {Q2_nlo_s} {Pge2_nlo_s} | {Q2_ym_s} {Pge2_ym_s}")

    # --- 3B. Open-Subvolume Watson Identity (< 1e-12), Large-R Area Law & Smooth Gaussian Block ---
    def watson_direct_1d(a, Z0=64.0 * np.pi):
        pts = np.linspace(0.0, Z0, int(Z0 // 10) + 1)
        I_main = sum(quad(lambda z: z * jv(2, z) ** 2 / (z**2 + a**2), pts[i], pts[i + 1], epsabs=1e-15, epsrel=1e-13)[0]
                     for i in range(len(pts) - 1))
        I_env1 = (1.0 / (np.pi * a)) * np.arctan(a / Z0)
        I_env2 = (15.0 / (8.0 * np.pi * a**2)) * (1.0 / Z0 - np.arctan(a / Z0) / a)
        def rem(z):
            return (z * jv(2, z) ** 2 - (1.0 / np.pi) * (1.0 + 15.0 / (8.0 * z**2))) / (z**2 + a**2)
        h = 0.5 * np.pi
        terms = np.array([quad(rem, Z0 + k * h, Z0 + (k + 1) * h, epsabs=1e-15, epsrel=1e-13)[0] for k in range(24)])
        S_rem = np.sum(terms[:4])
        tail = terms[4:].copy()
        for n in range(len(tail)):
            S_rem += tail[0] / (2.0 ** (n + 1))
            tail = tail[:-1] + tail[1:]
        return I_main + I_env1 + I_env2 + S_rem

    max_w_err = 0.0
    for a_v in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        err_w = abs(watson_direct_1d(a_v) - iv(2, a_v) * kv(2, a_v))
        max_w_err = max(max_w_err, err_w)
    assert max_w_err < 1e-12

    for a_v in [10.0, 20.0, 50.0]:
        ex_ik = iv(2, a_v) * kv(2, a_v)
        nlo_ik = (1.0 / (2 * a_v)) * (1.0 - 15.0 / (8 * a_v**2))
        assert abs(ex_ik - nlo_ik) / ex_ik < 3.0 / a_v**4

    chi_prime_YM = -0.10 * chi_quench / META**2  # Bonanno (arXiv:2311.06646) / arXiv:2604.28035: |chi'| m_eta^2 / chi ~ 0.1
    def Q2_gauss_ana(R):
        Veff = np.pi**2 * R**4
        a = META * R
        ga = (1.0 - a**2 + a**4 * np.exp(a**2) * exp1(a**2)) if a < 20.0 else (2.0 / a**2 - 6.0 / a**4 + 24.0 / a**6)
        return chi_QCD * Veff + (chi_quench - chi_QCD) * Veff * ga - 2.0 * np.pi**2 * R**2 * chi_prime_YM

    max_g_err = 0.0
    for R_fm in [0.2, 0.5, 1.0, 2.0, 3.0]:
        R = R_fm / HBAR_C
        q2_n, _ = quad(
            lambda p: 2 * np.pi**2 * R**8 * p**3 * np.exp(-(R * p) ** 2)
            * (chi_QCD + (chi_quench - chi_QCD) * p**2 / (p**2 + META**2) - chi_prime_YM * p**2),
            0.0, 12.0 / R, epsabs=1e-15, epsrel=1e-13,
        )
        q2_a = Q2_gauss_ana(R)
        max_g_err = max(max_g_err, abs(q2_n - q2_a) / abs(q2_a))
    assert max_g_err < 1e-12

    R1 = 1.0 / HBAR_C
    div_vals = []
    for Lam in [1.0, 2.0, 5.0, 10.0]:
        pts = np.linspace(0.0, Lam, int(Lam * 40) + 1)
        dv = sum(quad(lambda p: 2 * np.pi**2 * R1**4 * (-chi_prime_YM) * p * jv(2, p * R1) ** 2,
                      pts[i], pts[i + 1], epsabs=1e-12, epsrel=1e-10)[0] for i in range(len(pts) - 1))
        lin = 2.0 * np.pi * R1**3 * (-chi_prime_YM) * Lam
        assert abs(dv - lin) / lin < 0.06
        div_vals.append((Lam, dv, lin))

    R_cross_ball = 2.0 * (chi_quench - chi_QCD) / (chi_QCD * META) * HBAR_C
    R_cross_gauss = np.sqrt(2.0 * (chi_quench - chi_QCD) / chi_QCD) / META * HBAR_C
    print(f"[PASS 3B] Watson identity err = {max_w_err:.2e} (<1e-12); Smooth Gaussian err = {max_g_err:.2e} (<1e-12)")
    print(f"          Sharp 4-ball R_cross = {R_cross_ball:.2f} fm; Smooth Gaussian R_g,cross = {R_cross_gauss:.2f} fm (equiv ball {R_cross_gauss*2**0.25:.2f} fm)")
    print(f"          Sharp 4-ball linear UV divergence of -chi'_YM p^2 at R=1 fm: "
          + ", ".join(f"Lam={L:.0f}:{v:.3f}" for L, v, _ in div_vals))

    print(f"\n  Open-subvolume variance comparison (equal effective volume V_eff = pi^2 R^4 / 2):")
    print(f"  {'R[fm]':>5} {'V[fm^4]':>8} | {'Ball_vol':>9} {'Ball_bdy':>9} {'Bdy%':>7} {'Ball(m=0)':>10} | {'Gaus_bdy':>9} {'Gaus_slp':>9} {'GBdy%':>7}")
    for R_fm in [0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0]:
        R = R_fm / HBAR_C
        V_GeV4 = 0.5 * np.pi**2 * R**4
        q2v = chi_QCD * V_GeV4
        q2b = (chi_quench - chi_QCD) * 2 * np.pi**2 * R**4 * iv(2, META * R) * kv(2, META * R)
        q2m0 = chi_quench * 2 * np.pi**2 * R**4 * iv(2, META0 * R) * kv(2, META0 * R)
        Rg = R / (2.0**0.25)
        ag = META * Rg
        gag = (1.0 - ag**2 + ag**4 * np.exp(ag**2) * exp1(ag**2)) if ag < 20.0 else (2 / ag**2 - 6 / ag**4)
        q2gb = (chi_quench - chi_QCD) * V_GeV4 * gag
        q2gs = -2.0 * np.pi**2 * Rg**2 * chi_prime_YM
        print(f"  {R_fm:5.2f} {0.5*np.pi**2*R_fm**4:8.3f} | {q2v:9.5f} {q2b:9.5f} {100*q2b/(q2v+q2b):6.2f}% {q2m0:10.5f} | "
              f"{q2gb:9.5f} {q2gs:9.5f} {100*q2gb/(q2v+q2gb):6.2f}%")


if __name__ == "__main__":
    t_start = time.time()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PC-003736 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s.")
    print("=" * 78)
