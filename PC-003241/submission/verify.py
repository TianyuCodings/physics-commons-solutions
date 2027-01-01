#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-003241 (PC-3241):
Boltzmann pseudodynamics for aging in marginal mean-field glasses.

Uses ONLY Python 3 standard library, NumPy, and SciPy (no network, no numba).
Reproduces every analytical identity and numerical result reported in
SOLUTION.md and CHANGES.md, checking solver convergence flags and tight
residuals (< 1e-10) on every causal RS-BPD chain step.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.optimize import brentq, root
from scipy.integrate import quad


# =============================================================================
# Core Solvers:
#   1. Causal discrete RS-BPD solver (exact Jacobian + strict residual check)
#   2. Dense Heun (C, R) Langevin DMFE solver (short-time ground truth)
#   3. Exact two-band dyadic (C, chi) Langevin DMFE solver (long-time solver)
# =============================================================================

def get_marginal_roots(fpp, T):
    beta = 1.0 / T
    qs = np.linspace(0.0, 0.99999, 10000)
    vals = beta**2 * fpp(qs) * (1.0 - qs)**2 - 1.0
    roots = []
    for i in range(len(qs) - 1):
        if vals[i] == 0.0:
            r = float(qs[i])
        elif vals[i] * vals[i + 1] < 0.0:
            r = brentq(lambda q: beta**2 * fpp(q) * (1.0 - q)**2 - 1.0, qs[i], qs[i + 1], xtol=1e-15, rtol=1e-14)
        else:
            continue
        assert abs(beta**2 * fpp(r) * (1.0 - r)**2 - 1.0) < 1e-11
        roots.append(r)
    return roots


def solve_rs_bpd(f, fp, fpp, T, p_val, L, T0=np.inf, tol=1e-10):
    """
    Causal discrete-time RS-BPD solver with exact analytic Jacobian, two-guess
    damped Newton with Armijo backtracking, and strict per-step residual (< tol)
    and physicality (C - D >= -1e-9) verification.

    Returns (C, D, nu, lam_R, E, res_max, ok).
    """
    beta = 1.0 / T
    beta0 = 0.0 if np.isinf(T0) else 1.0 / T0
    betas = np.full(L + 1, beta)
    betas[0] = beta0

    C = np.zeros((L + 1, L + 1))
    D = np.zeros((L + 1, L + 1))
    C[0, 0] = 1.0
    D[0, 0] = 0.0
    nu = np.zeros(L + 1)
    lam_R = np.zeros(L + 1)
    E = np.zeros(L + 1)
    res_max = np.zeros(L + 1)

    for s in range(1, L + 1):
        qt = p_val
        C[s, s] = 1.0
        C[s, s - 1] = qt
        C[s - 1, s] = qt

        if s == 1:
            d1 = brentq(lambda d: (d - qt**2) - beta**2 * fp(d) * (1.0 - d)**2, qt**2, 1.0 - 1e-13, xtol=1e-15, rtol=1e-14)
            nu1 = beta * beta0 * fp(qt) - qt / (1.0 - d1)
            D[1, 1] = d1
            nu[1] = nu1
            r1_eq1 = abs(d1 / (1.0 - d1) + nu1 * qt - beta**2 * fp(d1) * (1.0 - d1) - beta * beta0 * fp(qt) * qt)
            r1_eq2 = abs(qt / (1.0 - d1) + nu1 - beta * beta0 * fp(qt))
            res_max[1] = max(r1_eq1, r1_eq2)
            if res_max[1] > tol:
                return C[:1, :1], D[:1, :1], nu[:1], lam_R[:1], E[:1], res_max[:1], False
        else:
            Cp = C[:s, :s]
            Dp = D[:s, :s]
            dQp = Cp - Dp
            bs = betas[:s]
            M_D = np.tril(Dp) + np.triu(Cp, k=1)
            U_dQ = np.triu(dQp.T)
            u_idx = np.arange(s - 1)
            cols_C = 2 + u_idx
            uD = np.arange(1, s)
            cols_D = s + uD

            def unpack(x):
                Cs = np.empty(s)
                Ds = np.empty(s)
                Cs[0] = x[2]
                if s > 2:
                    Cs[1:s - 1] = x[3:s + 1]
                Cs[s - 1] = qt
                Ds[0] = 0.0
                Ds[1:s] = x[s + 1:2 * s]
                return x[0], x[1], Cs, Ds

            def res_only(x):
                d_s, nu_s, Cs, Ds = unpack(x)
                inv1md = 1.0 / (1.0 - d_s)
                wC = beta * bs * fp(Cs)
                wD = beta * bs * fp(Ds)
                r = np.empty(2 * s)
                r[0] = d_s * inv1md + nu_s * qt - beta**2 * fp(d_s) * (1.0 - d_s) - np.dot(wC, Cs) + np.dot(wD, Ds)
                r[1:s + 1] = Cs * inv1md + nu_s * Cp[s - 1, :] - Cp @ wC + M_D @ wD
                r[s + 1:2 * s] = (Cs[1:] - Ds[1:]) * inv1md + nu_s * dQp[s - 1, 1:] - U_dQ[1:, :] @ (wC - wD)
                return r

            def res_and_jac(x):
                d_s, nu_s, Cs, Ds = unpack(x)
                inv1md = 1.0 / (1.0 - d_s)
                inv1md2 = inv1md * inv1md
                fC = fp(Cs)
                fD = fp(Ds)
                ffC = fpp(Cs)
                ffD = fpp(Ds)
                wC = beta * bs * fC
                wD = beta * bs * fD
                dwC = beta * bs * ffC
                dwD = beta * bs * ffD

                r = np.empty(2 * s)
                r[0] = d_s * inv1md + nu_s * qt - beta**2 * fp(d_s) * (1.0 - d_s) - np.dot(wC, Cs) + np.dot(wD, Ds)
                r[1:s + 1] = Cs * inv1md + nu_s * Cp[s - 1, :] - Cp @ wC + M_D @ wD
                r[s + 1:2 * s] = (Cs[1:] - Ds[1:]) * inv1md + nu_s * dQp[s - 1, 1:] - U_dQ[1:, :] @ (wC - wD)

                J = np.zeros((2 * s, 2 * s))
                J[0, 0] = inv1md2 - beta**2 * (fpp(d_s) * (1.0 - d_s) - fp(d_s))
                J[1:s + 1, 0] = Cs * inv1md2
                J[s + 1:2 * s, 0] = (Cs[1:] - Ds[1:]) * inv1md2
                J[0, 1] = qt
                J[1:s + 1, 1] = Cp[s - 1, :]
                J[s + 1:2 * s, 1] = dQp[s - 1, 1:]

                J[0, cols_C] = -(wC[u_idx] + dwC[u_idx] * Cs[u_idx])
                J[1:s + 1, cols_C] = -Cp[:, u_idx] * dwC[u_idx][None, :]
                J[1 + u_idx, cols_C] += inv1md
                J[s + 1:2 * s, cols_C] = -U_dQ[1:, u_idx] * dwC[u_idx][None, :]
                if s > 2:
                    u_pos = np.arange(1, s - 1)
                    J[s + u_pos, 2 + u_pos] += inv1md

                J[0, cols_D] = wD[uD] + dwD[uD] * Ds[uD]
                J[1:s + 1, cols_D] = M_D[:, uD] * dwD[uD][None, :]
                J[s + 1:2 * s, cols_D] = U_dQ[1:, uD] * dwD[uD][None, :]
                J[s + uD, cols_D] -= inv1md
                return r, J

            def try_newton(x0, max_it=25):
                x = x0.copy()
                stop_tol = min(1e-13, 0.1 * tol) if s <= 30 else min(1e-11, 0.1 * tol)
                for _ in range(max_it):
                    r, J = res_and_jac(x)
                    nrm = float(np.max(np.abs(r)))
                    if nrm < stop_tol:
                        return x, nrm, True
                    try:
                        dx = np.linalg.solve(J, -r)
                    except np.linalg.LinAlgError:
                        return x, nrm, False
                    if float(np.max(np.abs(dx))) < 1e-14 and nrm < tol:
                        return x, nrm, True
                    nrm2 = float(np.linalg.norm(r))
                    alpha = 1.0
                    accepted = False
                    while alpha > 1e-6:
                        x_try = x + alpha * dx
                        if 0.0 < x_try[0] < 1.0 - 1e-12:
                            r_try = res_only(x_try)
                            if float(np.linalg.norm(r_try)) < nrm2 or float(np.max(np.abs(r_try))) < nrm:
                                x = x_try
                                accepted = True
                                break
                        alpha *= 0.5
                    if not accepted:
                        return x, nrm, (nrm < tol)
                r = res_only(x)
                nrm = float(np.max(np.abs(r)))
                return x, nrm, (nrm < tol)

            # Guess 1: copy from s-1 with aging-index interpolation
            xA = np.zeros(2 * s)
            if s >= 3:
                xA[0] = D[s - 1, s - 1]
                xA[1] = nu[s - 1]
                xA[2] = C[s - 1, 0]
                v_arr = np.arange(1, s - 1)
                w = (v_arr / (s - 1.0))**2
                xA[3:s + 1] = (1.0 - w) * C[s - 1, 1:s - 1] + w * C[s - 1, 0:s - 2]
                d_est = (1.0 - w) * D[s - 1, 1:s - 1] + w * D[s - 1, 0:s - 2]
                xA[s + 1:2 * s - 1] = np.minimum(d_est, xA[3:s + 1] - 1e-12)
                xA[2 * s - 1] = qt - (C[s - 1, s - 2] - D[s - 1, s - 2])
            else:
                xA[0] = D[1, 1]
                xA[1] = nu[1] * 0.5
                xA[2] = C[1, 0] * 0.95
                xA[3] = 0.95 * qt

            best_x, best_res, ok_step = try_newton(xA, max_it=20)
            if not ok_step:
                # Guess 2: direct unshifted copy of slice s-1
                xB = np.zeros(2 * s)
                xB[0] = D[s - 1, s - 1]
                xB[1] = nu[s - 1]
                xB[2] = C[s - 1, 0]
                if s > 2:
                    xB[3:s + 1] = C[s - 1, 1:s - 1]
                    xB[s + 1:2 * s - 1] = D[s - 1, 1:s - 1]
                xB[2 * s - 1] = qt - (C[s - 1, s - 2] - D[s - 1, s - 2]) if s >= 3 else 0.95 * qt
                x2, r2, ok2 = try_newton(xB, max_it=30)
                if r2 < best_res:
                    best_x, best_res, ok_step = x2, r2, ok2

            res_max[s] = best_res
            if not ok_step or not np.all(np.isfinite(best_x)) or best_res > tol:
                return C[:s, :s], D[:s, :s], nu[:s], lam_R[:s], E[:s], res_max[:s], False

            d_s, nu_s, Cs, Ds = unpack(best_x)
            if (not (0.0 < d_s < 1.0 - 1e-12)
                    or float(np.min(Cs[1:] - Ds[1:])) < -1e-9
                    or float(np.min(Cs)) < -1e-6 or float(np.max(Cs)) > 1.0 + 1e-6
                    or float(np.min(Ds)) < -1e-6 or float(np.max(Ds)) > 1.0 + 1e-6):
                return C[:s, :s], D[:s, :s], nu[:s], lam_R[:s], E[:s], res_max[:s], False

            C[s, :s] = Cs
            C[:s, s] = Cs
            D[s, :s] = Ds
            D[:s, s] = Ds
            D[s, s] = d_s
            nu[s] = nu_s

        lam_R[s] = 1.0 / (1.0 - D[s, s])**2 - beta**2 * fpp(D[s, s])
        E[s] = -beta * (f(1.0) - f(D[s, s])) - float(np.sum(betas[:s] * (f(C[s, :s]) - f(D[s, :s]))))

    return C, D, nu, lam_R, E, res_max, True


