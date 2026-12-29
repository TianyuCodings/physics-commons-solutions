#!/usr/bin/env python3
"""
Independent verification suite for Physics Commons PC-1007 (PC-001007):
Exact Fourier-Green's Function Theory and Scale-Invariant Spectral-Timing
Discriminators for Hybrid Viscous + MHD-Wind-Driven Accretion Disks.

Uses only Python stdlib, numpy, and scipy (no network).
Verifies every analytical identity, Mummery (2026) arXiv:2601.11754 cross-check,
Theorems 1-6 (including corrected Theorem 4 along psi + n = 1 and psi=0, n!=1),
PDE/ODE/FT cross-checks, grid convergence, comprehensive driving-frequency and
parameter sensitivity studies, and astrophysical scale audits in SOLUTION.md
and CHANGES.md.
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
    """Return (beta, l, xi) for diffusivity index n < 2, torque ratio psi >= 0, lever arm lam > 1."""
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


def eval_G_matrices(r_grid, omega, psi, lam, n=1.0, nu_tot_1=1.0, r_in=0.0, eta=np.inf):
    """
    Vectorized, overflow-free exact (G~_y, G~_Mdot) matrices on r_obs = r_src = r_grid
    with exact midpoint averaging across the unit jump discontinuity at r_obs == r_src.
    Here y = nu_SS * Sigma and nu_tot(r) = nu_tot_1 * r^n.
    """
    beta, l, xi = disk_params(psi, lam, n)
    nu_s1 = nu_tot_1 / (1.0 + psi)
    k1 = np.sqrt(1j * omega / (3.0 * nu_s1)) / beta

    r_grid = np.atleast_1d(np.asarray(r_grid, dtype=float))
    z = k1 * r_grid ** beta

    Il, Ilm = special.ive(l, z), special.ive(l - 1.0, z)
    Kl, Klm = special.kve(l, z), special.kve(l - 1.0, z)
    Ao_in = z * Ilm - (xi / beta) * Il
    Ao_out = -z * Klm - (xi / beta) * Kl

    p = -0.25 * (1.0 + psi)
    log_rr = np.log(r_grid[:, None] / r_grid[None, :])
    outward = r_grid[:, None] > r_grid[None, :]

    arg_in = p * log_rr + (np.abs(z.real)[:, None] - z[None, :])
    arg_out = p * log_rr + (np.abs(z.real)[None, :] - z[:, None])
    arg_sel = np.where(outward, arg_out, arg_in)
    e_sel = np.exp(np.clip(arg_sel.real, -700.0, 700.0) + 1j * arg_sel.imag)

    Gy = (1.0 / (6.0 * np.pi * beta)) * np.where(
        outward, Kl[:, None] * Il[None, :], Il[:, None] * Kl[None, :]
    ) * e_sel
    Gm = np.where(
        outward, Ao_out[:, None] * Il[None, :], Ao_in[:, None] * Kl[None, :]
    ) * e_sel

    idx = np.arange(len(r_grid))
    e_dg = np.exp(np.abs(z.real) - z)
    Gm[idx, idx] = 0.5 * (Ao_in * Kl + Ao_out * Il) * e_dg

    if r_in > 0.0:
        z_in = k1 * r_in ** beta
        if np.isinf(eta):
            c_scaled = -special.ive(l, z_in) / special.kve(l, z_in)
        else:
            a_bc = (xi + 0.5 * eta) / beta
            num = z_in * special.ive(l - 1.0, z_in) - a_bc * special.ive(l, z_in)
            den = z_in * special.kve(l - 1.0, z_in) + a_bc * special.kve(l, z_in)
            c_scaled = num / den
        arg_bc = p * log_rr + (np.abs(z_in.real) + z_in - z[:, None] - z[None, :])
        ebc = np.where(arg_bc.real > -650.0,
                       np.exp(np.clip(arg_bc.real, -700.0, 700.0) + 1j * arg_bc.imag), 0.0)
        Gy += (1.0 / (6.0 * np.pi * beta)) * c_scaled * (Kl[:, None] * Kl[None, :]) * ebc
        Gm += c_scaled * (Ao_out[:, None] * Kl[None, :]) * ebc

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


# ---------------------------------------------------------------------------
# Spectral-timing transfer bank & metrics (supports arbitrary kappa_br)
# ---------------------------------------------------------------------------

def build_transfer_bank(Nr, freqs, psi, lam=3.0, n=0.75, eta=np.inf,
                        r_in=1.0, r_out=150.0, awd_bands=(4.0, 16.0)):
    """
    Exact O(Nf * Nr) semiseparable sweep computing (H_tr, S_tr) across all (setup, channel)
    pairs simultaneously. Exploits the exact rank-1 lower/upper separability of Eqs. (8)-(9)
    with shift-stabilized step factors |q| = |exp(-(z_j - z_{j-1}))| <= 1 (overflow-free and
    identical to direct O(Nf * Nr^2) matrix multiplication to < 1e-14).
    """
    r_grid = np.exp(np.linspace(np.log(r_in * 1.005), np.log(r_out), Nr))
    dx = np.log(r_grid[1] / r_grid[0])
    dr = r_grid * dx
    beta, l, xi = disk_params(psi, lam, n)
    nu_s1 = 1.0 / (1.0 + psi)

    rh, rs = awd_bands
    hp_x = r_grid ** (-5.0) * (1.0 - np.sqrt(r_in / r_grid))
    sp_x = r_grid ** (-3.0) * (1.0 - np.sqrt(r_in / r_grid))
    hw_x, sw_x = (hp_x * dr) / np.sum(hp_x * dr), (sp_x * dr) / np.sum(sp_x * dr)

    hp_a = np.exp(-0.5 * ((np.log(r_grid) - np.log(rh)) / 0.35) ** 2) / r_grid
    sp_a = np.exp(-0.5 * ((np.log(r_grid) - np.log(rs)) / 0.35) ** 2) / r_grid
    hw_a, sw_a = (hp_a * dr) / np.sum(hp_a * dr), (sp_a * dr) / np.sum(sp_a * dr)

    scale_q = (r_grid / r_in) ** (-xi)
    W_m = np.stack([hw_x, sw_x, hw_a, sw_a], axis=0)
    W_y = np.stack([hw_x * scale_q, sw_x * scale_q, hw_a * scale_q, sw_a * scale_q], axis=0) / (6.0 * np.pi * beta)

    Nf = len(freqs)
    k1 = np.sqrt(1j * (2.0 * np.pi * freqs) / (3.0 * nu_s1)) / beta
    z = k1[:, None] * (r_grid[None, :] ** beta)

    Il, Ilm = special.ive(l, z), special.ive(l - 1.0, z)
    Kl, Klm = special.kve(l, z), special.kve(l - 1.0, z)
    Ao_in = z * Ilm - (xi / beta) * Il
    Ao_out = -z * Klm - (xi / beta) * Kl

    p = -0.25 * (1.0 + psi)
    rp, rmp = r_grid ** p, r_grid ** (-p)
    e_im = np.exp(-1j * z.imag)
    q = np.exp(-(z[:, 1:] - z[:, :-1]))

    a_all = np.concatenate([
        (W_m * rp[None, :])[:, None, :] * (Ao_in * e_im)[None, :, :],
        (W_y * rp[None, :])[:, None, :] * (Il * e_im)[None, :, :],
    ], axis=0)
    b_all = np.concatenate([
        (W_m * rp[None, :])[:, None, :] * Ao_out[None, :, :],
        (W_y * rp[None, :])[:, None, :] * Kl[None, :, :],
    ], axis=0)

    P = np.zeros_like(a_all)
    cur = np.zeros((8, Nf), dtype=complex)
    for j in range(1, Nr):
        cur = q[:, j - 1][None, :] * (cur + a_all[:, :, j - 1])
        P[:, :, j] = cur

    Q = np.zeros_like(b_all)
    cur = np.zeros((8, Nf), dtype=complex)
    for j in range(Nr - 2, -1, -1):
        cur = q[:, j][None, :] * (cur + b_all[:, :, j + 1])
        Q[:, :, j] = cur

    diag_all = np.concatenate([
        W_m[:, None, :] * (0.5 * (Ao_in * Kl + Ao_out * Il) * e_im)[None, :, :],
        W_y[:, None, :] * (Il * Kl * e_im)[None, :, :],
    ], axis=0)
    res = (rmp[None, None, :] * Kl[None, :, :]) * P + (rmp[None, None, :] * (Il * e_im)[None, :, :]) * Q + diag_all

    if r_in > 0.0:
        z_in = k1 * (r_in ** beta)
        if np.isinf(eta):
            c_s = -special.ive(l, z_in) / special.kve(l, z_in)
        else:
            a_bc = (xi + 0.5 * eta) / beta
            c_s = (z_in * special.ive(l - 1.0, z_in) - a_bc * special.ive(l, z_in)) / (
                z_in * special.kve(l - 1.0, z_in) + a_bc * special.kve(l, z_in)
            )
        dz = z - z_in[:, None]
        e_dz = np.where(dz.real < 650.0, np.exp(-np.clip(dz.real, 0.0, 700.0) - 1j * dz.imag), 0.0)
        S_bc = np.sum(b_all * e_dz[None, :, :], axis=2)
        res += S_bc[:, :, None] * ((c_s * np.exp(-1j * z_in.imag))[None, :, None] * (rmp[None, None, :] * (Kl * e_dz)[None, :, :]))

    trs = {
        ('XRB', 'Mdot'):  (res[0], res[1]),
        ('AWD', 'Mdot'):  (res[2], res[3]),
        ('XRB', 'Qvisc'): (res[4], res[5]),
        ('AWD', 'Qvisc'): (res[6], res[7]),
    }
    return dict(r_grid=r_grid, dx=dx, xi=xi, freqs=freqs, trs=trs, n=n, r_in=r_in)


def metrics_from_bank(bank, setup, channel, kappa_br=1.0, coh_cut=1e-3, f_min=None, f_max=None):
    """Evaluate two-band cross-spectral observables from a precomputed transfer bank for any kappa_br = f_br/f_adv."""
    freqs = bank['freqs']
    Htr, Str = bank['trs'][(setup, channel)]
    mask = np.ones(len(freqs), dtype=bool)
    if f_min is not None:
        mask &= freqs >= f_min
    if f_max is not None:
        mask &= freqs <= f_max
    freqs = freqs[mask]
    Htr = Htr[mask]
    Str = Str[mask]

    r_grid, dx, xi, n, r_in = bank['r_grid'], bank['dx'], bank['xi'], bank['n'], bank['r_in']
    f_br = kappa_br * 1.5 * r_grid ** (n - 2.0)
    gw = dx * (r_grid / r_in) ** (2.0 * xi)
    Ssig = (2.0 / np.pi) * f_br[None, :] / (freqs[:, None] ** 2 + f_br[None, :] ** 2)
    W = gw[None, :] * Ssig

    Sh = np.sum(W * np.abs(Htr) ** 2, axis=1)
    Ss = np.sum(W * np.abs(Str) ** 2, axis=1)
    Chs = np.sum(W * Str * np.conj(Htr), axis=1)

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

    valid = coh > coh_cut
    ph_max = float(np.max(ph_unw[valid])) if np.any(valid) else 0.0
    ph_min = float(min(0.0, np.min(ph_unw[valid]))) if np.any(valid) else 0.0
    R_neg = abs(ph_min) / ph_max if ph_max > 1e-6 else np.inf
    return dict(
        tau0=float(tau0), f50=float(f50),
        I_CL=float(f50 * tau0) if np.isfinite(f50) else np.nan,
        ph_max=ph_max, ph_min=ph_min, R_neg=float(R_neg), coh_min=float(np.min(coh))
    )


def two_band_single(Nr, freqs, psi, lam=3.0, n=0.75, eta=np.inf, setup='XRB', channel='Mdot',
                    kappa_br=1.0, awd_bands=(4.0, 16.0)):
    """Single-setup evaluation (matches exact previous routine when kappa_br=1.0)."""
    bank = build_transfer_bank(Nr, freqs, psi, lam=lam, n=n, eta=eta, awd_bands=awd_bands)
    return metrics_from_bank(bank, setup, channel, kappa_br=kappa_br)


# ---------------------------------------------------------------------------
# Main verification suite
# ---------------------------------------------------------------------------

def main():
    t_start = time.time()
    print("==========================================================================")
    print("PC-1007 VERIFICATION SUITE (REVISED): Hybrid Viscous + MHD-Wind Theory")
    print("==========================================================================")

    # -----------------------------------------------------------------------
    # 1. Exact closed-form Fourier-Green's functions + Mummery (2026) cross-check
    # -----------------------------------------------------------------------
    print("\n[1] EXACT FOURIER-GREEN'S FUNCTIONS & MUMMERY (2026, arXiv:2601.11754) CROSS-CHECK")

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

    # 1b. Exact cross-check against Mummery (2026, arXiv:2601.11754) Sec. 4, App. B.2 & Sec. 6 Eq. (72) & Eq. (76)
    print("  1b. Mummery (2026, arXiv:2601.11754) Sec. 4 / App. B.2 / Sec. 6 Eq. (72) cross-check:")
    r_chk = np.array([0.3, 0.7, 1.5, 3.0])
    om_chk = 4.0
    max_m72_err = 0.0
    for psi, lam, n in [(0.0, 3.0, 0.5), (0.0, 3.0, 1.0), (2.0, 3.0, 0.75), (10.0, 4.0, 1.0), (5.0, np.inf, 0.5)]:
        nu_s0 = 1.0 / (1.0 + psi)
        beta, l, xi = disk_params(psi, lam, n)
        mu = n - 0.5
        w = 1.5 * nu_s0  # GM = 1, r0 = 1
        b_M = (3.0 - 2.0 * mu) / 4.0
        if psi == 0.0:
            a_M, c_M = 0.0, 1.0 / (3.0 - 2.0 * mu)
        elif np.isinf(lam):
            a_M, c_M = -0.25 * psi, (1.0 + psi) / (3.0 - 2.0 * mu)
        else:
            Gamma = lam - 1.0
            t_w0 = 8.0 * Gamma / (3.0 * psi * nu_s0)
            t_tilde = 0.5 * w * t_w0
            a_M = -Gamma / (2.0 * t_tilde)
            c_M = np.sqrt(1.0 + (4.0 * Gamma ** 2 + 4.0 * Gamma * t_tilde + 8.0 * t_tilde) / t_tilde ** 2) / (3.0 - 2.0 * mu)
        t_v0 = 2.0 / ((3.0 - 2.0 * mu) ** 2 * w)
        beta_M = (1.0 + 1j) * np.sqrt(0.5 * om_chk)  # = sqrt(i * omega) = (1+i)*sqrt(pi*f)
        g_r = 2.0 * np.sqrt(t_v0) * r_chk ** b_M
        g_0 = 2.0 * np.sqrt(t_v0)
        q_r = r_chk ** (0.25 + a_M)
        IK = np.where(r_chk < 1.0, special.iv(c_M, beta_M * g_r) * special.kv(c_M, beta_M * g_0),
                      special.iv(c_M, beta_M * g_0) * special.kv(c_M, beta_M * g_r))
        # Normalized Eq. (72) for xi_M = r * Sigma * W^r_phi
        G_xi_M72 = 2.0 * (w * b_M / (4.0 * np.pi)) * (4.0 * t_v0) * q_r * IK
        Gs_ours, _ = exact_G_finite_rin(r_chk, 1.0, om_chk, psi, lam, n=n, r_in=0.0)
        G_xi_ours = r_chk * (w * r_chk ** mu) * Gs_ours
        err = float(np.max(np.abs(G_xi_ours - G_xi_M72) / np.abs(G_xi_ours)))
        max_m72_err = max(max_m72_err, err)
        print(f"    psi={psi:4.1f}, lam={lam:4.1f}, n={n:4.2f}: (a,b,c)=({a_M:+.3f},{b_M:.3f},{c_M:.4f}) vs (-psi/4,beta,l)=({-psi/4:+.3f},{beta:.3f},{l:.4f}), Eq.(72) rel_err={err:.2e}")
        assert abs(a_M + 0.25 * psi) < 1e-14 and abs(b_M - beta) < 1e-14 and abs(c_M - l) < 1e-14
    assert max_m72_err < 1e-13

    # Verify Mummery Eq. (76) at eps_w=0 (psi=0, n=0.5, both r<r0 and r>r0) AND vanishing f->0 outward flux for eps_w>0
    beta0, l0, _ = disk_params(0.0, 3.0, 0.5)  # b=3/4, l=1/3
    z_m = (1.0 + 1j) * np.sqrt(0.5 * om_chk) * (2.0 / np.sqrt(12.0 * beta0 ** 2)) * r_chk ** 0.75
    z_m0 = (1.0 + 1j) * np.sqrt(0.5 * om_chk) * (2.0 / np.sqrt(12.0 * beta0 ** 2))
    # Eq. (76) at eps_w = 0: +z * r^{-1/4} K_{1/3}(z0) I_{-2/3}(z) for r<r0, -z * r^{-1/4} I_{1/3}(z0) K_{-2/3}(z) for r>r0
    Gm_M76 = np.where(r_chk < 1.0,
                      +r_chk ** (-0.25) * z_m * special.kv(1.0 / 3.0, z_m0) * special.iv(-2.0 / 3.0, z_m),
                      -r_chk ** (-0.25) * z_m * special.iv(1.0 / 3.0, z_m0) * special.kv(-2.0 / 3.0, z_m))
    _, Gm_ours0 = exact_G_finite_rin(r_chk, 1.0, om_chk, 0.0, 3.0, n=0.5, r_in=0.0)
    err_M76 = float(np.max(np.abs(Gm_ours0 - Gm_M76) / np.abs(Gm_ours0)))
    # Check Mummery Eq. (76) outward branch at eps_w = 0.5 as f -> 0: vanishes identically!
    eps_w = 0.5
    nu_e = 1.0 / 3.0 + (4.0 / 3.0) * eps_w
    z_tiny = (1.0 + 1j) * np.sqrt(0.5 * 1e-10) * (2.0 / np.sqrt(12.0 * beta0 ** 2))
    out_M76_dc = abs(z_tiny * (2.0 ** (0.5 + eps_w)) * special.iv(nu_e, z_tiny) * special.kv(nu_e - 1.0, z_tiny * 2.0 ** 0.75))
    print(f"    Mummery Eq. (76) torque-free (eps_w=0, n=0.5, both r<r0 & r>r0) rel_err = {err_M76:.2e}")
    print(f"    Mummery Eq. (76) constant-eps_w=0.5 outward DC |G~_Mdot(r=2, f->0)| = {out_M76_dc:.2e} (vanishes; vs nonzero negative DC flux in Eq. 10)")
    assert err_M76 < 1e-13 and out_M76_dc < 1e-8

    # 1c. Direct numerical Fourier transform of time-domain Green's function (LBP 1974 / Tamilan 2025 / Mummery 2026)
    for psi, lam, n in [(0.0, 3.0, 1.0), (2.0, 3.0, 1.0), (15.0, 4.0, 0.75)]:
        beta, l, xi = disk_params(psi, lam, n)
        r_test, r0_f, om_f = 0.3, 1.0, 3.0
        t_nu0 = 1.0 + psi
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
        print(f"  1c. Time-domain FT (psi={psi:4.1f}, lam={lam:.1f}, n={n:.2f}): rel_err={rel:.2e}")
        assert rel < 1.0e-4

    # 1d. Independent Crank-Nicolson PDE integration + causal FFT
    for psi, lam, n in [(0.0, 3.0, 1.0), (2.0, 3.0, 1.0), (10.0, 3.0, 0.75)]:
        res = solve_pde_crank_nicolson_fft(psi, lam, n=n)
        s = " | ".join([f"om={om:.0f}: in={e1:.2e}, out={e2:.2e}" for om, e1, e2 in res])
        print(f"  1d. Crank-Nicolson PDE+FFT (psi={psi:4.1f}, lam={lam:.1f}, n={n:.2f}): {s}")
        for _, e1, e2 in res:
            assert e1 < 5.0e-3 and e2 < 1.0e-2

    # 1e. Universal jump identity G~_Mdot(r0-) - G~_Mdot(r0+) = M0 across all parameters & BCs
    max_jump_err = 0.0
    eps_r = 1e-11
    for psi, lam, n, om, r_in_j, eta_j in [
        (0.0, 3.0, 1.0, 4.0, 0.0, np.inf),
        (3.0, 2.5, 0.75, 12.0, 0.2, np.inf),
        (10.0, 4.0, 1.0, 25.0, 0.2, 0.0),
        (25.0, np.inf, 0.75, 50.0, 0.2, 26.0),
    ]:
        _, g_pair = exact_G_finite_rin(np.array([1.0 - eps_r, 1.0 + eps_r]), 1.0, om, psi, lam, n=n, M0=1.0, r_in=r_in_j, eta=eta_j)
        max_jump_err = max(max_jump_err, float(abs((g_pair[0] - g_pair[1]) - 1.0)))
    print(f"  1e. Universal jump identity |G~_Mdot(r0-) - G~_Mdot(r0+) - M0| max_err = {max_jump_err:.2e}")
    assert max_jump_err < 1.0e-9

    # -----------------------------------------------------------------------
    # 2. Theorem 1: Zero-frequency outward wind-loss & mass conservation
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
        assert abs(gm[0].real - m_in_pred) < 2e-5 and abs(gm[1].real - m_out_pred) < 2e-5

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
    # 5. Theorem 4 (CORRECTED): High-frequency asymmetry governed by psi + n - 1
    # -----------------------------------------------------------------------
    print("\n[5] THEOREM 4 (CORRECTED): HIGH-FREQUENCY ASYMMETRY & SYMMETRY LINE psi + n = 1")
    print("  5a. Exact 1:1 high-f symmetry along the ENTIRE line psi + n = 1 (massless lam=inf & finite lam=3):")
    for lam_s in (np.inf, 3.0):
        for n_val, psi in [(1.0, 0.0), (0.75, 0.25), (0.50, 0.50), (0.25, 0.75)]:
            b = 1.0 - 0.5 * n_val
            r_i = 0.5
            r_o = (2.0 - r_i ** b) ** (1.0 / b)
            beta, l, xi = disk_params(psi, lam_s, n_val)
            om_hi = 2000.0 * (1.0 + psi)
            _, Gm = exact_G_finite_rin(np.array([r_i, r_o]), 1.0, om_hi, psi, lam_s, n=n_val, r_in=0.0)
            rat_M = float(abs(Gm[1]) / abs(Gm[0]))
            print(f"    lam={lam_s:4.1f}, n={n_val:4.2f}, psi={psi:4.2f} (l={l:.3f}, psi+n-1=0): Mdot_out/in={rat_M:.6f} (pred 1.000000, diff={abs(rat_M-1.0):.2e})")
            if np.isinf(lam_s):
                assert abs(l - 0.5) < 1e-14 and abs(rat_M - 1.0) < 1e-10
            else:
                assert abs(rat_M - 1.0) < 1e-3

    print("  5b. Purely viscous (psi=0) disks with n != 1 ALREADY break 1:1 symmetry without any wind:")
    for n_val in (0.50, 0.75, 1.00, 1.25, 1.50):
        b = 1.0 - 0.5 * n_val
        r_i = 0.5
        r_o = (2.0 - r_i ** b) ** (1.0 / b)
        om_hi = 2000.0
        Gs, Gm = exact_G_finite_rin(np.array([r_i, r_o]), 1.0, om_hi, 0.0, 3.0, n=n_val, r_in=0.0)
        rat_M = float(abs(Gm[1]) / abs(Gm[0]))
        pred_M = float((r_o / r_i) ** (-0.25 * (n_val - 1.0)))
        rat_y = float(abs(Gs[1] * r_o ** n_val) / abs(Gs[0] * r_i ** n_val))
        pred_y = float((r_o / r_i) ** (-0.25 * (3.0 - n_val)))
        print(f"    psi=0.0, n={n_val:4.2f} (r_o/r_i={r_o/r_i:.3f}): Mdot_out/in={rat_M:.6f} (pred {pred_M:.6f}, rel={abs(rat_M-pred_M)/pred_M:.2e}) | "
              f"y_out/in={rat_y:.6f} (pred {pred_y:.6f})")
        assert abs(rat_M - pred_M) / pred_M < 1e-2 and abs(rat_y - pred_y) / pred_y < 1e-2
        if n_val < 1.0:
            assert rat_M > 1.05  # outward > inward without wind!
        elif n_val > 1.0:
            assert rat_M < 0.95  # outward < inward without wind!

    print("  5c. Wind-torque suppression for psi + n > 1 (n=1.00 & n=0.75, lam=3):")
    for n_val in (1.0, 0.75):
        b = 1.0 - 0.5 * n_val
        r_i = 0.5
        r_o = (2.0 - r_i ** b) ** (1.0 / b)
        for psi in (0.0, 1.0, 5.0, 20.0, 50.0):
            if n_val == 0.75 and psi in (1.0, 50.0):
                continue
            om_hi = 800.0 * (1.0 + psi)
            Gs, Gm = exact_G_finite_rin(np.array([r_i, r_o]), 1.0, om_hi, psi, 3.0, n=n_val, r_in=0.0)
            rat_M = float(abs(Gm[1]) / abs(Gm[0]))
            pred_M = float((r_o / r_i) ** (-0.25 * (psi + n_val - 1.0)))
            rat_y = float(abs(Gs[1] * r_o ** n_val) / abs(Gs[0] * r_i ** n_val))
            pred_y = float((r_o / r_i) ** (-0.25 * (3.0 + psi - n_val)))
            rel_M = abs(rat_M - pred_M) / pred_M
            rel_y = abs(rat_y - pred_y) / pred_y
            print(f"    n={n_val:4.2f}, psi={psi:4.1f} (r_o/r_i={r_o/r_i:.3f}): "
                  f"Mdot_out/in={rat_M:.4e} (pred {pred_M:.4e}, rel={rel_M:.2e}) | "
                  f"y_out/in={rat_y:.4e} (pred {pred_y:.4e}, rel={rel_y:.2e})")
            assert rel_M < 0.04 and rel_y < 0.04

    # -----------------------------------------------------------------------
    # 6. Theorem 5: Inner-boundary shielding law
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
    # 7. Theorem 6: Two-band spectral-timing discriminators & sensitivity study
    # -----------------------------------------------------------------------
    print("\n[7] THEOREM 6: TWO-BAND SPECTRAL-TIMING DISCRIMINATORS & SENSITIVITY STUDY (n=0.75, lam=3)")
    Nr_std, Nf_std = 180, 80
    freqs_xrb_orig = np.logspace(-3.0, 0.8, Nf_std)
    freqs_awd_orig = np.logspace(-3.5, 0.2, Nf_std)
    psi_table = (0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 25.0)

    # Precompute baseline banks on original XRB & AWD grids (exact match to previous Table!)
    banks_xrb_std = {psi: build_transfer_bank(Nr_std, freqs_xrb_orig, psi, lam=3.0, n=0.75) for psi in psi_table}
    banks_awd_std = {psi: build_transfer_bank(Nr_std, freqs_awd_orig, psi, lam=3.0, n=0.75) for psi in psi_table}

    print("\n  7a. Baseline two-band table at kappa_br = f_br/f_adv = 1.0 (zero-torque r_in=1, n=0.75, lam=3):")
    for setup, ch, banks_use, title in [
        ('XRB', 'Mdot',  banks_xrb_std, 'XRB Overlapping Bands (gs=3, gh=5, Mdot channel, kappa_br=1)'),
        ('XRB', 'Qvisc', banks_xrb_std, 'XRB Overlapping Bands (gs=3, gh=5, Qvisc thermal channel, kappa_br=1)'),
        ('AWD', 'Qvisc', banks_awd_std, 'AWD Continuum(r=4) vs Line(r=16) (Qvisc thermal channel, kappa_br=1)'),
        ('AWD', 'Mdot',  banks_awd_std, 'AWD Continuum(r=4) vs Line(r=16) (Mdot channel, kappa_br=1)'),
    ]:
        print(f"\n  --- {title} ---")
        print(f"  {'psi':>5s} | {'tau0':>7s} | {'f50':>8s} | {'I_CL':>7s} | {'Ph_max':>7s} | {'Ph_min':>8s} | {'R_neg':>7s} | {'coh_min':>7s}")
        prev_rneg = None
        for psi in psi_table:
            m = metrics_from_bank(banks_use[psi], setup, ch, kappa_br=1.0)
            print(f"  {psi:5.1f} | {m['tau0']:7.4f} | {m['f50']:8.5f} | {m['I_CL']:7.4f} | "
                  f"{m['ph_max']:+7.4f} | {m['ph_min']:+8.4f} | {m['R_neg']:7.3f} | {m['coh_min']:7.4f}")
            if (setup == 'XRB' or ch == 'Qvisc') and psi >= 5.0:
                assert m['R_neg'] == 0.0
            if prev_rneg is not None and prev_rneg > 0:
                assert m['R_neg'] <= prev_rneg + 1e-6
            prev_rneg = m['R_neg']

    # 7b. Comprehensive kappa_br = f_br / f_adv sensitivity study of psi_quench (original & extended f-grids)
    print("\n  7b. Driving break-frequency sensitivity study: psi_quench(kappa_br = f_br / f_adv):")
    freqs_xrb_b = np.logspace(-3.0, 0.8, 60)
    freqs_awd_b = np.logspace(-3.5, 0.2, 60)
    freqs_ext = np.logspace(-3.5, 2.5, 100)
    f_xrb_ext = freqs_ext[freqs_ext >= 1e-3]

    # Precompute coarse transfer banks on psi in [0, 3.4] ONCE to bracket ALL kappas & channels simultaneously!
    psi_coarse = np.linspace(0.0, 3.4, 18)  # step 0.2
    coarse_xrb = [build_transfer_bank(140, freqs_xrb_b, p, lam=3.0, n=0.75) for p in psi_coarse]
    coarse_awd = [build_transfer_bank(140, freqs_awd_b, p, lam=3.0, n=0.75) for p in psi_coarse]
    coarse_ext = [build_transfer_bank(140, freqs_ext, p, lam=3.0, n=0.75) for p in psi_coarse]

    def fast_psi_quench(setup, ch, freqs_use, coarse_banks, kappa_br, f_min=None, Nr_b=140):
        p0 = metrics_from_bank(coarse_banks[0], setup, ch, kappa_br=kappa_br, f_min=f_min)['ph_min']
        if abs(p0) <= 1e-4:
            return 0.0, p0
        lo, hi = 0.0, float(psi_coarse[-1])
        for idx_p in range(1, len(psi_coarse)):
            pm = metrics_from_bank(coarse_banks[idx_p], setup, ch, kappa_br=kappa_br, f_min=f_min)['ph_min']
            if abs(pm) <= 1e-4:
                lo, hi = float(psi_coarse[idx_p - 1]), float(psi_coarse[idx_p])
                break
        # 8 bisection steps on a 0.2-wide bracket -> precision < 8e-4!
        for _ in range(8):
            mid = 0.5 * (lo + hi)
            mm = two_band_single(Nr_b, freqs_use, mid, lam=3.0, n=0.75, setup=setup, channel=ch, kappa_br=kappa_br)
            if abs(mm['ph_min']) > 1e-4:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi), p0

    # Original frequency windows (exact reproduction of Reviewer Point 3!)
    print("    (i) Original frequency windows (XRB f <= 10^0.8, AWD f <= 10^0.2; Nr=140, Nf=60):")
    orig_quench = {}
    for setup, ch, fu, cb in [
        ('XRB', 'Mdot', freqs_xrb_b, coarse_xrb),
        ('XRB', 'Qvisc', freqs_xrb_b, coarse_xrb),
        ('AWD', 'Qvisc', freqs_awd_b, coarse_awd),
    ]:
        row = []
        for kap in (0.1, 1.0, 3.0, 10.0, 30.0):
            pq, pm0 = fast_psi_quench(setup, ch, fu, cb, kap)
            orig_quench[(setup, ch, kap)] = pq
            row.append(f"kap={kap:4.1f}: {pq:.3f}")
        print(f"      {setup:3s}/{ch:5s} => " + " | ".join(row))
    # Assert reviewer's exact checks:
    assert abs(orig_quench[('XRB', 'Mdot', 1.0)] - 2.923) < 0.01
    assert abs(orig_quench[('XRB', 'Mdot', 10.0)] - 0.587) < 0.01
    assert abs(orig_quench[('XRB', 'Qvisc', 1.0)] - 3.158) < 0.01
    assert abs(orig_quench[('AWD', 'Qvisc', 1.0)] - 2.303) < 0.01
    assert abs(orig_quench[('AWD', 'Qvisc', 10.0)] - 0.235) < 0.01
    assert orig_quench[('XRB', 'Mdot', 30.0)] == 0.0 and orig_quench[('AWD', 'Qvisc', 30.0)] == 0.0

    # Extended frequency windows (removing finite-f_max clipping; Nr=140, Nf=100)
    print("    (ii) Extended frequency windows (XRB f in [10^-3, 10^2.5], AWD f in [10^-3.5, 10^2.5]):")
    for setup, ch, fu, fmin in [('XRB', 'Mdot', f_xrb_ext, 1e-3), ('XRB', 'Qvisc', f_xrb_ext, 1e-3), ('AWD', 'Qvisc', freqs_ext, None)]:
        row = []
        for kap in (0.1, 1.0, 10.0, 30.0, 100.0):
            pq, pm0 = fast_psi_quench(setup, ch, fu, coarse_ext, kap, f_min=fmin)
            row.append(f"kap={kap:5.1f}: {pq:.3f} (p0={pm0:+.3f})")
        print(f"      {setup:3s}/{ch:5s} => " + " | ".join(row))

    # 7c. Robustness of I_CL (AWD) and Coh_min (XRB) across kappa_br in [0.1, 100], n, lam, inner BCs, and band separation
    print("\n  7c. Robustness of I_CL (AWD) and Coh_min (XRB) across kappa_br in [0.1, 100]:")
    print("    AWD/Qvisc I_CL(psi, kappa_br) on baseline grid:")
    kaps_sens = (0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
    print("      psi  |" + "".join([f" kap={k:5.1f} |" for k in kaps_sens]))
    for psi in (0.0, 1.0, 5.0, 10.0, 25.0):
        vals = [metrics_from_bank(banks_awd_std[psi], 'AWD', 'Qvisc', kappa_br=k)['I_CL'] for k in kaps_sens]
        print(f"     {psi:5.1f} |" + "".join([f"  {v:7.4f}  |" for v in vals]))
        if psi == 0.0:
            assert max(vals[2:]) - min(vals[2:]) < 0.002  # kappa in [1, 100] invariant within 0.002!
        if psi == 25.0:
            assert min(vals[2:]) > 0.30 and max(vals[2:]) < 0.35

    print("    XRB/Mdot Coh_min(psi, kappa_br) on baseline grid:")
    print("      psi  |" + "".join([f" kap={k:5.1f} |" for k in kaps_sens]))
    for psi in (0.0, 1.0, 5.0, 10.0, 25.0):
        vals = [metrics_from_bank(banks_xrb_std[psi], 'XRB', 'Mdot', kappa_br=k)['coh_min'] for k in kaps_sens]
        print(f"     {psi:5.1f} |" + "".join([f"  {v:7.4f}  |" for v in vals]))
        if psi == 0.0:
            assert max(vals) < 0.35
        if psi == 5.0:
            assert min(vals) > 0.70

    # Sensitivity to n, lambda, inner BC, and band separation (r_h, r_s)
    print("\n  7d. Sensitivity to diffusivity index n, lever arm lam, inner BC eta, and band separation:")
    for n_val in (0.50, 0.75, 1.00, 1.25):
        ba0 = build_transfer_bank(140, freqs_awd_b, 0.0, lam=3.0, n=n_val)
        ba10 = build_transfer_bank(140, freqs_awd_b, 10.0, lam=3.0, n=n_val)
        bx0 = build_transfer_bank(140, freqs_xrb_b, 0.0, lam=3.0, n=n_val)
        bx10 = build_transfer_bank(140, freqs_xrb_b, 10.0, lam=3.0, n=n_val)
        i0 = metrics_from_bank(ba0, 'AWD', 'Qvisc', 1.0)['I_CL']
        i10_1 = metrics_from_bank(ba10, 'AWD', 'Qvisc', 1.0)['I_CL']
        i10_10 = metrics_from_bank(ba10, 'AWD', 'Qvisc', 10.0)['I_CL']
        c0 = metrics_from_bank(bx0, 'XRB', 'Mdot', 1.0)['coh_min']
        c10 = metrics_from_bank(bx10, 'XRB', 'Mdot', 1.0)['coh_min']
        print(f"    n={n_val:4.2f}: AWD/Qvisc I_CL(0)={i0:+.4f}, I_CL(10,k1)={i10_1:.4f}, I_CL(10,k10)={i10_10:.4f} | XRB/Mdot Coh_min(0)={c0:.4f}, Coh_min(10)={c10:.4f}")
        assert i0 < 0.08 and 0.22 < i10_1 < 0.245 and c0 < 0.32 and c10 > 0.78

    icls_lam = []
    for lam in (2.0, 3.0, 5.0, np.inf):
        m = two_band_single(140, freqs_awd_b, 5.0, lam=lam, n=0.75, setup='AWD', channel='Qvisc', kappa_br=1.0)
        icls_lam.append(m['I_CL'])
        print(f"    lam={lam:4.1f} (AWD/Qvisc psi=5, kap=1): I_CL={m['I_CL']:.4f}, Ph_max={m['ph_max']:+.4f}, R_neg={m['R_neg']:.3f}")
        assert m['R_neg'] == 0.0
    spread_lam = (max(icls_lam) - min(icls_lam)) / np.mean(icls_lam)
    print(f"    Full lambda in [2, inf] spread in I_CL = {100 * spread_lam:.2f}%")
    assert spread_lam < 0.08

    for bc_name, eta_fn in [('zero_torque', lambda p: np.inf), ('finite_torque', lambda p: 1.0 + p), ('propeller', lambda p: 0.0)]:
        m0 = two_band_single(140, freqs_awd_b, 0.0, lam=3.0, n=0.75, eta=eta_fn(0.0), setup='AWD', channel='Qvisc', kappa_br=1.0)
        m10 = two_band_single(140, freqs_awd_b, 10.0, lam=3.0, n=0.75, eta=eta_fn(10.0), setup='AWD', channel='Qvisc', kappa_br=1.0)
        print(f"    BC={bc_name:13s}: psi=0 -> I_CL={m0['I_CL']:.4f}, R_neg={m0['R_neg']:6.2f} | psi=10 -> I_CL={m10['I_CL']:.4f}, R_neg={m10['R_neg']:.3f}")
        assert m10['R_neg'] == 0.0 and m0['R_neg'] > 10.0

    for rh, rs in [(4.0, 8.0), (4.0, 16.0), (2.0, 16.0)]:
        b0 = build_transfer_bank(140, freqs_awd_b, 0.0, lam=3.0, n=0.75, awd_bands=(rh, rs))
        b10 = build_transfer_bank(140, freqs_awd_b, 10.0, lam=3.0, n=0.75, awd_bands=(rh, rs))
        i0 = metrics_from_bank(b0, 'AWD', 'Qvisc', 1.0)['I_CL']
        i10_1 = metrics_from_bank(b10, 'AWD', 'Qvisc', 1.0)['I_CL']
        i10_10 = metrics_from_bank(b10, 'AWD', 'Qvisc', 10.0)['I_CL']
        print(f"    Bands (r_h={rh:2.0f}, r_s={rs:2.0f}): I_CL(0)={i0:.4f} -> I_CL(10,k1)={i10_1:.4f} ({i10_1/i0:.2f}x), I_CL(10,k10)={i10_10:.4f}")

    # 7e. Breaking Tabone et al. (2022) Eq. (41) exact secular (psi, n)-degeneracy at identical l = 2.500
    print("\n  7e. Breaking Tabone+ (2022) Eq. (41) exact secular (psi, n)-degeneracy at identical l = 2.500:")
    psi_lam3_l25 = np.sqrt(28.0) - 2.0
    freqs_deg = np.logspace(-3.0, 0.8, 70)
    for label, psi_d, n_d, lam_d in [
        ("Pure Viscous (psi=0.000, n=1.80, lam=inf)", 0.0, 1.8, np.inf),
        ("Massless Wind (psi=4.000, n=1.00, lam=inf)", 4.0, 1.0, np.inf),
        ("Mass-Loss Wind (psi=3.292, n=1.00, lam=3.0)", psi_lam3_l25, 1.0, 3.0),
    ]:
        _, l_chk, _ = disk_params(psi_d, lam_d, n_d)
        assert abs(l_chk - 2.5) < 1e-12
        bk = build_transfer_bank(160, freqs_deg, psi_d, lam=lam_d, n=n_d)
        m1 = metrics_from_bank(bk, 'XRB', 'Mdot', kappa_br=1.0)
        m10 = metrics_from_bank(bk, 'XRB', 'Mdot', kappa_br=10.0)
        asym_exp = -0.25 * (psi_d + n_d - 1.0)
        print(f"    {label:44s} | l={l_chk:.3f} | kap=1: Ph_max={m1['ph_max']:+.4f}, Coh_min={m1['coh_min']:.4f} | "
              f"kap=10: Ph_max={m10['ph_max']:+.4f}, Coh_min={m10['coh_min']:.4f} | asym_exp={asym_exp:+.3f}")

    # 7f. Grid convergence check (Nr=180,Nf=80 vs Nr=260,Nf=100) + O(Nr) sweep vs O(Nr^2) matrix check
    print("\n  7f. Grid convergence check (Nr=180,Nf=80 vs Nr=260,Nf=100) & O(Nr) sweep equivalence:")
    # Verify O(Nr) semiseparable sweep matches direct O(Nr^2) eval_G_matrices to < 1e-13
    f_eq = np.array([1e-3, 0.1, 3.0])
    bk_eq = build_transfer_bank(120, f_eq, 5.0, lam=3.0, n=0.75, eta=0.0)
    rg_eq = bk_eq['r_grid']
    dx_eq = bk_eq['dx']
    dr_eq = rg_eq * dx_eq
    hp_eq = rg_eq ** (-5.0) * (1.0 - np.sqrt(1.0 / rg_eq))
    hw_eq = (hp_eq * dr_eq) / np.sum(hp_eq * dr_eq)
    max_sw_err = 0.0
    for k_eq, fv in enumerate(f_eq):
        Gy_d, Gm_d = eval_G_matrices(rg_eq, 2.0 * np.pi * fv, 5.0, 3.0, n=0.75, r_in=1.0, eta=0.0)
        h_dir = hw_eq @ Gm_d
        h_swp = bk_eq['trs'][('XRB', 'Mdot')][0][k_eq]
        max_sw_err = max(max_sw_err, float(np.max(np.abs(h_dir - h_swp)) / np.max(np.abs(h_dir))))
    print(f"    O(Nr) semiseparable sweep vs direct O(Nr^2) matrix max_rel_err = {max_sw_err:.2e}")
    assert max_sw_err < 1e-13

    freqs_xrb_hi = np.logspace(-3.0, 0.8, 100)
    freqs_awd_hi = np.logspace(-3.5, 0.2, 100)
    for setup, ch, psi, b_lo, f_hi in [
        ('XRB', 'Mdot', 0.0, banks_xrb_std[0.0], freqs_xrb_hi),
        ('AWD', 'Qvisc', 0.0, banks_awd_std[0.0], freqs_awd_hi),
        ('AWD', 'Qvisc', 5.0, banks_awd_std[5.0], freqs_awd_hi),
    ]:
        m1 = metrics_from_bank(b_lo, setup, ch, kappa_br=1.0)
        m2 = two_band_single(260, f_hi, psi, lam=3.0, n=0.75, setup=setup, channel=ch, kappa_br=1.0)
        d_pmax = abs(m1['ph_max'] - m2['ph_max']) / max(abs(m2['ph_max']), 1e-6)
        d_icl = abs(m1['I_CL'] - m2['I_CL']) / max(abs(m2['I_CL']), 1e-6) if np.isfinite(m2['I_CL']) else 0.0
        print(f"    {setup}/{ch} psi={psi:3.1f}: rel_diff(Ph_max)={d_pmax:.2e}, rel_diff(I_CL)={d_icl:.2e}")
        assert d_pmax < 1e-2 and d_icl < 1e-2

    # -----------------------------------------------------------------------
    # 8. Astrophysical scale diagnostics & regime audit (MV Lyr, SS Cyg, BH XRB)
    # -----------------------------------------------------------------------
    print("\n[8] ASTROPHYSICAL SCALE DIAGNOSTICS & REGIME AUDIT (MV Lyr, SS Cyg, BH XRB)")
    G_cgs = 6.67430e-8
    M_sun = 1.98847e33
    c_cgs = 2.99792458e10
    r_g_10 = G_cgs * (10.0 * M_sun) / c_cgs ** 2

    # MV Lyr
    Om_mv = np.sqrt(G_cgs * 0.73 * M_sun / (7.5e8) ** 3)
    fK_mv = Om_mv / (2.0 * np.pi)
    fadv_mv_in = 1.5 * 0.20 * (0.03 ** 2) * Om_mv
    fadv_mv_4 = fadv_mv_in * (4.0 ** (-1.25))
    tau_mv = (1.0 / (0.20 * 0.03 ** 2 * Om_mv)) * (2.0 / (3.0 * 1.25)) * (16.0 ** 1.25 - 4.0 ** 1.25)
    fb_mv = 1.0e-3
    req_ahr2_mv_in = fb_mv / (1.5 * Om_mv)
    req_ahr2_mv_4 = fb_mv / (1.5 * Om_mv * 4.0 ** (-1.25))
    print(f"  MV Lyr (0.73 Msun, R_WD=7.5e8 cm; thin disk alpha_tot=0.20, H/R=0.03):")
    print(f"    f_K(R_WD)={fK_mv:.3e} Hz | f_adv(R_WD)={fadv_mv_in:.3e} Hz | f_adv(4 R_WD)={fadv_mv_4:.3e} Hz | tau_adv(16->4)={tau_mv:.2e} s")
    print(f"    Observed break f_b=1e-3 Hz is {fb_mv/fadv_mv_in:.2f}x f_adv(R_WD) and {fb_mv/fadv_mv_4:.2f}x f_adv(4 R_WD)!")
    print(f"    Matching f_b as f_adv requires alpha_tot*(H/R)^2 = {req_ahr2_mv_in:.3e} (at R_WD) or {req_ahr2_mv_4:.3e} (at 4 R_WD; vs thin-disk 1.80e-4).")
    assert 7.5 < fb_mv / fadv_mv_in < 8.0

    # SS Cyg
    Om_ss = np.sqrt(G_cgs * 0.81 * M_sun / (6.9e8) ** 3)
    fK_ss = Om_ss / (2.0 * np.pi)
    fadv_ss_in = 1.5 * 0.02 * (0.02 ** 2) * Om_ss
    fadv_ss_4 = fadv_ss_in * (4.0 ** (-1.25))
    tau_ss_visc = (1.0 / (0.02 * 0.02 ** 2 * Om_ss)) * (2.0 / (3.0 * 1.25)) * (16.0 ** 1.25 - 4.0 ** 1.25)
    fb_ss = 3.0e-3
    atot_sonic = 2.0 / (3.0 * 0.02)
    fadv_ss_sonic_in = 1.5 * atot_sonic * (0.02 ** 2) * Om_ss
    fadv_ss_sonic_4 = fadv_ss_sonic_in * (4.0 ** (-1.25))
    hr_min_sub = np.sqrt(fb_ss / (1.5 * 1.0 * Om_ss * 4.0 ** (-1.25)))
    print(f"  SS Cyg quiescence (0.81 Msun, R_WD=6.9e8 cm; fixed total torque alpha_tot=0.02, H/R=0.02):")
    print(f"    f_K(R_WD)={fK_ss:.3e} Hz | f_adv(R_WD)={fadv_ss_in:.3e} Hz ({fb_ss/fadv_ss_in:.1f}x below f_b=3e-3 Hz) | f_adv(4 R_WD)={fadv_ss_4:.3e} Hz | tau_adv={tau_ss_visc:.2e} s")
    print(f"    [Audit of previous sonic-wind v_DW=c_s at H/R=0.02]: implies alpha_tot = 2/(3*H/R) = {atot_sonic:.2f} (1667x larger than 0.02; psi={atot_sonic/0.02-1:.1f} at fixed alpha_SS=0.02),")
    print(f"      giving f_adv(R_WD)={fadv_ss_sonic_in:.3e} Hz, f_adv(4 R_WD)={fadv_ss_sonic_4:.3e} Hz -- violates BOTH fixed-alpha_tot comparison AND subsonic thin-disk ordering!")
    print(f"    Keeping alpha_tot <= 1 while matching f_adv(4 R_WD) = 3e-3 Hz requires H/R >= {hr_min_sub:.3f}.")
    assert abs(atot_sonic - 33.3333333) < 1e-4

    # BH XRB
    Om_bh = np.sqrt(G_cgs * 10.0 * M_sun / (6.0 * r_g_10) ** 3)
    fK_bh = Om_bh / (2.0 * np.pi)
    fadv_bh_in = 1.5 * 0.10 * (0.10 ** 2) * Om_bh
    fadv_bh_2 = fadv_bh_in * (2.0 ** (-1.25))
    fth_bh_in = 0.10 * fK_bh
    tau_bh = (1.0 / (0.10 * 0.10 ** 2 * Om_bh)) * (2.0 / (3.0 * 1.25)) * (6.0 ** 1.25 - 2.0 ** 1.25)
    print(f"  BH XRB Newtonian benchmark (10 Msun, r_in=6 r_g, alpha_tot=0.10, H/R=0.10):")
    print(f"    f_K(r_in)={fK_bh:.2f} Hz | f_adv(r_in)={fadv_bh_in:.3f} Hz | f_adv(2 r_in)={fadv_bh_2:.3f} Hz | tau_adv(6->2)={tau_bh:.2f} s")
    print(f"    f_th(r_in) = alpha_tot*f_K = {fth_bh_in:.2f} Hz = {fth_bh_in/fadv_bh_in:.2f}x f_adv(r_in) (directly motivating kappa_br ~ 10 sensitivity!)")

    elapsed = time.time() - t_start
    print(f"\nALL VERIFICATION CHECKS PASSED! Runtime: {elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
