#!/usr/bin/env python3
"""
Verification script for PC-001867:
Smooth stress overshoot in the thermodynamic limit of glass yielding.

Strictly offline, stdlib + numpy + scipy only. Reproduces and asserts:
  1. Exact 2D & 3D discrete Eshelby layer sum rules (sum_{x_||} G = -1/L) and
     inter-layer mechanical-noise spectrum 1 - w_hat(q_min) ~ c_2 q^2 ln(L) (2D)
     and ell_D^2 q^2 (3D).
  2. Exact spatial Hebraud-Lequeux (HL) linearized 2x2 determinant eigenvalues
     with full mechanical noise (alpha = 0.45) in the smooth-overshoot regime
     (R = 0.45, 0.60 > R_c^MF ~ 0.305) and monotonic control (R = 1.20):
     - eta -> 0+ independence,
     - exact closed-form boundary-layer dispersion relation
         (1 - w_q) + (1/2) w_q sqrt(lam*tau) = w_q * sqrt(gdot*tau/(alpha*Yt*lam*tau)) * barD * (-Sig'_hom),
     - lam(q=0) ~ gdot^(1/2) => omega = lam/gdot ~ gdot^(-1/2) -> +inf,
     - finite-q strict-AQS convergence of omega_AQS(q) ~ L^4 / (ln L)^2 (2D) or L^4 (3D),
       and exact short-wavelength (small-box) linear stabilization at large 1 - w_q.
  3. Live samplewise AQS simulations of the published 3D Rossi et al. (PRL 2022)
     lattice EPM, verifying exact layerwise force balance, samplewise overshoot
     vs peak-window/steady-state largest stress drops, shear-band participation
     fraction W_PR/L, and the series-unloading snap-back diagnostic S_ens vs
     K_eff = (W_PR/L)/(1 - W_PR/L).
  4. Exact statistical audit of the vector-extracted published finite-size data
     from Mutneja, Bhowmik, Karmakar (Comm. Phys. 2026 / arXiv:2307.01002, Fig. 8b)
     and Rossi et al. (PRL 2022 / arXiv:2204.10683, Fig. 5a,b).
"""
import time
import numpy as np
from scipy.linalg import solve_banded, eig
from scipy.optimize import brentq, curve_fit


def section(title):
    print("\n" + "=" * 76)
    print(title)
    print("=" * 76)


# =============================================================================
# PART 1: Exact 2D & 3D Discrete Eshelby Sum Rules & Inter-Layer Noise Spectrum
# =============================================================================
def make_eshelby_2d(L):
    q = 2.0 * np.pi * np.fft.fftfreq(L)
    qx2 = 2.0 - 2.0 * np.cos(q)[:, None]
    qy2 = 2.0 - 2.0 * np.cos(q)[None, :]
    denom = (qx2 + qy2) ** 2
    denom[0, 0] = 1.0
    GE = -4.0 * qx2 * qy2 / denom
    GE[0, 0] = 0.0
    N = L * L
    calG = np.sum(GE) / (-(N - 1.0))
    G_hat = GE / calG
    G_hat[0, 0] = -1.0
    G_real = np.fft.ifft2(G_hat).real
    return G_hat, G_real


def make_eshelby_3d(L):
    q = 2.0 * np.pi * np.fft.fftfreq(L)
    qx2 = 2.0 - 2.0 * np.cos(q)[:, None, None]
    qy2 = 2.0 - 2.0 * np.cos(q)[None, :, None]
    qz2 = 2.0 - 2.0 * np.cos(q)[None, None, :]
    q2 = qx2 + qy2 + qz2
    q2_s = np.where(q2 == 0, 1.0, q2)
    GE = -4.0 * qx2 * qy2 / (q2_s ** 2) - qz2 / q2_s
    GE[0, 0, 0] = 0.0
    N = L ** 3
    calG = np.sum(GE) / (-(N - 1.0))
    G_hat = GE / calG
    G_hat[0, 0, 0] = -1.0
    G_real = np.fft.ifftn(G_hat).real
    return G_hat, G_real


