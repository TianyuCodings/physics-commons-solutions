#!/usr/bin/env python3
"""
Production 3D Nonlinear Lattice Simulation Suite for PC-002478 (Sec. 3.4)
=======================================================================
Simulates the full nonlinear N_f-component dark-reheaton system S_0, S_1, ..., S_{N_f-1}
in an expanding radiation-dominated FRW universe (a(tau) = 1 + H_I tau, a'' = 0):

  d^2 v_j / dtau^2 - Lap(v_j) + [a^2 (M_S^2 - c_H R_norm(tau)) + v_j^2 + r sum_{l!=j} v_l^2] v_j = 0,

where v_j = sqrt(lam_S) a S_j / H_I, r = lam_SS / lam_S, and c_H = 12 xi_S.
Uses 2nd-order symplectic Velocity-Verlet time stepping and a 7-point 3D periodic
Laplacian (exact lattice dispersion k_lat^2) with exact phase-paired Bunch-Davies
quantum vacuum initial conditions (and a Rayleigh-Gaussian amplitude cross-check).

Requires: Python 3, numpy, numba (run with NUMBA_NUM_THREADS=32).
"""
import math
import time
import numpy as np
from numba import njit, prange


@njit(parallel=True)
def compute_accel(v, acc, m2_eff, r_ratio, inv_dx2):
    Nf, Ng, _, _ = v.shape
    for i in prange(Ng):
        ip = i + 1 if i + 1 < Ng else 0
        im = i - 1 if i > 0 else Ng - 1
        for j in range(Ng):
            jp = j + 1 if j + 1 < Ng else 0
            jm = j - 1 if j > 0 else Ng - 1
            for k in range(Ng):
                kp = k + 1 if k + 1 < Ng else 0
                km = k - 1 if k > 0 else Ng - 1

                v2_tot = 0.0
                for f in range(Nf):
                    vf = v[f, i, j, k]
                    v2_tot += vf * vf

                for f in range(Nf):
                    vf = v[f, i, j, k]
                    lap = (v[f, ip, j, k] + v[f, im, j, k]
                           + v[f, i, jp, k] + v[f, i, jm, k]
                           + v[f, i, j, kp] + v[f, i, j, km]
                           - 6.0 * vf) * inv_dx2
                    v2_other = v2_tot - vf * vf
                    acc[f, i, j, k] = lap - (m2_eff + vf * vf + r_ratio * v2_other) * vf


@njit(parallel=True)
def verlet_step(v, pi, acc, dt, m2_next, r_ratio, inv_dx2):
    Nf, Ng, _, _ = v.shape
    half_dt = 0.5 * dt
    for f in prange(Nf):
        for i in range(Ng):
            for j in range(Ng):
                for k in range(Ng):
                    pi_half = pi[f, i, j, k] + half_dt * acc[f, i, j, k]
                    v[f, i, j, k] += dt * pi_half
                    pi[f, i, j, k] = pi_half
    compute_accel(v, acc, m2_next, r_ratio, inv_dx2)
    for f in prange(Nf):
        for i in range(Ng):
            for j in range(Ng):
                for k in range(Ng):
                    pi[f, i, j, k] += half_dt * acc[f, i, j, k]


def build_k2_grid(Ng, L):
    dx = L / Ng
    n1d = np.fft.fftfreq(Ng, d=1.0 / Ng)
    s2 = (4.0 / (dx * dx)) * np.sin(math.pi * n1d / Ng) ** 2
    kx2, ky2, kz2 = np.meshgrid(s2, s2, s2, indexing="ij")
    return kx2 + ky2 + kz2


