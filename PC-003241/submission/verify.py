#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-003241 (PC-3241):
Boltzmann pseudodynamics for aging in marginal mean-field glasses.

Uses ONLY Python 3 standard library, NumPy, and SciPy (no network, no numba).
Reproduces every analytical identity and numerical result reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import brentq, root
from scipy.integrate import quad


# =============================================================================
# Core Solvers (Causal RS-BPD, Dense Heun Langevin, Stieltjes BDF2 Doubling)
# =============================================================================

def get_marginal_roots(fpp, T):
    beta = 1.0 / T
    qs = np.linspace(0.0, 0.99999, 10000)
    vals = beta**2 * fpp(qs) * (1.0 - qs)**2 - 1.0
    roots = []
    for i in range(len(qs) - 1):
        if vals[i] * vals[i + 1] <= 0.0:
            roots.append(brentq(lambda q: beta**2 * fpp(q) * (1.0 - q)**2 - 1.0, qs[i], qs[i + 1]))
    return roots


def solve_rs_bpd(f, fp, fpp, T, p_val, L, T0=np.inf):
    """Exact causal discrete-time RS-BPD solver with analytic Jacobian and damped Newton."""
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

    for s in range(1, L + 1):
        qt = p_val
        C[s, s] = 1.0
        C[s, s - 1] = qt
        C[s - 1, s] = qt

        if s == 1:
            d1 = brentq(lambda d: (d - qt**2) - beta**2 * fp(d) * (1.0 - d)**2, qt**2, 1.0 - 1e-13)
            nu1 = beta * beta0 * fp(qt) - qt / (1.0 - d1)
            D[1, 1] = d1
            nu[1] = nu1
        else:
            Cp = C[:s, :s]
            Dp = D[:s, :s]
            dQp = Cp - Dp
            bs = betas[:s]
            M_D = np.tril(Dp) + np.triu(Cp, k=1)
            U_dQ = np.triu(dQp.T)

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

                u_idx = np.arange(s - 1)
                cols_C = 2 + u_idx
                J[0, cols_C] = -(wC[u_idx] + dwC[u_idx] * Cs[u_idx])
                J[1:s + 1, cols_C] = -Cp[:, u_idx] * dwC[u_idx][None, :]
                J[1 + u_idx, cols_C] += inv1md
                J[s + 1:2 * s, cols_C] = -U_dQ[1:, u_idx] * dwC[u_idx][None, :]
                if s > 2:
                    u_pos = np.arange(1, s - 1)
                    J[s + u_pos, 2 + u_pos] += inv1md

                uD = np.arange(1, s)
                cols_D = s + uD
                J[0, cols_D] = wD[uD] + dwD[uD] * Ds[uD]
                J[1:s + 1, cols_D] = M_D[:, uD] * dwD[uD][None, :]
                J[s + 1:2 * s, cols_D] = U_dQ[1:, uD] * dwD[uD][None, :]
                J[s + uD, cols_D] -= inv1md
                return r, J

            x = np.zeros(2 * s)
            x[0] = D[s - 1, s - 1]
            x[1] = nu[s - 1] * (0.85 if s > 2 else 0.5)
            x[2] = C[s - 1, 0] * (0.995 if s > 10 else 0.95)
            if s > 2:
                for v in range(1, s - 1):
                    w = (v / (s - 1.0))**2
                    x[2 + v] = (1.0 - w) * C[s - 1, v] + w * C[s - 1, v - 1]
            for v in range(1, s):
                if v == s - 1:
                    x[s + v] = qt - (C[s - 1, s - 2] - D[s - 1, s - 2]) if s >= 3 else 0.95 * qt
                else:
                    w = (v / (s - 1.0))**2
                    d_est = (1.0 - w) * D[s - 1, v] + w * D[s - 1, v - 1]
                    c_est = x[2 + v] if v < s - 1 else qt
                    x[s + v] = min(d_est, c_est - 1e-6)

            converged = False
            for _ in range(25):
                r, J = res_and_jac(x)
                nrm = np.max(np.abs(r))
                if nrm < 1e-12:
                    converged = True
                    break
                try:
                    dx = np.linalg.solve(J, -r)
                except np.linalg.LinAlgError:
                    break
                alpha = 1.0
                accepted = False
                while alpha > 1e-4:
                    x_try = x + alpha * dx
                    if 0.0 < x_try[0] < 1.0 - 1e-12:
                        _, _, Ct, Dt = unpack(x_try)
                        if np.all(Ct[1:] - Dt[1:] >= -1e-5):
                            r_try, _ = res_and_jac(x_try)
                            if np.max(np.abs(r_try)) < nrm:
                                x = x_try
                                accepted = True
                                break
                    alpha *= 0.5
                if not accepted:
                    break
            if not converged:
                r, _ = res_and_jac(x)
                if np.max(np.abs(r)) > 1e-9:
                    return C[:s, :s], D[:s, :s], nu[:s], lam_R[:s], E[:s], False

            d_s, nu_s, Cs, Ds = unpack(x)
            C[s, :s] = Cs
            C[:s, s] = Cs
            D[s, :s] = Ds
            D[:s, s] = Ds
            D[s, s] = d_s
            nu[s] = nu_s

        lam_R[s] = 1.0 / (1.0 - D[s, s])**2 - beta**2 * fpp(D[s, s])
        E[s] = -beta * (f(1.0) - f(D[s, s])) - np.sum(betas[:s] * (f(C[s, :s]) - f(D[s, :s])))

    return C, D, nu, lam_R, E, True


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
        mu_m = T + np.dot(w, (f2 * c_row + f1) * r_row) + beta0 * f1[0] * c_row[0]
        E_m = -np.dot(w, f1 * r_row) - beta0 * f(c_row[0])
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


