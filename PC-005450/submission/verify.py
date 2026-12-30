#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-005450:
Quenched full-RSB marginal complexity and algorithmic threshold comparison
in random nonlinear least-squares (RNLS) landscapes.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runtime target: < 180 seconds.
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar, root


# =============================================================================
# 1. Hierarchical k-RSB Matrix Algebra (n -> 0 limit)
# =============================================================================

def krsb_to_eigs(ad, a_off, xs):
    k = len(xs)
    eigs = np.empty(k + 1)
    eigs[k] = ad - a_off[k]
    if k > 0:
        increments = xs * np.diff(a_off)
        eigs[:k] = eigs[k] + np.cumsum(increments[::-1])[::-1]
    return eigs


def eigs_to_krsb(a0, eigs, xs):
    k = len(xs)
    a_off = np.empty(k + 1)
    a_off[0] = a0
    if k > 0:
        a_off[1:] = a0 + np.cumsum((eigs[:-1] - eigs[1:]) / xs)
    ad = a_off[k] + eigs[k]
    return ad, a_off


def krsb_prod_from_eigs(a0, ea, b0, eb, xs):
    c0 = a0 * eb[0] + b0 * ea[0]
    return eigs_to_krsb(c0, ea * eb, xs)


def krsb_inv_from_eigs(a0, ea):
    return -a0 / (ea[0] ** 2), 1.0 / ea


def krsb_logdet_and_dL_deigs(a0, ea, xs):
    k = len(xs)
    inv_ea = 1.0 / ea
    dL_da0 = inv_ea[0]
    dL_dea = np.zeros(k + 1)
    dL_dea[0] = -a0 * (inv_ea[0] ** 2)
    dL_dea[k] = inv_ea[k]
    if k > 0:
        logr = np.log(ea[:-1] * inv_ea[1:])
        L = a0 * inv_ea[0] + np.log(ea[k]) + np.sum(logr / xs)
        dL_dxs_exp = -logr / (xs ** 2)
        dL_dea[:-1] += inv_ea[:-1] / xs
        dL_dea[1:] -= inv_ea[1:] / xs
    else:
        L = a0 * inv_ea[0] + np.log(ea[0])
        dL_dxs_exp = np.empty(0)
    return L, dL_da0, dL_dea, dL_dxs_exp


# =============================================================================
# 2. RSB-Independent Marginality Parameters, Annealed, RS, and k-RSB Evaluators
# =============================================================================

def marg_params(e, alpha, f1, f2):
    """RSB-independent marginal spectrum parameters (m, lam_m, D_m)."""
    if alpha > 1.0:
        m_hi = 1.0 / (f1 * (np.sqrt(alpha) - 1.0)) * (1.0 - 1e-13)
    else:
        m_hi = max(1e6, 5.0 / np.sqrt(max(2.0 * e * f2, 1e-30)))
    m_lo = min(1e-12, 0.01 / (np.sqrt(2.0 * e * f2) + f1 + 1.0))
    m = brentq(
        lambda m_: 1.0 / (m_ * m_) - alpha * (f1 * f1) / ((1.0 + f1 * m_) ** 2) - 2.0 * e * f2,
        m_lo, m_hi, xtol=1e-14, rtol=1e-14,
    )
    lam = -1.0 / m + alpha * f1 / (1.0 + f1 * m) - 2.0 * e * f2 * m
    Dm = -lam * m - e * (m * m) * f2 - np.log(m) + alpha * np.log(1.0 + f1 * m)
    return m, lam, Dm


def solve_annealed_marginal(e, alpha, f, fp, fpp):
    """Annealed (n=1) marginal complexity (Kent-Dobias arXiv:2606.28298, Sec. 3.3)."""
    f1_0, f1_1, f1_2 = f(1.0), fp(1.0), fpp(1.0)
    m, lam, Dm = marg_params(e, alpha, f1_1, f1_2)
    M_val = alpha * f1_0 / (2.0 * e)
    coeff_pd = 2.0 * e * (f1_1 + f1_2 - (f1_1 * f1_1) / f1_0)
    rhs_pd = lam - 2.0 * e * f1_1 / f1_0
    pd = rhs_pd / coeff_pd
    l = 1.0 / (2.0 * e * f1_1)
    td = pd * pd - l
    a = 1.0 - f1_1 * pd
    b = (M_val - a * a) / f1_0
    bt = b + f1_1 * td + f1_2 * pd * pd
    K = bt * e - lam * pd + 0.5 * np.log(l) - 0.5 * alpha * np.log(M_val)
    return Dm + K


def solve_most_squares_marginal(E_neg, alpha, f, fp, fpp):
    """Most-squares (H = -1/2 sum V_k^2, E < 0, f(0)=0) marginal complexity (Kent-Dobias arXiv:2407.02082, Sec. IV C)."""
    e_abs = -E_neg
    f1_0, f1_1, f1_2 = f(1.0), fp(1.0), fpp(1.0)
    # Sign reversal H -> -H flips Wishart term to negative (-f1 Z^T Z), so spectral edge for local MAXIMA:
    # For local maxima of -H = +1/2 sum V_k^2, we want upper edge of +f1 Z^T Z + sqrt(2*e_abs*f2) W = mu_m:
    # z_max(m) = 1/m + alpha*f1/(1 - f1*m) + 2*e_abs*f2*m for m in (0, 1/f1)!
    # Stationary point: -1/m^2 + alpha*f1^2/(1 - f1*m)^2 + 2*e_abs*f2 = 0.
    m = brentq(
        lambda m_: -1.0 / (m_ * m_) + alpha * (f1_1 * f1_1) / ((1.0 - f1_1 * m_) ** 2) + 2.0 * e_abs * f1_2,
        1e-12, 1.0 / f1_1 - 1e-12, xtol=1e-14, rtol=1e-14,
    )
    mu_m = 1.0 / m + alpha * f1_1 / (1.0 - f1_1 * m) + 2.0 * e_abs * f1_2 * m
    # Under H -> -H (e -> -e, lam -> -mu, m -> -m):
    Dm = mu_m * m - e_abs * (m * m) * f1_2 - np.log(m) + alpha * np.log(1.0 - f1_1 * m)
    M_val = alpha * f1_0 / (2.0 * e_abs)
    # Same linear equation for pd with lam_eff = -mu_m (or pd -> -pd, mu_m -> +mu_m):
    # At f(0)=0, RS == annealed!
    coeff_pd = 2.0 * e_abs * (f1_1 + f1_2 - (f1_1 * f1_1) / f1_0)
    rhs_pd = mu_m - 2.0 * e_abs * f1_1 / f1_0
    pd = rhs_pd / coeff_pd
    l = 1.0 / (2.0 * e_abs * f1_1)
    td = pd * pd - l
    a = 1.0 - f1_1 * pd
    b = (M_val - a * a) / f1_0
    bt = b + f1_1 * td + f1_2 * pd * pd
    K = bt * e_abs - mu_m * pd + 0.5 * np.log(l) - 0.5 * alpha * np.log(M_val)
    return Dm + K, mu_m


def solve_RS_c0_zero(e, alpha, f, fp, fpp):
    """RS quenched marginal complexity when f'(0)=0 (c0=p0=t0=0)."""
    f0_0, f1_0, f1_1, f1_2 = f(0.0), f(1.0), fp(1.0), fpp(1.0)
    m, lam, Dm = marg_params(e, alpha, f1_1, f1_2)
    ft1 = f1_0 - f0_0

    def eq_pd(pd):
        a = 1.0 - f1_1 * pd
        disc = ft1 * ft1 + 4.0 * (2.0 * e / alpha) * f0_0 * (a * a)
        Meig = (ft1 + np.sqrt(disc)) / (4.0 * e / alpha)
        b = (Meig - a * a) / ft1
        Udd = a * (Meig - f0_0 * b) / (Meig * Meig)
        return -lam + 2.0 * e * f1_1 * pd + alpha * f1_1 * Udd + 2.0 * e * f1_2 * pd

    bd = max(100.0, 20.0 * m + 20.0 / max(e, 1e-12))
    flo, fhi = eq_pd(-bd), eq_pd(bd)
    if flo * fhi > 0:
        pts = np.concatenate([-np.geomspace(1e-3, bd, 40)[::-1], [0.0], np.geomspace(1e-3, bd, 40)])
        vals = np.array([eq_pd(p_) for p_ in pts])
        idx = np.where(vals[:-1] * vals[1:] <= 0)[0]
        if len(idx) == 0:
            return None
        pd = brentq(eq_pd, pts[idx[0]], pts[idx[0] + 1], xtol=1e-14, rtol=1e-14)
    else:
        pd = brentq(eq_pd, -bd, bd, xtol=1e-14, rtol=1e-14)

    a = 1.0 - f1_1 * pd
    Meig = (ft1 + np.sqrt(ft1 * ft1 + 4.0 * (2.0 * e / alpha) * f0_0 * (a * a))) / (4.0 * e / alpha)
    b = (Meig - a * a) / ft1
    l = 1.0 / (2.0 * e * f1_1)
    td = pd * pd - l
    bt = b + f1_1 * td + f1_2 * (pd * pd)
    K = bt * e - lam * pd + 0.5 * np.log(l) - 0.5 * alpha * (np.log(Meig) + f0_0 * b / Meig)
    return {
        "Sigma": Dm + K, "K": K, "Dm": Dm, "m": m, "lam": lam,
        "pd": pd, "td": td, "bt": bt, "Meig": Meig, "a": a, "b": b, "l": l,
    }


def rs_replicon_c0_zero(rs, alpha, f, fp, fpp):
    """3x3 local replicon Schur complement at c=0 for RS saddle when f'(0)=0."""
    f0, fpp0 = f(0.0), fpp(0.0)
    if fpp0 == 0.0:
        return 0.0
    pd, td, l = rs["pd"], rs["td"], rs["l"]
    Meig, a, b = rs["Meig"], rs["a"], rs["b"]
    w0 = f0 * (a * a) / (Meig * Meig)
    u0 = -f0 * a * b / (Meig * Meig)
    v0 = -f0 * (b * b) / (Meig * Meig)
    l2 = l * l
    H = np.array([
        [-td * td / l2 - alpha * fpp0 * v0, 2.0 * pd * td / l2 + 2.0 * alpha * fpp0 * u0, -pd * pd / l2 + alpha * fpp0 * w0],
        [2.0 * pd * td / l2 + 2.0 * alpha * fpp0 * u0, -2.0 * (pd * pd + td) / l2 + 2.0 * alpha * fpp0 * w0, 2.0 * pd / l2],
        [-pd * pd / l2 + alpha * fpp0 * w0, 2.0 * pd / l2, -1.0 / l2],
    ])
    return float(H[0, 0] - H[0, 1:] @ np.linalg.solve(H[1:, 1:], H[1:, 0]))


def eval_krsb(p_mat, xs, alpha, f, fp, fpp, fppp, e, lam, c0_free=False):
    """Evaluate k-RSB variational functional K, analytic dK/dxs, and matrix saddle residuals."""
    k = len(xs)
    bt, pd, td = p_mat[0], p_mat[1], p_mat[2]
    if c0_free:
        c_off = p_mat[3:4 + k]
        p_off = p_mat[4 + k:5 + 2 * k]
        t_off = p_mat[5 + 2 * k:6 + 3 * k]
    else:
        c_off = np.concatenate([[0.0], p_mat[3:3 + k]])
        p_off = np.concatenate([[0.0], p_mat[3 + k:3 + 2 * k]])
        t_off = np.concatenate([[0.0], p_mat[3 + 2 * k:3 + 3 * k]])

    if np.any(c_off <= -0.99) or np.any(c_off >= 0.9999999):
        return np.nan, np.full(k, np.nan), np.full_like(p_mat, 1e6)

    cd = 1.0
    fc_d, fc_o = f(cd), f(c_off)
    fpc_d, fpc_o = fp(cd), fp(c_off)
    fppc_d, fppc_o = fpp(cd), fpp(c_off)

    apd, apo = 1.0 - fpc_d * pd, -fpc_o * p_off
    btd = bt - fpc_d * td - fppc_d * (pd * pd)
    bto = -fpc_o * t_off - fppc_o * (p_off * p_off)

    ec = krsb_to_eigs(cd, c_off, xs)
    ep = krsb_to_eigs(pd, p_off, xs)
    et = krsb_to_eigs(td, t_off, xs)
    ef = krsb_to_eigs(fc_d, fc_o, xs)
    eap = krsb_to_eigs(apd, apo, xs)
    ebt = krsb_to_eigs(btd, bto, xs)

    el = ep * ep - ec * et
    l0 = 2.0 * p_off[0] * ep[0] - (c_off[0] * et[0] + t_off[0] * ec[0])
    em = eap * eap + ef * ebt
    m0 = 2.0 * apo[0] * eap[0] + fc_o[0] * ebt[0] + bto[0] * ef[0]

    if np.any(el <= 0.0) or np.any(em <= 0.0):
        return np.nan, np.full(k, np.nan), np.full_like(p_mat, 1e6)

    LL, dLL_dl0, dLL_del, dLL_dxs_exp = krsb_logdet_and_dL_deigs(l0, el, xs)
    LM, dLM_dm0, dLM_dem, dLM_dxs_exp = krsb_logdet_and_dL_deigs(m0, em, xs)
    K = bt * e - lam * pd + 0.5 * LL - 0.5 * alpha * LM

    if k > 0:
        dc, dp, dt = np.diff(c_off), np.diff(p_off), np.diff(t_off)
        df, dap, dbt = np.diff(fc_o), np.diff(apo), np.diff(bto)
        s_Lp = np.cumsum(dLL_del[:-1] * (2.0 * ep[:-1])) + dLL_dl0 * (2.0 * p_off[0])
        s_Lc = np.cumsum(dLL_del[:-1] * (-et[:-1])) + dLL_dl0 * (-t_off[0])
        s_Lt = np.cumsum(dLL_del[:-1] * (-ec[:-1])) + dLL_dl0 * (-c_off[0])
        dLL_dxs = dLL_dxs_exp + s_Lp * dp + s_Lc * dc + s_Lt * dt
        s_Map = np.cumsum(dLM_dem[:-1] * (2.0 * eap[:-1])) + dLM_dm0 * (2.0 * apo[0])
        s_Mf = np.cumsum(dLM_dem[:-1] * ebt[:-1]) + dLM_dm0 * bto[0]
        s_Mbt = np.cumsum(dLM_dem[:-1] * ef[:-1]) + dLM_dm0 * fc_o[0]
        dLM_dxs = dLM_dxs_exp + s_Map * dap + s_Mf * df + s_Mbt * dbt
        dK_dxs = 0.5 * dLL_dxs - 0.5 * alpha * dLM_dxs
    else:
        dK_dxs = np.empty(0)

    linv0, elinv = krsb_inv_from_eigs(l0, el)
    minv0, eminv = krsb_inv_from_eigs(m0, em)
    wd, wo = krsb_prod_from_eigs(minv0, eminv, fc_o[0], ef, xs)
    ud, uo = krsb_prod_from_eigs(minv0, eminv, apo[0], eap, xs)
    vd, vo = krsb_prod_from_eigs(minv0, eminv, bto[0], ebt, xs)
    licd, lico = krsb_prod_from_eigs(linv0, elinv, c_off[0], ec, xs)
    lipd, lipo = krsb_prod_from_eigs(linv0, elinv, p_off[0], ep, xs)
    litd, lito = krsb_prod_from_eigs(linv0, elinv, t_off[0], et, xs)

    eq_bt = e - 0.5 * alpha * wd
    eq_td = -licd + alpha * fpc_d * wd
    eq_pd = -lam + lipd + alpha * fpc_d * ud + alpha * fppc_d * wd * pd

    sl = slice(0, k + 1) if c0_free else slice(1, k + 1)
    c_s, p_s, t_s = c_off[sl], p_off[sl], t_off[sl]
    fpc_s, fppc_s, fpppc_s = fpc_o[sl], fppc_o[sl], fppp(c_s)
    eq_t = -lico[sl] + alpha * fpc_s * wo[sl]
    eq_p = lipo[sl] + alpha * fpc_s * uo[sl] + alpha * fppc_s * wo[sl] * p_s
    eq_c = (
        -lito[sl] + 2.0 * alpha * fppc_s * p_s * uo[sl]
        - alpha * fpc_s * vo[sl]
        + alpha * wo[sl] * (fppc_s * t_s + fpppc_s * (p_s * p_s))
    )
    res = np.concatenate([[eq_bt, eq_pd, eq_td], eq_c, eq_p, eq_t])
    return K, dK_dxs, res


