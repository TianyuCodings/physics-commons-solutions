#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000314 (PC-314):
Coherent transport of electronic excitation in microtubules.

Reproduces all analytical and numerical bounds reported in SOLUTION.md using
only Python 3 standard library, numpy, and scipy (no network, deterministic).
Exits with code 0 if every numerical bound, identity, and convergence assertion passes.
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
# Core Exact Mathematical Functions (Lineshapes, Padé PSD, HEOM, Forster, 2DUV)
# =============================================================================
def onsager_factor(eps):
    """Onsager spherical-cavity reaction-field factor f_Ons(eps) = 2(eps-1)/(2eps+1)."""
    return 2.0 * (eps - 1.0) / (2.0 * eps + 1.0)


def g_drude_quad_fs(t_fs, lam_cm1, tau_c_fs, T=T_PHYS):
    """Exact quadrature for Drude-Lorentz lineshape g(t), unconditionally stable at any tau_c."""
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
    """Exact Matsubara series for Drude-Lorentz g(t); falls back to quadrature for tau_c < 6 fs."""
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


# Precomputed grid for exact underdamped intramolecular indole 1588 cm^-1 mode (S_HR = 0.50)
_W0_IND = 1588.0 * CM1_TO_RADS
_GV_IND = 20.0 * CM1_TO_RADS
_S_IND = 0.50
_LAM_IND = _S_IND * _W0_IND
_W_IND = np.unique(np.concatenate([
    np.linspace(1e-4 * _W0_IND, 0.5 * _W0_IND, 300),
    np.linspace(0.5 * _W0_IND, 1.5 * _W0_IND, 2500),
    np.linspace(1.5 * _W0_IND, 6.0 * _W0_IND, 600),
]))
_JW_IND = (
    2.0 * _LAM_IND * _W0_IND**2 * _GV_IND * _W_IND
    / ((_W_IND**2 - _W0_IND**2)**2 + (_W_IND * _GV_IND)**2)
)
_X_IND = HBAR * _W_IND / (2.0 * KB * T_PHYS)
_COTH_IND = np.where(_X_IND < 1e-5, 1.0 / _X_IND + _X_IND / 3.0, 1.0 / np.tanh(np.minimum(_X_IND, 100.0)))


def g_indole_1588_fs(t_fs):
    """Exact lineshape g_vib(t) of the intramolecular 1588 cm^-1 indole 1La mode (S_HR=0.50)."""
    t = np.asarray(t_fs, dtype=float) * FS
    ker_r = (_JW_IND / _W_IND**2) * _COTH_IND
    ker_i = _JW_IND / _W_IND**2
    if np.ndim(t) == 0:
        re_g = (1.0 / np.pi) * np.trapezoid(ker_r * (1.0 - np.cos(_W_IND * t)), _W_IND)
        im_g = (1.0 / np.pi) * np.trapezoid(ker_i * (np.sin(_W_IND * t) - _W_IND * t), _W_IND)
        return re_g + 1j * im_g
    # Vectorized over array of times
    wt = np.outer(t, _W_IND)
    re_g = (1.0 / np.pi) * np.trapezoid(ker_r[None, :] * (1.0 - np.cos(wt)), _W_IND, axis=1)
    im_g = (1.0 / np.pi) * np.trapezoid(ker_i[None, :] * (np.sin(wt) - wt), _W_IND, axis=1)
    return re_g + 1j * im_g


def pade_psd(N_pade):
    """Exact Hu-Xu-Yan [N-1/N] Pade spectrum decomposition poles xi_j and weights eta_j."""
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
    Build normalized sparse HEOM Liouvillian for a symmetric 2-site dimer using the
    exact B_+ / B_- decoupling reduction: Q = sigma_z / 2, lam_eff = 2*(1-c12)*lam_site.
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


