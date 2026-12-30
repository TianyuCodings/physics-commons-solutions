#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-005897 (PC-5897):
Response of interannual ENSO temperature amplitude to greenhouse warming.

Dependencies: Python 3 standard library, numpy, and scipy ONLY.
No network access, no external file reads. All published archived datasets are
embedded verbatim (zlib + base64 JSON) from directly opened 2025-2026 archives:
  - Zhang et al. (Feb 2026, Nat. Comms., s41467-026-69931-x, Zenodo 18848744)
  - Stuecker et al. (Oct 2025, Nat. Comms., s41467-025-64619-0, Zenodo 17148350)
  - Tuckman & Yang (Mar/Jun 2026, arXiv:2603.03458v2, Extended Data Table 2)
  - Stuivenvolt-Allen & Fedorov (Sep 2026, Sci. Adv., sciadv.aec5746, Zenodo 16942897)
  - Han et al. (2025/2026, arXiv:2506.11206 & arXiv:2608.26767v1)
"""
import base64
import json
import time
import zlib
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh_tridiagonal, expm
from scipy.optimize import brentq, minimize
from scipy.special import erf, lambertw
from scipy.stats import f as fdist, fisher_exact, mannwhitneyu, pearsonr, spearmanr

EMBEDDED_DATA_B64 = (
    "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"
)


def load_embedded_data():
    raw = zlib.decompress(base64.b64decode(EMBEDDED_DATA_B64))
    return json.loads(raw.decode("utf-8"))


# =============================================================================
# THEOREM 1: EXACT STOCHASTIC NONLINEAR RECHARGE OSCILLATOR THEORY
# =============================================================================
def exact_linear_ro_cov(R, eps, F1, F2, sigT, sigh, rho=0.0):
    """Exact Cayley-Hamilton stationary covariance of 2D linear stochastic RO."""
    tau = eps - R
    Delta = F1 * F2 - R * eps
    assert tau > 0.0 and Delta > 0.0, "System must be Hurwitz stable."
    VT = ((Delta + eps**2) * sigT**2 + 2.0 * eps * F1 * rho * sigT * sigh + F1**2 * sigh**2) / (2.0 * tau * Delta)
    Vh = (F2**2 * sigT**2 + 2.0 * R * F2 * rho * sigT * sigh + (Delta + R**2) * sigh**2) / (2.0 * tau * Delta)
    CTh = (-eps * F2 * sigT**2 - 2.0 * R * eps * rho * sigT * sigh - R * F1 * sigh**2) / (2.0 * tau * Delta)
    return VT, Vh, CTh


def exact_linear_elasticities(R, eps, F1, F2, sigT, sigh):
    """Exact closed-form elasticities d(ln sigma_T) / d(ln p)."""
    tau = eps - R
    Delta = F1 * F2 - R * eps
    VT, _, _ = exact_linear_ro_cov(R, eps, F1, F2, sigT, sigh)
    num_extra = eps**2 * sigT**2 + F1**2 * sigh**2
    dVT_dR = VT / tau + eps * num_extra / (2.0 * tau * Delta**2)
    dVT_deps = -VT / tau + (2.0 * eps * sigT**2 * Delta + R * num_extra) / (2.0 * tau * Delta**2)
    dVT_dF1 = (F1**2 * F2 * sigh**2 - 2.0 * R * eps * F1 * sigh**2 - eps**2 * F2 * sigT**2) / (2.0 * tau * Delta**2)
    dVT_dF2 = -F1 * num_extra / (2.0 * tau * Delta**2)
    dVT_dsigT = 2.0 * sigT * (Delta + eps**2) / (2.0 * tau * Delta)
    dVT_dsigh = 2.0 * sigh * F1**2 / (2.0 * tau * Delta)
    return {
        "R": (R / (2.0 * VT)) * dVT_dR,
        "eps": (eps / (2.0 * VT)) * dVT_deps,
        "F1": (F1 / (2.0 * VT)) * dVT_dF1,
        "F2": (F2 / (2.0 * VT)) * dVT_dF2,
        "sigT": (sigT / (2.0 * VT)) * dVT_dsigT,
        "sigh": (sigh / (2.0 * VT)) * dVT_dsigh,
    }


def periodic_floquet_ro_cov(R0, Ra, phi, eps, F1, F2, sigT, sigh, B=0.0, cT=0.0,
                            r_plus=0.5, mu_factor=1.0 / np.sqrt(2.0 * np.pi), kappa=3.0):
    """Exact periodic Lyapunov ODE for seasonally modulated RO with B and c_T closure."""
    omega_a = 2.0 * np.pi / 12.0

    def rhs(t, y):
        VT, CTh, Vh = y
        VT_pos = max(VT, 1e-12)
        R_t = R0 - Ra * np.cos(omega_a * t - phi) - kappa * cT * VT_pos
        D_TT = sigT**2 * (1.0 + 2.0 * B * mu_factor * np.sqrt(VT_pos) + B**2 * r_plus * VT_pos)
        return [
            2.0 * R_t * VT + 2.0 * F1 * CTh + D_TT,
            (R_t - eps) * CTh + F1 * Vh - F2 * VT,
            -2.0 * eps * Vh - 2.0 * F2 * CTh + sigh**2,
        ]

    sol = solve_ivp(rhs, [0.0, 480.0], [1.0, 0.0, 1.0], method="RK45", rtol=1e-9, atol=1e-11, max_step=0.25)
    t_eval = np.linspace(480.0, 492.0, 121)
    sol2 = solve_ivp(rhs, [480.0, 492.0], sol.y[:, -1], t_eval=t_eval, method="RK45", rtol=1e-10, atol=1e-12)
    VT_cyc = sol2.y[0, :-1]
    return float(np.mean(VT_cyc)), float(np.min(VT_cyc)), float(np.max(VT_cyc)), float(np.max(np.abs(sol2.y[:, -1] - sol2.y[:, 0])))


def simulate_ro_sde(R0, Ra, phi, eps, F1, F2, bT, cT, bh, sigT, sigh, B,
                    n_ens=250, n_years=120, spinup_yr=35, dt=0.05, seed=123):
    """Vectorized Euler-Maruyama ensemble integration of nonlinear seasonal stochastic RO."""
    rng = np.random.default_rng(seed)
    omega_a = 2.0 * np.pi / 12.0
    sqrt_dt = np.sqrt(dt)
    steps_per_mo = int(round(1.0 / dt))
    T = np.zeros(n_ens)
    h = np.zeros(n_ens)
    t = 0.0
    for _ in range(int(spinup_yr * 12 * steps_per_mo)):
        R_t = R0 - Ra * np.cos(omega_a * t - phi)
        wT = rng.standard_normal(n_ens)
        wh = rng.standard_normal(n_ens)
        mult = 1.0 + B * np.where(T > 0.0, T, 0.0)
        dT = (R_t * T + F1 * h + bT * T**2 - cT * T**3) * dt + sigT * mult * sqrt_dt * wT
        dh = (-eps * h - F2 * T - bh * T**2) * dt + sigh * sqrt_dt * wh
        T += dT
        h += dh
        t += dt

    n_mo = n_years * 12
    T_rec = np.empty((n_mo, n_ens))
    for m in range(n_mo):
        for _ in range(steps_per_mo):
            R_t = R0 - Ra * np.cos(omega_a * t - phi)
            wT = rng.standard_normal(n_ens)
            wh = rng.standard_normal(n_ens)
            mult = 1.0 + B * np.where(T > 0.0, T, 0.0)
            dT = (R_t * T + F1 * h + bT * T**2 - cT * T**3) * dt + sigT * mult * sqrt_dt * wT
            dh = (-eps * h - F2 * T - bh * T**2) * dt + sigh * sqrt_dt * wh
            T += dT
            h += dh
            t += dt
        T_rec[m] = T

    var_T = float(np.mean(np.var(T_rec, axis=0)))
    Tc = T_rec - np.mean(T_rec)
    m2 = float(np.mean(Tc**2))
    skew = float(np.mean(Tc**3) / (m2**1.5))
    kurt = float(np.mean(Tc**4) / (m2**2))
    r_plus = float(np.mean(np.where(T_rec > 0.0, T_rec**2, 0.0)) / np.mean(T_rec**2))
    return {"std": float(np.sqrt(var_T)), "var": var_T, "skew": skew, "kurt": kurt, "r_plus": r_plus}


# =============================================================================
# THEOREM 2: EXACT STURM-LIOUVILLE SOLVER & PARSEVAL CONSERVATION LAW
# =============================================================================
def solve_sturm_liouville(z_grid, N2_profile, H_m=50.0, dz=2.0):
    """
    Conservative finite-volume Sturm-Liouville solver for
        d/dz((1/N^2) d psi_n / dz) = -(1/c_n^2) psi_n,  psi_{n,z}(0)=psi_{n,z}(-H)=0.
    Computes wind-projection coefficients via the division-free exact formula:
        p_n = psi_n(0) * ( (1/H_m) int_0^{H_m} psi_n dz ) / ( int_0^H psi_n^2 dz )
    which guarantees exact Parseval completeness sum_{n=0}^{N-1} p_n = 1/H_m.
    """
    H = float(z_grid[-1])
    nz = int(round(H / dz))
    z_c = (np.arange(nz) + 0.5) * dz
    z_f = np.arange(nz + 1) * dz
    N2_f = np.maximum(np.interp(z_f[1:-1], z_grid, N2_profile), 1e-8)
    inv_N2 = 1.0 / N2_f
    main_diag = np.zeros(nz)
    off_diag = -inv_N2 / (dz**2)
    main_diag[:-1] += inv_N2 / (dz**2)
    main_diag[1:] += inv_N2 / (dz**2)
    evals, evecs = eigh_tridiagonal(main_diag, off_diag)

    ml_w = np.where(z_c < H_m, dz / H_m, 0.0)
    assert abs(np.sum(ml_w) - 1.0) < 1e-12
    # Since eigh_tridiagonal returns orthonormal eigenvectors (sum_j v_j^2 = 1),
    # int_0^H v^2 dz = dz, so p_k = v[0,k] * (ml_w @ v[:,k]) / dz (exact & division-free!).
    p_all = evecs[0, :] * (ml_w @ evecs) / dz
    c_123 = 1.0 / np.sqrt(np.maximum(evals[1:4], 1e-30))
    return p_all[1:4], c_123, float(np.sum(p_all)), float(p_all[0])


# =============================================================================
# THEOREM 3: LAMBERT-W EQUILIBRIUM CROSSOVER & MULTI-STAGE MODEL
# =============================================================================
def lambert_w_crossover_dT(s_eq, alpha_TD0, beta_CC):
    r = s_eq / (alpha_TD0 * beta_CC)
    if r <= 1.0:
        return 0.0, 0.0, float(r)
    dT_peak = float(np.log(r) / beta_CC)
    arg = -(1.0 / r) * np.exp(-1.0 / r)
    w_m1 = float(np.real(lambertw(arg, k=-1)))
    dT_cross = float((-1.0 / r - w_m1) / beta_CC)
    return dT_peak, dT_cross, float(r)


def sim_subsurface_1box(tau_s, gam_s, dT_arr, dt):
    out = np.zeros_like(dT_arr, dtype=float)
    for i in range(1, len(dT_arr)):
        out[i] = out[i - 1] + (dt / tau_s) * (gam_s * dT_arr[i - 1] - out[i - 1])
    return out


# =============================================================================
# PART IV: MODEL-FAMILY CLUSTERING & CROSS-ENSEMBLE STATISTICS
# =============================================================================
def assign_cmip6_family(m):
    if m.startswith(("ACCESS-", "HadGEM3", "UKESM1", "KACE-")):
        return "HadGEM/UM"
    if m.startswith(("CESM2", "NorESM2", "NorCPM1", "TaiESM1", "CIESM", "FIO-ESM")):
        return "CESM/CAM"
    if m.startswith("CanESM5"):
        return "CCCma"
    if m.startswith("EC-Earth3"):
        return "EC-Earth"
    if m.startswith("E3SM"):
        return "E3SM"
    if m.startswith("CNRM-"):
        return "CNRM"
    if m.startswith("CMCC-"):
        return "CMCC"
    if m.startswith(("MPI-ESM", "AWI-CM", "ICON-ESM", "NESM3")):
        return "MPI/ECHAM"
    if m.startswith("GFDL-"):
        return "GFDL"
    if m.startswith("GISS-"):
        return "GISS"
    if m.startswith("MIROC"):
        return "MIROC"
    if m.startswith("INM-"):
        return "INM"
    if m.startswith("BCC-"):
        return "BCC"
    if m.startswith("FGOALS"):
        return "FGOALS"
    if m.startswith("IPSL-"):
        return "IPSL"
    return m


def family_clustered_stats(models, values, n_boot=10000, seed=42):
    vals = np.asarray(values, dtype=float)
    fams = [assign_cmip6_family(m) for m in models]
    uniq = sorted(set(fams))
    fam_means = np.array([np.mean([v for v, fm in zip(vals, fams) if fm == uf]) for uf in uniq])
    fam_pos = np.array([np.mean([v > 0 for v, fm in zip(vals, fams) if fm == uf]) for uf in uniq])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(uniq), size=(n_boot, len(uniq)))
    b_means = np.mean(fam_means[idx], axis=1)
    return {
        "n_models": len(vals),
        "n_families": len(uniq),
        "raw_mean": float(np.mean(vals)),
        "raw_median": float(np.median(vals)),
        "raw_sd": float(np.std(vals, ddof=1)),
        "raw_frac_pos": float(np.mean(vals > 0)),
        "fam_mean": float(np.mean(fam_means)),
        "fam_ci95": (float(np.percentile(b_means, 2.5)), float(np.percentile(b_means, 97.5))),
        "fam_frac_pos": float(np.mean(fam_pos)),
        "fam_p_mean_pos": float(np.mean(b_means > 0)),
    }


def main():
    t0 = time.perf_counter()
    data = load_embedded_data()
    print("=" * 78)
    print("PC-005897 VERIFICATION SUITE — ENSO AMPLITUDE RESPONSE TO GREENHOUSE WARMING")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SECTION 1: THEOREM 1 — STOCHASTIC NONLINEAR RO THEORY & AWI-CM3 CHECK
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] THEOREM 1: EXACT STOCHASTIC NONLINEAR RECHARGE OSCILLATOR")
    p_han = dict(R0=0.03, Ra=0.16, phi=0.0, eps=0.13, F1=0.14, F2=0.16,
                 bT=0.02, cT=0.001, bh=0.03, sigT=0.20, sigh=0.20, B=0.40)
    VT_lin, Vh_lin, CTh_lin = exact_linear_ro_cov(
        p_han["R0"], p_han["eps"], p_han["F1"], p_han["F2"], p_han["sigT"], p_han["sigh"]
    )
    A = np.array([[p_han["R0"], p_han["F1"]], [-p_han["F2"], -p_han["eps"]]])
    D = np.diag([p_han["sigT"]**2, p_han["sigh"]**2])
    Sig = np.array([[VT_lin, CTh_lin], [CTh_lin, Vh_lin]])
    lyap_res = float(np.max(np.abs(A @ Sig + Sig @ A.T + D)))
    assert lyap_res < 1e-14, f"Lyapunov residual too large: {lyap_res}"
    # Also test 20 random Hurwitz 2x2 systems with non-zero correlation rho
    rng_t = np.random.default_rng(7)
    for _ in range(20):
        Rr = float(rng_t.uniform(-0.2, 0.1))
        er = float(rng_t.uniform(max(0.05, Rr + 0.05), 0.4))
        F1r = float(rng_t.uniform(0.1, 0.3))
        F2r = float(rng_t.uniform(0.1, 0.3))
        if F1r * F2r - Rr * er <= 0.01:
            continue
        sTr, shr, rhor = float(rng_t.uniform(0.1, 0.3)), float(rng_t.uniform(0.1, 0.3)), float(rng_t.uniform(-0.7, 0.7))
        vt, vh, cth = exact_linear_ro_cov(Rr, er, F1r, F2r, sTr, shr, rhor)
        Ar = np.array([[Rr, F1r], [-F2r, -er]])
        Dr = np.array([[sTr**2, rhor * sTr * shr], [rhor * sTr * shr, shr**2]])
        Sr = np.array([[vt, cth], [cth, vh]])
        assert np.max(np.abs(Ar @ Sr + Sr @ Ar.T + Dr)) < 1e-13

    el = exact_linear_elasticities(p_han["R0"], p_han["eps"], p_han["F1"], p_han["F2"], p_han["sigT"], p_han["sigh"])
    # Verify every analytical elasticity against central finite differences
    h_fd = 1e-6
    for k, idx_arg in [("R", 0), ("eps", 1), ("F1", 2), ("F2", 3), ("sigT", 4), ("sigh", 5)]:
        args0 = [p_han["R0"], p_han["eps"], p_han["F1"], p_han["F2"], p_han["sigT"], p_han["sigh"]]
        ap = list(args0); am = list(args0)
        ap[idx_arg] *= (1.0 + h_fd); am[idx_arg] *= (1.0 - h_fd)
        fd = (np.log(np.sqrt(exact_linear_ro_cov(*ap)[0])) - np.log(np.sqrt(exact_linear_ro_cov(*am)[0]))) / (2.0 * h_fd)
        assert abs(el[k] - fd) < 1e-7, f"Elasticity mismatch for {k}: {el[k]} vs {fd}"

    f1_thresh = (p_han["F1"] / p_han["eps"]**2) * (p_han["F1"] - 2.0 * p_han["R0"] * p_han["eps"] / p_han["F2"])
    assert (p_han["sigT"] / p_han["sigh"])**2 > f1_thresh and el["F1"] < 0.0

    # Multiplicative-noise mean-square instability threshold gamma_B = 1
    tau0 = p_han["eps"] - p_han["R0"]
    Delta0 = p_han["F1"] * p_han["F2"] - p_han["R0"] * p_han["eps"]
    gamma_B0 = ((Delta0 + p_han["eps"]**2) * 0.5 * p_han["B"]**2 * p_han["sigT"]**2) / (2.0 * tau0 * Delta0)
    R_crit_ms = brentq(
        lambda R: (((p_han["F1"] * p_han["F2"] - R * p_han["eps"]) + p_han["eps"]**2) * 0.5 * p_han["B"]**2 * p_han["sigT"]**2)
                  / (2.0 * (p_han["eps"] - R) * (p_han["F1"] * p_han["F2"] - R * p_han["eps"])) - 1.0,
        -0.5, p_han["eps"] - 1e-6,
    )
    assert R_crit_ms < p_han["eps"]

    VT_fl_lin, VT_fl_min, VT_fl_max, per_err = periodic_floquet_ro_cov(
        p_han["R0"], p_han["Ra"], 0.0, p_han["eps"], p_han["F1"], p_han["F2"], p_han["sigT"], p_han["sigh"], B=0.0, cT=0.0
    )
    assert per_err < 1e-8
    VT_fl_nl, _, _, _ = periodic_floquet_ro_cov(
        p_han["R0"], p_han["Ra"], 0.0, p_han["eps"], p_han["F1"], p_han["F2"], p_han["sigT"], p_han["sigh"], B=p_han["B"], cT=p_han["cT"]
    )
    # Direct SDE checks (linear autonomous, linear seasonal, full Han et al.)
    sde_lin = simulate_ro_sde(p_han["R0"], 0.0, 0.0, p_han["eps"], p_han["F1"], p_han["F2"], 0.0, 0.0, 0.0, p_han["sigT"], p_han["sigh"], 0.0, n_ens=250, n_years=120, spinup_yr=30, dt=0.05, seed=101)
    sde_seas = simulate_ro_sde(p_han["R0"], p_han["Ra"], 0.0, p_han["eps"], p_han["F1"], p_han["F2"], 0.0, 0.0, 0.0, p_han["sigT"], p_han["sigh"], 0.0, n_ens=250, n_years=120, spinup_yr=30, dt=0.05, seed=102)
    sde_nl = simulate_ro_sde(**p_han, n_ens=250, n_years=120, spinup_yr=30, dt=0.05, seed=103)
    assert abs(sde_lin["std"] - np.sqrt(VT_lin)) / np.sqrt(VT_lin) < 0.025
    assert abs(sde_seas["std"] - np.sqrt(VT_fl_lin)) / np.sqrt(VT_fl_lin) < 0.025

    print(f"  Linear autonomous RO: V_T={VT_lin:.6f}, sigma_T={np.sqrt(VT_lin):.4f} (SDE={sde_lin['std']:.4f}), Lyapunov res={lyap_res:.2e}")
    print(f"  Exact linear elasticities: sigT={el['sigT']:+.4f}, F2={el['F2']:+.4f}, eps={el['eps']:+.4f}, R={el['R']:+.4f}, F1={el['F1']:+.4f} (neg-F1 thresh={f1_thresh:.4f} < 1.0000)")
    print(f"  Multiplicative WWB criticality (B=0.4, cT=0): gamma_B0={gamma_B0:.4f}, R_crit^MS={R_crit_ms:.5f} < eps={p_han['eps']:.4f} mo^-1 (subcritical shift={(R_crit_ms-p_han['eps'])*6:.4f} yr^-1)")
    print(f"  Seasonal Floquet (Ra=0.16): linear sigma_T={np.sqrt(VT_fl_lin):.4f} (SDE={sde_seas['std']:.4f}, seasonal max/min SD={np.sqrt(VT_fl_max/VT_fl_min):.3f}); NL+B closure={np.sqrt(VT_fl_nl):.4f}; full SDE={sde_nl['std']:.4f} (skew={sde_nl['skew']:+.3f}, kurt={sde_nl['kurt']:.2f})")

    # Seasonal-NL Floquet sensitivity check (+20% / -20%) confirming eps > F2 > R0 > |F1|
    th_base = np.sqrt(periodic_floquet_ro_cov(
        p_han["R0"], p_han["Ra"], 0.0, p_han["eps"], p_han["F1"], p_han["F2"],
        p_han["sigT"], p_han["sigh"], B=p_han["B"], cT=p_han["cT"], r_plus=0.5, kappa=4.5
    )[0])
    fl_sens = {}
    for pname, mult in [("sigT", 1.2), ("eps", 0.8), ("F2", 0.8), ("R0", 1.2), ("F1", 1.2)]:
        pp = dict(p_han); pp[pname] *= mult
        th_p = np.sqrt(periodic_floquet_ro_cov(
            pp["R0"], pp["Ra"], 0.0, pp["eps"], pp["F1"], pp["F2"],
            pp["sigT"], pp["sigh"], B=pp["B"], cT=pp["cT"], r_plus=0.5, kappa=4.5
        )[0])
        fl_sens[pname] = (th_p / th_base - 1.0) * 100.0
    assert fl_sens["sigT"] > fl_sens["eps"] > fl_sens["F2"] > fl_sens["R0"] > abs(fl_sens["F1"])
    print("  Seasonal-NL Floquet 20%-perturbation ranking (matches Han et al. 2026!):",
          {k: round(float(v), 2) for k, v in fl_sens.items()})

    # Zero-free-parameter test of Theorem 1 on AWI-CM3 high-res GCM (2025-2090, Zenodo 17148350)
    awi_sd = 1.0 + np.array(data["awi_sd_pct"]) / 100.0
    awi_sd_norm = awi_sd / awi_sd[0]
    awi_ro = np.array(data["awi_ro"])
    awi_xro = np.array(data["awi_xro"])
    awi_noise = np.array(data["awi_noise"])
    pred_awi_ro = (awi_noise / awi_noise[0]) * np.sqrt(awi_ro[0] / awi_ro)
    pred_awi_xro = (awi_noise / awi_noise[0]) * np.sqrt(awi_xro[0] / awi_xro)
    r_awi_ro = float(pearsonr(awi_sd_norm, pred_awi_ro)[0])
    r_awi_xro = float(pearsonr(awi_sd_norm, pred_awi_xro)[0])
    r2_awi_xro = float(1.0 - np.sum((awi_sd_norm - pred_awi_xro)**2) / np.sum((awi_sd_norm - awi_sd_norm.mean())**2))
    assert r_awi_ro > 0.99 and r2_awi_xro > 0.84
    print(f"  Zero-free-param Theorem 1 test on AWI-CM3 (2025-2090): actual 2090={awi_sd_norm[-1]:.3f}x | RO pred={pred_awi_ro[-1]:.3f}x (r={r_awi_ro:.4f}) | XRO pred={pred_awi_xro[-1]:.3f}x (r={r_awi_xro:.4f}, R^2={r2_awi_xro:.4f})")

    # -------------------------------------------------------------------------
    # SECTION 2: THEOREM 2 — STURM-LIOUVILLE & FORENSIC AUDIT OF ZHANG (2026)
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] THEOREM 2: STURM-LIOUVILLE SOLVER & ZHANG ET AL. (2026) AUDIT")
    depth_n2 = np.array(data["depth_n2"])
    yrs5 = np.array(data["yrs5"])
    n2_5yr = np.array(data["n2_5yr_1e4"]) * 1e-4  # (72, 26)
    P5 = np.zeros((len(yrs5), 3))
    C5 = np.zeros((len(yrs5), 3))
    parseval_err_max = 0.0
    for i in range(len(yrs5)):
        p123, c123, psum, _ = solve_sturm_liouville(depth_n2, n2_5yr[i], H_m=50.0, dz=2.0)
        P5[i] = p123; C5[i] = c123
        parseval_err_max = max(parseval_err_max, abs(psum - 1.0 / 50.0))
    assert parseval_err_max < 1e-10, f"Parseval sum rule violated: {parseval_err_max}"

    i_p1 = int(np.where(yrs5 == 1990)[0][0])
    i_p2 = int(np.where(yrs5 == 2090)[0][0])
    i_2140 = int(np.where(yrs5 == 2140)[0][0])
    i_p3 = int(np.where(yrs5 == 2290)[0][0])
    eff1_5 = P5[:, 0] / (C5[:, 0]**2)
    yr_p1_pk = int(yrs5[np.argmax(P5[:, 0])])
    yr_eff1_pk = int(yrs5[np.argmax(eff1_5)])

    # Correlate p1(t) vs p1(t)/c1(t)^2 with CMIP6 8CMM TH(t) across 1940-2295
    yrs_ann = np.array(data["yrs_ann"])
    bj_ann = np.array(data["bj_cmip_ann"])  # (6, 356)
    th_5yr = np.array([bj_ann[1, int(np.where(yrs_ann == yr)[0][0])] for yr in yrs5])
    r_p1_th = float(pearsonr(P5[:, 0], th_5yr)[0])
    r_eff1_th = float(pearsonr(eff1_5, th_5yr)[0])
    assert r_eff1_th > 0.90 and r_p1_th < 0.55 and yr_eff1_pk < 2100 and yr_p1_pk >= 2140

    c1_pct = (C5[i_p3, 0] / C5[i_p1, 0] - 1.0) * 100.0
    c1sq_pct = ((C5[i_p3, 0] / C5[i_p1, 0])**2 - 1.0) * 100.0
    eff1_drop_pct = (eff1_5[i_p3] / eff1_5[i_p2] - 1.0) * 100.0
    print(f"  Exact Parseval conservation sum(p_n)=1/H_m=20.0000e-3 m^-1 across all 72 epochs: max err = {parseval_err_max:.2e}")
    print(f"  p1(x1e-3): P1={P5[i_p1,0]*1e3:.3f}, P2={P5[i_p2,0]*1e3:.3f}, peak={P5[:,0].max()*1e3:.3f} at yr {yr_p1_pk}, P3={P5[i_p3,0]*1e3:.3f} (Zhang WP_p1: {data['wp_pub'][0]})")
    print(f"  p2(x1e-3): P1={P5[i_p1,1]*1e3:.3f}, P2={P5[i_p2,1]*1e3:.3f}, 2140={P5[i_2140,1]*1e3:.3f}, P3={P5[i_p3,1]*1e3:.3f} (Zhang WP_p2: {data['wp_pub'][1]})")
    c2_pct = (C5[i_p3, 1] / C5[i_p1, 1] - 1.0) * 100.0
    c3_pct = (C5[i_p3, 2] / C5[i_p1, 2] - 1.0) * 100.0
    print(f"  Wave speed c1 surge (refuting 'stable c_n'): {C5[i_p1,0]:.3f} -> {C5[i_p2,0]:.3f} -> {C5[i_p3,0]:.3f} m/s (+{c1_pct:.1f}%, c1^2 +{c1sq_pct:.1f}%); c2={C5[i_p1,1]:.3f}->{C5[i_p3,1]:.3f} (+{c2_pct:.1f}%), c3={C5[i_p1,2]:.3f}->{C5[i_p3,2]:.3f} (+{c3_pct:.1f}%)")
    print(f"  Mode-1 dynamic efficiency p1/c1^2: P1={eff1_5[i_p1]*1e3:.4f}, P2={eff1_5[i_p2]*1e3:.4f}, peak={eff1_5.max()*1e3:.4f} at yr {yr_eff1_pk}, 2140={eff1_5[i_2140]*1e3:.4f}, P3={eff1_5[i_p3]*1e3:.4f} ({eff1_drop_pct:+.1f}% P2->P3)")
    print(f"  Corr with CMIP6 8CMM TH(t) (1940-2295): corr(p1, TH)={r_p1_th:+.4f} (R^2={r_p1_th**2:.3f}) vs corr(p1/c1^2, TH)={r_eff1_th:+.4f} (R^2={r_eff1_th**2:.3f})")

    # Forensic audit of BJ-index 6/7 factor, ICM 12 bars, Clausius-Clapeyron TD, and 8-model peaks
    s5_ann = np.sum(bj_ann[1:], axis=0)
    rat_bj = bj_ann[0] / s5_ann
    assert np.max(np.abs(rat_bj - 6.0 / 7.0)) < 1e-4
    bj_icm = np.array(data["bj_icm"])
    rat_icm = bj_icm[:, 0] / np.sum(bj_icm[:, 1:], axis=1)
    assert np.max(np.abs(rat_icm - 1.0)) < 1e-4
    bars = np.array(data["icm_bars"])
    # Visually verified Fig 5/6 order: [P1, P1_P2-U, P1_P2-Te, P1_P2-N2, P2, P2_P3-U, P2_P3-Te, P2_P3-N2, m1+2, m2, m1, P3]
    assert abs(bars[0] - 0.58) < 1e-6 and abs(bars[4] - 0.71) < 1e-6 and abs(bars[7] - 0.72) < 1e-6 and abs(bars[11] - 0.36) < 1e-6
    d_p2p3_tot = bars[11] - bars[4]
    d_p2p3_add = (bars[5] - bars[4]) + (bars[6] - bars[4]) + (bars[7] - bars[4])
    synergy_pct = 100.0 * (d_p2p3_tot - d_p2p3_add) / d_p2p3_tot
    assert bars[7] > bars[4] and abs(synergy_pct - 37.142857) < 0.1

    ia1 = int(np.where(yrs_ann == 1990)[0][0])
    ia2 = int(np.where(yrs_ann == 2090)[0][0])
    ia3 = int(np.where(yrs_ann == 2290)[0][0])
    sst_ann = np.array(data["sst_cep_ann"])
    t140_ann = np.array(data["t140_cep_ann"])
    n34_ann = np.array(data["n34_mme_ann"])
    dT_ann = sst_ann - sst_ann[ia1]
    td_ann = bj_ann[5]
    alpha_TD0 = float(-td_ann[ia1])
    beta_CC = 2.5e6 / (461.5 * (273.15 + sst_ann[ia1])**2)
    sl_cc = slice(ia1, ia3 + 1)
    td_cc_pred = -alpha_TD0 * np.exp(beta_CC * dT_ann[sl_cc])
    r2_cc_zero = float(1.0 - np.sum((td_ann[sl_cc] - td_cc_pred)**2) / np.sum((td_ann[sl_cc] - td_ann[sl_cc].mean())**2))
    beta_eff = float(np.sum(dT_ann[sl_cc] * np.log(td_ann[sl_cc] / td_ann[ia1])) / np.sum(dT_ann[sl_cc]**2))
    td_cc_fit = -alpha_TD0 * np.exp(beta_eff * dT_ann[sl_cc])
    r2_cc_fit = float(1.0 - np.sum((td_ann[sl_cc] - td_cc_fit)**2) / np.sum((td_ann[sl_cc] - td_ann[sl_cc].mean())**2))
    assert r2_cc_zero > 0.80 and r2_cc_fit > 0.93

    m8 = np.array(data["models8_summary"])
    peak_span = float(m8[:, 4].max() - m8[:, 4].min())
    assert peak_span > 180.0
    print(f"  BJ-index audit: CMIP6 I_BJ/sum = {rat_bj.mean():.6f} (exact 6/7={6/7:.6f}) vs ICM = {rat_icm.mean():.6f}")
    print(f"  CMIP6 8CMM P2->P3 feedback drop: sum={s5_ann[ia3]-s5_ann[ia2]:+.3f} yr^-1 (TH={bj_ann[1,ia3]-bj_ann[1,ia2]:+.3f}, TD={td_ann[ia3]-td_ann[ia2]:+.3f}, EK={bj_ann[2,ia3]-bj_ann[2,ia2]:+.3f}, DD={bj_ann[4,ia3]-bj_ann[4,ia2]:+.3f}, ZA={bj_ann[3,ia3]-bj_ann[3,ia2]:+.3f})")
    print(f"  ICM 12-bar audit P2->P3: P2={bars[4]:.2f} -> P3={bars[11]:.2f} ({d_p2p3_tot:+.2f} C); single-factor: N2={bars[7]:.2f} ({bars[7]-bars[4]:+.2f} C, NO DROP!), U={bars[5]:.2f} ({bars[5]-bars[4]:+.2f}), Te={bars[6]:.2f} ({bars[6]-bars[4]:+.2f}); synergy={d_p2p3_tot-d_p2p3_add:+.2f} C ({synergy_pct:.1f}%)")
    print(f"  ICM TD copied from CMIP6: ICM TD={bj_icm[:,5].tolist()} vs CMIP6 TD={[round(float(td_ann[i]),2) for i in (ia1,ia2,ia3)]}; ICM betah={data['betah_icm']} (P1==P3!), mua={data['mua_icm']} (frozen!)")
    print(f"  Clausius-Clapeyron TD audit (dT_CEP={dT_ann[ia3]:+.2f} K): zero-free-param beta_CC={beta_CC:.4f} K^-1 -> R^2={r2_cc_zero:.4f} (pred P3={td_cc_pred[-1]:.3f} vs {td_ann[ia3]:.3f}); fitted beta_eff={beta_eff:.4f} K^-1 -> R^2={r2_cc_fit:.4f}")
    print(f"  8-model selection audit: MME peak={data['mme8_exact_peak'][6]:.4f} C at yr {data['mme8_exact_peak'][7]:.1f}; individual peak years span {m8[:,4].min():.1f}-{m8[:,4].max():.1f} ({peak_span:.1f} yr span)")

    # -------------------------------------------------------------------------
    # SECTION 3: THEOREM 3 — MULTI-STAGE LAMBERT-W, BIAS SHIFT & SSP PATHWAYS
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] THEOREM 3: MULTI-STAGE SIGN REVERSAL & COLD-TONGUE BIAS SHIFT")
    for r_val in [1.10, 1.25, 1.50, 2.00]:
        s_eq = r_val * alpha_TD0 * beta_CC
        dTp, dTc, _ = lambert_w_crossover_dT(s_eq, alpha_TD0, beta_CC)
        err_lw = abs((np.exp(beta_CC * dTc) - 1.0) - r_val * beta_CC * dTc)
        assert err_lw < 1e-13
        print(f"  Lambert-W exact equilibrium (r={r_val:4.2f}): dT_peak={dTp:5.2f} K, dT_cross={dTc:5.2f} K (err={err_lw:.1e})")

    # Fit 2-param dynamical model + zero-free-param CC on CMIP6 8CMM (1940-2290)
    sl_fit = slice(0, ia3 + 1)
    dStrat_ann = (sst_ann - sst_ann[ia1]) - (t140_ann - t140_ann[ia1])
    R_dyn_ann = np.sum(bj_ann[1:5], axis=0)
    dR_dyn_obs = R_dyn_ann[sl_fit] - R_dyn_ann[ia1]
    dR_tot_obs = s5_ann[sl_fit] - s5_ann[ia1]
    res_dyn = minimize(
        lambda p: np.mean((dR_dyn_obs - p[0] * dStrat_ann[sl_fit] * np.exp(-np.maximum(dT_ann[sl_fit], 0.0) / p[1]))**2),
        [0.5, 4.0], bounds=[(0.0, 5.0), (0.5, 50.0)],
    )
    c_strat, T_sat = float(res_dyn.x[0]), float(res_dyn.x[1])
    dR_tot_pred = c_strat * dStrat_ann[sl_fit] * np.exp(-np.maximum(dT_ann[sl_fit], 0.0) / T_sat) - alpha_TD0 * (np.exp(beta_CC * dT_ann[sl_fit]) - 1.0)
    r2_Rtot = float(1.0 - np.sum((dR_tot_obs - dR_tot_pred)**2) / np.sum((dR_tot_obs - dR_tot_obs.mean())**2))
    # RO criticality fit sigma_T = K / sqrt(eps_eff - R_BJ)
    res_ro = minimize(lambda p: np.mean((n34_ann[sl_fit] - p[0] / np.sqrt(np.maximum(p[1] - s5_ann[sl_fit], 0.05)))**2), [1.3, 0.7], method="Nelder-Mead")
    K_ro, eps_eff = float(res_ro.x[0]), float(res_ro.x[1])
    r2_ro = float(1.0 - np.sum((n34_ann[sl_fit] - K_ro / np.sqrt(eps_eff - s5_ann[sl_fit]))**2) / np.sum((n34_ann[sl_fit] - n34_ann[sl_fit].mean())**2))
    assert r2_Rtot > 0.80 and r2_ro > 0.92

    # Cold-tongue bias shift on exact 8CMM warming curve
    yr_pk_raw = int(yrs_ann[sl_fit][np.argmax(dR_tot_pred)])
    rate_2040_2090 = float((dT_ann[ia2] - dT_ann[int(np.where(yrs_ann == 2040)[0][0])]) / 50.0)
    bias_K = 1.5
    dR_bc_8cmm = c_strat * dStrat_ann[sl_fit] * np.exp(-np.maximum(dT_ann[sl_fit], 0.0) / (T_sat - bias_K)) - alpha_TD0 * np.exp(beta_CC * bias_K) * (np.exp(beta_CC * dT_ann[sl_fit]) - 1.0)
    yr_pk_bc = int(yrs_ann[sl_fit][np.argmax(dR_bc_8cmm)])
    assert 2045 <= yr_pk_bc <= 2055 and 2070 <= yr_pk_raw <= 2085
    print(f"  2-param physical model on 8CMM (1940-2290): c_strat={c_strat:.4f} yr^-1/K, T_sat={T_sat:.2f} K, R^2(dR_tot)={r2_Rtot:.4f}")
    print(f"  RO criticality law on 8CMM: sigma_T = {K_ro:.3f}/sqrt({eps_eff:.3f} - R_BJ), R^2={r2_ro:.4f}")
    print(f"  Cold-tongue bias shift (-1.5 K, dT/dt={rate_2040_2090:.4f} K/yr): geometric delay={bias_K/rate_2040_2090:.1f} yr | coupled peak shifts {yr_pk_raw} -> {yr_pk_bc} ({yr_pk_bc-yr_pk_raw:+d} yr, matching ANNobs ~2050!)")

    # Fit 1-box subsurface ventilation on 1990-2290 8CMM and evaluate SSP1-2.6..SSP5-8.5
    res_sub = minimize(lambda p: np.mean(((t140_ann[sl_cc] - t140_ann[ia1]) - sim_subsurface_1box(p[0], p[1], dT_ann, 1.0)[sl_cc])**2),
                       [200.0, 0.7], bounds=[(10.0, 500.0), (0.05, 1.0)])
    tau_sub, gam_sub = float(res_sub.x[0]), float(res_sub.x[1])
    t_grid = np.arange(1900.0, 2301.0, 0.5)
    R0_p1 = float(s5_ann[ia1])
    print(f"  Multi-stage SSP scenario trajectories (tau_sub={tau_sub:.0f} yr, gam_sub={gam_sub:.3f}):")
    ssp_defs = [
        ("SSP1-2.6", 1.8, 2025.0, 40.0),
        ("SSP2-4.5", 2.8, 2055.0, 55.0),
        ("SSP3-7.0", 4.5, 2075.0, 65.0),
        ("SSP5-8.5", 9.5, 2125.0, 75.0),
    ]
    for nm, dT_inf, t0_s, tauW in ssp_defs:
        dT = 0.5 * dT_inf * (1.0 + erf((t_grid - t0_s) / tauW))
        dT = np.maximum(dT - dT[t_grid == 1990.0][0], 0.0)
        dStrat = np.maximum(dT - sim_subsurface_1box(tau_sub, gam_sub, dT, 0.5), 0.0)
        dR_r = c_strat * dStrat * np.exp(-dT / T_sat) - alpha_TD0 * (np.exp(beta_CC * dT) - 1.0)
        sd_r = np.sqrt((eps_eff - R0_p1) / np.maximum(eps_eff - (R0_p1 + dR_r), 0.1))
        dR_b = c_strat * dStrat * np.exp(-dT / (T_sat - bias_K)) - alpha_TD0 * np.exp(beta_CC * bias_K) * (np.exp(beta_CC * dT) - 1.0)
        sd_b = np.sqrt((eps_eff - R0_p1) / np.maximum(eps_eff - (R0_p1 + dR_b), 0.1))
        ipk_r = int(np.argmax(dR_r)); icr_r = np.where((t_grid > t_grid[ipk_r]) & (dR_r < 0))[0]
        ipk_b = int(np.argmax(dR_b)); icr_b = np.where((t_grid > t_grid[ipk_b]) & (dR_b < 0))[0]
        cr_r = f"{t_grid[icr_r[0]]:.0f}" if len(icr_r) else ">2300"
        cr_b = f"{t_grid[icr_b[0]]:.0f}" if len(icr_b) else ">2300"
        if nm == "SSP1-2.6":
            assert cr_r == ">2300" and cr_b == ">2300"
        if nm == "SSP5-8.5":
            assert sd_r[t_grid == 2290][0] < 0.75 and sd_b[t_grid == 2290][0] < 0.70
        print(f"    {nm}: Raw [pk={t_grid[ipk_r]:.0f} ({(sd_r[ipk_r]-1)*100:+5.1f}%), cross={cr_r:>5s}, 2290={(sd_r[t_grid==2290][0]-1)*100:+5.1f}%] | Bias-corr [pk={t_grid[ipk_b]:.0f} ({(sd_b[ipk_b]-1)*100:+5.1f}%), cross={cr_b:>5s}, 2290={(sd_b[t_grid==2290][0]-1)*100:+5.1f}%]")

    # -------------------------------------------------------------------------
    # SECTION 4: FOUR-ARCHIVE CROSS-ENSEMBLE AUDIT & THEOREM 4 DETECTION BOUNDS
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] FOUR-ARCHIVE CROSS-ENSEMBLE AUDIT & DETECTION THEORY")
    rows49 = data["rows49"]
    m49 = [r[0] for r in rows49]; dsd49 = np.array([r[1] for r in rows49]); dsamp49 = np.array([r[2] for r in rows49])
    st49 = family_clustered_stats(m49, dsd49)
    r_reg, p_reg = pearsonr(dsd49, dsamp49)
    assert st49["n_models"] == 49 and st49["n_families"] == 21 and int(np.sum(dsd49 > 0)) == 40
    assert r_reg < -0.65 and p_reg < 1e-6
    print(f"  49-model CMIP6 SSP5-8.5 (2050-2100 vs 1900-2000): raw={st49['raw_mean']:+.4f} C (40/49=81.6%>0); family ({st49['n_families']} fam)={st49['fam_mean']:+.4f} C, 95% CI=[{st49['fam_ci95'][0]:+.4f}, {st49['fam_ci95'][1]:+.4f}], frac>0={st49['fam_frac_pos']*100:.1f}%")
    print(f"  RO criticality signature across 49 models: corr(dSD, dSampEn)={r_reg:+.4f} (p={p_reg:.2e})")

    rows46 = data["rows46"]
    m46 = [r[0] for r in rows46]; al46 = np.array([r[1] for r in rows46]); be46 = np.array([r[2] for r in rows46]); tl46 = np.array([r[3] for r in rows46])
    eq46 = al46 + be46
    st46 = family_clustered_stats(m46, eq46)
    n_bnd = int(np.sum((tl46 >= 39.9) | (tl46 <= 5.1)))
    assert st46["n_models"] == 46 and int(np.sum(eq46 > 0)) == 27 and int(np.sum(eq46 < 0)) == 19 and n_bnd == 12
    print(f"  46-model abrupt-4xCO2 (Tuckman & Yang 2026): alpha>0: {int(np.sum(al46>0))}/46; eq(alpha+beta)>0: 27/46 (58.7%), raw={st46['raw_mean']:+.4f}, fam ({st46['n_families']} fam)={st46['fam_mean']:+.4f} CI=[{st46['fam_ci95'][0]:+.4f}, {st46['fam_ci95'][1]:+.4f}], t_lag bound hits={n_bnd}/46 (26.1%)")

    # 34-model Cross-Match (SSP5-8.5 vs abrupt-4xCO2)
    d49_map = dict(zip(m49, dsd49))
    d46_map = {m46[i]: eq46[i] for i in range(46)}
    ov34 = sorted(set(d49_map) & set(d46_map))
    y34 = np.array([d49_map[m] for m in ov34]); x34 = np.array([d46_map[m] for m in ov34])
    r34, p34 = pearsonr(x34, y34); rho34, prho34 = spearmanr(x34, y34)
    fams34 = sorted(set(assign_cmip6_family(m) for m in ov34))
    y34_f = np.array([np.mean([d49_map[m] for m in ov34 if assign_cmip6_family(m) == fm]) for fm in fams34])
    x34_f = np.array([np.mean([d46_map[m] for m in ov34 if assign_cmip6_family(m) == fm]) for fm in fams34])
    r34_f, p34_f = pearsonr(x34_f, y34_f)
    ct = [[int(np.sum((x34 > 0) & (y34 > 0))), int(np.sum((x34 > 0) & (y34 <= 0)))],
          [int(np.sum((x34 <= 0) & (y34 > 0))), int(np.sum((x34 <= 0) & (y34 <= 0)))]]
    _, p_fish = fisher_exact(ct)
    _, p_mw = mannwhitneyu(y34[x34 > 0], y34[x34 <= 0], alternative="greater")
    assert len(ov34) == 34 and r34 > 0.68 and rho34 > 0.78 and p_fish < 0.02
    print(f"  34-model Cross-Match (SSP5-8.5 vs abrupt alpha+beta): r={r34:+.4f} (p={p34:.2e}), rho={rho34:+.4f} (p={prho34:.2e}); family ({len(fams34)} fam) r={r34_f:+.4f} (p={p34_f:.2e})")
    print(f"    2x2 table: eq>0 [{ct[0][0]} inc, {ct[0][1]} dec, mean={y34[x34>0].mean():+.4f} C] vs eq<=0 [{ct[1][0]} inc, {ct[1][1]} dec, mean={y34[x34<=0].mean():+.4f} C] (Fisher p={p_fish:.4f}, MW p={p_mw:.2e})")

    # 22-model Cross-Match with Stuivenvolt-Allen & Fedorov (2026) dG_EW (inverted-U + LOO check)
    d25_map = {r[0]: (r[1], r[2], r[3], r[4]) for r in data["rows25"]}
    ov22 = sorted(set(d49_map) & set(d25_map))
    assert len(ov22) == 22
    for lbl, excl in [("All 22", set()), ("No CESM2", {"CESM2"}), ("No EC-Earth3-Veg", {"EC-Earth3-Veg"})]:
        sub = [m for m in ov22 if m not in excl]
        x = np.array([d25_map[m][2] for m in sub]); y = np.array([d49_map[m] for m in sub])
        c1 = np.polyfit(x, y, 1); c2 = np.polyfit(x, y, 2)
        ss1 = float(np.sum((y - np.polyval(c1, x))**2)); ss2 = float(np.sum((y - np.polyval(c2, x))**2))
        sst = float(np.sum((y - y.mean())**2))
        Fq = ((ss1 - ss2) / 1.0) / (ss2 / (len(sub) - 3))
        pq = float(1.0 - fdist.cdf(Fq, 1, len(sub) - 3))
        if lbl == "All 22":
            assert 1.0 - ss1 / sst < 0.01 and 1.0 - ss2 / sst > 0.25 and pq < 0.025
        print(f"  22-model Inverted-U ({lbl:16s}, n={len(sub):2d}): R2_lin={1-ss1/sst:.4f}, R2_quad={1-ss2/sst:.4f}, a2={c2[0]:+.4f}, vertex={-c2[1]/(2*c2[0]):.3f} C, F={Fq:.3f}, p={pq:.4f}")

    # Theorem 4: Exact Bartlett stochastic RO variance-correlation time & detection bounds
    s_grid = np.linspace(0.0, 600.0, 3001)
    rho_sq = np.array([(expm(A * s) @ Sig)[0, 0]**2 / VT_lin**2 for s in s_grid])
    tau_var_mo = float(2.0 * np.trapezoid(rho_sq, s_grid))
    assert abs(tau_var_mo - 12.38) < 0.05
    # 20-yr vs PI baseline & 30-yr two-window N_min (with kurtosis kappa = 4.5)
    def bartlett_cv(L_yr, kappa=4.5):
        L_mo = L_yr * 12.0
        sub = s_grid <= L_mo
        b_int = float((2.0 / L_mo) * np.trapezoid((1.0 - s_grid[sub] / L_mo) * rho_sq[sub], s_grid[sub]))
        return 0.5 * np.sqrt(b_int) * np.sqrt((kappa - 1.0) / 2.0)

    cv20 = bartlett_cv(20.0, 4.5); cv30 = bartlett_cv(30.0, 4.5); cv70 = bartlett_cv(70.0, 4.5)
    nmin_10 = int(np.ceil(2.0 * (1.96 * cv30 / 0.10)**2))
    nmin_15 = int(np.ceil(2.0 * (1.96 * cv30 / 0.15)**2))
    assert nmin_10 == 12 and nmin_15 == 6
    print(f"  Theorem 4 Exact RO Bartlett Detection: tau_var={tau_var_mo:.3f} mo ({tau_var_mo/12:.3f} yr); k=4.5 95% vs PI-mean: L=20yr -> {1.96*cv20*100:.1f}% (vs Cole 2026 coral +37+/-8%), L=70yr 2-win -> {1.96*np.sqrt(2)*cv70*100:.1f}%")
    print(f"    Minimum 30-yr ensemble size N_min (95% conf, k=4.5): 10% shift -> {nmin_10} members, 15% shift -> {nmin_15} members")

    # Observational SST summary from Zenodo 17148350
    print("  Observational 21-yr running Nino3.4 SD (1900-50 vs 1990-2014, Zenodo 17148350):")
    for nm, vals in data["obs_summary"].items():
        print(f"    {nm:8s}: pre={vals[0]:.3f} C -> mod={vals[1]:.3f} C ({(vals[1]/vals[0]-1)*100:+5.1f}%), peak={vals[2]:.3f} C at yr {vals[3]}")

    elapsed = time.perf_counter() - t0
    print("=" * 78)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