# =============================================================================
# 3. Continuous Full-RSB ODE Solver (c0 = 0 and general c0 > 0)
# =============================================================================

def local_H_and_S(c, p, t, ec, ep, et, ef, ea, eb, W, U, V, alpha, fp, fpp, fppp, fpppp):
    gL = ep * ep - ec * et
    gM = ea * ea + ef * eb
    SL = np.array([
        [-et * et, 2.0 * ep * et, -ep * ep],
        [2.0 * ep * et, -2.0 * (ep * ep + ec * et), 2.0 * ec * ep],
        [-ep * ep, 2.0 * ec * ep, -ec * ec],
    ]) / (gL * gL)
    SM = np.array([
        [eb * eb, 2.0 * ea * eb, -ea * ea],
        [2.0 * ea * eb, 2.0 * (ea * ea - ef * eb), 2.0 * ef * ea],
        [-ea * ea, 2.0 * ef * ea, ef * ef],
    ]) / (gM * gM)
    f1, f2, f3, f4 = fp(c), fpp(c), fppp(c), fpppp(c)
    J = np.array([
        [f1, 0.0, 0.0],
        [-f2 * p, -f1, 0.0],
        [-f2 * t - f3 * p * p, -2.0 * f2 * p, -f1],
    ])
    RM = np.array([
        [-V * f2 + 2.0 * U * f3 * p + W * (f3 * t + f4 * p * p), 2.0 * U * f2 + 2.0 * W * f3 * p, W * f2],
        [2.0 * U * f2 + 2.0 * W * f3 * p, 2.0 * W * f2, 0.0],
        [W * f2, 0.0, 0.0],
    ])
    return SL + alpha * (J.T @ SM @ J + RM), SL, SM, J, gL, gM


def frsb_rhs(c, y, alpha, fp, fpp, fppp, fpppp):
    p, t, ec, ep, et, ef, ea, eb, W, U, V = y[:11]
    H, SL, SM, J, gL, gM = local_H_and_S(c, p, t, ec, ep, et, ef, ea, eb, W, U, V, alpha, fp, fpp, fppp, fpppp)
    pt = -np.linalg.solve(H[1:, 1:], H[1:, 0])
    v = np.array([1.0, pt[0], pt[1]])
    z_p = J @ v
    q_p = SM @ z_p
    dV, dU, dW = -q_p[0], -0.5 * q_p[1], -q_p[2]

    def phi_eval(c_, p_, t_, ec_, ep_, et_, ef_, ea_, eb_, W_, U_, V_):
        H_ = local_H_and_S(c_, p_, t_, ec_, ep_, et_, ef_, ea_, eb_, W_, U_, V_, alpha, fp, fpp, fppp, fpppp)[0]
        return v @ (H_ @ v)

    eps = 1e-20
    N_val = np.imag(phi_eval(
        c + 1j * eps, p + 1j * eps * v[1], t + 1j * eps * v[2],
        ec, ep, et, ef, ea, eb,
        W + 1j * eps * dW, U + 1j * eps * dU, V + 1j * eps * dV
    )) / eps
    D_val = np.imag(phi_eval(
        c, p, t,
        ec + 1j * eps * v[0], ep + 1j * eps * v[1], et + 1j * eps * v[2],
        ef + 1j * eps * z_p[0], ea + 1j * eps * z_p[1], eb + 1j * eps * z_p[2],
        W, U, V
    )) / eps
    x_c = N_val / D_val
    d_intL = (2.0 * ep * v[1] - et - ec * v[2]) / gL
    d_intM = (2.0 * ea * z_p[1] + eb * z_p[0] + ef * z_p[2]) / gM
    dy = np.array([
        v[1], v[2],
        -x_c * v[0], -x_c * v[1], -x_c * v[2],
        -x_c * z_p[0], -x_c * z_p[1], -x_c * z_p[2],
        dW, dU, dV, d_intL, d_intM,
    ])
    return dy, x_c


def solve_frsb_c0_zero(e_val, alpha, f, fp, fpp, fppp, fpppp, p_init, rtol=1e-12, atol=1e-13, ode_method="DOP853"):
    m, lam, Dm = marg_params(e_val, alpha, fp(1.0), fpp(1.0))
    f0_val, f1_val, fp1, fpp1 = f(0.0), f(1.0), fp(1.0), fpp(1.0)

    def shoot(params):
        ec0, ep0, et0, ef0, ea0, eb0, cmax = params
        if cmax <= 1e-10 or cmax >= 0.965 or ec0 <= 0.0 or ef0 <= 0.0:
            return np.full(7, 1e3)
        gL0, gM0 = ep0 * ep0 - ec0 * et0, ea0 * ea0 + ef0 * eb0
        if gL0 <= 1e-14 or gM0 <= 1e-14:
            return np.full(7, 1e3)
        W0 = f0_val * ea0 * ea0 / (gM0 * gM0)
        U0 = -f0_val * ea0 * eb0 / (gM0 * gM0)
        V0 = -f0_val * eb0 * eb0 / (gM0 * gM0)
        H0 = local_H_and_S(0.0, 0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, alpha, fp, fpp, fppp, fpppp)[0]
        r0 = H0[0, 0] - H0[0, 1:] @ np.linalg.solve(H0[1:, 1:], H0[1:, 0])
        y0 = np.array([0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, 0.0, 0.0])
        sol = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                        (0.0, cmax), y0, method=ode_method, rtol=rtol, atol=atol)
        if not sol.success or not np.all(np.isfinite(sol.y[:, -1])):
            return np.full(7, 1e3)
        pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = sol.y[:, -1]
        pd_, td_ = pf + epf, tf + etf
        gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
        if gLf <= 1e-14 or gMf <= 1e-14:
            return np.full(7, 1e3)
        Wd, Ud = Wf + eff / gMf, Uf + eaf / gMf
        lic_d = alpha * fp(cmax) * Wf + ecf / gLf
        lip_d = -alpha * fp(cmax) * Uf - alpha * fpp(cmax) * pf * Wf + epf / gLf
        return np.array([
            r0, ecf - (1.0 - cmax), eff - (f1_val - f(cmax)),
            eaf - (1.0 - fp1 * pd_ + fp(cmax) * pf),
            e_val - 0.5 * alpha * Wd,
            -lic_d + alpha * fp1 * Wd,
            -lam + lip_d + alpha * fp1 * Ud + alpha * fpp1 * Wd * pd_,
        ])

    sol_r = root(shoot, p_init, method="hybr", tol=1e-11 if rtol >= 1e-10 else 1e-12)
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-7, f"FRSB ODE shoot failed: err={err}"
    ec0, ep0, et0, ef0, ea0, eb0, cmax = sol_r.x
    gM0 = ea0 * ea0 + ef0 * eb0
    y0 = np.array([0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0,
                   f0_val * ea0 * ea0 / (gM0 * gM0), -f0_val * ea0 * eb0 / (gM0 * gM0),
                   -f0_val * eb0 * eb0 / (gM0 * gM0), 0.0, 0.0])
    traj = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                     (0.0, cmax), y0, method=ode_method, rtol=rtol, atol=atol, dense_output=True)
    pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = traj.y[:, -1]
    pd_, td_ = pf + epf, tf + etf
    bt_ = ebf + fp1 * td_ + fpp1 * (pd_ * pd_) - fp(cmax) * tf - fpp(cmax) * (pf * pf)
    gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
    Sigma = Dm + bt_ * e_val - lam * pd_ + 0.5 * (np.log(gLf) + intL) - 0.5 * alpha * (f0_val * eb0 / gM0 + np.log(gMf) + intM)
    cs_e = np.linspace(0.0, cmax, 50)
    ys_e = traj.sol(cs_e)
    xs_e = np.array([frsb_rhs(cs_e[i], ys_e[:, i], alpha, fp, fpp, fppp, fpppp)[1] for i in range(50)])
    Hpsi = -1.0 / (m * m) + alpha * (fp(cs_e) ** 2) / ((1.0 + fp1 * m) ** 2) + alpha * ys_e[8] * fpp(cs_e)
    return {
        "Sigma": float(Sigma), "x0": float(xs_e[0]), "xmax": float(xs_e[-1]),
        "mono_x": bool(np.all(np.diff(xs_e) >= -1e-9)), "cmax": float(cmax),
        "pmax": float(pf), "tmax": float(tf), "bt": float(bt_), "pd": float(pd_), "td": float(td_),
        "max_Hpsi": float(np.max(Hpsi)), "err": err, "params": sol_r.x.copy(), "traj": traj,
    }


def solve_frsb_general_c0(e_val, alpha, f, fp, fpp, fppp, fpppp, p_init):
    m, lam, Dm = marg_params(e_val, alpha, fp(1.0), fpp(1.0))
    f1_val, fp1, fpp1 = f(1.0), fp(1.0), fpp(1.0)

    def lvl0(c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0):
        gL0, gM0 = ep0 * ep0 - ec0 * et0, ea0 * ea0 + ef0 * eb0
        fc0, fpc0, fppc0 = f(c0), fp(c0), fpp(c0)
        a0, b0 = -fpc0 * p0, -fpc0 * t0 - fppc0 * p0 * p0
        l0 = 2.0 * p0 * ep0 - (c0 * et0 + t0 * ec0)
        m0 = 2.0 * a0 * ea0 + fc0 * eb0 + b0 * ef0
        linv0, minv0 = -l0 / (gL0 * gL0), -m0 / (gM0 * gM0)
        return (gL0, gM0, l0, m0,
                minv0 * ef0 + fc0 / gM0, minv0 * ea0 + a0 / gM0, minv0 * eb0 + b0 / gM0,
                linv0 * ec0 + c0 / gL0, linv0 * ep0 + p0 / gL0, linv0 * et0 + t0 / gL0)

    def shoot(params):
        c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0, cmax = params
        if cmax <= c0 + 1e-9 or cmax >= 0.9999999 or ec0 <= 0 or ef0 <= 0:
            return np.full(10, 1e3)
        gL0, gM0, l0, m0, W0, U0, V0, lic0, lip0, lit0 = lvl0(c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0)
        if gL0 <= 1e-14 or gM0 <= 1e-14:
            return np.full(10, 1e3)
        fpc0, fppc0, fpppc0 = fp(c0), fpp(c0), fppp(c0)
        eq_t0 = -lic0 + alpha * fpc0 * W0
        eq_p0 = lip0 + alpha * fpc0 * U0 + alpha * fppc0 * W0 * p0
        eq_c0 = -lit0 + 2.0 * alpha * fppc0 * p0 * U0 - alpha * fpc0 * V0 + alpha * W0 * (fppc0 * t0 + fpppc0 * p0 * p0)
        H0 = local_H_and_S(c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, alpha, fp, fpp, fppp, fpppp)[0]
        r0 = H0[0, 0] - H0[0, 1:] @ np.linalg.solve(H0[1:, 1:], H0[1:, 0])
        y0 = np.array([p0, t0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, 0.0, 0.0])
        sol = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                        (c0, cmax), y0, method="DOP853", rtol=1e-12, atol=1e-13)
        if not sol.success or not np.all(np.isfinite(sol.y[:, -1])):
            return np.full(10, 1e3)
        pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = sol.y[:, -1]
        pd_, td_ = pf + epf, tf + etf
        gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
        if gLf <= 1e-14 or gMf <= 1e-14:
            return np.full(10, 1e3)
        Wd, Ud = Wf + eff / gMf, Uf + eaf / gMf
        lic_d = alpha * fp(cmax) * Wf + ecf / gLf
        lip_d = -alpha * fp(cmax) * Uf - alpha * fpp(cmax) * pf * Wf + epf / gLf
        return np.array([
            eq_t0, eq_p0, eq_c0, r0, ecf - (1.0 - cmax), eff - (f1_val - f(cmax)),
            eaf - (1.0 - fp1 * pd_ + fp(cmax) * pf), e_val - 0.5 * alpha * Wd,
            -lic_d + alpha * fp1 * Wd, -lam + lip_d + alpha * fp1 * Ud + alpha * fpp1 * Wd * pd_,
        ])

    sol_r = root(shoot, p_init, method="hybr", tol=1e-13)
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-10, f"General-c0 FRSB shoot failed: err={err}"
    c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0, cmax = sol_r.x
    gL0, gM0, l0, m0, W0, U0, V0, _, _, _ = lvl0(c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0)
    y0 = np.array([p0, t0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, 0.0, 0.0])
    traj = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                     (c0, cmax), y0, method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True)
    pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = traj.y[:, -1]
    pd_, td_ = pf + epf, tf + etf
    bt_ = ebf + fp1 * td_ + fpp1 * (pd_ * pd_) - fp(cmax) * tf - fpp(cmax) * (pf * pf)
    gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
    Sigma = Dm + bt_ * e_val - lam * pd_ + 0.5 * (l0 / gL0 + np.log(gLf) + intL) - 0.5 * alpha * (m0 / gM0 + np.log(gMf) + intM)
    cs_e = np.linspace(c0, cmax, 50)
    ys_e = traj.sol(cs_e)
    xs_e = np.array([frsb_rhs(cs_e[i], ys_e[:, i], alpha, fp, fpp, fppp, fpppp)[1] for i in range(50)])
    Hpsi = -1.0 / (m * m) + alpha * (fp(cs_e) ** 2) / ((1.0 + fp1 * m) ** 2) + alpha * ys_e[8] * fpp(cs_e)
    return {
        "Sigma": float(Sigma), "c0": float(c0), "cmax": float(cmax),
        "x0": float(xs_e[0]), "xmax": float(xs_e[-1]),
        "mono_x": bool(np.all(np.diff(xs_e) >= -1e-9)),
        "pmax": float(pf), "tmax": float(tf), "bt": float(bt_), "pd": float(pd_), "td": float(td_),
        "max_Hpsi": float(np.max(Hpsi)), "err": err, "params": sol_r.x.copy(), "traj": traj,
    }


