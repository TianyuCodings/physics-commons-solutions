#!/usr/bin/env python3
"""Pillar A High-Statistics Nonlinear d -> inf Brownian DMFT Generator (PC-3247).

Generates raw data (`data/pillar_a_dmft.json`) for:
  1. FDT-preserving cell-averaged reflecting hard-sphere DMFT across
     phi_hat in {1.0, 2.0, 3.0, 4.0, 4.5, 5.5} (dt = 0.01, T = 5.0, 96,000 trajectories).
  2. Fine-resolution nonlinear soft-quadratic-sphere (SQS) DMFT at eps = 100,
     phi_hat in {3.5, 4.5} (dt = 0.0025, T = 1.0, 160,000 trajectories), directly
     measuring M_bb(t), M_eb(t), M_ee(t) and verifying Theorem 1 (K_off / K_Om -> 1/4).

Requirements: Python 3 + numpy + scipy (uses optional numba if installed for ~5x speedup).
Usage:
  python3 pillar_a_dmft_highstat.py --out data/pillar_a_dmft.json
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import multiprocessing as mp
import time
import numpy as np
from scipy import linalg, special

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def wrap(f): return f
        return wrap


@njit(fastmath=True)
def _hs_batch_numba(W, dt, chi, Z, V):
    """Run reflecting-wall DMFT batch of trajectories (Brownian-bridge exact reflection)."""
    n_traj, n_steps = chi.shape
    inv1 = 1.0 / (1.0 + W[0])
    sq2 = np.sqrt(2.0 * dt)
    vsc = 2.0 * dt * inv1 * inv1
    p0 = np.zeros(n_steps, dtype=np.float64)
    dh_h = np.empty((n_traj, n_steps), dtype=np.float64)
    h = np.zeros(n_traj, dtype=np.float64)
    for n in range(n_steps):
        dL_sum = 0.0
        for i in range(n_traj):
            mem = 0.0
            for j in range(n):
                mem += dh_h[i, j] * W[n - j]
            U = (dt - mem + dt * chi[i, n] + sq2 * Z[i, n]) * inv1
            disc = U * U - 2.0 * vsc * np.log(V[i, n])
            M_min = 0.5 * (U - np.sqrt(disc))
            dL = -(h[i] + M_min)
            if dL < 0.0:
                dL = 0.0
            h_new = h[i] + U + dL
            if h_new < 0.0:
                h_new = 0.0
            dh_h[i, n] = h_new - h[i]
            h[i] = h_new
            dL_sum += dL
        p0[n] = (dL_sum / n_traj) * (1.0 + W[0]) / dt
    return p0


def _hs_batch_numpy(W, dt, chi, Z, V):
    n_traj, n_steps = chi.shape
    inv1 = 1.0 / (1.0 + W[0])
    sq2 = np.sqrt(2.0 * dt)
    vsc = 2.0 * dt * inv1 * inv1
    h = np.zeros(n_traj)
    dh_h = np.zeros((n_traj, n_steps))
    p0 = np.zeros(n_steps)
    for n in range(n_steps):
        mem = dh_h[:, :n] @ W[n:0:-1] if n > 0 else 0.0
        U = (dt - mem + dt * chi[:, n] + sq2 * Z[:, n]) * inv1
        M_min = 0.5 * (U - np.sqrt(U * U - 2.0 * vsc * np.log(V[:, n])))
        dL = np.maximum(0.0, -(h + M_min))
        h_new = np.maximum(0.0, h + U + dL)
        dh_h[:, n] = h_new - h
        h = h_new
        p0[n] = np.mean(dL) * (1.0 + W[0]) / dt
    return p0


def solve_hs_dmft_one(args):
    phi_h, dt, T_end, n_traj, n_iters, seed = args
    rng = np.random.default_rng(seed)
    n_steps = int(round(T_end / dt))
    t = np.arange(n_steps + 1) * dt
    c0 = phi_h / (2.0 * np.sqrt(np.pi))
    M = np.zeros(n_steps + 1)
    M[1:] = 0.5 * phi_h * (np.exp(-t[1:] / 4.0) / np.sqrt(np.pi * t[1:]) - 0.5 * special.erfc(np.sqrt(t[1:]) / 2.0))
    M[0] = phi_h / np.sqrt(np.pi * dt)

    ks = np.arange(n_steps, dtype=float)
    W_sing = np.empty(n_steps)
    W_sing[0] = (4.0 / 3.0) * c0 * np.sqrt(dt)
    W_sing[1:] = (4.0 / 3.0) * c0 * np.sqrt(dt) * ((ks[1:] + 1) ** 1.5 - 2 * ks[1:] ** 1.5 + (ks[1:] - 1) ** 1.5)
    ns = np.arange(1, n_steps + 1, dtype=float)
    avg_inv_sqrt = (2.0 / np.sqrt(dt)) * (np.sqrt(ns) - np.sqrt(ns - 1.0))
    t_mid = (ns - 0.5) * dt
    idx_t = np.abs(np.arange(n_steps)[:, None] - np.arange(n_steps)[None, :])
    batch_fn = _hs_batch_numba if HAS_NUMBA else _hs_batch_numpy

    batch_size = 8000
    n_batches = n_traj // batch_size

    for it in range(n_iters):
        M_reg = np.zeros(n_steps + 1)
        M_reg[1:] = M[1:] - c0 / np.sqrt(t[1:])
        M_reg[0] = 2.0 * M_reg[1] - M_reg[2]
        W_reg = np.empty(n_steps)
        W_reg[0] = dt * (M_reg[0] / 3.0 + M_reg[1] / 6.0)
        W_reg[1:] = dt * (M_reg[:-2] / 6.0 + 2.0 * M_reg[1:-1] / 3.0 + M_reg[2:] / 6.0)
        W = W_sing + W_reg
        c_row = np.empty(n_steps)
        c_row[0] = 2.0 * W[0] / dt
        c_row[1:] = W[1:] / dt
        C = c_row[idx_t]
        vals, vecs = linalg.eigh(C)
        L_chol = linalg.cholesky((vecs * np.maximum(vals, 1e-10)) @ vecs.T, lower=True)

        # Use fewer trajectories during warmup iterations, full n_traj on final 6 iterations
        nb_it = max(1, n_batches // 4) if it < n_iters - 6 else n_batches
        p0_acc = np.zeros(n_steps)
        for _ in range(nb_it):
            chi = rng.standard_normal((batch_size, n_steps)) @ L_chol.T
            Z = rng.standard_normal((batch_size, n_steps))
            V = np.maximum(rng.random((batch_size, n_steps)), 1e-15)
            p0_acc += batch_fn(W, dt, chi, Z, V)
        p0 = p0_acc / nb_it
        s_mid = (0.5 * phi_h * p0) / avg_inv_sqrt
        M_new = np.zeros(n_steps + 1)
        M_new[0] = M[0]
        M_new[1:] = np.interp(t[1:], t_mid, s_mid) / np.sqrt(t[1:])
        mix = 0.5 if it < n_iters - 4 else 0.35
        M = (1.0 - mix) * M + mix * M_new

    # Solve exact Volterra equation for Delta(t): Delta'(t) + int_0^t M(t-u) Delta'(u) du = 1
    # Using exact product-trapezoidal quadrature for singular c0/sqrt(t) + regular M_reg(t)!
    M_reg = np.zeros(n_steps + 1)
    M_reg[1:] = M[1:] - c0 / np.sqrt(t[1:])
    M_reg[0] = 2.0 * M_reg[1] - M_reg[2]
    # Solve for v(t) = Delta'(t), with v(0) = 1:
    # Product trapezoidal for int_0^{t_n} (c0/sqrt(t_n - s)) v(s) ds:
    # On [t_j, t_{j+1}], linear interpolation of v gives weights a_j, b_j.
    v = np.zeros(n_steps + 1)
    v[0] = 1.0
    for n in range(1, n_steps + 1):
        # Singular part sum_{j=0}^{n-1} int_{j dt}^{(j+1)dt} c0/sqrt(n dt - s) [v_j + (v_{j+1}-v_j)(s-j dt)/dt] ds
        # Let m = n - j (runs n..1). Exact weights on panel m:
        # w_right(m) = c0 * sqrt(dt) * ( (4/3)*(m^{3/2} - (m-1)^{3/2}) - 2*(m-1)^{1/2} )  [coeff of v_{j+1}]
        # w_left(m)  = c0 * sqrt(dt) * ( 2*m^{1/2} - (4/3)*(m^{3/2} - (m-1)^{3/2}) )      [coeff of v_j]
        ms = np.arange(n, 0, -1, dtype=float)
        m32 = ms ** 1.5 - (ms - 1.0) ** 1.5
        w_l = c0 * np.sqrt(dt) * (2.0 * np.sqrt(ms) - (4.0 / 3.0) * m32)
        w_r = c0 * np.sqrt(dt) * ((4.0 / 3.0) * m32 - 2.0 * np.sqrt(ms - 1.0))
        # Regular trapezoid:
        reg_sum = 0.5 * dt * M_reg[n] * v[0]
        if n > 1:
            reg_sum += dt * np.dot(M_reg[n - 1:0:-1], v[1:n])
        sing_sum = np.dot(w_l, v[:n]) + (np.dot(w_r[:-1], v[1:n]) if n > 1 else 0.0)
        denom = 1.0 + w_r[-1] + 0.5 * dt * M_reg[0]
        v[n] = (1.0 - sing_sum - reg_sum) / denom

    Delta = np.zeros(n_steps + 1)
    Delta[1:] = np.cumsum(0.5 * (v[:-1] + v[1:]) * dt)
    # Derivative -Delta''(t) from smooth central differences on v(t):
    ddDelta = np.zeros(n_steps + 1)
    ddDelta[1:-1] = (v[2:] - v[:-2]) / (2.0 * dt)
    ddDelta[-1] = (v[-1] - v[-2]) / dt
    ddDelta[0] = ddDelta[1]

    # Exact kernels at k_hat = 1:
    k_h = 1.0
    F_k1 = np.exp(-0.5 * (k_h ** 2) * Delta)
    dF_k1 = -0.5 * (k_h ** 2) * v * F_k1
    # Exact irreducible kernel K_ex(k=1, t) obeys GLE:
    # dF/dt + (k^2/2) F + int_0^t K_ex(t-u) dF/du du = 0!
    # Notice K_ex(t) = c0/sqrt(t) + K_ex_reg(t) (same singular amplitude c0 = phi_hat/(2*sqrt(pi))!).
    # Solve Volterra of first kind for K_ex_reg(t) via product trapezoidal on [0, t]:
    # Actually direct second-kind equation: differentiate or use K_ex = M + (k^2/2)*... wait:
    # Exact d->inf relation in Laplace space:
    # F(k, t) = exp(-k^2/2 * Delta(t)).
    # Let's extract K_ex directly from the GLE with singular separation K_ex(t) = c0/sqrt(t) + K_reg(t)!
    # At step n >= 1: rhs_n = -dF[n] - 0.5*k_h^2*F[n] - int_0^{t_n} (c0/sqrt(t_n-u)) dF(u) du
    # = int_0^{t_n} K_reg(u) dF(t_n - u) du!
    K_reg = np.zeros(n_steps + 1)
    rhs_gle = np.zeros(n_steps + 1)
    for n in range(1, n_steps + 1):
        ms = np.arange(n, 0, -1, dtype=float)
        m32 = ms ** 1.5 - (ms - 1.0) ** 1.5
        w_l = c0 * np.sqrt(dt) * (2.0 * np.sqrt(ms) - (4.0 / 3.0) * m32)
        w_r = c0 * np.sqrt(dt) * ((4.0 / 3.0) * m32 - 2.0 * np.sqrt(ms - 1.0))
        sing_int = np.dot(w_l, dF_k1[:n]) + np.dot(w_r, dF_k1[1:n + 1])
        rhs_gle[n] = -dF_k1[n] - 0.5 * (k_h ** 2) * F_k1[n] - sing_int
    # K_reg[0] from t->0 limit of rhs_gle / (t * dF[0]):
    # Actually solve with trapezoidal rule: int_0^{t_n} K_reg(s) dF(t_n - s) ds = rhs_gle[n]
    # Note dF[0] = -0.5*k_h^2 != 0!
    K_reg[0] = rhs_gle[1] / (dt * dF_k1[0])
    for n in range(1, n_steps + 1):
        s_prev = 0.5 * dt * K_reg[0] * dF_k1[n]
        if n > 1:
            s_prev += dt * np.dot(K_reg[1:n], dF_k1[n - 1:0:-1])
        K_reg[n] = (rhs_gle[n] - s_prev) / (0.5 * dt * dF_k1[0])
    K_ex = np.zeros(n_steps + 1)
    K_ex[1:] = c0 / np.sqrt(t[1:]) + K_reg[1:]
    K_ex[0] = M[0]

    # Verify GLE residual by forward-solving F_chk from K_ex!
    F_chk = np.zeros(n_steps + 1)
    F_chk[0] = 1.0
    dF_chk = np.zeros(n_steps + 1)
    dF_chk[0] = -0.5 * (k_h ** 2)
    for n in range(1, n_steps + 1):
        ms = np.arange(n, 0, -1, dtype=float)
        m32 = ms ** 1.5 - (ms - 1.0) ** 1.5
        w_l = c0 * np.sqrt(dt) * (2.0 * np.sqrt(ms) - (4.0 / 3.0) * m32)
        w_r = c0 * np.sqrt(dt) * ((4.0 / 3.0) * m32 - 2.0 * np.sqrt(ms - 1.0))
        # dF_n + (k^2/2)*(F_{n-1} + 0.5*dt*(dF_{n-1} + dF_n)) + sing + reg = 0
        known = (
            0.5 * (k_h ** 2) * (F_chk[n - 1] + 0.5 * dt * dF_chk[n - 1])
            + np.dot(w_l, dF_chk[:n]) + (np.dot(w_r[:-1], dF_chk[1:n]) if n > 1 else 0.0)
            + 0.5 * dt * K_reg[n] * dF_chk[0] + (dt * np.dot(K_reg[n - 1:0:-1], dF_chk[1:n]) if n > 1 else 0.0)
        )
        den = 1.0 + 0.25 * (k_h ** 2) * dt + w_r[-1] + 0.5 * dt * K_reg[0]
        dF_chk[n] = -known / den
        F_chk[n] = F_chk[n - 1] + 0.5 * dt * (dF_chk[n - 1] + dF_chk[n])
    gle_err = float(np.max(np.abs(F_chk - F_k1)))

    # K_Om, K_off (= 1/4 K_Om by Theorem 1), K_mct:
    K_Om = np.zeros(n_steps + 1)
    K_Om[1:] = (-ddDelta[1:] + 0.5 * (k_h ** 2) * (1.0 - v[1:]) ** 2) * F_k1[1:]
    K_off = 0.25 * K_Om
    K_mct = np.zeros(n_steps + 1)
    K_mct[1:] = (phi_h / (4.0 * np.sqrt(np.pi * Delta[1:]))) * np.exp(-0.25 * Delta[1:]) * F_k1[1:]

    def win_ratios(t_hi):
        m = (t >= 0.01 - 1e-12) & (t <= t_hi + 1e-12)
        ie = float(np.trapezoid(K_ex[m], t[m]))
        io = float(np.trapezoid(K_Om[m], t[m]))
        if_ = float(np.trapezoid(K_off[m], t[m]))
        im = float(np.trapezoid(K_mct[m], t[m]))
        return io / ie, im / ie, im / if_

    om5, mct5, mo5 = win_ratios(5.0)
    om144, mct144, mo144 = win_ratios(1.44)
    inst_ratio = np.where(K_off > 1e-12, K_mct / np.maximum(K_off, 1e-12), 0.0)
    m_pos = t >= 0.01 - 1e-12
    i_pk = int(np.argmax(inst_ratio[m_pos])) + int(np.where(m_pos)[0][0])

    return str(phi_h), {
        "phi_hat": phi_h, "dt": dt, "T_end": T_end, "n_traj": n_traj, "n_iters": n_iters, "seed": seed,
        "M_end": float(M[-1]), "Delta_end": float(Delta[-1]), "gle_err_k1": gle_err,
        "int_Om_ex_5": om5, "int_mct_ex_5": mct5, "int_mct_off_5": mo5,
        "int_Om_ex_144": om144, "int_mct_ex_144": mct144, "int_mct_off_144": mo144,
        "inst_mct_off_t001": float(inst_ratio[1]),
        "inst_mct_off_peak": float(inst_ratio[i_pk]),
        "inst_mct_off_peak_t": float(t[i_pk]),
        "inst_mct_off_t5": float(inst_ratio[-1]),
    }


@njit(fastmath=True)
def _sqs_batch_numba(Ms, eps, dt, nsub, chi, h0, Zsub):
    n_tr, n_sp1 = chi.shape
    n_s = n_sp1 - 1
    hdt = dt / nsub
    sq2 = np.sqrt(2.0 * hdt)
    h = h0.copy()
    dh_s = np.empty((n_tr, n_s), dtype=np.float64)
    fb0 = -eps * h
    fe0 = fb0 * np.exp(-0.5 * eps * h * h)
    Mbb = np.zeros(n_sp1, dtype=np.float64)
    Meb = np.zeros(n_sp1, dtype=np.float64)
    Mee = np.zeros(n_sp1, dtype=np.float64)
    Mbb[0] = np.mean(fb0 * fb0)
    Meb[0] = np.mean(fe0 * fb0)
    Mee[0] = np.mean(fe0 * fe0)
    for n in range(n_s):
        sbb = 0.0; seb = 0.0; see = 0.0
        for i in range(n_tr):
            mem = 0.0
            for j in range(n):
                mem += dh_s[i, j] * 0.5 * (Ms[n - j] + Ms[n + 1 - j])
            dslow = 1.0 - mem + 0.5 * (chi[i, n] + chi[i, n + 1])
            hi = h[i]
            h_old = hi
            for sb in range(nsub):
                fb = -eps * hi if hi < 0.0 else 0.0
                hi = hi + (fb + dslow) * hdt + sq2 * Zsub[i, n, sb]
            dh_s[i, n] = hi - h_old
            h[i] = hi
            if hi < 0.0:
                fbn = -eps * hi
                fen = fbn * np.exp(-0.5 * eps * hi * hi)
                sbb += fbn * fb0[i]
                seb += fen * fb0[i]
                see += fen * fe0[i]
        Mbb[n + 1] = sbb / n_tr
        Meb[n + 1] = seb / n_tr
        Mee[n + 1] = see / n_tr
    return Mbb, Meb, Mee


def solve_sqs_fine_one(args):
    phi_s, eps_s, dt_s, T_end, n_traj, n_iters, nsub, seed = args
    rng = np.random.default_rng(seed)
    n_s = int(round(T_end / dt_s))
    ts = np.arange(n_s + 1) * dt_s
    Z_init = np.sqrt(np.pi / (2.0 * eps_s)) * special.erfcx(1.0 / np.sqrt(2.0 * eps_s))
    pref = 0.5 * phi_s * Z_init
    Ms = np.zeros(n_s + 1)
    Ms[1:] = 0.5 * phi_s * (np.exp(-ts[1:] / 4.0) / np.sqrt(np.pi * (ts[1:] + 1.0 / eps_s)) - 0.5 * special.erfc(np.sqrt(ts[1:]) / 2.0))
    Ms[0] = pref * eps_s
    idx_s = np.abs(np.arange(n_s + 1)[:, None] - np.arange(n_s + 1)[None, :])

    def sample_h0(n):
        out = np.empty(n); got = 0
        while got < n:
            x = -np.abs(rng.standard_normal(n)) / np.sqrt(eps_s)
            acc = x[rng.random(n) < np.exp(x)]
            k = min(len(acc), n - got); out[got:got + k] = acc[:k]; got += k
        return out

    batch_size = 8000
    n_batches = n_traj // batch_size

    for it in range(n_iters):
        C = Ms[idx_s]
        vals, vecs = linalg.eigh(C)
        L_chol = linalg.cholesky((vecs * np.maximum(vals, 1e-10)) @ vecs.T, lower=True)
        nb_it = max(1, n_batches // 5) if it < n_iters - 3 else n_batches
        Mbb_a = np.zeros(n_s + 1); Meb_a = np.zeros(n_s + 1); Mee_a = np.zeros(n_s + 1)
        for _ in range(nb_it):
            chi = rng.standard_normal((batch_size, n_s + 1)) @ L_chol.T
            h0 = sample_h0(batch_size)
            Zsub = rng.standard_normal((batch_size, n_s, nsub))
            b1, b2, b3 = _sqs_batch_numba(Ms, eps_s, dt_s, nsub, chi, h0, Zsub)
            Mbb_a += b1; Meb_a += b2; Mee_a += b3
        Mbb = pref * (Mbb_a / nb_it)
        Meb = pref * (Meb_a / nb_it)
        Mee = pref * (Mee_a / nb_it)
        mix = 0.5 if it < n_iters - 2 else 0.4
        Ms = (1.0 - mix) * Ms + mix * Mbb

    # Solve exact Volterra equations for C_bb, D_b, C_ee, D_e and Delta(t):
    # (1 + M_bb *) D_b' = M_bb  =>  D_b'(t) + int_0^t M_bb(t-u) D_b'(u) du = M_bb(t)
    # Note C_bb(t) = D_b'(t) = -Delta''(t), D_b(t) = 1 - Delta'(t)!
    # (1 + M_bb *) D_e' = M_eb, and C_ee(t) = M_ee(t) - int_0^t M_eb(t-u) D_e'(u) du!
    def solve_volterra(K_ker, rhs):
        y = np.zeros(n_s + 1)
        y[0] = rhs[0]
        for n in range(1, n_s + 1):
            s = 0.5 * dt_s * K_ker[n] * y[0]
            if n > 1:
                s += dt_s * np.dot(K_ker[n - 1:0:-1], y[1:n])
            y[n] = (rhs[n] - s) / (1.0 + 0.5 * dt_s * K_ker[0])
        return y

    v = solve_volterra(Mbb, np.ones(n_s + 1))  # Delta'(t)
    Delta = np.zeros(n_s + 1); Delta[1:] = np.cumsum(0.5 * (v[:-1] + v[1:]) * dt_s)
    C_bb = solve_volterra(Mbb, Mbb)
    D_b = np.zeros(n_s + 1); D_b[1:] = np.cumsum(0.5 * (C_bb[:-1] + C_bb[1:]) * dt_s)
    Db_check = float(np.max(np.abs(D_b - (1.0 - v))))

    De_dot = solve_volterra(Mbb, Meb)
    D_e = np.zeros(n_s + 1); D_e[1:] = np.cumsum(0.5 * (De_dot[:-1] + De_dot[1:]) * dt_s)
    conv_eb = np.zeros(n_s + 1)
    for n in range(1, n_s + 1):
        conv_eb[n] = 0.5 * dt_s * (Meb[n] * De_dot[0] + Meb[0] * De_dot[n])
        if n > 1:
            conv_eb[n] += dt_s * np.dot(Meb[n - 1:0:-1], De_dot[1:n])
    C_ee = Mee - conv_eb

    K_Om = (C_bb + 0.5 * (D_b ** 2)) * np.exp(-0.5 * Delta)
    K_off = (C_ee + 0.5 * (D_e ** 2)) * np.exp(-0.5 * Delta)
    i02 = int(round(0.2 / dt_s)); i05 = int(round(0.5 / dt_s)); i10 = int(round(1.0 / dt_s))
    m_int = (ts >= 0.05) & (ts <= 1.0)
    return str(phi_s), {
        "phi_hat": phi_s, "eps": eps_s, "dt": dt_s, "T_end": T_end, "n_traj": n_traj,
        "n_iters": n_iters, "nsub": nsub, "seed": seed,
        "M_eb_over_bb_02": float(Meb[i02] / Mbb[i02]),
        "M_ee_over_bb_02": float(Mee[i02] / Mbb[i02]),
        "M_eb_over_bb_10": float(Meb[i10] / Mbb[i10]),
        "M_ee_over_bb_10": float(Mee[i10] / Mbb[i10]),
        "Koff_over_KOm_05": float(K_off[i05] / K_Om[i05]),
        "Koff_over_KOm_10": float(K_off[i10] / K_Om[i10]),
        "int_Koff_over_KOm": float(np.trapezoid(K_off[m_int], ts[m_int]) / np.trapezoid(K_Om[m_int], ts[m_int])),
        "Db_check": Db_check,
        "t0_ratio": float(Mee[0] / Mbb[0]),
    }


def main():
    ap = argparse.ArgumentParser(description="Generate Pillar A high-stat DMFT raw data.")
    ap.add_argument("--out", default="data/pillar_a_dmft.json")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    t0 = time.time()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    # Warmup JIT
    if HAS_NUMBA:
        _hs_batch_numba(np.ones(4), 0.01, np.zeros((4, 4)), np.zeros((4, 4)), np.full((4, 4), 0.5))
        _sqs_batch_numba(np.ones(5), 100.0, 0.005, 2, np.zeros((4, 5)), -0.05 * np.ones(4), np.zeros((4, 4, 2)))

    hs_jobs = [
        (1.0, 0.01, 5.0, 96000, 18, 8101),
        (2.0, 0.01, 5.0, 96000, 18, 8102),
        (3.0, 0.01, 5.0, 96000, 20, 8103),
        (4.0, 0.01, 5.0, 96000, 22, 8104),
        (4.5, 0.01, 5.0, 96000, 22, 8105),
        (5.5, 0.01, 5.0, 96000, 24, 8106),
    ]
    sqs_jobs = [
        (3.5, 100.0, 0.0025, 1.0, 160000, 14, 6, 8201),
        (4.5, 100.0, 0.0025, 1.0, 160000, 14, 6, 8202),
    ]
    print(f"Running {len(hs_jobs)} HS DMFT + {len(sqs_jobs)} fine SQS DMFT jobs on {args.workers} workers (numba={HAS_NUMBA})...")
    with mp.Pool(min(args.workers, len(hs_jobs) + len(sqs_jobs))) as pool:
        hs_async = pool.map_async(solve_hs_dmft_one, hs_jobs)
        sqs_async = pool.map_async(solve_sqs_fine_one, sqs_jobs)
        hs_res = dict(hs_async.get())
        sqs_res = dict(sqs_async.get())

    payload = {
        "meta": {"generator": "pillar_a_dmft_highstat.py", "has_numba": HAS_NUMBA},
        "pillar_a_fdt_hs": hs_res,
        "pillar_a_sqs_fine_eps100": sqs_res,
    }
    with open(args.out, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {args.out} in {time.time()-t0:.1f}s!")
    for k, r in hs_res.items():
        print(f"  HS phi={k}: M(5)={r['M_end']:.4f}, D(5)={r['Delta_end']:.4f}, GLE={r['gle_err_k1']:.2e}, "
              f"Om/ex={r['int_Om_ex_5']:.4f}, mct/ex={r['int_mct_ex_5']:.4f}, mct/off={r['int_mct_off_5']:.3f}, pk={r['inst_mct_off_peak']:.2f}@{r['inst_mct_off_peak_t']:.2f}")
    for k, r in sqs_res.items():
        print(f"  SQS phi={k}: M_eb/bb(1)={r['M_eb_over_bb_10']:.5f}, M_ee/bb(1)={r['M_ee_over_bb_10']:.5f}, "
              f"Koff/KOm(1)={r['Koff_over_KOm_10']:.5f}, Db_err={r['Db_check']:.2e}")


if __name__ == "__main__":
    main()