def bpd_parametric_curve(C, D, s):
    """Return C(s, u) and T*chi(s, u) = (1 - D(s,s)) + sum_{v=u+1}^{s-1} (C(s,v)-D(s,v)) for u=0..s."""
    chi_b = np.zeros(s + 1)
    chi_b[s] = 0.0
    chi_b[s - 1] = 1.0 - D[s, s]
    for u in range(s - 2, -1, -1):
        chi_b[u] = chi_b[u + 1] + (C[s, u + 1] - D[s, u + 1])
    return C[s, :s + 1].copy(), chi_b


def solve_langevin_heun(f, fp, fpp, T, T0, dt, Nsteps):
    """Second-order dense Heun (trapezoidal) causal solver for Langevin DMFE."""
    beta0 = 0.0 if np.isinf(T0) else 1.0 / T0
    C = np.zeros((Nsteps + 1, Nsteps + 1))
    R = np.zeros((Nsteps + 1, Nsteps + 1))
    mu = np.zeros(Nsteps + 1)
    E = np.zeros(Nsteps + 1)
    C[0, 0] = 1.0
    R[0, 0] = 1.0
    mu[0] = T + beta0 * fp(1.0)
    E[0] = -beta0 * f(1.0)

    def eval_rhs(m, c_row, r_row):
        f1 = fp(c_row)
        f2 = fpp(c_row)
        if m == 0:
            mu_m = T + beta0 * f1[0]
            return mu_m, -beta0 * f(1.0), np.array([-T]), np.array([-mu_m])
        w = np.full(m + 1, dt)
        w[0] = 0.5 * dt
        w[m] = 0.5 * dt
        mu_m = T + float(np.dot(w, (f2 * c_row + f1) * r_row)) + beta0 * f1[0] * c_row[0]
        E_m = -float(np.dot(w, f1 * r_row)) - beta0 * f(c_row[0])
        C[m, :m + 1] = c_row
        C[:m + 1, m] = c_row
        R[m, :m + 1] = r_row
        k2 = w * f2 * r_row
        I1 = k2 @ C[:m + 1, :m + 1]
        I2 = dt * (R[:m + 1, :m + 1] @ f1) - 0.5 * dt * (f1[0] * R[:m + 1, 0] + f1)
        I2[0] = 0.0
        dC = -mu_m * c_row + I1 + I2 + beta0 * f1[0] * C[:m + 1, 0]
        kf = dt * f2 * r_row
        IR = kf @ R[:m + 1, :m + 1] - 0.5 * kf - 0.5 * kf[m] * r_row
        IR[m] = 0.0
        dR = -mu_m * r_row + IR
        return mu_m, E_m, dC, dR

    for n in range(Nsteps):
        mu[n], E[n], dC0, dR0 = eval_rhs(n, C[n, :n + 1], R[n, :n + 1])
        c_pred = np.empty(n + 2)
        r_pred = np.empty(n + 2)
        c_pred[:n + 1] = C[n, :n + 1] + dt * dC0
        c_pred[n + 1] = 1.0
        r_pred[:n + 1] = R[n, :n + 1] + dt * dR0
        r_pred[n + 1] = 1.0
        for _ in range(2):
            _, _, dC1, dR1 = eval_rhs(n + 1, c_pred, r_pred)
            c_pred[:n + 1] = C[n, :n + 1] + 0.5 * dt * (dC0 + dC1[:n + 1])
            r_pred[:n + 1] = R[n, :n + 1] + 0.5 * dt * (dR0 + dR1[:n + 1])
            c_pred[n + 1] = 1.0
            r_pred[n + 1] = 1.0
        C[n + 1, :n + 2] = c_pred
        C[:n + 2, n + 1] = c_pred
        R[n + 1, :n + 2] = r_pred
    mu[Nsteps], E[Nsteps], _, _ = eval_rhs(Nsteps, C[Nsteps, :Nsteps + 1], R[Nsteps, :Nsteps + 1])
    return C, R, mu, E


def _v2(x):
    return (x & -x).bit_length() - 1 if x > 0 else 60


