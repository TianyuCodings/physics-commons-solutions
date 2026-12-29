#!/usr/bin/env python3
"""Independent numerical verification for Physics Commons problem PC-4255 (PC-004255, rev. 2):
"Symmetry Obstructions, Kramers-Kronig & Saturation Bounds, and Experimental Constraints
 on Slow-Antiferromagnetic Mechanisms for the Cuprate Negative Thermal Hall Effect."

Dependencies: Python 3 standard library + numpy + scipy only (no network I/O).
Reproduces every analytical identity, symmetry check, parametric feasibility map,
quantum saturation ceiling, and ultrasound-calibrated bound reported in SOLUTION.md
and CHANGES.md, and asserts internal consistency.
"""

import time
import numpy as np
from scipy import integrate, optimize, special


def main():
    t0 = time.perf_counter()

    # =========================================================================
    # 1. EXACT PHYSICAL CONSTANTS & CALIBRATED La214 ACOUSTIC SCALES
    # =========================================================================
    kB = 1.380649e-23            # J / K (exact SI)
    hbar = 1.054571817e-34       # J s
    e_charge = 1.602176634e-19   # C
    muB = 9.2740100783e-24       # J / T
    NA = 6.02214076e23           # mol^-1
    L0 = (np.pi**2 / 3.0) * (kB / e_charge)**2
    zeta3 = float(special.zeta(3))

    B_ref = 15.0                 # T (standard cuprate thermal Hall field)
    Delta_B_J = 2.0 * muB * B_ref
    Delta_B_K = Delta_B_J / kB   # 20.151 K for g=2, B=15 T

    # La2CuO4 crystallographic & elastic scales (2103.04223, 2109.12117, 2201.11681)
    a0 = 3.8e-10                 # m (in-plane Cu-Cu spacing)
    c_lat = 13.2e-10             # m (conventional c-axis cell, 2 CuO2 layers)
    dz = c_lat / 2.0             # 6.6e-10 m (per-layer spacing)
    V_Cu = a0**2 * dz            # 95.304 A^3 per Cu formula unit
    n_Cu = 1.0 / V_Cu            # 1.0493e28 m^-3
    M_fu_LCO = (2 * 138.9055 + 63.546 + 4 * 15.999) * 1e-3 / NA
    rho_LCO = M_fu_LCO / V_Cu    # 7062.7 kg / m^3
    M_Cu = 63.546e-3 / NA        # kg

    rho_GJS, c_GJS, TD_GJS = 6000.0, 5000.0, 400.0   # Guo-Joshi-Sachdev (2201.11681)
    rho_SCK, v_SCK = 7000.0, 3900.0                   # Sun-Chen-Kivelson (2109.12117)
    J_K = 1500.0                                      # K (~130 meV superexchange)

    TD_ac_5000 = (hbar * c_GJS / kB) * (6.0 * np.pi**2 * n_Cu)**(1.0 / 3.0)
    TD_ac_3900 = (hbar * v_SCK / kB) * (6.0 * np.pi**2 * n_Cu)**(1.0 / 3.0)
    E_el_5000_K = M_fu_LCO * c_GJS**2 / kB
    E_el_3900_K = M_fu_LCO * v_SCK**2 / kB

    # Exact thermal integrals: I0 = int x^4 e^x/(e^x-1)^2 dx = 4 pi^4 / 15,
    #                          J1 = int x^3 e^x/(e^x-1)^2 dx = 6 zeta(3)
    I0_num, _ = integrate.quad(lambda x: x**4 * np.exp(x) / (np.exp(x) - 1.0)**2, 0.0, 100.0)
    J1_num, _ = integrate.quad(lambda x: x**3 * np.exp(x) / (np.exp(x) - 1.0)**2, 0.0, 100.0)
    I0 = 4.0 * np.pi**4 / 15.0
    J1 = 6.0 * zeta3
    assert abs(I0_num - I0) / I0 < 1e-12
    assert abs(J1_num - J1) / J1 < 1e-12

    print("=== 1. CONSTANTS & La2CuO4 ACOUSTIC SCALES ===")
    print(f"L0 = {L0:.6e} W Ohm/K^2; Delta_B(15 T, g=2) = {Delta_B_K:.3f} K")
    print(f"V_Cu = {V_Cu*1e30:.2f} A^3, n_Cu = {n_Cu:.4e} m^-3, rho_LCO = {rho_LCO:.1f} kg/m^3")
    print(f"3-branch acoustic T_D^ac: {TD_ac_5000:.1f} K (c=5000 m/s), {TD_ac_3900:.1f} K (v=3900 m/s)")
    print(f"Elastic cell energy m_cell*c^2/kB: {E_el_5000_K:.3e} K (5000 m/s), {E_el_3900_K:.3e} K (3900 m/s)")
    print(f"Thermal integrals: I0 = 4*pi^4/15 = {I0:.6f}, J1 = 6*zeta(3) = {J1:.6f}, J1/I0 = {J1/I0:.6f}")

    # =========================================================================
    # 2. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING (Theta_H vs rho_H)
    # =========================================================================
    print("\n=== 2. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING ===")
    # Digitized calibration of L_H(T)/L0 on pure-electronic Nd-LSCO p=0.24 (1901.03104 Fig. 2a; kappa_zy=0 in 2003.00111)
    nd24_cal = [
        (10.0, 2.50, 2.55),
        (20.0, 1.65, 1.90),
        (30.0, 1.15, 1.40),
        (45.0, 0.72, 0.88),
        (60.0, 0.50, 0.58),
        (90.0, 0.26, 0.28),
    ]
    LH_ratios = [kxy_T / L0sxy for _, kxy_T, L0sxy in nd24_cal]
    LH_min, LH_max = min(LH_ratios), 1.00
    assert 0.80 <= LH_min <= 0.85
    print(f"Nd-LSCO p=0.24 inelastic Hall Lorenz ratio L_H(T)/L0 in [{LH_min:.3f}, {LH_max:.3f}]")

    # Electronic subtraction on Nd-LSCO p=0.20 (1901.03104 Fig. 2b & ED Fig. 3d, 18 T scaled by 15/18 to 15 T)
    nd20_sub = [
        (10.0, -0.70, 0.20, 240.0),
        (15.0, -0.20, 0.30, 210.0),
        (20.0, +0.10, 0.43, 180.0),
        (30.0, +0.40, 0.55, 125.0),
    ]
    print("Nd-LSCO p=0.20 electronic-subtracted phonon kappa_xy^ph/T (scaled to 15 T, L_H/L0 in [0.818, 1.000]):")
    for T, ktot, L0s, kxxph_T in nd20_sub:
        kph_lo_mag = (ktot - LH_min * L0s) * (15.0 / 18.0)
        kph_hi_mag = (ktot - LH_max * L0s) * (15.0 / 18.0)
        assert kph_lo_mag < 0.0 and kph_hi_mag < 0.0
        th_lo = abs(kph_lo_mag) / kxxph_T
        th_hi = abs(kph_hi_mag) / kxxph_T
        print(f"  T={T:4.1f} K: kappa_xy^ph/T in [{kph_hi_mag:6.3f}, {kph_lo_mag:6.3f}] mW/K^2m, "
              f"|Theta_xy^ph| in [{th_lo*1e3:.2f}, {th_hi*1e3:.2f}] x 10^-3")

    # Exponential fits kappa_zy/T = A exp(-T/T0) + C (2003.00111 Fig. 3; mW/K^2 m)
    for name, A, C, T0 in [("La2CuO4 (p=0)", -4.9, -0.02, 17.5), ("Nd-LSCO (p=0.21)", -2.4, -0.04, 15.8)]:
        vals = {T: A * np.exp(-T / T0) + C for T in (15.0, 20.0, 40.0, 70.0)}
        print(f"  {name} kappa_zy/T fit (T0={T0} K): 15K={vals[15]:.2f}, 20K={vals[20]:.2f}, "
              f"40K={vals[40]:.2f}, 70K={vals[70]:.3f} mW/K^2m")

    # 7 Mott + hole-doped cuprate datasets at 15 T (1901.03104 Table 1, 2003.00111, 2007.05088 Table I)
    cuprates_mh = [
        # name, T(K), kappa_H (mW/K m), kappa_L (W/K m)
        ("Nd2CuO4 (p=0, xy)",     22.0, -212.5, 58.3),
        ("Sr2CuO2Cl2 (p=0, xy)",  25.0,  -22.3,  8.2),
        ("La2CuO4 (p=0, xy)",     20.0,  -38.6, 12.4),
        ("La2CuO4 (p=0, zy)",     20.0,  -30.0, 16.0),
        ("LSCO (p=0.06, xy)",     15.0,  -30.0,  5.1),
        ("Eu-LSCO (p=0.08, xy)",  15.0,  -13.2,  4.5),
        ("Nd-LSCO (p=0.21, zy)",  20.0,  -14.0,  2.9),
    ]
    thetas_mh = [abs(kH * 1e-3) / kL for _, _, kH, kL in cuprates_mh]
    rhos_mh = [abs(kH * 1e-3) / (kL**2) for _, _, kH, kL in cuprates_mh]
    kLs_mh = [kL for _, _, _, kL in cuprates_mh]
    spread_kL = max(kLs_mh) / min(kLs_mh)
    spread_th = max(thetas_mh) / min(thetas_mh)
    spread_rho = max(rhos_mh) / min(rhos_mh)
    cv_th = float(np.std(thetas_mh) / np.mean(thetas_mh))
    cv_rho = float(np.std(rhos_mh) / np.mean(rhos_mh))
    assert spread_rho > 8.0 * spread_th
    print(f"Mott + Hole-doped cuprates (7 datasets, kL spread {spread_kL:.1f}x):")
    print(f"  |Theta_H| = |kH/kL|   : range [{min(thetas_mh)*1e3:.2f}, {max(thetas_mh)*1e3:.2f}] x 10^-3, "
          f"spread={spread_th:.2f}x, CV={cv_th:.2f}")
    print(f"  |rho_H|   = |kH|/kL^2 : range [{min(rhos_mh):.2e}, {max(rhos_mh):.2e}] Km/W, "
          f"spread={spread_rho:.1f}x, CV={cv_rho:.2f}")

    # =========================================================================
    # 3. THEOREM 1: SYMMETRY CONSTRAINTS FOR MODELS B AND A (M_y^lat, C_{2x}, I)
    # =========================================================================
    print("\n=== 3. THEOREM 1: LATTICE-MIRROR (M_y^lat), PLANAR C_{2x}, INVERSION I & MODEL A RASHBA ===")

    def compute_KL_KT_vec(K):
        """Exact Eqs. (17)-(18) / (S136)-(S137) of Guo-Joshi-Sachdev (2201.11681)."""
        xx1, yy1, zz1 = K[..., 0, 0, 0], K[..., 1, 1, 0], K[..., 2, 2, 0]
        xx2, yy2, zz2 = K[..., 0, 0, 1], K[..., 1, 1, 1], K[..., 2, 2, 1]
        xy1, yx1 = K[..., 0, 1, 0], K[..., 1, 0, 0]
        xy2, yx2 = K[..., 0, 1, 1], K[..., 1, 0, 1]
        zx1, zy1, xz1, yz1 = K[..., 2, 0, 0], K[..., 2, 1, 0], K[..., 0, 2, 0], K[..., 1, 2, 0]
        zx2, zy2, xz2, yz2 = K[..., 2, 0, 1], K[..., 2, 1, 1], K[..., 0, 2, 1], K[..., 1, 2, 1]
        KL = (2.0 * (xy2 + yx2) * (xx1 - yy1) - 2.0 * (xy1 + yx1) * (xx2 - yy2)
              + zx1 * zy2 - zx2 * zy1 + xz1 * yz2 - xz2 * yz1
              + zx1 * yz2 - zx2 * yz1 - xz2 * zy1 + xz1 * zy2)
        KT = (-2.5 * ((xy1 + yx1) * (xx2 - yy2) - (xy2 + yx2) * (xx1 - yy1))
              + 0.5 * ((xy1 - yx1) * (xx2 + yy2) - (xy2 - yx2) * (xx1 + yy1))
              + zx1 * zy2 - zx2 * zy1 + 4.0 * xz1 * yz2 - 4.0 * xz2 * yz1
              + zz1 * (xy2 - yx2) + zz2 * (yx1 - xy1))
        return KL, KT

    def eval_cluster_K(bonds, J_b, beta_b, spins_N, B_vec, alpha_pd=0.0, D_rashba=0.0):
        rn = np.linalg.norm(bonds, axis=1)
        rhat = bonds / rn[:, None]
        N_s = spins_N.shape[0]
        h_eff = -np.broadcast_to(B_vec, (N_s, 3)).copy() + np.einsum('p,npa->na', J_b, spins_N)
        if alpha_pd != 0.0:
            s_dot_r = np.einsum('npa,pa->np', spins_N, rhat)
            h_eff += alpha_pd * np.einsum('np,pa->na', s_dot_r, rhat)
        if D_rashba != 0.0:
            zhat = np.array([0.0, 0.0, 1.0])
            Dv = np.zeros_like(bonds)
            Dv[:4] = D_rashba * np.cross(rhat[:4], zhat)
            h_eff += np.einsum('npc->nc', np.cross(spins_N, Dv[None, :, :]))
        Delta = np.linalg.norm(h_eff, axis=1)
        e3 = h_eff / Delta[:, None]
        ref = np.where((np.abs(e3[:, 0]) < 0.9)[:, None],
                       np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
        e1 = np.cross(ref, e3)
        e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
        e2 = np.cross(e3, e1)
        basis = np.stack([e1, e2, e3], axis=1)

        K_lab = -0.5 * np.einsum('p,pi,pj,npc->nijc', J_b * beta_b, bonds, rhat, spins_N)
        if alpha_pd != 0.0:
            s_dot_r = np.einsum('npa,pa->np', spins_N, rhat)
            K_lab += -0.5 * alpha_pd * np.einsum('p,pi,pj,np,pc->nijc', beta_b, bonds, rhat, s_dot_r, rhat)
        if D_rashba != 0.0:
            zhat = np.array([0.0, 0.0, 1.0])
            for p in range(4):
                rp, rhp = bonds[p], rhat[p]
                for i in range(3):
                    for j in range(3):
                        ej = np.zeros(3)
                        ej[j] = 1.0
                        dD = D_rashba * (-rp[i] / rn[p]) * np.cross(ej - 2.0 * rhp[j] * rhp, zhat)
                        K_lab[:, i, j, :] += 0.5 * np.cross(spins_N[:, p, :], dD[None, :])
        K_loc = np.einsum('nac,nijc->nija', basis, K_lab)
        KL, KT = compute_KL_KT_vec(K_loc)
        return Delta, KL, KT

    # 3a. Exact M_y^lat cancellation on 2000 random 3D non-coplanar Heisenberg+Zeeman clusters (Model B)
    bonds10 = np.array([
        [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0],
        [1, 1, 0], [1, -1, 0], [-1, 1, 0], [-1, -1, 0],
        [0, 0, 1], [0, 0, -1]
    ], dtype=float)
    J10 = np.array([1.0] * 4 + [0.3] * 4 + [0.05] * 2)
    beta10 = np.array([8.0] * 4 + [6.0] * 4 + [4.0] * 2)
    my_idx10 = [[k for k, bk in enumerate(bonds10) if np.allclose(bk, [b[0], -b[1], b[2]])][0] for b in bonds10]

    rng = np.random.default_rng(42)
    N_test = 2000
    raw10 = rng.normal(size=(N_test, 10, 3))
    raw10 /= np.linalg.norm(raw10, axis=2, keepdims=True)
    Bz_t = np.array([0.0, 0.0, 0.15])
    spins10 = 0.5 * (raw10 + 0.1 * (Bz_t[None, None, :] - np.einsum('npa,a->np', raw10, Bz_t)[:, :, None] * raw10))
    spins10_m = spins10[:, my_idx10, :]

    D1, kl1, kt1 = eval_cluster_K(bonds10, J10, beta10, spins10, Bz_t)
    D2, kl2, kt2 = eval_cluster_K(bonds10, J10, beta10, spins10_m, Bz_t)
    EZ1 = -np.einsum('a,npa->n', Bz_t, spins10)
    EZ2 = -np.einsum('a,npa->n', Bz_t, spins10_m)
    max_kl_pair = float(np.max(np.abs(kl1 + kl2)))
    max_kt_pair = float(np.max(np.abs(kt1 + kt2)))
    max_dD = float(np.max(np.abs(D1 - D2)))
    max_dEZ = float(np.max(np.abs(EZ1 - EZ2)))
    assert np.max(np.abs(kl1)) > 1.0
    assert max_kl_pair < 1e-12 and max_kt_pair < 1e-12 and max_dD < 1e-14 and max_dEZ < 1e-14
    print(f"Model B pure Heisenberg+Zeeman M_y^lat check (2000 random 3D clusters):")
    print(f"  max|KL_single|={np.max(np.abs(kl1)):.2f}, max|KL+KL_mirror|={max_kl_pair:.2e}, "
          f"max|KT+KT_mirror|={max_kt_pair:.2e}, max|dDelta|={max_dD:.2e}")

    # 3b. Exact C_{2x} cancellation for PLANAR B || x in tetragonal D_{4h} (BOTH Model B & Model A!)
    bonds8 = bonds10[:8]
    J8, beta8 = J10[:8], beta10[:8]
    c2x_idx8 = [[k for k, bk in enumerate(bonds8) if np.allclose(bk, [b[0], -b[1], -b[2]])][0] for b in bonds8]
    c2x_spin = np.array([1.0, -1.0, -1.0])
    Bx_t = np.array([0.05, 0.0, 0.0])
    raw8 = raw10[:, :8, :]
    spins8x = 0.5 * (raw8 + (Bx_t[None, None, :] - np.einsum('npa,a->np', raw8, Bx_t)[:, :, None] * raw8))
    spins8x_c2 = spins8x[:, c2x_idx8, :] * c2x_spin[None, None, :]

    _, klp1, ktp1 = eval_cluster_K(bonds8, J8, beta8, spins8x, Bx_t, alpha_pd=0.05, D_rashba=0.0)
    _, klp2, ktp2 = eval_cluster_K(bonds8, J8, beta8, spins8x_c2, Bx_t, alpha_pd=0.05, D_rashba=0.0)
    _, klr1, _ = eval_cluster_K(bonds8, J8, beta8, spins8x, Bx_t, alpha_pd=0.0, D_rashba=0.05)
    _, klr2, _ = eval_cluster_K(bonds8, J8, beta8, spins8x_c2, Bx_t, alpha_pd=0.0, D_rashba=0.05)
    assert np.max(np.abs(klp1 + klp2)) < 1e-12 and np.max(np.abs(ktp1 + ktp2)) < 1e-12
    assert np.max(np.abs(klr1 + klr2)) > 1.0
    print(f"Planar B||x C_{{2x}} check in tetragonal D_{{4h}} (Model B):")
    print(f"  With pseudodipolar SOC (alpha_pd=0.05): max|KL+KL_C2x|={np.max(np.abs(klp1+klp2)):.2e}, "
          f"max|KT+KT_C2x|={np.max(np.abs(ktp1+ktp2)):.2e} (EXACT ZERO)")
    print(f"  With M_z-breaking Rashba DM (D=0.05)  : max|KL+KL_C2x|={np.max(np.abs(klr1+klr2)):.2f} (C_{{2x}} broken)")

    # 3c. Model A symmetry audit: I-even, M_y-allowed (Rashba), C_{2x}-odd (exact planar obstruction), z-Rashba zy=0
    rngA = np.random.default_rng(2026)
    N_A = 5000
    K_A_ens = rngA.normal(size=(N_A, 3, 3))
    e3_ens = rngA.normal(size=(N_A, 3))
    e3_ens /= np.linalg.norm(e3_ens, axis=1, keepdims=True)
    D_c2x = np.diag([1.0, -1.0, -1.0])
    K_A_c2x = np.einsum('ij,njk,kl->nil', D_c2x, K_A_ens, D_c2x)
    e3_c2x = e3_ens @ D_c2x
    KA_orig = np.einsum('na,na->n', e3_ens, np.cross(K_A_ens[:, 0, :], K_A_ens[:, 1, :]))
    KA_c2x = np.einsum('na,na->n', e3_c2x, np.cross(K_A_c2x[:, 0, :], K_A_c2x[:, 1, :]))
    KA_inv = np.einsum('na,na->n', e3_ens, np.cross(-K_A_ens[:, 0, :], -K_A_ens[:, 1, :]))
    assert np.max(np.abs(KA_orig)) > 1.0
    assert np.max(np.abs(KA_orig + KA_c2x)) < 1e-14
    assert np.max(np.abs(KA_orig - KA_inv)) < 1e-14
    # Physical M_y on z-polarized Rashba: pi -> (+,-,+), sigma -> (-,+,-) leaves H_R invariant
    K_R = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    D_my_p = np.diag([1.0, -1.0, 1.0])
    D_my_s = np.diag([-1.0, 1.0, -1.0])
    assert np.allclose(D_my_p @ K_R @ D_my_s, K_R)
    assert np.allclose(np.cross(K_R[2, :], K_R[1, :]), np.zeros(3))  # zy invariant vanishes for pure z-Rashba
    print(f"Model A symmetry checks (5000 random K_{{i,alpha}} tensors):")
    print(f"  Planar C_{{2x}} (B||x): max|K_A|={np.max(np.abs(KA_orig)):.3f}, max|K_A + K_A^{{C2x}}|={np.max(np.abs(KA_orig+KA_c2x)):.2e} (EXACT ZERO)")
    print(f"  Inversion I          : max|K_A - K_A^I|={np.max(np.abs(KA_orig-KA_inv)):.2e} (EVEN under I; opposite defects add)")
    print(f"  Pure z-Rashba        : M_y-invariant (breaks M_y^lat via SOC), but K_A^(zy) = 0 identically")

    # 3d. Exact 3D-random-exchange linear-in-B Rashba chiral ratio for Model A
    r_rashba = Delta_B_K / 100.0  # Delta_0 = 100 K (peak x=5 at T=20 K), B = 15 T
    e3z_avg, _ = integrate.quad(lambda u: 0.5 * (u + r_rashba) / np.sqrt(1.0 + 2.0 * r_rashba * u + r_rashba**2), -1.0, 1.0)
    norm_avg, _ = integrate.quad(lambda u: 0.5 * (1.0 + (u + r_rashba)**2 / (1.0 + 2.0 * r_rashba * u + r_rashba**2)), -1.0, 1.0)
    assert abs(e3z_avg - (2.0 / 3.0) * r_rashba) < 1e-14
    f_chiral_A_rashba = e3z_avg / norm_avg  # = (1/2) * Delta_B / Delta_0 + O(r^3)
    print(f"Model A 3D-random-exchange Rashba (Delta_0=100 K, B=15 T, r={r_rashba:.5f}):")
    print(f"  <e_3z> = {e3z_avg:.6f} = (2/3)r exact, <1+e_3z^2> = {norm_avg:.6f}, f_chiral^(A,Rashba) = {f_chiral_A_rashba:.5f} (approx r/2={0.5*r_rashba:.5f})")

    # 3e. Canted Neel + staggered DM (2201.11681 SI Sec. 9B), bulk SOC calibration, and orbital flux J_chi
    bonds_vac = np.array([[1, 0, 0], [0, 1, 0], [0, -1, 0]], dtype=float)
    D_val = 0.02
    theta_c_LCO = Delta_B_K / (4.0 * J_K)  # 3.3586e-3

    def dm_canted_neel(D_signed, B_sign):
        S_nb = np.array([-0.5 * (1.0 if D_signed > 0 else -1.0), 0.0, 0.5 * B_sign * theta_c_LCO])
        spins_v = np.broadcast_to(S_nb, (1, 3, 3)).copy()
        b4 = np.vstack([bonds_vac, np.array([[0.0, 0.0, 1.0]])])
        s4 = np.concatenate([spins_v, np.zeros((1, 1, 3))], axis=1)
        J4 = np.array([1.0, 1.0, 1.0, 0.0])
        beta4 = np.array([8.0, 8.0, 8.0, 0.0])
        return eval_cluster_K(b4, J4, beta4, s4, np.zeros(3), alpha_pd=0.0, D_rashba=D_signed)

    dA_p, klA_p, ktA_p = dm_canted_neel(+D_val, +1.0)
    _, klB_p, ktB_p = dm_canted_neel(-D_val, +1.0)
    _, klA_m, ktA_m = dm_canted_neel(+D_val, -1.0)
    assert np.allclose(klA_p, klB_p) and np.allclose(klA_p, -klA_m)
    assert np.allclose(ktA_p, ktB_p) and np.allclose(ktA_p, -ktA_m)

    x_grid = np.linspace(0.05, 20.0, 40000)
    Phi_grid = x_grid**5 / np.sinh(x_grid)
    x_pk = float(x_grid[np.argmax(Phi_grid)])
    Phi_max = float(np.max(Phi_grid))
    Phi_over_tanh = Phi_max / np.tanh(0.5 * x_pk)
    Theta_DM_LCO = (1.0 / (4.0 * np.pi**3)) * ((abs(klA_p[0]) + abs(ktA_p[0])) * J_K**2) / (E_el_5000_K * (dA_p[0] * J_K)) * Phi_max
    print(f"Model B canted Neel + bulk staggered DM (D/J=0.02, theta_c={theta_c_LCO:.4e}):")
    print(f"  KL(A,+B)=KL(B,+B)={klA_p[0]:+.3e} J^2, KT={ktA_p[0]:+.3e} J^2 -> peak |Theta_H^(sj,DM)| = {Theta_DM_LCO:.2e}")

    Delta_m1, Delta_m2 = 26.0, 58.0  # K (1901.03104 p. 13)
    alpha_XY = Delta_m2**2 / (8.0 * J_K**2)
    D_over_J_ub = Delta_m2 / (2.0 * J_K)
    t_eV, tp_eV, U_eV = 0.43, 0.10, 3.5
    Phi_tri_c = e_charge * B_ref * (a0**2 / 2.0) / hbar
    J_chi_c_K = (24.0 * t_eV**2 * tp_eV / U_eV**2) * np.sin(Phi_tri_c) * e_charge / kB
    t_perp_sq_ratio = (a0 / dz)**2 / 250.0  # rho_zz/rho_xx = 250 (2003.00111 ED Fig. 4)
    Phi_tri_a = e_charge * B_ref * (a0 * dz / 2.0) / hbar
    J_chi_a_over_c = (Phi_tri_a / Phi_tri_c) * t_perp_sq_ratio
    print(f"Bulk LCO SOC scales (magnon gaps 26 K, 58 K): alpha_XY={alpha_XY:.2e}, D_bulk/J <= {D_over_J_ub:.4f} (bulk only)")
    print(f"Orbital flux J_chi (15 T): B||c -> {J_chi_c_K:.3f} K ({J_chi_c_K/J_K:.2e} J); B||a / B||c <= {J_chi_a_over_c:.2e}")

    # =========================================================================
    # 4. THEOREM 2: EXACT 6x6 KUBO, SPECTRAL WEIGHT & KRAMERS-KRONIG BOUNDS (A & B)
    # =========================================================================
    print("\n=== 4. THEOREM 2: EXACT 6x6 KUBO, DEBYE AUDIT & KRAMERS-KRONIG BOUNDS (MODELS B & A) ===")

    def phonon_basis(kvec, m, cL, cT):
        k = np.linalg.norm(kvec)
        khat = kvec / k
        theta = np.arccos(np.clip(khat[2], -1.0, 1.0))
        phi = np.arctan2(khat[1], khat[0])
        e1 = np.array([np.cos(theta) * np.cos(phi), np.cos(theta) * np.sin(phi), -np.sin(theta)])
        e2 = np.array([-np.sin(phi), np.cos(phi), 0.0])
        e3 = khat
        ws = np.array([cT * k, cT * k, cL * k])
        E = np.concatenate([ws, -ws])
        Ue = np.column_stack([e1, e2, e3])
        A_blk = np.zeros((6, 6), dtype=complex)
        A_blk[:3, :3] = Ue * (1.0 / np.sqrt(m * ws))[None, :]
        A_blk[3:, 3:] = Ue * np.sqrt(m * ws)[None, :]
        U_symp = (1.0 / np.sqrt(2.0)) * np.block([[np.eye(3), np.eye(3)], [-1j * np.eye(3), 1j * np.eye(3)]])
        M = A_blk @ U_symp
        return E, M, np.linalg.inv(M), Ue

    J_symp = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]]).astype(complex)

    def B_mat_B(kvec, K):
        B = np.zeros((6, 3), dtype=complex)
        B[:3, :] = -1j * np.einsum('l,lia->ia', kvec, K)
        return B

    def B_mat_A(K_A):
        B = np.zeros((6, 3), dtype=complex)
        B[3:, :] = K_A
        return B

    # 4a. Direct 6x6 Kubo quadrature for Model B (Eqs. S135-S137) AND Model A (Eq. 15 & SI Remark 4)
    m_t, cL_t, cT_t, Delta_t, beta_t, Gamma_t = 1.7, 2.3, 1.3, 1.5, 0.8, 0.07
    K_B_rand = np.random.default_rng(123).normal(size=(3, 3, 3))
    K_A_rand = np.random.default_rng(77).normal(size=(3, 3))
    th_t = np.tanh(0.5 * beta_t * Delta_t)
    M_disc = np.array([[2j * np.pi * th_t, -2.0 * np.pi * th_t, 0.0],
                       [2.0 * np.pi * th_t, 2j * np.pi * th_t, 0.0],
                       [0.0, 0.0, 0.0]], dtype=complex)
    mu_n, mu_w = np.polynomial.legendre.leggauss(18)
    phis = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    dphi = 2.0 * np.pi / 36.0
    dk = 1e-6
    m_bnBp = beta_t**2 / (4.0 * np.sinh(0.5 * beta_t * Delta_t)**2)

    kH_B_num, kH_A_deg_num, kH_A_spl_num = 0.0, 0.0, 0.0
    Bk_A = B_mat_A(K_A_rand)
    BmkT_A = Bk_A.T
    for a, ca in enumerate([cT_t, cT_t, cL_t]):
        k_res = Delta_t / ca
        rad_fac = (k_res**2 / ca) / (2.0 * np.pi)**3
        ang_B, ang_A_deg, ang_A_spl = 0.0, 0.0, 0.0
        for mu, wmu in zip(mu_n, mu_w):
            st = np.sqrt(max(0.0, 1.0 - mu**2))
            for phi in phis:
                khat = np.array([st * np.cos(phi), st * np.sin(phi), mu])
                kv = k_res * khat
                E, M, Minv, _ = phonon_basis(kv, m_t, cL_t, cT_t)
                dx, dy = np.array([dk, 0.0, 0.0]), np.array([0.0, dk, 0.0])
                Ax = -1j * (Minv @ ((phonon_basis(kv + dx, m_t, cL_t, cT_t)[1] - phonon_basis(kv - dx, m_t, cL_t, cT_t)[1]) / (2 * dk)))
                Ay = -1j * (Minv @ ((phonon_basis(kv + dy, m_t, cL_t, cT_t)[1] - phonon_basis(kv - dy, m_t, cL_t, cT_t)[1]) / (2 * dk)))
                # Model B
                Bk, BmkT = B_mat_B(kv, K_B_rand), B_mat_B(-kv, K_B_rand).T
                dBdx = (B_mat_B(kv + dx, K_B_rand) - B_mat_B(kv - dx, K_B_rand)) / (2 * dk)
                dBdy = (B_mat_B(kv + dy, K_B_rand) - B_mat_B(kv - dy, K_B_rand)) / (2 * dk)
                Pi_B = Minv @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ M
                v_aa_x = (Minv @ (-J_symp @ dBdx) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_aa_y = (Minv @ (-J_symp @ dBdy) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_ba_x = sum(Ax[b, a] * (-1j * Pi_B[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                v_ba_y = sum(Ay[b, a] * (-1j * Pi_B[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                ang_B += wmu * dphi * (Delta_t**2 * (ca * khat[0] * (v_aa_y + v_ba_y) - ca * khat[1] * (v_aa_x + v_ba_x))).real
                # Model A (degenerate T vs split T)
                Pi_A = Minv @ (1j * J_symp @ Bk_A @ M_disc @ BmkT_A) @ M
                vx_Ad = sum(Ax[b, a] * (-1j * Pi_A[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                vy_Ad = sum(Ay[b, a] * (-1j * Pi_A[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                vx_As = sum(Ax[b, a] * (-1j * Pi_A[a, b]) for b in range(6) if b != a)
                vy_As = sum(Ay[b, a] * (-1j * Pi_A[a, b]) for b in range(6) if b != a)
                ang_A_deg += wmu * dphi * (Delta_t**2 * (ca * khat[0] * vy_Ad - ca * khat[1] * vx_Ad)).real
                ang_A_spl += wmu * dphi * (Delta_t**2 * (ca * khat[0] * vy_As - ca * khat[1] * vx_As)).real
        kH_B_num += (m_bnBp / Gamma_t) * rad_fac * ang_B
        kH_A_deg_num += (m_bnBp / Gamma_t) * rad_fac * ang_A_deg
        kH_A_spl_num += (m_bnBp / Gamma_t) * rad_fac * ang_A_spl

    KL_an, KT_an = compute_KL_KT_vec(K_B_rand)
    kH_B_an = (beta_t**2 * Delta_t**4 / (30.0 * np.pi * Gamma_t * m_t * np.sinh(beta_t * Delta_t))) * (KL_an / cL_t**3 + KT_an / cT_t**3)
    KA_an = K_A_rand[0, 0] * K_A_rand[1, 1] - K_A_rand[0, 1] * K_A_rand[1, 0]
    kH_A_deg_an = (m_t * beta_t**2 * Delta_t**4 / (6.0 * np.pi * Gamma_t * np.sinh(beta_t * Delta_t))) * (1.0 / cL_t + 1.0 / cT_t) * KA_an
    kH_A_spl_an = (m_t * beta_t**2 * Delta_t**4 / (6.0 * np.pi * Gamma_t * np.sinh(beta_t * Delta_t))) * (1.0 / cL_t + 2.0 / cT_t) * KA_an
    err_B = abs(kH_B_num - kH_B_an) / abs(kH_B_an)
    err_A_deg = abs(kH_A_deg_num - kH_A_deg_an) / abs(kH_A_deg_an)
    err_A_spl = abs(kH_A_spl_num - kH_A_spl_an) / abs(kH_A_spl_an)
    assert err_B < 1e-10 and err_A_deg < 1e-10 and err_A_spl < 1e-10
    print(f"Direct 6x6 Kubo quadrature relative errors:")
    print(f"  Model B (Eqs. S135-S137)     : {err_B:.2e}")
    print(f"  Model A (Eq. 15, deg T)      : {err_A_deg:.2e}")
    print(f"  Model A (SI Rem. 4, split T) : {err_A_spl:.2e}")

    # 4b. Exact diagonal self-energy spectral-weight identity for BOTH Model B and Model A
    S0 = np.diag([-2.0 * th_t / Delta_t, -2.0 * th_t / Delta_t, 0.0]).astype(complex)
    dv_A_modes = {}
    for mname, khat, ehat, cs in [
        ("c_11", np.array([1.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]), cL_t),
        ("B_1g", np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0), np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0), cT_t),
        ("c_44", np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]), cT_t),
        ("c_33", np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.0, 1.0]), cL_t),
    ]:
        kv = (Delta_t / cs) * khat
        w = Delta_t
        psi = (1.0 / np.sqrt(2.0)) * np.concatenate([ehat / np.sqrt(m_t * w), -1j * ehat * np.sqrt(m_t * w)])
        phi = (1.0 / np.sqrt(2.0)) * np.concatenate([ehat * np.sqrt(m_t * w), +1j * ehat / np.sqrt(m_t * w)])
        # Model B
        Bk, BmkT = B_mat_B(kv, K_B_rand), B_mat_B(-kv, K_B_rand).T
        dv_B = (phi @ (1j * J_symp @ Bk @ S0 @ BmkT) @ psi).real / w
        W_B = (-1j * (phi @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ psi)).real
        assert abs(W_B / (np.pi * Delta_t**2 * abs(dv_B)) - 1.0) < 1e-14
        # Model A
        dv_A = (phi @ (1j * J_symp @ Bk_A @ S0 @ BmkT_A) @ psi).real / w
        dv_A_an = -(m_t * th_t / Delta_t) * ((ehat @ K_A_rand[:, 0])**2 + (ehat @ K_A_rand[:, 1])**2)
        W_A = (-1j * (phi @ (1j * J_symp @ Bk_A @ M_disc @ BmkT_A) @ psi)).real
        assert abs(dv_A - dv_A_an) / abs(dv_A_an) < 1e-14
        assert abs(W_A / (np.pi * Delta_t**2 * abs(dv_A)) - 1.0) < 1e-14
        dv_A_modes[mname] = dv_A
    assert abs(dv_A_modes["c_11"] - dv_A_modes["c_44"]) < 1e-14
    print("Exact spectral-weight identity W_a / (pi * Delta^2 * |dv/v|_a) = 1.00000000 verified (<1e-14) for Models B & A across c11, B1g, c44, c33")
    print("Model A polarization-only softening verified: (dv/v)_{c11} == (dv/v)_{c44} for ehat = xhat")

    # 4c. Exact acoustic-Debye audit of Guo-Joshi-Sachdev Eq. (S170)
    pref_GJS = (5.0 * Delta_B_J * kB**3 * TD_GJS**3) / (4.0 * np.pi**4 * c_GJS**5 * rho_GJS * hbar**3)
    theta_GJS_pk = pref_GJS * Phi_max
    theta_exact_5000 = (1.0 / (4.0 * np.pi**3)) * (Delta_B_K / E_el_5000_K) * Phi_max
    gjs_over_exact = theta_GJS_pk / theta_exact_5000
    expected_ratio = 30.0 * np.pi * (TD_GJS / TD_ac_5000)**3 * (rho_LCO / rho_GJS)
    assert abs(gjs_over_exact - expected_ratio) / expected_ratio < 1e-12
    print(f"GJS Eq. (S170) peak = {theta_GJS_pk:.4e} A_H vs exact parameter-free = {theta_exact_5000:.4e} C_geom "
          f"(ratio = {gjs_over_exact:.1f}x)")

    # 4d. Exact integer generalized singular values (Model B: lam_L=30, lam_T=50; Model A: lam_A=3)
    M_L, M_T = np.zeros((9, 9)), np.zeros((9, 9))
    for p in range(9):
        for q in range(9):
            Kpq = np.zeros((3, 3, 3))
            Kpq[p // 3, p % 3, 0] = 1.0
            Kpq[q // 3, q % 3, 1] = 1.0
            M_L[p, q], M_T[p, q] = compute_KL_KT_vec(Kpq)
    G_L, G_T = np.zeros((9, 9)), np.zeros((9, 9))
    G_A = np.zeros((3, 3))
    mu_n2, mu_w2 = np.polynomial.legendre.leggauss(24)
    phis2 = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    for mu, wmu in zip(mu_n2, mu_w2):
        st = np.sqrt(max(0.0, 1.0 - mu**2))
        for phi in phis2:
            khat = np.array([st * np.cos(phi), st * np.sin(phi), mu])
            Ue = phonon_basis(khat, 1.0, 2.0, 1.0)[3]
            vL = np.outer(khat, Ue[:, 2]).reshape(9)
            vT1, vT2 = np.outer(khat, Ue[:, 0]).reshape(9), np.outer(khat, Ue[:, 1]).reshape(9)
            w_ang = wmu * (2.0 * np.pi / 48.0) / (4.0 * np.pi)
            G_L += w_ang * np.outer(vL, vL)
            G_T += w_ang * 0.5 * (np.outer(vT1, vT1) + np.outer(vT2, vT2))
            G_A += w_ang * np.outer(Ue[:, 2], Ue[:, 2])

    def max_gen_sv(M, G):
        ev, U = np.linalg.eigh(G)
        mask = ev > 1e-10
        if np.any(~mask):
            assert np.max(np.abs(M @ U[:, ~mask])) < 1e-13
        Gih = U[:, mask] @ np.diag(1.0 / np.sqrt(ev[mask])) @ U[:, mask].T
        return float(np.linalg.svd(Gih @ M @ Gih, compute_uv=False)[0])

    lam_L = max_gen_sv(M_L, G_L)
    lam_T = max_gen_sv(M_T, G_T)
    P_sym = np.zeros((9, 6))
    for col, (i, j) in enumerate([(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]):
        if i == j:
            P_sym[3 * i + j, col] = 1.0
        else:
            P_sym[3 * i + j, col] = P_sym[3 * j + i, col] = 1.0 / np.sqrt(2.0)
    lam_T_sym = max_gen_sv(P_sym.T @ M_T @ P_sym, P_sym.T @ G_T @ P_sym)
    M_A = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    lam_A = max_gen_sv(M_A, G_A)
    assert abs(lam_L - 30.0) < 1e-10 and abs(lam_T - 50.0) < 1e-10 and abs(lam_T_sym - 50.0) < 1e-10
    assert abs(lam_A - 3.0) < 1e-10 and np.allclose(G_A, np.eye(3) / 3.0, atol=1e-12)

    eff_lam_B_iso = (lam_L + lam_T) / 3.0
    eff_lam_B_cup = (lam_L / 1.6 + lam_T) / (1.0 / 1.6 + 2.0)
    eff_lam_A_cup = 15.0 * (1.0 / 1.6 + 1.0) / (1.0 / 1.6 + 2.0)
    eff_lam_A_iso = 15.0 * (2.0 / 3.0)
    eff_lam_A_spl = 15.0

    C_KK_B_cup = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_B_cup
    C_KK_B_iso = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_B_iso
    C_KK_A_cup = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_cup
    C_KK_A_iso = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_iso
    C_KK_A_spl = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_spl

    print(f"Exact integer Cauchy-Schwarz eigenvalues: Model B lam_L={lam_L:.6f}, lam_T={lam_T:.6f} (sym {lam_T_sym:.6f}); Model A lam_A={lam_A:.6f}")
    print(f"Exact Kramers-Kronig bounds |Theta_H^sj| <= C_KK * f_chiral * |<dv/v>_def| (f_chiral <= 1/2):")
    print(f"  Model B: C_KK^(B) = {C_KK_B_cup:.2f} (c_L=1.6 c_T), {C_KK_B_iso:.2f} (iso)")
    print(f"  Model A: C_KK^(A) = {C_KK_A_cup:.2f} (deg T, c_L=1.6 c_T), {C_KK_A_iso:.2f} (deg T, iso), {C_KK_A_spl:.2f} (split T)")
    print(f"  Nd-LSCO p=0.21 (4.83e-3) perturbative threshold f_chiral * |dv/v|:")
    print(f"    Model B >= {4.83e-3 / C_KK_B_cup:.3e} (e.g. f_chiral >= {4.83e-3 / (C_KK_B_cup * 1e-3):.3f} at |dv/v|=1e-3; |dv/v| >= {4.83e-3 / (0.5 * C_KK_B_cup):.2e} at f=0.5)")
    print(f"    Model A >= {4.83e-3 / C_KK_A_cup:.3e} (deg T) / {4.83e-3 / C_KK_A_spl:.3e} (split T); at Rashba f={f_chiral_A_rashba:.5f}: |dv/v| >= {4.83e-3 / (C_KK_A_spl * f_chiral_A_rashba):.2e} (split T) / {4.83e-3 / (C_KK_A_cup * f_chiral_A_rashba):.2e} (deg T)")

    # =========================================================================
    # 5. THEOREM 3: EXACT kappa_exp-CALIBRATED SATURATION CEILING, FEASIBILITY MAP & CLEAN MAGNETOTHERMAL TEST
    # =========================================================================
    print("\n=== 5. THEOREM 3: SATURATION CEILING, PARAMETRIC FEASIBILITY MAP & CLEAN MAGNETOTHERMAL TEST ===")

    # 5a. Parameter-free kappa_exp-calibrated saturation ceiling (f_chiral = 1/2, ZERO assumption on theta_eff!)
    mats_all8 = cuprates_mh + [("NCCO (x=0.04, asg, xy)", 20.0, -1400.0, 51.0)]
    for c_val in (5000.0, 3900.0):
        print(f"--- Exact saturation ceiling (c_mean={c_val:.0f} m/s, c_L=1.6 c_T, f_chiral=0.5 max) ---")
        for mname, T_mat, kH_mW, kL in mats_all8:
            th_exp = abs(kH_mW * 1e-3) / kL
            CV_T = (2.0 * np.pi**2 / 5.0) * kB**4 * (T_mat**3) / (hbar**3 * c_val**3)
            tau_eff = 3.0 * kL / (CV_T * c_val**2)
            tq_exp = hbar / (kB * T_mat * tau_eff)
            cB = (2.0 / 5.0) * eff_lam_B_cup * 0.5 * (J1 / I0) * tq_exp
            cA1 = (2.0 / 5.0) * eff_lam_A_cup * 0.5 * (J1 / I0) * tq_exp
            cA2 = (2.0 / 5.0) * eff_lam_A_spl * 0.5 * (J1 / I0) * tq_exp
            # Verify equivalence to absolute mW/(K m) ceiling (zeta(3)/pi^2)*(kB^3 T^2 / hbar^2) * ...
            cT_eff = c_val * (2.0 + 1.0 / 1.6) / 3.0
            cL_eff = 1.6 * cT_eff
            kH_B_abs = (zeta3 / np.pi**2) * (kB**3 * T_mat**2 / hbar**2) * (6.0 / cL_eff + 10.0 / cT_eff) * 1e3
            kH_A1_abs = (zeta3 / np.pi**2) * (kB**3 * T_mat**2 / hbar**2) * (3.0 / cL_eff + 3.0 / cT_eff) * 1e3
            kH_A2_abs = (zeta3 / np.pi**2) * (kB**3 * T_mat**2 / hbar**2) * (3.0 / cL_eff + 6.0 / cT_eff) * 1e3
            assert abs(cB * kL * 1e3 - kH_B_abs) / kH_B_abs < 1e-12
            assert abs(cA1 * kL * 1e3 - kH_A1_abs) / kH_A1_abs < 1e-12
            assert abs(cA2 * kL * 1e3 - kH_A2_abs) / kH_A2_abs < 1e-12
            fmin_B = 0.5 * (th_exp / cB)
            fmin_A1 = 0.5 * (th_exp / cA1)
            fmin_A2 = 0.5 * (th_exp / cA2)
            print(f"  {mname:24s} ({T_mat:2.0f}K): exp={th_exp:.2e} ({abs(kH_mW):6.1f} mW/Km) | "
                  f"B_max={cB:.2e} ({kH_B_abs:4.1f}, f_min={fmin_B:.3f}{'*' if fmin_B>0.5 else ' '}) | "
                  f"A1_max={cA1:.2e} ({kH_A1_abs:4.1f}, f_min={fmin_A1:.3f}{'*' if fmin_A1>0.5 else ' '}) | "
                  f"A2_max={cA2:.2e} ({kH_A2_abs:4.1f}, f_min={fmin_A2:.3f}{'*' if fmin_A2>0.5 else ' '})")
        # Assert unconditional exclusion of clean Nd2CuO4 & NCCO even at f_chiral = 0.5
        CV_nco = (2.0 * np.pi**2 / 5.0) * kB**4 * (22.0**3) / (hbar**3 * c_val**3)
        tq_nco = hbar / (kB * 22.0 * (3.0 * 58.3 / (CV_nco * c_val**2)))
        assert (2.0 / 5.0) * eff_lam_B_cup * 0.5 * (J1 / I0) * tq_nco < 3.64e-3 / 3.5

    # 5b. Corrected kappa_exp-calibrated self-consistent solver (exact tilde_q, NO (1+theta^2) rescaling!)
    def make_xgrid(x0, gamma_rat):
        sig_x = gamma_rat * x0
        return np.unique(np.concatenate([
            np.linspace(0.01, max(0.05, x0 - 10 * sig_x), 400),
            np.clip(x0 + sig_x * np.sinh(np.linspace(-5.0, 5.0, 2500)), 0.01, 35.0),
            np.linspace(min(34.9, x0 + 10 * sig_x), 35.0, 400),
        ]))

    def sc_calibrated(dv0, tq_exp_B, gamma_rat, f_chiral, eff_lam, B_shift_rat=0.0, x0=5.0):
        """Self-consistent resonant damping calibrated so kappa_xx(B) == kappa_exp(B).
        NO artificial (1+theta^2) coupling rescaling: B enters solely through Zeeman
        splitting shift Delta(B) = sqrt(Delta_0^2 + 2 Delta_0 Delta_B mu + Delta_B^2).
        """
        x = make_xgrid(x0, gamma_rat)
        sig_x = gamma_rat * x0
        g = x**4 * np.exp(x) / (np.exp(x) - 1.0)**2
        I0_g = float(np.trapezoid(g, x))
        th_ratio = np.tanh(0.5 * x) / np.tanh(0.5 * x0)

        def get_px(shift_rat):
            if shift_rat == 0.0:
                px = np.exp(-0.5 * ((x - x0) / sig_x)**2) / (np.sqrt(2.0 * np.pi) * sig_x)
                return px / np.trapezoid(px, x)
            sx = shift_rat * x0
            mus = np.linspace(-1.0, 1.0, 21)
            px = np.zeros_like(x)
            for mu in mus:
                xc = np.sqrt(x0**2 + 2.0 * x0 * sx * mu + sx**2)
                pi = np.exp(-0.5 * ((x - xc) / sig_x)**2) / (np.sqrt(2.0 * np.pi) * sig_x)
                px += pi / (np.trapezoid(pi, x) * len(mus))
            return px

        px0 = get_px(0.0)
        pxB = get_px(B_shift_rat)
        q_def_0 = np.pi * x * x0 * dv0 * th_ratio * px0
        q_def_B = np.pi * x * x0 * dv0 * th_ratio * pxB

        target = I0_g / tq_exp_B
        def resid(log_q):
            return float(np.trapezoid(g / (np.exp(log_q) + q_def_B), x)) - target

        hi = np.log(tq_exp_B)
        if resid(hi) >= 0.0:
            qbg = tq_exp_B
        else:
            lo = hi - 1.0
            while resid(lo) < 0.0 and lo > -45.0:
                lo -= 5.0
            if resid(lo) < 0.0:
                return None  # Infeasible: defect damping alone forces kappa_xx < kappa_exp
            qbg = float(np.exp(optimize.brentq(resid, lo, hi, xtol=1e-12)))

        k0 = float(np.trapezoid(g / (qbg + q_def_0), x))
        kB_val = float(np.trapezoid(g / (qbg + q_def_B), x))
        kr = kB_val / (I0_g / qbg)
        dk = (kB_val - k0) / k0
        num_H = (2.0 / 5.0) * eff_lam * f_chiral * float(np.trapezoid((g / x) * (q_def_B / (qbg + q_def_B)), x))
        return num_H / kB_val, kr, dk

    # Verify perturbative limit recovery (< 1e-3)
    th_lim, _, _ = sc_calibrated(1e-10, 1e-3, 1e-3, 0.25, eff_lam_B_cup, 0.0)
    assert abs(th_lim / (C_KK_B_cup * 0.25 * 1e-10) - 1.0) < 1e-3
    print(f"Corrected SC solver perturbative limit check: rel err = {abs(th_lim / (C_KK_B_cup * 0.25 * 1e-10) - 1.0):.2e}")

    # 5c. Audit of previous sc_modelB at theta=1, |dv/v|=1e-3 (reproducing reviewer's exact numbers)
    def sc_modelB_prev_audit(dv0, q_ph, gamma_rat, theta_B, x0=5.0):
        x = make_xgrid(x0, gamma_rat)
        sig_x = gamma_rat * x0
        g = x**4 * np.exp(x) / (np.exp(x) - 1.0)**2
        px = np.exp(-0.5 * ((x - x0) / sig_x)**2) / (np.sqrt(2.0 * np.pi) * sig_x)
        px /= np.trapezoid(px, x)
        u_def = (np.pi / q_ph) * (x**2 / x0) * dv0 * (np.tanh(0.5 * x) / np.tanh(0.5 * x0)) * px
        kxx_r = float(np.trapezoid(g / (1.0 + u_def), x)) / I0
        f_th = theta_B / (1.0 + theta_B**2)
        integrand_H = g * (2.0 * q_ph / np.pi) * (x0 / x) * (u_def / (1.0 + u_def))
        kH_over_kxx0 = (np.pi / 5.0) * eff_lam_B_cup * f_th * (float(np.trapezoid(integrand_H, x)) / I0)
        return kH_over_kxx0 / kxx_r, kxx_r

    omega_th_20 = 3.83 * kB * 20.0 / hbar
    CV_ac_20 = (2.0 * np.pi**2 / 5.0) * kB**4 * (20.0**3) / (hbar**3 * c_GJS**3)
    g_sweep_prev = np.logspace(-3.5, 0.3, 35)
    print("--- Audit of previous sc_modelB (T=20 K, bare-kappa, theta=1, |dv/v|=1e-3, kxx>=0.5 kxx0) ---")
    for mname, kL, th_exp in [("Nd-LSCO (p=0.21, zy)", 2.9, 4.83e-3), ("LSCO (p=0.06, xy)", 5.1, 5.88e-3)]:
        q_ph_old = 1.0 / (omega_th_20 * (3.0 * kL / (CV_ac_20 * c_GJS**2)))
        best_prev = max((th for gr in g_sweep_prev for th, kr in [sc_modelB_prev_audit(1e-3, q_ph_old, gr, 1.0)] if kr >= 0.5), default=0.0)
        assert best_prev > th_exp
        print(f"  {mname:22s}: previous sc_modelB(theta=1, dv=1e-3) = {best_prev:.3e} EXCEEDS exp {th_exp:.3e}")

    # 5d. Parametric feasibility map & clean magnetothermal test (pure Zeeman shift, NO (1+theta^2)!)
    T20 = 20.0
    tq21 = hbar / (kB * T20 * (3.0 * 2.9 / (CV_ac_20 * c_GJS**2)))
    B_shift_20 = Delta_B_K / (5.0 * T20)
    print("--- Nd-LSCO p=0.21 (20 K, kL=2.9 W/Km, exp=4.83e-3) parametric feasibility & clean MT sweep (f_chiral=0.5) ---")
    for dv in (3e-4, 1e-3):
        for gr in (0.05, 0.15, 0.30, 0.60, 1.00):
            thB, kr, dk = sc_calibrated(dv, tq21, gr, 0.5, eff_lam_B_cup, B_shift_20)
            thA2 = thB * (eff_lam_A_spl / eff_lam_B_cup)
            thA2_R = thA2 * (f_chiral_A_rashba / 0.5)
            print(f"  dv={dv:.0e}, gamma={gr:4.2f}: Theta_B(f=.5)={thB:.2e}, Theta_A2(f=.5)={thA2:.2e}, "
                  f"Theta_A2(Rashba)={thA2_R:.2e} | kxx/kbare={kr:.3f}, dk/k={dk:+.4f}")

    # Verify that at dv=1e-3, gamma=0.60, Model B meets/exceeds exp with |dk/k| ~ 0.53% (no unconditional MT exclusion!)
    thB_feas, _, dk_feas = sc_calibrated(1e-3, tq21, 0.60, 0.5, eff_lam_B_cup, B_shift_20)
    assert thB_feas > 4.83e-3 and abs(dk_feas) < 0.01
    # Verify that narrow resonance gamma=0.05 still gives large |dk/k| > 15%
    _, _, dk_narrow = sc_calibrated(1e-3, tq21, 0.05, 0.5, eff_lam_B_cup, B_shift_20)
    assert dk_narrow < -0.15

    # Benchmark 4-material sweep at dv=1e-3, kxx/kbare >= 0.5, c=5000 m/s, actual T
    print("--- 4-material corrected SC max (kappa_exp-calibrated, dv=1e-3, kxx/kbare>=0.5, c=5000 m/s) ---")
    g_sweep = np.logspace(-2.5, 0.3, 30)
    mats4 = [
        ("Nd2CuO4 (p=0, xy, 22K)",     22.0, 58.3, 3.64e-3),
        ("La2CuO4 (p=0, xy, 20K)",     20.0, 12.4, 3.11e-3),
        ("LSCO (p=0.06, xy, 15K)",     15.0,  5.1, 5.88e-3),
        ("Nd-LSCO (p=0.21, zy, 20K)",  20.0,  2.9, 4.83e-3),
    ]
    for mname, T_mat, kL, th_exp in mats4:
        CV_T = (2.0 * np.pi**2 / 5.0) * kB**4 * (T_mat**3) / (hbar**3 * c_GJS**3)
        tq = hbar / (kB * T_mat * (3.0 * kL / (CV_T * c_GJS**2)))
        bB = max((r[0] for gr in g_sweep for r in [sc_calibrated(1e-3, tq, gr, 0.5, eff_lam_B_cup, 0.0)] if r and r[1] >= 0.5), default=0.0)
        bA2 = bB * (eff_lam_A_spl / eff_lam_B_cup)
        bA2_R = bA2 * (f_chiral_A_rashba / 0.5)
        print(f"  {mname:27s}: exp={th_exp:.2e} | SC_B(f=.5)={bB:.2e}, SC_A2(f=.5)={bA2:.2e}, SC_A2(Rashba)={bA2_R:.2e}")

    # =========================================================================
    # 6. ULTRASOUND-CALIBRATED BOUNDS ON PHV, COLLECTIVE SKEW SCATTERING & BO-SSC
    # =========================================================================
    print("\n=== 6. ULTRASOUND-CALIBRATED PHV, COLLECTIVE SKEW SCATTERING & BO-SSC (CORRECTED INPUTS) ===")

    def eval_chi4(T, omega, E0, dE0_hwhm, g2C, g2chi0=0.0, tau_inf=1e-13):
        sigma = dE0_hwhm / np.sqrt(2.0 * np.log(2.0))
        Eg = np.linspace(0.0, E0 + 6.0 * sigma, 3000)
        P = np.exp(-0.5 * ((Eg - E0) / sigma)**2)
        P /= np.trapezoid(P, Eg)
        tau = tau_inf * np.exp(np.minimum(Eg / T, 700.0))
        x = omega * tau
        rf = float(np.trapezoid(P / (1.0 + x**2), Eg))
        imf = float(np.trapezoid(P * x / (1.0 + x**2), Eg))
        return (g2chi0 + g2C / T) * rf, (g2C / T) * imf, rf, imf

    # Sanity check against Frachet 2011.00562 Fig. 5b (LSCO p=0.12, 30 T, 110 MHz, 25 K)
    re_us, im_us, _, _ = eval_chi4(25.0, 2.0 * np.pi * 110e6, 210.0, 70.0, 0.28, -0.0045)
    assert 3e-3 < re_us < 7e-3 and 1e-3 < im_us < 5e-3
    c_B1 = 75e9
    E_B1_K = c_B1 * V_Cu / kB
    lam_12 = np.sqrt(E_B1_K * 0.28 * 16.0)
    lam_168 = np.sqrt(E_B1_K * 0.0252 * 16.0)
    lam_188 = np.sqrt(E_B1_K * 0.0124 * 16.0)
    print(f"Ultrasound fit check (LSCO p=0.12, 30 T, 110 MHz, 25 K): Re(g^2 chi4)={re_us:.3e}, Im={im_us:.3e}")
    print(f"Waller lambda_B1 calibration: p=0.12 -> {lam_12:.0f} K ({lam_12/J_K:.2f} J); "
          f"p=0.168(80T) -> {lam_168:.0f} K; p=0.188(84T) -> {lam_188:.0f} K")

    # Thermal-phonon frequency (T=20 K) bounds: NO invalid 25x c44 factor!
    # For Eu-LSCO p=0.21 B||a, apply ONLY the verified 10x 1/T1 orientation anisotropy (2411.01907 Fig. 3a)
    # and bracket g^2 C_Curie across [0.0252 K (LSCO p=0.168 80T), 0.05 K (mid), 0.28 K (LSCO p=0.12 30T)]!
    q_ph_12 = 1.0 / (omega_th_20 * (3.0 * 5.1 / (CV_ac_20 * c_GJS**2)))
    q_ph_168 = 2.000e-3
    q_ph_21 = 1.0 / (omega_th_20 * (3.0 * 2.9 / (CV_ac_20 * c_GJS**2)))
    for lbl, E0, dE0, g2C, q_ph_m, orient_supp in [
        ("LSCO p=0.12 (30T, B||c, B1g)",            210.0, 70.0, 0.28,   q_ph_12,  1.0),
        ("LSCO p=0.168 (80T, B||c, B1g)",            19.9, 15.9, 0.0252, q_ph_168, 1.0),
        ("Eu-LSCO p=0.21 (15T, B||c, g2C=0.05)",     68.0, 20.4, 0.05,   q_ph_21,  1.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x only, lo)", 68.0, 20.4, 0.0252, q_ph_21, 10.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x only, md)", 68.0, 20.4, 0.05,   q_ph_21, 10.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x only, hi)", 68.0, 20.4, 0.28,   q_ph_21, 10.0),
    ]:
        re_th, im_th, rf_th, _ = eval_chi4(20.0, omega_th_20, E0, dE0, g2C)
        re_eff = abs(re_th) / orient_supp
        im_eff = im_th / orient_supp
        phv_dyn = re_eff * (Delta_B_K / (2.0 * J_K)) * q_ph_m
        phv_stat = (g2C / (20.0 * orient_supp)) * (Delta_B_K / (2.0 * J_K)) * q_ph_m
        skew_100 = im_eff / q_ph_m
        skew_soc = skew_100 * 0.02
        skew_zeeman = skew_100 * theta_c_LCO
        assert phv_dyn < 1e-8 and phv_stat < 1e-6
        print(f"  {lbl:42s}: <1/(1+w^2t^2)>={rf_th:.2e} | PHV_dyn<={phv_dyn:.2e} (stat<={phv_stat:.2e}) | "
              f"Skew<= {skew_100:.2e} (100%) / {skew_soc:.2e} (xD/J) / {skew_zeeman:.2e} (xDelta_B/4J)")

    # Born-Oppenheimer scalar spin chirality (Oh-Nagaosa 2408.01671, Kang-Oh 2606.01876 Eq. 10)
    chi_p0 = 0.125 * (0.6**2) * theta_c_LCO
    chi_p21 = 0.125 * (0.1**2) * theta_c_LCO
    chi_p21_nocant = 0.125 * (0.1**2) * 1.0  # Extreme uncancelled O(1) local canting upper bound
    for U_gap, gam_A, tag in [
        (3.5, 1.0, "U=3.5 eV, gamma=1.0 A^-1"),
        (1.75, 2.0, "U/2=1.75 eV, gamma=2.0 A^-1"),
        (1.75, 4.0, "U/2=1.75 eV, gamma=4.0 A^-1 [Harrison]"),
    ]:
        F_unit = 20.0 * (t_eV / U_gap)**4 * (gam_A * 1e10)**2
        r_p0 = (hbar * F_unit * chi_p0 / M_Cu) / omega_th_20
        r_p21 = (hbar * F_unit * chi_p21 / M_Cu) / omega_th_20
        r_p21_nc = (hbar * F_unit * chi_p21_nocant / M_Cu) / omega_th_20
        assert r_p0 < 1e-5 and r_p21 < 1e-6 and r_p21_nc < 2e-5 and abs(r_p0 / r_p21 - 36.0) < 1e-12
        print(f"  BO-SSC ({tag}): w_BO/w_th(20K) <= {r_p0:.2e} (p=0), {r_p21:.2e} (p=0.21; 36x drop), {r_p21_nc:.2e} (p=0.21, theta_c->1)")

    elapsed = time.perf_counter() - t0
    print(f"\nALL CHECKS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
