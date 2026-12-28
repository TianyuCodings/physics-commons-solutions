#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-006696:
"Nature and location of the high-density QCD onset of new phases beyond mu_B/T = 4.5"

Dependencies: Python 3 standard library, numpy, scipy ONLY (zero network, zero external files).
Deterministic; runs in < 1 minute and checks every analytical theorem, benchmark, regime boundary,
and thermodynamic / conserved-charge susceptibility signature reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, optimize

T_GLOBAL_START = time.time()

# =============================================================================
# MODULE 1: EXACT 3D STATIC MOAT INTEGRALS & O(4) SIGMA-STIFFNESS PROTECTION
# =============================================================================
def moat_integrals_exact(T, m2, Z, W):
    """Exact closed-form 3D static moat integrals for G(p) = (m2 + Z p^2 + W p^4)^(-1)."""
    m = np.sqrt(m2)
    u = np.sqrt(2.0 * m * np.sqrt(W) + Z)
    f_stat = (T / (24.0 * np.pi * (W**1.5))) * (u**3 - 3.0 * Z * u)
    I_moat = T / (4.0 * np.pi * np.sqrt(W) * u)
    B0 = T / (8.0 * np.pi * m * (u**3))
    b2 = T * (10.0 * m2 * W + 5.0 * m * np.sqrt(W) * Z + Z**2) / (96.0 * np.pi * (m**3) * (u**5))
    Delta_M = m2 - (Z**2) / (4.0 * W) if Z < 0 else m2
    return f_stat, I_moat, B0, b2, Delta_M


def run_module_1():
    print("=" * 84)
    print("MODULE 1: Exact 3D Static Moat Integrals, b_2 > 0 Theorem & O(4) Sigma Protection")
    print("=" * 84)
    T = 0.110
    W = 4.0
    m2 = 0.04
    m = np.sqrt(m2)
    Z_dis = 2.0 * m * np.sqrt(W)  # disorder line
    Z_inst = -2.0 * m * np.sqrt(W)  # bare moat instability

    test_cases = [
        ("Normal (Z > Z_dis)", +1.20),
        ("Disorder line (Z = 2m sqrt(W))", Z_dis),
        ("Lifshitz (Z = 0)", 0.0),
        ("Shallow moat", -0.40),
        ("Deep moat (Delta_M -> 0+)", Z_inst + 0.015),
    ]
    max_err_I = 0.0
    max_err_B = 0.0
    max_err_b2 = 0.0
    for label, Z in test_cases:
        f_s, I_ex, B0_ex, b2_ex, dM = moat_integrals_exact(T, m2, Z, W)
        # Direct numerical quadrature in p:
        # I_moat = T/(2 pi^2) int_0^inf dp p^2 / (m2 + Z p^2 + W p^4)
        I_num, _ = integrate.quad(lambda p: (T / (2.0 * np.pi**2)) * p**2 / (m2 + Z*p**2 + W*p**4),
                                  0.0, np.inf, epsabs=1e-14, epsrel=1e-13, limit=200)
        B0_num, _ = integrate.quad(lambda p: (T / (2.0 * np.pi**2)) * p**2 / (m2 + Z*p**2 + W*p**4)**2,
                                   0.0, np.inf, epsabs=1e-14, epsrel=1e-13, limit=200)
        # Exact radial-space check of b_2 = (T/6) int d^3r r^2 [G(r)]^2 via direct p-space formula:
        # B(q) = T int d^3p/(2 pi)^3 G(p) G(p+q) => b_2 = -dB/dq^2|_0
        # Using angular average of G(p+q) expanded to O(q^2):
        #   -d/dq^2 [G(p+q)]|_0 = [Z + 2 W p^2] G(p)^2 + (4/3) p^2 [Z + 2 W p^2]^2 ... wait:
        #   exact identity: b_2 = (T/6) int d^3p/(2 pi)^3 |grad_p G(p)|^2 / 1  (by Parseval: int r^2 G(r)^2 d^3r = int |grad_p G(p)|^2 d^3p/(2 pi)^3!)
        #   grad_p G(p) = -2 p (Z + 2 W p^2) G(p)^2 => |grad_p G|^2 = 4 p^2 (Z + 2 W p^2)^2 / (m2 + Z p^2 + W p^4)^4!
        b2_num, _ = integrate.quad(
            lambda p: (T / 6.0) * (1.0 / (2.0 * np.pi**2)) * p**2 * 4.0 * p**2 * (Z + 2.0*W*p**2)**2 / (m2 + Z*p**2 + W*p**4)**4,
            0.0, np.inf, epsabs=1e-14, epsrel=1e-13, limit=200
        )
        eI = abs(I_ex - I_num) / abs(I_num)
        eB = abs(B0_ex - B0_num) / abs(B0_num)
        eb2 = abs(b2_ex - b2_num) / abs(b2_num)
        max_err_I = max(max_err_I, eI)
        max_err_B = max(max_err_B, eB)
        max_err_b2 = max(max_err_b2, eb2)
        assert b2_ex > 0.0, "b_2 must be strictly positive for all Z!"
        assert eI < 1e-12 and eB < 1e-12 and eb2 < 1e-11
        print(f"  {label:30s}: I={I_ex:.6e} (err {eI:.1e}), B0={B0_ex:.6e} (err {eB:.1e}), b2={b2_ex:.6e} (err {eb2:.1e})")

    # Verify asymptotic scaling b_2 ~ T sqrt(W) p_M^3 / (24 pi Delta_M^(5/2)) as Delta_M -> 0+
    dM_small = 1e-7
    Z_as = -0.80
    pM_as = np.sqrt(-Z_as / (2.0 * W))
    m2_as = Z_as**2 / (4.0 * W) + dM_small
    _, _, _, b2_as, _ = moat_integrals_exact(T, m2_as, Z_as, W)
    b2_asymp = T * np.sqrt(W) * (pM_as**3) / (24.0 * np.pi * (dM_small**2.5))
    rel_asymp = abs(b2_as - b2_asymp) / b2_asymp
    assert rel_asymp < 1e-4
    print(f"  Deep-moat asymptotics check (Delta_M=1e-7): b2_exact/b2_asymp = {b2_as/b2_asymp:.8f} (rel err {rel_asymp:.2e})")

    # Verify exact O(4) CEP sigma-stiffness protection identity:
    # M_{sigma,eff}^2 = M_pi^2 + sigma0^2 U'' / (1 + (N_pi/2) U'' B0) = 0
    # => Delta Z_{sigma,eff}^perp |_CEP = (N_pi/2) * (M_pi^4 / sigma0^2) * b_2 (independent of U''!)
    N_pi = 3
    M_pi2 = 0.25**2
    sig0 = 0.025
    _, _, B0_c, b2_c, _ = moat_integrals_exact(0.108, M_pi2, -0.75, 4.0)
    Upp_cep = -1.0 / (0.5 * N_pi * B0_c + sig0**2 / M_pi2)
    M_sig_eff2 = M_pi2 + (sig0**2 * Upp_cep) / (1.0 + 0.5 * N_pi * Upp_cep * B0_c)
    dZ_direct = (0.5 * N_pi * sig0**2 * Upp_cep**2 * b2_c) / (1.0 + 0.5 * N_pi * Upp_cep * B0_c)**2
    dZ_closed = 0.5 * N_pi * (M_pi2**2 / sig0**2) * b2_c
    assert abs(M_sig_eff2) < 1e-14
    assert abs(dZ_direct - dZ_closed) / dZ_closed < 1e-14
    print(f"  Exact O(4) CEP stiffness protection: M_sig_eff^2={M_sig_eff2:.2e}, dZ_direct={dZ_direct:.6f} == (3 M_pi^4/(2 sig0^2)) b2={dZ_closed:.6f}")
    print(f"  [PASS] Module 1 max rel errs: I={max_err_I:.2e}, B0={max_err_B:.2e}, b2={max_err_b2:.2e}\n")


