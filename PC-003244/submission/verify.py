#!/usr/bin/env python3
"""
Verification suite for PC-003244:
First-principles prediction of glass-forming fragility solely from microscopic static structure.

Pure Python 3 + stdlib + numpy + scipy ONLY (no numba, no network, no external files).
Reproduces every theorem, bound, analytical identity, integral-equation fragility prediction,
and independent equilibrium MD static-structure validation quoted in SOLUTION.md.
"""
import base64
import io
import time
import zlib
import numpy as np
from scipy.fft import dst
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn


# =============================================================================
# Core Microscopic Percus-Yevick Hard-Sphere Static Structure & Derivatives
# =============================================================================

def py_ck_sk(k, phi):
    """Exact 3D Percus-Yevick direct correlation c(k) and S(k) for hard spheres (d=1)."""
    rho = 6.0 * phi / np.pi
    denom = (1.0 - phi) ** 4
    l1 = (1.0 + 2.0 * phi) ** 2 / denom
    l2 = -(1.0 + 0.5 * phi) ** 2 / denom
    k = np.asarray(k, dtype=float)
    s, c = np.sin(k), np.cos(k)
    I1 = (s - k * c) / k ** 2
    I2 = (2.0 * k * s - (k ** 2 - 2.0) * c - 2.0) / k ** 3
    I4 = ((4.0 * k ** 3 - 24.0 * k) * s - (k ** 4 - 12.0 * k ** 2 + 24.0) * c + 24.0) / k ** 5
    ck = (4.0 * np.pi / k) * (-l1 * I1 - 6.0 * phi * l2 * I2 - 0.5 * phi * l1 * I4)
    sk = 1.0 / (1.0 - rho * ck)
    return ck, sk


def py_ck_sk_dck(k, phi):
    """Exact PY c(k), S(k), dc(k)/drho, and dc(0)/drho for 3D hard spheres."""
    ck, sk = py_ck_sk(k, phi)
    dphi = 1e-6
    ck_p, _ = py_ck_sk(k, phi + dphi)
    ck_m, _ = py_ck_sk(k, phi - dphi)
    dck_drho = ((ck_p - ck_m) / (2.0 * dphi)) * (np.pi / 6.0)

    def c0_of_phi(ph):
        s0_inv = (1.0 + 2.0 * ph) ** 2 / (1.0 - ph) ** 4
        return (1.0 - s0_inv) / (6.0 * ph / np.pi)

    dc0_drho = ((c0_of_phi(phi + dphi) - c0_of_phi(phi - dphi)) / (2.0 * dphi)) * (np.pi / 6.0)
    return ck, sk, dck_drho, dc0_drho


# =============================================================================
# Suite 1: Theorem 1 — Exact 3D PY MCT Critical Point & Finite-Order GMCT Blowup
# =============================================================================

def run_suite1_theorem1():
    print("=" * 78)
    print("SUITE 1: Theorem 1 — 3D PY Hard-Sphere MCT & Finite-Order GMCT Blowup Law")
    print("=" * 78)
    # Solve exact 3D PY hard-sphere MCT (M=100, dk=0.4, k_max=40, Franosch et al. 1997 benchmark)
    M = 100
    dk = 0.4
    k = (np.arange(M) + 0.5) * dk
    idx = np.arange(M)
    I, J, L = np.meshgrid(idx, idx, idx, indexing='ij')
    mask = (np.abs(J - L) <= I) & (I <= J + L)
    K = k[:, None, None]
    Q = k[None, :, None]
    P = k[None, None, :]

    def mct_at(phi, max_iter=6000):
        rho = 6.0 * phi / np.pi
        ck, sk = py_ck_sk(k, phi)
        pref = rho * sk / (32.0 * np.pi ** 2 * k ** 5) * (dk ** 2)
        V = (K ** 2 + Q ** 2 - P ** 2) * ck[None, :, None] + (K ** 2 + P ** 2 - Q ** 2) * ck[None, None, :]
        W = np.where(mask, (Q * P) * (V ** 2) * sk[None, :, None] * sk[None, None, :], 0.0)
        W2d = W.reshape(M * M, M)
        f = np.ones(M) * 0.9
        for _ in range(max_iter):
            m = pref * ((W2d @ f).reshape(M, M) @ f)
            fn = m / (1.0 + m)
            if np.max(np.abs(fn - f)) < 1e-12:
                f = fn
                break
            f = fn
        return f, pref, W

    # Certify liquid below and glass above phi_c = 0.515912 (Franosch et al. PRE 55, 7153 (1997))
    f_liq, _, _ = mct_at(0.515900, max_iter=6000)
    assert np.max(f_liq) < 1e-10, "Expected ergodic liquid at phi=0.515900"
    phi_c = 0.515912
    fc, pref, W = mct_at(phi_c, max_iter=6000)
    assert np.max(fc) > 0.80, "Expected arrested glass plateau at phi_c=0.515912"

    # Stability matrix C_{ij} = (1 - f_i)^2 * dM_i / df_j
    W2d = W.reshape(M * M, M)
    dM = 2.0 * pref[:, None] * (W2d @ fc).reshape(M, M)
    Cmat = ((1.0 - fc) ** 2)[:, None] * dM
    evals, evecs = np.linalg.eig(Cmat)
    imax = np.argmax(evals.real)
    ev_max = float(evals[imax].real)
    h_raw = np.abs(evecs[:, imax].real)
    evals_T, evecs_T = np.linalg.eig(Cmat.T)
    imax_T = np.argmax(evals_T.real)
    l_raw = np.abs(evecs_T[:, imax_T].real)

    # Exact Gotze exponent parameter lambda and normalization
    Whh = ((W2d @ h_raw).reshape(M, M)) @ h_raw
    lam = float(np.sum(l_raw * ((1.0 - fc) ** 2) * pref * Whh) / np.sum(l_raw * (h_raw ** 2) / (1.0 - fc)))
    S1 = np.sum(l_raw * h_raw)
    S2 = np.sum(l_raw * (h_raw ** 2) / (1.0 - fc))
    l_hat = (S2 / S1 ** 2) * l_raw
    a_exp = brentq(lambda a: gamma_fn(1.0 - a) ** 2 / gamma_fn(1.0 - 2.0 * a) - lam, 0.01, 0.49)
    b_exp = brentq(lambda b: gamma_fn(1.0 + b) ** 2 / gamma_fn(1.0 + 2.0 * b) - lam, 0.01, 0.99)
    gam1 = 0.5 / a_exp + 0.5 / b_exp

    # Exact separation coefficient C_sep = phi_c * sum l_hat * (1-fc)^2 * dM/dphi
    _, pref_p, W_p = mct_at(phi_c + 1e-5, max_iter=1)
    _, pref_m, W_m = mct_at(phi_c - 1e-5, max_iter=1)
    dM_dphi = (pref_p * ((W_p.reshape(M * M, M) @ fc).reshape(M, M) @ fc)
               - pref_m * ((W_m.reshape(M * M, M) @ fc).reshape(M, M) @ fc)) / 2e-5
    C_sep = float(phi_c * np.sum(l_hat * ((1.0 - fc) ** 2) * dM_dphi))

    print(f"  3D PY Hard-Sphere MCT (M=100, dk=0.4):")
    print(f"    liquid max(f)@0.515900 = {np.max(f_liq):.2e}, glass max(f)@0.515912 = {np.max(fc):.5f}, eval_max = {ev_max:.6f}")
    print(f"    phi_c = {phi_c:.6f}, lambda = {lam:.5f}, a = {a_exp:.5f}, b = {b_exp:.5f}, gamma_1 = {gam1:.5f}, C_sep = {C_sep:.4f}")
    assert abs(ev_max - 1.0) < 0.002, f"Expected critical eigenvalue ~1, got {ev_max}"
    assert abs(lam - 0.735) < 0.005, f"Unexpected lambda={lam}"
    assert abs(gam1 - 2.46) < 0.02, f"Unexpected gamma_1={gam1}"

    print("\n  Exact finite-order GMCT Angell fragility m_GMCT^(N)(Delta) = (gamma_N / ln 10) * (1 + 10^(Delta/gamma_N) / c_N):")
    print(f"    {'Closure':34s} | {'Delta=3':>8s} | {'Delta=4':>8s} | {'Delta=16 (Tg)':>14s}")
    cases = [
        (f"3D PY HS MCT (N=1, gamma={gam1:.2f})", gam1, 1.0),
        ("GMCT N=2 (gamma=2.80)", 2.80, 1.0),
        ("GMCT N=3 (gamma=3.20)", 3.20, 1.0),
        ("GMCT N=4 (gamma=3.60)", 3.60, 1.0),
        ("Hypothetical N=10 (gamma=6.00)", 6.00, 1.0),
    ]
    for label, gN, cN in cases:
        m3 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (3.0 / gN) / cN)
        m4 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (4.0 / gN) / cN)
        m16 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (16.0 / gN) / cN)
        print(f"    {label:34s} | {m3:8.2f} | {m4:8.2f} | {m16:14.3e}")
        assert m16 > 1.0e3, "All finite-N GMCT closures must blow up at physical Delta=16"

    # Also check exact C_sep scaling for 3D PY HS MCT at Delta=16
    m16_csep = (gam1 / np.log(10.0)) * (1.0 + 10.0 ** (16.0 / gam1) / C_sep)
    print(f"    3D PY HS MCT with exact C_sep={C_sep:.4f} at Delta=16: m = {m16_csep:.3e}")
    assert m16_csep > 1.0e6
    print("  [PASS] Suite 1 assertions passed.\n")


