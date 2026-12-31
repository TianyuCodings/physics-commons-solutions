#!/usr/bin/env python3
"""
Verification script for PC-000441 (Origin of the normal-state pseudogap in underdoped hole-doped cuprates).

Reproduces and verifies all analytical theorems and numerical calculations in SOLUTION.md:
  Part I  (Normal-state T > T_c): Exact residue-reduced two-loop thermal antiferromagnetic
          self-energy analysis of Kokkinis & Chubukov (Nat. Commun. 17, 1075, 2026) across
          published cuprate band parameterisations (NCCO, Norman Bi-2212, UD Bi-2212, Mascot
          Bi-2201) and t-t'-t'' contrast models (including pure t-t' with t'/t = -0.15 where
          phi_0 >= 0.81445 pi retains a two-loop dip at lambda_th = 0.85):
            - Exact t-t'-t'' crossing-angle identity tan((pi - phi_0)/2) = 2 |(t' - 2t'')/t| cos(k_h).
            - Exact closed-form orthogonal hot-spot theorem at phi_0 = pi/2 (-S2B/S2A = 1/3).
            - Exact magic cancellation angle phi_0* = 0.86396 pi and two-loop truncation
              dip-loss boundary phi_0_crit = 0.75353 pi (|(t' - 2t'')/t| cos(k_h) > 0.2039).
            - Non-perturbative O(1) two-loop ratios and causality ceiling lambda_max below phi_0_crit.
            - Exact analytical truncation-vs-all-orders theorem in Kokkinis & Chubukov's
              Appendix C broadened delta-function model (proving that the missing two-loop dip
              is a property of the two-loop truncation even when exact all-orders vertex
              resummation restores the pseudogap dip).
            - Thermal pair-breaking residual J_{k_h} (Kokkinis & Chubukov Eq. 7) at short xi.
  Part II (Superconducting-state T << T_c): Exact all-orders-in-tau Nambu-Keldysh / Anantram-Datta
          local STM shot-noise classification and Pauli-vs-Andreev analysis extending Niu et al.
          (Science 394, 682, 2026) on the Norman (1995) Bi-2212 and Mascot (2022) Bi-2201 bands:
            - Exact shot-noise kernel identity B(1-B)+A(1-A)+2AB == T_N + 4A - (T_N + 2A)^2,
              exact single-channel T=0 all-orders-in-tau Pauli reconstruction identity, and
              exact gap-edge coherence-peak competition bound 2*R_A / T_N^2 -> (Delta_k / E_k)^2.
            - Theorem 1: Exact Schur-complement Class I (axial CDW, (pi,pi) SDW, dDW) + uniform
              d-SC Andreev resonance pinning at E_* = E_k [1 - O(tau^2)] and (Delta/E_k)^2
              amplitude scaling, showing unit-slope E_pair vs Delta_PG in both full dq_ex/dV
              and model dq_2e/dV even for uniform Delta_SC = 25 meV.
            - Theorem 2: Exact three-way differential decomposition of measurable dq_ex/dV across
              Dynes broadening Gamma; model-level Andreev-sector quantities q_2e = 1 + I_A/I and
              P(V) = dI_A/dV vs directly measurable P_meas(V) = d[(q_ex - 1)*I]/dV < 0 and exact
              multi-channel d-wave obstruction to model-independent extraction of I_A.
            - Theorem 3: Exact Nambu charge-conjugation identity R_A(-E) == R_A(+E), model-level
              Andreev-sector bias law (q_2e(+V)-1)*I(+V) == (q_2e(-V)-1)*|I(-V)|, full measurable
              Anantram-Datta noise q(V) = S(V)/|I(V)| (and high-bias calibrated q_cal) showing
              O(tau^2) Pauli masking across all five 2D-BZ models (invariant as tau -> 0), failure
              of single-channel Pauli subtraction in multi-channel 2D-BZ models, and the exact
              measurable bias-difference corollary cancelling I_A identically.

Dependencies: Python 3 stdlib + numpy + scipy only. Zero network or file I/O.
"""

import time
import numpy as np
from scipy import integrate, optimize

t0_start = time.perf_counter()

# ==============================================================================
# SHARED TIGHT-BINDING DISPERSIONS (PUBLISHED PARAMETERS & t-t'-t'' CONTRASTS)
# ==============================================================================
def ncco_eps(kx, ky):
    """Electron-doped NCCO (Kokkinis & Chubukov, Nat. Commun. 17, 1075, 2026, arXiv:2505.11727):
       t = 0.39 eV, t' = -0.09 eV, mu = -0.08 eV."""
    t, tp, mu = 0.39, -0.09, -0.08
    return -2.0 * t * (np.cos(kx) + np.cos(ky)) - 4.0 * tp * np.cos(kx) * np.cos(ky) - mu

def norman_eps_ev(kx, ky):
    """Hole-doped Bi-2212 (Norman et al., PRB 52, 615, 1995; used in Niu et al. Science 2026) in eV."""
    c1 = 0.5 * (np.cos(kx) + np.cos(ky))
    c2 = np.cos(kx) * np.cos(ky)
    c3 = 0.5 * (np.cos(2.0 * kx) + np.cos(2.0 * ky))
    c4 = 0.5 * (np.cos(2.0 * kx) * np.cos(ky) + np.cos(kx) * np.cos(2.0 * ky))
    c5 = np.cos(2.0 * kx) * np.cos(2.0 * ky)
    return 0.1305 - 0.5951 * c1 + 0.1636 * c2 - 0.0519 * c3 - 0.1117 * c4 + 0.0510 * c5

