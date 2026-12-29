#!/usr/bin/env python3
"""
Verification suite for PC-001763 (PC-1763):
Magnetic presheath at an electron-collecting electrode.

Uses only Python standard library, NumPy, and SciPy. No network access.
Reproduces all analytical and numerical results reported in SOLUTION.md
across 6 independent suites:
  1. Physical scale hierarchy and magnetization regimes (Scheiner 2015 He, Ar ICP, Tokamak SOL)
  2. Exact quasineutral isothermal fluid electron magnetic presheath & non-neutral eigenmodes
  3. Exact collisionless kinetic (Te/Ti >> 1) helix-scraping theory & stress-tensor momentum balance
  4. Full time-dependent non-neutral 1D-3V fluid-Poisson verification across beta_B, phi_w, and psi
  5. Full self-consistent 1D-3V kinetic Boris-orbit Boltzmann-Poisson verification across beta_B and psi
  6. Exact 3D magnetized-ion Vlasov verification of Boltzmann ion response & finite-bias loss cone
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.special import erf, gamma


# =============================================================================
# Helper Functions
# =============================================================================

def R_fluid(chi, psi, M0=1.0):
    """Exact quasineutral fluid energy-integral right-hand side R(chi) = (u_y/v_eB)^2 (cancellation-free)."""
    c, s = np.cos(psi), np.sin(psi)
    em_p = np.expm1(chi)
    em_m = np.expm1(-chi)
    # wx^2 - M0^2 c^2 = M0^2 c^2 * expm1(2*chi)
    dwx2 = M0**2 * c**2 * np.expm1(2.0 * chi)
    # wz = M0*s + (-em_m/M0 - M0*c^2*em_p)/s
    dwz = (-em_m / M0 - M0 * c**2 * em_p) / s
    dwz2 = 2.0 * M0 * s * dwz + dwz**2
    return 2.0 * chi - dwx2 - dwz2


def linearized_fluid_eigenvalues(psi_deg, tau, beta_B, M0=1.05):
    """Exact 5-mode linearized Jacobian eigenvalues at entrance of non-neutral fluid-Poisson."""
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


def missing_fraction(lam):
    """Exact missing gyro-phase fraction M(lam) at x=0 for helix pitch lam = (v_par/v_perp)*cot(psi)."""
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
    """Exact collisionless kinetic sheath-edge density n_e(0)/n_inf for half-Maxwellian inflow."""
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
    """Exact undistorted-orbit (Te/Ti >> 1) kinetic moments & stress tensor via H(phi, lam)."""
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


def solve_fluid_poisson_td(psi_deg, tau, beta_B, phi_w_Te=4.0, M0=1.02, L=16.0, Nx=200, n_steps=11000, cfl=0.40):
    """Time-dependent 1D-3V isothermal electron fluid + Boltzmann-ion Poisson relaxed to steady state."""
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
        if step % 400 == 399:
            if np.max(np.abs(Un[0] - U[0])) / dt < 2e-4 and step > 1600:
                U, chi = Un, chn
                break
        U, chi = Un, chn
    n = U[0]
    return x, chi, n, -U[1] / n, U[2] / n, U[3] / n, eps


def run_kinetic_boris_poisson(psi_deg, tau, beta_B, phi_w_Te=3.0, L_re=7.0, Nx=210,
                              N_par=18, N_perp=14, N_phase=16, dt_wce=0.04, n_iter=28, vpar_cut=0.35):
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
        max_steps = min(int((L_re + 6.0) / (vpar_cut * c * dt_wce)) + 300, 12000)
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


def test_ion_boltzmann_3d(psi_deg, chi_w, rho_i_over_rho_e, N_samples=12000):
    """Backward-in-time exact 3D magnetized-ion Boris orbits verifying Boltzmann ion density."""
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
    print("=" * 84)
    print("PC-001763 VERIFICATION SUITE: Magnetic Presheath at an Electron-Collecting Electrode")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # SUITE 1: Physical Scale Hierarchy & Magnetization Regimes
    # -------------------------------------------------------------------------
    print("\n[Suite 1] Physical Scale Hierarchy & Magnetization Regimes")
    e_c = 1.602176634e-19
    eps0 = 8.8541878128e-12
    me = 9.1093837015e-31
    mp = 1.67262192369e-27

    cases = [
        ("Scheiner 2015 He, B=10 G", 5e14, 1.64, 0.048, 4.0, 1e-3, "I"),
        ("Scheiner 2015 He, B=50 G", 5e14, 1.64, 0.048, 4.0, 5e-3, "II"),
        ("Scheiner 2015 He, B=200 G", 5e14, 1.64, 0.048, 4.0, 2e-2, "III"),
        ("Lab Ar ICP, n=1e16, B=50 G", 1e16, 2.0, 0.05, 40.0, 5e-3, "I"),
        ("Lab Ar ICP, n=1e16, B=200 G", 1e16, 2.0, 0.05, 40.0, 2e-2, "II"),
        ("Lab Ar ICP, n=1e16, B=1000 G", 1e16, 2.0, 0.05, 40.0, 0.1, "III"),
        ("Tokamak SOL D, n=1e19, B=2 T", 1e19, 20.0, 20.0, 2.0, 2.0, "III"),
        ("Tokamak Div D, n=1e20, B=2 T", 1e20, 10.0, 10.0, 2.0, 2.0, "III"),
    ]
    print(f"  {'Case':30s} | {'beta_B':>6s} | {'eps_e':>6s} | {'lDe(mm)':>7s} | {'lDi(mm)':>7s} | {'reB(mm)':>7s} | {'ri/reB':>6s} | Reg")
    for name, n, Te, Ti, A, B, expected_reg in cases:
        mi = A * mp
        tau = Ti / Te
        wpe = np.sqrt(n * e_c**2 / (eps0 * me))
        wce = e_c * B / me
        wci = e_c * B / mi
        beta_B = wce / wpe
        lDe = np.sqrt(eps0 * Te * e_c / (n * e_c**2))
        lDi = np.sqrt(eps0 * Ti * e_c / (n * e_c**2))
        reB = np.sqrt((Te + Ti) * e_c / me) / wce
        ri = np.sqrt(Ti * e_c / mi) / wci
        eps_e = lDi / reB
        assert abs(eps_e - beta_B * np.sqrt(tau / (1.0 + tau))) < 1e-12
        assert abs(ri / reB - np.sqrt((mi / me) * tau / (1.0 + tau))) < 1e-10
        assert ri / reB > 10.0
        reg = "I" if beta_B < 0.3 else ("II" if eps_e < 0.35 else "III")
        assert reg == expected_reg, f"{name}: got {reg}, expected {expected_reg}"
        print(f"  {name:30s} | {beta_B:6.3f} | {eps_e:6.4f} | {lDe*1e3:7.4f} | {lDi*1e3:7.4f} | {reB*1e3:7.4f} | {ri/reB:6.1f} | {reg}")
    print("  [PASS] Suite 1: All scale-separation identities and regime boundaries verified.")

    # -------------------------------------------------------------------------
    # SUITE 2: Exact Quasineutral Isothermal Fluid Theory & Non-Neutral Eigenmodes
    # -------------------------------------------------------------------------
    print("\n[Suite 2] Exact Quasineutral Fluid Theory & Linearized Non-Neutral Eigenmodes")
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

    # Verify non-neutral linearized eigenvalues at psi=60, tau=0.03, M0=1.05
    ev_02, lam_qn, eps_02 = linearized_fluid_eigenvalues(60.0, 0.03, 0.20, M0=1.05)
    ev_20, _, eps_20 = linearized_fluid_eigenvalues(60.0, 0.03, 2.00, M0=1.05)
    ev_10, _, eps_10 = linearized_fluid_eigenvalues(60.0, 0.03, 10.0, M0=1.05)
    slow_02 = np.max(ev_02[ev_02.real < -1e-6].real)
    slow_20 = np.max(ev_20[ev_20.real < -1e-6].real)
    slow_10 = np.max(ev_10[ev_10.real < -1e-6].real)
    assert abs(slow_02 - lam_qn) / abs(lam_qn) < 1e-3
    assert abs(slow_20 - lam_qn) / abs(lam_qn) < 5e-3
    assert abs(slow_10 - lam_qn) / abs(lam_qn) > 0.05  # merges when eps > 1
    # Verify oscillatory fast mode when v_iso < v0 < 1 (psi=20 deg, M0=1.05, tau=0.03 -> v0=0.9867 > v_iso=0.9853)
    ev_osc, _, _ = linearized_fluid_eigenvalues(20.0, 0.03, 0.10, M0=1.05)
    assert np.max(np.abs(ev_osc.imag)) > 100.0
    print(f"  Linearized slow mode vs QN ({lam_qn:.4f}): beta_B=0.2 -> {slow_02:.4f}, beta_B=2.0 -> {slow_20:.4f}, beta_B=10.0 -> {slow_10:.4f}")
    print(f"  Sub-Bohm oscillatory window (psi=20, v_iso<v0<1): max |Im(lam)| = {np.max(np.abs(ev_osc.imag)):.1f}")
    print("  [PASS] Suite 2: All fluid Chodura/Bohm identities and 5-mode dispersion checks verified.")

    # -------------------------------------------------------------------------
    # SUITE 3: Exact Collisionless Kinetic Helix-Scraping Theory & Stress Tensor
    # -------------------------------------------------------------------------
    print("\n[Suite 3] Exact Collisionless Kinetic (Te/Ti >> 1) Helix-Scraping Theory & Stress Balance")
    c1_exact, _ = quad(missing_fraction, 0.0, 1.0, epsabs=1e-11, epsrel=1e-11, limit=200)
    psi_cross = brentq(lambda p: ne0_exact_1d(p) - np.cos(np.deg2rad(p)), 60.0, 80.0)
    g34_fac = gamma(0.75)**2 / np.pi
    assert abs(c1_exact - 0.5195092944) < 1e-7
    assert abs(psi_cross - 70.6555) < 1e-3
    assert abs(ne0_exact_1d(89.5) / (g34_fac * np.sqrt(np.deg2rad(0.5))) - 1.0) < 0.01
    print(f"  Exact small-psi linear slope c1 = {c1_exact:.10f}")
    print(f"  Exact kinetic-fluid crossover angle psi_cross = {psi_cross:.4f} deg (alpha = {90-psi_cross:.4f} deg)")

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

    # Kinetic stress-tensor momentum balance at psi = 60 deg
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
    print("  [PASS] Suite 3: Exact kinetic 1D integral, universal d90~2.2*re*sin(psi), and gyroviscous stress balance verified.")

    # -------------------------------------------------------------------------
    # SUITE 4: Full Time-Dependent Non-Neutral 1D-3V Fluid-Poisson
    # -------------------------------------------------------------------------
    print("\n[Suite 4] Full Non-Neutral 1D-3V Fluid-Poisson Verification (tau=0.03, M0=1.02)")
    print("  4a. Magnetization sweep (psi=60 deg, e*phi_w/Te=4.0):")
    print(f"  {'beta_B':>6s} {'eps':>6s} | {'x_5%':>5s} {'x/lDe':>5s} | {'chi(5%)':>7s} {'v(5%)':>6s} {'wy(5%)':>7s} {'wz(5%)':>6s} | {'Fp/Fe':>6s} | {'v(0)':>5s} {'wz(0)':>5s}")
    v5_seq, chi5_seq = [], []
    for beta_B, L_b, Nx_b in [(0.10, 12.0, 220), (0.20, 14.0, 210), (0.50, 16.0, 200), (1.00, 18.0, 200), (2.00, 22.0, 200)]:
        x, ch, n, v, wy, wz, eps = solve_fluid_poisson_td(60.0, 0.03, beta_B, phi_w_Te=4.0, M0=1.02, L=L_b, Nx=Nx_b, n_steps=11000)
        ni = np.exp(-np.clip(ch, -50, 500)); q = (n - ni) / np.maximum(n, 1e-12)
        i5 = np.where(q > 0.05)[0][-1]
        ip = min(i5 + 20, len(x) - 5)
        dch = (ch[ip + 1] - ch[ip - 1]) / (x[ip + 1] - x[ip - 1])
        dn_n = (n[ip + 1] - n[ip - 1]) / ((x[ip + 1] - x[ip - 1]) * n[ip])
        fpe = (-(1.0 / 1.03) * dn_n) / ((0.03 / 1.03) * dch)
        lDe_reB = beta_B / np.sqrt(1.03)
        v5_seq.append(v[i5]); chi5_seq.append(ch[i5])
        print(f"  {beta_B:6.2f} {eps:6.4f} | {x[i5]:5.2f} {x[i5]/lDe_reB:5.2f} | {ch[i5]:7.4f} {v[i5]:6.4f} {wy[i5]:+7.4f} {wz[i5]:6.4f} | {fpe:6.2f} | {v[0]:5.3f} {wz[0]:5.3f}")
    # Verify monotonic sub-Bohm truncation and presheath suppression as beta_B rises
    assert v5_seq[0] > 0.95 and v5_seq[-1] < 0.66
    assert all(v5_seq[i] > v5_seq[i + 1] for i in range(len(v5_seq) - 1))
    assert chi5_seq[0] > 0.65 and chi5_seq[-1] < 0.30

    print("  4b. Bias-independence check at fixed beta_B=1.0 (psi=60, tau=0.03):")
    v_bias = []
    for pw in [0.5, 4.0, 10.0]:
        x, ch, n, v, wy, wz, eps = solve_fluid_poisson_td(60.0, 0.03, 1.0, phi_w_Te=pw, M0=1.02, L=20.0, Nx=200, n_steps=11000)
        ni = np.exp(-np.clip(ch, -50, 500)); q = (n - ni) / np.maximum(n, 1e-12)
        i5 = np.where(q > 0.05)[0][-1]
        v_bias.append(v[i5])
        print(f"    e*phi_w/Te={pw:4.1f} | x_5%={x[i5]:5.2f}, chi(5%)={ch[i5]:.4f}, v(5%)={v[i5]:.4f}, wy(5%)={wy[i5]:+.4f}")
    assert abs(v_bias[0] - v_bias[-1]) / v_bias[1] < 0.03

    print("  4c. Angle sweep at beta_B=0.12 (Regime I, tau=0.03, e*phi_w/Te=4.0):")
    for psi_deg in [40.0, 60.0, 75.0]:
        psi = np.deg2rad(psi_deg); c, s = np.cos(psi), np.sin(psi)
        chi_qn = np.log(1.0 / (1.02 * c))
        wz_qn = (1.02 + 1.0 / 1.02 - np.exp(-chi_qn) / 1.02 - 1.02 * c**2 * np.exp(chi_qn)) / s
        x, ch, n, v, wy, wz, eps = solve_fluid_poisson_td(psi_deg, 0.03, 0.12, phi_w_Te=4.0, M0=1.02, L=16.0, Nx=220, n_steps=11000)
        ni = np.exp(-np.clip(ch, -50, 500)); q = (n - ni) / np.maximum(n, 1e-12)
        i5 = np.where(q > 0.05)[0][-1]
        assert abs(wz[i5] - wz_qn) / wz_qn < 0.03
        print(f"    psi={psi_deg:4.0f} | chi_qn={chi_qn:.4f}, chi(5%)={ch[i5]:.4f} | wz_qn={wz_qn:.4f}, wz(5%)={wz[i5]:.4f} | v(5%)={v[i5]:.4f} | x_5%/lDe={x[i5]/(0.12/np.sqrt(1.03)):.2f}")
    print("  [PASS] Suite 4: Full non-neutral 1D-3V fluid-Poisson verified across beta_B, phi_w, and psi.")

    # -------------------------------------------------------------------------
    # SUITE 5: Full Self-Consistent 1D-3V Kinetic Boris-Orbit Boltzmann-Poisson
    # -------------------------------------------------------------------------
    print("\n[Suite 5] Full Self-Consistent 1D-3V Kinetic Boris-Orbit Poisson (tau=0.03, e*phi_w/Te=3.0)")
    print("  5a. Magnetization sweep at psi=60 deg (Chodura-satisfying inflow vpar_cut=0.35):")
    print(f"  {'beta_B':>6s} {'eps':>6s} | {'nf':>6s} {'res':>7s} | {'x_5%':>5s} {'x/lDe':>5s} | {'chi(5%)':>7s} {'|ux(5%)|':>8s} {'uy(5%)':>7s} | {'|ux(0)|':>7s} {'uz(0)':>6s}")
    k_chi5, k_ux5 = [], []
    for beta_B in [0.20, 0.50, 1.00, 2.00, 4.00]:
        eps_e = beta_B * np.sqrt(0.03 / 1.03)
        L_u = max(7.0, 4.8 * beta_B + 5.5)
        xg, ch, ne, ux, uy, uz, nf, df, lC, vpm = run_kinetic_boris_poisson(
            60.0, 0.03, beta_B, phi_w_Te=3.0, L_re=L_u, Nx=210, N_par=18, N_perp=14, N_phase=16, dt_wce=0.04, n_iter=28, vpar_cut=0.35
        )
        ni = np.exp(-np.clip(ch, -50, 500)); q = (ne - ni) / np.maximum(ne, 1e-12)
        below = np.where(q < 0.05)[0]
        i5 = max(0, below[0] - 1) if len(below) > 0 else len(xg) - 1
        k_chi5.append(ch[i5]); k_ux5.append(abs(ux[i5]))
        assert abs(nf - 1.0) < 0.015 and df < 5e-3
        print(f"  {beta_B:6.2f} {eps_e:6.4f} | {nf:6.4f} {df:7.1e} | {xg[i5]:5.2f} {xg[i5]/beta_B:5.2f} | {ch[i5]:7.4f} {abs(ux[i5]):8.4f} {uy[i5]:+7.4f} | {abs(ux[0]):7.3f} {uz[0]:6.3f}")
    assert k_chi5[0] > 0.45 and k_chi5[-1] < 0.15
    assert k_ux5[0] > 0.70 and k_ux5[-1] < 0.56
    # Verify magnetic field alignment at wall for beta_B=4.0: |ux(0)|/uz(0) close to cot(60)=0.577
    assert abs(abs(ux[0]) / uz[0] - 1.0 / np.sqrt(3.0)) < 0.08

    print("  5b. Angle sweep at beta_B=0.20 (Chodura-satisfying inflow vpar_cut=0.35, Lam_C=0.086):")
    chi_ang, uy_ang, d80_ang = [], [], []
    for psi_deg in [20.0, 45.0, 60.0, 75.0, 82.0]:
        xg, ch, ne, ux, uy, uz, nf, df, lC, vpm = run_kinetic_boris_poisson(
            psi_deg, 0.03, 0.20, phi_w_Te=3.0, L_re=7.0, Nx=210, N_par=18, N_perp=14, N_phase=16, dt_wce=0.04, n_iter=28, vpar_cut=0.35
        )
        ni = np.exp(-np.clip(ch, -50, 500)); q = (ne - ni) / np.maximum(ne, 1e-12)
        below = np.where(q < 0.05)[0]
        i5 = max(0, below[0] - 1) if len(below) > 0 else len(xg) - 1
        ch_sh = ch[i5]
        def first_drop(frac):
            target = frac * ch_sh
            for k in range(i5, len(xg) - 3):
                if ch[k + 1] <= target < ch[k]:
                    w = (ch[k] - target) / (ch[k] - ch[k + 1])
                    return xg[k] + w * (xg[k + 1] - xg[k]) - xg[i5]
            return xg[-3] - xg[i5]
        d50 = first_drop(0.5)
        d80 = first_drop(0.2)
        s_ang = np.sin(np.deg2rad(psi_deg))
        chi_ang.append(ch_sh); uy_ang.append(abs(uy[i5])); d80_ang.append(d80)
        assert df < 8e-3 and ch_sh > 0.10
        print(f"    psi={psi_deg:4.0f} | res={df:7.1e} | x_5%={xg[i5]:5.2f}, chi(5%)={ch_sh:.4f} | |ux(5%)|={abs(ux[i5]):.4f}, uy(5%)={uy[i5]:+.4f} | d50={d50:.3f}, d80={d80:.3f}, d80/sin={d80/s_ang:.3f}")
    assert all(chi_ang[i] < chi_ang[i + 1] for i in range(len(chi_ang) - 1))
    assert all(uy_ang[i] < uy_ang[i + 1] for i in range(len(uy_ang) - 1))
    assert all(d80_ang[i] < d80_ang[i + 1] for i in range(len(d80_ang) - 1))
    print("  [PASS] Suite 5: Full non-neutral 1D-3V kinetic Boris-orbit Poisson verified across beta_B and psi.")

    # -------------------------------------------------------------------------
    # SUITE 6: Exact 3D Magnetized-Ion Vlasov Verification of Boltzmann Ions
    # -------------------------------------------------------------------------
    print("\n[Suite 6] Exact 3D Magnetized-Ion Vlasov Verification of Boltzmann Ion Density (psi=60 deg)")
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
    print("  [PASS] Suite 6: Exact 3D magnetized-ion Boltzmann response & finite-bias loss cone verified.")

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