def forster_rate_s(J_cm1, dE_cm1, lam_site_cm1, tau_c_fs, c12=0.0, T=T_PHYS,
                   include_vib=False, extra_vib_lam=0.0):
    """Exact KMS-consistent non-Markovian Generalized Forster (NIBA) transfer rate k_{1->2} in s^-1."""
    J = J_cm1 * CM1_TO_RADS
    dE = dE_cm1 * CM1_TO_RADS
    lam_site = lam_site_cm1 * CM1_TO_RADS
    t_fs = np.linspace(0.0, 250.0, 10001)
    t_s = t_fs * FS
    g_arr = g_drude_exact_fs(t_fs, lam_site_cm1, tau_c_fs, T=T, n_mats=300)
    # Exact KMS exponent: i * dE * t - 2*(1-c12) * [g(t) + i*lam_site*t]
    # (note Im[g(t) + i*lam_site*t] = +(1/pi) int (J/w^2) sin(wt) dw, satisfying exact KMS!)
    expon = 1j * dE * t_s - 2.0 * (1.0 - c12) * (g_arr + 1j * lam_site * t_s)
    if include_vib:
        modes = [(1588.0, 0.50, 20.0)]
        if extra_vib_lam > 0.0:
            modes.append((1000.0, extra_vib_lam / 1000.0, 25.0))
        for w0_c, S_v, gv_c in modes:
            w0 = w0_c * CM1_TO_RADS
            gv = gv_c * CM1_TO_RADS
            coth_v = 1.0 / np.tanh(HBAR * w0 / (2.0 * KB * T))
            # g_v(t) + i*S_v*w0*t = S_v * [coth_v*(1 - cos(w0 t)e^{-gv t/2}) + i*sin(w0 t)e^{-gv t/2}]
            gv_kms = S_v * (coth_v * (1.0 - np.cos(w0 * t_s) * np.exp(-0.5 * gv * t_s))
                            + 1j * np.sin(w0 * t_s) * np.exp(-0.5 * gv * t_s))
            expon = expon - 2.0 * gv_kms
    return 2.0 * (J**2) * float(np.real(np.trapezoid(np.exp(expon), t_s)))


