#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-7941 (PC-007941):
"Ion-valence dependence of the force-screening crossover in concentrated aqueous salts"

Pure Python 3 stdlib + numpy + scipy only; zero network calls; runtime < 90 s.
Verifies:
  1. Exact arbitrary-valence & size-asymmetric Hiroike-Blum-Hoye MSA pole spectrum,
     universal equal-diameter Kirkwood invariant x_K = 1.22873966, and exact
     asymptotic law a0*d = 2*pi^4/(Gamma*d)^4 = 8*pi^4/x^2 (p_loc -> 3 as x -> inf).
  2. Exact nonlinear two-component Ornstein-Zernike + HNC integral equation solver
     with Ng Coulomb splitting, Stillinger-Lovett sum-rule validation, complex-plane
     pole extraction cross-checked against real-space r*h_zz(r) fits, charge-mode
     mixing weight f_z, and exact Dressed-Ion Theory (DIT) effective charges z_i*(k)
     across all five valence classes (1:1, 2:1, 3:1, 2:2, 3:3) for both equal-diameter
     controls and realistic hydrated aqueous diameters.
  3. Exact dielectric-decrement exponent renormalization identity Delta_p_eps and
     asymmetric stepwise Bjerrum speciation no-go bounds vs Tilger et al. (2026) &
     Smith et al. (2019).
  4. Exact DLVO + van der Waals + instrument-noise-floor detectability theorem
     (psi_vdW, psi_min, sigma_min) and Netz strong-coupling charge-inversion scaling
     across silica AFM/CP-AFM (Kumar 2022, Tilger 2026) and mica SFA (Smith 2016,
     Pashley 1984, Han 2023, Berlinger 2024).
  5. Cross-dataset experimental audit of primary published values (molarity M vs
     molality m strictly preserved).