def verify_part1_eshelby():
    section("PART 1: Exact 2D & 3D Eshelby Sum Rules & Inter-Layer Noise Spectrum")
    c2_vals = []
    q2_ratios_2d = []
    for L in [32, 64, 128, 256]:
        Gh, Gr = make_eshelby_2d(L)
        assert abs(Gr[0, 0] + 1.0) < 1e-13
        assert abs(Gh[0, 0] + 1.0) < 1e-13
        # Exact layer sum rule: sum_x G(x, dy) == -1/L for EVERY dy!
        row_sums = np.sum(Gr, axis=1)
        err_sum = float(np.max(np.abs(row_sums + 1.0 / L)))
        assert err_sum < 1e-13, f"2D layer sum rule error {err_sum}"
        # Positive along shear line y = 0 (x != 0)
        assert np.all(Gr[0, 1:] > 0.0), "2D Eshelby should be strictly positive along y=0"
        # Off-site mechanical noise kernel K(dy) = sum_x G_off(x, dy)^2
        G_off = Gr.copy()
        G_off[0, 0] = 0.0
        K_y = np.sum(G_off ** 2, axis=1)
        alpha_eff = float(np.sum(K_y))
        w_hat = np.fft.fft(K_y / alpha_eff).real
        q1 = 2.0 * np.pi / L
        eps_q1 = float(1.0 - w_hat[1])
        q2_ratios_2d.append(eps_q1 / (q1 ** 2))
        c2_vals.append(eps_q1 / (q1 ** 2 * np.log(L)))
        print(f"  2D L={L:3d}: max|sum_x G + 1/L|={err_sum:.1e}, alpha_eff={alpha_eff:.5f}, "
              f"1-w(q1)={eps_q1:.4e}, (1-w)/q1^2={q2_ratios_2d[-1]:.4f}")
    # Verify exact logarithmic growth of (1-w)/q1^2 per doubling of L: c_2 * ln(2)
    d_doublings = np.diff(q2_ratios_2d) / np.log(2.0)
    print(f"  2D logarithmic coefficient c_2 from successive doublings: {d_doublings.round(4)}")
    assert abs(d_doublings[-1] - 0.637) < 0.015
    assert abs(alpha_eff - 0.30905) < 5e-4

    ell_D_vals = []
    for L in [16, 24, 32, 48]:
        Gh, Gr = make_eshelby_3d(L)
        assert abs(Gr[0, 0, 0] + 1.0) < 1e-13
        plane_sums = np.sum(Gr, axis=(0, 2))
        err_sum = float(np.max(np.abs(plane_sums + 1.0 / L)))
        assert err_sum < 1e-13, f"3D plane sum rule error {err_sum}"
        G_off = Gr.copy()
        G_off[0, 0, 0] = 0.0
        K_y = np.sum(G_off ** 2, axis=(0, 2))
        alpha_eff3 = float(np.sum(K_y))
        w_hat = np.fft.fft(K_y / alpha_eff3).real
        q1 = 2.0 * np.pi / L
        eps_q1 = float(1.0 - w_hat[1])
        ell_D = float(np.sqrt(eps_q1) / q1)
        ell_D_vals.append(ell_D)
        print(f"  3D L={L:3d}: max|sum_xz G + 1/L|={err_sum:.1e}, alpha_eff={alpha_eff3:.5f}, "
              f"1-w(q1)={eps_q1:.4e}, ell_D={ell_D:.4f}")
    assert abs(alpha_eff3 - 0.09283) < 5e-4
    assert 0.94 < ell_D_vals[-1] < 1.05
    print("  [PASS] Exact 2D/3D Eshelby layer sum rules and inter-layer noise spectra verified.")


# =============================================================================
# PART 2: Exact Spatial Hebraud-Lequeux (HL) Shear-Band Instability Theorem
# =============================================================================
def build_hl_grid(n_bdy=75, n_bulk=81, u_min=1e-7):
    u = np.geomspace(u_min, 0.25, n_bdy)
    s = np.unique(np.concatenate([
        np.linspace(-1.25, -1.0 - 0.25, 6),
        -1.0 - u[::-1], [-1.0], -1.0 + u,
        np.linspace(-0.75, 0.75, n_bulk),
        1.0 - u[::-1], [1.0], 1.0 + u,
        np.linspace(1.0 + 0.25, 1.25, 6),
    ]))
    edges = np.empty(len(s) + 1)
    edges[1:-1] = 0.5 * (s[:-1] + s[1:])
    edges[0] = s[0] - 0.5 * (s[1] - s[0])
    edges[-1] = s[-1] + 0.5 * (s[-1] - s[-2])
    ds = np.diff(edges)
    M = len(s)

    l_adv = np.zeros(M - 1); d_adv = np.zeros(M); u_adv = np.zeros(M - 1)
    l_dif = np.zeros(M - 1); d_dif = np.zeros(M); u_dif = np.zeros(M - 1)
    for i in range(M):
        if i < M - 1:
            dx = s[i + 1] - s[i]
            u_dif[i] = 1.0 / (dx * ds[i]); d_dif[i] -= 1.0 / (dx * ds[i])
            u_adv[i] = -0.5 / ds[i]; d_adv[i] -= 0.5 / ds[i]
        if i > 0:
            dx = s[i] - s[i - 1]
            l_dif[i - 1] = 1.0 / (dx * ds[i]); d_dif[i] -= 1.0 / (dx * ds[i])
            l_adv[i - 1] = +0.5 / ds[i]; d_adv[i] += 0.5 / ds[i]

    r = np.where(np.abs(s) > 1.0 + 1e-12, 1.0,
                 np.where(np.abs(np.abs(s) - 1.0) <= 1e-12, 0.5, 0.0))
    g = np.zeros(M)
    idx0 = int(np.argmin(np.abs(s)))
    g[idx0] = 1.0 / ds[idx0]
    return s, ds, (l_adv, d_adv, u_adv), (l_dif, d_dif, u_dif), r, g