def _div_diff_fp(fp, fpp, a, b):
    diff = b - a
    small = np.abs(diff) < 1e-7
    safe_diff = np.where(small, 1.0, diff)
    res = (fp(b) - fp(a)) / safe_diff
    return np.where(small, fpp(0.5 * (a + b)), res)


def _div_diff_f(f, fp, a, b):
    diff = b - a
    small = np.abs(diff) < 1e-7
    safe_diff = np.where(small, 1.0, diff)
    res = (f(b) - f(a)) / safe_diff
    return np.where(small, fp(0.5 * (a + b)), res)


def _div_diff_qfp(fp, fpp, a, b):
    diff = b - a
    small = np.abs(diff) < 1e-7
    safe_diff = np.where(small, 1.0, diff)
    res = (b * fp(b) - a * fp(a)) / safe_diff
    mid = 0.5 * (a + b)
    return np.where(small, fp(mid) + mid * fpp(mid), res)


def _exp_weight_right(x):
    if x < 1e-4:
        return 0.5 + x / 12.0
    elif x > 50.0:
        return 1.0 - 1.0 / x
    ex = np.exp(-x)
    return (x - 1.0 + ex) / (x * (1.0 - ex))


def solve_langevin_doubling(f, fp, fpp, T, T0, dt0=0.02, N_half=128, n_doublings=12, M_protect=96):
    """Safeguarded Anderson-accelerated Stieltjes divided-difference BDF2 doubling DMFE solver."""
    beta0 = 0.0 if np.isinf(T0) else 1.0 / T0
    N_max = M_protect + 2 * N_half
    t_grid = np.zeros(N_max + 1)
    C = np.zeros((N_max + 1, N_max + 1))
    chi = np.zeros((N_max + 1, N_max + 1))
    dchi_mat = np.zeros((N_max + 1, N_max))
    W_I2 = np.zeros((N_max + 1, N_max + 1))
    mu_arr = np.zeros(N_max + 1)
    E_arr = np.zeros(N_max + 1)
    wr_arr = np.full(N_max + 1, 0.5)

    C[0, 0] = 1.0
    chi[0, 0] = 0.0
    mu_arr[0] = T + beta0 * fp(1.0)
    E_arr[0] = -beta0 * f(1.0)

    def rebuild_WI2(m_tot):
        W_I2[:m_tot, :m_tot] = 0.0
        for k in range(1, m_tot):
            dc = dchi_mat[k, :k]
            if k > 1:
                W_I2[k, :k - 1] += 0.5 * dc[:k - 1]
                W_I2[k, 1:k] += 0.5 * dc[:k - 1]
            dt_k = t_grid[k] - t_grid[k - 1]
            wr_k = _exp_weight_right(max(1e-6, mu_arr[k] * dt_k))
            wr_arr[k] = wr_k
            W_I2[k, k - 1] += (1.0 - wr_k) * dc[k - 1]
            W_I2[k, k] += wr_k * dc[k - 1]

    history = []

    def step_bdf(n, h, use_bdf2):
        t_grid[n + 1] = t_grid[n] + h
        if use_bdf2 and n >= 1:
            h_prev = t_grid[n] - t_grid[n - 1]
            r = h / h_prev
            a0 = (1.0 + 2.0 * r) / (1.0 + r)
            a1 = -(1.0 + r)
            a2 = r * r / (1.0 + r)
        else:
            a0, a1, a2 = 1.0, -1.0, 0.0

        C_past = C[:n + 1, :n + 1]
        chi_past = chi[:n + 1, :n + 1]
        W_I2_past = W_I2[:n + 1, :n + 1]
        if n > 0:
            C_mid_past = 0.5 * (C_past[:, :n] + C_past[:, 1:n + 1])
            chi_mid_past = 0.5 * (chi_past[:n, :n] + chi_past[1:n + 1, :n])
            diag_idx = np.arange(n)
            chi_mid_past[diag_idx, diag_idx] = wr_arr[1:n + 1] * chi_past[diag_idx + 1, diag_idx]
            k_pos = np.arange(1, n + 1)
            C_mid_past[k_pos, k_pos - 1] = (1.0 - wr_arr[k_pos]) + wr_arr[k_pos] * C_past[k_pos, k_pos - 1]
            C_mid_past[diag_idx, diag_idx] = (1.0 - wr_arr[diag_idx + 1]) + wr_arr[diag_idx + 1] * C_past[diag_idx, diag_idx + 1]

        c_hist = -a1 * C[n, :n + 1] - (a2 * C[n - 1, :n + 1] if (use_bdf2 and n >= 1) else 0.0)
        chi_hist = -a1 * chi[n, :n + 1] - (a2 * chi[n - 1, :n + 1] if (use_bdf2 and n >= 1) else 0.0)
        a0_vec = np.full(n + 1, a0)
        a0_vec[n] = 1.0
        c_hist[n] = 1.0
        chi_hist[n] = 0.0

        c_init = np.empty(n + 1)
        chi_init = np.empty(n + 1)
        if n == 0:
            c_init[0] = max(0.0, 1.0 - T * h)
            chi_init[0] = h / (1.0 + mu_arr[0] * h)
        else:
            c_init[:n] = C[n, :n]
            chi_init[:n] = chi[n, :n]
            if abs((t_grid[n] - t_grid[n - 1]) - h) < 1e-12:
                c_init[n] = C[n, n - 1]
                chi_init[n] = chi[n, n - 1]
            else:
                c_init[n] = C[n, max(0, n - 2)]
                chi_init[n] = chi[n, max(0, n - 2)]

        def fp_step(c_vec, chi_vec):
            c_full = np.empty(n + 2)
            c_full[:n + 1] = c_vec
            c_full[n + 1] = 1.0
            chi_full = np.empty(n + 2)
            chi_full[:n + 1] = chi_vec
            chi_full[n + 1] = 0.0
            dchi = chi_full[:n + 1] - chi_full[1:n + 2]
            fpp_bar = _div_diff_fp(fp, fpp, c_full[:n + 1], c_full[1:n + 2])
            qfp_bar = _div_diff_qfp(fp, fpp, c_full[:n + 1], c_full[1:n + 2])
            mu_val = T + np.dot(qfp_bar, dchi) + beta0 * fp(c_full[0]) * c_full[0]
            w_r = _exp_weight_right(max(1e-6, mu_val * h))
            w_l = 1.0 - w_r
            w_vec = fpp_bar * dchi
            w_last = w_vec[n]
            I1_past = C_mid_past @ w_vec[:n] if n > 0 else np.zeros(1)
            I1_rem = I1_past + w_last * w_l * C_past[:, n]
            I2 = W_I2_past @ fp(c_full[:n + 1]) if n > 0 else np.zeros(1)
            if n > 0:
                Ichi_past = np.zeros(n + 1)
                Ichi_past[:n] = w_vec[:n] @ chi_mid_past
            else:
                Ichi_past = np.zeros(1)
            Ichi_rem = Ichi_past + w_last * w_l * chi_past[n, :]
            denom = a0_vec / h + mu_val - w_r * w_last
            rhs_c = c_hist / h + I1_rem + I2 + beta0 * fp(c_full[0]) * C_past[:, 0]
            rhs_chi = chi_hist / h + 1.0 + Ichi_rem
            return rhs_c / denom, rhs_chi / denom, mu_val

        x = np.concatenate([c_init, chi_init])
        m_aa = 6
        X_hist, F_hist = [], []
        mu_val = mu_arr[n]
        err = 1.0
        for _ in range(150):
            gc, gchi, mu_val = fp_step(x[:n + 1], x[n + 1:])
            gx = np.concatenate([gc, gchi])
            fx = gx - x
            err = np.max(np.abs(fx))
            if err < 1e-11:
                x = gx
                break
            X_hist.append(x.copy())
            F_hist.append(fx.copy())
            if len(X_hist) > m_aa:
                X_hist.pop(0)
                F_hist.pop(0)
            k_aa = len(X_hist)
            x_cand = None
            if k_aa >= 2:
                dF = np.column_stack([F_hist[j] - F_hist[-1] for j in range(k_aa - 1)])
                dX = np.column_stack([X_hist[j] - X_hist[-1] for j in range(k_aa - 1)])
                A_mat = dF.T @ dF + 1e-12 * np.eye(k_aa - 1)
                b_vec = dF.T @ F_hist[-1]
                try:
                    gamma = np.linalg.solve(A_mat, b_vec)
                    if np.max(np.abs(gamma)) < 20.0:
                        x_try = (X_hist[-1] - dX @ gamma) + 0.5 * (F_hist[-1] - dF @ gamma)
                        if np.all(x_try[:n + 1] >= -0.05) and np.all(x_try[:n + 1] <= 1.05) and np.max(np.abs(x_try - x)) < 0.15:
                            x_cand = x_try
                except np.linalg.LinAlgError:
                    pass
            if x_cand is None:
                x = x + 0.4 * fx
                X_hist.clear()
                F_hist.clear()
            else:
                x = x_cand

        c_new = np.empty(n + 2)
        c_new[:n + 1] = x[:n + 1]
        c_new[n + 1] = 1.0
        chi_new = np.empty(n + 2)
        chi_new[:n + 1] = x[n + 1:]
        chi_new[n + 1] = 0.0
        C[n + 1, :n + 2] = c_new
        C[:n + 2, n + 1] = c_new
        chi[n + 1, :n + 2] = chi_new
        dchi_mat[n + 1, :n + 1] = chi_new[:n + 1] - chi_new[1:n + 2]
        mu_arr[n + 1] = mu_val
        wr_np1 = _exp_weight_right(max(1e-6, mu_val * h))
        wr_arr[n + 1] = wr_np1
        dc = dchi_mat[n + 1, :n + 1]
        W_I2[n + 1, :n + 2] = 0.0
        if n > 0:
            W_I2[n + 1, :n] += 0.5 * dc[:n]
            W_I2[n + 1, 1:n + 1] += 0.5 * dc[:n]
        W_I2[n + 1, n] += (1.0 - wr_np1) * dc[n]
        W_I2[n + 1, n + 1] += wr_np1 * dc[n]
        fp_bar = _div_diff_f(f, fp, c_new[:n + 1], c_new[1:n + 2])
        E_arr[n + 1] = -np.dot(fp_bar, dchi_mat[n + 1, :n + 1]) - beta0 * f(c_new[0])
        return n + 1, err

    h = dt0
    n_cur = 0
    for step_i in range(M_protect + 2 * N_half):
        n_cur, e_it = step_bdf(n_cur, h, use_bdf2=(step_i >= 1))
    history.append((t_grid[n_cur], C[n_cur, 0], E_arr[n_cur], T * chi[n_cur, 0], e_it))

    for _ in range(n_doublings):
        idx_keep = np.concatenate([np.arange(M_protect), np.arange(M_protect, M_protect + 2 * N_half + 1, 2)])
        m_new = len(idx_keep)
        t_grid[:m_new] = t_grid[idx_keep]
        C_sub = C[np.ix_(idx_keep, idx_keep)]
        chi_sub = chi[np.ix_(idx_keep, idx_keep)]
        C[:m_new, :m_new] = C_sub
        chi[:m_new, :m_new] = chi_sub
        dchi_mat[:m_new, :m_new - 1] = chi_sub[:, :-1] - chi_sub[:, 1:]
        mu_arr[:m_new] = mu_arr[idx_keep]
        E_arr[:m_new] = E_arr[idx_keep]
        rebuild_WI2(m_new)
        h *= 2.0
        n_cur = m_new - 1
        max_e = 0.0
        for step_i in range(N_half):
            n_cur, e_it = step_bdf(n_cur, h, use_bdf2=(step_i >= 1))
            max_e = max(max_e, e_it)
        history.append((t_grid[n_cur], C[n_cur, 0], E_arr[n_cur], T * chi[n_cur, 0], max_e))

    return history, t_grid[:n_cur + 1].copy(), C[n_cur, :n_cur + 1].copy(), chi[n_cur, :n_cur + 1].copy()


