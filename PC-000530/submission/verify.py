#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-000530 (PC-530):
Thermodynamic Origin of Supercooled Water's Response Anomalies (Revised).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external files.
Reproduces every analytical identity, audited 1/T-field shape bound, explicit
Theorem 1C counterexample/withdrawal audit, strictly converged multi-start
nested & competing EoS fits (both constrained and unconstrained, linear-T and
van 't Hoff 1/T fields), indistinguishability map, empirical Prigogine-Defay
test, and equilibrium MF + 3D Ising two-scale-factor C_V budget reported in
SOLUTION.md and CHANGES.md.
"""
import math, json, zlib, base64, hashlib, time
import numpy as np
from scipy.optimize import least_squares, brentq, minimize_scalar
from scipy.interpolate import UnivariateSpline

# =============================================================================
# 0. Embedded Curated ITS-90 Experimental Database (from Holten et al. 2014,
#    JPCRD 43, 043101 / arXiv:1403.6777/anc/; plus Pathak et al. 2021 PNAS)
# =============================================================================
DATA_SHA256_PREFIX = "ad51757e451f77be"
DATA_B64_ZLIB = (
    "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"
    "/vT/ADeLKyc="
)

def load_embedded_data():
    raw = zlib.decompress(base64.b64decode(DATA_B64_ZLIB))
    assert hashlib.sha256(raw).hexdigest()[:16] == DATA_SHA256_PREFIX, "Dataset checksum mismatch!"
    return json.loads(raw.decode("utf-8"))

R_sp    = 461.523087      # J/(kg K)
M_H2O   = 0.018015268     # kg/mol
Rm      = 8.3144621       # J/(mol K)
NA      = 6.02214076e23   # 1/mol
kB      = 1.380649e-23    # J/K
T_ref   = 228.0           # K
rho_ref = 1000.0          # kg/m^3
P_scale = rho_ref * R_sp * T_ref * 1e-6  # MPa (~105.22726 MPa)

T_CTR, T_HALF = 250.0, 50.0
P_CTR, P_HALF = 200.0, 200.0
S_T = T_ref / T_HALF
S_P = P_scale / P_HALF

# 3D Ising universal exponents & amplitude ratios (Pelissetto & Vicari 2002, Phys. Rep. 368, 549, cond-mat/0012164)
ALPHA_I  = 0.1100
BETA_I   = 0.3265
GAMMA_I  = 2.0 - ALPHA_I - 2.0 * BETA_I  # 1.2370
BG_I     = BETA_I + GAMMA_I
INV_BG   = 1.0 / BG_I
B2_I     = (GAMMA_I - 2.0 * BETA_I) / (GAMMA_I * (1.0 - 2.0 * BETA_I))
L0_I     = 1.0 / (2.0 * B2_I**2 * (1.0 - ALPHA_I) * ALPHA_I)
S0_I     = (GAMMA_I - 2.0 * BETA_I) - B2_I * ALPHA_I * GAMMA_I
S2_I     = (ALPHA_I - 1.0) * (GAMMA_I - 2.0 * BETA_I) * B2_I
TH0_I    = 1.0 / math.sqrt(B2_I)
Q_PLUS   = 0.01880   # 0.01880(8), Q+ = alpha * A+ * (f+)^3
R_C_PLUS = 0.0567    # 0.0567(3),  R_c+ = alpha * A+ * C+ / B^2
Q_C      = 0.3315    # 0.3315(10), Q_c  = B^2 * (f+)^3 / C+

# =============================================================================
# 1. Reference IAPWS-G12-15 (Holten, Sengers, Anisimov 2014, arXiv:1403.6777)
# =============================================================================
class Holten2014:
    Tc = 228.2; Pc = 0.0; rho0 = 1081.6482; R = 461.523087
    omega0 = 0.52122690; L0 = 0.76317954
    k0 = 0.072158686; k1 = -0.31569232; k2 = 5.2992608; P0 = -300e6
    c = np.array([-8.1570681381655, 1.2875032e0, 7.0901673598012, -3.2779161e-2, 7.3703949e-1,
                  -2.1628622e-1, -5.1782479e0, 4.2293517e-4, 2.3592109e-2, 4.3773754e0,
                  -2.9967770e-3, -9.6558018e-1, 3.7595286e0, 1.2632441e0, 2.8542697e-1,
                  -8.5994947e-1, -3.2916153e-1, 9.0019616e-2, 8.1149726e-2, -3.2788213e0])
    a = np.array([0, 0, 1, -0.2555, 1.5762, 1.64, 3.6385, -0.3828, 1.6219, 4.3287,
                  3.4763, 5.1556, -0.3593, 5.0361, 2.9786, 6.2373, 4.046, 5.3558, 9.0157, 1.2194])
    b = np.array([0, 1, 0, 2.1051, 1.1422, 0.951, 0, 3.6402, 2.076, -0.0016,
                  2.2769, 0.0008, 0.3706, -0.3975, 2.973, -0.318, 2.9805, 2.9265, 0.4456, 0.1298])
    d = np.array([0, 0, 0, -0.0016, 0.6894, 0.013, 0.0002, 0.0435, 0.05, 0.0004,
                  0.0528, 0.0147, 0.8584, 0.9924, 1.0041, 1.0961, 1.0228, 1.0303, 1.618, 0.5213])

    @classmethod
    def bg_derivs(cls, tau, pi):
        e = np.exp(-cls.d * pi)
        ta = tau ** cls.a; pb = pi ** cls.b
        Bp  = float(np.sum(cls.c * ta * (pi ** (cls.b - 1.0)) * (cls.b - cls.d * pi) * e))
        Btt = float(np.sum(cls.c * cls.a * (cls.a - 1.0) * (tau ** (cls.a - 2.0)) * pb * e))
        Btp = float(np.sum(cls.c * cls.a * (tau ** (cls.a - 1.0)) * (pi ** (cls.b - 1.0)) * (cls.b - cls.d * pi) * e))
        Bpp = float(np.sum(cls.c * ta * (pi ** (cls.b - 2.0)) * ((cls.d * pi - cls.b)**2 - cls.b) * e))
        return Bp, Btt, Btp, Bpp

    @staticmethod
    def find_xe(L, W):
        flip = L < 0
        L = abs(L)
        if L == 0.0 and W <= 2.0:
            return 0.5
        def f(x): return L + math.log(x / (1.0 - x)) + W * (1.0 - 2.0 * x)
        lo = 1e-15
        if f(lo) > 0: lo = min(1e-300, math.exp(-min(L + W + 5.0, 700.0)))
        hi = 0.5 - 1e-15 if L > 0 else 0.5
        if L > 0 and W > 2.0:
            hi = max(lo * 10.0, 0.5 * (1.0 - math.sqrt(1.0 - 2.0 / W)) - 1e-12)
        x = brentq(f, lo, hi, xtol=1e-14, rtol=1e-14)
        return (1.0 - x) if flip else x

    @classmethod
    def eval(cls, T, P_MPa):
        P = P_MPa * 1e6
        t = (T - cls.Tc) / cls.Tc
        p = (P - cls.Pc) / (cls.rho0 * cls.R * cls.Tc)
        tau = T / cls.Tc
        pi = (P - cls.P0) / (cls.rho0 * cls.R * cls.Tc)
        K1 = math.sqrt((1.0 + cls.k0*cls.k2 + cls.k1*(p - cls.k2*t))**2 - 4.0*cls.k0*cls.k1*cls.k2*(p - cls.k2*t))
        K3 = K1**3; K2 = math.sqrt(1.0 + cls.k2**2)
        L   = cls.L0 * K2 * (1.0 - K1 + cls.k0*cls.k2 + cls.k1*(p + cls.k2*t)) / (2.0*cls.k1*cls.k2)
        Lt  = cls.L0 * 0.5 * K2 * (1.0 + (1.0 - cls.k0*cls.k2 + cls.k1*(p - cls.k2*t)) / K1)
        Lp  = cls.L0 * K2 * (K1 + cls.k0*cls.k2 - cls.k1*p + cls.k1*cls.k2*t - 1.0) / (2.0*cls.k2*K1)
        Ltt = -2.0 * cls.L0 * K2 * cls.k0 * cls.k1 * cls.k2**2 / K3
        Ltp =  2.0 * cls.L0 * K2 * cls.k0 * cls.k1 * cls.k2 / K3
        Lpp = -2.0 * cls.L0 * K2 * cls.k0 * cls.k1 / K3

        W = 2.0 + cls.omega0 * p
        x = cls.find_xe(L, W)
        f = 2.0 * x - 1.0; f2 = f * f
        chi = 1.0 / (2.0 / (1.0 - f2) - W)
        Bp, Btt, Btp, Bpp = cls.bg_derivs(tau, pi)
        v   = 0.5*tau*(cls.omega0/2.0*(1.0-f2) + Lp*(f+1.0)) + Bp
        kap = (1.0/v)*(0.5*tau*(chi*(Lp - cls.omega0*f)**2 - (f+1.0)*Lpp) - Bpp)
        alp = (1.0/v)*(0.5*Ltp*tau*(f+1.0) + 0.5*(cls.omega0/2.0*(1.0-f2) + Lp*(f+1.0))
                       - 0.5*tau*Lt*chi*(Lp - cls.omega0*f) + Btp)
        cp  = tau*(-Lt*(f+1.0) + 0.5*tau*(Lt*Lt*chi - Ltt*(f+1.0)) - Btt)

        kap_bg = (1.0/v)*(-0.5*tau*(f+1.0)*Lpp - Bpp)
        alp_bg = (1.0/v)*(0.5*Ltp*tau*(f+1.0) + 0.5*(cls.omega0/2.0*(1.0-f2) + Lp*(f+1.0)) + Btp)
        cp_bg  = tau*(-Lt*(f+1.0) - 0.5*tau*Ltt*(f+1.0) - Btt)

        rho = cls.rho0 / v
        Kap = kap / (cls.rho0 * cls.R * cls.Tc)
        Alp = alp / cls.Tc
        CP  = cls.R * cp
        CV  = CP - T * Alp**2 / (rho * Kap)
        w   = 1.0 / math.sqrt(rho * Kap - T * Alp**2 / CP)
        Kap_bg = kap_bg / (cls.rho0 * cls.R * cls.Tc)
        Alp_bg = alp_bg / cls.Tc
        CP_bg  = cls.R * cp_bg
        CV_bg  = CP_bg - T * Alp_bg**2 / (rho * Kap_bg)
        m_phi = -cls.rho0 * cls.R * Lt / (Lp - cls.omega0 * f)
        gam_bg = Alp_bg / Kap_bg
        dCV_schur = (T / rho) * Kap_bg * (m_phi - gam_bg)**2 * (1.0 - Kap_bg / Kap)
        return dict(rho=rho, kappa=Kap*1e6, alpha=Alp, cp=CP, cv=CV, w=w,
                    kap_bg=Kap_bg*1e6, cv_bg=CV_bg, dcv_err=abs((CV - CV_bg) - dCV_schur)*M_H2O,
                    m_phi=m_phi*1e-6, Lt=Lt)

# =============================================================================
# 2. Nested & Competing EoS Models + Exact Logit Solver + Multi-Start Fitter
# =============================================================================
def make_poly_powers(D=5):
    return [(m, deg - m) for deg in range(1, D + 1) for m in range(deg + 1) if (m, deg - m) != (1, 0)]

def eval_poly_basis(T, P_MPa, pows):
    tc = (T - T_CTR) / T_HALF
    pc = (P_MPa - P_CTR) / P_HALF
    K, N = len(pows), len(T)
    Bp = np.zeros((N, K)); Btt = np.zeros((N, K)); Btp = np.zeros((N, K)); Bpp = np.zeros((N, K))
    for k, (m, n) in enumerate(pows):
        tm = tc**m if m > 0 else np.ones(N)
        pn = pc**n if n > 0 else np.ones(N)
        if n >= 1: Bp[:, k] = S_P * n * tm * (pc**(n-1) if n > 1 else 1.0)
        if m >= 2: Btt[:, k] = (S_T**2) * m * (m-1) * (tc**(m-2) if m > 2 else 1.0) * pn
        if m >= 1 and n >= 1: Btp[:, k] = (S_T * S_P) * m * n * (tc**(m-1) if m > 1 else 1.0) * (pc**(n-1) if n > 1 else 1.0)
        if n >= 2: Bpp[:, k] = (S_P**2) * n * (n-1) * tm * (pc**(n-2) if n > 2 else 1.0)
    return Bp, Btt, Btp, Bpp

def constant_water_cbg(pows):
    c = np.zeros(len(pows))
    for k, (m, n) in enumerate(pows):
        if (m, n) == (0, 1): c[k] = 1.0 / S_P
        elif (m, n) == (0, 2): c[k] = -0.05 / (2.0 * S_P**2)
        elif (m, n) == (2, 0): c[k] = -9.0 / (2.0 * S_T**2)
    return c

def solve_xe_vec(Lt_arr, Wt_arr):
    """Exact safeguarded Newton solver in logit variable u = ln(x/(1-x)) for L + u - W*tanh(u/2) = 0.
    Achieves machine-precision residuals (<1e-14) even at large |L| where x ~ 1e-20."""
    if np.all(Wt_arr == 0.0):
        u_clip = np.clip(-Lt_arr, -500.0, 500.0)
        pos = u_clip >= 0.0
        out = np.empty_like(u_clip, dtype=float)
        out[pos] = 1.0 / (1.0 + np.exp(-u_clip[pos]))
        eu = np.exp(u_clip[~pos])
        out[~pos] = eu / (1.0 + eu)
        return out
    flip = Lt_arr < 0
    L = np.abs(Lt_arr); W = Wt_arr
    u_lo = -L - np.maximum(W, 0.0) - 1e-12
    mW = W > 2.0
    u_hi = np.where(mW, -2.0 * np.arccosh(np.sqrt(np.maximum(W * 0.5, 1.0))), 0.0)
    u = np.clip(-L - W * np.tanh(0.5 * L), u_lo, u_hi)
    a = u_lo.copy(); b = u_hi.copy()
    for _ in range(25):
        th = np.tanh(0.5 * u)
        f = L + u - W * th
        done = np.abs(f) < 1e-14 * (1.0 + L)
        if np.all(done):
            break
        pos = f > 0
        b = np.where((~done) & pos, u, b)
        a = np.where((~done) & (~pos), u, a)
        df = 1.0 - 0.5 * W * (1.0 - th * th)
        safe_df = np.where(df > 1e-14, df, 1.0)
        step = np.where((~done) & (df > 1e-14), f / safe_df, 0.0)
        un = u - step
        bad = (un <= a) | (un >= b) | (~np.isfinite(un))
        u = np.where(done, u, np.where(bad, 0.5 * (a + b), un))
    u = np.where((L == 0.0) & (~mW), 0.0, u)
    eu = np.exp(np.clip(u, -700.0, 0.0))
    x = eu / (1.0 + eu)
    return np.where(flip, 1.0 - x, x)

def anom_dispatch(mode, T, P_MPa, theta, fixed_extra=None):
    That = T / T_ref; pi = P_MPa / P_scale
    if mode == 'M0_poly':
        z = np.zeros_like(T, dtype=float)
        return z, z, z, z
    if mode in ('M6a_spinodal', 'M6b_weakcryst'):
        q = 1.5 if mode == 'M6a_spinodal' else 0.5
        Ts0_K, s1, s2, A0, A1 = theta
        D = That - ((Ts0_K / T_ref) - s1 * pi - s2 * pi**2)
        if np.any(D <= 1e-4): return None
        A = A0 + A1 * pi; Ap = A1; Dp = s1 + 2.0 * s2 * pi; Dpp = 2.0 * s2
        Dq = D**q; Dqm1 = D**(q - 1.0); Dqm2 = D**(q - 2.0)
        v_an = Ap * Dq + A * q * Dqm1 * Dp
        gtt_an = A * q * (q - 1.0) * Dqm2
        gtp_an = Ap * q * Dqm1 + A * q * (q - 1.0) * Dqm2 * Dp
        gpp_an = 2.0 * Ap * q * Dqm1 * Dp + A * q * (q - 1.0) * Dqm2 * (Dp**2) + A * q * Dqm1 * Dpp
        return v_an, -gpp_an, gtp_an, -gtt_an

    if mode in ('VH_ideal_SF', 'VH_cluster_SF'):
        # Exact constant-dH, dS (1/T van 't Hoff field) two-state / cluster model:
        # g_ex = x * lam * (That - TW_hat(pi)) + (That/N_cl) * [x ln x + (1-x) ln(1-x)]
        T0_K, lam, a1, a2 = theta[0], theta[1], theta[2], theta[3]
        N_cl = theta[4] if mode == 'VH_cluster_SF' else 1.0
        TW_hat = T0_K / T_ref - a1 * pi - a2 * pi**2
        L = lam * (1.0 - TW_hat / That)
        x = solve_xe_vec(N_cl * L, np.zeros_like(L))
        x1mx = x * (1.0 - x)
        chi_g = (N_cl * x1mx) / That
        gxt = lam * (TW_hat / That)
        gxp = lam * (a1 + 2.0 * a2 * pi)
        v_an = x * gxp
        gpp_an = x * (2.0 * lam * a2) - chi_g * (gxp**2)
        gtp_an = -chi_g * gxt * gxp
        gtt_an = -chi_g * (gxt**2)
        return v_an, -gpp_an, gtp_an, -gtt_an

    th = theta if fixed_extra is None else np.concatenate([theta[:4], fixed_extra, theta[4:]])
    T0_K, lam, a1, a2 = th[0], th[1], th[2], th[3]
    TW_hat = T0_K / T_ref - a1 * pi - a2 * pi**2
    L = lam * (That - TW_hat)
    Lt = np.full_like(T, lam, dtype=float)
    Lp = lam * (a1 + 2.0 * a2 * pi)
    Lpp = np.full_like(T, 2.0 * lam * a2, dtype=float)
    N_cl = 1.0
    if mode == 'M1_ideal_SF':
        W = Wp = Wpp = np.zeros_like(T, dtype=float)
    elif mode == 'M2a_cluster_SF':
        N_cl = th[4]; W = Wp = Wpp = np.zeros_like(T, dtype=float)
    elif mode == 'M2b_constW_SF':
        W = np.full_like(T, th[4], dtype=float); Wp = Wpp = np.zeros_like(T, dtype=float)
    elif mode in ('expW', 'cluster_expW'):
        Wt_inf, Wt0, kw = th[4], th[5], th[6]
        if mode == 'cluster_expW': N_cl = th[7]
        e = np.exp(-np.clip(kw * pi, -20.0, 40.0))
        dWt = Wt_inf - Wt0
        Wt = Wt_inf - dWt * e
        W = Wt / N_cl; Wp = (dWt * kw * e) / N_cl; Wpp = -(dWt * (kw**2) * e) / N_cl
    else:
        raise ValueError(mode)
    x = solve_xe_vec(N_cl * L, N_cl * W)
    x1mx = x * (1.0 - x)
    denom = 1.0 / (N_cl * np.maximum(x1mx, 1e-300)) - 2.0 * W
    if np.any(denom <= 1e-8): return None
    chi_g = 1.0 / (That * denom)
    gxt = That * Lt; gxp = That * (Lp + (1.0 - 2.0 * x) * Wp)
    v_an = That * (x * Lp + x1mx * Wp)
    gpp_an = That * (x * Lpp + x1mx * Wpp) - chi_g * (gxp**2)
    gtp_an = (x * Lp + x1mx * Wp) - chi_g * gxt * gxp
    gtt_an = 2.0 * x * Lt - chi_g * (gxt**2)
    return v_an, -gpp_an, gtp_an, -gtt_an

def fit_model_converged(mode, pack, pows, starts, bounds, fixed_extra=None, c_bg_warm=None,
                        max_nfev_pass=500, max_restarts=8, tol_chi2=1e-5, central_polish=False):
    """Multi-start + iterated TRF restarts until strict stationarity and restart-invariance (<1e-4)."""
    T_all, P_all, val_all, sig_all = pack['T'], pack['P'], pack['val'], pack['sig']
    sl = pack['slices']; Ntot = pack['N']; That_all = T_all / T_ref
    Bp, Btt, Btp, Bpp = eval_poly_basis(T_all, P_all, pows)
    K_bg = len(pows); n_th = len(starts[0])
    s_rho, s_kap, s_alp, s_cp, s_w = sl['rho'], sl['kappa'], sl['alpha'], sl['cp'], sl['w']
    That_cp = That_all[s_cp]; inv_sig = 1.0 / sig_all

    def eval_fields(theta, c_bg):
        an = anom_dispatch(mode, T_all, P_all, theta, fixed_extra)
        if an is None: return None
        v_an, Hpp_an, Htp_an, Htt_an = an
        v_h = Bp @ c_bg + v_an; Hpp_h = -(Bpp @ c_bg) + Hpp_an
        Htp_h = (Btp @ c_bg) + Htp_an; Htt_h = -(Btt @ c_bg) + Htt_an
        if np.any(v_h <= 0.1): return None
        Htt_w = Htt_h[s_w]; denom_w = Hpp_h[s_w] - (Htp_h[s_w]**2) / np.maximum(Htt_w, 1e-9)
        if np.any(denom_w <= 1e-9) or np.any(Htt_w <= 1e-9): return None
        pred = np.empty(Ntot, dtype=float)
        pred[s_rho] = rho_ref / v_h[s_rho]
        pred[s_kap] = (Hpp_h[s_kap] / v_h[s_kap]) / P_scale
        pred[s_alp] = (Htp_h[s_alp] / v_h[s_alp]) / T_ref
        pred[s_cp]  = R_sp * That_cp * Htt_h[s_cp]
        pred[s_w]   = v_h[s_w] * np.sqrt(R_sp * T_ref / denom_w)
        return (pred - val_all) * inv_sig, v_h, Hpp_h, Htp_h, Htt_h, denom_w, pred

    def jac_cbg(v_h, Hpp_h, Htp_h, Htt_h, denom_w, pred):
        Jc = np.empty((Ntot, K_bg), dtype=float)
        Jc[s_rho] = (-(rho_ref / (v_h[s_rho]**2)) * inv_sig[s_rho])[:, None] * Bp[s_rho]
        vk = v_h[s_kap]
        Jc[s_kap] = ((-Bp[s_kap] * (Hpp_h[s_kap] / (vk**2))[:, None] - Bpp[s_kap] / vk[:, None]) * (inv_sig[s_kap] / P_scale)[:, None])
        va = v_h[s_alp]
        Jc[s_alp] = ((Btp[s_alp] / va[:, None] - Bp[s_alp] * (Htp_h[s_alp] / (va**2))[:, None]) * (inv_sig[s_alp] / T_ref)[:, None])
        Jc[s_cp]  = (-R_sp * That_cp * inv_sig[s_cp])[:, None] * Btt[s_cp]
        wp = pred[s_w]; r_tt = Htp_h[s_w] / Htt_h[s_w]
        dDw = -Bpp[s_w] - (2.0 * r_tt)[:, None] * Btp[s_w] - (r_tt**2)[:, None] * Btt[s_w]
        Jc[s_w] = ((wp / v_h[s_w])[:, None] * Bp[s_w] - (wp / (2.0 * denom_w))[:, None] * dDw) * inv_sig[s_w, None]
        return Jc

    def res_fn(params):
        out = eval_fields(params[:n_th], params[n_th:])
        return np.full(Ntot, 1e4) if out is None else out[0]

    def make_jac(use_central):
        def jac_fn(params):
            theta, c_bg = params[:n_th], params[n_th:]
            base = eval_fields(theta, c_bg)
            if base is None: return np.zeros((Ntot, n_th + K_bg))
            r0 = base[0]
            J = np.empty((Ntot, n_th + K_bg), dtype=float)
            J[:, n_th:] = jac_cbg(*base[1:])
            for j in range(n_th):
                h = 1e-6 * max(1.0, abs(theta[j]))
                tp = theta.copy(); tp[j] += h
                op = eval_fields(tp, c_bg)
                if use_central:
                    tm = theta.copy(); tm[j] -= h
                    om = eval_fields(tm, c_bg)
                    if op is not None and om is not None: J[:, j] = (op[0] - om[0]) / (2.0 * h)
                    elif op is not None: J[:, j] = (op[0] - r0) / h
                    elif om is not None: J[:, j] = (r0 - om[0]) / h
                    else: J[:, j] = 0.0
                else:
                    if op is not None: J[:, j] = (op[0] - r0) / h
                    else:
                        tm = theta.copy(); tm[j] -= h
                        om = eval_fields(tm, c_bg)
                        J[:, j] = (r0 - om[0]) / h if om is not None else 0.0
            return J
        return jac_fn

    if n_th == 0:
        c_start = constant_water_cbg(pows) if c_bg_warm is None else c_bg_warm.copy()
        sol = least_squares(lambda c: np.full(Ntot, 1e4) if eval_fields(np.array([]), c) is None else eval_fields(np.array([]), c)[0],
                            c_start,
                            jac=lambda c: np.zeros((Ntot, K_bg)) if eval_fields(np.array([]), c) is None else jac_cbg(*eval_fields(np.array([]), c)[1:]),
                            method='trf', x_scale='jac', ftol=1e-11, xtol=1e-11, gtol=1e-11, max_nfev=300)
        chi2 = float(np.sum(sol.fun**2))
        brk = {p: float(np.sum(sol.fun[sl[p]]**2)) for p in ['rho', 'kappa', 'alpha', 'cp', 'w']}
        return sol, chi2, brk, 0.0

    jac_fwd = make_jac(False)
    jac_cen = make_jac(True)
    lb = np.concatenate([bounds[0], np.full(K_bg, -np.inf)])
    ub = np.concatenate([bounds[1], np.full(K_bg,  np.inf)])

    best_sol = None; best_chi2 = float('inf'); best_brk = None
    for th_init in starts:
        th_init = np.clip(np.array(th_init, dtype=float), bounds[0] + 1e-7, bounds[1] - 1e-7)
        c_start = constant_water_cbg(pows) if c_bg_warm is None else c_bg_warm.copy()
        if eval_fields(th_init, c_start) is None: c_start = constant_water_cbg(pows)
        if eval_fields(th_init, c_start) is None: continue
        sol_bg = least_squares(
            lambda c: np.full(Ntot, 1e4) if eval_fields(th_init, c) is None else eval_fields(th_init, c)[0],
            c_start,
            jac=lambda c: np.zeros((Ntot, K_bg)) if eval_fields(th_init, c) is None else jac_cbg(*eval_fields(th_init, c)[1:]),
            method='trf', x_scale='jac', ftol=1e-8, xtol=1e-8, max_nfev=80
        )
        p_cur = np.concatenate([th_init, sol_bg.x])
        chi2_prev = float('inf')
        jfn = jac_cen if central_polish else jac_fwd
        for _ in range(max_restarts):
            sol = least_squares(res_fn, p_cur, jac=jfn, bounds=(lb, ub), method='trf', x_scale='jac',
                                ftol=1e-10, xtol=1e-10, gtol=1e-10, max_nfev=max_nfev_pass)
            chi2_cur = float(np.sum(sol.fun**2))
            p_cur = sol.x.copy()
            dchi2 = chi2_prev - chi2_cur
            chi2_prev = chi2_cur
            if sol.status > 0 and abs(dchi2) < tol_chi2:
                break
        if chi2_cur < best_chi2:
            best_chi2 = chi2_cur; best_sol = sol
            best_brk = {p: float(np.sum(sol.fun[sl[p]]**2)) for p in ['rho', 'kappa', 'alpha', 'cp', 'w']}

    # Independent restart-invariance check with central FD Jacobian from returned optimum
    sol_chk = least_squares(res_fn, best_sol.x, jac=jac_cen, bounds=(lb, ub), method='trf', x_scale='jac',
                            ftol=1e-11, xtol=1e-11, gtol=1e-11, max_nfev=max_nfev_pass)
    c2_chk = float(np.sum(sol_chk.fun**2))
    if c2_chk < best_chi2:
        best_chi2 = c2_chk; best_sol = sol_chk
        best_brk = {p: float(np.sum(sol_chk.fun[sl[p]]**2)) for p in ['rho', 'kappa', 'alpha', 'cp', 'w']}
        sol_chk2 = least_squares(res_fn, best_sol.x, jac=jac_cen, bounds=(lb, ub), method='trf', x_scale='jac',
                                 ftol=1e-11, xtol=1e-11, gtol=1e-11, max_nfev=max_nfev_pass)
        dchk = max(0.0, best_chi2 - float(np.sum(sol_chk2.fun**2)))
        if float(np.sum(sol_chk2.fun**2)) < best_chi2:
            best_chi2 = float(np.sum(sol_chk2.fun**2)); best_sol = sol_chk2
            best_brk = {p: float(np.sum(sol_chk2.fun[sl[p]]**2)) for p in ['rho', 'kappa', 'alpha', 'cp', 'w']}
    else:
        dchk = max(0.0, best_chi2 - c2_chk)
    assert dchk < 1e-4, f"Restart invariance failed for {mode}: dchk={dchk:.2e}"
    return best_sol, best_chi2, best_brk, dchk

def eval_model_at(mode, params, n_th, pows, T, P_MPa, fixed_extra=None):
    theta, c_bg = params[:n_th], params[n_th:]
    Bp, Btt, Btp, Bpp = eval_poly_basis(T, P_MPa, pows)
    an = anom_dispatch(mode, T, P_MPa, theta, fixed_extra)
    if an is None: return None
    v_an, Hpp_an, Htp_an, Htt_an = an
    That = T / T_ref
    v_h = Bp @ c_bg + v_an; Hpp_h = -(Bpp @ c_bg) + Hpp_an
    Htp_h = (Btp @ c_bg) + Htp_an; Htt_h = -(Btt @ c_bg) + Htt_an
    rho = rho_ref / v_h; kap = (Hpp_h / v_h) / P_scale; alp = (Htp_h / v_h) / T_ref
    cp = R_sp * That * Htt_h
    cv = cp - T * (alp**2) / (rho * kap * 1e-6)
    inv_w2 = rho * kap * 1e-6 - T * (alp**2) / cp
    w = np.where(inv_w2 > 0, 1.0 / np.sqrt(np.maximum(inv_w2, 1e-30)), np.nan)
    kap_bg = (-(Bpp @ c_bg) / v_h) / P_scale
    return dict(rho=rho, kappa=kap, alpha=alp, cp=cp, cv=cv, w=w, kap_bg=kap_bg)

def unpack_pack(db, use_ac=False, include_pathak=False):
    b = db['bulk']
    T = np.array(b['T'], dtype=float); P = np.array(b['P'], dtype=float)
    val = np.array(b['val'], dtype=float); sig = np.array(b['sig'], dtype=float)
    sl_raw = {k: slice(v[0], v[1]) for k, v in b['slices'].items()}
    props = ['rho', 'kappa', 'alpha', 'cp', 'w']
    T_l, P_l, v_l, s_l, slices = [], [], [], [], {}
    idx = 0
    for p in props:
        if p == 'cp' and use_ac:
            ac = np.array(db['ac_cp'], dtype=float)
            tp, pp, vp, sp = ac[:,0].tolist(), ac[:,1].tolist(), ac[:,2].tolist(), ac[:,3].tolist()
        else:
            s = sl_raw[p]
            tp, pp, vp, sp = T[s].tolist(), P[s].tolist(), val[s].tolist(), sig[s].tolist()
        if p == 'cp' and include_pathak:
            # Pathak et al. (2021) PNAS (PMC8017957): 218 +/- 10 at 228.9 K, 175 +/- 14 at 228.5 K (~0 MPa)
            tp += [228.9, 228.5]; pp += [0.0, 0.0]
            vp += [218.0 / M_H2O, 175.0 / M_H2O]; sp += [10.0 / M_H2O, 14.0 / M_H2O]
        slices[p] = slice(idx, idx + len(tp))
        idx += len(tp)
        T_l.extend(tp); P_l.extend(pp); v_l.extend(vp); s_l.extend(sp)
    return dict(T=np.array(T_l), P=np.array(P_l), val=np.array(v_l), sig=np.array(s_l), slices=slices, N=idx)

# =============================================================================
# 3. Main Verification Pipeline
# =============================================================================
def main():
    t0 = time.time()
    db = load_embedded_data()
    pack = unpack_pack(db, use_ac=False, include_pathak=False)
    pack_p = unpack_pack(db, use_ac=False, include_pathak=True)
    pack_ac = unpack_pack(db, use_ac=True, include_pathak=False)
    pack_ac_p = unpack_pack(db, use_ac=True, include_pathak=True)
    mish_arr = np.array(db['mish'], dtype=float)
    mT, mP, mK, mS = mish_arr[:,0], mish_arr[:,1], mish_arr[:,2], 0.10 * mish_arr[:,2]
    pows = make_poly_powers(D=5)
    print(f"Loaded embedded dataset: N={pack['N']} bulk points, N_holdout={len(mT)} Mishima kappa_T (checksum={DATA_SHA256_PREFIX})")

    # Verify logit-space solver accuracy up to L=25, W=2.5
    Ls_chk = np.array([0.01, 0.5, 2.0, 5.0, 10.0, 18.0, 25.0])
    max_xe_res = 0.0
    for Wc in [0.001, 1.0, 1.8, 2.2]:
        Ws_chk = np.full_like(Ls_chk, Wc)
        xs_chk = solve_xe_vec(Ls_chk, Ws_chk)
        res_chk = Ls_chk + np.log(xs_chk / (1.0 - xs_chk)) + Ws_chk * (1.0 - 2.0 * xs_chk)
        max_xe_res = max(max_xe_res, float(np.max(np.abs(res_chk))))
    assert max_xe_res < 1e-13
    print(f"  Verified exact logit-space xe solver (L<=25, W<=2.2): max residual = {max_xe_res:.2e}")

    # -------------------------------------------------------------------------
    # BLOCK 1: Reference IAPWS-G12-15 Benchmark, Schur Identity & Derivative Checks
    # -------------------------------------------------------------------------
    print("\n=== BLOCK 1: IAPWS-G12-15 (HOLTEN 2014) BENCHMARK & EXACT SCHUR IDENTITY ===")
    tab4 = [(273.15, 0.101325, 999.84229, 4218.3002),
            (235.15, 0.101325, 968.09999, 5997.5632),
            (250.0,  200.0,   1090.45677, 3708.3902),
            (200.0,  400.0,   1185.02800, 3338.5250),
            (250.0,  400.0,   1151.71517, 3757.2144)]
    max_schur_err = 0.0
    for T, P, r_t, cp_t in tab4:
        e = Holten2014.eval(T, P)
        max_schur_err = max(max_schur_err, e['dcv_err'])
        assert abs(e['rho'] - r_t) < 1e-4 and abs(e['cp'] - cp_t) < 1e-3
    assert max_schur_err < 1e-11
    h14_250 = Holten2014.eval(250.0, 0.101325); h14_228 = Holten2014.eval(228.25, 0.101325)
    h14_Tc = Holten2014.eval(228.2, 0.0)
    dS_h14 = Rm * h14_Tc['Lt']
    assert h14_250['kap_bg'] < 0.0 and h14_228['kap_bg'] < 0.0 and abs(dS_h14 - 24.7539) < 0.01
    chi2_h14 = {}
    for prop in ['rho', 'kappa', 'alpha', 'cp', 'w']:
        s = pack['slices'][prop]
        preds = np.array([Holten2014.eval(t, p)[prop] for t, p in zip(pack['T'][s], pack['P'][s])])
        chi2_h14[prop] = float(np.sum(((preds - pack['val'][s]) / pack['sig'][s])**2))
    m_h14 = np.array([Holten2014.eval(t, p)['kappa'] for t, p in zip(mT, mP)])
    mish_h14 = float(np.sum(((m_h14 - mK) / mS)**2)) / len(mT)
    print(f"  Table IV match verified; max Schur-complement identity error = {max_schur_err:.2e} J/(mol K)")
    print(f"  Holten2014 chi2 = {sum(chi2_h14.values()):.1f} (red={sum(chi2_h14.values())/pack['N']:.3f}), holdout Mishima = {mish_h14:.3f}")
    print(f"  Holten2014 conversion entropy at (228.2 K, 0 MPa): R*Lt(0,0) = {dS_h14:.2f} J/(mol K) (> fusion entropy 22.00 J/(mol K))")
    print(f"  Holten2014 negative-background artifact: kT_bg(250K)={h14_250['kap_bg']*1e4:.2f}e-4, kT_bg(228.25K)={h14_228['kap_bg']*1e4:.2f}e-4 /MPa -> Cv drops to {h14_228['cv']*M_H2O:.2f} J/(mol K)")

    # Finite-difference verification of both expW (linear-T) and VH_cluster_SF (1/T van 't Hoff) derivatives
    T0t, P0t, eT, eP = 248.0, 75.0, 1e-2, 1e-2
    dt, dp = eT / T_ref, eP / P_scale
    tht = np.array([225.0, 2.8, 0.12, 0.025, 2.3, 1.65, 0.6])
    def g_ex(t, p):
        Th = t / T_ref; pp = p / P_scale
        L = tht[1] * (Th - (tht[0] / T_ref - tht[2] * pp - tht[3] * pp**2))
        W = tht[4] - (tht[4] - tht[5]) * math.exp(-tht[6] * pp)
        x = solve_xe_vec(np.array([L]), np.array([W]))[0]
        return Th * (x * L + x * math.log(x) + (1 - x) * math.log(1 - x) + W * x * (1 - x))
    g0 = g_ex(T0t, P0t)
    v_a, Hpp_a, Htp_a, Htt_a = anom_dispatch('expW', np.array([T0t]), np.array([P0t]), tht)
    fd_err = max(abs(v_a[0] - (g_ex(T0t, P0t+eP) - g_ex(T0t, P0t-eP)) / (2*dp)),
                 abs(Hpp_a[0] + (g_ex(T0t, P0t+eP) - 2*g0 + g_ex(T0t, P0t-eP)) / dp**2),
                 abs(Htt_a[0] + (g_ex(T0t+eT, P0t) - 2*g0 + g_ex(T0t-eT, P0t)) / dt**2))
    assert fd_err < 1e-6

    th_vh = np.array([225.0, 2.8, 0.12, 0.025, 3.5])
    def g_vh(t, p):
        Th = t / T_ref; pp = p / P_scale
        TWh = th_vh[0]/T_ref - th_vh[2]*pp - th_vh[3]*pp**2
        L = th_vh[1]*(1.0 - TWh/Th); N = th_vh[4]
        x = 1.0 / (1.0 + math.exp(N*L))
        return x*th_vh[1]*(Th - TWh) + (Th/N)*(x*math.log(x) + (1-x)*math.log(1-x))
    g0v = g_vh(T0t, P0t)
    vv, Hppv, Htpv, Httv = anom_dispatch('VH_cluster_SF', np.array([T0t]), np.array([P0t]), th_vh)
    fd_err_vh = max(abs(vv[0] - (g_vh(T0t, P0t+eP) - g_vh(T0t, P0t-eP)) / (2*dp)),
                    abs(Hppv[0] + (g_vh(T0t, P0t+eP) - 2*g0v + g_vh(T0t, P0t-eP)) / dp**2),
                    abs(Httv[0] + (g_vh(T0t+eT, P0t) - 2*g0v + g_vh(T0t-eT, P0t)) / dt**2),
                    abs(Htpv[0] - (g_vh(T0t+eT, P0t+eP) - g_vh(T0t+eT, P0t-eP) - g_vh(T0t-eT, P0t+eP) + g_vh(T0t-eT, P0t-eP)) / (4*dt*dp)))
    assert fd_err_vh < 1e-6
    print(f"  Analytical derivatives verified by FD: expW max err = {fd_err:.2e}, van 't Hoff (1/T) max err = {fd_err_vh:.2e}")

    # -------------------------------------------------------------------------
    # BLOCK 2: Pillar 1 — Audited Theorem 1A (Model Assumption & Schottky Shift),
    #          Audited 1/T-Field Theorem 1B, and Theorem 1C Counterexample/Withdrawal
    # -------------------------------------------------------------------------
    print("\n=== BLOCK 2: PILLAR 1 — AUDITED THEOREMS 1A & 1B + THEOREM 1C WITHDRAWAL AUDIT ===")
    # Theorem 1A: Model-assumption benchmark (dS_conv <= dS_melt = 22.00 J/(mol K), NOT a Third-Law bound)
    dS_melt = 6008.0 / 273.15
    s_melt = dS_melt / Rm
    dCp_TW_ideal = 0.25 * (dS_melt**2) / Rm
    res_sch1 = minimize_scalar(lambda u: -Rm*(u**2)*math.exp(u-s_melt)/((1.0+math.exp(u-s_melt))**2), bounds=(0.1, 15.0), method='bounded')
    dCp_sch_ideal = -res_sch1.fun; Tmax_TW_ideal = s_melt / res_sch1.x

    s_h14 = dS_h14 / Rm
    dCp_TW_h14 = 0.25 * (dS_h14**2) / Rm
    res_sch_h14 = minimize_scalar(lambda u: -Rm*(u**2)*math.exp(u-s_h14)/((1.0+math.exp(u-s_h14))**2), bounds=(0.1, 15.0), method='bounded')
    dCp_sch_h14 = -res_sch_h14.fun

    ang_arr = np.array(db['emp01']['ang'])
    Cp_236 = float(ang_arr[np.argmin(np.abs(ang_arr[:,0] - 236.0)), 1]) * M_H2O
    N_eff_228_TW = 4.0 * Rm * (218.0 - 70.0) / (dS_melt**2)
    N_eff_228_2sig_TW = 4.0 * Rm * (198.0 - 75.0) / (dS_melt**2)
    def max_dcp_vh(N, s_val):
        r = minimize_scalar(lambda u: -Rm*N*(u**2)*math.exp(N*(u-s_val))/((1.0+math.exp(N*(u-s_val)))**2) if abs(N*(u-s_val))<500 else 0.0,
                            bounds=(max(0.01, s_val-10.0/N), s_val+10.0/N), method='bounded')
        return -r.fun
    N_req_vh_cent = brentq(lambda N: max_dcp_vh(N, s_melt) - 148.0, 1.0, 30.0)
    N_req_vh_2sig = brentq(lambda N: max_dcp_vh(N, s_melt) - 123.0, 1.0, 30.0)
    N_eff_228_h14 = 4.0 * Rm * (218.0 - 70.0) / (dS_h14**2)

    print("  [Theorem 1A — Model-Assumption Benchmark (NOT a Third-Law bound)]")
    print(f"    Under assumption dS_conv <= dS_melt = {dS_melt:.2f} J/(mol K) (N=1, w=0):")
    print(f"      At Widom locus (x=1/2): dCp_fl(TW) <= {dCp_TW_ideal:.2f} J/(mol K); exact van 't Hoff Schottky max <= {dCp_sch_ideal:.2f} J/(mol K) (at Tmax/TW={Tmax_TW_ideal:.4f})")
    print(f"      Pathak (228.9 K, 218+/-10): N_eff >= {N_eff_228_TW:.2f} (x=1/2) / {N_req_vh_cent:.2f} (exact van 't Hoff) [central bg=70]; >= {N_eff_228_2sig_TW:.2f} / {N_req_vh_2sig:.2f} [-2sig, bg=75]")
    print(f"    Under IAPWS-G12-15 scale dS_conv = {dS_h14:.2f} J/(mol K): dCp_fl(TW)={dCp_TW_h14:.2f}, van 't Hoff max={dCp_sch_h14:.2f} J/(mol K) -> N_eff >= {N_eff_228_h14:.2f}")
    assert abs(dCp_TW_ideal - 14.55) < 0.01 and abs(dCp_sch_ideal - 21.88) < 0.01

    # Theorem 1B: Exact field-space shape invariants & audited 1/T-field (+ T^-2 prefactor) peak-width-to-tail test
    def L_half(wt):
        s = math.sqrt((2.0 - wt) / (4.0 - wt))
        return 2.0 * math.atanh(s) - wt * s
    def I_inv(wt): return L_half(wt) / (2.0 - wt)
    def chi_ratio(L, wt):
        x = solve_xe_vec(np.array([L]), np.array([wt]))[0]
        y = x * (1.0 - x)
        return 2.0 * (2.0 - wt) * y / (1.0 - 2.0 * wt * y)
    def R_shape(z, wt):
        if wt >= 2.0:
            s = brentq(lambda s: s + s**3/3.0 - (4.0/3.0)*abs(z), 0.0, max(10.0, (4.0*abs(z))**(1.0/3.0)+2.0))
            return 1.0 / (1.0 + s*s)
        return chi_ratio(abs(z) * L_half(wt), wt)
    assert abs(I_inv(0.0) - math.log(1.0 + math.sqrt(2.0))) < 1e-14
    print(f"\n  [Theorem 1B — Exact Field-Space Invariants & Audited 1/T-Field Peak-Width-to-Tail Test (NO dS_conv bound)]")
    print(f"    Field-space invariants: I(0)={I_inv(0.0):.5f}, R(5;0)={R_shape(5,0):.5f} vs R(5;2-)={R_shape(5,2):.5f}")

    T1, Cp1 = 236.01, Cp_236
    T2 = float(ang_arr[np.argmin(np.abs(ang_arr[:,0] - 250.0)), 0]); Cp2 = float(ang_arr[np.argmin(np.abs(ang_arr[:,0] - 250.0)), 1]) * M_H2O
    T3 = float(ang_arr[np.argmin(np.abs(ang_arr[:,0] - 260.0)), 0]); Cp3 = float(ang_arr[np.argmin(np.abs(ang_arr[:,0] - 260.0)), 1]) * M_H2O
    Tp = 228.9
    print("    Exact van 't Hoff (1/T field + T^-2 factor, free TW so true peak sits at 228.9 K, matching 228.9 K & 236.01 K):")
    for Cp_bg in [65.0, 68.0, 70.0, 72.0, 74.0]:
        r1 = (Cp1 - Cp_bg) / (218.0 - Cp_bg); r2 = (Cp2 - Cp_bg) / (218.0 - Cp_bg); r3 = (Cp3 - Cp_bg) / (218.0 - Cp_bg)
        # Free TW exact w=0 van 't Hoff (peak at Tp=228.9 K)
        def r_vh_free(T, xp):
            up = -math.atanh(1.0 / xp)
            uT = up + xp * (1.0 - Tp / T)
            return (((Tp / T)**2) / (math.cosh(uT)**2)) * (math.cosh(up)**2)
        xp_sol = brentq(lambda xp: r_vh_free(T1, xp) - r1, 1.0001, 200.0)
        r2_0, r3_0 = r_vh_free(T2, xp_sol), r_vh_free(T3, xp_sol)
        # Athermal w_tilde in [0, 2) with exact 1/T field + T^-2 factor (TW = 228.9 K)
        def pred_ath(wt, T_tgt):
            tgt1 = r1 * ((T1 / Tp)**2)
            L1 = brentq(lambda L: chi_ratio(L, wt) - tgt1, 0.0, 200.0)
            m_inv = (1.0 - Tp / T_tgt) / (1.0 - Tp / T1)
            return ((Tp / T_tgt)**2) * chi_ratio(m_inv * L1, wt)
        p2_2 = pred_ath(1.99999, T2); p3_2 = pred_ath(1.99999, T3)
        wt2 = brentq(lambda w: pred_ath(w, T2) - r2, 0.0, 1.99999) if r2 < p2_2 else 2.0
        wt3 = brentq(lambda w: pred_ath(w, T3) - r3, 0.0, 1.99999) if r3 < p3_2 else 2.0
        # Holten linear-T field + T^+2 factor (w=0)
        a_h = brentq(lambda a: ((T1/Tp)**2)/(math.cosh(0.5*a*(T1/Tp-1.0))**2) - r1, 0.01, 500.0)
        r2_h = ((T2/Tp)**2)/(math.cosh(0.5*a_h*(T2/Tp-1.0))**2)
        print(f"      Cp_bg={Cp_bg:4.1f}: van 't Hoff w=0 underpredicts 250K by {r2/r2_0:5.1f}x, 260K by {r3/r3_0:5.0f}x | wt_min(1/T,250K)={wt2:.4f}, wt_min(260K)={wt3:.4f} | Holten T+2 w=0: {r2/r2_h:5.1f}x")
        assert r2 / r2_0 > 40.0 and r3 / r3_0 > 650.0

    # Floating-TW athermal 1/T cross-check (exact peak of (Tp/T)^2*chi at Tp=228.9 K)
    # Stationarity at T=Tp: d/dtau ln[tau^2 * chi(Lp + xp*(1-tau))] = 2 - xp*(2x-1)/(1-2*wt*y)^2 = 0 (x > 1/2)
    def wt_min_ath_float_250(Cp_bg):
        r1 = (Cp1 - Cp_bg) / (218.0 - Cp_bg); r2 = (Cp2 - Cp_bg) / (218.0 - Cp_bg)
        def pred_fl(wt):
            y_pk = (2.0*wt - 1.0) / (6.0*wt) if wt > 0.5 else 0.0
            f_pk = math.sqrt(1.0 - 4.0*y_pk) / ((1.0 - 2.0*wt*y_pk)**2)
            xp_lo = 2.0 / f_pk * (1.0 + 1e-6)
            def solve_yp(xp):
                return brentq(lambda y: math.sqrt(max(0.0, 1.0-4.0*y))/((1.0-2.0*wt*y)**2) - 2.0/xp, y_pk, 0.25, xtol=1e-13)
            def eval_ratio(T, xp):
                yp = solve_yp(xp); mp = math.sqrt(1.0 - 4.0*yp)
                Lp = -(2.0*math.atanh(mp) - wt*mp)
                chi_p = yp / (1.0 - 2.0*wt*yp)
                tau = Tp / T; L = Lp + xp*(1.0 - tau)
                x = solve_xe_vec(np.array([L]), np.array([wt]))[0]; y = x*(1.0 - x)
                return (tau**2) * (y / (1.0 - 2.0*wt*y)) / chi_p
            xp_sol = brentq(lambda xp: eval_ratio(T1, xp) - r1, xp_lo, 400.0)
            return eval_ratio(T2, xp_sol)
        return brentq(lambda w: pred_fl(w) - r2, 0.0, 1.9999)
    wt_fl_70 = wt_min_ath_float_250(70.0)
    wt_fl_72 = wt_min_ath_float_250(72.0)
    wt_fl_74 = wt_min_ath_float_250(74.0)
    print(f"    Floating-TW athermal cross-check (250K): Cp_bg=70 -> {wt_fl_70:.4f} (vs 1.8505 fixed), 72 -> {wt_fl_72:.4f} (vs 1.7731), 74 -> {wt_fl_74:.4f} (vs 1.6791) [shift <= 0.002]")
    assert abs(wt_fl_70 - 1.8517) < 0.002 and abs(wt_fl_74 - 1.6807) < 0.002

    # Background-slope sensitivity of Theorem 1B (c1 in [-0.15, +0.15] J/(mol K^2))
    r2_slope_min, r2_slope_max = 1e9, 0.0
    for c0 in [65.0, 70.0, 74.0]:
        for c1 in [-0.15, 0.0, +0.15]:
            bg = lambda T: c0 + c1*(T - Tp)
            if Cp3 - bg(T3) <= 0: continue
            r1s = (Cp1-bg(T1))/(218.0-bg(Tp)); r2s = (Cp2-bg(T2))/(218.0-bg(Tp))
            def r_vh_s(T, xp):
                up = -math.atanh(1.0 / xp); uT = up + xp * (1.0 - Tp / T)
                return (((Tp/T)**2)/(math.cosh(uT)**2))*(math.cosh(up)**2)
            xps = brentq(lambda xp: r_vh_s(T1, xp) - r1s, 1.0001, 200.0)
            fac = r2s / r_vh_s(T2, xps)
            r2_slope_min = min(r2_slope_min, fac); r2_slope_max = max(r2_slope_max, fac)

    # Exact energetic regular-solution mixing: G_ex = x(dH - T*dS) + RT[x ln x + (1-x) ln(1-x)] + Omega*x*(1-x),
    # with dH = -s*R*TW, dS = -s*R, Omega = wt_W*R*TW > 0, L = s*(1 - TW/T) > 0 for T > TW (x < 1/2, 1-2x > 0).
    # Exact mixed derivative: G_xT = -[dH + Omega*(1-2x)]/T = (R*TW/T)*[s - wt_W*(1-2x)].
    def G_ex_energ(T, TW, s, wt_W):
        Lt = s * (1.0 - TW / T); wt = wt_W * (TW / T)
        x = solve_xe_vec(np.array([Lt]), np.array([wt]))[0]
        return Rm * TW * (x * s * (T/TW - 1.0) + (T/TW) * (x*math.log(x) + (1.0-x)*math.log(1.0-x)) + wt_W * x * (1.0-x))
    def dCp_energ_exact(T, TW, s, wt_W):
        Lt = s * (1.0 - TW / T); wt = wt_W * (TW / T)
        x = solve_xe_vec(np.array([Lt]), np.array([wt]))[0]; y = x * (1.0 - x)
        return Rm * ((TW / T)**2) * ((s - wt_W * (1.0 - 2.0 * x))**2) * (y / (1.0 - 2.0 * wt * y))
    # Direct FD verification of exact minus sign in dCp_energ_exact against -T * d^2 G_ex / dT^2
    for (T_fd, s_fd, w_fd) in [(244.0, 2.0, 1.8), (260.0, 0.5, 1.0)]:
        h_fd = 1e-2
        fd_val = -T_fd * (G_ex_energ(T_fd+h_fd, Tp, s_fd, w_fd) - 2.0*G_ex_energ(T_fd, Tp, s_fd, w_fd) + G_ex_energ(T_fd-h_fd, Tp, s_fd, w_fd)) / (h_fd**2)
        ex_val = dCp_energ_exact(T_fd, Tp, s_fd, w_fd)
        assert abs(ex_val - fd_val) / ex_val < 1e-6, f"Energetic FD mismatch: {ex_val} vs {fd_val}"

    def pred_energetic_fixed(wt_W, Cp_bg, T_tgt):
        r1e = (Cp1 - Cp_bg) / (218.0 - Cp_bg)
        def ratio(T, s): return dCp_energ_exact(T, Tp, s, wt_W) / dCp_energ_exact(Tp, Tp, s, wt_W)
        if ratio(T1, 1e-6) < r1e: return None
        s_sol = brentq(lambda s: ratio(T1, s) - r1e, 1e-6, 400.0)
        return ratio(T_tgt, s_sol)
    # Check Cp_bg=70 (impossible for any single-phase wt_W < 2), Cp_bg=72, and Cp_bg=74
    w_cap_70 = brentq(lambda w: ((Tp/T1)**2)*(((2.0-w)/(2.0-w*Tp/T1))**3) - (Cp1-70.0)/(218.0-70.0), 0.0, 1.99999)
    max_p2_70 = max(pred_energetic_fixed(w, 70.0, T2) for w in np.linspace(0.0, w_cap_70 - 1e-4, 120))
    r2_70 = (Cp2 - 70.0) / (218.0 - 70.0)
    wt_en_72_250 = brentq(lambda w: pred_energetic_fixed(w, 72.0, T2) - (Cp2-72.0)/(218.0-72.0), 0.0, 1.80)
    wt_en_72_260 = brentq(lambda w: pred_energetic_fixed(w, 72.0, T3) - (Cp3-72.0)/(218.0-72.0), 0.0, 1.82)
    wt_en_74_250 = brentq(lambda w: pred_energetic_fixed(w, 74.0, T2) - (Cp2-74.0)/(218.0-74.0), 0.0, 1.80)
    wt_en_74_260 = brentq(lambda w: pred_energetic_fixed(w, 74.0, T3) - (Cp3-74.0)/(218.0-74.0), 0.0, 1.80)
    print(f"    Slope sensitivity (c1 in [-0.15, +0.15]): w=0 underpredicts 250K by {r2_slope_min:.1f}x-{r2_slope_max:.1f}x")
    print(f"    Energetic regular-solution mixing (FD-verified exact sign [s - wt_W*(1-2x)]^2, fixed TW=228.9 K):")
    print(f"      Cp_bg<=70: IMPOSSIBLE for single-phase wt_W<2 (Cp_bg=70 max r(250K)={max_p2_70:.5f} < obs {r2_70:.5f})")
    print(f"      Cp_bg=72: wt_W >= {wt_en_72_250:.4f} (250K), >= {wt_en_72_260:.4f} (260K) | Cp_bg=74: wt_W >= {wt_en_74_250:.4f} (250K), >= {wt_en_74_260:.4f} (260K)")
    assert r2_slope_min > 35.0 and max_p2_70 < r2_70 and wt_en_72_250 > 1.74 and wt_en_74_250 > 1.63

    # Explicit Counterexample & Withdrawal Audit of Old Theorem 1C
    print("\n  [Audit & Withdrawal of Old Theorem 1C (T-space Log-Convexity)]")
    dS_ce = 13.84; TW_ce = 228.9; dH_ce = TW_ce * dS_ce
    def dCp_ce(T):
        L = (dH_ce / Rm) * (1.0 / T - 1.0 / TW_ce)
        x = 1.0 / (1.0 + math.exp(L))
        return Rm * ((dH_ce / (Rm * T))**2) * x * (1.0 - x)
    T_ce = 244.0; hT = 1e-4
    f0 = math.log(dCp_ce(T_ce))
    fp = (math.log(dCp_ce(T_ce+hT)) - math.log(dCp_ce(T_ce-hT))) / (2*hT)
    fpp = (math.log(dCp_ce(T_ce+hT)) - 2*f0 + math.log(dCp_ce(T_ce-hT))) / (hT**2)
    K_T_ce = fpp / (fp**2)
    # Also beta = 1/T value for the same ideal model:
    b_ce = 1.0 / T_ce; hb = 1e-6
    def ln_T2dCp_ce(beta):
        L = (dH_ce / Rm) * beta - dS_ce / Rm
        x = 1.0 / (1.0 + math.exp(L))
        return math.log((dH_ce**2 / Rm) * x * (1.0 - x))
    fbp = (ln_T2dCp_ce(b_ce+hb) - ln_T2dCp_ce(b_ce-hb)) / (2*hb)
    fbpp = (ln_T2dCp_ce(b_ce+hb) - 2*ln_T2dCp_ce(b_ce) + ln_T2dCp_ce(b_ce-hb)) / (hb**2)
    K_beta_ce = fbpp / (fbp**2)
    # Verify non-robustness of beta-space K_beta under FD-verified energetic mixing, linear-T field (dCp_conv != 0), & background slope:
    def K_beta_eval(fn_ln_T2dCp, T_eval):
        be = 1.0 / T_eval
        p1 = (fn_ln_T2dCp(be+hb) - fn_ln_T2dCp(be-hb)) / (2*hb)
        p2 = (fn_ln_T2dCp(be+hb) - 2*fn_ln_T2dCp(be) + fn_ln_T2dCp(be-hb)) / (hb**2)
        return p2 / (p1**2)
    K_beta_energ_ce = K_beta_eval(lambda b: math.log(((1.0/b)**2) * dCp_energ_exact(1.0/b, Tp, 0.5, 1.0)), 244.0)
    K_beta_energ_260 = K_beta_eval(lambda b: math.log(((1.0/b)**2) * dCp_energ_exact(1.0/b, Tp, 0.5, 1.0)), 260.0)
    K_max_10 = 0.25 * (math.sqrt(3.0*1.0) - math.sqrt(2.0-1.0))**2
    K_beta_holten_w0 = K_beta_eval(
        lambda b: math.log(((1.0/b)**2) * Rm * ((1.0/b / Tp)**2) * (1.0/(1.0+math.exp(1.0*(1.0/b/Tp - 1.0)))) * (1.0 - 1.0/(1.0+math.exp(1.0*(1.0/b/Tp - 1.0))))),
        244.0
    )

    # Background-slope sensitivity of empirical K_beta on Angell (1982) 236-260 K:
    uT = np.unique(np.round(ang_arr[:,0], 2))
    Ta, Cpa, sCpa = [], [], []
    for t in uT:
        if t <= 260.5:
            m = np.abs(ang_arr[:,0] - t) < 0.05
            vals = ang_arr[m, 1] * M_H2O
            Ta.append(t); Cpa.append(np.mean(vals)); sCpa.append(max(0.015*np.mean(vals), np.std(vals)/math.sqrt(len(vals))))
    Ta, Cpa, sCpa = np.array(Ta), np.array(Cpa), np.array(sCpa)
    b_ang = 1.0/Ta - 1.0/244.0; X_b = np.column_stack([np.ones_like(b_ang), b_ang, b_ang**2])
    def emp_Kbeta(c0, c1):
        dCp = Cpa - (c0 + c1*(Ta - 244.0))
        y = np.log((Ta**2)*dCp); Wm = np.diag((dCp/sCpa)**2)
        cov = np.linalg.inv(X_b.T @ Wm @ X_b); _, p1, p2 = cov @ (X_b.T @ Wm @ y)
        g = np.array([0.0, -4.0*p2/p1**3, 2.0/p1**2])
        return 2.0*p2/p1**2, math.sqrt(float(g @ cov @ g))
    Kb_70_0, sKb_70_0 = emp_Kbeta(70.0, 0.0)
    Kb_72_p, sKb_72_p = emp_Kbeta(72.0, +0.15)
    print(f"    Reviewer counterexample (w=0, N=1, const dH, dS=13.84, TW=228.9 K): K_T(244 K) = {K_T_ce:+.4f} (> 0, refuting old T-space Thm 1C!)")
    print(f"    Same model in beta=1/T on T^2*dCp: K_beta(244 K) = {K_beta_ce:+.2f} (< 0); BUT K_beta is NOT model-independent:")
    print(f"      Energetic mixing (wt_W=1.0, s=0.5): K_beta(244 K) = {K_beta_energ_ce:+.4f} (260 K: {K_beta_energ_260:+.4f}) > athermal K_max(1.0) = {K_max_10:.4f}")
    print(f"      Holten linear-T field (w=0, lam=1.0, dCp_conv != 0): K_beta(244 K) = {K_beta_holten_w0:+.4f} (> 0, violating w=0 K_beta < 0)")
    print(f"      Angell 1982 sensitivity: (c0=70, c1=0) K_beta={Kb_70_0:+.2f}+/-{sKb_70_0:.2f}; (c0=72, c1=+0.15) K_beta={Kb_72_p:+.2f}+/-{sKb_72_p:.2f}")
    print("    --> Old Theorem 1C and classical-Cp-only bounds wt >= 1.57-1.83 are WITHDRAWN.")
    assert abs(K_T_ce - 0.2181) < 0.002 and K_beta_ce < -100.0 and K_beta_energ_ce > K_max_10 and K_beta_holten_w0 > 0.0

    # -------------------------------------------------------------------------
    # BLOCK 3: Pillar 2 — Strictly Converged Multi-Start Global EoS Discrimination
    # -------------------------------------------------------------------------
    print("\n=== BLOCK 3: PILLAR 2 — CONVERGED GLOBAL EoS DISCRIMINATION (D=5, K_bg=19, RESTART-VERIFIED) ===")
    sol_m0, c2_m0, brk_m0, _ = fit_model_converged('M0_poly', pack, pows, [[]], (np.array([]), np.array([])))
    sol_m0_p, c2_m0_p, _, _ = fit_model_converged('M0_poly', pack_p, pows, [[]], (np.array([]), np.array([])))
    c_bg_m0 = sol_m0.x.copy()
    print(f"  M0_poly                  (k=19): EQ chi2={c2_m0:8.2f} (w={brk_m0['w']:7.1f}) | EQ+P chi2={c2_m0_p:8.2f}")

    # Diagnostic reproduction of old T0<=290 bound (18456.7) and unconstrained local basin (2728.7)
    _, c2_m1_oldbox, _, _ = fit_model_converged('M1_ideal_SF', pack, pows, [[250.0, 2.5, 0.09, 0.01]],
                                                (np.array([150.0, 0.1, -0.2, -0.5]), np.array([290.0, 2.645, 0.8, 0.5])), c_bg_warm=c_bg_m0)
    sol_m1_loc, c2_m1_loc, _, _ = fit_model_converged('M1_ideal_SF', pack, pows, [[250.0, 2.5, 0.09, 0.01]],
                                                      (np.array([120.0, 0.1, -0.5, -1.0]), np.array([310.0, 50.0, 1.5, 1.0])), c_bg_warm=c_bg_m0)
    print(f"  [Diagnostic checks] M1_ideal_SF (old box T0<=290, lam<=2.645): chi2={c2_m1_oldbox:.1f}; unconstrained local basin (T0={sol_m1_loc.x[0]:.1f}K, lam={sol_m1_loc.x[1]:.2f}): chi2={c2_m1_loc:.1f}")
    assert abs(c2_m1_oldbox - 18456.7) < 1.0 and abs(c2_m1_loc - 2728.7) < 1.5

    # Full converged competing-model suite (BOTH constrained dS<=22.0 model assumption AND unconstrained!)
    comp_specs = [
        ('M1_ideal_SF_constr',    'M1_ideal_SF',    [[300.0, 2.6, 0.10, 0.017], [220.0, 2.6, 0.12, 0.02]],
         ([120.0, 0.1, -0.5, -1.0], [310.0, 2.6454, 1.5, 1.0]), False),
        ('M1_ideal_SF_unconstr',  'M1_ideal_SF',    [[182.0, 16.9, 0.101, 0.017], [250.0, 6.8, 0.055, 0.001]],
         ([120.0, 0.1, -0.5, -1.0], [310.0, 50.0, 1.5, 1.0]), False),
        ('M2a_cluster_SF_constr', 'M2a_cluster_SF', [[210.0, 2.6, 0.10, 0.018, 6.9], [220.0, 2.4, 0.09, 0.01, 8.0]],
         ([120.0, 0.1, -0.5, -1.0, 1.0], [310.0, 2.6454, 1.5, 1.0, 200.0]), False),
        ('M2a_cluster_SF_unconstr','M2a_cluster_SF',[[182.0, 16.9, 0.101, 0.017, 1.05], [220.0, 5.0, 0.11, 0.02, 3.0]],
         ([120.0, 0.1, -0.5, -1.0, 1.0], [310.0, 50.0, 1.5, 1.0, 200.0]), False),
        ('VH_ideal_SF_unconstr',  'VH_ideal_SF',    [[191.0, 19.9, 0.084, 0.010], [220.0, 8.0, 0.10, 0.01]],
         ([120.0, 0.1, -0.5, -1.0], [310.0, 50.0, 1.5, 1.0]), False),
        ('VH_cluster_SF_unconstr','VH_cluster_SF',  [[209.0, 4.0, 0.091, 0.011, 4.9], [191.0, 20.0, 0.084, 0.010, 1.05]],
         ([120.0, 0.1, -0.5, -1.0, 1.0], [310.0, 50.0, 1.5, 1.0, 200.0]), False),
        ('M2b_constW_SF_constr',  'M2b_constW_SF',  [[229.8, 2.6, 0.117, 0.013, 1.59], [215.0, 2.6, 0.10, 0.02, 1.85]],
         ([120.0, 0.1, -0.5, -1.0, 0.0], [310.0, 2.6454, 1.5, 1.0, 1.99]), False),
        ('M2b_constW_SF_unconstr','M2b_constW_SF',  [[207.6, 15.9, 0.102, 0.016, 1.98], [229.8, 2.6, 0.117, 0.013, 1.59]],
         ([120.0, 0.1, -0.5, -1.0, 0.0], [310.0, 50.0, 1.5, 1.0, 1.99]), False),
        ('M6a_spinodal',          'M6a_spinodal',   [[231.0, 0.09, 0.007, -1.37, 1.46], [224.0, 0.10, 0.01, -2.0, 0.2], [227.2, 0.099, 0.008, -2.4, 1.2]],
         ([120.0, -0.5, -1.0, -200.0, -200.0], [235.9, 2.0, 1.0, -1e-6, 200.0]), True),
        ('M6b_weakcryst',         'M6b_weakcryst',  [[221.7, 0.078, 0.0065, 0.26, -0.40], [218.0, 0.09, 0.01, 0.3, -0.1]],
         ([120.0, -0.5, -1.0, 1e-6, -200.0], [235.9, 2.0, 1.0, 200.0, 200.0]), True),
    ]

    comp_res = {}
    print(f"  {'Model':24s} | {'k':2s} | {'EQ chi2':8s} | {'w_eq':6s} | {'Mish':4s} | {'EQ+P chi2':9s} | {'dchk':7s} | Key params (EQ)")
    sol_ideal_eq = None; sol_ideal_p = None
    for lbl, mode, starts, bnds, cpol in comp_specs:
        sol_eq, c2_eq, brk_eq, d_eq = fit_model_converged(mode, pack, pows, starts, (np.array(bnds[0]), np.array(bnds[1])),
                                                          c_bg_warm=c_bg_m0, central_polish=cpol)
        sol_p, c2_p, brk_p, d_p = fit_model_converged(mode, pack_p, pows, [sol_eq.x[:len(starts[0])].tolist()] + starts,
                                                      (np.array(bnds[0]), np.array(bnds[1])), c_bg_warm=sol_eq.x[len(starts[0]):], central_polish=cpol)
        n_th = len(starts[0]); k_tot = n_th + len(pows)
        ev_m = eval_model_at(mode, sol_eq.x, n_th, pows, mT, mP)
        mish = float(np.sum(((ev_m['kappa'] - mK) / mS)**2)) / len(mT) if ev_m else float('nan')
        ev_all = eval_model_at(mode, sol_eq.x, n_th, pows, pack['T'], pack['P'])
        min_kbg_all = float(np.min(ev_all['kap_bg']) * 1e4)
        min_cv_all = float(np.min(ev_all['cv']) * M_H2O)
        comp_res[lbl] = (c2_eq, c2_p, k_tot, sol_eq.x[:n_th], min_kbg_all, min_cv_all)
        if lbl == 'M1_ideal_SF_unconstr': sol_ideal_eq, sol_ideal_p = sol_eq, sol_p
        pstr = ", ".join(f"{v:.3g}" for v in sol_eq.x[:n_th])
        print(f"  {lbl:24s} | {k_tot:2d} | {c2_eq:8.2f} | {brk_eq['w']:6.1f} | {mish:4.2f} | {c2_p:9.2f} | {max(d_eq,d_p):7.1e} | [{pstr}] | kbg>={min_kbg_all:+.2f}, cv>={min_cv_all:.1f}")

    # Assert exact reviewer convergence checks (Point 2 & Point 3) and background diagnostic on M6b_weakcryst
    assert comp_res['M6a_spinodal'][0] <= 864.5 and abs(comp_res['M6a_spinodal'][0] - 863.84) < 0.2
    assert comp_res['M6b_weakcryst'][0] <= 811.5 and abs(comp_res['M6b_weakcryst'][0] - 811.42) < 0.2
    assert comp_res['M6b_weakcryst'][4] < 0.0  # unphysical negative background compressibility in M6b_weakcryst
    assert abs(comp_res['M1_ideal_SF_unconstr'][0] - 682.15) < 0.2
    assert abs(comp_res['M2a_cluster_SF_unconstr'][0] - 682.15) < 0.2
    assert comp_res['M6a_spinodal'][1] > comp_res['M6a_spinodal'][0]  # monotonicity restored!

    # Strictly nested, unconstrained (lam <= 50), exact-solver profile scan across W_inf = 2
    lb_e = np.array([120.0, 0.1, -0.5, -1.0, 0.0, 0.0001])
    w_grid = [0.001, 1.0, 1.5, 1.7, 1.8, 1.90, 1.95, 1.99, 2.05, 2.20, 2.50, 3.00]
    stored_eq = {}
    for ds_name, pk, s_id in [('EQUILIBRIUM ONLY (N=1093)', pack, sol_ideal_eq),
                              ('EQUILIBRIUM + PATHAK 2021 (N=1095)', pack_p, sol_ideal_p)]:
        print(f"\n  Strictly nested profile scan [{ds_name}] (k=25 fixed W_inf, unconstrained lam<=50):")
        print(f"  {'W_inf':6s} | {'Type':4s} | {'chi2':7s} | {'w_c2':6s} | {'cp_c2':5s} | {'Mish':4s} | {'lam':5s} | {'W(0)':5s} | {'Pc(MPa)':7s} | {'Cp_max@Tmax':13s} | {'min_kbg':7s}")
        c_warm = None; th_prev = None; scan_c2 = {}
        for Wi in w_grid:
            ub_e = np.array([310.0, 50.0, 1.5, 1.0, min(1.995, Wi), 15.0])
            starts = []
            if th_prev is not None and Wi >= 1.7:
                sp = th_prev.copy(); sp[4] = min(sp[4], ub_e[4] - 1e-4); starts.append(sp.tolist())
            if Wi <= 1.5:
                starts.append(list(s_id.x[:4]) + [0.0, 0.01])
                starts.append(list(s_id.x[:4]) + [min(0.98*Wi, 1.99), 0.5])
            starts.append([225.0, 3.0, 0.12, 0.025, min(1.68, 0.9*Wi), 0.6])
            sol, c2, brk, _ = fit_model_converged('expW', pk, pows, starts, (lb_e, ub_e),
                                                  fixed_extra=np.array([Wi]), c_bg_warm=(s_id.x[4:] if Wi <= 1.5 else c_warm))
            if Wi >= 1.5: th_prev = sol.x[:6].copy(); c_warm = sol.x[6:].copy()
            th = sol.x[:6]; lam_v, W0, kw = th[1], th[4], th[5]
            Pc = -(P_scale / kw) * math.log((Wi - 2.0) / (Wi - W0)) if (Wi > 2.0 and W0 < 2.0) else float('nan')
            ev_m = eval_model_at('expW', sol.x, 6, pows, mT, mP, fixed_extra=np.array([Wi]))
            mish = float(np.sum(((ev_m['kappa'] - mK) / mS)**2)) / len(mT)
            Tp_g = np.linspace(218.0, 236.0, 181); Pp_g = np.full_like(Tp_g, 0.101325)
            ev_p = eval_model_at('expW', sol.x, 6, pows, Tp_g, Pp_g, fixed_extra=np.array([Wi]))
            ev_all_w = eval_model_at('expW', sol.x, 6, pows, pack['T'], pack['P'], fixed_extra=np.array([Wi]))
            cpm = ev_p['cp'] * M_H2O; im = int(np.argmax(cpm)); kbg = float(np.min(ev_p['kap_bg']) * 1e4)
            kbg_all = float(np.min(ev_all_w['kap_bg']) * 1e4)
            typ = 'LLCP' if Wi > 2.0 else 'SF'
            pcs = f"{Pc:7.1f}" if np.isfinite(Pc) else "   SF  "
            print(f"  {Wi:6.3f} | {typ:4s} | {c2:7.1f} | {brk['w']:6.1f} | {brk['cp']:5.1f} | {mish:4.2f} | {lam_v:5.2f} | {W0:5.3f} | {pcs} | {cpm[im]:6.1f}@{Tp_g[im]:5.1f}K | {kbg:5.2f} (all:{kbg_all:+.2f})")
            scan_c2[Wi] = c2
            if ds_name.startswith('EQUILIBRIUM ONLY') and 1.90 <= Wi <= 2.50:
                assert kbg > 0.0 and kbg_all > 0.0, f"Valley slice W_inf={Wi} lost positive background!"
            if ds_name.startswith('EQUILIBRIUM ONLY') and Wi in (1.95, 2.20, 2.50):
                stored_eq[Wi] = (sol.x.copy(), c2, Pc)
        if ds_name.startswith('EQUILIBRIUM ONLY'):
            assert scan_c2[0.001] <= comp_res['M1_ideal_SF_unconstr'][0] + 1e-3  # strict nesting!
            assert scan_c2[1.80] - scan_c2[2.20] > 25.0
            assert abs(scan_c2[1.99] - scan_c2[2.20]) < 2.0
            assert scan_c2[2.20] < sum(chi2_h14.values())
            # Print AIC/BIC summary vs best nested EoS (k=26 counting W_inf free)
            best_eq = scan_c2[2.20]; lnN = math.log(pack['N'])
            print(f"\n  Model comparison vs nested optimum (chi2={best_eq:.2f}, k=26 free W_inf; N={pack['N']}, ln N={lnN:.3f}):")
            for lbl in ['M2b_constW_SF_unconstr', 'M1_ideal_SF_unconstr', 'M2a_cluster_SF_unconstr',
                        'VH_cluster_SF_unconstr', 'M6b_weakcryst', 'M6a_spinodal', 'M2a_cluster_SF_constr', 'M1_ideal_SF_constr']:
                c2_m, _, k_m, _, _, _ = comp_res[lbl]
                dc2 = c2_m - best_eq; dk = k_m - 26
                print(f"    {lbl:24s}: Delta_chi2={dc2:+8.1f}, Delta_AIC={dc2+2*dk:+8.1f}, Delta_BIC={dc2+dk*lnN:+8.1f}")
        else:
            assert scan_c2[0.001] <= comp_res['M1_ideal_SF_unconstr'][1] + 1e-3
            dchi2_pathak = scan_c2[1.99] - scan_c2[2.50]
            print(f"  --> Pathak (2021) SF (W_inf<=1.99) vs LLCP (W_inf=2.50): Delta chi2 = +{dchi2_pathak:.1f} ({math.sqrt(dchi2_pathak):.2f} sigma)")
            assert dchi2_pathak > 64.0

    # Robustness checks: (a) Free cluster size N in [1, 80] + Pathak 2021, (b) Archer-Carter 2000 Cp
    print("\n  Robustness checks (converged, unconstrained lam<=50):")
    lb_c = np.array([120.0, 0.1, -0.5, -1.0, 0.0, 0.0001, 1.0])
    c_cl = {}
    for Wi in [1.99, 2.20, 2.50]:
        ub_c = np.array([310.0, 50.0, 1.5, 1.0, min(1.995, Wi), 15.0, 80.0])
        sol, c2, _, _ = fit_model_converged('cluster_expW', pack_p, pows,
            [[225.0, 2.8, 0.12, 0.025, min(1.75, 0.9*Wi), 0.5, 1.05]], (lb_c, ub_c), fixed_extra=np.array([Wi]))
        c_cl[Wi] = (c2, sol.x[6])
    print(f"    Free-N + Pathak: W_inf=1.99 (SF) chi2={c_cl[1.99][0]:.1f} (N={c_cl[1.99][1]:.2f}) vs W_inf=2.50 (LLCP) chi2={c_cl[2.50][0]:.1f} (Delta chi2=+{c_cl[1.99][0]-c_cl[2.50][0]:.1f})")
    assert c_cl[1.99][0] - c_cl[2.50][0] > 65.0

    ac_res = {}
    for lbl_ac, pk_ac in [('AC_eq', pack_ac), ('AC_pathak', pack_ac_p)]:
        ac_res[lbl_ac] = {}
        for Wi in [1.99, 2.20, 2.50]:
            ub_e = np.array([310.0, 50.0, 1.5, 1.0, min(1.995, Wi), 15.0])
            _, c2, _, _ = fit_model_converged('expW', pk_ac, pows,
                [[225.0, 3.0, 0.12, 0.025, min(1.75, 0.9*Wi), 0.5]], (lb_e, ub_e), fixed_extra=np.array([Wi]))
            ac_res[lbl_ac][Wi] = c2
    print(f"    Archer-Carter eq only: SF(1.99)={ac_res['AC_eq'][1.99]:.1f} vs LLCP(2.20)={ac_res['AC_eq'][2.20]:.1f} (Delta={ac_res['AC_eq'][1.99]-ac_res['AC_eq'][2.20]:+.1f})")
    print(f"    Archer-Carter +Pathak: SF(1.99)={ac_res['AC_pathak'][1.99]:.1f} vs LLCP(2.50)={ac_res['AC_pathak'][2.50]:.1f} (Delta=+{ac_res['AC_pathak'][1.99]-ac_res['AC_pathak'][2.50]:.1f})")
    assert abs(ac_res['AC_eq'][1.99] - ac_res['AC_eq'][2.20]) < 3.0 and (ac_res['AC_pathak'][1.99] - ac_res['AC_pathak'][2.50]) > 65.0

    # Exact Indistinguishability Map over all 1,093 equilibrium bulk points
    print("\n  Exact Indistinguishability Map (SF W_inf=1.95 vs LLCP W_inf=2.20 [162 MPa] & 2.50 [36 MPa]):")
    for Wi_cmp in [2.20, 2.50]:
        p1, c1, _ = stored_eq[1.95]; p2, c2, pc2 = stored_eq[Wi_cmp]
        print(f"    SF(1.95) vs LLCP(W_inf={Wi_cmp:.2f}, Pc={pc2:.1f} MPa) [Delta chi2={c1-c2:+.2f}]:")
        for prop in ['rho', 'kappa', 'alpha', 'cp', 'w']:
            s = pack['slices'][prop]; Tp_s = pack['T'][s]; Pp_s = pack['P'][s]; val = pack['val'][s]; sig = pack['sig'][s]
            v1 = eval_model_at('expW', p1, 6, pows, Tp_s, Pp_s, fixed_extra=np.array([1.95]))[prop]
            v2 = eval_model_at('expW', p2, 6, pows, Tp_s, Pp_s, fixed_extra=np.array([Wi_cmp]))[prop]
            diff = np.abs(v1 - v2)
            if prop == 'alpha':
                print(f"      {prop:6s}: RMS={np.sqrt(np.mean(diff**2))*1e4:.3f}e-4/K ({np.sqrt(np.mean((diff/sig)**2)):.2f}s), MAX={np.max(diff)*1e4:.3f}e-4/K ({np.max(diff/sig):.2f}s)")
            else:
                print(f"      {prop:6s}: RMS={np.sqrt(np.mean((diff/val)**2))*100:.3f}% ({np.sqrt(np.mean((diff/sig)**2)):.2f}s), MAX={np.max(diff/val)*100:.3f}% ({np.max(diff/sig):.2f}s)")
            assert np.max(diff / sig) < 1.6

    print("\n  Deep-supercooling & pressurized divergence probes (SF_195 vs LLCP_162 vs LLCP_36):")
    for lbl, T0, P0 in [("Ambient edge", 236.0, 0.1), ("Ambient mid-gap", 232.0, 0.1),
                        ("Ambient Widom", 228.9, 0.1), ("Ambient deep", 226.0, 0.1),
                        ("100 MPa 2026 win", 212.0, 100.0), ("200 MPa Tmin", 200.0, 200.0)]:
        evs = [eval_model_at('expW', stored_eq[w][0], 6, pows, np.array([T0]), np.array([P0]), fixed_extra=np.array([w])) for w in (1.95, 2.20, 2.50)]
        print(f"    {lbl:17s} ({T0:5.1f}K,{P0:5.1f}MPa): Cp=({evs[0]['cp'][0]*M_H2O:5.1f}, {evs[1]['cp'][0]*M_H2O:5.1f}, {evs[2]['cp'][0]*M_H2O:5.1f}) "
              f"kT=({evs[0]['kappa'][0]*1e4:4.1f}, {evs[1]['kappa'][0]*1e4:4.1f}, {evs[2]['kappa'][0]*1e4:4.1f})e-4 "
              f"Cv=({evs[0]['cv'][0]*M_H2O:4.1f}, {evs[1]['cv'][0]*M_H2O:4.1f}, {evs[2]['cv'][0]*M_H2O:4.1f})")

    # -------------------------------------------------------------------------
    # BLOCK 4: Pillar 3 — Empirical Pi_ex, Equilibrium MF + 3D Ising C_V Budgets
    # -------------------------------------------------------------------------
    print("\n=== BLOCK 4: PILLAR 3 — EMPIRICAL Pi_ex & EQUILIBRIUM MF + 3D ISING C_V BUDGETS ===")
    e01 = db['emp01']
    def make_spline(parts, sig_fracs, s_fac=1.2, round_dec=1, tol=0.08):
        T_all = np.concatenate([np.array(p)[:,0] for p in parts])
        v_all = np.concatenate([np.array(p)[:,1] for p in parts])
        s_all = np.concatenate([sf * np.array(p)[:,1] for p, sf in zip(parts, sig_fracs)])
        uT, uv, us = [], [], []
        for t in np.unique(np.round(T_all, round_dec)):
            m = np.abs(T_all - t) < tol
            w = 1.0 / s_all[m]**2
            uT.append(np.sum(w*T_all[m])/np.sum(w)); uv.append(np.sum(w*v_all[m])/np.sum(w)); us.append(1.0/math.sqrt(np.sum(w)))
        return UnivariateSpline(np.array(uT), np.array(uv), w=1.0/np.array(us), s=len(uT)*s_fac)

    spl_rho = make_spline([e01['hs'], e01['so0'], e01['gu0']], [0.0002, 0.0003, 0.0005], 1.2, 1, 0.08)
    spl_drho = spl_rho.derivative()
    spl_w   = make_spline([e01['ta'], e01['dg0']], [0.007, 0.0001], 1.2, 1, 0.06)
    spl_cp  = make_spline([e01['ang'], e01['osb']], [0.015, 0.001], 1.2, 1, 0.06)

    emp = {}
    for T in [242.0, 245.0, 250.0, 260.0, 273.15, 277.13]:
        rho = float(spl_rho(T)); alp = float(-spl_drho(T) / rho)
        cp = float(spl_cp(T)) * M_H2O; w = float(spl_w(T)); Vm = M_H2O / rho
        kT_Pa = 1.0 / (rho * w**2) + T * (alp**2) / (rho * (cp / M_H2O))
        cv = cp - T * Vm * (alp**2) / kT_Pa
        emp[T] = (rho, Vm, alp, kT_Pa * 1e6, cp, cv)
    print(f"  Direct empirical 0.1 MPa Cv: {emp[277.13][5]:.2f} (277K) -> {emp[242.0][5]:.2f} J/(mol K) (242K) while Cp rises {emp[277.13][4]:.2f} -> {emp[242.0][4]:.2f}")
    rho0, Vm0, alp0, kT0, cp0, _ = emp[277.13]
    for T in [242.0, 245.0]:
        rho, Vm, alp, kT, cp, _ = emp[T]
        dH11 = cp/T - cp0/277.13; dH22 = (Vm*kT - Vm0*kT0)*1e-6; dH12 = (-Vm*alp) - (-Vm0*alp0)
        Pi_d = (dH11 * dH22) / (dH12**2)
        dCp = cp - 66.0; dkT = kT - 3.5e-4; dalp = alp - 2.0e-4
        Pi_bg = (dCp * dkT * 1e-6) / (T * Vm * dalp**2)
        m1 = dalp / dkT; m2 = dCp / (T * Vm * dalp * 1e6)
        print(f"  T={T:.0f}K: Pi_Delta(TMD)={Pi_d:.3f}; Pi_ex(HDL bg)={Pi_bg:.3f} (m1={m1:.2f}, m2={m2:.2f} MPa/K)")
        assert 0.85 < Pi_bg < 1.10

    def dCv_MF_ceil(T_K, rho_kgm3, kT_bg_1e4, m_phi, gamV_bg):
        return T_K * (M_H2O / rho_kgm3) * (kT_bg_1e4 * 1e-10) * (((m_phi - gamV_bg) * 1e6)**2)
    print("\n  Equilibrium MF/SF Schur-complement C_V ceiling at (208 K, 100 MPa, rho=1030 kg/m^3):")
    for kT_b, m_p, gv in [(3.0, -2.0, 0.6), (3.5, -2.5, 0.8), (4.0, -3.5, 1.0), (4.5, -5.0, 1.2)]:
        dcv = dCv_MF_ceil(208.0, 1030.0, kT_b, m_p, gv)
        print(f"    kT_bg={kT_b:.1f}e-4, m={m_p:.1f}, gamV={gv:.1f} -> dCv_MF_ceil={dcv:5.2f} J/(mol K) (Cv_ceil[bg=62]={62+dcv:6.2f})")

    rho_n_100 = (1030.0 / M_H2O) * NA * 1e-30
    print("\n  Field-mixing-invariant 3D Ising two-scale-factor C_V budget at (208 K, 100 MPa):")
    for xi0 in [0.80, 1.00, 1.15, 1.30, 1.50]:
        A_Cv = Rm * Q_PLUS / (ALPHA_I * rho_n_100 * (xi0**3))
        v2 = A_Cv * ((2.0 / 208.0)**(-ALPHA_I)); v05 = A_Cv * ((0.5 / 208.0)**(-ALPHA_I))
        jump = v05 - A_Cv * ((10.0 / 208.0)**(-ALPHA_I))
        print(f"    xi_0={xi0:.2f} A: A_Cv={A_Cv:5.2f} -> dCv(2K)={v2:6.2f}, dCv(0.5K)={v05:6.2f}, Jump(10K->0.5K)={jump:+5.2f} J/(mol K)")

    for nm, Tc_m, rho_m, ap, a_a, k_a in [("Holten2012 M150", 224.23, 948.77, 0.09000, 0.22924, 0.37704),
                                          ("Holten2012 M400", 213.89, 949.87, 0.10898, 0.11624, 0.43280)]:
        A_h2 = a_a * k_a * L0_I * S0_I * (1.0 - ALPHA_I)
        A_T = A_h2 * ((1.0 / ap)**(2.0 - ALPHA_I))
        rn = (rho_m / M_H2O) * NA * 1e-30
        xi0_imp = (Q_PLUS / (ALPHA_I * rn * A_T))**(1.0 / 3.0)
        t_023 = 0.23 / Tc_m; r_023 = t_023 / ap
        c1 = (k_a / a_a) * (r_023**(-GAMMA_I)); c2 = A_h2 * (r_023**(-ALPHA_I))
        dcv_rlm = Rm * (1.0 + t_023) * (c1 * c2) / (ap**2 * c1 + c2)
        print(f"    {nm}: implied xi_0 = {xi0_imp:.3f} A, dCv_RLM(dT=0.23K) = {dcv_rlm:.1f} J/(mol K)")
        if 'M400' in nm: assert abs(xi0_imp - 1.183) < 0.01 and abs(dcv_rlm - 57.0) < 0.5

    rho_n_229 = (965.0 / M_H2O) * NA * 1e-30
    neff_4A = rho_n_229 * (4.0**3) / Q_C
    neff_45A = rho_n_229 * (4.5**3) / Q_C
    print(f"  Widom-line 3D Ising bridge (229 K, 0.1 MPa): N_eff^Ising = {1.0/Q_C:.3f} * rho_n * xi^3 -> xi=4.0 A: {neff_4A:.2f}, xi=4.5 A: {neff_45A:.2f}")

    print(f"\nALL VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t0:.1f}s")

if __name__ == "__main__":
    main()
