#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-005707:
"Order and nature of the homogeneous-to-crystalline superradiant transition
in realistic near-concentric multimode cavities"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no numba).
Reproduces every analytical identity, angle-dependent 2D BEC GPE quartic coupling,
angular-harmonic bubble resummation, spherical-Bessel non-paraxial shift,
deterministic Fox-Li diffraction spectrum, mode-resolved N x N Matrix 1-loop RG
flow (including large-N counterexample to universal B_cl > C_RG > 1), non-polynomial
Brazovskii coexistence, realized-cavity perturbative depletion audit, design window,
and two-orientation astigmatism threshold analysis reported in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.sparse.linalg import LinearOperator, eigs
from scipy.special import jv, roots_legendre, spherical_jn

# Physical constants (SI, CODATA 2018)
C_LIGHT = 299792458.0
HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
K_BOLTZ = 1.380649e-23
AMU = 1.66053906660e-27

ATOMS = {
    "Rb87": dict(mass=86.90918 * AMU, lam=780.241e-9),
    "Li7":  dict(mass=7.01600 * AMU,  lam=670.977e-9),
}


# =============================================================================
# 1. EXACT MICROSCOPIC 2D BEC GPE QUARTIC COUPLINGS & ANGLE-DEPENDENT ANALYSIS
# =============================================================================
def gpe_quartic_couplings(beta, theta12=0.0):
    """Exact 2D GPE + cavity-at-threshold quartic couplings (units of E_r)."""
    c_self = 1.0 + 0.25 * beta - ((beta - 1.0) ** 2) / (8.0 + 4.0 * beta)
    eq_p = 4.0 * np.cos(0.5 * theta12) ** 2
    eq_m = 4.0 * np.sin(0.5 * theta12) ** 2
    c_cross = (
        (1.0 + beta)
        - ((beta - 1.0) ** 2) / (eq_p + 2.0 * beta)
        - ((beta - 1.0) ** 2) / (eq_m + 2.0 * beta)
    )
    return c_self, c_cross


def gpe_quartic_closed_form(beta, theta12=0.0):
    """Equivalent simplified algebraic closed forms."""
    s2 = np.sin(theta12) ** 2
    c_self = (8.0 * beta + 7.0) / (4.0 * (beta + 2.0))
    c_cross = (1.0 + beta) * (s2 + 4.0 * beta - 1.0) / (s2 + beta * (beta + 2.0))
    return c_self, c_cross


def F_bec(beta, theta12=0.0):
    cs, cc = gpe_quartic_couplings(beta, theta12)
    if cc <= cs:
        return 0.0
    return float(cc * (cc - cs) / ((1.0 + 2.0 * beta) * cs))


def beta_stripe_of_theta(theta12):
    """Exact root beta_stripe(theta) where c_cross(beta, theta) = c_self(beta)."""
    return float(
        brentq(
            lambda b: gpe_quartic_couplings(b, theta12)[1]
            - gpe_quartic_couplings(b, theta12)[0],
            0.05,
            2.0,
            rtol=1e-13,
        )
    )


def fourier_harmonics_c_cross(beta, n_max=200):
    """Exact cosine harmonics c_n = (1/pi) int_0^pi c_cross(beta, th) cos(2 n th) dth."""
    sq = np.sqrt(beta * (beta + 2.0))
    c0 = (1.0 + beta) - ((beta - 1.0) ** 2) / sq
    q = (beta + 1.0 - sq) ** 2
    ns = np.arange(1, n_max + 1)
    cn = -(((beta - 1.0) ** 2) / sq) * (q ** ns)
    return float(c0), cn


def F_circle_continuum(beta):
    """Exact continuum-circle (ideal concentric) 1-loop bubble instability F_circle = 1/(2 I2_zero)."""
    cs, cc0 = gpe_quartic_couplings(beta, 0.0)
    u_s0 = 2.0 * cs / (1.0 + 2.0 * beta)
    u_cc0 = 2.0 * cc0 / (1.0 + 2.0 * beta)
    c0, cn = fourier_harmonics_c_cross(beta, n_max=400)
    u0 = 2.0 * c0 / (1.0 + 2.0 * beta)
    un = 2.0 * cn / (1.0 + 2.0 * beta)
    I2_pole = (1.0 / abs(un[0])) if abs(un[0]) > 1e-15 else np.inf

    def u_s_eff(I2):
        return (u_s0 - u_cc0) + u0 / (1.0 + u0 * I2) + 2.0 * float(np.sum(un / (1.0 + un * I2)))

    hi = min(I2_pole * (1.0 - 1e-10), 1e6)
    I2_zero = float(brentq(u_s_eff, 0.0, hi, rtol=1e-12))
    return 1.0 / (2.0 * I2_zero), I2_zero, I2_pole


def verify_gpe_and_quartic_bounds():
    print("=" * 84)
    print("SECTION 1: ANGLE-DEPENDENT 2D BEC GPE QUARTIC COUPLINGS & BUBBLE INSTABILITY")
    print("=" * 84)

    # Verify closed-form algebraic identities across beta and theta:
    for b_t in [0.25, 0.40, 1.0, 1.5, 3.0]:
        for th_t in [0.0, 0.379, 0.758, np.pi / 3.0, 0.5 * np.pi]:
            cs1, cc1 = gpe_quartic_couplings(b_t, th_t)
            cs2, cc2 = gpe_quartic_closed_form(b_t, th_t)
            assert abs(cs1 - cs2) < 1e-14 and abs(cc1 - cc2) < 1e-14
            # Check exact cubic for c_cross - c_self = 0 sign:
            s2 = np.sin(th_t) ** 2
            if abs(th_t - 0.5 * np.pi) < 1e-14:
                assert abs(cc1 - 4.0 * b_t / (1.0 + b_t)) < 1e-14
            if abs(th_t) < 1e-14:
                assert abs(cc1 - (1.0 + b_t) * (4.0 * b_t - 1.0) / (b_t * (b_t + 2.0))) < 1e-14

    # Direct numerical 2D GPE minimization check at theta12 = pi/2 (including beta = 0.40):
    N = 16
    x = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    X, Y = np.meshgrid(x, x, indexing="ij")
    kx = np.fft.fftfreq(N, d=1.0 / N)
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    K2 = KX**2 + KY**2

    for beta_test in [0.35, 0.40, 1.0, 2.0]:
        cs_an, cc_an = gpe_quartic_couplings(beta_test, 0.5 * np.pi)
        lam_c = 0.25 * (1.0 + 2.0 * beta_test)

        def energy(psi):
            pk = np.fft.fft2(psi)
            ek = np.sum(K2 * np.abs(pk) ** 2) / (N**4)
            dn = np.abs(psi) ** 2 - 1.0
            ep = 0.5 * beta_test * np.mean(dn**2)
            th1 = np.mean(np.sqrt(2.0) * np.cos(X) * np.abs(psi) ** 2)
            th2 = np.mean(np.sqrt(2.0) * np.cos(Y) * np.abs(psi) ** 2)
            return ek + ep - lam_c * (th1**2 + th2**2)

        def min_E(a1, a2):
            def obj(h):
                h1, h2, h12 = h
                vp = (
                    a1 * np.sqrt(2.0) * np.cos(X)
                    + a2 * np.sqrt(2.0) * np.cos(Y)
                    + h1 * np.sqrt(2.0) * np.cos(2.0 * X)
                    + h2 * np.sqrt(2.0) * np.cos(2.0 * Y)
                    + h12 * np.sqrt(2.0) * (np.cos(X + Y) + np.cos(X - Y))
                )
                psi0 = np.sqrt(1.0 - np.mean(vp**2))
                return energy(psi0 + vp)

            return minimize(obj, [0.0, 0.0, 0.0], method="BFGS", tol=1e-13).fun

        a = 0.008
        E1 = min_E(a, 0.0)
        E12 = min_E(a, a)
        cs_num = E1 / (a**4)
        cc_num = (E12 - 2.0 * E1) / (2.0 * a**4)
        assert abs(cs_num - cs_an) < 5e-4, f"GPE c_self mismatch at beta={beta_test}"
        assert abs(cc_num - cc_an) < 5e-4, f"GPE c_cross mismatch at beta={beta_test}"
        print(
            f"  2D GPE check (beta={beta_test:4.2f}, theta=pi/2): "
            f"c_self={cs_an:.6f} (num {cs_num:.6f}), c_cross={cc_an:.6f} (num {cc_num:.6f}), rho={cc_an/cs_an:.6f}"
        )

    # Exact droplet threshold (min over theta is at theta = 0):
    _, cc_drop = gpe_quartic_couplings(0.25, 0.0)
    assert abs(cc_drop) < 1e-14
    print(f"  Exact droplet threshold (min_theta at theta=0): beta_drop = 0.250000 (c_cross(1/4,0)={cc_drop:.1e})")

    # Exact angle-dependent pairwise stripe thresholds and F_max(theta):
    beta_st_0_exact = (-5.0 + np.sqrt(153.0)) / 16.0
    beta_st_90_exact = (-17.0 + np.sqrt(513.0)) / 16.0
    assert abs(beta_stripe_of_theta(0.0) - beta_st_0_exact) < 1e-12
    assert abs(beta_stripe_of_theta(0.5 * np.pi) - beta_st_90_exact) < 1e-12

    print("  Angle-dependent pairwise stripe threshold beta_stripe(theta) & F_max(theta):")
    angle_cases = [
        ("theta=0 (collinear)",                0.0),
        ("theta=2*arcsin(0.20) (EPFL full)",   2.0 * np.arcsin(0.20)),
        ("theta=2*arcsin(0.37) (NA=0.37 full)", 2.0 * np.arcsin(0.37)),
        ("theta=0.76 rad",                     0.76),
        ("theta=pi/2 (orthogonal / ideal)",    0.5 * np.pi),
    ]
    F_max_90 = 0.0
    for lbl, th in angle_cases:
        bst = beta_stripe_of_theta(th)
        res = minimize_scalar(lambda b: -F_bec(b, th), bounds=(bst, 50.0), method="bounded")
        bopt, fmax = float(res.x), float(-res.fun)
        cs_o, cc_o = gpe_quartic_couplings(bopt, th)
        print(
            f"    {lbl:36s} ({th:.4f} rad): beta_stripe={bst:.6f} | "
            f"beta_opt={bopt:.6f}, F_max={fmax:.6f}, rho_opt={cc_o/cs_o:.4f}"
        )
        if abs(th - 0.5 * np.pi) < 1e-12:
            F_max_90 = fmax
            assert abs(bst - 0.353094) < 1e-5
            assert abs(fmax - 0.463434) < 1e-5

    # Exact Poisson-kernel angular harmonics & continuum-circle bubble instability for all beta > 1/4:
    th_grid = np.linspace(0.0, np.pi, 4096, endpoint=False)
    for b_chk in [0.30, 0.40, 0.460582, 1.50]:
        c0_an, cn_an = fourier_harmonics_c_cross(b_chk, n_max=5)
        cc_vals = gpe_quartic_couplings(b_chk, th_grid)[1]
        assert abs(np.mean(cc_vals) - c0_an) < 1e-12
        assert abs(np.mean(cc_vals * np.cos(2.0 * th_grid)) - cn_an[0]) < 1e-12
        assert cn_an[0] < 0.0

    res_fc = minimize_scalar(lambda b: -F_circle_continuum(b)[0], bounds=(0.5, 10.0), method="bounded")
    b_fc_opt, F_circle_max = float(res_fc.x), float(-res_fc.fun)
    assert F_circle_max < F_max_90
    print("  Continuum-circle 1-loop bubble instability F_circle(beta) (all harmonics n>=0, c_n<0 for n>=1):")
    for b_c in [0.26, 0.30, 0.353094, 0.40, 0.460582, 1.0, 1.5]:
        fc, I2z, I2p = F_circle_continuum(b_c)
        c0_c, cn_c = fourier_harmonics_c_cross(b_c, n_max=2)
        assert fc > 0.0
        print(
            f"    beta={b_c:8.5f}: c_1={cn_c[0]:+.5f}, I2_zero={I2z:7.4f} (n=1 pole {I2p:7.2f}), "
            f"F_circle={fc:.6f} (F_pi/2={F_bec(b_c, 0.5*np.pi):.6f})"
        )
    print(f"    Global max F_circle = {F_circle_max:.6f} at beta = {b_fc_opt:.6f} (< F_max(pi/2) = {F_max_90:.6f})")

    # Direct N=16 angle-dependent matrix RG verification on ideal circle [0, pi) for beta in (1/4, 0.4606]:
    N_c = 16
    th_c = np.linspace(0.0, np.pi, N_c, endpoint=False)
    for b_rg in [0.30, 0.40, 0.45]:
        cs_r, cc_mat = gpe_quartic_couplings(b_rg, np.abs(th_c[:, None] - th_c[None, :]))
        U0 = 2.0 * cc_mat / (1.0 + 2.0 * b_rg)
        np.fill_diagonal(U0, 2.0 * cs_r / (1.0 + 2.0 * b_rg))
        out = classify_matrix_rg(np.zeros(N_c), np.full(N_c, 0.02 / N_c), U0, "classical", Lam_uv=10.0)
        assert out["order"] == "first-order", f"Expected first-order on circle at beta={b_rg}"
        print(
            f"  Ideal circle N=16 angle-dependent RG at beta={b_rg:.2f}: {out['order']} "
            f"(r_spin={out['r_spin']:.4e}) [refutes strict continuity on (1/4, 0.4606]]"
        )

    print("  [PASS] Section 1 verified.")
    return beta_st_90_exact, F_max_90


