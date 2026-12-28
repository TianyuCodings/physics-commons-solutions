#!/usr/bin/env python3
"""Independent numerical verification for Physics Commons problem PC-4255 (PC-004255):
"Role of slow antiferromagnetic moments in the negative thermal Hall effect
 of the cuprate pseudogap phase."

Dependencies: Python 3 standard library + numpy + scipy only (no network I/O).
Reproduces every analytical identity, symmetry check, and quantitative bound
reported in SOLUTION.md and asserts internal consistency.
"""

import time
import numpy as np
from scipy import integrate


def main():
    t0 = time.perf_counter()

    # =========================================================================
    # 0. EXACT PHYSICAL CONSTANTS & CALIBRATED La214 PARAMETERS
    # =========================================================================
    kB = 1.380649e-23            # J / K (exact SI)
    hbar = 1.054571817e-34       # J s
    e_charge = 1.602176634e-19   # C
    muB = 9.2740100783e-24       # J / T
    NA = 6.02214076e23           # mol^-1
    L0 = (np.pi**2 / 3.0) * (kB / e_charge)**2  # Wiedemann-Franz Lorenz number

    B_ref = 15.0                 # T (standard thermal Hall field)
    Delta_B_J = 2.0 * muB * B_ref
    Delta_B_K = Delta_B_J / kB   # 20.151 K for g=2, B=15 T

    # La2CuO4 crystallographic & elastic scales (from opened papers 2103.04223, 2109.12117, 2201.11681)
    a0 = 3.8e-10                 # m (in-plane Cu-Cu spacing)
    c_lat = 13.2e-10             # m (c-axis conventional cell, 2 CuO2 layers)
    dz = c_lat / 2.0             # 6.6e-10 m (per-layer spacing)
    V_Cu = a0**2 * dz            # 95.304 A^3 per Cu formula unit
    n_Cu = 1.0 / V_Cu            # 1.0493e28 m^-3
    M_fu_LCO = (2 * 138.9055 + 63.546 + 4 * 15.999) * 1e-3 / NA
    rho_LCO = M_fu_LCO / V_Cu    # 7062.7 kg / m^3
    M_Cu = 63.546e-3 / NA        # kg (Cu atomic mass)

    # Published reference acoustic parameters
    rho_GJS, c_GJS, TD_GJS = 6000.0, 5000.0, 400.0   # Guo-Joshi-Sachdev (2201.11681)
    rho_SCK, v_SCK = 7000.0, 3900.0                   # Sun-Chen-Kivelson (2109.12117)
    J_K = 1500.0                                      # K (~130 meV superexchange, 2011.00562/2103.04223)

    TD_ac_5000 = (hbar * c_GJS / kB) * (6.0 * np.pi**2 * n_Cu)**(1.0 / 3.0)
    TD_ac_3900 = (hbar * v_SCK / kB) * (6.0 * np.pi**2 * n_Cu)**(1.0 / 3.0)
    E_el_5000_K = M_fu_LCO * c_GJS**2 / kB
    E_el_3900_K = M_fu_LCO * v_SCK**2 / kB

    I4_num, _ = integrate.quad(lambda x: x**4 * np.exp(x) / (np.exp(x) - 1.0)**2, 0.0, 100.0)
    I0 = 4.0 * np.pi**4 / 15.0
    assert abs(I4_num - I0) / I0 < 1e-12

    print("=== 1. CONSTANTS & La2CuO4 ACOUSTIC SCALES ===")
    print(f"L0 = {L0:.6e} W Ohm/K^2; Delta_B(15 T, g=2) = {Delta_B_K:.3f} K")
    print(f"V_Cu = {V_Cu*1e30:.2f} A^3, n_Cu = {n_Cu:.4e} m^-3, rho_LCO = {rho_LCO:.1f} kg/m^3")
    print(f"3-branch acoustic T_D^ac: {TD_ac_5000:.1f} K (c=5000 m/s), {TD_ac_3900:.1f} K (v=3900 m/s)")
    print(f"Elastic cell energy m_cell*c^2/kB: {E_el_5000_K:.3e} K (5000 m/s), {E_el_3900_K:.3e} K (3900 m/s)")

    # =========================================================================
    # 1. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING TABLE (Theta_H vs rho_H)
    # =========================================================================
    print("\n=== 2. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING ===")
    # Pure electronic calibration of L_H(T)/L0 from Nd-LSCO p=0.24 (1901.03104 Fig. 2a; kappa_zy=0 in 2003.00111)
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

    # Subtract electronic Hall contribution from Nd-LSCO p=0.20 (1901.03104 Fig. 2b, 18 T -> scaled by 15/18 to 15 T)
    nd20_sub = [
        # T(K), kxy_tot/T (18T), L0*sxy (18T), kxx_ph/T (mW/K^2 m, ED Fig 3d)
        (10.0, -0.70, 0.20, 240.0),
        (15.0, -0.20, 0.30, 210.0),
        (20.0, +0.10, 0.43, 180.0),
        (30.0, +0.40, 0.55, 125.0),
    ]
    print("Nd-LSCO p=0.20 electronic-subtracted phonon kappa_xy^ph/T (scaled to 15 T, L_H/L0 in [0.82, 1.00]):")
    for T, ktot, L0s, kxxph_T in nd20_sub:
        kph_lo_mag = (ktot - LH_min * L0s) * (15.0 / 18.0)
        kph_hi_mag = (ktot - LH_max * L0s) * (15.0 / 18.0)
        assert kph_lo_mag < 0.0 and kph_hi_mag < 0.0
        th_lo = abs(kph_lo_mag) / kxxph_T
        th_hi = abs(kph_hi_mag) / kxxph_T
        print(f"  T={T:4.1f} K: kappa_xy^ph/T in [{kph_hi_mag:6.3f}, {kph_lo_mag:6.3f}] mW/K^2m, "
              f"|Theta_xy^ph| in [{th_lo*1e3:.2f}, {th_hi*1e3:.2f}] x 10^-3")

    # Exponential fits for pure-phonon kappa_zy/T = A exp(-T/T0) + C (2003.00111 Fig. 3; mW/K^2 m)
    for name, A, C, T0 in [("La2CuO4 (p=0)", -4.9, -0.02, 17.5), ("Nd-LSCO (p=0.21)", -2.4, -0.04, 15.8)]:
        vals = {T: A * np.exp(-T / T0) + C for T in (15.0, 20.0, 40.0, 70.0)}
        print(f"  {name} kappa_zy/T fit (T0={T0} K): 15K={vals[15]:.2f}, 20K={vals[20]:.2f}, "
              f"40K={vals[40]:.2f}, 70K={vals[70]:.3f} mW/K^2m")

    # 14-dataset cuprate compilation (1901.03104 Table 1, 2003.00111, 2007.05088, 2112.09187 Table I; 15 T, 15-20 K)
    cuprates = [
        ("Nd2CuO4 (p=0, xy)",      "Mott", -212.5, 58.3),
        ("Sr2CuO2Cl2 (p=0, xy)",   "Mott",  -22.3,  8.2),
        ("La2CuO4 (p=0, xy)",      "Mott",  -38.6, 12.4),
        ("La2CuO4 (p=0, zy)",      "Mott",  -30.0, 16.0),
        ("LSCO (p=0.06, xy)",      "Hole",  -30.0,  5.1),
        ("Eu-LSCO (p=0.08, xy)",   "Hole",  -13.2,  4.5),
        ("Nd-LSCO (p=0.21, zy)",   "Hole",  -14.0,  2.9),
        ("NCCO (x=0.04, ann, xy)", "Elec", -314.0, 28.0),
        ("NCCO (x=0.04, asg, xy)", "Elec",-1400.0, 51.0),
        ("NCCO (x=0.04, zy)",      "Elec", -227.0, 14.0),
        ("NCCO (x=0.10, ann, xy)", "Elec", -194.0, 22.0),
        ("NCCO (x=0.11, xy)",      "Elec", -898.0, 39.0),
        ("PCCO (x=0.15, xy)",      "Elec", -676.0, 43.0),
        ("NCCO (x=0.17, xy)",      "Elec", -568.0, 34.0),
    ]
    thetas_mh = [abs(kH * 1e-3) / kL for _, g, kH, kL in cuprates if g in ("Mott", "Hole")]
    rhos_mh = [abs(kH * 1e-3) / (kL**2) for _, g, kH, kL in cuprates if g in ("Mott", "Hole")]
    kLs_mh = [kL for _, g, _, kL in cuprates if g in ("Mott", "Hole")]
    spread_kL = max(kLs_mh) / min(kLs_mh)
    spread_th = max(thetas_mh) / min(thetas_mh)
    spread_rho = max(rhos_mh) / min(rhos_mh)
    cv_th = np.std(thetas_mh) / np.mean(thetas_mh)
    cv_rho = np.std(rhos_mh) / np.mean(rhos_mh)
    assert spread_rho > 8.0 * spread_th
    print(f"Mott + Hole-doped cuprates (7 datasets, kL spread {spread_kL:.1f}x):")
    print(f"  |Theta_H| = |kH/kL|   : range [{min(thetas_mh)*1e3:.2f}, {max(thetas_mh)*1e3:.2f}] x 10^-3, "
          f"spread={spread_th:.2f}x, CV={cv_th:.2f}")
    print(f"  |rho_H|   = |kH|/kL^2 : range [{min(rhos_mh):.2e}, {max(rhos_mh):.2e}] Km/W, "
          f"spread={spread_rho:.1f}x, CV={cv_rho:.2f}")

    # =========================================================================
    # 2. THEOREM 1: EXACT LATTICE-MIRROR (M_y^lat) & PLANAR C_{2x} OBSTRUCTIONS
    # =========================================================================
    print("\n=== 3. THEOREM 1: LATTICE-MIRROR (M_y^lat), PLANAR C_{2x}, DM & ORBITAL FLUX ===")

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
        basis = np.stack([e1, e2, e3], axis=1)  # (N, 3, 3)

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

    # 3a. Exact M_y^lat cancellation on 2000 random 3D non-coplanar Heisenberg+Zeeman clusters (10 bonds)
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
    max_kl_pair = np.max(np.abs(kl1 + kl2))
    max_kt_pair = np.max(np.abs(kt1 + kt2))
    max_dD = np.max(np.abs(D1 - D2))
    max_dEZ = np.max(np.abs(EZ1 - EZ2))
    assert np.max(np.abs(kl1)) > 1.0
    assert max_kl_pair < 1e-12 and max_kt_pair < 1e-12 and max_dD < 1e-14 and max_dEZ < 1e-14
    print(f"Pure Heisenberg+Zeeman M_y^lat check (2000 random 3D clusters):")
    print(f"  max|KL_single|={np.max(np.abs(kl1)):.2f}, max|KL+KL_mirror|={max_kl_pair:.2e}, "
          f"max|KT+KT_mirror|={max_kt_pair:.2e}, max|dDelta|={max_dD:.2e}")

    # 3b. Exact C_{2x} cancellation for PLANAR B || x in tetragonal D_{4h} even WITH pseudodipolar SOC
    bonds8 = bonds10[:8]
    J8, beta8 = J10[:8], beta10[:8]
    c2x_idx8 = [[k for k, bk in enumerate(bonds8) if np.allclose(bk, [b[0], -b[1], -b[2]])][0] for b in bonds8]
    c2x_spin = np.array([1.0, -1.0, -1.0])
    Bx_t = np.array([0.05, 0.0, 0.0])
    raw8 = raw10[:, :8, :]
    spins8x = 0.5 * (raw8 + (Bx_t[None, None, :] - np.einsum('npa,a->np', raw8, Bx_t)[:, :, None] * raw8))
    spins8x_c2 = spins8x[:, c2x_idx8, :] * c2x_spin[None, None, :]

    Dp1, klp1, ktp1 = eval_cluster_K(bonds8, J8, beta8, spins8x, Bx_t, alpha_pd=0.05, D_rashba=0.0)
    Dp2, klp2, ktp2 = eval_cluster_K(bonds8, J8, beta8, spins8x_c2, Bx_t, alpha_pd=0.05, D_rashba=0.0)
    Dr1, klr1, ktr1 = eval_cluster_K(bonds8, J8, beta8, spins8x, Bx_t, alpha_pd=0.0, D_rashba=0.05)
    Dr2, klr2, ktr2 = eval_cluster_K(bonds8, J8, beta8, spins8x_c2, Bx_t, alpha_pd=0.0, D_rashba=0.05)
    assert np.max(np.abs(klp1 + klp2)) < 1e-12 and np.max(np.abs(ktp1 + ktp2)) < 1e-12
    assert np.max(np.abs(klr1 + klr2)) > 1.0
    print(f"Planar B||x C_{{2x}} check in tetragonal D_{{4h}}:")
    print(f"  With pseudodipolar SOC (alpha_pd=0.05): max|KL+KL_C2x|={np.max(np.abs(klp1+klp2)):.2e}, "
          f"max|KT+KT_C2x|={np.max(np.abs(ktp1+ktp2)):.2e} (EXACT ZERO)")
    print(f"  With M_z-breaking Rashba DM (D=0.05)  : max|KL+KL_C2x|={np.max(np.abs(klr1+klr2)):.2f} (C_{{2x}} broken)")

    # 3c. Canted Neel + DM (2201.11681 SI Sec. 9B): sublattice A (+D) vs B (-D), +B vs -B
    bonds_vac = np.array([[1, 0, 0], [0, 1, 0], [0, -1, 0]], dtype=float)
    D_val = 0.02
    theta_c_LCO = Delta_B_K / (4.0 * J_K)  # 3.358e-3

    def dm_canted_neel(D_signed, B_sign):
        S_nb = np.array([-0.5 * (1.0 if D_signed > 0 else -1.0), 0.0, 0.5 * B_sign * theta_c_LCO])
        spins_v = np.broadcast_to(S_nb, (1, 3, 3)).copy()
        # Use 4-slot wrapper with 4th bond zeroed
        b4 = np.vstack([bonds_vac, np.array([[0.0, 0.0, 1.0]])])
        s4 = np.concatenate([spins_v, np.zeros((1, 1, 3))], axis=1)
        J4 = np.array([1.0, 1.0, 1.0, 0.0])
        beta4 = np.array([8.0, 8.0, 8.0, 0.0])
        return eval_cluster_K(b4, J4, beta4, s4, np.zeros(3), alpha_pd=0.0, D_rashba=D_signed)

    dA_p, klA_p, ktA_p = dm_canted_neel(+D_val, +1.0)
    dB_p, klB_p, ktB_p = dm_canted_neel(-D_val, +1.0)
    dA_m, klA_m, ktA_m = dm_canted_neel(+D_val, -1.0)
    assert np.allclose(klA_p, klB_p) and np.allclose(klA_p, -klA_m)
    assert np.allclose(ktA_p, ktB_p) and np.allclose(ktA_p, -ktA_m)
    # Convert to physical |Theta_H^sj| at J=1500 K, c=5000 m/s
    x_grid = np.linspace(0.05, 20.0, 40000)
    Phi_grid = x_grid**5 / np.sinh(x_grid)
    x_pk = x_grid[np.argmax(Phi_grid)]
    Phi_max = np.max(Phi_grid)
    Phi_over_tanh = Phi_max / np.tanh(0.5 * x_pk)
    Theta_DM_LCO = (1.0 / (4.0 * np.pi**3)) * ((abs(klA_p[0]) + abs(ktA_p[0])) * J_K**2) / (E_el_5000_K * (dA_p[0] * J_K)) * Phi_max
    print(f"Canted Neel + staggered DM (D/J=0.02, theta_c={theta_c_LCO:.4e}):")
    print(f"  KL(A,+B)=KL(B,+B)={klA_p[0]:+.3e} J^2, KT={ktA_p[0]:+.3e} J^2 (even in D, odd in B)")
    print(f"  Resulting peak |Theta_H^sj, DM| = {Theta_DM_LCO:.2e} (10^7x too small)")

    # 3d. SOC calibration from LCO magnon gaps (1901.03104 p. 13) & Orbital flux J_chi (B||c vs B||a)
    Delta_m1, Delta_m2 = 26.0, 58.0  # K (in-plane and out-of-plane magnon gaps)
    alpha_XY = Delta_m2**2 / (8.0 * J_K**2)
    D_over_J_ub = Delta_m2 / (2.0 * J_K)
    t_eV, tp_eV, U_eV = 0.43, 0.10, 3.5
    Phi_tri_c = e_charge * B_ref * (a0**2 / 2.0) / hbar
    J_chi_c_K = (24.0 * t_eV**2 * tp_eV / U_eV**2) * np.sin(Phi_tri_c) * e_charge / kB
    t_perp_sq_ratio = (a0 / dz)**2 / 250.0  # from rho_zz/rho_xx = 250 in 2003.00111 ED Fig. 4
    Phi_tri_a = e_charge * B_ref * (a0 * dz / 2.0) / hbar
    J_chi_a_over_c = (Phi_tri_a / Phi_tri_c) * t_perp_sq_ratio
    print(f"SOC bounds from LCO magnon gaps (26 K, 58 K): alpha_XY={alpha_XY:.2e}, D/J <= {D_over_J_ub:.4f}")
    print(f"Orbital flux J_chi (15 T): B||c -> {J_chi_c_K:.3f} K ({J_chi_c_K/J_K:.2e} J); "
          f"B||a / B||c <= {J_chi_a_over_c:.2e}")

    # =========================================================================
    # 3. THEOREM 2: EXACT 6x6 SELF-ENERGY, DEBYE AUDIT & GENERALIZED EIGENVALUE BOUND
    # =========================================================================
    print("\n=== 4. THEOREM 2: EXACT 6x6 SELF-ENERGY, DEBYE AUDIT & KRAMERS-KRONIG BOUND ===")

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

    def B_mat(kvec, K):
        B = np.zeros((6, 3), dtype=complex)
        B[:3, :] = -1j * np.einsum('l,lia->ia', kvec, K)
        return B

    # 4a. Reproduce Eq. (S135)-(S137) directly from 6x6 Kubo quadrature (Eq. S126-S130)
    m_t, cL_t, cT_t, Delta_t, beta_t, Gamma_t = 1.7, 2.3, 1.3, 1.5, 0.8, 0.07
    K_rand = np.random.default_rng(123).normal(size=(3, 3, 3))
    th_t = np.tanh(0.5 * beta_t * Delta_t)
    M_disc = np.array([[2j * np.pi * th_t, -2.0 * np.pi * th_t, 0.0],
                       [2.0 * np.pi * th_t, 2j * np.pi * th_t, 0.0],
                       [0.0, 0.0, 0.0]], dtype=complex)
    mu_n, mu_w = np.polynomial.legendre.leggauss(18)
    phis = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    dphi = 2.0 * np.pi / 36.0
    dk = 1e-6
    m_bnBp = beta_t**2 / (4.0 * np.sinh(0.5 * beta_t * Delta_t)**2)
    kH_num = 0.0
    for a, ca in enumerate([cT_t, cT_t, cL_t]):
        k_res = Delta_t / ca
        rad_fac = (k_res**2 / ca) / (2.0 * np.pi)**3
        ang_sum = 0.0
        for mu, wmu in zip(mu_n, mu_w):
            st = np.sqrt(max(0.0, 1.0 - mu**2))
            for phi in phis:
                khat = np.array([st * np.cos(phi), st * np.sin(phi), mu])
                kv = k_res * khat
                E, M, Minv, _ = phonon_basis(kv, m_t, cL_t, cT_t)
                dx, dy = np.array([dk, 0.0, 0.0]), np.array([0.0, dk, 0.0])
                Ax = -1j * (Minv @ ((phonon_basis(kv + dx, m_t, cL_t, cT_t)[1] - phonon_basis(kv - dx, m_t, cL_t, cT_t)[1]) / (2 * dk)))
                Ay = -1j * (Minv @ ((phonon_basis(kv + dy, m_t, cL_t, cT_t)[1] - phonon_basis(kv - dy, m_t, cL_t, cT_t)[1]) / (2 * dk)))
                Bk, BmkT = B_mat(kv, K_rand), B_mat(-kv, K_rand).T
                dBdx = (B_mat(kv + dx, K_rand) - B_mat(kv - dx, K_rand)) / (2 * dk)
                dBdy = (B_mat(kv + dy, K_rand) - B_mat(kv - dy, K_rand)) / (2 * dk)
                Pi_disc = Minv @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ M
                v_aa_x = (Minv @ (-J_symp @ dBdx) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_aa_y = (Minv @ (-J_symp @ dBdy) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_ba_x = sum(Ax[b, a] * (-1j * Pi_disc[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                v_ba_y = sum(Ay[b, a] * (-1j * Pi_disc[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                ang_sum += wmu * dphi * (Delta_t**2 * (ca * khat[0] * (v_aa_y + v_ba_y) - ca * khat[1] * (v_aa_x + v_ba_x))).real
        kH_num += (m_bnBp / Gamma_t) * rad_fac * ang_sum

    KL_an, KT_an = compute_KL_KT_vec(K_rand)
    kH_an = (beta_t**2 * Delta_t**4 / (30.0 * np.pi * Gamma_t * m_t * np.sinh(beta_t * Delta_t))) * (KL_an / cL_t**3 + KT_an / cT_t**3)
    rel_err_kubo = abs(kH_num - kH_an) / abs(kH_an)
    assert rel_err_kubo < 1e-10
    print(f"Direct 6x6 Kubo quadrature vs Eq. (S135)-(S137): rel err = {rel_err_kubo:.2e}")

    # 4b. Exact diagonal self-energy identity W_a / (pi * Delta^2 * |dv/v|_a) == 1.0 across all 4 acoustic modes
    S0 = np.diag([-2.0 * th_t / Delta_t, -2.0 * th_t / Delta_t, 0.0]).astype(complex)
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
        Bk, BmkT = B_mat(kv, K_rand), B_mat(-kv, K_rand).T
        dv_v = (phi @ (1j * J_symp @ Bk @ S0 @ BmkT) @ psi).real / w
        W_mode = (-1j * (phi @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ psi)).real
        assert abs(W_mode / (np.pi * Delta_t**2 * abs(dv_v)) - 1.0) < 1e-14
    print("Exact spectral-weight identity W_a / (pi * Delta^2 * |dv/v|_a) = 1.00000000 verified for c11, B1g, c44, c33")

    # 4c. Exact acoustic-Debye audit of Guo-Joshi-Sachdev Eq. (S168)-(S170)
    pref_GJS = (5.0 * Delta_B_J * kB**3 * TD_GJS**3) / (4.0 * np.pi**4 * c_GJS**5 * rho_GJS * hbar**3)
    theta_GJS_pk = pref_GJS * Phi_max
    theta_exact_5000 = (1.0 / (4.0 * np.pi**3)) * (Delta_B_K / E_el_5000_K) * Phi_max
    theta_exact_3900 = (1.0 / (4.0 * np.pi**3)) * (Delta_B_K / E_el_3900_K) * Phi_max
    gjs_over_exact = theta_GJS_pk / theta_exact_5000
    expected_ratio = 30.0 * np.pi * (TD_GJS / TD_ac_5000)**3 * (rho_LCO / rho_GJS)
    assert abs(gjs_over_exact - expected_ratio) / expected_ratio < 1e-12
    print(f"GJS Eq. (S170) peak = {theta_GJS_pk:.4e} A_H vs exact parameter-free = {theta_exact_5000:.4e} C_geom "
          f"(ratio = {gjs_over_exact:.1f}x = 30*pi * (400/325.9)^3 * 7062.7/6000)")

    # 4d. Exact generalized singular values of M_L, M_T w.r.t. acoustic Gram matrices G_L, G_T
    M_L, M_T = np.zeros((9, 9)), np.zeros((9, 9))
    for p in range(9):
        for q in range(9):
            Kpq = np.zeros((3, 3, 3))
            Kpq[p // 3, p % 3, 0] = 1.0
            Kpq[q // 3, q % 3, 1] = 1.0
            M_L[p, q], M_T[p, q] = compute_KL_KT_vec(Kpq)
    G_L, G_T = np.zeros((9, 9)), np.zeros((9, 9))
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

    def max_gen_sv(M, G):
        ev, U = np.linalg.eigh(G)
        mask = ev > 1e-10
        assert np.max(np.abs(M @ U[:, ~mask])) < 1e-13
        Gih = U[:, mask] @ np.diag(1.0 / np.sqrt(ev[mask])) @ U[:, mask].T
        return np.linalg.svd(Gih @ M @ Gih, compute_uv=False)[0]

    lam_L = max_gen_sv(M_L, G_L)
    lam_T = max_gen_sv(M_T, G_T)
    P_sym = np.zeros((9, 6))
    for col, (i, j) in enumerate([(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]):
        if i == j:
            P_sym[3 * i + j, col] = 1.0
        else:
            P_sym[3 * i + j, col] = P_sym[3 * j + i, col] = 1.0 / np.sqrt(2.0)
    lam_T_sym = max_gen_sv(P_sym.T @ M_T @ P_sym, P_sym.T @ G_T @ P_sym)
    assert abs(lam_L - 30.0) < 1e-10 and abs(lam_T - 50.0) < 1e-10 and abs(lam_T_sym - 50.0) < 1e-10

    eff_lam_iso = (lam_L + lam_T) / 3.0
    eff_lam_cup = (lam_L / 1.6 + lam_T) / (1.0 / 1.6 + 2.0)  # c_L = 1.6 c_T
    C_KK_iso = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_iso
    C_KK_cup = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_cup
    print(f"Exact integer Cauchy-Schwarz eigenvalues: lam_L={lam_L:.6f}, lam_T={lam_T:.6f}, lam_T(sym)={lam_T_sym:.6f}")
    print(f"Exact Kramers-Kronig bound: |Theta_H^sj| <= {C_KK_cup:.2f} * f(theta_eff) * |<dv/v>_def| (c_L=1.6 c_T; {C_KK_iso:.2f} iso)")
    print(f"  At theta_B = Delta_B/(4J) = {theta_c_LCO:.4e}: |Theta_H^sj| / |dv/v| <= {C_KK_cup * theta_c_LCO:.4e}")

    # =========================================================================
    # 4. THEOREM 3: SELF-CONSISTENT RESONANT DAMPING & MAGNETOTHERMAL BOUND
    # =========================================================================
    print("\n=== 5. THEOREM 3: SELF-CONSISTENT DAMPING & MAGNETOTHERMAL BOUNDS ===")
    T_ref = 20.0
    omega_th_20 = 3.83 * kB * T_ref / hbar
    CV_ac_20 = (2.0 * np.pi**2 / 5.0) * kB**4 * T_ref**3 / (hbar**3 * c_GJS**3)

    def sc_modelB(dv0, q_ph, gamma_rat, theta_B, B_shift_rat=0.0, x0=5.0):
        sig_x = gamma_rat * x0
        x = np.unique(np.concatenate([
            np.linspace(0.05, max(0.1, x0 - 10 * sig_x), 300),
            np.clip(x0 + sig_x * np.sinh(np.linspace(-5.0, 5.0, 2500)), 0.05, 32.0),
            np.linspace(min(31.9, x0 + 10 * sig_x), 32.0, 300),
        ]))
        g = x**4 * np.exp(x) / (np.exp(x) - 1.0)**2
        th_x0 = np.tanh(0.5 * x0)
        th_ratio = np.tanh(0.5 * x) / th_x0

        def eval_state(shift_rat, dv_eff):
            if shift_rat == 0.0:
                px = np.exp(-0.5 * ((x - x0) / sig_x)**2) / (np.sqrt(2.0 * np.pi) * sig_x)
                px /= np.trapezoid(px, x)
            else:
                sx = shift_rat * x0
                mus = np.linspace(-1.0, 1.0, 15)
                px = np.zeros_like(x)
                for mu in mus:
                    xc = np.sqrt(x0**2 + 2.0 * x0 * sx * mu + sx**2)
                    pi = np.exp(-0.5 * ((x - xc) / sig_x)**2) / (np.sqrt(2.0 * np.pi) * sig_x)
                    px += pi / (np.trapezoid(pi, x) * len(mus))
            u_def = (np.pi / q_ph) * (x**2 / x0) * dv_eff * th_ratio * px
            kxx_r = np.trapezoid(g / (1.0 + u_def), x) / I0
            return kxx_r, u_def

        kxx_0, _ = eval_state(0.0, dv0)
        dv_B = dv0 * (1.0 + theta_B**2) if B_shift_rat > 0.0 else dv0
        kxx_B, u_B = eval_state(B_shift_rat, dv_B)
        f_th = theta_B / (1.0 + theta_B**2)
        integrand_H = g * (2.0 * q_ph / np.pi) * (x0 / x) * (u_B / (1.0 + u_B))
        kH_over_kxx0 = (np.pi / 5.0) * eff_lam_cup * f_th * (np.trapezoid(integrand_H, x) / I0)
        return kH_over_kxx0 / kxx_B, kxx_0, (kxx_B - kxx_0) / kxx_0

    # Check perturbative limit recovery
    th_lim, k0_lim, _ = sc_modelB(1e-10, 1e-3, 1e-3, 0.20, 0.0)
    th_pert_ref = C_KK_cup * (0.20 / 1.04) * 1e-10
    assert abs(th_lim / th_pert_ref - 1.0) < 2e-3

    mats_sc = [
        ("Nd2CuO4 (p=0, xy)",     58.3, 3.64e-3),
        ("La2CuO4 (p=0, xx)",     12.4, 3.11e-3),
        ("LSCO (p=0.06, xy)",      5.1, 5.88e-3),
        ("Nd-LSCO (p=0.21, zz)",   2.9, 4.83e-3),
    ]
    g_sweep = np.logspace(-3.5, 0.3, 35)
    for mname, kL, th_exp in mats_sc:
        tau_ph = 3.0 * kL / (CV_ac_20 * c_GJS**2)
        q_ph = 1.0 / (omega_th_20 * tau_ph)
        # Sweep gamma/Delta with dv=1e-3, kxx >= 0.5 kxx0
        best_nosoc = max((th for g_r in g_sweep for th, k0, _ in [sc_modelB(1e-3, q_ph, g_r, 0.20)] if k0 >= 0.5), default=0.0)
        best_soc = max((th for g_r in g_sweep for th, k0, _ in [sc_modelB(1e-3, q_ph, g_r, 0.004)] if k0 >= 0.5), default=0.0)
        # Magnetothermal check at dv=3e-3, gamma=0.30, theta_B=0.20, B_shift=0.2015
        th_mt, k0_mt, dk_mt = sc_modelB(3e-3, q_ph, 0.30, 0.20, 0.2015)
        assert best_soc < th_exp / 50.0
        print(f"  {mname:22s}: q_ph={q_ph:.2e} | SC_max(dv=1e-3, noSOC)={best_nosoc:.2e}, "
              f"(SOC)={best_soc:.2e} | MT(dv=3e-3,g=0.3): dk/k={dk_mt:+.3f}, |kH/dk|={th_mt/abs(dk_mt):.2f} (exp {th_exp:.2e})")

    # Actual c_44 bound for Nd-LSCO p=0.21 (|dv/v|_{c44} <= 1e-4 from 2011.00562 Fig. 1)
    q_ph_21 = 1.0 / (omega_th_20 * (3.0 * 2.9 / (CV_ac_20 * c_GJS**2)))
    th_c44_soc, _, _ = sc_modelB(1e-4, q_ph_21, 0.30, 0.004)
    assert th_c44_soc < 1.5e-5
    print(f"  Nd-LSCO p=0.21 with c_44 bound (|dv/v|<=1e-4, SOC): |Theta_zy^sj| <= {th_c44_soc:.2e} ({4.83e-3/th_c44_soc:.0f}x too small)")

    # =========================================================================
    # 5. MECHANISMS II, III, IV: ULTRASOUND-CALIBRATED PHV, SKEW SCATTERING & BO-SSC
    # =========================================================================
    print("\n=== 6. ULTRASOUND-CALIBRATED PHV, COLLECTIVE SKEW SCATTERING & BO-SSC ===")

    def eval_chi4(T, omega, E0, dE0_hwhm, g2C, g2chi0=0.0, tau_inf=1e-13):
        sigma = dE0_hwhm / np.sqrt(2.0 * np.log(2.0))
        Eg = np.linspace(0.0, E0 + 6.0 * sigma, 3000)
        P = np.exp(-0.5 * ((Eg - E0) / sigma)**2)
        P /= np.trapezoid(P, Eg)
        tau = tau_inf * np.exp(np.minimum(Eg / T, 700.0))
        x = omega * tau
        rf = np.trapezoid(P / (1.0 + x**2), Eg)
        imf = np.trapezoid(P * x / (1.0 + x**2), Eg)
        return (g2chi0 + g2C / T) * rf, (g2C / T) * imf, rf, imf

    # Sanity check against Frachet 2011.00562 Fig. 5b (LSCO p=0.12, 30 T, 110 MHz, 25 K)
    re_us, im_us, _, _ = eval_chi4(25.0, 2.0 * np.pi * 110e6, 210.0, 70.0, 0.28, -0.0045)
    assert 3e-3 < re_us < 7e-3 and 1e-3 < im_us < 5e-3
    # Waller coupling lambda_B1 calibration (c_B1 = 75 GPa)
    c_B1 = 75e9
    E_B1_K = c_B1 * V_Cu / kB
    lam_12 = np.sqrt(E_B1_K * 0.28 * 16.0)
    lam_168 = np.sqrt(E_B1_K * 0.0252 * 16.0)
    lam_188 = np.sqrt(E_B1_K * 0.0124 * 16.0)
    print(f"Ultrasound fit check (LSCO p=0.12, 30 T, 110 MHz, 25 K): Re(g^2 chi4)={re_us:.3e}, Im={im_us:.3e}")
    print(f"Waller lambda_B1 calibration: p=0.12 -> {lam_12:.0f} K ({lam_12/J_K:.2f} J); "
          f"p=0.168(80T) -> {lam_168:.0f} K; p=0.188(84T) -> {lam_188:.0f} K")

    # Thermal-phonon frequency (T=20 K) bounds on PHV and collective slow-AF skew scattering
    for lbl, E0, dE0, g2C, q_ph_m, orient_mode_supp in [
        ("LSCO p=0.12 (30T, B||c, B1g)",     210.0, 70.0, 0.28,   1.275e-3, 1.0),
        ("LSCO p=0.168 (80T, B||c, B1g)",     19.9, 15.9, 0.0252, 2.000e-3, 1.0),
        ("Eu-LSCO p=0.21 (15T, B||c, B1g)",   68.0, 20.4, 0.05,   2.243e-3, 1.0),
        ("Eu-LSCO p=0.21 (15T, B||a, c44)",   68.0, 20.4, 0.05,   2.243e-3, 10.0 * 25.0),
    ]:
        re_th, im_th, rf_th, _ = eval_chi4(20.0, omega_th_20, E0, dE0, g2C)
        re_eff = abs(re_th) / orient_mode_supp
        im_eff = im_th / orient_mode_supp
        phv_dyn = re_eff * (Delta_B_K / (2.0 * J_K)) * q_ph_m
        phv_stat = (g2C / (20.0 * orient_mode_supp)) * (Delta_B_K / (2.0 * J_K)) * q_ph_m
        skew_100 = im_eff / q_ph_m
        skew_soc = skew_100 * 0.02
        skew_zeeman = skew_100 * theta_c_LCO
        assert phv_dyn < 1e-8 and phv_stat < 1e-6
        print(f"  {lbl:33s}: <1/(1+w^2t^2)>={rf_th:.2e} | PHV_dyn<={phv_dyn:.2e} (stat<={phv_stat:.2e}) | "
              f"Skew<= {skew_100:.2e} (100%) / {skew_soc:.2e} (xD/J) / {skew_zeeman:.2e} (xDelta_B/4J)")

    # Born-Oppenheimer scalar spin chirality (Oh-Nagaosa 2408.01671, Kang-Oh 2606.01876 Eq. 10)
    chi_p0 = 0.125 * (0.6**2) * theta_c_LCO
    chi_p21 = 0.125 * (0.1**2) * theta_c_LCO
    for U_gap, gam_A, tag in [
        (3.5, 1.0, "U=3.5 eV, gamma=1.0 A^-1"),
        (1.75, 2.0, "U/2=1.75 eV, gamma=2.0 A^-1"),
        (1.75, 4.0, "U/2=1.75 eV, gamma=4.0 A^-1 [Harrison]"),
    ]:
        F_unit = 20.0 * (t_eV / U_gap)**4 * (gam_A * 1e10)**2
        r_p0 = (hbar * F_unit * chi_p0 / M_Cu) / omega_th_20
        r_p21 = (hbar * F_unit * chi_p21 / M_Cu) / omega_th_20
        assert r_p0 < 1e-5 and r_p21 < 1e-6 and abs(r_p0 / r_p21 - 36.0) < 1e-12
        print(f"  BO-SSC ({tag}): omega_BO/omega_th(20K) <= {r_p0:.2e} (p=0), {r_p21:.2e} (p=0.21; 36x drop)")

    elapsed = time.perf_counter() - t0
    print(f"\nALL CHECKS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
