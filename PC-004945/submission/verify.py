#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004945:
  "Radiation-era particle production from trace kicks beyond the runaway chameleon models"

Uses ONLY Python standard library, numpy, and scipy (zero network access, zero external files).
Reproduces and verifies:
  0. Anchor benchmark: Erickcek et al. (arXiv:1304.0009, arXiv:1310.5149) SM thermal history,
     kick displacements/surfing, and coupled Bogoliubov + first-order backreaction chameleon rebound.
  1. Class 1 (Symmetron):
     - 1A-S1: Thermal-mass modulation adiabaticity at phi=0 (smooth lattice-QCD vs SMPE) + mode ODE.
     - 1A-S2: Pre-BBN tachyonic symmetry breaking (high-mu / laboratory symmetrons) & spinodal shattering.
     - 1A-S3: Displaced phi_i != 0 Boltzmann-tail tachyonic instability + equilibrium dlnR_eff Mathieu
              parametric self-resonance (validated against DOP853 mode ODEs for both A=quad and A=exp).
     - 1B:    UV-saturated / dark-energy symmetron (1107.2112 Sec. IV.B) Bessel Born vs DOP853 ODE,
              explicit EFT-cutoff fluctuation energy rho_fl(k < M)/K, global bound, and throat unitarity
              |V_eff''''(0)| = 3 (m_in/phi_c)^2.
     - 1C:    Generalized higher-power symmetron (n=4, 1203.4812 Sec. III.E) zero-crossing + Lame resonance.
  2. Class 2 (Environmentally Dependent Dilaton):
     - 2A:    Canonical quadratic-coupling dilaton (1203.4812 Sec. II.B.3 & III.C): D1/D3 isomorphism
              + Channel D2 exact n=1 reflectionless Poschl-Teller theorem & tilted-wall perturbation.
     - 2B:    Canonicalized string-frame EDDP dilaton (1005.3735 Sec. IV): outer SM kicks, Born vs
              DOP853 ODE throat crossing, threshold hierarchy (M_s,unit > M_s,CW > M_s,EFT), explicit
              momentum-cutoff Born energy rho_fl(k < M_s)/K & rho_fl(k < M_eff)/K, universal valid-EFT
              no-go bound rho_fl/K <= 2 c_D |V_eff''''(0)| eta_D^2, and energy-conserving coupled
              Hartree/Bogoliubov integration with both explicit cutoff Lambda_UV = M_s and formal
              uncutoff extrapolation (demonstrating EFT breakdown, NOT valid-EFT O(1) backreaction).
  3. Class 3 (Dark Energy Coupled Only to Dark Matter):
     - 3.0:   Thermal DM kicks, DM-surfing thresholds across masses/spins/dark-bath/non-thermal CDM,
              and WIMP freeze-out persistence during DM surfing.
     - 3A:    Exponential coupled quintessence (protected by Poschl-Teller theorem & horizon-scale k_max).
     - 3B:    Ratra-Peebles coupled quintessence: coupled Bogoliubov + backreaction transition at
              |dot_phi|/Lambda_n^2 ~ 1 (CMB-viable beta=0.05 & surfing beta=10) + weak-BR scaling law.
     - 3C:    Dark-sector chameleon: coupled Bogoliubov + backreaction ODE, EFT/trans-Planckian thresholds,
              and non-impact safety without BBN fine-tuning.