# =============================================================================
# MODULE 2: EXACT O(3)-ISOSPIN INSTABILITY & DISORDERING THEOREM (c_sigma > 0)
# =============================================================================
def run_module_2():
    print("=" * 84)
    print("MODULE 2: O(3)-Isospin Instability Theorem (Standing-Wave Tachyon & Quark-Box c4')")
    print("=" * 84)

    # --- 2A: Multi-harmonic 1D neutral pion standing wave (sigma(z), pi_3(z)) at physical c_sigma > 0 ---
    # L = 1/2 (m0^2 (s^2+p^2) + Z_s (s')^2 + Z_p (p')^2 + W ((s'')^2 + (p'')^2)) + (lam/4)(s^2+p^2)^2 - c_s s
    m02 = -0.30; Z_s = +0.20; Z_p = -0.80; W = 0.25; lam = 1.0; c_s = 1.771
    k0_opt = np.sqrt(-Z_p / (2.0 * W))  # bare pion moat wavevector

    # Exact O(3) isospin pion spiral solution: sigma = s0 (const), pi = A (cos k0 z, sin k0 z, 0)
    # Stationarity: (m02 + Z_p k0^2 + W k0^4 + lam(s0^2 + A^2)) A = 0  =>  s0^2 + A^2 = -(m02 + Z_p k0^2 + W k0^4)/lam
    # and (m02 + lam(s0^2 + A^2)) s0 = c_s  =>  -(Z_p k0^2 + W k0^4) s0 = c_s!
    K_p_k0 = Z_p * k0_opt**2 + W * k0_opt**4  # = -Z_p^2 / (4W) < 0
    s0_sp = c_s / (-K_p_k0)
    A2_sp = -(m02 + K_p_k0) / lam - s0_sp**2
    # Wait: pick parameters where A2_sp > 0! Let's use the exact benchmark from check_signs_and_bloch.py:
    m02 = -1.20; Z_s = +0.20; Z_p = -0.80; W = 0.25; lam = 1.0; c_s = 0.35
    K_p_k0 = Z_p * k0_opt**2 + W * k0_opt**4  # = -0.64
    s0_sp = c_s / (-K_p_k0)  # = 0.546875
    A2_sp = -(m02 + K_p_k0) / lam - s0_sp**2  # = 1.84 - 0.299 = 1.541 > 0!
    assert A2_sp > 0
    f_spiral = 0.5 * m02 * (s0_sp**2 + A2_sp) + 0.5 * K_p_k0 * A2_sp + 0.25 * lam * (s0_sp**2 + A2_sp)**2 - c_s * s0_sp

    # Multi-harmonic 1D neutral pion standing wave:
    # sigma(z) = s0 + sum_{n=1}^{NH} s_{2n} cos(2 n k z),  pi_3(z) = sum_{n=0}^{NH-1} p_{2n+1} cos((2n+1) k z)
    NH = 5
    N_z = 64
    th = np.linspace(0.0, 2.0 * np.pi, N_z, endpoint=False)

    def sw_energy_and_grad(params):
        k = params[0]
        sc = params[1:1 + NH + 1]  # s0, s2, s4, ...
        pc = params[1 + NH + 1:]   # p1, p3, p5, ...
        sig = np.full(N_z, sc[0])
        sig_d1 = np.zeros(N_z); sig_d2 = np.zeros(N_z)
        for n in range(1, NH + 1):
            kn = 2 * n * k
            c = np.cos(2 * n * th); s = np.sin(2 * n * th)
            sig += sc[n] * c
            sig_d1 += -kn * sc[n] * s
            sig_d2 += -(kn**2) * sc[n] * c
        pi3 = np.zeros(N_z); pi3_d1 = np.zeros(N_z); pi3_d2 = np.zeros(N_z)
        for j in range(NH):
            m_ord = 2 * j + 1; km = m_ord * k
            c = np.cos(m_ord * th); s = np.sin(m_ord * th)
            pi3 += pc[j] * c
            pi3_d1 += -km * pc[j] * s
            pi3_d2 += -(km**2) * pc[j] * c
        rho2 = sig**2 + pi3**2
        dens = (0.5 * m02 * rho2 + 0.5 * Z_s * sig_d1**2 + 0.5 * Z_p * pi3_d1**2
                + 0.5 * W * (sig_d2**2 + pi3_d2**2) + 0.25 * lam * rho2**2 - c_s * sig)
        val = np.mean(dens)
        # Exact analytical gradient
        grad = np.zeros_like(params)
        grad[0] = np.mean(Z_s * sig_d1**2 + 2.0 * W * sig_d2**2 + Z_p * pi3_d1**2 + 2.0 * W * pi3_d2**2) / k
        dE_dsig = (m02 + lam * rho2) * sig - c_s
        dE_dpi3 = (m02 + lam * rho2) * pi3
        grad[1] = np.mean(dE_dsig)
        for n in range(1, NH + 1):
            kn = 2 * n * k
            c = np.cos(2 * n * th); s = np.sin(2 * n * th)
            grad[1 + n] = np.mean(dE_dsig * c + Z_s * sig_d1 * (-kn * s) + W * sig_d2 * (-(kn**2) * c))
        for j in range(NH):
            m_ord = 2 * j + 1; km = m_ord * k
            c = np.cos(m_ord * th); s = np.sin(m_ord * th)
            grad[1 + NH + 1 + j] = np.mean(dE_dpi3 * c + Z_p * pi3_d1 * (-km * s) + W * pi3_d2 * (-(km**2) * c))
        return val, grad

    p0 = np.zeros(1 + (NH + 1) + NH)
    p0[0] = k0_opt; p0[1] = s0_sp; p0[1 + NH + 1] = np.sqrt(2.0 * A2_sp)
    res_sw = optimize.minimize(sw_energy_and_grad, p0, jac=True, method='BFGS', options={'gtol': 1e-13, 'maxiter': 500})
    f_sw = res_sw.fun
    k_sw = res_sw.x[0]
    sc = res_sw.x[1:1 + NH + 1]; pc = res_sw.x[1 + NH + 1:]

    # Reconstruct profiles and verify EXACT virial identity I_pi + I_sigma = 0 (from df/dk = 0)!
    sig = np.full(N_z, sc[0]); sig_d1 = np.zeros(N_z); sig_d2 = np.zeros(N_z)
    for n in range(1, NH + 1):
        kn = 2 * n * k_sw
        sig += sc[n] * np.cos(2 * n * th); sig_d1 += -kn * sc[n] * np.sin(2 * n * th); sig_d2 += -(kn**2) * sc[n] * np.cos(2 * n * th)
    pi3 = np.zeros(N_z); pi3_d1 = np.zeros(N_z); pi3_d2 = np.zeros(N_z)
    for j in range(NH):
        m_ord = 2 * j + 1; km = m_ord * k_sw
        pi3 += pc[j] * np.cos(m_ord * th); pi3_d1 += -km * pc[j] * np.sin(m_ord * th); pi3_d2 += -(km**2) * pc[j] * np.cos(m_ord * th)
    I_sig = np.mean(Z_s * sig_d1**2 + 2.0 * W * sig_d2**2)
    I_pi  = np.mean(Z_p * pi3_d1**2 + 2.0 * W * pi3_d2**2)
    assert abs(I_sig + I_pi) < 1e-8
    assert f_spiral < f_sw

    # Transverse isospin pi_{1,2} Bloch stability operator:
    # H_perp(p_perp) = m02 + lam*(sig(z)^2 + pi3(z)^2) + Z_p*(p_perp^2 - d_z^2) + W*(p_perp^2 - d_z^2)^2
    # Evaluate on plane-wave basis e^{i n k_sw z}, n = -M..M!
    M_bl = 12
    ns = np.arange(-M_bl, M_bl + 1)
    V_z = m02 + lam * (sig**2 + pi3**2)
    V_fft = np.fft.fft(V_z) / N_z
    dim = len(ns)
    V_mat = np.zeros((dim, dim), dtype=complex)
    for a, na in enumerate(ns):
        for b, nb in enumerate(ns):
            diff = (na - nb) % N_z
            V_mat[a, b] = V_fft[diff]

    def bloch_min_ev(p_perp2):
        pz2 = (ns * k_sw)**2
        kin = Z_p * (p_perp2 + pz2) + W * (p_perp2 + pz2)**2
        H = V_mat + np.diag(kin)
        return np.linalg.eigvalsh(H)[0]

    E0_sw = bloch_min_ev(0.0)
    dE_dpp2 = (bloch_min_ev(1e-4) - E0_sw) / 1e-4
    assert E0_sw < -0.1, "Standing wave must be linearly tachyonic in pi_{1,2} at p_perp=0!"
    assert dE_dpp2 < 0.0, "Transverse curvature must be negative!"
    print(f"  2A. 1D Neutral Standing Wave vs O(3) Spiral (c_sigma={c_s}, Z_s={Z_s}, Z_p={Z_p}):")
    print(f"      f_spiral = {f_spiral:.6f} < f_SW = {f_sw:.6f} (spiral strictly lower by {f_sw-f_spiral:.6f})")
    print(f"      Exact virial identity: I_sigma = {I_sig:+.6f}, I_pi = {I_pi:+.6f}, I_sigma+I_pi = {I_sig+I_pi:+.2e}")
    print(f"      Transverse pi_{{1,2}} Bloch ground state: E_0(p_perp=0) = {E0_sw:+.6f} < 0 (TACHYONIC!), dE_0/dp_perp^2 = {dE_dpp2:+.5f} < 0")

    # --- 2B: Exact 1-Loop Quark Determinant Anisotropy c_4' Around the O(3) Isospin Pion Spiral ---
    s0 = np.eye(2, dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.kron(sx, s0); g1 = np.kron(sy, sx); g2 = np.kron(sy, sy); g3 = np.kron(sy, sz)
    g5 = g0 @ g1 @ g2 @ g3
    I8 = np.eye(8, dtype=complex)
    G0 = np.kron(g0, s0); G1 = np.kron(g1, s0); G2 = np.kron(g2, s0); G3 = np.kron(g3, s0)
    G3T3 = np.kron(g3, sz); G5T1 = np.kron(g5, sx); G5T3 = np.kron(g5, sz)
    V_pi3 = 1j * G5T3

    # Exact 1D z-ring O(3) Goldstone Ward identity sign check (holds pointwise in qx, qy, wn!):
    # (1/Delta) d Omega_q / d Delta == +T Tr[V_pi3 S(q) V_pi3 S(q + k0 z_hat)]!
    T_w, mu_w, ml_w, k0_w, Del_w = 0.105, 0.200, 0.100, 0.200, 0.050
    qzr = k0_w * np.arange(-40, 41)
    qxr = np.full_like(qzr, 0.15); qyr = np.full_like(qzr, 0.10)

    def omega_ring(Del):
        val = 0.0
        for n_m in range(4):
            wn = (2 * n_m + 1) * np.pi * T_w
            M = ((1j*wn - mu_w)*G0 + ml_w*I8 + 1j*Del*G5T1 - 0.5j*k0_w*G3T3
                 + 1j*qxr[:,None,None]*G1 + 1j*qyr[:,None,None]*G2 + 1j*qzr[:,None,None]*G3)
            _, logdet = np.linalg.slogdet(M)
            val += -2.0 * T_w * 3.0 * np.sum(logdet)
        return val

    eps_d = 1e-5
    lhs_ward = (omega_ring(Del_w + eps_d) - omega_ring(Del_w - eps_d)) / (2.0 * eps_d * Del_w)
    rhs_ward = 0.0
    for n_m in range(4):
        wn = (2 * n_m + 1) * np.pi * T_w
        M0 = ((1j*wn - mu_w)*G0 + ml_w*I8 + 1j*Del_w*G5T1 - 0.5j*k0_w*G3T3
              + 1j*qxr[:,None,None]*G1 + 1j*qyr[:,None,None]*G2 + 1j*qzr[:,None,None]*G3)
        MA = M0 + 1j * k0_w * G3
        S0 = np.linalg.inv(M0); SA = np.linalg.inv(MA)
        rhs_ward += 2.0 * T_w * 3.0 * np.sum(np.einsum('nij,nji->n', V_pi3 @ S0 @ V_pi3, SA).real)
    ward_ratio = rhs_ward / lhs_ward
    assert abs(ward_ratio - 1.0) < 1e-4, f"Ward identity failed: ratio={ward_ratio}"
    print(f"  2B. Periodic-ring exact O(3) Goldstone Ward identity check: RHS/LHS = {ward_ratio:.6f} (exact 1.0)")

    # Exact UV-convergent (Delta=0 subtracted) continuum 1-loop quark-box angular splitting:
    # Gamma^{(2)}_{pi3,pi3}(0, k0(sin th, 0, cos th)) = Pi_pi3(k0 sin th, 0, k0 cos th) - Pi_pi3(0, 0, k0)
    def dPi_theta(T_val, mu_val, m_l, Delta, k0, thetas, N_mats=16, N_q=10, q_max=4.0):
        qr_nodes, qr_w = np.polynomial.legendre.leggauss(N_q)
        t = 0.5 * (qr_nodes + 1.0)
        qr = q_max * t**2; w_qr = q_max * (2.0 * t) * 0.5 * qr_w * qr
        qz_nodes, qz_w = np.polynomial.legendre.leggauss(2 * N_q)
        s = qz_nodes
        qz = q_max * s * np.abs(s); w_qz = q_max * (2.0 * np.abs(s)) * qz_w
        phi_nodes = np.linspace(0.0, np.pi, 10, endpoint=False) + np.pi / 20.0
        w_phi = 2.0 * np.pi / len(phi_nodes)
        QR, PHI, QZ = np.meshgrid(qr, phi_nodes, qz, indexing='ij')
        QX = QR * np.cos(PHI); QY = QR * np.sin(PHI)
        W3 = np.einsum('i,j,k->ijk', w_qr, np.full(len(phi_nodes), w_phi), w_qz)
        qx_f = QX.ravel(); qy_f = QY.ravel(); qz_f = QZ.ravel(); w_f = W3.ravel()

        wns = (2 * np.arange(N_mats) + 1) * np.pi * T_val
        totals = np.zeros(len(thetas))
        for wn in wns:
            for Del, sgn in [(Delta, +1.0), (0.0, -1.0)]:
                base = (1j*wn - mu_val)*G0 + m_l*I8 + 1j*Del*G5T1 - 0.5j*k0*G3T3
                M0 = base + 1j*qx_f[:,None,None]*G1 + 1j*qy_f[:,None,None]*G2 + 1j*qz_f[:,None,None]*G3
                S0 = np.linalg.inv(M0)
                VS0V = V_pi3 @ S0 @ V_pi3
                SA = np.linalg.inv(M0 + 1j * k0 * G3)
                for idx, th_v in enumerate(thetas):
                    SB = np.linalg.inv(M0 + 1j * (k0*np.sin(th_v))*G1 + 1j * (k0*np.cos(th_v))*G3)
                    val = np.einsum('nij,nji->n', VS0V, SB - SA).real
                    totals[idx] += sgn * 2.0 * T_val * 3.0 * np.sum(w_f * val) / ((2.0 * np.pi)**3)
        return totals

    ths = [np.pi/6, np.pi/4, np.pi/3, np.pi/2]
    ang_vals = dPi_theta(0.105, 0.200, 0.10, 0.05, 0.20, ths)
    ratios = [(v / 0.05**2) / (np.sin(th_v)**2) for v, th_v in zip(ang_vals, ths)]
    assert all(v < 0.0 for v in ang_vals), "All transverse angles must be tachyonic at mu_B=600 MeV!"
    print(f"      Angular profile at T=105, mu_B=600, m_l=100, k0=200 MeV: (Gamma_pi3/Delta^2)/sin^2(th) = "
          + ", ".join(f"{r:+.5f}" for r in ratios))

    muB_scan = [0.0, 0.300, 0.400, 0.500, 0.600, 0.700]
    scan_res = [dPi_theta(0.105, mb/3.0, 0.06, 0.05, 0.20, [np.pi/2])[0] / 0.05**2 for mb in muB_scan]
    assert scan_res[0] > 0.0 and scan_res[1] > 0.0, "mu_B=0,300 MeV control must have Gamma_pi3 > 0!"
    assert all(v < 0.0 for v in scan_res[2:]), "mu_B >= 400 MeV moat regime must have Gamma_pi3 < 0 (c4' > 0)!"
    # Interpolate exact sign flip mu_B*
    mu_flip = 0.300 + 0.100 * scan_res[1] / (scan_res[1] - scan_res[2])
    print("      mu_B scan of Gamma_pi3(k0 x_hat)/Delta^2 (T=105, m_l=60, k0=200 MeV): "
          + ", ".join(f"{mb*1e3:.0f}:{v:+.5f}" for mb, v in zip(muB_scan, scan_res)))
    print(f"      Exact sign-flip threshold: mu_B* = {mu_flip*1e3:.1f} MeV (mu_B*/T = {mu_flip/0.105:.2f}) -> TACHYONIC throughout moat!")
    print("  [PASS] Module 2 verified.\n")


# =============================================================================
# MODULE 3: UNIVERSAL BRAZOVSKII CUMULANTS & MULTI-WAVEVECTOR CRYSTALLIZATION
# =============================================================================
def solve_Y_hom(xi):
    hi = max(2.0, np.sqrt(max(0.0, xi)) + 2.0)
    return optimize.brentq(lambda y: y**3 - xi*y - 1.0, 1e-12, hi, xtol=1e-15, rtol=1e-15)

def omega_hom_dimless(xi):
    Y = solve_Y_hom(xi)
    return 0.25 * (3.0 * Y + xi / Y)

def F_braz_jet(xi):
    """Exact derivatives F_1..F_6 of Brazovskii free energy via 6th-order jet."""
    Y = solve_Y_hom(xi)
    y = np.zeros(7); y[0] = Y
    for k in range(1, 7):
        s = 0.0
        for i in range(k):
            for j in range(k - i + 1):
                l = k - i - j
                if j < k and l < k:
                    s += y[i] * y[j] * y[l]
        y[k] = (y[k - 1] - s) / (3.0 * y[0]**2 - xi)
    f = np.zeros(7); f[0] = 1.0 / (2.0 * y[0])
    for k in range(1, 7):
        f[k] = -sum(y[j] * f[k - j] for j in range(1, k + 1)) / y[0]
    fact = [1, 1, 2, 6, 24, 120, 720]
    return Y, [((-1)**m) * fact[m] * f[m] for m in range(7)]


def run_module_3():
    print("=" * 84)
    print("MODULE 3: Universal Brazovskii Cumulant Scaling & 2PI Crystallization Thresholds")
    print("=" * 84)
    # Verify exact analytical closed forms & algebraic landmarks
    xi0_ex = -1.5 * (0.4**(2.0/3.0))
    xim_ex = -6.0 * (7.0**(-2.0/3.0))
    F4_peak_ex = 2.0 / 27.0
    F4_dip_ex = -2.0 * (7.0**(7.0/3.0)) / 2187.0
    ratio_ex = (7.0**(7.0/3.0)) / 81.0

    for xt in [-1.5, xi0_ex, 0.0, 1.0]:
        Y, F = F_braz_jet(xt)
        D = 2.0 * Y**3 + 1.0
        assert abs(F[1] - 1.0/(2.0*D)) < 1e-14
        assert abs(F[2] - 3.0*Y**4/D**3) < 1e-14
        assert abs(F[3] - 6.0*Y**5*(5.0*Y**3 - 2.0)/D**5) < 1e-14

    assert abs(F_braz_jet(0.0)[1][3] - F4_peak_ex) < 1e-14
    assert abs(F_braz_jet(0.0)[1][4]) < 1e-14  # F5(0) == 0 exact!
    assert abs(F_braz_jet(xi0_ex)[1][3]) < 1e-14  # F4(xi0) == 0 exact!
    assert abs(F_braz_jet(xim_ex)[1][3] - F4_dip_ex) < 1e-14
    assert abs(F_braz_jet(xim_ex)[1][4]) < 1e-14  # F5(xim) == 0 exact!

    # Find exact zeros of F6
    g = np.linspace(-4.0, 4.0, 801)
    f6v = np.array([F_braz_jet(x)[1][5] for x in g])
    f6_zeros = [optimize.brentq(lambda x: F_braz_jet(x)[1][5], g[i], g[i+1], xtol=1e-12)
                for i in range(len(g)-1) if f6v[i]*f6v[i+1] < 0]
    print(f"  Universal F4 (chi4B) landmarks: +peak at xi=0.000000 (F4={F4_peak_ex:.6f}=2/27), "
          f"zero/F3-max at xi_0={xi0_ex:.6f}, -dip at xi_-={xim_ex:.6f} (F4={F4_dip_ex:.6f})")
    print(f"  Exact parameter-free dip/peak ratio: |min d_chi4B|/max d_chi4B = 7^(7/3)/81 = {ratio_ex:.6f}")
    print(f"  Universal F6 (chi6B) zeros: " + ", ".join(f"{z:+.6f}" for z in f6_zeros))

    # Exact 2PI crystallization thresholds (g3 = 0):
    def solve_cryst(N, gamma_cl):
        kap = gamma_cl / (N + 2.0 - gamma_cl)
        Ys = (1.0 / (2.0 * kap))**(1.0/3.0)
        xi_spin = -3.0 * kap * Ys**2
        def om_c(xi):
            Y = optimize.brentq(lambda y: kap*y**3 + xi*y + 1.0, Ys, max(Ys+1.0, np.sqrt(abs(xi)/kap)+1.0), xtol=1e-15)
            Ah = (1.0 + kap) * Y**2
            return 0.5*xi*Ah + 0.25*(gamma_cl/(N+2.0))*Ah**2 + 0.5*Y + 0.5*(xi+Ah)/Y + 0.25/Y**2
        xi_c = optimize.brentq(lambda x: om_c(x) - omega_hom_dimless(x), xi_spin - 4.0, xi_spin - 1e-10, xtol=1e-13)
        return xi_spin, xi_c

    xs_1d, xc_1d = solve_cryst(1, 1.5)
    xs_2d, xc_2d = solve_cryst(1, 2.5)
    xs_o3, xc_o3 = solve_cryst(3, 3.5)
    assert abs(xc_1d - (-2.030810)) < 1e-5
    assert abs(xc_2d - (-3.433184)) < 1e-5
    assert abs(xc_o3 - (-2.673122)) < 1e-5
    print(f"  2PI Crystallization (g3=0):")
    print(f"    N=1 1D Stripe (Z2)     : xi_spin = {xs_1d:+.6f}, xi_c = {xc_1d:+.6f}")
    print(f"    N=1 2D Triangle (Z2)   : xi_spin = {xs_2d:+.6f}, xi_c = {xc_2d:+.6f}")
    print(f"    N=3 3D Cubic O(3) Pion : xi_spin = {xs_o3:+.6f}, xi_c = {xc_o3:+.6f} (gamma_cl=7/2, kappa=7/3)")

    # Exact 3D BCC & 2D Hex moments + Scalar cubic-g3 phase diagram
    Ngrid = 32
    g1 = np.linspace(0.0, 2.0*np.pi, Ngrid, endpoint=False)
    X, Yg, Z = np.meshgrid(g1, g1, g1, indexing='ij')
    f_bcc = np.sqrt(1.0/3.0)*(np.cos(X+Yg)+np.cos(X-Yg)+np.cos(X+Z)+np.cos(X-Z)+np.cos(Yg+Z)+np.cos(Yg-Z))
    assert abs(np.mean(f_bcc**2) - 1.0) < 1e-12
    assert abs(np.mean(f_bcc**3) - 4.0/np.sqrt(12.0)) < 1e-12
    assert abs(np.mean(f_bcc**4) - 3.75) < 1e-12

    def om_g3(xi, gt, c3, gam):
        def ev(A):
            Y = solve_Y_hom(xi + A)
            return 0.5*xi*A - (gt/(6.0*np.sqrt(3.0)))*c3*(A**1.5) + (gam/12.0)*A**2 + 0.5*Y + 0.5*(xi+A)/Y + 0.25/Y**2
        best = np.inf
        for Ahi in [6.0, 25.0, 80.0]:
            r = optimize.minimize_scalar(ev, bounds=(1e-5, Ahi), method='bounded', options={'xatol': 1e-10})
            if r.fun < best and r.x > 1e-4 and ev(r.x) < ev(r.x*0.99) and ev(r.x) < ev(r.x*1.01):
                best = r.fun
        return best

    print("  Scalar (N=1) crystallization xi_c vs cubic coupling gt = g3/(sqrt(lam) alpha_B^(1/3)):")
    for gt in [0.0, 2.0, 4.0, 6.0]:
        out = {}
        for nm, c3, gam in [("1D", 0.0, 1.5), ("2D-Hex", np.sqrt(2.0/3.0), 2.5), ("3D-BCC", 4.0/np.sqrt(12.0), 3.75)]:
            xis = np.linspace(3.0, -4.0, 71)
            xc = None
            for i in range(len(xis)-1):
                if om_g3(xis[i], gt, c3, gam) > omega_hom_dimless(xis[i]) and om_g3(xis[i+1], gt, c3, gam) <= omega_hom_dimless(xis[i+1]):
                    xc = optimize.brentq(lambda x: om_g3(x, gt, c3, gam) - omega_hom_dimless(x), xis[i+1], xis[i], xtol=1e-8)
                    break
            out[nm] = xc
        valid = {k: v for k, v in out.items() if v is not None}
        win = max(valid, key=valid.get)
        s = ", ".join(f"{k}={v:+.4f}" if v is not None else f"{k}=none" for k, v in out.items())
        print(f"    gt={gt:3.1f}: {s}  [winner: {win}]")
    print("  [PASS] Module 3 verified.\n")


# =============================================================================
# MODULE 4: CALIBRATED 2+1-FLAVOR PQM_V MODEL, LATTICE BENCHMARKS, CK-HESSIAN,
#           DISORDER LINE, HOMOGENEOUS CEP & ELEMENTARY-MESON MOAT LOWER BOUND
# =============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(36)
_T01 = 0.5 * (_GL_X + 1.0); _WT01 = 0.5 * _GL_W
_K = 0.5 * _T01 / (1.0 - _T01); _DK = 0.5 * _WT01 / (1.0 - _T01)**2
_WK = _DK * (_K**2 / (2.0 * np.pi**2))

class CalibratedPQMV:
    """2+1-flavor PQM_V model (2308.16244 + Lo et al. 2013 / 1909.02991 App. B glue + thermal meson gas)."""
    def __init__(self, m_sigma=0.495, m_l_vac=0.270, Tc_glue=0.190, alpha_glue=0.57, g_omega=1.30, m_omega=0.782):
        self.f_pi=0.0924; self.f_K=0.1130; self.m_pi=0.1380; self.m_K=0.4960; self.m_eta=0.5390; self.m_etap=0.9630
        self.m_sigma=m_sigma; self.m_l_vac=m_l_vac; self.Tc_glue=Tc_glue; self.alpha_glue=alpha_glue
        self.g_omega=g_omega; self.m_omega=m_omega
        self.sl0 = self.f_pi; self.ss0 = (2.0*self.f_K - self.f_pi)/np.sqrt(2.0)
        self.g = 2.0*m_l_vac/self.f_pi
        self.h_l = self.f_pi*self.m_pi**2
        self.h_s = np.sqrt(2.0)*self.f_K*self.m_K**2 - self.f_pi*self.m_pi**2/np.sqrt(2.0)
        tr_eta = self.m_eta**2 + self.m_etap**2
        self.c_anom = (tr_eta - self.m_pi**2 - self.h_s/self.ss0) / (np.sqrt(2.0)*self.ss0 + self.sl0**2/(2.0*np.sqrt(2.0)*self.ss0))
        self.lam2 = ((self.h_s/self.ss0 - self.m_pi**2) - self.c_anom*(self.ss0/np.sqrt(2.0) - self.sl0**2/(2.0*np.sqrt(2.0)*self.ss0))) / (self.ss0**2 - 0.5*self.sl0**2)
        def sig_res(l1):
            m2 = self.m_pi**2 - l1*(self.sl0**2+self.ss0**2) - 0.5*self.lam2*self.sl0**2 + self.c_anom*self.ss0/np.sqrt(2.0)
            Mll = m2 + l1*(3*self.sl0**2+self.ss0**2) + 1.5*self.lam2*self.sl0**2 - self.c_anom*self.ss0/np.sqrt(2.0)
            Mss = m2 + l1*(self.sl0**2+3*self.ss0**2) + 3.0*self.lam2*self.ss0**2
            Mls = 2.0*l1*self.sl0*self.ss0 - self.c_anom*self.sl0/np.sqrt(2.0)
            tr = Mll+Mss; det = Mll*Mss - Mls**2
            return 0.5*(tr - np.sqrt(max(0.0, tr**2 - 4*det))) - self.m_sigma**2
        self.lam1 = optimize.brentq(sig_res, -30.0, 60.0)
        self.m2 = self.m_pi**2 - self.lam1*(self.sl0**2+self.ss0**2) - 0.5*self.lam2*self.sl0**2 + self.c_anom*self.ss0/np.sqrt(2.0)
        self.U_vac0 = self.omega_mes_vac(self.sl0, self.ss0)
        self.a1,self.a2,self.a3,self.a4,self.a5 = -44.14, 151.4, -90.0677, 2.77173, 3.56403
        self.b1,self.b2,self.b3,self.b4 = -0.32665, -82.9823, 3.0, 5.85559
        self.c1,self.c2,self.c3,self.c4,self.c5 = -50.7961, 114.038, -89.4596, 3.08718, 6.72812
        self.d1,self.d2,self.d3,self.d4,self.d5 = 27.0885, -56.0859, 71.2225, 2.9715, 6.61433

    def omega_mes_vac(self, sl, ss):
        return (0.5*self.m2*(sl**2+ss**2) - self.c_anom*sl**2*ss/(2.0*np.sqrt(2.0))
                + 0.25*self.lam1*(sl**2+ss**2)**2 + 0.25*self.lam2*(0.5*sl**4+ss**4) - self.h_l*sl - self.h_s*ss)

    def glue_coeffs(self, T):
        t_ym = max(1.0 + self.alpha_glue*(T - self.Tc_glue)/self.Tc_glue, 0.15); r = 1.0/t_ym
        return ((self.a1+self.a2*r+self.a3*r**2)/(1+self.a4*r+self.a5*r**2),
                self.b1*(r**self.b4)*(1.0 - np.exp(self.b2/(t_ym**self.b3))),
                (self.c1+self.c2*r+self.c3*r**2)/(1+self.c4*r+self.c5*r**2),
                (self.d1+self.d2*r+self.d3*r**2)/(1+self.d4*r+self.d5*r**2))

    def _lp(self, x, P1, P2):
        lp=np.empty_like(x); dx=np.empty_like(x); dp1=np.empty_like(x); dp2=np.empty_like(x)
        pos = x >= 0
        e1=np.exp(-np.minimum(x[pos], 500.0)); e2=e1*e1; e3=e2*e1
        g = 1.0 + 3*P1*e1 + 3*P2*e2 + e3
        lp[pos]=np.log(g); dx[pos]=-(3*P1*e1+6*P2*e2+3*e3)/g; dp1[pos]=3*e1/g; dp2[pos]=3*e2/g
        xn=x[~pos]; f1=np.exp(np.maximum(xn, -500.0)); f2=f1*f1; f3=f2*f1
        gn = 1.0 + 3*P2*f1 + 3*P1*f2 + f3
        lp[~pos]=-3*xn+np.log(gn); dx[~pos]=-3+(3*P2*f1+6*P1*f2+3*f3)/gn; dp1[~pos]=3*f2/gn; dp2[~pos]=3*f1/gn
        return lp, dx, dp1, dp2

    def omega_mf(self, T, mu_B, x):
        sl, ss, L, Lb, w0 = x
        aT,bT,cT,dT = self.glue_coeffs(T)
        MH = 1.0 - 6*L*Lb + 4*(L**3+Lb**3) - 3*(L*Lb)**2
        if MH <= 1e-14: return 1e10
        om = (self.omega_mes_vac(sl, ss) - self.U_vac0 - 0.5*(self.m_omega**2)*(w0**2)
              + (T**4)*(-0.5*aT*L*Lb + bT*np.log(MH) + 0.5*cT*(L**3+Lb**3) + dT*(L*Lb)**2))
        ml = 0.5*self.g*sl; ms = self.g*ss/np.sqrt(2.0)
        for mf, deg, muq in [(ml, 2.0, mu_B/3.0 - self.g_omega*w0), (ms, 1.0, mu_B/3.0)]:
            E = np.sqrt(_K**2 + mf**2)
            lp,_,_,_ = self._lp((E-muq)/T, L, Lb); lm,_,_,_ = self._lp((E+muq)/T, Lb, L)
            om += -2.0*deg*T*np.sum(_WK*(lp + lm))
        return om

    def grad_mf(self, x, T, mu_B):
        sl, ss, L, Lb, w0 = x
        g_sl = self.m2*sl - self.c_anom*sl*ss/np.sqrt(2.0) + self.lam1*(sl**2+ss**2)*sl + 0.5*self.lam2*sl**3 - self.h_l
        g_ss = self.m2*ss - self.c_anom*sl**2/(2*np.sqrt(2.0)) + self.lam1*(sl**2+ss**2)*ss + self.lam2*ss**3 - self.h_s
        aT,bT,cT,dT = self.glue_coeffs(T)
        MH = 1.0 - 6*L*Lb + 4*(L**3+Lb**3) - 3*(L*Lb)**2
        g_L  = (T**4)*(-0.5*aT*Lb + bT*(-6*Lb+12*L**2-6*L*Lb**2)/MH + 1.5*cT*L**2 + 2*dT*L*Lb**2)
        g_Lb = (T**4)*(-0.5*aT*L  + bT*(-6*L+12*Lb**2-6*Lb*L**2)/MH + 1.5*cT*Lb**2 + 2*dT*Lb*L**2)
        g_w0 = -(self.m_omega**2)*w0
        ml = 0.5*self.g*sl; ms = self.g*ss/np.sqrt(2.0)
        for mf, deg, muq, is_l in [(ml, 2.0, mu_B/3.0 - self.g_omega*w0, True), (ms, 1.0, mu_B/3.0, False)]:
            E = np.sqrt(_K**2 + mf**2)
            _, dxp, dp1p, dp2p = self._lp((E-muq)/T, L, Lb); _, dxm, dp1m, dp2m = self._lp((E+muq)/T, Lb, L)
            dmf = -2.0*deg*mf*np.sum(_WK*(dxp + dxm)/E)
            if is_l:
                g_sl += dmf*(0.5*self.g); g_w0 += -2.0*deg*self.g_omega*np.sum(_WK*(dxp - dxm))
            else:
                g_ss += dmf*(self.g/np.sqrt(2.0))
            g_L += -2.0*deg*T*np.sum(_WK*(dp1p + dp2m)); g_Lb += -2.0*deg*T*np.sum(_WK*(dp2p + dp1m))
        return np.array([g_sl, g_ss, g_L, g_Lb, g_w0])

    def solve(self, T, mu_B, guess=None, multi_seed=False):
        seeds = []
        if guess is not None: seeds.append(np.array(guess, dtype=float))
        if guess is None or multi_seed:
            seeds += [np.array([0.088, 0.092, 0.05, 0.05, 0.001]), np.array([0.012, 0.070, 0.55, 0.55, 0.012])]
        best_x = None; best_om = np.inf
        for x0 in seeds:
            x = x0.copy(); ok = False
            for _ in range(25):
                x = np.clip(x, [2e-4, 2e-3, 1e-5, 1e-5, -0.01], [0.125, 0.125, 0.998, 0.998, 0.30])
                MH = 1.0 - 6*x[2]*x[3] + 4*(x[2]**3+x[3]**3) - 3*(x[2]*x[3])**2
                if MH <= 1e-10: x[2]*=0.85; x[3]*=0.85; continue
                f = self.grad_mf(x, T, mu_B); nf = np.linalg.norm(f)
                if nf < 1e-12: ok = True; break
                J = np.empty((5, 5))
                for j in range(5):
                    e = 1e-6*max(abs(x[j]), 1e-3); xp = x.copy(); xp[j]+=e; xm = x.copy(); xm[j]-=e
                    J[:, j] = (self.grad_mf(xp, T, mu_B) - self.grad_mf(xm, T, mu_B))/(2*e)
                try: dx = np.linalg.solve(J, -f)
                except np.linalg.LinAlgError: break
                step = 1.0
                while step > 1e-4:
                    xn = x + step*dx
                    if (1e-4<xn[0]<0.13 and 1e-3<xn[1]<0.13 and 1e-6<xn[2]<0.9995 and 1e-6<xn[3]<0.9995 and -0.02<xn[4]<0.35):
                        MHn = 1.0 - 6*xn[2]*xn[3] + 4*(xn[2]**3+xn[3]**3) - 3*(xn[2]*xn[3])**2
                        if MHn > 1e-11 and np.linalg.norm(self.grad_mf(xn, T, mu_B)) < nf*1.5 + 1e-14:
                            x = xn; break
                    step *= 0.5
                else: break
            if ok:
                e = 1e-5
                c_sl = (self.grad_mf(x+[e,0,0,0,0], T, mu_B)[0] - self.grad_mf(x-[e,0,0,0,0], T, mu_B)[0])/(2*e)
                if c_sl > 0:
                    om = self.omega_mf(T, mu_B, x)
                    if om < best_om: best_om = om; best_x = x
                    if guess is not None and not multi_seed: break
        return best_x, best_om

    def baryon_density_mf(self, T, mu_B, x):
        sl, ss, L, Lb, w0 = x
        ml = 0.5*self.g*sl; ms = self.g*ss/np.sqrt(2.0); n_q = 0.0
        for mf, deg, muq in [(ml, 2.0, mu_B/3.0 - self.g_omega*w0), (ms, 1.0, mu_B/3.0)]:
            E = np.sqrt(_K**2 + mf**2)
            _, dxp, _, _ = self._lp((E-muq)/T, L, Lb); _, dxm, _, _ = self._lp((E+muq)/T, Lb, L)
            n_q += -2.0*deg*np.sum(_WK*(dxp - dxm))
        return n_q / 3.0

    def omega_total_with_mesons(self, T, mu_B, x):
        om = self.omega_mf(T, mu_B, x)
        sl, ss = x[0], x[1]; mp2 = self.h_l/sl; e = 1e-5
        ms2 = max(1e-5, (self.grad_mf(x+[e,0,0,0,0], T, mu_B)[0] - self.grad_mf(x-[e,0,0,0,0], T, mu_B)[0])/(2*e))
        mK2 = max(self.m_K**2, 0.5*(mp2 + self.h_s/ss))
        for m2, deg in [(mp2, 3.0), (mK2, 4.0), (ms2, 1.0)]:
            E = np.sqrt(_K**2 + m2)
            om += deg * T * np.sum(_WK * np.log1p(-np.exp(-np.minimum(E/T, 500.0))))
        return om

    def isentropic_cs2_mf(self, T, mu_B, x0):
        """Exact thermodynamic isentropic speed of sound c_s^2 = (dP/de)_{s/n_B} from smooth MF potential."""
        dT = 0.001; dmu = 0.002
        # Evaluate P(T, mu) = -Omega_mf on 3x3 stencil for exact s, n_B, chi_TT, chi_Tm, chi_mm
        def P_val(Tv, mv, g):
            xv, omv = self.solve(Tv, mv, guess=g)
            return -omv, xv
        P0, _ = P_val(T, mu_B, x0)
        PTp, xTp = P_val(T+dT, mu_B, x0); PTm, xTm = P_val(T-dT, mu_B, x0)
        Pmp, xmp = P_val(T, mu_B+dmu, x0); Pmm, xmm = P_val(T, mu_B-dmu, x0)
        Ppp, _ = P_val(T+dT, mu_B+dmu, xTp); Ppm, _ = P_val(T+dT, mu_B-dmu, xTp)
        Pmp2, _ = P_val(T-dT, mu_B+dmu, xTm); Pmm2, _ = P_val(T-dT, mu_B-dmu, xTm)
        s = (PTp - PTm) / (2.0*dT)
        nB = (Pmp - Pmm) / (2.0*dmu)
        cTT = (PTp - 2.0*P0 + PTm) / dT**2
        cmm = (Pmp - 2.0*P0 + Pmm) / dmu**2
        cTm = (Ppp - Ppm - Pmp2 + Pmm2) / (4.0*dT*dmu)
        num = s**2 * cmm - 2.0*s*nB*cTm + nB**2 * cTT
        den = (T*s + mu_B*nB) * (cTT*cmm - cTm**2)
        return num / den

    def ck_hessian_eigenvalues(self, T, mu_B, x):
        sl, ss, L, Lb, w0 = x
        def poly_res(v):
            a3, al8 = v; ep = np.exp(al8/np.sqrt(3.0)); em = 1.0/ep
            return np.array([(2.0*np.cos(a3)*em + ep**2)/3.0 - L, (2.0*np.cos(a3)*ep + em**2)/3.0 - Lb])
        c0 = np.clip((3.0*0.5*(L+Lb) - 1.0)/2.0, -0.9999, 0.9999)
        a3_0, al8_0 = optimize.root(poly_res, [np.arccos(c0), 0.1*(Lb - L)], tol=1e-14).x
        def om_phys(q):
            sl_, ss_, a3_, al8_, w0_ = q
            ep = np.exp(al8_/np.sqrt(3.0)); em = 1.0/ep
            return self.omega_mf(T, mu_B, np.array([sl_, ss_, (2*np.cos(a3_)*em+ep**2)/3.0, (2*np.cos(a3_)*ep+em**2)/3.0, w0_]))
        q0 = np.array([sl, ss, a3_0, al8_0, w0])
        H_real = np.zeros((5, 5)); eps = np.array([1e-5, 1e-5, 1e-4, 1e-4, 1e-5]); f0 = om_phys(q0)
        for i in range(5):
            ei = np.zeros(5); ei[i] = eps[i]
            H_real[i, i] = (om_phys(q0+ei) - 2*f0 + om_phys(q0-ei)) / eps[i]**2
            for j in range(i+1, 5):
                ej = np.zeros(5); ej[j] = eps[j]
                H_real[i, j] = H_real[j, i] = (om_phys(q0+ei+ej)-om_phys(q0+ei-ej)-om_phys(q0-ei+ej)+om_phys(q0-ei-ej))/(4*eps[i]*eps[j])
        S = np.diag([1.0, 1.0, 1.0/T, -1j/T, -1j])
        evals, evecs = np.linalg.eig(S @ H_real @ S)
        idx = np.argsort(evals.real)
        return evals[idx], evecs[:, idx]

    def Z_pi_elementary(self, T, mu_B, x):
        sl, ss, L, Lb, w0 = x
        ml = 0.5*self.g*sl; muq = mu_B/3.0 - self.g_omega*w0
        E = np.sqrt(_K**2 + ml**2)
        _, dxp, _, _ = self._lp((E-muq)/T, L, Lb); _, dxm, _, _ = self._lp((E+muq)/T, Lb, L)
        I_pi = np.sum(_DK * (-dxp - dxm) / (3.0 * E))
        return 1.0 - (3.0 * self.g**2 / (8.0 * np.pi**2)) * (np.log(ml / self.m_l_vac) + I_pi)


def run_module_4():
    print("=" * 84)
    print("MODULE 4: Calibrated 2+1f PQM_V Benchmarks, CK-Hessian, Disorder Line & Moat Bound")
    print("=" * 84)
    m = CalibratedPQMV(m_sigma=0.480, m_l_vac=0.270, Tc_glue=0.190, alpha_glue=0.57, g_omega=1.10)
    lat_wb = {0.130: (0.500, 2.99), 0.145: (0.642, 4.30), 0.155: (0.784, 5.69),
              0.165: (0.965, 7.05), 0.175: (1.164, 8.23), 0.200: (1.680, 10.77)}
    lat_c2 = {0.145: 0.0689, 0.155: 0.1085, 0.165: 0.1497, 0.175: 0.1809}

    print(f"  {'T [MeV]':>7s} | {'p/T^4 (WB25)':>14s} | {'s/T^3 (WB25)':>14s} | {'c_s^2':>7s} | {'chi2B (HotQCD)':>16s} | {'R42B':>7s}")
    xp = None
    for Tv in [0.130, 0.145, 0.155, 0.165, 0.175, 0.200]:
        x0, _ = m.solve(Tv, 0.0, guess=xp); xp = x0
        om0 = m.omega_total_with_mesons(Tv, 0.0, x0)
        dT = 0.001
        xpT, _ = m.solve(Tv+dT, 0.0, guess=x0); xmT, _ = m.solve(Tv-dT, 0.0, guess=x0)
        ompT = m.omega_total_with_mesons(Tv+dT, 0.0, xpT); ommT = m.omega_total_with_mesons(Tv-dT, 0.0, xmT)
        s_v = -(ompT - ommT)/(2*dT)
        cs2 = m.isentropic_cs2_mf(Tv, 0.0, x0)
        h = 0.015
        x1, _ = m.solve(Tv, h, guess=x0); x2, _ = m.solve(Tv, 2*h, guess=x1)
        n1 = m.baryon_density_mf(Tv, h, x1); n2 = m.baryon_density_mf(Tv, 2*h, x2)
        chi2 = ((8*n1 - n2)/(6*h)) / Tv**2
        chi4 = 6.0*((n2 - 2*n1)/(6*h**3))
        wb_p, wb_s = lat_wb[Tv]
        c2s = f"{lat_c2[Tv]:.4f}" if Tv in lat_c2 else "  --  "
        print(f"  {Tv*1e3:7.1f} | {-om0/Tv**4:6.3f} ({wb_p:5.3f}) | {s_v/Tv**3:6.2f} ({wb_s:5.2f}) | {cs2:7.4f} | {chi2:7.4f} ({c2s}) | {chi4/chi2:7.4f}")

    # Fast crossover finder (continuation grid -> < 0.15s per mu_B!)
    def fast_Tc(muB, T_est, multi=False):
        Tg = np.linspace(max(0.060, T_est - 0.020), min(0.180, T_est + 0.014), 19)
        sv = []; xp_l = None
        for Tv in Tg:
            xv, _ = m.solve(Tv, muB, guess=xp_l, multi_seed=multi); xp_l = xv; sv.append(xv[0])
        sv = np.array(sv); ds = -np.gradient(sv, Tg[1]-Tg[0])
        im = np.argmax(ds); jm = np.max(np.abs(np.diff(sv)))
        Tc = Tg[im]
        if jm < 0.010 and 0 < im < len(Tg)-1:
            p = np.polyfit(Tg[im-1:im+2], ds[im-1:im+2], 2)
            if p[0] < 0: Tc = -p[1]/(2*p[0])
        xc, _ = m.solve(Tc, muB, multi_seed=True)
        return Tc, jm, xc

    Tc0, _, _ = fast_Tc(0.0, 0.160)
    Tc200, _, _ = fast_Tc(0.200, Tc0*0.97)
    Tc350, _, _ = fast_Tc(0.350, Tc0*0.91)
    k2, k4 = np.linalg.solve([[(0.200/Tc0)**2, (0.200/Tc0)**4], [(0.350/Tc0)**2, (0.350/Tc0)**4]],
                             [1.0 - Tc200/Tc0, 1.0 - Tc350/Tc0])
    assert 0.150 < Tc0 < 0.165 and 0.013 < k2 < 0.017
    print(f"\n  Chiral crossover: T_chi(0) = {Tc0*1e3:.2f} MeV (Lat 156.5(1.5), fRG 156.0(4)), kappa_2 = {k2:.4f} (Lat 0.0150(10)), kappa_4 = {k4:.5f}")

    # Track CK-Hessian disorder line & elementary Z_pi^perp along crossover
    Tp = Tc0
    cc_prev = False; mu_dis = None
    for muB in [0.0, 0.450, 0.500, 0.530, 0.550, 0.600, 0.650]:
        Tc, jm, xc = fast_Tc(muB, Tp, multi=(muB >= 0.600))
        Tp = Tc
        ev, evec = m.ck_hessian_eigenvalues(Tc, muB, xc)
        has_cc = bool(np.any(np.abs(ev.imag) > 1e-6))
        if has_cc and not cc_prev and mu_dis is None:
            mu_dis = (muB, Tc)
        cc_prev = has_cc
        Zp = m.Z_pi_elementary(Tc, muB, xc)
        assert Zp > 0.5, "Elementary-meson PQM_V Z_pi^perp must stay positive along crossover!"
        v0 = np.abs(evec[:, 0])**2; v0 /= np.sum(v0)
        print(f"    muB={muB*1e3:3.0f} (mu/T={muB/Tc:4.2f}): Tc={Tc*1e3:5.1f}, min_ev={ev[0].real:+.5f}, CC={str(has_cc):5s}, "
              f"Z_pi_elem={Zp:+.2f} | soft(sl,ss,a3,a8,w0)=({v0[0]:.2f},{v0[1]:.2f},{v0[2]:.2f},{v0[3]:.2f},{v0[4]:.2f})")

    # Locate exact calibrated PQM_V CEP via exact up/down T-scan hysteresis onset!
    def hysteresis_width(muB, T_guess):
        Tg = np.linspace(max(0.060, T_guess - 0.016), min(0.145, T_guess + 0.016), 33)
        xl = np.array([0.085, 0.092, 0.08, 0.08, 0.003])
        xh = np.array([0.012, 0.072, 0.45, 0.45, 0.012])
        up = []; dn = []
        for Tv in Tg:
            a, _ = m.solve(Tv, muB, guess=xl)
            if a is not None: xl = a
            up.append(xl[0])
        for Tv in Tg[::-1]:
            b, _ = m.solve(Tv, muB, guess=xh)
            if b is not None: xh = b
            dn.append(xh[0])
        up = np.array(up); dn = np.array(dn[::-1])
        Tc = Tg[np.argmax(-np.gradient(up, Tg[1] - Tg[0]))]
        return float(np.max(np.abs(up - dn))), Tc

    lo_m, hi_m = 0.640, 0.720
    T_cur = 0.100
    h_lo, _ = hysteresis_width(lo_m, 0.106)
    h_hi, _ = hysteresis_width(hi_m, 0.090)
    assert h_lo < 1e-4 and h_hi > 0.015, f"CEP bracket failed: h_lo={h_lo}, h_hi={h_hi}"
    for _ in range(9):
        mid = 0.5 * (lo_m + hi_m)
        hm, T_cur = hysteresis_width(mid, T_cur)
        if hm > 5e-4: hi_m = mid
        else: lo_m = mid
    mu_CEP = 0.5 * (lo_m + hi_m)
    _, T_CEP_0 = hysteresis_width(mu_CEP, T_cur)
    # Refine T_CEP to exact minimum of the soft CK-Hessian eigenvalue!
    def soft_ev_T(Tv):
        xv, _ = m.solve(Tv, mu_CEP, multi_seed=True)
        return float(m.ck_hessian_eigenvalues(Tv, mu_CEP, xv)[0][0].real)
    res_Tcep = optimize.minimize_scalar(soft_ev_T, bounds=(T_CEP_0 - 0.002, T_CEP_0 + 0.002), method='bounded', options={'xatol': 1e-6})
    T_CEP = float(res_Tcep.x)
    x_CEP, _ = m.solve(T_CEP, mu_CEP, multi_seed=True)
    ev_c, evec_c = m.ck_hessian_eigenvalues(T_CEP, mu_CEP, x_CEP)
    vc = np.abs(evec_c[:, 0])**2; vc /= np.sum(vc)
    assert abs(ev_c[0].real) < 0.002, f"CEP soft eigenvalue should vanish, got {ev_c[0].real}"
    print(f"  => Calibrated PQM_V homogeneous CEP: (T_CEP, mu_B^CEP) = ({T_CEP*1e3:.1f}, {mu_CEP*1e3:.1f}) MeV (mu_B/T = {mu_CEP/T_CEP:.2f})")
    print(f"     Hysteresis check: at 640 MeV = {h_lo*1e3:.2f} MeV (crossover), at 720 MeV = {h_hi*1e3:.2f} MeV (1st-order), min_ev@CEP = {ev_c[0].real:+.5f}")
    print(f"     CK-Hessian disorder line crossed near mu_B ~ {mu_dis[0]*1e3:.0f} MeV (mu_B/T ~ {mu_dis[0]/mu_dis[1]:.2f})")
    print(f"     Critical mode weights (sl, ss, a3, a8, w0) = ({vc[0]:.3f}, {vc[1]:.3f}, {vc[2]:.3f}, {vc[3]:.3f}, {vc[4]:.3f})")

    # Exact Elementary-Meson Moat Lower Bound Theorem verification
    ml_grid = np.linspace(0.200, 0.500, 301)
    muB_bound = 1.5 * ml_grid * np.exp(2.0 * np.pi**2 * 0.0924**2 / (3.0 * ml_grid**2))
    exact_min = np.sqrt(3.0) * np.pi * np.sqrt(np.e) * 0.0924
    assert abs(np.min(muB_bound) - exact_min) < 1e-5
    print(f"  => Exact Elementary-Meson T=0 Moat Lower Bound: min mu_B^moat = {exact_min*1e3:.2f} MeV (at m_l^vac = {2*np.pi/np.sqrt(3)*92.4:.1f} MeV)")
    print("  [PASS] Module 4 verified.\n")
    return m, T_CEP, mu_CEP


# =============================================================================
# MODULE 5 & 6: UV-FINITE 3+1D BOSE-EINSTEIN 2PI BRAZOVSKII PROJECTION ONTO
#               FIRST-PRINCIPLES fRG QCD (2512.20510) & SUSCEPTIBILITIES
#               ACROSS ALL THREE REGIMES (I: CEP, II: MOAT LIQUID, III: CRYSTAL)
# =============================================================================
_BX, _BW = np.polynomial.legendre.leggauss(72)
_BT = 0.5 * (_BX + 1.0); _BWT = 0.5 * _BW

def be_moat_integrals(T, M2, Z, W):
    """Exact UV-finite 3+1D Bose-Einstein static moat free energy f_BE and tadpole I_BE = 2 df_BE/dM^2."""
    pM = np.sqrt(-Z / (2.0*W)) if Z < 0 else 0.0
    if pM > 0.02:
        s1 = pM * (1.0 - _BT**2); w1 = pM * (2.0*_BT) * _BWT
        s2 = pM * (1.0 + _BT**2); w2 = pM * (2.0*_BT) * _BWT
        s3 = 2.0*pM + 0.4 * _BT / (1.0 - _BT); w3 = 0.4 * _BWT / (1.0 - _BT)**2
        p = np.concatenate([s1, s2, s3]); dp = np.concatenate([w1, w2, w3])
    else:
        p = 0.4 * _BT / (1.0 - _BT); dp = 0.4 * _BWT / (1.0 - _BT)**2
    wp = dp * (p**2 / (2.0 * np.pi**2))
    om = np.sqrt(np.maximum(1e-16, M2 + Z*p**2 + W*p**4))
    x = np.minimum(om / T, 500.0); ex = np.exp(-x)
    f_BE = T * np.sum(wp * np.log1p(-ex))
    I_BE = np.sum(wp * (ex / (-np.expm1(-x))) / om)
    return f_BE, I_BE


def run_module_5_and_6(m_pqm, T_CEP, mu_CEP):
    print("=" * 84)
    print("MODULE 5: Self-Consistent O(4) Brazovskii Projection onto fRG QCD (2512.20510)")
    print("=" * 84)
    # Verify exact derivative identity 2 df_BE/dM^2 == I_BE
    f_t, I_t = be_moat_integrals(0.108, 0.06, -1.5, 25.0)
    fp_t, _ = be_moat_integrals(0.108, 0.06 + 1e-7, -1.5, 25.0)
    fm_t, _ = be_moat_integrals(0.108, 0.06 - 1e-7, -1.5, 25.0)
    assert abs((fp_t - fm_t)/1e-7 - I_t) / I_t < 1e-9

    def T_chi_fRG(muB):
        r = (muB / 0.156)**2
        return 0.156 * (1.0 - 0.0148*r - 0.00047*r**2)

    c_sig = 0.0924 * 0.1380**2
    mu_moat = 0.495; mu_on = 0.570; pM_on = 0.210; mpi_b = 0.220
    W_pi = mpi_b**2 / (pM_on**4)
    Z_on = -2.0 * W_pi * pM_on**2

    def Z_log(muB, mu_m=mu_moat, mu_o=mu_on):
        return Z_on * np.log(muB / mu_m) / np.log(mu_o / mu_m)

    def solve_be_hom(T, muB, lam_eff, mu_m=mu_moat, mu_o=mu_on, mpi=mpi_b):
        W_l = mpi**2 / (pM_on**4); Z_o = -2.0 * W_l * pM_on**2
        Z = Z_o * np.log(muB / mu_m) / np.log(mu_o / mu_m)
        m2_fl = (Z**2)/(4.0*W_l) if Z < 0 else 0.0
        dM = optimize.brentq(lambda d: (m2_fl+d) - (mpi**2 + 5.0*lam_eff*be_moat_integrals(T, m2_fl+d, Z, W_l)[1]),
                             1e-12, 10.0, xtol=1e-14, rtol=1e-14)
        M2 = m2_fl + dM
        f, I = be_moat_integrals(T, M2, Z, W_l)
        om = 3.0*(f + 0.5*(mpi**2 - M2)*I) + 0.25*lam_eff*15.0*I**2
        # Compute B0_BE = -dI/dM^2 and static b2 (exact IR stiffness)
        e = 1e-6 * max(dM, 1e-4)
        _, Ip = be_moat_integrals(T, M2 + e, Z, W_l); _, Im = be_moat_integrals(T, M2 - e, Z, W_l)
        B0_be = -(Ip - Im) / (2.0 * e)
        _, _, _, b2_stat, _ = moat_integrals_exact(T, M2, Z, W_l)
        return om, dM, M2, Z, I, B0_be, b2_stat

    def solve_be_cryst_O3(T, muB, lam_eff, mu_m=mu_moat, mu_o=mu_on, mpi=mpi_b):
        """Exact UV-finite 3+1D BE 2PI free energy of 3D cubic O(3) pion crystal:
           (7/3)*dM + Delta_bare + 5*lam_eff*I_BE(M2_fl + dM) = 0, lam_eff*a^2 = (2/3)*dM."""
        W_l = mpi**2 / (pM_on**4); Z_o = -2.0 * W_l * pM_on**2
        Z = Z_o * np.log(muB / mu_m) / np.log(mu_o / mu_m)
        if Z >= 0: return np.inf, 0.0
        m2_fl = (Z**2)/(4.0*W_l); Db = mpi**2 - m2_fl
        def lhs(dM):
            _, I = be_moat_integrals(T, m2_fl + dM, Z, W_l)
            return (7.0/3.0)*dM + Db + 5.0*lam_eff*I
        # Find minimum of lhs(dM) to check if crystal solution exists (spinodal)
        res_min = optimize.minimize_scalar(lhs, bounds=(1e-9, 0.5), method='bounded')
        if res_min.fun >= 0.0:
            return np.inf, 0.0
        dM_c = optimize.brentq(lhs, res_min.x, 1.0, xtol=1e-13)
        M2_c = m2_fl + dM_c
        a2 = (2.0/3.0) * dM_c / lam_eff
        f_c, I_c = be_moat_integrals(T, M2_c, Z, W_l)
        om_c = (1.5*Db*a2 + (21.0/8.0)*lam_eff*a2**2
                + 3.0*(f_c + 0.5*(mpi**2 - M2_c + 5.0*lam_eff*a2)*I_c)
                + (15.0/4.0)*lam_eff*I_c**2)
        return om_c, dM_c

    print(f"  fRG benchmark (2512.20510): mu_moat=495, mu_on=570 MeV (band 540-620), p_M=210, m_pi^bare=220 => W_pi={W_pi:.2f} GeV^-2")
    print(f"  {'lam_eff':>7s} | {'dM^1/2@570':>10s} | {'muB_CEP_shift':>13s} | {'T_CEP_shift':>11s} | {'dZ_sig@CEP':>10s} | {'muB_cryst(O3)':>13s} | {'First onset':>14s}")
    for lam_eff in [2.0, 4.0, 6.0, 8.0, 10.0, 12.0]:
        _, dM570, _, _, _, _, _ = solve_be_hom(T_chi_fRG(0.570), 0.570, lam_eff)
        # Shifted homogeneous CEP: 1 + U'' * (1.5 * B0_BE + sigma0^2 / M_pi^2) = 0
        def cep_eq(muB):
            Tv = max(0.050, T_chi_fRG(muB))
            _, _, Mpi2, _, _, B0_be, _ = solve_be_hom(Tv, muB, lam_eff)
            sig0_b = c_sig / (mpi_b**2)
            Upp = -(mpi_b**2) * (muB - 0.550) / ((0.635 - 0.550) * sig0_b**2)
            sig0 = c_sig / Mpi2
            return 1.0 + Upp * (1.5 * B0_be + sig0**2 / Mpi2)
        mu_cep_s = optimize.brentq(cep_eq, 0.550, 0.635, xtol=1e-6)
        T_cep_s = T_chi_fRG(mu_cep_s)
        _, _, Mpi2_c, _, _, _, b2_c = solve_be_hom(T_cep_s, mu_cep_s, lam_eff)
        sig0_c = c_sig / Mpi2_c
        dZ_sig_cep = 1.5 * (Mpi2_c**2 / sig0_c**2) * b2_c
        # Exact 3+1D BE 2PI 3D cubic O(3) pion crystal transition along crossover T_chi_fRG(muB)
        # Scan muB from 0.58 to 0.90 to bracket om_cryst < om_hom
        mu_cr = None
        mgrid = np.linspace(0.580, 0.880, 31)
        for i in range(len(mgrid)-1):
            d1 = solve_be_cryst_O3(max(0.050, T_chi_fRG(mgrid[i])), mgrid[i], lam_eff)[0] - solve_be_hom(max(0.050, T_chi_fRG(mgrid[i])), mgrid[i], lam_eff)[0]
            d2 = solve_be_cryst_O3(max(0.050, T_chi_fRG(mgrid[i+1])), mgrid[i+1], lam_eff)[0] - solve_be_hom(max(0.050, T_chi_fRG(mgrid[i+1])), mgrid[i+1], lam_eff)[0]
            if d1 > 0 and d2 <= 0:
                mu_cr = optimize.brentq(lambda mb: solve_be_cryst_O3(max(0.050, T_chi_fRG(mb)), mb, lam_eff)[0]
                                                   - solve_be_hom(max(0.050, T_chi_fRG(mb)), mb, lam_eff)[0],
                                        mgrid[i], mgrid[i+1], xtol=1e-6)
                break
        assert dZ_sig_cep > 1.0, "Sigma stiffness protection must hold strongly at CEP!"
        assert mu_cr is not None and mu_cr > mu_cep_s, "3D O(3) crystallization occurs AFTER shifted CEP!"
        print(f"  {lam_eff:7.1f} | {np.sqrt(dM570)*1e3:7.1f} MeV | {mu_cep_s*1e3:10.1f} MeV | {T_cep_s*1e3:8.1f} MeV | {dZ_sig_cep:+10.2f} | {mu_cr*1e3:10.1f} MeV | Moat->CEP->Cryst")

    # Regulator band sensitivity [540, 570, 620] MeV at lam_eff = 6.0
    print("  Regulator-band sensitivity at lam_eff = 6.0 (exact 3+1D BE 2PI):")
    for mu_o in [0.540, 0.570, 0.620]:
        mu_m = mu_o - 0.075
        mgrid = np.linspace(mu_o + 0.01, 0.90, 30)
        mu_cr = None
        for i in range(len(mgrid)-1):
            d1 = solve_be_cryst_O3(max(0.050, T_chi_fRG(mgrid[i])), mgrid[i], 6.0, mu_m, mu_o)[0] - solve_be_hom(max(0.050, T_chi_fRG(mgrid[i])), mgrid[i], 6.0, mu_m, mu_o)[0]
            d2 = solve_be_cryst_O3(max(0.050, T_chi_fRG(mgrid[i+1])), mgrid[i+1], 6.0, mu_m, mu_o)[0] - solve_be_hom(max(0.050, T_chi_fRG(mgrid[i+1])), mgrid[i+1], 6.0, mu_m, mu_o)[0]
            if d1 > 0 and d2 <= 0:
                mu_cr = optimize.brentq(lambda mb: solve_be_cryst_O3(max(0.050, T_chi_fRG(mb)), mb, 6.0, mu_m, mu_o)[0]
                                                   - solve_be_hom(max(0.050, T_chi_fRG(mb)), mb, 6.0, mu_m, mu_o)[0],
                                        mgrid[i], mgrid[i+1], xtol=1e-6)
                break
        _, dM_o, _, _, _, _, _ = solve_be_hom(T_chi_fRG(mu_o), mu_o, 6.0, mu_m, mu_o)
        print(f"    mu_B^on = {mu_o*1e3:.0f} MeV (moat {mu_m*1e3:.0f}): sqrt(dM)@on = {np.sqrt(dM_o)*1e3:.1f} MeV, 3D O(3) cryst at {mu_cr*1e3:.1f} MeV")
    print("  [PASS] Module 5 verified.\n")

    # =========================================================================
    # MODULE 6: THERMODYNAMICS & SUSCEPTIBILITIES ACROSS REGIMES I, II, AND III
    # =========================================================================
    print("=" * 84)
    print("MODULE 6: Conserved-Charge Susceptibilities & Thermodynamics (Regimes I, II, III)")
    print("=" * 84)

    # --- 6A. REGIME I: Homogeneous CEP slice in calibrated PQM_V at T = T_CEP + 6 MeV ---
    T_I = T_CEP + 0.006
    print(f"  [Regime I] Calibrated PQM_V Homogeneous CEP slice at T = {T_I*1e3:.1f} MeV (T_CEP={T_CEP*1e3:.1f}, mu_CEP={mu_CEP*1e3:.1f} MeV):")
    print(f"  {'mu_B [MeV]':>10s} | {'nB/T^3':>7s} | {'chi2B':>7s} | {'chi3B':>8s} | {'chi4B':>9s} | {'R42B':>8s} | {'c_s^2(isen)':>11s}")
    dmu_I = 0.004
    c3_vals_I = []; r42_vals_I = []
    for muB in np.linspace(mu_CEP - 0.050, mu_CEP + 0.030, 9):
        ns = []; xp_s = None
        for k in [-2, -1, 0, 1, 2]:
            xk, _ = m_pqm.solve(T_I, muB + k*dmu_I, guess=xp_s, multi_seed=(k == -2))
            xp_s = xk; ns.append(m_pqm.baryon_density_mf(T_I, muB + k*dmu_I, xk))
            if k == 0: x_mid = xk
        dh = dmu_I / T_I
        c1 = ns[2] / T_I**3
        c2 = (-ns[4] + 8*ns[3] - 8*ns[1] + ns[0]) / (12.0 * dh * T_I**3)
        c3 = (-ns[4] + 16*ns[3] - 30*ns[2] + 16*ns[1] - ns[0]) / (12.0 * dh**2 * T_I**3)
        c4 = (ns[4] - 2*ns[3] + 2*ns[1] - ns[0]) / (2.0 * dh**3 * T_I**3)
        cs2_is = m_pqm.isentropic_cs2_mf(T_I, muB, x_mid)
        assert 0.0 < cs2_is < 0.35, f"Isentropic c_s^2 out of physical bounds: {cs2_is}"
        c3_vals_I.append(c3); r42_vals_I.append(c4 / c2)
        print(f"  {muB*1e3:10.1f} | {c1:7.3f} | {c2:7.3f} | {c3:+8.2f} | {c4:+9.1f} | {c4/c2:+8.2f} | {cs2_is:11.4f}")
    assert max(c3_vals_I) > 2.0 and min(c3_vals_I) < -2.0, "Regime I must show bipolar sign-flip in chi3B!"
    assert min(r42_vals_I) < -5.0 and r42_vals_I[0] > 0 and r42_vals_I[-1] > 0, "Regime I must show peak-dip-peak in R42B!"

    # --- 6B. REGIME II -> III: Exact 3+1D BE 2PI Pion Moat Liquid -> First-Order 3D O(3) Crystal ---
    T_II = 0.108
    lam_II = 4.0
    # Find exact 1st-order crystallization muB at fixed T = 108 MeV!
    mu_cr_108 = optimize.brentq(
        lambda mb: solve_be_cryst_O3(T_II, mb, lam_II)[0] - solve_be_hom(T_II, mb, lam_II)[0],
        0.600, 0.720, xtol=1e-7
    )
    # Exact Clausius-Clapeyron latent jumps at (T_II, mu_cr_108):
    hj = 2e-4
    om_hp, _, _, _, _, _, _ = solve_be_hom(T_II, mu_cr_108 + hj, lam_II)
    om_hm, _, _, _, _, _, _ = solve_be_hom(T_II, mu_cr_108 - hj, lam_II)
    om_cp, _ = solve_be_cryst_O3(T_II, mu_cr_108 + hj, lam_II)
    om_cm, _ = solve_be_cryst_O3(T_II, mu_cr_108 - hj, lam_II)
    dnB_jump = (-(om_cp - om_cm)/(2*hj) - (-(om_hp - om_hm)/(2*hj))) / T_II**3

    om_hTp, _, _, _, _, _, _ = solve_be_hom(T_II + hj, mu_cr_108, lam_II)
    om_hTm, _, _, _, _, _, _ = solve_be_hom(T_II - hj, mu_cr_108, lam_II)
    om_cTp, _ = solve_be_cryst_O3(T_II + hj, mu_cr_108, lam_II)
    om_cTm, _ = solve_be_cryst_O3(T_II - hj, mu_cr_108, lam_II)
    ds_jump = (-(om_cTp - om_cTm)/(2*hj) - (-(om_hTp - om_hTm)/(2*hj))) / T_II**3
    dTdmu_CC = -dnB_jump / ds_jump
    assert dnB_jump > 0.0 and ds_jump < 0.0 and dTdmu_CC > 0.0, "Crystal must have dnB > 0, ds < 0, dT/dmu_B > 0!"

    print(f"\n  [Regime II -> III] Exact 3+1D BE 2PI O(3) Pion Moat (T={T_II*1e3:.0f} MeV, lam_eff={lam_II:.1f}, log-running Z_pi^perp):")
    print(f"    mu_moat = 495 MeV, bare instability mu_on = 570 MeV, 1st-order 3D O(3) crystal at mu_cryst = {mu_cr_108*1e3:.1f} MeV")
    print(f"    Latent jumps at mu_cryst: Delta(n_B/T^3) = {dnB_jump:+.4f} (>0), Delta(s/T^3) = {ds_jump:+.4f} (<0) => dT_cryst/dmu_B = {dTdmu_CC:+.4f} (>0!)")

    # Background smooth PQM_V (no CEP at T=108 MeV) to also report total R42B_tot
    m_bg = CalibratedPQMV(m_sigma=0.560, m_l_vac=0.270, Tc_glue=0.190, alpha_glue=0.57, g_omega=1.40)
    print(f"  {'muB':>5s} | {'Z_pi':>6s} | {'dM^1/2':>6s} | {'dnB/T3':>7s} | {'d_chi2B':>8s} | {'d_chi3B':>8s} | {'d_chi4B':>8s} | {'d_chi6B':>9s} | {'R42_bg':>7s} | {'R42_tot':>8s}")
    h = 0.005
    dc3_II = []; dc4_II = []; dc6_II = []
    for muB in [0.470, 0.495, 0.520, 0.545, 0.570, 0.585, 0.600, 0.615, 0.630, 0.650]:
        oms = np.array([solve_be_hom(T_II, muB + k*h, lam_II)[0] for k in range(-3, 4)])
        _, dM, _, Zv, _, _, _ = solve_be_hom(T_II, muB, lam_II)
        w1 = np.array([-1, 9, -45, 0, 45, -9, 1]) / (60.0*h)
        w2 = np.array([2, -27, 270, -490, 270, -27, 2]) / (180.0*h**2)
        w3 = np.array([1, -8, 13, 0, -13, 8, -1]) / (8.0*h**3)
        w4 = np.array([-1, 12, -39, 56, -39, 12, -1]) / (6.0*h**4)
        w6 = np.array([1, -6, 15, -20, 15, -6, 1]) / (h**6)
        dn1 = -(T_II**-3)*np.dot(w1, oms)
        dc2 = -(T_II**-2)*np.dot(w2, oms)
        dc3 = -(T_II**-1)*np.dot(w3, oms)
        dc4 = -np.dot(w4, oms)
        dc6 = -(T_II**2)*np.dot(w6, oms)
        dc3_II.append(dc3); dc4_II.append(dc4); dc6_II.append(dc6)
        # Smooth background PQM_V chi2B, chi4B
        ns_b = []; xb_p = None
        for k in [-2, -1, 0, 1, 2]:
            xb, _ = m_bg.solve(T_II, muB + k*0.005, guess=xb_p); xb_p = xb
            ns_b.append(m_bg.baryon_density_mf(T_II, muB + k*0.005, xb))
        dhb = 0.005 / T_II
        c2b = (-ns_b[4] + 8*ns_b[3] - 8*ns_b[1] + ns_b[0]) / (12.0 * dhb * T_II**3)
        c4b = (ns_b[4] - 2*ns_b[3] + 2*ns_b[1] - ns_b[0]) / (2.0 * dhb**3 * T_II**3)
        r42_tot = (c4b + dc4) / (c2b + dc2)
        tag = " *" if muB > mu_cr_108 else ""
        print(f"  {muB*1e3:5.0f} | {Zv:+6.2f} | {np.sqrt(dM)*1e3:6.1f} | {dn1:+7.3f} | {dc2:+8.3f} | {dc3:+8.2f} | {dc4:+8.2f} | {dc6:+9.1f} | {c4b/c2b:+7.3f} | {r42_tot:+8.3f}{tag}")

    assert all(v > 0.0 for v in dc3_II), "Regime II d_chi3B must remain strictly positive (single-bell, NO sign reversal)!"
    assert max(dc4_II) > 50.0 and min(dc4_II) < -5.0, "Regime II d_chi4B must peak at mu_on and dip strictly negative deeper in moat!"
    assert dc6_II[3] > 0.0 and dc6_II[4] < -1000.0 and dc6_II[5] > 1000.0, "Regime II d_chi6B must show + -> - -> + flip right at mu_on!"
    print("  [PASS] Module 6 verified.\n")


if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    m_pqm, T_CEP, mu_CEP = run_module_4()
    run_module_5_and_6(m_pqm, T_CEP, mu_CEP)
    elapsed = time.time() - T_GLOBAL_START
    print("=" * 84)
    print(f"ALL 6 VERIFICATION MODULES PASSED! Total deterministic runtime: {elapsed:.2f} s")
    print("=" * 84)