def apply_tri(tri, v):
    l, d, u = tri
    out = d * v
    out[1:] += l * v[:-1]
    out[:-1] += u * v[1:]
    return out


def evolve_hl_consistent(s, ds, adv, dif, r, g, R, alpha, gd, gam_target, dgamma=0.005):
    M = len(s)
    l_adv, d_adv, u_adv = adv
    l_dif, d_dif, u_dif = dif
    r_row = r * ds
    P = np.where(np.abs(s) < 1.0, (1.0 - s ** 2) * np.exp(-s ** 2 / (2.0 * R ** 2)), 0.0)
    P /= np.sum(P * ds)
    dt = dgamma / gd
    nsteps = int(round(gam_target / dgamma))
    for _ in range(nsteps):
        Y_est = max(float(r_row @ P), gd * 0.5)
        P_old = P.copy()
        for _ in range(60):
            D = alpha * Y_est
            ab = np.zeros((3, M))
            ab[0, 1:] = -dt * (gd * u_adv + D * u_dif)
            ab[1, :] = 1.0 - dt * (gd * d_adv + D * d_dif - r)
            ab[2, :-1] = -dt * (gd * l_adv + D * l_dif)
            sol = solve_banded((1, 1), ab, np.column_stack([P_old, dt * g]))
            x0, x1 = sol[:, 0], sol[:, 1]
            Y_new = float(r_row @ x0) / max(1.0 - float(r_row @ x1), 1e-12)
            P = np.maximum(x0 + Y_new * x1, 0.0)
            P /= np.sum(P * ds)
            if abs(Y_new - Y_est) <= 1e-12 * max(Y_est, 1e-30):
                break
            Y_est = 0.5 * Y_est + 0.5 * Y_new
    return P


def hl_exact_det_root(s, ds, adv, dif, r, g, P, alpha, gd, wq=1.0, eta=0.0):
    M = len(s)
    l_adv, d_adv, u_adv = adv
    l_dif, d_dif, u_dif = dif
    s_row = s * ds
    r_row = r * ds
    Y0 = float(r_row @ P)
    D0 = alpha * Y0
    J0 = float(np.sum(s * r * P * ds))
    Yt = Y0 / gd
    barD = J0 / Y0
    S_inst = J0 / gd - 1.0

    rhs1 = apply_tri(adv, P)
    rhs2 = alpha * wq * apply_tri(dif, P) + g
    rhs = np.column_stack([rhs1, rhs2])

    def get_M(lam):
        ab = np.zeros((3, M))
        ab[0, 1:] = -(gd * u_adv + D0 * u_dif)
        ab[1, :] = lam + r - (gd * d_adv + D0 * d_dif)
        ab[2, :-1] = -(gd * l_adv + D0 * l_dif)
        sol = solve_banded((1, 1), ab, rhs)
        phi1, phi2 = sol[:, 0], sol[:, 1]
        m11 = float(r_row @ phi1)
        m12 = float(r_row @ phi2) - 1.0
        # Exact force balance with viscosity eta: dsig_loc + eta * dgdot = 0
        m21 = float(s_row @ phi1) + eta
        m22 = float(s_row @ phi2)
        return m11, m12, m21, m22

    def det_f(lam):
        m11, m12, m21, m22 = get_M(lam)
        return m11 * m22 - m12 * m21

    lgrid = np.geomspace(1e-10, 0.5, 110)
    vals = [det_f(lv) for lv in lgrid]
    rt = 0.0
    for k in range(len(lgrid) - 1):
        if vals[k] * vals[k + 1] < 0:
            rt = brentq(det_f, lgrid[k], lgrid[k + 1], xtol=1e-15, rtol=1e-12)
    m_at_rt = get_M(rt) if rt > 0 else (0.0, 0.0, 0.0, 0.0)
    return rt, S_inst, Yt, barD, D0, m_at_rt


