#!/usr/bin/env python3
"""
Verification suite for PC-001763 (PC-1763) — Revised Submission:
Magnetic presheath at an electron-collecting electrode.

Uses only Python standard library, NumPy, and SciPy. No network access.
Reproduces all analytical and numerical results reported in SOLUTION.md
across 6 independent suites:
  1. Physical scale hierarchy and consistent three-regime magnetization classification
  2. Quasineutral isothermal fluid electron magnetic presheath, 1D field-aligned sheath limit, & eigenmodes
  3. Collisionless kinetic (tau -> 0) helix-scraping theory & stress-tensor momentum balance
  4. Converged non-neutral 1D-3V fluid-Poisson sweeps (4a beta_B, 4b bias, 4c angle, 4d tau=1)
     plus explicit grid/domain convergence proof & explicit-RK2 cross-check (4e)
  5. Self-consistent 1D-3V kinetic Boris-orbit Boltzmann-Poisson sweeps (5a beta_B, 5b angle, 5c resolution)
  6. 3D magnetized-ion Boris-orbit Vlasov verification of Boltzmann ion response & finite-bias loss cone
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.special import erf, gamma


# =============================================================================
# Canonical Regime Classification (consistent across text, tables, and code)
# =============================================================================

BETA_I_II = 0.3   # Operational I <-> II crossover where Debye sheath l_s ~ (4-6)*lDe ~ rho_eB
EPS_II_III = 1.0  # Quasineutrality breakdown on rho_eB: eps_emps = lDi/rho_eB >= 1 <=> beta_B >= sqrt(1+1/tau)


def classify_regime(beta_B, tau):
    """
    Classify the electron magnetic presheath into three mutually exclusive regimes:
      Regime I  : beta_B < 0.3                            (automatically eps_emps < 0.3 < 1 for all tau > 0)
      Regime II : 0.3 <= beta_B < sqrt(1 + 1/tau)         <=> beta_B >= 0.3 and eps_emps < 1
      Regime III: beta_B >= sqrt(1 + 1/tau)               <=> eps_emps >= 1
    Asserts exact equivalence between the (beta_B, tau) and (beta_B, eps_emps) forms.
    """
    eps_e = beta_B * np.sqrt(tau / (1.0 + tau))
    beta_crit = np.sqrt(1.0 + 1.0 / tau)
    assert beta_crit > BETA_I_II  # Guaranteed for all tau > 0 since sqrt(1 + 1/tau) > 1 > 0.3
    reg_eps = "I" if beta_B < BETA_I_II else ("II" if eps_e < EPS_II_III else "III")
    reg_beta = "I" if beta_B < BETA_I_II else ("II" if beta_B < beta_crit else "III")
    assert reg_eps == reg_beta, f"Regime mismatch at beta_B={beta_B}, tau={tau}: {reg_eps} vs {reg_beta}"
    return reg_eps


# =============================================================================
# Suite 2 Helpers: Quasineutral Fluid & 1D Field-Aligned Sheath Limit
# =============================================================================

def R_fluid(chi, psi, M0=1.0):
    """Quasineutral fluid energy-integral right-hand side R(chi) = (u_y/v_eB)^2 (cancellation-free)."""
    c, s = np.cos(psi), np.sin(psi)
    em_p = np.expm1(chi)
    em_m = np.expm1(-chi)
    dwx2 = M0**2 * c**2 * np.expm1(2.0 * chi)
    dwz = (-em_m / M0 - M0 * c**2 * em_p) / s
    dwz2 = 2.0 * M0 * s * dwz + dwz**2
    return 2.0 * chi - dwx2 - dwz2


def field_aligned_fluid_sheath_5pct(psi_deg, tau, phi_w_Te=4.0, M0=1.02):
    """Pure 1D field-aligned (beta_B -> inf, zero magnetic presheath) fluid sheath values at q=5% and wall."""
    c, s = np.cos(np.deg2rad(psi_deg)), np.sin(np.deg2rad(psi_deg))

    def wp_of_chi(chi):
        return brentq(
            lambda w: 0.5 * (w**2 - M0**2) - (1.0 / (1.0 + tau)) * np.log(w / M0) - (tau / (1.0 + tau)) * chi,
            M0, 30.0, xtol=1e-13
        )

    def q_of_chi(chi):
        w = wp_of_chi(chi)
        ne = M0 / w
        return (ne - np.exp(-chi)) / ne

    chi5 = brentq(lambda ch: q_of_chi(ch) - 0.05, 1e-7, 10.0, xtol=1e-13)
    wp5 = wp_of_chi(chi5)
    wp0 = wp_of_chi(phi_w_Te / tau)
    return chi5, wp5 * c, wp5 * s, wp0 * c, wp0 * s


def field_aligned_kinetic_sheath_5pct(psi_deg, tau, phi_w_Te=3.0, vpar_cut=0.35, N_par=18):
    """Pure 1D field-aligned (beta_B -> inf, zero magnetic presheath) kinetic sheath values at q=5% and wall."""
    c, s = np.cos(np.deg2rad(psi_deg)), np.sin(np.deg2rad(psi_deg))
    vpar_1d = np.linspace(vpar_cut, 5.0, N_par)
    wpar_1d = np.exp(-0.5 * vpar_1d**2)
    wpar_1d /= np.sum(wpar_1d)
    flux_par = np.sum(wpar_1d * vpar_1d)

    def kin_1d(chi):
        vp = np.sqrt(vpar_1d**2 + 2.0 * tau * chi)
        ne = np.sum(wpar_1d * vpar_1d / vp)
        return ne, flux_par / ne

    chi5 = brentq(lambda ch: (kin_1d(ch)[0] - np.exp(-ch)) / kin_1d(ch)[0] - 0.05, 1e-7, 5.0, xtol=1e-13)
    _, up5 = kin_1d(chi5)
    _, up0 = kin_1d(phi_w_Te / tau)
    return chi5, up5 * c, up0 * c, up0 * s


def linearized_fluid_eigenvalues(psi_deg, tau, beta_B, M0=1.05):
    """5-mode linearized Jacobian eigenvalues at entrance of non-neutral fluid-Poisson."""
    psi = np.deg2rad(psi_deg)
    c, s = np.cos(psi), np.sin(psi)
    eps = beta_B * np.sqrt(tau / (1.0 + tau))
    v0 = M0 * c
    v_iso2 = 1.0 / (1.0 + tau)
    denom = v0 - v_iso2 / v0
    J = np.zeros((5, 5))
    J[0, 1] = -1.0
    J[1, 0] = -1.0 / eps**2
    J[1, 2] = +1.0 / (eps**2 * v0)
    J[2, 1] = -(tau / (1.0 + tau)) / denom
    J[2, 3] = -s / denom
    J[3, 2] = s / v0
    J[3, 4] = -c / v0
    J[4, 3] = c / v0
    evals = np.linalg.eigvals(J)
    lam_qn = -np.sqrt(M0**2 - 1.0) / (M0 * np.sqrt(1.0 - M0**2 * c**2))
    return evals, lam_qn, eps


# =============================================================================
# Suite 3 Helpers: Collisionless Kinetic (tau -> 0) Helix-Scraping
# =============================================================================

def missing_fraction(lam):
    """Missing gyro-phase fraction M(lam) at x=0 for helix pitch lam = (v_par/v_perp)*cot(psi)."""
    if lam >= 1.0:
        return 0.0
    if lam <= 0.0:
        return 1.0
    a0 = np.arccos(lam)
    s1 = np.sqrt(1.0 - lam**2)
    if s1 - lam * (np.pi + a0) <= 0.0:
        phi_u = brentq(lambda p: np.sin(p) + s1 - lam * (p + a0), a0, np.pi)
        return (phi_u + a0) / (2.0 * np.pi)
    else:
        phi_l = brentq(lambda p: np.sin(p) + s1 - lam * (p + a0 + 2.0 * np.pi), -np.pi, -a0)
        return 1.0 - (-a0 - phi_l) / (2.0 * np.pi)


def ne0_exact_1d(psi_deg):
    """Closed-form collisionless kinetic sheath-edge density n_e(0)/n_inf for half-Maxwellian inflow (tau->0)."""
    t = np.tan(np.deg2rad(psi_deg))
    val, _ = quad(
        lambda lam: missing_fraction(lam) / (1.0 + (lam * t)**2)**1.5,
        0.0, 1.0, epsabs=1e-11, epsrel=1e-11, limit=200
    )
    return 1.0 - t * val


def H_exact(phi, lam):
    """Universal helix wall-interception function H(phi, lam) = max_{theta>=0}[sin(phi)-sin(phi-theta)-lam*theta]."""
    phi = ((phi + np.pi) % (2.0 * np.pi)) - np.pi
    phi_b, lam_b = np.broadcast_arrays(phi, lam)
    out = np.zeros(phi_b.shape, dtype=float)
    mask = lam_b < 1.0
    if np.any(mask):
        pm, lm = phi_b[mask], lam_b[mask]
        a0 = np.arccos(lm)
        theta1 = np.where(pm > -a0, pm + a0, pm + a0 + 2.0 * np.pi)
        out[mask] = np.maximum(0.0, np.sin(pm) + np.sqrt(1.0 - lm**2) - lm * theta1)
    return out


def compute_kinetic_profiles(psi_deg, x_grid_rhoe, n_vpar=100, n_vperp=70, n_phi=180):
    """Undistorted-orbit (tau -> 0) kinetic moments & stress tensor via H(phi, lam)."""
    psi = np.deg2rad(psi_deg)
    c, s = np.cos(psi), np.sin(psi)
    cot_psi = c / s

    dv_par = 6.0 / n_vpar
    vpar = (np.arange(n_vpar) + 0.5) * dv_par
    w_par = np.exp(-0.5 * vpar**2) * dv_par
    w_par /= np.sum(w_par)

    dv_perp = 6.5 / n_vperp
    vperp = (np.arange(n_vperp) + 0.5) * dv_perp
    w_perp = vperp * np.exp(-0.5 * vperp**2) * dv_perp
    w_perp /= np.sum(w_perp)

    dphi = 2.0 * np.pi / n_phi
    phi = -np.pi + (np.arange(n_phi) + 0.5) * dphi
    cos_phi = np.cos(phi)[None, :]
    sin_phi = np.sin(phi)[None, :]
    vp_col = vpar[:, None]
    wp_col = w_par[:, None]

    nx = len(x_grid_rhoe)
    ne = np.zeros(nx); nvx = np.zeros(nx); nvy = np.zeros(nx); nvz = np.zeros(nx)
    nvx2 = np.zeros(nx); nvxvy = np.zeros(nx); nvy2 = np.zeros(nx); nvz2 = np.zeros(nx)

    for j in range(n_vperp):
        vpr, wpr = vperp[j], w_perp[j]
        lam = (vp_col / vpr) * cot_psi
        xcrit = vpr * s * H_exact(phi[None, :], lam)

        vx = vpr * s * cos_phi - vp_col * c
        vy = np.broadcast_to(vpr * sin_phi, xcrit.shape)
        vz = vpr * c * cos_phi + vp_col * s
        W = np.broadcast_to(wp_col * wpr / n_phi, xcrit.shape)

        xc_flat = xcrit.ravel()
        order = np.argsort(xc_flat)
        xc_s = xc_flat[order]
        idx = np.searchsorted(xc_s, x_grid_rhoe, side='right')

        def add_mom(arr, target):
            cs = np.empty(len(xc_s) + 1)
            cs[0] = 0.0
            np.cumsum(arr.ravel()[order], out=cs[1:])
            target += cs[idx]

        add_mom(W, ne)
        add_mom(W * vx, nvx)
        add_mom(W * vy, nvy)
        add_mom(W * vz, nvz)
        add_mom(W * vx**2, nvx2)
        add_mom(W * vx * vy, nvxvy)
        add_mom(W * vy**2, nvy2)
        add_mom(W * vz**2, nvz2)

    ux = nvx / ne; uy = nvy / ne; uz = nvz / ne
    return {
        'x': x_grid_rhoe, 'ne': ne, 'ux': ux, 'uy': uy, 'uz': uz,
        'Pxx': nvx2 - ne * ux**2, 'Pxy': nvxvy - ne * ux * uy,
        'Pyy': nvy2 - ne * uy**2, 'Pzz': nvz2 - ne * uz**2,
        'chi': -np.log(np.maximum(ne, 1e-30)), 'Gamma': nvx
    }


# =============================================================================
# Suite 4 Helpers: Converged Stretched-Grid PTC/Newton & Explicit RK2 Cross-Check
# =============================================================================

def make_core_stretch_grid(L, Nx, x_fine, frac_fine=0.60):
    """
    Uniform fine grid on [0, x_fine] (covering entire Debye sheath & sheath-edge
    transition layer with zero metric stretching error), followed by smooth
    geometric stretching dx_k = h0 * r^k on [x_fine, L] to capture the far presheath tail.
    """
    N_tot = Nx - 1
    if x_fine >= L * frac_fine:
        return np.linspace(0.0, L, Nx)
    N1 = max(20, int(round(frac_fine * N_tot)))
    N2 = N_tot - N1
    h0 = x_fine / N1
    rem = L - x_fine
    if rem <= N2 * h0:
        return np.linspace(0.0, L, Nx)

    def f(r):
        return h0 * r * (r**N2 - 1.0) / (r - 1.0) - rem

    r_hi = 1.5
    while f(r_hi) < 0.0:
        r_hi *= 1.5
    r = brentq(f, 1.0 + 1e-12, r_hi, xtol=1e-14)
    dx = np.concatenate([np.full(N1, h0), h0 * (r ** np.arange(1, N2 + 1))])
    x = np.concatenate([[0.0], np.cumsum(dx)])
    x[-1] = L
    return x


def solve_fluid_poisson_ptc(psi_deg, tau, beta_B, phi_w_Te=4.0, M0=1.02, L=40.0, Nx=800, x_fine=None):
    """
    Steady-state 1D-3V non-neutral isothermal electron fluid + Boltzmann-ion Poisson
    solver using 2nd-order conservative finite-volume Rusanov-Fromm discretization
    on a uniform-core/stretched-tail grid, solved to machine-precision steady state
    via Pseudo-Transient Continuation (PTC) + banded Newton iterations.
    """
    psi = np.deg2rad(psi_deg)
    c, s = np.cos(psi), np.sin(psi)
    eps = beta_B * np.sqrt(tau / (1.0 + tau))
    c_iso = 1.0 / np.sqrt(1.0 + tau)
    c_iso2 = c_iso**2
    chi_w = phi_w_Te / tau

    lDe_reB = beta_B / np.sqrt(1.0 + tau)
    if x_fine is None:
        l_sh_est = (1.5 + 1.8 * (max(phi_w_Te, 0.5)**0.75)) * lDe_reB / max(np.sqrt(c), 0.3)
        x_fine = min(max(1.8 * l_sh_est + 6.0 * eps, 12.0 * lDe_reB), 0.75 * L)

    x = make_core_stretch_grid(L, Nx, x_fine, frac_fine=0.60)
    dx_r = x[1:] - x[:-1]
    dx_c = np.empty(Nx)
    dx_c[0] = dx_r[0]
    dx_c[-1] = dx_r[-1]
    dx_c[1:-1] = 0.5 * (x[2:] - x[:-2])
    hL = dx_r[:-1]
    hR = dx_r[1:]

    R_min = -M0 * c

    def flx(Ua):
        nn = np.maximum(Ua[0], 1e-10)
        vx = Ua[1] / nn
        vy = Ua[2] / nn
        vz = Ua[3] / nn
        F = np.empty_like(Ua)
        F[0] = Ua[1]
        F[1] = nn * vx**2 + c_iso2 * nn
        F[2] = nn * vx * vy
        F[3] = nn * vx * vz
        return F, vx

    def residual(Y, use_second_order=True):
        U = Y[:4]
        ch = Y[4]
        R = np.zeros_like(Y)

        # Wall BC at i=0 (supersonic outflow into absorbing wall, fixed chi = chi_w)
        if use_second_order:
            r0 = dx_r[0] / dx_r[1]
            R[:4, 0] = U[:, 0] - ((1.0 + r0) * U[:, 1] - r0 * U[:, 2])
        else:
            R[:4, 0] = U[:, 0] - U[:, 1]
        R[4, 0] = ch[0] - chi_w

        # Upstream BC at i=Nx-1 (characteristic Riemann invariant + chi = 0)
        ni_ = max(U[0, -2], 1e-8)
        uxi = U[1, -2] / ni_
        if abs(M0 * c) < c_iso:
            Rp = uxi + c_iso * np.log(ni_)
            uxb = 0.5 * (Rp + R_min)
            nb = np.exp((Rp - R_min) / (2.0 * c_iso))
        else:
            uxb = -M0 * c
            nb = 1.0
        R[0, -1] = U[0, -1] - nb
        R[1, -1] = U[1, -1] - nb * uxb
        R[2, -1] = U[2, -1] - 0.0
        R[3, -1] = U[3, -1] - nb * M0 * s
        R[4, -1] = ch[-1] - 0.0

        # Interface fluxes (smooth 2nd-order Fromm-MUSCL reconstruction + Rusanov dissipation)
        if use_second_order:
            g = (U[:, 1:] - U[:, :-1]) / dx_r[None, :]
            gL = g[:, :-1]
            gR = g[:, 1:]
            sl = np.zeros_like(U)
            sl[:, 1:-1] = (hL[None, :] * gR + hR[None, :] * gL) / (hL[None, :] + hR[None, :])
            sl[:, 0] = g[:, 0]
            UL = U[:, :-1] + 0.5 * dx_r[None, :] * sl[:, :-1]
            UR = U[:, 1:] - 0.5 * dx_r[None, :] * sl[:, 1:]
            UL[0] = np.maximum(UL[0], 1e-9)
            UR[0] = np.maximum(UR[0], 1e-9)
        else:
            UL = U[:, :-1]
            UR = U[:, 1:]

        FL, vxL = flx(UL)
        FR, vxR = flx(UR)
        smL = np.sqrt(vxL * vxL + 1e-16) + c_iso
        smR = np.sqrt(vxR * vxR + 1e-16) + c_iso
        sm = 0.5 * (smL + smR + np.sqrt((smL - smR)**2 + 1e-16))
        Fi = 0.5 * (FL + FR) - 0.5 * sm[None, :] * (UR - UL)

        R[:4, 1:-1] = -(Fi[:, 1:] - Fi[:, :-1]) / dx_c[None, 1:-1]

        nn = np.maximum(U[0, 1:-1], 1e-10)
        vx = U[1, 1:-1] / nn
        vy = U[2, 1:-1] / nn
        vz = U[3, 1:-1] / nn

        dch = (hL / (hR * (hL + hR))) * ch[2:] + ((hR - hL) / (hL * hR)) * ch[1:-1] - (hR / (hL * (hL + hR))) * ch[:-2]
        R[1, 1:-1] += (tau / (1.0 + tau)) * nn * dch - nn * vy * s
        R[2, 1:-1] += nn * (vx * s + vz * c)
        R[3, 1:-1] += -nn * vy * c

        d2ch = ((ch[2:] - ch[1:-1]) / hR - (ch[1:-1] - ch[:-2]) / hL) / dx_c[1:-1]
        ni = np.exp(-np.clip(ch[1:-1], -20.0, 500.0))
        R[4, 1:-1] = (eps**2) * d2ch - (nn - ni)
        return R

    def build_banded_A(Y, R0, dtau, use_second_order=True):
        W = 2 if use_second_order else 1
        kl = ku = 5 * W + 4
        nvars = 5 * Nx
        ab = np.zeros((kl + ku + 1, nvars))
        period = 2 * W + 1
        for offset in range(period):
            nodes = np.arange(offset, Nx, period)
            for comp in range(5):
                Yp = Y.copy()
                h_eps = 1e-7 * np.maximum(np.abs(Y[comp, nodes]), 1.0)
                Yp[comp, nodes] += h_eps
                Rp = residual(Yp, use_second_order=use_second_order)
                dR = Rp - R0
                for shift in range(-W, W + 1):
                    tgt = nodes + shift
                    valid = (tgt >= 0) & (tgt < Nx)
                    if not np.any(valid):
                        continue
                    t_nodes = tgt[valid]
                    s_nodes = nodes[valid]
                    hs = h_eps[valid]
                    col = 5 * s_nodes + comp
                    for rc in range(5):
                        deriv = dR[rc, t_nodes] / hs
                        row = 5 * t_nodes + rc
                        ab[ku + row - col, col] = -deriv
        if dtau < 1e15:
            inv_dtau = 1.0 / dtau
            for comp in range(4):
                idx = 5 * np.arange(1, Nx - 1) + comp
                ab[ku, idx] += inv_dtau
        return kl, ku, ab

    # Initial guess
    Y = np.zeros((5, Nx))
    Y[0] = 1.0
    Y[1] = -M0 * c
    Y[2] = 0.0
    Y[3] = M0 * s
    l_sh = max(0.79 * (max(phi_w_Te, 0.5)**0.75) * lDe_reB, 2.0 * eps, 0.1)
    Y[4] = chi_w * np.exp(-x / l_sh)

    # Initial Poisson solve
    aL = (eps**2) / (hL * dx_c[1:-1])
    aR = (eps**2) / (hR * dx_c[1:-1])
    ch = Y[4].copy(); ch[0] = chi_w; ch[-1] = 0.0
    for _ in range(25):
        ni = np.exp(-np.clip(ch[1:-1], -20.0, 500.0))
        res_p = aR * (ch[2:] - ch[1:-1]) - aL * (ch[1:-1] - ch[:-2]) - (Y[0, 1:-1] - ni)
        if np.max(np.abs(res_p)) < 1e-11:
            break
        ab_p = np.zeros((3, Nx - 2))
        ab_p[0, 1:] = aR[:-1]
        ab_p[1, :] = -(aL + aR) - ni
        ab_p[2, :-1] = aL[1:]
        dch = solve_banded((1, 1), ab_p, -res_p)
        st = np.max(np.abs(dch))
        if st > 5.0:
            dch *= 5.0 / st
        ch[1:-1] += dch
    Y[4] = ch

    # Stage 1: 1st-order PTC to enter basin; Stage 2: 2nd-order Newton polish to < 1e-10
    for use_2nd, target_tol, max_it in [(False, 1e-8, 80), (True, 1e-10, 60)]:
        dtau = 0.03 if not use_2nd else 1.0
        R0 = residual(Y, use_second_order=use_2nd)
        norm0 = np.linalg.norm(R0)
        for _ in range(max_it):
            if np.max(np.abs(R0)) < target_tol:
                break
            kl, ku, ab = build_banded_A(Y, R0, dtau, use_second_order=use_2nd)
            dY = solve_banded((kl, ku), ab, R0.T.ravel())
            dY_2d = dY.reshape((Nx, 5)).T

            max_dn = np.max(np.abs(dY_2d[0]) / np.maximum(Y[0], 0.05))
            max_dch = np.max(np.abs(dY_2d[4]))
            alpha = min(1.0, 0.5 / max(max_dn, 1e-12), 8.0 / max(max_dch, 1e-12))

            accepted = False
            for _ in range(12):
                Y_try = Y + alpha * dY_2d
                if np.min(Y_try[0]) > 1e-5 and np.min(Y_try[4]) > -5.0 and np.max(Y_try[4]) < chi_w + 50.0:
                    R_try = residual(Y_try, use_second_order=use_2nd)
                    norm_try = np.linalg.norm(R_try)
                    if norm_try < norm0 or dtau < 0.2:
                        Y = Y_try
                        R0 = R_try
                        if norm_try < norm0:
                            ratio = norm0 / max(norm_try, 1e-15)
                            dtau = min(dtau * max(2.0, min(8.0, ratio)), 1e16)
                        else:
                            dtau = max(dtau * 0.5, 1e-4)
                        norm0 = norm_try
                        accepted = True
                        break
                alpha *= 0.5
            if not accepted:
                dtau = max(dtau * 0.25, 1e-5)

    n = Y[0]
    v = -Y[1] / n
    wy = Y[2] / n
    wz = Y[3] / n
    ch = Y[4]
    final_res = np.max(np.abs(residual(Y, use_second_order=True)))
    Gamma0 = M0 * c
    flux_err = np.max(np.abs(n * v - Gamma0)) / Gamma0
    B_val = 0.5 * (v**2 + wy**2 + wz**2) - (1.0 / (1.0 + tau)) * np.log(v / Gamma0) - (tau / (1.0 + tau)) * ch
    bern_err = np.max(np.abs(B_val - 0.5 * M0**2))
    return x, ch, n, v, wy, wz, eps, final_res, flux_err, bern_err


def solve_fluid_poisson_rk2_check(psi_deg, tau, beta_B, phi_w_Te=4.0, M0=1.02, L=20.0, Nx=320, n_steps=25000, cfl=0.40):
    """Independent time-dependent uniform-grid explicit RK2 MUSCL-Rusanov cross-check solver."""
    psi = np.deg2rad(psi_deg)
    c, s = np.cos(psi), np.sin(psi)
    eps = beta_B * np.sqrt(tau / (1.0 + tau))
    c_iso = 1.0 / np.sqrt(1.0 + tau)
    c_iso2 = c_iso**2
    chi_w = phi_w_Te / tau
    x = np.linspace(0.0, L, Nx)
    dx = x[1] - x[0]

    U = np.zeros((4, Nx))
    U[0] = 1.0; U[1] = -M0 * c; U[2] = 0.0; U[3] = M0 * s
    l_sh = max(0.79 * (phi_w_Te**0.75) * beta_B / np.sqrt(1.0 + tau), 2.0 * eps, 0.1)
    chi = chi_w * np.exp(-x / l_sh)

    m = Nx - 2; c2 = eps**2 / dx**2
    ab = np.zeros((3, m)); ab[0, 1:] = c2; ab[2, :-1] = c2

    def solve_p(n_arr, ch_g, nn_it=3):
        ch = ch_g.copy(); ch[0] = chi_w; ch[-1] = 0.0
        for _ in range(nn_it):
            ni = np.exp(-np.clip(ch[1:-1], -50.0, 500.0))
            d2 = (ch[2:] - 2.0 * ch[1:-1] + ch[:-2]) / dx**2
            rhs = (n_arr[1:-1] - ni) - (eps**2) * d2
            if np.max(np.abs(rhs)) < 1e-10:
                break
            ab[1, :] = -2.0 * c2 - ni
            dch = solve_banded((1, 1), ab, rhs)
            st = np.max(np.abs(dch))
            if st > 5.0:
                dch *= 5.0 / st
            ch[1:-1] += dch
        return ch

    chi = solve_p(U[0], chi, 15)
    R_min = -M0 * c

    def apply_bc(Ua):
        Ua[:, 0] = Ua[:, 1]
        ni_ = max(Ua[0, -2], 1e-6); uxi = Ua[1, -2] / ni_
        if abs(M0 * c) < c_iso:
            Rp = uxi + c_iso * np.log(ni_)
            uxb = 0.5 * (Rp + R_min); nb = np.exp((Rp - R_min) / (2.0 * c_iso))
        else:
            uxb = -M0 * c; nb = 1.0
        Ua[0, -1] = nb; Ua[1, -1] = nb * uxb; Ua[2, -1] = 0.0; Ua[3, -1] = nb * M0 * s

    def flx(Ua):
        nn = np.maximum(Ua[0], 1e-8)
        vx = Ua[1] / nn; vy = Ua[2] / nn; vz = Ua[3] / nn
        F = np.empty_like(Ua)
        F[0] = Ua[1]; F[1] = nn * vx**2 + c_iso2 * nn; F[2] = nn * vx * vy; F[3] = nn * vx * vz
        return F, vx

    def rhs(Ua, ch):
        dU = Ua[:, 1:] - Ua[:, :-1]
        a, b = dU[:, :-1], dU[:, 1:]
        sl = np.zeros_like(Ua)
        sl[:, 1:-1] = np.where(a * b > 0, np.sign(a) * np.minimum(np.abs(a), np.abs(b)), 0.0)
        UL = Ua[:, :-1] + 0.5 * sl[:, :-1]; UR = Ua[:, 1:] - 0.5 * sl[:, 1:]
        FL, vxL = flx(UL); FR, vxR = flx(UR)
        sm = np.maximum(np.abs(vxL) + c_iso, np.abs(vxR) + c_iso)
        Fi = 0.5 * (FL + FR) - 0.5 * sm[None, :] * (UR - UL)
        dUdt = np.zeros_like(Ua)
        dUdt[:, 1:-1] = -(Fi[:, 1:] - Fi[:, :-1]) / dx
        nn = np.maximum(Ua[0, 1:-1], 1e-8)
        vx = Ua[1, 1:-1] / nn; vy = Ua[2, 1:-1] / nn; vz = Ua[3, 1:-1] / nn
        dch = (ch[2:] - ch[:-2]) / (2.0 * dx)
        dUdt[1, 1:-1] += (tau / (1.0 + tau)) * nn * dch - nn * vy * s
        dUdt[2, 1:-1] += nn * (vx * s + vz * c)
        dUdt[3, 1:-1] += -nn * vy * c
        return dUdt

    for step in range(n_steps):
        nn = np.maximum(U[0], 1e-8)
        vmax = np.max(np.abs(U[1] / nn)) + c_iso
        dt = max(min(cfl * dx / vmax, 0.25 * beta_B, 0.2), 1e-5)
        k1 = rhs(U, chi); U1 = U + dt * k1; apply_bc(U1); ch1 = solve_p(U1[0], chi, 2)
        k2 = rhs(U1, ch1); Un = 0.5 * (U + U1 + dt * k2); apply_bc(Un); chn = solve_p(Un[0], ch1, 2)
        if step % 500 == 499:
            if np.max(np.abs(Un[0] - U[0])) / dt < 1e-5 and step > 4000:
                U, chi = Un, chn
                break
        U, chi = Un, chn
    n = U[0]
    return x, chi, n, -U[1] / n, U[2] / n, U[3] / n


def extract_sheath_edge_fluid(x, ch, n, v, wy, wz, beta_B, tau=0.03):
    """Linearly interpolated q = (n_e - n_i)/n_e = 5% sheath edge and presheath force ratio."""
    ni = np.exp(-np.clip(ch, -20.0, 500.0))
    q = (n - ni) / np.maximum(n, 1e-12)
    idx = np.where(q > 0.05)[0]
    i5 = idx[-1]
    if i5 < len(x) - 1 and q[i5] > 0.05 >= q[i5 + 1]:
        f = (q[i5] - 0.05) / (q[i5] - q[i5 + 1])
        x5 = x[i5] + f * (x[i5 + 1] - x[i5])
        ch5 = ch[i5] + f * (ch[i5 + 1] - ch[i5])
        v5 = v[i5] + f * (v[i5 + 1] - v[i5])
        wy5 = wy[i5] + f * (wy[i5 + 1] - wy[i5])
        wz5 = wz[i5] + f * (wz[i5 + 1] - wz[i5])
    else:
        x5, ch5, v5, wy5, wz5 = x[i5], ch[i5], v[i5], wy[i5], wz[i5]
    lDe = beta_B / np.sqrt(1.0 + tau)
    p_cand = np.where((q < 1e-3) & (ch > 0.01) & (np.arange(len(x)) > i5 + 5))[0]
    if len(p_cand) > 0:
        ip = p_cand[len(p_cand) // 3]
        dch = (ch[ip + 1] - ch[ip - 1]) / (x[ip + 1] - x[ip - 1])
        dn_n = (n[ip + 1] - n[ip - 1]) / ((x[ip + 1] - x[ip - 1]) * n[ip])
        fpe = (-(1.0 / (1.0 + tau)) * dn_n) / ((tau / (1.0 + tau)) * dch)
    else:
        fpe = np.nan
    dx5 = x[min(i5 + 1, len(x) - 1)] - x[i5]
    return x5, x5 / lDe, ch5, v5, wy5, wz5, fpe, dx5


# =============================================================================
# Suite 5 Helpers: 1D-3V Kinetic Boris-Orbit Boltzmann-Poisson
# =============================================================================

def run_kinetic_boris_poisson(psi_deg, tau, beta_B, phi_w_Te=3.0, L_re=7.0, Nx=240,
                              N_par=18, N_perp=14, N_phase=16, dt_wce=0.035, n_iter=35, vpar_cut=0.35):
    """Self-consistent 1D-3V kinetic Boris-orbit Vlasov + Boltzmann-ion Poisson solver."""
    psi = np.deg2rad(psi_deg); c, s = np.cos(psi), np.sin(psi)
    chi_w = phi_w_Te / tau; eps_re2 = tau * (beta_B ** 2)
    x_grid = np.linspace(0.0, L_re, Nx); dx = x_grid[1] - x_grid[0]

    vpar_1d = np.linspace(vpar_cut, 5.0, N_par)
    wpar_1d = np.exp(-0.5 * vpar_1d**2); wpar_1d /= np.sum(wpar_1d)
    lam_C = tau * np.sum(wpar_1d / vpar_1d**2)
    vpar_mean = np.sum(wpar_1d * vpar_1d)
    vperp_1d = np.linspace(0.12, 4.6, N_perp)
    wperp_1d = vperp_1d * np.exp(-0.5 * vperp_1d**2); wperp_1d /= np.sum(wperp_1d)
    ph_1d = (np.arange(N_phase) + 0.5) * (2.0 * np.pi / N_phase)

    VP, VR, PH = np.meshgrid(vpar_1d, vperp_1d, ph_1d, indexing='ij')
    WP, WR, WPH = np.meshgrid(wpar_1d, wperp_1d, np.full(N_phase, 1.0 / N_phase), indexing='ij')
    vp0 = VP.ravel(); vr0 = VR.ravel(); ph0 = PH.ravel()
    w_flux = (WP * WR * WPH).ravel() * vp0 * c

    x0 = L_re + vr0 * s + 0.15 + vr0 * s * np.sin(ph0)
    v1_0 = vr0 * np.cos(ph0); v2_0 = vr0 * np.sin(ph0)
    vx0 = v1_0 * s - vp0 * c; vy0 = v2_0; vz0 = v1_0 * c + vp0 * s

    tx = 0.5 * dt_wce * c; tz = -0.5 * dt_wce * s; t2 = tx * tx + tz * tz
    sx = 2.0 * tx / (1.0 + t2); sz = 2.0 * tz / (1.0 + t2)

    l_sh = max(0.79 * (phi_w_Te**0.75) * beta_B, 2.0 * np.sqrt(eps_re2), 0.15)
    chi = chi_w * np.exp(-x_grid / l_sh)

    def push(chi_arr):
        dchi_dx = np.gradient(chi_arr, dx); dchi_dx[-1] = 0.0
        x = x0.copy(); vx = vx0.copy(); vy = vy0.copy(); vz = vz0.copy()
        alive = np.ones(len(x), dtype=bool)
        ne = np.zeros(Nx); nvx = np.zeros(Nx); nvy = np.zeros(Nx); nvz = np.zeros(Nx)
        max_steps = min(int((L_re + 6.0) / (vpar_cut * c * dt_wce)) + 300, 18000)
        for _ in range(max_steps):
            if not np.any(alive):
                break
            xa = x[alive]; vxa = vx[alive]; vya = vy[alive]; vza = vz[alive]; wa = w_flux[alive]
            in_dom = (xa >= 0.0) & (xa < L_re)
            ax = np.zeros_like(xa)
            if np.any(in_dom):
                xi_in = xa[in_dom] / dx; j = xi_in.astype(np.int64); frac = xi_in - j
                w_dt = wa[in_dom] * (dt_wce / dx)
                w0 = w_dt * (1.0 - frac); w1 = w_dt * frac
                vxi = vxa[in_dom]; vyi = vya[in_dom]; vzi = vza[in_dom]
                ne  += np.bincount(j, weights=w0, minlength=Nx) + np.bincount(j + 1, weights=w1, minlength=Nx)
                nvx += np.bincount(j, weights=w0 * vxi, minlength=Nx) + np.bincount(j + 1, weights=w1 * vxi, minlength=Nx)
                nvy += np.bincount(j, weights=w0 * vyi, minlength=Nx) + np.bincount(j + 1, weights=w1 * vyi, minlength=Nx)
                nvz += np.bincount(j, weights=w0 * vzi, minlength=Nx) + np.bincount(j + 1, weights=w1 * vzi, minlength=Nx)
                ax[in_dom] = tau * ((1.0 - frac) * dchi_dx[j] + frac * dchi_dx[j + 1])
            vxm = vxa + 0.5 * dt_wce * ax
            vxp = vxm + vya * tz; vyp = vya + vza * tx - vxm * tz; vzp = vza - vya * tx
            vx_n = vxm + vyp * sz + 0.5 * dt_wce * ax
            vy_n = vya + vzp * sx - vxp * sz
            vz_n = vza - vyp * sx
            x_n = xa + vx_n * dt_wce
            still = x_n > 0.0
            idx_a = np.where(alive)[0]
            x[idx_a] = x_n; vx[idx_a] = vx_n; vy[idx_a] = vy_n; vz[idx_a] = vz_n
            alive[idx_a[~still]] = False
        ne[0] *= 2.0; nvx[0] *= 2.0; nvy[0] *= 2.0; nvz[0] *= 2.0
        ne[-1] *= 2.0; nvx[-1] *= 2.0; nvy[-1] *= 2.0; nvz[-1] *= 2.0
        return ne, nvx, nvy, nvz

    ne0, _, _, _ = push(np.zeros(Nx))
    nf = np.mean(ne0[int(0.82 * Nx):Nx - 2])
    m = Nx - 2; ab = np.zeros((3, m))
    ab[0, 1:] = eps_re2 / dx**2; ab[2, :-1] = eps_re2 / dx**2
    diff = 1.0
    for it in range(n_iter):
        ne, nvx, nvy, nvz = push(chi)
        ne /= nf; nvx /= nf; nvy /= nf; nvz /= nf
        ni = np.exp(-np.clip(chi, -50.0, 500.0))
        d2chi = (chi[2:] - 2.0 * chi[1:-1] + chi[:-2]) / dx**2
        rhs = (ne[1:-1] - ni[1:-1]) - eps_re2 * d2chi
        ab[1, :] = -2.0 * eps_re2 / dx**2 - ni[1:-1]
        dchi_in = solve_banded((1, 1), ab, rhs)
        st = np.max(np.abs(dchi_in))
        omega = min(0.45, 1.5 / max(st, 1e-9))
        chi[1:-1] += omega * dchi_in
        chi[0] = chi_w; chi[-1] = 0.0
        diff = np.max(np.abs(rhs))
        if diff < 2e-4 and it > 5:
            break
    ux = nvx / np.maximum(ne, 1e-12); uy = nvy / np.maximum(ne, 1e-12); uz = nvz / np.maximum(ne, 1e-12)
    return x_grid, chi, ne, ux, uy, uz, nf, diff, lam_C, vpar_mean


def extract_sheath_edge_kinetic(xg, ch, ne, ux, uy, beta_B):
    """Linearly interpolated q = (n_e - n_i)/n_e = 5% sheath edge for kinetic profiles."""
    ni = np.exp(-np.clip(ch, -50.0, 500.0))
    q = (ne - ni) / np.maximum(ne, 1e-12)
    below = np.where(q < 0.05)[0]
    i5 = max(0, below[0] - 1) if len(below) > 0 else len(xg) - 1
    if i5 < len(xg) - 1 and q[i5] >= 0.05 > q[i5 + 1]:
        f = (q[i5] - 0.05) / (q[i5] - q[i5 + 1])
        x5 = xg[i5] + f * (xg[i5 + 1] - xg[i5])
        ch5 = ch[i5] + f * (ch[i5 + 1] - ch[i5])
        ux5 = abs(ux[i5] + f * (ux[i5 + 1] - ux[i5]))
        uy5 = uy[i5] + f * (uy[i5 + 1] - uy[i5])
    else:
        x5, ch5, ux5, uy5 = xg[i5], ch[i5], abs(ux[i5]), uy[i5]
    return x5, x5 / beta_B, ch5, ux5, uy5


# =============================================================================
# Suite 6 Helper: 3D Magnetized-Ion Boris-Orbit Vlasov Check
# =============================================================================

def test_ion_boltzmann_3d(psi_deg, chi_w, rho_i_over_rho_e, N_samples=12000):
    """Backward-in-time 3D magnetized-ion Boris orbits verifying Boltzmann ion density."""
    psi = np.deg2rad(psi_deg); c, s = np.cos(psi), np.sin(psi)
    R = rho_i_over_rho_e

    def chi_fn(x):
        return 0.8 * np.exp(-x / 1.5) + (chi_w - 0.8) * np.exp(-x / 0.25)

    def dchi_fn(x):
        return -(0.8 / 1.5) * np.exp(-x / 1.5) - ((chi_w - 0.8) / 0.25) * np.exp(-x / 0.25)

    rng = np.random.default_rng(42)
    dt_b = -0.05
    tx = 0.5 * dt_b * (-c / R); tz = 0.5 * dt_b * (+s / R)
    t2 = tx * tx + tz * tz
    sx = 2.0 * tx / (1.0 + t2); sz = 2.0 * tz / (1.0 + t2)

    out = []
    for x_eval in [0.5, 1.0, 2.0]:
        vx = rng.standard_normal(N_samples)
        vy = rng.standard_normal(N_samples)
        vz = rng.standard_normal(N_samples)
        E_tot = 0.5 * (vx**2 + vy**2 + vz**2) + chi_fn(x_eval)
        can_hit = E_tot >= chi_w
        hit = np.zeros(N_samples, dtype=bool)
        if np.any(can_hit):
            xc = np.full(np.sum(can_hit), x_eval)
            vxc, vyc, vzc = vx[can_hit].copy(), vy[can_hit].copy(), vz[can_hit].copy()
            hc = np.zeros(len(xc), dtype=bool)
            active = np.ones(len(xc), dtype=bool)
            for _ in range(400):
                if not np.any(active):
                    break
                xa, vxa, vya, vza = xc[active], vxc[active], vyc[active], vzc[active]
                ax = -dchi_fn(np.maximum(xa, 0.0))
                vxm = vxa + 0.5 * dt_b * ax
                vxp = vxm + vya * tz; vyp = vya + vza * tx - vxm * tz; vzp = vza - vya * tx
                vxn = vxm + vyp * sz + 0.5 * dt_b * ax
                vyn = vya + vzp * sx - vxp * sz
                vzn = vza - vyp * sx
                xn = xa + vxn * dt_b
                idx_a = np.where(active)[0]
                xc[idx_a] = xn; vxc[idx_a] = vxn; vyc[idx_a] = vyn; vzc[idx_a] = vzn
                hit_now = xn <= 0.0; esc_now = xn > 25.0
                hc[idx_a[hit_now]] = True
                active[idx_a[hit_now | esc_now]] = False
            hit[can_hit] = hc
        fb = 1.0 - np.mean(hit)
        eta = max(chi_w - chi_fn(x_eval), 0.0)
        I_1d = 0.5 * (1.0 + erf(np.sqrt(eta)))
        out.append((x_eval, fb, I_1d))
    return out


# =============================================================================
# Main Verification Suites
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 94)
    print("PC-001763 VERIFICATION SUITE (REVISED): Magnetic Presheath at an Electron-Collecting Electrode")
    print("=" * 94)

    # -------------------------------------------------------------------------
    # SUITE 1: Physical Scale Hierarchy & Consistent Magnetization Regimes
    # -------------------------------------------------------------------------
    print("\n[Suite 1] Physical Scale Hierarchy & Consistent Three-Regime Magnetization Classification")
    print("  Regime boundaries: I: beta_B < 0.3 | II: 0.3 <= beta_B < sqrt(1+1/tau) (eps_emps < 1) | III: eps_emps >= 1")
    e_c = 1.602176634e-19
    eps0 = 8.8541878128e-12
    me = 9.1093837015e-31
    mp = 1.67262192369e-27

    cases = [
        ("Scheiner 2015 He, B=10 G",     5e14,  1.64, 0.048, 4.0,  1e-3, "I"),
        ("Scheiner 2015 He, B=50 G",     5e14,  1.64, 0.048, 4.0,  5e-3, "II"),
        ("Scheiner 2015 He, B=200 G",    5e14,  1.64, 0.048, 4.0,  2e-2, "II"),
        ("Scheiner 2015 He, B=500 G",    5e14,  1.64, 0.048, 4.0,  5e-2, "III"),
        ("Lab Ar ICP, n=1e16, B=50 G",   1e16,  2.0,  0.05,  40.0, 5e-3, "I"),
        ("Lab Ar ICP, n=1e16, B=200 G",  1e16,  2.0,  0.05,  40.0, 2e-2, "II"),
        ("Lab Ar ICP, n=1e16, B=1000 G", 1e16,  2.0,  0.05,  40.0, 0.1,  "II"),
        ("Lab Ar ICP, n=1e16, B=2500 G", 1e16,  2.0,  0.05,  40.0, 0.25, "III"),
        ("Tokamak Div D, 1e20, B=2 T",   1e20, 10.0, 10.0,   2.0,  2.0,  "II"),
        ("Tokamak SOL D, 1e19, B=2 T",   1e19, 20.0, 20.0,   2.0,  2.0,  "III"),
    ]
    print(f"  {'Case':30s} | {'beta_B':>6s} | {'sqrt(1+1/t)':>11s} | {'eps_e':>6s} | {'lDe(mm)':>7s} | {'lDi(mm)':>7s} | {'reB(mm)':>7s} | {'ri/reB':>6s} | Reg")
    for name, n, Te, Ti, A, B, expected_reg in cases:
        mi = A * mp
        tau = Ti / Te
        wpe = np.sqrt(n * e_c**2 / (eps0 * me))
        wce = e_c * B / me
        wci = e_c * B / mi
        beta_B = wce / wpe
        beta_crit = np.sqrt(1.0 + 1.0 / tau)
        lDe = np.sqrt(eps0 * Te * e_c / (n * e_c**2))
        lDi = np.sqrt(eps0 * Ti * e_c / (n * e_c**2))
        reB = np.sqrt((Te + Ti) * e_c / me) / wce
        ri = np.sqrt(Ti * e_c / mi) / wci
        eps_e = lDi / reB
        assert abs(eps_e - beta_B * np.sqrt(tau / (1.0 + tau))) < 1e-12
        assert abs(eps_e - beta_B / beta_crit) < 1e-12
        assert abs(ri / reB - np.sqrt((mi / me) * tau / (1.0 + tau))) < 1e-10
        assert ri / reB > 10.0
        reg = classify_regime(beta_B, tau)
        assert reg == expected_reg, f"{name}: got {reg}, expected {expected_reg}"
        print(f"  {name:30s} | {beta_B:6.3f} | {beta_crit:11.3f} | {eps_e:6.4f} | {lDe*1e3:7.4f} | {lDi*1e3:7.4f} | {reB*1e3:7.4f} | {ri/reB:6.1f} | {reg}")
    print("  [PASS] Suite 1: All scale-separation identities and consistent regime boundaries verified.")

    # -------------------------------------------------------------------------
    # SUITE 2: Quasineutral Isothermal Fluid Theory, 1D Limit, & Eigenmodes
    # -------------------------------------------------------------------------
    print("\n[Suite 2] Quasineutral Fluid Theory, 1D Field-Aligned Limit, & Linearized Non-Neutral Eigenmodes")
    print(f"  {'psi':>5s} | {'chi_s':>7s} | {'wy_s':>7s} | {'wz_s':>7s} | {'w_par':>7s} | {'d90/reB':>7s} | {'sqrt(2chi)':>10s} | {'C3=R/chi^3':>10s}")
    for psi_deg in [10, 30, 45, 60, 75, 85, 89]:
        psi = np.deg2rad(psi_deg)
        c, s = np.cos(psi), np.sin(psi)
        chi_s = np.log(1.0 / c)
        Rs = R_fluid(chi_s, psi, 1.0)
        wy_s = -np.sqrt(Rs)
        wz_s = 2.0 * np.tan(psi / 2.0)
        w_par = c + wz_s * s
        assert abs(w_par - (2.0 - c)) < 1e-12
        assert abs(Rs - (2.0 * chi_s - 4.0 * np.tan(psi / 2.0)**2)) < 1e-12
        c3 = R_fluid(1e-5, psi, 1.0) / (1e-5)**3
        assert abs(c3 - 2.0 / 3.0) < 2e-3
        d90, _ = quad(lambda u: (1.0 - c**2 * np.exp(2.0 * u)) / (s * np.sqrt(R_fluid(u, psi, 1.0))), 0.1 * chi_s, chi_s, limit=200)
        print(f"  {psi_deg:5d} | {chi_s:7.4f} | {wy_s:7.4f} | {wz_s:7.4f} | {w_par:7.4f} | {d90:7.4f} | {np.sqrt(2*chi_s):10.4f} | {c3:10.6f}")

    # Pure 1D field-aligned (beta_B -> inf) and unmagnetized Bohm-entry (beta_B -> 0) q=5% sheath baselines
    ch1d_fl_003, v1d_fl_003, _, v0_1d_003, wz0_1d_003 = field_aligned_fluid_sheath_5pct(60.0, 0.03, 4.0, 1.02)
    ch1d_fl_100, v1d_fl_100, _, v0_1d_100, wz0_1d_100 = field_aligned_fluid_sheath_5pct(60.0, 1.00, 4.0, 1.02)
    ch1d_kin_003, ux1d_kin_003, ux0_k1d, uz0_k1d = field_aligned_kinetic_sheath_5pct(60.0, 0.03, 3.0, 0.35, 18)
    v_unmag_of_dchi = lambda d: brentq(lambda v: 0.5 * (v**2 - 1.0) - (1.0 / 1.03) * np.log(v) - (0.03 / 1.03) * d, 1.0, 10.0)
    dchi_unmag_5 = brentq(lambda d: 1.0 - v_unmag_of_dchi(d) * np.exp(-d) - 0.05, 1e-6, 2.0)
    v_unmag_5 = v_unmag_of_dchi(dchi_unmag_5)
    print(f"  Unmagnetized Bohm-entry q=5% offset (tau=0.03, beta_B->0): dchi_unmag(5%)=+{dchi_unmag_5:.4f}, v_unmag(5%)={v_unmag_5:.4f}")
    print(f"  1D field-aligned fluid limit (psi=60, M0=1.02, tau=0.03): chi_1D(5%)={ch1d_fl_003:.4f}, v_1D(5%)={v1d_fl_003:.4f}, v0={v0_1d_003:.3f}, wz0={wz0_1d_003:.3f}")
    print(f"  1D field-aligned fluid limit (psi=60, M0=1.02, tau=1.00): chi_1D(5%)={ch1d_fl_100:.4f}, v_1D(5%)={v1d_fl_100:.4f}, v0={v0_1d_100:.3f}, wz0={wz0_1d_100:.3f}")
    print(f"  1D field-aligned kinetic limit (psi=60, tau=0.03, cut=0.35): chi_1D(5%)={ch1d_kin_003:.4f}, |ux_1D(5%)|={ux1d_kin_003:.4f}, |ux0|={ux0_k1d:.3f}, uz0={uz0_k1d:.3f}")

    # Linearized non-neutral eigenvalues across Regimes I, II, III at psi=60, tau=0.03, M0=1.05
    ev_02, lam_qn, _ = linearized_fluid_eigenvalues(60.0, 0.03, 0.20, M0=1.05)
    ev_20, _, _ = linearized_fluid_eigenvalues(60.0, 0.03, 2.00, M0=1.05)
    ev_60, _, _ = linearized_fluid_eigenvalues(60.0, 0.03, 6.00, M0=1.05)
    ev_10, _, _ = linearized_fluid_eigenvalues(60.0, 0.03, 10.0, M0=1.05)
    slow_02 = np.max(ev_02[ev_02.real < -1e-6].real)
    slow_20 = np.max(ev_20[ev_20.real < -1e-6].real)
    slow_60 = np.max(ev_60[ev_60.real < -1e-6].real)
    slow_10 = np.max(ev_10[ev_10.real < -1e-6].real)
    assert abs(slow_02 - lam_qn) / abs(lam_qn) < 1e-3
    assert abs(slow_20 - lam_qn) / abs(lam_qn) < 5e-3
    assert abs(slow_60 - lam_qn) / abs(lam_qn) > 0.02   # noticeable departure once eps_emps > 1
    assert abs(slow_10 - lam_qn) / abs(lam_qn) > 0.05
    ev_osc, _, _ = linearized_fluid_eigenvalues(20.0, 0.03, 0.10, M0=1.05)
    assert np.max(np.abs(ev_osc.imag)) > 100.0
    print(f"  Linearized slow mode vs QN ({lam_qn:.4f}): bB=0.2->{slow_02:.4f}, bB=2.0->{slow_20:.4f}, bB=6.0(eps=1.02)->{slow_60:.4f}, bB=10.0->{slow_10:.4f}")
    print(f"  Sub-Bohm oscillatory window (psi=20, v_iso<v0<1): max |Im(lam)| = {np.max(np.abs(ev_osc.imag)):.1f}")
    print("  [PASS] Suite 2: Fluid Chodura/Bohm identities, 1D field-aligned limits, and 5-mode dispersion verified.")

    # -------------------------------------------------------------------------
    # SUITE 3: Collisionless Kinetic (tau -> 0) Helix-Scraping & Stress Tensor
    # -------------------------------------------------------------------------
    print("\n[Suite 3] Collisionless Kinetic (tau -> 0) Helix-Scraping Theory & Stress Balance")
    c1_exact, _ = quad(missing_fraction, 0.0, 1.0, epsabs=1e-11, epsrel=1e-11, limit=200)
    psi_cross = brentq(lambda p: ne0_exact_1d(p) - np.cos(np.deg2rad(p)), 60.0, 80.0)
    g34_fac = gamma(0.75)**2 / np.pi
    assert abs(c1_exact - 0.5195092944) < 1e-7
    assert abs(psi_cross - 70.6555) < 1e-3
    assert abs(ne0_exact_1d(89.5) / (g34_fac * np.sqrt(np.deg2rad(0.5))) - 1.0) < 0.01
    print(f"  Small-psi linear slope c1 = {c1_exact:.10f}")
    print(f"  Kinetic-fluid crossover angle psi_cross = {psi_cross:.4f} deg (alpha = {90-psi_cross:.4f} deg)")

    x_prof = np.concatenate([[0.0], np.linspace(0.01, 5.5, 275)])
    print(f"  {'psi':>4s} | {'ne0_1D':>7s} {'ne0_3D':>7s} | {'chi_kin':>7s} {'chi_fl':>7s} | {'|ux(0)|':>7s} {'uy(0)':>7s} {'uz(0)':>7s} | {'d90/re':>6s} {'d90/sin':>7s} | {'ferr':>7s}")
    d_over_sin_list = []
    for psi_deg in [10, 30, 45, 60, 75, 85, 89]:
        ne0_1d = ne0_exact_1d(psi_deg)
        p = compute_kinetic_profiles(psi_deg, x_prof, n_vpar=90, n_vperp=65, n_phi=160)
        psi = np.deg2rad(psi_deg)
        chi_k = -np.log(ne0_1d)
        chi_f = np.log(1.0 / np.cos(psi))
        ferr = np.max(np.abs(p['Gamma'] - p['Gamma'][-1])) / abs(p['Gamma'][-1])
        assert abs(p['ne'][0] - ne0_1d) < 3e-3
        assert ferr < 2e-2
        d90 = np.interp(0.1 * p['chi'][0], p['chi'][::-1], x_prof[::-1])
        dos = d90 / np.sin(psi)
        if psi_deg <= 85:
            d_over_sin_list.append(dos)
        print(f"  {psi_deg:4d} | {ne0_1d:7.4f} {p['ne'][0]:7.4f} | {chi_k:7.4f} {chi_f:7.4f} | {abs(p['ux'][0]):7.4f} {p['uy'][0]:7.4f} {p['uz'][0]:7.4f} | {d90:6.3f} {dos:7.3f} | {ferr:7.1e}")
    assert np.min(d_over_sin_list) > 2.10 and np.max(d_over_sin_list) < 2.28

    xg_s = np.linspace(0.0, 3.0, 301)
    dx_s = xg_s[1] - xg_s[0]
    ps = compute_kinetic_profiles(60.0, xg_s, n_vpar=110, n_vperp=75, n_phi=180)
    s60, c60 = np.sin(np.deg2rad(60.0)), np.cos(np.deg2rad(60.0))
    dFxx = np.gradient(ps['ne'] * ps['ux']**2 + ps['Pxx'], dx_s)
    dFxy = np.gradient(ps['ne'] * ps['ux'] * ps['uy'] + ps['Pxy'], dx_s)
    res_x = dFxx + ps['ne'] * ps['uy'] * s60
    res_y = dFxy - ps['ne'] * (ps['ux'] * s60 + ps['uz'] * c60)
    k01 = int(round(0.10 / dx_s))
    Txx_01 = ps['Pxx'][k01] / ps['ne'][k01]
    dPxy_01 = np.gradient(ps['Pxy'], dx_s)[k01]
    dnuxuy_01 = np.gradient(ps['ne'] * ps['ux'] * ps['uy'], dx_s)[k01]
    assert abs(res_x[k01]) < 0.015 and abs(res_y[k01]) < 0.015
    assert Txx_01 < 0.55 and abs(dPxy_01) > 4.0 * abs(dnuxuy_01)
    print(f"  Momentum balance at psi=60, x=0.10 re: Txx/Te={Txx_01:.3f}, dPxy={dPxy_01:+.4f} vs d(nuxuy)={dnuxuy_01:+.4f}, res_x={res_x[k01]:+.4f}, res_y={res_y[k01]:+.4f}")
    print("  [PASS] Suite 3: Kinetic 1D integral, universal d90~2.2*re*sin(psi), and gyroviscous stress balance verified.")

    # -------------------------------------------------------------------------
    # SUITE 4: Converged Non-Neutral 1D-3V Fluid-Poisson (PTC/Newton + Convergence)
    # -------------------------------------------------------------------------
    print("\n[Suite 4] Converged Non-Neutral 1D-3V Fluid-Poisson Verification (Stretched-Grid PTC/Newton, M0=1.02)")
    chi_qn60 = np.log(1.0 / (1.02 * np.cos(np.deg2rad(60.0))))

    print("  4a. Magnetization sweep (psi=60 deg, tau=0.03, e*phi_w/Te=4.0, Nx=800; Regimes I -> II -> III):")
    print(f"  {'beta_B':>6s} {'eps':>6s} {'Reg':>3s} | {'x_5%':>5s} {'x/lDe':>5s} | {'chi(5%)':>7s} {'f_ps':>5s} {'v(5%)':>6s} {'wy(5%)':>7s} {'wz(5%)':>6s} | {'Fp/Fe':>5s} | {'v(0)':>5s} {'wz(0)':>5s} | {'res':>7s} {'berr':>7s}")
    v5_seq, chi5_seq, fps_seq = [], [], []
    ref_4a = {}
    for beta_B in [0.05, 0.10, 0.20, 0.30, 0.50, 1.00, 2.00, 3.00, 6.00]:
        L_b = max(40.0, 20.0 * beta_B + 25.0)
        x, ch, n, v, wy, wz, eps, res, ferr, berr = solve_fluid_poisson_ptc(
            60.0, 0.03, beta_B, phi_w_Te=4.0, M0=1.02, L=L_b, Nx=800
        )
        x5, xl, ch5, v5, wy5, wz5, fpe, dx5 = extract_sheath_edge_fluid(x, ch, n, v, wy, wz, beta_B, 0.03)
        f_ps = (ch5 - ch1d_fl_003) / (chi_qn60 - ch1d_fl_003)
        reg = classify_regime(beta_B, 0.03)
        assert res < 1e-9 and ferr < 5e-5 and berr < 1e-3 and dx5 / eps < 0.30
        v5_seq.append(v5); chi5_seq.append(ch5); fps_seq.append(f_ps)
        ref_4a[beta_B] = (ch5, v5, wy5, wz5, xl, L_b)
        fpe_str = f"{fpe:5.2f}" if np.isfinite(fpe) else "   -- "
        print(f"  {beta_B:6.2f} {eps:6.4f} {reg:>3s} | {x5:5.2f} {xl:5.3f} | {ch5:7.4f} {f_ps:5.2f} {v5:6.4f} {wy5:+7.4f} {wz5:6.4f} | {fpe_str:>5s} | {v[0]:5.3f} {wz[0]:5.3f} | {res:7.1e} {berr:7.1e}")
    assert all(v5_seq[i] > v5_seq[i + 1] for i in range(len(v5_seq) - 1))
    assert all(chi5_seq[i] > chi5_seq[i + 1] for i in range(len(chi5_seq) - 1))
    assert fps_seq[1] > 0.95 and fps_seq[2] > 0.88   # Regime I (beta_B = 0.10, 0.20)
    assert fps_seq[-1] < 0.10                        # Regime III (beta_B = 6.00, eps = 1.024)
    assert abs(v[0] / wz[0] - 1.0 / np.sqrt(3.0)) < 0.01  # Wall aligned with B in Regime III

    print("  4b. Bias-independence check at fixed beta_B=1.0 (Regime II, psi=60, tau=0.03, Nx=800, L=45):")
    v_bias, ch_bias = [], []
    for pw in [0.5, 4.0, 10.0]:
        x, ch, n, v, wy, wz, eps, res, ferr, berr = solve_fluid_poisson_ptc(
            60.0, 0.03, 1.0, phi_w_Te=pw, M0=1.02, L=45.0, Nx=800
        )
        x5, xl, ch5, v5, wy5, wz5, _, _ = extract_sheath_edge_fluid(x, ch, n, v, wy, wz, 1.0, 0.03)
        assert res < 1e-9 and ferr < 5e-5 and berr < 1.5e-3
        v_bias.append(v5); ch_bias.append(ch5)
        print(f"    e*phi_w/Te={pw:4.1f} | x_5%={x5:5.2f} ({xl:5.3f} lDe), chi(5%)={ch5:.4f}, v(5%)={v5:.4f}, wy(5%)={wy5:+.4f}, wz(5%)={wz5:.4f} | res={res:.1e}")
    assert (max(v_bias) - min(v_bias)) / v_bias[1] < 1e-3
    assert (max(ch_bias) - min(ch_bias)) / ch_bias[1] < 1e-3

    print("  4c. Angle sweep in Regime I at beta_B=0.12 (eps=0.0205) and deep Regime I at beta_B=0.03 (eps=0.0051):")
    ref_4c = {}
    for beta_B in [0.12, 0.03]:
        print(f"    --- beta_B = {beta_B:.2f} (Regime {classify_regime(beta_B, 0.03)}, Nx=800, L=45) ---")
        for psi_deg in [40.0, 60.0, 75.0]:
            psi = np.deg2rad(psi_deg); c, s = np.cos(psi), np.sin(psi)
            chi_qn = np.log(1.0 / (1.02 * c))
            wz_qn = (1.02 + 1.0 / 1.02 - np.exp(-chi_qn) / 1.02 - 1.02 * c**2 * np.exp(chi_qn)) / s
            x, ch, n, v, wy, wz, eps, res, ferr, berr = solve_fluid_poisson_ptc(
                psi_deg, 0.03, beta_B, phi_w_Te=4.0, M0=1.02, L=45.0, Nx=800
            )
            x5, xl, ch5, v5, wy5, wz5, _, _ = extract_sheath_edge_fluid(x, ch, n, v, wy, wz, beta_B, 0.03)
            assert res < 1e-9 and ferr < 5e-5 and berr < 1e-3
            assert abs(wz5 - wz_qn) / wz_qn < 0.01
            if beta_B == 0.12:
                ref_4c[psi_deg] = (ch5, v5, wz5, xl)
            print(f"      psi={psi_deg:4.0f} | chi_qn={chi_qn:.4f}, chi(5%)={ch5:.4f} | wz_qn={wz_qn:.4f}, wz(5%)={wz5:.4f} | v(5%)={v5:.4f}, wy(5%)={wy5:+.4f} | x_5%/lDe={xl:.3f} | bB_s={beta_B/np.sqrt(c):.3f}")

    print("  4d. Cross-tau regime-boundary check at tau=1.0 (sqrt(1+1/tau)=1.414, psi=60, e*phi_w/Te=4.0, Nx=800):")
    fps_tau1 = {}
    for label, beta_B in [("Regime I  (bB=0.100)", 0.100), ("Tok Div D (bB=0.624)", 0.624), ("Tok SOL D (bB=2.000)", 2.000)]:
        L_b = max(40.0, 20.0 * beta_B + 25.0)
        x, ch, n, v, wy, wz, eps, res, ferr, berr = solve_fluid_poisson_ptc(
            60.0, 1.0, beta_B, phi_w_Te=4.0, M0=1.02, L=L_b, Nx=800
        )
        x5, xl, ch5, v5, wy5, wz5, _, _ = extract_sheath_edge_fluid(x, ch, n, v, wy, wz, beta_B, 1.0)
        f_ps = (ch5 - ch1d_fl_100) / (chi_qn60 - ch1d_fl_100)
        reg = classify_regime(beta_B, 1.0)
        assert res < 1e-9 and ferr < 5e-5 and berr < 1e-3
        fps_tau1[beta_B] = f_ps
        print(f"    {label} | eps={eps:.4f} Reg={reg:>3s} | x/lDe={xl:.3f} chi(5%)={ch5:.4f} f_ps={f_ps:.2f} v(5%)={v5:.4f} wy(5%)={wy5:+.4f} | v0/wz0={v[0]/wz[0]:.3f}")
    assert fps_tau1[0.100] > 0.95  # Regime I
    assert 0.30 < fps_tau1[0.624] < 0.50  # Tokamak Div D is transitional Regime II (NOT III!)
    assert fps_tau1[2.000] < 0.10  # Tokamak SOL D is Regime III

    print("  4e. Explicit grid-resolution (Nx=400->800->1600), domain-length (L->1.5L), & explicit-RK2 cross-check:")
    conv_targets = [
        ("4c psi=40 bB=0.12", 40.0, 0.03, 0.12, 45.0),
        ("4a psi=60 bB=0.10", 60.0, 0.03, 0.10, 40.0),
        ("4c psi=75 bB=0.12", 75.0, 0.03, 0.12, 45.0),
        ("4a psi=60 bB=6.00", 60.0, 0.03, 6.00, 145.0),
    ]
    for label, psi_d, tau_c, bB_c, L_base in conv_targets:
        vals = {}
        for tag, L_c, Nx_c in [("N400", L_base, 400), ("N800", L_base, 800), ("N1600", L_base, 1600), ("L1.5x", 1.5 * L_base, 800)]:
            x, ch, n, v, wy, wz, eps, res, ferr, berr = solve_fluid_poisson_ptc(psi_d, tau_c, bB_c, 4.0, 1.02, L=L_c, Nx=Nx_c)
            _, _, ch5, v5, _, _, _, _ = extract_sheath_edge_fluid(x, ch, n, v, wy, wz, bB_c, tau_c)
            assert res < 1e-9
            vals[tag] = (ch5, v5)
        d_chi_h = abs(vals["N800"][0] - vals["N1600"][0]) / vals["N1600"][0]
        d_v_h = abs(vals["N800"][1] - vals["N1600"][1]) / vals["N1600"][1]
        d_chi_L = abs(vals["N800"][0] - vals["L1.5x"][0]) / vals["N800"][0]
        d_v_L = abs(vals["N800"][1] - vals["L1.5x"][1]) / vals["N800"][1]
        assert d_chi_h < 2e-3 and d_v_h < 1e-3 and d_chi_L < 2e-3 and d_v_L < 1e-3
        print(f"    {label:18s} | chi: N400={vals['N400'][0]:.5f}, N800={vals['N800'][0]:.5f}, N1600={vals['N1600'][0]:.5f}, L1.5x={vals['L1.5x'][0]:.5f} (dh={d_chi_h:.2e}, dL={d_chi_L:.2e})")
        print(f"    {'':18s} |   v: N400={vals['N400'][1]:.5f}, N800={vals['N800'][1]:.5f}, N1600={vals['N1600'][1]:.5f}, L1.5x={vals['L1.5x'][1]:.5f} (dh={d_v_h:.2e}, dL={d_v_L:.2e})")

    # Independent time-dependent uniform-grid explicit RK2 cross-check at psi=60, beta_B=0.50
    xt, cht, nt, vt, wyt, wzt = solve_fluid_poisson_rk2_check(60.0, 0.03, 0.50, 4.0, 1.02, L=20.0, Nx=320, n_steps=25000)
    _, xlt, ch5t, v5t, wy5t, wz5t, _, _ = extract_sheath_edge_fluid(xt, cht, nt, vt, wyt, wzt, 0.50, 0.03)
    ch_ref, v_ref, wy_ref, wz_ref, xl_ref, _ = ref_4a[0.50]
    rel_ch_rk2 = abs(ch5t - ch_ref) / ch_ref
    rel_v_rk2 = abs(v5t - v_ref) / v_ref
    assert rel_ch_rk2 < 0.01 and rel_v_rk2 < 0.005
    print(f"    Explicit RK2 cross-check (psi=60, bB=0.50, L=20, Nx=320): chi={ch5t:.4f} vs PTC {ch_ref:.4f} ({rel_ch_rk2:.2%}), v={v5t:.4f} vs PTC {v_ref:.4f} ({rel_v_rk2:.2%})")
    print("  [PASS] Suite 4: All non-neutral fluid-Poisson sweeps converged (h & L < 0.2%) and cross-checked.")

    # -------------------------------------------------------------------------
    # SUITE 5: Full Self-Consistent 1D-3V Kinetic Boris-Orbit Boltzmann-Poisson
    # -------------------------------------------------------------------------
    print("\n[Suite 5] Full Self-Consistent 1D-3V Kinetic Boris-Orbit Poisson (tau=0.03, e*phi_w/Te=3.0)")
    print("  5a. Magnetization sweep at psi=60 deg (vpar_cut=0.35, Lam_C=0.086; Regimes I -> II -> III):")
    print(f"  {'beta_B':>6s} {'eps':>6s} {'Reg':>3s} | {'nf':>6s} {'res':>7s} | {'x_5%':>5s} {'x/lDe':>5s} | {'chi(5%)':>7s} {'|ux(5%)|':>8s} {'uy(5%)':>7s} | {'|ux(0)|':>7s} {'uz(0)':>6s}")
    k_chi5, k_ux5 = [], []
    k_ref_02 = None
    for beta_B in [0.20, 0.50, 1.00, 2.00, 4.00, 6.00]:
        eps_e = beta_B * np.sqrt(0.03 / 1.03)
        reg = classify_regime(beta_B, 0.03)
        L_u = max(7.0, 4.2 * beta_B + 5.5)
        xg, ch, ne, ux, uy, uz, nf, df, lC, vpm = run_kinetic_boris_poisson(
            60.0, 0.03, beta_B, phi_w_Te=3.0, L_re=L_u, Nx=240,
            N_par=18, N_perp=14, N_phase=16, dt_wce=0.035, n_iter=35, vpar_cut=0.35
        )
        x5, xl, ch5, ux5, uy5 = extract_sheath_edge_kinetic(xg, ch, ne, ux, uy, beta_B)
        k_chi5.append(ch5); k_ux5.append(ux5)
        if beta_B == 0.20:
            k_ref_02 = (ch5, ux5, uy5, xl)
        assert abs(nf - 1.0) < 0.015 and df < 6e-3
        print(f"  {beta_B:6.2f} {eps_e:6.4f} {reg:>3s} | {nf:6.4f} {df:7.1e} | {x5:5.2f} {xl:5.2f} | {ch5:7.4f} {ux5:8.4f} {uy5:+7.4f} | {abs(ux[0]):7.3f} {uz[0]:6.3f}")
    assert all(k_chi5[i] > k_chi5[i + 1] for i in range(len(k_chi5) - 1))
    assert all(k_ux5[i] > k_ux5[i + 1] for i in range(len(k_ux5) - 1))
    assert k_chi5[0] > 0.50 and abs(k_chi5[-1] - ch1d_kin_003) < 0.02  # Approaches 1D field-aligned limit in Regime III
    assert abs(k_ux5[-1] - ux1d_kin_003) < 0.015
    assert abs(abs(ux[0]) / uz[0] - 1.0 / np.sqrt(3.0)) < 0.08

    print("  5b. Angle sweep at beta_B=0.20 (Regime I, vpar_cut=0.35, Lam_C=0.086):")
    chi_ang, uy_ang, d80_ang = [], [], []
    for psi_deg in [20.0, 45.0, 60.0, 75.0, 82.0]:
        # Grazing incidence (82 deg) requires finer gyro-phase/velocity quadrature to eliminate phase aliasing
        n_par_b, n_perp_b, n_ph_b, n_it_b = (24, 18, 24, 50) if psi_deg >= 80.0 else (18, 14, 16, 35)
        xg, ch, ne, ux, uy, uz, nf, df, lC, vpm = run_kinetic_boris_poisson(
            psi_deg, 0.03, 0.20, phi_w_Te=3.0, L_re=7.0, Nx=240,
            N_par=n_par_b, N_perp=n_perp_b, N_phase=n_ph_b, dt_wce=0.035, n_iter=n_it_b, vpar_cut=0.35
        )
        x5, xl, ch_sh, ux5, uy5 = extract_sheath_edge_kinetic(xg, ch, ne, ux, uy, 0.20)

        def first_drop(frac):
            target = frac * ch_sh
            idx_start = np.searchsorted(xg, x5)
            for k in range(max(0, idx_start - 1), len(xg) - 3):
                if ch[k + 1] <= target <= ch[k] and ch[k] > ch[k + 1]:
                    w = (ch[k] - target) / (ch[k] - ch[k + 1])
                    return xg[k] + w * (xg[k + 1] - xg[k]) - x5
            return xg[-3] - x5

        d50 = first_drop(0.5)
        d80 = first_drop(0.2)
        s_ang = np.sin(np.deg2rad(psi_deg))
        chi_ang.append(ch_sh); uy_ang.append(abs(uy5)); d80_ang.append(d80)
        assert df < 1e-3 and ch_sh > 0.10
        print(f"    psi={psi_deg:4.0f} | res={df:7.1e} | x_5%={x5:5.2f}, chi(5%)={ch_sh:.4f} | |ux(5%)|={ux5:.4f}, uy(5%)={uy5:+.4f} | d50={d50:.3f}, d80={d80:.3f}, d80/sin={d80/s_ang:.3f}")
    assert all(chi_ang[i] < chi_ang[i + 1] for i in range(len(chi_ang) - 1))
    assert all(uy_ang[i] < uy_ang[i + 1] for i in range(len(uy_ang) - 1))
    assert all(d80_ang[i] < d80_ang[i + 1] for i in range(len(d80_ang) - 1))

    print("  5c. Kinetic grid & timestep sensitivity check at psi=60, beta_B=0.20 (Nx=240,dt=0.035 vs Nx=360,dt=0.025):")
    xg_f, ch_f, ne_f, ux_f, uy_f, _, nf_f, df_f, _, _ = run_kinetic_boris_poisson(
        60.0, 0.03, 0.20, phi_w_Te=3.0, L_re=7.0, Nx=360,
        N_par=20, N_perp=16, N_phase=18, dt_wce=0.025, n_iter=35, vpar_cut=0.35
    )
    _, xl_f, ch_f5, ux_f5, uy_f5 = extract_sheath_edge_kinetic(xg_f, ch_f, ne_f, ux_f, uy_f, 0.20)
    rel_k_chi = abs(ch_f5 - k_ref_02[0]) / ch_f5
    rel_k_ux = abs(ux_f5 - k_ref_02[1]) / ux_f5
    assert rel_k_chi < 0.06 and rel_k_ux < 0.04
    print(f"    Base (240,dt=0.035): x/lDe={k_ref_02[3]:.2f}, chi={k_ref_02[0]:.4f}, |ux|={k_ref_02[1]:.4f}, uy={k_ref_02[2]:+.4f}")
    print(f"    Fine (360,dt=0.025): x/lDe={xl_f:.2f}, chi={ch_f5:.4f}, |ux|={ux_f5:.4f}, uy={uy_f5:+.4f} (dchi={rel_k_chi:.1%}, dux={rel_k_ux:.1%})")
    print("  [PASS] Suite 5: Full non-neutral 1D-3V kinetic Boris-orbit Poisson verified across Regimes I-III and psi.")

    # -------------------------------------------------------------------------
    # SUITE 6: 3D Magnetized-Ion Boris-Orbit Vlasov Verification
    # -------------------------------------------------------------------------
    print("\n[Suite 6] 3D Magnetized-Ion Boris-Orbit Vlasov Verification of Boltzmann Ion Density (psi=60 deg)")
    for chi_w, R in [(2.0, 14.5), (5.0, 14.5), (10.0, 14.5), (50.0, 14.5), (10.0, 1.5)]:
        res = test_ion_boltzmann_3d(60.0, chi_w, R, N_samples=12000)
        summary = " | ".join([f"x={x:.1f}: ni/nB={fb:.5f} (1D-LC={i1:.5f})" for x, fb, i1 in res])
        print(f"  chi_w={chi_w:4.1f}, ri/re={R:4.1f} | {summary}")
        if chi_w >= 10.0:
            for _, fb, _ in res:
                assert fb > 0.999
        if R > 10.0:
            for _, fb, i1 in res:
                assert abs(fb - i1) < 0.008
    print("  [PASS] Suite 6: 3D magnetized-ion Boltzmann response & finite-bias loss cone verified.")

    elapsed = time.time() - t0
    print("\n" + "=" * 94)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
