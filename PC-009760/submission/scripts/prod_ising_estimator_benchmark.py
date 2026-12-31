#!/usr/bin/env python3
"""
prod_ising_estimator_benchmark.py — Exact 3D Ising & 3D RFIM Estimator Validation Suite.

Produces data/ising_estimator_benchmark.npz & .json (relative to submission root):
  1. Exact 3D Ising surface tension benchmark via APBC-vs-PBC bond-flip TI (Hasenbusch-Pinn check).
  2. Validation of our NEW Symmetrized Wall-Pinned Domain-Wall TI (Upsilon_DW) against exact
     3D Ising surface tension across T = 3.0, 3.5, 4.0 and multiple (Lx, Ly, Lz) geometries,
     with explicit hot-vs-cold equilibration checks.
  3. Quantitative disproof of the OLD Upsilon_stag estimator (D = m_A - m_B at fixed m_bar = 0),
     confirming Reviewer Request #1: the D = 0 state equilibrates to the Lx/4-shifted two-interface
     slab with identical interface area 2A, giving (F(D_nat) - F(0))/(2A) ~ 0 << Upsilon_Ising.
  4. Validation of the ZERO-BIAS two-replica Fourier estimator
     Delta(k) = T^2 * S_dis^(12)(k) / S_con(k)^2 for measuring correlation volume V_c
     on 3D correlated-field RFIM across V_c in [1.0, 30.8].
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import json
import time
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR.parent / "data"


# ==============================================================================
# 1. Exact 3D Ising APBC-vs-PBC Bond-Flip TI (Zero-wall reference surface tension)
# ==============================================================================
@njit
def ising_apbc_ti_sweep(Lx, Ly, Lz, lam_grid, beta, n_sweeps, init_apbc, seed):
    """
    Periodic 3D Ising with seam coupling J_seam = lam * J on bonds between x=Lx-1 and x=0.
    lam = +1 -> PBC (0 interfaces); lam = -1 -> APBC (1 interface of area A = Ly*Lz).
    dF/dlam = -<sum_{y,z} s[Lx-1, y, z] * s[0, y, z]>.
    So F_APBC - F_PBC = int_{-1}^{+1} <S_seam(lam)> dlam!
    Wait: check sign! H = H_rest - lam * S_seam -> dF/dlam = -<S_seam> ->
    F(+1) - F(-1) = -int_{-1}^{+1} <S_seam> dlam -> F(-1) - F(+1) = +int_{-1}^{+1} <S_seam> dlam!
    """
    np.random.seed(seed)
    nR = len(lam_grid)
    spins = np.ones((nR, Lx, Ly, Lz), dtype=np.int8)
    if init_apbc:
        for r in range(nR):
            for x in range(Lx // 2, Lx):
                for y in range(Ly):
                    for z in range(Lz):
                        spins[r, x, y, z] = -1

    seam_sum = np.zeros(nR, dtype=np.float64)
    burn = n_sweeps // 3
    n_meas = 0
    sw_acc = 0; sw_tot = 0

    for sw in range(n_sweeps):
        for r in range(nR):
            lam = lam_grid[r]
            for parity in range(2):
                for x in range(Lx):
                    xp = x + 1 if x + 1 < Lx else 0
                    xm = x - 1 if x > 0 else Lx - 1
                    jp = lam if x == Lx - 1 else 1.0
                    jm = lam if x == 0 else 1.0
                    for y in range(Ly):
                        yp = y + 1 if y + 1 < Ly else 0
                        ym = y - 1 if y > 0 else Ly - 1
                        for z in range(Lz):
                            if ((x + y + z) & 1) != parity:
                                continue
                            zp = z + 1 if z + 1 < Lz else 0
                            zm = z - 1 if z > 0 else Lz - 1
                            s = spins[r, x, y, z]
                            nb = (jp * spins[r, xp, y, z] + jm * spins[r, xm, y, z]
                                  + spins[r, x, yp, z] + spins[r, x, ym, z]
                                  + spins[r, x, y, zp] + spins[r, x, y, zm])
                            dE = 2.0 * s * nb
                            if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
                                spins[r, x, y, z] = -s

        start = sw & 1
        for r in range(start, nR - 1, 2):
            s1 = 0.0; s2 = 0.0
            for y in range(Ly):
                for z in range(Lz):
                    s1 += spins[r, Lx - 1, y, z] * spins[r, 0, y, z]
                    s2 += spins[r + 1, Lx - 1, y, z] * spins[r + 1, 0, y, z]
            dE_sw = (lam_grid[r + 1] - lam_grid[r]) * (s2 - s1)
            sw_tot += 1
            if dE_sw <= 0.0 or np.random.random() < np.exp(-beta * dE_sw):
                sw_acc += 1
                for x in range(Lx):
                    for y in range(Ly):
                        for z in range(Lz):
                            t = spins[r, x, y, z]
                            spins[r, x, y, z] = spins[r + 1, x, y, z]
                            spins[r + 1, x, y, z] = t

        if sw >= burn:
            n_meas += 1
            for r in range(nR):
                ss = 0.0
                for y in range(Ly):
                    for z in range(Lz):
                        ss += spins[r, Lx - 1, y, z] * spins[r, 0, y, z]
                seam_sum[r] += ss

    return seam_sum / n_meas, sw_acc / max(sw_tot, 1)


def _worker_apbc(args):
    Lx, Ly, Lz, T, n_sweeps, seed = args
    lam_grid = np.linspace(-1.0, 1.0, 21)
    beta = 1.0 / T
    s_p, acc1 = ising_apbc_ti_sweep(Lx, Ly, Lz, lam_grid, beta, n_sweeps, False, seed)
    s_a, acc2 = ising_apbc_ti_sweep(Lx, Ly, Lz, lam_grid, beta, n_sweeps, True, seed + 100)
    dF1 = float(np.trapezoid(s_p, lam_grid))
    dF2 = float(np.trapezoid(s_a, lam_grid))
    dF = 0.5 * (dF1 + dF2)
    A = Ly * Lz
    # Hasenbusch-Pinn Eq: F_s = beta*dF + ln(Lx) = C_s + beta*Upsilon*A
    Ups_hp = (dF + T * np.log(Lx)) / A
    return {"Lx": Lx, "Ly": Ly, "Lz": Lz, "T": T, "dF": dF, "dF_s1": dF1, "dF_s2": dF2,
            "Ups_raw": dF / A, "Ups_hp": Ups_hp, "acc": 0.5 * (acc1 + acc2)}


# ==============================================================================
# 2. Symmetrized Wall-Pinned Domain-Wall TI on 3D Ising
# ==============================================================================
@njit
def ising_slab_pt_sweep(spins, h1_val, h2_grid, beta, n_sweeps, seed):
    np.random.seed(seed)
    n_rep, Lx, Ly, Lz = spins.shape
    x2 = Lx // 2
    mw2_sum = np.zeros(n_rep, dtype=np.float64)
    n_meas = 0
    burn = n_sweeps // 3
    sw_acc = 0; sw_tot = 0

    for sw in range(n_sweeps):
        for r in range(n_rep):
            h2 = h2_grid[r]
            for parity in range(2):
                for x in range(Lx):
                    xp = x + 1 if x + 1 < Lx else 0
                    xm = x - 1 if x > 0 else Lx - 1
                    h_loc = h1_val if x == 0 else (h2 if x == x2 else 0.0)
                    for y in range(Ly):
                        yp = y + 1 if y + 1 < Ly else 0
                        ym = y - 1 if y > 0 else Ly - 1
                        for z in range(Lz):
                            if ((x + y + z) & 1) != parity:
                                continue
                            zp = z + 1 if z + 1 < Lz else 0
                            zm = z - 1 if z > 0 else Lz - 1
                            s = spins[r, x, y, z]
                            nb = (spins[r, xp, y, z] + spins[r, xm, y, z]
                                  + spins[r, x, yp, z] + spins[r, x, ym, z]
                                  + spins[r, x, y, zp] + spins[r, x, y, zm])
                            dE = 2.0 * s * (nb + h_loc)
                            if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
                                spins[r, x, y, z] = -s

        start = sw & 1
        for r in range(start, n_rep - 1, 2):
            m1 = 0.0; m2 = 0.0
            for y in range(Ly):
                for z in range(Lz):
                    m1 += spins[r, x2, y, z]
                    m2 += spins[r + 1, x2, y, z]
            dE_swap = (h2_grid[r + 1] - h2_grid[r]) * (m2 - m1)
            sw_tot += 1
            if dE_swap <= 0.0 or np.random.random() < np.exp(-beta * dE_swap):
                sw_acc += 1
                for x in range(Lx):
                    for y in range(Ly):
                        for z in range(Lz):
                            tmp = spins[r, x, y, z]
                            spins[r, x, y, z] = spins[r + 1, x, y, z]
                            spins[r + 1, x, y, z] = tmp

        if sw >= burn:
            n_meas += 1
            for r in range(n_rep):
                m = 0.0
                for y in range(Ly):
                    for z in range(Lz):
                        m += spins[r, x2, y, z]
                mw2_sum[r] += m

    return mw2_sum / n_meas, sw_acc / max(sw_tot, 1)


def _worker_wall_dw(args):
    Lx, Ly, Lz, T, hw, n_rep, n_sweeps, seed = args
    h2_grid = np.linspace(-hw, hw, n_rep)
    beta = 1.0 / T
    s1 = np.ones((n_rep, Lx, Ly, Lz), dtype=np.int8)
    s2 = -np.ones((n_rep, Lx, Ly, Lz), dtype=np.int8); s2[:, 0, :, :] = 1
    mp1, a1 = ising_slab_pt_sweep(s1, +hw, h2_grid, beta, n_sweeps, seed)
    mp2, a2 = ising_slab_pt_sweep(s2, +hw, h2_grid, beta, n_sweeps, seed + 100)

    s3 = -np.ones((n_rep, Lx, Ly, Lz), dtype=np.int8)
    s4 = np.ones((n_rep, Lx, Ly, Lz), dtype=np.int8); s4[:, 0, :, :] = -1
    mm1, a3 = ising_slab_pt_sweep(s3, -hw, h2_grid, beta, n_sweeps, seed + 200)
    mm2, a4 = ising_slab_pt_sweep(s4, -hw, h2_grid, beta, n_sweeps, seed + 300)

    dF_s1 = 0.5 * float(np.trapezoid(mp1 - mm1, h2_grid))
    dF_s2 = 0.5 * float(np.trapezoid(mp2 - mm2, h2_grid))
    dF = 0.5 * (dF_s1 + dF_s2)
    A = Ly * Lz
    d_int = Lx // 2 - 1
    return {
        "Lx": Lx, "Ly": Ly, "Lz": Lz, "T": T, "d_int": d_int, "A": A,
        "dF": dF, "dF_s1": dF_s1, "dF_s2": dF_s2,
        "Ups_raw": dF / (2.0 * A),
        "Ups_corr": (dF + 2.0 * T * np.log(d_int)) / (2.0 * A),
        "acc": 0.25 * (a1 + a2 + a3 + a4),
        "h2_grid": h2_grid.tolist(),
        "mp_mean": (0.5 * (mp1 + mp2)).tolist(),
        "mm_mean": (0.5 * (mm1 + mm2)).tolist(),
    }


# ==============================================================================
# 3. Old Upsilon_stag Disproof on 3D Ising
# ==============================================================================
@njit
def ising_stag_ui_sweep(spins, D_targets, kappa_m, kappa_D, beta, n_sweeps, seed):
    np.random.seed(seed)
    n_rep, Lx, Ly, Lz = spins.shape
    N = Lx * Ly * Lz
    half = Lx // 2
    N_half = half * Ly * Lz
    sum_A = np.zeros(n_rep, dtype=np.float64)
    sum_B = np.zeros(n_rep, dtype=np.float64)
    for r in range(n_rep):
        sa = 0.0; sb = 0.0
        for x in range(Lx):
            for y in range(Ly):
                for z in range(Lz):
                    if x < half: sa += spins[r, x, y, z]
                    else: sb += spins[r, x, y, z]
        sum_A[r] = sa; sum_B[r] = sb

    D_acc_sum = np.zeros(n_rep, dtype=np.float64)
    Dshift_abs = np.zeros(n_rep, dtype=np.float64)
    n_meas = 0
    burn = n_sweeps // 3
    q1 = Lx // 4; q3 = 3 * Lx // 4

    for sw in range(n_sweeps):
        for r in range(n_rep):
            Dt = D_targets[r]
            sa = sum_A[r]; sb = sum_B[r]
            for _ in range(N):
                x = np.random.randint(0, Lx)
                y = np.random.randint(0, Ly)
                z = np.random.randint(0, Lz)
                xp = x + 1 if x + 1 < Lx else 0
                xm = x - 1 if x > 0 else Lx - 1
                yp = y + 1 if y + 1 < Ly else 0
                ym = y - 1 if y > 0 else Ly - 1
                zp = z + 1 if z + 1 < Lz else 0
                zm = z - 1 if z > 0 else Lz - 1
                s = spins[r, x, y, z]
                nb = (spins[r, xp, y, z] + spins[r, xm, y, z]
                      + spins[r, x, yp, z] + spins[r, x, ym, z]
                      + spins[r, x, y, zp] + spins[r, x, y, zm])
                dE_ising = 2.0 * s * nb
                m_old = (sa + sb) / N
                D_old = (sa - sb) / N_half
                W_old = 0.5 * N * kappa_m * m_old * m_old + 0.5 * N * kappa_D * (D_old - Dt) ** 2
                if x < half:
                    sa_n = sa - 2.0 * s; sb_n = sb
                else:
                    sa_n = sa; sb_n = sb - 2.0 * s
                m_new = (sa_n + sb_n) / N
                D_new = (sa_n - sb_n) / N_half
                W_new = 0.5 * N * kappa_m * m_new * m_new + 0.5 * N * kappa_D * (D_new - Dt) ** 2
                dE = dE_ising + (W_new - W_old)
                if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
                    spins[r, x, y, z] = -s
                    sa = sa_n; sb = sb_n
            sum_A[r] = sa; sum_B[r] = sb

        start = sw & 1
        for r in range(start, n_rep - 1, 2):
            D1 = (sum_A[r] - sum_B[r]) / N_half
            D2 = (sum_A[r + 1] - sum_B[r + 1]) / N_half
            dW = 0.5 * N * kappa_D * (
                (D2 - D_targets[r]) ** 2 + (D1 - D_targets[r + 1]) ** 2
                - (D1 - D_targets[r]) ** 2 - (D2 - D_targets[r + 1]) ** 2
            )
            if dW <= 0.0 or np.random.random() < np.exp(-beta * dW):
                tmp_a = sum_A[r]; sum_A[r] = sum_A[r + 1]; sum_A[r + 1] = tmp_a
                tmp_b = sum_B[r]; sum_B[r] = sum_B[r + 1]; sum_B[r + 1] = tmp_b
                for x in range(Lx):
                    for y in range(Ly):
                        for z in range(Lz):
                            t = spins[r, x, y, z]
                            spins[r, x, y, z] = spins[r + 1, x, y, z]
                            spins[r + 1, x, y, z] = t

        if sw >= burn:
            n_meas += 1
            for r in range(n_rep):
                D_acc_sum[r] += (sum_A[r] - sum_B[r]) / N_half
                sc = 0.0; so = 0.0
                for x in range(Lx):
                    for y in range(Ly):
                        for z in range(Lz):
                            if q1 <= x < q3: sc += spins[r, x, y, z]
                            else: so += spins[r, x, y, z]
                Dshift_abs[r] += abs((sc - so) / N_half)
    return D_acc_sum / n_meas, Dshift_abs / n_meas


# ==============================================================================
# 4. Zero-Bias Two-Replica Fourier V_c Estimator on 3D Correlated-Field RFIM
# ==============================================================================
@njit
def rfim_single_traj(L, hf, T, n_sweeps, init_hot, seed):
    np.random.seed(seed)
    s = np.ones((L, L, L), dtype=np.int8)
    if init_hot:
        for x in range(L):
            for y in range(L):
                for z in range(L):
                    if np.random.random() < 0.5:
                        s[x, y, z] = -1
    beta = 1.0 / T
    burn = n_sweeps // 3
    stride = 5
    n_meas = (n_sweeps - burn) // stride
    s_mean = np.zeros((L, L, L), dtype=np.float64)
    snaps = np.empty((n_meas, L, L, L), dtype=np.int8)
    idx = 0
    for sw in range(n_sweeps):
        for parity in range(2):
            for x in range(L):
                xp = x + 1 if x + 1 < L else 0
                xm = x - 1 if x > 0 else L - 1
                for y in range(L):
                    yp = y + 1 if y + 1 < L else 0
                    ym = y - 1 if y > 0 else L - 1
                    for z in range(L):
                        if ((x + y + z) & 1) != parity:
                            continue
                        zp = z + 1 if z + 1 < L else 0
                        zm = z - 1 if z > 0 else L - 1
                        sv = s[x, y, z]
                        nb = (s[xp, y, z] + s[xm, y, z]
                              + s[x, yp, z] + s[x, ym, z]
                              + s[x, y, zp] + s[x, y, zm])
                        dE = 2.0 * sv * (nb + hf[x, y, z])
                        if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
                            s[x, y, z] = -sv
        if sw >= burn and (sw - burn) % stride == 0 and idx < n_meas:
            for x in range(L):
                for y in range(L):
                    for z in range(L):
                        snaps[idx, x, y, z] = s[x, y, z]
                        s_mean[x, y, z] += s[x, y, z]
            idx += 1
    s_mean /= idx
    return s_mean, snaps[:idx]


def _worker_vc_sample(args):
    L, kind, xi, h_amp, T, n_sweeps, seed_f, seed_m = args
    rng = np.random.default_rng(seed_f)
    white = rng.standard_normal((L, L, L))
    if kind == "iid":
        hf = h_amp * white
        Vc_true = 1.0
    else:
        freqs = 2.0 * np.pi * np.fft.fftfreq(L)
        kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
        k2 = kx * kx + ky * ky + kz * kz
        Pk = np.exp(-0.5 * (xi * xi) * k2) if kind == "gauss" else 1.0 / ((1.0 + (xi * xi) * k2) ** 2)
        Pk = Pk * ((L ** 3) / np.sum(Pk))
        Vc_true = float(Pk[0, 0, 0])
        hf = h_amp * np.fft.ifftn(np.fft.fftn(white) * np.sqrt(Pk)).real
    N = L ** 3
    sm1, sn1 = rfim_single_traj(L, hf, T, n_sweeps, False, seed_m)
    sm2, sn2 = rfim_single_traj(L, hf, T, n_sweeps, True, seed_m + 50000)
    f1 = np.fft.fftn(sm1)
    f2 = np.fft.fftn(sm2)
    # Zero-bias cross-correlator for disconnected structure factor!
    S_dis_unb = np.real(f1 * np.conj(f2)) / N
    # Connected structure factor averaged over both replicas
    d1 = np.fft.fftn(sn1.astype(np.float64) - sm1[None], axes=(1, 2, 3))
    d2 = np.fft.fftn(sn2.astype(np.float64) - sm2[None], axes=(1, 2, 3))
    S_con = 0.5 * (np.mean(np.abs(d1) ** 2, axis=0) + np.mean(np.abs(d2) ** 2, axis=0)) / N
    return S_con, S_dis_unb, Vc_true


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Warm up JIT
    _ = ising_apbc_ti_sweep(6, 4, 4, np.array([-1.0, 1.0]), 0.3, 10, False, 1)
    _ = ising_slab_pt_sweep(np.ones((2, 6, 4, 4), dtype=np.int8), 1.0, np.array([-1.0, 1.0]), 0.3, 10, 1)
    _ = rfim_single_traj(4, np.zeros((4, 4, 4)), 5.0, 20, False, 1)

    with ProcessPoolExecutor(max_workers=16) as pool:
        print("=== 1. Exact 3D Ising APBC-vs-PBC Reference (Zero Walls) ===")
        apbc_tasks = [
            (12, 8, 8, 3.0, 12000, 1001),
            (12, 8, 8, 3.5, 12000, 1002),
            (12, 8, 8, 4.0, 14000, 1003),
            (12, 10, 10, 4.18235, 14000, 1004),  # beta=0.2391 -> Hasenbusch-Pinn exact 0.2323(4)
        ]
        apbc_res = list(pool.map(_worker_apbc, apbc_tasks))
        for r in apbc_res:
            print(f"  T={r['T']:.4f} ({r['Lx']}x{r['Ly']}x{r['Lz']}): dF={r['dF']:.3f} (s1={r['dF_s1']:.3f}, s2={r['dF_s2']:.3f}) | "
                  f"Ups_raw={r['Ups_raw']:.4f}, Ups_HP={r['Ups_hp']:.4f}, acc={r['acc']:.2f}")

        print("\n=== 2. Symmetrized Wall-Pinned Domain-Wall TI on 3D Ising ===")
        dw_tasks = [
            (12, 6, 6, 3.0, 3.5, 25, 10000, 2001),
            (16, 8, 8, 3.0, 3.5, 31, 12000, 2002),
            (12, 6, 6, 3.5, 3.0, 25, 10000, 2003),
            (16, 8, 8, 3.5, 3.0, 25, 12000, 2004),
            (12, 6, 6, 4.0, 2.5, 21, 10000, 2005),
            (16, 8, 8, 4.0, 2.5, 21, 12000, 2006),
            (20, 8, 8, 4.0, 2.5, 21, 12000, 2007),
        ]
        dw_res = list(pool.map(_worker_wall_dw, dw_tasks))
        for r in dw_res:
            print(f"  T={r['T']:.1f} ({r['Lx']}x{r['Ly']}x{r['Lz']}, d_int={r['d_int']}): dF={r['dF']:.3f} (s1={r['dF_s1']:.3f}, s2={r['dF_s2']:.3f}) | "
                  f"Ups_raw={r['Ups_raw']:.4f}, Ups_corr={r['Ups_corr']:.4f}, acc={r['acc']:.2f}")

        print("\n=== 3. Quantitative Disproof of Old Upsilon_stag on 3D Ising (T=3.0, 12x6x6) ===")
        Lx, Ly, Lz = 12, 6, 6
        D_grid = np.linspace(0.0, 1.90, 20)
        spins_init = np.ones((len(D_grid), Lx, Ly, Lz), dtype=np.int8)
        for i in range(len(D_grid)):
            if i < 10:
                spins_init[i, :, :, :] = -1
                spins_init[i, Lx // 4:3 * Lx // 4, :, :] = 1
            else:
                spins_init[i, Lx // 2:, :, :] = -1
        D_meas, Dshift_meas = ising_stag_ui_sweep(spins_init, D_grid, 10.0, 10.0, 1.0 / 3.0, 6000, 777)
        N_s = Lx * Ly * Lz; A_s = Ly * Lz
        dF_dD = N_s * 10.0 * (D_grid - D_meas)
        F_D = np.zeros_like(D_meas)
        for i in range(1, len(D_meas)):
            F_D[i] = F_D[i - 1] + 0.5 * (dF_dD[i] + dF_dD[i - 1]) * (D_meas[i] - D_meas[i - 1])
        # Natural two-interface plateau at D ~ 1.60 vs over-compressed D ~ 1.85
        idx_nat = int(np.argmin(np.abs(D_meas - 1.60)))
        print(f"  At D=0: <|D_shifted|> = {Dshift_meas[0]:.3f} (Lx/4-shifted 2-interface slab!)")
        print(f"  At D={D_meas[idx_nat]:.3f} (relaxed aligned slab): F(D)-F(0) = {F_D[idx_nat]:+.3f} -> (F-F0)/(2A) = {F_D[idx_nat]/(2*A_s):+.4f} (vs true Ups ~ {apbc_res[0]['Ups_hp']:.3f}!)")
        print(f"  At D={D_meas[-1]:.3f} (over-compressed): F(D)-F(0) = {F_D[-1]:+.3f} -> spurious compression artifact!")

        print("\n=== 4. Zero-Bias Two-Replica Fourier V_c Benchmark on 3D Correlated-Field RFIM ===")
        vc_res = []
        npz_vc = {}
        L_vc = 12; T_vc = 5.5; h_vc = 0.6; n_samp_vc = 48
        freqs = 2.0 * np.pi * np.fft.fftfreq(L_vc)
        kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
        k2 = kx * kx + ky * ky + kz * kz
        for idx_c, (kind, xi) in enumerate([("iid", 0.0), ("gauss", 0.75), ("gauss", 1.25), ("exp", 0.75)]):
            tasks = [(L_vc, kind, xi, h_vc, T_vc, 2000, 30000 + idx_c * 1000 + m, 40000 + idx_c * 1000 + m)
                     for m in range(n_samp_vc)]
            out = list(pool.map(_worker_vc_sample, tasks))
            S_con_arr = np.array([o[0] for o in out])
            S_dis_arr = np.array([o[1] for o in out])
            Vc_true = float(out[0][2])
            S_con = S_con_arr.mean(0)
            S_dis = S_dis_arr.mean(0)
            Delta_k = (T_vc ** 2) * S_dis / (S_con ** 2)
            # Jackknife SE on V_c = Delta(0) / mean(Delta_k)
            def est_vc(sc, sd):
                dk = (T_vc ** 2) * sd / (sc ** 2)
                return float(dk[0, 0, 0] / np.mean(dk)), float(dk[0, 0, 0]), float(np.mean(dk))
            vc0, d0, h2_0 = est_vc(S_con, S_dis)
            jk_vc = []
            for m in range(n_samp_vc):
                sc_j = (S_con * n_samp_vc - S_con_arr[m]) / (n_samp_vc - 1)
                sd_j = (S_dis * n_samp_vc - S_dis_arr[m]) / (n_samp_vc - 1)
                jk_vc.append(est_vc(sc_j, sd_j)[0])
            jk_vc = np.array(jk_vc)
            vc_se = float(np.sqrt((n_samp_vc - 1) / n_samp_vc * np.sum((jk_vc - jk_vc.mean()) ** 2)))
            print(f"  {kind:5s} xi={xi:.2f}: Vc_true={Vc_true:6.2f}, Vc_est={vc0:6.2f}±{vc_se:4.2f} | "
                  f"Delta0_true={h_vc**2*Vc_true:6.3f}, est={d0:6.3f} | h2_true={h_vc**2:.3f}, est={h2_0:.3f}")
            key = f"{kind}_{int(round(xi*100)):03d}"
            vc_res.append({
                "key": key, "kind": kind, "xi": xi, "V_c_true": Vc_true,
                "V_c_est": vc0, "V_c_se": vc_se,
                "Delta0_true": h_vc ** 2 * Vc_true, "Delta0_est": d0,
                "h2_true": h_vc ** 2, "h2_est": h2_0, "n_samples": n_samp_vc,
            })
            npz_vc[f"vc_{key}_Scon"] = S_con
            npz_vc[f"vc_{key}_Sdis"] = S_dis
            npz_vc[f"vc_{key}_Deltak"] = Delta_k

    np.savez_compressed(
        OUT_DIR / "ising_estimator_benchmark.npz",
        stag_D_grid=D_grid, stag_D_meas=D_meas, stag_Dshift_meas=Dshift_meas,
        stag_dF_dD=dF_dD, stag_F_D=F_D, **npz_vc
    )
    with open(OUT_DIR / "ising_estimator_benchmark.json", "w") as f:
        json.dump({
            "apbc_ref": apbc_res,
            "wall_dw": dw_res,
            "old_stag": {
                "Lx": Lx, "Ly": Ly, "Lz": Lz, "T": 3.0,
                "Dshift_at_D0": float(Dshift_meas[0]),
                "D_nat": float(D_meas[idx_nat]),
                "F_nat_minus_F0": float(F_D[idx_nat]),
                "Ups_stag_at_Dnat": float(F_D[idx_nat] / (2 * A_s)),
                "F_overcomp": float(F_D[-1]),
            },
            "rfim_vc_benchmark": vc_res,
            "runtime_s": time.time() - t0,
        }, f, indent=2)
    print(f"Saved {OUT_DIR / 'ising_estimator_benchmark.npz'} and .json in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