"""
import os
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import time
import numpy as np
from scipy import integrate, optimize
from scipy.special import kn, ellipk

# =============================================================================
# Fundamental constants in GeV units (hbar = c = k_B = 1)
# =============================================================================
MPL = 2.435323e18       # Reduced Planck mass (8 pi G)^{-1/2} [GeV]
H0_GEV = 1.44e-42       # H_0 = 67.4 km/s/Mpc [GeV]
T_EQ_GEV = 0.80e-9      # Matter-radiation equality temperature [GeV]
OMEGA_M0 = 0.315
OMEGA_L0 = 0.685
OMEGA_DM0 = 0.264
GEV4_TO_G_CM3 = 1.78266192e-24 / (1.97326980e-14**3)
RHO_DE0 = 3.0 * OMEGA_L0 * (H0_GEV**2) * (MPL**2)

# Precompute 96-point Gauss-Legendre quadrature on s in [0, 9.5] for thermal integrals
_XI, _WI = np.polynomial.legendre.leggauss(96)
_GL_NODES = 0.5 * 9.5 * (_XI + 1.0)
_GL_WEIGHTS = 0.5 * 9.5 * _WI


# =============================================================================
# Standard Model Thermal History (Erickcek SMPE & Smooth Lattice-QCD Crossover)
# =============================================================================
def thermal_integrals_single(x, is_fermion=True):
    """Dimensionless (I_rho, I_p, I_tr, I_s) normalized to 1 (boson) or 7/8 (fermion) at x=0."""
    if x <= 1e-6:
        val = 0.875 if is_fermion else 1.0
        c_tr = (15.0 / np.pi**4) * (np.pi**2 / 12.0 if is_fermion else np.pi**2 / 6.0)
        return val, val / 3.0, c_tr * x * x, val
    if x > 120.0:
        return 0.0, 0.0, 0.0, 0.0
    sgn = 1.0 if is_fermion else -1.0
    s = _GL_NODES
    t = s * s
    u = x + t
    em = np.exp(-u)
    fac = em / (1.0 + sgn * em)
    sq = np.sqrt(2.0 * x + t)
    w = 2.0 * s * s * sq * fac
    pref = 15.0 / np.pi**4
    irho = pref * float(np.dot(_GL_WEIGHTS, w * u * u))
    ip = pref * float(np.dot(_GL_WEIGHTS, w * t * (2.0 * x + t) / 3.0))
    itr = pref * float(np.dot(_GL_WEIGHTS, w * x * x))
    return irho, ip, itr, 0.75 * (irho + ip)


SM_PRE_QCD = [
    ("top", 12, 172.0, True), ("higgs", 1, 125.0, False), ("Z", 3, 91.0, False),
    ("W", 6, 80.0, False), ("bottom", 12, 4.2, True), ("tau", 4, 1.8, True),
    ("charm", 12, 1.3, True),
]
G_REL_PRE_QCD = 18.0 + 0.875 * 50.0  # 61.75
SM_POST_QCD = [
    ("pi0", 1, 0.140, False), ("pi+-", 2, 0.135, False),
    ("muon", 4, 0.106, True), ("electron", 4, 5.11e-4, True),
]
T_QCD_STEP = 0.170
_G_S_EM_1MEV = 2.0 + 4.0 * thermal_integrals_single(5.11e-4 / 1e-3, True)[3]


def smpe_thermo(T_GeV):
    """Erickcek et al. (1310.5149 App. A) SMPE thermodynamics."""
    if T_GeV >= T_QCD_STEP:
        g_rho = G_REL_PRE_QCD
        g_s = G_REL_PRE_QCD
        tr_sum = 0.0
        for _, g, m, is_f in SM_PRE_QCD:
            ir, _, itr, is_e = thermal_integrals_single(m / T_GeV, is_f)
            g_rho += g * ir
            g_s += g * is_e
            tr_sum += g * itr
        return g_rho, g_s, tr_sum / g_rho
    g_rho_em = 2.0
    g_s_em = 2.0
    tr_sum = 0.0
    for _, g, m, is_f in SM_POST_QCD:
        ir, _, itr, is_e = thermal_integrals_single(m / T_GeV, is_f)
        g_rho_em += g * ir
        g_s_em += g * is_e
        tr_sum += g * itr
    r_nu = 1.0 if T_GeV >= 1e-3 else min(1.0, (g_s_em / _G_S_EM_1MEV) ** (1.0 / 3.0))
    g_rho = g_rho_em + 5.25 * (r_nu**4)
    g_s = g_s_em + 5.25 * (r_nu**3)
    return g_rho, g_s, tr_sum / g_rho


def smooth_qcd_thermo(T_GeV):
    """Smooth C^infty thermodynamically consistent lattice-QCD crossover SM thermodynamics."""
    lnT = np.log(T_GeV)
    g_rho_ew, g_s_ew, tr_ew = 2.0, 2.0, 0.0
    for g, m, is_f in [(1, 125.0, False), (3, 91.0, False), (6, 80.0, False),
                       (4, 1.8, True), (4, 0.106, True), (4, 5.11e-4, True)]:
        ir, _, itr, is_e = thermal_integrals_single(m / T_GeV, is_f)
        g_rho_ew += g * ir
        g_s_ew += g * is_e
        tr_ew += g * itr
    r_nu = 1.0 if T_GeV >= 1e-3 else min(1.0, (g_s_ew / _G_S_EM_1MEV) ** (1.0 / 3.0))
    g_rho_ew += 5.25 * (r_nu**4)
    g_s_ew += 5.25 * (r_nu**3)

    g_rho_qgp, g_s_qgp, tr_qgp = 47.5, 47.5, 0.0
    for g, m in [(12, 172.0), (12, 4.2), (12, 1.3)]:
        ir, _, itr, is_e = thermal_integrals_single(m / T_GeV, True)
        g_rho_qgp += g * ir
        g_s_qgp += g * is_e
        tr_qgp += g * itr

    ir0, _, itr0, is0 = thermal_integrals_single(0.140 / T_GeV, False)
    irc, _, itrc, isc = thermal_integrals_single(0.135 / T_GeV, False)
    g_rho_had = ir0 + 2.0 * irc
    g_s_had = is0 + 2.0 * isc
    tr_had = itr0 + 2.0 * itrc

    w_eff = 0.25
    z2 = np.clip((lnT - np.log(0.180)) / w_eff, -40.0, 40.0)
    sig = 1.0 / (1.0 + np.exp(-z2))
    dsig_dlnT = sig * (1.0 - sig) / w_eff
    g_p_trans = (1.0 - sig) * g_rho_had + sig * g_rho_qgp
    tr_cross = (1.0 / 3.0) * dsig_dlnT * max(0.0, g_rho_qgp - g_rho_had)
    tr_qcd = tr_cross + (1.0 - sig) * tr_had + sig * tr_qgp
    g_rho_qcd = g_p_trans + tr_cross
    g_s_qcd = (1.0 - sig) * g_s_had + sig * g_s_qgp + 0.75 * tr_cross

    g_rho = g_rho_ew + g_rho_qcd
    g_s = g_s_ew + g_s_qcd
    return g_rho, g_s, (tr_ew + tr_qcd) / g_rho


class SMThermalHistory:
    def __init__(self, mode="lattice", T_min=1e-6, T_max=1e10, n_grid=2800):
        self.mode = mode
        lnT = np.linspace(np.log(T_min), np.log(T_max), n_grid)
        if mode == "smpe":
            eps = 1e-6
            lnT = np.sort(np.unique(np.concatenate([lnT, np.log([T_QCD_STEP * (1 - eps), T_QCD_STEP * (1 + eps)])])))
        self.lnT = lnT
        self.T = np.exp(lnT)
        fn = smpe_thermo if mode == "smpe" else smooth_qcd_thermo
        vals = np.array([fn(t) for t in self.T])
        self.g_star = vals[:, 0]
        self.g_star_s = vals[:, 1]
        self.sigma = vals[:, 2]
        self.fm = (self.g_star_s / 3.91) * (3.36 / self.g_star) * (T_EQ_GEV / self.T)
        self.ln_f = self.lnT + (1.0 / 3.0) * np.log(self.g_star_s)
        assert np.all(np.diff(self.ln_f) > 0), "T * g_*S^{1/3} must be strictly monotonic"
        # Thermodynamic response function R(T) = g_*(T) g_*S(T)^{-4/3} Sigma(T)
        self.R = self.g_star * (self.g_star_s ** (-4.0 / 3.0)) * self.sigma
        self.dlnR = np.gradient(np.log(np.maximum(self.R, 1e-300)), self.lnT)
        self.dlnGS = np.gradient(np.log(self.g_star_s), self.lnT)
        self.dlnR_eff = self.dlnR / (1.0 + self.dlnGS / 3.0)

    def eval_all(self, T_GeV):
        lt = np.log(T_GeV)
        return (float(np.interp(lt, self.lnT, self.g_star)),
                float(np.interp(lt, self.lnT, self.g_star_s)),
                float(np.interp(lt, self.lnT, self.sigma)))

    def T_from_f(self, ln_f_val):
        return float(np.exp(np.interp(ln_f_val, self.ln_f, self.lnT)))

    def fast_from_lnf(self, ln_f_val):
        lnf = self.ln_f
        n = len(lnf)
        if ln_f_val <= lnf[0]:
            i = 0
            w = 0.0
        elif ln_f_val >= lnf[-1]:
            i = n - 2
            w = 1.0
        else:
            i = int(np.searchsorted(lnf, ln_f_val)) - 1
            w = (ln_f_val - lnf[i]) / (lnf[i + 1] - lnf[i])
        omw = 1.0 - w
        lt = omw * self.lnT[i] + w * self.lnT[i + 1]
        return (np.exp(lt),
                omw * self.g_star[i] + w * self.g_star[i + 1],
                omw * self.g_star_s[i] + w * self.g_star_s[i + 1],
                omw * self.sigma[i] + w * self.sigma[i + 1],
                omw * self.fm[i] + w * self.fm[i + 1],
                omw * self.dlnR[i] + w * self.dlnR[i + 1],
                omw * self.dlnGS[i] + w * self.dlnGS[i + 1])


# =============================================================================
# Coupled Bogoliubov + First-Order Backreaction Solvers (Chameleon & Ratra-Peebles)
# =============================================================================
def exp_chameleon_derivs(phi, M, n):
    u = M / phi
    un = min(u**n, 500.0)
    V = (M**4) * np.exp(un)
    f1 = -n * (u**(n + 1)) / M
    f1p = n * (n + 1) * (u**(n + 2)) / (M**2)
    f1pp = -n * (n + 1) * (n + 2) * (u**(n + 3)) / (M**3)
    return V, V * f1, V * (f1**2 + f1p), V * (f1**3 + 3.0 * f1 * f1p + f1pp)


def analytic_kex_exp(vel, M, n, kappa=0.03):
    target = abs(vel) / np.sqrt(kappa)
    u_ta = optimize.brentq(lambda u: np.log(exp_chameleon_derivs(M / u, M, n)[2]) - np.log(target), 0.5, 20.0)
    return M / u_ta, (n / (2.0 * np.sqrt(2.0))) * (u_ta**(n + 1)) * abs(vel) / M


def solve_chameleon_rebound(vel, M=1e-12, n=2, k_IR_frac=0.04, n_k=100):
    phi_ta_est, k_ex = analytic_kex_exp(vel, M, n, kappa=0.03)
    lnk = np.linspace(np.log(k_IR_frac * k_ex), np.log(12.0 * k_ex), n_k)
    dlnk = lnk[1] - lnk[0]
    k_arr = np.exp(lnk)
    K_arr = k_arr / k_ex
    w_lnk = np.full(n_k, dlnk)
    w_lnk[0] *= 0.5
    w_lnk[-1] *= 0.5
    k3_w = (k_arr**3 / (2.0 * np.pi**2)) * w_lnk

    phi_0 = max(5.0 * phi_ta_est, 0.4 * M)
    V0 = exp_chameleon_derivs(phi_0, M, n)[0]
    v_0 = -np.sqrt(max(vel**2 - 2.0 * V0, 0.0))
    beta_scale = abs(vel) / (k_ex**2)

    y0 = np.zeros(2 + 5 * n_k)
    y0[0] = phi_0 / M
    y0[1] = v_0 / (M * k_ex)

    def unpack(y):
        return (y[0], y[1],
                y[2:2 + n_k] + 1j * y[2 + n_k:2 + 2 * n_k],
                y[2 + 2 * n_k:2 + 3 * n_k] + 1j * y[2 + 3 * n_k:2 + 4 * n_k],
                y[2 + 4 * n_k:2 + 5 * n_k])

    def rhs(tau, y):
        x, vx, da, bt, th = unpack(y)
        if x <= 1e-4:
            return np.zeros_like(y)
        V, Vp, Vpp, Vppp = exp_chameleon_derivs(x * M, M, n)
        Om = np.sqrt(K_arr**2 + Vpp / (k_ex**2))
        omega = Om * k_ex
        exp_m2i = np.exp(-2j * th)
        a_full = 1.0 + da
        b = beta_scale * bt
        dphi2 = float(np.dot(k3_w, (np.abs(b)**2 + np.real(a_full * np.conj(b) * exp_m2i)) / omega))
        dvx = (-Vp - 0.5 * Vppp * dphi2) / (M * k_ex**2)
        rate = (Vppp * vx * M * k_ex) / (4.0 * k_ex * omega**2)
        dda = rate * b * np.conj(exp_m2i)
        dbt = (rate / beta_scale) * a_full * exp_m2i
        out = np.empty_like(y)
        out[0], out[1] = vx, dvx
        out[2:2 + n_k], out[2 + n_k:2 + 2 * n_k] = np.real(dda), np.imag(dda)
        out[2 + 2 * n_k:2 + 3 * n_k], out[2 + 3 * n_k:2 + 4 * n_k] = np.real(dbt), np.imag(dbt)
        out[2 + 4 * n_k:2 + 5 * n_k] = Om
        return out

    def ev_exit(tau, y):
        return y[0] - phi_0 / M
    ev_exit.terminal = True
    ev_exit.direction = 1

    tau_est = 3.0 * (phi_0 / abs(vel)) * k_ex
    sol = integrate.solve_ivp(rhs, [0.0, tau_est], y0, method="RK45",
                              rtol=1e-7, atol=1e-10, max_step=0.5, events=ev_exit)
    idx_ta = int(np.argmin(sol.y[0]))
    phi_ta_num = sol.y[0, idx_ta] * M
    xf, vxf, daf, btf, _ = unpack(sol.y[:, -1])
    bf = beta_scale * btf
    Vf, _, Vppf, _ = exp_chameleon_derivs(xf * M, M, n)
    om_f = np.sqrt(k_arr**2 + Vppf)
    nk_f = np.abs(bf)**2
    rho_k_f = (k_arr**3 * nk_f * om_f) / (2.0 * np.pi**2)
    rho_fl_f = float(np.dot(w_lnk, rho_k_f))
    rho_bar_f = 0.5 * (vxf * M * k_ex)**2 + Vf
    rho_tot_i = 0.5 * vel**2

    xt, vxt, _, btt, _ = unpack(sol.y[:, idx_ta])
    Vt, _, Vppt, _ = exp_chameleon_derivs(xt * M, M, n)
    rho_fl_t = float(np.dot(w_lnk, (k_arr**3 * np.abs(beta_scale * btt)**2 * np.sqrt(k_arr**2 + Vppt)) / (2.0 * np.pi**2)))
    Vpp_ta = exp_chameleon_derivs(phi_ta_num, M, n)[2]

    return {
        "phi_ta_num": phi_ta_num, "phi_ta_est": phi_ta_est, "kappa_eff": (vel**2) / (Vpp_ta**2),
        "k_peak": float(k_arr[np.argmax(rho_k_f)]), "k_ex": k_ex,
        "E_fl_ta": rho_fl_t / rho_tot_i, "E_fl_final": rho_fl_f / rho_tot_i,
        "E_err": abs((rho_bar_f + rho_fl_f) / rho_tot_i - 1.0),
        "max_nk": float(np.max(nk_f)),
        "unitarity_err": float(np.max(np.abs(np.abs(1.0 + daf)**2 - nk_f - 1.0))),
    }


def power_law_derivs(phi, Lam, n):
    V = (Lam**4) * ((Lam / phi)**n)
    return V, -n * V / phi, n * (n + 1) * V / (phi**2), -n * (n + 1) * (n + 2) * V / (phi**3)


def solve_powerlaw_rebound(vel, Lam, n, backreaction=True, k_IR_frac=0.05, n_k=80):
    phi_ta_cl = Lam * (2.0 * (Lam**4) / (vel**2)) ** (1.0 / n)
    k_cl = abs(vel) / phi_ta_cl
    kappa = 0.025
    phi_ta_D = Lam * (n * (n + 1) * np.sqrt(kappa) * (Lam**2) / abs(vel)) ** (1.0 / (n + 2))
    k_D = ((n + 2) / (2.0 * np.sqrt(2.0))) * (abs(vel) / phi_ta_D)

    strong = phi_ta_D > phi_ta_cl
    phi_scale = phi_ta_D if (backreaction and strong) else phi_ta_cl
    k_scale = k_D if (backreaction and strong) else k_cl

    lnk = np.linspace(np.log(k_IR_frac * k_scale), np.log(12.0 * k_scale), n_k)
    dlnk = lnk[1] - lnk[0]
    k_arr = np.exp(lnk)
    K_arr = k_arr / k_scale
    w_lnk = np.full(n_k, dlnk)
    w_lnk[0] *= 0.5
    w_lnk[-1] *= 0.5
    k3_w = (k_arr**3 / (2.0 * np.pi**2)) * w_lnk

    phi_0 = 8.0 * phi_scale
    V0 = power_law_derivs(phi_0, Lam, n)[0]
    v_0 = -np.sqrt(max(vel**2 - 2.0 * V0, 0.0))
    beta_scale = min(1.0, abs(vel) / (k_scale**2))

    y0 = np.zeros(2 + 5 * n_k)
    y0[0] = phi_0 / phi_scale
    y0[1] = v_0 / (phi_scale * k_scale)

    def unpack(y):
        return (y[0], y[1],
                y[2:2 + n_k] + 1j * y[2 + n_k:2 + 2 * n_k],
                y[2 + 2 * n_k:2 + 3 * n_k] + 1j * y[2 + 3 * n_k:2 + 4 * n_k],
                y[2 + 4 * n_k:2 + 5 * n_k])

    def rhs(tau, y):
        x, vx, da, bt, th = unpack(y)
        if x <= 1e-4:
            return np.zeros_like(y)
        V, Vp, Vpp, Vppp = power_law_derivs(x * phi_scale, Lam, n)
        Om = np.sqrt(K_arr**2 + Vpp / (k_scale**2))
        omega = Om * k_scale
        exp_m2i = np.exp(-2j * th)
        a_full = 1.0 + da
        b = beta_scale * bt
        dphi2 = float(np.dot(k3_w, (np.abs(b)**2 + np.real(a_full * np.conj(b) * exp_m2i)) / omega)) if backreaction else 0.0
        dvx = (-Vp - 0.5 * Vppp * dphi2) / (phi_scale * k_scale**2)
        rate = (Vppp * vx * phi_scale * k_scale) / (4.0 * k_scale * omega**2)
        dda = rate * b * np.conj(exp_m2i)
        dbt = (rate / beta_scale) * a_full * exp_m2i
        out = np.empty_like(y)
        out[0], out[1] = vx, dvx
        out[2:2 + n_k], out[2 + n_k:2 + 2 * n_k] = np.real(dda), np.imag(dda)
        out[2 + 2 * n_k:2 + 3 * n_k], out[2 + 3 * n_k:2 + 4 * n_k] = np.real(dbt), np.imag(dbt)
        out[2 + 4 * n_k:2 + 5 * n_k] = Om
        return out

    def ev_exit(tau, y):
        return y[0] - phi_0 / phi_scale
    ev_exit.terminal = True
    ev_exit.direction = 1

    sol = integrate.solve_ivp(rhs, [0.0, 3.5 * (phi_0 / abs(vel)) * k_scale], y0,
                              method="RK45", rtol=1e-7, atol=1e-10, max_step=0.5, events=ev_exit)
    phi_ta_num = float(np.min(sol.y[0])) * phi_scale
    phis = sol.y[0] * phi_scale
    phidots = sol.y[1] * phi_scale * k_scale
    A0_max = max(abs(power_law_derivs(ph, Lam, n)[3] * pd) / (2.0 * power_law_derivs(ph, Lam, n)[2]**1.5)
                 for ph, pd in zip(phis, phidots) if ph > 0)

    xf, vxf, _, btf, _ = unpack(sol.y[:, -1])
    bf = beta_scale * btf
    Vf, _, Vppf, _ = power_law_derivs(xf * phi_scale, Lam, n)
    om_f = np.sqrt(k_arr**2 + Vppf)
    rho_k_f = (k_arr**3 * np.abs(bf)**2 * om_f) / (2.0 * np.pi**2)
    rho_fl_f = float(np.dot(w_lnk, rho_k_f))
    rho_bar_f = 0.5 * (vxf * phi_scale * k_scale)**2 + Vf
    rho_tot_i = 0.5 * vel**2
    V_ta = power_law_derivs(phi_ta_num, Lam, n)[0]
    V4_ta = n * (n + 1) * (n + 2) * (n + 3) * V_ta / (phi_ta_num**4)
    Lam5_ta = (120.0 * (phi_ta_num**5)) / (n * (n + 1) * (n + 2) * (n + 3) * (n + 4) * V_ta)

    return {
        "phi_ta": phi_ta_num, "A0_max": float(A0_max),
        "k_peak": float(k_arr[np.argmax(rho_k_f)]), "k_D": float(k_D),
        "E_fl_frac": rho_fl_f / rho_tot_i,
        "E_err": abs((rho_bar_f + rho_fl_f) / rho_tot_i - 1.0) if backreaction else 0.0,
        "V4_ta": float(V4_ta), "Lam5_ta": float(Lam5_ta),
    }


# =============================================================================
# SECTION 0: Validation Anchor — Erickcek et al. (1304.0009, 1310.5149)
# =============================================================================
def run_section0_anchor(sm_smpe, sm_lat):
    print("=" * 78)
    print("SECTION 0: VALIDATION ANCHOR — ERICKCEK ET AL. (arXiv:1304.0009, 1310.5149)")
    print("=" * 78)

    # 0A: Single-species kick integrals (7/8 fermion, 1 boson)
    for label, is_f, exact in [("fermion", True, 0.875), ("boson", False, 1.0)]:
        val = integrate.quad(lambda lnx: 3.0 * thermal_integrals_single(np.exp(lnx), is_f)[2], -12, 4.0, limit=100)[0]
        assert abs(val - exact) < 2e-5, f"Single-kick integral mismatch for {label}: {val}"
        print(f"  [0A] Single-species kick integral ({label:7s}): {val:.6f} (exact {exact:.6f})")

    # 0A: SMPE kicks & Dip 3-4
    T_scan = np.geomspace(1e-5, 1e3, 12000)
    sig_smpe = np.interp(np.log(T_scan), sm_smpe.lnT, sm_smpe.sigma)
    sig_lat = np.interp(np.log(T_scan), sm_lat.lnT, sm_lat.sigma)

    def peak_in(sig_arr, tlo, thi, find_min=False):
        m = (T_scan >= tlo) & (T_scan <= thi)
        idx = int(np.argmin(sig_arr[m]) if find_min else np.argmax(sig_arr[m]))
        return float(T_scan[m][idx]), float(sig_arr[m][idx])

    T1, s1 = peak_in(sig_smpe, 10.0, 200.0)
    Tdip, sdip = peak_in(sig_smpe, 1e-3, 2e-2, find_min=True)
    T4, s4 = peak_in(sig_smpe, 1e-5, 5e-3)
    Tqcd, sqcd = peak_in(sig_lat, 0.05, 1.0)
    b1_approx, b1_ex = np.sqrt(1.0 / (3.0 * s1)), np.sqrt((2.0 + s1) / (6.0 * s1))
    b4_approx, b4_ex = np.sqrt(1.0 / (3.0 * s4)), np.sqrt((2.0 + s4) / (6.0 * s4))
    assert abs(s1 - 0.03583) < 5e-4 and abs(b1_approx - 3.05) < 0.02
    assert abs(sdip - 0.00026) < 2e-5 and abs(Tdip * 1e3 - 7.4) < 0.2
    assert abs(s4 - 0.0998) < 5e-4 and abs(b4_approx - 1.83) < 0.02
    print(f"  [0A] SMPE Kick 1: Sigma_max={s1:.5f} at T={T1:.1f} GeV, beta_surf={b1_approx:.2f} (exact {b1_ex:.2f})")
    print(f"  [0A] SMPE Dip 3-4: Sigma_min={sdip:.5f} at T={Tdip*1e3:.2f} MeV (Erickcek: 0.00026 at 7.4 MeV)")
    print(f"  [0A] SMPE Kick 4 (e+e-): Sigma_max={s4:.5f} at T={T4*1e3:.3f} MeV, beta_surf={b4_approx:.2f} (exact {b4_ex:.2f})")
    print(f"  [0A] Smooth Lattice-QCD crossover: Sigma_max={sqcd:.5f} at T={Tqcd*1e3:.1f} MeV")

    # Non-surfing displacements & surfing at beta=3.1
    T_i = 2000.0
    ln_f_i = np.log(T_i) + (1.0 / 3.0) * np.log(sm_smpe.eval_all(T_i)[1])

    def run_cham_bg(beta, phi_i):
        def rhs(p, y):
            phi, v = y
            TJ = sm_smpe.T_from_f(ln_f_i + beta * (phi_i - phi) - p)
            sig = sm_smpe.eval_all(max(TJ, 1e-6))[2]
            fac = max(1e-8, 1.0 - v * v / 6.0)
            return [v, -v * fac - 3.0 * beta * sig * fac]
        ev = lambda p, y: y[0]
        ev.terminal, ev.direction = True, -1
        sol = integrate.solve_ivp(rhs, [0.0, 28.0], [phi_i, 0.0], rtol=1e-9, atol=1e-11, max_step=0.05, events=ev)
        pf, phif, vf = sol.t[-1], sol.y[0, -1], sol.y[1, -1]
        TJf = sm_smpe.T_from_f(ln_f_i + beta * (phi_i - phif) - pf)
        gf = sm_smpe.eval_all(max(TJf, 1e-6))[0]
        phidotf = vf * TJf**2 * np.sqrt((np.pi**2 / 30.0) * gf / (3.0 - 0.5 * vf**2))
        return phif - phi_i, vf, TJf, phidotf

    d01, _, _, _ = run_cham_bg(0.1, 10.0)
    d15, _, _, _ = run_cham_bg(1.5, 10.0)
    _, v31, T31, pd31 = run_cham_bg(3.1, 2.0)
    assert abs(d01 / 0.1 + 1.55) < 0.03 and abs(d15 + 3.42) < 0.05
    assert abs(v31 + 1.0 / 3.1) < 0.015
    print(f"  [0A] Chameleon SMPE kicks: Delta_phi(beta=0.1)/beta={d01/0.1:.3f}, Delta_phi(beta=1.5)={d15:.3f};")
    print(f"       Surfing beta=3.1: T_s={T31:.1f} GeV, varphi'={v31:.4f} (-1/beta={-1/3.1:.4f}), |dot_phi|={abs(pd31):.3e} GeV^2")

    # 0B: Coupled Bogoliubov + first-order backreaction chameleon rebound
    for vel, _ in [(-0.1, 1.94e13), (-100.0, 2.5e16), (-20000.0, 5.5e18)]:
        res = solve_chameleon_rebound(vel, M=1e-12, n=2, n_k=100)
        assert res["E_err"] < 1e-7, f"Energy conservation error {res['E_err']}"
        assert res["unitarity_err"] < 1e-11, f"Unitarity error {res['unitarity_err']}"
        assert 0.70 < res["E_fl_final"] < 0.85
        assert abs(res["k_peak"] / res["k_ex"] - 1.0) < 0.10
        print(f"  [0B] Chameleon rebound dot_phi={vel:8.1f} GeV^2: phi_ta/M={res['phi_ta_num']/1e-12:.5f} (kappa={res['kappa_eff']:.4f}), "
              f"k_pk={res['k_peak']:.3e} GeV (k_ex={res['k_ex']:.3e}, ratio={res['k_peak']/res['k_ex']:.3f}), "
              f"E_fl/E={res['E_fl_final']:.3f}, E_err={res['E_err']:.2e}")


# =============================================================================
# SECTION 1: Class 1 — Symmetron Models (Lambda_EFT = M)
# =============================================================================
def run_section1_symmetron(sm_lat, sm_smpe):
    print("\n" + "=" * 78)
    print("SECTION 1: CLASS 1 — SYMMETRON MODELS (Lambda_EFT = M)")
    print("=" * 78)

    # 1A-S1: At-minimum thermal-mass modulation adiabaticity A_0(T) = (M/M_Pl) * C(T)
    T_grid = np.geomspace(1e-5, 1e3, 4000)
    g_arr = np.interp(np.log(T_grid), sm_lat.lnT, sm_lat.g_star)
    gs_arr = np.interp(np.log(T_grid), sm_lat.lnT, sm_lat.g_star_s)
    sig_arr = np.interp(np.log(T_grid), sm_lat.lnT, sm_lat.sigma)
    fm_arr = (gs_arr / 3.91) * (3.36 / g_arr) * (T_EQ_GEV / T_grid)
    stot = sig_arr + fm_arr
    lna = -np.log(T_grid) - (1.0 / 3.0) * np.log(gs_arr)
    lnQ = np.log(g_arr) - (2.0 / 3.0) * np.log(gs_arr) + 2.0 * np.log(T_grid) + np.log(stot)
    C_T = np.abs(np.gradient(lnQ, lna)) / (2.0 * np.sqrt(3.0 * stot))

    m_pre = (T_grid >= 1e-3) & (T_grid <= 500.0)
    m_all = (T_grid >= 1e-5) & (T_grid <= 500.0)
    i_pre = int(np.argmax(C_T[m_pre]))
    i_all = int(np.argmax(C_T[m_all]))
    C_pre, T_pre = float(C_T[m_pre][i_pre]), float(T_grid[m_pre][i_pre])
    C_all, T_all = float(C_T[m_all][i_all]), float(T_grid[m_all][i_all])
    rho_stot = (np.pi**2 / 30.0) * g_arr * (T_grid**4) * stot
    assert np.all(np.diff(rho_stot) > 0), "Smooth lattice-QCD rho_R*(Sigma+f_m) must be strictly monotonic"
    assert abs(C_pre - 98.1) < 2.0 and abs(C_all - 352.7) < 5.0
    print("  [1A-S1] Smooth lattice-QCD monotonicity verified (strictly monotonic on [10 keV, 1 TeV]).")
    print(f"          Pre-BBN  [1 MeV, 500 GeV]: max C = {C_pre:6.1f} at T={T_pre*1e3:.2f} MeV -> A_0>=1 iff M/M_Pl >= {1/C_pre:.2e}")
    print(f"          Post-e+e-[10 keV, 500 GeV]: max C = {C_all:6.1f} at T={T_all*1e6:.1f} keV -> A_0>=1 iff M/M_Pl >= {1/C_all:.2e}")
    print(f"          LLR-viable M <= 1e-4 M_Pl: max A_0 = {C_all*1e-4:.4f} << 1 (strictly adiabatic at phi=0!).")

    # Bogoliubov ODE check across e+e- kick at weakly coupled M/M_Pl = 1e-2 (where A_0 = 3.55 > 1)
    M_rat_s1 = 1e-2
    T_s1 = 1e-3
    _, gi, gsi, _, _, _, _ = sm_lat.fast_from_lnf(float(np.interp(np.log(T_s1), sm_lat.lnT, sm_lat.ln_f)))
    lnf_i = np.log(T_s1) + (1.0 / 3.0) * np.log(gsi)
    K_s1 = np.geomspace(0.02, 4.0, 24)
    nK = len(K_s1)
    _, _, _, sig0, fm0, _, _ = sm_lat.fast_from_lnf(lnf_i)
    om0 = np.sqrt(K_s1**2 + 3.0 * (1.0 / M_rat_s1**2) * (sig0 + fm0))
    y0 = np.zeros(4 * nK)
    y0[:nK] = 1.0 / np.sqrt(2.0 * om0)
    y0[3 * nK:] = -np.sqrt(0.5 * om0)

    def rhs_s1(p, y):
        _, g, gs, sig, fm, _, _ = sm_lat.fast_from_lnf(lnf_i - p)
        aH = np.exp(-p) * np.sqrt((g / gi) * ((gsi / gs) ** (4.0 / 3.0)))
        om2 = K_s1**2 + (aH**2) * 3.0 * (1.0 / M_rat_s1**2) * (sig + fm)
        inv = 1.0 / aH
        out = np.empty_like(y)
        out[:nK] = y[2 * nK:3 * nK] * inv
        out[nK:2 * nK] = y[3 * nK:] * inv
        out[2 * nK:3 * nK] = -om2 * y[:nK] * inv
        out[3 * nK:] = -om2 * y[nK:2 * nK] * inv
        return out

    sol_s1 = integrate.solve_ivp(rhs_s1, [0.0, 4.0], y0, method="DOP853", rtol=1e-8, atol=1e-10)
    yf = sol_s1.y[:, -1]
    Tf, gf, gsf, sigf, fmf, _, _ = sm_lat.fast_from_lnf(lnf_i - 4.0)
    aHf = np.exp(-4.0) * np.sqrt((gf / gi) * ((gsi / gsf) ** (4.0 / 3.0)))
    om2_f = K_s1**2 + (aHf**2) * 3.0 * (1.0 / M_rat_s1**2) * (sigf + fmf)
    om_f = np.sqrt(om2_f)
    nk_s1 = np.maximum(0.0, 0.5 * ((yf[2 * nK:3 * nK]**2 + yf[3 * nK:]**2) + om2_f * (yf[:nK]**2 + yf[nK:2 * nK]**2)) / om_f - 0.5)
    H_f = np.sqrt((np.pi**2 / 30.0) * gf * Tf**4 / (3.0 * MPL**2))
    k_phys_f = (K_s1 / aHf) * H_f
    rho_fl_s1 = float(np.trapezoid((k_phys_f**3 / (2.0 * np.pi**2)) * nk_s1 * (om_f / aHf) * H_f, x=np.log(K_s1)))
    rho_R_f = 3.0 * H_f**2 * MPL**2
    k_pk_s1 = float(k_phys_f[np.argmax((k_phys_f**3) * nk_s1 * om_f)])
    assert np.max(nk_s1) > 0.05 and rho_fl_s1 / rho_R_f < 1e-60 and k_pk_s1 / (M_rat_s1 * MPL) < 1e-30
    print(f"          Weak-coupling ODE check (M=1e-2 M_Pl across e+e-): max(n_k)={np.max(nk_s1):.3f}, "
          f"k_pk/H_f={k_pk_s1/H_f:.2f}, k_pk/M={k_pk_s1/(M_rat_s1*MPL):.2e}, rho_fl/rho_R={rho_fl_s1/rho_R_f:.2e}")

    # 1A-S2: Pre-BBN tachyonic symmetry breaking (high-mu / lab symmetrons)
    muM_grid = np.sqrt(rho_stot)
    muM_1MeV = float(np.interp(1e-3, T_grid, muM_grid))
    muM_40keV = float(np.interp(4e-5, T_grid, muM_grid))
    print(f"  [1A-S2] Pre-BBN tachyonic threshold: mu*M > {muM_1MeV:.2e} GeV^2 (T=1 MeV), > {muM_40keV:.2e} GeV^2 (T=40 keV).")
    for M_GeV, mu_GeV, lam in [(1e4, 1e-11, 1e-10), (1e6, 1e-12, 1e-10), (1e10, 1e-15, 1e-10)]:
        T_c = float(np.interp(mu_GeV * M_GeV, muM_grid, T_grid))
        g_c = sm_lat.eval_all(T_c)[0]
        H_c = np.sqrt((np.pi**2 / 30.0) * g_c * T_c**4 / (3.0 * MPL**2))
        ic = int(np.argmin(np.abs(T_grid - T_c)))
        alpha_tr = abs(np.log(muM_grid[min(ic + 1, len(T_grid) - 1)] / muM_grid[max(ic - 1, 0)]) /
                       np.log(T_grid[min(ic + 1, len(T_grid) - 1)] / T_grid[max(ic - 1, 0)])) * 2.0
        k_KZ = (alpha_tr * H_c * mu_GeV**2) ** (1.0 / 3.0)
        H_dt_spin = (0.5 * H_c / mu_GeV) * np.log(4.0 * np.pi**2 / lam)
        assert H_dt_spin < 1e-5 and mu_GeV / M_GeV < 1e-10 and T_c < M_GeV
        print(f"          Lab benchmark M={M_GeV:.0e} GeV, mu={mu_GeV*1e9:.0e} eV, lam={lam:.0e}: "
              f"T_c={T_c:.3g} GeV, mu/H_c={mu_GeV/H_c:.2e}, k_KZ={k_KZ:.2e} GeV, H_c*dt_spin={H_dt_spin:.2e}, mu/M={mu_GeV/M_GeV:.1e}")

    # 1A-S3: Displaced phi_i != 0 — Boltzmann-tail tachyonic thresholds & dlnR_eff Mathieu resonance
    print("  [1A-S3] Displaced phi_i != 0 (R(T) = g_* g_*S^{-4/3} Sigma(T) equilibrium perturbation mass):")
    for name, tlo, thi in [("EW tail", 5.0, 100.0), ("QCD/muon tail", 3e-3, 0.15), ("e+e- tail", 1.5e-5, 2e-4)]:
        m = (sm_lat.T >= tlo) & (sm_lat.T <= thi)
        w = sm_lat.sigma[m] / (sm_lat.sigma[m] + sm_lat.fm[m])
        qd = (1.0 + sm_lat.dlnR_eff[m]) * w - 0.5
        ed = sm_lat.dlnR_eff[m] * w - (1.0 - w)
        iq, ie = int(np.argmax(qd)), int(np.argmax(ed))
        xq, xe = 1.0 / np.sqrt(qd[iq]), 1.0 / np.sqrt(ed[ie])
        print(f"          Tachyonic threshold [{name:13s}]: quad x_tach={xq:.3f}, exp x_tach={xe:.3f} (at T={sm_lat.T[m][iq]:.4g} GeV)")

    def floquet_dlnR(phi_i, T_start, p_span, A_type="quad"):
        _, gi, gsi, _, _, _, _ = sm_lat.fast_from_lnf(float(np.interp(np.log(T_start), sm_lat.lnT, sm_lat.ln_f)))
        lnfi = np.log(T_start) + (1.0 / 3.0) * np.log(gsi)
        p_grid = np.linspace(0.0, p_span, 1500)
        dp = p_grid[1] - p_grid[0]
        lt_a = np.interp(lnfi - p_grid, sm_lat.ln_f, sm_lat.lnT)
        g_a = np.interp(lt_a, sm_lat.lnT, sm_lat.g_star)
        gs_a = np.interp(lt_a, sm_lat.lnT, sm_lat.g_star_s)
        sig_a = np.interp(lt_a, sm_lat.lnT, sm_lat.sigma)
        fm_a = np.interp(lt_a, sm_lat.lnT, sm_lat.fm)
        dR_a = np.interp(lt_a, sm_lat.lnT, sm_lat.dlnR)
        dGS_a = np.interp(lt_a, sm_lat.lnT, sm_lat.dlnGS)
        st_a = sig_a + fm_a
        dR_eff = (dR_a / (1.0 + dGS_a / 3.0)) * (sig_a / st_a)
        cb_a = (1.0 + dR_eff) if A_type == "quad" else dR_eff
        Om0 = np.sqrt(3.0 * st_a)
        X = phi_i * np.exp(-0.5 * p_grid) * np.sqrt(Om0[0] / Om0)
        soft = (1.0 / (1.0 + 0.5 * X**2)) if A_type == "quad" else 1.0
        q = (3.0 / 8.0) * cb_a * (X**2) * soft
        om_bg = Om0 * np.sqrt(np.maximum(0.1, 1.0 - q))
        aH = np.sqrt((g_a / gi) * ((gsi / gs_a) ** (4.0 / 3.0))) * np.exp(-p_grid)
        Ku_grid = np.geomspace(5e-4, 2.0, 350)
        u = (Ku_grid[:, None]**2) / ((aH[None, :]**2) * (om_bg[None, :]**2))
        disc = np.where(q[None, :] > 0.0, q[None, :]**2 - (u - q[None, :])**2, 0.0)
        Gv = 2.0 * np.trapezoid(0.5 * np.sqrt(np.maximum(0.0, disc)) * om_bg[None, :], dx=dp, axis=1)
        idx = int(np.argmax(Gv))
        return float(Gv[idx]), float(Ku_grid[idx])

    def run_sym_ode(M_rat, phi_i, Ku_list, T_start, p_span, A_type="quad"):
        alpha_M = 1.0 / M_rat
        Ai = (1.0 + 0.5 * phi_i**2) if A_type == "quad" else np.exp(0.5 * phi_i**2)
        _, gi, gsi, sigi, fmi, dRi, dGSi = sm_lat.fast_from_lnf(float(np.interp(np.log(T_start), sm_lat.lnT, sm_lat.ln_f)))
        lnfi = np.log(T_start) + (1.0 / 3.0) * np.log(gsi) + np.log(Ai)

        def meff2(x, sig, fm, dR, dGS):
            if A_type == "quad":
                A = 1.0 + 0.5 * x * x
                ApA, AppA = x / A, 1.0 / A
            else:
                ApA, AppA = x, 1.0 + x * x
            coef = AppA - (ApA**2) * (1.0 + dR / (1.0 + dGS / 3.0))
            return 3.0 * (alpha_M**2) * (coef * sig + AppA * fm)

        K_arr = np.asarray(Ku_list) * alpha_M
        nk_n = len(K_arr)
        om0 = np.sqrt(np.maximum(1e-6, K_arr**2 + meff2(phi_i, sigi, fmi, dRi, dGSi)))
        y0 = np.zeros(2 + 4 * nk_n)
        y0[0] = phi_i
        y0[2:2 + nk_n] = 1.0 / np.sqrt(2.0 * om0)
        y0[2 + 3 * nk_n:] = -np.sqrt(0.5 * om0)

        def rhs(p, y):
            x, vx = y[0], y[1]
            A = (1.0 + 0.5 * x * x) if A_type == "quad" else np.exp(0.5 * x * x)
            ApA = (x / A) if A_type == "quad" else x
            _, g, gs, sig, fm, dR, dGS = sm_lat.fast_from_lnf(lnfi - np.log(A) - p)
            stot = sig + fm
            fac = max(1e-6, 1.0 - (vx / alpha_M)**2 / 6.0)
            ddx = -(1.0 + 0.5 * stot) * vx * fac - 3.0 * (alpha_M**2) * ApA * stot * fac
            aH = np.exp(-p) * np.sqrt((g / gi) * ((gsi / gs) ** (4.0 / 3.0)) / fac)
            om2 = K_arr**2 + (aH**2) * meff2(x, sig, fm, dR, dGS) * fac
            inv = 1.0 / aH
            out = np.empty_like(y)
            out[0], out[1] = vx, ddx
            out[2:2 + nk_n] = y[2 + 2 * nk_n:2 + 3 * nk_n] * inv
            out[2 + nk_n:2 + 2 * nk_n] = y[2 + 3 * nk_n:] * inv
            out[2 + 2 * nk_n:2 + 3 * nk_n] = -om2 * y[2:2 + nk_n] * inv
            out[2 + 3 * nk_n:] = -om2 * y[2 + nk_n:2 + 2 * nk_n] * inv
            return out

        sol = integrate.solve_ivp(rhs, [0.0, p_span], y0, method="DOP853", rtol=1e-7, atol=1e-9)
        yf = sol.y[:, -1]
        xf, vxf = yf[0], yf[1]
        Af = (1.0 + 0.5 * xf * xf) if A_type == "quad" else np.exp(0.5 * xf * xf)
        _, gf, gsf, sigf, fmf, dRf, dGSf = sm_lat.fast_from_lnf(lnfi - np.log(Af) - p_span)
        facf = max(1e-6, 1.0 - (vxf / alpha_M)**2 / 6.0)
        aHf = np.exp(-p_span) * np.sqrt((gf / gi) * ((gsi / gsf) ** (4.0 / 3.0)) / facf)
        om2 = K_arr**2 + (aHf**2) * max(meff2(xf, sigf, fmf, dRf, dGSf), 0.0) * facf
        om = np.sqrt(np.maximum(1e-12, om2))
        c2 = yf[2:2 + nk_n]**2 + yf[2 + nk_n:2 + 2 * nk_n]**2
        p2 = yf[2 + 2 * nk_n:2 + 3 * nk_n]**2 + yf[2 + 3 * nk_n:]**2
        return np.maximum(1e-30, 0.5 * (p2 + om2 * c2) / om - 0.5)

    for A_type in ["quad", "exp"]:
        G0, Ku_pk = floquet_dlnR(0.3, 0.14, 1.5, A_type=A_type)
        for M_rat in [1e-3, 3e-4]:
            nks = run_sym_ode(M_rat, 0.3, [1e-5, Ku_pk * 0.85, Ku_pk, Ku_pk * 1.15], 0.14, 1.5, A_type=A_type)
            ln_ode = float(np.log(np.max(nks[1:])))
            ln_flq = G0 / M_rat
            rel = abs(ln_ode - ln_flq) / ln_flq
            assert rel < 0.18, f"Floquet vs ODE mismatch ({A_type}, {M_rat}): {ln_ode} vs {ln_flq}"
            assert ln_ode > float(np.log(nks[0])) + 3.0, "Resonant band must beat algebraic k~0 secular drift"
            print(f"          Floquet vs ODE ({A_type:4s}, phi_i/M=0.3, M/M_Pl={M_rat:.0e}): "
                  f"Floquet={ln_flq:6.2f}, ODE ln(n_k_pk)={ln_ode:6.2f} (k~0 drift={np.log(nks[0]):5.2f})")

    for phi_ref in [0.3, 0.5]:
        for kick_name, T_s, p_sp in [("EW (200->10 GeV)", 200.0, 3.0),
                                     ("QCDPT tail (0.14->0.03 GeV)", 0.14, 1.8),
                                     ("Full QCDPT (0.40->0.04 GeV)", 0.40, 2.5),
                                     ("e+e- (1.5->0.07 MeV)", 1.5e-3, 3.0)]:
            T_mid = T_s / 3.0
            g_m, _, sig_m = sm_lat.eval_all(T_mid)
            H_m = np.sqrt((np.pi**2 / 30.0) * g_m * T_mid**4 / (3.0 * MPL**2))
            parts = []
            for A_type in ["quad", "exp"]:
                G0, _ = floquet_dlnR(phi_ref, T_s, p_sp, A_type=A_type)
                m_rat = 1e-4
                for _ in range(15):
                    ln_br = np.log((8.0 * np.pi**2 * (phi_ref**2) / (3.0 * max(sig_m, 1e-3))) * (m_rat**4) * ((MPL / H_m)**2))
                    m_rat = G0 / max(ln_br, 10.0)
                parts.append(f"{A_type}: M/M_Pl<={m_rat:.2e} (A2>={1/m_rat**2:.2e})")
            print(f"          O(1) BR [phi/M={phi_ref:.1f}, {kick_name:27s}]: " + " | ".join(parts))

    g_ew, _, sig_ew = sm_lat.eval_all(100.0)
    rho_ew = (np.pi**2 / 30.0) * g_ew * (100.0**4)
    M_gut = 1e-4 * MPL
    lam_crit_ew = rho_ew * sig_ew / (3.0 * (M_gut**2) * ((0.1 * M_gut)**2))
    print(f"          Large-lambda quartic threshold (M=1e-4 M_Pl, T=100 GeV, phi_i=0.1 M): lambda_crit = {lam_crit_ew:.2e}")

    # 1B: UV-saturated / dark-energy symmetron (1107.2112 Sec. IV.B) with explicit k < M cutoff & unitarity check
    q_grid = np.geomspace(1e-5, 12.0, 3000)
    q_pk_1B = float(optimize.minimize_scalar(lambda q: -(q**4) * (kn(1, 2.0 * q)**2),
                                             bounds=(0.4, 1.0), method="bounded", options={"xatol": 1e-7}).x)
    I_1B = integrate.quad(lambda q: (q**3) * (kn(1, 2.0 * q)**2), 0.0, np.inf)[0]
    assert abs(I_1B - 1.0 / 24.0) < 1e-8 and abs(q_pk_1B - 0.66579) < 1e-4

    # Cumulative integral I_1B(q_cut) = int_0^{q_cut} q^3 K_1(2q)^2 dq
    val_1B = (q_grid**3) * (kn(1, 2.0 * q_grid)**2)
    I_1B_cum = np.zeros_like(q_grid)
    I_1B_cum[0] = (q_grid[0]**2) / 8.0
    for i in range(1, len(q_grid)):
        I_1B_cum[i] = I_1B_cum[i - 1] + 0.5 * (val_1B[i] + val_1B[i - 1]) * (q_grid[i] - q_grid[i - 1])

    def I_1B_at(qc):
        if qc < q_grid[0]:
            return (qc**2) / 8.0
        if qc > q_grid[-1]:
            return 1.0 / 24.0
        return float(np.interp(qc, q_grid, I_1B_cum))

    # Validate Born n_q = 4 eta^4 K_1(2q)^2 vs DOP853 Bogoliubov ODE at eta = 1e-2
    eta_t = 1e-2
    q_t = np.array([0.2, q_pk_1B, 1.5, 3.0])
    nk_ode_1B = []
    for q in q_t:
        def rhs_1B(s, y):
            ar, ai, br, bi, th = y
            om2 = q * q + (eta_t**2) * ((1.0 + s * s) ** (-1.5))
            rate = (-3.0 * (eta_t**2) * s * ((1.0 + s * s) ** (-2.5))) / (4.0 * om2)
            c2, s2 = np.cos(2.0 * th), np.sin(2.0 * th)
            return [rate * (br * c2 - bi * s2), rate * (br * s2 + bi * c2),
                    rate * (ar * c2 + ai * s2), rate * (ai * c2 - ar * s2), np.sqrt(om2)]
        sol = integrate.solve_ivp(rhs_1B, [-150.0, 150.0], [1.0, 0.0, 0.0, 0.0, 0.0],
                                  method="DOP853", rtol=1e-10, atol=1e-13)
        nk_ode_1B.append(sol.y[2, -1]**2 + sol.y[3, -1]**2)
    nk_ode_1B = np.array(nk_ode_1B)
    nk_born_1B = 4.0 * (eta_t**4) * (kn(1, 2.0 * q_t)**2)
    rel_1B = float(np.max(np.abs(nk_ode_1B - nk_born_1B) / nk_born_1B))
    assert rel_1B < 1e-3, f"Class 1B Born vs ODE error {rel_1B}"

    T_i = 1000.0
    ln_f_1000 = np.log(T_i) + (1.0 / 3.0) * np.log(sm_lat.eval_all(T_i)[1])

    def bg_1B(phi_i):
        Ai = 1.0 + phi_i
        def rhs(p, y):
            phi, v = y
            A = 1.0 + abs(phi)
            TJ = sm_lat.T_from_f(ln_f_1000 + np.log(Ai / A) - p)
            sig = sm_lat.eval_all(TJ)[2]
            fac = max(1e-6, 1.0 - v * v / 6.0)
            return [v, -(1.0 + 0.5 * sig) * v * fac - 3.0 * (1.0 / A) * sig * fac]
        ev = lambda p, y: y[0]
        ev.terminal, ev.direction = True, -1
        sol = integrate.solve_ivp(rhs, [0.0, 26.0], [phi_i, 0.0], rtol=1e-9, atol=1e-11, max_step=0.05, events=ev)
        ph, vh = sol.t_events[0][0], abs(sol.y_events[0][0][1])
        Th = sm_lat.T_from_f(ln_f_1000 + np.log(Ai) - ph)
        gh, _, sigh = sm_lat.eval_all(Th)
        Hh = np.sqrt((np.pi**2 / 30.0) * gh * Th**4 / (3.0 * MPL**2 * (1.0 - vh * vh / 6.0)))
        return Th, vh, Hh, sigh

    Th_01, vh_01, Hh_01, sh_01 = bg_1B(0.01)
    K_1B = 0.5 * (vh_01 * Hh_01 * MPL)**2
    M_eft_1B = (q_pk_1B * vh_01 * Hh_01 * MPL**2) ** (1.0 / 3.0)
    M_unit_1B = (3.0 * np.sqrt(sh_01) * Hh_01 * MPL**2) ** (1.0 / 3.0)
    # Global maximum of rho_fl(k < M)/K across all M
    im_1B = int(np.argmax(I_1B_cum * (q_grid ** (-4.0 / 3.0))))
    q_star_1B = float(q_grid[im_1B])
    M_peak_1B = (q_star_1B * vh_01 * Hh_01 * MPL**2) ** (1.0 / 3.0)
    m_in_pk1B = np.sqrt(3.0 * sh_01) * (MPL / M_peak_1B) * Hh_01
    rho_max_1B = (2.0 * m_in_pk1B**4 / np.pi**2) * float(I_1B_cum[im_1B]) / K_1B
    assert rho_max_1B < 1e-19 and M_unit_1B > M_eft_1B
    print(f"  [1B]    UV-saturated symmetron: q_pk={q_pk_1B:.5f}, int q^3 K_1^2={I_1B:.8f} (1/24), ODE vs Born max rel err={rel_1B:.2e}")
    print(f"          phi_i=0.01 M_Pl hits throat at T_hit={Th_01:.1f} GeV (v_hit={vh_01:.4f}, Sigma={sh_01:.4f}, H_hit={Hh_01:.2e} GeV):")
    print(f"          Thresholds: M_unit (|V''''(0)|=1) = {M_unit_1B:.2e} GeV > M_EFT (k_pk=M) = {M_eft_1B:.2e} GeV;")
    print(f"          Global max rho_fl(k<M)/K across all M: {rho_max_1B:.2e} (at M={M_peak_1B:.2e} GeV, q_*={q_star_1B:.4f}):")
    for M_val in [1e-4 * MPL, 1e8, M_unit_1B, 1e6, 1e4]:
        phi_c_v = (M_val**2) / MPL
        t_c_v = phi_c_v / (vh_01 * Hh_01 * MPL)
        k_pk_v = q_pk_1B / t_c_v
        m_in_v = np.sqrt(3.0 * sh_01) * (MPL / M_val) * Hh_01
        V4_v = 3.0 * (m_in_v / phi_c_v)**2
        rho_cut_v = (2.0 * m_in_v**4 / np.pi**2) * I_1B_at(M_val * t_c_v) / K_1B
        rho_unc_v = (m_in_v**4) / (12.0 * np.pi**2 * K_1B)
        A0_v = 1.261 / (m_in_v * t_c_v)
        if M_val == 1e4:
            rho_sq = (9.0 / (2.0 * np.pi**2)) * (sh_01**2 / vh_01**4) * (M_val / MPL)**2
            assert abs(rho_cut_v / rho_sq - 1.0) < 1e-3 and rho_cut_v < 1e-25
        print(f"            M={M_val:8.2e} GeV: A_0={A0_v:8.2e}, k_pk/M={k_pk_v/M_val:.2e}, |V4(0)|={V4_v:.2e}, "
              f"rho(k<M)/K={rho_cut_v:.2e} (uncut={rho_unc_v:.2e})")

    # 1C: Generalized higher-power symmetron (n=4)
    T_half = 2.0 * ellipk(0.5)
    q_arr = np.geomspace(0.05, 5.0, 160)
    dlnq = np.log(q_arr[1] / q_arr[0])

    def solve_1C(n_half):
        nq = len(q_arr)
        om0 = np.sqrt(q_arr**2 + 3.0)
        y0 = np.zeros(2 + 4 * nq)
        y0[0] = 1.0
        y0[2:2 + nq] = 1.0 / np.sqrt(2.0 * om0)
        y0[2 + 3 * nq:] = -np.sqrt(0.5 * om0)

        def rhs(s, y):
            x, v = y[0], y[1]
            om2 = q_arr**2 + 3.0 * x * x
            out = np.empty_like(y)
            out[0], out[1] = v, -(x**3)
            out[2:2 + nq] = y[2 + 2 * nq:2 + 3 * nq]
            out[2 + nq:2 + 2 * nq] = y[2 + 3 * nq:]
            out[2 + 2 * nq:2 + 3 * nq] = -om2 * y[2:2 + nq]
            out[2 + 3 * nq:] = -om2 * y[2 + nq:2 + 2 * nq]
            return out

        sol = integrate.solve_ivp(rhs, [0.0, n_half * T_half], y0, method="DOP853", rtol=1e-9, atol=1e-11)
        yf = sol.y[:, -1]
        om2_f = q_arr**2 + 3.0 * yf[0]**2
        om_f = np.sqrt(om2_f)
        nk = np.maximum(0.0, 0.5 * ((yf[2 + 2 * nq:2 + 3 * nq]**2 + yf[2 + 3 * nq:]**2) +
                                    om2_f * (yf[2:2 + nq]**2 + yf[2 + nq:2 + 2 * nq]**2)) / om_f - 0.5)
        spec = (q_arr**3 / (2.0 * np.pi**2)) * nk * om_f
        return float(np.max(nk)), float(q_arr[np.argmax(spec)]), float(4.0 * np.trapezoid(spec, dx=dlnq))

    nk1, q1, c1 = solve_1C(1)
    nk40, q40, c40 = solve_1C(40)
    assert abs(c1 - 0.0524) < 0.003 and nk40 > 5e3
    print(f"  [1C]    n=4 generalized symmetron: 1 half-osc -> max(n_k)={nk1:.3f}, q_pk={q1:.2f}, (rho_fl/rho_bg)/lam_eff={c1:.4f};")
    print(f"          40 half-osc (Lame resonance) -> max(n_k)={nk40:.2e}, q_pk={q40:.2f}, coeff={c40:.2e} (k_pk < M for T < M).")


# =============================================================================
# SECTION 2: Class 2 — Environmentally Dependent Dilaton (Lambda_EFT = M_s)
# =============================================================================
def invert_eddp_s(s):
    s = np.asarray(s, dtype=float)
    sgn, sa = np.sign(s), np.abs(s)
    x = np.where(sa < 1.0, 0.5 * sa, np.sqrt(sa))
    for _ in range(8):
        sq = np.sqrt(1.0 + x * x)
        x = x - (x * sq + np.arcsinh(x) - sa) / (2.0 * sq)
    return sgn * x


def solve_eddp_hartree(m_in, phi_cross, vel0, k_min, k_max, s_start=25.0, n_k=100, backreaction=True):
    """
    Exact energy-conserving coupled first-order backreaction (Hartree/Bogoliubov) solver for Class 2B.
    Dimensionless variables: s_phi = phi / phi_cross, tau = t / t_c (t_c = phi_cross / |vel0|),
    q = k * t_c, eta = m_in * t_c, G_BR = |V_eff''''(0)| = (m_in / phi_cross)^2.
    Conserved total energy:
      E_tot / K_0 = v_s^2 + 4 eta^2 x^2 + (2 G_BR / eta^2) int_{q_min}^{q_max} (q^2 dq / (2 pi^2)) Om_q |beta_q|^2.
    """
    t_c = phi_cross / abs(vel0)
    eta = m_in * t_c
    G_BR = (m_in / phi_cross)**2
    q_min, q_max = k_min * t_c, k_max * t_c

    lnq = np.linspace(np.log(q_min), np.log(q_max), n_k)
    dlnq = lnq[1] - lnq[0]
    q_arr = np.exp(lnq)
    w_lnq = np.full(n_k, dlnq)
    w_lnq[0] *= 0.5
    w_lnq[-1] *= 0.5
    q3_w = (q_arr**3 / (2.0 * np.pi**2)) * w_lnq

    q_ref = min(0.3673, q_max)
    beta_born_est = (eta**2) / max(q_ref, 1e-30)
    beta_energy_est = eta / (np.sqrt(max(G_BR, 1e-100)) * max(q_ref, 1e-30)**2)
    beta_scale = max(1e-100, min(1.0, beta_born_est, beta_energy_est))

    x0 = float(invert_eddp_s(s_start))
    y0 = np.zeros(2 + 5 * n_k)
    y0[0] = s_start
    y0[1] = -1.0

    def unpack(y):
        return (y[0], y[1],
                y[2:2 + n_k] + 1j * y[2 + n_k:2 + 2 * n_k],
                y[2 + 2 * n_k:2 + 3 * n_k] + 1j * y[2 + 3 * n_k:2 + 4 * n_k],
                y[2 + 4 * n_k:2 + 5 * n_k])

    def rhs(tau, y):
        s_phi, vs, da, bt, th = unpack(y)
        x = float(invert_eddp_s(s_phi))
        inv = 1.0 / (1.0 + x * x)
        sq = np.sqrt(inv)
        Om = np.sqrt(q_arr**2 + (eta**2) * (inv * inv))
        exp_m2i = np.exp(-2j * th)
        a_full = 1.0 + da
        b = beta_scale * bt
        dphi2_dim = float(np.dot(q3_w, (np.abs(b)**2 + np.real(a_full * np.conj(b) * exp_m2i)) / Om))
        f_cl = -2.0 * (eta**2) * x * sq
        f_br = (G_BR * x * (inv**3) * sq * dphi2_dim) if backreaction else 0.0
        rate = -0.5 * (eta**2) * x * (inv**3) * sq * vs / (Om * Om)
        dda = rate * b * np.conj(exp_m2i)
        dbt = (rate / beta_scale) * a_full * exp_m2i
        out = np.empty_like(y)
        out[0], out[1] = vs, f_cl + f_br
        out[2:2 + n_k], out[2 + n_k:2 + 2 * n_k] = np.real(dda), np.imag(dda)
        out[2 + 2 * n_k:2 + 3 * n_k], out[2 + 3 * n_k:2 + 4 * n_k] = np.real(dbt), np.imag(dbt)
        out[2 + 4 * n_k:2 + 5 * n_k] = Om
        return out

    def ev_exit(tau, y):
        if tau < 0.5:
            return -1.0
        return abs(y[0]) - s_start
    ev_exit.terminal = True
    ev_exit.direction = 1

    sol = integrate.solve_ivp(rhs, [0.0, 10.0 * s_start], y0, method="DOP853",
                              rtol=1e-8, atol=1e-11, max_step=0.25, events=ev_exit)
    sf, vsf, daf, btf, _ = unpack(sol.y[:, -1])
    bf = beta_scale * btf
    xf = float(invert_eddp_s(sf))
    inv_f = 1.0 / (1.0 + xf * xf)
    Om_f = np.sqrt(q_arr**2 + (eta**2) * (inv_f * inv_f))
    nk_f = np.abs(bf)**2
    rho_q_K = (2.0 * G_BR / (eta**2)) * (q_arr**3 / (2.0 * np.pi**2)) * Om_f * nk_f
    E_fl_K = float(np.dot(w_lnq, rho_q_K))
    E_bar_K_i = 1.0 + 4.0 * (eta**2) * (x0**2)
    E_bar_K_f = (vsf**2) + 4.0 * (eta**2) * (xf**2)
    E_err = abs((E_bar_K_f + E_fl_K) / E_bar_K_i - 1.0)
    unit_err = float(np.max(np.abs(np.abs(1.0 + daf)**2 - nk_f - 1.0)))
    q_pk_num = float(q_arr[np.argmax(rho_q_K)])
    return {
        "reflected": sf > 0.0, "s_min": float(np.min(sol.y[0])), "s_f": float(sf),
        "vs_f": float(vsf), "E_fl_K": E_fl_K, "E_err": E_err, "unit_err": unit_err,
        "q_pk": q_pk_num, "k_pk": q_pk_num / t_c, "max_nk": float(np.max(nk_f)),
    }


def run_section2_dilaton(sm_lat, sm_smpe):
    print("\n" + "=" * 78)
    print("SECTION 2: CLASS 2 — ENVIRONMENTALLY DEPENDENT DILATON (Lambda_EFT = M_s)")
    print("=" * 78)

    # 2A-D2: Exact n=1 reflectionless Poschl-Teller theorem for free exponential wall
    print("  [2A-D2] Exact n=1 reflectionless Poschl-Teller theorem: phi_q'' + [q^2 + 2 sech^2(s)] phi_q = 0")
    s_grid = np.linspace(-10.0, 10.0, 4000)
    for q in [0.01, 0.1, 0.5, 1.0]:
        om2 = q * q + 2.0 / np.cosh(s_grid)**2
        A_max = float(np.max(np.abs(-4.0 * np.tanh(s_grid) / np.cosh(s_grid)**2) / (2.0 * om2**1.5)))

        def rhs_pt(s, y):
            ar, ai, br, bi, th = y
            ch = np.cosh(s)
            om2_s = q * q + 2.0 / (ch * ch)
            rate = (-4.0 * np.tanh(s) / (ch * ch)) / (4.0 * om2_s)
            c2, s2 = np.cos(2.0 * th), np.sin(2.0 * th)
            return [rate * (br * c2 - bi * s2), rate * (br * s2 + bi * c2),
                    rate * (ar * c2 + ai * s2), rate * (ai * c2 - ar * s2), np.sqrt(om2_s)]

        sol = integrate.solve_ivp(rhs_pt, [-18.0, 18.0], [1.0, 0.0, 0.0, 0.0, 0.0],
                                  method="DOP853", rtol=1e-11, atol=1e-13)
        nk_t = sol.y[2]**2 + sol.y[3]**2
        assert nk_t[-1] < 1e-19, f"Poschl-Teller reflectionlessness failed at q={q}: {nk_t[-1]}"
        if q == 0.01:
            assert abs(A_max - 2.0 / (3.0 * np.sqrt(3.0) * 0.01)) < 0.05 and np.max(nk_t) > 15.0
        print(f"          q={q:4.2f}: max|omega'_q|/omega_q^2={A_max:7.2f}, transient max n_q={np.max(nk_t):.3e}, "
              f"asymptotic n_q(+inf)={nk_t[-1]:.2e}")

    # Tilted exponential wall V_eff = V_0 exp(-alpha phi) + F_0 phi (eps = 2 F_0 / (alpha vel^2))
    tilt_nks = []
    for eps in [0.0, 1e-2, 0.05]:
        u0 = 14.0
        ev_out = lambda s, y: y[0] - u0
        ev_out.terminal, ev_out.direction = True, 1
        sol_bg = integrate.solve_ivp(lambda s, y: [y[1], 2.0 * (np.exp(-y[0]) - eps)],
                                     [0.0, 60.0], [u0, -2.0], method="DOP853", rtol=1e-11, atol=1e-13, events=ev_out)
        s_end = sol_bg.t[-1]
        q_t = np.array([0.1, 0.5, 1.0])
        nq = len(q_t)
        y0 = np.zeros(2 + 5 * nq)
        y0[0], y0[1] = u0, -2.0
        y0[2:2 + nq] = 1.0

        def rhs_tilt(s, y):
            u, v = y[0], y[1]
            eu = np.exp(-u)
            ar, ai = y[2:2 + nq], y[2 + nq:2 + 2 * nq]
            br, bi = y[2 + 2 * nq:2 + 3 * nq], y[2 + 3 * nq:2 + 4 * nq]
            th = y[2 + 4 * nq:]
            om2 = q_t**2 + 2.0 * eu
            rate = (-2.0 * eu * v) / (4.0 * om2)
            c2, s2 = np.cos(2.0 * th), np.sin(2.0 * th)
            out = np.empty_like(y)
            out[0], out[1] = v, 2.0 * (eu - eps)
            out[2:2 + nq] = rate * (br * c2 - bi * s2)
            out[2 + nq:2 + 2 * nq] = rate * (br * s2 + bi * c2)
            out[2 + 2 * nq:2 + 3 * nq] = rate * (ar * c2 + ai * s2)
            out[2 + 3 * nq:2 + 4 * nq] = rate * (ai * c2 - ar * s2)
            out[2 + 4 * nq:] = np.sqrt(om2)
            return out

        sol = integrate.solve_ivp(rhs_tilt, [0.0, s_end], y0, method="DOP853", rtol=1e-10, atol=1e-12)
        nk_f = sol.y[2 + 2 * nq:2 + 3 * nq, -1]**2 + sol.y[2 + 3 * nq:2 + 4 * nq, -1]**2
        tilt_nks.append(nk_f)
        print(f"          Tilted wall eps={eps:5.2f}: n_q(q=0.1,0.5,1.0) = [{nk_f[0]:.2e}, {nk_f[1]:.2e}, {nk_f[2]:.2e}]")
    assert 15.0 < tilt_nks[2][1] / tilt_nks[1][1] < 35.0

    # 2B: Canonicalized string-frame EDDP dilaton (1005.3735 Sec. IV)
    beta_out = 1.0 / np.sqrt(6.0)
    disp = {}
    imp_lat = {}
    for label, sm in [("SMPE", sm_smpe), ("Lattice-QCD", sm_lat)]:
        T_i = 1000.0
        lnf_i = np.log(T_i) + (1.0 / 3.0) * np.log(sm.eval_all(T_i)[1])

        def bg_eddp(phi_i):
            def rhs(p, y):
                phi, v = y
                TJ = sm.T_from_f(lnf_i + beta_out * (phi_i - phi) - p)
                sig = sm.eval_all(TJ)[2]
                fac = max(1e-6, 1.0 - v * v / 6.0)
                return [v, -(1.0 + 0.5 * sig) * v * fac - 3.0 * beta_out * sig * fac]
            ev = lambda p, y: y[0]
            ev.terminal, ev.direction = True, -1
            sol = integrate.solve_ivp(rhs, [0.0, 26.0], [phi_i, 0.0], rtol=1e-9, atol=1e-11, max_step=0.05, events=ev)
            if len(sol.t_events[0]) == 0:
                return None, float(phi_i - sol.y[0, -1])
            ph, vh = sol.t_events[0][0], abs(sol.y_events[0][0][1])
            Th = sm.T_from_f(lnf_i + beta_out * phi_i - ph)
            gh, _, sh = sm.eval_all(Th)
            Hh = np.sqrt((np.pi**2 / 30.0) * gh * Th**4 / (3.0 * MPL**2 * (1.0 - vh * vh / 6.0)))
            return (Th, vh, Hh, sh), phi_i

        _, disp[label] = bg_eddp(10.0)
        if label == "Lattice-QCD":
            for pi in [0.01, 0.1]:
                imp_lat[pi], _ = bg_eddp(pi)

    assert abs(disp["SMPE"] - 0.631) < 0.01 and abs(disp["Lattice-QCD"] - 1.163) < 0.01
    print(f"  [2B]    Canonicalized EDDP outer kick (beta_can=1/sqrt(6)): max Delta_phi = {disp['SMPE']:.3f} M_Pl (SMPE), "
          f"{disp['Lattice-QCD']:.3f} M_Pl (Lattice-QCD)")

    # Born spectrum F_hat(q) via piecewise-linear Filon cosine quadrature on s in [0, 5000]
    # (matches adaptive quad on [0, 5000] to 6 significant digits and is ~50x faster)
    _s_n = np.concatenate([np.linspace(0.0, 20.0, 2000), np.geomspace(20.0, 5000.0, 1000)[1:]])
    _x_n = invert_eddp_s(_s_n)
    _f_n = 2.0 / ((1.0 + _x_n**2)**2)
    _sa, _sb = _s_n[:-1], _s_n[1:]
    _sh = _sb - _sa
    _fa, _fb = _f_n[:-1], _f_n[1:]
    _slp = (_fb - _fa) / _sh

    def F_hat_eddp(q):
        qa = np.atleast_1d(np.asarray(q, dtype=float))
        out = np.empty_like(qa)
        for idx, qv in enumerate(qa):
            w = 2.0 * qv
            if w < 1e-12:
                out[idx] = np.sum(0.5 * (_fa + _fb) * _sh) + 2.0 / _s_n[-1]
            else:
                wh = w * _sh
                small = wh < 1e-3
                val = np.empty_like(_sh)
                lm = ~small
                wa, wb = w * _sa[lm], w * _sb[lm]
                val[lm] = (_fb[lm] * np.sin(wb) - _fa[lm] * np.sin(wa)) / w + _slp[lm] * (np.cos(wb) - np.cos(wa)) / (w * w)
                if np.any(small):
                    val[small] = 0.5 * (_fa[small] * np.cos(w * _sa[small]) + _fb[small] * np.cos(w * _sb[small])) * _sh[small]
                out[idx] = np.sum(val)
        return float(out[0]) if np.ndim(q) == 0 else out

    assert abs(F_hat_eddp(0.0) - 4.0) < 1e-4
    q_grid = np.geomspace(1e-5, 6.0, 450)
    Fh = F_hat_eddp(q_grid)
    integrand_cD = q_grid * (Fh**2) / (8.0 * np.pi**2)
    c_D_cum = np.zeros_like(q_grid)
    c_D_cum[0] = (q_grid[0]**2) / (np.pi**2)
    for i in range(1, len(q_grid)):
        c_D_cum[i] = c_D_cum[i - 1] + 0.5 * (integrand_cD[i] + integrand_cD[i - 1]) * (q_grid[i] - q_grid[i - 1])
    c_D_tot = float(c_D_cum[-1])
    q_pk_D = float(optimize.minimize_scalar(lambda q: -(q**2) * (F_hat_eddp(q)**2),
                                            bounds=(0.25, 0.55), method="bounded", options={"xatol": 1e-7}).x)
    assert abs(q_pk_D - 0.36892) < 2e-4 and abs(c_D_tot - 8.075e-3) < 2e-5

    def c_D_at(qc):
        if qc < q_grid[0]:
            return (qc**2) / (np.pi**2)
        if qc > q_grid[-1]:
            return c_D_tot
        return float(np.interp(qc, q_grid, c_D_cum))

    # Universal maximizer q_* of q^{-4/3} c_D(q) for EFT-cutoff energy ratio
    obj_cD = c_D_cum * (q_grid ** (-4.0 / 3.0))
    im_D = int(np.argmax(obj_cD))
    q_star_D = float(q_grid[im_D])
    C_star_D = float(obj_cD[im_D])

    # Validate Born spectrum vs DOP853 Bogoliubov ODE at eta_D = 1e-2
    eta_D = 1e-2
    q_chk = np.array([0.2, q_pk_D, 1.5, 3.0])
    nk_ode_D = []
    for q in q_chk:
        def rhs_D(s, y):
            ar, ai, br, bi, th = y
            x = float(invert_eddp_s(s))
            inv = 1.0 / (1.0 + x * x)
            om2 = q * q + (eta_D**2) * (inv * inv)
            rate = (-2.0 * (eta_D**2) * x * (inv**3.5)) / (4.0 * om2)
            c2, s2 = np.cos(2.0 * th), np.sin(2.0 * th)
            return [rate * (br * c2 - bi * s2), rate * (br * s2 + bi * c2),
                    rate * (ar * c2 + ai * s2), rate * (ai * c2 - ar * s2), np.sqrt(om2)]
        sol = integrate.solve_ivp(rhs_D, [-60.0, 60.0], [1.0, 0.0, 0.0, 0.0, 0.0],
                                  method="DOP853", rtol=1e-10, atol=1e-13)
        nk_ode_D.append(sol.y[2, -1]**2 + sol.y[3, -1]**2)
    nk_ode_D = np.array(nk_ode_D)
    nk_born_D = np.array([(eta_D**4) * (F_hat_eddp(q)**2) / (4.0 * q * q) for q in q_chk])
    rel_D = float(np.max(np.abs(nk_ode_D - nk_born_D) / nk_born_D))
    assert rel_D < 5e-3, f"Class 2B Born vs ODE error {rel_D}"
    print(f"          EDDP throat spectrum: q_pk={q_pk_D:.5f}, c_D(inf)={c_D_tot:.4e}, q_*={q_star_D:.4f} (C_*={C_star_D:.4e}), "
          f"ODE vs Born err={rel_D:.2e}")

    # Physical EFT thresholds, throat unitarity, and momentum-cutoff Born energy at phi_i = 0.01 M_Pl
    Th, vh, Hh, sh = imp_lat[0.01]
    vel0 = vh * Hh * MPL
    K0 = 0.5 * vel0**2
    print(f"          Impact from phi_i=0.01 M_Pl: T_hit={Th:.2f} GeV, v_hit={vh:.4f}, Sigma={sh:.4f}, H_hit={Hh:.2e} GeV")
    print("          EFT breakdown threshold hierarchy (M_s,unit > M_s,CW > M_s,EFT) & global k < M_s upper bound:")
    for lam_s in [1.0, 10.0, 100.0, 170.0]:
        Ms_unit = (3.0 * np.sqrt(sh) * (lam_s**3) * Hh * (MPL**2)) ** (1.0 / 3.0)
        Ms_cw = (3.0 * np.sqrt(sh) * (lam_s**3) * Hh * (MPL**2) / (np.sqrt(128.0) * np.pi)) ** (1.0 / 3.0)
        Ms_eft = (q_pk_D * np.sqrt(6.0) * (lam_s**2) * vh * Hh * (MPL**2)) ** (1.0 / 3.0)
        max_rho_K = C_star_D * (4.5 / (6.0 ** (2.0 / 3.0))) * (sh**2) * (lam_s ** (4.0 / 3.0)) / (vh ** (10.0 / 3.0)) * ((Hh / MPL) ** (2.0 / 3.0))
        A2_u = (MPL / Ms_unit)**2
        m_in_u = np.sqrt(1.5 * sh) * lam_s * np.sqrt(A2_u) * Hh
        rho_unit_K = c_D_tot * (m_in_u**4) / K0
        assert Ms_unit > Ms_cw >= Ms_eft * 0.99 and max_rho_K < 1e-17 and rho_unit_K < 1e-22
        print(f"            lam_s={lam_s:5.1f}: M_s,unit={Ms_unit:.2e}, M_s,CW={Ms_cw:.2e}, M_s,EFT={Ms_eft:.2e} GeV | "
              f"max rho(k<M_s)/K={max_rho_K:.2e} (unitarity-safe <= {rho_unit_K:.2e})")

    print("          Fixed-trajectory Born scan (explicit EFT cutoff k < M_s & k < M_eff vs uncutoff c_D m_in^4/K):")
    for lam_s, A2 in [(1.0, 1e6), (1.0, 1e20), (1.0, 1e28),
                      (100.0, 1e6), (100.0, 1e20), (100.0, 1e28), (100.0, 1e30), (170.0, 1e30)]:
        M_s = MPL / np.sqrt(A2)
        M_eff = np.sqrt(2.0) * M_s / lam_s
        phi_cr = MPL / (np.sqrt(6.0) * (lam_s**2) * A2)
        t_c = phi_cr / vel0
        m_in = np.sqrt(1.5 * sh) * lam_s * np.sqrt(A2) * Hh
        eta_v = m_in * t_c
        A0 = 1.0 / eta_v
        k_pk = q_pk_D / t_c
        V4_0 = (m_in / phi_cr)**2
        rho_uncut_K = c_D_tot * (m_in**4) / K0
        rho_Ms_K = c_D_at(M_s * t_c) * (m_in**4) / K0
        rho_Meff_K = c_D_at(M_eff * t_c) * (m_in**4) / K0
        # Verify exact identity c_D(inf) m_in^4 / K = 2 c_D(inf) |V4(0)| eta_D^2
        assert abs(rho_uncut_K / (2.0 * c_D_tot * V4_0 * eta_v**2) - 1.0) < 1e-12
        if lam_s == 100.0 and A2 == 1e30:
            rho_sq = (3.0 / (4.0 * np.pi**2)) * (sh**2 / vh**4) * (M_s / MPL)**2
            assert abs(rho_Ms_K / rho_sq - 1.0) < 1e-3 and 0.9e-27 < rho_Ms_K < 1.1e-27
            assert V4_0 > 1e36 and k_pk / M_s > 1e14
        print(f"            lam={lam_s:5.1f} A2=1e{int(np.log10(A2)):2d} (M_s={M_s:8.2e}): A_0={A0:8.2e}, |V4|={V4_0:.2e}, "
              f"k_pk/M_s={k_pk/M_s:.2e}, rho(k<M_s)/K={rho_Ms_K:.2e}, rho(k<Meff)/K={rho_Meff_K:.2e} [uncut={rho_uncut_K:.2e}]")

    # Energy-conserving coupled Hartree/Bogoliubov integration for Class 2B (explicit momentum windows)
    print("          Energy-conserving coupled Hartree ODE verification (exact energy & unitarity conservation):")
    # (a) Valid / near-EFT-edge with cutoff Lambda_UV = M_s: unperturbed traversal matching cutoff Born
    for label, lam_s, M_s in [("Near-EFT edge (A2=1e20)", 100.0, MPL / 1e10),
                              ("Global k<M_s peak      ", 100.0, 1.824e8)]:
        A2 = (MPL / M_s)**2
        m_in = np.sqrt(1.5 * sh) * lam_s * np.sqrt(A2) * Hh
        phi_cr = MPL / (np.sqrt(6.0) * (lam_s**2) * A2)
        t_c = phi_cr / vel0
        born_cut = c_D_at(M_s * t_c) * (m_in**4) / K0
        res = solve_eddp_hartree(m_in, phi_cr, vel0, 1e-4 * M_s, M_s, s_start=25.0, n_k=100, backreaction=True)
        assert not res["reflected"] and res["E_err"] < 1e-11 and abs(res["E_fl_K"] / born_cut - 1.0) < 0.02
        print(f"            [Hartree k<M_s] {label} (M_s={M_s:.2e} GeV): refl={res['reflected']}, "
              f"E_fl/K={res['E_fl_K']:.3e} (Born={born_cut:.3e}), E_err={res['E_err']:.2e}")

    # (b) Broken-EFT TeV scale (A2=1e30, M_s=2.44 TeV): 1-loop cutoff-dependent barrier (k<M_s) vs formal uncutoff Hartree
    for lam_s in [100.0, 170.0]:
        A2 = 1e30
        M_s = MPL / np.sqrt(A2)
        m_in = np.sqrt(1.5 * sh) * lam_s * np.sqrt(A2) * Hh
        phi_cr = MPL / (np.sqrt(6.0) * (lam_s**2) * A2)
        t_c = phi_cr / vel0
        # Analytical sudden-limit 1-loop barrier turning point for k in [1e-4 M_s, M_s]
        x0 = float(invert_eddp_s(25.0))
        m0_2 = m_in**2 / (1.0 + x0 * x0)**2
        k_int = np.geomspace(1e-4 * M_s, M_s, 800)
        om0_int = np.sqrt(k_int**2 + m0_2)
        x_pred = optimize.brentq(
            lambda x: float(np.trapezoid((k_int**3 / (2.0 * np.pi**2)) *
                                         ((np.sqrt(k_int**2 + m_in**2 / (1.0 + x * x)**2) - om0_int)**2 / (4.0 * om0_int)),
                                         x=np.log(k_int))) - K0,
            0.0, 20.0
        )
        s_pred = float(x_pred * np.sqrt(1.0 + x_pred**2) + np.arcsinh(x_pred))
        res_cut = solve_eddp_hartree(m_in, phi_cr, vel0, 1e-4 * M_s, M_s, s_start=25.0, n_k=100, backreaction=True)
        res_unc = solve_eddp_hartree(m_in, phi_cr, vel0, 0.01 / t_c, 8.0 / t_c, s_start=25.0, n_k=100, backreaction=True)
        assert res_cut["reflected"] and abs(res_cut["s_min"] - s_pred) / s_pred < 0.005 and res_cut["E_err"] < 1e-11
        assert res_unc["reflected"] and 0.5 < res_unc["E_fl_K"] < 1.0 and res_unc["E_err"] < 1e-7 and res_unc["unit_err"] < 1e-11
        assert res_unc["k_pk"] / M_s > 1e14
        print(f"            [Hartree k<M_s, lam={lam_s:5.1f}, M_s=2.44 TeV]: 1-loop barrier elastic refl s_min={res_cut['s_min']:.3f} "
              f"(analytic sudden={s_pred:.3f}), vs_f={res_cut['vs_f']:+.6f}, E_err={res_cut['E_err']:.2e}")
        print(f"            [Hartree uncut, lam={lam_s:5.1f}, k_max=8/t_c]: refl s_min={res_unc['s_min']:.3f}, "
              f"E_fl/K={res_unc['E_fl_K']:.4f} (<1!), k_pk/M_s={res_unc['k_pk']/M_s:.2e}, E_err={res_unc['E_err']:.2e}")

    # Cutoff sensitivity check at lam_s=100, A2=1e30 (demonstrating UV sensitivity of 1-loop barrier & k_IR sensitivity of uncutoff run)
    A2 = 1e30
    M_s = MPL / np.sqrt(A2)
    m_in = np.sqrt(1.5 * sh) * 100.0 * np.sqrt(A2) * Hh
    phi_cr = MPL / (np.sqrt(6.0) * (100.0**2) * A2)
    t_c = phi_cr / vel0
    r_lo = solve_eddp_hartree(m_in, phi_cr, vel0, 1e-5 * M_s, 0.1 * M_s, s_start=25.0, n_k=80, backreaction=True)
    r_hi = solve_eddp_hartree(m_in, phi_cr, vel0, 1e-3 * M_s, 10.0 * M_s, s_start=25.0, n_k=80, backreaction=True)
    r_ir = solve_eddp_hartree(m_in, phi_cr, vel0, 8e-4 / t_c, 8.0 / t_c, s_start=25.0, n_k=100, backreaction=True)
    assert r_lo["s_min"] < 4.5 < 5.8 < r_hi["s_min"] and 0.40 < r_ir["E_fl_K"] < 0.60 and r_ir["E_err"] < 1e-7
    print(f"            [Cutoff sensitivity, lam=100, M_s=2.44 TeV]: s_min(0.1 M_s)={r_lo['s_min']:.3f}, "
          f"s_min(10 M_s)={r_hi['s_min']:.3f}; uncutoff k_IR=8e-4/t_c -> E_fl/K={r_ir['E_fl_K']:.4f}")


# =============================================================================
# SECTION 3: Class 3 — Dark Energy Coupled Only to Dark Matter
# =============================================================================
def run_section3_coupled_dm(sm_lat):
    print("\n" + "=" * 78)
    print("SECTION 3: CLASS 3 — DARK ENERGY COUPLED ONLY TO DARK MATTER")
    print("=" * 78)

    lnz_tab = np.linspace(-10.0, 4.8, 1000)
    z_tab = np.exp(lnz_tab)
    irho_f = np.array([thermal_integrals_single(z, True)[0] for z in z_tab])
    itr_f = np.array([thermal_integrals_single(z, True)[2] for z in z_tab])
    irho_b = np.array([thermal_integrals_single(z, False)[0] for z in z_tab])
    itr_b = np.array([thermal_integrals_single(z, False)[2] for z in z_tab])

    def sigma_dm(z, T_SM, g_chi=4, is_f=True, xi_D=1.0, z_fo=22.0):
        lt = np.log(T_SM)
        g_sm = float(np.interp(lt, sm_lat.lnT, sm_lat.g_star))
        gs_sm = float(np.interp(lt, sm_lat.lnT, sm_lat.g_star_s))
        if z < 1e-4:
            ir = 0.875 if is_f else 1.0
            itr = (15.0 / np.pi**4) * (np.pi**2 / 12.0 if is_f else np.pi**2 / 6.0) * z * z
        elif z > 100.0:
            ir, itr = 0.0, 0.0
        else:
            lz = np.log(z)
            ir = float(np.interp(lz, lnz_tab, irho_f if is_f else irho_b))
            itr = float(np.interp(lz, lnz_tab, itr_f if is_f else itr_b))
        g_tot = g_sm + g_chi * (xi_D**4) * ir
        sig_eq = g_chi * (xi_D**4) * itr / g_tot
        f_dm = (OMEGA_DM0 / OMEGA_M0) * (gs_sm / 3.91) * (3.36 / g_tot) * (T_EQ_GEV / T_SM)
        return (max(sig_eq, f_dm) if z > z_fo else sig_eq + f_dm), g_tot

    print("  [3.0]   Thermal DM kick peaks & DM-surfing thresholds beta_surf^(DM):")
    z_scan = np.geomspace(0.1, 20.0, 800)
    dm_specs = [
        ("100 GeV Dirac WIMP (g=4)", 100.0, 4, True, 1.0, 6.84),
        ("100 GeV Majorana (g=2)", 100.0, 2, True, 1.0, 9.61),
        ("100 GeV Scalar (g=1)", 100.0, 1, False, 1.0, 13.19),
        ("10 MeV Dirac DM (g=4)", 0.01, 4, True, 1.0, 2.51),
        ("Cold dark bath (xi_D=0.5)", 100.0, 4, True, 0.5, 28.06),
    ]
    for name, mchi, gchi, is_f, xi_D, b_exp in dm_specs:
        sigs = np.array([sigma_dm(z, max(1e-5, mchi / (z * xi_D)), gchi, is_f, xi_D)[0] for z in z_scan])
        i_pk = int(np.argmax(sigs))
        spk, zpk = float(sigs[i_pk]), float(z_scan[i_pk])
        bsurf = np.sqrt((2.0 + spk) / (6.0 * spk))
        g_sm_pk = float(np.interp(np.log(max(1e-5, mchi / (zpk * xi_D))), sm_lat.lnT, sm_lat.g_star))
        fs = 0.875 if is_f else 1.0
        d1 = (gchi * fs * xi_D**4) / (g_sm_pk + 0.5 * gchi * fs * xi_D**4)
        assert abs(bsurf - b_exp) < 0.15, f"beta_surf mismatch for {name}: {bsurf} vs {b_exp}"
        print(f"          {name:27s}: Sig_max={spk:.5f} (z={zpk:.2f}), beta_surf={bsurf:5.2f}, |Delta_phi_1|/beta={d1:.4f}")

    g_bbn, gs_bbn, _ = sm_lat.eval_all(1e-4)
    f_dm_bbn = (OMEGA_DM0 / OMEGA_M0) * (gs_bbn / 3.91) * (3.36 / g_bbn) * (T_EQ_GEV / 1e-4)
    print(f"          Non-thermal CDM (no thermal kick): |Delta_phi(T=0.1 MeV)| / beta = (3/2) f_DM = {1.5*f_dm_bbn:.2e}")

    sigv0 = 2.57e-9
    z_s = 2.5
    c_n = (4.0 / (2.0 * np.pi**2)) * (z_s**2) * kn(2, z_s)
    c_H = np.sqrt((np.pi**2 / 90.0) * 100.0) / MPL
    T_dec = c_H / (c_n * sigv0)
    N_surf = float(np.log(100.0 / T_dec))
    assert abs(N_surf - 24.1) < 0.2
    print(f"          WIMP surfing freeze-out persistence (const <sigma v>): T_dec={T_dec:.2e} GeV -> "
          f"N_surf={N_surf:.1f} e-folds (Delta_phi={N_surf/10.0:.2f} M_Pl at beta=10)")

    def integrate_dm_kick(beta, phi_i, m_chi0=100.0, g_chi=4, is_f=True, xi_D=1.0, T_stop=1e-4):
        T_i = 25.0 * np.exp(min(beta * phi_i, 20.0)) * m_chi0 / xi_D
        gs_i = float(np.interp(np.log(T_i), sm_lat.lnT, sm_lat.g_star_s))
        lnf_i = np.log(T_i) + (1.0 / 3.0) * np.log(gs_i)
        gs_e = float(np.interp(np.log(T_stop), sm_lat.lnT, sm_lat.g_star_s))
        p_end = max(1.0, lnf_i - (np.log(T_stop) + (1.0 / 3.0) * np.log(gs_e)))

        def rhs(p, y):
            phi, v = y
            T_SM = sm_lat.T_from_f(lnf_i - p)
            z = np.exp(np.clip(beta * phi, -50.0, 50.0)) * m_chi0 / (xi_D * T_SM)
            sig, _ = sigma_dm(z, T_SM, g_chi, is_f, xi_D)
            fac = max(1e-6, 1.0 - v * v / 6.0)
            return [v, -(1.0 + 0.5 * sig) * v * fac - 3.0 * beta * sig * fac]

        ev = lambda p, y: y[0]
        ev.terminal, ev.direction = True, -1
        sol = integrate.solve_ivp(rhs, [0.0, p_end], [phi_i, 0.0], rtol=1e-9, atol=1e-11, max_step=0.05, events=ev)
        hit = len(sol.t_events[0]) > 0
        pf = sol.t_events[0][0] if hit else sol.t[-1]
        phif, vf = sol.y_events[0][0] if hit else sol.y[:, -1]
        Tf = sm_lat.T_from_f(lnf_i - pf)
        zf = np.exp(np.clip(beta * phif, -50.0, 50.0)) * m_chi0 / (xi_D * Tf)
        _, gf = sigma_dm(zf, Tf, g_chi, is_f, xi_D)
        Hf = np.sqrt((np.pi**2 / 30.0) * gf * Tf**4 / (3.0 * MPL**2 * max(1e-6, 1.0 - vf * vf / 6.0)))
        return {"hit": hit, "Delta_phi": float(phif - phi_i), "phi_f": float(phif), "v_f": float(vf),
                "T_f": float(Tf), "H_f": float(Hf), "phidot_f": float(vf * Hf * MPL)}

    # 3B: Ratra-Peebles coupled quintessence
    r_cmb = integrate_dm_kick(0.05, 5e-4, m_chi0=100.0)
    r_srf = integrate_dm_kick(10.0, 0.5, m_chi0=100.0)
    assert r_cmb["hit"] and r_srf["hit"]
    print(f"  [3B]    Ratra-Peebles impacts: CMB-viable (beta=0.05, phi_i=5e-4) |dot_phi|={abs(r_cmb['phidot_f']):.3f} GeV^2 at T={r_cmb['T_f']:.2f} GeV;")
    print(f"                                 DM-surfing (beta=10.0, phi_i=0.50) |dot_phi|={abs(r_srf['phidot_f']):.3e} GeV^2 at T={r_srf['T_f']:.2f} GeV.")

    for tag, vel in [("CMB-viable beta=0.05", r_cmb["phidot_f"]), ("DM-surfing beta=10.0", r_srf["phidot_f"])]:
        print(f"          --- {tag} ---")
        for n in [1, 2, 3, 4, 6]:
            Lam_n = (RHO_DE0 * (MPL**n)) ** (1.0 / (4.0 + n))
            ratio = abs(vel) / (Lam_n**2)
            res = solve_powerlaw_rebound(vel, Lam_n, n, backreaction=True, n_k=80)
            assert res["E_err"] < 1e-7, f"Class 3B energy conservation error {res['E_err']}"
            if (tag.startswith("CMB") and n <= 2) or (tag.startswith("DM") and n <= 3):
                assert res["E_fl_frac"] > 0.70 and res["V4_ta"] > 1e3 and res["k_peak"] / res["Lam5_ta"] > 1e4
            else:
                assert res["E_fl_frac"] < 1e-3 and res["V4_ta"] < 1.0 and res["k_peak"] / res["Lam5_ta"] < 1.0
            print(f"            n={n}, Lam={Lam_n:9.3e} GeV, |dot_phi|/Lam^2={ratio:8.2e}: "
                  f"k_pk={res['k_peak']:9.3e} GeV, E_fl/K={res['E_fl_frac']:8.2e}, "
                  f"V4={res['V4_ta']:8.2e}, k_pk/Lam5={res['k_peak']/res['Lam5_ta']:8.2e}, E_err={res['E_err']:.2e}")

    print("          Weak-backreaction scaling verification E_fl/K = C_n * (|dot_phi|/Lam_n^2)^{2+8/n}:")
    for n in [1, 2, 3, 4, 6]:
        cs, ds = [], []
        for r in [0.05, 0.10]:
            res = solve_powerlaw_rebound(-r, 1.0, n, backreaction=False, n_k=80)
            cs.append(res["E_fl_frac"] / (r ** (2.0 + 8.0 / n)))
            ds.append(res["k_peak"] / (r ** (1.0 + 2.0 / n)))
        assert abs(cs[0] / cs[1] - 1.0) < 0.05 and abs(ds[0] / ds[1] - 1.0) < 0.05
        print(f"            n={n} (exp={2+8/n:5.2f}): C_n={cs[1]:.3e} (r=0.05/0.10 ratio={cs[0]/cs[1]:.4f}), D_n={ds[1]:.4f}")

    # 3C: Dark-sector chameleon
    print("  [3C]    Dark-sector chameleon (V = M_ch^4 exp[(M_ch/phi)^2], M_ch = 1e-3 eV):")
    for label, beta, mchi, phi_i in [
        ("Surfing  beta=10,  100 GeV", 10.0, 100.0, 0.50),
        ("Surfing  beta=25,  100 GeV", 25.0, 100.0, 0.25),
        ("Non-surf beta=1.0, 100 GeV", 1.0, 100.0, 0.01),
        ("Non-surf beta=0.5,  10 MeV", 0.5, 0.01, 0.05),
        ("Safe     beta=1.0, 100 GeV", 1.0, 100.0, 0.10),
    ]:
        ev = integrate_dm_kick(beta, phi_i, m_chi0=mchi)
        if not ev["hit"]:
            assert label.startswith("Safe")
            print(f"          {label:27s}: NO IMPACT (phi_f={ev['phi_f']:.4f} M_Pl -> completely safe, no BBN bound!)")
            continue
        res = solve_chameleon_rebound(-abs(ev["phidot_f"]), M=1e-12, n=2, n_k=100)
        Lam_coup = MPL / max(beta, 1.0)
        assert res["E_err"] < 1e-7 and 0.70 < res["E_fl_final"] < 0.85
        if beta == 10.0:
            assert res["k_peak"] > Lam_coup
        if beta == 25.0:
            assert res["k_peak"] > MPL
        print(f"          {label:27s}: T_hit={ev['T_f']:8.3g} GeV, |dot_phi|={abs(ev['phidot_f']):.3e} GeV^2 -> "
              f"k_pk={res['k_peak']:.3e} GeV (k_pk/Lam_coup={res['k_peak']/Lam_coup:.2e}, k_pk/M_Pl={res['k_peak']/MPL:.2e}), "
              f"E_fl/K={res['E_fl_final']:.3f}, E_err={res['E_err']:.2e}")


def main():
    t0 = time.time()
    sm_smpe = SMThermalHistory(mode="smpe")
    sm_lat = SMThermalHistory(mode="lattice")

    run_section0_anchor(sm_smpe, sm_lat)
    run_section1_symmetron(sm_lat, sm_smpe)
    run_section2_dilaton(sm_lat, sm_smpe)
    run_section3_coupled_dm(sm_lat)

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {elapsed:.1f} s, exit code 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