def solve_langevin_twoband(f, fp, fpp, T, T0, dt, t_max, B=16, max_M=None, n_corr=1):
    """
    Exact-FDT two-band dyadic Stieltjes (C, chi) Heun DMFE solver in pure NumPy.

    Preserves the microscopic time step dt near BOTH t' = 0 and t' = t, while
    logarithmically pruning only intermediate times according to the symmetric
    dyadic criterion (B << v2(n_j)) < min(n_j, n_now - n_j). Tracks exact
    weighted averages on BOTH right diagonal cells [t_j, t_{j+1}] (C_diag_avg,
    chi_diag_avg) and left diagonal cells [t_{j-1}, t_j] (C_left_avg,
    chi_left_avg) during every pruning merge, eliminating diagonal-cell
    coarsening bias and preserving exact equilibrium FDT (T*chi = 1 - C) and
    equilibrium energy conservation to machine precision (~1e-16).
    """
    beta0 = 0.0 if np.isinf(T0) else 1.0 / T0
    n_steps = int(round(t_max / dt))
    if max_M is None:
        max_M = min(n_steps + 4, 2 * B * (n_steps.bit_length() + 2) + 32)

    idx_n = np.zeros(max_M, dtype=np.int64)
    drop_at = np.full(max_M, 10**15, dtype=np.int64)
    C = np.zeros((max_M, max_M), dtype=np.float64)
    chi = np.zeros((max_M, max_M), dtype=np.float64)
    dchi_mat = np.zeros((max_M, max_M), dtype=np.float64)
    chi_diag_avg = np.zeros(max_M, dtype=np.float64)
    chi_subdiag = np.zeros(max_M, dtype=np.float64)
    C_diag_avg = np.zeros(max_M, dtype=np.float64)
    C_subdiag = np.zeros(max_M, dtype=np.float64)
    chi_left_avg = np.zeros(max_M, dtype=np.float64)
    C_left_avg = np.zeros(max_M, dtype=np.float64)
    c_r_corr = np.zeros(max_M, dtype=np.float64)
    c_l_corr = np.zeros(max_M, dtype=np.float64)
    chi_r_corr = np.zeros(max_M, dtype=np.float64)
    chi_l_corr = np.zeros(max_M, dtype=np.float64)
    coeff_C_buf = np.zeros(max_M, dtype=np.float64)
    coeff_chi_buf = np.zeros(max_M, dtype=np.float64)

    M = 1
    idx_n[0] = 0
    C[0, 0] = 1.0
    chi[0, 0] = 0.0
    next_drop_n = 10**15

    snaps = []
    next_snap_t = 10.0

    def eval_rhs(m):
        if m == 0:
            mu_m = T + beta0 * fp(1.0)
            return np.array([-T]), np.array([1.0]), mu_m
        M_cur = m + 1
        c_row = C[m, :M_cur]
        chi_row = chi[m, :M_cur]
        fC = fp(c_row)
        a = c_row[:m]
        b = c_row[1:M_cur]
        fA = fC[:m]
        fB = fC[1:M_cur]
        dc = chi_row[:m] - chi_row[1:M_cur]
        diff = b - a
        dfC = fB - fA
        if diff.min() > 1e-7:
            inv_d = 1.0 / diff
            fpp_b = dfC * inv_d
            qfp_b = (b * fB - a * fA) * inv_d
        else:
            ad = np.abs(diff)
            if ad.min() >= 1e-7:
                inv_d = 1.0 / diff
                fpp_b = dfC * inv_d
                qfp_b = (b * fB - a * fA) * inv_d
            else:
                small = ad < 1e-7
                safe_d = np.where(small, 1.0, diff)
                mid = 0.5 * (a + b)
                fpp_b = np.where(small, fpp(mid), dfC / safe_d)
                qfp_b = np.where(small, fp(mid) + mid * fpp(mid), (b * fB - a * fA) / safe_d)
        w_vec = fpp_b * dc
        fC_mid = 0.5 * (fA + fB)
        mu_m = T + float(qfp_b @ dc) + beta0 * fC[0] * c_row[0]

        coeff_C = coeff_C_buf[:M_cur]
        coeff_C[0] = 0.5 * w_vec[0]
        if m > 1:
            coeff_C[1:m] = 0.5 * (w_vec[:m - 1] + w_vec[1:m])
        coeff_C[m] = 0.5 * w_vec[m - 1]
        I1 = C[:M_cur, :M_cur] @ coeff_C
        I1[:m] += w_vec * c_r_corr[:m]
        I1[1:M_cur] += w_vec * c_l_corr[:m]
        I2 = dchi_mat[:M_cur, :m] @ fC_mid
        I2[1:M_cur] += chi_l_corr[:m] * dfC
        dC = I1 + I2 - mu_m * c_row + (beta0 * fC[0]) * C[:M_cur, 0]

        coeff_chi = coeff_chi_buf[:M_cur]
        coeff_chi[0] = 0.0
        if m > 1:
            coeff_chi[1:m] = coeff_C[1:m]
        coeff_chi[m] = coeff_C[m]
        Ichi = coeff_chi @ chi[:M_cur, :M_cur]
        Ichi[:m] += w_vec * chi_r_corr[:m]
        dchi = 1.0 - mu_m * chi_row + Ichi
        return dC, dchi, mu_m

    for step in range(n_steps):
        if M >= max_M - 1:
            raise RuntimeError(f"Two-band grid overflow: M={M} reached max_M={max_M}")
        m = M - 1
        dC0, dchi0, _ = eval_rhs(m)

        c_p = C[m, :M] + dt * dC0
        chi_p = chi[m, :M] + dt * dchi0
        C[M, :M] = c_p
        C[:M, M] = c_p
        C[M, M] = 1.0
        chi[M, :M] = chi_p
        chi[M, M] = 0.0
        dchi_mat[M, :M] = chi[M, :M] - chi[M, 1:M + 1]
        chi_diag_avg[m] = 0.5 * chi_p[m]
        chi_subdiag[m] = chi_p[m]
        C_diag_avg[m] = 0.5 * (1.0 + c_p[m])
        C_subdiag[m] = c_p[m]
        chi_left_avg[M] = 0.5 * chi_p[m]
        C_left_avg[M] = 0.5 * (1.0 + c_p[m])
        c_r_corr[m] = 0.0
        c_l_corr[m] = 0.0
        chi_r_corr[m] = 0.0
        chi_l_corr[m] = 0.0

        for _ in range(n_corr):
            dC1, dchi1, _ = eval_rhs(M)
            c_n = C[m, :M] + 0.5 * dt * (dC0 + dC1[:M])
            chi_n = chi[m, :M] + 0.5 * dt * (dchi0 + dchi1[:M])
            C[M, :M] = c_n
            C[:M, M] = c_n
            C[M, M] = 1.0
            chi[M, :M] = chi_n
            chi[M, M] = 0.0
            dchi_mat[M, :M] = chi[M, :M] - chi[M, 1:M + 1]
            chi_diag_avg[m] = 0.5 * chi_n[m]
            chi_subdiag[m] = chi_n[m]
            C_diag_avg[m] = 0.5 * (1.0 + c_n[m])
            C_subdiag[m] = c_n[m]
            chi_left_avg[M] = 0.5 * chi_n[m]
            C_left_avg[M] = 0.5 * (1.0 + c_n[m])

        n_now = step + 1
        idx_n[M] = n_now
        thresh = B << _v2(n_now)
        if thresh < n_now:
            da = n_now + thresh + 1
            drop_at[M] = da
            if da < next_drop_n:
                next_drop_n = da
        else:
            drop_at[M] = 10**15
        M += 1

        t_cur = n_now * dt
        if t_cur >= next_snap_t - 1e-9 or n_now == n_steps:
            mn = M - 1
            c_row = C[mn, :M]
            dc = chi[mn, :mn] - chi[mn, 1:M]
            a = c_row[:mn]
            b = c_row[1:M]
            diff = b - a
            small = np.abs(diff) < 1e-7
            if np.any(small):
                safe_d = np.where(small, 1.0, diff)
                mid = 0.5 * (a + b)
                fp_b = np.where(small, fp(mid), (f(b) - f(a)) / safe_d)
                qfp_b = np.where(small, fp(mid) + mid * fpp(mid), (b * fp(b) - a * fp(a)) / safe_d)
            else:
                inv_d = 1.0 / diff
                fp_b = (f(b) - f(a)) * inv_d
                qfp_b = (b * fp(b) - a * fp(a)) * inv_d
            E_val = -float(fp_b @ dc) - beta0 * float(f(c_row[0]))
            mu_val = T + float(qfp_b @ dc) + beta0 * float(fp(c_row[0]) * c_row[0])
            snaps.append((t_cur, float(c_row[0]), E_val, T * float(chi[mn, 0]), mu_val, M))
            while next_snap_t <= t_cur + 1e-9:
                next_snap_t *= 2.0

        if n_now >= next_drop_n and M > 2 * B + 2:
            j = 1
            while j < M - 1:
                if drop_at[j] <= n_now:
                    w1 = float(idx_n[j] - idx_n[j - 1])
                    w2 = float(idx_n[j + 1] - idx_n[j])
                    inv_w = 1.0 / (w1 + w2)
                    chi_diag_avg[j - 1] = (w1 * chi_diag_avg[j - 1] + w2 * 0.5 * (chi[j, j - 1] + chi[j + 1, j - 1])) * inv_w
                    chi_subdiag[j - 1] = chi[j + 1, j - 1]
                    C_diag_avg[j - 1] = (w1 * C_diag_avg[j - 1] + w2 * 0.5 * (C[j, j - 1] + C[j + 1, j - 1])) * inv_w
                    C_subdiag[j - 1] = C[j + 1, j - 1]
                    chi_left_avg[j + 1] = (w1 * 0.5 * (chi[j + 1, j - 1] + chi[j + 1, j]) + w2 * chi_left_avg[j + 1]) * inv_w
                    C_left_avg[j + 1] = (w1 * 0.5 * (C[j + 1, j - 1] + C[j + 1, j]) + w2 * C_left_avg[j + 1]) * inv_w

                    idx_n[j:M - 1] = idx_n[j + 1:M]
                    drop_at[j:M - 1] = drop_at[j + 1:M]
                    chi_diag_avg[j:M - 1] = chi_diag_avg[j + 1:M]
                    chi_subdiag[j:M - 2] = chi_subdiag[j + 1:M - 1]
                    C_diag_avg[j:M - 1] = C_diag_avg[j + 1:M]
                    C_subdiag[j:M - 2] = C_subdiag[j + 1:M - 1]
                    chi_left_avg[j:M - 1] = chi_left_avg[j + 1:M]
                    C_left_avg[j:M - 1] = C_left_avg[j + 1:M]
                    c_r_corr[j:M - 2] = c_r_corr[j + 1:M - 1]
                    c_l_corr[j:M - 2] = c_l_corr[j + 1:M - 1]
                    chi_r_corr[j:M - 2] = chi_r_corr[j + 1:M - 1]
                    chi_l_corr[j:M - 2] = chi_l_corr[j + 1:M - 1]
                    c_r_corr[j - 1] = C_diag_avg[j - 1] - 0.5 * (1.0 + C_subdiag[j - 1])
                    c_l_corr[j - 1] = C_left_avg[j] - 0.5 * (1.0 + C_subdiag[j - 1])
                    chi_r_corr[j - 1] = chi_diag_avg[j - 1] - 0.5 * chi_subdiag[j - 1]
                    chi_l_corr[j - 1] = chi_left_avg[j] - 0.5 * chi_subdiag[j - 1]

                    C[j:M - 1, :M] = C[j + 1:M, :M]
                    C[:M - 1, j:M - 1] = C[:M - 1, j + 1:M]
                    chi[j:M - 1, :M] = chi[j + 1:M, :M]
                    chi[:M - 1, j:M - 1] = chi[:M - 1, j + 1:M]
                    dchi_mat[j:M - 1, :M] = dchi_mat[j + 1:M, :M]
                    dchi_mat[:M - 1, j:M - 2] = dchi_mat[:M - 1, j + 1:M - 1]
                    dchi_mat[:M - 1, M - 2] = 0.0
                    dchi_mat[j:M - 1, j - 1] = chi[j:M - 1, j - 1] - chi[j:M - 1, j]
                    dchi_mat[j - 1, j - 1] = 0.0
                    M -= 1
                else:
                    j += 1
            next_drop_n = int(drop_at[1:M - 1].min()) if M > 2 else 10**15

    return snaps, idx_n[:M] * dt, C[M - 1, :M].copy(), chi[M - 1, :M].copy()


# =============================================================================
# Suite 1: Theorem 1 — Exact Schur-Complement Reduction & Universal Step-1 Stability
# =============================================================================