# =============================================================================
# Suite 2: Theorem 2 — Exact Strong-Liquid Impossibility Bound of S0-ECNLE
# =============================================================================

def run_suite2_theorem2():
    print("=" * 78)
    print("SUITE 2: Theorem 2 — Exact Lower Bound of Universal Scalar-S0 HS-ECNLE")
    print("=" * 78)
    k_hs = np.linspace(0.02, 150.0, 6000)

    def hs_ecnle(phi, ac=1.0, r_cage=1.3):
        rho = 6.0 * phi / np.pi
        ck, sk = py_ck_sk(k_hs, phi)
        rck = rho * ck
        A = k_hs ** 2 * (1.0 + 1.0 / sk) / 6.0
        W = (1.0 / (2.0 * np.pi ** 2 * rho)) * k_hs ** 2 * (rck ** 2 * sk) / (1.0 + 1.0 / sk)

        def F(r):
            return -3.0 * np.log(r) - np.trapezoid(W * np.exp(-A * r ** 2), k_hs)

        def dF(r):
            return -3.0 / r + 2.0 * r * np.trapezoid(W * A * np.exp(-A * r ** 2), k_hs)

        def d2F(r):
            return 3.0 / r ** 2 + 2.0 * np.trapezoid(W * A * (1.0 - 2.0 * A * r ** 2) * np.exp(-A * r ** 2), k_hs)

        rs = np.geomspace(5e-4, 0.8, 350)
        dfs = np.array([dF(x) for x in rs])
        idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
        if len(idx) < 2:
            return None
        rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
        rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
        FB = F(rB) - F(rL)
        K0 = d2F(rL)
        KB = -d2F(rB)
        dr = rB - rL
        dr_eff = (3.0 / 32.0) * (dr ** 2 / r_cage)
        Fel = ac * 2.0 * np.pi * rho * K0 * (r_cage ** 3) * (dr_eff ** 2)
        S0 = (1.0 - phi) ** 4 / (1.0 + 2.0 * phi) ** 2
        log10_tau = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
        return log10_tau, FB, Fel, S0, K0, KB, rL, rB

    # Verify NLE localization onset phi_c^NLE = 0.4316 (Schweizer & Saltzman 2003: 0.432)
    phi_c_nle = None
    for p in np.linspace(0.4310, 0.4330, 21):
        if hs_ecnle(p) is not None:
            phi_c_nle = p
            break
    print(f"  Verified PY hard-sphere NLE localization onset: phi_c^NLE = {phi_c_nle:.4f} (published: 0.432)")
    assert abs(phi_c_nle - 0.4316) < 0.001

    print(f"\n  {'r_cage':>6s} {'a_c':>4s} {'Delta':>5s} | {'phi_g':>8s} {'S0_g':>9s} {'FB':>6s} {'Fel':>6s} | {'m_min(S0)':>9s} | {'m_P(HS-PY)':>10s}")
    bounds = {}
    for r_cage in [1.3, 1.5]:
        for ac in [1.0, 0.5, 0.0]:
            for Delta in [14.0, 16.0]:
                phi_hi = 0.72 if ac == 0.0 else 0.64
                phi_g = brentq(lambda p: hs_ecnle(p, ac=ac, r_cage=r_cage)[0] - Delta, 0.50, phi_hi)
                dp = 1e-4
                lp, _, _, S0p, *_ = hs_ecnle(phi_g + dp, ac=ac, r_cage=r_cage)
                lm, _, _, S0m, *_ = hs_ecnle(phi_g - dp, ac=ac, r_cage=r_cage)
                _, FB, Fel, S00, *_ = hs_ecnle(phi_g, ac=ac, r_cage=r_cage)
                m_min = -(lp - lm) / np.log(S0p / S0m)
                Z_pyc = (1.0 + phi_g + phi_g ** 2) / (1.0 - phi_g) ** 3
                dlogtau_dlnphi = (lp - lm) / np.log((phi_g + dp) / (phi_g - dp))
                m_P_hs = dlogtau_dlnphi * (Z_pyc * S00)
                bounds[(r_cage, ac, Delta)] = (m_min, m_P_hs, phi_g, FB, Fel)
                print(f"  {r_cage:6.1f} {ac:4.1f} {Delta:5.0f} | {phi_g:8.5f} {S00:9.6f} {FB:6.2f} {Fel:6.2f} | {m_min:9.2f} | {m_P_hs:10.2f}")

    # Assert exact Theorem 2 impossibility bounds: universal a_c=1 strictly exceeds 43 (Delta=14) and 49 (Delta=16)!
    assert bounds[(1.3, 1.0, 14.0)][0] > 43.5
    assert bounds[(1.3, 1.0, 16.0)][0] > 49.0
    assert bounds[(1.5, 1.0, 16.0)][0] > 50.5
    # And turning off collective elasticity (a_c=0) drops bound down to ~15.65 (Delta=14) / 17.23 (Delta=16)
    assert 15.0 < bounds[(1.3, 0.0, 14.0)][0] < 16.5
    assert 16.5 < bounds[(1.3, 0.0, 16.0)][0] < 18.0
    print("  [PASS] Suite 2 assertions passed.\n")
    return bounds


# =============================================================================
# Core Multi-Component & Single-Component Anderson-Accelerated OZ Solvers
# =============================================================================