def init_vacuum_field(Ng, L, m2_init, lam_S, rng, mode="phase_paired",
                      boost_amp=1.0, zero_mode_v=0.0, zero_mode_pi=0.0, include_k0_fluc=True):
    V = L ** 3
    k2 = build_k2_grid(Ng, L)
    w = np.sqrt(np.maximum(1e-10, k2 + m2_init))

    if mode == "phase_paired":
        alpha = rng.uniform(0.0, 2.0 * math.pi, size=(Ng, Ng, Ng))
        idx = (Ng - np.arange(Ng)) % Ng
        beta = alpha[np.ix_(idx, idx, idx)]
        A = boost_amp * math.sqrt(lam_S * (Ng ** 6) / V) / np.sqrt(2.0 * w)
        Fv = A * (np.exp(1j * alpha) + np.exp(-1j * beta)) / math.sqrt(2.0)
        Fp = -1j * w * A * (np.exp(1j * alpha) - np.exp(-1j * beta)) / math.sqrt(2.0)
        for ix in (0, Ng // 2):
            for iy in (0, Ng // 2):
                for iz in (0, Ng // 2):
                    th = rng.uniform(0.0, 2.0 * math.pi)
                    a0 = A[ix, iy, iz] * math.sqrt(2.0)
                    Fv[ix, iy, iz] = a0 * math.cos(th)
                    Fp[ix, iy, iz] = a0 * w[ix, iy, iz] * math.sin(th)
    elif mode == "gaussian":
        g_v = rng.standard_normal((Ng, Ng, Ng))
        g_p = rng.standard_normal((Ng, Ng, Ng))
        scale_base = boost_amp * math.sqrt(lam_S * (Ng ** 3) / V)
        Fv = np.fft.fftn(g_v) * (scale_base / np.sqrt(2.0 * w))
        Fp = np.fft.fftn(g_p) * (scale_base * np.sqrt(0.5 * w))
    else:
        raise ValueError(mode)

    if not include_k0_fluc:
        Fv[0, 0, 0] = 0.0
        Fp[0, 0, 0] = 0.0

    v = np.fft.ifftn(Fv).real + zero_mode_v
    pi = np.fft.ifftn(Fp).real + zero_mode_pi
    return v, pi


def measure_state(v, pi, k2, L, a, M_H, c_H, rn, r_ratio, lam_S):
    Nf, Ng, _, _ = v.shape
    V = L ** 3
    m2_bg = a * a * (M_H * M_H - c_H * rn) if M_H > 0.0 else 0.0
    v0_mean = float(np.mean(v[0]))
    pi0_mean = float(np.mean(pi[0]))
    v0_sq = float(np.mean(v[0] ** 2))

    E_field = np.zeros(Nf)
    n_spec = np.zeros(Nf)
    rho_spec = np.zeros(Nf)
    max_nk_shell = np.zeros(Nf)
    k_peak = np.zeros(Nf)

    w_other = np.sqrt(np.maximum(1e-10, k2 + m2_bg + r_ratio * v0_sq))
    w_self = np.sqrt(np.maximum(1e-10, k2 + m2_bg + 3.0 * v0_sq))
    pref = V / (lam_S * (Ng ** 6))

    k_mag = np.sqrt(k2)
    nbins = max(10, Ng // 2)
    k_edges = np.linspace(0.0, float(np.max(k_mag)) + 1e-9, nbins + 1)
    # Precompute bin indices for speed (especially when Nf=45!)
    bin_idx = np.clip(np.searchsorted(k_edges, k_mag, side="right") - 1, 0, nbins - 1)
    bin_counts = np.bincount(bin_idx.ravel(), minlength=nbins).astype(np.float64)
    bin_centers = 0.5 * (k_edges[:-1] + k_edges[1:])

    for f in range(Nf):
        Fv = np.fft.fftn(v[f])
        Fp = np.fft.fftn(pi[f])
        Fv2 = Fv.real**2 + Fv.imag**2
        Fp2 = Fp.real**2 + Fp.imag**2

        E_kin = 0.5 * float(np.mean(pi[f] ** 2))
        E_grad = 0.5 * float(np.sum(k2 * Fv2)) / (Ng ** 6)
        E_mass = 0.5 * m2_bg * float(np.mean(v[f] ** 2))
        E_self = 0.25 * float(np.mean(v[f] ** 4))
        E_field[f] = E_kin + E_grad + E_mass + E_self

        if f == 0:
            Fv2[0, 0, 0] = 0.0
            Fp2[0, 0, 0] = 0.0
            nk_g = pref * 0.5 * w_self * (Fv2 + Fp2 / (w_self**2)) - 0.5
            nk_g[0, 0, 0] = 0.0
            w_u = w_self
        else:
            nk_g = pref * 0.5 * w_other * (Fv2 + Fp2 / (w_other**2)) - 0.5
            w_u = w_other

        n_spec[f] = float(np.sum(nk_g)) / V
        rho_spec[f] = float(np.sum(w_u * nk_g)) / V

        sums = np.bincount(bin_idx.ravel(), weights=nk_g.ravel(), minlength=nbins)
        cnts = bin_counts.copy()
        if f == 0:
            cnts[0] = max(1.0, cnts[0] - 1.0)
        avgs = np.where(cnts > 0, sums / np.maximum(1.0, cnts), 0.0)
        bi = int(np.argmax(avgs))
        max_nk_shell[f] = float(avgs[bi])
        k_peak[f] = float(bin_centers[bi])

    # Background S_0 condensate comoving quantities
    S0_b = v0_mean / a
    S0dot_b = (pi0_mean - S0_b) / (a * a)
    m2_phys = (M_H * M_H - c_H * rn) if M_H > 0.0 else 0.0
    rho_S0_lam1 = 0.5 * S0dot_b**2 + 0.5 * m2_phys * S0_b**2 + 0.25 * S0_b**4
    rho_S0_com4 = (a**4) * rho_S0_lam1 / lam_S
    n_S0_com = ((a**3) * rho_S0_lam1 / M_H) / lam_S if M_H > 0.0 else 0.0

    # Interaction energy: 0.5 * r * <(sum v_f^2)^2 - sum v_f^4> / 2 = 0.25 * r * <...>
    v2_sum = np.sum(v**2, axis=0)
    v4_sum = np.sum(v**4, axis=0)
    E_int = 0.25 * r_ratio * float(np.mean(v2_sum**2 - v4_sum))

    return {
        "E_field": E_field, "E_int": E_int,
        "rho_S0_com4": rho_S0_com4, "n_S0_com": n_S0_com,
        "n_spec": n_spec, "rho_spec": rho_spec,
        "max_nk": max_nk_shell, "k_peak": k_peak,
        "v0_mean": v0_mean,
    }


def run_sim(label, Nf, Ng, L, M_H, delta_init, r_ratio, lam_S, tau_end, dt,
            smooth_tau=0.0, init_mode="phase_paired", boost_amp=1.0, seed=2026, n_reports=8):
    print("\n" + "=" * 100)
    print(f"RUN: {label}")
    print(f"  Nf={Nf}, Ng={Ng}^3, L={L}, M_S/H_I={M_H}, delta={delta_init:.4f}, r={r_ratio}, "
          f"lam_S={lam_S:.1e}, sm={smooth_tau}, init={init_mode}, boost={boost_amp}, tau_end={tau_end}, dt={dt}")
    t0 = time.time()
    rng = np.random.default_rng(seed)
    dx = L / Ng
    inv_dx2 = 1.0 / (dx * dx)
    k2 = build_k2_grid(Ng, L)

    if M_H > 0.0:
        c_H = (1.0 + delta_init) * M_H * M_H
        v0_init = math.sqrt(delta_init) * M_H
        m2_rad_inf = 2.0 * delta_init * M_H * M_H
        m2_perp_inf = (r_ratio - 1.0) * delta_init * M_H * M_H
    else:
        c_H = 4.0
        v0_init = math.sqrt(c_H)
        m2_rad_inf = 2.0 * c_H
        m2_perp_inf = (r_ratio - 1.0) * c_H

    v = np.zeros((Nf, Ng, Ng, Ng), dtype=np.float64)
    pi = np.zeros((Nf, Ng, Ng, Ng), dtype=np.float64)
    acc = np.zeros_like(v)

    v[0], pi[0] = init_vacuum_field(Ng, L, m2_rad_inf, lam_S, rng, mode=init_mode,
                                    boost_amp=boost_amp, zero_mode_v=v0_init, zero_mode_pi=v0_init,
                                    include_k0_fluc=False)
    for f in range(1, Nf):
        v[f], pi[f] = init_vacuum_field(Ng, L, m2_perp_inf, lam_S, rng, mode=init_mode,
                                        boost_amp=boost_amp, zero_mode_v=0.0, zero_mode_pi=0.0,
                                        include_k0_fluc=True)

    rn0 = 0.0 if smooth_tau <= 0.0 else 1.0
    m2_0 = (M_H * M_H - c_H * rn0) if M_H > 0.0 else 0.0
    compute_accel(v, acc, m2_0, r_ratio, inv_dx2)

    n_steps = int(round(tau_end / dt))
    report_every = max(1, n_steps // n_reports)

    last_diag = None
    for step in range(n_steps + 1):
        tau = step * dt
        a = 1.0 + tau
        rn = 0.0 if smooth_tau <= 0.0 else math.exp(-tau / smooth_tau)
        if step % report_every == 0 or step == n_steps:
            d = measure_state(v, pi, k2, L, a, M_H, c_H, rn, r_ratio, lam_S)
            last_diag = d
            E_tot = float(np.sum(d["E_field"])) + d["E_int"]
            E_other_raw = float(np.sum(d["E_field"][1:])) / E_tot
            n_other_1 = float(np.mean(d["n_spec"][1:]))
            n_other_sum = float(np.sum(d["n_spec"][1:]))
            max_nk_o = float(np.max(d["max_nk"][1:]))
            idx_o = 1 + int(np.argmax(d["max_nk"][1:]))
            k_pk = float(d["k_peak"][idx_o])
            if M_H > 0.0:
                f_1 = n_other_1 / d["n_S0_com"]
                f_all_lat = n_other_sum / d["n_S0_com"]
                f_self = d["n_spec"][0] / d["n_S0_com"]
                print(f"  tau={tau:6.2f} (a={a:5.2f}) | E_other/E_tot(raw)={E_other_raw:.3e} "
                      f"| n_Sk/n_S0(1)={f_1:+.3e} | sum({Nf-1})={f_all_lat:+.3e} (44x={44*f_1:+.3e}) "
                      f"| f_self={f_self:+.3e} | max_nk={max_nk_o:+.3e} (k={k_pk:.2f})")
            else:
                f_spec_other = float(np.sum(d["rho_spec"][1:])) / (d["rho_S0_com4"] + float(np.sum(d["rho_spec"])))
                x_eff = 2.2133638 * tau
                print(f"  tau={tau:6.2f} (x={x_eff:5.1f}) | E_other/E_tot(raw)={E_other_raw:.4f} "
                      f"| spec rho_other/rho_tot={f_spec_other:.4f} "
                      f"| max_nk={max_nk_o:.3e} (k={k_pk:.2f}, kap2={(k_pk/2.2133638)**2:.2f})")
        if step < n_steps:
            tau_n = (step + 1) * dt
            a_n = 1.0 + tau_n
            rn_n = 0.0 if smooth_tau <= 0.0 else math.exp(-tau_n / smooth_tau)
            m2_n = (a_n * a_n * (M_H * M_H - c_H * rn_n)) if M_H > 0.0 else 0.0
            verlet_step(v, pi, acc, dt, m2_n, r_ratio, inv_dx2)

    elapsed = time.time() - t0
    print(f"  Completed in {elapsed:.2f} s")
    return last_diag


def main():
    t_all = time.time()
    print("PC-002478 Production 3D Nonlinear Lattice Suite (Numba 32 threads)")
    print("==================================================================")

    # 1. OLD Sec. 3.4 Refutation (M_S = 0, r = 3, lam_S = 1e-6, Nf = 4, 64^3, tau_end = 220 => x = 487)
    run_sim("1. OLD Sec. 3.4 Refutation (M_S=0, r=3, lam_S=1e-6, Nf=4, 64^3)",
            Nf=4, Ng=64, L=32.0, M_H=0.0, delta_init=0.0, r_ratio=3.0,
            lam_S=1e-6, tau_end=220.0, dt=0.05, smooth_tau=0.0, n_reports=11)

    # 2a. OLD Sec. 3.4 Refutation with r = 2 (M_S = 0)
    run_sim("2a. OLD Sec. 3.4 with r=2 (M_S=0, lam_S=1e-6, Nf=4, 64^3)",
            Nf=4, Ng=64, L=32.0, M_H=0.0, delta_init=0.0, r_ratio=2.0,
            lam_S=1e-6, tau_end=60.0, dt=0.05, smooth_tau=0.0, n_reports=6)

    # 2b. OLD Sec. 3.4 Refutation with r = 4 (M_S = 0)
    run_sim("2b. OLD Sec. 3.4 with r=4 (M_S=0, lam_S=1e-6, Nf=4, 64^3)",
            Nf=4, Ng=64, L=32.0, M_H=0.0, delta_init=0.0, r_ratio=4.0,
            lam_S=1e-6, tau_end=100.0, dt=0.05, smooth_tau=0.0, n_reports=5)

    # 3a. NEW Mass-Dominated Sec. 3.4 SUDDEN (M_S=3 H_I, delta=1/3, xi_S=1, r=4, lam_S=1e-6, Nf=4, 64^3, L=12)
    run_sim("3a. NEW Mass-Dominated SUDDEN (M_S=3 H_I, d=1/3, r=4, lam_S=1e-6, Nf=4, 64^3, L=12)",
            Nf=4, Ng=64, L=12.0, M_H=3.0, delta_init=1.0/3.0, r_ratio=4.0,
            lam_S=1e-6, tau_end=20.0, dt=0.004, smooth_tau=0.0, n_reports=5)

    # 3b. IR Box-Size Check (L=24, 64^3)
    run_sim("3b. NEW Mass-Dominated SUDDEN IR-Box Check (L=24, 64^3)",
            Nf=4, Ng=64, L=24.0, M_H=3.0, delta_init=1.0/3.0, r_ratio=4.0,
            lam_S=1e-6, tau_end=20.0, dt=0.004, smooth_tau=0.0, n_reports=5)

    # 4. FULL N = 45-FIELD 3D NONLINEAR LATTICE (ALL 45 COPIES SIMULTANEOUSLY on 32^3!)
    run_sim("4. FULL N=45-FIELD 3D NONLINEAR LATTICE (all 45 copies, M_S=3 H_I, d=1/3, r=4, lam_S=1e-6, 32^3)",
            Nf=45, Ng=32, L=8.0, M_H=3.0, delta_init=1.0/3.0, r_ratio=4.0,
            lam_S=1e-6, tau_end=20.0, dt=0.004, smooth_tau=0.0, n_reports=5)

    # 5. NEW Mass-Dominated SMOOTH transition (R=exp(-tau), un-tuned delta=0.5, xi_S=1.125, r=4, 64^3)
    run_sim("5. NEW Mass-Dominated SMOOTH (M_S=3 H_I, d=0.5, r=4, sm=1.0, lam_S=1e-6, Nf=4, 64^3)",
            Nf=4, Ng=64, L=12.0, M_H=3.0, delta_init=0.5, r_ratio=4.0,
            lam_S=1e-6, tau_end=20.0, dt=0.004, smooth_tau=1.0, n_reports=5)

    # 6a. Extreme Nonlinear Stress Test (100x larger lam_S=1e-4, 10x boosted amplitude => 10^4x power!)
    run_sim("6a. EXTREME NONLINEAR STRESS TEST (lam_S=1e-4, boost=10x => 10^4x power, Nf=4, 64^3)",
            Nf=4, Ng=64, L=12.0, M_H=3.0, delta_init=1.0/3.0, r_ratio=4.0,
            lam_S=1e-4, tau_end=20.0, dt=0.004, smooth_tau=0.0, boost_amp=10.0, n_reports=5)

    # 6b. Standard LATTICEEASY Gaussian-amplitude initialization cross-check (lam_S=1e-6, Nf=4, 64^3)
    run_sim("6b. Standard Rayleigh-Gaussian IC cross-check (M_S=3 H_I, d=1/3, r=4, lam_S=1e-6, Nf=4, 64^3)",
            Nf=4, Ng=64, L=12.0, M_H=3.0, delta_init=1.0/3.0, r_ratio=4.0,
            lam_S=1e-6, tau_end=20.0, dt=0.004, smooth_tau=0.0, init_mode="gaussian", n_reports=5)

    print(f"\nALL 9 PRODUCTION 3D LATTICE RUNS COMPLETED IN {time.time() - t_all:.2f} s.")


if __name__ == "__main__":
    main()
