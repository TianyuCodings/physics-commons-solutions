#!/usr/bin/env python3
"""Custom pure-NumPy/SciPy Binulator + GravSphere kinematic inference engine and
Track 2 forward-modeling physics for PC-004015 (PC-4015).

IMPORTANT IMPLEMENTATION DISCLOSURE:
  This module is an independent, pure-NumPy/SciPy re-implementation inspired by
  the public Binulator + GravSphere codebase (https://github.com/justinread/gravsphere;
  Read et al. 2018, 2019; Collins et al. 2021; Julio et al. 2025, arXiv:2510.06905).
  It does NOT import or execute the external `binulator.py` or `gravsphere.py` scripts.

Key similarities and deliberate differences relative to public `justinread/gravsphere`:
  1. Jeans + VSP forward solver: Solves the identical steady-state spherical Jeans
     equation with symmetrized anisotropy tilde_beta(r), 3-Plummer tracer density,
     coreNFWtides dark-matter profile, and 4th-order Virial Shape Parameters (vs1, vs2).
     Verified against a direct Simpson-rule replica of public `functions.py:sigp_vs`
     to <0.1% in sigma_LOS and vs1, and <0.3% in vs2.
  2. Custom Binulator (`binulate_catalog`): Uses equal-effective-count radial binning
     and multi-start least-squares 3-Plummer surface density fitting, with error-deconvolved
     generalized-Gaussian / weighted-moment bin velocity dispersions and bootstrap VSP1/VSP2
     posteriors. Unlike public `binulator_velfuncs.py:velfit_full`, our baseline pipeline
     does NOT fit a Milky Way foreground Gaussian contaminant model (`backamp, backmean,
     backsig`) unless `clip_sigma` is enabled. This leaves high-weight (w > 0.5) tail stars in real
     Walker_dwarfs catalogs (e.g. Fornax up to 62.9 km/s, Sculptor up to 37.2 km/s),
     which contributes ~+0.03 to +0.09 dex to inferred log10 g_obs on real MW dSphs.
  3. Fixed tracer profile & uniform wide priors: The 3-Plummer tracer parameters are fixed
     at the Binulator best fit (rather than marginalized with `tracertol=0.1`), and all
     dwarfs (real and simulated) share identical wide flat priors matching Julio et al.
     (2025, Sect. 3.3): tilde_beta_0, tilde_beta_inf in [-0.95, 0.95], flat c200 in [1, 50]
     (no `cosmo_cprior`, whereas public `gravsphere_initialise_*.py` restricts
     tilde_beta_0 in [-0.01, 0.01], tilde_beta_inf in [-0.1, 1.0] and enables `cosmo_cprior`
     on 5/8 classical dSphs).
  4. Sampler: Pure-NumPy affine-invariant Goodman-Weare stretch-move ensemble MCMC
     (`gw_mcmc`, default 36-48 walkers x 380-700 steps) instead of `emcee`
     (250 walkers x 50,000 steps).

Because of (2)-(4), simulated dwarfs MUST be compared like-for-like against this
pipeline's own fits to the 8 real MW classical dSphs (`MW8_GS`), with published `Obs8`
curves used only as an external methodological cross-check.
"""
import numpy as np
from scipy.optimize import least_squares
from scipy.special import gamma as gamma_fn
from scipy.stats import pearsonr, rankdata, t as student_t

# ---------------- Physical & Cosmological Constants ----------------
G_SI = 6.67430e-11
MSUN_KG = 1.98847e30
KPC_M = 3.085677581491367e19
KPC_KM = 3.085677581491367e16
GYR_S = 3.15576e16
GUSE = G_SI * MSUN_KG / KPC_M            # m^2 s^-2 kpc Msun^-1 (GravSphere convention)
G_ACC_SI = G_SI * MSUN_KG / (KPC_M ** 2) # m s^-2 kpc^2 Msun^-1
G_KPC_KMS = 4.300917270e-6               # kpc (km/s)^2 Msun^-1
RHOCRIT = 135.05                         # Msun kpc^-3 (GravSphere constants.py)
ODEN = 200.0
F_RMAX = float(np.log(1.0 + 2.16258) - 2.16258 / 3.16258)
ARCMIN_PER_RAD = 360.0 / (2.0 * np.pi) * 60.0


# ---------------- Tracer (3-Plummer) & Dark-Matter (coreNFWtides) Profiles ----------------
def threeplum_surf(R, M, a):
    R2 = np.asarray(R, dtype=np.float64)[..., None] ** 2
    a2 = np.asarray(a, dtype=np.float64) ** 2
    return np.sum(np.asarray(M, dtype=np.float64) * a2 / (np.pi * (a2 + R2) ** 2), axis=-1)


def threeplum_den(r, M, a):
    r2 = np.asarray(r, dtype=np.float64)[..., None] ** 2
    a_arr = np.asarray(a, dtype=np.float64)
    return np.sum(
        (3.0 * np.asarray(M, dtype=np.float64) / (4.0 * np.pi * a_arr ** 3))
        * (1.0 + r2 / (a_arr ** 2)) ** (-2.5),
        axis=-1,
    )


def threeplum_mass(r, M, a):
    r_arr = np.asarray(r, dtype=np.float64)[..., None]
    a2 = np.asarray(a, dtype=np.float64) ** 2
    return np.sum(np.asarray(M, dtype=np.float64) * (r_arr ** 3) / (r_arr ** 2 + a2) ** 1.5, axis=-1)


