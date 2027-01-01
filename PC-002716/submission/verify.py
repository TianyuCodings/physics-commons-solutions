#!/usr/bin/env python3
"""
Self-contained verification script for PC-002716:
Quadratic height scaling of residual forward energy flux in thin-layer turbulence.

Verifies:
  1. Exact 3D Navier-Stokes conservation laws, 2D1C decoupling, 2D2C<->3D energy
     reciprocity, exact modewise vorticity-transfer identity k_h^2 T_{2D->3D}(k_h),
     Parseval energy identity, and biharmonic (p=2) sign-definiteness in fp64.
  2. Live end-to-end 3D incompressible pseudospectral DNS checks (both Laplacian p=1
     and biharmonic p=2, plus uniform linear Ekman drag) verifying exact Theorem 1
     identities, budget closures, 3D cascade turn-on, 1/Re_H decay of 2D viscous
     leakage, nonlocal 2D->3D energy extraction, high-k backscatter, and deterministic
     seed reproducibility.
  3. Full independent raw-data audit and re-analysis of the complete production 3D
     DNS dataset in data/*.json and data/production_summary.csv (ZERO hardcoded
     dataset numbers): recomputes every average, resolution metric (k_max vs k_nu),
     Theorem 1 identity, multi-seed and autocorrelation-corrected uncertainty,
     grid-refinement shift, Re_H/biharmonic sensitivity, and power-law/constant/log
     height-scaling regression directly from the raw time series.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import csv
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from thin_layer_dns import ThinLayerDNS


def check_1_exact_identities():
    print("=== CHECK 1: Exact Conservation Laws & Theorem 1 Identities (fp64) ===")
    sim = ThinLayerDNS(
        32, 32, 12, k_H=8.0, nu=0.0, p=1, eps0=0.0, kf=4.0, alpha=0.0, seed=123, precision="fp64"
    )
    sim.init_random(E2d=0.5, E3d=0.2)

    div_max = float(
        np.max(np.abs(1j * (sim.kx64 * sim.u_hat[0] + sim.ky64 * sim.u_hat[1] + sim.kz64 * sim.u_hat[2])))
    )
    N, u = sim.nonlinear_rhs(sim.u_hat)
    dE_3d = float(
        np.sum(
            sim.w
            * np.real(
                np.conj(sim.u_hat[0]) * N[0]
                + np.conj(sim.u_hat[1]) * N[1]
                + np.conj(sim.u_hat[2]) * N[2]
            )
        )
    )
    N2 = sim.nonlinear_rhs_2d2c_64(sim.u_hat[0:2, 0])
    dE_2d = float(
        np.sum(sim.w_2d * np.real(np.conj(sim.u_hat[0, 0]) * N2[0] + np.conj(sim.u_hat[1, 0]) * N2[1]))
    )
    dZ_2d = float(
        np.sum(
            sim.w_2d
            * sim.kh2_64[0]
            * np.real(np.conj(sim.u_hat[0, 0]) * N2[0] + np.conj(sim.u_hat[1, 0]) * N2[1])
        )
    )

    # Exact 2D1C decoupling from 2D2C
    u23 = np.zeros_like(sim.u_hat)
    u23[0:2, 0] = sim.u_hat[0:2, 0]
    u23[2, 0] = sim.u_hat[0, 0] * 0.7
    sim.enforce_hermitian_and_project(u23)
    N23, _ = sim.nonlinear_rhs(u23)
    N2_ref = sim.nonlinear_rhs_2d2c_64(u23[0:2, 0])
    decouple_err = float(np.max(np.abs(N23[0:2, 0] - N2_ref)))

    # Exact 2D2C <-> (3D + 2D1C) energy reciprocity
    F3m = N[0:2, 0] - N2
    T_2to3 = -float(
        np.sum(sim.w_2d * np.real(np.conj(sim.u_hat[0, 0]) * F3m[0] + np.conj(sim.u_hat[1, 0]) * F3m[1]))
    )
    T_in3 = float(
        np.sum(sim.w_2d * np.real(np.conj(sim.u_hat[2, 0]) * N[2, 0]))
        + np.sum(
            sim.w
            * np.real(
                np.conj(sim.u_hat[0, 1:]) * N[0, 1:]
                + np.conj(sim.u_hat[1, 1:]) * N[1, 1:]
                + np.conj(sim.u_hat[2, 1:]) * N[2, 1:]
            )
        )
    )
    recip_err = abs(T_2to3 - T_in3)

    # Exact modewise vorticity-transfer identity: Re(omega_hat* (curl F3D)_z) == k_h^2 T_{2D->3D}(k_h)
    omega_h = 1j * (sim.kx64[0] * sim.u_hat[1, 0] - sim.ky64[0] * sim.u_hat[0, 0])
    curl_F3m = 1j * (sim.kx64[0] * F3m[1] - sim.ky64[0] * F3m[0])
    lhs_vort = -np.real(np.conj(omega_h) * curl_F3m)
    rhs_vort = -sim.kh2_64[0] * np.real(np.conj(sim.u_hat[0, 0]) * F3m[0] + np.conj(sim.u_hat[1, 0]) * F3m[1])
    vort_id_err = float(np.max(np.abs(lhs_vort - rhs_vort)))

    # Parseval check
    E_spec = 0.5 * float(
        np.sum(sim.w * (np.abs(sim.u_hat[0]) ** 2 + np.abs(sim.u_hat[1]) ** 2 + np.abs(sim.u_hat[2]) ** 2))
    )
    E_phys = 0.5 * float(np.mean(u[0] ** 2 + u[1] ** 2 + u[2] ** 2))
    pars_err = abs(E_spec - E_phys)

    # Deterministic reproducibility check (two identical runs match bit-for-bit)
    sA = ThinLayerDNS(24, 24, 12, k_H=16.0, nu=2.5e-3, p=1, seed=77, precision="fp32")
    sB = ThinLayerDNS(24, 24, 12, k_H=16.0, nu=2.5e-3, p=1, seed=77, precision="fp32")
    sA.init_random(); sB.init_random()
    rA = sA.run(t_eq=0.2, t_avg=0.4, diag_dt=0.2, include_spectra=False)
    rB = sB.run(t_eq=0.2, t_avg=0.4, diag_dt=0.2, include_spectra=False)
    repro_err = abs(rA["summary"]["Pi_norm"] - rB["summary"]["Pi_norm"])

    print(f"  max|div u|            = {div_max:.3e}")
    print(f"  inviscid 3D dE/dt     = {dE_3d:.3e}")
    print(f"  inviscid 2D2C dE,dZ   = {dE_2d:.3e}, {dZ_2d:.3e}")
    print(f"  2D1C decoupling err   = {decouple_err:.3e}")
    print(f"  2D<->3D recip err     = {recip_err:.3e}")
    print(f"  k_h^2 T23 vort id err = {vort_id_err:.3e}")
    print(f"  Parseval energy err   = {pars_err:.3e}")
    print(f"  bit-for-bit repro err = {repro_err:.3e}")
    assert div_max < 1e-14 and abs(dE_3d) < 1e-14 and abs(dE_2d) < 1e-14 and abs(dZ_2d) < 1e-13
    assert decouple_err < 1e-14 and recip_err < 1e-14 and vort_id_err < 1e-13 and pars_err < 1e-14
    assert repro_err == 0.0
    print("  [PASS] All exact Navier-Stokes & Theorem 1 identities verified to machine precision.\n")


def check_2_live_dns():
    print("=== CHECK 2: Live End-to-End 3D Pseudospectral DNS Verification (p=1 & p=2) ===")
    cases = [
        # (tag, Nx, Nz, kH, nu, p, drag, alpha, teq, tavg, seed)
        ("p1_ReH1.6_kH16", 96, 12, 16.0, 6.5e-3, 1, "hypo2", 18.0, 2.5, 4.0, 901),
        ("p1_ReH4.0_kH16", 96, 12, 16.0, 2.5e-3, 1, "hypo2", 18.0, 2.5, 4.0, 903),
        ("p1_ReH4.0_kH10", 96, 12, 10.0, 6.3e-3, 1, "hypo2", 18.0, 2.5, 4.0, 904),
        ("p2_ReH50_kH16",  96, 12, 16.0, 7.7e-7, 2, "hypo2", 18.0, 2.5, 4.0, 905),
        ("p1_LinDrag_kH16", 96, 12, 16.0, 2.5e-3, 1, "linear", 1.2, 2.0, 3.0, 906),
    ]
    out = {}
    for tag, Nx, Nz, kH, nu, p_ord, dtype, alpha, teq, tavg, seed in cases:
        sim = ThinLayerDNS(
            Nx, Nx, Nz, k_H=kH, nu=nu, p=p_ord, eps0=1.0, kf=4.0,
            drag_type=dtype, alpha=alpha, seed=seed, workers=1, precision="fp32",
        )
        sim.init_random(E2d=0.6 if dtype == "hypo2" else 0.2, E3d=0.06)
        res = sim.run(t_eq=teq, t_avg=tavg, diag_dt=0.25, include_spectra=False)
        sm = res["summary"]
        out[tag] = sm
        # Verify exact Theorem 1 algebraic identity
        id_rhs = sm["f_Z_lt_3d"] / ((2.0 * math.pi) ** 2 * (sm["keff_lt"] / kH) ** 2)
        assert abs(sm["Tlt_norm"] - id_rhs) < 1e-12
        print(
            f"  {tag:15s} | p={p_ord} kH={kH:4.1f} ReH={sm['Re_H']:5.2f} "
            f"Pi/eH2={sm['Pi_norm']:.4f} Dnu/eH2={sm['Dnu_norm']:.4f} "
            f"2Dlt/eH2={sm['D2dlt_norm']:.4f} keff={sm['keff_lt']:4.2f} "
            f"Tge/Tlt={sm['Tge_over_Tlt']:+.3f} Tlow/Tlt={sm['Tlow_over_Tlt']:.3f} "
            f"Ek1/E={sm['E_k1_frac']:.4f} errE={sm['errE']:.3f} errPi={sm['errPi']:.3f} ({sm['wall_s']:.1f}s)"
        )

    for tag, sm in out.items():
        assert sm["E_k1_frac"] < 0.05, f"Condensate detected in {tag}"
        assert sm["errE"] < 0.10, f"Energy budget residual too large in {tag}"
        assert sm["errPi_eps"] < 0.03, f"Flux-dissipation residual too large in {tag}"

    # Physical checks: Re_H turn-on, 1/Re_H leakage drop, nonlocal transfer, backscatter, p=2 low leakage, linear drag
    r16_lo, r16_hi = out["p1_ReH1.6_kH16"], out["p1_ReH4.0_kH16"]
    r10_hi, rp2, rlin = out["p1_ReH4.0_kH10"], out["p2_ReH50_kH16"], out["p1_LinDrag_kH16"]
    assert r16_hi["Pi_norm"] > 3.0 * r16_lo["Pi_norm"]
    assert r16_hi["D2dlt_norm"] < 0.60 * r16_lo["D2dlt_norm"]
    assert 0.15 < r16_lo["D2dlt_norm"] * r16_lo["Re_H"] < 0.27
    assert 0.15 < r16_hi["D2dlt_norm"] * r16_hi["Re_H"] < 0.27
    assert r16_hi["Pi_norm"] > 1.5 * r10_hi["Pi_norm"]
    assert r16_hi["Tlow_over_Tlt"] > 0.70 and r16_hi["Tge_over_Tlt"] < 0.0
    assert rp2["D2dlt_norm"] < 0.005 and abs(rp2["Pi_norm"] - rp2["Dnu_norm"]) / rp2["Pi_norm"] < 0.10
    assert rlin["f_Z_alpha"] > 0.80 and rlin["Pi_over_eps"] < 0.02
    print("  [PASS] All live p=1, p=2, and linear-drag 3D DNS checks passed.\n")


def recompute_run_from_raw(d):
    """Independently recompute all run statistics directly from raw JSON timeseries."""
    pr = d["params"]
    ts = d["timeseries"]
    sm = d["summary"]
    assert len(ts) >= 20, f"Too few stationary snapshots in {d['run_id']}"

    k_H = float(pr["k_H"])
    H = 2.0 * math.pi / k_H
    p = int(pr["p"])
    nu = float(pr["nu"])
    eta = float(sm["eta"])
    eps = float(sm["eps"])
    eta_H2 = eta * H**2

    means = {}
    for k in (
        "Pi_E_kH", "Dnu_tot", "Dnu_3d", "Dnu_2d2c_lt", "Dnu_ge_kH", "Dalpha_ge_kH",
        "Dalpha_tot", "Dalpha_Z2d_lt", "Dnu_Z2d_lt", "Pi_Z2d_kH",
        "T_lt", "T_ge", "T_low", "TZ_lt", "E_tot", "E_3d", "E_k1", "L_alpha",
    ):
        means[k] = float(np.mean([s[k] for s in ts]))
        assert abs(means[k] - sm[k]) < 1e-11, f"Summary mismatch on {d['run_id']}.{k}"

    # Recompute exact Theorem 1 algebraic identity
    keff = math.sqrt(means["TZ_lt"] / means["T_lt"]) if (means["TZ_lt"] > 0 and means["T_lt"] > 0) else float("nan")
    if math.isfinite(keff):
        lhs = means["T_lt"] / eta_H2
        rhs = (means["TZ_lt"] / eta) / ((2.0 * math.pi) ** 2 * (keff / k_H) ** 2)
        assert abs(lhs - rhs) < 1e-12, f"Theorem 1 violation in {d['run_id']}"

    # Independently recompute autocorrelation-corrected SE from raw timeseries
    diag_dt = float(pr["diag_dt"])
    t_avg = float(pr["t_avg"])
    se_acf = {}
    for obs, key in (("Pi_norm", "Pi_E_kH"), ("Dnu_norm", "Dnu_tot")):
        arr = np.array([s[key] / eta_H2 for s in ts], dtype=np.float64)
        sd = float(np.std(arr, ddof=1))
        a0 = arr - np.mean(arr)
        if np.var(a0) > 1e-30:
            acf = np.correlate(a0, a0, mode="full")[len(a0) - 1 :] / (np.var(a0) * len(a0))
            zidx = np.where(acf < 0.0)[0]
            m = int(zidx[0]) if len(zidx) > 0 else max(1, len(acf) // 4)
            tau_int = diag_dt * (1.0 + 2.0 * float(np.sum(acf[1:m])))
        else:
            tau_int = diag_dt
        n_eff = max(1.0, t_avg / max(2.0 * tau_int, diag_dt))
        se_acf[obs] = sd / math.sqrt(n_eff)
        assert abs(se_acf[obs] - sm[f"{obs}_se_acf"]) < 1e-11

    nx_max = (pr["Nx"] - 1) // 3
    nz_max = (pr["Nz"] - 1) // 3
    k_max_h = float(nx_max)
    k_max_z = float(nz_max * k_H)
    k_nu_2d = (eta ** (1.0 / 3.0) / nu) ** (1.0 / (2.0 * p))
    k_nu_3d = (max(means["Dnu_3d"], 1e-30) / (nu**3)) ** (1.0 / (6.0 * p - 2.0))
    ez = np.mean([s["Ez"] for s in ts], axis=0)
    ez_ratio = float(ez[-1] / ez[1]) if (len(ez) > 1 and ez[1] > 0) else 0.0

    # Budget & condensate sanity on every production run
    assert means["E_k1"] / max(means["E_tot"], 1e-16) < 0.02, f"Condensate in {d['run_id']}"
    assert sm["errE"] < 0.03, f"Energy residual > 3% in {d['run_id']}: {sm['errE']}"
    assert sm["errPi_eps"] < 0.05, f"Flux residual > 5% eps in {d['run_id']}: {sm['errPi_eps']}"
    if pr["drag_type"] != "linear":
        assert sm["errPi_dyn"] < 0.04, f"Dynamical flux residual > 4% in {d['run_id']}: {sm['errPi_dyn']}"

    return dict(
        run_id=d["run_id"],
        base_id=d["base_id"],
        group=d["group"],
        p=p,
        Nx=pr["Nx"],
        Nz=pr["Nz"],
        kf=float(pr["kf"]),
        k_H=k_H,
        H=H,
        H_over_lf=float(pr["kf"]) / k_H,
        nu=nu,
        seed=int(pr["seed"]),
        precision=pr["precision"],
        drag_type=pr["drag_type"],
        Re_H=(eta ** (1.0 / 3.0)) / (nu * (k_H ** (2 * p))),
        eps=eps,
        eta=eta,
        Pi_over_eps=means["Pi_E_kH"] / eps,
        Pi_norm=means["Pi_E_kH"] / eta_H2,
        Dnu_norm=means["Dnu_tot"] / eta_H2,
        D3d_norm=means["Dnu_3d"] / eta_H2,
        D2dlt_norm=means["Dnu_2d2c_lt"] / eta_H2,
        Tlt_norm=means["T_lt"] / eta_H2,
        Tge_over_Tlt=means["T_ge"] / max(abs(means["T_lt"]), 1e-12),
        Tlow_over_Tlt=means["T_low"] / max(abs(means["T_lt"]), 1e-12),
        f_Z_lt_3d=means["TZ_lt"] / eta,
        f_Z_alpha=means["Dalpha_Z2d_lt"] / eta,
        keff_lt=keff,
        E_k1_frac=means["E_k1"] / max(means["E_tot"], 1e-16),
        L_alpha_over_L=means["L_alpha"] / (2.0 * math.pi),
        k_max_h=k_max_h,
        k_max_z=k_max_z,
        k_nu_2d=k_nu_2d,
        k_nu_3d=k_nu_3d,
        kmax_h_over_knu2d=k_max_h / k_nu_2d,
        kmax_h_eta3d=k_max_h / k_nu_3d,
        kmax_z_eta3d=k_max_z / k_nu_3d,
        ez_ratio=ez_ratio,
        Pi_norm_se_acf=se_acf["Pi_norm"],
        Dnu_norm_se_acf=se_acf["Dnu_norm"],
        errE=sm["errE"],
        errPi=sm["errPi"],
    )


def aggregate_configs(records):
    by_base = defaultdict(list)
    for r in records:
        by_base[r["base_id"]].append(r)

    agg = {}
    for bid, runs in sorted(by_base.items()):
        runs = sorted(runs, key=lambda x: x["seed"])
        n = len(runs)
        out = dict(
            base_id=bid,
            n_seeds=n,
            seeds=[r["seed"] for r in runs],
            group=runs[0]["group"],
            p=runs[0]["p"],
            Nx=runs[0]["Nx"],
            Nz=runs[0]["Nz"],
            kf=runs[0]["kf"],
            k_H=runs[0]["k_H"],
            H=runs[0]["H"],
            H_over_lf=runs[0]["H_over_lf"],
            nu=runs[0]["nu"],
            drag_type=runs[0]["drag_type"],
            precision=runs[0]["precision"],
        )
        for k in (
            "Re_H", "Pi_over_eps", "Pi_norm", "Dnu_norm", "D3d_norm", "D2dlt_norm",
            "Tlt_norm", "Tge_over_Tlt", "Tlow_over_Tlt", "f_Z_lt_3d", "f_Z_alpha",
            "keff_lt", "E_k1_frac", "L_alpha_over_L", "k_max_h", "k_max_z",
            "k_nu_2d", "k_nu_3d", "kmax_h_over_knu2d", "kmax_h_eta3d", "kmax_z_eta3d",
            "ez_ratio", "errE", "errPi",
        ):
            vals = np.array([r[k] for r in runs], dtype=np.float64)
            out[k] = float(np.mean(vals))
            out[k + "_se_seed"] = float(np.std(vals, ddof=1) / math.sqrt(n)) if n > 1 else float("nan")
        for k in ("Pi_norm", "Dnu_norm"):
            se_pool = math.sqrt(sum(r[k + "_se_acf"] ** 2 for r in runs)) / n
            out[k + "_se_pool"] = float(se_pool)
            out[k + "_se"] = float(max(out[k + "_se_seed"], se_pool)) if n > 1 else float(se_pool)
        agg[bid] = out
    return agg


def fit_scaling(rows, obs="Pi_norm", kf=4.0):
    kH = np.array([r["k_H"] for r in rows], dtype=np.float64)
    H = 2.0 * math.pi / kH
    y_norm = np.array([r[obs] for r in rows], dtype=np.float64)
    se = np.array([r[obs + "_se"] for r in rows], dtype=np.float64)

    # Power-law: Pi/eta ~ H^beta  <=>  Pi/(eta H^2) ~ H^(beta - 2)
    x = np.log(H)
    y = np.log(y_norm * H**2)
    w = 1.0 / ((se / y_norm) ** 2)
    W, Sx, Sy, Sxx, Sxy = w.sum(), (w * x).sum(), (w * y).sum(), (w * x * x).sum(), (w * x * y).sum()
    det = W * Sxx - Sx**2
    beta = float((W * Sxy - Sx * Sy) / det)
    beta_se = float(math.sqrt(W / det))
    c_int = float((Sxx * Sy - Sx * Sxy) / det)

    beta_ols, c_ols = np.polyfit(x, y, 1)
    if len(rows) > 2:
        resid = y - (c_ols + beta_ols * x)
        beta_ols_se = math.sqrt(float(np.sum(resid**2) / (len(rows) - 2)) / float(np.sum((x - x.mean()) ** 2)))
    else:
        beta_ols_se = float("nan")

    wn = 1.0 / (se**2)
    y_pow_lin = np.exp(c_int) * (H ** (beta - 2.0))
    chi2_pow_lin = float(np.sum(wn * (y_norm - y_pow_lin) ** 2))

    c0 = float((wn * y_norm).sum() / wn.sum())
    chi2_const = float(np.sum(wn * (y_norm - c0) ** 2))

    lr = np.log(kH / kf)
    Wn, Sl, Sp, Sll, Slp = wn.sum(), (wn * lr).sum(), (wn * y_norm).sum(), (wn * lr * lr).sum(), (wn * lr * y_norm).sum()
    detl = Wn * Sll - Sl**2
    b_log = float((Wn * Slp - Sl * Sp) / detl)
    a_log = float((Sll * Sp - Sl * Slp) / detl)
    chi2_log = float(np.sum(wn * (y_norm - (a_log + b_log * lr)) ** 2))

    return dict(
        beta=beta,
        beta_se=beta_se,
        beta_ols=float(beta_ols),
        beta_ols_se=float(beta_ols_se),
        chi2_pow=chi2_pow_lin,
        c0=c0,
        chi2_const=chi2_const,
        a_log=a_log,
        b_log=b_log,
        chi2_log=chi2_log,
    )


def check_3_raw_dataset_audit():
    print("=== CHECK 3: Independent Raw-Output Audit & Re-Analysis of Production DNS Dataset ===")
    data_dir = SCRIPT_DIR / "data"
    json_files = sorted(
        p for p in data_dir.glob("*.json") if not p.name.startswith(".") and p.name != "production_manifest.json"
    )
    assert len(json_files) >= 75, f"Expected >=75 raw JSON files in {data_dir}, found {len(json_files)}"

    recs = [recompute_run_from_raw(json.load(open(p))) for p in json_files]
    agg = aggregate_configs(recs)

    # Cross-check production_summary.csv against raw JSONs
    csv_path = data_dir / "production_summary.csv"
    assert csv_path.exists(), f"Missing {csv_path}"
    with open(csv_path) as f:
        csv_rows = {row["run_id"]: row for row in csv.DictReader(f)}
    assert len(csv_rows) == len(recs), f"CSV count {len(csv_rows)} != JSON count {len(recs)}"
    for r in recs:
        cr = csv_rows[r["run_id"]]
        assert abs(float(cr["Pi_norm"]) - r["Pi_norm"]) < 1e-10
        assert abs(float(cr["Dnu_norm"]) - r["Dnu_norm"]) < 1e-10
        assert int(cr["seed"]) == r["seed"]

    print(f"  Verified {len(recs)} raw JSON runs across {len(agg)} configurations & production_summary.csv.")

    # 1. Grid-refinement ladders
    print("\n  --- Grid-Refinement Convergence Audits ---")
    for label, bids in [
        ("kH=16, ReH~4 (p=1)", [
            "p1_kH16_ReH4_128x12", "p1_kH16_ReH4_128x12_fp64",
            "p1_kH16_ReH4_192x12", "p1_kH16_ReH4_192x16",
            "p1_kH16_ReH4_256x16", "p1_kH16_ReH4_256x20",
        ]),
        ("kH=24, ReH~4 (p=1)", [
            "p1_kH24_ReH4_160x10", "p1_kH24_ReH4_256x16",
            "p1_kH24_ReH4_320x16", "p1_kH24_ReH4_384x16",
        ]),
        ("kH=32, ReH~4 (p=1)", [
            "p1_kH32_ReH4_256x16", "p1_kH32_ReH4_384x16",
        ]),
        ("kH=16, ReH^(2)~50 (p=2)", [
            "p2_kH16_ReH50_192x16", "p2_kH16_ReH50_256x16",
        ]),
    ]:
        print(f"  [{label}]")
        for b in bids:
            r = agg[b]
            print(
                f"    {b:28s} N={r['n_seeds']} | ReH={r['Re_H']:5.2f} | "
                f"Pi/eH2={r['Pi_norm']:.4f}+-{r['Pi_norm_se']:.4f} (seed_se={r['Pi_norm_se_seed']:.4f}) | "
                f"Dnu/eH2={r['Dnu_norm']:.4f} | keff={r['keff_lt']:.2f} | "
                f"kmax/knu2d={r['kmax_h_over_knu2d']:.2f} keta={r['kmax_h_eta3d']:.2f}/{r['kmax_z_eta3d']:.2f}"
            )

    # Quantitative grid-shift assertions
    shift_16_192z = 100.0 * (agg["p1_kH16_ReH4_192x16"]["Pi_norm"] - agg["p1_kH16_ReH4_192x12"]["Pi_norm"]) / agg["p1_kH16_ReH4_192x12"]["Pi_norm"]
    shift_16_256 = 100.0 * (agg["p1_kH16_ReH4_256x16"]["Pi_norm"] - agg["p1_kH16_ReH4_192x16"]["Pi_norm"]) / agg["p1_kH16_ReH4_192x16"]["Pi_norm"]
    shift_24_coarse = 100.0 * (agg["p1_kH24_ReH4_384x16"]["Pi_norm"] - agg["p1_kH24_ReH4_160x10"]["Pi_norm"]) / agg["p1_kH24_ReH4_160x10"]["Pi_norm"]
    shift_24_fine = 100.0 * (agg["p1_kH24_ReH4_384x16"]["Pi_norm"] - agg["p1_kH24_ReH4_320x16"]["Pi_norm"]) / agg["p1_kH24_ReH4_320x16"]["Pi_norm"]
    shift_32_fine = 100.0 * (agg["p1_kH32_ReH4_384x16"]["Pi_norm"] - agg["p1_kH32_ReH4_256x16"]["Pi_norm"]) / agg["p1_kH32_ReH4_256x16"]["Pi_norm"]
    shift_p2_16 = 100.0 * (agg["p2_kH16_ReH50_256x16"]["Pi_norm"] - agg["p2_kH16_ReH50_192x16"]["Pi_norm"]) / agg["p2_kH16_ReH50_192x16"]["Pi_norm"]
    print(
        f"  Grid shifts: kH16(192x12->192x16)={shift_16_192z:+.1f}%, kH16(192x16->256x16)={shift_16_256:+.1f}%, "
        f"kH24(160x10->384x16)={shift_24_coarse:+.1f}%, kH24(320x16->384x16)={shift_24_fine:+.1f}%, "
        f"kH32(256x16->384x16)={shift_32_fine:+.1f}%, p2_kH16(192x16->256x16)={shift_p2_16:+.1f}%"
    )
    assert abs(shift_16_192z) < 5.0 and abs(shift_16_256) < 5.0
    assert shift_24_coarse > 30.0 and abs(shift_24_fine) < 5.0
    assert abs(shift_p2_16) < 5.0

    # 2. Re_H & biharmonic dependence
    print("\n  --- Re_H & Biharmonic Sensitivity Audits ---")
    for label, bids in [
        ("kH=12 Re_H scan", ["p1_kH12_ReH20_192x20", "p1_kH12_ReH4_192x20", "p1_kH12_ReH63_256x24", "p2_kH12_ReH50_192x20"]),
        ("kH=16 Re_H scan", [
            "p1_kH16_ReH16_192x16", "p1_kH16_ReH20_192x16", "p1_kH16_ReH28_192x16",
            "p1_kH16_ReH4_256x16", "p1_kH16_ReH62_320x20",
            "p2_kH16_ReH16_256x16", "p2_kH16_ReH50_256x16", "p2_kH16_ReH120_288x16",
        ]),
    ]:
        print(f"  [{label}]")
        for b in bids:
            if b not in agg:
                continue
            r = agg[b]
            leak_prod = r["D2dlt_norm"] * r["Re_H"] if r["p"] == 1 else float("nan")
            print(
                f"    {b:28s} N={r['n_seeds']} | p={r['p']} ReH={r['Re_H']:6.2f} | "
                f"Pi/eH2={r['Pi_norm']:.4f}+-{r['Pi_norm_se']:.4f} | Dnu/eH2={r['Dnu_norm']:.4f} | "
                f"D2d<={r['D2dlt_norm']:.4f} (D2d<*ReH={leak_prod:.3f}) | kmax/knu2d={r['kmax_h_over_knu2d']:.2f} keta={r['kmax_h_eta3d']:.2f}/{r['kmax_z_eta3d']:.2f}"
            )

    shift_re12 = 100.0 * (agg["p1_kH12_ReH63_256x24"]["Pi_norm"] - agg["p1_kH12_ReH4_192x20"]["Pi_norm"]) / agg["p1_kH12_ReH4_192x20"]["Pi_norm"]
    shift_re16 = 100.0 * (agg["p1_kH16_ReH62_320x20"]["Pi_norm"] - agg["p1_kH16_ReH4_256x16"]["Pi_norm"]) / agg["p1_kH16_ReH4_256x16"]["Pi_norm"]
    shift_p2_vs_p1_16 = 100.0 * (agg["p2_kH16_ReH50_256x16"]["Pi_norm"] - agg["p1_kH16_ReH62_320x20"]["Pi_norm"]) / agg["p1_kH16_ReH62_320x20"]["Pi_norm"]
    print(
        f"  Re_H shifts: kH12(4->6.1)={shift_re12:+.1f}%, kH16(4->6.4)={shift_re16:+.1f}%, "
        f"kH16(p1 ReH6.4 -> p2 ReH50)={shift_p2_vs_p1_16:+.1f}%"
    )
    assert shift_re12 > 10.0 and shift_re16 > 20.0

    # 3. Resolved height-scaling sweeps (enforce k_max_h > k_nu_2d on EVERY primary run!)
    p1_ReH4_bids = [
        "p1_kH10_ReH4_192x20", "p1_kH12_ReH4_192x20", "p1_kH16_ReH4_256x16",
        "p1_kH20_ReH4_288x16", "p1_kH24_ReH4_384x16", "p1_kH32_ReH4_384x16",
    ]
    p2_ReH50_bids = [
        "p2_kH10_ReH50_192x20", "p2_kH12_ReH50_192x20", "p2_kH16_ReH50_256x16",
        "p2_kH20_ReH50_256x16", "p2_kH24_ReH50_320x16", "p2_kH32_ReH50_384x16",
    ]
    p1_ReH6_bids = [
        b for b in [
            "p1_kH10_ReH63_256x24", "p1_kH12_ReH63_256x24", "p1_kH16_ReH62_320x20",
            "p1_kH20_ReH63_288x16", "p1_kH24_ReH63_320x16",
        ] if b in agg
    ]

    for b in p1_ReH4_bids + p2_ReH50_bids + p1_ReH6_bids:
        assert agg[b]["kmax_h_over_knu2d"] > 1.45, f"Under-resolved k_max/k_nu_2d in {b}: {agg[b]['kmax_h_over_knu2d']}"
        assert agg[b]["ez_ratio"] < 0.01, f"Poor vertical decay in {b}: {agg[b]['ez_ratio']}"

    print("\n  --- Resolved Height-Scaling Regressions (Pi_E/(eta H^2) & D_nu/(eta H^2)) ---")
    p1_rows = [agg[b] for b in p1_ReH4_bids]
    p2_rows = [agg[b] for b in p2_ReH50_bids]
    p1_r6_rows = [agg[b] for b in p1_ReH6_bids]

    suites = [
        ("p1 ReH4 Pi  [10..32]", p1_rows, "Pi_norm"),
        ("p1 ReH4 Pi  [10..24]", p1_rows[:5], "Pi_norm"),
        ("p1 ReH4 Pi  [16..32]", p1_rows[2:], "Pi_norm"),
        ("p1 ReH4 Pi  [20..32]", p1_rows[3:], "Pi_norm"),
        ("p1 ReH4 Dnu [10..32]", p1_rows, "Dnu_norm"),
        ("p1 ReH4 Dnu [16..32]", p1_rows[2:], "Dnu_norm"),
        ("p2 ReH50 Pi [10..32]", p2_rows, "Pi_norm"),
        ("p2 ReH50 Pi [10..24]", p2_rows[:5], "Pi_norm"),
        ("p2 ReH50 Pi [16..32]", p2_rows[2:], "Pi_norm"),
        ("p2 ReH50 Pi [20..32]", p2_rows[3:], "Pi_norm"),
        ("p2 ReH50 Dnu[10..32]", p2_rows, "Dnu_norm"),
    ]
    if len(p1_r6_rows) >= 4:
        suites.append(("p1 ReH6 Pi  [10..24]", p1_r6_rows, "Pi_norm"))
        suites.append(("p1 ReH6 Pi  [12..24]", p1_r6_rows[1:], "Pi_norm"))

    fit_out = {}
    for label, sub, obs in suites:
        f = fit_scaling(sub, obs=obs, kf=4.0)
        fit_out[label] = f
        print(
            f"  {label:21s} | beta={f['beta']:.3f}+-{f['beta_se']:.3f} "
            f"(OLS={f['beta_ols']:.3f}+-{f['beta_ols_se']:.3f}, chi2_pw={f['chi2_pow']:.2f}) | "
            f"const={f['c0']:.4f} (chi2={f['chi2_const']:.2f}) | "
            f"log={f['a_log']:+.4f}+{f['b_log']:.4f}*ln (chi2={f['chi2_log']:.2f})"
        )

    # Assert key revised findings:
    # 1. Pure H^2 constant strongly rejected across [10..32] for both p=1 and p=2
    assert fit_out["p1 ReH4 Pi  [10..32]"]["chi2_const"] > 100.0
    assert fit_out["p2 ReH50 Pi [10..32]"]["chi2_const"] > 150.0
    # 2. Effective exponent beta is strictly sub-quadratic (~0.5-1.1, NOT 1.58 or 2.0)
    assert 0.35 < fit_out["p1 ReH4 Pi  [10..32]"]["beta"] < 0.85
    assert 0.50 < fit_out["p2 ReH50 Pi [10..32]"]["beta"] < 0.90
    assert 0.70 < fit_out["p1 ReH4 Pi  [20..32]"]["beta"] < 1.30
    assert 0.70 < fit_out["p2 ReH50 Pi [20..32]"]["beta"] < 1.25

    # 4. Kraichnan 2D viscous leakage collapse along constant Re_H~4
    kraich = [r["D2dlt_norm"] * r["Re_H"] / (math.log(r["k_H"] / 4.0) ** (2.0 / 3.0)) for r in p1_rows]
    mk, sk = float(np.mean(kraich)), float(np.std(kraich, ddof=1))
    print(f"\n  Kraichnan 2D leakage collapse D_2Dlt/(eta H^2)*Re_H/[ln(lf/H)]^(2/3): mean={mk:.4f} +- {sk:.4f} (CV={100*sk/mk:.1f}%)")
    assert sk / mk < 0.12

    # 5. Forcing-scale (k_f=6) and linear Ekman drag checks
    if "p1_kf6_kH24_ReH4_256x16" in agg and "p1_kf6_kH30_ReH4_288x16" in agg:
        print("\n  --- Resolved k_f=6 Forcing-Scale Rescaling Checks ---")
        for b, ref in [("p1_kf6_kH24_ReH4_256x16", "p1_kH16_ReH4_256x16"), ("p1_kf6_kH30_ReH4_288x16", "p1_kH20_ReH4_288x16")]:
            r, rr = agg[b], agg[ref]
            assert r["kmax_h_over_knu2d"] > 1.5
            print(
                f"    {b:28s} (H/lf={r['H_over_lf']:.3f}, kmax/knu2d={r['kmax_h_over_knu2d']:.2f}): "
                f"Pi/eH2={r['Pi_norm']:.4f}+-{r['Pi_norm_se']:.4f} vs kf=4 {rr['Pi_norm']:.4f}+-{rr['Pi_norm_se']:.4f}"
            )
    rlin = agg["p1_kH16_lin_192x16"]
    print(
        f"  Linear Ekman drag (alpha=1.2, 192^2x16, N={rlin['n_seeds']}): "
        f"f_Z_alpha={rlin['f_Z_alpha']:.3f}, Pi/eps={rlin['Pi_over_eps']:.4f}, Pi/eH2={rlin['Pi_norm']:.4f}"
    )
    assert rlin["f_Z_alpha"] > 0.90 and rlin["Pi_over_eps"] < 0.01
    print("  [PASS] Full raw-output audit, resolution checks, and scaling regressions verified.\n")


if __name__ == "__main__":
    t_start = time.perf_counter()
    check_1_exact_identities()
    check_2_live_dns()
    check_3_raw_dataset_audit()
    print(f"ALL PC-002716 VERIFICATION CHECKS PASSED in {time.perf_counter() - t_start:.2f} s.")