def solve_RS_zero_plus(alpha, f0, f1_0, f1_1, f1_2, fpp0):
    """Exact e -> 0+ analytical scaling limit of RS marginal complexity and AT replicon (alpha < 1)."""
    ft1 = f1_0 - f0
    lam_t = -2.0 * np.sqrt(2.0 * (1.0 - alpha) * f1_2)
    m_t = np.sqrt((1.0 - alpha) / (2.0 * f1_2))
    Dm_c = 1.5 * (1.0 - alpha) - (1.0 - alpha) * np.log(m_t) + alpha * np.log(f1_1)

    def eq_pd_t(pd_t):
        a_t = -f1_1 * pd_t
        M_t = (ft1 + np.sqrt(ft1 * ft1 + (8.0 / alpha) * f0 * a_t * a_t)) / (4.0 / alpha)
        b_t = (M_t - a_t * a_t) / ft1
        U_t = a_t * (M_t - f0 * b_t) / (M_t * M_t)
        return -lam_t + 2.0 * (f1_1 + f1_2) * pd_t + alpha * f1_1 * U_t

    pts = -np.geomspace(1e-4, 1e6, 300)[::-1]
    vals = np.array([eq_pd_t(p_) for p_ in pts])
    idx = np.where(vals[:-1] * vals[1:] <= 0)[0]
    if len(idx) == 0:
        return None
    pd_t = brentq(eq_pd_t, pts[idx[0]], pts[idx[0] + 1], xtol=1e-14)
    a_t = -f1_1 * pd_t
    M_t = (ft1 + np.sqrt(ft1 * ft1 + (8.0 / alpha) * f0 * a_t * a_t)) / (4.0 / alpha)
    b_t = (M_t - a_t * a_t) / ft1
    l_t = 1.0 / (2.0 * f1_1)
    td_t = pd_t * pd_t - l_t
    bt_t = b_t + f1_1 * td_t + f1_2 * pd_t * pd_t
    K_c = bt_t - lam_t * pd_t + 0.5 * np.log(l_t) - 0.5 * alpha * (np.log(M_t) + f0 * b_t / M_t)
    schur = 0.0
    if fpp0 > 0.0:
        w0 = f0 * a_t * a_t / (M_t * M_t); u0 = -f0 * a_t * b_t / (M_t * M_t); v0 = -f0 * b_t * b_t / (M_t * M_t)
        l2 = l_t * l_t
        H = np.array([
            [-td_t * td_t / l2 - alpha * fpp0 * v0, 2.0 * pd_t * td_t / l2 + 2.0 * alpha * fpp0 * u0, -pd_t * pd_t / l2 + alpha * fpp0 * w0],
            [2.0 * pd_t * td_t / l2 + 2.0 * alpha * fpp0 * u0, -2.0 * (pd_t * pd_t + td_t) / l2 + 2.0 * alpha * fpp0 * w0, 2.0 * pd_t / l2],
            [-pd_t * pd_t / l2 + alpha * fpp0 * w0, 2.0 * pd_t / l2, -1.0 / l2],
        ])
        schur = float(H[0, 0] - H[0, 1:] @ np.linalg.solve(H[1:, 1:], H[1:, 0]))
    return {"Sigma": float(Dm_c + K_c), "schur": schur, "pd_t": pd_t, "td_t": td_t, "a_t": a_t, "b_t": b_t, "Dm_c": Dm_c, "lam_t": lam_t}


def solve_FRSB_zero_plus_quad(alpha, f0, p_init=None):
    """Exact e -> 0+ scaling limit of continuous FRSB marginal complexity for f(q) = f0 + 0.5*q^2 (alpha < 1)."""
    f = lambda q: f0 + 0.5 * q * q; fp = lambda q: q; fpp = lambda q: 1.0 + 0.0 * q; z = lambda q: 0.0 * q
    rs = solve_RS_zero_plus(alpha, f0, f0 + 0.5, 1.0, 1.0, 1.0)
    lam_t, Dm_c = rs["lam_t"], rs["Dm_c"]
    if p_init is None:
        p_init = np.array([1.0, rs["pd_t"], rs["td_t"], 0.5, rs["a_t"], rs["b_t"], 0.02])

    def shoot(params):
        ec0, ep0, et0, ef0, ea0, eb0, cmax = params
        if cmax <= 1e-10 or cmax >= 0.999999 or ec0 <= 0 or ef0 <= 0:
            return np.full(7, 1e3)
        gL0, gM0 = ep0 * ep0 - ec0 * et0, ea0 * ea0 + ef0 * eb0
        if gL0 <= 1e-14 or gM0 <= 1e-14:
            return np.full(7, 1e3)
        W0, U0, V0 = f0 * ea0 * ea0 / (gM0 * gM0), -f0 * ea0 * eb0 / (gM0 * gM0), -f0 * eb0 * eb0 / (gM0 * gM0)
        H0 = local_H_and_S(0.0, 0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, alpha, fp, fpp, z, z)[0]
        r0 = H0[0, 0] - H0[0, 1:] @ np.linalg.solve(H0[1:, 1:], H0[1:, 0])
        y0 = np.array([0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0, W0, U0, V0, 0.0, 0.0])
        sol = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, z, z)[0],
                        (0.0, cmax), y0, method="DOP853", rtol=1e-12, atol=1e-13)
        pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = sol.y[:, -1]
        pd_, td_ = pf + epf, tf + etf
        gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
        Wd, Ud = Wf + eff / gMf, Uf + eaf / gMf
        lic_d = alpha * fp(cmax) * Wf + ecf / gLf
        lip_d = -alpha * fp(cmax) * Uf - alpha * fpp(cmax) * pf * Wf + epf / gLf
        return np.array([
            r0, ecf - (1.0 - cmax), eff - (f(1.0) - f(cmax)),
            eaf - (-fp(1.0) * pd_ + fp(cmax) * pf),
            1.0 - 0.5 * alpha * Wd, -lic_d + alpha * fp(1.0) * Wd,
            -lam_t + lip_d + alpha * fp(1.0) * Ud + alpha * fpp(1.0) * Wd * pd_,
        ])

    sol_r = root(shoot, p_init, method="hybr", tol=1e-13)
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-10
    ec0, ep0, et0, ef0, ea0, eb0, cmax = sol_r.x
    gM0 = ea0 * ea0 + ef0 * eb0
    y0 = np.array([0.0, 0.0, ec0, ep0, et0, ef0, ea0, eb0,
                   f0 * ea0 * ea0 / (gM0 * gM0), -f0 * ea0 * eb0 / (gM0 * gM0),
                   -f0 * eb0 * eb0 / (gM0 * gM0), 0.0, 0.0])
    traj = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, z, z)[0],
                     (0.0, cmax), y0, method="DOP853", rtol=1e-13, atol=1e-14)
    pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = traj.y[:, -1]
    pd_, td_ = pf + epf, tf + etf
    bt_ = ebf + fp(1.0) * td_ + fpp(1.0) * pd_ * pd_ - fp(cmax) * tf - fpp(cmax) * pf * pf
    gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
    Sigma = Dm_c + bt_ - lam_t * pd_ + 0.5 * (np.log(gLf) + intL) - 0.5 * alpha * (f0 * eb0 / gM0 + np.log(gMf) + intM)
    _, xmax = frsb_rhs(cmax, traj.y[:, -1], alpha, fp, fpp, z, z)
    return {"Sigma": float(Sigma), "Sigma_RS": rs["Sigma"], "cmax": float(cmax), "xmax": float(xmax), "err": err, "params": sol_r.x.copy()}


# =============================================================================
# 4. Montanari-Subag Rigorous Bounds & Equilibrium T->0 Ground-State Solvers
# =============================================================================

def z_star(alpha, a, b):
    if a <= 0.0:
        return 0.0 if alpha <= 1.0 else -b * (np.sqrt(alpha) - 1.0) ** 2
    m_hi = 1.0 / (b * (np.sqrt(alpha) - 1.0)) * (1.0 - 1e-13) if (alpha > 1.0 and b > 0.0) else max(1e7, 2.0 / a)
    m_lo = min(1e-13, 0.1 / (a + b + 1.0))
    m = 1.0 / a if b <= 0.0 else brentq(lambda m_: 1.0 / (m_ * m_) - alpha * (b * b) / ((1.0 + b * m_) ** 2) - a * a, m_lo, m_hi, xtol=1e-14, rtol=1e-14)
    return -(-1.0 / m + alpha * b / (1.0 + b * m) - a * a * m)


def ms_q_rs(f, fp, fpp):
    if fp(0.0) == 0.0:
        return 0.0
    g = lambda q: q * (fp(q) ** 2 + f(q) * fpp(q)) - f(q) * fp(q)
    return 1.0 if g(1.0) <= 0.0 else brentq(g, 1e-14, 1.0, xtol=1e-14)


def ms_e_alg(alpha, f, fp, fpp):
    q_rs = ms_q_rs(f, fp, fpp)
    if q_rs >= 1.0:
        return 0.5 * alpha * (max(0.0, np.sqrt(f(1.0)) - np.sqrt(fp(1.0) / alpha)) ** 2)
    v0 = np.sqrt(f(q_rs)) - np.sqrt(q_rs * fp(q_rs) / alpha)
    if v0 <= 0.0:
        return 0.0
    e0 = 0.5 * alpha * (v0 ** 2)
    hit = lambda q, y: y[0]
    hit.terminal = True; hit.direction = -1
    rhs = lambda q, y: [0.0] if y[0] <= 0.0 else [-0.5 * z_star(alpha, np.sqrt(2.0 * y[0] * fpp(q)), fp(q))]
    sol = solve_ivp(rhs, (q_rs, 1.0), [e0], method="DOP853", events=hit, rtol=1e-12, atol=1e-14)
    return 0.0 if len(sol.t_events[0]) > 0 else float(max(0.0, sol.y[0, -1]))


def ms_alpha_alg(f, fp, fpp):
    lo, hi = 1e-8, 1.0
    if ms_e_alg(hi, f, fp, fpp) <= 0.0:
        return hi
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if ms_e_alg(mid, f, fp, fpp) > 1e-14:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def ms_alpha_lb(f, fp):
    f0, f1 = f(0.0), f(1.0); df1 = f1 - f0
    rs = np.concatenate([np.linspace(1e-6, 0.99, 1500), 1.0 - np.logspace(-2, -9, 300)])
    fr = f(rs); ratio = (fr - f0) / df1
    log1r = 0.5 * np.log(1.0 - rs * rs); log1f = 0.5 * np.log(1.0 - ratio * ratio)
    lin = f0 / df1 - f0 / (f1 + fr - 2.0 * f0)

    def psi_max(a):
        return float(np.max(log1r - a * log1f + a * lin))

    lo, hi = 1e-8, 1.0 - 1e-9
    if psi_max(hi) <= 1e-13:
        return 1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if psi_max(mid) > 1e-13:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def spherical_gs_pure_p(p):
    if p <= 2.0:
        return np.sqrt(p)
    res = minimize_scalar(lambda z: (z + p) * np.log(1.0 + z) / z, bounds=(1e-12, 1e4), method="bounded")
    return float(np.sqrt(res.fun))


def eq_ode_rhs(q, y, alpha, fp, fpp, fppp):
    Lam, R, E, iL, iR = y[:5]
    f1, f2, f3 = fp(q), fpp(q), fppp(q)
    yq = (1.5 * alpha * f1 * f2 / (R * R) + E * f3) / (1.0 / (Lam ** 3) - alpha * (f1 ** 3) / (R ** 3))
    return np.array([-yq, -yq * f1, 0.5 * alpha * f1 / (R * R), 1.0 / Lam, f1 / R, 1.0 / (Lam * Lam)]), yq


def solve_eq_pure_frsb(alpha, f, fp, fpp, fppp):
    f0, fp1 = f(0.0), fp(1.0); fpp0 = fpp(0.0)

    def res(R0):
        Lam0 = R0 / np.sqrt(alpha * f0 * fpp0)
        E0 = 0.5 * alpha * f0 / (R0 * R0)
        sol = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                        (0.0, 1.0), [Lam0, R0, E0, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
        return sol.y[1, -1] - (1.0 + fp1 * sol.y[0, -1])

    R0_s = brentq(res, 0.5, 20.0, xtol=1e-14)
    Lam0 = R0_s / np.sqrt(alpha * f0 * fpp0); E0 = 0.5 * alpha * f0 / (R0_s * R0_s)
    sol = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                    (0.0, 1.0), [Lam0, R0_s, E0, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
    Lam1, R1, E1, iL, iR, _ = sol.y[:, -1]
    e_gs = -0.5 * iL + 0.5 * alpha * (f0 / R0_s + iR)
    assert abs(e_gs - E1) < 1e-12
    return float(e_gs), float(Lam1)


def solve_eq_gapped_frsb_1rsb(alpha, f, fp, fpp, fppp, seed):
    q0 = ms_q_rs(f, fp, fpp)
    f1_v, fp1, fpp1 = f(1.0), fp(1.0), fpp(1.0)

    def shoot(params):
        R0, qm, mv, bh = params
        if R0 <= 1e-6 or qm <= q0 + 1e-6 or qm >= 0.99999 or mv <= 1e-6 or bh <= 1e-6:
            return np.full(4, 1e3)
        Lam0 = R0 / np.sqrt(alpha * (fp(q0) ** 2 + fpp(q0) * f(q0)))
        E0 = 0.5 * alpha * f(q0) / (R0 * R0)
        sol = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                        (q0, qm), [Lam0, R0, E0, q0 / Lam0, f(q0) / R0, q0 / (Lam0 * Lam0)],
                        method="DOP853", rtol=1e-13, atol=1e-14)
        Lq, Rq, Eq, iL, iR, iL2 = sol.y[:, -1]; Rd = 1.0 + fp1 * mv
        return np.array([
            Lq - (mv + bh * (1.0 - qm)), Rq - (Rd + bh * (f1_v - f(qm))),
            -0.5 * ((1.0 / bh) * (1.0 / Lq - 1.0 / mv) - iL2) + 0.5 * alpha * fp1 * ((1.0 / bh) * (1.0 / Rq - 1.0 / Rd) - 2.0 * Eq / alpha),
            -0.5 * (-np.log(Lq / mv) / (bh * bh) + (1.0 - qm) * (1.0 / (bh * Lq) - iL2)) + 0.5 * alpha * (-np.log(Rq / Rd) / (bh * bh) + (f1_v - f(qm)) * (1.0 / (bh * Rq) - 2.0 * Eq / alpha)),
        ])

    sol_g = root(shoot, seed, method="hybr", tol=1e-13)
    err = float(np.max(np.abs(sol_g.fun)))
    assert err < 1e-11
    R0, qm, mv, bh = sol_g.x
    Lam0 = R0 / np.sqrt(alpha * (fp(q0) ** 2 + fpp(q0) * f(q0)))
    E0 = 0.5 * alpha * f(q0) / (R0 * R0)
    tr = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                   (q0, qm), [Lam0, R0, E0, q0 / Lam0, f(q0) / R0, q0 / (Lam0 * Lam0)],
                   method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True)
    Lq, Rq, Eq, iL, iR, iL2 = tr.y[:, -1]; Rd = 1.0 + fp1 * mv
    e_gs = -0.5 * (np.log(Lq / mv) / bh + iL) + 0.5 * alpha * (np.log(Rq / Rd) / bh + iR)
    qs = np.linspace(q0, qm, 50); ys = tr.sol(qs)
    yqs = np.array([eq_ode_rhs(qs[i], ys[:, i], alpha, fp, fpp, fppp)[1] for i in range(50)])
    assert np.all(np.diff(yqs) >= -1e-8) and bh >= yqs[-1] - 1e-8, "Non-monotonic equilibrium y(q)!"
    Hpsi = -1.0 / (mv * mv) + alpha * fp1 * fp1 / (Rd * Rd) + 2.0 * e_gs * fpp1
    return {"e_gs": float(e_gs), "q0": float(q0), "q_max": float(qm), "x_max_kr": float(yqs[-1] / bh),
            "y0_kr": float(yqs[0] / bh), "H_psi_dd": float(Hpsi), "err": err}