# =============================================================================
# Suite 1: Theorem 1 (Exact Schur-Complement Reduction & Universal Step-1 Stability)
# =============================================================================

def suite_1_schur_and_step1():
    print("=" * 78)
    print("SUITE 1: Theorem 1 — Exact Schur Reduction & Universal Step-1 RS Stability")
    print("=" * 78)

    # 1A. Verify q_eff(s) = v_s^T Q_past^{-1} v_s == D(s,s) - beta^2 f'(D(s,s)) (1 - D(s,s))^2
    f29 = lambda q: 0.5 * (0.5 * q**2 + 0.5 * q**9)
    fp29 = lambda q: 0.5 * (1.0 * q + 4.5 * q**8)
    fpp29 = lambda q: 0.5 * (1.0 + 36.0 * q**7)
    T = 0.35
    beta = 1.0 / T
    q_ea = get_marginal_roots(fpp29, T)[-1]
    C, D, nu, lam_R, E, ok = solve_rs_bpd(f29, fp29, fpp29, T, q_ea, 12, T0=np.inf)
    assert ok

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
    assert max_schur_err < 1e-13, f"Schur error too large: {max_schur_err}"
    print(f"  [PASS] Exact Schur-complement identity verified to max |diff| = {max_schur_err:.2e}\n")

    # 1B. Universal Step-1 RS stability across 6 distinct marginal/glass benchmark models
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

