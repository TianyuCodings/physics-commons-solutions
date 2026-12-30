#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000314 (PC-314), Issue #11541 (Round 2):
Coherent transport of electronic excitation in microtubules.

Reproduces all analytical identities, convergence checks, sensitivity tests, 1La/1Lb 2D-UV
polarization/contamination bounds, and numerical results reported in SOLUTION.md and CHANGES.md
using only Python 3 standard library, numpy, and scipy (no network, deterministic).
Exits with code 0 if every assertion passes.
"""

import time
import numpy as np
from scipy import linalg, optimize, sparse
from scipy.sparse.linalg import expm_multiply
from scipy.special import erf

# =============================================================================
# Fundamental Physical Constants (SI 2019 exact definitions)
# =============================================================================
H = 6.62607015e-34
HBAR = H / (2.0 * np.pi)
C = 2.99792458e8
KB = 1.380649e-23
EPS0 = 8.8541878128e-12
E_CHARGE = 1.602176634e-19
M_E = 9.1093837015e-31
DEBYE = 3.33564095e-30

CM1_TO_RADS = 2.0 * np.pi * C * 100.0
RADS_TO_CM1 = 1.0 / CM1_TO_RADS
CM1_TO_J = H * C * 100.0
J_TO_CM1 = 1.0 / CM1_TO_J
FS = 1e-15
PS = 1e-12
NS = 1e-9

T_PHYS = 310.0  # K (physiological temperature)
KBT_CM1 = (KB * T_PHYS) * J_TO_CM1  # 215.46 cm^-1


# =============================================================================
# Core Mathematical Functions (Lineshapes, Pade PSD, HEOM, Forster, 2D-UV)
# =============================================================================
def onsager_factor(eps):
    """Onsager spherical-cavity reaction-field factor f_Ons(eps) = 2(eps-1)/(2eps+1)."""
    return 2.0 * (eps - 1.0) / (2.0 * eps + 1.0)


def first_crossing_brentq(func, t_grid, target=0.0):
    """Find the FIRST crossing where func(t) >= target using grid scan + brentq refinement."""
    vals = np.array([func(float(t)) - target for t in t_grid], dtype=float)
    hits = np.where(vals >= 0.0)[0]
    assert len(hits) > 0, "No crossing found on scan grid"
    idx = int(hits[0])
    if idx == 0:
        return float(t_grid[0])
    return float(optimize.brentq(lambda t: func(float(t)) - target, float(t_grid[idx - 1]), float(t_grid[idx])))


def first_crossing_below_linear(vals, t_grid, threshold):
    """Linearly interpolated FIRST crossing where vals(t) <= threshold."""
    hits = np.where(vals <= threshold)[0]
    assert len(hits) > 0, "No crossing below threshold found"
    idx = int(hits[0])
    if idx == 0:
        return float(t_grid[0])
    t0, t1 = float(t_grid[idx - 1]), float(t_grid[idx])
    y0, y1 = float(vals[idx - 1]), float(vals[idx])
    return t0 + (threshold - y0) * (t1 - t0) / (y1 - y0)


def g_drude_quad_fs(t_fs, lam_cm1, tau_c_fs, T=T_PHYS):
    """Quadrature for Drude-Lorentz lineshape g(t), unconditionally stable at any tau_c."""
    t = t_fs * FS
    lam = lam_cm1 * CM1_TO_RADS
    gam = 1.0 / (tau_c_fs * FS)
    beta = HBAR / (KB * T)
    u = np.linspace(4.0, 40.0, 25000)
    w = np.exp(u)
    Jw = 2.0 * lam * w * gam / (w**2 + gam**2)
    x = 0.5 * beta * w
    coth_x = np.where(x < 1e-5, 1.0 / x + x / 3.0, 1.0 / np.tanh(np.minimum(x, 100.0)))
    re_g = (1.0 / np.pi) * np.trapezoid((Jw / w) * coth_x * (1.0 - np.cos(w * t)), u)
    im_g = (1.0 / np.pi) * np.trapezoid((Jw / w) * (np.sin(w * t) - w * t), u)
    return re_g + 1j * im_g


def g_drude_exact_fs(t_fs, lam_cm1, tau_c_fs, T=T_PHYS, n_mats=150):
    """Matsubara series for Drude-Lorentz g(t); falls back to quadrature for tau_c < 6 fs."""
    if tau_c_fs < 6.0:
        if np.ndim(t_fs) == 0:
            return g_drude_quad_fs(float(t_fs), lam_cm1, tau_c_fs, T)
        return np.array([g_drude_quad_fs(float(tf), lam_cm1, tau_c_fs, T) for tf in t_fs])
    t = np.asarray(t_fs, dtype=float) * FS
    lam = lam_cm1 * CM1_TO_RADS
    gam = 1.0 / (tau_c_fs * FS)
    beta = HBAR / (KB * T)
    x = 0.5 * beta * gam
    c0 = lam * gam * (1.0 / np.tan(x) - 1j)
    g0 = (c0 / gam**2) * (np.expm1(-gam * t) + gam * t)
    k = np.arange(1, n_mats + 1, dtype=float)
    nu = 2.0 * np.pi * k / beta
    ck = (4.0 * lam * gam / beta) * nu / (nu**2 - gam**2)
    if np.ndim(t) == 0:
        gk = np.sum((ck / nu**2) * (np.expm1(-nu * t) + nu * t))
    else:
        t_arr = t[..., None]
        gk = np.sum((ck / nu**2) * (np.expm1(-nu * t_arr) + nu * t_arr), axis=-1)
    return g0 + gk


def make_underdamped_mode_g(w0_cm1, S_hr, gv_cm1, T=T_PHYS):
    """Build quadrature lineshape evaluator g_vib(t_fs) for an underdamped Brownian oscillator."""
    w0 = w0_cm1 * CM1_TO_RADS
    gv = gv_cm1 * CM1_TO_RADS
    lam = S_hr * w0
    w_grid = np.unique(np.concatenate([
        np.linspace(1e-4 * w0, 0.5 * w0, 300),
        np.linspace(0.5 * w0, 1.5 * w0, 2500),
        np.linspace(1.5 * w0, 6.0 * w0, 600),
    ]))
    Jw = 2.0 * lam * (w0**2) * gv * w_grid / (((w_grid**2 - w0**2)**2) + (w_grid * gv)**2)
    x = HBAR * w_grid / (2.0 * KB * T)
    coth_x = np.where(x < 1e-5, 1.0 / x + x / 3.0, 1.0 / np.tanh(np.minimum(x, 100.0)))
    ker_r = (Jw / w_grid**2) * coth_x
    ker_i = Jw / w_grid**2

    def g_eval(t_fs):
        t = np.asarray(t_fs, dtype=float) * FS
        if np.ndim(t) == 0:
            re_g = (1.0 / np.pi) * np.trapezoid(ker_r * (1.0 - np.cos(w_grid * t)), w_grid)
            im_g = (1.0 / np.pi) * np.trapezoid(ker_i * (np.sin(w_grid * t) - w_grid * t), w_grid)
            return re_g + 1j * im_g
        wt = np.outer(t, w_grid)
        re_g = (1.0 / np.pi) * np.trapezoid(ker_r[None, :] * (1.0 - np.cos(wt)), w_grid, axis=1)
        im_g = (1.0 / np.pi) * np.trapezoid(ker_i[None, :] * (np.sin(wt) - wt), w_grid, axis=1)
        return re_g + 1j * im_g

    return g_eval


# Prebuilt intramolecular indole 1La vibrational mode evaluators (Jaiswal et al. 2022 + lumped proxy)
g_indole_1588_fs = make_underdamped_mode_g(1588.0, 0.50, 20.0)   # lam = 794.0 cm^-1 (Jaiswal 2022)
g_indole_750_fs = make_underdamped_mode_g(750.0, 0.23, 20.0)     # lam = 172.5 cm^-1 (Jaiswal 2022)
g_lumped_1000_fs = make_underdamped_mode_g(1000.0, 0.606, 25.0)  # lam = 606.0 cm^-1 (lumped proxy)


def pade_psd(N_pade):
    """Hu-Xu-Yan [N-1/N] Pade spectrum decomposition poles xi_j and weights eta_j."""
    if N_pade == 0:
        return np.array([]), np.array([])

    def sym_tridiag(b_vals):
        off = 1.0 / np.sqrt(b_vals[:-1] * b_vals[1:])
        return np.diag(off, 1) + np.diag(off, -1)

    b_Q = np.array([2 * m + 1 for m in range(1, 2 * N_pade + 1)], dtype=float)
    eigs_Q = np.linalg.eigvalsh(sym_tridiag(b_Q))
    xi = np.sort(2.0 / eigs_Q[eigs_Q > 1e-14])

    if N_pade > 1:
        b_P = np.array([2 * m + 1 for m in range(2, 2 * N_pade + 1)], dtype=float)
        eigs_P = np.linalg.eigvalsh(sym_tridiag(b_P))
        zeta = np.sort(2.0 / eigs_P[eigs_P > 1e-14])
    else:
        zeta = np.array([])

    eta = np.zeros(N_pade)
    pref = 0.5 * N_pade * (2 * N_pade + 3)
    for j in range(N_pade):
        num = np.prod(zeta**2 - xi[j]**2) if len(zeta) > 0 else 1.0
        den = np.prod([xi[k]**2 - xi[j]**2 for k in range(N_pade) if k != j]) if N_pade > 1 else 1.0
        eta[j] = pref * num / den
    return xi, eta


def build_heom_dimer_aniso(J_cm1, dE_cm1, lam_site_cm1, tau_c_fs, c12=0.0,
                           T=T_PHYS, L_bounds=(100, 5, 3, 2), N_pade=3):
    """
    Build normalized sparse Drude-bath-only HEOM Liouvillian (no intramolecular vibrational mode)
    for a symmetric 2-site dimer using the B_+ / B_- decoupling reduction:
    Q = sigma_z / 2, lam_eff = 2*(1-c12)*lam_site.
    Returns (L_csc, N_ado) in units of fs^-1.
    """
    lam_eff = 2.0 * (1.0 - c12) * lam_site_cm1
    lam = lam_eff * CM1_TO_RADS
    gam = 1.0 / (tau_c_fs * FS)
    beta = HBAR / (KB * T)
    x = 0.5 * beta * gam
    c_list = [lam * gam * (1.0 / np.tan(x) - 1j)]
    nu_list = [gam]
    xi, eta = pade_psd(N_pade)
    for j in range(N_pade):
        nu_j = xi[j] / beta
        c_j = (4.0 * lam * gam / beta) * eta[j] * nu_j / (nu_j**2 - gam**2)
        c_list.append(complex(c_j))
        nu_list.append(nu_j)
    delta_res = (2.0 * lam) / (beta * gam) - np.real(c_list[0]) / gam
    for j in range(N_pade):
        delta_res -= np.real(c_list[j + 1]) / nu_list[j + 1]

    c_fs = np.array(c_list, dtype=complex) * (FS**2)
    nu_fs = np.array(nu_list, dtype=float) * FS
    dres_fs = float(max(delta_res, 0.0)) * FS
    M = len(c_list)
    assert len(L_bounds) == M

    H_S = np.array([[0.5 * dE_cm1, J_cm1], [J_cm1, -0.5 * dE_cm1]], dtype=complex) * CM1_TO_RADS * FS
    Q = np.array([[0.5, 0.0], [0.0, -0.5]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    left_mul = lambda A: np.kron(A, I2)
    right_mul = lambda A: np.kron(I2, A.T)
    comm = lambda A: left_mul(A) - right_mul(A)

    L_S = -1j * comm(H_S)
    Q_comm = comm(Q)
    Q_left = left_mul(Q)
    Q_right = right_mul(Q)
    L_term = -dres_fs * (Q_comm @ Q_comm)

    indices = []

    def gen(pos, frac_used, cur):
        if pos == M:
            indices.append(cur)
            return
        max_n = int(np.floor((1.0 - frac_used + 1e-12) * L_bounds[pos]))
        for v in range(max_n + 1):
            gen(pos + 1, frac_used + v / L_bounds[pos], cur + (v,))

    gen(0, 0.0, ())
    idx_map = {n: i for i, n in enumerate(indices)}
    N_ado = len(indices)

    rows, cols, vals = [], [], []

    def add_block(bi, bj, mat4):
        r0, c0 = 4 * bi, 4 * bj
        for a in range(4):
            for b in range(4):
                v = mat4[a, b]
                if v != 0.0:
                    rows.append(r0 + a)
                    cols.append(c0 + b)
                    vals.append(v)

    abs_c = np.abs(c_fs)
    for bi, n in enumerate(indices):
        decay = float(np.dot(n, nu_fs))
        add_block(bi, bi, L_S + L_term - decay * np.eye(4, dtype=complex))
        for k in range(M):
            n_up = list(n)
            n_up[k] += 1
            tup = tuple(n_up)
            if tup in idx_map:
                add_block(bi, idx_map[tup], (-1j * np.sqrt((n[k] + 1) * abs_c[k])) * Q_comm)
            if n[k] > 0:
                n_dn = list(n)
                n_dn[k] -= 1
                bj = idx_map[tuple(n_dn)]
                pref = -1j * np.sqrt(n[k] / abs_c[k])
                add_block(bi, bj, pref * (c_fs[k] * Q_left - np.conj(c_fs[k]) * Q_right))

    return sparse.csc_matrix((vals, (rows, cols)), shape=(4 * N_ado, 4 * N_ado)), N_ado


def evolve_heom(L_mat, N_ado, op0, t_fs_arr):
    """Propagate initial 2x2 operator op0 with zero initial ADOs on uniform grid t_fs_arr."""
    y0 = np.zeros(4 * N_ado, dtype=complex)
    y0[:4] = op0.reshape(4)
    res = expm_multiply(L_mat, y0, start=t_fs_arr[0], stop=t_fs_arr[-1], num=len(t_fs_arr), endpoint=True)
    return res[:, :4].reshape(len(t_fs_arr), 2, 2)


def forster_rate_s(J_cm1, dE_cm1, lam_site_cm1, tau_c_fs, c12=0.0, T=T_PHYS, vib_modes=()):
    """
    KMS-consistent non-Markovian Generalized Forster (NIBA) transfer rate k_{1->2} in s^-1.
    vib_modes is a tuple of (w0_cm1, S_hr, gv_cm1) discrete intramolecular modes.
    """
    J = J_cm1 * CM1_TO_RADS
    dE = dE_cm1 * CM1_TO_RADS
    lam_site = lam_site_cm1 * CM1_TO_RADS
    t_fs = np.linspace(0.0, 250.0, 10001)
    t_s = t_fs * FS
    g_arr = g_drude_exact_fs(t_fs, lam_site_cm1, tau_c_fs, T=T, n_mats=300)
    expon = 1j * dE * t_s - 2.0 * (1.0 - c12) * (g_arr + 1j * lam_site * t_s)
    for w0_c, S_v, gv_c in vib_modes:
        w0 = w0_c * CM1_TO_RADS
        gv = gv_c * CM1_TO_RADS
        coth_v = 1.0 / np.tanh(HBAR * w0 / (2.0 * KB * T))
        gv_kms = S_v * (coth_v * (1.0 - np.cos(w0 * t_s) * np.exp(-0.5 * gv * t_s))
                        + 1j * np.sin(w0 * t_s) * np.exp(-0.5 * gv * t_s))
        expon = expon - 2.0 * gv_kms
    return 2.0 * (J**2) * float(np.real(np.trapezoid(np.exp(expon), t_s)))


def pol_factor(e4, e3, e2, e1, d, c, b, a):
    """Isotropic fourth-rank polarization average <(e4.d)(e3.c)(e2.b)(e1.a)> (Hochstrasser 2001)."""
    F = np.array([
        np.dot(e4, e3) * np.dot(e2, e1),
        np.dot(e4, e2) * np.dot(e3, e1),
        np.dot(e4, e1) * np.dot(e3, e2),
    ])
    G = np.array([
        np.dot(d, c) * np.dot(b, a),
        np.dot(d, b) * np.dot(c, a),
        np.dot(d, a) * np.dot(c, b),
    ])
    M = np.array([[4.0, -1.0, -1.0], [-1.0, 4.0, -1.0], [-1.0, -1.0, 4.0]])
    return float(F @ M @ G) / 30.0


def cumulant_phi(K_int, B_int, t1, Tw, t3, g_func):
    """Second-order Mukamel cumulant phase Phi(t1, Tw, t3) for piecewise-constant ket/bra bath vectors."""
    edges = [0.0, t1, t1 + Tw, t1 + Tw + t3]
    g_s = lambda dt: g_func(dt) if dt >= 0.0 else np.conj(g_func(-dt))
    rect = lambda a, b, c, d: -(g_s(b - d) - g_s(b - c) - g_s(a - d) + g_s(a - c))
    Phi = 0.0 + 0.0j
    for m in range(2):
        k = [K_int[i][m] for i in range(3)]
        b = [B_int[i][m] for i in range(3)]
        for i in range(3):
            if k[i] != 0.0:
                Phi += (k[i]**2) * g_s(edges[i + 1] - edges[i])
            for j in range(i):
                if k[i] != 0.0 and k[j] != 0.0:
                    Phi += k[i] * k[j] * rect(edges[i], edges[i + 1], edges[j], edges[j + 1])
            if b[i] != 0.0:
                Phi += (b[i]**2) * np.conj(g_s(edges[i + 1] - edges[i]))
            for j in range(i):
                if b[i] != 0.0 and b[j] != 0.0:
                    Phi += b[i] * b[j] * np.conj(rect(edges[i], edges[i + 1], edges[j], edges[j + 1]))
            for j in range(3):
                if b[i] != 0.0 and k[j] != 0.0:
                    Phi -= b[i] * k[j] * rect(edges[i], edges[i + 1], edges[j], edges[j + 1])
    return Phi


def main():
    t_start = time.time()
    print("=" * 94)
    print("VERIFICATION OF PC-000314 (ISSUE #11541 ROUND 2): COHERENT TRANSPORT BOUNDS IN MICROTUBULES")
    print(f"T = {T_PHYS:.1f} K | k_B T = {KBT_CM1:.2f} cm^-1 | k_B T / h = {KB*T_PHYS/H/1e12:.3f} THz")
    print("=" * 94)

    # =========================================================================
    # SECTION 1: Kramers-Kronig / Onsager-Pekar Bound on Dynamic Dipolar Solvation
    # =========================================================================
    print("\n[SECTION 1] KRAMERS-KRONIG / ONSAGER-PEKAR BOUND ON DYNAMIC DIPOLAR SOLVATION")
    eps_inf = 1.333**2  # 1.7769 (water optical dielectric constant)
    eps_bulk = 78.4     # standard bulk water static dielectric constant
    eps_wang_bulk = 74.0  # Wang et al. (2025) h > 4 nm bulk-like value cited in Echternach (2026)
    eps_wang = 1030.0   # Wang et al. (2025) Nature 646, 606-610 (1.5 nm hBN, 0.1 kHz - 1.1 GHz)

    d_ons_bulk = onsager_factor(eps_bulk) - onsager_factor(eps_inf)
    d_ons_wbulk = onsager_factor(eps_wang_bulk) - onsager_factor(eps_inf)
    d_ons_wang = onsager_factor(eps_wang) - onsager_factor(eps_inf)
    d_ons_cond = 1.0 - onsager_factor(eps_inf)
    d_pek_bulk = 1.0 / eps_inf - 1.0 / eps_bulk
    d_pek_wbulk = 1.0 / eps_inf - 1.0 / eps_wang_bulk
    d_pek_wang = 1.0 / eps_inf - 1.0 / eps_wang
    assert d_ons_wang > d_ons_bulk > d_ons_wbulk
    assert d_pek_wang > d_pek_bulk > d_pek_wbulk
    print(f"  Onsager factor [f_Ons(e0)-f_Ons(e_inf)]: bulk(78.4)={d_ons_bulk:.5f} / Wang>4nm(74)={d_ons_wbulk:.5f} -> Wang(1030)={d_ons_wang:.5f} (+{(d_ons_wang/d_ons_bulk-1)*100:.2f}% / +{(d_ons_wang/d_ons_wbulk-1)*100:.2f}%)")
    print(f"  Conducting-cavity ceiling [1-f_Ons(e_inf)]: {d_ons_cond:.5f} (+{(d_ons_cond/d_ons_bulk-1)*100:.2f}% vs 78.4 / +{(d_ons_cond/d_ons_wbulk-1)*100:.2f}% vs 74)")
    print(f"  Born-Pekar factor [1/e_inf - 1/e0]:      bulk(78.4)={d_pek_bulk:.5f} / Wang>4nm(74)={d_pek_wbulk:.5f} -> Wang(1030)={d_pek_wang:.5f} (+{(d_pek_wang/d_pek_bulk-1)*100:.2f}% / +{(d_pek_wang/d_pek_wbulk-1)*100:.2f}%)")
    ratio_echt_static = (eps_wang / eps_wang_bulk)**2
    print(f"  Echternach (2026, Sec 4.1.1) static-Coulomb ratio (1030/74)^2 = {ratio_echt_static:.1f} -> tau_static ~ {1e-13*ratio_echt_static*1e12:.1f} ps")

    # Numerical Kramers-Kronig verification for Debye + conductive loss (Delta_mu = 5.5 D, a = 3.5 A)
    pref_cm1 = (5.5 * DEBYE)**2 / (4.0 * np.pi * EPS0 * (3.5e-10)**3) * J_TO_CM1

    def eval_debye_cond(eps_0, tau_D_s, sigma_Sm):
        u = np.linspace(4.0, 38.0, 30000)
        w = np.exp(u)
        eps_w = eps_inf + (eps_0 - eps_inf) / (1.0 - 1j * w * tau_D_s)
        if sigma_Sm > 0.0:
            eps_w = eps_w + 1j * sigma_Sm / (EPS0 * w)
        chi_R = 2.0 * (eps_w - 1.0) / (2.0 * eps_w + 1.0)
        Jw_cm1 = pref_cm1 * np.imag(chi_R)
        Jw_rads = Jw_cm1 * CM1_TO_RADS
        lam_num = (1.0 / np.pi) * np.trapezoid(Jw_cm1, u)
        f0 = 1.0 if sigma_Sm > 0.0 else onsager_factor(eps_0)
        lam_kk = 0.5 * pref_cm1 * (f0 - onsager_factor(eps_inf))
        x = HBAR * w / (2.0 * KB * T_PHYS)
        coth_x = np.where(x < 1e-5, 1.0 / x + x / 3.0, 1.0 / np.tanh(np.minimum(x, 100.0)))
        reg = lambda t_fs: (1.0 / np.pi) * np.trapezoid((Jw_rads / w) * coth_x * (1.0 - np.cos(w * t_fs * FS)), u)
        t_fid = optimize.brentq(lambda t: 2.0 * reg(t) - 1.0, 1e-3, 1e4)
        t_h = optimize.brentq(lambda t: 2.0 * (4.0 * reg(t) - reg(2.0 * t)) - 1.0, 1e-3, 1e4)
        tau_E_fs = ((2.0 * eps_inf + 1.0) / (2.0 * eps_0 + 1.0)) * tau_D_s / FS
        return lam_num, lam_kk, tau_E_fs, t_fid, 2.0 * t_h

    s1_results = {}
    for key, label, e0, tauD, sig in [
        ("bulk",   "Bulk water (eps=78.4, tau_D=8.3 ps, sig=0)",             78.4,    8.3 * PS, 0.0),
        ("w_slow", "Wang2025 conf. slow (eps=1030, tau_D=145 ps, sig=0)",   1030.0,  145.0 * PS, 0.0),
        ("w_cond", "Wang2025 conf. slow+cond (eps=1030, 145 ps, 3 S/m)",    1030.0,  145.0 * PS, 3.0),
        ("w_fast", "Wang2025 conf. fast (eps=1030, tau_D=8.3 ps, 3 S/m)",   1030.0,    8.3 * PS, 3.0),
        ("w_1ns",  "Wang2025 conf. ultra-slow (eps=1030, 1 ns, 3 S/m)",     1030.0, 1000.0 * PS, 3.0),
    ]:
        ln, lkk, tE, tf, te = eval_debye_cond(e0, tauD, sig)
        assert abs(ln - lkk) / lkk < 2e-3, f"Kramers-Kronig mismatch for {key}: {ln} vs {lkk}"
        s1_results[key] = (ln, lkk, tE, tf, te)
        print(f"  {label:54s} | lam={ln:6.1f} (KK {lkk:6.1f}) cm^-1 | tau_E={tE:6.1f} fs | tau_FID={tf:5.2f} fs | tau_echo={te:5.2f} fs")

    assert s1_results["w_cond"][0] > s1_results["bulk"][0]
    assert s1_results["w_cond"][3] < s1_results["bulk"][3]
    assert s1_results["w_fast"][4] < s1_results["bulk"][4] / 2.5
    assert s1_results["w_1ns"][4] < 85.0

    # Monotonic eps_0 sweep at tau_D = 145 ps (testing Kubo crossover up to eps_0 = 50,000)
    print("  Onsager-Debye eps_0 sweep at tau_D=145 ps (verifying tau_echo ~ (tau_D/eps_0)^(1/3) decrease):")
    prev_echo = np.inf
    for e0 in [20.0, 78.4, 300.0, 1030.0, 5000.0, 50000.0]:
        lam_s = 0.5 * pref_cm1 * (onsager_factor(e0) - onsager_factor(eps_inf))
        tau_E = ((2.0 * eps_inf + 1.0) / (2.0 * e0 + 1.0)) * 145000.0
        tf = optimize.brentq(lambda t: 2.0 * np.real(g_drude_exact_fs(t, lam_s, tau_E)) - 1.0, 1e-3, 1e4)
        th = optimize.brentq(lambda t: 2.0 * (4.0 * np.real(g_drude_exact_fs(t, lam_s, tau_E)) - np.real(g_drude_exact_fs(2.0 * t, lam_s, tau_E))) - 1.0, 1e-3, 1e4)
        assert 2.0 * th < prev_echo
        prev_echo = 2.0 * th
        print(f"    eps_0={e0:7.1f} | lam={lam_s:6.1f} cm^-1 | tau_E={tau_E:8.2f} fs | tau_FID={tf:5.2f} fs | tau_echo={2*th:6.2f} fs")

    # =========================================================================
    # SECTION 2: QED / Strickler-Berg Audit & Separate Cumulant (J=0) Bounds
    # =========================================================================
    print("\n[SECTION 2] QED / STRICKLER-BERG COUPLING AUDIT & CUMULANT (J=0) COHERENCE BOUNDS")
    w_280 = 2.0 * np.pi * C / 280e-9

    def tau_rad_and_gamma(mu_D, lam_nm=280.0, n_med=1.0, lorentz=False):
        w = 2.0 * np.pi * C / (lam_nm * 1e-9)
        fl = (n_med**2 + 2.0) / 3.0 if lorentz else 1.0
        A = (1.0 / (4.0 * np.pi * EPS0)) * (4.0 * w**3 * (mu_D * DEBYE)**2) / (3.0 * HBAR * C**3) * n_med * (fl**2)
        return 1e9 / A, (HBAR * A) * J_TO_CM1

    tr_6D, gam_6D = tau_rad_and_gamma(6.0, 280.0, 1.0, False)
    f_6D = (2.0 * M_E * w_280 * (6.0 * DEBYE)**2) / (3.0 * HBAR * E_CHARGE**2)
    assert abs(gam_6D - 0.00273) < 1e-5
    assert abs(tr_6D - 1.944) < 0.01
    print(f"  Babcock/Celardo 6.0 D vacuum check: gamma={gam_6D:.5f} cm^-1, tau_rad={tr_6D:.3f} ns, f_osc={f_6D:.4f}")

    for f_osc in [0.10, 0.15, 0.20]:
        mu_D = np.sqrt(3.0 * HBAR * E_CHARGE**2 * f_osc / (2.0 * M_E * w_280)) / DEBYE
        tr_wat_b, _ = tau_rad_and_gamma(mu_D, 350.0, 1.333, False)
        tr_wat_l, _ = tau_rad_and_gamma(mu_D, 350.0, 1.333, True)
        print(f"  Absorption f={f_osc:.2f} -> mu_tr={mu_D:.2f} D | tau_rad(H2O,350nm,bare/Lor)={tr_wat_b:5.2f}/{tr_wat_l:5.2f} ns | J/J_6D(vac/prot)={(mu_D/6)**2:.3f}/{(mu_D/6)**2/1.45**2:.3f}")

    mu_exp_20 = optimize.brentq(lambda m: tau_rad_and_gamma(m, 350.0, 1.333, False)[0] - 20.0, 0.5, 10.0)
    mu_exp_23 = optimize.brentq(lambda m: tau_rad_and_gamma(m, 350.0, 1.333, False)[0] - 23.0, 0.5, 10.0)
    mu_exp_23_lor = optimize.brentq(lambda m: tau_rad_and_gamma(m, 350.0, 1.333, True)[0] - 23.0, 0.5, 10.0)
    print(f"  Exp. aqueous Trp tau_rad=20-23 ns -> mu_tr={mu_exp_23:.2f}-{mu_exp_20:.2f} D (bare n=1.333), down to {mu_exp_23_lor:.2f} D (Lorentz)")

    # Tubulin & intact MT experimental Stokes shifts -> environmental & total reorganization bounds
    nu_abs = 1e7 / 280.0
    nu_nonpol_lo, nu_nonpol_hi = 1e7 / 310.0, 1e7 / 308.0
    nu_tub_lo, nu_tub_hi = 1e7 / 335.0, 1e7 / 330.0
    nu_bab_mt = 1e7 / 327.0  # Babcock et al. (2024) 280-nm-excited MT & TuD emission peak (~327 nm)
    lam_env_lo = 0.5 * (nu_nonpol_lo - nu_tub_hi)    # 977.5 cm^-1
    lam_env_hi = 0.5 * (nu_nonpol_hi - nu_tub_lo)    # 1308.4 cm^-1
    lam_env_bab = 0.5 * (nu_nonpol_lo - nu_bab_mt)   # 838.5 cm^-1
    ss_tot_bab = nu_abs - nu_bab_mt                  # 5133.2 cm^-1
    ss_tot_lo, ss_tot_hi = nu_abs - nu_tub_hi, nu_abs - nu_tub_lo  # 5411.3 - 5863.5 cm^-1
    assert 970.0 < lam_env_lo < 985.0 and 1300.0 < lam_env_hi < 1315.0
    print(f"  Tubulin Stokes shift (308-310 nm nonpolar -> 330-335 nm Trp-sel.): lam_env in [{lam_env_lo:.1f}, {lam_env_hi:.1f}] cm^-1 (Babcock 327 nm -> >= {lam_env_bab:.1f} cm^-1)")
    print(f"  Total abs-em Stokes shift (280 nm -> 327 / 330-335 nm): {ss_tot_bab:.1f} / [{ss_tot_lo:.1f}, {ss_tot_hi:.1f}] cm^-1")

    # Point-dipole geometric ceilings at published 1JFF / 3JAK Trp-Trp distances (|kappa| <= 2)
    j_ceil_153 = 5034.11 * 36.0 * 2.0 / (15.30**3)
    j_ceil_136 = 5034.11 * 36.0 * 2.0 / (13.60**3)
    print(f"  1JFF/3JAK dipole ceilings (6D, vac, |kappa|=2): aW407-bW346 (15.30 A) <= {j_ceil_153:.2f} cm^-1; inter (13.60 A) <= {j_ceil_136:.2f} cm^-1")

    # Separate 2nd-order cumulant FID & echo bounds (J=0, multi-component hydration bath; FIRST 1/e crossing)
    print("  Separate 2nd-order cumulant FID & echo bounds (J=0, multi-component protein-Trp bath, T=310 K; FIRST 1/e crossing):")
    ts_scan = np.linspace(0.05, 80.0, 1600)   # 0.05 fs step in t -> 0.10 fs step in 2t
    g_ind_t = np.real(g_indole_1588_fs(ts_scan))
    g_ind_2t = np.real(g_indole_1588_fs(2.0 * ts_scan))

    baths_zhong = [
        ("Exposed Trp (lam=1300 cm^-1)",       [(585.0, 20.0), (455.0, 160.0), (260.0, 1000.0)]),
        ("Tubulin mid (lam=1000 cm^-1)",       [(250.0, 30.0), (350.0, 300.0), (400.0, 5000.0)]),
        ("Buried conserv. (lam=850 cm^-1)",    [(127.5, 30.0), (212.5, 500.0), (510.0, 10000.0)]),
        ("Extreme sheltered (lam=500 cm^-1)",  [(75.0,  30.0), (125.0, 500.0), (300.0, 10000.0)]),
    ]
    fid_nv_phys, fid_v_phys, echo_v_first_phys = [], [], []
    for name, comps in baths_zhong:
        reg_nv = lambda t: sum(np.real(g_drude_exact_fs(t, l, tc)) for l, tc in comps)
        reg_v = lambda t: reg_nv(t) + np.real(g_indole_1588_fs(t))
        t_fid_nv = first_crossing_brentq(lambda t: 2.0 * reg_nv(t), np.linspace(0.1, 30.0, 300), target=1.0)
        t_fid_v = first_crossing_brentq(lambda t: 2.0 * reg_v(t), np.linspace(0.1, 20.0, 200), target=1.0)
        th_nv = first_crossing_brentq(lambda t: 2.0 * (4.0 * reg_nv(t) - reg_nv(2.0 * t)), np.linspace(0.2, 60.0, 300), target=1.0)
        g_e_t = sum(np.real(g_drude_exact_fs(ts_scan, l, tc)) for l, tc in comps)
        g_e_2t = sum(np.real(g_drude_exact_fs(2.0 * ts_scan, l, tc)) for l, tc in comps)
        echo_v_exp = 2.0 * (4.0 * (g_e_t + g_ind_t) - (g_e_2t + g_ind_2t))
        idx_first = int(np.where(echo_v_exp >= 1.0)[0][0])
        th_v_first = optimize.brentq(
            lambda t: 2.0 * (4.0 * reg_v(t) - reg_v(2.0 * t)) - 1.0,
            float(ts_scan[idx_first - 1]),
            float(ts_scan[idx_first]),
        )
        t_echo_v_first = 2.0 * th_v_first
        mask_rev = (2.0 * ts_scan >= 30.0) & (2.0 * ts_scan <= 55.0)
        rev_idx = int(np.where(mask_rev)[0][np.argmin(echo_v_exp[mask_rev])])
        rev_t = 2.0 * float(ts_scan[rev_idx])
        rev_amp = float(np.exp(-echo_v_exp[rev_idx]))
        last_below = np.where(echo_v_exp <= 1.0)[0]
        t_last = 2.0 * float(ts_scan[last_below[-1]])
        rev_note = f"revival pk={rev_amp:.3f} at {rev_t:.1f} fs" + (f" (>1/e, last {t_last:.1f} fs)" if rev_amp > np.exp(-1) else " (<1/e)")
        print(f"    {name:35s}: tau_FID={t_fid_nv:5.2f} fs (w/1588: {t_fid_v:4.2f} fs) | tau_echo={2*th_nv:5.1f} fs (w/1588 first: {t_echo_v_first:4.2f} fs; {rev_note})")
        if "lam=500" not in name:
            fid_nv_phys.append(t_fid_nv)
            fid_v_phys.append(t_fid_v)
            echo_v_first_phys.append(t_echo_v_first)
            assert t_fid_nv < 9.0 and t_fid_v < 4.5 and 2.0 * th_nv < 50.0
            assert 8.0 < t_echo_v_first < 8.5, f"Expected first echo crossing in (8.0, 8.5) fs, got {t_echo_v_first}"
        else:
            assert 8.0 < t_echo_v_first < 8.6

    assert 8.0 < min(echo_v_first_phys) < 8.15 and 8.4 < max(echo_v_first_phys) < 8.5
    print(f"  Cumulant FID ranges (lam_env in [850, 1300]): solvent-only [{min(fid_nv_phys):.2f}, {max(fid_nv_phys):.2f}] fs | w/1588 mode [{min(fid_v_phys):.2f}, {max(fid_v_phys):.2f}] fs")
    print(f"  Cumulant echo range w/1588 (first 1/e crossing): [{min(echo_v_first_phys):.2f}, {max(echo_v_first_phys):.2f}] fs")

    # Sensitivity check: adding Jaiswal (2022) 750 cm^-1 mode or lumped 606 cm^-1 mode strictly shortens coherence
    print("  Intramolecular mode sensitivity on cumulant FID & first-crossing echo (1588-only is conservative):")
    g_750_t = np.real(g_indole_750_fs(ts_scan))
    g_750_2t = np.real(g_indole_750_fs(2.0 * ts_scan))
    g_1000_t = np.real(g_lumped_1000_fs(ts_scan))
    g_1000_2t = np.real(g_lumped_1000_fs(2.0 * ts_scan))
    for name, comps in baths_zhong[1:3]:  # Tubulin mid (1000) & Buried conserv. (850)
        ge_t = sum(np.real(g_drude_exact_fs(ts_scan, l, tc)) for l, tc in comps)
        ge_2t = sum(np.real(g_drude_exact_fs(2.0 * ts_scan, l, tc)) for l, tc in comps)
        prev_tf, prev_te = np.inf, np.inf
        for mtag, gvt, gv2t in [
            ("Model A: 1588 only (lam_in=794)",       g_ind_t, g_ind_2t),
            ("Model B: 1588+750 (lam_in=966.5)",      g_ind_t + g_750_t, g_ind_2t + g_750_2t),
            ("Model C: 1588+1000[606] (lam_in=1400)", g_ind_t + g_1000_t, g_ind_2t + g_1000_2t),
        ]:
            tf_m = first_crossing_below_linear(np.exp(-2.0 * (ge_t + gvt)), ts_scan, np.exp(-1))
            te_m = 2.0 * first_crossing_below_linear(np.exp(-2.0 * (4.0 * (ge_t + gvt) - (ge_2t + gv2t))), ts_scan, np.exp(-1))
            assert tf_m < prev_tf and te_m < prev_te, "Additional vib modes must strictly shorten coherence"
            prev_tf, prev_te = tf_m, te_m
            print(f"    {name:32s} | {mtag:38s} | tau_FID={tf_m:4.2f} fs | tau_echo(1st)={te_m:4.2f} fs")

    # =========================================================================
    # SECTION 3: Converged Drude-Only Pade HEOM vs Forster, Phase Boundary, & Kalra Audit
    # =========================================================================
    print("\n[SECTION 3] CONVERGED DRUDE-ONLY PADE HEOM, PHASE BOUNDARY, & TRANSPARENT KALRA AUDIT")

    # 3.1 Pade PSD accuracy check
    xi3, eta3 = pade_psd(3)
    xs = np.linspace(0.05, 10.0, 200)
    coth_ex = 1.0 / np.tanh(0.5 * xs)
    coth_p3 = 2.0 / xs + np.sum(4.0 * eta3[:, None] * xs[None, :] / (xs[None, :]**2 + xi3[:, None]**2), axis=0)
    pade_err = float(np.max(np.abs(coth_p3 - coth_ex) / coth_ex))
    assert pade_err < 2e-4
    print(f"  Pade [2/3] accuracy on coth(x/2) over [0.05, 10]: max rel err = {pade_err:.3e}")

    # 3.2 Drude HEOM J=0 pure-dephasing check vs analytical cumulant
    Lm0, Na0 = build_heom_dimer_aniso(0.0, 0.0, 1000.0, 160.0, L_bounds=(100, 5, 3, 2), N_pade=3)
    t_chk = np.linspace(0.0, 50.0, 101)
    rhos0 = evolve_heom(Lm0, Na0, np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex), t_chk)
    err_j0 = float(np.max(np.abs(2.0 * np.abs(rhos0[:, 0, 1]) - np.exp(-2.0 * np.real(g_drude_exact_fs(t_chk, 1000.0, 160.0))))))
    tr_err0 = float(np.max(np.abs(np.trace(rhos0, axis1=1, axis2=2) - 1.0)))
    assert err_j0 < 2e-4 and tr_err0 < 1e-13
    print(f"  Drude HEOM J=0 vs analytical cumulant (N_ado={Na0}): max err = {err_j0:.3e}, trace err = {tr_err0:.2e}")

    # 3.3 Drude HEOM tier and Pade convergence at J = 62.82 cm^-1, lam = 1000 cm^-1, tau_c = 160 fs
    t_c = np.linspace(0.0, 400.0, 201)
    rho1 = np.array([[1.0, 0.0], [0.0, 0.0]], dtype=complex)
    Lm_a, Na_a = build_heom_dimer_aniso(62.82, 0.0, 1000.0, 160.0, L_bounds=(80, 4, 2, 2), N_pade=3)
    Lm_b, Na_b = build_heom_dimer_aniso(62.82, 0.0, 1000.0, 160.0, L_bounds=(100, 5, 3, 2), N_pade=3)
    Lm_c, Na_c = build_heom_dimer_aniso(62.82, 0.0, 1000.0, 160.0, L_bounds=(100, 5, 3, 2, 2), N_pade=4)
    Pa = np.real(evolve_heom(Lm_a, Na_a, rho1, t_c)[:, 0, 0])
    rhos_b = evolve_heom(Lm_b, Na_b, rho1, t_c)
    Pb = np.real(rhos_b[:, 0, 0])
    Pc = np.real(evolve_heom(Lm_c, Na_c, rho1, t_c)[:, 0, 0])
    tier_diff = float(np.max(np.abs(Pb - Pa)))
    pade_diff = float(np.max(np.abs(Pc - Pb)))
    min_eig_b = float(np.min(np.linalg.eigvalsh(rhos_b)))
    assert tier_diff < 5e-4 and pade_diff < 5e-4 and min_eig_b >= -1e-12
    print(f"  Drude HEOM convergence (J=62.82, lam=1000, tc=160): tier diff={tier_diff:.2e}, Pade3-vs-4 diff={pade_diff:.2e}, min_eig={min_eig_b:.2e}")

    # 3.4 Forster detailed balance check (pure Drude, damped-cosine +1588, and full Brownian +1588)
    vib_1588 = ((1588.0, 0.50, 20.0),)
    kf_pos = forster_rate_s(62.82, +KBT_CM1, 1000.0, 160.0)
    kf_neg = forster_rate_s(62.82, -KBT_CM1, 1000.0, 160.0)
    db_ratio = kf_pos / kf_neg
    kf_v_pos = forster_rate_s(62.82, +KBT_CM1, 1000.0, 160.0, vib_modes=vib_1588)
    kf_v_neg = forster_rate_s(62.82, -KBT_CM1, 1000.0, 160.0, vib_modes=vib_1588)
    db_v_ratio = kf_v_pos / kf_v_neg
    t_fb = np.linspace(0.0, 250.0, 5001)
    t_fb_s = t_fb * FS
    gd_fb = g_drude_exact_fs(t_fb, 1000.0, 160.0, T=T_PHYS, n_mats=300)
    gv_fb = g_indole_1588_fs(t_fb)
    lam_d_r = 1000.0 * CM1_TO_RADS
    lam_v_r = 0.50 * 1588.0 * CM1_TO_RADS
    kf_fb_pos = 2.0 * (62.82 * CM1_TO_RADS)**2 * float(np.real(np.trapezoid(
        np.exp(1j * KBT_CM1 * CM1_TO_RADS * t_fb_s - 2.0 * (gd_fb + 1j * lam_d_r * t_fb_s) - 2.0 * (gv_fb + 1j * lam_v_r * t_fb_s)), t_fb_s)))
    kf_fb_neg = 2.0 * (62.82 * CM1_TO_RADS)**2 * float(np.real(np.trapezoid(
        np.exp(-1j * KBT_CM1 * CM1_TO_RADS * t_fb_s - 2.0 * (gd_fb + 1j * lam_d_r * t_fb_s) - 2.0 * (gv_fb + 1j * lam_v_r * t_fb_s)), t_fb_s)))
    db_fb_ratio = kf_fb_pos / kf_fb_neg
    assert abs(db_ratio - np.e) / np.e < 5e-4
    assert abs(db_v_ratio - np.e) / np.e < 1e-2
    assert abs(db_fb_ratio - np.e) / np.e < 5e-4
    print(f"  Forster detailed balance check (dE = k_B T): Drude={db_ratio:.6f}, Drude+1588(damped-cos)={db_v_ratio:.6f}, Drude+1588(full-BO)={db_fb_ratio:.6f} (exact e={np.e:.6f})")

    # 3.5 Converged Drude-bath-only HEOM (NO vibrational mode) across physiological parameter box
    print("  Converged Drude-bath-only Pade [2/3] HEOM (NO vibrational mode) across physiological parameter box (T=310 K):")
    t_box = np.linspace(0.0, 500.0, 501)
    t_long = np.linspace(0.0, 2000.0, 501)
    rho_p = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex)
    heom_tau_uncorr = []
    heom_tau_c08 = None
    for label, Jc, dEc, lamc, tc, c12, Lb in [
        ("SB screened  (J=10,   lam=1000, tc=160)", 10.0,   0.0, 1000.0, 160.0, 0.0, (100, 5, 3, 2)),
        ("SB vacuum    (J=20,   lam=1000, tc=160)", 20.0,   0.0, 1000.0, 160.0, 0.0, (100, 5, 3, 2)),
        ("Patwa 6D     (J=62.8, lam=1000, tc=160)", 62.82,  0.0, 1000.0, 160.0, 0.0, (100, 5, 3, 2)),
        ("Patwa 6D     (J=62.8, lam=850,  tc=160)", 62.82,  0.0,  850.0, 160.0, 0.0, (95,  5, 3, 2)),
        ("Patwa 6D     (J=62.8, lam=1000, tc=30) ", 62.82,  0.0, 1000.0,  30.0, 0.0, (60,  5, 3, 2)),
        ("Patwa 6D det (J=62.8, dE=388, lam=1000)", 62.82,388.0, 1000.0, 160.0, 0.0, (100, 5, 3, 2)),
        ("Corr c=0.8   (J=62.8, lam=1000, tc=160)", 62.82,  0.0, 1000.0, 160.0, 0.8, (55,  4, 2, 2)),
        ("Extreme ceil (J=101.2,lam=1000, tc=160)",101.2,   0.0, 1000.0, 160.0, 0.0, (100, 5, 3, 2)),
        ("Craddock FMO (J=60,   lam=35,   tc=50) ", 60.0,   0.0,   35.0,  50.0, 0.0, (20,  3, 2, 1)),
    ]:
        Lm, Na = build_heom_dimer_aniso(Jc, dEc, lamc, tc, c12=c12, L_bounds=Lb, N_pade=3)
        rhos_1 = evolve_heom(Lm, Na, rho1, t_box)
        rhos_p = evolve_heom(Lm, Na, rho_p, t_box)
        P1 = np.real(rhos_1[:, 0, 0])
        Cl1_loc_max = float(np.max(2.0 * np.abs(rhos_1[:, 0, 1])))
        Cl1_sup = 2.0 * np.abs(rhos_p[:, 0, 1])
        tau_sup = first_crossing_below_linear(Cl1_sup, t_box, np.exp(-1))
        k12 = forster_rate_s(Jc, dEc, lamc, tc, c12=c12)
        k21 = forster_rate_s(Jc, -dEc, lamc, tc, c12=c12)
        ktot = k12 + k21
        P1_eq = k21 / ktot
        overshoot = max(0.0, float(P1_eq - np.min(P1)))
        k_ratio_str = "   -  "
        if dEc == 0.0 and tc == 160.0 and c12 == 0.0 and lamc == 1000.0:
            P1_l = np.real(evolve_heom(Lm, Na, rho1, t_long)[:, 0, 0])
            mask = (t_long >= 1000.0) & (t_long <= 1950.0) & (np.abs(P1_l - 0.5) > 1e-6)
            slope, _ = np.polyfit(t_long[mask] * FS, np.log(np.abs(P1_l[mask] - 0.5)), 1)
            kr = -slope / ktot
            k_ratio_str = f"{kr:6.3f}"
            if Jc <= 10.0:
                assert abs(kr - 1.0) < 0.08
            if Jc >= 62.0:
                assert kr < 0.70
        T_hop = 1.0 / (4.0 * C * 100.0 * Jc * FS)
        if "Craddock" not in label:
            assert overshoot == 0.0
            assert tau_sup <= 20.0
            if c12 == 0.0:
                heom_tau_uncorr.append(tau_sup)
            else:
                heom_tau_c08 = tau_sup
        else:
            assert overshoot > 0.03
        print(f"    {label:40s} | Thop={T_hop:5.1f}fs | tau_sup={tau_sup:5.2f}fs | ov={overshoot:.4f} | maxCl1={Cl1_loc_max:.3f} | kF={k12/1e12:6.4f}/ps | kH/kF={k_ratio_str}")

    assert 7.30 < min(heom_tau_uncorr) < 7.40 and 8.58 < max(heom_tau_uncorr) < 8.68
    assert 18.15 < heom_tau_c08 < 18.30
    print(f"  Summary: Drude-only HEOM tau_sup = [{min(heom_tau_uncorr):.2f}, {max(heom_tau_uncorr):.2f}] fs (c12=0), {heom_tau_c08:.2f} fs (c12=0.8); separate cumulant FID w/1588 = [{min(fid_v_phys):.2f}, {max(fid_v_phys):.2f}] fs")

    # 3.6 Converged Drude HEOM coherent-oscillation threshold lambda_crit(J, tau_c)
    print("  Converged Drude HEOM coherent-oscillation phase boundary lambda_crit(J, tau_c) [dE=0, T=310 K, t_max=max(600, 8*T_hop)]:")
    for tc_ph in [30.0, 160.0, 1000.0]:
        row_parts = []
        for Jc in [10.0, 20.0, 62.82, 101.2]:
            T_hop_j = 1.0 / (4.0 * C * 100.0 * Jc * FS)
            t_ph = np.linspace(0.0, max(600.0, 8.0 * T_hop_j), 601)
            lo, hi = 0.2, 400.0
            for _ in range(14):
                mid = 0.5 * (lo + hi)
                L0 = max(25, min(90, int(2.2 * np.sqrt(2.0 * KBT_CM1 * 2.0 * mid) / (5308.8 / tc_ph)) + 15))
                Lm, Na = build_heom_dimer_aniso(Jc, 0.0, mid, tc_ph, L_bounds=(L0, 4, 2, 1), N_pade=3)
                P1 = np.real(evolve_heom(Lm, Na, rho1, t_ph)[:, 0, 0])
                if float(np.min(P1)) < 0.5 - 1e-4:
                    lo = mid
                else:
                    hi = mid
            lcrit = 0.5 * (lo + hi)
            assert lcrit < 140.0
            row_parts.append(f"J={Jc:5.1f}: {lcrit:5.2f} cm^-1 ({lam_env_lo/lcrit:5.1f}x)")
        print(f"    tau_c={tc_ph:4.0f} fs | " + " | ".join(row_parts))

    # 3.7 Kalra (2023) incoherent Forster diffusion comparison: 3 vibrational models
    print("  Kalra (2023) incoherent Forster diffusion audit (a = 1.53 nm, tau_F = 2.5 ns; 3 vibrational models):")
    J_kalra_avg = 5034.11 * (2.07**2) * np.sqrt(2.0 / 3.0) / ((1.4**2) * (15.30**3))
    print(f"    Reference: Kalra et al. (2023) Trp-Trp dipole (mu=2.07 D, n=1.4, r=15.30 A, kappa=sqrt(2/3)) -> J = {J_kalra_avg:.2f} cm^-1")

    kalra_models = [
        ("Model A: 1588 only (no extra mode; lam_intra=794 cm^-1)",
         ((1588.0, 0.50, 20.0),)),
        ("Model B: 1588+750 (Jaiswal 2022 2-mode; lam_intra=966.5 cm^-1)",
         ((1588.0, 0.50, 20.0), (750.0, 0.23, 20.0))),
        ("Model C: 1588+1000[606] (lumped full-Stokes proxy; lam_intra=1400 cm^-1)",
         ((1588.0, 0.50, 20.0), (1000.0, 0.606, 25.0))),
    ]

    for mlabel, vmodes in kalra_models:
        lam_intra = sum(w * s for w, s, _ in vmodes)
        print(f"    --- {mlabel} ---")
        for label, Jc, dEc, lam_e in [
            ("Kalra dipole (J=2.51, dE=0,   lam=1200)", J_kalra_avg, 0.0, 1200.0),
            ("Kalra dipole (J=2.51, dE=0,   lam=980) ", J_kalra_avg, 0.0,  980.0),
            ("SB screened  (J=10,   dE=0,   lam=1200)", 10.0,        0.0, 1200.0),
            ("SB screened  (J=10,   dE=-150,lam=1200)", 10.0,     -150.0, 1200.0),
            ("SB screened  (J=10,   dE=0,   lam=980) ", 10.0,        0.0,  980.0),
            ("SB vacuum    (J=20,   dE=0,   lam=1200)", 20.0,        0.0, 1200.0),
            ("SB vacuum    (J=20,   dE=0,   lam=980) ", 20.0,        0.0,  980.0),
            ("6.0 D model  (J=62.8, dE=0,   lam=1200)", 62.82,       0.0, 1200.0),
        ]:
            kF = forster_rate_s(Jc, dEc, lam_e, 160.0, vib_modes=vmodes)
            Lz2 = 1.53 * np.sqrt(2.0 * kF * 2.5 * NS)
            Lz3 = 1.53 * np.sqrt(3.0 * kF * 2.5 * NS)
            tot_2lam = 2.0 * (lam_e + lam_intra)
            print(f"      {label} | 2*lam_tot={tot_2lam:4.0f} | k_F={kF/1e9:6.2f} ns^-1 | L_D(z=2)={Lz2:5.2f} nm | L_D(z=3)={Lz3:5.2f} nm")
            if "Model A" in mlabel and Jc == 20.0 and lam_e == 1200.0:
                assert 7.3 < Lz2 < 7.5 and 9.0 < Lz3 < 9.2
            if "Model A" in mlabel and Jc == 20.0 and lam_e == 980.0:
                assert 9.8 < Lz2 < 10.1 and 12.0 < Lz3 < 12.4
            if "Model C" in mlabel and Jc == 20.0 and lam_e == 980.0:
                assert abs(tot_2lam - 4760.0) < 1e-6
                assert 5.8 < Lz2 < 6.0 and 7.1 < Lz3 < 7.4
            if Jc == 62.82:
                assert Lz2 > 13.5, "6D Forster diffusion far exceeds Kalra 6.6 nm in all models"
        k1_980 = forster_rate_s(1.0, 0.0, 980.0, 160.0, vib_modes=vmodes)
        k1_1200 = forster_rate_s(1.0, 0.0, 1200.0, 160.0, vib_modes=vmodes)
        J_lo = (6.6 / 1.53) / np.sqrt(3.0 * k1_980 * 2.5 * NS)
        J_hi = (6.6 / 1.53) / np.sqrt(2.0 * k1_1200 * 2.5 * NS)
        print(f"      -> Effective J required for L_D = 6.6 nm (lam_env=980-1200, z=2-3): J_req = [{J_lo:.2f}, {J_hi:.2f}] cm^-1")
        assert 10.0 < J_lo < J_hi < 31.0

    # Frequency sensitivity of the phenomenological 606 cm^-1 lumped mode (Model C, J=20, lam_env=1200)
    print("    Model C frequency sensitivity at fixed lam_extra=606 cm^-1 (J=20, lam_env=1200):")
    for w_ex in [750.0, 1000.0, 1350.0]:
        kF_ex = forster_rate_s(20.0, 0.0, 1200.0, 160.0, vib_modes=((1588.0, 0.50, 20.0), (w_ex, 606.0 / w_ex, 25.0)))
        print(f"      w_extra={w_ex:6.1f} cm^-1 (S={606.0/w_ex:.3f}) | k_F={kF_ex/1e9:5.2f} ns^-1 | L_D(z=2)={1.53*np.sqrt(2*kF_ex*2.5*NS):5.2f} nm | L_D(z=3)={1.53*np.sqrt(3*kF_ex*2.5*NS):5.2f} nm")

    # 3.8 Multi-site N=104 spiral localization & collective superradiant decoherence check
    print("  Multi-site N=104 microtubule spiral polaron localization & OU collective decay (lam=1000, tc=160 fs):")
    rng = np.random.default_rng(42)
    Delta_e = np.sqrt(2.0 * KBT_CM1 * 1000.0)
    for J_nn in [10.0, 20.0, 62.82, 101.2]:
        N = 104
        H0 = np.zeros((N, N))
        for i in range(N):
            H0[i, (i + 1) % N] = J_nn
            H0[(i + 1) % N, i] = J_nn
            H0[i, (i + 2) % N] = 0.5 * J_nn
            H0[(i + 2) % N, i] = 0.5 * J_nn
        prs, srs = [], []
        for _ in range(30):
            _, evecs = np.linalg.eigh(H0 + np.diag(rng.normal(0.0, Delta_e, size=N)))
            prs.append(np.mean(1.0 / np.sum(evecs**4, axis=0)))
            srs.append(np.max(np.sum(evecs, axis=0)**2))
        B_up = 3.5 * J_nn
        assert 1000.0 / B_up > 2.5 and np.mean(prs) < 2.0
        print(f"    J_nn={J_nn:6.2f} cm^-1 | lam/B_up={1000.0/B_up:5.2f} | mean PR={np.mean(prs):.2f} sites | max inst. SR/gamma={np.mean(srs):.2f}")

    Delta_rads = Delta_e * CM1_TO_RADS
    dt = 0.5 * FS
    n_steps = 60  # 30 fs
    alpha_ou = np.exp(-dt / (160.0 * FS))
    sig_ou = Delta_rads * np.sqrt(1.0 - alpha_ou**2)
    for N, J_nn, n_traj in [(2, 62.82, 250), (8, 62.82, 200), (104, 62.82, 80)]:
        H0 = np.zeros((N, N))
        for i in range(N):
            H0[i, (i + 1) % N] = J_nn * CM1_TO_RADS
            H0[(i + 1) % N, i] = J_nn * CM1_TO_RADS
            if N > 4:
                H0[i, (i + 2) % N] = 0.5 * J_nn * CM1_TO_RADS
                H0[(i + 2) % N, i] = 0.5 * J_nn * CM1_TO_RADS
        U_c = linalg.expm(-1j * H0 * dt)
        rho_sum = np.zeros((n_steps + 1, N, N), dtype=complex)
        psi0 = np.ones(N, dtype=complex) / np.sqrt(N)
        for _ in range(n_traj):
            psi = psi0.copy()
            eps = rng.normal(0.0, Delta_rads, size=N)
            rho_sum[0] += np.outer(psi, psi.conj())
            for s in range(1, n_steps + 1):
                ph = np.exp(-0.5j * eps * dt)
                psi = ph * (U_c @ (ph * psi))
                eps = alpha_ou * eps + rng.normal(0.0, sig_ou, size=N)
                rho_sum[s] += np.outer(psi, psi.conj())
        rho_avg = rho_sum / n_traj
        t_ou = np.arange(n_steps + 1) * 0.5
        cl1 = np.array([np.sum(np.abs(rho_avg[s])) - np.sum(np.abs(np.diag(rho_avg[s]))) for s in range(n_steps + 1)])
        sr = np.array([np.real(np.sum(rho_avg[s])) for s in range(n_steps + 1)])
        t_cl1 = first_crossing_below_linear(cl1 / cl1[0], t_ou, np.exp(-1))
        t_sr = first_crossing_below_linear((sr - 1.0) / (N - 1.0), t_ou, np.exp(-1))
        assert 6.5 <= t_cl1 <= 10.5 and 6.5 <= t_sr <= 10.5
        print(f"    OU collective decay N={N:3d} (J={J_nn:.2f}): tau(l1)={t_cl1:4.2f} fs | tau(SR)={t_sr:4.2f} fs | SR(20fs)={sr[40]:.2f} (of {N})")

    # =========================================================================
    # SECTION 4: 2D-UV Polarization Discriminator (1La-Only & 1La/1Lb Audit)
    # =========================================================================
    print("\n[SECTION 4] PHASE-SENSITIVE 2D-UV DISCRIMINATOR (1La-ONLY MODEL + 1La/1Lb CONTAMINATION AUDIT)")
    e_par = [np.array([1.0, 0.0, 0.0])] * 4
    e_coh = [
        np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0),
        np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0),
        np.array([0.0, 1.0, 0.0]),
        np.array([1.0, 0.0, 0.0]),
    ]
    u1 = np.array([1.0, 0.0, 0.0])
    u2 = np.array([np.cos(np.pi / 3.0), np.sin(np.pi / 3.0), 0.0])
    p_diag_par = pol_factor(*e_par, u1, u1, u1, u1)
    p_diag_coh = pol_factor(*e_coh, u1, u1, u1, u1)
    p_fret_coh = pol_factor(*e_coh, u2, u2, u1, u1)
    p_r2_coh = pol_factor(*e_coh, u2, u1, u2, u1)
    assert abs(p_diag_par - 0.2) < 1e-15
    assert abs(p_diag_coh) < 1e-15 and abs(p_fret_coh) < 1e-15
    assert abs(p_r2_coh - (np.sin(np.pi / 3.0)**2) / 12.0) < 1e-15
    print(f"  [4.1] 1La-only double-crossed <45,-45,90,0> nulling: diag/1La-vib={p_diag_coh:.1e}, FRET={p_fret_coh:.1e}, R2(60deg)={p_r2_coh:+.6f}")

    # Verify Mukamel Eq. (8.40b) and J=0, Delta_bi=0 SE-ESA cancellation
    g_m = lambda tf: g_drude_exact_fs(tf, 1000.0, 160.0)
    phi_num = cumulant_phi([(0, 0), (1, 0), (1, 0)], [(1, 0), (1, 0), (0, 0)], 7.0, 25.0, 11.0, g_m)
    phi_muk = np.conj(g_m(7.0)) - g_m(25.0) + np.conj(g_m(11.0)) + np.conj(g_m(32.0)) + g_m(36.0) - np.conj(g_m(43.0))
    assert abs(phi_num - phi_muk) < 1e-13
    Phi_se0 = cumulant_phi([(0, 0), (0, 1), (0, 1)], [(1, 0), (1, 0), (0, 0)], 5.0, 10.0, 5.0, g_m)
    Phi_esa0 = cumulant_phi([(0, 0), (0, 1), (1, 1)], [(1, 0), (1, 0), (1, 0)], 5.0, 10.0, 5.0, g_m)
    se_esa_err = abs(np.exp(-Phi_se0) - np.exp(-Phi_esa0))
    assert se_esa_err < 1e-14
    print(f"  Mukamel R2 identity err={abs(phi_num-phi_muk):.2e}; J=0 SE-ESA cancellation err={se_esa_err:.2e}")

    # Non-perturbative Drude-HEOM double-crossed coherence propagator C_pol(Tw) = G_{21,21}(Tw) - G_{12,21}(Tw)
    t_2d = np.linspace(0.0, 300.0, 601)
    w0_v = 1588.0 * CM1_TO_RADS
    gv_v = 20.0 * CM1_TO_RADS
    coth_v = 1.0 / np.tanh(HBAR * w0_v / (2.0 * KB * T_PHYS))
    env_vib = np.exp(-2.0 * 0.50 * coth_v * (1.0 - np.cos(w0_v * t_2d * FS) * np.exp(-0.5 * gv_v * t_2d * FS)))

    def heom_cpol(Jc, dEc, lamc, tc, c12=0.0, Lb=(100, 5, 3, 2), vib=False):
        Lm, Na = build_heom_dimer_aniso(Jc, dEc, lamc, tc, c12=c12, L_bounds=Lb, N_pade=3)
        y0 = np.zeros(4 * Na, dtype=complex)
        y0[2] = 1.0
        res = expm_multiply(Lm, y0, start=0.0, stop=300.0, num=601, endpoint=True)
        Cp = res[:, 2] - res[:, 1]
        return Cp * env_vib if vib else Cp

    def hs_cpol(Jc, dEc, gstar, t_arr=t_2d):
        H_S = np.array([[0.5 * dEc, Jc], [Jc, -0.5 * dEc]], dtype=complex) * CM1_TO_RADS * FS
        gam = gstar * CM1_TO_RADS * FS
        I2 = np.eye(2, dtype=complex)
        L = -1j * (np.kron(H_S, I2) - np.kron(I2, H_S.T))
        L[1, 1] -= gam
        L[2, 2] -= gam
        y0 = np.array([0.0, 0.0, 1.0, 0.0], dtype=complex)
        res = expm_multiply(L, y0, start=float(t_arr[0]), stop=float(t_arr[-1]), num=len(t_arr), endpoint=True)
        return res[:, 2] - res[:, 1]

    models_2d = [
        ("Physiol. SB scr (J=10,  lam=1000, tc=160)", heom_cpol(10.0,  0.0, 1000.0, 160.0),          10.0, 1000.0, False),
        ("Physiol. 6D     (J=62.8,lam=1000, tc=160)", heom_cpol(62.82, 0.0, 1000.0, 160.0),          62.82, 1000.0, False),
        ("Physiol. 6D+vib (J=62.8,fact. +1588)    ",  heom_cpol(62.82, 0.0, 1000.0, 160.0, vib=True),62.82, 1000.0, False),
        ("Conserv. c=0.8  (J=62.8,lam=1000, c=0.8) ", heom_cpol(62.82, 0.0, 1000.0, 160.0, 0.8, (55,4,2,2)), 62.82, 1000.0, False),
        ("Craddock HS     (J=60,  gamma*=50 cm^-1) ", hs_cpol(60.0, 0.0, 50.0),                      60.0,  None, True),
        ("Illustr. 300fs  (J=60,  gamma*=17.7 HS)  ", hs_cpol(60.0, 0.0, 17.7),                      60.0,  None, True),
        ("Static-only 20ps(J=60,  gamma*=0.265 HS) ", hs_cpol(60.0, 0.0, 0.265),                     60.0,  None, True),
    ]

    print("  1La-only 5-sigma matched-filter minimum diagonal SNR (Tw in [2*tau_FWHM, 300 fs], dTw=5 fs; assuming 1Lb excluded/subtracted):")
    print("  (C_SE-ESA = erf((2J+30)/(2*sqrt(2)*Delta_line)) for Drude HEOM; C_SE-ESA = 0.80 assumed for narrow-line HS benchmarks)")
    S_inter_by_fwhm = {}
    for tau_fwhm in [7.0, 10.0, 20.0]:
        T_ov = 2.0 * tau_fwhm
        idx_s = np.where((t_2d >= T_ov - 1e-9) & (np.abs((t_2d - T_ov) % 5.0) < 1e-6))[0]
        print(f"    Pulse FWHM = {tau_fwhm:4.1f} fs (T_ov = {T_ov:4.1f} fs, N_T = {len(idx_s)} delays):")
        snr_record = {}
        S_inter_by_fwhm[tau_fwhm] = {}
        for name, Cp, Jc, lamc, is_prot in models_2d:
            C_se = 0.80 if is_prot else float(erf((2.0 * Jc + 30.0) / (2.0 * np.sqrt(2.0) * np.sqrt(2.0 * KBT_CM1 * lamc))))
            l2 = float(np.sqrt(np.sum(np.abs(Cp[idx_s])**2)))
            pref_opt = 5.0 / 48.0  # (5/12) * (2/8 Trp dilution) * sin^2(90deg)
            S_real = pref_opt * C_se * l2
            snr_opt = 5.0 / (pref_opt * l2)
            snr_real = 5.0 / S_real
            snr_record[name] = (snr_opt, snr_real)
            S_inter_by_fwhm[tau_fwhm][name.strip()] = S_real
            print(f"      {name:43s} | C_se={C_se:.3f} | ||C||_2={l2:.2e} | S_real={S_real:.2e} | SNR(opt)={snr_opt:8.2e} | SNR(real)={snr_real:8.2e}")
        assert snr_record["Craddock HS     (J=60,  gamma*=50 cm^-1) "][1] < 30.0
        assert snr_record["Illustr. 300fs  (J=60,  gamma*=17.7 HS)  "][1] < 20.0
        assert snr_record["Static-only 20ps(J=60,  gamma*=0.265 HS) "][1] < 15.0
        assert snr_record["Physiol. 6D+vib (J=62.8,fact. +1588)    "][1] > 7000.0
        assert snr_record["Physiol. SB scr (J=10,  lam=1000, tc=160)"][1] > 30000.0

    # =========================================================================
    # SECTION 4.2: Single-Residue 1La/1Lb Contamination & Discrimination Audit
    # =========================================================================
    print("\n  [4.2] Single-residue 1La/1Lb contamination & discrimination audit (Yang 2012, Jaiswal 2022, Albinsson 1992):")
    # (a) Exact polarization tensor weights for single-residue 1La/1Lb pathways
    ua = np.array([1.0, 0.0, 0.0])
    for deg in [85.0, 90.0]:
        th = np.deg2rad(deg)
        ub = np.array([np.cos(th), np.sin(th), 0.0])
        p_ab_r2 = pol_factor(*e_coh, ub, ua, ub, ua)
        p_ab_r1 = pol_factor(*e_coh, ua, ub, ub, ua)
        p_ab_ic = pol_factor(*e_coh, ub, ub, ua, ua)
        assert abs(p_ab_r2 - (np.sin(th)**2) / 12.0) < 1e-15
        assert abs(p_ab_r1 + (np.sin(th)**2) / 12.0) < 1e-15
        assert abs(p_ab_ic) < 1e-15
        # Relative amplitude vs all-parallel 1La diagonal: all 8 Trp contribute (no 2/8 dilution), no bi-exciton cancellation
        R_yang = (5.0 / 12.0) * (0.455**2) * (np.sin(th)**2)       # Yang et al. (2012) mu_b/mu_a = 0.455
        R_lo = (5.0 / 12.0) * (0.40**2) * (np.sin(th)**2)          # lower bound mu_b/mu_a = 0.40
        R_caspt2 = (5.0 / 12.0) * (0.539**2) * (np.sin(th)**2)     # Salmahaminati & Roca-Sanjuan (2024) CASPT2 0.539
        print(f"    theta_ab={deg:4.1f} deg | I_coh(R2: b,a,b,a)={p_ab_r2:+.6f} | I_coh(R1)={p_ab_r1:+.6f} | I_coh(incoh IC)={p_ab_ic:.1e} | R_intra(mu_b/mu_a=0.40/0.455/0.539)={R_lo:.4f}/{R_yang:.4f}/{R_caspt2:.4f}")

    # (b) Single-site pure-dephasing lower bound for 1La/1Lb (nonpolar 1Lb -> 1x solvent variance, not 2x)
    tau_fid_ab_drude = optimize.brentq(lambda t: np.real(g_drude_exact_fs(t, 1000.0, 160.0)) - 1.0, 1e-3, 100.0)
    tau_fid_inter_drude = optimize.brentq(lambda t: 2.0 * np.real(g_drude_exact_fs(t, 1000.0, 160.0)) - 1.0, 1e-3, 100.0)
    assert tau_fid_ab_drude > 1.35 * tau_fid_inter_drude
    print(f"    Single-site 1La/1Lb Drude pure-dephasing lower bound (nonpolar 1Lb, lam=1000, tc=160): tau_FID(1La/1Lb)={tau_fid_ab_drude:.2f} fs vs inter-site {tau_fid_inter_drude:.2f} fs")

    # (c) Transform-limited Gaussian UV pulse bandwidth at 295 nm (red-edge selectivity check)
    print("    Transform-limited Gaussian pulse bandwidth at 295 nm (red-edge 1La-only selectivity check):")
    for fwhm_fs in [7.0, 10.0, 20.0]:
        dnu_cm1 = (2.0 * np.log(2.0) / np.pi) / (C * 100.0 * fwhm_fs * FS)
        dlam_nm = (295e-7)**2 * dnu_cm1 * 1e7
        print(f"      FWHM={fwhm_fs:4.1f} fs -> dnu_FWHM={dnu_cm1:6.1f} cm^-1 (dlam={dlam_nm:5.2f} nm at 295 nm)")

    # (d) Exact per-FWHM 1La/1Lb vs inter-site 1La-1La integrated signal norms (mu_b/mu_a = 0.455, theta_ab = 90 deg)
    R_ab_nom = (5.0 / 12.0) * (0.455**2)  # 0.086260
    print(f"    Broadband single-residue 1La/1Lb signal S_intra = R_intra*||C_ab||_2 (R_intra={R_ab_nom:.5f}) vs inter-site S_real:")
    for fwhm_fs in [7.0, 10.0, 20.0]:
        tw = np.arange(2.0 * fwhm_fs, 300.0 + 1e-9, 5.0)
        s_6d = S_inter_by_fwhm[fwhm_fs]["Physiol. 6D     (J=62.8,lam=1000, tc=160)"]
        s_sb = S_inter_by_fwhm[fwhm_fs]["Physiol. SB scr (J=10,  lam=1000, tc=160)"]
        s_cr = S_inter_by_fwhm[fwhm_fs]["Craddock HS     (J=60,  gamma*=50 cm^-1)"]
        print(f"      FWHM={fwhm_fs:4.1f} fs (T_ov={2*fwhm_fs:4.1f} fs, N={len(tw)}):")
        # Pure single-site Drude lower bound + empirical Yang(2012) 30-70 fs & Jaiswal(2022) 50-220 fs timescales
        c_drude_ab = np.exp(-np.real(g_drude_exact_fs(tw, 1000.0, 160.0)))
        l2_drude = float(np.sqrt(np.sum(c_drude_ab**2)))
        S_drude = R_ab_nom * l2_drude
        print(f"        1La/1Lb Drude-only ({tau_fid_ab_drude:.2f} fs)| ||C||_2={l2_drude:5.3f} | S_intra={S_drude:.4f} | /Phys6D={S_drude/s_6d:6.1f}x | /SB10={S_drude/s_sb:7.1f}x | /Craddock={S_drude/s_cr:.3f}x")
        for T2 in [30.0, 50.0, 70.0, 220.0]:
            l2_ab = float(np.sqrt(np.sum(np.exp(-2.0 * tw / T2))))
            S_ab = R_ab_nom * l2_ab
            if T2 >= 50.0:
                assert S_ab / s_6d > 50.0 and S_ab / s_sb > 500.0
            print(f"        1La/1Lb T2={T2:5.1f} fs          | ||C||_2={l2_ab:5.3f} | S_intra={S_ab:.4f} | /Phys6D={S_ab/s_6d:6.1f}x | /SB10={S_ab/s_sb:7.1f}x | /Craddock={S_ab/s_cr:.3f}x")

    # (e) Beat-frequency separation check (inter-site 1JFF vs intramolecular 1La/1Lb vibronic modes)
    omega_12_max_6d = np.sqrt(388.0**2 + (2.0 * 62.82)**2)
    omega_12_max_sb = np.sqrt(388.0**2 + (2.0 * 20.0)**2)
    print(f"    Beat-frequency separation: 1JFF inter-site Omega_12 <= {omega_12_max_sb:.1f} (SB) / {omega_12_max_6d:.1f} (6D) cm^-1 vs 1La/1Lb vibronic 720-750 & 1588 cm^-1 (caveat: |dE_ab| crosses 0 during solvation)")

    # (f) Late-delay discrimination windows: [250, 600 fs] and [500, 1000 fs] (dTw = 5 fs)
    for w_label, t_lo, t_hi in [("Tw in [250, 600 fs]", 250.0, 600.0), ("Tw in [500, 1000 fs]", 500.0, 1000.0)]:
        tw_w = np.arange(t_lo, t_hi + 1e-9, 5.0)
        print(f"    Late-delay window {w_label} (dTw=5 fs, N={len(tw_w)} delays):")
        for T2 in [30.0, 50.0, 70.0, 220.0]:
            l2_ab = float(np.sqrt(np.sum(np.exp(-2.0 * tw_w / T2))))
            print(f"      1La/1Lb residual (T2={T2:5.1f} fs)         | ||C||_2={l2_ab:.3e} | S_intra={R_ab_nom*l2_ab:.3e}")
        for mname, gstar in [
            ("Craddock HS     (J=60, gamma*=50)",    50.0),
            ("Illustr. 300fs  (J=60, gamma*=17.7)",  17.7),
            ("Static-only 20ps(J=60, gamma*=0.265)", 0.265),
        ]:
            Cp_w = hs_cpol(60.0, 0.0, gstar, tw_w)
            l2_w = float(np.sqrt(np.sum(np.abs(Cp_w)**2)))
            S_w = (5.0 / 48.0) * 0.80 * l2_w
            snr_1 = 5.0 / S_w
            snr_diff = snr_1 * np.sqrt(2.0)  # two-sample MT minus control differencing
            print(f"      {mname:38s} | ||C||_2={l2_w:5.3f} | S_real={S_w:.4f} | SNR(1-samp)={snr_1:6.2f} | SNR(MT-ctrl)={snr_diff:6.2f}")
            if "20ps" in mname:
                assert snr_diff < 16.0
            if "300fs" in mname and t_lo == 250.0:
                assert snr_diff < 30.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