def suite_1_schur_and_step1():
    print("=" * 78)
    print("SUITE 1: Theorem 1 — Exact Schur Reduction & Universal Step-1 RS Stability")
    print("=" * 78)

    f29 = lambda q: 0.5 * (0.5 * q**2 + 0.5 * q**9)
    fp29 = lambda q: 0.5 * (1.0 * q + 4.5 * q**8)
    fpp29 = lambda q: 0.5 * (1.0 + 36.0 * q**7)
    T = 0.35
    beta = 1.0 / T
    q_ea = get_marginal_roots(fpp29, T)[-1]
    C, D, nu, lam_R, E, rmax, ok = solve_rs_bpd(f29, fp29, fpp29, T, q_ea, 12, T0=np.inf)
    assert ok and float(np.max(rmax)) < 1e-10

    max_schur_err = 0.0
    for s in [1, 2, 3, 5, 8, 12]:
        dim = 2 * s - 1
        M = np.zeros((dim, dim))
        rhs = np.zeros(dim)
        idx_x = lambda u: 0 if u == 0 else 2 * u - 1
        idx_y = lambda u: 2 * u

        for u in range(s):
            ru = idx_x(u)
            rhs[ru] = C[s, u]
            for w in range(s):
                if w == u:
                    M[ru, idx_x(w)] = 1.0
                    if w >= 1:
                        M[ru, idx_y(w)] = -D[u, u]
                elif u > w:
                    M[ru, idx_x(w)] = C[u, w]
                    if w >= 1:
                        M[ru, idx_y(w)] = -D[u, w]
                else:
                    M[ru, idx_x(w)] = C[w, u]
                    M[ru, idx_y(w)] = -C[w, u]
        for u in range(1, s):
            ru = idx_y(u)
            rhs[ru] = D[s, u]
            for w in range(s):
                if w == u:
                    M[ru, idx_x(w)] = D[u, u]
                    M[ru, idx_y(w)] = 1.0 - 2.0 * D[u, u]
                elif u > w:
                    M[ru, idx_x(w)] = C[u, w]
                    if w >= 1:
                        M[ru, idx_y(w)] = -D[u, w]
                else:
                    M[ru, idx_x(w)] = D[w, u]
                    M[ru, idx_y(w)] = -D[w, u]
        z = np.linalg.solve(M, rhs)
        q_eff_schur = C[s, 0] * z[0] + sum(C[s, u] * z[idx_x(u)] - D[s, u] * z[idx_y(u)] for u in range(1, s))
        q_eff_formula = D[s, s] - beta**2 * fp29(D[s, s]) * (1.0 - D[s, s])**2
        err = abs(q_eff_schur - q_eff_formula)
        max_schur_err = max(max_schur_err, err)
        print(f"  (2+9) lam=0.5 s={s:2d}: q_eff(Schur)={q_eff_schur:.12f}, formula={q_eff_formula:.12f}, diff={err:.2e}, lam_R={lam_R[s]:+.4f}")
    assert max_schur_err < 1e-13
    print(f"  [PASS] Exact Schur-complement identity verified to max |diff| = {max_schur_err:.2e} (BPD max_res={np.max(rmax):.2e})\n")

    models = [
        ("Pure p=3 (1RSB)", lambda q: 0.5 * q**3, lambda q: 1.5 * q**2, lambda q: 3.0 * q, 0.517),
        ("(2+4) lam=0.95 (FRSB)", lambda q: 0.5 * (0.95 * q**2 + 0.05 * q**4), lambda q: 0.5 * (1.9 * q + 0.2 * q**3), lambda q: 0.5 * (1.9 + 0.6 * q**2), 0.35),
        ("(2+9) lam=0.30 (1-FRSB)", lambda q: 0.5 * (0.3 * q**2 + 0.7 * q**9), lambda q: 0.5 * (0.6 * q + 6.3 * q**8), lambda q: 0.5 * (0.6 + 50.4 * q**7), 0.38),
        ("(3+15) lam=0.90 (Gardner)", lambda q: 0.5 * (0.9 * q**3 + 0.1 * q**15), lambda q: 0.5 * (2.7 * q**2 + 1.5 * q**14), lambda q: 0.5 * (5.4 * q + 21.0 * q**13), 0.30),
        ("(3+4) PRX 2020 (1RSB)", lambda q: 0.5 * (q**3 + q**4), lambda q: 0.5 * (3 * q**2 + 4 * q**3), lambda q: 0.5 * (6 * q + 12 * q**2), 0.50),
        ("(3+4+16) (1-FRSB)", lambda q: 0.5 * (0.50 * q**3 + 0.45 * q**4 + 0.05 * q**16), lambda q: 0.5 * (1.5 * q**2 + 1.8 * q**3 + 0.8 * q**15), lambda q: 0.5 * (3.0 * q + 5.4 * q**2 + 12.0 * q**14), 0.24),
    ]
    for name, f, fp, fpp, Tm in models:
        qe = get_marginal_roots(fpp, Tm)[-1]
        m1 = (1.0 - qe) * (qe * fpp(qe) - fp(qe)) / (qe * fp(qe))
        qeff1 = qe**2
        qeff_crit = qe - fp(qe) / fpp(qe)
        identity_lhs = qeff1 - qeff_crit
        identity_rhs = (qe * fp(qe) / fpp(qe)) * (1.0 - m1)
        assert abs(identity_lhs - identity_rhs) < 1e-14
        d1 = brentq(lambda d: (d - qe**2) - (1.0 / Tm)**2 * fp(d) * (1.0 - d)**2, qe**2, 1.0 - 1e-13)
        lR1 = 1.0 / (1.0 - d1)**2 - (1.0 / Tm)**2 * fpp(d1)
        assert identity_lhs > 0.0 and d1 > qe and lR1 > 0.0
        print(f"  {name:26s}: q_ea={qe:.5f}, 1-m1={1-m1:.4f}, qeff(1)-qeff_c={identity_lhs:+.5f}, D(1,1)={d1:.5f}, lam_R(1)={lR1:+.4f}")
    print("  [PASS] Universal Step-1 RS stability proved and verified across all 6 models.\n")


# =============================================================================
# Suite 2: Theorem 2 — Boundary-Layer Replicon Criterion, p=q_EA, & O(delta^2) RSB
# =============================================================================

def _find_1rsb_at_qeff(f, fp, fpp, T, q_eff, m_grid=None):
    beta = 1.0 / T
    lo = max(0.0, q_eff)
    g = lambda q: (q - q_eff) - beta**2 * fp(q) * (1.0 - q)**2
    qs = np.linspace(lo, 1.0 - 1e-10, 4000)
    gvals = g(qs)
    rs_roots = [brentq(g, qs[i], qs[i + 1]) for i in range(len(qs) - 1) if gvals[i] * gvals[i + 1] <= 0.0]
    q_rs = rs_roots[-1]
    phi_rs = lambda q: 0.5 * (beta**2 * (f(1.0) - f(q)) + np.log(1.0 - q) + (q - q_eff) / (1.0 - q))
    p_rs = phi_rs(q_rs)
    lam_R = 1.0 / (1.0 - q_rs)**2 - beta**2 * fpp(q_rs)

    def phi_1rsb(q0, q1, m):
        A = 1.0 - q1 + m * (q1 - q0)
        return 0.5 * (beta**2 * (f(1.0) - (1.0 - m) * f(q1) - m * f(q0)) + np.log(1.0 - q1) + (1.0 / m) * np.log(A / (1.0 - q1)) + (q0 - q_eff) / A)

    def sp_eq_3d(v):
        q0, q1, m = v
        if not (lo - 1e-9 <= q0 < q1 < 1.0 - 1e-12 and 1e-4 < m < 1.0 - 1e-4):
            return [1e5, 1e5, 1e5]
        A = 1.0 - q1 + m * (q1 - q0)
        e1 = beta**2 * fp(q0) * A**2 - (q0 - q_eff)
        e2 = beta**2 * (fp(q1) - fp(q0)) * (1.0 - q1) * A - (q1 - q0)
        e3 = beta**2 * (f(q1) - f(q0)) - (1.0 / m**2) * np.log(A / (1.0 - q1)) + (q1 - q0) / (m * A) - (q0 - q_eff) * (q1 - q0) / (A**2)
        return [e1, e2, e3]

    if m_grid is None:
        m_grid = np.linspace(0.10, 0.95, 25)
    q0_inits = sorted(set([
        max(lo + 1e-6, q_rs - 0.002),
        max(lo + 1e-6, q_rs - 0.015),
        max(lo + 1e-6, 0.75 * q_rs + 0.25 * lo),
        max(lo + 1e-6, 0.50 * q_rs + 0.50 * lo),
        max(lo + 1e-6, 0.25 * q_rs + 0.75 * lo),
    ]))
    q1_inits = [min(0.999, q_rs + 0.002), min(0.999, q_rs + 0.015)]

    best = None
    for m in m_grid:
        for q1_init in q1_inits:
            for q0_init in q0_inits:
                if q0_init >= q1_init - 1e-6:
                    continue
                def sp_eq(v):
                    q0, q1 = v
                    if not (lo - 1e-9 <= q0 < q1 < 1.0 - 1e-12):
                        return [1e5, 1e5]
                    A = 1.0 - q1 + m * (q1 - q0)
                    return [beta**2 * fp(q0) * A**2 - (q0 - q_eff),
                            beta**2 * (fp(q1) - fp(q0)) * (1.0 - q1) * A - (q1 - q0)]
                sol = root(sp_eq, [q0_init, q1_init], method='hybr', tol=1e-13)
                if sol.success and float(np.max(np.abs(sol.fun))) < 1e-10:
                    q0, q1 = sol.x
                    if q1 - q0 > 1e-5 and lo - 1e-7 <= q0 < q1 < 1.0 - 1e-12:
                        # Polish full 3D stationarity (dPhi/dq0 = dPhi/dq1 = dPhi/dm = 0)
                        sol3 = root(sp_eq_3d, [q0, q1, m], method='hybr', tol=1e-12)
                        if float(np.max(np.abs(sol3.fun))) < 1e-11:
                            q0p, q1p, mp = sol3.x
                            if q1p - q0p > 1e-5 and lo - 1e-7 <= q0p < q1p < 1.0 - 1e-12 and 1e-3 < mp < 1.0 - 1e-3:
                                val = phi_1rsb(q0p, q1p, mp)
                                A = 1.0 - q1p + mp * (q1p - q0p)
                                lam0 = 1.0 / A**2 - beta**2 * fpp(q0p)
                                lam1 = 1.0 / (1.0 - q1p)**2 - beta**2 * fpp(q1p)
                                if best is None or val < best[0]:
                                    best = (val, float(mp), float(q0p), float(q1p), float(A), float(lam0), float(lam1))
    return q_rs, p_rs, lam_R, best


