#!/usr/bin/env python3
"""
Verification suite for PC-002295 (PC-2295):
Mode identification of high-frequency quasi-periodic oscillations and large X-ray
modulations in magnetar giant flares.

Self-contained Python 3 script (stdlib, numpy, scipy ONLY; zero network calls).
Reproduces every quantitative result, theorem verification, convergence check,
sensitivity sweep, and assertion reported in SOLUTION.md.

Modules:
  1. Interior GR crust+ocean magneto-elastic eigenmodes (exact Douchin & Haensel 2001
     SLy4 Tables 1-3 + Strohmayer et al. 1991 shear modulus):
     - Exact GR TOV crust structure (S1: 1.4 M_sun, 11.7 km; S2: 1.4 M_sun, 13.3 km)
     - 1D radial overtones (n=0,1,2,3): exact GR von Mises breaking-strain ceilings,
       mode energies, effective vibrating column density Sigma_eff, and Issue #10051 audit
     - 2D axisymmetric GR torsional FEM (normal vs Type-II superconducting core H_c1=1e15 G)
       with mesh convergence (20x16 -> 28x22 -> 36x28) and equatorial-waveguide decoupling proof
  2. Exterior dipolar magnetospheric Alfven continuum resonant absorption theorem:
     - Reduced dipole ODE in mu = cos(theta), static-limit benchmark, energy conservation
     - Exact Cauchy-residue / Sokhotski-Plemelj Q_ext -> inf power formula vs full numerical
       BVP integration across Q_ext in {3, 10, 30, 100, 300}
     - Validity limits: finite open-zone truncation R_open and nonlinear conversion Q_nl
     - Intrinsic exterior damping ceilings tau_mag,ext (closed) & tau_open,ext (open polar)
       at f_core = 0, plus Q_foot (stratified crust+ocean+core ODE) and Q_drag (radiation drag)
  3. Exact Fourier-rectification no-go theorem & global upper bound on current-driven RCS:
     - Analytic Fourier coefficients a0, a1 <= 4/pi, a2 vs numerical FFT
     - Global sweep across all viewing colatitudes theta_v in [15, 85] deg and Q_ext in [3, 300]
  4. 3D time-retarded radiation-drag-locked magnetic-tilt RCS with polar outgoing Alfven waves:
     - Anchored to Lyubarsky (2002) E-mode spectrum & Yamasaki et al. (2020) beta_e = B_hat . k_hat
     - Exact closed-form dipole arc-length propagation phase & WKB flux-tube amplification
     - Zero-wave control, deterministic Gauss-Legendre quadrature convergence, moving r_res(t) check,
       relativistic phase-velocity surfing proof (LT=ON vs LT=OFF), closed-shell vs polar comparison
     - Phase-consistent multi-band reporting (all bands at ONE stated steep-edge phase & pulse top),
       full strain/energy/Poynting-flux/linearity table, sensitivity sweeps (psi_0, fb_theta, dB/B)
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh, solve_banded, eigh_tridiagonal
from scipy.optimize import brentq
from scipy.sparse import lil_matrix, bmat, eye
from scipy.sparse.linalg import eigs

T_START = time.time()

# =============================================================================
# PHYSICAL CONSTANTS (CGS)
# =============================================================================
G = 6.67430e-8
c = 2.99792458e10
M_sun = 1.98847e33
e_esu = 4.8032047e-10
m_e = 9.1093837e-28
m_u = 1.6605390666e-24
hbar = 1.0545718e-27
r_e = e_esu**2 / (m_e * c**2)
keV_erg = 1.6021766e-9
E_cyc_12 = hbar * e_esu * 1e12 / (m_e * c) / keV_erg  # 11.57676 keV per 1e12 G
H_c1 = 1.0e15  # G, Type-II proton superconductor lower critical field (Qu & Bransgrove 2025)
EPS_YIELD = 0.10  # Horowitz & Kadau (2009) Coulomb crystal breaking strain

# =============================================================================
# EXACT DOUCHIN & HAENSEL (2001) SLy4 INNER CRUST TABLES 1-3 (astro-ph/0111092)
# Columns: rho [g/cm^3], P [erg/cm^3], Z, A, X_n, R_cell [fm]
# =============================================================================
DH_INNER = np.array([
    [3.4951e11, 6.2150e29, 43.106, 141.564, 0.0000, 54.470],
    [3.6883e11, 6.4304e29, 43.140, 142.161, 0.0247, 54.032],
    [4.4199e11, 6.9945e29, 43.215, 143.530, 0.1299, 53.020],
    [5.9119e11, 8.0149e29, 43.313, 145.444, 0.2853, 51.617],
    [7.8339e11, 9.3667e29, 43.404, 147.351, 0.4082, 50.269],
    [1.0146e12, 1.1128e30, 43.490, 149.263, 0.4994, 48.974],
    [1.2831e12, 1.3370e30, 43.571, 151.184, 0.5669, 47.736],
    [1.7543e12, 1.7792e30, 43.685, 154.094, 0.6384, 45.972],
    [2.7232e12, 2.8565e30, 43.851, 159.030, 0.7111, 43.245],
    [4.4827e12, 5.2679e30, 44.030, 166.150, 0.7652, 39.835],
    [7.5106e12, 1.0405e31, 44.155, 175.678, 0.7994, 36.012],
    [1.2593e13, 2.0894e31, 44.108, 187.838, 0.8179, 32.030],
    [1.6774e13, 3.0720e31, 43.939, 195.775, 0.8231, 29.806],
    [2.1042e13, 4.1574e31, 43.691, 202.614, 0.8250, 28.060],
    [2.7844e13, 6.0234e31, 43.198, 211.641, 0.8249, 25.932],
    [3.6043e13, 8.4613e31, 42.506, 220.400, 0.8222, 24.000],
    [4.7001e13, 1.2023e32, 41.507, 229.922, 0.8164, 22.046],
    [6.1153e13, 1.7175e32, 40.219, 240.924, 0.8055, 20.128],
    [7.5224e13, 2.3024e32, 39.094, 253.566, 0.7900, 18.630],
    [8.8350e13, 2.9261e32, 38.393, 270.963, 0.7693, 17.499],
    [1.0173e14, 3.6505e32, 38.458, 302.074, 0.7381, 16.598],
    [1.1351e14, 4.3681e32, 40.154, 357.685, 0.6958, 16.107],
    [1.2372e14, 5.0462e32, 45.719, 476.253, 0.6354, 16.213],
    [1.2845e14, 5.3739e32, 53.162, 615.840, 0.5898, 16.772],
])

# Strohmayer et al. (1991) Coulomb-crystal shear modulus: mu = 0.1194 n_i (Z e)^2 / a_i
_Rc_cm = DH_INNER[:, 5] * 1e-13
_ni_in = 3.0 / (4.0 * np.pi * _Rc_cm**3)
_mu_in = 0.1194 * _ni_in * (DH_INNER[:, 2] * e_esu)**2 / _Rc_cm

# Outer crust (rho < rho_drip): ultrarelativistic degenerate electron EOS matched at drip
_rho_out = np.geomspace(1e7, 3.0e11, 24)
_ty = np.clip((np.log10(_rho_out) - 7.0) / (np.log10(DH_INNER[0, 0]) - 7.0), 0.0, 1.0)
_Ye_out = (26.0 / 56.0) * (1.0 - _ty) + (DH_INNER[0, 2] / DH_INNER[0, 3]) * _ty
_Z_out = 26.0 * (1.0 - _ty) + DH_INNER[0, 2] * _ty
_A_out = _Z_out / _Ye_out
_ne_out = _Ye_out * _rho_out / m_u
_ne_drip = (DH_INNER[0, 2] / DH_INNER[0, 3]) * DH_INNER[0, 0] / m_u
_P_drip_el = 0.25 * hbar * c * (3.0 * np.pi**2)**(1.0 / 3.0) * _ne_drip**(4.0 / 3.0)
_coul_corr = DH_INNER[0, 1] / _P_drip_el  # 0.9910
_P_out = _coul_corr * 0.25 * hbar * c * (3.0 * np.pi**2)**(1.0 / 3.0) * _ne_out**(4.0 / 3.0)
_ni_out = _rho_out / (_A_out * m_u)
_ai_out = (3.0 / (4.0 * np.pi * _ni_out))**(1.0 / 3.0)
_mu_out = 0.1194 * _ni_out * (_Z_out * e_esu)**2 / _ai_out

RHO_TAB = np.concatenate([_rho_out, DH_INNER[:, 0]])
P_TAB = np.concatenate([_P_out, DH_INNER[:, 1]])
MU_TAB = np.concatenate([_mu_out, _mu_in])
LOG_RHO_TAB = np.log10(RHO_TAB)
LOG_P_TAB = np.log10(P_TAB)
LOG_MU_TAB = np.log10(MU_TAB)


def rho_of_P(P):
    return 10.0**np.interp(np.log10(P), LOG_P_TAB, LOG_RHO_TAB)


def mu_of_rho(rho, rho_crys=1e10):
    mu = 10.0**np.interp(np.log10(rho), LOG_RHO_TAB, LOG_MU_TAB)
    return np.where(rho >= rho_crys, mu, 0.0)


def build_tov_crust(M_msun=1.4, R_km=11.7, rho_crys=1e10):
    """Integrate exact GR TOV hydrostatic equilibrium (P, m, Phi) inward through the crust."""
    M_s = M_msun * M_sun
    R_s = R_km * 1e5
    P_surf = P_TAB[0]
    P_cc = P_TAB[-1]
    Phi_surf = 0.5 * np.log(1.0 - 2.0 * G * M_s / (R_s * c**2))

    def rhs(r, y):
        P, m, Phi = y
        rho = rho_of_P(max(P, P_surf * 0.5))
        dP = -(rho + P / c**2) * G * (m + 4.0 * np.pi * r**3 * P / c**2) / (
            r**2 * (1.0 - 2.0 * G * m / (r * c**2))
        )
        dm = 4.0 * np.pi * r**2 * rho
        dPhi = -dP / (rho * c**2 + P)
        return [dP, dm, dPhi]

    def hit_cc(r, y):
        return y[0] - P_cc
    hit_cc.terminal = True

    sol = solve_ivp(rhs, [R_s, R_s - 4.5e5], [P_surf, M_s, Phi_surf],
                    events=hit_cc, max_step=1e3, rtol=1e-10, atol=1e-10)
    r = sol.t[::-1]
    P = sol.y[0][::-1]
    m = sol.y[1][::-1]
    Phi = sol.y[2][::-1]
    rho = rho_of_P(P)
    mu = mu_of_rho(rho, rho_crys=rho_crys)
    e_Lam = 1.0 / np.sqrt(1.0 - 2.0 * G * m / (r * c**2))
    e_Phi = np.exp(Phi)
    idx_crys = np.where(rho >= rho_crys)[0][-1]
    M_crust = M_s - m[0]
    return dict(
        M=M_s, R=R_s, r=r, P=P, m=m, rho=rho, mu=mu, e_Lam=e_Lam, e_Phi=e_Phi,
        R_cc=r[0], R_crys=r[idx_crys], Delta_r=R_s - r[0], Delta_solid=r[idx_crys] - r[0],
        M_crust=M_crust, rho_cc=rho[0], mu_cc=mu[0], vs_cc=np.sqrt(mu[0] / rho[0]),
        comp=G * M_s / (R_s * c**2),
    )


# =============================================================================
# MODULE 1: INTERIOR 1D RADIAL & 2D AXISYMMETRIC GR CRUSTAL MODES
# =============================================================================
def solve_1d_crust(star, B_r=0.0, ell=2, N=350, include_ocean=False):
    R_top = star['R'] if include_ocean else star['R_crys']
    r = np.linspace(star['R_cc'], R_top, N + 1)
    M_mat = np.zeros((N + 1, N + 1))
    K_mat = np.zeros((N + 1, N + 1))
    gp = (-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0))
    for i in range(N):
        ra, rb = r[i], r[i + 1]
        h = rb - ra
        for xq in gp:
            rq = 0.5 * (ra + rb) + 0.5 * h * xq
            rhoq = 10.0**np.interp(rq, star['r'], np.log10(star['rho']))
            Pq = 10.0**np.interp(rq, star['r'], np.log10(star['P']))
            muq = mu_of_rho(np.array([rhoq]))[0]
            eL = np.interp(rq, star['r'], star['e_Lam'])
            eP = np.interp(rq, star['r'], star['e_Phi'])
            h_eff = rhoq + Pq / c**2 + B_r**2 / (4.0 * np.pi * c**2)
            mu_eff = muq + B_r**2 / (4.0 * np.pi)
            Ns = (0.5 * (1.0 - xq), 0.5 * (1.0 + xq))
            dNs = (-1.0 / h, 1.0 / h)
            mc = (eL / eP) * h_eff * rq**4 * 0.5 * h
            kr = (eP / eL) * mu_eff * rq**4 * 0.5 * h
            kt = (eP * eL) * muq * (ell * (ell + 1) - 2) * rq**2 * 0.5 * h
            for a in range(2):
                for b in range(2):
                    M_mat[i + a, i + b] += mc * Ns[a] * Ns[b]
                    K_mat[i + a, i + b] += kr * dNs[a] * dNs[b] + kt * Ns[a] * Ns[b]
    vals, vecs = eigh(K_mat, M_mat)
    freqs = np.sqrt(np.maximum(vals, 0.0)) / (2.0 * np.pi)
    return r, freqs, vecs, M_mat


def assemble_2d_gr_fem(star, Nr=24, Nt=20, B_pole=1.5e15, parity='odd',
                       eps_Xc=0.10, supercond=False, f_core=1.0):
    """2D axisymmetric Q1 GR torsional FEM on solid crust [R_cc, R_crys] x [0, pi/2]."""
    r_nodes = np.linspace(star['R_cc'], star['R_crys'], Nr + 1)
    t_nodes = np.linspace(0.0, 0.5 * np.pi, Nt + 1)
    n_t_dof = Nt + 1 if parity == 'odd' else Nt
    n_dof = (Nr + 1) * n_t_dof

    def dof(i, j):
        return i * n_t_dof + j

    M = lil_matrix((n_dof, n_dof), dtype=np.float64)
    K = lil_matrix((n_dof, n_dof), dtype=np.float64)
    C = lil_matrix((n_dof, n_dof), dtype=np.float64)
    gp = (-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0))
    R_s = star['R']

    for i in range(Nr):
        ra, rb = r_nodes[i], r_nodes[i + 1]
        hr = rb - ra
        # Pre-evaluate radial quantities at the 2 Gauss points
        rq_list = [0.5 * (ra + rb) + 0.5 * hr * xr for xr in gp]
        rho_l = [10.0**np.interp(rq, star['r'], np.log10(star['rho'])) for rq in rq_list]
        P_l = [10.0**np.interp(rq, star['r'], np.log10(star['P'])) for rq in rq_list]
        mu_l = [mu_of_rho(np.array([rh]))[0] for rh in rho_l]
        eL_l = [np.interp(rq, star['r'], star['e_Lam']) for rq in rq_list]
        eP_l = [np.interp(rq, star['r'], star['e_Phi']) for rq in rq_list]
        for j in range(Nt):
            ta, tb = t_nodes[j], t_nodes[j + 1]
            ht = tb - ta
            loc_M = np.zeros((4, 4))
            loc_K = np.zeros((4, 4))
            for iq, xr in enumerate(gp):
                rq, rhoq, Pq, muq, eL, eP = (
                    rq_list[iq], rho_l[iq], P_l[iq], mu_l[iq], eL_l[iq], eP_l[iq]
                )
                Nr0, Nr1 = 0.5 * (1.0 - xr), 0.5 * (1.0 + xr)
                dNr0, dNr1 = -1.0 / hr, 1.0 / hr
                B_rad_fac = B_pole * (R_s / rq)**3
                for xt in gp:
                    tq = 0.5 * (ta + tb) + 0.5 * ht * xt
                    st, ct = np.sin(tq), np.cos(tq)
                    Nt0, Nt1 = 0.5 * (1.0 - xt), 0.5 * (1.0 + xt)
                    dNt0, dNt1 = -1.0 / ht, 1.0 / ht
                    N = np.array([Nr0 * Nt0, Nr1 * Nt0, Nr0 * Nt1, Nr1 * Nt1])
                    dNr = np.array([dNr0 * Nt0, dNr1 * Nt0, dNr0 * Nt1, dNr1 * Nt1])
                    dNt = np.array([Nr0 * dNt0, Nr1 * dNt0, Nr0 * dNt1, Nr1 * dNt1])
                    Br = B_rad_fac * ct
                    Bt = 0.5 * (1.0 / eL) * B_rad_fac * st
                    h_eff = rhoq + Pq / c**2 + (Br**2 + Bt**2) / (4.0 * np.pi * c**2)
                    wj = 0.25 * hr * ht * (st**3)
                    loc_M += (eL / eP) * h_eff * (rq**4) * wj * np.outer(N, N)
                    pref = eP * (rq**4) * wj
                    k_rr = pref * (1.0 / eL) * (muq + Br**2 / (4.0 * np.pi))
                    k_rt = pref * (Br * Bt / (4.0 * np.pi * rq))
                    k_tt = pref * eL * (muq + Bt**2 / (4.0 * np.pi)) / (rq**2)
                    loc_K += (
                        k_rr * np.outer(dNr, dNr)
                        + k_rt * (np.outer(dNr, dNt) + np.outer(dNt, dNr))
                        + k_tt * np.outer(dNt, dNt)
                    )
            nodes = ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))
            for a in range(4):
                ia, ja = nodes[a]
                if ja >= n_t_dof:
                    continue
                da = dof(ia, ja)
                for b in range(4):
                    ib, jb = nodes[b]
                    if jb >= n_t_dof:
                        continue
                    db = dof(ib, jb)
                    M[da, db] += loc_M[a, b]
                    K[da, db] += loc_K[a, b]

    if B_pole > 0 and f_core > 0:
        R_cc = star['R_cc']
        rho_cc = star['rho_cc']
        for j in range(Nt):
            ta, tb = t_nodes[j], t_nodes[j + 1]
            ht = tb - ta
            loc_C = np.zeros((2, 2))
            for xt in gp:
                tq = 0.5 * (ta + tb) + 0.5 * ht * xt
                st, ct = np.sin(tq), np.cos(tq)
                Nt_v = np.array([0.5 * (1.0 - xt), 0.5 * (1.0 + xt)])
                Br_cc = f_core * B_pole * (R_s / R_cc)**3 * ct
                if supercond:
                    Z_core = np.sqrt(Br_cc * H_c1 * eps_Xc * rho_cc / (4.0 * np.pi))
                else:
                    Z_core = Br_cc * np.sqrt(eps_Xc * rho_cc / (4.0 * np.pi))
                loc_C += (R_cc**4) * (st**3) * Z_core * (0.5 * ht) * np.outer(Nt_v, Nt_v)
            for a, ja in enumerate((j, j + 1)):
                if ja >= n_t_dof:
                    continue
                for b, jb in enumerate((j, j + 1)):
                    if jb >= n_t_dof:
                        continue
                    C[dof(0, ja), dof(0, jb)] += loc_C[a, b]

    return M.tocsc(), K.tocsc(), C.tocsc(), r_nodes, t_nodes, n_t_dof


def solve_qep_modes(M, K, C, f_target, k_eigs=16, gamma_target=12.0):
    """Dimensionless-scaled QEP solver for (K + lam C + lam^2 M) y = 0 (O(1) matrix conditioning)."""
    n = M.shape[0]
    w0 = 2.0 * np.pi * f_target
    m0 = float(np.max(np.abs(M.data)))
    M_h = M / m0
    C_h = C / (m0 * w0)
    K_h = K / (m0 * w0**2)
    I = eye(n, format='csc')
    A_lin = bmat([[None, I], [-K_h, -C_h]], format='csc')
    B_lin = bmat([[I, None], [None, M_h]], format='csc')
    sigma_h = (-gamma_target - 1j * w0) / w0
    vals, vecs = eigs(A_lin, k=k_eigs, M=B_lin, sigma=sigma_h, which='LM')
    out = []
    for idx in range(len(vals)):
        lam = vals[idx] * w0
        f = -lam.imag / (2.0 * np.pi)
        gamma = -lam.real
        if f > 50.0 and gamma >= -1e-6:
            out.append((f, max(gamma, 0.0), vecs[:n, idx]))
    out.sort(key=lambda x: abs(x[0] - f_target))
    return out


def analyze_2d_mode(star, y, M, r_nodes, t_nodes, n_t_dof, f):
    Nr = len(r_nodes) - 1
    Nt = len(t_nodes) - 1
    Y2 = np.zeros((Nr + 1, Nt + 1), dtype=np.complex128)
    for i in range(Nr + 1):
        Y2[i, :n_t_dof] = y[i * n_t_dof:(i + 1) * n_t_dof]
    R2, T2 = np.meshgrid(r_nodes, t_nodes, indexing='ij')
    xi2 = R2 * np.sin(T2) * Y2
    s_max = np.max(np.abs(xi2[-1, :]))
    Y2 /= s_max
    yn = y / s_max
    xi2 /= s_max
    dY_dr = np.gradient(Y2, r_nodes, axis=0, edge_order=2)
    dY_dt = np.gradient(Y2, t_nodes, axis=1, edge_order=2)
    eL_r = np.interp(r_nodes, star['r'], star['e_Lam'])[:, None]
    eps_rphi = np.abs((1.0 / eL_r) * R2 * np.sin(T2) * dY_dr)
    eps_tphi = np.abs(np.sin(T2) * dY_dt)
    eps_vM = np.sqrt(eps_rphi**2 + eps_tphi**2)
    eps_per_cm = np.max(eps_vM)
    E_cm2 = 2.0 * np.pi * (2.0 * np.pi * f)**2 * np.real(np.vdot(yn, M @ yn))
    j_pk = int(np.argmax(np.max(np.abs(xi2), axis=0)))
    prof = np.real(xi2[:, j_pk] * np.exp(-1j * np.angle(xi2[-1, j_pk])))
    n_rad = int(np.sum(np.diff(np.sign(prof)) != 0))
    j19 = int(np.argmin(np.abs(np.degrees(t_nodes) - 19.2)))
    j25 = int(np.argmin(np.abs(np.degrees(t_nodes) - 24.5)))
    return dict(
        eps_per_cm=eps_per_cm, xi_strain=EPS_YIELD / eps_per_cm, E_cm2=E_cm2,
        n_rad=n_rad, th_pk_deg=np.degrees(t_nodes[j_pk]),
        a19=float(np.abs(xi2[-1, j19])), a25=float(np.abs(xi2[-1, j25])),
    )


def run_module_1():
    print("=" * 84)
    print("MODULE 1: INTERIOR GR CRUSTAL MODES, BREAKING STRAIN, ENERGY & SUPERCONDUCTING CORE")
    print("=" * 84)
    s1 = build_tov_crust(1.4, 11.7)
    s2 = build_tov_crust(1.4, 13.3)
    for name, st in [("S1 (Fiducial SLy4/DH, 1.4 Msun, 11.7 km)", s1),
                     ("S2 (Thick-crust SLy4/DH, 1.4 Msun, 13.3 km)", s2)]:
        print(f"\n{name}:")
        print(f"  M/R = {st['comp']:.4f}, R_cc = {st['R_cc']/1e5:.3f} km, "
              f"Delta_r = {st['Delta_r']/1e5:.3f} km, Delta_solid = {st['Delta_solid']/1e5:.3f} km")
        print(f"  M_crust = {st['M_crust']/M_sun:.4f} M_sun, rho_cc = {st['rho_cc']:.4e} g/cm^3, "
              f"mu_cc = {st['mu_cc']:.4e} erg/cm^3, c_s = {st['vs_cc']:.4e} cm/s")
    # Benchmarks against Qu & Bransgrove (2025) H=0.89 km & Gabler et al. (2018) c_s=1.374e8 cm/s
    assert 0.85 <= s1['Delta_r'] / 1e5 <= 0.95, "S1 crust thickness mismatch vs Qu & Bransgrove (2025)"
    assert 1.30e8 <= s1['vs_cc'] <= 1.42e8, "SLy4 shear speed mismatch vs Gabler et al. (2018)"

    # 1D radial overtones on S1 & S2 (with ocean for B_r > 0, solid crust for B_r = 0)
    ang_l2 = 2.0 * np.pi * (16.0 / 15.0)  # int |sin(2 theta)|^2 dOmega = (8/15) * 4pi
    s1_energies = {}
    s1_sigma_eff = {}
    s1_strain = {}

    for label, st in [("S1 (11.7 km)", s1), ("S2 (13.3 km)", s2)]:
        print(f"\n--- 1D GR Radial Overtones (ell=2) on {label} ---")
        R_s = st['R']
        B_list = [0.0, 8.0e14, 1.5e15, 2.0e15] if st is s1 else [0.0, 8.0e14, 1.5e15]
        for B_r in B_list:
            inc_oc = (B_r > 0.0)
            r, freqs, vecs, M_mat = solve_1d_crust(st, B_r=B_r, ell=2, N=350, include_ocean=inc_oc)
            rho_r = 10.0**np.interp(r, st['r'], np.log10(st['rho']))
            mu_r = mu_of_rho(rho_r)
            solid = mu_r > 0
            eL_inv = 1.0 / np.interp(r, st['r'], st['e_Lam'])
            print(f"  B_r = {B_r:.1e} G:")
            for n in (0, 1, 2, 3):
                f_n = freqs[n]
                om = 2.0 * np.pi * f_n
                y = vecs[:, n]
                y = y / (y[-1] * R_s)  # normalize so max_theta |xi_phi(R)| = 1 cm
                E_cm2 = 0.5 * om**2 * ang_l2 * float(y @ M_mat @ y)
                # Effective vibrating column density Sigma_eff = 2 E / (omega^2 xi^2 * ang_l2 * R^2)
                Sigma_eff = 2.0 * E_cm2 / (om**2 * ang_l2 * R_s**2)
                dydr = np.gradient(y, r, edge_order=2)
                eps_r = np.max(np.abs(eL_inv[solid] * r[solid] * dydr[solid]))
                eps_t = 2.0 * np.max(np.abs(y[solid]))
                eps_max = max(eps_r, eps_t)
                xi_str = EPS_YIELD / eps_max  # cm
                E_str = E_cm2 * xi_str**2
                xi_1e44 = np.sqrt(1e44 / E_cm2)
                xi_1e43 = np.sqrt(1e43 / E_cm2)
                xi_10051 = 0.006 * R_s
                E_10051 = E_cm2 * xi_10051**2
                eps_10051 = eps_max * xi_10051
                if st is s1:
                    s1_energies[(B_r, n)] = E_cm2
                    s1_sigma_eff[(B_r, n)] = Sigma_eff
                    s1_strain[(B_r, n)] = (xi_str, eps_max)
                print(f"    n={n}: f={f_n:7.1f} Hz | xi_str={xi_str/100:5.1f}m ({xi_str/R_s:.4f}R, E={E_str:.2e}) | "
                      f"xi(1e44)={xi_1e44/100:5.1f}m ({xi_1e44/R_s:.4f}R) | "
                      f"Sig_eff={Sigma_eff:.2e} | @0.006R: E={E_10051:.2e}, eps={eps_10051:.3f}")
                if st is s1 and B_r == 1.5e15 and n == 1:
                    assert eps_10051 > 0.18, "Issue #10051 amplitude must violate breaking strain for n=1"
                    assert E_10051 > 1.5e45, "Issue #10051 n=1 energy must exceed 1.5e45 erg"
                if st is s1 and B_r == 1.5e15 and n == 3:
                    assert eps_10051 > 0.35, "Issue #10051 amplitude must strongly violate breaking strain for n=3"
                    assert E_10051 > 4.0e45, "Issue #10051 n=3 energy must exceed 4e45 erg"

    # WKB core damping: Normal vs Type-II superconducting core (angle-averaged over global l=2)
    print("\n--- Global Crust-Core Damping (WKB Impedance: Normal vs Type-II SC, H_c1=1e15 G) ---")
    solid_mask = s1['mu'] > 0
    T_bounce = 2.0 * np.trapezoid(
        (s1['e_Lam'][solid_mask] / s1['e_Phi'][solid_mask])
        / np.sqrt(s1['mu'][solid_mask] / s1['rho'][solid_mask]),
        s1['r'][solid_mask],
    )
    print(f"  S1 solid-crust bounce time T_bounce = {T_bounce*1e3:.3f} ms (1/T_bounce = {1/T_bounce:.1f} Hz)")
    th = np.linspace(1e-4, 0.5 * np.pi - 1e-4, 500)
    w_th = np.sin(2.0 * th)**2 * np.sin(th)
    w_th /= np.trapezoid(w_th, th)
    eps_Xc = 0.10
    for B_p in (3e14, 5e14, 8e14, 1.0e15, 1.5e15, 2.0e15):
        Br = B_p * (s1['R'] / s1['R_cc'])**3 * np.cos(th)
        Z_cr = np.sqrt((s1['mu_cc'] + Br**2 / (4.0 * np.pi)) * s1['rho_cc'])
        Z_n = Br * np.sqrt(eps_Xc * s1['rho_cc'] / (4.0 * np.pi))
        Z_s = np.sqrt(Br * H_c1 * eps_Xc * s1['rho_cc'] / (4.0 * np.pi))
        T_n = 4.0 * Z_cr * Z_n / (Z_cr + Z_n)**2
        T_s = 4.0 * Z_cr * Z_s / (Z_cr + Z_s)**2
        tau_n = 2.0 * T_bounce / np.trapezoid(-np.log(1.0 - T_n) * w_th, th)
        tau_s = 2.0 * T_bounce / np.trapezoid(-np.log(1.0 - T_s) * w_th, th)
        print(f"  B_pole={B_p:.1e} G: tau_norm={tau_n*1e3:5.1f} ms | tau_SC={tau_s*1e3:5.1f} ms | SC/norm={tau_s/tau_n:.2f}")
        if B_p == 5e14:
            assert tau_s < 0.70 * tau_n, "Type-II SC must tighten damping at 5e14 G"
        if B_p == 8e14:
            assert tau_s < 0.85 * tau_n, "Type-II SC must tighten damping at 8e14 G"

    # 2D Axisymmetric GR Torsional FEM: Mesh convergence + Equatorial Waveguide vs SC Core
    print("\n--- 2D Axisymmetric GR FEM: Mesh Convergence (S1, odd n=1, B_pole=1.5e15 G, Normal) ---")
    conv_f, conv_tau = [], []
    for Nr, Nt in ((20, 16), (28, 22), (36, 28)):
        M2, K2, C2, rn, tn, ntd = assemble_2d_gr_fem(s1, Nr=Nr, Nt=Nt, B_pole=1.5e15, parity='odd', supercond=False)
        ms = solve_qep_modes(M2, K2, C2, 838.0, k_eigs=20)
        best = None
        for f, g, y in ms:
            info = analyze_2d_mode(s1, y, M2, rn, tn, ntd, f)
            if info['n_rad'] == 1 and 700.0 < f < 1050.0:
                if best is None or g < best[1]:
                    best = (f, g, info)
        assert best is not None, f"Failed to locate 2D n=1 mode on {Nr}x{Nt}"
        f_b, g_b, inf_b = best
        tau_b = 1.0 / g_b
        conv_f.append(f_b)
        conv_tau.append(tau_b)
        print(f"  Grid {Nr:2d}x{Nt:2d}: f={f_b:6.2f} Hz, tau={tau_b*1e3:5.2f} ms, th_pk={inf_b['th_pk_deg']:4.1f} deg, "
              f"a_foot(19deg)={inf_b['a19']:.2e}, xi_str={inf_b['xi_strain']/100:5.1f} m")
    rel_df = abs(conv_f[-1] - conv_f[-2]) / conv_f[-1]
    rel_dtau = abs(conv_tau[-1] - conv_tau[-2]) / conv_tau[-1]
    print(f"  Mesh convergence (28x22 -> 36x28): df/f = {100*rel_df:.2f}%, dtau/tau = {100*rel_dtau:.2f}%")
    assert rel_df < 0.015 and rel_dtau < 0.05, "2D FEM mesh convergence failed"

    print("\n--- 2D Axisymmetric GR FEM: Normal vs Type-II SC Core & Equatorial Decoupling (S1 & S2) ---")
    for name, st, f_t1 in [("S1", s1, 838.0), ("S2", s2, 660.0)]:
        for B_p in (8.0e14, 1.5e15, 2.0e15):
            if name == "S2" and B_p == 2.0e15:
                continue
            row = []
            for sc in (False, True):
                M2, K2, C2, rn, tn, ntd = assemble_2d_gr_fem(st, Nr=24, Nt=20, B_pole=B_p, parity='odd', supercond=sc)
                ms = solve_qep_modes(M2, K2, C2, f_t1, k_eigs=20)
                best = None
                for f, g, y in ms:
                    info = analyze_2d_mode(st, y, M2, rn, tn, ntd, f)
                    if info['n_rad'] == 1 and 500.0 < f < 1050.0:
                        if best is None or g < best[1]:
                            best = (f, g, info)
                assert best is not None
                f_b, g_b, inf_b = best
                row.append((f_b, 1.0 / g_b, inf_b))
            fn, taun, infn = row[0]
            fs, taus, infs = row[1]
            print(f"  {name} B={B_p:.1e} G (odd n=1 eq-waveguide): f={fn:6.1f} Hz | "
                  f"tau_norm={taun*1e3:5.1f} ms, tau_SC={taus*1e3:5.1f} ms (SC/norm={taus/taun:.2f}) | "
                  f"th_pk={infn['th_pk_deg']:4.1f} deg, a_foot(19deg)={infn['a19']:.2e}")
            assert taus < taun * 0.70, "Type-II SC must strongly reduce equatorial waveguide lifetime"
            assert infn['a19'] < 1e-2, "Equatorial waveguide must decouple from theta_*=19 deg footpoint"

    return s1, s2, s1_energies, s1_sigma_eff, s1_strain


# =============================================================================
# MODULE 2: EXTERIOR DIPOLAR ALFVEN CONTINUUM RESONANT ABSORPTION THEOREM
# =============================================================================
def angular_profile(mode, th):
    if mode == 'ell2':
        return 2.0 * np.cos(th)
    if mode == 'ell3':
        norm3 = 16.0 / (3.0 * np.sqrt(15.0))
        return (5.0 * np.cos(th)**2 - 1.0) / norm3
    raise ValueError(mode)


def solve_dipole_shell(Rm, omega, Q_ext, Y_N, Y_S, R_star, B_pole, N_u=140):
    """Solve exact reduced dipole Alfven ODE: Y'' + (omega R_max/c)^2 (1+i/Q)(1+3 mu^2) Y = 0."""
    c0 = np.sqrt(1.0 - 1.0 / Rm)
    mu = np.linspace(-c0, c0, N_u + 1)
    h = mu[1] - mu[0]
    k2_eff = (omega * Rm * R_star / c)**2 * (1.0 + 1j / Q_ext)
    n_int = N_u - 1
    ab = np.zeros((3, n_int), dtype=np.complex128)
    ab[0, 1:] = 1.0 / h**2
    ab[1, :] = -2.0 / h**2 + k2_eff * (1.0 + 3.0 * mu[1:-1]**2)
    ab[2, :-1] = 1.0 / h**2
    rhs = np.zeros(n_int, dtype=np.complex128)
    rhs[0] = -Y_S / h**2
    rhs[-1] = -Y_N / h**2
    Y = np.zeros(N_u + 1, dtype=np.complex128)
    Y[0], Y[-1] = Y_S, Y_N
    Y[1:-1] = solve_banded((1, 1), ab, rhs)
    dY_dmu = np.gradient(Y, mu, edge_order=2)
    dY_N = (3.0 * Y[-1] - 4.0 * Y[-2] + Y[-3]) / (2.0 * h)
    dY_S = (-3.0 * Y[0] + 4.0 * Y[1] - Y[2]) / (2.0 * h)

    dpsi_dRm = 0.5 * B_pole * R_star**2 / (Rm**2)
    I_elec = np.trapezoid((1.0 + 3.0 * mu**2) * np.abs(Y)**2, mu)
    I_mag = np.trapezoid(np.abs(dY_dmu)**2, mu)
    dE_elec = (B_pole * R_star**3 / 16.0) * (omega / c)**2 * dpsi_dRm * I_elec
    dE_mag = (B_pole * R_star**3 / 16.0) * (1.0 / (Rm * R_star)**2) * dpsi_dRm * I_mag
    flux_im = -np.imag(np.conj(Y[-1]) * dY_N - np.conj(Y[0]) * dY_S)
    dP = (omega * B_pole * R_star**3 / (8.0 * (Rm * R_star)**2)) * dpsi_dRm * flux_im
    dB_B = np.abs(dY_dmu) * (1.0 - mu**2)**1.5 / np.sqrt(1.0 + 3.0 * mu**2)
    return mu, Y, dY_dmu, dB_B, dE_elec, dE_mag, dP


def dirichlet_eigenmodes(Rm, N_u=220, n_modes=8):
    c0 = np.sqrt(1.0 - 1.0 / Rm)
    mu = np.linspace(-c0, c0, N_u + 1)
    h = mu[1] - mu[0]
    w = 1.0 + 3.0 * mu[1:-1]**2
    inv_sw = 1.0 / np.sqrt(w)
    d_main = (2.0 / h**2) * (inv_sw**2)
    d_off = (-1.0 / h**2) * (inv_sw[:-1] * inv_sw[1:])
    vals, vecs = eigh_tridiagonal(d_main, d_off, select='i', select_range=(0, n_modes - 1))
    sN = np.zeros(n_modes)
    sS = np.zeros(n_modes)
    for k in range(n_modes):
        phi = np.zeros(N_u + 1)
        phi[1:-1] = vecs[:, k] * inv_sw
        norm = np.sqrt(np.trapezoid((1.0 + 3.0 * mu**2) * phi**2, mu))
        phi /= norm
        sN[k] = (3.0 * phi[-1] - 4.0 * phi[-2] + phi[-3]) / (2.0 * h)
        sS[k] = (-3.0 * phi[0] + 4.0 * phi[1] - phi[2]) / (2.0 * h)
    return vals, sN, sS


def exact_residue_power(f_Hz, mode, B_pole, xi_R, R_star, R_open=35.0, n_max=10):
    """Exact Q_ext -> infinity Sokhotski-Plemelj / Cauchy-residue absorbed power."""
    omega = 2.0 * np.pi * f_Hz
    P_sum = 0.0
    shells = []
    for n in range(1, n_max + 1):
        if mode == 'ell3' and (n % 2 == 0):
            continue
        if mode == 'ell2' and (n % 2 == 1):
            continue

        def g(Rm):
            vals, _, _ = dirichlet_eigenmodes(Rm, N_u=160, n_modes=n)
            return vals[n - 1] - (omega * Rm * R_star / c)**2

        if g(1.05) * g(R_open) > 0:
            continue
        R_res = brentq(g, 1.05, R_open, xtol=1e-7)
        dR = 1e-3 * R_res
        dg_dR = (g(R_res + dR) - g(R_res - dR)) / (2.0 * dR)
        _, sN, sS = dirichlet_eigenmodes(R_res, N_u=260, n_modes=n)
        th_s = np.arcsin(np.sqrt(1.0 / R_res))
        Y_N = xi_R * angular_profile(mode, th_s)
        Y_S = xi_R * angular_profile(mode, np.pi - th_s)
        drive = Y_N * sN[n - 1] - Y_S * sS[n - 1]
        P_n = (np.pi * omega * B_pole**2 * R_star**3 / (16.0 * R_res**4)) * abs(drive)**2 / abs(dg_dR)
        P_sum += P_n
        shells.append((n, R_res, P_n))
    return P_sum, shells


def compute_footpoint_Q(star, f_Hz, B_pole, R_res, m_harm, eps_Xc=0.10, supercond=False):
    """Stratified 1D GR crust+ocean+radiating-core footpoint reflection ODE -> Q_foot."""
    omega = 2.0 * np.pi * f_Hz
    th_s = np.arcsin(np.sqrt(1.0 / R_res))
    R_s = star['R']
    R_cc = star['R_cc']
    Br_s = B_pole * np.cos(th_s)
    B_surf = 0.5 * B_pole * np.sqrt(1.0 + 3.0 * np.cos(th_s)**2)
    Br_cc = B_pole * (R_s / R_cc)**3 * np.cos(th_s)
    if supercond:
        Z_core = np.sqrt(Br_cc * H_c1 * eps_Xc * star['rho_cc'] / (4.0 * np.pi))
    else:
        Z_core = Br_cc * np.sqrt(eps_Xc * star['rho_cc'] / (4.0 * np.pi))

    Y0 = 1.0 + 0.0j
    S0 = -1j * omega * (R_cc**4) * Z_core * Y0

    def rhs(r, u):
        Y = u[0] + 1j * u[1]
        S = u[2] + 1j * u[3]
        rhoq = 10.0**np.interp(r, star['r'], np.log10(star['rho']))
        Pq = 10.0**np.interp(r, star['r'], np.log10(star['P']))
        muq = mu_of_rho(np.array([rhoq]))[0]
        eL = np.interp(r, star['r'], star['e_Lam'])
        eP = np.interp(r, star['r'], star['e_Phi'])
        Br = B_pole * (R_s / r)**3 * np.cos(th_s)
        B_tot = 0.5 * B_pole * (R_s / r)**3 * np.sqrt(1.0 + 3.0 * np.cos(th_s)**2)
        A = (eP / eL) * (muq + Br**2 / (4.0 * np.pi)) * (r**4)
        B_m = (eL / eP) * (rhoq + Pq / c**2 + B_tot**2 / (4.0 * np.pi * c**2)) * (r**4)
        dY = S / A
        dS = -omega**2 * B_m * Y
        return [dY.real, dY.imag, dS.real, dS.imag]

    sol = solve_ivp(rhs, [R_cc, R_s], [Y0.real, Y0.imag, S0.real, S0.imag],
                    max_step=5e2, rtol=1e-10, atol=1e-10)
    Y_top = sol.y[0, -1] + 1j * sol.y[1, -1]
    S_top = sol.y[2, -1] + 1j * sol.y[3, -1]
    Z_mag = Br_s * B_surf / (4.0 * np.pi * c)
    denom = 1j * omega * (R_s**4) * Z_mag
    Y_up = 0.5 * (Y_top + S_top / denom)
    Y_dn = 0.5 * (Y_top - S_top / denom)
    T_foot = 1.0 - abs(Y_up / Y_dn)**2
    Q_foot = m_harm * np.pi / (-np.log(max(1.0 - T_foot, 1e-15)))
    return T_foot, Q_foot


def run_module_2(s1, s1_energies, s1_sigma_eff):
    print("\n" + "=" * 84)
    print("MODULE 2: EXTERIOR DIPOLAR ALFVEN CONTINUUM RESONANT ABSORPTION THEOREM & Q_ext")
    print("=" * 84)
    R_s = s1['R']
    B_ref = 1.5e15
    xi_ref = 1.0e-3

    # Benchmark 1: Static limit exactness (ell=2, f=0.01 Hz -> tilde_J = 8 (xi/R) tilde_psi)
    R_test = np.linspace(2.0, 12.0, 80)
    psi_t = 1.0 / (2.0 * R_test)
    I_eq = np.zeros(len(R_test), dtype=np.complex128)
    for i, Rm in enumerate(R_test):
        th_s = np.arcsin(np.sqrt(1.0 / Rm))
        YN = 5e-3 * angular_profile('ell2', th_s)
        _, _, dY, _, _, _, _ = solve_dipole_shell(Rm, 2 * np.pi * 0.01, 100.0, YN, -YN, R_s, B_ref, N_u=60)
        I_eq[i] = dY[30] / (2.0 * Rm**2)
    J_num = np.abs(np.gradient(I_eq, psi_t, edge_order=2))
    J_exact = 8.0 * 5e-3 * psi_t
    err_static = np.max(np.abs(J_num - J_exact) / J_exact)
    print(f"Benchmark 1 (Static limit ell=2, tilde_J = 8 (xi/R) tilde_psi): max rel err = {err_static:.2e}")
    assert err_static < 1e-6, "Static limit benchmark failed"

    # Benchmark 2: Exact energy conservation identity dP_in = (2 omega / Q_ext) dE_elec
    _, _, _, _, dEe, _, dPi = solve_dipole_shell(9.28, 2 * np.pi * 625.0, 10.0, 1e-3, 1e-3, R_s, B_ref, N_u=200)
    err_econ = abs(dPi - (2.0 * 2 * np.pi * 625.0 / 10.0) * dEe) / dPi
    print(f"Benchmark 2 (Shell energy conservation dP_in = 2*omega*dE_elec/Q): rel err = {err_econ:.2e}")
    assert err_econ < 1e-3, "Shell energy conservation failed"

    # Theorem Verification: Exact Cauchy-residue vs numerical BVP integral across Q_ext
    print(f"\n--- Resonant Absorption Theorem Verification (B_pole={B_ref:.1e} G, xi/R={xi_ref:.1e}) ---")
    P_res_map = {}
    R_cut_map = {(625.0, 'ell3'): 32.0, (625.0, 'ell2'): 35.0,
                 (1840.0, 'ell2'): 20.0, (1840.0, 'ell3'): 20.0}
    for f_Hz, mode in ((625.0, 'ell3'), (625.0, 'ell2'), (1840.0, 'ell2'), (1840.0, 'ell3'), (92.5, 'ell3'), (30.0, 'ell2')):
        P_100, sh_100 = exact_residue_power(f_Hz, mode, B_ref, xi_ref, R_s, R_open=100.0)
        P_35 = sum(p for _, r, p in sh_100 if r <= 35.0)
        P_15 = sum(p for _, r, p in sh_100 if r <= 15.0)
        P_10 = sum(p for _, r, p in sh_100 if r <= 10.0)
        P_res_map[(f_Hz, mode)] = (P_35, P_100, sh_100)
        sh_str = ", ".join([f"n={n}@R={r:.2f}R*({p:.2e})" for n, r, p in sh_100[:3]])
        print(f"  f={f_Hz:6.1f} Hz ({mode}): P_exact(<10R*)={P_10:.3e} | P(<15R*)={P_15:.3e} | "
              f"P(<35R*)={P_35:.3e} | P(<100R*)={P_100:.3e} erg/s")
        if sh_str:
            print(f"     Resonant shells: {sh_str}")

        if f_Hz in (625.0, 1840.0):
            R_cut = R_cut_map[(f_Hz, mode)]
            P_cut = sum(p for _, r, p in sh_100 if r <= R_cut)
            omega = 2.0 * np.pi * f_Hz
            res_locs = [r for _, r, _ in sh_100 if r <= R_cut]
            q_line = []
            errs = {}
            for Q_ext in (10, 30, 100, 300):
                pts = [np.geomspace(1.15, R_cut, 280)]
                for rr in res_locs:
                    w_res = rr / Q_ext
                    pts.append(np.linspace(max(1.15, rr - 15 * w_res), min(R_cut, rr + 15 * w_res), 180))
                    pts.append(np.linspace(max(1.15, rr - 2 * w_res), min(R_cut, rr + 2 * w_res), 100))
                R_arr = np.unique(np.concatenate(pts))
                dP_arr = np.zeros(len(R_arr))
                max_dB = 0.0
                for i, Rm in enumerate(R_arr):
                    th_s = np.arcsin(np.sqrt(1.0 / Rm))
                    YN = xi_ref * angular_profile(mode, th_s)
                    YS = xi_ref * angular_profile(mode, np.pi - th_s)
                    _, _, _, dB_B, _, _, dP = solve_dipole_shell(Rm, omega, Q_ext, YN, YS, R_s, B_ref, N_u=140)
                    dP_arr[i] = dP
                    if Rm <= 15.0:
                        max_dB = max(max_dB, float(np.max(dB_B)))
                P_num = np.trapezoid(dP_arr, R_arr)
                rel = (P_num - P_cut) / P_cut
                errs[Q_ext] = abs(rel)
                q_line.append(f"Q={Q_ext}: {P_num:.3e} ({100*rel:+.2f}%, dB/B={max_dB:.3f})")
            print(f"     BVP (<{R_cut:.0f}R*, P_ex={P_cut:.3e}): " + " | ".join(q_line))
            assert errs[300] < 0.02, f"Q->inf residue mismatch at {f_Hz} Hz {mode}: {errs[300]}"
            assert errs[300] < 0.5 * errs[100] + 1e-3, f"Expected O(1/Q) convergence at {f_Hz} Hz {mode}"

    # Consequences: Exterior damping ceiling tau_mag,ext (f_core=0!) & luminosity ceiling
    print("\n--- Consequence 1: Intrinsic Exterior Magnetospheric Damping Ceiling (even for f_core = 0!) ---")
    print("  (a) Closed-dipole continuum tau_mag,ext = 2 E_crust(f_obs) / P_abs,mag(<35R*) & Luminosity ceiling (P<=1e42 erg/s):")
    ang_l2 = 2.0 * np.pi * (16.0 / 15.0)
    for B_p in (8.0e14, 1.5e15, 2.0e15):
        B_fac = (B_p / B_ref)**2
        # Mode energy at observed QPO frequency f_obs using exact S1 effective vibrating column density Sigma_eff(B, n)
        xi_c = 1e-3 * R_s
        E625_1e3 = 0.5 * s1_sigma_eff[(B_p, 1)] * (2.0 * np.pi * 625.0)**2 * ang_l2 * R_s**2 * xi_c**2
        E1840_1e3 = 0.5 * s1_sigma_eff[(B_p, 3)] * (2.0 * np.pi * 1840.0)**2 * ang_l2 * R_s**2 * xi_c**2
        E92_1e3 = 0.5 * s1_sigma_eff[(B_p, 0)] * (2.0 * np.pi * 92.5)**2 * ang_l2 * R_s**2 * xi_c**2
        P625_l3 = P_res_map[(625.0, 'ell3')][0] * B_fac
        P625_l2 = P_res_map[(625.0, 'ell2')][0] * B_fac
        P1840_l2 = P_res_map[(1840.0, 'ell2')][0] * B_fac
        P1840_l3 = P_res_map[(1840.0, 'ell3')][0] * B_fac
        P92_l3 = P_res_map[(92.5, 'ell3')][1] * B_fac
        tau_625_l3 = 2.0 * E625_1e3 / P625_l3
        tau_625_l2 = 2.0 * E625_1e3 / P625_l2
        tau_1840_l2 = 2.0 * E1840_1e3 / P1840_l2
        tau_1840_l3 = 2.0 * E1840_1e3 / P1840_l3
        tau_92 = 2.0 * E92_1e3 / P92_l3
        xi_lum_625 = 1e-3 * np.sqrt(1e42 / P625_l3)
        xi_lum_1840 = 1e-3 * np.sqrt(1e42 / P1840_l2)
        print(f"  B={B_p:.1e} G: tau_mag,ext(625 l=3)={tau_625_l3:4.2f}s (l=2:{tau_625_l2:5.2f}s) | "
              f"tau_mag,ext(1840 l=2)={tau_1840_l2:4.2f}s (l=3:{tau_1840_l3:4.2f}s) | "
              f"tau_mag,ext(92.5Hz,<100R*)={tau_92:.0f}s")
        print(f"     Global luminosity ceiling (P_abs<=1e42): xi/R(625 l=3)<={xi_lum_625:.2e} ({xi_lum_625*R_s/100:.2f}m), "
              f"xi/R(1840 l=2)<={xi_lum_1840:.2e} ({xi_lum_1840*R_s/100:.2f}m)")
        assert tau_625_l3 < 3.0 and tau_1840_l2 < 1.0, "High-f exterior damping must be O(0.1-2.5 s)"
        assert tau_92 > 150.0, "Low-f modes must remain weakly damped by exterior continuum"

    print("  (b) Open polar flux-tube radiation damping tau_open,ext = 8 pi c Sigma_eff / B_pole^2 (cap-area independent!):")
    for B_p in (8.0e14, 1.5e15, 2.0e15):
        sig1 = s1_sigma_eff[(B_p, 1)]
        sig3 = s1_sigma_eff[(B_p, 3)]
        t_op1 = 8.0 * np.pi * c * sig1 / (B_p**2)
        t_op3 = 8.0 * np.pi * c * sig3 / (B_p**2)
        print(f"  B={B_p:.1e} G: n=1 Sig_eff={sig1:.2e} -> tau_open,ext={t_op1:.3f} s | "
              f"n=3 Sig_eff={sig3:.2e} -> tau_open,ext={t_op3:.3f} s")

    # Physical Q_ext budget: Q_foot (stratified ODE), Q_drag (closed-form identity), Q_nl
    print("\n--- Physical Q_ext Budget: Q_foot (Crust+Ocean+Core ODE) & Q_drag (Giant Flare Drag) ---")
    for f_Hz, R_res, m_h in ((625.0, 9.28, 1), (1840.0, 5.80, 2)):
        for B_p in (8.0e14, 1.5e15, 2.0e15):
            Tf_n, Qf_n = compute_footpoint_Q(s1, f_Hz, B_p, R_res, m_h, supercond=False)
            Tf_s, Qf_s = compute_footpoint_Q(s1, f_Hz, B_p, R_res, m_h, supercond=True)
            print(f"  f={f_Hz:4.0f} Hz (R={R_res:.2f}R*, m={m_h}), B={B_p:.1e} G: "
                  f"Norm T_foot={Tf_n:.4f} (Q_foot={Qf_n:6.1f}) | SC T_foot={Tf_s:.4f} (Q_foot={Qf_s:6.1f})")
            assert Qf_n > 50.0 and Qf_s > 50.0

    print("  Radiation drag (exact identity e B / F_rad = (4/pi) B^2 r^2 c / L_X, B_pole=1.5e15 G):")
    for f_Hz, R_res in ((625.0, 9.28), (1840.0, 5.80)):
        omega = 2.0 * np.pi * f_Hz
        r_cm = R_res * R_s
        B_eq = 0.5 * B_ref * R_res**(-3)
        for L_X in (1e41, 1e42):
            F_rad = (np.pi * r_e * m_e * c / (4.0 * e_esu * B_eq)) * (L_X / r_cm**2)
            tau_relax = m_e * c / F_rad
            eB_Frad = e_esu * B_eq / F_rad
            eB_Frad_exact = (4.0 / np.pi) * (B_eq**2 * r_cm**2 * c) / L_X
            assert abs(eB_Frad - eB_Frad_exact) / eB_Frad_exact < 1e-12
            Q_drag = (omega * r_cm / c) * (0.1 * eB_Frad) / 10.0  # dB/B=0.1, Q=10
            print(f"    f={f_Hz:4.0f} Hz (R={R_res:.2f}R*, B_eq={B_eq:.2e}G), L_X={L_X:.0e}: "
                  f"tau_relax={tau_relax:.2e} s, eB/F_rad={eB_Frad:.2e}, Q_drag={Q_drag:.2e}")
            assert tau_relax < 1e-10 and Q_drag > 1e4

    return P_res_map


# =============================================================================
# MODULE 3: EXACT FOURIER-RECTIFICATION NO-GO THEOREM & GLOBAL CURRENT-RCS BOUND
# =============================================================================
def dipole_bvp_J_grid(f_Hz, mode, Q_ext, xi_R, R_arr, R_star, N_u=60):
    omega = 2.0 * np.pi * f_Hz
    N_R = len(R_arr)
    u_grid = np.linspace(-1.0, 1.0, N_u + 1)
    h_u = u_grid[1] - u_grid[0]
    tilde_I = np.zeros((N_R, N_u + 1), dtype=np.complex128)
    psi_arr = 1.0 / (2.0 * R_arr)
    for i, Rm in enumerate(R_arr):
        c0 = np.sqrt(1.0 - 1.0 / Rm)
        mu = c0 * u_grid
        h = c0 * h_u
        th_s = np.arcsin(np.sqrt(1.0 / Rm))
        Y_N = xi_R * angular_profile(mode, th_s)
        Y_S = xi_R * angular_profile(mode, np.pi - th_s)
        k2_eff = (omega * Rm * R_star / c)**2 * (1.0 + 1j / Q_ext)
        n_int = N_u - 1
        ab = np.zeros((3, n_int), dtype=np.complex128)
        ab[0, 1:] = 1.0 / h**2
        ab[1, :] = -2.0 / h**2 + k2_eff * (1.0 + 3.0 * mu[1:-1]**2)
        ab[2, :-1] = 1.0 / h**2
        rhs = np.zeros(n_int, dtype=np.complex128)
        rhs[0] = -Y_S / h**2
        rhs[-1] = -Y_N / h**2
        Y = np.zeros(N_u + 1, dtype=np.complex128)
        Y[0], Y[-1] = Y_S, Y_N
        Y[1:-1] = solve_banded((1, 1), ab, rhs)
        dY_dmu = np.gradient(Y, mu, edge_order=2)
        tilde_I[i, :] = dY_dmu / (2.0 * Rm**2)
    dI_dpsi = np.gradient(tilde_I, psi_arr, axis=0, edge_order=2)
    dI_du = np.gradient(tilde_I, u_grid, axis=1, edge_order=2)
    c0_2d = np.sqrt(1.0 - 1.0 / R_arr)[:, None]
    psi_2d = psi_arr[:, None]
    u_2d = u_grid[None, :]
    mu_2d = u_2d * c0_2d
    geom_u = -2.0 * u_2d * (1.0 - mu_2d**2) / (psi_2d * (1.0 + 3.0 * mu_2d**2)) + u_2d / (c0_2d**2)
    return u_grid, dI_dpsi + dI_du * geom_u


def run_module_3(R_star):
    print("\n" + "=" * 84)
    print("MODULE 3: EXACT FOURIER-RECTIFICATION THEOREM & GLOBAL CURRENT-DRIVEN RCS BOUND")
    print("=" * 84)
    phi = np.linspace(0.0, 2.0 * np.pi, 32768, endpoint=False)
    print("--- Analytic Fourier Rectification Theorem for |1 + eta cos(phi)| ---")
    for eta in (0.5, 1.0, 2.0, 5.0, 15.0, 100.0):
        fv = np.abs(1.0 + eta * np.cos(phi))
        a0_n = float(np.mean(fv))
        a1_n = float(2.0 * np.mean(fv * np.cos(phi)))
        a2_n = float(2.0 * np.mean(fv * np.cos(2.0 * phi)))
        if eta <= 1.0:
            a0, a1, a2 = 1.0, eta, 0.0
        else:
            s = np.sqrt(1.0 - 1.0 / eta**2)
            asi = np.arcsin(1.0 / eta)
            a0 = (2.0 / np.pi) * (asi + eta * s)
            a1 = (2.0 / np.pi) * (s + eta * asi)
            a2 = (4.0 / (3.0 * np.pi)) * eta * s**3
        err = max(abs(a0_n - a0), abs(a1_n - a1), abs(a2_n - a2))
        assert err < 1e-6, f"Fourier rectification analytic formula error {err}"
        assert a1 <= 4.0 / np.pi + 1e-12, "a1 must be bounded by 4/pi"
        print(f"  eta={eta:5.1f}: a0={a0:6.3f}, a1={a1:6.4f} (<=4/pi={4/np.pi:.4f}), a2={a2:6.3f} | "
              f"rms1={100*a1/(np.sqrt(2)*a0):5.2f}%, rms2={100*a2/(np.sqrt(2)*a0):5.2f}%, "
              f"a2/a1={a2/a1:5.2f} (err={err:.1e})")

    # Global band-integrated sweep over ALL viewing colatitudes theta_v in [15, 85] deg
    print("\n--- Global Upper Bound on Pure Current-Driven RCS (beta_e=0.72, B=2e15 G, max over theta_v in 15..85 deg) ---")
    B_p = 2.0e15
    E_cyc_p = E_cyc_12 * (B_p / 1e12)
    Delta_phi_bg = 0.5
    M_pm = 2.0
    beta_e = 0.72
    gamma_e = 1.0 / np.sqrt(1.0 - beta_e**2)
    E_i = np.geomspace(1.0, 250.0, 200)
    dE_i = np.gradient(E_i)
    phi_k = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
    mu_p = np.linspace(-1.0, 1.0, 21)
    w_mup = (1.0 + mu_p**2)
    w_mup /= np.sum(w_mup)
    bands = ((2, 45), (25, 100), (100, 200))
    th_grid = np.arange(15.0, 89.0, 5.0)

    configs = [
        (625.0, 'ell3', 3e-4, 5.0),
        (625.0, 'ell3', 3e-4, 11.0),
        (625.0, 'ell3', 1e-3, 11.0),
        (625.0, 'ell3', 6e-3, 11.0),
        (1840.0, 'ell2', 3e-4, 7.5),
    ]
    for f_Hz, mode, xi_R, kT in configs:
        w_seed = (E_i**2 / np.expm1(E_i / kT)) * dE_i
        print(f"  f={f_Hz:4.0f} Hz ({mode}), xi/R={xi_R:.1e}, kT={kT:4.1f} keV:")
        for Q_ext in (3, 10, 30, 100):
            N_R = max(480, int(16 * Q_ext))
            R_arr = np.geomspace(1.2, 35.0, N_R)
            u_grid, tilde_J = dipole_bvp_J_grid(f_Hz, mode, Q_ext, xi_R, R_arr, R_star, N_u=60)
            best_1f = np.zeros(3)
            best_2f = np.zeros(3)
            best_th = np.zeros(3)
            for th_deg in th_grid:
                th = np.radians(th_deg)
                mu_v = np.cos(th)
                sin2_th = np.sin(th)**2
                w_th = np.sqrt(1.0 + 3.0 * mu_v**2)
                mu_B = 2.0 * mu_v / w_th
                for s_dir in (+1.0, -1.0):
                    dop = gamma_e * (1.0 - s_dir * beta_e * mu_B)
                    r_res_R = (E_cyc_p * 0.5 * w_th / (dop * E_i))**(1.0 / 3.0)
                    Rm_E = r_res_R / sin2_th
                    J_bg_E = Delta_phi_bg / Rm_E
                    J_w_E = np.zeros(len(E_i), dtype=np.complex128)
                    valid = (Rm_E >= R_arr[0]) & (Rm_E <= R_arr[-1]) & (r_res_R > 1.05)
                    if np.any(valid):
                        rm_v = Rm_E[valid]
                        u_v = mu_v / np.sqrt(1.0 - 1.0 / rm_v)
                        ok = np.abs(u_v) <= 1.0
                        if np.any(ok):
                            idxs = np.where(valid)[0][ok]
                            rm_ok, u_ok = rm_v[ok], u_v[ok]
                            ir = np.clip(np.searchsorted(R_arr, rm_ok) - 1, 0, len(R_arr) - 2)
                            fr = (rm_ok - R_arr[ir]) / (R_arr[ir + 1] - R_arr[ir])
                            iu = np.clip(np.searchsorted(u_grid, u_ok) - 1, 0, len(u_grid) - 2)
                            fu = (u_ok - u_grid[iu]) / (u_grid[iu + 1] - u_grid[iu])
                            J_w_E[idxs] = (
                                (1 - fr) * (1 - fu) * tilde_J[ir, iu]
                                + fr * (1 - fu) * tilde_J[ir + 1, iu]
                                + (1 - fr) * fu * tilde_J[ir, iu + 1]
                                + fr * fu * tilde_J[ir + 1, iu + 1]
                            )
                    mup_i = (mu_B - s_dir * beta_e) / (1.0 - s_dir * beta_e * mu_B)
                    pref = (np.pi / 2.0) * (0.5 * M_pm / beta_e) * (r_res_R / 3.0) * 0.5 * (1.0 + mup_i**2) * (1.0 - s_dir * beta_e * mu_B)
                    J_tot = np.abs(J_bg_E[:, None] + np.real(J_w_E[:, None] * np.exp(-1j * phi_k[None, :])))
                    tau = np.where(valid[:, None], pref[:, None] * J_tot, 0.0)
                    if s_dir > 0:
                        tau_p, dop_p = tau, dop
                    else:
                        tau_m, dop_m = tau, dop
                tau_tot = tau_p + tau_m
                p_tot = 1.0 - np.exp(-tau_tot)
                frac_p = np.where(tau_tot > 1e-12, tau_p / (tau_tot + 1e-30), 0.5)
                for ib, (E1, E2) in enumerate(bands):
                    in_b = (E_i >= E1) & (E_i <= E2)
                    F = np.sum(w_seed[in_b, None] * (1.0 - p_tot[in_b, :]), axis=0)
                    Ef_p = gamma_e * dop_p * E_i[:, None] * (1.0 + beta_e * mu_p[None, :])
                    in_bp = ((Ef_p >= E1) & (Ef_p <= E2)) @ w_mup
                    F += np.sum((w_seed * in_bp)[:, None] * p_tot * frac_p, axis=0)
                    Ef_m = gamma_e * dop_m * E_i[:, None] * (1.0 - beta_e * mu_p[None, :])
                    in_bm = ((Ef_m >= E1) & (Ef_m <= E2)) @ w_mup
                    F += np.sum((w_seed * in_bm)[:, None] * p_tot * (1.0 - frac_p), axis=0)
                    F0 = float(np.mean(F))
                    if F0 > 0:
                        r1 = 100.0 * (2.0 * abs(np.mean(F * np.exp(-1j * phi_k))) / np.sqrt(2.0)) / F0
                        r2 = 100.0 * (2.0 * abs(np.mean(F * np.exp(-2j * phi_k))) / np.sqrt(2.0)) / F0
                        if r1 > best_1f[ib]:
                            best_1f[ib], best_2f[ib], best_th[ib] = r1, r2, th_deg
            print(f"    Q={Q_ext:3d}: [2-45]={best_1f[0]:5.2f}%(2f={best_2f[0]:4.2f}%@{best_th[0]:2.0f}d) | "
                  f"[25-100]={best_1f[1]:5.2f}%(2f={best_2f[1]:4.2f}%@{best_th[1]:2.0f}d) | "
                  f"[100-200]={best_1f[2]:5.2f}%(2f={best_2f[2]:4.2f}%@{best_th[2]:2.0f}d)")
            if xi_R == 3e-4 and kT == 5.0:
                assert best_1f[0] < 2.2, "Cool-epoch 2-45 keV current-RCS must remain < 2.2%"
            if xi_R == 3e-4 and f_Hz == 1840.0:
                assert best_1f[0] < 3.6, "1840 Hz 2-45 keV current-RCS must remain < 3.6%"
            if xi_R == 6e-3 and Q_ext == 100:
                assert best_2f[2] > 15.0, "High-Q rectified current-RCS must generate strong 2f harmonic"


# =============================================================================
# MODULE 4: 3D TIME-RETARDED RADIATION-DRAG-LOCKED MAGNETIC-TILT RCS
# =============================================================================
def dipole_arc_length(Rm, cos_th, cos_th_s):
    def F(mu):
        return 0.5 * mu * np.sqrt(1.0 + 3.0 * mu**2) + (1.0 / (2.0 * np.sqrt(3.0))) * np.arcsinh(np.sqrt(3.0) * mu)
    return Rm * np.abs(F(cos_th_s) - F(cos_th))


def lyubarsky_pdf(E, T_eff):
    arg = E**2 / (T_eff * np.sqrt(E**2 + (3.0 * np.pi**2 / 5.0) * T_eff**2))
    return E**2 / np.expm1(np.clip(arg, 1e-8, 500.0))


def solve_bvp_dB_grid(f_Hz, mode, Q_ext, xi_R, R_arr, R_star, N_u=60):
    omega = 2.0 * np.pi * f_Hz
    u_grid = np.linspace(-1.0, 1.0, N_u + 1)
    h_u = u_grid[1] - u_grid[0]
    dB_B = np.zeros((len(R_arr), N_u + 1), dtype=np.complex128)
    for i, Rm in enumerate(R_arr):
        c0 = np.sqrt(1.0 - 1.0 / Rm)
        mu = c0 * u_grid
        h = c0 * h_u
        th_s = np.arcsin(np.sqrt(1.0 / Rm))
        Y_N = xi_R * angular_profile(mode, th_s)
        Y_S = xi_R * angular_profile(mode, np.pi - th_s)
        k2_eff = (omega * Rm * R_star / c)**2 * (1.0 + 1j / Q_ext)
        n_int = N_u - 1
        ab = np.zeros((3, n_int), dtype=np.complex128)
        ab[0, 1:] = 1.0 / h**2
        ab[1, :] = -2.0 / h**2 + k2_eff * (1.0 + 3.0 * mu[1:-1]**2)
        ab[2, :-1] = 1.0 / h**2
        rhs = np.zeros(n_int, dtype=np.complex128)
        rhs[0], rhs[-1] = -Y_S / h**2, -Y_N / h**2
        Y = np.zeros(N_u + 1, dtype=np.complex128)
        Y[0], Y[-1] = Y_S, Y_N
        Y[1:-1] = solve_banded((1, 1), ab, rhs)
        dY_dmu = np.gradient(Y, mu, edge_order=2)
        dB_B[i, :] = -dY_dmu * (1.0 - mu**2)**1.5 / np.sqrt(1.0 + 3.0 * mu**2)
    return u_grid, dB_B


def run_3d_drag_rcs(R_star, f_Hz, xi_R, B_pole=1.5e15, T_eff=5.0, psi_0=0.4,
                    fb_theta_deg=25.0, fb_half_angle_deg=20.0, wave_type='polar_alfven',
                    mode='ell3', Q_ext=10, N_a=16, N_p=24, N_E=100, LT_on=True, moving_rres=False):
    """
    Deterministic 3D time-retarded next-event-estimation transfer using Gauss-Legendre
    quadrature in cos(alpha), uniform azimuthal quadrature in phi_loc, and 2-point Gauss
    energy-bin quadrature with exact fractional-bin overlap on [E1, E2].
    """
    omega = 2.0 * np.pi * f_Hz
    E_cyc_p = E_cyc_12 * (B_pole / 1e12)

    if wave_type == 'closed_bvp':
        R_arr = np.geomspace(1.15, 45.0, max(450, int(15 * Q_ext)))
        u_grid, dB_B_grid = solve_bvp_dB_grid(f_Hz, mode, Q_ext, xi_R, R_arr, R_star, N_u=60)

    th_fb = np.radians(fb_theta_deg)
    r_fb_vec = 1.4 * np.array([np.sin(th_fb), 0.0, np.cos(th_fb)])
    ax = r_fb_vec / np.linalg.norm(r_fb_vec)
    e1 = np.array([np.cos(th_fb), 0.0, -np.sin(th_fb)])
    e2 = np.array([0.0, 1.0, 0.0])

    xi_gl, wi_gl = np.polynomial.legendre.leggauss(N_a)
    cmin = np.cos(np.radians(fb_half_angle_deg))
    ca_1d = 0.5 * (1.0 + cmin) + 0.5 * (1.0 - cmin) * xi_gl
    wa_1d = 0.5 * (1.0 - cmin) * wi_gl
    ph_1d = np.linspace(0.0, 2.0 * np.pi, N_p, endpoint=False)
    CA, PH = np.meshgrid(ca_1d, ph_1d, indexing='ij')
    WA, _ = np.meshgrid(wa_1d, ph_1d, indexing='ij')
    ca = CA.ravel()
    ph_d = PH.ravel()
    w_dir = WA.ravel() / N_p
    sa = np.sqrt(1.0 - ca**2)
    k_dir = ca[:, None] * ax[None, :] + (sa * np.cos(ph_d))[:, None] * e1[None, :] + (sa * np.sin(ph_d))[:, None] * e2[None, :]
    N_dir = len(ca)

    ln_edges = np.linspace(np.log(1.0), np.log(240.0), N_E + 1)
    E_lo = np.exp(ln_edges[:-1])
    E_hi = np.exp(ln_edges[1:])
    gp = (-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0))
    w_E = 0.5 * (E_hi - E_lo) * (
        lyubarsky_pdf(0.5 * (E_lo + E_hi) + 0.5 * (E_hi - E_lo) * gp[0], T_eff)
        + lyubarsky_pdf(0.5 * (E_lo + E_hi) + 0.5 * (E_hi - E_lo) * gp[1], T_eff)
    )
    E_mid = np.sqrt(E_lo * E_hi)

    k_i = np.repeat(k_dir, N_E, axis=0)
    E_i = np.tile(E_mid, N_dir)
    E_lo_all = np.tile(E_lo, N_dir)
    E_hi_all = np.tile(E_hi, N_dir)
    w_ray = np.repeat(w_dir, N_E) * np.tile(w_E, N_dir)
    N_rays = len(E_i)

    s = np.full(N_rays, 8.0)
    b_dot = np.sum(r_fb_vec[None, :] * k_i, axis=1)
    r_fb2 = float(np.dot(r_fb_vec, r_fb_vec))
    for _ in range(8):
        r_vec = r_fb_vec[None, :] + s[:, None] * k_i
        r_mag = np.linalg.norm(r_vec, axis=1)
        r_hat = r_vec / r_mag[:, None]
        cos_th = r_hat[:, 2]
        sin_th = np.sqrt(np.maximum(1.0 - cos_th**2, 1e-12))
        w_th = np.sqrt(1.0 + 3.0 * cos_th**2)
        B_pol_hat = (3.0 * cos_th[:, None] * r_hat - np.array([0.0, 0.0, 1.0])[None, :]) / w_th[:, None]
        rho_xy = np.sqrt(np.maximum(r_vec[:, 0]**2 + r_vec[:, 1]**2, 1e-16))
        e_phi = np.stack([-r_vec[:, 1] / rho_xy, r_vec[:, 0] / rho_xy, np.zeros(N_rays)], axis=1)
        psi_loc = psi_0 * sin_th
        B0_vec = B_pol_hat + psi_loc[:, None] * e_phi
        B0_norm = np.linalg.norm(B0_vec, axis=1)
        B0_hat = B0_vec / B0_norm[:, None]
        beta0 = np.clip(np.sum(B0_hat * k_i, axis=1), -0.995, 0.995)
        gam0 = 1.0 / np.sqrt(1.0 - beta0**2)
        r_target = (E_cyc_p * 0.5 * w_th * B0_norm * gam0 / E_i)**(1.0 / 3.0)
        s = np.maximum(-b_dot + np.sqrt(np.maximum(b_dot**2 + r_target**2 - r_fb2, 0.0)), 0.2)

    r_vec = r_fb_vec[None, :] + s[:, None] * k_i
    r_mag = np.linalg.norm(r_vec, axis=1)
    good = r_mag > 1.2
    r_vec, r_mag, k_i, E_i, w_ray = r_vec[good], r_mag[good], k_i[good], E_i[good], w_ray[good]
    E_lo_all, E_hi_all = E_lo_all[good], E_hi_all[good]
    s0, b_dot = s[good], b_dot[good]
    N_g = len(r_mag)

    def eval_geom(rv):
        rm = np.linalg.norm(rv, axis=1)
        rh = rv / rm[:, None]
        ct = rh[:, 2]
        st = np.sqrt(np.maximum(1.0 - ct**2, 1e-12))
        wt = np.sqrt(1.0 + 3.0 * ct**2)
        Bph = (3.0 * ct[:, None] * rh - np.array([0.0, 0.0, 1.0])[None, :]) / wt[:, None]
        rxy = np.sqrt(np.maximum(rv[:, 0]**2 + rv[:, 1]**2, 1e-16))
        eph = np.stack([-rv[:, 1] / rxy, rv[:, 0] / rxy, np.zeros(len(rm))], axis=1)
        psl = psi_0 * st
        B0n = np.sqrt(1.0 + psl**2)
        Rm_l = rm / (st**2)
        cts = np.sqrt(np.maximum(1.0 - (st**2) / rm, 0.0)) * np.where(ct >= 0, 1.0, -1.0)
        wts = np.sqrt(1.0 + 3.0 * cts**2)
        if wave_type == 'polar_alfven':
            s_arc = dipole_arc_length(Rm_l, ct, cts)
            amp_raw = (omega * R_star / c) * (rm**1.5) * np.sqrt(wts / wt) * xi_R
            amp = np.minimum(amp_raw, 0.8)
            dB_cplx = amp * B0n * np.exp(1j * omega * s_arc * R_star / c)
        elif wave_type == 'polar_packet':
            s_arc = dipole_arc_length(Rm_l, ct, cts)
            amp_raw = np.full(len(rm), xi_R)
            dB_cplx = amp_raw * B0n * np.exp(1j * omega * s_arc * R_star / c)
        elif wave_type == 'closed_bvp':
            dB_cplx = np.zeros(len(rm), dtype=np.complex128)
            valid = (Rm_l >= R_arr[0]) & (Rm_l <= R_arr[-1])
            if np.any(valid):
                rm_v = Rm_l[valid]
                u_v = ct[valid] / np.sqrt(1.0 - 1.0 / rm_v)
                ok = np.abs(u_v) <= 1.0
                if np.any(ok):
                    idxs = np.where(valid)[0][ok]
                    rm_ok, u_ok = rm_v[ok], u_v[ok]
                    ir = np.clip(np.searchsorted(R_arr, rm_ok) - 1, 0, len(R_arr) - 2)
                    fr = (rm_ok - R_arr[ir]) / (R_arr[ir + 1] - R_arr[ir])
                    iu = np.clip(np.searchsorted(u_grid, u_ok) - 1, 0, len(u_grid) - 2)
                    fu = (u_ok - u_grid[iu]) / (u_grid[iu + 1] - u_grid[iu])
                    val = (
                        (1 - fr) * (1 - fu) * dB_B_grid[ir, iu]
                        + fr * (1 - fu) * dB_B_grid[ir + 1, iu]
                        + (1 - fr) * fu * dB_B_grid[ir, iu + 1]
                        + fr * fu * dB_B_grid[ir + 1, iu + 1]
                    )
                    dB_cplx[idxs] = val * B0n[idxs]
            amp_raw = np.abs(dB_cplx) / B0n
        else:
            raise ValueError(wave_type)
        return rm, ct, st, wt, Bph, eph, psl, B0n, Rm_l, amp_raw, dB_cplx

    rm0, ct0, st0, wt0, Bph0, eph0, psl0, B0n0, Rm0, amp_raw0, dB0 = eval_geom(r_vec)
    th_foot = np.arcsin(np.minimum(1.0 / np.sqrt(np.maximum(Rm0, 1.01)), 1.0))
    # Weighted 90th percentile of footpoint colatitude
    order_th = np.argsort(th_foot)
    cdf_th = np.cumsum(w_ray[order_th]) / np.sum(w_ray)
    th_90 = float(th_foot[order_th][np.searchsorted(cdf_th, 0.90)])
    frac_sat = float(np.mean(amp_raw0 > 0.8))
    rms_dB = float(np.sqrt(np.average(amp_raw0**2, weights=w_ray)))
    mean_r = float(np.average(rm0, weights=w_ray))

    th_cap = np.linspace(0.0, th_90, 200)
    B0_cap = 0.5 * B_pole * np.sqrt(1.0 + 3.0 * np.cos(th_cap)**2)
    Br_cap = B_pole * np.cos(th_cap)
    P_A = float(
        (1.0 / (4.0 * c)) * (omega * xi_R * R_star)**2 * R_star**2
        * np.trapezoid(B0_cap * Br_cap * np.sin(th_cap), th_cap)
    )
    f_area_cap = 0.5 * (1.0 - np.cos(th_90))

    phi_obs_arr = np.linspace(0.0, 2.0 * np.pi, 24, endpoint=False)
    th_obs = np.radians(min(fb_theta_deg + 15.0, 85.0))
    n_obs_list = [np.array([np.sin(th_obs) * np.cos(p), np.sin(th_obs) * np.sin(p), np.cos(th_obs)]) for p in phi_obs_arr]
    M_phi = 16
    phi_qpo = np.linspace(0.0, 2.0 * np.pi, M_phi, endpoint=False)
    bands = ((2, 45), (25, 100), (100, 200))

    band_dc = np.zeros((len(n_obs_list), 3))
    band_r1 = np.zeros((len(n_obs_list), 3))
    band_r2 = np.zeros((len(n_obs_list), 3))

    def eval_phase(n_obs):
        phi_ret0 = omega * (r_vec @ n_obs) * R_star / c if LT_on else np.zeros(N_g)
        fb = np.zeros((3, M_phi))
        for ip, ph in enumerate(phi_qpo):
            if not moving_rres:
                dBp = np.real(dB0 * np.exp(-1j * (ph + phi_ret0)))
                B_vec = Bph0 + (psl0 + dBp)[:, None] * eph0
                B_hat = B_vec / np.linalg.norm(B_vec, axis=1)[:, None]
            else:
                s_cur = s0.copy()
                for _ in range(2):
                    rv_c = r_fb_vec[None, :] + s_cur[:, None] * k_i
                    _, _, _, wt_c, Bph_c, eph_c, psl_c, _, _, _, dB_c = eval_geom(rv_c)
                    pret_c = omega * (rv_c @ n_obs) * R_star / c if LT_on else np.zeros(N_g)
                    dBp_c = np.real(dB_c * np.exp(-1j * (ph + pret_c)))
                    B_vec = Bph_c + (psl_c + dBp_c)[:, None] * eph_c
                    B_norm = np.linalg.norm(B_vec, axis=1)
                    B_hat = B_vec / B_norm[:, None]
                    be_c = np.clip(np.sum(B_hat * k_i, axis=1), -0.995, 0.995)
                    ga_c = 1.0 / np.sqrt(1.0 - be_c**2)
                    rt_c = (E_cyc_p * 0.5 * wt_c * B_norm * ga_c / E_i)**(1.0 / 3.0)
                    s_cur = np.maximum(-b_dot + np.sqrt(np.maximum(b_dot**2 + rt_c**2 - r_fb2, 0.0)), 0.2)
            beta_e = np.clip(np.sum(B_hat * k_i, axis=1), -0.995, 0.995)
            gam2_inv = 1.0 - beta_e**2
            cos_Thf = B_hat @ n_obs
            denom = 1.0 - beta_e * cos_Thf
            cos_thf = (cos_Thf - beta_e) / denom
            dP_dOm = (3.0 / (16.0 * np.pi)) * (1.0 + cos_thf**2) * gam2_inv / (denom**2)
            gain = gam2_inv / denom
            Ef_lo = E_lo_all * gain
            Ef_hi = E_hi_all * gain
            wt_f = w_ray * dP_dOm
            for ib, (E1, E2) in enumerate(bands):
                ov = np.clip((np.minimum(Ef_hi, E2) - np.maximum(Ef_lo, E1)) / (Ef_hi - Ef_lo), 0.0, 1.0)
                fb[ib, ip] = np.sum(wt_f * ov)
        dc_v = np.mean(fb, axis=1)
        r1_v = np.zeros(3)
        r2_v = np.zeros(3)
        for ib in range(3):
            if dc_v[ib] > 0:
                r1_v[ib] = 100.0 * (2.0 * abs(np.mean(fb[ib] * np.exp(-1j * phi_qpo))) / np.sqrt(2.0)) / dc_v[ib]
                r2_v[ib] = 100.0 * (2.0 * abs(np.mean(fb[ib] * np.exp(-2j * phi_qpo))) / np.sqrt(2.0)) / dc_v[ib]
        return dc_v, r1_v, r2_v

    for irp, n_obs in enumerate(n_obs_list):
        band_dc[irp], band_r1[irp], band_r2[irp] = eval_phase(n_obs)

    rel0 = band_dc[:, 0] / np.max(band_dc[:, 0])
    vis = rel0 >= 0.30
    ie = int(np.where(vis)[0][np.argmax(band_r1[vis, 0])])
    it = int(np.argmax(band_dc[:, 0]))

    return dict(
        mean_r=mean_r, th_90_deg=np.degrees(th_90), f_area_cap=f_area_cap,
        P_A=P_A, rms_dB=rms_dB, frac_sat=frac_sat,
        edge_phi_deg=np.degrees(phi_obs_arr[ie]), edge_F_rel=float(rel0[ie]),
        edge_r1=band_r1[ie], edge_r2=band_r2[ie],
        top_r1=band_r1[it], top_r2=band_r2[it],
    )


def run_module_4(s1, s1_energies, s1_sigma_eff, s1_strain):
    print("\n" + "=" * 84)
    print("MODULE 4: 3D TIME-RETARDED RADIATION-DRAG-LOCKED MAGNETIC-TILT RCS (Q_ext=1)")
    print("=" * 84)
    R_s = s1['R']

    # 1. Zero-wave control test
    ctrl = run_3d_drag_rcs(R_s, 625.0, 0.0, B_pole=1.5e15, T_eff=5.0, N_a=12, N_p=16, N_E=80)
    print(f"Control 1 (Zero wave xi/R=0): Edge 1f = {ctrl['edge_r1'].round(6)}%")
    assert np.all(ctrl['edge_r1'] < 1e-10), "Zero-wave control failed"

    # 2. Deterministic quadrature convergence across ALL THREE energy bands
    print("\n--- Quadrature Convergence Check (625 Hz, xi/R=1.5e-3, B=1.5e15 G, T_eff=5 keV) ---")
    conv_vals = []
    for Na, Np, Ne in ((12, 16, 80), (16, 24, 100), (24, 32, 120)):
        res = run_3d_drag_rcs(R_s, 625.0, 1.5e-3, B_pole=1.5e15, T_eff=5.0, N_a=Na, N_p=Np, N_E=Ne)
        conv_vals.append(res['edge_r1'])
        print(f"  Grid {Na:2d}x{Np:2d}x{Ne:3d} ({Na*Np*Ne:5d} rays): Edge(phi={res['edge_phi_deg']:3.0f}d, F={res['edge_F_rel']:.2f}) "
              f"[2-45]={res['edge_r1'][0]:.2f}% [25-100]={res['edge_r1'][1]:.2f}% [100-200]={res['edge_r1'][2]:.2f}%")
    assert np.all(np.abs(conv_vals[-1] - conv_vals[-2]) < 0.55), "Quadrature convergence failed"

    # 3. Closed mid-latitude resonant shells vs Polar outgoing Alfven waves
    print("\n--- Closed Mid-Latitude Resonant BVP Shells (fb=65 deg) vs Polar Outgoing Alfven Waves (Q_ext=1) ---")
    for label, f_Hz, mode, Q_ext, xi_R, T_eff in [
        ("Closed BVP 625Hz (Q=10, xi=1e-3)", 625.0, 'ell3', 10, 1e-3, 10.0),
        ("Closed BVP 625Hz (Q=30, xi=1e-3)", 625.0, 'ell3', 30, 1e-3, 10.0),
        ("Closed BVP 1840Hz (Q=30, xi=3e-4)", 1840.0, 'ell2', 30, 3e-4, 7.5),
    ]:
        rc = run_3d_drag_rcs(R_s, f_Hz, xi_R, B_pole=1.5e15, T_eff=T_eff, fb_theta_deg=65.0,
                             fb_half_angle_deg=30.0, wave_type='closed_bvp', mode=mode, Q_ext=Q_ext, N_a=12, N_p=18, N_E=80)
        print(f"  {label:36s}: <r>={rc['mean_r']:4.1f}R* rms(dB/B)={rc['rms_dB']:.4f} | "
              f"Edge(F={rc['edge_F_rel']:.2f}): [2-45]={rc['edge_r1'][0]:4.2f}% [25-100]={rc['edge_r1'][1]:4.2f}% [100-200]={rc['edge_r1'][2]:4.2f}%")
        assert rc['edge_r1'][0] < 1.2, "Closed thin resonant shell must suffer radial cancellation in 2-45 keV"

    # 4. Main Polar Outgoing Alfven Wave Table (ONE stated steep-edge rotational phase + pulse top + full budget)
    print("\n--- Polar Outgoing Alfven Waves (Q_ext=1, zero free beta_e): Phase-Consistent Multi-Band & Full Budget ---")
    cases = [
        (625.0,  1, 1.5e-3, 8.0e14,  5.0, True,  False),
        (625.0,  1, 1.5e-3, 1.5e15,  5.0, True,  False),
        (625.0,  1, 1.5e-3, 1.5e15,  5.0, True,  True),   # moving r_res(t) check!
        (625.0,  1, 1.5e-3, 2.0e15,  5.0, True,  False),
        (625.0,  1, 1.5e-3, 2.0e15,  5.0, False, False),  # LT=OFF surfing check!
        (625.0,  1, 1.5e-3, 1.5e15, 11.0, True,  False),
        (1840.0, 3, 8.0e-4, 8.0e14,  5.0, True,  False),
        (1840.0, 3, 8.0e-4, 1.5e15,  5.0, True,  False),
        (1840.0, 3, 8.0e-4, 1.5e15,  5.0, True,  True),   # moving r_res(t) check!
        (1840.0, 3, 8.0e-4, 2.0e15,  5.0, True,  False),
        (1840.0, 3, 8.0e-4, 2.0e15,  5.0, False, False),  # LT=OFF surfing check!
    ]
    results = {}
    for f_Hz, n_rad, xi_R, B_p, T_eff, lt, mov in cases:
        Na, Np, Ne = (12, 18, 80) if mov else (16, 24, 100)
        res = run_3d_drag_rcs(R_s, f_Hz, xi_R, B_pole=B_p, T_eff=T_eff, N_a=Na, N_p=Np, N_E=Ne,
                              LT_on=lt, moving_rres=mov)
        results[(f_Hz, B_p, T_eff, lt, mov)] = res
        xi_cm = xi_R * R_s
        eps_pk = s1_strain[(B_p, n_rad)][1] * xi_cm
        ang_l2 = 2.0 * np.pi * (16.0 / 15.0)
        sig_eff = s1_sigma_eff[(B_p, n_rad)]
        E_glob = 0.5 * sig_eff * (2.0 * np.pi * f_Hz)**2 * ang_l2 * R_s**2 * xi_cm**2
        A_cap = 2.0 * np.pi * R_s**2 * (1.0 - np.cos(np.radians(res['th_90_deg'])))
        E_cap = 0.5 * sig_eff * (2.0 * np.pi * f_Hz)**2 * xi_cm**2 * A_cap
        E_burst = res['P_A'] * 0.5
        tau_cap = 2.0 * E_cap / res['P_A']
        tag = "mov" if mov else ("LT1" if lt else "LT0")
        print(f"  f={f_Hz:4.0f}Hz B={B_p:.1e} T={T_eff:4.1f} {tag} | xi={xi_cm/100:4.1f}m eps={eps_pk:.3f} "
              f"th90={res['th_90_deg']:4.1f}d rms(dB/B)={res['rms_dB']:.3f}(sat={100*res['frac_sat']:.1f}%)")
        print(f"     Budget: E_cap={E_cap:.2e} E_glob={E_glob:.2e} P_A={res['P_A']:.2e} "
              f"E_0.5s={E_burst:.2e} ({100*E_burst/1e44:4.1f}% E_tail) tau_cap={tau_cap:.3f}s")
        print(f"     Edge(phi={res['edge_phi_deg']:3.0f}d, F={res['edge_F_rel']:.2f}): "
              f"[2-45]={res['edge_r1'][0]:5.2f}%(2f={res['edge_r2'][0]:4.2f}%) "
              f"[25-100]={res['edge_r1'][1]:5.2f}% [100-200]={res['edge_r1'][2]:5.2f}% | "
              f"Top(F=1): [2-45]={res['top_r1'][0]:4.2f}% [100-200]={res['top_r1'][2]:4.2f}%")
        assert eps_pk < EPS_YIELD, f"Strain {eps_pk} exceeded breaking strain!"
        assert res['frac_sat'] == 0.0, "Polar wave must remain strictly in linear regime (0% saturated)"

    boost_625 = results[(625.0, 2.0e15, 5.0, True, False)]['edge_r1'][0] / results[(625.0, 2.0e15, 5.0, False, False)]['edge_r1'][0]
    boost_1840 = results[(1840.0, 2.0e15, 5.0, True, False)]['edge_r1'][0] / results[(1840.0, 2.0e15, 5.0, False, False)]['edge_r1'][0]
    diff_mov_625 = abs(results[(625.0, 1.5e15, 5.0, True, True)]['edge_r1'][0] - results[(625.0, 1.5e15, 5.0, True, False)]['edge_r1'][0])
    diff_mov_1840 = abs(results[(1840.0, 1.5e15, 5.0, True, True)]['edge_r1'][0] - results[(1840.0, 1.5e15, 5.0, True, False)]['edge_r1'][0])
    print(f"\n  Phase-velocity surfing boost (LT=ON / LT=OFF in 2-45 keV, B=2e15 G): "
          f"625 Hz = {boost_625:.2f}x, 1840 Hz = {boost_1840:.2f}x")
    print(f"  Moving r_res(t) vs static r_res difference in 2-45 keV (B=1.5e15 G): "
          f"625 Hz = {diff_mov_625:.2f} pp, 1840 Hz = {diff_mov_1840:.2f} pp")
    assert boost_625 > 1.5 and boost_1840 > 5.0, "Phase-velocity surfing boost check failed"
    assert diff_mov_625 < 0.6 and diff_mov_1840 < 0.8, "Moving r_res(t) consistency check failed"

    # 5. Sensitivity sweeps: psi_0, fb_theta, and wave amplitude dB/B_0 for 18-22% extreme peak bursts
    print("\n--- Sensitivity Sweeps (625 Hz, B=1.5e15 G, T_eff=5 keV, Grid 12x18x80) ---")
    print("  (a) Background magnetospheric twist psi_0 (xi/R=1.5e-3):")
    for psi_0 in (0.0, 0.2, 0.4, 0.6):
        rs = run_3d_drag_rcs(R_s, 625.0, 1.5e-3, B_pole=1.5e15, T_eff=5.0, psi_0=psi_0, N_a=12, N_p=18, N_E=80)
        print(f"    psi_0={psi_0:.1f}: Edge(phi={rs['edge_phi_deg']:3.0f}d, F={rs['edge_F_rel']:.2f}) "
              f"[2-45]={rs['edge_r1'][0]:5.2f}%(2f={rs['edge_r2'][0]:4.2f}%) "
              f"[25-100]={rs['edge_r1'][1]:5.2f}% [100-200]={rs['edge_r1'][2]:5.2f}%")

    print("  (b) Fireball colatitude theta_fb (xi/R=1.5e-3, psi_0=0.4):")
    for th_fb in (20.0, 25.0, 30.0):
        rs = run_3d_drag_rcs(R_s, 625.0, 1.5e-3, B_pole=1.5e15, T_eff=5.0, fb_theta_deg=th_fb, N_a=12, N_p=18, N_E=80)
        print(f"    theta_fb={th_fb:4.1f}d (th90={rs['th_90_deg']:4.1f}d): Edge(F={rs['edge_F_rel']:.2f}) "
              f"[2-45]={rs['edge_r1'][0]:5.2f}% [25-100]={rs['edge_r1'][1]:5.2f}% [100-200]={rs['edge_r1'][2]:5.2f}%")

    print("  (c) Required polar wave amplitude dB/B_0 to reach 18-22% single-cycle RXTE bursts (625 Hz):")
    for dB_amp in (0.03, 0.05, 0.06, 0.08):
        rs = run_3d_drag_rcs(R_s, 625.0, dB_amp, B_pole=1.5e15, T_eff=5.0, wave_type='polar_packet', N_a=12, N_p=18, N_E=80)
        print(f"    dB/B_0={dB_amp:.2f}: Edge(phi={rs['edge_phi_deg']:3.0f}d, F={rs['edge_F_rel']:.2f}) "
              f"[2-45]={rs['edge_r1'][0]:5.2f}%(2f={rs['edge_r2'][0]:4.2f}%, 2f/1f={rs['edge_r2'][0]/rs['edge_r1'][0]:.2f}) "
              f"[25-100]={rs['edge_r1'][1]:5.2f}% [100-200]={rs['edge_r1'][2]:5.2f}%")
        if dB_amp == 0.06:
            assert rs['edge_r1'][0] >= 18.0 and (rs['edge_r2'][0] / rs['edge_r1'][0]) < 0.10


def main():
    s1, s2, s1_energies, s1_sigma_eff, s1_strain = run_module_1()
    run_module_2(s1, s1_energies, s1_sigma_eff)
    run_module_3(s1['R'])
    run_module_4(s1, s1_energies, s1_sigma_eff, s1_strain)
    elapsed = time.time() - T_START
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {elapsed:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