def pol_factor(e4, e3, e2, e1, d, c, b, a):
    """Exact isotropic fourth-rank polarization average <(e4.d)(e3.c)(e2.b)(e1.a)> (Hochstrasser 2001)."""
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
    """Exact 2nd-order Mukamel cumulant phase Phi(t1, Tw, t3) for piecewise-constant ket/bra bath vectors."""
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
    print("=" * 88)
    print("VERIFICATION OF PC-000314: COHERENT ELECTRONIC TRANSPORT BOUNDS IN MICROTUBULES")
    print(f"T = {T_PHYS:.1f} K | k_B T = {KBT_CM1:.2f} cm^-1 | k_B T / h = {KB*T_PHYS/H/1e12:.3f} THz")
    print("=" * 88)

    # =========================================================================
    # SECTION 1: Kramers-Kronig / Onsager-Pekar No-Go Bound (Echternach 2026)
    # =========================================================================
    print("\n[SECTION 1] KRAMERS-KRONIG / ONSAGER-PEKAR NO-GO BOUND ON NANOCONFINED-WATER SCREENING")
    eps_inf = 1.333**2  # 1.7769 (water optical dielectric constant)
    eps_bulk = 78.4
    eps_wang = 1030.0   # Wang et al. (2025) Nature 646, 606-610 (1.5 nm hBN, 0.1 kHz - 1.1 GHz)
    sigma_wang = 3.0    # S/m in-plane proton conductivity

    d_ons_bulk = onsager_factor(eps_bulk) - onsager_factor(eps_inf)
    d_ons_wang = onsager_factor(eps_wang) - onsager_factor(eps_inf)
    d_pek_bulk = 1.0 / eps_inf - 1.0 / eps_bulk
    d_pek_wang = 1.0 / eps_inf - 1.0 / eps_wang
    assert d_ons_wang > d_ons_bulk, "Onsager reorganization factor must strictly increase with eps_0"
    assert d_pek_wang > d_pek_bulk, "Born-Pekar reorganization factor must strictly increase with eps_0"
    print(f"  Onsager factor [f_Ons(e0)-f_Ons(e_inf)]: bulk(78.4)={d_ons_bulk:.5f} -> Wang(1030)={d_ons_wang:.5f} (+{(d_ons_wang/d_ons_bulk-1)*100:.2f}%)")
    print(f"  Born-Pekar factor [1/e_inf - 1/e0]:      bulk(78.4)={d_pek_bulk:.5f} -> Wang(1030)={d_pek_wang:.5f} (+{(d_pek_wang/d_pek_bulk-1)*100:.2f}%)")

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
        ("bulk", "Bulk water (eps=78.4, tau_D=8.3 ps, sig=0)",               78.4,   8.3 * PS, 0.0),
        ("w_slow", "Wang2025 conf. slow (eps=1030, tau_D=145 ps, sig=0)",   1030.0, 145.0 * PS, 0.0),
        ("w_cond", "Wang2025 conf. slow+cond (eps=1030, 145 ps, 3 S/m)",    1030.0, 145.0 * PS, 3.0),
        ("w_fast", "Wang2025 conf. fast (eps=1030, tau_D=8.3 ps, 3 S/m)",   1030.0,   8.3 * PS, 3.0),
        ("w_1ns",  "Wang2025 conf. ultra-slow (eps=1030, 1 ns, 3 S/m)",     1030.0, 1000.0 * PS, 3.0),
    ]:
        ln, lkk, tE, tf, te = eval_debye_cond(e0, tauD, sig)
        assert abs(ln - lkk) / lkk < 2e-3, f"Kramers-Kronig mismatch for {key}: {ln} vs {lkk}"
        s1_results[key] = (ln, lkk, tE, tf, te)
        print(f"  {label:54s} | lam={ln:6.1f} (KK {lkk:6.1f}) cm^-1 | tau_E={tE:6.1f} fs | tau_FID={tf:5.2f} fs | tau_echo={te:5.2f} fs")

    assert s1_results["w_cond"][0] > s1_results["bulk"][0], "Confined conductive water must increase lambda"
    assert s1_results["w_cond"][3] < s1_results["bulk"][3], "FID time decreases under Wang 2025 parameters"
    assert s1_results["w_fast"][4] < s1_results["bulk"][4] / 2.5, "Fast-tau_D high-eps shortens echo time by >2.5x"
    assert s1_results["w_1ns"][4] < 85.0, "Even 1 ns confined water stays far below 1/eps^2 prediction"

    # Monotonic eps_0 sweep at tau_D = 145 ps (testing Kubo crossover up to eps_0 = 50,000)
    print("  Onsager-Debye eps_0 sweep at tau_D=145 ps (verifying tau_echo ~ (tau_D/eps_0)^(1/3) decrease):")
    prev_echo = np.inf
    for e0 in [20.0, 78.4, 300.0, 1030.0, 5000.0, 50000.0]:
        lam_s = 0.5 * pref_cm1 * (onsager_factor(e0) - onsager_factor(eps_inf))
        tau_E = ((2.0 * eps_inf + 1.0) / (2.0 * e0 + 1.0)) * 145000.0
        tf = optimize.brentq(lambda t: 2.0 * np.real(g_drude_exact_fs(t, lam_s, tau_E)) - 1.0, 1e-3, 1e4)
        th = optimize.brentq(lambda t: 2.0 * (4.0 * np.real(g_drude_exact_fs(t, lam_s, tau_E)) - np.real(g_drude_exact_fs(2.0 * t, lam_s, tau_E))) - 1.0, 1e-3, 1e4)
        assert 2.0 * th < prev_echo, "tau_echo must decrease monotonically with eps_0 at fixed tau_D"
        prev_echo = 2.0 * th
        print(f"    eps_0={e0:7.1f} | lam={lam_s:6.1f} cm^-1 | tau_E={tau_E:8.2f} fs | tau_FID={tf:5.2f} fs | tau_echo={2*th:6.2f} fs")

    # =========================================================================
    # SECTION 2: QED / Strickler-Berg Audit & Cumulant Coherence Bounds
    # =========================================================================
    print("\n[SECTION 2] QED / STRICKLER-BERG COUPLING AUDIT & CUMULANT COHERENCE BOUNDS")
    w_280 = 2.0 * np.pi * C / 280e-9

    def tau_rad_and_gamma(mu_D, lam_nm=280.0, n_med=1.0, lorentz=False):
        w = 2.0 * np.pi * C / (lam_nm * 1e-9)
        fl = (n_med**2 + 2.0) / 3.0 if lorentz else 1.0
        A = (1.0 / (4.0 * np.pi * EPS0)) * (4.0 * w**3 * (mu_D * DEBYE)**2) / (3.0 * HBAR * C**3) * n_med * (fl**2)
        return 1e9 / A, (HBAR * A) * J_TO_CM1

    tr_6D, gam_6D = tau_rad_and_gamma(6.0, 280.0, 1.0, False)
    f_6D = (2.0 * M_E * w_280 * (6.0 * DEBYE)**2) / (3.0 * HBAR * E_CHARGE**2)
    assert abs(gam_6D - 0.00273) < 1e-5, f"Expected Babcock gamma=0.00273 cm^-1, got {gam_6D}"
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

    # Exact tubulin Stokes shift -> environmental reorganization energy lower bound
    nu_abs = 1e7 / 280.0
    nu_nonpol_lo, nu_nonpol_hi = 1e7 / 310.0, 1e7 / 308.0
    nu_tub_lo, nu_tub_hi = 1e7 / 335.0, 1e7 / 330.0
    lam_env_lo = 0.5 * (nu_nonpol_lo - nu_tub_hi)   # 32258 - 30303 -> 977.5 cm^-1
    lam_env_hi = 0.5 * (nu_nonpol_hi - nu_tub_lo)   # 32468 - 29851 -> 1308.4 cm^-1
    assert 970.0 < lam_env_lo < 985.0 and 1300.0 < lam_env_hi < 1315.0
    print(f"  Tubulin Stokes shift (308-310 nm nonpolar -> 330-335 nm tubulin): lam_env in [{lam_env_lo:.1f}, {lam_env_hi:.1f}] cm^-1")

    # Point-dipole geometric ceilings at published 1JFF Trp-Trp distances (|kappa| <= 2)
    j_ceil_153 = 5034.11 * 36.0 * 2.0 / (15.30**3)
    j_ceil_136 = 5034.11 * 36.0 * 2.0 / (13.60**3)
    print(f"  1JFF geometric dipole ceilings (6D, vac, |kappa|=2): aW407-bW346 (15.30 A) <= {j_ceil_153:.2f} cm^-1; inter (13.60 A) <= {j_ceil_136:.2f} cm^-1")

    # Multi-component Zhong protein-Trp hydration bath FID & echo bounds (with & without 1588 cm^-1 indole mode)
    print("  Exact non-Markovian cumulant bounds (multi-component Zhong protein-Trp bath, T=310 K):")
    ts_scan = np.linspace(0.2, 200.0, 1000)
    g_ind_t = np.real(g_indole_1588_fs(ts_scan))
    g_ind_2t = np.real(g_indole_1588_fs(2.0 * ts_scan))
    for name, comps in [
        ("Exposed Trp (lam=1300 cm^-1)",       [(585.0, 20.0), (455.0, 160.0), (260.0, 1000.0)]),
        ("Tubulin mid (lam=1000 cm^-1)",       [(250.0, 30.0), (350.0, 300.0), (400.0, 5000.0)]),
        ("Buried conserv. (lam=850 cm^-1)",    [(127.5, 30.0), (212.5, 500.0), (510.0, 10000.0)]),
        ("Extreme sheltered (lam=500 cm^-1)",  [(75.0,  30.0), (125.0, 500.0), (300.0, 10000.0)]),
    ]:
        reg_nv = lambda t: sum(np.real(g_drude_exact_fs(t, l, tc)) for l, tc in comps)
        reg_v = lambda t: reg_nv(t) + np.real(g_indole_1588_fs(t))
        t_fid_nv = optimize.brentq(lambda t: 2.0 * reg_nv(t) - 1.0, 1e-3, 1e3)
        t_fid_v = optimize.brentq(lambda t: 2.0 * reg_v(t) - 1.0, 1e-3, 1e3)
        th_nv = optimize.brentq(lambda t: 2.0 * (4.0 * reg_nv(t) - reg_nv(2.0 * t)) - 1.0, 1e-3, 1e4)
        # Vectorized echo with vib
        g_e_t = sum(np.real(g_drude_exact_fs(ts_scan, l, tc)) for l, tc in comps)
        g_e_2t = sum(np.real(g_drude_exact_fs(2.0 * ts_scan, l, tc)) for l, tc in comps)
        echo_v_exp = 2.0 * (4.0 * (g_e_t + g_ind_t) - (g_e_2t + g_ind_2t))
        t_echo_v = 2.0 * ts_scan[np.where(echo_v_exp <= 1.0)[0][-1]]
        print(f"    {name:35s}: tau_FID={t_fid_nv:5.2f} fs (w/1588: {t_fid_v:4.2f} fs) | tau_echo={2*th_nv:5.1f} fs (w/1588: {t_echo_v:5.1f} fs)")
        if "lam=850" in name or "lam=1000" in name or "lam=1300" in name:
            assert t_fid_nv < 9.0 and t_fid_v < 4.5 and 2.0 * th_nv < 50.0

    # =========================================================================
    # SECTION 3: Exact Converged Padé HEOM vs Forster & Phase Boundary
    # =========================================================================
    print("\n[SECTION 3] EXACT PADÉ HEOM CONVERGENCE, PHASE BOUNDARY, & FORSTER COMPARISON")

    # 3.1 Pade PSD accuracy check
    xi3, eta3 = pade_psd(3)
    xs = np.linspace(0.05, 10.0, 200)
    coth_ex = 1.0 / np.tanh(0.5 * xs)
    coth_p3 = 2.0 / xs + np.sum(4.0 * eta3[:, None] * xs[None, :] / (xs[None, :]**2 + xi3[:, None]**2), axis=0)
    pade_err = float(np.max(np.abs(coth_p3 - coth_ex) / coth_ex))
    assert pade_err < 2e-4, f"Pade N=3 error too large: {pade_err}"
    print(f"  Pade [2/3] accuracy on coth(x/2) over [0.05, 10]: max rel err = {pade_err:.3e}")

    # 3.2 HEOM exact J=0 pure-dephasing check vs analytical cumulant
    Lm0, Na0 = build_heom_dimer_aniso(0.0, 0.0, 1000.0, 160.0, L_bounds=(100, 5, 3, 2), N_pade=3)
    t_chk = np.linspace(0.0, 50.0, 101)
    rhos0 = evolve_heom(Lm0, Na0, np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex), t_chk)
    err_j0 = float(np.max(np.abs(2.0 * np.abs(rhos0[:, 0, 1]) - np.exp(-2.0 * np.real(g_drude_exact_fs(t_chk, 1000.0, 160.0))))))
    tr_err0 = float(np.max(np.abs(np.trace(rhos0, axis1=1, axis2=2) - 1.0)))
    assert err_j0 < 2e-4 and tr_err0 < 1e-13
    print(f"  HEOM J=0 vs exact cumulant (N_ado={Na0}): max err = {err_j0:.3e}, trace err = {tr_err0:.2e}")

    # 3.3 HEOM tier and Pade convergence at J = 62.82 cm^-1, lam = 1000 cm^-1, tau_c = 160 fs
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
    print(f"  HEOM convergence (J=62.82, lam=1000, tc=160): tier diff={tier_diff:.2e}, Pade3-vs-4 diff={pade_diff:.2e}, min_eig={min_eig_b:.2e}")

    # 3.4 Exact Forster detailed balance check (both pure Drude and Drude + 1588 cm^-1 indole mode)
    kf_pos = forster_rate_s(62.82, +KBT_CM1, 1000.0, 160.0)
    kf_neg = forster_rate_s(62.82, -KBT_CM1, 1000.0, 160.0)
    db_ratio = kf_pos / kf_neg
    kf_v_pos = forster_rate_s(62.82, +KBT_CM1, 1000.0, 160.0, include_vib=True)
    kf_v_neg = forster_rate_s(62.82, -KBT_CM1, 1000.0, 160.0, include_vib=True)
    db_v_ratio = kf_v_pos / kf_v_neg
    assert abs(db_ratio - np.e) / np.e < 5e-4, f"Detailed balance failed: {db_ratio}"
    assert abs(db_v_ratio - np.e) / np.e < 1e-2, f"Vibronic detailed balance failed: {db_v_ratio}"
    print(f"  Forster detailed balance check (dE = k_B T): Drude={db_ratio:.6f}, Drude+1588={db_v_ratio:.6f} (exact e={np.e:.6f})")

    # 3.5 Exact HEOM vs Forster across physiological parameter box + Craddock FMO comparator
    print("  Exact converged Padé HEOM across physiological parameter box (T=310 K):")
    t_box = np.linspace(0.0, 500.0, 501)
    t_long = np.linspace(0.0, 2000.0, 501)
    rho_p = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex)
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
        tau_sup = float(t_box[np.where(Cl1_sup <= np.exp(-1))[0][0]])
        k12 = forster_rate_s(Jc, dEc, lamc, tc, c12=c12)
        k21 = forster_rate_s(Jc, -dEc, lamc, tc, c12=c12)
        ktot = k12 + k21
        P1_eq = k21 / ktot
        overshoot = max(0.0, float(P1_eq - np.min(P1)))
        # Long-time rate check for representative dE=0, tc=160 cases
        k_ratio_str = "   -  "
        if dEc == 0.0 and tc == 160.0 and c12 == 0.0 and lamc == 1000.0:
            P1_l = np.real(evolve_heom(Lm, Na, rho1, t_long)[:, 0, 0])
            mask = (t_long >= 1000.0) & (t_long <= 1950.0) & (np.abs(P1_l - 0.5) > 1e-6)
            slope, _ = np.polyfit(t_long[mask] * FS, np.log(np.abs(P1_l[mask] - 0.5)), 1)
            kr = -slope / ktot
            k_ratio_str = f"{kr:6.3f}"
            if Jc <= 10.0:
                assert abs(kr - 1.0) < 0.08, f"Weak-J HEOM must match Forster: {kr}"
            if Jc >= 62.0:
                assert kr < 0.70, f"Strong-J HEOM shows non-perturbative polaron suppression: {kr}"
        T_hop = 1.0 / (4.0 * C * 100.0 * Jc * FS)
        if "Craddock" not in label:
            assert overshoot == 0.0, f"Expected zero coherent overshoot in physiological regime: {label}"
            assert tau_sup <= 20.0, f"Expected tau_sup <= 20 fs: {label} gave {tau_sup}"
        else:
            assert overshoot > 0.03, "Craddock-like FMO comparator must exhibit coherent overshoot"
        print(f"    {label:40s} | Thop={T_hop:5.1f}fs | tau_sup={tau_sup:4.1f}fs | ov={overshoot:.4f} | maxCl1={Cl1_loc_max:.3f} | kF={k12/1e12:6.4f}/ps | kH/kF={k_ratio_str}")

    # 3.6 Exact HEOM coherent-oscillation threshold lambda_crit(J, tau_c)
    print("  Exact HEOM coherent-oscillation phase boundary lambda_crit(J, tau_c) [dE=0, T=310 K]:")
    t_ph = np.linspace(0.0, 600.0, 301)
    for tc_ph in [30.0, 160.0, 1000.0]:
        row_parts = []
        for Jc in [10.0, 20.0, 62.82, 101.2]:
            lo, hi = 0.5, 400.0
            for _ in range(13):
                mid = 0.5 * (lo + hi)
                L0 = max(20, min(90, int(2.2 * np.sqrt(2.0 * KBT_CM1 * 2.0 * mid) / (5308.8 / tc_ph)) + 15))
                Lm, Na = build_heom_dimer_aniso(Jc, 0.0, mid, tc_ph, L_bounds=(L0, 4, 2, 1), N_pade=3)
                P1 = np.real(evolve_heom(Lm, Na, rho1, t_ph)[:, 0, 0])
                if float(np.min(P1)) < 0.5 - 1e-4:
                    lo = mid
                else:
                    hi = mid
            lcrit = 0.5 * (lo + hi)
            assert lcrit < 140.0, f"lambda_crit unexpectedly high: {lcrit}"
            row_parts.append(f"J={Jc:5.1f}: {lcrit:5.2f} cm^-1 ({lam_env_lo/lcrit:5.1f}x)")
        print(f"    tau_c={tc_ph:4.0f} fs | " + " | ".join(row_parts))

    # 3.7 Kalra (2023) incoherent Forster diffusion reconciliation (a = 1.53 nm, tau_F = 2.5 ns)
    print("  Kalra (2023) diffusion reconciliation (purely phase-incoherent Forster, full Stokes 2lam=5200 cm^-1):")
    for label, Jc, dEc, lam_e in [
        ("SB screened (J=10, dE=0,   lam=1200)", 10.0,    0.0, 1200.0),
        ("SB screened (J=10, dE=-150,lam=1200)", 10.0, -150.0, 1200.0),
        ("SB vacuum   (J=20, dE=0,   lam=1200)", 20.0,    0.0, 1200.0),
        ("SB vacuum   (J=20, dE=0,   lam=980) ", 20.0,    0.0,  980.0),
        ("6.0 D model (J=62.8, dE=0, lam=1200)", 62.82,   0.0, 1200.0),
    ]:
        kF = forster_rate_s(Jc, dEc, lam_e, 160.0, include_vib=True, extra_vib_lam=606.0)
        Lz2 = 1.53 * np.sqrt(2.0 * kF * 2.5 * NS)
        Lz3 = 1.53 * np.sqrt(3.0 * kF * 2.5 * NS)
        print(f"    {label} | k_F={kF/1e9:6.2f} ns^-1 | L_D(z=2)={Lz2:5.2f} nm | L_D(z=3)={Lz3:5.2f} nm")
        if Jc == 10.0 and dEc == 0.0:
            assert 1.8 < Lz2 < 4.0 and 2.2 < Lz3 < 5.0
        if Jc == 20.0 and lam_e == 980.0:
            assert 5.0 < Lz2 < 9.0 and 6.0 < Lz3 < 10.0
        if Jc == 62.82:
            assert Lz2 > 13.0 and Lz3 > 16.0, "6D Forster diffusion far exceeds Kalra 6.6 nm"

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

    # Stochastic OU ensemble decay of N=8 and N=104 initial superradiant state |SR>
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
        t_cl1 = float(t_ou[np.where(cl1 / cl1[0] <= np.exp(-1))[0][0]])
        t_sr = float(t_ou[np.where((sr - 1.0) / (N - 1.0) <= np.exp(-1))[0][0]])
        assert 6.5 <= t_cl1 <= 10.5 and 6.5 <= t_sr <= 10.5
        print(f"    OU collective decay N={N:3d} (J={J_nn:.2f}): tau(l1)={t_cl1:4.1f} fs | tau(SR)={t_sr:4.1f} fs | SR(20fs)={sr[40]:.2f} (of {N})")

    # =========================================================================
    # SECTION 4: Phase-Sensitive 2D-UV Discriminator & 5-Sigma SNR Bounds
    # =========================================================================
    print("\n[SECTION 4] PHASE-SENSITIVE 2D-UV POLARIZATION DISCRIMINATOR & 5-SIGMA SNR BOUNDS")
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
    print(f"  Double-crossed <45,-45,90,0> exact nulling: diag/vib={p_diag_coh:.1e}, FRET={p_fret_coh:.1e}, R2(60deg)={p_r2_coh:+.6f}")

    # Verify Mukamel Eq. (8.40b) and exact J=0, Delta_bi=0 SE-ESA cancellation
    g_m = lambda tf: g_drude_exact_fs(tf, 1000.0, 160.0)
    phi_num = cumulant_phi([(0, 0), (1, 0), (1, 0)], [(1, 0), (1, 0), (0, 0)], 7.0, 25.0, 11.0, g_m)
    phi_muk = np.conj(g_m(7.0)) - g_m(25.0) + np.conj(g_m(11.0)) + np.conj(g_m(32.0)) + g_m(36.0) - np.conj(g_m(43.0))
    assert abs(phi_num - phi_muk) < 1e-13
    # SE vs ESA at J=0, Dbi=0
    Phi_se0 = cumulant_phi([(0, 0), (0, 1), (0, 1)], [(1, 0), (1, 0), (0, 0)], 5.0, 10.0, 5.0, g_m)
    Phi_esa0 = cumulant_phi([(0, 0), (0, 1), (1, 1)], [(1, 0), (1, 0), (1, 0)], 5.0, 10.0, 5.0, g_m)
    se_esa_err = abs(np.exp(-Phi_se0) - np.exp(-Phi_esa0))
    assert se_esa_err < 1e-14
    print(f"  Mukamel R2 identity err={abs(phi_num-phi_muk):.2e}; exact J=0 SE-ESA cancellation err={se_esa_err:.2e}")

    # Non-perturbative HEOM double-crossed coherence propagator C_pol(Tw) = G_{21,21}(Tw) - G_{12,21}(Tw)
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

    def hs_cpol(Jc, dEc, gstar):
        H_S = np.array([[0.5 * dEc, Jc], [Jc, -0.5 * dEc]], dtype=complex) * CM1_TO_RADS * FS
        gam = gstar * CM1_TO_RADS * FS
        I2 = np.eye(2, dtype=complex)
        L = -1j * (np.kron(H_S, I2) - np.kron(I2, H_S.T))
        L[1, 1] -= gam
        L[2, 2] -= gam
        y0 = np.array([0.0, 0.0, 1.0, 0.0], dtype=complex)
        res = expm_multiply(L, y0, start=0.0, stop=300.0, num=601, endpoint=True)
        return res[:, 2] - res[:, 1]

    models_2d = [
        ("Physiol. SB scr (J=10,  lam=1000, tc=160)", heom_cpol(10.0,  0.0, 1000.0, 160.0),          10.0, 1000.0, False),
        ("Physiol. 6D     (J=62.8,lam=1000, tc=160)", heom_cpol(62.82, 0.0, 1000.0, 160.0),          62.82, 1000.0, False),
        ("Physiol. 6D+vib (J=62.8,lam=1000, +1588) ", heom_cpol(62.82, 0.0, 1000.0, 160.0, vib=True),62.82, 1000.0, False),
        ("Conserv. c=0.8  (J=62.8,lam=1000, c=0.8) ", heom_cpol(62.82, 0.0, 1000.0, 160.0, 0.8, (55,4,2,1)), 62.82, 1000.0, False),
        ("Craddock HS     (J=60,  gamma*=50 cm^-1) ", hs_cpol(60.0, 0.0, 50.0),                      60.0,   12.0, True),
        ("Protected 300fs (J=60,  gamma*=17.7)     ", hs_cpol(60.0, 0.0, 17.7),                      60.0,    4.0, True),
    ]

    print("  5-sigma matched-filter minimum diagonal SNR (sampling Tw in [2*tau_FWHM, 300 fs], dTw=5 fs):")
    for tau_fwhm in [7.0, 10.0, 20.0]:
        T_ov = 2.0 * tau_fwhm
        idx_s = np.where((t_2d >= T_ov - 1e-9) & (np.abs((t_2d - T_ov) % 5.0) < 1e-6))[0]
        print(f"    Pulse FWHM = {tau_fwhm:4.1f} fs (T_ov = {T_ov:4.1f} fs, N_T = {len(idx_s)} delays):")
        snr_record = {}
        for name, Cp, Jc, lamc, is_prot in models_2d:
            C_se = 0.80 if is_prot else float(erf((2.0 * Jc + 30.0) / (2.0 * np.sqrt(2.0) * np.sqrt(2.0 * KBT_CM1 * lamc))))
            l2 = float(np.sqrt(np.sum(np.abs(Cp[idx_s])**2)))
            pref_opt = 5.0 / 48.0  # (5/12) * (2/8 Trp dilution) * sin^2(90deg)
            snr_opt = 5.0 / (pref_opt * l2)
            snr_real = 5.0 / (pref_opt * C_se * l2)
            snr_record[name] = (snr_opt, snr_real)
            print(f"      {name:43s} | ||C||_2={l2:.2e} | SNR_min(opt)={snr_opt:8.2e} | SNR_min(real)={snr_real:8.2e}")
        # Verify sharp falsification separation between Craddock/Protected and physiological regimes
        assert snr_record["Craddock HS     (J=60,  gamma*=50 cm^-1) "][1] < 30.0
        assert snr_record["Protected 300fs (J=60,  gamma*=17.7)     "][1] < 20.0
        assert snr_record["Physiol. 6D+vib (J=62.8,lam=1000, +1588) "][1] > 7000.0
        assert snr_record["Physiol. SB scr (J=10,  lam=1000, tc=160)"][1] > 30000.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
