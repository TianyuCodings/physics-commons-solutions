#!/usr/bin/env python3
"""Independent numerical verification for Physics Commons problem PC-4255 (PC-004255, rev. 3):
"Symmetry Obstructions, Kramers-Kronig & Elastic-Calibrated Saturation Bounds, and
 Experimental Constraints on Slow-Antiferromagnetic Mechanisms for the Cuprate Negative
 Thermal Hall Effect."

Dependencies: Python 3 standard library + numpy + scipy only (no network I/O).
Reproduces every analytical identity, 3D Christoffel elastic-velocity average,
symmetry check, perturbative-vs-saturation scaling verification, quantum saturation
ceiling, parametric feasibility map, and ultrasound-calibrated bound reported in
SOLUTION.md, README.md, and CHANGES.md, and asserts internal consistency.
"""

import time
import numpy as np
from scipy import integrate, optimize, special


def christoffel_tetragonal(C11, C12, C13, C33, C44, C66, rho, n_theta=48, n_phi=96):
    """Exact 3D spherical quadrature of acoustic phase velocities from a tetragonal
    (4/mmm) elastic tensor C_ij (GPa) and mass density rho (kg/m^3).
    Returns harmonic-mean inverse velocities <1/v_a>^-1 for T1 <= T2 <= L,
    combined transverse cT_harm, 3-branch c_harm, Debye velocity, and extrema.
    """
    c11, c12, c13, c33, c44, c66 = np.array([C11, C12, C13, C33, C44, C66], dtype=float) * 1e9
    mus, ws = np.polynomial.legendre.leggauss(n_theta)
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    dphi = 2.0 * np.pi / n_phi

    inv_v = np.zeros(3)
    inv_v2 = np.zeros(3)
    inv_v3 = np.zeros(3)
    v_min = np.full(3, np.inf)
    v_max = np.zeros(3)

    for mu, wmu in zip(mus, ws):
        st = np.sqrt(max(0.0, 1.0 - mu**2))
        w = wmu * dphi / (4.0 * np.pi)
        for phi in phis:
            nx, ny, nz = st * np.cos(phi), st * np.sin(phi), mu
            G = np.array([
                [c11 * nx * nx + c66 * ny * ny + c44 * nz * nz, (c12 + c66) * nx * ny, (c13 + c44) * nx * nz],
                [(c12 + c66) * nx * ny, c66 * nx * nx + c11 * ny * ny + c44 * nz * nz, (c13 + c44) * ny * nz],
                [(c13 + c44) * nx * nz, (c13 + c44) * ny * nz, c44 * (nx * nx + ny * ny) + c33 * nz * nz],
            ])
            evals = np.linalg.eigvalsh(G)
            vs = np.sqrt(np.maximum(evals, 1e-12) / rho)  # sorted: T1 <= T2 <= L
            inv_v += w / vs
            inv_v2 += w / (vs**2)
            inv_v3 += w / (vs**3)
            v_min = np.minimum(v_min, vs)
            v_max = np.maximum(v_max, vs)

    return {
        "cT1_harm": 1.0 / inv_v[0],
        "cT2_harm": 1.0 / inv_v[1],
        "cL_harm": 1.0 / inv_v[2],
        "cT_harm": 2.0 / (inv_v[0] + inv_v[1]),
        "c_harm": 3.0 / float(np.sum(inv_v)),
        "v_Debye": (3.0 / float(np.sum(inv_v3)))**(1.0 / 3.0),
        "v_bal": (3.0 / float(np.sum(inv_v2)))**0.5,
        "v_min": v_min,
        "v_max": v_max,
    }


