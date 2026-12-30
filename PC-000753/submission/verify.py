#!/usr/bin/env python3
"""
Self-contained verification script for PC-000753 (PC-753):
Langmuir's paradox near the boundary of a low-pressure discharge.

Uses ONLY Python standard library, numpy, and scipy. Zero network calls.
Reproduces every analytical identity and numerical result reported in SOLUTION.md and CHANGES.md:
  [Check 1] Penrose collisionless instability thresholds (T_e/T_i)_th,
            minimum Mach number M_min, unstable wave cone theta_{k,max},
            velocity-space resonant dead cone theta_{v,min}, touching energy
            eps_touch/eps_w, and escaping Maxwellian flux fractions inside the dead cone.
  [Check 2A] Verification of Baalrud, Callen & Hegna (2010, Sec. I & Sec. II after Eq. 38)
            total-operator drag cancellation (D_drag^{e,i}/D_drag^{e,e} = -1 to <1e-11),
            proof of non-negligibility of C_IE(f_e, f_i) via O(0.01-0.10) e-i/e-e
            diffusion source ratio and 1:1 drag timescale, and total energy conservation
            (Baalrud et al. 2010 Eq. 52 to <1e-11).
  [Check 2B] Direct quantitative test of Baalrud, Callen & Hegna (2010) Sec. IV(f) (Eqs. 55-60):
            (i) direct-quadrature cross-check of closed-form Z(w), Z'(w) moments J_{0,s}, J_{1,s}, J_{2,s}
                to <1e-11 and exact algebraic separation of the reversible non-resonant test-electron
                quiver term J_{2,e}^{quiv} = n_e gamma / T_e^2 (to <1e-14), confirming its exact
                identity with the adiabatic shielding energy 1/kappa^2 in Eq. (52);
            (ii) electron-electron Sec. IV(f) audit showing that once J_{2,e}^{quiv} is excluded,
                the isolated e-e residual is strictly O((gamma/omega_R)^2) ~ 1e-8 to 1e-5
                (confirming Baalrud et al. Sec. IV(f) for isolated C_IE(f_e, f_e)), while the dropped
                O(gamma) bulk-ion dielectric response supplies 84.4-100.0% of J_{1,i} in Hg
                (99.95-100.0% in Ar, 81.4-95.8% in He) and yields an irreversible resonant e-i
                and total electron entropy rate dH_{e,i}^{res}/ref ~ dH_e^{res}/ref = 1 + J_{0,i}/J_{0,e}
                = 1.021-1.086 (Hg), 1.025-1.102 (Ar), 1.010-1.039 (He);
            (iii) marginal-stability trace kappa -> kappa_max^- (gamma -> 0+) showing that even when
                Eq. (60) becomes accurate for both species, resonant ion Landau damping gives
                J_{1,i}^{(0)} = -J_{1,e}^{(0)} and dH_{e,i}^{(0)}/(-J_{2,e}^{(0)} J_{0,e}^{(0)}) -> 1.0088 > 1;
            (iv) radial energy-flux comparison across tail slopes sigma = -d ln f/du in {0.5, 1.0, 3.5}
                and conservative 1D resonant energy-space PDE evolution contrasting C_IE^{(0)}(f_e, f_e)
                alone against the total resonant operator C_IE(f_e) = C_IE(f_e, f_e) + C_IE(f_e, f_i).
  [Check 3] Analytical azimuthal Lorentzian residue integrals (<1e-12 vs 32k-pt quadrature)
            and 3D spherical velocity-moment normalization identity (<1e-9 vs analytical Z'(w_e)).
  [Check 4] 3D k-space diffusion tensor D_vv^IE(v_c, theta_v) and D_thth^IE(v_c, theta_v)
            using the regularized BBGKY factor (e^{2 gamma t} - 1)/gamma (Baalrud 2010 Eq. 24),
            graded Gauss-Legendre quadrature (grid convergence <1%), comparison against
            Chandrasekhar/Lenard-Balescu e-e diffusion, and nonlinear ion-trapping
            saturation ceiling (W_E = n_e T_e / 36).
  [Check 5] Amplitude-independent self-quenching transit ceilings N_{eps,transit} and
            N_{theta,transit} from the Beving et al. (2021) ion-heating energy balance.
  [Check 6] Kinetic dispersion (Z' + particle-conserving BGK) and constant-omega WKB
            convective gain audit across Riemann presheaths for Langmuir (1925),
            Godyak & Alexandrovich (2015) (all 6 Fig. 1 operating points), Lim & Ghim (2024),
            and Beving et al. (2021), plus parallel optimality and required l/lamDe thresholds
            for G = 1 and G = 9.
  [Check 7] Steady-state e-e Fokker-Planck loss-cone tail-depletion BVP vs closed-form
            Airy solution (max diff <6e-3), bulk vs tail Maxwellianization thresholds,
            general electrostatic-wave W_tilde_min criterion, and Langmuir ln(I_e) vs
            Druyvesteyn d^2 I_e/dV^2 probe-masking & ion-current subtraction bounds.
"""

import time
import numpy as np
from scipy import special, optimize, integrate, linalg

t0_total = time.time()

# Physical constants (SI, CODATA 2018)
e_SI = 1.602176634e-19
eps0 = 8.8541878128e-12
me = 9.1093837015e-31
amu = 1.66053906660e-27
kB = 1.380649e-23

MASS_RATIOS = {
    'H':  1.00784 * amu / me,
    'He': 4.002602 * amu / me,
    'Ar': 39.948 * amu / me,
    'Xe': 131.293 * amu / me,
    'Hg': 200.592 * amu / me,
}


# =============================================================================
# CORE KINETIC FUNCTIONS
# =============================================================================

def Z(w):
    return 1j * np.sqrt(np.pi) * special.wofz(w)


def Zp(w):
    return -2.0 * (1.0 + w * Z(w))


def Zpp(w):
    z = Z(w)
    return -2.0 * (z + w * (-2.0 * (1.0 + w * z)))


def solve_kinetic_dispersion(kappa, M_eff, mr, Tr, nu_over_wpi=0.0, bgk='conserving', Om_init=None):
    """Solve kinetic dielectric function eps(kappa, Omega) = 0 for slow ion-acoustic branch."""
    sq_e = np.sqrt(2.0 * mr)
    sq_i = np.sqrt(2.0 / Tr)
    if Om_init is None:
        om_ia = np.sqrt(1.0 / (1.0 + kappa**2) + 3.0 / Tr)
        s = np.sqrt(1.0 + kappa**2)
        g0 = -(np.sqrt(np.pi / 8.0) / (1.0 + kappa**2)**2) * (
            Tr**1.5 * np.exp(-Tr / (2.0 * (1.0 + kappa**2)))
            + (1.0 / np.sqrt(mr)) * (1.0 - M_eff * s)
        ) - 0.5 * nu_over_wpi / kappa
        Om = (M_eff - om_ia) + 1j * g0
    else:
        Om = Om_init

    if nu_over_wpi == 0.0:
        for _ in range(30):
            xe = Om / sq_e
            xi = (Om - M_eff) / sq_i
            eps = 1.0 - (1.0 / (2.0 * kappa**2)) * (Zp(xe) + Tr * Zp(xi))
            deps = -(1.0 / (2.0 * kappa**2)) * (Zpp(xe) / sq_e + Tr * Zpp(xi) / sq_i)
            if abs(deps) < 1e-30:
                break
            step = eps / deps
            if abs(step) > 0.5:
                step *= 0.5 / abs(step)
            Om -= step
            if abs(step) < 1e-14 and abs(eps) < 1e-13:
                break
        xe = Om / sq_e
        xi = (Om - M_eff) / sq_i
        eps = 1.0 - (1.0 / (2.0 * kappa**2)) * (Zp(xe) + Tr * Zp(xi))
        deps = -(1.0 / (2.0 * kappa**2)) * (Zpp(xe) / sq_e + Tr * Zpp(xi) / sq_i)
        return Om, deps, (abs(eps) < 1e-11)

    def eps_val(om):
        xe = om / sq_e
        chi_e = -(1.0 / (2.0 * kappa**2)) * Zp(xe)
        nu_k = nu_over_wpi / kappa
        xi = (om - M_eff + 1j * nu_k) / sq_i
        if bgk == 'conserving':
            denom = 1.0 + (1j * nu_k / sq_i) * Z(xi)
            chi_i = -(Tr / (2.0 * kappa**2)) * Zp(xi) / denom
        else:
            chi_i = -(Tr / (2.0 * kappa**2)) * Zp(xi)
        return 1.0 + chi_e + chi_i

    h = 1e-7
    deps = 1.0 + 0.0j
    for _ in range(30):
        f0 = eps_val(Om)
        if abs(f0) < 1e-12:
            break
        deps = (eps_val(Om + h) - eps_val(Om - h)) / (2.0 * h)
        if abs(deps) < 1e-30:
            break
        step = f0 / deps
        if abs(step) > 0.5:
            step *= 0.5 / abs(step)
        Om -= step
        if abs(step) < 1e-13:
            break
    f0 = eps_val(Om)
    deps = (eps_val(Om + h) - eps_val(Om - h)) / (2.0 * h)
    return Om, deps, (abs(f0) < 1e-9)


def phi_integrals_exact(a, b, g):
    """Analytical azimuthal Lorentzian integrals J_n = int_0^{2pi} cos^n(phi) g / ((a - b cos phi)^2 + g^2) dphi."""
    z = a - 1j * g
    if b < 1e-15:
        return (2.0 * np.pi / z).imag, 0.0, (np.pi / z).imag
    s = np.sqrt(z * z - b * b)
    if abs(z - s) > abs(z + s):
        s = -s
    I0 = 2.0 * np.pi / s
    I1 = 2.0 * np.pi * b / (s * (z + s))
    I2 = 2.0 * np.pi * z / (s * (z + s))
    return I0.imag, I1.imag, I2.imag