def suite_2_boundary_layer_and_rsb():
    print("=" * 78)
    print("SUITE 2: Theorem 2 — Boundary-Layer Replicon Criterion & Intra-Step RSB")
    print("=" * 78)

    # 2A. Off-plateau p = q_ea + eta on pure FRSB (2+4) lam=0.95, T=0.35 (L=120)
    lam = 0.95
    f24 = lambda q: 0.5 * (lam * q**2 + (1.0 - lam) * q**4)
    fp24 = lambda q: 0.5 * (2.0 * lam * q + 4.0 * (1.0 - lam) * q**3)
    fpp24 = lambda q: 0.5 * (2.0 * lam + 12.0 * (1.0 - lam) * q**2)
    fppp24 = lambda q: 12.0 * (1.0 - lam) * q
    T = 0.35
    q_ea = get_marginal_roots(fpp24, T)[-1]
    xf = 0.5 * T * fppp24(q_ea) / (fpp24(q_ea)**1.5)
    print(f"  2A. Off-plateau test on pure FRSB (2+4) lam=0.95, T=0.35 (q_ea={q_ea:.6f}, x_FRSB={xf:.6f}):")
    for eta in [-0.010, -0.005, 0.0, +0.005, +0.010]:
        C, D, nu, lam_R, E, rmax, ok = solve_rs_bpd(f24, fp24, fpp24, T, q_ea + eta, 120, T0=np.inf)
        assert ok and float(np.max(rmax)) < 1e-10
        s = 120
        eps_s = D[s, s] - q_ea
        eps_sm1 = D[s - 1, s - 1] - q_ea
        delta = C[s, s - 1] - D[s, s - 1]
        lhs = (eps_s + eps_sm1) * delta
        rhs = xf * delta * (2.0 * eta - delta) - nu[s] * (1.0 - q_ea)**3
        rel_err = abs(lhs - rhs) / max(abs(lhs), abs(rhs), 1e-12)
        assert rel_err < 0.04
        if eta == -0.010:
            assert lam_R[s] < 0.0
        if eta == +0.010:
            assert lam_R[s] > 0.30 and abs(nu[s]) > 1e-3
        print(f"    eta={eta:+.3f}: eps_s={eps_s:+.6f}, delta={delta:.5f}, nu={nu[s]:+.3e}, lam_R={lam_R[s]:+.5f} | EqIII rel={rel_err:.3f}, max_res={np.max(rmax):.1e}")

    # 2B. Exact p = q_ea replicon-sign criterion R_nu < x_FRSB <=> lam_R < 0
    print("\n  2B. Exact p = q_ea replicon-sign criterion R_nu vs x_FRSB (L=120):")
    bl_models = [
        ("Pure p=3 T=0.517 (1RSB)", lambda q: 0.5 * q**3, lambda q: 1.5 * q**2, lambda q: 3.0 * q, lambda q: 3.0 + 0.0 * q, 0.517, False),
        ("(2+4) lam=0.95 T=0.35 (FRSB)", f24, fp24, fpp24, fppp24, 0.35, False),
        ("(2+9) lam=0.30 T=0.38 (1-FRSB)", lambda q: 0.5 * (0.3 * q**2 + 0.7 * q**9), lambda q: 0.5 * (0.6 * q + 6.3 * q**8), lambda q: 0.5 * (0.6 + 50.4 * q**7), lambda q: 0.5 * 352.8 * q**6, 0.38, True),
        ("(3+15) lam=0.80 T=0.35 (2-FRSB)", lambda q: 0.5 * (0.8 * q**3 + 0.2 * q**15), lambda q: 0.5 * (2.4 * q**2 + 3.0 * q**14), lambda q: 0.5 * (4.8 * q + 42.0 * q**13), lambda q: 0.5 * (4.8 + 546.0 * q**12), 0.35, True),
    ]
    for name, f, fp, fpp, fppp, Tm, expect_neg in bl_models:
        qe = get_marginal_roots(fpp, Tm)[-1]
        xfm = 0.5 * Tm * fppp(qe) / (fpp(qe)**1.5)
        C, D, nu, lam_R, E, rmax, ok = solve_rs_bpd(f, fp, fpp, Tm, qe, 120, T0=np.inf)
        assert ok and float(np.max(rmax)) < 1e-10
        s = 120
        delta = C[s, s - 1] - D[s, s - 1]
        eps_t = (D[s, s] - qe) / delta
        R_nu = -nu[s] * (1.0 - qe)**3 / delta**2
        neg_idx = np.where(lam_R[1:] < 0.0)[0]
        sc = int(neg_idx[0] + 1) if len(neg_idx) > 0 else None
        assert (lam_R[s] < 0.0) == expect_neg
        assert (R_nu < xfm) == expect_neg
        phi2 = (C[s, s - 2] - D[s, s - 2]) / delta
        psi2 = (qe - C[s, s - 2]) / delta
        rec_lhs = (R_nu - xfm + xfm * (2.0 * psi2 + phi2)) * phi2
        print(f"    {name:32s}: x_FRSB={xfm:.4f}, R_nu={R_nu:.4f}, 2*eps/d={2*eps_t:+.4f}, s_c={str(sc):>4s}, lam_R(120)={lam_R[s]:+.4f}, rec_k2={rec_lhs:.4f}")

    # 2C. Continuous intra-step transition & exact O(alpha^2) scaling of Delta_s(0)
    print("\n  2C. Continuous intra-step Crisanti-Sommers 1RSB shift & O(alpha^2) scaling in (2+9) lam=0.30, T=0.38:")
    f29_3 = lambda q: 0.5 * (0.3 * q**2 + 0.7 * q**9)
    fp29_3 = lambda q: 0.5 * (0.6 * q + 6.3 * q**8)
    fpp29_3 = lambda q: 0.5 * (0.6 + 50.4 * q**7)
    T29 = 0.38
    qe29 = get_marginal_roots(fpp29_3, T29)[-1]
    q_eff_crit = qe29 - fp29_3(qe29) / fpp29_3(qe29)

    # Verify absence of discontinuous 1RSB jump at q_eff = q_eff_crit
    _, _, _, best_crit = _find_1rsb_at_qeff(f29_3, fp29_3, fpp29_3, T29, q_eff_crit)
    assert best_crit is None, "Unexpected discontinuous 1RSB solution at q_eff_crit!"
    print(f"    Continuity check at q_eff_crit={q_eff_crit:.6f}: no discontinuous 1RSB saddle point found (continuous AT bifurcation).")

    # Verify exact O(alpha), O(alpha^2), O(alpha^3) scaling with exact 3D stationarity (dPhi/dm = 0)
    m_fine = np.linspace(0.35, 0.55, 11)
    dDelta_ratios = []
    for alpha in [1.0e-3, 2.0e-3, 4.0e-3]:
        q_rs_a, p_rs_a, _, best_a = _find_1rsb_at_qeff(f29_3, fp29_3, fpp29_3, T29, q_eff_crit - alpha, m_grid=m_fine)
        assert best_a is not None
        val_a, m_a, q0_a, q1_a, A_a, lam0_a, lam1_a = best_a
        assert lam0_a > 0.0 and lam1_a > 0.0
        dDelta = A_a - (1.0 - q_rs_a)
        dPhi = val_a - p_rs_a
        dDelta_ratios.append(dDelta / alpha**2)
        print(f"    alpha={alpha:.1e}: m*={m_a:.4f}, q1-q0={q1_a-q0_a:.6f} (ratio/alpha={(q1_a-q0_a)/alpha:.3f}), dDelta={dDelta:+.4e} (dDelta/alpha^2={dDelta/alpha**2:+.3f}), dPhi/alpha^3={dPhi/alpha**3:+.2f}")
    assert abs(dDelta_ratios[0] - dDelta_ratios[2]) / abs(dDelta_ratios[0]) < 0.05

    # Explicit step s=20 check from causal RS-BPD chain
    C29, D29, _, lamR29, _, rmax29, ok = solve_rs_bpd(f29_3, fp29_3, fpp29_3, T29, qe29, 25, T0=np.inf)
    assert ok and float(np.max(rmax29)) < 1e-10
    s = 20
    q_eff_20 = D29[s, s] - (1.0 / T29)**2 * fp29_3(D29[s, s]) * (1.0 - D29[s, s])**2
    q_rs, p_rs, lR, best = _find_1rsb_at_qeff(f29_3, fp29_3, fpp29_3, T29, q_eff_20)
    assert best is not None and lR < -1.0
    val, m_opt, q0_opt, q1_opt, A_opt, lam0_opt, lam1_opt = best
    assert lam0_opt > 0.0 and lam1_opt > 0.0
    rel_Delta = (A_opt - (1.0 - q_rs)) / (1.0 - q_rs)
    dPhi = val - p_rs
    assert abs(rel_Delta) < 2e-4 and abs(dPhi) < 1e-6
    print(f"    s=20 check: q_eff={q_eff_20:.6f} (alpha={q_eff_crit-q_eff_20:.4e}), lam_R={lR:+.4f}, m*={m_opt:.4f}, q0={q0_opt:.6f}, q1={q1_opt:.6f}, lam_1RSB=({lam0_opt:+.4f},{lam1_opt:+.4f}), rel_dDelta={rel_Delta:+.4e}, dPhi={dPhi:+.4e}")
    print("  [PASS] Theorem 2 verified.\n")


# =============================================================================
# Suite 3: Positive Agreement in Continuous-Hierarchy Marginal Glasses
#   3A: Pure FRSB WEB (T0=inf)
#   3B: 1-FRSB WEB with negative replicon (T0=inf)
#   3C: Static Gardner FRSB state-following (T0 < T_d, exact two-band DMFE)
# =============================================================================

