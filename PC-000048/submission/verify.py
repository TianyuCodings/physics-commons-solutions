#!/usr/bin/env python3
"""
Verification script for PC-000048:
Universality of free fall for dark matter and ordinary matter.

Strictly offline, pure Python 3 + numpy + scipy.
Reproduces and asserts every theoretical identity, ODE validation, and empirical
bound reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize, root
from scipy.special import hyp2f1


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# SECTION 1: EXACT COVARIANT SUBHORIZON PERTURBATION THEORY & GAUGE-ARTIFACT PROOF
# Corrects Costa et al. (2026, JCAP 06, 055, Eqs. 2.13/2.15/A.22) and
# Gomez-Valent et al. (2026, PRD 114, 043540, Eqs. 16-17).
# ==============================================================================
def run_section_1():
    banner("SECTION 1: COVARIANT FINITE-RANGE PERTURBATIONS & SYNCHRONOUS-GAUGE PROOF")

    def run_gauge_benchmark(name, V_fn, a_i, a_f, k_val, g_val, phi_i, phip_i):
        N_i, N_f = np.log(a_i), np.log(a_f)
        f_b0, f_c0 = 0.2, 0.8
        rho_b_i = 3.0 * f_b0 * a_i**(-3)
        rho_c_i = 3.0 * f_c0 * a_i**(-3)

        def bg(N, phi, phip):
            a = np.exp(N)
            rho_b = rho_b_i * (a_i / a)**3
            rho_c = rho_c_i * (a_i / a)**3 * np.exp(g_val * (phi - phi_i))
            V, Vp, Vpp = V_fn(phi)
            H2 = (rho_b + rho_c + V) / (3.0 - 0.5 * phip**2)
            H = np.sqrt(H2)
            dlnH_dN = -0.5 * (rho_b + rho_c) / H2 - 0.5 * phip**2
            phipp = -(3.0 + dlnH_dN) * phip - (Vp + g_val * rho_c) / H2
            return a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp

        # Exact relativistic Conformal Newtonian Gauge (pi^S=0 -> Phi=Psi):
        def rhs_N(N, y):
            phi, phip, dnc, thc, db, thb, Phi, dphi, dphip = y
            a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp = bg(N, phi, phip)
            calH = a * H
            dlncalH_dN = 1.0 + dlnH_dN
            dPhi_dN = -Phi - 0.5 * (a / k_val)**2 * (rho_c * thc + rho_b * thb) + 0.5 * phip * dphi
            ddnc_dN = thc + 3.0 * dPhi_dN
            dthc_dN = -(1.0 + g_val * phip + dlncalH_dN) * thc - (k_val / calH)**2 * (Phi + g_val * dphi)
            ddb_dN = thb + 3.0 * dPhi_dN
            dthb_dN = -(1.0 + dlncalH_dN) * thb - (k_val / calH)**2 * Phi
            ddphip_dN = (-(3.0 + dlnH_dN) * dphip
                         - ((k_val / calH)**2 + Vpp / H2) * dphi
                         - (g_val * rho_c / H2) * (dnc + g_val * dphi)
                         + 4.0 * phip * dPhi_dN
                         - 2.0 * ((Vp + g_val * rho_c) / H2) * Phi)
            return [phip, phipp, ddnc_dN, dthc_dN, ddb_dN, dthb_dN, dPhi_dN, dphip, ddphip_dN]

        def constraint_00(N, y):
            phi, phip, dnc, thc, db, thb, Phi, dphi, dphip = y
            a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp = bg(N, phi, phip)
            calH = a * H
            dPhi_dN = -Phi - 0.5 * (a / k_val)**2 * (rho_c * thc + rho_b * thb) + 0.5 * phip * dphi
            drho = rho_c * (dnc + g_val * dphi) + rho_b * db + H2 * phip * dphip - H2 * phip**2 * Phi + Vp * dphi
            lhs = a**2 * drho
            rhs = (-6.0 * calH**2 - 2.0 * k_val**2) * Phi - 6.0 * calH**2 * dPhi_dN
            return abs(lhs - rhs) / (abs(lhs) + abs(rhs) + 1e-30)

        # Exact relativistic Baryon-Comoving Synchronous Gauge (E=0, F=0, thb_S=0):
        def rhs_S(N, y):
            phi, phip, dncS, thcS, dbS, psi_hat, dphiS, dphipS = y
            a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp = bg(N, phi, phip)
            calH = a * H
            dlncalH_dN = 1.0 + dlnH_dN
            ddbS_dN = -psi_hat
            ddncS_dN = thcS - psi_hat
            dthcS_dN = -(1.0 + g_val * phip + dlncalH_dN) * thcS - (k_val / calH)**2 * g_val * dphiS
            drho_3dP = rho_c * (dncS + g_val * dphiS) + rho_b * dbS + 4.0 * H2 * phip * dphipS - 2.0 * Vp * dphiS
            dpsi_hat_dN = -(1.0 + dlncalH_dN) * psi_hat - 0.5 * drho_3dP / H2
            ddphipS_dN = (-(3.0 + dlnH_dN) * dphipS
                          - ((k_val / calH)**2 + Vpp / H2) * dphiS
                          - (g_val * rho_c / H2) * (dncS + g_val * dphiS)
                          - phip * psi_hat)
            return [phip, phipp, ddncS_dN, dthcS_dN, ddbS_dN, dpsi_hat_dN, dphipS, ddphipS_dN]

        a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp = bg(N_i, phi_i, phip_i)
        calH = a * H
        dnc0, db0, thc0, thb0 = 1e-3, 1e-3, 1e-3, 1e-3
        dphi0 = -(g_val * rho_c * dnc0) / ((k_val / a)**2 + Vpp)
        dphip0 = 0.0
        rhs_c = 3.0 * calH**2 * (a / k_val)**2 * (rho_c * thc0 + rho_b * thb0) - 3.0 * calH**2 * phip_i * dphi0
        lhs_c = a**2 * (rho_c * (dnc0 + g_val * dphi0) + rho_b * db0 + H2 * phip_i * dphip0 + Vp * dphi0)
        Phi0 = (lhs_c - rhs_c) / (a**2 * H2 * phip_i**2 - 2.0 * k_val**2)
        y0_N = [phi_i, phip_i, dnc0, thc0, db0, thb0, Phi0, dphi0, dphip0]
        dy0_N = rhs_N(N_i, y0_N)

        # Exact gauge transformation N -> S (xi^0 = -alpha = -(calH/k^2)*thb):
        calH_alpha = (calH / k_val)**2 * thb0
        d_calH_alpha = dlnH_dN * calH_alpha - Phi0
        y0_S = [
            phi_i, phip_i,
            dnc0 - 3.0 * calH_alpha,
            thc0 - thb0,
            db0 - 3.0 * calH_alpha,
            -(dy0_N[4] - 3.0 * d_calH_alpha),
            dphi0 + phip_i * calH_alpha,
            dphip0 + phipp * calH_alpha + phip_i * d_calH_alpha,
        ]

        sol_N = solve_ivp(rhs_N, [N_i, N_f], y0_N, method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)
        sol_S = solve_ivp(rhs_S, [N_i, N_f], y0_S, method="DOP853", rtol=1e-12, atol=1e-14)
        max_c00 = max(constraint_00(N, sol_N.sol(N)) for N in np.linspace(N_i, N_f, 25))

        bgf = bg(N_f, sol_N.y[0, -1], sol_N.y[1, -1])
        calH_f = bgf[0] * bgf[6]
        calH_alpha_f = (calH_f / k_val)**2 * sol_N.y[5, -1]
        dnc_gerr = abs((sol_S.y[2, -1] + 3.0 * calH_alpha_f) - sol_N.y[2, -1]) / abs(sol_N.y[2, -1])
        dr_N = sol_N.y[2, -1] - sol_N.y[4, -1]
        dr_S = sol_S.y[2, -1] - sol_S.y[4, -1]
        dr_gerr = abs(dr_N - dr_S) / abs(dr_N)

        assert max_c00 < 1e-11, f"00-constraint failed: {max_c00}"
        assert dnc_gerr < 1e-12, f"N-S dnc gauge mismatch: {dnc_gerr}"
        assert dr_gerr < 1e-11, f"N-S dr gauge mismatch: {dr_gerr}"

        # Compare QSA systems (Corrected vs Costa 2026 Eq. 2.13 vs Gomez-Valent 2026 Eq. 16):
        y0_qsa = [phi_i, phip_i, dnc0, dy0_N[2], db0, dy0_N[4]]
        def run_qsa(mode):
            def rhs(N, y):
                phi, phip, dnc, dncp, db, dbp = y
                a, rho_b, rho_c, V, Vp, Vpp, H, H2, dlnH_dN, phipp = bg(N, phi, phip)
                yk = 1.0 / (1.0 + (a**2 * Vpp) / k_val**2)
                theta = g_val * phip
                if mode == "corrected":
                    fric = theta * dncp
                elif mode == "costa26":
                    fric = theta * yk * dncp
                elif mode == "gv26":
                    fric = theta * dncp - theta * (1.0 - yk) * dbp
                ddncp = -(2.0 + dlnH_dN) * dncp - fric + (0.5 / H2) * (rho_c * (1.0 + 2.0 * g_val**2 * yk) * dnc + rho_b * db)
                ddbp = -(2.0 + dlnH_dN) * dbp + (0.5 / H2) * (rho_c * dnc + rho_b * db)
                return [phip, phipp, dncp, ddncp, dbp, ddbp]
            return solve_ivp(rhs, [N_i, N_f], y0_qsa, method="DOP853", rtol=1e-12, atol=1e-14)

        dr_corr  = run_qsa("corrected").y[2, -1] - run_qsa("corrected").y[4, -1]
        dr_costa = run_qsa("costa26").y[2, -1]   - run_qsa("costa26").y[4, -1]
        dr_gv    = run_qsa("gv26").y[2, -1]      - run_qsa("gv26").y[4, -1]
        e_corr  = (dr_corr  - dr_N) / abs(dr_N)
        e_costa = (dr_costa - dr_N) / abs(dr_N)
        e_gv    = (dr_gv    - dr_N) / abs(dr_N)
        print(f"  {name}")
        print(f"    00-constr={max_c00:.1e}, N<->S err: dnc={dnc_gerr:.1e}, dr={dr_gerr:.1e}")
        print(f"    dr exact={dr_N:+.6e} | Corr err={e_corr:+.3e} | Costa26 err={e_costa:+.3e} | GV26 err={e_gv:+.3e}")
        assert abs(e_corr) < 0.03
        assert abs(e_costa) > 5.0 * abs(e_corr)
        assert abs(e_gv) > 5.0 * abs(e_corr)
        return dr_N, dr_corr, dr_costa, dr_gv

    V_quad = lambda m: (lambda phi: (0.5 * m**2 * phi**2, m**2 * phi, m**2))
    V_rp   = lambda phi: (7.0 * (phi / 0.05)**(-2), -14.0 * (phi / 0.05)**(-2) / phi, 42.0 * (phi / 0.05)**(-2) / phi**2)

    drA = run_gauge_benchmark("A. Massive oscillating (half-cycle, m=2000, k=100, yk=0.0099)", V_quad(2000.0), 0.5, 0.5*np.exp(0.003), 100.0, 0.5, 0.0, 0.5)
    assert np.sign(drA[0]) == np.sign(drA[1]) and np.sign(drA[2]) == -np.sign(drA[0]) and np.sign(drA[3]) == -np.sign(drA[0])
    run_gauge_benchmark("B. Massive oscillating (~25 cycles, m=200, k=50, yk=0.20->0.06)", V_quad(200.0), 0.5, 1.0, 50.0, 0.2, 0.005, 0.0)
    run_gauge_benchmark("C. Monotonic Ratra-Peebles (g=+0.3, k=50)", V_rp, 0.5, 0.7, 50.0, +0.3, 0.05, 0.5)
    run_gauge_benchmark("D. Monotonic Ratra-Peebles (g=-0.3, k=50)", V_rp, 0.5, 0.7, 50.0, -0.3, 0.05, 0.5)

    # Verify exact EdS finite-range growth exponent, relative perturbation, and Bardeen potential non-cancellation!
    print("\n  EdS finite-range growth & Bardeen/Weyl potential non-cancellation (alpha=1e-4, fd=0.843):")
    fd = 0.843
    alpha = 1e-4
    theta = -fd * alpha  # flat-potential EdS mass drift
    f_phi = (1.0 / 3.0) * fd**2 * alpha  # nonclustering scalar kinetic fraction (w_phi=+1)
    Om_cb = 1.0 - f_phi
    dlnH_eds = -1.5 * (1.0 + f_phi)
    for yk in [0.0, 0.25, 0.5, 0.75, 1.0]:
        def rhs_eds(N, y):
            dc, dcp, db, dbp = y
            ddcp = -(2.0 + dlnH_eds + theta) * dcp + 1.5 * Om_cb * (fd * (1.0 + alpha * yk) * dc + (1.0 - fd) * db)
            ddbp = -(2.0 + dlnH_eds) * dbp + 1.5 * Om_cb * (fd * dc + (1.0 - fd) * db)
            return [dcp, ddcp, dbp, ddbp]
        sol = solve_ivp(rhs_eds, [0.0, 8.0], [1.0, 1.0, 1.0, 1.0], method="DOP853", rtol=1e-13, atol=1e-15)
        dc, dcp, db, dbp = sol.y[:, -1]
        dm = fd * dc + (1.0 - fd) * db
        dmp = fd * dcp + (1.0 - fd) * dbp
        dp_num = (dmp / dm) - 1.0
        dp_ana = (0.4 + 0.6 * yk) * fd**2 * alpha
        dr_num = (dc - db) / dm
        dr_ana = (2.0 / 3.0 + yk) * fd * alpha
        dlnPhi_num = dp_num + fd * theta
        dlnPhi_ana = -0.6 * (1.0 - yk) * fd**2 * alpha
        print(f"    y_k={yk:4.2f}: dp/(fd^2 a)={dp_num/(fd**2*alpha):.5f} (ana {0.4+0.6*yk:.5f}), "
              f"dr/(dm*fd*a)={dr_num/(fd*alpha):.5f} (ana {2/3+yk:.5f}), "
              f"dlnPhi/(fd^2 a)={dlnPhi_num/(fd**2*alpha):+.5f} (ana {-0.6*(1-yk):+.5f})")
        assert abs(dp_num - dp_ana) / (fd**2 * alpha) < 1e-3
        assert abs(dr_num - dr_ana) / (fd * alpha) < 2e-3
        assert abs(dlnPhi_num - dlnPhi_ana) / (fd**2 * alpha) < 1e-3


# ==============================================================================
# SECTION 2: FLAT-POTENTIAL CONFORMAL DRAG, NONLINEAR DECORRELATION, & MASSIVE SCALARS
# ==============================================================================
def run_section_2():
    banner("SECTION 2: CONFORMAL VELOCITY DRAG, FOURIER PROJECTION & MASSIVE SCALARS")
    h = 0.6736
    wb, wc = 0.02237, 0.1200
    og = 2.47298e-5
    orad = og * (1.0 + 0.22710731766 * 3.046)
    Ob0, Oc0, Or0 = wb / h**2, wc / h**2, orad / h**2
    Om0 = Ob0 + Oc0
    OL0 = 1.0 - Om0 - Or0
    fd0 = Oc0 / Om0

    H0_t0, _ = quad(lambda a: 1.0 / (a * np.sqrt(Or0 * a**(-4) + Om0 * a**(-3) + OL0)), 0.0, 1.0, epsrel=1e-13)
    def rhs_D(N, y):
        a = np.exp(N)
        E2 = Or0 * a**(-4) + Om0 * a**(-3) + OL0
        dlnE = (-2.0 * Or0 * a**(-4) - 1.5 * Om0 * a**(-3)) / E2
        return [y[1], -(2.0 + dlnE) * y[1] + 1.5 * (Om0 * a**(-3) / E2) * y[0]]
    sol_D = solve_ivp(rhs_D, [np.log(1e-4), 0.0], [1e-4, 1e-4], method="DOP853", rtol=1e-13, atol=1e-15)
    f0 = sol_D.y[1, -1] / sol_D.y[0, -1]
    ratio_exact = f0 * H0_t0
    ratio_sr = f0 / (3.0 - 1.5 * Om0)
    print(f"  Planck 2018 flat LCDM+rad: Om0={Om0:.6f}, fd0={fd0:.6f}, f0={f0:.6f}, H0*t0={H0_t0:.6f}")
    print(f"  First-integral drag/static = f0*(H0*t0) = {ratio_exact:.6f} (enhancement factor 1+ratio = {1+ratio_exact:.6f})")
    print(f"  Slow-roll (DF26 Sec. 6)    = {ratio_sr:.6f} (~21%); first-integral/slow-roll = {ratio_exact/ratio_sr:.4f}x")
    assert abs(ratio_exact - 0.500494) < 1e-4
    assert abs(ratio_sr - 0.2079) < 1e-3

    # Verify against full nonlinear coupled flat-potential KG ODE
    for beta in [1e-4, 0.01, 0.03, 0.05]:
        def rhs_kg(N, y):
            phi, phip = y
            a = np.exp(N)
            rr, rb = 3.0 * Or0 * a**(-4), 3.0 * Ob0 * a**(-3)
            rc = 3.0 * Oc0 * a**(-3) * np.exp(beta * phi)
            H2 = (rr + rb + rc + 3.0 * OL0) / (3.0 - 0.5 * phip**2)
            dlnH = (-2.0 * rr - 1.5 * (rb + rc) - 1.5 * H2 * phip**2) / (3.0 * H2)
            return [phip, -(3.0 + dlnH) * phip - beta * rc / H2]
        sol = solve_ivp(rhs_kg, [np.log(1e-6), 0.0], [0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-15)
        phi1, phip1 = sol.y[0, -1], sol.y[1, -1]
        rc1 = 3.0 * Oc0 * np.exp(beta * phi1)
        H2_1 = (3.0 * Or0 + 3.0 * Ob0 + rc1 + 3.0 * OL0) / (3.0 - 0.5 * phip1**2)
        Oc_act = rc1 / (3.0 * H2_1)
        rat_ode = (2.0 * f0 / (3.0 * Oc_act)) * (-phip1 / (2.0 * beta))
        print(f"    Full KG ODE beta={beta:.4f}: (-phip1/beta)={-phip1/beta:.6f} (ana {3*Oc0*H0_t0:.6f}), drag/static={rat_ode:.6f}")
        if beta == 1e-4:
            assert abs(rat_ode - ratio_exact) < 1e-5

    # Om0 insensitivity across [0.28, 0.33]
    vals_om = []
    for Om_t in [0.28, 0.2956, 0.3027, 0.3111, 0.315, 0.33]:
        ht, _ = quad(lambda a: 1.0 / (a * np.sqrt(Om_t * a**(-3) + 1.0 - Om_t)), 0.0, 1.0, epsrel=1e-12)
        sD = solve_ivp(lambda N, y: [y[1], -(2.0 - 1.5 * Om_t * np.exp(-3*N) / (Om_t * np.exp(-3*N) + 1 - Om_t)) * y[1]
                                     + 1.5 * (Om_t * np.exp(-3*N) / (Om_t * np.exp(-3*N) + 1 - Om_t)) * y[0]],
                       [np.log(1e-4), 0.0], [1e-4, 1e-4], method="DOP853", rtol=1e-12, atol=1e-14)
        vals_om.append((Om_t, (sD.y[1, -1] / sD.y[0, -1]) * ht))
    print("  Om0 insensitivity of f0*H0*t0:", ", ".join(f"{o:.3f}->{v:.4f}" for o, v in vals_om))
    assert all(0.484 < v < 0.509 for _, v in vals_om)

    # Fourier-space projection factor kappa_proj(lambda_C; R_s, k_v) using Eisenstein-Hu (1998) P(k)
    Om_eh, Ob_eh, h_eh, ns_eh, sig8_eh = 0.315, 0.0493, 0.674, 0.965, 0.811
    def T_EH98(k_h):
        om, ob = Om_eh * h_eh**2, Ob_eh * h_eh**2
        s = 44.5 * np.log(9.83 / om) / np.sqrt(1.0 + 10.0 * ob**0.75)
        aG = 1.0 - 0.328 * np.log(431.0 * om) * (Ob_eh / Om_eh) + 0.38 * np.log(22.3 * om) * (Ob_eh / Om_eh)**2
        Geff = Om_eh * h_eh * (aG + (1.0 - aG) / (1.0 + (0.43 * k_h * h_eh * s)**4))
        q = k_h * (2.7255 / 2.7)**2 / Geff
        L0 = np.log(2.0 * np.e + 1.8 * q)
        C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
        return L0 / (L0 + C0 * q * q)

    lnk = np.linspace(np.log(3.34e-4), np.log(50.0), 6000)
    k = np.exp(lnk)
    Pk_lin = k**ns_eh * T_EH98(k)**2
    W_th = lambda x: np.where(x < 1e-4, 1.0 - x*x/10.0, 3.0 * (np.sin(x) - x * np.cos(x)) / x**3)
    Pk_lin *= (sig8_eh**2) / np.trapezoid(k**3 * Pk_lin * W_th(k * 8.0)**2 / (2.0 * np.pi**2), lnk)
    P_nl = Pk_lin * (1.0 + (k / 0.25)**1.4 / (1.0 + (k / 2.0)**0.8))

    k_lam8 = 1.0 / (8.0 * h_eh)
    print("\n  Fourier velocity-force projection kappa_proj at lambda_C = 8.0 Mpc:")
    for R_s in [1.0, 2.7]:
        W2 = np.exp(-(k * R_s)**2)
        kp_lin = np.trapezoid(k**3 * Pk_lin * W2 / (k**2 + k_lam8**2), lnk) / np.trapezoid(k**3 * Pk_lin * W2 * k**2 / (k**2 + k_lam8**2)**2, lnk)
        assert kp_lin > 1.0
        for kv in [0.20, 0.30, 0.50]:
            Dv = np.exp(-(k / kv)**2)
            kp_nl = np.trapezoid(k**3 * Pk_lin * Dv * W2 / (k**2 + k_lam8**2), lnk) / np.trapezoid(k**3 * P_nl * W2 * k**2 / (k**2 + k_lam8**2)**2, lnk)
            kp_ml = np.trapezoid(k**3 * Pk_lin * Dv * W2 / k**2, lnk) / np.trapezoid(k**3 * P_nl * W2 / k**2, lnk)
            print(f"    R_s={R_s:3.1f} Mpc/h, k_v={kv:.2f} h/Mpc: lin={kp_lin:.3f}, NL(8Mpc)={kp_nl:.3f}, NL(massless)={kp_ml:.3f}")

    # Flat-potential tightened warp bounds (Desmond & Ferreira 2026 published static: fid 7.647e-4, masked 7.286e-4, cons 1.6455e-3):
    print("\n  Tightened flat-potential warp bounds (lambda_C >= 8 Mpc):")
    for lbl, kp in [("Static only (DF26)", 0.0), ("Pessimistic NL (kp=0.32)", 0.32), ("Conservative NL (kp=0.45)", 0.45), ("Linear drag (kp=1.00)", 1.0)]:
        eta = 1.0 + kp * ratio_exact
        print(f"    {lbl:<26} (eta={eta:.4f}): fid_unm={7.647e-4/eta:.6f}, fid_mask={7.286e-4/eta:.6f}, cons={1.6455e-3/eta:.6f} (|b|<{np.sqrt(1.6455e-3/(2*eta)):.4f})")

    # Massive oscillating scalar (Bottaro et al. 2025 regime, zero initial misalignment):
    print("\n  Massive oscillating scalar (V=0.5*m^2*phi^2+Lambda, phi_i=0, dphi_i=0):")
    c_H0 = 299792.458 / (100.0 * h)
    fac = f0 / (3.0 * Om0 * fd0)
    for m_val in [0.0, 1.0, 2.0, 3.0, 5.0, 10.0, 50.0, 100.0, 300.0]:
        def rhs_m(N, y):
            u, up = y
            a = np.exp(N)
            E2 = Or0 * a**(-4) + Om0 * a**(-3) + OL0
            dlnH = (-2.0 * Or0 * a**(-4) - 1.5 * Om0 * a**(-3)) / E2
            return [up, -(3.0 + dlnH) * up - (m_val**2 / E2) * u + 3.0 * (Oc0 * a**(-3) / E2)]
        sol = solve_ivp(rhs_m, [np.log(1e-6), 0.0], [0.0, 0.0], method="DOP853", rtol=1e-10, atol=1e-12, max_step=0.05/max(1.0, m_val/5.0))
        u0, up0 = sol.y[0, -1], sol.y[1, -1]
        u_eq = 3.0 * Oc0 / m_val**2 if m_val > 0 else 0.0
        up_env = np.sqrt(up0**2 + (m_val * (u0 - u_eq))**2) if m_val > 0 else up0
        lam = c_H0 / m_val if m_val > 0 else np.inf
        T_gyr = 2.0 * np.pi * 14.514 / m_val if m_val > 0 else np.inf
        # Disk dynamical response R_dyn = [(1 - (w/w0)^2)^2 + (2*zeta*w/w0)^2]^(-1/2) with w0 = 2*pi / 0.1 Gyr, zeta = 0.5:
        w_ratio = (0.1 / T_gyr) if m_val > 0 else 0.0
        R_dyn = 1.0 / np.sqrt((1.0 - w_ratio**2)**2 + (2.0 * 0.5 * w_ratio)**2)
        print(f"    m/H0={m_val:5.1f} (lam={lam:7.1f} Mpc, T={T_gyr:6.2f} Gyr): drag/stat(t0)={fac*up0:+7.3f}, env={fac*up_env:6.3f}, R_dyn={R_dyn:.3f}")
        if m_val == 2.0:
            assert fac * up0 < -5.0 and fac * up_env > 10.0
        if m_val == 3.0:
            assert fac * up0 < -7.5

    print("  Disk vertical harmonic-oscillator response R_dyn(lambda_C) for tau_dyn=0.1 Gyr, zeta=0.5:")
    rdyn_list = []
    for lam_c in [44.5, 14.8, 8.0, 4.45, 2.0, 0.4]:
        T_c = 2.0 * np.pi * (lam_c / c_H0) * 14.514
        wr = 0.1 / T_c
        rd = 1.0 / np.sqrt((1.0 - wr**2)**2 + (2.0 * 0.5 * wr)**2)
        rdyn_list.append(f"lam={lam_c:4.1f}Mpc(T={T_c:.3f}Gyr)->{rd:.4f}")
    print("   ", ", ".join(rdyn_list))
    assert (1.0 / np.sqrt((1.0 - (0.1 / (2*np.pi*(0.4/c_H0)*14.514))**2)**2 + (0.1 / (2*np.pi*(0.4/c_H0)*14.514))**2)) < 0.01

    return ratio_exact, f0, Om0, fd0


# ==============================================================================
# SECTION 3: TWO-BRANCH COUPLED QUINTESSENCE & EXACT GOMEZ-VALENT (2026) MODELS
# ==============================================================================
def run_section_3():
    banner("SECTION 3: TWO-BRANCH COUPLED QUINTESSENCE & GOMEZ-VALENT (2026) BEST-FITS")
    omega_gamma = 2.469e-5
    omega_ur = omega_gamma * (1.0 + 0.2271073 * 2.0328)
    omega_nu_mass = 0.06 / 93.14

    def solve_cde(wb, wdm, H0, beta, alpha_pr, varphi_ini, wdm_tilde):
        h = H0 / 100.0
        Ob0, Odm0, Onu0, Or0 = wb / h**2, wdm / h**2, omega_nu_mass / h**2, omega_ur / h**2
        phi_ini = np.sqrt(3.0) * varphi_ini if varphi_ini is not None else 1.0
        N_i = np.log(1e-5)

        def integrate_given(V0, phi_end):
            def rhs(N, y):
                phi, phip = y
                a = np.exp(N)
                rho_r = 3.0 * Or0 * a**(-4)
                rho_nu = 3.0 * Onu0 * a**(-3) * np.sqrt(1.0 + (0.0088 / a)**2)
                P_nu = (rho_nu / 3.0) * ((0.0088 / a)**2 / (1.0 + (0.0088 / a)**2))
                rho_b = 3.0 * Ob0 * a**(-3)
                rho_dm = 3.0 * Odm0 * a**(-3) * np.exp(-beta * (phi - phi_end))
                V = V0 if alpha_pr == 0.0 else V0 * (phi / phi_ini)**(-alpha_pr)
                Vp = 0.0 if alpha_pr == 0.0 else -alpha_pr * V / phi
                H2 = (rho_r + rho_nu + rho_b + rho_dm + V) / (3.0 - 0.5 * phip**2)
                dlnH = -0.5 * ((4.0 / 3.0) * rho_r + rho_nu + P_nu + rho_b + rho_dm + H2 * phip**2) / H2
                return [phip, -(3.0 + dlnH) * phip + (-Vp + beta * rho_dm) / H2]
            return solve_ivp(rhs, [N_i, 0.0], [phi_ini, 0.0], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)

        V0_g = 3.0 * (1.0 - Ob0 - Odm0 - Onu0 - Or0)
        def resid(x):
            V0, phi_end = x
            if V0 <= 0:
                return [1e3, 1e3]
            sol = integrate_given(V0, phi_end)
            if not sol.success or sol.y[0, -1] <= 0:
                return [1e3, 1e3]
            phi1, phip1 = sol.y[0, -1], sol.y[1, -1]
            V1 = V0 if alpha_pr == 0.0 else V0 * (phi1 / phi_ini)**(-alpha_pr)
            H2_1 = (3.0 * Or0 + 3.0 * Onu0 * np.sqrt(1.0 + 0.0088**2) + 3.0 * Ob0
                    + 3.0 * Odm0 * np.exp(-beta * (phi1 - phi_end)) + V1) / (3.0 - 0.5 * phip1**2)
            return [H2_1 - 1.0, phi1 - phi_end]

        res = root(resid, [V0_g, phi_ini], tol=1e-11)
        assert res.success
        V0, phi1 = res.x
        sol = integrate_given(V0, phi1)
        phip1 = sol.y[1, -1]
        V1 = V0 if alpha_pr == 0.0 else V0 * (phi1 / phi_ini)**(-alpha_pr)
        rho_phi1 = 0.5 * phip1**2 + V1
        p_phi1 = 0.5 * phip1**2 - V1
        w_phi0 = p_phi1 / rho_phi1
        Ophi0 = rho_phi1 / 3.0

        Odm_t0 = wdm_tilde / h**2
        def w_de_at(N):
            a = np.exp(N)
            phi, phip = sol.sol(N)
            V = V0 if alpha_pr == 0.0 else V0 * (phi / phi_ini)**(-alpha_pr)
            rho_r = 3.0 * Or0 * a**(-4)
            rho_nu = 3.0 * Onu0 * a**(-3) * np.sqrt(1.0 + (0.0088 / a)**2)
            rho_b = 3.0 * Ob0 * a**(-3)
            rho_dm = 3.0 * Odm0 * a**(-3) * np.exp(-beta * (phi - phi1))
            H2 = (rho_r + rho_nu + rho_b + rho_dm + V) / (3.0 - 0.5 * phip**2)
            K = 0.5 * H2 * phip**2
            return (K - V) / (K + V + rho_dm - 3.0 * Odm_t0 * a**(-3))

        w0_t = w_de_at(0.0)
        da = 1e-4
        wa_t = -(w_de_at(0.0) - w_de_at(np.log(1.0 - da))) / da

        fd0 = Odm0 / (Ob0 + Odm0)
        def rhs_D(N, y):
            a = np.exp(N)
            phi, phip = sol.sol(N)
            V = V0 if alpha_pr == 0.0 else V0 * (phi / phi_ini)**(-alpha_pr)
            rho_r = 3.0 * Or0 * a**(-4)
            rho_nu = 3.0 * Onu0 * a**(-3) * np.sqrt(1.0 + (0.0088 / a)**2)
            P_nu = (rho_nu / 3.0) * ((0.0088 / a)**2 / (1.0 + (0.0088 / a)**2))
            rho_b = 3.0 * Ob0 * a**(-3)
            rho_dm = 3.0 * Odm0 * a**(-3) * np.exp(-beta * (phi - phi1))
            H2 = (rho_r + rho_nu + rho_b + rho_dm + V) / (3.0 - 0.5 * phip**2)
            dlnH = -0.5 * ((4.0 / 3.0) * rho_r + rho_nu + P_nu + rho_b + rho_dm + H2 * phip**2) / H2
            return [y[1], -(2.0 + dlnH) * y[1] + 1.5 * ((rho_b + rho_dm) / (3.0 * H2)) * y[0]]
        f0 = solve_ivp(rhs_D, [np.log(1e-3), 0.0], [1e-3, 1e-3], method="DOP853", rtol=1e-11, atol=1e-13)
        f0 = f0.y[1, -1] / f0.y[0, -1]

        theta0 = -beta * phip1
        a_stat = 2.0 * beta**2
        a_drag = -(2.0 * f0 / (3.0 * (Ob0 + Odm0) * fd0)) * theta0
        a_eff = a_stat + a_drag
        C_drag = (2.0 * f0 / (3.0 * (Ob0 + Odm0) * fd0)) * np.sqrt(3.0 * Ophi0)
        a_eff_id = 2.0 * beta**2 - np.sign(theta0) * abs(beta) * C_drag * np.sqrt(max(0.0, 1.0 + w_phi0))
        assert abs(a_eff - a_eff_id) < 1e-12
        return w0_t, wa_t, w_phi0, theta0, a_stat, a_drag, a_eff

    # Exact published Tables 5 & 6 of Gomez-Valent, Zheng & Amendola (2026, arXiv:2604.12032)
    cases = [
        ("PP: CDE_const",     0.02212, 0.1171, 68.69,  0.038, 0.00, None,  0.1180, -1.002, -0.005),
        ("PP: CDE_PR (b>0)",  0.02242, 0.1163, 68.17,  0.039, 1.08, 0.976, 0.1172, -0.960, -0.034),
        ("PP: CDE_PR (b<0)",  0.02232, 0.1185, 67.75, -0.051, 0.17, 0.381, 0.1172, -0.934, +0.034),
        ("DES: CDE_const",    0.02223, 0.1177, 68.47,  0.036, 0.00, None,  0.1180, -1.001, -0.002),
        ("DES: CDE_PR (b>0)", 0.02236, 0.1158, 67.79,  0.056, 1.65, 1.287, 0.1176, -0.943, -0.060),
        ("DES: CDE_PR (b<0)", 0.02234, 0.1172, 67.85, -0.029, 1.58, 1.517, 0.1176, -0.942, -0.093),
    ]
    print(f"  {'Model':<19} {'wt0(pub)':>14} {'w_phi0':>8} {'theta0':>9} {'2b^2':>8} {'a_eff(lin)':>11} {'z_lin':>7} {'z_NL45':>7} {'z_NL32':>7}")
    for name, wb, wdm, H0, beta, apr, vini, wt, w0p, wap in cases:
        w0_t, wa_t, w_phi0, th0, a_s, a_d, a_e = solve_cde(wb, wdm, H0, beta, apr, vini, wt)
        assert abs(w0_t - w0p) < 0.005, f"w0_tilde mismatch for {name}: {w0_t} vs {w0p}"
        # Two-sided Gaia-masked r-band warp measurement (DF26): (-1.741 +/- 3.091)e-4
        mu_m, sd_m = -1.74105e-4, 3.09137e-4
        z_lin  = (a_e - mu_m) / sd_m
        z_nl45 = (a_s + 0.45 * a_d - mu_m) / sd_m
        z_nl32 = (a_s + 0.32 * a_d - mu_m) / sd_m
        print(f"  {name:<19} {w0_t:+6.3f}({w0p:+6.3f}) {w_phi0:+8.4f} {th0:+9.5f} {a_s:+8.5f} {a_e:+11.5f} {z_lin:+6.1f}s {z_nl45:+6.1f}s {z_nl32:+6.1f}s")
        assert abs(z_lin) > 12.0
        if "b<0" in name:
            assert a_e < 0.0 and (a_s + 0.32 * a_d) < 0.0 and abs(z_nl32) > 7.5

    # Two-branch (|beta|, w_phi0) bounds & Branch II blind spot
    Om0, fd0, f0, Ophi0 = 0.313772, 0.842874, 0.525924, 0.686137
    C_drag = (2.0 * f0 / (3.0 * Om0 * fd0)) * np.sqrt(3.0 * Ophi0)
    print(f"\n  Two-branch exclusion & Branch II blind spot (C_drag = {C_drag:.5f}, conservative threshold 1.6455e-3):")
    amax = 1.64546e-3
    for kp in [1.0, 0.45]:
        print(f"    kappa_proj = {kp:.2f}:")
        for w0 in [-0.999, -0.990, -0.950, -0.900]:
            s = kp * C_drag * np.sqrt(1.0 + w0)
            b_I = (-s + np.sqrt(s**2 + 8.0 * amax)) / 4.0
            b_c = s / 2.0
            b3 = (s + np.sqrt(s**2 + 8.0 * amax)) / 4.0
            if s**2 > 8.0 * amax:
                b1 = (s - np.sqrt(s**2 - 8.0 * amax)) / 4.0
                b2 = (s + np.sqrt(s**2 - 8.0 * amax)) / 4.0
                sII = f"[0, {b1:.4f}] U [{b2:.4f}, {b3:.4f}] (cancel={b_c:.4f})"
            else:
                sII = f"[0, {b3:.4f}] (2b^2<={2*b3**2:.2e}, cancel={b_c:.4f})"
            print(f"      w_phi0={w0:6.3f}: Branch I |b|<={b_I:.4f} (2b^2<={2*b_I**2:.2e}) | Branch II {sII}")
    # Assert Branch II weakening at w_phi0=-0.999 (kp=1.0): 2*b3^2 > 2.5 * 1.6455e-3
    s999 = C_drag * np.sqrt(0.001)
    b3_999 = (s999 + np.sqrt(s999**2 + 8.0 * amax)) / 4.0
    assert 2.0 * b3_999**2 > 2.5 * amax


# ==============================================================================
# SECTION 4: JOINT EMPIRICAL LIKELIHOOD (PLANCK CMB + DESI DR2 BAO + SDSS WARPS)
# ==============================================================================
def run_section_4(ratio_exact):
    banner("SECTION 4: JOINT LIKELIHOOD (PLANCK COMPRESSED CMB + DESI DR2 BAO + SDSS WARPS)")
    C_KMS = 299792.458
    OMEGA_GAMMA = 2.47298e-5
    OMEGA_UR = OMEGA_GAMMA * (1.0 + 0.22710731766 * 2.0328)
    OMEGA_NU_MASS = 0.06 / 93.14
    A_NU_NR = (0.22710731766 * 1.0132 * OMEGA_GAMMA) / OMEGA_NU_MASS
    GL_X, GL_W = np.polynomial.legendre.leggauss(48)
    GL_X64, GL_W64 = np.polynomial.legendre.leggauss(64)

    # Exact DESI DR2 BAO Table IV (arXiv:2503.14738)
    DESI_BAO = [
        (0.295, "DV",  7.942, 0.075, None,   None,  None),
        (0.510, "MH", 13.588, 0.167, 21.863, 0.425, -0.459),
        (0.706, "MH", 17.351, 0.177, 19.455, 0.330, -0.404),
        (0.934, "MH", 21.576, 0.152, 17.641, 0.193, -0.416),
        (1.321, "MH", 27.601, 0.318, 14.176, 0.221, -0.434),
        (1.484, "MH", 30.512, 0.760, 12.817, 0.516, -0.500),
        (2.330, "MH", 38.988, 0.531,  8.632, 0.101, -0.431),
    ]
    # Exact Early-Universe Compressed Planck CMB Prior (arXiv:2503.14738 App. A Eqs. A.1-A.2)
    CMB_MU = np.array([0.01041, 0.02223, 0.14208])
    CMB_COV = 1e-9 * np.array([
        [ 0.006621,  0.12444, -1.1929],
        [ 0.12444,  21.344,   -94.001],
        [-1.1929,  -94.001,  1488.4],
    ])
    CMB_ICOV = np.linalg.inv(CMB_COV)

    def z_star_HS96(wb, wm):
        g1 = 0.0783 * wb**(-0.238) / (1.0 + 39.5 * wb**0.763)
        g2 = 0.560 / (1.0 + 21.1 * wb**1.81)
        return 1048.0 * (1.0 + 0.00124 * wb**(-0.738)) * (1.0 + g1 * wm**g2)

    def z_drag_HS96(wb, wm):
        b1 = 0.313 * wm**(-0.419) * (1.0 + 0.607 * wm**0.674)
        b2 = 0.238 * wm**0.223
        return 1291.0 * (wm**0.251 / (1.0 + 0.659 * wm**0.828)) * (1.0 + b1 * wb**b2)

    N_GRID = np.linspace(np.log(1e-6), 0.0, 281)
    DN = N_GRID[1] - N_GRID[0]
    A_GRID = np.exp(N_GRID)
    A_MID = np.exp(N_GRID[:-1] + 0.5 * DN)

    def rk4_phi(beta, wb, wc_ini, wV):
        if beta == 0.0:
            z = np.zeros_like(N_GRID)
            return z, z
        def deriv(a, phi, phip):
            a3 = a * a * a
            om_ur = OMEGA_UR / (a3 * a)
            r_nu = A_NU_NR / a
            om_nu = (OMEGA_NU_MASS / a3) * np.sqrt(1.0 + r_nu * r_nu)
            p_nu = (om_nu / 3.0) * (r_nu * r_nu / (1.0 + r_nu * r_nu))
            om_b = wb / a3
            om_c = (wc_ini / a3) * np.exp(beta * phi)
            E2 = (om_ur + om_nu + om_b + om_c + wV) / (1.0 - phip * phip / 6.0)
            dlnH = -1.5 * ((4.0 / 3.0) * om_ur + om_nu + p_nu + om_b + om_c + E2 * phip * phip / 3.0) / E2
            return phip, -(3.0 + dlnH) * phip - 3.0 * beta * om_c / E2
        n = len(N_GRID)
        phi_arr, phip_arr = np.zeros(n), np.zeros(n)
        phi, phip = 0.0, 0.0
        for i in range(n - 1):
            a0, am, a1 = A_GRID[i], A_MID[i], A_GRID[i + 1]
            k1p, k1v = deriv(a0, phi, phip)
            k2p, k2v = deriv(am, phi + 0.5 * DN * k1p, phip + 0.5 * DN * k1v)
            k3p, k3v = deriv(am, phi + 0.5 * DN * k2p, phip + 0.5 * DN * k2v)
            k4p, k4v = deriv(a1, phi + DN * k3p, phip + DN * k3v)
            phi  += (DN / 6.0) * (k1p + 2*k2p + 2*k3p + k4p)
            phip += (DN / 6.0) * (k1v + 2*k2v + 2*k3v + k4v)
            phi_arr[i + 1], phip_arr[i + 1] = phi, phip
        return phi_arr, phip_arr

    def eval_cosmo(alpha, wb, wc_ini, wV, cal_rs=1.0, cal_rd=1.0, use_dop853=False):
        beta = np.sqrt(max(0.0, alpha) / 2.0)
        if use_dop853 and beta > 0.0:
            def rhs(N, y):
                phi, phip = y
                a = np.exp(N)
                om_ur = OMEGA_UR * a**(-4)
                r_nu = A_NU_NR / a
                om_nu = OMEGA_NU_MASS * a**(-3) * np.sqrt(1.0 + r_nu**2)
                p_nu = (om_nu / 3.0) * (r_nu**2 / (1.0 + r_nu**2))
                om_b = wb * a**(-3)
                om_c = wc_ini * a**(-3) * np.exp(beta * phi)
                E2 = (om_ur + om_nu + om_b + om_c + wV) / (1.0 - phip**2 / 6.0)
                dlnH = -1.5 * ((4.0 / 3.0) * om_ur + om_nu + p_nu + om_b + om_c + E2 * phip**2 / 3.0) / E2
                return [phip, -(3.0 + dlnH) * phip - 3.0 * beta * om_c / E2]
            sol = solve_ivp(rhs, [np.log(1e-6), 0.0], [0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
            def eval_phi(a_arr):
                r = sol.sol(np.log(np.maximum(a_arr, 1e-6)))
                m = a_arr < 1e-6
                return np.where(m, 0.0, r[0]), np.where(m, 0.0, r[1])
        else:
            phi_arr, phip_arr = rk4_phi(beta, wb, wc_ini, wV)
            sp_phi = CubicSpline(N_GRID, phi_arr)
            sp_phip = CubicSpline(N_GRID, phip_arr)
            def eval_phi(a_arr):
                N_arr = np.log(np.maximum(a_arr, 1e-6))
                m = a_arr < 1e-6
                return np.where(m, 0.0, sp_phi(N_arr)), np.where(m, 0.0, sp_phip(N_arr))

        def H_vec(a_arr):
            phi, phip = eval_phi(a_arr)
            om_ur = OMEGA_UR * a_arr**(-4)
            om_nu = OMEGA_NU_MASS * a_arr**(-3) * np.sqrt(1.0 + (A_NU_NR / a_arr)**2)
            om_b = wb * a_arr**(-3)
            om_c = wc_ini * a_arr**(-3) * np.exp(beta * phi)
            E2 = (om_ur + om_nu + om_b + om_c + wV) / (1.0 - phip**2 / 6.0)
            return 100.0 * np.sqrt(E2)

        zs = z_star_HS96(wb, wb + wc_ini)
        for _ in range(2):
            phi_s = eval_phi(np.array([1.0 / (1.0 + zs)]))[0][0]
            wbc_star = wb + wc_ini * np.exp(beta * phi_s)
            zs = z_star_HS96(wb, wbc_star)
        zd = z_drag_HS96(wb, wbc_star)
        a_s, a_d = 1.0 / (1.0 + zs), 1.0 / (1.0 + zd)

        def gl_int(f, a0, a1, x=GL_X, w=GL_W):
            pts = 0.5 * (a1 - a0) * x + 0.5 * (a1 + a0)
            return 0.5 * (a1 - a0) * float(np.dot(w, f(pts)))

        def rs_int(a_top):
            def fn(u):
                a = u * u
                R_b = 3.0 * wb * a / (4.0 * OMEGA_GAMMA)
                return 2.0 * u * (C_KMS / np.sqrt(3.0 * (1.0 + R_b))) / (a * a * H_vec(a))
            return gl_int(fn, 0.0, np.sqrt(a_top), GL_X64, GL_W64)

        rs_star = cal_rs * rs_int(a_s)
        rd_val  = cal_rd * rs_int(a_d)
        DM_star = (gl_int(lambda N: C_KMS / (np.exp(N) * H_vec(np.exp(N))), np.log(a_s), np.log(0.25), GL_X64, GL_W64)
                   + gl_int(lambda a: C_KMS / (a * a * H_vec(a)), 0.25, 1.0, GL_X64, GL_W64))
        theta_star = rs_star / DM_star

        chi2_bao = 0.0
        a_prev, dm_cum = 1.0, 0.0
        for row in DESI_BAO:
            z = row[0]
            a_z = 1.0 / (1.0 + z)
            dm_cum += gl_int(lambda a: C_KMS / (a * a * H_vec(a)), a_z, a_prev)
            a_prev = a_z
            DH_z = C_KMS / H_vec(np.array([a_z]))[0]
            if row[1] == "DV":
                DV_z = (z * dm_cum**2 * DH_z)**(1.0 / 3.0)
                chi2_bao += ((DV_z / rd_val - row[2]) / row[3])**2
            else:
                d1, d2 = dm_cum / rd_val - row[2], DH_z / rd_val - row[4]
                s1, s2, r12 = row[3], row[5], row[6]
                chi2_bao += ((d1 / s1)**2 + (d2 / s2)**2 - 2.0 * r12 * (d1 / s1) * (d2 / s2)) / (1.0 - r12**2)

        d_cmb = np.array([theta_star, wb, wbc_star]) - CMB_MU
        chi2_cmb = float(d_cmb @ CMB_ICOV @ d_cmb)
        phi1 = eval_phi(np.array([1.0]))[0][0]
        H0 = H_vec(np.array([1.0]))[0]
        wc0 = wc_ini * np.exp(beta * phi1)
        Om0 = (wb + wc0 + OMEGA_NU_MASS) / (H0 / 100.0)**2
        return dict(chi2=chi2_bao + chi2_cmb, chi2_bao=chi2_bao, chi2_cmb=chi2_cmb,
                    rs_star=rs_star, rd=rd_val, theta_star=theta_star, H0=H0, Om0=Om0)

    # Calibrate HS96 sound-horizon prefactors to Planck 2018 CAMB (rs*=144.43, rd=147.09 at wb=0.02237, wc=0.1200, H0=67.36)
    wV_p18 = 0.6736**2 - 0.02237 - 0.1200 - OMEGA_NU_MASS * np.sqrt(1.0 + A_NU_NR**2) - OMEGA_UR
    r0 = eval_cosmo(0.0, 0.02237, 0.1200, wV_p18)
    cal_rs, cal_rd = 144.43 / r0["rs_star"], 147.09 / r0["rd"]
    # Verify RK4 vs DOP853 accuracy at alpha = 0.004
    chk_rk4 = eval_cosmo(0.004, 0.02223, 0.1200, 0.325, cal_rs, cal_rd, use_dop853=False)
    chk_dop = eval_cosmo(0.004, 0.02223, 0.1200, 0.325, cal_rs, cal_rd, use_dop853=True)
    rk4_diff = abs(chk_rk4["chi2"] - chk_dop["chi2"])
    print(f"  Calibration (Planck18 CAMB): cal_rs={cal_rs:.6f}, cal_rd={cal_rd:.6f}; RK4 vs DOP853 |dchi2|={rk4_diff:.2e}")
    assert rk4_diff < 1e-4

    # Profile chi2_cosmo(alpha) on 19 nodes in [0, 0.009] -> CubicSpline onto fine 1801-pt grid
    a_nodes = np.linspace(0.0, 0.009, 19)
    c_nodes = np.zeros_like(a_nodes)
    x_best_nodes = []
    x_g = np.array([0.02223, 0.11985, 0.318])
    bnds = [(0.018, 0.026), (0.09, 0.15), (0.20, 0.45)]
    for i, a_val in enumerate(a_nodes):
        res = minimize(lambda x: eval_cosmo(a_val, x[0], x[1], x[2], cal_rs, cal_rd)["chi2"],
                       x_g, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-8})
        x_g = res.x
        c_nodes[i] = res.fun
        x_best_nodes.append(res.x.copy())

    spl_cosmo = CubicSpline(a_nodes, c_nodes)
    # Cross-check spline accuracy at midpoint alpha = 0.00225
    res_mid = minimize(lambda x: eval_cosmo(0.00225, x[0], x[1], x[2], cal_rs, cal_rd)["chi2"],
                       x_best_nodes[4], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-8})
    spl_err = abs(float(spl_cosmo(0.00225)) - res_mid.fun)
    assert spl_err < 1e-3, f"Spline interp err too large: {spl_err}"

    alphas = np.linspace(0.0, 0.009, 1801)
    chi2_cosmo = spl_cosmo(alphas)
    i_min = int(np.argmin(chi2_cosmo))
    a_best = alphas[i_min]
    dchi2_cosmo = chi2_cosmo[i_min] - chi2_cosmo[0]
    res_bf = minimize(lambda x: eval_cosmo(a_best, x[0], x[1], x[2], cal_rs, cal_rd)["chi2"],
                      x_best_nodes[8], method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-8})
    info_bf = eval_cosmo(a_best, res_bf.x[0], res_bf.x[1], res_bf.x[2], cal_rs, cal_rd)

    p_c = np.exp(-0.5 * (chi2_cosmo - chi2_cosmo.min()))
    p_c /= np.trapezoid(p_c, alphas)
    mean_c = np.trapezoid(alphas * p_c, alphas)
    std_c = np.sqrt(np.trapezoid((alphas - mean_c)**2 * p_c, alphas))
    print(f"  Cosmo-only (CMB+DESI DR2 BAO): alpha_best={a_best:.5f}, mean={mean_c:.5f}+/-{std_c:.5f}, "
          f"dchi2={dchi2_cosmo:.2f} ({np.sqrt(-dchi2_cosmo):.2f}s), H0={info_bf['H0']:.2f}, Om0={info_bf['Om0']:.4f}")
    print("  [Clini et al. 2026 Table 1 published: 0.0037 +/- 0.0015, dchi2=-4.7 (2.2s), H0=68.92 +/- 0.41, Om=0.2956 +/- 0.0045]")
    assert abs(a_best - 0.00423) < 0.0001 and abs(dchi2_cosmo - (-4.57)) < 0.1

    # Exact published 8 Mpc marginalized warp log-posterior from Desmond & Ferreira (2026, Zenodo 10.5281/zenodo.23343105 corner_8mpc.npz)
    # 17-point exact table (step 1e-4 on [0, 0.0016], reproduces full 81-pt grid to max |dchi2| = 0.085)
    DG17 = np.array([0.0, 0.0001, 0.0002, 0.0003, 0.0004, 0.0005, 0.0006, 0.0007, 0.0008,
                     0.0009, 0.0010, 0.0011, 0.0012, 0.0013, 0.0014, 0.0015, 0.0016])
    CHI2_17 = np.array([0.0, 0.9088, 1.7911, 2.5777, 3.3276, 4.1153, 4.9896, 5.9011, 6.7724,
                        7.5687, 8.2746, 8.8548, 9.2835, 9.6034, 9.9327, 10.4165, 11.1627])
    slope_tail = (CHI2_17[-1] - CHI2_17[-3]) / (DG17[-1] - DG17[-3])
    # Conservative scale factor mapping corner_8mpc q95 (7.4837e-4) -> published conservative q95 (1.64546e-3)
    f_cons = 1.64546 / 0.74837

    def chi2_warp(x_arr, scale=1.0):
        xs = x_arr / scale
        out = np.interp(xs, DG17, CHI2_17)
        m = xs > DG17[-1]
        out[m] = CHI2_17[-1] + slope_tail * (xs[m] - DG17[-1])
        return out

    # Also cross-check with heavy-tailed Student-t parameterization fit to corner_8mpc (mu=-1.48e-4, s=2.11e-4, nu=3.957):
    def chi2_warp_t(x_arr, scale=1.0):
        xs = x_arr / scale
        mu_t, s_t, nu_t = -0.000148, 0.000211, 3.957
        return nu_t * np.log(1.0 + ((xs - mu_t) / s_t)**2 / nu_t) - nu_t * np.log(1.0 + ((0.0 - mu_t) / s_t)**2 / nu_t)

    print("\n  Joint Upper Bounds (68% & 95% CL) and Joint Delta chi2 vs LCDM:")
    print(f"  {'Cosmo + Warp Setup':<44} {'Drag':<12} | {'Warp95':>8} {'Joint68':>8} {'Joint95':>8} {'dchi2_j':>8}")
    cosmo_sets = [
        ("CMB+DR2 BAO (ODE)", chi2_cosmo),
        ("Clini26 DR2 BAO",   ((alphas - 0.0037) / 0.0015)**2),
        ("Clini26 FS+DR2",    ((alphas - 0.0043) / 0.0014)**2),
    ]
    for c_lbl, c_vec in cosmo_sets:
        for w_lbl, fn, sc in [("Fiducial", chi2_warp, 1.0), ("Conservative", chi2_warp, f_cons)]:
            for d_lbl, eta in [("static 1.00", 1.0), ("NL 1.225", 1.0 + 0.45 * ratio_exact), ("lin 1.5005", 1.0 + ratio_exact)]:
                cw = fn(eta * alphas, scale=sc)
                ct = c_vec + cw
                pw = np.exp(-0.5 * (cw - cw.min())); pw /= np.trapezoid(pw, alphas)
                cdfw = np.concatenate([[0.0], np.cumsum(0.5 * (pw[:-1] + pw[1:]) * np.diff(alphas))])
                w95 = float(np.interp(0.95, cdfw, alphas))
                pt = np.exp(-0.5 * (ct - ct.min())); pt /= np.trapezoid(pt, alphas)
                cdft = np.concatenate([[0.0], np.cumsum(0.5 * (pt[:-1] + pt[1:]) * np.diff(alphas))])
                j68 = float(np.interp(0.68, cdft, alphas))
                j95 = float(np.interp(0.95, cdft, alphas))
                dcj = float(ct.min() - ct[0])
                print(f"  {c_lbl + ' + ' + w_lbl:<44} {d_lbl:<12} | {w95:8.5f} {j68:8.5f} {j95:8.5f} {dcj:+8.3f}")
                if c_lbl == "CMB+DR2 BAO (ODE)" and d_lbl == "lin 1.5005":
                    assert dcj == 0.0
                    if w_lbl == "Fiducial":
                        assert 6.5e-4 < j95 < 7.3e-4
                    else:
                        assert 1.85e-3 < j95 < 2.00e-3
    # Student-t tail sensitivity check on CMB+DR2 BAO + exact drag:
    for w_lbl, sc in [("Fiducial t-tail", 1.0), ("Conservative t-tail", f_cons)]:
        ct = chi2_cosmo + chi2_warp_t((1.0 + ratio_exact) * alphas, scale=sc)
        pt = np.exp(-0.5 * (ct - ct.min())); pt /= np.trapezoid(pt, alphas)
        cdft = np.concatenate([[0.0], np.cumsum(0.5 * (pt[:-1] + pt[1:]) * np.diff(alphas))])
        print(f"  {'CMB+DR2 BAO (ODE) + ' + w_lbl:<44} {'lin 1.5005':<12} | {'---':>8} {np.interp(0.68,cdft,alphas):8.5f} {np.interp(0.95,cdft,alphas):8.5f} {ct.min()-ct[0]:+8.3f}")


# ==============================================================================
# SECTION 5: UPGRADED MODEL-INDEPENDENT COSMOLOGICAL EULER TEST (GRIMM 2025 + DESI)
# ==============================================================================
def run_section_5():
    banner("SECTION 5: DERIVATIVE-FREE INTEGRAL EULER TEST & DESI DR1/DR2 UPGRADE")

    # 1. Exact LCDM integral Euler identity check:
    Om_ref, sig8_ref = 0.3111, 0.811
    def D_lcdm(z):
        A = (-1.0 + Om_ref) / Om_ref
        return (1.0 / (1.0 + z)) * hyp2f1(1.0/3.0, 1.0, 11.0/6.0, A / (1+z)**3) / hyp2f1(1.0/3.0, 1.0, 11.0/6.0, A)
    def f_lcdm(z):
        A = (-1.0 + Om_ref) / Om_ref
        t1 = hyp2f1(1.0/3.0, 1.0, 11.0/6.0, A / (1+z)**3)
        t2 = (1.0 / (1+z)**3) * (6.0 / 11.0) * A * hyp2f1(4.0/3.0, 2.0, 17.0/6.0, A / (1+z)**3)
        return (t1 + t2) / t1
    U_ex = lambda z: np.sqrt(Om_ref*(1+z)**3 + 1 - Om_ref) * f_lcdm(z) * sig8_ref * D_lcdm(z) / (1+z)**2
    J_ex = lambda z: (Om_ref*(1+z)**3 / (Om_ref*(1+z)**3 + 1 - Om_ref)) * sig8_ref * D_lcdm(z)
    lhs_id = U_ex(0.295) - U_ex(0.771)
    rhs_id, _ = quad(lambda z: 1.5 * np.sqrt(Om_ref*(1+z)**3 + 1 - Om_ref) * J_ex(z) / (1+z)**3, 0.295, 0.771, epsrel=1e-13)
    rel_id = abs(lhs_id - rhs_id) / lhs_id
    print(f"  Exact LCDM integral Euler identity: LHS={lhs_id:.12f}, RHS={rhs_id:.12f}, rel_err={rel_id:.2e}")
    assert rel_id < 1e-13

    # Exact published Grimm et al. (2025, Nature Commun. 16, 9399 / Zenodo 10.5281/zenodo.17078450) data:
    z_fhat_22 = np.array([0.001, 0.02, 0.02, 0.02, 0.15, 0.17, 0.18, 0.38, 0.38, 0.51, 0.70, 0.85,
                          0.60, 0.86, 1.40, 0.44, 0.60, 0.73, 0.978, 1.23, 1.526, 1.944])
    fhat_22   = np.array([0.505, 0.428, 0.398, 0.314, 0.530, 0.51, 0.36, 0.44, 0.497, 0.459, 0.473, 0.315,
                          0.55, 0.4, 0.482, 0.413, 0.390, 0.437, 0.379, 0.385, 0.342, 0.364])
    err_22    = np.array([0.085, 0.0465, 0.065, 0.048, 0.16, 0.06, 0.09, 0.06, 0.045, 0.038, 0.041, 0.095,
                          0.12, 0.11, 0.116, 0.08, 0.063, 0.072, 0.176, 0.099, 0.07, 0.106])
    cov_fhat_22 = np.zeros((22, 22))
    cov_fhat_22[:15, :15] = np.diag(err_22[:15]**2)
    cov_fhat_22[15:18, 15:18] = 1e-3 * np.array([[6.400, 2.570, 0.000], [2.570, 3.969, 2.540], [0.000, 2.540, 5.184]])
    cov_fhat_22[18:22, 18:22] = 1e-2 * np.array([
        [ 3.098, 0.892, 0.329, -0.021],
        [ 0.892, 0.980, 0.436,  0.076],
        [ 0.329, 0.436, 0.490,  0.350],
        [-0.021, 0.076, 0.350,  1.124],
    ])
    z_J = np.array([0.295, 0.467, 0.626, 0.771])
    J_mean = np.array([0.32546732, 0.33277392, 0.38656369, 0.35394343])
    J_cov = np.array([
        [2.22596522e-04, 7.44557424e-05, 5.89004236e-05, 7.71102354e-05],
        [7.44557424e-05, 3.37844968e-04, 1.05329570e-04, 1.38623775e-04],
        [5.89004236e-05, 1.05329570e-04, 7.55843341e-04, 3.65660247e-04],
        [7.71102354e-05, 1.38623775e-04, 3.65660247e-04, 1.24053020e-03],
    ])

    # Independent Non-SDSS (13 pts) + DESI DR1 ShapeFit+BAO (6 pts, arXiv:2411.12021)
    z_d1 = np.array([0.295, 0.510, 0.706, 0.919, 1.317, 1.491])
    fs8_fid = np.array([0.4723, 0.4733, 0.4608, 0.4398, 0.3944, 0.3750])
    fhat_d1 = fs8_fid * np.array([0.84, 1.16, 1.04, 0.997, 0.945, 1.16])
    err_d1  = fs8_fid * np.array([0.19, 0.13, 0.101, 0.092, 0.087, 0.12])
    idx_ns = [0, 1, 2, 3, 5, 6, 7, 12, 13, 14, 15, 16, 17]
    z_fhat_desi = np.concatenate([z_fhat_22[idx_ns], z_d1])
    fhat_desi   = np.concatenate([fhat_22[idx_ns], fhat_d1])
    cov_fhat_desi = np.zeros((19, 19))
    cov_fhat_desi[:13, :13] = cov_fhat_22[np.ix_(idx_ns, idx_ns)]
    cov_fhat_desi[13:, 13:] = np.diag(err_d1**2)

    def bg_w0wa(z, Om0, w0, wa):
        a = 1.0 / (1.0 + z)
        fde = a**(-3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a))
        E2 = Om0 * a**(-3) + (1.0 - Om0) * fde
        wa_z = w0 + wa * (1.0 - a)
        dlnE = -1.5 * (Om0 * a**(-3) + (1.0 - Om0) * fde * (1.0 + wa_z)) / E2
        return np.sqrt(E2), 1.0 + dlnE

    def analyze_euler(z_obs, y_obs, cov_obs, Om0, w0, wa, label):
        A = np.zeros((len(z_obs), 4))
        D = np.zeros((4, 4))
        for j in range(4):
            ej = np.zeros(4); ej[j] = 1.0
            sp = CubicSpline(z_J, ej, bc_type="not-a-knot")
            A[:, j] = sp(z_obs)
            D[:, j] = sp(z_J, 1)
        Cinv = np.linalg.inv(cov_obs)
        cov_k = np.linalg.inv(A.T @ Cinv @ A)
        f_k = cov_k @ (A.T @ Cinv @ y_obs)
        E_k, dlnH_k = bg_w0wa(z_J, Om0, w0, wa)
        G_bins = (2.0 / 3.0) * ((dlnH_k + 1.0) * f_k - (1.0 + z_J) * (D @ f_k)) / J_mean - 1.0

        rng = np.random.default_rng(12345)
        sf = rng.multivariate_normal(f_k, cov_k, size=200000)
        sJ = rng.multivariate_normal(J_mean, J_cov, size=200000)
        sG = (2.0 / 3.0) * ((dlnH_k + 1.0) * sf - (1.0 + z_J) * (sf @ D.T)) / sJ - 1.0
        cov_G = np.cov(sG.T)
        Ci = np.linalg.inv(cov_G)
        o4 = np.ones(4)
        var_d = 1.0 / float(o4 @ Ci @ o4)
        g_diff = var_d * float(o4 @ Ci @ G_bins)
        s_diff = np.sqrt(var_d)
        w_diff = var_d * (Ci @ o4)

        def int_w(za, zb):
            w = np.zeros(4)
            for j in range(4):
                ej = np.zeros(4); ej[j] = 1.0
                sp = CubicSpline(z_J, ej, bc_type="not-a-knot")
                w[j], _ = quad(lambda z: 1.5 * bg_w0wa(z, Om0, w0, wa)[0] * sp(z) / (1 + z)**3, za, zb, epsrel=1e-11)
            return w

        Us = E_k / (1.0 + z_J)**2
        wf = int_w(z_J[0], z_J[3])
        g_ifull = (Us[0] * f_k[0] - Us[3] * f_k[3]) / float(wf @ J_mean) - 1.0
        s_ifull = float(np.std((Us[0] * sf[:, 0] - Us[3] * sf[:, 3]) / (sJ @ wf) - 1.0))

        W_sub = np.array([int_w(z_J[m], z_J[m + 1]) for m in range(3)])
        G_sub = np.array([(Us[m] * f_k[m] - Us[m + 1] * f_k[m + 1]) / float(W_sub[m] @ J_mean) - 1.0 for m in range(3)])
        sG_sub = np.column_stack([(Us[m] * sf[:, m] - Us[m + 1] * sf[:, m + 1]) / (sJ @ W_sub[m]) - 1.0 for m in range(3)])
        Ci_s = np.linalg.inv(np.cov(sG_sub.T))
        o3 = np.ones(3)
        var_s = 1.0 / float(o3 @ Ci_s @ o3)
        g_isub = var_s * float(o3 @ Ci_s @ G_sub)
        s_isub = np.sqrt(var_s)

        print(f"  {label:<44} | Diff={g_diff:+.4f}+/-{s_diff:.4f} (w2={w_diff[1]:+.3f}) | IntFull={g_ifull:+.4f}+/-{s_ifull:.4f} | Int3Sub={g_isub:+.4f}+/-{s_isub:.4f}")
        return g_diff, s_diff, g_ifull, s_ifull, g_isub, s_isub, w_diff, G_bins

    r1 = analyze_euler(z_fhat_22, fhat_22, cov_fhat_22, 0.3111, -1.000,  0.00, "Grimm25 baseline (Planck LCDM)")
    r2 = analyze_euler(z_fhat_22, fhat_22, cov_fhat_22, 0.3027, -1.000,  0.00, "Grimm25 + DESI DR2+CMB LCDM")
    r3 = analyze_euler(z_fhat_22, fhat_22, cov_fhat_22, 0.3114, -0.838, -0.62, "Grimm25 + DESI DR2+CMB+PP w0wa")
    r4 = analyze_euler(z_fhat_22, fhat_22, cov_fhat_22, 0.3191, -0.752, -0.86, "Grimm25 + DESI DR2+CMB+DESY5 w0wa")
    r5 = analyze_euler(z_fhat_22, fhat_22, cov_fhat_22, 0.3530, -0.420, -1.75, "Grimm25 + DESI DR2+CMB w0wa")
    r6 = analyze_euler(z_fhat_desi, fhat_desi, cov_fhat_desi, 0.3111, -1.000,  0.00, "Non-SDSS + DESI DR1 SF+BAO (LCDM)")
    r7 = analyze_euler(z_fhat_desi, fhat_desi, cov_fhat_desi, 0.3114, -0.838, -0.62, "Non-SDSS + DESI DR1 SF+BAO (DR2+PP w0wa)")

    # Assert exact Grimm et al. (2025) reproduction & 3.5x integral robustness under DESI DR2+CMB w0wa
    assert abs(r1[0] - (-0.0706)) < 0.002 and abs(r1[1] - 0.1435) < 0.002
    assert r1[6][1] < -0.20  # negative weight on bin 2
    assert abs(r1[4] - 0.0229) < 0.002
    shift_diff = abs(r5[0] - r1[0])
    shift_int  = abs(r5[4] - r1[4])
    print(f"  Background shift (Planck LCDM -> DESI DR2+CMB w0wa): |dGamma_diff|={shift_diff:.4f} vs |dGamma_int3|={shift_int:.4f} ({shift_diff/shift_int:.2f}x more stable)")
    assert shift_diff > 3.0 * shift_int

    # 2D (alpha, theta) Euler constraint at effective z_bar = 0.54 (and z=0 universal identity):
    z_bar = 0.54
    Om_z = Om_ref * (1 + z_bar)**3 / (Om_ref * (1 + z_bar)**3 + 1.0 - Om_ref)
    fz = f_lcdm(z_bar)
    fd0 = 0.842874
    c_theta_dm = 2.0 * fz / (3.0 * Om_z)
    print(f"  Euler-Warp coefficients at z_bar={z_bar:.2f} (Om(z)={Om_z:.4f}, f(z)={fz:.4f}): Gamma_dm = {fd0:.3f}*alpha - {c_theta_dm:.3f}*theta(z_bar)")
    print(f"  Pure mass-drift (alpha=0) 95% bound from Int3Sub (+0.023+/-0.157): theta(z_bar) in [{-(r1[4]+1.96*r1[5])/c_theta_dm:+.3f}, {-(r1[4]-1.96*r1[5])/c_theta_dm:+.3f}]")


def main():
    t0 = time.time()
    run_section_1()
    ratio_exact, f0, Om0, fd0 = run_section_2()
    run_section_3()
    run_section_4(ratio_exact)
    run_section_5()
    banner(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