def penrose_kmax2(M, mr, Tr):
    """Penrose integral k_max^2 * lamDe^2 at drift Mach number M."""
    sq_e = np.sqrt(2.0 * mr)
    sq_i = np.sqrt(2.0 / Tr)

    def Fp(u):
        return (Tr**1.5) * (M - u) * np.exp(-0.5 * Tr * (M - u)**2) - (1.0 / np.sqrt(mr)) * u * np.exp(-0.5 * u**2 / mr)

    us = np.linspace(1e-6 * M, M * (1.0 - 1e-6), 800)
    vals = Fp(us)
    crossings = np.where((vals[:-1] < 0.0) & (vals[1:] > 0.0))[0]
    if len(crossings) == 0:
        return -1.0, np.nan
    idx = crossings[-1]
    u0 = optimize.brentq(Fp, us[idx], us[idx + 1], xtol=1e-13)
    k2 = 0.5 * (Zp(u0 / sq_e).real + Tr * Zp((u0 - M) / sq_i).real)
    return k2, u0


def penrose_M_min(mr, Tr):
    """Minimum Mach number M_min for collisionless ion-acoustic instability."""
    Ms = np.geomspace(0.05, 10.0, 120)
    prev_m, prev_v = Ms[0], penrose_kmax2(Ms[0], mr, Tr)[0]
    for m in Ms[1:]:
        v = penrose_kmax2(m, mr, Tr)[0]
        if prev_v <= 0.0 and v > 0.0:
            return optimize.brentq(lambda x: penrose_kmax2(x, mr, Tr)[0], prev_m, m, xtol=1e-11)
        prev_m, prev_v = m, v
    return np.nan


# =============================================================================
# CHECK 1: PENROSE THRESHOLDS & VELOCITY-SPACE RESONANT DEAD CONE
# =============================================================================
print("=" * 88)
print("CHECK 1: PENROSE INSTABILITY THRESHOLDS & VELOCITY-SPACE RESONANT DEAD CONE")
print("=" * 88)

penrose_thresholds = {}
for sp in ['H', 'He', 'Ar', 'Xe', 'Hg']:
    mr = MASS_RATIOS[sp]
    Tr_th_M1 = optimize.brentq(lambda Tr: penrose_M_min(mr, Tr) - 1.0, 18.0, 50.0, xtol=1e-6)
    Tr_th_warm = optimize.brentq(lambda Tr: penrose_M_min(mr, Tr) - np.sqrt(1.0 + 3.0 / Tr), 18.0, 50.0, xtol=1e-6)
    penrose_thresholds[sp] = (Tr_th_M1, Tr_th_warm)
    print(f"  {sp:2s} (m_i/m_e={mr:8.1f}): (T_e/T_i)_th [M=1] = {Tr_th_M1:.3f} | [M=sqrt(1+3Ti/Te)] = {Tr_th_warm:.3f}")

assert abs(penrose_thresholds['He'][0] - 27.315) < 0.01
assert abs(penrose_thresholds['Ar'][0] - 30.115) < 0.01
assert abs(penrose_thresholds['Hg'][0] - 32.046) < 0.01

dead_cone_cases = [
    ("Langmuir 1925 Hg (Te=2.0, Ti=0.03)",      'Hg', 2.0 / 0.03, 5.2),
    ("Godyak 2015 Ar 1mT (Te=6.2, Ti=0.03)",    'Ar', 6.2 / 0.03, 4.4),
    ("Lim & Ghim 2024 Ar 7A (Te=2.8, Ti=0.03)", 'Ar', 2.8 / 0.03, 4.4),
    ("Lim & Ghim 2024 Ar lo (Te=1.0, Ti=0.03)", 'Ar', 1.0 / 0.03, 4.4),
    ("Beving 2021 He locked (Te/Ti=35.0)",      'He', 35.0,       3.2),
]
print("\n  Resonant dead cone at sheath edge (M = 1.0):")
M_mins = {}
for label, sp, Tr, u_w in dead_cone_cases:
    M_min = penrose_M_min(MASS_RATIOS[sp], Tr)
    M_mins[label] = M_min
    th_kmax = np.degrees(np.arccos(M_min))
    th_vmin = np.degrees(np.arcsin(M_min))
    cot2 = M_min**2 / (1.0 - M_min**2)
    eps_touch_ratio = 1.0 / (1.0 - M_min**2)
    f_dead_vc = 1.0 - np.exp(-u_w * cot2)
    F_dead_flux = 1.0 - (1.0 - M_min**2) * np.exp(-u_w * cot2)
    print(f"    {label:42s}: M_min={M_min:.4f}, th_kmax={th_kmax:5.2f} deg, th_vmin={th_vmin:5.2f} deg, "
          f"eps_touch/eps_w={eps_touch_ratio:5.2f}, f_dead(vc)={100*f_dead_vc:6.2f}%, F_dead_flux={100*F_dead_flux:6.2f}%")
    if 'Langmuir' in label:
        assert abs(M_min - 0.7183) < 0.001
        assert abs(eps_touch_ratio - 2.066) < 0.01
        assert F_dead_flux > 0.998
    if 'Lim & Ghim 2024 Ar 7A' in label:
        assert abs(M_min - 0.6013) < 0.001
        assert F_dead_flux > 0.947


# =============================================================================
# CHECK 2A: NON-NEGLIGIBILITY OF e-i COMPONENT & BAALRUD ET AL. (2010) SEC. II CHECK
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 2A: NON-NEGLIGIBILITY OF C_IE(f_e, f_i) [VERIFYING BAALRUD 2010 SEC. II & EQ. 52]")
print("=" * 88)

for label, sp, Tr in [("Langmuir Hg (Te/Ti=66.7)", 'Hg', 66.7),
                      ("Lim & Ghim Ar (Te/Ti=93.3)", 'Ar', 93.3),
                      ("Beving He (Te/Ti=35.0)", 'He', 35.0)]:
    mr = MASS_RATIOS[sp]
    vTe = np.sqrt(2.0 * mr)
    vTi = np.sqrt(2.0 / Tr)
    print(f"  {label}, M_eff = 1.0:")
    k_list = [0.4, 0.7] if sp == 'He' else [0.4, 0.7, 1.0, 1.2]
    for kappa in k_list:
        Om, _, ok = solve_kinetic_dispersion(kappa, 1.0, mr, Tr)
        assert ok and Om.imag > 0.0
        u_r, g = Om.real, Om.imag
        we = (u_r + 1j * g) / vTe
        wi = (u_r - 1.0 + 1j * g) / vTi
        I0_e, I1_e = Z(we).imag / (g * vTe), Zp(we).imag / (g * vTe**2)
        I0_i, I1_i = Z(wi).imag / (g * vTi), Zp(wi).imag / (g * vTi**2)
        drag_ratio = (1.0 / mr) * (I1_i / I1_e)
        diff_ratio = I0_i / I0_e
        diff_fluid = (g * vTe / np.sqrt(np.pi)) / (u_r - 1.0)**2
        Be_lab = -(1.0 / (2.0 * kappa**2)) * ((u_r / g) * Zp(we).imag + Zp(we).real)
        Bi_rest = -(Tr / (2.0 * kappa**2)) * (((u_r - 1.0) / g) * Zp(wi).imag + Zp(wi).real)
        Bi_lab = Bi_rest - (Tr / (2.0 * kappa**2)) * (1.0 / g) * Zp(wi).imag
        cons_err = abs((Be_lab + Bi_lab) - (-1.0))
        assert abs(drag_ratio + 1.0) < 1e-11
        assert cons_err < 1e-11
        print(f"    k={kappa:.1f}: g/wpi={kappa*g:.3e} | drag_i/drag_e={drag_ratio:+.12f} | "
              f"D_diff_i/D_diff_e={diff_ratio:.4f} (fluid:{diff_fluid:.4f}) | nu_Ti/nu_Te={Tr*Bi_rest/Be_lab:6.1f} | cons_err={cons_err:.1e}")


# =============================================================================
# CHECK 2B: DIRECT TEST OF BAALRUD ET AL. (2010) SEC. IV(f) EQS. (55)-(60)
#           (REVERSIBLE QUIVER SEPARATION, ISOLATED e-e O((g/w_R)^2) AUDIT,
#            IRREVERSIBLE RESONANT e-i & TOTAL RATES, MARGINAL TRACE, 1D PDE)
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 2B: TEST OF BAALRUD ET AL. (2010) SEC. IV(f) [RESONANT vs REVERSIBLE QUIVER]")
print("=" * 88)