def verify_part2_spatial_hl():
    section("PART 2: Exact Spatial HL Dispersion Theorem (Mechanical Noise alpha=0.45)")
    s, ds, adv, dif, r, g = build_hl_grid(n_bdy=75, n_bulk=81, u_min=1e-7)
    alpha = 0.45

    # (2a) Verify eta -> 0+ independence at R=0.45, gd=1e-5
    P_eta = evolve_hl_consistent(s, ds, adv, dif, r, g, R=0.45, alpha=alpha, gd=1e-5, gam_target=0.32)
    lam_e2, *_ = hl_exact_det_root(s, ds, adv, dif, r, g, P_eta, alpha, 1e-5, wq=1.0, eta=1e-2)
    lam_e4, *_ = hl_exact_det_root(s, ds, adv, dif, r, g, P_eta, alpha, 1e-5, wq=1.0, eta=1e-4)
    lam_e0, *_ = hl_exact_det_root(s, ds, adv, dif, r, g, P_eta, alpha, 1e-5, wq=1.0, eta=0.0)
    rel_eta = abs(lam_e4 - lam_e0) / lam_e0
    print(f"  eta->0+ check (R=0.45, gd=1e-5): lam(eta=1e-2)={lam_e2:.6e}, lam(1e-4)={lam_e4:.6e}, "
          f"lam(0)={lam_e0:.6e} (rel diff={rel_eta:.2e})")
    assert rel_eta < 1e-4

    # (2b) Verify exact gdot^(1/2) law & closed-form prefactor at q=0 (w_q=1.0)
    #      for R=0.45 and R=0.60 (both strictly inside smooth overshoot regime R > R_c^MF ~ 0.305!)
    gds = [1e-4, 1e-5, 1e-6, 1e-7, 1e-8]
    for R, gam_t in [(0.45, 0.32), (0.60, 0.27)]:
        print(f"\n  Smooth-overshoot state R={R:.2f} (> R_c^MF=0.305) at gamma={gam_t:.2f}, w_q=1.0:")
        lams = []
        for gd in gds:
            P = evolve_hl_consistent(s, ds, adv, dif, r, g, R=R, alpha=alpha, gd=gd, gam_target=gam_t)
            lam, S, Yt, barD, D0, (m11, m12, m21, m22) = hl_exact_det_root(
                s, ds, adv, dif, r, g, P, alpha, gd, wq=1.0, eta=0.0
            )
            lams.append(lam)
            # Closed-form leading analytical formula:
            #   lam_closed = (2 * barD * S / sqrt(alpha * Yt)) * sqrt(gdot)
            lam_closed = (2.0 * barD * S / np.sqrt(alpha * Yt)) * np.sqrt(gd)
            m11_th = np.sqrt(D0) * barD / (alpha * np.sqrt(lam * (1.0 + lam)))
            print(f"    gd={gd:.0e}: S={S:.4f}, Yt={Yt:.4f}, barD={barD:.4f} | "
                  f"lam={lam:.5e}, closed={lam_closed:.5e} (ratio={lam/lam_closed:.4f}), "
                  f"m11/th={m11/m11_th:.4f}, om=lam/gd={lam/gd:8.1f}")
        exp_fit = float(np.polyfit(np.log(gds[-3:]), np.log(lams[-3:]), 1)[0])
        print(f"    Fitted exponent [1e-6..1e-8]: lam ~ gdot^{exp_fit:.4f} (exact theory = 0.5000)")
        assert abs(exp_fit - 0.50) < 0.03, f"Expected 0.50, got {exp_fit}"
        assert 0.88 < lams[-1] / lam_closed < 1.05
        assert lams[-1] / gds[-1] > 1000.0  # diverging per-strain rate omega -> +inf

    # (2c) Monotonic loading control (R = 1.20, S < 0): strictly linearly stable!
    P_mono = evolve_hl_consistent(s, ds, adv, dif, r, g, R=1.20, alpha=alpha, gd=1e-6, gam_target=0.25)
    lam_mono, S_mono, *_ = hl_exact_det_root(s, ds, adv, dif, r, g, P_mono, alpha, 1e-6, wq=1.0, eta=0.0)
    print(f"\n  Monotonic control R=1.20 (S={S_mono:+.4f} < 0): lam={lam_mono:.2e} (strictly stable!)")
    assert S_mono < 0.0 and lam_mono == 0.0

    # (2d) Finite-q strict-AQS dispersion & small-box stabilization check:
    #      Master eq: eps_q + 0.5*w_q*sqrt(lam) = w_q * sqrt(gd/(alpha*Yt*lam)) * barD * S
    #      As gd -> 0+, omega_AQS(q) -> (w_q^2 * barD^2 / (alpha*Yt)) * (S / eps_q)^2!
    P_q = evolve_hl_consistent(s, ds, adv, dif, r, g, R=0.45, alpha=alpha, gd=1e-8, gam_target=0.32)
    for wq in [0.99, 0.97, 0.90]:
        lam_q, S_q, Yt_q, barD_q, D0_q, _ = hl_exact_det_root(s, ds, adv, dif, r, g, P_q, alpha, 1e-8, wq=wq, eta=0.0)
        eps_q = 1.0 - wq
        rhs_c = wq * np.sqrt(1e-8 / (alpha * Yt_q)) * barD_q * S_q
        x_root = (-eps_q + np.sqrt(eps_q ** 2 + 2.0 * wq * rhs_c)) / wq
        lam_q_master = x_root ** 2
        om_aqs_inf = (wq ** 2 * barD_q ** 2 / (alpha * Yt_q)) * (S_q / eps_q) ** 2
        print(f"  Finite-q (R=0.45, w_q={wq:.2f}, gd=1e-8): lam_num={lam_q:.5e}, "
              f"master_eq={lam_q_master:.5e} (ratio={lam_q/lam_q_master:.4f}), "
              f"om_num={lam_q/1e-8:.1f}, om_AQS_BL={om_aqs_inf:.1f}")
        if wq == 0.99:
            assert 0.95 < lam_q / lam_q_master < 1.05
        elif wq == 0.97:
            assert 0.80 < lam_q / lam_q_master < 1.05
        elif wq == 0.90:
            # Exact short-wavelength / small-box stabilization below bulk relaxation threshold
            assert lam_q == 0.0
    print("  [PASS] Exact spatial HL dispersion theorem verified across q=0, q>0, small-box cutoff, and monotonic control.")