def solve_eq_1rsb_unsat(alpha, f, fp, fpp, seed):
    f0, f1_v, fp1, fpp1 = f(0.0), f(1.0), fp(1.0), fpp(1.0)
    def grad(p2):
        mv, bh = p2
        if mv <= 1e-12 or bh <= 1e-12:
            return np.full(2, 1e3)
        Lam0 = mv + bh; Rd = 1.0 + fp1 * mv; R0 = Rd + bh * (f1_v - f0)
        g1 = -0.5 * (1.0 / bh) * (1.0 / Lam0 - 1.0 / mv) + 0.5 * alpha * fp1 * ((1.0 / bh) * (1.0 / R0 - 1.0 / Rd) - f0 / (R0 * R0))
        g2 = -0.5 * (-np.log(Lam0 / mv) / (bh * bh) + 1.0 / (bh * Lam0)) + 0.5 * alpha * (-np.log(R0 / Rd) / (bh * bh) + (f1_v - f0) * (1.0 / (bh * R0) - f0 / (R0 * R0)))
        return np.array([g1, g2])
    sol = root(grad, seed, method="hybr", tol=1e-14)
    assert np.max(np.abs(sol.fun)) < 1e-12
    mv, bh = sol.x; Rd = 1.0 + fp1 * mv; R0 = Rd + bh * (f1_v - f0)
    e_gs = -0.5 * np.log((mv + bh) / mv) / bh + 0.5 * alpha * (f0 / R0 + np.log(R0 / Rd) / bh)
    Hpsi = -1.0 / (mv * mv) + alpha * fp1 * fp1 / (Rd * Rd) + 2.0 * e_gs * fpp1
    return float(e_gs), float(Hpsi)


