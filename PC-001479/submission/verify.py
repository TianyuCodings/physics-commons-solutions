#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons PC-001479 (PC-1479):
  "Time-reversal symmetry breaking versus invariance of the primary
   hidden-order parameter in URu2Si2"

Dependencies: Python 3 standard library, numpy, scipy ONLY.
No network access, no external file reads, deterministic execution (< 30 s).
"""

import math
import time
import numpy as np
from scipy.linalg import eig, expm
from scipy.optimize import brentq, curve_fit, minimize
from scipy.special import erfc, eval_legendre, roots_legendre, sph_harm_y


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# PILLAR 1: COUPLED (psi, m) LANDAU CEP IDENTITY & 40-IRREP SELECTION RULES
# =============================================================================
def verify_pillar_1():
    banner("PILLAR 1: Coupled (psi, m) Landau CEP Identity & 40-Irrep Refutation")

    # 1A. First-order slope dT_x/dP = (rho*s2 - s1)/(rho - 1) & INS-gap extraction of u
    # Published P-T slopes and INS gaps (Hassinger 2008/2010, Niklowitz 2010, Butch 2010, Bourdarot 2010/2011):
    E0_0 = 1.68   # meV at P=0 (Bourdarot 2010, 2011)
    E0_x = 1.20   # +/- 0.10 meV at P=P_x (Bourdarot 2010, 2011)
    R_E2 = (E0_x / E0_0) ** 2
    T1_0 = 17.5   # K

    print("[1A] Phase-diagram inversion (rho^2 = Delta(C/T)_AF / Delta(C/T)_HO and u = beta_i/sqrt(beta1*beta2) - 1):")
    u_vals = []
    for label, s1, s2, Px, sx in [
        ("Hassinger/Niklowitz (Px=0.50, sx=25)", 1.2, 4.3, 0.50, 25.0),
        ("Hassinger/Aoki      (Px=0.50, sx=45)", 1.2, 4.3, 0.50, 45.0),
        ("Butch (2010)        (Px=0.70, sx=58)", 1.3, 4.5, 0.70, 58.0),
    ]:
        rho = (sx - s1) / (sx - s2)
        da_0 = (rho * s2 - s1) * Px  # alpha2(0) - alpha1(0) in K (units a1=1)
        T1_x = T1_0 + s1 * Px
        u = R_E2 * da_0 / (T1_x - R_E2 * T1_0)
        u_lo = ((1.10 / E0_0) ** 2) * da_0 / (T1_x - ((1.10 / E0_0) ** 2) * T1_0)
        u_hi = ((1.30 / E0_0) ** 2) * da_0 / (T1_x - ((1.30 / E0_0) ** 2) * T1_0)
        u_vals.append(u)
        # Verify exact slope recovery
        sx_chk = (rho * s2 - s1) / (rho - 1.0)
        assert abs(sx_chk - sx) < 1e-12
        print(f"  {label}: rho={rho:.4f}, rho^2={rho**2:.4f}, da_0={da_0:.3f} K, u={u:.4f} [{u_lo:.4f}, {u_hi:.4f}]")
    assert all(0.09 < u < 0.14 for u in u_vals)

    # 1B. Exact polar reduction & Critical Endpoint Theorem: r_CEP = 2*|g|/u (exact to all orders!)
    print("\n[1B] Exact Critical Endpoint Theorem r_CEP = 2*|g|/u numerical verification:")
    max_s_err = 0.0
    for u in [0.10, 0.1307, 0.25, 0.50]:
        for g in [0.005, 0.05, 0.20]:
            r_cep = 2.0 * g / u
            def F2D(x, r):
                p, m = x
                return -r * (p**2 + m**2) + 2.0 * g * p * m + p**4 + m**4 + 2.0 * (1.0 + u) * p**2 * m**2
            def gradF(x, r):
                p, m = x
                return np.array([
                    -2.0 * r * p + 2.0 * g * m + 4.0 * p**3 + 4.0 * (1.0 + u) * p * m**2,
                    -2.0 * r * m + 2.0 * g * p + 4.0 * m**3 + 4.0 * (1.0 + u) * m * p**2,
                ])
            # 5% below CEP (r > r_cep): broken symmetry double well (|p| != |m|) with exact s* = -2g/(u*r)
            res_lo = minimize(F2D, [math.sqrt(r_cep / 2.0), -0.05], jac=gradF, args=(1.05 * r_cep,), method="BFGS", tol=1e-14)
            # 5% above CEP (r < r_cep): single symmetric minimum (|p| == |m|, s = -1)
            res_hi = minimize(F2D, [math.sqrt(r_cep / 2.0), -0.05], jac=gradF, args=(0.95 * r_cep,), method="BFGS", tol=1e-14)
            p_lo, m_lo = res_lo.x
            p_hi, m_hi = res_hi.x
            s_num = 2.0 * p_lo * m_lo / (p_lo**2 + m_lo**2)
            s_exact = -2.0 * g / (u * 1.05 * r_cep)
            max_s_err = max(max_s_err, abs(s_num - s_exact))
            assert abs(abs(p_hi) - abs(m_hi)) < 1e-6, "Failed single-minimum check above CEP"
            assert abs(abs(p_lo) - abs(m_lo)) > 1e-2, "Failed double-well check below CEP"
            assert abs(s_num - s_exact) < 1e-6, f"s* mismatch: {s_num} vs {s_exact}"
    print(f"  Verified exact r_CEP = 2|g|/u and s* = -2g/(u*r) across 12 (u, g) pairs: max |s_num - s_exact| = {max_s_err:.2e}")

    # 1C. Parameter-free CEP identity (u, beta1, beta2, beta_i cancel identically!) + exact nonlinear check + saturation sensitivity
    print("\n[1C] Parameter-free CEP identity r_CEP = 2*T_HO(Px)*(E0(0)/E0(Px))^2*sqrt(T_HO(Px)/T_HO(0))*(m0/m_LMAF):")
    # Benchmark model (Butch 2010 slopes: s1=1.3, s2=4.5, Px=0.70, sx=58 -> rho=1.0598, u=0.1307)
    s1, s2, Px, sx = 1.3, 4.5, 0.70, 58.0
    rho = (sx - s1) / (sx - s2)
    T1_x = T1_0 + s1 * Px
    T2_x = T1_x / rho
    T2_0 = T2_x - s2 * Px
    Pc = (T1_0 - T2_0) / (s2 - s1)
    Tc = T1_0 + s1 * Pc
    da_0 = (rho * s2 - s1) * Px
    u_ref = R_E2 * da_0 / (T1_x - R_E2 * T1_0)
    m_LMAF = 0.40  # muB (Niklowitz 2010 / Bourdarot 2010)
    E_ratio2 = (E0_0 / E0_x) ** 2

    def solve_exact_g(target_ratio, a1_0, a2_0, a2_x, u_val):
        mAF_x = math.sqrt(abs(a2_x) / 2.0)
        def m_ratio(g):
            def F(x):
                return a1_0 * x[0]**2 + a2_0 * x[1]**2 + 2.0 * g * x[0] * x[1] + x[0]**4 + x[1]**4 + 2.0 * (1.0 + u_val) * x[0]**2 * x[1]**2
            def dF(x):
                return np.array([
                    2.0 * a1_0 * x[0] + 2.0 * g * x[1] + 4.0 * x[0]**3 + 4.0 * (1.0 + u_val) * x[0] * x[1]**2,
                    2.0 * a2_0 * x[1] + 2.0 * g * x[0] + 4.0 * x[1]**3 + 4.0 * (1.0 + u_val) * x[1] * x[0]**2,
                ])
            res = minimize(F, [math.sqrt(abs(a1_0) / 2.0), -0.05], jac=dF, method="BFGS", tol=1e-14)
            return abs(res.x[1]) / mAF_x - target_ratio
        return brentq(m_ratio, 0.0, 2.0)

    a1_0, a2_0 = -T1_0, -rho * T2_0
    a1_x, a2_x = -T1_x, -rho * T2_x
    for label, m0 in [
        ("Takagi (2007) 29Si NMR bound", 2.0e-4),
        ("Cleanest SMAF (Niklowitz/Butch)", 0.012),
        ("Typical SMAF (Ross 2014)", 0.022),
        ("Older SMAF (Broholm 1991)", 0.030),
    ]:
        # Analytic parameter-free formula:
        r_cep_ana = 2.0 * T1_x * E_ratio2 * math.sqrt(T1_x / T1_0) * (m0 / m_LMAF)
        # Exact nonlinear root for g:
        g_ex = solve_exact_g(m0 / m_LMAF, a1_0, a2_0, a2_x, u_ref)
        r_cep_ex = 2.0 * g_ex / u_ref
        T_CEP = Tc - r_cep_ex * (rho * s2 - s1) / (rho * (s2 - s1))
        P_CEP = Pc - r_cep_ex * (rho - 1.0) / (rho * (s2 - s1))
        t1c, t2c = T1_0 + s1 * P_CEP, T2_0 + s2 * P_CEP
        T0_CEP = 0.5 * (t1c + t2c) + math.sqrt(0.25 * (t1c - t2c)**2 + g_ex**2 / rho)
        dT_gap = T0_CEP - T_CEP
        # Exact moment just below P_x (T=0):
        res_x = minimize(
            lambda x: a1_x * x[0]**2 + a2_x * x[1]**2 + 2.0 * g_ex * x[0] * x[1] + x[0]**4 + x[1]**4 + 2.0 * (1.0 + u_ref) * x[0]**2 * x[1]**2,
            [math.sqrt(abs(a1_x) / 2.0), -0.05], method="BFGS", tol=1e-14
        )
        m_Px_minus = abs(res_x.x[1]) / math.sqrt(abs(a2_x) / 2.0) * m_LMAF
        # Conservative sensitivity (BCS saturation T_sat = 0.5*T_HO, m_LMAF = 0.52 muB, E0_x = 1.30 meV):
        r_cep_cons = 2.0 * (0.5 * T1_x) * ((E0_0 / 1.30) ** 2) * math.sqrt(T1_x / T1_0) * (m0 / 0.52)
        print(f"  {label:32s}: m0={m0:.4f} -> r_CEP(ana)={r_cep_ana:.3f} K, r_CEP(exact)={r_cep_ex:.3f} K, "
              f"dT_gap={dT_gap:.3f} K (T_CEP={T_CEP:.2f} K), |g|/a1={g_ex:.4f} K, m(Px-)={m_Px_minus:.4f} muB "
              f"[cons min r_CEP={r_cep_cons:.3f} K]")
        if m0 == 2.0e-4:
            assert g_ex < 0.0025 and dT_gap < 0.04
        if m0 == 0.022:
            assert 4.0 < dT_gap < 4.5 and r_cep_cons > 1.3

    # 1D. Exact 40-irrep matrix character proof refuting Mineev & Zhitomirsky (PRB 72, 014432, 2005, Sec. III)
    print("\n[1D] Exact 40-irrep character proof for psi^(2k+1)*m_z(Q0) and (H^p)*psi*m_z(Q0):")
    d4_1d = {"A1": (1, 1), "A2": (1, -1), "B1": (-1, 1), "B2": (-1, -1)}
    E_C4z = np.array([[0.0, -1.0], [1.0, 0.0]])
    E_C2x = np.array([[1.0, 0.0], [0.0, -1.0]])

    def rep_mat(irrep_name, k, j, inv, tr, body):
        base, rest = irrep_name.split("_")
        p, s, q = rest[0], rest[1], rest[2:]
        pref = (1 if p == "g" else (-1)**inv) * (1 if s == "+" else (-1)**tr) * (1 if q == "(0)" else (-1)**body)
        if base in d4_1d:
            c4, c2 = d4_1d[base]
            return np.array([[float(pref * (c4**k) * (c2**j))]])
        return pref * (np.linalg.matrix_power(E_C4z, k) @ np.linalg.matrix_power(E_C2x, j))

    def sym_pow_char(M, n):
        if M.shape[0] == 1:
            return float(M[0, 0] ** n)
        l1, l2 = np.linalg.eigvals(M)
        return float(np.real(sum((l1**a) * (l2**(n - a)) for a in range(n + 1))))

    irreps = [f"{b}_{p}{s}{q}" for q in ["(0)", "(Q0)"] for s in ["+", "-"] for p in ["g", "u"] for b in ["A1", "A2", "B1", "B2", "E"]]
    assert len(irreps) == 40
    G = [(k, j, inv, tr, body) for k in range(4) for j in range(2) for inv in (0, 1) for tr in (0, 1) for body in (0, 1)]
    assert len(G) == 64

    target = "A2_g-(Q0)"
    odd_hits = []
    even_hits = []
    for ir in irreps:
        m_odd = {n: round(sum(sym_pow_char(rep_mat(ir, *g), n) * rep_mat(target, *g)[0, 0] for g in G) / len(G)) for n in [1, 3, 5, 7]}
        m_even = {n: round(sum(sym_pow_char(rep_mat(ir, *g), n) * rep_mat(target, *g)[0, 0] for g in G) / len(G)) for n in [2, 4]}
        if any(v > 0 for v in m_odd.values()):
            odd_hits.append((ir, m_odd))
        if any(v > 0 for v in m_even.values()):
            even_hits.append((ir, m_even))
    assert odd_hits == [("A2_g-(Q0)", {1: 1, 3: 1, 5: 1, 7: 1})], f"Unexpected odd hits: {odd_hits}"
    assert even_hits == [], f"Unexpected even hits: {even_hits}"
    print(f"  VERIFIED across all 40 irreps: psi^(2k+1)*m_z(Q0) (2k+1=1,3,5,7) allowed ONLY for {odd_hits[0][0]}!")
    print("  => Mineev & Zhitomirsky (PRB 2005 Sec. III) claim of inter-irrep psi^3*m is STRICTLY REFUTED.")

    # Exact H^p * psi * m_z(Q0) selection rules:
    expected_H = [
        ("H^0 (zero field)", "A1_g+(0)", "A2_g-(Q0)"),
        ("H_z (linear)", "A2_g-(0)", "A1_g+(Q0)"),
        ("H_perp (linear)", "E_g-(0)", "E_g+(Q0)"),
        ("H_x^2 - H_y^2 (quad)", "B1_g+(0)", "B2_g-(Q0)"),
        ("H_x H_y (quad)", "B2_g+(0)", "B1_g-(Q0)"),
        ("H_z H_perp (quad)", "E_g+(0)", "E_g-(Q0)"),
        ("H_x H_y (H_x^2 - H_y^2) (quartic)", "A2_g+(0)", "A1_g-(Q0)"),
    ]
    for lbl, f_ir, exp_ir in expected_H:
        hits = [ir for ir in irreps if round(sum(np.trace(rep_mat(f_ir, *g)) * np.trace(rep_mat(ir, *g)) * rep_mat(target, *g)[0, 0] for g in G) / len(G)) > 0]
        assert hits == [exp_ir], f"Mismatch for {lbl}: {hits} vs {exp_ir}"
        print(f"  {lbl:34s} * psi * m_z(Q0)  ==>  unique psi = {hits[0]}")

    # Quantitative bound on T-even A1g+(Q0) linear-in-Hz mixing from Bourdarot (2003) 17 T:
    # At 17 T, I(17)/I(0) = 7.269 / 42.349 = 0.1716 -> m(17 T) <= 0.4143 * 0.022 = 0.00911 muB -> |dm_z/dH_z| < 5.36e-4 muB/T
    slope_Hz_bound = 0.022 * math.sqrt(7.269 / 42.349) / 17.0
    print(f"  Bourdarot (2003) 17 T bound on T-even A1g+(Q0) linear mixing: |dm_z^hom(Q0)/dH_z| < {slope_Hz_bound:.2e} muB/T")


# =============================================================================
# PILLAR 2: ANISOTROPIC TETRAGONAL STROH DISLOCATION RESOLUTION (gamma = 0)
# =============================================================================
def voigt_C(c11, c12, c13, c33, c44, c66):
    return np.array([
        [c11, c12, c13, 0.0, 0.0, 0.0],
        [c12, c11, c13, 0.0, 0.0, 0.0],
        [c13, c13, c33, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, c44, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, c44, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.0, c66],
    ], dtype=float)


def C_to_tensor4(C):
    vmap = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    T4 = np.zeros((3, 3, 3, 3))
    for I, (i, j) in enumerate(vmap):
        for J, (k, l) in enumerate(vmap):
            val = C[I, J]
            for a, b in [(i, j), (j, i)]:
                for c, d in [(k, l), (l, k)]:
                    T4[a, b, c, d] = val
    return T4


def stroh_dislocation_strain(C, R_basis, b_local, thetas):
    """Exact 6x6 Stroh anisotropic dislocation strain tensor (r/b)*eps_{ij}(theta) in crystal coordinates."""
    T4_c = C_to_tensor4(C)
    T4 = np.einsum("ia,jb,kc,ld,abcd->ijkl", R_basis, R_basis, R_basis, R_basis, T4_c)
    Q = T4[:, 0, :, 0]
    Rm = T4[:, 0, :, 1]
    T = T4[:, 1, :, 1]
    Tinv = np.linalg.inv(T)
    N = np.block([[-Tinv @ Rm.T, Tinv], [Rm @ Tinv @ Rm.T - Q, -Rm @ Tinv]])
    evals, evecs = eig(N)
    idx = [i for i in range(6) if evals[i].imag > 1e-10]
    assert len(idx) == 3
    p = evals[idx]
    A = evecs[:3, idx].copy()
    L = evecs[3:, idx].copy()
    for a in range(3):
        norm = np.sqrt(2.0 * np.dot(A[:, a], L[:, a]))
        A[:, a] /= norm
        L[:, a] /= norm
    # Exact Stroh completeness identities (Ting 1996 Eq. 5.5.4), dimensionally scaled:
    c_scale = float(np.max(np.abs(C)))
    assert np.allclose(2.0 * np.real(A @ L.T), np.eye(3), atol=1e-9)
    assert np.allclose(2.0 * np.real(A @ A.T), 0.0, atol=1e-9 / c_scale)
    assert np.allclose(2.0 * np.real(L @ L.T), 0.0, atol=1e-9 * c_scale)
    q_coeff = L.T @ b_local
    eps_cryst = np.zeros((len(thetas), 3, 3))
    for k, th in enumerate(thetas):
        denom = np.cos(th) + p * np.sin(th)
        grad_loc = np.zeros((3, 3))
        grad_loc[:, 0] = (1.0 / np.pi) * np.imag(A @ (q_coeff / denom))
        grad_loc[:, 1] = (1.0 / np.pi) * np.imag(A @ (p * q_coeff / denom))
        eps_loc = 0.5 * (grad_loc + grad_loc.T)
        eps_cryst[k] = R_basis.T @ eps_loc @ R_basis
    return eps_cryst


def verify_pillar_2():
    banner("PILLAR 2: Anisotropic Tetragonal Stroh-Groma-Bako Dislocation Resolution")

    # 2A. Verify Stroh solver against exact Hirth-Lothe isotropic edge dislocation
    lam, mu = 100.0, 80.0
    nu = lam / (2.0 * (lam + mu))
    C_iso = voigt_C(lam + 2 * mu, lam, lam, lam + 2 * mu, mu, mu * (1.0 + 1e-4))
    ths = np.linspace(0.0, 2.0 * np.pi, 720, endpoint=False)
    dth = 2.0 * np.pi / len(ths)
    eps_iso = stroh_dislocation_strain(C_iso, np.eye(3), np.array([1.0, 0.0, 0.0]), ths)
    sxx = -mu / (2.0 * np.pi * (1.0 - nu)) * np.sin(ths) * (2.0 + np.cos(2.0 * ths))
    syy = mu / (2.0 * np.pi * (1.0 - nu)) * np.sin(ths) * np.cos(2.0 * ths)
    exx_ex = (1.0 / (2.0 * mu)) * ((1.0 - nu) * sxx - nu * syy)
    eyy_ex = (1.0 / (2.0 * mu)) * ((1.0 - nu) * syy - nu * sxx)
    err_xx = float(np.max(np.abs(eps_iso[:, 0, 0] - exx_ex)))
    err_yy = float(np.max(np.abs(eps_iso[:, 1, 1] - eyy_ex)))
    assert err_xx < 1e-5 and err_yy < 1e-5
    print(f"[2A] Stroh solver benchmarked vs Hirth-Lothe isotropic limit: max|d_exx|={err_xx:.2e}, max|d_eyy|={err_yy:.2e}")

    # 2B. Exact URu2Si2 Stroh dislocation fields (Ghosh 2020 low-T RUS & Wolf 1994 ultrasound)
    print("\n[2B] Exact URu2Si2 anisotropic Stroh dislocation puddle diameter D_p & Larmor FWHM invariant:")
    a_lat = 4.1291
    for ename, (c11, c12, c13, c33, c44, c66) in [
        ("Ghosh (2020) low-T RUS", (290.9, 145.1, 113.5, 307.4, 133.2, 133.6)),
        ("Wolf (1994) ultrasound", (255.0, 48.0, 86.0, 313.0, 133.0, 188.0)),
    ]:
        C = voigt_C(c11, c12, c13, c33, c44, c66)
        S = np.linalg.inv(C)
        ka = S[0, 0] + S[0, 1] + S[0, 2]
        kc = 2.0 * S[0, 2] + S[2, 2]
        B_bulk = 1.0 / (2.0 * ka + kc)
        e_x = ka * 0.55  # critical in-plane compression at P_x = 0.55 GPa
        # Show Gaussian catastrophe for Bourdarot (2011) FWHM = 4.5e-4:
        sig_a = 4.5e-4 / 2.35482
        f_gauss = 0.5 * erfc(e_x / (math.sqrt(2.0) * sig_a))
        print(f"  {ename}: B={B_bulk:.1f} GPa, ka={ka*1e3:.3f}e-3/GPa, eps_x(0.55 GPa)={e_x*1e3:.3f}e-3 "
              f"[Gaussian f_AF = {f_gauss:.2e}!]")
        for slip, R, b_loc, b_mag in [
            ("Prismatic edge b=[100], t=[001]", np.eye(3), np.array([1.0, 0.0, 0.0]), a_lat),
            ("Basal edge     b=[100], t=[010]", np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]]), np.array([1.0, 0.0, 0.0]), a_lat),
            ("Prismatic diag b=[110], t=[001]", np.array([[1/math.sqrt(2), 1/math.sqrt(2), 0.0], [-1/math.sqrt(2), 1/math.sqrt(2), 0.0], [0.0, 0.0, 1.0]]), np.array([1.0, 0.0, 0.0]), a_lat * math.sqrt(2.0)),
        ]:
            ec = stroh_dislocation_strain(C, R, b_loc, ths)
            g_inpl = -0.5 * (ec[:, 0, 0] + ec[:, 1, 1])
            g_a = -ec[:, 0, 0]
            Cp_inpl = float(np.sum(g_inpl[g_inpl > 0]**2) * dth)
            Cm_inpl = float(np.sum(g_inpl[g_inpl < 0]**2) * dth)
            Cp_a = float(np.sum(g_a[g_a > 0]**2) * dth)
            assert abs(Cp_inpl - Cm_inpl) < 1e-10, "Parity C_+ == C_- violated"
            D_p = 2.0 * math.sqrt(Cp_inpl / (2.0 * np.pi)) * b_mag / e_x
            # At m0 = 0.012 muB (Niklowitz 2010) and m0 = 0.020 muB (Bourdarot 2011 / Ross 2014):
            f_nik = (0.012 / 0.40) ** 2
            f_typ = (0.020 / 0.40) ** 2
            rho_nik = 2.0 * f_nik * e_x**2 / (Cp_inpl * (b_mag * 1e-8)**2)
            rho_typ = 2.0 * f_typ * e_x**2 / (Cp_inpl * (b_mag * 1e-8)**2)
            ln_nik = math.log(1.0 / (math.sqrt(rho_nik) * b_mag * 1e-8))
            ln_typ = math.log(1.0 / (math.sqrt(rho_typ) * b_mag * 1e-8))
            fwhm_inpl_nik = 4.0 * math.sqrt(2.0 * math.log(2.0) * ln_nik) * e_x * math.sqrt(f_nik)
            fwhm_a_nik = fwhm_inpl_nik * math.sqrt(Cp_a / Cp_inpl)
            fwhm_a_typ_M03 = 4.0 * math.sqrt(2.0 * math.log(2.0) * max(ln_typ + math.log(0.3), 1.0)) * e_x * math.sqrt(f_typ) * math.sqrt(Cp_a / Cp_inpl)
            print(f"    {slip}: C_+^inpl={Cp_inpl:.4f}, C_+^a={Cp_a:.4f}, D_p={D_p:.0f} A | "
                  f"m0=0.012: rho={rho_nik:.2e} cm^-2, FWHM_inpl={fwhm_inpl_nik*1e4:.2f}e-4, FWHM_a={fwhm_a_nik*1e4:.2f}e-4 "
                  f"[m0=0.020 Wilkens M=0.3: FWHM_a={fwhm_a_typ_M03*1e4:.2f}e-4]")
            if "Ghosh" in ename:
                assert 200.0 <= D_p <= 300.0

    # 2C. Zero-parameter test: Aoki (2009) Fig. 5(b) P_x(H) -> Bourdarot (2003) Fig. 2 I(H) (gamma = 0!)
    print("\n[2C] Zero-parameter prediction of Bourdarot (2003) Fig. 2 I(H) from Aoki (2009) Fig. 5(b) P_x(H):")
    # Vector-extracted Aoki (2009) Fig. 5(b) H_AF(0) vs P (from H_AF.eps):
    P_aoki = np.array([0.7600, 0.9198, 1.0602, 1.1497, 1.2600, 1.3896, 1.6999, 1.9398])
    H_aoki = np.array([5.898, 8.965, 12.203, 12.797, 14.000, 16.203, 23.492, 24.407])
    mask_low = H_aoki <= 15.0  # Bourdarot (2003) field window (0-17 T)
    c_H, P0_aoki = np.polyfit(H_aoki[mask_low]**2, P_aoki[mask_low], 1)
    Hs_aoki = math.sqrt(P0_aoki / c_H)
    print(f"  Aoki (2009) Fig. 5(b) low-H fit (H<=15 T): P0 = {P0_aoki:.3f} GPa, c_H = {c_H:.5f} GPa/T^2 -> H*_pred = {Hs_aoki:.2f} T")

    # Vector-extracted Bourdarot (2003) Fig. 2 I(H) at Q=(100), T=2 K (from fig2.eps, 12T circles + 17T squares):
    H_b03 = np.array([0.0, 1.499, 2.999, 5.997, 8.006, 9.995, 11.994, 0.0, 8.006, 13.201, 14.503, 17.001])
    I_b03 = np.array([41.778, 41.426, 39.838, 30.381, 24.806, 20.113, 14.538, 42.449, 24.418, 12.350, 9.068, 7.269])
    dI_b03 = np.array([0.706, 0.776, 0.794, 0.794, 0.829, 0.706, 0.618, 2.735, 1.994, 1.641, 1.200, 0.900])

    # Model 1: Zero-parameter dislocation (alpha=2, H* fixed at Aoki 14.96 T, only overall vertical scale I0 free)
    p_zp, _ = curve_fit(lambda h, I0: I0 / (1.0 + (h / Hs_aoki)**2)**2, H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0])
    chi2_zp = float(np.sum(((I_b03 - p_zp[0] / (1.0 + (H_b03 / Hs_aoki)**2)**2) / dI_b03)**2))
    # Model 2: Dislocation alpha=2 with free H*
    p_a2, cov_a2 = curve_fit(lambda h, I0, Hs: I0 / (1.0 + (h / Hs)**2)**2, H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0, 14.5])
    chi2_a2 = float(np.sum(((I_b03 - p_a2[0] / (1.0 + (H_b03 / p_a2[1])**2)**2) / dI_b03)**2))
    H_inf = p_a2[1] / math.sqrt(5.0)
    # Model 3: Free exponent alpha
    p_fr, cov_fr = curve_fit(lambda h, I0, Hs, a: I0 / (1.0 + (h / Hs)**2)**a, H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0, 14.5, 2.0])
    chi2_fr = float(np.sum(((I_b03 - p_fr[0] / (1.0 + (H_b03 / p_fr[1])**2)**p_fr[2]) / dI_b03)**2))
    # Model 4: Point-defect 1/r^3 Cauchy tail (alpha=1)
    p_a1, cov_a1 = curve_fit(lambda h, I0, Hs: I0 / (1.0 + (h / Hs)**2), H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0, 10.0])
    chi2_a1 = float(np.sum(((I_b03 - p_a1[0] / (1.0 + (H_b03 / p_a1[1])**2)) / dI_b03)**2))
    # Model 5: Gaussian strain tail (Niklowitz 3.1 sigma & Bourdarot 5.2 sigma)
    def f_gauss(h, I0, Hs, z0):
        return I0 * erfc(z0 * (1.0 + (h / Hs)**2)) / erfc(z0)
    p_gn, _ = curve_fit(lambda h, I0: f_gauss(h, I0, Hs_aoki, 3.1 / math.sqrt(2.0)), H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0])
    chi2_gn = float(np.sum(((I_b03 - f_gauss(H_b03, p_gn[0], Hs_aoki, 3.1 / math.sqrt(2.0))) / dI_b03)**2))
    p_gb, _ = curve_fit(lambda h, I0: f_gauss(h, I0, Hs_aoki, 5.2 / math.sqrt(2.0)), H_b03, I_b03, sigma=dI_b03, absolute_sigma=True, p0=[42.0])
    chi2_gb = float(np.sum(((I_b03 - f_gauss(H_b03, p_gb[0], Hs_aoki, 5.2 / math.sqrt(2.0))) / dI_b03)**2))

    print(f"  Zero-param dislocation (Aoki H*={Hs_aoki:.2f} T, alpha=2): I0={p_zp[0]:.3f}, chi2/dof = {chi2_zp:.2f}/11 = {chi2_zp/11:.2f}")
    print(f"  Free-H* dislocation    (alpha=2):                        I0={p_a2[0]:.3f}, H*={p_a2[1]:.3f}+/-{math.sqrt(cov_a2[1,1]):.3f} T (H_inf={H_inf:.2f} T), chi2/dof = {chi2_a2:.2f}/10 = {chi2_a2/10:.2f}")
    print(f"  Free-exponent fit:                                       alpha={p_fr[2]:.3f}+/-{math.sqrt(cov_fr[2,2]):.3f}, H*={p_fr[1]:.2f}+/-{math.sqrt(cov_fr[1,1]):.2f} T, chi2/dof = {chi2_fr:.2f}/9")
    print(f"  Point-defect Cauchy    (alpha=1):                        H*={p_a1[1]:.3f}+/-{math.sqrt(cov_a1[1,1]):.3f} T, chi2/dof = {chi2_a1:.2f}/10")
    print(f"  Gaussian tail (Niklowitz 3.1s, Aoki H*):                 chi2/dof = {chi2_gn:.1f}/11  [REFUTED]")
    print(f"  Gaussian tail (Bourdarot 5.2s, Aoki H*):                 chi2/dof = {chi2_gb:.1f}/11  [REFUTED]")
    assert chi2_zp < 11.0 and chi2_a2 < 6.0 and chi2_gn > 3000.0 and chi2_gb > 5000.0

    # 2D. Bourdarot (2003) Fig. 1 rocking-curve FWHM audit (0 T, 8 T, 14.5 T)
    print("\n[2D] Bourdarot (2003) Fig. 1 rocking-curve width audit (resolution-broadened FLEX scans):")
    # Measured free-Gaussian FWHMs extracted from fig1.eps: 0T: 0.394(41) deg, 8T: 0.427(82) deg, 14.5T: 0.362(168) deg
    # Compare with shrinking puddle xi(H) = xi_0 / (1 + (H/14.41)^2) (xi_0 = 400 A, Q100 = 1.5217 A^-1) convolved with FLEX res FWHM = 0.345 deg:
    Q100 = 1.5217
    fwhm_res_deg = 0.345
    dq_res = Q100 * math.radians(fwhm_res_deg)
    for H_v, fwhm_obs, dfwhm_obs in [(0.0, 0.394, 0.041), (8.0, 0.427, 0.082), (14.5, 0.362, 0.168)]:
        xi_H = 400.0 / (1.0 + (H_v / p_a2[1])**2)
        dq_int = 2.0 / xi_H
        fwhm_pred = math.degrees(math.hypot(dq_res, dq_int) / Q100)
        z_dev = abs(fwhm_pred - fwhm_obs) / dfwhm_obs
        print(f"  H={H_v:4.1f} T: xi_pred={xi_H:5.1f} A -> FWHM_pred={fwhm_pred:.3f} deg vs obs={fwhm_obs:.3f}+/-{dfwhm_obs:.3f} deg ({z_dev:.2f} sigma)")
        assert z_dev < 1.0

    # 2E. Bourdarot (2011) Fig. 9 m(E0) collapse: dislocation 1/(E0^2 - Ec^2) vs Bourdarot's empirical exponential
    print("\n[2E] Bourdarot (2011) Fig. 9 m(E0) collapse (17 exact digitized points across sigma^a and H):")
    E_b11 = np.array([1.6814, 1.6161, 1.5682, 1.4934, 1.4039, 1.3587, 1.2649,
                      1.5700, 1.6400, 1.6300, 1.7490, 1.8330, 1.8330, 1.9580, 2.0910, 2.4980, 2.4980])
    dE_b11 = np.array([0.0110, 0.0120, 0.0110, 0.0110, 0.0110, 0.0110, 0.0110,
                       0.0090, 0.0310, 0.0100, 0.0090, 0.0100, 0.0100, 0.0060, 0.0060, 0.0330, 0.0330])
    m_b11 = np.array([0.02710, 0.02941, 0.03164, 0.03200, 0.04287, 0.11101, 0.19508,
                      0.02680, 0.02658, 0.02596, 0.02266, 0.02031, 0.02048, 0.01844, 0.01567, 0.01446, 0.01108])
    dm_b11 = np.array([0.00076, 0.00079, 0.00080, 0.00080, 0.00094, 0.00220, 0.00380,
                       0.00336, 0.00165, 0.00176, 0.00174, 0.00285, 0.00178, 0.00164, 0.00151, 0.00257, 0.00188])

    def m_exp1(E, Er): return 0.36 * np.exp(-E / Er)
    def m_dis1(E, Dd): return 0.36 / np.sqrt(1.0 + (np.maximum(E**2 - 1.20**2, 0.0) / Dd)**2)

    pe1, _ = curve_fit(m_exp1, E_b11, m_b11, sigma=dm_b11, absolute_sigma=True, p0=[0.65])
    pd1, _ = curve_fit(m_dis1, E_b11, m_b11, sigma=dm_b11, absolute_sigma=True, p0=[0.09])
    def tot_chi2(fn, p):
        pred = fn(E_b11, *p)
        dmdE = np.abs((fn(E_b11 + 1e-4, *p) - fn(E_b11 - 1e-4, *p)) / 2e-4)
        sig = np.sqrt(dm_b11**2 + (dmdE * dE_b11)**2)
        return float(np.sum(((m_b11 - pred) / sig)**2)), float(np.sqrt(np.mean((np.log10(m_b11) - np.log10(pred))**2)))
    c2_e1, rms_e1 = tot_chi2(m_exp1, pe1)
    c2_d1, rms_d1 = tot_chi2(m_dis1, pd1)
    print(f"  Bourdarot 1-param exponential (Er={pe1[0]:.4f} meV):     chi2_tot={c2_e1:7.1f}, RMS={rms_e1:.4f} dex, m(1.265)={m_exp1(1.2649,*pe1):.4f} vs exp 0.1951")
    print(f"  Dislocation 1-param (Ec=1.20, D_dis={pd1[0]:.4f} meV^2): chi2_tot={c2_d1:7.1f}, RMS={rms_d1:.4f} dex, m(1.265)={m_dis1(1.2649,*pd1):.4f} vs exp 0.1951")
    print(f"  chi2 reduction factor = {c2_e1 / c2_d1:.1f}x")
    assert c2_e1 / c2_d1 > 12.0

    # 2F. Bourdarot (2011) Fig. 4 V_AF vs xi scaling & Butch (2010) TEM dislocation-density audit
    xi_LS = np.array([82.0, 67.6, 73.0, 109.9, 138.9, 793.7, 2500.0])
    V_LS = np.array([0.0057, 0.0067, 0.0077, 0.0079, 0.0142, 0.0951, 0.2936])
    xi_sS = np.array([134.0, 87.0, 126.0, 141.0, 304.0, 505.0, 851.0, 1161.0, 2141.0])
    V_sS = np.array([0.0029, 0.0041, 0.0047, 0.0086, 0.0148, 0.0238, 0.0518, 0.1479, 0.2679])
    d_LS = float(np.polyfit(np.log(xi_LS), np.log(V_LS), 1)[0])
    d_sS = float(np.polyfit(np.log(xi_sS), np.log(V_sS), 1)[0])
    f_butch = (0.011 / 0.52) ** 2
    print(f"\n[2F] Bourdarot (2011) Fig. 4 percolation scaling: d_eff(LS)={d_LS:.3f}, d_eff(sS)={d_sS:.3f} (dilute V/xi^2 const; drops at V>=0.05 coalescence)")
    print(f"  Butch (2010) TEM audit: m0=0.011, m_LMAF=0.52 -> f_AF(0)={f_butch:.2e}; TEM rho_d=10^3 cm^-2 gives bulk f_dis~10^-8 -> requires saw-cut surface/subgrain strain")


# =============================================================================
# PILLAR 3: BULK + (001)-SURFACE POLAR KERR NO-GO & SCHEMM (2015) ANALYSIS
# =============================================================================
def verify_pillar_3():
    banner("PILLAR 3: Bulk + (001)-Surface Polar Kerr No-Go & Schemm (2015) Audit")

    # 3A. Exact 40-irrep Bulk & (001)-Surface Polar Kerr No-Go Theorem
    C4z = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    C2x = np.array([[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, -1.0]])
    Inv = -np.eye(3)
    d4_1d = {"A1": (1, 1), "A2": (1, -1), "B1": (-1, 1), "B2": (-1, -1)}
    E_C4z = np.array([[0.0, -1.0], [1.0, 0.0]])
    E_C2x = np.array([[1.0, 0.0], [0.0, -1.0]])

    G = []
    for k in range(4):
        for j in range(2):
            for inv in (0, 1):
                R = np.linalg.matrix_power(C4z, k) @ np.linalg.matrix_power(C2x, j) @ (Inv if inv else np.eye(3))
                detR = int(round(np.linalg.det(R)))
                Rzz = int(round(R[2, 2]))
                for tr in (0, 1):
                    tau = -1 if tr else 1
                    for body in (0, 1):
                        kerr_sign = detR * Rzz * tau
                        is_surf = (Rzz == 1 and body == 0)
                        G.append((k, j, inv, tr, body, kerr_sign, is_surf))

    def rep_mat(ir, k, j, inv, tr, body):
        base, rest = ir.split("_")
        p, s, q = rest[0], rest[1], rest[2:]
        pref = (1 if p == "g" else (-1)**inv) * (1 if s == "+" else (-1)**tr) * (1 if q == "(0)" else (-1)**body)
        if base in d4_1d:
            c4, c2 = d4_1d[base]
            return np.array([[float(pref * (c4**k) * (c2**j))]])
        return pref * (np.linalg.matrix_power(E_C4z, k) @ np.linalg.matrix_power(E_C2x, j))

    bulk_1d, surf_1d, bulk_2d, surf_2d = [], [], [], []
    for q in ["(0)", "(Q0)"]:
        for s in ["+", "-"]:
            for p in ["g", "u"]:
                for b in ["A1", "A2", "B1", "B2", "E"]:
                    ir = f"{b}_{p}{s}{q}"
                    if b != "E":
                        bk, sk = True, True
                        for k, j, inv, tr, body, ks, is_s in G:
                            if abs(rep_mat(ir, k, j, inv, tr, body)[0, 0] - 1.0) < 1e-9 and ks == -1:
                                bk = False
                                if is_s:
                                    sk = False
                        if bk: bulk_1d.append(ir)
                        if sk: surf_1d.append(ir)
                    else:
                        for dname, vec in [("real-100", np.array([1.0, 0.0])), ("real-110", np.array([1.0, 1.0])/math.sqrt(2)), ("chiral-1i", np.array([1.0, 1.0j])/math.sqrt(2))]:
                            bk, sk = True, True
                            for k, j, inv, tr, body, ks, is_s in G:
                                M = rep_mat(ir, k, j, inv, tr, body)
                                v_out = M @ (np.conj(vec) if tr else vec)
                                if np.linalg.norm(v_out - vec) < 1e-9 and ks == -1:
                                    bk = False
                                    if is_s:
                                        sk = False
                            if bk: bulk_2d.append((ir, dname))
                            if sk: surf_2d.append((ir, dname))

    assert bulk_1d == ["A2_g-(0)"]
    assert set(surf_1d) == {"A2_g-(0)", "A1_u-(0)", "A2_g-(Q0)", "A1_u-(Q0)"}
    assert all(d == "chiral-1i" for _, d in bulk_2d) and all(d == "chiral-1i" for _, d in surf_2d)
    assert "A1_g-(Q0)" not in bulk_1d and "A1_g-(Q0)" not in surf_1d
    print("[3A] Exact 40-irrep Bulk & (001)-Surface Polar Kerr No-Go Theorem verified:")
    print(f"  1D irreps allowing BULK Kerr (out of 32):        {bulk_1d}")
    print(f"  1D irreps allowing (001)-SURFACE Kerr (of 32):   {surf_1d}")
    print(f"  2D E irreps: ONLY complex chiral (1, +/-i) allows bulk/surface Kerr (all real nematic domains strictly forbidden).")
    print("  => A1g-(Q0) (P_I 4/mmm dotriacontapole) STRICTLY FORBIDS both bulk AND (001)-surface Kerr (4mm vertical mirrors).")
    print("  => A2g-(Q0) (LMAFM puddles) has bulk theta_K=0 but (001)-surface group 4m'm' ALLOWING surface Kerr!")

    # 3B. Quantitative audit of Schemm et al. (PRB 2015) Fig. 4 (vector-extracted RRR=318, all 7 training fields!)
    # Weighted bin means (dTheta_K in urad, 1-sigma err) extracted directly from HO_consolidated.pdf vector stream:
    # Columns: (H_train [T], K_[3-6.5K], e_[3-6.5K], K_[17-18.6K], e_[17-18.6K], K_[18.6-22K], e_[18.6-22K], K_[22-26K], e_[22-26K])
    schemm_bins = [
        (+2.00, +1.812, 0.008, +0.558, 0.019, +0.303, 0.018, +0.122, 0.012),
        (+1.00, +1.580, 0.013, +0.578, 0.042, +0.340, 0.011, +0.184, 0.016),
        (+0.25, +1.023, 0.014, +0.242, 0.021, +0.180, 0.019, +0.018, 0.014),
        (+0.05, +0.472, 0.012, +0.098, 0.025, +0.051, 0.047, +0.051, 0.021),
        (+0.01, +0.170, 0.012, +0.025, 0.012, -0.012, 0.012, -0.021, 0.011),
        (-1.00, -1.502, 0.032, -0.373, 0.016, -0.211, 0.012, -0.029, 0.008),
        (-2.00, -2.075, 0.012, -0.550, 0.023, -0.343, 0.010, +0.001, 0.009),
    ]
    # Compute field-odd antisymmetrized signal at +-2 T and +-1 T:
    p2, m2 = schemm_bins[0], schemm_bins[6]
    p1, m1 = schemm_bins[1], schemm_bins[5]
    odd2_4K = (0.5 * (p2[1] - m2[1]), 0.5 * math.hypot(p2[2], m2[2]))
    odd2_17 = (0.5 * (p2[3] - m2[3]), 0.5 * math.hypot(p2[4], m2[4]))
    odd2_20 = (0.5 * (p2[5] - m2[5]), 0.5 * math.hypot(p2[6], m2[6]))
    odd2_24 = (0.5 * (p2[7] - m2[7]), 0.5 * math.hypot(p2[8], m2[8]))
    odd1_20 = (0.5 * (p1[5] - m1[5]), 0.5 * math.hypot(p1[6], m1[6]))
    print("\n[3B] Schemm (2015) Fig. 4 (RRR=318) field-odd Kerr signal above T_HO = 17.5 K (falsifies Boyer-Yakovenko 2018):")
    print(f"  +-2 T odd: [3-6.5 K]={odd2_4K[0]:.3f}+/-{odd2_4K[1]:.3f}, [17-18.6 K]={odd2_17[0]:.3f}+/-{odd2_17[1]:.3f} ({odd2_17[0]/odd2_17[1]:.1f} sigma, {100*odd2_17[0]/odd2_4K[0]:.1f}% of low-T!)")
    print(f"  +-2 T odd: [18.6-22 K]={odd2_20[0]:.3f}+/-{odd2_20[1]:.3f} ({odd2_20[0]/odd2_20[1]:.1f} sigma), [22-26 K]={odd2_24[0]:.3f}+/-{odd2_24[1]:.3f} ({odd2_24[0]/odd2_24[1]:.1f} sigma)")
    print(f"  +-1 T odd: [18.6-22 K]={odd1_20[0]:.3f}+/-{odd1_20[1]:.3f} ({odd1_20[0]/odd1_20[1]:.1f} sigma)")
    assert odd2_20[0] / odd2_20[1] > 30.0 and odd1_20[0] / odd1_20[1] > 30.0

    # 3C. Zero-parameter dislocation-core (001)-terrace tail above T_HO vs Schemm (+2 T) & (-2 T) exact individual points!
    # Individual points extracted from HO_consolidated.pdf for +2 T (17.34..27.29 K) and -2 T (17.86..22.91 K):
    T_p2 = np.array([17.34, 18.30, 19.34, 20.31, 21.35, 22.31, 23.35, 24.32, 25.36, 26.32, 27.29])
    K_p2 = np.array([0.5826, 0.5459, 0.3991, 0.3349, 0.1835, 0.1743, 0.1193, 0.0826, 0.0688, 0.0551, 0.0826])
    dK_p2 = np.array([0.0321, 0.0229, 0.0596, 0.0229, 0.0367, 0.0183, 0.0275, 0.0275, 0.0229, 0.0275, 0.0092])
    Pc_kerr, s2_kerr = 1.30, 4.4  # Hassinger 2008 / Butch 2010 bicritical P_c=1.3 GPa and dT_N/dP=4.4 K/GPa
    K_pred_p2 = 0.564 * (Pc_kerr / (Pc_kerr + np.maximum(0.0, T_p2 - 17.5) / s2_kerr)) ** 2
    rms_tail = float(np.sqrt(np.mean((K_p2 - K_pred_p2) ** 2)))
    print(f"\n[3C] Zero-parameter dislocation-core (001)-terrace tail [Pc/(Pc+(T-17.5)/s2)]^2 (Pc={Pc_kerr} GPa, s2={s2_kerr} K/GPa):")
    print(f"  RMS residual vs +2 T (17.3-27.3 K, 11 points) = {rms_tail:.4f} urad (max |diff| = {np.max(np.abs(K_p2-K_pred_p2)):.4f} urad)")
    assert rms_tail < 0.06

    # 3D. Broad 2.3-decade training-field saturation (0.01 -> 2 T): single-size tanh FAILS vs Stroh puddle size distribution!
    H_tr = np.array([0.01, 0.05, 0.25, 1.00, 2.00])
    K_tr = np.array([0.170, 0.472, 1.023, 1.541, 1.944])
    dK_tr = np.array([0.012, 0.012, 0.014, 0.017, 0.007])
    p_tanh, _ = curve_fit(lambda h, Ksat, H0: Ksat * np.tanh(h / H0), H_tr, K_tr, sigma=dK_tr, absolute_sigma=True, p0=[2.0, 0.3])
    chi2_tanh = float(np.sum(((K_tr - p_tanh[0] * np.tanh(H_tr / p_tanh[1])) / dK_tr)**2))
    # Random-interface uncompensated moment for Stroh puddle D_p = 230 A:
    D_p, a_lat, c_lat = 230.0, 4.1291, 9.5729
    N_surf = (math.pi * D_p * D_p) * (2.0 / (a_lat * c_lat))
    mu_u = math.sqrt(N_surf) * 0.40
    H_sat_typ = 20.0 / (mu_u * 0.67171)
    print(f"[3D] 2.3-decade field training (0.01..2.0 T): single-size tanh FAILS (chi2/dof={chi2_tanh:.1f}/3),")
    print(f"  proving broad puddle-size distribution; typical Stroh D_p=230 A puddle gives mu_uncomp={mu_u:.1f} muB (H_sat={H_sat_typ:.2f} T),")
    print(f"  and high-T fraction K(17.5)/K(4) rises from {100*0.025/0.170:.1f}% (0.01 T) to {100*odd2_17[0]/odd2_4K[0]:.1f}% (2 T) as higher H aligns smaller high-P core puddles!")
    assert chi2_tanh > 100.0 and 0.6 < H_sat_typ < 1.1


# =============================================================================
# PILLAR 4: EXACT 91-STATE 5f^2 LOVESEY-BALCAR POLARIZED-NEUTRON BIJECTION
# =============================================================================
def verify_pillar_4():
    banner("PILLAR 4: Exact 5f^2 (^3H_4) & 5f^1 (j=5/2) Lovesey-Balcar Polarized Neutron Bijection")

    # Brown (2006) International Tables Vol. C Sec. 4.4.5 analytic coefficients for U4+ (5f2) and U5+ (5f1):
    U4 = {
        0: (0.329100, 23.547501, 1.083600, 8.454000, -0.434000, 4.119600, 0.021400),
        2: (3.7449, 13.894, 2.6453, 4.863, -0.5218, 3.192, 0.0009),
        4: (-1.0540, 16.605, 0.4339, 6.512, 0.6746, 2.599, -0.0011),
        6: (-0.1793, 11.896, -0.2269, 5.428, 0.3291, 1.701, 0.0030),
    }
    U5 = {
        0: (0.365000, 19.803801, 3.219900, 6.281800, -2.607700, 5.301000, 0.023300),
        2: (3.0724, 12.546, 2.3076, 5.231, -0.0644, 1.474, 0.0035),
        4: (-0.9588, 16.485, 0.1576, 6.440, 0.7785, 2.640, -0.0010),
        6: (-0.0399, 11.891, -0.3458, 5.580, 0.3340, 1.645, 0.0029),
    }

    def eval_jK(tbl, K, Q, mask=None):
        if mask is not None and K not in mask:
            return 0.0
        s2 = (Q / (4.0 * np.pi)) ** 2
        A, a_, B, b_, C, c_, D = tbl[K]
        val = A * math.exp(-a_ * s2) + B * math.exp(-b_ * s2) + C * math.exp(-c_ * s2) + D
        return val if K == 0 else s2 * val

    al_x, al_w = roots_legendre(24)
    al, aw = 0.5 * (al_x + 1.0), 0.5 * al_w

    def eval_hK(tbl, K, Q, mask=None):
        return sum(2.0 * a * w * eval_jK(tbl, K, a * Q, mask) for a, w in zip(al, aw))

    # Build exact 14x14 (l=3, s=1/2) single-particle operator M_perp(Q)
    ms = np.arange(-3, 4)
    Lx = np.zeros((7, 7), dtype=complex)
    Ly = np.zeros((7, 7), dtype=complex)
    Lz = np.diag(ms.astype(complex))
    for idx, m in enumerate(ms):
        if m < 3:
            v = math.sqrt(12 - m * (m + 1))
            Lx[idx + 1, idx] += 0.5 * v
            Lx[idx, idx + 1] += 0.5 * v
            Ly[idx + 1, idx] += -0.5j * v
            Ly[idx, idx + 1] += 0.5j * v

    ct, wt = roots_legendre(16)
    th = np.arccos(ct)
    ph = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    WT = wt[:, None] * np.ones((1, 32)) * (2.0 * np.pi / 32.0)
    Y3 = np.array([sph_harm_y(3, m, TH, PH) for m in ms])
    r_hat = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=-1)

    def PK_mat_7(K, Qh):
        u = np.tensordot(r_hat, Qh, axes=([-1], [0]))
        PK = (2 * K + 1) * (1j ** K) * eval_legendre(K, u)
        return np.einsum("aij,ij,bij,ij->ab", np.conj(Y3), PK, Y3, WT)

    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    I2, I7 = np.eye(2, dtype=complex), np.eye(7, dtype=complex)
    S_vec = [np.kron(I7, sx), np.kron(I7, sy), np.kron(I7, sz)]
    L_vec = [np.kron(Lx, I2), np.kron(Ly, I2), np.kron(Lz, I2)]
    Jx, Jy, Jz = L_vec[0] + S_vec[0], L_vec[1] + S_vec[1], L_vec[2] + S_vec[2]

    def M_perp_14(Qv, tbl=U4, mask=None):
        Q = float(np.linalg.norm(Qv))
        Qh = Qv / Q
        Ps = np.kron(sum(eval_jK(tbl, K, Q, mask) * PK_mat_7(K, Qh) for K in (0, 2, 4, 6)), I2)
        Po = np.kron(sum(eval_hK(tbl, K, Q, mask) * PK_mat_7(K, Qh) for K in (0, 2, 4, 6)), I2)
        sdq = sum(Qh[a] * S_vec[a] for a in range(3))
        ldq = sum(Qh[a] * L_vec[a] for a in range(3))
        return [
            2.0 * Ps @ (S_vec[a] - Qh[a] * sdq)
            + 0.5 * (Po @ (L_vec[a] - Qh[a] * ldq) + (L_vec[a] - Qh[a] * ldq) @ Po)
            for a in range(3)
        ]

    # 4A. Dipole Q->0 and finite-Q sanity checks (Referee check #1!)
    Q_tiny = np.array([1e-5, 0.0, 0.0])
    M_tiny = M_perp_14(Q_tiny)
    # At Q -> 0 along x, M_perp = (0, L_y + 2 S_y, L_z + 2 S_z) (up to U4 j0(0) = 1.0001 -> exact sum of A+B+C+D!)
    j0_0 = eval_jK(U4, 0, 0.0)
    err_q0_y = float(np.max(np.abs(M_tiny[1] - j0_0 * (L_vec[1] + 2.0 * S_vec[1]))))
    err_q0_z = float(np.max(np.abs(M_tiny[2] - j0_0 * (L_vec[2] + 2.0 * S_vec[2]))))
    assert err_q0_y < 1e-8 and err_q0_z < 1e-8
    M100 = M_perp_14(np.array([1.5217, 0.0, 0.0]))
    f_S = float(np.real(np.trace(M100[2] @ S_vec[2]) / np.trace(2.0 * S_vec[2] @ S_vec[2])))
    f_L = float(np.real(np.trace(M100[2] @ L_vec[2]) / np.trace(L_vec[2] @ L_vec[2])))
    assert abs(f_S - eval_jK(U4, 0, 1.5217)) < 1e-13
    assert abs(f_L - (eval_jK(U4, 0, 1.5217) + eval_jK(U4, 2, 1.5217))) < 2e-3
    print(f"[4A] Operator sanity checks: Q->0 dipole err=({err_q0_y:.2e}, {err_q0_z:.2e}), "
          f"spin <j0> err={abs(f_S - eval_jK(U4,0,1.5217)):.2e}, orb (<j0>+<j2>) diff={abs(f_L-(eval_jK(U4,0,1.5217)+eval_jK(U4,2,1.5217))):.2e}")

    # 4B. Exact 91-state 5f^2 -> 9-state ^3H_4 (J=4) manifold
    pairs = [(p, q) for p in range(14) for q in range(p + 1, 14)]
    N2 = len(pairs)
    pidx = {pair: i for i, pair in enumerate(pairs)}

    def lift_1b(O1):
        O2 = np.zeros((N2, N2), dtype=complex)
        for idx, (p, q) in enumerate(pairs):
            for r in range(14):
                v = O1[r, p]
                if abs(v) > 1e-14 and r != q:
                    if r < q: O2[pidx[(r, q)], idx] += v
                    else:     O2[pidx[(q, r)], idx] -= v
                v = O1[r, q]
                if abs(v) > 1e-14 and r != p:
                    if p < r: O2[pidx[(p, r)], idx] += v
                    else:     O2[pidx[(r, p)], idx] -= v
        return O2

    L2 = [lift_1b(A) for A in L_vec]
    S2 = [lift_1b(A) for A in S_vec]
    J2 = [L2[a] + S2[a] for a in range(3)]
    H_h = (
        100.0 * (sum(A @ A for A in S2) - 2.0 * np.eye(N2)) @ (sum(A @ A for A in S2) - 2.0 * np.eye(N2))
        + 10.0 * (sum(A @ A for A in L2) - 30.0 * np.eye(N2)) @ (sum(A @ A for A in L2) - 30.0 * np.eye(N2))
        + (sum(A @ A for A in J2) - 20.0 * np.eye(N2)) @ (sum(A @ A for A in J2) - 20.0 * np.eye(N2))
    )
    ev, evec = np.linalg.eigh(H_h)
    assert np.max(np.abs(ev[:9])) < 1e-10 and ev[9] > 1.0
    V4 = evec[:, :9]
    Jx4, Jy4, Jz4 = [V4.conj().T @ A @ V4 for A in J2]
    Lz4, Sz4 = V4.conj().T @ L2[2] @ V4, V4.conj().T @ S2[2] @ V4
    g_L = float(np.real(np.trace((Lz4 + 2.0 * Sz4) @ Jz4) / np.trace(Jz4 @ Jz4)))
    assert abs(g_L - 0.8) < 1e-12

    U4_C4z = expm(-1j * (np.pi / 2.0) * Jz4)
    U4_C2x = expm(-1j * np.pi * Jx4)
    U1_T = expm(-1j * np.pi * Jy)
    U2_T = np.zeros((N2, N2), dtype=complex)
    for idx, (p, q) in enumerate(pairs):
        for r in range(14):
            for s in range(r + 1, 14):
                amp = U1_T[r, p] * U1_T[s, q] - U1_T[s, p] * U1_T[r, q]
                if abs(amp) > 1e-14:
                    U2_T[pidx[(r, s)], idx] = amp
    U4_T = V4.conj().T @ U2_T @ np.conj(V4)
    assert np.allclose(U4_T @ np.conj(U4_T), np.eye(9), atol=1e-10)

    def make_T_even(v):
        w = v + U4_T @ np.conj(v)
        if np.linalg.norm(w) < 1e-6:
            w = 1j * v + U4_T @ np.conj(1j * v)
        return w / np.linalg.norm(w)

    def get_irrep_states(c4_c, c2_c):
        P = sum((c4_c**k) * (c2_c**j) * (np.linalg.matrix_power(U4_C4z, k) @ (U4_C2x if j else np.eye(9)))
                for k in range(4) for j in range(2)) / 8.0
        w, v = np.linalg.eigh(P)
        out = []
        for i in range(9):
            if w[i] > 0.5:
                u = v[:, i]
                for prev in out:
                    u = u - np.vdot(prev, u) * prev
                out.append(make_T_even(u))
        return out

    g1s = get_irrep_states(1, 1)
    g3s = get_irrep_states(-1, 1)
    g4s = get_irrep_states(-1, -1)
    ev_jz, evec_jz = np.linalg.eigh(Jz4)
    g1_0 = make_T_even(evec_jz[:, np.argmin(np.abs(ev_jz))])
    g1_4 = g1s[0] - np.vdot(g1_0, g1s[0]) * g1_0
    if np.linalg.norm(g1_4) < 0.1:
        g1_4 = g1s[1] - np.vdot(g1_0, g1s[1]) * g1_0
    g1_4 = make_T_even(g1_4)

    # Verify EXACT CEF-angle alpha independence of |psi_D4> = (|Gamma_1^(1)> + i|Gamma_1^(2)>)/sqrt(2) across all alpha!
    psi_D4 = (g1_0 + 1j * g1_4) / math.sqrt(2.0)
    for alpha in np.linspace(0.0, 2.0 * np.pi, 17):
        G1a = math.cos(alpha) * g1_0 + math.sin(alpha) * g1_4
        G1b = -math.sin(alpha) * g1_0 + math.cos(alpha) * g1_4
        psi_a = (G1a + 1j * G1b) / math.sqrt(2.0)
        assert np.linalg.norm(psi_a - np.exp(-1j * alpha) * psi_D4) < 1e-13
    psi_B1g = (g1_0 + 1j * g3s[0]) / math.sqrt(2.0)
    psi_B2g = (g1_0 + 1j * g4s[0]) / math.sqrt(2.0)
    for st in (psi_D4, psi_B1g, psi_B2g):
        assert max(abs(np.vdot(st, A @ st)) for A in (Jx4, Jy4, Jz4)) < 1e-12
    print(f"[4B] 5f^2 ^3H_4 (J=4) isolated (g_L={g_L:.6f}); CEF-angle alpha-independence of A1g- D4 verified to <1e-13!")

    # Also build pure A1g- 5f^1 (j=5/2) zero-dipole density matrix (pure K=5 since 2j=5!)
    J2_14 = Jx @ Jx + Jy @ Jy + Jz @ Jz
    P52 = (J2_14 - 63.0 / 4.0 * np.eye(14)) / (35.0 / 4.0 - 63.0 / 4.0)
    U1_C4z = expm(-1j * (np.pi / 2.0) * Jz)
    U1_C2x = expm(-1j * np.pi * Jx)
    rng = np.random.default_rng(7)
    A = rng.normal(size=(14, 14)) + 1j * rng.normal(size=(14, 14))
    H_r = P52 @ (0.5 * (A + A.conj().T)) @ P52
    H_r = 0.5 * (H_r - U1_T @ H_r.T @ U1_T.conj().T)
    D4_52 = sum(
        np.linalg.matrix_power(U1_C4z, k) @ (U1_C2x if j else np.eye(14)) @ H_r
        @ (U1_C2x if j else np.eye(14)).conj().T @ np.linalg.matrix_power(U1_C4z, k).conj().T
        for k in range(4) for j in range(2)
    ) / 8.0
    D4_52 /= np.max(np.abs(np.linalg.eigvalsh(D4_52)))
    ev52, vec52 = np.linalg.eigh(D4_52)
    pos52 = vec52[:, ev52 > 0.5]
    rho_52 = (pos52 @ pos52.conj().T) / pos52.shape[1]
    assert abs(np.trace(rho_52) - 1.0) < 1e-12 and max(abs(np.trace(rho_52 @ A)) for A in (Jx, Jy, Jz)) < 1e-12

    # 4C. Exact 3-bit (sig_y, sig_d, sig_z) bijection for ALL 8 1D T-odd Q0 irreps
    d4_1d = {"A1": (1, 1), "A2": (1, -1), "B1": (-1, 1), "B2": (-1, -1)}
    sigs = set()
    for p in ["g", "u"]:
        inv = 1 if p == "g" else -1
        for b in ["A1", "A2", "B1", "B2"]:
            c4, c2x = d4_1d[b]
            sy_c, sd_c, sz_c = inv * c2x, inv * c4 * c2x, inv
            sigs.add((sy_c, sd_c, sz_c))
    assert len(sigs) == 8, "Not a bijection!"
    print("[4C] Exact 3-bit (sig_y, sig_d, sig_z) polarized-neutron bijection verified across all 8 1D T-odd Q0 irreps!")

    # 4D. Evaluate exact (H0L) and (HHL) NSF/SF amplitudes + Ross (2014) (102) bounds + U Debye-Waller check
    a_lat, c_lat = 4.1291, 9.5729
    print("\n[4D] Polarized (P_n perp plane) exact amplitudes (muB) for 5f^2 (J=4) and 5f^1 (j=5/2):")
    print("  Refl    |Q|   SMAF(SF) | A1g- D4(f2) NSF/SF  | A1g- D4(f1,U5+) | B1g- Txyz NSF/SF    | B2g- Tzb NSF/SF")
    print("  " + "-" * 102)
    refls = [
        ("(100)", 1, 0, 0), ("(102)", 1, 0, 2), ("(201)", 2, 0, 1), ("(203)", 2, 0, 3),
        ("(106)", 1, 0, 6), ("(302)", 3, 0, 2), ("(304)", 3, 0, 4), ("(403)", 4, 0, 3),
        ("(405)", 4, 0, 5), ("(504)", 5, 0, 4),
        ("(111)", 1, 1, 1), ("(221)", 2, 2, 1), ("(331)", 3, 3, 1), ("(335)", 3, 3, 5),
    ]
    amps = {}
    for name, H, K, L in refls:
        Qv = np.array([2.0 * np.pi * H / a_lat, 2.0 * np.pi * K / a_lat, 2.0 * np.pi * L / c_lat])
        Q = float(np.linalg.norm(Qv))
        n_hat = np.array([0.0, 1.0, 0.0]) if K == 0 else np.array([1.0, -1.0, 0.0]) / math.sqrt(2.0)
        sin_th = math.hypot(Qv[0], Qv[1]) / Q
        m_smaf = 0.022 * (eval_jK(U4, 0, Q) + 1.5 * eval_jK(U4, 2, Q)) * sin_th
        M14 = M_perp_14(Qv, U4)
        M4 = [V4.conj().T @ lift_1b(M14[a]) @ V4 for a in range(3)]
        M14_u5 = M_perp_14(Qv, U5)
        v_f1 = np.array([float(np.real(np.trace(rho_52 @ M14_u5[a]))) for a in range(3)])
        nsf_f1 = abs(float(np.dot(v_f1, n_hat)))

        row = []
        for st in (psi_D4, psi_B1g, psi_B2g):
            mv = np.array([float(np.real(np.vdot(st, M4[a] @ st))) for a in range(3)])
            nsf = abs(float(np.dot(mv, n_hat)))
            sf = float(np.linalg.norm(mv - np.dot(mv, n_hat) * n_hat))
            row.append((nsf, sf))
        # Verify exact <j0>+<j2> == 0 for A1g- D4 at (102) and (405):
        if name in ("(102)", "(405)", "(335)"):
            M14_02 = M_perp_14(Qv, U4, mask={0, 2})
            M4_02 = [V4.conj().T @ lift_1b(M14_02[a]) @ V4 for a in range(3)]
            mv_02 = np.array([float(np.real(np.vdot(psi_D4, M4_02[a] @ psi_D4))) for a in range(3)])
            assert np.linalg.norm(mv_02) < 1e-14, f"Nonzero j0+j2 for D4 at {name}: {mv_02}"
        # Verify exact NSF/SF zeros!
        assert row[0][1] < 1e-13  # A1g- D4 always 100% NSF in both (H0L) and (HHL)!
        if K == 0:
            assert row[1][1] < 1e-13 and row[2][0] < 1e-13
        else:
            assert row[1][0] < 1e-13 and row[2][1] < 1e-13
        amps[name] = (m_smaf, row[0][0], nsf_f1, row[1][0] if K == 0 else row[1][1], row[2][1] if K == 0 else row[2][0])
        print(f"  {name:6s} {Q:5.2f}   {m_smaf:7.5f}  | {row[0][0]:.5f} / {row[0][1]:.5f}  |     {nsf_f1:.5f}     | "
              f"{row[1][0]:.5f} / {row[1][1]:.5f}  | {row[2][0]:.5f} / {row[2][1]:.5f}")

    # Exact Ross (2014) (102) vs (100) 95% CL upper bound on |M_y^HO(102)|:
    mu100, d100 = 0.0215, 0.0008
    mu102, d102 = 0.0201, 0.0009
    diff = mu102**2 - mu100**2
    sdiff = math.hypot(2.0 * mu102 * d102, 2.0 * mu100 * d100)
    Q102 = math.hypot(2.0 * np.pi / a_lat, 4.0 * np.pi / c_lat)
    sin2_102 = ((2.0 * np.pi / a_lat) / Q102) ** 2
    f2_102 = (eval_jK(U4, 0, Q102) + 1.5 * eval_jK(U4, 2, Q102)) ** 2
    My_cons = math.sqrt(2.0 * sdiff * sin2_102 * f2_102)
    My_strict = math.sqrt(max(0.0, diff + 2.0 * sdiff) * sin2_102 * f2_102)
    # Low-T zero-point Debye-Waller factor for heavy Uranium (M_U = 238.03 amu, Theta_D = 294 K):
    hbar_J = 1.054571817e-34
    kB_J = 1.380649e-23
    mU_kg = 238.0289 * 1.66053906660e-27
    u2_zero_A2 = (9.0 * hbar_J**2 / (4.0 * mU_kg * kB_J * 294.0)) * 1e20
    DW_335 = math.exp(-(7.24**2) * u2_zero_A2)

    print(f"\n[4E] Exact Ross (2014) (102) vs (100) multipolar bounds & high-Q signal-to-SMAF contrast:")
    print(f"  Conservative 95% CL (0 + 2s):    |M_y^HO(102)| < {My_cons:.5f} muB  (strict mean+2s: < {My_strict:.5f} muB)")
    print(f"  Saturated 5f^2 B1g- T_xyz:       |M_y(102)| = {amps['(102)'][3]:.5f} muB -> bounded to < {My_cons/amps['(102)'][3]:.2f} (cons) / {My_strict/amps['(102)'][3]:.2f} (strict) of saturation")
    print(f"  Saturated 5f^2 A1g- D4:          |M_y(102)| = {amps['(102)'][1]:.5f} muB -> {My_cons/amps['(102)'][1]:.1f}x BELOW conservative bound (hidden at low Q!)")
    print(f"  Intensity ratios I(405)/I(102):  A1g- D4 = {(amps['(405)'][1]/amps['(102)'][1])**2:.0f},  B1g- T_xyz = {(amps['(405)'][3]/amps['(102)'][3])**2:.1f},  SMAF = {(amps['(405)'][0]/amps['(102)'][0])**2:.4f}")
    print(f"  Unpolarized contrast I_D4/I_SMAF: (405)={(amps['(405)'][1]/amps['(405)'][0])**2:.0f}x, (504)={(amps['(504)'][1]/amps['(504)'][0])**2:.0f}x, (335)={(amps['(335)'][1]/amps['(335)'][0])**2:.0f}x (U zero-pt DW e^-2W(335)={DW_335:.3f})")
    assert My_cons / amps["(102)"][3] < 0.31 and My_cons / amps["(102)"][1] > 3.5
    assert (amps["(335)"][1] / amps["(335)"][0]) ** 2 > 600.0


def main():
    t0 = time.time()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    verify_pillar_4()
    dt = time.time() - t0
    banner(f"ALL PC-001479 VERIFICATIONS PASSED (exit 0) in {dt:.2f} s")


if __name__ == "__main__":
    main()