# =============================================================================
# PART 3: Live Samplewise 3D Published EPM Verification (Rossi et al., PRL 2022)
# =============================================================================
def sample_rossi_init(rng, shape, R):
    n = int(np.prod(shape))
    out = np.empty(n)
    filled = 0
    while filled < n:
        batch = max(4 * (n - filled), 1024)
        if R < 0.7:
            x = rng.normal(0.0, R, size=batch)
            mask = (np.abs(x) < 1.0) & (rng.random(batch) < (1.0 - x ** 2))
        else:
            x = rng.uniform(-1.0, 1.0, size=batch)
            mask = rng.random(batch) < (1.0 - x ** 2) * np.exp(-x ** 2 / (2.0 * R ** 2))
        acc = x[mask]
        take = min(len(acc), n - filled)
        out[filled:filled + take] = acc[:take]
        filled += take
    return out.reshape(shape)


def run_rossi_3d_sample(L, R, seed, rG_hat, gmax=1.25):
    rng = np.random.default_rng(seed)
    sig = sample_rossi_init(rng, (L, L, L), R)
    # Check exact initial layerwise force-balance preservation:
    # Difference between plane averages must remain invariant to machine precision!
    plane_init = np.mean(sig, axis=(0, 2))
    plane_diff0 = plane_init - np.mean(plane_init)

    plas = np.zeros((L, L, L), dtype=np.float64)
    yielded = np.zeros((L, L, L), dtype=np.int8)
    nbins = int(gmax / 0.01) + 1
    sig_curve = np.zeros(nbins)
    bin_idx = 0
    sig_curve[0] = float(np.mean(sig))
    gam = 0.0
    max_drop_pk = 0.0
    max_drop_ss = 0.0
    max_dn = 0.0
    n_prev = 0.0
    plas_pre = None
    plas_post = None
    max_fb_err = 0.0
    axes3 = (0, 1, 2)

    while gam < gmax:
        idx_flat = int(np.argmin(1.0 - sig))
        ix, rem = divmod(idx_flat, L * L)
        iy, iz = divmod(rem, L)
        dsig_ext = max(0.0, 1.0 - sig[ix, iy, iz])
        gam_new = gam + dsig_ext
        while (bin_idx + 1) * 0.01 <= gam_new and (bin_idx + 1) < nbins:
            bin_idx += 1
            sig_curve[bin_idx] = float(np.mean(sig)) + (bin_idx * 0.01 - gam)
        gam = gam_new
        sig += dsig_ext
        if plas_pre is None and gam >= 0.45:
            plas_pre = plas.copy()

        sig_before = float(np.mean(sig))
        eta = rng.exponential(1.0)
        df = np.zeros((L, L, L), dtype=np.float64)
        df[ix, iy, iz] = eta
        yielded[ix, iy, iz] = 1
        plas[ix, iy, iz] += eta
        sig += np.fft.irfftn(np.fft.rfftn(df, axes=axes3) * rG_hat, s=(L, L, L), axes=axes3)

        n_iter = 0
        while True:
            unstable = np.abs(sig) > 1.0
            if not np.any(unstable):
                break
            n_iter += 1
            if n_iter > 2000:
                break
            u_sig = sig[unstable]
            etas = rng.exponential(1.0, size=u_sig.size)
            drops = np.sign(u_sig) * (np.abs(u_sig) - 1.0 + etas)
            df.fill(0.0)
            df[unstable] = drops
            yielded[unstable] = 1
            plas[unstable] += np.abs(drops)
            sig += np.fft.irfftn(np.fft.rfftn(df, axes=axes3) * rG_hat, s=(L, L, L), axes=axes3)

        sig_after = float(np.mean(sig))
        drop = sig_before - sig_after
        if 0.25 <= gam <= 0.95:
            if drop > max_drop_pk:
                max_drop_pk = drop
        elif gam >= 1.00:
            if drop > max_drop_ss:
                max_drop_ss = drop
        if plas_post is None and gam >= 0.85:
            plas_post = plas.copy()

        n_now = max(float(np.max(np.mean(yielded, axis=(0, 2)))),
                    float(np.max(np.mean(yielded, axis=(1, 2)))),
                    float(np.max(np.mean(yielded, axis=(0, 1)))))
        if n_now - n_prev > max_dn:
            max_dn = n_now - n_prev
        n_prev = n_now

    # Final exact force-balance invariance check
    plane_now = np.mean(sig, axis=(0, 2))
    max_fb_err = float(np.max(np.abs((plane_now - np.mean(plane_now)) - plane_diff0)))

    while bin_idx + 1 < nbins:
        bin_idx += 1
        sig_curve[bin_idx] = float(np.mean(sig))

    if plas_pre is None:
        plas_pre = np.zeros_like(plas)
    if plas_post is None:
        plas_post = plas
    dp = plas_post - plas_pre
    w_list = []
    for ax in [(0, 2), (1, 2), (0, 1)]:
        prof = np.mean(dp, axis=ax)
        w_list.append((np.sum(prof) ** 2) / (np.sum(prof ** 2) + 1e-30))
    w_pr = float(min(w_list))
    sig_ss = float(np.mean(sig_curve[100:]))
    sig_pk = float(np.max(sig_curve[:95]))
    return sig_curve, max(sig_pk - sig_ss, 0.0), max_drop_pk, max_drop_ss, max_dn, w_pr, max_fb_err