def suite_3_positive_agreement():
    print("=" * 78)
    print("SUITE 3: Positive Agreement in Continuous-Hierarchy Marginal Glasses")
    print("=" * 78)

    # 3A. Pure FRSB WEB (T0 = inf): (2+4) lam=0.95 & (2+9) lam=0.95 at T=0.35
    for name, s_pow, lam, T in [("(2+4) lam=0.95", 4, 0.95, 0.35), ("(2+9) lam=0.95", 9, 0.95, 0.35)]:
        f = lambda q, l=lam, sp=s_pow: 0.5 * (l * q**2 + (1.0 - l) * q**sp)
        fp = lambda q, l=lam, sp=s_pow: 0.5 * (2.0 * l * q + sp * (1.0 - l) * q**(sp - 1))
        fpp = lambda q, l=lam, sp=s_pow: 0.5 * (2.0 * l + sp * (sp - 1) * (1.0 - l) * q**(sp - 2))
        fppp = lambda q, l=lam, sp=s_pow: 0.5 * (sp * (sp - 1) * (sp - 2) * (1.0 - l) * q**(sp - 3))
        qe = get_marginal_roots(fpp, T)[-1]
        int_E, _ = quad(lambda u: fp(u) * 0.5 * T * fppp(u) / (fpp(u)**1.5), 0.0, qe)
        E_ck = -(1.0 / T) * (f(1.0) - f(qe) + int_E)
        Tchi_ck = lambda c: T / np.sqrt(fpp(c))
        C, D, nu, lam_R, E, rmax, ok = solve_rs_bpd(f, fp, fpp, T, qe, 160, T0=np.inf)
        assert ok and float(np.max(rmax)) < 1e-10
        c_row, chi_row = bpd_parametric_curve(C, D, 160)
        c_grid = np.linspace(max(0.10, c_row[0] + 0.02), qe - 0.01, 25)
        b_vals = np.interp(c_grid, c_row, chi_row)
        ck_vals = np.array([Tchi_ck(c) for c in c_grid])
        max_chi_err = float(np.max(np.abs(b_vals - ck_vals)))
        e_err = abs(E[160] - E_ck)
        assert max_chi_err < 2e-3 and e_err < 2e-4
        print(f"  3A. {name} T={T}, T0=inf (L=160, max_res={np.max(rmax):.1e}): q_ea={qe:.5f}, E_BPD={E[160]:.6f} vs E_CK={E_ck:.6f} (|dE|={e_err:.2e}), max|dTchi|={max_chi_err:.5f}, Tchi(0)={chi_row[0]:.5f} vs {Tchi_ck(0.0):.5f}")

    # 3B. 1-FRSB WEB with negative replicon: (2+5) lam=0.70, T=0.45, T0=inf (L=200)
    lam25 = 0.70
    f25 = lambda q: 0.5 * (lam25 * q**2 + (1.0 - lam25) * q**5)
    fp25 = lambda q: 0.5 * (2.0 * lam25 * q + 5.0 * (1.0 - lam25) * q**4)
    fpp25 = lambda q: 0.5 * (2.0 * lam25 + 20.0 * (1.0 - lam25) * q**3)
    fppp25 = lambda q: 0.5 * (60.0 * (1.0 - lam25) * q**2)
    T25 = 0.45
    qe25 = get_marginal_roots(fpp25, T25)[-1]
    qa25 = brentq(lambda q: np.sqrt(fpp25(q) * fpp25(qe25)) - (fp25(qe25) - fp25(q)) / (qe25 - q), 1e-4, qe25 - 1e-4)
    m_jump25 = (T25 / np.sqrt(fpp25(qa25)) - (1.0 - qe25)) / (qe25 - qa25)
    int_E25, _ = quad(lambda u: fp25(u) * 0.5 * T25 * fppp25(u) / (fpp25(u)**1.5), 0.0, qa25)
    E_ck25 = -(1.0 / T25) * (f25(1.0) - f25(qe25) + m_jump25 * (f25(qe25) - f25(qa25)) + int_E25)
    def Tchi_ck25(c):
        return T25 / np.sqrt(fpp25(c)) if c <= qa25 else (1.0 - qe25) + m_jump25 * (qe25 - c)
    C25, D25, nu25, lamR25, E25, rmax25, ok25 = solve_rs_bpd(f25, fp25, fpp25, T25, qe25, 200, T0=np.inf)
    assert ok25 and float(np.max(rmax25)) < 1e-10 and float(np.min(lamR25[1:])) < 0.0
    c25, chi25 = bpd_parametric_curve(C25, D25, 200)
    cg25 = np.linspace(max(0.08, c25[0] + 0.02), qe25 - 0.01, 30)
    merr25 = float(np.max(np.abs(np.interp(cg25, c25, chi25) - np.array([Tchi_ck25(c) for c in cg25]))))
    assert abs(E25[200] - E_ck25) < 2e-3 and merr25 < 0.012
    print(f"  3B. 1-FRSB WEB (2+5) lam=0.70, T={T25}, T0=inf (L=200, max_res={np.max(rmax25):.1e}): band=[0,{qa25:.5f}]+jump(m={m_jump25:.5f}), min_lamR={np.min(lamR25[1:]):+.4f}, E_BPD={E25[200]:.6f} vs E_CK={E_ck25:.6f} (|dE|={abs(E25[200]-E_ck25):.2e}), max|dTchi|={merr25:.5f}")

    # 3C. Static Gardner FRSB State Following: (3+15) lam=0.90, T=0.30, T0=0.56856 < T_d=0.58099
    lam = 0.90
    def f315(q):
        q2 = q * q; q3 = q2 * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (lam * q3 + (1.0 - lam) * q8 * q4 * q3)
    def fp315(q):
        q2 = q * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (3.0 * lam * q2 + 15.0 * (1.0 - lam) * q8 * q4 * q2)
    def fpp315(q):
        q2 = q * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (6.0 * lam * q + 210.0 * (1.0 - lam) * q8 * q4 * q)
    def fppp315(q):
        return 0.5 * (6.0 * lam + 2730.0 * (1.0 - lam) * q**12)
    T = 0.30
    q_ea = get_marginal_roots(fpp315, T)[-1]
    q_d315 = brentq(lambda q: q * (1.0 - q) * fpp315(q) - fp315(q), 0.1, 0.9)
    assert abs(q_d315 * (1.0 - q_d315) * fpp315(q_d315) - fp315(q_d315)) < 1e-13
    T_d = float(np.sqrt(fp315(q_d315) * (1.0 - q_d315) / q_d315))
    q0_G = 0.78458
    q12_G = float(np.sqrt(q0_G - fp315(q0_G) / fpp315(q0_G)))
    T0_G = float(fp315(q12_G) / (q12_G * np.sqrt(fpp315(q0_G))))
    int_EG, _ = quad(lambda u: fp315(u) * 0.5 * T * fppp315(u) / (fpp315(u)**1.5), q0_G, q_ea)
    E_G = -(1.0 / T) * (f315(1.0) - f315(q_ea) + int_EG) - (1.0 / T0_G) * f315(q12_G)
    Tchi_G = float(T / np.sqrt(fpp315(q0_G)))

    C, D, nu, lam_R, E, rmax, ok = solve_rs_bpd(f315, fp315, fpp315, T, q_ea, 160, T0=T0_G)
    assert ok and float(np.max(rmax)) < 1e-10
    s = 160
    Tchi_b = (1.0 - D[s, s]) + float(np.sum(C[s, 1:s] - D[s, 1:s]))
    M0_b = float(np.sum((1.0 / T) * (fp315(C[s, 1:s]) - fp315(D[s, 1:s])) * (C[1:s, 0] - C[s, 0])))
    snaps_g, _, _, _ = solve_langevin_twoband(f315, fp315, fpp315, T, T0_G, dt=0.10, t_max=5120.0, B=16)
    snaps_g_fine, _, _, _ = solve_langevin_twoband(f315, fp315, fpp315, T, T0_G, dt=0.05, t_max=1280.0, B=16)
    # Match t=1280 between dt=0.10 and dt=0.05
    s1280_c = [sn for sn in snaps_g if abs(sn[0] - 1280.0) < 1e-6][0]
    s1280_f = snaps_g_fine[-1]
    assert abs(s1280_c[2] - s1280_f[2]) < 5e-5 and abs(s1280_c[1] - s1280_f[1]) < 5e-4
    tl, cl, el, tchil, _, _ = snaps_g[-1]
    assert abs(E[s] - E_G) < 2e-4 and abs(C[s, 0] - q12_G) < 3e-3 and abs(Tchi_b - Tchi_G) < 2e-3
    assert abs(el - E_G) < 6e-4 and abs(cl - q12_G) < 7e-3
    print(f"\n  3C. Static Gardner FRSB (3+15) lam=0.90, T={T}, T0={T0_G:.6f} < T_d={T_d:.5f}:")
    print(f"    Exact static Gardner   : q0={q0_G:.5f}, q12={q12_G:.5f}, E_G={E_G:.6f}, T*chi={Tchi_G:.5f}")
    print(f"    RS-BPD (L=160, res={np.max(rmax):.1e}): C(160,0)={C[s,0]:.5f}, E={E[s]:.6f}, T*chi={Tchi_b:.5f}, M0_BPD={M0_b:+.2e}, min_lamR={np.min(lam_R[1:]):+.4f}")
    print(f"    Two-band Lang (t={tl:6.1f}): C(t,0)={cl:.5f}, E={el:.6f}, T*chi={tchil:.5f} (dt=0.05 vs 0.10 at t=1280: |dE|={abs(s1280_c[2]-s1280_f[2]):.2e}, |dC0|={abs(s1280_c[1]-s1280_f[1]):.2e})")
    print("  [PASS] Positive agreement in pure FRSB WEB, 1-FRSB WEB, & static Gardner FRSB verified.\n")


# =============================================================================
# Suite 4: Theorem 3 Exact Identities, 1RSB (3+4) Benchmark, & 1-FRSB Diagnostics
# =============================================================================

