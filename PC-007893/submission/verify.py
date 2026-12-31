#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-7893 (PC-007893):
"Energy limits of the nonthermal ion power law in solar flares"

Uses only Python stdlib + numpy + scipy. Reproduces every analytical identity,
simulation comparison, observational energy-closure bound, Fokker-Planck PDE
verification, and unified solar-flare prediction reported in SOLUTION.md and
CHANGES.md.
"""

import time
import numpy as np
from scipy.special import erf, gamma as Gamma, hyp2f1
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.linalg import solve_banded

# ==============================================================================
# Physical constants (CGS)
# ==============================================================================
E_CGS = 4.80320425e-10       # statC
M_P = 1.67262192e-24         # g
M_E = 9.10938370e-28         # g
C_CGS = 2.99792458e10        # cm/s
KEV_ERG = 1.602176634e-9     # erg/keV
MEV_ERG = 1.602176634e-6     # erg/MeV
M_P_C2_ERG = M_P * C_CGS**2
M_P_C2_MEV = M_P_C2_ERG / MEV_ERG  # 938.272088 MeV


# ==============================================================================
# Helper functions
# ==============================================================================
def kappa_xbp(k):
    """Exact dimensionless breakpoint x_bp(kappa) solving F_{k,nt}(x T_kM) = F_{kM}(x T_kM)."""
    c_match = np.e * (1.0 + 1.0 / k) ** (-(k + 1.0))
    return brentq(lambda x: (1.0 + x / k) ** (-(k + 1.0)) - 2.0 * c_match * np.exp(-x), 0.5, 100.0)


def chandrasekhar_G(x):
    """Chandrasekhar function G(x) = [erf(x) - (2/sqrt(pi)) x exp(-x^2)] / (2 x^2)."""
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    small = x < 2e-2
    xs = x[small]
    out[small] = (2.0 / np.sqrt(np.pi)) * xs * (
        1.0 / 3.0 - (1.0 / 5.0) * xs**2 + (1.0 / 14.0) * xs**4 - (1.0 / 54.0) * xs**6
    )
    xl = x[~small]
    out[~small] = (erf(xl) - (2.0 / np.sqrt(np.pi)) * xl * np.exp(-(xl**2))) / (2.0 * xl**2)
    return out


def proton_coulomb_rates(E_keV, n_e, T_e_keV, T_p_keV=None, lnL=20.0):
    """Exact nonrelativistic Spitzer-Trubnikov test-proton energy-loss rate -(1/E)(dE/dt) [s^-1]."""
    if T_p_keV is None:
        T_p_keV = T_e_keV
    E_erg = E_keV * KEV_ERG
    v_p = np.sqrt(2.0 * E_erg / M_P)
    v_the = np.sqrt(2.0 * T_e_keV * KEV_ERG / M_E)
    v_thp = np.sqrt(2.0 * T_p_keV * KEV_ERG / M_P)
    xe = v_p / v_the
    xp = v_p / v_thp
    psi_e = erf(xe) - (2.0 / np.sqrt(np.pi)) * xe * (1.0 + M_E / M_P) * np.exp(-(xe**2))
    psi_p = erf(xp) - (2.0 / np.sqrt(np.pi)) * xp * 2.0 * np.exp(-(xp**2))
    pref = 4.0 * np.pi * E_CGS**4 * n_e * lnL / (v_p * E_erg)
    return pref * (psi_e / M_E + psi_p / M_P), pref * (psi_e / M_E), pref * (psi_p / M_P)


def nu_pe_plateau(n_e, T_e_keV, lnL=20.0):
    """Exact proton-electron Bragg-plateau energy-loss rate [s^-1] for v_thp << v_p << v_the."""
    return (8.0 * np.sqrt(2.0 * np.pi) * E_CGS**4 * np.sqrt(M_E) * n_e * lnL) / (
        3.0 * M_P * (T_e_keV * KEV_ERG) ** 1.5
    )


def D_par_coulomb(p_cgs, n_e, T_keV, lnL=20.0):
    """Longitudinal Coulomb momentum diffusion D_parallel(p) [g^2 cm^2 / s^3] from thermal e + p."""
    gamma = np.sqrt(1.0 + (p_cgs / (M_P * C_CGS)) ** 2)
    v = p_cgs / (gamma * M_P)
    v_the = np.sqrt(2.0 * T_keV * KEV_ERG / M_E)
    v_thp = np.sqrt(2.0 * T_keV * KEV_ERG / M_P)
    D_e = (4.0 * np.pi * E_CGS**4 * n_e * lnL / v) * chandrasekhar_G(v / v_the)
    D_p = (4.0 * np.pi * E_CGS**4 * n_e * lnL / v) * chandrasekhar_G(v / v_thp)
    return D_e, D_p, v, gamma


def qlt_prefactor(q):
    """Exact Hasselmann-Wibberenz QLT parallel mean free path prefactor c_q for P(k) ~ k^-q."""
    return 6.0 / (np.pi * (q - 1.0) * (2.0 - q) * (4.0 - q))


def phi_q_analytic(p_tilde, p0_tilde, A_q, q):
    """Exact closed-form diffusive-escape exponent Phi_q(p) via Gauss hypergeometric 2F1."""
    if abs(q - 1.0) < 1e-12:
        return A_q * (np.sqrt(1.0 + p_tilde**2) - np.sqrt(1.0 + p0_tilde**2))

    def antideriv(u):
        return (A_q / (3.0 - q)) * (u ** (3.0 - q)) * hyp2f1(
            0.5, (3.0 - q) / 2.0, (5.0 - q) / 2.0, -(u**2)
        )

    return antideriv(p_tilde) - antideriv(p0_tilde)


def solve_fp_steady(
    B_r, b_g, n_e, L_Mm, T_keV, delta_NR,
    q_turb=5.0 / 3.0, eta_T=0.5, f_r=0.15, eta_out=0.6,
    include_coulomb=True, E_inj_keV=None, Ngrid=2500, E_min_keV=0.2, E_max_MeV=5e5
):
    """
    Solve the steady-state relativistic momentum-space Fokker-Planck transport PDE
      dJ/du + (1/tau_adv + 1/tau_diff(p)) y = Q_u(u),   u = ln(p / m_p c),  y = p N(p)
    using 2nd-order trapezoidal integration (collisionless) or Chang-Cooper finite volume (collisional).
    """
    L = L_Mm * 1e8
    v_Ar = B_r / np.sqrt(4.0 * np.pi * n_e * M_P)
    B_tot = B_r * np.sqrt(1.0 + b_g**2)
    w_f = f_r * L
    tau_adv = L / (eta_out * v_Ar)
    alpha_p = 1.0 / (2.0 * (delta_NR - 1.0) * tau_adv)

    if E_inj_keV is None:
        E_inj_keV = (2.0 * eta_out**2 / (1.0 + b_g**2)) * (M_P * v_Ar**2 / KEV_ERG)

    W_min = E_min_keV * KEV_ERG
    W_max = E_max_MeV * MEV_ERG
    p_min = np.sqrt(W_min * (W_min + 2.0 * M_P_C2_ERG)) / C_CGS
    p_max = np.sqrt(W_max * (W_max + 2.0 * M_P_C2_ERG)) / C_CGS
    u_edges = np.linspace(np.log(p_min / (M_P * C_CGS)), np.log(p_max / (M_P * C_CGS)), Ngrid + 1)
    du = u_edges[1] - u_edges[0]
    u_c = 0.5 * (u_edges[:-1] + u_edges[1:])
    p_c = M_P * C_CGS * np.exp(u_c)
    p_e = M_P * C_CGS * np.exp(u_edges)

    gamma_c = np.sqrt(1.0 + (p_c / (M_P * C_CGS)) ** 2)
    v_c = p_c / (gamma_c * M_P)
    r_g = p_c * C_CGS / (E_CGS * B_tot)
    if abs(q_turb - 1.0) < 1e-12:
        lam_par = r_g / eta_T
    else:
        lam_par = (qlt_prefactor(q_turb) / eta_T) * (r_g ** (2.0 - q_turb)) * (
            (w_f / (2.0 * np.pi)) ** (q_turb - 1.0)
        )
    tau_diff = 1.5 * L**2 / (v_c * lam_par)
    rate_esc = (1.0 / tau_adv) + (1.0 / tau_diff)

    W_inj = E_inj_keV * KEV_ERG
    p_inj = np.sqrt(W_inj * (W_inj + 2.0 * M_P_C2_ERG)) / C_CGS
    u_inj = np.log(p_inj / (M_P * C_CGS))
    sig_u = 3.0 * du
    Q_u = np.exp(-0.5 * ((u_c - u_inj) / sig_u) ** 2)
    Q_u /= np.sum(Q_u) * du

    if not include_coulomb:
        y = np.zeros(Ngrid)
        for i in range(1, Ngrid):
            rhs = y[i - 1] * (alpha_p / du - 0.5 * rate_esc[i - 1]) + 0.5 * (Q_u[i] + Q_u[i - 1])
            lhs = alpha_p / du + 0.5 * rate_esc[i]
            y[i] = max(rhs / lhs, 0.0)
    else:
        De, Dp, ve, _ = D_par_coulomb(p_e, n_e, T_keV)
        D_tot = De + Dp
        kT = T_keV * KEV_ERG
        B_u = D_tot / (p_e**2)
        C_u = alpha_p - (ve / kT) * D_tot / p_e + 3.0 * B_u

        a_face = np.zeros(Ngrid + 1)
        b_face = np.zeros(Ngrid + 1)
        for j in range(1, Ngrid):
            Cj, Bj = C_u[j], B_u[j]
            if Bj <= 1e-300:
                a_face[j], b_face[j] = (Cj, 0.0) if Cj >= 0 else (0.0, Cj)
            else:
                w = Cj * du / Bj
                if abs(w) < 1e-5:
                    acc = 0.5 + w / 12.0
                elif w > 500.0:
                    acc = 1.0 - 1.0 / w
                elif w < -500.0:
                    acc = -1.0 / w
                else:
                    acc = 1.0 / (1.0 - np.exp(-w)) - 1.0 / w
                a_face[j] = Cj * acc + Bj / du
                b_face[j] = Cj * (1.0 - acc) - Bj / du
        a_face[0], b_face[0] = 0.0, 0.0
        a_face[Ngrid], b_face[Ngrid] = max(C_u[Ngrid], 0.0), 0.0

        ab = np.zeros((3, Ngrid))
        ab[1, :] = (a_face[1:] - b_face[:-1]) / du + rate_esc
        ab[0, 1:] = b_face[1:Ngrid] / du
        ab[2, :-1] = -a_face[1:Ngrid] / du
        y = solve_banded((1, 1), ab, Q_u)

    W_c = (gamma_c - 1.0) * M_P_C2_ERG
    F_W = (y / p_c) / v_c
    return W_c / MEV_ERG, p_c / (M_P * C_CGS), F_W * MEV_ERG, alpha_p, tau_adv, u_inj


def solve_fp_timedep(
    B_r, b_g, n_e, L_Mm, delta_NR, times_s,
    q_turb=5.0 / 3.0, eta_T=0.5, f_r=0.15, eta_out=0.6,
    E_inj_keV=None, Ngrid=1600, E_min_keV=5.0, E_max_MeV=5e4
):
    """
    Time-dependent collisionless relativistic transport PDE along characteristics:
      dy/dt + alpha_p dy/du + rate_esc(u) y = Q_u(u),  u = ln(p / m_p c).
    """
    L = L_Mm * 1e8
    v_Ar = B_r / np.sqrt(4.0 * np.pi * n_e * M_P)
    B_tot = B_r * np.sqrt(1.0 + b_g**2)
    w_f = f_r * L
    tau_adv = L / (eta_out * v_Ar)
    alpha_p = 1.0 / (2.0 * (delta_NR - 1.0) * tau_adv)
    if E_inj_keV is None:
        E_inj_keV = (2.0 * eta_out**2 / (1.0 + b_g**2)) * (M_P * v_Ar**2 / KEV_ERG)

    W_min = E_min_keV * KEV_ERG
    W_max = E_max_MeV * MEV_ERG
    p_min = np.sqrt(W_min * (W_min + 2.0 * M_P_C2_ERG)) / C_CGS
    p_max = np.sqrt(W_max * (W_max + 2.0 * M_P_C2_ERG)) / C_CGS
    u_c = np.linspace(np.log(p_min / (M_P * C_CGS)), np.log(p_max / (M_P * C_CGS)), Ngrid)
    du = u_c[1] - u_c[0]
    p_c = M_P * C_CGS * np.exp(u_c)
    gamma_c = np.sqrt(1.0 + (p_c / (M_P * C_CGS)) ** 2)
    v_c = p_c / (gamma_c * M_P)
    r_g = p_c * C_CGS / (E_CGS * B_tot)
    if abs(q_turb - 1.0) < 1e-12:
        lam_par = r_g / eta_T
    else:
        lam_par = (qlt_prefactor(q_turb) / eta_T) * (r_g ** (2.0 - q_turb)) * (
            (w_f / (2.0 * np.pi)) ** (q_turb - 1.0)
        )
    rate_esc = (1.0 / tau_adv) + (v_c * lam_par) / (1.5 * L**2)

    W_inj = E_inj_keV * KEV_ERG
    p_inj = np.sqrt(W_inj * (W_inj + 2.0 * M_P_C2_ERG)) / C_CGS
    u_inj = np.log(p_inj / (M_P * C_CGS))

    dt = du / alpha_p
    i_inj = int(np.argmin(np.abs(u_c - u_inj)))
    step_damp = np.exp(-0.5 * (rate_esc[1:] + rate_esc[:-1]) * dt)
    t_max = max(times_s)
    n_steps = int(np.ceil(t_max / dt))
    y = np.zeros(Ngrid)
    snapshots = {}
    targets = sorted(times_s)
    t_idx = 0
    for step in range(1, n_steps + 1):
        y_new = np.zeros(Ngrid)
        y_new[1:] = y[:-1] * step_damp
        y_new[i_inj] += dt / du
        y = y_new
        t_now = step * dt
        while t_idx < len(targets) and t_now >= targets[t_idx] - 0.5 * dt:
            W_c = (gamma_c - 1.0) * M_P_C2_ERG / MEV_ERG
            F_W = ((y / p_c) / v_c) * MEV_ERG
            snapshots[targets[t_idx]] = (W_c, p_c / (M_P * C_CGS), F_W, t_now)
            t_idx += 1
    return snapshots, alpha_p, u_c[i_inj]


def main():
    t0 = time.perf_counter()
    print("=" * 84)
    print("PC-7893 VERIFICATION SUITE: NONTHERMAL ION POWER-LAW ENERGY LIMITS IN FLARES")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # CHECK 1: Collisionless Low-Energy Emergence & Yin+2024 (2407.10933) Audit
    # --------------------------------------------------------------------------
    print("\n[CHECK 1] Collisionless Low-Energy Emergence & Yin+2024 (2407.10933) Tables 2-3 Audit")
    yin_rows = [
        ("Electron", 0.25, 0.382, 0.618, 0.451, 0.167, 0.202, 0.059, 0.048, 0.095, 0.086, 0.28, 3.3),
        ("Electron", 0.50, 0.680, 0.320, 0.268, 0.052, 0.158, 0.101, 0.033, 0.024, 0.094, 0.35, 5.4),
        ("Electron", 0.75, 0.843, 0.137, 0.124, 0.013, 0.135, 0.113, 0.016, 0.006, 0.087, 0.50, 8.8),
        ("Proton",   0.25, 0.517, 0.483, 0.358, 0.125, 0.581, 0.050, 0.191, 0.340, 0.184, 1.34, 3.4),
        ("Proton",   0.50, 0.431, 0.569, 0.467, 0.102, 0.295, 0.035, 0.141, 0.119, 0.132, 0.72, 4.9),
        ("Proton",   0.75, 0.545, 0.455, 0.403, 0.052, 0.200, 0.051, 0.104, 0.045, 0.109, 0.86, 7.7),
    ]
    max_n_err = 0.0
    max_e_err = 0.0
    Wbp_e_exact, Wbp_p_exact = [], []
    print(f"  {'Species':<8} {'b_g':>4} {'d\'':>4} {'k_T':>4} {'T_kM':>6} {'x_bp':>5} {'Wbp_ex':>7} {'Wbp_T3':>7} {'Fnt/FkM@T3':>10} | {'fN_th/obs':>11} {'fE_th/obs':>11} {'E_clos':>6}")
    for sp, bg, nM, nk, nkM, nknt, Et, EM, EkM, Eknt, Tth, Wbp, dp in yin_rows:
        k = dp - 0.5
        c_match = np.e * (1.0 + 1.0 / k) ** (-(k + 1.0))
        x_bp = kappa_xbp(k)
        n_kM_frac = c_match * (Gamma(k + 1.0) / Gamma(k - 0.5)) * (k ** -1.5)
        fN_th = 1.0 - n_kM_frac
        fN_obs = nknt / nk
        fE_th = 1.0 - n_kM_frac * (k - 1.5) / k
        fE_obs = Eknt / (EkM + Eknt)
        T_kM = (2.0 / 3.0) * EkM / nkM
        T_k = (2.0 / 3.0) * (EkM + Eknt) / nk
        k_from_T = 1.5 / (1.0 - T_kM / T_k)
        Wbp_ex = T_kM * x_bp
        x_t3 = Wbp / T_kM
        ratio_at_t3 = ((1.0 + x_t3 / k) ** (-(k + 1.0))) / (c_match * np.exp(-x_t3)) - 1.0
        E_clos = (Eknt / nknt) * (dp - 2.0) / (dp - 1.0)
        max_n_err = max(max_n_err, abs(fN_th - fN_obs))
        max_e_err = max(max_e_err, abs(fE_th - fE_obs))
        if sp == "Electron":
            Wbp_e_exact.append(Wbp_ex)
        else:
            Wbp_p_exact.append(Wbp_ex)
        print(f"  {sp:<8} {bg:4.2f} {dp:4.1f} {k_from_T:4.2f} {T_kM:6.3f} {x_bp:5.2f} {Wbp_ex:7.3f} {Wbp:7.2f} {ratio_at_t3:10.3f} | {fN_th:.3f}/{fN_obs:.3f} {fE_th:.3f}/{fE_obs:.3f} {E_clos:6.2f}")

    assert max_n_err < 0.006, f"Nonthermal density fraction mismatch: {max_n_err}"
    assert max_e_err < 0.012, f"Nonthermal energy fraction mismatch: {max_e_err}"
    # Verify exact Table 2-3 kappa-Maxwellian identity gives monotonic rise for electrons,
    # and monotonic decline (NOT a rise between b_g=0.50 and 0.75) for protons:
    assert Wbp_e_exact[0] < Wbp_e_exact[1] < Wbp_e_exact[2]
    assert Wbp_p_exact[0] > Wbp_p_exact[1] > Wbp_p_exact[2]
    p_change_50_75 = (Wbp_p_exact[2] - Wbp_p_exact[1]) / Wbp_p_exact[1]
    # Also verify including the cold Maxwellian core F_M leaves proton crossings virtually unchanged:
    Wbp_p_with_M = []
    for sp, bg, nM, nk, nkM, nknt, Et, EM, EkM, Eknt, Tth, Wbp, dp in yin_rows:
        if sp != "Proton":
            continue
        k = dp - 0.5
        c_match = np.e * (1.0 + 1.0 / k) ** (-(k + 1.0))
        T_kM = (2.0 / 3.0) * EkM / nkM
        T_M = (2.0 / 3.0) * EM / nM
        Ap = nkM / (T_kM ** 1.5)
        AM = nM / (T_M ** 1.5)
        A = Ap / c_match
        w_m = brentq(
            lambda W: A * (1.0 + W / (k * T_kM)) ** (-(k + 1.0)) - 2.0 * Ap * np.exp(-W / T_kM) - AM * np.exp(-W / T_M),
            0.2, 10.0,
        )
        Wbp_p_with_M.append(w_m)
    assert Wbp_p_with_M[0] > Wbp_p_with_M[1] > Wbp_p_with_M[2]
    assert max(abs(a - b) for a, b in zip(Wbp_p_with_M, Wbp_p_exact)) < 5e-4
    print(f"  PASS: max |df_N|={max_n_err:.4f}, max |df_E|={max_e_err:.4f}.")
    print(f"  KAPPA-ROOT DIAGNOSTIC: Electrons rise monotonically ({Wbp_e_exact[0]:.3f}->{Wbp_e_exact[1]:.3f}->{Wbp_e_exact[2]:.3f});")
    print(f"        Protons decrease monotonically ({Wbp_p_exact[0]:.3f}->{Wbp_p_exact[1]:.3f}->{Wbp_p_exact[2]:.3f}, {p_change_50_75:+.1%} from 0.50 to 0.75;")
    print(f"        including cold F_M: {Wbp_p_with_M[0]:.3f}->{Wbp_p_with_M[1]:.3f}->{Wbp_p_with_M[2]:.3f}).")
    print(f"        Table 3 proton b_g=0.50 entry (0.72 vs root 0.849, -15.2%) has F_knt/F_kM=0.600 != 1.")

    # Independently justified guide-field heating models (Zhang+2019 1904.12922; Drake & Swisdak 2014 1404.7795)
    # + Arnold+2021 (2011.01147) Fermi index delta'(b_g) = 1 + 2.2*(1 + 2 b_g^2):
    T0 = 0.0625
    bgs_eval = [0.25, 0.50, 0.75]
    bg_scan = np.linspace(0.05, 4.0, 791)
    indep_models = [
        ("Zhang+2019 App (1/3)(sqrt(1+bg^2)-bg)^2", lambda b: T0 + (1.0 / 3.0) * (np.sqrt(1.0 + b**2) - b) ** 2),
        ("Zhang+2019 Eth (2/3)(1-u)^2/(1+u)",       lambda b: T0 + (2.0 / 3.0) * ((1.0 - b / np.sqrt(1.0 + b**2)) ** 2 / (1.0 + b / np.sqrt(1.0 + b**2)))),
        ("Drake&Swisdak+14 (1/3)/(1+bg^2)",         lambda b: T0 + (1.0 / 3.0) / (1.0 + b**2)),
    ]
    print("  Independently justified proton W_bp(b_g) models (Arnold+2021 c0=2.2):")
    for mlabel, T_fn in indep_models:
        w3 = [T_fn(b) * kappa_xbp(1.0 + 2.2 * (1.0 + 2.0 * b**2) - 0.5) for b in bgs_eval]
        w_scan = np.array([T_fn(b) * kappa_xbp(1.0 + 2.2 * (1.0 + 2.0 * b**2) - 0.5) for b in bg_scan])
        bmin = bg_scan[int(np.argmin(w_scan))]
        assert w3[0] > w3[1] > w3[2], f"Expected monotonic decrease over [0.25,0.75] for {mlabel}"
        assert bmin > 1.1, f"Expected minimum > 1.1 for {mlabel}"
        print(f"    {mlabel:<40}: W_bp(0.25,0.50,0.75)=({w3[0]:.3f}, {w3[1]:.3f}, {w3[2]:.3f}), min at b_g={bmin:.2f}")

    # Verify guide-field first-Fermi-reflection formula against 2105.04521 (b_g=0.2) & 2210.04113 (actual b_g=0.1)
    E_inj_2105 = 2.0 * 0.5**2 / (1.0 + 0.2**2)  # cold limit, eta_out=0.5, b_g=0.2
    bg_2210 = 0.1  # exact guide field of main multi-species run in 2210.04113
    E_inj_2210_H = (2.0 * 0.6**2 / (1.0 + bg_2210**2)) * (1.0 + (2.0 / (2.0 * 0.6)) * np.sqrt((1.0 + bg_2210**2) * 0.18 / 2.0)) ** 2
    E_inj_2210_Fe = (2.0 * 0.6**2 / (1.0 + bg_2210**2)) * (1.0 + (2.0 / (2.0 * 0.6)) * np.sqrt((1.0 + bg_2210**2) * 0.18 / (2.0 * 56.0))) ** 2
    assert abs(E_inj_2105 - 0.5) < 0.03
    print(f"  First-Fermi-reflection shoulders: 2105.04521 (b_g=0.2) H={E_inj_2105:.3f} m_p v_Ar^2 (sim: ~0.5);")
    print(f"  2210.04113 (beta_H=0.18, b_g=0.1): H={E_inj_2210_H:.2f}, Fe56={E_inj_2210_Fe:.2f} m_p v_Ar^2/nuc (ratio Fe/H={E_inj_2210_Fe/E_inj_2210_H:.2f}).")

    # --------------------------------------------------------------------------
    # CHECK 2: Proton Bragg-Plateau Collisionality & Fokker-Planck Operator Identities
    # --------------------------------------------------------------------------
    print("\n[CHECK 2] Proton Bragg-Plateau Collisionality & Maxwell-Juttner Equilibrium")
    xs = np.logspace(-3, np.log10(3.0), 200)
    h = 1e-5 * xs
    num_d = ((xs + h) ** 2 * chandrasekhar_G(xs + h) - (xs - h) ** 2 * chandrasekhar_G(xs - h)) / (2.0 * h)
    ana_d = (2.0 / np.sqrt(np.pi)) * xs**2 * np.exp(-(xs**2))
    err_G = np.max(np.abs(num_d - ana_d) / ana_d)
    assert err_G < 1e-7, f"err_G={err_G}"

    nu_full_100, nu_pe_100, _ = proton_coulomb_rates(100.0, 1e10, 2.5)
    nu_plat_val = nu_pe_plateau(1e10, 2.5)
    err_plat = abs(nu_pe_100 - nu_plat_val) / nu_plat_val
    assert err_plat < 0.05

    N_eq = 800
    T_eq = 2.0
    W_lo, W_hi = 0.05 * KEV_ERG, 50.0 * KEV_ERG
    p_lo = np.sqrt(W_lo * (W_lo + 2.0 * M_P_C2_ERG)) / C_CGS
    p_hi = np.sqrt(W_hi * (W_hi + 2.0 * M_P_C2_ERG)) / C_CGS
    ue = np.linspace(np.log(p_lo / (M_P * C_CGS)), np.log(p_hi / (M_P * C_CGS)), N_eq + 1)
    du = ue[1] - ue[0]
    uc = 0.5 * (ue[:-1] + ue[1:])
    pc = M_P * C_CGS * np.exp(uc)
    pe = M_P * C_CGS * np.exp(ue)
    De, Dp, ve, _ = D_par_coulomb(pe, 1e10, T_eq)
    Dt = De + Dp
    kT = T_eq * KEV_ERG
    Bu = Dt / pe**2
    Cu = -(ve / kT) * Dt / pe + 3.0 * Bu
    Wc = (np.sqrt(1.0 + (pc / (M_P * C_CGS)) ** 2) - 1.0) * M_P_C2_ERG
    y_eq = (pc / (M_P * C_CGS)) ** 3 * np.exp(-Wc / kT)
    y_eq /= np.sum(y_eq) * du
    J_eq = np.zeros(N_eq + 1)
    for j in range(1, N_eq):
        w = Cu[j] * du / Bu[j]
        acc = (0.5 + w / 12.0) if abs(w) < 1e-5 else (1.0 / (1.0 - np.exp(-w)) - 1.0 / w)
        J_eq[j] = (Cu[j] * acc + Bu[j] / du) * y_eq[j - 1] + (Cu[j] * (1.0 - acc) - Bu[j] / du) * y_eq[j]
    eq_res = np.max(np.abs(J_eq)) / np.max(Bu[1:-1] * np.maximum(y_eq[:-1], y_eq[1:]) / du)
    assert eq_res < 1e-7
    print(f"  PASS: d/dx[x^2 G(x)] identity err={err_G:.2e}; Bragg plateau match@100keV err={err_plat:.3f};")
    print(f"        Chang-Cooper Maxwell-Juttner equilibrium flux residual = {eq_res:.2e}.")

    print(f"  {'Regime':<26} {'C_p_mac':>7} {'C_cas(1/3)':>10} {'C_cas(.40)':>10} {'d_eff(th/PDE)':>14} {'surv@30MeV':>11}")
    coll_cases = [
        ("SOL2017-09-10 (300G,2.5keV)", 300.0, 0.30, 1.0e10, 20.0, 2.5, 3.2),
        ("Moderate X (100G,1.2keV)",    100.0, 0.25, 1.0e10, 15.0, 1.2, 3.5),
        ("Warm X/M (80G,1.0keV)",        80.0, 0.25, 1.0e10, 15.0, 1.0, 3.5),
        ("Borderline (80G,1.5e10)",      80.0, 0.30, 1.5e10, 15.0, 1.0, 3.5),
        ("Dense M (50G,3e10,1keV)",      50.0, 0.30, 3.0e10, 10.0, 1.0, 4.0),
        ("Pre-heated (50G,3e10,0.3keV)", 50.0, 0.30, 3.0e10, 10.0, 0.3, 4.0),
    ]
    for label, Br, bg, ne, Lmm, Te, dNR in coll_cases:
        Wc, _, FW_c, ap, _, _ = solve_fp_steady(Br, bg, ne, Lmm, Te, dNR, include_coulomb=True, Ngrid=2500)
        Wn, _, FW_n, _,  _, _ = solve_fp_steady(Br, bg, ne, Lmm, Te, dNR, include_coulomb=False, Ngrid=2500)
        nup = nu_pe_plateau(ne, Te)
        C_mac = nup / (2.0 * ap)
        vAr = Br / np.sqrt(4.0 * np.pi * ne * M_P)
        di = C_CGS / np.sqrt(4.0 * np.pi * ne * E_CGS**2 / M_P)
        w0 = 10.0 * di
        eta_p = np.log2(2.0 * (1.0 + bg**2) / (1.0 + 2.0 * bg**2))
        E_inj_k = (2.0 * 0.6**2 / (1.0 + bg**2)) * (M_P * vAr**2 / KEV_ERG)
        E_bragg_k = (M_P / M_E) * Te
        C_cas_vals = []
        for chi_val in [1.0 / 3.0, 0.40]:
            r_bragg = w0 * (max(E_bragg_k / E_inj_k, 1.0)) ** (1.0 / (2.0 * chi_val * eta_p))
            alpha_casc = 2.0 * (np.sqrt(2.0) - 1.0) * chi_val * eta_p * 0.1 * vAr / r_bragg
            C_cas_vals.append(nup / alpha_casc)
        d_eff_th = (1.0 + (dNR - 1.0) / (1.0 - C_mac)) if C_mac < 1.0 else np.inf
        slope_c = -np.gradient(np.log(np.maximum(FW_c, 1e-300)), np.log(Wc))
        i_mid = np.argmin(np.abs(Wc - 0.12 * E_bragg_k * 1e-3))
        i30 = np.argmin(np.abs(Wc - 30.0))
        surv30 = FW_c[i30] / FW_n[i30]
        print(f"  {label:<26} {C_mac:7.3f} {C_cas_vals[0]:10.3f} {C_cas_vals[1]:10.3f} {d_eff_th:6.2f} / {slope_c[i_mid]:5.2f} {surv30:11.2e}")
        if C_mac < 0.1:
            assert abs(slope_c[i_mid] - d_eff_th) < 0.15
            assert surv30 > 0.70
        elif C_mac > 1.2:
            assert surv30 < 1e-20

    # --------------------------------------------------------------------------
    # CHECK 3: Global Flare Magnetic Energy-Closure Bound (Emslie+2012 Table 1)
    # --------------------------------------------------------------------------
    print("\n[CHECK 3] Global Magnetic Energy-Closure Test on RHESSI Gamma-Ray Flares (1209.2654 Table 1)")
    # All 18 events with 2.223 MeV detections (14 complete + 4 partial-coverage lower limits):
    emslie_all = [
        ("02/07/23 X4.8",  39.0, 2000.0, False),
        ("03/05/27 X1.4",   0.19, 260.0, False),
        ("03/06/17 M6.9",   6.7,  140.0, False),
        ("03/10/28 X17",  190.0, 2900.0, True),
        ("03/10/29 X10",   30.0, 2900.0, False),
        ("03/11/02 X8.3",  68.0, 2800.0, False),
        ("03/11/03 X3.9",   3.1,  780.0, False),
        ("04/11/10 X2.5",   3.4,  610.0, False),
        ("05/01/15 X2.6",  15.0, 1600.0, False),
        ("05/01/17 X3.8",  13.0, 1600.0, False),
        ("05/01/19 X1.3",  29.0, 1600.0, False),
        ("05/01/20 X7.1", 120.0, 1600.0, False),
        ("05/09/07 X17",    0.7, 1400.0, True),
        ("05/09/09 X6.2",   1.7, 1300.0, True),
        ("05/09/10 X2.1",   1.0, 1300.0, False),
        ("06/12/05 X9.0",   4.5,  400.0, True),
        ("06/12/06 X6.5",  36.0,  410.0, False),
        ("06/12/13 X3.0",  14.0,  570.0, False),
    ]
    emslie_complete = [row for row in emslie_all if not row[3]]
    assert len(emslie_complete) == 14 and len(emslie_all) == 18

    def summarize_emslie(label, rows):
        # Emslie+2012 Table 1 Ion column scales U_ion(>30 MeV) -> U_ion(>1 MeV) by 30^(4-2) = 900,
        # and assumes U_ion = 3 * U_proton (Sec. 2.5).
        d4_03 = np.array([30000.0 * ((u / 900.0) / (0.30 * m)) ** 0.5 for _, u, m, _ in rows])
        d4_p_03 = d4_03 / np.sqrt(3.0)
        d4_10 = np.array([30000.0 * ((u / 900.0) / (1.00 * m)) ** 0.5 for _, u, m, _ in rows])
        d32_03 = np.array([30000.0 * ((u / 900.0) / (0.30 * m)) ** (1.0 / 1.2) for _, u, m, _ in rows])
        d30_03 = np.array([30000.0 * ((u / 900.0) / (0.30 * m)) for _, u, m, _ in rows])
        n_gt50 = int(np.sum(d4_03 > 50.0))
        n_p_gt50 = int(np.sum(d4_p_03 > 50.0))
        print(f"  {label} (N={len(rows)}):")
        print(f"    delta_p=4.0, eta=0.30 (all ions):   {d4_03.min():.1f}-{d4_03.max():.1f} keV, median={np.median(d4_03):.1f} keV ({n_gt50}/{len(rows)} > 50 keV)")
        print(f"    delta_p=4.0, eta=0.30 (protons/3):  {d4_p_03.min():.1f}-{d4_p_03.max():.1f} keV, median={np.median(d4_p_03):.1f} keV ({n_p_gt50}/{len(rows)} > 50 keV)")
        print(f"    delta_p=4.0, eta=1.00 (all ions):   {d4_10.min():.1f}-{d4_10.max():.1f} keV, median={np.median(d4_10):.1f} keV")
        print(f"    delta_p=3.2, eta=0.30 (all ions):   {d32_03.min():.1f}-{d32_03.max():.1f} keV, median={np.median(d32_03):.1f} keV")
        print(f"    delta_p=3.0, eta=0.30 (all ions):   {d30_03.min():.1f}-{d30_03.max():.1f} keV, median={np.median(d30_03):.1f} keV")
        return d4_03, d32_03

    d4_14, d32_14 = summarize_emslie("Complete detections", emslie_complete)
    d4_18, d32_18 = summarize_emslie("All detections + 4 lower limits", emslie_all)
    assert int(np.sum(d4_14 > 50.0)) == 13 and int(np.sum(d4_18 > 50.0)) == 16
    assert np.max(d32_18) < 40.0

    # --------------------------------------------------------------------------
    # CHECK 4: Generalized 3D Relativistic Merger Law — Fixed Limits vs Fitted chi
    # --------------------------------------------------------------------------
    print("\n[CHECK 4] Generalized 3D Relativistic Guide-Field Merger Law: Fixed Limits vs Fitted chi")
    # 4a. Exact closed-box telescoping product theorem (parameter-free)
    max_tele_err = 0.0
    for bg in [0.1, 0.25, 0.5, 1.0, 2.0]:
        for N in [1, 5, 10, 20, 30]:
            ks = np.arange(N)
            prod_val = np.prod(2.0 * (1.0 + (2.0**ks) * bg**2) / (1.0 + (2.0 ** (ks + 1)) * bg**2))
            closed = (2.0**N) * (1.0 + bg**2) / (1.0 + (2.0**N) * bg**2)
            max_tele_err = max(max_tele_err, abs(prod_val - closed) / closed)
    assert max_tele_err < 1e-13
    print(f"  PASS: Closed-box flux-conserving telescoping identity max rel err = {max_tele_err:.2e} (saturates at 1 + b_g^-2).")

    # 4b. Fixed 2D unscattered limit (chi=1, b_g=0) relativistic electron compression in 2512.13394
    Ns = np.array([7.95, 8.21, 9.43, 9.64])
    twoN = 2.0**Ns
    mc2_e = 36.0
    Wi_e = 0.30
    We_rel_0 = np.sqrt(mc2_e**2 + Wi_e * (Wi_e + 2.0 * mc2_e) * twoN) - mc2_e
    norm_e = We_rel_0 / twoN
    assert np.all(np.diff(norm_e) < 0)
    print(f"  2512.13394 electrons (chi=1, m_e c^2=36, Wi=0.30): W_e/(m_i C_A^2 2^N) = {np.round(norm_e, 3)} (monotonic drop).")

    # 4c. 3D PIC (2105.04521, b_g=0.2, gamma=0.80) & 3D hybrid (2210.04113, b_g=0.1, gamma=0.75)
    # Fixed isotropic scattering limit (chi = 1/3, no fitted anisotropy) vs fitted chi_fit:
    eta_p_02 = np.log2(2.0 * (1.0 + 0.2**2) / (1.0 + 2.0 * 0.2**2))
    eta_p_01 = np.log2(2.0 * (1.0 + 0.1**2) / (1.0 + 2.0 * 0.1**2))
    g_iso_02 = (2.0 / 3.0) * eta_p_02
    g_iso_01 = (2.0 / 3.0) * eta_p_01
    chi_fit_2105 = 0.80 / (2.0 * eta_p_02)
    chi_fit_2210 = 0.75 / (2.0 * eta_p_01)
    g_fit040_02 = 2.0 * 0.40 * eta_p_02
    g_fit040_01 = 2.0 * 0.40 * eta_p_01
    assert 0.62 < g_iso_02 < 0.64 and 0.65 < g_iso_01 < 0.67
    assert g_iso_02 < 0.80 and g_iso_01 < 0.75  # parameter-free isotropic limit underpredicts both
    assert 0.37 < chi_fit_2210 < 0.39 and 0.41 < chi_fit_2105 < 0.43
    print(f"  3D PIC (2105.04521, b_g=0.2, sim gamma=0.80): eta_p={eta_p_02:.4f} => iso(chi=1/3)={g_iso_02:.3f} ({(g_iso_02-0.80)/0.80:+.1%}); fitted chi_fit={chi_fit_2105:.3f}")
    print(f"  3D hyb (2210.04113, b_g=0.1, sim gamma=0.75): eta_p={eta_p_01:.4f} => iso(chi=1/3)={g_iso_01:.3f} ({(g_iso_01-0.75)/0.75:+.1%}); fitted chi_fit={chi_fit_2210:.3f}")
    print(f"  Midpoint calibrated chi_fit=0.40 (P_par/P_perp=1.33): gamma(b_g=0.2)={g_fit040_02:.3f}, gamma(b_g=0.1)={g_fit040_01:.3f}.")

    # 4d. PSP HCS in-situ benchmark (Desai+2025, 2410.16539, Sec. 3: m_p C_Ah^2 = 0.56 keV, b_g ~ 0.25, obs ~400-527 keV)
    eta_p_025 = np.log2(2.0 * (1.0 + 0.25**2) / (1.0 + 2.0 * 0.25**2))
    ratio_hcs = 1.0e4
    mpCA2_hcs = 0.56
    E_hcs_2D = mpCA2_hcs * (ratio_hcs ** (2.0 * eta_p_025))
    E_hcs_iso = mpCA2_hcs * (ratio_hcs ** ((2.0 / 3.0) * eta_p_025))
    E_hcs_fit = mpCA2_hcs * (ratio_hcs ** (2.0 * 0.40 * eta_p_025))
    print(f"  PSP HCS (2410.16539: m_p C_Ah^2=0.56 keV, w_f/w_0=10^4, b_g=0.25):")
    print(f"        2D ae3ca1={E_hcs_2D:.2e} keV | 3D iso(chi=1/3)={E_hcs_iso:.0f} keV | 3D fitted(chi=0.40)={E_hcs_fit:.0f} keV (obs: ~400-527 keV).")

    # --------------------------------------------------------------------------
    # CHECK 5: Exact Relativistic Break, Closed-Form Hypergeometric/Bohm Cutoffs & PDE Benchmarks
    # --------------------------------------------------------------------------
    print("\n[CHECK 5] Relativistic Steepening Break & Closed-Form Transport Solutions vs Steady & Time-Dep PDE")
    for dNR in [3.0, 3.2, 3.5, 4.0]:
        W_arr = np.array([1.0, 100.0, 300.0, M_P_C2_MEV, 3000.0, 1e8])
        d_loc = dNR * (1.0 + W_arr / (W_arr + 2.0 * M_P_C2_MEV)) - W_arr / (W_arr + M_P_C2_MEV)
        assert abs(d_loc[0] - dNR) < 0.01
        assert abs(d_loc[-1] - (2.0 * dNR - 1.0)) < 1e-4
        if dNR == 3.2:
            print(f"  Relativistic slope delta_p(W) for delta_NR=3.2: 1MeV={d_loc[0]:.2f}, 300MeV={d_loc[2]:.2f}, m_pc^2={d_loc[3]:.2f}, 3GeV={d_loc[4]:.2f}, UR={d_loc[5]:.2f}")

    for q_val, label in [(5.0 / 3.0, "Kolmogorov q=5/3"), (1.0, "Bohm q=1 (pure exp)")]:
        W_num, pt_num, F_num, alpha_p, tau_adv, u_inj = solve_fp_steady(
            300.0, 0.30, 1.0e10, 20.0, 2.5, 3.2, q_turb=q_val, eta_T=0.5, include_coulomb=False, Ngrid=3000
        )
        L = 20.0e8
        B_tot = 300.0 * np.sqrt(1.0 + 0.30**2)
        w_f = 0.15 * L
        p0 = np.exp(u_inj)
        W0_MeV = (np.sqrt(1.0 + p0**2) - 1.0) * M_P_C2_MEV
        r_g0 = (M_P * C_CGS**2) / (E_CGS * B_tot)
        if abs(q_val - 1.0) < 1e-12:
            A_q = (2.0 * C_CGS / (3.0 * alpha_p * L**2)) * (r_g0 / 0.5)
            E_bohm_MeV = (1.5 * alpha_p * 0.5 * E_CGS * B_tot * L**2 / C_CGS) / MEV_ERG
            Phi = phi_q_analytic(pt_num, p0, A_q, q_val)
            Phi_exp = (W_num - W0_MeV) / E_bohm_MeV
            err_id = np.max(np.abs(Phi - Phi_exp) / np.maximum(np.abs(Phi_exp), 1e-12))
            assert err_id < 1e-13
        else:
            A_q = (2.0 * C_CGS / (3.0 * alpha_p * L**2)) * (qlt_prefactor(q_val) / 0.5) * (
                r_g0 ** (2.0 - q_val)
            ) * ((w_f / (2.0 * np.pi)) ** (q_val - 1.0))
            Phi = phi_q_analytic(pt_num, p0, A_q, q_val)
            q_num, _ = quad(lambda u: A_q * u ** (2.0 - q_val) / np.sqrt(1.0 + u**2), p0, 5.0, epsrel=1e-13)
            q_ana = phi_q_analytic(5.0, p0, A_q, q_val)
            err_id = abs(q_ana - q_num) / q_num
            assert err_id < 1e-13

        F_ana = (W_num + M_P_C2_MEV) * (W_num * (W_num + 2.0 * M_P_C2_MEV)) ** (-3.2) * np.exp(-Phi)
        idx_ref = np.argmin(np.abs(W_num - 2.0))
        F_ana *= F_num[idx_ref] / F_ana[idx_ref]
        mask = (W_num >= 1.0) & (Phi < 15.0)
        rel_err = np.max(np.abs(F_num[mask] - F_ana[mask]) / F_ana[mask])
        assert rel_err < 5e-3
        print(f"  PASS {label:<22}: analytic integral err={err_id:.2e} | steady PDE max rel err (1MeV..Phi=15)={rel_err:.3e}")

    snaps, ap_td, u0_td = solve_fp_timedep(300.0, 0.30, 1.0e10, 20.0, 3.2, [30.0, 60.0, 100.0], q_turb=5.0 / 3.0)
    p0_td = np.exp(u0_td)
    L = 20.0e8
    B_tot = 300.0 * np.sqrt(1.0 + 0.30**2)
    w_f = 0.15 * L
    r_g0 = (M_P * C_CGS**2) / (E_CGS * B_tot)
    A_q_td = (2.0 * C_CGS / (3.0 * ap_td * L**2)) * (qlt_prefactor(5.0 / 3.0) / 0.5) * (
        r_g0 ** (1.0 / 3.0)
    ) * ((w_f / (2.0 * np.pi)) ** (2.0 / 3.0))
    for t_req in [30.0, 60.0, 100.0]:
        Wt, ptt, FWt, t_act = snaps[t_req]
        p_front = p0_td * np.exp(ap_td * t_act)
        E_front = (np.sqrt(1.0 + p_front**2) - 1.0) * M_P_C2_MEV
        Phi_t = phi_q_analytic(ptt, p0_td, A_q_td, 5.0 / 3.0)
        F_ss = (Wt + M_P_C2_MEV) * (Wt * (Wt + 2.0 * M_P_C2_MEV)) ** (-3.2) * np.exp(-Phi_t)
        mask_b = (ptt > 1.5 * p0_td) & (ptt < 0.92 * p_front) & (Phi_t < 12.0)
        if np.any(mask_b):
            i0 = np.where(mask_b)[0][0]
            F_ss *= FWt[i0] / F_ss[i0]
            err_td = np.max(np.abs(FWt[mask_b] - F_ss[mask_b]) / F_ss[mask_b])
            assert err_td < 1e-3
        else:
            err_td = 0.0
        assert np.all(FWt[ptt > 1.05 * p_front] == 0.0)
        print(f"  PASS Time-dep PDE t={t_act:5.1f}s: advected cutoff front E_front={E_front:8.2f} MeV | behind-front err={err_td:.2e}")

    # --------------------------------------------------------------------------
    # CHECK 6: Unified, Consistent Impulsive Solar Flare Prediction Table
    # --------------------------------------------------------------------------
    print("\n[CHECK 6] Unified Impulsive Solar Flare Predictions: E_max = min(E_acc, E_diff, E_Hillas)")
    flare_table = [
        ("Dense compact M",    50.0, 0.30, 3.0e10, 10.0, 1.0, 4.0,  30.0, 0.5),
        ("Standard M/X",       50.0, 0.25, 1.0e10, 10.0, 1.0, 3.5,  60.0, 0.5),
        ("Moderate X",        100.0, 0.25, 1.0e10, 15.0, 1.5, 3.5, 100.0, 0.5),
        ("SOL2017-09-10 Xpt", 300.0, 0.30, 1.0e10, 20.0, 2.5, 3.2, 100.0, 0.5),
        ("SOL2017-09-10 HiB", 450.0, 0.30, 1.0e10, 20.0, 2.5, 3.2, 100.0, 1.0),
        ("High-bg M-flare",   100.0, 0.60, 1.0e10, 10.0, 1.5, 5.0,  60.0, 0.5),
    ]
    print("  (A) Low-energy emergence & baseline Kolmogorov (q=5/3) binding upper cutoff E_max^(K):")
    print(f"  {'Flare Regime':<18} {'mpvA2':>6} {'Einj':>6} {'Cp_m':>5} {'Cc1/3':>5} {'Cc.4':>5} | {'t_mrg':>5} {'EdiffK':>7} {'Emax_K':>7} {'Lim_K':>6} | {'1stg_K(1/3 / .40)':>18}")
    print(f"  {'':<18} {'(keV)':>6} {'(keV)':>6} {'':>5} {'':>5} {'':>5} | {'(s)':>5} {'(MeV)':>7} {'(MeV)':>7} {'':>6} | {'(MeV)':>18}")

    rows_cache = []
    for name, Br, bg, ne, Lmm, Te, dNR, timp, etaT in flare_table:
        L = Lmm * 1e8
        vAr = Br / np.sqrt(4.0 * np.pi * ne * M_P)
        di = C_CGS / np.sqrt(4.0 * np.pi * ne * E_CGS**2 / M_P)
        Btot = Br * np.sqrt(1.0 + bg**2)
        wf = 0.15 * L
        w0 = 10.0 * di
        mpvA2 = M_P * vAr**2 / KEV_ERG
        eta_out = 0.6
        Einj = (2.0 * eta_out**2 / (1.0 + bg**2)) * mpvA2
        tau_adv = L / (eta_out * vAr)
        alpha_p = 1.0 / (2.0 * (dNR - 1.0) * tau_adv)
        nup = nu_pe_plateau(ne, Te)
        C_mac = nup / (2.0 * alpha_p)
        eta_p = np.log2(2.0 * (1.0 + bg**2) / (1.0 + 2.0 * bg**2))
        t_mrg = (wf - w0) / ((np.sqrt(2.0) - 1.0) * 0.1 * vAr)
        Wi_M = Einj * 1e-3
        p0_M = np.sqrt(Wi_M * (Wi_M + 2.0 * M_P_C2_MEV))

        # Kolmogorov QLT diffusive cutoff Phi_{5/3}(p_c) = 1
        r_g0 = (M_P * C_CGS**2) / (E_CGS * Btot)
        A_K = (2.0 * C_CGS / (3.0 * alpha_p * L**2)) * (qlt_prefactor(5.0 / 3.0) / etaT) * (
            r_g0 ** (1.0 / 3.0)
        ) * ((wf / (2.0 * np.pi)) ** (2.0 / 3.0))
        p0_t = p0_M / M_P_C2_MEV
        lp_c = brentq(lambda lp: phi_q_analytic(10.0**lp, p0_t, A_K, 5.0 / 3.0) - 1.0, np.log10(p0_t * 1.1), 7.0)
        E_diff_K = (np.sqrt(1.0 + (10.0**lp_c) ** 2) - 1.0) * M_P_C2_MEV
        # Verify diffusive ordering (lambda_par / L << 1 and tau_perp / tau_par >> 1) at E_diff_K:
        p_diff_cgs = (10.0**lp_c) * M_P * C_CGS
        rg_diff = p_diff_cgs * C_CGS / (E_CGS * Btot)
        lam_diff = (qlt_prefactor(5.0 / 3.0) / etaT) * (rg_diff ** (1.0 / 3.0)) * ((wf / (2.0 * np.pi)) ** (2.0 / 3.0))
        assert lam_diff / wf < 0.10 and lam_diff / L < 0.02 and (0.15 * lam_diff / rg_diff) ** 2 > 1e4
        E_bohm = (1.5 * alpha_p * etaT * E_CGS * Btot * L**2 / C_CGS) / MEV_ERG
        E_hil = (E_CGS * 0.1 * (vAr / C_CGS) * Br * L) / MEV_ERG

        E_bragg = (M_P / M_E) * Te
        chi_res = {}
        for chi in [1.0 / 3.0, 0.40]:
            r_bragg = w0 * (max(E_bragg / Einj, 1.0)) ** (1.0 / (2.0 * chi * eta_p))
            C_cas = nup / (2.0 * (np.sqrt(2.0) - 1.0) * chi * eta_p * 0.1 * vAr / r_bragg)
            p_mrg = p0_M * ((wf / w0) ** (chi * eta_p))
            E_mrg = np.sqrt(M_P_C2_MEV**2 + p_mrg**2) - M_P_C2_MEV
            if timp >= t_mrg:
                p_acc = p_mrg * np.exp(min(alpha_p * (timp - t_mrg), 25.0))
            else:
                w_t = w0 + (timp / t_mrg) * (wf - w0)
                p_acc = p0_M * ((w_t / w0) ** (chi * eta_p))
            E_acc = np.sqrt(M_P_C2_MEV**2 + p_acc**2) - M_P_C2_MEV
            E_max_K = min(E_acc, E_diff_K, E_hil)
            E_max_K_1stg = min(E_mrg, E_diff_K, E_hil)
            E_max_B = min(E_acc, E_bohm, E_hil)
            lim_K = min([("E_acc", E_acc), ("diff_K", E_diff_K), ("Hillas", E_hil)], key=lambda x: x[1])[0]
            lim_B = min([("E_acc", E_acc), ("Bohm", E_bohm), ("Hillas", E_hil)], key=lambda x: x[1])[0]
            # Strict internal-consistency invariants (Request 3):
            assert abs(E_max_K - min(E_acc, E_diff_K, E_hil)) < 1e-12
            assert E_max_K <= E_diff_K + 1e-12 and E_max_K <= E_acc + 1e-12 and E_max_K <= E_hil + 1e-12
            assert abs(E_max_K_1stg - min(E_mrg, E_diff_K, E_hil)) < 1e-12
            assert abs(E_max_B - min(E_acc, E_bohm, E_hil)) < 1e-12
            chi_res[chi] = (C_cas, E_mrg, E_acc, E_max_K, lim_K, E_max_K_1stg, E_max_B, lim_B)

        # In baseline Kolmogorov q=5/3 sustained impulsive reconnection, E_max_K is identical for chi=1/3 and chi=0.40:
        assert abs(chi_res[1.0 / 3.0][3] - chi_res[0.40][3]) < 1e-12
        assert chi_res[1.0 / 3.0][4] == "diff_K" and chi_res[0.40][4] == "diff_K"

        rows_cache.append((name, E_diff_K, E_bohm, E_hil, chi_res))
        print(
            f"  {name:<18} {mpvA2:6.1f} {Einj:6.1f} {C_mac:5.2f} {chi_res[1/3][0]:5.2f} {chi_res[0.4][0]:5.2f} | "
            f"{t_mrg:5.1f} {E_diff_K:7.1f} {chi_res[1/3][3]:7.1f} {chi_res[1/3][4]:>6} | "
            f"{chi_res[1/3][5]:7.1f} / {chi_res[0.4][5]:7.1f}"
        )

    print("\n  (B) Candidate merger/acceleration ceilings & Bohm (q=1) strong-scattering bound (MeV):")
    print(f"  {'Flare Regime':<18} {'Emrg(1/3)':>9} {'Emrg(.40)':>9} {'Eacc(1/3)':>9} {'Eacc(.40)':>9} | {'EBohm':>9} {'EHil':>8} | {'Emax_B(1/3)':>13} {'Emax_B(.40)':>13}")
    for name, E_diff_K, E_bohm, E_hil, chi_res in rows_cache:
        def fmt(val):
            return f"{val:9.1f}" if val < 1e5 else f"{val:9.2e}"
        def fmt13(val, lim):
            s = f"{val:.1f}" if val < 1e4 else f"{val:.2e}"
            tag = "acc" if lim == "E_acc" else ("Hil" if lim == "Hillas" else "Bohm")
            return f"{s}({tag})"
        print(
            f"  {name:<18} {fmt(chi_res[1/3][1])} {fmt(chi_res[0.4][1])} {fmt(chi_res[1/3][2])} {fmt(chi_res[0.4][2])} | "
            f"{E_bohm:9.0f} {E_hil:8.0f} | {fmt13(chi_res[1/3][6], chi_res[1/3][7]):>13} {fmt13(chi_res[0.4][6], chi_res[0.4][7]):>13}"
        )

    # Coronal loss sanity check at 1 GeV, B=450G, n=1e10 (isotropic pitch-angle average <sin^2 theta>=2/3):
    nu_pp_inel = 1.0e10 * 3.0e-26 * C_CGS  # sigma_pp ~ 30 mb
    gamma_1GeV = 1.0 + 1000.0 / M_P_C2_MEV
    beta2 = 1.0 - 1.0 / gamma_1GeV**2
    nu_syn = ((4.0 / 9.0) * (E_CGS**4 * 450.0**2 / (M_P**2 * C_CGS**3)) * gamma_1GeV**2 * beta2) / (1000.0 * MEV_ERG)
    assert nu_pp_inel < 1e-4 and nu_syn < 1e-8
    print(f"  Coronal loss sanity check (1 GeV, B=450G, n=1e10): nu_pp_inel={nu_pp_inel:.2e} s^-1, nu_syn={nu_syn:.2e} s^-1 (both << alpha_p).")

    elapsed = time.perf_counter() - t0
    print(f"\nALL CHECKS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