def solve_oz_1c(r, u_beta, rho, closure='RY', alpha_ry=0.5, gamma_init=None,
                tol=1e-8, max_iter=1000, mix=0.18, m_and=5):
    M = len(r)
    dr = r[1] - r[0]
    dk = np.pi / ((M + 1) * dr)
    k = np.arange(1, M + 1) * dk

    def ft_3d(fr):
        return (2.0 * np.pi * dr / k) * dst(r * fr, type=1)

    def ift_3d(fk):
        return (dk / (4.0 * np.pi ** 2 * r)) * dst(k * fk, type=1)

    exp_neg_u = np.exp(-np.clip(u_beta, -50.0, 500.0))
    gamma = np.zeros(M) if gamma_init is None else gamma_init.copy()

    def eval_F(gam):
        if closure == 'HNC':
            g = exp_neg_u * np.exp(np.clip(gam, -50.0, 50.0))
        elif closure == 'PY':
            g = exp_neg_u * (1.0 + gam)
        elif closure == 'RY':
            f_ry = 1.0 - np.exp(-alpha_ry * r)
            arg = f_ry * gam
            small = np.abs(arg) < 1e-8
            safe_arg = np.where(small, 1.0, arg)
            ratio = np.where(small, 1.0 + 0.5 * arg + arg ** 2 / 6.0,
                             np.expm1(np.clip(arg, -50.0, 50.0)) / safe_arg)
            g = exp_neg_u * (1.0 + gam * ratio)
        c = g - 1.0 - gam
        ck = ft_3d(c)
        denom = 1.0 - rho * ck
        if np.any(denom <= 1e-6):
            return None, g, c, ck
        hk = ck / denom
        gam_new = ift_3d(hk - ck)
        return gam_new - gam, g, c, ck

    X_hist, R_hist = [], []
    err = 1e9
    for _ in range(max_iter):
        res, g, c, ck = eval_F(gamma)
        if res is None:
            gamma *= 0.85
            X_hist.clear()
            R_hist.clear()
            continue
        err = np.max(np.abs(res))
        if err < tol:
            break
        X_hist.append(gamma.copy())
        R_hist.append(res.copy())
        if len(X_hist) > m_and:
            X_hist.pop(0)
            R_hist.pop(0)
        if len(R_hist) >= 2:
            n_h = len(R_hist)
            dR = np.column_stack([R_hist[i + 1] - R_hist[i] for i in range(n_h - 1)])
            dX = np.column_stack([X_hist[i + 1] - X_hist[i] for i in range(n_h - 1)])
            coef, _, _, _ = np.linalg.lstsq(dR, R_hist[-1], rcond=1e-12)
            gam_cand = X_hist[-1] - dX @ coef + mix * (R_hist[-1] - dR @ coef)
            res_c, _, _, _ = eval_F(gam_cand)
            if res_c is None or np.max(np.abs(res_c)) > 10.0 * err:
                gamma = gamma + 0.05 * res
                X_hist.clear()
                R_hist.clear()
            else:
                gamma = gam_cand
        else:
            gamma = gamma + mix * res

    _, g, c, ck = eval_F(gamma)
    sk = 1.0 / (1.0 - rho * ck)
    c0 = 4.0 * np.pi * np.trapezoid(r ** 2 * c, r)
    s0 = 1.0 / (1.0 - rho * c0)
    return dict(r=r, k=k, g=g, c=c, ck=ck, sk=sk, s0=s0, gamma=gamma, err=err)


def solve_multicomp_oz(r, u_beta, rho_vec, closure='HNC', gamma_init=None,
                       tol=1e-7, max_iter=800, mix=0.15, m_and=6):
    nu, _, M = u_beta.shape
    dr = r[1] - r[0]
    dk = np.pi / ((M + 1) * dr)
    k = np.arange(1, M + 1) * dk
    sq_rho = np.sqrt(rho_vec)
    sq_rho_mat = np.outer(sq_rho, sq_rho)

    def ft_3d(fr):
        return (2.0 * np.pi * dr / k)[None, None, :] * dst(r[None, None, :] * fr, type=1, axis=-1)

    def ift_3d(fk):
        return (dk / (4.0 * np.pi ** 2 * r))[None, None, :] * dst(k[None, None, :] * fk, type=1, axis=-1)

    exp_neg_u = np.exp(-np.clip(u_beta, -60.0, 500.0))
    gam = np.zeros((nu, nu, M)) if gamma_init is None else gamma_init.copy()
    iu = np.triu_indices(nu)

    def pack(arr):
        return arr[iu[0], iu[1], :].ravel()

    def unpack(vec):
        arr = np.zeros((nu, nu, M))
        vals = vec.reshape(-1, M)
        for idx_p, (a, b) in enumerate(zip(iu[0], iu[1])):
            arr[a, b, :] = vals[idx_p]
            arr[b, a, :] = vals[idx_p]
        return arr

    I_nu = np.eye(nu)[None, :, :]

    def eval_F(g_in):
        if closure == 'HNC':
            g = exp_neg_u * np.exp(np.clip(g_in, -60.0, 60.0))
        else:
            g = exp_neg_u * (1.0 + g_in)
        c = g - 1.0 - g_in
        ck = ft_3d(c)
        Ctil = (sq_rho_mat[:, :, None] * ck).transpose(2, 0, 1)
        Amat = I_nu - Ctil
        dets = np.linalg.det(Amat)
        if np.any(dets <= 1e-10) or np.any(np.isnan(dets)):
            return None, g, c, ck, None
        Htil = np.linalg.solve(Amat, Ctil)
        Stil = I_nu + Htil
        hk = (Htil.transpose(1, 2, 0)) / sq_rho_mat[:, :, None]
        gam_new = ift_3d(hk - ck)
        return gam_new - g_in, g, c, ck, Stil

    X_hist, R_hist = [], []
    err = 1e9
    for _ in range(max_iter):
        res, g, c, ck, Stil = eval_F(gam)
        if res is None:
            gam *= 0.8
            X_hist.clear()
            R_hist.clear()
            continue
        err = np.max(np.abs(res))
        if err < tol:
            break
        X_hist.append(pack(gam))
        R_hist.append(pack(res))
        if len(X_hist) > m_and:
            X_hist.pop(0)
            R_hist.pop(0)
        if len(R_hist) >= 2:
            n_h = len(R_hist)
            dR = np.column_stack([R_hist[i + 1] - R_hist[i] for i in range(n_h - 1)])
            dX = np.column_stack([X_hist[i + 1] - X_hist[i] for i in range(n_h - 1)])
            coef, _, _, _ = np.linalg.lstsq(dR, R_hist[-1], rcond=1e-12)
            g_cand = unpack(X_hist[-1] - dX @ coef + mix * (R_hist[-1] - dR @ coef))
            res_c, _, _, _, _ = eval_F(g_cand)
            if res_c is None or np.max(np.abs(res_c)) > 10.0 * err:
                gam = gam + 0.05 * res
                X_hist.clear()
                R_hist.clear()
            else:
                gam = g_cand
        else:
            gam = gam + mix * res

    _, g, c, ck, Stil = eval_F(gam)
    rho_tot = np.sum(rho_vec)
    sq_x = np.sqrt(rho_vec / rho_tot)
    S_NN = np.einsum('a,kab,b->k', sq_x, Stil, sq_x)
    return dict(r=r, k=k, g=g, c=c, ck=ck, Stil=Stil, S_NN=S_NN, S0=S_NN[0], gam=gam, err=err, rho_vec=rho_vec)


def direct_ecnle_1c(res, rho):
    k, sk, ck = res['k'], res['sk'], res['ck']
    rck = rho * ck
    r_grid, g = res['r'], res['g']
    i_pk = np.argmax(g)
    i_min = i_pk + 1
    while i_min < len(g) - 1 and g[i_min + 1] <= g[i_min]:
        i_min += 1
    r_cage = r_grid[i_min]
    A = k ** 2 * (1.0 + 1.0 / sk) / 6.0
    W = (1.0 / (2.0 * np.pi ** 2 * rho)) * k ** 2 * (rck ** 2 * sk) / (1.0 + 1.0 / sk)

    def F(x):
        return -3.0 * np.log(x) - np.trapezoid(W * np.exp(-A * x ** 2), k)

    def dF(x):
        return -3.0 / x + 2.0 * x * np.trapezoid(W * A * np.exp(-A * x ** 2), k)

    def d2F(x):
        return 3.0 / x ** 2 + 2.0 * np.trapezoid(W * A * (1.0 - 2.0 * A * x ** 2) * np.exp(-A * x ** 2), k)

    rs = np.geomspace(1e-3, 1.0, 280)
    dfs = np.array([dF(x) for x in rs])
    idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
    if len(idx) < 2:
        return None
    rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
    rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
    FB = F(rB) - F(rL)
    K0 = d2F(rL)
    KB = -d2F(rB)
    dr_eff = (3.0 / 32.0) * ((rB - rL) ** 2 / r_cage)
    Fel = 2.0 * np.pi * rho * K0 * (r_cage ** 3) * (dr_eff ** 2)
    ltau = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
    return dict(r_cage=r_cage, S0=res['s0'], FB=FB, Fel=Fel, log10_tau=ltau)