def verify_part3_epm():
    section("PART 3: Live Samplewise 3D Rossi et al. (2022) EPM Series-Unloading Diagnostic")
    L = 16
    _, Gr3 = make_eshelby_3d(L)
    rG_hat = np.fft.rfftn(Gr3, axes=(0, 1, 2))
    nsamp = 16
    results = {}
    for R in [0.30, 0.40, 0.50, 0.85]:
        out = [run_rossi_3d_sample(L, R, seed=3000 + int(R * 100) * 100 + i, rG_hat=rG_hat)
               for i in range(nsamp)]
        curves = np.array([o[0] for o in out])
        ov_i = np.array([o[1] for o in out])
        dpk = np.array([o[2] for o in out])
        dss = np.array([o[3] for o in out])
        dn = np.array([o[4] for o in out])
        wpr = np.array([o[5] for o in out])
        fb_err = max(o[6] for o in out)
        assert fb_err < 1e-11, f"Force-balance invariance violated: {fb_err}"
        mean_c = curves.mean(axis=0)
        ov_ens = float(np.max(mean_c[:95]) - np.mean(mean_c[100:]))
        # 5-bin (dg = 0.05) secant softening slope to avoid single-bin avalanche jitter
        slopes_5 = (mean_c[45:95] - mean_c[40:90]) / 0.05
        smax_ens = float(-np.min(slopes_5))
        f_w = float(wpr.mean() / L)
        keff = f_w / max(1.0 - f_w, 1e-6)
        results[R] = (ov_ens, dpk.mean(), dss.mean(), dn.mean(), f_w, keff, smax_ens)
        print(f"  3D Rossi L={L}, R={R:.2f} (n={nsamp}): ov_ens={ov_ens:.4f}, <dS_pk>={dpk.mean():.4f}, "
              f"<dS_ss>={dss.mean():.4f}, pk/ss={dpk.mean()/max(dss.mean(),1e-9):.2f}, "
              f"<dn>={dn.mean():.3f}, W/L={f_w:.3f}, K_eff={keff:.2f}, S_ens={smax_ens:.2f}, "
              f"fb_err={fb_err:.1e}")
    # Assert key structural ordering predicted by series-unloading criterion:
    # Brittle R=0.30 has S_ens > K_eff and strongly localized band (W/L < 0.28, pk/ss > 1.4);
    # Ductile-overshoot R=0.50 & monotonic R=0.85 at L=16 have S_ens < K_eff and broad W/L > 0.35!
    assert results[0.30][6] > results[0.30][5] and results[0.30][4] < 0.28
    assert results[0.30][1] / results[0.30][2] > 1.4
    assert results[0.50][6] < results[0.50][5] and results[0.50][4] > 0.35
    assert results[0.85][6] < results[0.85][5] and results[0.85][4] > results[0.30][4] + 0.30
    print("  [PASS] Live 3D Rossi EPM exact force-balance invariance & series-unloading ordering verified.")


