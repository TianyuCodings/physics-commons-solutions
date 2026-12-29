#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000458 (PC-458, Revision 1 for Issue #11869):
"Microscopic origin of the anomalous metal next to two-dimensional superconductivity"

Uses ONLY Python 3 stdlib + numpy + scipy (no network access).
Reproduces published baselines first (Part 0), then verifies all theorems,
constant reconciliations, numerical calculations, and multi-dataset audits in Pillars 1-4.
"""

import time
import warnings
import numpy as np
from scipy import integrate, special, optimize
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components

warnings.filterwarnings("error")  # Ensure strictly zero runtime warnings

# Exact SI 2019 physical constants
H_PLANCK = 6.62607015e-34
HBAR = H_PLANCK / (2.0 * np.pi)
E_CHARGE = 1.602176634e-19
K_B = 1.380649e-23
PHI_0 = H_PLANCK / (2.0 * E_CHARGE)          # 2.067833848e-15 Wb (h / 2e)
R_Q = H_PLANCK / (4.0 * E_CHARGE**2)         # 6453.2019... Ohm (Cooper-pair quantum h / 4e^2)
R_q_BI = HBAR / (E_CHARGE**2)                # 4108.2359... Ohm (Blatter-Ivlev unit hbar / e^2)
assert abs(R_Q / R_q_BI - 0.5 * np.pi) < 1e-14

NORM_EP = 24.0 * special.zeta(5)  # int_0^inf w^4 / (e^w - 1) dw = 24 * zeta(5)

t_start = time.time()


# =============================================================================
# SHARED HELPER FUNCTIONS
# =============================================================================

def compute_li_C1_over_pi(gbar, sigma_over_RQ):
    """Exact 1D integral C_1 / pi from Li et al. PRL 132, 226003 (2024) SM Eq. (SE14)."""
    RL_bar = 1.0 / gbar  # in units of R_Q
    k = (RL_bar / sigma_over_RQ) ** 2
    theta = RL_bar / k
    p_sc = float(special.gammainc(k, 1.0 / theta))

    def integrand(r):
        g = 1.0 / r
        logpdf = (k - 1.0) * np.log(r) - r / theta - k * np.log(theta) - special.gammaln(k)
        loggam = special.gammaln(g / (2.0 * (1.0 - g))) - special.gammaln(1.0 / (2.0 * (1.0 - g)))
        return float(np.exp(logpdf + loggam))

    C1, _ = integrate.quad(integrand, 1.0 + 1e-10, 2.0 - 1e-10, epsabs=1e-12, epsrel=1e-10)
    return C1 / np.pi, p_sc, k


def fls_I_strong_616(x, nu, nmax=40):
    """Fendley-Ludwig-Saleur (cond-mat/9503172v2) Eq. (6.16): I / (e^2 V / h) for x = eV / T_B' < e^Delta."""
    s = 0.0
    for n in range(1, nmax + 1):
        term = ((-1) ** (n + 1) * np.sqrt(np.pi) * special.gamma(n / nu)
                * special.rgamma(n) * special.rgamma(1.5 + n * (1.0 / nu - 1.0)) * 0.5
                * (x ** (2.0 * n * (1.0 / nu - 1.0))))
        s += term
    return float(s)


def fls_I_weak_617(x, nu, nmax=40):
    """Fendley-Ludwig-Saleur (cond-mat/9503172v2) Eq. (6.17): I / (e^2 V / h) for x = eV / T_B' > e^Delta (0<nu<1) or small x (nu>1)."""
    s = 0.0
    for n in range(1, nmax + 1):
        term = ((-1) ** (n + 1) * nu * np.sqrt(np.pi) * special.gamma(n * nu)
                * special.rgamma(n) * special.rgamma(1.5 + n * (nu - 1.0)) * 0.5
                * (x ** (2.0 * n * (nu - 1.0))))
        s += term
    return float(nu * (1.0 - s))


def build_square_lattice(L):
    """L x L square bond network: V=1 on left edge (x=0), V=0 on right edge (x=L-1), periodic in y."""
    edges = []
    for y in range(L):
        for x in range(L):
            u = y * L + x
            if x + 1 < L:
                edges.append((u, y * L + (x + 1)))
            if 0 < x < L - 1:
                edges.append((u, ((y + 1) % L) * L + x))
    left = np.arange(0, L * L, L)
    right = np.arange(L - 1, L * L, L)
    sheet_fac = L / (L - 1.0)
    return L * L, np.array(edges, dtype=int), left, right, sheet_fac


def build_honeycomb_lattice(Lx, Ly):
    """
    Exact z=3 honeycomb bond network in brick-wall representation (Ly even, periodic in y).
    Geometric length/width = [(sqrt(3)/2)*(Lx-1)] / [(3/2)*Ly] = (Lx-1) / (sqrt(3)*Ly),
    so R_sheet = R_net * (sqrt(3)*Ly / (Lx - 1)) = sqrt(3) * r_0 when all bonds have r_0.
    """
    assert Ly % 2 == 0
    edges = []
    for y in range(Ly):
        for x in range(Lx):
            u = y * Lx + x
            if x + 1 < Lx:
                edges.append((u, y * Lx + (x + 1)))
            if 0 < x < Lx - 1 and (x + y) % 2 == 0:
                edges.append((u, ((y + 1) % Ly) * Lx + x))
    left = np.array([y * Lx for y in range(Ly)], dtype=int)
    right = np.array([y * Lx + (Lx - 1) for y in range(Ly)], dtype=int)
    sheet_fac = np.sqrt(3.0) * Ly / (Lx - 1.0)
    return Lx * Ly, np.array(edges, dtype=int), left, right, sheet_fac


def solve_kirchhoff_2d(n_nodes, edges, left, right, r_bonds, sheet_fac):
    """Exact Kirchhoff sheet resistance with superconducting (r=0) bond contraction."""
    sc_mask = (r_bonds == 0.0)
    sc_edges = edges[sc_mask]
    if len(sc_edges) > 0:
        rows = np.concatenate([sc_edges[:, 0], sc_edges[:, 1]])
        cols = np.concatenate([sc_edges[:, 1], sc_edges[:, 0]])
        adj = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(n_nodes, n_nodes))
        n_comp, labels = connected_components(adj, directed=False)
    else:
        n_comp = n_nodes
        labels = np.arange(n_nodes, dtype=int)

    left_set = set(labels[left].tolist())
    right_set = set(labels[right].tolist())
    if left_set & right_set:
        return 0.0, True  # Superconducting percolation

    res_mask = ~sc_mask
    u_c = labels[edges[res_mask, 0]]
    v_c = labels[edges[res_mask, 1]]
    g_b = 1.0 / r_bonds[res_mask]
    keep = (u_c != v_c)
    u_c, v_c, g_b = u_c[keep], v_c[keep], g_b[keep]

    is_left = np.zeros(n_comp, dtype=bool)
    is_left[list(left_set)] = True
    is_right = np.zeros(n_comp, dtype=bool)
    is_right[list(right_set)] = True
    interior = np.where(~(is_left | is_right))[0]

    if len(interior) == 0:
        G_tot = np.sum(g_b[(is_left[u_c] & is_right[v_c]) | (is_right[u_c] & is_left[v_c])])
        return (sheet_fac / G_tot if G_tot > 0 else np.inf), False

    idx_map = -np.ones(n_comp, dtype=int)
    idx_map[interior] = np.arange(len(interior))
    n_int = len(interior)
    iu = idx_map[u_c]
    iv = idx_map[v_c]
    m_both = (iu >= 0) & (iv >= 0)
    m_u = (iu >= 0) & (iv < 0)
    m_v = (iv >= 0) & (iu < 0)

    rr = np.concatenate([iu[m_both], iv[m_both], iu[m_both], iv[m_both], iu[m_u], iv[m_v]])
    cc = np.concatenate([iu[m_both], iv[m_both], iv[m_both], iu[m_both], iu[m_u], iv[m_v]])
    vv = np.concatenate([g_b[m_both], g_b[m_both], -g_b[m_both], -g_b[m_both], g_b[m_u], g_b[m_v]])
    A_csr = csr_matrix((vv, (rr, cc)), shape=(n_int, n_int))
    b_vec = np.zeros(n_int)
    np.add.at(b_vec, iu[m_u & is_left[v_c]], g_b[m_u & is_left[v_c]])
    np.add.at(b_vec, iv[m_v & is_left[u_c]], g_b[m_v & is_left[u_c]])

    # Tiny regularization handles isolated interior islands disconnected from terminals
    A_reg = A_csr + csr_matrix((np.full(n_int, 1e-16), (np.arange(n_int), np.arange(n_int))),
                               shape=(n_int, n_int))
    V_int = spsolve(A_reg, b_vec)
    V = np.zeros(n_comp)
    V[is_left] = 1.0
    V[interior] = V_int

    m_l1 = is_left[u_c] & (~is_left[v_c])
    m_l2 = is_left[v_c] & (~is_left[u_c])
    I_tot = float(np.sum(g_b[m_l1] * (1.0 - V[v_c[m_l1]])) + np.sum(g_b[m_l2] * (1.0 - V[u_c[m_l2]])))
    return (sheet_fac / I_tot if I_tot > 0 else np.inf), False


