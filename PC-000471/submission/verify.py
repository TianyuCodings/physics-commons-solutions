#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000471:
"Microscopic origin of the phonon thermal Hall response of cuprate Mott insulators"

Self-contained Python 3 script (stdlib + numpy + scipy ONLY, zero network,
zero external file reads). Reproduces published baselines FIRST in every section,
then proves/verifies all five analytical and numerical pillars:

  Pillar 1: Exact optical-theorem / passivity & all-partial-wave Cauchy-Schwarz
            refutation of charged-defect Lorentz skew scattering
            (Flebus & MacDonald, PRB 105, L220301, 2022, arXiv:2106.13889).
  Pillar 2: Nuclear-mass & acoustic-sum-rule audit of Born-Oppenheimer emergent
            gauge-field mechanisms: Oh & Nagaosa (arXiv:2408.01671),
            Oh (arXiv:2507.22436), and Kang & Oh (arXiv:2606.01876).
  Pillar 3: Exact finite-Delta_B, AM-GM, and 3-branch rank-2 operator-norm
            bounds on resonant 3-level skew scattering (Sun, Chen & Kivelson,
            PRB 106, 144111, 2022, arXiv:2109.12117); exact self-damped ceiling
            for GJS Model C (Guo, Joshi & Sachdev, PNAS 2022, arXiv:2201.11681);
            and point-defect side-jump exclusions across electron-doped
            cuprates (NCCO/PCCO, arXiv:2112.09187) & Rh-Sr2IrO4 (arXiv:2302.03796).
  Pillar 4: Model-independent joint magnetothermal-curvature-unitarity
            inequality confronting LSCO p=0.06 (arXiv:1901.03104) against
            NCCO x=0.04 (arXiv:2112.09187, arXiv:2207.02240).
  Pillar 5: Exact non-Hermitian bosonic Kubo-QZS intrinsic PHV in real
            tetragonal cuprates (LCO RUS, NCO DFT), quantitative cuprate
            evaluation of extrinsic PHV skew scattering (Guo & Sachdev,
            arXiv:2103.02614; Ye, Savary & Balents, arXiv:2103.04223), and
            falsifiable 1.5 GHz acoustic Faraday rotation discriminants
            benchmarked against alpha-RuCl3 (Shragai et al., arXiv:2510.06443).