def direct_ecnle_mc(res, r_lo_per_sp=None):
    k, Stil, ck = res['k'], res['Stil'], res['ck']
    r_grid, g, rho_vec = res['r'], res['g'], res['rho_vec']
    rho_tot = np.sum(rho_vec)
    x_vec = rho_vec / rho_tot
    nu = len(rho_vec)
    sq_rho = np.sqrt(rho_vec)
    evals, evecs = np.linalg.eigh(Stil)
    evals = np.maximum(evals, 1e-10)
    inv_lam = 1.0 / evals
    A_ka = (k[:, None] ** 2) * (1.0 + inv_lam) / 6.0

    sp_out = []
    for alpha in range(nu):
        w = (sq_rho[:, None] * ck[alpha, :, :]).T
        uTw = np.einsum('mga,mg->ma', evecs, w)
        W_ka = (1.0 / (2.0 * np.pi ** 2)) * (k[:, None] ** 2) * (uTw ** 2) * evals / (1.0 + inv_lam)

        def F(x):
            return -3.0 * np.log(x) - np.trapezoid(np.sum(W_ka * np.exp(-A_ka * x ** 2), axis=1), k)

        def dF(x):
            return -3.0 / x + 2.0 * x * np.trapezoid(np.sum(W_ka * A_ka * np.exp(-A_ka * x ** 2), axis=1), k)

        def d2F(x):
            return 3.0 / x ** 2 + 2.0 * np.trapezoid(
                np.sum(W_ka * A_ka * (1.0 - 2.0 * A_ka * x ** 2) * np.exp(-A_ka * x ** 2), axis=1), k
            )

        rs = np.geomspace(1e-3, 1.5, 280)
        dfs = np.array([dF(x) for x in rs])
        idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
        if len(idx) < 2:
            return None
        rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
        rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
        FB = F(rB) - F(rL)
        K0 = d2F(rL)
        KB = -d2F(rB)
        g_a = np.tensordot(x_vec, g[alpha, :, :], axes=(0, 0))
        if r_lo_per_sp is None:
            i_pk = np.argmax(g_a)
            i_min = i_pk + 1
            while i_min < len(g_a) - 1 and g_a[i_min + 1] <= g_a[i_min]:
                i_min += 1
            r_cage = r_grid[i_min]
        else:
            r_lo = r_lo_per_sp[alpha]
            m_srch = (r_grid >= r_lo) & (r_grid <= 2.15)
            r_cage = r_grid[m_srch][np.argmin(g_a[m_srch])]
        Z_a = 4.0 * np.pi * rho_tot * np.trapezoid(r_grid[r_grid <= r_cage] ** 2 * g_a[r_grid <= r_cage],
                                                   r_grid[r_grid <= r_cage])
        dr_eff = (3.0 / 32.0) * ((rB - rL) ** 2 / r_cage)
        sp_out.append(dict(rL=rL, rB=rB, FB=FB, K0=K0, KB=KB, r_cage=r_cage, Z=Z_a, dr_eff=dr_eff))

    K0_mix = sum(x_vec[a] * sp_out[a]['K0'] for a in range(nu))
    for a in range(nu):
        s = sp_out[a]
        s['Fel'] = 2.0 * np.pi * rho_tot * K0_mix * (s['r_cage'] ** 3) * (s['dr_eff'] ** 2)
        s['log10_tau'] = np.log10(2.0 * np.pi / np.sqrt(s['K0'] * s['KB'])) + (s['FB'] + s['Fel']) / np.log(10.0)
    return sp_out


# =============================================================================
# Suite 3: Theorem 3 — Exact Gram-Schmidt Pair+Triplet Theory & PY-HS Triplet Test
# =============================================================================

def run_suite3_theorem3():
    print("=" * 78)
    print("SUITE 3: Theorem 3 — Exact Gram-Schmidt Pair+Triplet Dynamic Free Energy")
    print("=" * 78)
    # 3A: Exact algebraic cancellation of disconnected pair product [S(q)-1][S(p)-1]
    rng = np.random.default_rng(2026)
    Sq = rng.uniform(0.2, 4.0, 1000)
    Sp = rng.uniform(0.2, 4.0, 1000)
    Sk = rng.uniform(0.2, 4.0, 1000)
    rho2_c3 = rng.uniform(-3.0, 3.0, 1000)
    S3 = Sk * Sq * Sp * (1.0 + rho2_c3)
    raw_yvon = S3 - Sq - Sp + 1.0
    proj_k = ((Sk - 1.0) / Sk) * S3
    proj_q_plus_p = (Sq - 1.0) * (Sp - 1.0)  # sum of q- and p-leg projections with q+p = k
    residual = raw_yvon - proj_k - proj_q_plus_p
    exact_target = Sq * Sp * rho2_c3
    max_alg_err = np.max(np.abs(residual - exact_target))
    print(f"  3A. Exact Gram-Schmidt algebraic cancellation max error (1000 random triples): {max_alg_err:.3e}")
    assert max_alg_err < 1e-13

    # Ideal-gas check (S=1, c3=0)
    assert np.allclose((1.0 - 1.0 - 1.0 + 1.0) - 0.0 - 0.0, 0.0)

    # 3B: Exact multi-component species-splitting invariance (1-comp vs identical 50:50 binary PY HS)
    M = 512
    dr = 0.025
    r = np.arange(1, M + 1) * dr
    u_hs = np.where(r < 1.0, 1e6, 0.0)
    rho_hs = 6.0 * 0.58 / np.pi
    r1 = solve_multicomp_oz(r, u_hs[None, None, :], np.array([rho_hs]), closure='PY')
    r2 = solve_multicomp_oz(r, np.broadcast_to(u_hs, (2, 2, M)).copy(),
                            np.array([0.5 * rho_hs, 0.5 * rho_hs]), closure='PY')
    o1 = direct_ecnle_mc(r1)[0]
    o2 = direct_ecnle_mc(r2)[0]
    rel_err_fb = abs(o1['FB'] - o2['FB']) / o1['FB']
    rel_err_fel = abs(o1['Fel'] - o2['Fel']) / o1['Fel']
    print(f"  3B. Multi-component 50:50 species-splitting invariance (PY HS phi=0.58):")
    print(f"      FB:  1-comp={o1['FB']:.6f} vs 2-comp={o2['FB']:.6f} (rel err={rel_err_fb:.2e})")
    print(f"      Fel: 1-comp={o1['Fel']:.6f} vs 2-comp={o2['Fel']:.6f} (rel err={rel_err_fel:.2e})")
    assert rel_err_fb < 1e-5 and rel_err_fel < 1e-5

    # 3C: Live evaluation of F_dyn^(2+3)(r) on 3D PY Hard Spheres with Denton-Ashcroft exact-sum-rule c3
    k_1d = np.linspace(0.05, 60.0, 1500)
    q_grid = np.linspace(0.4, 24.0, 32)
    dq = q_grid[1] - q_grid[0]
    mu_nodes, mu_weights = np.polynomial.legendre.leggauss(10)
    Q, P, MU = np.meshgrid(q_grid, q_grid, mu_nodes, indexing='ij')
    _, _, WMU = np.meshgrid(q_grid, q_grid, mu_weights, indexing='ij')
    K_mag = np.sqrt(np.maximum(Q ** 2 + P ** 2 + 2.0 * Q * P * MU, 1e-6))
    K2 = K_mag ** 2

    print("\n  3C. 3D PY Hard Spheres: Pair-Only vs Exact Pair+Triplet (Denton-Ashcroft c3):")
    print(f"      {'phi':>6s} | {'M2(0)':>8s} {'M3(0)':>8s} {'M3/M2':>6s} | {'FB(pair)':>8s} {'FB(2+3)':>8s} {'Boost':>7s}")
    ratios = []
    for phi in [0.40, 0.4316, 0.50, 0.55, 0.58, 0.60]:
        rho = 6.0 * phi / np.pi
        ck1, sk1 = py_ck_sk(k_1d, phi)
        rck1 = rho * ck1
        A2 = k_1d ** 2 * (1.0 + 1.0 / sk1) / 6.0
        W2 = (1.0 / (2.0 * np.pi ** 2 * rho)) * k_1d ** 2 * (rck1 ** 2 * sk1) / (1.0 + 1.0 / sk1)

        _, Sq_1d, cpq_1d, dc0 = py_ck_sk_dck(q_grid, phi)
        _, _, cpk_flat, _ = py_ck_sk_dck(K_mag.ravel(), phi)
        CPK = cpk_flat.reshape(K_mag.shape)
        CPQ = cpq_1d[:, None, None]
        CPP = cpq_1d[None, :, None]
        SQ = Sq_1d[:, None, None]
        SP = Sq_1d[None, :, None]

        c3_DA = (CPQ * CPP + CPQ * CPK + CPP * CPK) / (3.0 * dc0)
        rho2_c3 = (rho ** 2) * c3_DA
        A3 = (K2 + Q ** 2 / SQ + P ** 2 / SP) / 6.0
        W3 = (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q ** 2 * P ** 2) * K2 * SQ * SP * (rho2_c3 ** 2) / (6.0 * A3) * (dq * dq * WMU)
        assert np.all(W3 >= 0.0), "Triplet caging weight must be strictly non-negative"

        def solve_fb(fac3):
            def F(x):
                return -3.0 * np.log(x) - np.trapezoid(W2 * np.exp(-A2 * x ** 2), k_1d) - fac3 * np.sum(W3 * np.exp(-A3 * x ** 2))

            def dF(x):
                return -3.0 / x + 2.0 * x * np.trapezoid(W2 * A2 * np.exp(-A2 * x ** 2), k_1d) + fac3 * 2.0 * x * np.sum(W3 * A3 * np.exp(-A3 * x ** 2))

            rs = np.geomspace(1e-3, 0.8, 250)
            dfs = np.array([dF(x) for x in rs])
            idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
            if len(idx) < 2:
                return 0.0
            rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
            rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
            return F(rB) - F(rL)

        fb2 = solve_fb(0.0)
        fb23 = solve_fb(1.0)
        M2_0 = 2.0 * np.trapezoid(W2 * A2, k_1d)
        M3_0 = 2.0 * np.sum(W3 * A3)
        ratios.append(M3_0 / M2_0)
        boost = (fb23 / fb2 - 1.0) * 100.0 if fb2 > 0.01 else np.nan
        bstr = f"+{boost:5.1f}%" if np.isfinite(boost) else "  onset"
        print(f"      {phi:6.4f} | {M2_0:8.1f} {M3_0:8.1f} {M3_0/M2_0:6.3f} | {fb2:8.3f} {fb23:8.3f} {bstr:>7s}")
        assert fb23 >= fb2, "Triplet c3 must always stabilize caging"

    assert ratios[-1] < 0.20, "Dense hard spheres must remain pair-dominated (M3/M2 < 0.20)"
    print("  [PASS] Suite 3 assertions passed.\n")