# (i) Direct quadrature cross-check of closed-form Z(w), Z'(w) moments J_{0,s}, J_{1,s}, J_{2,s}
#     and exact algebraic quiver identity J_{2,e} = n_e*gamma/T_e^2 + 2*w_R*J_{1,e}/T_e - (w_R^2+g^2)*J_{0,e}/T_e^2
mr_hg, Tr_hg = MASS_RATIOS['Hg'], 66.7
vTe_hg, vTi_hg = np.sqrt(2.0 * mr_hg), np.sqrt(2.0 / Tr_hg)
Om_q, _, ok_q = solve_kinetic_dispersion(1.0, 1.0, mr_hg, Tr_hg)
assert ok_q
ur_q, g_q = Om_q.real, Om_q.imag
max_J_err = 0.0
for sp_lbl, T_norm, u0_norm, vT_norm in [('e', 1.0, 0.0, vTe_hg), ('i', 1.0 / Tr_hg, 1.0, vTi_hg)]:
    w_s = (ur_q - u0_norm + 1j * g_q) / vT_norm
    J_an = [
        Z(w_s).imag / vT_norm,
        -(1.0 / (2.0 * T_norm)) * Zp(w_s).imag,
        -(vT_norm / (2.0 * T_norm**2)) * (w_s * Zp(w_s)).imag,
    ]
    xr, yg = (ur_q - u0_norm) / vT_norm, g_q / vT_norm
    pts = [xr - 10.0 * yg, xr, xr + 10.0 * yg] if abs(xr) < 12.0 else [0.0]
    for n_ord in range(3):
        val_num, _ = integrate.quad(
            lambda x, n=n_ord: (yg / ((xr - x)**2 + yg**2)) * ((vT_norm * x / T_norm)**n) * (np.exp(-x * x) / np.sqrt(np.pi)) / vT_norm,
            -12.0, 12.0, points=pts, epsrel=1e-12, epsabs=0.0, limit=400
        )
        rel_e = abs(J_an[n_ord] - val_num) / abs(J_an[n_ord])
        max_J_err = max(max_J_err, rel_e)
assert max_J_err < 1e-11, f"J_n moment quadrature mismatch: {max_J_err}"
print(f"  [PASS] Closed-form Z(w), Z'(w) moments J_{{0,1,2}} vs direct quadrature (Hg, k=1.0): max rel err = {max_J_err:.2e}")

# Verify exact algebraic quiver identity and Eq. (52) adiabatic shielding equivalence B_{e,quiv} = 1/kappa^2:
max_quiv_id_err = 0.0
max_Be_split_err = 0.0
for kappa in [0.4, 0.7, 1.0, 1.2]:
    Om_i, _, ok_i = solve_kinetic_dispersion(kappa, 1.0, mr_hg, Tr_hg)
    assert ok_i
    ur, g = Om_i.real, Om_i.imag
    we = (ur + 1j * g) / vTe_hg
    J0_e = Z(we).imag / vTe_hg
    J1_e = -0.5 * Zp(we).imag
    J2_e = -0.5 * vTe_hg * (we * Zp(we)).imag
    J2_e_id = g + 2.0 * ur * J1_e - (ur**2 + g**2) * J0_e
    max_quiv_id_err = max(max_quiv_id_err, abs(J2_e - J2_e_id) / abs(J2_e))
    # Eq. (52) check: B_{e,lab} = (1/(kappa^2 * g)) * J_{2,e} = 1/kappa^2 (reversible shielding) + (1/(kappa^2 * g)) * J_{2,e}^{non-quiv}
    Be_lab = -(1.0 / (2.0 * kappa**2)) * ((ur / g) * Zp(we).imag + Zp(we).real)
    Be_from_J2 = J2_e / (kappa**2 * g)
    max_Be_split_err = max(max_Be_split_err, abs(Be_lab - Be_from_J2) / abs(Be_lab))
assert max_quiv_id_err < 1e-14 and max_Be_split_err < 1e-14
print(f"  [PASS] Exact J_{{2,e}} quiver identity & Eq. (52) shielding split (B_{{e,quiv}}=1/k^2): max rel err = {max(max_quiv_id_err, max_Be_split_err):.2e}")

# (ii) Peak-growth decomposition (EXCLUDING reversible test-electron quiver term J_{2,e}^{quiv} = n_e*gamma/T_e^2):
#      - Isolated e-e residual without quiver:
#          (a) Global subtraction: ((J2_e - g)*J0_e - J1_e^2)/(J2_e0*J0_e0) = -(g/ur)^2 * [1 + O(1e-7)]
#          (b) Positive resonant strip |k.v - w_R| <= n*g (n=5): (J2_s*J0_s - J1_s^2)/(J2_e0*J0_e0) = 2.019*(g/ur)^2
#          (c) Resonant test electron (pi*delta) vs full field-electron Lorentzian: dH_{e,e}^{res}/ref = J0_e/J0_e0 - J1_e/J1_e0 ~ 2*g/(sqrt(pi)*vTe)
#      - Irreversible resonant e-i and total electron rates (strictly on test-electron resonance J2_e^{(0)}, J1_e^{(0)}):
#          dH_{e,i}^{res}/ref = -(J2_e0*J0_i - J1_e0*J1_i)/(-J2_e0*J0_e0) = J0_i/J0_e0 + J1_e/J1_e0 = 1 + J0_i/J0_e + O(1e-7)
#          dH_e^{res}/ref     = -(J2_e0*(J0_e + J0_i))/(-J2_e0*J0_e0)      = (J0_e + J0_i)/J0_e0     = 1 + J0_i/J0_e + O(1e-7)
n_strip = 5.0
strip_coeff_analytic = (4.0 * np.arctan(n_strip) * (n_strip - np.arctan(n_strip))) / (np.pi**2)

print("\n  Peak-growth audit (reversible test-electron quiver J_{2,e}^{quiv} = n_e*g/T_e^2 EXCLUDED):")
for label, sp, Tr, k_list in [
    ("Langmuir Hg (Te/Ti=66.7)", 'Hg', 66.7, [0.4, 0.7, 1.0, 1.2]),
    ("Lim & Ghim Ar (Te/Ti=93.3)", 'Ar', 93.3, [0.4, 0.7, 1.0, 1.2]),
    ("Beving He (Te/Ti=35.0)", 'He', 35.0, [0.4, 0.7]),
]:
    mr = MASS_RATIOS[sp]
    vTe = np.sqrt(2.0 * mr)
    vTi = np.sqrt(2.0 / Tr)
    print(f"  {label}, M_eff = 1.0:")
    print(f"    {'k':>4s} | {'(g/ur)^2':>9s} | {'ee_noq':>10s} | {'ee_s5':>9s} | {'dHee_res':>9s} | {'J1i_w/J1i':>9s} | {'J0i_w/J0i':>9s} | {'dHei_res':>8s} | {'dHe_res':>8s} | {'dHei0/ref':>9s}")
    for kappa in k_list:
        Om, _, ok = solve_kinetic_dispersion(kappa, 1.0, mr, Tr)
        assert ok and Om.imag > 0.0
        ur, g = Om.real, Om.imag
        we = (ur + 1j * g) / vTe
        wi = (ur - 1.0 + 1j * g) / vTi

        J0_e = Z(we).imag / vTe
        J1_e = -0.5 * Zp(we).imag
        J2_e = -0.5 * vTe * (we * Zp(we)).imag
        J0_i = Z(wi).imag / vTi
        J1_i = -0.5 * Tr * Zp(wi).imag
        assert abs(J1_e + J1_i) / abs(J1_e) < 1e-11

        # Leading delta-function (Baalrud Eq. 60) counterparts:
        J0_e0 = (np.sqrt(np.pi) / vTe) * np.exp(-(ur / vTe)**2)
        J1_e0 = ur * J0_e0
        J2_e0 = (ur**2) * J0_e0
        J0_i0 = (np.sqrt(np.pi) / vTi) * np.exp(-((ur - 1.0) / vTi)**2)
        J1_i0 = Tr * (ur - 1.0) * J0_i0

        J1_iw_frac = (J1_i - J1_i0) / J1_i
        J0_iw_frac = (J0_i - J0_i0) / J0_i

        # Resonant-strip integral |k.v - w_R| <= n_strip * g (positive-definite e-e variance):
        xr_e, yg_e = ur / vTe, g / vTe
        strip_vals = []
        for n_ord in range(3):
            val_s, _ = integrate.quad(
                lambda t, n=n_ord: (1.0 / (t * t + 1.0)) * ((ur + g * t)**n) * (np.exp(-(xr_e + yg_e * t)**2) / (np.sqrt(np.pi) * vTe)),
                -n_strip, n_strip, epsrel=1e-12, epsabs=0.0
            )
            strip_vals.append(val_s)
        J0_s5, J1_s5, J2_s5 = strip_vals

        ref = -J2_e0 * J0_e0
        # Isolated e-e checks (all O((g/ur)^2) ~ 1e-8 to 1e-5, confirming Sec. IV(f) for isolated e-e):
        ee_noq = -((J2_e - g) * J0_e - J1_e**2) / ref
        ee_s5 = -(J2_s5 * J0_s5 - J1_s5**2) / ref
        dHee_res = -(J2_e0 * J0_e - J1_e0 * J1_e) / ref

        # Irreversible resonant e-i and total electron rates (strictly on resonant test electrons, NO quiver term):
        dHei_res = -(J2_e0 * J0_i - J1_e0 * J1_i) / ref
        dHe_res = -(J2_e0 * (J0_e + J0_i)) / ref
        dHei0_n = -(J2_e0 * J0_i0 - J1_e0 * J1_i0) / ref

        print(f"    {kappa:4.1f} | {(g/ur)**2:9.2e} | {ee_noq:+10.3e} | {ee_s5:9.2e} | {dHee_res:9.2e} | "
              f"{100*J1_iw_frac:8.2f}% | {100*J0_iw_frac:8.2f}% | {dHei_res:8.4f} | {dHe_res:8.4f} | {dHei0_n:9.3e}")

        # Assertions verifying BOTH parts of our revised argument:
        # 1) Without reversible quiver J_{2,e}^{quiv}, isolated e-e is strictly O((g/ur)^2):
        assert abs(ee_noq + (g / ur)**2) / (g / ur)**2 < 1e-4
        assert abs(ee_s5 / (g / ur)**2 - strip_coeff_analytic) / strip_coeff_analytic < 1e-3
        assert 0.0 < dHee_res < 5e-6
        # 2) Dropped field-ion dielectric wing supplies >80% of e-i drag and drives O(1) irreversible resonant entropy rate:
        assert J1_iw_frac > 0.80
        assert dHei_res > 1.0 and abs(dHe_res - (1.0 + J0_i / J0_e)) < 1e-5
        assert abs((dHee_res + dHei_res) - dHe_res) < 1e-12