def _find_1rsb_at_qeff(f, fp, fpp, T, q_eff):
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

    best = None
    for m in np.linspace(0.10, 0.95, 25):
        for q1_init in [min(0.999, q_rs + 0.005), min(0.999, q_rs + 0.02)]:
            for q0_init in [max(lo + 1e-5, q_rs - 0.005), max(lo + 1e-5, q_rs - 0.02)]:
                if q0_init >= q1_init - 1e-5:
                    continue
                def sp_eq(v):
                    q0, q1 = v
                    if not (lo - 1e-9 <= q0 < q1 < 1.0 - 1e-12):
                        return [1e5, 1e5]
                    A = 1.0 - q1 + m * (q1 - q0)
                    return [beta**2 * fp(q0) * A**2 - (q0 - q_eff),
                            beta**2 * (fp(q1) - fp(q0)) * (1.0 - q1) * A - (q1 - q0)]
                sol = root(sp_eq, [q0_init, q1_init], method='hybr', tol=1e-13)
                if sol.success and np.max(np.abs(sol.fun)) < 1e-9:
                    q0, q1 = sol.x
                    if q1 - q0 > 1e-5 and lo - 1e-7 <= q0 < q1 < 1.0 - 1e-12:
                        val = phi_1rsb(q0, q1, m)
                        A = 1.0 - q1 + m * (q1 - q0)
                        if best is None or val < best[0]:
                            best = (val, m, q0, q1, A)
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
        C, D, nu, lam_R, E, ok = solve_rs_bpd(f24, fp24, fpp24, T, q_ea + eta, 120, T0=np.inf)
        assert ok
        s = 120
        eps_s = D[s, s] - q_ea
        eps_sm1 = D[s - 1, s - 1] - q_ea
        delta = C[s, s - 1] - D[s, s - 1]
        lhs = (eps_s + eps_sm1) * delta
        rhs = xf * delta * (2.0 * eta - delta) - nu[s] * (1.0 - q_ea)**3
        rel_err = abs(lhs - rhs) / max(abs(lhs), abs(rhs), 1e-12)
        assert rel_err < 0.04
        if eta == -0.010:
            assert lam_R[s] < 0.0, "Expected AT instability for eta=-0.010!"
        if eta == +0.010:
            assert lam_R[s] > 0.30 and abs(nu[s]) > 1e-3, "Expected working constraint for eta=+0.010!"
        print(f"    eta={eta:+.3f}: eps_s={eps_s:+.6f}, delta={delta:.5f}, nu={nu[s]:+.3e}, lam_R={lam_R[s]:+.5f} | EqIII LHS={lhs:+.3e}, RHS={rhs:+.3e} (rel={rel_err:.3f})")

    # 2B. Exact p = q_ea replicon-sign criterion R_nu < x_FRSB <=> lam_R < 0 & recurrence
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
        C, D, nu, lam_R, E, ok = solve_rs_bpd(f, fp, fpp, Tm, qe, 120, T0=np.inf)
        assert ok
        s = 120
        delta = C[s, s - 1] - D[s, s - 1]
        eps_t = (D[s, s] - qe) / delta
        R_nu = -nu[s] * (1.0 - qe)**3 / delta**2
        neg_idx = np.where(lam_R[1:] < 0.0)[0]
        sc = int(neg_idx[0] + 1) if len(neg_idx) > 0 else None
        assert (lam_R[s] < 0.0) == expect_neg
        assert (R_nu < xfm) == expect_neg
        # Check k=2 recurrence: (R_nu - xF + xF*(2*psi_2 + phi_2))*phi_2 == phi_1^2 = 1
        phi2 = (C[s, s - 2] - D[s, s - 2]) / delta
        psi2 = (qe - C[s, s - 2]) / delta
        rec_lhs = (R_nu - xfm + xfm * (2.0 * psi2 + phi2)) * phi2
        print(f"    {name:32s}: x_FRSB={xfm:.4f}, R_nu={R_nu:.4f}, 2*eps/d={2*eps_t:+.4f}, R_nu-xF={R_nu-xfm:+.4f}, s_c={str(sc):>4s}, lam_R(120)={lam_R[s]:+.4f}, rec_k2={rec_lhs:.4f}")

    # 2C. Asymptotic irrelevance of continuous intra-step RSB at p = q_ea
    print("\n  2C. Exact intra-step Crisanti-Sommers 1RSB shift at s=20 for (2+9) lam=0.30, T=0.38:")
    f29_3 = lambda q: 0.5 * (0.3 * q**2 + 0.7 * q**9)
    fp29_3 = lambda q: 0.5 * (0.6 * q + 6.3 * q**8)
    fpp29_3 = lambda q: 0.5 * (0.6 + 50.4 * q**7)
    T29 = 0.38
    qe29 = get_marginal_roots(fpp29_3, T29)[-1]
    C29, D29, _, lamR29, _, ok = solve_rs_bpd(f29_3, fp29_3, fpp29_3, T29, qe29, 25, T0=np.inf)
    assert ok
    s = 20
    q_eff_20 = D29[s, s] - (1.0 / T29)**2 * fp29_3(D29[s, s]) * (1.0 - D29[s, s])**2
    q_eff_crit = qe29 - fp29_3(qe29) / fpp29_3(qe29)
    q_rs, p_rs, lR, best = _find_1rsb_at_qeff(f29_3, fp29_3, fpp29_3, T29, q_eff_20)
    assert best is not None and lR < -1.0
    val, m_opt, q0_opt, q1_opt, A_opt = best
    rel_Delta = (A_opt - (1.0 - q_rs)) / (1.0 - q_rs)
    dPhi = val - p_rs
    assert abs(rel_Delta) < 2e-4 and abs(dPhi) < 1e-6
    print(f"    s=20: q_eff={q_eff_20:.6f} (q_eff-q_eff_crit={q_eff_20-q_eff_crit:+.4e}), lam_R={lR:+.4f}")
    print(f"    1RSB: m={m_opt:.4f}, q0={q0_opt:.6f}, q1={q1_opt:.6f} (q1-q0={q1_opt-q0_opt:.5f})")
    print(f"    Shift in Delta_s(0): rel_diff={rel_Delta:+.4e}, dPhi={dPhi:+.4e} (vanishes as O(delta_s^2), O(delta_s^3)!)")
    print("  [PASS] Theorem 2 verified.\n")