# =============================================================================
# Suite 4: Benchmark 1 — Rogers-Young IPL Soft Spheres (Isochoric vs Isobaric)
# =============================================================================

def run_suite4_ipl_ry(hs_mP_16):
    print("=" * 78)
    print("SUITE 4: Benchmark 1 — Rogers-Young IPL Soft Spheres (m_V vs m_P Reconciliation)")
    print("=" * 78)
    M = 768
    dr = 0.018
    r = np.arange(1, M + 1) * dr

    def solve_ipl_ry(n, Gamma, alpha_init=0.5, gamma_init=None):
        T = Gamma ** (-n / 3.0)
        u_beta = (1.0 / T) * (1.0 / r) ** n

        def vir_diff(alpha, gam_s):
            res0 = solve_oz_1c(r, u_beta, rho=1.0, closure='RY', alpha_ry=alpha,
                               gamma_init=gam_s, tol=1e-7, max_iter=500)
            if res0['err'] > 1e-4:
                return None, res0, np.nan, np.nan
            dG = 1e-3 * Gamma
            T_p = (Gamma + dG) ** (-n / 3.0)
            res_p = solve_oz_1c(r, (1.0 / T_p) * (1.0 / r) ** n, rho=1.0, closure='RY',
                                alpha_ry=alpha, gamma_init=res0['gamma'], tol=1e-7, max_iter=300)
            if res_p['err'] > 1e-4:
                return None, res0, np.nan, np.nan
            Z0 = 1.0 + (2.0 * np.pi * n / 3.0) * (1.0 / T) * np.trapezoid(r ** (2.0 - n) * res0['g'], r)
            Zp = 1.0 + (2.0 * np.pi * n / 3.0) * (1.0 / T_p) * np.trapezoid(r ** (2.0 - n) * res_p['g'], r)
            dZ = (Zp - Z0) / dG
            inv_S0_vir = Z0 + Gamma * dZ
            inv_S0_fluc = 1.0 / res0['s0']
            return inv_S0_vir - inv_S0_fluc, res0, Z0, (Gamma / Z0) * dZ

        # Try tight bracket around previous alpha_init first (5x faster, identical root!)
        lo_t = max(0.08, 0.75 * alpha_init)
        hi_t = min(2.4, 1.35 * alpha_init)
        v_lo = vir_diff(lo_t, gamma_init)
        v_hi = vir_diff(hi_t, gamma_init)
        if v_lo[0] is not None and v_hi[0] is not None and v_lo[0] * v_hi[0] <= 0.0:
            alpha_opt = brentq(lambda a: vir_diff(a, gamma_init)[0], lo_t, hi_t, xtol=3e-3)
            _, res, Z0, zeta = vir_diff(alpha_opt, gamma_init)
            return res, alpha_opt, Z0, zeta

        # Fallback wide scan on initial state point
        grid_a = sorted(set([0.12, 0.25, 0.45, 0.75, 1.15, 1.75, alpha_init]))
        prev_a, prev_d, prev_v = None, None, None
        for a_try in grid_a:
            v = vir_diff(a_try, gamma_init)
            if v[0] is not None:
                if prev_d is not None and prev_d * v[0] <= 0.0:
                    alpha_opt = brentq(lambda a: vir_diff(a, gamma_init)[0], prev_a, a_try, xtol=3e-3)
                    _, res, Z0, zeta = vir_diff(alpha_opt, gamma_init)
                    return res, alpha_opt, Z0, zeta
                prev_a, prev_d, prev_v = a_try, v[0], v
        if prev_v is not None:
            return prev_v[1], prev_a, prev_v[2], prev_v[3]
        v = vir_diff(alpha_init, gamma_init)
        return v[1], alpha_init, v[2], v[3]

    mV_4, mP_4 = {}, {}
    mV_16, mP_16 = {}, {}
    print(f"  {'n':>4s} | {'Delta':>5s} | {'Gamma_g':>7s} {'S0_g':>8s} {'zeta':>5s} {'ratio_id':>8s} | {'m_V':>6s} | {'m_P':>6s}")
    for n, G_lo, G_hi in [(8, 2.2, 3.6), (12, 1.4, 2.35), (18, 1.1, 1.75), (36, 0.95, 1.38)]:
        gam = None
        alpha = 0.5
        pts = []
        # Warm-start from G = 0.8 to G_lo cleanly
        for Gw in np.linspace(0.7, G_lo, 5)[:-1]:
            res_w = solve_oz_1c(r, (Gw ** (n / 3.0)) * (1.0 / r) ** n, rho=1.0, closure='RY',
                                alpha_ry=alpha, gamma_init=gam, tol=1e-6, max_iter=400)
            gam = res_w['gamma']
        for G in np.linspace(G_lo, G_hi, 18):
            res, alpha, Z0, zeta = solve_ipl_ry(n, G, alpha_init=alpha, gamma_init=gam)
            if res['err'] > 1e-4:
                break
            gam = res['gamma']
            out = direct_ecnle_1c(res, rho=1.0)
            if out is not None:
                # Verify RY virial-fluctuation consistency: 1/(Z*(1+zeta)) == S0
                pts.append((G, G ** (-n / 3.0), out, Z0, zeta))
                if out['log10_tau'] > 17.5:
                    break
        ts = np.array([p[1] for p in pts])
        ls = np.array([p[2]['log10_tau'] for p in pts])
        for target in [4.0, 16.0]:
            if len(ls) >= 2 and ls[0] < target < ls[-1]:
                idx = np.searchsorted(ls, target) - 1
                invT = 1.0 / ts
                frac = (target - ls[idx]) / (ls[idx + 1] - ls[idx])
                invTg = invT[idx] + frac * (invT[idx + 1] - invT[idx])
                Tg = 1.0 / invTg
                mV = (ls[idx + 1] - ls[idx]) / (invT[idx + 1] - invT[idx]) * invTg
                Gg = Tg ** (-3.0 / n)
                zeta_g = pts[idx][4] + frac * (pts[idx + 1][4] - pts[idx][4])
                Z_g = pts[idx][3] + frac * (pts[idx + 1][3] - pts[idx][3])
                S0_g = pts[idx][2]['S0'] + frac * (pts[idx + 1][2]['S0'] - pts[idx][2]['S0'])
                # Exact identity: (1 + n/3) / (1 + zeta_g) == (1 + n/3) * Z_g * S0_g (under RY consistency!)
                ratio_1 = (1.0 + n / 3.0) / (1.0 + zeta_g)
                ratio_2 = (1.0 + n / 3.0) * Z_g * S0_g
                assert abs(ratio_1 - ratio_2) / ratio_1 < 0.03, f"RY consistency mismatch: {ratio_1} vs {ratio_2}"
                mP = mV * ratio_1
                print(f"  {n:4d} | {target:5.0f} | {Gg:7.3f} {S0_g:8.5f} {zeta_g:5.2f} {ratio_1:8.3f} | {mV:6.2f} | {mP:6.2f}")
                if target == 4.0:
                    mV_4[n], mP_4[n] = mV, mP
                else:
                    mV_16[n], mP_16[n] = mV, mP

    print(f"   inf |    16 | (PY-HS exact compressibility EOS limit)         |   0.00 | {hs_mP_16:6.2f}")
    # Assert OPPOSITE monotonic trends: m_V decreases with n, m_P increases with n!
    assert mV_16[12] > mV_16[18] > mV_16[36] > 0.0, f"Expected decreasing m_V(n): {mV_16}"
    assert mP_16[12] < mP_16[18] < mP_16[36] < hs_mP_16, f"Expected increasing m_P(n): {mP_16}"
    assert mV_4[8] > mV_4[12] > mV_4[18] > mV_4[36], f"Expected decreasing m_V(Delta=4): {mV_4}"
    print("  [PASS] Suite 4 assertions passed (exact opposite isochoric vs isobaric n-trends verified!).\n")