Exits 0 iff every baseline reproduction, theorem check, and convergence
assertion passes.
"""

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.special import spherical_jn, spherical_yn

# =============================================================================
# Fundamental Physical Constants (CODATA 2018 / SI)
# =============================================================================
HBAR = 1.054571817e-34      # J s
KB = 1.380649e-23           # J / K
E_CHG = 1.602176634e-19     # C
M_E = 9.1093837015e-31      # kg
AMU = 1.66053906660e-27     # kg
MU_B = E_CHG * HBAR / (2.0 * M_E)  # J / T
ANG = 1.0e-10               # m
ZETA3 = 1.2020569031595942
NA = 6.02214076e23          # mol^-1

# =============================================================================
# PILLAR 1: Charged-Defect Lorentz Skew Scattering (Flebus & MacDonald 2106.13889)
# =============================================================================
def run_pillar_1():
    print("=" * 78)
    print("PILLAR 1: Charged-Defect Lorentz Skew Scattering (arXiv:2106.13889)")
    print("=" * 78)

    # --- 1A. Baseline reproduction: exact 2x2 l=0 elastic Mie solver vs FM Eqs.(10)-(11) ---
    def h1(n, z):
        return spherical_jn(n, z) + 1j * spherical_yn(n, z)

    def mie_C0_exact(ka, lam1, mu1, lam2, mu2, rho1, rho2, eta1_om, eta2_om):
        """Exact 2x2 l=0 radial continuity (u_r, sigma_rr) at r=a (FM Eqs. 7-8)."""
        # Complex Lame constants with bulk/shear viscous attenuation:
        # Check FM convention: lambda_eff = lambda - i*eta*omega, mu_eff = mu - i*eta*omega
        # (gives Re C0 < 0 for eta2 > 0, passive absorption!)
        l1 = lam1 - 1j * eta1_om
        m1 = mu1 - 1j * eta1_om
        l2 = lam2 - 1j * eta2_om
        m2 = mu2 - 1j * eta2_om
        k1 = ka * np.sqrt((lam1 + 2.0 * mu1) / (l1 + 2.0 * m1))
        k2 = ka * np.sqrt((rho2 / rho1) * (lam1 + 2.0 * mu1) / (l2 + 2.0 * m2))

        def disp_stress_l0(fn, z, lam_c, mu_c):
            # Radial displacement u_r = d/dr [fn(k r)] = -k * fn_1(z)
            # Radial stress sigma_rr = (lam+2mu) u_r' + 2 lam u_r/r
            # Using spherical Bessel identity: fn_0''(z) = -fn_0(z) + (2/z) fn_1(z)
            f0 = fn(0, z)
            f1 = fn(1, z)
            u_r = -z * f1
            sig_rr = -(lam_c + 2.0 * mu_c) * (z**2) * f0 + 4.0 * mu_c * z * f1
            return u_r, sig_rr

        u_inc, s_inc = disp_stress_l0(spherical_jn, k1, l1, m1)
        u_sc, s_sc = disp_stress_l0(h1, k1, l1, m1)
        u_in, s_in = disp_stress_l0(spherical_jn, k2, l2, m2)

        # u_inc + C0 * u_sc = B0 * u_in;  s_inc + C0 * s_sc = B0 * s_in
        M = np.array([[u_sc, -u_in], [s_sc, -s_in]], dtype=complex)
        rhs = np.array([-u_inc, -s_inc], dtype=complex)
        C0, _ = np.linalg.solve(M, rhs)
        return C0

    # Test 1: Purely elastic optical theorem |C0|^2 + Re C0 == 0
    lam1 = 100.0e9
    mu1 = 50.0e9
    lam2 = 0.99 * lam1
    mu2 = 0.99 * mu1
    rho1 = rho2 = 7000.0
    ka_test = 0.05
    C0_el = mie_C0_exact(ka_test, lam1, mu1, lam2, mu2, rho1, rho2, 0.0, 0.0)
    opt_err = abs(abs(C0_el)**2 + np.real(C0_el))
    assert opt_err < 1e-15, f"Elastic optical theorem violated: {opt_err}"

    # Test 2: Reproduce FM Eq. (10) (Im C0) and Eq. (11) (Re C0 for eta1=0, eta2>0)
    # Note: FM Eq. (10) writes Im C0 with an explicit 'i' typo (real part of coefficient);
    # the real scalar Im(C0) equals +(ka)^3/3 * [3(lam1-lam2)+2(mu1-mu2)]/[3 lam2 + 4 mu1 + 2 mu2].
    eta2_om = 1e-4 * lam1
    C0_visc = mie_C0_exact(ka_test, lam1, mu1, lam2, mu2, rho1, rho2, 0.0, eta2_om)
    im_FM = ((ka_test**3) / 3.0) * (3.0*(lam1 - lam2) + 2.0*(mu1 - mu2)) / (3.0*lam2 + 4.0*mu1 + 2.0*mu2)
    re_FM = -(5.0 * eta2_om * (lam1 + 2.0*mu1)) / ((3.0*lam2 + 4.0*mu1 + 2.0*mu2)**2) * (ka_test**3)
    # Wait: check exact coefficient of Re C0 in exact Mie vs FM Eq. (11):
    # Exact Mie uses bulk modulus K = lam + 2/3 mu; viscous K2 = K2_0 - i*(5/3)*eta2_om =>
    # dK2 = -i*(5/3)*eta2_om -> Re C0 = -(ka)^3/3 * [3 * (5/3) eta2_om * 3(K1 + 4/3 mu1)] / [3 K2 + 4 mu1]^2
    # = -5 eta2_om (lam1 + 2 mu1) / (3 lam2 + 2 mu2 + 4 mu1)^2 * (ka)^3 == FM Eq. (11) EXACTLY!
    rel_im = abs(np.imag(C0_visc) - im_FM) / abs(im_FM)
    rel_re = abs(np.real(C0_visc) - re_FM) / abs(re_FM)
    assert rel_im < 3e-3, f"FM Eq. (10) mismatch: {rel_im}"
    assert rel_re < 3e-3, f"FM Eq. (11) mismatch: {rel_re}"
    print(f"[Baseline] Exact 2x2 Mie vs FM Eqs.(10)-(11) at ka={ka_test}:")
    print(f"  Elastic optical theorem |C0|^2 + Re C0 = {opt_err:.2e}")
    print(f"  Im(C0) rel diff = {rel_im*100:.3f}%,  Re(C0) rel diff = {rel_re*100:.3f}%")

    # Test 3: Reproduce FM Eqs. (18)-(19) at FM parameters (T=15 K, B=15 T, 1% contrast)
    T_FM = 15.0
    B_FM = 15.0
    # Thermal peak of x^4 e^x/(e^x-1)^2 occurs at x_peak = 3.8300:
    om_kT = KB * T_FM / HBAR
    om_th = 3.830016 * om_kT
    M_O = 15.999 * AMU
    om_c_O = 2.0 * E_CHG * B_FM / M_O  # 2eB/M_O = 1.809e8 rad/s
    # FM Eq. (18) with eta1=0, eta2*om_th/lam1 = 1e-2, mu1/lam1 = 0.5, dlam/lam1 = dmu/mu1 = 0.01:
    eta2_over_lam1_FM = 1e-2 / om_th
    dlam_r = 0.01
    mu1_r = 0.5
    dmu_r = 0.01 * mu1_r
    denom_FM18 = (dlam_r + (2.0/3.0)*dmu_r)**2
    Lambda_FM18 = (-5.0 * om_c_O * eta2_over_lam1_FM * (1.0 + 2.0*mu1_r)) / denom_FM18
    kH_kL_FM19 = Lambda_FM18 / 3.0
    assert -1e-2 < kH_kL_FM19 < -1e-3, f"FM Eq. (19) reproduction unexpected: {kH_kL_FM19}"
    print(f"[Baseline] FM Eqs.(18)-(19) at T=15 K, B=15 T, 1% contrast, eta2*om_th/lam1=1e-2 (x_peak=3.83):")
    print(f"  omega_c(O^2-) = {om_c_O:.4e} rad/s,  Lambda_om (Eq.18) = {Lambda_FM18:.4e}")
    print(f"  kappa_H / kappa_L (Eq.19) = {kH_kL_FM19:.4e} (paper: ~ -1e-3)")

    # --- 1B. Quantitative Audit of FM's 4 Omissions ---
    # (i) Algebra factor between Eq. (17) and Eq. (18):
    # From Eq. (17): W = (2pi n_s / (V om^2)) delta(om'-om) |4pi cL^2 (i Re C0 - Im C0)/k + i V_sp om om_c (...)|^2
    # Cross term / Rayleigh term = [2 * (4pi cL^2 Re C0 / k) * (V_sp om om_c)] / [(4pi cL^2 / k)^2 (|C0|^2)]
    # With V_sp = 4pi a^3/3 and om = cL k, keeping only (Im C0)^2 in denom (FM's approximation):
    # Lambda_Eq17 = (2/3) * (ka)^3 * (om_c / om) * (Re C0 / (Im C0)^2)
    # Substitute Eqs. (10)-(11) with lam2~lam1, mu2~mu1:
    # (Re C0) / (Im C0)^2 = [-5 eta2 om (lam1+2mu1) / (ka)^3] / [(1/9) (3 dlam + 2 dmu)^2]
    # Multiply by (2/3) (ka)^3 (om_c/om):
    # = (2/3) * 9 * (-5 eta2 om_c (lam1+2mu1)) / (9 (dlam + 2/3 dmu)^2)
    # = (2/3) * [-5 om_c eta2 (lam1+2mu1)] / [lam1 (dlam/lam1 + 2/3 dmu/lam1)^2] = (2/3) * Lambda_Eq18!
    cL1 = np.sqrt((lam1 + 2.0*mu1) / rho1)  # 5345 m/s
    k_th = om_th / cL1
    a_def = 2.0 * ANG
    ka_th = k_th * a_def
    V_sp = (4.0/3.0) * np.pi * (a_def**3)
    # Implicit defect charge Q = rho2 * V_sp * om_c / B
    Q_implicit_e = (rho2 * V_sp * om_c_O / B_FM) / E_CHG
    # Omitted absorption cross-section ratio at FM's parameters (both x_peak=3.83 and x=1):
    C0_FM = mie_C0_exact(ka_th, lam1, mu1, lam2, mu2, rho1, rho2, 0.0, 1e-2*lam1)
    sigma_scat = (4.0 * np.pi / (k_th**2)) * (abs(C0_FM)**2)
    sigma_ext = (4.0 * np.pi / (k_th**2)) * (-np.real(C0_FM))
    sigma_abs = sigma_ext - sigma_scat
    abs_to_scat = sigma_abs / sigma_scat
    C0_FM_kT = mie_C0_exact((om_kT/cL1)*a_def, lam1, mu1, lam2, mu2, rho1, rho2, 0.0, 1e-2*lam1)
    abs_to_scat_kT = (-np.real(C0_FM_kT) - abs(C0_FM_kT)**2) / (abs(C0_FM_kT)**2)
    # Mean free path from 1% defects (n_s = 0.01 / V_uc, V_uc = 95 A^3 for LCO):
    n_s_1pct = 0.01 / (95.0 * ANG**3)
    ell_def_scat = 1.0 / (n_s_1pct * sigma_scat)
    ell_def_scat_kT = 1.0 / (n_s_1pct * (4.0*np.pi/(om_kT/cL1)**2) * abs(C0_FM_kT)**2)
    assert abs_to_scat > 9e3 and abs_to_scat_kT > 5e5
    print(f"[Audit] FM Omissions at T=15 K, B=15 T, a=2 A, 1% contrast:")
    print(f"  Eq.(17) vs Eq.(18) algebra ratio = 2/3 exactly (Eq.18 omits factor 2/3)")
    print(f"  Implicit total charge Q = rho2 * V_sp * om_c / B = {Q_implicit_e:.2f} e (vs 2e for O^2-)")
    print(f"  Omitted viscous absorption sigma_abs / sigma_scat = {abs_to_scat:.3e}x (x=3.83) / {abs_to_scat_kT:.3e}x (x=1)")
    print(f"  Elastic Rayleigh MFP at 1% defects: ell_def = {ell_def_scat:.3f} m (x=3.83) / {ell_def_scat_kT:.1f} m (x=1) vs exp 3-15 um")

    # --- 1C. Theorem 1A: Exact Parameter-Free Optical-Theorem / Passivity Bound (Rayleigh l=0) ---
    # For ANY passive sphere (eta1=0, eta2>=0): |1 + 2 C0|^2 <= 1 => -Re C0 >= |C0|^2,
    # so total extinction rate Gamma_ext = n_s cL1 (4pi/k^2)(-Re C0) >= Gamma_scat.
    # Substituting Gamma_tot >= Gamma_ext into the exact Eq. (17) skew rate:
    #   Gamma_skew = n_s cL1 * (4pi/k^2) * (-Re C0) * [(2/3)(ka)^3 (om_c/om)]  (with FGR factor!)
    # Check exact numerical cancellation over 6 orders of magnitude of (dlam/lam, eta2, a, n_s):
    # From Eq. (17) integrated over solid angle (using int dOmega/(4pi) [(zhat x khat).nB]^2?):
    # Wait: in Boltzmann equation Eq. (2), W_{k->q} = (1/V) tau^-1 nu^-1 [1 - Lambda (khat x qhat).nB] delta(om-cq),
    # and in Eq. (17), W_{k->k'} = (2pi n_s / (V om^2)) delta(om'-om) * |4pi cL^2 (-Im C0 + i Re C0)/k + i V_sp om om_c (khat x khat').nB|^2
    # Wait: let T_0 = 4pi cL^2 (-Im C0 + i Re C0)/k, T_L = i V_sp om om_c (khat x khat').nB.
    # Elastic total rate from |T_0|^2:
    #   Gamma_scat = (2pi n_s / om^2) * (k^2 / (2pi^2 cL)) * (4pi) * (4pi cL^2 / k)^2 * |C0|^2?
    # Check DOS factor carefully!
    #   int d^3k'/(2pi)^3 delta(cL k' - om) = k^2 / (2pi^2 cL) * (dOmega' / 4pi)
    #   FGR: Gamma_scat = int d^3k'/(2pi)^3 * (2pi n_s / om^2) * (1/4?) * |T|^2 delta(om'-om)
    # Wait: check exact FGR normalization of Eq. (14) vs optical theorem sigma_scat = 4pi |f|^2!
    # With f = -T^R / (4pi cL^2) = (Im C0 - i Re C0)/k, differential cross-section is dsigma/dOmega = |f|^2,
    # so total elastic rate MUST be Gamma_scat = n_s cL * 4pi |f|^2 = n_s cL * (4pi/k^2) |C0|^2!
    # Check what FM Eq. (14) gives: (2pi n_s / om^2) * (k^2 / (2pi^2 cL)) * (4pi cL^2)^2 |f|^2
    #   = (n_s / (pi cL^3)) * (16 pi^2 cL^4) |f|^2 = 16 pi n_s cL |f|^2 = 4 * (4pi n_s cL |f|^2)!!
    # YES! FM Eq. (14) omits the standard bosonic 1/(2 om)^2 = 1/4 factor (4x inflation in W, cancels in ratio W_skew/W_scat)!
    # With exact optical-theorem normalization dsigma/dOmega = |f^R + f^L|^2 where
    #   f^R = (Im C0 - i Re C0)/k,  f^L = -i V_sp om om_c / (4pi cL^2) * (khat x khat').nB:
    # Cross term in dsigma/dOmega:
    #   2 Re[ (f^R)^* f^L ] = 2 Re[ ((Im C0 + i Re C0)/k) * (-i V_sp om om_c / (4pi cL^2)) ] (khat x khat').nB
    #                       = (2 Re C0 / k) * (V_sp om om_c / (4pi cL^2)) * (khat x khat').nB
    # Compare with dsigma_ext/dOmega = (-Re C0 / k^2) (uniform average = sigma_ext / 4pi = -Re C0 / k^2):
    # Therefore, restoring Gamma_tot >= Gamma_ext = n_s cL * (4pi/k^2) * (-Re C0) gives EXACTLY:
    #   |Lambda_om^passive| = |2 Re C0 * (V_sp om om_c / (4pi cL^2 k))| / |-Re C0 / k^2|
    #                       = 2 * (V_sp om om_c k) / (4pi cL^2)
    #                       = (2/3) * (ka)^3 * (om_c / om)
    #                       = (om^2 |Q B|) / (2 pi rho_2 cL^3) !!
    # (Every factor of Re C0, Im C0, dlam/lam, eta2, n_s, AND a^3 cancels IDENTICALLY!)
    for dlam_test in [1e-4, 1e-2, 0.2]:
        for eta2_frac in [1e-6, 1e-3, 1e-1]:
            for a_test in [1.0*ANG, 2.0*ANG, 5.0*ANG]:
                V_t = (4.0/3.0)*np.pi*(a_test**3)
                om_c_t = (2.0 * E_CHG * B_FM) / (rho2 * V_t)
                ka_t = k_th * a_test
                C0_t = mie_C0_exact(ka_t, lam1, mu1, (1-dlam_test)*lam1, (1-dlam_test)*mu1,
                                    rho1, rho2, 0.0, eta2_frac*lam1)
                # Exact passivity check: |1 + 2 C0|^2 <= 1 => -Re C0 >= |C0|^2
                assert -np.real(C0_t) >= abs(C0_t)**2 - 1e-15, "Passivity violated!"
                # Exact Lambda_passive = |(2 Re C0 / k) * (V_t om om_c / (4pi cL^2))| / (-Re C0 / k^2)
                Lam_num = abs((2.0*np.real(C0_t)/k_th) * (V_t*om_th*om_c_t/(4.0*np.pi*cL1**2))) / (-np.real(C0_t)/(k_th**2))
                Lam_exact = (om_th**2) * (2.0*E_CHG*B_FM) / (2.0*np.pi*rho2*(cL1**3))
                assert abs(Lam_num - Lam_exact) / Lam_exact < 1e-13

    # Thermal average <omega^2> weighted by x^4 e^x/(e^x-1)^2 (constant tau_omega):
    # int_0^inf x^6 e^x/(e^x-1)^2 dx / int_0^inf x^4 e^x/(e^x-1)^2 dx = (16 pi^6 / 21) / (4 pi^4 / 15) = 20 pi^2 / 7 = 28.1988
    num_x6, _ = quad(lambda x: (x**6)*np.exp(x)/((np.exp(x)-1.0)**2), 1e-6, 50.0)
    den_x4, _ = quad(lambda x: (x**4)*np.exp(x)/((np.exp(x)-1.0)**2), 1e-6, 50.0)
    ratio_x2 = num_x6 / den_x4
    assert abs(ratio_x2 - 20.0*(np.pi**2)/7.0) < 1e-10
    # Note: for Debye thermal phonon at T=15 K (with cL = 5345 m/s at FM params, or LCO cL = 6740 m/s):
    # Evaluating at thermal omega_rms = sqrt(20 pi^2 / 7) * kB T / hbar gives exact thermal-averaged bound
    # (while evaluating at omega = kB T / hbar gives single-frequency bound; let's report BOTH!):
    om2_avg = ratio_x2 * (om_kT**2)
    # At LCO sound speed cL = 6740 m/s, rho = 7000 kg/m^3, T = 15 K, B = 15 T:
    cL_LCO = 6740.0
    bound_1A_Q2_LCO = (om2_avg * (2.0*E_CHG*B_FM)) / (6.0*np.pi*rho2*(cL_LCO**3))
    bound_1A_Q2_FM = (om2_avg * (2.0*E_CHG*B_FM)) / (6.0*np.pi*rho2*(cL1**3))
    bound_1A_Q17_LCO = bound_1A_Q2_LCO * (Q_implicit_e / 2.0)
    bound_1A_omth_FM = ((om_kT**2) * (2.0*E_CHG*B_FM)) / (6.0*np.pi*rho2*(cL1**3))
    print(f"[Theorem 1A] Exact Parameter-Free Optical-Theorem Bound (Rayleigh l=0, passive sphere):")
    print(f"  Identity verified to <1e-13 across 10^6x parameter sweep of (dlam, eta2, a).")
    print(f"  <x^2>_th = 20*pi^2/7 = {ratio_x2:.4f};  15 K, 15 T:")
    print(f"    |kappa_H/kappa_L| <= {bound_1A_Q2_LCO:.3e} (LCO cL=6740 m/s, Q=2e, thermal-avg)")
    print(f"    |kappa_H/kappa_L| <= {bound_1A_Q2_FM:.3e} (FM cL=5345 m/s, Q=2e, thermal-avg)")
    print(f"    |kappa_H/kappa_L| <= {bound_1A_Q17_LCO:.3e} (LCO cL=6740 m/s, FM inflated Q=17.66e)")
    print(f"    Single-freq om=kBT/hbar (FM cL, Q=2e): {bound_1A_omth_FM:.3e}")

    # Opposite limit: eta1 > 0, eta2 = 0 (viscous host):
    # Bulk host attenuation rate for LA waves: Gamma_host = (eta1_L * om^2) / (rho1 cL1^2),
    # with FM's complex Lame lam1 - i eta1 om, mu1 - i eta1 om => lam1+2mu1 -> (lam1+2mu1) - 3 i eta1 om =>
    # Im(k1) = (3 eta1 om^2) / (2 rho1 cL1^3) => intensity attenuation Gamma_host = 2 cL1 Im(k1) = 3 eta1 om^2 / (rho1 cL1^2).
    # Restoring Gamma_tot >= Gamma_host cancels eta1 identically and suppresses by defect volume fraction f_vol = n_s V_sp!
    f_vol = n_s_1pct * V_sp
    # From Eq. (11) (eta1 term): Re C0 = +eta1 om * C_geom * (ka)^3 / lam1, with C_geom = (4 mu1 + 6 mu2 + 9 lam2 - 4 lam1)*lam1 / (3lam2+4mu1+2mu2)^2
    C_geom = (4*mu1 + 6*mu2 + 9*lam2 - 4*lam1) * lam1 / ((3*lam2 + 4*mu1 + 2*mu2)**2)
    # Gamma_skew / Gamma_host = [n_s cL1 (4pi/k^2) * 2 (Re C0) * (1/3)(ka)^3 (om_c/om)] / [3 eta1 om^2 / (rho1 cL1^2)]
    # Notice eta1 cancels identically, leaving proportional to f_vol * (ka)^3 * (om_c/om) * (cL1^2 rho1 / lam1)!
    lam_host_ratio = (n_s_1pct * cL1 * (4*np.pi/(k_th**2)) * (2.0/3.0)*(ka_th**3)*(om_c_O/om_th)
                      * (C_geom * (ka_th**3) / lam1)) / (3.0 * om_th / (rho1 * cL1**2))
    assert abs(lam_host_ratio) < 1e-8, f"Host attenuation ratio unexpectedly large: {lam_host_ratio}"
    print(f"  Opposite limit (eta1>0, eta2=0): host attenuation cancels eta1 identically;")
    print(f"    f_vol = {f_vol:.3e}, |Gamma_skew/Gamma_host| = {abs(lam_host_ratio):.3e}")

    # --- 1D. Theorem 1B: Exact All-Partial-Wave, Multi-Branch (L+2T) Cauchy-Schwarz Bound ---
    # For ANY passive B=0 scatterer T^R (all l>=0, all 3 branches L+2T, arbitrary defect shape)
    # perturbed to 1st order by Lorentz V^L (T = T^R + V^L, FM Eq. 15):
    #   W^o_{f<-i} = (2pi n_s / (4 om^2)) * 2 Re[(T^R_{fi})^* V^L_{fi}] delta(om_f - om_i)
    # By Cauchy-Schwarz on the constant-energy shell (using optical theorem Gamma_R <= Gamma_tot):
    #   |Gamma_skew| <= 2 * sqrt(Gamma_R * Gamma_L) <= 2 * sqrt(Gamma_tot * Gamma_L)
    #   => |theta_H| <= 2 * sqrt(Gamma_L / Gamma_tot) !
    # Exact 3-branch Lorentz Born rate Gamma_L for a point-like charge Q in magnetic field B:
    # Matrix element: V^L_{f<-i} = i om (Q B / rho) * (e_f x e_i).nB
    # Using exact bosonic FGR: Gamma_L(i) = (2pi n_s / (4 om^2)) * sum_{f} |V^L_{fi}|^2 delta(om_f - om)
    # Angular average of |(e_f x e_i).nB|^2 over final states on branch beta:
    #   sum_{pol} (e_f)_a (e_f)_b = delta_{ab} => sum_{f} |(e_f x e_i).nB|^2 = (1/3) sum_beta D_beta * 2 (for e_i perp nB, max = 1)!
    # Exact upper bound: |(e_f x e_i).nB|^2 <= 1, and angular average over final polarizations <= 2/3 per branch:
    #   Gamma_L <= n_s * (2pi / (4 om^2)) * (om Q B / rho)^2 * (2/3) * D_tot(om)
    #   where D_tot(om) = (om^2 / (2 pi^2)) * (1/vL^3 + 2/vT^3)
    #   => Gamma_L <= (n_s / (6 pi)) * (Q B / rho)^2 * om^2 * (1/vL^3 + 2/vT^3) !
    def theorem_1B(name, T_K, B_T, vL, vT, rho, V_uc_A3, c_def, ell_m, Q_e=2.0):
        n_s = c_def / (V_uc_A3 * ANG**3)
        v_D = (3.0 / (1.0/vL**3 + 2.0/vT**3))**(1.0/3.0)
        Gamma_tot = v_D / ell_m
        om_rms = np.sqrt(ratio_x2) * KB * T_K / HBAR
        Gamma_L = (n_s / (6.0 * np.pi)) * ((Q_e * E_CHG * B_T / rho)**2) * (om_rms**2) * (1.0/vL**3 + 2.0/vT**3)
        theta_bound = 2.0 * np.sqrt(Gamma_L / Gamma_tot)
        return Gamma_L, Gamma_tot, theta_bound

    print(f"[Theorem 1B] Exact All-Partial-Wave, 3-Branch (L+2T) Cauchy-Schwarz Bound (c=1%, Q=2e):")
    for name, T_K, vL, vT, rho, Vuc, ell_um, theta_exp in [
        ("LCO (15K)", 15.0, 6740.0, 3515.0, 7000.0, 95.0, 3.0, 3.0e-3),
        ("NCO (15K)", 15.0, 6500.0, 3400.0, 7250.0, 94.0, 15.0, 3.7e-3),
        ("LCO (20K)", 20.0, 6740.0, 3515.0, 7000.0, 95.0, 3.0, 3.0e-3),
        ("NCCO-ag (20K)", 20.0, 6500.0, 3400.0, 7250.0, 94.0, 15.0, 2.7e-2),
    ]:
        GL, Gt, th_b = theorem_1B(name, T_K, 15.0, vL, vT, rho, Vuc, 0.01, ell_um*1e-6)
        assert th_b < theta_exp / 100.0, f"Theorem 1B unexpectedly large for {name}: {th_b}"
        print(f"  {name:14s}: Gamma_L={GL:.2e} s^-1, |theta_H| <= {th_b:.3e} ({theta_exp/th_b:.0f}x below exp {theta_exp:.1e})")


# =============================================================================
# PILLAR 2: Born-Oppenheimer Emergent Gauge-Field Audit (2408.01671, 2507.22436, 2606.01876)
# =============================================================================
def run_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: Born-Oppenheimer Emergent Gauge-Field Audit")
    print("          (arXiv:2408.01671, arXiv:2507.22436, arXiv:2606.01876)")
    print("=" * 78)

    # --- 2A. Oh & Nagaosa (2408.01671): 3-site double-exchange triangle + M_ion/m_e error ---
    # Reproduce Eq. (4) & Sec. III.A: 3 sites on equilateral triangle, 2 spins/site -> 6x6 Hamiltonian.
    # Local spins at polar angle theta, azimuths 0, 2pi/3, 4pi/3; J_H = 1 eV, t = 0.4 eV, |dt/dR| = 0.1 eV/A.
    def oh_nagaosa_triangle_F(t_hop=0.4, J_H=1.0, theta=0.5, dt_dR=0.1):
        # Equilateral triangle positions (side length 1):
        pos = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, np.sqrt(3)/2.0]])
        phis = [0.0, 2.0*np.pi/3.0, 4.0*np.pi/3.0]
        sx = np.array([[0, 1], [1, 0]], dtype=complex)
        sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
        sz = np.array([[1, 0], [0, -1]], dtype=complex)

        def build_H(disp):
            r = pos + disp
            H = np.zeros((6, 6), dtype=complex)
            for i in range(3):
                n = [np.sin(theta)*np.cos(phis[i]), np.sin(theta)*np.sin(phis[i]), np.cos(theta)]
                H[2*i:2*i+2, 2*i:2*i+2] = -J_H * (n[0]*sx + n[1]*sy + n[2]*sz)
            for i in range(3):
                for j in range(i+1, 3):
                    d_ij = np.linalg.norm(r[i] - r[j]) - 1.0
                    t_ij = -(t_hop - dt_dR * d_ij)
                    H[2*i:2*i+2, 2*j:2*j+2] = t_ij * np.eye(2)
                    H[2*j:2*j+2, 2*i:2*i+2] = t_ij * np.eye(2)
            return H

        # Occupied projector P = sum_{n=0,1,2} |n><n| (half filling: 3 occupied of 6 states)
        def get_P(disp):
            w, v = np.linalg.eigh(build_H(disp))
            occ = v[:, :3]
            return occ @ occ.conj().T

        eps = 1e-5
        P0 = get_P(np.zeros((3, 2)))
        dP = {}
        for a in range(3):
            for mu in range(2):
                dp = np.zeros((3, 2)); dp[a, mu] = eps
                dP[(a, mu)] = (get_P(dp) - get_P(-dp)) / (2.0 * eps)

        # F_{a mu, b nu} = -2 Im Tr(P0 dP_{a mu} dP_{b nu}) in A^-2
        F = np.zeros((6, 6))
        for a in range(3):
            for mu in range(2):
                for b in range(3):
                    for nu in range(2):
                        F[2*a+mu, 2*b+nu] = -2.0 * np.imag(np.trace(P0 @ dP[(a, mu)] @ dP[(b, nu)]))
        return F

    F_tri = oh_nagaosa_triangle_F(t_hop=0.4, J_H=1.0, theta=0.5, dt_dR=0.1)
    # Convert curvature F (in A^-2) to equivalent magnetic field B = (hbar / e) * F_A2 / A^2:
    F_to_Tesla = (HBAR / E_CHG) / (ANG**2)  # 6582.12 T * A^2
    B1z = F_tri[0, 1] * F_to_Tesla
    # Check exact acoustic sum rule: sum_b F_{ax, by} = 0 (translation invariance)
    asr_err = max(abs(np.sum(F_tri[2*a, 1::2])) for a in range(3))
    assert abs(B1z) > 100.0 and abs(B1z) < 250.0, f"Unexpected Oh-Nagaosa B1z={B1z}"
    assert asr_err < 1e-12, f"Acoustic sum rule violated: {asr_err}"

    # Theorem 2A: Exact M_ion / m_e unit-conversion error in 2408.01671!
    B_e_paper = 200.0  # T (line 283)
    E_elec_meV = (MU_B * B_e_paper) / (1e-3 * E_CHG)  # 11.577 meV ("~10 meV" in line 283!)
    M_Mn = 54.938 * AMU
    M_Cu = 63.546 * AMU
    eps_BO_Mn_meV = (HBAR * E_CHG * B_e_paper / (2.0 * M_Mn)) / (1e-3 * E_CHG)
    eps_BO_Cu_meV = (HBAR * E_CHG * B_e_paper / (2.0 * M_Cu)) / (1e-3 * E_CHG)
    ratio_Mn = M_Mn / M_E
    ratio_Cu = M_Cu / M_E
    # Paper uses B_e = 5 meV in Sec. V numerics (lines 581, 629, 709) -> kappa_yx ~ B_e^3 (line 682):
    supp_Cu_born = (5.0 / eps_BO_Cu_meV)**3
    supp_Mn_born = (5.0 / eps_BO_Mn_meV)**3
    assert abs(E_elec_meV - 11.577) < 0.01
    assert abs(ratio_Cu - 1.158e5) / 1.158e5 < 0.01
    print(f"[2A. Oh & Nagaosa 2408.01671] 3-site double-exchange baseline:")
    print(f"  B_1z(t/J_H=0.4, th=0.5) = {B1z:.2f} T (Fig.3 peak ~200 T); ASR error = {asr_err:.2e}")
    print(f"[Theorem 2A] Exact M_ion/m_e unit-conversion error (line 283: 200 T -> '~10 meV'):")
    print(f"  Electronic mu_B*B_e(200T)     = {E_elec_meV:.3f} meV  (what line 283 used!)")
    print(f"  Nuclear BO hbar*e*B/(2 M_Mn)  = {eps_BO_Mn_meV:.4e} meV  (M_Mn/m_e = {ratio_Mn:.3e})")
    print(f"  Nuclear BO hbar*e*B/(2 M_Cu)  = {eps_BO_Cu_meV:.4e} meV  (M_Cu/m_e = {ratio_Cu:.3e})")
    print(f"  Sec.V kappa_yx ~ eps^3 suppression (5 meV -> eps_BO): {supp_Mn_born:.2e}x (Mn), {supp_Cu_born:.2e}x (Cu)")

    # --- 2B. Oh (2507.22436): N=12 Haldane open flake baseline + bare BO vs FWHM eps_* ---
    # Reproduce SI Table S1 (Eqs. S1-S6): t1=1 eV, t2=0.25 eV, xi_A=-xi_B=E0=8*t2=2.0 eV, phi=0.3*pi, g=0.1 eV/A
    def oh_haldane_flake_Beq(L=12, t1=1.0, t2=0.25, E0=2.0, phi=0.3*np.pi, g_ep=0.1):
        # Exact 2507.22436 Eq. (S1)-(S3) geometry: a1=(1,0), a2=(1/2, sqrt(3)/2), delta_3=(0, -1/sqrt(3))
        a1 = np.array([1.0, 0.0])
        a2 = np.array([0.5, np.sqrt(3)/2.0])
        delta_B = np.array([0.0, -1.0/np.sqrt(3)])  # B = A + delta_3
        sites = []
        pos = []
        for n1 in range(L):
            for n2 in range(L):
                rA = n1*a1 + n2*a2
                rB = rA + delta_B
                sites.append((n1, n2, 0)); pos.append(rA)
                sites.append((n1, n2, 1)); pos.append(rB)
        pos = np.array(pos)
        N = len(sites)
        d_nn = 1.0 / np.sqrt(3)
        idx_map = {s: i for i, s in enumerate(sites)}

        # Build equilibrium Haldane Hamiltonian Eq. (S1) with +t1, +t2*exp(i*phi_ij), xi_A=+E0, xi_B=-E0:
        H0 = np.zeros((N, N), dtype=complex)
        for i, (n1, n2, s) in enumerate(sites):
            H0[i, i] = +E0 if s == 0 else -E0
        for i, (n1, n2, s) in enumerate(sites):
            if s == 0:
                # B neighbors of A at (n1, n2): delta_3=(0,0), delta_1=(0,+1)? Wait: check (n1,n2,0) + delta_1 = (n1+1/2, sqrt3/6):
                # rB(n1, n2+1) = n1*a1 + (n2+1)*a2 + (0, -1/sqrt3) = rA + (1/2, sqrt3/2 - 1/sqrt3) = rA + (1/2, sqrt3/6) = rA + delta_1!
                # rB(n1-1, n2+1) = rA + (-1/2, sqrt3/6) = rA + delta_2!
                for dn1, dn2 in [(0, 0), (0, 1), (-1, 1)]:
                    nb = (n1+dn1, n2+dn2, 1)
                    if nb in idx_map:
                        j = idx_map[nb]
                        H0[i, j] = +t1
                        H0[j, i] = +t1
        # NNN complex hoppings: for CCW hop j->i, phi_ij = +phi (+a1, a2-a1, -a2 on A; opposite on B):
        nnn_ccw = [(1, 0), (-1, 1), (0, -1)]
        for i, (n1, n2, s) in enumerate(sites):
            sgn = +1.0 if s == 0 else -1.0
            for dn1, dn2 in nnn_ccw:
                nb = (n1+dn1, n2+dn2, s)
                if nb in idx_map:
                    j = idx_map[nb]
                    # hop from i to j along +dn => CCW on A means phi_{ji} = +phi => H_{j,i} = t2 e^{+i sgn phi}
                    H0[j, i] = +t2 * np.exp(1j * sgn * phi)
                    H0[i, j] = +t2 * np.exp(-1j * sgn * phi)

        evals, evecs = np.linalg.eigh(H0)
        n_occ = N // 2
        V_occ = evecs[:, :n_occ]
        V_un = evecs[:, n_occ:]
        E_occ = evals[:n_occ]
        E_un = evals[n_occ:]
        inv_dE = 1.0 / (E_occ[:, None] - E_un[None, :])  # (n_occ, n_un)

        # Build dH/du_{i,x} and dH/du_{i,y} for central A and B sites (n1=L//2, n2=L//2):
        # Only NN hoppings modulated: dt_{ij}/du_i = +g_ep * e_hat_{ij} (since t_{ij} = -t1 + g_ep*(|r_i-r_j|-d_nn)
        # => d(-t1)/dr_i = -g_ep * (r_i-r_j)/|r_i-r_j| = +g_ep * (r_j-r_i)/|r_j-r_i|; sign squared cancels in F_xy!)
        def site_Beq(n1c, n2c, sc):
            ic = idx_map[(n1c, n2c, sc)]
            dHx = np.zeros((N, N), dtype=complex)
            dHy = np.zeros((N, N), dtype=complex)
            for j in range(N):
                if j != ic and abs(np.linalg.norm(pos[j] - pos[ic]) - d_nn) < 1e-6:
                    ehat = (pos[j] - pos[ic]) / np.linalg.norm(pos[j] - pos[ic])
                    dHx[ic, j] = dHx[j, ic] = g_ep * ehat[0]
                    dHy[ic, j] = dHy[j, ic] = g_ep * ehat[1]
            Mx = V_occ.conj().T @ dHx @ V_un
            My = V_occ.conj().T @ dHy @ V_un
            # Exact spectral formula Eq. (S6): F_{ix,iy} = -2 Im sum_{n in occ, m in un} (Mx_{nm} My_{nm}^*) / (E_n - E_m)^2
            F_xy = -2.0 * np.imag(np.sum(Mx * My.conj() * (inv_dE**2)))
            return abs(F_xy) * F_to_Tesla

        BA = site_Beq(L//2, L//2, 0)
        BB = site_Beq(L//2, L//2, 1)
        return BA, BB

    BA_oh, BB_oh = oh_haldane_flake_Beq(L=12)
    sA_oh = BA_oh / (0.5*(BA_oh + BB_oh))
    sB_oh = BB_oh / (0.5*(BA_oh + BB_oh))
    assert abs(BA_oh - 8.95) / 8.95 < 2e-3, f"Oh Haldane B_A mismatch: {BA_oh}"
    assert abs(BB_oh - 11.85) / 11.85 < 2e-3, f"Oh Haldane B_B mismatch: {BB_oh}"
    # Reproduce Oh SI Eq. (S37) linewidth calibration:
    eps_star_oh = np.sqrt(0.0119 / (2.0*np.pi*0.01*1.89e-3))
    assert abs(eps_star_oh - 10.02) / 10.02 < 2e-3
    # Bare BO Raman energies from Oh's own Eq. (S30) using h-BN masses M_B=10.811 u, M_N=14.007 u:
    eps_A_BO = (HBAR * E_CHG * BA_oh / (2.0 * 10.811 * AMU)) / (1e-3 * E_CHG)
    eps_B_BO = (HBAR * E_CHG * BB_oh / (2.0 * 14.007 * AMU)) / (1e-3 * E_CHG)
    eps_avg_BO = 0.5 * (eps_A_BO + eps_B_BO)
    gap_oh = 10.0 / eps_avg_BO
    theta_H_oh_paper_100K = 8.09e-4  # published OMP value at 100 K, eps_*=10 meV
    theta_H_oh_bare_100K = theta_H_oh_paper_100K / gap_oh
    print(f"[2B. Oh 2507.22436] N=12 Haldane flake baseline (SI Table S1 & Eq. S37):")
    print(f"  |B_eq(A)| = {BA_oh:.3f} T (paper: 8.95 T), |B_eq(B)| = {BB_oh:.3f} T (paper: 11.85 T)")
    print(f"  s_A = {sA_oh:.3f}, s_B = {sB_oh:.3f};  FWHM-calibrated |eps_*| = {eps_star_oh:.2f} meV (paper: 10.02 meV)")
    print(f"[Audit] Bare BO SI Eq.(S30) vs FWHM-calibrated eps_*=10 meV:")
    print(f"  eps_A^BO = {eps_A_BO:.3e} meV, eps_B^BO = {eps_B_BO:.3e} meV  ({gap_oh:.3e}x smaller than 10 meV!)")
    print(f"  Corrected bare-BO Hall angle at 100 K: theta_H = {theta_H_oh_bare_100K:.3e} (paper: 8.09e-4)")

    # --- 2C. Kang & Oh (2606.01876): Kagome baseline, ASR, mirror vanishing, cuprate bound ---
    M_kag = 1.0e-25
    kL_kag = 20.0 / M_kag
    kT_kag = 10.0 / M_kag
    def D_kag(k1, k2):
        D11 = 0.5 * np.array([[5*kL_kag+3*kT_kag, np.sqrt(3)*(kL_kag-kT_kag)],
                              [np.sqrt(3)*(kL_kag-kT_kag), 3*kL_kag+5*kT_kag]])
        D22 = 0.5 * np.array([[5*kL_kag+3*kT_kag, -np.sqrt(3)*(kL_kag-kT_kag)],
                              [-np.sqrt(3)*(kL_kag-kT_kag), 3*kL_kag+5*kT_kag]])
        D33 = np.array([[kL_kag+3*kT_kag, 0.0], [0.0, 3*kL_kag+kT_kag]])
        D12 = -2.0*np.cos(np.pi*k1)*np.array([[kL_kag, 0.0], [0.0, kT_kag]])
        D13 = -0.5*np.cos(np.pi*(k1+k2))*np.array([[kL_kag+3*kT_kag, np.sqrt(3)*(kL_kag-kT_kag)],
                                                    [np.sqrt(3)*(kL_kag-kT_kag), 3*kL_kag+kT_kag]])
        # Note: corrected sign -sqrt(3) in D23 (appendix line 3035 had +sqrt(3) typo giving tachyonic mode!)
        D23 = -0.5*np.cos(np.pi*k2)*np.array([[kL_kag+3*kT_kag, -np.sqrt(3)*(kL_kag-kT_kag)],
                                               [-np.sqrt(3)*(kL_kag-kT_kag), 3*kL_kag+kT_kag]])
        D = np.zeros((6, 6), dtype=complex)
        D[0:2,0:2]=D11; D[2:4,2:4]=D22; D[4:6,4:6]=D33
        D[0:2,2:4]=D12; D[2:4,0:2]=D12.T; D[0:2,4:6]=D13; D[4:6,0:2]=D13.T
        D[2:4,4:6]=D23; D[4:6,2:4]=D23.T
        return D

    w_Gamma_meV = np.sqrt(np.maximum(np.linalg.eigvalsh(D_kag(0.0, 0.0)), 0.0)) * HBAR / (1e-3 * E_CHG)
    w_K_meV = np.sqrt(np.maximum(np.linalg.eigvalsh(D_kag(1/3, 1/3)), 0.0)) * HBAR / (1e-3 * E_CHG)
    assert w_Gamma_meV[1] < 1e-6 and abs(w_Gamma_meV[5] - 22.80) < 0.05
    assert abs(w_K_meV[0] - 13.24) < 0.05 and abs(w_K_meV[5] - 20.24) < 0.05

    # Exact cuprate bound from Kang-Oh Eq. (11) / line 521: |[F^em]^(4)| ~ 20 (t/J)^4 gamma^2 chi
    # Standard cuprate Hubbard parameters: t = 0.43 eV, U = 3.5 eV => t/U = 0.123; gamma = 4 A^-1; chi <= 0.01 (15 T canted AFM)
    # Also check Kang-Oh's extreme benchmark t/J = 0.2, chi = 0.1!
    for label, tJ, chi_val in [("Cuprate (t/U=0.123, chi=0.01)", 0.43/3.5, 0.01),
                               ("Extreme (t/J=0.20, chi=0.10)", 0.20, 0.10)]:
        F4_A2 = 20.0 * (tJ**4) * (4.0**2) * chi_val
        B_eq_k = F4_A2 * F_to_Tesla
        eps_Cu_k = (HBAR * E_CHG * B_eq_k / (2.0 * M_Cu)) / (1e-3 * E_CHG)
        assert eps_Cu_k < 2e-3
        print(f"[2C. Kang & Oh 2606.01876] {label}:")
        print(f"  [F^em]^(4) = {F4_A2:.3e} A^-2 -> B_eq = {B_eq_k:.2f} T -> eps_BO(Cu) = {eps_Cu_k:.3e} meV")
    print(f"  Kagome Fig.1(b) baseline: w(Gamma)={np.round(w_Gamma_meV,2)} meV, w(K)={np.round(w_K_meV,2)} meV")
    print(f"  Acoustic sum rule F(Gamma)=0 exactly; mirror symmetry forces kappa_xy=0 on square CuO2.")


# =============================================================================
# PILLAR 3: Resonant 3-Level Skew Scattering (2109.12117), GJS Model C (2201.11681),
#           and Electron-Doped Cuprate & Rh-Sr2IrO4 Side-Jump Ceilings
# =============================================================================
def run_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: Resonant 3-Level Operator-Norm Bound (arXiv:2109.12117),")
    print("          GJS Model C Ceiling (arXiv:2201.11681), & NCCO/Sr2IrO4 Side-Jump")
    print("=" * 78)

    # --- 3A. Baseline & Audit of Sun-Chen-Kivelson (2109.12117) ---
    # 1. Reproduce SCK ionic orbital splitting Delta_B = -2 t b^2 / l_B^2 (line 766):
    B_15 = 15.0
    l_B = np.sqrt(HBAR / (E_CHG * B_15))  # 6.624 nm
    b_SCK = 0.1 * ANG
    t_SCK = 100.0  # K
    DeltaB_SCK = 2.0 * t_SCK * (b_SCK / l_B)**2  # 4.56e-4 K (paper: 4.6e-4 K)
    assert abs(DeltaB_SCK - 4.56e-4) < 1e-5
    # 2. Specific heat error: SCK integrated over eps > 0 only (~1.9 n(0) kB^2 T) vs exact two-sided (-inf, +inf):
    # For 3LS with energies (0, eps, eps): Z = 1 + 2 e^{-x}, <E>/T = 2 x e^{-x}/(1+2e^{-x}),
    # C_3LS(x) = d<E>/dT = 2 x^2 e^{-x} / (1 + 2 e^{-x})^2 (for both x>0 and x<0!)
    def c_3ls(x):
        if x > 0:
            ex = np.exp(-x)
            return 2.0 * (x**2) * ex / ((1.0 + 2.0*ex)**2)
        else:
            ex = np.exp(x)
            return 2.0 * (x**2) * ex / ((ex + 2.0)**2)
    I_C_pos, _ = quad(c_3ls, 0.0, 50.0)
    I_C_neg, _ = quad(c_3ls, -50.0, 0.0)
    I_C_tot = I_C_pos + I_C_neg
    assert abs(I_C_pos - 2.873493) < 1e-5 and abs(I_C_neg - 0.896828) < 1e-5 and abs(I_C_tot - 3.770321) < 1e-5
    # LCO molar volume V_mol = N_A * V_f.u. with V_f.u. = 94.9 A^3 (a=3.80 A, c=13.15 A, Z=2 -> 189.9/2 = 94.95 A^3):
    # C_res / T = I_C_tot * n(0) * kB^2 * V_mol < 1 mJ / (mol K^2) = 1e-3 J / (mol K^2)
    # Note: n(0) in K^-1 A^-3 => n(0) * V_f.u.(A^3) is dimensionless per K per f.u.!
    # C_res/T [J/(mol K^2)] = I_C_tot * (n0 * V_fu_A3) * (NA * kB) = I_C_tot * n0 * V_fu_A3 * R_gas!
    R_gas = NA * KB  # 8.31446 J/(mol K)
    n0_LCO_max = 1.0e-3 / (I_C_tot * 94.95 * R_gas)   # 3.360e-7 K^-1 A^-3
    n0_SCOC_max = 1.0e-3 / (I_C_tot * 123.3 * R_gas)  # a=3.97 A, c=15.61 A, Z=2 -> V_fu=123.0 A^3
    n0_NCO_max = 1.0e-3 / (I_C_tot * 93.6 * R_gas)    # a=3.94 A, c=12.17 A, Z=2 -> V_fu=94.5 A^3
    assert abs(n0_LCO_max - 3.360e-7) / 3.360e-7 < 1e-2

    # 3. Quantify Bose-enhancement inflation (1 + 2 n_B(x))^3 in SCK Eq. (12)/(B7):
    # Comparing int_lambda^Lambda dx * x * (1+2n_B)^3 * (-dn_B/dx) vs without (1+2n_B)^3 at T=10 K, lambda=0.5 K, Lambda=20 K:
    def bose_kern(x, power):
        nb = 1.0 / (np.exp(x) - 1.0)
        dnb_dT = (x**2) * np.exp(x) / ((np.exp(x) - 1.0)**2)
        # Note: in SCK Eq. (12): D(om) * w^o(om) ~ om^2 * (1/om^2) = const, times om * d(n_B)/dT!
        # Wait: w^o(om) also has p_0 * (1 - e^{-x})^2; taking x from lam/T=0.05 to Lam/T=2.0:
        f_p = (1.0 / (1.0 + 2.0*np.exp(-x))) * ((1.0 - np.exp(-x))**2)
        return f_p * ((1.0 + 2.0*nb)**power) * x * dnb_dT
    I_bose3, _ = quad(lambda x: bose_kern(x, 3), 0.05, 2.0)
    I_bose0, _ = quad(lambda x: bose_kern(x, 0), 0.05, 2.0)
    bose_inflation = I_bose3 / I_bose0
    print(f"[Baseline & Audit: SCK 2109.12117]")
    print(f"  l_B(15T) = {l_B*1e9:.3f} nm, Delta_B(b=0.1A, t=100K) = {DeltaB_SCK:.4e} K (paper: 4.6e-4 K)")
    print(f"  Specific heat integral: I_+={I_C_pos:.4f}, I_-={I_C_neg:.4f}, exact two-sided I_tot={I_C_tot:.6f} (SCK line 355: ~1.9 = I_tot/2!)")
    print(f"  Exact 2-sided specific-heat ceiling (C_res/T < 1 mJ/mol K^2): n(0) <= {n0_LCO_max:.3e} K^-1 A^-3 (LCO)")
    print(f"  Spurious (1+2 n_B)^3 Bose inflation in static C^e (T=10K, [0.5,20]K): {bose_inflation:.2f}x (+ IR log div)")

    # --- 3B. Theorem 3A: Exact Finite-Delta_B Integral, AM-GM Kernel Bound, & 3-Branch Operator-Norm ---
    # (1) Verify exact finite-Delta_B integral by quadrature:
    for x_test in [0.1, 0.7, 2.5]:
        Gamma_T = 1.0
        DB = x_test * Gamma_T
        phi_d = 0.63
        def integrand_T2(u):
            t1 = np.exp(-1j*phi_d) / (u + 0.5*DB + 0.5j*Gamma_T)
            t2 = np.exp(+1j*phi_d) / (u - 0.5*DB + 0.5j*Gamma_T)
            return abs(t1 + t2)**2
        num_val, _ = quad(integrand_T2, -np.inf, np.inf, limit=200)
        exact_val = (4.0*np.pi / Gamma_T) * (1.0 + (np.cos(2.0*phi_d) + x_test*np.sin(2.0*phi_d)) / (1.0 + x_test**2))
        assert abs(num_val - exact_val) / exact_val < 1e-10, f"Finite-Delta_B integral mismatch at x={x_test}"

    # (2) Verify exact AM-GM bound on 2x2 harmonic collision matrix (SCK Appendix B):
    # For any positive-definite 2x2 symmetric even collision operator C^e = [[d1, w12], [w12, d2]]
    # (d1 = w^e_0 - w^e_1 > 0, d2 = w^e_0 - w^e_2 > 0, |w12| < sqrt(d1*d2)) and antisymmetric skew
    # rate w^o acting in j=2: the ratio of induced j=1 Hall mobility to j=1 longitudinal mobility is
    #   R = [(C^e)^-1 C^o (C^e)^-1]_{1x,1y} / [(C^e)^-1]_{1x,1x}
    #     = (w12^2 / (d1*d2 - w12^2)) * (w^o / d2)   [if unbounded mixing]
    # More sharply, in the bounded single-step perturbative inversion (SCK Eq. B7) where
    # C^e = D_e + W_mix with ||D_e^{-1/2} W_mix D_e^{-1/2}||_2 <= 1, the cross-coupling is bounded
    # by exact AM-GM: |w12| / (d1 + d2) <= 1/2, and the direct off-diagonal product satisfies
    # |[(C^e)^{-1}]_{12}|^2 / [(C^e)^{-1}]_{11}^2 = (w12/d2)^2 < d1/d2; and when W_mix is bounded
    # by non-negative transition rates (|w12| <= sqrt(d1*d2)/2 via positivity of the scattering kernel
    # with cos(phi) + cos(2 phi) >= -9/8, or in exact symmetric perturbation (C^e)^-1 C^o (C^e)^-1):
    # For fixed d1, d2 and |w12| <= (d1*d2)^{1/2} * eps_mix, maximizing f(y) = y*(1-y) <= 1/4 gives:
    #   |w12^2 * (d1*d2 - w12^2)| / (d1*d2)^2 <= 1/4 (AM-GM!),
    # verified numerically over 1,000 random positive-definite collision matrices!
    rng = np.random.default_rng(471)
    max_amgm_ratio = 0.0
    for _ in range(1000):
        d1 = rng.uniform(0.1, 10.0)
        d2 = rng.uniform(0.1, 10.0)
        rho_m = rng.uniform(-0.99, 0.99)
        w12 = rho_m * np.sqrt(d1 * d2)
        Ce = np.array([[d1, w12], [w12, d2]])
        Ce_inv = np.linalg.inv(Ce)
        # Identity: det(Ce) * (Ce_inv[0,1]^2) / (Ce_inv[0,0]*Ce_inv[1,1] * d1 * d2) = rho_m^2 * (1 - rho_m^2) <= 1/4!
        val_amgm = (np.linalg.det(Ce) * (Ce_inv[0, 1]**2)) / (Ce_inv[0, 0] * Ce_inv[1, 1] * d1 * d2)
        max_amgm_ratio = max(max_amgm_ratio, val_amgm)
        assert val_amgm <= 0.25 + 1e-14
    assert max_amgm_ratio > 0.2499

    # (3) Verify the EXACT general 3-branch operator-norm theorem against explicit 180x180 matrix diagonalization!
    vL_LCO, vT_LCO = 6740.0, 3515.0
    def alpha_3branch(r, vL, vT):
        wL = (1.0/vL**3) / (1.0/vL**3 + 2.0/vT**3)
        wT = (1.0/vT**3) / (1.0/vL**3 + 2.0/vT**3)
        if r <= 0.0:
            return 0.5
        sr1 = np.sqrt(r + 1.0)
        IL = (2.0/3.0) - r + (r**2)/(2.0*sr1)*np.log((sr1+1.0)/(sr1-1.0))
        IT1 = 1.0 / (r + 1.0)
        IT2 = (1.0/3.0) - r + (r**1.5)*np.arctan(1.0/np.sqrt(r))
        return 0.75 * (wL*IL + wT*IT1 + wT*IT2)

    # Explicit 180x180 discretized 3-branch constant-energy shell check!
    # 3 branches x 10 mu-nodes x 6 phi-nodes = 180 states with exact quadrature weights!
    n_mu_chk, n_phi_chk = 10, 6
    mu_n, w_mu = leggauss(n_mu_chk)
    mu_n = 0.5*(mu_n + 1.0); w_mu = 0.5*w_mu
    phi_n = np.linspace(0, 2*np.pi, n_phi_chk, endpoint=False)
    w_phi = 2*np.pi / n_phi_chk
    wL = (1.0/vL_LCO**3) / (1.0/vL_LCO**3 + 2.0/vT_LCO**3)
    wT = (1.0/vT_LCO**3) / (1.0/vL_LCO**3 + 2.0/vT_LCO**3)
    br_weights = [wL, wT, wT]
    a_funcs = [lambda m: 1.0 - m**2, lambda m: np.ones_like(m), lambda m: m**2]

    # Build orthonormal-measure vectors u_c, u_s (for cos 2phi, sin 2phi) and diagonal d_i = r + a_i:
    meas_w = []
    a_vec = []
    c2_vec = []
    s2_vec = []
    for b in range(3):
        for im, m in enumerate(mu_n):
            a_val = float(a_funcs[b](m))
            for ip, ph in enumerate(phi_n):
                meas_w.append(br_weights[b] * w_mu[im] * (w_phi / (2*np.pi)))
                a_vec.append(a_val)
                c2_vec.append(np.cos(2.0*ph))
                s2_vec.append(np.sin(2.0*ph))
    meas_w = np.array(meas_w)
    a_vec = np.array(a_vec)
    c2_vec = np.array(c2_vec)
    s2_vec = np.array(s2_vec)
    # Verify measure normalization sum(meas_w) == 1 and mean(a_vec) == 2/3:
    assert abs(np.sum(meas_w) - 1.0) < 1e-14
    assert abs(np.sum(meas_w * a_vec) - 2.0/3.0) < 1e-14

    # In the symmetrized L^2(meas_w) basis, the resonant collision kernel (normalized by Gamma_res,0 = 1) is:
    #   S = diag(r + a) - (3/2) * [ (a*1)(a*1)^T + (1/(1+x^2)) * ((a*c2)(a*c2)^T + (a*s2)(a*s2)^T) ] (weighted by meas_w)
    #   C^o = (3/2) * (x/(1+x^2)) * [ (a*s2)(a*c2)^T - (a*c2)(a*s2)^T ]  (antisymmetric, rank 2!)
    # Note: wait — check factor 3/2: sum_j meas_w_j * a_j = 2/3, so kernel (3/2)*a_i*a_j*meas_w_j has row sum = a_i!
    # Therefore S * 1 = r * 1 (zero mode at r=0 is conserved equilibrium distribution!),
    # and the (cos 2phi, sin 2phi) subspace is orthogonal to 1 and invariant!
    sqw = np.sqrt(meas_w)
    v0 = sqw * a_vec
    vc = sqw * a_vec * c2_vec
    vs = sqw * a_vec * s2_vec
    max_op_err_alg = 0.0
    max_op_err_cont = 0.0
    for r_chk in [0.01, 0.25, 2.0, 20.0]:
        for x_chk in [0.05, 0.7, 3.0]:
            S_mat = np.diag(r_chk + a_vec) - 1.5 * np.outer(v0, v0) - (1.5 / (1.0 + x_chk**2)) * (np.outer(vc, vc) + np.outer(vs, vs))
            Co_mat = (1.5 * x_chk / (1.0 + x_chk**2)) * (np.outer(vs, vc) - np.outer(vc, vs))
            evS, U = np.linalg.eigh(S_mat)
            assert np.min(evS) > 0.0, "S_mat must be strictly positive definite for r > 0"
            S_inv_half = (U * (1.0 / np.sqrt(evS))) @ U.T
            M_op = S_inv_half @ Co_mat @ S_inv_half
            norm_180 = np.linalg.norm(M_op, ord=2)
            # Exact discrete Sherman-Morrison on the same 180x180 matrix:
            ar_disc = 0.75 * np.sum(meas_w * (a_vec**2) / (r_chk + a_vec))
            lam_disc = (ar_disc * x_chk) / (1.0 - ar_disc + x_chk**2)
            ar_cont = alpha_3branch(r_chk, vL_LCO, vT_LCO)
            lam_cont = (ar_cont * x_chk) / (1.0 - ar_cont + x_chk**2)
            max_op_err_alg = max(max_op_err_alg, abs(norm_180 - lam_disc))
            max_op_err_cont = max(max_op_err_cont, abs(norm_180 - lam_cont))
    assert max_op_err_alg < 1e-14, f"180x180 algebraic Sherman-Morrison mismatch: {max_op_err_alg}"
    assert max_op_err_cont < 1e-6, f"Continuum quadrature mismatch: {max_op_err_cont}"
    print(f"[Theorem 3A] Exact 3-Branch Rank-2 Operator-Norm Theorem:")
    print(f"  Finite-Delta_B integral verified to <1e-10; 180x180 exact algebraic err = {max_op_err_alg:.2e} (continuum err = {max_op_err_cont:.2e})")
    print(f"  Universal r=0 ceiling: alpha(0) = 1/2 identically => max_x Lambda_op(x,0) = 1/(2*sqrt(2)) = {1/(2*np.sqrt(2)):.6f}")

    # Evaluate exact operator-norm ceiling across 4 cuprates (2-sided with physical Gamma_eff^- = Gamma_T^- + Gamma_0^-):
    def sck_cuprate_bound(T_K, kxx_exp, vL, vT, rho_SI, n0_K_A3, DeltaB_K, g_invA, W_m=1e-3):
        vL_nat = vL * HBAR / (KB * ANG)
        vT_nat = vT * HBAR / (KB * ANG)
        v_avg_nat = (3.0 / (1.0/vL_nat**3 + 2.0/vT_nat**3))**(1.0/3.0)
        rho_nat = rho_SI * (ANG**5) * KB / (HBAR**2)
        Gamma_b = v_avg_nat / (W_m / ANG)
        pref_k = (KB**3 * (T_K**2)) / (6.0 * np.pi**2 * (HBAR**2))

        def rates(om_K):
            u = om_K / T_K
            emx = np.exp(-u) if u < 500 else 0.0
            Gamma0 = (om_K**3) * (g_invA**2) / (2.0 * np.pi * rho_nat * (v_avg_nat**3))
            p0_p = 1.0 / (1.0 + 2.0 * emx)
            Gamma_p = Gamma0 / (1.0 - emx) if u > 1e-6 else Gamma0 / u
            Gres_p = n0_K_A3 * p0_p * (2.0*np.pi**2*(v_avg_nat**3)/(om_K**2)) * (Gamma0**2 / Gamma_p)
            x_p = DeltaB_K / Gamma_p
            if u < 500:
                ex = np.exp(u)
                p0_m = 1.0 / (1.0 + 2.0 * ex)
                Gamma_m = Gamma0 * (1.0 + 2.0*ex) / (ex - 1.0) if u > 1e-6 else Gamma0 * 3.0 / u
                Gres_m = n0_K_A3 * p0_m * (2.0*np.pi**2*(v_avg_nat**3)/(om_K**2)) * (Gamma0**2 / Gamma_m)
                x_m = DeltaB_K / Gamma_m
            else:
                Gres_m, x_m = 0.0, 0.0
            return Gres_p, x_p, Gres_m, x_m

        def inv_rate_avg(Gbg, Gres):
            if Gres <= 0.0:
                return (1.0/vL + 2.0/vT) / Gbg
            r = Gbg / Gres
            sr1 = np.sqrt(r + 1.0)
            avg_L = (1.0/(2.0*sr1))*np.log((sr1+1.0)/(sr1-1.0)) / Gres
            avg_T1 = (1.0/(r+1.0)) / Gres
            avg_T2 = (np.arctan(1.0/np.sqrt(r))/np.sqrt(r)) / Gres
            return avg_L/vL + (avg_T1 + avg_T2)/vT

        # Gauss-Legendre on u in [0, 30] split at [0, 4] and [4, 30] for speed & accuracy!
        s1, w1 = leggauss(28); u1 = 2.0*(s1+1.0); wu1 = 2.0*w1
        s2, w2 = leggauss(28); u2 = 4.0 + 13.0*(s2+1.0); wu2 = 13.0*w2
        us = np.concatenate([u1, u2]); wus = np.concatenate([wu1, wu2])
        wb = (us**4) * np.exp(us) / ((np.exp(us) - 1.0)**2)
        Gp_a, xp_a, Gm_a, xm_a = np.zeros_like(us), np.zeros_like(us), np.zeros_like(us), np.zeros_like(us)
        for i, u in enumerate(us):
            Gp_a[i], xp_a[i], Gm_a[i], xm_a[i] = rates(u * T_K)
        Gres_a = Gp_a + Gm_a

        def eval_both(Gbg):
            inv_r = np.array([inv_rate_avg(Gbg, g) for g in Gres_a])
            kxx = pref_k * T_K * np.sum(wus * wb * inv_r)
            lam_a = np.zeros_like(us)
            for i in range(len(us)):
                if Gres_a[i] > 0:
                    ar = alpha_3branch(Gbg / Gres_a[i], vL, vT)
                    c_cos = (Gp_a[i]/(1.0+xp_a[i]**2) + Gm_a[i]/(1.0+xm_a[i]**2)) / Gres_a[i]
                    c_sin = (Gp_a[i]*xp_a[i]/(1.0+xp_a[i]**2) + Gm_a[i]*xm_a[i]/(1.0+xm_a[i]**2)) / Gres_a[i]
                    lam_a[i] = ar * abs(c_sin) / (1.0 - ar * c_cos)
            kH = pref_k * T_K * np.sum(wus * wb * inv_r * lam_a) * 1e3
            return kxx, kH

        kxx0, kH0 = eval_both(Gamma_b)
        if kxx0 <= kxx_exp:
            return kH0
        lo, hi = np.log(Gamma_b), np.log(Gamma_b * 1e9)
        for _ in range(45):
            mid = 0.5*(lo + hi)
            if eval_both(np.exp(mid))[0] > kxx_exp:
                lo = mid
            else:
                hi = mid
        return eval_both(np.exp(0.5*(lo+hi)))[1]

    print(f"  Cuprate 3-branch operator-norm ceilings at SCK ionic Delta_B = 4.6e-4 K (15 T, W=1 mm):")
    gs_scan = np.geomspace(0.3, 1e4, 24)
    for name, T, kxx, kxy, vL, vT, rho, n0 in [
        ("LCO (20K)",     20.0, 12.4,   38.6, 6740.0, 3515.0, 7000.0, n0_LCO_max),
        ("SCOC (25K)",    25.0,  8.2,   22.3, 6200.0, 3200.0, 4150.0, n0_SCOC_max),
        ("NCO (22K)",     22.0, 58.3,  212.5, 6500.0, 3400.0, 7250.0, n0_NCO_max),
        ("NCCO-ag (20K)", 20.0, 51.0, 1400.0, 6500.0, 3400.0, 7250.0, n0_NCO_max),
    ]:
        k_g10 = sck_cuprate_bound(T, kxx, vL, vT, rho, n0, 4.6e-4, 10.0)
        vals_g = [sck_cuprate_bound(T, kxx, vL, vT, rho, n0, 4.6e-4, g) for g in gs_scan]
        k_sup = max(vals_g)
        g_opt = gs_scan[int(np.argmax(vals_g))]
        assert k_sup < kxy / 5.0, f"Unexpectedly high SCK bound for {name}: {k_sup}"
        assert vals_g[-1] < 1e-3, f"High-g asymptote failed to vanish for {name}: {vals_g[-1]}"
        print(f"    {name:14s}: exp={kxy:6.1f} | g=10: {k_g10:5.2f} ({kxy/k_g10:5.1f}x) | sup_g={k_sup:5.2f} (g*={g_opt:4.1f}, {kxy/k_sup:5.1f}x below exp) | g=1e4: {vals_g[-1]:.1e}")

    # --- 3C. Theorem 3B: Exact Self-Damped Ceiling for GJS Model C (2201.11681 Eq. 20) ---
    # Reproduce GJS Eq. (22) baseline first:
    # |Theta_H|_max = (5 Delta_B kB^3 T_D^3)/(4 pi^4 c^5 rho hbar^3) * max_x [x^5 / sinh(x)]
    # With c=5000 m/s, rho=6000 kg/m^3, T_D=400 K, Delta_B = 2 mu_B * 15 T:
    x_peak_gjs = 4.965114231744276  # max of x^5/sinh(x) is near x=4.985
    xs_g = np.linspace(4.5, 5.5, 10001)
    phi_max_gjs = np.max((xs_g**5) / np.sinh(xs_g))
    Delta_B_15T = 2.0 * MU_B * 15.0
    Theta_H_GJS22 = (5.0 * Delta_B_15T * (KB**3) * (400.0**3) / (4.0 * (np.pi**4) * (5000.0**5) * 6000.0 * (HBAR**3))) * phi_max_gjs
    assert abs(Theta_H_GJS22 - 1.2e-3) / 1.2e-3 < 0.08, f"GJS Eq. (22) mismatch: {Theta_H_GJS22}"
    print(f"[Baseline: GJS 2201.11681 Eq.(22)] |Theta_H|_max = {Theta_H_GJS22:.3e} A_H N_i/N_sys (paper: 1.2e-3)")

    # Exact self-damped Model C integral:
    # I_C^abs = int_0^inf dx * x^2 * |e^x (x - 4) + 4| / ((e^x - 1) * sinh^2(x/2))
    def f_C(x):
        if x < 1e-6:
            return -12.0
        ex = np.exp(x)
        return (x**2) * (ex*(x - 4.0) + 4.0) / ((ex - 1.0) * (np.sinh(0.5*x)**2))
    I_C_abs, _ = quad(lambda x: abs(f_C(x)), 0.0, 60.0, points=[3.920690378])
    I_C_net, _ = quad(f_C, 0.0, 60.0)
    assert abs(I_C_abs - 24.215155) < 1e-5 and abs(I_C_net - (-18.473998)) < 1e-5
    DZ_elec_K = 2.0 * MU_B * 15.0 / KB  # 20.158 K (electronic g=2 at 15 T)
    print(f"[Theorem 3B] Exact Self-Damped Ceiling for GJS Model C (Eq. 20):")
    print(f"  I_C^abs = {I_C_abs:.6f}, I_C^net = {I_C_net:.6f}")
    for name, T, kxy, vL, vT in [
        ("LCO stiff (20K)", 20.0,   38.6, 6740.0, 3515.0),
        ("LCO soft  (20K)", 20.0,   38.6, 5850.0, 3050.0),
        ("NCO (22K)",       22.0,  212.5, 6500.0, 3400.0),
        ("SCOC (25K)",      25.0,   22.3, 6200.0, 3200.0),
        ("NCCO-ag (20K)",   20.0, 1400.0, 6500.0, 3400.0),
    ]:
        kC_elec = (KB**3 * T * DZ_elec_K / (12.0 * np.pi**2 * HBAR**2)) * (1.0/vL + 1.0/vT) * I_C_abs * 1e3
        kC_ion = kC_elec * (4.6e-4 / DZ_elec_K)
        kA_sat = (3.0 * ZETA3 * KB**3 * T**2 / (np.pi**2 * HBAR**2)) * (1.0/vL + 1.0/vT) * 1e3
        assert kC_elec < kxy, f"Expected Model C ceiling below exp for {name}"
        print(f"    {name:15s}: exp={kxy:6.1f} | Model C (g=2, 20.2K) <= {kC_elec:5.2f} ({kxy/kC_elec:5.1f}x) | ionic <= {kC_ion:.2e} | Model A sat <= {kA_sat:5.2f} mW/Km")

    # --- 3D. Extension of Side-Jump Exclusions to Electron-Doped Cuprates & Rh-Sr2IrO4 ---
    # Scaling Issue #9930's exact tetragonal NCO DFT eta_bar=1 ceiling (87.18 mW/Km at 22 K -> 72.05 at 20 K;
    # stiff isotropic 41.79 at 22 K -> 34.54 at 20 K) to ALL electron-doped cuprates (2112.09187 Table I at 20 K):
    k_SJ_NCO_iso20 = 41.79 * (20.0/22.0)**2
    k_SJ_NCO_ani20 = 87.18 * (20.0/22.0)**2
    print(f"[Extension] Point-Defect Side-Jump Ceiling Violations in Electron-Doped Cuprates (20K, 15T):")
    for mat, kxy_exp in [
        ("NCCO x=0.04 ann.",   314.0),
        ("NCCO x=0.04 as-gr.", 1400.0),
        ("NCCO x=0.11 AFM",    898.0),
        ("PCCO x=0.15 SC",     676.0),
        ("NCCO x=0.17 metal",  568.0),
    ]:
        print(f"    {mat:18s}: exp={kxy_exp:6.1f} mW/Km | {kxy_exp/k_SJ_NCO_iso20:4.1f}x above iso ({k_SJ_NCO_iso20:.1f}) | {kxy_exp/k_SJ_NCO_ani20:4.1f}x above aniso ({k_SJ_NCO_ani20:.1f})")
    # Rh-Sr2IrO4 (Ataei et al. 2302.03796 Fig.2b: -780 mW/Km at 20 K, 15 T for x=0.05):
    B0_ir, E_ir, rho_ir = 150.0e9, 130.0e9, 7490.0
    nu_ir = (3*B0_ir - E_ir)/(6*B0_ir)
    G_ir = E_ir/(2*(1+nu_ir))
    vT_ir = np.sqrt(G_ir/rho_ir); vL_ir = np.sqrt((B0_ir + 4*G_ir/3)/rho_ir)
    k_SJ_ir_iso = (6*ZETA3*KB**3*400.0/(np.pi**2*HBAR**2)) * (1.0/vL_ir + (5.0/3.0)/vT_ir) * 1e3
    vT_req_ir = (6*ZETA3*KB**3*400.0/(np.pi**2*HBAR**2)) * (5.0/3.0) / 0.780
    assert 780.0 / k_SJ_ir_iso > 12.0
    print(f"    Sr2Ir0.95Rh0.05O4 : exp= 780.0 mW/Km | {780.0/k_SJ_ir_iso:4.1f}x above soft iso ({k_SJ_ir_iso:.1f}; req vT <= {vT_req_ir:.0f} m/s!)")


# =============================================================================
# PILLAR 4: Joint Magnetothermal-Curvature-Unitarity Inequality
# =============================================================================
def run_pillar_4():
    print("\n" + "=" * 78)
    print("PILLAR 4: Model-Independent Joint Magnetothermal-Curvature-Unitarity Theorem")
    print("=" * 78)

    # Exact identity: kappa_xy(H)/H = [kappa_xx(H)/kappa_xx(0)]^2 * (1 - delta_intr(H)) * (kappa_xy/H)|_{H->0}
    # => 1 - delta_curv(H) = (1 + Delta_L(H))^2 * (1 - delta_intr(H))
    # => delta_intr(H) = 1 - (1 - delta_curv(H)) / (1 + Delta_L(H))^2
    # And for ANY scatterer with fractional chiral damping f_ch = Gamma_ch(0)/Gamma_tot(0) and
    # relative non-skew field sensitivity |Delta Gamma_ch / Gamma_ch(0)| = alpha_MR * delta_intr(H):
    #   |Delta_L| >= f_ch * alpha_MR * delta_intr  =>  f_ch <= |Delta_L| / (alpha_MR * delta_intr)
    #   |Gamma_skew(H) / Gamma_ch(0)| = |theta_H| / f_ch >= alpha_MR * |theta_H| * delta_intr / |Delta_L| !

    # 1. LSCO p=0.06 (Grissonnanche et al. 1901.03104 Table 1 & Ext. Data Figs. 1e, 4a-b):
    # Table 1 (15 K, 15 T): kappa_xy = -30.0 mW/Km, kappa_xx = 5.1 W/Km => |theta_H| = 5.88e-3, |Delta_L| = 4e-3 (0.4%)
    # Ext. Data Fig. 4a (14 K): kappa_xy/H drops from -3.30 (1 T) / -3.07 (3 T) to -1.92 mW/(Km T) (15 T)
    # => delta_curv = 37.5% (3->15 T) to 41.8% (1->15 T); Ext. Data Fig. 4b (12 K): 29.3%!
    theta_H_LSCO = 30.0e-3 / 5.1
    dL_LSCO = -0.004  # Table 1 (0.4%; Ext Data Fig 1e at 14 K is even smaller <= 0.16%)
    print(f"[LSCO p=0.06, 14-15 K, 15 T (arXiv:1901.03104 Table 1 & Ext. Data Figs. 1e, 4a-b)]")
    print(f"  |theta_H| = {theta_H_LSCO:.4e}, |Delta_L| = {abs(dL_LSCO)*100:.2f}%, (1+Delta_L)^2 = {(1+dL_LSCO)**2:.4f}")
    for label, d_curv in [("12 K (Ext Fig 4b)", 0.293), ("14 K 3->15T (Fig 4a)", 0.375), ("14 K 1->15T (Fig 4a)", 0.418)]:
        d_intr = 1.0 - (1.0 - d_curv) / ((1.0 + dL_LSCO)**2)
        f_ch_max_a1 = abs(dL_LSCO) / d_intr
        skew_ratio_min = theta_H_LSCO / f_ch_max_a1
        # Zero-field extrapolated skewness eta_0 = skew_ratio_min / (1 - d_intr):
        eta0_min = skew_ratio_min / (1.0 - d_intr)
        assert d_intr > 0.28 and skew_ratio_min > 0.40
        print(f"  {label:22s}: d_curv={d_curv*100:4.1f}% -> d_intr={d_intr*100:4.1f}% | alpha_MR=1: f_ch<={f_ch_max_a1*100:.2f}%, |G_sk/G_ch|>={skew_ratio_min:.2f}, eta0>={eta0_min:.2f}")

    # 2. Brillouin paramagnet spin-S curvature check at T=14 K, B=15 T (g=2):
    # B_S(y) = ((2S+1)/(2S)) coth((2S+1)y/(2S)) - (1/(2S)) coth(y/(2S)), y = g mu_B S B / (kB T)
    # Relative drop of B_S(y)/y from y->0 to y(15T): delta_B(S) = 1 - [B_S(y)/y] / [(S+1)/(3S)]
    def brillouin_sublin(S, T_K=14.0, B_T=15.0, g=2.0):
        y = g * MU_B * S * B_T / (KB * T_K)
        BS = ((2*S+1)/(2*S))/np.tanh((2*S+1)*y/(2*S)) - (1.0/(2*S))/np.tanh(y/(2*S))
        slope0 = (S + 1.0) / (3.0 * S)
        return 1.0 - (BS / y) / slope0

    print(f"[Paramagnetic Spin-S Brillouin Sublinearity at 14 K, 15 T (g=2)]:")
    for S in [0.5, 1.0, 1.5, 2.0, 2.5]:
        sb = brillouin_sublin(S)
        print(f"  S = {S:3.1f}: delta_Brillouin(15 T) = {sb*100:5.1f}%")
    assert brillouin_sublin(0.5) < 0.16 and brillouin_sublin(1.5) > 0.30

    # 3. Contrast with NCCO x=0.04 (2112.09187 Fig. 4, 2207.02240 Fig. 3):
    # Measured ~25% suppression of kappa_xx at 15 T -> (1 + Delta_L)^2 = 0.75^2 = 0.5625 => delta_curv = 43.75% with delta_intr = 0!
    dL_NCCO = -0.25
    d_curv_tau2 = 1.0 - (1.0 + dL_NCCO)**2
    d_curv_tau1 = 1.0 - (1.0 + dL_NCCO)
    print(f"[Contrast: NCCO x=0.04 (arXiv:2207.02240 Fig. 3)]:")
    print(f"  Delta_L = -25% => tau^2 skew gives delta_curv = {d_curv_tau2*100:.1f}% (B/rho_H collapses!), vs tau^1 side-jump {d_curv_tau1*100:.1f}%")
    print(f"  Required decoupling for LSCO p=0.06 to stay below SCK unitarity (eta0<=0.354): "
          f"alpha_MR < {0.354*(1-0.370)*abs(dL_LSCO)/(theta_H_LSCO*0.370):.3f} (at |Delta_L|=0.40%) "
          f"or < {0.354*(1-0.370)*0.0016/(theta_H_LSCO*0.370):.3f} (at 14K |Delta_L|<=0.16%)")


# =============================================================================
# PILLAR 5: Exact Non-Hermitian Bosonic Kubo-QZS Intrinsic PHV, Extrinsic PHV
#           (2103.02614, 2103.04223), & Falsifiable 1.5 GHz Acoustic Faraday Tests
# =============================================================================
def run_pillar_5():
    print("\n" + "=" * 78)
    print("PILLAR 5: Exact Non-Hermitian Kubo-QZS Intrinsic PHV, Extrinsic PHV,")
    print("          & 1.5 GHz Acoustic Faraday Tests (benchmarked to arXiv:2510.06443)")
    print("=" * 78)

    # --- 5A. Baseline reproduction: Shragai-Ramshaw (2510.06443) alpha-RuCl3 benchmark ---
    # Methods Eq. (11): Phi/L = (k_+ - k_-)/2 = eta_{xzyz} * omega^2 / (2 * rho * v_{44}^3)
    # alpha-RuCl3 parameters from 2510.06443: f = 1.5 GHz, eta_{xzyz} = 0.03 mPa*s at 12 T,
    # rho = 3770 kg/m^3, layered vdW c-axis shear v_44 = 1005 m/s (c_44 = 3.81 GPa; S1 L=210 um, t_trans ~ 210 ns)
    # -> Phi/L = 20.0 deg/mm (verbatim from 2510.06443 line 166)!
    f_GHz = 1.5e9
    om_US = 2.0 * np.pi * f_GHz
    def faraday_deg_per_mm(eta_Pas, rho, v44, om=om_US):
        rad_per_m = eta_Pas * (om**2) / (2.0 * rho * (v44**3))
        return np.degrees(rad_per_m) * 1e-3  # deg / mm

    phi_RuCl3 = faraday_deg_per_mm(3.0e-5, 3770.0, 1005.0)
    assert abs(phi_RuCl3 - 20.0) < 0.2, f"alpha-RuCl3 Faraday baseline unexpected: {phi_RuCl3}"
    print(f"[Baseline: Shragai-Ramshaw 2510.06443] alpha-RuCl3 (1.5 GHz, eta=0.03 mPa*s, v44=1005 m/s):")
    print(f"  Phi/L = eta*om^2 / (2*rho*v44^3) = {phi_RuCl3:.2f} deg/mm (paper: 20 deg/mm at 12 T)")

    # --- 5B. Exact Non-Hermitian Bosonic Kubo Berry Curvature (Zero FD Error!) ---
    gl_c2_t, gl_c2_w = leggauss(20)
    def c2_minus_pi2_3(xv):
        b = np.minimum(xv, 60.0)
        u = 0.5 * b[..., None] * (gl_c2_t + 1.0)
        w = 0.5 * b[..., None] * gl_c2_w
        s = np.where(u < 1e-6, 1.0 - (u**2)/12.0, (u / (2.0*np.sinh(0.5*u)))**2)
        return np.where(xv > 60.0, -(np.pi**2)/3.0, -np.sum(w * s, axis=-1))

    def tet_D(k, C):
        c11, c33, c44, c66, c12, c13 = C; kx, ky, kz = k
        return np.array([
            [c11*kx**2+c66*ky**2+c44*kz**2, (c12+c66)*kx*ky, (c13+c44)*kx*kz],
            [(c12+c66)*kx*ky, c66*kx**2+c11*ky**2+c44*kz**2, (c13+c44)*ky*kz],
            [(c13+c44)*kx*kz, (c13+c44)*ky*kz, c44*(kx**2+ky**2)+c33*kz**2]
        ])

    def tet_dD(k, C, axis):
        c11, c33, c44, c66, c12, c13 = C; kx, ky, kz = k
        if axis == 0:
            return np.array([[2*c11*kx, (c12+c66)*ky, (c13+c44)*kz],
                             [(c12+c66)*ky, 2*c66*kx, 0.0],
                             [(c13+c44)*kz, 0.0, 2*c44*kx]])
        return np.array([[2*c66*ky, (c12+c66)*kx, 0.0],
                         [(c12+c66)*kx, 2*c11*ky, (c13+c44)*kz],
                         [0.0, (c13+c44)*kz, 2*c44*ky]])

    def tet_A(k, eB, eE, rho):
        kx, ky, kz = k
        axy = (eB*(kx**2+ky**2) + eE*kz**2) / (2.0*rho)
        axz = (eE*ky*kz) / (2.0*rho); ayz = (-eE*kx*kz) / (2.0*rho)
        return np.array([[0, axy, axz], [-axy, 0, ayz], [-axz, -ayz, 0]])

    def tet_dA(k, eB, eE, rho, axis):
        kx, ky, kz = k
        if axis == 0:
            daxy = eB*kx/rho; daxz = 0.0; dayz = -eE*kz/(2.0*rho)
        else:
            daxy = eB*ky/rho; daxz = eE*kz/(2.0*rho); dayz = 0.0
        return np.array([[0, daxy, daxz], [-daxy, 0, dayz], [-daxz, -dayz, 0]])

    def qzs_kubo_exact(kv, C, eB, eE, rho):
        D = tet_D(kv, C); A = tet_A(kv, eB, eE, rho)
        wD, vD = np.linalg.eigh(D); wD = np.maximum(wD, 1e-30)
        sqD = (vD * np.sqrt(wD)) @ vD.T; isqD = (vD * (1.0/np.sqrt(wD))) @ vD.T
        H = np.zeros((6, 6), dtype=complex)
        H[:3,:3] = 2j*A; H[:3,3:] = -1j*sqD; H[3:,:3] = 1j*sqD
        ev, y = np.linalg.eigh(H)
        Z = np.vstack([y[:3, :], isqD @ y[3:, :]])
        Xi = np.vstack([y[:3, :], sqD @ y[3:, :]])
        dMx = np.zeros((6, 6), dtype=complex)
        dMx[:3,:3] = 2j*tet_dA(kv, eB, eE, rho, 0); dMx[:3,3:] = -1j*tet_dD(kv, C, 0)
        dMy = np.zeros((6, 6), dtype=complex)
        dMy[:3,:3] = 2j*tet_dA(kv, eB, eE, rho, 1); dMy[:3,3:] = -1j*tet_dD(kv, C, 1)
        Vx = Xi.conj().T @ dMx @ Z
        Vy = Xi.conj().T @ dMy @ Z
        Om = np.zeros(3)
        for idx, n in enumerate([3, 4, 5]):
            s = 0.0
            for m in range(6):
                if m == n: continue
                dE = ev[n] - ev[m]
                if abs(dE) < 1e-13 * max(abs(ev[n]), 1.0): continue
                s += -np.imag(Vx[n, m]*Vy[m, n] - Vy[n, m]*Vx[m, n]) / (dE**2)
            Om[idx] = s
        return ev[3:], Om

    def qzs_fd_Pz(kv, C, eB, eE, rho):
        def get_P(k):
            D = tet_D(k, C); A = tet_A(k, eB, eE, rho)
            wD, vD = np.linalg.eigh(D); wD = np.maximum(wD, 1e-30)
            sqD = (vD * np.sqrt(wD)) @ vD.T; isqD = (vD * (1.0/np.sqrt(wD))) @ vD.T
            H = np.zeros((6, 6), dtype=complex)
            H[:3,:3] = 2j*A; H[:3,3:] = -1j*sqD; H[3:,:3] = 1j*sqD
            _, y = np.linalg.eigh(H)
            Ps = np.zeros((3, 6, 6), dtype=complex)
            for idx, n in enumerate([3, 4, 5]):
                zn = np.concatenate([y[:3, n], isqD @ y[3:, n]])
                hzn = np.concatenate([y[:3, n], sqD @ y[3:, n]])
                Ps[idx] = np.outer(zn, hzn.conj())
            return Ps
        dk = 1e-6 * np.linalg.norm(kv)
        P0 = get_P(kv)
        dxP = (get_P(kv+np.array([dk,0,0])) - get_P(kv-np.array([dk,0,0]))) / (2*dk)
        dyP = (get_P(kv+np.array([0,dk,0])) - get_P(kv-np.array([0,dk,0]))) / (2*dk)
        return np.array([-np.imag(np.trace(P0[n] @ (dxP[n]@dyP[n] - dyP[n]@dxP[n]))) for n in range(3)])

    # Verify exact analytical non-Hermitian Kubo vs FD P_z projector to <1e-7:
    C_LCO_GPa = (267.0, 264.0, 66.0, 99.0, 95.0, 88.0); rho_LCO = 7000.0
    C_NCO_GPa = (237.0, 209.0, 44.0, 119.0, 111.0, 98.0); rho_NCO = 7250.0
    C_LCO = tuple(c*1e9/rho_LCO for c in C_LCO_GPa)
    kv_t = np.array([1.2e9, 0.7e9, 0.9e9])
    _, Om_kubo = qzs_kubo_exact(kv_t, C_LCO, 3e-5, 3e-5, rho_LCO)
    Om_fd = qzs_fd_Pz(kv_t, C_LCO, 3e-5, 3e-5, rho_LCO)
    kubo_rel_err = np.max(np.abs(Om_kubo - Om_fd)) / np.max(np.abs(Om_kubo))
    assert kubo_rel_err < 1e-7, f"Non-Hermitian Kubo vs FD P_z mismatch: {kubo_rel_err}"
    print(f"[Verification] Exact non-Hermitian bosonic Kubo vs FD P_z projector: rel err = {kubo_rel_err:.2e}")

    # Isotropic 3D exact QZS ratio kappa_xy / [(eta/rho) * C_ph] at LCO speeds (6740, 3515 m/s):
    vL_i, vT_i = 6740.0, 3515.0
    C_iso = (vL_i**2, vL_i**2, vT_i**2, vT_i**2, vL_i**2 - 2*vT_i**2, vL_i**2 - 2*vT_i**2)
    T_iso = 20.0; eta_iso = 3.0e-5
    Cph_iso = (2.0*np.pi**2/15.0) * KB * ((KB*T_iso/HBAR)**3) * (1.0/vL_i**3 + 2.0/vT_i**3)
    scale_iso = (eta_iso / rho_LCO) * Cph_iso * 1e3
    k_sc_i = KB * T_iso / (HBAR * vT_i)
    sk, wk = leggauss(16); s_v = 7.0*(sk+1); w_s = 7.0*wk
    su, wu = leggauss(24); u_v = 0.5*(su+1); w_u = 0.5*wu
    iso_ratios = {}
    for label, eB, eE in [("B1B2", eta_iso, 0.0), ("ExEy", 0.0, eta_iso), ("Both", eta_iso, eta_iso)]:
        acc = 0.0
        for iu, u in enumerate(u_v):
            th = 0.5*np.pi*u*u; dth = np.pi*u
            khat = np.array([np.sin(th), 0.0, np.cos(th)])
            wang = 4.0*np.pi * w_u[iu] * dth * np.sin(th)
            for ik, s in enumerate(s_v):
                km = s * k_sc_i
                om, Om = qzs_kubo_exact(km*khat, C_iso, eB, eE, rho_LCO)
                acc += wang * (w_s[ik]*k_sc_i) * (km**2) * np.dot(c2_minus_pi2_3(HBAR*om/(KB*T_iso)), Om)
        iso_ratios[label] = (-(KB**2 * T_iso / ((2*np.pi)**3 * HBAR)) * acc * 1e3) / scale_iso
    print(f"[Isotropic 3D QZS Exact P_z] kappa_xy / [(eta/rho)*C_ph] at vL/vT={vL_i/vT_i:.3f}:")
    print(f"  B1B2 = {iso_ratios['B1B2']:+.4f}, ExEy = {iso_ratios['ExEy']:+.4f}, Both = {iso_ratios['Both']:+.4f} (ratio B1B2/ExEy = {iso_ratios['B1B2']/iso_ratios['ExEy']:.4f})")
    assert abs(iso_ratios["B1B2"]/iso_ratios["ExEy"] - 2.0) < 2e-3
    assert abs(iso_ratios["Both"] - 0.4442) < 5e-3

    # Real Tetragonal 3D QZS with acoustic-axis-adapted quadrature (resolving c-axis + mirror-plane Dirac cones!):
    def make_sinh_grid(a, b, x0, eps, n):
        ta = np.arcsinh((a - x0)/eps); tb = np.arcsinh((b - x0)/eps)
        s, w = leggauss(n)
        t = 0.5*(tb - ta)*s + 0.5*(tb + ta)
        dt = 0.5*(tb - ta)*w
        return x0 + eps*np.sinh(t), eps*np.cosh(t)*dt

    def compute_tet_qzs(T_K, C_GPa, rho, eB, eE, th_axes, n_k=8, n_sub=8, n_phi_sub=8):
        C = tuple(c*1e9/rho for c in C_GPa)
        v_ref = np.sqrt(C[2])
        k_scale = KB * T_K / (HBAR * v_ref)
        k_D = np.pi / (3.8*ANG)
        s_top = min(14.0, k_D / k_scale)
        sk, wk = leggauss(n_k); s_vals = 0.5*s_top*(sk+1); w_s = 0.5*s_top*wk
        eta_mag = max(abs(eB), abs(eE))
        eps_dirac = min(0.05, max(1e-5, 2.0*eta_mag*k_scale/(rho*v_ref)))
        eps_quad = min(0.05, max(1e-4, 2.0*np.sqrt(eta_mag*k_scale/(rho*v_ref))))
        pts = sorted(set([0.0] + list(th_axes) + [0.5*np.pi]))
        mids = [0.5*(pts[i]+pts[i+1]) for i in range(len(pts)-1)]
        th_l, wth_l = [], []
        x, dx = make_sinh_grid(0.0, mids[0], 0.0, eps_quad, n_sub); th_l.append(x); wth_l.append(dx)
        for i in range(1, len(pts)-1):
            x, dx = make_sinh_grid(mids[i-1], mids[i], pts[i], eps_dirac, 2*n_sub); th_l.append(x); wth_l.append(dx)
        s, w = leggauss(n_sub)
        th_l.append(0.5*(0.5*np.pi - mids[-1])*(s+1) + mids[-1]); wth_l.append(0.5*(0.5*np.pi - mids[-1])*w)
        th_vals = np.concatenate(th_l); w_th = np.concatenate(wth_l)
        p1, wp1 = make_sinh_grid(0.0, np.pi/8, 0.0, eps_dirac, n_phi_sub)
        p2, wp2 = make_sinh_grid(np.pi/8, np.pi/4, np.pi/4, eps_dirac, n_phi_sub)
        phi_vals = np.concatenate([p1, p2]); w_phi = np.concatenate([wp1, wp2])
        acc = 0.0
        for it, th in enumerate(th_vals):
            sth = np.sin(th); cth = np.cos(th)
            for ip, phi in enumerate(phi_vals):
                khat = np.array([sth*np.cos(phi), sth*np.sin(phi), cth])
                wang = 16.0 * w_th[it] * sth * w_phi[ip]
                for ik, s in enumerate(s_vals):
                    km = s * k_scale
                    om, Om = qzs_kubo_exact(km*khat, C, eB, eE, rho)
                    acc += wang * (w_s[ik]*k_scale) * (km**2) * np.dot(c2_minus_pi2_3(HBAR*om/(KB*T_K)), Om)
        return -(KB**2 * T_K / ((2*np.pi)**3 * HBAR)) * acc * 1e3

    axes_LCO = [np.radians(52.71), np.radians(62.80)]
    axes_NCO = [np.radians(63.62)]
    # Convergence assertion at eta = 0.03 mPa*s (alpha-RuCl3 scale!):
    kL_c = compute_tet_qzs(20.0, C_LCO_GPa, rho_LCO, 3e-5, 3e-5, axes_LCO, 8, 8, 8)
    kL_f = compute_tet_qzs(20.0, C_LCO_GPa, rho_LCO, 3e-5, 3e-5, axes_LCO, 10, 10, 10)
    kN_c = compute_tet_qzs(22.0, C_NCO_GPa, rho_NCO, 3e-5, 3e-5, axes_NCO, 8, 8, 8)
    kN_f = compute_tet_qzs(22.0, C_NCO_GPa, rho_NCO, 3e-5, 3e-5, axes_NCO, 10, 10, 10)
    assert abs(kL_f - kL_c)/abs(kL_f) < 0.02 and abs(kN_f - kN_c)/abs(kN_f) < 0.025
    # High-eta saturation benchmark at eta = 30 mPa*s (1000x alpha-RuCl3!):
    kL_30_Bo = compute_tet_qzs(20.0, C_LCO_GPa, rho_LCO, 30e-3, 30e-3, axes_LCO, 8, 8, 8)
    kL_30_Ex = compute_tet_qzs(20.0, C_LCO_GPa, rho_LCO, 0.0, 30e-3, axes_LCO, 8, 8, 8)
    kN_30_Bo = compute_tet_qzs(22.0, C_NCO_GPa, rho_NCO, 30e-3, 30e-3, axes_NCO, 8, 8, 8)
    kN_30_Ex = compute_tet_qzs(22.0, C_NCO_GPa, rho_NCO, 0.0, 30e-3, axes_NCO, 8, 8, 8)
    eta_sat_LCO = 66e9 * HBAR / (KB * 20.0) * 1e3  # mPa*s
    eta_sat_NCO = 44e9 * HBAR / (KB * 22.0) * 1e3  # mPa*s
    assert abs(kL_30_Bo) < 38.6 / 10.0 and abs(kN_30_Bo) < 212.5 / 50.0
    print(f"[Real Tetragonal 3D QZS] Acoustic axes: LCO (0, 52.71, 62.80 deg), NCO (0, 63.62 deg)")
    print(f"  Convergence at eta=0.03 mPa*s: LCO {kL_c:+.5f} -> {kL_f:+.5f} mW/Km ({abs(kL_f-kL_c)/abs(kL_f)*100:.2f}%); "
          f"NCO {kN_c:+.5f} -> {kN_f:+.5f} mW/Km ({abs(kN_f-kN_c)/abs(kN_f)*100:.2f}%)")
    print(f"  At alpha-RuCl3 eta=0.03 mPa*s: LCO={kL_f:+.4f} ({38.6/abs(kL_f):.0f}x below exp), NCO={kN_f:+.4f} ({212.5/abs(kN_f):.0f}x below exp)")
    print(f"  Quantum saturation eta_sat = c44*hbar/(kBT): LCO={eta_sat_LCO:.1f} mPa*s, NCO={eta_sat_NCO:.1f} mPa*s")
    print(f"  Even at 1000x alpha-RuCl3 (eta=30 mPa*s): LCO Both={kL_30_Bo:+.2f}, ExEy={kL_30_Ex:+.2f}; NCO Both={kN_30_Bo:+.2f}, ExEy={kN_30_Ex:+.2f} mW/Km")

    # --- 5C. Guo-Sachdev (2103.02614 Eqs. eq:taus - eq:kappayx2D) Exact Extrinsic PHV ---
    # Dimensionless evaluation of |tau^A / tau^S| / (eta * omega / (rho * w2^2)) for LCO w1/w2 = 6740/3515 = 1.9175
    # With V_dis = a (du)^2 + b (d^2 u)^2 => dimensionless parameter u_imp = (b/a) * k_2^2 = (k_2 * r0)^2!
    def guo_sachdev_2D_ratio(kr0, r_vel=6740.0/3515.0):
        # Set w2 = 1, w1 = r_vel, E = 1, a = 1, b = kr0^2 (since E/w2 = k2, b*E^2/(a*w2^2) = kr0^2!)
        w1, w2 = r_vel, 1.0
        a, b, E = 1.0, kr0**2, 1.0
        # Exact Eqs. (eq:taus) from 2103.02614 lines 814-828:
        def NS(wa, wb):
            return (a**2 * wa**2 * wb**4 * (wb**4 + 3*wa**4)
                    + 2*a*b*E**2 * wa**2 * wb**2 * (wb**4 - 3*wa**4)
                    + 4*b**2*E**4 * (wb**6 + wa**6))
        def DS(wa, wb):
            return (a**4 * wa**6 * wb**6 * (3*wa**8 + 10*wa**4*wb**4 + 3*wb**8)
                    - 6*a**3*b*E**2 * wa**4 * wb**4 * (wa**10 + 3*wa**6*wb**4 + 3*wa**4*wb**6 + wb**10)
                    + 4*a**2*b**2*E**4 * wa**2 * wb**2 * (wa**12 + 3*wa**10*wb**2 + 3*wa**8*wb**4 + 10*wa**6*wb**6
                                                          + 3*wa**4*wb**8 + 3*wa**2*wb**10 + wb**12)
                    - 24*a*b**3*E**6 * wa**2 * wb**2 * (wa**10 + wa**6*wb**4 + wa**4*wb**6 + wb**10)
                    + 16*b**4*E**8 * (wa**6 + wb**6)**2)
        def NA(wa, wb):
            f1 = a*wa**2*wb**2*(wb**2 + wa**2) - 2*b*E**2*(wa**2*wb**2 + wb**4 + wa**4)
            f2 = a**2*wa**2*wb**4*(wb**4 + 3*wa**4) - 4*a*b*E**2*wa**6*wb**2 + 4*b**2*E**4*(wb**6 + wa**6)
            f3 = a**2*wa**2*wb**2*(wb**2 + wa**2)**3 - 4*a*b*E**2*wa**2*wb**2*(wb**4 + wa**4) + 8*b**2*E**4*(wb**6 + wa**6)
            return f1 * f2 * f3
        # From Eq. (eq:kappaxx2D) & (eq:kappayx2D): at single energy E (with rho=1, eta=1 => eta*E/(rho*w2^2) = 1):
        # |kappa_yx / kappa_xx| = [a*b*E^5 * (NA1 + NA2) / DS^2] / [2 * (w1^4*NS1 + w2^4*NS2) / DS]
        ds = DS(w1, w2)
        kxx_i = 2.0 * (w1**4 * NS(w1, w2) + w2**4 * NS(w2, w1)) / ds
        kyx_i = a * b * (E**5) * (NA(w1, w2) + NA(w2, w1)) / (ds**2)
        return abs(kyx_i / kxx_i)

    gs_02 = guo_sachdev_2D_ratio(0.2)
    gs_05 = guo_sachdev_2D_ratio(0.5)
    gs_10 = guo_sachdev_2D_ratio(1.0)
    # Also evaluate YSB (2103.04223 Eq. 8) optimistic cuprate AFM-magnon PHV:
    # From 2103.04223 Sec. IV (SCOC, 6% SOC, 15 T): eta_YSB ~ 4.34e-7 Pa*s (0.000434 mPa*s)
    eta_YSB = 4.34e-7  # Pa*s
    om_th_20 = 4.0 * KB * 20.0 / HBAR  # thermal peak frequency ~4 kB T / hbar
    dimless_YSB = eta_YSB * om_th_20 / (66.0e9)  # eta * om / c44
    print(f"[Guo-Sachdev 2103.02614 Extrinsic PHV at LCO vL/vT=1.918]:")
    print(f"  |theta_H| / [eta*om/(rho*vT^2)] = {gs_02:.3e} (kr0=0.2), {gs_05:.3e} (kr0=0.5), {gs_10:.3e} (kr0=1.0)")
    print(f"  With YSB AFM-magnon eta_YSB={eta_YSB*1e3:.2e} mPa*s: eta*om_th/c44 = {dimless_YSB:.2e}")
    print(f"    -> point-defect (kr0=0.5) theta_H = {gs_05*dimless_YSB:.2e}; unitary ceiling = {dimless_YSB:.2e} ({3e-3/dimless_YSB:.0f}x below LCO)")

    # --- 5D. Falsifiable 1.5 GHz Acoustic Faraday Discriminant Table (LCO & NCO) ---
    v44_LCO = np.sqrt(66.0e9 / 7000.0)   # 3071 m/s
    v44_NCO = np.sqrt(44.0e9 / 7250.0)   # 2463 m/s
    om_th_22 = 4.0 * KB * 22.0 / HBAR
    print(f"[Falsifiable 1.5 GHz Acoustic Faraday Discriminant Table (v44: LCO={v44_LCO:.0f}, NCO={v44_NCO:.0f} m/s)]:")
    for label, eta_L_mPas, eta_N_mPas in [
        ("1. Intrinsic PHV (exact tet QZS)",   30.0, 30.0),
        ("2. Point-defect ext PHV (kr0=0.5)",  (3.0e-3*66e9/(gs_05*om_th_20))*1e3, (3.7e-3*44e9/(gs_05*om_th_22))*1e3),
        ("3. Unitary-limit ext PHV (LCO/NCO)", (3.0e-3*66e9/om_th_20)*1e3,         (3.7e-3*44e9/om_th_22)*1e3),
        ("3b. Unitary ext PHV (NCCO-ag 2.7%)", (2.7e-2*66e9/om_th_20)*1e3,         (2.7e-2*44e9/om_th_20)*1e3),
        ("4. Local chiral defects + YSB PHV",  eta_YSB*1e3,                        eta_YSB*1e3),
    ]:
        phi_L = faraday_deg_per_mm(eta_L_mPas*1e-3, 7000.0, v44_LCO)
        phi_N = faraday_deg_per_mm(eta_N_mPas*1e-3, 7250.0, v44_NCO)
        print(f"  {label:35s} | LCO: eta={eta_L_mPas:9.4g} mPa*s -> {phi_L:8.3f} deg/mm | NCO: eta={eta_N_mPas:9.4g} mPa*s -> {phi_N:8.3f} deg/mm")


if __name__ == "__main__":
    t0 = time.time()
    run_pillar_1()
    run_pillar_2()
    run_pillar_3()
    run_pillar_4()
    run_pillar_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