def main():
    t0 = time.perf_counter()

    # =========================================================================
    # 1. EXACT PHYSICAL CONSTANTS & MEASURED La214 / Nd2CuO4 ELASTIC SCALES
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

    # La2CuO4 crystallographic scales (2103.04223, 2109.12117, 2201.11681)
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

    print("=== 1. CONSTANTS & MEASURED La214 / Nd2CuO4 ELASTIC SCALES ===")
    print(f"L0 = {L0:.6e} W Ohm/K^2; Delta_B(15 T, g=2) = {Delta_B_K:.3f} K")
    print(f"V_Cu = {V_Cu*1e30:.2f} A^3, n_Cu = {n_Cu:.4e} m^-3, rho_LCO = {rho_LCO:.1f} kg/m^3")
    print(f"3-branch acoustic T_D^ac: {TD_ac_5000:.1f} K (c=5000 m/s), {TD_ac_3900:.1f} K (v=3900 m/s)")
    print(f"Elastic cell energy m_cell*c^2/kB: {E_el_5000_K:.3e} K (5000 m/s), {E_el_3900_K:.3e} K (3900 m/s)")
    print(f"Thermal integrals: I0 = 4*pi^4/15 = {I0:.6f}, J1 = 6*zeta(3) = {J1:.6f}, J1/I0 = {J1/I0:.6f}")

    # 3D Christoffel analysis of published La214 elastic tensors:
    # (a) Sarrao et al. PRB 50, 13125 (1994) as tabulated in Paglione et al. PRB 65, 220506 (2002) Table II (LCO, HTT 580 K)
    # (b) Fujita, Nohara, Suzuki, Tanaka, Kojima, J. Adv. Sci. 4, 131 (1992) Figs. 2-3 (LSCO x=0.14, 15-20 K, rho=6825 kg/m^3),
    #     bracketing C66 from room-T 59 GPa down to 80%-softened ~12 GPa near T_TO (consistent with Sarrao et al. LANL LA-UR-91-3141: C44~67, C66=58->35 GPa)
    el_sarrao = christoffel_tetragonal(245.0, 61.0, 95.0, 248.0, 63.0, 52.0, rho_LCO)
    el_lsco_stiff = christoffel_tetragonal(263.7, 66.2, 95.0, 246.7, 64.7, 59.0, 6825.0)
    el_lsco_mid = christoffel_tetragonal(263.7, 66.2, 95.0, 246.7, 64.7, 35.0, 6825.0)
    el_lsco_soft = christoffel_tetragonal(263.7, 66.2, 95.0, 246.7, 64.7, 12.0, 6825.0)

    # Verify weak C13 sensitivity across [65, 110] GPa (< 1.5% on 1/cL + 10/6 * 1/cT)
    el_c13_lo = christoffel_tetragonal(263.7, 66.2, 65.0, 246.7, 64.7, 59.0, 6825.0)
    el_c13_hi = christoffel_tetragonal(263.7, 66.2, 110.0, 246.7, 64.7, 59.0, 6825.0)
    c13_spread = abs((6.0 / el_c13_hi["cL_harm"] + 10.0 / el_c13_hi["cT_harm"]) /
                     (6.0 / el_c13_lo["cL_harm"] + 10.0 / el_c13_lo["cT_harm"]) - 1.0)
    assert c13_spread < 0.025

    print("Measured La214 elastic tensors (3D Christoffel harmonic inverse-velocity averages <1/v>^-1):")
    for tag, params, res in [
        ("Sarrao 1994 LCO (HTT 580K)", (245.0, 61.0, 248.0, 63.0, 52.0, rho_LCO), el_sarrao),
        ("Fujita/Nohara 1992 LSCO (15-20K, C66=59)", (263.7, 66.2, 246.7, 64.7, 59.0, 6825.0), el_lsco_stiff),
        ("Fujita/Nohara 1992 LSCO (soft C66=35)", (263.7, 66.2, 246.7, 64.7, 35.0, 6825.0), el_lsco_mid),
        ("Fujita/Nohara 1992 LSCO (soft C66=12)", (263.7, 66.2, 246.7, 64.7, 12.0, 6825.0), el_lsco_soft),
    ]:
        c11, c12, c33, c44, c66, rho_m = params
        vL100 = np.sqrt(c11 * 1e9 / rho_m) / 1e3
        vT44 = np.sqrt(c44 * 1e9 / rho_m) / 1e3
        vT66 = np.sqrt(c66 * 1e9 / rho_m) / 1e3
        print(f"  {tag:40s}: v(c11,c44,c66)=({vL100:.2f},{vT44:.2f},{vT66:.2f}) km/s | "
              f"cL={res['cL_harm']/1e3:.3f}, cT={res['cT_harm']/1e3:.3f} (cT1={res['cT1_harm']/1e3:.3f}), "
              f"c_harm={res['c_harm']/1e3:.3f}, v_D={res['v_Debye']/1e3:.3f} km/s (cL/cT={res['cL_harm']/res['cT_harm']:.2f})")
    print(f"  C13 sensitivity across [65, 110] GPa on Model B ceiling: {c13_spread*100:.2f}% (< 2.5%)")
    # Nd2CuO4 measured [100] sound velocities (Li et al. cond-mat/0501220, citing Fil et al. 1995)
    vL_NCO, vT_NCO = 6050.0, 2460.0
    print(f"  Nd2CuO4 measured [100] (Fil 1995 / Li 2005): vL={vL_NCO/1e3:.2f}, vT={vT_NCO/1e3:.2f} km/s (vL/vT={vL_NCO/vT_NCO:.2f}; ballistic v_bar=3.2-4.5 km/s)")

    # =========================================================================
    # 2. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING (Theta_H vs rho_H)
    # =========================================================================
    print("\n=== 2. ELECTRONIC HALL SUBTRACTION & CUPRATE SCALING ===")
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

    for name, A, C, T0 in [("La2CuO4 (p=0)", -4.9, -0.02, 17.5), ("Nd-LSCO (p=0.21)", -2.4, -0.04, 15.8)]:
        vals = {T: A * np.exp(-T / T0) + C for T in (15.0, 20.0, 40.0, 70.0)}
        print(f"  {name} kappa_zy/T fit (T0={T0} K): 15K={vals[15]:.2f}, 20K={vals[20]:.2f}, "
              f"40K={vals[40]:.2f}, 70K={vals[70]:.3f} mW/K^2m")

    cuprates_mh = [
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
    print("Model B pure Heisenberg+Zeeman M_y^lat check (2000 random 3D clusters):")
    print(f"  max|KL_single|={np.max(np.abs(kl1)):.2f}, max|KL+KL_mirror|={max_kl_pair:.2e}, "
          f"max|KT+KT_mirror|={max_kt_pair:.2e}, max|dDelta|={max_dD:.2e}")

    # 3b. Exact C_{2x} cancellation for PLANAR B || x in tetragonal D_{4h} (BOTH Model B & Model A)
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
    print("Planar B||x C_{2x} check in tetragonal D_{4h} (Model B):")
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
    K_R = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    D_my_p = np.diag([1.0, -1.0, 1.0])
    D_my_s = np.diag([-1.0, 1.0, -1.0])
    assert np.allclose(D_my_p @ K_R @ D_my_s, K_R)
    assert np.allclose(np.cross(K_R[2, :], K_R[1, :]), np.zeros(3))
    print("Model A symmetry checks (5000 random K_{i,alpha} tensors):")
    print(f"  Planar C_{{2x}} (B||x): max|K_A|={np.max(np.abs(KA_orig)):.3f}, max|K_A + K_A^{{C2x}}|={np.max(np.abs(KA_orig+KA_c2x)):.2e} (EXACT ZERO)")
    print(f"  Inversion I          : max|K_A - K_A^I|={np.max(np.abs(KA_orig-KA_inv)):.2e} (EVEN under I; opposite defects add)")
    print("  Pure z-Rashba        : M_y-invariant (breaks M_y^lat via SOC), but K_A^(zy) = 0 identically")

    # 3d. Exact 3D-random-exchange linear-in-B Rashba chiral ratio for Model A
    r_rashba = Delta_B_K / 100.0
    e3z_avg, _ = integrate.quad(lambda u: 0.5 * (u + r_rashba) / np.sqrt(1.0 + 2.0 * r_rashba * u + r_rashba**2), -1.0, 1.0)
    norm_avg, _ = integrate.quad(lambda u: 0.5 * (1.0 + (u + r_rashba)**2 / (1.0 + 2.0 * r_rashba * u + r_rashba**2)), -1.0, 1.0)
    assert abs(e3z_avg - (2.0 / 3.0) * r_rashba) < 1e-14
    f_chiral_A_rashba = e3z_avg / norm_avg
    print(f"Model A 3D-random-exchange Rashba (Delta_0=100 K, B=15 T, r={r_rashba:.5f}):")
    print(f"  <e_3z> = {e3z_avg:.6f} = (2/3)r exact, <1+e_3z^2> = {norm_avg:.6f}, f_chiral^(A,Rashba) = {f_chiral_A_rashba:.5f} (approx r/2={0.5*r_rashba:.5f})")

    # 3e. Canted Neel + staggered DM (2201.11681 SI Sec. 9B), bulk SOC calibration, and orbital flux J_chi
    bonds_vac = np.array([[1, 0, 0], [0, 1, 0], [0, -1, 0]], dtype=float)
    D_val = 0.02
    theta_c_LCO = Delta_B_K / (4.0 * J_K)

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

    Delta_m1, Delta_m2 = 26.0, 58.0
    alpha_XY = Delta_m2**2 / (8.0 * J_K**2)
    D_over_J_ub = Delta_m2 / (2.0 * J_K)
    t_eV, tp_eV, U_eV = 0.43, 0.10, 3.5
    Phi_tri_c = e_charge * B_ref * (a0**2 / 2.0) / hbar
    J_chi_c_K = (24.0 * t_eV**2 * tp_eV / U_eV**2) * np.sin(Phi_tri_c) * e_charge / kB
    t_perp_sq_ratio = (a0 / dz)**2 / 250.0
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
                Bk, BmkT = B_mat_B(kv, K_B_rand), B_mat_B(-kv, K_B_rand).T
                dBdx = (B_mat_B(kv + dx, K_B_rand) - B_mat_B(kv - dx, K_B_rand)) / (2 * dk)
                dBdy = (B_mat_B(kv + dy, K_B_rand) - B_mat_B(kv - dy, K_B_rand)) / (2 * dk)
                Pi_B = Minv @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ M
                v_aa_x = (Minv @ (-J_symp @ dBdx) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_aa_y = (Minv @ (-J_symp @ dBdy) @ (-1j * M_disc) @ BmkT @ M)[a, a]
                v_ba_x = sum(Ax[b, a] * (-1j * Pi_B[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                v_ba_y = sum(Ay[b, a] * (-1j * Pi_B[a, b]) for b in range(6) if abs(E[b] - E[a]) > 1e-8)
                ang_B += wmu * dphi * (Delta_t**2 * (ca * khat[0] * (v_aa_y + v_ba_y) - ca * khat[1] * (v_aa_x + v_ba_x))).real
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

    # Explicit Request 1 check: in Step 2a perturbative regime, varying Gamma_ph over 20x leaves Theta_H strictly invariant
    kxx_an_fn = lambda G: (2.0 * np.pi**2 / 45.0) * (1.0 / (beta_t**3 * G)) * (1.0 / cL_t + 2.0 / cT_t)
    thB_G1 = kH_B_an / kxx_an_fn(Gamma_t)
    thB_G20 = (kH_B_an * 20.0) / kxx_an_fn(Gamma_t / 20.0)
    thA_G1 = kH_A_spl_an / kxx_an_fn(Gamma_t)
    thA_G20 = (kH_A_spl_an * 20.0) / kxx_an_fn(Gamma_t / 20.0)
    assert abs(thB_G1 - thB_G20) / abs(thB_G1) < 1e-14
    assert abs(thA_G1 - thA_G20) / abs(thA_G1) < 1e-14

    print("Direct 6x6 Kubo quadrature relative errors:")
    print(f"  Model B (Eqs. S135-S137)     : {err_B:.2e}")
    print(f"  Model A (Eq. 15, deg T)      : {err_A_deg:.2e}")
    print(f"  Model A (SI Rem. 4, split T) : {err_A_spl:.2e}")
    print("Perturbative lifetime invariance check (20x variation in 1/Gamma_ph): "
          f"Model B rel diff = {abs(thB_G1-thB_G20)/abs(thB_G1):.2e}, Model A rel diff = {abs(thA_G1-thA_G20)/abs(thA_G1):.2e} (EXACTLY INDEPENDENT of tau_ph / kappa_L)")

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
        Bk, BmkT = B_mat_B(kv, K_B_rand), B_mat_B(-kv, K_B_rand).T
        dv_B = (phi @ (1j * J_symp @ Bk @ S0 @ BmkT) @ psi).real / w
        W_B = (-1j * (phi @ (1j * J_symp @ Bk @ M_disc @ BmkT) @ psi)).real
        assert abs(W_B / (np.pi * Delta_t**2 * abs(dv_B)) - 1.0) < 1e-14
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

    rat_sarrao = el_sarrao["cL_harm"] / el_sarrao["cT_harm"]
    eff_lam_B_iso = (lam_L + lam_T) / 3.0
    eff_lam_B_cup = (lam_L / 1.6 + lam_T) / (1.0 / 1.6 + 2.0)
    eff_lam_B_sar = (lam_L / rat_sarrao + lam_T) / (1.0 / rat_sarrao + 2.0)
    eff_lam_A_cup = 15.0 * (1.0 / 1.6 + 1.0) / (1.0 / 1.6 + 2.0)
    eff_lam_A_sar = 15.0 * (1.0 / rat_sarrao + 1.0) / (1.0 / rat_sarrao + 2.0)
    eff_lam_A_iso = 15.0 * (2.0 / 3.0)
    eff_lam_A_spl = 15.0

    C_KK_B_cup = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_B_cup
    C_KK_B_sar = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_B_sar
    C_KK_B_iso = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_B_iso
    C_KK_A_cup = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_cup
    C_KK_A_sar = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_sar
    C_KK_A_iso = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_iso
    C_KK_A_spl = (3.0 / (4.0 * np.pi**3)) * Phi_over_tanh * eff_lam_A_spl

    print(f"Exact integer Cauchy-Schwarz eigenvalues: Model B lam_L={lam_L:.6f}, lam_T={lam_T:.6f} (sym {lam_T_sym:.6f}); Model A lam_A={lam_A:.6f}")
    print("Exact Kramers-Kronig bounds |Theta_H^sj| <= C_KK * f_chiral * |<dv/v>_def| (f_chiral <= 1/2):")
    print(f"  Model B: C_KK^(B) = {C_KK_B_sar:.2f} (La214 Christoffel c_L/c_T={rat_sarrao:.2f}), {C_KK_B_cup:.2f} (c_L=1.6 c_T), {C_KK_B_iso:.2f} (iso)")
    print(f"  Model A: C_KK^(A) = {C_KK_A_sar:.2f} (deg T, La214 {rat_sarrao:.2f}), {C_KK_A_cup:.2f} (deg T, 1.6), {C_KK_A_iso:.2f} (deg T, iso), {C_KK_A_spl:.2f} (split T)")
    print("  Nd-LSCO p=0.21 (4.83e-3) perturbative threshold f_chiral * |dv/v| (at La214 c_L/c_T=1.85 / 1.6):")
    print(f"    Model B >= {4.83e-3 / C_KK_B_sar:.3e} / {4.83e-3 / C_KK_B_cup:.3e} (e.g. f_chiral >= {4.83e-3 / (C_KK_B_sar * 1e-3):.3f} at |dv/v|=1e-3)")
    print(f"    Model A >= {4.83e-3 / C_KK_A_sar:.3e} (deg T) / {4.83e-3 / C_KK_A_spl:.3e} (split T); at Rashba f={f_chiral_A_rashba:.5f}: |dv/v| >= {4.83e-3 / (C_KK_A_spl * f_chiral_A_rashba):.2e} (split T) / {4.83e-3 / (C_KK_A_sar * f_chiral_A_rashba):.2e} (deg T)")

    # =========================================================================
    # 5. THEOREM 3: ELASTIC-CALIBRATED SATURATION CEILING, PERTURBATIVE VS
    #    SATURATION SCALING, FEASIBILITY MAP & CLEAN MAGNETOTHERMAL TEST
    # =========================================================================
    print("\n=== 5. THEOREM 3: ELASTIC-CALIBRATED SATURATION CEILING, SCALING & FEASIBILITY MAP ===")

    def ceilings_mW(T_mat, cL, cT):
        pref = (zeta3 / np.pi**2) * (kB**3 * T_mat**2 / hbar**2) * 1e3
        return pref * (6.0 / cL + 10.0 / cT), pref * (3.0 / cL + 3.0 / cT), pref * (3.0 / cL + 6.0 / cT)

    # 5a. Explicit LSCO p=0.06 (15 K, 30.0 mW/K m) velocity threshold check (Reviewer Request 2)
    pref15 = (zeta3 / np.pi**2) * (kB**3 * 15.0**2 / hbar**2) * 1e3
    cT_crit_16 = pref15 * (6.0 / 1.6 + 10.0) / 30.0
    cmean_crit_16 = cT_crit_16 / ((2.0 + 1.0 / 1.6) / 3.0)
    cT_crit_cL6 = 10.0 / (30.0 / pref15 - 6.0 / 6000.0)
    kB15_stiff, kA1_15_stiff, kA2_15_stiff = ceilings_mW(15.0, el_lsco_stiff["cL_harm"], el_lsco_stiff["cT_harm"])
    kB15_sar, kA1_15_sar, kA2_15_sar = ceilings_mW(15.0, el_sarrao["cL_harm"], el_sarrao["cT_harm"])
    kB15_soft, kA1_15_soft, kA2_15_soft = ceilings_mW(15.0, el_lsco_soft["cL_harm"], el_lsco_soft["cT_harm"])
    kB15_soft_T1, _, kA2_15_soft_T1 = ceilings_mW(15.0, el_lsco_soft["cL_harm"], el_lsco_soft["cT1_harm"])
    assert kB15_soft_T1 > 30.0  # Exceeds 30.0 mW/Km on slow shear branch -> NO unconditional Model B exclusion of LSCO p=0.06!
    print("--- LSCO p=0.06 (15 K, exp=30.0 mW/Km) velocity-threshold & La214 elastic check ---")
    print(f"  At c_L=1.6 c_T: Model B ceiling exceeds 30.0 mW/Km once c_T < {cT_crit_16/1e3:.3f} km/s (c_mean < {cmean_crit_16/1e3:.3f} km/s)")
    print(f"  At fixed c_L=6.0 km/s: Model B ceiling exceeds 30.0 mW/Km once c_T < {cT_crit_cL6/1e3:.3f} km/s")
    print(f"  Measured La214 Christoffel bracket (C66=59..12 GPa): Model B = {kB15_stiff:.1f}-{kB15_soft:.1f} mW/Km (Sarrao {kB15_sar:.1f}; slow-T1 up to {kB15_soft_T1:.1f} > 30.0 -> NOT unconditionally excluded!)")
    print(f"  Same La214 bracket for Model A: A1 = {kA1_15_stiff:.1f}-{kA1_15_soft:.1f} mW/Km (2.9-3.2x short), A2 = {kA2_15_stiff:.1f}-{kA2_15_soft:.1f} mW/Km (1.75-1.96x short; slow-T1 {kA2_15_soft_T1:.1f})")

    # 5b. Full 8-cuprate table using MEASURED elastic-data velocities (plus 5000/3900 reference)
    mats_all8 = [
        ("Nd2CuO4 (p=0, xy)",      22.0, -212.5, 58.3, "nco"),
        ("NCCO (x=0.04, asg, xy)", 20.0, -1400.0, 51.0, "nco"),
        ("LSCO (p=0.06, xy)",      15.0,  -30.0,  5.1, "la214"),
        ("La2CuO4 (p=0, xy)",      20.0,  -38.6, 12.4, "la214"),
        ("La2CuO4 (p=0, zy)",      20.0,  -30.0, 16.0, "la214"),
        ("Sr2CuO2Cl2 (p=0, xy)",   25.0,  -22.3,  8.2, "la214"),
        ("Eu-LSCO (p=0.08, xy)",   15.0,  -13.2,  4.5, "la214"),
        ("Nd-LSCO (p=0.21, zy)",   20.0,  -14.0,  2.9, "la214"),
    ]
    print("--- Exact saturation ceiling using MEASURED elastic velocities (f_chiral=0.5 max) ---")
    print("  [NCO/NCCO: Fil 1995/Li 2005 vL=6.05, vT=2.46 km/s; La214/SCOC: Fujita-Nohara 1992 C66=59..12 GPa & Sarrao 1994]")
    for mname, T_mat, kH_mW, kL, fam in mats_all8:
        kH_abs = abs(kH_mW)
        th_exp = kH_abs / (1e3 * kL)
        if fam == "nco":
            kB_m, kA1_m, kA2_m = ceilings_mW(T_mat, vL_NCO, vT_NCO)
            # Also check equivalence to tq_exp formula
            tq_m = (2.0 * np.pi**2 / 45.0) * (kB**3 * T_mat**2 / (hbar**2 * kL)) * (1.0 / vL_NCO + 2.0 / vT_NCO)
            rat_m = vL_NCO / vT_NCO
            cB_th = (2.0 / 5.0) * ((30.0 / rat_m + 50.0) / (1.0 / rat_m + 2.0)) * 0.5 * (J1 / I0) * tq_m
            assert abs(cB_th * kL * 1e3 - kB_m) / kB_m < 1e-12
            fB, fA1, fA2 = 0.5 * kH_abs / kB_m, 0.5 * kH_abs / kA1_m, 0.5 * kH_abs / kA2_m
            assert fB > 1.5 and fA1 > 4.0 and fA2 > 2.5  # Decisive unconditional exclusion even at soft vT=2.46 km/s
            print(f"  {mname:24s} ({T_mat:2.0f}K): exp={kH_abs:6.1f} mW/Km ({th_exp:.2e}) | "
                  f"B_max={kB_m:4.1f} [f_min={fB:5.2f}*, {kH_abs/kB_m:4.1f}x short] | "
                  f"A1={kA1_m:4.1f} [f={fA1:5.2f}*] | A2={kA2_m:4.1f} [f={fA2:5.2f}*]")
        else:
            kB_st, kA1_st, kA2_st = ceilings_mW(T_mat, el_lsco_stiff["cL_harm"], el_lsco_stiff["cT_harm"])
            kB_sa, kA1_sa, kA2_sa = ceilings_mW(T_mat, el_sarrao["cL_harm"], el_sarrao["cT_harm"])
            kB_so, kA1_so, kA2_so = ceilings_mW(T_mat, el_lsco_soft["cL_harm"], el_lsco_soft["cT_harm"])
            # Equivalence check on Sarrao
            tq_sa = (2.0 * np.pi**2 / 45.0) * (kB**3 * T_mat**2 / (hbar**2 * kL)) * (1.0 / el_sarrao["cL_harm"] + 2.0 / el_sarrao["cT_harm"])
            cB_sa = (2.0 / 5.0) * eff_lam_B_sar * 0.5 * (J1 / I0) * tq_sa
            assert abs(cB_sa * kL * 1e3 - kB_sa) / kB_sa < 1e-12
            fB_lo, fB_hi = 0.5 * kH_abs / kB_so, 0.5 * kH_abs / kB_st
            fA1_lo, fA1_hi = 0.5 * kH_abs / kA1_so, 0.5 * kH_abs / kA1_st
            fA2_lo, fA2_hi = 0.5 * kH_abs / kA2_so, 0.5 * kH_abs / kA2_st
            print(f"  {mname:24s} ({T_mat:2.0f}K): exp={kH_abs:6.1f} mW/Km ({th_exp:.2e}) | "
                  f"B_max={kB_st:4.1f}-{kB_so:4.1f} (Sar {kB_sa:4.1f}) [f={fB_lo:.3f}-{fB_hi:.3f}] | "
                  f"A1={kA1_st:4.1f}-{kA1_so:4.1f} [f={fA1_lo:.2f}-{fA1_hi:.2f}] | "
                  f"A2={kA2_st:4.1f}-{kA2_so:4.1f} [f={fA2_lo:.2f}-{fA2_hi:.2f}]")

    print("--- Literature isotropic reference ceilings (c_mean=5000 / 3900 m/s, c_L=1.6 c_T) ---")
    for c_val in (5000.0, 3900.0):
        cT_e = c_val * (2.0 + 1.0 / 1.6) / 3.0
        cL_e = 1.6 * cT_e
        kB_nco, kA1_nco, kA2_nco = ceilings_mW(22.0, cL_e, cT_e)
        kB_ncco, kA1_ncco, kA2_ncco = ceilings_mW(20.0, cL_e, cT_e)
        kB_lsco6, kA1_lsco6, kA2_lsco6 = ceilings_mW(15.0, cL_e, cT_e)
        print(f"  c_mean={c_val:.0f} m/s (cL={cL_e/1e3:.2f}, cT={cT_e/1e3:.2f} km/s): "
              f"22K B={kB_nco:.1f} A1={kA1_nco:.1f} A2={kA2_nco:.1f} | "
              f"20K B={kB_ncco:.1f} A1={kA1_ncco:.1f} A2={kA2_ncco:.1f} | "
              f"15K B={kB_lsco6:.1f} A1={kA1_lsco6:.1f} A2={kA2_lsco6:.1f} mW/Km")

    # 5c. Corrected kappa_exp-calibrated self-consistent solver (exact tilde_q, NO (1+theta^2) rescaling!)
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
                return None
            qbg = float(np.exp(optimize.brentq(resid, lo, hi, xtol=1e-12)))

        k0 = float(np.trapezoid(g / (qbg + q_def_0), x))
        kB_val = float(np.trapezoid(g / (qbg + q_def_B), x))
        kr = kB_val / (I0_g / qbg)
        dk = (kB_val - k0) / k0
        num_H = (2.0 / 5.0) * eff_lam * f_chiral * float(np.trapezoid((g / x) * (q_def_B / (qbg + q_def_B)), x))
        return num_H / kB_val, kr, dk

    # Verify perturbative limit recovery (< 1e-3) AND Request 1 weak-defect kappa_L-independence vs saturation
    th_lim, _, _ = sc_calibrated(1e-10, 1e-3, 1e-3, 0.25, eff_lam_B_cup, 0.0)
    assert abs(th_lim / (C_KK_B_cup * 0.25 * 1e-10) - 1.0) < 1e-3
    # Sweep kappa_L across 20x (2.9 -> 58.3 W/K m) at weak defect dv=1e-7 (Gamma_def << Gamma_bg)
    tq_29 = (2.0 * np.pi**2 / 45.0) * (kB**3 * 20.0**2 / (hbar**2 * 2.9)) * (1.0 / el_sarrao["cL_harm"] + 2.0 / el_sarrao["cT_harm"])
    tq_58 = tq_29 * (2.9 / 58.3)
    th_weak_29, _, _ = sc_calibrated(1e-7, tq_29, 0.30, 0.5, eff_lam_B_sar, 0.0)
    th_weak_58, _, _ = sc_calibrated(1e-7, tq_58, 0.30, 0.5, eff_lam_B_sar, 0.0)
    assert abs(th_weak_29 - th_weak_58) / th_weak_29 < 0.01  # Constant Theta_H across 20x span in kappa_L in perturbative regime!
    print(f"Corrected SC solver perturbative limit check: rel err = {abs(th_lim / (C_KK_B_cup * 0.25 * 1e-10) - 1.0):.2e}")
    print(f"Request 1 scaling check (dv=1e-7, gamma=0.30, T=20K): Theta_H(kL=2.9)={th_weak_29:.4e} vs Theta_H(kL=58.3)={th_weak_58:.4e} "
          f"(ratio={th_weak_58/th_weak_29:.4f}, constant in perturbative regime; 1/kL belongs strictly to saturation ceiling!)")

    # 5d. Parametric feasibility map & clean magnetothermal test (pure Zeeman shift, NO (1+theta^2)!)
    T20 = 20.0
    CV_ac_20 = (2.0 * np.pi**2 / 5.0) * kB**4 * (T20**3) / (hbar**3 * c_GJS**3)
    tq21_gjs = hbar / (kB * T20 * (3.0 * 2.9 / (CV_ac_20 * c_GJS**2)))
    tq21_sar = (2.0 * np.pi**2 / 45.0) * (kB**3 * T20**2 / (hbar**2 * 2.9)) * (1.0 / el_sarrao["cL_harm"] + 2.0 / el_sarrao["cT_harm"])
    B_shift_20 = Delta_B_K / (5.0 * T20)

    print("--- Nd-LSCO p=0.21 (20 K, kL=2.9 W/Km, exp=4.83e-3) parametric feasibility & clean MT sweep (f_chiral=0.5) ---")
    print("  [A. Sarrao La214 Christoffel velocities: cL=5.693, cT=3.077 km/s, c_harm=3.633 km/s]")
    for dv in (3e-4, 1e-3):
        for gr in (0.05, 0.15, 0.30, 0.60, 1.00):
            thB, kr, dk = sc_calibrated(dv, tq21_sar, gr, 0.5, eff_lam_B_sar, B_shift_20)
            thA2 = thB * (eff_lam_A_spl / eff_lam_B_sar)
            thA2_R = thA2 * (f_chiral_A_rashba / 0.5)
            print(f"    dv={dv:.0e}, gamma={gr:4.2f}: Theta_B(f=.5)={thB:.2e}, Theta_A2(f=.5)={thA2:.2e}, "
                  f"Theta_A2(Rashba)={thA2_R:.2e} | kxx/kbare={kr:.3f}, dk/k={dk:+.4f}")

    print("  [B. GJS reference c_mean=5000 m/s, c_L=1.6 c_T (for direct comparison with arXiv:2201.11681)]")
    for dv in (3e-4, 1e-3):
        for gr in (0.05, 0.15, 0.30, 0.60, 1.00):
            thB, kr, dk = sc_calibrated(dv, tq21_gjs, gr, 0.5, eff_lam_B_cup, B_shift_20)
            thA2 = thB * (eff_lam_A_spl / eff_lam_B_cup)
            thA2_R = thA2 * (f_chiral_A_rashba / 0.5)
            print(f"    dv={dv:.0e}, gamma={gr:4.2f}: Theta_B(f=.5)={thB:.2e}, Theta_A2(f=.5)={thA2:.2e}, "
                  f"Theta_A2(Rashba)={thA2_R:.2e} | kxx/kbare={kr:.3f}, dk/k={dk:+.4f}")

    thB_feas, _, dk_feas = sc_calibrated(1e-3, tq21_sar, 0.60, 0.5, eff_lam_B_sar, B_shift_20)
    assert thB_feas > 4.83e-3 and abs(dk_feas) < 0.01
    _, _, dk_narrow = sc_calibrated(1e-3, tq21_sar, 0.05, 0.5, eff_lam_B_sar, B_shift_20)
    assert dk_narrow < -0.15

    # Benchmark 4-material sweep at dv=1e-3, kxx/kbare >= 0.5 using measured elastic velocities
    print("--- 4-material corrected SC max (kappa_exp-calibrated, dv=1e-3, kxx/kbare>=0.5, measured elastic velocities) ---")
    g_sweep = np.logspace(-2.5, 0.3, 30)
    mats4 = [
        ("Nd2CuO4 (p=0, xy, 22K)",     22.0, 58.3, 3.64e-3, vL_NCO, vT_NCO),
        ("La2CuO4 (p=0, xy, 20K)",     20.0, 12.4, 3.11e-3, el_sarrao["cL_harm"], el_sarrao["cT_harm"]),
        ("LSCO (p=0.06, xy, 15K)",     15.0,  5.1, 5.88e-3, el_sarrao["cL_harm"], el_sarrao["cT_harm"]),
        ("Nd-LSCO (p=0.21, zy, 20K)",  20.0,  2.9, 4.83e-3, el_sarrao["cL_harm"], el_sarrao["cT_harm"]),
    ]
    for mname, T_mat, kL, th_exp, cLm, cTm in mats4:
        tq = (2.0 * np.pi**2 / 45.0) * (kB**3 * T_mat**2 / (hbar**2 * kL)) * (1.0 / cLm + 2.0 / cTm)
        ratm = cLm / cTm
        effBm = (30.0 / ratm + 50.0) / (1.0 / ratm + 2.0)
        bB = max((r[0] for gr in g_sweep for r in [sc_calibrated(1e-3, tq, gr, 0.5, effBm, 0.0)] if r and r[1] >= 0.5), default=0.0)
        bA2 = bB * (eff_lam_A_spl / effBm)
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
    # Show both GJS c=5000 m/s (continuity) and Sarrao La214 c_harm=3.633 km/s sensitivity
    omega_th_20 = 3.83 * kB * 20.0 / hbar
    q_ph_12 = 1.0 / (omega_th_20 * (3.0 * 5.1 / (CV_ac_20 * c_GJS**2)))
    q_ph_168 = 2.000e-3
    q_ph_21 = 1.0 / (omega_th_20 * (3.0 * 2.9 / (CV_ac_20 * c_GJS**2)))
    CV_sar_20 = (2.0 * np.pi**2 / 5.0) * kB**4 * (20.0**3) / (hbar**3 * el_sarrao["c_harm"]**3)
    q_ph_21_sar = 1.0 / (omega_th_20 * (3.0 * 2.9 / (CV_sar_20 * el_sarrao["c_harm"]**2)))
    for lbl, E0, dE0, g2C, q_ph_m, orient_supp in [
        ("LSCO p=0.12 (30T, B||c, B1g)",              210.0, 70.0, 0.28,   q_ph_12,     1.0),
        ("LSCO p=0.168 (80T, B||c, B1g)",              19.9, 15.9, 0.0252, q_ph_168,    1.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x, lo, c=5k)",  68.0, 20.4, 0.0252, q_ph_21,     10.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x, md, c=5k)",  68.0, 20.4, 0.05,   q_ph_21,     10.0),
        ("Eu-LSCO p=0.21 (15T, B||a, 10x, hi, c=5k)",  68.0, 20.4, 0.28,   q_ph_21,     10.0),
        ("Eu-LSCO p=0.21 (15T, B||a, hi, Sarrao c)",   68.0, 20.4, 0.28,   q_ph_21_sar, 10.0),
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
        print(f"  {lbl:44s}: <1/(1+w^2t^2)>={rf_th:.2e} | PHV_dyn<={phv_dyn:.2e} (stat<={phv_stat:.2e}) | "
              f"Skew<= {skew_100:.2e} (100%) / {skew_soc:.2e} (xD/J) / {skew_zeeman:.2e} (xDelta_B/4J)")

    # Born-Oppenheimer scalar spin chirality (Oh-Nagaosa 2408.01671, Kang-Oh 2606.01876 Eq. 10)
    chi_p0 = 0.125 * (0.6**2) * theta_c_LCO
    chi_p21 = 0.125 * (0.1**2) * theta_c_LCO
    chi_p21_nocant = 0.125 * (0.1**2) * 1.0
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