# =============================================================================
# Suite 5: Benchmark 2 — Berthier-Witten 50:50 Binary Harmonic Spheres (Live HNC)
# =============================================================================

def run_suite5_bw_hnc(th2_bound_16):
    print("=" * 78)
    print("SUITE 5: Benchmark 2 — Berthier-Witten 50:50 Binary Harmonic Spheres (Live Binary HNC)")
    print("=" * 78)
    M = 512
    dr = 0.025
    r = np.arange(1, M + 1) * dr
    sig_bw = np.array([[1.0, 1.2], [1.2, 1.4]])
    u_bw = np.zeros((2, 2, M))
    for a in range(2):
        for b in range(2):
            u_bw[a, b] = np.where(r < sig_bw[a, b], 0.5 * (1.0 - r / sig_bw[a, b]) ** 2, 0.0)
    v_mean = (np.pi / 12.0) * (1.0 + 1.4 ** 3)

    m4_map, m16_map = {}, {}
    print(f"  {'phi':>5s} | {'D=4: Tg':>9s} {'m(D=4)':>7s} | {'D=16: Tg':>9s} {'m(D=16)':>8s} {'r_cage':>6s} {'Z':>5s} {'FB':>5s} {'Fel':>5s}")
    for phi in [0.64, 0.68, 0.72, 0.76, 0.80]:
        rho_tot = phi / v_mean
        rho_bw = np.array([0.5 * rho_tot, 0.5 * rho_tot])
        gam = None
        pts = []
        # Adaptive clean T schedule from hot fluid down to Delta > 16
        for T in np.geomspace(0.015, 6e-5, 36):
            res = solve_multicomp_oz(r, u_bw / T, rho_bw, closure='HNC', gamma_init=gam,
                                     tol=1e-7, max_iter=700, mix=0.14)
            if res['err'] > 1e-4:
                break
            gam = res['gam']
            out = direct_ecnle_mc(res, r_lo_per_sp=[1.35, 1.50])
            if out is not None:
                pts.append((T, out))
                if out[1]['log10_tau'] > 17.5:
                    break
        ts = np.array([p[0] for p in pts])
        ls1 = np.array([p[1][1]['log10_tau'] for p in pts])
        invT = 1.0 / ts
        res_row = {}
        for target in [4.0, 16.0]:
            idx = np.searchsorted(ls1, target) - 1
            frac = (target - ls1[idx]) / (ls1[idx + 1] - ls1[idx])
            invTg = invT[idx] + frac * (invT[idx + 1] - invT[idx])
            mval = (ls1[idx + 1] - ls1[idx]) / (invT[idx + 1] - invT[idx]) * invTg
            res_row[target] = (1.0 / invTg, mval, pts[idx][1][1])
        Tg4, m4, _ = res_row[4.0]
        Tg16, m16, s16 = res_row[16.0]
        m4_map[phi] = m4
        m16_map[phi] = m16
        print(f"  {phi:5.2f} | {Tg4:9.5f} {m4:7.2f} | {Tg16:9.5f} {m16:8.2f} {s16['r_cage']:6.2f} {s16['Z']:5.1f} {s16['FB']:5.1f} {s16['Fel']:5.1f}")

    # Assert smooth strong-to-fragile crossover AND breaching Theorem 2's lower bound!
    assert m16_map[0.64] < 22.0 < th2_bound_16, "Direct full-S(k) ECNLE must breach Theorem 2 bound for strong phi=0.64"
    assert m16_map[0.80] > m16_map[0.76] > m16_map[0.72] > m16_map[0.64], "Fragility must rise under compression"
    assert m4_map[0.80] > m4_map[0.72] > m4_map[0.64]
    print("  [PASS] Suite 5 assertions passed (strong-to-fragile crossover breaching Theorem 2 bound verified!).\n")


# =============================================================================
# Suite 6: Benchmark 3 — Independent Equilibrium MD Validation (BW, KA-LJ/WCA, SW)
# =============================================================================

MD_PAYLOAD_B64 = (
    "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"
)


def sw_potential_and_forces_numpy(pos, L, lam):
    """Exact pure-numpy Stillinger-Weber 2-body + 3-body potential and forces (for live gradient certification)."""
    A = 7.049556277
    B = 0.6022245584
    a = 1.80
    gam = 1.20
    cos0 = -1.0 / 3.0
    N = pos.shape[0]
    f = np.zeros_like(pos)
    pe = 0.0
    nbs = [[] for _ in range(N)]
    for i in range(N - 1):
        for j in range(i + 1, N):
            dvec = pos[j] - pos[i]
            dvec -= L * np.round(dvec / L)
            r = float(np.linalg.norm(dvec))
            if r < a:
                rm = r - a
                ex = np.exp(1.0 / rm)
                br4 = B / (r ** 4)
                pe += A * (br4 - 1.0) * ex
                dv2 = A * (-4.0 * br4 / r - (br4 - 1.0) / (rm * rm)) * ex
                fij = (dv2 / r) * dvec
                f[i] += fij
                f[j] -= fij
                nbs[i].append((j, dvec, r))
                nbs[j].append((i, -dvec, r))
    for i in range(N):
        lst = nbs[i]
        for u in range(len(lst) - 1):
            j, r1v, r1 = lst[u]
            rm1 = r1 - a
            ex1 = np.exp(gam / rm1)
            dex1 = -gam / (rm1 * rm1)
            u1 = r1v / r1
            for v in range(u + 1, len(lst)):
                k_idx, r2v, r2 = lst[v]
                rm2 = r2 - a
                ex2 = np.exp(gam / rm2)
                dex2 = -gam / (rm2 * rm2)
                u2 = r2v / r2
                cth = float(np.dot(u1, u2))
                dcos = cth - cos0
                e12 = lam * ex1 * ex2
                h = e12 * dcos * dcos
                pe += h
                g1 = h * dex1 * u1 + 2.0 * e12 * dcos * (u2 - cth * u1) / r1
                g2 = h * dex2 * u2 + 2.0 * e12 * dcos * (u1 - cth * u2) / r2
                f[j] -= g1
                f[k_idx] -= g2
                f[i] += g1 + g2
    return f, pe