def solve_eq_1frsb_unsat(alpha, f, fp, fpp, fppp, seed):
    """Exact T->0 discontinuous 1-FRSB equilibrium ground state (jump 0->q1 at y0, continuous band [q1, 1])."""
    f0_v = f(0.0); fp1 = fp(1.0)
    def shoot(u):
        q1, ly0, lL1, lR1 = u
        if q1 <= 1e-6 or q1 >= 0.999999:
            return np.full(4, 1e3)
        y0, L1, R1 = np.exp(ly0), np.exp(lL1), np.exp(lR1)
        df1 = f(q1) - f0_v; L0 = L1 + y0 * q1; R0 = R1 + y0 * df1
        E1 = 0.5 * alpha * (f0_v / (R0 * R0) + df1 / (R0 * R1))
        eq1 = (q1 / (L0 * L1) - 2.0 * E1 * fp(q1)) * L0 * L1
        eq2 = (1.0 / (L1 * L1) - alpha * (fp(q1) ** 2) / (R1 * R1) - 2.0 * E1 * fpp(q1)) * L1 * L1
        eq3 = ((-0.5 * (-np.log(L0 / L1) / (y0 * y0) + q1 / (y0 * L0))
                + 0.5 * alpha * (-f0_v * df1 / (R0 * R0) - np.log(R0 / R1) / (y0 * y0) + df1 / (y0 * R0))) * (y0 * y0))
        sol = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                        (q1, 1.0), [L1, R1, E1, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
        if not sol.success or not np.all(np.isfinite(sol.y[:, -1])):
            return np.full(4, 1e3)
        L_end, R_end = sol.y[0, -1], sol.y[1, -1]
        return np.array([eq1, eq2, eq3, (R_end - (1.0 + fp1 * L_end)) / R_end])

    sol_r = root(shoot, [seed[0], np.log(seed[1]), np.log(seed[2]), np.log(seed[3])], method="hybr", tol=1e-14)
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-12, f"1-FRSB eq shoot failed: err={err}"
    q1, ly0, lL1, lR1 = sol_r.x
    y0, L1, R1 = np.exp(ly0), np.exp(lL1), np.exp(lR1)
    df1 = f(q1) - f0_v; L0 = L1 + y0 * q1; R0 = R1 + y0 * df1
    E1 = 0.5 * alpha * (f0_v / (R0 * R0) + df1 / (R0 * R1))
    tr = solve_ivp(lambda q, y: eq_ode_rhs(q, y, alpha, fp, fpp, fppp)[0],
                   (q1, 1.0), [L1, R1, E1, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True)
    L_end, R_end, E_end, iL, iR, _ = tr.y[:, -1]
    e_gs = -0.5 * (np.log(L0 / L1) / y0 + iL) + 0.5 * alpha * (f0_v / R0 + np.log(R0 / R1) / y0 + iR)
    qs = np.linspace(q1, 1.0, 40); ys = tr.sol(qs)
    yqs = np.array([eq_ode_rhs(qs[i], ys[:, i], alpha, fp, fpp, fppp)[1] for i in range(40)])
    assert abs(e_gs - E_end) < 1e-12 and np.all(np.diff(yqs) >= -1e-8) and yqs[0] >= y0 - 1e-8
    return {"e_gs": float(e_gs), "q1": float(q1), "y0": float(y0), "y1p": float(yqs[0]), "y_end": float(yqs[-1]),
            "L1": float(L1), "R1": float(R1), "L_end": float(L_end), "R_end": float(R_end), "err": err}


def solve_alpha_sat_1frsb(f, fp, fpp, fppp, seed):
    """Exact e->0+ discontinuous 1-FRSB SAT/UNSAT threshold alpha_SAT^1FRSB."""
    f0_v = f(0.0); fp1 = fp(1.0)
    def shoot(u):
        al, q1, ly0, lR1 = u
        if al <= 0.1 or al >= 0.99999 or q1 <= 0.01 or q1 >= 0.99999:
            return np.full(4, 1e3)
        L1 = 1.0; y0 = np.exp(ly0); R1 = np.exp(lR1)
        df1 = f(q1) - f0_v; L0 = L1 + y0 * q1; R0 = R1 + y0 * df1
        E1 = 0.5 * al * (f0_v / (R0 * R0) + df1 / (R0 * R1))
        eq1 = (q1 / (L0 * L1) - 2.0 * E1 * fp(q1)) * L0 * L1
        eq2 = (1.0 / (L1 * L1) - al * (fp(q1) ** 2) / (R1 * R1) - 2.0 * E1 * fpp(q1)) * L1 * L1
        eq3 = ((-0.5 * (-np.log(L0 / L1) / (y0 * y0) + q1 / (y0 * L0))
                + 0.5 * al * (-f0_v * df1 / (R0 * R0) - np.log(R0 / R1) / (y0 * y0) + df1 / (y0 * R0))) * (y0 * y0))
        sol = solve_ivp(lambda q, y: eq_ode_rhs(q, y, al, fp, fpp, fppp)[0],
                        (q1, 1.0), [L1, R1, E1, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14)
        L_end, R_end = sol.y[0, -1], sol.y[1, -1]
        return np.array([eq1, eq2, eq3, (R_end - fp1 * L_end) / R_end])

    sol_r = root(shoot, [seed[0], seed[1], np.log(seed[2]), np.log(seed[3])], method="hybr", tol=1e-14)
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-12
    al, q1, ly0, lR1 = sol_r.x; y0, R1 = np.exp(ly0), np.exp(lR1)
    df1 = f(q1) - f0_v; L0 = 1.0 + y0 * q1; R0 = R1 + y0 * df1
    E1 = 0.5 * al * (f0_v / (R0 * R0) + df1 / (R0 * R1))
    tr = solve_ivp(lambda q, y: eq_ode_rhs(q, y, al, fp, fpp, fppp)[0],
                   (q1, 1.0), [1.0, R1, E1, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True)
    _, _, _, iL, iR, _ = tr.y[:, -1]
    e_chk = -0.5 * (np.log(L0) / y0 + iL) + 0.5 * al * (f0_v / R0 + np.log(R0 / R1) / y0 + iR)
    qs = np.linspace(q1, 1.0, 40); ys = tr.sol(qs)
    yqs = np.array([eq_ode_rhs(qs[i], ys[:, i], al, fp, fpp, fppp)[1] for i in range(40)])
    assert abs(e_chk) < 1e-13 and np.all(np.diff(yqs) >= -1e-8) and yqs[0] >= y0 - 1e-8
    return {"alpha_1FRSB": float(al), "q1": float(q1), "y0_rel": float(y0 / yqs[-1]),
            "y1p_rel": float(yqs[0] / yqs[-1]), "e_check": float(e_chk), "err": err}


def solve_1rsb_opt_marginal(ev, alpha, f, fp, fpp, fppp, pm_seed, x0_seed):
    """Exact pure 1RSB marginal saddle (c0=0, jump to c1>0 at optimal x0 with dK/dx0=0) and local replicon schur1."""
    z = lambda q: 0.0 * q
    _, lam, Dm = marg_params(ev, alpha, fp(1.0), fpp(1.0))
    def solve_pm(x0_, p0_):
        sol = root(lambda p_: eval_krsb(p_, np.array([x0_]), alpha, f, fp, fpp, fppp, ev, lam, False)[2],
                   p0_, method="hybr", tol=1e-14)
        K, dK, r6 = eval_krsb(sol.x, np.array([x0_]), alpha, f, fp, fpp, fppp, ev, lam, False)
        return sol.x, K, dK[0], float(np.max(np.abs(r6)))
    st = [pm_seed.copy()]
    def dK_fn(x0_):
        px, _, dK0, err = solve_pm(x0_, st[0])
        if err < 1e-6:
            st[0] = px.copy()
        return dK0
    x_c = x0_seed; v_c = dK_fn(x_c)
    if v_c < 0.0:
        x_lo = x_c
        while True:
            x_hi = min(0.9999, x_c + 0.015)
            if dK_fn(x_hi) >= 0.0 or x_hi >= 0.9999:
                break
            x_lo = x_hi; x_c = x_hi
    else:
        x_hi = x_c
        while True:
            x_lo = max(0.50, x_c - 0.015)
            if dK_fn(x_lo) <= 0.0 or x_lo <= 0.50:
                break
            x_hi = x_lo; x_c = x_lo
    x0_s = brentq(dK_fn, x_lo, x_hi, xtol=1e-14, rtol=1e-14)
    px, K, _, err = solve_pm(x0_s, st[0])
    assert err < 1e-10
    bt, pd, td, c1, p1, t1 = px
    ec = krsb_to_eigs(1.0, np.array([0.0, c1]), np.array([x0_s]))
    ep = krsb_to_eigs(pd, np.array([0.0, p1]), np.array([x0_s]))
    et = krsb_to_eigs(td, np.array([0.0, t1]), np.array([x0_s]))
    ef = krsb_to_eigs(f(1.0), np.array([f(0.0), f(c1)]), np.array([x0_s]))
    ea = krsb_to_eigs(1.0 - fp(1.0) * pd, np.array([0.0, -fp(c1) * p1]), np.array([x0_s]))
    eb = krsb_to_eigs(bt - fp(1.0) * td - fpp(1.0) * pd * pd, np.array([0.0, -fp(c1) * t1 - fpp(c1) * p1 * p1]), np.array([x0_s]))
    em = ea * ea + ef * eb; m0 = f(0.0) * eb[0]; minv0, eminv = krsb_inv_from_eigs(m0, em)
    _, wo = krsb_prod_from_eigs(minv0, eminv, f(0.0), ef, np.array([x0_s]))
    _, uo = krsb_prod_from_eigs(minv0, eminv, 0.0, ea, np.array([x0_s]))
    _, vo = krsb_prod_from_eigs(minv0, eminv, 0.0, eb, np.array([x0_s]))
    H1 = local_H_and_S(c1, p1, t1, ec[1], ep[1], et[1], ef[1], ea[1], eb[1], wo[1], uo[1], vo[1], alpha, fp, fpp, fppp, z)[0]
    sch1 = float(H1[0, 0] - H1[0, 1:] @ np.linalg.solve(H1[1:, 1:], H1[1:, 0]))
    return {"Sigma": float(Dm + K), "x0": float(x0_s), "pm": px, "c1": float(c1), "p1": float(p1), "t1": float(t1),
            "schur1": sch1, "eigs1": [ec[1], ep[1], et[1], ef[1], ea[1], eb[1]], "err": err}


def solve_1frsb_marginal_ode(e_val, alpha, f, fp, fpp, fppp, fpppp, p_init):
    """Exact 11-variable continuous discontinuous 1-FRSB marginal complexity ODE (jump 0->c1 at x0 + continuous [c1, cmax])."""
    m, lam, Dm = marg_params(e_val, alpha, fp(1.0), fpp(1.0))
    f0_v, f1_v, fp1, fpp1 = f(0.0), f(1.0), fp(1.0), fpp(1.0)
    def lvl1(x0, c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1):
        fc1, fpc1, fppc1 = f(c1), fp(c1), fpp(c1)
        df1 = fc1 - f0_v; a1 = -fpc1 * p1; b1 = -fpc1 * t1 - fppc1 * p1 * p1
        ec0 = ec1 + x0 * c1; ep0 = ep1 + x0 * p1; et0 = et1 + x0 * t1
        ef0 = ef1 + x0 * df1; ea0 = ea1 + x0 * a1; eb0 = eb1 + x0 * b1
        gL1 = ep1 * ep1 - ec1 * et1; gL0 = ep0 * ep0 - ec0 * et0
        gM1 = ea1 * ea1 + ef1 * eb1; gM0 = ea0 * ea0 + ef0 * eb0
        if gL0 <= 1e-14 or gL1 <= 1e-14 or gM0 <= 1e-14 or gM1 <= 1e-14:
            return None
        minv0 = -f0_v * eb0 / (gM0 * gM0)
        lic1 = (ec0 / gL0 - ec1 / gL1) / x0; lip1 = (ep0 / gL0 - ep1 / gL1) / x0; lit1 = (et0 / gL0 - et1 / gL1) / x0
        W0 = minv0 * ef0 + f0_v / gM0; U0 = minv0 * ea0; V0 = minv0 * eb0
        W1 = W0 + (ef0 / gM0 - ef1 / gM1) / x0; U1 = U0 + (ea0 / gM0 - ea1 / gM1) / x0; V1 = V0 + (eb0 / gM0 - eb1 / gM1) / x0
        dgL0 = 2.0 * ep0 * p1 - et0 * c1 - ec0 * t1; dgM0 = 2.0 * ea0 * a1 + eb0 * df1 + ef0 * b1
        dLL_dx0 = -np.log(gL0 / gL1) / (x0 * x0) + dgL0 / (x0 * gL0)
        dLM_dx0 = f0_v * b1 / gM0 - f0_v * eb0 * dgM0 / (gM0 * gM0) - np.log(gM0 / gM1) / (x0 * x0) + dgM0 / (x0 * gM0)
        return gL0, gL1, gM0, gM1, eb0, W1, U1, V1, lic1, lip1, lit1, 0.5 * dLL_dx0 - 0.5 * alpha * dLM_dx0

    def shoot(params):
        x0, c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1, cmax = params
        if x0 <= 1e-4 or x0 >= 0.9999 or c1 <= 1e-4 or cmax <= c1 + 1e-9 or cmax >= 0.999:
            return np.full(11, 1e3)
        st1 = lvl1(x0, c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1)
        if st1 is None:
            return np.full(11, 1e3)
        gL0, gL1, gM0, gM1, eb0, W1, U1, V1, lic1, lip1, lit1, dK_dx0 = st1
        fpc1, fppc1, fpppc1 = fp(c1), fpp(c1), fppp(c1)
        eq_t1 = -lic1 + alpha * fpc1 * W1
        eq_p1 = lip1 + alpha * fpc1 * U1 + alpha * fppc1 * W1 * p1
        eq_c1 = -lit1 + 2.0 * alpha * fppc1 * p1 * U1 - alpha * fpc1 * V1 + alpha * W1 * (fppc1 * t1 + fpppc1 * p1 * p1)
        H1 = local_H_and_S(c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1, W1, U1, V1, alpha, fp, fpp, fppp, fpppp)[0]
        r1 = H1[0, 0] - H1[0, 1:] @ np.linalg.solve(H1[1:, 1:], H1[1:, 0])
        y0_ode = np.array([p1, t1, ec1, ep1, et1, ef1, ea1, eb1, W1, U1, V1, 0.0, 0.0])
        sol = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                        (c1, cmax), y0_ode, method="DOP853", rtol=1e-12, atol=1e-13)
        if not sol.success or not np.all(np.isfinite(sol.y[:, -1])):
            return np.full(11, 1e3)
        pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = sol.y[:, -1]
        pd_, td_ = pf + epf, tf + etf
        gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
        if gLf <= 1e-14 or gMf <= 1e-14:
            return np.full(11, 1e3)
        Wd, Ud = Wf + eff / gMf, Uf + eaf / gMf
        lic_d = alpha * fp(cmax) * Wf + ecf / gLf
        lip_d = -alpha * fp(cmax) * Uf - alpha * fpp(cmax) * pf * Wf + epf / gLf
        return np.array([
            dK_dx0, eq_t1, eq_p1, eq_c1, r1,
            ecf - (1.0 - cmax), eff - (f1_v - f(cmax)),
            eaf - (1.0 - fp1 * pd_ + fp(cmax) * pf),
            e_val - 0.5 * alpha * Wd, -lic_d + alpha * fp1 * Wd,
            -lam + lip_d + alpha * fp1 * Ud + alpha * fpp1 * Wd * pd_,
        ])

    sol_r = root(shoot, p_init, method="hybr", tol=1e-14, options={"factor": 10.0, "maxfev": 600})
    err = float(np.max(np.abs(sol_r.fun)))
    assert err < 1e-7, f"1-FRSB marginal ODE shoot failed: err={err}"
    x0, c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1, cmax = sol_r.x
    gL0, gL1, gM0, gM1, eb0, W1, U1, V1, _, _, _, _ = lvl1(x0, c1, p1, t1, ec1, ep1, et1, ef1, ea1, eb1)
    y0_ode = np.array([p1, t1, ec1, ep1, et1, ef1, ea1, eb1, W1, U1, V1, 0.0, 0.0])
    traj = solve_ivp(lambda c_, y_: frsb_rhs(c_, y_, alpha, fp, fpp, fppp, fpppp)[0],
                     (c1, cmax), y0_ode, method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True)
    pf, tf, ecf, epf, etf, eff, eaf, ebf, Wf, Uf, Vf, intL, intM = traj.y[:, -1]
    pd_, td_ = pf + epf, tf + etf
    bt_ = ebf + fp1 * td_ + fpp1 * (pd_ * pd_) - fp(cmax) * tf - fpp(cmax) * (pf * pf)
    gLf, gMf = epf * epf - ecf * etf, eaf * eaf + eff * ebf
    LL = np.log(gL0 / gL1) / x0 + np.log(gLf) + intL
    LM = f0_v * eb0 / gM0 + np.log(gM0 / gM1) / x0 + np.log(gMf) + intM
    Sigma = Dm + bt_ * e_val - lam * pd_ + 0.5 * LL - 0.5 * alpha * LM
    cs_e = np.linspace(c1, cmax, 40); ys_e = traj.sol(cs_e)
    xs_e = np.array([frsb_rhs(cs_e[i], ys_e[:, i], alpha, fp, fpp, fppp, fpppp)[1] for i in range(40)])
    Hpsi = -1.0 / (m * m) + alpha * (fp(cs_e) ** 2) / ((1.0 + fp1 * m) ** 2) + alpha * ys_e[8] * fpp(cs_e)
    return {"Sigma": float(Sigma), "x0": float(x0), "c1": float(c1), "cmax": float(cmax),
            "x1p": float(xs_e[0]), "xmax": float(xs_e[-1]),
            "mono_x": bool(np.all(np.diff(xs_e) >= -1e-9)) and (xs_e[0] >= x0 - 1e-9),
            "max_Hpsi": float(np.max(Hpsi)), "p1": float(p1), "pmax": float(pf),
            "bt": float(bt_), "pd": float(pd_), "td": float(td_), "err": err, "params": sol_r.x.copy(), "traj": traj}


def exact_a_1rsb_pure_p(f0, p):
    def da(r):
        A = np.log(1.0 + r) / r; dA = (r / (1.0 + r) - np.log(1.0 + r)) / (r * r)
        B = f0 / (p + r) + np.log(1.0 + r / p) / r; dB = -f0 / ((p + r) ** 2) + (r / (p + r) - np.log(1.0 + r / p)) / (r * r)
        return dA * B - A * dB
    r_s = brentq(da, 1e-4, 1e4, xtol=1e-14, rtol=1e-14)
    a_s = (np.log(1.0 + r_s) / r_s) / (f0 / (p + r_s) + np.log(1.0 + r_s / p) / r_s)
    return float(a_s), float(r_s)


# =============================================================================
# 5. Main Verification Suite
# =============================================================================

def main():
    t_start = time.time()
    z = lambda q: 0.0 * q
    print("=============================================================================")
    print("VERIFICATION SUITE FOR PC-005450: QUENCHED FULL-RSB MARGINAL COMPLEXITY")
    print("=============================================================================\n")

    # -------------------------------------------------------------------------
    # CHECK 1: Published Benchmarks (Kent-Dobias 2606.28298, 2407.02082; Urbani 2208.11730)
    # -------------------------------------------------------------------------
    print("[1] Published Benchmarks:")
    fKD = lambda q: q ** 2 + q ** 3; fpKD = lambda q: 2.0 * q + 3.0 * q ** 2; fppKD = lambda q: 2.0 + 6.0 * q
    e_min_ann = brentq(lambda e: solve_annealed_marginal(e, 1.5, fKD, fpKD, fppKD), 0.005, 0.015, xtol=1e-14)
    e_max_ann = brentq(lambda e: solve_annealed_marginal(e, 1.5, fKD, fpKD, fppKD), 0.015, 0.05, xtol=1e-14)
    assert abs(e_min_ann - 0.011098) < 1e-6 and abs(e_max_ann - 0.023398) < 1e-6
    print(f"  Kent-Dobias (2606.28298) annealed RNLS f=q^2+q^3, a=1.5: e in [{e_min_ann:.6f}, {e_max_ann:.6f}] (OK)")

    E_lo_ms = brentq(lambda E: solve_most_squares_marginal(E, 1.5, fKD, fpKD, fppKD)[0], -7.0, -6.5, xtol=1e-14)
    E_hi_ms = brentq(lambda E: solve_most_squares_marginal(E, 1.5, fKD, fpKD, fppKD)[0], -6.5, -5.5, xtol=1e-14)
    _, mu_ms = solve_most_squares_marginal(-6.47, 1.5, fKD, fpKD, fppKD)
    assert abs(E_lo_ms - (-6.701719)) < 1e-6 and abs(E_hi_ms - (-6.253022)) < 1e-6 and abs(mu_ms - 33.060733) < 1e-6
    print(f"  Kent-Dobias (2407.02082) most-squares f=q^2+q^3, a=1.5: E in [{E_lo_ms:.6f}, {E_hi_ms:.6f}], mu(-6.47)={mu_ms:.6f} (OK)")

    # Urbani (2208.11730) SAT/UNSAT p0* at alpha = 0.25:
    def sat_cond_quad(alpha, f0):
        def rhs(q, y):
            L, R = y
            yq = (1.5 * alpha * q / (R * R)) / (1.0 / (L ** 3) - alpha * (q ** 3) / (R ** 3))
            return [-yq, -yq * q]
        sol = solve_ivp(rhs, (0.0, 1.0), [1.0 / np.sqrt(alpha * f0), 1.0], method="DOP853", rtol=1e-13, atol=1e-14)
        return sol.y[1, -1] - sol.y[0, -1]

    f0_sat_025 = brentq(lambda f0: sat_cond_quad(0.25, f0), 3.1, 4.0, xtol=1e-14)
    p0_sat_025 = np.sqrt(f0_sat_025)
    assert abs(p0_sat_025 - 1.86700805) < 1e-7
    print(f"  Urbani (2208.11730) a=0.25 SAT/UNSAT: f0*={f0_sat_025:.10f}, p0*={p0_sat_025:.10f} (Urbani ~1.87; OK)")

    # -------------------------------------------------------------------------
    # CHECK 2: Exact Superdeterminant & Derivative Identities + Monte Carlo Wishart+GOE Edge
    # -------------------------------------------------------------------------
    print("\n[2] Algebraic Identities & Monte Carlo Spectral-Edge Check:")
    f_test = lambda q: 1.0 + 0.2 * q + 0.5 * q ** 2 + 0.1 * q ** 3
    fp_test = lambda q: 0.2 + q + 0.3 * q ** 2
    fpp_test = lambda q: 1.0 + 0.6 * q
    fppp_test = lambda q: 0.6 + 0.0 * q
    _, lam_t, _ = marg_params(0.15, 1.5, fp_test(1.0), fpp_test(1.0))
    xs_t = np.array([0.15, 0.35, 0.62])
    pm_t = np.array([4.0, -1.2, -1.5, 0.05, 0.15, 0.30, 0.55, 0.01, 0.03, 0.07, 0.12, 0.005, 0.02, 0.06, 0.15])
    K0, dK_an, res_an = eval_krsb(pm_t, xs_t, 1.5, f_test, fp_test, fpp_test, fppp_test, 0.15, lam_t, True)
    eps = 1e-6
    dK_fd = np.array([(eval_krsb(pm_t, xs_t + eps * np.eye(3)[j], 1.5, f_test, fp_test, fpp_test, fppp_test, 0.15, lam_t, True)[0]
                       - eval_krsb(pm_t, xs_t - eps * np.eye(3)[j], 1.5, f_test, fp_test, fpp_test, fppp_test, 0.15, lam_t, True)[0]) / (2 * eps)
                      for j in range(3)])
    err_dK = float(np.max(np.abs(dK_an - dK_fd)))
    assert err_dK < 1e-8
    print(f"  Analytic reverse-mode dK/dxs vs FD (c0_free=True, k=3): max err = {err_dK:.2e} (OK)")

    rng = np.random.default_rng(42)
    N_mc = 600
    for lbl, al, ev in [("a=0.25, e=0.045", 0.25, 0.045), ("a=1.50, e=0.1335", 1.5, 0.1335)]:
        M_mc = int(round(al * N_mc))
        _, lam_mc, _ = marg_params(ev, al, 1.0, 1.0)
        eigs = []
        for _ in range(8):
            Z = rng.standard_normal((M_mc, N_mc)) / np.sqrt(N_mc)
            G = rng.standard_normal((N_mc, N_mc)) / np.sqrt(N_mc)
            W = (G + G.T) / np.sqrt(2.0)
            H = Z.T @ Z + np.sqrt(2.0 * ev) * W - lam_mc * np.eye(N_mc)
            eigs.append(np.linalg.eigvalsh(H)[0])
        assert abs(np.mean(eigs)) < 0.03
        print(f"  Monte Carlo Wishart+GOE edge ({lbl}, N={N_mc}): min_eig = {np.mean(eigs):+.5f} +- {np.std(eigs):.5f} (OK)")

    # -------------------------------------------------------------------------
    # CHECK 3: Continuous FRSB ODE vs Discrete k-RSB O(1/k^4) Convergence (Models A, B, C, D)
    # -------------------------------------------------------------------------
    print("\n[3] Continuous Full-RSB ODE vs Independent Discrete k-RSB (k=4,8,16) O(1/k^4) Convergence:")

    def verify_k_convergence(name, alpha, f, fp, fpp, fppp, fpppp, e_val, r_ode, c0_free=False):
        _, lam, Dm = marg_params(e_val, alpha, fp(1.0), fpp(1.0))
        c0 = r_ode.get("c0", 0.0); cmax = r_ode["cmax"]; traj = r_ode["traj"]
        cs_d = np.linspace(c0, cmax, 400); ys_d = traj.sol(cs_d)
        xs_d = np.array([frsb_rhs(cs_d[i], ys_d[:, i], alpha, fp, fpp, fppp, fpppp)[1] for i in range(400)])
        diffs = []
        for k in [4, 8, 16]:
            c_grid = np.linspace(c0, cmax, k + 1)
            xs_k = np.interp(0.5 * (c_grid[:-1] + c_grid[1:]), cs_d, xs_d)
            p_vals = np.interp(c_grid, cs_d, ys_d[0]); t_vals = np.interp(c_grid, cs_d, ys_d[1])
            pg = np.concatenate([[r_ode["bt"], r_ode["pd"], r_ode["td"]], c_grid if c0_free else c_grid[1:],
                                 p_vals if c0_free else p_vals[1:], t_vals if c0_free else t_vals[1:]])
            sol = root(lambda pm: eval_krsb(pm, xs_k, alpha, f, fp, fpp, fppp, e_val, lam, c0_free)[2], pg, method="hybr", tol=1e-13)
            K_k, _, res_k = eval_krsb(sol.x, xs_k, alpha, f, fp, fpp, fppp, e_val, lam, c0_free)
            assert np.max(np.abs(res_k)) < 1e-8
            diffs.append((Dm + K_k) - r_ode["Sigma"])
        r1, r2 = diffs[0] / diffs[1], diffs[1] / diffs[2]
        assert abs(r1 - 16.0) < 1.5 and abs(r2 - 16.0) < 1.5 and abs(diffs[2]) < 1e-10
        print(f"  {name}: ODE={r_ode['Sigma']:+.12f} | diffs(k=4,8,16)=({diffs[0]:+.2e}, {diffs[1]:+.2e}, {diffs[2]:+.2e}) | ratios=({r1:.2f}, {r2:.2f}) (OK)")

    # Model A (Pure FRSB, alpha=0.25, f0=6.25)
    fA = lambda q: 6.25 + 0.5 * q ** 2; fpA = lambda q: q; fppA = lambda q: 1.0 + 0.0 * q
    rsA = solve_RS_c0_zero(0.04502, 0.25, fA, fpA, fppA)
    rA = solve_frsb_c0_zero(0.04502, 0.25, fA, fpA, fppA, z, z, np.array([1.0, rsA["pd"], rsA["td"], 0.5, rsA["a"], rsA["b"], 0.02]))
    for ev in [0.04500, 0.04496, 0.04492]:
        rA = solve_frsb_c0_zero(ev, 0.25, fA, fpA, fppA, z, z, rA["params"])
    verify_k_convergence("Model A (a=0.25,f0=6.25,e=0.04492)", 0.25, fA, fpA, fppA, z, z, 0.04492, rA, False)

    # Model B (Gapped FRSB-1RSB, alpha=1.5, f0=1.0)
    fB = lambda q: 1.0 + 0.5 * q ** 2; fpB = lambda q: q; fppB = lambda q: 1.0 + 0.0 * q
    rsB = solve_RS_c0_zero(0.1335, 1.5, fB, fpB, fppB)
    rB = solve_frsb_c0_zero(0.1335, 1.5, fB, fpB, fppB, z, z, np.array([1.0, rsB["pd"], rsB["td"], 0.5, rsB["a"], rsB["b"], 0.12]))
    verify_k_convergence("Model B (a=1.50,f0=1.00,e=0.13350)", 1.5, fB, fpB, fppB, z, z, 0.1335, rB, False)

    # Model C (Mixed 2+3, x0 > 0, alpha=1.5, f0=1.0, c3=0.1)
    fC = lambda q: 1.0 + 0.5 * q ** 2 + 0.1 * q ** 3; fpC = lambda q: q + 0.3 * q ** 2
    fppC = lambda q: 1.0 + 0.6 * q; fpppC = lambda q: 0.6 + 0.0 * q
    rsC = solve_RS_c0_zero(0.1010, 1.5, fC, fpC, fppC)
    rC = solve_frsb_c0_zero(0.1010, 1.5, fC, fpC, fppC, fpppC, z, np.array([1.0, rsC["pd"], rsC["td"], 0.6, rsC["a"], rsC["b"], 0.05]))
    for ev in [0.1000, 0.0990]:
        rC = solve_frsb_c0_zero(ev, 1.5, fC, fpC, fppC, fpppC, z, rC["params"])
    verify_k_convergence("Model C (2+3,x0>0,a=1.5,e=0.09900)", 1.5, fC, fpC, fppC, fpppC, z, 0.0990, rC, False)

    # Model D (Linear+Quad, c0 > 0, alpha=1.5, f0=1.0, c1=0.05)
    fD = lambda q: 1.0 + 0.05 * q + 0.5 * q ** 2; fpD = lambda q: 0.05 + q; fppD = lambda q: 1.0 + 0.0 * q
    p_rsD = np.array([3.5, -1.4, -1.6, 0.02, 0.001, 0.0001])
    for ev in [0.145, 0.135, 0.132, 0.1310]:
        _, lam_, _ = marg_params(ev, 1.5, fpD(1.0), fppD(1.0))
        p_rsD = root(lambda pm: eval_krsb(pm, np.array([]), 1.5, fD, fpD, fppD, z, ev, lam_, True)[2], p_rsD, method="hybr", tol=1e-13).x
    bt, pd, td, c0, p0, t0 = p_rsD
    ec0, ep0, et0, ef0 = 1 - c0, pd - p0, td - t0, fD(1) - fD(c0)
    ea0, eb0 = 1 - fpD(1) * pd + fpD(c0) * p0, bt - fpD(1) * td - fppD(1) * pd ** 2 + fpD(c0) * t0 + fppD(c0) * p0 ** 2
    rD = solve_frsb_general_c0(0.1310, 1.5, fD, fpD, fppD, z, z, np.array([c0, p0, t0, ec0, ep0, et0, ef0, ea0, eb0, c0 + 0.01]))
    rD = solve_frsb_general_c0(0.13085, 1.5, fD, fpD, fppD, z, z, rD["params"])
    verify_k_convergence("Model D (c0>0,a=1.5,e=0.13085)", 1.5, fD, fpD, fppD, z, z, 0.13085, rD, True)

    # Model E (Genuinely Non-Polynomial smooth covariance: f(q) = exp(q) - q = 1 + sum_{k>=2} q^k/k!, alpha=1.5)
    # Exercises f''''(c) = exp(c) > 0 in R_M and f'''''(c) in Feynman-Hellmann!
    fE = lambda q: np.exp(q) - q; fpE = lambda q: np.exp(q) - 1.0
    fppE = lambda q: np.exp(q); fpppE = lambda q: np.exp(q); fppppE = lambda q: np.exp(q)
    rsE = solve_RS_c0_zero(0.0710, 1.5, fE, fpE, fppE)
    rE = solve_frsb_c0_zero(0.0710, 1.5, fE, fpE, fppE, fpppE, fppppE,
                            np.array([1.0, rsE["pd"], rsE["td"], fE(1.0) - fE(0.0), rsE["a"], rsE["b"], 0.02]))
    rE = solve_frsb_c0_zero(0.0700, 1.5, fE, fpE, fppE, fpppE, fppppE, rE["params"])
    verify_k_convergence("Model E (non-poly exp(q)-q,a=1.5,e=0.0700)", 1.5, fE, fpE, fppE, fpppE, fppppE, 0.0700, rE, False)

    # -------------------------------------------------------------------------
    # CHECK 4: Master Energy-Hierarchy Table Across All Full-RSB & 1RSB Benchmark Models
    # -------------------------------------------------------------------------
    print("\n[4] Master Energy-Hierarchy Verification (e_gs, e_min^FRSB, e_alg, e_AT, e_max):")

    def trace_c0_zero_to_emin(alpha, f, fp, fpp, fppp, e_schedule, e_lo_br, e_hi_br, cm0=0.02, rtol=1e-10, atol=1e-11, xtol=1e-12, ode_method="DOP853"):
        rs0 = solve_RS_c0_zero(e_schedule[0], alpha, f, fp, fpp)
        r = solve_frsb_c0_zero(e_schedule[0], alpha, f, fp, fpp, fppp, z,
                               np.array([1.0, rs0["pd"], rs0["td"], f(1.0) - f(0.0), rs0["a"], rs0["b"], cm0]),
                               rtol=rtol, atol=atol, ode_method=ode_method)
        for ev in e_schedule[1:]:
            r = solve_frsb_c0_zero(ev, alpha, f, fp, fpp, fppp, z, r["params"], rtol=rtol, atol=atol, ode_method=ode_method)
            assert r["mono_x"] and r["max_Hpsi"] <= 1e-10
        st = [r["params"].copy()]
        def fs(ev_):
            rr = solve_frsb_c0_zero(ev_, alpha, f, fp, fpp, fppp, z, st[0], rtol=rtol, atol=atol, ode_method=ode_method)
            st[0] = rr["params"].copy()
            return rr["Sigma"]
        e_min = brentq(fs, e_lo_br, e_hi_br, xtol=xtol, rtol=xtol)
        r_min = solve_frsb_c0_zero(e_min, alpha, f, fp, fpp, fppp, z, st[0], rtol=min(rtol, 1e-11), atol=min(atol, 1e-12), ode_method=ode_method)
        assert r_min["mono_x"] and r_min["max_Hpsi"] <= 1e-10
        return e_min, r_min, st[0]

    # Model A: Pure FRSB UNSAT (a=0.25, f0=6.25)
    e_gs_A, _ = solve_eq_pure_frsb(0.25, fA, fpA, fppA, z)
    e_alg_A = ms_e_alg(0.25, fA, fpA, fppA)
    assert abs(e_gs_A - e_alg_A) < 1e-12
    e_AT_A = brentq(lambda e: rs_replicon_c0_zero(solve_RS_c0_zero(e, 0.25, fA, fpA, fppA), 0.25, fA, fpA, fppA), 0.0449, 0.0452, xtol=1e-14)
    e_min_rs_A = brentq(lambda e: solve_RS_c0_zero(e, 0.25, fA, fpA, fppA)["Sigma"], 0.0448, 0.0450, xtol=1e-14)
    e_max_A = brentq(lambda e: solve_RS_c0_zero(e, 0.25, fA, fpA, fppA)["Sigma"], 0.0455, 0.0470, xtol=1e-14)
    e_min_ann_A = brentq(lambda e: solve_annealed_marginal(e, 0.25, fA, fpA, fppA), 0.030, 0.042, xtol=1e-14)
    e_max_ann_A = brentq(lambda e: solve_annealed_marginal(e, 0.25, fA, fpA, fppA), 0.045, 0.060, xtol=1e-14)
    e_min_A, r_min_A, _ = trace_c0_zero_to_emin(
        0.25, fA, fpA, fppA, z,
        [0.04502, 0.04496, 0.04490, 0.044886, 0.0448847, 0.04488460],
        0.0448845970, 0.0448845985, cm0=0.015, rtol=1e-9, atol=1e-10, xtol=1e-11, ode_method="RK45"
    )
    assert abs(e_min_A - e_gs_A) < 1e-10
    S_alg_rs_A = solve_RS_c0_zero(e_alg_A, 0.25, fA, fpA, fppA)["Sigma"]
    print(f"  [Model A] Pure FRSB (a=0.25, f0=6.25):")
    print(f"    e_gs = e_alg = {e_gs_A:.12f} | e_min^FRSB = {e_min_A:.12f} (diff={e_min_A-e_gs_A:+.2e})")
    print(f"    e_min^RS = {e_min_rs_A:.12f} (<e_gs!) | Sigma_m^RS(e_gs) = {S_alg_rs_A:+.9f} | e_AT = {e_AT_A:.12f} | e_max = {e_max_A:.12f}")
    print(f"    Ann band = [{e_min_ann_A:.9f}, {e_max_ann_A:.9f}] | at e_min: cmax={r_min_A['cmax']:.6f}, xmax={r_min_A['xmax']:.6f}")

    # Also print Model A and Model B1 complexity profile tables:
    print("    Model A profile:")
    p_tmp = None
    for ev in [0.0455, 0.0450, 0.04496, 0.04492, 0.04489]:
        S_ann = solve_annealed_marginal(ev, 0.25, fA, fpA, fppA)
        rs_e = solve_RS_c0_zero(ev, 0.25, fA, fpA, fppA)
        if ev >= e_AT_A:
            print(f"      e={ev:.5f}: Ann={S_ann:+.9f} | RS={rs_e['Sigma']:+.9f} | FRSB=RS (AT-stable)")
        else:
            if p_tmp is None:
                p_tmp = np.array([1.0, rs_e["pd"], rs_e["td"], 0.5, rs_e["a"], rs_e["b"], 0.06])
            rr = solve_frsb_c0_zero(ev, 0.25, fA, fpA, fppA, z, z, p_tmp, rtol=1e-11, atol=1e-12)
            p_tmp = rr["params"]
            print(f"      e={ev:.5f}: Ann={S_ann:+.9f} | RS={rs_e['Sigma']:+.9f} | FRSB={rr['Sigma']:+.9f} | cmax={rr['cmax']:.5f} xmax={rr['xmax']:.5f}")

    # Overconstrained Quadratic Gapped FRSB-1RSB models:
    quad_models = [
        ("Model B1 (a=1.5, f0=1.00)", 1.5, 1.00, [3.05, 0.72, 1.37, 1.49],
         [0.1350, 0.1340, 0.1330, 0.1320, 0.1318, 0.13172, 0.131705, 0.131702], 0.13170149, 0.13170151, 0.18),
        ("Model B2 (a=1.5, f0=0.50)", 1.5, 0.50, [2.1, 0.30, 0.90, 2.3],
         [0.0367, 0.0360, 0.0350, 0.0342, 0.03395], 0.033895, 0.033905, 0.07),
        ("Model B3 (a=1.5, f0=0.25)", 1.5, 0.25, [12.81, 0.015, 2.46, 18.70],
         [0.01035, 0.0101, 0.0098, 0.00968], 0.009655, 0.009670, 0.035),
        ("Model B4 (a=5.0, f0=0.50)", 5.0, 0.50, [1.88, 0.16, 0.50, 0.75],
         [0.8070, 0.8040, 0.8010, 0.7998], 0.79967, 0.79973, 1.05),
    ]
    for name, al, f0, eq_seed, sched, blo, bhi, e_max_hi in quad_models:
        fq = lambda q, f0=f0: f0 + 0.5 * q ** 2; fpq = lambda q: q; fppq = lambda q: 1.0 + 0.0 * q
        eq = solve_eq_gapped_frsb_1rsb(al, fq, fpq, fppq, z, eq_seed)
        ea = ms_e_alg(al, fq, fpq, fppq)
        e_min_rs = brentq(lambda e: solve_RS_c0_zero(e, al, fq, fpq, fppq)["Sigma"], 0.8 * eq["e_gs"], 1.05 * ea, xtol=1e-14)
        e_AT = brentq(lambda e: rs_replicon_c0_zero(solve_RS_c0_zero(e, al, fq, fpq, fppq), al, fq, fpq, fppq), e_min_rs, 1.5 * ea, xtol=1e-14)
        e_max = brentq(lambda e: solve_RS_c0_zero(e, al, fq, fpq, fppq)["Sigma"], e_AT, e_max_hi, xtol=1e-14)
        e_min_f, r_min_f, p_m = trace_c0_zero_to_emin(al, fq, fpq, fppq, z, sched, blo, bhi, cm0=0.01)
        r_alg_f = solve_frsb_c0_zero(ea, al, fq, fpq, fppq, z, z, p_m)
        S_alg_rs = solve_RS_c0_zero(ea, al, fq, fpq, fppq)["Sigma"]
        assert eq["e_gs"] < e_min_f < ea < e_AT < e_max
        print(f"  [{name}]:")
        print(f"    e_gs={eq['e_gs']:.12f} < e_min^FRSB={e_min_f:.12f} < e_alg={ea:.12f} < e_AT={e_AT:.9f} < e_max={e_max:.9f}")
        print(f"    e_min^RS={e_min_rs:.12f} | e_min^FRSB-e_gs={e_min_f-eq['e_gs']:+.3e} | e_alg-e_min^FRSB={ea-e_min_f:+.3e}")
        print(f"    Sigma_m(e_alg): RS={S_alg_rs:+.9f} -> FRSB={r_alg_f['Sigma']:+.9f} | at e_min: cmax={r_min_f['cmax']:.5f}, xmax={r_min_f['xmax']:.5f}, pmax={r_min_f['pmax']:+.3e}")
        if name.startswith("Model B1"):
            e_min_ann_B1 = brentq(lambda e: solve_annealed_marginal(e, al, fq, fpq, fppq), 0.08, 0.13, xtol=1e-14)
            e_max_ann_B1 = brentq(lambda e: solve_annealed_marginal(e, al, fq, fpq, fppq), 0.14, 0.25, xtol=1e-14)
            print(f"    Model B1 Ann band = [{e_min_ann_B1:.9f}, {e_max_ann_B1:.9f}]")
            p_b = None
            for ev_b in [0.145, 0.135, 0.134, 0.1335, 0.133, 0.132, 0.1318, 0.131705]:
                S_an = solve_annealed_marginal(ev_b, al, fq, fpq, fppq)
                rs_b = solve_RS_c0_zero(ev_b, al, fq, fpq, fppq)
                if ev_b >= e_AT:
                    print(f"      e={ev_b:.6f}: Ann={S_an:+.9f} | RS={rs_b['Sigma']:+.9f} | FRSB=RS (AT-stable)")
                else:
                    if p_b is None:
                        p_b = np.array([1.0, rs_b["pd"], rs_b["td"], 0.5, rs_b["a"], rs_b["b"], 0.015])
                    rr_b = solve_frsb_c0_zero(ev_b, al, fq, fpq, fppq, z, z, p_b, rtol=1e-11, atol=1e-12)
                    p_b = rr_b["params"]
                    print(f"      e={ev_b:.6f}: Ann={S_an:+.9f} | RS={rs_b['Sigma']:+.9f} | FRSB={rr_b['Sigma']:+.9f} | cmax={rr_b['cmax']:.5f} xmax={rr_b['xmax']:.5f} pmax={rr_b['pmax']:+.3e}")

    # Model B5: 1RSB ground state (a=1.5, f0=0.10) — RS AT-stable throughout!
    fB5 = lambda q: 0.10 + 0.5 * q ** 2; fpB5 = lambda q: q; fppB5 = lambda q: 1.0 + 0.0 * q
    e_gs_B5, Hpsi_B5 = solve_eq_1rsb_unsat(1.5, fB5, fpB5, fppB5, [0.5, 1.5])
    e_alg_B5 = ms_e_alg(1.5, fB5, fpB5, fppB5)
    e_min_B5 = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fB5, fpB5, fppB5)["Sigma"], 0.0038, 0.005, xtol=1e-14)
    e_max_B5 = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fB5, fpB5, fppB5)["Sigma"], 0.008, 0.015, xtol=1e-14)
    rep_min_B5 = rs_replicon_c0_zero(solve_RS_c0_zero(e_min_B5, 1.5, fB5, fpB5, fppB5), 1.5, fB5, fpB5, fppB5)
    S_alg_B5 = solve_RS_c0_zero(e_alg_B5, 1.5, fB5, fpB5, fppB5)["Sigma"]
    assert rep_min_B5 < 0 and e_gs_B5 < e_min_B5 < e_alg_B5 < e_max_B5
    print(f"  [Model B5 (1RSB GS, a=1.5, f0=0.10)]: e_gs={e_gs_B5:.9f} < e_min^RS={e_min_B5:.9f} < e_alg={e_alg_B5:.9f} < e_max={e_max_B5:.9f} | Sigma_m^RS(e_alg)={S_alg_B5:+.9f} (RS AT-stable: rep={rep_min_B5:+.3e})")

    # Model C (Mixed 2+3, f'''(0) = 0.6 > 0 -> x(0) > 0!)
    eqC = solve_eq_gapped_frsb_1rsb(1.5, fC, fpC, fppC, fpppC, [3.2, 0.42, 1.0, 2.0])
    e_alg_C = ms_e_alg(1.5, fC, fpC, fppC)
    e_min_rs_C = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fC, fpC, fppC)["Sigma"], 0.095, 0.101, xtol=1e-14)
    e_AT_C = brentq(lambda e: rs_replicon_c0_zero(solve_RS_c0_zero(e, 1.5, fC, fpC, fppC), 1.5, fC, fpC, fppC), 0.098, 0.105, xtol=1e-14)
    e_max_C = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fC, fpC, fppC)["Sigma"], 0.12, 0.16, xtol=1e-14)
    e_min_C, r_min_C, p_mC = trace_c0_zero_to_emin(
        1.5, fC, fpC, fppC, fpppC, [0.1015, 0.1005, 0.0995, 0.0988, 0.0985], 0.098465, 0.098475, cm0=0.02
    )
    r_alg_C = solve_frsb_c0_zero(e_alg_C, 1.5, fC, fpC, fppC, fpppC, z, p_mC)
    S_alg_rs_C = solve_RS_c0_zero(e_alg_C, 1.5, fC, fpC, fppC)["Sigma"]
    assert eqC["e_gs"] < e_min_C < e_alg_C < e_AT_C < e_max_C and r_min_C["x0"] > 0.4
    print(f"  [Model C (Mixed 2+3, f=1+0.5q^2+0.1q^3, a=1.5)]:")
    print(f"    e_gs={eqC['e_gs']:.12f} < e_min^FRSB={e_min_C:.12f} < e_alg={e_alg_C:.12f} < e_AT={e_AT_C:.9f} < e_max={e_max_C:.9f}")
    print(f"    e_min^RS={e_min_rs_C:.12f} (<e_gs!) | Sigma_m(e_alg): RS={S_alg_rs_C:+.9f} -> FRSB={r_alg_C['Sigma']:+.9f}")
    print(f"    at e_min: x0={r_min_C['x0']:.6f}->xmax={r_min_C['xmax']:.6f}, cmax={r_min_C['cmax']:.6f}, pmax={r_min_C['pmax']:+.3e}")

    # Model D (Linear+Quad, f'(0)=0.05 > 0 -> c0 > 0!)
    eqD = solve_eq_gapped_frsb_1rsb(1.5, fD, fpD, fppD, z, [3.10, 0.66, 1.36, 1.50])
    e_alg_D = ms_e_alg(1.5, fD, fpD, fppD)
    def eval_rs_D(ev_, seed_):
        _, lam_, Dm_ = marg_params(ev_, 1.5, fpD(1.0), fppD(1.0))
        sol_ = root(lambda pm: eval_krsb(pm, np.array([]), 1.5, fD, fpD, fppD, z, ev_, lam_, True)[2], seed_, method="hybr", tol=1e-13)
        K_, _, _ = eval_krsb(sol_.x, np.array([]), 1.5, fD, fpD, fppD, z, ev_, lam_, True)
        bt_, pd_, td_, c0_, p0_, t0_ = sol_.x
        ec0_, ep0_, et0_, ef0_ = 1 - c0_, pd_ - p0_, td_ - t0_, fD(1) - fD(c0_)
        ea0_ = 1 - fpD(1) * pd_ + fpD(c0_) * p0_
        eb0_ = bt_ - fpD(1) * td_ - fppD(1) * pd_ ** 2 + fpD(c0_) * t0_ + fppD(c0_) * p0_ ** 2
        gM0_ = ea0_ ** 2 + ef0_ * eb0_; a0_ = -fpD(c0_) * p0_; b0_ = -fpD(c0_) * t0_ - fppD(c0_) * p0_ ** 2
        m0_ = 2 * a0_ * ea0_ + fD(c0_) * eb0_ + b0_ * ef0_; minv0_ = -m0_ / (gM0_ ** 2)
        W0_, U0_, V0_ = minv0_ * ef0_ + fD(c0_) / gM0_, minv0_ * ea0_ + a0_ / gM0_, minv0_ * eb0_ + b0_ / gM0_
        H0_ = local_H_and_S(c0_, p0_, t0_, ec0_, ep0_, et0_, ef0_, ea0_, eb0_, W0_, U0_, V0_, 1.5, fpD, fppD, z, z)[0]
        sc0_ = float(H0_[0, 0] - H0_[0, 1:] @ np.linalg.solve(H0_[1:, 1:], H0_[1:, 0]))
        return Dm_ + K_, sc0_, sol_.x
    st_rsD = [p_rsD.copy()]
    e_AT_D = brentq(lambda ev_: eval_rs_D(ev_, st_rsD[0])[1], 0.1310, 0.1315, xtol=1e-13)
    e_min_rs_D = brentq(lambda ev_: eval_rs_D(ev_, st_rsD[0])[0], 0.1306, 0.1310, xtol=1e-13)
    s_hi = p_rsD.copy()
    for ev_ in [0.135, 0.145, 0.155]:
        _, _, s_hi = eval_rs_D(ev_, s_hi)
    e_max_D = brentq(lambda ev_: eval_rs_D(ev_, s_hi)[0], 0.155, 0.165, xtol=1e-13)
    pD = rD["params"]
    for ev in [0.13080, 0.13076, 0.13075]:
        pD = solve_frsb_general_c0(ev, 1.5, fD, fpD, fppD, z, z, pD)["params"]
    stD = [pD.copy()]
    def fsD(ev_):
        rr = solve_frsb_general_c0(ev_, 1.5, fD, fpD, fppD, z, z, stD[0])
        stD[0] = rr["params"].copy()
        return rr["Sigma"]
    e_min_D = brentq(fsD, 0.130748, 0.130751, xtol=1e-14, rtol=1e-14)
    r_min_D = solve_frsb_general_c0(e_min_D, 1.5, fD, fpD, fppD, z, z, stD[0])
    r_alg_D = solve_frsb_general_c0(e_alg_D, 1.5, fD, fpD, fppD, z, z, stD[0])
    S_alg_rs_D, _, _ = eval_rs_D(e_alg_D, st_rsD[0])
    assert eqD["e_gs"] < e_min_D < e_alg_D < e_AT_D < e_max_D and abs(r_min_D["c0"] - eqD["q0"]) < 1e-5
    print(f"  [Model D (Linear+Quad, f=1+0.05q+0.5q^2, a=1.5, c0>0)]:")
    print(f"    e_gs={eqD['e_gs']:.12f} < e_min^FRSB={e_min_D:.12f} < e_alg={e_alg_D:.12f} < e_AT={e_AT_D:.9f} < e_max={e_max_D:.9f}")
    print(f"    e_min^RS={e_min_rs_D:.12f} (<e_gs!) | Sigma_m(e_alg): RS={S_alg_rs_D:+.9f} -> FRSB={r_alg_D['Sigma']:+.9f}")
    print(f"    c0(e_min)={r_min_D['c0']:.6f} vs MS q_RS={eqD['q0']:.6f} | cmax={r_min_D['cmax']:.6f}, x0={r_min_D['x0']:.6f}->xmax={r_min_D['xmax']:.6f}")

    # Model E (Genuinely Non-Polynomial smooth covariance: f(q) = exp(q) - q, alpha=1.5)
    eqE = solve_eq_gapped_frsb_1rsb(1.5, fE, fpE, fppE, fpppE, [2.5, 0.15, 0.6, 2.5])
    e_alg_E = ms_e_alg(1.5, fE, fpE, fppE)
    e_min_rs_E = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fE, fpE, fppE)["Sigma"], 0.05, e_alg_E * 1.1, xtol=1e-14)
    e_AT_E = brentq(lambda e: rs_replicon_c0_zero(solve_RS_c0_zero(e, 1.5, fE, fpE, fppE), 1.5, fE, fpE, fppE), e_min_rs_E, e_alg_E * 1.5, xtol=1e-14)
    e_max_E = brentq(lambda e: solve_RS_c0_zero(e, 1.5, fE, fpE, fppE)["Sigma"], e_AT_E, 0.5, xtol=1e-14)
    pE = rE["params"]
    for ev in [0.0695, 0.0690]:
        pE = solve_frsb_c0_zero(ev, 1.5, fE, fpE, fppE, fpppE, fppppE, pE, rtol=1e-11, atol=1e-12)["params"]
    stE = [pE.copy()]
    def fsE(ev_):
        rr = solve_frsb_c0_zero(ev_, 1.5, fE, fpE, fppE, fpppE, fppppE, stE[0], rtol=1e-11, atol=1e-12)
        stE[0] = rr["params"].copy()
        return rr["Sigma"]
    e_min_E = brentq(fsE, 0.06889, 0.06892, xtol=1e-13, rtol=1e-13)
    r_min_E = solve_frsb_c0_zero(e_min_E, 1.5, fE, fpE, fppE, fpppE, fppppE, stE[0])
    r_alg_E = solve_frsb_c0_zero(e_alg_E, 1.5, fE, fpE, fppE, fpppE, fppppE, stE[0])
    S_alg_rs_E = solve_RS_c0_zero(e_alg_E, 1.5, fE, fpE, fppE)["Sigma"]
    assert eqE["e_gs"] < e_min_E < e_alg_E < e_AT_E < e_max_E and e_min_rs_E < eqE["e_gs"]
    assert r_min_E["mono_x"] and r_min_E["max_Hpsi"] <= 1e-10
    print(f"  [Model E (Non-Polynomial f=exp(q)-q, a=1.5, f''''>0)]:")
    print(f"    e_gs={eqE['e_gs']:.12f} < e_min^FRSB={e_min_E:.12f} < e_alg={e_alg_E:.12f} < e_AT={e_AT_E:.9f} < e_max={e_max_E:.9f}")
    print(f"    e_min^RS={e_min_rs_E:.12f} (<e_gs!) | Sigma_m(e_alg): RS={S_alg_rs_E:+.9f} -> FRSB={r_alg_E['Sigma']:+.9f}")
    print(f"    at e_min: x0={r_min_E['x0']:.6f}->xmax={r_min_E['xmax']:.6f}, cmax={r_min_E['cmax']:.6f}, pmax={r_min_E['pmax']:+.3e}")

    # -------------------------------------------------------------------------
    # CHECK 5: Exact e -> 0+ Phase Diagram for Quadratic Model (alpha < 1)
    # -------------------------------------------------------------------------
    print("\n[5] Quadratic SAT/UNSAT Phase Diagram f(q) = f0 + 0.5*q^2 (alpha < 1):")
    for al in [0.10, 0.25, 0.50, 0.75]:
        f0_G = 1.0 / (4.0 * al)
        f0_CS = (1.0 - al) / al
        f0_SAT = brentq(lambda f0_: sat_cond_quad(al, f0_), f0_CS + 1e-4, 2.5 * f0_CS + 1.0, xtol=1e-14)
        grid = np.linspace(f0_CS + 1e-3, f0_SAT * 1.05, 300)
        sg = [solve_RS_zero_plus(al, f0_, f0_ + 0.5, 1.0, 1.0, 1.0)["Sigma"] for f0_ in grid]
        zs = [brentq(lambda f0_: solve_RS_zero_plus(al, f0_, f0_ + 0.5, 1.0, 1.0, 1.0)["Sigma"], grid[i], grid[i + 1], xtol=1e-14)
              for i in range(len(grid) - 1) if sg[i] * sg[i + 1] <= 0]
        f0_AT0 = brentq(lambda f0_: solve_RS_zero_plus(al, f0_, f0_ + 0.5, 1.0, 1.0, 1.0)["schur"], zs[0], f0_SAT, xtol=1e-14)
        assert f0_CS < zs[0] < f0_AT0 < f0_SAT < zs[1]
        print(f"  a={al:.2f}: f0_G={f0_G:6.4f} | f0_CS={f0_CS:6.4f} < f0_onset={zs[0]:.7f} < f0_AT(0+)={f0_AT0:.7f} < f0_SAT={f0_SAT:.7f} < f0_RS_lift={zs[1]:.7f}")

    # Verify exact e -> 0+ FRSB complexity vanishes at f0_SAT (a=0.25):
    p_z = None
    for f0_ in [3.476, 3.480, 3.484, 3.4855, 3.4857]:
        rz = solve_FRSB_zero_plus_quad(0.25, f0_, p_z)
        p_z = rz["params"]
    assert 0.0 < rz["Sigma"] < 1.5e-6 and rz["Sigma_RS"] > 3e-5
    print(f"  a=0.25 at f0=3.48570 (f0_SAT - 1.9e-5): Sig_RS(0+)={rz['Sigma_RS']:+.8f} vs Sig_FRSB(0+)={rz['Sigma']:+.8f} -> 0 at f0_SAT (OK)")

    # -------------------------------------------------------------------------
    # CHECK 6: Higher-p Models f(q) = f0 + q^p (Montanari-Subag Hardness Gap)
    # -------------------------------------------------------------------------
    print("\n[6] Higher-p Comparison f(q) = f0 + q^p vs Montanari-Subag Rigorous Bounds:")
    for p, f0 in [(3, 5.0), (4, 5.0), (7, 10.0), (11, 10.0), (15, 15.0)]:
        fp_f = lambda q, p=p, f0=f0: f0 + q ** p
        fpp_f = lambda q, p=p: p * q ** (p - 1)
        fppp_f = lambda q, p=p: p * (p - 1) * q ** (p - 2)
        a_cs = 4.0 * (p - 1.0) / (p * f0 + 4.0 * (p - 1.0))
        a_alg = ms_alpha_alg(fp_f, fpp_f, fppp_f)
        a_lb = ms_alpha_lb(fp_f, fpp_f)
        a_1rsb, _ = exact_a_1rsb_pure_p(f0, p)
        gs = spherical_gs_pure_p(p)
        a_ub = min(gs * gs / f0, p / (f0 + 1.0))
        as_g = np.linspace(a_cs + 1e-5, min(a_ub, 0.999), 200)
        sg = []
        for a_ in as_g:
            rr = solve_RS_zero_plus(a_, f0, f0 + 1.0, p, p * (p - 1), 0.0)
            sg.append(-1e3 if rr is None else rr["Sigma"])
        zs = [brentq(lambda a_: solve_RS_zero_plus(a_, f0, f0 + 1.0, p, p * (p - 1), 0.0)["Sigma"], as_g[i], as_g[i + 1], xtol=1e-13)
              for i in range(len(as_g) - 1) if sg[i] * sg[i + 1] <= 0 and sg[i] > -100 and sg[i + 1] > -100]
        assert a_cs < a_alg < zs[-1] < a_1rsb < a_ub
        print(f"  p={p:2d} f0={f0:4.1f}: a_CS={a_cs:.5f} < a_onset={zs[0]:.5f} < a_alg={a_alg:.5f} | a_lb={a_lb:.5f} | a_lift={zs[-1]:.5f} < a_1RSB={a_1rsb:.5f} < a_ub={a_ub:.5f}")

    # Verify 1RSB -> 1-FRSB stability boundary for p=3 and p=4:
    for p, f0_lo in [(3, 1.5), (4, 1.55)]:
        def cond_stab(f0_):
            a1, _ = exact_a_1rsb_pure_p(f0_, p)
            rs0 = solve_RS_zero_plus(a1, f0_, f0_ + 1.0, p, p * (p - 1), 0.0)
            return rs0["pd_t"] + np.sqrt((1.0 - a1) / (2.0 * p * (p - 1)))
        f0_stab = brentq(cond_stab, f0_lo, 5.0, xtol=1e-12)
        a_stab, _ = exact_a_1rsb_pure_p(f0_stab, p)
        print(f"  p={p} 1RSB->1FRSB stability boundary: f0_stab={f0_stab:.8f} (a_1RSB={a_stab:.8f})")

    # -------------------------------------------------------------------------
    # CHECK 7: Discontinuous 1-FRSB Sub-Regime (Pure p=3, f0 = 1.5 < f0_stab(3))
    # -------------------------------------------------------------------------
    print("\n[7] Discontinuous 1-FRSB Sub-Regime (Model F: f(q) = 1.5 + q^3, f0 < f0_stab(3)):")
    fF = lambda q: 1.5 + q ** 3; fpF = lambda q: 3.0 * q ** 2
    fppF = lambda q: 6.0 * q; fpppF = lambda q: 6.0 + 0.0 * q
    a_1rsb_F, _ = exact_a_1rsb_pure_p(1.5, 3)
    sat_1frsb_F = solve_alpha_sat_1frsb(fF, fpF, fppF, fpppF, [0.911, 0.987, 15.0, 3.01])
    assert sat_1frsb_F["alpha_1FRSB"] < a_1rsb_F
    print(f"  SAT/UNSAT threshold: alpha_SAT^1FRSB={sat_1frsb_F['alpha_1FRSB']:.10f} < alpha_SAT^1RSB={a_1rsb_F:.10f} (diff={sat_1frsb_F['alpha_1FRSB']-a_1rsb_F:+.3e}, q1={sat_1frsb_F['q1']:.6f})")

    alF = 0.915
    e_gs_1rsb_F, Hpsi_1rsb_F = solve_eq_1rsb_unsat(alF, fF, fpF, fppF, [50.0, 900.0])
    eqF = solve_eq_1frsb_unsat(alF, fF, fpF, fppF, fpppF, [0.990549, 899.5, 59.7, 180.0])
    e_gs_F = eqF["e_gs"]
    m_gs_F, _, _ = marg_params(e_gs_F, alF, fpF(1.0), fppF(1.0))
    assert Hpsi_1rsb_F > 0.0 and e_gs_F > e_gs_1rsb_F and abs(m_gs_F - eqF["L_end"]) < 1e-8
    e_alg_F = ms_e_alg(alF, fF, fpF, fppF)
    e_min_rs_F = brentq(lambda e: solve_RS_c0_zero(e, alF, fF, fpF, fppF)["Sigma"], 1e-8, 2e-5, xtol=1e-14)
    e_max_F = brentq(lambda e: solve_RS_c0_zero(e, alF, fF, fpF, fppF)["Sigma"], 0.01, 0.025, xtol=1e-14)
    S_alg_rs_F = solve_RS_c0_zero(e_alg_F, alF, fF, fpF, fppF)["Sigma"]

    # Pure 1RSB marginal saddle & 1RSB -> 1-FRSB AT bifurcation:
    m0F, _, _ = marg_params(e_gs_F + 1.8e-9, alF, fpF(1.0), fppF(1.0))
    pm_sF = np.array([1292.0 * (1.0 + 3.0 * m0F) - 3.0 * 1292.0 * m0F + 6.0 * m0F * m0F, -m0F, -1292.0 * m0F, 0.991, 1e-3, 1e-4])
    r_at_F = solve_1rsb_opt_marginal(e_gs_F + 1.8e-9, alF, fF, fpF, fppF, fpppF, pm_sF, 0.77)
    e_min_1rsb_F = brentq(lambda ev: solve_1rsb_opt_marginal(ev, alF, fF, fpF, fppF, fpppF, r_at_F["pm"], 0.75)["Sigma"],
                          e_gs_F - 2e-9, e_gs_F, xtol=1e-14)
    e_AT_1rsb_F = brentq(lambda ev: solve_1rsb_opt_marginal(ev, alF, fF, fpF, fppF, fpppF, r_at_F["pm"], 0.77)["schur1"],
                         e_gs_F, e_gs_F + 3e-9, xtol=1e-14)
    assert e_min_rs_F < e_gs_1rsb_F < e_min_1rsb_F < e_gs_F < e_AT_1rsb_F < e_alg_F < e_max_F
    print(f"  [Model F (p=3, f0=1.5, a=0.915)]:")
    print(f"    e_min^RS={e_min_rs_F:.12f} < e_gs^1RSB={e_gs_1rsb_F:.12f} (Hpsi={Hpsi_1rsb_F:+.2e}>0!) < e_min^1RSB={e_min_1rsb_F:.12f} < e_gs^1FRSB={e_gs_F:.12f}")
    print(f"    e_AT(1RSB->1FRSB)={e_AT_1rsb_F:.12f} (de={e_AT_1rsb_F-e_gs_F:+.3e}) < e_alg={e_alg_F:.12f} (Sig_RS={S_alg_rs_F:+.6f}) < e_max={e_max_F:.9f}")
    print(f"    BRST check at e_gs^1FRSB: m_marg={m_gs_F:.8f} == eq L(1)={eqF['L_end']:.8f} | q1={eqF['q1']:.6f}, y0/y(1)={eqF['y0']/eqF['y_end']:.5f}, y(q1+)/y(1)={eqF['y1p']/eqF['y_end']:.5f}")

    # Solve 11-variable continuous 1-FRSB marginal complexity ODE across [e_gs^1FRSB, e_AT(1RSB)] and verify discrete (1+k)-RSB agreement:
    pF0 = np.array([r_at_F["x0"], r_at_F["c1"], r_at_F["p1"], r_at_F["t1"]] + r_at_F["eigs1"] + [r_at_F["c1"] + 0.0005])
    histF = []
    for de in [1.75e-9, 1.60e-9, 1.35e-9]:
        ev_ = e_gs_F + de
        if len(histF) >= 2:
            p_g = histF[-1][1] + ((de - histF[-1][0]) / (histF[-1][0] - histF[-2][0])) * (histF[-1][1] - histF[-2][1])
        elif histF:
            p_g = histF[-1][1]
        else:
            p_g = pF0
        rF = solve_1frsb_marginal_ode(ev_, alF, fF, fpF, fppF, fpppF, z, p_g)
        r1F = solve_1rsb_opt_marginal(ev_, alF, fF, fpF, fppF, fpppF, r_at_F["pm"], r_at_F["x0"])
        assert rF["mono_x"] and rF["max_Hpsi"] <= 1e-10 and rF["Sigma"] < r1F["Sigma"]
        histF.append((de, rF["params"].copy()))
    print(f"    1-FRSB ODE at e_gs+1.35e-9: Sig_1FRSB={rF['Sigma']:+.12e} < Sig_1RSB={r1F['Sigma']:+.12e} (diff={rF['Sigma']-r1F['Sigma']:+.2e})")
    print(f"      c=[{rF['c1']:.6f}..{rF['cmax']:.6f}], x0={rF['x0']:.5f}, x1+={rF['x1p']:.5f}->xm={rF['xmax']:.5f}, max_Hpsi={rF['max_Hpsi']:+.2e}")

    # Independent discrete (1+k_band)-RSB check at e_gs + 1.35e-9:
    ev_Fc = e_gs_F + 1.35e-9
    _, lam_Fc, Dm_Fc = marg_params(ev_Fc, alF, fpF(1.0), fppF(1.0))
    cs_Fd = np.linspace(rF["c1"], rF["cmax"], 400); ys_Fd = rF["traj"].sol(cs_Fd)
    xs_Fd = np.array([frsb_rhs(cs_Fd[i], ys_Fd[:, i], alF, fpF, fppF, fpppF, z)[1] for i in range(400)])
    diffs_F = []
    for k_b in [2, 4, 8]:
        c_g = np.linspace(rF["c1"], rF["cmax"], k_b + 1)
        xs_all = np.concatenate([[rF["x0"]], np.interp(0.5 * (c_g[:-1] + c_g[1:]), cs_Fd, xs_Fd)])
        p_v = np.interp(c_g, cs_Fd, ys_Fd[0]); t_v = np.interp(c_g, cs_Fd, ys_Fd[1])
        pg = np.concatenate([[rF["bt"], rF["pd"], rF["td"]], c_g, p_v, t_v])
        sol_F = root(lambda pm: eval_krsb(pm, xs_all, alF, fF, fpF, fppF, fpppF, ev_Fc, lam_Fc, False)[2], pg, method="hybr", tol=1e-13)
        K_Fk, dK_Fk, res_Fk = eval_krsb(sol_F.x, xs_all, alF, fF, fpF, fppF, fpppF, ev_Fc, lam_Fc, False)
        assert np.max(np.abs(res_Fk)) < 1e-8 and abs(dK_Fk[0]) < 1e-9
        diffs_F.append((Dm_Fc + K_Fk) - rF["Sigma"])
    assert max(abs(d) for d in diffs_F) < 1e-12
    print(f"    Discrete (1+k)-RSB check (k_band=2,4,8): diffs=({diffs_F[0]:+.2e}, {diffs_F[1]:+.2e}, {diffs_F[2]:+.2e}) (OK)")

    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.2f}s!")


if __name__ == "__main__":
    main()
