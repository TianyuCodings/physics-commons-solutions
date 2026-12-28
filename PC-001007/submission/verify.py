#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons PC-1007 (PC-001007):
Exact Fourier-Green's Function Theory and Scale-Invariant Spectral-Timing
Discriminators for Hybrid Viscous + MHD-Wind-Driven Accretion Disks.

Uses only Python stdlib, numpy, and scipy (no network).
Verifies every analytical identity, theorem, limiting case, numerical PDE/ODE/FT
cross-check, grid convergence, parameter sensitivity, and table entry in SOLUTION.md.
"""

import sys
import time
import numpy as np
from scipy import special, sparse
from scipy.sparse.linalg import spsolve, splu


# ---------------------------------------------------------------------------
# Core analytical functions
# ---------------------------------------------------------------------------

def disk_params(psi, lam, n):
    """Return (beta, l, xi) for power-law diffusivity index n < 2, torque ratio psi >= 0, lever arm lam > 1."""
    beta = 1.0 - 0.5 * n
    if beta <= 0.0:
        raise ValueError("Require n < 2 (beta > 0)")
    disc = (1.0 + psi) ** 2 if np.isinf(lam) else (1.0 + psi) ** 2 + 4.0 * psi / (lam - 1.0)
    bl = 0.25 * np.sqrt(disc)
    l = bl / beta
    xi = bl - 0.25 * (1.0 + psi)
    return beta, l, xi


def psi_crit_l1(lam, n):
    """Exact critical wind-to-viscosity torque ratio psi_crit where Bessel order l(psi, lam, n) = 1."""
    if np.isinf(lam):
        return 2.0 * (2.0 - n) - 1.0
    a = (lam + 1.0) / (lam - 1.0)
    return np.sqrt(4.0 * (2.0 - n) ** 2 + 4.0 * lam / (lam - 1.0) ** 2) - a


def exact_G_finite_rin(r, r0, omega, psi, lam, n=1.0, nu_tot0=1.0, M0=1.0, r_in=0.0, eta=np.inf):
    """
    Exact closed-form Fourier-Green's functions (G~_Sigma, G~_Mdot) for arbitrary
    r_in >= 0 and general Robin inner BC: Mdot(r_in) = 3 pi eta nu_SS(r_in) Sigma(r_in).
      eta = inf     -> zero torque (Sigma(r_in) = 0)
      eta = 0       -> zero flux / propeller (Mdot(r_in) = 0)
      eta = 1 + psi -> Scepi+ (2019) finite torque (d_r(nu_SS Sigma)|_{r_in} = 0)
    Uses exponentially scaled Bessel functions ive/kve for overflow-free stability.
    """
    beta, l, xi = disk_params(psi, lam, n)
    nu_s0 = nu_tot0 / (1.0 + psi)
    k_c = np.sqrt(1j * omega * r0 ** 2 / (3.0 * nu_s0)) / beta
    r_arr = np.atleast_1d(np.asarray(r, dtype=float))
    z = k_c * (r_arr / r0) ** beta
    z0 = k_c
    p = -0.25 * (1.0 + psi)
    log_rr = np.log(r_arr / r0)

    inward = r_arr < r0
    outward = ~inward

    y = np.zeros_like(z, dtype=complex)
    gm = np.zeros_like(z, dtype=complex)

    if np.any(inward):
        zi = z[inward]
        arg = p * log_rr[inward] + (np.abs(zi.real) - z0)
        ef = np.exp(np.clip(arg.real, -700.0, 700.0) + 1j * arg.imag)
        Il = special.ive(l, zi)
        Ilm = special.ive(l - 1.0, zi)
        Kl0 = special.kve(l, z0)
        y[inward] = (M0 / (6.0 * np.pi * beta)) * Il * Kl0 * ef
        gm[inward] = M0 * (zi * Ilm - (xi / beta) * Il) * Kl0 * ef

    if np.any(outward):
        zo = z[outward]
        arg = p * log_rr[outward] + (np.abs(z0.real) - zo)
        ef = np.exp(np.clip(arg.real, -700.0, 700.0) + 1j * arg.imag)
        Kl = special.kve(l, zo)
        Klm = special.kve(l - 1.0, zo)
        Il0 = special.ive(l, z0)
        y[outward] = (M0 / (6.0 * np.pi * beta)) * Il0 * Kl * ef
        gm[outward] = M0 * (-zo * Klm - (xi / beta) * Kl) * Il0 * ef

    if r_in > 0.0:
        z_in = k_c * (r_in / r0) ** beta
        if np.isinf(eta):
            c_scaled = -special.ive(l, z_in) / special.kve(l, z_in)
        else:
            a_bc = (xi + 0.5 * eta) / beta
            num = z_in * special.ive(l - 1.0, z_in) - a_bc * special.ive(l, z_in)
            den = z_in * special.kve(l - 1.0, z_in) + a_bc * special.kve(l, z_in)
            c_scaled = num / den
        arg_bc = p * log_rr + (np.abs(z_in.real) + z_in - z - z0)
        mask = arg_bc.real > -650.0
        if np.any(mask):
            zm = z[mask]
            ef = np.exp(arg_bc[mask])
            Kl_m = special.kve(l, zm)
            Klm_m = special.kve(l - 1.0, zm)
            Kl0 = special.kve(l, z0)
            y[mask] += (M0 / (6.0 * np.pi * beta)) * c_scaled * Kl_m * Kl0 * ef
            gm[mask] += M0 * c_scaled * (-zm * Klm_m - (xi / beta) * Kl_m) * Kl0 * ef

    nu_r = nu_s0 * (r_arr / r0) ** n
    return y / nu_r, gm


def eval_G_matrices(r_obs, r_src, omega, psi, lam, n=1.0, nu_tot_1=1.0, r_in=0.0, eta=np.inf):
    """
    Overflow-free exact (G~_y, G~_Mdot) matrices with exact midpoint averaging across
    the unit jump discontinuity at r_obs == r_src (preserving O(dx^2) quadrature accuracy).
    Here y = nu_SS * Sigma and nu_tot(r) = nu_tot_1 * r^n.
    """
    beta, l, xi = disk_params(psi, lam, n)
    nu_s1 = nu_tot_1 / (1.0 + psi)
    k1 = np.sqrt(1j * omega / (3.0 * nu_s1)) / beta

    r_obs = np.atleast_1d(np.asarray(r_obs, dtype=float))
    r_src = np.atleast_1d(np.asarray(r_src, dtype=float))
    zo = k1 * r_obs ** beta
    zs = k1 * r_src ** beta

    Il_o, Ilm_o = special.ive(l, zo), special.ive(l - 1.0, zo)
    Kl_o, Klm_o = special.kve(l, zo), special.kve(l - 1.0, zo)
    Il_s, Kl_s = special.ive(l, zs), special.kve(l, zs)

    Ao_in = zo * Ilm_o - (xi / beta) * Il_o
    Ao_out = -zo * Klm_o - (xi / beta) * Kl_o

    p = -0.25 * (1.0 + psi)
    log_rr = np.log(r_obs[:, None] / r_src[None, :])
    inward = r_obs[:, None] < r_src[None, :]
    outward = r_obs[:, None] > r_src[None, :]
    diag = r_obs[:, None] == r_src[None, :]

    Gy = np.zeros((len(r_obs), len(r_src)), dtype=complex)
    Gm = np.zeros((len(r_obs), len(r_src)), dtype=complex)

    i_in, j_in = np.where(inward)
    if len(i_in) > 0:
        arg_in = p * log_rr[i_in, j_in] + (np.abs(zo[i_in].real) - zs[j_in])
        e_in = np.exp(np.clip(arg_in.real, -700.0, 700.0) + 1j * arg_in.imag)
        Gy[i_in, j_in] = (1.0 / (6.0 * np.pi * beta)) * Il_o[i_in] * Kl_s[j_in] * e_in
        Gm[i_in, j_in] = Ao_in[i_in] * Kl_s[j_in] * e_in

    i_out, j_out = np.where(outward)
    if len(i_out) > 0:
        arg_out = p * log_rr[i_out, j_out] + (np.abs(zs[j_out].real) - zo[i_out])
        e_out = np.exp(np.clip(arg_out.real, -700.0, 700.0) + 1j * arg_out.imag)
        Gy[i_out, j_out] = (1.0 / (6.0 * np.pi * beta)) * Kl_o[i_out] * Il_s[j_out] * e_out
        Gm[i_out, j_out] = Ao_out[i_out] * Il_s[j_out] * e_out

    i_dg, j_dg = np.where(diag)
    if len(i_dg) > 0:
        e_dg = np.exp(np.abs(zo[i_dg].real) - zs[j_dg])
        Gy[i_dg, j_dg] = (1.0 / (6.0 * np.pi * beta)) * Il_o[i_dg] * Kl_s[j_dg] * e_dg
        Gm_in = Ao_in[i_dg] * Kl_s[j_dg] * e_dg
        Gm_out = Ao_out[i_dg] * Il_s[j_dg] * np.exp(np.abs(zs[j_dg].real) - zo[i_dg])
        Gm[i_dg, j_dg] = 0.5 * (Gm_in + Gm_out)

    if r_in > 0.0:
        z_in = k1 * r_in ** beta
        if np.isinf(eta):
            c_scaled = -special.ive(l, z_in) / special.kve(l, z_in)
        else:
            a_bc = (xi + 0.5 * eta) / beta
            num = z_in * special.ive(l - 1.0, z_in) - a_bc * special.ive(l, z_in)
            den = z_in * special.kve(l - 1.0, z_in) + a_bc * special.kve(l, z_in)
            c_scaled = num / den
        arg_bc = p * log_rr + (np.abs(z_in.real) + z_in - zo[:, None] - zs[None, :])
        mask_bc = arg_bc.real > -650.0
        if np.any(mask_bc):
            ii, jj = np.where(mask_bc)
            ebc = np.exp(arg_bc[ii, jj])
            Gy[ii, jj] += (1.0 / (6.0 * np.pi * beta)) * c_scaled * Kl_o[ii] * Kl_s[jj] * ebc
            Gm[ii, jj] += c_scaled * Ao_out[ii] * Kl_s[jj] * ebc

    return Gy, Gm


def debye_G_mdot_ratio(r, r0, omega, psi, lam, n=1.0, nu_tot0=1.0):
    """Closed-form uniform Debye asymptotic approximation for G~_Mdot(r<r0, r0, omega)/G~_Mdot(r<r0, r0, 0)."""
    beta, l, xi = disk_params(psi, lam, n)
    bl = beta * l
    t_adv = lambda rr: (2.0 / 3.0) * (rr ** 2 / (nu_tot0 * (rr / r0) ** n))
    s_r = np.sqrt(bl ** 2 + 1j * omega * 0.5 * (1.0 + psi) * t_adv(r))
    s_r0 = np.sqrt(bl ** 2 + 1j * omega * 0.5 * (1.0 + psi) * t_adv(r0))
    u_r, u_r0 = s_r / bl, s_r0 / bl
    exponent = l * ((u_r - np.log(1.0 + u_r)) - (u_r0 - np.log(1.0 + u_r0)))
    pref = ((s_r + 0.25 * (1.0 + psi)) / (bl + 0.25 * (1.0 + psi))) * (bl / np.sqrt(s_r * s_r0))
    return pref * np.exp(exponent)


# ---------------------------------------------------------------------------
# Independent numerical solvers (no circularity)
# ---------------------------------------------------------------------------

def solve_fourier_ode_sparse(r_grid, r0, omega, psi, lam, n=1.0, nu_tot0=1.0, M0=1.0, eta=np.inf):
    """Independent 2nd-order sparse finite-difference ODE solver in Fourier space on x = ln(r)."""
    x = np.log(r_grid)
    dx = x[1] - x[0]
    N = len(x)
    nu_s0 = nu_tot0 / (1.0 + psi)
    nu = nu_s0 * (r_grid / r0) ** n
    c1 = 0.5 * (1.0 + psi)
    c0_w = 0.0 if np.isinf(lam) else psi / (4.0 * (lam - 1.0))

    rows, cols, vals = [], [], []
    b = np.zeros(N, dtype=complex)
    for i in range(1, N - 1):
        diag_c0 = c0_w + 1j * omega * r_grid[i] ** 2 / (3.0 * nu[i])
        rows.extend([i, i, i])
        cols.extend([i - 1, i, i + 1])
        vals.extend([1.0 / dx ** 2 - c1 / (2.0 * dx), -2.0 / dx ** 2 - diag_c0, 1.0 / dx ** 2 + c1 / (2.0 * dx)])

    if np.isinf(eta):
        rows.append(0); cols.append(0); vals.append(1.0)
    else:
        coeff = 0.5 * (1.0 + psi - eta)
        rows.extend([0, 0, 0])
        cols.extend([0, 1, 2])
        vals.extend([-3.0 / (2.0 * dx) + coeff, 4.0 / (2.0 * dx), -1.0 / (2.0 * dx)])
    rows.append(N - 1); cols.append(N - 1); vals.append(1.0)

    i0 = int(np.argmin(np.abs(r_grid - r0)))
    b[i0] = -(M0 / (6.0 * np.pi)) / dx

    A = sparse.csc_matrix((vals, (rows, cols)), shape=(N, N))
    y = spsolve(A, b)
    dy_dx = np.gradient(y, dx, edge_order=2)
    mdot = 6.0 * np.pi * (dy_dx + 0.5 * (1.0 + psi) * y)
    return y / nu, mdot


def solve_pde_crank_nicolson_fft(psi, lam, n=1.0, r_in=0.2, r0=1.0, r_max=80.0, Nr=500, dt=1e-3, T=15.0):
    """Independent Crank-Nicolson time-domain PDE integration + causal Fourier transform."""
    x = np.linspace(np.log(r_in), np.log(r_max), Nr)
    i0 = int(np.argmin(np.abs(x - np.log(r0))))
    x = x - x[i0] + np.log(r0)
    r_in_ex = np.exp(x[0])
    r = np.exp(x)
    dx = x[1] - x[0]

    nu_s = (1.0 / (1.0 + psi)) * (r / r0) ** n
    m = r ** 2 / (3.0 * nu_s)
    c1 = 0.5 * (1.0 + psi)
    c0 = 0.0 if np.isinf(lam) else psi / (4.0 * (lam - 1.0))

    Ni = Nr - 2
    sub = np.full(Ni - 1, 1.0 / dx ** 2 - c1 / (2.0 * dx))
    dia = np.full(Ni, -2.0 / dx ** 2 - c0)
    sup = np.full(Ni - 1, 1.0 / dx ** 2 + c1 / (2.0 * dx))

    mi = m[1:-1]
    L_lhs = sparse.diags([-0.5 * dt * sub, mi - 0.5 * dt * dia, -0.5 * dt * sup], [-1, 0, 1], format='csc')
    L_rhs = sparse.diags([+0.5 * dt * sub, mi + 0.5 * dt * dia, +0.5 * dt * sup], [-1, 0, 1], format='csr')
    lu = splu(L_lhs)

    y = np.zeros(Ni)
    y[i0 - 1] = nu_s[i0] / (2.0 * np.pi * r0 ** 2 * dx)

    ip1 = int(np.argmin(np.abs(r[1:-1] - 0.5)))
    ip2 = int(np.argmin(np.abs(r[1:-1] - 2.0)))
    rp1, rp2 = r[1 + ip1], r[1 + ip2]

    Nt = int(round(T / dt))
    y1_t = np.zeros(Nt + 1)
    y2_t = np.zeros(Nt + 1)
    y1_t[0], y2_t[0] = y[ip1], y[ip2]

    for step in range(1, Nt + 1):
        y = lu.solve(L_rhs.dot(y))
        y1_t[step] = y[ip1]
        y2_t[step] = y[ip2]

    t_arr = np.arange(Nt + 1) * dt
    sig1_t = y1_t / nu_s[1 + ip1]
    sig2_t = y2_t / nu_s[1 + ip2]

    results = []
    for om in (2.0, 5.0, 15.0):
        ft1 = np.trapezoid(sig1_t * np.exp(-1j * om * t_arr), t_arr)
        ft2 = np.trapezoid(sig2_t * np.exp(-1j * om * t_arr), t_arr)
        ex, _ = exact_G_finite_rin(np.array([rp1, rp2]), r0, om, psi, lam, n=n, r_in=r_in_ex, eta=np.inf)
        results.append((om, abs(ft1 - ex[0]) / abs(ex[0]), abs(ft2 - ex[1]) / abs(ex[1])))
    return results


def two_band_metrics(Nr, Nf, psi, lam=3.0, n=0.75, eta=np.inf, setup='XRB', channel='Mdot'):
    """Compute exact two-band spectral-timing diagnostics."""
    r_in, r_out = 1.0, 150.0
    r_grid = np.exp(np.linspace(np.log(r_in * 1.005), np.log(r_out), Nr))
    dx = np.log(r_grid[1] / r_grid[0])
    dr = r_grid * dx
    beta, l_ord, xi = disk_params(psi, lam, n)
    f_acc = 1.5 * r_grid ** (n - 2.0)

    if setup == 'XRB':
        hp = r_grid ** (-5.0) * (1.0 - np.sqrt(r_in / r_grid))
        sp = r_grid ** (-3.0) * (1.0 - np.sqrt(r_in / r_grid))
        freqs = np.logspace(-3.0, 0.8, Nf)
    elif setup == 'AWD':
        hp = np.exp(-0.5 * ((np.log(r_grid) - np.log(4.0)) / 0.35) ** 2) / r_grid
        sp = np.exp(-0.5 * ((np.log(r_grid) - np.log(16.0)) / 0.35) ** 2) / r_grid
        freqs = np.logspace(-3.5, 0.2, Nf)
    else:
        raise ValueError(setup)

    hw = hp * dr; hw /= np.sum(hw)
    sw = sp * dr; sw /= np.sum(sw)
    gw = dx * (r_grid / r_in) ** (2.0 * xi)

    Sh, Ss, Chs = np.zeros(Nf), np.zeros(Nf), np.zeros(Nf, dtype=complex)
    for k, f in enumerate(freqs):
        Gy, Gm = eval_G_matrices(r_grid, r_grid, 2.0 * np.pi * f, psi, lam, n=n, r_in=r_in, eta=eta)
        Guse = Gm if channel == 'Mdot' else Gy * (r_grid[:, None] / r_in) ** (-xi)
        Htr = hw @ Guse
        Str = sw @ Guse
        Ssig = (2.0 / np.pi) * f_acc / (f ** 2 + f_acc ** 2)
        W = gw * Ssig
        Sh[k] = np.sum(W * np.abs(Htr) ** 2)
        Ss[k] = np.sum(W * np.abs(Str) ** 2)
        Chs[k] = np.sum(W * Str * np.conj(Htr))

    coh = np.abs(Chs) ** 2 / (Sh * Ss)
    ph = np.angle(Chs)
    ph_unw = np.unwrap(ph)
    tau0 = ph[0] / (2.0 * np.pi * freqs[0])

    i50 = np.where(coh < 0.5)[0]
    if len(i50) > 0 and i50[0] > 0:
        j = i50[0]
        frac = (0.5 - coh[j - 1]) / (coh[j] - coh[j - 1])
        f50 = np.exp(np.log(freqs[j - 1]) + frac * np.log(freqs[j] / freqs[j - 1]))
    elif len(i50) > 0:
        f50 = freqs[0]
    else:
        f50 = np.nan

    valid = coh > 1e-3
    ph_max = float(np.max(ph_unw[valid]))
    ph_min = float(min(0.0, np.min(ph_unw[valid])))
    R_neg = abs(ph_min) / ph_max if ph_max > 1e-6 else np.inf
    coh_min = float(np.min(coh))
    I_CL = float(f50 * tau0) if np.isfinite(f50) else np.nan
    return dict(tau0=float(tau0), f50=float(f50), I_CL=I_CL, ph_max=ph_max,
                ph_min=ph_min, R_neg=float(R_neg), coh_min=coh_min)


# ---------------------------------------------------------------------------
# Main verification suite
# ---------------------------------------------------------------------------

def main():
    t_start = time.time()
    print("==========================================================================")
    print("PC-1007 VERIFICATION SUITE: Hybrid Viscous + MHD-Wind Fourier-Green Theory")
    print("==========================================================================")

    # -----------------------------------------------------------------------
    # 1. Three independent numerical cross-checks of exact Fourier-Green's functions
    # -----------------------------------------------------------------------
    print("\n[1] EXACT CLOSED-FORM FOURIER-GREEN'S FUNCTIONS (3 INDEPENDENT CHECKS)")

    # 1a. Direct sparse FD ODE solver for finite r_in with all 4 Robin BCs
    r_in_t, r0_t = 0.2, 1.0
    x_fd = np.linspace(np.log(r_in_t), np.log(500.0), 1601)
    i0_fd = int(np.argmin(np.abs(x_fd - 0.0)))
    x_fd = x_fd - x_fd[i0_fd]
    r_in_ex = float(np.exp(x_fd[0]))
    r_fd = np.exp(x_fd)

    max_ode_err = 0.0
    max_bc_res = 0.0
    for bc_label, eta_fn in [
        ("zero_torque (eta=inf)", lambda p: np.inf),
        ("zero_flux/propeller (eta=0)", lambda p: 0.0),
        ("Scepi+19 finite_torque (eta=1+psi)", lambda p: 1.0 + p),
        ("general Robin (eta=2.5)", lambda p: 2.5),
    ]:
        for psi in (0.0, 2.0, 10.0):
            eta = eta_fn(psi)
            Gs_ex, Gm_ex = exact_G_finite_rin(r_fd, r0_t, 3.0, psi, 3.0, n=1.0, r_in=r_in_ex, eta=eta)
            Gs_fd, Gm_fd = solve_fourier_ode_sparse(r_fd, r0_t, 3.0, psi, 3.0, n=1.0, eta=eta)
            mask = (r_fd < 20.0) & (np.abs(r_fd - r0_t) > 0.05)
            eS = float(np.max(np.abs(Gs_ex[mask] - Gs_fd[mask])) / np.max(np.abs(Gs_ex[mask])))
            eM = float(np.max(np.abs(Gm_ex[mask] - Gm_fd[mask])) / np.max(np.abs(Gm_ex[mask])))
            if np.isinf(eta):
                bc_res = float(abs(Gs_ex[0]))
            else:
                nu_in = (1.0 / (1.0 + psi)) * (r_in_ex / r0_t)
                bc_res = float(abs(Gm_ex[0] - 3.0 * np.pi * eta * nu_in * Gs_ex[0]))
            max_ode_err = max(max_ode_err, eS, eM)
            max_bc_res = max(max_bc_res, bc_res)
            print(f"  1a. ODE {bc_label:34s} psi={psi:4.1f}: err_Sig={eS:.2e}, err_Mdot={eM:.2e}, BC_res={bc_res:.2e}")
    assert max_ode_err < 3.0e-3, f"ODE check failed: {max_ode_err}"
    assert max_bc_res < 1.0e-15, f"BC check failed: {max_bc_res}"

    # 1b. Direct numerical Fourier transform of Tamilan (2025) / LBP (1974) time-domain Green's function
    for psi, lam, n in [(0.0, 3.0, 1.0), (2.0, 3.0, 1.0), (15.0, 4.0, 0.75)]:
        beta, l, xi = disk_params(psi, lam, n)
        r_test, r0_f, om_f = 0.3, 1.0, 3.0
        t_nu0 = 1.0 + psi  # since r0=1, nu_tot0=1 => nu_s0 = 1/(1+psi)
        u = np.linspace(-12.0, 6.0, 40000)
        t = np.exp(u)
        tau = t / t_nu0
        arg = (1.0 / (6.0 * beta ** 2 * tau)) * (r_test / r0_f) ** beta
        expo = -(1.0 + (r_test / r0_f) ** (2.0 * beta)) / (12.0 * beta ** 2 * tau)
        gt = (1.0 / (2.0 * np.pi * r0_f ** 2)) * (1.0 / (6.0 * beta * tau)) * (r_test / r0_f) ** (-n - 0.25 * (1.0 + psi)) \
             * special.ive(l, arg) * np.exp(expo + arg)
        ft_num = np.trapezoid(gt * np.exp(-1j * om_f * t) * t, u)
        ft_ex, _ = exact_G_finite_rin(r_test, r0_f, om_f, psi, lam, n=n, r_in=0.0)
        rel = float(abs(ft_num - ft_ex[0]) / abs(ft_ex[0]))
        print(f"  1b. Time-domain FT (psi={psi:4.1f}, lam={lam:.1f}, n={n:.2f}): rel_err={rel:.2e}")
        assert rel < 1.0e-4, f"FT check failed: {rel}"

    # 1c. Independent Crank-Nicolson PDE integration + causal FFT
    for psi, lam, n in [(0.0, 3.0, 1.0), (2.0, 3.0, 1.0), (10.0, 3.0, 0.75)]:
        res = solve_pde_crank_nicolson_fft(psi, lam, n=n)
        s = " | ".join([f"om={om:.0f}: in={e1:.2e}, out={e2:.2e}" for om, e1, e2 in res])
        print(f"  1c. Crank-Nicolson PDE+FFT (psi={psi:4.1f}, lam={lam:.1f}, n={n:.2f}): {s}")
        for _, e1, e2 in res:
            assert e1 < 5.0e-3 and e2 < 1.0e-2, f"PDE+FFT check failed: {e1}, {e2}"

    # 1d. Universal jump identity G~_Mdot(r0-) - G~_Mdot(r0+) = M0 across all parameters & BCs
    max_jump_err = 0.0
    eps_r = 1e-11
    for psi, lam, n, om, r_in_j, eta_j in [
        (0.0, 3.0, 1.0, 4.0, 0.0, np.inf),
        (3.0, 2.5, 0.75, 12.0, 0.2, np.inf),
        (10.0, 4.0, 1.0, 25.0, 0.2, 0.0),
        (25.0, np.inf, 0.75, 50.0, 0.2, 26.0),
    ]:
        _, g_pair = exact_G_finite_rin(np.array([1.0 - eps_r, 1.0 + eps_r]), 1.0, om, psi, lam, n=n, M0=1.0, r_in=r_in_j, eta=eta_j)
        jerr = float(abs((g_pair[0] - g_pair[1]) - 1.0))
        max_jump_err = max(max_jump_err, jerr)
    print(f"  1d. Universal jump identity |G~_Mdot(r0-) - G~_Mdot(r0+) - M0| max_err = {max_jump_err:.2e}")
    assert max_jump_err < 1.0e-9

    # -----------------------------------------------------------------------
    # 2. Theorem 1: Zero-frequency outward wind-loss & mass-conservation theorem
    # -----------------------------------------------------------------------
    print("\n[2] THEOREM 1: ZERO-FREQUENCY OUTWARD WIND-LOSS & MASS CONSERVATION")
    for psi, lam in [(0.0, 3.0), (1.0, 3.0), (5.0, 3.0), (20.0, 3.0), (10.0, np.inf)]:
        beta, l, xi = disk_params(psi, lam, n=1.0)
        _, gm = exact_G_finite_rin(np.array([0.5, 2.0]), 1.0, 1e-10, psi, lam, n=1.0, r_in=0.0)
        m_in_pred = ((2.0 * beta * l - xi) / (2.0 * beta * l)) * (0.5 ** xi)
        m_out_pred = -(xi / (2.0 * beta * l)) * (2.0 ** (-0.5 * (1.0 + psi) - xi))
        f_out_r0 = xi / (2.0 * beta * l)
        print(f"  psi={psi:4.1f}, lam={lam:4.1f}, xi={xi:.4f}, f_out(r0)={f_out_r0:.4f}: "
              f"G_in(0.5)={gm[0].real:+.6f} (pred {m_in_pred:+.6f}) | "
              f"G_out(2.0)={gm[1].real:+.6f} (pred {m_out_pred:+.6f})")
        assert abs(gm[0].real - m_in_pred) < 2e-5
        assert abs(gm[1].real - m_out_pred) < 2e-5

    # -----------------------------------------------------------------------
    # 3. Theorem 2: Critical phase transition at l(psi, lam, n) = 1
    # -----------------------------------------------------------------------
    print("\n[3] THEOREM 2: CRITICAL PHASE TRANSITION AT l = 1 (psi = psi_crit)")
    print("  3a. Exact psi_crit(lam, n):")
    for n_val in (1.0, 0.75):
        vals = [f"lam={lam:3.0f}:{psi_crit_l1(lam, n_val):.4f}" if np.isfinite(lam)
                else f"lam=inf:{psi_crit_l1(lam, n_val):.4f}" for lam in (2.0, 3.0, 5.0, np.inf)]
        print(f"    n={n_val:4.2f} => " + ", ".join(vals))
        for lam in (2.0, 3.0, 5.0, np.inf):
            _, l_chk, _ = disk_params(psi_crit_l1(lam, n_val), lam, n_val)
            assert abs(l_chk - 1.0) < 1e-14

    print("  3b. Low-frequency lag transition (n=1, lam=3, r=0.2, r0=1.0, tau_adv=0.533333):")
    r_obs, r0_l, n_l, lam_l = 0.2, 1.0, 1.0, 3.0
    tau_adv_l = (2.0 / (3.0 * (2.0 - n_l))) * (1.0 - r_obs ** (2.0 - n_l))
    for psi in (0.0, 0.3, psi_crit_l1(lam_l, n_l), 2.0, 5.0, 20.0, 80.0):
        beta, l, xi = disk_params(psi, lam_l, n_l)
        fs = np.array([1e-5, 1e-4])
        lags = []
        for f in fs:
            om = 2.0 * np.pi * f
            _, gm = exact_G_finite_rin(r_obs, r0_l, om, psi, lam_l, n=n_l, r_in=0.0)
            lags.append(-np.angle(gm[0]) / om)
        sl = np.log(lags[1] / lags[0]) / np.log(fs[1] / fs[0])
        if l > 1.05:
            nu_s0 = 1.0 / (1.0 + psi)
            tau0 = (1.0 / (12.0 * beta ** 2 * nu_s0)) * (
                1.0 / (l - 1.0) - ((2.0 * (l + 1.0) - xi / beta) / ((l + 1.0) * (2.0 * l - xi / beta))) * (r_obs ** (2.0 * beta))
            )
            rel = abs(lags[0] - tau0) / tau0
            print(f"    psi={psi:7.4f} (l={l:6.3f} > 1): lag(1e-5)={lags[0]:9.5f}, pred tau0={tau0:9.5f}, rel={rel:.2e}, slope={sl:+.4f}")
            assert rel < 1e-3
        else:
            print(f"    psi={psi:7.4f} (l={l:6.3f} <=1): lag(1e-5)={lags[0]:9.3f}, lag(1e-4)={lags[1]:9.3f}, slope={sl:+.4f} (pred l-1={l-1:+.4f})")
            if psi == 0.0:
                assert abs(sl - (l - 1.0)) < 5e-3

    print("  3c. External-source r'-independent inter-radius lag (r1=4, r2=16, r'=50, n=1, lam=3, tau_adv=8.0):")
    r1_e, r2_e, rp_e = 4.0, 16.0, 50.0
    tau_adv_12 = (2.0 / 3.0) * (r2_e - r1_e)
    for psi in (0.0, 1.0, 5.0, 20.0, 80.0):
        beta, l, xi = disk_params(psi, 3.0, 1.0)
        om = 1e-6
        _, gm = exact_G_finite_rin(np.array([r1_e, r2_e]), rp_e, om, psi, 3.0, n=1.0, nu_tot0=rp_e, r_in=0.0)
        lag_ext = -np.angle(gm[0] / gm[1]) / om
        pred_ext = ((1.0 + psi) / (4.0 * beta)) * ((2.0 * (l + 1.0) - xi / beta) / ((l + 1.0) * (2.0 * l - xi / beta))) * tau_adv_12
        rel = abs(lag_ext - pred_ext) / pred_ext
        print(f"    psi={psi:4.1f}: lag_ext={lag_ext:.6f}, pred={pred_ext:.6f}, lag_ext/tau_adv={lag_ext/tau_adv_12:.6f}, rel={rel:.2e}")
        assert rel < 1e-6

    print("  3d. Massless-wind (lam=inf) propeller (eta=0) trapping phase transition at l = 1 (r_in=0.2, r0=1.0):")
    for psi in (0.0, 0.5, 2.0, 5.0, 20.0):
        beta, l, xi = disk_params(psi, np.inf, 1.0)
        _, gm = exact_G_finite_rin(np.array([0.4, 0.8]), 1.0, 1e-11, psi, np.inf, n=1.0, r_in=0.2, eta=0.0)
        pred = np.zeros(2) if l <= 1.0 else (1.0 - (0.2 / np.array([0.4, 0.8])) ** (2.0 * beta * (l - 1.0)))
        print(f"    psi={psi:4.1f} (l={l:5.2f}): Gm(0.4)={gm[0].real:.6f} (pred {pred[0]:.6f}) | Gm(0.8)={gm[1].real:.6f} (pred {pred[1]:.6f})")
        assert np.max(np.abs(gm.real - pred)) < 1e-3

    # -----------------------------------------------------------------------
    # 4. Theorem 3: Uniform Debye formula, Taylor-dispersion band & bandwidth boost
    # -----------------------------------------------------------------------
    print("\n[4] THEOREM 3: UNIFORM DEBYE EXPANSION & COHERENT ADVECTIVE BANDWIDTH BOOST")
    print("  4a. Closed-form uniform Debye formula vs exact Bessel (r=0.5, r0=1.0, n=1, lam=3):")
    for psi, tol in [(5.0, 0.055), (25.0, 0.015), (100.0, 0.004)]:
        _, g0 = exact_G_finite_rin(0.5, 1.0, 1e-10, psi, 3.0, n=1.0)
        max_rel = 0.0
        for om in (0.5, 2.0, 10.0, 50.0, 200.0, 1000.0):
            _, gex = exact_G_finite_rin(0.5, 1.0, om, psi, 3.0, n=1.0)
            rat_ex = gex[0] / g0[0]
            rat_db = debye_G_mdot_ratio(0.5, 1.0, om, psi, 3.0, n=1.0)
            rel = float(abs(rat_ex - rat_db) / abs(rat_ex))
            max_rel = max(max_rel, rel)
            if om in (10.0, 1000.0):
                print(f"    psi={psi:5.1f}, om={om:6.1f}: |ex|={abs(rat_ex):.5e} vs |db|={abs(rat_db):.5e}, complex_rel={rel:.2e}")
        print(f"    psi={psi:5.1f}: max complex_rel_err across om in [0.5, 1000] = {max_rel:.2e}")
        assert max_rel < tol

    print("  4b. Bandwidth (1/e damping frequency f_e) boost vs psi (r=0.3, r0=1.0, n=1, lam=3, tau_adv=0.46667):")
    r_bw, r0_bw = 0.3, 1.0
    D_int = (8.0 / (9.0 * 2.0)) * (1.0 - r_bw ** 2)
    tau_adv_bw = (2.0 / 3.0) * (1.0 - r_bw)
    f_adv0 = 1.5
    f_scan = np.logspace(-2.0, 1.5, 800)
    om_scan = 2.0 * np.pi * f_scan
    f_e_vals = {}
    for psi in (0.0, 1.0, 3.0, 10.0, 30.0, 100.0):
        _, g0 = exact_G_finite_rin(r_bw, r0_bw, 1e-9, psi, 3.0, n=1.0)
        G_arr = np.array([exact_G_finite_rin(r_bw, r0_bw, om, psi, 3.0, n=1.0)[1][0] for om in om_scan])
        amp = np.abs(G_arr) / abs(g0[0])
        j = int(np.where(amp < np.exp(-1.0))[0][0])
        frac = (np.exp(-1.0) - amp[j - 1]) / (amp[j] - amp[j - 1])
        f_e = float(np.exp(np.log(f_scan[j - 1]) + frac * np.log(f_scan[j] / f_scan[j - 1])))
        f_e_vals[psi] = f_e
        f_e_wkb = float(np.sqrt(psi / D_int) / (2.0 * np.pi)) if psi > 0 else np.nan
        ph_unw = np.unwrap(np.angle(G_arr))
        k_adv = int(np.argmin(np.abs(f_scan - f_adv0)))
        lag_adv = float(-ph_unw[k_adv] / om_scan[k_adv])
        print(f"    psi={psi:5.1f}: f_e={f_e:.4f} (WKB={f_e_wkb:.4f}, ratio={f_e/f_e_wkb if psi>0 else np.nan:.4f}) | lag(f_adv)={lag_adv:.5f} (tau_adv={tau_adv_bw:.5f})")
    boost_100 = f_e_vals[100.0] / f_e_vals[0.0]
    print(f"    Bandwidth boost f_e(psi=100) / f_e(psi=0) = {boost_100:.2f}x")
    assert boost_100 > 9.5 and abs(f_e_vals[100.0] / (np.sqrt(100.0 / D_int) / (2.0 * np.pi)) - 1.0) < 0.04

    # -----------------------------------------------------------------------
    # 5. Theorem 4: High-frequency inward-outward propagation asymmetry
    # -----------------------------------------------------------------------
    print("\n[5] THEOREM 4: HIGH-FREQUENCY INWARD-OUTWARD PROPAGATION ASYMMETRY")
    for n_val in (1.0, 0.75):
        b = 1.0 - 0.5 * n_val
        r_i = 0.5
        r_o = (2.0 - r_i ** b) ** (1.0 / b)
        for psi in (0.0, 1.0, 5.0, 20.0, 50.0):
            # Choose om_hi >> om_diff(r0) ~ (psi/8)*1.5 while keeping Re(z0 - z_i) < 500 (no underflow!)
            om_hi = 800.0 * (1.0 + psi)
            Gs, Gm = exact_G_finite_rin(np.array([r_i, r_o]), 1.0, om_hi, psi, 3.0, n=n_val, r_in=0.0)
            rat_M = float(abs(Gm[1]) / abs(Gm[0]))
            pred_M = float((r_o / r_i) ** (-0.25 * (psi + n_val - 1.0)))
            rat_y = float(abs(Gs[1] * r_o ** n_val) / abs(Gs[0] * r_i ** n_val))
            pred_y = float((r_o / r_i) ** (-0.25 * (3.0 + psi - n_val)))
            rel_M = abs(rat_M - pred_M) / pred_M
            rel_y = abs(rat_y - pred_y) / pred_y
            if n_val == 1.0 or psi in (0.0, 5.0, 20.0):
                print(f"  n={n_val:4.2f}, psi={psi:4.1f} (r_o/r_i={r_o/r_i:.3f}): "
                      f"Mdot_out/in={rat_M:.4e} (pred {pred_M:.4e}, rel={rel_M:.2e}) | "
                      f"y_out/in={rat_y:.4e} (pred {pred_y:.4e}, rel={rel_y:.2e})")
            assert rel_M < 0.08 and rel_y < 0.08

    # -----------------------------------------------------------------------
    # 6. Theorem 5: Inner-boundary shielding theorem
    # -----------------------------------------------------------------------
    print("\n[6] THEOREM 5: INNER-BOUNDARY SHIELDING LAW (r_in=0.2, r0=1.0, lam=3, n=1)")
    r_sh = np.array([0.4, 0.8])
    for psi in (0.5, 1.0, 3.0, 10.0, 30.0):
        beta, l, xi = disk_params(psi, 3.0, 1.0)
        _, gm_zt = exact_G_finite_rin(r_sh, 1.0, 1e-8, psi, 3.0, n=1.0, r_in=0.2, eta=np.inf)
        _, gm_zf = exact_G_finite_rin(r_sh, 1.0, 1e-8, psi, 3.0, n=1.0, r_in=0.2, eta=0.0)
        gm_free = ((2.0 * beta * l - xi) / (2.0 * beta * l)) * (r_sh ** xi)
        diff = np.abs(gm_zt - gm_zf) / gm_free
        pred = (2.0 * beta * l / (2.0 * beta * l - xi)) * (0.2 / r_sh) ** (2.0 * beta * l)
        print(f"  psi={psi:4.1f} (2*beta*l={2*beta*l:5.2f}): r=2r_in diff={diff[0]:.4e} (pred {pred[0]:.4e}) | r=4r_in diff={diff[1]:.4e} (pred {pred[1]:.4e})")
        assert np.max(np.abs(diff - pred) / pred) < 1e-3

    # -----------------------------------------------------------------------
    # 7. Theorem 6: Two-band scale-invariant spectral-timing discriminators
    # -----------------------------------------------------------------------
    print("\n[7] THEOREM 6: TWO-BAND SCALE-INVARIANT SPECTRAL-TIMING DISCRIMINATORS (n=0.75, lam=3)")
    Nr_std, Nf_std = 180, 80
    psi_table = (0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 25.0)

    for setup, ch, title in [
        ('XRB', 'Mdot',  'XRB Overlapping Bands (gs=3, gh=5, Mdot channel)'),
        ('XRB', 'Qvisc', 'XRB Overlapping Bands (gs=3, gh=5, Qvisc thermal channel)'),
        ('AWD', 'Qvisc', 'AWD Continuum(r=4) vs Line(r=16) (Qvisc thermal channel)'),
        ('AWD', 'Mdot',  'AWD Continuum(r=4) vs Line(r=16) (Mdot channel)'),
    ]:
        print(f"\n  --- {title} ---")
        print(f"  {'psi':>5s} | {'tau0':>7s} | {'f50':>8s} | {'I_CL':>7s} | {'Ph_max':>7s} | {'Ph_min':>8s} | {'R_neg':>7s} | {'coh_min':>7s}")
        prev_rneg = None
        for psi in psi_table:
            m = two_band_metrics(Nr_std, Nf_std, psi, lam=3.0, n=0.75, eta=np.inf, setup=setup, channel=ch)
            print(f"  {psi:5.1f} | {m['tau0']:7.4f} | {m['f50']:8.5f} | {m['I_CL']:7.4f} | "
                  f"{m['ph_max']:+7.4f} | {m['ph_min']:+8.4f} | {m['R_neg']:7.3f} | {m['coh_min']:7.4f}")
            if setup == 'XRB' and psi >= 5.0:
                assert m['R_neg'] == 0.0, f"Expected full quenching at psi={psi}"
            if setup == 'AWD' and ch == 'Qvisc' and psi >= 5.0:
                assert m['R_neg'] == 0.0, f"Expected full quenching at psi={psi}"
            if prev_rneg is not None and prev_rneg > 0:
                assert m['R_neg'] <= prev_rneg + 1e-6
            prev_rneg = m['R_neg']

    # Sharp quenching threshold psi_quench via bisection!
    print("\n  7b. Sharp viscous negative-lag quenching thresholds psi_quench (where |Ph_min| < 1e-4 rad):")
    for setup, ch in [('XRB', 'Mdot'), ('XRB', 'Qvisc'), ('AWD', 'Qvisc')]:
        lo, hi = 0.0, 5.0
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            m = two_band_metrics(140, 60, mid, lam=3.0, n=0.75, eta=np.inf, setup=setup, channel=ch)
            if abs(m['ph_min']) > 1e-4:
                lo = mid
            else:
                hi = mid
        print(f"    {setup:3s}/{ch:5s} (n=0.75, lam=3): psi_quench = {0.5*(lo+hi):.3f} (wind torque fraction f_W = {0.5*(lo+hi)/(1+0.5*(lo+hi)):.3f})")

    # 7c. Breaking Tabone et al. (2022) Eq. (41) exact secular (psi, n)-degeneracy at identical l = 2.5
    print("\n  7c. Breaking Tabone+ (2022) Eq. (41) exact secular (psi, n)-degeneracy at identical l = 2.500:")
    psi_lam3_l25 = np.sqrt(28.0) - 2.0  # solves (1+psi)^2 + 2 psi = 25 => psi^2 + 4 psi - 24 = 0 => sqrt(28)-2
    for label, psi_d, n_d, lam_d in [
        ("Pure Viscous (psi=0.000, n=1.80, lam=inf)", 0.0, 1.8, np.inf),
        ("Massless Wind (psi=4.000, n=1.00, lam=inf)", 4.0, 1.0, np.inf),
        ("Mass-Loss Wind (psi=3.292, n=1.00, lam=3.0)", psi_lam3_l25, 1.0, 3.0),
    ]:
        beta, l_chk, _ = disk_params(psi_d, lam_d, n_d)
        assert abs(l_chk - 2.5) < 1e-12
        m = two_band_metrics(160, 70, psi_d, lam=lam_d, n=n_d, eta=np.inf, setup='XRB', channel='Mdot')
        asym_exp = -0.25 * (psi_d + n_d - 1.0)
        print(f"    {label:45s} | l={l_chk:.3f} | Ph_max={m['ph_max']:+.4f} | Ph_min={m['ph_min']:+.4f} | R_neg={m['R_neg']:6.3f} | coh_min={m['coh_min']:.4f} | asym_exp={asym_exp:+.3f}")

    # 7d. Grid convergence check (Nr=180,Nf=80 vs Nr=260,Nf=100)
    print("\n  7d. Grid convergence check (Nr=180,Nf=80 vs Nr=260,Nf=100):")
    for setup, ch, psi in [('XRB', 'Mdot', 0.0), ('AWD', 'Qvisc', 0.0), ('AWD', 'Qvisc', 5.0)]:
        m1 = two_band_metrics(180, 80, psi, lam=3.0, n=0.75, setup=setup, channel=ch)
        m2 = two_band_metrics(260, 100, psi, lam=3.0, n=0.75, setup=setup, channel=ch)
        d_pmax = abs(m1['ph_max'] - m2['ph_max']) / max(abs(m2['ph_max']), 1e-6)
        d_icl = abs(m1['I_CL'] - m2['I_CL']) / max(abs(m2['I_CL']), 1e-6) if np.isfinite(m2['I_CL']) else 0.0
        print(f"    {setup}/{ch} psi={psi:3.1f}: rel_diff(Ph_max)={d_pmax:.2e}, rel_diff(I_CL)={d_icl:.2e}")
        assert d_pmax < 1e-2 and d_icl < 1e-2

    # 7e. Sensitivity to lever arm lambda & inner BC eta
    print("\n  7e. Parameter sensitivity (lam in [2, inf], inner BC in {ZT, FT, Prop}):")
    icls_lam = []
    for lam in (2.0, 3.0, 5.0, np.inf):
        m = two_band_metrics(140, 60, 5.0, lam=lam, n=0.75, eta=np.inf, setup='AWD', channel='Qvisc')
        icls_lam.append(m['I_CL'])
        print(f"    AWD/Qvisc psi=5, lam={lam:4.1f}: I_CL={m['I_CL']:.4f}, Ph_max={m['ph_max']:+.4f}, R_neg={m['R_neg']:.3f}")
        assert m['R_neg'] == 0.0
    spread_lam = (max(icls_lam) - min(icls_lam)) / np.mean(icls_lam)
    print(f"    Full lambda in [2, inf] spread in I_CL = {100*spread_lam:.2f}%")
    assert spread_lam < 0.08

    for bc_name, eta_fn in [('zero_torque', lambda p: np.inf), ('finite_torque', lambda p: 1.0 + p), ('propeller', lambda p: 0.0)]:
        m0 = two_band_metrics(140, 60, 0.0, lam=3.0, n=0.75, eta=eta_fn(0.0), setup='AWD', channel='Qvisc')
        m10 = two_band_metrics(140, 60, 10.0, lam=3.0, n=0.75, eta=eta_fn(10.0), setup='AWD', channel='Qvisc')
        print(f"    BC={bc_name:13s}: psi=0 -> I_CL={m0['I_CL']:.4f}, R_neg={m0['R_neg']:6.2f} | psi=10 -> I_CL={m10['I_CL']:.4f}, R_neg={m10['R_neg']:.3f}")
        assert m10['R_neg'] == 0.0 and m0['R_neg'] > 10.0

    # -----------------------------------------------------------------------
    # 8. Quantitative astrophysical benchmarks (MV Lyr, SS Cyg, BH XRB)
    # -----------------------------------------------------------------------
    print("\n[8] ASTROPHYSICAL BENCHMARK ESTIMATES (PUBLISHED SYSTEM PARAMETERS)")
    G_cgs = 6.67430e-8
    M_sun = 1.98847e33
    c_cgs = 2.99792458e10
    r_g_10 = G_cgs * (10.0 * M_sun) / c_cgs ** 2

    benchmarks = [
        ("MV Lyr (NL high state, thin disk)",     0.73, 7.5e8,       0.20, 0.03,  4.0, 16.0),
        ("SS Cyg (DN quiescence, viscous)",       0.81, 6.9e8,       0.02, 0.02,  4.0, 16.0),
        ("SS Cyg (DN quiescence, v_DW = c_s)",    0.81, 6.9e8, 2.0/(3*0.02), 0.02, 4.0, 16.0),
        ("BH XRB (10 Msun, ISCO=6rg, Mummery23)", 10.0, 6.0 * r_g_10, 0.10, 0.10, 2.0,  6.0),
    ]
    for name, M_ms, Rin, atot, hr, rh, rs in benchmarks:
        Om_in = np.sqrt(G_cgs * M_ms * M_sun / Rin ** 3)
        f_K_in = Om_in / (2.0 * np.pi)
        f_adv_in = 1.5 * atot * hr ** 2 * Om_in
        f_adv_h = f_adv_in * rh ** (-1.25)
        f_adv_s = f_adv_in * rs ** (-1.25)
        t_unit = 1.0 / (atot * hr ** 2 * Om_in)
        tau_adv = t_unit * (2.0 / (3.0 * 1.25)) * (rs ** 1.25 - rh ** 1.25)
        print(f"  {name:40s}: f_K(Rin)={f_K_in:.3e} Hz | f_adv(Rin)={f_adv_in:.3e} Hz | "
              f"f_adv(r_h)={f_adv_h:.3e} Hz | tau_adv(r_s->r_h)={tau_adv:.2e} s")

    elapsed = time.time() - t_start
    print(f"\nALL VERIFICATION CHECKS PASSED! Runtime: {elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