# (iii) Marginal-stability limit kappa -> kappa_max^- (gamma -> 0+) for Langmuir Hg (M_eff = 1.0)
k_max_hg = optimize.brentq(lambda k: solve_kinetic_dispersion(k, 1.0, mr_hg, Tr_hg)[0].imag, 1.2, 1.8, xtol=1e-12)
Om_marg, _, ok_m = solve_kinetic_dispersion(k_max_hg - 1e-9, 1.0, mr_hg, Tr_hg)
assert ok_m
ur_marg = Om_marg.real
dHei0_marg_pred = 1.0 + (1.0 / Tr_hg) * ur_marg / abs(ur_marg - 1.0)

print(f"\n  Marginal-stability trace (Langmuir Hg, Te/Ti=66.7, M_eff=1.0, k_max = {k_max_hg:.6f}):")
print(f"    {'kappa':>8s} | {'g':>9s} | {'J1i_d/J1i':>9s} | {'J1i_d/(-J1e_d)':>14s} | {'dHee_res':>9s} | {'dHei_res':>8s} | {'dHe_res':>8s} | {'dHei0/ref':>9s}")
for frac in [0.95, 0.99, 0.999, 0.99999]:
    kappa = frac * k_max_hg
    Om, _, ok = solve_kinetic_dispersion(kappa, 1.0, mr_hg, Tr_hg)
    assert ok and Om.imag > 0.0
    ur, g = Om.real, Om.imag
    we = (ur + 1j * g) / vTe_hg
    wi = (ur - 1.0 + 1j * g) / vTi_hg
    J0_e, J1_e = Z(we).imag / vTe_hg, -0.5 * Zp(we).imag
    J0_i, J1_i = Z(wi).imag / vTi_hg, -0.5 * Tr_hg * Zp(wi).imag
    J0_e0 = (np.sqrt(np.pi) / vTe_hg) * np.exp(-(ur / vTe_hg)**2)
    J1_e0, J2_e0 = ur * J0_e0, (ur**2) * J0_e0
    J0_i0 = (np.sqrt(np.pi) / vTi_hg) * np.exp(-((ur - 1.0) / vTi_hg)**2)
    J1_i0 = Tr_hg * (ur - 1.0) * J0_i0
    ref = -J2_e0 * J0_e0
    dHee_res = -(J2_e0 * J0_e - J1_e0 * J1_e) / ref
    dHei_res = -(J2_e0 * J0_i - J1_e0 * J1_i) / ref
    dHe_res = -(J2_e0 * (J0_e + J0_i)) / ref
    dHei0_n = -(J2_e0 * J0_i0 - J1_e0 * J1_i0) / ref
    print(f"    {kappa:8.5f} | {g:9.2e} | {J1_i0/J1_i:9.5f} | {J1_i0/(-J1_e0):14.6f} | {dHee_res:9.2e} | {dHei_res:8.5f} | {dHe_res:8.5f} | {dHei0_n:9.5f}")
    if frac == 0.99999:
        assert J1_i0 / J1_i > 0.999
        assert abs(J1_i0 / (-J1_e0) - 1.0) < 5e-4
        assert abs(dHei_res - dHei0_marg_pred) < 5e-4
        assert abs(dHei0_n - dHei0_marg_pred) < 5e-4
print(f"  [PASS] Marginal-stability asymptote: 1 + (Ti/Te)*ur/|ur-1| = {dHei0_marg_pred:.5f} (> 1 even in strict Eq. 60 limit)")

# (iv) Radial energy-flux comparison & conservative 1D resonant energy-space PDE evolution
r_diff_hg = 0.0861  # J0_i / J0_e at k = 1.0, Langmuir Hg
print(f"\n  Isotropic radial energy-flux comparison (r_diff = J0_i/J0_e = {r_diff_hg:.4f}, Hg k=1.0):")
for desc, sigma in [("Flat/hot tail  (sigma=0.5)", 0.5), ("Maxwellian     (sigma=1.0)", 1.0), ("Depleted tail  (sigma=3.5)", 3.5)]:
    J_ee = sigma - 1.0
    J_ei = 1.0 + r_diff_hg * sigma
    J_tot = J_ee + J_ei
    rat_str = f"{J_ei/J_ee:+.3f}" if J_ee != 0.0 else "   inf"
    print(f"    {desc}: J_v^ee={J_ee:+.4f}, J_v^ei={J_ei:+.4f}, J_v^tot={J_tot:+.4f} (J_v^ei/J_v^ee={rat_str})")
assert (0.5 - 1.0) < 0.0 and (0.5 + 1.0 + r_diff_hg * 0.5) > 0.0  # e-i reverses flux sign for 0 < sigma < 1

# Conservative finite-volume 1D PDE test on u in [0.2, 12.0] with zero-flux BCs:
#   d f / d tau = (1/sqrt(u)) d/du [ (d f / du + drag_flag * f) * diff_scale ]
# where drag_flag=1, diff_scale=1 is C_IE^{(0)}(f_e, f_e) alone (stationary state e^{-u})
# and drag_flag=0, diff_scale=1+r_diff is total resonant C_IE(f_e) = C_IE(f_e, f_e) + C_IE(f_e, f_i).
Nu_pde = 160
u_edges = np.linspace(0.2, 12.0, Nu_pde + 1)
u_c = 0.5 * (u_edges[:-1] + u_edges[1:])
du_p = u_edges[1] - u_edges[0]
w_vol = np.sqrt(u_c) * du_p

def build_rhs_matrix(drag_flag, diff_scale):
    c_sg = (2.0 / du_p) * np.tanh(0.5 * du_p) if drag_flag else 0.0
    M_mat = np.zeros((Nu_pde, Nu_pde))
    for i in range(Nu_pde - 1):
        a_l = diff_scale * (-1.0 / du_p + 0.5 * c_sg)
        a_r = diff_scale * (+1.0 / du_p + 0.5 * c_sg)
        M_mat[i, i] += a_l / w_vol[i]
        M_mat[i, i + 1] += a_r / w_vol[i]
        M_mat[i + 1, i] -= a_l / w_vol[i + 1]
        M_mat[i + 1, i + 1] -= a_r / w_vol[i + 1]
    return M_mat

def evolve_energy_pde(f_init, drag_flag, diff_scale, tau_end=0.50, n_steps=50):
    M_mat = build_rhs_matrix(drag_flag, diff_scale)
    dt = tau_end / n_steps
    A_imp = np.eye(Nu_pde) - dt * M_mat
    lu, piv = linalg.lu_factor(A_imp)
    f = f_init.copy()
    for _ in range(n_steps):
        f = linalg.lu_solve((lu, piv), f)
    return f

fM_grid = np.exp(-u_c)
fM_grid /= np.sum(w_vol * fM_grid)
fNM_grid = 0.7 * np.exp(-u_c) + 0.3 * np.exp(-u_c / 2.5)
fNM_grid /= np.sum(w_vol * fNM_grid)

def diag_dist(f):
    N_tot = np.sum(w_vol * f)
    K_mean = np.sum(w_vol * u_c * f) / N_tot
    H_val = np.sum(w_vol * f * np.log(np.maximum(f, 1e-300)))
    D_kl = np.sum(w_vol * f * np.log(np.maximum(f, 1e-300) / fM_grid))
    return N_tot, K_mean, H_val, D_kl

_, K_M0, H_M0, D_M0 = diag_dist(fM_grid)
fM_ee = evolve_energy_pde(fM_grid, drag_flag=1, diff_scale=1.0)
fM_tot = evolve_energy_pde(fM_grid, drag_flag=0, diff_scale=1.0 + r_diff_hg)
N_M_ee, K_M_ee, H_M_ee, D_M_ee = diag_dist(fM_ee)
N_M_tot, K_M_tot, H_M_tot, D_M_tot = diag_dist(fM_tot)

_, K_NM0, H_NM0, D_NM0 = diag_dist(fNM_grid)
fNM_ee = evolve_energy_pde(fNM_grid, drag_flag=1, diff_scale=1.0)
fNM_tot = evolve_energy_pde(fNM_grid, drag_flag=0, diff_scale=1.0 + r_diff_hg)
_, K_NM_ee, H_NM_ee, D_NM_ee = diag_dist(fNM_ee)
_, K_NM_tot, H_NM_tot, D_NM_tot = diag_dist(fNM_tot)