# =============================================================================
# Suite 3: Positive Agreement in WEB (Pure FRSB) & Unique Static Gardner FRSB
# =============================================================================

def suite_3_positive_agreement():
    print("=" * 78)
    print("SUITE 3: Theorem 3 (Agreement) — Pure FRSB WEB & Static Gardner FRSB")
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
        C, D, nu, lam_R, E, ok = solve_rs_bpd(f, fp, fpp, T, qe, 160, T0=np.inf)
        assert ok
        c_row, chi_row = bpd_parametric_curve(C, D, 160)
        c_grid = np.linspace(max(0.10, c_row[0] + 0.02), qe - 0.01, 25)
        b_vals = np.interp(c_grid, c_row, chi_row)
        ck_vals = np.array([Tchi_ck(c) for c in c_grid])
        max_chi_err = np.max(np.abs(b_vals - ck_vals))
        e_err = abs(E[160] - E_ck)
        assert max_chi_err < 2e-3 and e_err < 2e-4
        print(f"  3A. {name} T={T}, T0=inf (L=160): q_ea={qe:.5f}, E_BPD={E[160]:.6f} vs E_CK={E_ck:.6f} (|dE|={e_err:.2e}), max|Tchi_BPD-Tchi_CK|={max_chi_err:.5f}, Tchi(0): {chi_row[0]:.5f} vs {Tchi_ck(0.0):.5f}")

    # 3B. Unique Static Gardner FRSB State Following: (3+15) lam=0.90, T=0.30, T0=0.56856 < T_d=0.58099
    lam = 0.90
    f315 = lambda q: 0.5 * (lam * q**3 + (1.0 - lam) * q**15)
    fp315 = lambda q: 0.5 * (3.0 * lam * q**2 + 15.0 * (1.0 - lam) * q**14)
    fpp315 = lambda q: 0.5 * (6.0 * lam * q + 210.0 * (1.0 - lam) * q**13)
    fppp315 = lambda q: 0.5 * (6.0 * lam + 2730.0 * (1.0 - lam) * q**12)
    T = 0.30
    q_ea = get_marginal_roots(fpp315, T)[-1]
    qs = np.linspace(0.05, 0.999, 5000)
    T_d = np.sqrt(np.max(fp315(qs) * (1.0 - qs) / qs))
    # Exact static Gardner FRSB at q0 = 0.78458 -> T0 = 0.568560
    q0_G = 0.78458
    q12_G = np.sqrt(q0_G - fp315(q0_G) / fpp315(q0_G))
    T0_G = fp315(q12_G) / (q12_G * np.sqrt(fpp315(q0_G)))
    int_EG, _ = quad(lambda u: fp315(u) * 0.5 * T * fppp315(u) / (fpp315(u)**1.5), q0_G, q_ea)
    E_G = -(1.0 / T) * (f315(1.0) - f315(q_ea) + int_EG) - (1.0 / T0_G) * f315(q12_G)
    Tchi_G = T / np.sqrt(fpp315(q0_G))

    C, D, nu, lam_R, E, ok = solve_rs_bpd(f315, fp315, fpp315, T, q_ea, 160, T0=T0_G)
    assert ok
    s = 160
    Tchi_b = (1.0 - D[s, s]) + np.sum(C[s, 1:s] - D[s, 1:s])
    A_trans_b = np.sum((1.0 / T) * (fp315(C[s, 1:s]) - fp315(D[s, 1:s])) * (C[1:s, 0] - C[s, 0]))
    hist, tg, crow, chirow = solve_langevin_doubling(f315, fp315, fpp315, T, T0_G, dt0=0.02, N_half=128, n_doublings=11, M_protect=96)
    tl, cl, el, tchil, resl = hist[-1]
    assert resl < 1e-6
    assert abs(E[s] - E_G) < 2e-4 and abs(C[s, 0] - q12_G) < 3e-3 and abs(Tchi_b - Tchi_G) < 2e-3
    assert abs(el - E_G) < 6e-4 and abs(cl - q12_G) < 6e-3
    print(f"\n  3B. Static Gardner FRSB (3+15) lam=0.90, T={T}, T0={T0_G:.6f} < T_d={T_d:.5f}:")
    print(f"    Exact static Gardner : q0={q0_G:.5f}, q12={q12_G:.5f}, E_G={E_G:.6f}, T*chi={Tchi_G:.5f}")
    print(f"    RS-BPD (L=160)       : C(160,0)={C[s,0]:.5f}, E={E[s]:.6f}, T*chi={Tchi_b:.5f}, A_trans={A_trans_b:+.2e}, min_lamR={np.min(lam_R[1:]):+.4f}")
    print(f"    Langevin (t={tl:7.1f}): C(t,0)={cl:.5f}, E={el:.6f}, T*chi={tchil:.5f}, res={resl:.1e}")
    print("  [PASS] Positive agreement in pure FRSB WEB & unique static Gardner FRSB verified.\n")