def suite_4_seb_investigation():
    print("=" * 78)
    print("SUITE 4: Theorem 3 Identities, 1RSB (3+4) Benchmark, & 1-FRSB Diagnostics")
    print("=" * 78)

    def f34(q):
        q2 = q * q
        return 0.5 * q2 * (q + q2)
    def fp34(q):
        q2 = q * q
        return 1.5 * q2 + 2.0 * q2 * q
    def fpp34(q):
        return 3.0 * q + 6.0 * q * q

    T_MCT = 21.0 / (2.0 * np.sqrt(37.0 * np.sqrt(37.0) - 55.0))
    T34 = 0.50
    q_ea34 = get_marginal_roots(fpp34, T34)[-1]
    m34 = (1.0 - q_ea34) * (q_ea34 * fpp34(q_ea34) - fp34(q_ea34)) / (q_ea34 * fp34(q_ea34))
    E_th34 = -(1.0 / T34) * (f34(1.0) - f34(q_ea34) + m34 * f34(q_ea34))
    Tchi_th34 = (1.0 - q_ea34) + m34 * q_ea34

    # -------------------------------------------------------------------------
    # 4A. Exact two-band DMFE validation (Dense Heun + Citro-RT 2025 T=0 benchmark)
    # -------------------------------------------------------------------------
    print("  4A. Two-band dyadic (C, chi) DMFE solver validation:")
    T0_val = 1.010 * T_MCT
    Ch10, _, _, Eh10 = solve_langevin_heun(f34, fp34, fpp34, T34, T0_val, dt=0.01, Nsteps=500)
    sn_5_unp, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, T34, T0_val, dt=0.05, t_max=5.0, B=1000)
    sn_5_f, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, T34, T0_val, dt=0.05, t_max=5.0, B=16)
    sn_5_c, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, T34, T0_val, dt=0.10, t_max=5.0, B=16)
    err_e_f = abs(sn_5_f[-1][2] - Eh10[-1])
    err_c_f = abs(sn_5_f[-1][1] - Ch10[-1, 0])
    err_e_pr = abs(sn_5_f[-1][2] - sn_5_unp[-1][2])
    err_c_pr = abs(sn_5_f[-1][1] - sn_5_unp[-1][1])
    err_e_c = abs(sn_5_c[-1][2] - sn_5_f[-1][2])
    err_c_c = abs(sn_5_c[-1][1] - sn_5_f[-1][1])
    print(f"    Dense Heun & pruning cross-check at t=5.0 ((3+4) 1.010*T_MCT):")
    print(f"      Dense Heun (dt=0.01)      : C0={Ch10[-1,0]:.6f}, E={Eh10[-1]:.7f}")
    print(f"      Two-band unpruned (dt=0.05): C0={sn_5_unp[-1][1]:.6f}, E={sn_5_unp[-1][2]:.7f}")
    print(f"      Two-band B=16    (dt=0.05): C0={sn_5_f[-1][1]:.6f}, E={sn_5_f[-1][2]:.7f} (vs Heun |dC0|={err_c_f:.2e}, |dE|={err_e_f:.2e}; pruning |dE|={err_e_pr:.2e})")
    print(f"      Two-band B=16    (dt=0.10): C0={sn_5_c[-1][1]:.6f}, E={sn_5_c[-1][2]:.7f} (vs dt=0.05 |dC0|={err_c_c:.2e}, |dE|={err_e_c:.2e})")
    assert err_e_f < 2.5e-4 and err_c_f < 2.5e-4 and err_e_pr < 2e-5 and err_c_pr < 1e-4
    assert err_e_c < 2e-4 and err_c_c < 1e-3

    # Equilibrium FDT & constant-energy machine-precision verification on pruned two-band grid (B=16)
    for Teq in [0.85, 0.78]:
        E_eq_exact = -(1.0 / Teq) * f34(1.0)
        sn_eq, _, cr_eq, chir_eq = solve_langevin_twoband(f34, fp34, fpp34, Teq, Teq, dt=0.10, t_max=160.0, B=16)
        max_e_eq = max(abs(sn[2] - E_eq_exact) for sn in sn_eq)
        max_fdt_eq = float(np.max(np.abs(Teq * chir_eq - (1.0 - cr_eq))))
        assert max_e_eq < 1e-13 and max_fdt_eq < 1e-13
        print(f"    Equilibrium FDT check (T=T0={Teq:.2f}, dt=0.10, B=16, t=160.0): max|E-E_eq|={max_e_eq:.2e}, max|T*chi-(1-C)|={max_fdt_eq:.2e}")

    # Citro & Ricci-Tersenghi (2504.12367) T=0, T0=1.001*T_MCT benchmark
    sn_crt, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, 0.0, 1.001 * T_MCT, dt=0.10, t_max=2560.0, B=16)
    e_seq = [sn[2] for sn in sn_crt]
    assert all(e_seq[i + 1] < e_seq[i] for i in range(len(e_seq) - 1)), "Energy must decrease monotonically at T=0!"
    assert abs(sn_crt[-1][4] - 6.0) < 0.05
    print(f"    Citro & Ricci-Tersenghi (2504.12367) T=0, T0=1.001*T_MCT benchmark (dt=0.10, B=16):")
    print(f"      t={sn_crt[-1][0]:6.1f}: C0={sn_crt[-1][1]:.6f}, E={sn_crt[-1][2]:.7f} (strictly decreasing), mu={sn_crt[-1][4]:.4f} (-> 6)")

    # -------------------------------------------------------------------------
    # 4B. 1RSB (3+4) Benchmark (T=0.50, T0 = 1.010 and 1.015 T_MCT)
    #     NOTE: (3+4) is 1RSB (not a continuous overlap hierarchy).
    # -------------------------------------------------------------------------
    print(f"\n  4B. 1RSB (3+4) Benchmark, T={T34} (T_MCT={T_MCT:.6f}, q_ea={q_ea34:.6f}, m_1RSB={m34:.5f}):")
    print(f"      Exact 1RSB threshold: E_th={E_th34:.6f}, T*chi_th={Tchi_th34:.5f}")

    for mult in [1.010, 1.015]:
        T0 = mult * T_MCT
        beta0 = 1.0 / T0
        beta = 1.0 / T34
        # Step-1 energy comparison using dense Heun dt=0.01
        Ch, _, _, Eh = solve_langevin_heun(f34, fp34, fpp34, T34, T0, dt=0.01, Nsteps=300)
        c0_h = Ch[:, 0]
        i1 = int(np.where(c0_h <= q_ea34)[0][0])
        frac = (c0_h[i1 - 1] - q_ea34) / (c0_h[i1 - 1] - c0_h[i1])
        t1 = (i1 - 1 + frac) * 0.01
        E_L1 = Eh[i1 - 1] + frac * (Eh[i1] - Eh[i1 - 1])

        # Strictly converged RS-BPD to L=400 (checking ok=True and max_res < 1e-10!)
        L_bpd = 400
        Cb, Db, nub, lamRb, Eb, rmaxb, okb = solve_rs_bpd(f34, fp34, fpp34, T34, q_ea34, L_bpd, T0=T0)
        assert okb and float(np.max(rmaxb)) < 1e-10, f"RS-BPD failed at T0={mult}*T_MCT!"

        # Verify exact finite-s v=0 memory-overlap balance identity at s=L_bpd
        sb = L_bpd
        lhs_v0 = (T34 / (1.0 - Db[sb, sb]) - beta * float(np.sum(fp34(Cb[sb, 1:sb]) - fp34(Db[sb, 1:sb])))) * Cb[sb, 0] + T34 * nub[sb] * Cb[sb - 1, 0] - beta0 * fp34(Cb[sb, 0])
        M0_bpd = beta * float(np.sum((fp34(Cb[sb, 1:sb]) - fp34(Db[sb, 1:sb])) * (Cb[1:sb, 0] - Cb[sb, 0])))
        v0_err = abs(lhs_v0 - M0_bpd)
        assert v0_err < 1e-11
        cb_row, chib_row = bpd_parametric_curve(Cb, Db, sb)
        assert abs(nub[sb]) < 1e-8 and Eb[sb] < E_th34

        print(f"\n    T0={mult:.3f}*T_MCT ({T0:.6f}):")
        print(f"      Step-1 energy: E_BPD(1)={Eb[1]:.6f} vs E_Lang(t1={t1:.4f})={E_L1:.6f} (E_Lang-E_BPD={E_L1-Eb[1]:+.6f})")
        print(f"      Exact finite-s v=0 balance identity (s={sb}): M0_BPD={M0_bpd:.8f}, |LHS-RHS|={v0_err:.2e}")
        print(f"      RS-BPD p=q_EA (L={L_bpd}, ok={okb}, max_res={np.max(rmaxb):.2e}):")
        for sc in [50, 100, 200, 300, 400]:
            dlt = q_ea34 - Db[sc, sc - 1]
            tc_sc = (1.0 - Db[sc, sc]) + float(np.sum(Cb[sc, 1:sc] - Db[sc, 1:sc]))
            print(f"        s={sc:3d}: C0={Cb[sc,0]:.6f}, E={Eb[sc]:.9f} (E-Eth={Eb[sc]-E_th34:+.6f}), Tchi={tc_sc:.6f}, nu={nub[sc]:+.3e}, delta={dlt:.3e}, lamR={lamRb[sc]:+.3e}")

        # Explicit p-sensitivity test (Request 1: p-0.002 breaks down, p+0.002 drifts with working constraint!)
        if mult == 1.010:
            Cm, Dm, num, lamRm, Em, rmaxm, okm = solve_rs_bpd(f34, fp34, fpp34, T34, q_ea34 - 0.002, 100, T0=T0)
            assert not okm, "Expected RS breakdown at p = q_EA - 0.002!"
            s_stop = len(Em) - 1
            print(f"      RS-BPD p=q_EA-0.002: genuine RS breakdown at s={s_stop+1} (last valid s={s_stop}: lamR={lamRm[s_stop]:+.4f}, C0={Cm[s_stop,0]:.6f}, ok={okm})")

        Cp, Dp, nup, lamRp, Ep, rmaxp, okp = solve_rs_bpd(f34, fp34, fpp34, T34, q_ea34 + 0.002, L_bpd, T0=T0)
        assert okp and float(np.max(rmaxp)) < 1e-10
        assert abs(nup[L_bpd]) > 1.5e-4 and lamRp[L_bpd] > 0.25 and Cp[L_bpd, 0] < Cb[L_bpd, 0] - 0.002
        Tchip = (1.0 - Dp[L_bpd, L_bpd]) + float(np.sum(Cp[L_bpd, 1:L_bpd] - Dp[L_bpd, 1:L_bpd]))
        print(f"      RS-BPD p=q_EA+0.002 (L={L_bpd}, ok={okp}, max_res={np.max(rmaxp):.2e}): C0(100->400)={Cp[100,0]:.6f}->{Cp[L_bpd,0]:.6f} (shift={Cp[L_bpd,0]-Cb[L_bpd,0]:+.5f}), E={Ep[L_bpd]:.7f}, Tchi={Tchip:.6f}, nu={nup[L_bpd]:+.3e}, lamR={lamRp[L_bpd]:+.3f}")

        # Exact-FDT two-band Langevin DMFE up to t = 40960 (dt=0.16, B=16)
        sn_l, tg_l, crow_l, chirow_l = solve_langevin_twoband(f34, fp34, fpp34, T34, T0, dt=0.16, t_max=40960.0, B=16)
        e_l_seq = [sn[2] for sn in sn_l if sn[0] >= 10.0]
        assert all(e_l_seq[i + 1] < e_l_seq[i] for i in range(len(e_l_seq) - 1)), "Two-band Langevin E must decrease monotonically!"
        tl, cl, el, tchil, _, Ml = sn_l[-1]
        assert cl < Cb[sb, 0] - 0.010, f"Expected Langevin C={cl} below BPD C={Cb[sb,0]}!"
        assert tchil > chib_row[0] + 0.006, f"Expected Langevin Tchi={tchil} above BPD Tchi={chib_row[0]}!"
        assert el > Eb[sb] + 0.0002, f"Expected Langevin E={el} above BPD E={Eb[sb]}!"
        if mult == 1.015:
            assert el > E_th34 and Eb[sb] < E_th34
        print(f"      Two-band Lang (dt=0.16, B=16, t={tl:.1f}, M={Ml}): E={el:.7f} (E-Eth={el-E_th34:+.6f}), C0={cl:.6f} < {Cb[sb,0]:.6f}, Tchi={tchil:.6f} > {chib_row[0]:.6f}")

        pts = [0.46, 0.50, 0.60, 0.70] if mult == 1.010 else [0.40, 0.50, 0.60, 0.70]
        p_str = ", ".join(f"C={c:.2f}:{np.interp(c, cb_row, chib_row):.4f}/{np.interp(c, crow_l, T34 * chirow_l):.4f}" for c in pts)
        print(f"      Parametric T*chi(C) BPD(L=400)/Lang(t=40960): {p_str}")

        if mult == 1.010:
            # Genuine (dt, B) convergence check: vary BOTH dt (0.08 vs 0.16) AND B (16 vs 24)!
            sn_b24, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, T34, T0, dt=0.16, t_max=5120.0, B=24)
            sn_dt08, _, _, _ = solve_langevin_twoband(f34, fp34, fpp34, T34, T0, dt=0.08, t_max=2560.0, B=16)
            s2560_b16 = [sn for sn in sn_l if abs(sn[0] - 2560.0) < 1e-6][0]
            s2560_fine = sn_dt08[-1]
            s5120_b16 = [sn for sn in sn_l if abs(sn[0] - 5120.0) < 1e-6][0]
            s5120_b24 = sn_b24[-1]
            assert abs(s2560_b16[2] - s2560_fine[2]) < 2.5e-5 and abs(s2560_b16[1] - s2560_fine[1]) < 2.0e-3
            assert abs(s5120_b24[2] - s5120_b16[2]) < 1e-5 and abs(s5120_b24[1] - s5120_b16[1]) < 1e-3
            print(f"      Lang (dt,B) check at t=2560 (B=16): dt=0.08 C0={s2560_fine[1]:.6f}, E={s2560_fine[2]:.7f} vs dt=0.16 C0={s2560_b16[1]:.6f}, E={s2560_b16[2]:.7f} (|dE|={abs(s2560_b16[2]-s2560_fine[2]):.2e}, |dC0|={abs(s2560_b16[1]-s2560_fine[1]):.2e})")
            print(f"      Lang (dt,B) check at t=5120 (dt=0.16): B=16 C0={s5120_b16[1]:.6f}, E={s5120_b16[2]:.7f} vs B=24 C0={s5120_b24[1]:.6f}, E={s5120_b24[2]:.7f} (|dE|={abs(s5120_b24[2]-s5120_b16[2]):.2e}, |dC0|={abs(s5120_b24[1]-s5120_b16[1]):.2e})")

    # -------------------------------------------------------------------------
    # 4C. Continuous-Hierarchy 1-FRSB (3+4+16) Finite-(L,t) Diagnostics
    #     (Explicitly documenting why no continuous-hierarchy counterexample is claimed)
    # -------------------------------------------------------------------------
    c3, c4, c16 = 0.50, 0.45, 0.05
    def f16(q):
        q2 = q * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (c3 * q2 * q + c4 * q4 + c16 * q8 * q8)
    def fp16(q):
        q2 = q * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (3.0 * c3 * q2 + 4.0 * c4 * q2 * q + 16.0 * c16 * q8 * q4 * q2 * q)
    def fpp16(q):
        q2 = q * q; q4 = q2 * q2; q8 = q4 * q4
        return 0.5 * (6.0 * c3 * q + 12.0 * c4 * q2 + 240.0 * c16 * q8 * q4 * q2)
    fppp16 = lambda q: 0.5 * (6.0 * c3 + 24.0 * c4 * q + 3360.0 * c16 * q**13)
    f4_16 = lambda q: 0.5 * (24.0 * c4 + 43680.0 * c16 * q**12)

    qs = np.linspace(0.05, 0.999, 10000)
    q_d = brentq(lambda q: q * (1.0 - q) * fpp16(q) - fp16(q), 0.1, 0.9)
    assert abs(q_d * (1.0 - q_d) * fpp16(q_d) - fp16(q_d)) < 1e-13
    T_d = float(np.sqrt(fp16(q_d) * (1.0 - q_d) / q_d))
    conc = f4_16(qs) * fpp16(qs) - 1.5 * fppp16(qs)**2
    idx_c = np.where(conc > 0.0)[0]
    qc_lo, qc_hi = float(qs[idx_c[0]]), float(qs[idx_c[-1]])
    qa = brentq(lambda q: (q * fpp16(q) - fp16(q)) / (q * fp16(q)) - fppp16(q) / (2.0 * fpp16(q)), qc_lo, qc_hi)
    T16 = 0.24
    q_ea16 = get_marginal_roots(fpp16, T16)[-1]
    assert qc_lo < qa < q_ea16 < qc_hi
    m0 = 0.5 * T16 * fppp16(qa) / (fpp16(qa)**1.5)
    xF = 0.5 * T16 * fppp16(q_ea16) / (fpp16(q_ea16)**1.5)
    int_E16, _ = quad(lambda u: fp16(u) * 0.5 * T16 * fppp16(u) / (fpp16(u)**1.5), qa, q_ea16)
    E_th16 = -(1.0 / T16) * (f16(1.0) - f16(q_ea16) + int_E16 + m0 * f16(qa))
    int_X16, _ = quad(lambda u: 0.5 * T16 * fppp16(u) / (fpp16(u)**1.5), qa, q_ea16)
    Tchi_th16 = (1.0 - q_ea16) + int_X16 + m0 * qa
    Delta_qa = T16 / np.sqrt(fpp16(qa))
    G_max = max(-quad(lambda u: fpp16(u) * (Delta_qa + m0 * (qa - u)) - fpp16(qa) * Delta_qa + m0 * (fp16(qa) - fp16(u)), qt, qa)[0]
                for qt in np.linspace(1e-3, qa - 1e-3, 60))
    assert G_max < 0.0

    print(f"\n  4C. Continuous-Hierarchy 1-FRSB (3+4+16) Finite-(L,t) Diagnostics (counterexample withdrawn):")
    print(f"      c=(0.50, 0.45, 0.05), T={T16}, T_d={T_d:.6f} (q_d={q_d:.5f}), 1-FRSB band=[{qa:.6f}, {q_ea16:.6f}] (m0={m0:.5f}, xF={xF:.5f})")
    print(f"      max G(0,qa)={G_max:+.3e}, Exact threshold: E_th={E_th16:.6f}, T*chi_th={Tchi_th16:.5f}")

    for mult in [1.005, 1.010, 1.012]:
        T0 = mult * T_d
        Cb, Db, nub, lamRb, Eb, rmaxb, okb = solve_rs_bpd(f16, fp16, fpp16, T16, q_ea16, 300, T0=T0)
        assert okb and float(np.max(rmaxb)) < 1e-10
        Tchib = (1.0 - Db[300, 300]) + float(np.sum(Cb[300, 1:300] - Db[300, 1:300]))
        sn16, _, _, _ = solve_langevin_twoband(f16, fp16, fpp16, T16, T0, dt=0.10, t_max=5120.0, B=16)
        s_prev = sn16[-2]
        s_last = sn16[-1]
        # Verify BOTH non-vanishing BPD nu_L and ongoing Langevin relaxation (no controlled asymptotic claim!)
        assert abs(nub[300]) > 4.0e-4
        assert s_last[2] < s_prev[2] - 1.5e-4 and s_last[1] < s_prev[1] - 5.0e-3
        assert s_last[1] > Cb[300, 0]
        print(f"    T0={mult:.3f}*T_d ({T0:.6f}):")
        print(f"      BPD(L=300, ok={okb}, res={np.max(rmaxb):.1e}): E={Eb[300]:.6f} (E-Eth={Eb[300]-E_th16:+.6f}), C0={Cb[300,0]:.5f}, Tchi={Tchib:.5f}, nu={nub[300]:+.2e} (still O(1e-4)!)")
        print(f"      Lang(t={s_prev[0]:.0f}->{s_last[0]:.0f}): E={s_prev[2]:.6f}->{s_last[2]:.6f} (E-Eth={s_last[2]-E_th16:+.6f}), C0={s_prev[1]:.5f}->{s_last[1]:.5f} (> C_BPD), Tchi={s_last[3]:.5f} (still relaxing)")

    print("  [PASS] Suite 4 identities, 1RSB benchmark, and 1-FRSB diagnostics verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    suite_1_schur_and_step1()
    suite_2_boundary_layer_and_rsb()
    suite_3_positive_agreement()
    suite_4_seb_investigation()
    elapsed = time.time() - t_start
    print("=" * 78)
    print(f"ALL 4 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.2f}s.")
    print("=" * 78)