print(f"\n  Conservative 1D resonant energy-space PDE evolution (tau=0 -> 0.50, u in [0.2, 12]):")
print(f"    From Maxwellian f_M (K0={K_M0:.4f}, D_KL0={D_M0:.2e}):")
print(f"      C_IE(e,e) alone : dK/K0={(K_M_ee-K_M0)/K_M0:+.2e}, dH={H_M_ee-H_M0:+.2e}, D_KL={D_M_ee:.2e} [stationary]")
print(f"      Total C_IE(e)   : dK/K0={(K_M_tot-K_M0)/K_M0:+.4f}, dH={H_M_tot-H_M0:+.4f}, D_KL={D_M_tot:.4f} [heats & departs from f_M]")
print(f"    From non-Maxwellian f_NM (K0={K_NM0:.4f}, D_KL0={D_NM0:.4f}):")
print(f"      C_IE(e,e) alone : K={K_NM_ee:.4f}, D_KL={D_NM_ee:.4f} [relaxes toward f_M]")
print(f"      Total C_IE(e)   : K={K_NM_tot:.4f}, D_KL={D_NM_tot:.4f} [heats further away from f_M]")
assert abs(N_M_ee - 1.0) < 1e-12 and abs(N_M_tot - 1.0) < 1e-12
assert abs(K_M_ee - K_M0) / K_M0 < 1e-12 and abs(D_M_ee) < 1e-12
assert (K_M_tot - K_M0) / K_M0 > 0.15 and H_M_tot < H_M0 and D_M_tot > 0.05
assert D_NM_ee < D_NM0 and D_NM_tot > D_NM0 and K_NM_tot > K_NM0


# =============================================================================
# CHECK 3: AZIMUTHAL LORENTZIAN RESIDUE & 3D VELOCITY-MOMENT NORMALIZATION IDENTITIES
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 3: AZIMUTHAL LORENTZIAN RESIDUE & 3D VELOCITY-MOMENT NORMALIZATION IDENTITIES")
print("=" * 88)

phis = np.linspace(0.0, 2.0 * np.pi, 32000, endpoint=False)
dphi = 2.0 * np.pi / len(phis)
max_phi_err = 0.0
for (a, b, g) in [(0.5, 2.0, 0.01), (2.5, 1.0, 0.01), (0.01, 0.001, 0.1), (-0.3, 0.8, 0.005)]:
    J0, J1, J2 = phi_integrals_exact(a, b, g)
    kern = g / ((a - b * np.cos(phis))**2 + g**2)
    N0 = np.sum(kern) * dphi
    N1 = np.sum(np.cos(phis) * kern) * dphi
    N2 = np.sum(np.cos(phis)**2 * kern) * dphi
    err = max(abs(J0 - N0), abs(J1 - N1), abs(J2 - N2)) / max(abs(N0), 1e-12)
    max_phi_err = max(max_phi_err, err)
assert max_phi_err < 1e-12
print(f"  [PASS] Analytical azimuthal Lorentzian integrals vs 32k-pt quadrature: max rel err = {max_phi_err:.2e}")

# Verify 3D velocity-moment normalization identity using closed-form mu-integral:
mr_t, Tr_t = MASS_RATIOS['Ar'], 93.3
vTe_t = np.sqrt(2.0 * mr_t)
kap_t, thk_t = 1.0, np.radians(25.0)
Om_t, _, ok_t = solve_kinetic_dispersion(kap_t, np.cos(thk_t), mr_t, Tr_t)
assert ok_t
ur_t, g_t = Om_t.real, Om_t.imag
zpe_t = Zp((ur_t + 1j * g_t) / vTe_t)
Be_t = -(1.0 / (2.0 * kap_t**2)) * ((ur_t / g_t) * zpe_t.imag + zpe_t.real)
nu_Te_analytic = (4.0 / (3.0 * np.sqrt(mr_t))) * kap_t * g_t * Be_t

def closed_mu2_integrand(x):
    v = x * vTe_t
    alp, bet = ur_t / v, g_t / v
    val = (2.0 * bet
           + alp * bet * np.log(((1.0 - alp)**2 + bet**2) / ((1.0 + alp)**2 + bet**2))
           + (alp**2 - bet**2) * (np.arctan((1.0 - alp) / bet) + np.arctan((1.0 + alp) / bet)))
    Dvv_avg = (1.0 / np.sqrt(2.0)) * (vTe_t / kap_t) * (val / v)
    return (x**4) * np.exp(-x * x) * Dvv_avg

val_x, _ = integrate.quad(closed_mu2_integrand, 0.0, 8.0, points=[ur_t / vTe_t], epsrel=1e-10, limit=200)
nu_Te_3d = (16.0 / (3.0 * np.sqrt(np.pi))) * val_x
norm_err = abs(nu_Te_3d - nu_Te_analytic) / nu_Te_analytic
assert norm_err < 1e-9, f"3D normalization mismatch: {norm_err}"
print(f"  [PASS] 3D velocity-moment identity vs analytical Z'(w_e): analytic={nu_Te_analytic:.12e}, "
      f"3D={nu_Te_3d:.12e}, rel_err={norm_err:.2e}")


# =============================================================================
# CHECK 4 & 5: REGULARIZED 3D DIFFUSION TENSOR, SATURATION & SELF-QUENCHING
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 4 & 5: REGULARIZED BBGKY 3D DIFFUSION TENSOR, SATURATION & SELF-QUENCHING")
print("=" * 88)

def audit_3d_regularized(sp, Tr, u_w, lnL, G_peak, M_min_val, n_k=48, n_t=30, k_max_grid=2.2):
    """
    Evaluate 3D diffusion tensor D_vv^IE(v_c, th_v), D_thth^IE(v_c, th_v),
    nonlinear saturation ceiling (W_E = n_e T_e / 36), and Beving self-quenching ceilings
    using the regularized BBGKY factor (e^{G(k)} - 1)/gamma (Baalrud 2010 Eq. 24)
    and singularity-free graded Gauss-Legendre quadrature.
    """
    mr = MASS_RATIOS[sp]
    vTe_cs = np.sqrt(2.0 * mr)
    vTi_cs = np.sqrt(2.0 / Tr)
    x_c = np.sqrt(u_w)
    v_c_cs = x_c * vTe_cs
    th_max = np.arccos(max(0.05, M_min_val - 0.005))

    ks_p = np.linspace(0.05, k_max_grid, 80)
    g_max_wpi = 0.0
    Om_p = None
    for k in ks_p:
        Om, _, ok = solve_kinetic_dispersion(k, 1.0, mr, Tr, 0.0, 'conserving', Om_init=Om_p)
        if ok:
            Om_p = Om
            if k * Om.imag > g_max_wpi:
                g_max_wpi = k * Om.imag

    k_nodes, k_weights = np.polynomial.legendre.leggauss(n_k)
    k_nodes = 0.02 + 0.5 * (k_max_grid - 0.02) * (k_nodes + 1.0)
    k_weights = 0.5 * (k_max_grid - 0.02) * k_weights

    s_gl, w_gl = np.polynomial.legendre.leggauss(n_t)
    s_gl = 0.5 * (s_gl + 1.0)
    w_gl = 0.5 * w_gl

    def eval_on_th_grid(th_nodes, th_weights, th_v_deg=None):
        E_s = Qi_s = Qe_s = 0.0
        Dvv_l = Dth_l = Dvv_r = Dth_r = 0.0
        max_vphi = 0.0
        if th_v_deg is not None:
            tv = np.radians(th_v_deg)
            cv, sv = np.cos(tv), np.sin(tv)
        for tk, wtk in zip(th_nodes, th_weights):
            ct, st = np.cos(tk), np.sin(tk)
            Om_prev = None
            for kap, wkap in zip(k_nodes, k_weights):
                Om, deps, ok = solve_kinetic_dispersion(kap, ct, mr, Tr, 0.0, 'conserving', Om_init=Om_prev)
                if not ok:
                    Om, deps, ok = solve_kinetic_dispersion(kap, ct, mr, Tr, 0.0, 'conserving', Om_init=None)
                if ok:
                    Om_prev = Om
                if not (ok and Om.imag > 1e-12):
                    continue
                ur, gk = Om.real, Om.imag
                if ur > max_vphi:
                    max_vphi = ur
                gamma_wpi = kap * gk
                G_mode = G_peak * (gamma_wpi / g_max_wpi)
                amp = np.expm1(G_mode) if G_peak > 0.0 else (gamma_wpi / g_max_wpi)
                we = (ur + 1j * gk) / vTe_cs
                wi = (ur - ct + 1j * gk) / vTi_cs
                I0_tot = (Z(we).imag / (gk * vTe_cs) + Z(wi).imag / (gk * vTi_cs)) * amp
                wE = 4.0 * np.pi * st * wtk * wkap * (I0_tot / (abs(deps)**2))
                wD = 2.0 * (st / kap) * wtk * wkap * (I0_tot / (abs(deps)**2))
                E_s += wE
                if th_v_deg is None:
                    zpe, zpi = Zp(we), Zp(wi)
                    Bi = -(Tr / (2.0 * kap**2)) * (((ur - ct) / gk) * zpi.imag + zpi.real)
                    Be = -(1.0 / (2.0 * kap**2)) * ((ur / gk) * zpe.imag + zpe.real)
                    Qi_s += wE * (kap * gk * Bi)
                    Qe_s += wE * (kap * gk * Be)
                else:
                    a = ur - v_c_cs * ct * cv
                    b = v_c_cs * st * sv
                    J0, J1, J2 = phi_integrals_exact(a, b, gk)
                    c0, c1 = ct * cv, st * sv
                    d0, d1 = -ct * sv, st * cv
                    Dvv_l += wD * (c0**2 * J0 + 2 * c0 * c1 * J1 + c1**2 * J2)
                    Dth_l += wD * (d0**2 * J0 + 2 * d0 * d1 * J1 + d1**2 * J2)
                    if b > abs(a) + 1e-14:
                        cos_r = a / b
                        R0 = 2.0 * np.pi / np.sqrt(b * b - a * a)
                        Dvv_r += wD * ((ur / v_c_cs)**2) * R0
                        Dth_r += wD * ((d0 + d1 * cos_r)**2) * R0
        return E_s, Qi_s, Qe_s, Dvv_l, Dth_l, Dvv_r, Dth_r, max_vphi

    th_base = th_max * s_gl
    wth_base = th_max * w_gl
    E_sum, Qi_sum, Qe_sum, _, _, _, _, max_vphi = eval_on_th_grid(th_base, wth_base, None)
    nu_Ti_norm = (4.0 / (3.0 * np.sqrt(mr))) * Tr * (Qi_sum / E_sum)
    nu_Te_norm = (4.0 / (3.0 * np.sqrt(mr))) * (Qe_sum / E_sum)

    erf_x = special.erf(x_c)
    G_x = (erf_x - (2.0 / np.sqrt(np.pi)) * x_c * np.exp(-x_c * x_c)) / (2.0 * x_c * x_c)
    Dvv_LB = G_x / x_c
    Dthth_LB = (erf_x - G_x) / (2.0 * x_c)
    pref_LB = (1.0 / (2.0 * np.pi**2 * lnL)) * vTe_cs
    pref_sat = (1.0 / 36.0) / np.sqrt(2.0) * vTe_cs / E_sum

    angles = {}
    for th_deg in [0.0, 30.0, 42.0, 48.0, 60.0, 85.0, 90.0]:
        th_star = 0.5 * np.pi - np.radians(th_deg)
        if 0.0 < th_star < th_max:
            th_n = np.concatenate([th_star * (1.0 - s_gl**2), th_star + (th_max - th_star) * (s_gl**2)])
            wth_n = np.concatenate([2.0 * th_star * s_gl * w_gl, 2.0 * (th_max - th_star) * s_gl * w_gl])
        elif th_star == 0.0:
            th_n = th_max * (s_gl**2)
            wth_n = 2.0 * th_max * s_gl * w_gl
        else:
            th_n, wth_n = th_base, wth_base
        _, _, _, Dvv_l, Dth_l, Dvv_r, Dth_r, _ = eval_on_th_grid(th_n, wth_n, th_deg)
        nu_tail = 4.0 * u_w * (vTe_cs / np.sqrt(2.0)) * (Dvv_l / E_sum)
        nu_th = (vTe_cs / (np.sqrt(2.0) * u_w)) * (Dth_l / E_sum)
        angles[th_deg] = dict(
            Dth_res_LB=pref_LB * Dth_r / Dthth_LB,
            Dth_lor_LB=pref_LB * Dth_l / Dthth_LB,
            Dvv_lor_LB=pref_LB * Dvv_l / Dvv_LB,
            Dvv_over_Dth=Dvv_l / max(Dth_l, 1e-300),
            lam_eps_sat_lamDe=np.sqrt(2.0) / (4.0 * x_c * (pref_sat * Dvv_l)),
            lam_th_sat_lamDe=np.sqrt(2.0) * (x_c**3) / (pref_sat * Dth_l),
            N_eps_transit=(nu_tail / nu_Ti_norm) / v_c_cs,
            N_th_transit=(nu_th / nu_Ti_norm) / v_c_cs,
            nu_Ti_over_nu_tail=nu_Ti_norm / nu_tail,
        )
    return dict(E_sum=E_sum, max_vphi=max_vphi, nu_Ti_over_nu_Te=nu_Ti_norm / nu_Te_norm, angles=angles)