def run_suite6_md_validation():
    print("=" * 78)
    print("SUITE 6: Independent Equilibrium MD Static-Structure & Unbiased Triplet Validation")
    print("=" * 78)
    # 6A. Live certification of exact 3-body Stillinger-Weber force gradient in pure numpy
    rng = np.random.default_rng(7)
    pos0 = rng.uniform(0.0, 4.0, (12, 3))
    f0, _ = sw_potential_and_forces_numpy(pos0, 4.0, 23.15)
    eps_fd = 1e-6
    max_fd_err = 0.0
    for i in range(4):
        for d in range(3):
            pp = pos0.copy()
            pp[i, d] += eps_fd
            pm = pos0.copy()
            pm[i, d] -= eps_fd
            _, pep = sw_potential_and_forces_numpy(pp, 4.0, 23.15)
            _, pem = sw_potential_and_forces_numpy(pm, 4.0, 23.15)
            max_fd_err = max(max_fd_err, abs(-(pep - pem) / (2.0 * eps_fd) - f0[i, d]))
    print(f"  6A. Live pure-numpy Stillinger-Weber 3-body force gradient check: max err = {max_fd_err:.3e}")
    assert max_fd_err < 1e-7

    # Load embedded equilibrium MD static correlation spectra & independent dynamical observables
    raw = zlib.decompress(base64.b64decode(MD_PAYLOAD_B64))
    md = np.load(io.BytesIO(raw))

    # 6B. Binary Harmonic Spheres (phi = 0.64, 0.72, 0.80) & Kob-Andersen 80:20 LJ vs WCA
    print("\n  6B. Direct Multi-Component S_{ab}(k,T) ECNLE vs Independent MD Dynamics (BW & KA-LJ/WCA):")
    k_vec = np.linspace(0.5, 20.0, 80)
    v_bw = (np.pi / 12.0) * (1.0 + 1.4 ** 3)
    configs = [
        ('BW_0.64', np.array([0.5 * 0.64 / v_bw] * 2), 1, [1.55, 1.65]),
        ('BW_0.72', np.array([0.5 * 0.72 / v_bw] * 2), 1, [1.55, 1.65]),
        ('BW_0.80', np.array([0.5 * 0.80 / v_bw] * 2), 1, [1.55, 1.65]),
        ('KA_LJ',   np.array([0.8 * 1.2, 0.2 * 1.2]), 0, [1.45, 1.35]),
        ('KA_WCA',  np.array([0.8 * 1.2, 0.2 * 1.2]), 0, [1.45, 1.35]),
    ]
    md_summary = {}
    for name, rho_vec, sp_t, rc_fix in configs:
        Ts = md[f'{name}_Ts']
        tau = md[f'{name}_tau']
        D = md[f'{name}_D']
        f2 = md[f'{name}_f2']
        lap = md[f'{name}_lap']
        S_all = md[f'{name}_S'].astype(np.float64)
        nu = len(rho_vec)
        rho_tot = np.sum(rho_vec)
        x_vec = rho_vec / rho_tot
        sq_rho = np.sqrt(rho_vec)

        lt_pred, fb_l, fel_l = [], [], []
        for it, T in enumerate(Ts):
            Stil_raw = S_all[it].transpose(2, 0, 1)
            valid = np.all(np.diagonal(Stil_raw, axis1=1, axis2=2) > 1e-3, axis=1) & (k_vec >= 1.2) & (k_vec <= 16.0)
            kk = k_vec[valid]
            Stil = 0.5 * (Stil_raw[valid] + Stil_raw[valid].transpose(0, 2, 1))
            evals, evecs = np.linalg.eigh(Stil)
            evals = np.maximum(evals, 0.02)
            inv_lam = 1.0 / evals
            Stil_inv = np.einsum('mij,mj,mkj->mik', evecs, inv_lam, evecs)
            Ctil = np.eye(nu)[None, :, :] - Stil_inv

            sp_out = []
            for alpha in range(nu):
                w = Ctil[:, alpha, :] / sq_rho[alpha]
                uTw = np.einsum('mga,mg->ma', evecs, w)
                A2 = (kk[:, None] ** 2) * (1.0 + inv_lam) / 6.0
                W2 = (1.0 / (2.0 * np.pi ** 2)) * (kk[:, None] ** 2) * (uTw ** 2) * evals / (1.0 + inv_lam)

                def F(x):
                    return -3.0 * np.log(x) - np.trapezoid(np.sum(W2 * np.exp(-A2 * x ** 2), axis=1), kk)

                def dF(x):
                    return -3.0 / x + 2.0 * x * np.trapezoid(np.sum(W2 * A2 * np.exp(-A2 * x ** 2), axis=1), kk)

                def d2F(x):
                    return 3.0 / x ** 2 + 2.0 * np.trapezoid(
                        np.sum(W2 * A2 * (1.0 - 2.0 * A2 * x ** 2) * np.exp(-A2 * x ** 2), axis=1), kk
                    )

                rs = np.geomspace(1e-3, 1.2, 250)
                dfs = np.array([dF(x) for x in rs])
                idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
                if len(idx) < 2:
                    sp_out.append(None)
                else:
                    rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
                    rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
                    sp_out.append((F(rB) - F(rL), d2F(rL), -d2F(rB), rB - rL))

            if any(s is None for s in sp_out):
                lt_pred.append(np.nan)
                fb_l.append(0.0)
                fel_l.append(0.0)
            else:
                K0_mix = sum(x_vec[a] * sp_out[a][1] for a in range(nu))
                FB, K0, KB, dr_j = sp_out[sp_t]
                rc = rc_fix[sp_t]
                dr_e = (3.0 / 32.0) * (dr_j ** 2 / rc)
                Fel = 2.0 * np.pi * rho_tot * K0_mix * (rc ** 3) * (dr_e ** 2)
                lt = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
                lt_pred.append(lt)
                fb_l.append(FB)
                fel_l.append(Fel)

        lt_pred = np.array(lt_pred)
        lDi = np.log10(1.0 / D)
        ltau = np.log10(tau)
        ok = np.isfinite(lt_pred) & np.isfinite(lDi)
        r_D = float(np.corrcoef(lt_pred[ok], lDi[ok])[0, 1])
        ok_t = np.isfinite(lt_pred) & np.isfinite(ltau)
        r_tau = float(np.corrcoef(lt_pred[ok_t], ltau[ok_t])[0, 1]) if np.sum(ok_t) >= 3 else np.nan
        xD = Ts[ok][-1] / Ts[ok]
        sl_p = float(np.polyfit(xD[-4:], lt_pred[ok][-4:], 1)[0])
        sl_D = float(np.polyfit(xD[-4:], lDi[ok][-4:], 1)[0])
        yvon_err = float(np.max(np.abs((f2 / (3.0 * Ts)) - (lap / 3.0)) / (lap / 3.0)))
        md_summary[name] = (sl_p, sl_D, r_D, r_tau, lt_pred, fb_l, fel_l, yvon_err)
        print(f"    {name:7s} | Yvon_err={yvon_err*100:4.2f}% | r(pred,1/D)={r_D:.4f} | r(pred,tau)={r_tau:.4f} | Angell slope: pred={sl_p:.2f}, MD(1/D)={sl_D:.2f}")
        assert yvon_err < 0.02, f"Equilibrium Yvon check failed for {name}"

    # Verify BW monotonic fragility increase in BOTH zero-fit theory AND independent MD!
    assert md_summary['BW_0.80'][0] > md_summary['BW_0.72'][0] > md_summary['BW_0.64'][0]
    assert md_summary['BW_0.80'][1] > md_summary['BW_0.72'][1] > md_summary['BW_0.64'][1]
    assert md_summary['BW_0.64'][3] > 0.99 and md_summary['BW_0.80'][2] > 0.99
    # Verify KA-LJ > KA-WCA in BOTH fragility slope AND matched-T barrier (T=0.44 LJ vs T=0.42 WCA)!
    assert md_summary['KA_LJ'][0] > md_summary['KA_WCA'][0]
    assert md_summary['KA_LJ'][1] > md_summary['KA_WCA'][1]
    lj_T044 = md_summary['KA_LJ'][4][-1]   # T=0.44
    wca_T042 = md_summary['KA_WCA'][4][3]  # T=0.42
    print(f"    KA matched-T test: KA_LJ(T=0.44) ltau_pred={lj_T044:+.2f} (FB+Fel={md_summary['KA_LJ'][5][-1]+md_summary['KA_LJ'][6][-1]:.2f}) vs KA_WCA(T=0.42) ltau_pred={wca_T042:+.2f} (FB+Fel={md_summary['KA_WCA'][5][3]+md_summary['KA_WCA'][6][3]:.2f})")
    assert lj_T044 > wca_T042 + 0.5, "Direct multi-component S(k) must predict KA_LJ slower than KA_WCA"

    # 6C. Strong Tetrahedral Networks (Stillinger-Weber lambda=23.15 & 18.75): Pair Failure vs Unbiased Split-Half Triplet c3 Rescue!
    print("\n  6C. Strong Tetrahedral Networks (Stillinger-Weber MD, Unbiased Split-Half Triplet c3):")
    for name, rho in [('SW_23.15', 0.48), ('SW_18.75', 0.52)]:
        Ts = md[f'{name}_Ts']
        k1 = md[f'{name}_k1d']
        S1 = md[f'{name}_S1d']
        qe = md[f'{name}_qedges']
        S3A = md[f'{name}_S3A'].astype(np.float64)
        S3B = md[f'{name}_S3B'].astype(np.float64)
        S3cA = md[f'{name}_S3cA'].astype(np.float64)
        S3cB = md[f'{name}_S3cB'].astype(np.float64)
        cnt = md[f'{name}_S3cnt'].astype(np.float64)
        tau = md[f'{name}_tau']
        D = md[f'{name}_D']
        smax = md[f'{name}_Smax3D']
        qm = 0.5 * (qe[:-1] + qe[1:])
        dq = qe[1] - qe[0]
        mum = np.linspace(-1.0 + 1.0 / 6.0, 1.0 - 1.0 / 6.0, 6)
        dmu = 2.0 / 6.0
        print(f"    --- {name} (rho={rho:.2f}, N=128) ---")
        for it, T in enumerate(Ts):
            Sk = np.maximum(S1[it], 0.05)
            rck = 1.0 - 1.0 / Sk
            Sq = np.interp(qm, k1, Sk)
            valid = cnt[it] > 5
            c3A = np.where(valid, S3A[it] / np.maximum(S3cA[it], 1e-4) - 1.0, 0.0)
            c3B = np.where(valid, S3B[it] / np.maximum(S3cB[it], 1e-4) - 1.0, 0.0)
            corr = float(np.corrcoef(c3A[valid], c3B[valid])[0, 1])

            A2 = k1 ** 2 * (1.0 + 1.0 / Sk) / 6.0
            W2 = (1.0 / (2.0 * np.pi ** 2 * rho)) * k1 ** 2 * (rck ** 2 * Sk) / (1.0 + 1.0 / Sk)
            Q, P, MU = np.meshgrid(qm, qm, mum, indexing='ij')
            SQ, SP, _ = np.meshgrid(Sq, Sq, mum, indexing='ij')
            K2 = np.maximum(Q ** 2 + P ** 2 + 2.0 * Q * P * MU, 0.01)
            A3 = (K2 + Q ** 2 / SQ + P ** 2 / SP) / 6.0
            # Unbiased split-half cross-product estimator E[c3_A * c3_B] = (c3_true)^2!
            W3 = (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q ** 2 * P ** 2) * K2 * SQ * SP * (c3A * c3B) / (6.0 * A3) * (dq * dq * dmu)
            M2 = 2.0 * np.trapezoid(W2 * A2, k1)
            M3 = 2.0 * np.sum(W3 * A3)

            def dF(x, w3f=1.0):
                return -3.0 / x + 2.0 * x * np.trapezoid(W2 * A2 * np.exp(-A2 * x ** 2), k1) + w3f * 2.0 * x * np.sum(W3 * A3 * np.exp(-A3 * x ** 2))

            def F(x, w3f=1.0):
                return -3.0 * np.log(x) - np.trapezoid(W2 * np.exp(-A2 * x ** 2), k1) - w3f * np.sum(W3 * np.exp(-A3 * x ** 2))

            def d2F(x):
                return 3.0 / x ** 2 + 2.0 * np.trapezoid(W2 * A2 * (1.0 - 2.0 * A2 * x ** 2) * np.exp(-A2 * x ** 2), k1) + 2.0 * np.sum(W3 * A3 * (1.0 - 2.0 * A3 * x ** 2) * np.exp(-A3 * x ** 2))

            rs = np.geomspace(0.01, 1.0, 250)
            i2 = np.where(np.diff(np.sign([dF(x, 0.0) for x in rs])) != 0)[0]
            i23 = np.where(np.diff(np.sign([dF(x, 1.0) for x in rs])) != 0)[0]
            fb = 0.0
            fel = 0.0
            if len(i23) >= 2:
                rL = brentq(lambda x: dF(x, 1.0), rs[i23[0]], rs[i23[0] + 1])
                rB = brentq(lambda x: dF(x, 1.0), rs[i23[1]], rs[i23[1] + 1])
                fb = F(rB, 1.0) - F(rL, 1.0)
                K0 = d2F(rL)
                fel = 2.0 * np.pi * rho * K0 * (1.55 ** 3) * ((3.0 / 32.0 * (rB - rL) ** 2 / 1.55) ** 2)
            assert len(i2) < 2, f"Pair-only NLE should fail to localize in {name}"
            assert smax[it] < 10.0, f"Sample must remain amorphous (no Bragg peaks): Smax3D={smax[it]}"
            ratio_el = (fel / fb) if fb > 0.05 else 0.0
            print(f"      T={T:.3f} | Smax3D={smax[it]:4.2f} | tau={tau[it]:5.2f} 1/D={1/D[it]:6.1f} | corr_AB={corr:+.2f} | M2={M2:5.1f} M3={M3:5.1f} | pair_loc=False | FB(2+3)={fb:4.2f} Fel={fel:5.3f} (Fel/FB={ratio_el*100:4.1f}%)")
            if it == len(Ts) - 1:
                assert corr > 0.85, f"Expected strong split-half triplet correlation at lowest T: {corr}"
                assert fb > 0.25, f"Expected triplet c3 to rescue localization at lowest T: FB={fb}"
                assert ratio_el < 0.06, f"Expected collective elasticity strongly suppressed in tetrahedral network: {ratio_el}"

    print("  [PASS] Suite 6 assertions passed.\n")


def main():
    t0 = time.time()
    run_suite1_theorem1()
    bounds = run_suite2_theorem2()
    run_suite3_theorem3()
    run_suite4_ipl_ry(hs_mP_16=bounds[(1.3, 1.0, 16.0)][1])
    run_suite5_bw_hnc(th2_bound_16=bounds[(1.3, 1.0, 16.0)][0])
    run_suite6_md_validation()
    print("=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t0:.2f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