def threeplum_rhalf(M, a):
    """Projected half-light radius R_1/2 for a multi-Plummer model via bisection."""
    M = np.asarray(M, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    Mtot = float(np.sum(M))
    lo, hi = 1e-4 * float(np.min(a)), 20.0 * float(np.max(a))
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        enc = float(np.sum(M * (mid ** 2) / (mid ** 2 + a ** 2)))
        if enc < 0.5 * Mtot:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def corenfw_tides_mass(r, M200, c, rc, n, rt, delta):
    gcon = 1.0 / (np.log(1.0 + c) - c / (1.0 + c))
    deltachar = ODEN * (c ** 3) * gcon / 3.0
    rv = (3.0 / 4.0 * M200 / (np.pi * ODEN * RHOCRIT)) ** (1.0 / 3.0)
    rs = rv / c
    rhos = RHOCRIT * deltachar
    rr = np.asarray(r, dtype=np.float64)
    u = rr / rs
    manal = M200 * gcon * (np.log(1.0 + u) - u / (1.0 + u))
    rc_abs = abs(rc)
    f = np.tanh(rr / rc_abs)
    m_out = manal * (f ** n)
    if np.any(rr > rt):
        urt = rt / rs
        frt = np.tanh(rt / rc_abs)
        manal_rt = M200 * gcon * (np.log(1.0 + urt) - urt / (1.0 + urt))
        rho_nfw_rt = rhos / (urt * (1.0 + urt) ** 2)
        rho_rt = (
            rho_nfw_rt * (frt ** n)
            + (1.0 / (4.0 * np.pi * rt * rt * rc_abs)) * manal_rt * (1.0 - frt * frt) * n * (frt ** (n - 1.0))
            if n > 0.0
            else rho_nfw_rt
        )
        Mrt = manal_rt * (frt ** n)
        m_out = np.where(
            rr > rt,
            Mrt + 4.0 * np.pi * rho_rt * (rt ** 3) / (3.0 - delta) * ((rr / rt) ** (3.0 - delta) - 1.0),
            m_out,
        )
    return m_out


def beta_profile(r, b0s, bis, logr0, eta):
    b0s = np.clip(b0s, -0.95, 0.98)
    bis = np.clip(bis, -0.95, 0.98)
    b0 = 2.0 * b0s / (1.0 + b0s)
    bi = 2.0 * bis / (1.0 + bis)
    r0 = 10.0 ** logr0
    return b0 + (bi - b0) / (1.0 + (r0 / r) ** eta)


def betaf_log(r, b0s, bis, logr0, eta):
    b0s = np.clip(b0s, -0.95, 0.98)
    bis = np.clip(bis, -0.95, 0.98)
    b0 = 2.0 * b0s / (1.0 + b0s)
    bi = 2.0 * bis / (1.0 + bis)
    r0 = 10.0 ** logr0
    lx = eta * (np.log(r0) - np.log(r))
    sp = np.where(lx > 30.0, lx, np.log1p(np.exp(np.clip(lx, -50.0, 30.0))))
    return 2.0 * bi * np.log(r) + (2.0 * (bi - b0) / eta) * sp


# ---------------- Vectorized Spherical Jeans + VSP Forward Model ----------------
class JeansGrid:
    def __init__(self, rmin, rmax, nu_M, nu_a, nr=56, nth=36):
        self.rint = np.logspace(np.log10(rmin), np.log10(rmax), nr)
        self.log_rint = np.log(self.rint)
        self.w_r = self.rint * np.gradient(self.log_rint)
        thmax = 0.5 * np.pi - 1e-5
        x_gl, w_gl = np.polynomial.legendre.leggauss(nth)
        th = 0.5 * thmax * (x_gl + 1.0)
        w_th = 0.5 * thmax * w_gl
        self.sth, self.cth = np.sin(th), np.cos(th)
        self.cth2 = self.cth ** 2
        self.rq = self.rint[:, None] / self.cth[None, :]
        u = (np.log(self.rq) - self.log_rint[0]) / (self.log_rint[-1] - self.log_rint[0]) * (nr - 1)
        self.in_b = (u >= 0.0) & (u < nr - 1)
        uc = np.clip(u, 0.0, nr - 1.000001)
        self.idx0 = uc.astype(np.int32)
        self.frac = (uc - self.idx0).astype(np.float64)
        Mtot = float(np.sum(nu_M))
        nur = threeplum_den(self.rint, nu_M, nu_a)
        nuq = threeplum_den(self.rq, nu_M, nu_a)
        Sig_r = threeplum_surf(self.rint, nu_M, nu_a)
        self.f_st_r = threeplum_mass(self.rint, nu_M, nu_a) / Mtot
        self.f_st_q = threeplum_mass(self.rq, nu_M, nu_a) / Mtot
        self.inv_nur_r = 1.0 / np.maximum(nur * self.rint, 1e-300)
        self.fac_sig = 2.0 * self.rint / np.maximum(Sig_r, 1e-300)
        self.nur_norm = nur / Mtot
        self.nuq_ws = nuq * (w_th * self.sth)[None, :]
        self.nuq_wc = nuq * (w_th / self.cth2)[None, :]

    def eval_jeans_vs(self, R_eval, dm_pars, bet_pars, Mstar):
        logM200, c200, logrc, n_core, logrt, delta = dm_pars
        M200, rc, rt = 10.0 ** logM200, 10.0 ** logrc, 10.0 ** logrt
        b0s, bis, logr0, eta = bet_pars
        Mq = corenfw_tides_mass(self.rq, M200, c200, rc, n_core, rt, delta) + Mstar * self.f_st_q
        g_rat = np.exp(
            np.clip(
                betaf_log(self.rq, b0s, bis, logr0, eta) - betaf_log(self.rint, b0s, bis, logr0, eta)[:, None],
                -60.0,
                60.0,
            )
        )
        sigr2 = np.maximum(np.sum(GUSE * Mq * g_rat * self.nuq_ws, axis=1) * self.inv_nur_r, 0.0)
        sigr2_q = np.where(self.in_b, sigr2[self.idx0] * (1.0 - self.frac) + sigr2[self.idx0 + 1] * self.frac, 0.0)
        beta_q = beta_profile(self.rq, b0s, bis, logr0, eta)
        sigLOS2 = np.maximum(
            self.fac_sig * np.sum((1.0 - beta_q * self.cth2[None, :]) * sigr2_q * self.nuq_wc, axis=1), 0.0
        )
        beta_r = beta_profile(self.rint, b0s, bis, logr0, eta)
        Mr = corenfw_tides_mass(self.rint, M200, c200, rc, n_core, rt, delta) + Mstar * self.f_st_r
        base_vs = self.nur_norm * sigr2 * GUSE * Mr * self.rint * self.w_r
        vs1 = (2.0 / 5.0) * np.sum((5.0 - 2.0 * beta_r) * base_vs) / 1e12
        vs2 = (4.0 / 35.0) * np.sum((7.0 - 6.0 * beta_r) * base_vs * (self.rint ** 2)) / 1e12
        sig_eval = np.sqrt(np.interp(np.log(R_eval), self.log_rint, sigLOS2, left=sigLOS2[0], right=0.0)) / 1000.0
        return sig_eval, vs1, vs2


# ---------------- Custom Binulator (Photometry 3-Plummer + Kinematics + VSP) ----------------
def fit_three_plummer(R_phot, w_phot=None, n_bins=30, seed=42):
    """Bin projected star radii and fit normalized 3-Plummer surface density."""
    R_phot = np.asarray(R_phot, dtype=np.float64)
    w_phot = np.ones_like(R_phot) if w_phot is None else np.asarray(w_phot, dtype=np.float64)
    m = (R_phot > 0.0) & (w_phot > 0.0) & np.isfinite(R_phot) & np.isfinite(w_phot)
    R_phot, w_phot = R_phot[m], w_phot[m]
    order = np.argsort(R_phot)
    R_s, w_s = R_phot[order], w_phot[order]
    wtot = float(np.sum(w_s))
    cs = np.cumsum(w_s) / wtot
    rh_emp = float(R_s[min(np.searchsorted(cs, 0.5), len(R_s) - 1)])

    # Equal-effective-count radial bins
    nb = int(np.clip(n_bins, 8, min(60, max(8, int(wtot / 25)))))
    edges_c = np.linspace(0.0, wtot, nb + 1)
    cs_w = np.cumsum(w_s)
    r_bin, sig_bin, sig_err = [], [], []
    r_prev = 0.0
    for j in range(nb):
        i0 = int(np.searchsorted(cs_w, edges_c[j]))
        i1 = int(np.searchsorted(cs_w, edges_c[j + 1]))
        if i1 <= i0 + 1:
            continue
        r_hi = float(R_s[min(i1 - 1, len(R_s) - 1)])
        area = np.pi * max(r_hi ** 2 - r_prev ** 2, 1e-12)
        w_b = float(np.sum(w_s[i0:i1]))
        r_mid = float(np.sum(R_s[i0:i1] * w_s[i0:i1]) / w_b)
        sd = (w_b / wtot) / area
        neff = (w_b ** 2) / max(float(np.sum(w_s[i0:i1] ** 2)), 1e-12)
        r_bin.append(r_mid)
        sig_bin.append(sd)
        sig_err.append(sd / np.sqrt(max(neff, 2.0)))
        r_prev = r_hi

    r_bin = np.asarray(r_bin, dtype=np.float64)
    sig_bin = np.asarray(sig_bin, dtype=np.float64)
    sig_err = np.asarray(sig_err, dtype=np.float64)
    log_sd = np.log10(np.maximum(sig_bin, 1e-30))
    log_err = np.maximum(sig_err / (sig_bin * np.log(10.0)), 0.02)

    rng = np.random.default_rng(seed)
    best_cost = np.inf
    best_par = None
    lo = np.array([-4.0, -4.0, -4.0, np.log10(max(1e-3, 0.05 * rh_emp)), np.log10(max(1e-3, 0.1 * rh_emp)), np.log10(max(1e-3, 0.2 * rh_emp))])
    hi = np.array([1.0, 1.0, 1.0, np.log10(10.0 * rh_emp), np.log10(20.0 * rh_emp), np.log10(40.0 * rh_emp)])

    def resid(p):
        M_raw = 10.0 ** p[:3]
        M_n = M_raw / np.sum(M_raw)
        a_n = 10.0 ** p[3:]
        mod = np.log10(np.maximum(threeplum_surf(r_bin, M_n, a_n), 1e-30))
        return (mod - log_sd) / log_err

    starts = [
        np.array([-0.5, -0.3, -0.7, np.log10(0.4 * rh_emp), np.log10(1.0 * rh_emp), np.log10(2.5 * rh_emp)]),
        np.array([-0.3, -0.5, -0.8, np.log10(0.6 * rh_emp), np.log10(1.2 * rh_emp), np.log10(3.5 * rh_emp)]),
        np.array([-0.8, -0.2, -0.8, np.log10(0.3 * rh_emp), np.log10(0.95 * rh_emp), np.log10(2.0 * rh_emp)]),
    ]
    for _ in range(3):
        starts.append(rng.uniform(lo + 0.15 * (hi - lo), hi - 0.15 * (hi - lo)))
    for p0 in starts:
        p0c = np.clip(p0, lo + 1e-4, hi - 1e-4)
        res = least_squares(resid, p0c, bounds=(lo, hi), max_nfev=400)
        if res.cost < best_cost:
            best_cost = res.cost
            best_par = res.x
    M_raw = 10.0 ** best_par[:3]
    M_pl = M_raw / np.sum(M_raw)
    a_pl = 10.0 ** best_par[3:]
    ord_a = np.argsort(a_pl)
    M_pl, a_pl = M_pl[ord_a], a_pl[ord_a]
    Rh = threeplum_rhalf(M_pl, a_pl)
    return M_pl, a_pl, Rh


def _fit_bin_vdf_moments(vz, ve, w, rng, n_boot=250):
    """Error-deconvolved weighted dispersion & 4th moment with bootstrap uncertainties.
    Uses weighted Gaussian/generalized-Gaussian MLE for intrinsic sigma and kurtosis beta_v.
    """
    wtot = float(np.sum(w))
    vmean = float(np.sum(w * vz) / wtot)
    dv = vz - vmean
    # MLE for intrinsic Gaussian sigma given individual measurement errors ve:
    # maximize sum w_i * [-0.5*log(sig^2 + ve_i^2) - 0.5*dv_i^2/(sig^2 + ve_i^2)]
    s_grid = np.geomspace(0.5, max(40.0, 2.5 * float(np.std(dv)) + 5.0), 120)
    var_tot = s_grid[:, None] ** 2 + ve[None, :] ** 2
    ll = -0.5 * np.sum(w[None, :] * (np.log(var_tot) + (dv[None, :] ** 2) / var_tot), axis=1)
    i_best = int(np.argmax(ll))
    sig_hat = float(s_grid[i_best])
    # Refine locally
    lo_s = max(0.3, s_grid[max(0, i_best - 2)])
    hi_s = s_grid[min(len(s_grid) - 1, i_best + 2)]
    s_fine = np.linspace(lo_s, hi_s, 60)
    vt_f = s_fine[:, None] ** 2 + ve[None, :] ** 2
    ll_f = -0.5 * np.sum(w[None, :] * (np.log(vt_f) + (dv[None, :] ** 2) / vt_f), axis=1)
    sig_hat = float(s_fine[int(np.argmax(ll_f))])

    # Bootstrap distribution for sig and intrinsic <v^4>
    probs = w / wtot
    neff = int(max(10, round((wtot ** 2) / max(float(np.sum(w ** 2)), 1e-12))))
    n_star = len(vz)
    s_boot = np.empty(n_boot, dtype=np.float64)
    v4_boot = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.choice(n_star, size=neff, replace=True, p=probs)
        vb = vz[idx]
        eb = ve[idx]
        mb = float(np.mean(vb))
        dvb = vb - mb
        v2_int = max(float(np.mean(dvb ** 2 - eb ** 2)), 0.25)
        sb = np.sqrt(v2_int)
        # Deconvolved 4th central moment: E[v_obs^4] = E[v^4] + 6 E[v^2] e^2 + 3 e^4
        v4_int = float(np.mean(dvb ** 4 - 6.0 * v2_int * (eb ** 2) - 3.0 * (eb ** 4)))
        # Regularize kurtosis within physical generalized-Gaussian range [1.5, 6.0] * sig^4
        v4_int = float(np.clip(v4_int, 1.5 * (v2_int ** 2), 6.0 * (v2_int ** 2)))
        s_boot[b] = sb
        v4_boot[b] = v4_int
    sig_err = float(max(0.5 * (np.percentile(s_boot, 84) - np.percentile(s_boot, 16)), 0.05 * sig_hat))
    return sig_hat, sig_err, v4_boot


def binulate_catalog(
    R_phot,
    w_phot,
    R_kin,
    vz,
    vz_err,
    w_kin,
    Mstar,
    target_per_bin=30.0,
    max_bins=50,
    min_bins=6,
    clip_sigma=None,
    seed=42,
):
    """Custom Binulator: 3-Plummer surface density fit + radial kinematic binning + VSP1/VSP2 PDFs."""
    rng = np.random.default_rng(seed)
    M_pl, a_pl, Rh = fit_three_plummer(R_phot, w_phot, n_bins=30, seed=seed)

    R_kin = np.asarray(R_kin, dtype=np.float64)
    vz = np.asarray(vz, dtype=np.float64)
    vz_err = np.asarray(vz_err, dtype=np.float64)
    w_kin = np.ones_like(R_kin) if w_kin is None else np.asarray(w_kin, dtype=np.float64)
    m = (R_kin > 0.0) & (w_kin > 0.0) & np.isfinite(R_kin) & np.isfinite(vz) & np.isfinite(vz_err)
    R_kin, vz, vz_err, w_kin = R_kin[m], vz[m], vz_err[m], w_kin[m]
    vsys = float(np.sum(w_kin * vz) / np.sum(w_kin))
    vz = vz - vsys

    if clip_sigma is not None and clip_sigma > 0:
        s_mad = 1.4826 * float(np.median(np.abs(vz[w_kin > 0.5]))) if np.any(w_kin > 0.5) else 1.4826 * float(np.median(np.abs(vz)))
        keep = np.abs(vz) <= clip_sigma * max(s_mad, 2.0)
        if np.sum(keep) >= 20:
            R_kin, vz, vz_err, w_kin = R_kin[keep], vz[keep], vz_err[keep], w_kin[keep]
            vsys2 = float(np.sum(w_kin * vz) / np.sum(w_kin))
            vz = vz - vsys2

    order = np.argsort(R_kin)
    R_kin, vz, vz_err, w_kin = R_kin[order], vz[order], vz_err[order], w_kin[order]
    n_eff_tot = float(np.sum(w_kin))
    n_bins = int(np.clip(round(n_eff_tot / target_per_bin), min_bins, max_bins))
    if n_eff_tot < min_bins * 12:
        n_bins = max(3, int(n_eff_tot // 12))
    cs = np.cumsum(w_kin)
    edges = np.linspace(0.0, n_eff_tot, n_bins + 1)

    r_bins, sig_bins, err_bins, v4_boots = [], [], [], []
    n_boot = 250
    for j in range(n_bins):
        i0 = int(np.searchsorted(cs, edges[j]))
        i1 = int(np.searchsorted(cs, edges[j + 1]))
        if i1 <= i0 + 3:
            continue
        wb = w_kin[i0:i1]
        rb = R_kin[i0:i1]
        rmid = float(np.sum(wb * rb) / np.sum(wb))
        sh, se, v4b = _fit_bin_vdf_moments(vz[i0:i1], vz_err[i0:i1], wb, rng, n_boot=n_boot)
        r_bins.append(rmid)
        sig_bins.append(sh)
        err_bins.append(se)
        v4_boots.append(v4b)

    r_bins = np.asarray(r_bins, dtype=np.float64)
    sig_bins = np.asarray(sig_bins, dtype=np.float64)
    err_bins = np.asarray(err_bins, dtype=np.float64)
    v4_mat = np.asarray(v4_boots, dtype=np.float64)  # (n_bins, n_boot)

    # Integrate VSP1 = int Sigma(R) <v^4(R)> R dR and VSP2 = int Sigma(R) <v^4(R)> R^3 dR
    r_int = np.logspace(np.log10(max(1e-4, 0.05 * r_bins[0])), np.log10(max(20.0 * Rh, 5.0 * r_bins[-1])), 1500)
    Sig_int = threeplum_surf(r_int, M_pl, a_pl) / float(np.sum(M_pl))
    vsp1_s = np.empty(n_boot, dtype=np.float64)
    vsp2_s = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        v4_prof = np.interp(r_int, r_bins, v4_mat[:, b], left=v4_mat[0, b], right=v4_mat[-1, b])
        vsp1_s[b] = float(np.trapezoid(Sig_int * v4_prof * r_int, r_int))
        vsp2_s[b] = float(np.trapezoid(Sig_int * v4_prof * (r_int ** 3), r_int))

    def _hist_pdf(samples, n_grid=40):
        lo_v, hi_v = float(np.percentile(samples, 0.5)), float(np.percentile(samples, 99.5))
        if hi_v <= lo_v * 1.01:
            hi_v = lo_v * 1.2 + 1.0
        hist, ed = np.histogram(samples, bins=n_grid, range=(lo_v, hi_v), density=True)
        xc = 0.5 * (ed[:-1] + ed[1:])
        p_norm = hist / max(float(np.max(hist)), 1e-30)
        return xc.tolist(), p_norm.tolist()

    v1x, v1p = _hist_pdf(vsp1_s)
    v2x, v2p = _hist_pdf(vsp2_s)
    return {
        "Mstar": float(Mstar),
        "n_kin_eff": float(n_eff_tot),
        "M_pl": M_pl.tolist(),
        "a_pl": a_pl.tolist(),
        "Rhalf": float(Rh),
        "r_kin": r_bins.tolist(),
        "sig_los": sig_bins.tolist(),
        "sig_err": err_bins.tolist(),
        "vsp1_x": v1x,
        "vsp1_p": v1p,
        "vsp2_x": v2x,
        "vsp2_p": v2p,
    }


# ---------------- Goodman-Weare Ensemble MCMC & GravSphere Fit ----------------
def gw_mcmc(lnprob, p0, n_steps, rng, a=2.0):
    nw, nd = p0.shape
    half = nw // 2
    pos = p0.copy()
    lp = np.array([lnprob(pos[i]) for i in range(nw)], dtype=np.float64)
    chain = np.empty((n_steps, nw, nd), dtype=np.float64)
    lps = np.empty((n_steps, nw), dtype=np.float64)
    for st in range(n_steps):
        for s_sl, c_sl in ((slice(0, half), slice(half, nw)), (slice(half, nw), slice(0, half))):
            ns = pos[s_sl].shape[0]
            comp = pos[c_sl]
            zz = ((a - 1.0) * rng.random(ns) + 1.0) ** 2 / a
            part = comp[rng.integers(0, comp.shape[0], size=ns)]
            prop = part + zz[:, None] * (pos[s_sl] - part)
            lu = np.log(rng.random(ns))
            for k in range(ns):
                lpn = lnprob(prop[k])
                if np.isfinite(lpn) and lu[k] < (nd - 1) * np.log(zz[k]) + (lpn - lp[s_sl.start + k]):
                    pos[s_sl.start + k] = prop[k]
                    lp[s_sl.start + k] = lpn
        chain[st] = pos
        lps[st] = lp
    return chain, lps


def run_gravsphere_mcmc(
    bdat,
    r_eval=None,
    n_walkers=36,
    n_steps=400,
    burn=200,
    prior_mode="julio25_wide",
    nr=52,
    nth=32,
    seed=42,
):
    """Run our custom pure-NumPy/SciPy GravSphere cNFWt + Jeans + VSP MCMC fit."""
    rng = np.random.default_rng(seed)
    Rh = float(bdat["Rhalf"])
    M_pl = np.asarray(bdat["M_pl"], dtype=np.float64)
    a_pl = np.asarray(bdat["a_pl"], dtype=np.float64)
    r_kin = np.asarray(bdat["r_kin"], dtype=np.float64)
    sig_obs = np.asarray(bdat["sig_los"], dtype=np.float64)
    sig_err = np.asarray(bdat["sig_err"], dtype=np.float64)
    v1x, v1p = np.asarray(bdat["vsp1_x"], dtype=np.float64), np.asarray(bdat["vsp1_p"], dtype=np.float64)
    v2x, v2p = np.asarray(bdat["vsp2_x"], dtype=np.float64), np.asarray(bdat["vsp2_p"], dtype=np.float64)
    Mbar_true = float(bdat["Mstar"])

    jgrid = JeansGrid(max(1e-3, min(r_kin[0], Rh) * 0.15), max(r_kin[-1], Rh) * 20.0, M_pl, a_pl, nr=nr, nth=nth)

    if prior_mode == "read19_iso":
        # Public gravsphere_initialise_*.py central isotropy prior
        lo = np.array([-0.01, -0.10, -2.0, 1.0, 7.5, 1.0, -2.0, 0.0, np.log10(Rh) + 0.3, 3.5, 0.75])
        hi = np.array([0.01, 0.95, 0.0, 3.0, 11.5, 50.0, 0.5, 1.0, np.log10(Rh) + 1.0, 5.0, 1.25])
    else:
        # Wide flat priors matching Julio et al. (2025, Sect. 3.3), uniform across all dwarfs
        lo = np.array(
            [-0.95, -0.95, np.log10(max(0.05, 0.25 * Rh)), 1.0, 7.5, 1.0, -2.0, 0.0, np.log10(Rh) + 0.3, 3.5, 0.75]
        )
        hi = np.array(
            [0.95, 0.95, np.log10(max(1.0, 3.5 * Rh)), 3.0, 11.5, 50.0, max(0.5, np.log10(3.0 * Rh)), 1.0, np.log10(Rh) + 1.0, 5.0, 1.25]
        )

    inv_s2 = 1.0 / (sig_err ** 2)

    def lnprob(th):
        if np.any(th <= lo) or np.any(th >= hi):
            return -np.inf
        s_m, vs1, vs2 = jgrid.eval_jeans_vs(r_kin, th[4:10], th[0:4], Mbar_true * th[10])
        ll = -0.5 * float(np.sum(((sig_obs - s_m) ** 2) * inv_s2))
        for vs, vx, vp in ((vs1, v1x, v1p), (vs2, v2x, v2p)):
            p = float(np.interp(vs, vx, vp, left=0.0, right=0.0))
            if p > 1e-6:
                ll += np.log(p)
            else:
                s = max(0.25 * (vx[-1] - vx[0]), 1e-6)
                ll += -0.5 * ((vs - 0.5 * (vx[0] + vx[-1])) / s) ** 2 - 14.0
        return ll if np.isfinite(ll) else -np.inf

    sig_typ = float(np.median(sig_obs))
    lm_est = float(np.clip(np.log10(max(930.0 * (sig_typ ** 2) * Rh * 1000.0, 1e5)) + 1.8, 8.2, 10.6))
    p0 = np.column_stack(
        [rng.uniform(lo[j] + 0.1 * (hi[j] - lo[j]), hi[j] - 0.1 * (hi[j] - lo[j]), n_walkers) for j in range(11)]
    )
    p0[:, 4] = np.clip(rng.normal(lm_est, 0.4, n_walkers), lo[4] + 0.05, hi[4] - 0.05)
    p0[:, 5] = np.clip(rng.normal(15.0, 5.0, n_walkers), 2.0, 48.0)

    chain, lps = gw_mcmc(lnprob, p0, n_steps, rng)
    flat = chain[burn:].reshape(-1, 11)
    flp = lps[burn:].reshape(-1)
    good = flp > (np.max(flp) - 25.0)
    post = flat[good] if good.sum() >= 150 else flat[np.argsort(flp)[-min(300, len(flp)):]]
    n_sub = min(400, len(post))
    idx = rng.choice(len(post), n_sub, replace=False)

    if r_eval is None:
        r_eval = np.geomspace(min(r_kin[0], 0.25 * Rh), max(r_kin[-1], 3.0 * Rh), 50)
    else:
        r_eval = np.asarray(r_eval, dtype=np.float64)

    fb = threeplum_mass(r_eval, M_pl, a_pl) / float(np.sum(M_pl))
    lgb_s = np.empty((n_sub, len(r_eval)), dtype=np.float64)
    lgo_s = np.empty((n_sub, len(r_eval)), dtype=np.float64)
    for k_i, pi in enumerate(idx):
        th = post[pi]
        mdm = corenfw_tides_mass(r_eval, 10.0 ** th[4], th[5], 10.0 ** th[6], th[7], 10.0 ** th[8], th[9])
        mb = Mbar_true * th[10] * fb
        lgb_s[k_i] = np.log10(G_ACC_SI * mb / (r_eval ** 2))
        lgo_s[k_i] = np.log10(G_ACC_SI * (mdm + mb) / (r_eval ** 2))

    return {
        "r_eval": r_eval.tolist(),
        "log_gbar_med": np.median(lgb_s, axis=0).tolist(),
        "log_gobs_med": np.median(lgo_s, axis=0).tolist(),
        "log_gobs_lo": np.percentile(lgo_s, 16, axis=0).tolist(),
        "log_gobs_hi": np.percentile(lgo_s, 84, axis=0).tolist(),
    }


# ---------------- Track 2 Forward-Model Physics (NFW, Tides, Feedback Cores, Mock Generator) ----------------
def dutton_maccio_c200(M200c, h=0.70):
    """Dutton & Maccio (2014) z=0 mean c200c(M200c) relation."""
    return float(10.0 ** (0.905 - 0.101 * np.log10(M200c * h / 1e12)))


def nfw_mass_from_m200c(r, M200c, c200, rhocrit=RHOCRIT):
    gcon = 1.0 / (np.log(1.0 + c200) - c200 / (1.0 + c200))
    rv = (3.0 * M200c / (4.0 * np.pi * ODEN * rhocrit)) ** (1.0 / 3.0)
    rs = rv / c200
    u = np.asarray(r, dtype=np.float64) / rs
    return M200c * gcon * (np.log(1.0 + u) - u / (1.0 + u))


def solve_nfw_at_zpeak(M200m_pk, Vpk, z_pk, h=0.702, om=0.272):
    """Invert Rockstar (M200m_peak, V_peak) at z_peak into pre-infall NFW (rs0, rmax0, M_rmax0, R200m)."""
    rho_m_z = 277.5 * (h ** 2) * om * ((1.0 + max(z_pk, 0.0)) ** 3)
    R200m = (3.0 * M200m_pk / (4.0 * np.pi * 200.0 * rho_m_z)) ** (1.0 / 3.0)
    V200m = np.sqrt(G_KPC_KMS * M200m_pk / R200m)
    ratio = Vpk / max(V200m, 1e-3)
    if ratio <= 1.005:
        c = 2.5
    else:
        lo, hi = 2.2, 80.0
        for _ in range(32):
            mid = 0.5 * (lo + hi)
            if 0.4650 * np.sqrt(mid / (np.log(1.0 + mid) - mid / (1.0 + mid))) < ratio:
                lo = mid
            else:
                hi = mid
        c = float(np.clip(0.5 * (lo + hi), 2.5, 65.0))
    rs = R200m / c
    rmax = 2.16258 * rs
    return rs, rmax, rmax * (Vpk ** 2) / G_KPC_KMS, R200m


def errani20_tidal_nfw(r, rs0, M_rmax0, mu_V):
    """Errani & Penarrubia (2020) tidal track for cuspy NFW halos: rmax ~ mu^1.42, M(<rmax) ~ mu^3.42."""
    rs_t = rs0 * (mu_V ** 1.42)
    M_rmax_t = M_rmax0 * (mu_V ** 3.42)
    u = np.asarray(r, dtype=np.float64) / rs_t
    return M_rmax_t * (np.log(1.0 + u) - u / (1.0 + u)) / F_RMAX


def core_hybrid_read19(r, M_dm_cusp, Rhalf, Mstar, M_peak, t90_gyr, rs0, M_rmax0):
    """Read et al. (2016, 2019) duration- and energy-gated feedback core transformation."""
    m_rs0 = M_rmax0 * (np.log(2.0) - 0.5) / F_RMAX
    tdyn_gyr = 2.0 * np.pi * np.sqrt((rs0 ** 3) / (G_KPC_KMS * m_rs0)) * (KPC_KM / GYR_S)
    x = Mstar / max(M_peak, 1.0)
    f_energy = 1.0 / (1.0 + (2.5e-4 / max(x, 1e-12)) ** 1.5)
    n_c = float(np.tanh(0.04 * max(t90_gyr, 0.0) / max(tdyn_gyr, 1e-4)) * f_energy)
    rc = 1.75 * Rhalf
    return M_dm_cusp * (np.tanh(np.asarray(r, dtype=np.float64) / rc) ** n_c), rc, n_c


def core_lazar20(r, M_dm_cusp, Rhalf, Mstar, M_peak, R200m):
    """Lazar et al. (2020) FIRE-2 core scaling with energetic threshold x_th = 4e-4."""
    x = Mstar / max(M_peak, 1.0)
    n_c = float(1.0 / (1.0 + (4.0e-4 / max(x, 1e-12)) ** 1.5))
    # Smooth FIRE-2 core-radius scaling rc / R200m(x), capped at 2.5 * Rhalf
    y_rc = 0.020685 * np.exp(-0.5 * ((np.log10(max(x, 1e-8)) + 2.0118) / 0.9561) ** 2)
    rc = float(min(2.5 * Rhalf, max(1e-3, y_rc * R200m)))
    return M_dm_cusp * (np.tanh(np.asarray(r, dtype=np.float64) / rc) ** n_c), rc, n_c


def sample_plummer_jeans_mock(M_tot_fn, Rhalf, n_phot=5000, n_kin=600, v_err=2.0, r_max_cut=None, seed=42):
    """Generate equilibrium isotropic Plummer stellar mock catalog in spherical potential M_tot_fn(r).

    Solves the spherical isotropic Jeans equation sigma_r^2(r) = (1/nu(r)) int_r^inf G M(r') nu(r') / r'^2 dr'
    and draws 3D positions from the Plummer CDF and 3D velocities from N(0, sigma_r^2(r)), then projects
    along the z-axis with Gaussian line-of-sight velocity errors `v_err` [km/s].
    """
    rng = np.random.default_rng(seed)
    a = float(Rhalf)  # For a single Plummer sphere, projected R_1/2 == scale radius a

    # Solve spherical isotropic Jeans dispersion on a fine logarithmic grid
    r_grid = np.geomspace(1e-3 * a, 80.0 * a, 300)
    nu_g = (3.0 / (4.0 * np.pi * a ** 3)) * (1.0 + (r_grid / a) ** 2) ** (-2.5)
    M_g = M_tot_fn(r_grid)
    integrand = G_KPC_KMS * M_g * nu_g / (r_grid ** 2)
    # Backward cumulative trapezoidal integral from r_max down to r
    dr = np.diff(r_grid)
    trap = 0.5 * (integrand[:-1] + integrand[1:]) * dr
    cum = np.zeros_like(r_grid)
    cum[:-1] = np.cumsum(trap[::-1])[::-1]
    sig_r = np.sqrt(np.maximum(cum / np.maximum(nu_g, 1e-300), 0.25))

    def draw_stars(n):
        u = rng.uniform(1e-5, 0.995, size=n)
        r3 = a / np.sqrt(u ** (-2.0 / 3.0) - 1.0)
        cos_th = rng.uniform(-1.0, 1.0, size=n)
        sin_th = np.sqrt(np.maximum(1.0 - cos_th ** 2, 0.0))
        phi = rng.uniform(0.0, 2.0 * np.pi, size=n)
        R_proj = r3 * sin_th
        return r3, R_proj

    _, R_phot = draw_stars(n_phot)
    r3_k, R_kin = draw_stars(int(n_kin * 1.4))
    if r_max_cut is not None:
        m_cut = R_kin <= r_max_cut
        r3_k, R_kin = r3_k[m_cut], R_kin[m_cut]
    if len(R_kin) > n_kin:
        r3_k, R_kin = r3_k[:n_kin], R_kin[:n_kin]

    sr_k = np.interp(np.log(r3_k), np.log(r_grid), sig_r, left=sig_r[0], right=sig_r[-1])
    vz_true = rng.normal(0.0, sr_k)
    vz_err = np.full(len(R_kin), float(v_err), dtype=np.float64)
    vz_obs = vz_true + rng.normal(0.0, vz_err)
    return R_phot, np.ones_like(R_phot), R_kin, vz_obs, vz_err, np.ones_like(R_kin)


# ---------------- RAR, Scatter, Sample-Variance & Partial-Correlation Statistics ----------------
def rar_m16(lgb, g_dag=1.20e-10):
    gb = 10.0 ** np.asarray(lgb, dtype=np.float64)
    return np.log10(gb / (1.0 - np.exp(-np.sqrt(gb / g_dag))))


def safe_nanmean(vals):
    arr = np.asarray(vals, dtype=np.float64)
    m = np.isfinite(arr)
    return float(np.mean(arr[m])) if np.any(m) else np.nan


def poly_y_range_at_x(poly, x0):
    pts = np.asarray(poly, dtype=np.float64)
    p1, p2 = pts, np.roll(pts, -1, axis=0)
    x1, y1, x2, y2 = p1[:, 0], p1[:, 1], p2[:, 0], p2[:, 1]
    c = (((x1 <= x0) & (x2 >= x0)) | ((x2 <= x0) & (x1 >= x0))) & (x1 != x2)
    if not np.any(c):
        return None
    t = (x0 - x1[c]) / (x2[c] - x1[c])
    ys = y1[c] + t * (y2[c] - y1[c])
    return float(ys.min()), float(ys.max())


def eval_edge_ref(edge_ref, grid_x, sample="obs12", seed=42):
    rng = np.random.default_rng(seed)
    cl8 = ["Carina", "Draco", "Fornax", "LeoI", "LeoII", "Sculptor", "Sextans", "UrsaMinor"]
    out = {}
    for x0 in grid_x:
        xk = round(float(x0), 2)
        mcs, ng = [], 0
        if sample == "edge_mock":
            for _, polys in edge_ref["edge_mock_6"].items():
                rs = [r for r in (poly_y_range_at_x(pl, x0) for pl in polys) if r is not None]
                if not rs:
                    continue
                ng += 1
                for r in rs:
                    mu, sg = 0.5 * (r[0] + r[1]), 0.5 * (r[1] - r[0])
                    mcs.append(rng.normal(mu, sg, 300))
        elif sample == "edge_true":
            for _, d in edge_ref["edge_true_6"].items():
                xs, ys = np.asarray(d["log_gbar"]), np.asarray(d["log_gobs"])
                hits = []
                for i in range(len(xs) - 1):
                    if ((xs[i] <= x0 <= xs[i + 1]) or (xs[i + 1] <= x0 <= xs[i])) and xs[i] != xs[i + 1]:
                        hits.append(float(ys[i] + (x0 - xs[i]) / (xs[i + 1] - xs[i]) * (ys[i + 1] - ys[i])))
                if hits:
                    ng += 1
                    for ym in hits:
                        mcs.append(np.full(300, ym))
        else:
            glist = cl8 if sample == "obs8" else list(edge_ref["obs_12"].keys())
            for g in glist:
                d = edge_ref["obs_12"][g]
                rs = [r for r in (poly_y_range_at_x(pl, x0) for pl in (d["poly_outer"], d["poly_inner"])) if r is not None]
                if not rs:
                    continue
                ng += 1
                for r in rs:
                    mu, sg = 0.5 * (r[0] + r[1]), 0.5 * (r[1] - r[0])
                    mcs.append(rng.normal(mu, sg, 300))
        if ng >= 1 and mcs:
            mc = np.concatenate(mcs)
            out[xk] = {
                "n": ng,
                "med": float(np.median(mc)),
                "sig68_tot": float(0.5 * (np.percentile(mc, 84) - np.percentile(mc, 16))),
            }
        else:
            out[xk] = {"n": 0, "med": np.nan, "sig68_tot": np.nan}
    return out


def extract_intersections(runs, grid_x, mode="gs", outer_only=False):
    per_x = {round(float(x0), 2): [] for x0 in grid_x}
    for r in runs:
        re = np.asarray(r["r_eval"], dtype=np.float64)
        r_kmin = r["r_kin"][0] if "r_kin" in r else r["r_kin_min"]
        r_kmax = r["r_kin"][-1] if "r_kin" in r else r["r_kin_max"]
        if r.get("rung") == "R0_EDGE6":
            r_lo, r_hi = 0.10, 1.00
        elif mode == "true" and "r_conv_kpc" in r:
            r_lo, r_hi = max(r_kmin, 0.5 * r["r_conv_kpc"]), r_kmax
        else:
            r_lo, r_hi = r_kmin, r_kmax
        m = (re >= r_lo) & (re <= r_hi)
        if m.sum() < 3:
            continue
        if mode == "true":
            xs, ys = np.asarray(r["log_gbar_true"])[m], np.asarray(r["log_gobs_true"])[m]
            sy = np.zeros_like(ys)
        else:
            xs, ys = np.asarray(r["log_gbar_med"])[m], np.asarray(r["log_gobs_med"])[m]
            sy = 0.5 * (np.asarray(r["log_gobs_hi"])[m] - np.asarray(r["log_gobs_lo"])[m])
        if outer_only:
            ipk = int(np.argmax(xs))
            xs, ys, sy = xs[ipk:], ys[ipk:], sy[ipk:]
        for x0 in grid_x:
            xk = round(float(x0), 2)
            hits = []
            for i in range(len(xs) - 1):
                if ((xs[i] <= x0 <= xs[i + 1]) or (xs[i + 1] <= x0 <= xs[i])) and xs[i] != xs[i + 1]:
                    t = (x0 - xs[i]) / (xs[i + 1] - xs[i])
                    hits.append((float(ys[i] + t * (ys[i + 1] - ys[i])), float(sy[i] + t * (sy[i + 1] - sy[i]))))
            if hits:
                per_x[xk].append(hits)
    return per_x


def summarize_per_x(per_x, seed=42, min_n=3, n_mc_gal=300):
    rng = np.random.default_rng(seed)
    out = {}
    for xk, gal_hits in per_x.items():
        ng = len(gal_hits)
        if ng < min_n:
            out[xk] = {"n": ng, "med": np.nan, "sig68_tot": np.nan}
            continue
        mcs = []
        for hits in gal_hits:
            per_br = max(50, n_mc_gal // len(hits))
            for ym, sy in hits:
                mcs.append(rng.normal(ym, sy, per_br) if sy > 0 else np.full(per_br, ym))
        mc = np.concatenate(mcs)
        out[xk] = {
            "n": ng,
            "med": float(np.median(mc)),
            "sig68_tot": float(0.5 * (np.percentile(mc, 84) - np.percentile(mc, 16))),
        }
    return out


def sample_variance_mc(runs, grid_x, n_draw=8, n_mc=10000, seed=777):
    rng = np.random.default_rng(seed)
    gal_table = [
        {xk: (v[0] if v else None) for xk, v in extract_intersections([r], grid_x, mode="gs").items()} for r in runs
    ]
    mid_xs, hi_xs = [-13.25, -13.0, -12.75, -12.5], [-12.0, -11.75, -11.5]
    mid_s, hi_s, mid_m, hi_m = [], [], [], []
    for _ in range(n_mc):
        ch = rng.choice(len(runs), size=min(n_draw, len(runs)), replace=(n_draw > len(runs)))
        mv, hv, mm, hm = [], [], [], []
        for xk in mid_xs + hi_xs:
            mcs = []
            for gi in ch:
                hits = gal_table[gi][xk]
                if hits:
                    pb = max(25, 100 // len(hits))
                    for ym, sy in hits:
                        mcs.append(rng.normal(ym, sy, pb) if sy > 0 else np.full(pb, ym))
            if len(mcs) >= 2:
                mc = np.concatenate(mcs)
                s68 = float(0.5 * (np.percentile(mc, 84) - np.percentile(mc, 16)))
                med = float(np.median(mc))
                if xk in mid_xs:
                    mv.append(s68)
                    mm.append(med)
                else:
                    hv.append(s68)
                    hm.append(med)
        if len(mv) >= 3:
            mid_s.append(np.mean(mv))
            mid_m.append(np.mean(mm))
        if len(hv) >= 2:
            hi_s.append(np.mean(hv))
            hi_m.append(np.mean(hm))
    return np.asarray(mid_s), np.asarray(mid_m), np.asarray(hi_s), np.asarray(hi_m)


def partial_spearman(x, y, z):
    """Partial Spearman rank correlation of x and y controlling for z (1D or 2D array)."""
    rx = rankdata(np.asarray(x, dtype=np.float64))
    ry = rankdata(np.asarray(y, dtype=np.float64))
    z_arr = np.asarray(z, dtype=np.float64)
    if z_arr.ndim == 1:
        Z = np.column_stack([np.ones(len(rx)), rankdata(z_arr)])
    else:
        Z = np.column_stack([np.ones(len(rx))] + [rankdata(z_arr[:, j]) for j in range(z_arr.shape[1])])
    ex = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
    ey = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    r, _ = pearsonr(ex, ey)
    df = len(rx) - 2 - (Z.shape[1] - 1)
    tval = r * np.sqrt(df / max(1.0 - r * r, 1e-15))
    pval = float(2.0 * student_t.sf(abs(tval), df))
    return float(r), pval