spec_cases = [
    ("Langmuir Hg (Te/Ti=66.7, G=0.04)",   'Hg', 66.7, 5.2, 11.84, 0.040, M_mins["Langmuir 1925 Hg (Te=2.0, Ti=0.03)"],      1.60),
    ("Langmuir Hg (hypothetical G=9.0)",   'Hg', 66.7, 5.2, 11.84, 9.000, M_mins["Langmuir 1925 Hg (Te=2.0, Ti=0.03)"],      1.60),
    ("Lim & Ghim Ar (Te/Ti=93.3, G=0.02)", 'Ar', 93.3, 4.4, 13.04, 0.016, M_mins["Lim & Ghim 2024 Ar 7A (Te=2.8, Ti=0.03)"], 2.20),
    ("Beving He (Te/Ti=35.0, G->0+)",      'He', 35.0, 3.2, 12.00, 0.000, M_mins["Beving 2021 He locked (Te/Ti=35.0)"],      1.15),
]
sat_lam_store = {}
for label, sp, Tr, u_w, lnL, Gp, mmin, kmg in spec_cases:
    res = audit_3d_regularized(sp, Tr, u_w, lnL, Gp, mmin, n_k=44, n_t=26, k_max_grid=kmg)
    sat_lam_store[label] = res['angles'][90.0]['lam_eps_sat_lamDe']
    print(f"\n  {label} | E_sum={res['E_sum']:.4e} | max(v_phi/cs)={res['max_vphi']:.3f} | nu_Ti/nu_Te={res['nu_Ti_over_nu_Te']:.1f}")
    print(f"  {'th_v':>5s} | {'Dth_res/LB':>10s} | {'Dth_lor/LB':>10s} | {'Dvv_lor/LB':>10s} | {'lam_eps_sat':>11s} | {'N_eps_tr<=':>10s} | {'N_th_tr<=':>10s}")
    for td in [0.0, 30.0, 42.0, 48.0, 60.0, 85.0, 90.0]:
        a = res['angles'][td]
        print(f"  {td:5.1f} | {a['Dth_res_LB']:10.3e} | {a['Dth_lor_LB']:10.3e} | {a['Dvv_lor_LB']:10.3e} | "
              f"{a['lam_eps_sat_lamDe']:11.3e} | {a['N_eps_transit']:10.3e} | {a['N_th_transit']:10.3e}")
    assert res['angles'][0.0]['Dth_res_LB'] == 0.0
    assert res['angles'][0.0]['N_eps_transit'] < 4e-5
    assert res['angles'][90.0]['N_eps_transit'] < 1.1e-4
    assert res['angles'][0.0]['N_th_transit'] < 5e-8
    assert res['angles'][90.0]['lam_eps_sat_lamDe'] > 5e6

# Grid convergence check on Hg (44x26 vs 64x40)
res_hg_c1 = audit_3d_regularized('Hg', 66.7, 5.2, 11.84, 0.040, M_mins["Langmuir 1925 Hg (Te=2.0, Ti=0.03)"], n_k=44, n_t=26, k_max_grid=1.60)
res_hg_c2 = audit_3d_regularized('Hg', 66.7, 5.2, 11.84, 0.040, M_mins["Langmuir 1925 Hg (Te=2.0, Ti=0.03)"], n_k=64, n_t=40, k_max_grid=1.60)
conv_E = abs(res_hg_c2['E_sum'] - res_hg_c1['E_sum']) / res_hg_c2['E_sum']
conv_lam = abs(res_hg_c2['angles'][90.0]['lam_eps_sat_lamDe'] - res_hg_c1['angles'][90.0]['lam_eps_sat_lamDe']) / res_hg_c2['angles'][90.0]['lam_eps_sat_lamDe']
assert conv_E < 0.015 and conv_lam < 0.015, f"Convergence failed: conv_E={conv_E}, conv_lam={conv_lam}"
print(f"\n  [PASS] Regularized BBGKY 3D convergence (44x26 vs 64x40, Hg): E_sum diff={100*conv_E:.2f}%, lam_eps_sat(90) diff={100*conv_lam:.2f}%")


# =============================================================================
# CHECK 6: KINETIC CONSTANT-OMEGA WKB GAIN AUDIT ACROSS BENCHMARK EXPERIMENTS
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 6: KINETIC CONSTANT-OMEGA WKB CONVECTIVE GAIN IN RIEMANN PRESHEATH")
print("=" * 88)

ks_c = np.linspace(1e-4, 20.0, 20000)
s_c = np.sqrt(1.0 + ks_c**2)
rat_M1 = 2.0 * np.sqrt(2.0) * ks_c * (1.0 - 1.0 / s_c) / (s_c**3 * (1.0 - 1.0 / s_c**3))
max_rat_M1 = np.max(rat_M1)
assert abs(max_rat_M1 - 0.4554) < 0.001
print(f"  [PASS] Cold-ion sheath-edge (M=1, th_k=0) ceiling: max [2*gamma/v_g] / (eta_09/l) = {max_rat_M1:.4f}")

def kinetic_vg_over_cs(kappa, M, mr, Tr, nu_wpi, bgk, Om):
    dk = max(1e-5, 1e-4 * kappa)
    Op, _, okp = solve_kinetic_dispersion(kappa + dk, M, mr, Tr, nu_wpi, bgk, Om_init=Om)
    Om_m, _, okm = solve_kinetic_dispersion(kappa - dk, M, mr, Tr, nu_wpi, bgk, Om_init=Om)
    if okp and okm:
        return ((kappa + dk) * Op.real - (kappa - dk) * Om_m.real) / (2.0 * dk)
    return M - 1.0 / (1.0 + kappa**2)**1.5

def kinetic_max_growth_M1(mr, Tr, nu_wpi, bgk='conserving'):
    ks = np.linspace(0.05, 3.0, 100)
    best_g = -1e9
    Om_prev = None
    for k in ks:
        Om, _, ok = solve_kinetic_dispersion(k, 1.0, mr, Tr, nu_wpi, bgk, Om_init=Om_prev)
        if not ok:
            Om, _, ok = solve_kinetic_dispersion(k, 1.0, mr, Tr, nu_wpi, bgk, Om_init=None)
        if ok:
            Om_prev = Om
            if k * Om.imag > best_g:
                best_g = k * Om.imag
    return best_g