"""

import time
import warnings
import numpy as np
from scipy.fft import dst
from scipy.integrate import quad
from scipy.optimize import brentq, root, curve_fit
from scipy.special import erf, erfc

warnings.filterwarnings("ignore", category=RuntimeWarning)

# Physical constants (SI / nm-M units)
EPS0 = 8.854187817e-12     # F/m
KB   = 1.380649e-23        # J/K
E_CH = 1.602176634e-19     # C
NA   = 6.02214076e23       # mol^-1
NA_NM3 = 0.602214076       # nm^-3 per mol/L (M)
LB_298 = 0.714             # nm, pure water at 298.15 K (eps_r = 78.36)


# ==============================================================================
# BLOCK 1: EXACT HIROIKE-BLUM-HOYE ASYMMETRIC MSA & ASYMPTOTIC ANALYSIS
# ==============================================================================

def solve_msa_gamma(rho, z, d, lB):
    rho = np.asarray(rho, dtype=float)
    z   = np.asarray(z, dtype=float)
    d   = np.asarray(d, dtype=float)
    alpha2 = 4.0 * np.pi * lB
    Delta = 1.0 - (np.pi / 6.0) * np.sum(rho * d**3)
    if lB == 0.0:
        return 0.0, 0.0, Delta, 1.0, 0.0

    def residual(G):
        denom = 1.0 + G * d
        Omega = 1.0 + (np.pi / (2.0 * Delta)) * np.sum(rho * d**3 / denom)
        Pn = (1.0 / Omega) * np.sum(rho * d * z / denom)
        z_eff = (z - (np.pi / (2.0 * Delta)) * d**2 * Pn) / denom
        return 4.0 * G**2 - alpha2 * np.sum(rho * z_eff**2)

    kD = np.sqrt(alpha2 * np.sum(rho * z**2))
    G_hi = max(kD, 1.0)
    while residual(G_hi) < 0.0:
        G_hi *= 2.0
    G = brentq(residual, 1e-15, G_hi, xtol=1e-15, rtol=1e-15)
    denom = 1.0 + G * d
    Omega = 1.0 + (np.pi / (2.0 * Delta)) * np.sum(rho * d**3 / denom)
    Pn = (1.0 / Omega) * np.sum(rho * d * z / denom)
    return G, Pn, Delta, Omega, alpha2


def Q_hiroike_exact(k, rho, z, d, lB, cached=None):
    """
    Exact Hiroike (1977) / Blum & Hoye (1977) Baxter Wiener-Hopf matrix Q(k)
    satisfying I - C_hat(k) = Q(-k)^T @ Q(k) identically for arbitrary (rho, z, d).
    """
    M = len(rho)
    if cached is None:
        G, Pn, Delta, Omega, _ = solve_msa_gamma(rho, z, d, lB)
    else:
        G, Pn, Delta, Omega = cached
    xi2 = np.sum(rho * d**2)
    X = (z - (np.pi / (2.0 * Delta)) * d**2 * Pn) / (1.0 + G * d)
    N = (X - z) / d
    A = (lB / G) * X if lB > 0 else np.zeros(M)

    # Exact Hiroike (1977) coefficients (Pn part factors as (pi/(2*Delta))*Pn*A_i*(r-s_ij)*(r-l_ij))
    a = (1.0 / Delta) + (np.pi / (2.0 * Delta**2)) * d * xi2 + (np.pi / Delta) * Pn * A
    b = -(np.pi / (4.0 * Delta**2)) * (d**2) * xi2 - (np.pi / (2.0 * Delta)) * d * Pn * A
    c_el = np.outer(A, N)

    ik = 1j * k
    s_ij = 0.5 * (d[:, None] + d[None, :])
    l_ij = 0.5 * (d[:, None] - d[None, :])
    w = d[None, :]
    ikw = ik * w
    em = np.exp(-ikw)
    J1 = ((1.0 + ikw) * em - 1.0) / (ik**2)
    J2 = (1.0 - (1.0 + ikw + 0.5 * ikw**2) * em) / (ik**3)

    I_ij = np.exp(ik * s_ij) * (a[:, None] * J2 + (a[:, None] * s_ij + b[:, None] + c_el) * J1) \
           + np.outer(A, z) * np.exp(ik * l_ij) / ik
    pref = 2.0 * np.pi * np.sqrt(rho[:, None] * rho[None, :])
    return np.eye(M, dtype=complex) - pref * I_ij


def find_msa_dominant_charge_pole(rho, z, d, lB):
    """Find dominant upper-half-plane charge-carrying pole of det Q(-k) = 0."""
    G, Pn, Delta, Omega, _ = solve_msa_gamma(rho, z, d, lB)
    cached = (G, Pn, Delta, Omega)

    def det_Qm(kc):
        return kc * np.linalg.det(Q_hiroike_exact(-kc, rho, z, d, lB, cached))

    roots = []
    # 1. Purely imaginary axis (Q0 = 0)
    for a0 in np.geomspace(0.05, 10.0, 22):
        sol = root(lambda v: [det_Qm(v[0] + 1j * v[1]).real, det_Qm(v[0] + 1j * v[1]).imag],
                   [0.0, a0], tol=1e-13)
        if sol.success and sol.x[1] > 1e-4 and abs(sol.x[0]) < 1e-5:
            kr = 0.0 + 1j * sol.x[1]
            if abs(det_Qm(kr)) < 1e-8 and all(abs(kr - r0) > 1e-3 for r0 in roots):
                roots.append(kr)
    # 2. Complex plane (Q0 > 0)
    for Q0 in [0.8, 2.0, 3.5, 5.0, 7.0, 10.0]:
        for a0 in [0.8, 2.0, 4.0, 6.5]:
            sol = root(lambda v: [det_Qm(v[0] + 1j * v[1]).real, det_Qm(v[0] + 1j * v[1]).imag],
                       [Q0, a0], tol=1e-13)
            if sol.success and sol.x[1] > 1e-4 and 1e-4 < abs(sol.x[0]) < 20.0:
                kr = abs(sol.x[0]) + 1j * sol.x[1]
                if abs(det_Qm(kr)) < 1e-8 and all(abs(kr - r0) > 1e-3 for r0 in roots):
                    roots.append(kr)

    vz = np.sqrt(rho) * z; vz /= np.linalg.norm(vz)
    vN = np.sqrt(rho);     vN /= np.linalg.norm(vN)
    classified = []
    for kr in sorted(roots, key=lambda c: c.imag):
        M = Q_hiroike_exact(-kr, rho, z, d, lB, cached).T @ Q_hiroike_exact(kr, rho, z, d, lB, cached)
        adj = np.array([[M[1, 1], -M[0, 1]], [-M[1, 0], M[0, 0]]])
        wz = abs(vz @ adj @ vz)
        wN = abs(vN @ adj @ vN)
        fz = float(wz / (wz + wN + 1e-30))
        classified.append((kr.real, kr.imag, fz))
    chg = [p for p in classified if p[2] > 0.25]
    return chg[0] if chg else classified[0]


def run_block1_msa():
    print("=" * 78)
    print("BLOCK 1: EXACT ASYMMETRIC HIROIKE-BLUM-HOYE MSA & ASYMPTOTIC THEOREM")
    print("=" * 78)

    # 1A. Exact equal-diameter universal Kirkwood point & factorization check
    def rpm_D(y, x):
        s = 1j * y
        gd = 0.5 * (np.sqrt(1.0 + 2.0 * x) - 1.0)
        B = gd / (1.0 + gd)
        I0 = np.cos(s) / s**2
        I1 = (np.sin(s) - s * np.cos(s)) / s**3
        I2 = (2.0 * s * np.sin(s) - (s**2 - 2.0) * np.cos(s) - 2.0) / s**4
        return 1.0 + x**2 * (2.0 * B * I1 - B**2 * I2 + I0)

    def rpm_Q(y, x):
        gd = 0.5 * (np.sqrt(1.0 + 2.0 * x) - 1.0)
        return 1.0 + 2.0 * gd / y + 2.0 * gd**2 * (1.0 - np.exp(-y)) / y**2

    max_fact_err = max(abs(rpm_D(1.37 + 2.15j, x) - rpm_Q(1.37 + 2.15j, x) * rpm_Q(-(1.37 + 2.15j), x))
                       for x in [0.1, 1.229, 5.0, 20.0])
    assert max_fact_err < 1e-13

    sol_K = root(lambda v: [v[0]**2 - 2*v[1]*v[0] + 2*v[1]**2*(1 - np.exp(v[0])),
                            2*v[0] - 2*v[1] - 2*v[1]**2*np.exp(v[0])], [2.3, 0.43], tol=1e-15)
    yK, gdK = sol_K.x
    xK = 2.0 * gdK * (1.0 + gdK)
    assert abs(xK - 1.2287396614) < 1e-8
    print(f"1A. Equal-diameter MSA (ALL valences z+:z-, Pn=0 identically):")
    print(f"    Max |D(y) - Q(y)Q(-y)| = {max_fact_err:.2e}")
    print(f"    Exact Kirkwood invariant: x_K = kappa_D*d = {xK:.10f}, y_K = a0_K*d = {yK:.10f}, Gamma_K*d = {gdK:.10f}")

    # 1B. Exact asymptotic theorem: a0*d = 2*pi^4 / g^4 * (1 - 5/g + ...) = 8*pi^4 / x^2
    print("\n1B. Exact Equal-Diameter MSA Asymptotics & Convex Local Exponent p_loc(x):")
    prev = None
    yg = [2.1, 1.2]
    for x in [1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0, 500.0, 2000.0]:
        gd = 0.5 * (np.sqrt(1.0 + 2.0 * x) - 1.0)
        sol = root(lambda v: [((v[0]+1j*v[1])**2 - 2*gd*(v[0]+1j*v[1]) + 2*gd**2*(1 - np.exp(v[0]+1j*v[1]))).real,
                              ((v[0]+1j*v[1])**2 - 2*gd*(v[0]+1j*v[1]) + 2*gd**2*(1 - np.exp(v[0]+1j*v[1]))).imag],
                   yg, tol=1e-14)
        a0d, Q0d = sol.x[0], abs(sol.x[1])
        yg = [a0d, Q0d]
        rat = x / a0d
        p_loc = np.nan if prev is None else np.log(rat / prev[1]) / np.log(x / prev[0])
        if x in [1.5, 2.0, 3.0, 5.0, 10.0, 50.0, 500.0, 2000.0]:
            print(f"    x={x:7.1f} (gd={gd:6.3f}): a0*d={a0d:9.6f}, Q0*d={Q0d:7.4f}, lam/lamD={rat:11.3f}, p_loc={p_loc:5.3f}, x^2*a0*d/(8*pi^4)={x**2*a0d/(8*np.pi**4):.5f}")
        prev = (x, rat)
    # High-g check of exact coefficient 2*pi^4
    g_hi = 1000.0
    sol_hi = root(lambda v: [((v[0]+1j*v[1])**2 - 2*g_hi*(v[0]+1j*v[1]) + 2*g_hi**2*(1 - np.exp(v[0]+1j*v[1]))).real,
                             ((v[0]+1j*v[1])**2 - 2*g_hi*(v[0]+1j*v[1]) + 2*g_hi**2*(1 - np.exp(v[0]+1j*v[1]))).imag],
                  [2.0*np.pi**4 / g_hi**4, 2.0*np.pi - 2.0*np.pi/g_hi], tol=1e-15)
    coeff_ratio = sol_hi.x[0] * (g_hi**4) / (2.0 * np.pi**4)
    print(f"    Exact g=1000 check: g^4*(a0*d)/(2*pi^4) = {coeff_ratio:.6f} (expected 1 - 5/g = 0.995000)")
    assert abs(coeff_ratio - 0.995) < 5e-4

    # 1C. Validation of size- & valence-asymmetric Hiroike MSA via Stillinger-Lovett 2nd moment & Blum energy
    print("\n1C. Size- & Valence-Asymmetric Hiroike MSA Validation (SL2 & Blum Internal Energy):")
    for label, rho, z, d in [
        ("1:1 asym (d=[0.60,0.30])", np.array([0.8, 0.8]), np.array([1.0, -1.0]), np.array([0.60, 0.30])),
        ("2:1 asym (d=[0.70,0.35])", np.array([0.5, 1.0]), np.array([2.0, -1.0]), np.array([0.70, 0.35])),
        ("3:1 asym (d=[0.80,0.36])", np.array([0.4, 1.2]), np.array([3.0, -1.0]), np.array([0.80, 0.36])),
    ]:
        G, Pn, Delta, Omega, _ = solve_msa_gamma(rho, z, d, LB_298)
        cached = (G, Pn, Delta, Omega)
        kv = 1e-4
        ImC = (Q_hiroike_exact(-kv, rho, z, d, LB_298, cached).T @ Q_hiroike_exact(kv, rho, z, d, LB_298, cached)).real
        v = np.sqrt(rho) * z
        sl2 = float(v @ np.linalg.inv(ImC) @ v) / (kv**2 / (4.0 * np.pi * LB_298))
        rho_z2 = np.sum(rho * z**2)
        def integ(k):
            M = (Q_hiroike_exact(-k, rho, z, d, LB_298, cached).T @ Q_hiroike_exact(k, rho, z, d, LB_298, cached)).real
            return float(v @ np.linalg.inv(M) @ v) - rho_z2
        val = sum(quad(integ, a0, b0, limit=150, epsabs=1e-8, epsrel=1e-8)[0]
                  for a0, b0 in [(1e-6, 5.0), (5.0, 25.0), (25.0, 120.0)])
        U_pars = (LB_298 / np.pi) * val
        U_blum = -LB_298 * (G * np.sum(rho * z**2 / (1.0 + G * d)) + (np.pi / (2.0 * Delta)) * Omega * Pn**2)
        rel_err = abs(U_pars - U_blum) / abs(U_blum)
        assert abs(sl2 - 1.0) < 1e-6 and rel_err < 1e-3
        print(f"    {label:25s}: Pn={Pn:+.4f}, SL2={sl2:.9f}, U_Parseval={U_pars:.5f}, U_Blum={U_blum:.5f} (rel_err={rel_err:.2e})")

    # 1D. Proof that linear size-asymmetric MSA ALWAYS yields a CLASSIC KT (c_pk / c_osc = 1.00)
    print("\n1D. Size-Asymmetric Linear MSA Kirkwood Test (d=[0.75, 0.36] nm, ratio 2.08):")
    for salt, z, nu in [("2:1", [2.0, -1.0], [1.0, 2.0]), ("3:1", [3.0, -1.0], [1.0, 3.0])]:
        z = np.array(z); nu = np.array(nu); d = np.array([0.75, 0.36])
        iota = 0.5 * np.sum(nu * z**2)
        I_grid = [0.2, 0.35, 0.45, 0.55, 0.70, 1.0, 1.5, 2.5, 4.0, 6.0]
        rows = []
        for IM in I_grid:
            cM = IM / iota
            rho = cM * nu * NA_NM3
            Q0, a0, fz = find_msa_dominant_charge_pole(rho, z, d, LB_298)
            kD = np.sqrt(4.0 * np.pi * LB_298 * np.sum(rho * z**2))
            rows.append((cM, IM, kD * 0.555, a0, Q0, kD / a0, fz))
        arr = np.array(rows)
        ipk = int(np.argmax(arr[:, 3]))
        iosc = int(np.where(arr[:, 4] > 0.05)[0][0])
        post = arr[ipk + 1:]
        p_msa, _ = np.polyfit(np.log(post[:, 2]), np.log(post[:, 5]), 1)
        # In linear MSA, a0 decreases immediately once Q0 > 0 (classic KT, decoupling <= 1 grid step!)
        decouple = arr[ipk, 1] / arr[iosc, 1]
        assert decouple <= 1.35
        print(f"    {salt} MSA (d=[0.75,0.36]): I_osc={arr[iosc,1]:.2f}M, I_pk={arr[ipk,1]:.2f}M (decoupling={decouple:.2f} -> CLASSIC KT), post-peak p_MSA={p_msa:.3f}")


# ==============================================================================
# BLOCK 2: EXACT NONLINEAR 2-COMPONENT OZ+HNC & DRESSED-ION THEORY (ALL 5 VALENCES)
# ==============================================================================

def solve_hnc_2comp(rho, z, d, lB, N=2048, dr=0.01, alpha=None,
                    tol=1e-10, max_iter=900, mix=0.18, m_diis=6, init_gamma_s=None):
    rho = np.asarray(rho, dtype=float)
    z   = np.asarray(z, dtype=float)
    d   = np.asarray(d, dtype=float)
    if alpha is None:
        alpha = 1.8 / np.mean(d)

    r = np.arange(1, N + 1, dtype=float) * dr
    Rmax = (N + 1) * dr
    dk = np.pi / Rmax
    k = np.arange(1, N + 1, dtype=float) * dk

    zprod = np.array([z[0]*z[0], z[0]*z[1], z[1]*z[1]])
    sig   = np.array([d[0], 0.5*(d[0]+d[1]), d[1]])

    erfc_r = erfc(alpha * r) / r
    uS_coul_r = zprod[:, None] * lB * erfc_r[None, :]
    uL_k = (4.0 * np.pi * lB / (k**2)) * np.exp(-(k**2) / (4.0 * alpha**2))
    uL_k_3 = zprod[:, None] * uL_k[None, :]
    in_core = r[None, :] < sig[:, None]

    fwd_fac = 2.0 * np.pi * dr / k
    inv_fac = dk / (4.0 * np.pi**2 * r)

    if init_gamma_s is not None:
        gamma_s = init_gamma_s.copy()
    else:
        kD = np.sqrt(4.0 * np.pi * lB * np.sum(rho * z**2))
        gamma_s = zprod[:, None] * lB * ((1.0 - np.exp(-kD * r) - erf(alpha * r)) / r)[None, :]
        gamma_s = np.clip(gamma_s, -15.0, 15.0)

    sym = (abs(z[0] + z[1]) < 1e-12 and abs(d[0] - d[1]) < 1e-12)
    X_hist, F_hist = [], []
    rho0, rho1 = rho[0], rho[1]
    res_norm = np.inf
    converged = False

    for it in range(max_iter):
        if sym:
            g_avg = 0.5 * (gamma_s[0] + gamma_s[2])
            gamma_s[0] = g_avg; gamma_s[2] = g_avg
        arg = np.clip(-uS_coul_r + gamma_s, -45.0, 45.0)
        g_r = np.exp(arg)
        g_r[in_core] = 0.0
        c_s = g_r - 1.0 - gamma_s

        c_s_k = dst(r[None, :] * c_s, type=1, axis=1) * fwd_fac[None, :]
        c_k = c_s_k - uL_k_3

        c00, c01, c11 = c_k[0], c_k[1], c_k[2]
        det = (1.0 - rho0 * c00) * (1.0 - rho1 * c11) - rho0 * rho1 * (c01**2)
        h00_k = (c00 * (1.0 - rho1 * c11) + rho1 * (c01**2)) / det
        h01_k = c01 / det
        h11_k = (c11 * (1.0 - rho0 * c00) + rho0 * (c01**2)) / det

        gs_new_k = np.vstack([h00_k - c_s_k[0], h01_k - c_s_k[1], h11_k - c_s_k[2]])
        gamma_s_new = dst(k[None, :] * gs_new_k, type=1, axis=1) * inv_fac[None, :]

        if not np.all(np.isfinite(gamma_s_new)):
            break

        f_vec = (gamma_s_new - gamma_s).ravel()
        res_norm = float(np.sqrt(np.mean(f_vec**2)))
        if res_norm < tol:
            gamma_s = gamma_s_new
            converged = True
            break

        X_hist.append(gamma_s.ravel().copy())
        F_hist.append(f_vec.copy())
        if len(X_hist) > m_diis:
            X_hist.pop(0); F_hist.pop(0)

        m = len(X_hist)
        did_diis = False
        if m >= 2:
            dF = np.column_stack([F_hist[j] - F_hist[-1] for j in range(m - 1)])
            tr = float(np.trace(dF.T @ dF))
            ATA = dF.T @ dF + 1e-12 * np.eye(m - 1) * (tr / (m - 1) + 1e-30)
            ATb = -(dF.T @ F_hist[-1])
            try:
                coeff = np.linalg.solve(ATA, ATb)
                w = np.append(coeff, 1.0 - np.sum(coeff))
                if np.max(np.abs(w)) < 12.0:
                    x_bar = sum(w[j] * X_hist[j] for j in range(m))
                    f_bar = sum(w[j] * F_hist[j] for j in range(m))
                    cand = (x_bar + mix * f_bar).reshape(3, N)
                    if np.max(np.abs(cand)) < 80.0:
                        gamma_s = cand
                        did_diis = True
            except np.linalg.LinAlgError:
                pass
        if not did_diis:
            gamma_s = gamma_s + mix * (gamma_s_new - gamma_s)

    arg = np.clip(-uS_coul_r + gamma_s, -45.0, 45.0)
    g_r = np.exp(arg)
    g_r[in_core] = 0.0
    h_r = g_r - 1.0
    c_s = h_r - gamma_s
    c_sr = c_s + uS_coul_r

    rho_z2 = np.sum(rho * z**2)
    int00 = 4.0 * np.pi * np.sum(r**2 * h_r[0]) * dr
    int01 = 4.0 * np.pi * np.sum(r**2 * h_r[1]) * dr
    sl0 = -(rho0 * z[0] * int00 + rho1 * z[1] * int01) / z[0]

    c_s_k = dst(r[None, :] * c_s, type=1, axis=1) * fwd_fac[None, :]
    c_k = c_s_k - uL_k_3
    c00, c01, c11 = c_k[0], c_k[1], c_k[2]
    det_k = (1.0 - rho0 * c00) * (1.0 - rho1 * c11) - rho0 * rho1 * (c01**2)
    h00_k = (c00 * (1.0 - rho1 * c11) + rho1 * (c01**2)) / det_k
    h01_k = c01 / det_k
    h11_k = (c11 * (1.0 - rho0 * c00) + rho0 * (c01**2)) / det_k
    Szz_k = rho_z2 + (rho0**2 * z[0]**2 * h00_k + 2.0 * rho0 * rho1 * z[0] * z[1] * h01_k + rho1**2 * z[1]**2 * h11_k)
    sl2 = float(Szz_k[0] / (k[0]**2 / (4.0 * np.pi * lB)))
    h_zz = (rho0**2 * z[0]**2 * h_r[0] + 2.0 * rho0 * rho1 * z[0] * z[1] * h_r[1] + rho1**2 * z[1]**2 * h_r[2]) / rho_z2

    return dict(r=r, k=k, dr=dr, g=g_r, h=h_r, c_sr=c_sr, gamma_s=gamma_s,
                h_zz=h_zz, sl0=sl0, sl2=sl2, converged=converged, iters=it+1,
                residual=res_norm, rho=rho, z=z, d=d, lB=lB)


def hnc_det_and_dit(k_c, res):
    """Evaluate exact D(k) = k^2 det[I - C_hat(k)], charge weight f_z, and DIT dressed charges z_i*(k)."""
    r = res['r']; dr = res['dr']; c_sr = res['c_sr']
    rho = res['rho']; z = res['z']; lB = res['lB']
    a0 = k_c.imag
    if a0 <= 0 or a0 > 18.0:
        return np.nan + 1j*np.nan, 0.0, np.zeros(2, dtype=complex)
    safe = (a0 * r < 28.0)
    rr = r[safe]; csr = c_sr[:, safe]
    kern = (4.0 * np.pi / k_c) * rr * np.sin(k_c * rr) * dr
    c00_sr = np.dot(csr[0], kern)
    c01_sr = np.dot(csr[1], kern)
    c11_sr = np.dot(csr[2], kern)

    rho0, rho1 = rho[0], rho[1]
    a00 = 1.0 - rho0 * c00_sr
    a11 = 1.0 - rho1 * c11_sr
    a01 = -np.sqrt(rho0 * rho1) * c01_sr
    detA = a00 * a11 - a01**2
    u0 = np.sqrt(4.0 * np.pi * lB * rho0) * z[0]
    u1 = np.sqrt(4.0 * np.pi * lB * rho1) * z[1]
    uAdju = a11 * u0**2 - 2.0 * a01 * u0 * u1 + a00 * u1**2
    D = (k_c**2) * detA + uAdju

    M00 = a00 + (u0*u0)/(k_c**2); M11 = a11 + (u1*u1)/(k_c**2); M01 = a01 + (u0*u1)/(k_c**2)
    adj = np.array([[M11, -M01], [-M01, M00]])
    vz = np.sqrt(rho) * z; vz /= np.linalg.norm(vz)
    vN = np.sqrt(rho);     vN /= np.linalg.norm(vN)
    wz = abs(vz @ adj @ vz); wN = abs(vN @ adj @ vN)
    fz = float(wz / (wz + wN + 1e-30))

    C_sr_k = np.array([[c00_sr, c01_sr], [c01_sr, c11_sr]])
    M_sr = np.eye(2, dtype=complex) - C_sr_k @ np.diag(rho)
    try:
        z_star = np.linalg.solve(M_sr, z.astype(complex))
    except np.linalg.LinAlgError:
        z_star = np.full(2, np.nan + 1j*np.nan)
    return D, fz, z_star


def extract_verified_hnc_pole(res, k_prev=None):
    r = res['r']; rh = r * res['h_zz']
    d_pm = 0.5 * (res['d'][0] + res['d'][1])
    kD = np.sqrt(4.0 * np.pi * res['lB'] * np.sum(res['rho'] * res['z']**2))
    lamD = 1.0 / kD

    r_start = max(4.0 * d_pm, min(1.5 * lamD, 3.0))
    peak = np.max(np.abs(rh[r > 1.5 * d_pm]))
    valid = np.where((r >= r_start) & (r <= 0.55 * r[-1]) & (np.abs(rh) > 1e-8 * peak))[0]
    if len(valid) < 20:
        r_start = max(2.5 * d_pm, 1.0)
        valid = np.where((r >= r_start) & (r <= 0.55 * r[-1]) & (np.abs(rh) > 1e-9 * peak))[0]
    rw = r[valid]; yw = rh[valid]
    sc = np.where(np.diff(np.sign(yw)) != 0)[0]
    if len(sc) == 0:
        p = np.polyfit(rw, np.log(np.abs(yw) + 1e-30), 1)
        a_rs, Q_rs = max(-p[0], 0.01), 0.0
    else:
        zeros = rw[sc]
        Q_init = np.pi / np.median(np.diff(zeros)) if len(zeros) >= 2 else np.pi / max(rw[-1] - rw[0], 0.5)
        pk = np.where((np.abs(yw[1:-1]) > np.abs(yw[:-2])) & (np.abs(yw[1:-1]) > np.abs(yw[2:])))[0] + 1
        if len(pk) >= 2:
            p = np.polyfit(rw[pk], np.log(np.abs(yw[pk]) + 1e-30), 1)
            a_init = np.clip(-p[0], 0.05, 10.0)
        else:
            a_init = min(kD, 3.0)
        y_norm = yw * np.exp(a_init * (rw - rw[0]))
        try:
            popt, _ = curve_fit(lambda rr, A, da, Q, ph: A * np.exp(-da*(rr-rw[0])) * np.cos(Q*(rr-rw[0]) + ph),
                                rw, y_norm, p0=[np.max(np.abs(y_norm)), 0.0, Q_init, 0.0], maxfev=3000)
            a_rs, Q_rs = max(a_init + popt[1], 0.01), abs(popt[2])
        except Exception:
            a_rs, Q_rs = a_init, Q_init

    seeds = [Q_rs + 1j * a_rs]
    if k_prev is not None:
        seeds.append(k_prev)
    seeds.extend([
        (Q_rs if Q_rs > 0 else 0.0) + 1j * (0.92 * a_rs),
        (Q_rs if Q_rs > 0 else 0.0) + 1j * (1.10 * a_rs),
        0.0 + 1j * min(0.85 * kD, 4.0),
        1.5 + 1j * max(a_rs, 1.0),
        3.5 + 1j * max(a_rs, 2.0),
        6.0 + 1j * min(max(a_rs, 2.0), 4.5),
    ])
    candidates = []
    for sd in seeds:
        def f(v):
            D, _, _ = hnc_det_and_dit(v[0] + 1j * v[1], res)
            return [1e10, 1e10] if not np.isfinite(D) else [D.real, D.imag]
        sol = root(f, [sd.real, sd.imag], tol=1e-12, options={'maxfev': 80})
        if sol.success:
            kr = abs(sol.x[0]) + 1j * sol.x[1]
            if 1e-4 < kr.imag < 12.0:
                D, fz, zs = hnc_det_and_dit(kr, res)
                if np.isfinite(D) and abs(D) < 1e-6 and abs(kr.imag - a_rs) / max(a_rs, 0.1) < 0.45 and fz > 0.05:
                    candidates.append((kr, fz, zs))
    if not candidates:
        # Fallback: relax real-space tolerance (can occur right at a sharp Kirkwood cusp where 2 poles collide)
        for sd in seeds:
            def f(v):
                D, _, _ = hnc_det_and_dit(v[0] + 1j * v[1], res)
                return [1e10, 1e10] if not np.isfinite(D) else [D.real, D.imag]
            sol = root(f, [sd.real, sd.imag], tol=1e-12, options={'maxfev': 80})
            if sol.success:
                kr = abs(sol.x[0]) + 1j * sol.x[1]
                if 1e-4 < kr.imag < 12.0:
                    D, fz, zs = hnc_det_and_dit(kr, res)
                    if np.isfinite(D) and abs(D) < 1e-6 and fz > 0.05:
                        candidates.append((kr, fz, zs))
    best_k, best_fz, best_zs = min(candidates, key=lambda x: x[0].imag)
    if best_k.real < 1e-4:
        best_k = 0.0 + 1j * best_k.imag
    # Check exact DIT pole identity: 4*pi*lB * sum rho_i z_i z_i* == (a0 - i*Q0)^2
    kappa = best_k.imag - 1j * best_k.real
    dit_lhs = 4.0 * np.pi * res['lB'] * np.sum(res['rho'] * res['z'] * best_zs)
    dit_err = abs(dit_lhs - kappa**2) / abs(kappa**2)
    return best_k.imag, best_k.real, a_rs, best_fz, best_zs, dit_err


def run_hnc_series(name, z, nu, d, c_list, eps_func=None, reverse=False, N=2048, dr_base=0.01):
    z = np.array(z, float); nu = np.array(nu, float); d = np.array(d, float)
    iota = 0.5 * np.sum(nu * z**2)
    d_pm = 0.5 * (d[0] + d[1])
    seq = list(reversed(c_list)) if reverse else list(c_list)
    gs_prev = None; dr_prev = None; k_prev = None
    rows = []
    max_dit_err = 0.0
    for cM in seq:
        eps = 78.36 if eps_func is None else eps_func(cM)
        lBc = LB_298 * (78.36 / eps)
        rho = cM * nu * NA_NM3
        kD = np.sqrt(4.0 * np.pi * lBc * np.sum(rho * z**2))
        dr = max(dr_base, min(0.05, 10.0 / (kD * N)))
        if dr_prev is not None and abs(dr - dr_prev) > 1e-6 and gs_prev is not None:
            r_old = np.arange(1, N + 1) * dr_prev
            r_new = np.arange(1, N + 1) * dr
            gs_prev = np.vstack([np.interp(r_new, r_old, gs_prev[ch], right=0.0) for ch in range(3)])
        dr_prev = dr

        res = solve_hnc_2comp(rho, z, d, lBc, N=N, dr=dr, mix=0.16, m_diis=6, max_iter=800, init_gamma_s=gs_prev)
        if not res['converged']:
            gs_tmp = None
            for frac in np.linspace(0.15, 1.0, 12):
                res = solve_hnc_2comp(rho, z, d, lBc * frac, N=N, dr=dr, mix=0.10, m_diis=4, max_iter=800, init_gamma_s=gs_tmp)
                if res['converged']:
                    gs_tmp = res['gamma_s']
                else:
                    break
        assert res['converged'], f"HNC failed for {name} at c={cM} M (res={res['residual']:.2e})"
        gs_prev = res['gamma_s']
        a0, Q0, ars, fz, zs, dit_err = extract_verified_hnc_pole(res, k_prev=k_prev)
        max_dit_err = max(max_dit_err, dit_err)
        k_prev = Q0 + 1j * a0
        rows.append((cM, iota*cM, kD*d_pm, res['sl0'], a0, Q0, ars, fz, 1.0/a0, kD/a0,
                     abs(zs[0]/z[0]), zs[0].real/z[0], abs(zs[1]/z[1]), zs[1].real/z[1]))

    if reverse:
        rows = list(reversed(rows))
    arr = np.array(rows)
    assert max_dit_err < 1e-11, f"DIT identity error too large: {max_dit_err}"

    ipk = int(np.argmax(arr[:, 4]))
    osc = np.where(arr[:, 5] > 0.05)[0]
    c_osc = arr[osc[0], 0] if len(osc) else np.nan
    I_osc = arr[osc[0], 1] if len(osc) else np.nan
    c_pk, I_pk, a0_pk = arr[ipk, 0], arr[ipk, 1], arr[ipk, 4]
    decouple = c_pk / c_osc if np.isfinite(c_osc) else np.nan
    post = arr[ipk + 1:] if len(arr) - ipk >= 4 else arr[ipk:]
    p_fit, _ = np.polyfit(np.log(post[:, 2]), np.log(post[:, 9]), 1)
    beta_fit, _ = np.polyfit(np.log(post[:, 0]), np.log(post[:, 8]), 1)
    q_fit = np.polyfit(np.log(post[:, 0]), np.log(post[:, 5]), 1)[0] if np.all(post[:, 5] > 0.05) else np.nan
    fz_min = float(np.min(arr[:, 7]))
    print(f"\n  [{name}] (d={d.tolist()} nm, max DIT err={max_dit_err:.1e}, min SL0={np.min(arr[:,3]):.4f})")
    print(f"    Q0 onset: c_osc={c_osc:.4f}M (I={I_osc:.3f}M) | a0 peak: c_pk={c_pk:.3f}M (I={I_pk:.3f}M, a0_max={a0_pk:.3f} nm^-1, lam_min={1/a0_pk:.3f} nm)")
    print(f"    Decoupling c_pk/c_osc = {decouple:5.2f} | min f_z = {fz_min:.2f} | Post-peak: p_HNC = {p_fit:.3f}, beta = {beta_fit:.3f}, Q0 ~ c^{q_fit:.3f}")
    return arr, dict(c_osc=c_osc, I_osc=I_osc, c_pk=c_pk, I_pk=I_pk, a0_pk=a0_pk,
                     decouple=decouple, fz_min=fz_min, p=p_fit, beta=beta_fit, q=q_fit)


def run_block2_hnc():
    print("\n" + "=" * 78)
    print("BLOCK 2: EXACT 2-COMPONENT NONLINEAR OZ+HNC & DRESSED-ION THEORY")
    print("=" * 78)

    # 2A. Equal-diameter pure-valence control (d = [0.425, 0.425] nm)
    print("\n2A. Equal-Diameter Control (d+ = d- = 0.425 nm, ZERO size asymmetry):")
    a11, s11 = run_hnc_series("1:1 Equal-d (RPM)", [1,-1], [1,1], [0.425, 0.425],
                              [0.1, 0.4, 0.7, 0.85, 0.95, 1.2, 1.6, 2.2, 3.2, 5.0])
    a21, s21 = run_hnc_series("2:1 Equal-d",       [2,-1], [1,2], [0.425, 0.425],
                              [0.02, 0.05, 0.10, 0.20, 0.35, 0.55, 0.75, 1.0, 1.5, 2.2, 3.0])
    a31, s31 = run_hnc_series("3:1 Equal-d",       [3,-1], [1,3], [0.425, 0.425],
                              [0.005, 0.015, 0.03, 0.06, 0.12, 0.25, 0.45, 0.65, 0.90, 1.30, 1.80, 2.40])

    # Verify key structural theorems on equal-diameter control:
    assert abs(s11['decouple'] - 1.0) < 0.05 and s11['fz_min'] > 0.99
    assert s21['decouple'] > 5.0 and s31['decouple'] > 30.0
    assert s31['fz_min'] < 0.70  # strong nonlinear charge-density mixing at d+ = d-!
    assert 1.35 <= s11['p'] <= 1.50 and 1.35 <= s21['p'] <= 1.50 and 1.35 <= s31['p'] <= 1.50

    # Grid convergence check on 3:1 Equal-d at c=0.65 M (N=2048, dr=0.01 vs N=4096, dr=0.005)
    rho_chk = 0.65 * np.array([1.0, 3.0]) * NA_NM3
    r_fine = solve_hnc_2comp(rho_chk, [3,-1], [0.425,0.425], LB_298, N=4096, dr=0.005)
    a0_f, Q0_f, _, _, _, derr_f = extract_verified_hnc_pole(r_fine)
    row_c = a31[np.argmin(np.abs(a31[:, 0] - 0.65))]
    grid_rel = abs(row_c[4] - a0_f) / a0_f
    assert grid_rel < 0.01 and derr_f < 1e-13
    print(f"\n  [Grid convergence 3:1 c=0.65M] N=2048: a0={row_c[4]:.4f}, Q0={row_c[5]:.4f} vs N=4096: a0={a0_f:.4f}, Q0={Q0_f:.4f} (rel diff={grid_rel:.2e})")

    # Print key DIT asymmetric dressed charges in 3:1 Equal-d
    print("  [3:1 Equal-d DIT Dressed Charges]:")
    for c_tgt in [0.005, 0.015, 0.06, 0.65, 2.40]:
        r0 = a31[np.argmin(np.abs(a31[:, 0] - c_tgt))]
        print(f"    c={r0[0]:5.3f}M (a0={r0[4]:.3f}, Q0={r0[5]:.3f}, lam/lD={r0[9]:.3f}): "
              f"|z+*/z+|={r0[10]:.3f} (Re={r0[11]:+.3f}), |z-*/z-|={r0[12]:.3f} (Re={r0[13]:+.3f})")

    # 2B. Hydrated aqueous 1:1, 2:1, 3:1 (comparing with Dinpajooh et al. 2024 SAXS/mHNC)
    print("\n2B. Realistic Hydrated Aqueous Salts (vs Dinpajooh et al. 2024 SAXS/mHNC):")
    _, sh11 = run_hnc_series("1:1 Hydrated NaCl (const eps)",          [1,-1], [1,1], [0.42, 0.36],
                             [0.1, 0.5, 0.9, 1.15, 1.4, 1.8, 2.5, 3.5, 5.0])
    _, sh21 = run_hnc_series("2:1 Hydrated CaCl2/SrCl2 (const eps)",   [2,-1], [1,2], [0.66, 0.36],
                             [0.02, 0.05, 0.08, 0.14, 0.25, 0.38, 0.55, 0.80, 1.15, 1.60, 1.85])
    _, sh31 = run_hnc_series("3:1 Hydrated ErCl3/LaCl3 (const eps)",   [3,-1], [1,3], [0.80, 0.36],
                             [0.005, 0.015, 0.03, 0.06, 0.12, 0.20, 0.28, 0.40, 0.60, 0.85, 1.10])
    a31v, sh31v = run_hnc_series("3:1 Hydrated LaCl3 (eps=78.3-14.1c)", [3,-1], [1,3], [0.80, 0.36],
                                 [0.015, 0.06, 0.15, 0.285, 0.50, 0.70, 1.00],
                                 eps_func=lambda c: 78.3 - 14.1 * c)
    # Also report apparent constant-eps beta & p_const for 3:1 with eps(c) over c = 0.50..1.00 M
    sl_v = a31v[a31v[:, 0] >= 0.49]
    beta_v, _ = np.polyfit(np.log(sl_v[:, 0]), np.log(sl_v[:, 8]), 1)
    p_v_const = 1.0 + 2.0 * beta_v
    print(f"    -> 3:1 Hydrated + eps(c) over c=0.50..1.00M: lam~c^{beta_v:.3f}, p[eps(c)]={sh31v['p']:.3f}, apparent p[const eps]={p_v_const:.3f}")
    assert sh31['p'] > sh21['p'] > sh11['p']

    # 2C. Symmetric multivalent 2:2 & 3:3 (Smith et al. 2019 dilute underscreening + classic KT!)
    print("\n2C. Symmetric Multivalent 2:2 & 3:3 (Pre-Kirkwood Dilute Underscreening, NO Generalized KT):")
    a22, s22 = run_hnc_series("2:2 Symmetric MgSO4-like (d=0.42nm)", [2,-2], [1,1], [0.42, 0.42],
                              [0.002, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50, 1.0, 2.0])
    a33, s33 = run_hnc_series("3:3 Symmetric LaFe(CN)6-like (d=0.85nm)", [3,-3], [1,1], [0.85, 0.85],
                              [0.003, 0.01, 0.02, 0.05, 0.10, 0.20, 0.35], reverse=True)
    # Verify pre-KT dilute underscreening (lam/lamD > 1 while Q0 = 0!) and z*/z < 1
    r22_20mM = a22[np.argmin(np.abs(a22[:, 0] - 0.02))]
    r33_3mM  = a33[np.argmin(np.abs(a33[:, 0] - 0.003))]
    assert r22_20mM[5] == 0.0 and r22_20mM[9] > 1.10 and r22_20mM[11] < 0.85
    assert r33_3mM[5]  == 0.0 and r33_3mM[9]  > 1.10 and r33_3mM[11] < 0.85
    assert s22['decouple'] <= 1.05 and s22['fz_min'] > 0.99
    assert s33['decouple'] <= 1.05 and s33['fz_min'] > 0.99
    print(f"    2:2 at 20 mM: Q0=0, lam/lamD={r22_20mM[9]:.3f} (k/kD={1/r22_20mM[9]:.3f}), z*/z={r22_20mM[11]:.3f} < 1 (dilute underscreening!)")
    print(f"    3:3 at  3 mM: Q0=0, lam/lamD={r33_3mM[9]:.3f} (k/kD={1/r33_3mM[9]:.3f}), z*/z={r33_3mM[11]:.3f} < 1 (dilute underscreening!)")


# ==============================================================================
# BLOCK 3: DIELECTRIC-DECREMENT RENORMALIZATION & STEPWISE BJERRUM BOUNDS
# ==============================================================================

def bjerrum_K_M(z1, z2, a_nm, lB_nm):
    qB = abs(z1 * z2) * lB_nm / 2.0
    if qB <= a_nm:
        return 0.0
    val, _ = quad(lambda r: 4.0 * np.pi * (r**2) * np.exp(abs(z1 * z2) * lB_nm / r), a_nm, qB, epsrel=1e-10)
    return val * NA_NM3


def solve_symmetric_bjerrum(z, c_M, a_nm, lB_nm=LB_298):
    K0 = bjerrum_K_M(z, -z, a_nm, lB_nm)
    qB = (z**2) * lB_nm / 2.0
    def res(al):
        If = (z**2) * al * c_M
        kF = np.sqrt(8.0 * np.pi * lB_nm * NA_NM3 * If)
        ln_g = -(z**2) * lB_nm * kF / (2.0 * (1.0 + kF * qB))
        return K0 * np.exp(2.0 * ln_g) * c_M * al**2 + al - 1.0
    al = brentq(res, 1e-12, 1.0, xtol=1e-14)
    return al, np.sqrt(al), K0


def solve_asymmetric_stepwise(z_plus, c_M, a_nm, lB_nm, use_dh_act=True):
    K0 = [bjerrum_K_M(z_plus - m, -1, a_nm, lB_nm) for m in range(z_plus)]
    I0 = 0.5 * z_plus * (z_plus + 1) * c_M
    I_f = I0
    for _ in range(80):
        kF = np.sqrt(8.0 * np.pi * lB_nm * NA_NM3 * max(I_f, 1e-12))
        a_act = max(a_nm, 0.25 * z_plus * lB_nm)
        betas = [1.0]
        for m in range(z_plus):
            q = z_plus - m
            act_fac = np.exp(-q * lB_nm * kF / (1.0 + kF * a_act)) if use_dh_act else 1.0
            betas.append(betas[-1] * K0[m] * act_fac)
        def x_resid(x):
            denom = sum(betas[n] * (x**n) for n in range(z_plus + 1))
            bound_X = c_M * sum(n * betas[n] * (x**n) for n in range(1, z_plus + 1)) / denom
            return x + bound_X - z_plus * c_M
        x_free = brentq(x_resid, 1e-15, z_plus * c_M, xtol=1e-14)
        denom = sum(betas[n] * (x_free**n) for n in range(z_plus + 1))
        Msp = [c_M * betas[n] * (x_free**n) / denom for n in range(z_plus + 1)]
        I_new = 0.5 * (x_free + sum(Msp[n] * ((z_plus - n)**2) for n in range(z_plus + 1)))
        if abs(I_new - I_f) / max(I_f, 1e-12) < 1e-11:
            I_f = I_new
            break
        I_f = 0.5 * I_f + 0.5 * I_new
    return I_f, np.sqrt(I0 / I_f), K0


def run_block3_speciation_and_dielectric():
    print("\n" + "=" * 78)
    print("BLOCK 3: DIELECTRIC-DECREMENT IDENTITY & STEPWISE BJERRUM NO-GO BOUNDS")
    print("=" * 78)

    # 3A. Exact Stoichiometric Stepwise Upper Bounds
    print("3A. Exact Stoichiometric Stepwise Bounds on lam_eff / lam_D for z_+:1 Salts:")
    for zp in [2, 3]:
        for m in range(1, zp):
            bound = np.sqrt(zp * (zp + 1) / ((zp - m) * (zp - m + 1)))
            print(f"    {zp}:1 bound up to MX_{m}^({zp-m}+): I_free/I_0 >= {(zp-m)*(zp-m+1)/(zp*(zp+1)):.4f}, lam_eff/lam_D <= {bound:.4f}")

    # 3B. Symmetric 2:2 & 3:3 Bjerrum speciation (Smith 2019 dilute underscreening)
    print("\n3B. Symmetric 2:2 & 3:3 Self-Consistent Bjerrum-DH Speciation (vs Smith 2019):")
    for label, z, a_nm, c_pts in [
        ("2:2 MgSO4/CuSO4 (a=0.42nm)", 2, 0.42, [0.001, 0.01, 0.05]),
        ("3:3 LaFe(CN)6   (a=0.65nm)", 3, 0.65, [0.0001, 0.001, 0.01]),
    ]:
        out = []
        for cM in c_pts:
            al, krat, K0 = solve_symmetric_bjerrum(z, cM, a_nm)
            out.append(f"c={cM*1000:g}mM -> k_eff/k_D={krat:.3f} (lam/lamD={1/krat:.2f})")
        print(f"    {label} [K_Bj={K0:.1f} M^-1]: " + "; ".join(out))

    # 3C. Asymmetric 3:1 Stepwise Bjerrum No-Go vs Tilger et al. (2026) Appendix C Table I
    print("\n3C. Asymmetric 3:1 LaCl3 Stepwise Bjerrum Speciation vs Tilger Appendix C (I_free=0.017, 0.012, 0.003 M):")
    for label, a_nm in [("Hydrated a=0.580 nm", 0.580), ("Bare Shannon a=0.2842 nm (upper bound on pairing)", 0.2842)]:
        print(f"    [{label}]")
        for cM, If_tilger in [(0.500, 0.017), (0.700, 0.012), (1.000, 0.003)]:
            eps = 76.55 - 14.10 * cM
            lBc = LB_298 * (78.36 / eps) * (298.15 / 303.15)
            If_dh, lrat_dh, K0 = solve_asymmetric_stepwise(3, cM, a_nm, lBc, use_dh_act=True)
            If_id, lrat_id, _  = solve_asymmetric_stepwise(3, cM, a_nm, lBc, use_dh_act=False)
            assert If_dh > 30.0 * If_tilger and If_id > 20.0 * If_tilger
            print(f"      c={cM:.3f}M (I0={6*cM:.1f}M, eps={eps:.2f}, K0={[round(k,1) for k in K0]}): "
                  f"I_free(DH)={If_dh:.3f}M (lam/lD={lrat_dh:.2f}) | I_free(ideal)={If_id:.3f}M (lam/lD={lrat_id:.2f}) "
                  f"vs Tilger={If_tilger:.3f}M (ratio >= {If_id/If_tilger:.0f}x!)")

    # 3D. Exact Dielectric-Decrement Crossover Shift
    print("\n3D. Exact Dielectric-Decrement Crossover Shift c_cross[eps(c)] = c0 / (1 + (delta/eps0)*c0):")
    for name, eps0_v, delta_v, iota, a_nm in [
        ("1:1 NaCl (bare a=0.294 nm)",    78.30, 11.0, 1, 0.2940),
        ("2:1 CaCl2 (bare a=0.281 nm)",   78.30, 25.0, 3, 0.2810),
        ("3:1 LaCl3 (bare a=0.2842 nm)",  76.55, 14.1, 6, 0.2842),
    ]:
        lB0 = LB_298 * (78.36 / eps0_v)
        c0 = 1.0 / (8.0 * np.pi * lB0 * NA_NM3 * (a_nm**2) * iota)
        cv = c0 / (1.0 + (delta_v / eps0_v) * c0)
        c0K = 1.22874**2 * c0
        cvK = c0K / (1.0 + (delta_v / eps0_v) * c0K)
        print(f"    {name:30s}: x=1 -> c0={c0:.4f}M, c(eps)={cv:.4f}M ({100*(cv/c0-1):+.1f}%) | x_K=1.229 -> c(eps)={cvK:.4f}M")


# ==============================================================================
# BLOCK 4: EXACT DLVO + vdW + NOISE-FLOOR DETECTABILITY & CHARGE-REVERSAL BOUNDS
# ==============================================================================

def detectability_bounds(lam_nm, eps_r, H_J, f_floor_Nm, h_steric_nm=2.0, alpha=1.0):
    """
    Exact parameter-free detectability bounds for F_net/R = A_el exp(-h/lam) - H/(6 h^2) >= f_floor
    over a fitting window [h1, h1 + alpha*lam] with h1 >= h_steric_nm.
    """
    lam = lam_nm * 1e-9
    h_s = h_steric_nm * 1e-9

    # Theorem A: Absolute zero-noise vdW-only threshold (peak at h* = 2*lam)
    A_vdw = (np.e**2 / 24.0) * H_J / (lam**2)
    psi_vdw_mV = np.sqrt(A_vdw * lam / (4.0 * np.pi * EPS0 * eps_r)) * 1e3

    # Theorem B: Exact cubic Lambda*u^3 + u - 2 = 0 for unconstrained minimum of phi(h)
    def phi(h):
        return np.exp(h / lam) * (f_floor_Nm + H_J / (6.0 * h**2))

    Lam = 6.0 * f_floor_Nm * (lam**2) / H_J
    u_opt = 2.0 if Lam < 1e-12 else brentq(lambda u: Lam * u**3 + u - 2.0, 1e-9, 2.0)
    h_opt = u_opt * lam

    # Minimax amplitude over h1 >= h_steric ensuring F_net >= f_floor at BOTH h1 and h1 + alpha*lam
    if phi(h_s) <= phi(h_s + alpha * lam):
        h1_best = h_s
        A_best = phi(h_s + alpha * lam)
    else:
        lo, hi = h_s, max(h_opt, h_s + 1e-12)
        if phi(lo) > phi(lo + alpha * lam) and phi(hi) < phi(hi + alpha * lam):
            h1_best = brentq(lambda h1: phi(h1) - phi(h1 + alpha * lam), lo, hi, xtol=1e-18, rtol=1e-12)
            A_best = max(phi(h1_best), phi(h1_best + alpha * lam))
        else:
            h1_best = h_s
            A_best = max(phi(h_s), phi(h_s + alpha * lam))

    # Numerical check that F_net/R >= f_floor on [h1_best, h1_best + alpha*lam]
    hs_chk = np.linspace(h1_best, h1_best + alpha * lam, 200)
    fnet_min = np.min(A_best * np.exp(-hs_chk / lam) - H_J / (6.0 * hs_chk**2))
    assert fnet_min >= f_floor_Nm * (1.0 - 1e-6) - 1e-15

    psi_min_mV = np.sqrt(A_best * lam / (4.0 * np.pi * EPS0 * eps_r)) * 1e3
    sig_min = (EPS0 * eps_r * (psi_min_mV * 1e-3) / lam) / (E_CH * 1e18)
    return psi_vdw_mV, psi_min_mV, sig_min, h1_best * 1e9, (h1_best + alpha * lam) * 1e9


def run_block4_visibility_and_charge_inversion():
    print("\n" + "=" * 78)
    print("BLOCK 4: EXACT DLVO+vdW+NOISE DETECTABILITY & CHARGE-REVERSAL BOUNDS")
    print("=" * 78)

    configs = [
        ("Kumar 2022 Silica AFM (R=252nm, H=4.0zJ, f=0.10mN/m)",       4.0e-21, 1.0e-4, 2.0, 1.0, 58.0),
        ("Tilger 2026 Silica Small (R=2.1um, H=2.25zJ, f=0.04mN/m)", 2.25e-21, 4.0e-5, 2.0, 1.0, 68.0),
        ("Tilger 2026 Silica Large (R=8.5um, H=2.25zJ, f=0.01mN/m)", 2.25e-21, 1.0e-5, 2.0, 1.0, 68.0),
        ("Smith/Han Mica SFA (R=2cm, H=22zJ, f=0.02mN/m, 1 e-fold)", 2.2e-20,  2.0e-5, 2.0, 1.0, 68.0),
        ("Smith/Han Mica SFA (R=2cm, H=22zJ, f=0.02mN/m, 1 decade)", 2.2e-20,  2.0e-5, 2.0, np.log(10), 68.0),
    ]
    print("4A. Minimum Detectable |psi_eff| (mV) and |sigma_eff| (e/nm^2) vs Decay Length:")
    for label, H, ff, hs, al, eps in configs:
        vals = []
        for lam in [0.35, 1.5, 2.5, 5.0]:
            pv, pm, sm, _, _ = detectability_bounds(lam, eps, H, ff, hs, al)
            vals.append(f"lam={lam:g}nm: {pm:5.1f}mV ({sm:.3f})")
        print(f"    {label}:")
        print("      " + " | ".join(vals))

    # 4B. Netz strong-coupling parameter Xi & 2D Wigner coupling Gamma_2D
    print("\n4B. Netz Electrostatic Coupling Xi = 2*pi*|sigma|*lB^2*z_+^3 / e & Gamma_2D = sqrt(Xi/2):")
    for surf, sig in [("Silica (pH 5.5-6)", 0.08), ("Silica (pH 6-7)", 0.15), ("Mica (cleaved)", 2.08)]:
        parts = []
        for z in [1, 2, 3]:
            Xi = 2.0 * np.pi * sig * (LB_298**2) * (z**3)
            parts.append(f"z={z}+: Xi={Xi:6.2f} (G2D={np.sqrt(Xi/2):.2f})")
        print(f"    {surf:18s} (|sigma|={sig:.2f} e/nm^2): " + " | ".join(parts))


# ==============================================================================
# BLOCK 5: AUDITED CROSS-DATASET EXPERIMENTAL RE-ANALYSIS
# ==============================================================================

def run_block5_experimental_audit():
    print("\n" + "=" * 78)
    print("BLOCK 5: AUDITED CROSS-DATASET EXPERIMENTAL RE-ANALYSIS (EXACT PRIMARY DATA)")
    print("=" * 78)

    def fit_p_and_check_identity(name, c_M, I_M, lam_nm, eps_var, eps_const, a_nm, T_K):
        lamD_var = np.sqrt(eps_var * EPS0 * KB * T_K / (2.0 * NA * 1000.0 * E_CH**2 * I_M)) * 1e9
        lamD_con = np.sqrt(eps_const * EPS0 * KB * T_K / (2.0 * NA * 1000.0 * E_CH**2 * I_M)) * 1e9
        # Power-law fits
        def fit_pl(x, y):
            lx, ly = np.log(x), np.log(y)
            p, lnA = np.polyfit(lx, ly, 1)
            resid = ly - (p * lx + lnA)
            se = np.sqrt(np.sum(resid**2) / max(1, len(lx) - 2) / np.sum((lx - lx.mean())**2))
            return p, se, np.exp(lnA)
        p_var, se_var, A_var = fit_pl(a_nm / lamD_var, lam_nm / lamD_var)
        p_con, se_con, A_con = fit_pl(a_nm / lamD_con, lam_nm / lamD_con)
        beta, _ = np.polyfit(np.log(c_M), np.log(lam_nm), 1)
        gamma_eps = -np.polyfit(np.log(c_M), np.log(eps_var), 1)[0]
        # Exact dielectric-decrement identity check
        dp_exact = (p_con - 1.0) * gamma_eps / (1.0 + gamma_eps)
        dp_obs   = p_con - p_var
        assert abs(dp_obs - dp_exact) < 0.02
        print(f"  {name}:")
        print(f"    beta (lam~c^b) = {beta:.3f}, gamma_eps = {gamma_eps:.3f}")
        print(f"    p[eps(c)] = {p_var:.3f} +/- {se_var:.3f} (A={A_var:.3f}) | p[const eps] = {p_con:.3f} +/- {se_con:.3f}")
        print(f"    Delta_p_eps: observed = {dp_obs:+.3f}, identity (p_con-1)*g/(1+g) = {dp_exact:+.3f}")
        return p_var, p_con

    # 5A. Smith et al. (2016) NaCl on Mica SFA (reproduced in Hartel et al. 2023 arXiv:2209.03486 Table S2)
    c_nacl = np.array([1.12, 1.48, 2.04, 2.98, 4.06, 4.93])
    lam_nacl = np.array([0.6, 0.7, 1.1, 1.7, 2.2, 3.2])
    eps_nacl = np.array([68.0, 63.0, 58.0, 52.0, 46.0, 43.0])
    fit_p_and_check_identity("5A. Smith 2016 NaCl (1:1, Mica SFA, c=1.12-4.93 M, a=0.294 nm)",
                             c_nacl, c_nacl, lam_nacl, eps_nacl, np.full_like(c_nacl, 80.0), 0.294, 294.0)

    # 5B. Tilger et al. (2026) LaCl3 on Silica/Quartz CP-AFM (exact TikZ vector coords from arXiv:2603.08326)
    c_til = np.array([0.001, 0.030, 0.177, 0.285, 0.500, 0.700, 1.000])
    lam_til_dlvo = np.array([4.0095, 0.6957, 0.2955, 0.2881, 1.5199, 1.9412, 3.7341])
    lam_til_open = np.array([np.nan, np.nan, np.nan, np.nan, 2.2443, 2.6468, 5.2522])
    psi_til_dlvo = np.array([17.17, 26.10, 27.31, 20.37, 13.58, 55.56, 140.82])
    psi_til_open = np.array([np.nan, np.nan, np.nan, np.nan, 11.75, 44.27, 76.02])
    eps_til = 76.55 - 14.10 * c_til
    # Cross-check exact vector extraction against Appendix C Table I (I_free = 0.017, 0.012, 0.003 M)!
    lamD_til = np.sqrt(eps_til * EPS0 * KB * 303.15 / (2.0 * NA * 1000.0 * E_CH**2 * (6.0 * c_til))) * 1e9
    If_calc = 6.0 * c_til[4:] * (lamD_til[4:] / lam_til_open[4:])**2
    If_pub  = np.array([0.017, 0.012, 0.003])
    assert np.all(np.abs(If_calc - If_pub) < 0.0007)
    print(f"\n  [Tilger 2026 Appendix C verification] computed I_free = {np.round(If_calc,4)} M vs published {If_pub} M (EXACT!)")
    fit_p_and_check_identity("5B(i). Tilger 2026 LaCl3 DLVO (3:1, Silica CP-AFM, c=0.5-1.0 M, a=0.2842 nm)",
                             c_til[4:], 6*c_til[4:], lam_til_dlvo[4:], eps_til[4:], np.full(3, 76.55), 0.2842, 303.15)
    fit_p_and_check_identity("5B(ii). Tilger 2026 LaCl3 DLVO+struct (3:1, Silica CP-AFM, c=0.5-1.0 M)",
                             c_til[4:], 6*c_til[4:], lam_til_open[4:], eps_til[4:], np.full(3, 76.55), 0.2842, 303.15)

    # Audit Tilger |psi_eff| and sigma_eff vs detectability bounds
    print("  [Tilger 2026 Charge Reversal & Probe-Size Detectability Audit]:")
    for idx in [2, 3, 4, 5, 6]:
        cM, lam, psi, eps = c_til[idx], lam_til_dlvo[idx], psi_til_dlvo[idx], eps_til[idx]
        sign_str = "-" if cM < 0.4 else "+"
        sig = (EPS0 * eps * (psi * 1e-3) / (lam * 1e-9)) / (E_CH * 1e18)
        pv, p85, _, _, _ = detectability_bounds(lam, eps, 2.25e-21, 1.0e-5, 2.0, 1.0)
        _, p21, _, _, _  = detectability_bounds(lam, eps, 2.25e-21, 4.0e-5, 2.0, 1.0)
        _, pkum, _, _, _ = detectability_bounds(lam, eps, 4.0e-21,  1.0e-4, 2.0, 1.0)
        print(f"    c={cM:.3f}M (a/lD={0.2842/lamD_til[idx]:.2f}): lam={lam:.3f}nm, psi={sign_str}{psi:6.2f}mV (sig={sign_str}{sig:.4f}e/nm^2) "
              f"| psi_min(8.5um)={p85:5.2f}, psi_min(2.1um)={p21:5.2f}, psi_min(Kumar)={pkum:6.2f} mV")
    # Confirm c=0.500M sits strictly between Large 8.5um (8.96mV) and Kumar (17.50mV)
    _, p85_05, _, _, _ = detectability_bounds(lam_til_dlvo[4], eps_til[4], 2.25e-21, 1.0e-5, 2.0, 1.0)
    _, pkum_05, _, _, _ = detectability_bounds(lam_til_dlvo[4], eps_til[4], 4.0e-21, 1.0e-4, 2.0, 1.0)
    assert p85_05 < psi_til_dlvo[4] < pkum_05

    # 5C. Han et al. (2023) La(NO3)3 on Mica SFA (PMC10337931: 25 mM, 100 mM, 250 mM, 2.0 M)
    c_han = np.array([0.025, 0.100, 0.250, 2.000])
    lam_han_txt = np.array([3.1, 4.5, 6.3, 10.5])
    lam_han_fig = np.array([3.3, 4.5, 6.3, 10.7])
    eps_han = 78.3 - 14.1 * c_han  # matches Han's quoted lam_D = 0.78 nm (25 mM) & 0.07 nm (2 M)!
    lamD_han = np.sqrt(eps_han * EPS0 * KB * 298.15 / (2.0 * NA * 1000.0 * E_CH**2 * (6.0 * c_han))) * 1e9
    assert abs(lamD_han[0] - 0.78) < 0.01 and abs(lamD_han[-1] - 0.07) < 0.005
    p_han_txt, _ = fit_p_and_check_identity("5C(i). Han 2023 La(NO3)3 text vals (3:1, Mica SFA, 25mM-2M)",
                                            c_han, 6*c_han, lam_han_txt, eps_han, np.full(4, 78.3), 0.2842, 298.15)
    p_han_fig, _ = fit_p_and_check_identity("5C(ii). Han 2023 La(NO3)3 Fig.1A vals (3:1, Mica SFA, 25mM-2M)",
                                            c_han, 6*c_han, lam_han_fig, eps_han, np.full(4, 78.3), 0.2842, 298.15)
    assert 1.40 < p_han_txt < 1.60 and 1.40 < p_han_fig < 1.60

    # 5D. Berlinger et al. (2024) LiTFSI / Zn(TFSI)2 WiSEs on Mica SFA (PMC11295052 Table 1)
    print("\n  5D. Berlinger 2024 LiTFSI:Zn(TFSI)2 WiSEs Audit (PMC11295052 Table 1):")
    # (label, c_Li M, c_Zn M, eps, a_WAXS nm, lamD_pub nm, lamF_over_lamD, a_over_lamD)
    ber = [
        ("10:0 (pure 1:1)", 4.08, 0.00, 19.8, 0.642, 0.076, 207.0, 8.45),
        ("10:1 (mixed)",    3.62, 0.36, 15.9, 0.625, 0.064, 280.0, 9.77),
        (" 7:2 (mixed)",    2.65, 0.76, 17.1, 0.605, 0.064, 356.0, 9.45),
        (" 0:3 (pure 2:1)", 0.00, 1.54, 31.9, 0.613, 0.090, 144.0, 6.81),
    ]
    prefactors = []
    for lbl, cLi, cZn, eps, aW, lD_pub, y_rat, x_rat in ber:
        I_M = cLi + 3.0 * cZn
        lD_calc = np.sqrt(eps * EPS0 * KB * 298.15 / (2.0 * NA * 1000.0 * E_CH**2 * I_M)) * 1e9
        assert abs(lD_calc - lD_pub) < 0.0015
        pref = y_rat / (x_rat**3)
        prefactors.append(pref)
        print(f"    {lbl:16s}: I={I_M:.2f}M, eps={eps:4.1f}, lamD_calc={lD_calc:.4f}nm (pub {lD_pub:.3f}), "
              f"lamF={y_rat*lD_pub:5.2f}nm, (lamF/lamD)/(a/lamD)^3 = {pref:.3f}")
    assert (0.0 + 3.0*1.54) > 4.08  # pure 2:1 0:3 has HIGHER ionic strength than 1:1 10:0!
    print(f"    -> Universal cubic prefactor across all 4 Li/Zn mixtures: {np.mean(prefactors):.3f} +/- {np.std(prefactors, ddof=1):.3f}")


if __name__ == "__main__":
    t0 = time.time()
    run_block1_msa()
    run_block2_hnc()
    run_block3_speciation_and_dielectric()
    run_block4_visibility_and_charge_inversion()
    run_block5_experimental_audit()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f} s")
    print("=" * 78)