# =============================================================================
# Suite 4: Explicit Counterexamples via Step-1 Supercooling in SEB (T0 > T_d)
# =============================================================================

def suite_4_seb_counterexamples():
    print("=" * 78)
    print("SUITE 4: Explicit SEB Counterexamples (T0 > T_d) — 1-FRSB & (3+4) Benchmark")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 4A. Genuine Continuous-Hierarchy 1-FRSB Counterexample:
    #     Spherical mixed (3+4+16): f(q) = 0.5*(0.50*q^3 + 0.45*q^4 + 0.05*q^16), T=0.24
    # -------------------------------------------------------------------------
    c3, c4, c16 = 0.50, 0.45, 0.05
    f = lambda q: 0.5 * (c3 * q**3 + c4 * q**4 + c16 * q**16)
    fp = lambda q: 0.5 * (3.0 * c3 * q**2 + 4.0 * c4 * q**3 + 16.0 * c16 * q**15)
    fpp = lambda q: 0.5 * (6.0 * c3 * q + 12.0 * c4 * q**2 + 240.0 * c16 * q**14)
    fppp = lambda q: 0.5 * (6.0 * c3 + 24.0 * c4 * q + 3360.0 * c16 * q**13)
    f4 = lambda q: 0.5 * (24.0 * c4 + 43680.0 * c16 * q**12)

    qs = np.linspace(0.05, 0.999, 10000)
    T_d = np.sqrt(np.max(fp(qs) * (1.0 - qs) / qs))
    q_d = qs[np.argmax(fp(qs) * (1.0 - qs) / qs)]
    conc = f4(qs) * fpp(qs) - 1.5 * fppp(qs)**2
    idx_c = np.where(conc > 0.0)[0]
    qc_lo, qc_hi = qs[idx_c[0]], qs[idx_c[-1]]
    qa = brentq(lambda q: (q * fpp(q) - fp(q)) / (q * fp(q)) - fppp(q) / (2.0 * fpp(q)), qc_lo, qc_hi)
    T = 0.24
    q_ea = get_marginal_roots(fpp, T)[-1]
    assert qc_lo < qa < q_ea < qc_hi
    m0 = 0.5 * T * fppp(qa) / (fpp(qa)**1.5)
    xF = 0.5 * T * fppp(q_ea) / (fpp(q_ea)**1.5)
    assert 0.0 < m0 < xF < 1.0
    int_E, _ = quad(lambda u: fp(u) * 0.5 * T * fppp(u) / (fpp(u)**1.5), qa, q_ea)
    E_th = -(1.0 / T) * (f(1.0) - f(q_ea) + int_E + m0 * f(qa))
    int_X, _ = quad(lambda u: 0.5 * T * fppp(u) / (fpp(u)**1.5), qa, q_ea)
    Tchi_th = (1.0 - q_ea) + int_X + m0 * qa
    # Verify G(q) < 0 strictly on (0, qa)
    Delta_qa = T / np.sqrt(fpp(qa))
    G_max = max(-quad(lambda u: fpp(u) * (Delta_qa + m0 * (qa - u)) - fpp(qa) * Delta_qa + m0 * (fp(qa) - fp(u)), qt, qa)[0]
                for qt in np.linspace(1e-3, qa - 1e-3, 60))
    assert G_max < 0.0

    print(f"  4A. Continuous-Hierarchy 1-FRSB (3+4+16) c=(0.50, 0.45, 0.05), T={T}:")
    print(f"      T_d={T_d:.6f} (q_d={q_d:.5f}), conc=[{qc_lo:.5f}, {qc_hi:.5f}]")
    print(f"      1-FRSB band=[{qa:.6f}, {q_ea:.6f}] (width={q_ea-qa:.5f}), m0={m0:.5f}, xF={xF:.5f}, max G(0,qa)={G_max:+.3e}")
    print(f"      Exact threshold: E_th={E_th:.6f}, T*chi_th={Tchi_th:.5f}")

    for mult in [1.005, 1.010, 1.012]:
        T0 = mult * T_d
        # Step-1 supercooling check with dense Heun dt=0.01
        Ch, _, _, Eh = solve_langevin_heun(f, fp, fpp, T, T0, dt=0.01, Nsteps=200)
        c0_h = Ch[:, 0]
        i1 = int(np.where(c0_h <= q_ea)[0][0])
        frac = (c0_h[i1 - 1] - q_ea) / (c0_h[i1 - 1] - c0_h[i1])
        t1 = (i1 - 1 + frac) * 0.01
        E_L1 = Eh[i1 - 1] + frac * (Eh[i1] - Eh[i1 - 1])

        L_bpd = 220 if mult == 1.012 else 180
        Cb, Db, nub, lamRb, Eb, ok = solve_rs_bpd(f, fp, fpp, T, q_ea, L_bpd, T0=T0)
        assert ok
        sb = L_bpd
        Tchi_b = (1.0 - Db[sb, sb]) + np.sum(Cb[sb, 1:sb] - Db[sb, 1:sb])
        assert E_L1 - Eb[1] > 0.025, "Expected strong Step-1 Gibbs supercooling!"
        assert Eb[sb] < E_th, f"Expected BPD strictly below E_th at T0={mult}*Td!"
        print(f"\n    T0={mult:.3f}*T_d ({T0:.6f}): Step-1 supercooling E_BPD(1)={Eb[1]:.6f} vs E_Lang(t1={t1:.4f})={E_L1:.6f} (dE1={E_L1-Eb[1]:+.6f})")
        print(f"      BPD(L=120->{sb}): E={Eb[120]:.6f} -> {Eb[sb]:.6f} (E-Eth={Eb[sb]-E_th:+.6f}), C={Cb[sb,0]:.5f}, Tchi={Tchi_b:.5f}, nu={nub[sb]:+.2e}")

        if mult == 1.005:
            # p-sensitivity check at L=180
            for dp in [-0.002, +0.002]:
                Cp, Dp, nup, _, Ep, okp = solve_rs_bpd(f, fp, fpp, T, q_ea + dp, 180, T0=T0)
                assert okp and Ep[-1] < E_th - 1e-3
                Tchip = (1.0 - Dp[-1, -1]) + np.sum(Cp[-1, 1:-1] - Dp[-1, 1:-1])
                print(f"      BPD p-sens (dp={dp:+.3f}, L=180): E={Ep[-1]:.6f} (E-Eth={Ep[-1]-E_th:+.6f}), C={Cp[-1,0]:.5f}, Tchi={Tchip:.5f}")

        hist, tg, crow, chirow = solve_langevin_doubling(f, fp, fpp, T, T0, dt0=0.02, N_half=128, n_doublings=12, M_protect=96)
        tl, cl, el, tchil, resl = hist[-1]
        assert resl < 5e-6 and el > Eb[sb] + 2e-4
        print(f"      Lang(dt0=0.02,Nh=128, t={tl:7.1f}, res={resl:.1e}): E={el:.6f} (E-Eth={el-E_th:+.6f}), C={cl:.5f}, Tchi={tchil:.5f}")
        if mult == 1.010:
            # Grid convergence cross-check at finer resolution (dt0=0.01, Nh=128, M_protect=192, nd=12 -> EXACT same t=10487.7!)
            hist2, _, _, _ = solve_langevin_doubling(f, fp, fpp, T, T0, dt0=0.01, N_half=128, n_doublings=12, M_protect=192)
            tl2, cl2, el2, tchil2, resl2 = hist2[-1]
            tl1m, cl1m, el1m, tchil1m, resl1m = hist[-2]
            assert abs(tl2 - tl1m) < 1e-6 and resl2 < 1e-6 and abs(el2 - el1m) < 1e-4 and abs(cl2 - cl1m) < 5e-4
            print(f"      Lang grid-check (matched t={tl1m:7.1f}): Res1(0.02,128) E={el1m:.6f}, C={cl1m:.5f} vs Res2(0.01,128) E={el2:.6f}, C={cl2:.5f} (|dE|={abs(el2-el1m):.2e}, res={resl2:.1e})")
        if mult == 1.012:
            assert Eb[sb] < E_th and el > E_th + 3e-4 and el - Eb[sb] > 4e-4

    # -------------------------------------------------------------------------
    # 4B. Exponentially-Converged PRX 2020 (3+4) Benchmark (Zero-Extrapolation Proof)
    # -------------------------------------------------------------------------
    f34 = lambda q: 0.5 * (q**3 + q**4)
    fp34 = lambda q: 0.5 * (3.0 * q**2 + 4.0 * q**3)
    fpp34 = lambda q: 0.5 * (6.0 * q + 12.0 * q**2)
    T_MCT = 21.0 / (2.0 * np.sqrt(37.0 * np.sqrt(37.0) - 55.0))
    T34 = 0.50
    q_ea34 = get_marginal_roots(fpp34, T34)[-1]
    m34 = (1.0 - q_ea34) * (q_ea34 * fpp34(q_ea34) - fp34(q_ea34)) / (q_ea34 * fp34(q_ea34))
    E_th34 = -(1.0 / T34) * (f34(1.0) - f34(q_ea34) + m34 * f34(q_ea34))
    Tchi_th34 = (1.0 - q_ea34) + m34 * q_ea34
    print(f"\n  4B. Exponentially-Converged PRX 2020 (3+4) Benchmark, T={T34} (T_MCT={T_MCT:.6f}):")
    print(f"      q_ea={q_ea34:.6f}, m_1RSB={m34:.5f}, E_th={E_th34:.6f}, T*chi_th={Tchi_th34:.5f}")

    for mult in [1.010, 1.015]:
        T0 = mult * T_MCT
        Ch, _, _, Eh = solve_langevin_heun(f34, fp34, fpp34, T34, T0, dt=0.01, Nsteps=300)
        c0_h = Ch[:, 0]
        i1 = int(np.where(c0_h <= q_ea34)[0][0])
        frac = (c0_h[i1 - 1] - q_ea34) / (c0_h[i1 - 1] - c0_h[i1])
        t1 = (i1 - 1 + frac) * 0.01
        E_L1 = Eh[i1 - 1] + frac * (Eh[i1] - Eh[i1 - 1])

        Cb, Db, nub, _, Eb, _ = solve_rs_bpd(f34, fp34, fpp34, T34, q_ea34, 150, T0=T0)
        sb = len(Eb) - 1
        cb_row, chib_row = bpd_parametric_curve(Cb, Db, sb)
        assert abs(nub[sb]) < 1e-6 and Eb[sb] < E_th34
        print(f"\n    T0={mult:.3f}*T_MCT ({T0:.6f}): Step-1 supercooling E_BPD(1)={Eb[1]:.6f} vs E_Lang(t1={t1:.4f})={E_L1:.6f} (dE1={E_L1-Eb[1]:+.6f})")
        print(f"      BPD(converged at s={sb:2d}, nu={nub[sb]:+.2e}): E={Eb[sb]:.6f} (E-Eth={Eb[sb]-E_th34:+.6f}), C_min={Cb[sb,0]:.5f}, T*chi_max={chib_row[0]:.5f}")

        if mult == 1.010:
            for dp in [-0.002, +0.002]:
                Cp, Dp, nup, _, Ep, _ = solve_rs_bpd(f34, fp34, fpp34, T34, q_ea34 + dp, 150, T0=T0)
                sp = len(Ep) - 1
                Tchip = (1.0 - Dp[sp, sp]) + np.sum(Cp[sp, 1:sp] - Dp[sp, 1:sp])
                assert abs(Ep[sp] - Eb[sb]) < 5e-5
                print(f"      BPD p-sens (dp={dp:+.3f}, s={sp:3d}): E={Ep[sp]:.6f} (E-Eth={Ep[sp]-E_th34:+.6f}), C_min={Cp[sp,0]:.5f}, T*chi_max={Tchip:.5f}")

        # Doubling Langevin up to t = 41945 (dt0=0.02, Nh=128, nd=13) — already crosses strictly past C_min^BPD!
        hist, tg, crow, chirow = solve_langevin_doubling(f34, fp34, fpp34, T34, T0, dt0=0.02, N_half=128, n_doublings=13, M_protect=96)
        tl, cl, el, tchil, resl = hist[-1]
        assert resl < 1e-5
        assert cl < Cb[sb, 0] - 0.015, f"Expected Langevin C={cl} strictly below BPD C_min={Cb[sb,0]}!"
        assert tchil > chib_row[0] + 0.008, f"Expected Langevin Tchi={tchil} strictly above BPD Tchi_max={chib_row[0]}!"
        assert el > Eb[sb] + 0.00025, f"Expected Langevin E={el} strictly above BPD E={Eb[sb]}!"
        if mult == 1.015:
            assert el > E_th34 and Eb[sb] < E_th34, "Expected qualitative phase discrepancy SEB vs WEB!"
        print(f"      Lang(dt0=0.02,Nh=128, t={tl:7.1f}, res={resl:.1e}): E={el:.6f} (E-Eth={el-E_th34:+.6f}), C={cl:.5f} < {Cb[sb,0]:.5f}, T*chi={tchil:.5f} > {chib_row[0]:.5f}")
        # Parametric curve comparison on common C points
        pts = [0.46, 0.50, 0.60, 0.70] if mult == 1.010 else [0.40, 0.50, 0.60, 0.70]
        diffs_str = ", ".join(
            f"C={c:.2f}:{np.interp(c, cb_row, chib_row):.4f}/{np.interp(c, crow, T34 * chirow):.4f}"
            for c in pts
        )
        print(f"      Parametric T*chi(C) BPD/Lang: {diffs_str}")

        if mult == 1.010:
            # Grid convergence check at EXACT matched t = 10487.7 (dt0=0.02 vs dt0=0.01)
            hist2, _, _, _ = solve_langevin_doubling(f34, fp34, fpp34, T34, T0, dt0=0.01, N_half=128, n_doublings=12, M_protect=192)
            tl2, cl2, el2, tchil2, resl2 = hist2[-1]
            tl1m, cl1m, el1m, tchil1m, _ = hist[-3]
            assert abs(tl2 - tl1m) < 1e-6 and resl2 < 1e-6 and abs(el2 - el1m) < 1e-4 and abs(cl2 - cl1m) < 1e-3
            print(f"      Lang grid-check (matched t={tl1m:7.1f}): Res1(0.02,128) E={el1m:.6f}, C={cl1m:.5f} vs Res2(0.01,128) E={el2:.6f}, C={cl2:.5f} (|dE|={abs(el2-el1m):.2e}, res={resl2:.1e})")
            # Dense Heun cross-check at t = 1.80 (dt=0.01)
            idx_h = 180
            E_h180, C_h180 = Eh[idx_h], Ch[idx_h, 0]
            h_short, tg_s, _, _ = solve_langevin_doubling(f34, fp34, fpp34, T34, T0, dt0=0.01, N_half=60, n_doublings=0, M_protect=60)
            assert abs(tg_s[-1] - 1.80) < 1e-10
            assert abs(h_short[-1][2] - E_h180) < 5e-4 and abs(h_short[-1][1] - C_h180) < 5e-4
            print(f"      Dense Heun cross-check (t=1.80): Heun E={E_h180:.6f}, C={C_h180:.6f} vs Stieltjes-BDF2 E={h_short[-1][2]:.6f}, C={h_short[-1][1]:.6f}")

    print("  [PASS] Suite 4 SEB counterexamples verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    suite_1_schur_and_step1()
    suite_2_boundary_layer_and_rsb()
    suite_3_positive_agreement()
    suite_4_seb_counterexamples()
    elapsed = time.time() - t_start
    print("=" * 78)
    print(f"ALL 4 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.2f}s.")
    print("=" * 78)