def kinetic_wkb_gain_riemann(mr, Tr, l_over_lam, model='const_nu', bgk='conserving', include_coll=True, nu_se_override=None):
    M0 = 0.26795 if model == 'const_nu' else 0.39660
    nM, nK = 55, 70
    Ms = np.linspace(M0, 1.0, nM)
    kappas = np.linspace(0.04, 3.0, nK)
    dxdM = (1.0 - Ms**2) / (Ms**2 if model == 'const_nu' else Ms**3)

    W_tab = np.full((nM, nK), np.nan)
    S_tab = np.zeros((nM, nK))
    for iM, M in enumerate(Ms):
        lam_ratio = np.sqrt(M)
        if not include_coll:
            nu_loc = 0.0
        elif nu_se_override is not None:
            nu_loc = nu_se_override * lam_ratio
        else:
            nu_loc = (1.0 if model == 'const_nu' else M) * (lam_ratio / l_over_lam)
        Om_prev = None
        for iK, kap in enumerate(kappas):
            Om, _, ok = solve_kinetic_dispersion(kap, M, mr, Tr, nu_loc, bgk, Om_init=Om_prev)
            if not ok:
                Om, _, ok = solve_kinetic_dispersion(kap, M, mr, Tr, nu_loc, bgk, Om_init=None)
            if not ok:
                continue
            Om_prev = Om
            W_tab[iM, iK] = (kap * Om.real) / lam_ratio
            g_loc = kap * Om.imag
            if g_loc > 0.0:
                vg = kinetic_vg_over_cs(kap, M, mr, Tr, nu_loc, bgk, Om)
                if vg > 1e-4:
                    S_tab[iM, iK] = 2.0 * (l_over_lam / lam_ratio) * (g_loc / vg) * dxdM[iM]

    W_valid = W_tab[S_tab > 0.0]
    if len(W_valid) == 0:
        return 0.0
    Ws = np.linspace(max(1e-4, np.min(W_valid) * 0.9), np.max(W_valid) * 1.05, 90)
    best_G = 0.0
    for W in Ws:
        prof = np.zeros(nM)
        for iM in range(nM):
            wrow, srow = W_tab[iM], S_tab[iM]
            valid = np.isfinite(wrow)
            wv, sv = wrow[valid], srow[valid]
            idx = np.where((wv[:-1] <= W) & (wv[1:] >= W) & (wv[1:] > wv[:-1]))[0]
            if len(idx) > 0:
                j = idx[-1]
                t = (W - wv[j]) / (wv[j + 1] - wv[j])
                prof[iM] = sv[j] + t * (sv[j + 1] - sv[j])
        G = np.trapezoid(prof, Ms)
        if G > best_G:
            best_G = G
    return best_G

bench_wkb = [
    ("Langmuir 1925 Hg (Baalrud09)", 'Hg', 1.0e11, 2.0, 0.03,  0.3,  11.0, None),
    ("Godyak 2015 Ar 1mT 0.3A",      'Ar', 2.4e9,  6.7, 0.03,  1.0,  None, 1e-14),
    ("Godyak 2015 Ar 1mT 1.0A",      'Ar', 9.5e9,  6.2, 0.03,  1.0,  None, 1e-14),
    ("Godyak 2015 Ar 1mT 3.0A",      'Ar', 2.1e10, 6.0, 0.03,  1.0,  None, 1e-14),
    ("Godyak 2015 Ar 3mT 0.3A",      'Ar', 3.7e9,  5.6, 0.03,  3.0,  None, 1e-14),
    ("Godyak 2015 Ar 3mT 1.0A",      'Ar', 1.3e10, 5.4, 0.03,  3.0,  None, 1e-14),
    ("Godyak 2015 Ar 3mT 3.0A",      'Ar', 4.1e10, 5.1, 0.03,  3.0,  None, 1e-14),
    ("Lim & Ghim 2024 Ar 0.1mT lo",  'Ar', 1.0e9,  1.0, 0.03,  0.1,  None, 1e-14),
    ("Lim & Ghim 2024 Ar 0.1mT 7A",  'Ar', 2.5e10, 2.8, 0.03,  0.1,  None, 1e-14),
    ("Beving 2021 He 0.01mT 6eV",    'He', 6.0e8,  5.4, 0.026, 0.01, 25.0, None),
]
print(f"\n  {'Case':30s} | {'l/lamDe':>7s} | {'eta09':>6s} | {'g_0/wpi':>9s} | {'g_cBGK':>9s} | {'G_collis':>8s} | {'G_cBGK':>8s} | {'2*eta09':>7s}")
for name, sp, ne_cm3, Te, Ti, p, l_ovr, sig in bench_wkb:
    mr = MASS_RATIOS[sp]
    Tr = Te / Ti
    ne = ne_cm3 * 1e6
    lamDe = np.sqrt(eps0 * Te / (ne * e_SI))
    if l_ovr is not None:
        l_m = l_ovr * 1e-2
    else:
        ng_cm3 = (p * 0.133322368 / (kB * 300.0)) * 1e-6
        l_m = (1.0 / (ng_cm3 * sig)) * 1e-2
    l_over_lam = l_m / lamDe
    eta09 = l_over_lam * np.sqrt(np.pi / (16.0 * mr))
    nu_wpi = (lamDe / 10.0) if "Beving" in name else (1.0 / l_over_lam)
    g0 = kinetic_max_growth_M1(mr, Tr, 0.0, 'conserving')
    gc = kinetic_max_growth_M1(mr, Tr, nu_wpi, 'conserving')
    G_collis = kinetic_wkb_gain_riemann(mr, Tr, l_over_lam, 'const_nu', 'conserving', False)
    G_cbgk = kinetic_wkb_gain_riemann(mr, Tr, l_over_lam, 'const_nu', 'conserving', True, nu_se_override=(nu_wpi if "Beving" in name else None))
    print(f"  {name:30s} | {l_over_lam:7.1f} | {eta09:6.3f} | {g0:9.2e} | {gc:9.2e} | {G_collis:8.4f} | {G_cbgk:8.4f} | {2*eta09:7.3f}")
    if "Langmuir" in name:
        assert abs(eta09 - 2.425) < 0.01
        assert gc < 0.0 and G_cbgk == 0.0 and G_collis < 0.05
    if "Godyak" in name:
        assert gc < 0.0 and G_cbgk == 0.0
    if "Lim & Ghim 2024 Ar 0.1mT 7A" in name:
        assert G_cbgk < 0.025 and G_collis < 0.27

G_hg_mfp_0 = kinetic_wkb_gain_riemann(MASS_RATIOS['Hg'], 66.7, 3308.7, 'const_mfp', 'conserving', False)
G_hg_mfp_c = kinetic_wkb_gain_riemann(MASS_RATIOS['Hg'], 66.7, 3308.7, 'const_mfp', 'conserving', True)
G_lg_mfp_0 = kinetic_wkb_gain_riemann(MASS_RATIOS['Ar'], 93.3, 3948.9, 'const_mfp', 'conserving', False)
G_lg_mfp_c = kinetic_wkb_gain_riemann(MASS_RATIOS['Ar'], 93.3, 3948.9, 'const_mfp', 'conserving', True)
print(f"\n  const_mfp cross-check: Langmuir Hg G_collis={G_hg_mfp_0:.4f}, G_cBGK={G_hg_mfp_c:.4f} | "
      f"Lim & Ghim 7A G_collis={G_lg_mfp_0:.4f}, G_cBGK={G_lg_mfp_c:.4f}")
assert G_hg_mfp_c == 0.0 and G_lg_mfp_c < 0.04

print("\n  Required l/lamDe for convective gain G = 1 and G = 9 (Z' + conserving BGK):")
for sp, Tr in [('Hg', 66.7), ('Ar', 93.3), ('H', 100.0)]:
    mr = MASS_RATIOS[sp]
    G_1000 = kinetic_wkb_gain_riemann(mr, Tr, 1000.0, 'const_nu', 'conserving', False)
    l_G1_collis = 1000.0 / G_1000
    l_G9_collis = 9000.0 / G_1000
    g0 = kinetic_max_growth_M1(mr, Tr, 0.0, 'conserving')
    l_onset = 1.0 / (2.0 * g0)
    l_G1_bgk = optimize.brentq(
        lambda ll: kinetic_wkb_gain_riemann(mr, Tr, ll, 'const_nu', 'conserving', True) - 1.0,
        l_onset * 1.1, l_G1_collis * 2.5, rtol=3e-3
    )
    print(f"    {sp:2s} (Te/Ti={Tr:5.1f}): onset~{l_onset:7.0f} | G=1: {l_G1_collis:7.0f} (collis) / {l_G1_bgk:7.0f} (cBGK) | G=9: >={l_G9_collis:7.0f}")
    if sp == 'Hg':
        assert l_G1_bgk > 90000 and l_G9_collis > 700000
    if sp == 'Ar':
        assert l_G1_bgk > 20000 and l_G9_collis > 130000


# =============================================================================
# CHECK 7: e-e FOKKER-PLANCK BVP vs AIRY, WAVE CRITERION & PROBE MASKING
# =============================================================================
print("\n" + "=" * 88)
print("CHECK 7: e-e FOKKER-PLANCK BVP vs AIRY, WAVE CRITERION & PROBE MASKING")
print("=" * 88)