def norman_grad_ev(kx, ky):
    sx, sy = np.sin(kx), np.sin(ky)
    cx, cy = np.cos(kx), np.cos(ky)
    s2x, s2y = np.sin(2.0 * kx), np.sin(2.0 * ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    dkx = (0.5951 * 0.5 * sx - 0.1636 * sx * cy + 0.0519 * s2x
           + 0.1117 * (s2x * cy + 0.5 * sx * c2y) - 0.0510 * 2.0 * s2x * c2y)
    dky = (0.5951 * 0.5 * sy - 0.1636 * cx * sy + 0.0519 * s2y
           + 0.1117 * (0.5 * c2x * sy + cx * s2y) - 0.0510 * 2.0 * c2x * s2y)
    return dkx, dky

def mascot_bi2201_ec_ev(kx, ky):
    """Hole-doped Bi-2201 physical layer (Mascot et al., PRB 105, 075146, 2022, arXiv:2111.13703) in eV."""
    return (-2.0 * 0.22 * (np.cos(kx) + np.cos(ky))
            - 4.0 * (-0.034) * np.cos(kx) * np.cos(ky)
            - 2.0 * 0.036 * (np.cos(2.0 * kx) + np.cos(2.0 * ky))
            - 4.0 * (-0.007) * (np.cos(2.0 * kx) * np.cos(ky) + np.cos(kx) * np.cos(2.0 * ky))
            - (-0.24))

def mascot_bi2201_ef_ev(kx, ky):
    """Hole-doped Bi-2201 ancilla f_1 layer (Mascot et al., PRB 105, 075146, 2022) in eV."""
    return (+2.0 * 0.10 * (np.cos(kx) + np.cos(ky))
            + 4.0 * (-0.03) * np.cos(kx) * np.cos(ky)
            + 2.0 * (-0.01) * (np.cos(2.0 * kx) + np.cos(2.0 * ky))
            - 0.009)

def ttt_eps(kx, ky, t, tp, tpp, mu):
    """Generic single-band t-t'-t'' square-lattice dispersion."""
    return (-2.0 * t * (np.cos(kx) + np.cos(ky))
            - 4.0 * tp * np.cos(kx) * np.cos(ky)
            - 2.0 * tpp * (np.cos(2.0 * kx) + np.cos(2.0 * ky))
            - mu)

def find_mu_for_filling(t, tp, tpp, n_target, Nk=240):
    kg = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(kg, kg)
    e0 = ttt_eps(KX, KY, t, tp, tpp, 0.0)
    return optimize.brentq(lambda mu: 2.0 * np.mean(e0 < mu) - n_target, -6.0 * t, 6.0 * t)

# ==============================================================================
# PART I: TWO-LOOP TRUNCATION ANALYSIS OF THERMAL AF PRECURSOR THEORY
# ==============================================================================
print("=" * 80)
print("PART I: TWO-LOOP TRUNCATION ANALYSIS OF THERMAL AF PRECURSORS")
print("=" * 80)

def analyze_hotspot(name, eps_fn):
    f_hs = lambda kx: eps_fn(kx, np.pi - kx)
    xs = np.linspace(0.005, 0.5 * np.pi - 0.005, 300)
    vals = [f_hs(x) for x in xs]
    root = None
    for i in range(len(xs) - 1):
        if vals[i] * vals[i + 1] <= 0.0:
            root = optimize.brentq(f_hs, xs[i], xs[i + 1])
            break
    assert root is not None, f"No hot spot found for {name}"
    kx_h, ky_h = root, np.pi - root
    h = 1e-6
    vx = (eps_fn(kx_h + h, ky_h) - eps_fn(kx_h - h, ky_h)) / (2.0 * h)
    vy = (eps_fn(kx_h, ky_h + h) - eps_fn(kx_h, ky_h - h)) / (2.0 * h)
    vF = np.hypot(vx, vy)
    vx_q = (eps_fn(kx_h + np.pi + h, ky_h + np.pi) - eps_fn(kx_h + np.pi - h, ky_h + np.pi)) / (2.0 * h)
    vy_q = (eps_fn(kx_h + np.pi, ky_h + np.pi + h) - eps_fn(kx_h + np.pi, ky_h + np.pi - h)) / (2.0 * h)
    cos_phi0 = (vx * vx_q + vy * vy_q) / (vF * np.hypot(vx_q, vy_q))
    phi0 = np.arccos(np.clip(cos_phi0, -1.0, 1.0))
    kg = np.linspace(-np.pi, np.pi, 400, endpoint=False)
    KX, KY = np.meshgrid(kg, kg)
    n_el = 2.0 * np.mean(eps_fn(KX, KY) < 0.0)
    print(f"  {name:36s} | n={n_el:.3f} | k_h=({kx_h/np.pi:.4f},{ky_h/np.pi:.4f})pi | v_F={vF:.4f} | phi_0={phi0/np.pi:.4f}pi ({np.rad2deg(phi0):6.2f} deg)")
    return kx_h, ky_h, vF, phi0, (vx_q / np.hypot(vx_q, vy_q), vy_q / np.hypot(vx_q, vy_q))

print("\n[1.1] Hot-spot Fermi velocities & crossing angles phi_0 (published + t-t'-t'' contrasts):")
hs_ncco = analyze_hotspot("NCCO (e-doped, KC 2026)", ncco_eps)

# Pure t-t' contrasts (t = 1, t'' = 0)
mu_tp15 = find_mu_for_filling(1.0, -0.15, 0.0, 0.90)
hs_tp15 = analyze_hotspot("t-t' (t'/t=-0.15, t''=0, n=0.90)", lambda kx, ky: ttt_eps(kx, ky, 1.0, -0.15, 0.0, mu_tp15))
mu_tp17 = find_mu_for_filling(1.0, -0.17, 0.0, 0.88)
hs_tp17 = analyze_hotspot("t-t' (t'/t=-0.17, t''=0, n=0.88)", lambda kx, ky: ttt_eps(kx, ky, 1.0, -0.17, 0.0, mu_tp17))
mu_tp25 = find_mu_for_filling(1.0, -0.25, 0.0, 0.85)
hs_tp25 = analyze_hotspot("t-t' (t'/t=-0.25, t''=0, n=0.85)", lambda kx, ky: ttt_eps(kx, ky, 1.0, -0.25, 0.0, mu_tp25))

# Yoshida et al. (PRB 2006, cond-mat/0510608) LSCO-like t-t'-t'' relation (t=0.25 eV, t'/t=-0.15, t''=-t'/2=+0.075t)
mu_lsco_y = find_mu_for_filling(0.25, -0.25 * 0.15, +0.25 * 0.075, 0.85)
hs_lsco_y = analyze_hotspot("LSCO t-t'-t'' (tp=-0.15t, t''=-tp/2)", lambda kx, ky: ttt_eps(kx, ky, 0.25, -0.25 * 0.15, 0.25 * 0.075, mu_lsco_y))

# Computed published Bi-2212 (two variants) and Bi-2201 parameterisations
hs_bi2212_ud = analyze_hotspot("Bi-2212 UD (+30meV shift, Norman)", lambda kx, ky: norman_eps_ev(kx, ky) + 0.030)
hs_bi2201 = analyze_hotspot("Bi-2201 (h-doped, Mascot 2022)", mascot_bi2201_ec_ev)
hs_bi2212 = analyze_hotspot("Bi-2212 (h-doped, Norman 1995)", norman_eps_ev)

# Verify exact t-t'-t'' identity: tan((pi - phi_0)/2) = 2 |(t' - 2t'')/t| cos(k_h)
for lbl, t_v, tp_v, tpp_v, hs_data in [
    ("NCCO", 0.39, -0.09, 0.0, hs_ncco),
    ("t-t' (-0.15, n=0.90)", 1.0, -0.15, 0.0, hs_tp15),
    ("LSCO t-t'-t'' (-0.15, +0.075)", 0.25, -0.25 * 0.15, 0.25 * 0.075, hs_lsco_y),
]:
    r_val = 2.0 * abs((tp_v - 2.0 * tpp_v) / t_v) * np.cos(hs_data[0])
    phi_form = np.pi - 2.0 * np.arctan(r_val)
    diff = abs(phi_form - hs_data[3])
    assert diff < 1e-9, f"t-t'-t'' formula mismatch on {lbl}: {diff}"
    print(f"  Verified t-t'-t'' identity [{lbl:30s}]: phi_0 = {phi_form/np.pi:.6f}pi (diff={diff:.2e})")

phi_tp15_min = np.pi - 2.0 * np.arctan(2.0 * 0.15)
print(f"  Rigorous lower bound for pure t-t' (t'/t=-0.15, t''=0): phi_0 >= {phi_tp15_min/np.pi:.5f}pi ({np.rad2deg(phi_tp15_min):.2f} deg)")
print(f"  Bi-2212 / NCCO hot-spot v_F ratio: {hs_bi2212[2]/hs_ncco[2]:.4f} (6.0x smaller in Bi-2212)")
print(f"  Bi-2212 van Hove energy eps(pi,0) = {norman_eps_ev(np.pi, 0.0)*1000.0:.2f} meV")

def sigma1_complex(Z, lam=1.0):
    """Exact UHP analytic continuation of Kokkinis-Chubukov Eq. (1)."""
    w_var = -1j * Z
    s = np.sqrt(w_var - 1.0 + 0j) * np.sqrt(w_var + 1.0 + 0j)
    val = np.where(np.abs(w_var - 1.0) < 1e-7,
                   1.0 - (w_var - 1.0) / 3.0,
                   np.log(w_var + s) / s)
    return -1j * lam * val

def twoloop_z(phi0, z, lam=1.0, Nq=200, Nu=160, Nv=140):
    """
    Exact residue-reduced 2-loop thermal self-energies Sigma^(2A) (rainbow) and Sigma^(2B) (vertex)
    from Kokkinis & Chubukov (2026) Eqs. (B1)-(B2), valid on both Matsubara axis (z = i*w)
    and real frequency axis (z = omega + i*0+) via exact Sokhotski-Plemelj subtraction.
    """
    c0, s0 = np.cos(phi0), np.sin(phi0)
    ug, wg = np.polynomial.legendre.leggauss(Nq)
    t = 12.0 * ug
    wt = 12.0 * wg
    qx = np.sinh(t)
    a = np.cosh(t)
    D = z - qx * c0 + 1j * a * s0
    S1_sh = sigma1_complex(z - qx, lam)
    S2A = lam * np.sum(0.5 * wt * S1_sh / (D**2))

    uu, wu = np.polynomial.legendre.leggauss(Nu)
    u = 10.0 * uu
    w_u = 10.0 * wu
    sh_u = np.sinh(u)
    ch_u = np.cosh(u)

    def eval_H(s_arr):
        q1 = 0.5 * s_arr[:, None] + sh_u[None, :]
        q2 = 0.5 * s_arr[:, None] - sh_u[None, :]
        a1 = np.sqrt(q1**2 + 1.0)
        a2 = np.sqrt(q2**2 + 1.0)
        h1 = 1.0 / (2.0 * a1 * (z - q1 * c0 + 1j * a1 * s0))
        h2 = 1.0 / (2.0 * a2 * (z - q2 * c0 + 1j * a2 * s0))
        return np.sum((h1 * h2) * (ch_u * w_u)[None, :], axis=1)

    uv, wv = np.polynomial.legendre.leggauss(Nv)
    v = 0.25 * np.pi * (uv + 1.0)
    w_v = 0.25 * np.pi * wv
    u_pos = np.tan(v)
    du_pos = w_v / (np.cos(v)**2)

    if np.imag(z) < 1e-12:
        om = np.real(z)
        H_om = eval_H(np.array([om]))[0]
        H_p = eval_H(om + u_pos)
        H_m = eval_H(om - u_pos)
        I_val = -1j * np.pi * H_om - np.sum(du_pos * (H_p - H_m) / u_pos)
    else:
        om, w = np.real(z), np.imag(z)
        H_om = eval_H(np.array([om]))[0]
        H_p = eval_H(om + u_pos)
        H_m = eval_H(om - u_pos)
        I_val = (-1j * np.pi * H_om
                 + np.sum(du_pos * (H_p + H_m - 2.0 * H_om) * (-1j * w) / (u_pos**2 + w**2))
                 - np.sum(du_pos * (H_p - H_m) * u_pos / (u_pos**2 + w**2)))

    S2B = -(lam**2 / 3.0) * I_val
    S1 = sigma1_complex(z if np.imag(z) > 1e-12 else z + 1e-15j, lam)
    return S1, S2A, S2B

# [1.2] Exact closed-form analytical theorem at phi_0 = pi/2
print("\n[1.2] Exact analytical theorem at orthogonal limit phi_0 = pi/2 (lam = 1):")
ws_fit = np.array([0.0, 0.005, 0.010, 0.015, 0.022, 0.032])
ws_slope = np.array([0.0, 0.002, 0.004, 0.006, 0.008])
FA_s = np.array([-twoloop_z(0.5 * np.pi, 1j * w, lam=1.0, Nq=220, Nu=180, Nv=160)[1].imag for w in ws_slope])
FB_s = np.array([-twoloop_z(0.5 * np.pi, 1j * w, lam=1.0, Nq=220, Nu=180, Nv=160)[2].imag for w in ws_slope])
pA_90 = np.polyfit(ws_slope, FA_s, 3)[::-1]
pB_90 = np.polyfit(ws_slope, FB_s, 3)[::-1]

b0_2A_ex = -np.pi**2 / 8.0
b0_2B_ex = +np.pi**2 / 24.0
a1_2A_ex = -(2.0 * np.pi / 3.0 + 0.5)
a1_2B_ex = +(2.0 * np.pi / 9.0 + np.pi**2 / 48.0)

err_b0A = abs(FA_s[0] - b0_2A_ex)
err_b0B = abs(FB_s[0] - b0_2B_ex)
err_a1A = abs(-pA_90[1] - a1_2A_ex)
err_a1B = abs(-pB_90[1] - a1_2B_ex)
print(f"  b0^(2A) = {FA_s[0]:+.12f} vs -pi^2/8  = {b0_2A_ex:+.12f} (err={err_b0A:.2e})")
print(f"  b0^(2B) = {FB_s[0]:+.12f} vs +pi^2/24 = {b0_2B_ex:+.12f} (err={err_b0B:.2e})")
print(f"  Exact ratio -S2B(0)/S2A(0) = {-FB_s[0]/FA_s[0]:.12f} (exact 1/3)")
print(f"  a1^(2A) = {-pA_90[1]:+.8f} vs -(2pi/3+1/2)       = {a1_2A_ex:+.8f} (err={err_a1A:.2e})")
print(f"  a1^(2B) = {-pB_90[1]:+.8f} vs +(2pi/9+pi^2/48)   = {a1_2B_ex:+.8f} (err={err_a1B:.2e})")
assert err_b0A < 1e-12 and err_b0B < 1e-11 and err_a1A < 1e-6 and err_a1B < 1e-5

# [1.3] Magic angle phi_0*, two-loop dip-loss boundary phi_0_crit, and non-perturbative diagnostic
print("\n[1.3] Two-loop cancellation ratio, dip threshold & non-perturbative ratios (lam=0.85) across phi_0:")
def extract_2loop_coeffs(phi_pi):
    FA = np.zeros_like(ws_fit)
    FB = np.zeros_like(ws_fit)
    for i, w in enumerate(ws_fit):
        _, sA, sB = twoloop_z(phi_pi * np.pi, 1j * w, lam=1.0, Nq=180, Nu=150, Nv=130)
        FA[i] = -sA.imag
        FB[i] = -sB.imag
    pA = np.polyfit(ws_fit, FA, 4)[::-1]
    pB = np.polyfit(ws_fit, FB, 4)[::-1]
    b0_A, a1_A, b2_A = pA[0], -pA[1], pA[2]
    b0_B, a1_B, b2_B = pB[0], -pB[1], pB[2]
    b0_2, a1_2, b2_2 = b0_A + b0_B, a1_A + a1_B, b2_A + b2_B
    b0_1, a1_1, b2_1 = np.pi / 2.0, 1.0, np.pi / 4.0
    Lmax = -b0_1 / b0_2 if b0_2 < 0 else np.inf
    Ls = np.linspace(0.01, min(Lmax * 0.999, 5.0), 500)
    curvs = (Ls * b2_1 + Ls**2 * b2_2) * (Ls * b0_1 + Ls**2 * b0_2) - (1.0 - Ls * a1_1 - Ls**2 * a1_2)**2
    lam_c = None
    for j in range(len(Ls) - 1):
        if curvs[j] * curvs[j + 1] <= 0.0:
            lam_c = optimize.brentq(
                lambda L: (L * b2_1 + L**2 * b2_2) * (L * b0_1 + L**2 * b0_2) - (1.0 - L * a1_1 - L**2 * a1_2)**2,
                Ls[j], Ls[j + 1]
            )
            break
    return b0_A, b0_B, a1_A, a1_B, b2_A, b2_B, np.max(curvs), lam_c, Lmax

phi_star = optimize.brentq(lambda p: (twoloop_z(p * np.pi, 0j, 1.0, 180, 150, 130)[1]
                                      + twoloop_z(p * np.pi, 0j, 1.0, 180, 150, 130)[2]).imag,
                           0.82, 0.89, xtol=1e-6)
phi_crit = optimize.brentq(lambda p: extract_2loop_coeffs(p)[6], 0.73, 0.78, xtol=1e-4)
r_crit = np.tan(0.5 * (np.pi - phi_crit * np.pi))
print(f"  Exact zero-frequency magic angle phi_0*    = {phi_star:.5f}pi ({phi_star*180.0:.2f} deg)")
print(f"  Exact 2-loop dip-loss boundary phi_0_crit  = {phi_crit:.5f}pi ({phi_crit*180.0:.2f} deg)")
print(f"  Equivalent t-t'-t'' threshold |(t'-2t'')/t|*cos(k_h) > {0.5*r_crit:.4f} (r_crit = {r_crit:.4f})")
assert 0.863 < phi_star < 0.865
assert 0.752 < phi_crit < 0.755

b0_1, a1_1, b2_1 = np.pi / 2.0, 1.0, np.pi / 4.0
lam_ref = 0.85
print(f"  {'phi_0/pi':>8s} | {'-S2B/S2A':>8s} | {'b0_2':>7s} {'a1_2':>8s} {'b2_2':>8s} | {'lam_c(2L)':>9s} {'lam_max':>7s} | {'|S2/S1|_0':>9s} {'|a1r|':>6s} {'|b2r|':>6s} | system")
for phi_pi, lbl in [
    (0.9000, ""),
    (0.8636, "NCCO (e-doped, KC 2026)"),
    (hs_tp15[3] / np.pi, "t-t' (t'/t=-0.15, n=0.90)"),
    (phi_tp15_min / np.pi, "t-t' (t'/t=-0.15 min bound)"),
    (0.8000, ""),
    (0.7537, "phi_0_crit boundary"),
    (hs_tp25[3] / np.pi, "t-t' (t'/t=-0.25, n=0.85)"),
    (hs_lsco_y[3] / np.pi, "LSCO t-t'-t'' (-0.15,+0.075)"),
    (0.6511, "Bi-2212 UD (+30meV)"),
    (0.5791, "Bi-2201 (Mascot 2022)"),
    (0.5211, "Bi-2212 (Norman 1995)"),
    (0.5000, "Orthogonal limit (exact)"),
]:
    b0A, b0B, a1A, a1B, b2A, b2B, mxc, lc, lmax = extract_2loop_coeffs(phi_pi)
    b0_2, a1_2, b2_2 = b0A + b0B, a1A + a1B, b2A + b2B
    lc_s = f"{lc:.5f}" if lc is not None else "NONE"
    lmax_s = f"{lmax:7.3f}" if np.isfinite(lmax) else "    inf"
    r0 = abs(lam_ref * b0_2 / b0_1)
    ra1 = abs(lam_ref * a1_2 / a1_1)
    rb2 = abs(lam_ref * b2_2 / b2_1)
    print(f"  {phi_pi:8.4f} | {-b0B/b0A:8.5f} | {b0_2:+7.4f} {a1_2:+8.4f} {b2_2:+8.4f} | {lc_s:>9s} {lmax_s} | {r0:9.3f} {ra1:6.2f} {rb2:6.2f} | {lbl}")
    if phi_pi < 0.74:
        assert lc is None, f"Expected no 2-loop dip below phi_crit at {phi_pi}pi"
        assert r0 > 0.44 and ra1 > 1.2 and rb2 > 1.2, "Expected O(1) non-perturbative 2-loop terms"
    elif phi_pi > 0.78:
        assert lc is not None and lc < 0.47377

# [1.4] Global real-frequency check of A^(2-loop)(k_h, omega)
print("\n[1.4] Real-frequency 2-loop spectral function A^(2-loop)(k_h, omega) (dip vs no-dip contrast):")
lam_c1_exact = 1.0 / (1.0 + np.pi / (2.0 * np.sqrt(2.0)))
_, s2a_ncco_0, s2b_ncco_0 = twoloop_z(0.8636 * np.pi, 0j, 0.85, 180, 150, 130)
print(f"  One-loop exact threshold lam_th,c^(1) = {lam_c1_exact:.5f}")
print(f"  NCCO Fig.8b/8d benchmark (lam=0.85, w=0): Im S2A={s2a_ncco_0.imag:+.4f}, Im S2B={s2b_ncco_0.imag:+.4f}, sum={(s2a_ncco_0+s2b_ncco_0).imag:+.4f}")
oms = np.linspace(0.0, 3.5, 71)  # 0.05 step
for label, phi_pi, lam_list, expect_pg in [
    ("NCCO", 0.8636, [0.15, 0.25, 0.85], [False, True, True]),
    ("t'/t=-0.15 n=0.90", hs_tp15[3] / np.pi, [0.25, 0.40, 0.85], [False, True, True]),
    ("t'/t=-0.15 min bnd", phi_tp15_min / np.pi, [0.25, 0.40, 0.85], [False, True, True]),
    ("Bi-2212 UD", 0.6511, [0.50, 0.85, 1.20, 1.50], [False, False, False, False]),
    ("Bi-2201", 0.5791, [0.50, 0.85, 1.20, 1.50], [False, False, False, False]),
    ("Bi-2212", 0.5211, [0.50, 0.85, 1.20, 1.50, 1.80], [False, False, False, False, False]),
]:
    S1_u = np.array([sigma1_complex(om + 1e-15j, 1.0) for om in oms])
    S2_u = np.array([sum(twoloop_z(phi_pi * np.pi, om + 0j, 1.0, 140, 110, 90)[1:]) for om in oms])
    tag = f"{label} ({phi_pi:.4f}pi)"
    for lam, exp_pg in zip(lam_list, expect_pg):
        St = lam * S1_u + lam**2 * S2_u
        assert np.max(St.imag) < 0.0, f"Causality violated at {tag}, lam={lam}"
        A2 = -(1.0 / (oms - St)).imag / np.pi
        pk = oms[np.argmax(A2)]
        has_pg = pk > 0.0
        print(f"  {tag:30s} lam={lam:4.2f} | A2(0)={A2[0]:.4f}, max(A2)={np.max(A2):.4f} @ om={pk:.2f} | dip={has_pg}")
        assert has_pg == exp_pg

# [1.5] Exact Appendix C Truncation-vs-All-Orders Proof (Kokkinis & Chubukov broadened delta-fn model)
print("\n[1.5] Kokkinis & Chubukov Appendix C broadened delta-function model (exact -S2B/S2A = 1/3):")
def A_appC_full(om, x):
    z = om + 1j
    val, _ = integrate.quad(
        lambda t: np.imag((2.0 * z / np.sqrt(np.pi)) * np.sqrt(t) * np.exp(-t) / (z**2 - 2.0 * x**2 * t)),
        0.0, np.inf, limit=200, epsabs=1e-13, epsrel=1e-13
    )
    return -val / np.pi

def d2A_appC_full_an(x):
    val, _ = integrate.quad(
        lambda t: np.sqrt(t) * np.exp(-t) * (6.0 * x**2 * t - 1.0) / (1.0 + 2.0 * x**2 * t)**3,
        0.0, np.inf, limit=200, epsabs=1e-13, epsrel=1e-13
    )
    return (4.0 / np.pi**1.5) * val

x_c_full = optimize.brentq(d2A_appC_full_an, 0.3, 0.6, xtol=1e-12)
x_demo = 0.60
u_demo = 3.0 * x_demo**2
h_fd = 1e-4

A1_c = lambda om: -(1.0 / ((om + 1j) - u_demo / (om + 1j))).imag / np.pi
A2A_c = lambda om: -(1.0 / ((om + 1j) - u_demo / (om + 1j) - u_demo**2 / (om + 1j)**3)).imag / np.pi
A2_c = lambda om: -(1.0 / ((om + 1j) - u_demo / (om + 1j) - (2.0 / 3.0) * u_demo**2 / (om + 1j)**3)).imag / np.pi
def Asc_c(om):
    z = om + 1j
    sq = np.sqrt(z**2 - 4.0 * u_demo + 0j)
    if np.imag(sq) < 0.0:
        sq = -sq
    return -((z - sq) / (2.0 * u_demo)).imag / np.pi

us_chk = np.linspace(0.0, 10.0, 10001)
C2A_vals = -1.0 + 3.0 * us_chk - 12.0 * us_chk**2 - us_chk**3 - 3.0 * us_chk**4
C2_vals = -1.0 + 3.0 * us_chk - 8.0 * us_chk**2 - (2.0 / 3.0) * us_chk**3 - (4.0 / 3.0) * us_chk**4
assert np.max(C2A_vals) < 0.0 and np.max(C2_vals) < 0.0

d2_1_an = (2.0 / np.pi) * (3.0 * u_demo - 1.0) / (1.0 + u_demo)**3
d2_2A_an = (2.0 / np.pi) * (-1.0 + 3.0 * u_demo - 12.0 * u_demo**2 - u_demo**3 - 3.0 * u_demo**4) / (1.0 + u_demo - u_demo**2)**3
d2_2_an = (2.0 / np.pi) * (-1.0 + 3.0 * u_demo - 8.0 * u_demo**2 - (2.0 / 3.0) * u_demo**3 - (4.0 / 3.0) * u_demo**4) / (1.0 + u_demo - (2.0 / 3.0) * u_demo**2)**3
d2_sc_an = -2.0 / (np.pi * (1.0 + 4.0 * u_demo)**1.5)
d2_ex_an = d2A_appC_full_an(x_demo)

for lbl, fn, an_val in [
    ("1-loop", A1_c, d2_1_an),
    ("2-loop (rainbow only)", A2A_c, d2_2A_an),
    ("2-loop (rainbow+vertex -1/3)", A2_c, d2_2_an),
    ("SCOLT (all rainbows)", Asc_c, d2_sc_an),
    ("Exact all-orders (Borel)", lambda om: A_appC_full(om, x_demo), d2_ex_an),
]:
    fd_val = (fn(h_fd) - 2.0 * fn(0.0) + fn(-h_fd)) / h_fd**2
    err = abs(fd_val - an_val)
    assert err < 1e-5, f"Appendix C curvature mismatch on {lbl}: {err}"
    print(f"  {lbl:30s} @ x=0.60: d2A/dw2(0) = {an_val:+.6f} (FD diff={err:.2e})")

oms_c = np.linspace(0.0, 2.5, 251)
for lbl, fn, exp_dip in [
    ("1-loop (x_c = 1/3)", A1_c, True),
    ("2-loop (full -1/3, NO x_c)", A2_c, False),
    ("SCOLT (NO x_c)", Asc_c, False),
    (f"Exact Borel (x_c={x_c_full:.5f})", lambda om: A_appC_full(om, x_demo), True),
]:
    arr = np.array([fn(om) for om in oms_c])
    pk = oms_c[np.argmax(arr)]
    has_dip = pk > 0.0
    print(f"  x=0.60 {lbl:28s} | A(0)={arr[0]:.4f}, max={np.max(arr):.4f} @ om={pk:.2f} | dip={has_dip}")
    assert has_dip == exp_dip
print(f"  Exact all-orders Borel dip threshold: x_c^full = {x_c_full:.5f} (vs 1-loop x_c^(1) = {1/3:.5f}; 2-loop full causality limit x_max = {1/np.sqrt(2):.5f})")

# [1.6] Thermal gap-equation cancellation factor J_{k_h} (Kokkinis & Chubukov Eq. 7)
print("\n[1.6] Thermal gap-equation pair-breaking factor J_{k_h} (Kokkinis-Chubukov Eq. 7, lam=0.85):")
def compute_J_kh(kx_h, ky_h, nx, ny, xi, w_m=1.0, lam_th=0.85, Nk=240):
    ps = np.linspace(-np.pi, np.pi, Nk, endpoint=False) + np.pi / Nk
    dp = 2.0 * np.pi / Nk
    PX, PY = np.meshgrid(ps, ps, indexing='ij')
    QX, QY = PX * xi, PY * xi
    q_perp = QX * nx + QY * ny
    ratio = (np.cos(kx_h + PX) - np.cos(ky_h + PY)) / (np.cos(kx_h) - np.cos(ky_h))
    integrand = (1.0 / (QX**2 + QY**2 + 1.0)) * (1.0 - ratio) / (q_perp**2 + w_m**2)
    return lam_th * (xi**2 * dp**2 / (2.0 * np.pi)) * np.sum(integrand)

J_ncco_10 = compute_J_kh(hs_ncco[0], hs_ncco[1], hs_ncco[4][0], hs_ncco[4][1], 10.0, w_m=1.0)
J_ncco_10_05 = compute_J_kh(hs_ncco[0], hs_ncco[1], hs_ncco[4][0], hs_ncco[4][1], 10.0, w_m=0.5)
J_bi_3 = compute_J_kh(hs_bi2212[0], hs_bi2212[1], hs_bi2212[4][0], hs_bi2212[4][1], 3.0, w_m=1.0)
J_bi_3_05 = compute_J_kh(hs_bi2212[0], hs_bi2212[1], hs_bi2212[4][0], hs_bi2212[4][1], 3.0, w_m=0.5)
J_bi_2 = compute_J_kh(hs_bi2212[0], hs_bi2212[1], hs_bi2212[4][0], hs_bi2212[4][1], 2.0, w_m=1.0)
J_bi_2_05 = compute_J_kh(hs_bi2212[0], hs_bi2212[1], hs_bi2212[4][0], hs_bi2212[4][1], 2.0, w_m=0.5)
print(f"  NCCO    (xi=10a): J(w_m=1.0)={J_ncco_10:.4f}, J(w_m=0.5)={J_ncco_10_05:.4f}")
print(f"  Bi-2212 (xi= 3a): J(w_m=1.0)={J_bi_3:.4f}, J(w_m=0.5)={J_bi_3_05:.4f} ({J_bi_3/J_ncco_10:.2f}x NCCO)")
print(f"  Bi-2212 (xi= 2a): J(w_m=1.0)={J_bi_2:.4f}, J(w_m=0.5)={J_bi_2_05:.4f} ({J_bi_2/J_ncco_10:.2f}x NCCO)")
assert J_bi_2 > 3.0 * J_ncco_10

# ==============================================================================
# PART II: EXACT NAMBU-KELDYSH SHOT-NOISE ANALYSIS OF HYBRID PSEUDOGAP STATES
# ==============================================================================
print("\n" + "=" * 80)
print("PART II: EXACT NAMBU-KELDYSH SHOT-NOISE ANALYSIS FOR NIU ET AL. (SCIENCE 2026)")
print("=" * 80)

def fermi(E, T):
    if T <= 0.0:
        return (E < 0.0).astype(float)
    return 1.0 / (np.exp(np.clip(E / T, -500.0, 500.0)) + 1.0)

def gf_btk_exact(g_R, tau):
    """Exact 2x2 Nambu reflection matrix r(E) = I - 2i [i I - alpha tau_3 g_R tau_3]^{-1}."""
    alpha = (1.0 - np.sqrt(1.0 - tau)) / (1.0 + np.sqrt(1.0 - tau))
    m00 = 1j - alpha * g_R[..., 0, 0]
    m11 = 1j - alpha * g_R[..., 1, 1]
    m01 = +alpha * g_R[..., 0, 1]
    m10 = +alpha * g_R[..., 1, 0]
    det = m00 * m11 - m01 * m10
    r00 = 1.0 - 2j * (m11 / det)
    r11 = 1.0 - 2j * (m00 / det)
    r01 = -2j * (-m01 / det)
    r10 = -2j * (-m10 / det)
    return np.abs(r10)**2, np.abs(r00)**2, np.abs(r01)**2, np.abs(r11)**2, (r00, r01, r10, r11)

def btk_niu_ref(E, Delta, Gamma, tau):
    """Niu et al. (Science 2026) SM p. 15 BTK formula."""
    eps = E - 1j * Gamma
    s = np.sqrt(eps**2 - Delta**2 + 0j)
    s = np.where(np.imag(s) > 0.0, -s, s)
    ratio = s / eps
    u0_sq = 0.5 * (1.0 + ratio)
    v0_sq = 0.5 * (1.0 - ratio)
    Z_sq = (1.0 - tau) / tau
    Z = np.sqrt(Z_sq)
    gam = u0_sq + Z_sq * (u0_sq - v0_sq)
    A = np.abs(np.sqrt(u0_sq * v0_sq) / gam)**2
    B = np.abs(-(u0_sq - v0_sq) * (Z_sq + 1j * Z) / gam)**2
    return A, B

# [2.1] Machine-precision verification of GF reflection matrix, FDT, single-channel Pauli identity,
#       gap-edge 2A/TN^2 bound, & Theorem 1 (4x4 BdG)
print("\n[2.1] Exact identity checks (GF vs BTK, FDT, kernel/1-ch Pauli, gap-edge bound, Theorem 1):")
tau_exp = 2.5e-3
T_4p2 = 4.2 * 0.08617333262  # meV
E_chk = np.linspace(-100.0, 100.0, 1001)
E_chk = E_chk[np.abs(E_chk) > 1e-6]
z_chk = E_chk + 0.6j
s_chk = np.sqrt(z_chk**2 - 60.0**2 + 0j)
s_chk = np.where(np.imag(s_chk) < 0.0, -s_chk, s_chk)
g_bcs_chk = np.zeros(E_chk.shape + (2, 2), dtype=complex)
g_bcs_chk[..., 0, 0] = -1j * z_chk / s_chk
g_bcs_chk[..., 1, 1] = g_bcs_chk[..., 0, 0]
g_bcs_chk[..., 0, 1] = -1j * 60.0 / s_chk
g_bcs_chk[..., 1, 0] = g_bcs_chk[..., 0, 1]
A_gf, B_gf, _, _, _ = gf_btk_exact(g_bcs_chk, tau_exp)
A_niu, B_niu = btk_niu_ref(E_chk, 60.0, 0.6, tau_exp)
err_A_btk = np.max(np.abs(A_gf - A_niu))
err_B_btk = np.max(np.abs(B_gf - B_niu))
print(f"  GF vs Niu BTK (Delta=60, Gamma=0.6, tau=2.5e-3): max|dA|={err_A_btk:.2e}, max|dB|={err_B_btk:.2e}")
assert err_A_btk < 1e-14 and err_B_btk < 1e-14

# Verify exact shot-noise kernel identity B(1-B) + A(1-A) + 2AB == T_N + 4A - (T_N + 2A)^2
TN_gf = 1.0 - A_gf - B_gf
kern_lhs = B_gf * (1.0 - B_gf) + A_gf * (1.0 - A_gf) + 2.0 * A_gf * B_gf
kern_rhs = TN_gf + 4.0 * A_gf - (TN_gf + 2.0 * A_gf)**2
err_kern = np.max(np.abs(kern_lhs - kern_rhs))
print(f"  Exact shot-noise kernel identity [B(1-B)+A(1-A)+2AB == T_N+4A-(T_N+2A)^2]: max_err={err_kern:.2e}")
assert err_kern < 1e-15

# Johnson-Nyquist FDT & exact single-channel T=0 all-orders-in-tau Pauli reconstruction identity
E_jn = np.linspace(-80.0, 80.0, 4001)
T_jn = 2.0  # meV
z_jn = E_jn + 1.5j
ec_jn, ef_jn, Phi_jn, Dc_jn = 12.0, -7.0, 18.0, 9.0
A11_j = z_jn - ec_jn - Phi_jn**2 / (z_jn - ef_jn)
A22_j = z_jn + ec_jn - Phi_jn**2 / (z_jn + ef_jn)
A12_j = -Dc_jn * np.ones_like(z_jn)
det_j = A11_j * A22_j - A12_j**2
g_jn = np.zeros(E_jn.shape + (2, 2), dtype=complex)
g_jn[..., 0, 0] = 30.0 * A22_j / det_j
g_jn[..., 1, 1] = 30.0 * A11_j / det_j
g_jn[..., 0, 1] = 30.0 * (-A12_j) / det_j
g_jn[..., 1, 0] = g_jn[..., 0, 1]
A_e_j, B_e_j, A_h_j, B_h_j, (r00_j, r01_j, r10_j, r11_j) = gf_btk_exact(g_jn, 0.3)
T_e_j = 1.0 - B_e_j - A_h_j; T_h_j = 1.0 - B_h_j - A_e_j
Q_ee_j = 1.0 - B_e_j + A_e_j; Q_hh_j = -(1.0 - B_h_j + A_h_j)
Q_eh2_j = np.abs(np.conj(r00_j) * r01_j - np.conj(r10_j) * r11_j)**2
M_eR2_j = B_e_j + A_e_j - (B_e_j - A_e_j)**2 - Q_eh2_j
M_hR2_j = B_h_j + A_h_j - (B_h_j - A_h_j)**2 - Q_eh2_j
X_eh2_j = np.abs(r00_j * np.conj(r10_j) + r01_j * np.conj(r11_j))**2
Tr_MRR2_j = T_e_j**2 + T_h_j**2 - 2.0 * X_eh2_j
f0_j = fermi(E_jn, T_jn)
df0_j = f0_j * (1.0 - f0_j)
S0_val = np.trapezoid((Q_ee_j**2 + Q_hh_j**2 + 2.0 * Q_eh2_j + 2.0 * M_eR2_j + 2.0 * M_hR2_j + Tr_MRR2_j) * df0_j, E_jn)
G0_val = np.trapezoid((Q_ee_j - Q_hh_j) * df0_j / T_jn, E_jn)
jn_err = abs(S0_val / (2.0 * T_jn * G0_val) - 1.0)
print(f"  Johnson-Nyquist FDT (tau=0.3, PH-asymmetric SC): |S(0)/(4 k_B T G(0)) - 1| = {jn_err:.2e}")
assert jn_err < 1e-12

# Verify exact single-channel T=0 all-orders-in-tau Pauli reconstruction at tau=0.3 and 0.7
for tau_1ch in [2.5e-3, 0.3, 0.7]:
    ae1, be1, ah1, bh1, (r00_1, r01_1, r10_1, r11_1) = gf_btk_exact(g_jn, tau_1ch)
    qee1 = 1.0 - be1 + ae1; qhh1 = -(1.0 - bh1 + ah1)
    qeh2_1 = np.abs(np.conj(r00_1) * r01_1 - np.conj(r10_1) * r11_1)**2
    meR2_1 = be1 + ae1 - (be1 - ae1)**2 - qeh2_1
    mhR2_1 = bh1 + ah1 - (bh1 - ah1)**2 - qeh2_1
    fR0 = fermi(E_jn, 0.0)
    max_rel = 0.0
    for V1 in [45.0, -45.0]:
        fe1 = fermi(E_jn - V1, 0.0); fh1 = fermi(E_jn + V1, 0.0)
        I1 = abs(np.trapezoid(qee1 * (fe1 - fR0) + qhh1 * (fh1 - fR0), E_jn))
        IA1 = abs(np.trapezoid(2.0 * ae1 * (fe1 - fh1), E_jn))
        S1 = np.trapezoid(qeh2_1 * (fe1 * (1.0 - fh1) + fh1 * (1.0 - fe1))
                          + meR2_1 * (fe1 * (1.0 - fR0) + fR0 * (1.0 - fe1))
                          + mhR2_1 * (fh1 * (1.0 - fR0) + fR0 * (1.0 - fh1)), E_jn)
        m1 = (E_jn >= 0.0) & (E_jn <= V1) if V1 > 0 else (E_jn >= V1) & (E_jn <= 0.0)
        pauli_1ch = 2.0 * np.trapezoid(qee1[m1]**2, E_jn[m1])
        IA_rec = S1 - I1 + pauli_1ch
        max_rel = max(max_rel, abs(IA_rec - IA1) / IA1)
    print(f"  Exact 1-channel T=0 Pauli reconstruction (tau={tau_1ch:<6g}, V=+-45): max_rel_err={max_rel:.2e}")
    assert max_rel < 1e-12

# Verify exact gap-edge coherence-peak competition bound: 2*R_A / T_N^2 -> (Delta_k / E_k)^2 at E=E_k
for Ek_b, Dk_b, Gam_b, E_b, pred_b, tag_b in [
    (60.0, 60.0, 0.6, 60.0, 1.0, "at E=E_k (1-gap)"),
    (60.0, 20.0, 0.6, 60.0, (20.0 / 60.0)**2, "at E=E_k (Class I)"),
    (60.0, 60.0, 0.6, 80.0, 60.0**2 / (2.0 * 80.0**2), "above gap E=80"),
]:
    zb = E_b + 1j * Gam_b
    sb = np.sqrt(zb**2 - Ek_b**2 + 0j)
    if sb.imag < 0: sb = -sb
    gb = np.array([[[-1j * zb / sb, -1j * Dk_b / sb], [-1j * Dk_b / sb, -1j * zb / sb]]])
    Ab, Bb, _, _, _ = gf_btk_exact(gb, tau_exp)
    TNb = 1.0 - Ab[0] - Bb[0]
    rat_b = (2.0 * Ab[0]) / (TNb**2)
    print(f"  Gap-edge bound [{tag_b:18s}]: 2*R_A/T_N^2 = {rat_b:.4f} vs asymptotic {pred_b:.4f}")
    assert abs(rat_b - pred_b) < 0.02

# Verify Theorem 1: exact 4x4 BdG xi-integral vs closed-form g_R for Axial CDW, (pi,pi) SDW, dDW
M_t, D_t, G_t = 56.0, 20.0, 0.6
Et_t = np.sqrt(M_t**2 + D_t**2)
s0, s1 = np.eye(2, dtype=complex), np.array([[0, 1], [1, 0]], dtype=complex)
s2, s3 = np.array([[0, -1j], [1j, 0]], dtype=complex), np.array([[1, 0], [0, -1]], dtype=complex)
K_4 = np.kron(s3, s3)
for name, H4 in [
    ("Axial CDW + d-SC", M_t * np.kron(s1, s3) + D_t * np.kron(s0, s1)),
    ("(pi,pi) SDW + d-SC", M_t * np.kron(s1, s0) + D_t * np.kron(s3, s1)),
    ("d-Density Wave + d-SC", M_t * np.kron(s2, s0) + D_t * np.kron(s3, s1)),
]:
    max_e = 0.0
    for Ev in [10.0, 59.464, 80.0]:
        z = Ev + 1j * G_t
        sv = np.sqrt(z**2 - Et_t**2 + 0j)
        if np.imag(sv) < 0: sv = -sv
        g_an = (-1j / sv) * np.array([[z, D_t], [D_t, z]])
        g_nm = np.zeros((2, 2), dtype=complex)
        for r_i in range(2):
            for c_i in range(2):
                def fn(xi, comp):
                    v = (np.linalg.inv(z * np.eye(4) - xi * K_4 - H4)[r_i, c_i]
                         + np.linalg.inv(z * np.eye(4) + xi * K_4 - H4)[r_i, c_i]) / np.pi
                    return np.real(v) if comp == 0 else np.imag(v)
                g_nm[r_i, c_i] = (integrate.quad(fn, 0, np.inf, args=(0,), limit=150, epsabs=1e-11, epsrel=1e-11)[0]
                                  + 1j * integrate.quad(fn, 0, np.inf, args=(1,), limit=150, epsabs=1e-11, epsrel=1e-11)[0])
        max_e = max(max_e, np.max(np.abs(g_nm - g_an)))
    print(f"  Theorem 1 exact 4x4 BdG [{name:21s}]: max|g_num - g_analytic| = {max_e:.2e}")
    assert max_e < 1e-12

# Verify exact sub-gap Andreev resonance E_* and R_A(E_*) = Delta^2 / E_*^2
alpha_exp = (1.0 - np.sqrt(1.0 - tau_exp)) / (1.0 + np.sqrt(1.0 - tau_exp))
E_star = Et_t * np.sqrt(1.0 - (alpha_exp**2 / (1.0 + alpha_exp**2)) * (M_t**2 / Et_t**2))
z_s = np.array([E_star]) + 1e-13j
sv_s = np.sqrt(z_s**2 - Et_t**2 + 0j)
sv_s = np.where(np.imag(sv_s) < 0, -sv_s, sv_s)
g_s = np.zeros((1, 2, 2), dtype=complex)
g_s[0, 0, 0] = -1j * z_s[0] / sv_s[0]; g_s[0, 1, 1] = g_s[0, 0, 0]
g_s[0, 0, 1] = -1j * D_t / sv_s[0]; g_s[0, 1, 0] = g_s[0, 0, 1]
RA_star = gf_btk_exact(g_s, tau_exp)[0][0]
RA_star_exact = (D_t / E_star)**2
print(f"  Theorem 1 sub-gap resonance: E_*/E_tot = {E_star/Et_t:.10f} (shift {(E_star-Et_t)/Et_t:.3e}), R_A(E_*) = {RA_star:.8f} vs Delta^2/E_*^2 = {RA_star_exact:.8f}")
assert abs(RA_star - RA_star_exact) < 1e-7

# [2.2] Exact Norman (1995) Bi-2212 Fermi-surface shot-noise comparison
print("\n[2.2] Shot-noise analysis on exact Norman (1995) Bi-2212 FS (tau=2.5e-3, T=4.2 K):")
n_fs = 250
thetas = np.linspace(0.0, 0.25 * np.pi, n_fs)
kxs, kys = np.zeros(n_fs), np.zeros(n_fs)
for i, th in enumerate(thetas):
    r_sol = optimize.brentq(lambda r: norman_eps_ev(np.pi - r * np.cos(th), np.pi - r * np.sin(th)), 0.05, np.pi)
    kxs[i] = np.pi - r_sol * np.cos(th)
    kys[i] = np.pi - r_sol * np.sin(th)
ds = np.hypot(np.gradient(kxs), np.gradient(kys))
w_trap = np.ones(n_fs); w_trap[0] = 0.5; w_trap[-1] = 0.5
vx_fs, vy_fs = norman_grad_ev(kxs, kys)
vF_fs = np.hypot(vx_fs, vy_fs)
w_k = (1.0 / vF_fs) * ds * w_trap
w_k /= np.sum(w_k)
gk_fs = np.abs(0.5 * (np.cos(kxs) - np.cos(kys)))
print(f"  Norman FS: g_AN={gk_fs[0]:.4f} (vF_AN={vF_fs[0]:.4f} eV*a), g_N={gk_fs[-1]:.4f} (vF_N={vF_fs[-1]:.4f} eV*a)")

E_grid = np.linspace(-110.0, 110.0, 2201)  # 0.1 meV
V_grid = np.linspace(5.0, 85.0, 321)       # 0.25 meV
fR_grid = fermi(E_grid, T_4p2)

def eval_norman_fs_model(mode, Delta_PG0=60.0, Delta_SC0=20.0, Gamma_val=0.6):
    I_k_avg = np.zeros_like(E_grid)
    IA_k_avg = np.zeros_like(E_grid)
    S_ex_avg = np.zeros_like(E_grid)
    S_2e_avg = np.zeros_like(E_grid)
    TN_k_avg = np.zeros_like(E_grid)
    TN2_k_avg = np.zeros_like(E_grid)
    z = E_grid + 1j * Gamma_val
    for ik in range(n_fs):
        wk = w_k[ik]; gkv = gk_fs[ik]
        g = np.zeros(E_grid.shape + (2, 2), dtype=complex)
        if mode == "one_gap":
            Dk = Delta_PG0 * gkv
            s = np.sqrt(z**2 - Dk**2 + 0j); s = np.where(np.imag(s) < 0, -s, s)
            g[..., 0, 0] = -1j * z / s; g[..., 1, 1] = g[..., 0, 0]
            g[..., 0, 1] = -1j * Dk / s; g[..., 1, 0] = g[..., 0, 1]
            A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
            T_e = 1.0 - B_e - A_e
            I_c = 1.0 + A_e - B_e
            S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
            S_2e_c = T_e + 4.0 * A_e
        elif mode == "niu_pure_local":
            Dk = Delta_PG0 * gkv
            s = np.sqrt(z**2 - Dk**2 + 0j); s = np.where(np.imag(s) < 0, -s, s)
            g[..., 0, 0] = -1j * z / s; g[..., 1, 1] = g[..., 0, 0]
            if Dk < (2.0 / 3.0) * Delta_PG0:
                g[..., 0, 1] = -1j * Dk / s; g[..., 1, 0] = g[..., 0, 1]
                A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
                T_e = 1.0 - B_e - A_e
                I_c = 1.0 + A_e - B_e
                S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
                S_2e_c = T_e + 4.0 * A_e
            else:
                A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
                T_e = 1.0 - B_e - A_e
                I_c = T_e
                S_ex_c = (1.0 - tau_exp) * T_e  # Niu SM p. 17 literal q = 1 - tau
                S_2e_c = T_e
        elif mode == "pure_nonpairing":
            Mk = Delta_PG0 * gkv
            s = np.sqrt(z**2 - Mk**2 + 0j); s = np.where(np.imag(s) < 0, -s, s)
            g[..., 0, 0] = -1j * z / s; g[..., 1, 1] = g[..., 0, 0]
            A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
            T_e = 1.0 - B_e - A_e
            I_c = 1.0 + A_e - B_e
            S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
            S_2e_c = T_e + 4.0 * A_e
        elif mode == "class1_uniform":
            Mk = np.sqrt(max(Delta_PG0**2 - Delta_SC0**2, 0.0)) * gkv
            Dk = Delta_SC0 * gkv
            Et = np.sqrt(Mk**2 + Dk**2)
            s = np.sqrt(z**2 - Et**2 + 0j); s = np.where(np.imag(s) < 0, -s, s)
            g[..., 0, 0] = -1j * z / s; g[..., 1, 1] = g[..., 0, 0]
            g[..., 0, 1] = -1j * Dk / s; g[..., 1, 0] = g[..., 0, 1]
            A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
            T_e = 1.0 - B_e - A_e
            I_c = 1.0 + A_e - B_e
            S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
            S_2e_c = T_e + 4.0 * A_e
        elif mode == "class1_an_only":
            M0 = np.sqrt(max(Delta_PG0**2 - Delta_SC0**2, 0.0))
            sw = 0.5 * (1.0 + np.tanh((gkv - 0.55) / 0.06))
            Mk = M0 * gkv * sw
            Dk = Delta_SC0 * gkv
            Et = np.sqrt(Mk**2 + Dk**2)
            s = np.sqrt(z**2 - Et**2 + 0j); s = np.where(np.imag(s) < 0, -s, s)
            g[..., 0, 0] = -1j * z / s; g[..., 1, 1] = g[..., 0, 0]
            g[..., 0, 1] = -1j * Dk / s; g[..., 1, 0] = g[..., 0, 1]
            A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
            T_e = 1.0 - B_e - A_e
            I_c = 1.0 + A_e - B_e
            S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
            S_2e_c = T_e + 4.0 * A_e
        elif mode == "class3_commuting":
            Mk = (Delta_PG0 - Delta_SC0) * gkv
            Dk = Delta_SC0 * gkv
            Ep, Em = abs(Mk + Dk), abs(Mk - Dk)
            sp = np.sqrt(z**2 - Ep**2 + 0j); sp = np.where(np.imag(sp) < 0, -sp, sp)
            sm = np.sqrt(z**2 - Em**2 + 0j); sm = np.where(np.imag(sm) < 0, -sm, sm)
            g[..., 0, 0] = -0.5j * z * (1.0 / sp + 1.0 / sm); g[..., 1, 1] = g[..., 0, 0]
            g[..., 0, 1] = -0.5j * ((Mk + Dk) / sp - (Mk - Dk) / sm); g[..., 1, 0] = g[..., 0, 1]
            A_e, B_e, _, _, _ = gf_btk_exact(g, tau_exp)
            T_e = 1.0 - B_e - A_e
            I_c = 1.0 + A_e - B_e
            S_ex_c = B_e * (1.0 - B_e) + A_e * (1.0 - A_e) + 2.0 * A_e * B_e
            S_2e_c = T_e + 4.0 * A_e

        I_k_avg += wk * I_c
        IA_k_avg += wk * (2.0 * A_e)
        S_ex_avg += wk * S_ex_c
        S_2e_avg += wk * S_2e_c
        TN_k_avg += wk * T_e
        TN2_k_avg += wk * (T_e**2)

    I_a = np.zeros_like(V_grid); IA_a = np.zeros_like(V_grid)
    S_ex = np.zeros_like(V_grid); S_2e = np.zeros_like(V_grid)
    for iv, V in enumerate(V_grid):
        df = fermi(E_grid - V, T_4p2) - fR_grid
        I_a[iv] = np.trapezoid(I_k_avg * df, E_grid)
        IA_a[iv] = np.trapezoid(IA_k_avg * df, E_grid)
        S_ex[iv] = np.trapezoid(S_ex_avg * df, E_grid)
        S_2e[iv] = np.trapezoid(S_2e_avg * df, E_grid)

    dIdV = np.gradient(I_a, V_grid)
    dIA = np.gradient(IA_a, V_grid)
    q_ex = S_ex / I_a
    q_2e = S_2e / I_a
    dq_ex = np.gradient(q_ex, V_grid) * 1000.0
    dq_2e = np.gradient(q_2e, V_grid) * 1000.0
    P_2e = np.gradient((q_2e - 1.0) * I_a, V_grid)    # model-level = dI_A / dV (exact!)
    P_meas = np.gradient((q_ex - 1.0) * I_a, V_grid)  # directly measurable = dI_A/dV - dI_Pauli/dV
    P_1ch = P_meas + dIdV**2                          # naive 1-channel Pauli-subtracted proxy
    assert np.max(np.abs(P_2e - dIA)) / np.max(dIdV) < 1e-12

    m = (V_grid >= 20.0) & (V_grid <= 78.0)
    v_pg = V_grid[m][np.argmax(dIdV[m])]
    idx_pg = np.argmin(np.abs(V_grid - v_pg))

    def loc_dips(arr):
        res = []
        for i in range(1, len(V_grid) - 1):
            if 20.0 <= V_grid[i] <= 75.0 and arr[i] < arr[i - 1] and arr[i] < arr[i + 1]:
                lo = max(0, i - 20); hi = min(len(V_grid), i + 21)
                prom = min(np.max(arr[lo:i]), np.max(arr[i + 1:hi])) - arr[i]
                if prom > 5e-4:
                    res.append((round(float(V_grid[i]), 2), round(float(arr[i]), 4)))
        return res

    fe_pg = fermi(E_grid - v_pg, T_4p2)
    dfe_dV_pg = fe_pg * (1.0 - fe_pg) / T_4p2
    dI_pg_an = np.trapezoid(I_k_avg * dfe_dV_pg, E_grid)
    dIA_pg_an = np.trapezoid(IA_k_avg * dfe_dV_pg, E_grid)
    dS_ex_pg_an = np.trapezoid(S_ex_avg * dfe_dV_pg, E_grid)
    dS_2e_pg_an = np.trapezoid(S_2e_avg * dfe_dV_pg, E_grid)
    dq_ex_an = ((dS_ex_pg_an / I_a[idx_pg]) - (S_ex[idx_pg] / I_a[idx_pg]**2) * dI_pg_an) * 1000.0
    dq_2e_an = ((dS_2e_pg_an / I_a[idx_pg]) - (S_2e[idx_pg] / I_a[idx_pg]**2) * dI_pg_an) * 1000.0
    dil_pg = -(IA_a[idx_pg] / I_a[idx_pg]**2) * dI_pg_an * 1000.0
    and_pg = +(dIA_pg_an / I_a[idx_pg]) * 1000.0
    pau_pg = dq_ex_an - dq_2e_an
    R_AN = P_2e[idx_pg] / (tau_exp * dIdV[idx_pg])
    dIP_pg = dIA[idx_pg] - P_meas[idx_pg]
    e_idx = np.argmin(np.abs(E_grid - v_pg))
    var_tn = TN2_k_avg[e_idx] / (TN_k_avg[e_idx]**2)
    return (v_pg, loc_dips(dq_ex), loc_dips(dq_2e), dq_ex_an, and_pg, dil_pg, pau_pg,
            R_AN, P_2e[idx_pg], dIP_pg, P_meas[idx_pg], P_1ch[idx_pg], var_tn)

print("\n  Model comparison at Delta_PG0=60 meV, Gamma=0.6 meV (exact Niu et al. Fig 1F/S5 params):")
print(f"  {'Model':34s} | {'PG pk':>6s} | {'dq_ex dips':22s} | {'dq_2e dips (model)':22s} | {'+dIA/I':>7s} {'dilut':>7s} {'Pauli':>7s} | {'P_meas':>9s}")
res_table = {}
for lbl, md, dsc in [
    ("One-gap pure d-SC (60)", "one_gap", 60.0),
    ("Niu pure-local benchmark (cut 40)", "niu_pure_local", 40.0),
    ("Pure non-pairing (M=60, SC=0)", "pure_nonpairing", 0.0),
    ("Class I hybrid (M=56.6 + SC=20)", "class1_uniform", 20.0),
    ("Class I AN-only CDW + SC=20", "class1_an_only", 20.0),
    ("Class III commuting (M=40+SC=20)", "class3_commuting", 20.0),
]:
    out = eval_norman_fs_model(md, Delta_PG0=60.0, Delta_SC0=dsc, Gamma_val=0.6)
    res_table[md] = out
    vpg, dex, d2e, dq_v, an_v, di_v, pa_v, r_an, p2e_v, dip_v, pmeas_v, p1ch_v, vtn = out
    print(f"  {lbl:34s} | {vpg:6.2f} | {str(dex):22s} | {str(d2e):22s} | {an_v:+7.3f} {di_v:+7.3f} {pa_v:+7.3f} | {pmeas_v:+9.2e}")

assert abs(res_table["one_gap"][3] - (res_table["one_gap"][4] + res_table["one_gap"][5] + res_table["one_gap"][6])) < 1e-10
pauli_frac = res_table["one_gap"][6] / res_table["one_gap"][3]
print(f"  Pauli-blocking fraction of one-gap dq_ex/dV dip at V_PG (Gamma=0.6): {pauli_frac*100:.1f}%")
print(f"  Pauli vs Andreev derivative at V_PG (Gamma=0.6): dIP/dIA = {res_table['one_gap'][9]/res_table['one_gap'][8]:.2f}x (1-gap), "
      f"{res_table['class1_uniform'][9]/res_table['class1_uniform'][8]:.2f}x (Class I); <TN^2>/<TN>^2 = {res_table['one_gap'][12]:.2f}")
assert 0.50 < pauli_frac < 0.65
assert res_table["one_gap"][10] < 0.0 and res_table["class1_uniform"][10] < 0.0
assert abs(res_table["pure_nonpairing"][1][0][0] - 55.5) <= 0.5
assert abs(res_table["class1_uniform"][1][0][0] - 55.5) <= 0.5
assert abs(res_table["class1_uniform"][2][0][0] - 56.75) <= 0.5

# Broadening sensitivity of Pauli-blocking fraction (Gamma = 1%, 2.5%, 5%, 10% of Delta_PG0)
print("\n  One-gap Pauli-blocking fraction across Dynes broadening Gamma (Delta_PG0=60 meV):")
for Gam in [0.6, 1.5, 3.0, 6.0]:
    out_g = eval_norman_fs_model("one_gap", 60.0, 60.0, Gam)
    vpg_g, _, _, dq_g, an_g, di_g, pa_g = out_g[:7]
    pf = pa_g / dq_g
    print(f"    Gamma={Gam:4.1f} meV ({Gam/60.0*100:4.1f}% D0) | V_PG={vpg_g:5.2f} | dq_ex={dq_g:+.4f} | +dIA/I={an_g:+.4f} dilut={di_g:+.4f} Pauli={pa_g:+.4f} ({pf*100:5.1f}%) | dIP/dIA={out_g[9]/out_g[8]:.2f}x")
    assert 0.45 < pf < 0.65 and out_g[10] < 0.0

# [2.3] Spatial heterogeneity scan (Gamma = 0.05 * Delta_PG): full dq_ex/dV AND model-level P(V) vs P_meas(V)
print("\n[2.3] Spatial heterogeneity scan (Gamma = 0.05*Delta_PG): One-gap vs Class I hybrid (uniform Delta_SC = 25 meV):")
print(f"  {'DPG0':>5s} | {'V_PG':>5s} | {'Ep(ex) 1g/C1':>13s} | {'Ep(2e) 1g/C1':>13s} | {'R_AN/R_1g':>9s} {'(DS/DP)^2':>9s} | {'dIP/dIA(C1)':>11s} | {'P_meas(C1)':>10s} {'P_1ch(C1)':>10s}")
vpg_list, ep_ex_1g_list, ep_ex_c1_list, ep_2e_c1_list = [], [], [], []
for DPG in [30.0, 40.0, 50.0, 60.0, 70.0]:
    r1 = eval_norman_fs_model("one_gap", DPG, DPG, 0.05 * DPG)
    r2 = eval_norman_fs_model("class1_uniform", DPG, 25.0, 0.05 * DPG)
    vpg2 = r2[0]
    ep_ex_1, ep_ex_2 = r1[1][0][0], r2[1][0][0]
    ep_2e_1, ep_2e_2 = r1[2][0][0], r2[2][0][0]
    ratio_R = r2[7] / r1[7]
    f_pair = (25.0 / DPG)**2
    vpg_list.append(vpg2)
    ep_ex_1g_list.append(ep_ex_1); ep_ex_c1_list.append(ep_ex_2); ep_2e_c1_list.append(ep_2e_2)
    print(f"  {DPG:5.1f} | {vpg2:5.2f} | {ep_ex_1:5.2f} / {ep_ex_2:5.2f} | {ep_2e_1:5.2f} / {ep_2e_2:5.2f} | "
          f"{ratio_R:9.4f} {f_pair:9.4f} | {r2[9]/r2[8]:10.2f}x | {r2[10]:+10.2e} {r2[11]:+10.2e}")
    assert abs(ep_2e_1 - ep_2e_2) <= 0.25
    assert abs(ep_ex_1 - ep_ex_2) <= 0.50
    assert abs(ratio_R - f_pair) < 5e-4
    assert r1[10] < 0.0 and r2[10] < 0.0  # directly measurable P_meas < 0 everywhere
slope_ex_1g = np.polyfit(vpg_list, ep_ex_1g_list, 1)[0]
slope_ex_c1 = np.polyfit(vpg_list, ep_ex_c1_list, 1)[0]
slope_2e_c1 = np.polyfit(vpg_list, ep_2e_c1_list, 1)[0]
print(f"  Slopes vs Delta_PG^obs: full dq_ex/dV 1-gap={slope_ex_1g:.4f}, Class I={slope_ex_c1:.4f}; model dq_2e/dV Class I={slope_2e_c1:.4f}")
print(f"  Multi-channel obstruction at Gamma=0.05*DPG: <TN^2>/<TN>^2 = {r2[12]:.2f}, causing naive 1-ch proxy P_1ch to turn negative for DPG0 >= 60 meV")
assert abs(slope_ex_c1 - 1.0) < 0.03 and abs(slope_2e_c1 - 1.0) < 0.03
assert r2[11] < 0.0  # naive single-channel proxy fails (turns negative) at DPG=70

# [2.4] Theorem 3 & Full 2D-BZ evaluation: Model q_2e vs Full Measurable Anantram-Datta Noise q = S/|I|
print("\n[2.4] Theorem 3 (Particle-hole identity) & 2D-BZ FL*/YRZ: Model q_2e vs Full Measurable q = S/|I|:")
N_2d, N_w = 160, 30
ks = (np.arange(N_2d) + 0.5) * (np.pi / N_2d)
KX, KY = np.meshgrid(ks, ks, indexing='ij')
mask_8 = KX <= KY
kx_all, ky_all = KX[mask_8], KY[mask_8]
theta_all = np.arctan2(np.pi - ky_all, np.pi - kx_all)
edges = np.linspace(0.0, 0.25 * np.pi + 1e-12, N_w + 1)
wedges = [(kx_all[(theta_all >= edges[i]) & (theta_all < edges[i + 1])],
           ky_all[(theta_all >= edges[i]) & (theta_all < edges[i + 1])])
          for i in range(N_w)]

E_2d = np.linspace(-120.0, 120.0, 1201)  # 0.2 meV
V_2d = np.linspace(5.0, 95.0, 181)       # 0.5 meV
fR_2d = fermi(E_2d, T_4p2)

def eval_2d_bz(name, ec_fn, ef_fn, Phi_fn, Dc_fn, Df_fn, Gamma=2.5, check_tau_scaling=False):
    z = E_2d + 1j * Gamma
    wdata = []
    tot_rho = 0.0
    for kx, ky in wedges:
        if len(kx) == 0: continue
        ec = ec_fn(kx, ky)
        rho0 = -np.imag(np.sum(1.0 / (8.0j - ec))) / np.pi
        if rho0 < 1e-6: continue
        ef = ef_fn(kx, ky); Phi = Phi_fn(kx, ky); Dc = Dc_fn(kx, ky); Df = Df_fn(kx, ky)
        Z = z[:, None]
        df_den = Z**2 - ef[None, :]**2 - Df[None, :]**2
        Ph2 = (Phi**2)[None, :]
        A11 = Z - ec[None, :] - Ph2 * (Z + ef[None, :]) / df_den
        A22 = Z + ec[None, :] - Ph2 * (Z - ef[None, :]) / df_den
        A12 = -Dc[None, :] + Ph2 * Df[None, :] / df_den
        det_c = A11 * A22 - A12**2
        g_w = np.zeros(E_2d.shape + (2, 2), dtype=complex)
        g_w[..., 0, 0] = np.sum(A22 / det_c, axis=1) / (np.pi * rho0)
        g_w[..., 1, 1] = np.sum(A11 / det_c, axis=1) / (np.pi * rho0)
        g_w[..., 0, 1] = np.sum(-A12 / det_c, axis=1) / (np.pi * rho0)
        g_w[..., 1, 0] = g_w[..., 0, 1]
        wdata.append((g_w, rho0))
        tot_rho += rho0

    def assemble_kernels(tau_val):
        Q_ee_t = np.zeros_like(E_2d); Q_hh_t = np.zeros_like(E_2d)
        RA_t = np.zeros_like(E_2d); Te_t = np.zeros_like(E_2d)
        Q_ee2_t = np.zeros_like(E_2d); Q_hh2_t = np.zeros_like(E_2d); Q_eh2_t = np.zeros_like(E_2d)
        M_eR2_t = np.zeros_like(E_2d); M_hR2_t = np.zeros_like(E_2d); Tr_MRR2_t = np.zeros_like(E_2d)
        for g_w, rho0 in wdata:
            A_e, B_e, A_h, B_h, (r00, r01, r10, r11) = gf_btk_exact(g_w, tau_val)
            T_e = 1.0 - B_e - A_h; T_h = 1.0 - B_h - A_e
            Q_ee = 1.0 - B_e + A_e; Q_hh = -(1.0 - B_h + A_h)
            Q_eh2 = np.abs(np.conj(r00) * r01 - np.conj(r10) * r11)**2
            M_eR2 = B_e + A_e - (B_e - A_e)**2 - Q_eh2
            M_hR2 = B_h + A_h - (B_h - A_h)**2 - Q_eh2
            X_eh2 = np.abs(r00 * np.conj(r10) + r01 * np.conj(r11))**2
            Tr_MRR2 = T_e**2 + T_h**2 - 2.0 * X_eh2
            wk = rho0 / tot_rho
            Q_ee_t += wk * Q_ee; Q_hh_t += wk * Q_hh
            Q_ee2_t += wk * Q_ee**2; Q_hh2_t += wk * Q_hh**2; Q_eh2_t += wk * Q_eh2
            M_eR2_t += wk * M_eR2; M_hR2_t += wk * M_hR2; Tr_MRR2_t += wk * Tr_MRR2
            RA_t += wk * A_e; Te_t += wk * T_e
        return Q_ee_t, Q_hh_t, RA_t, Te_t, Q_ee2_t, Q_hh2_t, Q_eh2_t, M_eR2_t, M_hR2_t, Tr_MRR2_t

    Q_ee_t, Q_hh_t, RA_t, Te_t, Q_ee2_t, Q_hh2_t, Q_eh2_t, M_eR2_t, M_hR2_t, Tr_MRR2_t = assemble_kernels(tau_exp)

    asym_RA = np.max(np.abs(RA_t - RA_t[::-1])) / (np.max(RA_t) + 1e-30)
    asym_Te = np.max(np.abs(Te_t - Te_t[::-1])) / (np.max(Te_t) + 1e-30)
    assert asym_RA < 1e-13, f"R_A symmetry violated: {asym_RA}"

    def calc_side(Vs, kernels, Tval=T_4p2):
        qee, qhh, ra, _, qee2, qhh2, qeh2, mer2, mhr2, tmrr2 = kernels
        fR_loc = fermi(E_2d, Tval)
        I_a, IA_a, S_a = np.zeros_like(Vs), np.zeros_like(Vs), np.zeros_like(Vs)
        for iv, V in enumerate(Vs):
            fe = fermi(E_2d - V, Tval); fh = fermi(E_2d + V, Tval)
            I_a[iv] = np.trapezoid(qee * (fe - fR_loc) + qhh * (fh - fR_loc), E_2d)
            IA_a[iv] = np.trapezoid(2.0 * ra * (fe - fh), E_2d)
            S_int = (qee2 * fe * (1.0 - fe) + qhh2 * fh * (1.0 - fh)
                     + qeh2 * (fe * (1.0 - fh) + fh * (1.0 - fe))
                     + mer2 * (fe * (1.0 - fR_loc) + fR_loc * (1.0 - fe))
                     + mhr2 * (fh * (1.0 - fR_loc) + fR_loc * (1.0 - fh))
                     + tmrr2 * fR_loc * (1.0 - fR_loc))
            S_a[iv] = np.trapezoid(S_int, E_2d)
        return I_a, IA_a, S_a

    kerns = (Q_ee_t, Q_hh_t, RA_t, Te_t, Q_ee2_t, Q_hh2_t, Q_eh2_t, M_eR2_t, M_hR2_t, Tr_MRR2_t)
    Ip, IAp, Sp = calc_side(V_2d, kerns)
    Im, IAm, Sm = calc_side(-V_2d, kerns)
    qp_2e = 1.0 + IAp / Ip
    qm_2e = 1.0 + (-IAm) / (-Im)
    qp_full = Sp / Ip
    qm_full = Sm / (-Im)
    qp_cal = qp_full / qp_full[-1]
    qm_cal = qm_full / qm_full[-1]

    assert np.max(np.abs(IAp + IAm) / (np.abs(IAp) + 1e-30)) < 1e-13
    prod_err = np.max(np.abs(((qp_2e - 1.0) * Ip) / ((-Im) * (qm_2e - 1.0)) - 1.0))
    assert prod_err < 1e-10

    r2e_40 = (np.interp(40.0, V_2d, qp_2e) - 1.0) / (np.interp(40.0, V_2d, qm_2e) - 1.0)
    r2e_60 = (np.interp(60.0, V_2d, qp_2e) - 1.0) / (np.interp(60.0, V_2d, qm_2e) - 1.0)
    rf_40 = (np.interp(40.0, V_2d, qp_full) - 1.0) / (np.interp(40.0, V_2d, qm_full) - 1.0)
    rf_60 = (np.interp(60.0, V_2d, qp_full) - 1.0) / (np.interp(60.0, V_2d, qm_full) - 1.0)
    rcal_40 = (np.interp(40.0, V_2d, qp_cal) - 1.0) / (np.interp(40.0, V_2d, qm_cal) - 1.0)
    rcal_60 = (np.interp(60.0, V_2d, qp_cal) - 1.0) / (np.interp(60.0, V_2d, qm_cal) - 1.0)

    qf_p60 = np.interp(60.0, V_2d, qp_full) - 1.0
    qf_m60 = np.interp(60.0, V_2d, qm_full) - 1.0

    def find_2d_dips(q_arr):
        dq = np.gradient(q_arr, V_2d) * 1000.0
        return [round(float(V_2d[i]), 1) for i in range(1, len(V_2d) - 1)
                if 15.0 <= V_2d[i] <= 90.0 and dq[i] < dq[i - 1] and dq[i] < dq[i + 1]
                and (min(np.max(dq[max(0, i - 12):i]), np.max(dq[i + 1:min(len(V_2d), i + 13)])) - dq[i]) > 2e-3]

    dips_2e_p, dips_2e_m = find_2d_dips(qp_2e), find_2d_dips(qm_2e)
    dips_fl_p, dips_fl_m = find_2d_dips(qp_full), find_2d_dips(qm_full)

    # Check exact T=0 measurable bias-difference corollary: [S(+V)-I(+V)] - [S(-V)-|I(-V)|] == I_Pauli(-V) - I_Pauli(+V)
    Ip0, _, Sp0 = calc_side(np.array([60.0]), kerns, Tval=0.0)
    Im0, _, Sm0 = calc_side(np.array([-60.0]), kerns, Tval=0.0)
    m_p60 = (E_2d >= 0.0) & (E_2d <= 60.0)
    m_m60 = (E_2d >= -60.0) & (E_2d <= 0.0)
    P_true_p60 = 2.0 * np.trapezoid(Q_ee2_t[m_p60], E_2d[m_p60])
    P_true_m60 = 2.0 * np.trapezoid(Q_ee2_t[m_m60], E_2d[m_m60])
    P_1ch_p60 = 2.0 * np.trapezoid(Q_ee_t[m_p60]**2, E_2d[m_p60])
    P_1ch_m60 = 2.0 * np.trapezoid(Q_ee_t[m_m60]**2, E_2d[m_m60])
    diff_SI_0 = (Sp0[0] - Ip0[0]) - (Sm0[0] - abs(Im0[0]))
    diff_P_0 = P_true_m60 - P_true_p60
    cor_err = abs(diff_SI_0 - diff_P_0) / (abs(P_true_m60) + abs(P_true_p60))
    assert cor_err < 1e-12, f"Exact bias-difference corollary failed: {cor_err}"

    # Naive 1-channel Pauli subtraction check at V=60 mV
    rec_1ch_p60 = (np.interp(60.0, V_2d, Sp) - np.interp(60.0, V_2d, Ip)) + P_1ch_p60
    rec_1ch_m60 = (np.interp(60.0, V_2d, Sm) - (-np.interp(60.0, V_2d, Im))) + P_1ch_m60

    print(f"  {name:38s} | asym(RA)={asym_RA:.1e} asym(Te)={asym_Te:.3f}")
    print(f"    Model q_2e ratio (40,60) = ({r2e_40:.3f}, {r2e_60:.3f}) | dq_2e dips +V:{dips_2e_p} -V:{dips_2e_m}")
    print(f"    Full  q=S/|I| rat(40,60) = ({rf_40:.3f}, {rf_60:.3f}) | (q-1)@60=({qf_p60:+.5f},{qf_m60:+.5f}) | dq_full dips +V:{dips_fl_p} -V:{dips_fl_m}")
    print(f"    High-bias cal rat(40,60) = ({rcal_40:.3f}, {rcal_60:.3f}) | P_true/P_1ch@60=({P_true_p60/P_1ch_p60:.2f},{P_true_m60/P_1ch_m60:.2f}) | 1ch-rec IA@60=({rec_1ch_p60:+.2e},{rec_1ch_m60:+.2e}) vs true={np.interp(60.0,V_2d,IAp):.2e} | cor_err={cor_err:.1e}")

    if check_tau_scaling:
        print(f"    tau-scaling check of O(tau^2) Pauli/Andreev invariance [{name}]:")
        for tv in [2.5e-5, 2.5e-4, 2.5e-3, 2.5e-2]:
            kt = assemble_kernels(tv)
            Ipt, IApt, Spt = calc_side(np.array([40.0, 60.0]), kt)
            Imt, IAmt, Smt = calc_side(np.array([-40.0, -60.0]), kt)
            qft_p = Spt / Ipt; qft_m = Smt / (-Imt)
            rft_40 = (qft_p[0] - 1.0) / (qft_m[0] - 1.0)
            rft_60 = (qft_p[1] - 1.0) / (qft_m[1] - 1.0)
            print(f"      tau={tv:.1e}: (q-1)/tau @60 = ({(qft_p[1]-1)/tv:+.4f}, {(qft_m[1]-1)/tv:+.4f}) | full rat(40,60)=({rft_40:.4f}, {rft_60:.4f})")

    return (r2e_40, r2e_60, rf_40, rf_60, dips_2e_p, dips_2e_m, rec_1ch_p60)

zero_f = lambda kx, ky: np.zeros_like(kx)
dw_f = lambda D0: (lambda kx, ky: 0.5 * D0 * (np.cos(kx) - np.cos(ky)))

o1g = eval_2d_bz("Norman Bi-2212 One-gap d-SC (60)", lambda kx, ky: 1000.0 * norman_eps_ev(kx, ky),
                 zero_f, zero_f, dw_f(60.0), zero_f, check_tau_scaling=True)
oyrz = eval_2d_bz("YRZ (2006) + d-SC (DR=60, DS=20)", lambda kx, ky: 1000.0 * norman_eps_ev(kx, ky),
                  lambda kx, ky: 400.0 * (np.cos(kx) + np.cos(ky)), dw_f(60.0), dw_f(20.0), zero_f)
of60 = eval_2d_bz("Mascot ALM FL* (Phi=60, Dc=20, Df=0)",
                  lambda kx, ky: 1000.0 * mascot_bi2201_ec_ev(kx, ky),
                  lambda kx, ky: 1000.0 * mascot_bi2201_ef_ev(kx, ky),
                  lambda kx, ky: 60.0 * np.ones_like(kx), dw_f(20.0), zero_f, check_tau_scaling=True)
of90 = eval_2d_bz("Mascot ALM FL* (Phi=90, Dc=20, Df=0)",
                  lambda kx, ky: 1000.0 * mascot_bi2201_ec_ev(kx, ky),
                  lambda kx, ky: 1000.0 * mascot_bi2201_ef_ev(kx, ky),
                  lambda kx, ky: 90.0 * np.ones_like(kx), dw_f(20.0), zero_f)
ofs = eval_2d_bz("Mascot ALM FL* (Phi=60, Dc=Df=20)",
                 lambda kx, ky: 1000.0 * mascot_bi2201_ec_ev(kx, ky),
                 lambda kx, ky: 1000.0 * mascot_bi2201_ef_ev(kx, ky),
                 lambda kx, ky: 60.0 * np.ones_like(kx), dw_f(20.0), dw_f(20.0))

# Verify both model q_2e and full measurable q=S/|I| assertions
assert o1g[0] > 1.02 and o1g[1] > 1.05
assert abs(o1g[3] - 0.4957) < 0.01  # full measurable q ratio at 60 mV ~ 0.50 (vs model 1.05)
assert of60[0] > 1.38 and of60[1] > 1.69
assert abs(of60[2] - 1.0059) < 0.01 and abs(of60[3] - 0.9459) < 0.01  # full measurable q ratio ~ 1.01, 0.95
assert of60[6] < 0.0 and of90[6] < 0.0  # naive single-channel Pauli subtraction fails (turns negative!)
assert of90[1] > 2.29
assert len(ofs[4]) == 1 and abs(ofs[4][0] - 18.5) <= 1.5

elapsed = time.perf_counter() - t0_start
print("\n" + "=" * 80)
print(f"ALL ANALYTICAL THEOREMS AND NUMERICAL ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 80)