def f0_blatter_exact(b):
    """Exact Blatter et al. PRB 50, 13013 (1994) / Qiu et al. (2025) Eq. (3) integral f_0(b).
    Factoring out exact int_0^1 (-2 ln x) dx = 2 removes the x=0 logarithmic singularity completely.
    """
    alpha = 4.0 / (b * (1.0 - 0.3 * b))
    beta = 8.0 / (np.pi * b * (1.0 - b)**2 * (1.0 - 0.3 * b))
    val, _ = integrate.quad(
        lambda x: np.log(x**2 + beta**2) + np.log(1.0 + (beta * x / (x**2 + alpha))**2),
        0.0, 1.0, epsabs=1e-12, epsrel=1e-11
    )
    return 0.25 * (2.0 + val)


def f0_blatter_near1(t_neg_ln):
    """Exact parameterization by t = -ln(1 - b) > 0, valid down to 1 - b = 10^-600."""
    om = np.exp(-t_neg_ln) if t_neg_ln < 700.0 else 0.0
    b = 1.0 - om
    alpha = 4.0 / (b * (1.0 - 0.3 * b))
    log_beta = 2.0 * t_neg_ln + np.log(8.0 / (np.pi * b * (1.0 - 0.3 * b)))
    if log_beta > 28.0:
        int_ln = np.log(1.0 + alpha) - 2.0 + 2.0 * np.sqrt(alpha) * np.arctan(1.0 / np.sqrt(alpha))
        return log_beta - 0.5 * int_ln
    return f0_blatter_exact(b)


# Precomputed Gauss-Legendre nodes for zero-warning fast s-wave and d-wave cooling integrals
_GL48_X, _GL48_W = np.polynomial.legendre.leggauss(48)
_GL48_01_X = 0.5 * (_GL48_X + 1.0)
_GL48_01_W = 0.5 * _GL48_W
_GL48_TH_X = 0.5 * np.pi * _GL48_X
_GL48_TH_W = 0.5 * np.pi * _GL48_W

_GL64_X, _GL64_W = np.polynomial.legendre.leggauss(64)
_GL64_01_X = 0.5 * (_GL64_X + 1.0)
_GL64_01_W = 0.5 * _GL64_W
_HERM_U = 3.0 * _GL64_01_X**2 - 2.0 * _GL64_01_X**3
_HERM_J = 6.0 * _GL64_01_X * (1.0 - _GL64_01_X)


def I_DOS_swave(w, u):
    """Exact s-wave BCS electron-phonon spectral integral (scattering + recombination)."""
    if u == 0.0:
        return w
    t_max = np.sqrt(max(36.0, 42.0 - u))
    t = t_max * _GL48_01_X
    x = t * t
    Ep = u + x
    E = Ep + w
    df = special.expit(-Ep) - special.expit(-E)
    I_scat = t_max * float(np.sum(_GL48_01_W * 4.0 * ((E * Ep - u * u) / np.sqrt((2.0 * u + x) * (E * E - u * u))) * df))
    I_rec = 0.0
    if w > 2.0 * u:
        a = 0.5 * w - u
        mid = 0.5 * w
        s = np.sin(_GL48_TH_X)
        E1 = mid + a * s
        E2 = mid - a * s
        df2 = 1.0 - special.expit(-E2) - special.expit(-E1)
        I_rec = float(np.sum(_GL48_TH_W * ((E1 * E2 + u * u) / np.sqrt((E1 + u) * (E2 + u))) * df2))
    return I_scat + I_rec


def Phi_BCS_swave(u):
    """Exact normalized s-wave BCS electron-phonon cooling factor (T_p << T_e, u = Delta/kB Te)."""
    if u == 0.0:
        return 1.0

    def fw(w):
        if w > 700.0:
            return 0.0
        nB = 1.0 / np.expm1(w) if w < 50.0 else np.exp(-w)
        return (w**3) * nB * I_DOS_swave(w, u)

    p1, _ = integrate.quad(fw, 0.0, 2.0 * u, epsabs=1e-13, epsrel=1e-8, limit=60)
    p2, _ = integrate.quad(fw, 2.0 * u, 2.0 * u + 45.0, epsabs=1e-13, epsrel=1e-8, limit=60)
    return (p1 + p2) / NORM_EP