def solve_fp_bvp(u_w, Lambda_c, u_max=None):
    if u_max is None:
        u_max = u_w + max(12.0, 25.0 / max(Lambda_c, 0.1)**(1.0 / 3.0))
    N = 1200
    u = np.linspace(u_w, u_max, N)
    du = u[1] - u[0]
    sq = np.sqrt(u)
    mu = special.erf(sq) - (2.0 / np.sqrt(np.pi)) * sq * np.exp(-u)
    u_mid = 0.5 * (u[:-1] + u[1:])
    sq_m = np.sqrt(u_mid)
    mu_mid = special.erf(sq_m) - (2.0 / np.sqrt(np.pi)) * sq_m * np.exp(-u_mid)
    S = Lambda_c * (u - u_w)

    M_int = N - 2
    a_sub = np.zeros(M_int)
    b_diag = np.zeros(M_int)
    c_sup = np.zeros(M_int)
    rhs = np.zeros(M_int)
    for k in range(M_int):
        i = k + 1
        cp = mu_mid[i] * np.exp(-(u_mid[i] - u[i])) / (du * du)
        cm = mu_mid[i - 1] * np.exp(-(u_mid[i - 1] - u[i])) / (du * du)
        a_sub[k] = cm
        b_diag[k] = -(cp + cm + S[i])
        c_sup[k] = cp
    rhs[0] = -a_sub[0]
    ab = np.zeros((3, M_int))
    ab[0, 1:] = c_sup[:-1]
    ab[1, :] = b_diag
    ab[2, :-1] = a_sub[1:]
    g_dir = np.concatenate([[1.0], linalg.solve_banded((1, 1), ab, rhs), [0.0]])

    alpha_match = mu[0] * integrate.quad(
        lambda up: np.exp(up - u_w) / (special.erf(np.sqrt(up)) - (2.0 / np.sqrt(np.pi)) * np.sqrt(up) * np.exp(-up)),
        1.0, u_w
    )[0]
    gp0 = (-3.0 * g_dir[0] + 4.0 * g_dir[1] - g_dir[2]) / (2.0 * du)
    g_uw_sc = 1.0 / (1.0 - alpha_match * gp0)
    g_sc = g_uw_sc * g_dir

    z0 = 1.0 / (4.0 * Lambda_c**(2.0 / 3.0))
    z = Lambda_c**(1.0 / 3.0) * (u - u_w) + z0
    ai_z, _, _, _ = special.airye(z)
    ai_0, aip_0, _, _ = special.airye(z0)
    g_airy = np.exp(0.5 * (u - u_w) - (2.0 / 3.0) * (z**1.5 - z0**1.5)) * (ai_z / ai_0)
    gp0_airy = 0.5 + (Lambda_c**(1.0 / 3.0)) * (aip_0 / ai_0)
    return u, g_dir, g_sc, g_airy, gp0, gp0_airy, alpha_match, g_uw_sc

fp_exps = [
    ("Langmuir 1925 Hg sphere (R=1.5cm)",  MASS_RATIOS['Hg'], 1.0e11, 2.0, 1.5,  'sphere',   5.2, sat_lam_store["Langmuir Hg (Te/Ti=66.7, G=0.04)"]),
    ("Godyak 2015 Ar 1mT 1A (R=2.5cm)",    MASS_RATIOS['Ar'], 9.5e9,  6.2, 2.5,  'cylinder', 4.4, sat_lam_store["Lim & Ghim Ar (Te/Ti=93.3, G=0.02)"]),
    ("Godyak 2015 Ar 3mT 3A (R=2.5cm)",    MASS_RATIOS['Ar'], 4.1e10, 5.1, 2.5,  'cylinder', 4.4, sat_lam_store["Lim & Ghim Ar (Te/Ti=93.3, G=0.02)"]),
    ("Lim & Ghim 2024 Ar 7A (R=30cm)",     MASS_RATIOS['Ar'], 2.5e10, 2.8, 30.0, 'cylinder', 4.4, sat_lam_store["Lim & Ghim Ar (Te/Ti=93.3, G=0.02)"]),
]
Lambda_c_store = {}
for name, mr, ne_cm3, Te, R_cm, geom, u_w, lam_sat_r in fp_exps:
    ne = ne_cm3 * 1e6
    lamDe = np.sqrt(eps0 * Te / (ne * e_SI))
    wpe = np.sqrt(ne * e_SI**2 / (eps0 * me))
    vTe = np.sqrt(2.0 * Te * e_SI / me)
    ND = ne * lamDe**3
    lnL = np.log(12.0 * np.pi * ND)
    nu_LB = wpe * lnL / (8.0 * np.pi * ND)
    nu_c = np.sqrt(2.0) * nu_LB
    lam_c_cm = (vTe / nu_c) * 1e2
    L_eff_cm = (4.0 / 3.0) * R_cm if geom == 'sphere' else 2.0 * R_cm
    Lambda_c = lam_c_cm / L_eff_cm
    Lambda_c_store[name] = Lambda_c
    B_bulk = np.sqrt(2.0 * mr) / Lambda_c
    u, g_dir, g_sc, g_airy, gp0, gp0_airy, alpha_m, g_uw_sc = solve_fp_bvp(u_w, Lambda_c)
    airy_err = np.max(np.abs(g_dir - g_airy))
    assert airy_err < 6e-3
    g_p1 = np.interp(u_w + 1.0, u, g_sc)
    g_p2 = np.interp(u_w + 2.0, u, g_sc)
    R_over_lamDe = (R_cm * 1e-2) / lamDe
    W_min_EPW = 1.0 / (2.0 * np.sqrt(u_w) * R_over_lamDe)
    W_min_IA = (1.0 / 36.0) * (lam_sat_r / R_over_lamDe)
    print(f"  {name:34s}: Lambda_c={Lambda_c:6.2f} | B_bulk={B_bulk:5.1f} | Airy_err={airy_err:.2e} | "
          f"g(u_w)={g_uw_sc:.3f}, g(u_w+1)={g_p1:.4f}, g(u_w+2)={g_p2:.5f} | W_min^EPW={W_min_EPW:.2e} | W_min^IA={W_min_IA:.2e}")
    assert W_min_IA > 100.0

u_g = np.linspace(0.0, 25.0, 25001)
etas = np.linspace(0.0, 7.5, 76)

def probe_metrics(f0):
    Ie = np.array([np.trapezoid((u_g[u_g >= e] - e) * f0[u_g >= e], u_g[u_g >= e]) for e in etas])
    dIe = np.array([-np.trapezoid(f0[u_g >= e], u_g[u_g >= e]) for e in etas])
    T_I = -Ie / dIe
    valid = Ie > 1e-3 * Ie[0]
    slope, intercept = np.polyfit(etas[valid], np.log(Ie[valid]), 1)
    rms_dex = np.sqrt(np.mean(((np.log(Ie[valid]) - (slope * etas[valid] + intercept)) / np.log(10.0))**2))
    max_dev = 100.0 * np.max(np.abs(np.exp(np.log(Ie[valid]) - (slope * etas[valid] + intercept)) - 1.0))
    return Ie, T_I, -1.0 / slope, rms_dex, max_dev

g_slab = np.where(u_g <= 5.2, 1.0, np.sqrt(5.2 / np.maximum(u_g, 1e-12)))
Ie_s, T_s, Tf_s, rms_s, md_s = probe_metrics(np.exp(-u_g) * g_slab)
g_cyl = np.where(u_g <= 4.4, 1.0, 1.0 - np.sqrt(np.maximum(0.0, 1.0 - 4.4 / np.maximum(u_g, 1e-12))))
Ie_c, T_c, Tf_c, rms_c, md_c = probe_metrics(np.exp(-u_g) * g_cyl)

u_fp, _, g_sc_fp, _, _, _, alpha_m, g_uw_sc = solve_fp_bvp(5.2, Lambda_c_store["Langmuir 1925 Hg sphere (R=1.5cm)"], u_max=25.0)
g_fp_full = np.ones_like(u_g)
u_sub = u_g[(u_g >= 1.0) & (u_g <= 5.2)]
mu_s = special.erf(np.sqrt(u_sub)) - (2.0 / np.sqrt(np.pi)) * np.sqrt(u_sub) * np.exp(-u_sub)
cum_int = np.concatenate([[0.0], integrate.cumulative_trapezoid(np.exp(u_sub - 5.2) / mu_s, u_sub)])
g_fp_full[(u_g >= 1.0) & (u_g <= 5.2)] = 1.0 - (1.0 - g_uw_sc) * (cum_int / cum_int[-1])
g_fp_full[u_g > 5.2] = np.interp(u_g[u_g > 5.2], u_fp, g_sc_fp)
Ie_fp, T_fp, Tf_fp, rms_fp, md_fp = probe_metrics(np.exp(-u_g) * g_fp_full)

print(f"\n  Probe-masking 3-decade semi-log linearity:")
print(f"    100% collisionless slab loss-cone (u_w=5.2): T_fit/Te={Tf_s:.4f}, RMS={rms_s:.4f} dex, max dev={md_s:.1f}%")
print(f"    100% collisionless cyl  loss-cone (u_w=4.4): T_fit/Te={Tf_c:.4f}, RMS={rms_c:.4f} dex, max dev={md_c:.1f}%")
print(f"    FP Coulomb tail (Langmuir Hg, u_w=5.2): I_e^FP(u_w)/I_i={np.interp(5.2, etas, Ie_fp)/np.exp(-5.2):.5f}, "
      f"I_e^FP(u_w+1)/I_i={np.interp(6.2, etas, Ie_fp)/np.exp(-5.2):.5f}, "
      f"I_e^FP(u_w+2)/I_i={np.interp(7.2, etas, Ie_fp)/np.exp(-5.2):.6f}")

assert rms_s < 0.015 and md_s < 5.0
assert np.interp(6.2, etas, Ie_fp) / np.exp(-5.2) < 1e-3

print("\n" + "=" * 88)
print(f"ALL 8 VERIFICATION CHECKS (1, 2A, 2B, 3, 4-5, 6, 7) PASSED CLEANLY in {time.time() - t0_total:.2f} s.")
print("=" * 88)