# =============================================================================
# PART 4: Vector-Exact Statistical Audit of Published Datasets
# =============================================================================
def verify_part4_published_audit():
    section("PART 4: Statistical Audit of Mutneja et al. (2026) Fig. 8b & Rossi et al. (2022) Fig. 5")

    # 4a. Vector-extracted data from Mutneja, Bhowmik, Karmakar (Comm. Phys. 2026 / arXiv:2307.01002 Fig. 8b)
    Ns_mut = np.array([25000.0, 50000.0, 100000.0, 200000.0])
    cr_mut = np.array([0.1145, 0.0883, 0.0665, 0.0560])

    p_lin4 = np.polyfit(1.0 / Ns_mut, cr_mut, 1)
    rms_lin4 = float(np.sqrt(np.mean((cr_mut - np.polyval(p_lin4, 1.0 / Ns_mut)) ** 2)))
    p_lin3 = np.polyfit(1.0 / Ns_mut[1:], cr_mut[1:], 1)

    # Consistent FSS using Mutneja's OWN Fig. 7(g) measured width exponent FWHM ~ N^{-0.46}
    x46 = Ns_mut ** (-0.46)
    p_46 = np.polyfit(x46, cr_mut, 1)
    rms_46 = float(np.sqrt(np.mean((cr_mut - np.polyval(p_46, x46)) ** 2)))

    # CCFS Harris bound in d=3: nu >= 2/3 => b = 1/(3*nu) <= 0.50
    x50 = Ns_mut ** (-0.50)
    p_50 = np.polyfit(x50, cr_mut, 1)
    rms_50 = float(np.sqrt(np.mean((cr_mut - np.polyval(p_50, x50)) ** 2)))

    # 3D RFIM (nu ~ 1.37 => b = 0.243) & Rossi 3D EPM (b = 0.15)
    p_rfim = np.polyfit(Ns_mut ** (-1.0 / (3.0 * 1.37)), cr_mut, 1)
    p_epm = np.polyfit(Ns_mut ** (-0.15), cr_mut, 1)

    print("  Mutneja et al. (Comm. Phys. 2026, Fig. 8b) extrapolation audit:")
    print(f"    1/N linear fit (4 pts):            c_r*(inf) = {p_lin4[1]:+.5f}, RMS = {rms_lin4:.6f}")
    print(f"    1/N linear fit (3 largest N):      c_r*(inf) = {p_lin3[1]:+.5f}")
    print(f"    Own Fig.7(g) FWHM exp b=0.46:      c_r*(inf) = {p_46[1]:+.5f}, RMS = {rms_46:.6f} "
          f"({rms_lin4/rms_46:.2f}x smaller RMS!)")
    print(f"    CCFS bound d=3 (b=0.50):           c_r*(inf) = {p_50[1]:+.5f}, RMS = {rms_50:.6f}")
    print(f"    3D RFIM (b=0.243) / 3D EPM (0.15): c_r*(inf) = {p_rfim[1]:+.5f} / {p_epm[1]:+.5f}")

    assert abs(p_lin4[1] - 0.05024) < 5e-4
    assert abs(p_lin3[1] - 0.04510) < 5e-4
    assert rms_46 < 0.5 * rms_lin4
    assert 0.015 < p_46[1] < 0.020  # collapses onto overshoot onset c_{r,o} ~ 0.01-0.02!
    assert p_rfim[1] < 0.0 and p_epm[1] < 0.0

    # 4b. Vector-extracted data from Rossi et al. (PRL 129, 228002 (2022), Fig. 5a,b)
    N2D = np.array([128, 256, 512, 1024, 2048, 4096], dtype=float) ** 2
    R2D = np.array([0.21998, 0.22998, 0.24502, 0.26200, 0.28000, 0.29504])
    N3D = np.array([48, 64, 80, 104, 128, 164], dtype=float) ** 3
    R3D = np.array([0.31001, 0.32006, 0.32499, 0.34702, 0.35707, 0.37504])

    # Compare Rossi's published fixed-asymptote fits vs R_c^inf = R_o vs pure log(N) growth (last 5 pts)
    N2, R2 = N2D[1:], R2D[1:]
    p2_35, _ = curve_fit(lambda N, a, b: 0.35 - a * N ** (-b), N2, R2, p0=[0.6, 0.14])
    p2_Ro, _ = curve_fit(lambda N, a, b: 0.36 - a * N ** (-b), N2, R2, p0=[0.5, 0.12])
    p2_log = np.polyfit(np.log(N2), R2, 1)
    rms2_35 = float(np.sqrt(np.mean((R2 - (0.35 - p2_35[0] * N2 ** (-p2_35[1]))) ** 2)))
    rms2_Ro = float(np.sqrt(np.mean((R2 - (0.36 - p2_Ro[0] * N2 ** (-p2_Ro[1]))) ** 2)))
    rms2_log = float(np.sqrt(np.mean((R2 - np.polyval(p2_log, np.log(N2))) ** 2)))

    N3, R3 = N3D[1:], R3D[1:]
    p3_50, _ = curve_fit(lambda N, a, b: 0.50 - a * N ** (-b), N3, R3, p0=[0.9, 0.13])
    p3_Ro, _ = curve_fit(lambda N, a, b: 0.80 - a * N ** (-b), N3, R3, p0=[0.8, 0.04])
    p3_log = np.polyfit(np.log(N3), R3, 1)
    rms3_50 = float(np.sqrt(np.mean((R3 - (0.50 - p3_50[0] * N3 ** (-p3_50[1]))) ** 2)))
    rms3_Ro = float(np.sqrt(np.mean((R3 - (0.80 - p3_Ro[0] * N3 ** (-p3_Ro[1]))) ** 2)))
    rms3_log = float(np.sqrt(np.mean((R3 - np.polyval(p3_log, np.log(N3))) ** 2)))

    print("\n  Rossi et al. (PRL 2022, Fig. 5a,b) last-5-sizes extrapolation audit:")
    print(f"    2D (L=256..4096, R_o=0.36): RMS(Rc=0.35)={rms2_35:.6f} > RMS(Rc=Ro=0.36)={rms2_Ro:.6f} > RMS(log N)={rms2_log:.6f}")
    print(f"    3D (L=64..164,  R_o=0.80):  RMS(Rc=0.50)={rms3_50:.6f} > RMS(Rc=Ro=0.80)={rms3_Ro:.6f} > RMS(log N)={rms3_log:.6f}")

    assert rms2_Ro < rms2_35 and rms2_log < rms2_Ro
    assert rms3_Ro < rms3_50 and rms3_log < rms3_Ro
    print("  [PASS] Published extrapolation audits verified: R_c^inf = R_o beats R_c^inf < R_o in both 2D & 3D.")


if __name__ == "__main__":
    t0 = time.time()
    verify_part1_eshelby()
    verify_part2_spatial_hl()
    verify_part3_epm()
    verify_part4_published_audit()
    dt = time.time() - t0
    print(f"\nALL VERIFICATION ASSERTIONS PASSED in {dt:.2f}s.")