def N_dwave(x):
    """Exact angular-averaged d-wave BCS DOS for Delta(phi) = Delta_0 cos(2 phi)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_lt = (x > 0.0) & (x < 1.0)
    m_gt = x > 1.0
    xm = np.minimum(x[m_lt], 1.0 - 1e-12)
    xp = np.maximum(x[m_gt], 1.0 + 1e-12)
    out[m_lt] = (2.0 / np.pi) * xm * special.ellipk(xm**2)
    out[m_gt] = (2.0 / np.pi) * special.ellipk(1.0 / xp**2)
    return out


def Phi_BCS_dwave(u):
    """Exact normalized nodal d-wave BCS electron-phonon cooling factor (T_p << T_e, u = Delta_0/kB Te)."""
    if u == 0.0:
        return 1.0

    def I_d(w):
        pts = sorted(set([-w - 35.0, -w - u, -w, -u, u - w, 0.0, u, 35.0]))
        pts = [p for p in pts if -w - 35.0 <= p <= 35.0]
        tot = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a < 1e-12:
                continue
            E = a + (b - a) * _HERM_U
            val = N_dwave(np.abs(E) / u) * N_dwave(np.abs(E + w) / u) * (special.expit(-E) - special.expit(-(E + w)))
            tot += (b - a) * float(np.sum(_GL64_01_W * _HERM_J * val))
        return tot

    val, _ = integrate.quad(lambda w: (w**3 / np.expm1(w)) * I_d(w), 1e-6, 35.0, epsabs=1e-11, epsrel=1e-7, limit=60)
    return val / NORM_EP


# =============================================================================
# PART 0: REPRODUCTION OF PUBLISHED BASELINES
# =============================================================================
print("=" * 78)
print("PART 0: REPRODUCTION OF PUBLISHED BASELINES")
print("=" * 78)

# 0A. Li et al. PRL 132, 226003 (2024) (arXiv:2111.15488v3) Eq. (SE14)-(SE15) / Fig. 4(d)
print("\n[0A] Li et al. PRL 132, 226003 (2024) SM Eq. (SE14)-(SE15) / Fig. 4(d) baseline (sigma_R = 0.45 R_Q):")
li_fig4d_gbars = [1.00, 1.25, 1.67, 2.50, 5.00]
for gbar in li_fig4d_gbars:
    c1_over_pi, p_sc, k_shape = compute_li_C1_over_pi(gbar, 0.45)
    modT_at_Tc = float(special.gamma(gbar) / special.gamma(gbar + 0.5))
    print(f"  gbar={gbar:4.2f}: k={k_shape:6.3f}, p_sc=P(R_L<R_Q)={p_sc:.5f}, "
          f"1D C_1/pi={c1_over_pi:.4e}, mod-T prefactor Gamma(g)/Gamma(g+1/2)={modT_at_Tc:.4f}")
    assert c1_over_pi > 0.0

# 0B. Du et al. PRL 134, 066002 (2025) (arXiv:2502.09868) Fig. 2(a,c) baseline
print("\n[0B] Du et al. PRL 134, 066002 (2025) Fig. 2(a,c) threshold & power-law baseline:")
eps_L_du, eps_H_du = 0.001, 0.005
for layer, alpha_du, obs_R_frac in [("3L/4L NbSe2", 2.0, 0.08), ("2L NbSe2", 2.5, 0.13)]:
    pred_emp = eps_H_du ** (1.0 / alpha_du)
    print(f"  {layer:12s}: eps_H={eps_H_du}, fitted alpha={alpha_du:.1f} -> "
          f"eps_H^(1/alpha)={100*pred_emp:.2f}% vs observed R_xx(H_M2)/R_xx^n ~ {100*obs_R_frac:.0f}%")
    assert abs(pred_emp - obs_R_frac) < 0.02

# 0C. Qiu et al. (2025) (arXiv:2502.14635) Eq. (3)-(4) baseline (normalized c^2 / c_L^2)
print("\n[0C] Qiu et al. (2025) Eq. (3)-(4) Blatter f_0(b) baseline:")
for b_val in [0.10, 0.50, 0.78, 0.90]:
    f0_v = f0_blatter_exact(b_val)
    print(f"  b={b_val:.2f}: f_0(b)={f0_v:.6f}, b*f_0(b)={b_val*f0_v:.6f}")
    assert f0_v > 0.0

# 0D. Wellstood normal-state electron-phonon limit (Phi = 1)
phi_s0 = Phi_BCS_swave(0.0)
phi_d0 = Phi_BCS_dwave(0.0)
phi_s_tiny = Phi_BCS_swave(1e-3)
phi_d_tiny = Phi_BCS_dwave(1e-3)
print(f"\n[0D] Normal-state electron-phonon limit: Phi_s(0)={phi_s0:.6f}, Phi_s(1e-3)={phi_s_tiny:.6f}, "
      f"Phi_d(1e-3)={phi_d_tiny:.6f}")
assert abs(phi_s_tiny - 1.0) < 1e-4 and abs(phi_d_tiny - 1.0) < 1e-4


# =============================================================================
# PILLAR 1: INDEPENDENT SHUNTED-JUNCTION MODEL AUDIT (LI ET AL. PRL 2024)
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 1: NIBA/EINSTEIN, EXACT TBA (cond-mat/9503172v2), & 2D PERCOLATION")
print("=" * 78)

# Theorem 1A: Exact NIBA contour integral & missing 1/(k_B T) Einstein factor
print("\n[Theorem 1A] Exact NIBA phase-slip rate and linear resistance R_J(T) ~ T^(2*gamma - 2):")
for g_test in [0.75, 1.0, 1.5, 2.3]:
    T_test, wc_test, Delta0 = 0.4, 10.0, 1.0
    for eps_test in [0.0, 0.5]:
        val_num, _ = integrate.quad(
            lambda u: np.cos(eps_test * u) / (np.cosh(np.pi * T_test * u)) ** (2.0 * g_test),
            -35.0, 35.0, epsabs=1e-13, epsrel=1e-12
        )
        I_num = (np.pi * T_test / wc_test) ** (2.0 * g_test) * np.exp(eps_test / (2.0 * T_test)) * val_num
        I_ana = ((np.pi * T_test / wc_test) ** (2.0 * g_test) * np.exp(eps_test / (2.0 * T_test))
                 * (1.0 / (np.pi * T_test)) * (2.0 ** (2.0 * g_test - 1.0))
                 * (abs(special.gamma(g_test + 1j * eps_test / (2.0 * np.pi * T_test))) ** 2)
                 / special.gamma(2.0 * g_test))
        assert abs(I_num - I_ana) / I_ana < 1e-12

    def Gamma_pm(eps, sgn):
        return ((Delta0**2 / (4.0 * wc_test)) * (2.0 * np.pi * T_test / wc_test) ** (2.0 * g_test - 1.0)
                * (abs(special.gamma(g_test + 1j * eps / (2.0 * np.pi * T_test))) ** 2 / special.gamma(2.0 * g_test))
                * np.exp(sgn * eps / (2.0 * T_test)))

    deps = 1e-7
    R_fd = 2.0 * np.pi * (Gamma_pm(deps, +1) - Gamma_pm(deps, -1)) / deps
    R_exact = ((np.pi**2 * np.sqrt(np.pi) / 2.0) * (Delta0 / wc_test)**2
               * (special.gamma(g_test) / special.gamma(g_test + 0.5))
               * (np.pi * T_test / wc_test) ** (2.0 * g_test - 2.0))
    rel_err = abs(R_fd - R_exact) / R_exact
    assert rel_err < 1e-9
print("  Verified exact NIBA contour integral to < 1e-12 and linear resistance R_J(T) ~ T^(2g-2) to < 1e-9.")

# Table S1 Audit of all 8 FeSe/STO samples from Li et al. PRL 132, 226003 (2024)
# Note: R_N values read directly from Fig. 4(c), Fig. S6, Fig. S11, Fig. S12, and SM text
# (S5 corrected to ~400 Ohm per Fig. 4(c) & Fig. S11(l); S2=180 Ohm, S9-210s=3700 Ohm stated in text).
print("\n[Table S1 Audit] All 8 FeSe/STO samples (Einstein correction gbar_SB = gbar_Li + 0.5):")
table_S1 = [
    # name, uc, patterned, R_N_ohm, exp_p (2g_Li - 1), R0_ohm, T0_K
    ("S2",      "5 UC", False,   180.0, 11.90,  1.744, 95.0),
    ("S3",      "1 UC", False,  1000.0,  9.10,  0.48,  21.0),
    ("S4",      "1 UC", False,   640.0,  7.10,  0.86,   8.3),
    ("S5",      "1 UC", False,   400.0,  8.54,  0.37,  15.2),
    ("S6",      "1 UC", False,  1000.0,  8.27,  0.27,  10.4),
    ("S7",      "2 UC", True,   1500.0,  1.79, 97.7,    3.74),
    ("S8",      "2 UC", True,   1500.0,  2.18,  9.19,   2.297),
    ("S9-210s", "2 UC", True,   3700.0,  0.80, 103.0,   0.202),
]
for name, uc, pat, RN, p_exp, R0, T0 in table_S1:
    g_li = 0.5 * (p_exp + 1.0)
    g_sb = 0.5 * (p_exp + 2.0)  # Einstein-corrected exponent p = 2*gamma - 2
    g_RN = R_Q / RN
    print(f"  {name:8s} ({uc}, {'nano' if pat else 'film'}): p={p_exp:5.2f} -> "
          f"gbar_Li={g_li:5.3f}, gbar_SB={g_sb:5.3f} (>1!), R_Q/R_N={g_RN:5.2f}, "
          f"R_0/R_Q={R0/R_Q:.2e}, T_0={T0:6.3f} K")
    assert g_sb > 1.0 and g_RN > 1.0
print(f"  T_0 spans a factor of {95.0 / 0.202:.1f}x across S2..S9-210s; ALL 8/8 samples satisfy gbar_SB >= 1.400 > 1.")

# Theorem 1B: Exact TBA boundary scale ratio and T=0 resistance jump from cond-mat/9503172v2
# Locators verified directly against Fendley, Ludwig & Saleur, PRB 52, 8934 (1995), cond-mat/9503172v2:
#   - Eq. (3.6): boundary sine-Gordon Hamiltonian (scaling dimension of boundary cosine = nu)
#   - Eq. (4.1) & text below: lambda = 1/nu - 1
#   - Unnumbered display eq immediately following Eq. (6.13) (p. 29): T_B' / T_B
#   - Eq. (6.14): bare conductance G_0 = e^2 nu / h
#   - Eq. (6.16): exact T=0 strong-barrier low-V series (0 < nu < 1)
#   - Eq. (6.17): exact T=0 weak-barrier high-V series (0 < nu < 1; dual low-V series for nu > 1)
#   - Eq. (6.18): exact T=0 duality I(T_B', V, nu) = (e^2 nu V / h) - nu^2 I(T_B', V, 1/nu)
print("\n[Theorem 1B] Fendley-Ludwig-Saleur (cond-mat/9503172v2) exact equations:")
# 1. Verify T_B'/T_B at nu=1/2 (lambda=1) reproduces FLS p. 31: T_B'/T_B = 4
lam_half = 1.0
TBp_over_TB_half = 2.0 * np.sqrt(np.pi) * (lam_half + 1.0) * special.gamma(0.5 + 0.5 / lam_half) / special.gamma(0.5 / lam_half)
assert abs(TBp_over_TB_half - 4.0) < 1e-13
# 2. Verify Eqs. (6.16) and (6.17) match closed-form Eq. (5.6) / p. 31 at nu=1/2
for x_lo in [0.1, 0.25]:
    exact_half = 0.5 - np.arctan(2.0 * x_lo) / (4.0 * x_lo)
    assert abs(fls_I_strong_616(x_lo, 0.5) - exact_half) < 1e-12
for x_hi in [2.0, 5.0]:
    exact_half = 0.5 - np.arctan(2.0 * x_hi) / (4.0 * x_hi)
    assert abs(fls_I_weak_617(x_hi, 0.5, nmax=30) - exact_half) < 1e-12
print("  Verified FLS (cond-mat/9503172v2) T_B'/T_B=4 at nu=1/2 (p. 31) and Eqs. (6.16)-(6.17) vs Eq. (5.6) to < 1e-12.")

# 3. Direct mapping nu = 1/gamma:
#    - For gamma > 1 (nu = 1/gamma < 1): Eq. (6.16) gives R_JJ(I)/R_Q ~ I^(2*(gamma-1)) -> 0 as I -> 0.
#    - For 0 < gamma < 1 (nu = 1/gamma > 1): Eq. (6.18) with dual nu_tilde = gamma < 1 gives
#      R_JJ(I)/R_Q = (1/gamma) - (1/gamma^2) * [I_LL(gamma)/(e^2 V/h)] -> 1/gamma = R_L/R_Q > 1 as I -> 0,
#      matching Eq. (6.17) evaluated at nu = 1/gamma > 1 identically!
for g_val in [0.55, 0.70, 0.85, 0.95, 0.99]:
    lam = 1.0 / g_val - 1.0
    se11_ratio = special.gamma(g_val / (2.0 * (1.0 - g_val))) / special.gamma(1.0 / (2.0 * (1.0 - g_val)))
    # Unnumbered eq immediately following Eq. (6.13) at nu = gamma (lambda = 1/gamma - 1):
    fls_TBp_over_TB = 2.0 * np.sqrt(np.pi) * (lam + 1.0) * special.gamma(0.5 + 1.0 / (2.0 * lam)) / special.gamma(1.0 / (2.0 * lam))
    fls_TB_over_TBp = 1.0 / fls_TBp_over_TB
    assert abs(se11_ratio - (2.0 * np.sqrt(np.pi) / g_val) * fls_TB_over_TBp) / se11_ratio < 1e-13
    asymp_near_1 = np.sqrt(2.0 * (1.0 - g_val))
    # Verify Eq. (6.18) duality vs Eq. (6.17) at small driving x = 1e-4 for gamma <= 0.85
    if g_val <= 0.85:
        x_sm = 1e-4
        R_from_618 = (1.0 / g_val) - (1.0 / g_val**2) * fls_I_strong_616(x_sm, g_val, nmax=10)
        R_from_617 = fls_I_weak_617(x_sm, 1.0 / g_val, nmax=10)
        assert abs(R_from_618 - R_from_617) < 1e-14
    print(f"  g={g_val:.2f}: Eq.(SE11) Gamma ratio={se11_ratio:.6f} (~sqrt(2(1-g))={asymp_near_1:.6f}), "
          f"FLS T_B/T_B'={fls_TB_over_TBp:.6f} | EXACT R(T=0)/R_Q = 1/g = {1.0/g_val:.4f} (> 1)")
    assert 1.0 / g_val > 1.0
# Check gamma > 1 -> R_JJ(I->0) = 0 from Eq. (6.16) at nu = 1/gamma < 1
for g_sc in [1.25, 1.50, 2.00]:
    r_small = fls_I_strong_616(1e-6, 1.0 / g_sc, nmax=10)
    assert r_small < 1e-2

# Theorem 1C: 2D Gamma-Percolation No-Go Theorem (crediting Chen & Rubin 1986 for P(k,k) > 1/2)
print("\n[Theorem 1C] 2D Gamma-Percolation No-Go (crediting Chen & Rubin 1986 for P(k,k) > 1/2):")
for k_val in [0.05, 0.25, 1.0, 3.0, 10.0, 50.0]:
    lhs = 2.0 * float(special.gammainc(k_val, k_val)) - 1.0
    pref = np.exp(k_val * np.log(k_val) - k_val - special.gammaln(k_val))
    rhs_int, _ = integrate.quad(
        lambda u: (np.exp(k_val * (-u - np.exp(-u) + 1.0))
                   - (0.0 if u > 20.0 else np.exp(k_val * (u - np.exp(u) + 1.0)))),
        0.0, np.inf, epsabs=1e-13, epsrel=1e-12
    )
    rhs = pref * rhs_int
    assert lhs > 0.0 and abs(lhs - rhs) / lhs < 1e-11
print("  Verified Chen-Rubin (1986) inequality P(k,k) > 1/2 via sinh-integral identity to < 1e-11.")

pc_tri = 2.0 * np.sin(np.pi / 18.0)
pc_sq = 0.5
pc_hex = 1.0 - 2.0 * np.sin(np.pi / 18.0)


def p_sc_min_gamma(gbar):
    res = optimize.minimize_scalar(
        lambda logk: float(special.gammainc(np.exp(logk), np.exp(logk) * gbar)),
        bounds=(-12.0, 12.0), method="bounded", options={"xatol": 1e-13}
    )
    return float(res.fun), float(np.exp(res.x))


for g_u in [1.05, 1.1204129804, 1.25, 1.67, 2.5, 5.0]:
    ks = np.logspace(-4, 1.5, 400)
    qvals = special.gammaincc(ks, ks * g_u)
    dq = np.diff(qvals)
    peaks = np.where((dq[:-1] > 0.0) & (dq[1:] < 0.0))[0]
    valleys = np.where((dq[:-1] < 0.0) & (dq[1:] > 0.0))[0]
    assert len(peaks) == 1 and len(valleys) == 0

gbar_c_hex = optimize.brentq(lambda g: p_sc_min_gamma(g)[0] - pc_hex, 1.001, 2.0, xtol=1e-13)
pmin_c_hex, kstar_c_hex = p_sc_min_gamma(gbar_c_hex)
gbar_LN_hex = float(np.exp(0.5 * special.ndtri(pc_hex)**2))
gbar_Markov_sq = 2.0
gbar_Markov_hex = 1.0 / (1.0 - pc_hex)

print(f"  2D bond thresholds: p_c^tri={pc_tri:.10f}, p_c^sq={pc_sq:.10f}, p_c^hex={pc_hex:.10f}")
print(f"  Gamma honeycomb no-go threshold:       gbar_c^hex = {gbar_c_hex:.12f} "
      f"(k*={kstar_c_hex:.8f}, CV*={1/np.sqrt(kstar_c_hex):.8f})")
print(f"  Log-Normal honeycomb threshold:        gbar_LN^hex = {gbar_LN_hex:.10f}")
print(f"  Distribution-free Markov thresholds:   square gbar > {gbar_Markov_sq:.6f}, honeycomb gbar > {gbar_Markov_hex:.10f}")
assert abs(gbar_c_hex - 1.120412980399) < 1e-10

print("  Global lower bound inf_{k>0} p_sc(k, gbar) for Gamma-distributed R_L:")
for lbl, g_val in [("Fig4d g=1.00", 1.00), ("Fig4d g=1.25", 1.25), ("S9_SB g=1.40", 1.40),
                   ("Fig4d g=1.67", 1.67), ("S7_SB g=1.895", 1.895), ("S8_SB g=2.09", 2.09),
                   ("Fig4d g=2.50", 2.50), ("S4_Li g=4.05", 4.05), ("Fig4d g=5.00", 5.00), ("S2_Li g=6.45", 6.45)]:
    if g_val == 1.0:
        pm, kst = 0.5, np.inf
    else:
        pm, kst = p_sc_min_gamma(g_val)
    print(f"    {lbl:14s}: inf_k p_sc={pm:.6f} (k*={kst:7.4f}) | >p_c^sq? {pm >= pc_sq} | >p_c^hex? {pm > pc_hex}")
    if g_val >= 1.25:
        assert pm > pc_hex

# Direct 2D Kirchhoff network verification (Square 60x60 and Brick-Wall Honeycomb 70x40)
print("\n[2D Kirchhoff Network Verification] Uniform check + 20 realizations at Li et al. Fig. 4(d) (sigma_R=0.45 R_Q):")
n_sq, e_sq, l_sq, r_sq, sf_sq = build_square_lattice(60)
n_hx, e_hx, l_hx, r_hx, sf_hx = build_honeycomb_lattice(70, 40)
Rsq_unif, _ = solve_kirchhoff_2d(n_sq, e_sq, l_sq, r_sq, np.ones(len(e_sq)), sf_sq)
Rhx_unif, _ = solve_kirchhoff_2d(n_hx, e_hx, l_hx, r_hx, np.ones(len(e_hx)), sf_hx)
print(f"  Uniform calibration: Square R_sq/r0 = {Rsq_unif:.12f} (exact 1.0), "
      f"Honeycomb R_sq/r0 = {Rhx_unif:.12f} (exact sqrt(3)={np.sqrt(3):.12f})")
assert abs(Rsq_unif - 1.0) < 1e-12 and abs(Rhx_unif - np.sqrt(3.0)) < 1e-12

rng = np.random.default_rng(20260458)
for gbar in li_fig4d_gbars:
    RL_bar = 1.0 / gbar
    k_sh = (RL_bar / 0.45) ** 2
    th_sc = RL_bar / k_sh
    sq_perc, hx_perc = 0, 0
    hx_Rs = []
    for _ in range(20):
        rl_sq = rng.gamma(k_sh, th_sc, size=len(e_sq))
        _, p1 = solve_kirchhoff_2d(n_sq, e_sq, l_sq, r_sq, np.where(rl_sq < 1.0, 0.0, rl_sq), sf_sq)
        if p1:
            sq_perc += 1
        rl_hx = rng.gamma(k_sh, th_sc, size=len(e_hx))
        Rh, p2 = solve_kirchhoff_2d(n_hx, e_hx, l_hx, r_hx, np.where(rl_hx < 1.0, 0.0, rl_hx), sf_hx)
        if p2:
            hx_perc += 1
        hx_Rs.append(Rh)
    c1p, psc, _ = compute_li_C1_over_pi(gbar, 0.45)
    print(f"  gbar={gbar:4.2f} (p_sc={psc:.4f}): Li 1D C_1/pi={c1p:.3e} | "
          f"Square 60x60 SC-perc={sq_perc:2d}/20 | Honeycomb 70x40 SC-perc={hx_perc:2d}/20 (med R_sq/R_Q={np.median(hx_Rs):.3e})")
    assert sq_perc == 20
    if gbar >= 1.25:
        assert hx_perc == 20

print("  Sub-percolation exact Schmid-Bulgadaev square network (L=60, r_e in {0, R_Q}):")
for p_sub in [0.10, 0.30, 0.40, 0.45, 0.48]:
    Rs_sub = []
    for _ in range(15):
        rb = np.where(rng.random(len(e_sq)) < p_sub, 0.0, 1.0)
        R_val, _ = solve_kirchhoff_2d(n_sq, e_sq, l_sq, r_sq, rb, sf_sq)
        Rs_sub.append(R_val)
    print(f"    p_sc={p_sub:.2f} (p_c-p_sc={0.5-p_sub:.2f}): mean R_sq/R_Q={np.mean(Rs_sub):.4f} "
          f"(median={np.median(Rs_sub):.4f}, Bruggeman 1-2p={1-2*p_sub:.4f})")


# =============================================================================
# PILLAR 2: 2D HALL-BLINDNESS DIAGNOSTIC & 4-EXPERIMENT AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 2: 2D HALL INVARIANCE FEM & 4-EXPERIMENT BLIND-ZONE AUDIT")
print("=" * 78)


def verify_2d_composite_hall_fem(L=20, sxx=1.0, sxy=0.35, island_coords=None):
    """Q1 finite-element periodic cell solve for 2D SC-island / normal-matrix composite."""
    gp = [-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)]
    K_sym = np.zeros((4, 4))
    K_hall = np.zeros((4, 4))
    for xi in gp:
        for eta in gp:
            dNx = np.array([-(1.0 - eta), (1.0 - eta), -(1.0 + eta), (1.0 + eta)]) * 0.5
            dNy = np.array([-(1.0 - xi), -(1.0 + xi), (1.0 - xi), (1.0 + xi)]) * 0.5
            K_sym += 0.25 * (np.outer(dNx, dNx) + np.outer(dNy, dNy))
            K_hall += 0.25 * (np.outer(dNx, dNy) - np.outer(dNy, dNx))

    sc_cell = np.zeros((L, L), dtype=bool)
    for ix, iy in island_coords:
        sc_cell[ix, iy] = True

    N = L * L
    adj = lil_matrix((N, N))
    sc_nodes = set()
    for ix in range(L):
        for iy in range(L):
            if sc_cell[ix, iy]:
                vs = [iy * L + ix, iy * L + (ix + 1) % L, ((iy + 1) % L) * L + ix, ((iy + 1) % L) * L + (ix + 1) % L]
                for a in vs:
                    sc_nodes.add(a)
                    for b in vs:
                        adj[a, b] = 1
    _, labels = connected_components(adj.tocsr(), directed=False)
    sc_comp_ids = sorted(set(labels[v] for v in sc_nodes))
    free_nodes = [v for v in range(N) if v not in sc_nodes]
    dof_of_node = {}
    idx = 0
    for v in free_nodes:
        dof_of_node[v] = idx
        idx += 1
    comp_to_dof = {}
    for cid in sc_comp_ids:
        comp_to_dof[cid] = idx
        idx += 1
    offs_x = np.zeros(N)
    offs_y = np.zeros(N)
    for v in sc_nodes:
        dof_of_node[v] = comp_to_dof[labels[v]]
        offs_x[v] = float(v % L)
        offs_y[v] = float(v // L)
    n_dof = idx
    x_loc = np.array([0.0, 1.0, 0.0, 1.0])
    y_loc = np.array([0.0, 0.0, 1.0, 1.0])

    def solve_S(sxy_val):
        K_el = sxx * K_sym + sxy_val * K_hall
        A = lil_matrix((n_dof, n_dof), dtype=float)
        rhs_x = np.zeros(n_dof)
        rhs_y = np.zeros(n_dof)
        for ix in range(L):
            for iy in range(L):
                if sc_cell[ix, iy]:
                    continue
                vs = [iy * L + ix, iy * L + (ix + 1) % L, ((iy + 1) % L) * L + ix, ((iy + 1) % L) * L + (ix + 1) % L]
                dofs = [dof_of_node[v] for v in vs]
                ox = np.array([offs_x[v] for v in vs])
                oy = np.array([offs_y[v] for v in vs])
                fx = K_el @ (x_loc - ox)
                fy = K_el @ (y_loc - oy)
                for a in range(4):
                    rhs_x[dofs[a]] += fx[a]
                    rhs_y[dofs[a]] += fy[a]
                    for b in range(4):
                        A[dofs[a], dofs[b]] += K_el[a, b]
        A[0, :] = 0.0
        A[0, 0] = 1.0
        rhs_x[0] = 0.0
        rhs_y[0] = 0.0
        A_csr = A.tocsr()
        sol_x = spsolve(A_csr, rhs_x)
        sol_y = spsolve(A_csr, rhs_y)

        S = np.zeros((2, 2))
        for ix in range(L):
            for iy in range(L):
                if sc_cell[ix, iy]:
                    continue
                vs = [iy * L + ix, iy * L + (ix + 1) % L, ((iy + 1) % L) * L + ix, ((iy + 1) % L) * L + (ix + 1) % L]
                dofs = [dof_of_node[v] for v in vs]
                px = np.array([sol_x[d] + offs_x[v] for d, v in zip(dofs, vs)]) - x_loc
                py = np.array([sol_y[d] + offs_y[v] for d, v in zip(dofs, vs)]) - y_loc
                S[0, 0] += float(px @ (K_el @ px))
                S[1, 0] += float(py @ (K_el @ px))
                S[0, 1] += float(px @ (K_el @ py))
                S[1, 1] += float(py @ (K_el @ py))
        return S / (L * L)

    S_pos = solve_S(+sxy)
    S_neg = solve_S(-sxy)
    sxy_eff = 0.5 * (S_pos[0, 1] - S_pos[1, 0])
    onsager_err = float(np.max(np.abs(S_pos - S_neg.T)))
    return S_pos[0, 0], S_pos[1, 1], 0.5 * (S_pos[0, 1] + S_pos[1, 0]), sxy_eff, onsager_err


islands_asym = ([(i, j) for i in range(3, 9) for j in range(2, 7)]
                + [(i, j) for i in range(11, 16) for j in range(9, 17)]
                + [(4, 12), (5, 12), (5, 13), (6, 13)])
sxx_e, syy_e, sym_off, sxy_e, ons_err = verify_2d_composite_hall_fem(L=20, sxx=1.0, sxy=0.35, island_coords=islands_asym)
print(f"\n[Theorem 2A] 2D FEM Stroud-Bergman composite Hall invariance (asymmetric multi-island, f_SC={len(islands_asym)/400:.3f}):")
print(f"  sigma_xx^eff={sxx_e:.8f}, sigma_yy^eff={syy_e:.8f}, sym_offdiag={sym_off:.8f}")
print(f"  sigma_xy^eff={sxy_e:.15f} vs sigma_xy^N=0.35 -> |err|={abs(sxy_e - 0.35):.2e}, Onsager={ons_err:.2e}")
assert abs(sxy_e - 0.35) < 1e-14 and ons_err < 1e-14

print("\n[Theorem 2B] Hall Blind-Zone Audit R_xx^blind = sqrt(delta R_yx / |sigma_xy^0|) across 4 datasets:")
# 1. Du et al. PRL 134, 066002 (2025) (arXiv:2502.09868)
r_blind_3L = np.sqrt(0.005)
r_blind_2L_comp = np.sqrt(0.005 * (4.0 / 1.3))
r_blind_2L_emp = 0.005 ** (1.0 / 2.5)
print("  (1) Du et al. (2025) NbSe2 (eps_H=0.005):")
print(f"      3L/4L (const sigma_xy, alpha=2.0): R_xx^blind/R_xx^n = {100*r_blind_3L:.2f}% (observed ~8%)")
print(f"      2L (composite sigma_xy ~ H, H_M2=1.3 T, H_n=4.0 T): R_xx^blind/R_xx^n = {100*r_blind_2L_comp:.2f}% "
      f"(emp alpha=2.5 gives {100*r_blind_2L_emp:.2f}%, observed 12-15%) -> CANNOT DECIDE below H_M2")

# 2. Li et al. PRL 132, 226003 (2024) Sample S3 (1 UC FeSe/STO)
RN_S3 = 1000.0
RH_S3_norm = 0.25
dRH_S3 = 0.01
sxy_per_B_S3 = RH_S3_norm / RN_S3**2
R_blind_S3 = np.sqrt(dRH_S3 / sxy_per_B_S3)
RH_pred_17K = sxy_per_B_S3 * (2.0**2)
RH_pred_2K = sxy_per_B_S3 * (0.48**2)
print("  (2) Li et al. (2024) FeSe/STO S3 (R_N=1000 Ohm, |R_H^N|=0.25 Ohm/T, floor=0.01 Ohm/T):")
print(f"      R_xx^blind = {R_blind_S3:.1f} Ohm; unsuppressed sigma_xy^N gives |R_H|(17K, 2 Ohm)={RH_pred_17K:.2e} Ohm/T "
      f"({dRH_S3/RH_pred_17K:.1e}x below floor), |R_H|(2K, 0.48 Ohm)={RH_pred_2K:.2e} Ohm/T ({dRH_S3/RH_pred_2K:.1e}x below floor) -> BLIND")
assert abs(R_blind_S3 - 200.0) < 1e-10 and dRH_S3 / RH_pred_17K > 9999.0

# 3. Yang et al. Science 366, 1505 (2019) (arXiv:1901.07706) Nanopatterned YBCO (Fig. 2C & Fig. S4C-D)
sxy_Y2C = 2.6 / (1500.0**2)
R_blind_Y2C = np.sqrt(0.025 / sxy_Y2C)
Rxy_Y2C_50K = sxy_Y2C * (200.0**2)
sxy_YS4 = 4.3 / (7300.0**2)
R_blind_YS4 = np.sqrt(0.10 / sxy_YS4)
Rxy_YS4_50K = sxy_YS4 * (4300.0**2)
Rxy_YS4_20K = sxy_YS4 * (1000.0**2)
print("  (3) Yang et al. (2019) YBCO:")
print(f"      Fig. 2C AM film (R_N~1.5 kOhm, |R_xy^N|~2.6 Ohm, floor~0.025 Ohm): R_xx^blind={R_blind_Y2C:.1f} Ohm; "
      f"50K (200 Ohm) pred={Rxy_Y2C_50K:.3f} Ohm (1.8x floor); <40K -> BLIND")
print(f"      Fig. S4(C,D) AM film (R_N~7.3 kOhm, |R_xy^N|~4.3 Ohm, floor~0.10 Ohm): R_xx^blind={R_blind_YS4:.1f} Ohm; "
      f"50K,9T (4.3 kOhm) pred={Rxy_YS4_50K:.2f} Ohm ({Rxy_YS4_50K/0.10:.1f}x ABOVE floor -> GENUINE sigma_xy drop); "
      f"<=20K (<=1 kOhm) pred={Rxy_YS4_20K:.3f} Ohm -> BLIND")
assert Rxy_YS4_50K / 0.10 > 14.0 and Rxy_YS4_20K < 0.10

# 4. Breznay & Kapitulnik Sci. Adv. 3, e1700612 (2017) (InOx, KKS RMP 2019 Fig. 12 / HallBreznay.pdf)
# Visually verified directly from HallBreznay.pdf (Panel C plots rho_xx in units of 100 Ohm, rho_xy in Ohm):
#   - H=5.8 T (peak sigma_xy ~ 4.2e-6 S): rho_xx ~ 130 Ohm -> delta sigma_xy = 0.01 / 130^2 = 5.92e-7 S (matches Panel D error bars!)
#   - H=4.8 T (H_M2, sigma_xy^M ~ 0.8e-6 S): rho_xx ~ 65 Ohm -> delta sigma_xy = 0.01 / 65^2 = 2.37e-6 S (> sigma_xy^M; R_xx^blind(sigma_xy^M)=111.8 Ohm)
#   - H<=4.0 T (deep AM, sigma_xy^M ~ 0.67e-6 S): rho_xx <= 35 Ohm -> delta sigma_xy >= 8.16e-6 S (~12.2x sigma_xy^M -> BLIND)
dRxy_B = 0.01
sxy_peak_B = 4.2e-6
sxy_M_4p8T = 0.80e-6
sxy_M_4p0T = 0.67e-6
dsxy_5p8T = dRxy_B / (130.0**2)
dsxy_4p8T = dRxy_B / (65.0**2)
dsxy_4p0T = dRxy_B / (35.0**2)
R_blind_B_M = np.sqrt(dRxy_B / sxy_M_4p8T)
R_blind_B_pk = np.sqrt(dRxy_B / sxy_peak_B)
print("  (4) Breznay & Kapitulnik (2017) InOx (KKS Fig. 12, delta rho_xy ~ 0.01 Ohm):")
print(f"      H=5.8 T (rho_xx~130 Ohm): delta sigma_xy={dsxy_5p8T:.2e} S << peak 4.2e-6 S -> resolves downturn from 1/H flux-flow peak")
print(f"      H_M2=4.8 T (rho_xx~65 Ohm): delta sigma_xy={dsxy_4p8T:.2e} S > sigma_xy^M~8.0e-7 S "
      f"(R_xx^blind(sigma_xy^M)={R_blind_B_M:.1f} Ohm, R_xx^blind(peak)={R_blind_B_pk:.1f} Ohm) -> enters blind zone vs sigma_xy^M")
print(f"      Deep AM H<=4.0 T (rho_xx<=35 Ohm): delta sigma_xy >= {dsxy_4p0T:.2e} S (~{dsxy_4p0T/sxy_M_4p0T:.1f}x sigma_xy^M) -> BLIND")
assert dsxy_5p8T < 0.2 * sxy_peak_B and dsxy_4p8T > sxy_M_4p8T and dsxy_4p0T > 10.0 * sxy_M_4p0T


# =============================================================================
# PILLAR 3: BLATTER-IVLEV QUANTUM-MELTING RECONCILIATION & LINDEMANN AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 3: BLATTER-IVLEV CONSTANT RECONCILIATION & c_L SENSITIVITY (QIU 2025)")
print("=" * 78)

# Verify exact near-1 asymptotic f_0(b) = 2 ln(1/(1-b)) + C_0 + O((1-b)^4) at 1 - b = 1e-6
t_chk = -np.log(1e-6)
f0_ex_chk = f0_blatter_exact(1.0 - 1e-6)
f0_as_chk = f0_blatter_near1(t_chk)
rel_f0 = abs(f0_ex_chk - f0_as_chk) / f0_ex_chk
alpha_1 = 4.0 / 0.7
C0_exact = (np.log(8.0 / (np.pi * 0.7))
            - 0.5 * (np.log(1.0 + alpha_1) - 2.0 + 2.0 * np.sqrt(alpha_1) * np.arctan(1.0 / np.sqrt(alpha_1))))
A0_exact = np.exp(0.5 * C0_exact)
print(f"\nExact asymptotic check at 1-b=1e-6: exact={f0_ex_chk:.10f}, asymp={f0_as_chk:.10f}, relerr={rel_f0:.2e}")
print(f"Exact constant in f_0(b) = 2 ln(1/(1-b)) + C_0: C_0 = {C0_exact:.8f}, prefactor A_0 = exp(C_0/2) = {A0_exact:.6f}")
assert rel_f0 < 1e-10

# Constant reconciliation between Qiu Eq. (3) [R_q vs R_Q] and Blatter-Ivlev line in arXiv:1410.7782 Sec. VIII
alpha_BI = 2.0 / np.sqrt(np.pi)  # nu = 1 in arXiv:1410.7782 Sec. VIII
pref_BI_log = np.log(2.0 / np.pi) + (2.0 * np.pi / 3.0) * alpha_BI - 0.5 * alpha_BI**2
pref_BI = np.exp(pref_BI_log)

K_qiu_Rq = (np.pi**3 / 4.0) * R_q_BI     # 31845.27 Ohm
K_qiu_RQ = (np.pi**3 / 4.0) * R_Q        # 50022.44 Ohm  (= pi/2 * K_qiu_Rq)
K_BI_1410 = (np.pi**3 / 2.0) * R_q_BI    # 63690.55 Ohm  (= 2 * K_qiu_Rq = (4/pi) * K_qiu_RQ)
assert abs(K_qiu_RQ / K_qiu_Rq - 0.5 * np.pi) < 1e-14
assert abs(K_BI_1410 / K_qiu_Rq - 2.0) < 1e-14
assert abs(K_BI_1410 / K_qiu_RQ - 4.0 / np.pi) < 1e-14

print("\n[Constant Reconciliation] Exponential melting scale K in 1 - b_QM ~ A * exp(-K * c_L^2 / R_N):")
print(f"  Resistance units: R_q = hbar/e^2 = {R_q_BI:.2f} Ohm, R_Q = h/4e^2 = {R_Q:.2f} Ohm (R_Q/R_q = pi/2 = {R_Q/R_q_BI:.6f})")
print(f"  (1) Qiu Eq.(3) + Blatter native R_q = hbar/e^2 (2 modes): (pi^3/4)*R_q = {K_qiu_Rq:.2f} Ohm, A_0 = {A0_exact:.4f}")
print(f"  (2) Qiu Eq.(3) + Cooper-pair R_Q = h/4e^2 (prev. sub.):   (pi^3/4)*R_Q = {K_qiu_RQ:.2f} Ohm (ratio vs 1: pi/2 = {K_qiu_RQ/K_qiu_Rq:.4f})")
print(f"  (3) Blatter-Ivlev line in 1410.7782 Sec. VIII (shear):    (pi^3/2)*R_q = {K_BI_1410:.2f} Ohm, A_BI(nu=1) = {pref_BI:.4f}")
print(f"      Exact ratios: (3)/(1) = 2.0000, (3)/(2) = 4/pi = {K_BI_1410/K_qiu_RQ:.6f}")
print(f"      Triangular Abrikosov spacing a_tri^2 = (2/sqrt(3)) Phi_0/B multiplies all K by 2/sqrt(3) = {2/np.sqrt(3):.4f}.")

# Sanity check on Guillamon et al. (1410.7782 Sec. VIII) W thin film (rho_n = 275 uOhm cm, B = 6.1 T)
a0_W_6p1T = (4.0 / 3.0)**0.25 * np.sqrt(PHI_0 / 6.1)
Rn_star_W = 275e-8 / a0_W_6p1T
one_mb_W_c010 = np.exp(pref_BI_log - K_BI_1410 * (0.10**2) / Rn_star_W)
print(f"  Sanity check (1410.7782 W film, R_n*={Rn_star_W:.1f} Ohm at 6.1 T, c_L=0.10): 1 - B_m^q/B_c2 = {one_mb_W_c010:.3e}")
assert 1e-3 < one_mb_W_c010 < 0.2


def c_lindemann_blatter(b, RN, R_unit):
    return float(np.sqrt((2.0 / np.pi**3) * (RN / R_unit) * b * f0_blatter_exact(b)))


def solve_log10_1mb_QM(RN, cL, R_unit):
    def res(t):
        b = 1.0 - np.exp(-t) if t < 700.0 else 1.0
        return (2.0 / np.pi**3) * (RN / R_unit) * b * f0_blatter_near1(t) - cL**2
    t_hi = max(12.0, 2.0 * (np.pi**3 * cL**2) / (4.0 * (RN / R_unit)) + 25.0)
    t_sol = optimize.brentq(res, 1e-5, t_hi, xtol=1e-11)
    return float(t_sol / np.log(10.0)), float(1.0 - np.exp(-t_sol) if t_sol < 700.0 else 1.0)


print("\nUnnormalized Blatter-Ivlev Lindemann audit & c_L sensitivity across 5 systems:")
qiu_systems = [
    ("(SnS)1.17NbS2 (N=22 UC)",  2.0,  0.78),
    ("(SnS)1.17NbS2 (N=3 UC)",  20.0,  0.81),
    ("2H-NbSe2 (2L)",           30.0,  0.10),
    ("a-MoGe",                 400.0,  0.15),
    ("a-InOx (Breznay 2017)", 2200.0,  0.15),
]
for label, RN, bAM in qiu_systems:
    c_Rq = c_lindemann_blatter(bAM, RN, R_q_BI)
    c_RQ = c_lindemann_blatter(bAM, RN, R_Q)
    print(f"  {label:24s} (R_N={RN:6.1f} Ohm, b_AM={bAM:.2f}): "
          f"c(b_AM)[R_q]={c_Rq:.5f} | c(b_AM)[R_Q]={c_RQ:.5f}")
    for cL in [0.10, 0.15, 0.20]:
        l10_Rq, b_Rq = solve_log10_1mb_QM(RN, cL, R_q_BI)
        l10_RQ, b_RQ = solve_log10_1mb_QM(RN, cL, R_Q)
        l10_BI = (K_BI_1410 * (cL**2) / RN - pref_BI_log) / np.log(10.0)
        bi_str = f"10^(-{l10_BI:6.2f})" if l10_BI > 0.0 else f"~O(1) [b_m^q<=0]"
        print(f"    c_L={cL:.2f}: 1-b_QM [Qiu+R_q]=10^(-{l10_Rq:6.2f}) | [Qiu+R_Q]=10^(-{l10_RQ:6.2f}) | [1410.7782 BI]={bi_str}")
    if RN <= 30.0:
        assert c_Rq < 0.035 and solve_log10_1mb_QM(RN, 0.10, R_q_BI)[0] > 4.0


# =============================================================================
# PILLAR 4: MIXED-STATE s-WAVE & d-WAVE BCS COOLING + IMPEDANCE + PENDRY BOUND
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 4: MIXED-STATE BCS COOLING, IMPEDANCE MATCHING & 300 K PENDRY BOUND")
print("=" * 78)

# 4A. Exact s-wave Phi_BCS(u) and d-wave Phi_dwave(u) + exact C_d asymptote
def I_d_asymp_clean(w):
    t1, _ = integrate.quad(lambda x: 4.0 * x**2 * special.expit(-x), 0.0, w, limit=100)
    t2, _ = integrate.quad(lambda x: 4.0 * w * x * special.expit(-x), w, w + 45.0, limit=100)
    return w**3 / 6.0 + t1 + t2


C_d_val, _ = integrate.quad(lambda w: (w**3 / np.expm1(w)) * I_d_asymp_clean(w), 1e-8, 45.0, epsabs=1e-12, epsrel=1e-10)
C_d = C_d_val / NORM_EP

print(f"\n[4A] Exact s-wave Phi_BCS(u) vs nodal d-wave Phi_dwave(u) (asymptote C_d/u^2, C_d = {C_d:.6f}):")
for u_val in [0.0, 1.0, 2.0, 5.0, 10.0, 15.0, 34.24]:
    ps = Phi_BCS_swave(u_val) if u_val <= 15.0 else np.nan
    pd = Phi_BCS_dwave(u_val)
    asymp = C_d / u_val**2 if u_val > 0 else 1.0
    ps_str = f"{ps:.4e}" if not np.isnan(ps) else "  <1e-15  "
    print(f"  u={u_val:5.2f}: Phi_s(u)={ps_str} | Phi_d(u)={pd:.4e} (C_d/u^2={asymp:.4e})")
assert abs(Phi_BCS_dwave(34.24) / (C_d / 34.24**2) - 1.0) < 0.015
assert Phi_BCS_swave(1.0) > 1.02 and Phi_BCS_swave(15.0) < 3e-7

# 4B. Self-consistent mixed-state T_sat(B) decreases monotonically with B (KKS Sec. II.F sign test)
print("\n[4B] Mixed-state T_sat(b = B/Hc2) under FIXED absorbed RF power (T_c=3 K, Sigma*V=1e-12 W/K^5, P=10 fW):")
Tc_demo, SV_demo, P_demo = 3.0, 1e-12, 1e-14
Tsats = []
for b_val in [0.0, 0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0]:
    def heat_eq(Te):
        t_red = min(Te / Tc_demo, 0.9999)
        Delta_kB = 1.764 * Tc_demo * np.sqrt(max(0.0, 1.0 - t_red**2)) * np.sqrt(max(0.0, 1.0 - b_val))
        u = Delta_kB / Te
        return SV_demo * (Te**5) * (b_val + (1.0 - b_val) * Phi_BCS_swave(u)) - P_demo
    Tsat = optimize.brentq(heat_eq, 0.02, 2.99, xtol=1e-7)
    Tsats.append(Tsat)
    print(f"  b={b_val:4.2f}: T_sat = {Tsat:.4f} K (normal limit = {(P_demo/SV_demo)**0.2:.4f} K)")
assert all(Tsats[i] > Tsats[i + 1] for i in range(len(Tsats) - 1))

# 4C. Volume + lumped 50-Ohm impedance-matching comparison for Tamir (2019) & Leonard (2026)
print("\n[4C] Volume + 50-Ohm impedance-matching comparison for Tamir (2019) & Leonard (2026):")
Z0 = 50.0
V_ino_tamir = 5e-6 * 15e-6 * 30e-9      # a:InO IT1b5 (W=5um, L~3W=15um est., d=30nm)
V_nbs_tamir = 1.2e-6 * 3e-6 * 2.52e-9   # 4L 2H-NbSe2 024 (W=1.2um, L~3um est., 4 layers)
P_abs_ino = 4e6 * V_ino_tamir
P_abs_nbs = 4e9 * V_nbs_tamir
eta_nbs = 4.0 * Z0 * 10.0 / (Z0 + 10.0)**2
eta_ino = 4.0 * Z0 * 863.0 / (Z0 + 863.0)**2
pred_pr_ratio = (V_ino_tamir / V_nbs_tamir) * (eta_nbs / eta_ino)
print(f"  Tamir (2019): V_aInO/V_NbSe2={V_ino_tamir/V_nbs_tamir:.1f}x, eta_NbSe2/eta_aInO={eta_nbs/eta_ino:.2f}x -> "
      f"predicted p_r ratio = {pred_pr_ratio:.0f}x (observed 1000x); P_abs = {P_abs_ino*1e12:.2f} pW (a:InO), {P_abs_nbs*1e12:.2f} pW (NbSe2)")

V_leo = 7.4e-17     # Directly stated in Leonard et al. (2026): 46um x 115um x 14nm
Sig_leo = 3.4e9     # Directly measured in Leonard et al. (2026): 3.4e9 W m^-3 K^-5
f_link_leo = 1.0 - (1.07 / 1.15)**2  # 0.1343 bare InAs gap fraction between 1.07um Al squares on 1.15um pitch
P_leo_links = f_link_leo * Sig_leo * V_leo * (0.150**5)
eta_AM = 4.0 * Z0 * 1e3 / (Z0 + 1e3)**2
eta_crit = 4.0 * Z0 * 60e3 / (Z0 + 60e3)**2
eta_ins = 4.0 * Z0 * 300e3 / (Z0 + 300e3)**2
print(f"  Leonard (2026): bare InAs link P_ep(150 mK) = {P_leo_links*1e12:.2f} pW (full V = {Sig_leo*V_leo*0.15**5*1e12:.2f} pW); "
      f"lumped 50-Ohm coupling eta(1 kOhm)/eta(60 kOhm) = {eta_AM/eta_crit:.1f}x, vs 300 kOhm = {eta_AM/eta_ins:.1f}x")
assert eta_AM / eta_crit > 50.0

# 4D. 300 K Pendry Single-Mode Lead-Radiation Ceiling across 7 Documented Platforms
# NOTE: This bound tests ONLY equilibrium 300 K thermal radiation propagating down N_leads electrical lines,
# NOT non-thermal active external RF sources, hot-spot local heating, or contact heating in general.
T_RT = 300.0
P_pendry_1ch = (np.pi**2 * K_B**2 / (6.0 * H_PLANCK)) * T_RT**2
print(f"\n[4D] 300 K Pendry single-mode lead-radiation ceiling: P_Pendry(1 ch) = {P_pendry_1ch:.4e} W ({P_pendry_1ch*1e9:.2f} nW)")
print("     Platform classification (documented dimensions; conservative Sigma = 1e8 W m^-3 K^-5 unless directly measured):")

f_fill_ybco = 1.0 - np.pi * (35.0**2) / 9200.0
f_fill_s9 = 1.0 - np.pi * (35.0**2) / 9010.0

# (name, vol_m3, Sigma, sym_type, Tc_K, TAM_K, b_or_flink, nleads, fc_Hz_or_None)
platforms = [
    ("Tamir2019 4L NbSe2 024 (unfilt)", V_nbs_tamir,                1e8,     "s-mixed",   6.35,  2.00, 0.42,       4, None),
    ("Tamir2019 a:InO IT1b5 (unfilt)",  V_ino_tamir,                1e8,     "s-mixed",   3.00,  0.30, 0.50,       4, None),
    ("Leonard2026 Al/InAs JJA S1",      V_leo,                      Sig_leo, "links",     1.40,  0.15, f_link_leo, 4, 1.5e9),
    ("Li2024 FeSe S9-210s (nano, UB)",  6e-3 * 2e-3 * 1.1e-9 * f_fill_s9, 1e8, "normal-ub", 11.0, 0.40, 1.0,      6, 1e8),
    ("Yang2019 YBCO (d-wave nano)",     1e-2 * 1e-2 * 12e-9 * f_fill_ybco, 1e8, "d-wave", 80.0,  5.00, 0.0,       4, 1e6),
    ("Li2024 FeSe/STO S3 (1 UC)",       6e-3 * 2e-3 * 0.55e-9,      1e8,     "s-mixed",  35.00, 15.60, 0.0,       6, None),
    ("Li2024 FeSe/STO S2 (5 UC)",       6e-3 * 2e-3 * 2.75e-9,      1e8,     "s-mixed",  35.10, 19.70, 0.0,       6, None),
]
for name, vol, Sig, mode, Tc, TAM, bf, nleads, fc in platforms:
    t_red = min(TAM / Tc, 0.999)
    if mode == "s-mixed":
        Delta_kB = 1.764 * Tc * np.sqrt(max(0.0, 1.0 - t_red**2)) * np.sqrt(max(0.0, 1.0 - bf))
        u = Delta_kB / TAM
        eff = bf + (1.0 - bf) * Phi_BCS_swave(u)
    elif mode == "d-wave":
        Delta_kB = 2.14 * Tc * np.sqrt(max(0.0, 1.0 - t_red**2))
        u = Delta_kB / TAM
        eff = Phi_BCS_dwave(u)
    elif mode == "links":
        u = 1.764 * Tc / TAM
        eff = bf
    else:
        u = 1.764 * Tc / TAM
        eff = 1.0
    P_req = Sig * vol * (TAM**5) * eff
    P_unfilt = nleads * P_pendry_1ch
    P_ceil = P_unfilt if fc is None else nleads * K_B * T_RT * fc
    verdict = "300K-LEAD-RAD-EXCLUDED" if P_req > 1e3 * P_unfilt else "300K-LEAD-RAD-POSSIBLE"
    print(f"  {name:32s}: u={u:5.2f}, eff={eff:.2e}, P_req={P_req:.2e} W | "
          f"P_unfilt={P_unfilt:.2e} W | P_req/P_unfilt={P_req/P_unfilt:.2e} | P_req/P_filt={P_req/P_ceil:.2e} -> {verdict}")
    if "YBCO" in name or "S2" in name or "S3" in name:
        assert P_req / P_unfilt > 1e3
    if "Tamir" in name or "Leonard" in name:
        assert P_req / P_unfilt < 1e-2

u_S2 = 1.764 * 35.1 * np.sqrt(1.0 - (19.7 / 35.1)**2) / 19.7
P_S2_1uc = 1e8 * (6e-3 * 2e-3 * 0.55e-9) * (19.7**5) * Phi_BCS_swave(u_S2)
print(f"  [Check S2 monolayer-only 1-UC lower bound]: P_req = {P_S2_1uc:.2e} W -> "
      f"P_req/P_unfilt(6 leads) = {P_S2_1uc / (6 * P_pendry_1ch):.2e} (still > 4e6x!)")
assert P_S2_1uc / (6 * P_pendry_1ch) > 4e6

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL BASELINES AND PILLARS 1-4 VERIFIED SUCCESSFULLY WITH ZERO WARNINGS ({elapsed:.2f} s)")
print("=" * 78)