# =============================================================================
# 2. CAVITY OPTICS BENCHMARKS, EXACT NON-PARAXIAL SHIFT & FOX-LI SOLVER
# =============================================================================
def solve_foxli_1d_fft(NF, g, n_modes=40, n_mir=1024, pad=None):
    """Deterministic 1D strip Fox-Li solver via Gordon-Kogelnik conjugation + FFT + Arnoldi."""
    g_abs = abs(g)
    if pad is None:
        pad_req = max(4.0, 2.5 + n_mir / (2.5 * max(NF, 1.0)))
        pad = int(2 ** np.ceil(np.log2(pad_req)))
    N_fft = pad * n_mir
    du = 2.0 / n_mir
    u = -1.0 + (np.arange(n_mir) + 0.5) * du

    chirp = np.exp(-1j * np.pi * NF * (g_abs - 1.0) * u**2)
    freqs = np.fft.fftfreq(N_fft, d=du)
    H_fft = np.exp(1j * np.pi * (freqs**2) / NF)

    def matvec(v):
        tmp = np.zeros(N_fft, dtype=np.complex128)
        tmp[:n_mir] = chirp * v
        conv = np.fft.ifft(np.fft.fft(tmp) * H_fft)[:n_mir]
        return chirp * conv

    op = LinearOperator((n_mir, n_mir), matvec=matvec, dtype=np.complex128)
    k_req = min(n_modes + 10, n_mir - 2)
    ncv = min(n_mir - 1, max(2 * k_req + 30, 120))
    rng = np.random.default_rng(12345)
    v0 = rng.standard_normal(n_mir) + 1j * rng.standard_normal(n_mir)
    vals, vecs = eigs(op, k=k_req, which="LM", v0=v0, ncv=ncv, tol=1e-8, maxiter=8000)

    psi_all = np.zeros((n_mir, k_req), dtype=np.complex128)
    grad_energy = np.zeros(k_req)
    n_zeros = np.zeros(k_req, dtype=int)

    for j in range(k_req):
        psi = vecs[:, j].copy()
        psi /= np.sqrt(np.sum(du * np.abs(psi) ** 2))
        th_opt = 0.5 * np.angle(np.sum(psi**2))
        psi_rot = psi * np.exp(-1j * th_opt)
        if np.real(psi_rot[n_mir // 2]) < 0:
            psi_rot = -psi_rot
        psi_all[:, j] = psi_rot
        dpsi = np.diff(psi_rot) / du
        grad_energy[j] = float(np.sum(du * np.abs(dpsi) ** 2))
        re = np.real(psi_rot)
        sig = np.abs(re) > 1e-4 * np.max(np.abs(re))
        re_s = re[sig]
        n_zeros[j] = int(np.sum(re_s[:-1] * re_s[1:] < 0)) if len(re_s) > 1 else 0

    # Sort lexicographically by (thresholded node count, Dirichlet kinetic energy)
    # so adjacent modes never swap near high-NF mirror edges:
    order = np.lexsort((grad_energy, n_zeros))[:n_modes]
    vals = vals[order]
    psi_all = psi_all[:, order]
    n_zeros = n_zeros[order]
    abs_g = np.minimum(np.abs(vals), 1.0)
    loss_sp = np.maximum(1.0 - abs_g**2, 0.0)

    ang = np.angle(vals)
    phi = np.zeros(n_modes)
    phi[0] = ang[0]
    dphi_prev = np.arccos(g_abs)
    for m in range(1, n_modes):
        raw_step = (ang[m] - phi[m - 1]) % (2.0 * np.pi)
        k_wrap = np.round((dphi_prev - raw_step) / (2.0 * np.pi))
        step = raw_step + 2.0 * np.pi * k_wrap
        if step <= 0.0:
            step += 2.0 * np.pi
        phi[m] = phi[m - 1] + step
        dphi_prev = 0.5 * dphi_prev + 0.5 * step

    dnu_over_fsr = -(phi - phi[0]) / np.pi
    psi_mir = np.conj(psi_all) if g < 0 else psi_all
    return dict(
        m=np.arange(n_modes),
        abs_gamma=abs_g,
        loss_sp=loss_sp,
        dnu_over_fsr=dnu_over_fsr,
        u_grid=u,
        du=du,
        psi_mir=psi_mir,
        n_zeros=n_zeros,
    )


def propagate_to_center_frac(fl, a, L, lam, g, R_bec_um=50.0, n_y=2001):
    """Fresnel propagation from mirror to cavity center x=0; returns norm check & fraction inside R_bec."""
    y1 = a * fl["u_grid"]
    dy1 = a * fl["du"]
    k = 2.0 * np.pi / lam
    m_max = len(fl["m"]) - 1
    y_max = max((m_max + 20) * lam / (a / (L / 2.0)), 250e-6)
    yc = np.linspace(-y_max, y_max, n_y)
    quad_y1 = np.exp(1j * k * (1.0 + g) / (2.0 * L) * y1**2)
    pref = np.sqrt(2.0 / (1j * lam * L)) * np.exp(1j * k / L * yc**2)
    kernel = np.exp(-1j * (2.0 * k / L) * np.outer(yc, y1))
    E_c = pref[:, None] * (kernel @ ((fl["psi_mir"] / np.sqrt(a)) * (quad_y1 * dy1)[:, None]))
    prob = np.abs(E_c) ** 2
    norm_chk = np.trapezoid(prob, yc, axis=0)
    mask = np.abs(yc) <= R_bec_um * 1e-6
    frac = np.trapezoid(prob[mask, :], yc[mask], axis=0)
    return norm_chk, frac


def solve_foxli_circular_gl(NF, g, ell_list, n_r=220):
    """2D circular-mirror Hankel-Fresnel Fox-Li solver (p=0 radial fundamental per ell)."""
    g_abs = abs(g)
    x_gl, w_gl = roots_legendre(n_r)
    r = 0.5 * (x_gl + 1.0)
    w = 0.5 * w_gl
    srw = np.sqrt(r * w)
    arg = 2.0 * np.pi * NF * np.outer(r, r)
    chirp = np.exp(-1j * np.pi * NF * g_abs * r**2)
    out = {}
    for ell in ell_list:
        K = (2.0 * np.pi * NF) * (1j ** (ell + 1)) * jv(ell, arg)
        M = (srw * chirp)[:, None] * K * (srw * chirp)[None, :]
        vals = np.linalg.eigvals(M)
        v0 = vals[np.argmax(np.abs(vals))]
        out[ell] = float(max(1.0 - min(abs(v0), 1.0) ** 2, 0.0))
    return out


def build_cavity_spectrum(R, a, lam, d, F0, dR_ast=0.0, n_modes=None, n_mir=1024):
    """Build numerical Fox-Li + non-paraxial spherical + astigmatic cavity spectrum."""
    L = 2.0 * R - d
    R_y = R - 0.5 * dR_ast
    R_z = R + 0.5 * dR_ast
    d_y = 2.0 * R_y - L
    d_z = 2.0 * R_z - L
    assert d_y > 0.0 and d_z > 0.0, f"Unstable cavity: d_y={d_y}, d_z={d_z}"
    g_y = 1.0 - L / R_y
    g_z = 1.0 - L / R_z
    NF = a**2 / (lam * L)
    NA = a / R
    fsr = C_LIGHT / (2.0 * L)
    k0_hwhm = fsr / (2.0 * F0)

    w0_y = np.sqrt(lam * L / (2.0 * np.pi)) * ((1.0 + g_y) / (1.0 - g_y)) ** 0.25
    wm_y = np.sqrt(lam * L / np.pi) / (1.0 - g_y**2) ** 0.25
    zR_y = np.pi * w0_y**2 / lam
    zR_z = 0.5 * np.sqrt(d_z * (2.0 * R_z - d_z))
    eps_y = fsr * np.arccos(abs(g_y)) / np.pi
    eps_z = fsr * np.arccos(abs(g_z)) / np.pi

    if n_modes is None:
        m_est = int(np.ceil(1.15 * (a / wm_y) ** 2)) + 20
        n_modes = min(max(m_est, 35), 210)

    fl = solve_foxli_1d_fft(NF, g_y, n_modes=n_modes, n_mir=n_mir)
    m_arr = fl["m"]
    loss_log = -np.log(np.maximum(fl["abs_gamma"] ** 2, 1e-300))
    k_diff_hz = (fsr / (2.0 * np.pi)) * loss_log
    k_tot_hz = k0_hwhm + k_diff_hz
    dnu_np_hz = -(C_LIGHT * lam / (8.0 * np.pi**2 * R_y**2)) * m_arr * (m_arr + 1.0)
    dnu_hz = fl["dnu_over_fsr"] * fsr + dnu_np_hz
    m_cut = int(np.searchsorted(k_diff_hz, k0_hwhm))
    return dict(
        R=R, a=a, lam=lam, d=d, L=L, F0=F0, dR_ast=dR_ast,
        d_y=d_y, d_z=d_z, g_y=g_y, g_z=g_z, NF=NF, NA=NA,
        fsr=fsr, k0_hwhm=k0_hwhm, eps_y=eps_y, eps_z=eps_z,
        w0_y=w0_y, wm_y=wm_y, zR_y=zR_y, zR_z=zR_z,
        m=m_arr, dnu_hz=dnu_hz, k_diff_hz=k_diff_hz, k_tot_hz=k_tot_hz,
        m_cut=m_cut, fl=fl,
    )


def verify_cavity_optics_and_foxli():
    print("\n" + "=" * 84)
    print("SECTION 2: EXPERIMENTAL CAVITY BENCHMARKS, NON-PARAXIAL SHIFT & FOX-LI SOLVER")
    print("=" * 84)

    # 2a. EPFL 2505.10733 reproduction:
    R_ep, a_ep, lam_ep, d_ep, F0_ep, dR_ep = 10e-3, 2e-3, 671e-9, 214e-6, 23500.0, 7e-6
    L_ep = 2 * R_ep - d_ep
    fsr_ep = C_LIGHT / (2 * L_ep)
    g_ep = 1.0 - L_ep / R_ep
    eps_ep = fsr_ep * np.arccos(abs(g_ep)) / np.pi
    w0_ep = np.sqrt(lam_ep * L_ep / (2 * np.pi)) * ((1 + g_ep) / (1 - g_ep)) ** 0.25
    k_fwhm_ep = fsr_ep / F0_ep
    eps_y_ep = fsr_ep * np.arccos(abs(1 - L_ep / (R_ep - 0.5 * dR_ep))) / np.pi
    eps_z_ep = fsr_ep * np.arccos(abs(1 - L_ep / (R_ep + 0.5 * dR_ep))) / np.pi
    dnu_ast_20_02 = 2.0 * abs(eps_z_ep - eps_y_ep)
    assert abs(fsr_ep / 1e9 - 7.576) < 0.01
    assert abs(eps_ep / 1e6 - 499.8) < 1.0
    assert abs(w0_ep * 1e6 - 14.824) < 0.02
    assert abs(k_fwhm_ep / 1e3 - 322.4) < 2.0
    assert abs(dnu_ast_20_02 / 1e6 - 32.5) < 1.0
    print(
        f"  EPFL 2505.10733: FSR={fsr_ep/1e9:.3f} GHz (pub 7.581), eps={eps_ep/1e6:.2f} MHz (pub 500.1), "
        f"w0={w0_ep*1e6:.2f} um (pub 14.82), FWHM={k_fwhm_ep/1e3:.1f} kHz (pub 323), "
        f"astig(20-02)={dnu_ast_20_02/1e6:.1f} MHz (pub 32.8)"
    )

    # 2b. CQT 1806.03038 / 2312.04888 reproduction:
    R_cq, lam_cq, d_cq, F0_cq = 5.5e-3, 780e-9, 207e-9, 627.0
    L_cq = 2 * R_cq - d_cq
    g_cq = 1.0 - L_cq / R_cq
    fsr_cq = C_LIGHT / (2 * L_cq)
    eps_cq = fsr_cq * np.arccos(abs(g_cq)) / np.pi
    w0_cq = np.sqrt(lam_cq * L_cq / (2 * np.pi)) * ((1 + g_cq) / (1 - g_cq)) ** 0.25
    assert abs(g_cq - (-0.99996236)) < 1e-6
    assert abs(w0_cq * 1e6 - 2.43) < 0.05
    assert abs(eps_cq / 1e6 - 37.6) < 0.5
    print(
        f"  CQT  1806.03038: g={g_cq:.6f} (pub -0.999962), w0={w0_cq*1e6:.2f} um (pub 2.4), "
        f"eps={eps_cq/1e6:.2f} MHz (pub ~40), FWHM={fsr_cq/F0_cq/1e6:.2f} MHz (pub 21.7)"
    )

    # 2c. Exact spherical-Bessel non-paraxial shift verification: j_ell(k R) = 0 (NEGATIVE sign)
    N_fam = 5000
    kR_0 = N_fam * np.pi
    for ell in [10, 20, 40]:
        target = N_fam * np.pi - ell * (ell + 1.0) / (2.0 * N_fam * np.pi)
        root = brentq(lambda x: spherical_jn(ell, x), target - 0.5, target + 0.5, rtol=1e-14)
        dkR_exact = root - kR_0
        dkR_asymp = -ell * (ell + 1.0) / (2.0 * N_fam * np.pi)
        rel_err = abs(dkR_exact - dkR_asymp) / abs(dkR_asymp)
        assert dkR_exact < 0.0 and rel_err < 1e-4
    print(
        "  Spherical-Bessel non-paraxial shift j_ell(kR)=0 verified (NEGATIVE sign, rel err < 1e-4): "
        "dnu_NP(m) = -(c*lam/(8*pi^2*R^2))*m*(m+1)"
    )

    # 2d. FFT-Arnoldi Fox-Li vs Gauss-Legendre (n=400) benchmark + 2D circular Hankel-Fresnel check:
    a_cq_exp = 0.70e-3
    d_48 = 4.8e-6
    L_48 = 2 * R_cq - d_48
    g_48 = 1.0 - L_48 / R_cq
    NF_48 = a_cq_exp**2 / (lam_cq * L_48)
    fl_fft = solve_foxli_1d_fft(NF_48, g_48, n_modes=25, n_mir=512)
    xg, wg = roots_legendre(400)
    swg = np.sqrt(wg)
    K_gl = np.sqrt(1j * NF_48) * np.exp(
        -1j * np.pi * NF_48 * (abs(g_48) * (xg[:, None] ** 2 + xg[None, :] ** 2) - 2.0 * np.outer(xg, xg))
    )
    vg, Vg = np.linalg.eig(swg[:, None] * K_gl * swg[None, :])
    top = np.argsort(-np.abs(vg))[:35]
    vg, Vg = vg[top], Vg[:, top]
    z_gl = []
    for j in range(len(vg)):
        p = Vg[:, j] / swg
        th = 0.5 * np.angle(np.sum(wg * p**2))
        pr = np.real(p * np.exp(-1j * th))
        inn = np.abs(xg) <= 0.98
        z_gl.append(np.sum(pr[inn][:-1] * pr[inn][1:] < 0))
    vg = vg[np.argsort(z_gl)[:25]]
    max_err = float(np.max(np.abs(fl_fft["loss_sp"] - (1.0 - np.abs(vg) ** 2))))
    assert max_err < 5e-4, f"Fox-Li FFT vs GL mismatch: {max_err}"

    circ = solve_foxli_circular_gl(NF_48, g_48, [6, 8, 10, 12, 16], n_r=220)
    ratios = [round(float(circ[e] / fl_fft["loss_sp"][e]), 3) for e in [6, 8, 10, 12, 16]]
    print(f"  Fox-Li FFT-Arnoldi vs GL (n=400) at CQT NF={NF_48:.2f}: max loss err = {max_err:.3e}")
    print(f"  2D circular/1D strip loss ratio (ell=6..16): {ratios} (circular ~0.36-0.42x strip)")

    # 2e. Vainshtein underdamped-tail trap verification at EPFL mirror pushed to d = 1.0 um:
    sp_ep1 = build_cavity_spectrum(10e-3, 2e-3, 671e-9, 1.0e-6, 23500.0, 0.0, n_modes=40, n_mir=1024)
    norm_c, frac50 = propagate_to_center_frac(sp_ep1["fl"], 2e-3, sp_ep1["L"], 671e-9, sp_ep1["g_y"], 50.0)
    assert np.min(norm_c) > 0.99
    delta_1G = 1.0e9 + sp_ep1["dnu_hz"]
    W_1G = delta_1G / (delta_1G**2 + sp_ep1["k_tot_hz"] ** 2)
    m_star = int(np.argmax(W_1G))
    W_ratio = float(W_1G[m_star] / np.max(W_1G[: sp_ep1["m_cut"] + 1]))
    assert m_star > sp_ep1["m_cut"] and W_ratio > 10.0 and frac50[m_star] > 0.95
    print(
        f"  Vainshtein underdamped-tail trap (EPFL d=1.0um, m_cut={sp_ep1['m_cut']}, d0=1.0GHz): "
        f"m*={m_star} (|dnu|/k_diff={abs(sp_ep1['dnu_hz'][m_star])/sp_ep1['k_diff_hz'][m_star]:.1f}), "
        f"W*/W_Gauss={W_ratio:.1f}x, BEC(50um) overlap={frac50[m_star]:.4f}"
    )
    print("  [PASS] Section 2 verified.")


# =============================================================================
# 3. EXACT N x N MATRIX 1-LOOP RG & NON-POLYNOMIAL BRAZOVSKII COEXISTENCE
# =============================================================================
def run_exact_matrix_rg(Delta_m, w_m, U_init, tau0, regime="classical", Lam_uv=15.0, t_max=20.0):
    N = len(Delta_m)
    idx_s = int(np.argmin(Delta_m))
    r_init = tau0 + Delta_m
    if np.min(r_init) + Lam_uv**2 <= 1e-12:
        return dict(r_min=float(np.min(r_init)), u_s=float(U_init[idx_s, idx_s]), hit_crit=True, hit_run=False)

    iu = np.triu_indices(N)
    iu_t = (iu[1], iu[0])
    diag_idx = np.arange(N)
    diag_pos = int(np.where((iu[0] == idx_s) & (iu[1] == idx_s))[0][0])
    u_s0 = U_init[idx_s, idx_s]
    w_mix = np.sqrt(np.outer(w_m, w_m))
    y0 = np.concatenate([r_init, U_init[iu]])
    U_buf = np.empty((N, N), dtype=float)
    out_buf = np.empty_like(y0)
    is_classical = (regime == "classical")

    def rhs(t, y):
        Lam = Lam_uv * np.exp(-t)
        r = y[:N]
        E = r + Lam * Lam
        if np.min(E) <= 1e-13:
            return np.zeros_like(y)
        U_buf[iu] = y[N:]
        U_buf[iu_t] = y[N:]

        fac = (1.0 / np.pi) if is_classical else (Lam / (2.0 * np.pi))
        invE = 1.0 / E
        J1 = (fac * w_m) * invE
        J2 = J1 * invE
        J2_mix = (fac * w_mix) * (invE[:, None] * invE[None, :])

        diagU = U_buf[diag_idx, diag_idx]
        dr = 2.0 * diagU * J1 + U_buf @ J1
        uJ2 = diagU * J2
        dU = -2.0 * U_buf * (uJ2[:, None] + uJ2[None, :]) - 4.0 * (U_buf * U_buf) * J2_mix - (U_buf * J2[None, :]) @ U_buf
        out_buf[:N] = Lam * dr
        out_buf[N:] = Lam * dU[iu]
        return out_buf.copy()

    def hit_zero(t, y):
        Lam = Lam_uv * np.exp(-t)
        return np.min(y[:N]) + Lam * Lam - 1e-10
    hit_zero.terminal = True
    hit_zero.direction = -1

    def hit_neg(t, y):
        return y[N + diag_pos] + 2.0 * u_s0
    hit_neg.terminal = True
    hit_neg.direction = -1

    sol = solve_ivp(rhs, [0.0, t_max], y0, method="RK45", rtol=1e-6, atol=1e-10, events=[hit_zero, hit_neg])
    yf = sol.y[:, -1]
    rf = yf[:N]
    us_f = yf[N + diag_pos]
    return dict(
        r_min=float(np.min(rf)),
        u_s=float(us_f),
        hit_crit=len(sol.t_events[0]) > 0 or (np.min(rf) <= 1e-10),
        hit_run=len(sol.t_events[1]) > 0,
    )


def classify_matrix_rg(Delta_m, w_m, U_init, regime="classical", Lam_uv=15.0, n_bisect=28):
    def ok(tau0):
        res = run_exact_matrix_rg(Delta_m, w_m, U_init, tau0, regime, Lam_uv)
        return (not res["hit_crit"]) and (not res["hit_run"]) and (res["u_s"] > 0.0), res

    t_hi = 0.0
    o_hi, r_hi = ok(t_hi)
    while not o_hi and t_hi < 1e5:
        t_hi = 1.0 if t_hi == 0.0 else 4.0 * t_hi
        o_hi, r_hi = ok(t_hi)

    res1 = run_exact_matrix_rg(Delta_m, w_m, U_init, max(t_hi, 1.0), regime, Lam_uv)
    shift_est = max(abs(res1["r_min"] - max(t_hi, 1.0)), 1e-4)
    step = 0.5 * shift_est
    t_lo = t_hi - step
    for _ in range(60):
        o_lo, r_lo = ok(t_lo)
        if not o_lo:
            break
        t_hi, r_hi = t_lo, r_lo
        step *= 2.0
        t_lo = t_hi - step

    for _ in range(n_bisect):
        tm = 0.5 * (t_lo + t_hi)
        om, rm = ok(tm)
        if om:
            t_hi, r_hi = tm, rm
        else:
            t_lo, r_lo = tm, rm
        if abs(t_hi - t_lo) <= 1e-8 * max(1.0, abs(t_lo)):
            break

    if (not r_lo["hit_crit"]) and (r_lo["u_s"] <= 0.0) and (r_hi["r_min"] > 1e-8):
        return dict(order="first-order", tau0_spin=0.5 * (t_lo + t_hi), r_spin=r_hi["r_min"])
    return dict(order="continuous", tau0_c=0.5 * (t_lo + t_hi), r_c=r_hi["r_min"])


def classify_sym_large_N(N, Delta, B_target, u_s0, u_c0, Lam_uv=20.0):
    """Exact symmetry reduction of N x N matrix RG for Delta_m = [0, Delta, ..., Delta]."""
    M = N - 1
    rho = u_c0 / u_s0
    w_tot = B_target * (Delta**1.5) / (0.25 * (rho - 1.0) * u_c0 * ((N - 1.0) / N))

    def run_sym(tau0):
        w0 = w_tot / N
        y0 = np.array([tau0, tau0 + Delta, u_s0, u_s0, u_c0, u_c0], dtype=float)
        if min(y0[0], y0[1]) + Lam_uv**2 <= 1e-12:
            return dict(r_min=float(min(y0[0], y0[1])), u0=u_s0, hit_crit=True, hit_run=False)

        def rhs(t, y):
            Lam = Lam_uv * np.exp(-t)
            r0, r1, u0, u1, ux, uc = y
            E0, E1 = r0 + Lam * Lam, r1 + Lam * Lam
            if min(E0, E1) <= 1e-13:
                return np.zeros_like(y)
            fac = 1.0 / np.pi
            J1_0, J1_1 = fac * w0 / E0, fac * w0 / E1
            J2_0, J2_1 = J1_0 / E0, J1_1 / E1
            J2_01 = fac * w0 / (E0 * E1)
            dr0 = 3.0 * u0 * J1_0 + M * ux * J1_1
            dr1 = (3.0 * u1 + (M - 1) * uc) * J1_1 + ux * J1_0
            du0 = -9.0 * u0 * u0 * J2_0 - M * ux * ux * J2_1
            du1 = -(9.0 * u1 * u1 + (M - 1) * uc * uc) * J2_1 - ux * ux * J2_0
            dux = -2.0 * ux * (u0 * J2_0 + u1 * J2_1) - 4.0 * ux * ux * J2_01 - (u0 * ux * J2_0 + ux * (u1 + (M - 1) * uc) * J2_1)
            duc = -4.0 * uc * u1 * J2_1 - 4.0 * uc * uc * J2_1 - (ux * ux * J2_0 + (2.0 * u1 * uc + (M - 2) * uc * uc) * J2_1)
            return Lam * np.array([dr0, dr1, du0, du1, dux, duc])

        def hit_zero(t, y):
            Lam = Lam_uv * np.exp(-t)
            return min(y[0], y[1]) + Lam * Lam - 1e-10
        hit_zero.terminal = True
        hit_zero.direction = -1

        def hit_neg(t, y):
            return y[2] + 2.0 * u_s0
        hit_neg.terminal = True
        hit_neg.direction = -1

        sol = solve_ivp(rhs, [0.0, 18.0], y0, method="RK45", rtol=1e-7, atol=1e-11, events=[hit_zero, hit_neg])
        yf = sol.y[:, -1]
        return dict(
            r_min=float(min(yf[0], yf[1])),
            u0=float(yf[2]),
            hit_crit=len(sol.t_events[0]) > 0 or min(yf[0], yf[1]) <= 1e-10,
            hit_run=len(sol.t_events[1]) > 0,
        )

    def ok(tau0):
        r = run_sym(tau0)
        return (not r["hit_crit"]) and (not r["hit_run"]) and (r["u0"] > 0.0), r

    t_hi = 0.0
    o_hi, r_hi = ok(t_hi)
    while not o_hi and t_hi < 1e4:
        t_hi = 1.0 if t_hi == 0.0 else 4.0 * t_hi
        o_hi, r_hi = ok(t_hi)
    step = 0.5 * max(abs(run_sym(max(t_hi, 1.0))["r_min"] - max(t_hi, 1.0)), 1e-4)
    t_lo = t_hi - step
    for _ in range(50):
        o_lo, r_lo = ok(t_lo)
        if not o_lo:
            break
        t_hi, r_hi = t_lo, r_lo
        step *= 2.0
        t_lo = t_hi - step
    for _ in range(26):
        tm = 0.5 * (t_lo + t_hi)
        om, rm = ok(tm)
        if om:
            t_hi, r_hi = tm, rm
        else:
            t_lo, r_lo = tm, rm
        if abs(t_hi - t_lo) <= 1e-8 * max(1.0, abs(t_lo)):
            break
    if (not r_lo["hit_crit"]) and (r_lo["u0"] <= 0.0) and (r_hi["r_min"] > 1e-8):
        return "first-order", r_hi["r_min"]
    return "continuous", r_hi["r_min"]


def brazovskii_integrals(E, regime="classical", Lam_uv=15.0):
    E = np.maximum(E, 1e-30)
    L = Lam_uv
    if regime == "classical":
        s = np.sqrt(E)
        at = np.arctan(L / s)
        I0 = (2.0 * s * at + L * np.log(L * L + E)) / np.pi
        I1 = at / (np.pi * s)
        I2 = (at / (2.0 * E * s) + L / (2.0 * E * (L * L + E))) / np.pi
    else:
        I0 = ((L * L + E) * np.log(L * L + E) - E * np.log(E)) / (4.0 * np.pi)
        I1 = np.log((L * L + E) / E) / (4.0 * np.pi)
        I2 = (1.0 / E - 1.0 / (L * L + E)) / (4.0 * np.pi)
    return I0, I1, I2


def solve_brazovskii_coexistence(Delta_m, w_m, u_s0, u_c0, regime="classical", Lam_uv=15.0):
    rho = u_c0 / u_s0
    if rho <= 1.0:
        return dict(order="continuous", A_c=0.0)
    gamma_rho = 1.0 - 1.0 / rho
    c_ord = (1.0 - gamma_rho) / gamma_rho

    Delta_m = np.asarray(Delta_m, dtype=float)
    w_m = np.asarray(w_m, dtype=float)
    idx_star = int(np.argmin(Delta_m))
    mask = np.arange(len(Delta_m)) != idx_star
    Dm, wm = Delta_m[mask], w_m[mask]
    if len(Dm) == 0 or np.sum(wm) == 0.0:
        return dict(order="continuous", A_c=0.0)

    def S012(R):
        I0, I1, I2 = brazovskii_integrals(R + Dm, regime, Lam_uv)
        return float(np.dot(wm, I0)), float(np.dot(wm, I1)), float(np.dot(wm, I2))

    _, S1_zero, S2_zero = S012(1e-14)
    if (rho - 1.0) * u_c0 * S2_zero <= 1.0:
        return dict(order="continuous", tau0_c=-u_c0 * S1_zero, r_c=0.0, A_c=0.0)

    R_hi = 1.0
    while (rho - 1.0) * u_c0 * S012(R_hi)[2] > 1.0:
        R_hi *= 4.0
    R_spin = brentq(lambda R: (rho - 1.0) * u_c0 * S012(R)[2] - 1.0, 1e-14, R_hi, rtol=1e-12)
    tau0_min_dis = -u_c0 * S1_zero

    def eval_dphi(R_A):
        S0_A, S1_A, _ = S012(R_A)
        tau0 = -(c_ord * R_A + u_c0 * S1_A)
        if tau0 <= tau0_min_dis:
            return None, tau0, 0.0
        f_lo = 1e-14 - u_c0 * S012(1e-14)[1] - tau0
        f_hi = R_A - u_c0 * S012(R_A)[1] - tau0
        if f_lo >= 0.0 or f_hi <= 0.0:
            return None, tau0, 0.0
        R_0 = brentq(lambda R: R - u_c0 * S012(R)[1] - tau0, 1e-14, R_A, rtol=1e-12)
        S0_0, _, _ = S012(R_0)
        dphi2u = 0.5 * (R_A**2) / gamma_rho - 0.5 * (R_A**2 - R_0**2) + tau0 * (R_A - R_0) + u_c0 * (S0_A - S0_0)
        return dphi2u, tau0, R_0

    R_A_lo = R_spin * (1.0 + 1e-6)
    val_lo, _, _ = eval_dphi(R_A_lo)
    if val_lo is None:
        return dict(order="continuous", tau0_c=tau0_min_dis, r_c=0.0, A_c=0.0)

    R_A_hi = R_spin * 1.5
    for _ in range(100):
        val_hi, _, _ = eval_dphi(R_A_hi)
        if val_hi is None:
            R_A_max = brentq(lambda R: -(c_ord * R + u_c0 * S012(R)[1]) - tau0_min_dis, R_A_lo, R_A_hi, rtol=1e-12)
            val_max, _, _ = eval_dphi(R_A_max * (1.0 - 1e-8))
            if val_max is not None and val_max <= 0.0:
                R_A_hi = R_A_max * (1.0 - 1e-8)
                break
            return dict(order="continuous", tau0_c=tau0_min_dis, r_c=0.0, A_c=0.0)
        if val_hi <= 0.0:
            break
        R_A_lo = R_A_hi
        R_A_hi *= 2.0

    R_A_c = brentq(lambda R: eval_dphi(R)[0], R_A_lo, R_A_hi, rtol=1e-12)
    _, tau0_c, R_0_c = eval_dphi(R_A_c)
    A_c = np.sqrt(R_A_c / (gamma_rho * u_c0))
    return dict(order="first-order", tau0_c=tau0_c, r_c=R_0_c, R_A_c=R_A_c, A_c=A_c)


def verify_rg_and_brazovskii_benchmarks():
    print("\n" + "=" * 84)
    print("SECTION 3: MODE-RESOLVED MATRIX RG, BRAZOVSKII BENCHMARKS & LARGE-N B_crit_RG")
    print("=" * 84)

    # B1: Single-mode Ising (N=1), classical & quantum -> strictly continuous
    for reg in ["classical", "quantum"]:
        o1 = classify_matrix_rg(np.array([0.0]), np.array([1.0]), np.array([[0.05]]), regime=reg, Lam_uv=10.0)
        assert o1["order"] == "continuous"
    print("  B1 Single-mode Ising (N=1, classical & quantum): strictly continuous [PASS]")

    # B2: Exact Hohenberg-Swift (1995) classical Brazovskii coexistence (N=200, rho=2):
    N_deg = 200
    u_s0, u_c0 = 1e-4, 2e-4
    sc = (0.5 * u_c0) ** (2.0 / 3.0)
    ob = solve_brazovskii_coexistence(np.zeros(N_deg), np.ones(N_deg) / N_deg, u_s0, u_c0, "classical", Lam_uv=100.0)
    hs_expected = -2.0308 * ((N_deg - 1) / N_deg) ** (2.0 / 3.0)
    assert ob["order"] == "first-order" and abs(ob["tau0_c"] / sc - hs_expected) < 2e-3
    print(
        f"  B2 Ideal classical Brazovskii (HS 1995): tau0_c/sc = {ob['tau0_c']/sc:.5f} "
        f"(HS N=200: {hs_expected:.5f}), r_c/sc = {ob['r_c']/sc:.5f}, R_A/sc = {ob['R_A_c']/sc:.5f} [PASS]"
    )

    # B3: Ideal quantum Brazovskii (GLG 2010):
    ob_q = solve_brazovskii_coexistence(np.zeros(N_deg), np.ones(N_deg) / N_deg, 0.5, 1.0, "quantum", Lam_uv=20.0)
    assert ob_q["order"] == "first-order" and ob_q["A_c"] > 0.4
    print(f"  B3 Ideal quantum Brazovskii (GLG 2010): first-order, tau0_c = {ob_q['tau0_c']:.5f}, A_c = {ob_q['A_c']:.5f} [PASS]")

    # B4: Exact hypercubic mode-number threshold N_crit = 1 + 3*u_s/u_c (constant off-diagonal coupling):
    for beta_t, expected_first_n in [(0.35, None), (0.60, 4), (1.00, 3)]:
        cs, cc = gpe_quartic_couplings(beta_t, 0.0)
        rho = cc / cs
        for n in [2, 3, 4]:
            U0 = np.full((n, n), 0.01 * rho)
            np.fill_diagonal(U0, 0.01)
            on = classify_matrix_rg(np.zeros(n), np.ones(n) / n, U0, "classical", Lam_uv=10.0, n_bisect=24)
            want = "first-order" if (expected_first_n is not None and n >= expected_first_n) else "continuous"
            assert on["order"] == want, f"Hypercubic mismatch at beta={beta_t}, n={n}: got {on['order']}, want {want}"
    print("  B4 Exact hypercubic N_crit = 1 + 3*u_s/u_c verified across beta=0.35, 0.60, 1.0 [PASS]")

    # B5: Linear lifted degeneracy tricritical scaling in Hartree-Brazovskii coexistence:
    N_m = 40
    sc_l = (0.5 * 0.02) ** (2.0 / 3.0)
    zeta_39 = np.sum(1.0 / np.arange(1, N_m) ** 1.5)
    step_tri_an = (0.02 * zeta_39 / (4.0 * N_m)) ** (2.0 / 3.0)
    ob_lo = solve_brazovskii_coexistence(0.8 * step_tri_an * np.arange(N_m), np.ones(N_m) / N_m, 0.01, 0.02, "classical", 20.0)
    ob_hi = solve_brazovskii_coexistence(1.2 * step_tri_an * np.arange(N_m), np.ones(N_m) / N_m, 0.01, 0.02, "classical", 20.0)
    assert ob_lo["order"] == "first-order" and ob_hi["order"] == "continuous"
    print(
        f"  B5 Lifted-degeneracy tricritical step (N=40): analytic={step_tri_an:.5f} ({step_tri_an/sc_l:.3f}*sc); "
        f"0.8x -> first-order (A_c={ob_lo['A_c']:.3f}), 1.2x -> continuous [PASS]"
    )

    # B6: Exact symmetry-reduced large-N counterexample to universal B_cl > C_RG > 1 in 1-loop Wilsonian RG:
    b6_brackets = [
        (4,   25.00, 28.00),
        (8,    2.90,  3.40),
        (16,   0.95,  1.20),
        (32,   0.45,  0.55),
        (64,   0.30,  0.45),
        (256,  0.22,  0.40),
    ]
    parts = []
    for N_sym, b_lo, b_hi in b6_brackets:
        o_lo, _ = classify_sym_large_N(N_sym, 0.01, b_lo, 1.0, 1.758, Lam_uv=20.0)
        o_hi, r_sp = classify_sym_large_N(N_sym, 0.01, b_hi, 1.0, 1.758, Lam_uv=20.0)
        assert o_lo == "continuous" and o_hi == "first-order", f"B6 bracket failed at N={N_sym}: {o_lo}, {o_hi}"
        parts.append(f"N={N_sym}:({b_lo:.2f},{b_hi:.2f})")
    # Also verify exact full 32x32 matrix RG directly at N=32, B=0.70 < 1 (no symmetry reduction):
    N_chk = 32
    Dm32 = np.full(N_chk, 0.01)
    Dm32[0] = 0.0
    U32 = np.full((N_chk, N_chk), 1.758)
    np.fill_diagonal(U32, 1.0)
    w_tot32 = 0.70 * (0.01**1.5) / (0.25 * 0.758 * 1.758 * ((N_chk - 1.0) / N_chk))
    o32 = classify_matrix_rg(Dm32, np.full(N_chk, w_tot32 / N_chk), U32, "classical", Lam_uv=20.0, n_bisect=28)
    assert o32["order"] == "first-order", f"Full 32x32 RG counterexample failed at B=0.70!"
    print(f"  B6 1-loop Wilsonian RG B_crit_RG brackets (Delta=0.01, rho=1.758): {', '.join(parts)}")
    print(f"     Direct full 32x32 matrix RG at B_cl=0.70 < 1: {o32['order']} (r_spin={o32['r_spin']:.3e})")
    print("     -> Refutes universal B_cl > C_RG > 1 (running-mass enhancement pushes B_crit_RG < 1 at N>=32) [PASS]")
    print("  [PASS] Section 3 verified.")


# =============================================================================
# 4. REALIZED CAVITIES (DEPLETION AUDIT), DESIGN WINDOW & ASTIGMATISM DICHOTOMY
# =============================================================================
def evaluate_exact_cavity(
    spec, delta0_hz, atom_name="Rb87", beta=1.5, n0_lam2=15.0,
    T_bec_nK=50.0, regime="thermal", gamma_at_over_wr=1e-2,
    use_real_xi=False, T_override_over_Er=None, Lam_uv=15.0, max_rg_modes=26,
    force_rg=False,
):
    atom = ATOMS[atom_name]
    lam = spec["lam"]
    k_c = 2.0 * np.pi / lam
    E_r = (HBAR * k_c) ** 2 / (2.0 * atom["mass"])
    nu_r = E_r / H_PLANCK
    NA = spec["NA"]
    theta_max = np.arcsin(min(NA, 0.999))
    theta_rel_max = min(2.0 * theta_max, 0.5 * np.pi)
    kzR = k_c * spec["zR_y"]
    m_turn = max(1, int(np.ceil(0.5 * kzR * NA**2)))

    idx_valid = np.where(np.abs(spec["dnu_hz"]) < 0.85 * spec["fsr"])[0]
    if len(idx_valid) == 0:
        idx_valid = np.array([0])
    m_v, dnu_v, k_v = spec["m"][idx_valid], spec["dnu_hz"][idx_valid], spec["k_tot_hz"][idx_valid]
    delta_v = delta0_hz + dnu_v
    W_v = delta_v / (delta_v**2 + k_v**2)
    pos = W_v > 0.0
    m_pos, delta_pos, k_pos, W_pos = m_v[pos], delta_v[pos], k_v[pos], W_v[pos]

    idx_star = int(np.argmax(W_pos))
    W_star = W_pos[idx_star]
    Delta_m = 1.0 - W_pos / W_star
    N_eff_W = float((np.sum(W_pos) ** 2) / np.sum(W_pos**2))
    Ds = np.sort(Delta_m)
    Delta_gap1 = float(Ds[1]) if len(Ds) > 1 else np.inf

    theta_lo = np.arcsin(np.minimum(np.sqrt(2.0 * m_pos / kzR), NA))
    theta_hi = np.arcsin(np.minimum(np.sqrt(2.0 * (m_pos + 1.0) / kzR), NA))
    dtheta_pos = theta_hi - theta_lo
    theta_mid = 0.5 * (theta_lo + theta_hi)
    vmask = m_pos >= m_turn
    if np.any(vmask):
        dth_v = theta_max / (int(np.max(m_pos)) + 1.0)
        dtheta_pos = np.where(vmask, dth_v, dtheta_pos)
        theta_mid = np.where(vmask, theta_max, theta_mid)
        if np.sum(dtheta_pos) > theta_max:
            dtheta_pos *= theta_max / np.sum(dtheta_pos)
    frac_m = dtheta_pos / theta_max

    xi_ideal = 2.0 / (k_c * NA**2)
    delta_l2 = delta_pos[idx_star] - 2.0 * spec["eps_z"]
    W_l2 = 0.5 * delta_l2 / (delta_l2**2 + k_pos[idx_star] ** 2) if delta_l2 > 0 else 0.0
    xi_real = max(0.5 * spec["zR_z"] * np.sqrt(max(1.0 - W_l2 / W_star, 0.5)), xi_ideal)
    xi_0 = xi_real if use_real_xi else xi_ideal

    geom_fac = 2.0 * theta_max / (n0_lam2 * (xi_0 / lam))
    T_bec_over_Er = (K_BOLTZ * T_bec_nK * 1e-9) / E_r

    if T_override_over_Er is not None:
        w_m = frac_m * geom_fac * T_override_over_Er / (1.0 + 2.0 * beta)
        rg_reg = "classical"
    elif regime == "quantum":
        w_m = frac_m * geom_fac / np.sqrt(1.0 + 2.0 * beta)
        rg_reg = "quantum"
    elif regime == "thermal":
        w_m = frac_m * geom_fac * T_bec_over_Er / (1.0 + 2.0 * beta)
        rg_reg = "classical"
    elif regime == "dissipative":
        T_eff_over_Er = (delta_pos**2 + k_pos**2) / (4.0 * delta_pos * nu_r)
        gamma_cav_over_wr = (1.0 + 2.0 * beta) * (W_pos / W_star) * (nu_r * k_pos) / (delta_pos**2 + k_pos**2)
        if gamma_at_over_wr > 0.0:
            T_st = (gamma_cav_over_wr * T_eff_over_Er + gamma_at_over_wr * T_bec_over_Er) / (gamma_cav_over_wr + gamma_at_over_wr)
        else:
            T_st = T_eff_over_Er
        w_m = frac_m * geom_fac * T_st / (1.0 + 2.0 * beta)
        rg_reg = "classical"
    else:
        raise ValueError(regime)

    # Full angle-dependent cross coupling c_cross(beta, |theta_m - theta_{m*}|) AND aperture upper envelope:
    cs0, cc_vec = gpe_quartic_couplings(beta, np.abs(theta_mid - theta_mid[idx_star]))
    _, cc_max = gpe_quartic_couplings(beta, theta_rel_max)
    u_s0 = 2.0 * cs0 / (1.0 + 2.0 * beta)
    u_c_vec = 2.0 * cc_vec / (1.0 + 2.0 * beta)
    rho_vec = cc_vec / cs0
    u_c_max = 2.0 * cc_max / (1.0 + 2.0 * beta)
    rho_max = cc_max / cs0

    other = np.arange(len(Delta_m)) != idx_star
    if rg_reg == "classical":
        B_ang = float(0.25 * np.sum(np.maximum(rho_vec[other] - 1.0, 0.0) * u_c_vec[other] * w_m[other] / np.maximum(Delta_m[other], 1e-12) ** 1.5)) if np.any(other) else 0.0
        B_hb_max = float(0.25 * max(rho_max - 1.0, 0.0) * u_c_max * np.sum(w_m[other] / np.maximum(Delta_m[other], 1e-12) ** 1.5)) if np.any(other) else 0.0
    else:
        B_ang = float(np.sum(np.maximum(rho_vec[other] - 1.0, 0.0) * u_c_vec[other] * w_m[other] / (4.0 * np.pi * np.maximum(Delta_m[other], 1e-12)))) if np.any(other) else 0.0
        B_hb_max = float((max(rho_max - 1.0, 0.0) * u_c_max / (4.0 * np.pi)) * np.sum(w_m[other] / np.maximum(Delta_m[other], 1e-12))) if np.any(other) else 0.0

    # Exact Hartree-Brazovskii depletion inequality with angle-dependent F_BEC(beta, theta_rel_max) <= F_max(pi/2):
    if rg_reg == "classical" and np.any(other):
        phi2_oth_zero = float(np.sum(w_m[other] / (2.0 * np.sqrt(Delta_m[other]))))
        assert B_ang <= B_hb_max * (1.0 + 1e-10)
        assert B_hb_max <= (F_bec(beta, theta_rel_max) / Delta_gap1) * phi2_oth_zero * (1.0 + 1e-10)
        assert B_hb_max <= (F_bec(beta, 0.5 * np.pi) / Delta_gap1) * phi2_oth_zero * (1.0 + 1e-10)

    keep = np.argsort(Delta_m)[:max_rg_modes] if len(Delta_m) > max_rg_modes else np.arange(len(Delta_m))
    Dm_k, wm_k, th_k = Delta_m[keep], w_m[keep], theta_mid[keep]
    _, cc_mat = gpe_quartic_couplings(beta, np.abs(th_k[:, None] - th_k[None, :]))
    U_init = 2.0 * cc_mat / (1.0 + 2.0 * beta)
    np.fill_diagonal(U_init, u_s0)

    # Effective weighted cross coupling for scalar coexistence jump estimate:
    if np.any(other):
        wt_c = w_m[other] / np.maximum(Delta_m[other], 1e-12) ** (1.5 if rg_reg == "classical" else 1.0)
        u_c_eff = float(np.dot(wt_c, u_c_vec[other]) / max(np.sum(wt_c), 1e-30))
    else:
        u_c_eff = u_c_max

    if (not force_rg) and (B_hb_max <= 1e-2):
        order_rg = "continuous"
        dn_jump = 0.0
        tau0_c = 0.0
        r_c = 0.0
    else:
        out_rg = classify_matrix_rg(Dm_k, wm_k, U_init, regime=rg_reg, Lam_uv=Lam_uv)
        out_br = solve_brazovskii_coexistence(Delta_m, w_m, u_s0, u_c_eff, regime=rg_reg, Lam_uv=Lam_uv)
        order_rg = out_rg["order"]
        if order_rg == "first-order" and out_br["order"] == "first-order":
            dn_jump = float(2.0 * np.sqrt(2.0) * out_br["A_c"])
            tau0_c = float(out_br["tau0_c"])
            r_c = float(out_br["r_c"])
        else:
            dn_jump = 0.0
            tau0_c = float(out_rg.get("tau0_c", 0.0))
            r_c = float(out_rg.get("r_c", 0.0))

    if rg_reg == "classical":
        phi2_oth = float(np.sum(w_m[other] / (2.0 * np.sqrt(max(r_c, 0.0) + Delta_m[other])))) if np.any(other) else 0.0
    else:
        phi2_oth = float(np.sum(w_m[other] * np.log((Lam_uv**2 + max(r_c, 0.0) + Delta_m[other]) / (max(r_c, 0.0) + Delta_m[other])) / (4.0 * np.pi))) if np.any(other) else 0.0

    return dict(
        order_rg=order_rg, m_star=int(m_pos[idx_star]), m_turn=m_turn,
        Delta_gap1=Delta_gap1, N_eff_W=N_eff_W, B_ang=B_ang, B_hb_max=B_hb_max,
        dn_jump=dn_jump, tau0_c=tau0_c, r_c=r_c, phi2_oth=phi2_oth,
        xi_ideal_um=xi_ideal * 1e6, xi_real_um=xi_real * 1e6,
    )


def verify_realized_cavities_and_design_window():
    print("\n" + "=" * 84)
    print("SECTION 4: REALIZED CAVITIES (DEPLETION AUDIT), DESIGN WINDOW & ASTIGMATISM")
    print("=" * 84)

    realized = [
        ("EPFL 2505.10733 (d=214um, Li7)",    10e-3,  2.0e-3,   670.977e-9, 214e-6,   23500, +7e-6, "Li7",  500e6),
        ("EPFL 2505.10733 (d=214um, Rb87)",   10e-3,  2.0e-3,   780.241e-9, 214e-6,   23500, +7e-6, "Rb87", 500e6),
        ("EPFL ast-lim fav (d=7.5um, Rb87)",  10e-3,  2.0e-3,   780.241e-9, 7.5e-6,   23500, +7e-6, "Rb87", 200e6),
        ("EPFL dR=0 pushed (d=1.0um, Rb87)",  10e-3,  2.0e-3,   780.241e-9, 1.0e-6,   23500,  0.0,  "Rb87", 400e6),
        ("EPFL dR=0 lam/2 (d=0.39um, Rb87)",  10e-3,  2.0e-3,   780.241e-9, 0.39e-6,  23500,  0.0,  "Rb87", 200e6),
        ("CQT 2312.04888 (d=7.8um, a_exp)",   5.5e-3, 0.70e-3,  780.241e-9, 7.8e-6,     627,  0.0,  "Rb87", 1000e6),
        ("CQT 1806.03038 (d=0.207um, a_exp)", 5.5e-3, 0.70e-3,  780.241e-9, 0.207e-6,   627,  0.0,  "Rb87", 120e6),
        ("CQT 1806.03038 (d=0.207um, a_nom)", 5.5e-3, 2.035e-3, 780.241e-9, 0.207e-6,   627,  0.0,  "Rb87", 150e6),
    ]

    print("  (a) Realized & pushed cavities AT TESTED PARAMETERS (beta=1.5, n0*lam^2=15, T_BEC=50 nK, listed d0):")
    print("      [Intact-BEC perturbative validity threshold: <phi^2>_oth <= 0.25]")
    non_pert_lbr = []
    for label, R, a, lam, d, F0, dR, atom, d0 in realized:
        sp = build_cavity_spectrum(R, a, lam, d, F0, dR_ast=dR, n_mir=1024)
        rq = evaluate_exact_cavity(sp, d0, atom, 1.5, 15.0, 50.0, "quantum", 0.0, False)
        rt = evaluate_exact_cavity(sp, d0, atom, 1.5, 15.0, 50.0, "thermal", 0.0, False)
        r2 = evaluate_exact_cavity(sp, d0, atom, 1.5, 15.0, 50.0, "dissipative", 1e-2, False)
        rl = evaluate_exact_cavity(sp, d0, atom, 1.5, 15.0, 50.0, "dissipative", 0.0, True, force_rg=True)
        assert rq["order_rg"] == "continuous" and rq["phi2_oth"] < 0.01
        assert rt["order_rg"] == "continuous" and rt["phi2_oth"] < 0.01
        assert r2["order_rg"] == "continuous" and r2["phi2_oth"] < 0.01
        lbr_valid = "PERT:2nd" if rl["phi2_oth"] <= 0.25 else "NON-PERT(dep>0.25)"
        if rl["phi2_oth"] > 0.25:
            non_pert_lbr.append((label, rl["phi2_oth"]))
        print(
            f"    {label:34s} (d0={d0/1e6:4.0f}MHz) | m_cut={sp['m_cut']:3d} G1={rq['Delta_gap1']:.2f} Ne={rq['N_eff_W']:3.1f} | "
            f"Qu:dep={rq['phi2_oth']:.1e} Th:dep={rt['phi2_oth']:.1e} 2B2:dep={r2['phi2_oth']:.1e} [all 2nd] | "
            f"Lbr(xi_r):B={rl['B_ang']:.2f},dep={rl['phi2_oth']:.3f} [{lbr_valid}]"
        )
    assert len(non_pert_lbr) == 5, f"Expected exactly 5 non-perturbative Lbr cases, got {len(non_pert_lbr)}"
    dep_min = min(x[1] for x in non_pert_lbr)
    dep_max = max(x[1] for x in non_pert_lbr)
    print(f"      -> {len(non_pert_lbr)}/{len(realized)} pure-Lindblad runs have dep in [{dep_min:.3f}, {dep_max:.3f}], OUTSIDE perturbative matrix-RG validity!")

    # Parameter-sensitivity spot check on CQT d=0.207 um (a_nom) at lower density / higher T / parabolic detuning:
    sp_cqt_nom = build_cavity_spectrum(5.5e-3, 2.035e-3, 780.241e-9, 0.207e-6, 627, 0.0, n_mir=512)
    d0_parab = sp_cqt_nom["k0_hwhm"] - sp_cqt_nom["dnu_hz"][2]
    r_sens1 = evaluate_exact_cavity(sp_cqt_nom, 150e6, "Rb87", 1.5, 3.0, 200.0, "dissipative", 1e-2, False, force_rg=True)
    r_sens2 = evaluate_exact_cavity(sp_cqt_nom, d0_parab, "Rb87", 1.5, 3.0, 200.0, "dissipative", 1e-3, True, force_rg=True)
    assert r_sens1["order_rg"] == "continuous" and r_sens1["phi2_oth"] < 0.25
    assert r_sens2["order_rg"] == "continuous" and r_sens2["phi2_oth"] < 0.25
    print(
        f"      Sensitivity check CQT(0.207um,a_nom, n0=3, T=200nK): "
        f"2B(1e-2,d0=150MHz)->{r_sens1['order_rg']}(B={r_sens1['B_ang']:.3f},dep={r_sens1['phi2_oth']:.4f}); "
        f"2B(1e-3,parab m*=2,d0={d0_parab/1e6:.1f}MHz)->{r_sens2['order_rg']}(B={r_sens2['B_ang']:.3f},dep={r_sens2['phi2_oth']:.4f})"
    )

    # (b) Perturbative first-order design window (both RG = first-order AND intact BEC <phi^2>_oth <= 0.25):
    print("\n  (b) Realizable perturbative first-order window (R=25 & 50 mm, NA=0.37, d=50 nm, F0=50, Rb87, beta=1.5, n0*lam^2=15):")
    macro_cache = {}
    for lbl, R_m in [("Macro25 (R=25mm)", 25e-3), ("Macro50 (R=50mm)", 50e-3)]:
        sp_m = build_cavity_spectrum(R_m, 0.37 * R_m, 780.241e-9, 50e-9, 50.0, 0.0, n_modes=45, n_mir=1024)
        assert np.array_equal(sp_m["fl"]["n_zeros"], np.arange(45)), f"Mode ordering swap in {lbl}!"
        kzR = (2 * np.pi / 780.241e-9) * sp_m["zR_y"]
        m_turn = max(1, int(np.ceil(0.5 * kzR * 0.37**2)))
        m_pk = max(1, min(m_turn // 2, int(round(1.5 * sp_m["k0_hwhm"] / sp_m["eps_y"]))))
        d0_opt = sp_m["k0_hwhm"] - sp_m["dnu_hz"][m_pk]

        r_th = evaluate_exact_cavity(sp_m, d0_opt, "Rb87", 1.5, 15.0, 50.0, "thermal", 0.0, True, force_rg=True)
        r_t20 = evaluate_exact_cavity(sp_m, d0_opt, "Rb87", 1.5, 15.0, T_override_over_Er=20.0, use_real_xi=True)
        r_2b = evaluate_exact_cavity(sp_m, d0_opt, "Rb87", 1.5, 15.0, regime="dissipative", gamma_at_over_wr=1e-2, use_real_xi=True)
        macro_cache[lbl] = (r_t20, r_2b)
        assert r_th["order_rg"] == "continuous"
        assert r_t20["order_rg"] == "first-order" and r_t20["phi2_oth"] < 0.10
        assert r_2b["order_rg"] == "first-order" and r_2b["phi2_oth"] < 0.25
        print(
            f"    {lbl}: k0/eps={sp_m['k0_hwhm']/sp_m['eps_y']:.2f}, G1={r_th['Delta_gap1']:.4f}, Ne={r_th['N_eff_W']:.1f}, xi_real={r_th['xi_real_um']:.1f}um"
        )
        print(f"      Thermal 50nK : {r_th['order_rg']:11s} (B_ang={r_th['B_ang']:.3f}, <phi^2>_oth={r_th['phi2_oth']:.4f})")
        print(
            f"      T/Er = 20    : {r_t20['order_rg']:11s} (B_ang={r_t20['B_ang']:.2f}, dn={r_t20['dn_jump']:.3f}, tau0_c={r_t20['tau0_c']:+.3f}, <phi^2>_oth={r_t20['phi2_oth']:.3f})"
        )
        print(
            f"      2-Bath(1e-2) : {r_2b['order_rg']:11s} (B_ang={r_2b['B_ang']:.2f}, dn={r_2b['dn_jump']:.3f}, tau0_c={r_2b['tau0_c']:+.3f}, <phi^2>_oth={r_2b['phi2_oth']:.3f})"
        )

    # (c) Astigmatism orientation dichotomy at Macro25 for BOTH T/Er=20 AND 2-Bath(gamma_at/wr=0.01):
    print("\n  (c) Astigmatism orientation dichotomy at Macro25 (R=25mm, NA=0.37, F0=50, d_min=50nm, beta=1.5, n0*lam^2=15, xi_real):")
    r0_t20, r0_2b = macro_cache["Macro25 (R=25mm)"]
    print(
        f"    dR=  0.0nm | T/Er=20 : FAV(xi_r={r0_t20['xi_real_um']:4.1f}um)={r0_t20['order_rg']:11s}(B={r0_t20['B_ang']:5.2f},dn={r0_t20['dn_jump']:.3f},dep={r0_t20['phi2_oth']:.3f}) | "
        f"UNF(G1={r0_t20['Delta_gap1']:.4f})={r0_t20['order_rg']:11s}(B={r0_t20['B_ang']:5.2f},dn={r0_t20['dn_jump']:.3f},dep={r0_t20['phi2_oth']:.3f})"
    )
    print(
        f"               | 2B(1e-2): FAV(xi_r={r0_2b['xi_real_um']:4.1f}um)={r0_2b['order_rg']:11s}(B={r0_2b['B_ang']:5.2f},dn={r0_2b['dn_jump']:.3f},dep={r0_2b['phi2_oth']:.3f}) | "
        f"UNF(G1={r0_2b['Delta_gap1']:.4f})={r0_2b['order_rg']:11s}(B={r0_2b['B_ang']:5.2f},dn={r0_2b['dn_jump']:.3f},dep={r0_2b['phi2_oth']:.3f})"
    )

    # Reuse the single FAV d_y=50nm Fox-Li spectrum across all dR (R_y changes by <= 1e-5, updating zR_z & eps_z exactly):
    sp_f_base = build_cavity_spectrum(25e-3, 0.37 * 25e-3, 780.241e-9, 50e-9, 50.0, 0.0, n_modes=45, n_mir=512)

    def make_fav_spec(dR):
        s = dict(sp_f_base)
        L_new = 2.0 * 25e-3 - (50e-9 + dR)
        R_z = 25e-3 + 0.5 * dR
        d_z = 2.0 * R_z - L_new
        g_z = 1.0 - L_new / R_z
        s["dR_ast"] = +dR
        s["d_z"] = d_z
        s["g_z"] = g_z
        s["zR_z"] = 0.5 * np.sqrt(d_z * (2.0 * R_z - d_z))
        s["eps_z"] = s["fsr"] * np.arccos(abs(g_z)) / np.pi
        return s

    for dR_nm in [25.0, 50.0, 200.0]:
        dR = dR_nm * 1e-9
        sp_f = make_fav_spec(dR)
        kzR_f = (2 * np.pi / 780.241e-9) * sp_f["zR_y"]
        mt_f = max(1, int(np.ceil(0.5 * kzR_f * 0.37**2)))
        mp_f = max(1, min(mt_f // 2, int(round(1.5 * sp_f["k0_hwhm"] / sp_f["eps_y"]))))
        d0_f = sp_f["k0_hwhm"] - sp_f["dnu_hz"][mp_f]
        rf_t20 = evaluate_exact_cavity(sp_f, d0_f, "Rb87", 1.5, 15.0, T_override_over_Er=20.0, use_real_xi=True)
        rf_2b = evaluate_exact_cavity(sp_f, d0_f, "Rb87", 1.5, 15.0, regime="dissipative", gamma_at_over_wr=1e-2, use_real_xi=True)

        sp_u = build_cavity_spectrum(25e-3, 0.37 * 25e-3, 780.241e-9, 50e-9 + dR, 50.0, -dR, n_modes=45, n_mir=512)
        kzR_u = (2 * np.pi / 780.241e-9) * sp_u["zR_y"]
        mt_u = max(1, int(np.ceil(0.5 * kzR_u * 0.37**2)))
        mp_u = max(1, min(mt_u // 2, int(round(1.5 * sp_u["k0_hwhm"] / sp_u["eps_y"]))))
        d0_u = sp_u["k0_hwhm"] - sp_u["dnu_hz"][mp_u]
        ru_t20 = evaluate_exact_cavity(sp_u, d0_u, "Rb87", 1.5, 15.0, T_override_over_Er=20.0, use_real_xi=True)
        ru_2b = evaluate_exact_cavity(sp_u, d0_u, "Rb87", 1.5, 15.0, regime="dissipative", gamma_at_over_wr=1e-2, use_real_xi=True)

        print(
            f"    dR={dR_nm:5.1f}nm | T/Er=20 : FAV(xi_r={rf_t20['xi_real_um']:4.1f}um)={rf_t20['order_rg']:11s}(B={rf_t20['B_ang']:5.2f},dn={rf_t20['dn_jump']:.3f},dep={rf_t20['phi2_oth']:.3f}) | "
            f"UNF(G1={ru_t20['Delta_gap1']:.4f})={ru_t20['order_rg']:11s}(B={ru_t20['B_ang']:5.2f},dn={ru_t20['dn_jump']:.3f},dep={ru_t20['phi2_oth']:.3f})"
        )
        print(
            f"               | 2B(1e-2): FAV(xi_r={rf_2b['xi_real_um']:4.1f}um)={rf_2b['order_rg']:11s}(B={rf_2b['B_ang']:5.2f},dn={rf_2b['dn_jump']:.3f},dep={rf_2b['phi2_oth']:.3f}) | "
            f"UNF(G1={ru_2b['Delta_gap1']:.4f})={ru_2b['order_rg']:11s}(B={ru_2b['B_ang']:5.2f},dn={ru_2b['dn_jump']:.3f},dep={ru_2b['phi2_oth']:.3f})"
        )
        if dR_nm == 50.0:
            assert rf_t20["order_rg"] == "continuous" and ru_t20["order_rg"] == "continuous"
            assert rf_2b["order_rg"] == "first-order" and abs(rf_2b["dn_jump"] - 0.722) < 0.01 and rf_2b["phi2_oth"] < 0.15
            assert ru_2b["order_rg"] == "continuous"

    # Exact critical astigmatism threshold brackets at Macro25:
    for label_th, dR_lo, dR_hi, orient, mode_t in [
        ("Macro25 T/Er=20 FAV",   3.0,   4.5, "FAV", "T20"),
        ("Macro25 T/Er=20 UNF",   1.0,   2.0, "UNF", "T20"),
        ("Macro25 2B(1e-2) UNF", 38.0,  41.0, "UNF", "2B"),
        ("Macro25 2B(1e-2) FAV", 430.0, 450.0, "FAV", "2B"),
    ]:
        res_pair = []
        for val_nm in [dR_lo, dR_hi]:
            dR = val_nm * 1e-9
            sp_t = make_fav_spec(dR) if orient == "FAV" else build_cavity_spectrum(25e-3, 0.37 * 25e-3, 780.241e-9, 50e-9 + dR, 50.0, -dR, n_modes=45, n_mir=512)
            kzR_t = (2 * np.pi / 780.241e-9) * sp_t["zR_y"]
            mt_t = max(1, int(np.ceil(0.5 * kzR_t * 0.37**2)))
            mp_t = max(1, min(mt_t // 2, int(round(1.5 * sp_t["k0_hwhm"] / sp_t["eps_y"]))))
            d0_t = sp_t["k0_hwhm"] - sp_t["dnu_hz"][mp_t]
            if mode_t == "T20":
                r_t = evaluate_exact_cavity(sp_t, d0_t, "Rb87", 1.5, 15.0, T_override_over_Er=20.0, use_real_xi=True)
            else:
                r_t = evaluate_exact_cavity(sp_t, d0_t, "Rb87", 1.5, 15.0, regime="dissipative", gamma_at_over_wr=1e-2, use_real_xi=True)
            res_pair.append(r_t)
        assert res_pair[0]["order_rg"] == "first-order" and res_pair[1]["order_rg"] == "continuous"
        print(
            f"    Threshold bracket {label_th:20s}: dR_c in ({dR_lo:.1f}, {dR_hi:.1f}) nm "
            f"[at {dR_lo:.1f}nm: 1st, dn={res_pair[0]['dn_jump']:.3f}, dep={res_pair[0]['phi2_oth']:.3f}; at {dR_hi:.1f}nm: 2nd]"
        )

    # Also verify Macro50 at dR = 50 nm in 2-Bath(1e-2) (both orientations remain first-order!):
    for orient, sgn in [("FAV", +1.0), ("UNF", -1.0)]:
        dR = 50e-9
        sp_50 = build_cavity_spectrum(50e-3, 0.37 * 50e-3, 780.241e-9, 50e-9 + dR, 50.0, sgn * dR, n_modes=45, n_mir=512)
        kzR_50 = (2 * np.pi / 780.241e-9) * sp_50["zR_y"]
        mt_50 = max(1, int(np.ceil(0.5 * kzR_50 * 0.37**2)))
        mp_50 = max(1, min(mt_50 // 2, int(round(1.5 * sp_50["k0_hwhm"] / sp_50["eps_y"]))))
        d0_50 = sp_50["k0_hwhm"] - sp_50["dnu_hz"][mp_50]
        r_50_2b = evaluate_exact_cavity(sp_50, d0_50, "Rb87", 1.5, 15.0, regime="dissipative", gamma_at_over_wr=1e-2, use_real_xi=True)
        assert r_50_2b["order_rg"] == "first-order" and r_50_2b["phi2_oth"] < 0.25
        print(
            f"    Macro50 dR=50.0nm 2B(1e-2) {orient}: {r_50_2b['order_rg']} "
            f"(B={r_50_2b['B_ang']:.2f}, dn={r_50_2b['dn_jump']:.3f}, dep={r_50_2b['phi2_oth']:.3f})"
        )

    print("  [PASS] Section 4 verified.")


if __name__ == "__main__":
    t0 = time.time()
    verify_gpe_and_quartic_bounds()
    verify_cavity_optics_and_foxli()
    verify_rg_and_brazovskii_benchmarks()
    verify_realized_cavities_and_design_window()
    print(f"\nALL VERIFICATION CHECKS PASSED CLEANLY in {time.time() - t0:.1f}s.")
